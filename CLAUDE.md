# charlespeguy.org — session entry point

**The plan is `COMPLETION-PLAN.md` (v3 amendment, 2026-12-24, on top of v2). Read it first, then
`TRANSLATION-CONVENTIONS.md` (frozen) before any English work.** Nothing
else in this repo or in memory is a plan; anything that disagrees with
those two files is outdated.

## Where things are
- This repo is the only live codebase. `~/charlespeguy.com` no longer
  exists on disk — it is archived, read-only, at iCloud
  `Wroot Press Backups/charlespeguy.com` and
  `~/wroot-labs/backups/2026-04-23/charlespeguy.com.bundle`. Never treat
  a `.com` PROGRESS.md or path as current.
- Wilson's own translations live in the Wroot Press monorepo,
  `~/wroot-press/peguy/edited/` — e.g. `eve.md` is the source for the
  *Ève* ingest (Phase C2). Search there before declaring a text missing.
- Sources of truth for state: `scripts/audit-pieces.py` (EN coverage;
  its `fr_prose`/`en_prose` columns count prose LINES, not words — count
  words from the piece bodies) and `scripts/audit-corpus-noise.py`
  (FR quality → `audit-screens/corpus-noise.tsv`).
- `raw/` (679 MB scans/OCR work files) is regenerable and not a source of truth.

## Rules that outrank momentum
- Filter-blocked pieces are bracketed to a closing manual pass
  (`audit-screens/filter-blocked-pieces.md`) — don't retry them per round.
- Hard stops per `~/.claude/CLAUDE.md`: the EN run gates (G3), push to
  main (G5), prod deploy. The open gate list is in COMPLETION-PLAN.md §2.
- Vision agents: the old ≤5 cap was the 8 GB Air's RAM; on the Pro size batches by token burn.
  Still `/clear` between cahiers for OCR work (context, not RAM).
