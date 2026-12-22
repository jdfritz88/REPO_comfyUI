# Session record - 2026-10-07 (REPO_comfyUI) - full detail

One log for the whole day (user, 2026-10-07: "when we ANY make changes, pleae update a log (for PAINFUL DETAIL) for
today (the same log for todady), the Face Test md v02, and that chart"). Every change today is also written in the
Face Test rule book v02 and on the face test chart (https://claude.ai/artifact/NAQhG58j7QcaQojLjHgYGJ).
Face-test detail also lives in `logs/face_test_2026-10-06/face_test_log.md` (sections 25-27).

## 1. The face test run (version 1) - started 2026-10-06 ~23:05, finished 2026-10-07
- Rule book: `logs/face_test_2026-10-06/Face Test (exhaustive) Rule Book.md` (version 1, unchanged since the run).
- Job copied fresh from v03 at ~23:00 on 2026-10-06 (`v03_api_prompt.json`); run script `face_test_run.py`; record
  `runs.json`; pictures `output/face_test_2026-10-06/<model>-<test>_0000N_.png`.
- Fixed seeds: picture (9b) 899088478887311, repaint (10c) 24053132305221, Portrait Master 4c 67, 4e 1314, 4f 1389,
  4g 589, 4d 39.
- In the copied v03 the repaint switch (35) was OFF; the script switched it ON for trained-face tests (rule book).
- Starting words exist for 3 models only: bigASP "score_7_up"; CyberRealistic Pony "score_9, score_8_up, score_7_up";
  Realism Illustrious "masterpiece, best quality, photorealistic". The other 6 send none (as their 7c shows).
- Found and recorded: v03's Scene box then ended "(eyes rolled back, orgasm expression:1.4)" while the rule book's
  "v03 as saved" text said 1.6. The script used the rule book text (flow step 6, "exactly as in this rule book").
- Noted: the Danbooru scene contains "photo (medium)" as approved; ComfyUI reads plain brackets as weight 1.1.
- Checked on test 1-01: words sent "(lorasusana:1.1), eighteen year old girl, ..." (cleaned scene); 4 pictures, 105 s.
  Test 1-09 (random face, 4c): Portrait Master's words in the Physical spot, in front of the scene; ComfyUI's log:
  "pair=base ... PortraitMasterFaceGenerator switched off", "Face Lora Stack: skipped - STEP 2 is 'random_face'".
  Test 1-11: "pair=facegen ... PortraitMasterBaseCharacter switched off"; Face Generator's own words begin "front view
  portrait, symmetrical face, neutral expression, white background".
- ~01:05: Claude Code ended the background run at its 2-hour limit, after test 2-38 (86 of 432 done, all success).
  Test 2-39 was already in ComfyUI and finished there. Claude Code's notice said not to restart a job that already had
  the longest limit; the rule book said "restarted every 2 hours". Asked the user (options: restart every 2 hours /
  own Windows program / stop / something else). User asked "you cant pick where you left off?" - answered (the script
  skips finished tests; 2-39 can be copied from ComfyUI's history), question re-asked; user answered 2.
- `recover_from_history.py` added 2-39 to runs.json from ComfyUI's history (marked recovered_from_history). The run
  then went on as its own Windows program (python face_test_run.py, pid 23976; console `run_console_2.log`).
- Sheets made as each model finished (`face_test_sheet.py`, OneTrainer venv python for the face tool's score). First
  version: the model line ran into the next caption; fixed by putting "(model constructed from ...)" on its own line.
- Result: 432 of 432 tests success, 1,728 pictures, no refused or failed job; program ended with "ALL DONE".
  Sheets: `logs/face_test_2026-10-06/sheet_1_bigLust_v16.jpg` ... `sheet_9_ArienMix_XL_Asian_v45.jpg`, each looked
  over once (no missing or black pictures). Helper score counts are in face_test_log.md section 26.
- Facts seen (not judgements): bigASP's Pony-file rows smeared with colour blocks and printed text (e.g. 2-07 picture
  3); CyberRealistic Pony keeps one framing; DreamShaper and both RealVisXL mostly upper-body couples standing, with
  cowboy hats in the v03-scene block.

## 2. Questions answered during the day (explanations only, nothing changed)
- "how are they different? is it just a different seed?" - one seed per test; ComfyUI makes the starting static for
  all 4 pictures at once (`comfy/sample.py` lines 22-38: torch.manual_seed(seed), then one torch.randn for the whole
  batch), so each picture gets its own part of it; the same position gets the same static in every test.
- "how does comfy decide how to make blocks 1,2,3,4 different" - the seeded generator hands out one long fixed list of
  numbers; picture 1 gets the first 63,232 (152 x 104 x 4), picture 2 the next, and so on.
- "how does it decide that [pose / close-up]" - nothing picks a pose; the model reads the rough lumps of the static as
  big shapes in the first steps, the words make some pictures more likely; where the words leave framing open, the
  static settles it.

## 3. Phone viewing of the sheets (user: "from my phone, the sheets come out rasterized")
- The sheets are 1920 x ~34,600 px; a phone browser shrinks such tall pictures.
- `logs/face_test_2026-10-06/make_phone_pages.py` cut each sheet into 12 full-width pages of 4 tests (folder `phone/`,
  108 pictures, 131 MB) plus `index.html` and `model_<n>.html` per model.
- Served by `python -m http.server 8192 --bind 100.65.32.118 --directory phone` (Tailscale address only; started as its
  own Windows program, pid 36912, log `phone_server.log`). Checked: index 200, a page picture 1,220,118 bytes.
  Link: http://100.65.32.118:8192/ . Firewall: the existing "Tailscale-In" rule (Private profile) lets it in.
- Not used: claude.ai pages (the pictures are of a real person's trained face - not uploaded anywhere); ComfyUI's /view
  (it serves pictures only and forces .html to download, `app_cabinet/comfyui/server.py`).
- Found: ComfyUI was restarted by Claude on 2026-10-06 without the launcher's `--listen 127.0.0.1,100.65.32.118`
  (`REPO_koboldccp_sst_tts_media/launcher.py:995`), so ComfyUI itself is not reachable from the phone until it is
  started through the launcher again.

## 4. Face Test rule book version 2 (user)
File: `logs/face_test_2026-10-06/Face Test (exhaustive) Rule Book v02 2026-10-07.md` (version 1 kept as run). Not run.
1. Drool. User: "The tests were completely distorted by the drool prompt, I have completely removed it." v03 saved
   08:39 with the drool words gone from the Physical box. v02: drool out of all four scene versions - cleaned and v03
   lose "thick translucent drool dripping from her mouth"; Danbooru loses "drooling" (81,668) and "saliva trail"
   (28,616); plain sentences lose "with thick, translucent drool dripping from her mouth"; "translucent" dropped from
   the "no Danbooru tag" list.
2. Expression. User: "I have also lowered the strength of the expression." v03's Scene (saved 08:39) has "(eyes rolled
   back, orgasm expression:1.2)" (version 1 used 1.6). Claude first wrote that the Physical box's copy at 1.1 "stays";
   user: "No. update the physical. Can you also add it where it does not exist if possible, except or protrait master
   tests". Asked what the Physical copy should become (options 1.2 / another number / take it out of Physical / else);
   user: "lets remove "(eyes rolled back, orgasm expression:1.2)" from all physical box prompts and move it to the scene
   box for all tests and the existing workflow. note that in the face test rule book as well."
   - v03 edited 08:56 (backup `_backups/expression_to_scene_2026-10-07/Freedom_SDXL_v03.json`): box 52 (7e Physical)
     widgets_values[3] and widgets_values_named.physical lost "(eyes rolled back, orgasm expression:1.1), "; box 53
     (7g) final_parts.physical the same (so 7g still matches the box). Scene (box 51) already ends "(eyes rolled back,
     orgasm expression:1.2),". The shelf's stored entry "tf_dreamshaperXL_lightningDPMSDE_woman 40" (physical_saved)
     not touched - only a Save button changes stored entries. File written back in its compact layout; a compare with
     the backup shows only those 4 values changed (109,580 -> 109,408 bytes).
   - Could not check for an open v03 tab: the browser tool only sees its own tab group. User told to close and reopen
     v03 without saving if it is open.
   - v02: out of every Physical text; "(eyes rolled back, orgasm expression:1.2)" at the end of every Scene text
     (cleaned, Danbooru - marked as the user's words, not a Danbooru tag - and plain sentences; v03 already had it).
     The user's exact phrase was taken as the answer to the parked question "how is it written".
   - Asked: do the random-face tests get it too ("except portrait master tests" vs "for all tests"); answer "1 in the
     scene box" = yes, every Scene, random face included. Portrait Master's own words unchanged.
3. bigLust. User: "For Biglust only, Lets up the face and face+body weighting (the four stacks) from 1.0 to 1.20 ; give
   the extra .20 to the main top stack." v02: bigLust face shelf (3b) 0.6, passes (3c) 0.3 / 0.2 / 0.1 = 1.2; all other
   models 1.0. Fact noted: a total of 1.6 broke Realism Illustrious pictures (2026-10-05); 1.2 untested.
- v02 also: pictures go to `output/face_test_2026-10-07_v02/` (version 1's stay); the run is its own Windows program.

## 5. Standing rule added
- Every change: today's log (this file, painful detail), the rule book v02, and the chart artifact - same turn.
  Saved to memory (`every-change-three-records.md`).

## 6. Chart artifact updated (https://claude.ai/artifact/NAQhG58j7QcaQojLjHgYGJ)
- Header now "version 2 (2026-10-07)", version 1 ran; new "Changes in version 2" table (3 rows, the user's words);
  new "Scene texts in version 2" table (Physical and Scene for the four versions, expression marked); row 4 "1.0
  (bigLust 1.2)"; footer: the old note "7g switch is off in T9-T10" replaced (random face now moves Portrait Master's
  words with the switch); face strength note adds bigLust 1.2.

## 7. Correction to the standing rule (user)
- User: ""Understood: from now on, every change gets written in three places, in painful detail. ..." no. only the log
  gets painful detail. The face test md just needs the parameters of the test without the conversation".
- Memory `every-change-three-records.md` and its MEMORY.md line rewritten: the day log is the only place for painful
  detail; the rule book holds parameters only.
- Rule book v02 rewritten as parameters only: removed every user quote, the "Changes in v02 (user, ...)" narrative, the
  "Why / source" column of section 4 (replaced by a plain Settings table), section 11 "Decisions in the order they were
  made" and section 12's decision history; added a short "Differences from v01" list (parameters only), model file names
  in section 3, and the batch-noise fact in section 8. The settings themselves are unchanged from the earlier v02 text.
- Answer recorded: random-face tests also get "(eyes rolled back, orgasm expression:1.2)" at the end of their Scene
  (question "Should the random-face (Portrait Master) tests also get ...?", answer "1 in the scene box").
- Chart artifact republished as version 10 (label "Version 2 changes") with the v02 changes and scene texts.

## 8. bigLust: Pony face-file tests removed (user)
- User: "Pony loras do not work well with Biglust; lets remove those tests."
- Applied to bigLust only: no T5-T8, T17-T20, T29-T32, T41-T44 (the Pony face files susana_head_sdxl_pony and
  susana_head_body_sdxl_pony, both 7g settings, in all four scene blocks). bigLust keeps T1-T4 (plain SDXL face files)
  and T9-T12 (random face) in each block = 32 tests. Test numbers unchanged so sheets line up across models.
- Totals: 432 -> 416 runs, 1,728 -> 1,664 pictures, about 10.5 hours.
- Rule book v02: "Differences from v01" item 4 added (item 4 "pictures folder" became 5); section 3 note; Settings "Face
  files" row; 5.2 skip list and totals; section 7 row count; flow "no job" line and order line.
- Chart artifact: changes table row 4 added; header counts updated; row 2/3 note.
- For reference (v01 sheet 1, helper score): bigLust's Pony-file rows reached 0.32 in 0 of 64 pictures.

## 9. Research: bigLust + Portrait Master ignoring the pose in T9-T12 (user: "Biglust and portrait master ignored pose
prompts in T9-T12. Need to research that."; plan shown, user answered 1 = start). Nothing changed; facts only.
- Words sent (runs.json, model 1): every random-face test sends the full cowgirl Scene; e.g. 1-09: "(andorran and
  vietnamese woman 18-years-old :1.15), (slim:1.2) body, medium breasts, athletic butt, (surprised expression:1.5),
  heart with v-shape chin face-shape, (shag hair style:1.05), (red hair color:1.05), (medium hair length:1.05),
  (disheveled:0.5), (eyes details:0.4), (iris details:0.35), circular pupil, hetero, 1girl, 1boy, sex cowgirl style, ...".
  4d Face Generator (1-11) always starts "front view portrait, symmetrical face, neutral expression, white background,
  soft diffused lighting, 18-years-old, ..." - fixed text in its code (`comfyui-portrait-master/__init__.py` pmfg,
  appended whenever the node is active).
- Prompt length: counted with ComfyUI's own tokenizer (`comfy/sd1_clip.py` SDTokenizer; script
  scratchpad `chunk_count.py`, result `logs/face_test_2026-10-06/pose_research_chunks.json`). "cowgirl" is in the FIRST
  75-piece chunk in every checked test (1-01..1-12, 1-21, 1-23, 1-33, 1-35, 1-45, 1-47). Not the cause.
- Pictures (bigLust T1, T3, T9, T10, T11, T12 side by side): the pose follows the picture position, in trained and
  random face alike - picture 1 sitting upright facing the camera, picture 2 bent over from behind with the man behind
  her, in every row. So the starting static (same per picture position, fixed seed) decides the pose more than Portrait
  Master does. 4d (T11, T12): front-on, centred, plain white/grey wall, neutral or worried face - matching its fixed
  words. 4c (T9, T10): "(surprised expression:1.5)" shows as wide-eyed open-mouth faces.
- Portrait Master's developer (installed copy `PORTRAIT_MASTER_2.9.2.md`):
  line 109: "Using high values for the skin and eye detail control parameters may override the setting for the chosen
  shot. In this case it is advisable to reduce the parameter values for the skin and eyes, or insert in the negative
  prompt (closeup, close up, close-up:1.5), modifying the weight as needed."
  line 111: "For total control of the pose, use the ControlNet nodes integrated into the workflow, setting the _shot_
  parameter to null (-)."; line 103: model_pose list - "disable ControlNet in this case and adjust framing with the
  _shot_ option". README: "designed to help AI image creators generate detailed and professional prompts for human
  portraits"; "Poses are optimized for portrait generation".
  v03 settings: eyes_details 0.4, iris_details 0.35, circular_pupil 1 (4e); shot "-" (4c); model_pose "-" (4f); v03's
  don't-want already has "close-up, cowboy shot, upper body, portrait".
- bigLust maker (civitai.com/api/v1/models/575395, read 2026-10-07): no prompting advice at all - only "a merge of bigASP
  and LUSTIFY", "produces results similar to bigASP but with improved image quality and aesthetics", v1.6 "Merged
  bigASP 2 instead of 1".
- Found on the way - Portrait Master's seed does nothing: the README says "Seed Control: Connect a seed input for
  reproducible randomization", but the code never reads the seed (`__init__.py`: only `random.choice`, no random.seed;
  the seed is only an input). Its random picks therefore changed between tests: e.g. bigLust T9/T10 "andorran and
  vietnamese", T21/T22 "norwegian and australian", T33/T34 "armenian and croatian", T45/T46 "northern irish and
  bangladeshi" (every model the same pattern). Each Physical-first / Scene-first pair matched only because ComfyUI
  reused the unchanged node's last result for the very next job. So rule 7 ("Portrait Master's seeds fixed") did not
  hold the random features fixed across blocks or models in v01.
