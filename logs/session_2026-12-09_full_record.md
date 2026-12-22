# Session record - 2026-12-09

(The same session; the run work up to k31 and the update-check questions are in `session_2026-12-05_full_record.md`,
`session_2026-12-07_full_record.md` and `session_2026-12-08_full_record.md`.)

**No run and no code change today.** The whole of this part was questions from the user about what the run stands on,
written up because the answers matter to the next decision. Every question was asked in the plain-words register the user
has asked for; three of Claude's answers were called "Too technical" and rewritten, twice with "elaborate" added, which
is the note to carry: on this subject the user wants the pieces explained, not the names dropped.

## 1. What the run uses

Asked: "List all/every tool and app being utilized for this run."

Answered as a list by job - painter (Qwen-Image 2.1 int8), the NSFW Qwen LoRA, the text encoder and VAE, the Fun
ControlNet Union patch, the ComfyUI nodes the job is built from (`ModelPatchLoader`,
`QwenImageDiffsynthControlnet`, `TextEncodeQwenImage21`, `KSampler`, `VAEEncode`, `SetLatentNoiseMask`, `LoadImage`,
`LoadImageMask`, `StringConcatenate`, `SaveImage`), the batch source and save/check boxes, the mapper side (DWPose,
`FreedomPoseMap`, Depth Anything V2, `segformer_b2_clothes`, her PIL alpha), the check side (BiRefNet, insightface
`buffalo_l`, MediaPipe hands, DWPose), the harness and the server plumbing, PowerShell and Tailscale.

## 2. Qwen's prompt rewriter

Asked: "Did we ever install qwen's prompt converter tool?"

