#!/usr/bin/env python3
"""Our French against archive.org's page text, page by page: which reading has fewer broken words?
Lexicon = words found in 3+ different pieces of the Wikisource-derived/clean French plus the system of
both readings agreeing. Read-only. Writes raw/ia/readings.json."""
from page_map import *
W = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*")
def words(s): return [w.lower() for w in W.findall(s.replace('’', "'"))]
def junk(s):   # stray marks: symbols that prose does not use, digits glued to letters
    return len(re.findall(r"[|\\{}<>~^=_£€§@#%•■►*+]|\b\d+[a-zà-ÿ]+\d*\b|(?<=[a-zà-ÿ])\d", re.sub(r'\*+(?=\S)|(?<=\S)\*+', '', s)))
def lexicon():
    df = collections.Counter()
    for f in glob.glob(ROOT + '/src/content/pieces/*.fr.md'): df.update(set(words(body_of(f)[1])))
    return {w for w, n in df.items() if n >= 4}
def bad(s, lex):
    w = words(s); return sum(x not in lex and not (len(x) == 1 and x in 'aàyôcdjlmnstq') for x in w) + junk(s), max(1, len(w))
def main():
    M = json.load(open(IA + 'page-map.json')); lex = lexicon(); R = {}
    by = collections.defaultdict(list)
    for v in M:
        for p in M[v]:
            if p['piece'] and not p['absent'] and p['first'] is not None and p['last'] is not None and p['words'] >= 60: by[p['piece']].append(p)
    for k, L in by.items():
        b = body_of(ROOT + f'/src/content/pieces/{k}.fr.md')[1]; o = a = no = na = 0
        for p in L:
            x, n = bad(b[p['first']:p['last']], lex); y, m = bad('\n'.join(p['lines']), lex)
            if not .6 < n/m < 1.6: continue
            o += x; no += n; a += y; na += m
        if no: R[k] = dict(ours=round(100*o/no, 2), archive=round(100*a/na, 2), words=no, pages=len(L), ws=bool(re.search('(?i)wikisource', open(ROOT + f'/src/content/pieces/{k}.fr.md').read()[:1500])))
    json.dump(R, open(IA + 'readings.json', 'w'), indent=0); return R
if __name__ == '__main__':
    R = main(); T = sum(r['words'] for r in R.values())
    B = [r for r in R.values() if r['archive'] < .75*r['ours']]
    print(len(R), 'pieces', T, 'words; archive clearly better in', len(B), 'pieces', sum(r['words'] for r in B), 'words; ours clearly better in', sum(r['ours'] < .75*r['archive'] for r in R.values()))
    for k, r in sorted(R.items(), key=lambda x: x[1]['archive'] - x[1]['ours']): print(f"{r['ours']:6} {r['archive']:6} {r['words']:7} {'WS' if r['ws'] else '  '} {k[:70]}")
