# Session record - 2026-12-17 - the hip and crotch process in 2c

This log holds what was decided and found today, in order. It is written as things happen; it is not a book.

## 1. Q312 dropped by override (earlier today)

The user overrode rule 5's lock on Q312 and dropped it. The reason: the crotch number was a repair, and a
working process in step 2c is wanted instead. Q311 had been answered moments earlier with the repair (2h writes
a helped crotch number and the drawer keeps using the crotch); the dropped Q312 leaves 2c as the place the work
belongs.

## 2. Q313 asked and answered

Q313 asked whether the hip and crotch process in 2c starts now, in four forms. Across several replies the plan
was laid out in full: the hem row, the two thigh columns under it, her hip joints, three places with their
evidence, three checks that can fail, a "not read" branch, and step 3a pointed at the recorded places.

Measured while putting the plan together (FROM pixels, from the clothes mask at scale x1.43 and y1.42):

- row 496, the hip joint row: cloth runs 83 to 374 as one unbroken strip, 291 px, and it includes her hair
- row 560: cloth 151 to 340, 189 px
- row 620: cloth 174 to 315, 141 px
- row 670: the strip splits into two runs, 181-245 and 248-313
- row 680: the middle of the strip is open
- row 690: thighs 184-243 and 255-313, 61 px and 62 px wide, outer edges 131 px apart

So the height lives behind the cloth and the width lives on bare skin, and any version that skips the hem and
the thighs keeps the right height with a wrong width - 47 px from the joints alone, or 291 px from the cloth.

The user answered on 2026-12-17: **"3, I dont want the clothing ever to be used to find any body part,
overwrite (not addendum, addon, swap) in upto50d."**

That is option 3, and a new standing rule on it:

- 2c reads the two hip places only. The crotch is not read; it is the middle point between the two hips.
- No body part is ever found from clothing, so the hem row is out, even as an edge.
- Where a book or step list describes the step, it is overwritten in place, never added to.

## 3. What that leaves open, and why it was asked

The rule takes the hem out and with it the best way to pick the row the thighs are read on. The two hip places
still need a place across, and a place across needs a row and two thigh edges. Q314 asks where the row comes
from now, with five options: skin colour worked up from the knees, skin colour worked down from the hip, the row
where her own outline splits, a fixed fraction toward the knee, or something else. Reading the skin is the only
option that never touches the garment's shape; the outline split obeys the letter of the rule while still
running along the skirt's edge; the fixed fraction needs nothing from her at all.

## 4. Where things stand

- Q313 answered, Q314 open. Nothing built yet.
- The books are not yet overwritten - the playbook's upto50d paragraph, the rulebook's B12 step-2c sentence and
  `steps.md` step 4 all still describe 2c as it is. They are changed with the build, in the same step, so the
  two books can never disagree while the work is half done.
