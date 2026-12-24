# Claude's open questions - REPO_comfyUI

Topic: the fashion nude set. Subtopic: the hair step (2c, step 2 part c) and the non-AI hair capture.

**Q306. What must the paint do with the captured hair?** - Status: ANSWERED 2026-12-22 by the user, option 5 with their own text: build the pipeline quoted below, inside 2c, none of it AI - seeds (crown clusters + head-side masses), sure background (outline, clothes mask, face skin, clip boxes), low-resolution grabCut in mask mode, K-means k=3 cleanup with brightness and colour-band thresholds, connectivity to the crown + strand-orientation rule, area and hole cleanup, guided-filter matte, then the shape answers, the card outline and the render control layer, with the user outline as the score; and test first whether the small cut holds her thin strands and whether the clips drag the cut.
What it is about: 2c (step 2, part c, the step that reads her hair and records it) will capture her hair as a soft mask (a see-through black-and-white picture of the hair). The painting job (the set of instructions for one picture; the paint is the picture-making run) already has a mask slot and an "inpaint image" slot (a picture the paint works into), used today only by the feet pass (the closing pass that paints her feet). The question is whether the hair mask is handed to the paint at all, and if so how.
What is known: without the mask the painter (the picture-making program) turns her thrown, open hair into a flat curtain (seen in every try so far). The captured mask can be handed as a second masked control layer (a guiding layer for one area), or used by a hair-focused pass (one extra round on the hair only), or only compared against the result (a new check) without steering it.
Why it matters: it decides what "working hair" means for this set, the shape of the 4a job (step 4, part a, the painting step), and whether a new check is written.
Options:
1. Hand the mask to the paint as a masked control layer, and leave the checks as they are — the paint follows the captured spread.
2. Hand the mask as a masked control layer and add a check that compares the painted hair with the captured mask, so a collapsed curtain fails.
3. Use a separate hair pass on the hair band only (its own strength and window), no mask to the first pass.
4. Only record and compare (a check), steer nothing.

**Q307. Who draws the outline the capture is judged against?** - Status: DELETED BY OVERRIDE 2026-12-22 (the user wrote "override delete q307"); it left the ledger and its place went to Q308.
What it is about: the user drew a red outline round yuri's hair (yuri is the character in this picture) as the true answer, and the capture should be scored against it (overlap and edge distance). Later characters need the same.
What is known: the user will not draw one for every character by hand for ever, and an algorithm scored only against itself proves nothing.
Why it matters: it decides whether the capture has a measurable target, and who keeps producing targets.
Options:
1. The user's outline is the benchmark for yuri now, and each new character gets one hand outline before her hair step is trusted.
2. Only yuri is benchmarked by hand; later characters are judged by eye.
3. No hand outlines; the capture is judged by the checks that already exist.
4. The user marks once per character only if the capture fails by eye.

**Q308. Do the two hair clips belong inside the hair mask?** - Status: DELETED BY OVERRIDE 2026-12-22 (the user wrote "Override delete q308. The priority is her hair.").
What it is about: two small clips sit in her fringe, one on each side (step 2h records one seen, one not). The capture seeds itself from her hair colour, so the clips' own dark colour sits inside the hair region.
What is known: the clips are metal, not hair, but at paint time they must stay visible in the hair.
Why it matters: it changes the mask, the strand count, the hair-over-face share and what the paint is told.
Options:
1. Clips are left inside the hair mask (they are part of the hair mass).
2. Clips are cut out of the mask and carried by their own 2h answers.
3. Clips are cut out of the mask but listed as a hole the paint must not fill.

**Q309. Where is the hair captured from?** - Status: ANSWERED 2026-12-22 by the user, option 5 with their words: the hair comes FROM the FROM image and is added to the cards going forward in each succeeding step and finally in the stage 4 render - FROM only, no painted re-capture, and the manuals of every file, tool and process are read before the code is written.
What it is about: the capture reads the FROM picture (picture 1, the clothed picture the run starts from). After a paint, her hair exists again in the painted picture, at a different length and spread.
What is known: the words-only run never re-reads the FROM after 2c except by the checks.
Why it matters: it decides whether hair faults can ever be repaired in a later pass, and whether 2c's answers can be refreshed.
Options:
1. FROM only; hair is a reading of her own picture, never re-read.
2. Also allow a hair re-capture from a painted picture as a repair, with the FROM still the truth.
3. Re-capture from the painted picture whenever a hair check fails.

**Q310. Where do the per-character numbers live?** - Status: ANSWERED 2026-12-22 by the user, option 5 with their words again: no assuming, guessing or memory - review the manuals of every file, tool and process so the hair comes FROM the FROM image, onto every later card and into the stage 4 render; and the limits question is settled inside that work.
What it is about: the capture needs two or three thresholds (colour distance, brightness band, minimum area), and they differ by hair colour; the papers set them from her own labelled hair.
What is known: `user/default/` already holds per-character files (canvas sizes, checkpoint keywords, negative words).
Why it matters: it decides whether a threshold change for one character can break another.
Options:
1. One shared file with defaults, per-character overrides in `user/default/hair/`.
2. One file per character only, nothing shared.
3. Numbers fixed in the code, tuned on yuri, not per character.

