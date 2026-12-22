# 2026-11-20 - full record (REPO_comfyUI, session "comfy"), in painful detail

Written on 2026-11-23 at the user's request ("Please log all painful detail in logs EXISTING LOGS according the note
date. If no log exists for that date, then create one."). No day log existed for this date. Continues
`session_2026-11-19_full_record.md`; continued in `session_2026-11-21_full_record.md`.

Every time is the PC's local time (Pacific, UTC-8), read from this session's own record
(`C:\Users\jespe\.claude\projects\F--Apps-freedom-system-REPO-comfyUI\72cfada4-41ff-4537-8b4b-0ee3e39b1f2c.jsonl`) and the
run logs. User quotes are copied exactly, spelling included. Messages from the other Claude session ("ddlc-redux" /
"ddlc", in `F:\Apps\freedom_system\REPO_ddlc`) are a teammate's, not the user's. Topic records with the same work in
shorter form: `logs\ddlc_grain_fix_2026-11-19\RECORD.md` (with `run.log`) and
`logs\ddlc_fashion_feeling_photos_2026-11-19\RECORD.md` (with `run.log`). Questions: `logs\open_questions.md`.

Topic: the DDLC club members' photos (adult college students; never "girls"). Grain = DDLC's
`REPO_ddlc\tools\measure_photo_grain.py` number; limits Sayori 5.44, Natsuki 4.57, Yuri 4.78, Monika 5.05.

## 1. The grain cause and the cleaning pass (00:00-00:33)

