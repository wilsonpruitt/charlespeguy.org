#!/usr/bin/env python3
"""Apply scripts/collate.py to the French. Dry by default: writes raw/ia/collated/ and the change log only.
  --apply writes src/content/pieces (refuses unless those files are clean in git).
Left out: Wikisource texts, text pasted from archive.org, and re-read pieces that are already clean.
Every file is rebuilt from its log and compared, so the log reverses the run exactly.
Afterwards: page_map.py, then page_marks.py --apply (page marks are set aside here, put back there).
"""
import sys, subprocess, multiprocessing as mp
from collate import *
OUT = IA + 'collated/'; PC = ROOT + '/src/content/pieces/'

def skip(k, R):
    h = body_of(PC + k + '.fr.md')[0]; src = '\n'.join(l for l in h.split('\n') if re.match(r'(ocrSource|sourceProvenance|frSource)', l))
    if re.search('wikisource', src, re.I): return 'Wikisource'
    if 'restored 2026-12-25' in h or 'text layer' in src: return 'archive.org text'
    n = sum(q[0] in ('fix', 'drop') for _, P in R for q in P); w = sum(p['words'] for p, _ in R)
    return 'already clean' if src and 1000 * n < 4 * w else None

MONTH = r'\s*(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\b'
HYPH = re.compile(r"(?i)\b(dix|vingt|trente|quarante|cinquante|soixante|quatre|soi|au|ci|demi|nord|sud|là)-\s+(\w+)")
EDGE = re.compile(r"^([«»(\[“”\"'’—–\s]*)(.*?)([\s.,;:!?…»)\]“”\"—–]*)$", re.S)
ODD = re.compile(r'[ïüäöëùàåÿ]')
acc = lambda s: sum(unicodedata.combining(c) > 0 for c in unicodedata.normalize('NFD', s))

