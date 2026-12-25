"""One-off, 2026-12-24 (plan v3 gate B0): put misfiled French text in the right piece.

Each cut is at a printed title page or closing notice. Needs the archive.org text
layers of s4cahiersdelaquinz11pg and s6cahiersdelaquinz04pg in the directory given
as argv[1]. Aborts, writing nothing, if any anchor is not where it was seen.
"""
import json, pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent; P = R / "src/content/pieces"; IA = pathlib.Path(sys.argv[1])
out = {}
def read(s, lang="fr"):
    t = (P / f"{s}.{lang}.md").read_text(encoding="utf-8"); _, fm, b = t.split("---\n", 2); return fm, b
def put(s, body, src=None, fm_edit=None, lang="fr"):
    fm, _ = read(s, lang)
    if fm_edit: fm = fm_edit(fm)
    if src:
        fm = re.sub(r"(?m)^ocrSource:.*\n", "", fm) + f'ocrSource: "{src}"\n'
    body = body.strip("\n") + "\n"
    fm = re.sub(r"(?m)^wordCount:.*$", f"wordCount: {len(body.split())}", fm)
    out[P / f"{s}.{lang}.md"] = f"---\n{fm}---\n{body}"
def lines(s): return read(s)[1].split("\n")
def at(L, i, pat): assert re.search(pat, L[i]), (i, pat, L[i]); return i
J = "\n".join

# s06: Yves Madec was cut into three files
m1, m2, c11 = lines("s06-c10--yves-madec-professeur-de-college"), lines("s06-c12--spartacus"), lines("s06-c11--la-tragedie-d-elektre-et-oreste")
a, b = at(c11, 5190, "la tragédie"), at(c11, 9297, "paraissant vingt fois")
put("s06-c10--yves-madec-professeur-de-college", J(m1).rstrip() + "\n" + J(m2).strip() + "\n" + J(c11[:a]).lstrip())
put("s06-c11--la-tragedie-d-elektre-et-oreste", J(c11[a:b]))
put("s06-c12--spartacus", J(c11[b:]))
# Text that repeats a neighbor
L = lines("s06-c02--l-egalite-devant-l-instruction"); put("s06-c02--l-egalite-devant-l-instruction", J(L[:at(L, 4898, "paraissant vingt fois")]))
L = lines("s08-c10--polonais-et-prussiens-i"); put("s08-c10--polonais-et-prussiens-i", J(L[at(L, 4584, "^Polonais et Prussiens"):]))
L = lines("s10-c13--a-nos-amis-a-nos-abonnes"); put("s10-c13--a-nos-amis-a-nos-abonnes", J(L[at(L, 2585, "à nos abonnés"):]))
L = lines("s12-c06--les-milliet-v-jours-heureux"); put("s12-c06--les-milliet-v-jours-heureux", J(L[at(L, 2430, "paraissant tous"):]))
L = lines("s12-c10--les-milliet"); put("s12-c10--les-milliet", J(L[:at(L, 1673, "uvres choisies")]))
L = lines("s13-c10--l-ami-desabuse"); put("s13-c10--l-ami-desabuse", J(L[:at(L, 1587, "aux Cahiers de la Quinzaine")]))
# s05-c11 opens with Péguy's avertissement; use the 2026-08-10 vision reading that had been filed as s04-c11
av = read("s04-c11--la-politique-clericale-et-le-socialisme")[1].strip()
assert av.startswith("## AVERTISSEMENT") and av.endswith("CHARLES PÉGUY")
L = lines("s05-c11--le-monde-sans-dieu"); put("s05-c11--le-monde-sans-dieu", av + "\n\n" + J(L[at(L, 227, "contraint de continuer"):]))
# s04-c11: restore Berth from before 5deaebf
old = subprocess.run(["git", "show", "eb6150c:src/content/pieces/s04-c11--la-politique-clericale-et-le-socialisme.fr.md"], cwd=R, capture_output=True, text=True, check=True).stdout
berth = lambda fm: re.sub(r"(?m)^ocrSource:.*\n", "", re.sub(r"(?m)^author:.*$", "author: edouard-berth", re.sub(r"(?m)^isAvertissement:.*$", "isAvertissement: false", fm)))
s = "s04-c11--la-politique-clericale-et-le-socialisme"; put(s, old.split("---\n", 2)[2], fm_edit=berth); put(s, read(s, "en")[1], fm_edit=berth, lang="en")
# Three pieces whose own text was missing: take it from the volume's text layer
def ia(vol, start, end, pats, heads):
    L = [re.sub(r"\s+", " ", x).strip() for x in (IA / f"{vol}.txt").read_text(encoding="utf-8", errors="replace").split("\n")]
    at(L, start, pats[0]); at(L, end, pats[1]); L = L[start:end + 1]
    # Drop page numbers and running heads. The first use of a head stays (it is the title).
    # In the play, HYPATIE is both a head and a speaker: drop it only beside a page number.
    num = lambda x: bool(re.fullmatch(r"[\W\d_]*\d[\W\d_]*", x))
    ink = [x for x in L if x]; near = set(); k = -1; seen = set(); keep = []
    for i, x in enumerate(ink):
        if any(num(y) for y in ink[max(0, i - 1):i] + ink[i + 1:i + 2]): near.add(i)
    for x in L:
        if not x: keep.append(x); continue
        k += 1
        if re.fullmatch(r"[\W\d_]*|.{1,2}", x) and not re.fullmatch(r"[IVX]{1,2}", x): continue
        if x == "HYPATIE" and k in near: continue
        key = re.sub(r"[^A-Z]", "", x.upper().replace("É", "E").replace("Œ", "OE"))
        if any(re.fullmatch(h, key) for h in heads):
            if key in seen: continue
            seen.add(key)
        keep.append(x)
    paras, cur = [], ""
    for x in keep + [""]:
        if x: cur = cur[:-1] + x if cur.endswith("-") and x[:1].islower() else (cur + " " + x).strip()
        elif cur: paras.append(cur); cur = ""
    res = []
    for p in paras:
        if res and p[:1].islower() and not re.search(r'[.!?:»"]$', res[-1]): res[-1] = res[-1][:-1] + p if res[-1].endswith("-") else res[-1] + " " + p
        else: res.append(p)
    return "\n\n".join(res)
