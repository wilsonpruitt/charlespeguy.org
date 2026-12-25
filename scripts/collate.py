#!/usr/bin/env python3
"""Correct our French by collating it with archive.org's independent reading of the same page.

Neither reading wins wholesale: ours has stray marks and split words, theirs misreads letters. So:
keep ours, and change it only where the other reading AND the word list agree on what is wrong.
Word list = words the two readings gave identically, at the same place, at least twice in the corpus
(so it holds 1900s spelling and proper names, and favours neither side).
Anything the rules cannot settle is left as it was and flagged. Read-only on src/.
  collate(piece) -> [(page, [(kind, old, new)])]   kind: same | fix | drop | add | ask
"""
import sys
from page_map import *
W = re.compile(r"[^\W\d_]+")
TOK = re.compile(r'\S+')
flat = lambda s: re.sub(r'[\W_]', '', s.replace('œ', 'oe').replace('æ', 'ae')).lower()
apos = lambda s: s.replace('’', "'").replace('`', "'")

def pages(M=None):
    M = M or json.load(open(IA + 'page-map.json')); by = collections.defaultdict(list)
    for v in M:
        for p in M[v]:
            if p['piece'] and not p['absent'] and p['at'] is not None and p['last'] is not None: by[p['piece']].append(p)
    for k in by: by[k].sort(key=lambda p: p['at'])
    return by

def spans(k, L, b):
    """(page, start, end) in the body: a page runs to where the next one starts, if that one is located."""
    for p, q in zip(L, L[1:] + [None]):
        e = q['at'] if q and q['leaf'] - p['leaf'] <= 2 and q['at'] > p['at'] else p['last']
        yield p, p['at'], max(e, p['at'])

def lexicon(by):
    f = IA + 'agreed-words.json'
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(IA + 'page-map.json'): return json.load(open(f))
    c = collections.Counter()
    for k, L in by.items():
        b = body_of(ROOT + f'/src/content/pieces/{k}.fr.md')[1]
        if 'restored 2026-12-25' in open(ROOT + f'/src/content/pieces/{k}.fr.md').read()[:600]: continue
        for p, s, e in spans(k, L, b):
            A = [apos(x) for x in b[s:e].split()]; B = [apos(x) for x in ' '.join(p['lines']).split()]
            if A == B: continue   # text pasted from archive.org is no second witness
            for i, j, n in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
                for t in A[i:i+n]: c.update(w.lower() for w in W.findall(t))
    out = {w: n for w, n in c.items() if n >= 2 and (len(w) > 1 or w in 'aàyôcdjlmnstq')}
    json.dump(out, open(f, 'w'), ensure_ascii=False); return out

def good(s, lex):
    w = W.findall(apos(s)); return bool(w) and all(x.lower() in lex for x in w) and not re.search(r"\d[^\W\d]|[^\W\d]\d|[|\\{}<>~^_£€§@#%•■►*+=]|\w[*]\w", s)

plain = lambda s: unicodedata.normalize('NFD', flat(s)).encode('ascii', 'ignore').decode()

def heal(s, lex, loose=False):
    """Rejoin words split at a line end, stepping over a stray mark left between the halves."""
    def f(m):
        if re.search(r"(^|')(est|à|vis|peut|celui|celle|ceux|ci|là)$|-\w+$", m[1]) or m[2] in ('même', 'mêmes', 'ci', 'là'): return m[1] + '-' + m[2]
        w = m[1] + m[2]; return w if loose or W.findall(apos(w))[-1].lower() in lex else m[0]
    s = re.sub(r"([^\W\d_][\w'’]*)\s?--?[;:.,?!]?\s+(?:[^\s]{1,3}\s+)?([^\W\d_]{2,}|é)", f, s)
    return re.sub(r"([^\W\d_][\w'’]*)\s?--?[;:.,?!]?\s+([^\W\d_]{2,}|é)", f, s)

