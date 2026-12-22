# DreamShaper XL Lightning - scene and don't-want words not followed (2026-10-04)

## What the user saw
Pictures img_02113-02117 (output/freedom_archive). Asked for doggystyle with a man behind her.
Got: one woman, facing and looking at the camera, on a bed in a room, extra hands/fingers.
Every one of those is in the don't-want box (looking at viewer, eye contact, bed, bedroom,
indoors, room, extra limbs, extra fingers, extra hands, upper body).

## Checked on this computer (facts)
- The job saved inside img_02117: checkpoint dreamshaperXL_lightningDPMSDE, 4 steps, CFG 2.0,
  dpmpp_sde / karras. Face LoRA stack 0.3/0.2/0.1, front text "(lorasusana:1.1)".
- Our wiring is right: STEP 7g's "prompt" output goes to the KSampler's positive, its
  "negative" output to the negative. Both carry the full text (join_final / FreedomFinalPrompt.run).
- Order sent: front, physical, scene. Positive = 106 tokens -> 2 chunks of 75. Chunk 1 ends in the
  middle of "his thighs and torso behind | her"; chunk 2 holds the nipple, photo, light words.
- Don't-want = 194 tokens -> 3 chunks.
- ComfyUI comfy/samplers.py:598 - picture = dontwant + (wanted - dontwant) * CFG. At CFG 2 the push
  away from the don't-want words is weak; at CFG 1 the don't-want box is skipped entirely (line 610).

## Developer
- civitai.com/models/112902, version 354657 (Lykon): "CFG scale 2 ... 3-6 sampling steps ...
  DPM++ SDE Karras (or Normal)". Nothing about prompt wording or don't-want words.
- huggingface.co/Lykon/dreamshaper-xl-lightning: examples use guidance_scale=2, steps 4,
  plain-sentence prompts. No negative guidance.
- huggingface.co/ByteDance/SDXL-Lightning (the speed method DreamShaper Lightning is built on):
  "CFG set to 0" - built to run with no don't-want box at all.
- Maker's example negative (as quoted by comflowy.com): short - "ugly, deformed, noisy, blurry,
  low contrast, text, BadDream, 3d, cgi, render, fake, anime, open mouth, big forehead, long neck".

## Community
- felixsanz.dev (2024-02-29): "SDXL-Lightning, SDXL Turbo and LCM-LoRA do not use negative prompt
  or CFG value. These methods already used a CFG value during their training..."
- No user comment found that is specific to DreamShaper Lightning and two-person poses
  (Civitai comments and picture prompts are only shown to a signed-in browser; not read yet).

## Not checked yet
- Same-seed tests on this computer (don't-want empty vs full; scene first; face LoRA off).
- What the face LoRA "lorasusana" was trained on, and whether it pulls toward a lone face shot.

## Same-seed tests on this computer (user chose option 3, 2026-10-04 09:39)
Script: logs/dreamshaper_tests_2026-10-04/run_tests.py. Pictures: output/claude_tests_2026-10-04/.
Grid: logs/dreamshaper_tests_2026-10-04/contact_sheet.png. Server log for these runs:
logs/comfyui_2026-10-04_0933_stderr.log (logs/comfyui.log is old - last written 10-02).
- A baseline: pixel-identical to img_02114-02117 (mean difference 0.0) - fair comparison.
  Server log: face stack applied susana_head_sdxl 3 more times.
- B don't-want empty: average change 11-26 (of 255). Same pictures with small differences: same
  poses, same bed, same looking at camera. Server log: "changed since its green button: Don't-want".
  -> At CFG 2 the don't-want box barely does anything.
- C scene first: average change 35-48. A man is in all 4 pictures, close together, two from behind.
  Still not doggystyle. -> Word order matters a lot with this model.
- D face LoRA off (shelf strength 0): average change 30-50. Still one woman, still facing the camera,
  bed, room - no man at all. Server log: "skipped - the shelf loaded no face".
  -> The face LoRA is not what keeps the scene out.
- Seen in A and B picture 3: a dog next to her (the scene asks for "doggystyle"). Cause not tested.

## Civitai community, read through the user's signed-in Chrome (jdfritz88), 2026-10-04 ~09:50
Method: /api/v1/images?modelVersionId=354657&sort=Most Reactions&nsfw=X (400 ids, 351 unique), then
Civitai's own image.getGenerationData for each (~1/s, 0 errors). 257 carry a prompt.
- CFG used: 2 in 111, 1.8 in 42, 1.5 in 38, 1.7 in 14, 1 in 12, 1.3 in 10, 2.5 in 7, 7 in 4.
- Don't-want box: empty in 85 of 257; median 8 words; over 60 words in 17; over 120 in 3.
  Ours is about 194 tokens. Most common don't-want words: watermark, low quality, worst quality,
  signature, text, blurry, ugly, deformed, cgi, extra limbs.
- Wanted box: median 40 words. "1girl" tag style in only 4 of 257 - people write sentences.
- Two people / sex: 6 prompts match (fat girl during sex; two "bear" pictures of one man; a man's hand
  tickling Wolverine; two valentine-card couples). NONE is a man and woman having sex.
  -> No proven community recipe for this scene on this model.
- Written reviews (resourceReview, 21 for this version): MoonRide - "CFG around 1.0, 5-8 steps,
  sgm_uniform scheduler, euler sampler"; pwsoft - "some of the pictures tend to have some logical
  inconsistency issues". No review about don't-want words or two-person poses.

## User asked (2026-10-04): what do developer and community say about it not following prompts; wrong words?
- User's file is the NORMAL version: sha256 FDBE56354B8F = Civitai version 354657. The maker also offers
  "SFW Lightning" (355868, 832E7BB2302C) and a SFW file on Hugging Face - not what the user has.
- Maker: says nothing anywhere about prompt following, wording, NSFW words or two-person scenes
  (Civitai page + Hugging Face card read). Old alpha description says "Better NSFW" vs plain SDXL.
- creator.nightcafe.studio (page for the SFW Lightning version): site FAQ - "It may struggle with
  multi-subject prompts, occasionally producing inconsistent limbs or genders"; user Estelle -
  "It doesn't follow my prompts quite like v8 does". (SFW version; site text, not the maker.)
- Second Civitai pass (signed-in Chrome): newest 1,498 pictures of version 354657, 174 rated Mature/X,
  152 with prompts. 17 matched sex/two-person words. None is a man and woman having sex:
  bdsm solo girl (6), "1boy" solo man portraits (6), solo girl "from behind" (2), one mis-filed
  picture actually made with z_image_turbo (the only "doggystle"), one made with Pony V6.
  -> Across ~500 adult/popular DreamShaper Lightning pictures read, nobody shows a working
  man+woman sex prompt. No source says which words this model does or doesn't know.
