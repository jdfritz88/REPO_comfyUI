# bigLust v1.6 - what its makers and users say about getting it to follow the prompt

Research date: 2026-10-07. Nothing in the app or workflow was changed.

Question: bigLust v1.6 (Civitai model 575395, version 1081768) seems to ignore pose words such as
"sex cowgirl style" or "cowgirl position, girl on top". With a fixed seed the pose follows the starting
noise, not the words. What do the makers of bigLust and of its two parent models say it needs?

How to read the labels:
- **MAKER** = the model maker's own words (description, own example pictures, own replies).
- **COMMUNITY** = another user's comment. Not checked, just reported.
- **INFERENCE** = my own reading of the facts. Not a source.
- **CODE** = read from the ComfyUI source on this PC.

How the sources were read:
- Civitai public API (no sign-in): `https://civitai.com/api/v1/models/575395`, `/models/502468`,
  `/models/573152`, `/model-versions/1081768`, `/929239`, `/641504`, `/991916`, `/638929`, `/926965`.
  The `model-versions` call returns the maker's example pictures WITH their settings (the `images` list
  and its `meta.comfy` = the whole ComfyUI workflow). The `/api/v1/images` call returned them WITHOUT settings.
- Civitai comments, reviews and the bigASP training article need a signed-in browser. They were read
  through the user's signed-in Chrome (Claude in Chrome), using Civitai's own page calls
  (`comment.getAll`, `comment.getCommentsById`, `resourceReview.getInfinite`, `article.getById`).