def settle(a, z, lex, heads):
    """a = ours, z = theirs, for one stretch where they differ -> (kind, new text)"""
    a0 = a; a, z = heal(a, lex), heal(z, lex)
    def tidy(s):     # their spacing before ; : ! ? is the printer's; ours closes it up. And T/V/P for l' is their commonest slip
        s = re.sub(r' +([;:!?.,])', r'\1', s)
        for x, y in ((r"\bim\b", 'un'), (r"\bime\b", 'une'), (r"aucime\b", 'aucune'), (r"\b(?:11|H) (?=[a-zé])", 'Il '), (r"^delà$", 'de la')): s = re.sub(x, y, s)
        m = re.match(r"([TVPYF1I])([a-zà-ÿ]{2,}.*)", s, re.S)
        return "l'" + m[2] if m and re.match(r"l['’]", a0) and good("l'" + m[2], lex) else s
    def done(kind, new):
        if kind in ('fix', 'add') and new:
            new = tidy(new)
            v = a0.replace('y', 'v')
            if v != a0 and good(v, lex) and not good(a0, lex): new = v
            words = [w for w in W.findall(apos(new))]
            slip = any(w in ('mi', 'mie', 'Son', 'délia') for w in words) and flat(new) != flat(a0)
            cg = {a0.strip('«(" ')[:1], new.strip('«(" ')[:1]} in ({'C', 'G'}, {'O', 'G'}, {'C', 'E'})
            clean = re.sub(r'(?<!\w)\S{1,3}(?!\w)', '', a0) if '\n' in a0 else a0
            if kind == 'fix' and (slip or cg or words and not good(re.sub(r'[*]', '', new), lex) or re.search(r'[)\]\[(]\w|\w[(\[]|\w-\W*$|-$', new) and not re.search(r'[()\[\]]', a0) or len(flat(new)) < .72 * len(flat(clean))): return 'ask', a0
            if re.search(r'\w- \w', new) or kind == 'fix' and new.split() == a0.split(): return ('ask', a0) if new.split() != a0.split() else ('same', a0)
        return ('fix', new) if kind == 'same' and new != a0 else (kind, new if kind != 'ask' else a0)
    if a != a0 and good(a, lex): return 'fix', a
    if a0 != a or '-' in a0:
        h, y = heal(a0, lex, True), heal(z, lex, True)
        if h != a0 and flat(h) == flat(y): return 'fix', h
    return done(*settle2(a, z, lex, heads))

def settle2(a, z, lex, heads):
    A, Z = a.split(), z.split()
    if plain(a) == plain(z) and flat(a) and flat(a) != flat(z) and len(A) == len(Z):
        if good(a, lex) or re.match(r"\W*(\w['’])?[ÉÈÊÀÂÔÎÇ]", a): return 'same', a
        return ('fix', z) if good(z, lex) and not a[:1].isupper() else ('ask', a)
    if apos(a) == apos(z) or re.sub(r'\s+(?=[;:!?»])|(?<=«)\s+', '', apos(' '.join(A))) == re.sub(r'\s+(?=[;:!?»])|(?<=«)\s+', '', apos(' '.join(Z))): return 'same', a
    if flat(a) == flat(z) and flat(a):
        if good(a, lex) and not re.search(r'\w-\s', a) or re.fullmatch(r'[\W\d]+', a): return 'same', a
        if re.search(r'\w-\s', a) or len(A) != len(Z):                       # split word, or a stray mark between words
            return 'fix', z if not re.search(r"[|\\{}<>~^_£€•■*]", z) else a
        return 'same', a                                                    # only punctuation differs: ours stands
    if not z.strip():
        if any(len(flat(a)) > 5 and difflib.SequenceMatcher(None, flat(a), h).ratio() > .7 for h in heads): return 'drop', ''
        if re.fullmatch(r'\W*[A-Z]{1,3}\W*', a): return 'drop', ''
        ws = [w for w in W.findall(a) if len(w) > 1 and w.lower() in lex]
        if re.fullmatch(r'[«»“”"()\[\]—–…*.,;:!?\-\s]+', a): return ('same', a) if re.search(r'[«»—()*]', a) else ('drop', '')
        if not ws: return ('ask', a) if re.search(r'\d', a) and not '\n' in a and len(a) > 2 else ('drop', '')
        return 'ask', a
    if not a.strip():
        if re.fullmatch(r'\([i1-9l]\)', z): return 'add', z.replace('i', '1').replace('l', '1')
        if re.fullmatch(r'[«»],?\.?', z): return 'add', z
        if not re.search(r'\w', z): return 'same', a
        if len(Z) <= 2 and good(z, lex) and all(lex[w.lower()] > 300 for w in W.findall(apos(z))): return 'add', z
        g = [w.lower() in lex for w in W.findall(z)]
        if re.search(r'— ?\w{1,3}\W*$', z) and len(z) < 60 or any(difflib.SequenceMatcher(None, flat(z), h).ratio() > .6 for h in heads) or z.startswith(':'): return 'same', a
        return ('add', z) if len(g) >= 3 and sum(g) > .85 * len(g) else ('ask', a)
    # the same words with rubbish between them
    keep = [t for t in A if good(t, lex)]
    if keep and flat(''.join(keep)) == flat(z): return 'fix', ' '.join(keep)
    da, dz = re.sub(r'\W', '', a), re.sub(r'\W', '', z)
    if len(Z) > len(A) + 2 and len(flat(z)) > 1.6 * len(flat(a)): return 'ask', a      # they have more than we do
    if da.isdigit() and not dz.isdigit(): return 'same', a
    if dz.isdigit() and not good(a, lex) and not da.isdigit() and len(dz) > 1 and len(da) <= len(dz) + 1: return 'fix', z
    ga, gz = good(a, lex), good(z, lex)
    if ga and gz and len(A) == len(Z):     # both real words: a hundredfold difference in use decides (un / im)
        f = lambda s: min(lex[w.lower()] for w in W.findall(apos(s)))
        if f(a) > 100 * f(z): return 'same', a
        if f(z) > 100 * f(a): return 'fix', z
    if ga and not gz: return 'same', a
    near = difflib.SequenceMatcher(None, flat(a), flat(z)).ratio()
    if gz and not ga and near > .5: return 'fix', z
    if ga and gz and flat(a).replace('é','e').replace('è','e').replace('ê','e') == flat(z).replace('é','e').replace('è','e').replace('ê','e'): return 'same', a
    return 'ask', a

