# Session record 2026-11-09 (REPO_comfyUI)

The same Claude session as logs\session_2026-11-08_full_record.md (it ran past midnight); sections 1-32 of that file
cover 2026-11-08. Q135 was answered just after midnight and is recorded at the end of that file.

## 1. The WATCHER's pop-up box (Q135 = 4, Q136 = 1)

- The user, Q135: "4 Watcher should present a pop-up box with the error plus an explantion in elementary school language
  for adults with complete sentences. remember this needs to be self contained. The end user might not have AI."
  Plan shown as Q136; the user: "1" (go ahead).
- Backups: `_backups\watcher_popup_2026-11-09\checkpoint_prefix.js`; open_questions.md in `_backups\canvas_404_2026-11-08\`.
- New `custom_nodes\freedom_checkpoint_prefix\web\watcher_popup.js`: a box drawn in the page (not the browser's own pop-up,
  which freezes the page), red title "The WATCHER found a problem". For each problem: the WATCHER's exact sentence, then
  "What happened", "Why it matters", "What to do" - fixed text written in the file (30 explanations for the 7 checks: the
  model box, 7e/7h model words, the new-model words look-up, 9b, 8b, the LoRA bank, 7j, 7c/7d; plus a general one for a
  sentence the list does not know). No internet, no AI. Buttons: "Go to the box (STEP ..)" (centers the canvas on that box
  and closes the pop-up) and "Close". A problem must last 3 seconds before it pops up; it pops up once, and again only
  after it went away and came back, or after the page is loaded again. Problems with the same explanation share one entry
  (all their sentences listed). A problem fixed while the box is open is marked "fixed now".
- `checkpoint_prefix.js` showWatcher(): unchanged WATCHER line; also hands every PROBLEM part to the pop-up
  (window.__freedomWatcherPopup.report(kind, [{key, text}], box id)).
- Checks: node module syntax check of both files. Test ComfyUI at 8197 (logs comfyui_2026-11-09_0018_*_watcher_popup_test.log),
  hidden browser, v04, no user file changed (faked server answers, the model box switched off in the page, or the
  WATCHER given its own sentences): every one of 31 WATCHER sentences gets its own explanation (one made-up sentence gets
  the general one); real causes: 404 for the size list (tonight's case) -> "ComfyUI does not know the picture-size part
  yet" with "Go to the box (STEP 8b)"; after Close the same problem did not pop up again; after ComfyUI answered again,
  nothing; a model with no saved sizes -> "This model has no saved picture sizes"; the model box switched off -> one entry
  with the 4 WATCHER sentences, marked "fixed now" when switched on again; a problem lasting 1.5 s -> no pop-up; two
  problems -> one box with both; one fixed -> marked; it came back -> popped up again; "Go to the box" put STEP 9b in
  the middle of the screen and closed the box. No page errors. 9b's settings mismatch was tested with its own sentence
  (its check reads the same address twice, so faking only the second read was not reliable; the check itself is
  unchanged). Results `logs\watcher_popup_2026-11-09\watcher_popup_test.json`, pictures popup_404.png,
  popup_no_model_box.png, popup_two_problems.png. Test ComfyUI stopped.
- No server (Python) change: the user's ComfyUI needs no restart; the page needs to be loaded again to get the pop-up.
  CLAUDE.md not touched.

## 2. "just two spaces" (8b) and "when I pull the corner drag of any node the two spaces increase for that node"

- The user (picture: 8b's last message card, a big gap, then the width card): "just two spaces. Also when I pull the corner drag
  of any node the two spaces increase for that node. I do not want that to happen. I want to be able to increase the size height
  or width of any node by dragging on the bottom corner handle but it should not increase spaces between existing parts."
- Measured on a test ComfyUI at 8197 (logs comfyui_2026-11-09_0051_*_resize_test.log), v04 as saved, then each box 300 taller
  (setSize, what the corner handle does): 8b's gap 65 -> 181; 4b's gaps 40 -> 60 and 35 -> 55 (grow_before.json in
  logs\v04_formatting_2026-11-07\).
- Cause, read in ComfyUI's page code (frontend 1.57.6, useConflictDetection-*.js): each part of a box is a row of a grid,
  grid-template-rows = each row's rowSize; rowSize is "auto" when the part has computeLayoutSize (every addDOMWidget part
  has it, DOMWidgetImpl in executionErrorStore-*.js) and "min-content" otherwise; auto rows share the box's spare height, so
  the space under each of our parts grew. 8b's 65 px gap was its 550-tall box's spare height, not the two-space rule.
- Tried first on 8b in the page (try_fit_rows.py): with computeLayoutSize removed and computeSize giving the part's own height,
  and the box's list of parts touched once, the rows became min-content: gap 41 (the two spaces), still 41 when 300 taller,
  the extra height under the last part.
- card_look.js (v04 only) fitRows(): every visible part with an element gets computeSize = its own height (computeLayoutSize
  removed), once; the parts list is touched so the page reads it. Backup _backups\fit_rows_2026-11-09\card_look.js. No style
  rule aimed at ComfyUI's page; computeSize is the widget size call ComfyUI publishes for add-ons.
- Check, all 42 v04 boxes with parts, 300 taller: every gap the same as before (within 2 px), the extra height under the last part;
  8b's gap 41; no page errors (fit_rows_test.json; pictures fit_rows_8b/1c/11b_300_taller.png). Test ComfyUI stopped.
- The page must be loaded again to get it; no ComfyUI restart needed. CLAUDE.md not touched.
## 3. 1c's "Add checkpoint/model" button: blue, twice the size, letters like 7j's blue button

- The user (picture of the button): "button should be blue and two times bigger." Then, while it was being built (picture of 7j's blue
  "Switch the order of the Scene Prompt and the Physical Prompt" button): "font should match this format".
- checkpoint_picker.js (backup _backups\add_button_2026-11-09\checkpoint_picker.js): .f1c button.add - the blue of 11b's action buttons
  (#26364e body, #39547a frame); letters bold (700) and white like .fpsl-blue, at the 19 px that every box's letters get
  (prompt_slots.js "freedom-fonts-plus-one", 19 px !important, user 2026-09-30). This replaces 2026-11-06's Q40 = 1 (same size as Load).
- Found on the way: a first try with 24 px letters showed 19 px - that 19 px !important rule wins; a second try with 38 px !important
  worked but was replaced when the user asked for the order button's letters.
- Twice the size measured on the test ComfyUI at 8197 (logs comfyui_2026-11-09_0058_*_add_button_test.log): the old button (padding
  4px 20px, 19 px letters) is 229 x 32; padding 20px 126px with bold 19 px letters gives 458 x 64. Picture
  logs\v04_formatting_2026-11-07\1c_add_button_blue.png. No page errors. Test ComfyUI stopped. Page must be loaded again to see it.
## 4. 1c's Load / Remove / Add buttons at 7j's height, Load and Add in 7j's blue; "standard height for all buttons" (Q137)

- The user: "The "add model" and "load model" should be the same height (not the same width) and shade of blue as the 7j button.
  The button to the right of "load model" should also have the same height as 7j. This must be the standard height for all buttons."
- 7j's blue "Switch the order of the Scene Prompt and the Physical Prompt" button (prompt_slots.js .fpsl-blue) measured on the test
  ComfyUI at 8197, canvas zoom 1 (logs comfyui_2026-11-09_0644_*_button_height.log): 44 px tall = 10 px padding above and below,
  19 px letters (line 22 px), 1 px frame; body #2b5f9e, frame #4a86c8, hover #3a74ba; one line of text.
- checkpoint_picker.js (backup _backups\button_height_2026-11-09\checkpoint_picker.js): .f1c .loadrow button gets 10 px padding above
  and below (Load and Remove, the button to the right of Load); .f1c button.load and button.add get 7j's body, frame, hover and white
  letters; Add's padding 10px 126px (was 20px 126px), so it keeps the 458 px width from section 3. Load keeps its normal-weight
  letters (only height and blue were asked). Remove keeps its own red letters and frame.
- Check after the change (check_1c_heights.py): Load 44 x 252, Remove 44 x 246, Add 44 x 458, 7j 44 x 1508; Load, Add and 7j all
  rgb(43,95,158) body, rgb(74,134,200) frame. 1c's parts still fit inside its frame (30 px under the last part). No page errors.
  Picture logs\v04_formatting_2026-11-07\1c_buttons_7j_height.png.
- Census of every button in v04 before the change (button_census.py -> logs\v04_formatting_2026-11-07\button_census.json):
  363 buttons. 47 are ComfyUI's own (20 px, in the box title bars; no style rule aimed at ComfyUI's page code - user 2026-11-07).
  316 are our add-ons': 6 were already 44 (the green and blue buttons in 7e-7j); 74 are small - and + buttons beside numbers
  (24 px in 10c, 9b, 8b, 4c-4g, 7f/7g/7i; 27 px in 6c; 37 px in 1c); 236 are buttons with words at 28, 30, 32 or 64 px (default,
  On/Off, EDIT/SAVE, Save/Save as/Rename/Delete, Load, Open Folder, ...). After this change 233 worded buttons are still not 44.
- "This must be the standard height for all buttons" can be read more than one way (all buttons now, or with the small - and +,
  or only new and changed buttons from now on), so it is Q137 in open_questions.md. Nothing else was changed.
- Test ComfyUI stopped. The page must be loaded again to see it. CLAUDE.md not touched.
- 06:48 the user: "4 override. Drop it." Q137 OVERRIDDEN and dropped: no other button changes height. The 1c changes above stay.
  open_questions.md records it (backup _backups\button_height_2026-11-09\open_questions_before_Q137_override.md). The comment in
  checkpoint_picker.js no longer calls 44 px "the standard button height" and says Q137 was dropped (backup
  checkpoint_picker_before_Q137_override.js; comment only, no change to how anything looks). 0 open questions.

## 5. STEP 7: two line spaces between every section, not growing with the corner drag

- The user: "All group 7 nodes need the two spaces (not more spaces) between each section, that do not increase with the corner
  drag. If there are four spaces then reduce to two."
- Measured first on the test ComfyUI at 8197 (logs comfyui_2026-11-09_0650_*_step7_spaces.log; step7_spaces.py, results in
  logs\v04_formatting_2026-11-07\step7_spaces\before.json and before_7*.png). A section = a drawn card, box, button or line of text
  in the box. The corner drag no longer changed any space (fitRows, section 2). But the spaces between sections were 46 to 76 px,
  not 36: 7e 60/60/49/76/40/54/34/69, 7f 46/55/58/49/49/58, 7g 46/55/58/49/44/49, 7h 60/53/20/34/69, 7i 46/55/58/49/49/58,
  7j 58/58/58. 7a-7d have no space between sections (one section each, or a title and its note).
- Cause (gap_sources.py -> gap_sources.json): every space was between two of the box's parts (ComfyUI rows). card_look.js
  spaceParts gave the lower part a 36 px top margin, but on top of that came the panels' own inner padding (6-8 px each side),
  ComfyUI's 4 px gap between rows, the cards panel's 42 px gap padding (gap-top / gap-bottom) and the hints chart's own 36 px
  bottom margin. Some parts (under 60 px) got no margin at all (7h's WATCHER to its buttons: 20).
- card_look.js (backup _backups\step7_spaces_2026-11-09\card_look.js): for boxes titled "STEP 7a".."STEP 7j" spaceParts now calls
  evenSpaces(): the cards panel's gap padding and any bottom margin over 6 px that face another part are taken away, then the space
  from the lowest drawn thing of one part to the highest drawn thing of the next is measured on screen (drawnEdges; a part scrolled
  out of sight inside a scrolling box, such as a long hints chart, is cut to that box), and the lower part's top margin is set so
  the space is 36 px. Every other v04 box keeps spaceParts as it was.
- Kept as they are (8 to 15 px): in 7e and 7h, the count line under the page-1 box, the overflow box under that count line, and
  "At the last run" over its green button (TIGHT_BELOW ".cfp-sec > .count", TIGHT_ABOVE ".cfp-sec > .st"). Spaces inside one
  part (a title and its box, the cards' 6 px card gaps) were not changed.
- First try: 7f's and 7g's hints chart to the next part came out 877 and 265 px - the scrolled-off rows of the hints chart were
  counted as if they showed. Fixed by cutting each thing to the scrolling box it sits in.
- Check (after.json, after_7*.png): every space between sections in 7e-7j is 36 px (7h's one 37 became 36 after measuring to a
  tenth of a pixel); the same when each box is made 300 px taller than drawn; the same after switching STEP 2 to trained face
  (other sections show in 7e and 7g) and at zoom 0.6 (step7_spaces_trained.py, after_7g_trained_face.png). The boxes got shorter:
  7e 1995 -> 1839, 7f 1598 -> 1499, 7g 1732 -> 1647, 7h 1187 -> 1157, 7i 1891 -> 1792, 7j 1154 -> 1088 px drawn. No page errors.

## 6. 7c and 7d: the height bar under the word list, like 10b

- The user (during section 5): "7c and 7d text boxes need height controls at their bottom like 10b".
- 10b ("STEP 10B - User notes") is a note shown by the cards panel; its height control is the bar under the note (card_look.js
  makeGrip, .fcl .grip: a 16 px strip with a 44 x 3 px bar, gray #aaa, white on hover, up-down arrow cursor).
- card_look.js (backup _backups\kw_grip_2026-11-09\card_look.js): resizableBodies() puts the same bar right under 7c's and 7d's
  word list (heightGrip; CSS .fkw .grip = .fcl .grip). The corner handle those two lists had since 2026-11-08 is replaced by the
  bar, so each has one height control, as 10b does. The height is still kept in the box's properties (fcl_heights.words_body), so a
  height dragged before still applies. The hints charts (7e, 7f, 7g, 7i) keep their corner handles.
- Check (kw_grip_test.py, a real mouse drag on the test ComfyUI): 7c 520 -> 640 px and 7d 340 -> 460 px for a 120 px drag, saved as
  words_body 640 / 460; no corner handle; the bar the same size and colors as 10b's. Pictures grip_7c/7d(_dragged)/10B.png in
  logs\v04_formatting_2026-11-07\step7_spaces\. No page errors. Test ComfyUI stopped. The page must be loaded again to see sections 5
  and 6. CLAUDE.md not touched.

## 7. STEP 7: the user's 15 items (items 1-4 and 8-12 built; 5-7 and 13-15 wait for Q138-Q141)

- The user, one message: "1) Step 7c should be called "STEP 7c - Loaded model's preferred prompt words for actions and poses" ,
  2) Step 7d should be called "STEP 7d - Loaded model's preferred prompt words for camera, framing, lighting, scene" , 3) [Model
  picked in STEP 1] both should be on one row , 4) [Trigger words in use] This row should have an elementary schoool for adults in
  complete sentences explaination of trigger words , 5) for starting with 7c push all node identities down by one, so 7c must become
  7d 6) new node 7c should have this [LOADED MODEL row + Hints chart]; remove this from the other group 7 nodes, the font should be
  two times bigger , 7) the new node 7 version of "THE MODEL IS IN CHARGE..." row should be flushed left, 8) "THE MODEL IS IN
  CHARGE:" should be changed to "LOADED MODEL:" 9) [Model picked in STEP 1] move to the top of each applicable node , 10) [page-1 box
  and overflow box] change the green frame to a gray frame in these two boxes in this node plus in the negative summary node , 11) all
  boxes in all nodes that are read-only must have a gray background that does not blend into the font color; if the read-only box has
  edit/save buttons, then the background should become temporarily black while being edited. 12) when node 2a random_face is in
  charge, then certain group 7 nodes become read-only, the gray background rule (same gray background that does not blend with font)
  applies to those text boxes only only while in random-face mode. 13) clone 7f, clone becomes new 7g node (the other node identities
  are re-assigned), 14) 7f becomes STEP 7f - Camera, framing, lighting, scene 15) the new 7g becomes STEP 7g - Actions and poses"
- Checked first: the user's Chrome tab title had no asterisk (read through Windows UI Automation; the extension had no tab group of
  this session), so v04 held no unsaved changes. Backups of everything changed: _backups\step7_items_2026-11-09\ (v04, card_look.js,
  checkpoint_prefix.js, hints_panel.js, watcher_popup.js).
- 1, 2: v04 node 67 "STEP 7c - Loaded model's preferred prompt words for actions and poses", node 68 "STEP 7d - Loaded model's
  preferred prompt words for camera, framing, lighting, scene" (only the two title strings changed; still valid JSON). The WATCHER
  pop-up's explanation (watcher_popup.js, "kw") names them the new way. The headings inside the two boxes are unchanged (Q141).
- 3, 9 (checkpoint_prefix.js, 7e and 7h): the "model" part is first, then the title and explanation; class cfp-one puts "Model picked
  in STEP 1:" and the model on one row.
- 4 (7e): under "Trigger words in use", a plain-words explanation (.trg-x): what a trigger word and a LoRA are, where the words go,
  what the strength numbers do (too high can spoil the picture), double-click to change, a switched-off add-on's word leaves.
- 8 (hints_panel.js): the banner reads "LOADED MODEL: <model>". Portrait Master's banner unchanged. No other place used the old words.
- 10 (checkpoint_prefix.js): the page-1 box and the overflow box in 7e and 7h have a 2 px gray frame (#777) instead of light green.
- 11, 12 (card_look.js, v04 only): markReadOnly() marks every text field (data-fcl-rof) and the display boxes in RO_VIEWS
  (data-fcl-rov: notes, 1c chart and Add steps, 6c LoRA descriptions, 8b sources, 9b MAKER'S SETTINGS, hints charts, 7c/7d word
  lists, 7g Portrait Master's words, 7j final prompt and DON'T WANT, 10c descriptions, 3b/3c parts chart). The CSS makes a field gray
  (#3a3a3a) only while it is read-only or switched off, and a display box gray unless it holds a typing box; typing boxes stay #111
  (black). Placeholder words and an empty final prompt read #bbb on the gray. Not counted as boxes, so unchanged: titles, labels,
  status and message lines, WATCHER lines, the short explanation cards. 12 needs nothing extra: Portrait Master's words in 7g exist
  only in random face.
- Check (step7_items_test.py, test ComfyUI 8197, logs comfyui_2026-11-09_0751_*_step7_items.log; results and pictures in
  logs\v04_formatting_2026-11-07\readonly_gray\): titles right; 7e/7h first part "Model picked in STEP 1:" + model on one row; frames
  rgb(119,119,119); banners "LOADED MODEL: realismIllustriousBy_v55FP16"; 75 gray boxes in random face (list in step7_items_test.json),
  every text in them at contrast 4.5 : 1 or more (none lower), also in trained face; EDIT in 7c, 7a, 1c and the 7e hints chart: view
  gray rgb(58,58,58), typing box black rgb(17,17,17) (nothing saved); 7g Portrait Master's words gray in random face, gone in trained
  face; 7e/7h spaces between sections still 36. No page errors. Census before the change: readonly_census.py -> census_before.json.
- Not built, waiting for answers: 5, 6, 7 (Q138: what the new 7c holds - there are four hints charts, not one), 13, 14, 15 (Q139:
  where the copy's words go in the FINAL COMBINED PROMPT and what the blue button switches; Q140: whether the copy gets its own shelf
  of saved prompts). Q141: 7d's expression and body words under its new name. Letters will follow reading order (CLAUDE.md), so the
  user's letters in 1, 2, 14 and 15 move by one after the push-down. Test ComfyUI stopped. Page must be loaded again. CLAUDE.md not
  touched.

## 8. Q138 answered: hints charts stay in their boxes, titled by their box

- The user: "4 you're correct, I am mistaken. Leave the hints charts in their respective nodes but the charts for be renamed for
  example Hints for realism..." Should be "Action and poses hints for realisim...""
- hints_panel.js (backup _backups\hints_titles_2026-11-09\hints_panel.js): chartTitle() - the chart's title is the box's name (the
  part of the box title after "STEP 7x - " and before the next " - ") + " hints for " + the model, checked every 0.7 s, so a renamed
  box renames its chart. "Actions and poses" (the name in item 15) will give "Actions and poses hints for <model>".
- Check (hints_titles_test.py, test ComfyUI 8197, logs comfyui_2026-11-09_0802_*_hints_titles.log): random face - "Positive Summary
  Signal hints for realismIllustriousBy_v55FP16", "Scene Prompt hints for ...", "Physical Description Prompt hints for Portrait
  Master", "Don't-want Prompt hints for ..."; trained face - 7g "... hints for realismIllustriousBy_v55FP16"; 7f renamed in the test
  page only to "STEP 7f - Camera, framing, lighting, scene" -> "Camera, framing, lighting, scene hints for ...". No page errors.
  Picture logs\v04_formatting_2026-11-07\readonly_gray\hints_title_7f.png. Nothing saved; test ComfyUI stopped.
- g4 re-check: item 6 withdrawn by this answer; items 5 and 7 were for the new 7c, so whether they still stand is new Q143 (asked
  now). The copy of the Scene box will have a hints chart too: what it shows is new Q142 (parked). Q139, Q140, Q141 unchanged.
  Questions file: Q138 ANSWERED, 5 open (Q139-Q143). CLAUDE.md not touched.

## 9. Q143 answered: no new 7c; the LOADED MODEL banner at the very top of its box, with 11b's glowing frame

- The user: "i want the separate action and poses prompt box; do not create the new node where "LOADED..." and the hints chartes
  were its own node. but that requested banner format of "LOADED..." should be moved to the very top of its respective node with the
  same glowing frame format of node 11b."
- hints_panel.js (backup _backups\hints_banner_top_2026-11-09\hints_panel.js): the banner is no longer inside the hints part; it is
  its own part (freedom_hints_banner_<part>, wrapper .fhint-top with 8 px room for the glow), moved to the very top of the box every
  0.7 s if anything else is put first. "LOADED MODEL" banner: words flush left, 11b's frame (outline 3 px #d4a72c, 2 px out, the
  glow of 11b's auto_save button, 2.4 s, keyframes fhintglow = card_look.js fclsw). Portrait Master's banner (7g, random face) is the
  same part, so it is at the top too, centred, with its own orange pulse (only "LOADED..." was asked to change).
- Check (banner_top_test.py, test ComfyUI 8197, logs comfyui_2026-11-09_0812_*_banner_top.log): 7e, 7f, 7g, 7i - the banner is the
  first part; "LOADED MODEL: realismIllustriousBy_v55FP16", left, outline 3px solid, offset 2px, animation fhintglow; nothing clips
  the glow; 7g random face "PORTRAIT MASTER IS IN CHARGE" first, orange; 7g trained face "LOADED MODEL" first with the glow; spaces
  between sections still 36 in all four. No page errors. Pictures banner_top_7e/7f/7g/7i(_trained).png in
  logs\v04_formatting_2026-11-07\readonly_gray\. Test ComfyUI stopped.
- No new 7c, so no letter changes for it. The copy of the Scene box (items 13-15) is confirmed and waits for Q139, Q140, Q142.
  g4 re-check: Q139-Q142 unchanged by this answer. Open: Q139, Q140, Q141, Q142. CLAUDE.md not touched.

## 10. Q139: "research previous logs because we've discussed this in the past few months"

- The user's reply to Q139 (where the "Actions and poses" words go in the FINAL COMBINED PROMPT): "Go ahead and research previous
  logs because we've discussed this in the past few months." Not a pick, so Q139 stays open (rule 5 b). Read-only search.
- Found, Physical vs Scene order (decided four times): 2026-09-29 Q61 = 2, action and scene before physical, every model
  (session_2026-09-26_to_29_full_record.md 15; checkpoint_front_text_2026-09-29/LOG.md); 2026-09-30 at the split, the user's order
  Summary Signal, trigger word, Physical, Scene (REPO_comfyUI_Monitor_LOG.md "10. 13:10-15:50"); 2026-10-02 the blue swap button,
  question 26 = 1 (session_2026-10-01_full_record.md 27); 2026-11-06 Q100 = 4 "its fine. it works", order left as it was
  (session_2026-11-06_full_record.md 5). v04 is saved with "order": "scene_first" in 7j's final_parts.
- Found, actions vs camera/framing/light/scene: never decided - they were one box ("everything else", then Scene) until 2026-11-09.
- Makers' order advice already in user\default\checkpoint_hints (Scene part): CyberRealistic Pony "quality, 1girl / 1boy, camera
  shot, pose and action, the person, background and light"; Big Lust "Example order (bigASP 2): score_8_up, a sentence about the
  scene, the light, the shot, the camera"; DreamShaper "style first". Others: none.
- Tests: group7_tests_2026-09-29/LOG.md (seed 111111 drew the asked-for act only with act/pose/eye words moved to the front; the
  biggest effect was learned words, not position); session_2026-10-08_full_record.md 5 (bigASP T9 Physical first: "cowgirl" at
  piece 77, page 2, no cowgirl; T10 Scene first: piece 17, one picture of four showed it); 2026-11-06 action words on pages 2-3.
- Seen in passing: the comment at custom_nodes/freedom_prompt_slots/nodes.py:200 still describes Q61 = 2 (action before physical)
  for the old FreedomPromptParts; FINAL_ORDER (nodes.py:343) is Physical then Scene, from the 2026-09-30 choice. Nothing changed.
- g4: Q139 updated in open_questions.md (the research, the makers' advice, the tests, what each option's prompt reads like with
  v04's current Scene-first order; option 3 noted as the only one that can put Physical between the two). Q140, Q141, Q142 checked,
  unchanged. Open: Q139 (asked again), Q140, Q141, Q142. No code or workflow changed. CLAUDE.md not touched.

## 11. "Which maker are you talking about? This a overall workflow solve, we want the most common recommendation from the existing checkpoint/model developers"

- The user quoted Claude's progress line ("I found the makers' own order advice in the saved model hints...") and asked which
  maker. A counter-question, so Q139 stays open (rule 5 c): answered, Q139 asked again. No research on the makers' pages started.
- Checked (read-only): the 8 installed models (app_cabinet\Stable_Diffusion_SDXL\models\Stable-diffusion), the "sources" line of
  each user\default\checkpoint_hints file, and the saved makers' pages logs\ksampler_presets_2026-10-03\makers_pages\m_*.json.
  - CyberRealistic Pony: the only maker with an order covering camera and action words. Hints row "tags, in this order: quality,
    1girl / 1boy, camera shot, pose and action, the person, background and light"; sources line names the maker's "Pony Prompting:
    Master Guide" (civitai.com/articles/31052; the model page points to it: "score chains, control tags, structure, and
    ready-to-use templates"). Read by a research helper 2026-09-29 (checkpoint_hints_build_plan_2026-09-29.md: "not re-read by
    Claude"). No log quotes the order sentence; the source of "earlier tags count more" is not pinned in any log.
  - bigASP 2 (m_502468): one order rule, "If you use a score tag, it must be at the beginning of the prompt." Example prompts:
    scene sentence, then light, then camera. Big Lust's hints row "Example order (bigASP 2)" is an example, not a rule. Claude's
    previous reply listed it under "the makers' own advice" - corrected in Q139.
  - Realism Illustrious (m_974693): "Add Realism_Illustrious_Positive_Embedding at the beginning of your prompt." Nothing else.
  - DreamShaper (m_112902, hints): example prompts, style first. No rule.
  - Big Lust (m_575395), LUSTIFY (m_573152), RealVisXL (m_139562), RealVisXL Lightning: nothing about order in the saved pages.
  - The makers' separate guides/articles were never read, except CyberRealistic's (by the helper).
- g4: Q139 updated (makers paragraph corrected; the user's direction recorded; "Pony's makers say earlier tags count more" changed
  to "the CyberRealistic Pony hints chart says"; new option 4 "the makers' most common order, one order for the whole workflow",
  research first; "Something else" is now 5). Q140-Q142 checked, unchanged. Open: Q139-Q142. Nothing else changed.

## 12. "We need more internet research on the best order. I do not want to separate scene camera lighting, framing, etc. lets research users, community, forums, developers, more comfyUI."

- The user's own instruction to research, so started without asking again (rule 3 is about Claude starting work after a
  discussion on its own). It is not a pick of a Q139 option, so Q139 stays open (rule 5 b); the research assumes no answer.
- Read as: the words of the "Camera, framing, lighting, scene" box (7f) stay together as one block in the final prompt; the
  research looks for the best order of the blocks, not a way to split that box. Recorded in Q139.
- Three research helpers, run at the same time, each told to give the web address, who said it, rule or only an example
  prompt, and never to report a page it could not read:
  1. developers: the makers of the 8 installed models and of their families (Pony, Illustrious, NoobAI, bigASP, Stability AI),
     including CyberRealistic's "Pony Prompting: Master Guide" read first-hand;
  2. community: Reddit, Civitai community guides, stable-diffusion-art.com, rentry guides, other forums, side-by-side tests;
  3. ComfyUI: its docs, its developers on GitHub, r/comfyui, prompt-building add-ons and the order they put parts in, and
     measured evidence on whether a word's place in the prompt changes how much it counts.
- Results: logs\prompt_order_research_2026-11-09\ (written when the helpers finish).
- The user asked: "Why are you asking me a question about order when you haven't finished researching?" A counter-question
  (rule 5 c): answered (rule 5 g makes every reply end with one open question written out in full while any is open; Q139
  is shown as a record and does not need an answer before the research is in), Q139 asked again with one added line saying
  the research is still running and its findings will be added to it. The three helpers were still running. No question
  changed.

## 13. "Override remove the question"

- Rule 5 (g) set aside for Q139 at the user's override. Q139 left the ledger; its entry in open_questions.md is marked
  OVERRIDDEN with the user's words and a line in "Overridden or dropped by the user - do not re-ask". Nothing picked or built.
  Backup: _backups\open_questions_2026-11-09_before_q139_override.md.
- The research helpers keep running (the user asked for the research). Their findings go in logs\prompt_order_research_2026-11-09\.
- Open now: Q140, Q141, Q142 (3, all "STEP 7 rebuild of 2026-11-09"); Q140 is the one asked (the copy's shelf is part of the
  box itself). Q140-Q142 checked against today's activity: unchanged.

## 14. Research helper 1 of 3 (developers) finished

- Saved: logs\prompt_order_research_2026-11-09\1_developers.md, page texts in raw_developers\ (41 files).
- In short: only Cyberdelia's "Pony Prompting: Master Guide" (civitai.com/articles/31052, read first-hand by the helper) gives
  a B/C/D order, and it splits the camera block (camera and framing before the pose, background and light last); its own
  templates do not follow it. The other makers and family developers give no B/C/D order; six say only that part A goes
  first; five describe training with B/C/D words in one bucket or shuffled.
- The helper read the LUSTIFY V8 workflows in the signed-in Chrome (the plain download asked for a login); nothing saved.
- g4: Q141 updated (one fact added: the Master Guide lists body, hair, face and expression under the person's description).
  Q140 and Q142 unchanged. Helpers 2 (community) and 3 (ComfyUI) still running.

## 15. Research helper 3 of 3 (ComfyUI and measured studies) finished

- Saved: logs\prompt_order_research_2026-11-09\3_comfyui.md.
- In short: ComfyUI's makers give no word-order advice. Prompt-building add-ons with a B/C/D rule disagree (Photoshoot
  A-B-D-C with its own test reasons, EasyIllustrious A-D-B-C, Cyberdelia's Danbooru Prompt add-on A-D-C-B); the most-followed
  builders (Portrait Master, OneButtonPrompt) split the camera block. Measured studies: earlier-named things show up more
  (SDXL: 79% first vs 59-64% third/fourth), but none compares camera vs pose vs looks. ComfyUI code: the text reader reads left
  to right; order no longer matters once the words reach the picture-making part; page 1 alone feeds the overall signal.
- Reddit could not be read by this helper (Reddit refuses the page-reading tool).
- g4: Q140-Q142 checked, unchanged. Helper 2 (community) still running.

## 16. Research helper 2 of 3 (community) finished; all three put together

- Saved: logs\prompt_order_research_2026-11-09\2_community.md (82 sources read; page texts in raw_community\, 122 files) and
  0_summary.md (all three parts together).
- Combined count of RULE sources, block B (camera, framing, lighting, scene) kept together: A-D-C-B 5, A-C-D-B 3, A-B-D-C 1,
  A-D-B-C 1, A-B-C-D 0, A-C-B-D 0. Block B after the person: 18 of 20 sources that place it. 10 sources split block B
  (9 of them camera first, background and light last). Looks before action 9, action before looks 7. No test of action-first
  against looks-first on SDXL, Pony or Illustrious exists in what was found; one SDXL paper found scene-first made the face
  less steady.
- Reported to the user as findings only. Q139 stays overridden; nothing built, no order chosen.
- g4: Q141 updated (one fact added: guides place expression both with the face and with the pose). Q140 and Q142 unchanged.

## 17. "Lets go back to the prompt order question."

- The user reopened Q139 (where the "Actions and poses" words go in the FINAL COMBINED PROMPT), which they had overridden
  earlier the same day. All three research helpers had finished by then.
- Swapped the live question under rule 5 e3: Q139 is ASKING NOW again; Q140 (the new box's shelf) went back to waiting.
- open_questions.md: Q139's "(OVERRIDDEN)" mark taken off, its history line records the override and the reopening, its
  line in "Overridden or dropped by the user" removed, the subtopic intro updated. Backups:
  _backups\open_questions_2026-11-09_before_q139_reopen.md, _backups\session_2026-11-09_full_record_before_q139_reopen.md.
- g4: Q139 updated with the finished research (the four parts named; the counts of each full order; 18 of 20 put the
  camera block after the person; looks against action 9 to 7; the SDXL face-steadiness study; only Cyberdelia gives a
  maker's order). Options 1-3 kept, each now says which orders it can give and how many sources recommend each; option 4
  ("the most common order, once the research is done") now names it: Summary Signal, Physical, Actions, Camera block, as
  one fixed order with the blue button taken out. Option 5 (something else) kept. Q140, Q141 and Q142 checked, unchanged.
- Counts read from the file: open 139, 140, 141, 142 = REPO ISSUES (4), THIS SUBTOPIC (4). Nothing built.

## 18. "Reword your options"

- Not an answer to Q139 (rule 5 b); Q139 stays the ASKING NOW question.
- Q139's options reworded in open_questions.md and on screen: the Positive Summary Signal is said once to stay first; the
  three parts after it get short names (the look words, the action words, the camera words); each option says what sits
  2nd, 3rd and 4th and what the blue button does. Meanings unchanged; all five options kept. Backups:
  _backups\open_questions_2026-11-09_before_q139_reword.md, _backups\session_2026-11-09_full_record_before_q139_reword.md.
- g4: Q140, Q141, Q142 checked, unchanged. Counts read from the file: REPO ISSUES (4), THIS SUBTOPIC (4). Nothing built.

## 19. "You have easy to understand chart but purposefully ask complicated"

- Criticism, not an answer to Q139 (rule 5 b). The breach (rule 5 g1c / h4, plain words): Q139's choices tied each order
  to what the blue button does, so they were much harder to read than the research chart above them.
- Fix: Q139 now asks only for the order. Its choices are the six orders from the chart, each with its source count, plus
  "Something else". The blue-button ideas from the earlier choices (look words switch front/back of the other two; a
  control for any of the six orders; no button, fixed order) moved unchanged into a new parked question, Q144, so no
  option was dropped.
- open_questions.md: Q139 options replaced, Q144 added after it, subtopic intro updated. Backups:
  _backups\open_questions_2026-11-09_before_q139_split.md, _backups\session_2026-11-09_full_record_before_q139_split.md.
- g4: Q140, Q141, Q142 checked, unchanged. Counts read from the file: open 139, 140, 141, 142, 144 = REPO ISSUES (5),
  THIS SUBTOPIC (5). Nothing built.

## 20. "Still too complicated and does not match the chart. Stop agreeing with me" / "I found it. Your context was complicated. Your choices became simple. I choose 1"

- The first message was interrupted by the user; the second answers Q139 with choice 1.
- Q139 = 1: the FINAL COMBINED PROMPT's order is the Positive Summary Signal, then the look words (Physical), then the action
  words (Actions and poses), then the camera words (camera, framing, lighting, scene, together). This is the order the
  prompt starts with. Nothing built: items 13-15 still wait for Q140, Q142 and Q144, then a go-ahead (rule 3).
- User feedback taken: the question's context was too complicated (the choices were fine); and "Stop agreeing with me"
  (do not open with "You're right" by reflex). Saved as memory notes.
- g4: Q144 updated (the "look words in the middle" caveat in option 1 removed, because the picked order has the look words
  first; options 1 and 3 now name the orders). Q140, Q141, Q142 checked, unchanged.
- Next live question: Q144 (the blue button), because it is the other half of the final box's order.
- Counts read from the file: open 140, 141, 142, 144 = REPO ISSUES (4), THIS SUBTOPIC (4).

## 21. "Three prompt fields equals nine combinations right?"

- A counter-question, not an answer to Q144 (rule 5 b, c). Answered: no, six. Each part is used once, so the first place has
  3 choices, the second 2, the last 1: 3 x 2 x 1 = 6. Nine (3 x 3) would allow a part to repeat. Q144 asked again unchanged.
- g4: Q140, Q141, Q142, Q144 checked, unchanged. Counts: REPO ISSUES (4), THIS SUBTOPIC (4).

## 22. Q144 answered with 4, and a list of new work

The user's words, in full: "4. Replace the one button with Six buttons, three rows, labeled AND numbered according to how
you listed above. Test them.  Add a check box flush above the first row of buttons. If checked. Cycle through each one
according to the number of images requested in node 8. Right now node 8 is set to 4 images per run which would come out to
24. Go ahead and set quantity to 1. Also, in node 11 where the images appear, go ahead and reset the image box to two across.
Theres more:  as all six images are generated make sure the flow knows where it came from. Right now I can view the images
on the node 11 grid or I can double click one image and cycle through. On the double-click cycle through go ahead and re-add
beneath the "send to" and delete buttons, but not on the image, buttons with thumbs up for "good", a face emogie with a
straight mouth for "barely okay" and thumbs down for "bad".  If I click thumbs down, its the same as delete but it tallys
which prompt order, model/checkpoint/included loras it came from. Node group 11 will keep a separate node to keep score with
model/checkpoint, prompt order, included loras."

- Q144 = 4. The six numbered orders (as listed in the reply to "Three prompt fields equals nine combinations right?"):
  1 looks, actions, camera; 2 looks, camera, actions; 3 actions, looks, camera; 4 actions, camera, looks; 5 camera, looks,
  actions; 6 camera, actions, looks.
- Done, with the user's own "go ahead": STEP 11b pictures two across. preview_pick.js line 14, repeat(4) -> repeat(2).
  Backup _backups\preview_two_across_2026-11-09\preview_pick.js. Checked: module syntax check passed; ComfyUI serves the new
  file (GET /extensions/freedom_folder_inspector/preview_pick.js has repeat(2). Not seen on screen: the PC was at the
  Windows lock screen; the user's open page needs a reload. Used by v04 (and the older v03).
- Not done yet, although the user said "Go ahead": STEP 8b's number of pictures 4 -> 1 (v04 node 6, EmptyLatentImage
  [1216, 832, 4]). The repo rule says to check the user's open tab for unsaved work before editing v04. The extension's tab
  group was gone, the PC was at the lock screen, and a Chrome process (PID 29700) held a live connection to ComfyUI, so the
  tab could not be checked. v04 was not touched.
- Checked for "re-add": no rating buttons were ever in this repo's code, backups or logs (searched thumbs up/down,
  barely okay, the emoji). The viewer today has "Send to video workflow queue" and DELETE (with Confirm / Cancel).
- Plan written as Q145 (go-ahead), part A now-buildable (rating buttons, where each picture came from, score box 11c), part B
  waiting on Q140 and Q142 (the copy box, six buttons, the tick box, tests). Readings shown in the plan for the user to
  approve or change: thumbs up and the straight face only record; the same seed for all six orders.
- g4: Q140, Q141, Q142 checked, unchanged (the six buttons do not change what the copy's shelf or hints chart hold).
- Counts read from the file: open 140, 141, 142, 145 = REPO ISSUES (4), THIS SUBTOPIC (4).

## 23. "Start B first. What are your questions?"

- Q145 answered: part B first, part A after it. Part B's copied "Actions and poses" box needs Q140 (its shelf) and Q142
  (its hints chart) first.
- "What are your questions?" asks for several; rule 5 e1 caps it at one per reply. Asked Q140 now; Q142 waits its turn.
  Said so in the reply.
- STEP 8b's 4 -> 1 still not done: the PC was still at the Windows lock screen (screenshot 18:23), so the user's open tab
  could not be checked.
- g4: Q140, Q141, Q142 checked, unchanged. Counts read from the file: open 140, 141, 142 = REPO ISSUES (3),
  THIS SUBTOPIC (3).

## 24. "4 i specifically said copy or clone"

- Reply to Q140 (the copy's shelf). Not counted as an answer (rule 5 b): a copy can either share the Scene box's list or
  get its own copied list, and the reply does not say which.
- Checked in the code: the shelf belongs to the kind of box (nodes.py PART_FILES, "scene" -> freedom_scene_slots.json), so
  ComfyUI's own copy of the Scene box shares the very same list. A copy with its own list needs a new kind of box. Also
  found: nodes.py's comment above PART_FILES records the user's 2026-09-30 choice that each box has its own shelf.
- Q140 updated (g4): options "own shelf, starting empty" and "no shelf" removed (ruled out by "copy or clone"); options now
  1 shared list (what ComfyUI's copy does), 2 a separate copy starting with every Scene prompt saved today, 3 something
  else. Re-asked.
- Q142 updated (g4): the user's "copy or clone" reply added to its facts, marked as a reply about the shelf. Q141 unchanged.
- Counts read from the file: open 140, 141, 142 = REPO ISSUES (3), THIS SUBTOPIC (3). Nothing built.

## 25. "2" (Q140)

- Q140 answered: 2, a separate copy. The new "Actions and poses" box gets its own list of saved prompts, starting with a
  copy of every Scene prompt saved today; after that the two lists are separate. Because the shelf belongs to the kind of
  box (nodes.py PART_FILES), this needs a new kind of box with its own list file.
- g4: Q142 got one line (Q140's answer covers the saved prompts only, not the hints chart). Q141 unchanged (it is about
  7d's words, which Q140 does not touch). The subtopic intro updated.
- Next: Q142 asked. Part B (go-ahead given in Q145) waits for it.
- Counts read from the file: open 141, 142 = REPO ISSUES (2), THIS SUBTOPIC (2). Nothing built.
- STEP 8b's 4 -> 1 still not done: the PC was at the Windows lock screen again (screenshot 21:43), so the user's open tab
  could not be checked for unsaved changes before v04 is edited.

## 26. "go ahead and check past logs and check checkpoint/model developers for advice. Also remember key words for prompts. The Add checkpoint model should already have a process (which needs to be updated to accomdate the new node) for which advice and word prompts go where."

- Not counted as an answer to Q142 (rule 5 b): it asks for research; it picks no option. Q142 stays open.
- Research folder: logs\actions_poses_research_2026-11-09\.
  - 1_makers_advice.md: a helper reads the 8 models' makers' pages for advice on actions and poses, and on camera,
    framing, light and scene, plus any published word lists (running).
  - 2_past_logs.md: a helper sweeps logs\ for past decisions on hints charts, Add model's sorting, the keyword boxes,
    pose words, and separating actions from scene (running).
  - 3_add_model_today.md (written by Claude from model_adder.py): Add model sorts the makers' sentences into groups by
    words (starting, style, settings, body, negative, adult); "style" and "settings" go to the Scene chart (key 7d).
    There is no group for actions/poses or for camera/light, and Add model never fills the keyword boxes (only bigASP
    and Big Lust have keywords, filled by hand 2026-10-08 from bigASP's lists). The "Danbooru tags - poses" rows were
    hand-written 2026-10-03.
- Also found in past logs by Claude: logs\pose_words_2026-10-03\NOTES.md (pose-word sources per model, and the pose word
  chart artifact of 2026-10-03); session_2026-10-08 section 11, the user's "renumber those nodes because the other models
  will likely follow".
- Past-logs helper finished: 2_past_logs.md. Main points: no earlier record of a separate actions box (the Scene shelf
  was titled "pose, action, scene, camera, light, style" by the user, 2026-09-30); keyword boxes filled only for bigASP
  and Big Lust (2026-10-08), "the other models will likely follow" never followed up; each per-model box so far got
  "fill installed models + Add model fills new ones + WATCHER checks" (Claude's reading of the pattern); the keyword
  boxes are the exception. Found: open_questions.md lists four 2026-10-04 questions as having "no recorded pick", but
  the hints record has an answer 1 for each (not counted as open; not changed yet).

## 27. The same message again, plus "what did I specifically ask for when adding this new node?"

- A question (rule 5 c), not an answer to Q142. Answered from the record, words checked in the session transcript:
  items 13-15 ("clone 7f, clone becomes new 7g node (the other node identities are re-assigned), 14) 7f becomes STEP
  7f - Camera, framing, lighting, scene 15) the new 7g becomes STEP 7g - Actions and poses"), items 1-2 (7c/7d keyword
  boxes renamed for actions and poses / camera, framing, lighting, scene), Q138 ("Action and poses hints for
  realisim..."), Q143 ("i want the separate action and poses prompt box"), Q140 ("copy or clone", then 2).
- Read from the code for the answer: hints_panel.js line 26 links the Scene kind of box to the hints key "7d", so a plain
  clone would show the same advice; Q140 = 2 makes the copy a new kind of box, which needs its own link.
- Q142 entry: the user's question and these facts added (g4). Re-asked. Makers' helper still running.
- Counts read from the file: open 141, 142 = REPO ISSUES (2), THIS SUBTOPIC (2).
- Makers' helper finished: 1_makers_advice.md. Actions/poses advice from 2 of 8 makers (CyberRealistic Pony's Master
  Guide; bigASP's two warnings); Realism Illustrious only a claim; 5 say nothing. Camera/light advice: bigASP, Pony's
  guide; Illustrious family (framing words). Word lists for the installed versions: only bigASP's two (2,255 tags,
  37,507 phrases, with training counts; they hold pose, camera, framing, light AND place words). Danbooru was down
  (503), so its camera/light/background groups were never read. The helper read the LUSTIFY workflow page in the user's
  already signed-in Chrome (no sign-in, nothing saved). Claude spot-checked 3 claims (2,255 tags; the guide's "Pose /
  Action" and "100–200 posts" lines; "light skin" in 7d's Light group): all hold.
- 0_summary.md written (all three parts).
- g4 (open_questions.md, backup _backups\open_questions_2026-11-09_before_makers_research_g4.md):
  - Q142: research facts added; new option 4 "sorted by kind" (pose rows move to the copy's chart, makers' pose advice
    added, Add model learns a pose group; Scene chart keeps camera, light, scene, settings); "Something else" now 5.
  - Q141 (parked): corrected "scene, which no list has yet" (bigASP's lists hold place words); wrong matches in 7d's sort
    added; new option 4 (sort 7d again: camera and framing, light, place and background; expression/body words out,
    backup); "Something else" now 5.
  - Q146 NEW, parked: where the keyword boxes' words come from for a model whose maker publishes no list (from the
    user's "remember key words for prompts" + Add model). Not asked (one question at a time).
  - Entry 25 (not counted): four 2026-10-04 questions do have a recorded pick (answer 1), with line numbers.
- Counts read from the file: open 141, 142, 146 = REPO ISSUES (3), THIS SUBTOPIC (3).

## 28. "4" (Q142)

- Q142 answered: 4, sorted by kind. The copy's chart gets the pose rows moved out of the Scene chart plus the makers'
  pose advice found today; Add model learns a pose group; a model whose makers say nothing about poses gets a line saying
  so; the Scene chart keeps camera, light, scene and settings rows.
- Part B starts (go-ahead Q145 "Start B first", waiting only on Q140 and Q142). Q141 and Q146 stay parked; neither
  blocks part B.
- Counts read from the file: open 141, 146 = REPO ISSUES (2), THIS SUBTOPIC (2).

## 29. Part B built and tested (go-ahead Q145; Q139 = 1, Q140 = 2, Q142 = 4, Q144 = 4)

- Backups of every file first: _backups\actions_poses_box_2026-11-09\ (19 files + checkpoint_hints\, v04 included).
- Server, freedom_prompt_slots\nodes.py: new class FreedomActionsPrompt ("Actions and poses", kind "actions", own shelf
  file freedom_actions_slots.json = a byte copy of freedom_scene_slots.json made 2026-11-09, 6 presets); FreedomScenePrompt
  shown as "Camera, framing, lighting, scene" (class name kept); ORDERS 1-6 + order_number() (old "scene_first" = 5,
  nothing saved = 1); join_final(parts, face, order); FreedomFinalPrompt: new optional input "actions" (last, so old
  wires keep their places), outputs (prompt, negative, order) all lists (OUTPUT_IS_LIST): 1 item, or 6 when
  parts.all_orders is true; ui finished_prompt / finished_orders. Letters: Physical 7h, Negative Summary Signal 7i,
  Don't-want 7j, FINAL 7k.
- Page, prompt_slots.js: ACTIONS_SPEC + node, live.actions, six order buttons (3 rows of 2, "1  -  looks, actions,
  camera" ..., green = in use, rest the old blue) with the tick box flush above the first row; the Prompt Watcher shows
  every order of the last Run; watcher texts 7k / 7h. pm_display.js 7k.
- Hints: new part "actions" (__init__.py HINT_PARTS; HINT_SHOWN_AS now 7c->7e, 7d->7f, actions->7g, 7e->7h, 7f->7j);
  hints_panel.js links FreedomActionsPrompt to it (title "Actions and poses hints for <model>"). fill_actions_hints.py
  (scratchpad): the "Danbooru tags - poses" rows (Pony, Realism Illustrious, Big Lust) and Realism Illustrious's pose note
  moved from "7d" to "actions"; added the makers' pose advice (bigASP: more than one person "still rough", doubled
  people, the phrase list; Pony guide: pose block, Danbooru tag groups, the 100-200 / 500-1k post counts, 0.2 weight
  steps to about 1.6, no synonym stacking, BREAK + "in this workflow BREAK does nothing" (ComfyUI's own CLIPTextEncode
  has no BREAK; only Impact Pack's wildcard box reads it); LUSTIFY: the "regional prompting" reply; Realism Illustrious:
  multi-figure claim + Illustrious paper; "None found ..." for DreamShaper, RealVisXL full and Lightning).
- Add model (model_adder.py): new group "actions" (ACTIONS_WORDS: pose/position/action/gesture/movement/multiple
  people/duplicated/straddling/kneeling/reclining), quote starts at the matching sentence (from_sentence); written as
  hints "actions" ("Actions and poses from the makers", or "None found ..."; plus the Danbooru row for Danbooru
  families). Tested on the saved makers' pages: bigASP -> the "Multiple characters ... still rough" sentence; Realism
  Illustrious -> its pose claim; Pony guide -> 4 lines (one false hit: an ADetailer "Position (left to right)" tip);
  the others none. NOT tested by adding a real model. ADD_HELP (checkpoint_picker.js) has the new bullet and letters.
- Letters on screen brought to 7f-7k in: watcher_popup.js, checkpoint_prefix.js (7i title, 7k/7j), checkpoint_picker.js,
  model_adder.py messages (7j shelf), __init__.py (7i), portrait_control __init__ docstring. card_look.js: the new box
  gets the "of N" and family text like 7f.
- STEP 11b (save_pick.py, preview_pick.js): new optional input "order" (from 7k's order output); ui freedom_order, one
  per picture; the grid card says "... - order N" and the viewer "prompt order N (words)". The "last run" auto-save line
  now counts the whole Run across the six calls (it said "1 of 1" for 6 kept).
- v04 (edit_v04_actions.py, scratchpad): 7f title, new node 70 "STEP 7g  -  Actions and poses" = clone of 7f (same
  values and look) at (7250, 1700), 7h-7k titles, links 109 (7g -> 7k actions) and 110 (7k order -> 11b order),
  final_parts order 1 (was scene_first), STEP 8b batch_size 4 -> 1, STEP 7 frame height 3150 -> 3400, the 7a note
  rewritten for the new box, letters and buttons. Written to v04 at about 23:45 after checking: the user's Chrome tab
  "Freedom_SDXL_v04 - ComfyUI" had no asterisk (Windows UI Automation, read-only); v04 was byte-identical to the backup.
- Tests on a test ComfyUI 8197 (hidden browser, v04 copy loaded from the scratchpad, nothing saved):
  actions_box_test.py: no unknown box types, titles 7a-7k, wires, 7g shelf (3 of the 6 copies shown for the Illustrious
  model), 7g chart "Actions and poses hints for realismIllustriousBy_v55FP16" with 4 rows, 7f chart without pose rows,
  6 buttons 3 rows x 2, 44 px tall, tick box 0 px above the first row (first try 6 px - fixed), each button gives its own
  order in 7k and turns green, the tick box saves; no overlaps after moving 7g from 1550 to 1700 (first try: 7f draws
  1,579 tall and overlapped 7g); 7b/7c/7d flagged by the check only because it counted title bars twice - in today's v04
  they are 20 px apart, unchanged. actions_run_test.py: tick box on + 8b = 1 -> 6 pictures, orders 1-6 in the grid, one
  seed per sampler, success in 70-75 s, last-run line "6 of 6"; tick box off + order 3 -> 1 picture "order 3", prompt
  starting with the action words. Results and pictures: logs\actions_poses_box_test_2026-11-09\ (test pictures moved out
  of output\ there; the first six were replaced by the second run's, same names). No page errors.
- SLIP: the first test start (23:30, about 2 minutes) was made without COMFYUI_MOBILE_TELEMETRY=0, so the phone add-on's
  telemetry was on for it (log line "anonymous operational telemetry is on"; it made user\default\mobile\telemetry.json and
  sends every 60 s, so the "node started" note was most likely sent). Stopped, restarted with telemetry off; the ID file
  was gone by the next check (the user's own ComfyUI, telemetry off, deletes it). Memory test-comfyui-telemetry-off.md.
- NOT done: the user's ComfyUI (port 8188, started by start_comfyui.py, menu 2) still runs the old server code, so v04's
  new box needs a ComfyUI restart (c in the start window) and a page reload. Claude did not press keys in the start
  window because the user was typing in another window at the time. Part A not started.
- g4: Q141 and Q146 unchanged by the build. Counts read from the file: open 141, 146 = REPO ISSUES (2), THIS SUBTOPIC (2).

## 30. "2 for all models" (Q141), 2026-11-10

- Q141 answered: 2 for all models - the expression and body words move from 7d into 7c; 7d keeps camera and framing,
  and light. Backups _backups\keywords_7c7d_split_2026-11-10\ (both keyword files, keywords_panel.js, watcher_popup.js,
  checkpoint_prefix.js, __init__.py).
- split_keywords_q141.py (scratchpad): bigASP and Big Lust (the only keyword files): "Expressions / face - top 60 of 931
  words" and "Body - top 60 of 7,105 words" (122 lines) moved from "other" to the end of "poses". 7c 4,141 -> 4,263
  lines, 7d 245 -> 123. Checked against the backup: moved lines identical, old pose lines unchanged, 7d = its intro line
  + camera and framing + light, sources unchanged. The running ComfyUI (8188) already serves the new lists (read-only GET
  /freedom/ckptkeywords/entry).
- Headings inside the boxes (keywords_panel.js): "ACTIONS AND POSES - poses and positions, then expressions and body" and
  "CAMERA, FRAMING AND LIGHT". __init__.py: the two boxes' descriptions, display names ("Loaded model's preferred prompt
  words for ...") and the save log's names. Syntax/compile checked. v04 not touched.
- Not changed: the Light group's wrong matches ("light skin", "dark hair") - that was option 4, not picked.
- g4: Q146 got one line (every model's lists follow the same split). Counts read from the file: open 146 = REPO ISSUES
  (1), THIS SUBTOPIC (1).

## 31. "define \"key words\" is that signal or user recomendations." (2026-11-10)

- A question (rule 5 c), not an answer to Q146. Answered: in Q146 "key words" = the lists in the keyword boxes 7c/7d
  (Claude's reading of "remember key words for prompts"): the words the model learned, with training-picture counts,
  from the model's maker; read-only, never sent to the engine. Not the Summary Signal (7e/7i: sent at the front of the
  prompt; Add model already fills the maker's score words and don't-want words) and not other users' recommendations
  (none used; option 2's Danbooru counts are picture counts on the Danbooru site). Q146 entry updated (g4) and re-asked.
- Counts read from the file: open 146 = REPO ISSUES (1), THIS SUBTOPIC (1).

## 32. "wwe already have rules for where these go. stop asking me for existing rules." then "1" (Q147), 2026-11-10

- Checked: the repo's rules do answer Q146 (CLAUDE.md STEP 7 notes 2026-10-08: the developer's word lists, Big Lust from its
  parent's; Add model 2026-10-03: makers' facts with sources, Civitai/Hugging Face/linked documents only; hints record
  2026-10-03: Danbooru only for the models that use it, marked as Danbooru; Q141 = 2 split). Claude's slip: asked what the
  rules answer. Q146 recorded as settled by those rules; go-ahead asked as Q147 (rule 3), answered "1".
- Records slip: the reply before said Q146 "is recorded as settled" but open_questions.md had not been written; written now.
- Plan now: part A (Q145) first - A1 rating buttons in the 11b viewer, A2 each picture's origin (model, LoRAs on with
  strengths, order), A3 score box 11c - then the keyword fill (Q147).
- Counts read from the file: no open questions in this repo.

## 33. Part A built and tested (go-ahead Q145), 2026-11-10

- New file freedom_folder_inspector\ratings.py: origin_of(job) - the art model (the checkpoint feeding the LoRA bank),
  the prompt order, her face LoRA only in trained face (Face Shelf card's file + strength, and the STEP 3c passes that are
  on), and the LoRA bank rows really applied (the bank's own rules: on, a file, a strength, not faces/, the loaded model's
  family) - using the Face Shelf's and LoRA bank's own helper code (found by class in the loaded modules). Saved per 11b
  picture in user\default\freedom_picture_ratings.json, with its auto-save copy; routes /freedom/ratings/rate, /get,
  /summary; box FreedomPictureScore (STEP 11c, screen only). save_pick.py calls record_pictures() in every 11b run.
- preview_pick.js viewer: a rating row right under "Send to video workflow queue" and DELETE (never on the picture):
  thumbs up good, straight face barely okay, thumbs down bad; the current rating shows; rating again replaces it; bad saves
  the rating, then opens DELETE's own Confirm / Cancel (Cancel keeps the picture, rated bad; Confirm deletes, the rating
  stays). web\picture_score.js: 11c's three tables (by art model, by prompt order, by LoRAs - names only), refreshed after
  each rating and each run.
- v04 (edit_v04_score.py, scratchpad; backup _backups\ratings_score_2026-11-10\Freedom_SDXL_v04_before_score.json; the
  user's tab checked first, no asterisk; v04 was the part B version unchanged): node 71 "STEP 11c  -  Score  -  your picture
  ratings by art model, prompt order and LoRAs" at (16900, 100), 1000 x 600, to the RIGHT of 11b - measured: 11b grows
  with its pictures (bottom 1,637 with 1-2, 2,307 with 6, it would pass 5,000 with 24), so a box under it would be
  covered. STEP 11 frame 1100 x 1600 -> 2200 x 2350; the "BEHIND THE SCENES - plumbing" frame and its 9 boxes moved 1,200
  right (places only, 17000 -> 18200). 11a note: a "Rate the pictures" paragraph.
- Tests, test ComfyUI 8197 (telemetry off), ratings_test.py + layout_11.py: run a (random face, no LoRAs) record = model,
  order 1, no face, no LoRAs; run b (trained face + the one Illustrious LoRA at 0.6) record = faces\susana_head_sdxl at
  0.4 with passes 0.3/0.2/0.1 + the LoRA at 0.6; viewer: good, then barely okay (replaced), then bad -> ask shown ->
  Cancel (kept, rated bad), then bad -> Confirm (deleted from 11b, rating kept); 11c counted 2 rated by model / order /
  LoRAs; with 6 pictures in 11b no box overlaps in STEP 11 or the plumbing frame; no page errors. Results, pictures and
  the test ratings file (moved out of user\default, only test records): logs\ratings_test_2026-11-10\.
- Found: starting a test ComfyUI clears REPO_comfyUI\temp, which the user's ComfyUI shares (it holds the 11b grid's
  pictures); the auto-saved copies in output\ are not touched.
- The user's ComfyUI (8188) still runs the old code: a restart (c in the start window) and a page reload are needed for
  parts A and B.

## 34. Keyword boxes filled by the rules (Q147 = 1), and "danbooru website is old, find another way to read the website"

- Danbooru's website answered every automatic request (curl, and the app's own urllib request, once) with a Cloudflare
  "Just a moment..." check, 403. Not got around. The user then wrote: "danbooru website is old, find another way to read
  the website". Found: the a1111-sd-webui-tagcomplete project publishes Danbooru's tag list with Danbooru's picture counts
  on GitHub (tags/danbooru.csv, "as of 2024-12-22", commit 2025-01-03; 140,782 tags, 30,782 general); read with a plain
  request. Only general tags (category 0) are used.
- New freedom_checkpoint_prefix\keywords.py: the 2026-10-08 sort groups (16 pose groups; expressions and body to 7c, camera
  and framing and light to 7d, Q141 = 2), parse_word_list (the maker's CSV forms, "word,count" lines), find_developer_lists
  (gist / rentry / raw .csv links in the maker's text and pages), find_parent_lists (Civitai model pages the maker links),
  danbooru_counts (the GitHub copy), keyword_step (never overwrites; a FAILED look-up saves nothing; "None found ..." when
  there is no list). model_adder.py: step 5d calls it after the 8b sizes (civ gets model_id, gather returns civ_html);
  "Remove checkpoint/model" now also removes the model's keyword file (DATA_DIRS). checkpoint_picker.js: ADD_HELP bullet
  "The words the model learned", "What it fills in" and the Remove warning name 7c/7d.
- Dry run for the 8 models from their live Civitai pages into a scratch store (kw_dry_run.py; result copied to
  logs\actions_poses_research_2026-11-09\keyword_fill_dry_run_2026-11-10.json): bigASP - its developer's 2 gists, 39,762
  words, 7c 4,263 / 7d 123 lines, identical to today's file after one fix (ties: phrases before tags, as on 10-08); Big Lust
  - its parent "bigASP" page's lists, the same; CyberRealistic Pony and Realism Illustrious - Danbooru, 30,782 tags, 7c 606 /
  7d 123 lines, marked as Danbooru picture counts; DreamShaper, LUSTIFY V7, RealVisXL, RealVisXL Lightning - "None found"
  (LUSTIFY's V8/V9 lists are not linked from the V7 text or its model page).
- Written to user\default\checkpoint_keywords\ for the 6 models without a file (bigASP and Big Lust kept as they are); the
  running ComfyUI serves them (read-only GET checked). Add model itself was not run on a real new model.
- Test ComfyUI 8197 stopped. Open questions: none.

## 35. "recheck the add checkpoint/model process and make sure all data goes to the correct spot." (2026-11-10)

- Destinations checked in the code: Add model writes 9 places, and each is the folder its box reads - checkpoint_description
  (1c), checkpoint_hints keys 7c/7d/actions/7e/7f (7e, 7f, 7g, 7h, 7j charts; hints_panel.js PARTS), checkpoint_prefix
  (7e starting words), checkpoint_negative (7i), freedom_negative_slots.json (7j shelf preset), portrait_presets\ksampler +
  checkpoint_settings (9b), canvas_sizes (8b), checkpoint_keywords (7c/7d).
- End to end: addmodel_e2e.py (scratchpad, copy in logs\addmodel_recheck_2026-11-10\) runs the real run_job on an
  INSTALLED model (no file moved) with USER, CANVAS_STORE, NEG_SHELF, KS_PRESETS and LOOKUP_STORE pointed at a scratch
  folder and the login popup answered "less accurate way / skip" automatically. Checked afterwards: no real data file
  changed. All 8 models: state done, no login popup.
- Found and fixed in model_adder.py (backup _backups\ratings_score_2026-11-10\model_adder_before_recheck_fixes.py):
  1. Article links on civitai.red were not followed (DOC_LINK knew only civitai.com) - CyberRealistic Pony's "Pony
     Prompting: Master Guide" was never read. Now both addresses.
  2. Civitai article pages no longer hold their text where read_doc looked (1 line of the guide); civitai.red answers 403.
     Articles are now read from Civitai's public API api/v1/articles/<id> (the page is the fall-back).
  3. The guide was then skipped as "it does not name this model": an article whose author is the model's own maker now
     counts (ARTICLE_AUTHOR, civ creator "Cyberdelia").
  4. The article filter (only sentences with you/use/add/write/recommend/understands) dropped the guide's pose lines; an
     article whose title says guide / prompting / tips / tutorial / how to keeps its lines (training sentences still out).
  5. The don't-want near-copy check dropped score_6 and score_5 (found 2026-10-04, never fixed): words that differ in a
     number are now different words.
  6. A face-repair tool's setting ("Mask only the top k largest", ADetailer) landed in the 7h body and face rows: TOOL_WORDS
     lines now go to the settings rows and stay out of body and actions.
  7. Camera and framing lines ("Composition - view angle ... framing (full body / portrait)") landed in 7h: new group
     "camera" (CAMERA_WORDS) -> 7f row "Camera, framing, light and scene from the makers", kept out of 7h (Q142 = 4:
     the 7f chart keeps camera, light, scene and settings).
  8. bigASP's camera advice (DSLR) was crowded out by six example prompts: camera lines that tell the reader something
     (USAGE words) come first. (A first try that sorted out example prompts by commas made 7h worse and was undone.)
- Results after the fixes (logs\addmodel_recheck_2026-11-10\): Pony 7g = the guide's "Pose / Action ...", "BREAK - only
  when there are multiple characters", "For posture and (especially NSFW) actions, the Danbooru Tag Groups wiki is the
  reference"; Pony 7i don't-want words start "score_6, score_5, score_4"; bigASP 7g = "Multiple characters ... still
  rough", 7f camera row 1 = the DSLR advice; Realism Illustrious 7g = its pose claim; RealVisXL / DreamShaper / LUSTIFY:
  "None found" rows; keyword lists as in section 34.
- ADD_HELP (checkpoint_picker.js): the makers' pages read (both Civitai addresses, a maker's own family guide), the new
  "Camera, framing, light and scene" bullet, face-repair settings under Settings.
- Found, NOT changed (asked as Q148): when the maker's words name no 9b setting, Add model keeps the old 9b settings
  (euler_ancestral / normal / 30 / 5) - Big Lust and LUSTIFY came out that way, although their saved presets (2026-10-03)
  came from the makers' own example pictures (Big Lust: all 10 used 50 steps, CFG 7, DPM++ 2M SDE, sgm_uniform). Add model
  already reads those pictures for 8b. Also noted: Pony's other people's pictures now favour 40 steps (34 against 30 for
  30 steps), so a fresh Add model gives 40; the saved Pony preset (30) is never overwritten.
- These code changes take effect after the ComfyUI restart (the same one parts A and B need).

## 36. "1 add this to the add model process for future checkpoint/models" (Q148), 2026-11-10

- Q148 answered: 1. Backups _backups\ratings_score_2026-11-10\ks_from_text_before_q148.py, model_adder_before_q148.py.
- ks_from_text.py: apply_maker_pictures(res, metas, source) - for each 9b setting the maker's WORDS do not name, the
  most-used value in the settings saved in the maker's own example pictures of this version; the schedule only from the
  pictures made with the method in use (a first version also counted other methods' pictures and gave Pony's Euler a the
  Karras of its maker's DPM++ pictures - fixed); runs after apply_community, so a written value and the counting of other
  people's pictures inside a maker's range are never changed. _maker_pics_text: the 9b row says "The people who made X give
  no steps on their pages, but they posted example pictures of this version that show their settings, and all 13 of them
  used 50 ..." (with the counts when not all agree) and names the source.
- model_adder.py: read_maker_pictures(civ) reads the maker's example pictures ONCE (the login popup now says "for STEP
  9b's settings and STEP 8b's picture sizes"); run_job uses it for 9b, then hands it to canvas_step (8b) - before, 8b
  read them itself. The report line: "from the maker's words: ...; from the maker's example pictures: ...; old 9b setting
  (named nowhere): ...". ADD_HELP (checkpoint_picker.js) says so.
- End to end (addmodel_e2e.py, scratch folder; results logs\addmodel_recheck_2026-11-10\q148_maker_pictures\): Big Lust
  dpmpp_2m_sde / sgm_uniform / 50 / 7 (13 pictures; method 12 of 13) and LUSTIFY dpmpp_2m_sde / karras / 35 / 3.5 (6 of 19
  pictures with settings) - both the same as their presets made by hand on 2026-10-03; RealVisXL: CFG 7 from 20 pictures,
  the rest from the maker's words - the same as saved; CyberRealistic Pony: schedule stays normal (none of the maker's
  pictures used Euler a). No real data file changed. No login popup.
- Takes effect after the ComfyUI restart. Open questions: none.

## 37. "whats next" (2026-11-10)

- Answered with a 4-step plan, no question asked (no open questions in this repo):
  1. The user restarts ComfyUI (c + Enter in the start_comfyui window), reloads the page and opens v04 again; does NOT
     press Save in the page then open (it still held the old layout); on the phone, opens v04 again from My Workflows.
  2. Claude then opens v04 in its own hidden browser, read-only, and checks 7g, the six order buttons and the tick box,
     11c, the viewer's rating row, and 11b two across (that screen check had been waiting since 2026-11-09).
  3. The user trims 7f and 7g (7g starts as a clone of 7f, so both hold the same words): action and pose words in 7g,
     camera, framing, light and scene words in 7f, then presses both green buttons.
  4. Tick "Make all six orders", press Run, rate the six pictures in the viewer; 11c starts counting.
- Stated as not done / not tested: Add model never tried on a brand-new model (only the 8 installed ones, end to end into
  a scratch folder); Add model's file window and the source line it writes still say the old name "Add model"; the
  near-copy check does not catch "two boys" against "2boys"; the repo CLAUDE.md STEP 7 notes still use the old letters and
  the old keyword-box description (not edited - CLAUDE.md is not the notes file).

## 38. "restarted" (2026-11-10): the read-only check on the user's ComfyUI (8188)

- Server check (curl, GET only): /object_info knows FreedomActionsPrompt and FreedomPictureScore; FreedomFinalPrompt
  outputs ['prompt', 'negative', 'order'], OUTPUT_IS_LIST [True, True, True]. So the restart loaded parts A and B, the
  keyword step, the recheck fixes and Q148.
- Page check: live_check.py (scratchpad), headless Playwright with ComfyUI's venv python, v04 fetched from the server's
  own file and loaded into a hidden page on 8188 - the user's Chrome tab was not touched and nothing was saved. Results:
  - unknown box types: none. Titles found: 7f "Camera, framing, lighting, scene", 7g "Actions and poses", 7h Physical,
    7i Negative Summary Signal, 7j Don't-want, 7k FINAL COMBINED PROMPT, 11a, 11b, 11c "Score".
  - 7g hints title: "Actions and poses hints for realismIllustriousBy_v55FP16".
  - 7g shelf: the check read only its slot setting (actions_slot = 3, the third saved prompt picked). It did NOT count
    the presets on the shelf. The reply to "restarted" said "its shelf, showing 3 saved prompts" - that was a wrong
    reading of this number. The count "3 of the 6 copies shown for the Illustrious model" comes from the 2026-11-09
    test copy (section 29), not from this check. Checked afterwards in the file (user\default\freedom_actions_slots.json,
    read only): 6 presets, 3 named rf_Illustrious_family_* (cowgirl_pussy-juice, cow_girl_pussy_juice_02,
    doggystyle_pussy_juice) and 3 rf_plainSDXL_family_*. So by the family rule the shelf does show 3 for this model; the
    number in the reply was right, but the live check had not shown it.
  - 7k: six buttons "1 - looks, actions, camera" ... "6 - camera, actions, looks", 1 green, tick box 0 px above the
    first row.
  - 11c text starts "Your ratings from the STEP 11b picture viewer ..."; empty (nothing rated yet).
  - 11b grid columns "476px 476px" = two across (closes the 2026-11-09 screen check).
  - STEP 8b batch_size 1.
  - 7c / 7d headings: "Loaded model's preferred prompt words for actions and poses" / "... for camera, framing, lighting,
    scene", with "ACTIONS AND POSES" and "CAMERA, FRAMING AND LIGHT" inside.
  - 7k watcher: "Out of date: Actions and poses changed - press its green button." Expected: 7g is a clone of 7f with the
    same words and has never had its green button pressed.
  - page errors: none.
- Screenshots: logs\addmodel_recheck_2026-11-10\live_after_restart_7k.png, _7f.png, _11c.png. The 7f picture viewed:
  7f and 7g side by side, no overlap.
- Not checked on the live page: the viewer's rating row (it shows only when a picture is opened; no pictures were made
  in this check). It passed on the test copy (section 33).
- Waiting on the user: step 3 of section 37 (trim 7f / 7g, press both green buttons), then the six-order Run and rating.
  Open questions: none.

## 39. "If you haven't already, add yesterdays activity in painful detail to yesterdays existing log in the logs folder." (2026-11-10)

- Checked: sections 1-29 (2026-11-09) and 30-36 (after midnight, same session) were already written in this file. Added
  sections 37 and 38 (the "whats next" plan and the post-restart check), read back from the session transcript, with the
  exact check results. While doing so, found that the "3 saved prompts" in the "restarted" reply rested on a misread
  number (section 38); the shelf file was then read and confirms 3 for the Illustrious family.
