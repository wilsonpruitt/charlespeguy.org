#!/usr/bin/env python3
"""Put back words our French lacks and archive.org's reading of the same page has.
Dry by default -> raw/ia/restore-dry.json; --apply writes src/ and the undo log raw/ia/restored-log.json.
Entry: [piece, at, old, new, kind, before, after, vol, n, page]. Offsets count without page marks."""
import subprocess
from multiprocessing import Pool
from collate import *
from apply_spots import habits, house
PC = ROOT + '/src/content/pieces/'
SKIP = re.compile(r'jean-christophe')          # our text is a later edition than the cahier: do not blend the two
CAPS = re.compile(r"[A-ZÀ-ÝŒ][A-ZÀ-ÝŒ'’.-]{2,}[,.:]?$")
ROM = re.compile(r'[ivxlcdmIVXLCDM]+[.,)]?$')
def zfix(t):
    """archive.org's commonest slips, in a token we are about to take over"""
    t = re.sub(r'^\([il]\)', '(1)', t); t = re.sub(r"^\(([2-9])\)", r'(\1)', t)
    if re.search(r'\d', t) and re.fullmatch(r"[\dioIlJySçÇ.,;:()»-]+", t): t = re.sub('[ilIJ]', '1', t).replace('o', '0').replace('y', '7').replace('ç', '4').replace('Ç', '4')
    if t in ('h)', 'li)'): return 'b)'
    m = re.match(r"[VY]([A-ZÀ-ÝŒ][a-zà-ÿ]{2,}.*)", t)
    if m: return "l'" + m[1]
    m = re.match(r"([VYTP])([A-ZÀ-Ýa-zà-ÿœŒ][a-zà-ÿ]{3,}.*)", t)
    if m and m[2].split("'")[0] and t.strip('.,;:!?») ') not in KNOWN and (m[2].strip('.,;:!?») ') in KNOWN or m[2].strip('.,;:!?») ').lower() in KNOWN): t = "l'" + m[2]
    return {'11': 'Il', 'im': 'un', 'ime': 'une', 'mie': 'une', 'délia': 'della', 'cpii': 'qui', 'cpie': 'que', 'jDlus': 'plus'}.get(t, t)
