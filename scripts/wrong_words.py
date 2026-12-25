#!/usr/bin/env python3
"""Where our French and archive.org's reading of the same page BOTH have real words but different ones: signs of text that
was rewritten or follows another edition, which spelling checks cannot see. Read-only -> raw/ia/wrong-words.json"""
from multiprocessing import Pool
from collate import *
def one(a):
    k, P, lex = a; b = body_of(ROOT + f'/src/content/pieces/{k}.fr.md')[1]; out = []; n = 0; pages = 0
    for p, s, e in spans(k, P, b):
        A = [(plain(m[0]), m[0]) for m in TOK.finditer(b[s:e]) if plain(m[0])]; Z = [(plain(t), t) for t in ' '.join(p['lines']).split() if plain(t)]
        if len(A) < 40 or len(Z) < 40: continue
        ops = difflib.SequenceMatcher(None, [x[0] for x in A], [x[0] for x in Z], autojunk=False).get_opcodes(); pages += 1; n += len(A)
        for q, (t, i, j, x, y) in enumerate(ops[1:-1], 1):
            if t != 'replace' or ops[q-1][2]-ops[q-1][1] < 2 or ops[q+1][2]-ops[q+1][1] < 2: continue
            o, z = ' '.join(u[1] for u in A[i:j]), ' '.join(u[1] for u in Z[x:y])
            real = lambda s: all(len(w) > 1 and lex.get(w.lower(), 0) >= 5 or w in 'àya' for w in W.findall(apos(s))) and not re.search(r'\d', s) and W.findall(s)
            if real(o) and real(z) and difflib.SequenceMatcher(None, plain(o), plain(z)).ratio() < .6 and len(plain(o)) > 3 and len(plain(z)) > 3: out.append((k, p['vol'], p['n'], p['num'], o, z))
    return k, pages, n, out
if __name__ == '__main__':
    by = pages(); lex = json.load(open(IA + 'agreed-words.json'))
    with Pool(8) as P: R = P.map(one, [(k, L, lex) for k, L in by.items()], chunksize=2)
    json.dump([x for r in R for x in r[3]], open(IA + 'wrong-words.json', 'w'), ensure_ascii=False, indent=0)
    print('total', sum(len(r[3]) for r in R), 'in', sum(bool(r[3]) for r in R), 'pieces')
    for k, pg, n, o in sorted(R, key=lambda r: -len(r[3]) / max(r[1], 1))[:28]: print(f'{k[:50]:50} {pg:4}p {len(o):4}  {len(o)/max(pg,1):.2f}/p ', [(a[:25], c[:25]) for *_, a, c in o[:3]])
