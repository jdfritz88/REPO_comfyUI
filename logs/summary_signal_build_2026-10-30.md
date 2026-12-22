# Positive / Negative Summary Signal build - 2026-10-30

The user's go-ahead: Q44 = 1 ("1"), for the plan put together from Q36 = 1 (with the same buttons), Q37/Q39 (75 + an
overflow box of 75, both boxes), Q41 = 1, Q42 = 1, Q43 = 3 and Q38 (the people words go to the Don't-want box), plus
the rename to "Positive Summary Signal" and the change of the automatic check to "when the workflow opens and when the
model changes". The questions and the user's exact words are in `logs/open_questions.md` (STEP 7 section).

Backups of every file touched before it was changed: `_backups/summary_signal_build_2026-10-30/` (same folder layout
as the repo: the code files, `CLAUDE.md`, `user/default/checkpoint_negative/` and `user/default/workflows/Freedom_SDXL_v03.json`).

## What was changed

### 1. Rename
- Node title, panel heading, display name, log lines, tooltips and comments: "Summary Signal" -> "Positive Summary Signal"
  (`freedom_checkpoint_prefix/__init__.py`, `web/checkpoint_prefix.js`, `web/hints_panel.js`,
  `freedom_prompt_slots/nodes.py`, `web/prompt_slots.js`), the STEP 7a note, and `REPO_comfyUI/CLAUDE.md`.
- The hints files (`user/default/checkpoint_hints/`) name no Summary Signal - nothing to change there.

### 2. Box + overflow box (both Summary Signals)
- Server: `page_split(text)` in `freedom_checkpoint_prefix/__init__.py`, route `POST /freedom/summary/split`. It cuts the
  text between whole phrases (commas outside brackets; a single phrase too long for page 1 is cut between words), counted
  with ComfyUI's own SDXL word-splitter, and says whether the rest fits the overflow box (one more page of 75).
- Page (`checkpoint_prefix.js`, class Panel, now with two kinds `pos` / `neg`): the box shows page 1, the OVERFLOW BOX
  right beneath it shows the rest. The two boxes are one text: typing past page 1 flows into the overflow box; taking
  words out pulls them back up, so the overflow box only has words when the box above is full. Typing past the overflow
  box is refused with a message. The model's own words stay locked (Edit model text to change them). Each box has its
  own count line.
- Saved model text may now fill box + overflow box (was: page 1 only).

### 3. New STEP 7h Negative Summary Signal
- Node `FreedomCheckpointNegativeSignal` (`__init__.py`): inputs enabled + signal (your words), output `negfront`; at Run
  it reads the model's own don't-want words from `user/default/checkpoint_negative/<model>.json` itself (like 7e) and
  logs one line ("STEP 7h Negative Summary Signal: ...").
- Same panel as 7e, kind `neg`: Edit model text / Save model text / Cancel / Delete model text / Save as, green button,
  WATCHER line for its own model words, "At the last run" line. Its green button fills `final_parts.negfront`.
- FINAL box (`FreedomFinalPrompt`): new optional input `negfront` (only checked, not used); the don't-want sent at Run =
  `negfront`, then `negative` (Q42 = 1). The DON'T WANT section on screen shows the same order.

### 4. New letters
- 7h Negative Summary Signal, 7i Don't-want Prompt (was 7h), 7j FINAL COMBINED PROMPT (was 7i). WATCHER messages that
  named the FINAL box "7i" now say "7j". Hints keys unchanged. STEP 4a note: "(STEP 7i)" -> "(STEP 7j)".

### 5. People words
- The 11 words "solo, alone, looking at viewer, eye contact, facing camera, 2boys, multiple boys, multiple views,
  duplicate, clone, extra person" were taken off the start of all 7 files in `user/default/checkpoint_negative/` (each
  started with exactly these words; a note `people_words_moved` was added to each file).
- `model_adder.py`: the model's own list now holds only the maker's words; the 7i shelf preset it writes
  (`rf_<model>_general_01`) still starts with the people words, because they belong in the Don't-want box.
- The Don't-want box in v03 and its saved shelf entries were not touched; they already start with these words.

### 6. Automatic check: no timer, plus new-model words
- `freedom_lora_stack/family.py`: the 30 s / 5 min loop is gone. `check_now(checkpoint)` (route
  `POST /freedom/lorastack/check`) checks the loaded model and every new or changed LoRA; LoRA Manager is asked to
  rescan when something is new and at the first check after a start.
