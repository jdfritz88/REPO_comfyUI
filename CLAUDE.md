# REPO_comfyUI — working notes for Claude

## Speak in middle school language for adults

Moved to the root `F:\Apps\freedom_system\CLAUDE.md` on 2026-10-11, at the user's instruction,
so every repo sees it. Do not copy it back here.

## Face tool: moved to REPO_face (user, 2026-09-30)

The face tool (`face_training/`, its data `_face_profiles/` and `_face_runs/`, and its
logs) is now the app **Face N the Crowd** in `F:\Apps\freedom_system\REPO_face`. Its
rules, including "read `codex/Users_Rulebook_Face_Tool.md` first", live in that repo's
CLAUDE.md. The finished face LoRAs still land here in `models\loras\faces\`, which the
face shelf reads.

## Node-group layout: description, then packages, then the panel (user, 2026-09-26/27)

**These are GUIDELINES, not fixed rules (user, 2026-09-29).** They give the usual
order, but Claude adjusts each node group as needed so its nodes read in natural
order - a group with extra nodes (hints, notes, a second panel) simply gets the
next letters in the order a person reads them. Do not force a group into the
pattern below, and do not skip or reserve letters to make it fit. When a group
changes, re-letter it top to bottom in natural order. This file is not static:
update these guidelines whenever the user refines them.

**Hints count as description-type notes.** Anything that explains or advises
(a description, a hint box, the checkpoint hints, the "7b Summary Signal" box)
goes right after the group's description, in reading order. Example the user
gave for STEP 7: 7a description, 7b Summary Signal, 7c the next hint (the
checkpoint hints), then the rest of the group follows on.

The usual order, as a starting point:

Every workflow step (node group) where the user clicks, types or picks something
follows this order, going forward. Think of it like a form: first the
instructions, then the buttons that fill or reset the form, then the form itself.

- **Column 1, top to bottom:**
  - **#a — the description note.** What this step does and why it matters.
  - **#b — switches, or the preset / reset / save packages.** The on/off
    switches and the buttons that load, save or reset settings.
  - **#c — the control panel itself.** The shelf, the dials, the prompt boxes —
    whatever the user actually works with. (The user wrote "#v"; they confirmed
    on 2026-09-27 that they meant #c.)
- **The next column repeats the same order with the next letters:** #d
  description, #e switches or packages, #f panel — then #g, #h, #i, and so on.
- **The prompt saver/loader and the phrase saver/loader are separate** — not one
  shared package. In STEP 7 they already were separate nodes; the user chose
  (2026-09-27) to keep them as they are and only re-letter them (see below).
- Node titles start with the step number and letter, with no "STEP" in front, e.g. `3a  -  ...`, `3b  -  ...`;
  node group (frame) titles are `Group <number> - ...` (user, 2026-12-02, Q248 = 1; Jump on the Run bar reads the
  label at the start of the title). Older workflows and older notes below still write `STEP 3a`. STEP 3 in `Freedom_bigLust_SDXL v09.json` was the first step laid out this way
  (3a note, 3b face shelf with its recipes package kept inside, 3c face LoRA
  stack — the user chose to keep recipes inside the shelf node).
- STEP 6 (Freedom_SDXL_v02, user 2026-10-01): 6a info note, 6b "Hints" note ("n/a" for
  now, like 7b), 6c the general LoRA stack (FreedomLoraStack). Its All OFF | All ON are two
  separate buttons: green on the side every row is on, both gray when the rows are mixed.
  Record: `logs/session_2026-10-01_full_record.md`.
- Every box in a STEP frame carries its letter, even a frame with one box (user, 2026-10-01,
  "I keep asking"). Freedom_SDXL_v02: 2a, 5a, 8a/8b, 9a/9b, 10a/10b added. The boxes in the
  "BEHIND THE SCENES - plumbing" frame stay WITHOUT letters - they are the "don't touch"
  boxes (user, 2026-10-01, answer 3). Do not letter them or ask again.
- STEP 7 (v09, user 2026-09-27): its save/load buttons live inside its panels,
  so each column is only a note and a panel. The user chose plain lettering with
  no gaps: 7a description note, 7b prompt boxes, 7c phrase note, 7d phrase node.
  The prompt and phrase nodes themselves were kept as they are (already
  separate). This is STEP 7's choice, not a rule for every step.
  Since 2026-09-29 (Q72 = 1) the checkpoint front-text node IS "7b Summary Signal"
  (one node: the model's own text, then the user's words, all on page 1). STEP 7
  now reads 7a description, 7b Summary Signal, 7c prompt boxes, 7d phrase note,
  7e phrases. When the checkpoint hints are built they go in as 7c and the
  letters after them move down. Record: `logs/summary_signal_2026-09-29.md`.
  **Since 2026-09-30 (user, Freedom_SDXL_v01):** the Prompt Watcher is its own node,
  7b (FreedomPromptWatcher, screen only - no inputs/outputs, never run by the server,
  filled by the page after each run). STEP 7 now reads 7a description, 7b Prompt
  Watcher, 7c Summary Signal, 7d prompt boxes, 7e phrase note, 7f phrases. The
  Summary Signal keeps its own "At the last run" line.
  **Later on 2026-09-30 (user) - STEP 7 split:** 7a "What you want" note, 7b "Hints"
  note ("n/a" for now), 7c Summary Signal (each section its own adjustable field + green
  button), 7d Scene Prompt (FreedomScenePrompt, was "everything else"), 7e Physical
  Description Prompt (FreedomPhysicalPrompt), 7f FINAL COMBINED PROMPT
  (FreedomFinalPrompt: read-only, closed to mouse and keyboard, watcher line, Prompt
  Watcher field beneath). Each prompt box has a big green "Update the FINAL COMBINED
  PROMPT" button; nothing updates by itself - with THREE exceptions (user, 2026-10-06): switching
  STEP 2's face source (trained / random / off) or Portrait Master's pair (4c Base Character /
  4d Face Generator) updates 7i by itself, the same as pressing 7g's green button; and when the
  trigger words change (a LoRA row on/off, a linked dial), 7i's trigger words follow by themselves
  (`prompt_slots.js` autoOnSwitch); and in random face Portrait Master's words follow every Portrait
  Master dial change by themselves (see below). The STEP 7e WATCHER line checks them (red PROBLEM).
  **Random face (user, 2026-10-06, built the same day):** Portrait Master's words ARE the Physical
  words. 7g shows them read-only (your typed Physical words are kept, hidden, and come back in
  trained face); 7g's button says "Update now from Portrait Master's dials" (green like the others since 2026-11-02; was yellow); 7i's Physical
  spot holds Portrait Master's marker (shows the current words, the real ones are written at Run),
  so the blue order button moves them in front of or behind the Scene. Portrait Master has no row in
  7e. Code: `prompt_slots.js` liveParts/joinParts/greenButton/switchCheck, `pm_display.js`,
  `nodes.py` join_final (older saved layouts with the marker in the face or Summary Signal part still
  leave the typed Physical words out). Record: `logs/face_test_2026-10-06/face_test_log.md` section 24.
  **Trigger words (user, 2026-10-06):** every source that sends one lands inside the Summary Signal
  (7e), one row each, after the model's starting words and before your own words - her face
  trigger "(lorasusana:1.1)" with 5 number boxes (word weight = 3b trigger weight, face file
  strength = 3b strength, passes 1-3 = 3c), each LoRA bank row that is on and whose LoRA has a
  trigger word as "(word:row strength)" with one box = that row's strength (6c). (Portrait
  Master's words were a row here until the random-face rewiring above.) Boxes are linked both ways to their
  dials; double-click a box to change it; no save buttons. A source switched off: its row is gone
  and its word is not sent. Rule: brackets only for things with an adjustable setting (ComfyUI reads
  plain brackets as 1.1 - `comfy/sd1_clip.py:348-366`). Code: `prompt_slots.js` triggerRows(),
  `checkpoint_prefix.js` renderTriggers(), `freedom_prompt_slots/nodes.py` join_final (Portrait
  Master's marker inside the Summary Signal part is filled at Run).
  **The 4c/4d "Active of the pair" switch is on 4b only** (below 4b's text, above its presets;
  user, 2026-10-06), no longer on 4c and 4d. Order: Summary Signal (with trigger words), Physical
  (Portrait Master's words in random face), Scene - the blue button swaps the last two. At Run the
  engine gets exactly what the final box shows (random-face: Portrait Master's words fill their
  marker at Run). The
  phrase shelf and its note were taken out of the workflow (code kept). The separate
  Prompt Watcher node and FreedomPromptParts are gone from the workflow (code kept).
- **STEP 7 since 2026-10-08 (user, answer 1):** 7a "What you want" note, 7b Hints note, **7c Poses and Positions**
  (FreedomKeywordsPoses) and **7d Other words** (FreedomKeywordsOther) - screen-only nodes in column 1 under 7b, read-only
  with EDIT / SAVE, showing the LOADED model's words (7c: the developer's full pose/position list grouped by position, with
  how many training pictures used each word; 7d: the most-used words for expressions, body, camera and framing, light),
  one file per model in `user/default/checkpoint_keywords/` (bigASP and bigLust filled from bigASP 2's developer lists);
  then 7e Summary Signal, 7f Scene, 7g Physical, 7h Don't-want, 7i FINAL COMBINED PROMPT. The WATCHER line (in 7e) checks
  that 7c / 7d show the loaded model. The hints files keep their old internal keys "7c"-"7f" (shown as 7e-7h). Older
  notes above use the letters of their own date. Code: `freedom_checkpoint_prefix/web/keywords_panel.js`; record:
  `logs/session_2026-10-08_full_record.md`.
- **STEP 7 since 2026-10-30 (user, Q36-Q44):** "Summary Signal" is renamed **"Positive Summary Signal"** (7e). A new
  **7h Negative Summary Signal** (FreedomCheckpointNegativeSignal) sits above the Don't-want box: the loaded model's own
  don't-want words (`user/default/checkpoint_negative/`), locked, then your words, with the same buttons as 7e (Edit /
  Save / Cancel / Delete / Save as + green button). Letters now: 7e Positive Summary Signal, 7f Scene, 7g Physical,
  7h Negative Summary Signal, 7i Don't-want, 7j FINAL COMBINED PROMPT (hints keys unchanged). Both Summary Signal boxes
  hold page 1 (75 places) and have an **overflow box** right beneath for 75 more; it only gets words when the box above is
  full (cut at a whole phrase, `/freedom/summary/split`). Order in 7j: Positive Summary Signal + overflow, then Physical /
  Scene; DON'T WANT = Negative Summary Signal + overflow, then 7i. Empty places on page 1 are filled by the next words as
  ComfyUI does (no marker, Q43 = 3). The people words "solo, alone, ... extra person" are NOT in the model lists any more -
  they live in the Don't-want box (Q38); Add model writes them only into its 7i shelf preset. Record:
  `logs/summary_signal_build_2026-10-30.md`, backups `_backups/summary_signal_build_2026-10-30/`.
- **Do NOT create new workflow versions** (user, 2026-10-01: "you need to stop creating new
  versions"). Changes go into the current workflow file (now `Freedom_SDXL_v04.json` - user,
  2026-11-07: "We are on v04"; v04 = a copy of v03 made that day for the 1c card look. Earlier: v03 from
  2026-10-03, v02 with Realism Illustrious v5.5). Changes go only into the current file; older versions
  stay as they are - do not ask whether they should change too, and do not test, compare with or mention
  them (user override, 2026-11-07: "override stop thinking about v03"). This
  replaces the old rule "layout changes go into a new version". Because the user may have that
  workflow open: first check their tab read-only, close the workflow there if it holds no unsaved
  changes (if it does, stop and tell them), back the file up to `_backups/`, then edit it.

## v05 = v04 + STEP 12, the DDLC lifelike batch (user override, 2026-11-16)

- The user asked for it by name: "take the current comfyui workflow04 and create 05. YES this will be new work flow"
  (an override of the "Do NOT create new workflow versions" rule above, for this case). v05 is built by
  `workflow_tools/make_v05_ddlc_lifelike.py`: v04 unchanged + STEP 12 (32 boxes, 12a-12af, each with a hidden
  `properties.freedom_ddlc_role` tag). `workflow_tools/ddlc_lifelike_batch.py` reads STEP 12 of the saved v05 and
  turns the Doki Doki AI Club demo's 153 looks into lifelike photos (Qwen-Image-Edit 2511 + Anything2Real 2601 A +
  Lightning 4-step, BiRefNet background removal), into the game and `F:\Chest\DDLC\assets`.
- The Qwen LoRAs live in `models/loras/qwen_image_edit_2511/` (Add LoRA refuses non-SDXL LoRAs - its own checker read
  them as `base: unknown`), BiRefNet in `models/background_removal/`. Record: `logs/ddlc_lifelike_2026-11-16/RECORD.md`.
- Story scenes (same day): box **12ag** (role `scene_end`, added in place by `workflow_tools/add_v05_scene_box.py`) +
  `ddlc_scenes_inputs.py` / `ddlc_scenes_batch.py` turn the original game's 35 story scene versions (game/images/cg) into
  lifelike 1280 x 720 photos with the room kept (no background removal), into `F:\Chest\DDLC\assets\scenes`.

## DDLC no-clothes set: its two books (user, 2026-11-27)

The no-clothes set (v05 STEP 12, Qwen-Image 2.1 and its nude add-on) has two books. How they are read and changed is in
the main `CLAUDE.md`, under "User Rulebook and Claude's playbook".

- **User Rulebook:** `codex/Fashion_Nude_Rulebook.md` (Fashion Nude Rulebook).
- **Claude's playbook:** `codex/Claudes_Fashion_Nude_Playbook.md` (Claude's Fashion Nude Playbook).
- **The code its playbook describes:** `custom_nodes/freedom_picture_conversion/sansclothes.py`,
  `logs/ddlc_nude_redo/set_v05_words.py`, v05's STEP 12, the STEP 12b note and the TO_nude word template.

## v04: 1c's card look on every box (user, 2026-11-07, Q113 = 4, Q115 = 2, Q114 = 1)

- Only a workflow whose file has `extra.freedom_card_look = 1` (Freedom_SDXL_v04) gets it; every other workflow looks
  as before. Code: `custom_nodes/freedom_checkpoint_prefix/web/card_look.js`.
- ComfyUI's own settings and the notes are shown by our cards; the real setting stays in the box (hidden with
  `options.hidden`, value kept, saved and sent at Run). No style rule aimed at ComfyUI's own page code (the user wants
  it "Comfy-developer-update friendly"). A script that takes a setting over must set its type to "hidden" so the card
  steps back. 1c is the model and is left as it is.
- Our panels get the card look on their current layout; buttons keep their own colors and a part that glows, blinks or has its own colored frame keeps its own look (user, 2026-11-07). In v04, 1c also has two line spaces instead of four (Q117 = 1). Colors live in the v04 file: title bars #2a363b, one body and
  frame color per group. Spaces: two lines (36 px) between main parts (user: two, not 1c's four).
- Record: `logs/session_2026-11-07_full_record.md` sections E1-E19; pictures in `logs/v04_formatting_2026-11-07/`.

## STEP 7 saved prompts go by family, not model (user, 2026-11-07, Q118-Q123)

- Names: `[rf|tf]_[plainSDXL|Pony|Illustrious]_family_[name]` (NoobAI = Illustrious); clashing names are numbered
  _01, _02 ... Each shelf (7f Scene, 7g Physical, 7i Don't-want) shows only the presets of the family of the model in
  STEP 1c (asked from `/freedom/lorastack/list`, the LoRA check's family); 7g also by STEP 2a's face mode. A model whose
  family is not known shows no presets and says why. This replaces "every preset shows for every model" (2026-10-03).
  Add model writes its don't-want preset as rf_<family>_family_general_NN (`model_adder.py`).
- v04's cards show "of N" beside each shelf's slot and a plain-words box under the name row (`card_look.js`).
- Record: `logs/session_2026-11-07_full_record.md` E26-E33; backups `_backups/stepseven_family_2026-11-07/`.

## STEP 8b picture sizes: Add model finds them, Load model puts in the default (user, 2026-11-08, Q127 = 1)

- Add checkpoint/model (`model_adder.py` run_job -> canvas_step, `canvas_sizes.py`) finds every picture size in the
  maker's words (the same pages as the 9b preset), the maker's own example pictures of that version and other people's
  pictures of it (one picture download serves 9b and 8b). A picture's size: its saved settings, else its saved ComfyUI
  workflow, else its posted size divided by an exact enlargement (posted pictures must come back to 0.75-1.3 million
  pixels). Only sizes ComfyUI can set (both sides multiples of 8): a maker's written size that ComfyUI cannot set
  (e.g. 1200x900) is left out, and the next size the maker names becomes the default (user, Q129 = 2). The
  "default/preferred/commonly used" size: the
  maker's most-trained size, else the first one named, else the maker's pictures' most-used, else other people's.
  Saved as 8b's presets in `user/default/canvas_sizes/<model>.json` (never over a saved one).
- STEP 8b (EmptyLatentImage feeding the "Make the picture" KSampler) has a menu of the loaded model's sizes
  (`web/canvas_presets.js`); picking one sets width and height, never batch_size. Load checkpoint/model
  (`checkpoint_picker.js` load) puts the default in; opening a workflow does not change 8b.
- The STEP 7e WATCHER (`checkpoint_prefix.js` followCanvas) is red when no sizes are saved for the loaded model or
  Load could not put the default in.
- Record: `logs/session_2026-11-08_full_record.md` sections 18-19; research `logs/canvas_size_research_2026-11-08/`;
  backups `_backups/canvas_presets_2026-11-08/`.

## Save packages: nothing saves by itself, and every package has "Save as" (user, 2026-09-29)

- **Only a Save button may change a stored preset or entry.** Changing a dial, a box or a
  dropdown must never save anything by itself. Portrait Master's own "save preset" switch is
  kept off for this reason (`freedom_portrait_control` switches it off in every job and shows
  it off and locked).
- **Every save / edit / delete package in the workflow has a "Save as"** as well as Save, so a
  changed version can be kept without replacing the old one. A new package gets one from the start.
- **4c and 4d swapped 2026-11-03 (user, Q76 = 1):** Face Generator is now **4c** and Base Character **4d** (hidden names
  `n4c_*` = Face Generator, `n4d_*` = Base Character; 4b's pair choice "4c Face Generator" / "4d Base Character", default
  Base Character), so they read left to right on the canvas. Notes below written earlier keep the old letters. Older
  workflow files are translated when they open (`portrait_control.js` migrateOldPair). Backups
  `_backups/step4_swap_4c_4d_2026-11-03/`.
- **4c Face Generator note and Base Character first (user, 2026-11-04, Q8 = 2):** 4c carries a third note at its
  top (what Face Generator is for, the five words the maker's code always adds, what that means). Switching STEP 2 to
  random face on the page always sets 4b's pair to 4d Base Character (`portrait_control.js`, FreedomFaceSource hook);
  opening a saved workflow keeps what it was saved with. Face Generator is left out of face test attempt #02.
- **STEP 4 letters changed 2026-09-30 (user):** the STEP 4 hints note is now 4a; the preset
  box (FreedomPortraitUserPreset) is 4b; Portrait Master's nodes are 4c-4h. Everything moved,
  hidden names too (`n4c_mode` ... `n4h_preset`, pair choice "4c Base Character"). Older
  workflow files still carry the old names and lose their STEP 4 settings when opened.
  Record: `logs/REPO_comfyUI_Monitor_LOG.md` (2026-09-30), backups in
  `_backups/step4_reletter_2026-09-30/`. The two notes below use the new letters.
- STEP 4b has one menu (no "In charge" dropdown): "Use the dials (no 4b preset)", saved presets
  (they load unlocked - they only fill dials you have not changed), then the three built-in z_
  choices. Every entry has a description beneath the menu; an entry without one says
  "needs description". Record: `logs/checkpoint_front_text_2026-09-29/LOG.md`.
- 4c-4h the same way (Q66 = 1): no "In charge" row; each node's own menu decides - "Use the
  dials (no preset)", or a saved preset that loads unlocked - with a description beneath every
  entry. Portrait Master's own presets are read-only (their descriptions live in our
  `builtin_descriptions.json`). Record: `logs/pm_node_menus_merged_2026-09-29.md`.

## LoRA bank: a LoRA shows only for models of its own family (user, 2026-10-03)

The general LoRA bank (STEP 6c) offers a LoRA **only when the model loaded in STEP 1c is of the
same family the LoRA was trained for** - matching by family, not just by architecture:

- **Pony** LoRAs show only when a Pony model is loaded.
- **Illustrious** LoRAs show only with Illustrious models, and with NoobAI models (built on Illustrious).
- **Plain SDXL** LoRAs show only with plain SDXL models (not Pony, not Illustrious).
- **SD 1.5** and anything that is not SDXL-family (Wan, Hunyuan Video, Flux, ...) never show and are
  not brought into the LoRA folders.

A LoRA's family comes from facts, never from its file name: the maker's own Civitai page (looked up by
the file's SHA256), or the training notes inside the file (the trained-on model, itself looked up by its
fingerprint). A LoRA whose family cannot be established from either is treated as not matching.
A LoRA that does not match the loaded model simply stays out of the menu - **no count and no written
explanation** of why it is not shown (user, 2026-10-03). Record: `logs/session_2026-10-03_hints_record.md`.

## LoRA bank checks new LoRAs by itself; LoRA Manager installed (user, 2026-10-04)

- **Automatic check** (`freedom_lora_stack/family.py`): NO timer since 2026-10-30 (user, Q41 = 1) - the page asks
  (`/freedom/lorastack/check`) when the workflow opens and whenever STEP 1c's model changes. Each time the LOADED model and
  every LoRA (not `faces/`) never checked, or replaced (size/date changed), is looked up by fingerprint on Civitai (family,
  trigger, description) and stored in `user/default/model_family` / `lora_info`. When something is new, and at the first
  check after a start, ComfyUI-Lora-Manager is asked to rescan and fetch its own info and previews.
- **New-model words** (same moments, `model_adder.py` auto_words, user 2026-10-30): a model with no saved starting words
  and no saved don't-want words gets Add model's maker look-up for its front and back words only (never over anything
  saved, no login popups); the result is kept in `user/default/checkpoint_words_lookup/` so it runs once per file. The
  STEP 7e WATCHER shows it.
- **The 1c Add model box lists every data point Add model looks for** (user, 2026-11-04): ADD_HELP in
  `checkpoint_picker.js`. When model_adder.py or ks_from_text.py changes what is looked up or where it lands,
  change that text too.
- **Three answers per look-up** (user, 2026-11-04, Q91 = 1), in family.py and model_adder.py gather: found; not there
  (Civitai's own 404 "Model not found"; Hugging Face: no repo holds the same file); FAILED (anything else). A failed
  look-up is never saved: family "failed" (hidden like "checking"), red PROBLEM in the STEP 7e WATCHER, asked again at
  the next check. The automatic words look-up uses gather(strict=True) and saves nothing on a failure; Add model
  goes on and names the failure in its steps.
- **Hiding**: the bank's menu offers only the loaded model's family; at Run the bank also skips any row whose LoRA is
  another family (the checkpoint is found in the job itself). The STEP 7e WATCHER line (7c until 2026-10-08) checks the rows (red PROBLEM).
- **ComfyUI-Lora-Manager** (willmiao) is installed in `custom_nodes/`. Moved to the maker's main line 2026-11-04 (Q89 = 2); since 2026-11-05 updates are final releases only, so it next
  moves when a final release newer than 1.2.8 appears (see menu 3 below). The user allowed it to write wherever it
  normally does: `.metadata.json` + preview files beside the models (app_cabinet and REPO model folders) and its
  settings in `%LOCALAPPDATA%\ComfyUI-LoRA-Manager`. Its deletes are permanent (no Recycle Bin). Its page is
  `127.0.0.1:8188/loras` (open it with the launch-page hop).
- Record: `logs/session_2026-10-03_hints_record.md`.

## Make-the-picture presets: one per model, loaded by the STEP 7e WATCHER (user, 2026-10-03)

The KSampler titled "... Make the picture" (STEP 9b since STEP 8 was removed; was 10b) has a presets
package at its top and a read-only "MAKER'S SETTINGS" chart at its bottom (`freedom_checkpoint_prefix/web/ksampler_presets.js`).
Each model has its own preset, named after the model, in `user/default/portrait_presets/ksampler/`; its
reasons and sources are in `user/default/checkpoint_settings/<model>.json`. Picking a model in STEP 1c loads
its preset; the existing STEP 7e WATCHER line (7c until 2026-10-08; not a new watcher) then checks the four dials itself.

- How a preset's numbers are chosen (user): the maker's own value; when the maker gives a range or a choice,
  count what other people's pictures of that exact model version on Civitai used, and take the most-used
  value inside the maker's range - never assume, guess or recall. Same rule for models added later.
- Civitai shows the settings saved in pictures only to a signed-in browser (the public API and server-side
  calls return none), so these counts go through the user's signed-in Chrome.
- Record: `logs/session_2026-10-03_hints_record.md`, raw research in `logs/ksampler_presets_2026-10-03/`.

## Where files go: topic folders in `logs/`, and `output/` is for Run pictures only (user, 2026-11-02)

The user's three rules (Q29, plan Q48 = 1):

1. **Everything related to the face test goes into the face test folder in `logs`:**
   `logs\face_test_2026-10-06\`. Its pictures live in `pictures\<save subfolder>\` there; attempt #01's are in
   `pictures\face_test_2026-10-06\`, and the run script moves each new picture there right after its job.
2. **Every other project or topic keeps its logs AND its images in its own folder in `logs\`.**
3. **Only pictures made by pressing "Run" go in `output\`** (the desktop or phone page: `freedom_auto_save\` for
   auto-save copies and `freedom_manual_save\` for Save Image picks - renamed by the user 2026-11-02 from
   `freedom_archive\` and `freedom\`, Q51 = 1 - and the video workflow's folder). Test pictures made by Claude's scripts land in `output\`
   first, because ComfyUI's save box can only write there, and are moved into their topic folder in `logs\`
   right after the run. How to tell them apart: a picture made by Run carries the whole workflow inside it
   (PNG "workflow" text); one sent by a script carries only the job ("prompt").

The sorting of the older test folders still in `output\` waits for the user's answer (open question 49); the list is
shown on screen in the chat, not kept as a file (user, 2026-11-02).

## The phone page orders by desktop position (user, 2026-11-04, Q80 = 1)

The phone page (/mobile/) lists boxes, and groups, in the order of their place on the desktop canvas: left to right
first, then top to bottom (`comfyui-mobile-frontend/src/utils/nodeOrdering.ts`; a group comes where its left-most box
comes). So in v03 every group's left-most box must lie to the right of the previous STEP's, and inside a group the
columns must read in letter order. STEP 4 was moved 850 right and 350 down on 2026-11-04 for this. The phone keeps its
own copy of an open workflow: after a change, open the workflow again from its menu (My Workflows).

## Starting ComfyUI without the kobold launcher: `start_comfyui.bat` (user, 2026-11-04, Q77 = 1)

`REPO_comfyUI\start_comfyui.bat` starts ComfyUI the developer's way (`python main.py`, README "Running") with this
install's Python and the same settings the kobold launcher gives it, `--enable-compress-response-body` included
(the user asked for it by name). It refuses to start when port 8188 already answers, adds phone access only when the
Tailscale address is up, and writes ComfyUI's output to `logs\comfyui_<date>_<hhmmss>_start_bat.log`. When the
launcher's ComfyUI settings change (`REPO_koboldccp_sst_tts_media\launcher.py` _make_comfyui_service), change this
file to match.
**Since 2026-11-05 (user):** the .bat only runs `start_comfyui.py` (ComfyUI's venv python), which holds the menu. Since
2026-11-19 it is one menu (user: "Lets consolidate to one menu"): 1 Start ComfyUI only, 2 Start ComfyUI, server and phone
access (only when chosen, refused without the Tailscale address), 3 Restart ComfyUI, 4 Restart Tailscale only, 5 Restart
both, 6 Quit ComfyUI, 7 Quit ComfyUI and Tailscale, 8 Check for updates again, 9 Roll back the last update, 10 Sign in to
Civitai or save keys, 0 Quit everything and close this window. The separate check choices are gone (user: "remove option 3,4,5"). Quitting
(made by 6, 7 and the update) finds this install's ComfyUIs by command line, whoever started them, stops them by force, and
disconnects Tailscale with 7. "Comfy's servers" =
Tailscale, a separate app (user, 2026-11-04): choice 2 connects it first; it is switched with `tailscale down` /
`tailscale up` (no flags keeps its settings). ComfyUI's output goes only to the dated log (as in the kobold launcher). Keep
COMFY_ARGV in the .py matching the launcher. Both start ComfyUI with COMFYUI_MOBILE_TELEMETRY=0 (phone add-on 3.3.6+ sends
no telemetry; CivitAI look-ups left on their default; user, 2026-11-04, Q83 = 2). `FREEDOM_COMFY_TEST_PORT` is for
Claude's tests on a spare port only.
**Sign-in, choice 10 (user, 2026-12-08: "I need the ability to login into the civitai website from the terminal or
have my credentials permanently in place so that the comfy start can download models" / "google login"):**
`start_comfyui_keys.py` signs in and keeps the sign-in. Civitai has two ways: **the browser login** (Civitai's own
device login - a short code, Civitai's page opens, the person signs in there with Google, Discord or e-mail and
approves; auth.civitai.com, the public `civitai-cli` client, scope UserRead 100663297, the same flow its own CLI uses,
read from `civitai/cli` 2026-12-08). Civitai then hands back a 1-hour access token and a 30-day refresh token; the token
is renewed by itself before it runs out, so it works permanently as long as the PC is used within 30 days. The other way
is a pasted API key (Civitai and Hugging Face), the key being permanent and never expiring. Both land on this PC only,
in `user\freedom_civitai_login.json` and `user\freedom_site_keys.json` - the key file is the one STEP 1c Add model's key
window writes, so either place serves both - and a credential is sent only to its own website
(`start_comfyui_find.site_key`: a saved key first, else the login's token). `start_comfyui_update.install_lora` signs in
on the spot when a download is refused with 401/403, then finishes that download. The menu's top block shows how the
sign-in stands ("signed in as <name>", "a key is saved", "not signed in").
**Any PC, missing parts (user, 2026-11-05, Q93 = 1, Q95 = 3):** the start files find their folders from where they sit
(`app_cabinet` beside `REPO_comfyUI`) and ask Tailscale for this PC's address. At every start, and before menus 3 and 4,
`start_comfyui_setup.py` checks git, ComfyUI, its Python folder, its packages, the add-ons, the hidden browser and Tailscale.
Each missing part is offered; nothing downloads without a yes. All here = "All parts are here", no log, the start goes on.
Something missing = last screen says what happened and a log is written; a failed part opens it. A "no" is not an error. If a
part an update needs is missing, the update check is skipped and the menu still comes up. Python itself is checked by the .bat.
Models are never downloaded. `start_comfyui_parts.json` holds the exact versions and rewrites itself when nothing is missing.
It also holds each add-on's local repair (`repair`, the add-on's `git diff`), put back after a download. The check makes `input`
and `output` (ComfyUI-AdvancedLivePortrait needs `output` before ComfyUI makes it) and copies ComfyUI's `websocket_image_save.py`
into `custom_nodes`. winget's own terms are shown to the person, never pre-accepted.
**Update, menu 3 (user's 11 steps, 2026-11-05), `start_comfyui_find.py` + `start_comfyui_update.py`:** add-ons searched two
ways (folders; ComfyUI's own start-log list); ALL LoRA files, loaded or not, also two ways (the folders; ComfyUI's own
folder_paths code with menu 1's settings). The results are combined and everything found is asked about; the screen shows
only the totals, never a comparison (user, 2026-11-05). FINAL releases only: GitHub non-pre-release; else Comfy Registry "Active"; else plain-number tags. A maker's main
line between releases is never offered. Registry "Flagged" (its security scan found issues) or "Banned" versions are held
back and named. Civitai: same base model, Published, Public, a later day, no beta word. Hugging Face: only when an older
commit of that repo held this exact file. List starts ticked; p proceed, c cancel; ComfyUI on 8188 must be stopped. Order:
one backup in `app_cabinet\comfyui_rollback\<stamp>` (versions, venv copy, a copy of each ticked folder, comfyui.db,
comfy.settings.json, pip freeze, replaced LoRAs; only ONE backup is ever kept, user 2026-11-05: clean_backups runs at the end of
every run however it ended, and at the start of menus 3 and 4 in case a window was closed mid-run; it deletes extra, interrupted
and broken backups, keeping the one that undoes the last install), proved by verify_backup before anything changes (files and
bytes, fingerprints, package list, versions; unproved = nothing is installed), then ComfyUI, then LoRAs, then add-ons one at a time. ComfyUI and each add-on go first
into the TEST COPY `app_cabinet\comfyui_update_test` on 8199 (models and input are junctions - only the links are ever
removed) and are compared with the run before: add-ons loaded, start-log error lines, box types the workflows use,
Freedom_SDXL_v03 opened / run as Run does / pictures written, phone page opens v03, page errors; other websites' answers are
reported, not failures. A failed test goes to `claude -p` (repair(): works in the test copy, reads the maker's page and the
internet, no hooks, no MCP), 2 tries, ONLY when that PC has Claude Code: the end user may not have it (user, 2026-11-05), so the
start file's own fixes run first and need nothing else: a sudden stop = test again; missing/outdated helper package = PyPI + pip;
the maker's issue page searched, its answers go in the log; next older final releases (2). Still failing = not installed, next one. A pass goes on the real one with exactly the
tested packages and fix, is checked, and comes out by itself on failure. A kept fix lives in
`logs\update_checks\fixes_kept\` and is taken out before the next update of that add-on. A LoRA is checked by the site's
fingerprint; the old file goes to the backup unless a saved workflow or preset names it, then it stays beside the new one.
Add-on install scripts are never run. An add-on sits on its release commit, not a branch. Updates are checked at every start of the start file. The last screen says what
was installed, what was not, and why. All well = log written, not opened. Any error (an update not installed, a look-up that
failed when updates were found, an error in the code) = log written and OPENED, summary on top; nothing repairs itself after that. Menu 4 puts the newest backup back. Test pictures never stay in output\. Records in
logs\update_checks\<stamp>_update (.txt and folder).

## STEP 11b Preview & Pick: two saving rows, both folders inside `output\` (user, 2026-11-04, Q78 = 1, Q79 = 1)

Pictures 4 across. Under them: the Save Image row; "Set User Save Folder" + Open Folder + filename_prefix (Save Image's
name, used at the next press), its folder on the next row; a space; "Set Auto Save Folder" + Open Folder +
filename_prefix (auto-save's name part of `archive_prefix`), its folder beneath; a space; the video-queue row. The box's
own filename_prefix / save_folder / archive_prefix settings are hidden and written by these fields (same places, so the
phone and older files still read them). Save Image's folder and auto-save's folder must both be inside
`REPO_comfyUI\output` - the folder window and Save Image refuse anything else. v03: Save Image ->
output\freedom_manual_save, auto-save -> output\freedom_auto_save (it had been writing to output\freedom_archive).

## Voice add-on: TTS-Audio-Suite uses IndexTTS-2, not 2.5 (user, 2026-11-10)

**What it's for:** the DDLC voice project (`F:\Apps\freedom_system\REPO_ddlc`, logs and questions in
`REPO_ddlc\logs\`) makes emotional voice files for Doki Doki Literature Club's four club members with
IndexTTS, a voice-copying program with emotion controls. The user chose to have it in two places:
the makers' own program and ComfyUI's TTS-Audio-Suite add-on (diodiogod), with AllTalk linked.

**Why ComfyUI gets version 2 (the user's words: "download the IndexTTS-2 and 2.5 so that comfy can
use -2"):** the add-on's last official release, v5.6.0 (25 July 2026), only runs IndexTTS-2.
IndexTTS-2.5 is only on the maker's newest code (5.10.8, 5 Nov 2026), which has no GitHub release,
no tag and no active Comfy Registry version, so this file's final-releases-only rule (menu 3 above)
doesn't allow it. The newer IndexTTS-2.5 lives only in the makers' own program,
`F:\Apps\freedom_system\app_cabinet\index-tts` (not part of ComfyUI). When the add-on publishes an
official release with 2.5, menu 3 will offer it like any other update.

**Where the model is:** `models\TTS\IndexTTS\IndexTTS-2\` (IndexTeam/IndexTTS-2 at revision
740dcaf, about 5.5 GB), the folder the add-on's downloader uses when `extra_model_paths.yaml` has no
TTS entry. The add-on fetches its smaller helper models (w2v-bert-2.0, MaskGCT, BigVGAN, CampPlus)
into `models\TTS\IndexTTS\` on first use. Download record:
`REPO_ddlc\logs\indextts2_comfyui_download_2026-11-10.log`.

**Install status (2026-11-10, 1:00 AM):** the model is downloaded (5.49 GB; all 18 files the add-on's
own check asks for are present); the add-on itself is NOT
installed yet. It goes in under this file's rules: official release v5.6.0 on its release commit, one
proved backup, the test copy on 8199 first, ComfyUI on 8188 stopped, and the add-on's own
`install.py` NOT run (its requirements file says that script installs about 10 shared packages, such
as librosa, opencv-python, onnxruntime and gradio, with `--no-deps` so they don't push other packages
to older versions; that care has to be copied by hand). ComfyUI already has Transformers 5.16.1 and
Python 3.13.5, which the add-on supports.

## Every ComfyUI log lives in `logs/` — write it there, never route it later

Standing rule from the user (decided 2026-09-18, repeated 2026-09-24): anything
produced by improving a developer's app — new files, logs, outputs — lives in
our repo, never in theirs. For logs that means **`REPO_comfyUI\logs\`** — the
kobold launcher's ComfyUI log included: since 2026-09-24 `launcher.py` writes it to
`REPO_comfyUI\logs\comfyui.log` (the user starts ComfyUI from the launcher; all its
data lands here). One decided exception: the mobile frontend's `user\default\mobile-debug.log`
stays where it is (user, 2026-09-24) — it can only be moved by exposing `logs\` over
ComfyUI's HTTP API. Do not move it or ask again.

- **Do** point every writer at `logs\` at the source. Fix the code or the
  command that writes the log; do not write it elsewhere and move it afterwards.
- **When Claude starts ComfyUI directly**, redirect its output there:
  `-RedirectStandardOutput "F:\Apps\freedom_system\REPO_comfyUI\logs\comfyui_<yyyy-mm-dd>_<hhmm>_stdout.log"`
  and the same for stderr. Never to the session scratchpad.
- **Session records, monitor captures, test captures, rollback records** go in
  `logs\` (a dated subfolder for a session's raw files is fine).
- **Do not** leave ComfyUI logs at the repo root, in `user\`, or in a temp folder.
- **CP1/CP2/CP4 Monitor log for this repo** is `logs\REPO_comfyUI_Monitor_LOG.md`,
  not the repo root the standards files name. Append there.
- **Exception — the face tool's runtime logs live with the person** (user,
  2026-09-26): logs written while the face tool is *used* — search, review page,
  training (whole-run and per-job), big library runs — go in that person's own
  `_face_profiles\<person>\logs\` folder, as they would for a customer who bought
  and installed the app. `logs\` is for *developing* the app (session records,
  tests, audits). Nothing about one person is shared with another
  (`codex\Users_Rulebook_Face_Tool.md` in REPO_face).
- AvatarAI's ComfyUI stderr goes to
  `logs\avatarai_comfyui_server_stderr.log` (`REPO_avatarAI\...\expression_editor.py`).

## A ComfyUI browser tab whose title starts with an asterisk

**Recognise it:** a Chrome tab titled `*<workflow name> - ComfyUI`. The leading
asterisk means the frontend has that workflow flagged as modified. Trying to
navigate or close it is refused with Chrome's native "Leave site? Changes you
made may not be saved." dialog, which browser automation cannot dismiss.

**Do not work around this by opening a fresh tab and carrying on.** That was the
habit before 2026-09-23, it was repeated across sessions, and a stale tab had
already overwritten `Freedom_bigLust_SDXL v06.json` with an older version once.
Deal with the tab.

**Background, in short:** the dialog cannot be dismissed from outside the page.
Chrome DevTools could do it (`Page.handleJavaScriptDialog`), but since Chrome
136 `--remote-debugging-port` only works with a non-default `--user-data-dir`,
so it cannot attach to the John Doe profile. That is why the procedure below
works inside ComfyUI instead.

### Why it happens — read from the shipped source, frontend 1.51.9

`src/components/dialog/UnloadWindowConfirmDialog.vue` registers the only
`beforeunload` handler that blocks unload:

```js
if (settingStore.get('Comfy.Window.UnloadConfirmation') &&
    workflowStore.modifiedWorkflows.length > 0) {
  event.preventDefault()
  return true
}
```

- `Comfy.Window.UnloadConfirmation` defaults to `true` (default flipped to true
  in frontend 1.7.12) and is **not** present in
  `user/default/comfy.settings.json` here, so it is running on that default.
- `modifiedWorkflows` is `computed(() => workflows.value.filter(w => w.isModified))`
  in `workflowStore.ts`, over **every known workflow, not just the open ones**.

### The real danger is a save, not a close

A save from a stale tab is a blind overwrite. `comfyWorkflow.ts` calls
`super.save({ force: true })`, and the backend `post_userdata` in
`app/user_manager.py` only checks whether the file exists — it never compares
modification times. So a stale tab clobbers a newer file the moment anything in
it triggers a save.

What currently prevents that happening on its own: `Comfy.Workflow.AutoSave`
defaults to `off` and is not set here, and `Comfy.Workflow.Persist` is set to
`false` here. It takes a human pressing Save, or clicking "Save" in the dialog
below. **Never click Save in a stale tab.**

### Tested response — do this

1. Inspect the tab first, read-only. This is allowed and does not trip the
   dialog:

   ```js
   const ws = window.app.extensionManager.workflow
   ws.modifiedWorkflows.map(w => w.path)   // what is flagged
   ws.openWorkflows.map(w => w.path)       // what is actually open
   ws.activeWorkflow.path
   window.app.graph._nodes.length          // 0 means nothing on the canvas
   ```

2. Hover the workflow tab in ComfyUI's own top bar so its close button appears,
   then click that X.

3. ComfyUI shows its **own** dialog — "Save Changes?", listing the file, with
   buttons **Close anyway** and **Save**. This is an ordinary page element, so
   automation can click it, unlike Chrome's native dialog. **Click "Close
   anyway". Never "Save".**

Verified on 2026-09-23: this writes nothing to disk. Afterwards the workflow
file was byte-identical to the committed version with an unchanged timestamp.
Once the workflow is closed in that tab, that tab can no longer overwrite it,
which is the outcome that matters.

### Standing authorisation: close and force-reload tabs without asking

Granted by the user on 2026-09-23, in these words: Claude needs "detailed
instructions to force close tabs when you (claude) need or want to close them
without asking my permission."

**You do not ask permission to close, reload or force-navigate a ComfyUI tab.**
Not for a stale tab, not for a tab behind the "Leave site?" dialog, not for one
you opened yourself. Asking was the old failure: it stalled the work and put a
decision on the user that they have now handed over for good. Use
`navigate` with `force: true` when the ordinary navigation is refused, and
`tabs_close_mcp` for tabs you are finished with.

Do this in order every time, so the authorisation is used well rather than
blindly:

1. **Look first, read-only** (the check in "Tested response" above). It costs one
   call and cannot trip any dialog. This is not asking — never turn it into a
   question.
2. **If a workflow is open and flagged modified, close it in-app first** with
   the X and **"Close anyway"**. This writes nothing to disk and it is what
   makes the force safe: after it, the tab holds nothing that can overwrite a
   file. Never click "Save".
3. **Then force.** `navigate` with `force: true`, or close the tab.
4. **Say what was discarded afterwards** — which workflow, how many nodes were
   on the canvas, and that the file on disk was left alone. A one-line report,
   not a request.

Do not turn the confirmation setting off — see "Keep the unsaved-changes
warning on" below.

### Two tested limits — do not write these up as working

- **The Shift shortcut does not work from automation.** The app's own hint reads
  "Hold Shift to close without prompt", and the source gates it on
  `warnIfUnsaved: !workspaceStore.shiftDown`. But a synthetic click carrying a
  shift modifier does not set that state — the dialog appeared anyway. Use
  "Close anyway". Shift works for a human pressing a real key.
- **Closing the workflow does NOT free the browser tab.** Because
  `modifiedWorkflows` spans all known workflows, the closed workflow keeps its
  `isModified` flag and Chrome's "Leave site?" dialog still fires. Tested
  directly: after "Close anyway", navigation was still refused. Freeing the tab
  needs a forced navigation — see the standing authorisation above. Do not ask
  for it.

### Keep the unsaved-changes warning on

- **Do not** set `Comfy.Window.UnloadConfirmation` to `false` in
  `user/default/comfy.settings.json`. The user decided on 2026-09-23 to keep it
  on, as a guard against losing real unsaved work.
- **Do not** ask the user about turning it off.
- **Handle** the dialog with the procedure above, every time.

### Do not trust the asterisk

- **Do not** assume an asterisk tab holds real edits. ComfyUI marks workflows
  as modified even when nobody touched them (ComfyUI#7475).
- **Check** what is flagged with step 1 of "Tested response", then close it with
  "Close anyway". **Never** click "Save".

## Opening ComfyUI on 127.0.0.1 from Claude in Chrome — the launch-page hop

**Proven 2026-09-24. Use this every time. Do not use the Tailscale address —
the user has ruled it out.** Full record:
`logs/comfyui_403_cross_site_guard_and_launchpad_hop_2026-09-24.md`.

### Recognise the problem

Any of these, in a Claude in Chrome tab pointed at `http://127.0.0.1:8188/`
(or `localhost:8188`):

