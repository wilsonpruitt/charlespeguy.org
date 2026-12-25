"""One-off, 2026-12-24 (plan v3 gate B0), second pass. Run once, after fix-piece-boundaries.py."""
import pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent; P = R / "src/content/pieces"; out = {}
def path(s, lang="fr"): return next(P.glob(f"{s}*.{lang}.md"))
def read(s, lang="fr"):
    f = path(s, lang); _, fm, b = out.get(f, f.read_text(encoding="utf-8")).split("---\n", 2); return fm, b
def put(s, body, lang="fr"):
    fm, _ = read(s, lang); body = body.strip("\n") + "\n"
    out[path(s, lang)] = "---\n" + re.sub(r"(?m)^wordCount:.*$", f"wordCount: {len(body.split())}", fm) + "---\n" + body
def lines(s): return read(s)[1].split("\n")
def at(L, i, pat): assert re.search(pat, L[i]), (i, pat, L[i]); return i
def append(s, text): put(s, read(s)[1].rstrip() + "\n\n" + text.strip("\n"))
def grams(t):
    w = re.findall(r"[a-zà-ÿœ]+", t.lower()); return {tuple(w[i:i + 6]) for i in range(len(w) - 5)}
def move_front(src, n, pat, dst):
    """Lines before n belong to the end of dst; append only what follows the part dst already has."""
    L = lines(src); at(L, n, pat); have = grams(read(dst)[1]); start = 0
    for i in range(20, n):  # skip only a leading stretch that dst really contains
        g = grams("\n".join(L[:i]))
        if g and len(g & have) / len(g) > .7: start = i
    append(dst, "\n".join(L[start:n])); put(src, "\n".join(L[n:])); print(src, "->", dst, "lines", start, n)
J = "\n".join

L = lines("s06-c05"); put("s06-c05", J(L[:at(L, 4356, "paraissant vingt fois")]))
# V-17 / V-18 / V-19
c19 = read("s05-c19")[1]; L = lines("s05-c18"); k = at(L, 8087, "paraissant vingt fois")
append("s05-c17", c19); put("s05-c19", J(L[k:])); put("s05-c18", J(L[:k]))
en17, en19 = read("s05-c17", "en")[1], read("s05-c19", "en")[1]
# Both English files translate À chaque jour: c17 has the first two poems, c19 four more in the middle
merged = en17[:en17.index("## Smoke-Rings")] + en19[en19.index("## Smoke-Rings"):]
lost = grams(en17) - grams(merged); assert len(lost) < 60, len(lost); print("English grams only in old c17:", len(lost))
put("s05-c17", merged, "en")
# II-14 / II-15
L = lines("s02-c15"); a, b, c = at(L, 73, "Hautes Études"), at(L, 95, "correspondant spécial"), at(L, 289, "composé par des ouvriers"); d = at(L, 360, "Je me réserve")
append("s02-c14--congres-de-lyon", J(L[2:a])); append("s02-c14--courrier-de-chine", J(L[a:b] + L[c:d])); put("s02-c15", L[0] + "\n\n" + J(L[d:]))
# Fronts that are the previous cahier's last pages
move_front("s03-c03", 180, "rue de la Sorbonne", "s03-c02--les-universites-populaires")
move_front("s03-c09", 60, "paraissant vingt", "s03-c08")
move_front("s04-c16", 139, "paraissant vingt", "s04-c15")
move_front("s04-c15", 113, "paraissant vingt", "s04-c14")
move_front("s05-c05", 472, "discours pour la liberté", "s05-c04")
move_front("s06-c02", 528, "devant l'instruction", "s06-c01")
L = lines("s15-c05"); put("s15-c05", J(L[at(L, 89, "périodique paraissant"):]))  # the front was Ève's last stanzas, complete in s15-c04
gone = path("s05-c19", "en")
for f, t in out.items():
    b4 = len(f.read_text(encoding="utf-8").split()); f.write_text(t, encoding="utf-8"); print(f"{f.name[:58]:58} {b4:7} -> {len(t.split()):7}")
gone.unlink()
e = P / "s08-c02--l-abdication.en.md"
if e.exists(): e.unlink()
