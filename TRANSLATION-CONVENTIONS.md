# charlespeguy.org — English translation conventions (frozen)

**Status: FROZEN 2026-08-10 (Phase C0).** This file is the contract for
every EN wave in `COMPLETION-PLAN.md` Phase C. Do not renegotiate
conventions inside a wave. If a wave surfaces a case this file does not
cover, translate it the closest way, note it in the wave's commit
message, and amend this file in a separate commit — never silently.

Scope: **prose.** Verse conventions are deliberately out of scope (see
§9 — Ève is being ingested from Wilson's own translation, so no verse
pipeline is being frozen).

---

## 1. Register and fidelity

The house translation is **close, period-register English** — literal
enough that the reader can follow the French sentence underneath it,
idiomatic enough to read as English prose. The existing full
translations (`s11-c04` Delahache, `s13-c02` Laudet, `s03-c04` Jaurès,
`s02-c12` *Jean Coste*) are the calibration set. Read one before
starting a wave.

Rules:

- **Preserve sentence boundaries and paragraph boundaries exactly.**
  Do not merge short paragraphs, do not split long ones. Péguy's
  paragraph shape is authorial, not accidental.
- **Preserve repetition.** Péguy repeats — words, clauses, whole
  cadences — on purpose. Do not elegant-variation it away. If the
  French says *la même* three times, the English says "the same" three
  times.
- **Keep the period vocabulary.** 1900–1914 French political and
  literary prose reads best in slightly formal English of the same
  era: "one" for impersonal *on*, "shall" where the French is
  deliberative, "ought" for *devoir*. Do not modernize to contemporary
  journalese.
- **Do not summarize, compress, or skip.** Every sentence in the FR
  gets a sentence in the EN. A wave that comes back at <80% of FR
  length has failed and gets re-run, not accepted.
- **Never invent text.** If the FR is garbled by OCR to the point of
  being unreadable, translate what is legible and mark the spot
  `[illegible in source]`. Do not reconstruct. Log it in
  `translationNotes`.
- **Do not annotate.** No translator's explanations, no "[i.e. …]", no
  helpful context. The only bracketed insertions permitted are the
  three in §4.

## 2. Names, titles, and terms

- **Personal names stay French.** Péguy, Halévy, Waldeck-Rousseau,
  Jaurès, the Tharaud brothers. Do not anglicize forenames.
- **Foreign-language names follow the source's own form** (Bismarck-
  Bohlen, Tolstoï → Tolstoy is acceptable where the English form is
  overwhelmingly standard; when in doubt keep the French spelling).
- **Place names take the standard English form where one exists**
  (Strasbourg, Brittany, the Vosges, Ile-de-France); otherwise French.
- **Institutional names**: translate where transparent ("the Chamber",
  "the general staff", "the École Normale" stays French with italics
  on first use only if it would otherwise read as English).
- **`cahier` / `cahiers` stays French, unitalicized**, as the name of
  the thing this whole site is about. Never "notebook", never
  "issue" — and never glossed inline (see §10, the `[cahier]` defect).
- ***Cahiers de la Quinzaine*** in italics when named as the
  publication.