- `get_page_text` / `screenshot` fail with "Frame with ID 0 is showing error page"
- `document.title` is just `127.0.0.1`, and `window.app` is undefined
- a Windows-MCP screenshot of the real Chrome window shows
  **"Access to 127.0.0.1 was denied — HTTP ERROR 403"**

### Why it happens — do not re-derive this

1. Every page load the extension starts (`navigate`, which uses
   `chrome.tabs.update`) carries `Sec-Fetch-Site: cross-site`. Measured with a
   header-echo server, from new and existing tabs.
2. ComfyUI's own anti-CSRF guard, `app_cabinet/comfyui/server.py:162-165`,
   returns an empty **403** for `Sec-Fetch-Site: cross-site` and logs nothing.
   `curl -H "Sec-Fetch-Site: cross-site" http://127.0.0.1:8188/` → 403, 0 bytes.
3. Chrome only sends `Sec-Fetch-*` headers to loopback/HTTPS addresses, which
   is why Tailscale and LAN addresses were never blocked.

It is **not** the Windows firewall, **not** the extension's site permissions,
and **not** Chrome's "Insecure content" setting. All three were checked.

### The procedure

1. **Start a launch page** on another loopback port, serving an empty folder,
   in the background:

   ```bash
   mkdir -p "<scratchpad>/launchpad_empty"
   python -m http.server 8190 --bind 127.0.0.1 --directory "<scratchpad>/launchpad_empty"
   ```

   Check first that 8190 is free (`netstat -ano | grep ":8190 "`); pick
   another port if not. Always bind to `127.0.0.1`, never to a network address.
