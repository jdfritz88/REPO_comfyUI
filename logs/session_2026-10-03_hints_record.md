# 2026-10-03 - "Hints for <model>" boxes in STEP 7c / 7d / 7e (v03)

User: an editable box (small EDIT/SAVE) between the saved box and the prompt box, titled "Hints for [model name]",
two spaces between each box, in 7c, 7d, 7e; each updates with the model; chart format; plain language; fill in
hints for all models ("Go ahead"). Later: "there are two inputs: the model and the portrait master" - asked where the
Portrait Master chart lives (open question; NOT put in any hints yet).
- Server: routes /freedom/ckpthints/entry|save in freedom_checkpoint_prefix/__init__.py; store
  user/default/checkpoint_hints/<model>.json {checkpoint, 7c, 7d, 7e, sources}; sources kept on save.
- Page: freedom_checkpoint_prefix/web/hints_panel.js. Follows the model LOADED in 1c (ckpt_name). Chart: each line
  "label | text" = one row; a line without "|" = full-width row. EDIT unlocks a text box, SAVE saves for the loaded
  model; SAVE without EDIT is refused with a blink. 36 px gap above (and below in 7c). Placement: 7c between
  "Model picked in STEP 1" and the Summary Signal text box; 7d/7e between the saved window+buttons and the prompt box.
- Content: 7 models x 3 hints from the makers' pages (and parents where the maker defers), Danbooru wiki tags,
  Claude's tests; sourced per model in "sources". Research corrections: Danbooru "plump" = "slightly chubby, but not
  enough to be fat"; "slender" is an active alias of "skinny". Realism Illustrious: the maker links a different
  positive embedding (Stable_Yogis_Illustrious_Positives, model 1028256) from the one installed overnight.
- v03: 7c 950x450 -> 950x900, 7e 850x400 -> 850x750 (needs 870 / 750; no overlap; inside the STEP 7 frame).
  Backup _backups/hints_boxes_2026-10-03/. ComfyUI restarted 10:39 (logs comfyui_2026-10-03_1039_*).
- Tested in Claude's tab (John Doe window, "Claude" group): placement order read from the node widgets; on screen all
  three charts drawn; Load Pony in 1c -> all three switched to Pony's hints (7c shows score_9...); SAVE without EDIT
  refused + blink; EDIT -> SAVE wrote the file (all parts and sources kept, log line). Opening v03 marks it changed
  only because of the existing fresh-seeds code (KSampler/FaceDetailer/Portrait Master seeds) - not the hints.
  Test copy closed with "Close anyway"; v03 on disk = backup + the two size changes only. NOT committed.

## Portrait Master in charge of 7e's hints; Danbooru only where used (2026-10-03, ~11:30)
User answered the chart question with 4: "one hints box, one section, it changes according to whether the model or
the portrait master is active and in charge. there has to be a banner above that hints box that says lightly animated
(box or frame). danbooru should be specific to the models that use it. make it clear that they are danbooru."
- 7e's hints box: while STEP 2a (FreedomFaceSource) is on "random_face", it shows the ONE shared Portrait Master entry
  (user/default/checkpoint_hints/_portrait_master.json, part 7e; routes take pm=1 / {pm:true}); otherwise the loaded
  model's hints. EDIT/SAVE save to whichever is in charge. 7c/7d always follow the model.
- Portrait Master hints written from its own code (pmbc, applyWeight) and ComfyUI's token_weights.
- Danbooru rows only for Pony (maker guide), Realism Illustrious (Illustrious family), bigLust (parent LUSTIFY
  "natively understands both Danbooru tags and natural language"); labelled "Danbooru tags - poses / body" plus a
  "Reads Danbooru tags?" row. RealVisXL full/Lightning, ArienMix, Vanilla have none.
- ComfyUI restarted 11:29. Test in Claude's tab: random_face -> "Hints for Portrait Master"; trained_face -> model's
  hints; back -> Portrait Master; 7d stayed on the model. Screen checked. v03 unchanged by the test. NOT committed.
- Banner above the hints box: NOT built - what it should say is an open question.

## Banners: who is in charge (2026-10-03, ~12:00) - user picked option 1
- hints_panel.js: a banner above every hints box (7c, 7d, 7e). Model in charge: still banner "THE MODEL IS IN
  CHARGE: <model>". Portrait Master in charge (7e only, STEP 2a on random_face): "PORTRAIT MASTER IS IN CHARGE" in a
  softly pulsing orange frame (2.4 s glow). 7c/7d always show the model banner.
- v03: 7c 950x900 -> 950x950 (needs 914), 7e 850x750 -> 850x800 (needs 794); no overlaps. Backup
  _backups/hints_boxes_2026-10-03/Freedom_SDXL_v03_before_banner_sizes.json.
- Tested in Claude's tab: banners read as above; 7e switched pulsing <-> still with STEP 2a; seen on screen.
  Test copies closed without saving. NOT committed.