- The four-photo preview (one per woman, the grainiest from DDLC's list) ran slower than expected: the command passed
  its 10-minute limit at 00:01 and was moved to the background (bs22mk3y0). 16.0 GB of memory free, the graphics card at
  10,416 MiB and 88% busy, so it was just slow, not stuck.
- Preview passes, all seed 42 (from `run.log`):
  - first pass: monika/despair 8.23 -> 3.97, yuri/disappointed 6.42 -> 3.78, sayori/desperate 8.02 -> 4.89,
    natsuki/noted 6.91 -> 3.57;
  - the colour-reference wording was changed (`<image2>` used only for hair colour and skin finish, not pose,
    expression or framing) and the pass repeated: sayori 5.28, natsuki 3.72, monika 4.36, then 4.18;
  - a comparison at guidance (cfg) 1 at 1,328: monika/despair 6.01, NOT CLEANED (over her limit); natsuki/noted refused
    (her outline ends at row 955 of 960: legs show). Kept as `despair_cfg1.png` / `noted_cfg1.png` beside the
    `_cfg2.5` files in `preview\uniform\<woman>\`.
- THE CAUSE (sent to DDLC 00:32): the uniform feeling batch made each new pose at 960 x 960, below Qwen-Image 2.1's
  working size of about 1,328, with cfg 1, which also turns the "don't want" words off. Tests on monika/despair seed 42
  (`grain_cause_test.py`): saved 8.23; remade the same way 8.73; cache off 8.73; 40 steps 9.05; soft-skin words 8.57;
  cfg 2.5 with "not grainy" don't-want words 4.06; made at 1,328 then shrunk 4.07.
- What did NOT work: gentle filters (non-local means, bilateral) reach only 6.0 before smearing (`clean_test.py`); a
  partial repaint keeps the grain (denoise 0.3-0.6: 8.0-7.6, `clean_pass_test.py`); a full repaint with the photo alone
  lets the hair colour drift (Yuri's purple went grey-lavender); her calm sad photo as colour reference calmed the
  expressions (Sayori's cry, Natsuki's grin lost); example words ("an open mouth stays open") turned Monika's sad face
  into a shout.
- THE FIX, `workflow_tools\ddlc_grain_clean.py`: a full repaint at 1,328, cfg 2.5, a not-grainy negative. `<image1>` =
  the grainy photo ("keep this photo exactly the same"); `<image2>` = her original uniform photo of the same mood, for
  hair colour and skin finish only. Then BiRefNet, eyes placed to the same spot, edge clean, the measure. Each original
  copied first to `logs\ddlc_grain_fix_2026-11-19\originals\<set>\<woman>\<word>.png`; a photo that misses its limit is
  left as it was and logged NOT CLEANED. About 3 minutes a photo.
- Previews sent (sheet `preview_sheet.png`): monika/despair 8.23 -> 4.18, yuri/disappointed 6.42 -> 3.89,
  sayori/desperate 8.02 -> 5.32, natsuki/noted 6.91 -> 3.72. Same pose, hands, framing, expression and hair colour; one
  loss: Monika's faint tear streaks mostly gone. Estimate: 165 photos about 8 hours. Natsuki's fashion specks: the edge
  clean only recolours and pulls in the edge 1 px, so it does not remove detached specks.
- DDLC (00:33): approved cleaning all 165; fashion run stays paused. Conditions: (1) for crying-type words add "keep the
  tear streaks on her cheeks" and check tears by eye; a photo that loses tears or weakens is logged EXPRESSION WEAKENED
  and keeps its original; (2) per-group lists (cleaned / not cleaned / weakened) and sheet paths; (3) make the two new
  photos first; (4) no speck removal for Natsuki's fashion photos for now; (5) never recreate the 25 removed names.

## 2. The fix built into the generator; the two new photos (00:33-00:47)

- The grain fix went into the feeling-photo generator itself (`ddlc_feeling_photos.py`): 1,328 working size, cfg 2.5
  with don't-want words, the nearest-mood fallback, the turned-away view, and the two new words. The nearest-mood lookup
  existed three times; the copies in the fashion and clean-up scripts were merged into the generator's one. The clean-up
  script shares the generator's settings and adds DDLC's tear wording.
- 00:39: `--place-again` also saved from the raw picture without the edge clean; fixed.
- New photos (sent 00:46): `natsuki\averted_insecure.png` grain 3.10 (start photo relaxed__embarrassed; eyes down and
  away, head lowered and turned, pink cheeks, small unsure mouth, shoulders in, a hand holding her other arm) and
  `monika\curious.png` grain 3.77 (seed 1234 of 3; head tilted, small smile, green eyes, finger at her chin, both bow
  loops showing; the other two seeds hid the left loop; the first try, from relaxed__glad whose eyes are closed, had
  BROWN eyes, so her start photo became relaxed__happy). Sheets `new_two.png`, `monika_curious_tries.png`.
- DDLC (00:47): both accepted (Natsuki 3.10, Monika 3.77; the game's list already points at them: 38 lines for Monika
  curious, 5 for Natsuki averted). Note: `new_two.png` still showed the old brown-eyed Monika try; the placed file is the
  green-eyed one.

## 3. The clean-up, group by group (00:46-07:19)

- 00:46: refreshed DDLC's too-grainy list with its own tool. 00:48: a photo that fails never gets a backup, so the
  "not yet tried" check would retry it forever; switched that check to the run log.
- SAYORI (32 on the list), chunks of 3 from 00:48. 01:18: the first nine checked by eye; tears kept on anguished, broken,
  despair. 02:27: the log showed 30 cleaned of 32; found the two not reached. Report 02:34:
  - CLEANED 29: affirming 7.32->4.29, alert 7.50->4.75, anguished 6.52->5.09, anxious 6.63->5.06, apologetic 7.84->4.94,
    ashamed 6.48->3.88, aware 7.67->4.18, broken 6.30->4.54, despair 6.32->5.03, desperate 8.02->5.32, disappointed
    6.54->4.73, doubtful 6.91->4.41, existential 5.59->4.50, fury 5.92->4.47, hollow 5.61->4.22, hopeless 6.13->4.32,
    lonely 5.49->4.06, matter-of-fact 7.83->4.24, painful 7.63->4.54, panicked 7.65->4.46, pure 7.33->4.54, regret
    5.53->4.16, selfless 5.50->4.12, soothing 7.51->4.63, wearied 5.84->4.22, weariness 5.83->3.82, weary 5.47->3.89,
    weight 5.85->4.40, wounded 7.69->4.55.
  - EXPRESSION WEAKENED 3 (originals put back): devastated (strained trembling smile through tears became plain sad),
    relaxed (wink became two open eyes), tired (open-mouthed yawn became parted lips). NOT CLEANED: none.
  - Sheets `check_sayori_1.png`, `_2.png`, `_3.png`.
  - DDLC (02:36): accepted; 60 of 63 extras under 5.44, the 3 over are the 3 put back. Retry them after all four groups
    with the lost expression named, up to 3 seeds.
- NATSUKI (20). 02:45: a chunk of 3 ran just over 10 minutes because the first photo reloaded the model; said I would
  use chunks of 2, then ran 3 by mistake (02:55) and it ran long again; each photo about 4 minutes instead of 3. 03:43:
  19 of 20 done; "noted" done by name because of an old test line in the run log. 03:47: the "victorious" close-up
  missed her face (her raised fist threw the crop off); checked up close. Report 03:48:
  - CLEANED 16: brisk 6.44->4.00, condescending 4.61->3.62, deflated 4.66->3.49, deflecting 4.57->3.51, enthusiastic
    4.59->3.62, fiery 4.64->3.40, noted 6.91->3.72, patronizing 6.71->3.64, practical 6.70->3.43, relieved 4.96->3.81,
    repulsive 4.70->3.41, scathing 6.85->3.63, threatening 4.60->3.24, triumphant 6.57->4.10, victorious 6.29->4.09,
    vindicated 4.66->3.52.
  - EXPRESSION WEAKENED 4: despair (tear streaks ADDED that her original lacks: my tear wording went by the word, not the
    photo), accepting, encouraging, matter-of-fact (winks became open eyes). Change: tear wording only where the
    original really has tears; the Yuri and Monika lists checked: only monika/despair qualifies, and it has tears.
  - Sheets `check_natsuki_1.png`, `_2.png`, `zoom_natsuki.png`.
  - DDLC (03:49): accepted; 75 of 79 under 4.57. Scathing a little softer than the original's glare but still scornful,
    kept. Name winks and closed eyes when the original has them.
- YURI (60), from 03:59. 04:41: "burden" refused once (legs showed), the next try passed. 05:20: eye check of the first
  24; "euphoric" given the same big open-mouthed-smile wording as "elated". 05:58: chunks of 3 ran past 10 minutes, so
  chunks of 2. 06:35: 46 of 60. Finished before 07:14: 57 cleaned, 3 EXPRESSION WEAKENED (anticlimactic, ecstatic,
  elated).

## 4. "Exactly the same": the face-keep step (07:14-07:31)

- DDLC (07:14), a new requirement from the user: eyes, mouth, nose and expression must stay exactly the original's;
  "close" is not enough (Natsuki's scathing came out softer). Pause Yuri; paste the original's features after the
  repaint; check face points (reject over about 1-2 px, log FEATURES CHANGED); redo the 45 already cleaned; a 4-photo
  test sheet first. Yuri had already finished, so nothing needed pausing.
- BUILT `workflow_tools\ddlc_face_keep.py`: InsightFace 106 points (buffalo_l 2d106det; outline 0-32, eyes 33-42 /
  87-96, brows 43-51 / 97-105, mouth 52-71, nose 72-86). The cleaned face had moved 2-9 px (scathing mouth 6.6;
  desperate 6-9 everywhere), so a straight paste would double features: the cleaned photo is first bent (thin-plate warp
  through the 106 points, held by a ring of still points outside the face) onto the original's points, then the
  original's eye + brow, nose and mouth pixels are pasted through soft masks; her see-through outline stays the cleaned
  one's; a mild non-local-means denoise on the patches only if over the limit (3, 5, 7); a point check (eye and mouth
  openness, mouth width, brow heights, nose x/y, mouth centre; over 2 px = FEATURES CHANGED, original kept).
- Test (sheet `features\keep_test_sheet.png`, files `features\test\<woman>\<word>.png`; original / cleaned / kept):
  natsuki/scathing 6.85 / 3.63 / 3.77 (worst right brow 0.70 px); sayori/desperate 8.02 / 5.32 / 5.43 (mouth width
  0.72 px); natsuki/noted 6.91 / 3.72 / 3.85 (left brow 0.52 px); yuri/bright 8.16 / 3.92 / 4.07 (left brow 0.52 px).
  By eye: glare and frown lines back, the cry exact, no seams. Trade-off told to DDLC: the original's rougher skin
  returns inside the patches. Counts: 29 Sayori, 16 Natsuki, 57 Yuri would get the step.
- DDLC (07:20): accepted; keep the features pixel-exact, denoise only when over the limit. Order: the 45, Yuri's 57,
  Monika's 50 with the step built in, then the retries with the face-keep alone first.
- THE USER (07:20), to this session: "Make sure the eye, mouth, expression, nose remain exactly the same." and "What
  caused the grain in those photos". Answered the cause in plain words (960 px below the ~1,328 working size, and
  guidance 1, at which the model also ignores the "don't want" list; same-seed remakes repeat it; either change removes
  it). Tightened the step: (1) NO patch denoise at all; a photo that cannot stay under the limit with untouched features
  keeps its original; (2) a fifth patch for the frown lines between the brows and over the nose bridge; (3) a
  pixel-identity check: every pixel at the heart of every patch equals the original's. The first run of that check
  caught tiny rounding differences in the soft blend; fixed, the patch hearts are 100% the original's.
- Results (sent 07:29; per photo in `run.log`, FEATURES KEPT / KEEP FAILED lines; measured point differences on passes
  0.2-1.7 px, the finder's own wobble since the pixels are identical):
  - Sayori 27 kept; failed: desperate (grain 5.45 / 5.44), ashamed (mouth centre 2.7 px; her hands cover her mouth).
  - Natsuki 13 kept; failed: brisk (brow 2.7 px), threatening (2.4 px), triumphant (2.0 px).
  - Yuri 51 kept; failed, just over 4.78 with the original features: cackling 4.81, dawning 4.86, empathetic 4.87,
    prudent 4.84, revealing 4.86, sympathetic 4.86.
  - Sheets `features\kept_sayori_1.png`, `_2.png`, `kept_natsuki_1.png`, `kept_yuri_1.png`, `_2.png`, `_3.png`,
    `features\seam_zoom.png` (difference map, black = identical). Noted: lighter cheek blush on some (yuri reluctant,
    awkward, daring); cheeks were not patched because a cheek patch brings the grain back.
- DDLC (07:31): accepted; blush counts as expression: copy the cheek COLOUR only (result = cleaned + blur(original) -
  blur(cleaned) in a cheek mask, blur 8-12 px, tint difference under about 3 levels). DDLC (07:35): the details of the
  Natsuki left-of-head example for the later scan (`ddlc_assets_uniform\natsuki\explain__pouting.png` fixed, original in
  `REPO_ddlc\work\photo_edits_originals\uniform_natsuki\`; the viewer's-left hair edge pulled in by up to 7 px over rows
  250-440, widest at 340, fading toward the face; edge from x 390-405 to 395-405; only the hair outline may move).

## 5. Column 5 against column 6: Q177 (07:39-07:43)

- DDLC (07:39) passed on the user's "column 5" instruction about `keep_test_sheet.png` and read it as: column 5 (the
  cleaned repaint, before the paste) is the look reference; expressions stay the original's; paste original pixels only
  where a part was lost.
- That clashed with what the user told THIS session at 07:20. Paused everything and recorded it as Q177 in
  `open_questions.md` (options: exact features = column 6 / the smooth look = column 5 / a middle way / something else).
  Told DDLC (07:40); DDLC agreed it is the user's call and withdrew its middle way. The one Monika chunk already running
  (2 photos) finished: "astonished" cleaned, "ashamed" failed the feature check and kept its original.
- CORRECTION in the 07:42 reply: earlier replies (since 2026-11-19 22:31) said 12 questions were open; that was wrong
  (a flaw in how the file was searched). Recounted: 5.
- THE USER (07:42): "Once everything is done, including the additional fashion, emotional images, then do a scan of all
  the characters in uniform and in fashion and look for any inconsistencies in the faces. One thing I would note for
  Natsuki is that many of her images for the left side of her head is slightly protruding. I gave an example already of
  that use that example that you fixed as a base for all the other left side head petitions for Natsuki don't ask me any
  questions." and "Here is a sample that you made in coffee UI there are six columns here the column the best
  represents. The women in this project is column 5:5 is the best version not column six not column four column five is
  the best version once everything is done with your cleaning for the consistency check use column five versions of
  this woman. These are the cleanest nicest version of these women column five all of the images when you do your
  consistency, scanned across uniform and fashion. This is after the fashion emotional images are done. Need to have
  called them fives version."
- Recorded as Q177 answered: option 2, column 5, the smooth look; no pasted original pixels in any final photo; no
  cheek-blush tint step. Plan sent to DDLC (07:43): (1) restore column 5 for every face-kept or keep-failed photo;
  (2) Monika's remaining photos column-5 style; (3) the EXPRESSION WEAKENED retries, still no paste, the lost expression
  named; (4) all fashion feeling photos redone from the cleaned sources with the grain fix in the fashion generator;
  (5) the user's consistency scan against the column-5 set (natsuki scathing, sayori desperate, natsuki noted, yuri
  bright) and Natsuki's left-of-head fix. DDLC (07:43): agreed; report any column-5 rebuild over its limit.

## 6. Column 5 restored, and Monika's group (07:46-10:53)

- 07:46: the paste step taken out of `ddlc_grain_clean.py` (the method kept as a record in
  `logs\ddlc_grain_fix_2026-11-19\features\ddlc_face_keep.py`); the clean-up loads without errors.
- STEP 1: 103 photos rebuilt from their kept raw pictures with the same seed, placement and edge clean, so byte-for-byte
  column 5. Proof: 102 measure exactly the grain logged when first cleaned; monika/astonished differs only because its
  logged 4.46 was after the paste (column 5: 4.25). None over its limit. Lines COLUMN 5 RESTORED in `run.log`.
- STEP 2, MONIKA (50). 08:21: "despair" skipped by the same old test line as Natsuki's "noted"; done by name at the end.
  09:58: 33 of 50. 10:41: 48 of 50; ashamed and despair by name. Report 10:49 (a cut-off closing brace in the list
  fixed first): CLEANED 43 (ashamed 4.12, astonished 4.25, bitter 4.10, bittersweet 3.65, burden 4.38, confused 3.93,
  despair 4.27 with tears kept, disappointed 4.14, dismissal 3.75, duty 4.08, electric 3.88, empty 4.17, euphoric 3.80,
  evasive 3.75, exasperated 3.78, final 3.74, flabbergasted 3.88, flat 4.36, grateful 4.01, hollow 3.68, humble 3.74,
  mischievous 3.74, obsessive 3.90, pity 4.25, placid 3.66, plea 3.90, pleading 3.65, protective 4.65, refreshing 3.94,
  resentful 3.49, rigid 3.92, sly 3.57, snarky 4.18, speculative 4.15, suspicious 3.49, sympathetic 4.10, tentative
  4.04, unsettled 3.80, urgent 4.35, vulnerable 3.74, warning 4.33, worry 4.37, yearning 4.14). EXPRESSION WEAKENED 7:
  crazed (manic stare and grin went mild), repulsed (bared-teeth grimace went plain), focused (frown went neutral),
  calculated and ominous (half-lowered knowing eyes became winks: my "half-lowered" wording was read as a wink),
  catching (closed eyes became a wink), twisted (unsettling grin became a gentle closed-eye smile). Sheets
  `check_monika_1.png`, `_2.png`, `_3.png`.
- DDLC (10:50): 4 more where the eyes changed: ashamed, humble, sly, snarky; originals put back; name the exact eye state
  and add "not winking" to the negative; 21 retries in all. For the scan: Monika's eyes are BROWN on astonished,
  obsessive, plea and pleading, before and after cleaning; check eye colour for every woman. DDLC (10:53): its grain
  re-measure matches (Sayori 60 / 3, Natsuki 75 / 4, Yuri 69 / 3, Monika 49 / 7 ok / over).

## 7. The retries (10:56-13:05)

- Each retry starts from the backed-up original, never from a cleaned file in place (a fix made along the way).
  Seeds 42 / 7 / 1234, column-5 style, the lost expression named, kept only if it survives by eye. A small reusable
  original-next-to-retry sheet script was written at 11:18.
- 11:12: sayori/devastated failed on all three seeds (plain crying, no strained smile). 11:26: sayori/tired seed 7 kept
  (sleepy half-closed eyes, small open mouth, fist at her eye), after the first wording "mouth wide open" overdid it into
  a huge yawn. 12:08: Monika's grimace, focused frown, and the half-lowered eyes on calculated and ominous worked.
  12:30: monika/twisted failed on all three (friendly grins).
- Report 12:39: RETRY KEPT 19: sayori relaxed (seed 42), tired (7); natsuki despair (no tears added), accepting (both
  eyes closed; my earlier "wink" note for it was wrong), encouraging, matter-of-fact; yuri anticlimactic, ecstatic,
  elated; monika crazed, repulsed, focused, calculated, ominous, catching, humble, snarky, ashamed, sly. RETRY FAILED 2,
  originals stay: sayori/devastated, monika/twisted. DDLC's tool then listed only those two over the limit. Sheets
  `retry_sayori_1.png`, `retry_2.png` ... `retry_7.png`.
- DDLC (12:45): monika/ashamed became a wink; redo it with "narrowed, half-open squinting eye, still open" and "wink",
  "one eye closed" in the negative. Sheets `retry_2.png` (tired) and `retry_3.png` (accepting) were stale. Monika's eyes
  also look brown/hazel on calculated, ominous, sly, ashamed, crazed (their originals too).
- 13:05: ashamed seed 1234 kept (open squint, sideways glance, grin; seeds 42 and 7 still winked; sheet
  `retry_monika_ashamed.png`); the two stale sheets remade from the files in place. CORRECTION at 13:35: ashamed in place
  measures 4.90, not the 4.56 I wrote (4.56 was the seed-7 try).

## 8. The Fashion Club run, redone from clean sources (12:39-23:59)

- 12:39: the 69 fashion photos made from grainy sources moved to
  `logs\ddlc_fashion_feeling_photos_2026-11-19\made_from_grainy_sources\` as a record. Sayori's folder held 57 that
  morning, not 63; I asked DDLC whether it removed six. DDLC (13:31): not it; they were the last six alphabetically
  (wearied, weariness, weary, weight, weighty, wounded), never made because the first run was paused at 53 of 268.
- The grain fix built into the fashion generator (1,328, cfg 2.5, not-grainy negative). Trial (sheet `trial_fixed.png`):
  sayori/desperate 3.11, natsuki/scathing 3.84, yuri/bright 2.11, monika/crazed 4.25; same face, expression, hands and
  pose; right outfit; no rim. DDLC (13:31): all 4 ok. The full run makes one photo per uniform feeling file: 270 (the
  268 + averted_insecure + curious). About 3 minutes a photo, about 13 hours.
- 13:18-13:35: photos took 3.5-4.7 minutes. Checked memory and the graphics card; the "other Python programs" on the card
  were two Windows-MCP servers and ComfyUI itself, nothing competing. Photos then ran 184-208 s.
- DDLC (13:31), eye colour: its new `REPO_ddlc\tools\measure_eye_colour.py` (pupil found, coloured ring measured in Lab
  against her own colour; it cannot tell closed from half-open eyes, so every flag was checked by eye). Confirmed wrong
  in uniform extras: Monika 15 (ashamed, astonished, calculated, coy, crazed, eerie, evasive, fascinated, mischievous,
  obsessive, ominous, plea, pleading, sly, speculative; twisted's pale stare left alone), Sayori 6 (awe, daring, dazed,
  desperate, hollow, mocking), Natsuki 18 (apologetic, averted_insecure, condescending, dazed, deflecting, desperate,
  direct, gruff, guilty, matter-of-fact, mocking, nostalgic, noted, perfunctory, practical, pragmatic, reserved,
  tentative), Yuri 10 (absorbed, anticlimactic, awe, daring, dazed, expectant, mocking, nostalgic, resolved, teasing).
  Suggested fix: shift only the iris's a/b to her own colour (Monika a -8 b +11.5, Sayori a -6 b -15, Natsuki a +23
  b +2, Yuri a +21 b -15), lightness kept, after the fashion run, on both versions. Agreed (13:35).
- SAYORI fashion: 15:14 33 of 63, 16:05 45, 16:56 57, 17:14 all 63. POSE DRIFT found: where her hands are behind her
  back, on her hip or against her body, several tries copied the outfit photo's arms-out stance. Measured as fashion
  outline pixels more than 12 px outside the uniform outline: distant 19,573, final 14,846, affirming 12,137, reflective
  10,350, daring 8,064, inquisitive 5,006, matter-of-fact 4,312, wounded 4,196, detached 3,911 (the rest under 2,400 =
  hair or jeans width). Built: wording for Sayori and Monika (arms NOT held out as in `<image2>`; a hand behind the
  back / on the hip / against the body stays there) and a refusal over 4,000 px. The 9 remade (17:35: distant refused
  twice for moved arms, passed on seed 1234; final on seed 7). Report 18:14: all 63, grain 2.1-3.84 under 5.44; sheets
  `full_sayori_1.png` ... `_3.png`, `sayori_pose_remakes.png`; her fashion awe, daring, dazed, desperate, hollow and
  mocking carry the brown eyes of their sources.
- DDLC (18:18): grain all under 5.44, range 2.51-3.84 ("2.1" was my slip: Yuri's trial number); 61 of 63 poses pass;
  distant and final wrong the other way (hands hidden behind the back) because the outline check cannot see a hand
  moving inside the outline; suggested a pose-point detector.
- 18:36-18:41: BUILT the wrist check in place of the outline check: DWPose body points (comfyui_controlnet_aux
  DWPreprocessor, run through ComfyUI); a try is refused if an elbow or wrist moves more than 50 px from the uniform
  photo's, or a wrist is visible in one and hidden in the other. Tested: sayori distant / final and natsuki abandoned
  refused; natsuki accepting passed (every joint within 22 px; the old outline check had wrongly refused it for the
  boxier jacket). Audit of everything made: Natsuki 2 / 2 pass; Sayori 6 flagged: detached (right wrist 70 px), distant
  (wrist hidden / shown), final (77 px), reflective (50 px), weary (76 px), wounded (65 px); all 6 to be remade at the end.
- NATSUKI fashion run from 18:41 in the background, watched so the session did not go idle (idle is when the low-memory
  stop kills background runs). 21:37: 27 of 78, every kept photo passed the arm check.
- DDLC (23:36): 6 of her first 45 over 4.57, though their uniform sources are under: anxious 4.43 -> 4.72, desperate
  4.21 -> 4.91, enthusiastic 3.62 -> 4.75, fiery 3.40 -> 4.96, hopeful 4.35 -> 4.83, loathing 4.51 -> 4.59; the
  generator had no grain refusal. hollow and masking were NOT MADE (every seed refused by the pose check; masking missed
  by 4-5 px, right elbow 54 / 55 against 50).

## 9. The user's late messages, --cache-none, and the grain refusal (23:29-23:50)

- THE USER (23:29), several messages at once: "2"; "Just an addendum to the consistency scan that we were talking about
  scanning all photos for consistency, especially for Natsuki and Saori look for consistencies and head shaped as well
  again I've already given it specific instructions about Suki's head stripe protruding just a little bit within an
  example that I've given earlier last night, but check forehead shaped consistency as well"; "But remember the most
  important parts about this image is one is that column five look plus they already existing expressions and facial
  expressions and the eyes in the mouth and the nose of these characters that you've already created that must stay.
  We're just giving it a smoother look, but the smooth look and expressions are the most important part of the
  project."; "Lets remove cache none and restart. We had cache none for the mobile app"; "Since we're fixing the eyes of
  the fashion version, let's also fix the eyes colors on the uniform versions as well". Two tool calls were interrupted
  by the user (23:29, 23:30). The user named this session "comfy" (23:31). 23:32: "permanently remove --cach-none from
  startup when you have a moment".
- Done: ComfyUI restarted without `--cache-none` (it now keeps models loaded between jobs), and the setting removed for
  good from `REPO_comfyUI\start_comfyui.py` (the file `start_comfyui.bat` runs), with the user's words in a comment. The
  kobold launcher (`REPO_koboldccp_sst_tts_media\launcher.py`) adds it too, only while its GPU auto-swap or Video Mode is
  on; it is another repo, so it was left alone and asked as Q178. Noted to the user: this repo's CLAUDE.md says the start
  file should match the launcher; CLAUDE.md was not edited.
- 23:33: the Natsuki run restarted where it stopped. 23:38: adding the grain refusal by importing the clean-up script
  made a circular import (the clean-up already imports the fashion script); the fashion script now loads DDLC's
  `measure_photo_grain.py` directly. 23:39: the check reads the right limits; the run restarted with it. A try over her
  limit is refused and the next seed tried.
- Sent to DDLC (23:42): the grain refusal, the --cache-none change, the end-of-run remake list (sayori detached, distant,
  final, reflective, weary, wounded: pose; natsuki anxious, desperate, enthusiastic, fiery, hopeful, loathing: grain;
  natsuki hollow and masking: NOT MADE), and the user's notes for the scan (head and forehead shape, especially Natsuki
  and Sayori; the left-of-head fix; the eye-colour fix on BOTH uniform and fashion; the two priorities: the column-5 look
  and the existing expressions, eyes, mouth and nose).
- Reply to the user at 23:42 asked Q178 (should the kobold launcher also stop adding --cache-none?). THE USER (23:50):
  "2". Recorded: the launcher stays as it is.