2. **Open it with the extension:** `navigate` to `http://127.0.0.1:8190/`.
3. **Hop from inside the page** with `javascript_tool` on that tab:

   ```js
   location.href = 'http://127.0.0.1:8188/'
   ```

   A load started by a page on 127.0.0.1 is not tagged `cross-site`, so the
   guard lets it through.
4. **Confirm it loaded:** after a few seconds, `javascript_tool`:
   `({title: document.title, hasApp: !!window.app})`, which should give the
   ComfyUI title and `hasApp: true`.
5. **Stop the launch-page server.** It is only needed for the hop.
6. Before loading a workflow, follow the caching rule in the root `CLAUDE.md`
   and the asterisk-tab procedure above.

### Rules that go with it

- **Never use the extension's `navigate` on `127.0.0.1:8188` again inside that
  tab**, and never reload it with the extension. That load is `cross-site` and
  gets the 403 again. To reload, repeat the hop.
- **Do not weaken ComfyUI's guard.** Starting with `--enable-cors-header` or
  editing `server.py` were offered and **rejected by the user on 2026-09-24**.
  The hop needs neither.
- **Similar problem on another local app** (any `127.0.0.1` page that works
  when typed by hand but fails in a Claude in Chrome tab): first
  `curl -s -o /dev/null -w "%{http_code}" -H "Sec-Fetch-Site: cross-site" -H "Sec-Fetch-Mode: navigate" http://127.0.0.1:<port>/`.
  If that returns 403 and the same request without the header returns 200, it
  is this same guard pattern, and the same hop works with that app's port in
  place of 8188.
