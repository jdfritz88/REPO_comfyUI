# Session record, 2026-12-14

Continued from `session_2026-12-13_full_record.md`. The run is upto50d16, on stage 3.

## Two drawers, one per picture kind (the user's order)

The user asked, in six points: rename `skeleton()` to `skeleton_photo()`; copy it as `skeleton_draw()`; point photo callers
at the photo drawer and illustration callers at the draw drawer; make stage 3 obey 2a; and make the draw drawer depend on
the stage 2 record alone, with the outline strip, the cross rule and the foot stubs gone.

Done in `nodes.py`: the rename, the copy, and `map_pose` choosing the drawer from the kind 2a recorded. `step03.py` chooses
from the record's own kind field, and `dbg.py` uses the photo drawer.

`skeleton_draw` takes knees and ankles from the recorded joints and draws no stubs at all.

Seen on the run: the stubs and the second crossed shin are gone, and the legs follow the record.

**Measured on the feet, wide-angled on purpose:** her sole is at y 1055 and her shoes run from x 149 to x 341. The recorded
ankles are x 194 / y 978 on the near side and x 319 / y 971 on the far side, so each sits over its own shoe about 80 px
above the sole - the ankle joint at the top of the shoe, which is right. Each shin ends in the sock and goes no further,
so the feet take no overrun. **The knee points are the wrong ones:** x 213 and 214, both about 40 px inboard of the leg's
own line, so each leg kinks into a V at the knee inside the sock. Ankle places stand; knee places want the finder's own
reading looked at again.

Backups `_backups\two_drawers_2026-12-14\`.

## The accessory: named by C12, placed by 2g (the user's order, 2026-12-14)

The user: this is the point of the care taken in stage 2. C12 names each woman's accessory; stage 2 says where it belongs
and whether it is seen. So 3c learns the accessory from C12, and 2g dictates the place - a place is stated only where 2g
says the accessory is seen, and 2g may also say the accessory is not seen, which 3c carries as an unseen accessory.

Written into `steps.md` 3c and `keep_plan.md` 3c in place. `step02g.py` now reports the empty zone as **not seen** rather
than "clear", so the vocabulary matches what 3c reads.

Why it matters on this FROM: 2g says the far clip is seen and the near zone is not seen. Under this rule 3c names the two
clips from C12, places the far one, and states the near one as not seen - so nothing is invented on the near temple and the
canonical pair stays intact in her words.

Backups `_backups\accessory_3c_2026-12-14\`.

## The three 3c concerns, decided (the user, 2026-12-14)

The user took the three concerns one at a time and decided each.

**1. The accessory conflict.** C12 names the accessory, 2g says whether it is seen and where. A place is stated only where
2g says seen; a "not seen" is carried, and that temple is said bare. This settles the pair question: the two clips keep
their name from C12, the far one is placed, the near temple is stated bare, and nothing is invented there.

**2. Repetition.** 3c carries her hair colour only. The hair's shape and place belong to 3b. That removes the doubled hair
sentence and the drift between "very long straight hair" and a lock over her face.

**3. Colour form.** The exact opposite of the first reading: the triple is out of everything. Skin is stated in colour
words only, pointing at picture 1: "Her skin is very pale, the same tone as her face in picture 1." 

Written into `steps.md` 3c and `keep_plan.md` 3c in place; `step03c.py` carries 1 and 3. Backups
`_backups\concerns_2026-12-14\`.

Two wording slips remain on the 3c card: "Her build is The tallest..." keeps C12's capital, and the accessory sentence
joins C12's colon and the 2g sentences into one run-on.

## Accessory detection tried: DINO, YOLO-World, colour (test, outside upto50d)

The user: 2g needs a script that reads C12 and goes looking, rather than one hard-coded thing, and asked for DINO and
YOLO-World both tested. Everything sits in `logs\ddlc_nude_redo\accessory_test_2026-12-14\`; the run is untouched.

`test.py` parses each woman's C12 accessory clause, makes a phrase per item with its colour, and searches with
Grounding DINO (tiny, Apache-2.0) and YOLO-World (yolov8s-worldv2, conf 0.01). Boxes count only inside place patches built
from her eyes and head. A colour test runs in the same patch as fallback, with her skin and hair excluded.

Results. **DINO** found the right thing where the accessory is big and its own colour: Monika 0.36 on the white bow,
Sayori 0.62 on the red bow, Yuri 0.28 on the far clip; on Natsuki one loose box over head and torso. It also hands its bow
box back for Sayori's throat ribbon. **YOLO-World** made one detection in four women (Sayori's throat) and answered
`hair clip` on Yuri with the whole figure at 0.011, so it cannot place a 35 px clip on this art. **Colour** gave 0 / 26 /
23 / 3 hits and confuses hair with accessory where the colours are close.

Conclusion recorded in the test `README.md`: DINO earns a place behind a place patch and a score floor; YOLO-World does
not at this scale; colour stays the fallback and is only worth anything with hair and skin excluded.

## Open



