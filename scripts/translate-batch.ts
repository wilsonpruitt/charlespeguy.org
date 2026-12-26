/**
 * FR → EN prose translation through the Message Batches API (COMPLETION-PLAN.md v3).
 *
 *   node scripts/translate-batch.ts plan     <jobs.json>                 chunks + token count + cost estimate (free)
 *   node scripts/translate-batch.ts submit   <jobs.json> --max-cost 5    SPENDS MONEY; refuses above the cap, or twice
 *   node scripts/translate-batch.ts collect  <jobs.json>                 poll, download, check every chunk
 *   node scripts/translate-batch.ts retry    <jobs.json> --max-cost 1    SPENDS MONEY; failed chunks, live, full price
 *   node scripts/translate-batch.ts assemble <jobs.json>                 write the .en.md files and titleEn
 *
 * Jobs: { run, jobs: [{ piece, mode: "fresh" | "extend", startAt? }] }. "extend" keeps the existing
 * English and translates the French from the first occurrence of startAt (whitespace-insensitive).
 * Everything paid for is kept in raw/translate/<run>/ (gitignored). The key is read from the macOS
 * Keychain item "anthropic-api", never from the environment.
 */
import Anthropic from "@anthropic-ai/sdk";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const MODEL = "claude-opus-5-6";
const EFFORT = "medium";
const PRICE = { in: 4, out: 20 }; // $ per MTok, list; the Batch API halves both
const CHUNK_WORDS = 3000;
const MAX_TOKENS = 32000;
const OUT_PER_FR_WORD = 2.2; // planning guess (translation + thinking); usage.json has the measured figure

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const PIECES = path.join(ROOT, "src/content/pieces");

type Job = { piece: string; mode: "fresh" | "extend"; startAt?: string; stopAt?: string };
type Chunk = { id: string; piece: string; n: number; of: number; fr: string; prompt: string };
type Result = { id: string; status: string; text: string; usage?: Anthropic.Usage; live?: boolean; model?: string };

const [cmd, jobsFile] = process.argv.slice(2);
if (!cmd || !jobsFile) throw new Error("usage: translate-batch.ts plan|submit|collect|retry|assemble <jobs.json> [--max-cost N]");
const maxCostArg = process.argv.indexOf("--max-cost");
const maxCost = maxCostArg > 0 ? Number(process.argv[maxCostArg + 1]) : NaN;
// "accept": section ids looked at by hand whose only failure is "left in French" (lists of French titles).
const spec: { run: string; accept?: string[]; jobs: Job[] } = JSON.parse(fs.readFileSync(jobsFile, "utf8"));
const DIR = path.join(ROOT, "raw/translate", spec.run);
fs.mkdirSync(DIR, { recursive: true });
const at = (f: string) => path.join(DIR, f);
const save = (f: string, v: unknown) => fs.writeFileSync(at(f), JSON.stringify(v, null, 1));
const load = <T>(f: string): T => JSON.parse(fs.readFileSync(at(f), "utf8"));

const words = (s: string) => s.split(/\s+/).filter(Boolean).length;
const client = () =>
  new Anthropic({
    apiKey: execFileSync("security", ["find-generic-password", "-s", "anthropic-api", "-w"], { encoding: "utf8" }).trim(),
  });

function readPiece(piece: string, lang: "fr" | "en") {
  const f = path.join(PIECES, `${piece}.${lang}.md`);
  if (!fs.existsSync(f)) return null;
  const m = fs.readFileSync(f, "utf8").match(/^---\n([\s\S]*?\n)---\n([\s\S]*)$/);
  if (!m) throw new Error(`no frontmatter: ${f}`);
  return { file: f, fm: m[1], body: m[2] };
}
const field = (fm: string, k: string) => fm.match(new RegExp(`^${k}: *(.*)$`, "m"))?.[1].trim();

// ---- prompt ---------------------------------------------------------------------------------

