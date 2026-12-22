# Session record, 2026-12-16

Continued from `session_2026-12-15_full_record.md`. The run is upto50d16, stage 3 built, the knees wrong.

## keep_plan's clothing wording rewritten (Q309 = 1)

The user answered Q309 with 1 and asked for the overwrite with positive sentences, with "not" phrases left out.

`keep_plan.md` item 2 now reads: "The clothes carry her bust, waist and hip shape - a blazer's cut, a skirt's flare, a
dress's fall, a trousers line - and the clothes mask hands exactly that shape to Qwen to erase. Each woman wears her own
set, and the plan's wording holds for any of them, one woman at a time. A stage that gives Qwen the body's shape before the
erase keeps that shape."

The skirt stays as one example among several, so a woman in trousers or a dress reads correctly. Backups
`_backups\clothing_wording_2026-12-16\`.

## Q310 = 6: the whole stage 2 walked a second time and compared (2026-12-16)

The user answered Q310 with 6, "run 2a-h compare the new one to the old one. Is the knee fixed? Did anything get
dropped?"

The old record and all fourteen output files were copied to `one_run_2026-12-10\_compare_knee_2026-12-16\old\` with a
`WHY_KEPT.txt`, the record was emptied, and the run was walked again in order: 2a, 2b, 2c, 2d, 2f, 2h, 2g, 2h, then 3a,
3b and 3c. 2h runs before 2g here only because 2g reads the accessory answers and the head box from the record, which
2h's own scan writes; the second 2h puts its line last again, so the record order is 2b, 2c, 2d, 2f, 2g, 2h.

**Nothing was dropped and nothing moved.** `_compare_knee_2026-12-16\diff_records.py` walked every field: 21 items
identical twice over, both accessory answers identical (the far clip seen at (265, 100), the near one not seen), the
whole pose block identical, all 134 joint rows identical, all six stage lines identical, no deleted answers either side.
Thirteen of the fourteen output files are byte-identical, the words and specs text included. The one card that differs
is `step03b_words.jpg`, 54 px taller because it now carries the 2h line; the old card had been drawn before 2h wrote it.

**The knee is not fixed, because a re-run cannot fix anything. And the measurements show the knees are not the wrong
part.** At knee height her legs run x 191-238 and x 265-320, centres 214.5 and 292.5; the recorded knees are 213.6 and
296.0, so 0.9 and 3.5 pixels from their own leg's centre. At ankle height her legs run 178-208 and 309-333, centres 193
and 321; the recorded ankles are 194.3 and 318.8. Both rungs are sound.

**What bends the legs is the hip rung.** The drawer's hip row comes from the crotch reading, which lands at y 826 -
below the knees at y 732 - because her crotch is under the skirt and the reading falls to the bare thigh. At that row
the two legs are separate, so the hips are recorded as the two leg columns, 47 pixels apart, at 222.3 and 269.7. The
neck-to-hip line therefore runs down across her legs to a hip below the knee, and the hip-to-knee line climbs back up to
the knee: each knee becomes a spike where those two meet, and the shin then runs out diagonally over the calf. The card's
look is that spike.

Checks after the run: 2h's own coverage `2a-2h complete`; `data_audit.py` 23 items over 23 fields, all six stage lines
present; `stage_keep_check.py` 5 of 5 PASS.

## Open