- Web search (community): only the developer's own advice above came up (GitHub README / Civitai article 3405 /
  runcomfy guide repeat it).

## 10. Run order: trained face first, random face after (user)
- User: "Random T9-T12 also drops into the middle of the trainex loras. Lets tests all loras first then do randoms for
  all a models in the retest".
- v02 run order: phase 1 = all trained-face tests for all 9 models (bigLust T1-T4, T13-T16, T25-T28, T37-T40; models 2-9
  T1-T8, T13-T20, T25-T32, T37-T44); phase 2 = all random-face tests for all 9 models (T9-T12, T21-T24, T33-T36,
  T45-T48). Test numbers unchanged.
- Rule book v02: "Differences from v01" item 5 added (pictures folder now item 6); flow "Order" split into phase 1 and
  phase 2; "After each model" -> "After each model's phase".
- Chart: changes table row 5; header note.
- The open question about Portrait Master's random features (asked after section 9) is still open - this message did
  not answer it. Parked: whether the test numbers / sheet rows are also regrouped so the random-face rows no longer sit
  between trained-face rows.

## 11. Running test numbers across sheets (user)
- User, quoting "Phase 2: every random-face test (T9-T12, T21-T24, T33-T36, T45-T48), for all nine models.": "No.
  Renumber. And make sure the numbers continue on each sheet. So sheet 2 does not start at T1." This answers the parked
  question "whether the random-face tests also get their own test numbers and sheet rows" (renumber).
