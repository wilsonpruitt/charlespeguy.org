#!/usr/bin/env python3
"""Random whole pages with our text beside the scan, to measure errors nothing has flagged. Usage: fullpage_sample.py N SEED OUTDIR"""
import sys, json, random, os, subprocess, time, urllib.request
from collate import pages, body_of
from concurrent.futures import ThreadPoolExecutor as T
N, seed, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; by = pages(); A = []
for pc, P in by.items():
    b = body_of(f'src/content/pieces/{pc}.fr.md')[1]; S = sorted(P, key=lambda q: q['at'])
    for i, p in enumerate(S):
        e = S[i+1]['at'] if i + 1 < len(S) else p.get('last', p['at'])
        if 200 < e - p['at'] < 5000: A.append({'piece': pc, 'vol': p['vol'], 'n': p['n'], 'num': p.get('num'), 'text': b[p['at']:e]})
random.seed(seed); J = random.sample(A, N); print(len(A), 'pages to draw from')
def get(x):
    i, j = x; f = f'{out}/{i:02d}.jpg'
    for a in range(5):
        try:
            d = urllib.request.urlopen(urllib.request.Request(f"https://archive.org/download/{j['vol']}/page/n{j['n']}_w1000.jpg", headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read()
            assert d[-2:] == b'\xff\xd9'; open(f, 'wb').write(d); subprocess.run(['sips', '-Z', '1150', f], capture_output=True); return
        except Exception: time.sleep(2)
    print('no image', i, j['vol'], j['n'])
list(T(8).map(get, enumerate(J))); json.dump(J, open(out + '/pages.json', 'w'), ensure_ascii=False, indent=1)
