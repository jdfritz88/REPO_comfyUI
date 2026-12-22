# Session record - 2026-12-19 - the hips, the crotch and the letters

Everything below is the state at the end of this day, not a list of addenda. The earlier day's record is
`session_2026-12-17_full_record.md`; this file supersedes it for the parts it covers.

## 1. What was decided

- **Q313 = 3**, with a standing rule on it: **no body part is ever found from clothing.** The hip became two body
  parts, a height and a width, and the crotch stopped being read.
- **Q315 = 4**: a hidden hip width is **extrapolated** from both body sources at once - her two hip joints widened by
  2.08 and her face width at 1.75 - the width being the middle of the two, no source able to veto another.
- **Q317 = first**: where a mound row is ever read, the drawer prefers it over the joint row and prints both.
- **Q316**: the joint scan does not leave 2c; 2c carries the hips and thighs as items and tags them.
- **Q320 = 4**: every mention and every mapping of the crotch leaves 2c and 2e and goes to 2f, which extrapolates it
  from 2b, 2c and 2e data and the anatomy facts, or tags it **hidden** or **unseen**.

## 2. The step list as it now stands

The stage numbering is fixed (user, 2026-12-19): stage 1 is the FROM and anything before 2a, lettered 1a onward; every
2x item is stage 2; every 3x item is stage 3; everything after is stage 4, lettered 4a onward. On the same day the user
moved the mound and the crotch out of stage 2 into stage 4 as 4b, so stage 2 ends at 2i, the record rule is 2h, the
accessories are 2f and their places 2g, and the card and the verdict are 4c. The mound step file became `step04b.py`;
`step02g.py` became the accessories and `step02h.py` the places, `step02i.py` the assembled scan.

- 1a the FROM.
- stage 2, the reading: 2a kind and finders; 2b the face and the turn; 2c the body below the shoulders - waist, legs,
  foot and no hip; 2d both arms; 2e the hips and thighs - four items, the hip as two entries with states, their places and their checks; 2f the
  crotch; 2g the accessory items named from C12; 2h their places; 2i the record rule; 2j the posture, the relic
  lines and the assembled scan.
- stage 3: 3a the skeleton, 3b the words, 3c her specs.
- stage 4: 4a the first pass, the feet pass, the output's own scan and the checks; 4b the mound's state; 4c the card and the verdict.

## 3. The code

`custom_nodes/freedom_pose_map/nodes.py`: `pose_reading` takes her skin colour and writes `hip_w`, `hip_w_state` and
`hip_w_from` - seen from her own two edges where the row is her skin, hidden with the 2.08 / 1.75 middle where it is
not, refused with "not read" otherwise, three-quarter turns divided by 0.819, side views refused. `crotch_point()` is
gone; the scan writes `crotch = None`. `crotch_place()` is new and returns (place, state, why) for 2f. `notice` carries
hip height, hip width, near and far hip, near and far thigh, and the mound state no longer borrows a crotch. Both
drawers take the recorded row and width and a mound row when one exists; the clothes-mask shrink is gone.

Run scripts: `step02f.py` is new (mound state and crotch, with its own card and its inside-the-outline check);
`step02f/02g/02h` of yesterday became `step02g/02h/02i.py`; the stage names, the keep check's pairs and 2i's history
strip moved with them, and 2i carries 2f's four pose keys through its re-scan.

## 4. This day's run on the FROM

- hip height seen, row 496; hip width hidden, extrapolated 99 pixels from the joints and 101 from her face, middle
  99.8 (the two hip places 99.8 apart around 240.5).
- mound not seen (she is behind, and no finder exists).
- crotch hidden at 512.0, sixteen pixels under the hip row, inside her outline, both scales named in the working.
- `stage_keep_check.py` 6/6 PASS, overall PASS. `data_audit.py` 30 items, 26 fields. Coverage 2a-2i complete, 28
  carried, 0 deleted. 3, 3b, 3c ran.

## 5. The books

Playbook `upto50d`, rulebook `B12` and `steps.md` all overwritten in place: the letter order, the two hip entries,
the extrapolation rule, the crotch at 2f, and the clothing rule. Backups `_backups/hip_extrapolation_2026-12-19/`.

## 6. Still open

The mound has no finder, so its state can never say "seen" and the drawer preference has nothing to prefer (Q319).
The two promised checks - the card's places equal to the drawer's, and the hip pair wider than the knee pair printed
as a failure - are not in code. `words()` states no hip and no crotch. The crotch's "seen" state can only come from a
bare row, never from a gap actually read.

## 7. One full yuri run, and its checks (2026-12-19)

A whole run of every step with a program file, once, in stage order: 1, 2a, 2b, 2c, 2d, 2f, 2g, 2h, 3, 3b, 3c, 4b. Every
step wrote its card and no step errored. ComfyUI was up but nothing painted: 4a has no file.

The record after it: kind illustration, facing back, hip row 496, hip width 99.77 and hidden, crotch 512.0 and hidden,
mound not seen (she is seen from behind). 30 items, 26 fields. Keep check 5/5 PASS, overall PASS. The four clip answers
both carry a clause and evidence.
## 8. One upto50d pass for yuri (2026-12-19)

Q321 = "Run upto50d for yuri, one run." Started `keep_test.run("yuri__menu_art_y", only=["k01"])` - one job, words
only, no repair, on the reading and control image already checked. The harness writes the picture to the models
folder and the job runs through ComfyUI on 8188. Result and picture follow when the job returns.
## 9. The pass came back (2026-12-19)

`yuri__menu_art_y.k01.to.png` (1152 x 2587) exists; a sheet and a labelled copy exist beside it. Words only, no
repair. The checks wrote 11 lines: faults on 3 (2,214 px of body hair where none belongs, seen from behind), 6
(pubic hair spread 27.9 against a limit of 12.0, and 2.279 hip widths squared against at most 0.240) and 7 (5,358 px
of clothes left against 2,294) - all three of which a normal run would refuse. Seam, eyebrows, groin colour, white
flecks, extra hands, blank patch and grain pass their limits. The exit code 1 was the HF sign-in warning on stderr,
not a job failure: the picture and its card exist.
## 10. The crotch moves into 2e (2026-12-19)

Q324 = 1. `step02e.py` now works the crotch out right after the hip places, writes its item with state and working,
checks it inside her outline, marks it on its card and records it. `step04b.py` was cut back to the mound alone and
its card renamed `step04b_mound.jpg`. steps.md, the playbook, the rulebook and this log overwritten in place.
## 11. Q274: the makers' instruction text is the writing standard (2026-12-19)

Q274 = 1. Rulebook B15 written: the instruction text shipped with the Qwen-Image 2.1 rewriter is the writing standard for that model; our word rules are checked against it and bent where they differ; the text is kept with the research.
Q273 was deleted by override in the same stretch, and with it the tail of `open_questions.md` - restored from an earlier dump plus this conversation, with Q322, Q325 and Q326 still deleted as ordered.

## 12. Q278: the words point at her picture instead of describing her (2026-12-19)

Q278 = 1. The per-woman words in `set_v05_words.py` were cut back: build, breasts, the one thing she keeps and pointers to picture 1; Natsuki's measured head stays until Q263. Backup `_backups/words_broad_2026-12-19/` holds the words script and v05. The script ran into box 287; the playbook's section 3 copy still holds the old detailed words.