**Q311. Is hair direction an answer or card-only?** - DELETED BY OVERRIDE 2026-12-24 (the user wrote "override. delete all open questions about hair"); it left the ledger and its place is not reused
What it is about: her hair does not hang as one sheet. It is thrown outward in separate masses (clumps), and each mass lies its
own way. The hair step 2j (step 2, part j, the step that finds her hair by measuring, with no learning program) already
measures each mass's way with the structure tensor (a tool that says which way lines run at a dot), and measures how steeply it
lies and how far its tips reach from her middle. Today that is spoken as one general sentence in the words and nothing more.
What is known: since route 1 was chosen, her own picture is the shape's carrier and the words only ride beside it. The 52-run
(2026-12-23) showed the two roads plainly: a start from her picture keeps her hair, and a start from nothing keeps her bare, and
the words alone were never the thing that carried her hair's shape. The words carry three hair sentences; a per-mass answer
would add one line per mass to the record and one sentence per mass to the words.
Why it matters: it decides whether the painter is told the separate clumps (which it keeps joining into a sheet) or only one
general direction - and whether every later card and record carries a line per clump.
Options:
1. Direction is a measured answer, per mass, carried and said in the words.
2. Direction is card-only, read by the eye.
3. Direction is said only for the masses nearest her face.

**Q312. At what resolution does the cut run?** - DELETED BY OVERRIDE 2026-12-24 (the user wrote "override. delete all open questions about hair"); it left the ledger and its place is not reused
What it is about: the paper runs its cut at 200 x 250 dots (pixels) for speed, then refines. Her thin thrown strands may vanish at that size.
What is known: the working size here is long side 1536 (the picture size the run works at).
Why it matters: it trades time against keeping her strands, and the matte can only recover what the cut keeps.
Options:
1. Run at the paper's small size, then matte at full size.
2. Run at half the working size.
3. Run at the working size and accept the time.

**Q313. Where is the soft hair mask stored?** - DELETED BY OVERRIDE 2026-12-24 (the user wrote "override. delete all open questions about hair"); it left the ledger and its place is not reused
What it is about: marks (dots, rings, lines) can carry an outline on cards but not a soft alpha (a see-through mask).
What is known: the cards carry marks; the record (the saved answer sheet) carries lines and marks; pictures live in the run folder.
Why it matters: it decides what a later step or the job can read, and where the file sits.
Options:
1. A PNG beside the step's card, named for the step and dated by the run folder, with its path in the step's record line.
2. In the harness models folder beside her points, like the masks there.
3. No file; the outline marks only and the mask rebuilt when needed.

**Q314. How does her hair's shape reach the paint - a reference picture, a structure guide, a LoRA, or something else?** - Status: ANSWERED 2026-12-23 by the user in their own words: "Route 1 is the clear winner." The whole hair OPEN work now runs through her own picture as the reference, and the forty-odd ways of carrying it are being tried in one batch; the notes after this line are history.
What it is about: the hair the paint made with words and a mask alone came out as one joined sheet, while her FROM hair is thrown apart in separate clumps. The paint can be given her own picture in ways the run does not use yet.
What is known: the manual-checked routes are a reference edit (Qwen's own picture slots, image1 to image3, all present), that reference plus the captured mask, a hair-detail LoRA for Qwen (real ones exist, the files are missing and the shelf only knows SDXL families), a lineart or scribble guide (the preprocessors are installed, the union has both modes), and a depth map (the tool is present, the harness's depth branch is unfed). IP-Adapter has no Qwen support here, so it would mean another painter.
Why it matters: it decides whether the shape arrives from a picture, from a drawn line, or only from words, and every later hair test is built on it.
Options:
1. The reference edit: the whole FROM handed as image 1, and the words say her hair as in image 1.
2. The reference edit over the captured mask, so only the hair area is repainted and the reference drives it.
3. A lineart of her hair, taken from the FROM, as the guide picture of the hair pass.
4. A hair-detail LoRA added to the words and the mask, downloaded first for Qwen 2.1 and licence-checked.
5. Anything you say instead.

**Q315. Where does her body's turning come from, once the toes are read?** - Status: ANSWERED 2026-12-24 by the user, option 5 with their words: "the toes substep must not dictate the body by itself", then refined the same day: "keep whatever rules were already in place before we carved out feet to 2e. Move those rules to 2e. So whatever rules and code were already setup for the feet, you must keep them and not alter them. The purpose of carving out is to properly POSE the feet to match the FROM image. That is all." So every foot rule that existed before the carve - the shoe-edge facing rule, the planted and crossed foot read, the ankle dots and the drawn foot stubs, and the feet clause built from the planted word - moves into the new 2e unchanged and is not altered; the toes are read only to pose the feet.

