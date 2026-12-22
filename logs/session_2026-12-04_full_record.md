# Session record - 2026-12-04

Carries on from `logs/session_2026-12-03_full_record.md` (same chat; the date changed during the item-3 step). That log
holds the Qwen colour research entry (sources and findings) and items 1 and 2 of 18.

## The Qwen prompt rewriter sub-project (item 2 of 18) - parked

Started 2026-12-03 late, parked 2026-12-04. Nothing was built, changed or downloaded.

### The user's words, in order
- "How does the developer intend a user to use the rewrite?" (answered 2026-12-03, see the 12-03 log's item-2 entry).
- The order: "Install with an on and off switch and a box so that we can see the outcome before we send back to the
  final box. So box receives all the prompts as it does now, no change. But the rewrite all receives the final prompt.
  We press a button, rewrites and shows its new prompt in its own box, that can be edited. If we like we press another
  button to send back to the final prompt. The final prompt box needs a text box beneath it. If we press the
  send-back-to final-prompt-box button, it first makes a copy of the the current final prompt and sends to the text box
  beneath the final prompt box. If we change our mind, we press a button beneath that storage prompt box, it cuts the
  prompt out of that storage box beneath the final prompt box and pastes back into the final prompt box, overwriting
  whatever was there. Replay what I said."
- Claude's replay had point 3 as "The rewriter's input is the final prompt." The user: ""The rewriter's input is the
  final prompt." No, its a mirror box next to the final prompt box, it receives the exact same signal as the final
  prompt box."
- Q270 asked which final prompt box (STEP 7's, or Group 12 where one would be made first). The user answered "3":
  "great point. Both 7 and 12 but the rewrite node is grayed out and unusable unless a qwen or other compatible model
  (qwen family? I dont know if there is) is loaded. Run a test to make sure it works for both a qwen compatible model ai
  loaded, and unusable if a non qwen compatible model is loaded. There should be a row at the top if the node; the left
  is a glowing red framed gray box saying something like "Qwen Prompt Rewrite is locked. Load a compatible Qwen model in
  node [ what ever node that is]" next to that is a box the is also grayed out with non glowing gray frame. If a qwen
  model is loaded, the space lights up similar to ther active signs with a green glowing frame with "Qwen Rewrite is
  Active. Press "Rewrite" to make final prompt more Qwen compatible,""
- Q271 asked (Group 12: one picture or all her pictures). The user: "The whole question in middle school language."
  Claude rewrote it. The user: "Override, lets park this sub project. Lets move on to 3 of 18". Rule 5 set aside for
  it; Q271 parked unasked.

### The replay as it stood when parked
1. Install the rewriter, with an on/off switch.
2. The final prompt box keeps getting all the prompts the way it does now.
3. The rewriter's box is a mirror box next to the final prompt box, getting exactly the same signal.
4. A Rewrite button: the rewriter rewrites and shows its new prompt in its own, editable box.
5. A send-back button sends the rewritten prompt to the final prompt box.
6. A storage box beneath the final prompt box.
7. Send-back first copies the current final prompt into the storage box, then puts the rewrite into the final box.
8. A button beneath the storage box cuts its prompt and pastes it into the final prompt box, overwriting it.
Plus (Q270): in STEP 7 and Group 12; grey and unusable unless a compatible Qwen model is loaded; top row with the red
glowing locked sign / green glowing active sign and a grey box beside it; a test for both states.

### Facts found (read-only, 2026-12-03/04)
- **ComfyUI 0.46.0 (commit a277b5bf) runs the rewriter itself.** `comfy_extras/nodes_textgen.py`: TextGenerateV2 (line
  6) and the deprecated TextGenerate (line 102, still runs; ComfyUI's templates use it). It takes a CLIP object from a
  plain CLIPLoader (Qwen3.5 found from the weights, `comfy/sd.py:1838-1848`, any CLIP type works), a prompt, a system
  prompt, images (one picture per vision block, `comfy/text_encoders/qwen35.py:1244-1296`), max_length, sampling
  (temperature, top_k, top_p, min_p, repetition and presence penalty, seed) and thinking. Seed is fixed and
  repeatable (`comfy/text_encoders/llama.py:1231`). It splits on `</think>` and returns only the rewritten text.
- **ComfyUI's own templates** (comfyui_workflow_templates_json 0.1.137):
  - image_qwen_image_2_1_t2i.json: CLIPLoader `qwen3.5_9b_qwen_image_2.1_pe_t2i.int8_convrot.safetensors` ->
    TextGenerate (system prompt from a text node, 10,308 letters) -> ComfySwitchNode (refine_prompt, off by default)
    -> PreviewAny -> TextEncodeQwenImage21. Settings: max_length 4096 (official 16256), temperature 1, top_k 20,
    top_p 0.95, min_p 0, presence_penalty 1.5, thinking on with the enhancer.
  - image_qwen_image_2_1_image_edit.json: the same with `..._pe_i2i.int8_convrot.safetensors`, the input pictures
    batched into TextGenerate's image input, presence_penalty 0, max_length 4096 (official 24000), system prompt
    10,494 letters (a shorter version than the 18,344-byte GitHub file). The enhancer uses the KSampler's seed.
- **Files (not on this PC):** huggingface.co/Comfy-Org/Qwen-Image-2.1/resolve/main/text_encoders/
  qwen3.5_9b_qwen_image_2.1_pe_t2i.int8_convrot.safetensors and ..._pe_i2i.int8_convrot.safetensors, 9,471,072,252
  bytes each, into models/text_encoders. Qwen's own versions (Qwen/Qwen-Image-2.1-PE-T2I, -PE-I2I) are 18.84 GB each.
  models/text_encoders holds qwen3vl_8b_int8_convrot, qwen_2.5_vl_7b_fp8_scaled and umt5-xxl only.
- **The makers on compatibility:** both rewriters are "for Qwen-Image-2.1" (their model pages); no other model named.
- **Running one rewrite from a button:** core ComfyUI has no text route; a small graph (CLIPLoader -> TextGenerate ->
  PreviewAny) can be sent to POST /prompt with `front`, the text coming back through the "executed" message or
  /history. Custom routes can also load models (examples: freedom_checkpoint_prefix/__init__.py:371-434, Impact Pack's
  /sam/prepare).
- **STEP 7:** the final box is "7k - FINAL COMBINED PROMPT" (node 65, FreedomFinalPrompt, pos 12100,100, size
  1550x800; 7j is the Don't-want box). Inputs: front <- 61 (7e), face_text <- 29 (5a), physical <- 64 (7h), scene <- 63
  (7f), negative <- 66 (7j), negfront <- 69 (7i), actions <- 70 (7g). Its text comes from the page (`prompt_slots.js`
  updateFinal/finalParts/joinParts, the green buttons), held in the hidden `final_parts` JSON; `updateFinal` always
  writes to the first FreedomFinalPrompt, so a mirror needs its own class. Python: freedom_prompt_slots/nodes.py
  join_final 477-501, class 510-601. Group 7 ends at x 13700; a box beside 7k needs the group widened. In v05 every
  box outside groups 2 and 12 is muted while 2a is picture_conversion (mode_lock.js).
- **1c** (CheckpointLoaderSimple) loads only files in the checkpoints folders; Add model accepts only SDXL-family
  files. So STEP 7's rewriter would stay locked until a Qwen model can be loaded there.
- **Group 12** has no final prompt box. Box 287 (12dv) passes each woman's words to box 263 (FreedomSpringSource,
  sansclothes.py:2617-2693), which for each picture picks the next copy-from picture, takes her words, puts them into
  the ending at {clothes} (line 2660) and may add BODY_SIZE_CUT_OUT / BODY_SIZE_KEPT and SAME_BODY / SAME_OUTFIT
  sentences; output prompt -> 275 (12ec TextEncodeQwenImage21) -> 278 KSampler. One job per picture
  (spring_run.js). The joined words are never shown or logged. Qwen-Image 2.1 is loaded in 270 (12dw,
  qwen_image_2.1_int8_convrot.safetensors). Free space: under 275 (x 4600-12000, y 21750-24950).
- **Family:** freedom_lora_stack/family.py already returns "qwen" (Civitai baseModel "qwen..." or GGUF architecture
  qwen_image), label "Qwen-Image / Qwen-Image-Edit"; on the page prompt_slots.js maps only sdxl, pony, illustrious.
- **Glow styles to reuse:** 1c "Loaded now" green glow (checkpoint_picker.js:246-249, @keyframes f1cglow, #2e8b3d /
  #3fb950); yellow glow (card_look.js:135-154); hints banner (hints_panel.js:88-169). No red glow exists yet; static
  red frames: watcher_popup.js:326-333, prompt_slots.js:1452-1456. card_look keeps a part's own look if it is animated
  or colour-framed (card_look.js:608-649).
- **This PC:** RTX 4080 Laptop, 12 GB graphics memory; 32 GB memory; 483 GB free on F.

### The plan as drafted (not approved, parked)
Download the two Comfy-Org files; a new package custom_nodes/freedom_qwen_rewrite with the rewrite box (top-row sign +
on/off, mirror text from the same inputs, Rewrite, editable result, Send-back) and the storage box (text + Put back);
Rewrite as a small front-of-queue job with a fixed seed, Group 12 also sending picture 1 and picture 2; STEP 7: beside
7k (Group 7 widened), storage beneath, 7k gaining a sent-back text part; Group 12: a final prompt box beside 12ec per
Q271; lock by Q272; Claude's own choices max_length 8192 and seed 42; a test in logs/qwen_rewrite_test/ in Claude's own
tab for both states. Open: Q271, Q272, Q273.

### Correction to item 2
Claude's item-2 reply said the rewrite "changes from run to run, so the same job would not give the same picture
twice". Wrong: the makers' scripts use --seed 42 by default, "Reproducible for a fixed engine config", and ComfyUI's
TextGenerate seed is fixed. Told to the user on 2026-12-03.

## Items 3 and 4 of 18

- Item 3 shown ("The instructions Qwen wrote for that rewriter are the closest thing to an official writing guide").
  The user: "Override and park 4 of 18". Claude read it as parking item 4 and parked item 4 unshown. The user: "No. I
  meant park 3 of 18. Lets move on to 4 of 18". Item 3 parked; item 4 shown.
- Item 4 ("Name colours with a modifier, almost never bare"): checked against set_v05_words.py (box 12dv). With a
  describing word: Monika emerald green eyes, coral brown hair, light warm beige skin; Sayori sky blue eyes, coral pink
  hair, thin dark red neck ribbon; Natsuki soft muted brown eyebrows, warm pink cheeks, pastel pink hair; Yuri dark
  purple (indigo) hair, very pale skin. Bare: Monika's large white ribbon; Sayori's large red bow; Natsuki's pink eyes
  (twice), two red ribbons, red hair clip; Yuri's violet eyes. All followed by "the same colour as in picture 1".
- The user: "Remind me what 4 of 18 was about!" - restated.
- The user: "Is this the correct 18? Read log and this chat". Checked: the 18 are the pasted reply's 4 paragraphs
  (intro; what I didn't find; none of this proves; recorded in the log), 12 bullets and 2 insights; the 3 heading lines
  are not counted. The chat's "Item 1 of 18" started at the intro paragraph; the 12-03 log records items 1 and 2.

## The 18 items, where each stands (2026-12-04)
1 no official page on hex codes - done (hex out, eyebrow check rebuilt). 2 the manual recommends the rewriter - done;
rewriter build parked (Q270 answered, Q271-Q273). 3 rewriter instructions = writing guide - parked (Q274). 4 colours
with a describing word - shown, parked (Q275). 5 hex only if typed (Q276). 6 older portrait guide (Q277). 7 edit guide:
point at the picture (Q278). 8 26-model colour test (Q279). 9 research paper (Q280). 10 yellow tint (Q281). 11 nothing
on hex in forums or eyebrows (Q282). 12 "soft muted brown" matches (Q283). 13 hex codes unbacked (Q284). 14 keep and
describe at once (Q285). 15 nothing proves the light eyebrows (Q286). 16 recorded in the log (Q287). 17 insight: the
word reader learned colours from writing (Q288). 18 insight: the guide lives in the rewriter's instructions (Q289).

## Parking the rest (the user's override)
The user: "Override combine all remainig "of 18" topics a repo issues sub topic, including the existing parked ones,
and park them, save all of the detail in the logs, all if the research if its not saved already, and park them for when
Im ready to discuss this subtopic." Plan approved. Done:
- logs/open_questions.md: new section "PARKED - Qwen colour research - the 18 items": Q270 written as answered;
  Q271-Q273 (the parked rewriter sub-project) and Q274-Q289 (items 3-18), all parked until the user is ready. Open
  questions in the file: 23.
- logs/qwen_colour_research/: the source files copied out of the session's temporary folder (Qwen-Image-2.1 README,
  GitHub rewriter instructions t2i and edit, pe_core.py, run_vllm.py, run_transformers.py, client.py, the edit example
  file, the two rewriter model pages, and the t2i/edit instructions as ComfyUI's templates carry them), with README.md.
  Sources read on 2026-12-03 that were not files (img.ly test, arXiv 2603.00166, Hugging Face discussion 10, ComfyUI
  docs page, prompt_utils_2512.py) are kept as notes with their findings in the 12-03 log.

## Shoulders, hands, posing - the feature-points map, four pixels per part (Q290)

- The user sent 12 pictures (natsuki ghost3, vomit, orphan_5w; monika full__playful-frown; yuri 0a, cuts, stab/6; sayori
  3b; the four menu_art pictures): "Lets talk about shoulder and hand position and posing in the same way we pixel line
  mapped out eyes, nose, mouth, and did we do shoulders already?" Answer: no; the 2026-12-03 test measured eyes, nose,
  mouth, hands and hips only. Claude gave a table of shoulders and hands per picture.
- "lets include waistline (the narrowist part of the waist) in that grid" - Claude added a waist column. "No, include all
  the body parts I mentioned, and add breast-shape-outer-edge" - Claude asked Q290 (where and on which pictures).
  "I dont see the updated chart on the screen" - the chart with all parts was shown. The user restarted Claude Code and
  asked how to turn on plan mode (Shift+Tab).
- Q290 = "1 this is just a check build for the rulebook checks, do not add to my rulebook until I say." plus four rules
  (four outer pixels per part; orphans; side angle; orphans mapped). Plan approved.
- Done: history entry first; the old outputs (natsuki__explain__curious.*, the 2026-12-03 runs, and the guide in input/)
  went to the Recycle Bin as feature_points_test_old (helper said OK); feature_points_test.py rewritten in place (four
  pixels, pairs and orphans, shoulders, waistline, breasts' outer edge, the map's table, the guide for a later Qwen
  run); run on the 12 pictures. Results and what fails are in feature_points_test_history.md. Breasts' outer edge was
  found on none of the 12; face parts are wrong where no face is drawn or hair crosses it; the mouth-corner test is
  wrong on whole mouths. Nothing went into the rulebook, playbook, v05 or sansclothes.py.
- Fingers (the user's order, quoted in the test's history file). Q291 = 2: built, not run. Rule 5 added to the script's
  list of the user's rules; finger_scan added; checked only on hand shapes drawn in memory (open hand right; fist web
  spaces weak). Nothing in the rulebook. Details in feature_points_test_history.md.
- The user: "Make sure changes are incorporated into this process, not addendum, addon, swap". Checked the script: fingers
  were missing from its opening description, its "writes" paragraph, the sheet and map titles, and the Qwen guide map and
  its words; all rewritten in place to include them. The map and guide were drawn once from a made-up points file in a
  temporary folder (deleted). Not run on any picture. The fingers entry in the test's history file was rewritten to say so.
- The user: "Run the natsuki-only words-only test show me the from/to images". Measured natsuki/explain__curious with the
  current script and ran (390 s, success). Qwen drew the map's dots, waistline and finger marks onto her; fists became
  open hands; her pigtail became a side tail with long ribbons; no pubic hair. The finger scan wrongly called both fists
  PARTIALLY OPEN. Details in feature_points_test_history.md.
- The user: "Thats w script/code issue. Why are you waiting to redo? You. Usually fix mistakes." Three fixes to
  feature_points_test.py (fists read right; the map Qwen gets thin outlines only, no finger marks; hand state in the
  words) and two more runs. Last run: no marks, no rings, both hands fists, pigtail and ribbons back; mouth closed, hair
  flatter, no pubic hair. Details in feature_points_test_history.md; earlier runs' outputs in the Recycle Bin.
- The user: "Still not correct. the pixel maps need to be its own layer like a mask, not part of the image." Q292 asked;
  answer "1 install and run again". The map became seven mask layers, each with its own words steering Qwen only inside
  it; Qwen no longer sees the map; picture 2 is her outfit card again. Run: 961 s, success; no marks or rings; hands
  loose and half open instead of fists; slimmer body; no pubic hair. Details in feature_points_test_history.md.
- The user asked whether Qwen can see the mask, see the points, follow the mask or listen to words about it (answered:
  no; the mask only tells ComfyUI where to blend a layer's words into Qwen's steps) and: "Run again but i should see three
  images From/mask/to". The run's picture now has three panels (from_mask_to.jpg). Run: 961 s, same picture as before.
- The user: "Work through each mask function three different ways each, including the two masks we used, force qwen to
  use the pixel map to guide it where to place the body parts it mapped. Use code script. Read all relevant manuals.
  /jacob-do-not DO NOT ASK QUESTIONS." Read ComfyUI's node manuals and code, Qwen-Image 2.1's README and two web guides.
  Built `ways` in feature_points_test.py (18 ways, six mask functions) with each result measured by the mapper. Ran all
  (about 1 h 40 min). Best: Differential Diffusion with her body area from the map (3b): parts moved 11 px on average
  (no mask: about 90), clean, fists. Details and every way's numbers in feature_points_test_history.md. Not run: the
  Qwen-Image 2.1 Fun ControlNet (file not on this PC; a download needs the user's yes).
- Combination of 3b and 6c (the user: "Create a full combination ... Pay extra attention to hair and pubic ... Run 10
  tests ... DO NOT ASK ME QUESTIONS"): `combo` command in feature_points_test.py. Round 1 (t01-t03): her hair as drawn,
  in place, no pubic hair. The user: "Check your logs i said to pause for illustration generation" - the combo checks
  had left out the 2026-12-03 wig pause; fixed. The user: "this is supposed to be words-only!!! No cut, copy, paste!!!"
  and t07's words "probably too limiting": t03-t09 put pubic hair into pictures, so they do not count (pictures to the
  Recycle Bin, numbers kept in the history file); the script's picture options for pubic hair removed. New words-only
  tests t03-t05 running (empty pubic circle; don't-want words without "pubic hair"/"body hair"; plus "bare/smooth pubic
  mound" in the don't-want words). Details in feature_points_test_history.md.
- Combo words-only rounds: t04-t08 the don't-want words without "pubic hair", "body hair", "wiry hair" and two short
  sentences raised the pubic strand texture from 0.09 to 0.33; t09/t10 (t08 with other seeds): 0.28 and 1.13 (1.20
  wanted). Hair as drawn, fists, in place (8-10 px) in all ten. Check 6 (colour spread) fails in all. Sheet:
  combo/summary.jpg; details in feature_points_test_history.md.
- The user: "Incorporate the qwen full circle guidance into my rule book; not just this test or for specific body parts;
  but for whenever its appropriate. No addendum, addon, swap." Rulebook rule C1 rewritten in place: whenever the words
  point at a place in the picture (any part of her, her hair, what she wears or holds, anything else), Qwen is also shown
  that place with circles, Qwen-Image 2.1's circle-guided editing, wherever appropriate, in every job and test (with the
  user's words). Playbook section 3 (how: circles on a copy of the copy-from picture given as another picture, one per
  place, a colour per separate instruction, words naming the circle, "Draw no circles", places from the map) and section
  11 item 29 (v05 does not use circles yet) in the same step. No code changed.
- 2026-12-05: the ten words-only combination tests run again at the user's word ("run the current 10 test on
  natsuki-only words-only"): the same numbers as before, picture for picture (same words and seeds). Sheet combo/summary.jpg.
- 2026-12-05: the user asked for every Qwen tool and ability, masks and their kinds, in elementary language; listed in
  the chat from the Qwen-Image 2.1 README and the edit helper's instructions (logs/qwen_colour_research).
- 2026-12-05: the user moved REPO_ddlc\ddlc_assets_original_game\images\complete to ...\ddlc_assets_original_game\complete.
  Pointers changed to the new place: head_cut_test/base_job.json (the batch box's source folder and copy-from photo, read
  by the feature-points runs), head_cut_test.py, words_only_test/batch_stencil_review.py, feature_points_test.py (check's
  and words_only_checks' source folder) and the 13 <name>.points.json files ("picture"). Checked: the new folder and
  natsuki/explain__curious.png are found. Left as they are: head_cut_test_old (a kept record; its scripts are not run),
  the history files and day logs (history), REPO_ddlc's own tools/build_complete_folder.py and its questions file (another
  repo). v05 and the code under custom_nodes hold no pointer to the old place.
- 2026-12-05: the ten combination tests run on monika/full__playful-frown (the user: "switch natsuki for this one. rerun
  10 test"); the test made to follow the picture's woman (her words, her checks, her hairstyle words, circles only
  for parts she has, her outline as body area where the map has no body); the mouth finder no longer takes a blush for
  a mouth. The Natsuki run, first sent to the Recycle Bin by the test rule, was brought back at the user's word and kept
  in feature_points_test_kept/natsuki_combo_10_tests. The user: "test pics must start with woman's name then your
  additional data. fix natsuki fix test." - the script's file names and the Natsuki files fixed (history file).
- 2026-12-05: the Windows Photos app was missing from the Start menu (the user: "its not showing up"). Found: Photos
  2608.1401.21.0 (installed 2026-12-03 5:12 AM) is healthy, but its own manifest sets AppListEntry="none". Q293 = 1:
  re-registered (no change, as the manifest still hides it). Q294 asked (shortcut / Store / leave).
- 2026-12-05: Q294 = 3, Photos left as it is.
- 2026-12-05: Monika's ten combination tests ended (first one slow while a game shared the graphics card). In place,
  hair as drawn; her skirt stayed on in 9 of 10; hairy coral brown pubic hair under the skirt from t04 on, with a
  malformed lump at her crotch. Details in feature_points_test_history.md; sheet combo/monika__full__playful-frown.summary.jpg.
