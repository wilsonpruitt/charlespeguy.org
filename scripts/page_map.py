#!/usr/bin/env python3
"""Map every printed page of the archive.org volumes onto the French pieces.

Reads raw/ia/<volume>_{hocr_searchtext.txt.gz,hocr_pageindex.json.gz,page_numbers.json}
Writes raw/ia/page-map.json: per volume, each page's leaf, BookReader index, checked
printed number, and where it starts in which piece (or that it is absent).
Read-only with respect to src/.
"""
import bisect, collections, difflib, glob, gzip, json, os, re, unicodedata
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IA = ROOT + '/raw/ia/'
TOK = re.compile(r"[^\W\d_]+(?:[-¬\u00ad][ \t]*\n\s*[^\W\d_]+)*")

def norm(s):
    s = unicodedata.normalize('NFD', re.sub(r'[-¬\u00ad\s]', '', s).lower().replace('œ', 'oe').replace('æ', 'ae'))
    return ''.join(c for c in s if not unicodedata.combining(c))

def toks(t):
    """[(normalised word, char start, char end)], words of 2+ letters."""
    return [(w, m.start(), m.end()) for m in TOK.finditer(t) if len(w := norm(m[0])) > 1]

def clean_page(t):
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r'(?<=\w)[-¬\u00ad] (?=[a-zà-ÿ])', '', t)      # pour- quoi
    t = re.sub(r'(?<=\w)[¬\u00ad]\s*\n\s*(?=[a-zà-ÿ])', '', t)
    return [l.strip() for l in t.split('\n') if l.strip()]

HEAD = re.compile(r'cahier.{0,12}de la.{0,20}s[ée]rie|^cahiers? d[eu]', re.I)

def load(vol):
    t = gzip.open(IA + vol + '_hocr_searchtext.txt.gz').read().decode()
    ix = json.loads(gzip.open(IA + vol + '_hocr_pageindex.json.gz').read())
    pn = json.load(open(IA + vol + '_page_numbers.json'))['pages']
    pages = [{'leaf': p['leafNum'], 'n': i, 'raw': p['pageNumber'],
              'lines': clean_page(t[ix[p['leafNum']][0]:ix[p['leafNum']][1]])}
             for i, p in enumerate(pn) if p['leafNum'] < len(ix)]
    # printed numbers: trust only runs where leaf - number is constant
    off = [p['leaf'] - int(p['raw']) if re.fullmatch(r'\d+', p['raw'] or '') else None for p in pages]
    for i, p in enumerate(pages):
        near = collections.Counter(o for o in off[max(0, i-6):i+7] if o is not None)
        p['num'] = None
        if near:
            o, c = near.most_common(1)[0]
            ks = [k for k in range(max(0, i-6), min(len(off), i+7)) if off[k] == o]
            if c >= 5 and (off[i] == o or (off[i] is None and ks[0] < i < ks[-1])) and p['leaf'] - o > 0:
                p['num'] = p['leaf'] - o
    # running heads: a short first line that recurs on nearby pages
    first = [norm(p['lines'][0]) if p['lines'] else '' for p in pages]
    for i, p in enumerate(pages):
        L = p['lines']; p['head'] = None
        while L and (re.fullmatch(r'[\W\d_]*\w{0,4}[\W\d_]*', L[0]) or
                     (p['head'] is None and len(L[0]) < 90 and (HEAD.search(L[0]) and len(L) > 3 or
                      any(first[k] and difflib.SequenceMatcher(None, norm(L[0]), first[k]).ratio() > .72
                          for k in range(max(0, i-6), min(len(pages), i+7)) if k != i)))):
            if len(L) == 1: break
            h = L.pop(0)
            if len(norm(h)) > 4: p['head'] = h
        while L and re.fullmatch(r"[\W\d_]*\w{0,3}[\W\d_]*", L[-1]): L.pop()
    return pages

def lis(pairs):
    tails, idx, prev = [], [], [-1] * len(pairs)
    for i, (_, b) in enumerate(pairs):
        k = bisect.bisect_left(tails, b)
        if k: prev[i] = idx[k-1]
        if k == len(tails): tails.append(b); idx.append(i)
        else: tails[k] = b; idx[k] = i
    out, i = [], idx[-1] if idx else -1
    while i >= 0: out.append(pairs[i]); i = prev[i]
    return out[::-1]

def body_of(path):
    t = open(path, encoding='utf-8').read(); k = t.index('\n---', 3); k = t.index('\n', k + 1) + 1
    return t[:k], re.sub(r'\[p\. (?:\d+|[IVXLC]+)\] ', '', t[k:])   # offsets are always counted without page marks

