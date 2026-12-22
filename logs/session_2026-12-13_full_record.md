# Session record, 2026-12-13

Continued from `session_2026-12-12_full_record.md`. The run is upto50d16, on stage 3.

## Stage 3 split into 3a, 3b, 3c (the user's order)

The user named the three parts of stage 3 and asked them written in: 3a the skeleton overlay, 3b the words in both
directions, 3c her specs from C12. Overwritten in `steps.md` step 10 and in `keep_plan.md`'s ladder, in that order and
with that wording. The day's earlier work is in `session_2026-12-12_full_record.md`.

## Skeleton fixes found while building 3a

Two faults in `skeleton()` in `nodes.py`, both fixed:

- The bones were shrunk 11% toward the canvas centre before drawing (`f = 0.89`). That pulled every bone inwards and
  lifted the image-right ankle clear off her shoe - the user spotted the gap at the heel. `f` is now 1.0, so the bones
  sit on her joints and both ankles reach the shoes.
- The foot stub ran past the bottom edge. Its end is now clamped two pixels inside the canvas.

Still weak on the card: the near toe reaches the bottom edge, and both thighs run as a doubled line near the middle
because the skirt hides the gap the two leg columns are read from.

## Stage 3a reads the stage 2 record, and nothing else (the user's order, 2026-12-13)

The user: stage 3a must use the data from 2g to make the skeleton, and must shrink nothing. Later, plainly: "I do not want
two slightly different bodies."

Found in the code: `notice_for` already ran the chained scan and returned only pose and items, so the joints died with it,
and `map_pose` then measured the picture a second time for the bones - with DWPose, while the words came from finder A. That
is the two bodies the user objected to. The back-view grey outline was also shrunk 0.89 separately from the bones.

Changed, overwritten in place:

- `scan_for()` is the one scan, and returns a record: kind and queued finders, the face points, every joint with its score,
  the pose reading, the clip boxes, the items. `notice_for()` is now a three-line wrapper over it, so the checks' own fresh
  scans on made pictures behave as before.
- `map_pose` calls `scan_for` once and builds skeleton and words from that one record.
- The grey back outline draws at full size, so it matches the bones at f = 1.0.
- `step02h.py` writes the record to `scan_record.json` beside its card.
- `step03.py` reads that record: `pm.skeleton` from the saved joints and face, `pm.words` from the saved pose and items, and
  falls back to a single `map_pose` only when no record exists. The card header states which source it used.

Tested: 3a runs from the record and draws the near arm along its true bend to the chin hand, which the old DWPose bones
never reached. **Fault introduced and visible:** the legs now cross in an X twice around the shins, with the leg lines
running past the feet - the cross-foot rule and the shoe stubs both fire on an ankle pair that already sits on the shoes.
That needs the leg lines read from the saved hip and ankle points directly.

Backups `_backups\scan_record_2026-12-14\`.

## Open


