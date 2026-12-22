# Session record - 2026-11-03 to 2026-11-04 (REPO_comfyUI)

This record covers one chat with Claude, from the afternoon of 2026-11-03 to early 2026-11-04. It lists what the user
asked, in the user's own words, what was done, how each change was checked, and where the files are. The step-by-step
detail of every check is in `logs/REPO_comfyUI_Monitor_LOG.md` (entries dated 2026-11-03 and 2026-11-04). Each
question's full wording and answer is in `logs/open_questions.md`.

## 1. Face Competition workflow (first part of the chat, 2026-11-03)

| Question | The user's answer | What was done |
|---|---|---|
| Q72 - a faint line across the forehead in Method 1 + MediaPipe | "1" | Tested a softer edge and a bigger outline on one face swap. The softer edge (blur strength "sigma" 3) brought the line down to normal skin texture; a bigger outline alone made it worse. |
| Q73 - which edge setting to build in | "1" | Sigma 3 built into Method 1 + MediaPipe (box 232 and its note). A picture made from the page's own job was pixel-identical to the test's. |
| Q68 - Method 3's strength dial (CFG) was above what InstantID's maker advises | "1 make a note on the node somewhere" | CFG 6.5 -> 4.5 in Method 3 and Method 3 + MediaPipe, with a note on the box explaining why and that the preset's Load button puts 7.0 back. Colour check: the face is much calmer (saturation 72 -> 66 and 63 -> 57). |

Every change was checked in the page (no boxes overlapping, every box inside its frame). Records:
`logs/face_competition_mediapipe_branches_2026-11-03/README.md`, backups in `_backups/face_comp_m1mp_sigma3_2026-11-03/` and
`_backups/face_comp_m3_cfg45_2026-11-03/`.

## 2. Face test, attempt #02 plan (2026-11-03)

| Question | The user's answer | What was done |
|---|---|---|
| Q5 - walk through the bigASP side tests I1-I7 | "1" | Comparison sheets made in `logs/face_test_2026-10-06/walkthrough_I_2026-11-03/`. Found: the lettering on the head comes from the face repaint; the lettering at the bottom goes away without "85mm"; no test with her face file reached 0.32 (best 0.27). The results file's section 5.3 was corrected (the lettering is NOT in I3). |
| Q74 - keep her face file in bigASP's attempt #02 tests | "1" | Already in the rule book; nothing changed. |
| Q6 - scene words printed as lettering | "3" | Words left as they are; the lettering is noted as part of bigASP's results. |
| Q7 - bigASP's own pose words | First "4 use both and note in the captions with context such "pose words from bigASP: "straddling a man"" or something similar to indicate that we are testing bigASP words." (unclear, re-asked), then "1" | Every model's scenes run twice: with "sex cowgirl style" and with bigASP's learned words "straddling a man, the man is lying on his back, girl on top". Those captions start "pose words from bigASP: ...". |
| Q75 - go-ahead to write Q7 into rule book v02 and the chart | "1" | Rule book v02 and the chart (version 21) rewritten: 408 tests, 1,632 pictures. |

## 3. Portrait Master's Face Generator (2026-11-03 to 11-04)

- **The user:** "IM finding it difficult to believe that Face Generator is that limited. Do not assume, do not guess, do
  not rely on memory; check the developors documentation and the community."
- **Checked:**
  - The maker's code (`custom_nodes/comfyui-portrait-master/__init__.py:645-650`, version 3.6.0, the same as on
    GitHub) always adds "front view portrait, symmetrical face, neutral expression, white background, soft diffused
    lighting" when the box is on. No setting removes them.
  - The maker's README says the box is "pre-configured for frontal, symmetrical faces".
  - The maker wrote in GitHub issue 55 that it is a simpler Base Character and not to use the two together.
  - The maker's own example workflow uses Base Character.
  - ComfyICU (a third-party site) calls it "biased toward identical frontal headshots".
  - No Reddit or Civitai threads were found.
- **Correction:** an earlier reply wrongly said those words belong to Base Character. They are in Face Generator.

### 3a. The letters 4c and 4d swapped (Q76)

- **The user:** "first switch node assignment 4d and 4c." This was unclear, and was re-asked. Then the user wrote
  "forget the word "first"", sent a screenshot, and answered "1".
- **Done:**
  - Face Generator is now 4c and Base Character is 4d everywhere: box titles, the hidden setting names, 4b's
    "Active of the pair" menu, the two add-ons, v03, rule book v02, the chart, and the run script.
  - Older workflow files are translated when they open, so their settings land on the same boxes as before.
  - The attempt #01 results file keeps its old letters, with a note at the top.
- **Bug found and fixed:** 4b's pair menu was never set from the saved choice, so it always showed its first entry.
- ComfyUI was restarted for the change. Checked in the page.
- Backups: `_backups/step4_swap_4c_4d_2026-11-03/`.

### 3b. 4d as wide as 4c

- **The user (mid-task):** "make node 4d the same width as 4c".
- **Done:**
  - 4d is now 650 wide. 4e, 4f and 4g moved 200 to the right, and 4h moved 150.
  - The STEP 4 frame was made wider, and taller so that 4d fits inside it.
- Checked on screen.

### 3c. Q8 answered

- **The user:** "2 1) leave it out; 2) 4c has two text boxes, add a third text box at the top with a note in
  elementary school langauge for adults in complete sentences about the Face Generators intended purpose, the maker's
  permanent coded words, and the limitations. 3) The base character node should now always be the default selection
  when Portrait Master is activiated."