def guard_fix(o, n, lex):
    """A second look at each mend, from what went wrong in the first full dry run. None = leave ours, flagged."""
    if re.search(r'\*[^\W\d_]|[^\W\d_][.,;:!?]?\*', o): return None                  # our italics
    m = HYPH.search(o)
    if m and '\n' not in o and flat(o) == flat(n): return o[:m.start()] + m[1] + '-' + m[2] + o[m.end():]
    if m and flat(m[1] + m[2]) in flat(n) and m[1].lower() != 'au' and re.fullmatch(r'(?i)(sept|huit|neuf|deux|trois|quatre|cinq|six|un|une|disant|vingts?|dix|dessous|dessus|est|ouest|bas|mort|heure)', m[2]): return None
    if not re.search(r'\d', o):                                                        # numbers that ours never had
        q = [w for w in n.split() if not re.fullmatch(r'\W*\d+\W*', w)]
        if len(q) != len(n.split()):
            if not q or flat(' '.join(q)) == flat(o): return None
            n = ' '.join(q)
    if len(o.split()) == 1 and '\n' not in o:
        a, z = EDGE.match(o), EDGE.match(n)
        if a[2] and z[2] and ' ' not in z[2] and not re.search(r'[^\w\s\'’\-]', a[2]): n = a[1] + z[2] + a[3]   # their letters, our punctuation
    elif '\n' not in o and not re.search(r'\w-\W', o):                                 # a good word of ours must not vanish
        for w in W.findall(apos(o)):
            if len(w) > 1 and lex.get(w.lower(), 0) > 300 and norm(w) not in norm(n): return None
    if n == o: return None
    if ' ' not in o.strip() and '\n' not in o and ' ' not in n.strip():
        if norm(o) == norm(n) and not ODD.search(o.lower()):
            if acc(n) < acc(o) and not (lex.get(flat(n), 0) > 300 and lex.get(flat(o), 0) < 5): return None
            if acc(n) == acc(o): return None                                           # règne / régne: spelling of the day
        x, y = flat(o), flat(n)
        if len(x) == len(y) and x != y:
            d = [(p, q) for p, q in zip(x, y) if p != q]
            if len(d) == 1 and (d[0][1] == 'i' and re.search(r'[A-ZÉ]', o) and d[0][0] in 'lé' and lex.get(x, 0) + 5 > lex.get(y, 0) or d[0] in (('f', 'l'), ('l', 'f'))
                                and x.isalpha() and lex.get(y, 0) < 50): return None
    if re.search(r'[ÉÈÀÇÊ]', o) and plain(o) == plain(n) and acc(n) < acc(o): return None
    if o[:1] == 'I' and n[:1] == 'l' or set(re.findall(r'\b1[5-9]\d\d\b', o)) - set(re.findall(r'\d{4}', n)): return None
    if {'mou', 'tou', 'Gela', 'Ij', 'delà', 'audessous', 'audessus', 'moimême', 'igoi'} & (set(W.findall(apos(n))) - set(W.findall(apos(o)))): return None
    if ' ' not in o and '\n' not in o:
        q = n.split()
        if len(q) == 1:
            x, y = o.strip('.,;:!?()«»"').lower(), n.strip('.,;:!?()«»"').lower()
            if x.isalpha() and y.isalpha() and len(x) == len(y) and not ODD.search(x) and lex.get(y, 0) < 30:
                d = [(p, q) for p, q in zip(x, y) if p != q]
                if len(d) == 1:
                    if o.strip('(«"')[:1].isupper() or x[-1] != y[-1] and norm(x[-1]) == norm(y[-1]): return None
                    if lex.get(y, 0) < 10 and norm(d[0][0]) != norm(d[0][1]) and not any(norm(d[0][0]) in g and norm(d[0][1]) in g for g in ('ceoa', 'iltfjrs', 'numhirv', 'bhlk', 'vyrwx', 'gqy')): return None
        elif norm(n) == norm(o) and any(lex.get(w.lower(), 0) < 40 for w in W.findall(apos(n)) if len(w) < 4): return None
        elif norm(n) != norm(o) and len(q) == 2 and abs(len(flat(n)) - len(flat(o))) <= 1 and any(lex.get(w.lower(), 0) < 40 for w in W.findall(apos(n)) if len(w) < 4): return None
    if re.search(r"élat|[a-zà-ÿ][A-ZÉ]|\w[»«\"]\w|[»«]\"", n): return None
    return n

PRON = r"(?:ce|je|tu|ils?|elles?|on|nous|vous|les?|la|lui|leur|moi|toi|soi|y|en|là|ci|mêmes?)"
FL = [(r'(?<=[iueoIUEO])fli(?=[cs])', 'ffi'), (r'(?<=[Aa])fli(?=rm|ch|n)', 'ffi')]
words = lambda s: {w.lower() for w in W.findall(apos(s))}

