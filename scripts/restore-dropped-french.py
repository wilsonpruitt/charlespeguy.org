#!/usr/bin/env python3
"""Put back French that denoise-fr-pieces.py (May 2026) deleted (COMPLETION-PLAN.md v3, gate B1).

Each current .fr.md is aligned word by word with the first import (git 17f32a1). Where the import
has words between two aligned words and the current file has none, those words are candidates:
  line    whole short lines ("programme.", "Chers camarades,", speaker names)
  word    two-letter words and ordinals stripped from inside a line ("pu", "dû", "1er")
Running heads, page numbers and scanner noise are left out. Nothing in the current file is removed.

  restore-dropped-french.py [--write] [--log FILE] [piece-prefix ...]
"""
import bisect, collections, io, json, pathlib, re, subprocess, sys, tarfile
from multiprocessing import get_context

ROOT = pathlib.Path(__file__).resolve().parent.parent
P = "src/content/pieces/"
BASE = "17f32a1"
AFTER = "eb6150c"  # the corpus as the May clean-up left it
MAX_GAP = 25  # original lines; a longer gap is a deliberate cut, not a dropped line
SHORT = set("""a à y ô o ai an as au ah bu ça ce ci de du dû eh en es et eu fi ha hé ho il je là la le lu lui ma me mû na ne
né ni nu on or ou où oh pu sa se si su ta te tu un us va vu ès les des une que qui est son sur par pas aux ont ces
ses mes tes mon ton nos vos ils mal roi loi foi fin fut dit mot six dix peu mai art bas bon car cas cri cru dès dos
duc eau été feu fer fil fit fou gré hui ici jeu mer mis moi mur nez nom non nul nue nus oui our ouï pis plu pli peu
pur put rue sac sec sel ses soi sol sot sud sûr tel tôt toi ton tue une uns ute vie vif vin vit vol voi vos vrai vue
lit lot lieu âge âme île air ami and tas tir tort tos tous dû dus due bel but bal arc axe égo ère ose osé oser ira
irai mil non nés née eue eus eut hors sens sou sus sue rit ris rien riz rat pan pot pré près prix pus lus lue mme
mlle mr st ste""".split())
INLINE = set("pu su dû vu lu va eu ça né nu bu mû or là ci fi hé ès tu ii iii iv vi vii ix xi xv xx mm".split())
WORD = re.compile(r"[a-zà-ÿœæ]+", re.I)
TERMINAL = re.compile(r"[.!?…»\"][)»\"]*$")

def norm(t): return "".join(re.findall(r"[a-z0-9à-ÿœæ]", t.lower()))
def split_fm(t):
    m = re.match(r"---\n.*?\n---\n", t, re.S); return m[0], t[m.end():]

def base_files(rev=BASE):
    raw = subprocess.run(["git", "archive", rev, P], cwd=ROOT, capture_output=True, check=True).stdout
    tf = tarfile.open(fileobj=io.BytesIO(raw))
    return {pathlib.Path(m.name).name[:-6]: split_fm(tf.extractfile(m).read().decode())[1]
            for m in tf if m.name.endswith(".fr.md")}

class Toks:
    def __init__(s, text):
        s.text, s.w, s.a, s.b, s.ln = text, [], [], [], []
        starts = [0] + [m.end() for m in re.finditer("\n", text)]
        for m in re.finditer(r"\S+", text):
            n = norm(m[0])
            if n:
                s.w.append(n); s.a.append(m.start()); s.b.append(m.end()); s.ln.append(bisect.bisect_right(starts, m.start()) - 1)

