# DDLC no-clothes set: Fashion Nude Rulebook

The user's own rules for the no-clothes ("nude") DDLC set: what the user has decided. Only the user changes them.
This rulebook takes priority over Claude's Fashion Nude Playbook (`codex/Claudes_Fashion_Nude_Playbook.md`), which holds the
recipe - every word, setting, repair and check in the order it runs. If the two disagree, this rulebook wins, and
Claude tells the user. Day-to-day history lives in the day logs (`logs/session_<date>_full_record.md`), never here.

The rules are laid out under five headers, and each rule is numbered inside its header with the header's letter (user,
2026-11-30, Q225 = 3). C, D and E are the three stages each picture is made in, in this order; Claude's Fashion Nude
Playbook and Claude use the same names.

---

## A. BOOK ADMIN RULES

### The law of these books - read before changing anything (user, 2026-11-27)

> **This rulebook and Claude's Fashion Nude Playbook are checked every time.** Relying on context memory is dangerous (user: "Its
> too dangerous to rely on context memory"): what was said earlier in a conversation gets summarised, cut or
> misremembered, and a rule recalled that way can be an old version. These books are the memory. Claude reads them - the
> file itself, not a recollection of it - at every one of these moments, with no exception:
>
> A1. **Before any work on the set:** read the books and act on what they say.
> A2. **Before asking the user a question:** check whether a rule here already answers it; if it does, follow it and
>    do not ask.
> A3. **When the user answers a question:** check the answer against the books; say plainly if it contradicts or
>    changes a rule.
> A4. **When the user gives a direction:** check it against the books before acting; if it conflicts with a rule, tell
>    the user there is a contradiction and ask whether they want the rule changed.
> A5. **Only the user changes a rule; Claude never changes a rule by itself.** A rule change is anything the user
>    decides: an answer, an order, a directive, a change of mind. Claude writes each one into this rulebook in the same
>    step.
>
> A6. **How these books are changed:** never as amendments, add-ons, swaps, "update:" notes, dated paragraphs, or anything
> else that scatters pieces of a rule, parameter or spec through a book. A change is made **to the rule, spec or
> parameter itself, overwriting the old content**, so each thing is stated once, in one place, as it is now - or the
> **constitution way**: a whole old section (never a phrase, a word or an orphan sentence) is crossed out with
> ~~strike-through~~ and its replacement section is written in full next to it.
>
> A7. Every change to the code (`custom_nodes/freedom_picture_conversion/sansclothes.py`, the mask box in `__init__.py`), the
> words script (`logs/ddlc_nude_redo/set_v05_words.py`) or the workflow (`Freedom_SDXL_v05.json`, Group 13) updates Claude's
> playbook **in the same step**, and with it the two places that must say the same as the playbook (playbook section 12): the
> "box 13b" note in v05 and the saved word template `pc_Qwen_family_new_fashion_copy_TO_nude`. If the books and the
> code ever disagree, stop and tell the user.

A8. Workflow changes are looked at in Claude's own Chrome tab, never on the user's own screen, mouse or keyboard (user,
  2026-11-24: "do it behind the scenes. I need to use the mouse and keyboard").
