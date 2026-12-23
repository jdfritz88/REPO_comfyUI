# The pose test, up to 50 runs

**VISION**

**Nothing may go quiet.**
Every pose, every hidden part, every accessory is found and said where it is — or said to be unreadable. Quiet is not
neutral: with nothing said the model falls back to the front, and a guess takes the place of a fact.
This run replaces assumption with a measured place, or with an honest "not read". **Say where it is, or say you cannot
see it.**

What the run is for: it exists to **build a good range** — for the pubic box (E8), the trim (E9), the unmade detectors
of the notice stage (C0g/C0h) and the order of the passes. A range that holds is kept as numbers; the run stops at three
perfect pictures.

The user, 2026-12-06: "Rerun this Monika-only words-only test 50 times. Do not copy-cut-paste-paint (repair)-repair.
focus creative solutions on changing the order of processes stages, changing code or script (no addendum, addon, swap),
utilizing other QWEN or comfy tools (tools can be installed and ADJUSTED by Claude, but tools need to run on their own
once the RUN button or image generation script starts). Pay special attention to help qwen see Monika's pose; qwen is an
image generation model; surely some of its training is based on three quarter views; qwen needs help ACKNOWLEDGING that
Monika is posed in a way that body parts are hidden; okay, where end of the shoulder of her hidden arm, or the point of
her nose, or the inner curve of her face where the hidden eye would have been? Or the outer curve of her breast
silhouette? Where is inner bend of her waist? Where is the larger edge of her butt; does the image show one or two
knees; fronts or backs? Pay special to nipples; none on showing; on three quarter pose, the side with the hidden side
usually has a breast silhouette WHICH INCLUDES NIPPLE OUTLINE. Then there is the front facing nipple. Help qwen or comfy
to see the pose in the from-image or the pixel map or both. Help the pixel map to see the pose and map accurately. Help
qwen and comfy UI to read the from image, the body parts, the pose, the pixel map; and obey it. Focus on adjusting the
order of the stages, the prompts, the script or code (not addendum, addon, swap). Show me your plan. Be creative, read
manuals, /jacob-do-not . You must follow this to figure out where in the process the pose is getting lost and how to fix
WITHOUT copy,cut,paste,paint (post process repairs)."

## Where the pose is lost - read from the code and the runs, in process order

1. **Nothing in the job is a pose.** Picture 1 is the drawing, but with the clothes mask the model may only repaint her
   clothes area, and there the drawing's own body is under cloth. Qwen has to *infer* the body from the outline and the
   face, so it paints the body it knows best: a front view. Her near arm is in the sleeve (inside the mask) and has no
   anchor, so it comes forward. This is the first and biggest loss, and it is at the very start of the job.
2. **The mask removes the body's own volume cue.** The clothes carry her bust, waist and hip shape - a blazer's cut, a
   skirt's flare, a dress's fall, a trousers line - and the clothes mask hands exactly that shape to Qwen to erase. Each
   woman wears her own set, and the plan's wording holds for any of them, one woman at a time. A stage that gives Qwen the
   body's shape before the erase keeps that shape.
3. **The map is front-face biased.** Its pose finder is not sure of her body on this picture (no shoulders, hands, hips),
   its eye/mouth finders look for a front face, and it has no idea of a turned body: no hidden-side note, no nose
   direction, no inner-waist / outer-hip reading, no knee count, no front/back note. So the pixel map cannot help the pose
   either, and the words built from the map cannot name it.
4. **The words never say she is turned.** They say "keep her pose" inside a sentence about clothes; nothing names the
   three-quarter turn, the hidden eye side, the arm behind her back, the far shoulder, or where each nipple belongs.
   Worse, "her nipples are clearly drawn, one on each breast" reads as a front view.
5. **The sampler sees the whole picture at full denoise over the clothes**, so whatever the words fail to anchor is
   re-invented. There is no stage where the pose is established first, and no order of stages at all: analysis, words,
   mask and sampler are all made at once, in that order only.

**Fixes, each inside generation and each at the stage where the loss happens:**

| Stage | Fix |
|---|---|
| 1. Pose reading (new stage, first) | The mapper measures the pose, not just the parts: which eye and shoulder and breast are hidden, where her nose points, the inner waist bend, the outer hip / buttock edge, one or two knees and whether fronts or backs, and whether a hand is behind her back. It writes a 3/4-view note with the hidden side. |
| 2. Pixel map | The map draws the pose skeleton and the hidden-side marks, with "hidden behind her back" notes; the parts it could not see stay marked not found rather than guessed. |
| 3. Words (new, from the pose reading) | The pose is said plainly, in her direction of turn, and nipples are placed by silhouette: on the turned-away breast only the outer curve shows and the nipple's outline sits on that curve; on the front-facing breast the nipple is drawn. The far shoulder ends at the hidden arm. The waist bends in at one side and the hip/buttock edge bulges at the other. Both knees show from the front. |
| 4. ComfyUI's own pose machinery (new tool) | **Qwen-Image 2.1 Fun ControlNet Union** (model patch, installed to `models/model_patches/`, loaded by ComfyUI's ModelPatchLoader and applied with QwenImageDiffsynthControlnet) with the map's DWPose skeleton as its Pose condition. Its mask is the clothes mask, so control and masked edit act together, which is the documented combined mode. |
| 5. Order of the stages in the job | Control is applied to the model *before* the sampler; its strength and its start/end window are swept so the pose is forced while the clothes go, then released for detail. Several ways run two jobs in order (force the pose first, detail second) instead of one. |
| 6. Words' detail stage | Nipple and skin detail words are put in the late window, after the pose is set, in a second job where a way uses two passes. |