/** Sections 1–4 of the frozen conventions are the translator's; the rest is process. */
function systemPrompt() {
  const c = fs.readFileSync(path.join(ROOT, "TRANSLATION-CONVENTIONS.md"), "utf8");
  const rules = c.slice(c.indexOf("## 1. Register"), c.indexOf("## 5. Frontmatter"));
  return `You translate French prose from Charles Péguy's *Cahiers de la Quinzaine* (1900–1914) into English for charlespeguy.org. The reader has the French on the facing page.

You receive one consecutive section of a piece at a time. Translate all of it, from its first word to its last, and return only the English: no preface, no notes to the editor, no closing remark. A section can begin or end in the middle of an argument; do not round it off.

# The French is OCR

The source was read by machine from printed pages, so it carries damage that is not Péguy's.
- Line breaks are the printer's, and blank lines often fall in the middle of a sentence at a page turn. Rejoin these. Start a new paragraph only where the sense and the punctuation show that the author did.
- Marks of the form [p. 17] or [p. XVII] are ours, not the scan's: each stands before the first word of that printed page. Keep every one, unchanged and in order, before the English word that answers to the French word after it. Never put one inside a word, and never add one.
- Drop running heads, bare page numbers, signature marks and stray margin characters ("À +4", "RE:", "2%").
- Read through misread letters where the intended word is certain ("quise" is "qui se", "Eabour" is "Labour"). This is reading, not reconstruction.
- Where words are missing or the reading is not certain, translate what is legible and put [illegible in source] at the gap. Do not guess at what stood there.
- A printed footnote usually lands at the foot of its page, in the middle of the running text. Move it to its reference, in the form the conventions give.

Some pieces have since been proofread: there the blank lines are the author's paragraphs, so keep them all, one English paragraph to each French one.

# House practice (settled on the finished translations)

- One English sentence for each French sentence, with the same semicolons, colons, dashes and suspension points. Comma-spliced sentences stay comma-spliced; do not repair them.
- Keep the author's word order where English allows it, and keep a word the same each time it comes back.
- "one" for *on* in general statements; "we" or "they" only where the French plainly means those people.
- Italics in the French are italics in the English. Titles of books, reviews and musical works stay in French when the French gives them in French, and in the original language when it gives them so; translate a title only when the author is discussing its words. Words quoted as words (slang, a disputed term) stay in French italics.
- Close and reopen italics around a page mark: *…relativity* [p. 8] *of our…*.
- Quoted verse and songs: one English line to each French line, each line but the last ending in two spaces; plain and close, no added rhyme.
- Small capitals are capitals (CHARLES PÉGUY). Prices, addresses, printers' notices and colophons are translated like the rest; street names, publishers and firms stay French.
- Square brackets printed by the author are his: keep them.
- Footnotes: the number in the text is the number in the French, even where it starts again at (1) on each page. Each note goes on its own line directly after the paragraph that calls it, as [footnote: (1) …]. Every printed note must appear once.
- American spelling: color, center, gray, toward, traveled, program, defense, somber.

# Conventions

These are frozen. "Piece" means the whole text; "section" is the part you are given. Remarks about JSON, YAML, the build or earlier files concern the editors, not you.

${rules}
# Headings

Give the piece title and byline only when the section's instructions ask for them. If the section moves on to a separate document (another article, a letter, an appendix, a notice), open it with a ### heading only where the French prints a title for it.`;
}

