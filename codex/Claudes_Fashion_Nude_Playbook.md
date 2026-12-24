# DDLC no-clothes set: Claude's Fashion Nude Playbook

This is Claude's recipe book for the no-clothes ("nude") DDLC set: every word the model is given, every setting,
every repair and check in the order it runs. Each woman's specs are in the rulebook, "EACH WOMAN'S SPECS" (under "C. IMAGE GENERATION"). It describes what the code and the
workflow do **now**. Day-to-day history (what was tried, what failed, who said what when) lives in the day logs
(`logs/session_<date>_full_record.md`), never here. It follows the user's rules in
`codex/Fashion_Nude_Rulebook.md`, which take priority: if the two disagree, the rulebook wins, and Claude
tells the user.

---

## The law of these books

The law (when the books are read, how they are changed, what updates this playbook in the same step) is in Fashion Nude
Rulebook, "A. BOOK ADMIN RULES".

---

## 1. What it makes and where

1. **What:** every DDLC picture of the four women (adult college students: Monika, Sayori, Natsuki, Yuri) with no
  clothes, made from the copy-from pictures. Qwen generates the whole picture from the copy-from picture and the words
  (section 5). The words ask it to keep her face, expression, head hair, pose, the room and the framing, and to give her
  a body without clothes, her hands included, as large as in her copy-from picture.
2. **From:** the copy-from folder, box 13d's copy from (a picture or folder from anywhere; Fashion Nude Rulebook rule B1); so far `F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_fashion_fall` (398 square character photos 960 x 960,
  35 scenes 1280 x 720, 9 tall menu pictures 602 x 1080: the sizes of Fashion Nude Rulebook rule B8). Every picture in
  the set comes out at its copy-from picture's size. Where her head and body sit in it is where Qwen generates them: nothing
  holds her to the copy-from picture's pixel position (Fashion Nude Rulebook rule B8 asks for the same spot in every picture;
  section 11, item 25).
3. **To:** `F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_fashion_nude`, each picture under the copy-from picture's exact
  folder and file name (Fashion Nude Rulebook, "B. PROJECT SET"). A picture already there is never made again or written over; to remake one, take it out first. The
  full set is not made yet: the short test is made again first (Fashion Nude Rulebook, "B. PROJECT SET").
4. **How it runs:** workflow `Freedom_SDXL_v05`, Group 13 "Copy-from-to Illustrations", with box 2a on
  `copy_from_to_illustrations` (every other group is then greyed out). **One press of Run makes the whole set**
  (Fashion Nude Rulebook, "B. PROJECT SET"): the page counts the pictures left and queues one job each plus
  10% spare jobs (at least 2) for tries. Each picture is tried at most once per Run press; one that is refused and
  not yet tried 3 times is left for the next press. The batch box's "every picture in the copy from folder" switch
  is on; off, it makes only the 15-picture short test. The copy from folder may be the whole set (every folder
  inside it is used) or one folder by itself (monika, natsuki, sayori, yuri, scenes or menu); with a **copy from photo**
  picked (Set Copy From Photo; it must lie in one of those folders), only that one photo is made (user, 2026-11-30:
  "I need to be able to pick a photo or indicate a folder and subfolders"; `sansclothes.resolve_photo`, `root_and_subs`).
5. **Made without any AI:** the person presses Run in ComfyUI; nothing needs Claude (Fashion Nude Rulebook, "B. PROJECT SET").

## 2. The machinery (workflow Group 13)