def guard2(o, n, lex):
    """Third look, from the second page draw: false joins, lost hyphens, the rarer word put for the commoner."""
    if len(o) > 120 or any(n.count(c) < o.count(c) for c in '«»') or re.search(r'\d["\']', n) or '*' in n and '*' not in o: return None
    for a, b in FL: n = re.sub(a, b, n)
    m = re.search(r"([^\W\d_]+)-\s?t\s?-\W*\s(?:\S{0,3}\s+)?(ils?|elles?|on)\b", o)
    if m: return re.sub(re.escape(m[1]) + r"-?t-?" + m[2], f'{m[1]}-t-{m[2]}', n) if f'{m[1]}-t-{m[2]}' not in n else n
    for m in re.finditer(r"([^\W\d_]+)\s?-(?!\w)[^\w\n]*(?:\s+(?:[^\s]{1,3}\s+)?|\n)\W*([^\W\d_]+)", o):      # a word cut at the line end
        x, y = m[1], m[2]; j = (x + y).lower()
        if (x + y) in n or j in n.lower():
            if lex.get(j, 0) >= 2: continue
            if re.fullmatch(PRON, y) and lex.get(x.lower(), 0) < 5: return None
            if re.fullmatch(PRON, y) or o[m.end():m.end()+1] == '-' and re.fullmatch('des?|la|les?|du|en|sur', y) or (x.lower(), y.lower()) == ('avant', 'propos'): n = re.sub(re.escape(x + y), x + '-' + y, n)
            elif lex.get(x.lower(), 0) >= 50 and lex.get(y.lower(), 0) >= 50: return None
    if re.search(r'"(?=\s)|\bA, Ae|- nous|avantpropos|\bfautil\b', n) and not re.search(r'"', o): return None
    if '\n' in n.strip():
        m = re.search(r"([^\W\d_]+)-\s\S{1,3}\s*\n\W*([^\W\d_]+)", o)
        if m and (m[1] + m[2]).lower() not in n.lower(): return m[1] + m[2] if lex.get((m[1] + m[2]).lower(), 0) >= 2 and not re.search(r'\w', o[:m.start()] + o[m.end():]) else None
    if re.search(r'\w-\W*\n\W*\w', n): return None
    old = words(re.sub('[ïüäöë]', lambda m: {'ï':'i','ü':'û','ä':'â','ö':'ô','ë':'e'}[m[0]], o))
    for w in words(n) - words(o):
        for i, c in enumerate(w):
            for a, b in ('lf', 'fl', 'ce', 'ec', 'un', 'nu', 'il', 'hb', 'bh'):
                if c == a and (v := w[:i] + b + w[i+1:]) in old and lex.get(v, 0) >= lex.get(w, 0) and lex.get(v, 0) > 0: return None
    return None if n == o else n

def guard3(o, n, lex):
    n = re.sub(r"\bcp(?=[iu]?['’]?i?l?)i?(?=['’])", 'qu', n); n = re.sub(r'(?<=\w)-l-(?=ils?\b|elles?\b|on\b)', '-t-', n); n = re.sub(r"(\b[lmtsdnjc]['’]) (?=\w)", r'\1', n)
    if re.search(r'\b[Rr]eoue', o): n = re.sub(r'([Rr])e[çc]ue', r'\1evue', n)
    num = lambda s: re.findall(r'\d+', s)
    if [x for x in num(n) if x not in num(o)] and not re.fullmatch(r'\W*0/0\W*', n) or re.search(r'\d[.,]?;\.|\bi[g9]\w\d\b', n + ' ' + o): return None
    if re.search(r'\d', o) and re.search(r'(?<![\w\'’])(?:lo|io|[ilIoO]+\d+|\d+[ilIoO]+)(?!\w)', n): return None      # 10 read as lo
    if '(Elle)' in n and '(Elie)' in o: return None
    if re.search(r'\d, \d', o) and not re.search(r'\d, \d', n) or re.search(r'\w[;:] \w', n) and not re.search(r'[;:]', o): return None
    if o.strip('«("')[:1].isupper() and '\n' not in o and not ODD.search(o.lower()):
        x, y = flat(o), flat(n)
        if acc(n) < acc(o) or len(x) == len(y) > 5 and x[-1] != y[-1] and x[-1] in 'aeio' and y[-1] in 'aeio': return None
    if '\n' in o and re.search(r'[A-Z]\w*[éèêç]', o) and acc(n) < acc(o) and not ODD.search(o.lower()): return None
    if '\n>' in o or o[:1] == '>': return None
    if set(re.findall(r'\(\d+\)', o)) - set(re.findall(r'\(\d+\)', n)) or re.search(r'\([a-z]\)', n) and re.search(r'\(\d\)', o): return None
    if flat(o) == flat(n) and apos(o).count("'") > apos(n).count("'") and re.search(r"\w'\w", apos(o)): return None
    if re.search(r"\bSI\.|['’]\"|\w\.['’]|\bol\b|^\W*['\"]\W*\w", n) and not re.search(r"['\"]\W|^['\"]", o): return None
    J = norm(re.sub(r'[\W\d_]', '', o)); K = norm(''.join(x for x in re.findall(r'[^\W\d_]+', o) if len(x) > 2 or x.lower() in lex))
    for w in W.findall(apos(n)):
        l = w.lower()
        if len(l) < 3 or lex.get(l, 0) >= 2 or l in words(o): continue
        if re.search(r'.{3}(vous|nous|moi|toi)$', l) and lex.get(re.sub(r'(vous|nous|moi|toi)$', '', l), 0) >= 2: return None
        if norm(l) in J or norm(l) in K: continue
        near = max([difflib.SequenceMatcher(None, norm(l), norm(x)).ratio() for x in re.findall(r'[^\W_]+', o)] + [0])
        joined = difflib.SequenceMatcher(None, J, norm(l)); m = sum(b.size for b in joined.get_matching_blocks())
        if not (m == len(norm(l)) and '\n' in o or m == len(norm(l)) and re.search(r'-|\d', o)): return None
    return n

