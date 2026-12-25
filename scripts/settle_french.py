#!/usr/bin/env python3
"""Settle what collate.py left open, with a neutral French dictionary (macOS spell checker, scripts/fr-spell.swift).
Input raw/ia/unsettled.json (scripts/unsettled.py). Dry: writes raw/ia/settled.json. --apply writes the pieces.
A change needs the dictionary, the usual misreadings of letters, and archive.org's reading to agree on one word."""
import sys, subprocess, itertools
from collate import *
PC = ROOT + '/src/content/pieces/'
BIN = os.environ.get('FRSPELL', IA + 'frspell')
def spell(ws):
    return set(subprocess.run([BIN], input='\n'.join(sorted(ws)), capture_output=True, text=True, check=True).stdout.split('\n')) - {''}
VOW = {'ï': ('i', 'î'), 'ü': ('û', 'u'), 'ä': ('â', 'a'), 'ö': ('ô',), 'ë': ('ê', 'é'), 'à': ('â',), 'ù': ('û',), 'ÿ': ('y',), 'ñ': ('n',), 'ò': ('ô',), 'å': ('â',)}
CONF = [('c','e'),('u','n'),('l','i'),('l','t'),('i','t'),('f','t'),('l','f'),('h','b'),('o','e'),('o','c'),('v','y'),('s','a'),('m','n'),('é','è'),('é','e'),('è','ê'),('é','ê'),('ê','e'),('q','g'),('r','n'),('j','i'),('z','s')]
def easy(w):
    """junk accents and ligatures only"""
    if w[:2] in ('ïi', 'iï'): return {w[1:].replace('ï', 'i')}
    out = set()
    pos = [i for i, c in enumerate(w) if c in VOW][:3]
    for ch in itertools.product(*[(w[i],) + VOW[w[i]] for i in pos]):
        s = list(w)
        for i, c in zip(pos, ch): s[i] = c
        s = ''.join(s); out |= {s, s.replace('aii', 'ai').replace('oii', 'oi').replace('aîi', 'aî').replace('aiî', 'aî')}
        for a, b in (('ââ','â'),('aâ','â'),('âa','â'),('ûû','û'),('uû','û'),('ûu','û')): out.add(s.replace(a, b))
    for s in list(out):
        for a, b in (('fl','ffi'),('fl','ffl'),('fi','ffi'),('fli','ffi'),('ffli','ffi'),('fii','ffi'),('fil','ffl')):
            for m in re.finditer(a, s):
                if not (a == 'fl' and b == 'ffi' and s[m.end():m.end()+1] == 'e'): out.add(s[:m.start()] + b + s[m.end():])
    return out - {w}
def near1(w):
    out = set()
    for i, c in enumerate(w):
        for a, b in CONF:
            if c == a: out.add(w[:i] + b + w[i+1:])
            if c == b: out.add(w[:i] + a + w[i+1:])
        if w[i:i+2] in ('rn', 'ni', 'in', 'nr', 'iu'): out.add(w[:i] + 'm' + w[i+2:])
        if w[i:i+2] in ('éè', 'èé', 'eé', 'ée', 'êé', 'éê', 'èê', 'êè'): out |= {w[:i] + v + w[i+2:] for v in 'éèê'}
    return out
cas = lambda new, old: new.upper() if old.isupper() and len(old) > 1 else new[:1].upper() + new[1:] if old[:1].isupper() else new
sim = lambda a, b: difflib.SequenceMatcher(None, flat(a), flat(b), autojunk=False).ratio()