/** Cut at the author's paragraph ends where possible: a blank line after closing punctuation. */
function split(fr: string): string[] {
  const lines = fr.trim().split("\n");
  const n = Math.max(1, Math.round(words(fr) / CHUNK_WORDS));
  const target = words(fr) / n;
  const out: string[] = [];
  let cur: string[] = [];
  let w = 0;
  for (let i = 0; i < lines.length; i++) {
    cur.push(lines[i]);
    w += words(lines[i]);
    const ends = /[.!?…]["»)\s]*$/.test(lines[i]);
    const blank = !lines[i + 1]?.trim();
    if (out.length < n - 1 && ends && ((w >= target * 0.95 && blank) || w >= target * 1.1)) {
      out.push(cur.join("\n").trim());
      cur = [];
      w = 0;
    }
  }
  if (cur.join("").trim()) out.push(cur.join("\n").trim());
  return out;
}

function buildChunks(): Chunk[] {
  return spec.jobs.flatMap((job, j) => {
    const fr = readPiece(job.piece, "fr");
    if (!fr) throw new Error(`no French: ${job.piece}`);
    let body = fr.body;
    if (job.mode === "extend") {
      if (!job.startAt) throw new Error(`extend needs startAt: ${job.piece}`);
      const re = new RegExp(job.startAt.split(/\s+/).map((s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("\\s+"), "g");
      const hits = [...body.matchAll(re)];
      if (hits.length !== 1) throw new Error(`startAt found ${hits.length} times: ${job.piece}`);
      body = body.slice(hits[0].index);
    }
    if (job.stopAt) { // translate only what comes before stopAt; the rest has its own English
      const at = body.indexOf(job.stopAt);
      if (at < 0 || body.indexOf(job.stopAt, at + 1) >= 0) throw new Error(`stopAt not found exactly once: ${job.piece}`);
      body = body.slice(0, at);
    }
    const parts = split(body);
    const name = field(fs.readFileSync(path.join(ROOT, "src/content/authors", `${field(fr.fm, "author")}.md`), "utf8"), "name");
    if (!name) throw new Error(`author has no name: ${job.piece}`);
    const oldEn = job.mode === "extend" ? readPiece(job.piece, "en")!.body.trim() : "";
    return parts.map((text, i) => {
      const before = i ? parts[i - 1].slice(-900) : "";
      const after = i < parts.length - 1 ? parts[i + 1].slice(0, 400) : "";
      const opens = job.mode === "fresh" && i === 0;
      const prompt = [
        `Piece: ${field(fr.fm, "title")}, by ${name}. Cahier ${field(fr.fm, "cahier")}. Section ${i + 1} of ${parts.length}.`,
        opens
          ? `Open with the English title as "## Title", then "*${name}*" on its own line, then the text.`
          : "Do not give the piece title or byline; begin directly with the text.",
        before && `<preceding_french note="context only, already translated">\n${before}\n</preceding_french>`,
        !i && oldEn && `<preceding_english note="context only: the published English this section continues">\n${oldEn.slice(-1500)}\n</preceding_english>`,
        `<section>\n${text}\n</section>`,
        after && `<following_french note="context only, do not translate">\n${after}\n</following_french>`,
        "Translate everything inside <section>.",
      ].filter(Boolean).join("\n\n");
      return { id: `${field(fr.fm, "cahier")}-j${j}-${String(i + 1).padStart(3, "0")}`, piece: job.piece, n: i + 1, of: parts.length, fr: text, prompt };
    });
  });
}

const params = (c: Chunk, system: string) => ({
  model: MODEL,
  max_tokens: MAX_TOKENS,
  thinking: { type: "adaptive" as const },
  output_config: { effort: EFFORT as "medium" },
  system: [{ type: "text" as const, text: system, cache_control: { type: "ephemeral" as const, ttl: "1h" as const } }],
  messages: [{ role: "user" as const, content: c.prompt }],
});

// ---- cost -----------------------------------------------------------------------------------

async function estimate(chunks: Chunk[], api: Anthropic, live = false) {
  const system = systemPrompt();
  // Counting is free. Count three sections and scale by characters.
  const sample = [chunks[0], chunks[chunks.length >> 1], chunks[chunks.length - 1]];
  let tok = 0, chars = 0;
  for (const c of sample) {
    const p = params(c, system);
    tok += (await api.messages.countTokens({ model: p.model, system: p.system, messages: p.messages })).input_tokens;
    chars += system.length + c.prompt.length;
  }
  const input = chunks.reduce((s, c) => s + system.length + c.prompt.length, 0) * (tok / chars);
  const output = chunks.reduce((s, c) => s + words(c.fr), 0) * OUT_PER_FR_WORD;
  const cost = ((input * PRICE.in + output * PRICE.out) / 1e6) * (live ? 1 : 0.5);
  return { input: Math.round(input), output: Math.round(output), cost };
}

function measured(results: Result[]) {
  let cost = 0, out = 0, inp = 0, cached = 0;
  for (const { usage: u, live } of results) {
    if (!u) continue;
    const write5 = u.cache_creation?.ephemeral_5m_input_tokens ?? 0;
    const write1 = u.cache_creation?.ephemeral_1h_input_tokens ?? 0;
    const read = u.cache_read_input_tokens ?? 0;
    const inTok = u.input_tokens + write5 * 1.25 + write1 * 2 + read * 0.05;
    cost += ((inTok * PRICE.in + u.output_tokens * PRICE.out) / 1e6) * (live ? 1 : 0.5);
    out += u.output_tokens;
    inp += u.input_tokens + write5 + write1 + read;
    cached += read;
  }
  return { input_tokens: inp, cache_read: cached, output_tokens: out, cost_usd: Number(cost.toFixed(3)) };
}

function capped(cost: number) {
  if (!(maxCost > 0)) throw new Error("--max-cost is required for commands that spend money");
  if (cost > maxCost) throw new Error(`estimate $${cost.toFixed(2)} is over --max-cost $${maxCost}`);
}

// ---- checks ---------------------------------------------------------------------------------

const FRENCH = /\b(le|la|les|des|une|dans|pour|avec|était|qui|que|sur|nous|vous|cette|mais|est|sont|du|au|aux)\b/gi;

function check(c: Chunk, r: Result | undefined): { hard: string[]; soft: string[] } {
  if (!r) return { hard: ["no result"], soft: [] };
  if (r.status !== "end_turn") return { hard: [r.status], soft: [] };
  const hard: string[] = [], soft: string[] = [];
  const ratio = words(r.text) / words(c.fr);
  if (ratio < 0.8) hard.push(`length ${ratio.toFixed(2)}`);
  if (ratio > 1.35) soft.push(`length ${ratio.toFixed(2)}`);
  const inFrench = r.text.split("\n").filter((l) => words(l) > 25 && (l.match(FRENCH)?.length ?? 0) / words(l) > 0.2);
  if (inFrench.length) (spec.accept?.includes(c.id) ? soft : hard).push(`${inFrench.length} paragraph(s) left in French`);
  const marks = (s: string) => (s.match(/\[p\. (?:\d+|[IVXLC]+)\]/g) ?? []).join(" ");
  if (marks(r.text) !== marks(c.fr)) hard.push("page marks lost, added or out of order");
  const years = new Set(c.fr.match(/\b1[5-9]\d\d\b/g) ?? []);
  const lost = [...years].filter((y) => !r.text.includes(y));
  if (lost.length) soft.push(`years not in English: ${lost.join(" ")}`);
  const ill = r.text.match(/\[illegible in source\]/g)?.length ?? 0;
  if (ill) soft.push(`${ill} illegible`);
  if (/[«»“”]/.test(r.text)) soft.push("non-straight quotes");
  const odd = (r.text.match(/\[[^\]\n]{1,80}/g) ?? []).filter((b) => !/^\[(footnote:|illegible in source|image:|p\. (?:\d+|[IVXLC]+)\])/.test(b));
  if (odd.length) soft.push(`other brackets: ${odd.slice(0, 3).join(" ")}`);
  const frNotes = c.fr.match(/^\(\d+\) /gm)?.length ?? 0, enNotes = r.text.match(/^\[footnote: \(\d+\)/gm)?.length ?? 0;
  if (frNotes !== enNotes) soft.push(`notes ${frNotes} -> ${enNotes}`);
  const h2 = r.text.match(/^## /gm)?.length ?? 0;
  if (h2 !== (c.prompt.includes('Open with the English title') ? 1 : 0)) soft.push(`${h2} H2`);
  return { hard, soft };
}

function report(chunks: Chunk[], results: Result[]) {
  const by = new Map(results.map((r) => [r.id, r]));
  const failed: Chunk[] = [];
  for (const c of chunks) {
    const r = by.get(c.id), { hard, soft } = check(c, r);
    if (hard.length) failed.push(c);
    console.log(`${hard.length ? "FAIL" : " ok "} ${c.id}  ${words(c.fr)} -> ${words(r?.text ?? "")}  ${[...hard, ...soft].join("; ")}`);
  }
  const m = measured(results);
  save("usage.json", { ...m, fr_words: chunks.reduce((s, c) => s + words(c.fr), 0) });
  console.log("measured:", JSON.stringify(m), "| failed:", failed.length);
  return failed;
}

const textOf = (content: { type: string; text?: string }[]) =>
  content.filter((b) => b.type === "text").map((b) => b.text).join("").trim();

// ---- commands -------------------------------------------------------------------------------

if (cmd === "plan") {
  const chunks = buildChunks();
  for (const j of spec.jobs) {
    const cs = chunks.filter((c) => c.piece === j.piece);
    console.log(`${j.piece}  ${j.mode}  ${cs.reduce((s, c) => s + words(c.fr), 0)} words in ${cs.length} sections [${cs.map((c) => words(c.fr)).join(", ")}]`);
  }
  const e = await estimate(chunks, client());
  console.log(`${chunks.length} requests, ~${e.input} in / ~${e.output} out, estimate $${e.cost.toFixed(2)} (batch price, no cache savings)`);
} else if (cmd === "submit") {
  if (fs.existsSync(at("batch.json"))) throw new Error(`run "${spec.run}" was already submitted: ${load<{ id: string }>("batch.json").id}`);
  const api = client(), chunks = buildChunks(), system = systemPrompt();
  const e = await estimate(chunks, api);
  capped(e.cost);
  save("chunks.json", chunks);
  const batch = await api.messages.batches.create({ requests: chunks.map((c) => ({ custom_id: c.id, params: params(c, system) })) });
  save("batch.json", { id: batch.id, created: batch.created_at, model: MODEL, effort: EFFORT, estimate: e });
  console.log(`submitted ${batch.id}: ${chunks.length} requests, estimate $${e.cost.toFixed(2)}`);
} else if (cmd === "collect") {
  const api = client(), { id } = load<{ id: string }>("batch.json");
  for (;;) {
    const b = await api.messages.batches.retrieve(id);
    if (b.processing_status === "ended") break;
    console.log(new Date().toISOString().slice(11, 19), JSON.stringify(b.request_counts));
    await new Promise((r) => setTimeout(r, 60_000));
  }
  const results: Result[] = [];
  for await (const item of await api.messages.batches.results(id)) {
    const r = item.result;
    if (r.type === "succeeded")
      results.push({ id: item.custom_id, status: r.message.stop_reason ?? "unknown", text: textOf(r.message.content), usage: r.message.usage, model: r.message.model });
    else results.push({ id: item.custom_id, status: r.type === "errored" ? `errored: ${r.error.error.type}: ${r.error.error.message}` : r.type, text: "" });
  }
  // A section already redone by `retry` keeps its paid-for replacement.
  const live = fs.existsSync(at("results.json")) ? load<Result[]>("results.json").filter((r) => r.live) : [];
  const all = [...results.filter((r) => !live.some((l) => l.id === r.id)), ...live];
  save("results.json", all);
  report(load<Chunk[]>("chunks.json"), all);
} else if (cmd === "retry") {
  const chunks = load<Chunk[]>("chunks.json");
  let results = load<Result[]>("results.json");
  const failed = report(chunks, results);
  if (failed.length) {
    const api = client(), system = systemPrompt();
    capped((await estimate(failed, api, true)).cost);
    for (const c of failed) {
      // Batches reject `fallbacks`, so a section the safety filter declined is redone here with them on.
      const m = await api.beta.messages.stream({ ...params(c, system), betas: ["server-side-fallback-2026-07-01"], fallbacks: "default" }).finalMessage();
      results = [...results.filter((r) => r.id !== c.id),
        { id: c.id, status: m.stop_reason ?? "unknown", text: textOf(m.content), usage: m.usage as unknown as Anthropic.Usage, live: true, model: m.model }];
      save("results.json", results);
    }
    report(chunks, results);
  }
} else if (cmd === "assemble") {
  const chunks = load<Chunk[]>("chunks.json"), results = new Map(load<Result[]>("results.json").map((r) => [r.id, r]));
  const today = new Date().toLocaleDateString("en-CA");
  for (const job of spec.jobs) {
    const cs = chunks.filter((c) => c.piece === job.piece);
    const bad = cs.filter((c) => check(c, results.get(c.id)).hard.length);
    if (bad.length) { console.log(`SKIP ${job.piece}: ${bad.map((c) => c.id).join(" ")}`); continue; }
    const fr = readPiece(job.piece, "fr")!, old = readPiece(job.piece, "en");
    const stamp = `Sections translated by ${MODEL}, ${today}`;
    if (job.mode === "extend" && old!.fm.includes(stamp)) { console.log(`SKIP ${job.piece}: already assembled`); continue; }
    const fresh = cs.map((c) => results.get(c.id)!.text).join("\n\n");
    const body = job.mode === "extend" ? `${old!.body.trim()}\n\n${fresh}` : fresh;
    const ill = fresh.match(/\[illegible in source\]/g)?.length ?? 0;
    const notes = [
      job.mode === "extend" ? `Earlier English kept; continued from "${job.startAt}".` : "",
      `${stamp}; not yet reviewed.`,
      ill ? `${ill} passage(s) illegible in the scan.` : "",
    ].filter(Boolean).join(" ");
    const keep = ["cahier", "pieceSlug"].map((k) => `${k}: ${field(fr.fm, k)}`);
    const fm = [...keep, "lang: en", ...["title", "author", "isAvertissement"].map((k) => `${k}: ${field(fr.fm, k)}`),
      `translationDate: "${today}"`, `translationNotes: ${JSON.stringify(notes)}`, `wordCount: ${words(body)}`].join("\n");
    fs.writeFileSync(path.join(PIECES, `${job.piece}.en.md`), `---\n${fm}\n---\n\n${body}\n`);
    const title = body.match(/^## (.+)$/m)?.[1];
    const [cahier, slug] = job.piece.split("--");
    const jf = path.join(ROOT, "src/data/cahiers", `${cahier}.json`);
    const data = JSON.parse(fs.readFileSync(jf, "utf8"));
    data.pieces = data.pieces.map((p: any) => {
      if (p.slug !== slug || !title) return p;
      const { slug: s, titleFr, titleEn: _old, ...rest } = p;
      return { slug: s, titleFr, titleEn: title, ...rest };
    });
    fs.writeFileSync(jf, JSON.stringify(data, null, 2) + "\n");
    console.log(`wrote ${job.piece}.en.md  ${words(body)} words  titleEn: ${title ?? "none"}`);
  }
} else throw new Error(`unknown command: ${cmd}`);