| Part | Box | Setting |
|---|---|---|
| Image generator (C) | box 13m UNETLoader | `qwen_image_2.1_int8_convrot.safetensors` (Qwen-Image 2.1) |
| Nude add-on | box 13n LoraLoaderModelOnly | `qwen_image_2.1\NSFW_Qwen_Lora_qwen_image_2.1.safetensors` (f23gg), strength 1.0; trigger word `nsfw_qwen_lora` starts the ending words |
| Word reader | box 13p CLIPLoader | `qwen3vl_8b_int8_convrot.safetensors`, type qwen_image |
| VAE | box 13q | `qwen_image_2.1_vae_bf16.safetensors` |
| C. Image generation | box 13t KSampler | 25 passes (steps), cfg 2.5 (the user's: Fashion Nude Rulebook rule C1), euler, simple, denoise 1 |
| The canvas (no stencil) | box 13r FreedomClothesMask | answers with an empty canvas of the picture's size and with the whole picture as its area, whatever its settings say; the clothing model is not asked (Fashion Nude Rulebook rule C1; section 5) |
| Batch | box 13d Batch folders | for the set: working size 2048 (the maker's sizes), body card on, repaint "everything below her face" or "all of her" (the two run the same; section 5); v05 is saved with the words-only test's settings instead (switch on, body card off, size 1536; section 9, item 5); copy from folder (whole set or one folder) or one copy from photo |
| Repair generator | box 13u save box inputs `repair_model` (from box 13o) and `repair_clip` (from box 13p) | the same painter and settings can repaint a small place before a picture is made again (`sansclothes.repaint_spot`); no check uses it at present (section 11, item 13) |
| Words | box 13f New fashion words | section 3. The box is the user's: Run uses whatever is typed there. Claude's `set_v05_words.py` writes this book's words into it; before running it Claude checks the box still holds the book's words, and stops and asks if the user has changed them |

### THE MAPPER STAGE (rulebook rules C0a-C0e)

The stage runs once per picture, before every job, from `keep_test.map_pose()` calling
`custom_nodes/freedom_pose_map/nodes.py` in the harness. Nothing re-runs it inside a job; a job only receives its
files.

| What it does | How |
|---|---|
| Pose finder | DWPose on the flattened picture; its own person finder given her outline box first when it sees nobody |
| Face points to turn | far eye = the eye nearest her face outline; nose against her mouth middle |
| Arms | a side with no sure shoulder is the hidden side; the shown arm's elbow and wrist on her sleeve at hip height |
| Waist, hip | her hair-free outline: the narrowest row 0.56-0.68 of her height is the waist, its smaller side the bend; the widest 0.68-0.82 is the hip edge |
| Facing | two shoes whose pointed ends taper at the bottom edge = the body is turned away; else nose off the middle = three-quarter; eye distance over face height below 0.16 = side, at or above 0.34 = front; TURN_SLIGHT 0.10 |
| Back view | her own back silhouette behind the bones, face dots shifted 0.28 face widths to the turned side; the notice says the far side, both breasts and the mound are not seen |
| Skeleton | face from the map, neck under the chin, shoulders 0.5 face heights down, hips at 0.68, knees 0.55 and ankles 0.98 of the way to her feet, the hidden arm's elbow and wrist inside the hip line |
| Clothes | clothing model parts 4, 5, 6, 7, 8, 17 plus white/blue-grey sock pixels, inside her outline, her head cut; grown 0.02 variant |
| Words | `words()`: the back sentence, the turn, her arm on both sides joint by joint (shoulder, elbow, wrist, hand), as its own step 2f; the far side's joints hidden by C15, never "not read", a bent-arm sentence when the wrists are sure and high, the waist and hip sides, the legs, the far nipple on the curve only at a three-quarter turn, both breasts edge-only or absent from behind, the mound "not in view" |
| Sizes | all output at the picture's own shape, long side 1536, rounded to 8 |

Outputs: `skeleton` (IMAGE), `clothes` (MASK), `keep` (MASK), `pose_words` (STRING), `pose_json` (STRING). In the
harness they land in the `POSE` dict; the job writes them into `9602` (control image), `9520` (mask) and `9563`
(prompt text).

Known weak spots, from the Yuri runs: the pose finder returns no wrists on bent arms, so those sentences drop out; the
shoe rule needs both feet and the bottom edge; the depth map for the depth ways is made separately, once, through
ComfyUI's `DepthAnythingV2Preprocessor`.

### THE NOTICE STAGE (rulebook rules C0f-C0j)

Three states per item: seen, not seen, not read. Silence reads as "nothing to say", and with no pose words the model
falls back to the front, so every unread item must be spoken. The list is every C13/C14 item in concrete form, whether
or not a detector exists yet.

Each item has two pieces of code: a **detector** (seen / not seen / not read, in the copy-from picture) and a
**builder** (the sentence, the skeleton place, the control cue or the mask that answer feeds). Not seen is built for as
well.

| State | Detector | Builder |
|---|---|---|
| seen | the part, its side and value | its sentence, its place on the skeleton, its cue, its mask |
| not seen | "not in the picture" | no sentence for the part, no place, and the words say it is not there |
| not read | "cannot be read from this picture", in the record and the words | the sentence "cannot be read", no place invented |

The state is **presence**, for the job and for the checks. The creator gets both directions for every item, before the
job: a seen item is said where it shows, a not seen item is said hidden or out of view and gets no place, a not read
item says it cannot be read and gets no invented place. The checks pass the same two states on their own lines (not in
view / not read); only a seen item can fail. The job and the checks call the same `notice_for()`; `keep_test` rewrites
no check line afterwards. The FROM's scan and the TO's own scan both sit at the top of the try card (rulebook B11b).

Where this bites today: the pose finder returns no wrists on bent arms (the arm is still said hidden); a crop below the
hips hides the mound; an unread far breast or mouth is said as unread. Sitting and lying are rough.

### The pose recipes upto50a, upto50b, upto50c (generic; the rule is Fashion Nude Rulebook B9-B11a)

The three are generic recipes: no woman is named in them. Her words and every one of her numbers come from the
rulebook's "EACH WOMAN'S SPECS"; the copy-from picture is whichever picture is being made. Each version keeps every step of
the one before and improves it. Each version's **Needs** line (rulebook B9–B11) names the code it assumes; every result
carries a **code stamp** (`code_stamp()`: the harness, the node and `sansclothes`, fingerprinted), so no picture can be
mistaken for one made by other code.

**upto50a** - the base. Seed 20261124 (the picture the user likes), size: the picture's long side 1536.

| Step | Setting |
|---|---|
| 1. Pose reading | `feature_points_test.pose_reading`: far eye (nearest the face's edge), nose against the mouth, the arm with no sure shoulder (hidden), the waist's bend side, the hip/buttock edge side, legs from the front |
| 2. Skeleton | `pose_points` + `draw_skeleton`: face from the map, neck/shoulders/hips/knees/ankles from the outline, the shown arm along the sleeve, the hidden arm's elbow and wrist behind her back; drawn on plain grey, no clothes and no boxes |
| 3. Pose condition | ModelPatchLoader `Qwen-Image-2.1-Fun-Controlnet-Union-ComfyUI.safetensors` -> QwenImageDiffsynthControlnet(model, patch, vae, image=skeleton, **strength 0.8**, whole run) before the sampler |
| 4. Change area | none; plain VAEEncode of picture 1, denoise 1 |
| 5. Picture 2 | the picture with a red ellipse round each garment |
| 6. Words | the section 3 words plus the section 3.2 pose sentences, with her own values from the rulebook's specs |
| 7. Sampler | 25 passes, cfg 2.5, euler, simple, denoise 1 |
| 8. Detail pass | a second job on the result: control 0.6, whole run, mask = her breast band (from the eyes' gap), the breast, nipple and pubic sentences only |
| 9. Nothing else | no repair, no copy/cut/paste; words-only switch on; wig check paused; checks measure only |

Why the numbers: 0.8 holds the turn without the plain-grey skeleton pulling clothes back (1.0 does); the whole-run window
keeps her place; the detail pass at 0.6 paints detail after the pose is set. Trail: `keep_history.md`.

**upto50b improves upto50a**: the detail pass mask adds her pubic place (0.30 hip widths each side of the hip-line middle,
0.16 above to 0.24 below) and her head box (0.15 face widths past the face, 0.10/0.15 top and bottom, blurred); the words
add the pubic sentence in her own hair colour and the kept-mouth sentence.

**upto50c improves upto50b**: (1) the check stage of rulebook B11a runs on every picture first - pose class, the scan's
states (a hidden part passes, a seen one is measured), brow strip with the darkest fifth as last resort, groin zone
that says "looked, none", outline-built hips, shoulders and head place, outline box to the pose finder, skin-built face
as the last face resort, no AI; (2) painting keeps the picture's own shape, long side 1536, never padded square; (3) the
detail pass names the far nipple on the silhouette as well as the front one. **The try card** (rulebook B11b) is the
picture id, the FROM scan (must show / must hide / not read), the TO scan, all eleven check lines, the numbers and the
verdict. A part the FROM shows and the TO hides is flagged lost, and a part the FROM hides that the TO paints is
flagged painted-hidden; a try is perfect only when every check passes (or is not in view / not read), nothing is
lost, nothing hidden is painted, and the run stops at three perfect pictures.
`keep_test.checks()` writes the card; the sheet prints the perfect mark, the fault count, the lost parts and the TO
scan.

**upto50d improves upto50c**: the picture is not shown at all. The mapper's both-direction words and skeleton are the
whole instruction; the stages are numbered and the numbering is fixed: stage 1 is the FROM and anything before 2a and is lettered 1a onward; everything 2x is stage 2; everything 3x is stage 3; everything after is stage 4, lettered 4a onward. **A step's letters follow its place in the run**, so a step whose place moves is relettered everywhere its letters live — its program file, its title, its record label, its card name, its history strip and its coverage row — and a sweep that only asks whether those agree is not enough; it must compare them with the step list, and every letter in the step list must have a program behind it. The record rule - every step from 2d to 2k carries every earlier answer word for word and every earlier picture marking, starting with 2b's, and adds only its own - holds for every step and has no letter, because a rule is not a step and nothing runs at it (user, 2026-12-20). In code it is `carry.py` beside the steps: each step's block on the record holds the step before it's lines and marks unchanged, then its own; each card draws every earlier mark on her before its own and prints every earlier line, wrapped inside its panel; a step whose earlier step wrote nothing stops by name; `stage_keep_check.py` fails any pair whose next step does not start with the earlier step's lines and marks. **The step list lives in one place, `steps.md`**, and `carry.py` and the keep check read it from there and hold no copy of their own: a stage that `steps.md` does not list stops before it writes to the record or draws a card, and while a step program for an unlisted letter (`step02x.py`) sits beside the steps, no step runs at all and the stray file is named. A step is added to `steps.md` and the books first, with the user's permission, and only then given a program. 1a the FROM; stage 2, the reading: 2a measure the picture, answer photo or illustration, and queue one face, one body and one hand finder for that kind (anime finders for an illustration, the photo finders for a photo), 2b the face and the turn - **the head's direction is decided here**, from the face alone (the nose side, else the far eye the other way), and written down as 2b's own answer `turn side` with a state and its reason; every later step carries it, the words say it, the skeleton moves the face dots by it and stage 4 sends it like any other stage 2 answer, with no code of its own, **2c her hair** - found on her own picture by the colour her specs give, inside her outline; its colour, length, side, where it lies and its loose strands are recorded as 2c own answers, outlined on its card and written into the words of 3b and the paint of 4a, and no later step looks for hair again. **2c is coded exactly like every other stage-2 step** - the same carry of the earlier step, the same card shape with the carried block, the same carry.item_lines() for its own answers and carry.write() for the block - so a hair answer travels, prints and is checked like the eye, the arm or the hip answers. **3a to 3c take the hair only from 2c answers and the paint of 4a only from the words:** none of them reads the FROM for it, 2d the body below the shoulders 2d the body below the shoulders - the waist, the legs and the foot, and no hip, 2f both arms joint by joint, 2g the hips and thighs - their four items with the hip carried as two separate entries, a height and a width, each with a state of seen, hidden, not seen or not read, and their places and their checks - 2h the crotch, 2i the accessory items named from C12, 2j their places, 2k the posture, the relic lines and the assembled scan; stage 3 - 3a the skeleton, 3b the words, 3c her specs, with 3a, 3b and 3c each stating every part stage 2 tagged as not showing, in their own words, their own record lines and a MUST NOT BE PAINTED block on the card, no exceptions (B20); 3c acknowledges the set without forcing a spec line on a tagged part; 3b and 3c also acknowledge 3a's skeleton bones, drawn in 3a's places with the count, no rescan; her pose is written as four clauses only - head, shoulders, hips, feet - each built from the answers that own it, acknowledged as binding on the card and in the record, with no claim of a level or a spread nothing measured; a pair of points that collapses means one part is behind the other, and the words name the side instead of stretching the pair apart (B21); stage 4 - 4a the first pass, the feet pass, the output's own scan and the checks, 4b the mound's state, 4c the card and the verdict. The face is read first - the body finders take their crop seed and the waist and hip place from it, and the hand finders take every joint from the face and body reads before placing a hand; the face is read by the finder the picture asks for - an anime head and face finder on a drawing, a
photo face finder on a photo, with the head box kept when the face is turned away; the prompt is the frame, the pose words and her specs, and nothing of the picture; the latent is empty; the
skeleton holds at 0.35 over the early window 0.0-0.3, so Qwen paints over it instead of tracing the bones; cfg is 3.0,
steps 25, sampler euler, scheduler simple; a last pass with no control paints her feet only, under the sock band, with
the skeleton taken off it (two-pass, detail `socks`, detail strength 0.0, detail denoise 0.55, its words "Her socks and
shoes are gone: her bare heels are round and softly shaded, both feet fully in the picture, her toes down."); the
don't-want words name the clothes a picture-less job invents (socks, knee socks, shoes, school shoes, boots, a school
uniform, a ribbon, a collar, cuffs, a hem). Her frame says her whole body with space below her bare feet, and her specs'
narrow hips, small high buttocks and long limbs. Tries are upto50d01-50, restart at 01, first eight one lever each
against try 01 (try 2 strength 0.5 + window 0-0.35, 3 strength 0.6, 4 window 0-0.2, 5 strength 0.5 + window 0-0.25,
6 strength 0.25, 7 window 0-0.35, 8 the don't-want words removed), then seeds only; stop at three perfect or 50. Seed
follows the try number from 20261208 (try 01 = 20261209, plus one each). The output's own scan and checks 1-11 run on
every result and nothing is repaired or refused by them; the perfect mark needs no fault, no must-show part missing and
no hidden part painted.

**upto50e is the way now: her own picture is the hair's carrier, the hair is its own last reading step at 2k, and the letters after it move one place.** It began as a copy of upto50d on 2026-12-22 (the user's order) and is overwritten here (2026-12-23, the user's order) rather than added to: the picture is not shown at all. The mapper's both-direction words and skeleton are the
whole instruction; the stages are numbered and the numbering is fixed: stage 1 is the FROM and anything before 2a and is lettered 1a onward; everything 2x is stage 2; everything 3x is stage 3; everything after is stage 4, lettered 4a onward. **A step's letters follow its place in the run**, so a step whose place moves is relettered everywhere its letters live — its program file, its title, its record label, its card name, its history strip and its coverage row — and a sweep that only asks whether those agree is not enough; it must compare them with the step list, and every letter in the step list must have a program behind it. The record rule - every step from 2d to 2l carries every earlier answer word for word and every earlier picture marking, starting with 2b's, and adds only its own - holds for every step and has no letter, because a rule is not a step and nothing runs at it (user, 2026-12-20). In code it is `carry.py` beside the steps: each step's block on the record holds the step before it's lines and marks unchanged, then its own; each card draws every earlier mark on her before its own and prints every earlier line, wrapped inside its panel; a step whose earlier step wrote nothing stops by name; `stage_keep_check.py` fails any pair whose next step does not start with the earlier step's lines and marks. **The step list lives in one place, `steps.md`**, and `carry.py` and the keep check read it from there and hold no copy of their own: a stage that `steps.md` does not list stops before it writes to the record or draws a card, and while a step program for an unlisted letter (`step02x.py`) sits beside the steps, no step runs at all and the stray file is named. A step is added to `steps.md` and the books first, with the user's permission, and only then given a program. 1a the FROM; stage 2, the reading: 2a measure the picture, answer photo or illustration, and queue one face, one body and one hand finder for that kind (anime finders for an illustration, the photo finders for a photo), 2b the face and the turn - **the head's direction is decided here**, from the face alone (the nose side, else the far eye the other way), and written down as 2b's own answer `turn side` with a state and its reason; every later step carries it, the words say it, the skeleton moves the face dots by it and stage 4 sends it like any other stage 2 answer, with no code of its own, and it drops the far eye and the far ear here as its own answers, joint numbers and place kept on the answer, so no later step works them out,  2d the body below the shoulders 2d the body below the shoulders - the waist, the legs and the foot, and no hip, 2f both arms joint by joint, dropping the far arm's joints there as its own answers, a place and its joints each, 2e her heels and toes, the near and the far pair, the arm's own rules and the states, the ground or raised per part and the foot's pointing left as measured, the old foot rules kept there, 2g the hips and thighs - their four items with the hip carried as two separate entries, a height and a width, each with a state of seen, hidden, not seen or not read, and their places and their checks - 2h the crotch, 2i the accessory items named from C12, 2j their places, **2k her hair, the last reading step**, found on her own picture by the colour her specs give, inside her outline, and only by measurement - the colour bunches of her crown and the masses beside her head as seeds, her clothes, her face skin, her outline's outside and the 2j clip places as certain not-hair, a grabCut cut at 768, the paper's brightness and colour-band limits, the crown and strand rules, the specks and holes, the guided-filter matte - with its colour, length, side, four places, loose strands, spread and direction as its own answers, its outline and one line per mass on its card, and the soft and hard masks written beside the run; **2k is coded exactly like every other reading step**, the same carry, carried block, item_lines() and write(), and no later step looks for hair again - 3c says it and 4b paints it from her own picture, 2l the posture, the relic lines and the assembled scan; stage 3 - 3b the skeleton, 3c the words, 3d her specs, with 3b, 3c and 3d each stating every part stage 2 tagged as not showing, in their own words, their own record lines and a MUST NOT BE PAINTED block on the card, no exceptions (B20), and it draws the map from the drop answers it received: a dropped joint keeps no dot, no bone is drawn to it, and every drop stands in an OFF THE MAP block and its own record line; 3d acknowledges the set and every drop without forcing a spec line on a tagged part; 3c and 3d also acknowledge 3b's skeleton bones, drawn in 3b's places with the count, no rescan; her pose is written as four clauses only - head, shoulders, hips, feet - each built from the answers that own it, and every dropped joint gets one compensation sentence of its own, its place from that drop's answer then nothing of it coming past her outline, acknowledged as binding on the card and in the record, with no claim of a level or a spread nothing measured; a pair of points that collapses means one part is behind the other, and the words name the side instead of stretching the pair apart (B21); stage 4 - 4b the first pass, the feet pass, the output's own scan and the checks, handing the paint the map drawn from the record with every dropped joint left off and, beside it, her whole FROM picture in the reference slot with the words opening "Her hair is exactly as in image 1" and no mask and no hair-only pass, 4c the mound's state, 4d the card and the verdict. The face is read first - the body finders take their crop seed and the waist and hip place from it, and the hand finders take every joint from the face and body reads before placing a hand; the face is read by the finder the picture asks for - an anime head and face finder on a drawing, a
photo face finder on a photo, with the head box kept when the face is turned away; the prompt is the frame, the pose words and her specs, and nothing of the picture; the latent is empty; the
skeleton holds at 0.35 over the early window 0.0-0.3, so Qwen paints over it instead of tracing the bones; cfg is 3.0,
steps 25, sampler euler, scheduler simple, and no LoRA is loaded - the angle LoRA was uninstalled on 2026-12-22 and the map and the words carry the angle alone; a last pass with no control paints her feet only, under the sock band, with
the skeleton taken off it (two-pass, detail `socks`, detail strength 0.0, detail denoise 0.55, its words "Her socks and
shoes are gone: her bare heels are round and softly shaded, both feet fully in the picture, her toes down."); the
don't-want words name the clothes a picture-less job invents (socks, knee socks, shoes, school shoes, boots, a school
uniform, a ribbon, a collar, cuffs, a hem). Her frame says her whole body with space below her bare feet, and her specs'
narrow hips, small high buttocks and long limbs. Tries are upto50e01-50, restart at 01, first eight one lever each
against try 01 (try 2 strength 0.5 + window 0-0.35, 3 strength 0.6, 4 window 0-0.2, 5 strength 0.5 + window 0-0.25,
6 strength 0.25, 7 window 0-0.35, 8 the don't-want words removed), then seeds only; stop at three perfect or 50. Seed
follows the try number from 20261208 (try 01 = 20261209, plus one each). The output's own scan and checks 1-11 run on
every result and nothing is repaired or refused by them; the perfect mark needs no fault, no must-show part missing and
no hidden part painted.

The code side still runs NEW["upto50d"] in the harness until that tag is copied to upto50e.

**The pose is four clauses, not a paragraph.** 3a and 3b each write the head, shoulder, hip and foot clauses from their own answers (`pose_clauses()`), print them as a CLAUSES block and write them as their own record lines; the old fixed back-view paragraph keeps only what no clause covers (which way she faces, the bare back, the breasts, the pubic tuft). Neither step scans the FROM at that point. **The stick map takes her recorded places as they are** - no deltoid push, no stretch to her hips, no hip clamping; a collapsed shoulder pair is drawn collapsed, because in three dimensions one joint is behind the other (test 1). **A joint marked hidden, unseen or not seen comes off the map and keeps no dot**, and the words write one compensation for it - its place from an answer, then nothing of it comes past her outline (test 2). **A side view can be named**: a shoulder pair narrower than 0.6 of her hip width makes facing side, and the words open edge-on (test 4). **The angle LoRA qwen_image_2.1/multiple_angles_step1000.safetensors is loaded at 0.8 under the control patch with its trigger <mva> back-left quarter view** (test 3).

**Where 4a's four jobs live:** the harness `logs\ddlc_nude_redo\models\feature_points_test\keep_test.py` - the try
table `NEW` with `NEW["upto50d"]` (the picture-less tag, seed 20261210) and `UPTO50` (the settings block),
`upto50d01-50` with `LEVERS`, the negative list `NEG_D`, the feet words `FEET`, the driver `run()`, the job builder
`job()`, the second pass `second()`, the queueing `queue()`, the reading back `measure()` and the checks `checks()` (its
header: "The words-only checks 1-11 on a result; nothing is repaired or refused"), and the preparing `map_pose`,
`masks`, `skeleton`, `pubic_band`, `head_band`, `breast_band`, `sock_band`. The bigger older harness
`feature_points_test.py` holds the same four jobs in bigger form: `run()` 1325, `ways()` 1502, `measure()` 1463,
`words_only_checks()` 1755, `combo()` 1783, `check()` 1914. **4a's step program builds the job from the record and her
saved points and never runs `map_pose`:** the words come from 3b's file, the answers and the mound state from the record,
the skeleton and the bands from the saved points, and only the output is scanned.

No body part is ever found from clothing. The hip is two entries: a height, set from her two hip joints, and a width, which a skirt hides - on this FROM both joints land at rows 493 and 500, middle 496, and the width is hidden under the skirt. A hidden width is estimated, and the estimate runs from both body sources at once: the two hip joints widened by the trochanteric factor of 2.08, and her face width at one and three quarter times, the width being the middle of the two (98.6 and 92.5 pixels on this FROM, so 95.5), with both starting figures and the middle printed on the card so the sum can be read. The spread the joint factor allows, 84.5 to 118.2 pixels from its 0.401 and 0.561 bounds, prints as a note and never stops a width. The two hip points must both be sure; where one source is missing the other stands alone and the card says so; where both are missing the width is "not read" with its reason. The turn in 2b divides the result by its cosine, and past 45 degrees the width is not read. Her hip and buttock edge supplies only the side the widest point lies on and the band of rows where her outline is widest. The checks are: each hip above its own knee, the hip pair wider than the knee pair, and the middle of the hips inside her outline. The crotch is 2h's own and no other step names it. It is extrapolated out of the record alone - 2d's hip row, 2d's legs answer, 2g's two hip places and 2b's face width - on the two anatomy facts: the pubic bone stands level with the hip joints and the perineum sits one to four centimetres below that bone, taken at two and a half and scaled by her height and by her face width, the place across at her hips' middle, the working printed and the place checked inside her outline. It is refused with a tag instead of a number: "hidden" where her clothing covers that height, "unseen" where the hip row is not read, the legs give no gap, or she sits or lies; "seen" only where the legs part and the row is bare. The mound has no finder yet, so its state is "not seen" from behind or cropped and "not read" otherwise; where a mound row is ever read the drawer prefers it over the joint row, printing both and naming the mound's as used. **Every card and every record line carries every earlier answer:** a step prints all answers written before it, word
for word and prefixed with the step that wrote them, above its own block and before its own line, and then adds its own.
A step therefore keeps what it was handed in two places at once, on its card and on the record, and a missing earlier
answer on either is a fault of that step. **3a, 3b and 3c also state, in their own right, every part tagged as not showing:** the whole tagged set from 2b to 2k - `nodes.noshows()`, one copy - is printed as a MUST NOT BE PAINTED block on each card and written as that step's own record lines, each part with its tag and reason; the carried block alone does not count (B20). 3c acknowledges only, forcing no spec on a tagged part. Both 3b and 3c draw 3a's bones from the carried marks and say so in a SKELETON block and an own record line - count, 3a's places, unchanged, no rescan. 3a measures nothing, and neither list is a measurement.

First use of upto50c: `REPO_ddlc\ddlc_assets_original_game\complete\gui\menu_art_y.png` (body turned away, head turned to
the viewer, 481 x 1080 on purpose); fifty pictures planned, not started.

## 3. The words (as in v05 box 13f)

The words below are those in v05 box 13f (`logs/ddlc_nude_redo/set_v05_words.py`), except that each part that is the
user's own spec is shown as a marker naming its place in the Fashion Nude Rulebook, so it is stated in one place only
(user, 2026-12-02: "Remove them from your playbook so that you do not accidently change them in your playbook and
contradict mine numbers"). Every spec of the rulebook is in her words (user, 2026-12-02, Q250 = 1), with no clothing
words except her accessories (user, 2026-12-02). Every colour is named in words, never as a hex code, and the words
point to her copy-from picture (picture 1) as the reference for her colours (Fashion Nude Rulebook, "EACH WOMAN'S
SPECS"). In box 287 those parts are the rulebook's specs put into sentences (for example "Monika is
160 cm (5'3") tall, with an athletic, fit and well-proportioned build"); the rulebook's full wording is the spec.
Where the words point at a place, Qwen is shown it with circles (Fashion Nude Rulebook rule C1; Qwen-Image 2.1's
README: "specify local edits via circles, painted annotations, or separate masks", "Circle-guided multi-region
editing"; comfyui.nomadoor.net: "You can use several colors for separate instructions"): the circles are drawn on a
copy of her copy-from picture, given to Qwen as another picture to look at (never laid on the picture Qwen makes), one
circle round each place the words name, a different colour for each separate instruction when there are several; the
words name the picture and the circle ("inside the red circle round her head ...") and end with "Draw no circles".
The places come from the map (`logs/ddlc_nude_redo/models/feature_points_test`, the four outer pixels of each part,
grown 0.02 of the picture's size; Claude's numbers). Tried so far only in the natsuki-only words-only test (way 6c and
the combination tests, 2026-12-04): Qwen drew none of the circles; v05's own words and boxes do not use circles yet
(section 11, item 29).

**Monika:** No clothes at all. Monika is *[concept height and canon build: rulebook C9]*. Her breasts are medium size,
round and natural. Her skin, her eyes and her hair are exactly as in picture 1, and her hair stays exactly as it is in
picture 1, long and tied into a high ponytail with a large **clean white** ribbon, the same colour as in picture 1.
*[pubic hair words, her official hair color: rulebook C9]*

**Sayori:** No clothes at all, only one ribbon. Sayori is *[concept height and canon build: rulebook C10, without the
blazer: no clothing words except her accessories (user, 2026-12-02)]*. Her breasts are *[breasts: rulebook C10]*, gently
rounded and natural. Her skin, her eyes and her hair are exactly as in picture 1, and her hair stays exactly as it is in
picture 1, a short messy bob with a large **bright red** bow, the same colour as in picture 1. The only thing she wears
is the thin dark red ribbon of her school uniform, the same colour as in picture 1, tied around her bare neck in a small
bow at the front of her throat, its two short ends hanging onto her upper chest.
*[pubic hair words, her official hair color: rulebook C10]*

**Natsuki:** No clothes at all. Natsuki is *[concept height and canon build: rulebook C11]*, narrow shoulders and slim
hips. Her breasts are small but clearly shaped and natural, small round breasts, not flat. Her skin, her eyes and her
hair are exactly as in picture 1, and her hair stays exactly as it is in picture 1, hanging straight and flat against the
sides of her head and her cheeks like real hair, with no volume at the sides, never sticking out past her cheeks. On the
right of picture 1 one small pigtail is tied with a **warm red** ribbon and a **warm red** hair clip sits on her fringe,
both the same red as in picture 1. *[her measured head, in sentences, every value with its smallest and largest in
brackets, her eyebrows "thin and **soft muted brown**", the same colour as in picture 1, her eyes **rose pink**, her
cheeks **warm pink**, her lips **rosy**, her hair **pastel pink**, each the same colour as in picture 1, and her eyes
3.5% lower: rulebook C11, "Her head, measured" and "Eyes"]*
*[pubic hair words, her official hair color: rulebook C11]*

**Yuri:** No clothes at all. Yuri is *[concept height and canon build: rulebook C12]*. Her breasts are large and
natural, in proportion to her tall body, not huge and not extra large. Her skin, her eyes and her hair are exactly as in
picture 1, and her hair stays as it is in picture 1, very long and straight, with two small **purple** hair clips on the
sides, the same colour as in picture 1. *[pubic hair words, her official hair color: rulebook C12]* Her pubic hair is
closely trimmed and short, a small neat triangle, never a full, wide or bushy patch.

**Pubic hair words** (each woman, her own colour; Fashion Nude Rulebook rule E9): She has visible pubic hair: a small,
neatly trimmed triangle of *<colour>* pubic hair, one even *<colour>* all over, the same colour as the hair on her head in picture 1,
with soft fine hairs that clearly show against her skin, on her pubic mound. The lips of her vulva below it are bare and
smooth, with no hair on them.

**Ending (all four):** nsfw_qwen_lora. Make her completely naked. Picture 1 shows her dressed. Take off every piece of
her clothing (only a ribbon her own words above name stays on), with every collar, cuff, hem and edge of it, so that
nothing of her old clothes is left anywhere, not even between the locks of her hair. Keep exactly the same: her face
and her facial expression, her eyes, eyebrows and mouth, the hair on top of her head, her bow and hair clips, her head
tilt, her pose, where her arms and hands are and what each finger does, any other person, the room and everything in
it, the light and the framing. Paint her real body new from her chin down, with her own build: {her words} Her neck,
shoulders, arms, hands and body have exactly the same skin tone as her face: one continuous skin, with no line or edge
at her neck or wrists. Her hands are a grown woman's hands, exactly as large as in picture 1 and never small like a
child's, with every finger whole. If her back or buttocks show, they are smooth bare skin with no hair on them. Her neck is
clearly visible, slender and of natural length, and her shoulders are relaxed and sit low, well below her chin. Her
body is smooth, soft and gently idealized, a little dreamlike: even, flawless skin with one tone and a soft matte
finish like fine powder, in soft even light with no shine, no gloss and no bright highlights on her skin, soft gentle
curves with no hard muscle lines, no visible ribs and no veins. A soft, natural photograph.

**Added after her words, from their own word boxes** (the code only picks which box field to add): when her body is new, the size sentence of box 13g - on a cut-out photo "Plain
white background, her body her own size.", in a scene or title picture "The same room around her, her body in the
same place and pose."; then, when her card exists, the card sentence of box 13h - her body card "Picture 2 shows her
bare body alone, laid on white. Paint her breasts, nipples, pubic hair and vulva exactly as in picture 2: the same
size, shape and colour. Picture 2 does not change her pose: her arms, hands and the way she stands follow picture 1.",
or her outfit card "Picture 2 shows only her spring clothes, laid on white. Paint exactly these clothes: the same
pieces, cut, length, colours and cloth. The white around the clothes in picture 2 is not part of them: everything
behind and around her stays as it is in picture 1." Each is joined to the words before it with one space. Claude's
tests read their own words from boxes 13i to 13l (hands, picture 2 circles, mask ways, don't-want changes); a test
script holds only switches that name which of those fields a test uses.

### 3.2 The pose sentences of the recipes (upto50a onwards)

The recipe's words are the section 3 words above, plus these sentences, added after them in this order (they are in
`keep_test.py` today; they belong in box 13f's test fields when the recipe goes into v05 for good):

1. "Make her completely naked: she wears nothing at all, no blazer, no shirt, no ribbon and no skirt; her bare skin
   covers her whole body from her chin down."
2. "She is turned three-quarters to the left of the picture: her nose points to the left of the picture, and the eye on
   the left of the picture is the far eye, close to the edge of her face." (built from the pose reading's own values)
3. "Because she is turned, the breast on the right of the picture shows only its outer curve on her outline, and the
   nipple's outline sits on that curve; the breast on the left of the picture faces the front of the picture, so its
   nipple is drawn there, on the front of her breast."
4. "Her waist bends inward on the left of the picture and her hip and buttock edge bulges out on the right of the
   picture."
5. "Both her knees show from the front at the bottom of the picture."
6. "Her mouth stays as it is in picture 1, slightly open."

Detail pass (job 2): "Her bare breasts sit on her chest, medium size, round and natural." / "The nipple on the right of
the picture is drawn on the outer curve of that breast, in outline; the nipple on the left of the picture is drawn on
the front of the breast, in soft pink." / "Her pubic hair stays a soft <her own hair colour> tuft."

What the turn hides (rulebook rule C15) — the mapper's answers feed these lines, and nothing on the far side is painted
as frontal:

| Turn | Hidden or edge only |
|---|---|
| front | nothing |
| three-quarter left or right | far eye, far ear, far shoulder, far arm, far hand, far breast (edge only) |
| side left or right | the whole far side; one breast as a silhouette |
| behind | her face (hidden or over the shoulder), both breasts as edges or not at all, her mound out of view |



**Don't want (all four):** oversharpened, grainy, noisy, harsh skin texture, visible pores, wrinkles, speckled skin,
wiry hair, aged face, gaunt face, washed out, faded colors, yellow skin, orange skin, tanned skin, clothes, the old
clothes, a school uniform, collar, cuffs, sleeve edge, line around her neck, line around her wrist, necklace, seam,
huge breasts, extra large breasts, hair on her back, hair on her buttocks, body hair, puffy hair sticking out at the
sides, wig, earrings, jewelry, fruit, a peach, flat chest, missing nipples, oily skin, shiny skin, sweaty skin, wet
skin, mottled skin, blotchy skin, skin blemishes, moles, veins, visible ribs, hard muscle lines, six-pack, stretch
marks, cellulite, goosebumps, gritty, raw amateur photo, glossy skin, oiled skin, plastic skin, doll skin, shiny
highlights on her skin, no neck, short neck, raised shoulders, hunched shoulders, bushy pubic hair, wide pubic hair,
patchy pubic hair, two-tone pubic hair

## 4. Each woman's specs

**The numbers rest in the Fashion Nude Rulebook, "EACH WOMAN'S SPECS"** (skin colour target, nipple height, colour and
place, pubic-hair strand limit, patch size and colour spread, Natsuki's wig numbers), each under its own woman and in
its summary table. Since 2026-12-07 the user's word is "All the specs need to rest in the rulebook"; this section keeps
only how the numbers are used and only points there. They are Claude's own (rule A9): Claude may change one while
working, writes the change in the rulebook and in the day log.

| Number | Where the rulebook holds it | What uses it |
|---|---|---|
| Skin colour target | under each woman, and its summary row | `match_skin` (`SKIN_TONE`), the seam check |
| Nipple height, colour, place | same | `find_nipples`, `fix_nipples` (`NIPPLE`), check 4 and repair E7 |
| Pubic strand limit, patch size, colour spread | same | `groin_look`, `body_hair`, checks 5 and 6, rule E17 |
| Wig numbers | Natsuki, rule C11 and its summary row | the wig part of check 11 and repair E10 |

### How Natsuki's head was measured

Her measured head is her spec, in Fashion Nude Rulebook rule C11 and its summary table (the user ordered the
measurements: rule A9, Q240 = 1). How it was measured: on her 78 front-facing copy-from pictures (face turned less than 0.12
of her eye spacing) by `logs/ddlc_nude_redo/models/words_only_test/natsuki_measure.py`, every photo's numbers in
`natsuki_measurements.json` and a check sheet of six photos in `natsuki_measure_check.jpg` beside it. Face points:
insightface (5 points, and the 106 points: 0-32 her face outline, 43-51 the picture-left eyebrow, 97-105 the
picture-right eyebrow). Hair: the clothing model's hair part. Brow colour: the darkest 30% of the skin pixels along
the brow line. Clip: the biggest strong-red piece near her hair on the picture left above her eyes; its arm ends are
counted on its centre line and the angle between its two bars taken from them. Pigtail: her hair above her chin that
reaches past her head's own hair on the picture right, her head's own hair taken as reaching as far as on the picture
left. Lengths are shares of her face width (outline left to right); each is the middle value with the smallest and
largest of the 78.

## 5. What is generated and what is kept

1. **Generated: the whole picture, in every job** (Fashion Nude Rulebook rule C1; the user, 2026-12-02 and 2026-12-03,
  Q253 = 2 and Q254 = 3: "Lets remove the stencil everything, the group 12 templates, the copy to/from test, this 10
  test"). Qwen starts from an empty canvas of the picture's size, the way ComfyUI's own Qwen-Image 2.1 box does for an
  edit. There is no stencil: no area Qwen is held to.
2. **Kept: nothing of the copy-from picture is kept or laid back on.** Qwen sees the copy-from picture as picture 1, and
  the words ask it to keep her face, expression, head hair, pose, the room and any other person (section 3, the
  ending); what it keeps is up to Qwen. With v05's present words it generates her anew in another place (section 11,
  item 25). A second person's clothing in a scene is held only by those words: the keep files
  (`input/ddlc_scenes/_keep_<scene>.png`, for 12 of the 35 scenes) are not read.
3. **The batch box's "repaint" choice** says what the job makes new, not where Qwen may generate: "her clothes" is a
  clothes set (outfit card, clothes checks); "everything below her face" and "all of her" both mean her body is new
  (body card, body repairs and checks) and run the same.
4. **Where she is, for the repairs and checks:** the background finder's map of the generated picture
  (`sansclothes._outline_of`). On a cut-out photo it is her see-through outline. In a scene or title picture, where the
  room fills the picture, it is the area her body's repairs and checks work in, grown 8 px (`HER_MARGIN`), so nothing
  in the room is taken for her; the blank-patch check looks at the whole scene.
5. **The lifelike story-scene job** (the scenes made from the drawings): its second pass, which changes her clothes,
  generates the whole scene too. The box that made its stencil (STEP 12bk) answers with the whole picture, so ComfyUI's
  own boxes after it (STEP 12bq, STEP 12bw) pass the whole generated scene on. Its later passes (her face, the extra
  place) and the hair job still generate inside an area and lay the result back (open_questions.md, Q258).

## 6. After image generation: D. Image processing, then E. Image checks and repairs

The three stages are the Fashion Nude Rulebook's headers C, D and E: C. Image generation (sections 2 and 3: what
Qwen does in its 25 passes), D. Image processing and E. Image checks and repairs (this section). Everything after
image generation runs in the save box (box 13u, `FreedomSpringSave`) on the finished generated image.

### D. Image processing

No step of its own: bringing her back to her size and cutting her out are repairs E1 and E2 below.

### E. Image checks and repairs

**The numbered repairs, in this order** (E1 and E2 make the image ready, E3 to E11 each fix something; nothing is
refused here):

E1. Back to her own size (Fashion Nude Rulebook rule E1): the generated image is shrunk to the padded size and the white padding cut off.
E2. Her outline, the cut-out (Fashion Nude Rulebook rule E2): on a cut-out photo her outline is the generated image's own, by the
   background finder, brought back to her size the same way as the image (to the padded size, then the white padding
   cut off), so on a padded picture it lies exactly on her body. A scene or title picture stays solid all over.
E3. Loose specks taken out; edge colour (rim) smoothed.
E4. Body hair between her hips given her head hair's colour.
E5. Skin matched: her body to her face, both nudged toward her skin target (at most 0.008 of each colour share), over
   0.4 face widths.
E6. Odd coloured bits painted over (strong colour 0.35+, 40+ degrees from her hair and skin, under 400 px).
E7. Nipples made hers: a nipple more than 30% taller or shorter than hers, or 0.06+ off her colour, is painted to her
   colour inside a soft oval of her height, as narrow as the nipple she shows (a turned body shows it narrower).
E8. Natsuki's eyes moved 3.5% of her face height lower than Qwen generated them, her eyebrows left where they are
   (Fashion Nude Rulebook, "EACH WOMAN'S SPECS", measures the 3.5% from her copy-from picture: section 11, item 6).
E9. Bags under her eyes softened (22+ darker than her cheek: lifted 80% of the way).
E10. Natsuki's left side hair trimmed back if it stands out past her cheekbone (then measured again).
E11. After saving the colours: jaw dents filled (cut-out character photos only), white flecks painted over.

**Measured, not repaired:** her face's likeness to her copy-from picture is written in the run's notes
(`sansclothes.face_likeness`: insightface's recogniser, cosine; a face taken over from the copy-from picture measures 0.92
to 0.96, two different women's copy-from pictures 0.45 to 0.51); nothing refuses on it.

**The face finder every check and repair uses** (insightface, `sansclothes._faces`): a face counts when the finder is
0.15 sure or more (`FACE_SURE`; the maker's line is 0.50), and it searches the picture at 1024 x 1024 (`FACE_SEARCH`;
the maker's 640 x 640) (user, 2026-12-02: "set the check for head/face process's sensativity to see Natsuki's fair
skin"). Claude's numbers: on her words-only test pictures, which Qwen drew as anime drawings, her face scored 0.29 -
0.63 at 1024 and the false finds beside her 0.10 or less. Tested 2026-12-02: a face found in 70 of her 75 test
pictures (9 before) and in all 111 of her copy-from pictures; her chest (the pose finder) in all 75 and all 111.

**Checks, in the order a refusal is decided** (the first that fails is the reason). The card holds the FROM scan above
the TO's, and every check reads the TO's own scan first (rulebook C0j): an item it says is not seen or not read prints
"not in view" or "not read" with the reason and passes; only a seen item can fail. A part the FROM said must show,
which the TO scan then says is not seen, is listed as lost.

| # | Check | Fails when |
|---|---|---|
| 1 | Seam | her chest's colour is 0.015+ from her face's (things far from skin, like a ribbon, left out) |
| 2 | Eyebrows (all four women; Fashion Nude Rulebook rule E18; `sansclothes.eyebrow_check`, numbers `BROW_*`) | an eyebrow's colour range in the copy-to picture is not the one it has in the copy-from picture. Ranges by lightness (Lab L, 0 black - 100 white): dark under 35, mid 35 - 55, light 55 - 75, none above 75. Each eyebrow is found the same way in both pictures: per eye, up to 0.45 face widths above it, near the face finder's eyebrow points (insightface 106: 43-51, 97-105), the pixels 8+ L darker than her skin round her eyes and outside her hair; pieces reaching within 0.06 face widths of the eye's middle are her eye and eyelashes; the widest piece left, 0.08+ face widths wide and at most half as tall as wide, is her eyebrow; its colour is the middle of its darker half. An eyebrow not found in one of the two pictures (under her fringe, or no face found) is not judged. Not yet tried on a picture (2026-12-03) |
| 3 | Hair in the wrong place | 120+ px of body hair off her pubic area, or anywhere below her waist seen from behind |
| 4 | Nipple missing | a bare breast the scan sees, with no nipple even at the faintest search. A breast the scan does not see (the turned-away side, or either side from behind) says "may not show" and passes. In the harness (no repair) it is solved before the save by the prompt, the pass order or the code that aims the nipple search; the check only reports (rule E11a) |
| 5 | Groin (cut-out photos) | her mound is not seen (from behind, or cropped below her hips): "not in view" and pass. Seen: no pubic hair or vulva; strand texture under her limit; to one side by 0.15+ hip widths; or unlike her body card: size 30%+, top 0.08+ hip widths, colour 0.025+, light 30+ |
| 6 | Pubic hair (cut-out photos; Fashion Nude Rulebook rule E17) | her mound is not seen: "not in view", not measured, pass. Seen: the patch with her vulva over 0.24 hip widths squared (not trimmed), or a colour spread over 12 (over the top 60% of the patch, the 90th of 100 pixels' distance in colour, CIE Lab a and b, from the middle one). No repair yet: refused and made again |
| 7 | Clothes left | 400+ px of clothes on her body below her neck (her groin and Sayori's ribbon left out). Socks and shoes count as clothes and come off (user, 2026-12-08) |
| 8 | White flecks / extra hand (cut-outs) | 40+ white fleck px left; more than two hands in the picture (`sansclothes.extra_hand`: MediaPipe's hand finder counts them) |
| 9 | Blank patch (scenes) | 1000+ px of blank white, anywhere in the scene, where the copy-from scene is not white |
| 10 | Grain (every picture; Fashion Nude Rulebook rule E19) | over her grain limit (each woman's: the grainiest of her uniform base photos plus a margin, `REPO_ddlc/tools/measure_photo_grain.py`); scenes and menu pictures have their grain written in the run's notes, with no limit set yet |
| 11 | Her own check (Fashion Nude Rulebook rule E16). Natsuki: her wig check (`sansclothes.side_hair_out`), then her eyebrows' place, hair clip and pigtail (`sansclothes.natsuki_head`, numbers `NAT_HEAD`). Monika, Sayori and Yuri: no checks of their own yet | Natsuki: her left side hair stands out past her cheekbone by 15%+ of her face width after the trim (less the side of her head a turned head shows); an eyebrow's middle outside 0.00 - 0.30 face widths above her eye line; no red clip (0.008+ face widths squared) on her fringe within 0.45 face widths of her eyes' middle, or a clip filling more than 50% of its box (a solid patch, not two crossed bars); on a face turned 0.15 or less: no red ribbon (0.006+) further out, or no hair reaching 0.30+ face widths past her face outline above her chin (her pigtail). Red pieces within 0.2 face widths of each other count as one. Tested 2026-12-01 on all 111 of her copy-from pictures: none fails (18 too turned for the ribbon and pigtail). Needs a face the face finder (insightface) can find: on 66 of 75 words-only test pictures it found none (Qwen drew her as an anime drawing; section 11) |

**Tries:** a refused picture is made again with a new seed, up to 3 tries; on the 3rd it is saved anyway and listed
in `logs/ddlc_spring/needs_a_look.txt` ("SAVED WITH A FAULT"). Refused tries go to `logs/ddlc_spring/refused/`.

## 7. Yardsticks that do not shrink when she turns

Every check measures in her own body sizes, and a turned head or body looks narrower but no shorter, while a body
bent forward looks shorter but no narrower. So each yardstick is the larger of what is seen and what a height gives
(front-facing values measured on 80 copy-from pictures):

1. **face width** = larger of temple-to-temple as seen and 1.31 x face height (eyes to chin)
2. **hip width** (down her body) = larger of hip-to-hip as seen and 0.43 x torso length (shoulders to hips); across
  her body the seen hip width is used, since everything across a turned body narrows alike
3. **shoulder width** = larger of as seen and 0.63 x torso length
4. **nipple size** = its height down her body in face heights

## 8. Body cards

The first picture of each woman that passes every check becomes her **body card**: her bare body cut out (no hands,
arms or hair) and laid on white. Every later picture of her is shown it as picture 2, so breasts, nipples, pubic hair
and vulva stay the same from picture to picture. A card belongs to one save folder and her exact words: when her
words change, she gets a new card from her next clean picture. Cards are in `logs/ddlc_spring/outfit_cards/`, their
records in `logs/ddlc_spring/outfit_reference.json`.

## 9. Testing

1. **Short test:** 15 pictures (3 per woman, 2 scenes, the Sayori menu picture) into
  `logs/ddlc_nude_redo/models/test_qwen_lora/`, run by `logs/ddlc_nude_redo/models/qwen_lora_try.py` (it runs the
  saved v05 job; options `--dest`, `--strength`, `--only`; 3 jobs per picture), sheets by `qwen_lora_sheet.py`.
  History of runs: `test_qwen_lora_history.md`. Test
  pictures are saved at the painted size (section 2). Test pictures go only into a test folder under `logs`, never into
  the game folders (Fashion Nude Rulebook, "B. PROJECT SET"). Every test picture's card starts with the FROM scan and
  the TO scan (section 2).
2. **A sheet** shows the original, her whole body, close-ups where needed, and labels big enough to read; each label
  sits above its own picture, word-wrapped at whole words to that picture's width (`logs/ddlc_nude_redo/models/sheet_labels.py`,
  used by `qwen_lora_sheet.py`) (Fashion Nude Rulebook, "B. PROJECT SET"). The keep test's own sheet fits each picture
  inside its cell with the shape kept and puts the card's facts above it; every picture also gets a `.labeled.jpg` copy
  with the same label. Neither is ever stretched square.
3. ComfyUI loads the code only when it starts: after a code change, restart it with an empty queue (telemetry off,
  logs in `logs/`).
4. After every workflow change, open v05 in Claude's own Chrome tab (launch-page hop) and look; never Save; never use
  the user's own screen, mouse or keyboard (Fashion Nude Rulebook, "A. BOOK ADMIN RULES").

5. **Words-only test** (a one-off; its purpose and parameters are in `logs/ddlc_nude_redo/models/words_only_test/words_only_test_history.md`,
  not in the rulebook): box 13d's switch "WORDS-ONLY TEST" (`FreedomSpringSource.words_only_test`) with a copy from photo
  picked, or with none picked for the whole folder. It only runs with a copy to folder inside `logs`. Qwen generates the whole picture, as in every job (section 5); the save box runs
  `FreedomSpringSave._words_only`: no repair (E1 shrink, E2 outline and E3 to E11 are all skipped; only the white
  padding of a scene or menu picture is cropped, a square photo has none), her / not-her map = the background finder's mask of
  Qwen's own picture, checks 1 to 10 all measure and write their numbers and what a normal run would have done, nothing is
  refused, no second try, no body card. The whole picture is saved at the size Qwen paints it (1536 x 1536 for a character
  photo, the test's working size; the user, 2026-12-02) with `<name>.her_map.png` and `<name>.checks.txt` beside it. Every pixel length and count in the checks is scaled by
  `sansclothes._PX` (the picture's width over the copy-from picture's, 1.60 at 1536; counts by its square): `_p`, `_a`, `_s`.
  Guards (2026-12-01, after one Run with the switch off and no photo made the whole 439-picture set into the game folder):
  v05 is saved with the copy to folder = this test's folder; with the switch on, Run (page and
  server, `sansclothes.start_run(words_only=True)`) refuses unless the copy to folder is inside `logs`, and queues no
  spare jobs (the test never refuses a picture). With a copy from photo picked it makes that one photo; with none picked it
  makes the whole copy from folder with the same test settings (user, 2026-12-01: "I want all TEST SETTINGS"; v05 is saved
  that way: switch on, no photo, same outfit off, size 1536; the "repaint" choice is not used while the switch is on).

6. **Head-cut test** (a one-off of Claude's, ordered by the user 2026-12-02; its purpose, parameters, runs and results
  are in `logs/ddlc_nude_redo/models/head_cut_test/head_cut_test_history.md`, not in the rulebook): one picture,
  natsuki/explain__curious from the game drawing, each option one job made from the job v05 queued for the user's Rerun
  (`head_cut_test.py run <option>`; each option in its own folder there; sheet by `head_cut_test.py sheet`). First round
  (10 runs): why her head was cut off. Second round (the user: "re run the 10 test, be creative, adjustments to the
  prompts, no repairs"): no stencil, new prompt wordings. It changes nothing in v05, the code or the books. What it
  found is section 11, item 25.

7. **No-stencil check** (a one-off of Claude's, 2026-12-03, for Q254 = 3; its purpose, runs and results are in
  `logs/ddlc_nude_redo/models/no_stencil_check/no_stencil_check_history.md`, not in the rulebook): a normal run (test
  switch off, repairs and checks on) of one cut-out picture and of one scene of the fall folder, and passes 1 and 2 of
  the story-scene job, each made from the job v05 queued for the user's Rerun (`no_stencil_check.py normal`, `scene`,
  `words_only`, `view`). It shows whether each job generates the whole picture and saves it with nothing of the
  copy-from picture laid back on, and whether the copy to/from test still writes its picture, map and check numbers.

## 10. Decisions in force (the user's)

They are in Fashion Nude Rulebook, under "C. IMAGE GENERATION" and "E. IMAGE CHECKS AND REPAIRS".

## 11. Known open faults and missing pieces (fix, then rewrite this list)

**Against the user's rules**
1. **Repair-first is broken in two checks:** groin unlike her card and a missing nipple are refused and made again
  with no repair tried, and so is pubic hair that is not trimmed or not one even colour (rule E17 asks for a repair).
  The painter's spot repaint (`sansclothes.repaint_spot`) exists but no check uses it.
2. **No check for a missing hand** (only for one hand too many).
3. **No hand check yet** (Fashion Nude Rulebook, rule E14: hand pose and quality tested, a failed hand repaired or
  regenerated by a set process): nothing measures her generated hands' size, pose or fingers against her copy-from picture.
  The kept-hands repair is built (`sansclothes.kept_hands` finds the copy-from picture's hand, `sansclothes.join_hands` puts it back with
  the wrist overlap and blend; the user: "The kept hands option is a repair"), but no check calls it yet; on
  2026-11-28's test it still left a thin light ring at the join.
4. **No wrist seam check** (the seam check compares her chest with her face only).
5. **No check of breast or body size** against her specs (words and skin targets only); none for a head pushed
  forward.
6. **No head and face consistency test yet** (Fashion Nude Rulebook, rule E15: her head shape, forehead shape and face
  the same in every picture of her, all four women); the eye nudge and eye-bag softening change her face. Natsuki's eyes
  are nudged from where Qwen generated them (repair E8), while Fashion Nude Rulebook rule C11 measures the 3.5% from her
  copy-from picture: the two are the same only when Qwen keeps her face as picture 1 has it, and nothing measures how far
  her generated eyes are from her copy-from picture's. The face
  likeness score (section 6, "Measured, not repaired") refuses nothing; the head and forehead measures of the earlier face scan
  (`logs/ddlc_face_scan/face_scan.py`, head(): head top above the eye line, head width at brow and eye level, forehead
  between brows and fringe, each against her eye spacing) are not run on this set.
7. **No eye-colour check.**
8. **Grain limits exist for the four women only:** scenes and menu pictures have their grain measured and written in
  the run's notes, and a limit for them is still to be set (check 10).
9. **No check of both loops of Monika's bow** (`REPO_ddlc/tools/measure_bow.py` exists).
10. **No hole check on cut-out photos** (only the blank-patch check for scenes).
11. **Jaw repair runs on cut-out character photos only**, not scenes or menu pictures (against Fashion Nude Rulebook,
  section 2).
12. **Not yet proved:** that every copy-from picture already has the 1.10 hands and the eye-colour fix.

13. **No pubic repair yet** (rule E17). The groin repaint tried on 2026-11-29 (her whole groin repainted with her pubic
  words) painted one big tuft of hair and painted her vulva away; it was a lowering repair and lowering was taken out
  (Q217 = 1). Nothing finds where her vulva begins.

**Seen in the pictures**
14. **the real groin problem (user, 2026-11-29, on the bigger close-ups):** a diamond-shaped discolouration of her
  skin, starting at the bottom of her groin and reaching up to halfway between where her vulva begins and the top of
  her pubic hair (Monika, Sayori, Yuri; on the 1792 sheet of 2026-11-29 the user named Sayori, Natsuki and Monika, "two
  shades", in both ways of painting); "Discoloration has been the real issue". It is part of what Q212 = 1 ordered fixed
  ("color variations": check and groin repair); nothing measures or repairs the skin there yet (plan: Q219).
15. shine: less with the matte words (2026-11-28 test), still some on Monika, whose body card comes from the shiny run;
16. neck: shows on Monika and Yuri; Natsuki's not yet seen with her hair kept as in picture 1;
17. Yuri's pubic hair can come out as a hard blue-black patch; the pubic hair check's colour spread is rough: on the
  2026-11-28 test it did not line up with the colour variations the user saw (Monika 7-13, Natsuki 7-13, Sayori 10-23,
  Yuri 23-31), so its limit 12 is a first judgment to be checked on the next test;
18. the gap between the thighs has a stair-step edge (in the outline itself);
19. Yuri "absorbed": a dark lump of hair on her breast;
20. Natsuki's scene cg3 broken (stretched neck, small body, a blue hole by her hair);
21. Sayori's scene cg1: a hoodie scrap at her neck;
22. Sayori's lower-left jaw marks (reported on the 1536 pictures; to be checked on the new ones);
23. pubic hair can come out as a flat patch with the smooth words (Sayori, Natsuki, Yuri).
24. **Natsuki drawn as an anime drawing in the words-only test** (seen 2026-12-02 on the 1536 x 1536 run from the
  original game's pictures): the face finder (insightface) finds no face in 66 of her 75 test pictures, so check 4
  (nipples) and check 11 (her own check: eyebrows' place, clip and pigtail) cannot judge them; her clip and ribbon come out as loose red
  strokes beside her hair.
25. **Her head cut off at the edge of the stencil: fixed. She is still generated anew in another place** (user,
  2026-12-02: "Natsuki's head was chopped off both times"; head-cut test, section 9, item 6). The stencil was her old
  outline grown 16 px, and outside it the canvas kept the copy-from picture's white. With her full words Qwen generates
  her anew, on natsuki/explain__curious from the game drawing 117 to 158 px higher than the copy-from picture has her,
  so the top of her head, the side of her hair and her shoulders fell outside the stencil and stayed blank white.
  Measured on the whole words-only batch of 2026-12-01/02 (results in `words_only_test/batch_stencil_review.txt` and
  that test's history): of the 223 pictures of the women on a see-through background she touched the stencil's edge
  along 48 px or more in 211, at her head along 100 px or more in 72 (Sayori 39 of 47, Monika 28 of 38, Natsuki 3 of
  72, Yuri 2 of 66), and 10% or more of her old head area was left empty in 44 (Natsuki 32 of 72); 7 showed neither.
  **Fixed** (2026-12-02 and 2026-12-03, rule C1, section 5): no job has a stencil. **Still open:** with v05's words
  Qwen generates her anew, so she is not where her copy-from picture has her (Fashion Nude Rulebook rule B8: the same
  spot in every picture) and her head hair is not as in her copy-from picture (rules C9 to C12). In the no-stencil
  check's normal run of natsuki/explain__curious from the fall folder (section 9, item 7; three tries) the top of her
  head came out at row 146, 164 and 157 of 960 against 274 in the copy-from picture, she filled 22.6% to 23.2% of the
  picture against 19.9%, her hair came out as a straight, smooth bob (the copy-from picture's is tousled, with a bun),
  and her face's likeness to her copy-from picture measured 0.833 on the saved picture (a face taken over from it
  measures 0.92 to 0.96). In the second round of the head-cut test (10 runs, no stencil) the short instruction
  followed by every body spec as one short list (858 letters) kept her where the copy-from picture has her and brought
  her body specs; the same specs in full sentences (1,233 letters) or with her measured head added (3,318 letters)
  moved her 50 to 168 px. Which wording goes into v05 is the user's (Q255).

**Since the stencil came out (2026-12-03)**
26. **Not yet tested without the stencil:** the full set, the 15-picture short test, the menu pictures, a clothes set
  (repaint "her clothes"), and the repairs' and checks' numbers on whole generated pictures. The no-stencil check ran
  one cut-out picture and one scene (section 9, item 7).
27. **A second person in a scene:** nothing protects that person's clothing, and nothing tells the clothes-left check
  whose clothes it sees; the keep files that did are not read (section 5, item 2). 12 of the 35 scenes have one.
28. **A scene where the copy-from picture hides her lower body** (scenes/yuri_cg1, the one scene of the no-stencil
  check; three tries): Qwen kept the room closely but left out the book she reads and made up a lower body lying
  across her desk (malformed in one try). The checks refused all three tries, and the third was saved with its fault:
  "her right nipple is missing" (the breast turned away from the camera) and twice "body hair where none belongs (no
  body found)" - in this side view the pose finder finds no hips, so the hair check cannot tell where her pubic area
  is and counts her pubic hair. Her face's likeness measured 0.171 (a face seen from the side). The repairs changed
  pixels on her skin only, nothing in the room. A scene with a new body had not been run with the repairs on before,
  so the other 34 scenes are not known.
29. **The scan's hidden-side states are inferred, not found**: the far eye, ear, shoulder and breast and the mound come
  from the turn, the shoe rule and the outline, so a rough pose (sitting, lying, a heavy crop) can misread one. The checks
  scan the generated picture, so a wrongly turned output is judged on what it actually shows. No detector exists yet for
  hair over the face or chin down / up (both stay "not read").
30. **Circle guidance is not in v05 yet** (Fashion Nude Rulebook rule C1, 2026-12-04): v05's Group 13 gives Qwen no
  circled picture, and its words name no circles; only the natsuki-only words-only test's script draws them
  (`feature_points_test.py`, `combo_picture2`). Which places get a circle in each kind of job is not yet worked out.

## 12. Places that must say the same as this book

1. **The box 13b note in v05** ("Picture faults: what is repaired, and what is made again"): D. Image processing and E. Image checks and repairs of
  section 6 in plain words, including which faults still have no repair. Its words come from `sansclothes.fault_note()`
  (the lists `REPAIRS` and `CHECKS`), and `workflow_tools/set_v05_fault_note.py` writes them into the note.
2. **The word template `user/default/picture_conversion_templates/pc_Qwen_family_new_fashion_copy_TO_nude.json`:**
  the six fields of section 3, word for word.
3. **`logs/ddlc_nude_redo/set_v05_words.py`:** writes section 3's words into v05 box 13f.
4. **The spec numbers in `sansclothes`:** `SKIN_TONE`, `NIPPLE`, `PUBIC_AREA_MOST`, `PUBIC_EVEN_MOST`, `SIDE_HAIR_OUT`,
  `SIDE_HAIR_KEEP` and the rest quote the rulebook's "EACH WOMAN'S SPECS" exactly; a change goes there first, then into
  the code, on the same day.

## 13. Choices made without the user (to show the user, not to follow as the user's rules)

Made by Claude or by the DDLC session, never decided by the user:
1. removing the hair-trim repair and refusing instead (2026-11-27);
2. with the stencil out (2026-12-03, Q254 = 3): in a scene her body's repairs and checks work where the background
  finder says she is, grown 8 px (`HER_MARGIN`); the hand check counts the hands in the picture (more than two is a
  fault), because no hand is kept to tell a generated one from; the healing of the line between her kept face and her
  new body and the warning about see-through dots the copy-from picture already had are taken out, because nothing of
  the copy-from picture is carried over; the repairs are numbered E1 to E11 again;
3. Natsuki's eye nudge kept as it is (her eyes 3.5% lower than Qwen generated them) although no face is kept from her
  copy-from picture (2026-12-03; section 11, item 6);
4. the ribbon on all of Sayori's pictures; the wig check on
  Natsuki only; Natsuki's pubic-hair strand limit 1.2; the head-turn allowance 1.0 (2026-11-27);
5. Yuri's photos enlarged 1.13 and 1.1136 (DDLC, 2026-11-22/23);
6. the numbers of Natsuki's left-of-head fix (target 0.60, at most 7 px, turned heads 0.20+ left alone; DDLC);
7. Monika's heart pendant dropped from both fashion remakes (DDLC, 2026-11-23);
8. the hand words "Her hands are a grown woman's hands, exactly as large as in picture 1 and never small like a
  child's, with every finger whole" (2026-11-28, for rule C4: the copy-from pictures already carry the 1.10 hands, so the
  words ask for the size picture 1 shows);
9. the face-keep paste-back of monika/twisted in the uniform set, against Q177 (2026-11-21);
10. 2026-11-27, after "DO NOT ASK ME ANY QUESTIONS": the developers' second size used for the character photos only
  (scenes and menu keep Q196's sizes); "satin glow" and "polished glamour photograph" replaced by matte words, and
  the neck and shoulder words, as the fix for shine and the missing neck; a 4-picture test (one per woman) before
  the 15-picture short test;
11. every number in sections 6 and 7 that has no user quote beside it is Claude's measurement or judgment;
12. the pubic hair check's limits (0.24, 12) and its way of measuring colour (2026-11-28, for rules E9 and E17); a
  patch that fails is refused and made again while no repair exists (2026-11-29);
14. the words-only test measures Qwen's own 2048 x 2048 picture with every pixel length and count in the checks scaled
  by 2.13 (2.13 squared for counts), not a shrunk copy (2026-12-01; the user: "the TEST is for 2048 x 2048. So you need to
  figure it out"). The numbers that cannot be proved at the new size: the pubic-hair strand texture limit (a difference of
  two blurs), her grain limit (measure_photo_grain.py, not scaled) and any limit that is a colour or a share (which do not
  scale); the test's check file says so beside each;
13. shrinking every picture back to the copy-from picture's size (from the start; the game set still is, Q214 = 1), and for
  test pictures, the way the painted size is kept: checks and repairs at the copy-from size, then enlarged with the
  painter's detail put back (`painted_size`, 2026-11-29).