**No.** Only its paperwork was ever downloaded, into `logs\qwen_colour_research\` (`github_prompt_rewrite_*`,
`github_system_prompt_edit.txt`, `hf_Qwen-Image-2.1-PE-*README.md`), and read. No program, model or node of it is
installed and the run does not use one. The nearest built prompt tooling is our own (`freedom_prompt_slots`,
`freedom_prompt_shelf`, `freedom_prompt_fixups`, plus the harness's sentence templates and the mapper's words). The
rewriter sub-project stays parked on Q271's answer.

The other half of that answer - the T8 nodes - became the rest of the session and is below.

## 3. The T8 node pack: the question

The user came back three times on this: `t8star` is a **username on Hugging Face**, not a company; "person?" was asked
about the word "person", and after the third answer: "Still confused as to what it might do for us."

So the pack was read, source and all, instead of being described from its README.

- The file came from `huggingface.co/t8star/Qwen-Image-2.1-Fun-Controlnet-Union-Comfy`. The account's shelf is a wall of
  the same repack over and over (`Drama-3-Comfy`, `Vdn-Minimax-H3-Comfy`, `Qwen-Image-2.1-Turbo-Hifi-Comfy` …), so it is
  one account that reshapes models for ComfyUI as a side job. A conversion is not a new model: the weights are
  `alibaba-pai/Qwen-Image-2.1-Fun-Controlnet-Union`, i.e. Alibaba's; only the wrapping changed. Its README says so
  itself: "Only safetensors header metadata was changed … tensor names, shapes, offsets and payload bytes are
  unchanged."
- The pack is `github.com/T8mars/Comfyui-Qwen-Image-2.1-Fun-Controlnet-Union-T8`, 26 stars, created 2026-09-24, last push
  2026-09-26, releases v1.0.0-v1.0.3 (so it would pass the repo's final-releases-only rule if installed).

## 4. What is actually in the pack, read from its source

Read in full: `__init__.py` (10,961 bytes), `union_compat.py` (11,105 bytes).

1. `QwenImage21UnionLoader` - loads the file, then checks its header is a real Union (shape `[4096, 129]`, 16
   `control_blocks.N.after_proj` and no block 16). A one-time fact; we checked the same keys by hand at install
   (`session_2026-12-05_full_record.md`), so it adds nothing ongoing.
2. `QwenImage21UnionApply` - **a thin wrapper**: it validates the arguments and then calls
   `comfy_extras.nodes_qwen.QwenImage21FunControlNetApply.execute(...)`, i.e. ComfyUI's own apply. Its own mode menu is a
   caption - its text: "The mode labels the map; the Union model reads the pixels, with no mode embedding." It caps
   `strength` at 2.0 where ComfyUI allows -10 to 10, so it is *narrower* than core.
3. `QwenImage21UnionReferenceEncode` - wraps ComfyUI's own `TextEncodeQwenImage21`, but with three reference pictures.
   ComfyUI's own `images` input is `COMFY_AUTOGROW_V3` (no fixed limit), so this too is narrower than core.
4. `QwenImage21UnionLatentFromImage` - an empty 64-channel latent at the control map's aspect ratio, with a 4096-pixel
   output-side limit. We set the size from her own picture in the harness already.
5. `union_compat.py` - a bundled copy of ComfyUI PR #16519 (kijai, GPL-3.0), used only when the build lacks the native
   class. **This build lacks it**: `rg "class QwenImage21FunControlNetApply"` over `comfy_extras` finds nothing, though
   `comfy_extras/nodes_qwen.py` exists. So installing the pack would put a dated parallel copy of core machinery beside
   core, with a code path that can drift.

Verified live on this install: the native `QwenImageDiffsynthControlnet` (which our harness sends) has no
`inpaint_image` input, only `mask`, `start_percent`, `end_percent`.

## 5. The one thing worth taking - and it needs no pack

The pack's apply node carries `inpaint_image`. ComfyUI's own `ZImageFunControlnet` carries the same input and is live on
this install right now (`/object_info` returns `inpaint_image` and `mask` under `optional`); its search aliases are
literally "qwen image 2.1 controlnet", "controlnet union", "fun controlnet" (`comfy_extras\nodes_model_patch.py:811-825`,
which subclasses `QwenImageDiffsynthControlnet`). We are simply on the older node name.

That matters to the stuck k31 point: `SetLatentNoiseMask` is a blunt hold - at 0.0 it leaves the sock, at 0.6 it re-milks
the hips. The control-side `inpaint_image` + `mask` tells the ControlNet what already exists, which is a different lever
from shrinking the noise.

## 6. The answer given

Nearly nothing. The pack is a wrapper, plus safety checks, plus an old code copy; two of its four nodes are narrower than
core. The only capability we lack is the control-side inpaint input, and it can be had by swapping one node name in the
harness.

**Recommendation put to the user:** try `ZImageFunControlnet` with the sock mask through `inpaint_image` on k32 instead of
installing the pack; keep the pack as the fallback the day a ComfyUI update renames the built-in nodes. Awaiting the
user's word - nothing was installed and nothing was switched.

## 7. The scan's states own presence - the two faults and the eleven, one way

Asked: why nipple and leftover clothes are treated one way and the other eleven check items another; whether it is
because the items came at different times and the order to incorporate (not addendum, addon, swap) was ignored; and how
to make the earlier note ("her mound was not in view" for this pose) count in the body generation and the checks, so a
pose knows which parts SHOULD NOT be seen.

Answered: the two are the only checks the scorecard kept (`keep_test.py` chose 4 and 7 for the record and the sheet),
and the only ones with a pose exception - put in as a text rewrite in the harness after the checks had printed
(`keep_test.py` lines 383-408 for 4, 5 and 6). The eleven checks and the scan itself were not in the scorecard or the
checks' own code. So yes: they arrived at different times (nipple 11-27/12-06, clothes from the start, mound 12-08/09,
the eleven 12-01/03) and the later ones were bolted onto the harness instead of the check and the book.

Built, in place: one scan function shared by the job and the checks (`notice_for`, `freedom_pose_map/nodes.py`); the
scan's seen / not seen / not read states drive both the words and the checks; a hidden part prints "not in view (why)"
and passes, an unread one "not read (why)" and passes, only a seen one can fail; the scan lines are saved at the top of
the try card and in the result; the card keeps the picture id, the FROM scan, the TO scan, all eleven check lines, the
faults, the lost parts, the clothes pixels and a perfect mark; the sheet shows them. No harness rewrite is left.
Rulebook C0j, C15, B9, B11a and new B11b; playbook sections 2, 6, 11; the 13b note; the plan and history notes.
Backups `_backups\visible_parts_2026-12-09\` and `_backups\try_card_2026-12-09\`.

Tested without a job: the FROM and the three perfect TOs scan "back"; checks 5 and 6 read "not in view (she is seen from
behind)"; the k19 picture (a missing far nipple) reads "the right nipple may not show from behind", no MISSING, passes;
k30 measures its left nipple; a front Monika scans "front". Test script `visible_parts_test.py`, `visible_parts_missing.py`.
Section 8 below has the card.

Also found and fixed on the way: `workflow_tools/set_v05_fault_note.py` could not find the note after ComfyUI saved the
workflow with line breaks (it looked for the compact `"widgets_values":[`), so it now allows any whitespace. The note in
v05 box 13b was rewritten with it (197 boxes, 322 wires as before; v05 backed up first).

Open: the states are inferred from the turn, the shoe rule and the outline; a rough pose or a heavy crop can misread
one. The checks scan the output, so a wrongly turned picture is judged on what it shows. No detector yet for hair over
the face or chin down / up.

## 8. The try card

Each try is one card, `keep/<name>.<way>.checks.txt` and the same in the result: picture id (name, way, code stamp);
FROM scan with `must show` / `must hide` / `not read`; TO scan; the eleven check lines; the numbers; the verdict. The
FROM scan is the words the creator gets, so every item is said both ways before the job, and a part the FROM shows that
the TO hides is listed as lost (a part the FROM hides that the TO paints is listed as painted-hidden). Perfect needs no
fault, nothing lost, nothing hidden painted and 0 clothes px. The old results keep their numbers; the next run writes cards.

## 9. upto50d restarted from 01

The user: restart upto50d Yuri from the beginning, reset the numbering, follow the instructions and rules, and find
ways to improve the image creation without copy, cut, paste, paint or repair, until 50 or three perfect.

Reset: the whole old series (35 tries, 281 files) is kept in `keep/restart_before/` for comparison; the `upto50d`
entries were taken out of the result, and the numbering restarts at upto50d01 in place.

Recipe (new rulebook B12, playbook section 2): the FROM is not shown at all. The mapper's both-direction words and
skeleton are the instruction, her specs are added, the latent is empty, the skeleton holds at 0.35 over 0-0.3, the
clothes sit in the don't-want words, and a last no-control pass paints her feet only. First eight tries: one lever each
(strength, window, the don't-want words); then seeds. The run stops by itself at three perfect.

Results, d01-d05: d01 clean, no fault, thin and a three-quarter turn; Qwen invented a pink bow from the generic
accessory words, so those left `words()` and Yuri's dark clips stay in her own sentence. d02 slimmer, ankles crossed,
face edge-on. d03 the best yet: back view, one eye, correct dark clips, hair to the left, no lost or hidden part,
474 clothes px after a check fix (the clothing model called the highlight half of her hair "clothes"; the hair-colour
exclusion now covers any near-hair colour, and a `recheck` command re-runs checks without a job). d04 cropped her near
hand and feet; the frame now asks for a margin all round and the near hand inside. d05 clean and whole, both feet in,
877 clothes px. Two map faults were found and fixed from the control: the skeleton was drawn at half width (it scaled by
960 x 1080 instead of the FROM's size) and its hips came from the skirt flare, four times the shoulders (now the body at
her crotch, shoulders from the finder, a 0.85-1.5 clamp). The back control's silhouette is shrunk to the same margin as
the bones.

## Open

- The user's yes/no on switching k32 to `ZImageFunControlnet` + `inpaint_image`.
- If the pack is ever wanted: it passes the update rules (final release v1.0.3), so it goes in through the normal route
  (one proved backup, test copy on 8199, ComfyUI on 8188 stopped, no install script).
- Whether P4 (the playbook) should record the ControlNet inpaint lever beside the noise-mask lever once k32 is run.