KNOWN = set()
SHORT = set("à y a o de du le la les un en et ou où ne ni se sa si ce ça çà là il on me te tu ma ta au eh ah oh va vu dû du es sur par pas or nu né as ai eu tel dès qu lu mu us an ils ms ns st ii iv vi ix xi xv xx co mr dr mm".split())
sim = lambda a, b: difflib.SequenceMatcher(None, a, b).ratio()
def tk(s, off=0): return [(m[0], m.start() + off, m.end() + off, plain(m[0])) for m in TOK.finditer(s)]
def one(a):
    k, P, lex, known = a; KNOWN.clear(); KNOWN.update(known); b = body_of(PC + k + '.fr.md')[1]; hb = habits(b); out, held = [], []
    pw = [t[3] for t in tk(b) if t[3]]; big = collections.Counter(zip(pw, pw[1:])); tri = set(zip(pw, pw[1:], pw[2:]))
    H = [norm(p['head'] or '') for p in P]; V = lambda w: w in known or w.lower() in known or lex.get(w.lower(), 0) >= 3
    ztf = collections.Counter(t.strip('.,;:') for p in P for t in ' '.join(p['lines']).split())
    for n, (p, s, e) in enumerate(spans(k, P, b)):
        heads = {h for h in H[max(0, n-3):n+4] if len(h) > 4}
        A = [t for t in tk(b[s:e], s) if t[3] or '&' in t[0]]; Z = []
        for li, l in enumerate(p['lines']):
            if len(l) < 70 and re.search(r"(?:^|\w[.,]?) ?— ?(?:\d{1,2}|[ilI1a-z]{1,3})[.,]?\W*$", l) and re.search(r'^\W*\d|\. ?— ', l): continue   # printer's sheet mark
            for ti, m in enumerate(l.split()): Z.append((m, ti == 0, plain(m) or ('&' if '&' in m else ''), li))
        if not A or not Z: continue
        ZI = [i for i, z in enumerate(Z) if z[2]]
        sm = difflib.SequenceMatcher(None, [t[3] or '&' for t in A], [Z[i][2] for i in ZI], autojunk=False); ops = sm.get_opcodes()
        if sum(j - i for t, i, j, x, y in ops if t == 'equal') < .5 * min(len(A), len(ZI)): held.append((k, 'page does not match', p['vol'], p['n'], len(ZI))); continue
        verse = lambda at: (lambda L: len(L) > 3 and sum(len(x) < 62 and x[:1].isupper() for x in L) > .7 * len(L))([x for x in b[max(0, at-300):at+300].split('\n')[1:-1] if x.strip()])
        for q, (t, i, j, x, y) in enumerate(ops):
            if t not in ('insert', 'replace'): continue
            lo_eq = ops[q-1][2] - ops[q-1][1] if q else 0; hi_eq = ops[q+1][2] - ops[q+1][1] if q + 1 < len(ops) else 0
            first, last = q == 0, q == len(ops) - 1
            z0 = ZI[x]; z1 = (ZI[y] if y < len(ZI) else len(Z)); R = Z[z0:z1]
            if not first and x > 0:              # marks standing between: leave them to our text
                while len(R) > 1 and not R[-1][2] and not re.search(r'[»)!?]', R[-1][0]): R = R[:-1]; z1 -= 1
            raw = ' '.join(r[0] for r in R); W1 = [r[2] for r in R if r[2]]; nw = len(W1); ref = (k, p['vol'], p['n'], raw[:160])
            if t == 'replace':      # peel off the words that are the same but misread by one side; what is left may simply be missing
                O = A[i:j]; i2, j2, R2 = i, j, list(R)
                while i2 < j2 and R2 and (not R2[0][2] or sim(A[i2][3], R2[0][2]) >= .6 and len(R2[0][2]) > 1):
                    i2 += bool(R2[0][2]); R2.pop(0)
                back = 0
                while i2 < j2 and R2 and (not R2[-1][2] or sim(A[j2-1][3], R2[-1][2]) >= .6 and len(R2[-1][2]) > 1):
                    j2 -= bool(R2[-1][2]); R2.pop(); back += 1
                if i2 == j2 and R2 and any(u[2] for u in R2) and j2 > 0:
                    t, i, j, R = 'insert', i2, j2, R2; z1 -= back; first = first and i == 0; last = last and not back
                    raw = ' '.join(u[0] for u in R); W1 = [u[2] for u in R if u[2]]; nw = len(W1); ref = (k, p['vol'], p['n'], raw[:160]); lo_eq += 1; hi_eq += 1
            if t == 'replace':
                O = A[i:j]; ow = [o[3] for o in O]
                junk = lambda o: any(len(w) > 1 and not V(w) for w in W.findall(apos(o[0]))) or len(o[3]) <= 2 or o[3].isdigit()
                if not (nw > len(O) and all(o[3] in W1 or junk(o) for o in O)): 
                    if nw > len(O) + 2: held.append((*ref, 'ours differs: ' + b[O[0][1]:O[-1][2]][:80]))
                    continue
                if nw - len(O) < 1 or any(junk(o) and re.search(r'\d{2}', o[0]) for o in O) and nw < 3: continue
                at, old = O[0][1], b[O[0][1]:O[-1][2]]
                if re.search(r'(?m)^#|[*|<\[]', old): held.append((*ref, 'markup in ours')); continue
            else: at = A[i][1] if i < len(A) else A[-1][2]; old = ''
            if any(len(plain(raw)) < 1.6 * len(h) and difflib.SequenceMatcher(None, norm(raw), h).ratio() > .62 for h in heads): continue
            if re.fullmatch(r'[\W\d_]*\w{0,2}[\W\d_]*', raw) and (first or last): continue
            if re.search(r'cahiers? de la|s[ée]rie$', raw) and nw < 9 and (first or last): continue
            if re.search(r"— ?\d{1,2}\.?$|\w'\d|^I\W*$|^\W*\d \d", raw) and nw < 9: continue
            if any(len(w) <= 2 and w.isalpha() and w.lower() not in SHORT and not ROM.match(w) for u in R for w in [re.sub(r'\W', '', zfix(u[0]))] if "'" not in u[0] and '’' not in u[0] and ')' not in u[0] and '.' not in u[0]) and nw < 9: held.append((*ref, 'doubtful reading')); continue
            sp = bool(CAPS.match(R[0][0])) and R[0][1] and nw <= 8
            fixed = k in FIXED; nz = [re.sub(r'\W', '', zfix(u[0])) for u in R if u[2]]
            if t == 'insert':       # half of a hyphenated or run-together word next to it
                pv, nx = (A[i-1] if i else None), (A[i] if i < len(A) else None)
                hit = lambda o, w, f: o and getattr(o[3], f)(w) and (len(w) > 3 or not all(V(u) for u in W.findall(apos(o[0]))) or '-' in o[0] or "'" in apos(o[0]))
                if W1 and (hit(pv, ''.join(W1), 'endswith') or hit(nx, ''.join(W1), 'startswith')): continue
                if nw > 1 and hit(nx, W1[-1], 'startswith') and nx[3] != W1[-1]: held.append((*ref, 'half a word')); continue
                if nw > 1 and hit(pv, W1[0], 'endswith') and pv[3] != W1[0]: held.append((*ref, 'half a word')); continue
            if re.fullmatch(r"\W*[VYTPUKHJ]\W*", raw): continue
            seg = lambda o, e: (re.findall(r"[^\W_]+", o[0]) or [''])[e] if o else ''
            if t == 'insert' and nw == 1:
                w = plain(raw)
                if pv and re.search(r"\w[^\w'’-]+\w", pv[0]) and sim(plain(seg(pv, -1)), w) >= .5 or nx and re.search(r"\w[^\w'’-]+\w", nx[0]) and sim(plain(seg(nx, 0)), w) >= .5: continue
                if nx and len(w) > 1 and sim(nx[3], w) >= .8 or pv and len(w) > 1 and sim(pv[3], w) >= .8: held.append((*ref, 'already beside it')); continue
                if re.fullmatch(r'\W*1\W*', raw) and '(' not in raw or raw in ('a', 'I') and b[:at].rstrip()[-1:] == '«': continue
                if re.fullmatch(r'\W*\d+\W*', raw) and p['num'] and re.sub(r'\D', '', raw) == str(p['num']): continue
            if nw < 5 and re.search(r"(^|\s)[VYTP]\s+[A-Za-zÀ-ÿ]", raw): held.append((*ref, 'marks in the reading')); continue
            if nw < 40 and re.search(r"\d[A-Za-z()]+'?\d|\(\)", ' '.join(zfix(u[0]) for u in R)): held.append((*ref, 'marks in the reading')); continue
            if re.search(r"(^|\s)\S+ ?— ?(?:\d{1,2}|[ilI1a]{1,3})[.,]?\W*$", raw) and (last or nw < 5): held.append((*ref, "printer's sheet mark")); continue
            if t == 'replace' and nw < 4 and any(len(u[2]) == 1 and u[2].isalpha() for u in R): continue
            if t == 'insert' and nw > 1:       # the same words standing just past the page break
                q0 = A[i][1] if i < len(A) else A[-1][2]; w = plain(raw)
                if sim(plain(b[q0:q0+int(len(raw)*1.6)+10])[:len(w)], w) > .7 or sim(plain(b[max(0, q0-int(len(raw)*1.6)-10):q0])[-len(w):], w) > .7: held.append((*ref, 'already beside it')); continue
            digits = sum(bool(re.search(r'\d', u)) for u in nz)
            if nw > 2 and digits > nw / 2 or re.search(r"\d[A-Za-z]{1,2}[.,]?(?= |$)|\d['’()]\S*\d|\d\(|\bi[gj8]\S*|[a-zà-ÿ][A-ZÀ-Ý]|(?<![(\w])[A-ZÀ-Ý]?[i-zA-Z]\)", ' '.join(re.sub(r"^[ldLD]'", '', zfix(u[0])) for u in R if not re.fullmatch(r'\W*\d+(?:er|re|me|e|fr|h|°)\W*', u[0]))) and nw < 40: held.append((*ref, 'marks in the reading')); continue
            if sp:
                nm = R[0][0].strip('.,;:'); 
                if not fixed or ztf[nm] < 3 and not re.match(r'(CHAPITRE|ARTICLE|SC[ÈE]NE|ACTE|TITRE|[IVX]{1,5}\b)', R[0][0]) or re.fullmatch(r"[LXVIU]+\W*", raw) and len(nm) > 4: held.append((*ref, 'heading or name, unsure')); continue
            if not fixed and nw < 3 and re.search(r'\)$|^\W*\d+\W*$|^[A-ZÀ-Ý]{2,}', raw): held.append((*ref, 'marker in a clean piece')); continue
            # quality
            ws = [w for r in R for w in W.findall(apos(zfix(r[0]))) if len(w) > 1]; ok = sum(V(w) or bool(CAPS.match(w)) and V(w.capitalize()) or bool(ROM.match(w)) for w in ws)
            if ws and ok < (.9 if nw > 25 else .86 if nw > 8 else 1) * len(ws) and not (sp and ztf[R[0][0].strip('.,;:')] >= 4) and not (nw == 1 and ztf[raw.strip('.,;:')] >= 5): held.append((*ref, 'doubtful reading')); continue
            bad = [u for u in R if re.search(r"[|\\{}<>~^_£€•■►*=%@#\[\]]|[a-zà-ÿ][A-ZÀ-Ý][a-z]|^J$|[a-z]\d|\d[a-z]{2}", zfix(u[0])) and not re.search(r'\d(?:er|me|fr)\b', u[0])]
            if any(re.search('[<>]', u[0]) for u in bad) or len(bad) > nw / 40: held.append((*ref, 'marks in the reading')); continue
            # already in the piece?
            if nw >= 3:
                g = list(zip(W1, W1[1:], W1[2:])); f = sum(u in tri for u in g) / len(g)
                if k in FIXED and nw < 25:      # an exact phrase may recur elsewhere; what matters is whether it stands near this page
                    nb = [u[3] for u in A]; lo2 = tk(b[max(0, s-1500):s]) + tk(b[e:e+1500]); nb = set(zip(nb, nb[1:], nb[2:])) | set(zip(*[[u[3] for u in lo2][q:] for q in range(3)])); f = sum(u in nb for u in g) / len(g)
                if f > (.34 if nw > 5 else 0) and not sp: held.append((*ref, 'already in the piece')); continue
            elif not sp:
                near = [o[3] for o in A[max(0, i-6):j+6]]
                if any(w in near and len(w) > 3 for w in W1): held.append((*ref, 'already beside it')); continue
            if nw < 4 and (first or last) and not (R[0][1] and (z1 >= len(Z) or Z[z1][1])): continue
            if nw < 4 and not (first or last) and (min(lo_eq, hi_eq) < 2 and not (lo_eq + hi_eq > 8 and min(lo_eq, hi_eq) >= 1)): held.append((*ref, 'weak footing')); continue
            if nw == 1 and not sp:
                w = re.sub(r'\W', '', R[0][0])
                if len(w) == 1 and w not in 'àyaAÀ&' and not w.isdigit() and not re.fullmatch(r'\(?[a-h]\)', R[0][0]) and w not in 'XVIMC': continue
                if re.search(r'-$', b[:at].rstrip()[-1:] or ' '): continue
            if re.search(r'\w-$', raw) and last: 
                if nw < 4: continue
                R = R[:-1] if not b[at:].lstrip()[:1].islower() else R
                if re.search(r'\w-$', R[-1][0]): held.append((*ref, 'cut by the page turn')); continue
            # text, with their line and paragraph breaks
            vs = verse(at); br = '\n' if vs else '\n\n'; T = ''
            for m, r in enumerate(R): T += ('' if m == 0 else br if r[1] else ' ') + zfix(r[0])
            T = re.sub(r"(?m)^([A-ZÀ-ÝŒ]{4,}\.?) (?=[A-ZÀ-Ý][a-zà-ÿ' ])", r'\1\n\n', T) if sp else T
            if vs and nw > 3: T = re.sub(r"(?<=[,;:.!?]) (?=[A-ZÀ-Ý][a-zà-ÿ' ])", '\n', T)
            parts = re.split(r'(\n+)', T); T = ''.join(house(u, hb) if u.strip() else u for u in parts); T = re.sub(r"(?<=[a-zé]) [I1l]$", '!' if not hb['semi'] else ' !', T)
            T = re.sub(r"\b([ldnsjcm]|qu) ?(['’]) ", r'\1\2', T)
            T = re.sub(r'(?<=[^\W\d_])- (?=[^\W\d_])', '-', T); T = re.sub(r'([,;:.])[ ]?(?:[,;:]|(?<=[,;:])\.)', r'\1', T)
            T = re.sub(r'\b111-(?=\d)', 'III-', T); T = re.sub(r'(?<=\s)[iI] »', '1 »', T); T = re.sub(r'(?<=\s)a »(?=\s*$|\s*\n)', '2 »', T); T = re.sub(r'(?m)^gj ', 'g) ', T)
            if re.search(r"-\)|'[a-z\d]-|[a-z]'\)|\d['’]\S", T): held.append((*ref, 'marks in the reading')); continue
            if apos(T.strip()) == apos(old): continue
            if t == 'replace' and flat(T) == flat(old) and ('-' in old or re.sub(r'\s', '', apos(T)) == re.sub(r'\s', '', apos(old)) and good(old, lex)): continue
            if t == 'insert' and nw < 3 and i < len(A) and i and re.sub(r'\W', '', T) in re.sub(r'\W', '', b[A[i-1][2]:A[i][1]]) and re.sub(r'\W', '', T): continue
            if t == 'insert':
                bl = '\n' in b[A[i-1][2]:at] if 0 < i < len(A) else i == 0; 
                B4 = br if R[0][1] and not (first and at == s and False) else ' '; AF = br if z1 >= len(Z) or Z[z1][1] else ' '
                note = bool(re.match(r'\(\d\)', T)) and last
                if note: B4 = AF = '\n\n'
                if sp: B4 = AF = '\n\n'
                if i < len(A):
                    # stand after any mark that closes our previous word's line, before our next word
                    pre = b[A[i-1][2] if i else s:at]; cut = re.search(r'\s*$', pre)[0]; at0 = at - len(cut); old = cut
                    if i < len(A) and re.search(r'(?m)^#', b[b.rfind('\n', 0, at)+1:A[i][1]] or ''): held.append((*ref, 'beside a heading')); continue
                    lead = B4 if at0 > 0 else ''; keep = '\n\n' if '\n\n' in cut and not (B4 == ' ' and AF == ' ') else None
                    new = (B4 if not (keep and B4 == '\n') else B4) + T + AF; at = at0
                    if i == 0: new = (cut if '\n' in cut else '') + T + AF; new = new if '\n' in cut or not cut else ' ' + new
                else:
                    if note and not fixed:      # running text here is not broken by pages: the note goes after the paragraph
                        at = (b.find('\n\n', at) + len(b)) % len(b) if b.find('\n\n', at) >= 0 else len(b)
                    tail = re.match(r"[^\w\s]*", b[at:])[0]; at += len(tail); new = B4 + T; old = ''
                    rest = b[at:at+2]; new += '' if rest[:1] in ('\n', '') else AF
            else: new = T
            if re.search(r'(?m)^#', b[b.rfind('\n', 0, at)+1:at+1]) : held.append((*ref, 'beside a heading')); continue
            kind = 'speaker' if sp else 'note' if re.match(r'\s*\(\d\)', new) and nw > 2 else 'replace' if t == 'replace' else 'word' if nw < 3 else 'passage'
            out.append([k, at, old, new, kind, b[max(0, at-50):at], b[at+len(old):at+len(old)+40], p['vol'], p['n'], p['num'], nw])
    return out, held