- v02 numbering: the twelve settings become letters A-L (A-H trained face: head SDXL P/S, head+body SDXL P/S, head Pony
  P/S, head+body Pony P/S; I-L random face: 4c P/S, 4d P/S; P = Physical first, S = Scene first). One running test
  number T1-T416 in run order; 18 sheets: 1-9 trained (bigLust T1-T16, bigASP T17-T48, CyberRealistic Pony T49-T80,
  DreamShaper T81-T112, LUSTIFY T113-T144, Realism Illustrious T145-T176, RealVisXL full T177-T208, RealVisXL Lightning
  T209-T240, ArienMix T241-T272), 10-18 random (16 each: bigLust T273-T288, bigASP T289-T304, CyberRealistic Pony
  T305-T320, DreamShaper T321-T336, LUSTIFY T337-T352, Realism Illustrious T353-T368, RealVisXL full T369-T384,
  RealVisXL Lightning T385-T400, ArienMix T401-T416). Inside a sheet: cleaned, v03, Danbooru, sentences, each with its
  letters in order. Picture number = sheet-test-picture (e.g. 2-17-1).
- Rule book v02: differences 4-7 reworded/added; ground rule 4 (benchmark = cleaned block of each sheet); section 5
  rewritten (5.1 settings A-L, 5.2 what each sheet holds, 5.3 sheet/test table); section 7 numbering and captions (now
  also the setting letter and scene version); flow: bigLust "settings E-H not run", save prefix <sheet>-<test>, order
  T1-T416, "After each sheet", report per sheet.
