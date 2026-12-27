// The search page's behavior. The index is made by scripts/search-index.mjs; it runs in the reader's browser.
type Lang = 'fr' | 'en';
interface Anchor { id: string; location: number }
interface Hit { url: string; content: string; locations: number[]; anchors: Anchor[]; meta: Record<string, string> }
interface Found { results: { id: string; data: () => Promise<Hit> }[] }
interface Instance { init(): Promise<void>; search(q: string | null, o: object): Promise<Found> }

const PAGE = 10;       // texts shown at a time
const FIRST = 3;       // passages shown per text before "more"
const AROUND = 14;     // words on each side of a match
const CLITIC = /(?<![\p{L}\p{N}])((?:l|d|j|n|s|c|m|t|qu|jusqu|lorsqu|puisqu|quoiqu)['’])\s?(?=[\p{L}\p{N}])/giu;
const loaded: Partial<Record<Lang, Promise<Instance>>> = {};

function engine(lang: Lang): Promise<Instance> {
  return (loaded[lang] ??= (async () => {
    const base = `/pagefind/${lang}/`;
    const lib = await import(/* @vite-ignore */ `${base}pagefind.js`);
    // Without its worker: the worker is shared between indexes and we use two.
    const i: Instance = lib.createInstance({ basePath: base, noWorker: true, ranking: { termSimilarity: 4 } });
    await i.init();
    return i;
  })().catch((e) => { delete loaded[lang]; throw e; }));
}

/** The same opening of elisions as in the index; outside quotation marks the little word is dropped. */
export function prepare(q: string, lang: Lang): string {
  q = q.trim().replace(/[«»“”]\s*|\s*[»”]/g, '"').replace(/"\s+/g, '"').replace(/\s+"$/, '"');
  if (lang === 'en') return q;
  return /^".+"$/.test(q) ? q.replace(CLITIC, '$1 ') : q.replace(CLITIC, '');
}

const plain = (w: string) => w.normalize('NFD').replace(/[^\p{L}\p{N}]/gu, '').toLowerCase();
const close = (s: string) => s.replace(CLITIC, '$1');

/** The shortest run of words from `at` found nowhere else in the text (2 to 9 words), or nothing. */
function unique(words: string[], at: number): string {
  // Browsers ignore capitals and accents when they look for the words, so the comparison does too.
  const has = (w: string | undefined, x: string) => plain(w ?? '').startsWith(plain(x));
  let same = words.flatMap((w, i) => (has(w, words[at]) ? [i] : []));
  for (let n = 1; n < 9 && at + n < words.length; n++) {
    same = same.filter((i) => has(words[i + n], words[at + n]));
    if (same.length === 1) return close(words.slice(at, at + n + 1).join(' ')).replace(/(?:^| )\S{1,6}['’]$/, '');
  }
  return '';
}

/** The library answers an unknown word with words that merely begin like it. True if every word asked for is really met. */
function met(asked: string, hits: Hit[]): boolean {
  const seen = new Set(hits.flatMap((h) => { const w = h.content.split(/\s+/); return [...h.locations.map((i) => plain(w[i] ?? '')), ...Object.values(h.meta).flatMap((v) => v.split(/[\s'’]+/).map(plain))]; }));
  return asked.split(/\s+/).map(plain).filter((w) => w.length > 2).every((w) => {
    const stem = w.slice(0, Math.max(3, Math.ceil(w.length * 0.6)));
    return [...seen].some((x) => x.startsWith(stem));
  });
}

interface Passage { from: number; to: number; at: number; hits: Set<number>; score: number; page?: string }

export function passages(hit: Hit, words: string[], asked: string): Passage[] {
  const exact = new Set(asked.split(/\s+/).map(plain));
  const pages = hit.anchors.filter((a) => /^p(\d+|[IVXLC]+)$/.test(a.id)).sort((a, b) => a.location - b.location);
  const out: Passage[] = [];
  for (const loc of [...new Set(hit.locations)].sort((a, b) => a - b)) {
    const last = out[out.length - 1];
    if (last && loc - last.at <= AROUND) { last.hits.add(loc); last.to = Math.min(words.length, loc + AROUND); continue; }
    out.push({ from: Math.max(0, loc - AROUND), to: Math.min(words.length, loc + AROUND), at: loc, hits: new Set([loc]), score: 0 });
  }
  for (const p of out) {
    p.score = new Set([...p.hits].map((h) => plain(words[h] ?? '').slice(0, 5))).size * 100
      + ([...p.hits].some((h) => exact.has(plain(words[h] ?? ''))) ? 50 : 0) + Math.min(p.hits.size, 9);
    for (const a of pages) if (a.location <= p.at) p.page = a.id.slice(1); else break;
  }
  return out;
}

export function start(root: HTMLElement) {
  const t = JSON.parse(root.dataset.text!) as Record<string, string>;
  const chrome = root.dataset.chrome as Lang;
  const form = root.querySelector('form')!;
  const status = root.querySelector<HTMLElement>('.s-status')!;
  const list = root.querySelector<HTMLElement>('.s-list')!;
  const more = root.querySelector<HTMLButtonElement>('.s-more')!;
  const other = root.querySelector<HTMLElement>('.s-other')!;
  const f = (n: string) => form.elements.namedItem(n) as HTMLInputElement & RadioNodeList;
  const say = (k: string, v: Record<string, string | number> = {}) => t[k].replace(/\{(\w+)\}/g, (_, x) => String(v[x]));
  let run = 0;

  const el = (tag: string, cls = '', text = '') => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };

  function draw(hit: Hit, lang: Lang, asked: string): HTMLElement {
    const words = hit.content.split(/\s+/);
    const all = passages(hit, words, asked);
    const address = (chrome === 'fr' ? '/fr' : '') + hit.url.replace(/\/$/, '');
    const box = el('li', 's-text');
    const head = el('h2', 's-title'); const link = el('a', '', hit.meta.title) as HTMLAnchorElement; link.href = address; link.lang = lang; head.append(link);
    const by = el('p', 's-by'); by.append(el('span', 's-label', hit.meta.label), ` · ${hit.meta.author}`, hit.meta.date ? ` · ${hit.meta.date.slice(0, 4)}` : '');
    box.append(head, by);
    if (!all.length) return box;
    const ol = el('ol', 's-passages'); ol.setAttribute('role', 'list');
    const line = (p: Passage) => {
      const li = el('li');
      const a = el('a') as HTMLAnchorElement; a.lang = lang;
      // The address ends in the page; browsers that can also go to the words themselves and mark them.
      const near = unique(words, p.at);
      a.href = address + (p.page || near ? '#' : '') + (p.page ? `p${p.page}` : '') + (near ? `:~:text=${encodeURIComponent(near).replace(/-/g, '%2D')}` : '');
      if (p.page) a.append(el('span', 's-page', `p. ${p.page}`), ' ');
      if (p.from > 0) a.append('… ');
      for (let i = p.from; i < p.to; i++) {
        const joins = /^(?:l|d|j|n|s|c|m|t|qu|jusqu|lorsqu|puisqu|quoiqu)['’]$/i.test(words[i]);
        a.append(p.hits.has(i) ? el('mark', '', words[i]) : words[i], joins && lang === 'fr' ? '' : ' ');
      }
      if (p.to < words.length) a.append('…');
      li.append(a);
      return li;
    };
    const best = new Set([...all].sort((a, b) => b.score - a.score || a.at - b.at).slice(0, FIRST));
    ol.append(...all.filter((p) => best.has(p)).map(line));
    box.append(ol);
    if (all.length > FIRST) {
      const b = el('button', 's-all', say(all.length - FIRST === 1 ? 'morePassage' : 'morePassages', { n: all.length - FIRST })) as HTMLButtonElement;
      b.type = 'button';
      b.onclick = () => { ol.replaceChildren(...all.map(line)); b.remove(); ol.querySelector('a')?.focus(); };
      box.append(b);
    }
    return box;
  }

  async function go(push = true) {
    const me = ++run;
    const q = f('q').value.trim();
    const lang = f('in').value as Lang;
    const author = f('author').value, series = f('series').value, sort = f('sort').value;
    const p = new URLSearchParams();
    if (q) p.set('q', q); if (lang !== chrome) p.set('in', lang); if (author) p.set('author', author); if (series) p.set('series', series); if (sort) p.set('sort', sort);
    const url = location.pathname + (p.size ? `?${p}` : '');
    if (push && url !== location.pathname + location.search) history.pushState(null, '', url);
    list.replaceChildren(); more.hidden = true; other.hidden = true;
    if (!q) { status.textContent = ''; return; }
    status.textContent = say('searching');
    const filters: Record<string, string> = {}; if (author) filters.author = author; if (series) filters.series = series;
    const ask = async (l: Lang): Promise<Found> => {
      const words = prepare(q, l);
      const e = await engine(l);
      const found = await e.search(words, { filters, sort: sort ? { date: sort } : {} });
      if (!found.results.length) return found;
      const best = sort ? await e.search(words, { filters }) : found;
      const top = await Promise.all(best.results.slice(0, 3).map((r) => r.data()));
      return met(words, top) ? found : { results: [] };
    };
    try {
      const found = await ask(lang);
      if (me !== run) return;
      const n = found.results.length;
      status.textContent = n === 0 ? say('none') : say(n === 1 ? 'one' : 'many', { n });
      let shown = 0;
      const next = async () => {
        more.disabled = true;
        const some = await Promise.all(found.results.slice(shown, shown + PAGE).map((r) => r.data()));
        if (me !== run) return;
        list.append(...some.map((h) => draw(h, lang, prepare(q, lang))));
        shown += some.length; more.disabled = false; more.hidden = shown >= n; more.textContent = say('moreTexts', { n: Math.min(PAGE, n - shown) });
      };
      more.onclick = next;
      await next();
      const l2: Lang = lang === 'fr' ? 'en' : 'fr';
      const m = (await ask(l2)).results.length;
      if (me !== run || !m) return;
      other.hidden = false; other.textContent = say(l2 === 'fr' ? 'alsoFr' : 'alsoEn', { n: m });
      other.onclick = () => { (form.querySelector(`[name=in][value=${l2}]`) as HTMLInputElement).checked = true; go(); };
    } catch (e) {
      if (me !== run) return;
      console.error(e); status.textContent = say('broken');
    }
  }

  function read() {
    const p = new URLSearchParams(location.search);
    f('q').value = p.get('q') ?? '';
    (form.querySelector(`[name=in][value=${p.get('in') === 'fr' || p.get('in') === 'en' ? p.get('in') : chrome}]`) as HTMLInputElement).checked = true;
    for (const n of ['author', 'series', 'sort']) { f(n).value = p.get(n) ?? ''; if (f(n).value !== (p.get(n) ?? '')) f(n).value = ''; }
    const d = form.querySelector('details'); if (d && (p.has('author') || p.has('series') || p.has('sort'))) d.open = true;
  }
  form.addEventListener('submit', (e) => { e.preventDefault(); go(); });
  form.addEventListener('change', (e) => { if ((e.target as HTMLInputElement).name !== 'q') go(); });
  window.addEventListener('popstate', () => { read(); go(false); });
  read(); go(false);
}
