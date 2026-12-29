# The finished site: plan

Started 2026-12-26 from Wilson's note that day. **A proposal: nothing here is approved to build or deploy except where it says DECIDED.** The texts themselves are in `COMPLETION-PLAN.md`.

## What Wilson asked for
- **DECIDED (2026-12-26):** the bookshelf is the entryway.
- Indexes, search and other tools, because the cahiers will be together as text.
- Péguy shown as an editor as much as a writer.
- His own writings easy to find, including those from before the Cahiers and *Véronique*.

## What exists today (checked 2026-12-26)
- 229 cahiers, 283 texts, about 6.5 million French words. 95 texts, about 1.87 million words (29 %), carry Péguy's name as author; the other 188 are his editing.
- Ways in: by cahier, by author, and five works gathered across cahiers. No search on the live site. **No index of people, places or subjects.**
- The editor hardly shows: only 1 of 283 texts is marked as an editorial notice, though his notes, prefaces and announcements run all through other people's cahiers.
- 228 of 229 cahiers have their *bon à tirer* date, so a day-by-day timeline is possible.
- Nearly every text has page numbers tied to its page images, so search results and citations can point to a page.
- Péguy printed his own finding aids: *Catalogue analytique sommaire* (VI-1), *Petit index alphabétique* (VII-1 and VIII-1), *Inventaire des cahiers* (IV-6).
- Wilson's English of writings that are not cahiers, in `~/wroot-press/peguy/edited/` (never overwrite): `early-peguy-1897-1905.md` (23 pieces, 19 of them from outside the Cahiers, 1897-1900; the last four are cahiers), `veronique.md` (94,000 words), and *Clio* in `dialogues-with-history-1909-1914.md`.

## Shape
1. **The shop (front door).** The shelf, all 229 in order. A plain list, search and the two paths below are always one tap away, for phones, screen readers and people in a hurry.
2. **The editor.** The run as one work: a timeline by *bon à tirer*; each contributor and what Péguy printed of them; his notices, prefaces and appeals to subscribers gathered in order; what the cahiers cost, how many were printed, who set them.
3. **The writer.** Everything he wrote, by date, in three groups: before the Cahiers, in the Cahiers, left in manuscript. Items outside the Cahiers are always labeled so. On the shelf: a small separate shelf for the early pieces, and the desk drawer for the manuscripts (*Véronique*, *Clio*).
4. **Search.** French and English, filtered by language, author, series and year; each result opens at the page. Accents optional. Runs in the browser with no server (Pagefind is the first thing to try).
5. **Indexes.** People, places, periodicals, subjects. Start from Péguy's own printed indexes, linked line by line to the texts, then extend to the series he never indexed.
6. **For scholars.** A "cite this page" line; the page image beside the text; downloads per cahier; word use by year (*mystique*, *peuple*, *race*); a note on every text saying how it was checked.
7. **Reading paths.** Short guided routes: the Dreyfus Affair; oppressed peoples (Armenia, Poland, Finland, the Jews of Eastern Europe); the schools; Joan of Arc; where to begin with Péguy.

## Order
1. Search, on the present site. It carries over to any design. **Built 2026-12-26 (Wilson's Yes: on his computer only, NOT pushed or deployed).** Pages `/search` and `/fr/recherche`; index made after every build by `scripts/search-index.mjs` (Pagefind, 54 MB in `dist/pagefind`, loaded in small pieces); French elisions are opened before indexing, without which half the hits for *Arménie* were lost. Not yet possible: page numbers in results for texts whose English has no page marks.
2. Mark every passage by Péguy inside other people's cahiers. This feeds both 2 and 3.
3. The writer's page and the timeline.
4. The early pieces, *Clio* and *Véronique*, once the questions below are settled.
5. Péguy's own indexes linked, then the wider index of people.
6. The shelf as front door, when all 229 are ready for it; social-preview image with it. **Built 2026-12-29 (on this computer; not deployed).** `/` and `/fr/` are the Boutique; each cahier is at `/boutique/xi-12` (`#p45` for a page, `/fr/boutique/…` in French); the old front page is `/introduction` and `/fr/presentation`; the plain text pages keep their addresses and link to the shop and back.
   - The shop is its own repository, `~/charlespeguy-boutique` (GPL-3.0). **`npm run shop` brings it in** (to `public/boutique/app` and `src/generated`, neither in git): run it before `npm run build` or a deploy, and again after any change to a text (after rebuilding the Boutique, see its `NOTES.md`).
   - `node scripts/og-image.cjs <node_modules with playwright-core>` redraws `public/og.png`.
   - **Downloads (Wilson, 2026-12-29):** `/downloads` and `/fr/telechargements`: PDFs, one a cahier, zipped by series and whole, French and English. Made in the Boutique's repository (`build/pdf-lines.cjs`, `pdf.py`, `check-pdf.py`, `zips.py`; 803 MB in its `pdf/out`), served as files of a GitHub release of this repository, whose tag is in `src/data/downloads.json`. After texts change: make them again under a new tag. **The release must exist before a deploy.**
   - Before launch: the Boutique's repository made public (Wilson's OK), and the link to it put in its About note.

## Open questions
- **Full text or extract?** The early pieces and *Véronique* are Wroot Press books, and the early-pieces book says "all rights reserved". House rule: one translation, one home.
- **Rights in the French of *Véronique* and *Clio*.** Both came out after Péguy's death (*Véronique* as edited by Marcel Péguy: 1972). The cahiers' public-domain status does not cover them. Check before putting that French online.
- Early works not in hand in English: *Jeanne d'Arc* (1897), *Marcel* (1898). Translate?