def guard_drop(b, lo, hi, seen):
    """Running heads go; speakers' names, section numbers and the first showing of a title stay."""
    s = b[lo:hi]; w = re.findall(r'[^\W\d_]+', s)
    if re.fullmatch(r'\W*[IVX]+\W*', s) or '*' in s: return False
    long = [x for x in w if len(x) > 3]
    if not long or sum(map(len, w)) < 6 and '\n' not in s: return True
    if re.search(r'(?i)cahier.{0,14}d.{0,24}s[ée]rie', s): return True
    if sum(c.isupper() for c in s) > .5 * sum(c.isalpha() for c in s): return False
    return len(flat(s)) > 5 and seen[norm(' '.join(long))] >= 3

def whole_lines(n, L):
    for i in range(len(L)):
        for j in range(i + 1, min(len(L), i + 40) + 1):
            s = ' '.join(L[i:j])
            if len(s) > len(n) + 3: break
            if apos(' '.join(s.split())) == apos(' '.join(n.split())): return L[i:j]

def edits(b, R):
    E, B = [], norm(b); seen = collections.Counter(norm(' '.join(x for x in re.findall(r'[^\W\d_]+', l) if len(x) > 3)) for l in b.split('\n') if len(l) < 90)
    for p, P in R:
        at = None
        for i, (d, o, n) in enumerate(P):
            if d == 'ask' or d == 'same': continue
            lo = p['at'] + sum(len(q[1]) for q in P[:i]); hi = lo + len(o); assert b[lo:hi] == o
            if b[b.rfind('\n', 0, lo)+1:lo].startswith('#') or re.match(r'#{2,}', b[b.rfind('\n', 0, lo)+1:]): continue      # headings are ours
            if d == 'add':
                n = n.strip(); near = norm(b[max(0, lo-40):lo+40])
                if n in ('M.', 'MM.') and re.search(r'MM?\.\s*$', b[:lo]) or re.fullmatch('[IVX]+', n) and re.match(MONTH, b[lo:]): continue
                if len(n.split()) >= 3 and (re.search(r'[*•^_{}|\\\\\"~=]|\w\'\s—|[a-z][A-Z]|\bcl\b', n) or norm(n) in near): continue
                if n.isupper() and len(n) > 4 and any(norm(x) in near for x in n.split() if len(x) > 3): continue
                if '<' in n: continue      # archive.org text never brings markup in
                L = whole_lines(n, p['lines'])
                if L and len(n.split()) > 1 and (not lo or b[lo-1].isspace()):
                    gap = '\n\n' if re.search(r'\n\s*\n\s*$', b[:lo]) else '\n'; E.append((lo, hi, gap.join(L) + gap, d, p['num'], p['vol'], p['n'])); continue
                if len(n.split()) >= 4 and norm(n) in B or re.match(r'[#*\-+>]|\d+\.', n) or 0 < lo < len(b) and b[lo-1].isalnum() and b[lo].isalnum(): continue
                n = (' ' if lo and not b[lo-1].isspace() else '') + n + ('' if lo < len(b) and b[lo].isspace() else ' ')
            elif d == 'fix':
                n = guard_fix(o, n, lex); n = n and guard2(o, n, lex); n = n and guard3(o, n, lex)
                if n is None: continue
                if any(c in o.split()[0] and c not in n for c in '!?'): continue
                br = '\n\n' if re.search(r'\n\s*\n', o) else '\n'
                if '\n' in o and '\n' not in n:       # a line break that stood beside the word, not inside it, is kept (verse)
                    for i in [m.start() for m in re.finditer('\n', o)]:
                        x, y = flat(re.sub(r'\d', '', o[:i])), flat(n)
                        if x and x[:len(y)] == y or len(x) > 3 and abs(len(x) - len(y)) < 3 and difflib.SequenceMatcher(None, x, y).ratio() > .7 and not re.search(r'\w-\W*$', o[:i]):
                            n += br; hi += len(re.match(r'\s*', b[hi:])[0]) if hi < len(b) else 0; break
                        if len(x) <= 2 and flat(re.sub(r'\d', '', o[i:])) == y:
                            g = re.search(r'\s*$', b[:lo])[0]; lo -= len(g); n = max(g, br, key=lambda s: s.count('\n')) + n; break
            elif d == 'drop' and not guard_drop(b, lo, hi, seen): continue
            elif d == 'drop':      # one gap is left where there were two: the stronger one
                l = re.search(r'\s*$', b[:lo])[0]; r = re.match(r'\s*', b[hi:])[0]
                if l and r: lo -= len(l); hi += len(r); n = max(l, r, '\n' if '\n' in o else ' ', key=lambda s: (s.count('\n'), len(s)))
            if '<' in n or '[p.' in o: continue
            E.append((lo, hi, n, d, p['num'], p['vol'], p['n']))
    E.sort(key=lambda e: e[:2]); keep = []
    for e in E:
        if keep and e[0] < keep[-1][1]: continue
        keep.append(e)
    return keep