- Chart: grid column headers now letters A-L under each scene version; subtitle; new "Sheets and test numbers" table
  (18 rows); result-sheet layout/numbering text and example caption (3-59-2, T59, setting C); changes table row 6; rows 4
  and 5 reworded to letters.
- Still open: how to hold Portrait Master's random features fixed (asked after section 9).

## 12. Why Portrait Master ignores its seed (user: "It has seeds, but does not use them. Is this because of settings we
chose or something else?") - facts only, nothing changed
- Installed Portrait Master: git dbf65b8 "Version 3.6.0" (2026-02-09; pyproject still says 3.3.0).
- Searched comfyui-portrait-master and freedom_portrait_control for random.seed / Random( / np.random.seed /
  torch.manual_seed: none. In Portrait Master's code "seed" appears only as an optional input in INPUT_TYPES, in the
  list of keys left out of saved presets (`__init__.py:58`), and as an unused parameter of the legacy node
  (`legacy.py:418`). Every random pick is a plain `random.choice` / `random.uniform`.
- Our add-on: `freedom_portrait_control/__init__.py:210` only skips the seed field when applying presets;
  `pm_preview.py:118` skips non-word wires. Neither sets or blocks a seed.
- So the seed's only effect is that a changed seed is a changed input, which makes ComfyUI run the node again; it does
  not decide the picks. Not caused by any setting we chose. The README nevertheless says "Seed Control: Connect a seed
  input for reproducible randomization".
- GitHub issues search (repo florestefano1975/comfyui-portrait-master, "seed"): #28 (closed) a user: "Not able to
  acieve that even if Seed is fixed" - no maker reply on the seed; #39 (closed) "Why do the generated faces all look
  similar?".

## 13. Research: what bigLust needs to follow the prompt (user: "Lets research this under biglust developer documentation
and community comments on what this model needs to not ignore prompts. Maybe something is missing.") - nothing changed
- Full findings with sources: `logs/biglust_prompting_research_2026-10-07.md` (research helper; Reddit could not be read).
- Checked by Claude against the sources:
  - bigASP v2 page (civitai.com/api/v1/models/502468): "CFG: 2.0 or 3.0" ("this version has much lower recommended CFG
    settings"); samplers "DPM++ 2M SDE or DPM++ 3M SDE", schedules "Kerras or Exponential", "Normal schedule will cause
    garbage outputs"; score tags "at the beginning of the prompt", now optional ("randomly dropped during training");
    "natural language, tags, or any combination of the two"; weaknesses "Faces/hands/feet", multiple characters.
  - bigASP maker's phrase counts (gist 26f4da885cc61bede13b3779b81ba300): "straddling" 29,468; "cowgirl position" 1,005;
    "straddling a man" 5,446; "the man is lying on his back" 2,573. Tag counts (gist 0243de0d232a90dcae5e2f47d844f9bb):
    girl_on_top 86,447; cowgirl_position 19,471. "sex cowgirl style" (our cleaned/v03 wording) is not in either list.
  - bigLust v1.6 example pictures (civitai.com/api/v1/model-versions/1081768): 7 listed, all 1080x1576 with "Upscale
    1.3x" (= 832x1216 tall first pass), CFG 7, DPM++ 2M SDE, 50 steps; 3 of 7 start "(score_9,score_8_up,score_7_up:0.5)";
    6 of 7 negative "score_1,score_2,score_3"; prompts use tags like "photo (medium)", "1girl".
- Not checked by Claude (helper's reading only): bigASP article 8423 "10% of the time" tag-only captions (needs sign-in);
  LUSTIFY article 6651 (Pony/Illustrious first pass, LUSTIFY finish; his cowgirl example "girl on top, riding penis,
  cowgirl position" at CFG 4.5); a bigASP user: "quite unreliable at conjuring specified positions"; clip skip -2 = ComfyUI's
  SDXL default layer.
- Differences from our settings (facts): CFG 7 (bigLust maker) vs 2-3 (bigASP v2 maker); sgm_uniform vs Karras/Exponential;
  no score tags / no score negative for bigLust in our runs; landscape 1216x832 vs the maker's tall 832x1216; our pose
  words "sex cowgirl style" vs the trained phrases "cowgirl position" / "straddling a man" / tags girl_on_top.

## 14. Research: Portrait Master's seed, beyond Reddit (user: "There has to be more community research on this. So you
can't use reddit; find other sources.") - nothing changed
- Full findings with quotes and links: `logs/portrait_master_seed_research_2026-10-07.md` (research helper).
- Checked by Claude in the installed git history: 211 commits; `git log --all -S "random.seed"` finds no commit that ever
  added a random.seed. Commit eaf6e04 (2025-09-14, "Doc update") removed "To enable the casual generation options, connect
  a random seed generator to the nodes." and added "- **Seed Control**: Connect a seed input for reproducible
  randomization". Commit d774eb5 = "Version 2.6" (2024-02-21), where the helper found the seed input arrived.
- Helper's reading (not re-checked): all 58 issues/PRs and 82 comments - none reports picks changing with a fixed seed;
  #28 asks for the same person across pictures, no reply; #39 the developer blames the model for similar faces. 222 forks -
  none seeds the picks (ZHO-ZHO-ZHO's Chinese version has no random features; zeus-onl's fork only fixes the seed box
  showing NaN). Civitai article 3405 predates the seed. ComfyUI docs (docs.comfy.org/custom-nodes/backend/server_overview):
  nodes re-run only when an input changes; best practice is a seed input "so that the user can control reproducibility".
- Could not be read: YouTube descriptions, comfyai.run (redirects), instasd.com (blocked).