put("s05-c13--les-vaincus-hypathie", ia("s4cahiersdelaquinz11pg", 14588, 19670, ["AVERTISSEMENT", "mars"], ["GEORGESCLEMENCEAU", "AVERTISSEMENT", "LESVAINCUS", "SAVONAROLE", "JOSEPHDARIMATHEE"]), "Archive.org s4cahiersdelaquinz11pg text layer, 2026-12-24")
put("s05-c14--gaston-paris", ia("s4cahiersdelaquinz11pg", 19826, 23618, ["", "avril"], ["JAUFRE?K? ?RUDEL", "SURLOEUVREDEGASTONPART?I?S", "GASTONPARIS", "JOSEPHBEDIER", "LACHANSONVIDEJAUFRERUDEL", "DOME"]), "Archive.org s4cahiersdelaquinz11pg text layer, 2026-12-24")
put("s06-c06--juifs-russes", ia("s6cahiersdelaquinz04pg", 14737, 22173, ["CAHIERS", "vendons"], ["UNVOYAGEDETUDES", "CAHIERSDELAQUINZAINE", "LESIONISME", "CAUSESHISTORIQUES.*", "LAPOPULATIONJUIVEDELARUSSIE", "LEMOUVEMENTOUVRIERJUIF.*", "LEBUN?X?D", "GEORGESDELAHACHE", "EL[IL]E?E[BH]ERLIN", "VLADIMIRKOROLENKO", "LAMAISONNUMEROL?", "CHARLESPEGUY"]), "Archive.org s6cahiersdelaquinz04pg text layer, 2026-12-24")
# The English filed under s12-c06 is the rest of Benda's Dialogue (s12-c05)
s = "s12-c05--dialogue-d-eleuthere"; put(s, read(s, "en")[1].rstrip() + "\n\n" + re.sub(r"\A\s*## .*\n+\*Julien Benda\*\n+", "", read("s12-c06--les-milliet-v-jours-heureux", "en")[1]), lang="en")
for f, t in out.items(): 
    before = len(f.read_text(encoding="utf-8").split()); f.write_text(t, encoding="utf-8"); print(f"{f.name[:62]:62} {before:7} -> {len(t.split()):7}")
(P / "s12-c06--les-milliet-v-jours-heureux.en.md").unlink()
# s08-c02: L'Abdication is the subtitle of the Michel-Ange piece, entered twice
(P / "s08-c02--l-abdication.fr.md").unlink()
f = R / "src/data/cahiers/s08-c02.json"; d = json.loads(f.read_text()); d["pieces"] = [p for p in d["pieces"] if p["slug"] != "l-abdication"]; f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
f = R / "src/data/cahiers/s04-c11.json"; d = json.loads(f.read_text()); d["pieces"][0].update(author="edouard-berth", isAvertissement=False); f.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