def align(O, N):
    """Matched (o, n) index pairs: unique 4-grams, longest increasing run, then grown word by word."""
    def grams(w):
        d = {}
        for i in range(len(w) - 3):
            k = tuple(w[i:i + 4]); d[k] = -1 if k in d else i
        return d
    go, gn = grams(O.w), grams(N.w)
    pts = sorted((i, gn[k]) for k, i in go.items() if i >= 0 and gn.get(k, -1) >= 0)
    tails, idx, prev = [], [], [None] * len(pts)
    for p, (_, n) in enumerate(pts):
        j = bisect.bisect_left(tails, n)
        if j == len(tails): tails.append(n); idx.append(p)
        else: tails[j] = n; idx[j] = p
        prev[p] = idx[j - 1] if j else None
    run, p = [], idx[-1] if idx else None
    while p is not None: run.append(pts[p]); p = prev[p]
    run.reverse()
    m = {}
    lo_n = -1; lo_o = -1
    for o, n in run:
        for k in range(4):
            if o + k > lo_o and n + k > lo_n: m[o + k] = n + k; lo_o, lo_n = o + k, n + k
    pairs = sorted(m.items()); out = []
    for q, (o, n) in enumerate(pairs):
        out.append((o, n))
        eo, en = pairs[q + 1] if q + 1 < len(pairs) else (len(O.w), len(N.w))
        i, j = o + 1, n + 1
        while i < eo and j < en and O.w[i] == N.w[j]: out.append((i, j)); i += 1; j += 1
        back = []; x, y = eo - 1, en - 1
        while x >= i and y >= j and O.w[x] == N.w[y]: back.append((x, y)); x -= 1; y -= 1
        # greedy fill of what is left between, for text with many small losses
        while i <= x and j <= y:
            hit = next((d for d in range(i, min(x + 1, i + 12)) if O.w[d] == N.w[j] and
                        (d == i or (d + 1 <= x and j + 1 <= y and O.w[d + 1] == N.w[j + 1]))), None)
            if hit is None: j += 1; continue
            out.append((hit, j)); i, j = hit + 1, j + 1
        out += reversed(back)
    return out

def heads(text, title_words):
    """Normalised running heads: short lines that recur beside page numbers, or repeat the title or author."""
    seen, paged = collections.Counter(), collections.Counter()
    L = [l.strip() for l in text.split("\n") if l.strip()]
    for i, l in enumerate(L):
        ws = [w.lower() for w in WORD.findall(l) if len(w) > 2]
        if not ws or len(ws) > 9: continue
        k = " ".join(ws); seen[k] += 1
        near = [L[i - 1] if i else "", L[i + 1] if i + 1 < len(L) else ""]
        if re.search(r"(^|\s)\d{1,3}\W*$|^\W*\d{1,3}\s", l) or any(re.fullmatch(r"\W*\d{1,3}\W*", x) for x in near): paged[k] += 1
    return {k for k, c in seen.items() if c >= 4 and (paged[k] / c >= .25 or set(k.split()) <= title_words)}

def is_head(words, H, title_words):
    k = [w for w in words if len(w) > 2]
    if not k: return False
    if " ".join(k) in H or set(k) <= title_words: return True
    return any(len(h.split()) > 1 and set(h.split()) <= set(k) and len(k) - len(h.split()) <= 2 for h in H)

def clean_line(l, V):
    """Trim margin noise from both ends; None if what remains is not plainly French."""
    l = re.sub(r"[|\\_~*#<>{}\[\]=+^°•■%$@]", " ", l)
    toks = l.split()
    def good(t):
        ws = [w.lower() for w in WORD.findall(t)]
        if re.search(r"\d", t): return bool(re.fullmatch(r"[(«]?\d{4}[.,;:)»]*|\d+(er|e|o)", t))
        return bool(ws) and all(w in SHORT or (len(w) > 3 and w in V) or (len(w) == 3 and V.get(w, 0) > 150)
                                or w in ("l", "d", "s", "n", "c", "j", "m", "t", "qu") and "'" in t.replace("’", "'") for w in ws)
    punct = lambda t: bool(re.fullmatch(r"[—–\-:;!?.…«»,()]+", t))
    while toks and not good(toks[0]) and toks[0] not in ("—", "–", "«", "-"): toks.pop(0)
    while toks and not good(toks[-1]) and toks[-1] not in ("»", "!", "?", ":", ";"): toks.pop()
    for i, t in enumerate(toks[:-1]):  # "complètes. . an:" — a sentence end, then scraps
        if TERMINAL.search(t) and all(len(norm(x)) <= 3 for x in toks[i + 1:]) and not any(good(x) and TERMINAL.search(x) for x in toks[i + 1:]):
            toks = toks[:i + 1] + [x for x in toks[i + 1:i + 2] if x == "»"]; break
    if not toks or not all(good(t) or punct(t) for t in toks): return None
    ws = [w.lower() for t in toks for w in WORD.findall(t)]
    if not any(len(w) >= 3 for w in ws): return None
    s = " ".join(toks)
    return re.sub(r"\s+([.,])", r"\1", s)