## "Add model" button - built; test run; INCIDENT: Vanilla model file deleted (2026-10-03, 13:00-13:25)
User: Add model plan, answer 1 (copy the makers' facts with sources).
- Built: model_adder.py (Windows file box via tkinter, SDXL check from the file's part list - painter 1280x2816 /
  both word readers / VAE, move into the Stable-diffusion folder, SHA256, Civitai by-hash + model page, Hugging Face
  only when a repo holds the same fingerprint, writes 1c description / 7c-7e hints / 7c front (score tags only) /
  8b (maker negative only, people words first), never overwrites, report). Routes /freedom/addmodel/start|status.
  Page: "Add model" button + step log, 36 px under 1c's "Loaded now".
- Test run 1 (13:07): file box opened (not in front - behind the user's window), SDXL check passed, moved, SHA256
  9a706ffc... = Vanilla's. Civitai failed: Python's default (Windows) certificate store -> "certificate has expired";
  certifi bundle 2026.07.22 works (measured) -> fixed to use certifi. Flaw fixed: when nothing is found, no files are
  written (they would block a retry).
- INCIDENT: for run 2 Claude moved the model back to REPO_comfyUI\temp\addmodel_test_2026-10-03\ and restarted
  ComfyUI (13:08). ComfyUI deletes its temp folder at every start (app/assets/lifecycle.py cleanup_temp_filesystem,
  shutil.rmtree) -> sdxlVanilla_v10Base (asian).safetensors (6.94 GB) permanently deleted. Its description / hints /
  don't-want files were safe in _backups/addmodel_test_2026-10-03/ and are restored; .metadata.json untouched.
- Also during run 2/3 a path was typed into the Claude Code terminal input by mistake (file box had moved); not sent;
  the input line was checked empty afterwards. File box error closed (OK, Cancel); job ended "No file picked".
- Re-download attempt: Civitai 401 "The creator of this asset requires you to be logged in to download it" (file
  256799 / 199389, SHA256 9A706FFC...). 106-byte reply removed. Vanilla NOT restored yet - needs the user (login).
- Memory written: comfyui-temp-folder-is-wiped. Add-model full test (Civitai lookup + writing) NOT yet passed.

## LoRA bank by family + - / + rows with the maker's description (2026-10-03, ~14:00-15:05)
User: Q (active mode) = 1 "match by family", "this needs to be the rule added to claude.md for lora".
- CLAUDE.md: new section "LoRA bank: a LoRA shows only for models of its own family".
- freedom_lora_stack/family.py (new): family per checkpoint and per LoRA from facts only - the file's SHA256
  looked up on Civitai (version baseModel), or for a LoRA not on Civitai the trained-on model's fingerprint from its
  training notes; else unknown (hidden). Pony / Illustrious(+NoobAI) / plain SDXL / SD 1.5 / other. Stored once in
  user/default/model_family/ and user/default/lora_info/ (LoRA entry keeps the maker's description, trigger, source).
  Runs in one background thread, 1 s between Civitai calls.
- nodes.py: architecture check kept as first gate, then family must match; hidden LoRAs listed with reasons.
  Backups: _backups/checkpoint_picker_2026-10-03/lora_stack_*.before_family.
- lora_stack.js: rows = on/off, - [name] +, strength, X; read-only description box under each row; 18 px gap
  between sets; top line "Showing LoRAs trained for <family> - the family of <model> (N hidden - point here for
  why)" (reasons in the tooltip; the orange hidden-list line stays off, user 2026-09-30).
- Results (ComfyUI restart 14:47): bigLust / RealVisXL full + Lightning / ArienMix = plain SDXL; CyberRealistic
  Pony = Pony; Realism Illustrious = Illustrious (all from their Civitai pages). LoRAs in the bank folder:
  japanese_girl_v1.1 = plain SDXL (civitai 121579), ip-adapter-faceid-plusv2_sdxl_lora = plain SDXL (301797);
  Hands zib (Z-Image), expression_helper2.0 (Flux), Wan2.2 Lightning = wrong architecture.
  Chest's japanese_girl_v1(jpn-girl).1 = the same file (SHA256 2ae97d20...) - not to be copied again.
- Browser test (Claude's tab): v03 had CyberRealistic Pony loaded -> 0 offered, 6 hidden with reasons; Load bigLust ->
  2 offered; + on row 1 stepped to japanese_girl_v1.1 with its maker's description; seen on screen. Test copy closed.
- v03 sizes: the user's 14:46 save replaced Claude's earlier size edits (1c 650 -> 150, STEP 1 frame 2650 -> 2100,
  7c 950 -> 450, 7e 800 -> 400). 6c now needs ~950. NOT re-applied - waiting until the user closes v03 in their tab.
- Transfer of the Chest LoRAs: NOT done yet - copy or move is still an open question. NOT committed.
- 2026-10-03 (user): no count / no reasons for hidden LoRAs - they just stay out of the menu. lora_stack.js and CLAUDE.md updated.
- Transfer (user: 2 = move): 5 SDXL-family LoRAs moved F:\Chest\Stable Diffusion\safetensors\models\Lora ->
  app_cabinet\Stable_Diffusion_SDXL\models\Lora, SHA256 identical before/after (logs/lora_move_2026-10-03.txt).
  Families from the makers' Civitai pages: +Orgasm_Face-V1 SDXL (1407984), orgasmface_SDXL SDXL (152791),
  +Orgasmic_Face Pony (772604), orgasm_face_pony Pony (652977), [Malebolgia] Illustrious (1385041).
  Menus: plain SDXL models -> 4 LoRAs; CyberRealistic Pony -> 2; Realism Illustrious -> 1. Chest keeps the 4 SD 1.5 LoRAs.
- 2026-10-03: user answered 3 = leave SDXL_Vanilla gone (it was deleted by Claude's test, not removed by the user). Its description / hints / don't-want files and .metadata.json are kept.

## 1c list follows the models folder; "Remove model" (2026-10-03, ~15:20-15:35) - user answer 1 = Recycle Bin
User: "this menu needs to auto update if the model is gone. All of the model's details and texts ... need to be
removed. We need a button 'Remove Model' with a warning that this will remove prompt data from the nodes."
- model_adder.py: GET /freedom/models/list (fresh checkpoint list); POST /freedom/models/remove - refuses the loaded
  model; sends the model file, its .metadata.json and its saved texts (checkpoint_description / _prefix / _hints /
  _negative / model_family) to the Windows Recycle Bin (SHFileOperationW, FOF_ALLOWUNDO).
- checkpoint_picker.js: the - / + list re-reads the real list every 5 s (a gone model drops out, a new one appears,
  ComfyUI's own ckpt_name list too); "Remove model" button beside Load, in-page confirm box with the warning.
- Vanilla's 4 leftovers (.metadata.json, description, hints, don't-want) removed to the Recycle Bin (user's earlier
  "leave it gone" kept its texts; this request removes them).
- Test (ComfyUI restart 15:27; Claude's tab): removing the loaded model refused with message; a 4-byte dummy
  zz_remove_test(.safetensors) removed via the button -> Recycle Bin; a second dummy created after page load appeared
  in - / + within ~7 s, then removed via the button. The two dummies are in the Recycle Bin. Test copies of v03
  closed without saving. NOT committed.
- 2026-10-03 ~15:45 (user: "do the popup warning like the other nodes but add a field where they must type DELETE in caps"): Remove model's box now uses the other nodes' red ask-box style (prompt_slots .fpsl-ask), ignores Confirm for 0.5 s (double-click guard), and only removes when the field holds exactly DELETE (lowercase refused with a blink + message). Tested with dummies zz_remove_test3/4 (now in the Recycle Bin): warning visible, 'delete' refused, 'DELETE' removed it. Cause of the missing warning text in the user's screenshot NOT found (no global .warn style exists).
- 2026-10-03: user answered 1 = the Add model button accepts SDXL-family checkpoints only (as built); anything else is refused and left where it was.
- 2026-10-03: user answered 6 = the Add model button searches Civitai and Hugging Face only (no paid web search).

## STEP 7e shows exactly the Portrait Master words a Run sends (2026-10-03, ~16:00-16:50)
User: answer 1 to "build the read-only display, with (hair color:random)"; then (re-asked) answer 1 = "exactly what's
sent, from every Portrait Master box that adds words; '-' fields, blank age, switched-off / unused boxes never
appear in 7e or 7f".
- Found: freedom_portrait_control changes the chain at every Run - only one of 4c / 4d is on ("start" switch,
  default base), and the Prompt Styler (4h) is bypassed unless switched on. Today's sent words = 4c + 4e + 4f (+4g).
- freedom_portrait_control/pm_preview.py (new) + route POST /freedom/pm/preview: a COPY of the page's job gets the
  same _apply as a real Run, then the Portrait Master boxes feeding the router's random_appearance are run with
  Portrait Master's own code (a private copy of its module, so a real run is untouched); 7f's nationality rewrite
  applied; random picks shown as (name:random).
- freedom_face_router: in random_face mode returns ui {"pm_text": [...]} (what was really sent).
- freedom_prompt_slots: join_final (server) and joinParts / watcher (page) leave the typed Physical part out while the
  face part is the Portrait Master marker; 7f shows Portrait Master's words in place of the marker.
- freedom_prompt_slots/web/pm_display.js (new): while STEP 2a = random_face, 7e hides the typed Physical box (text kept)
  and shows "PORTRAIT MASTER'S WORDS - this is what the next Run sends (read-only)", refreshed when any Portrait Master
  dial changes; "At the last Run Portrait Master sent: ..." after each Run (same nationality rewrite as 7f).
- Backups: _backups/pm_7e_display_2026-10-03/. ComfyUI restarted 16:39 and 16:42.
- Test: real Run from Claude's tab (1 picture, saved to output/claude_tests_2026-10-03/pm7e_check, not the archive):
  router sent the same fixed words as 7e's preview, random fields filled where 7e showed (name:random); 7f sent no
  typed Physical text. Switching STEP 2a trained_face <-> random_face swaps the boxes. Seen on screen. Test copy closed.
- v03 sizes still NOT re-applied (7e will need more height too). NOT committed.
- 2026-10-03: user answered 1 = the 'Portrait Master's random words fight your own' question is settled (closed) by the 7e/7f change.
- 2026-10-03: user answered 1 = the pasted 'pages' paragraph needs nothing more (closed).

## Installs via the Add model button (2026-10-03, ~19:46) - user answer 1 (DreamShaper "Lightning DPM++ SDE")
- Downloaded from Civitai to the session scratchpad; SHA256 matched Civitai for both:
  - dreamshaperXL_lightningDPMSDE.safetensors  fdbe5635...0d44f64 (Civitai 112902 / version 354657)
  - bigasp_v20.safetensors                     6c77be50...213cc1edf (Civitai 502468 / version 991916)
- LUSTIFY GGWP (V7) (version 2155386, SHA d234c60d...2220f): Civitai download returns 401 (sign-in needed) - user to download it.
- Both brought in with POST /freedom/addmodel/start + the Windows file box (path typed into it). Full run passed:
  SDXL check, move to app_cabinet\...\Stable-diffusion, SHA256, Civitai found, Hugging Face same file found,
  description + hints written, no front text, no negative. Both appear in /freedom/models/list (1c).
- Seen in the written hints (not fixed): bigASP's maker text names score tags (score_7_up) but the front-text
  step said "no score tags" (the maker calls them optional); DreamShaper's "How to write" row picked up a
  useless fragment ("tags:").

## Downloads by Claude after the user signed in to Civitai (2026-10-03, ~20:15-20:37)
User: "i have logged into civitai but its too confusing for me. You will have to do the downlods".
- Claude's Chrome tab (signed in) downloaded to C:\Users\jespe\Downloads; SHA256 matched Civitai for both:
  - lustifyNSFWCheckpoint_ggwpV7.safetensors  d234c60d...2220f (version 2155386)
  - sdxlVanilla_v10Base.safetensors            9a706ffc...022b2 (version 256799)
- ERROR by Claude: Claude's status reply listed Vanilla as "needs you", but the user had already answered 3 = leave
  SDXL_Vanilla gone (and its texts went to the Recycle Bin). Vanilla was downloaded on that wrong report. It is NOT
  installed; it sits in Downloads awaiting the user's choice. A leftover partial download "Unconfirmed 318470.crdownload"
  (6.94 GB, same size as Vanilla) is also in Downloads, untouched.
- LUSTIFY installed with Add model (file box filled by WM_SETTEXT + BM_CLICK on that dialog only; windows-mcp was
  down). Full run passed: SDXL check, moved, SHA256, Civitai found, Hugging Face none, description + hints written,
  no front text, no negative. In /freedom/models/list. Seen: its "Settings" hint row says "not found".
- 2026-10-03: user answered 2 = keep Vanilla gone; the downloaded sdxlVanilla_v10Base.safetensors sent to the Recycle Bin
  (checked: gone from Downloads, listed in the Recycle Bin). Not installed.
- 2026-10-03: user answered 1 = leftover 'Unconfirmed 318470.crdownload' sent to the Recycle Bin.

## The three hint problems fixed from the makers' own data (2026-10-03, ~20:40-21:00)
User: fix the bigASP / DreamShaper / LUSTIFY hint problems "first ... use the developers data or civitai or hugging face".
Backups: _backups/hints_fix_2026-10-03/checkpoint_hints/. Script: scratchpad fix_hints.py. Read back via the routes.
- bigASP: NEW checkpoint_prefix/bigasp_v20 front = "score_7_up" (maker, Civitai 502468 Prompting: "I highly recommend
  putting a score tag ... I usually just use score_7_up"; "it must be at the beginning of the prompt"). 7c got those
  3 maker rows; the "tags:" scrap (from HF repo TheImposterImposters tags list) removed from 7d.
- DreamShaper: "tags:" scrap (oguzm HF README front-matter) replaced by the maker's own words (Civitai 112902
  "general purpose ... photos, art, anime, manga"), two of Lykon's own example-picture prompts (images 6935835,
  6936024 - checked posted by Lykon) and the example prompt in lykon/dreamshaper-xl-lightning's README.
- LUSTIFY: empty Settings row filled: settings saved in coyotte's 4 V7 example pictures (DPM++ 2M SDE, Karras, 35
  steps, CFG 3.5/3.2, 896x1152 / 1024x1024, 2nd pass 30-35 steps denoise 0.40-0.51); the V7 page's DMD2 + NAG
  advice; the maker's "Recommended workflow" (civitai 2503119, SDXL NON-DMD2 / DMD2 zips, downloaded signed-in,
  kept in scratchpad) - labelled as made for V8 Apex, not V7.
- Found, NOT fixed: bigASP "Settings" row quoting "High quality training data" (not a setting); bigASP's
  "Schedule: Kerras or Exponential ... Normal schedule will cause garbage outputs" missing from its hints; bigASP
  maker's negative suggestions (score_1, score_2, score_3; watermark) not in 8b; DreamShaper's 3 "Settings" rows
  are lines of Python code from the HF README. The Add model button's code (model_adder.py) is unchanged, so a
  new model can get the same kinds of problems.

## STEP 8b -> STEP 7f Don't-want shelf, 7f -> 7g, rf_/tf_ preset names (2026-10-03 evening, user)
- User: 8b becomes 7f right of 7e with 7e's package; final box 7f -> 7g; answer 1 = the shelf replaces
  "one don't-want text per model"; per-model texts become presets; names [rf or tf]_[model]_[typed]
  (rf = random face, tf = trained face, from STEP 2a); old names kept until Save (overwrite), which then
  asks rf/tf + model; every STEP 7 preset shows for every model, only Physical filters by STEP 2a;
  "no save as duplicates" built as: a name already on the shelf is refused.
- Prefixes everywhere: portrait_control.js pm_/tl_ -> rf_/tf_, facedetailer_presets.js pl_/tl_ -> rf_/tf_;
  saved files renamed: facedetailer/tf_denoise 0.15, trained_face/tf_susana closest 02, user/rf_susana closest 02.
  Backups: _backups/prefix_rf_tf_2026-10-03/.
- Code: freedom_prompt_slots nodes.py (FreedomNegativePrompt, shelf "negative" = freedom_negative_slots.json,
  duplicate-name refusal, 7g titles); web/prompt_slots.js (7f spec, naming, overwrite pick box, Physical
  filter by face mode - old physical presets: trigger word "lorasusana" in text = tf_, else rf_);
  negative_panel.js (stands down when 8b's text arrives by wire). Backups: _backups/step7f_negative_shelf_2026-10-03/.
- Breach noted: the 7f box was built without a green button while "what 7f's green button does" was still an
  open question; the 7a note sentence saying so was taken out. Question made live.
- Shelves: scene + rf_bigLust_v16_falling_01; new negative shelf rf_bigLust_v16_general_01 (v03's 8b text),
  rf_bigLust_v16_falling_01 (open-sky test Y1 words).
- "girl 16" physical preset (text "(fourteen year old girl:1.7)"): Claude refused to carry over or use it.
- v03 NOT edited yet: the user's Chrome tab shows "*Freedom_SDXL_v03" and Claude cannot read that tab.
  Edit script ready: logs/open_sky_2026-10-03/edit_v03_step7f.py. ComfyUI needs a restart for the new node.
- Answer 4 (7f green button): "the same button package as 7d and 7e" -> 7f has the green "Update the FINAL
  COMBINED PROMPT" button; 7g got a DON'T WANT section and a 2nd output "negative" (from its saved parts) that
  feeds ComfyUI's encoder; 7g's negative part starts as today's text so nothing changes until 7f's button.
- 2026-10-03: user answered 1 = bigASP 7d: the 'High quality training data' row replaced by 'Picture sizes it was trained on most: 832x1216, 1216x832, 832x1152, 1152x896, 896x1152, 1024x1024' (maker's Supported resolutions list, top 6 by image count). Backup: _backups/hints_fix_2026-10-03/step2_bigasp_sizes/.
- Answer 1 (names of the other per-model don't-want texts): rf_[model]_general_01 for Pony, Realism IL, both RealVisXL, ArienMix - added to freedom_negative_slots.json (7 presets now). checkpoint_negative/ files left in place.
- Answer 2 (STEP 8 after its box moved): STEP 8 frame + 8a note removed, steps renumbered 9->8, 10->9, 11->10, 12->11 in frames, titles and notes (in edit_v03_step7f.py, tested on a copy). facedetailer_presets.js comment updated.
- Answer 2 (Add model and 7f): Add model now writes BOTH the old per-model file and a 7f preset rf_<model>_general_01, after dropping our people-and-camera words that are the same or nearly the same as a maker word (old loses; same after ignoring case/weights/underscores/plural, same words in another order, or difflib ratio >= 0.85). Each drop is listed in the Add model steps. Tested on sample texts and 15 close pairs (no wrong drops; 'two boys' vs '2boys' is NOT caught). Backup: _backups/step7f_negative_shelf_2026-10-03/model_adder.py

## STEP 10b presets per model (asked 2026-10-03 ~21:20) - NOT started, awaiting answers
User: "make a preset for each model ... settings will need to AUTO load when the model is chosen, the existing watcher
(not a new watcher) will need to check that the proper 10b preset loads. Add ... a preset for 10b [to] the Add model button".
- Found (read-only): no KSampler/10b preset package exists; FaceDetailer presets (facedetailer_presets.js, scope
  "facedetailer" via /freedom/pm/*) are the pattern to copy. The only watcher that follows the 1c model is the
  "WATCHER:" line on 7c Summary Signal (checkpoint_prefix.js follow()/check()).
- User answered 3 = each model's preset gets its maker's settings where the maker gives them, today's 10b values
  (euler_ancestral, normal, 30 steps, CFG 5) where the maker gives none. Same process goes into Add model.
- User added: a text box at the bottom of 10b showing the maker's (developer's) settings, following the 1c model;
  the same existing watcher checks the proper preset loaded.
- Answer 2 (7f hints): hints_panel.js + __init__ HINT_PARTS got 7f (FreedomNegativePrompt, before freedom_parts_negative_box); 7f hints written for all 9 installed models from their Civitai pages with sources (bigLust, DreamShaper: none given); Add model now writes a 7f hint row too. Backup of hints: _backups/step7f_negative_shelf_2026-10-03/checkpoint_hints_before_7f/
- Answer 2 (7f hints): hints_panel.js + __init__ HINT_PARTS got 7f; 7f hints written for all 9 installed models from their Civitai pages with sources (bigLust, DreamShaper: none given); Add model writes a 7f hint row too. Hints backup: _backups/step7f_negative_shelf_2026-10-03/checkpoint_hints_before_7f/
- Answer 1 (fix Add model misreads) + "make sure the add model process double checks for the developer's documentation":
  model_adder.py: pick() skips fragments under 4 words; HF model-card settings block (--- ... ---) left out;
  recommended_score() finds a Pony chain or a single recommended score word in the FULL text (bigASP -> score_7_up);
  new step 4b reads documentation linked in the maker's Civitai text (HF repo/space card, GitHub README, gist,
  Civitai article, rentry), only when the page names the model 3+ times; each page read/skipped/failed is listed.
  Tested on the installed models' pages (no files moved/written). Saved data corrected: bigASP 7c front
  checkpoint_prefix/bigasp_v20 = score_7_up (maker quote kept); DreamShaper 7d "tags:" row removed.
  Backup: _backups/step7f_negative_shelf_2026-10-03/model_adder.py.before_docs
- 2026-10-03: user answered (range/choice rule): 'when the maker gives a range, double check with the community, do not assume, or guess, or rely on memory' -> pick within the maker's range/choices by what the community's posted pictures for that model version actually use (Civitai generation data), counted, not recalled.
- 2026-10-03: user: 'add that instruction to the process for future models' -> the Add model button's 10b preset step must also, for every maker range/choice, count the community's posted settings for that model version on Civitai and use the most-used value inside the maker's range (and say so when there are too few pictures to count). Added to the plan, step 7.
- Answer 1 (photo fix, all three): added to edit_v03_step7f.py - 4f photorealism_improvement off, 7d box '(photorealistic photo:1.3)' -> '(photorealistic:1.3)', photo words appended to the 7f box. Presets on the shelves left as they are.
- 2026-10-03: user answered 'Use that one' = the STEP 7c 'WATCHER:' line (checkpoint_prefix.js); build started.
- Group-7-words-per-model question: user answered 6 = drop for now ("I need to see how each model responds").
- 23:45 ComfyUI restarted by Claude (logs comfyui_2026-10-03_2345_*). v03 edit applied (edit_v03_step7f.py) after the user
  closed their tab; v03 backup = _backups/step7f_negative_shelf_2026-10-03/Freedom_SDXL_v03.json (identical to the 19:49 file).
- Bug found and fixed in test: reloadParts() never loaded the "negative" shelf (7f showed no name).
- Tested in Claude's tab (John Doe Chrome): 7f green button -> 7g DON'T WANT section + watcher; Save as "zz_test" ->
  rf_bigLust_v16_zz_test (then deleted); Save as "falling_01" refused as duplicate; Save (overwrite) on Cowgirl01 opens
  the rf/tf + model pick box (Cancel, nothing changed); 2a trained_face -> Physical shelf empty, random_face -> woman 18;
  one real Run (batch 1): success, 832x1216, finished_negative ends with the photo words. The test picture was archived
  by auto_save as output/freedom_archive/img_02080_.png. v03 not saved from Claude's tab; tab closed.


---

# FULL RECORD - the main Claude session of 2026-10-03 (window "Model prompt following investigation")

Written at the user's request at the end of the day: "add every painful detail to today's log". It covers this
session's whole day in time order. Other files already hold parts of it; each part below says where.
Two Claude sessions wrote to this file today. This one, and the "Add models" session (its sections: "Downloads by
Claude after the user signed in", "The three hint problems fixed", "STEP 10b presets per model" and single lines
inside them). Some of this session's evening lines (about 7f hints, Add model docs, the photo fix, the 23:45 test)
were appended while the other session's "STEP 10b" heading was the last one, so they sit under that heading. They
belong to this session and are repeated in order below.
Housekeeping done while writing this: a block that had been written twice (the first copy of "STEP 8b -> STEP 7f
Don't-want shelf ...", 20 lines, an older and shorter copy of the one that follows it) was removed.
Backup of the log before that: _backups/step7f_negative_shelf_2026-10-03/session_2026-10-03_hints_record.md.before_full_record

## A. Overnight (user asleep): why the prompt was ignored, a new model, the v03 workflow
In plain words: the art model in use (RealVisXL) did not understand tag words such as "cowgirl" (it drew a cowboy
hat), and old Pony quality words were still at the front of the prompt. A model that understands tags, Realism
Illustrious v5.5, followed the same words far better, so it was installed, given its own settings, and a test
workflow v03 was built.
Full detail: logs/session_2026-10-01_full_record.md section 32 (diagnosis, model choice, profile, v03 build) and
logs/REPO_comfyUI_Monitor_LOG.md "2026-10-03 overnight". Scripts/output: logs/realism_illustrious_v03_2026-10-03/.
User then: "call the new workflow v03" and later "v03 is now the current" (CLAUDE.md updated).

## B. Morning: the two misses (body fuller than "slim"; head not turned/looking down)
In plain words: "plump" in the breast words made the whole body chubby; the head words sat on page 2 of the prompt
(after the first 75 word-places), which the model weighs less. A tested wording fixed both 8/8 and 7/8.
Full detail: session_2026-10-01_full_record.md "32 (cont.)". User answer 4 = drop it all (nothing put in v03).

## C. Questions answered with explanations (no files changed)
- "What's a page? Is that a BREAK?" A page = one block of 75 word-places; ComfyUI cuts the prompt into such blocks
  and only the first block feeds the model's overall summary (comfy/sd1_clip.py, first_pooled = pooled[0:1]).
  BREAK is an A1111 word that forces a cut; ComfyUI's core has no BREAK.
- "Is it native to ComfyUI or something we built?" Native - it is in ComfyUI's own code (sd1_clip.py, 77 slots =
  75 words + start + end), and the same rule exists in the original CLIP model. Our three boxes only decide the order.
- "why sdxl only?" / "is sdxl the most updated version of sd?" - answered in the chat (the exact wording of that
  answer is not kept here); the user then chose answer 1 = Add model accepts SDXL-family models only.
- "So we have four main models (bigLust, Pony, Realism, RealVis), all made for NSFW?" - answered in the chat.

## D. STEP 1c picker; hints boxes 7c/7d/7e; Portrait Master in charge of 7e; banners
Detail: section 33 of session_2026-10-01_full_record.md and the first sections of this file.

## E. "Add model" and "Remove model" buttons
Detail: this file, sections "Add model button" (with the INCIDENT where the SDXL_Vanilla file was deleted because
Claude parked it in REPO_comfyUI\temp, which ComfyUI empties at every start - memory comfyui-temp-folder-is-wiped)
and "1c list follows the models folder; Remove model" (type DELETE box).

## F. The SD NSFW model chart (artifact)
- https://claude.ai/artifact/VAqy8e2pZ4hwfRm6pVrCtb (source: session scratchpad sd_nsfw_models.html), 5 versions.
- User asks, in order: list all SD NSFW models "even the newer ones"; keep everything, sizes in a 3rd column, a 4th
  column yes/no "can my system handle it, why"; remove non-SD models, 5th column release date, 6th column support
  (LoRAs / users); 7th column advertised features (from the makers' pages, not memory); "chart!" (make it a chart).
- Fixes after the user's screenshots: text was cut off -> fixed column widths and wrapping; the family label did not
  wrap (it was inline-flex) -> made inline; dates no longer break mid-date. Vanilla's warning rewritten shorter.
- While the chart was open the user saw an error box on screen and told Claude to close it ("you seem stuck",
  "you should probably close the error box"); it was closed.

## G. The Chest folders (F:\Chest\Stable Diffusion)
- Checked whether ComfyUI or Stable Diffusion uses F:\Chest\Stable Diffusion\safetensors, ...\My Stuff\ControlNet
  Models and ...\My Stuff\json: none of the three is referenced by ComfyUI's model paths, the launchers or the
  workflows (read-only check).
- LoRAs there that work with the chart's non-SD-1.5 models: 5 moved (user answer 2 = move) - see section "LoRA bank
  by family" and logs/lora_move_2026-10-03.txt.
- User: "I thought you went through this folder already. why is it still here?" - the move took only the 5 usable
  files; the rest (SD 1.5, video, a duplicate) were left. User: "please delete": 18 files sent to the Recycle Bin,
  list in logs/chest_lora_delete_2026-10-03.txt (4 from Lora\, 14 from Stable-diffusion\ incl. the duplicate
  japanese_girl_v1(jpn-girl).1).

## H. Photos showing up inside the picture (investigated alone, user away)
User: answer 2 (investigate), "I have to step away work on this on your own in a test environment".
In plain words: Portrait Master's "photorealism_improvement" switch adds "professional photo, balanced photo" and
the anime-trained model then draws photos IN the picture. All three changes together: 0 of 8 pictures had a photo
inside, against 8 of 8 before. Full detail: logs/photo_in_photo_2026-10-03/NOTES.md. User first parked it, then
(evening) answered 1 = apply all three - see section M.

## I. Switching models means the words must change (discussion)
User: "lets discuss this problem of switching models and suddenly the syntax needs to change". Options were laid
out; question kept open through the evening; at the end user answered 6 = "lets drop for now. I need to see how
each model responds."

## J. Pose words - research, the three planned installs, and the pose chart
- Pose-word sources per model (user answer 1, then "and the sd guys and the other models ... lustify v7, dreamshaper,
  bigaspv2"): logs/pose_words_2026-10-03/NOTES.md. In short: Stability AI's SDXL base card has no pose words (plain
  sentences; card says it "struggles with ... compositionality"); Pony / Illustrious / LUSTIFY read Danbooru tags;
  bigASP has its own tag list with training counts; RealVisXL, ArienMix, DreamShaper publish none; Portrait Master
  has its own pose list.
- Installs (user answer 1, DreamShaper "Lightning DPM++ SDE"): DreamShaper XL and bigASP v2 downloaded without
  sign-in, SHA256 checked, brought in with the Add model button (Claude typed the path into the Windows file box) -
  see "Installs via the Add model button". LUSTIFY needed sign-in (401); later installed by the other session.
  Note: while Claude typed the bigASP path, the user was typing in the Claude Code terminal; the path went into the
  file box correctly (checked by the job log).
- The chart (user: "I will need to look at the various word lists for poses in a chart"):
  https://claude.ai/artifact/QwDpUA9mszTzwrYmMwdfgU. 156 tags (Danbooru "Sexual positions" Positions section + the
  whole-pose sections of "Posture"; arm/hand/leg/foot sections left out), each with Danbooru's own meaning, today's
  Danbooru picture count and bigASP's training count (64 of 156 are in bigASP's list); Portrait Master's list below.
  Correction recorded: Portrait Master's pose list has 86 entries, not 85 as said in the morning (the file has no
  final newline, so a line count shows 85).
  Problems while building it: Danbooru answered "429 Too Many Requests" to one-by-one lookups -> switched to batched
  lookups (40 tags per call, 2 s pauses); the Windows Python's certificate store failed ("certificate has expired")
  -> used ComfyUI's Python with certifi; three wiki texts carried [b] markup -> stripped. Files:
  logs/pose_words_2026-10-03/ (gather.py, pose_rows.json, pose_word_chart.html).
  User: "i dont see it" -> Claude opened the artifact for the user (Artifact "open"); link and /artifacts given.

## K. Open sky / flying / falling (bigLust)
User: "my current prompts are not working, I want the couple to either be flying or floating the sky, not outer
space or on a tall mountain. What does the community say?"
- Community/maker sources read: Danbooru wiki midair / floating / flying / above clouds ("See also: mountain,
  space" - the user's two wrong results), bigASP's tag list (sky 821,976, mountain 155,134, cliff 34,764, flying
  29,214; no midair/floating/levitation), Civitai LoRA pages (Fly, Mid-air, Skydiving PONY XL, Floating - Pony,
  Floating Sex, Levitation). Reddit search could not be reached (its JSON search refused; web search gave no threads).
- The user's own scene words held "floating above the earth" twice (the 2nd copy after a ";"), "soft window light"
  and "85mm".
- User: "lets try without the addon and focus on the biglust for now". Test base = the user's own last bigLust run
  (ComfyUI history 00706b03), Portrait Master's words frozen as text, same seeds; script
  logs/open_sky_2026-10-03/sky_test.py, results NOTES.md, pictures output/claude_tests_2026-10-03/sky_* (87 files),
  sheets _sheet_sky_run1..6.jpg. Every picture looked at.
  Round 1-2: V0 user's words 1/4 in open sky (Earth from space, hilltop, lying on sand); V2 community words +
  don't-want words 8/8 open sky.
- User: "this is closer but because its not zoomed out, it implies a surface off camera" and "with the appearance of
  falling or flying". Rounds 3-6: zoom words alone (wide / very wide shot) 1/20 and three pictures with two women;
  removing Portrait Master's eye-detail words made no difference; a TALL picture (832x1216) + "he lies on his back in
  midair while she rides him" + "wind, hair flowing upward" = 4/8; + "a muscular man" + don't-want "2girls, multiple
  girls, yuri" = 5/8 whole couple in the air, several with a falling look, no second woman in 8/8.
- User: answer 1 = put it in v03, "but first" restructure STEP 8b - see section L.

## L. STEP 8b becomes STEP 7f (Don't-want shelf); final box 7f becomes 7g; preset names
User's words, in order:
1. "this changes the nature of node 8b: 7f will need to become 7g, 8b will need to become 7f ... moved over to the
   group seven node to the right of 7e, it will need the same button package and style as 7e; 8bnow7f current text
   prompt will need to be saved as [pm or tl]_general_01. Then the new prompts ... on both 7d and 8bnow7f will need
   to have their own presets [pm or tl]_falling_01"
2. Answer 1 = the shelf replaces "one don't-want text per model"; "any existing don't want text per model needs to
   become a preset"; "ALL of the group 7 nodes need to have presets that save as [pm or tl]_[model]_[user typed name];
   the save as needs to be updated for all group 7 nodes and existing preset names need to be updated."
3. "for the physical description nodes, anything that has the face trained lora trigger word in the prompt would be
   tl and portrait master would be pm" (the only trigger word today: "lorasusana"; no preset contains it).
4. Answer 4 = leave existing names for now; Save (overwrite) on one of them asks the user to pick then.
5. "not portrait master pm ... its supposed to be random face and there should already be existing prefix saving
   code" -> Claude found it in the STEP 11 face-repaint presets (tl_ / pl_ from STEP 2a).
6. "random face prefix should be rf and trained face should be tf, make all the changes. ... it comes from what is
   chosen in 2a".
7. Mid-work: "make sure all presets in group 7 are available under all models; just auto filter physical by random
   or trained; the rest ... visible to all models, trained or random. no save as duplicates".
8. "there should already be code for this" -> the 7f box reuses 7d/7e's shelf code (buildPartsSection).
9. Answer 4 on 7f's button = "it should have the same button package as 7d and 7e" (green button included).
10. Answer 1 = the other 5 models' don't-want texts become rf_[model]_general_01.
11. Answer 2 = remove STEP 8 and renumber the steps after it.
12. Answer 2 = Add model writes the don't-want text both ways, "but it looks for duplicate or near duplicate words or
    phrases, and the old words or phrase lose. Add this to the add model steps".
13. Answer 2 = 7f gets a "Hints for [model]" box, filled now from the makers' own advice.
14. Answer 1 = fix both Add model misreads, "and make sure the add model process double checks for the developers
    documentation".
15. Answer 1 = the photo fix, all three changes.

What was built (code):
- Prefixes everywhere: portrait_control.js pm_/tl_ -> rf_/tf_ (scope based: Portrait Master presets rf_, trained
  face recipes tf_), facedetailer_presets.js pl_/tl_ -> rf_/tf_ (from STEP 2a; refuses with 2a off), help texts.
  Saved files renamed: portrait_presets/facedetailer/tf_denoise 0.15, trained_face/tf_susana closest 02,
  user/rf_susana closest 02. No workflow referred to the old names. Backup _backups/prefix_rf_tf_2026-10-03/.
- freedom_prompt_slots/nodes.py: FreedomNegativePrompt (STEP 7f, shelf kind "negative" =
  user/default/freedom_negative_slots.json); FreedomFinalPrompt renamed 7g, new optional input "negative" (checked
  only) and 2nd output "negative" = the saved DON'T WANT part, ui "finished_negative"; Save as refuses a name already
  on the shelf (case-insensitive); Save (overwrite) refuses a rename onto another preset's name.
- freedom_prompt_slots/web/prompt_slots.js: NEGATIVE_SPEC; buildPresetName() = rf_/tf_ from STEP 2a + 1c model
  (file name without .safetensors) + typed name (a typed prefix/model is not doubled); Save as refuses with 2a off or
  no model; Save (overwrite) on a name without rf_/tf_ opens the confirm box with two pickers (rf/tf, and every
  installed model from /freedom/models/list) and renames to [rf|tf]_[model]_[old name]; Physical shelf shows only the
  presets of the 2a face mode (old names: "lorasusana" in the text = tf_, else rf_; trigger words read from
  /freedom/faceshelf/list), the dial walks that view and server calls use the whole-shelf slot; 7f green button puts
  its text in 7g's new DON'T WANT section; 7g watcher also watches Don't-want; Prompt Watcher shows the don't-want
  words after a Run.
- freedom_checkpoint_prefix/web/negative_panel.js: stands down when 8b's text arrives by wire (the old one-text-per-
  model panel).
- freedom_checkpoint_prefix/web/hints_panel.js + __init__.py HINT_PARTS: 7f hints box (before the don't-want box).
- 7f hints written for all 9 installed models from their Civitai pages (sources in the text): RealVisXL both
  (recommended list ending "open mouth"), CyberRealistic Pony (example with and without score words), Realism
  Illustrious (negative embedding first), ArienMix (its list), bigASP ("watermark" advice), LUSTIFY (NAG note, no
  list), bigLust and DreamShaper (none given). Backup _backups/step7f_negative_shelf_2026-10-03/checkpoint_hints_before_7f/.
- model_adder.py (Add model):
  - don't-want: merge_dont_want() drops our people-and-camera words that equal or nearly equal a maker word (same
    after ignoring case, weights, brackets, underscores, plural s; same words in another order; or difflib >= 0.85);
    the maker's word stays; every drop is listed in the step log; writes the old per-model file AND a 7f preset
    rf_<model>_general_01 (never over an existing name). Tested on sample texts and 15 look-alike pairs: no wrong
    drop; "two boys" vs "2boys" is NOT caught.
  - "7f" hint row written for new models.
  - misreads fixed: pick() skips lines under 4 words (the "tags:" scrap); Hugging Face model cards lose their top
    settings block (--- ... ---); recommended_score() finds a Pony chain or a single recommended score word in the
    full text (bigASP -> score_7_up; the old code only looked for "score_9" and in quotes cut at 220 letters).
  - new step 4b "Developer's documentation": follows documentation links in the maker's Civitai text (Hugging Face
    repo/space cards, GitHub READMEs, gists, Civitai articles, rentry), max 6, reads them, adds their facts with the
    page as source; a page counts only if it names the model at least 3 times (otherwise "skipped - it does not name
    this model"); unreadable pages are listed as "could not read". Tested on the installed models' pages without
    moving or writing anything: bigASP read civitai.com/articles/8423, skipped its captioning-tool pages (JoyCaption,
    JoyTag, tag gists); CyberRealistic Pony read its Hugging Face card; RealVisXL's collection link gave 401.
  - The two saved misreads were already corrected by the other session before this session got to them (bigASP
    front score_7_up written 20:48; DreamShaper "tags:" row replaced) - this session changed neither.
  - Backups: _backups/step7f_negative_shelf_2026-10-03/model_adder.py and model_adder.py.before_docs.
- Shelves: scene + rf_bigLust_v16_falling_01; negative shelf = rf_bigLust_v16_general_01 (v03's 8b text = bigLust's
  per-model text, checked equal), rf_bigLust_v16_falling_01 (open-sky Y1 words), and rf_ + model + _general_01 for
  cyberrealisticPony_v110, realismIllustriousBy_v55FP16, realvisxlV50_v50Bakedvae_full_fp16,
  realvisxlV50_v50LightningBakedvae, sdxl10ArienmixxlAsian_v45Pruned. The old checkpoint_negative/ files stay.

Things refused / rule breaches / mistakes, said as they happened:
- "girl 16" physical preset: its text asks for "(fourteen year old girl:1.7)" in a workflow that makes sexual
  pictures. Claude refused to rename, move, test or use it and recommended deleting it. It is still on the physical
  shelf (and, being without the trigger word, it shows in the random-face view). Not touched.
- Breach: Claude first built 7f WITHOUT a green button while "what 7f's green button does" was still an open
  question; said so, removed the 7a note sentence that assumed it, made the question live. User then answered 4.
- Claude first used "pm_" for the random-face prefix; the user corrected it (random face, not Portrait Master), then
  set rf_/tf_.
- Edit-script troubles (no effect on files): bash here-documents mangled backslashes twice (a Python string with
  \r, and a regex \b that became a backspace character so the STEP renumber check failed); fixed by writing the
  scripts as plain files. One script assertion stopped a write (two identical "return" lines in nodes.py) - nothing
  was written that time; redone on the right line.
- The user's Chrome window title showed "*Freedom_SDXL_v03" for over an hour, then another website's tab; Claude
  cannot read the user's own tabs, so v03 was not edited until the user said "Ive closed my comfy tab".

## M. Applying it to v03 (23:45) and testing
- Cross-session: the "Add models" session said it was editing __init__.py, checkpoint_prefix.js, a new
  ksampler_presets.js and model_adder.py. This session told it which of those files it had changed and that STEP 10
  becomes STEP 9 (its "10b" becomes "9b"); it now finds the KSampler by the words "Make the picture", which the
  renumber keeps ("STEP 9b  -  KSampler  -  Make the picture"). It was warned before the restart.
- Checks before editing: no Chrome window title with v03; v03 on disk unchanged since 19:49 and byte-identical to the
  backup _backups/step7f_negative_shelf_2026-10-03/Freedom_SDXL_v03.json; ComfyUI queue empty.
- ComfyUI stopped (PID 42240; its starter process was already gone) and started by Claude at 23:45 with the same
  command line, logs logs/comfyui_2026-10-03_2345_stdout.log / _stderr.log. No import errors; FreedomNegativePrompt
  known to the server.
- v03 edited by logs/open_sky_2026-10-03/edit_v03_step7f.py (text sources: preset_texts.json):
  - new box 55 FreedomNegativePrompt "STEP 7f  -  Don't-want Prompt" at (9250,100) 850x400, slot 2
    rf_bigLust_v16_falling_01, box = falling don't-want words + the photo words;
  - box 53 renamed "STEP 7g  -  FINAL COMBINED PROMPT", new input negative (link 95 from box 55), new output
    negative (link 96) -> box 5 text; final_parts.negative = today's don't-want text (so Run is unchanged until
    7f's green button);
  - box 5 (ComfyUI's encoder, old 8b) -> "STEP 7  -  CLIPTextEncode  -  encode the don't-want prompt  (ComfyUI's
    own)  (don't touch)" at (17100,100) in the plumbing frame; STEP 7 frame widened to x 10150;
  - 7d box: slot 3 rf_bigLust_v16_falling_01, "(photorealistic photo:1.3)" -> "(photorealistic:1.3)";
  - 4f photorealism_improvement False (named value and its list position 15);
  - 9b (now 8b) 832 x 1216;
  - 7a note rewritten for 7c-7g, 7f, the naming rule, the filter, the shelf files;
  - STEP 8 frame + 8a note (box 16) removed; 9->8, 10->9, 11->10, 12->11 in frames, titles and note texts
    (READ ME FIRST, 1b, 10a now say STEP 8/9/10/11).
  - last_node_id 55, last_link_id 96; 44 boxes.
- Test in Claude's own tab (John Doe Chrome, launch-page hop on 8190, v03 opened from the Workflows panel):
  - all of the above read back from the page; not flagged modified;
  - BUG: 7f shelf showed no name - reloadParts() only loaded the physical and scene shelves. Fixed (also loads
    "negative"); page reloaded by the hop; then 7f showed rf_bigLust_v16_falling_01, its saved window, all buttons,
    the banner "THE MODEL IS IN CHARGE: bigLust_v16" and the hint "none given on the maker's page";
  - 7f green button -> 7g DON'T WANT section ends with the photo words; watcher: "Out of date: Scene changed - press
    its green button." (correct: 7d's new words are not in 7g until its button is pressed);
  - Save as "zz_test" -> "rf_bigLust_v16_zz_test" in slot 8 (then deleted through the shelf's route); Save as
    "falling_01" -> refused: already on this shelf;
  - Save (overwrite) on Cowgirl01 -> the box "was saved before the naming rule ..." with the rf/tf picker and all 9
    models; Cancel -> "cancelled - nothing was changed"; dial put back to slot 3;
  - STEP 2a trained_face -> Physical shelf: nothing (no tf_ looks), message "showing the trained-face (tf_) looks";
    back to random_face -> woman 18;
  - one real Run (batch 1, from the page's own job): success, 832x1216, finished_negative ends "... 2girls, multiple
    girls, yuri, photo (object), photo inset, photo background, holding photo, picture frame, polaroid"; log line
    "STEP 7g FINAL COMBINED PROMPT sent (660 characters); changed since its green button: Scene". The picture was
    kept by auto_save: output/freedom_archive/img_02080_.png.
  - Claude's tab closed without saving; launch-page server stopped; v03 on disk = the 23:45 edit (not re-saved).

## N. Still open / to do (end of day)
- The user must press 7d's green button before the next Run, or 7g keeps the old scene words.
- v03 sizes from earlier in the day are still NOT re-applied (1c and the STEP 1 frame, 6c ~950 and the STEP 6 frame,
  7c, 7e). The new 7f box is 850x400 like 7e and was not checked for fit on screen.
- "girl 16" is still on the physical shelf.
- The Recycle Bin holds test files: zz_remove_test dummies (Remove model tests) and the Chest files.
- The old per-model don't-want files (user/default/checkpoint_negative/) still exist; nothing reads them in v03.
- Saved scene presets Cowgirl01 / Doggy01 / falling_01 still contain "(photorealistic photo:1.3)" (only the v03 box
  was changed); Save (overwrite) would update one.
- The test picture output/freedom_archive/img_02080_.png.
- Nothing committed today.

## Make-the-picture presets, one per model (STEP 10b -> 9b) - built and tested (2026-10-03 23:30 - 10-04 00:10)
Another session (repo-comfyui) removed STEP 8 meanwhile, so the KSampler is now "STEP 9b - KSampler - Make the picture".
- New web/ksampler_presets.js (freedom_checkpoint_prefix): finds the KSampler titled "... Make the picture" (not by step
  number). Top: presets package (Load, Save, Save as, Rename, Delete with the red confirm box), scope "ksampler" ->
  user/default/portrait_presets/ksampler/<model>.json, values sampler_name / scheduler / steps / cfg (seed left alone).
  Bottom: "MAKER'S SETTINGS for <model>" chart from user/default/checkpoint_settings/<model>.json (new route
  GET /freedom/ckptsettings/entry in __init__.py). window.__freedomKS.ensure/presetValues/dials/label.
- STEP 7c WATCHER (checkpoint_prefix.js): new follow10b() - on every 1c model change it loads the model's preset via
  ensure(), then reads the preset file and the 4 dials itself and compares; second part of the WATCHER line
  ("STEP 9b: preset '<model>' loaded - ... Checked." or red "PROBLEM - ...").
- model_adder.py: Remove model also recycles checkpoint_settings/<model>.json and portrait_presets/ksampler/<model>.json.
  (Add model's new preset step NOT built yet - Civitai shows picture settings only to a signed-in browser; asked user.)
- Research (all read 2026-10-03, record + pages in logs/ksampler_presets_2026-10-03/): makers' pages fresh for all 9;
  makers' example-picture settings and community counts read through the user's signed-in Chrome (Civitai's own
  image.getGenerationData, ~1 call/s; the public API and server-side calls return no picture settings). A1111's own
  code (app_cabinet/Stable_Diffusion_SDXL/modules/sd_samplers_kdiffusion.py) used for its per-sampler default schedule
  when a picture names none. Rule: maker's value; if the maker gives a range/choice, the community's most-used value
  inside it; maker gives none -> maker's example pictures.
  Presets: bigLust dpmpp_2m_sde/sgm_uniform/50/7 (maker pictures) | bigASP dpmpp_2m_sde/karras/40/3 |
  CyberPony euler_ancestral/normal/30/5 | DreamShaper dpmpp_sde/karras/4/2 (4:25 vs 5:24 vs 6:22) |
  LUSTIFY dpmpp_2m_sde/karras/35/3.5 | Realism IL euler_ancestral/normal/30/5 | RealVis full dpmpp_2m/karras/50/7 |
  RealVis Lightning dpmpp_sde/karras/5/2 (HF says 5; community in 4-6 favoured 6) | Arienmix dpmpp_3m_sde/karras/50/7.
- v03 edits (backups in _backups/ksampler_presets_2026-10-03/): node 7 size 550x300 -> 550x800, STEP 9 frame height
  900 -> 1400 (nothing in that space), 9a note's last bullet rewritten for the presets and "over 30 passes" -> per step,
  node 7 saved values = bigLust's preset (v03's model) so opening v03 no longer flags it changed. Written compact like
  the original; diff = only those fields.
- Tested in Claude's tab (v03 opened via the Workflows panel; file never saved from the tab): open -> bigLust preset
  loaded + watcher green; switching 1c to bigASP, DreamShaper, RealVis Lightning, CyberPony -> dials changed each time,
  watcher green; a preset broken on purpose -> watcher red with the exact dial (restored); Save as + Delete (confirm
  box) on zz_claude_test -> worked, removed. Panel fits inside its frame (ComfyUI 1.53.6 page-drawn nodes give widgets
  flex:1 -> panels set flex:none). Not committed.
- 2026-10-04: user answered the Add-model preset question with a new option 4: 'Use the first number in the range, 4-6 -> 4, but then make sure the hints reflects the maker's recommended range in elementary school language.'
- 2026-10-04: user queued next task (going to sleep, 'just install without me'): after this project is installed, install https://github.com/Firetheft/ComfyUI_Civitai_Gallery as node 13, install and test as normal, inside a copy. User is logged in to Civitai. Their understanding: it detects their models and offers the matching LoRAs and other tools from Civitai.

## Add model makes the 9b preset (2026-10-04 ~01:00-01:55) - user answers: 4 = first number of a range, 1 = first method named
- New custom_nodes/freedom_checkpoint_prefix/ks_from_text.py: reads steps / CFG / method / schedule from the maker's words
  (Civitai version page, then model page, then HF card, then linked docs). First number of a range or list; first method
  named; schedule written right after the method or on a "Schedule" line; nothing said -> old 9b (euler_ancestral, normal,
  30, 5 - user's answer 3 of 2026-10-03). Skips hires/upscale/refiner/detailer/inpaint/training lines and lines about a
  fast version this file is not (turbo/lightning/hyper/lcm/dmd/flash); this version's own kind read first.
  plain_rows(): plain-words rows (maker's words, value used, what it does, too much / too little) + maker's line + source.
- model_adder.py step 5b: writes portrait_presets/ksampler/<model>.json, checkpoint_settings/<model>.json and adds the
  rows to the 7d hints; at CFG 1 adds a warning row (comfy/samplers.py:610 drops the don't-want at cfg 1.0). Backup:
  _backups/ksampler_presets_2026-10-03/model_adder.before_9b_step.py.
- Offline test on the 9 saved maker pages: bigASP 2m_sde/karras/40/2.0; CyberPony dpmpp_sde/karras/30/5; DreamShaper
  dpmpp_sde/karras/3/2; RealVis full dpmpp_sde/karras/30/5 (after the fast-version filter; before it, the Turbo line was
  wrongly used); RealVis Lightning dpmpp_sde/karras/4/1; Arienmix 3m_sde/karras/50/5; bigLust, LUSTIFY: maker page gives
  nothing -> old 9b; Realism IL: "DPM SDE" is not a real method name, so Euler A (the next one named) is used.
- ComfyUI restarted 01:49 by Claude (same command line; logs/comfyui_2026-10-04_0149_*.log).
- Live test: RealVis Lightning moved out (files backed up to _backups/addmodel_test_2026-10-04/), brought back with Add
  model: Civitai + HF found, preset dpmpp_sde/karras/4/1.0 written, settings text + 7d plain rows + CFG-1 warning
  written; read back through ComfyUI's routes. Then the test's files were moved to
  logs/ksampler_presets_2026-10-03/addmodel_test_written_2026-10-04/ and the original files restored (its 5-step CFG-2
  community-count preset back); 7f shelf unchanged.

## Node 13 request: ComfyUI_Civitai_Gallery - reviewed and tested in a throwaway sandbox, NOT installed (2026-10-04 ~02:00-02:40)
User (going to sleep): "install this one as node 13 ... install and test as you normally do, inside a copy ... just install without me."
- Code read (commit 669fbbb, 2026-02-10, v1.1.4; scratchpad clone). Python part (961 lines) readable: talks only to
  civitai.com / civitai.work; writes its settings, favorites and an optional Civitai API key (plain text config.json) in
  its own folder; downloads go into the model folders (needs an API key).
- The two page scripts (js/, ~680 KB) are OBFUSCATED (scrambled) in every version since the first commit - cannot be
  read or reviewed. They would run inside every ComfyUI page.
- Default address: with its "International" box OFF the node uses civitai.work (not civitai.com) and would send the
  API key there; civitai.work answered 503/502 tonight and is not shown to be Civitai's. In the UI the box started ON.
- What it does (tested): "Civitai Images Gallery" lists Civitai pictures; Civitai's public data no longer carries
  prompts/settings (50 of 50 without), so the gallery is empty unless "No Prompt" is ticked, and then there is no
  prompt to import. "Civitai Models Gallery" browses models/LoRAs by type/base model with Download buttons (API key
  needed) and marks files you already have (check_files_exist: bigasp_v20 -> true). It does NOT look at your models
  to suggest matching LoRAs - you pick the filters.
- This PC: the node's Python cannot reach civitai.com (certificate "expired", same as Add model on 10-03); fixed in the
  sandbox only by starting it with SSL_CERT_FILE = the venv's certifi cacert.pem.
- Sandbox: separate ComfyUI on 127.0.0.1:8189, --cpu, base dir = scratchpad cg_sandbox (only this node), logs
  logs/civitai_gallery_sandbox_2026-10-04*_std*.log. Page traffic watched: only 127.0.0.1:8189, image.civitai.com,
  blobs-b2.civitai.com. Sandbox stopped. Main ComfyUI (8188), v03 and the real custom_nodes untouched.
- 2026-10-04: user answered 2 = do NOT install ComfyUI_Civitai_Gallery; instead search the internet / community sites / Reddit / GitHub for a browser or similar that still has developer and community support, then report on everything the user has said is important.
- 2026-10-04 ~03:00: research report done (4 researchers + writer): logs/reports/ComfyUI Civitai browser options.md,
  notes in logs/research_notes/ComfyUI Civitai browser options/. Nothing installed. Key facts: ComfyUI-Lora-Manager best
  fit (very active; fingerprint lookup; civitai.red; Nodes 2.0) but settings in Windows profile, files beside LoRAs,
  permanent deletes; no tool hides LoRAs by the loaded model's family like our STEP 6c. Civitai /api/v1/images returns
  picture settings again when asked with withMeta=true (since 2026-06-05) - no sign-in needed, so a server-side
  community count IS possible. civitai.red is official (all content since 2026-04-15); civitai.work unofficial.
- 2026-10-04: user answered 1 = try ComfyUI-Lora-Manager in a throwaway sandbox; 'let [it] update whatever folders it wants to including the app_cabinet'.

## ComfyUI-Lora-Manager tried in a throwaway sandbox (2026-10-04 ~03:20-03:50) - user answer 1, "let [it] update whatever folders it wants including the app_cabinet"
- Code: willmiao/ComfyUI-Lora-Manager f94c6b7 (2026-10-03, v1.2.4), readable; system commands only open Explorer.
  Needs 12 small packages ComfyUI's venv lacks (GitPython, aiohttp_socks, aiosqlite, beautifulsoup4, brotli, gitdb,
  natsort, olefile, python-socks, smmap, soupsieve, toml) - installed ONLY into the sandbox's own pydeps folder
  (PYTHONPATH), ComfyUI's venv untouched.
- Sandbox: ComfyUI on 127.0.0.1:8189 --cpu, base dir scratchpad lm_sandbox, real model folders via extra_model_paths,
  SSL_CERT_FILE=certifi. Logs: logs/lora_manager_sandbox_2026-10-04_std*.log. Stopped afterwards.
- Before: 7 info files beside the models backed up to _backups/lora_manager_test_2026-10-04/ (sidecars.tar + file lists).
- Result: found the LoRA and checkpoint folders by itself; Fetch got Civitai info for 8/8 LoRAs and 9/9 checkpoints
  (38 s); families match ours (Pony, Illustrious, SDXL 1.0; LoRAs also Flux.1 D, ZImageBase). Page traffic: only the
  sandbox itself. Left in place as allowed: 30 new files beside the models (.metadata.json + .jpeg/.mp4 previews) and
  4 existing checkpoint .metadata.json rewritten; settings in C:\Users\jespe\AppData\Local\ComfyUI-LoRA-Manager\.
  .safetensors files untouched; main ComfyUI's LoRA and checkpoint lists unchanged. It adds 14+ workflow boxes
  ("... (LoraManager)"). It did not see REPO_comfyUI\models\loras (faces) - the sandbox used its own base folder.
- 2026-10-04: user answered 1 = install LoRA Manager as is; plus: 'I'm asking you to install a process that does this automatically when comfy launches, it should check for new loras and locate the correct information, and hide the lora from incompatible models. This needs a process or the existing watcher.'

## LoRA Manager installed for real + the automatic LoRA check (2026-10-04 ~03:40-04:05) - user asleep, "you have to set this up"
- Installed willmiao/ComfyUI-Lora-Manager f94c6b7 into REPO_comfyUI/custom_nodes/ComfyUI-Lora-Manager; its 12 packages
  into ComfyUI's venv (pip check: no broken requirements). Civitai fetch works from the real ComfyUI WITHOUT the
  certificate change (tested on japanese_girl). ComfyUI restarted 03:45 and 03:48 (same command line; logs/comfyui_*).
- freedom_lora_stack/family.py: automatic check - 30 s after start, then every 5 min: every checkpoint and LoRA (not
  faces/) compared with user/default/model_family + lora_info; never-checked or changed (size/date stamp, new field)
  files are looked up by fingerprint (family, trigger, description); when anything is new, and once per start, LoRA
  Manager is asked to rescan + "fetch all" (it only fetches models it has not identified). Status route
  /freedom/lorastack/autocheck. Log lines "[Freedom] LoRA bank auto-check: ...".
- nodes.py run(): finds the checkpoint feeding the bank in the job (hidden PROMPT/UNIQUE_ID, following 'model' links)
  and skips any LoRA not of that checkpoint's family (logged: "skipped, not the loaded model's family").
- checkpoint_prefix.js: the STEP 7c WATCHER gets a 3rd part "LoRAs: every LoRA in use is made for <family> models.
  Checked." or red "PROBLEM - row N <lora> is not made for <family> models; it is skipped when you Run." (every 10 s and
  on model change; rows never changed; no counts of hidden LoRAs). Backups: _backups/lora_autocheck_2026-10-04/.
- Tests: first auto-check found 5 never-checked files (LUSTIFY ckpt; Flux/Z-Image/Wan LoRAs -> family "other"); LoRA
  Manager fetched 3 of 7. A copied test LoRA (zz_autocheck_test) was found by the 5-min check: family sdxl, trigger,
  description; LoRA Manager wrote its preview+info; bank offered it only for plain SDXL models. Watcher red with a Pony
  LoRA in row 1 on bigASP. Real Run: "applied japanese_girl ... skipped orgasm_face_pony (Pony; model bigasp is plain
  SDXL)". Test LoRA + its files + entry -> Recycle Bin. The run saved 4 test pictures into output/freedom_archive
  (img_02104-02107) - left there (the viewer links archive names). v03 not written by the tests.
- 2026-10-04: user answered 1 = the Add model button counts other people's Civitai pictures (public API withMeta=true) and uses the most-used value inside the maker's range/choices, like tonight's 9.

## Add model counts other people's pictures for ranges and choices (2026-10-04 ~08:00-08:25) - user answer 1
- ks_from_text.py: the maker's whole range is kept ({"lo","hi"} for "3-6"/"30+", {"list"} for "2.0 or 3.0"), every
  schedule a Schedule line names; apply_community() counts other people's pictures (normalize_meta, A1111 per-sampler
  default schedule when a picture names none) and takes the most-used value INSIDE the maker's range / among the
  maker's choices (tie -> the one the maker named first / lowest). Method decided first; when the winning method has
  its own steps written after it ("DPM++ 2M Karras (50+ steps)") that range is used, counting only that method's
  pictures; "Euler a" with no schedule of its own -> old 9b "normal". Nothing counted -> first number / first named,
  said in the hints. plain_rows() says how many pictures and the counts.
- model_adder.py community_metas(): civitai.red/api/v1/images?modelVersionId=..&withMeta=true&nsfw=X, 2 x 100,
  maker's own pictures left out, retries on 429/5xx. civitai.com returned 0 pictures without a sign-in, civitai.red 90
  (bigASP v2, measured 2026-10-04).
- Offline test on the 9 saved maker pages + live counts: bigASP 2m_sde/karras/40/3; RealVis full 2m/karras/50/5;
  DreamShaper sde/karras/5/2; RealVis Lightning sde/karras/6/1.5; CyberPony euler_a/normal/40/5 (30 tonight by the
  browser count; 40 beat 30 by 20 to 19 in this sample); Realism IL euler_a/normal/30/5; Arienmix 3m_sde/karras/50/5;
  bigLust, LUSTIFY: no range -> unchanged.
- Live test through the button with RealVis full (moved out, backups in _backups/addmodel_test2_2026-10-04/): 192
  pictures read, 139 with settings, preset dpmpp_2m/karras/50/5 with plain-words reasons; test output kept in
  logs/ksampler_presets_2026-10-03/addmodel_test2_written_2026-10-04/, originals restored (its preset back to the one
  from the 10-03 count). ComfyUI restarted 08:17 and ~08:25.
- The 9 existing presets were NOT changed.
- 2026-10-04: user answered 1 = add the plain-words rows (maker's range + community count) to the 9 models' 7d hints.
- 2026-10-04 ~08:35: plain-words rows (Steps/CFG/Method/Schedule: maker's words + community count + preset value + what it does, and 'Where to see it') appended to the 7d hints of the 9 models, from logs/ksampler_presets_2026-10-03/ks_models.json; all 9 presets still matched the counts. Backup of all hints: _backups/hints_plain_rows_2026-10-04/. Read back through /freedom/ckpthints/entry (live, no restart).
- 2026-10-04: user answered 1 = the 9 presets keep their community-count numbers. New request: any model/LoRA install step that needs a website login must show a popup (site, activity, log in first, else a less accurate alternative or skip), middle school language for adults.
- 2026-10-04: user answered 1 = build the login popup now, in the Add model button.
- 2026-10-04: user: build the popup with a key box ('paste a key and go on, use the less accurate way, or skip that step; key saved only on this PC, never inside the workflow') and test it.

## Website login popup in Add model (2026-10-04 ~08:40-09:05) - user: "paste a key and go on, use the less accurate way, or skip that step; key saved only on this PC, never inside the workflow ... test it"
- model_adder.py: every website call goes through _open(): a key saved for that site (user/default/freedom_site_keys.json,
  git-ignored by user/default/*) is sent only to its own site as "Authorization: Bearer". A 401/403 whose text asks for a
  login (Civitai "requires you to be logged in", HF "be authenticated ... Please log in") raises LoginNeeded; other
  refusals (e.g. the HF collection link's "Invalid username or password.") do not. with_login() pauses the job
  (state "waiting", JOB["ask"]) until the page answers POST /freedom/addmodel/answer (key / alternative / skip); no
  answer in 15 min -> skip. Wrapped: Civitai lookup (skip only), HF search/repo/model card (skip only), docs pages (skip
  only), other people's pictures (less accurate way = maker's first number / first named; skip = no 9b preset).
  Key-making steps from the sites' own help pages (developer.civitai.com getting-started/authentication; HF
  security-tokens, models-gated). Test route POST /freedom/addmodel/logintest (same path, any real URL).
- checkpoint_picker.js: loginWatch() every 2 s; popup in middle school language: "<Site> needs to be accessed in order
  to <activity>. You will need to log in to <Site> first before going forward ..." + how-to steps + key box + "If you
  can't log in, the process will use a less accurate way: ..., or you can skip this step entirely: ...".
- Tests (ComfyUI restarted 08:55; Claude's tab, real website answers): locked HF model card (FLUX.1-dev) -> popup; empty
  key -> box blinks; made-up key -> saved, retried, HF still refused -> popup again with "key ... was not accepted";
  Skip -> skipped. Locked Civitai file -> popup with all 3 buttons; "less accurate way" -> used. Normal Add model run
  (RealVis full) -> no popup, all steps as before; originals restored. Test key file -> Recycle Bin.
- 2026-10-04: user answered 1 = fix the Add model bug that reads Hugging Face collection links as model pages.
- 2026-10-04 ~09:05: Hugging Face collection fix in model_adder.py: a huggingface.co/collections/<owner>/<slug> link is read
  through api/collections; each listed model (up to 20) is checked for this exact file by fingerprint; the match's own
  page is read (and, being proved by fingerprint, is not thrown out by the "names this model" check), or a plain line
  says none holds the file / the match was already read. Tests (ComfyUI restarted 09:00, 09:02; scratchpad
  addmodel_cycle.sh, originals restored each time): RealVis full -> "the one with this exact file is
  SG161222/RealVisXL_V5.0, already read above" (no red 401 line); RealVis Lightning -> collection led to the maker's
  own page SG161222/RealVisXL_V5.0_Lightning, "7 new fact(s)" (before: only a copy by someone else was found).
- 2026-10-04: user: remove 'plain words' from the labels ("why would a user want to know that you have decided to speak in plain words").
- 2026-10-04 ~09:15: ' - plain words' removed from the row labels in the 9 hint files and in ks_from_text.py (labels now Steps / CFG / Method / Schedule). Backups: _backups/remove_plain_words_label_2026-10-04/. Left alone (different meaning, not labels): the Portrait Master hint 'written with no brackets, as plain words' and a code note/log line in freedom_prompt_slots. ComfyUI restarted.
- 2026-10-04: user answered 1 = rewrite all hint rows added for the 9 models (who said it, warning or not, why it matters, if/then) and make Add model write new rows this way.
- 2026-10-04 ~09:00-09:35: hint rows rewritten (user answer 1). 9 models: the Steps / CFG / Method / Schedule / "Where these
  settings go" rows, plus the rows Claude added earlier on 10-03/04 (bigASP score-word rows in 7c + best-sizes row;
  DreamShaper "How the makers write" rows; LUSTIFY settings/DMD2/workflow rows) now say who said it ("the people who
  made <model>"), mark warnings ("WARNING"), say why it matters and what to do ("If you change it by hand, ...").
  Script kept: logs/ksampler_presets_2026-10-03/rewrite_rows_2026-10-04.py. Backups:
  _backups/hint_rows_rewrite_2026-10-04/. A first run left "{m}" unfilled - fixed in all 9 files.
- ks_from_text.plain_rows(res, model) writes Add model's rows the same way; warning sentences detected; a schedule
  named only in a warning sentence is no longer a choice (bigASP's Normal was listed as one - found in the live test)
  and the row says "Never pick normal". Live tests with bigASP (originals restored each time). ComfyUI restarted.
- Not changed: the STEP 9b MAKER'S SETTINGS text of the 9 models (still the 10-03 "why" wording), and the older rows
  written by the Add model button / earlier sessions ("Settings (maker)", "How to write (maker)", ...).
- 2026-10-04: user answered 1 = fix the wording of the 9 models' STEP 9b MAKER'S SETTINGS panels, keeping every fact, count and source (not the same text as the hints).
- 2026-10-04 ~09:45: STEP 9b MAKER'S SETTINGS panels of the 9 models reworded (same facts, counts and sources; labels 'Why the method is ...', 'Why the steps are ...', 'Good to know'; warnings marked). Script: logs/ksampler_presets_2026-10-03/rewrite_panels_2026-10-04.py, then 'To pick one, I counted N ...' replaced by 'Of N pictures ... the counts were:' in 8 panels (no 'I' in customer text). Backups: _backups/settings_panel_wording_2026-10-04/. Read back through /freedom/ckptsettings/entry (live).
- 2026-10-04: user answered 1 = reword the older '(maker)' hint rows the same way (who said it, warnings, what to do), keeping every quote and source.
- 2026-10-04 ~10:00: 66 older hint rows that mentioned the maker reworded (who said it - 'the people who made <model>', warnings/CAUTION marked, what to do), every quote/list/number/source kept. Left alone: DreamShaper's 3 rows of Python code (separate open question). One fact corrected while rewording: CyberRealistic Pony's settings row now lists all three methods its page names (DPM++ SDE Karras, DPM++ 2M Karras, Euler a; the old row had two). Script + row list: logs/ksampler_presets_2026-10-03/reword_older_rows.py, maker_rows.json. Backups: _backups/older_rows_wording_2026-10-04/. Not changed: the Add model button's own row() labels for future models ('Front words (maker)' etc.). User sent another '1' mid-turn - no new question was open; not treated as an answer.
- 2026-10-04: user answered 1 = replace DreamShaper's three code rows with one plain row.
- 2026-10-04: done - the 3 code rows in DreamShaper's 7d hints replaced by 'Their Hugging Face example | ... 4 steps and CFG 2 ...'; backup _backups/older_rows_wording_2026-10-04/dreamshaperXL_lightningDPMSDE.before_code_rows.json.
- 2026-10-04: user answered 1 = Add model writes its other hint rows the new way too.
- 2026-10-04 ~14:30: Add model's other hint rows now written the new way (model_adder.maker_rows: "Front words from the
  makers | The people who made <model> say: "quote" (source)", WARNING marked; "Trigger words listed on Civitai"; "Uses
  Danbooru tags?" explained; "None found on the pages of the people who made <model>"). The live test showed false
  WARNINGs ("not only", "If you don't") - the detector (ks_from_text.WARN) is now real warning language only
  (warning, never, avoid, garbage, will cause, do not use, don't use, only with); a first attempt at that edit put
  control characters in the pattern (heredoc) - rewritten from a file, all freedom_* code checked: none left.
  Tests: bigASP and CyberRealistic Pony through the button (originals restored). Backup: _backups/older_rows_wording_2026-10-04/model_adder.before_rows.py.
  Seen in the test, NOT fixed (open question about the button's hint problems): lines from bigASP's training article
  land under "Front words" / "How to write" / "Body and face words"; CyberRealistic Pony's don't-want list lands under
  "Front words" and "Body and face words" while its 7f says "None found".
- 2026-10-04 ~14:35: 'avoid' now counts as a warning only when it starts a sentence (instruction), so bigASP's watermark tip is no longer marked WARNING; DreamShaper's 'Avoid going too far above 1024' still is. ComfyUI restarted.
- 2026-10-04: user: say 'starting words' not 'front words'.
- 2026-10-04 ~14:45: 'front words' -> 'starting words' in the 8 hint files that had it, in model_adder.py (row label + a comment) and checkpoint_picker.js (Remove model warning text). 'front text' (STEP 7c wording) not changed - still a parked question. Backups: _backups/starting_words_2026-10-04/. ComfyUI restarted.
- 2026-10-04: user answered 1 = fix Add model so don't-want lists go only under Don't-want words and sentences about how a model was trained are left out.

## 2026-10-04 - Add model: each quote under the right heading (user answer 1)

What changed in `custom_nodes/freedom_checkpoint_prefix/model_adder.py` (backup before: `_backups/starting_words_2026-10-04/model_adder.before_sorting.py`):
- A don't-want list counts only when it has 3+ DIFFERENT don't-want terms, at least 4 comma items, mostly short (no item over 8 words). Before, a bigASP paragraph saying "watermark" three times counted as a list and was written into 8b's don't-want text.
- Training talk is left out sentence by sentence: under a training heading, each sentence about training (trained, dataset, captions, quality model, bucketing, JoyTag, OWLv2, fine-tune, "% of the time", ...), and in a Civitai article (a making-of write-up) every sentence that does not tell the reader what to do. A training sentence that also gives advice ("trained on a hybrid dataset, meaning it understands ...") stays. Where a sentence was left out mid-quote, " ... " marks the gap.
- Model card web code is taken out (`<b>`, `<br>`), and page labels with nothing after them ("Recommended Negative Prompt:", "or another negative prompt") are not quoted.
- A quote under "Don't-want words" starts at the sentence that talks about don't-want words (it was cut off before reaching it).

Tests (Add model run for real, originals put back each time; output in `logs/ksampler_presets_2026-10-03/addmodel_sort4_<model>_written_2026-10-04/`):
- bigASP: no training lines; don't-want rows now say "... put lower scores in the negative ... score_1, score_2, score_3" and "... Adding watermark to negatives might help ..."; 8b don't-want text no longer made from prose (none written).
- CyberRealistic Pony: lists only under Don't-want; 8b gets the whole list.
- LUSTIFY: don't-want row starts at "And now that NAG ... negative prompts".
- RealVis full: no web code; Don't-want row is the list; label lines gone.
- 7f shelf unchanged after every test. No errors in `logs/comfyui_2026-10-04_1803_stderr.log`.
- One test round stopped once because the background LoRA check was reading CyberPony's file at that moment (file busy); its saved texts were put back and the test re-run after the check finished.
Not changed (outside this task): RealVis full still quotes the maker's Turbo/Lightning settings lines from the shared page under "Settings from the makers".

## 2026-10-04 - bigASP gets don't-want words (user answer 1)

The user said yes to adding the don't-want words bigASP's makers suggest on civitai.com/models/502468 ("put lower scores in the negative ... score_1, score_2, score_3"; "Adding watermark to negatives might help").
- Wrote `user/default/checkpoint_negative/bigasp_v20.safetensors.json` and added `rf_bigasp_v20_general_01` to the 7f shelf (`freedom_negative_slots.json`; backup before: `_backups/bigasp_dont_want_2026-10-04/`). No other entry touched.
- Text: the usual "people" words every model's entry starts with (Add model's PEOPLE_WORDS), then `score_1, score_2, score_3, watermark`.
- Written directly, not through Add model's merge_dont_want: its look-alike check (0.85 similar) treats score_1 / score_2 / score_3 as copies of each other and keeps one. Same cause as CyberRealistic Pony losing score_6 / score_5. The other ComfyUI session was told.
- Checked: `/freedom/ckptneg/entry?ckpt=bigasp_v20.safetensors` returns the new text; the 7f shelf list (`/freedom/partslots/negative/list`) returns the new entry.

## 2026-10-04 - bigASP: separate warning row under its Schedule row (user answer 1)

Added one row to bigASP's 7d hints (`user/default/checkpoint_hints/bigasp_v20.safetensors.json`, backup before: `_backups/bigasp_warning_row_2026-10-04/`), right under "Schedule: Karras - WARNING: never Normal":
"WARNING - never the Normal schedule | The people who made bigASP warn: "Normal schedule will cause garbage outputs." (civitai.com/models/502468 (v2.0)). ..." - who said it, why it matters (STEP 9b's scheduler list has Normal), what happens (noise or a mess), what to do (karras, the preset's value, or exponential; or pick bigASP again in 1c).
Checked: `/freedom/ckpthints/entry?ckpt=bigasp_v20.safetensors&part=7d` returns the new row. Only bigASP's file changed; Add model was not changed.

## 2026-10-04 - "front text" renamed to "starting words" (user answer 1)

Correction: I had told the user "front text" shows nowhere on screen. Wrong - it was in the STEP 7c box's name in ComfyUI's add-node list ("Freedom Summary Signal (model's front text + your words, page 1)") and in two hover tips (its ON/OFF switch and its word box), plus the trigger tip in the prompt box.
Changed (wording only; backups in `_backups/starting_words_code_2026-10-04/`): display name, tooltips, log lines and comments in `freedom_checkpoint_prefix/__init__.py`, comments in `web/checkpoint_prefix.js`, Add model's step message and header in `model_adder.py`, a comment and the trigger tooltip in `freedom_prompt_slots/nodes.py` (other session told).
Checked after restart (`logs/comfyui_2026-10-04_1856_*`): `/object_info` shows the new name and tips; the words "front text" appear nowhere in /object_info; no errors.
NOT changed, waiting on the user: the box's internal type name FreedomCheckpointFrontText (saved inside v01, v02, v03 and the v09 archive - renaming it alone would make those files show the box as missing), the `/freedom/ckptfront/*` routes and the stored "front" key.

## 2026-10-04 - STEP 7c box's hidden names renamed (user answer 1: rename, update only v03)

- Class FreedomCheckpointFrontText -> FreedomCheckpointStartingWords (`freedom_checkpoint_prefix/__init__.py`, `web/checkpoint_prefix.js`, `web/hints_panel.js`, and 2 lookups in the other session's `freedom_prompt_slots/web/prompt_slots.js` - that session told).
- Web addresses /freedom/ckptfront/{entry,save,delete} -> /freedom/ckptstart/...; the old ones now answer 404.
- Stored label "front" -> "starting_words" in `user/default/checkpoint_prefix/*.json` (3 files converted; Add model writes the new label).
- Panel's own names: this.front -> this.startingWords, panel ids freedom_ckpt_front_panel -> freedom_ckpt_start_panel, widget type FREEDOM_CKPT_FRONT -> FREEDOM_CKPT_START.
- `Freedom_SDXL_v03.json`: only the box's type and "Node name for S&R" changed (checked: identical to the backup apart from the name).
- Not changed: the box's output dot named "front", and the FINAL COMBINED PROMPT's own "front" part key (the whole Summary Signal section, stored in the workflow) - different meanings, not "front text".
- v01, v02 and the v09 archive still carry the old type - they will show the 7c box as missing (the user's chosen trade-off).
- Backups: `_backups/starting_words_names_2026-10-04/`.
- The user's own browser tab could not be checked (the browser tool sees only its own tabs).
Checked after restart (`logs/comfyui_2026-10-04_2014_*`, no errors): /object_info has the new class and no old one; /freedom/ckptstart/entry returns CyberPony's words; save writes the new label; v03 opened from the Workflows panel in a fresh tab: 44 boxes, none missing, not flagged as changed, 7c box shows "score_7_up, (lorasusana:1.1)" and the WATCHER line reads "bigasp_v20 - 'score_7_up' is at the start. Checked." Test tab closed; nothing saved.

## 2026-10-04 ~09:10-10:00 - DreamShaper: scene and don't-want words not followed (research only; user answer 4: stop)

User report: with dreamshaperXL_lightningDPMSDE the Scene prompt (Doggy01) and the don't-want words (rf_bigLust_v16_falling_01) were not followed - one woman facing the camera on a bed, extra fingers/limbs. Asked to check with the maker and the community, no assuming.
- Our code is not the cause: the job saved in `output/freedom_archive/img_02117_.png` shows STEP 7g sending the full text to the KSampler's positive and negative (4 steps, CFG 2, dpmpp_sde/karras).
- Maker (civitai 112902 v354657, Hugging Face card): settings only (CFG 2, 3-6 steps); nothing on wording, adult words or two-person scenes. ByteDance's SDXL-Lightning is built for CFG 0 (no don't-want box). ComfyUI `comfy/samplers.py:598`: at CFG 2 the push away from don't-want words is weak.
- User's file is the normal version (sha256 FDBE56354B8F), not the maker's "SFW Lightning".
- Same-seed tests (user answer 3; jobs sent to the API, pictures in `output/claude_tests_2026-10-04/`, nothing in the workflow changed): baseline identical to the user's pictures; don't-want emptied -> almost no change; scene before physical -> a man in all 4, still not doggystyle; face LoRA off -> no change in the scene. A dog appeared in 2 pictures (cause not tested).
- Civitai through the signed-in Chrome (~500 popular and adult pictures of v354657 read with image.getGenerationData, 21 reviews): most use CFG 2 or below, short don't-want lists (median 8 words, a third empty), plain sentences; not one man+woman sex picture, so no proven wording exists. One site FAQ (NightCafe, SFW version): "may struggle with multi-subject prompts".
- Answered the user: option 3 (another model) would not fix DreamShaper itself. User then chose 4 (stop). Nothing in code or workflow was changed.
- Full record: `logs/dreamshaper_prompt_research_2026-10-04.md`; test script and picture grid: `logs/dreamshaper_tests_2026-10-04/`. Note for a re-run: the saved job uses the old class name FreedomCheckpointFrontText (renamed later that day to FreedomCheckpointStartingWords).

## 2026-10-06 - 7g updates itself when STEP 2 or Portrait Master's pair is switched (user: answer 1, watcher = 7c WATCHER)

Why: v03's 7g still held Portrait Master's marker (filled in random-face mode) while STEP 2 was on trained face, so the
Physical words were left out at Run (join_final drops Physical when Portrait Master is "in charge").
- `freedom_prompt_slots/web/prompt_slots.js` (the other session's file, told first): autoOnSwitch() in 7g's 500 ms timer -
  a change of FreedomFaceSource "mode" or FreedomPortraitUserPreset "active_of_pair" runs updateFinal("physical") (= 7e's
  green button), marks the workflow changed, and confirms 7g's face and Physical parts now match the boxes. A 3-second
  settle after a workflow loads, so loading is not taken for a switch. switchCheck() for the watcher.
- `freedom_checkpoint_prefix/web/checkpoint_prefix.js`: the STEP 7c WATCHER line gets a 4th part, "7g: ...":
  "matches STEP 2 (...). Checked." / "updated by itself after ... at <time>. Checked." / red "PROBLEM - 7g is still set
  for ... but STEP 2 is on ...; press 7e's green button."
- CLAUDE.md: the one exception to "nothing in STEP 7 updates by itself" written in.
- Backups: `_backups/auto_7g_2026-10-06/`.
Tested in my own tab on v03 (ComfyUI not restarted - page code only):
- on opening v03: red "7g: PROBLEM - 7g is still set for random face (Portrait Master's words) but STEP 2 is on trained face".
- STEP 2 -> random face: 7g face part = Portrait Master's marker, watcher "updated by itself ... Checked."
- STEP 2 -> trained face: face part emptied (trigger word in the Summary Signal part), Physical kept; watcher Checked.
- random face + pair 4c -> 4d: updated, Checked. Everything put back; watcher never red after a switch.
- On screen 7g then read "(lorasusana:1.1), (eighteen year old girl:1.3), large almond eyes, ... hetero, 1girl, 1boy, ..."
  (Physical words back in). Closed with "Close anyway"; v03 on disk unchanged (2026-10-05 22:29:41).
Seen, not changed: 7g's Summary Signal part holds only her trigger word - the model's starting words are not in it until
7c's green button is pressed.

## 2026-10-06 - Face repaint default 0.15 -> 0.50 (user: "change the default for repaint to 0.50 everywhere with a note that the community suggest 0.45 to 0.60")
- Done in `Freedom_SDXL_v03.json` (current workflow): FaceDetailer (box 34, STEP 10c) denoise 0.15 -> 0.5, and the STEP 10a
  note's denoise line now reads 0.50 with: community 0.45-0.60 (ADetailer default 0.4, Impact Pack default 0.5) and this
  PC's test result. Only boxes 34 and 37 changed (checked against the backup `_backups/repaint_050_2026-10-06/`).
- The user's own browser tab could not be checked (the browser tool sees only its own tabs).
- Other places still at 0.15, waiting for the user's answer on what "everywhere" covers: Freedom_SDXL_v01, v02, archived
  bigLust v08, v09, and the saved repaint preset `user/default/portrait_presets/facedetailer/tf_denoise 0.15.json`.
  Already 0.45-0.55: Freedom_Face_Competition (0.45), archived bigLust v05 (0.45), v06/v07 (0.55).
- Saved repaint preset (user answer 1): `tf_denoise 0.15.json` renamed to `tf_denoise 0.50.json`, denoise 0.15 -> 0.5,
  "_saved" set to now; every other value identical (checked). Backup of the old file: `_backups/repaint_050_2026-10-06/`.
  "Everywhere" = v03 + this preset (user answer 3); older workflows v01, v02, bigLust v08/v09 stay at 0.15.

## 2026-10-06 - STEP 1c box: "Based on" row added, "Preferred prompt language" replaces "Most explicit pictures" (user)
- `freedom_checkpoint_prefix/__init__.py` DESC_FIELDS = based, what, adult, language; `web/checkpoint_picker.js` ROWS in that
  order; `model_adder.py` writes "based" (Civitai's category, maker's words "not checked") and "language" (the maker's own
  style quotes, or "Not stated by the maker") instead of "explicit".
- All 9 `user/default/checkpoint_description/*.json` filled: LUSTIFY and Realism Illustrious from their makers' own words
  (research_notes.md, 2026-10-06 section); bigLust from its own entry ("a merge of bigASP and LUSTIFY"); the other 6 say
  "Civitai lists: ... The maker's own words on it: not checked." Prompt language from the makers' quotes in the hints.
  The old "explicit" values are only in the backup `_backups/1c_based_language_2026-10-06/`.
- Checked: /freedom/ckptdesc/entry returns the new rows; on screen in v03 (own tab, nothing saved) the box reads
  Based on / What it is / Made for adult content? / Preferred prompt language. ComfyUI restarted (logs/comfyui_2026-10-06_1632_*).
- The other session could not be told (not reachable).

## 2026-10-06 - Face repaint set to the developer's defaults; no face file inside the repaint (user)
User: "no face in repaint and go back and change the settings for repaint to the developors defautlt. no range after all."
- The repaint's developer (ltdrdata, Impact Pack) gives no recommended settings in the README or tutorials (detailers.md:
  only "keep noise_mask on"; advanced.md explains dials only; ImpactWildcard.md gives the <lora:> syntax, no strength).
  So "developer's default" = the code's own defaults (`impact_pack.py:743-774`, also served by /freedom/pm/defaults).
- `Freedom_SDXL_v03.json` box 34 (STEP 10c): guide_size 1024->512, steps 26->20, cfg 5->8, dpmpp_2m->euler, karras->simple,
  feather 8->5, force_inpaint off->on, cycle 2->1 (denoise already 0.5). Seed + its control and the wired word box kept.
  Note 37 (STEP 10a): the same numbers, the "community suggests 0.45 to 0.60" lines removed (no community source said that -
  it was this PC's test result), and a line saying every dial is the developer's default. Only boxes 34 and 37 changed.
  Backup: `_backups/repaint_dev_defaults_2026-10-06/`. The user's own tab could not be checked.
- Not changed: the saved repaint preset "tf_denoise 0.50" (its other dials are still the old ones).
- Test chart (https://claude.ai/artifact/NAQhG58j7QcaQojLjHgYGJ): repaint row = "developer defaults"; the off/0.40/0.60
  tests removed -> 72 tests per model, 648 runs.

## 2026-10-06 - v03 saved with 7g set for trained face (user answer 1)
- In my own tab: v03 opened (watcher red "7g still set for random face"), `window.__freedomFinal.update("physical")` (= 7e's
  green button), watcher "7g: matches STEP 2 (trained face). Checked.", 7g on screen "(lorasusana:1.1), (eighteen year old
  girl:1.3), ...", then Comfy.SaveWorkflow. Backup before: `_backups/v03_7g_trained_fix_2026-10-06/`.
- What the save changed (checked against the backup): box 53 (7g) final_parts - front "(lorasusana:1.1)", face "", Physical
  kept; the 7 random seeds (Portrait Master 4c-4g, KSampler, FaceDetailer - all on "randomize") got new numbers; and the
  "widgets_values_named" copies of boxes 34 and 37 now match their values. Those copies were stale since my direct JSON edit
  of the repaint (I changed widgets_values only) - the page had read the right values (repaint steps 20), the save synced them.

## 2026-10-06 (evening) - pointer
The face test plan, the 7g fixes, the repaint defaults, the trigger rows inside 7c and the 4b pair switch are recorded in
full in `logs/face_test_2026-10-06/face_test_log.md` (sections 1-21) and the rule book
`logs/face_test_2026-10-06/Face Test (exhaustive) Rule Book.md`. The repo's CLAUDE.md STEP 7 note was updated.

- Later on 2026-10-06: random-face rewiring decided (Portrait Master's words through a read-only Physical box, the 7g switch
  working in random face, a yellow button), not built yet; test plan now 48 tests per model. See face_test_log.md section 23.