**Q316. Does a foot that is not showing join the drop steps?** - Status: ANSWERED 2026-12-24 by the user, with their words: "whatever rules you have for shoulder, wrist, elbow, hands; use for near toes, near heel, far toes, far heel"
What it is about: a drop is a body point taken off the map of her body points and replaced by a sentence in the words. Today's drops cover the far arm and the far eye and ear only. The new foot part can feed the same path for a foot answered hidden, unseen or not read.
What is known: the drop path already exists and is proved by the keep check (the check that proves each part hands everything on): the eyes and ears and the far arm each get a drop, a compensation sentence and an acknowledgement in stage 3.
Why it matters: it decides whether a foot out of view leaves the map bare and is spoken instead, or stays on the map as a dot in the wrong place.
Options:
1. Yes - a foot that is not showing drops like the eye and the arm, with its own compensation sentence.
2. No - feet always keep their dots, whatever their state.
3. Yes, but only the far foot; the near foot keeps its dots.
4. Anything you say instead.

**Q317. Does 2d keep its planted-foot word once the feet answer the ground?** - Status: ANSWERED 2026-12-24 by the user, with their words: "whatever rules and code were already setup for the feet, you must keep them and not alter them"
What it is about: 2d (step 2, part d, the body step) carries the fourth card row and record line 'planted foot' today, copied from the map reader's shoe rule. The new foot part will answer touching the ground or raised for each pair.
What is known: the planted foot also drives the feet clause of her pose (the sentence piece describing her feet) and the weight sentence in the words.
Why it matters: it decides whether the same fact is kept in two places or moves to its own part.
Options:
1. Yes - 2d keeps it as it is, and the new answers add to it.
2. No - the word moves out of 2d and the weight sentence is built from the new ground answers.
3. 2d keeps the row, but only as a copy that must agree with the new answers.
4. Anything you say instead.

**Q318. Is touching the ground or raised an answer of its own per foot pair, or a field on the heel and toes answers?** - Status: ANSWERED 2026-12-24 by the user, with their words: "The reason why Im keep the foot parts separate is because sometimes a toe can touch the ground while a heel is raise, like a fairy pose"
What it is about: the order asks the finder to decide, for each pair, whether it touches the ground or is raised.
What is known: every other fact in this run is an item with a state and a reason, and the card prints one row per item.
Why it matters: an own item per pair is four more rows on every later card; a field keeps the card shorter but is not a state.
Options:
1. An own answer per pair (near and far), carried and said like every other answer.
2. A field inside each heel and toes answer, printed on the card but not carried as its own line.
3. An own answer for the raised foot only, since a foot on the ground is the normal case.
4. Anything you say instead.

**Q319. How many toe dots does each foot get?** - Status: ANSWERED 2026-12-24 by the user, with their words: "Im asking you to set up posing. Use whatever is already established." So the finder's own three places per foot stand (big toe, small toe, heel - its numbering 17 to 22), a drawing is measured to the same three, and nothing new is invented for the map.
What it is about: the photo finder's own layout gives each foot a big toe, a small toe and a heel; the drawn foot has to be measured.
What is known: the layout's numbering is fixed (17 left big toe, 18 left small toe, 19 left heel, 20 right big toe, 21 right small toe, 22 right heel), and the map today draws one fixed stub per foot.
Why it matters: it sets what the map and the toe-direction line are measured from.
Options:
1. Two toe dots per foot (big toe and small toe) and one heel dot, matching the layout.
2. One toe dot per foot and one heel dot.
3. Two toe dots per foot but no heel dot in the map; the heel only as a direction source.
4. Anything you say instead.

**Q320. Is the feet pass band rebuilt onto the ankles inside this job?** - Status: ANSWERED 2026-12-24 by the user, with their words: "keep what ever rules are already established" - so the pass band stays the lowest 26% of her inside her outline, the sock band function is not rewritten, and the pass itself is untouched.
What it is about: the extra painting round over her feet uses a band that is a share of her height today (the lowest 26%). The new ankle and foot answers could place it.
What is known: the band already works, but it is not her feet when she sits, is cut off, or her feet are not at the bottom edge.
Why it matters: it decides whether the pass paints her feet or wherever the bottom quarter falls.
Options:
1. Yes - the band is cut from the ankles and foot dots inside this job.
2. Yes, but as a separate job afterwards.
3. No - the band stays a share of her height.
4. Anything you say instead.

**Q321. Is 'unseen' a word of its own, beside 'not seen' and 'not read'?** - Status: ANSWERED 2026-12-24 by the user, option 3: the three established words stay - a turned-away foot is "not seen", a cut-off foot is "not read", and the foot part speaks like every other part.
What it is about: the order lists hidden, unseen and not seen as the outcomes the finder must decide.
What is known: every other part of the run uses three words only: seen, hidden and not read; 'unseen' is in the must-not-be-painted set but never as an answer's state.
Why it matters: it decides whether the run gains a fourth state word everywhere or keeps three.
Options:
1. Keep three words: a foot out of view is 'not seen', a foot that cannot be taken is 'not read'.
2. Add 'unseen' as a fourth word for a foot turned away, and use it from now on.
3. Anything you say instead.