- bigASP v2's training word lists (GitHub gists, linked by the maker) were downloaded and searched.
- Reddit could NOT be read: WebFetch refuses reddit.com, Chrome blocks it ("not allowed due to safety
  restrictions"), and reddit.com answers a script with 403. Web searches with `site:reddit.com` found nothing.

---

## (a) bigLust maker (waterdrinker)

Page: https://civitai.com/models/575395/big-lust

### What the maker wrote
- Model description (MAKER): "This is a merge of bigASP and LUSTIFY". It links bigASP v1 and LUSTIFY v1.0
  (the description was written for v1.0 and was not updated). Source: `https://civitai.com/api/v1/models/575395`.
- v1.6 description (MAKER): "Merged bigASP 2 instead of 1". That is the whole text.
- v1.5 description (MAKER): "almost the same merge but with lustify 4.0 merged instead of 1.0 / Darker images".
- v1.0 description: empty.
- Recipe of v1.6 (MAKER, reply 611412, 2024-11-27, on the bigLust page): "It's 60% BigASP v2 + 40% lustify v4".
  The maker does not say which text encoder (the part that reads the prompt) v1.6 kept.
  - COMMUNITY (reply 576640, user ffjggrtbjibv, about v1.0): "60% BigASP + 40% Lustify V1 with the
    Textencoder from BigASP".
  - COMMUNITY (reply 862597, user dxjaymz, about v1.7, not v1.6): "BigASP 2 (60% UNET / 100% CLIP)".
- The maker gives **no written settings and no prompting guide** on any version. Users complain about this
  (COMMUNITY, comments 740876 and 739938: "zero info on what's optimal", "can nobody be fucked to add recommended settings").
  Other users answer: use bigASP's settings (COMMUNITY, reply 906893: "click on bigasp, read the description there").
- The maker never wrote a top-level comment on the page and replied only once (the recipe above).

### The maker's 10 example pictures for v1.6 (from `https://civitai.com/api/v1/model-versions/1081768`)
All 10 carry the full ComfyUI workflow. Every one uses the SAME workflow:

| Part | Setting (all 10 pictures) |
|---|---|
| Text reading | `CLIPSetLastLayer` = -2 (feeds both prompt boxes) |
| Pass 1 ("low salary slave") | KSampler, 50 steps, CFG 7.0, dpmpp_2m_sde, **sgm_uniform**, denoise 1.0, plain model (no PAG) |
| Size | **832x1216 (portrait, taller than wide)**, batch 1 |
| Then | picture is enlarged 1.3x (lanczos), turned back into latent |
| Pass 2 ("high salary slave") | KSampler, 12 steps, CFG 7.0, deis, karras, **denoise 0.4**, model goes through **PerturbedAttention (PAG) scale 3.5** first |
| End | film grain 0.03 |

Prompts (MAKER, v1.6 examples):
- 4 of 10 start with `(score_9,score_8_up,score_7_up:0.5)` or `(...:0.35)`.
- 8 of 10 have the negative `score_1,score_2,score_3`; 2 have an empty negative.
- All 10 contain `photo (medium)`, written WITHOUT backslashes.
- All are short tag lists, e.g. "photo (medium), 8k, high quality, cinematic, from behind, 1girl, bent over on bed, ...".
- Only one shows sex: "(score_9,score_8_up,score_7_up:0.35), photo (medium), 1girl, sex, vaginal, huge cock, moaning".
  **No example shows a named sex position with a man in the picture.**

Older versions (MAKER, same API): v1.5 (929239) uses the same two-pass workflow and PAG 3.5, but scheduler
`simple`, sizes 832x1216 and 832x1248. v1.0 (641504) is the same workflow with CFG 5-7, 25-50 steps,
PAG 2.0-3.5, scheduler `simple`.

### Community comments on bigLust about prompting
Read: 22 written reviews, all top-level comments and their replies (`comment.getAll` returned comments from 2024-07 on).
- Clip skip (COMMUNITY, reply 470482, user foxfarmer, 2024-07-16): "BigASP did not need/want clip skip of two. That's a Pony thing. (Score tags yes.)"
- Score tags (COMMUNITY, comment 554045, 2024-10-05): use the bigASP start "photo \(medium\), score_7_up"
  and negative "score_1, score_2, score_3" "to radically alter the output".
- Score tags (COMMUNITY, replies 571216 / 797655 / 983422): they work because bigASP was trained with them.
  One user disagrees (COMMUNITY, reply 796237): "Pony tags, chatgpt essays, etc." do "more harm than good".
- CFG (COMMUNITY, reply 604767, 2024-11-20): "bigasp need some specific stuff, for example cfg at 3 and ...
  'score_7_up'". (COMMUNITY, reply 745020): "DPM++ 2M SDE ... CFG Scale of 4".
- Scheduler (COMMUNITY, comment 557069): "DMP++2m SDE with exponential yields the best results". Same user: "Adherence is good".
- Prompt following (COMMUNITY, comment 539154, 2024-09-19): "i just can't get it to follow a prompt. probably
  the bigASP genetics doing that to me, i've never been a danbooru tag prompter".
- PAG (COMMUNITY, comment 605371): thanks the maker for his "'magic' trick with 'perturbed attention' in img2img/upscaling steps".
- Positions (COMMUNITY, comment 621237): asks which tags give a "full nelson" position - no answer found.
- Nothing on the bigLust page mentions cowgirl or girl-on-top.

---

## (b) bigASP v2 maker (nutbutter / fpgaminer / fancyfeast)

Page: https://civitai.com/models/502468 (version 991916 = v2.0). Training article: https://civitai.com/articles/8423
("The Gory Details of Finetuning SDXL for 40M samples", sign-in needed).

### Settings the maker recommends (MAKER, model description)
- "Sampler: DPM++ 2M SDE or DPM++ 3M SDE"
- "Schedule: Kerras or Exponential. ⚠️ WARNING ⚠️ Normal schedule will cause garbage outputs."
- "Steps: 40"
- "CFG: 2.0 or 3.0" and "If you're coming from Version 1, this version has much lower recommended CFG settings."
- PAG: "can help sometimes ... especially helpful for faces and more complex scenes. However it can easily
  overcook an image, so turn down CFG when using PAG."
- Reply 667228 (2025-01-20): "I would definitely recommend ComfyUI since it allows the use of Perturbed
  Attention Guidance, which can improve the reliability of bigASP."
- Reply 577174 (2024-10-26), to garbled pictures: "That looks like what happens when using the 'normal'
  schedule. Double check that your schedule is set to either Kerras or Exponential."
- Sizes: a table of trained sizes with picture counts. **832x1216: 2,229,287** and **1216x832: 2,179,902** are
  the two largest buckets.
- Long prompts: "Trained with support for up to 225 tokens in the prompt".

### The maker's 10 v2.0 example pictures (`https://civitai.com/api/v1/model-versions/991916`)
- KSampler 40 steps, dpmpp_2m_sde_gpu or dpmpp_3m_sde_gpu, karras (one exponential), **CFG 2, 3, 4 or 5**.
- When the model goes through PAG (scale 2.0), CFG is 2.0.
- **No `CLIPSetLastLayer` node** in any of them.
- Every prompt starts with a score tag (`score_7_up` or `score_6_up`); every negative is `score_1, score_2, score_3`.
- Prompts are mostly full sentences, e.g. "score_7_up, Photograph of a handsome man, posing, dappled sunlight, ...".
- None shows sex or two people.

### How to write the prompt (MAKER, model description)
- "Version 2 now understands not only booru-style tags, but also natural language prompts, or any combination of the two!"
- Score tags: "I highly recommend putting a score tag of some kind at the beginning of your prompt ... I usually
  just use score_7_up". "NOTE: If you use a score tag, it must be at the beginning of the prompt."
  Negative: "Something like score_1, score_2, score_3."
- Brackets: "some tags use parenthesis, for example photo (medium). And many UI's use parenthesis for prompt
  weighting! So don't forget to escape the parenthesis if you're using something like ComfyUI ... i.e. photo \(medium\)."
- To learn the model's words: "try running some of your favorite images through JoyCaption" (JoyCaption = the
  program that wrote the training descriptions), and look at the tag list and the n-gram list (lists of words and
  phrases the model saw, with counts).
