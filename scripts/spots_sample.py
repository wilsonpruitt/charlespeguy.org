#!/usr/bin/env python3
"""Pick pages with garbled spots for scripts/read-spots.mjs. Usage: spots_sample.py N|all SEED OUTDIR [DIR-ALREADY-READ]
Each page also gets two controls: a word both readings agree on, deliberately misspelt; the reader must give back the true word."""
import sys, random, time, urllib.request
from settle_french import *
from concurrent.futures import ThreadPoolExecutor as T
def groups():
    U = json.load(open(IA + 'unsettled.json')); lex = json.load(open(IA + 'agreed-words.json')); f = lambda s: [w for w in W.findall(apos(s)) if len(w) > 1]
    D = spell({v for x in U for w in f(x[2]) for v in (w, w.lower())}); V = lambda w: w in D or w.lower() in D or lex.get(w.lower(), 0) >= 8
    G = collections.defaultdict(list)
    for x in U:
        o = x[2]; w = f(o); bad = [t for t in w if not V(t)]
        if not w or (all(V(t) for t in w) and len(o) <= 60 and not re.search(r'[|\\{}<>~^_#%•■►+=]|\d[^\W\d]|\w-\s', o)): continue
        if len(o) > 400: continue
        G[(x[0], x[6], x[7], x[8])].append((x, 'name' if len(o.split()) == 1 and bad and all(t[:1].isupper() for t in bad) else 'garbled'))
    return {k: v for k, v in G.items() if any(c == 'garbled' for _, c in v)}
SW = {'e': 'c', 'n': 'u', 'l': 'i', 't': 'l', 'c': 'e', 'u': 'n', 'é': 'è', 'a': 'o', 'r': 'v', 'i': 'l', 's': 'a'}
if __name__ == '__main__':
    seed, out = int(sys.argv[2]), sys.argv[3]; random.seed(seed); G = groups()
    if len(sys.argv) > 4:
        for j in json.load(open(sys.argv[4] + '/pages.json')): G.pop((j['piece'], j['vol'], j['n'], j['num']), None)
    N = len(G) if sys.argv[1] == 'all' else int(sys.argv[1])
    print(len(G), 'pages', sum(len(v) for v in G.values()), 'spots'); P = random.sample(sorted(G, key=str), N); by = pages(); lex = json.load(open(IA + 'agreed-words.json')); J = []
    for k in P:
        pc, vol, n, num = k; b = body_of(PC + pc + '.fr.md')[1]; p = next(q for q in by[pc] if q['vol'] == vol and q['n'] == n)
        e = max([q['at'] for q in by[pc] if q['at'] > p['at']][:1] or [p['last']]); S = []
        for x, c in G[k]: S.append({'kind': c, 'at': x[1], 'ours': x[2], 'theirs': x[3], 'text': b[max(0, x[1]-90):x[1]] + '[[' + x[2] + ']]' + b[x[1]+len(x[2]):x[1]+len(x[2])+90]})
        zone = b[p['at']:min(e, p['at'] + 6000)]; th = set(' '.join(p['lines']).split())
        C = [m for m in re.finditer(r"(?<=\s)[a-zà-ÿ]{6,12}(?=\s)", zone) if m[0] in th and lex.get(m[0], 0) > 5 and all(abs(p['at'] + m.start() - s['at']) > 120 for s in S)]
        for m in random.sample(C, min(2, len(C))):
            w = m[0]; i = random.choice([i for i in range(1, len(w)) if w[i] in SW]); bad = w[:i] + SW[w[i]] + w[i+1:]; at = p['at'] + m.start()
            S.append({'kind': 'control', 'at': at, 'ours': bad, 'truth': w, 'text': b[max(0, at-90):at] + '[[' + bad + ']]' + b[at+len(w):at+len(w)+90]})
        S.sort(key=lambda s: s['at'])
        for i, s in enumerate(S, 1): s['id'] = i
        J.append({'piece': pc, 'vol': vol, 'n': n, 'num': num, 'id': f'p{len(J):04d}', 'image': f'{vol}-{n}.jpg', 'spots': S})
    def get(j):
        f = f"{out}/{j['image']}"
        if os.path.exists(f) and os.path.getsize(f) > 20000: return
        for a in range(5):
            try:
                d = urllib.request.urlopen(urllib.request.Request(f"https://archive.org/download/{j['vol']}/page/n{j['n']}_w1000.jpg", headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read()
                assert d[:2] == b'\xff\xd8' and d[-2:] == b'\xff\xd9'; open(f, 'wb').write(d); return
            except Exception: pass
            time.sleep(2 * a + 1)
        miss.append(f)
    miss = []
    json.dump(J, open(out + '/pages.json', 'w'), ensure_ascii=False, indent=1)
    print('sample', len(J), collections.Counter(s['kind'] for j in J for s in j['spots']))
    todo = list({j['image']: j for j in J}.values())
    for i in range(0, len(todo), 200): list(T(8).map(get, todo[i:i+200])); print('images', min(i + 200, len(todo)), 'of', len(todo), 'missing', len(miss), flush=True)
    print('MISSING', miss)