A9. Only the user's decisions are rules. The numbers Claude measures or chooses on its own (limits, targets, sizes of a
  repair) are Claude's: Claude may change them while working and writes each change into Claude's Fashion Nude Playbook
  and the day log, marked as Claude's choice. Measurements the user orders are the user's, and they go where the user
  puts them (Q240 = 1, 2026-12-02: "you did not make those measurements on your own decision ... I asked you to make
  the measurements, so its my decision, my measurements, and they belong in the spec table of my rulebook"). A test is in this rulebook by what it is for; how it is run and its numbers are
  in the playbook (Q199 = 2, 2026-11-28: "the fact that we have a test and what the test is for and what we're trying
  to accomplish with it that goes in the rulebook, how we manage it and the numbers, that's the playbook").

---

## B. PROJECT SET

### The set: what, where and how it is made (the user's)

B1. Each picture is made from its copy-from picture: the picture box 13d's copy from points to, from any folder (user,
  2026-12-02). Each picture is saved in `REPO_ddlc\ddlc_assets_fashion_nude` under its copy-from picture's exact folder and file name
  (user, 2026-11-23: "save it in the [new] folder under the exact same name. There should be no override").
B2. The short test is made again for the user to look at, and then the full set (Q195 = 1).
B3. One press of Run makes the whole set (user, 2026-11-23: "a batch project by default").
B4. Made without any AI: the person presses Run in ComfyUI; nothing needs Claude (user, 2026-11-23: "without an AI so
  that users who don't have an AI can also create fashion sets. very important").
B5. Working sizes: the sizes Qwen paints each kind of picture at (user, 2026-12-01: the table below; the character size
  was decided 2026-11-30 when the user asked "Which is closer to the game size" and Claude answered the 2048 x 2048
  square, confirmed 2026-12-01: "2048 x 2048 for the 960 x 960"; scenes and menu pictures: Q196, "6 for scenes, 7 for menu";
  the poem stickers' size Claude picked 2026-12-01 at the user's "pick!", the closest shape).

  | Picture | Our size (rule B8) | Qwen size |
  |---|---|---|
  | Character photos | 960 x 960 | 2048 x 2048 |
  | Scenes and story pictures | 1280 x 720 | 2752 x 1536 |
  | Main menu pictures | 602 x 1080 | 1536 x 2752 |
  | Poem stickers (none in the no-clothes set yet) | about 150 x 200 to 200 x 250 | 1792 x 2400 |

B6. Test pictures go only into a test folder under `logs` (Q189 = 1), never into the game folders, and are saved at the
  size Qwen paints them (2048 x 2048 for a character photo); sheets show them big enough to judge; the set for the game
  folder is saved at the sizes in rule B8 (960 x 960 for a character photo) (Q214 = 1, 2026-11-28: the user, "All of
  these tests are too low resolution").
B7. A test sheet shows the original, her whole body, close-ups where needed, and labels big enough to read that
  word-wrap and stay within the width of their own image (user, 2026-11-21: "include the original, zoom out so i can
  compare to the body and Label in a readable font size"; 2026-11-28: "the labels need to word-wrap, and stay within
  the width of its image").
B8. The sizes below are this project's own standard picture sizes (user, 2026-11-30).
  - **Character pictures:** 960 x 960, a transparent PNG on a square (1:1) canvas. Pieces of one pose (left body,
    right body, and head with her expression) share the same 960 x 960 canvas so they stack without shifting.
  - **Same spot in every picture:** her head and body stay at exactly the same pixel position in every picture of
    her, so she does not "jump" when her expression changes.
  - **How much of her shows:** on a 1280 x 720 screen a 960 x 960 picture reaches a little below the bottom (she is
    cut off around mid-thigh to the knees); zooming shows more or less of her without changing the file's size.
  - **Scenes (backgrounds and full-screen story pictures):** 1280 x 720 (16:9), PNG or JPG, exactly this shape so
    nothing is stretched and there are no black bars.
  - **Main menu character pictures:** 602 x 1080, transparent PNG, tall.
  - **Poem stickers (small chibi pictures):** about 150 x 200 to 200 x 250, transparent PNG.

B9. The pose recipe, **upto50a** (the user, 2026-12-07: "Keep the recipe for k02, call it upto50a"). The three recipes upto50a, upto50b
  and upto50c are generic: they name no woman. Her words, her colour and her pubic colour come from the "EACH WOMAN'S
  SPECS" section; the copy-from picture is whichever picture is being made. Seed 20261124; painting size the picture's long
  side 1536. **Needs:** the mapper stage C0a–C0e, its notice stage C0f–C0j, the Qwen-Image 2.1 Fun ControlNet Union
  patch, and a code stamp on every picture (stamp 8e643d949e when this was written). Every
  picture made with this recipe is made like this, in this order:
  1. **Pose first.** The mapPER stage (rules C0a–C0e) measures the copy-from picture for its pose - which eye is the far one, where the nose points,
     which arm is behind her back, the side her waist bends in, the side her hip and buttock edge bulge, whether two
     legs show from the front - and a skeleton of that pose is drawn at the painting size, on plain grey, with no
     clothes in it (a skeleton over her dimmed picture brings the clothes back).
  2. **The pose is given to the model** by the Qwen-Image 2.1 Fun ControlNet Union (a model patch,
     `Qwen-Image-2.1-Fun-Controlnet-Union-ComfyUI.safetensors`, loaded by ModelPatchLoader and applied by
     QwenImageDiffsynthControlnet on the model before the sampler), the skeleton as its Pose condition, **strength 0.8
     for the whole run (start 0.0, end 1.0)**.
  3. **No change mask**: the whole picture may be repainted; the pose is held by step 2, not by holding pixels.
  4. **Picture 2 is her drawing with a red ellipse round each garment** (the guard on what "take off" means).
  5. **The words say the pose plainly** (rule C13) with "completely naked" and no garment left, her own words and
     colours from the "EACH WOMAN'S SPECS" section.
  6. **Sampler:** 25 passes, cfg 2.5, euler, simple, denoise 1.
  7. **A second, detail pass** on the first result: control strength 0.6 for the whole run, only her breast band as the
     mask, and only the nipple, breast and pubic words.
  The recipe makes no repair and nothing is copied, cut or pasted.

B10. **upto50b improves upto50a** (the user, 2026-12-07: "Each version should be an improvement on the previous version").
  Needs as B9, plus the breast, pubic and head band builders. Every step of upto50a is kept. Only its detail pass changes,
  in three ways:
  1. Its mask is her breast band **and her pubic place and her head** (the pubic place from the skeleton's two hip
     points, the head box from her face), so her pubic hair, her mouth and a shoulder edge can be painted right.
  2. Its words add a pubic-hair sentence of her own hair colour from the "EACH WOMAN'S SPECS" section and "Her mouth
     stays as it is in picture 1, slightly open."
  3. The pubic band sits at her own hip line, 0.30 hip widths each side of the middle and from 0.16 above the hip line
     to 0.24 below it.

B11. **upto50c improves upto50b.** Needs as B10, plus the check stage B11a and the notice stage C0f–C0j. Every step and
  parameter of upto50b is kept, and three things are added:
  1. **The check stage runs first, on every picture, so every check of section E finds its target**: see B11a.
  2. **Painting keeps the picture's own shape** at the long side 1536, never stretched or padded square; the copies of
     her picture, the masks and the skeleton keep that shape.
  3. **The detail pass names the far nipple on the silhouette** ("The nipple on the turned-away side is drawn on the
     outer curve of that breast, in outline") as well as the one facing the picture front.
  The first picture made with upto50c is `REPO_ddlc\ddlc_assets_original_game\complete\gui\menu_art_y.png` (Yuri, her body
  turned away from the viewer, her head turned towards the viewer, 481 x 1080 on purpose).

B11a. The check stage reads every picture in this order:
  1. **Pose class first:** "front", "three-quarter left", "three-quarter right", "side left", "side right", "back",
     "unclear", from her face points, the nose tip against her eyes' middle (TURN_SLIGHT 0.10 of the eye distance) and
     the eye distance against her face height (FRONT_FACE 0.34; below SIDE_FACE 0.16 she is side-on).
  2. **Nipples** (check 4): a nipple on a breast the scan says is not seen (the turned-away side, or either side from
     behind) is not missing; the line says it may not show.
  3. **Brows** (check 2): read on the face that was found; when no separate brow piece shows, the darkest fifth of the
     strip is read (BROW_LOOK 0.45 face widths above the eye, BROW_DARKER 8 Lab L).
  4. **Groin** (check 5) and **pubic hair** (check 6): when the scan says her mound is not seen (from behind, or cropped
     below her hips), print "not in view" with the reason and pass. Where it is seen, use the zone from the hip frame;
     when it looked and found no hair, say so ("looked on her mound: no pubic hair patch"), never "not measured".
  5. When a finder fails, the target is taken another way: hips at 0.68 of her height, and shoulders at 1.15 face widths
     out and 0.5 face heights down, from her own outline and face; her head place from the top of her outline; the pose
     finder given her outline's box; a face from her skin when no face finder sees one.
  6. **No AI** runs the checks.

B11b. Each try is one card, kept beside its picture and in the result, in one file: the picture's id (its name, its way
  and the code stamp), the **FROM scan** (what the FROM must show, what it must hide, and what cannot be read), the
  **TO scan** (the output's own states), the eleven check lines, the numbers and the verdict. The FROM scan is the
  creator's instruction, so every item is said in both directions there: seen means it must show, not seen means it
  must be hidden, not read means neither is proved. A part the FROM shows that the TO hides or cannot read is
  **lost**, named on the card, and the try is not perfect; a part the FROM hides that the TO paints is a fault too.
  A try is **perfect** when no check fails, no part is lost and no hidden part is painted (a nipple the scan says may not
  show is not missing). The run stops at three perfect pictures.

B12. **upto50d improves upto50c.** Needs as B11, plus the no-picture job. Every step and parameter of upto50c is
  kept, and the job is made without the FROM as a picture at all:
  1. The mapper still runs on the FROM and gives its words (C13-C15, both directions of the notice) and its skeleton.
     The FROM is read in steps before the job, each approved before the next: 2a the kind of picture and all three
     finders, 2b the face, 2d the body below the shoulders - waist, legs, foot, and the hips and thighs as their own items, the hip kept as two entries, a
     height and a width - 2e the heels and toes, 2f both arms joint by joint, 2g the hip and thigh places, 2h the crotch, 2i the accessories, 2j their places, 2k the hair, 2l the
     posture and the assembled scan, 4c the mound. The record rule - every step from 2d to 2l carries every earlier answer word for word
     and every earlier picture marking, starting with 2b's, and adds only its own - holds for every step and has no letter,
     because a rule is not a step (user, 2026-12-20). The waist, legs and foot stay in 2d and the hips and thighs are 2d's items
     too, the arm joints stay in 2f, and 2g places only what 2d read. **2a is the only picker**: it measures the FROM and answers
     photo or illustration, then queues one face, one body and one hand finder - anime finders for an illustration, the
     photo finders for a photo. The face is read first: the body finders read its head box and take the waist and
     hip from the chin and head height when they have no hip points, and the hand finders read the face and the body
     joints. A turned-away head still gets its head box, and only its face points are missing. The words
     are the whole pose instruction, and her specs come from "EACH WOMAN'S SPECS". No body part is ever found from clothing. The hip is two entries: a height from her two hip joints, and a width, which clothing hides. Where the hip row is her own skin the width is her two edges there; where it is hidden the width is estimated from both body sources at once - the two hip joints' distance x 2.08 and her face width x 1.75 - the width being the middle of the two, all three figures printed on the card. The joint factor's spread, 84.5 to 118.2 pixels from its 0.401 and 0.561 bounds, prints as a note and never stops a width. Both hip points must be sure; one source missing leaves the other alone and the card says so; both missing is "not read" with the reason. A three-quarter turn divides the result by 0.819 and a side view is "not read"; front and back are not divided. Her hip and buttock edge gives only the side and the widest-row band. The checks are each hip above its own knee, the hip pair wider than the knee pair, and the middle of the hips inside her outline. The crotch is 2h's own arithmetic and no other step names it: her hip row plus the distance the perineum sits below the pubic bone - one to four centimetres, taken at two and a half (0.0147 of her height, kept inside that range) - the place across at her hips' middle, printed with its working, "not read" where the hip row is, and checked inside her outline. 4b may write the mound's own row: the drawer prefers a row the mound gave over the joint row and prints both, naming the mound's as used. 3a measures nothing.
  2. There is no picture 1, no change mask and no control picture but the skeleton; the latent starts empty. Nothing
     of the FROM is carried over, so nothing can be kept, cut or pasted.
  3. The skeleton is the pose condition at strength 0.35 and an early window (start 0.0, end 0.3): strong enough to
     lock the pose, weak enough that Qwen paints over it instead of tracing the bones into the picture.
  4. The don't-want words name the clothes a picture-less job can invent: socks, knee socks, shoes, school shoes, boots,
     a school uniform, a ribbon, a collar, cuffs, a hem.
  5. A last detail pass on her feet only: the socks and shoes gone, her bare heels round and softly shaded, both feet
     fully in the picture, her toes down, with no control.
  6. The words carry the frame and her build plainly, so the painter cannot shorten her, broaden her hips or fatten her
     buttocks: her whole body from her head to her bare feet, with space below them, and her own narrow hips, small high
     buttocks, long limbs and slender frame from the specs.
  The tries are **upto50d01** to **upto50d50** and restart at 01 on every restart; the first eight try one lever at a
  time (control strength, window, the don't-want words), then the best frame is kept and the seeds varied. Each try is judged by its card (B11b). The run stops at three perfect pictures or at 50.

---

B15. The makers' instruction text shipped with the Qwen-Image 2.1 rewriter (the part that rewrites the written
  words before painting) is **the writing standard for that model**: our word rules are checked against it and bent
  where they differ, and the text is kept with the research (user, 2026-12-19, Q274 = 1). It rests on two of the
  maker's own texts, so it is not one writer's taste: the rewriter's instruction ("Name colours with a modifier, almost
  never bare", examples deep navy, pale cream) and the older portrait guide ("For color, specify the shade", examples jet
  black, platinum blonde, auburn red) (user, 2026-12-19, Q277 = 1). **Why a word beats a code:** the words are read by a
  separate language model before the picture model sees them (box 13p), and it learned colours from how people write about
  pictures — people write "auburn" far more often than a hex code, so a code is a weak nudge while a word is strong (user,
  2026-12-19, Q288 = 2). **Where this maker keeps its writing advice:** inside the rewriter's own instructions, in the
  `prompt_rewrite/prompts/` folder of its repository, not on a manual page — so on a new Qwen-Image release, look there first
  (user, 2026-12-19, Q289 = 1).

B16. **Colours are asked for in words and repaired only where a check measures them wrong.** The words name each
  colour as B15 says; no colour is fixed on a picture unless a check finds that part's painted shade off her own
  shade in picture 1 (the reference picture of her — what picture 1 is is not explained yet). Where the check finds
  nothing wrong, nothing is repainted (user, 2026-12-19, Q279 = 2). So a repair is a measured fault's repair, never one
  run by habit.

B17. **The colour words stay plain shade words; no familiar things are added to them.** The words keep the shade and
  the pointer to picture 1 at its end, and a miss is caught by the check and the repair as B16 says — not by hanging a
  thing ("rusted iron" and the like) on the colour (user, 2026-12-19, Q280 = 3; the paper's finding is kept as research
  only).

B18. **A yellow tint is met with a higher guidance setting and stronger don't-want words.** A tint reported across whole
  pictures on Qwen-Image 2.1 is answered by raising cfg from 2.5 to 3.5 (and its 2.0 variants to 3.0) and by naming the
  tint in the don't-want words (yellow tint, yellow colour cast, warm yellow cast, yellow white balance); no colour-balance
  step is used (user, 2026-12-19, Q281 = 3).

B19. **The colour check finds its places by the parts map, on both pictures.** Each of the eight colour places (her
  eyes, Monika's ribbon, Sayori's bow, Natsuki's pigtail ribbon and fringe clip, Yuri's two clips) is taken from the area
  the parts map names (the picture cut into named regions), on her picture and on the painted picture alike, so a place
  is found by identity and then measured — never by its own colour, which is what the check is there to test (user,
  2026-12-19, Q300 = 1). The map comes from the anime face segmentor (`AnimeFaceSegmentor`, the add-on's own parser — a
  program that labels each part of a picture). A place the map does not find on either picture is "not read", with no
  number for it.

B20. **Every part tagged as not showing is stated by stage 3 itself, with no exceptions, and its joints come off the
  map.** A body part for which stage 2 wrote `unseen`, `not seen` or `hidden` (and the crop, the posture and the accessory
  with the same tags) is listed by 3b, 3c and 3d in their own words, their own record lines and a MUST NOT BE PAINTED
  block on the card, each part with its tag and its reason, prefixed with the step that tagged it. The carried block
  (every earlier line kept word for word) is not enough on its own: a part that shows nowhere but in the carried lines
  counts as left out, and the step fails. 3b and 3c say each part as a sentence of what must stay hidden. 3d only
  acknowledges the set: it names the part, its tag and its reason and forces no spec line on it, and a spec sentence
  whose part is tagged says so in place instead of presenting the part as visible. 3c and 3d also acknowledge the
  skeleton: 3b keeps its bones as marks, each of 3c and 3d draws them in 3b's own places and says so - the count, that
  they are 3b's and unchanged, and that the step never rescans her - in its own words and its own record line. One copy
  of the list is built by `nodes.noshows()` and nothing else builds it (user, 2026-12-21).
  **A tagged part also comes off the stick map.** The stage that finds the part writes its drop as its own answer -
  `drop, <part>`, the state `dropped`, the joints it takes off the map kept as data on that answer, and the part's place
  in words (2b the far eye and the far ear, 2f the far arm) - and every later step carries it, so no step works a drop
  out again. 3b draws from the drop answers it received: a dropped joint keeps no dot and no bone is drawn to it, each
  drop being named in an OFF THE MAP block and its own record line. 3c gives every dropped part one compensation
  sentence - that part's place, then "nothing of it comes past her outline" - in its words, that block and its own
  record lines. 3d and 4b acknowledge the drops, and the map 4b hands the paint is drawn from the record with every
  dropped joint left off it, dot and bone. One copy is built by `nodes.drops()` and nothing else builds it (user,
  2026-12-22).

B21. **Her hair is captured once, at 2k, by measurement only - no learned model - and every hair answer is written from it.** The capture seeds itself from colour bunches of her own crown and the masses beside her head, takes sure background from her outline, her clothes mask, her face skin and the clip boxes, cuts at half the working size with grabCut in mask mode, keeps the clusters near her hair with the paper's brightness and colour-band tests, keeps only what reaches the crown or runs with the strand direction, takes specks out and small holes in, and mattes the edge band with a guided filter. It writes a soft and a hard hair mask beside the run pictures, the shape answers (colour, length, side, the four places, strands, masses and spread, direction) as its own record lines and card outline, and the paint takes them from there; no later step looks for hair again and nothing of it is guessed by a model (user, 2026-12-22).

B22. **Claude's questions are about the process, never about one character.** A per-character fact - a hair colour, a
  threshold that suits one picture, a habit of one drawing - is settled by Claude inside the process and named in the
  code, not put to the user (user, 2026-12-22).

## C. IMAGE GENERATION

### THE MAPPER STAGE

C0a. The mapper stage is one call, `keep_test.map_pose(name)`, and it is the first thing a way does to a picture: once,
  before the first job, never inside a job, never twice for one picture. It hands her picture to
  `FreedomPoseMap().map_pose` at the long side 1536 and keeps seven things from the answer - `notice`, `pose.crotch`,
  `pose.facing`, the words, the skeleton, the clothes mask and the keep mask - plus her depth map when one lies beside
  her points file. No AI runs it: the pose finder, the clothing model and her own alpha outline are its only readers,
  and every place it writes is measured from those. It feeds two things into the job and only two: the control image and
  the prompt. It decides nothing about the job - strength, window, change area and pass order belong to the way.
C0b. It measures: the far eye (nearest her face's edge), the nose against her mouth's middle, the arm with no sure
  shoulder (the hidden one), the side her waist bends in, the side her hip and buttock edge bulge, and whether two legs
  show. It sets out the body places from her outline: neck, both shoulders, both hips, both knees, both ankles, the shown
  arm along her sleeve, the hidden arm's elbow and wrist behind her back, and her face dots.
C0c. Facing: from her two shoes. When both pointed ends face the bottom edge and taper, the body is turned away; without
  feet, a nose off the face's middle is a three-quarter turn, eye distance against face height below SIDE_FACE 0.16 is
  side-on, and eye distance at or above FRONT_FACE 0.34 is front. TURN_SLIGHT for a nose off the middle is 0.10 of the
  eye distance. A body turned away gets her own back's outline under the bones and her face dots moved 0.28 face widths
  to the turned side; her mound counts as out of view.
C0d. The clothes mask comes from the clothing model's cloth parts (4, 5, 6, 7, 8, 17) plus white or blue-grey socks and
  shoes, inside her outline, her head and hair cut off. All masks, the control image and the copies of her picture keep
  the picture's own shape at the long side 1536.
C0e. When the pose finder's own person finder sees nobody, it is given her outline's box. When it still finds nobody,
  the mapper still writes the facing, the clothes mask and the words, and the body places come from her outline alone.

### THE NOTICE STAGE

C0f. Every item the mapper looks for has three states: **seen**, **not seen**, and **not read**. Silence is not
  neutral: with no pose words the model falls back to the front view, so a quiet item is read as "nothing to say".
C0g. The list is every item of C13 and C14 in concrete form — the body parts, the accessories, her crotch point, her hip
  line and her mound — whether or not a detector exists for it yet. An item with no detector is "not read", never absent
  from the list.
C0h. Each item has two pieces of code: a detector, which says seen, not seen or not read for it in the copy-from picture,
  and a builder, which turns that answer into what the job needs — the pose sentence, the place on the skeleton, a cue on
  the control image, or a mask. Not seeing an item is built for too ("her arms cannot be read", no arm place, no arm
  sentence).
C0i. "Not read" is written into the pose record and said in the prompt, naming the part in plain words ("her arms
  cannot be read from this picture"). It is never left blank.
C0j. A check reads the picture's own scan (the notice of the picture being checked: the copy-from picture for the job,
  the generated picture for the checks). What it says owns presence in both directions: a **seen** item is measured and
  can fail; a **not seen** item is said on its own line as "not in view" with its reason and passes; a **not read** item
  is said as "not read" with its reason and passes. A hidden part is never failed for being absent. The scan is written
  at the top of the check record and kept with the picture, so the answer survives the run.

**The pictures**
C1. Image generation is what Qwen does in its 25 passes (user, 2026-11-30). Qwen generates the whole picture in
  everything: the Group 12 templates, the copy to/from test and the 10-run test (user, 2026-12-02, Q253 = 2: "Lets
  remove the stencil everything, the group 12 templates, the copy to/from test, this 10 test"). Qwen-Image 2.1, an image generator, with its
  nude add-on (a LoRA - a small file that adjusts what the generator has learned - `f23gg/NSFW-LORA-Qwen-Image-2.1`,
  switched on by its trigger word `nsfw_qwen_lora`) (Q195 = 1) generates the image at guidance (cfg) 2.5. Guidance is
  how strongly the "want" and "don't want" words steer the image; at cfg 1 the "don't want" words are switched off
  (user, 2026-11-30: "Cfg should be 2.5 in the rulebook"). Whenever the words point at a place in the picture - any
  part of her, her hair, what she wears or holds, or anything else in the picture - Qwen is also shown that place with
  circles, Qwen-Image 2.1's own circle-guided editing, wherever it is appropriate, in every job and test (user,
  2026-12-04: "Incorporate the qwen full circle guidance into my rule book; not just this test or for specific body
  parts; but for whenever its appropriate").
C2. Bodies smooth and slightly fantasy-real, not gritty or flawed, not shiny ("too real, too flawed";
  "Middle column body is too realistic and flawed, not smooth and slight fantasy realistic"; 2026-11-27: "no fantasy
  smooth skin, no neck, too shiney").
C3. Each woman her own size.
C4. Qwen generates her hands as part of her full body, 1.10 times their old size (the bigger hands made after Sayori's
  "baby hands", Q179, Q180), never like a child's; fingers never cut, hollowed or faded (Q204 = 1; user, 2026-11-28:
  "Qwen must try to generate her hands, but at 1.10%, as its full body image generation").

**Carried in from the earlier sets** (the copy-from pictures are meant to hold these already; not yet proved for every copy-from
  picture - Claude's Fashion Nude Playbook, section 11):
C5. The smooth look and the expressions (eyes, mouth, nose) matter most (user, 2026-11-20).
C6. Each woman's eyes are her own colour.
C7. Monika's playful-frown photo: both hands behind her back (Q186); both loops of Monika's hair bow present.
C8. No picture has a sleeve or arm ending with no hand.

### EACH WOMAN'S SPECS

Each woman's specs, and every future change to them, are kept here in this rulebook (user, 2026-11-27: "These specs
and future updates must go in the user rulebook"). The measurements the user ordered (Natsuki's head, rule C11) are
the user's and are kept here (rule A9, Q240 = 1). The numbers Claude measured or chose to make and check them (skin
colour target, nipple height, colour and place, pubic-hair limits, the wig numbers) are Claude's, and since 2026-12-07
they rest here too, each under its own woman, at the user's word ("All the specs need to rest in the rulebook"); Claude
may change them while working and writes each change here and in the day log.
Each woman's hair colour is her character's official hair colour, the same for her head hair and her pubic hair, with
her official hairstyle and signature accessory (user's paste 1, 2026-11-28, "Character Hair Colors"). Each woman's
height and build are her character's concept height and canon build and physical details (user's paste 2, 2026-11-28,
"Concept Heights & Canon Build Descriptions"). Each woman's eye colour is the user's paste 3 (2026-11-28). Qwen's words
name every colour in words, never as a hex code, and point to her copy-from picture as the reference for her colours
(user, 2026-12-03: "Qwen prompt should point to the copy-from image for color reference"; "no hex codes"). The three
pastes are the user's own specs and are kept here, word for word as the user last set them, and nowhere in Claude's playbook (user, 2026-12-02:
"I brought these in, so they are my specs").

C9. Monika
    - Concept height: 5'3" (160 cm)
    - Canon build & physical details: Described in-game as having an athletic, fit, and well-proportioned build.
    - Breasts: medium
    - Official hair color, head and pubic: Coral brown
    - Hairstyle: long hair tied into a high ponytail
    - Accessories: a large white ribbon with both of its loops, tied at the base of her ponytail, at the back top of
      her head
    - Head hair: as it is in her copy-from picture (rule B1)
    - Eyes: Emerald Green
    - Skin colour target: 214, 172, 150 (RGB)
    - Nipple: height 0.33 face heights; colour 0.93, 0.82, 0.78 of the skin round it; usual place 0.78 across and 0.29
      down (hip-frame shares)
    - Pubic hair: strand limit 1.0; patch at most 0.24 hip widths squared; colour spread at most 12
C10. Sayori
    - Concept height: 5'2" (157 cm)
    - Canon build & physical details: Average-to-petite frame; the game notes her school blazer no longer buttons
      properly because her chest grew slightly.
    - Breasts: a little fuller than small, as her chest grew slightly (Q241 = 2, 2026-12-02)
    - Official hair color, head and pubic: Coral pink
    - Hairstyle: short, messy bob
    - Accessories: a large red bow at the top of her head, picture right; the uniform thin dark red ribbon, tied in a
      small bow at the front of her throat, its two short ends hanging onto her upper chest
    - Head hair: as it is in her copy-from picture (rule B1)
    - Eyes: sky blue
    - Skin colour target: 213, 162, 138 (RGB)
    - Nipple: height 0.29 face heights; colour 0.95, 0.87, 0.83 of the skin round it; usual place 0.60 across and 0.28
      down
    - Pubic hair: strand limit 1.0; patch at most 0.24 hip widths squared; colour spread at most 12
C11. Natsuki
    - Concept height: 4'11" (149 cm)
    - Canon build & physical details: The shortest member with a very petite, thin build
    - Breasts: small, clearly shaped, not flat
    - Official hair color, head and pubic: Pastel pink
    - Hairstyle: a short bob that ends at her chin; one small pigtail at the top of her head on the picture right,
      whose two ends hang down; on the picture left the two ends of a red ribbon hang beside her head. (The user,
      2026-12-02, about where paste 1, "Shoulder-length hair with two small pigtails and red ribbons", and her
      copy-from pictures differ: "keep which ever matches the attached sprite sheet", `REPO_ddlc\Natsuki_Grin.png`)
    - Accessories: at the top of her pigtail, picture right, the red ribbon tying it, its two ends hanging down; on the
      picture left the two ends of a second red ribbon, hanging beside her head; on her fringe, picture left, 0.08 from
      the middle of her eyes and 0.33 above them, a red hair clip of two crossed bars
    - Head hair: as it is in her copy-from picture (rule B1), with the decided head
      shape (the left-of-head fix and hair 0.80) and her pigtail as in her hairstyle above
    - Eyes: pink; 3.5% of her face height lower than in her copy-from picture, her eyebrows where they are
    - Extra: her own check (rule E16)
    - Skin colour target: 224, 178, 165 (RGB)
    - Nipple: height 0.30 face heights; colour 0.95, 0.86, 0.85 of the skin round it; usual place 0.66 across and 0.29
      down
    - Pubic hair: strand limit 1.2; patch at most 0.24 hip widths squared; colour spread at most 12
    - Wig check numbers (rule E16): refused past 15% of her face width beyond her cheekbone, trimmed back to 8% first
    - Her head, measured on her 78 front-facing copy-from pictures (user, 2026-11-30 and 2026-12-01: "take complete
      measurements of Natsuki's facial features and colors ... her hairstyle and accessories"; "These are part of her
      physical appearance"). Lengths are shares of her face width, the middle value with the smallest and largest;
      "picture left" and "picture right" are the sides as the picture shows them.
      - Face: eye spacing (centre to centre) 0.47 (0.40 - 0.50); eyes to chin 0.46 (0.35 - 0.49); nose tip below the
        eyes 0.30 (0.25 - 0.35); mouth below the eyes 0.49 (0.37 - 0.57); mouth width 0.30 (0.25 - 0.45)
      - Eyebrows: picture-left brow 0.09 above the eye line (0.02 - 0.14), 0.23 long (0.16 - 0.34), slanting -5 degrees
        (outer end lower; -17 to 12), 78% showing below her fringe; picture-right brow 0.16 above the eye line
        (0.07 - 0.23), 0.36 long (0.24 - 0.41), slanting +6 degrees (outer end higher; -3 to 28), all of it showing;
        0.19 apart (0.12 - 0.22); colour 135, 98, 89 and 136, 98, 90
      - Colours: eyes (iris) 144, 94, 95; cheek skin 230, 172, 160; lips 189, 114, 113; head hair 202, 149, 156
      - Hair: top 0.95 above the eyes (0.85 - 1.19); bottom 0.23 below the chin (0.08 - 0.57); past her face 0.14 on
        the picture left (0.10 - 0.41) and 0.50 on the picture right, with her pigtail (0.36 - 0.59); 1.66 wide
        (1.55 - 1.78)
      - Pigtail (picture right): 0.38 wide (0.03 - 0.46), 1.24 tall (0.13 - 1.48), its top 0.79 above the eyes
        (0.47 - 1.04), 0.34 face widths squared, reaching 0.37 past her head's own hair (one copy-from picture,
        relaxed__embarrassed, shows two small pigtails)
      - Hair clip: on her fringe, 0.08 to the picture left of her eyes' middle and 0.33 above the eyes; two thin crossed
        bars meeting at 75 degrees (38 - 85), 0.29 wide and 0.26 tall, filling 29% of its box; red 147, 30, 48
      - Ribbon: at the top of her pigtail, 0.81 to the picture right of her eyes' middle and 0.53 above the eyes,
        0.018 face widths squared; red 147, 40, 55
C12. Yuri
    - Concept height: 5'5" (165 cm)
    - Canon build & physical details: The tallest and most curvaceous of the group, with a mature, slender frame and
      long limbs.
    - Breasts: large, not extra large
    - Official hair color, head and pubic: Dark purple (indigo)
    - Hairstyle: very long, straight hair
    - Accessories: two small hair clips, one on each side of her front hair above the temples
    - Head hair: as it is in her copy-from picture (rule B1)
    - Eyes: Violet
    - Skin colour target: 230, 198, 188 (RGB)
    - Nipple: height 0.24 face heights; colour 0.87, 0.78, 0.74 of the skin round it; usual place 0.92 across and 0.21
      down
    - Pubic hair: strand limit 1.0; patch at most 0.24 hip widths squared; colour spread at most 12

Summary:

| | Monika | Sayori | Natsuki | Yuri |
|---|---|---|---|---|
| Concept height (paste 2) | 5'3" (160 cm) | 5'2" (157 cm) | 4'11" (149 cm) | 5'5" (165 cm) |
| Canon build & physical details (paste 2) | Described in-game as having an athletic, fit, and well-proportioned build. | Average-to-petite frame; the game notes her school blazer no longer buttons properly because her chest grew slightly. | The shortest member with a very petite, thin build | The tallest and most curvaceous of the group, with a mature, slender frame and long limbs. |
| Breasts | medium | a little fuller than small (her chest grew slightly) | small, clearly shaped, not flat | large, not extra large |
| Official hair color, head and pubic (paste 1) | Coral brown | Coral pink | Pastel pink | Dark purple (indigo) |
| Hairstyle (paste 1) | Long hair tied into a high ponytail | Short, messy bob | a short bob that ends at her chin; one small pigtail, top of her head, picture right; a second red ribbon's ends hanging on the picture left | Very long, straight hair |
| Accessories | a large white ribbon, both loops | a large red bow; the uniform's thin dark red ribbon at her throat | the pigtail's red ribbon; the second red ribbon; a red clip of two crossed bars on her fringe, picture left (as `Natsuki_Grin.png`) | two small hair clips, one on each side |
| Head hair | as in her copy-from picture | as in her copy-from picture | as in her copy-from picture, with the decided head shape (the left-of-head fix and hair 0.80) and her pigtail and red ribbons as in her hairstyle | as in her copy-from picture |
| Eyes (paste 3) | Emerald Green | sky blue | pink; 3.5% of her face height lower than in her copy-from picture, eyebrows where they are | Violet |
| Extra | - | - | her own check (rule E16) | - |
| Face, measured (face widths) | - | - | eyes 0.47 apart, eyes to chin 0.46, nose 0.30 and mouth 0.49 below the eyes, mouth 0.30 wide | - |
| Eyebrows, measured | - | - | 0.09 / 0.16 above the eyes (picture left / right), 0.23 / 0.36 long, -5 / +6 degrees, 0.19 apart, colour 135, 98, 89 | - |
| Colours, measured | - | - | eyes 144, 94, 95; cheeks 230, 172, 160; lips 189, 114, 113; hair 202, 149, 156 | - |
| Hair and pigtail, measured | - | - | top 0.95 above the eyes, 0.23 below the chin, 1.66 wide; pigtail (picture right) 0.38 wide, 1.24 tall, top 0.79 above the eyes | - |
| Clip and ribbon, measured | - | - | red clip 147, 30, 48 of two thin crossed bars (75 degrees) on her fringe, picture left; red ribbon 147, 40, 55 at the top of her pigtail | - |
| Skin colour target | 214, 172, 150 | 213, 162, 138 | 224, 178, 165 | 230, 198, 188 |
| Nipple height (face heights) | 0.33 | 0.29 | 0.30 | 0.24 |
| Nipple colour (of the skin round it) | 0.93, 0.82, 0.78 | 0.95, 0.87, 0.83 | 0.95, 0.86, 0.85 | 0.87, 0.78, 0.74 |
| Nipple usual place (across, down) | 0.78, 0.29 | 0.60, 0.28 | 0.66, 0.29 | 0.92, 0.21 |
| Pubic hair strand limit | 1.0 | 1.0 | 1.2 | 1.0 |
| Pubic patch / colour spread | 0.24 hip widths squared / 12 | the same | the same | the same |
| Wig check (rule E16) | - | - | refused past 15% of her face width, trimmed to 8% first | - |

C13. The prompt text names her pose plainly and in the same words the pose reading measured (rule B9). There ARE poses
  other than the front, and plenty of them: standing front, three-quarter left and right, side left and right, back,
  body turned away with the head turned back over the shoulder, bending forward at the waist, arching her back,
  leaning, hands behind her back, arms crossed, hands clasped in front, one arm hidden behind her body, hands on her
  hips, reaching up, reaching down, one leg crossed in front of the other, one knee bent, standing on tiptoe, sitting,
  crouching, kneeling, lying on her side, on her front or on her back, looking back over her shoulder, head turned
  away, chin down, chin up, a side glance, hair across her face, a hand over her face, and a picture that crops her at
  the waist or at the thighs. Looking at her from behind, from the side, from above and from below are poses too. In
  every one of them some front parts are hidden. That hiding has to be factored into the naming, part by part.
C14. The same prompt text says what is hidden and what shows: the side of the turn, the far eye, where the nose
  points, the waist's bend side, the hip and buttock edge side, both knees, and her mouth kept as in picture 1. The
  arm is said joint by joint, shoulder, elbow, wrist and hand on both sides, in its own step 2f (user, 2026-12-11
  and 12: the body step takes no arm at all); the far side's joints follow C15 and are hidden, never "not read". On the turned-away breast only the outer curve shows and the nipple's outline sits on that curve;
  the breast that faces the picture front carries the nipple. It also says "completely naked" and names no garment that
  stays.
C15. When she does not face the picture front, the far side of her follows the turn. What counts as hidden follows the
  turn, not her name: at a three-quarter turn the far eye, the far ear, the far shoulder, the far arm, the far hand and
  the far breast are hidden or show as an edge only; at a side turn the whole far side is hidden and one breast shows as
  a silhouette; from behind her face is hidden or turned back over her shoulder, both breasts show as edges or not at
  all, and her mound is out of view. The far nipple is never painted on the front of a turned-away breast: at a
  three-quarter turn it is a line on the outer curve, at a side turn it is not seen, and from behind no nipple is painted
  on a breast that shows no edge. A picture cropped below her hips has her mound out of view too. The prompt text says
  each of those as hidden or out of view, nothing on the far side is painted as if she faced the front, and a part this
  rule hides is never a fault for being missing.

---

## D. IMAGE PROCESSING

---

## E. IMAGE CHECKS AND REPAIRS

E1. The generated image is brought back to her size (user, 2026-11-30).
E2. The generated image is cut out (user, 2026-11-30).
E3. The image's faults are checked and repaired, or the image is generated again (rules E4 and E11 to E18).

**How the work is done**
E4. Repair first; make a picture again only when a repair cannot take the fault away (user, 2026-11-25 and 2026-11-26:
  "Try repairs first before regeneration"; "Pubic repairs can be repainted instead of doing a complete picture
  regeneration"). Her nipples are the same in every picture of her, at any angle, and a nipple that is missing, too
  tall, too short or off her colour is made hers by a repair, never by making the picture again.
E5. Every fault the tests show is fixed and tested again before the recipe is called done (2026-11-24: "make sure all
  errors and faults are repaired or fixed").
E6. Test widely; read the manual or the web instead of guessing (2026-11-24; /jacob-do-not).
E7. The box 13b note lists exactly which faults are repaired and which are made again, and the scripts mirror it
  (2026-11-25: "your scripts need to mirror"). The nipple fault — missing, too tall, too short, off her colour — is
  listed among the repairs.

**What every picture must be**
E8. No leftover clothes — socks and shoes are clothes too; the back of a body is told from its front; her pubic hair
  hangs off her crotch point.
  - The patch stays between her hips and below her hip line, no higher than one hip width above the crotch point.
  - Anything outside that box is in the wrong place. Where her crotch point is not in the picture, no hair is drawn.
  - The box's width and depth are a **range to be built** by the up-to-50 runs and kept as numbers once they hold, not
    fixed here.
E9. Every pubic patch is checked, against her own strand limit from EACH WOMAN'S SPECS. A patch over her limit is
  trimmed back to it by repainting only her groin (E17), and her patch keeps one even colour of her own hair colour.

**The tests**
Generic checks run on every woman. Each woman also has one check of her own, which holds every check specific to her
(user, 2026-12-03: "There are generic checks, and then there should be one specific to each woman; that woman specific
check will have multiple checks, specific to that woman, inside that woman specific check").
E11. A groin check: her groin is the same in every picture of her (Q195 = 1: "also add a check for the groin area. It was
  not consistent either").
E11a. In a test or run without repair, a missing nipple is solved before the save — by the prompt, by the order of the
  passes, or by the code that aims the chest and nipple search. The check only reports it.
E12. Jaw checks and repairs run "in all STEP 12 templates" (user, 2026-11-25).
E13. One skin tone from face to body; no seams at neck or wrists.
E14. Hand pose and quality are tested, and a failed hand is repaired or regenerated by a set process (Q204 = 1; user,
  2026-11-28: "In the test section hand pose and quality will be tested and can be repaired or painted according to a
  process").
E15. Head and face consistency, for all four women: her head shape, forehead shape and face are the same in every
  picture of her (user, 2026-11-20: "check forehead shaped consistency as well"; 2026-11-28: "The head and face
  consistency scan should be, of course for all women not just Natsuki so that should be its own test").
E16. Natsuki's own check, holding the checks specific to her:
  - a wig check: her left side hair falls like real hair and does not stand out past her face like a wig (user,
    2026-11-26: "it doesn have to portrude out left past the face if it looks not life like"; 2026-11-28: "the wig check
    is a test that I asked for");
  - her eyebrows in their place, her red hair clip of two crossed bars on her fringe, and her pigtail with its red
    ribbon, each there and hers in every picture of her (user, 2026-12-01: "These are part of her physical
    appearance"; "The check script for these three items for Natsuki must land in section E checks and repair of my
    rulebook and your playbook").
E17. A pubic hair check: her patch is trimmed and is one even colour of her own hair colour (rule E9); a patch that fails
  is repaired by repainting only her groin (Q212 = 1, 2026-11-28; rule E4).
E18. An eyebrow check, for all four women: her eyebrow colour in the copy-from picture falls into one of three ranges
  (light, mid, dark), and her eyebrow colour in the copy-to picture must fall within that same range, or the picture is
  refused (user, 2026-12-03: "Eyebrow check is for all four women"; "An eyebrow color from the copy-from image SHOULD
  fall into ONE of the three ranges. The copy-to eyebrow color MUST fall WITHIN that same range, or be refused. For all
  four women.").
E19. A grain check runs on every image, in every run and every test: character photos, scenes, menu pictures and poem
  stickers (user, 2026-12-03: "that grain check is supposed to be in all character tests, all tests ... all images scenes
  stickers, menu all images, all images for the grain check").

