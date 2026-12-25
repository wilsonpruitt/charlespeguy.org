#!/usr/bin/env python3
"""List every spot where our corrected French looks wrong and collate.py could not settle it. Read-only.
Writes raw/ia/unsettled.json: [piece, offset, ours, theirs, before, after, vol, n, printed page]"""
import multiprocessing as mp
from collate import *
by = pages(); lex = json.load(open(IA + 'agreed-words.json')); LOG = json.load(open(IA + 'collation-log.json'))
def one(k):
    b = body_of(ROOT + f'/src/content/pieces/{k}.fr.md')[1]; out = []
    for p, P in collate(k, by, lex):
        at = p['at']
        for d, o, n in P:
            if d == 'ask' and o.strip() and not good(o, lex): out.append([k, at, o, n, b[max(0, at-60):at], b[at+len(o):at+len(o)+60], p['vol'], p['n'], p['num']])
            if d != 'add': at += len(o)
    return out
if __name__ == '__main__':
    with mp.get_context('fork').Pool(6) as q: R = [x for r in q.map(one, list(LOG), chunksize=2) for x in r]
    json.dump(R, open(IA + 'unsettled.json', 'w'), ensure_ascii=False); print(len(R))
