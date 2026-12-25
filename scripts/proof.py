#!/usr/bin/env python3
"""Proofread a piece against its scans, a few pages at a time, in session (no API).
  proof.py show PIECE FIRST COUNT   -> scans as raw/proof/PIECE-*.jpg (two pages each) and every difference, numbered, ours >> archive.org
  proof.py apply PIECE FILE         -> FILE is JSON {"id": "a" take archive.org | "=text" exact text}; ids left out keep ours. Logs to raw/proof/PIECE-log.json
FIRST counts mapped pages from 0. After applying, run page_map.py then page_marks.py --apply."""
import io, time, urllib.request
from concurrent.futures import ThreadPoolExecutor as T
from collate import *
OUT = ROOT + '/raw/proof/'; os.makedirs(OUT, exist_ok=True)
def diffs(k):
    by = pages(); k = next(x for x in by if x.startswith(k)); h, b = body_of(ROOT + f'/src/content/pieces/{k}.fr.md'); R = []
    key = lambda t: re.sub(r"[.,;:!?…]+$", lambda m: '…' if len(m[0]) > 1 else m[0], apos(t).replace('...', '…'))
    for n, (p, s, e) in enumerate(spans(k, by[k], b)):
        A = [(m[0], m.start()+s, m.end()+s) for m in TOK.finditer(b[s:e])]; Z = ' '.join(p['lines']).split(); D = []
        for t, i, j, x, y in difflib.SequenceMatcher(None, [key(a[0]) for a in A], [key(z) for z in Z], autojunk=False).get_opcodes():
            if t == 'equal': continue
            lo = A[i][1] if i < len(A) else A[-1][2] if A else e; hi = A[j-1][2] if j > i else lo
            slip = lambda s: re.sub(r'[\s.,;:!?…]', '', re.sub(r'\([iIl1\]]\)?', '(1)', apos(s).replace('À', 'A').replace('É', 'E'))).lower()
            if slip(b[lo:hi]) == slip(' '.join(Z[x:y])) and b[lo:hi].count('…') + b[lo:hi].count('...') == ' '.join(Z[x:y]).count('...'): continue      # only spacing or a final mark differs
            D.append((f'{n}.{len(D)}', lo, hi, b[lo:hi], ' '.join(Z[x:y]), b[max(0, lo-22):lo]))
        R.append((p, s, e, D))
    return k, h, b, R
if __name__ == '__main__':
    k, h, b, R = diffs(sys.argv[2])
    if sys.argv[1] == 'show':
        from PIL import Image
        f, c = int(sys.argv[3]), int(sys.argv[4]); S = R[f:f+c]; print(k, len(R), 'pages')
        def get(p):
            c = f"{OUT}cache/{p['vol']}-{p['n']}.jpg"; os.makedirs(OUT + 'cache', exist_ok=True)
            if os.path.exists(c): return Image.open(c).convert('L')
            for a in range(4):
                try: d = urllib.request.urlopen(urllib.request.Request(f"https://archive.org/download/{p['vol']}/page/n{p['n']}_w1000.jpg", headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read(); i = Image.open(io.BytesIO(d)).convert('L'); open(c, 'wb').write(d); return i
                except Exception: time.sleep(1)
            print('NO IMAGE', p['vol'], p['n']); return Image.new('L', (700, 900), 0)
        I = [i.resize((800, int(i.height*800/i.width))) for i in T(10).map(get, [r[0] for r in S])]
        for a in range(0, len(I), 2):
            s = Image.new('L', (1600, max(i.height for i in I[a:a+2])), 255); [s.paste(i, (800*q, 0)) for q, i in enumerate(I[a:a+2])]; s.save(f'{OUT}{k[:7]}-{f+a:03d}.jpg', quality=85)
        ns = [r[0]['n'] for r in S] + ([R[f+c][0]['n']] if f+c < len(R) else [])
        print('SKIPPED scan pages inside this batch (look at them):', [q for x, y in zip(ns, ns[1:]) for q in range(x+1, y)])
        print('\n##### OUR TEXT\n' + b[S[0][1]:S[-1][2]] + '\n\n##### DIFFERENCES')
        for n, (p, s, e, D) in enumerate(S, f):
            print(f"\n== {n} p.{p['num']}"); [print(f'{i}  …{c!r} {o!r} >> {z!r}') for i, _, _, o, z, c in D]
    else:
        J = json.load(open(sys.argv[3])); X = J.pop('fix', []); E = {d[0]: d for r in R for d in r[3]}; L = []
        for i in J: assert i in E, i
        for i, v in sorted(J.items(), key=lambda x: -E[x[0]][1]):
            _, lo, hi, o, z, c = E[i]; new = z if v == 'a' else v[1:]; new = re.sub(r'\s+([,;:.!?…])', r'\1', new) if v == 'a' else new
            if lo == hi and new: new = (' ' + new) if lo and not b[lo-1].isspace() else new + ' '
            if not new and b[hi:hi+1] == ' ': hi += 1
            L.append([lo, b[lo:hi], new, i]); b = b[:lo] + new + b[hi:]
        for old, new in X:      # free corrections: old text (any spacing between words) must occur once
            m = re.compile(r'\s+'.join(map(re.escape, old.split()))); n = len(m.findall(b))
            if n != 1: print('NOT APPLIED', n, repr(old)); continue
            b = m.sub(lambda _: new, b)
        b = re.sub(r'([.?!:]) —[ ]*\n+(?=[A-ZÀÉ])', r'\1\n— ', b); b = re.sub(r'(?<!\S  )(?<![ \t])[ \t]+\n', lambda m: m[0] if m[0] == '  \n' else '\n', b); b = re.sub(r'\n +(?=\S)', '\n', b); b = re.sub(r'(?<=\S)  +(?=\S)', ' ', b); b = re.sub(r'\n{3,}', '\n\n', b)
        print('doubled words:', [b[max(0, m.start()-20):m.end()+12].replace('\n', ' ') for m in re.finditer(r"(?i)\b([\wà-ÿ']+)\s+\1\b", b) if m[1].lower() not in ('nous', 'vous')])
        open(ROOT + f'/src/content/pieces/{k}.fr.md', 'w').write(h + b)
        f = OUT + k[:7] + '-log.json'; old = json.load(open(f)) if os.path.exists(f) else []; json.dump(old + [L], open(f, 'w'), ensure_ascii=False, indent=0); print(len(L), 'changes in', k)
