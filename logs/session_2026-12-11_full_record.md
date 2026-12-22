# Session record, 2026-12-11

Continued from `session_2026-12-10_full_record.md`. The run is upto50d16, stopped on 2c for correction.

## The guessed hand, shown as a close-up

The user asked where the old code had put her near hand before she said where it is. Answer: at the back of her knees.
The fallback is arithmetic, not a scan - "66% of her height, straight down from the shoulder" - which on her is her calf,
about 478 px from the shoulder, three arm's lengths away. Her arm reaches about 150 px, so the fallback was never a
reading. Close-up made by `_backups/try_card_2026-12-09/before_hand_crop.py` into
`one_run_2026-12-10/before_the_telling_hand.jpg` and `before_the_telling_hand.html`.

The user's point from it: a location scan is not to be trusted, because shoulder rotation and the elbow bend leave the
hand a huge field. What stands is her arm's length (the hand cannot be past it) and her outline; a score alone is
confetti, a place alone is the calves.

## Where the step work was filed, found to be outside upto50d

The user: all changes since the walkthrough began were supposed to be written in upto50d. They were not. The run's
books went quiet before the walkthrough began - `keep_plan.md` 12:41 AM, `keep_history.md` 7:11 AM, ending "The run is
closed"; `step01.py` was created 7:39 AM. Nothing of the walkthrough is in `keep\` (only upto50d01-15), in
`keep_plan.md` or in `keep_history.md`; it all sits in the date folder, in `steps.md` (Claude's own new file) and in the
day log. Of seven step-level updates only three reached the books - the scan states owning presence, the try card, the
far arm as joints - and the four that did not are the ones that make 2c what it is: the step split, the numbering, the
sheet, the approval rule. Nothing was lost; it was filed away from the run. Q305 was written for it and then dropped at
the user's word ("override drop question").

## 2c split into 2c and 2d (the user's order)

The user, 2026-12-11: "In upto50d lets split 2c into 2c and 2d. 2c will not have any hand finding. 2d will do the hand
finding. update today's log. overwrite into upto50d, do not addendum, swap, addon. read the relevant manuals."

Read first: rulebook C0f-C0j (items, states, the builder), C14-C15 (the arm joint by joint, the turn), B11b (the card),
B12 (the recipe); playbook's card paragraph, its upto50d paragraph and its words row. The books were changed by
rewriting their own text, not by adding sections.

- `steps.md`: 2c is the body and looks for no hand; 2d is the hands alone, with the reach, the outline, the 4x read, the
  far hand at a prop in view and "an arm bends". The steps after it keep their order; 2e waist and hips, 2f legs and feet.
- `step02c.py`: the hand is out of the map, the place fallback, the ring loop and the panel. Items renumbered 1-3 near
  shoulder, elbow, wrist; 4-6 far shoulder, elbow, wrist; 7 waist, 8 hip, 9 legs, 10 foot. Header, meanings and the
  "hands: not this step" line follow.
- `step02d.py` (new): hand finding only. An arm's reach is drawn from each shoulder (1.3x the farthest candidate, floor
  0.2 of her height), candidates are the finder's 0.08 points on her inside that reach and her outline, clustered so two
  near hands stay two, and each cluster is cut out 4x in a window with its points. States come from the notice; a far
  hand at her book is in view. Cards: `step02c_body.jpg` (10 items) and `step02d_hands.jpg`.
- `nodes.py` unchanged: the hand items stay in the notice and the words, only the step they belong to moved.
- Books: `keep_plan.md`'s upto50d section rewritten - the walked 16th and the step ladder in it - and `keep_history.md`'s
  closing sentence rewritten from "The run is closed." into the walked try and the split. Rulebook C14 and B12 point 1,
  playbook's words row and upto50d paragraph, all rewritten in place.
- Backups: `_backups/split_2c_2d_2026-12-11/` (nodes.py, step02c.py, steps.md, both run books, both manuals).

Tested: 2c runs and shows 10 items, hands gone, the far side still stamped, the near elbow and wrist still not read. 2d
runs and shows both hand candidates (near 15 points at the collar and book, far 2 points on the book), the reach circles
and the two 4x windows. The known fault stands and is now 2d's: the near points are at the collar, not on the chin hand.

Code stamp after the split: not yet taken.

## Open

- 2c and 2d both await the user's word; Q304 (2c) is still open.