DRAMA = ("s02-c06", "s02-c08", "s03-c11", "s04-c08", "s04-c14", "s04-c16", "s05-c13", "s06-c11", "s06-c12", "s06-c15", "s07-c07", "s07-c14")
SKIP = ("s15-c04",)  # Ève: verse, checked stanza by stanza
ROMAN = re.compile(r"[IVXLC]+\.?$")

def plausible(kind, s, raw, before, after, B, again, drama):
    """Does the candidate fit where it would go? B counts word pairs in the first import."""
    ws = [w.lower() for w in WORD.findall(s)]
    prev = [w.lower() for w in WORD.findall(before)][-1:] or [""]; nxt = [w.lower() for w in WORD.findall(after)][:1] or [""]
    ended = not before.strip() or bool(re.search(r"[.!?…»\":)][\W\d]*$", before.strip()[-6:]))
    if kind == "word":
        if s[0].isupper() and not ROMAN.match(s) and not ended: return False
        if s[0].isdigit(): return prev[0] in ("le", "la", "du", "au", "les", "et", "des", "série", "article") and not s.startswith("0")
        return B.get((prev[0], ws[0]), 0) + B.get((ws[-1], nxt[0]), 0) >= 6 and ws[0] != "fi"
    term = bool(TERMINAL.search(s)) or s[-1] in ",;:"
    caps = s.upper() == s
    if re.search(r"(?i)half-title|\bleaf\b|verso|bleed|translation notice|toner|\[", raw): return False
    if len(ws) > 1 and not caps:  # scraps such as "Mes ne de"
        known = sum((x, y) in B for x, y in zip(ws, ws[1:]))
        if known == 0 and max(map(len, ws)) < 6 or known * 4 < len(ws) - 1 and not term: return False
    if caps and len(ws) == 1 and not drama and not ROMAN.match(s) and VOC.get(ws[0], 0) < 60: return False
    if caps:
        if not ended or again >= 3 and not drama: return False
        if ROMAN.match(s): return not re.search(r"\d", raw)
        return all(len(w) >= 4 or w in SHORT for w in ws) and any(len(w) >= (3 if drama else 5) for w in ws)
    if again >= 3 and not drama and (s[0].isupper() or not term): return False
    if not term and len(ws) <= 7 and re.search(r"^\W*\d{1,3}\b|\b\d{1,3}\W*$", raw.strip()): return False
    if s[0].isupper() and not term and not ended: return False
    if len(ws) == 1 and not term: return s[0].islower() and B.get((prev[0], ws[0]), 0) >= 2
    if len(ws) == 1 and len(ws[0]) <= 3: return B.get((prev[0], ws[0]), 0) >= 2
    return True

