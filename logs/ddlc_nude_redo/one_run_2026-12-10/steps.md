# One run, step by step - the rewritten steps (2026-12-10, 2d split 2026-12-11, hips and thighs 2g on 2026-12-19)

The stages are numbered and the numbering is fixed: stage 1 is the FROM and anything before 2a, lettered 1a onward; every 2x item is stage 2; every 3x item is stage 3; everything after is stage 4, lettered 4b onward.

Each step is approved before the next.

**The record rule - it holds for every step and has no letter of its own, because a rule is not a step and nothing runs at it.** Every step from 2d to 2k carries everything the step before it handed on - every answer line word for word and every picture marking, starting with 2b's - and only then adds its own. On the record each step's block holds the step before it's lines and marks unchanged, then its own lines (each starting with its own letter) and its own marks; marks are kept in the starting picture's own pixels, so each card draws every earlier mark on her before its own, at its own zoom, and prints every earlier line in its CARRIED block, wrapped inside its panel. A step whose earlier step has written nothing stops and names it. **One block per stage:** re-running a stage replaces its own block, so a stage is never doubled on the record. **This list is the only step list:** `carry.py` and `stage_keep_check.py` read the lettered 2x lines above and below from this file and keep no copy of their own. A stage this list does not hold stops before it writes to the record or draws a card, and while a step program for an unlisted letter (`step02x.py`) sits in this folder no step runs at all and the stray file is named. A step is added here and in the books first, with the user's permission, and only then given a program. `carry.py` holds the rule in code; `stage_keep_check.py` proves it - it marks the earlier step's first line and first mark, runs the next step, and fails if the next step does not start with every earlier line and mark, or if any earlier stage is gone.

1a. The FROM picture.
2a. **2a - photo or illustration, then all three finders.** One picker only, here: the FROM is measured and the answer is
   photo or illustration. Hard inked edges and strong colour (a drawing) is an illustration; soft, muted pixels are a
   photo. The answer picks all three finders and queues them - one for the face, one for the body, one for the hands:
   an illustration takes the anime head and face finders, the anime pose finder and the anime hand finder; a photo takes
   the photo face finder, the DWPose pose finder and DWPose's own hand points. The card shows the measurement, the answer
   and the three finders queued. The anime head finder works even when the face is turned away, so a back view still gets
   its head.
2b. **2b - the face, read first.** The head or face is cropped, enlarged, read, and its points are put back on the
   picture. A turned-away face keeps its head box; the face points are then absent and the items are "not seen".
   **The head's direction is decided here**, from the face alone - the way the nose points, else the far eye the other way - and written down as 2b's own answer `turn side` with a state and its reason; it is carried by every later step, said by 3c, used by 3b's face dots and sent by 4b like any other stage 2 answer, with no code of its own. **It also drops the far eye and the far ear here**, as its own answers (`drop, far eye`, `drop, far ear`): the far side of her head is behind the turn, so each answer carries its place in words and the joint numbers it takes off the map (the far eye's dot and the two head corners on that side), and no later step works them out again. **Whatever body finder 2a picked reads this result before it starts** (user, 2026-12-12): the head box seeds its
   person crop, so a turned-away body still gets a body-shaped box, and the chin and head height place the waist and hip
   when the body finder has no hip points. No body finder runs before the face.
2d. **2d - the body below the shoulders.** One read, one card: the body finder gives the waist's bend side, the hip edge
   side, the legs and the planted foot, and they stay here. 2d places nothing and names no hip.
