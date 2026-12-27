# charlespeguy.org — Completion plan v3 (all 229 cahiers, FR + EN online)

> **English queue (2026-12-26, Wilson asked for it):** `ENGLISH-QUEUE.md` lists every text whose English is missing, shortened or unchecked; re-made by `python3 scripts/english-queue.py`. The bookshop rebuild is done, so this is next; Bergson (IV-12) first.

## v3 amendment, 2026-12-24 — READ FIRST; overrides v2 below where they differ

**State, recounted from the piece bodies.** 267 pieces. FR 6.33M words, EN 3.21M.
124 substantive pieces have full EN. **143 do not: 3.61M FR words to translate**
(Péguy 40 / 799k, others 103 / 2.81M). v2's "3.30M" was FR minus the existing EN;
use the 3.61M figure for cost, because most stubs and excerpts are translated whole.
No translation has run since v2. `translate-batch.ts` is not built.

**Changes to the plan**

1. **Re-OCR no longer gates translation.** The noise ledger splits the 143 as 45 `old-ocr` pieces / 1.14M words, 21 `reocr` /
   447k, 3 filter-blocked / 49k, 74 clean / 1.97M. Sampled middles of three noisy files
   (s04-c20, s07-c11, s05-c08) are speckled but readable. Translate from them, and mark
   what cannot be read `[illegible in source]` (conventions §1). Re-OCR only pieces whose
   English comes back with many such marks. G4 (Gallica downloads) leaves the critical path.
2. **Model: Opus 5.6 through the Batch API** ($2 / $10 per MTok). Estimate for all
   143: about $90, budget $130. Sonnet 5.6 is half that. Token ratios are assumed, not
   measured; the pilot's `usage` figures replace them before the full run.
3. **B0, piece boundaries: DONE 2026-12-24** (`scripts/fix-piece-boundaries.py` and `-2.py`, one-off).
   About 25 files had carried a neighbouring cahier's text. Fixed at printed title pages:
   *Yves Madec* rejoined from three files (now 66.9k words); *Élektre*, *Spartacus*, *Les Hobereaux* and
   *À chaque jour* each have their own text; *Hypathie*, *Gaston Paris* and *Juifs russes* had held none of
   their own French and were restored from the archive.org text layers; s04-c11 is Berth's essay again (the
   2026-08-10 re-OCR had read V-11's avertissement, which now opens V-11); s08-c02 *L'Abdication* was a
   duplicate entry and is gone. **New totals: 266 pieces, 142 to translate, 3.43M FR words**
   (Péguy 38 / 713k, others 104 / 2.71M). These replace the figures at the top.
   Left alone: s01-c02, s01-c03, s03-c12 and s03-c15 overlap because Péguy seems to reprint himself; s06-c04's
   two pieces share 3.7k words. Still open: s10-c13's French (12.4k) is shorter than its English (18.9k, made
   from Wikisource), so re-pull the French from Wikisource. The English under s05-c13 and s05-c14 is
   a summary written without the source: replace it whole, never extend it.
4. **Verse is held out of the prose batch.** By line shape: s06-c15, s07-c07, s07-c08, s08-c07,
   s08-c08, s08-c15, s10-c06, s11-c02, s14-c08, s15-c07, s15-c10, about 119k words, plus the
   *Élektre* proper and s13-c10. (s05-c19 had tripped the test only because it held Porché's poems; it is prose.) Needs a verse pilot, per §9.
   **Prose pilot:** s01-c06 (missing), s02-c13 (excerpt to extend), s04-c21 (noisy FR).
5. **Ève: Wilson's gap hunt is done** (`eve-parallel.csv` is now his version, from
   `eve-parallel.numbers`, 2026-09-04). He supplied 4 quatrains; **31 are still blank**.
   At several blanks the neighbouring English opens with one French stanza and closes
   with the other (e.g. 176/177, 383/384, 1346/1347), so those neighbours need repair along
   with the fill. The FR 240, 1200 and 1900 anchors all hold. `EVE-GAPS.md` is deleted.
   **DRAFTED 2026-12-24:** all gaps (32, counting the unfinished 166) carry provisional machine drafts,
   and 16 neighbours are repaired; see `eve-drafts.csv`. To replace one, edit its `english` cell and run
   `python3 scripts/build-eve.py`. The print edition waits for Wilson's own versions.
   His version also has the stray verse numbers stripped and small fixes: ingest all of it.
6. **G5 done** (main = origin). **G6 done** (`raw/` ignored). Deployed 2026-12-24 with the
   Ève English, which carries a visible provisional note (`readerNote`).