- Her knees and ankles are still proved sound (within 1 to 3.5 px of each leg's centre). The bend is the hip
  rung at 826, from `crotch_point()`'s 78% rule, which the drawer prefers over 2c's correct `hip_y` 496.

## 5. Q314 corrected - it broke the rule (2026-12-18, just after midnight)

The user's words: "Q314 breaks my new rule". Checked, and two of the four options do break it:

- the row where her own outline splits is the skirt's own edge, so the garment still chooses the row;
- a set fraction of the way to the knee lands under the skirt at a third and only escapes it at about
  three-quarters, so the number is tuned to where the clothes sit.

The other two, skin colour and the joints, are hers. What they still leaned on was the direction of the walk,
chosen because the clothes sit above. Q314 was rewritten in place (no second question, same number) so the
options keep to her skin and her joints only, and it now asks which way the skin is read: down from the hip,
up from the knee, or the leg's whole skin at once with no direction at all. The "not read" case got its own
numbered option, and the count went from four to five.

Nothing built. The rule stands: no body part is ever found from clothing.

## 6. Research: hips and thighs with neither skin nor clothing (2026-12-18)

The user asked for research on finding the hip and thigh joints without skin or clothes, using the data of
2b, 2d, 2e, 2f and 2g, with no assumption and no memory, plan only, no code overwritten.

**What the sources say.**

- The distance between the two hip joint centres is real, measurable anatomy, and the breadth across the
  greater trochanters is about 2.08 times it. From the 48-adult table in Kramer and Sylvester, "Hip width and
  metabolic energy expenditure of abductor muscles", PLOS ONE 2023, PMC10112780: the ratio of joint distance to
  trochanteric breadth runs 0.401 to 0.561, mean 0.481, so breadth = joint distance / 0.481. (The table pulled is
  the male list; women run wider.)
- The hip joint centre sits below and outside the pelvis and is predicted from leg length: 7.8% of leg length
  below the ASIS line and 8.6% lateral of it (Hara et al., Sci Rep 2016, PMC5121588, table 2; leg length as sole
  predictor, errors 3.8 - 5.2 mm).
- The top of the greater trochanter shares a level with the hip joint centre and with the pubic symphysis (surface
  anatomy of the hip; also the canon: "the half-way mark is a line between the greater trochanters, just above the
  pubic arch", Sheppard 1975 via Wikipedia "Body proportions").
- Female shoulder-to-hip width ratio is 1.03 (SD 0.066), lateral widths, Hughes and Gallup 2003 via the same page.
- Canon: hip breadth one and a half to two head widths; crotch four heads from the floor in the eight-head figure.
- Caution from Penn State's OPEN Design Lab: shoulder *height* correlates with stature (R2 0.93) but shoulder
  *breadth* does not (R2 0.15), so a breadth ratio is a weak tool by itself.
- Sewing landmarks put the widest hip 8 to 9 inches below the waist.

**What that is worth on this picture** (measured, model pixels): hip joints 47.4 apart, so the ratio gives 98.6
across, band 84.5 to 118.2; the head canon gives 79 to 106 (face 52.9 wide); her drawn thighs at row 690 are 131
apart. The two routes agree and both come out about a quarter narrow, most likely because the pose finder's own
joint pair is narrow. The shoulder route cannot run here: the finder put her shoulders 2.5 px apart at row 218,
while her shoulder *height* (0.804 of her height against the canon 0.818) is right.

**Height rules, tested against her real 496:** half her height gives 534.5 (38 low); the waist plus 8.5 inches
gives 503 to 511 (1 to 4% low); chin plus three heads gives 693 (she is 6.1 heads tall, not 8). Her own joint row
is the best height and stays.

**The plan put to the user:** hips = the joint row, widened by the trochanteric ratio (or the head-width canon,
or both with a disagreement band, or the mound read first in 2e); thigh = the line from that hip to that knee, so
no skin is read at all; the ratio band, a hip above its own knee, widening checked against the knee separation,
and the turn correction from 2b are the checks.

## 7. The user's restructure: 2c stays, the hip work becomes 2f (2026-12-18)

The user ruled accessories out of this process - the hair clip check is gone from it - and restructured it:
"2d hands, shoulder, wrist, elbow; might rely on 2c, but not the 2c hip and thigh data, is that completely
correct? If that is correct, then we leave the 2c reader, scanner, process that that 2d needs as 2c. This hip and
thigh process becomes its own substep 2f, all the other substeps are pushed back one letter, the code is updated;
now the new substep 2f can also use shoulder data to help estimate or extrapolate the hip and thighs. The 2f
first needs to at least try and 'see' thigh and hip data in the same way 2b-e scan, and use that data first; if
its determined that thigh and hip are 'unseen' or 'hidden' then it must rely on an updated version of this the
pasted text. I understand that code would need to be re-written."

Checked, and correct in substance: 2d's hand finder takes the shoulder, elbow and wrist of each arm from the body
read, and never a hip or a thigh, so the hip work can leave 2c without touching 2d. The new order is 2a, 2b, 2c
(the reader unchanged), 2d, 2e (the mound), 2f (hips and thighs), 2g (accessories), 2h (accessory places), 2i (the
assembled scan). Nothing is built.

One correction carried back to the user: under "seen first" the seen hip data on this FROM *is* the narrow joint
pair at 47.4, so a straight seen-first rule keeps the pinch. Either the seen joint gives the height while the
ratio gives the width, or the seen joint is used as the place outright. That is a decision, and it is parked
(Q315) until Q314 is answered.



## 8. Correction: the mound goes behind the hip step (2026-12-18)

The user: "Sorry, I missed up. The mound substep needs to stay behind the hip, thigh substep. Can we break the
joint scanning across 2c and the hip thigh substep? Would that cause problems? Reorganize and re-replay."

So the hip and thigh step is 2e, right after the arms, and the mound is 2f behind it: the mound confirms a place
the step already made, it does not feed one. Then 2g accessories, 2h accessory places, 2i the assembled scan.

The split of the joint scan was checked against the real dependencies, not from memory: 2d's hand finder takes
only the shoulder, elbow and wrist from the body read, so it needs no hip; the new step needs the knees, which
belong to 2c and come before it, so it can read them from the record. What would go wrong is two hip answers for
one body - two finder runs, the second with no authority over the first - and the crop seed, which comes from
2b's head box and must be passed on rather than worked out again. What would go right is the reason to do it: every
other joint here is settled on a close crop (2d cuts each joint out four times bigger), and a close pelvis crop
would probably separate her hips better than the full figure did, which is the 47.4 pinch. Parked as Q316.
## 9. No split: 2c attempts the hips and tags them (2026-12-18)

The user on the crop objection: "why is this a problem for the hip,thigh substep? All of the 2b work comes before
hip/thigh". Correct - 2b sets the head box and is finished before the hip step starts, so the step reads the box
off the record. The worry only held for a step that built its own crop from something else.

The user then settled the structure: "let 2c do its full scan, but if it cannot see the hips and thighs, then it
needs to tag them as unseen or hidden, just like all the previous body parts, in the card/record, and ALL same
places that the other body part data are recorded. The hip/thigh substep will check for 2c thigh,hip data, if they
are flagged as unseen or hidden then the thigh substep must estimate/extrapolate based on head, shoulder, ankle
feet or whatever."

So the scan is not split (Q316 answered: it stays). 2c records near hip, far hip, near thigh and far thigh as
items, exactly as it already records near shoulder, far elbow, near hand and the rest - a state and a why, in the
same items record and on the same card. The hip step reads them and estimates only where a state is "not seen" or
"not read".

One case is left: on this FROM the hips ARE seen, at 47.4 apart against her drawn 131, so the estimate would
never run here and the pinch would stay. That is now the live question, Q315, with Q314 parked behind it.

Named carriers, checked: the shoulders are the named source but on this picture the two shoulder points came out
2.5 pixels apart, so they cannot carry a width here. The ankles and feet are apart by 124.6 pixels - but that is
her stance, not her hips, so they need a rule of their own before they can carry anything.
## 10. Hip height and hip width become two separate parts (2026-12-18)

The user, after looking at the pelvis picture: "The hip height is accurate enough. But hip everything else is
covered by her skirt. So lets update 2c so that firmly keeps hip height and hip width as two separate body parts.
So each (width and height) get its own data: a number, or 'hidden', 'unseen' exactly the same treatment as the
other body parts."

So the hip stops being one item that can be half right. It is two:

- "hip height" - here seen, value 496, from the joint rows 493 and 500. It is right and stays.
- "hip width" - here hidden, "under the skirt", no value at all.

Both carry a state and a why like every other item, on 2c's card and in the items record, and both are worded in
the same shape as near shoulder / far hand. The joint pair itself, 47.4 apart, stays joint data (points 8 and 11);
it is no longer called the width, and it is what the estimate multiplies.

Why this is the right fix: on this picture the width was neither absent nor good - the pair was seen and too
narrow - so a rule about "seen but failing" was needed. Split in two, the question disappears: the height is
seen and used, the width is hidden and estimated, and 2e never draws a 47-pixel pelvis as if it were measured.

New vocabulary to add: a state "hidden" with a why ("under the skirt"), beside the existing "seen", "not seen" and
"not read". "unseen" in the user's words reads as the existing "not seen".
## 11. The mound is behind the hip step, so it cannot set the height it uses (2026-12-18)

The user: "why is the mound being considered if its AFTER the hip, thigh substep?" Fair, and my sentence "the
mound sets the height" overstated what a step that runs last can do.

What is true: 2e writes its height from the hip joints before 2f has looked for a mound. A later stage leaves an
earlier one standing and only adds its own line (steps.md rule 9), and a stage replaces its own line only when it
is re-run. So a mound seen at 2f can, as things stand, only *check* the height 2e wrote - the pubic bone sits at
the hip joint level, so a mound whose top row differs from the hip row is a real failure signal. It cannot be a
source of the height without one of three shapes being chosen: move the mound back in front of 2e; keep it behind
and let a disagreement be a card failure that is never applied; or keep it behind and re-run 2e when it disagrees,
so the height is replaced by 2e rather than by 2f. Parked as Q317.
## 12. Correction: a later mound CAN carry the height (2026-12-18)

The user, annoyed: "you're pissing me off by ignoring me." Right again. The record rule forbids a later stage
*replacing* an earlier line; it does not forbid a later stage adding its own. So the mound at 2f can write its own
row, and precedence is decided at the drawer, which already holds preferences of its own. No re-run, no reorder,
and the user's order stands for good. Q317 rewritten to the only real question left: which row the drawer prefers.
## 13. The width rule, as it finally stands (answered 2026-12-18, rule frozen 2026-12-19)

Q315 was answered "4 - extrapolate from the two sources and the head. This way there is no competition", and Q317
was answered "First" (the drawer prefers a mound's row whenever a mound was seen). Written into the playbook's
upto50d in place, not as a note.

The rule: no body part is ever found from clothing. The hip is two entries - a height from her two hip joints, and
a width, which a skirt hides. A hidden width is estimated from both body sources at once: the hip joints widened by
the trochanteric factor 2.08 and her face width at one and three quarter times, the width being the middle of the
two (98.6 and 92.5 pixels here, so 95.5), all three figures printed on the card. The joint factor's own spread,
84.5 to 118.2 pixels from 0.401 and 0.561, prints as a note and never stops a width - no source can veto another.
Both hip points must be sure; one source missing means the other stands alone and the card says so; both missing
means "not read" with the reason. The turn in 2b divides the result by its cosine and past 45 degrees the width is
not read. Her hip and buttock edge supplies only the side and the widest-row band.

The checks: a hip above its own knee, the hip pair wider than the knee pair, the middle of the hips inside her
outline. The middle of the hips is the crotch - 2c reads no crotch of its own. The mound may write its own row at
2f, and the drawer prefers a row the mound gave over the joint row, printing both and naming the mound's as used.
3a measures nothing.

Honest cost: 95.5 pixels is still 27% under her drawn 131, so the drawn hips stay narrower than drawn; the bend
shrinks rather than vanishing. It clears the knee pair at 82.4, so the legs stop diving inward.
## 14. Built: the two hip entries and the extrapolation (2026-12-19)

Q318 = 1, so the work ran in the order given: backups, then the words, then the code, then the run and the checks.
Backups: `_backups/hip_extrapolation_2026-12-19/` (nodes.py, both books, step02c.py, step02h.py, step03.py,
step03b.py, step03c.py, steps.md).

The words were overwritten in place, not added to: the playbook's upto50d order sentence and its rule (already done
earlier today), the rulebook's B12 item 1, and steps.md's 2c / 2e / 2f steps with every later letter pushed back one
(2g accessories, 2h their places, 2i the assembled scan; the record rule, first pass and verdict renumbered).

The code: `pose_reading` now takes her skin colour, tests the hip row's two edges for her skin, and writes
`hip_w` / `hip_w_state` / `hip_w_from` - seen with her own edge distance, hidden with the estimate (joints x 2.08 and
face x 1.75, the middle of the two), not read where she is turned too far or nothing can be measured. It sets
`crotch` to the middle of the two hips. `notice` carries the items hip height, hip width, near hip, far hip, near
thigh, far thigh, the hips and thighs taken as visible from behind. Both drawers take the recorded row and width and
the mound row when one exists, and the clothes-mask shrink is gone. 2c's card draws the two hip places and the
crotch with their state and width, and 2h's `stage_of` groups the new items under 2c.

Run on the FROM: hip height seen, row 496. Hip width HIDDEN - under her clothing - estimated at 99 pixels from the
joints and 101 from her face, middle 99.8, crotch at (240.5, 496.9). Card 2c shows it; the width no longer shrinks
through the clothing mask.

Checks: `stage_keep_check.py` 5/5 PASS, overall PASS. `data_audit.py` 29 items / 25 fields. 2h coverage "2a-2i
complete", 27 carried, 0 deleted. 3, 3b and 3c ran.

Not done: the mound step is still the placeholder file `step02e.py` (it records the stage name "2e", and its
reletter to 2f with the mound's own row is not built); the run scripts still carry their old file names; `words()`
was not taught the new items (the 3b/3c sentences never mention a hip, so nothing broke, but a hip's state cannot
be stated in the words yet); and no third check exists yet for "the crotch inside her outline".
## 15. The crotch moves out of 2c and 2e and becomes 2f's own arithmetic (2026-12-19)

Q320 = 4, with instructions: cut every mention and every height and row mapping of the crotch out of 2c and 2e,
paste it into 2f, delete 2f's old crotch rules and code, then write new code and rules that extrapolate the
crotch from the two anatomy sources, 2c's data and 2e's data.

Done. `crotch_point()` is deleted; the scan writes `crotch = None`; notice's mound state no longer asks about a
crotch (it is "not seen" from behind or cropped, else "not read - no mound finder yet"). A new `crotch_place()` in
nodes.py takes her hip row from 2c and her hips' middle from 2e and puts the crotch 0.0147 of her height below the
hip row, kept inside 0.0059-0.0235 of her height (the one to four centimetres the perineum sits below the pubic
bone, two and a half at the middle), "not read" where the hip row is. 2c's card lost the crotch cross and label.

Files renamed to match the letters: step02f.py -> step02g.py, step02g.py -> step02h.py, step02h.py -> step02i.py,
and a new step02f.py built for the mound state and the crotch place, with its own card and its own inside-the-outline
check. Stage strings inside 2g, 2h and 2i corrected; 2i taught to carry 2f's pose keys (the scan rebuilds pose) and
its history strip changed from the old "2h" to "2i". The keep check's pairs follow the new order.

Run on the FROM: mound not seen (behind her), crotch hidden, row 511.3 - fifteen pixels below the hip row 496 and
inside her outline - with the working printed. `stage_keep_check.py` 6/6 PASS, overall PASS. `data_audit.py` 30
items / 26 fields. Coverage 2a-2i complete.
## 16. Correction: the crotch is extrapolated from 2b, 2c and 2e, and tags hidden or unseen (2026-12-19)

The user: "thats not what i instructed. 2f needs to use the two outside data sources, the 2b, 2c, 2e data to
extrapolate the crotch or tag as hidden or unseen." Corrected three things: the crotch's state was always "hidden"
and meant nothing; "unseen" never appeared; and 2b's face width was no source at all.

`crotch_place()` now returns (place, state, why) and refuses with a tag: "unseen" for an unread hip row, legs that
give no gap, or a sitting or lying pose; it extrapolates from the hip row (2c), the hips' middle (2e) and two scales
- her height and her face width (2b) - with the perineum distance kept inside one to four centimetres; the state is
"hidden" where her clothing covers that height and "seen" where the legs part on a bare row. Her stance's `crossed`
flag is not used (it marks the lifted foot, not the thighs, and is true on this FROM).

Run: crotch hidden at 512.0, sixteen pixels under the hip row, inside her outline, with both scales named in the
working. Checks 6/6 PASS overall, 30 items / 26 fields, coverage complete.