- `model_adder.py`: the look-up part of Add model is now `gather(name, digest)`, shared. `auto_words(name)` (routes
  `POST /freedom/autowords/check`, `GET /freedom/autowords/status`) runs it for a model with NO saved starting words and
  NO saved don't-want words, writes only those two (never over anything saved), never opens a login popup (a step that
  needs a login is skipped and named), and keeps the result in `user/default/checkpoint_words_lookup/<model>.json`
  (with the file's size and date, so it runs once per file; a network error keeps no record so it tries again).
  "Remove model" also removes that record.
- Page: the Positive Summary Signal asks for both when the workflow opens and when STEP 1c's model changes, shows the
  look-up on its WATCHER line, and both Summary Signal boxes reload when words were written.

### 7. Workflow `Freedom_SDXL_v03.json` (no new version)
- New node 58 "STEP 7h - Negative Summary Signal" at (9250, 100), link 97 -> node 53 input `negfront`.
- Moved so nothing overlaps (measured on screen): 7i Don't-want 9250,100 -> 9250,1150; 7j FINAL 6850,1600 -> 6850,1850;
  7b Hints 1200 -> 1450, 7c 1400 -> 1650, 7d 2200 -> 2450 (the longer STEP 7a note reaches y 1404); STEP 7 frame height
  2900 -> 3100. One overlap is left that was not touched: STEP 9a note and STEP 9b KSampler.
- STEP 7a note rewritten for 7e-7j, the overflow boxes, and where the people words now live.
- Tab check: the user's own ComfyUI tab could not be checked first - the PC was at the lock screen and Claude in Chrome
  could only see its own tab group. Auto-save is off here, so only a press of Save in an old tab could overwrite the file.

## Checks done (2026-10-30, ComfyUI restarted 14:12 by Claude, logs `logs/comfyui_2026-10-30_1412_std*.log`)
- `node --input-type=module --check` on every changed .js file; `ast.parse` on every changed .py file; ComfyUI started
  with no import errors; `/object_info/FreedomCheckpointNegativeSignal` answers.
- `/freedom/summary/split` on RealVis Lightning's list: page 1 74 of 75, overflow 10.
- In Claude's own tab (launch-page hop), v03 opened from the Workflows panel:
  - 7h loaded Realism Illustrious's own words by itself, embedding first, 74 of 75 places; WATCHER "Checked".
  - Typing ", blurry, lowres, text" in 7h's box: the words moved to the overflow box (6 of 75); the box kept page 1.
  - Changing a locked model word: refused with the message. Typing 60 more phrases into the overflow box: refused.
    Emptying the overflow box: it went back to empty.
  - Model switches: CyberRealistic Pony -> 7e "score_9, score_8_up, score_7_up", 7h its list (74 places), old words
    taken out; LUSTIFY and DreamShaper -> both boxes n/a, and the automatic look-up ran for both by itself.
  - Look-up results checked against the makers' own Civitai pages (read separately): LUSTIFY (civitai.com/models/573152)
    and DreamShaper XL Lightning give no don't-want list and no starting words - matches "the maker gives none".
  - Green buttons 7e, 7h, 7i: the FINAL box's DON'T WANT = 7h's words + overflow, then 7i's words; its watcher line
    "Up to date".
  - One picture run (job 59811cae, success, 39 s): the log shows "STEP 7h Negative Summary Signal: added the model's
    don't-want words; your words: 'blurry, lowres'; 74 of 75 places on page 1 + 4 of 75 in the overflow box" and the
    finished don't-want the engine got starts with the embedding, then the overflow words, then the Don't-want box.
    No "embedding does not exist" warning in the log.
- After the test the workflow was closed in ComfyUI with "Close anyway" (never Save); the v03 file kept the same
  fingerprint (md5 8a5a8cdac821be8fbde4627e78d35c1a). Claude's test tab could not be closed: Chrome's own
  "Leave site?" box appears to be holding it (the close timed out twice). It holds only an empty "Unsaved Workflow".

## Not tested
- Add model itself (it needs a model file picked in a Windows file box) - its changed don't-want writing was checked
  by reading the code only.
- The automatic look-up's login-skip path (no site asked for a login during the tests).
- The "Add model" button's bigger size was not looked at on screen in this pass.
