# Session record 2026-11-10 (REPO_comfyUI)

A new Claude session, started after `/clear` (session 960db4b7-b873-4239-9c95-052be9960da9). The work done earlier on
2026-11-10, after midnight, belongs to the previous session and is in `logs\session_2026-11-09_full_record.md`,
sections 30-39.

## 1. "Check the past two days logs for the numbered lora list." (about 06:51)

### The search, step by step

- `logs\` files changed since 2026-11-08 (find -newermt): the session records for 11-07, 11-08 and 11-09, the research
  folders `actions_poses_research_2026-11-09\`, `prompt_order_research_2026-11-09\`, `canvas_size_research_2026-11-08\`
  and `addmodel_recheck_2026-11-10\`, `open_questions.md`, `update_build_2026-11-05\real_update_screen.txt` (changed
  11-10 01:05), and the ComfyUI start and test logs from 2026-11-08 to 2026-11-10.
- Session records 11-08 and 11-09: there are LoRA mentions (LoRA Manager, the ratings' "LoRAs on" record, Q144's six
  numbered prompt orders), but no numbered list of LoRAs.
- `real_update_screen.txt`: it holds the update menu's numbered list from 2026-11-05 (1 ComfyUI, 2 the Malebolgia LoRA,
  3 comfyui-mobile-frontend). That is a list of updates, not of LoRAs, and it is from 11-05.
- 23 ComfyUI .log files from 11-08 to 11-10: no numbered lines that name a LoRA or a .safetensors file.
- The whole `freedom_system` folder (app_cabinet, _backups and raw research left out): .md and .txt files changed
  since 2026-11-08 12:00 that mention LoRA, and those with the word "numbered". Nothing matched.
- Chat records in `C:\Users\jespe\.claude\projects\F--Apps-freedom-system-REPO-comfyUI\` (15 .jsonl files changed
  since 11-08):
  - User messages naming LoRA: "Yikes. Relist by lora. Give one complete sentence description of lora, then bullet
    point applicable models" (2026-11-07 07:22) and "Relist loras and include every fucking checkpoint and model"
    (07:36), both in session 1e0b1375.
  - Claude replies since 2026-11-08 08:00 UTC with two or more numbered lines naming a LoRA: only the ArienMix
    uninstall report (11-08) and the Part A/B plan (11-10 01:48). Neither is a LoRA list.
- Result: no numbered LoRA list in the past two days. The closest match is the 2026-11-07 list, which was shown in the
  chat only, with bold names and bullet points, not numbers, and never written to a file.

### Q149 asked and answered

- Written to `open_questions.md` as Q149 ("Which LoRA list did you mean?"): option 1, the 11-07 list; option 2, a list
  from another window or app; option 3, something else.
- The user: "Thats the the one" (sent while Claude was writing the entry, after Claude had named the 11-07 list on
  screen). Q149 is marked ANSWERED in `open_questions.md`.

## 2. How the list was brought up to date

- Claude first showed the 11-07 07:36 reply again with numbers added. That reply was written before the deletions
  later on 11-07, so it still listed Hands zib and expression_helper, and the model ArienMix.
- The user: "“It fits the same seven models as number 1” dont be lazy" - every LoRA's models are now written out in
  full, never pointed back to another number.
- The user: "10 should have been deleted. Confirm." Confirmed from `open_questions.md` Q109: the user answered "1"
  (Recycle Bin) on 2026-11-07, and Hands zib and expression_helper (both .safetensors files with their preview and info
  files, from `app_cabinet\Stable_Diffusion_SDXL\models\Lora\`) and Claude's two fact files about them in
  `user\default\lora_info\` went to the Recycle Bin. Checked today: no file named like "hands zib" in
  `REPO_comfyUI\models` or `app_cabinet`. The name is left only in the archived bigLust workflows in
  `user\default\workflows\_archive_bigLust\` (old versions, not changed).
- The user: "Update this list based on facts". The list in section 3 is built from the files on this PC as they are
  today, not from the 11-07 reply.

## 3. The LoRA list, from today's facts (2026-11-10)

Sources read on 2026-11-10: the .safetensors files in ComfyUI's two LoRA folders (`REPO_comfyUI\models\loras\` and,
through `extra_model_paths.yaml`, `app_cabinet\Stable_Diffusion_SDXL\models\Lora\`); each LoRA's
`user\default\lora_info\*.json` (family, base model, maker's Civitai page, trigger words, maker's description); the
checkpoints in `app_cabinet\Stable_Diffusion_SDXL\models\Stable-diffusion\` with their
`user\default\model_family\*.json`; and the video and editing models in `REPO_comfyUI\models\diffusion_models\`.
Trigger words: checked live on 2026-11-10 against Civitai's record for each file's fingerprint
(`civitai.com/api/v1/model-versions/by-hash/<sha256>`, field trainedWords), copied exactly; for the two LoRAs whose
Civitai page was posted by someone else, also the real developer's own page (named at each one).
A LoRA fits a model when they share a family (image) or the base model named on the maker's page (video) - the LoRA
bank's rule.

Checkpoints today (8): bigasp_v20, bigLust_v16, dreamshaperXL_lightningDPMSDE, lustifyNSFWCheckpoint_ggwpV7,
realvisxlV50_v50Bakedvae_full_fp16, realvisxlV50_v50LightningBakedvae (plain SDXL); cyberrealisticPony_v110 (Pony);
realismIllustriousBy_v55FP16 (Illustrious).

### Image LoRAs

1. **+Orgasm_Face-V1** (plain SDXL; civitai.com/models/1407984 V1): it makes a woman's face look like she is having an
   orgasm. The maker recommends it mainly for repainting only the face of a finished picture, at a low strength (0.3),
   on any face, real or AI-made. Eyes: its trigger words are the only place it covers them.
   Trigger words (the maker's seven sets):
   - "orgasm face, close up, female orgasm,"
   - "open mouth, closed eyes,"
   - "open mouth, squinting, rolling eyes,"
   - "open mouth, closed eyes, (narrowed eyes:1.3), pleasure, intense,"
   - "pain, crying, closed eyes, (narrowed eyes:1.3), frown line, wrinkle of anger,"
   - "(pain:1.3), intense, closed eyes, (narrowed eyes:1.3), (clenched teeth:1.3), frown line, wrinkle of anger,"
   - "closed eyes, (lip biting:1.3), enjoy, smile,"
   - bigLust_v16
   - bigasp_v20
   - dreamshaperXL_lightningDPMSDE
   - lustifyNSFWCheckpoint_ggwpV7
   - realvisxlV50_v50Bakedvae_full_fp16
   - realvisxlV50_v50LightningBakedvae
2. **+Orgasmic_Face** (Pony; civitai.com/models/772604): it gives the face an intense pleasure or orgasm expression.
   Trigger words: "or6 face", "intense pleasure", and, marked by the maker "Optional Recommended":
   "( (scared:0.4-6), (pain:0.4-6), (screaming:0.2-0.6) )".
   - cyberrealisticPony_v110
3. **orgasm_face_pony** (Pony; civitai.com/models/652977): another orgasm-face LoRA; its maker warns it tends to zoom in
   close on the face. Trigger word: "orgasm_face".
   - cyberrealisticPony_v110
4. **orgasmface_SDXL** (plain SDXL; civitai.com/models/152791): an orgasm-face LoRA by the same maker as number 3.
   Trigger word: "orgasmface".
   - bigLust_v16
   - bigasp_v20
   - dreamshaperXL_lightningDPMSDE
   - lustifyNSFWCheckpoint_ggwpV7
   - realvisxlV50_v50Bakedvae_full_fp16
   - realvisxlV50_v50LightningBakedvae
5. **[Malebolgia] Wrists and Arms Grabbed and Pulled Back From Behind Sex Pose V2 Illustrious** (Illustrious;
   civitai.com/models/1385041 v2.0): a from-behind sex pose in which the partner holds her wrists or arms pulled back.
   Trigger words: "rmgrb, arm grab, sex from behind, arm held back, holding another's wrist".
   - realismIllustriousBy_v55FP16
6. **japanese_girl_v1.1** (plain SDXL; civitai.com/models/121579): it pushes the picture toward a realistic Japanese
   woman without copying any real person. Trigger word: "jpn-girl".
   - bigLust_v16
   - bigasp_v20
   - dreamshaperXL_lightningDPMSDE
   - lustifyNSFWCheckpoint_ggwpV7
   - realvisxlV50_v50Bakedvae_full_fp16
   - realvisxlV50_v50LightningBakedvae
7. **ip-adapter-faceid-plusv2_sdxl_lora** (plain SDXL; civitai.com/models/301797): it helps the IP-Adapter FaceID tool
   keep a face looking like the same person from picture to picture. Trigger words: none. Its developer is h94
   (huggingface.co/h94/IP-Adapter-FaceID, the page the Civitai uploader names); that page gives none, and Civitai's
   record is empty.
   - bigLust_v16
   - bigasp_v20
   - dreamshaperXL_lightningDPMSDE
   - lustifyNSFWCheckpoint_ggwpV7
   - realvisxlV50_v50Bakedvae_full_fp16
   - realvisxlV50_v50LightningBakedvae
8. **Susana's four face LoRAs** (`models\loras\faces\`), used only by the STEP 3 face shelf, never by the LoRA bank:
   - susana_head_sdxl
   - susana_head_body_sdxl
   - susana_head_sdxl_pony
   - susana_head_body_sdxl_pony

   Trigger word: "lorasusana" - set by the developer, the face tool Face N the Crowd, in
   `REPO_face\_face_profiles\susana\profile.json` (the same word for all four). The files' own training notes
   (OneTrainer, 2026-09-27) hold no trigger word. They have no lora_info file. Their training notes say only "SDXL" and do not name the trained-on model, so which
   models they fit can't be proven from the files.

### Video LoRAs

9.  **Wan2.2-Lightning high_noise_model** (Wan Video 2.2 I2V-A14B; civitai.com/models/2226769): a speed-up that lets the
    big Wan video model make a video in 4 steps instead of many. Trigger words: none. Its developer is lightx2v
    (huggingface.co/lightx2v/Wan2.2-Lightning; the Civitai uploader says "It's NOT made by me"); that page gives none,
    and Civitai's record is empty.
    - Wan2.2-I2V-A14B-HighNoise-Q3_K_M (the half that lays out the big shapes)
10. **Wan2.2-Lightning low_noise_model** (same): the matching speed-up for the other half, always used with number 9.
    Trigger words: none (as number 9).
    - Wan2.2-I2V-A14B-LowNoise-Q3_K_M (the half that adds the fine detail)
11. **sfbehind_v2.1_high_noise** (Wan Video 2.2 I2V-A14B; civitai.com/models/2227622 v2.1; added 2026-11-07, Q111):
    "I2V - Sex from behind (front facing)" - sex-from-behind videos with the camera facing the person; trigger words
    "sfb3hind", "sfbehind".
    - Wan2.2-I2V-A14B-HighNoise-Q3_K_M
12. **sfbehind_v2.1_low_noise** (same; added 2026-11-07): the matching half of number 11, used together with it.
    Trigger words: "sfb3hind, sfbehind".
    - Wan2.2-I2V-A14B-LowNoise-Q3_K_M
13. **DR34ML4Y_TI2V_5B_V1** (Wan Video 2.2 TI2V-5B; civitai.com/models/1811313 TI2B_5B_V1; added 2026-11-07, Q112): an
    all-in-one sex-act LoRA for the small video model; trigger words "m15510n4ry", "bl0wj0b", "d0ubl3_bj", "d0gg1e",
    "c0wg1rl".
    - Wan2.2-TI2V-5B-Q5_K_M

### Models no LoRA fits

- qwen-image-edit-2511-Q3_K_M
- qwen-image-edit-2511-Q4_K_M

### No longer installed

- Hands zib v1 and expression_helper2.0: to the Recycle Bin on 2026-11-07 (Q109).
- ArienMix (sdxl10ArienmixxlAsian_v45Pruned), a checkpoint: deleted for good on 2026-11-08.

### Found while reading

- `user\default\lora_info\[Malebolgia] Wrists Grabbed and Pulled Back From Behind Concept Illustrious.safetensors.json`
  (v1.0, checked 2026-10-03) is still there, but its LoRA file was replaced by the v2.0 file in the 2026-11-05 update
  and no longer exists. Not changed.

## 4. "Add to todays log", then "Correct (not amend or addon) the log"

- This file was created for "Add to todays log". On "Correct (not amend or addon) the log" it was rewritten so that
  section 3 holds only the list from today's facts; the earlier 11-07-based list and the appended correction were taken
  out.
- Files changed in this session: `logs\open_questions.md` (Q149 added, then marked answered) and this file. No code,
  workflow or setting was changed.

## 5. STEP 6c rebuild request, and the data check of Add model and the LoRA look-up

- The user asked (with a picture of v04's 6c): drop-down menus with a scrollbar showing only LoRAs for the loaded model;
  two line spaces under the model line and between LoRAs; under each LoRA a box with height handles and Edit / Save that
  shows the seven pieces of information (some may be blank); plain-words text for the trigger words saying where they go;
  "Add LoRA" working exactly like "Add checkpoint/model" (same size and color, looks everything up on the internet) and
  "Uninstall LoRA" like "Remove checkpoint/model"; tick boxes unticked by default; one picture from Civitai flush left.
- "one tick box for the entire lora to indicate that its active, not one tick box per line. When the tick box is ticked,
  the script copies the trigger word or word set to the summary signal or summary signal overflow."
- Q151 = 1 (the script fills every box; Description = the maker's description; Extra notes = what is known for sure).
- Q152 = 2: "I need you to double check the scripts/code for Add Model and Add Lora ... If there is data, its supposed
  to go somewhere!"
- Read-only check (a helper read the code and one saved file of each kind, and made three read-only Civitai calls; no
  file changed):
  - Add model, fetched then dropped: the adult rating (model_adder.py:825, label made at :1137, unused); the example
    pictures inside the first version answer (never read; pictures downloaded again :724-727); of each picture only
    method, schedule, steps, CFG (ks_from_text.py:210-231), size (canvas_sizes.py:79-112) and poster (:739) are used -
    prompt, don't-want, seed, clip skip, denoise, upscalers, LoRAs used, link and counts dropped; version files, counts,
    date, download link; model type, licence, counts, other versions; model id, version id and maker name (used during the
    run, never saved); Hugging Face tags and card settings (:457-460, on purpose); the file's own notes (:133-146); quotes
    beyond the per-kind limits (:426-449, :890, :956); keyword words matching no group and Danbooru aliases (keywords.py:89-107, :199);
    the run report (only in the ComfyUI log, :89, :1278).
  - Add model, saved but not shown: `sources` in checkpoint_description and checkpoint_hints; `source`, `maker_says`,
    `added` in checkpoint_prefix; `source`, `added` in checkpoint_negative; canvas_sizes `sources`, `counted`; the
    words look-up's `steps` (routes in __init__.py:369-370, 435-436, 471, 499-500, 570-572, 646-647).
  - The model's trigger words (trainedWords) land only in the 7e hints, not in the Summary Signal trigger rows.
  - ADD_HELP differs from the code: guide articles keep all lines (model_adder.py:373-374); an article by the model's own
    maker is used (:949); quote limits are per page; the size range is 0.55-1.7 million pixels, sides 512-2048
    (canvas_sizes.py:57), 0.75-1.3 for sizes worked back from posted pictures (:72).
  - LoRA look-up (freedom_lora_stack/family.py), dropped: the version's pictures and their settings (including the LoRA
    strength used), files, counts, adult level, date, version id; the model page's tags, maker, licence, counts, other
    versions (:202, :205); promo lines and anything past 1,500 characters of the description (:40-42, :122, :207); for a
    LoRA not on Civitai, every training note except four keys, and the trigger is set empty (:210-221). Saved but not
    shown: Civitai's exact base model (only the family shows), family_source (nodes.py:194). LoRA Manager's rescan result
    and the new-file list go only to the ComfyUI log (family.py:375, :388).
- Asked: Q153 (where the unshown data goes). The user's keep list for Add model: maker's name, model and version
  numbers, publish date; each example picture's prompt, don't-want words, seed, clip skip, LoRAs used and link; the
  "where this came from" lists; the model's own trigger words; fix the 1c Add help text. Not kept: adult rating, file
  details, licence and counts, the model file's own notes.
- Q153 answered: "I SAID EXISTING BOXES" (no new boxes). Claude placed the kept data and asked for a go-ahead (Q154).
  The user: "EXISTING BOXES ACCORDING TO THE PLAN!" Claude asked which plan's boxes (Q155), calling the seven pieces of a
  LoRA "seven boxes". The user: "No. Each of these is a field, not a text box." In the 6c plan each LoRA has ONE text
  box; Name, Family, Source, Description, Trigger words, Models it fits and Extra notes are fields inside it. Q155 was
  reworded to match; Q154 stays parked. No code, workflow or setting was changed.
- Q155 = 1: each LoRA's kept data goes into its one 6c text box under its fields; each model's kept data goes into the
  model text boxes that exist today (1c chart, 7e and 7j hints charts, 9b's chart, 8b's reason), as placed in Q154.
  Q154 (go-ahead) asked again.
- Q154 = 1: go ahead with the STEP 6c rebuild, Add LoRA / Uninstall LoRA, the Add model fixes and the placement.

## 6. Build: STEP 6c rebuild, Add LoRA / Uninstall LoRA, Add model fixes

- Backups: `_backups\lora_stack_rebuild_2026-11-10\` (76 files: the code files, Freedom_SDXL_v04.json, lora_info and the
  1c/hints/9b/8b data folders) - taken before any change.
- 6c code (Claude):
  - `freedom_lora_stack/family.py`: a LoRA's look-up keeps every piece - the maker's whole description (no 1,500 cut, no
    lines left out), each trigger word set on its own (`triggers`), maker, Civitai model/version numbers, publish date,
    exact base model, tags, every example picture with its saved prompt, don't-want words, this LoRA's strength (found by
    the file hashes Civitai lists), seed, clip skip, other LoRAs and link; the first still picture is downloaded (450 px)
    to `user/default/lora_info/pictures/`. Not on Civitai: also Hugging Face by exact fingerprint (model card = description).
    Entries without `fields_version` 2 are looked up again once. `check_lora_now` for Add LoRA.
  - `freedom_lora_stack/nodes.py`: `auto_fields`/`box_info` build the seven fields; saved edits in
    `user/default/lora_info_edits/` (only fields that differ); `trigger_sets` follow the Trigger words field; enabled_i
    default False (unticked); routes picture, fields/save, add/start, add/status, uninstall; `add_job` (file box, LoRA +
    SDXL-family check, move to the 'Lora' folder, look-up); `lora_files` + Recycle Bin for Uninstall.
  - `freedom_lora_stack/web/lora_stack.js` rewritten: one tick box per row, - / + and a drop-down list with a scrollbar
    (loaded model's family only), 36 px under the model line and between LoRAs, Uninstall LoRA (type DELETE), one box per
    LoRA with EDIT | SAVE, picture flush left, seven fields with a height grip each, the plain-words line in Trigger words,
    Add LoRA (1c Add's size and blue) with its steps/help box.
  - `freedom_prompt_slots/web/prompt_slots.js` triggerRows: one bracket per word set "(set:strength)". Found in the test:
    one bracket around Orgasm Face's 7 sets (about 91 places) could not be cut, page 1 stayed empty and the overflow box
    was 16 places over. After: page 1 58 of 75, overflow 32 of 75.
  - `freedom_checkpoint_prefix/web/card_look.js` RO_VIEWS: `.fls-box td.v > .val`, `.fls-addlog` (was `.fls-desc`).
  - `Freedom_SDXL_v04.json`: 6c's four enabled values true -> false (rows empty; nothing else changed, checked key by key).
- Add model fixes (a helper agent, reported back): model_adder.py, __init__.py, checkpoint_picker.js (ADD_HELP rewritten
  against the code), hints_panel.js, canvas_presets.js. 1c "What it is" gets maker, version name, model/version numbers,
  publish date; a "Where this came from" line under each 1c row and hints chart and in 8b's reason; maker pictures' prompts
  -> 7e hints, don't-want -> 7j hints, seed / clip skip / LoRAs -> 9b chart, links -> 9b Sources. Bug found and fixed:
  Civitai's "temporarily overloaded" answer was read as "no pictures" (model_adder.py:738, now retried, then FAILED).
  One-time fill for the 8 models (adds only, nothing overwritten): results `logs\data_placement_2026-11-10\`.
  Not filled for older models: per-row sources (their text was written earlier, not by today's look-up).
- Test ComfyUI on 8197, telemetry off (logs `comfyui_2026-11-10_18*_lora_stack_test_*.log`):
  - Look-up of all LoRAs again: no failures; every image LoRA got its maker, sets, pictures and a picture file.
  - v04 opened through the Workflows panel; Illustrious model -> menu lists only the Malebolgia LoRA; drop-down picks it;
    box shows picture + seven fields; ticked -> "(rmgrb, ...:0.8)" in 7e; unticked -> gone.
  - Add LoRA: the PC was on the lock screen, so the Windows file box could not be clicked; add_job was run by a scratch
    script with only the file box replaced by a test copy of orgasmface_SDXL (zz_addlora_test): checked, moved, looked
    up, picture saved. The script wrote its look-up into app_cabinet\comfyui\user by mistake - removed (folders it made too).
  - The server then listed zz_addlora_test; fields/save kept only the 2 changed fields and the edited words reached
    trigger_sets; Uninstall refused while ticked, then sent 6 files to the Recycle Bin.
  - 1c / 9b / 8b showed the helper's new lines.
  - Found: with LoRAs picked, 6c grows to about 1,970 tall and runs over STEP 4 (4g, 4h) below - asked as Q156.
  - Test page closed without saving; test ComfyUI and the launch pages stopped.
- Not tested by a click: the Windows file box itself (PC locked). Needs a look when you are back.
- Q156 = 1: make STEP 6 taller and move the STEP 4 frame (and everything below it) down.
- Measured on the test ComfyUI (8197, logs comfyui_2026-11-10_*_step6_height_*.log): 6c with all four rows holding a
  plain-SDXL LoRA (bigLust loaded) = 4,801 tall (empty rows: 789).
- Freedom_SDXL_v04.json (backup `_backups\step6_taller_2026-11-10\`): STEP 6 frame height 2050 -> 5850; STEP 4 frame
  and its 8 boxes (4a-4h) moved down 3,800 (frame y 2100 -> 5900). Nothing else moved. No box overlaps the grown 6c
  (checked by rectangle). The phone's order is unchanged (it goes left to right first). Opened on the test page: 6c
  with four LoRAs fits inside STEP 6, STEP 4 below. Test page closed without saving; test ComfyUI stopped.

## 7. "Restest add model and add lora buttons" (22:30 - 22:40)

### What was asked, and what was still untested

- The user's words: "Restest add model and add lora buttons".
- Before this, section 6's test had one gap: the Windows file box that both buttons open could not be clicked, because
  the PC was on the lock screen. Add LoRA had only been run by a scratch script with the file box replaced.
- Read first, to plan the test without guessing:
  - `freedom_lora_stack/nodes.py` lines 395-480: `_pick_lora_file` (tkinter file box, "Add LoRA - pick an SDXL-family
    LoRA .safetensors file") and `add_job`: checks .safetensors, checks it is a LoRA and SDXL-family (`_model_inspect`),
    MOVES the file into the 'Lora' folder (refuses a name that is already there), looks it up (`check_lora_now`).
  - `freedom_checkpoint_prefix/model_adder.py` lines 1-76 and 1333-1460: `run_job`: file box, `sdxl_check`, MOVES the
    file into 'Stable-diffusion' (refuses a name already there), SHA256, `gather` (Civitai + Hugging Face), then writes
    the description, hints, 9b preset, 9b settings, 8b sizes, 7c/7d keywords, starting words, don't-want text.
  - `extra_model_paths.yaml`: checkpoints = `app_cabinet\Stable_Diffusion_SDXL\models\Stable-diffusion`, loras = `...\Lora`.
  - `model_files` / `recycle` (model_adder.py 1819-1866) and `lora_files` / `_recycle` (nodes.py): what Remove and
    Uninstall send to the Recycle Bin.
- Problem to solve: both buttons MOVE the picked file and write data for it, so a real model or LoRA could not be used
  as the test file without disturbing it.

### The stand-in files (no extra disk space)

- Folder `logs\add_buttons_retest_2026-11-10\pick\` made.
- Two Windows hard links (a second name for the same file on the same drive; moving or removing the second name leaves
  the first one alone; it takes no extra space):
  - `zz_addmodel_test.safetensors` -> `Stable-diffusion\bigLust_v16.safetensors` (6,938,058,338 bytes)
  - `zz_addlora_test.safetensors` -> `Lora\orgasmface_SDXL.safetensors` (21,237,332 bytes)
- Every file under `user\default` was listed to `logs\add_buttons_retest_2026-11-10\user_files_before.txt` (22:32), so
  anything the test left behind could be found afterwards.
- Checked: ports 8188 / 8197 / 8190 free; no LogonUI process (the PC was unlocked).

### The test ComfyUI

- Started by hand the same way `start_comfyui.py` starts it (COMFY_ARGV: `main.py --port 8197 --disable-auto-launch
  --base-directory REPO_comfyUI --extra-model-paths-config extra_model_paths.yaml --disable-pinned-memory
  --enable-compress-response-body --cache-none`), with COMFYUI_MOBILE_TELEMETRY=0. Output:
  `logs\comfyui_2026-11-10_2232_add_buttons_retest_stdout.log` / `_stderr.log`. It answered after 6 seconds.
- Launch page on 127.0.0.1:8190 (empty folder in the scratchpad), then the hop to 127.0.0.1:8197.
- The tab first showed "Unsaved Workflow (2)" (ComfyUI's own default, 10 boxes, nothing flagged). v04 was opened through
  the Workflows panel (key "w", click at 200,401): active workflow `workflows/Freedom_SDXL_v04.json`, 49 boxes, both
  buttons found ("Add checkpoint/model", "Add LoRA").

### Add LoRA, with the real file box

- The "Add LoRA" button was pressed on the page (22:33:36). Status `/freedom/lorastack/add/status`: "picking".
- Windows-MCP Snapshot: the window "Add LoRA - pick an SDXL-family LoRA .safetensors file" was open (it opened in
  `output\freedom_auto_save`). The full path of `zz_addlora_test.safetensors` was typed into its "File name:" field and
  Enter pressed.
- Every step came back OK:
  1. Opening the Windows file box on this PC - pick a .safetensors LoRA file.
  2. Picked: ...\pick\zz_addlora_test.safetensors (21.2 MB)
  3. Checked: an SDXL-family LoRA.
  4. Moved to `...\models\Lora\zz_addlora_test.safetensors`
  5. Working out the fingerprint and asking Civitai (then Hugging Face if Civitai does not have it).
  6. Family: plain SDXL (maker's Civitai page: civitai.com/models/152791 (v1)).
  7. Trigger words: orgasmface
  8. Maker's description: found (879 characters)
  9. Example pictures with settings: 10; picture for the box: picture https://civitai.com/images/2694727
  10. Done. Pick zz_addlora_test.safetensors in a row's menu when a model of its family is loaded in STEP 1c.
- The same ten lines showed in 6c's steps box on the page (`.fls-addlog`).
- Family check, asked from the server:
  - First attempt asked `/freedom/lorastack/list?ckpt=...` and got family "unknown" and an empty list. Cause found in
    nodes.py line 546: the route reads `checkpoint`, not `ckpt`. Claude's test was wrong, not the app.
  - Asked again with `checkpoint=`: bigLust_v16 (family "sdxl") lists zz_addlora_test; realismIllustriousBy_v55FP16
    (family "illustrious") does not. 1c on the test page had realismIllustrious loaded, so 6c's menu correctly did not
    offer it.
  - Its box info for bigLust: all keys present (family, family_label, source, title, description, trigger,
    trigger_sets ["orgasmface"], fields, edited, auto, picture, picture_how). Fields: Name "Orgasm Face SDXL - version
    v1 / File: zz_addlora_test.safetensors"; Family "Trained for plain SDXL. Civitai names its base model "SDXL 1.0"";
    Source with page link, "Made by: jjjdddiop", model 152791, version 171139, "Published on Civitai: 2023-09-27";
    Description the maker's full text.

### Add checkpoint/model, with the real file box

- "Add checkpoint/model" pressed (22:34:11). Status `/freedom/addmodel/status`: "picking".
- Windows-MCP Snapshot: the window "Add model - pick an SDXL .safetensors file" was already open in the `pick` folder and
  showed `zz_addmodel_test.safetensors` (6,775,448 KB). Its full path was typed into "File name:" and Enter pressed.
- Every step, as the app reported it:
  - Picked (6.94 GB); SDXL check: complete SDXL-family checkpoint (painter 1280 x 2816, both word readers, picture decoder)
  - Moved to `...\Stable-diffusion\zz_addmodel_test.safetensors`
  - SHA256 fingerprint 4c1e096b9493dbb5c0ab84fd80fd20aa64817544e565dda95a45c637fc839aaf
  - Civitai: Big Lust, version v1.6, base model SDXL 1.0
  - Hugging Face: no repo with this exact file (checked 5 by name) - shown red; this is the "not there" answer, not a
    failure
  - Developer's documentation: no documentation links in the maker's Civitai text
  - The maker's example pictures: 13 read, 13 with settings - used for sampler_name, scheduler, steps, cfg
  - Keyword boxes: two gists of fpgaminer (0243de0d..., 26f4da88...) hold word lists with counts
  - Wrote checkpoint_description, checkpoint_hints, portrait_presets\ksampler, checkpoint_settings
  - 9b preset: dpmpp_2m_sde / sgm_uniform / 50 steps / CFG 7.0 - all from the maker's example pictures
  - 8b picture sizes: 28 found, default 832 x 1216 (maker's pictures 13 of 13 traced; other people's 141 of 187) -
    wrote canvas_sizes
  - 7c/7d keyword lists: 39,762 words from its parent bigASP's developer
  - 7e starting words: not written - the maker recommends no score words
  - Don't-want text: not written - no negative prompt found on the maker's pages
  - Done.
- The files themselves, read with Python:
  - checkpoint_description: civitai = creator "waterdrinker", model "Big Lust", version "v1.6", model_id 575395,
    version_id 1081768, published "2024-11-20"; row_sources for based / what / adult / language.
  - checkpoint_hints: 7c (trigger words: none), 7d (3,013 characters), 7e, actions, 7f, sources
    "civitai.com/models/575395 (v1.6)", part_sources for every part.
  - checkpoint_settings: maker_pictures with 13 pictures, each with link, prompt, negative ("score_1,score_2,score_3" or
    empty), seed, clip_skip 2 (from the picture's workflow) and loras (none). "seed" appears 13 times, "civitai.com/images"
    13 times.
- Loaded on the test page: 1c's picker (`node.__f1c`) was moved to zz_addmodel_test and "Load this checkpoint/model"
  pressed. 1c showed: "On Civitai: made by waterdrinker, version "v1.6", model number 575395 and version number 1081768,
  published on 2024-11-20." and "Where this came from: civitai.com/models/575395 (v1.6)" under its rows; the load message
  "STEP 8b picture size: 832 x 1216, its default/preferred/commonly used size."
- The other boxes, read from the page: 7e hints - 1 "Where this came from", 13 picture links, the line "The people who made
  Big Lust posted 13 example pictures of version v1.6 on Civitai. Below is each picture's prompt ..."; 7j hints - 1
  "Where this came from", "score_1" 9 times, 13 picture links; 9b - seed 19, clip skip 15, LoRA 15, picture links 26;
  8b - 1 "Where this came from", 832 seven times.

### Clean-up, and what it found

- 1c put back to realismIllustriousBy_v55FP16 on the test page, then the app's own routes were called:
  - `/freedom/models/remove` {ckpt: zz_addmodel_test} -> ok, 8 files to the Recycle Bin: the model, checkpoint_description,
    checkpoint_hints, model_family, checkpoint_words_lookup, checkpoint_settings, checkpoint_keywords,
    portrait_presets\ksampler\zz_addmodel_test.json.
  - `/freedom/lorastack/uninstall` {lora: zz_addlora_test, ticked: false} -> ok, the LoRA file and its two data files.
- The file list from before was compared with the files after: ONE file was left -
  `user\default\canvas_sizes\zz_addmodel_test.safetensors.json` (8b's picture sizes).
- Cause, read in model_adder.py line 1814: `DATA_DIRS` (the folders Remove clears) lists checkpoint_description,
  checkpoint_prefix, checkpoint_hints, checkpoint_negative, model_family, checkpoint_words_lookup, checkpoint_settings,
  checkpoint_keywords - not canvas_sizes, which Add model has written since 2026-11-08.
- The test's own leftover was moved to `logs\add_buttons_retest_2026-11-10\leftover_canvas_sizes_zz_addmodel_test.json`
  (22:34); the empty `pick` folder was removed.
- Checked: bigLust_v16.safetensors (6,938,058,338 bytes) and orgasmface_SDXL.safetensors (21,237,332 bytes) still in
  place; no zz_ file left in Stable-diffusion or Lora.
- The test workflows were closed with `closeWorkflow(..., {warnIfUnsaved:false})` (nothing saved), the tab closed, the
  test ComfyUI (pid 26400) and the launch page (pid 20044) stopped. v04 last written 18:36:38 - unchanged.
- Reported to the user; asked as Q157 ("Should Remove checkpoint/model also remove the model's STEP 8b picture sizes?").

### Q157 = 1, built and tested (22:37 - 22:39)

- The user: "1".
- Checked first: `DATA_DIRS` is used in one place only (model_adder.py line 1855, inside model_files).
- Backup: `_backups\remove_canvas_sizes_2026-11-10\model_adder.py`.
- Change: `"canvas_sizes"` added to DATA_DIRS, with the comment "STEP 8b's picture sizes go to the Recycle Bin too (user,
  2026-11-10, Q157 = 1)".
- Test (logs `comfyui_2026-11-10_2237_remove_fix_test_*.log`): a hard link `Stable-diffusion\zz_removetest.safetensors`
  -> bigLust_v16, and a file `canvas_sizes\zz_removetest.safetensors.json` {"test": "remove check"}. Test ComfyUI on
  8197, then `/freedom/models/remove` {ckpt: zz_removetest, loaded: realismIllustriousBy_v55FP16} -> ok, removed
  ["zz_removetest.safetensors", "canvas_sizes\zz_removetest.safetensors.json"]. Both gone afterwards; bigLust_v16 still
  6,938,058,338 bytes. Test ComfyUI stopped.
- A mistake in Claude's own record, found later and fixed: the Q157 entry in `open_questions.md` was written by a shell
  command in which "\r" of "_backups\remove..." was read as a line break, so the line read "_backups" + new line +
  "emove...". The first fix attempt (a Python one-liner inside the shell) failed the same way; it was fixed with a
  script file (regular expression), and the line now reads `_backups\remove_canvas_sizes_2026-11-10\`.

## 8. Read-only boxes very dark gray, 7e / 7i in two boxes, one shade everywhere, and the hints charts' empty space (22:41 - 23:11)

### The request

- The user: "All text boxes that the end user cannot edit, even boxes that can be edited with an "EDIT" button, need to
  have a very dark gray background to indicate read-only. When the end user clicks on EDIT for boxes that have it, then
  the background goes back to the default black or whatver it is right now."
- While Claude was surveying, the user added: "If the add lora or add model or portrait master is in charge of the text
  box then it should have a very dark gray back ground".

### What already existed (read first)

- `card_look.js` lines 177-189: a rule from 2026-11-09 ("all boxes in all nodes that are read-only must have a gray
  background ...; ... temporarily black while being edited"). Read-only fields (`data-fcl-rof`) and display boxes
  (`data-fcl-rov`, listed in RO_VIEWS, lines 720-735) got #3a3a3a; a box holding a typing box stayed black (#111).
  Only v04 has the card look (`extra.freedom_card_look = 1`).

### The survey (22:44, logs `comfyui_2026-11-10_2244_readonly_survey_*.log`)

- Test ComfyUI on 8197 + hop; v04 opened through the Workflows panel (49 boxes).
- Every visible text field in every box was listed with its read-only state and background:
  - 122 fields. Read-only ones: 13, all #3a3a3a (1c's model name field, the 4b-4h description boxes, 7f/7g/7h/7j saved
    text, 7k). Editable ones: #111111 (3b, 6c, 9b name field, 10c name field) and #222222 (most number and text fields
    in 4c-4h, 8b, 9b, 10c, 11b).
  - 61 display boxes marked `data-fcl-rov` (notes, charts, word lists, 6c fields, 9b MAKER'S SETTINGS, 8b sources, the
    hints charts, 7k), all #3a3a3a.
  - 122 other text pieces sat on #1c1c1c, #111 or #222 (label lines, explanation cards, count lines, status lines).
- 7e and 7i read in detail: each has ONE typing box (`textarea.box`, not read-only, #111) whose start is locked by code
  (`checkpoint_prefix.js` `locked()` = the model's own words + the trigger words; `typed()` refuses a change to it with
  "The start of the box is this model's own text. To change it, press Edit model text."). So the words from Add model
  and Add LoRA sat on black. 7e's "Trigger words in use" rows were black too.
- Checked that splitting the box would not change what is sent at Run: `prompt_slots.js` liveParts (line 1604) builds the
  Positive / Negative Summary Signal from `startingWords` and `words()`, not from the boxes on screen.
- The test page was closed without saving and the test ComfyUI stopped. Asked as Q158 with two options: a gray band
  behind the locked words inside the one box, or two boxes.

### "Show me a sample"

- Claude wrote a sample page (scratchpad `sample_q158\index.html`, served on 127.0.0.1:8191) with both options side by
  side in 7e's colors: the trigger row "(orgasmface:0.8) - from 6c row 1" with its 0.8 box, then either one box with a
  #3a3a3a band behind "masterpiece, best quality, photorealistic, (orgasmface:0.8)" followed by "woman on a beach at
  sunset, red dress, long hair, smiling", or a gray locked box and a black "Your words" box.
- Picture: `C:\Users\jespe\AppData\Local\Temp\claude-chrome-screenshots-XkuQG3\screenshot-1794379651053-2.png`.

### Q158 answered, and the darker gray

- The user: "More like picture 2 but even the masterpeice background is too bright it blends with the frame. Lets go a
  head and make all read only font into a light gray. And then restore when its editsble."
- Group frame colors read from v04: #5a4a6e, #4a4a4a, #3f4a6a, #3f5159, #4f5a3f, #3f6a5a, #3a5f6a, #6a3a66, #6a5f3a,
  #6a3f3f, #5a3f4f, #6a4f3a; title bars #2a363b.
- Contrast worked out (WCAG formula) for five grays: #3a3a3a (1.66 against #111, 1.08 against the nearest frame),
  #2e2e2e, #2a2a2a, #262626 (1.25 against #111, 1.22 against the nearest frame, light gray #b0b0b0 on it 6.98 : 1),
  #242424. Chosen: #262626 with #b0b0b0 letters.
- Backup first: `_backups\readonly_dark_gray_2026-11-10\` (card_look.js and checkpoint_prefix.js at 22:51).
- `card_look.js`: the read-only rule's #3a3a3a -> #262626 plus `color: #b0b0b0`; every letter inside a read-only display
  box light gray except buttons; placeholders #8a8a8a; `.cfp .trg-w` (7e's trigger words) added to RO_VIEWS.