- "Multiple characters is better in this version of bigASP compared to v1, but is still rough."
- Reply 588933: "bigASP v2 is a bit unstable, with its consistency in gens being very dependent on prompt."
- Reply 576154: "it seems to be somewhat prompt dependent ... some prompts that just worked great, and others that
  were very similar, but required a lot more gens".
- The maker also made a prompt rewriter (MAKER, reply 744280, 2025-03-21, on the bigASP page): "https://huggingface.co/spaces/fancyfeast/llama-bigasp-prompt-enhancer
  ... It can be used to take a prompt and re-write it like the captions bigASP was trained on."

### How it was trained - this tells which words it knows (MAKER, article 8423)
- Each picture got tags from JoyTag and a written description from JoyCaption Alpha Two.
- **"a purely tag based prompt is only used 10% of the time during training. The rest of the time, the image's caption is used."**
  So 9 of 10 training prompts were sentences, not tag lists.
- Description styles: "60% of the time it is 'Descriptive', 20% ... 'Training Prompt', 10% ... 'MidJourney', and 10% ... 'Descriptive (Informal)'."
  Length: "centered around 45 words".
- "bigASP v2 adheres fairly well to prompts. Not at FLUX or DALLE 3 levels by any means".
- "text encoder 1 training enabled, text encoder 2 kept frozen" (the first of SDXL's two prompt readers was retrained).
- Weakness the maker names: "it feels like bigASP v2 generates mangled corpses far too often" and "Prompts that zoom out and
  require more from the image? That's when bigASP drives the struggle bus." He suggests PAG helps because it is
  "a way of artificially generating bad data for the model to move its predictions away from."
- Prompt dropped (left empty) 5% of the time in training.

### Pose words in the training lists (MAKER's gists, searched 2026-10-07)
Tag list: https://gist.github.com/fpgaminer/0243de0d232a90dcae5e2f47d844f9bb (count = how many training pictures had the tag)

| Tag | Count |
|---|---|
| 1girl | 4,793,214 |
| 1boy | 876,568 |
| hetero | 461,251 |
| sex | 269,519 |
| straddling | 91,183 |
| girl_on_top | 86,447 |
| sex_from_behind | 112,832 |
| doggystyle | 56,797 |
| reverse_cowgirl_position | 21,250 |
| cowgirl_position | 19,471 |
| riding | 6,436 |
| upright_straddle | 4,760 |

Phrase list (n-grams): https://gist.github.com/fpgaminer/26f4da885cc61bede13b3779b81ba300
(lists phrases seen 1,001 times or more; noun groups count as one "word")

| Phrase | Count |
|---|---|
| straddling | 29,468 |
| on top of | 14,495 |
| lying on his back | 11,823 |
| beneath her | 8,574 |
| straddling a man | 5,446 |
| woman on top | 3,917 |
| straddling a nude man | 3,250 |
| straddling him | 3,196 |
| the man is lying on his back | 2,573 |
| on top of a man | 2,227 |
| riding a man | 1,798 |
| in a sexual position | 1,774 |
| cowgirl position | 1,005 |
| her waist | 19,266 |
| his hands | 7,927 |
| having sex | 19,089 |

- **"cowgirl style" and "sex cowgirl" do not appear** in the phrase list (so each was seen fewer than 1,001 times, if at all).
- "cowgirl position" appears only once in the phrase list (1,005), far less often than "straddling" (29,468) or "lying on his back" (11,823).

### Community comments on the bigASP page about positions and following the prompt
- (COMMUNITY, comment 591347, RaiKazuma, 2024-11-08): "it's actually quite unreliable at conjuring specified positions.
  There's also gaps in sex knowledge that I'd never run into in Pony." Also: "Cropped off heads are more prevalent than
  I've ever seen". The maker replied only "Thank you for the detailed feedback!" (MAKER, reply 591445).
- (COMMUNITY, comment 814075, 2025-05-19): "Booru prompting without the understanding of booru poses."
  Reply (COMMUNITY, 840302): "This model is only trained on actual photographs ... Anything that isn't as heavily done
  or photographed in real life isn't going to work as well".
- (COMMUNITY, comment 588798): "I can't get it to generate what is in my prompt." No answer found.
- (COMMUNITY, comment 638889): "3 out of 4 times the prompt (usual Booru prompts) is largely ignored."
- (COMMUNITY, comment 592050): "adding DMD2 really, really increases the prompt adherence". (DMD2 = a speed-up add-on.)
  Note the LUSTIFY maker says the opposite about DMD2 - see (c).
- (COMMUNITY, reply 673644 and 625773, ZootAllures9111): in ComfyUI "there's just not actually any reason to use the
  'Clip Set Last Layer' node for any SDXL model".
- (COMMUNITY, reply 458539, foxfarmer, about v1): with and without "score_9, score_8_up", "Prompt adherence doesn't change
  for me ... but quality definitely improves with the score tags."

---

## (c) LUSTIFY maker (coyotte)

Page: https://civitai.com/models/573152 . The version in bigLust v1.6 is LUSTIFY v4 (per the bigLust maker, (a)).

### What the maker wrote (MAKER)
- Current description: "it natively understands both Danbooru tags and natural language prompting." (The older,
  longer description that a 2024 reply refers to - "the end of the description" - is no longer on the page.)
- v2.0 notes: "way better natural language prompt understanding, better prompt adherence" but "Hardcore scenes are
  now less consistent (you can still get them right, but it will take more rerolls)".
- v4.0 notes: no settings, no prompting advice.
- Training words (reply 580312): "Only danbooru tags and/or natural language descriptions". (reply 500738): "Some parts
  of the dataset are captioned with NLP, some with danbooru tags, some with both." (reply 467721): the data "was tagged
  as if it was for pony" ... "some of the pony/danbooru syntax is now present in this model."
- Clip skip (replies 483421 and 468922, 2024-07): "If you're using comfyui - leave clip skip at - 2 or, better yet, don't
  touch it at all. Like, remove the node that changes clip skip."
- Positions it does not know (reply 557299, 2024-10-08, answering a user who said positions like "full nelson" are not
  understood): "Regarding the positions this model doesn't know - I encourage you to read my article and try this workflow."
  The article is https://civitai.com/articles/6651 ("Refining Pony/Illustrious Models with SDXL/1.5 for Full Realism"):
  a Pony or Illustrious model makes the start of the picture "taking advantage of their strong prompt understanding",
  and the realistic SDXL model takes over "slightly later" for realism. It says to use "danbooru-style tags for
  Pony/Illustrious and something more natural for SDXL". (The article now says it is deprecated and points to
  https://civitai.com/models/1389761.)
- DMD2 (reply 603201): "great visual quality and speed, but with the trade-off getting way less variety and prompt adherence".
  Suggests "enhancing your prompt with a llm to describe the scene at ~150 tokens" or using JoyCaption.

### The maker's example pictures
- LUSTIFY v1.0 (`/model-versions/638929`): one example IS a cowgirl scene:
  "score_9, 4k, highres, candid photo, 1girl, skinny young woman, 1boy, sex, girl on top, riding penis, cowgirl position,
  moaning, pov, shot on Polaroid SX-70" - DPM++ 3M SDE, 30 steps, **CFG 4.5**, 896x1152, negative "airbrushed, blurry,".
  Other v1.0 examples: CFG 4-6.5, 30 steps, DPM++ 2M SDE (karras where stated), most start with "score_9".
- LUSTIFY v4.0 (`/model-versions/926965`): CFG 3.5-5.5 (two are 0 = a special two-stage workflow), 28-40 steps,
  DPM++ 2M/3M SDE. Sex examples are sentence + tags, e.g. "photo of a couple having sex on bed, 1girl, 1boy, doggystyle, 4k, highres,".
- No `CLIPSetLastLayer` node and no clip-skip value in any LUSTIFY example read.

---

## (d) Community - other places
- Reddit: could not be read (see top). Nothing from Reddit is in this report.
- Hugging Face copies (John6666/big-lust-v16-sdxl, John6666/big-asp-v2-sdxl) only repeat the Civitai text.
- All community comments found are listed under (a), (b) and (c) above.

---

## (e) Differences between the makers' advice and the current settings (facts only)

| Setting | Current | bigLust maker's v1.6 examples | bigASP v2 maker | LUSTIFY maker |
|---|---|---|---|---|
| Sampler | dpmpp_2m_sde | dpmpp_2m_sde (pass 1) | DPM++ 2M SDE or 3M SDE | DPM++ 2M/3M SDE in examples |
| Scheduler | sgm_uniform | sgm_uniform (v1.6); simple (v1.5, v1.0) | Karras or Exponential; "Normal ... garbage" | karras in examples |
| Steps | 50 | 50 | 40 | 30 (v1/v4 examples) |
| CFG | 7.0 | 7.0 | "2.0 or 3.0" (examples 2-5) | 4.5 in the cowgirl example; 3.5-6.5 overall |
| Clip skip | none set (ComfyUI default) | CLIPSetLastLayer -2 | no node in examples | "leave ... at -2 or ... don't touch it" |
| Score tags | none | 4/10 start with `(score_9,score_8_up,score_7_up:0.5)` or `:0.35`; 8/10 negative `score_1,score_2,score_3` | "highly recommend" a score tag at the very start; negative score_1-3 | "score_9" in most v1 examples |
| PAG | not listed | PAG 3.5, only on pass 2 | recommended; lower CFG with it | - |
| Second pass | not listed | yes: 1.3x enlarge, 12 steps, denoise 0.4, deis/karras | - | - |
| Size | 1216x832 (wide) | 832x1216 (tall) in all 10 | both 832x1216 and 1216x832 are the two biggest trained sizes | 896x1152 in the cowgirl example |
| Batch | 4 | 1 | - | - |
| Prompt style | mixed tags + phrases | short tag lists | 90% of training prompts were sentences | tags and/or sentences |
| Pose words | "sex cowgirl style", "cowgirl position, girl on top" | no position examples | "cowgirl style" not in the phrase list; "straddling" 91,183 tags / 29,468 phrases; "cowgirl_position" 19,471 tags | "girl on top, riding penis, cowgirl position" in a v1 example |
| `photo (medium)` brackets | (not in current prompt) | written unescaped | write `photo \(medium\)` in ComfyUI | - |

Notes that go with the table:
1. **Clip skip is NOT a real difference in ComfyUI** (CODE). `app_cabinet/comfyui/comfy/sdxl_clip.py`: SDXL's CLIP-L is built
   with `layer="hidden", layer_idx=-2`, and CLIP-G with `layer="penultimate"`, which becomes `layer_idx=-2`. The
   `CLIPSetLastLayer` node (`nodes.py`, `clip.clip_layer(stop_at_clip_layer)`) sets that same `layer` option, so -2 picks
   the same layer that is already the default. The bigLust maker's -2 node and "no node" read the prompt the same way.
2. Score tags: bigASP's maker says they are optional in v2 but "highly recommend[ed]". The one user test found
   (bigASP v1, foxfarmer) says score tags changed quality, not prompt following. No source tested them on poses.
3. CFG: the three makers disagree - bigLust's examples 7, bigASP's 2-3, LUSTIFY's examples about 4.5. No source says
   which one helps pose words.
4. Scheduler: bigASP's maker warns only about "normal". No source says anything about sgm_uniform for bigASP or LUSTIFY.
   The bigLust maker himself used sgm_uniform in all v1.6 examples.
5. The second pass with PAG (bigLust maker) starts from the finished first picture at denoise 0.4.
   INFERENCE: it cannot change the pose made in pass 1; it is a detail/repair pass.

---

## (f) What no source covered
- How to get a specific sex position (cowgirl / girl on top) reliably on bigLust or bigASP v2. Only complaints
  that positions are unreliable (bigASP community) and LUSTIFY's maker pointing to a Pony/Illustrious-first workflow.
- Whether "sex cowgirl style" is understood. It is not in bigASP's phrase list; nobody tested it.
- Whether a person LoRA (here at total strength 1.0-1.2) weakens pose following. No source on any of the three pages.
- Whether fixed-seed noise overriding the pose is a known bigLust/bigASP behaviour. No source mentions it.
- Whether a 4-picture batch changes anything. No source.
- Whether the long negative prompt ("solo, ... close-up, cowboy shot, upper body, portrait, ...") helps or hurts poses. No source.
- Whether wide 1216x832 vs tall 832x1216 matters for this pose. bigASP trained both sizes in similar numbers; no source tested poses.
- Which text encoder bigLust v1.6 actually contains. The maker did not say; only community claims for v1.0 and v1.7.
- Reddit (could not be reached).
- LUSTIFY's older long description (removed from the page; only referred to in a 2024 reply).