2e. **2e - her heels and toes.** Her two feet, the near pair and the far pair, read with the same rules as her arms, one answer per part: near toes, near heel, far toes, far heel, each with a state (seen, hidden, not seen or not read) and its reason. A far part that is not showing comes off the map and is said instead, exactly as a far arm part is. Its places are the finder's own foot points where it is sure (18, 19 for the near foot and 20, 21, 22 for the far foot, the face layout holding 15 to 17), and measured off her outline where it is not, a foot cut by the picture's edge being 'not read'. It also measures, for each of the four, whether it is on the ground or raised - a toe can be down while its heel is up - and records the way each foot points, from her heel to her toes, left as measured and never snapped to a set direction. **The rules for feet that already existed stay here unchanged:** the shoe-edge facing rule (both pointed shoe ends toward the bottom edge means her body is turned away), the planted and crossed foot read, the ankle points and the drawn foot stubs, and the feet clause built from the planted word. The toes never decide her body alone: facing keeps the sources it has. The feet pass of stage 4 keeps its own band.
2f. **2f - her two arms, joint by joint.** Shoulder, elbow, wrist and hand, on each side, each its own number - the arm
   joints are read here. Two things
   bound the search: one arm's length from the shoulder, and her own outline. A joint candidate is the finder's weak
   point on her; every joint with a place is cut out four times bigger and looked at there, and a hand needs several of
   its points gathered. A far hand at a prop (her book) is in view, not hidden by the turn. The reach circle, the rings
   and the windows are on the card. No joint is put on a straight shoulder-to-hand line: an arm bends.

   **Whatever hand finder 2a picked reads the chosen face finder's and the chosen body finder's results first** (user,
   2026-12-12): shoulder, elbow and wrist come from the body read and the head from the face read, and each hand is put
   on the arm whose wrist it sits nearest, so a hand does not need a straight line to the shoulder and a hand far from
   every wrist is dropped.
   **It also drops the far arm's joints**, one answer per part - `drop, far shoulder`, `drop, far elbow`,
   `drop, far wrist`, `drop, far hand` - each carrying its place in words and the joints it takes off the map
   (or, for the hand, the note that a hand has no dot of its own). Only the parts that are not seen are
   dropped, so a shown part keeps its dot even when the bone beyond it is gone.
2g. **2g - the hips and thighs.** Their four items are near hip, far hip, near thigh and far thigh, the hip carried as
   two entries inside them, a height and a width, each with seen, hidden, not seen or not read. Height and width are
   never one. The height is the middle of her two hip joints. The width is her own two edges at the hip row when that row is her skin; when it is hidden the width is estimated from both body sources at once, her joints x 2.08 and her face width x 1.75, the width being the middle of the two, all three figures on the card, and no source can stop it. Both hip points must be sure; one source alone is used and named; both missing is "not read" with the reason. A three-quarter turn divides by 0.819, a side view is "not read", front and back are not divided. The places are one hip each side of her middle at half the width, and the thighs the lines from those hips to the knees. Checks: each hip above its own knee, the hip pair wider than the knee pair, the card's places equal to the drawer's. No body part is ever found from clothing.
2h. **2h - the crotch.** Worked out from the record alone and from body facts: her hip row out of 2d, her hip
   places out of 2g, her face width out of 2b as a second scale, and the perineum's one to four centimetres below
   the pubic bone, taken at two and a half and kept inside that range. The place across is her hips' middle. The
   working is printed and the place checked inside her outline. Refused with a tag instead of a number - "hidden"
   where clothing covers that height, "unseen" where the hip row is not read, the legs give no gap, or she sits or
   lies; "seen" only where the legs part on a bare row. Nothing of it looks at the picture.
2i. **2i - the accessories.** Her accessory clauses, named from EACH WOMAN'S SPECS.
2j. **2j - the accessory places.** Each named item is searched with Grounding DINO by its colour and name, inside a
   place patch built from her own eyes and head, with a colour test in the same patch as the fallback (her skin and
   hair excluded). One answer per item: seen at a place, or not seen.