FIXED = set(json.load(open(IA + 'collation-log.json')))
def main(apply):
    by = {k: L for k, L in pages().items() if not SKIP.search(k)}; lex = json.load(open(IA + 'agreed-words.json'))
    ws = {w for L in by.values() for p in L for l in p['lines'] for w in W.findall(apos(l))}; ws |= {w[1:] for w in ws if w[0] in 'VYTP' and len(w) > 4}; ws |= {w.capitalize() for w in ws}
    r = subprocess.run([IA + 'frspell'], input='\n'.join(sorted(ws)), capture_output=True, text=True).stdout.split('\n'); known = set(r)
    with Pool(8) as P: R = P.map(one, [(k, L, lex, known) for k, L in by.items()], chunksize=2)
    out, held = [x for r in R for x in r[0]], [x for r in R for x in r[1]]; keep, end = [], {}
    for x in sorted(out, key=lambda x: (x[0], x[1])):
        if x[1] < end.get(x[0], 0) or keep and keep[-1][0] == x[0] and keep[-1][1] == x[1]: held.append((x[0], x[7], x[8], x[3][:100], 'overlap')); continue
        end[x[0]] = x[1] + len(x[2]); keep.append(x)
    print(len(keep), 'restorations in', len({x[0] for x in keep}), 'pieces,', sum(x[10] for x in keep), 'words', dict(collections.Counter(x[4] for x in keep)))
    print('held', dict(collections.Counter(h[-1].split(':')[0] if isinstance(h[-1], str) else h[1] for h in held)))
    json.dump(held, open(IA + 'restore-held.json', 'w'), ensure_ascii=False, indent=0); json.dump(keep, open(IA + 'restore-dry.json', 'w'), ensure_ascii=False, indent=0)
    if not apply: return
    LOG = IA + 'restored-log.json'; assert not os.path.exists(LOG), 'already applied once: the offsets no longer hold'
    g = collections.defaultdict(list); [g[x[0]].append(x) for x in keep]; new = {}
    for k, L in g.items():
        h, b = body_of(PC + k + '.fr.md'); o = b
        for x in reversed(L): assert b[x[1]:x[1]+len(x[2])] == x[2], x; b = b[:x[1]] + x[3] + b[x[1]+len(x[2]):]
        c, d = b, 0                                            # undo everything on a copy: must give back the text exactly
        for x in L: c = c[:x[1]] + x[2] + c[x[1]+len(x[3]):]
        assert c == o, k; hd = lambda s: re.findall(r'(?m)^#+ .*', s); assert hd(b) == hd(o), k; new[k] = h + b
    json.dump(keep, open(LOG, 'w'), ensure_ascii=False, indent=0)
    json.dump([x for x in keep if re.search(r'\d', x[3])], open(IA + 'restored-figures.json', 'w'), ensure_ascii=False, indent=0)
    for k, s in new.items(): open(PC + k + '.fr.md', 'w', encoding='utf-8').write(s)
    print('written', len(new), 'pieces; reversal and headings checked in each;', sum(bool(re.search(r'\d', x[3])) for x in keep), 'additions hold a figure')
if __name__ == '__main__': main('--apply' in sys.argv)