def one(k):
    h, b = body_of(PC + k + '.fr.md'); R = collate(k, by, lex); s = skip(k, R)
    if s: return k, s, []
    E = edits(b, R); out, pos, log, shift = [], 0, [], 0
    for lo, hi, n, d, *pg in E:
        out += [b[pos:lo], n]; log.append([lo + shift, b[lo:hi], n, d] + pg); shift += len(n) - (hi - lo); pos = hi
    new = ''.join(out) + b[pos:]; back = new
    for at, o, n, *_ in reversed(log): assert back[at:at+len(n)] == n; back = back[:at] + o + back[at+len(n):]
    assert back == b, k
    os.makedirs(OUT, exist_ok=True); open(OUT + k + '.fr.md', 'w', encoding='utf-8').write(h + new)
    return k, None, log

if __name__ == '__main__':
    by = pages(); lex = lexicon(by)
    with mp.get_context('fork').Pool(6) as q: R = q.map(one, sorted(by), chunksize=2)
    json.dump({k: L for k, s, L in R if not s}, open(IA + 'collation-log.json', 'w'), ensure_ascii=False)
    print('left alone', dict(collections.Counter(s for _, s, _ in R if s))); print('changed', sum(bool(L) for *_, L in R), 'pieces', collections.Counter(e[3] for *_, L in R for e in L))
    if '--apply' in sys.argv:
        assert not subprocess.run(['git', 'status', '--porcelain', '--', PC], cwd=ROOT, capture_output=True, text=True).stdout, 'pieces have uncommitted changes'
        for k, s, L in R:
            if L:
                t = open(OUT + k + '.fr.md', encoding='utf-8').read(); open(PC + k + '.fr.md', 'w', encoding='utf-8').write(t); assert open(PC + k + '.fr.md', encoding='utf-8').read() == t
        print('written')