2k. **2k - her hair.** The hair is found on her own picture, inside her outline, by measurement only and with no learned model: seeds from colour bunches of her crown and the masses beside her head; sure background from her outline's outside, her clothes mask, the skin of her face and the two clip boxes from 2j (the step just before, the accessory places); a grabCut cut in mask mode at 768 dots on the long side; K-means
   cleanup against the paper's brightness and colour-band limits; then only what reaches her crown, or what runs with the strand direction above 0.55, survives; specks out, small holes in; a guided-filter matte over the edge band. It answers her hair colour, length, side, the four places it lies, the loose strands, the spread and the direction, each with its own state and reason, draws the captured outline and one line per mass on its card, and writes the soft and the hard mask beside the run's pictures. **It is coded exactly like every other reading step** - the same carry of the step before, the same carried block and every earlier mark on its card, the same `carry.item_lines()` for its own answers and `carry.write()` for its own block. No later step looks for hair again: the words of 3c and the paint of 4b take her hair from these answers and from her picture.
2l. **2l - the assembled scan, built on the record.** 2l reads the record first and carries every 2b-2k answer in as it
    stands. It then scans the FROM for the parts no earlier stage covers - far ear, far breast, mouth, hair over face,
    chin, crop, mound, posture, the colour items - and adds those. A carried answer is never overwritten and never
    added to: when a fresh answer disagrees, the fresh answer is deleted and the carried one stands. The record is
    merged, never rebuilt.
    **Coverage is part of the step:** the 2l card names 2a's kind and all three finders it queued, every carried item
    from 2b to 2k with all of its fields, 2l's own line, and the deleted list. A stage that cannot be seen on the card is
    a fault, so 2l checks the coverage itself and says which stage is missing.
3. **3 - the skeleton, the words and the specs**, in three parts:
    - **3b - the skeleton:** bones drawn from the saved stage 2 record at full size on her body. The drawer follows
      2a's answer: `skeleton_draw()` for an illustration, which takes knees and ankles from the record, or
      `skeleton_photo()` for a photo, which keeps the outline strip, the cross rule and the foot stubs. Stage 3b
      measures nothing itself. **It states every part tagged as not showing from 2b to 2k (B20), in its own words,
      its own record lines and a MUST NOT BE PAINTED block, no exceptions.** The recorded places go in as they are - no push, no stretch, no hip clamp. **It draws from the drop answers it received (2b and 2f) and never works a drop out again:** a dropped joint keeps no dot, and no bone is drawn to it; every dropped part stands in an OFF THE MAP block and an own record line, one per part, with its place and its joints. **It also writes her pose as four clauses - head, shoulders, hips, feet - from their own answers, as a CLAUSES block and its own record lines.**
    - **3c - the words:** the pose said in both directions, using the states from stage 2, and every part tagged
      as not showing from 2b to 2k is said the same way - its own sentences, its own record lines, a MUST NOT BE
      PAINTED block - no exceptions (B20). **The same four clauses stand in its words and on its card; no level or spread is claimed that nothing measured, and a collapsed pair of points is said as one part behind the other.** **Every dropped joint the record hands on gets a compensation sentence of its own** - the place from that drop's own answer, then "nothing of it comes past her outline" - said in the words, printed in an OFF THE MAP block and written as its own record line; a shoulder pair narrower than 0.6 of her hip width is a side view and opens the words edge-on. **It draws 3b's bones from the carried marks and acknowledges the skeleton** - the count, 3b's own
      places, unchanged, no rescan - in a SKELETON block and an own record line.
    - **3d - her specs:** her entry from EACH WOMAN'S SPECS, rule C12, with three decisions on it. The accessory takes
      its name from C12 and its place from 2j: a place is stated where 2j says the accessory is seen, and the accessory
      is stated as not seen where 2j says so, that temple said bare. 3c carries her hair colour only - the hair's shape
      and place belong to 3b. **It acknowledges every part tagged as not showing (B20) - the whole set, with its
      tag and reason - and forces no spec line on one; a spec whose part is tagged says so in place. It acknowledges every dropped joint too, each with its own line, and forces no spec on one.** **It draws 3b's bones from the carried marks and acknowledges the skeleton** - count, 3b's
      places, unchanged, no rescan - in a SKELETON block and an own record line. Her skin is stated in colour words only, pointing at picture 1; the triple is out. The accessory answers come from the record's own accessories entry - the same one 2k reads - so there is one copy.