- **Done:**
  1. **Face Generator out of attempt #02.** Rule book v02 difference 12 and the chart (version 23): random face runs
     settings E-F only, both with Base Character. That makes 300 tests, 1,200 pictures and about 7.5 hours (T1-T300).
  2. **The note on 4c.** A third, blue note at the top of 4c covers four things: what Face Generator is for, the five
     words it always adds, what that does to pictures, and the maker's advice.
  3. **Base Character on activation.** Switching STEP 2 to random face on the page now always sets 4b's pair to Base
     Character. Opening a saved workflow keeps its saved choice. The phone page uses its own code and is not covered.
- All three were checked in the page. The test switches were thrown away without saving.

## 4. Face test closed for now

- **The user:** "override close test 2 for now".
- Rule 5 was set aside for Q9 (the face shelf's files for Illustrious and LUSTIFY). Q9 was marked OVERRIDDEN.
- Rule book v02's status line says attempt #02 is closed for now. Nothing else changed.

## 5. Starting ComfyUI

### 5a. Packing the replies (Q10)

- **The user:** "1 1) add it to REPO_koboldccp_sst_tts_media 2) but also reinstall the app's developers's launcher
  within the comfyui repo root folder".
- **Done:**
  - `--enable-compress-response-body` is now always on in `REPO_koboldccp_sst_tts_media/launcher.py`, with its reason
    written beside it.
  - Backup: `_backups/launcher_compress_2026-11-04/`.
- **Proven:** ComfyUI's box list shrinks from 2,577,020 bytes to 290,870 bytes when packed.
- The kobold launcher that is open now keeps its old code until it is restarted.

### 5b. A start file of our own (Q77)

- **The user** asked: "if we had installed comfy ui without kobald how would we start it?" The answer: this is the
  developer's "manual install", which comes with no start file. Its README says to run `python main.py`.
- **Then the user said:** "1 make sure it has "--enable-compress-response-body"".
- **Done:** `REPO_comfyUI/start_comfyui.bat`. It runs the developer's command with this install's Python and the
  kobold launcher's settings, packing included. It also:
  - refuses to start a second copy;
  - turns on phone access only when Tailscale is up;
  - writes ComfyUI's output to `logs/comfyui_<date>_<hhmmss>_start_bat.log` as UTF-8.
- **Tested:**
  - **The second-copy check:** the first version missed the running ComfyUI. Fixed, and the re-test refused
    correctly.
  - **A full start:** every setting was read back from ComfyUI, the packing worked, the phone address answered, and
    the log had no errors.
- ComfyUI was left running from this file, in a minimized window.
- `REPO_comfyUI/CLAUDE.md` has a new section saying the file must be kept matching the launcher.

## 6. Where things stand

- **Open questions:** none. Every question in `logs/open_questions.md` is answered or overridden.
- **Workflow:** `user/default/workflows/Freedom_SDXL_v03.json`. 4c is Face Generator (with the new note) and 4d is Base
  Character (650 wide).
- **Face test attempt #02:** closed for now. Rule book v02 and the chart (version 23) describe 300 tests, ready if it is
  reopened. Its run script is not written yet.
- **The user's own ComfyUI tab** holds old page code. It needs a reload to show the 4c note and the Base Character
  switch. In that tab, Face Competition is still flagged as changed; it was not touched.

## 7. STEP 11b Preview & Pick (later on 2026-11-04)

- **The user** (with two screenshots of the box): 1) pictures 4 across, more start a new row; 2) Save Image row, then
  "Set User Save Folder" with its folder path on the next row, then a space; 3) "Set Auto Save Folder" with its own
  "Open Folder", its folder path beneath, a space, then the video-queue row; 4) the save folder path becomes the
  auto-save folder path; 5) filename_prefix moves to the end of the auto-save row; 6) the user-save row gets its own
  WORKING filename_prefix.
- **Found:** the top settings belonged to Save Image, not to auto-save. In v03, Save Image saved into
  output\freedom_auto_save, and auto-save wrote to output\freedom_archive (the old name; 106 pictures there, newest
  2026-11-03 23:38).
- **Q78:** "1" (keep each setting with the saving it really does). **Q79:** "1 this goes for manual save and auto save".
  Both folders must be inside REPO_comfyUI\output.
- **Done:** the new rows, working name fields, the "Set Auto Save Folder" button, the outside-output refusal, and v03's
  folders put back (Save Image -> freedom_manual_save, auto-save -> freedom_auto_save).
- **Bugs found and fixed while testing:** a folder on another drive crashed the folder check; a single backslash would
  have hidden part of a button's tooltip.
- **Checked:** in the page, with a real Save Image of a test picture, and by testing the server's save route directly.
  ComfyUI was restarted twice through start_comfyui.bat.
- **Open questions:** none.

## 8. The phone page's order (later on 2026-11-04)

- **The user:** "Many nodes within the node groups are out of order." (phone page at 100.65.32.118:8188/mobile/)
- **Found:** the phone page orders by desktop position, left to right, then top to bottom. A fresh load had every
  group's boxes in letter order, but STEP 4 was listed before STEP 3, because its frame starts further left. The user's
  screenshot showed the same. The phone also keeps its own copy of an open workflow until it is opened again from its
  menu.
- **Q80:** "1". Done: the STEP 4 frame and its boxes moved 850 right and 350 down.
- **Found while checking:** notes 1a and 11a still described the old folder (freedom_archive) and old buttons. Both
  were updated. Note 11a then drew taller and ran into the 11b box, so it was made taller, 11b moved down, and the STEP 11
  frame was made taller.
- **Checked:** on the desktop page (no new overlaps) and on the phone page (groups STEP 1 to 11 in order).
- **Open questions:** none.
