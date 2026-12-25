"""List passages of 40+ words that stand twice in a French piece but once in the printed volume (splice errors)."""
import glob, re, os, gzip, json, unicodedata
from multiprocessing import Pool
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
W = lambda s: re.findall(r'[a-z]{2,}', unicodedata.normalize('NFD', re.sub(r'\[p\. \d+\]', '', s).replace('œ', 'oe').lower()).encode('ascii', 'ignore').decode())
def grams(w, n): return [' '.join(w[i:i+n]) for i in range(len(w)-n+1)]
def f(a):
    p, vols = a; w = W(re.sub(r'\A---\n.*?\n---\n', '', open(p).read(), flags=re.S)); S = {}; i = 0; out = []; n = 14
    while i < len(w) - n:
        k = tuple(w[i:i+n]); j = S.get(k)
        if j is not None and i - j >= n:
            L = n
            while i+L < len(w) and w[j+L] == w[i+L]: L += 1
            if L >= 40 and len(set(w[i:i+L])) > 22: out.append((L, j, i))
            i += L
        else: S.setdefault(k, i); i += 1
    if not out or not vols: return []
    from collections import Counter
    C = Counter()
    for v in vols: C.update(grams(W(gzip.open(R+f'raw/ia/{v}_hocr_searchtext.txt.gz', 'rb').read().decode()), 4))
    res = []
    for L, j, i in out:
        g = grams(w[i:i+L], 4); c = sorted(C[x] for x in g); seen = [x for x in c if x]; 
        res.append((os.path.basename(p)[:-6], L, i-j, round(sum(seen)/max(1, len(seen)), 1), round(len(seen)/len(g), 2), ' '.join(w[i:i+10])))
    return res
if __name__ == '__main__':
    d = json.load(open(R+'src/data/page-scans.json')); J = []
    for p in glob.glob(R+'src/content/pieces/*.fr.md'):
        v = d.get(os.path.basename(p)[:-6]); vs = [v['vol']] if isinstance(v, dict) else [x['vol'] for x in v or []]
        J.append((p, [x for x in vs if os.path.exists(R+f'raw/ia/{x}_hocr_searchtext.txt.gz')]))
    with Pool(6) as P: X = [r for q in P.imap_unordered(f, J, 4) for r in q]
    B = sorted((r for r in X if r[3] < 1.5 and r[4] > .3), key=lambda r: (r[0], -r[1])); print(len(X), 'repeats;', len(B), 'stand only once in the book,', sum(r[1] for r in B), 'words, in', len({r[0] for r in B}), 'pieces')
    for r in B: print(*r, sep='\t')