- The split of 7e / 7i was written as a script (scratchpad `split_7e7i.py`) because a shell heredoc broke on the
  apostrophes in the text (bash: "unexpected EOF while looking for matching `''").

### "I dont like editable being with not editable" (Q159)

- The user sent this while the split was being built. Claude stopped before running the split script, because it could
  mean: (1) option 1's shared box, (2) no read-only and typing box in one node at all, or (3) the trigger row's word next
  to its number. Asked as Q159.
- The user sent the sample picture back with no words. Not counted as an answer; Q159 asked again with the picture's
  parts named.
- The user sent it again with: "The first image has editsble snd non editable words in the same box" = Q159 option 1:
  build picture 2.

### The split, built (22:51 - 22:56)

- `checkpoint_prefix.js`, by the script:
  - New read-only box `textarea.lock` with a label line, then a label "Your words" and the typing box `textarea.box`.
  - Sections: model, explain, (triggers), locked, box, count, overflow, check, buttons, status (the "locked" section is new
    and gets its own height handle; default 90 px, later 110 px).
  - `layout()`: page 1 (from `/freedom/summary/split`) is cut into the locked part and your part; when the locked words
    alone are longer than page 1, page 1 is all locked and the rest goes on in the overflow box.
  - `shownText()` reads all three boxes as one text; `typed()`, `check()` and the refusal use it.
  - Edit model text: the locked box opens (not read-only, black) with the model's own words; "Your words" is read-only and
    empty with the note "(your words are set aside while you edit the model's own words above)"; the overflow box empty.
    `recountModel()`, Save model text and Save as read the locked box.
  - Count line: "Page 1 (the two boxes above together): N of 75 places used - M left".
  - Labels: 7e "Locked: the model's own words, then the trigger words in use"; 7i "Locked: the model's own don't-want
    words". Empty locked box: "(none - this model has no words of its own here, and no trigger word is in use)" /
    "(none - this model has no don't-want words of its own here)".