LOG = json.load(open(IA + 'collation-log.json'))
NUM = 'vingt|trente|quarante|cinquante|soixante|quatre|dix|cent'
def whole_text(ks, lex, why):
    """Hyphens lost when lines were joined, over the whole text of the corrected pieces; and mends that spoiled a good word."""
    BOD = {k: body_of(PC + k + '.fr.md')[1] for k in ks}; cand = collections.defaultdict(list); allhy = collections.Counter()
    for k, b in BOD.items():
        allhy.update(m[0].lower() for m in re.finditer(r"[^\W\d_]+(?:-[^\W\d_]+)+", b))
    PAT = [r"(moi|toi|soi|lui|elle|elles|eux|nous|vous|là|ci)(mêmes?)", r"(quelques)(unes|uns)", rf"({NUM})(deux|trois|quatre|cinq|six|sept|huit|neuf|dix|onze|douze|treize|quatorze|quinze|seize|vingts?)",
           r"(au|par|ci|là)(dessus|dessous|delà|dehors|devant|dedans)", r"([^\W\d_]+[td])(ils?|elles?|on)", r"([^\W\d_]{2,}ez)(vous|les?|la|moi|nous)", r"([^\W\d_]{2,}ons)(nous|les?|la)", r"(avant|après)(propos|midi|garde|coup|dernier|hier)", r"(chefs?)(d'œuvre)",
           r"(peut)(être)", r"(grands?|petits?|petites?|arrière|beaux?|belles?|demi|demie|vice|sous|non|contre|social|garde|gardes|archi|anti|semi|ultra|sud|nord|haute?|basse?|nouveau|mi|rez|procès|tout|toute|libre|franc|porte|celui|celle|ceux|celles|c'est|est)([^\W\d_]{2,})"]
    for k, b in BOD.items():
        for m in re.finditer(r"[^\W\d_]+(?:['’]œuvre)?", b):
            w = m[0]; l = apos(w.lower())
            if len(l) < 5: continue
            for i, q in enumerate(PAT):
                z = re.fullmatch(q, l)
                if z and (i < 4 or i == 8 or allhy[z[1] + '-' + z[2]] >= 2): cand[l].append((k, m.start(), w, len(z[1]), i)); break
            z = re.fullmatch(r"([A-ZÀ-Ý][a-zà-ÿ]{2,})([A-ZÀ-Ý][a-zà-ÿ]{2,})", w)
            if z and allhy[(z[1] + '-' + z[2]).lower()] >= 1: cand['!' + w].append((k, m.start(), w, len(z[1]), 99))
    D = spell({l for l in cand if l[0] != '!'}); out = []
    for l, S in cand.items():
        if l in D: continue
        for k, at, w, c, i in S:
            why['lost hyphen'] += 1; b = BOD[k]; out.append([k, at, w, w[:c] + '-' + w[c:], 'lost hyphen', '', b[max(0, at-25):at], b[at+len(w):at+len(w)+20], '', 0, None])
    for k in LOG:
        for at, o, n, d, vol, leaf, num in LOG[k]:      # par > pai', sur > siu'
            if d == 'fix' and re.search(r"[a-zà-ÿ]{2}i?['’](?=[a-zà-ÿ]{2})|\b(?:siu|pom)['’]|\bàme\b", n) and '\n' not in o and not re.search(r"(?i)\b(qu|jusqu|lorsqu|puisqu|quoiqu|aujourd|presqu|quelqu|entr|grand|chefs? ?d|prud)['’]", n) and all(x in W.findall(n.lower()) or len(x) > 3 for x in W.findall(o.lower())[:1]) and BOD[k][at:at+len(n)] == n and o in (re.sub(r"i?['’]", 'r', n), re.sub(r"iu['’]", 'ur', n), re.sub(r"om['’]", 'our', n)) or n == "l'àme fraîche":
                why['spoiled mend undone'] += 1; out.append([k, at, n, o if n != "l'àme fraîche" else "l'âme fraîche", 'spoiled mend undone', '', BOD[k][max(0, at-25):at], '', vol, leaf, num])
    return out

