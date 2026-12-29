"""Rebuild the body of s15-c04--eve.en.md.

Source: eve-parallel.csv (Wilson's English) with eve-drafts.csv laid over it.
To replace a draft, edit the `english` column of eve-drafts.csv and re-run.
Frontmatter other than wordCount, and everything before the first stanza, is kept.
"""
raise SystemExit("Retired 2026-12-29: the .md is now the source (approved lines, page numbers). Running this would undo them.")
import csv, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
def read(name):
    return list(csv.DictReader(open(root / name, encoding="utf-8-sig")))
def split(s):
    # Drop stray verse numbers; use * for italics.
    s = re.sub(r"_([^_]+)_(?=(\w?))", lambda m: f"*{m[1]}*" + (" " if m[2] else ""), s)
    lines = [re.sub(r"\s+\d+\.?$", "", l.strip()).strip() for l in re.split(r"\s*/\s*", s)]
    assert len(lines) == 4 and all(lines), lines
    return lines
raw = {int(r["fr_no"]): r["english"] for r in read("eve-parallel.csv") + read("eve-drafts.csv") if r["english"].strip()}
en = {n: split(s) for n, s in raw.items()}
missing = [n for n in range(1, 1912) if n not in en]
assert not missing, missing
f = root / "src/content/pieces/s15-c04--eve.en.md"
t = f.read_text(encoding="utf-8")
head = t[: t.index("O mother buried outside")]
body = "\n\n".join("  \n".join(en[n]) + "  " for n in range(1, 1912)) + "\n"
words = len((head.split("---\n", 2)[2] + body).split())
f.write_text(re.sub(r"(?m)^wordCount: \d+", f"wordCount: {words}", head) + body, encoding="utf-8")
print(len(en), "stanzas,", words, "words")
