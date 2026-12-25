"""Give verse real line breaks (two trailing spaces) where the site would run the lines together.
python3 scripts/verse_breaks.py            survey
python3 scripts/verse_breaks.py show KEY   list blocks (+ changed, - left alone)
python3 scripts/verse_breaks.py apply KEY [KEY...]
Only spaces at line ends change; the words are asserted identical."""
import re, sys, glob, os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/src/content/pieces/'
def parts(t):
    m = re.match(r'---\n.*?\n---\n', t, re.S); h = m[0] if m else ''; return h, re.split(r'(\n[ \t]*\n)', t[len(h):])
def hard(p):
    L = p.split('\n'); return '\n'.join(l.rstrip() + '  ' if l.strip() and any(x.strip() for x in L[i+1:]) else l for i, l in enumerate(L))
VERSE = ('s04-c15 s05-c17 s06-c11 s06-c15 s07-c08 s08-c07 s08-c08 s08-c15 s09-c07 s10-c06 s11-c02 s11-c11 s13-c10 s14-c08 s15-c01 s15-c07 s15-c10').split()   # verse throughout
def info(p):
    q = [re.sub(r'^\[p\. \d+\]\s*', '', x.strip().lstrip('> ').strip()) for x in p.split('\n')]; q = [x for x in q if x]
    if not q: return 0, 0, 0
    return len(q), max(map(len, q)), sum(bool(re.match(r"[\W_\d]*[A-ZÀ-ÖØ-ÞŒ]", x)) for x in q) / len(q)
def pick(k, P):
    """indexes of the blocks to break"""
    A = k[:7] in VERSE; S = set(); K = {}
    for i, p in enumerate(P):
        n, m, c = info(p)
        if n < 2 or p.lstrip()[:1] in '#|<' or any(re.match(r'\s*([-*+]|\d+\.)\s', x) for x in p.split('\n')): continue
        K[i] = n, m, c; dots = len(re.findall(r'(\. ?){4,}\s*\d*\s*$', p, re.M)) > n / 3
        if A and (m < 95 and c > (.5 if n > 3 else .9) or n > 3 and c > .75): S.add(i)
        elif not A and n >= 4 and m < 75 and c > .9 and not dots: S.add(i)
    for i, (n, m, c) in K.items():
        near = {j for j in S if 0 < abs(j - i) <= 2 and K[j][0] >= 4}
        if not A and i not in S and near and (n < 4 and m < 60 and c == 1 or n >= 6 and m < 75 and c > .7): S.add(i)
    return S, K
if __name__ == '__main__':
    a = sys.argv[1:]; T = 0
    for f in sorted(glob.glob(D + '*.md')):
        k = os.path.basename(f)[:-3]; t = open(f).read(); h, P = parts(t)
        if len(a) > 1 and not any(k.startswith(x) for x in a[1:]): continue
        S, K = pick(k, P); S -= {i for i in S if hard(P[i]) == P[i]}; L = lambda s: sum(K[i][0] for i in s); new = h + ''.join(hard(p) if i in S else p for i, p in enumerate(P))
        if k.startswith('s04-c17') or new == t and a[:1] != ['show']: continue
        assert new.split() == t.split()
        if a[:1] == ['show']:
            for i in K: q = [y.strip() for y in P[i].split('\n') if y.strip()]; print('+' if i in S else '-', K[i][0], f'{K[i][2]:.1f}', ' / '.join(x[:44] for x in q[:3]))
        else:
            T += L(S); print(f"{L(S):5} {L([i for i in K if i not in S]):5}  {k}")
            if a[:1] == ['apply']: open(f, 'w').write(new)
    print('lines', T)