Nothing is copied, cut or pasted and no repair runs: the save box is left out, as in every words-only run.

## The 50 ways (all: seed 20261123, size 1536, v05's words from box 13f, the don't-want words and pubic change from
box 13l, checks 1-11 measure only)

Ideas are crossed so every way differs in at least one thing:
1. **Control**: none (3 ways, to show the loss); skeleton from the pose reading; skeleton with face points; skeleton with
   the map's part boxes; the same on grey instead of white.
2. **Control strength**: 0.4, 0.6, 0.8, 1.0, 1.2.
3. **Control window**: 0.0-1.0, 0.0-0.55, 0.0-0.35, 0.15-0.75. The early window forces the pose while the clothes still
   have to go; the late part is free for nipples and skin.
4. **Change area**: her clothes (tight, grown 0.02), clothes plus both breasts' band, clothes plus her body area, no mask
   at all (control alone), clothes plus hips band.
5. **Pose words**: plain v05 only; + the turn sentence; + the hidden arm; + the nipple-by-silhouette sentence; + the
   waist/hip and knees sentences; all of them.
6. **Stage order**: one job; two jobs (pose job first, detail job second); two jobs the other way (detail first, pose
   second).
7. **cfg**: 2.5 as now; 2.0 with control at 1.0 (the ControlNet's own README runs guidance 1.0).

Every way is measured by one try card: the picture id, the FROM scan (what the FROM must show and must hide, and what
cannot be read), the TO scan, all eleven checks 1-11, the outside-change numbers and the verdict. The creator is given
the FROM scan as its pose words; a part the FROM must show that the TO hides is listed as lost. A way is perfect when
all eleven pass (or say not in view / not read), nothing is lost and no clothes pixel is left. The sheet is read by eye
last.

## upto50d restart (2026-12-10; fifteen tries, then a walked 16th from 2026-12-11)

The k-ways and the first upto50d series are kept in `keep/restart_before/` for comparison; the numbering restarts at
upto50d01 and the names are reused in place. The recipe is rulebook B12: no picture, the mapper's both-direction words
and skeleton, her specs, an empty latent, skeleton 1.0 the whole run, the clothes in the don't-want words, a last
no-control pass on her feet only. The first eight tries change one lever each: window, strength, passes, guidance, the
don't-want words; from the ninth the best frame is kept and the seed varies. Stop at three perfect or 50. Every try is
judged by its card, and the frame is edited between tries from what the card and the picture show.

Fifteen tries were made and three were perfect: d10, d14, d15 (cards `keep/<name>.upto50d10|14|15.checks.txt`). The run
then went on to a 16th, taken **step by step**: one sub-step at a time, each with its own labelled picture, nothing going
on before the step before it is approved (user, 2026-12-10). The walked try is read before a single job, and inside it
nothing is copied, cut, pasted or painted.

**The steps of the walked try.** The picture is read first, part by part, and only then painted and checked:

1. The FROM picture, said as what it is.
2. 2a - photo or illustration, then all three finders. One picker only, here: the FROM is measured and the answer queues
   a face, a body and a hand finder - anime finders for an illustration, the photo finders for a photo - and the head is
   read.
3. 2b - the face cropped, enlarged, read, and its points put back; a turned-away face keeps its box. The face is read
   **before the body**: whatever body finder is picked takes its person-box seed from the head and, with no hip points,
   takes the waist and hip from the chin and head height.
4. 2c - the body below the shoulders: the waist's bend side, the hip edge side, the legs and the planted foot.
5. 2d - **both arms, joint by joint**, the arm joints read here. Shoulder, elbow, wrist, hand on each side, each its own number. One arm's length
   from the shoulder and her own outline bound the search; a candidate is the finder's weak point on her; every joint
   with a place is cut out four times bigger and looked at there; a hand needs several of its points gathered. A far
   hand at a prop is in view, not hidden. An arm bends, so no joint is put on a straight shoulder-to-hand line. The
   hand finder reads the face and body results first and puts each hand on the arm whose wrist it sits nearest.
6. 2e placeholder: mound and pubic crop; 2f the accessory clauses from her spec; 2g each clause searched by Grounding DINO and by colour inside a place patch from her face, one answer per item. Every substep appends to the shared record and reads every earlier one, and no card uses fixed columns - each line shows every field the record holds, so a new detail appears by itself; 2h, 3b and 3c print the history in order.
7. 2h - the assembled scan, built on the record: the 2b-2g answers are carried in untouched, only the uncovered parts are scanned, and a disagreeing fresh answer is deleted while the carried one stands. The card must show every stage 2a to 2h, and 2h checks that coverage itself. A later stage never replaces an earlier one, and `stage_keep_check.py` proves each rung keeps the one before it. One line per stage: re-running a stage replaces its own line, so no stage is doubled.
8. Stage 3 in three parts, all read from the saved stage 2 record: 3a the skeleton drawn by `skeleton_draw()` on an illustration and by `skeleton_photo()` on a photo - the illustration drawer takes its knees and ankles from the record - 3b the words from the saved pose and items, 3c her C12 specs - accessory named from C12 and placed only where 2g says seen, stated as not seen where 2g says so; hair colour only, the hair's shape and place left to 3b; skin in colour words only, pointing at picture 1, the triple out, the accessory answers taken from the record; then the first pass, the feet pass, the output's own scan and the checks; then
   the card and the verdict.

To start any try: install the control patch and restart ComfyUI so ModelPatchLoader lists it; pose reading and skeleton
in the mapper, looked at by eye until it is her pose and not a guess; words from the pose reading in v05's box 13j-13l
style; one test job at control 1.0 with the clothes mask, looked at, and only then the run; the sheet and the history at
the end.