- **Untranslatable French terms stay French, italicized on first use
  in the piece, roman thereafter** (*collège*, *lycée*, *arrondissement*,
  *mystique*, *politique* in Péguy's technical sense).
- **`race`** — **translate it contextually** (amended 2026-12-26, Wilson's
  ruling; it replaces the old ban on "race" in English). Where it means a
  family, a line of descent or a sort of person, use "lineage", "stock",
  "line", "breed" or "kind". Where the author is speaking of peoples or of
  races as such (the Malagasy, the Latins, the Jews, the French), write
  "race", in roman. No longer left in French italics, except inside a French
  title. Same care for *sang* (blood → descent) and *peuple* (people → the
  common people, where the sense is social class rather than nation).
- **`nègre` / `négresse`** and other racial terms keep their period weight:
  "Negro", "Negro woman" (Wilson confirmed, 2026-12-26). Do not soften or
  sharpen them.
- **Latin stays Latin, italicized**, untranslated in the body
  (*Solvuntur objecta*, *Opus cuique suum*).

## 3. Titles of pieces

- The `title:` field in EN frontmatter **stays in French**, matching
  the FR file exactly. It is the identifier, not a display string.
- The **English title is the H2 that opens the body.**
- The English title is **also written into the cahier JSON** as
  `pieces[].titleEn` in `src/data/cahiers/<cahier>.json`. This field
  exists in the schema and is currently populated **0 / 267 times** —
  every wave must fill it for the pieces it touches. It is what the
  three-axis nav should be reading.
- One H2 per piece. Exactly one. (See §10.)

## 4. Mechanical formatting

These match the corpus majority; they are the frozen standard.

| Element | Convention | Corpus basis |
|---|---|---|
| Piece title | `## English Title` — one only | 201 files |
| Author byline | `*Author Name*` on its own line, after the H2 | 198 files |
| Emphasis / italics | `*asterisks*`, never `_underscores_` | 220 vs 26 |
| Internal section headings | `### Heading`; numbered divisions `##### 1` | 12 files |
| Spelling | **American** (*color, center, organize, toward, gray*). French words, titles and names keep their own spelling; *catalogue* and *dialogue* stay. `scripts/american_spelling.py` reports or converts | Wilson's decision, 2026-12-25 |
| Quotation marks | straight `"…"` — convert `«  »` and `“ ”` | 209 vs 16 vs 7 |
| Dashes | em-dash `—` for Péguy's interruptive dash; keep them, they are voice | 131 files |
| Footnotes | **`(1)` in the text, `[footnote: (1) text]` on its own line at the point of reference** | see below |
| Page markers | **`[p. N]` before the first word of printed page N** (`[p. XVII]` where the original counts in Roman), French and English alike. Keep every one, in order; never add or guess one. A page we could not place for certain has none | amended 2026-12-25: all FR prose files; EN gains them as it is translated |

**Footnotes are the one genuinely inconsistent convention in the
existing corpus** — three styles coexist: bare `(1)` with the note run
into the paragraph (38 files), Markdown `[^1]` reference notes (11
files), and `[footnote: …]` blocks (2 files). Markdown reference
footnotes are not rendered by the current build, so `[^1]` silently
drops the note text out of the reading flow. **Frozen standard: the
`[footnote: …]` block form.** It renders as visible text, survives any
build change, and keeps the note adjacent to its reference. Existing
files are not retro-converted as part of a wave (see §10).

Bracketed insertions permitted in the body — **these only**, besides the page markers above:

- `[footnote: (1) …]`
- `[illegible in source]`
- `[image: brief description]` where the FR carries a plate or map

## 5. Frontmatter contract

Every EN file a wave produces or extends carries:

```yaml
---
cahier: sNN-cNN
pieceSlug: <slug>
lang: en
title: <the FRENCH title, identical to the .fr.md>
author: <author-slug, identical to the .fr.md>
isAvertissement: <identical to the .fr.md>
translationDate: "YYYY-MM-DD"     # required — currently only 45/261
translationNotes: <optional; see below>
wordCount: <recomputed after translation>
---
```

- `translationDate` is **required going forward.** It is the only
  provenance marker the schema gives us, and it is how a later QA pass
  tells frozen-convention output from the older pre-C0 translations.
- `translationNotes` records anything a reader or a later editor needs:
  illegible spans, an extension seam, a retained-French decision, a
  back-matter headnote exemption (§8).
- `author` and `isAvertissement` must match the FR file. Four known
  `AUTHOR_MISMATCH` flags are false positives (title mentions ≠ author)
  and are handled by an exemption list in Phase D — do not "fix" them
  from within a wave.

## 6. Extending partial translations

Phase C1 says *extend, don't retranslate*. That rule needs a
qualifier, because the audit's four categories are not the same
situation:

- **partial (50–80% of FR), 16 pieces** — genuine partial
  translations. Find the seam, continue from it, match the existing
  register. Do not touch what is already there. Note the seam in
  `translationNotes`.
- **excerpt (10–50%), 57 pieces** — usually a real but selective
  translation. Read enough of both to find what was skipped; fill the
  gaps in place rather than appending.
- **stub (<10%), 63 pieces** — **the existing EN is almost always not a
  translation of the work at all.** Spot-checked: `s06-c05`
  *Le testament politique de Waldeck-Rousseau* has 499 EN words which
  are entirely the subscription *annonce* boilerplate ("It is
  impossible to honestly follow the literary movement… send a money
  order for three francs fifty…") — the body is untranslated. Treat
  stubs as **fresh translations**: keep the H2 and byline, keep any
  genuinely translated annonce as its own trailing section if the FR
  has one, and translate the body from zero.
- **missing (no EN or <50 words), 31 pieces** — fresh translation.

Always verify which case you are in by reading the EN, not by trusting
the ratio.

## 7. Long serials

Milliet, Vuillaume, Jean-Christophe, Suarès and the other multi-cahier
serials keep a **per-serial glossary file** at
`docs/glossaries/<serial-slug>.md`: recurring names, coined terms, the
chosen English for anything ambiguous, and the register decision.
Every wave touching a serial reads its glossary first and appends to it.
This is what keeps installment 7 from contradicting installment 2.

## 8. Back-matter policy (gate 1 — DECIDED 2026-08-10)

Wilson's call: **split standard.**

- **Anything Péguy wrote gets full English** — *Administration des
  cahiers*, *Pour moi*, the annonces and avertissements in his own
  voice, the appeals to subscribers. These are Péguy texts and are
  treated as C1 material, not back matter.
- **Pure catalog matter gets a French-with-English-headnote
  standard** — *Librairie des cahiers*, *Petit index alphabétique*,
  *Inventaire*, price lists, subscriber rolls.

The headnote standard, precisely:

- The `.en.md` file exists, with full frontmatter.
- Body = `## English Title`, byline, then a **2–4 sentence English
  headnote** describing what the document is, what it lists, and why
  it is presented untranslated — followed by nothing. The French is
  read on the `/fr` side.
- `translationNotes: "Catalog matter — presented in French with an
  English headnote per the gate-1 back-matter policy (2026-08-10)."`
- This is a **recorded exemption**, not a gap: the DONE criteria in
  `COMPLETION-PLAN.md` count a headnoted piece as complete, and the
  Phase D EN audit must skip length-ratio flags on any piece carrying
  this `translationNotes` marker.

## 9. Ève (gate 2 — DECIDED 2026-08-10)

**Wilson's own English translation of Ève is being ingested.** No
machine verse translation of Ève, and therefore **no verse-conventions
file is being frozen in C0.** The C2 task is alignment and ingestion:
take Wilson's text, align it to the 382 KB FR at `s15-c04--eve.fr.md`,
fit it to the frontmatter contract in §5 with `translationNotes`
crediting the translator, and have Wilson review the rendered page.

If a later verse piece turns up that Wilson is not translating
himself, that triggers a fresh verse-convention pilot — it does not
inherit this file.

## 10. Known divergences in the existing EN (normalization backlog)

These are pre-C0 defects found while calibrating this file. They are
**Phase D work, not wave work** — do not fix them opportunistically
mid-wave, because a half-normalized corpus is worse than a
consistently old one.

1. **Footnote style is three-way split** — 38 files bare `(1)`, 11
   files `[^n]` (unrendered — the note text is effectively invisible
   on the site), 2 files `[footnote: …]`. The `[^n]` set is the one
   with actual reader-facing data loss; normalize it first.
2. **Inline gloss artifacts leaked into the body** — 6 hits across 2
   files, e.g. `s12-c01` *Victor-Marie* repeatedly reads "I put down
   in my notebook[cahier]". This is a translation-process artifact,
   not a convention. Strip the brackets, use "cahier".
3. **Duplicated H2** — `s11-c04` opens with two H2s, the second a
   parenthetical variant ("The Map with the Green Border" then "The
   Map with the Green Border (Alsace-Lorraine)"). Sweep for pieces
   with more than one H2.
4. **`titleEn` unpopulated across all 267 pieces** in the cahier JSON
   (§3). Backfill for already-translated pieces is a mechanical pass.
5. **`translationDate` missing on 216 of 261 EN files.** Pre-C0 files
   cannot be dated accurately; backfill them with the file's git
   first-commit date rather than guessing, or leave absent and treat
   "absent" as "pre-C0".
6. **Uneven register in some early machine-assisted translations.**
   `s12-c01` *Victor-Marie* is the clearest case — readable but stiff
   and occasionally wrong ("It is not precisely ingratitude that I
   have to defend myself"). Phase D should sample the pre-C0 full
   translations and flag the ones needing a re-run, rather than
   assuming "full" means "good".

## 11. Per-wave checklist

1. Read this file and, if the wave touches a serial, its glossary (§7).
2. Confirm the FR side is clean — a piece still on the
   `audit-corpus-noise.py` ledger should not be translated yet
   (Phase B before Phase C; translating dirty FR bakes OCR noise into
   the English).
3. Classify each piece by §6 (read the EN, don't trust the ratio).
4. State the burn estimate and model, get Wilson's go (hard stop #6).
5. Translate.
6. Recompute `wordCount`, set `translationDate`, fill `titleEn` in the
   cahier JSON.
7. `python3 scripts/audit-pieces.py` — no new flags.
8. Build.
9. Commit with the wave name and any convention amendments called out.
