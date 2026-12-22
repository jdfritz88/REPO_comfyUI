# Session record - 2026-10-08 (REPO_comfyUI) - full detail

One log for the day. Changes also go in the Face Test rule book v02 (settings only) and the chart
(https://claude.ai/artifact/NAQhG58j7QcaQojLjHgYGJ). Yesterday's record: `session_2026-10-07_full_record.md`.

## 1. bigASP: no Pony face files (user: "For bigAsp, lets not use pony loras")
- v02: bigASP does not run settings E-H (susana_head_sdxl_pony, susana_head_body_sdxl_pony, Physical first and Scene
  first, every scene version), like bigLust. bigASP trained-face sheet: 16 tests.
- New totals: 400 tests (was 416), 1,600 pictures (was 1,664), about 10 hours.
- New running numbers: sheet 1 bigLust T1-T16; 2 bigASP T17-T32; 3 CyberRealistic Pony T33-T64; 4 DreamShaper T65-T96;
  5 LUSTIFY T97-T128; 6 Realism Illustrious T129-T160; 7 RealVisXL full T161-T192; 8 RealVisXL Lightning T193-T224;
  9 ArienMix T225-T256; random sheets 10-18: bigLust T257-T272, bigASP T273-T288, CyberRealistic Pony T289-T304,
  DreamShaper T305-T320, LUSTIFY T321-T336, Realism Illustrious T337-T352, RealVisXL full T353-T368, RealVisXL Lightning
  T369-T384, ArienMix T385-T400.
- Rule book v02 (script `bigasp_no_pony.py` in the scratchpad): differences item 4 "bigLust and bigASP"; item 6 T1-T400;
  section 3 note; Settings "Face files" row; 5.1 row 3 "Pony (not bigLust, not bigASP)" x4; 5.2 "bigLust and bigASP A-D,
  16"; 5.3 table regenerated; 5.3 example now sheet 3 (T33-T64) and sheets 1/2/10; totals; section 7 example 3-33-1; flow
  "bigLust and bigASP: settings E-H are not run"; order T1-T400. Checked: no "416" or "1,664" left in the rule book.

## 2. Chart: working copy lost, grid bug found and fixed
- The scratchpad was emptied when the date changed; `face_test_chart.html` was gone (only `bigasp_no_pony.py`, `lm_sandbox`
  were left). The chart part of the script failed (FileNotFoundError) after the rule book part had been written.
- Read the live chart (version 13) back with the Artifact tool. Found a bug from yesterday's renumbering edit: the line
  `const L = "ABCDEFGHIJKL";` came AFTER the first line that used L, so in the browser the script stopped there (a const
  used before its line) and the main grid, the example caption and the model table did not draw. `node --check` only checks
  spelling, so it passed.
- The chart's working copy now lives in the repo: `logs/face_test_2026-10-06/face_test_chart.html` (rebuilt from the live
  version). Fixes: `const L` moved to the top; the sheet table is now built by the script from the model list (16 trained
  tests for bigLust and bigASP, 32 for the rest, 16 random each); row 3 "Pony (not bigLust, not bigASP)"; row 4 settings
  E-H "1.0" (bigLust does not run them); counts 400 / 1,600 / about 10 hours; changes row 7 added; example 3-43-2 (T43 =
  CyberRealistic Pony, v03 scene, setting C); "Models (all run T1-T48)" heading -> "Models"; footer "(T9-T12 and their
  copies)" -> "(settings I-L)"; dates 2026-10-07 added to the 08:39 / 08:56 notes.
- Checked by running the script with a stand-in page in node: the sheet table reads T1-T16 ... T385-T400; the grid has 48
  columns (480 characters of headers); the example caption draws. Published as version 14.

