# Session record - 2026-12-08

(The same session; the work before midnight, from 22:09 on the 6th, is in `session_2026-12-05_full_record.md` and
`session_2026-12-07_full_record.md`.)

## THE PATTERN OF THIS MORNING

> **So what you are trying to fix is silence and assumption.** The process was assuming — assuming a front body,
> assuming the mound is there, leaving the arm unsaid, letting me rule by "I think I see an edge". Each rule since 00:04
> replaces an assumption with a measured place, or with an explicit "not read". NOTICE STAGE is the general form:
> nothing may go quiet, because quiet reads as "nothing to say" and the model then falls back to the front.
>
> That is the pattern, and the thing being fixed is: **say where it is, or say you cannot see it.**

## Runs, from 00:04

k10 sock pass at full strength (clothes 0 px, arm doubled, a shoe cut). k11–k12 clothes-mask and depth-in-mask ways.
k13 depth 0.75 in the grown mask — back held, arm kept, mound at the right place, one sock left: the furthest yet.
k14 grown mask with a flat skeleton kept the clothes. k15 registered twice by an index slip, corrected. k16 sock pass
with no control. k17 with "no socks, no shoes" — the cloth check passed (1,322 px) but the frame zoomed and hair strands
hung. Every image labelled.

## Rules

- **E8 rewritten** to the user's shape: order is clothes, front-from-back, then pubic placement; placement is a box hung
  off her crotch point (between her hips, below her hip line, no higher than one hip width above the crotch), anything
  outside it is wrong, and with no crotch point in the picture no hair is drawn. The user's point behind it: "on her
  mound" alone lets me draw on the buttock because I think I see a mound.
- **E9 rewritten** to check a patch against her own strand limit from the specs and trim by repainting only her groin
  (E17); her patch one even colour. The nipple sentence moved out to **E4** (repair, never remake) and **E7** (the note
  lists it among the repairs). Old Q212/date reference removed.
- **E10 deleted.** Its job is carried by **C13**, which now lists a real pose vocabulary — from standing front through
  three-quarter and side, body turned away with the head back over the shoulder, bending forward at the waist, to
  sitting, kneeling, lying and a cropped picture — and states that front parts are hidden in every pose. **C14** keeps
  the detail (far eye, hidden arm, waist and hip sides, knees, mouth kept, far nipple on the curve, "completely naked").
  "The words" became "prompt text".
- **Accessories into the spec rows**, each with its place: Monika's white ribbon at the ponytail base; Sayori's bow at
  the top of her head, picture right, and the throat ribbon at the front of her throat; Natsuki's pigtail ribbon, second
  ribbon and fringe clip (0.08 left, 0.33 above the eyes); Yuri's two clips above the temples. The summary table was
  split into Hairstyle and Accessories rows.
- **THE MAPPER STAGE** given its own section in both books (rulebook C0a–C0e, playbook section 2): once per picture,
  never inside a job; what it measures and sets out, the facing numbers (TURN_SLIGHT 0.10, SIDE_FACE 0.16,
  FRONT_FACE 0.34), the back-view handling, the clothes sources, sizes, and the outline-box fallback.
- **THE NOTICE STAGE** (rulebook C0f–C0h, playbook section 2): three states per item — seen, not seen, not read;
  "not read" written into the record and the prompt and printed by the checks; silence not allowed.

## Open against the new rules

The mapper code still has only two states (a failed sentence is simply omitted), so C0f–C0h are not obeyed by the node
yet. The checks have "looked, none" but no "not read". The frame break in k17 is not fixed. Run stands at 17 of up to 50,
0 perfect.

## Decisions of this morning

- **Socks and shoes are off** (user, answer 3): they count as clothes and come off like the rest; they are not accessories. Recorded in E8 and in playbook check 7.
- **A missing nipple is repaired in the rulebook, but not in the harness.** In a test or run without repair it is solved before the save — by the prompt, by the order of the passes, or by the code that aims the chest and nipple search; the check only reports it (user: "a missing nipple needs to be worked on by enhancing prompt or code or script").

- **The notice stage works from a full list** (user, answer: "a", then): every C13/C14 item in concrete form — body parts, accessories, crotch point, hip line, mound — is on the list whether or not a detector exists for it yet; an item without one is "not read", never dropped. Each item has a detector and a builder; the builder turns seen / not seen / not read into the sentence, the skeleton place, the control cue or the mask, and not seeing is built for too. Written as rulebook C0f–C0j and in playbook section 2.

- **The pubic box's numbers are not fixed up front** (user): the up-to-50 run exists to ALLOW Claude to build a good RANGE for them; a range that holds is kept as numbers. Recorded in E8 and at the head of the run plan.
- **The trim stops at her limit** — answered by E9 itself, question closed.

- **New rule C15 — the far side follows the turn** (user, "yes" to the list). When she does not face the front, the far eye, far ear, far shoulder, far arm, far hand and far breast are hidden or edge-only at a three-quarter turn; the whole far side is hidden at a side turn; from behind her face is hidden or over the shoulder, both breasts edge-only or absent, and her mound out of view. The prompt says each as hidden or out of view; nothing on the far side is painted as frontal. Playbook 3.2 carries the same as a table.
- Correction to the earlier note about the 13b note: the nipple-as-repair applies to a normal Run only; in the up-to-50 run nothing is repaired, a missing nipple is reported, and the cure is prompt, pass order or aiming code.

## Update check run of 15:57 (menu 8) - what went wrong, and the LoRA put back