4b. The first pass, the feet pass, the output's own scan and the checks. **Her whole FROM picture is handed to the paint in the reference slot, with the words opening on it, and the job is otherwise built from the record and her saved points only - no finder runs at 4b, her FROM picture is never scanned - and the map it hands the paint is drawn from the record with every dropped joint left off it, dot and bone, its card naming each drop** **The hair goes in as her own picture:** the whole FROM is loaded into the reference slot (image 1), the words open with "Her hair is exactly as in image 1", no mask rides with the job and no hair-only pass runs, so the hair's shape comes from her picture and not from words. **No LoRA is loaded** - the angle LoRA was uninstalled on 2026-12-22 and the map and the words carry the angle alone. The four jobs follow the playbook's settings for try 01. It acknowledges the skeleton (B20) and writes its own result lines.
4c. **4c - the mound.** No mound finder exists yet, so the mound carries a state only - "not seen" from behind or
   cropped, else "not read" with that reason - and writes nothing else. Where a mound row is ever read the drawer
   prefers it over the joint row, printing both and naming the mound's as used.
4d. The card and the verdict.

Never offer "pick an easier FROM": the pose must be taken as it comes.

Code and models, 2026-12-10 and 11:

- `nodes.py`: `looks_like_drawing` (Laplacian variance > 900 and saturation > 27 - drawings measured 1,257-3,958 and
  33-45, photos 550-666 and 21-23), `head_box` (deepghs anime head detector, ONNX, threshold 0.365), `_anime_face`
  (28 points read on an enlarged crop, put back; eyes 11-16 and 17-22, nose 23, mouth 24-27), `face_read` chooses
  drawing or photo and returns a head-only answer when no face shows.
- Installed: pip `anime-face-detector` 0.1.0 (MIT, weights fetched from Hugging Face on first use); model
  `models\anime_head_detection\head_detect_v2.0_n_yv11\model.onnx` (deepghs, MIT, 10.5 MB, F1 0.91).
- Tested 2026-12-10: both DDLC drawings take the drawing path and are read (mouth seen, hair seen, far eye right);
  Monika's `full__playful-frown`, which the photo finder missed, is read; a fall photo takes the photo path.
- The order is fixed at run time in `notice_for()`: face, then body with the face, then hands with both. `head_seed()`
  builds the body box from the head; the waist and hip are placed from her shoulders and hips, else from the chin and
  head height, else from her whole height, and the card says which.
- The illustration finders (2026-12-12): body `models\pose_illustration\anime-pose-rtmpose-x-v1.onnx` (Stax124, Apache-2.0,
  RTMPose-x on 1,278 labelled illustrations) with its person detector `person_detect_v1.3_s.onnx` (deepghs, MIT); hands
  `models\anime_hand_detection\hand_detect_v1.0_s\model.onnx` (deepghs, openrail, threshold 0.395). Its 17 COCO joints are
  put into the whole-body layout the file reads and its hand boxes become hand points, so every later step reads one
  shape. The picker is `finders()` in `nodes.py`, the shared body entry is `body_q()`.
- Photo arms and hands are DWPose's, unchanged.
- Arms (2026-12-11 and 12): still the pose finder's own joint points - shoulder 5/2, elbow 6/3, wrist 7/4, hands
  91-111 and 112-132 - read at 0.08 inside her outline and one arm's reach, the hands clustered, every joint with a
  place shown in a 4x window. No detector of its own yet. The points often sit off the real joint (the near elbow and
  wrist land behind the skirt, the near hand at the book rather than her chin), so a window can be right that a joint
  is somewhere and wrong about where; that is what 2f's read still has to settle.