def main(apply):
    U = json.load(open(IA + 'unsettled.json')); lex = json.load(open(IA + 'agreed-words.json')); T = collections.defaultdict(set); ask = set()
    toks = lambda s: [w for w in W.findall(apos(s)) if len(w) > 1]
    joins = lambda o: [(m, m[1] + m[2]) for m in re.finditer(r"([^\W\d_]{2,})\s?-(?!\w).{0,14}?(?<![^\W\d_])([^\W\d_]{2,})(?=\W*$)", o, re.S)]
    for x in U:
        for w in toks(x[2]) + toks(x[3]): ask |= {w, w.lower()}
        for w in toks(x[2]):
            l = w.lower(); ask |= easy(l) | (near1(l) if len(l) > 3 else set())
        ask |= {j.lower() for _, j in joins(x[2])}
    D = spell(ask); V = lambda w: w in D or w.lower() in D or lex.get(w.lower(), 0) >= 8
    B, out, why = {}, [], collections.Counter()
    for k, at, o, n, before, after, vol, leaf, num in U:
        w = toks(o); nt = {t.lower() for t in toks(n)}; new = None; r = 'open'
        junk = re.search(r"[|\\{}<>~^_£€§@#%•■►+=]|\d[^\W\d]|[^\W\d]\d", o)
        if '*' in o: r = 'markup, left'
        elif w and all(V(t) for t in w) and not junk and '\n' not in o and not re.search(r'-\s', o) and not re.search(r'[a-zà-ÿ][A-ZÀ-Ý]', o): r = 'fine as it is'
        elif not n.strip():
            edge = '\n' in before[-2:] or '\n' in after[:2] or not before.strip(); q = o.split()
            bits = [t for t in W.findall(o)]
            if edge and len(o) <= 14 and all(not V(t) or len(t) <= 2 for t in bits) and not re.search(r'[()«»—:]|[IVX]{2,}', o) and not (len(bits) == 1 and len(bits[0]) > 4) \
               and not any(1400 <= int(d) <= 1999 for d in re.findall(r'\d+', o)) and not re.search(r"(?i)(pages?|num[ée]ros?|n°|articles?|p\.|et|à|cahiers?|francs?|,|\d)\s*$", before): new, r = '', 'stray mark out'
        elif flat(o) == flat(n) and w:
            c = re.sub(r'(?<=[a-zà-ÿ]{2})(?=[A-ZÀ-Ý][a-zà-ÿ]{2})', '-', o)
            if c != o and re.search(r'[a-zà-ÿ]\s?-\s?[A-ZÀ-Ý]', n) and '\n' not in o: new, r = c, 'compound hyphen'
            elif '\n' not in o and not junk and not before.rstrip().endswith('-') and not all(V(t) for t in w) and all(lex.get(t.lower(), 0) >= 3 for t in toks(n)) and len(n.split()) == len(o.split()) + 1 and '-' not in n and all(V(t) for t in toks(n)) and all(len(t) > 1 or t in 'aàyAÀôl' for t in W.findall(n)):
                q = re.sub(r'\s+([;:!?.,])', r'\1', n); new, r = (q, 'words parted') if re.sub(r'\s', '', q) == re.sub(r'\s', '', o) else (None, 'open')
        if new is None and r == 'open' and w:
            J = joins(o)
            if len(J) == 1 and V(J[0][1]) and not (V(J[0][0][1]) and V(J[0][0][2])) and sim(J[0][1], n) > .7:
                m, j = J[0]; j = j if m[2].isupper() else m[1] + m[2].lower(); pre = o[:m.start()]; mid = m[0][len(m[1]):-len(m[2])]
                if all(not V(t) or len(t) < 4 for t in toks(mid)): new, r = pre + j + o[m.end():], 'word rejoined'
            else:
                bad = [t for t in w if not V(t)]
                if len(bad) == 1 and '\n' not in o and not re.search(r"[|\\{}<>~^_£€§@#%•■►+=]", o) and apos(o).count(bad[0]) == 1:
                    t = bad[0]; l = t.lower(); E = {c for c in easy(l) if V(c)}; N = {c for c in near1(l) if len(l) > 3 and (c in D)}
                    pick = None
                    if E & nt: pick, r = max(E & nt, key=lambda c: lex.get(c, 0)), 'accents, both agree'
                    elif N & nt and len(N & nt) == 1: pick, r = (N & nt).pop(), 'letter, both agree'
                    elif E:
                        s = sorted(E, key=lambda c: -lex.get(c, 0))
                        if len(s) == 1 or lex.get(s[0], 0) > 10 * max(1, lex.get(s[1], 0)): pick, r = s[0], 'accents, dictionary'
                    elif len(N) == 1 and not t[0].isupper() and l not in nt:
                        c = next(iter(N))
                        if lex.get(c, 0) >= 5 and max([sim(c, z) for z in nt] + [0]) > max([sim(l, z) for z in nt] + [0]): pick, r = c, 'letter, dictionary'
                    if pick:      # names keep their own spelling; l > i and the like must give a word the corpus uses
                        cap = t[:1].isupper()
                        if cap and r.startswith('letter') and (lex.get(pick, 0) < 10 or sum(map(ord, pick)) and len(flat(plain(pick))) == len(flat(plain(t))) and plain(pick) == plain(t) and unicodedata.normalize('NFD', pick).count('\u0301') + unicodedata.normalize('NFD', pick).count('\u0300') <= unicodedata.normalize('NFD', l).count('\u0301') and lex.get(pick, 0) < 40): pick = None
                        elif not cap and r == 'letter, both agree' and plain(pick) != plain(l) and lex.get(pick, 0) < 20 and {'l','i'} >= {c for a, b in zip(l, pick) if a != b for c in (a, b)}: pick = None
                        elif r.startswith('letter') and plain(pick) == plain(l) and l == plain(l) and lex.get(pick, 0) < 3: pick = None
                        elif r == 'accents, dictionary' and re.search('[üöäë]', l) and (cap or l == 'für' or lex.get(pick, 0) < 5): pick = None
                    if pick: new = apos(o).replace(t, cas(pick, t)) if t in o else None
                    if new is None: r = 'open'
        why[r] += 1
        if new is not None and new != o: out.append([k, at, o, new, r, n, before[-25:], after[:20], vol, leaf, num])
    out += whole_text({k for k in LOG}, lex, why)
    seen, keep = {}, []
    for x in sorted(out, key=lambda x: (x[0], x[1], -len(x[2]))):
        if x[1] < seen.get(x[0], -1): continue
        seen[x[0]] = x[1] + len(x[2]); keep.append(x)
    out = keep
    json.dump(out, open(IA + 'settled.json', 'w'), ensure_ascii=False); print(dict(why)); return out, D