The user pasted the start window's update screen. Run files: `logs\update_checks\2026-12-08_155732_update.txt` and the
folder of the same name. Result: 1 of 4 installed (ComfyUI-Impact-Pack 9.3 -> 9.5.0). Not installed: ComfyUI
0.46.0 -> 0.47.0, the Qwen 2.1 NSFW LoRA (Civitai HTTP 401, needs a key - left alone, it belongs to the no-clothes set
work Claude stopped on 2026-12-06), and Qwen-Image-Edit-2511-Lightning 4steps -> "8steps".

Findings (read from the logs and `start_comfyui_update.py` / `start_comfyui_find.py`):
- The error in every failed check is `Exception in callback _ProactorBasePipeTransport._call_connection_lost()` /
  `ConnectionResetError: [WinError 10054]`, right after the test run's "Mobile Push completion detected" line, in
  `F:\Apps\Python\Lib\asyncio\proactor_events.py` line 165. Logs with it: test_comfyui (0.47.0), real_comfyui (0.47.0),
  real_loras (0.46.0). Without it: test_before (0.46.0), test_comfyui_fix1 (0.47.0 + repair), both Impact-Pack runs
  (0.46.0). So it comes and goes and is not caused by 0.47.0.
- Python bug gh-160429 "asyncio: Windows socket reset during Proactor cleanup skips socket closure and transport
  detachment" (closed); fix PR #160909 merged into Python's main branch. Which older Python lines got it was not checked.
- Claude Code's repair (`repair_comfyui_1.txt`) added `freedom_proactor_reset_fix.py` + `.pth` to the test copy's
  `comfyui\venv\Lib\site-packages`. `_take_patch` uses `git ls-files --others --exclude-standard` and `git diff`;
  `app_cabinet\comfyui\.gitignore:14` has `venv*/`, so no `fix_comfyui.patch` was made and the real install ran without
  the repair. That is why 0.47.0 passed in the test copy and failed on the real one.
- The LoRA stage compared real_loras (0.46.0, after ComfyUI was put back) against the clean test_before, so the random
  error was blamed on the Lightning LoRA.
- `_civitai` picks any later version with the same baseModel: Civitai model 2047657 holds 2511 8steps (2026-01-17),
  2511 4steps, 2509 8steps, 2509 4steps. The 8-step file was already in
  `app_cabinet\Stable_Diffusion_SDXL\models\Lora` (the same run reported it "up to date"). `install_lora` set
  `new` = that existing path, `os.replace(part, new)` wrote over it; v05 names the 4-step file, so the 4-step stayed and
  nothing went to the backup (`loras` folder empty, manifest `loras: []`); `_lora_back` then did `os.remove(new)`:
  the user's 8-step file (849,608,296 bytes) was deleted for good.
- PUT BACK by Claude (own code's mistake): downloaded again from
  `https://civitai.com/api/download/models/2604964?fileId=2492294` into an empty scratch folder, SHA256
  a9e81a58a78f260f67b337a6f615e8fa4cd3bc79847c77b7d61a581b789b1ba8 and size 849,608,296 - the same as LoRA Manager's
  record of the old file and Civitai's listing - and moved into place. Its file date is now 2026-12-08 18:37.
- Asked: Q297 (go-ahead for the plan). Parked: Q298 (whether a sibling version on the same Civitai page counts as an
  update).
- The user: "Ask me in parts." Q297 split into three: Q297 now = the LoRA install keeps files that were already there
  (asked now); Q299 = Python's fix for gh-160429 on the real ComfyUI (parked); Q300 = the update check carries repairs
  in the Python folder over (parked). The LoRA one is asked first because it is the one that can destroy files.
- Q297 reworded in plainer words after the user said "Too technical". Answered by the user: "2" - the update check's
  LoRA install stays as it is; nothing changed. Next part asked: Q299.
- Q299 answered by the user: "1". Done: `app_cabinet\comfyui\venv\Lib\site-packages\freedom_proactor_reset_fix.py`
  (Python 3.13's `_ProactorBasePipeTransport._call_connection_lost` with the one change from cpython PR #160909: the
  `sock.shutdown()` wrapped in `try / except ConnectionError: pass`; Windows only; does nothing when Python's own file
  already has the fix; a failure prints a line and never stops Python) + `freedom_proactor_reset_fix.pth` (one line,
  `import freedom_proactor_reset_fix`). Plain Python (`F:\Apps\Python`) and every other app's Python are not touched.
  Tested: `logs\python_reset_fix_test\` (history file there): Python's own test fails without / passes with the fix; the
  real ComfyUI with the update check's own test: started, Run success, 4 pictures, 0 clean-up errors, 0 Tracebacks.
  Note: the backup from 15:57 holds the Python folder WITHOUT the fix, so roll back (choice 9) would take it out.
- Q300 updated (its one repair is no longer needed; it is about future repairs) and asked next.
- Q300 reworded in plainer words (mechanic and spare car) after "Too technical"; answered by the user: "1". Done:
  `start_comfyui_update.py` now also carries what a repair changed in the test copy's Python folder (venv): before each
  repair it lists the folder's files and which package owns each; afterwards every file added, changed or removed that
  no package owns, or whose package kept its version, is saved in `<run>\fix_<key>_venv\` (files + venv_fix.json).
  Packages still travel by pip_to. On the real install it goes on after pip_to, keeping what it replaced in `before\`;
  a failed real check takes it out from there; the test copy is put back like the real one; a passed one is kept in
  `logs\update_checks\fixes_kept\<key>_venv\` (find.venv_fix_path), taken out before the next update of the same item
  and put back if that update fails; the backup keeps a copy and roll back puts the record back with the Python folder.
  "after a fix" / "Fixed on the way" now also count a Python-folder fix. Backups before the change:
  `_backups\update_venv_fix_2026-12-08\`. Test: `logs\venv_fix_carry_test\` (12 of 12 passed). CLAUDE.md not changed.