## 3. bigASP v01 sheet: T1 and T2 pictures 2-4 (user: "For bigASP even T1 row 1 images 2-4 are distorted." then "For
bigASP even T1 row 2 images 2-4 are distorted.") - looked, nothing changed
- Pictures 2-01_00002..4 and 2-02_00002..4 (head file, plain SDXL family, cleaned scene): smeared bodies and printed text
  lettering in the picture: "85/Lorasucathen.com" (2-01 #2), "...Lorasuna" (2-01 #4), "85 ...mmontan.Girl . 4" (2-02 #3),
  "Lorasuaan / 8/5 /5mm /Lo+ Girl" (2-02 #2), "58-...mm..." (2-02 #4). The letters spell pieces of words in the prompt:
  the trigger word "lorasusana", "85mm", "girl". Picture 1 of each row is clean.
- Settings used for bigASP in v01 (from its preset `user/default/portrait_presets/ksampler/bigasp_v20.json`): dpmpp_2m_sde,
  karras, 40 steps, CFG 3.0 - the bigASP maker's own range; starting words "score_7_up" were sent first.
- Earlier fact (2026-10-05, Realism Illustrious): printed text in pictures came from the face file's picture-making part
  (its training frames carry "Day 15/16").

## 4. bigASP v01 sheet: T4-T8 (user: "For bigAsp T4 through T8 images 1-4 are destroyed.") - looked, nothing changed
- What those tests were (runs.json): T4 = head+body file, plain SDXL family, Scene first; T5/T6 = head file, Pony family;
  T7/T8 = head+body file, Pony family. T5-T8 are the Pony-file tests already removed for bigASP in v02 (section 1).
- Seen: T5-T8 all four pictures smeared, colour blocks, printed lettering ("AMOND YEAR GIRL", "ALLOMOD GIS GIRL",
  "85 ...") - pieces of "large almond eyes", "eighteen year old girl", "85mm". T4 (plain SDXL head+body): no colour blocks
  or lettering seen at thumbnail size; picture 1 a man in a white shirt holding her standing, picture 2 her bent back
  with the man, picture 3 her sitting with his hands on her, picture 4 lying on a couch with the man. The user's eye is
  the judge; this is only what is visible.
- T4 stays in v02 (plain SDXL file); no change made.

## 5. bigASP v01 sheet: T9 (user: "BigASP T9 is not distorted but ignores the scene prompt") - looked, nothing changed
- T9 = random face, 4c Base Character, Physical first. Words sent: "score_7_up, (slovakian and north korean woman
  18-years-old :1.15), (slim:1.2) body, medium breasts, athletic butt, (surprised expression:1.5), square with sharp jaw
  face-shape, (shoulder length straight hair style:1.05), (platinum hair color:1.05), (medium hair length:1.05),
  (disheveled:0.5), (eyes details:0.4), (iris details:0.35), circular pupil, hetero, 1girl, 1boy, sex cowgirl style, ...".
- Seen T9: no distortion; her mostly alone facing the camera, wide-eyed with open mouth (the "surprised expression:1.5");
  picture 2 a clothed man beside her. No cowgirl position. T10 (same words, Scene first): picture 4 shows a man under
  her; picture 2 two women. T11/T12 (4d): close-ups of breasts and body, picture 4 of T12 a sex act.
- Counted with ComfyUI's own tokenizer: in bigASP T9 "cowgirl" is word-piece 77, i.e. in the SECOND 75-piece chunk
  (chunks 75 + 44). bigASP T1: piece 48, chunk 1; T10: piece 17, chunk 1; T11: piece 52, chunk 1. bigLust T9 had it in
  chunk 1 - bigASP's prompt starts with "score_7_up, " which pushes it over. ComfyUI encodes each chunk on its own and
  joins them (comfy/sd1_clip.py). No source checked yet on whether words in the second chunk count less.

## 6. bigASP v01 sheet: T10-T20 (user: "BigASP T10-T20 most images are either destroyed or have mutations.") - looked,
nothing changed
- What they were: T10 random 4c Scene first; T11/T12 random 4d; T13-T16 v03 scene, plain SDXL files (head P/S,
  head+body P/S); T17-T20 v03 scene, Pony files (removed for bigASP in v02).
- Seen T13-T16 (plain SDXL, kept in v02): bodies mostly whole, but printed lettering in several pictures spelling prompt
  words: "Orgasm Girl" / "85. Organsm Grl" / "Oygsma G1 1" / "...gasnisa.com" / "85 (8mm ... orgasm ...)" - pieces of
  "orgasm expression", "85mm", "lorasusana", "girl". T17/T18 (Pony): smeared, colour blocks, large lettering
  ("ORGASMI", "ORGASYM", "EIGHTEN YEAR GIRL").
- Pattern on bigASP (T1, T2, T13-T16, plain SDXL files): pictures 2-4 often carry lettering made of prompt words;
  picture 1 is clean in each of these rows. Source of the lettering not tested.

## 7. User's bigASP verdicts (v01 sheet 2), word for word, and the combined table
- Earlier today: "For bigASP even T1 row 1 images 2-4 are distorted." / "For bigASP even T1 row 2 images 2-4 are
  distorted." / "For bigAsp T4 through T8 images 1-4 are destroyed." / "BigASP T9 is not distorted but ignores the scene
  prompt" / "BigASP T10-T20 most images are either destroyed or have mutations."
- Then: "BigASP Seems to tolerate face generator T21-T24; T25-T8 it seems to like danburoo tags; T29-T32 hates pony;
  T33-34 followed the scene prompt; t35-36 ignored the prompt; t37-40 only image 1 resembles the face lora sort of;
  41-44 destroyed; 45-46 ignored scene prompt; 47-48 some mutation, only image 1 followed the prompt. Combine these with
  the other bigASP and sort by face lora type, portrait master base vs face gen and problem commonality"
- Record check: in v01, T21-T22 were 4c Base Character and T23-T24 4d Face Generator (v03 scene); "T25-T8" read as
  T25-T28 (Danbooru, plain SDXL files). Both told to the user.
- Combined (sorted by face source): plain SDXL head T1-T2 distorted, T13-T14 destroyed/mutation (+lettering seen),
  T25-T26 likes Danbooru, T37-T38 weak likeness; plain SDXL head+body T3 no note, T4 destroyed, T15-T16
  destroyed/mutation (+lettering), T27-T28 likes Danbooru, T39-T40 weak likeness; Pony T5-T8, T17-T20, T29-T32, T41-T44
  destroyed/hates; 4c T9 scene ignored, T10 destroyed/mutation, T21-T22 tolerates, T33-T34 followed scene, T45-T46
  scene ignored; 4d T11-T12 destroyed/mutation, T23-T24 tolerates, T35-T36 scene ignored, T47-T48 mutation, only
  picture 1 followed.
- Common threads given: Pony files fail in all 16; Danbooru the only version with no problem for the plain SDXL files and
  scene followed by 4c; cleaned/v03 break the plain SDXL files (with lettering); sentences weak likeness; scene ignored is
  a random-face problem; picture 1 often the exception.
- Nothing changed in the workflow, rule book or chart (no decision made).

## 8. bigASP findings log (user: "log the Bigasp findings in a new log for today.")
- Written: `logs/face_test_2026-10-06/bigasp_findings_2026-10-08.md` - how bigASP was run in v01, the user's verdicts word
  for word, the combined table by face source, common threads, facts checked (lettering, word chunks, training word
  counts, maker's weaknesses), and what is already decided for v02. No workflow / rule book / chart change.

## 9. "Face Test attempt #01 results and troubleshooting" + bigASP investigation (user: "Create a new md call Face Test
attempt #01 results and troubleshooting. Add the biglust and ASP issues (check the logs and face test rule book and this
chat) and any solutions or decisions. you need to investigate why BigASP T1 and T2 had problems if they are the base
tests. And why Bigasp can work with portrait master base and generator but not the scene prompt. add to the rule book
for investig" - message ends there)
- Written: `logs/face_test_2026-10-06/Face Test attempt #01 results and troubleshooting.md` (bigLust, bigASP, Portrait
  Master seed, attempt #02 decisions, pointer to the investigation).
- Investigated without new pictures:
  - Text encoders vs SDXL base (`face_test_2026-10-06/te_drift_bigasp.py`, result `te_drift_bigasp.json`; measure =
    norm of difference / norm of base, so bigLust's numbers differ a little from research_notes' 2026-10-05 measure):
    bigASP CLIP-L layers 0.162, CLIP-L word table 0.149, CLIP-G fc1 0.0, CLIP-G word table 0.0; bigLust 0.111 / 0.100 /
    0.014 / 0.001.
  - Face files' own records: all four "Stable Diffusion XL 1.0 Base LoRA", modelspec.resolution 1024x1024, dates
    2026-09-18 (head_body_sdxl), 09-27 (head_sdxl), 09-28 (both Pony), 3,177 parts each of which 795 text-encoder parts.
  - Job diff bigASP T1 vs T9 (from face_test_run.make): face shelf strength 0.4 -> 0.0; mode trained -> random; repaint
    switch True -> False; passes 1-3 on -> off; 7g Summary Signal "score_7_up, (lorasusana:1.1)" -> "score_7_up";
    7g Physical cleaned words -> Portrait Master's marker. Scene the same.
  - T25 words: "score_7_up, (lorasusana:1.1), skinny, completely nude, perky breasts, drooling, saliva trail, hetero,
    1girl, 1boy, sex, cowgirl position, girl on top, hands on another's waist, nipple tweak, photorealistic, photo
    (medium), window, sunlight" - none of the phrases that appeared as lettering.
  - "cowgirl" word-piece in every bigASP random test: T9 77, T10 17, T21 78, T22 17, T23 52, T24 17, T33 74, T34 18,
    T35 53, T36 18, T45 82, T46 21, T47 56, T48 21.
- Rule book v02: new section 10 "Investigation tests (proposed, not run)": 10.1 I1-I7 (base = attempt #01 T1), 10.2
  J1-J5 (base = attempt #01 T9). Read the cut-off "add to the rule book for investig" as "add the investigation to the
  rule book".
- Chart: investigation note added (see below).
- Chart: new table "Investigation tests - bigASP (proposed, not run)" (I1-I7, J1-J5) above "Result sheets"; script run-checked in node (grid draws, 18 sheet rows).

## 10. Investigation taken out of the rule book and chart (user: "the message was meant to be deleted. Do not add to
the rule book for investigating. investigation will be monitored by the troubleshoot md; the rule book will run the
test. Keep the rule book clean from non-flow and non-rules.")
- Rule book v02: section 10 "Investigation tests (proposed, not run ...)" removed entirely (sections now Differences,
  1-9). Checked: the word "Investigation" no longer appears in it.
- The same I1-I7 / J1-J5 tables moved into `Face Test attempt #01 results and troubleshooting.md` section 5
  ("Investigation (proposed, not run - waiting for the user's go-ahead)", 5.1 and 5.2), which now says it tracks the
  investigation and the rule book only runs the test.
- Chart: the "Investigation tests - bigASP" table removed; republished (version 16).
- Memory: `rule-book-flow-and-rules-only.md` + MEMORY.md line.
- Not touched, raised to the user as a question: the rule book's "Differences from v01" list and section 8 "Facts the
  tests depend on" are neither flow nor rules.

## 11. Keyword nodes (user, answering "Which bigLust keywords should go into the hints chart?"): "4: 1 but the full
exhuastive list by position; 2: in a new node beneath the Poses and Positions node." Then: "renumber those nodes because
the other models will likely follow."
- Read as: a "Poses and Positions" node with the full, exhaustive pose/position list grouped by position, and beneath it
  a second new node with the most-used words of each other kind (option 2: expressions, body, camera/framing, light);
  both are workflow nodes for every model (showing the loaded model's words), bigLust filled first; the STEP letters are
  re-done. Shown only for the loaded model, checked by the existing 7c WATCHER (earlier request).
- Started (no workflow change yet): `logs/biglust_keywords_2026-10-08/` - bigasp_phrases.csv (37,508 rows, gist
  26f4da885cc61bede13b3779b81ba300 "n-grams-filtered.csv") and bigasp_tags.csv (2,256 rows, gist
  0243de0d232a90dcae5e2f47d844f9bb "tag-counts-v2.csv"), downloaded 2026-10-08; `sort_positions.py` ->
  `positions_sorted.json`, 16 groups (cowgirl 32 phrases + 5 tags, reverse cowgirl 0 + 1, missionary 461 + 10,
  doggystyle 227 + 8, prone 51 + 3, spooning 32 + 1, standing sex 13 + 8, sitting 603 + 10, kneeling 192 + 4, oral
  114 + 8, lying 1,024 + 5, standing/leaning 663 + 10, hands/grip 53 + 8, facing 242 + 9, camera angle 76 + 7, sex
  general 227 + 19). Known to fix: reverse_cowgirl_position also lands in the cowgirl group; other sources (people who
  studied the model) not gathered yet.
- Asked the user where the two nodes go (it decides the re-lettering).

## 12. Built: STEP 7c Poses and Positions, 7d Other words; STEP 7 re-lettered (user answers above, then: "Then do the
same for bigASP. If that model is selected then the devlopers full pose and postion list in one node, and the rest in
another. use the existn group 7 node watcher to confirm  the nodes update according to the chose model. These nodes
should be read only but the the edit/save package." and, to "Where do the two new nodes go in STEP 7?", answer "1" =
right after 7b Hints)
- Backups first: `_backups/keyword_nodes_reletter_2026-10-08/` (v03 + the 10 code files + CLAUDE.md).
- Server (`freedom_checkpoint_prefix/__init__.py`): node classes FreedomKeywordsPoses ("STEP 7c Poses and Positions") and
  FreedomKeywordsOther ("STEP 7d Other words") - no inputs/outputs, never run; routes GET /freedom/ckptkeywords/entry
  (ckpt, part=poses|other) and POST /freedom/ckptkeywords/save (refuses unknown part, no model, unknown checkpoint);
  store user/default/checkpoint_keywords/<model>.json {checkpoint, poses, other, sources}; atomic write (.tmp + replace).
- Page (`web/keywords_panel.js`, new): read-only chart, source line, EDIT / SAVE (no auto-save, buttons never disabled,
  refusal blinks the box), follows STEP 1c's ckpt_name every 700 ms; window.__freedomKeywords.check() for the WATCHER.
  Box heights: 7c 520 px (was 560 - first version ran 20 px under 7d's title), 7d 340 px.
- WATCHER (`web/checkpoint_prefix.js`): new watchKeywords() part: "7c/7d: show <model>'s words. Checked." / "(none saved
  yet for 7c, 7d)" / red "7c/7d: PROBLEM - ... not showing <model>'s words yet."
- Words: `logs/biglust_keywords_2026-10-08/write_keyword_files.py` wrote checkpoint_keywords/bigasp_v20.safetensors.json
  and bigLust_v16.safetensors.json (never overwrites): poses 4,141 lines (16 groups, every matching phrase and tag, most-
  used first), other 245 lines (top 60 each of expressions/face 931 matched, body 7,105, camera and framing 2,396, light
  3,310). sort_positions.py fixed so reverse_cowgirl_position is only under "Reverse cowgirl". Source line on each.
- Re-lettering (old -> new: 7c->7e, 7d->7f, 7e->7g, 7f->7h, 7g->7i), script `logs/_reletter_step7_2026-10-08.py`:
  model_adder.py 5 strings, checkpoint_picker.js 2, checkpoint_prefix.js 1, __init__.py 3 (+ the hints save log line now
  shows the new letter via HINT_SHOWN_AS; internal hint keys "7c".."7f" unchanged so saved hints still load),
  portrait_control __init__.py 1, prompt_slots/nodes.py 15 (+ the nationality-mix log line now says STEP 7i),
  pm_display.js 1, prompt_slots.js 11. All files passed node --check (module) / py_compile.
- v03 (`logs/biglust_keywords_2026-10-08/edit_v03_step7.py`, then a second fix): titles 47 -> STEP 7e Summary Signal,
  51 -> 7f Scene, 52 -> 7g Physical, 55 -> 7h Don't-want, 53 -> 7i FINAL; notes 15 (letters, a short 7c/7d paragraph, the
  final-prompt order and random-face lines brought up to date), 18 (WATCHER in 7e), 48 (the final prompt, 7i, writes the
  nationality mix); new nodes 56 (7c, pos 5150,1500, size 950x750) and 57 (7d, pos 5150,2300, size 950x550); 7b moved
  to 5150,1300; STEP 7 group height 2650 -> 2900; last_node_id 57. First placement (7c at 1350) overlapped: 7a's note
  draws ~1,080 units tall on screen (saved size 350) and the first, longer 7a paragraph pushed it over 7b - the paragraph
  was shortened and 7b-7d moved down. Compare with the backup: only nodes 15, 18, 47, 48, 50 (pos), 51, 52, 53, 55 and
  the new 56, 57 changed, plus last_node_id and the STEP 7 group.
- Checked in Claude's own tab (launch-page hop, Workflows panel; closed without saving; v03 file time unchanged by the
  tab): Realism Illustrious loaded -> both nodes "for realismIllustriousBy_v55FP16", empty, WATCHER "(none saved yet for
  7c, 7d). Checked."; switched to bigasp_v20 -> 4,141 / 245 rows, source line, WATCHER "7c/7d: show bigasp_v20's words.
  Checked."; bigLust_v16 the same with its own source line. Drawn heights after the fix: 7a 100-1181, 7b 1300-1480,
  7c 1500-2280, 7d 2300-2880 (group to 2900) - no overlap; screenshot looked at.
- ComfyUI restarted 22:08 with `--listen 127.0.0.1,100.65.32.118` (as the launcher does), logs comfyui_2026-10-08_2208_*.
- Rule book v02, chart and CLAUDE.md re-lettered (rule book 15 letters, chart 8; CLAUDE.md current-behaviour lines +
  a new STEP 7 layout note; dated history kept with its own letters). Chart republished; its script run-checked in node.

## 13. Research: repeatable random prompt picks (user: "investigate on the internet! thats the point of the tests!!! do
not assume, do not guess, do not rely on memory or logs." about the Portrait Master random-features question)
- Research helper -> `logs/random_prompt_reproducibility_research_2026-10-08.md`. Checked by Claude: Impact Pack
  wildcards.py line 541 `random.seed(seed)` inside process(); Portrait Master git status clean except
  `lists/age_list.txt`; v03 Portrait Master seeds all "randomize" (25: 1659, 26: 1842, 27: 1473, 28: 794, 31: 354).
- `git diff lists/age_list.txt`: "+16", "+17" added above "18" (file's last commit 2024-07-13; the change is local, not
  the developer's). v03 4c age "18", 4d age "18" (not random). Told the user ages under 18 must never be selectable in
  this workflow and recommended deleting the two lines; waiting for the yes. Claude will not run any test where an age
  under 18 could be picked.
- Summary added to the troubleshooting md section 6. The open question's options were updated with the new facts.

## 14. Age list (user: "2 already deleted", to "Should I delete the added "16" and "17" lines ...?")
- Checked: `comfyui-portrait-master` git status clean; lists/age_list.txt starts "18, 20, 22" - the developer's list.
- ComfyUI restarted 23:41 (Portrait Master reads its lists at start-up); logs comfyui_2026-10-08_2341_*.
- Checked after the restart: ComfyUI's own list of 4d's age choices starts as shown below (object_info).
  ComfyUI 4d age choices: ['-', 'random 🎲', '18', '20'] under 18: []