def recurs(raw, reps, bg):
    """How often this short line comes back in the file, allowing for a misread word or two."""
    k = [w.lower() for w in WORD.findall(raw)]
    long = [bg[p] for p in zip(k, k[1:]) if len(p[0]) + len(p[1]) >= 8]
    return max(reps[" ".join(k)], sorted(long)[len(long) // 2] if long and len(k) <= 9 else 0)

def restore(cur, srcs, V, title_words, B, drama):
    log = []
    for sname, src in srcs:
        O, N = Toks(src), Toks(cur)
        OL = src.split("\n"); reps = collections.Counter(" ".join(WORD.findall(l.lower())) for l in OL); H = heads(src, title_words)
        bg = collections.Counter()
        for l in OL:
            k = [w.lower() for w in WORD.findall(l)]
            if 2 <= len(k) <= 9: bg.update(set(zip(k, k[1:])))
        pairs = align(O, N); edits = []
        for (o1, n1), (o2, n2) in zip(pairs, pairs[1:]):
            if o2 - o1 < 2 or O.ln[o2] - O.ln[o1] > MAX_GAP: continue
            seam = N.w[max(0, n1 - 1):n1 + 1] + N.w[n2:n2 + 2]
            if n2 == n1 + 1 and tuple(seam) not in SEAMS: continue
            oi = list(range(o1 + 1, o2)); have = "".join(N.w[n1 + 1:n2])
            pos_after = n1  # insert after this current token
            if have:  # the file has something here: accept only an exact re-joining of split words
                acc, k = "", 0
                while k < len(oi) and len(acc) < len(have): acc += O.w[oi[k]]; k += 1
                if acc == have: oi = oi[k:]; pos_after = n2 - 1
                else:
                    acc, k = "", len(oi)
                    while k > 0 and len(acc) < len(have): k -= 1; acc = O.w[oi[k]] + acc
                    if acc != have: continue
                    oi = oi[:k]
            if not oi: continue
            a, b = N.b[pos_after], N.a[pos_after + 1] if pos_after + 1 < len(N.a) else len(cur)
            between = cur[a:b]
            if between.strip() and WORD.search(between): continue
            lines = collections.OrderedDict()
            for i in oi: lines.setdefault(O.ln[i], []).append(i)
            pieces = []
            for ln, ix in lines.items():
                whole = not ((ln == O.ln[o1] and ix[0] > 0 and O.ln[ix[0] - 1] == ln) or (ix[-1] + 1 < len(O.ln) and O.ln[ix[-1] + 1] == ln))
                if whole:
                    raw = OL[ln]
                    if is_head([w.lower() for w in WORD.findall(raw)], H, title_words): continue
                    s = clean_line(raw, V)
                    prev = cur[:a].rstrip()
                    if s is None and not pieces and prev.endswith("-"):
                        m = re.match(r"\W*([a-zà-ÿœæ]+)([.,;:!?»]*)", raw); tail = re.search(r"([a-zà-ÿœæ]+)-$", prev)
                        if m and tail and (tail[1] + m[1]) in V: s = m[1] + m[2]
                    if s: pieces.append(("line", ln, s))
                else:
                    raw = [src[O.a[i]:O.b[i]] for i in ix]
                    keep = [t for t in raw if re.sub(r"[.,;:!?»)]+$", "", t).lower() in INLINE or re.fullmatch(r"\d+(er|e)[.,;:]*", t)]
                    if keep and len(keep) == len(raw) and len(raw) <= 2: pieces.append(("word", ln, " ".join(keep)))
            okd = []; before = cur[max(0, a - 80):a]
            for kind, ln, s in pieces:
                if plausible(kind, s, OL[ln], before, cur[b:b + 60], B, recurs(OL[ln], reps, bg), drama):
                    okd.append((kind, ln, s)); before += " " + s
            pieces = okd
            if not pieces: continue
            if any(k == "word" and s.lower().strip(".,;:!?»)") in ("ii", "iii", "iv", "vi", "vii", "ix", "xi", "xv", "xx", "mm", "fi", "hé", "ès", "ci") and s.lower() == s for k, _, s in pieces):
                pieces = [p for p in pieces if p[0] == "line"]
                if not pieces: continue
            new = ""; last = O.ln[o1]
            for kind, ln, s in pieces:
                if ln == last: sep = " "
                else: sep = "\n\n" if any(not OL[x].strip() for x in range(last + 1, ln)) else "\n"
                new += sep + s; last = ln
            nxt = O.ln[o2] if pos_after == n1 or True else last
            if nxt == last: tail = " "
            elif "\n\n" in between or any(not OL[x].strip() for x in range(last + 1, nxt)): tail = "\n\n"
            else: tail = "\n"
            if between.strip(): tail = " " + between.strip() + tail
            edits.append((a, b, new + tail)); 
            for kind, ln, s in pieces: log.append((kind, s, cur[max(0, a - 50):a].replace("\n", "⏎"), cur[b:b + 40].replace("\n", "⏎")))
        for a, b, s in reversed(edits):
            head = cur[:a]
            if head.endswith("-") and s.startswith("\n"):  # heal pro-⏎gramme.
                t = re.search(r"([a-zà-ÿœæ]+)-$", head); f = re.match(r"\n+([a-zà-ÿœæ]+)", s)
                if t and f and (t[1] + f[1]) in V: head, s = head[:-1], s.lstrip("\n")
            cur = head + s + cur[b:]
    return cur, log

def job(a):
    name, body, srcs, tw = a
    new, log = restore(body, srcs, VOC, tw, PAIRS, name.startswith(DRAMA)); return name, new, log

def main():
    args = sys.argv[1:]; write = "--write" in args
    logf = args[args.index("--log") + 1] if "--log" in args else None
    want = [x for x in args if not x.startswith("--") and x != logf]
    base = base_files(); cur = {f.name[:-6]: f for f in sorted((ROOT / P).glob("*.fr.md"))}
    V = collections.Counter(w.lower() for t in base.values() for w in WORD.findall(t)); V = {w: c for w, c in V.items() if c >= 5}
    pairs = collections.Counter()
    for x in base.values():
        w = [y.lower() for y in WORD.findall(x)]; pairs.update(zip(w, w[1:]))
    global VOC, PAIRS, SEAMS
    SEAMS = set()
    for x in base_files(AFTER).values():
        w = [norm(y) for y in x.split()]; w = [y for y in w if y]; SEAMS.update(zip(w, w[1:], w[2:], w[3:]))
    VOC, PAIRS = V, {k: c for k, c in pairs.items() if c > 1}
    inv = collections.defaultdict(set)
    sig = lambda t: {tuple(w[i:i + 8]) for w in [[norm(x) for x in t.split() if norm(x)]] for i in range(0, len(w) - 8)}
    for n, t in base.items():
        for g in list(sig(t))[::7]: inv[g].add(n)
    jobs = []
    for n, f in cur.items():
        if want and not any(n.startswith(w) for w in want): continue
        fm, body = split_fm(f.read_text(encoding="utf-8")); c = collections.Counter()
        for g in sig(body): 
            for s in inv.get(g, ()): c[s] += 1
        srcs = [s for s, k in c.most_common(4) if k >= 15]
        srcs.sort(key=lambda s: s != n)
        meta = json.loads((ROOT / "src/data/cahiers" / (n.split("--")[0] + ".json")).read_text())
        author = re.search(r"(?m)^author: (.*)$", fm)[1].replace("-", " ")
        tw = {w.lower() for w in WORD.findall(" ".join([author, re.search(r"(?m)^title: (.*)$", fm)[1], meta["titleFr"], "cahiers de la quinzaine charles péguy sommaire cahier série"])) if len(w) > 2}
        if not n.startswith(SKIP): jobs.append((n, body, [(s, base[s]) for s in srcs], tw))
    jobs.sort(key=lambda j: -len(j[1]))
    with get_context("fork").Pool(8) as p: res = p.map(job, jobs, chunksize=1)
    allog = []; nl = nw = 0
    for n, new, log in res:
        nl += sum(k == "line" for k, *_ in log); nw += sum(k == "word" for k, *_ in log); allog += [(n, *x) for x in log]
        if write and log:
            fm, _ = split_fm(cur[n].read_text(encoding="utf-8"))
            fm = re.sub(r"(?m)^wordCount:.*$", f"wordCount: {len(new.split())}", fm); cur[n].write_text(fm + new, encoding="utf-8")
    if logf: json.dump(allog, open(logf, "w"), ensure_ascii=False)
    print(f"{len(res)} pieces, {sum(bool(l) for _, _, l in res)} changed; {nl} lines, {nw} words {'restored' if write else 'would be restored'}")
if __name__ == "__main__": main()