7. **B1, restore French lost to our own cleanup: DONE 2026-12-24** (`scripts/restore-dropped-french.py`; do not
   rerun). `denoise-fr-pieces.py` (May, now disabled) had deleted short lines and two-letter words. 20,835 lines and
   8,278 words are back in 237 pieces, taken from the first import (`17f32a1`) only where the May cleanup made the
   gap; no existing text was removed. Checked against an independent scan of three volumes: 97% of the words and 86%
   of the lines confirmed (many line misses are the check's own mismatches). Some page headings and scraps came
   back too, and losses beside garbled text were left alone. Ève was not touched.
   **Totals now: 143 pieces to translate, 3.49M FR words** (one piece fell under the 80% line; Péguy 38 / 726k,
   others 105 / 2.77M). At the pilot's rate, about $107.
8. **Pilot: ran 2026-12-24** (`scripts/translate-batch.ts`, run `pilot`). 12 of 12 sections passed the checks; $1.03
   for 33.6k French words, so about $105 for 3.43M. 160 `[illegible in source]` marks, mostly caused by item 7.
   Not assembled into the site: re-run it on the restored French.
   **Re-run on the restored French (`pilot2`), same day:** 12 of 12 passed, $0.93, illegible marks 160 → 47. Full run
   at that rate: about $95. Awaiting Wilson's reading. Spelling settled: AMERICAN (Wilson, 2026-12-25; conventions §4).

9. **Missing French restored + page numbers added, 2026-12-25** (free; everything through commit 5802b3b pushed and live 2026-12-25).
   Archive.org's page text for 70 volumes was matched against all French pieces. About 248,000 words were put back from it:
   Péguy's s06-c01 *Catalogue analytique* had lost pp. 134-389; whole openings or endings were gone from s09-c02, s08-c13,
   s09-c16, s08-c12, s09-c07, s09-c10, s09-c11, s05-c04 and others. 15 short texts the site never had were added as new pieces.
   s10-c11 held the second half of s10-c13; that half was moved home and s10-c11 now has its own text (its old English was a second
   translation of the s10-c13 text, so it was removed; in git at 3d4b6c1). The restored text is archive.org's raw reading: NOT proofread.
   - **Page marks:** 24,661 `[p. N]` marks in 264 French pieces, shown in the margin, each linked to its scan. Uncertain pages have none.
     Order to re-run after any French edit: `page_map.py`, then `page_marks.py --apply`. `translate-batch.ts` now fails a section that loses a mark.
   - **What is still not on the site:** `PAGES-NOT-ON-SITE.tsv` (`pages_ledger.py`), nearly all indexes, contents, adverts, notices.
     "to decide" = 79 pages, incl. about a dozen real scraps the scan reads too badly to paste (s02-c08 pp., s10-c04 dedication, s14-c08, s01-c07).
   - s01-c04, c09, c10, c11 and s09-c14 are Gallica-only: untested, unmarked.
   - **English now behind its French** (was roughly complete before): s09-c06, s09-c07, s09-c10, s08-c02, s08-c04, s09-c13, s02-c16; new pieces have none.
   - The ~$95 estimate for the full run predates these words: re-run `plan` before asking.
   - **Do NOT swap in archive.org's text wholesale** (proposed, then disproved the same day): its letters are worse than ours (un/im, ll/U, C/G); it
     only has fewer stray marks. Instead `scripts/collate.py` corrects ours where the other reading and a word list agree, and flags the rest.
     Samples: `scripts/collate_review.py` -> `raw/review/french-samples.html`. **Applied 2026-12-25** (`scripts/apply_collation.py --apply`):
     161 pieces, 40,757 stray marks/running heads out, 24,984 mends, 8,486 restorations; 110 pieces left alone (Wikisource, already clean, or archive.org text).
     Known error rate ~1% of mends (300 read; examples dites>dîtes). Still unsettled there: 41,137 spots, 17,812 where our own word looks wrong.
     One-off: do NOT re-run on corrected text (it overwrites raw/ia/collation-log.json, the undo log). Next: page_map, page_marks after any French edit.
     **Second free pass 2026-12-25** (`scripts/unsettled.py`, `settle_french.py --apply`, dictionary = macOS French spell checker): 2,607 more changes in 151 pieces
     (1,076 of them hyphens lost when lines were joined: euxmêmes, WaldeckRousseau). Most of the "17.8k wrong" were correct rare words, names or punctuation.
     Really left: ~6,500 garbled spots on ~4,070 pages in 158 pieces, + ~2,100 unknown names/capitals. Those need the page images (costs money: test, price, ask).
     **Page-image test 2026-12-25** (40 pages, 59 spots, $1.26 of a $2 cap; `scripts/spots_sample.py`, `read-spots.mjs`, output `raw/spots-test/`): use Opus 5.6 at low effort.
     On 7 pages checked by eye it was right on 14 of 15 spots (the 15th was on another page and it said so); Sonnet dropped words at line ends. $0.0206/page live, half that in a batch:
     3,927 pages = ~$81 live, ~$40 batch. Approved.
     **Full batch DONE + applied 2026-12-25**: 3,881 of 3,887 pages read, $41.11 (cap $50); planted errors 7,639/7,659 right, 2 confidently wrong. `scripts/apply_spots.py`
     wrote 5,368 changes in 156 pieces (+4,281 words); 975 were already right; 924 not applied, with reasons, in `raw/ia/spots-held.json` (395 unsure, 133 two-column laws in s06-c14 etc.).
     Undo log `raw/ia/spots-applied.json`. One-off: do NOT re-run on the corrected text.
     ⚠ **The flagged spots are not all the errors.** 4 random pages compared with the scan: every applied reading right, but 3 of the 4 pages had other errors never flagged
     (a wrong but real word, *mûrement* for *librement*; a small word missing; two lines out of order in s04-c20 p. 2-3). 
     **MEASURED 2026-12-25, by eye, no API** (`scripts/fullpage_sample.py 40 4040 raw/fullpage-test`, drawn from 26,076 pages): **23 of 40 pages have at least one error that loses or changes content**
     (16 of 26 in corrected pieces, 7 of 14 in pieces left alone as clean); 17 are sound apart from stray marks or punctuation. Mostly MISSING text: short or last lines, footnotes (s05-c04 p. 86, ~200 words),
     speakers' names (s06-c11 p. 97, nearly all), figures and article numbers (s09-c05), short verse lines (s15-c10 p. 95), abbreviations in s07-c15 (*ms*, *ns*, &). Also wrong real words (*reconduire* for *l'éconduire*, s05-c13 p. 108),
     raw OCR in s06-c06, and *Jean-Christophe* (Wikisource) follows a later edition than the cahiers (Reinhart / Kœchert).
     **~30 of 40 of these errors are already right in archive.org's own text** (`pages()[...]['lines']`), so: ✅ free pass done 2026-12-25 (`scripts/restore_missing.py --apply`, one-off: do NOT re-run; undo log `raw/ia/restored-log.json`): 10,592 additions, ~31,800 words, in 235 pieces;
     *Jean-Christophe* skipped (other edition). Checked on scans before applying: 33 of 36, then 24 of 24 right in the words, but archive.org misreads FIGURES: the 2,668 additions holding one are in `raw/ia/restored-figures.json`.
     ✅ re-measured on 40 new pages (seed 5151, `raw/fullpage-test2`): **16 of 40** still lose or change content (4 of them other-edition pages), was 23.
     ⛔ **INVENTED WORDING FOUND.** The French of 55 pieces (5,350 pages) is a May 2026 machine "vision OCR" that in places wrote plausible words that are not on the page
     (s13-c11 p. 37 *ne se mêle pas* for *continue … de se mêler*; s09-c03 p. 44; s12-c10 p. 37: all confirmed on scans). `scripts/wrong_words.py` finds them -> `raw/ia/wrong-words.json`.
     Worst 27 pieces, 2,810 pages: s01-c01 s01-c01 s01-c05 s02-c05 s02-c11 s03-c01 s03-c12 s05-c12 s05-c16 s06-c04 s06-c04 s06-c09 s07-c08 s07-c12 s08-c05 s09-c03 s11-c03 s11-c13 s11-c14 s12-c07 s12-c10 s12-c10 s13-c07 s13-c09 s13-c11 s15-c03 s15-c09. **DECIDED (Wilson, 2026-12-25): NO API for this; go through the corpus slowly, in session, adjusting as we go.**
     Method: `python3 scripts/proof.py show PIECE FIRST 8` (scans two to a sheet in `raw/proof/` + every place ours and archive.org differ), Read the sheets, settle each difference from the SCAN, write the decisions as JSON,
     `proof.py apply PIECE FILE`, then `page_map.py`, `page_marks.py --apply`, build, commit locally. Read the whole scan, not only the listed spots. Pages with no scan match (`proof.py` skips them) are checked against the piece text by hand.
     Order: s13-c11 first, then the other worst pieces (~600 pages in them carry a likely wrong word, a floor: `raw/ia/wrong-words.json`), then the rest.
     Progress: ✅ **s13-c11 DONE in French (2026-12-25), pp. 15-221**, every page read against the scan, both indexes, the table and the summaries retyped. ✅ **s01-c01 DONE in French (2026-12-25)**, all four pieces, every page read against the scan: Lettre 5 fixes, Réponse 0, Triomphe 58, Liebknecht 225. ✅ **s01-c05 DONE in French (2026-12-25)**, pp. 1-72, 145 fixes, plus Péguy's notice from the inside back cover; its English was made from a better text and already follows the true wording. English of s01-c01 *Réponse au Provincial* (was empty) translated 2026-12-25; the older copy at the foot of the *Lettre du Provincial* English page was removed (Wilson's OK). ✅ **s02-c05 *Pour moi* DONE in French (2026-12-25)**, pp. 1-54, 125 fixes, second copy of pp. 47-49 removed. ✅ ENGLISH DONE (2026-12-25), pp. 1-54: the old one stopped at p. 17 and had dropped the friends' interruptions in the letters, so all of it was redone, with page numbers (American spelling). The two other pieces of II-5 (*Contribution aux preuves*, *Courrier de Chine*) not proofread. ✅ **s02-c11 *Compte rendu de mandat* DONE in French (2026-12-25)**, pp. 1-52, about 85 fixes, every page read against the scan. Its English was made from a better text and mostly follows the true wording, but it LACKS about a page at pp. 22-24 (from "C'est pour cela que nous leur avons confié" to "un supplément de considération") and about a page at pp. 30-32 (from "Clemenceau" to "Vous m'entendez à présent ?"), has no page marks or italics, runs dialogue together, and mistranslates "sur l'air des lampions". Not on the site: pp. 53-54 and 56, Péguy's notices to subscribers, and his paragraph on the École socialiste, p. 72. ✅ **American spelling applied to all the English (2026-12-25)**: 1,688 words, 103 pieces (`scripts/american_spelling.py`; the degree *licence*, French names, Sir G. Grey and draughts of drink stay). ⚠ **PRINT DATES ARE FILL-INS:** `bonATirer` in `src/data/cahiers/*.json` is nearly always the 5th or 20th of a month, and is shown to readers. The covers say otherwise (II-10: jeudi 4 avril 1901, site 1901-02-20; II-11: jeudi 25 avril 1901, site 1901-03-05). Fix ALL together from the "bon à tirer" notices in the scans' text (`raw/ia`), because both cahier lists SORT by this date; sort by series and issue instead. ✅ **II-11 English DONE (2026-12-25)**: the two missing passages (pp. 22-24, 30-32) translated, 52 page marks, italics, dialogue breaks and about 40 wordings corrected; paragraphs and italics agree with the French on every page. ✅ **Print dates DONE (2026-12-25)**: the filler `bonATirer` dates in the 229 cahier files replaced by the real ones, read from each cahier's closing notice or from Péguy's own catalogues (VI-1 and the later lists). `dateKind: cover` = I-1 to I-7 (only a cover date exists); `finished` = II-2, III-4, IV-2, IV-4, IV-5 (only a *fini d'imprimer*). XIII-10 is blank: no date in the scans. VII-4 is kept as printed (mardi 26 octobre 1905, which was a Thursday). IV-10 is the first edition (24 January 1903); the scan is the second (22 September 1903). XIII-6 comes from the list in XIV-1. Both cahier lists now sort by series and issue. ✅ **s03-c01 *Compte rendu de congrès* DONE in French (2026-12-25)**, pp. 1-72, 37 wording fixes, 70-odd run-together paragraphs separated, title added, all 72 page numbers placed. ✅ ENGLISH DONE (2026-12-25), pp. 1-72: written afresh against the corrected French, because the old one had dropped most of p. 63, pp. 71-72, all accents, italics, headings and page marks, and had invented phrases (*Dingley* for *l'Anaon*, "half a subscriber"). *Abonnement de souscription* = "supporter subscription". Text parts and checker: `raw/translate/iii-1/`. ✅ **s03-c12 *Personnalités* DONE in French (2026-12-25)**, pp. 1-70, about 170 fixes, every page read against the scan (the old text was full of guessed words), all 70 page marks, plus Péguy's notice from inside the front cover. Pp. 71-72 are book advertisements, not on the site. Kept as printed: "Il s'assemblent" (p. 66), "es lettres" (p. 69), "vous même" (p. 35). ✅ **ENGLISH DONE 2026-12-25**, rewritten whole from the corrected French, pp. 1-70 (the old one lacked pp. 39-65 and hid the gap with two invented sentences). *Faire des personnalités* = "to deal in personalities" throughout, so that Péguy's wordplay on it survives. ✅ **s05-c12 *Petites garnisons* DONE in French (2026-12-25)**, pp. 9-182 and both closing notices, every page read against the scan; headings, italics, notes, the poem's lines and the table of contents with its page numbers restored, invented wording removed. ⚠ pp. 34-35 are MISSING from the archive.org copy: two pages of V-13 are bound in their place, and our text had copied them in. They were removed (V-13 has its own) and the gap is marked in the text; the two pages must come from another copy (Gallica). Pp. 86 and 88 are blank. Comparison tool that survives gaps: `raw/proof/x/cont.py N1 N2 START END`. Always rerun `page_map.py` before `page_marks.py --apply`. Blank in the print: 86, 88, 104, 124, 126, 178-180. 🔶 English IN PROGRESS: the notice and pp. 9-43 done 2026-12-25 (working copy `raw/translate/petites/a.md`; the old fragment held summaries and a *Savonarole* article that is not in this cahier). ✅ ENGLISH DONE (2026-12-25), pp. 9-182 and the closing notices (42,700 words), checked paragraph by paragraph against the French; only pp. 34-35 are missing, for want of another copy. NEXT: the next worst French piece, s05-c16. Terms: dispatch (*courrier*), functionary, Popular University, the town, free collège; newspaper and street names stay French; when the last section is in, remove the bracketed closing line and update `translationNotes`. **Social-preview image (og:image): the site has none; DEFERRED by Wilson 2026-12-25 until a possible site redesign.** When page numbers are missing at the ends of a cahier, read them on the scan and add them to SEEN in `scripts/page_marks.py`. Fetch all the scans of a piece once (`proof.py show KEY 0 999`) before reading. The tool skips pages the map cannot place, so ALWAYS check that printed page numbers run on without a gap and fetch the missing image. Not checkable on our scan (HathiTrust splices, corrected by sense only): pp. 20-21 (two "248e" supplied) and pp. 118-121 (three "183e" supplied; a date before "soir." on p. 118 may be missing); the scan has four pages of *Un cas de conscience* bound in there.
     ✅ **s05-c16 *Le congrès de Dresde* DONE in French (2026-12-25)**, pp. 1-233: word-by-word and punctuation comparison with archive.org's text, every disputed spot settled on the page image (pages with no disputed word were NOT opened). About 25 *Protokoll* notes, lost phrases (pp. 17, 86, 128), headings, bold speakers, page numbers and the Vorwaerts bookshop list (pp. 232-233) restored. Left off the site: pp. 235-250 (table of the cahier; much of it also stands in s06-c01) and pp. 251-254 (a canon of Laval's letter against Challaye, still "to decide"). Péguy's two opening notices (unnumbered pages) restored too. ✅ English COMPLETE 2026-12-25 (notices and pp. 1-233), checked page by page against the French (marks, paragraphs, punctuation, figures); pushed and deployed 2026-12-25. p. 112 "condamnés de fois" is garbled in the print itself; the English gives the evident sense. Fixed choices: *comité directeur* = executive committee; *rapporteur* = reporter; *Hilarité* = Hilarity, *Rires* = Laughter; *Très juste* = Quite right; *sifflets* = hisses; *Morale de parti* = Party Morality; *Concessionnards* = Concession-Mongers; *gens de lettres* = men of letters. Tools: `raw/proof/x/cont2.py` (words), `fine.py` (punctuation, paragraphs).
     ✅ **s06-c04 (VI-4, Péguy *Un essai de monopole* pp. VII-XLVIII + Allier *Madagascar* pp. 3-169) DONE in French (2026-12-25)**: rebuilt in printed order from archive.org's words, our figures and italics kept, 29 footnotes put back in place, pp. 67-68 and pp. 153-156 + 169 of the table restored; about 60 page images opened for disputed spots, every page of Allier's text since read against its image too (38 corrections, 162 pages marked), **his English DONE whole (2026-12-25, `raw/translate/vi4/al/`: sixteen articles, three appendices, table)**, *congréganiste* = "religious-order" in both pieces. Péguy's piece: every page since read against its image (about 50 more slips corrected), all pages marked, **English DONE whole (2026-12-25, `raw/translate/vi4/`)**. Both short notices (n55 maps, n229 *Siècle*) now on the site, FR + EN.; open his unread pages as we go (the passages Péguy quotes agree in both texts). Tools: `raw/proof/vi4/` (rebuild.py, finish.py, annex.py; do not re-run onto the site files).
    ✅ **s06-c09 (VI-9) French DONE (2026-12-25, local)**: *Textes formant dossier* (pp. VII-XLIII) and *La délation aux Droits de l'Homme* (pp. 3-112), every page read against its image; 102 corrections in *La délation* (invented wording, missing lines), 146 pages marked. Printed oddities kept (1901/1903 dates; 3.000 vs 5.000 francs, pp. 21/44). Left off: the cahier's analytic table, pp. 115 ff. (p. 118 is blurred in this scan), and the standard catalogue notice in front. English of *Textes formant dossier* DONE whole (2026-12-25; *délation* = "denunciation", *fiches* = "index cards", *honnête homme* kept French where Péguy means the type). English of *La délation* done 2026-12-25 (all of pp. 3-112, 846/846 paragraphs, 110 page marks; the misplaced page is replaced; one missing *pas* on p. 44 restored in the French from the scan). Next French: s07-c12.
    ✅ **s06-c14 (VI-14) *La délation aux Droits de l'Homme*, the two-page follow-up (pp. 551-552): French proofread against the scan, English done (2026-12-25, local).**
    ✅ **s07-c08 (VII-8) French DONE (2026-12-25, local)**, all three pieces, every page read against its image and compared word by word with archive.org's text: *Louis de Gonzague* (pp. XV-XXXII, 15 fixes), Spire's *Et vous riez* (pp. 3-89; p. 71, the end of *Les platanes*, was missing whole and is restored), *Cahiers de la Quinzaine* (pp. 95-112, about 110 fixes, italics and Greek restored). Left off: subscription terms (pp. 91-92), tables, front notices (pp. II-X, mostly also in s06-c01/s07-c01), *Du même auteur* (p. XXXIV). ENGLISH of both Péguy pieces DONE whole (2026-12-25, local): *Louis de Gonzague* (redone; the old one stopped at p. XXII) and *Cahiers de la Quinzaine*. Choices: *balle au chasseur* = "hunter ball"; *l'événement se déclanche* = "the event should be let loose"; *race* kept French; *bon à tirer* = "pass for press"; French kept where spelling or sound is the point. English of Spire's *Et vous riez* still only a title (verse). s07-c07 CHECKED on the scan: pp. 21 and 39 do print "tu nous a fourni", and archive.org's text has "forcem ilitaire" on p. 88; our text (from Wikisource) has the corrected readings, kept because Péguy says they are what he wrote.
    ✅ **s07-c12 (VII-12, Challaye, *Le Congo français*) French DONE (2026-12-25, local)**: pp. 7-112, every page read against its image, then every sentence looked up in archive.org's text. All 112 notes now stand under the paragraph that calls them (most had been raw OCR dropped into the text; those of pp. 90-105 partly INVENTED wording and figures); page marks complete (pp. 9-11 and 20 carry no text of the piece). Printed oddities kept (« ce Congo; qu'il avait exploré », p. 15; « En 1900, M. Étienne » p. 39, where the sequel shows 1890; Brazza's letter dated 1903, p. 105). The table of concessions (pp. 76-79) is caught in the binding: company names and territories hidden there stay « … » (another copy, or Lefébure's thesis, would fill them). Left off: catalogue, tables, notices pp. 113 ff. ENGLISH DONE whole (2026-12-25, local; replaces the 3,088-word summary): *cahier des charges* = "schedule of conditions", *corvée* = "forced labor", *factorerie* = "trading post", *rafle* = "clean sweep"; *race*, *tirailleurs*, *chicotte* kept French.
     The ENGLISH of s13-c11 was made from the old, partly invented French: it must be redone (pp. 79, 99-101, 110, 156, 164 are the worst).
     s01-c01 Liebknecht: p. 83 had been overwritten with Drumont's article from pp. 87-89 (retyped from the scan); several reversals of sense (p. 111 *au-dessous* had *au-dessus*; p. 136 *je le nie* had *je le sais*).
     Its ENGLISH is ~5,900 words against 30,000: it leaves out the printed documents (the three Fackel articles, press cuttings, interviews, Zola's letters) without telling the reader. The English of *Réponse au Provincial* is EMPTY (one page).
     Faster working tools (not in git): `raw/proof/x/sh.sh KEY FIRST COUNT` writes `raw/proof/text.txt` + `diff.txt`; `raw/proof/x/fx.py` applies (old, new) pairs, each required to stand exactly once. Rerun `page_map.py` after every batch of edits or the next slice of text is misplaced.
     `apply` turns verse line-end dashes round and strips two-space line breaks: restore both AFTER the last apply (`raw/proof/x/breaks.py`).
    ✅ **s08-c05 (VIII-5, Péguy, *De la situation faite au parti intellectuel dans le monde moderne*) French DONE (2026-12-25, local)**: pp. 7-72, every page read against its image, then compared again with archive.org's text (only OCR noise left). 70 corrections: invented or misread wording (« un empire de son scholarque » for « une école », « à ses amis à sa société » for « au moins à sa sécurité »), dropped and doubled phrases, ten lost paragraph breaks, page marks 7, 71, 72, the date (27 novembre 1906), full printed title. Left off: catalogue and notices after p. 72 (see PAGES-NOT-ON-SITE.tsv). ENGLISH DONE whole (2026-12-25, local; replaces the May version made from Wikisource): *politique* = "policy", *défroqué* = "unfrocked priest", *tare* = "taint", *véreux* = "worm-eaten", *selon le siècle* = "according to the secular world", *arrière-pensée* = "afterthought", *partisan* = "partisan"; *race*, *normaliens*, *rapporteur* and Hugo's rhyme words (p. 57) kept French; *Polyeucte* lines translated without rhyme.
    ✅ **s09-c03 (IX-3, Étienne Buisson, *Le parti socialiste et les syndicats*) French DONE (2026-12-25, local)**: pp. 7-124, REBUILT page by page from archive.org's wording and every page read against its image. The May text was bad throughout: about 620 places differ, with invented sentences, wrong figures (400.000 for 500.000, 200.000 for 300.000), a missing chapter heading (VII), two passages printed twice, notes run into the text. Now: nine chapter headings, 25 notes placed after their calls, page marks 7-124. Left off: subscription notices after p. 124. ✅ ENGLISH DONE (2026-12-25, local): translated whole from the new French, pp. 7-124, 25 notes, replacing the version made from the bad text; paragraph for paragraph (483), page marks identical. *syndicat* = trade union / union, *syndicalisme* = syndicalism, *corporatif* = trade, *Bourse du Travail* = Labor Exchange, C. G. T. / P. S. / P. O. F. / R. P. kept as initials, *jaunes* and *rapporteur* in French. ⚠ The skip in the scan numbering (printed p. 83 = scan 446) means a page can be missing from a proofing run: check printed numbers.
    ✅ **s11-c03 (XI-3, Albert Thierry, *L'homme en proie aux enfants*) French DONE (2026-12-25, local)**: pp. 3-210 + contents and colophon, REBUILT from archive.org's wording, every page read against its image. About 555 places differ from the May text (invented phrases, dropped lines, one page and a half printed twice, running heads inside sentences). Now: two books, 50 numbered chapters with their section numerals, epigraph signed Saint-Cyran, 2 notes, closing date line, contents list, page marks 3-214. Left off: catalogue notice after the colophon. ✅ English DONE (2026-12-25, local): first complete translation, every page mark, paragraph for paragraph; four misread letters in the French fixed on the way. Next: s11-c13 French, then its English (queue "3-10": s11-c13, s11-c14, s12-c07, s12-c10, s13-c07, s13-c09, s15-c03, s15-c09; one push + one deploy at the very end).
    ✅ **s11-c13 (XI-13, *Les Milliet* I) French + English DONE (2026-12-25, local)**: pp. 1-114 rebuilt from archive.org's wording, every page read against its image; the page of the table is missing from the scan.
    ✅ **s11-c14 (XI-14, *Les Milliet* II) French + English DONE (2026-12-25, local)**: pp. 1-107, same method (tool: `raw/proof/rb/`, not in git); table left out.
    ✅ **s12-c07 (XII-7, Suarès, *Tolstoï vivant*) French + English DONE (2026-12-25, local)**: pp. 7-184, same method; table left out.
    ✅ **s12-c10 (XII-10) both pieces French + English DONE (2026-12-25, local)**: Milliet, *Cinq ans au Mexique*, pp. 1-146; Péguy, *Œuvres choisies* notice, pp. 149-174 (the site had said 153-172). First English of both; Milliet's printed table left out.
    ✅ **s13-c07 (XIII-7, Milliet, *Les Milliet* X, *La Commune et le second siège de Paris*) French + English DONE (2026-12-25, local)**: pp. 1-119, every page read against its image; English redone from the corrected French.
    ✅ **s13-c09 (XIII-9, Milliet, *Les Milliet* XI, *Un cas de conscience*) French + English DONE (2026-12-25, local)**: pp. 11-140 and the colophon, every page read against its image; English redone from the corrected French.
    ✅ **s15-c03 (XV-3, Joseph Reinach, *La loi militaire*) French + first English DONE (2026-12-26, local)**: pp. 13-308 with the text of the law of August 7, 1913, its table and the colophon, every page read against its image; the printed table of contents and the back cover list are left out.
    ✅ **s15-c09 (XV-9, Maxime Vuillaume, *Mes cahiers rouges* X, *Proscrits*) French + first English DONE (2026-12-26, local)**: pp. 19-190 and the colophon, every page read against its image; the old English said only that the source was unreadable. Plate captions kept, plates left out; name index and table of contents left out. Pages 74-75 are double-struck in the scan: compare with another copy if one turns up. Queue 3-10 complete.
    ✅ **s13-c11 (XIII-11, Maxime Vuillaume, *Mes cahiers rouges* VIII, *Deux drames*) French rebuilt + complete new English DONE, pushed + live 2026-12-26 (24f58d3)**: pp. 15-188, colophon (p. 208) and closing notice (p. 220), 759 paragraphs and 102 notes matching in both languages. Pages 20-21 and 118-121 are missing from the scan (another book is bound in their place): text from HathiTrust, NOT read against images, page numbers shown without a link. Indexes, table of contents and the summaries of the eight red cahiers (pp. 193-207, 213-219) left out of both languages (the summaries were on the site before).
    ✅ **s15-c07 (XV-7, René Salomé, *Notre pays*) French rebuilt + first English DONE, pushed + live 2026-12-26 (37a8e29)**: pp. 9-97 and the colophon (p. 103), every page read against the scan; 571 blocks, 1,617 lines matching line for line; English unrhymed. Table of contents and catalog left out.
    ✅ **s13-c10 (XIII-10, Joseph Melon, *L'ami désabusé*) French rebuilt + first English DONE, pushed + live 2026-12-26 (e22c60d)**: 13 poems, pp. 11-106, every page read against the scan; 1,340 lines matching line for line; English unrhymed. The publisher's notice for the Louvre drawings (pp. 109-112) and the table are left out. This copy has no colophon, so no bon à tirer date.
    ✅ **s10-c11 (X-11, Vuillaume, *Mes cahiers rouges* VI, *Au large*) French rebuilt + first English DONE, pushed + live 2026-12-26 (4cd7fd8)**: pp. 287-360 and the colophon (p. 384), every page read against its image; 578 paragraphs, 10 notes, matching in both languages. The two indexes (pp. 363-371), subscription notices and table of contents left out. Red cahiers still without English: s11-c09 (placeholder; once stopped by the content filter).
    ✅ **s14-c11 (XIV-11, Vuillaume, *Mes cahiers rouges* IX, *Lettres et témoignages*) French rebuilt + first English DONE, pushed + live 2026-12-26 (6434c1f)**: pp. 15-137, the note on p. 155 and the colophon (p. 164), every page read against its image; 681 paragraphs, 79 notes, 100 page marks, matching in both languages. The two indexes (pp. 143-153), table of contents and back-cover catalog left out. h5/h6 styles added to `src/styles/global.css` (18 other files use them).
    ✅ **s11-c09 (XI-9, Vuillaume, *Mes cahiers rouges* VII, *Dernier cahier*) French rebuilt + first English DONE, pushed + live 2026-12-26 (6db8bd6)**: pp. 13-143, errata p. 145, colophon p. 151, every page read against its image; 1,213 paragraphs, 60 notes, 125 page marks, matching in both languages. No passage blocked by the filter. Left out: two indexes, list of works, table of contents. (done since, see below) Was still without full English: red cahiers II-IV (s09-c11 1,475 of 23,442 words; s09-c12 and s10-c07 almost none). Its errata correct Cahier I p. 83 (*débiteur* → *créancier*) and Cahier III p. 300 (*boulevard Haussmann* → *faubourg Saint-Honoré*): NOT applied to those pieces.
    ✅ **s09-c10 (IX-10, Vuillaume, *Mes cahiers rouges* I, *Une journée à la cour martiale du Luxembourg*) French rebuilt + complete new English DONE 2026-12-26, pushed + live (d373a62)**: pp. 9-96 and the colophon (p. 108), every page read against its image; 610 paragraphs, 29 notes, 78 page marks, matching in both languages. Replaces a partial English and a French that opened with catalog pages. Left out: catalog, subscription notices, table of contents.
    ✅ **Red cahiers II, III, IV (Vuillaume) French proofread in full + complete new English DONE 2026-12-26, pushed + live (9694175)**: s09-c11 (IX-11, *Un peu de vérité sur la mort des otages*, 93 page marks), s09-c12 (IX-12, *Quand nous faisions le « Père Duchêne »*, 97 page marks, 863 paragraphs), s10-c07 (X-7, *Quelques-uns de la Commune*, pp. 11, 21-141 and the colophon p. 142; 116 page marks, 982 paragraphs, 41 notes). Paragraphs, notes and page marks match in both languages. All the red cahiers now have full French and full English. Left out: half-titles, indexes, catalog and subscription notices, tables of contents.
    Page links: a page with no scan is `null` in `page-scans.json` (number without link).
    ⚠️ **After any rebuild that changes a piece's `[p. N]` marks, run `python3 scripts/sync_page_scans.py --apply`** (the site pairs marks and scan links by order; 13 pieces rebuilt since VII-8 had drifted links, fixed 2026-12-26).
     ✅ Verse line breaks: `scripts/verse_breaks.py` (2026-12-25) gave ~33,000 lines in ~150 FR/EN pieces real line breaks; spaces only, words verified identical. Not covered: prose plays, where a speaker's name still runs into the speech (s07-c14, s04-c14, s06-c12, s04-c16).
     ✅ s12-c09 *L'ordination*: pp. 15-34 stood twice, spliced mid-sentence; repaired, pp. 60 and 90-92 corrected from the scan.
     `scripts/doubled_passages.py` lists passages doubled in our text but printed once in the book (11 left in 10 pieces; largest s02-c05 772, s13-c09 278): fix each when its piece is proofread.
     Image numbers: archive.org `page/nN` can be offset from the text-layer index (13 in s12-c09's volume): check the printed number on the image.
     (The working [NOTE] at the end of s12-c09 FR is removed.) Also found: three EN pages that say only "OCR source text is unreadable" (s13-c10, s15-c07, s15-c09; all three done 2026-12-26).
     It cannot help text restored from archive.org (one reading only).

**Order:** ~~Ève fill and splice~~ (site done, provisional) → ~~deploy~~ (2026-12-24) → ~~B0 boundaries~~ (done) → ~~build + pilot~~ (ran) → ~~B1 restore French~~ (done) → ~~re-run pilot~~ (done) → Wilson reads → Péguy slice →
other authors → verse → back-matter headnotes → EN checks → filter-blocked pieces → deploy.

---

# v2 (2026-08-24), kept for detail

Re-planned 2026-08-24 (Fable session), superseding the 2026-07-16 v1 (in git
history at `676ddcf`). Execute in cheaper sessions per the model column.
`scripts/audit-pieces.py` (EN coverage), `scripts/audit-corpus-noise.py`
(FR quality → `audit-screens/corpus-noise.tsv`) and
`TRANSLATION-CONVENTIONS.md` (frozen) are the sources of truth; this file is
the map, not the tracker.

## 0. Verified state, 2026-08-24

Counted by body word-count of `src/content/pieces/*.{fr,en}.md`, not by the
audit's `fr_prose` column (that column is a prose-*line* count, ~15× smaller
than words — don't read it as a word gap).

| | |
|---|---|
| Pieces / cahiers | 267 / 229 |
| FR corpus | **6.33M words**, 0 EMPTY_FR, 0 LOW_PROSE_FR |
| EN corpus | **3.15M words** |
| Substantive pieces (FR ≥ 100 w) | 267 → full EN (≥80%) **123** · partial 8 · excerpt 51 · stub 70 · missing 15 |
| **EN gap** | **144 pieces · 3.30M FR words** — Péguy 41 pieces / 730k · other authors 103 pieces / 2.57M |
| FR noise ledger | 81 re-OCR targets: 4 with archive.org scans (all filter-blocked), **61 Gallica-only**, 16 back-matter |
| Git | `main` 4 commits ahead of origin (unpushed — protected, Wilson's call). `raw/` (679 MB) is untracked and *not* gitignored |

**Two v1 assumptions are now false:**

1. **Ève is not blocked.** Wilson's English *Ève* is on disk at
   `~/wroot-press/peguy/edited/eve.md` (67,104 words, the print edition's
   copy-edited text; drafts also at `~/Documents/Text/Eve_Charles Péguy*.docx`,
   2020–21). Nothing was ever "owed" — v1 looked only inside this repo.
   C2 can run immediately.
2. **Phase B does not gate Phase C wholesale.** Of the 144 gap pieces, 74 already
   have clean-source FR (`skip` on the ledger — Wikisource/Gallica text layer or
   already re-OCR'd); only 45 `old-ocr` + 22 `reocr` + 3 filter-blocked need FR
   work before translation, and the dirtiest of those are back-matter that gate 1
   says gets a headnote, not a translation. B and C interleave per piece:
   a piece is translation-eligible when its FR is `skip`/clean, whatever the
   corpus-wide ledger says.

## 1. Decisions taken (don't reopen inside a wave)

- Gate 1 back-matter — **split standard** (`TRANSLATION-CONVENTIONS.md` §8): full EN for anything Péguy wrote; FR + EN headnote for catalog matter, and a headnoted piece counts COMPLETE.
- Gate 2 Ève — **ingest Wilson's translation** (§9). No verse pipeline.
- Filter-blocked pieces (5) — **bracketed to a closing manual pass** (Wilson, 2026-08-10). `audit-screens/filter-blocked-pieces.md` has leaf ranges and saved partials.
- **New, this plan: translation runs go through the API (Batch), not Claude Code agent fleets.** See §3. Wilson confirms at the §3 gate.

## 2. Remaining decision gates for Wilson

| # | Gate | Answerable in one word |
|---|---|---|
| G3 | **Model + go for the EN run** (hard stop #6) — one gate per slice (Péguy slice, other-author slice), not per wave, because the dollar figures are small and his attention is the scarce resource. Numbers in §3. | "Opus, go" / "Sonnet for others, go" |
| G4 | **Gallica-only FR (61 pieces):** Chrome/curl/Playwright are TCP-reset by gallica.bnf.fr; Safari works. Options: (a) Wilson downloads PDFs from Safari in batches as asked (~61 downloads, a few minutes each session); (b) try HathiTrust/other alt scans first (worked for s13-c11); (c) accept mechanical denoise only and move on. Recommendation: **(b) then (a) only for pieces that are translation input; (c) for catalog back-matter.** | "b then a" |
| G5 | **Push `main`** — 4 commits local. `git push origin main`. | "push" |
| G6 | `raw/` hygiene — add `raw/` to `.gitignore` (it's regenerable scans + OCR work files, 679 MB; nothing in it is the site's source of truth — piece files are). Recommendation: yes. | "yes" |

## 3. The EN run — sizing and mechanism

**Why API + Batch instead of agent waves:** ~3.3M words in Claude Code sessions
means ~15 waves × subagent fan-out on an 8 GB machine, each burning plan quota
and needing a hard-stop check-in; the same work as scripted Batch jobs is
resumable, deterministic in chunking, runs unattended, and costs tens of
dollars. The frozen conventions file becomes the cached system prompt, so
every chunk sees identical rules.

Token sizing (French ≈ 1.35 tok/word, English ≈ 1.3; +~35% input for the
conventions prompt, serial glossary, and chunk overlap; +~25% output for
adaptive thinking):

| Slice | FR words | Input tok | Output tok | Opus 5 std / batch | Sonnet 5 std / batch |
|---|---:|---:|---:|---:|---:|
| Péguy (41 pieces) | 730k | ~1.8M | ~1.3M | **$42 / $21** | $30 / $15 |
| Other authors (103) | 2.57M | ~6.0M | ~4.5M | $142 / $71 | **$85 / $43** (intro pricing to 2026-08-31: $57 / $29) |
| **Whole gap** | 3.30M | ~7.8M | ~5.8M | **$184 / $92** | $115 / $58 |

Prices: Opus 5 $5/$25 per MTok, Sonnet 5 $3/$15 (intro $2/$10 through
2026-08-31), Batch = 50%. Model per `feedback_opus-for-authored-prose`:
Péguy's own prose on **Opus 5**; other authors on **Sonnet 5** is defensible,
but the all-Opus premium for the whole corpus is ~$34 in Batch — worth
offering Wilson the all-Opus option since it removes a quality seam between
Péguy and his contributors on the same site. Recommendation: **all Opus 5,
Batch, ≈ $92 + QA re-runs, budget $150.**

**Build (one Sonnet session, ~half a day):** `scripts/translate-batch.ts`
— reads a piece's FR, chunks on paragraph boundaries (~2.5k FR words/chunk,
one paragraph of overlap for continuity), prepends the conventions file
(`cache_control`) + the serial glossary for long serials (§7 of conventions),
submits a Message Batch per wave, polls, reassembles by `custom_id`, writes
the `.en.md` with the §5 frontmatter contract (`translationDate`,
`translationModel`, `titleEn`), and refuses to overwrite an existing EN
segment when extending a partial (§6: extend, never retranslate what's good).
Pilot on 3 pieces (one stub, one excerpt-to-extend, one serial installment),
Wilson reads the rendered pages, then the slice runs.

## 4. Phases

### A — FR holes: closing manual pass only (Wilson + Sonnet)
- [ ] 5 filter-blocked pieces (s11-c09 Vuillaume, s07-c05 courrier-de-russie, s04-c01 Crainquebille, s04-c05 Zola, s09-c01 parti-intellectuel tail). Retry once each via the API path first — s04-c18 turned out non-deterministic. What still blocks, Wilson transcribes from `raw/scans/`, Sonnet splices. Do this **last**; it never gates anything else.

### B — FR quality, scoped to what matters (Sonnet)
- [ ] Split the 61 Gallica-only targets: (i) translation input for Phase C → must be re-OCR'd first (G4 path); (ii) catalog back-matter → mechanical `denoise-fr-pieces.py` only, headnote in C4; (iii) already-full-EN pieces → cosmetic, opportunistic.
- [ ] Re-OCR the 22 `reocr` pieces that have scans (existing `reocr-*.workflow.js` pattern, ≤5 vision agents).
- [ ] Exit: every Phase-C input piece is `skip`/clean on the ledger; corpus-wide "top score < 5.0" becomes a stretch goal, not a gate.

### C — EN completion (API Batch; build on Sonnet, run per G3)
- [x] **C2 — Ève DONE 2026-08-24** (`a91e41c`): 15w stub → 66,995w. 35 quatrains have no English (worksheet: `EVE-GAPS.md`, 35 anchored slots for Wilson to fill; the print edition needs the same insertions). Original task text: align `~/wroot-press/peguy/edited/eve.md` to `s15-c04--eve.fr.md`, frontmatter per §5 with `translationNotes` crediting Wilson, render, Wilson reviews. Closes the largest single Péguy stub (60k words) for zero API cost. Also cross-check the other 13 shelf editions against `.org` — they were built *from* `.org` EN so are probably circular, but `early-peguy`, `polemical-essays`, `dialogues-with-history` bundles contain copy-edited text that may be *better* than the `.org` copies (like the L771 "Adam, the elect" fix in Victor-Marie); port fixes back where the shelf is newer.
- [ ] **C0b — build + pilot** `translate-batch.ts` (above).
- [ ] **C1 — Péguy slice** (41 pieces / 730k, minus Ève): biggest first — Waldeck-Rousseau testament 80k, Congrès de Dresde 52k, Petites garnisons 37k (after re-OCR), Texte sans commentaires… Includes the fresh translation of `s04-c11` (old EN is bylined Berth, doesn't match corrected FR).
- [ ] **C3 — other-author slice** (103 pieces / 2.57M): serials keep per-serial glossaries (Milliet, Vuillaume, Jean-Christophe remainders, Suarès, Allier's two 150k+75k Separation volumes, Reinach's Loi militaire 70k).
- [ ] **C4 — back-matter**: headnotes for catalog matter (16 pieces), full EN for Péguy-authored notices. Haiku-cheap.
- [ ] After each slice: `audit-pieces.py` → build → commit.

### D — EN QA (Sonnet/Haiku)
- [ ] Extend `audit-pieces.py` with EN length-ratio + noise flags so "quality English" is measurable (the EN side currently has no noise ledger).
- **DECIDED 2026-08-24: no stanza/paragraph correspondence check.** The Ève ingest showed length ratio cannot detect interior omissions (Ève reads 111% of the FR by words while missing 35 quatrains), and a corpus-wide alignment pass was offered and **declined**. Do not re-propose it. Completeness stays measured by ratio, with the known limitation recorded here.
- [ ] Mechanical checks per wave: *race* read in context (grep EN for `\brace\b`; right where the author means peoples or races as such, wrong where he means lineage, stock or kind; Wilson, 2026-12-26), unrendered `[^n]` footnotes, `notebook[cahier]` artifacts, duplicate H2s.
- [ ] Work the §10 normalization backlog: `[^n]` footnotes (11 files, reader-facing loss — first), `titleEn` backfill 0/267, `translationDate` backfill, register sample of pre-C0 "full" translations (1 per series; "full" = long enough, not yet vetted).
- [ ] Rendered-page spot read: 1 piece per wave, Wilson's eye on the Péguy ones.

### E — Integrity + done (Haiku/Sonnet)
- [ ] Retire `COM_*` flags (267 spurious `COM_MISSING` now); 4 `AUTHOR_MISMATCH` → exemption list.
- [ ] Delete the 3 placeholder stubs + cahier-JSON rows (s08-c07/s08-c15 `untitled`, s10-c04).
- [ ] Split s10-c09/s10-c10 *Dans la maison* at the cahier break.
- [ ] Works/serials axis reads correctly both ways; `.gitignore raw/`; push; deploy (prod deploy = hard stop #2).

**DONE means:** zero EMPTY/LOW/NO flags both languages · every substantive
piece has EN ≥ 80% of FR or a recorded gate-1 headnote exemption · every
Phase-C input piece was clean FR when translated · EN mechanical checks
zero · build passes · deployed · memory updated.

## 5. Session sequence and calendar

| # | Session | Model | Wall-clock |
|---|---|---|---|
| 1 | C2 Ève ingest + shelf cross-check | Opus | 1 session |
| 2 | Build `translate-batch.ts`, pilot 3 pieces, Wilson reads | Sonnet | 1 session + review |
| 3 | B: classify the 61 Gallica targets; re-OCR the 22 scanned `reocr` pieces; G4 downloads for C-input pieces | Sonnet | 3–5 sessions, interleaved |
| 4 | C1 Péguy slice — G3 gate, submit batches, ingest | Sonnet (driving the script) | ~2–3 days mostly waiting on Batch |
| 5 | C3 other-author slice — G3 gate, submit, ingest | Sonnet | ~1 week, waves of ~20 pieces |
| 6 | C4 + D + E | Haiku/Sonnet | 3–4 sessions |
| 7 | A closing manual pass | Wilson + Sonnet | as his time allows |

Realistic: **FR+EN complete online in 4–6 weeks of calendar** at ~1–2
sessions/week, dominated by QA and Wilson's read-throughs, not by
translation throughput. API spend ≈ $100–150 total.

## Redesign idea (Wilson, 2026-12-26): AFTER the Vuillaume cahiers; not started, not approved to build
The Boutique des Cahiers, 8 rue de la Sorbonne, as the front door: the green shopfront (Wilson's own 2022 photo is the reference), then the shelves inside with the cahiers as volumes; click one, pull it down, open it and page through the scan like a book. Wilson saw a hyper-realistic version of this on Twitter: it is **Folio**, https://proclus381.github.io/folio/ (code: github.com/proclus381/folio), and its reader is the structure he wants.
- Folio, as read from its code (2026-12-26): one page, no server, plain JavaScript modules on three.js (3D) and pdf.js (pages). `shelf.js` = books on a plank, the chosen one turns face out and comes forward; `reader.js` + `openbook.js`/`leaf.js`/`turning.js` = the book opens and its leaves turn; bindings, paper and lamps are drawn by shaders; it ends in single pages, search, bookmarks, a loupe. It is a personal library: readers add their own PDFs, kept in their browser, so it has no address per book. We would need fixed books, a web address per cahier and page, paper wrappers instead of cloth boards, and page images loaded a few at a time.
- **Licence: GPL-3.0.** We may use and change the code, but the site's reader code would then have to be published under the GPL too (the texts and translations are not affected). **DECIDED (Wilson, 2026-12-26): publishing the reader code is fine, so we can build on Folio's code.** Keep its licence and credit notices. Making any repository public still gets its own OK when the time comes. Fonts are SIL OFL, three.js is MIT.
- **One-shelf trial built 2026-12-26** (approved as a trial only): four cahiers (IV-1, IV-5, VII-5, IX-1) in their original paper covers, open to their scans, with the French/English of the open pages beside them. Private artifact: https://claude.ai/artifact/LofR4FiA7hkfqoUDDsFveU . Source: `~/charlespeguy-boutique` (local git, `NOTES.md`). **Version 2, same day, on Wilson's word:** the cahiers lie in a flat stack, spines titled the French way, and the chosen one is drawn out; the pages are set by us on the original page breaks, French or English switched inside the open book, and the page scans are gone (covers and the two photographs stay). Type is larger on phones and can be changed in five steps (a printed page then runs over several leaves, 108, 108 · 2). Each cahier is now under 1.5 MB, so all 229 would be practical. **Version 3, same day (Wilson's Yes):** 33 cahiers, every one whose English is complete and page-marked, in a stack for each series; a finished cahier is added with a line in `build/more.py` (see `NOTES.md` there). Still missing for the real thing: a web address per cahier and page, and the shopfront.
- The photo shows two children: use it as reference only, do not put it in the repo or on the site.
- Better reference (Wilson, 2026-12-26): a straight-on photo of the shopfront with nobody in it, `~/.claude/uploads/39cc9ac9-74de-4fde-acfd-060095fd5268/014d2c36-image.jpg`. Photographer and rights unknown: a guide for our own drawing, not for publication unless cleared.
- Period photos (found 2026-12-26; charlespeguy.fr/galerie/6 fails over https because its certificate does not match, but opens at http://www.charlespeguy.fr/galerie/6; copies taken from the Wayback Machine): `raw/boutique/` (not in git): `boutique-1-jpg.png` the old shopfront (Wayback 20220707223046), `dans-boutique-jpg.png` and `dans-boutique-2-jpg.png` Peguy inside, captioned 1910-1911 (Wayback 20151117). About 600 px wide. An Orleans city brochure credits a portrait of Peguy in the shop to Dornac; the Centre Charles Peguy (Orleans) is the place to ask for larger copies and rights. Rights not checked: do not publish yet.
- What they show: the cahiers lay FLAT IN STACKS on floor-to-ceiling open shelves, not spine-out. Same X-shaped transom over the door as today; no lettering on the front then.
- Every cahier page keeps its plain address and text (search, phones, screen readers); the shop is a way in, not a replacement.
- The social-preview image waits for this.

**Closing pass on the filter-blocked pieces (Wilson, 2026-12-26: "Go through all these before the push and deploy"; in session, no API, on Opus 5.6; local commits only, ask for ONE push + deploy when all are done):**
- [x] s07-c05 *Courrier de Russie*: French proofread against scans 18-37, complete English (37 paragraphs each). Nothing blocked.
- [x] s04-c01 *L'affaire Crainquebille*: French proofread against scans 10-85 (chapter openings and lost lines restored), complete English (215 paragraphs each). Nothing blocked.
- [x] s04-c05 *Textes et commentaires: Émile Zola*
- [x] s09-c01 *De la situation faite au parti intellectuel... gloire temporelle*: French rebuilt from Wikisource and read against scans 14-150, English corrected throughout (260 paragraphs each). Nothing blocked.
- [x] s07-c05 *Le 22 janvier* (Avenard): French rebuilt and read against scans 44-292 (pp. 3-247), complete English (1,013 paragraphs each). Nothing blocked. **All five pieces done.**

**English queue, worked in session, no API (each batch its own OK from Wilson):**
- [x] IV-12 *Introduction à la métaphysique* (2026-12-26): French read against scans 85-167 (pp. 2-80 and the cover notices; the last lines of the Ostrogorski table, p. 60, were missing and are back), complete new English (222 blocks and 78 page numbers in each). Method note: both OCR readings turn some semicolons into colons; `raw/proof/rb/colons.py VOL FIRST LAST OUT.png` makes a contact sheet of every colon to settle them by eye.
- [x] IV-2 *L'aube fraternelle*, Moselly (2026-12-26): French read against scans 89 and 94-187 (pp. 5-95, the cover notice and the colophon), complete new English (374 blocks and 89 page numbers in each). One misprint corrected: *Elle crient* (p. 46). Slang words kept in French only where the text quotes the word itself.
- [x] **First API batch (`iv-a`), approved by Wilson 2026-12-26 for these three texts only, cap $2; cost $1.20 (41,700 French words, 14 sections, 0 failed).** IV-10 Rolland *Beethoven*, IV-13 Lazare's letter to Leroy-Beaulieu, IV-18 Péguy *Affaire Dreyfus*. The English followed the French closely; the faults found were in OUR FRENCH: *Beethoven* had three footnotes missing and about 30 on the wrong page, and a lost line; IV-18 had five stray fragments from IV-17. All fixed in both languages. Page marks identical; every note follows its call (`scripts/note_order.py`); no `[illegible]` left. Lazare's letter read whole against the French; the two long ones sampled only. So before each batch: `note_order.py` on the French, and look at any page where notes and calls differ.
- [x] **Second API batch (`q2`), approved by Wilson 2026-12-26 for one group, cap $6; cost $2.99 (115,400 French words, 39 sections, 0 failed, no retry).** VI-13 both Tolstoy pieces, VII-7 Porché *Les suppliants*, X-5 Suarès *Le portrait d'Ibsen*, XII-9 Benda *L'ordination*, XV-10 Porché *Nous*, XII-4 Guy-Grand's letter, XIV-8 *Les chants de l'âme réveillée*: on the site files. I-1 *Liebknecht*: whole new English in `drafts/s01-c01--l-affaire-liebknecht.new.en.md`, NOT installed, because the English there now (5,900 words) has hand-made notes that look like Wilson's own; he decides. **"Set in paragraphs" does not mean clean:** seven of these nine French texts needed real correction first (*Nous* had about 60 wrong words and invented lines; *Les chants* lacked a page; *Ibsen* was the earlier magazine version; *L'ordination* had lost about 30 "&"). So before each batch run `word_check.py`, `french_check.py` and `note_order.py` on the French and settle the differences on the page images; after it, compare paragraphs, lines and headings page by page in both languages (this found a lost section title in *Nous* and running heads in *Les chants*). English compared for completeness and sampled, not read whole.
- [x] I-1 *L'affaire Liebknecht* (2026-12-26): Wilson's partial English replaced by the new complete one at Wilson's word, his notes kept as (a)-(k); note (e) corrected (his gave the son, Karl; the text means the father, Wilhelm).
- [x] **French of the third group, read again from the page images with macOS's own text recogniser (2026-12-26, free, no API):** XI-2 *Le portique*, VIII-7 and VIII-15 Shakespeare's sonnets (missing first and last sonnets restored), VIII-8 *Le livre des livres* (opening poems restored), X-12 *Zarathoustra* (two notes and five page marks restored), X-9 *La Voce* and *Théâtre de la Révolution*, VI-16 *Libres entretiens*. Steps: `fetch_read.py` (images + reading) -> `reread.py` (rebuild + list of doubts) -> look at the doubtful pages -> `hand_fix.py` -> `install_fr.py`; where the site text is already the better one, `patch_text.py`. Caution: where the new reading and the site differ, look at the page; neither is always right (*au vif* was read *an vil*).
- [x] **Third API batch (`q3`), approved by Wilson 2026-12-26 for these nine texts only, cap $3; cost $1.89 (65,400 French words, 23 sections, 0 failed, no retry).** XI-2, VIII-7, VIII-8, VIII-15, X-12, VII-8 *Et vous riez*, X-9 *La Voce* and *Théâtre de la Révolution*, VI-16 *Libres entretiens*. FR and EN equal on paragraphs, headings, page marks and notes in all nine; about 25 pages read side by side. *Friedrich* Nietzsche and *Zarathustra* in the English. Specks on the paper had been read as full stops in two sonnets (fixed).
- [x] **French of four longer texts read again from the page images (2026-12-26, free, no API):** IX-7 and X-6 Salomé (ten missing pages at the ends of each, restored), VI-15 Marix *Tristan et Iseut* (verse play), V-13 Trarieux *Hypatie* (prose play, with Clemenceau's three articles). Plays: `reread.py --names "A|B|…"` keeps a speaker's name at the head of a page (it was being dropped as a running head); `set_play.py` sets the layout; stage directions are found by their small type; `rhyme_check.py` finds lost lines in couplets; `find_rules.py` finds long printed dashes.
- [x] **Fourth API batch (`q4`), approved by Wilson 2026-12-26 for these four texts only, cap $3; cost $2.13 (67,700 French words, 23 sections, no retry).** IX-7, X-6, VI-15, V-13; it replaced partial May English and, for V-13, a "reconstruction" made without the text. One section repeated a page mark (fixed by hand). FR and EN equal on paragraphs, lines, headings and page marks on all 460 pages; about 30 pages read side by side. *Hypatie*: ancient names in their English form throughout the play (Hypatia, Cyril, Orestes, Theon, Kryses…), to match Clemenceau's articles in front of it; *Tristan*: French forms kept (Iseut, Marc, Brangien). Verse: line for line, unrhymed. Long pieces come back with small differences of convention between sections (heading depth, capitals, names): unify after `assemble`.
- [x] **IV-4 Lavergne, *La médaille*: French read again from the page images (2026-12-26, free, no API).** First page and four closing pages (110, 111, 113, 114) restored: **always look at the leaves just before and after a piece's range.** **Its English = fifth API batch (`q5`), approved by Wilson 2026-12-26, cap $1.50; cost $0.69 (9 sections, no retry);** it replaced the partial May version. FR and EN equal on all 103 pages; about 20 pages read side by side.
- [x] **Openings and closings found while adding 19 cahiers to the bookshop trial (2026-12-26):** X-5 *Le portrait d'Ibsen* lacked its dedication to Brunetière (pp. 11-13), IV-10 *Beethoven* its closing notes (p. 91): added in French and English (translated in session). Page marks added to unmarked opening pages of IV-10, IV-18, VI-13, VI-15, XIV-8.
- [ ] English without page marks, so not yet for the shelf: I-1, VII-7 *Les suppliants parallèles*, X-9 *Dans la maison*, XII-4 *Vies parallèles*. English far short: IV-13 *Java* (2,110 of 19,157 words), VI-16 *Gobineau* (392 of 71,256).
- [ ] **NEXT TWENTY-ONE, list agreed with Wilson 2026-12-26 (French to be corrected, free); each batch still needs its own OK to spend.** 434,000 French words, all with page images, all English missing or partial (May). At the measured $0.027-0.031 per 1,000 French words: about $12-13.50. French of each read against its page images first (free), then sent group by group.
  - **A. Tharaud and Moselly:** V-7 *Moines de l'Athos* (14,500), V-19 *Les hobereaux* (11,800), VI-7 *Les primitifs français, contes de la Vierge* (18,300; 60 leaves between scans 74 and 134 not in the text, look first), VII-10 *Les frères ennemis* (19,300), VIII-11 *Bar-Cochebas* (15,600), VII-19 *Les retours* (12,000), IX-4 *Le rouet d'ivoire* (31,200). **French of all seven corrected against the page images and on the site, 2026-12-26.** **English done 2026-12-26** (`scripts/translate-jobs-q6.json`, 36 sections, $2.73); structure compared on every page, one page per section read against the French, V-19's last section in full. VIII-11: the Péguy half (pp. 27-71) is Wilson's own translation (`~/wroot-press/peguy/edited/polemical-essays-1906-1909.md`, first essay), added with page marks; lead-in words of the letter not printed in the cahier left out, source file untouched.
  - **B. Fourth series and Renan:** IV-11 Berth (14,600), IV-13 *Impressions sur Java* (19,100), IV-19 *Le Rhin allemand* (17,900), IV-22 *Courriers de Macédoine* (25,100), V-3 *Le monument de Renan* (25,800). **French of all five corrected against the page images, 2026-12-26 (free); English done 2026-12-26** (`scripts/translate-jobs-q7.json`, 35 sections, $2.89; replaced five short versions); page marks, notes and headings compared on every page, two pages per text read against the French; *courrier* is "dispatch" throughout.
  - **C. Hamp:** X-2 *Dix contes écrits dans le Nord* (18,500), X-3 *Marée fraîche* (16,800), X-4 *Vin de Champagne* (32,100). **French of all three corrected against the page images, 2026-12-26 (free); the endings of X-2 (p. 106) and X-4 (pp. 131-133), missing from the site, restored. English done 2026-12-26** (`scripts/translate-jobs-q8.json`, 21 sections, $1.69); page marks, paragraphs and headings compared throughout, about one page per section read against the French.
  - **D. Verse, theater, thought:** V-17 Porché *A chaque jour* (9,000), VII-14 Trarieux *Savonarole* (24,600), VII-17 Schlumberger *Heureux qui comme Ulysse* (15,000), VIII-16 Sorel *Les préoccupations métaphysiques des physiciens modernes* (18,900), XII-5 Benda *Dialogue d'Eleuthère* (20,800), V-4 Rolland *Le Théâtre du Peuple* (53,100).
    ✅ French of all six corrected against the page images, 2026-12-26. V-4: the site had Wikisource's text without notes, documents or page marks; now 194 page marks, 97 notes, the documents, bibliography and table. English = batch `q9` (`scripts/translate-jobs-q9.json`), approved by Wilson 2026-12-26, cap $5; **done, cost $3.90** (46 sections, no retry; three sections flagged "left in French" were lists of French titles, let through with `accept` in the jobs file). Page marks, paragraphs, notes and headings equal on every page; about 17 pages read against the French. Notes in VIII-16 and XII-5 moved to the paragraph that calls them, FR and EN. *Savonarola*: historical figures in their English form (Savonarola, Machiavelli, Michelangelo, Jerome), invented ones as printed. Benda's printed "&" kept in French, "and" in English.
    - Side fix the same day: the ff/fl misreading ("suflit", "aflirmer", "oflicier"…) corrected 621 times in 110 French files.
- [ ] **NEXT NINETEEN, proposed to Wilson 2026-12-26; each batch needs its own OK to spend.** About 470,000 French words, all with page images, about $12.70-14.60 at the measured rate. French corrected first (free), group by group. Job files `scripts/translate-jobs-q10.json` to `q13.json` are written, nothing sent.
  - **E. End of the fourth series (`q10`, 77,100 words):** IV-6 *Inventaire des cahiers* (stray lines to remove, see below), IV-9 *Almanach pour l'an 1903*, IV-20 *Affaire Dreyfus. Reprise politique parlementaire*, IV-21 Michel *Edgar Quinet* (stray notice; look at Wilson's Claude Doc of the Quinet before replacing the English). ✅ French of all four read again from the page images 2026-12-26 (now 83,670 words: missing pages restored in IV-6, IV-9 and IV-20). ✅ English of all four = batch `q10`, 2026-12-26, $2.31 measured; checked by structure and sampled pages. Wilson's Claude Doc of the Quinet had no edits. Pushed 2026-12-26; deploy saved for later (Wilson).
  - **F. Stories and theater (`q11`, 183,300):** V-14 Bédier *Gaston Paris*, V-15 Moselly *Jean des Brebis*, VI-11 Suarès *Elektre et Oreste*, IX-16 Mille *Quand Panurge ressuscita*, X-1 Mille *L'enfant et la reine morte*. May be split in two. ✅ French of V-14 read again from the page images 2026-12-26 (pp. 1-9 and 97-107 restored). ✅ V-15 read again 2026-12-26 (dedication, pp. 11-15, song p. 210 and table restored). ✅ VI-11 rebuilt from the page images 2026-12-26 (verse, speakers, stage directions, dedication, roles; *La délation aux Droits de l'Homme* pp. 221-227 and table added). ✅ IX-16 rebuilt 2026-12-26 (pp. 5-18, 181-187 and table added). ✅ X-1 rebuilt 2026-12-26 (Péguy's *Dix ans déjà passés* and the *Polyeucte* announcement, author's books, table). French of the group finished; ✅ English of all five done 2026-12-26 (`q11`, 59 requests, $4.92), checked by structure and sampled pages.
  - **G. Péguy's first series (`q12`, 103,600):** I-2, I-3, I-6 *La même consultation* (look at Wilson's Claude Doc first), I-7 *La lumière* (Tharaud), I-8 *Première annonce*. (I-9, I-10, I-11 have no page images: Gallica only.) ✅ French of the group finished 2026-12-26, six texts with I-8 *La lumière* added (its English on the site is another text's): all read against the page images. Restored: openings of both *La lumière*, I-8 pp. 1-3, I-2 pp. 1-3 (the second provincial's letter) and p. 143, I-3 pp. 1-5 (Anatole France) and p. 144, cover notices and accounts, all vote counts. I-3's printed title is *Pour et contre*, not *ou*. English = batch `q12`, 111,400 words, 37 sections, approved by Wilson 2026-12-26, cap $4.50. ✅ **Done 2026-12-26, $2.85**, no retry; page marks, paragraphs, notes and headings equal in all six; about 27 pages read against the French; wording unified between sections (far left, labor commission, Socialist National Congress in titles, dates).
  - **H. Thought and history (`q13`, 105,700):** II-13 Sorel *Proudhon* (look at Wilson's Claude Doc first), III-14 Sorel *Socialismes nationaux*, VII-2 Richet *La paix et la guerre*, VIII-13 Cordelet *Swift*, XII-6 *Les Milliet. V*. Page images of all five fetched and read. ✅ II-13 French done 2026-12-26, the whole cahier: *Proudhon* (pp. 21-72; last four pages and two posters set in order) and *Librairie des cahiers* (pp. 1-20; pp. 1, 2 and 20, with Léon Blum's letter, restored; added to `q13`). ✅ III-14 French done 2026-12-26 (pp. 1-2 and 70-72 restored). ✅ VII-2 French done 2026-12-26 (17,200 words; pp. IV, 2, 3, 63 and 65 were missing and are restored; both notes seated). ✅ VIII-13 French done 2026-12-26 (25,200 words, 90 marks, 71 notes seated; portrait caption, epitaph, full bibliography, printing note and table restored). ✅ XII-6 French done 2026-12-26 (31,600 words, 116 marks, 36 notes seated; pp. 11–15, the table and the École Normale letter restored). ✅ Group H English = `q13`, six texts, 36 requests, $2.83, done 2026-12-26 (checked by structure and sampled pages). **Groups E–H finished; push and deploy each wait for their own OK.** Three misplaced notes found on the way repaired (III-14 p. 36, IV-21 pp. 16 and 32, IV-22 p. 6).
  - **I. Péguy's own notices, and the U.P. congress (`q14`, eight pieces):** II-1 *Nos annonces*, II-3 *Pour ma maison* and *Administration*, II-7 *Administration* and *Librairie des cahiers*, II-10 *Cahier d'annonces*, III-18 *Personnalités. Monographies*, V-20 *Congrès des U.P.* ✅ French of all eight corrected in full against the page images 2026-12-26 (six local commits). Restored: II-10 pp. 1-13 and 72; III-18 pp. 1-5 and 70-72; V-20 opening notices and pp. 152-154, tables set. II-3: the break between *Pour ma maison* and *Administration* moved to where it is printed (p. 31). ✅ English of all eight (`q14`, 33/33 sections, $2.75) done 2026-12-26; *Université populaire* = "Popular University"; French notes of II-3, II-10, III-18, V-20 moved to right after the paragraph that calls them. Pushed (`ad62e36`), deploy held. ✅ French of the last five raw texts in these cahiers corrected in full against the page images 2026-12-26 (II-7 *Casse-cou* and *Pour et contre Diderot*, II-3 *Le théâtre social*, II-1 *Ajournement* and *Nouvelles communications*). ⬜ Their English is the old version without page numbers: `scripts/translate-jobs-q15.json` is ready (11 sections, estimate $0.86), needs Wilson's OK to send.
- [ ] French still to do in this group: III-16, III-20, VI-17 (no page images).
- [x] Translator of the sonnets (VIII-7, VIII-15) corrected from *Marie Garnier* to **Charles-Marie Garnier**, Wilson's OK 2026-12-26; the web address keeps the old `marie-garnier`.
- [ ] **V-7 *Notes sur la Hollande*: French still has misreadings** (found in passing 2026-12-26): "suflirait", "suflit" twice, "fenétres", "grêve", "guinzai", "fourmis" for "fournis", "révoluseptième cahier de la cinquième série" (a running title inside a word). Correct against the page images.
- [ ] **Rest of the clean-looking texts by batch: NOT approved to spend.** About 25 texts; measured rate $0.026 per 1,000 French words. Each needs its French checked first. The 85 raw scans still need French correction first.
- [ ] **Stray lines from the B1 restoration (commit fbf3abf)**: `scripts/stray_lines.py` finds 33 lines that are not in their own cahier's scan but are in another text: IV-6 *Inventaire des cahiers* (11), VI-1 *Catalogue* (10), a dozen single lines elsewhere. 10 pieces have no scan text to test. Check on the page images and remove; do not delete from the list alone.
