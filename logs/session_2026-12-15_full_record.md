# Session record, 2026-12-15

Continued from `session_2026-12-14_full_record.md`. The run is upto50d16, at stage 2g.

## Grounding DINO wired into 2g; every substep now carries the ones before it (the user's order)

The user: wire DINO into 2g, and have every stage from 2b onward carry its own text and add to it, with nothing lost on the
way through 2g - "will actually be building a complete set of images. They all need to succeed."

In `nodes.py`:

- `accessory_find(rgb, alpha, face, girl)` reads the girl's accessory clauses from EACH WOMAN'S SPECS and her hair colour,
  builds a place patch from her own eyes and head (temples, top, throat, ponytail base), searches each item by its colour
  and name with Grounding DINO (`IDEA-Research/grounding-dino-tiny`, Apache-2.0, thresholds 0.15 / 0.12) inside the patch,
  and falls back to a colour test in the same patch with her skin and hair patches excluded. One answer per item: seen with
  a place, or not seen; unread when her landmarks are missing. A named pair with no side given is split one item per temple.
- The answer lives on the scan record, so 2g draws it and 3c reads it; 2g no longer measures anything.
- `record_add(path, stage, lines)` appends a substep's findings to the record, and `scan_for` opens the record with an
  empty history plus the accessory answers. 2h merges rather than overwrites, one entry per stage, in stage order.

In the cards: 2b, 2c, 2d, 2f and 2g each append their own findings; 2h lists them all beside the scan; 3b and 3c print the
whole history, in order, under the words and the specs. Nothing earlier is dropped anywhere.

Seen on this FROM: 2g answers the near clip not seen (her picture-left temple bare) and the far clip seen at (265, 100), and
3c says exactly that: the pair named from C12, the near one unseen, the far one placed.