def one(job):
    c, pages, files = job
    pt, own, start = [], [], []
    for i, p in enumerate(pages):
        start.append(len(pt))
        w = [x[0] for x in toks('\n'.join(p['lines']))]; p['words'] = len(w); pt += w; own += [i] * len(w)
    start.append(len(pt))
    A = collections.defaultdict(list)
    for i in range(len(pt)-3): A[tuple(pt[i:i+4])].append(i)
    for p in pages: p['hits'] = 0; p['piece'] = None; p['at'] = None
    for f in files:
        _, body = body_of(f); st = toks(body); sw = [x[0] for x in st]
        B = collections.defaultdict(list)
        for i in range(len(sw)-3): B[tuple(sw[i:i+4])].append(i)
        pairs = sorted((A[g][0], B[g][0]) for g in B if len(B[g]) == 1 and len(A.get(g, ())) == 1)
        ch = lis(pairs)
        if not ch: continue
        a = [x for x, _ in ch]; key = os.path.basename(f)[:-6]
        cnt = collections.Counter(own[x] for x in a)
        for i, p in enumerate(pages):
            if cnt[i] <= p['hits'] or cnt[i] < 3: continue
            p['hits'], p['piece'], p['at'], p['why'] = cnt[i], key, None, None
            lo, hi = bisect.bisect_left(a, start[i]), bisect.bisect_left(a, start[i+1])
            p['first'], p['last'] = st[ch[lo][1]][1], st[ch[hi-1][1]+3][2]
            s = start[i]; na, nb = ch[lo]; d = na - s
            pa, pb = ch[lo-1] if lo else (None, None)
            if d > 60: p['why'] = 'page top not matched'; continue
            # align the words between the last anchor before and the first inside
            L = max(s - 12, pa if pa is not None and s - pa < 60 else s - 12, 0)
            back = min(int((na - L) * 1.4) + 6, nb)
            sm = difflib.SequenceMatcher(None, pt[L:na+4], sw[nb-back:nb+4], autojunk=False)
            m = [(L+x+k, nb-back+y+k) for x, y, n in sm.get_matching_blocks() for k in range(n)]
            aft = [x for x in m if x[0] >= s]; bef = [x for x in m if x[0] < s]
            e = aft[0][1] - (aft[0][0] - s) if aft else nb - d
            if bef: e = max(e, bef[-1][1] + 1)
            e = max(e, 0)
            gapA = aft[0][0] - s if aft else d
            if gapA > 5: p['why'] = 'first words not found'; continue
            # line-broken text: a page can only start at a line start
            pos = st[e][1]
            cand = [(abs(k-e), st[k][1]) for k in range(max(0, e-3), min(len(st), e+4))
                    if '\n' in body[(st[k-1][2] if k else 0):st[k][1]]]
            brk = body.count('\n') / max(len(sw), 1) > .07
            if brk and gapA and cand: pos = min(cand)[1]
            while pos and (g := re.search(r"(?:(?<![^\W\d_])[^\W\d_]['’]|(?<![^\W\d_])[àayôÀAYÔ] |[«\"(—–-] ?|(?<=\s)[^\W\d_])$", body[max(0, pos-3):pos])):
                pos -= len(g[0])
            p['at'] = pos; p['gap'] = gapA
    # absent pages
    for p in pages:
        p['absent'] = p['words'] >= 30 and p['hits'] < max(3, p['words'] * .06)
    return c, pages

def build():
    files = collections.defaultdict(list)
    for f in sorted(glob.glob(ROOT + '/src/content/pieces/*.fr.md')): files[os.path.basename(f).split('--')[0]].append(f)
    cah = collections.defaultdict(list)
    for f in glob.glob(ROOT + '/src/data/cahiers/*.json'):
        c = json.load(open(f)); m = re.search(r'stream/(\w+)#page/(n?)(\d+)', c.get('sourceUrl') or '')
        if m: cah[m[1]].append((bool(m[2]), int(m[3]), c['slug']))
    with Pool(8) as pool:
        vols = dict(zip(sorted(cah), pool.map(load, sorted(cah))))
        jobs = []
        for v, L in cah.items():        # match on the whole volume: the catalogued start leaves are not reliable
            jobs.append((v, [dict(p, vol=v) for p in vols[v]], sorted({f for _, _, s in L for f in files[s]})))
        return dict(pool.map(one, jobs, chunksize=2))

if __name__ == '__main__':
    M = build(); json.dump(M, open(IA + 'page-map.json', 'w'), ensure_ascii=False)
    al = [p for v in M.values() for p in v if p['words'] >= 30]
    pr = [p for p in al if not p['absent']]
    print('volumes', len(M), 'pages 30+ words', len(al), 'present', len(pr), 'absent', len(al)-len(pr), sum(p['words'] for p in al if p['absent']))
    print('present: start placed', sum(p['at'] is not None for p in pr), 'number known', sum(p['num'] is not None for p in pr), 'both', sum(p['at'] is not None and p['num'] is not None for p in pr))
    print(collections.Counter(p.get('why') for p in pr if p['at'] is None))