def collate(k, by, lex):
    b = body_of(ROOT + f'/src/content/pieces/{k}.fr.md')[1]; L = by[k]; out = []
    H = [norm(p['head'] or '') for p in L]
    for n, (p, s, e) in enumerate(spans(k, L, b)):
        heads = {h for h in H[max(0, n-3):n+4] if len(h) > 5}
        T = [(m[0], m.start()+s, m.end()+s) for m in TOK.finditer(b[s:e])]; Z = ' '.join(p['lines']).split()
        key = lambda t: apos(t)
        ops = difflib.SequenceMatcher(None, [key(t[0]) for t in T], [key(t) for t in Z], autojunk=False).get_opcodes()
        P, pos = [], s
        for t, i, j, x, y in ops:
            if t == 'equal': continue
            lo = T[i][1] if i < len(T) else e; hi = T[j-1][2] if j > i else lo
            # a word cut by the page turn belongs to both pages: never touch the half
            if (i == 0 or j == len(T)) and (re.search(r'[^\W\d_]{2,}-\s*$', b[lo:hi]) or re.search(r'[^\W\d_]-$', ' '.join(Z[x:y])) and y - x <= 1): continue
            if i == 0 and x == y and re.search(r'[^\W\d_]{2,}', b[lo:hi]) and re.search(r'\w-\s*$', b[:lo]): continue
            if re.search(r'(^|\n)#{2,}', b[lo:hi]): continue      # our own headings
            old = b[lo:hi]; edge = '\n' in b[max(0, lo-3):lo] or '\n' in b[hi:hi+3]
            if x == y and edge and len(old) <= 12 and all(len(w) <= 3 for w in W.findall(old)) and not re.search(r'\d{3}|[«»()—]', old): P += ([('same', b[pos:lo], b[pos:lo])] if lo > pos else []) + [('drop', old, '')]; pos = hi; continue
            kind, new = settle(b[lo:hi], ' '.join(Z[x:y]), lex, heads)
            if kind == 'same': continue
            if lo > pos: P.append(('same', b[pos:lo], b[pos:lo]))
            P.append((kind, b[lo:hi], new if kind != 'add' else new + ' ') if kind != 'ask' else ('ask', b[lo:hi], ' '.join(Z[x:y]))); pos = hi
        P.append(('same', b[pos:e], b[pos:e])); out.append((p, P))
    return out

if __name__ == '__main__':
    by = pages(); lex = lexicon(by); print(len(lex), 'agreed words')
    for a in sys.argv[1:]:
        for k in [k for k in by if k.startswith(a)]:
            R = collate(k, by, lex); c = collections.Counter(q[0] for _, P in R for q in P if q[0] != 'same'); w = sum(p['words'] for p, _ in R)
            print('\n##', k, len(R), 'pages', w, 'words', dict(c))
            import random; random.seed(3)
            for kind in ('fix', 'drop', 'add', 'ask'):
                Q = [q for _, P in R for q in P if q[0] == kind]
                print('  ', kind, ' | '.join(f'{o[:45]!r}>{n[:45]!r}' for _, o, n in random.sample(Q, min(14, len(Q)))))