- Syntax checked in module mode (`node --input-type=module --check`).

### The split, tested (22:55, logs `comfyui_2026-11-10_2255_readonly_split_test_*.log`)

- 7e: locked box read-only, #262626 / #b0b0b0, "masterpiece, best quality, photorealistic"; your box #111 / #eee; count
  "7 of 75". WATCHER: "'masterpiece, best quality, photorealistic' is at the start. Checked."
- 7i: locked box with the model's 74-place don't-want words; count "74 of 75"; WATCHER "its own don't-want words are at
  the start. Checked."
- Typing "woman on a beach at sunset, red dress" into your box: saved in the hidden "signal" field, count 17 of 75.
- Changing the locked box by code (as a paste would): refused, put back, message shown.
- Edit model text: locked box black (#111 / #eee) with the model's words; your box gray and read-only; count "The model's
  text fills 7 of 75 places on page 1." Cancel: "Nothing changed.", locked box gray again, your words back.
- 6c row 1 set to the Malebolgia LoRA and switched on: the locked box became "masterpiece, best quality, photorealistic,
  (rmgrb, arm grab, sex from behind, arm held back, holding another's wrist:0.8)", count 37 of 75; the trigger row
  gray; its strength box gray while read-only (double-click opens it).
- The first screenshot (`screenshot-1794380204765-3.png`) showed three faults: the Workflows side panel covered the
  left; the 7e hints chart sat BETWEEN the locked box and "Your words"; the locked box was too short (its long label took
  two lines). Causes and fixes:
  - `hints_panel.js` line 29 places the 7e hints before `freedom_ckpt_start_panel_box`, which is now your box. Backup of
    hints_panel.js taken (22:56), then changed to `before: "freedom_ckpt_start_panel_locked"`.
  - The labels shortened (above) and the locked section's default height 90 -> 110 px.
- After a reload (hop again, v04 through the panel, side panel closed): order trigger words, hints, locked, your words,
  count. Picture `screenshot-1794380272784-4.png`. Test page closed without saving; servers stopped.

### "This image shows inconsistent text box shades from top to bottom!" (Q160)

- The user pointed at the first screenshot. True: four shades in one box - label and explanation cards #1c1c1c (the
  2026-11-07 card color), the locked box and trigger row #262626, the hints chart's dark green #1b1f16, your box #111.
  Cause: the 2026-11-09 rule only covers the boxes on its list (RO_VIEWS); every other card kept #1c1c1c. Claude had
  fixed the list instead of every box the user cannot edit.
- Claude stopped before changing more, because the red warning lines are read-only text too, and the user's 2026-11-08
  rule makes them red. Asked as Q160.
- The user: "Why". Answered: why the shades differed (above), and why Claude had stopped (the red warnings are the user's
  decision; buttons and glowing parts keep their own look by the user's 2026-11-07 rule).

### "And why is there so much space beneath the EDIT/SAVE buttons" (Q161)

- Read `hints_panel.js`: `.fhint .body` is 220 px, the frame has a 5 px gap and 6 px padding, and `.fhint .msg` (the
  message line under EDIT / SAVE) is `height: 2.9em`.
- Measured on a test ComfyUI (22:59, logs `comfyui_2026-11-10_2259_hints_space_*.log`): in 7e, 7f, 7g, 7h and 7j alike,
  67 px between the buttons and the bottom of the frame; the empty message line 55 px; frame 357 px. So the space is the
  message line keeping two lines of room while empty (almost always).
- Parked as Q161; Q160 stayed the question being asked.

### Q160 = 1: one shade everywhere (23:02 - 23:08)

- The user: "1" (warnings stay red).
- Red warning classes found in our panels' code: `.err` (msg, gmsg, wt, addlog in 1c / 6c / 7e / 7i / 8b / 9b / 10c /
  hints / 7c-7d / 7g), `.bad` (11b last-run, 7k), `.over` (count lines), `.warn`, the confirm boxes (`.f1c-ask-text`,
  `.fpsl-ask-text`, `.fls-confirm`, inline color #fbb).
- `card_look.js` (script `one_shade.py`): inside the card-look CSS every #1c1c1c (10 places) and #232a33 (2) -> #262626;
  the settings fields' #222 -> #111; a new rule: every letter in our panels light gray #b0b0b0 except buttons, typing
  fields and menus, the warning classes above, and parts that glow, blink or have their own colored frame; every
  changeable box or menu #111 with #eee letters.
- First check on the test page (logs `comfyui_2026-11-10_2302_one_shade_test_*.log`): 919 read-only text pieces right,
  221 changeable fields right; left over: code chips in notes (#111), 4b's pair names and 7f/7h/7j shelf titles (blue),
  1c (its own CSS: name #222 gold, "Loaded now" #1c1c1c, position, title row, chart headings #232a33), 3b face tiles
  (#161616), 11b "is on" (#222), the hints charts' inside (#1b1f16), 7k's tick-box line. The blue titles were missed
  because those panels are one card themselves and the rule only reached what is INSIDE a card.
- Second script (`one_shade2.py`): code chips #262626; a rule for panels that are one card; 1c's name, "Loaded now",
  position, title row and chart columns #262626 with light gray letters (its edit box #111); face tiles, 11b "is on",
  3b/3c's total (`.box.score`) #262626; the hints charts' inside #262626 with the green frame line kept.
- Final check after a reload: 973 read-only text pieces #262626 / #b0b0b0, 221 changeable fields #111 / #eee. Left as they
  are on purpose: 7k's orange "Out of date" warning (a warning), five of ComfyUI's own plain labels ("mode", "text") with
  no box behind them (no rules aimed at ComfyUI's own page code, 2026-11-07).
- EDIT on 7e's hints: its typing box #111 / #eee. Edit model text: locked box #111 / #eee; Cancel: #262626 / #b0b0b0.
- Picture `screenshot-1794380665973-5.png` (the hints chart shown while EDIT was on, so black). Test page closed without
  saving; servers stopped; v04 unchanged.

### Q161 = 1: the empty space under EDIT / SAVE (23:09 - 23:11)

- Asked as the question after Q160 was done; the user: "1".
- Backup `_backups\hints_msg_space_2026-11-10\hints_panel.js`.
- `hints_panel.js`: `.fhint .msg { max-height: 2.9em }` instead of `height: 2.9em`, and `.fhint .msg:empty { display: none }`.
- Test (logs `comfyui_2026-11-10_2309_hints_msg_test_*.log`): under the buttons 67 -> 7 px in all five charts. EDIT
  pressed in each: the message "Editing the hints for ..." shows and the chart grows (38 px under the buttons; 7j 65 px
  for two lines). Every node still holds all its content (content bottom 17-18 px above the node bottom). The only box
  under a hints chart in the same column, 7g under 7f, stays 170 px away. Test page closed without saving; servers
  stopped; v04 unchanged (last written 18:36:38).

### Files changed in sections 7 and 8

- `custom_nodes/freedom_checkpoint_prefix/model_adder.py` - DATA_DIRS + canvas_sizes.
- `custom_nodes/freedom_checkpoint_prefix/web/card_look.js` - the gray, the letters, one shade everywhere.
- `custom_nodes/freedom_checkpoint_prefix/web/checkpoint_prefix.js` - 7e / 7i in two boxes.
- `custom_nodes/freedom_checkpoint_prefix/web/hints_panel.js` - 7e hints before the locked box; the message line.
- `logs/open_questions.md` - Q157-Q161 written and answered.
- Not changed: `Freedom_SDXL_v04.json`. Your own ComfyUI (port 8188) was not running; it loads all of this at its next start.