Books overwritten in place: `steps.md` 2f, 2g and a new record rule; `keep_plan.md` the same. Backups
`_backups\accessory_in_run_2026-12-15\`.

## Why the words carry facts and the skeleton carries places (the user's question, 2026-12-15)

The user: "Why is this? If im trying to get the TO image pose as close to FROM image pose, would coordinates help? Yes or
no, they would or would not help." The note below is also kept as a comment block at the top of `step02a.py`, because the
user asked for it in the code and said plainly that she would forget it.

**Answer: no, coordinates in the prompt would not help the picture.**

- The prompt reader is Qwen's text encoder. It turns words into a meaning vector. It has no idea where pixel 265 is on a
  481-wide sheet, and has never been trained to read numbers tied to a canvas. Feed it "(265, 100)" and it treats the
  digits as tokens, not as a place.
- The place still reaches the painter, by a different door: the skeleton. That is a picture, and its bones sit on her
  measured joints. The coordinates are already used, in the form the painter can read.
- Numbers in words add a third, weaker voice, and can conflict: 265 in the prompt is meaningless to the encoder while the
  skeleton's 265 is exact. A coordinate list mainly lengthens the prompt.
- Numbers do earn their place in the rulebook's spec table, as measurements for checking, not for the words. The skin colour
  triple removed from the words on 2026-12-14 is the same lesson.
- The exception worth naming: when the skeleton is wrong at one place, saying it in coordinates will not repair it, but
  saying it in words will. So fixes go into the skeleton code, never into the prompt.

Backups `_backups\words_vs_places_2026-12-15\`.

## 2h rebuilt on the record (the user's order, 2026-12-15)

The user: 2h must read the 2g card first, then scan the FROM, and leave out what is already covered. It must build on the
record, never recreate, and never overwrite. A disagreeing fresh answer is deleted and the carried one stands, so 2h adds
nothing to an earlier answer either.

`step02h.py` rewritten: it loads the record, copies every 2b-2g answer in untouched, then scans only the twelve parts no
earlier stage covers (far ear, far breast, mouth, hair over face, chin, crop, mound, posture, the three colour items). A
fresh answer that differs from a carried one is dropped into a `deleted` list and the carried answer is kept. The record is
merged with its history, never rebuilt, and 2h appends its own line.

On this FROM: 21 answers carried, 13 new items scanned, 0 fresh answers deleted - every fresh answer agreed. The card lists
the carried answers by stage, the new items, and the deleted list with the green "none" when there were none.

Books overwritten in place: `steps.md` item 10 and `keep_plan.md` item 7. Backups `_backups\h2_2026-12-15\`.

## Cards render every field, never fixed columns (the user's rule, 2026-12-15)

The user caught 2h showing less than 2g: the accessory clause and the evidence were missing. Cause: when 2h was rebuilt, its
row was copied from the old code as three parts - item, state, note - and the accessory answers carry two further parts
(how the search ended, and the C12 sentence). A dropped field raises no error, so the card looked complete and the check
"does it run, do the counts add up" passed while the page was thin.

The user's rule: stop designing cards around fixed columns; each line shows whatever the record holds for that item, so a
detail added by a stage appears by itself. Written into `steps.md` item 9 and `keep_plan.md`.

`step02h.py` now builds each row from the item's own fields and prints every one of them, whatever it is: `why`, `clause`,
`colour`, `kind`, `where`, `place`, `how`. 2h was re-run from the code, not patched by hand: 21 carried, 0 deleted, and both
clips now show name, state, clause, colour, kind, where, place and how.

Backups `_backups\h2_2026-12-15\`.

## A later stage never replaces an earlier one, and that is now proved (the user's rule, 2026-12-15)

The user asked whether the sentinel test belongs at every rung: 2c must leave 2b alone and include it exactly, 2d must leave
2c alone, and so on. Yes.

2h had already been fixed to write back exactly what it loaded and to borrow its own scan only when the record held none. The
standing rule now covers every rung, written into `steps.md` item 9 and `keep_plan.md`: a later stage leaves the stage before
it untouched and adds only its own line.

`stage_keep_check.py` enforces and proves it. For each pair it marks the previous stage's line with `SENTINEL-`, runs the next
stage, then fails if the mark or any earlier stage line is gone. It strips the marks afterwards and writes
`stage_keep_check.txt`.

Run 2026-12-15T19:12:49: 2b before 2c PASS, 2c before 2d PASS, 2d before 2f PASS, 2f before 2g PASS, 2g before 2h PASS.
Overall PASS. The run also re-ran the five stages in order, so the record is current.

Backups `_backups\keepcheck_2026-12-15\`.

## One line per stage, and a data audit (2026-12-15)

The data audit caught a fault the two designed tests missed: every re-run of a stage appended a second history line for that
stage, so 2g sat on the record four times and 2c, 2d and 2f three times each. The card still looked right because it prints
the latest, but 3b and 3c print the whole history and would have shown the duplicates.

Fixed in `record_add`: a stage's line is replaced rather than appended, so re-running a stage can never double it. Written
into `steps.md` item 9 and `keep_plan.md`: one line per stage.

After the fix: 2h re-run gave coverage 2a-2h complete with 0 deleted; `stage_keep_check.py` passed 2b before 2c, 2c before 2d,
2d before 2f, 2f before 2g and 2g before 2h; the audit reads 23 items, 23 fields, six stage lines, one per stage.

`data_audit.py` is kept beside the other checks as the third way: it counts items, fields, stage lines, clip clauses and
evidence, and the 2a finders, so a thin record shows as numbers.

## One copy of the accessory answers: Q307 answered "1" (2026-12-15)

The user answered Q307 with option 1: 3c reads the record's accessory answers, 2g stops writing `clip_places.json`, and the
file goes.

Why it existed: 2g was built before the record carried accessories, so it wrote its own little file for 3c to read. When the
record gained an accessories entry, nobody repointed 3c, and two copies of one fact sat side by side.

Done: `step03c.py` now takes its answers from `rec["accessories"]`; `step02g.py` writes no file; `clip_places.json` is
removed. 3c's item keys were `label` on the slip and are `name` on the record, so the two places that used `label` now read
`name` with a fallback.

Proved: 3c runs from the record and prints the pair correctly - near clip not seen with her picture-left temple bare, far
clip seen at (265, 100) - and `Test-Path clip_places.json` is False after a full stage run. 2h still reads the record and
reports 21 carried, 0 deleted, coverage 2a-2h complete.

Books: `steps.md` 3c and `keep_plan.md` say the answers come from the record, one copy. Backups
`_backups\one_record_2026-12-16\`.

## Open