if __name__ == '__main__':
    out, D = main(False); BK = {k: body_of(PC + k + '.fr.md')[1] for k in LOG}; assert all(BK[x[0]][x[1]:x[1]+len(x[2])] == x[2] for x in out); import random; random.seed(3)
    if '--apply' in sys.argv:
        assert not subprocess.run(['git', 'status', '--porcelain', '--', PC], cwd=ROOT, capture_output=True, text=True).stdout, 'pieces have uncommitted changes'
        G = collections.defaultdict(list); [G[x[0]].append(x) for x in out]
        for k, S in G.items():
            h, b = body_of(PC + k + '.fr.md'); q, pos = [], 0
            for x in S:
                lo, hi, n = x[1], x[1] + len(x[2]), x[3]
                if x[4] == 'stray mark out':
                    l = re.search(r'\s*$', b[:lo])[0]; rr = re.match(r'\s*', b[hi:])[0]
                    if l and rr and lo - len(l) >= pos: lo -= len(l); hi += len(rr); n = max(l, rr, key=lambda s: (s.count('\n'), len(s)))
                assert lo >= pos and '<' not in n; q += [b[pos:lo], n]; pos = hi
            new = ''.join(q) + b[pos:]; open(PC + k + '.fr.md', 'w', encoding='utf-8').write(h + new); assert body_of(PC + k + '.fr.md') == (h, new)
        print('written', len(out), 'changes in', len(G), 'pieces'); sys.exit()
    G = collections.defaultdict(list); [G[x[4]].append(x) for x in out]
    for g, S in G.items(): print(f'\n## {g} {len(S)}\n', ' | '.join((f'{x[6][-12:]!r}+' if x[4].startswith('stray') else '') + f'{x[2]!r}>{x[3]!r}~{x[5][:25]!r}' for x in random.sample(S, min(60, len(S)))))
