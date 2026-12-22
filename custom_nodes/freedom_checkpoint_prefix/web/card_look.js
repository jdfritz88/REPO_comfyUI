// 1c's card look for every box in a workflow that carries the mark (user, 2026-11-07, Q113 = 4, Q115 = 2, Q114 = 1).
//
// Only a workflow whose file has  extra.freedom_card_look = 1  gets it (Freedom_SDXL_v04). Every other workflow
// looks exactly as before: nothing here runs on its boxes.
//
// What it does, all with the add-on tools ComfyUI publishes for add-ons (node.widgets, addDOMWidget, widget.value /
// widget.callback) - no style rule aimed at ComfyUI's own page code, so ComfyUI updates do not undo it:
//  1. ComfyUI's own settings (numbers, lists, on/off, text) and the notes are shown by OUR cards. ComfyUI's real
//     setting stays in the box, not drawn, and keeps its value: it is what is saved and sent at Run, the same way
//     1c's model setting and 11b's name and folder settings already work. Our card reads it and writes it.
//  2. Our own panels (the parts our other scripts draw) get 1c's card look: no dark panel behind, each part its own
//     dark card with a thin gray border and round corners, 1c's chart cells and typing boxes. Buttons keep their own
//     colors, and a part that glows, blinks or has its own colored frame keeps its own look (user, 2026-11-07).
//  3. The colors (1c's title bar, one body color per group) are not here: they are saved in the v04 file itself.
// 1c itself is the model, so its panel is left as it is.
import { app } from "../../scripts/app.js";

const MARK = "freedom_card_look";
const PANEL = "freedom_card_look";
const CARDED = new Set(["combo", "number", "slider", "toggle", "text", "customtext", "textarea", "string", "MARKDOWN", "markdown"]);

const on = () => !!app.graph?.extra?.[MARK];

function css() {
  if (document.getElementById("freedom-card-look-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-card-look-css";
  // Everything below only applies to our own elements (fcl-*), and only while a marked workflow is on screen.
  s.textContent = `
    /* ---- our cards for ComfyUI's settings and the notes (1c's look) ---- */
    .fcl [hidden] { display: none !important; }
    .fcl { font: 13px/1.4 sans-serif; color: #ccc; padding: 6px 8px; margin: 0 4px; box-sizing: border-box;
           display: flex; flex-direction: column; gap: 6px; }
    .fcl.gap-top { padding-top: 42px; }        /* two line spaces from the part above (item 16, user: two not four) */
    .fcl.gap-bottom { padding-bottom: 42px; }
    .fcl .row { display: flex; align-items: stretch; min-height: 28px; }
    .fcl .lab { width: 34%; flex: none; box-sizing: border-box; padding: 4px 6px; color: #cde3ff; background: #262626;
                border: 1px solid #444; border-right: none; border-radius: 6px 0 0 6px; overflow-wrap: anywhere; }
    .fcl .val { flex: 1; min-width: 0; box-sizing: border-box; padding: 3px 6px; background: #262626; border: 1px solid #444;
                border-radius: 0 6px 6px 0; display: flex; align-items: center; gap: 6px; }
    .fcl .row.dis .val, .fcl .row.dis .lab { opacity: 0.55; }
    .fcl select, .fcl input[type=text], .fcl input[type=number] {
      flex: 1; min-width: 0; font: 13px sans-serif; background: #111; color: #eee; border: 1px solid #555; border-radius: 3px;
      padding: 2px 6px; box-sizing: border-box; }
    .fcl input[type=range] { flex: 2; min-width: 60px; accent-color: #4a86c8; }
    .fcl input[type=number].num { flex: 1; max-width: 110px; }
    .fcl input[type=number] { -moz-appearance: textfield; appearance: textfield; text-align: center; }
    .fcl input[type=number]::-webkit-inner-spin-button, .fcl input[type=number]::-webkit-outer-spin-button { -webkit-appearance: none; margin: 0; }
    .fcl button.pm { flex: none; width: 28px; padding: 0; font: bold 15px sans-serif; }
    .fcl input[type=number].slotnum { flex: none; width: 70px; }
    .fcl .ofn { flex: none; color: #cde3ff; white-space: nowrap; }
    /* 10c (face repaint): a description column left of the setting names, moved from 10a (user, 2026-11-08). It starts twice as
       wide as the value column; drag its right edge to change its width (kept in the box's properties). */
    /* the description : value width ratio is 2 : 1 to start; a drag changes the ratio (--dr), so the rows always fill the box */
    .fcl.fd .row { display: grid; grid-template-columns: var(--cols, 154px 1fr 2fr); align-items: stretch; width: 100%; }
    .fcl.fd .row > * { min-width: 0; }
    .fcl.fd .desc { position: relative; box-sizing: border-box; padding: 4px 8px;
                    background: #262626; border: 1px solid #444; border-left: none; border-radius: 0 6px 6px 0; color: #ddd;
                    overflow-wrap: anywhere; }
    .fcl.fd .val { border-radius: 0; }
    /* two line spaces (36 px) under "Reset to Developer's Defaults": the presets panel already has 45 px under that
       button (its message line and its own padding), so the cards are pulled up 9 px */
    .fcl.fd.gap-top { padding-top: 0; margin-top: -14px; }
    /* "FaceDetailer Presets" in the same format as 1c's "Checkpoint/model description" row: 12 px plain letters #eee
       on a card with a thin border (user, 2026-11-08) */
    body.freedom-card .fdp .t { font-family: sans-serif !important; font-weight: normal !important; color: #eee !important;
                                background: #262626; border: 1px solid #444; border-radius: 6px; padding: 5px 6px; }
    .fcl.fd .desc b { color: #fff; } .fcl.fd .desc code { background: #262626; padding: 0 3px; border-radius: 3px; }
    .fcl.fd .lab { width: auto; border-radius: 6px 0 0 6px; }
    .fcl.fd .dgrip { position: absolute; top: 0; left: -5px; width: 10px; height: 100%; cursor: ew-resize; z-index: 2;
                     touch-action: none; }
    .fcl.fd .dgrip:hover, .fcl.fd .dgrip.on { background: rgba(255,255,255,0.18); }
    .fcl button.dflt { flex: none; margin-left: auto; }
    .fcl .fcl-blink { animation: fclblink 0.35s ease-in-out 3; }
    @keyframes fclblink { 50% { outline: 2px solid #f0c060; background: #4a3a10; } }
    .fcl .info { background: #262626; border: 1px solid #444; border-radius: 6px; padding: 4px 8px; color: #ddd; }
    .fcl select:focus, .fcl input:focus, .fcl textarea:focus { outline: none; background: #111; border-color: #4a86c8; }
    .fcl textarea { width: 100%; box-sizing: border-box; resize: none; display: block; height: var(--h, 6em);
                    font: 13px/1.4 sans-serif; background: #111; color: #eee; border: 1px solid #555; border-radius: 3px; padding: 4px 6px; }
    .fcl .val.tall { display: block; padding: 4px 6px; }
    .fcl .wired { color: #888; font-style: italic; }
    .fcl button { font: 12px sans-serif; padding: 2px 10px; background: #333; color: #eee; border: 1px solid #666;
                  border-radius: 3px; cursor: pointer; }
    .fcl button:hover { background: #444; }
    .fcl button.on { background: #2b5f9e; border-color: #4a86c8; }
    .fcl button:disabled { cursor: default; }
    /* the space under a tall box is also the grip that changes its height (item 17) */
    /* 7c / 7d's word lists get the same bar under their box (user, 2026-11-09: "7c and 7d text boxes need height
       controls at their bottom like 10b") */
    .fcl .grip, .fkw .grip { height: 16px; margin: -6px 0; overflow: hidden; cursor: ns-resize; touch-action: none; display: flex;
                 align-items: center; justify-content: center; }
    .fcl .grip::before, .fkw .grip::before { content: ""; width: 44px; height: 3px; border-radius: 2px; background: #aaa; }
    .fcl .grip:hover::before, .fkw .grip:hover::before { background: #fff; }
    /* a note: title row with EDIT | SAVE at its right end, then the note on its own card */
    .fcl .titlerow { position: relative; display: flex; align-items: center; gap: 10px; border: 1px solid #444; border-radius: 6px;
                     background: #262626; padding: 0 6px; min-height: 26px; }
    .fcl .titlerow .t { font: 12px sans-serif; color: #eee; }
    .fcl .titlerow .btns { margin-left: auto; display: flex; gap: 6px; }
    .fcl .msg { position: absolute; right: 0; bottom: calc(100% + 2px); color: #9cc4ff; font-size: 12px; }
    .fcl .note { background: #262626; border: 1px solid #444; border-radius: 6px; padding: 6px 10px; height: var(--h, auto);
                 overflow-y: auto; box-sizing: border-box; color: #ddd; }
    .fcl .note h1, .fcl .note h2, .fcl .note h3 { color: #fff; margin: 8px 0 4px; font-weight: 600; }
    .fcl .note h1 { font-size: 18px; } .fcl .note h2 { font-size: 16px; } .fcl .note h3 { font-size: 14px; }
    .fcl .note p { margin: 0 0 8px; } .fcl .note .blank { height: 1.4em; } .fcl .note ul, .fcl .note ol { margin: 0 0 8px; padding-left: 20px; }
    .fcl .note code { background: #262626; padding: 0 3px; border-radius: 3px; }
    .fcl .note a { color: #8cc4ff; }
    .fcl .note hr { border: none; border-top: 1px solid #444; }
    .fcl .note table { border-collapse: collapse; margin: 0 0 8px; } .fcl .note td, .fcl .note th { border: 1px solid #444; padding: 2px 6px; }

    /* ---- 1c in a marked workflow: two line spaces instead of four (user, 2026-11-07, Q117 = 1). 1c's own file keeps
       four for every other workflow. Measured in v03: 74 / 72 / 56 pixels; in v04 these give 36 / 36 / 36. ---- */
    body.freedom-card .f1c .loaded { margin-bottom: 30px; }
    body.freedom-card .f1c .titlerow { margin-top: 30px; }
    body.freedom-card .f1c .addrow { margin-top: 30px; }

    /* ---- 1c's card look on our own panels ---- */
    /* buttons keep their own colors (user, 2026-11-07); a part that glows, blinks or has its own colored frame keeps
       its own look (data-fcl-keep, data-fcl-anim). The marks are data attributes, not classes: some panels rewrite an
       element's class every few seconds (11b's last-run line), which wiped class marks and made it blink. */
    body.freedom-card [data-fcl-root]:not([data-fcl-keep]):not([data-fcl-anim]) { background: transparent !important; border-color: transparent !important; box-shadow: none !important; }
    body.freedom-card [data-fcl-sec]:not([data-fcl-keep]):not([data-fcl-anim]) { background: #262626 !important; border: 1px solid #444 !important; border-radius: 6px !important;
                                 padding-left: 6px !important; padding-right: 6px !important; box-sizing: border-box !important; }
    body.freedom-card [data-fcl-root] textarea:focus, body.freedom-card [data-fcl-root] input[type=text]:focus {
      background: #111 !important; border-color: #4a86c8 !important; outline: none !important; }
    body.freedom-card [data-fcl-root] th { background: #262626 !important; color: #cde3ff !important; font-weight: normal !important; }
    body.freedom-card [data-fcl-root] td { background: #262626 !important; }
    body.freedom-card [data-fcl-root] th, body.freedom-card [data-fcl-root] td { border-color: #444 !important; }
    /* 9b: a double space (two lines, 36 px) between "This model's preset: ..." and the preset menu row (user, 2026-11-08) */
    body.freedom-card .fks .own { margin-bottom: 36px; }

    /* ---- 11b in a marked workflow (user, 2026-11-07, second round) ---- */
    /* the AUTO-SAVE banner is gone; the active auto_save button (off, or on - keep every picture) has the glowing frame
       instead, in the colors of the "Set Auto Save Folder" button (#39547a frame, #26364e body, #dce9ff letters) */
    body.freedom-card .pp-root .pp-banner { display: none !important; }
    body.freedom-card .pp-foot .autorow .sw button.on { outline: 3px solid #d4a72c; outline-offset: 2px;   /* 3 px, was 2 (user, 2026-11-08) */
                                                        animation: fclsw 2.4s ease-in-out infinite; }
    /* yellow since 2026-11-08 (user) - the gold of 1c's model name and the blink color */
    @keyframes fclsw { 0%, 100% { box-shadow: 0 0 0 2px rgba(240,192,96,0.25); outline-color: #d4a72c; }
                       50% { box-shadow: 0 0 12px 5px rgba(240,192,96,0.85); outline-color: #ffd479; } }
    /* 11b's auto_save button that is not in use: the same gray as 10c's unused "repaint" button (#55575c, letters
       #a0a0a0) (user, 2026-11-08) */
    body.freedom-card .pp-foot .autorow .sw button:not(.on) { background: #55575c !important; color: #a0a0a0 !important;
                                                              border-color: #55575c !important; }
    /* 11b's Save Image in the colors of "on - keep every picture" (green #2e8b3d, frame #3fb950, white letters), no glow
       (user, 2026-11-08). Before a picture is ticked it is still faded, as before, because it cannot save anything yet. */
    body.freedom-card .pp-foot .save { background: #2e8b3d !important; border-color: #3fb950 !important; color: #fff !important;
                                       font-weight: normal !important; padding: 4px 10px !important; }   /* the same letters as "on - keep" too */
    /* no fading while no picture is ticked: the words look like every other button's (user, 2026-11-08). The button
       still does nothing until a picture is ticked, as before. */
    body.freedom-card .pp-foot .save:disabled { opacity: 1 !important; }
    /* 10c's repaint OFF | repaint ON: the button in use gets the same yellow glowing frame as 11b's (3 px) */
    body.freedom-card .fdp .fdpair { padding: 5px; overflow: visible !important; }   /* room for the frame on every side */
    body.freedom-card .fdp .fdpair button.on { outline: 3px solid #d4a72c; outline-offset: 2px; position: relative; z-index: 1;
                                               animation: fclsw 2.4s ease-in-out infinite; }
    /* a card gap (4 px) under the pictures and between every row; each row its own card; a double space
       (two lines, 36 px; user: "double spaces", not double card gaps) above the Save Image row and above the video row */
    body.freedom-card .pp-root .pp-grid { margin-bottom: 36px; }   /* a double space under the pictures (user, 2026-11-07; was a 4 px card gap) */
    body.freedom-card .pp-root .pp-foot.pp-foot[data-fcl-sec], body.freedom-card .pp-root .pp-foot { background: transparent !important; border: none !important; padding: 0 !important;
                                          gap: 4px !important; }
    body.freedom-card .pp-foot > .pp-row, body.freedom-card .pp-foot > .pathrow, body.freedom-card .pp-foot > .pp-lastrun {
      background: #262626; border: 1px solid #444; border-radius: 6px; padding: 4px 6px; margin: 0; box-sizing: border-box; }
    /* filename_prefix right next to Open Folder, not pushed to the far right (user, 2026-11-07) */
    body.freedom-card .pp-foot .namebox { margin-left: 0 !important; }
    /* the two folder rows: a vertical card gap between the buttons and filename_prefix: (user, 2026-11-07) - the row
       itself has no card; the buttons sit on one card, filename_prefix: on another, 4 px apart */
    body.freedom-card .pp-foot > .pp-row.fcl-split { background: transparent; border: none; padding: 0; gap: 4px; }
    body.freedom-card .pp-foot .fcl-btngroup, body.freedom-card .pp-foot .fcl-split > .namebox {
      display: flex; gap: 6px; align-items: center; background: #262626; border: 1px solid #444; border-radius: 6px;
      padding: 4px 6px; box-sizing: border-box; }
    /* the last-run line and the two "... writes to" lines in the same letters as the "To send an image ..." line
       (#999, the same size, a little faded, from the left); a PROBLEM on the last-run line stays red */
    body.freedom-card .pp-foot > .pp-lastrun, body.freedom-card .pp-foot > .pathrow {
      color: rgba(153,153,153,0.8) !important; opacity: 1; font-size: inherit !important; font-weight: normal !important; text-align: left !important; }
    body.freedom-card .pp-foot > .pp-lastrun.bad { color: #f77 !important; opacity: 1; font-weight: bold !important; }
    body.freedom-card .pp-foot > .gap { height: 28px !important; }   /* 4 + 28 + 4 = 36 px, a double space (two lines) */

    /* ---- read-only boxes are gray (user, 2026-11-09) ---- */
    /* "all boxes in all nodes that are read-only must have a gray background that does not blend into the font color;
       if the read-only box has edit/save buttons, then the background should become temporarily black while being
       edited." A field (data-fcl-rof) is gray only while it is read-only or switched off; a display box (data-fcl-rov:
       notes, charts, word lists, descriptions, the final prompt) is gray unless it holds a typing box, which EDIT puts
       in and which stays black (#111). Portrait Master's words in 7g exist only in random face, so they are gray only
       then (user: "applies to those text boxes only while in random-face mode"). The attribute is repeated so this
       wins over the cards' own background rule.
       2026-11-10 (user, Q158): "even the masterpeice background is too bright it blends with the frame. Lets go a head
       and make all read only font into a light gray. And then restore when its editsble." So the gray is now #262626
       (very dark gray: clearly apart from every group's frame color, #3f4a6a-#6a5f3a, and still lighter than the
       black #111 of a box you can type in), and every letter in a read-only box is light gray #b0b0b0 (7 : 1 on
       #262626). A box opened for typing gets its own colors back. Buttons keep theirs. */
    body.freedom-card [data-fcl-rof][data-fcl-rof][data-fcl-rof][data-fcl-rof]:is([readonly], :disabled),
    body.freedom-card [data-fcl-rov][data-fcl-rov][data-fcl-rov][data-fcl-rov]:not(:has(textarea:not([readonly]))),
    body.freedom-card [data-fcl-rov][data-fcl-rov][data-fcl-rov][data-fcl-rov]:not(:has(textarea:not([readonly]))) :is(td, th) {
      background: #262626 !important; color: #b0b0b0 !important; }
    body.freedom-card [data-fcl-rov][data-fcl-rov][data-fcl-rov][data-fcl-rov]:not(:has(textarea:not([readonly]))) :not(button, button *) {
      color: #b0b0b0 !important; }
    body.freedom-card [data-fcl-rof][data-fcl-rof][data-fcl-rof][data-fcl-rof]:is([readonly], :disabled)::placeholder { color: #8a8a8a !important; }
    body.freedom-card [data-fcl-rov][data-fcl-rov][data-fcl-rov][data-fcl-rov].empty { color: #8a8a8a !important; }
    /* ---- one shade everywhere (user, 2026-11-10: "This image shows inconsistent text box shades from top to bottom!",
       Q160 = 1) ---- */
    /* Every surface you cannot type in is #262626 (above: the cards, label columns, notes, charts, rows), every letter
       on it light gray #b0b0b0. Every box or menu you can change is black #111 with bright letters. Not changed:
       buttons, warning lines (they stay red, Q160 = 1), the confirm boxes' red question, and the parts that glow, blink
       or have their own colored frame (data-fcl-keep / data-fcl-anim, user 2026-11-07). */
    body.freedom-card :is([data-fcl-root], .fcl)[data-fcl-root] *:not(button, button *, textarea, input, select, option,
        .err, .err *, .bad, .bad *, .over, .warn, .ask, .f1c-ask-text, .fpsl-ask-text, .f1c-type, .fls-confirm, .fls-confirm *,
        [style*="#fbb"], [style*="#fbb"] *, [data-fcl-keep], [data-fcl-keep] *, [data-fcl-anim], [data-fcl-anim] *),
    body.freedom-card .fcl.fcl *:not(button, button *, textarea, input, select, option, .err, .err *, .bad, .bad *, .over,
        .warn, [data-fcl-keep], [data-fcl-keep] *, [data-fcl-anim], [data-fcl-anim] *) {
      color: #b0b0b0 !important; }
    body.freedom-card :is([data-fcl-root], .fcl) :is(textarea, input[type=text], input[type=number], input:not([type]), select):not([readonly]):not(:disabled) {
      background: #111 !important; color: #eee !important; }
    /* a panel that is itself one card (its own words, no parts inside) gets the same letters */
    body.freedom-card [data-fcl-root][data-fcl-root][data-fcl-root]:not([data-fcl-keep], [data-fcl-anim], .err, .bad, .over, .warn) {
      color: #b0b0b0 !important; }
    /* 1c (its own look since 2026-11-07) gets the same shades: the model's name, "Loaded now", the position, the
       description chart's title row and both columns */
    body.freedom-card .f1c :is(.name, .loaded, .posrow, .pos, .titlerow, th, td) { background: #262626 !important; }
    body.freedom-card .f1c *:not(button, button *, textarea, input, select, option, .err, .err *, .bad, .bad *,
        .f1c-ask-text, .f1c-type, [style*="#fbb"], [style*="#fbb"] *) { color: #b0b0b0 !important; }
    body.freedom-card .f1c td textarea:not([readonly]) { background: #111 !important; color: #eee !important; }
    /* the face tiles (3b), 11b's "is on", 7k's tick-box line, and the hints charts' body: the same gray. The hints
       charts keep their green frame line (their own colored frame, user 2026-11-07); only the inside changes. */
    body.freedom-card :is(.ffs-card, .as-state, .box.score) { background: #262626 !important; }
    body.freedom-card .fhint { background: #262626 !important; }
    body.freedom-card .fhint .t { color: #b0b0b0 !important; }
    body.freedom-card [data-fcl-root] label:has(> input[type=checkbox]) { background: #262626 !important; }`;
  document.head.appendChild(s);
}

// ---------- a tiny Markdown reader for the notes (headings, bold, italics, code, lists, links, rules, tables) ----------
const esc = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
function inline(t) {
  return esc(t)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/(^|[^*])\*([^*\s][^*]*)\*/g, "$1<i>$2</i>")
    .replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
}
function markdown(src) {
  const out = []; let list = null; let para = []; let table = null; let blanks = 0;
  const flushPara = () => { if (para.length) { out.push("<p>" + para.map(inline).join("<br>") + "</p>"); para = []; } };
  const flushList = () => { if (list) { out.push(`</${list}>`); list = null; } };
  const flushTable = () => { if (table) { out.push("<table>" + table.join("") + "</table>"); table = null; } };
  for (const raw of String(src || "").split(/\r?\n/)) {
    const line = raw.replace(/\s+$/, "");
    let m;
    if (/^\s*\|.*\|\s*$/.test(line)) {
      flushPara(); flushList();
      if (/^\s*\|[\s:|-]+\|\s*$/.test(line)) continue;              // the |---|---| line
      const cells = line.trim().slice(1, -1).split("|").map((c) => "<td>" + inline(c.trim()) + "</td>").join("");
      (table = table || []).push("<tr>" + cells + "</tr>");
      continue;
    }
    flushTable();
    if (!line.trim()) { flushPara(); flushList(); blanks++; continue; }
    // each blank line beyond the first keeps its space (user, 2026-11-08: paragraph space did not show after SAVE)
    for (; blanks > 1; blanks--) out.push('<div class="blank"></div>');
    blanks = 0;
    if ((m = line.match(/^(#{1,6})\s+(.*)$/))) { flushPara(); flushList(); const n = Math.min(3, m[1].length); out.push(`<h${n}>${inline(m[2])}</h${n}>`); continue; }
    if (/^\s*(-{3,}|\*{3,})\s*$/.test(line)) { flushPara(); flushList(); out.push("<hr>"); continue; }
    if ((m = line.match(/^\s*[-*+]\s+(.*)$/))) { flushPara(); if (list !== "ul") { flushList(); out.push("<ul>"); list = "ul"; } out.push("<li>" + inline(m[1]) + "</li>"); continue; }
    if ((m = line.match(/^\s*\d+[.)]\s+(.*)$/))) { flushPara(); if (list !== "ol") { flushList(); out.push("<ol>"); list = "ol"; } out.push("<li>" + inline(m[1]) + "</li>"); continue; }
    flushList(); para.push(line.trim());
  }
  flushPara(); flushList(); flushTable();
  return out.join("");
}

// ---------- STEP 7 shelves: the explanation under the name row (user, 2026-11-07, Q122 = 2, Q123 = 1) ----------
const FAMILY_TEXT = "Saved prompts are kept by family, not by model. A family is a group of models built the same way. " +
  "This app knows three: plainSDXL, Pony and Illustrious. This shelf only shows the prompts saved for the family of the " +
  "model picked in STEP 1c, because a prompt written for one family may not work as well with another. When you save a " +
  "prompt, it is named after that family, for example rf_Illustrious_family_doggystyle. rf_ means random face and tf_ " +
  "means trained face.";
const SHELF_INFO = {
  FreedomScenePrompt: { name: "scene_name", slot: "scene_slot", text: FAMILY_TEXT },
  FreedomActionsPrompt: { name: "actions_name", slot: "actions_slot", text: FAMILY_TEXT },   // STEP 7g (2026-11-09)
  FreedomPhysicalPrompt: { name: "physical_name", slot: "physical_slot",
    text: FAMILY_TEXT + " This shelf also only shows the prompts for the face mode picked in STEP 2a." },
  FreedomNegativePrompt: { name: "negative_name", slot: "negative_slot", text: FAMILY_TEXT },
};

// ---------- 10c: the FaceDetailer maker's own values, asked once from ComfyUI ----------
let fdDefaultsCache = null;
async function fdDefaults() {
  if (fdDefaultsCache) return fdDefaultsCache;
  try {
    const r = await fetch("/freedom/pm/defaults?node=FaceDetailer");
    const d = await r.json();
    if (d && d.FaceDetailer && Object.keys(d.FaceDetailer).length) fdDefaultsCache = d.FaceDetailer;
  } catch (e) { /* not cached: asked again at the next press */ }
  return fdDefaultsCache;
}
function blinkEl(el) { el.classList.remove("fcl-blink"); void el.offsetWidth; el.classList.add("fcl-blink"); }

// ---------- helpers ----------
const kind = (w) => {
  const t = String(w.type || "");
  if (t === "MARKDOWN" || t === "markdown") return "note";
  if (t === "toggle") return "toggle";
  if (t === "combo") return "combo";
  if (t === "number" || t === "slider") return "number";
  if (t === "customtext" || t === "textarea" || w.options?.multiline) return "longtext";
  return "text";
};
const isHidden = (w) => w.type === "hidden" || w.hidden === true || w.options?.hidden === true;
const wired = (node, w) => (node.inputs || []).some((i) => i.widget?.name === w.name && i.link != null);
function comboValues(w) {
  let v = w.options?.values;
  if (typeof v === "function") { try { v = v(w, app.graph); } catch { v = []; } }
  return Array.isArray(v) ? v : [];
}
function numOpts(w) {
  const o = w.options || {};
  const step = o.step2 != null ? o.step2 : (o.step != null ? o.step / 10 : 1);
  return { min: o.min, max: o.max, step: step || "any", precision: o.precision, round: o.round };
}
function decimals(w) {
  const o = w.options || {};
  if (o.precision != null) return o.precision;
  const st = numOpts(w).step;
  if (typeof st !== "number" || st >= 1) return 0;
  return Math.min(6, Math.max(0, Math.ceil(-Math.log10(st) - 1e-9)));
}
function fmtNum(w) { const v = Number(w.value); return Number.isFinite(v) ? v.toFixed(decimals(w)) : w.value; }
function stopKeys(el) {
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown", "keyup", "copy", "paste"]) el.addEventListener(ev, (e) => e.stopPropagation());
}

// Write a value the way ComfyUI's own setting would: set it, then run its own reaction (callback).
function setValue(node, w, v) {
  const old = w.value;
  w.value = v;
  try { w.callback?.(w.value, app.canvas, node, null, null); } catch (e) { console.warn("[freedom card look]", w.name, e); }
  try { node.onWidgetChanged?.(w.name, w.value, old, w); } catch {}
  node.setDirtyCanvas?.(true, true);
  app.graph?.setDirtyCanvas?.(true, true);
}

// ---------- one card row per ComfyUI setting ----------
class Row {
  constructor(panel, w) {
    this.p = panel; this.node = panel.node; this.w = w; this.k = kind(w);
    this.el = document.createElement("div");
    this.el.className = "row";
    if (this.k === "note") return this.buildNote();
    const lab = document.createElement("div"); lab.className = "lab"; lab.textContent = w.label || w.name;
    const val = document.createElement("div"); val.className = "val";
    if (this.p.fd) {                                   // 10c: the description column comes first
      this.desc = document.createElement("div"); this.desc.className = "desc";
      this.descText = document.createElement("span"); this.desc.append(this.descText);
      const g = document.createElement("div"); g.className = "dgrip"; g.title = "Drag left or right to change the width of this column (left = wider)";
      this.desc.append(g); this.p.widthGrip(g);
    }
    this.el.append(lab, val); this.val = val;
    if (this.desc) this.el.append(this.desc);         // 10c: the description is the last column, on the right (user, 2026-11-08)
    if (this.k === "combo") {
      this.ctl = document.createElement("select");
      this.ctl.onchange = () => setValue(this.node, w, this.ctl.value);
      val.append(this.ctl);
    } else if (this.k === "number") {
      const o = numOpts(w);
      if (w.type === "slider" && o.min != null && o.max != null) {
        this.range = document.createElement("input"); this.range.type = "range";
        Object.assign(this.range, { min: o.min, max: o.max, step: o.step });
        this.range.oninput = () => { this.ctl.value = this.range.value; };
        this.range.onchange = () => this.commitNumber(this.range.value);
        val.append(this.range);
      }
      this.ctl = document.createElement("input"); this.ctl.type = "number"; this.ctl.className = this.range ? "num" : "";
      if (o.min != null) this.ctl.min = o.min; if (o.max != null) this.ctl.max = o.max; this.ctl.step = o.step;
      this.ctl.onchange = () => this.commitNumber(this.ctl.value);
      if (this.range) val.append(this.ctl);
      else {
        // the same - and + buttons ComfyUI's own number setting has (user, 2026-11-07), no browser up/down arrows
        const st = typeof o.step === "number" ? o.step : 1;
        this.bMinus = document.createElement("button"); this.bMinus.className = "pm"; this.bMinus.textContent = "−";
        this.bPlus = document.createElement("button"); this.bPlus.className = "pm"; this.bPlus.textContent = "+";
        this.bMinus.onclick = () => this.commitNumber(Number(this.w.value) - st);
        this.bPlus.onclick = () => this.commitNumber(Number(this.w.value) + st);
        val.append(this.bMinus, this.ctl, this.bPlus);
        // "of N" flush next to the slot of a STEP 7 shelf: how many saved prompts it shows now (user, 2026-11-07)
        if (SHELF_INFO[this.node.comfyClass]?.slot === w.name) {
          this.ctl.classList.add("slotnum");
          this.ofn = document.createElement("span"); this.ofn.className = "ofn";
          val.append(this.ofn);
        }
      }
    } else if (this.k === "toggle") {
      const onL = w.options?.on || "On", offL = w.options?.off || "Off";
      this.bOn = document.createElement("button"); this.bOn.textContent = onL;
      this.bOff = document.createElement("button"); this.bOff.textContent = offL;
      this.bOn.onclick = () => { setValue(this.node, w, true); this.sync(true); };
      this.bOff.onclick = () => { setValue(this.node, w, false); this.sync(true); };
      val.append(this.bOn, this.bOff);
    } else if (this.k === "longtext") {
      val.classList.add("tall");
      this.ctl = document.createElement("textarea");
      this.ctl.onchange = () => setValue(this.node, w, this.ctl.value);
      val.append(this.ctl);
      this.grip = this.p.makeGrip(this.el, w.name);
    } else {
      this.ctl = document.createElement("input"); this.ctl.type = "text";
      this.ctl.onchange = () => setValue(this.node, w, this.ctl.value);
      val.append(this.ctl);
    }
    // 10c: a "default" button at the right end of each setting puts back the FaceDetailer maker's own value, read
    // live from the running FaceDetailer (/freedom/pm/defaults - the same source as "Reset to Developer's Defaults")
    // (user, 2026-11-08). control_after_generate is ComfyUI's own setting, so the maker gives it no value.
    if (this.p.fd && w.name !== "control_after_generate") {
      this.bDef = document.createElement("button"); this.bDef.className = "dflt"; this.bDef.textContent = "default";
      this.bDef.title = "Put back the FaceDetailer maker's own value for this setting";
      this.bDef.onclick = async () => {
        const all = await fdDefaults();
        if (!all || !(w.name in all)) { this.bDef.title = "The maker's value could not be read - nothing was changed"; blinkEl(this.bDef); return; }
        setValue(this.node, w, all[w.name]);
        this.sync(true); blinkEl(this.val);
      };
      val.append(this.bDef);
    }
    this.sync(true);
  }
  commitNumber(raw) {
    const o = numOpts(this.w);
    let v = Number(raw);
    if (!Number.isFinite(v)) return this.sync(true);
    if (o.min != null) v = Math.max(o.min, v);
    if (o.max != null) v = Math.min(o.max, v);
    if (o.round) v = Math.round(v / o.round) * o.round;
    if (o.precision != null) v = Number(v.toFixed(o.precision));
    setValue(this.node, this.w, v);
    this.sync(true);
  }
  buildNote() {
    this.el.className = "notewrap";
    this.el.style.display = "flex"; this.el.style.flexDirection = "column"; this.el.style.gap = "0";
    this.view = document.createElement("div"); this.view.className = "note";
    this.edit = document.createElement("textarea"); this.edit.hidden = true;
    const bar = document.createElement("div"); bar.className = "titlerow";
    bar.innerHTML = `<div class="t">Note</div><div class="msg"></div><div class="btns"><button class="e">EDIT</button><button class="s">SAVE</button></div>`;
    this.msg = bar.querySelector(".msg");
    bar.querySelector(".e").onclick = () => {
      const sc = app.canvas?.ds?.scale || 1;
      const h = Math.max(120, Math.round(this.view.getBoundingClientRect().height / sc));   // measured BEFORE it is hidden
      this.editing = true; this.edit.value = this.w.value ?? "";
      this.edit.style.setProperty("--h", h + "px");
      this.edit.hidden = false; this.view.hidden = true; this.edit.focus();
      bar.querySelector(".e").classList.add("on"); this.msg.textContent = "Editing - press SAVE to keep it.";
    };
    bar.querySelector(".s").onclick = () => {
      if (!this.editing) { this.msg.textContent = "Nothing to save - press EDIT first."; return; }
      setValue(this.node, this.w, this.edit.value);
      this.editing = false; this.edit.hidden = true; this.view.hidden = false; bar.querySelector(".e").classList.remove("on");
      this.msg.textContent = "Saved in the box. Save the workflow to keep it."; this.sync(true);
    };
    this.el.append(bar, document.createElement("div"), this.view, this.edit);
    this.el.children[1].style.height = "6px";
    this.p.heightHolders[this.w.name] = this.view;
    this.grip = this.p.makeGrip(this.el, this.w.name, true);
    this.sync(true);
  }
  sync(force) {
    const w = this.w;
    if (this.k === "note") {
      if (this.editing) return;
      const v = String(w.value ?? "");
      if (force || v !== this.last) { this.last = v; this.view.innerHTML = markdown(v); }
      return;
    }
    const isWired = wired(this.node, w);
    const dis = !!w.disabled || isWired;
    this.el.classList.toggle("dis", dis);
    if (this.bDef) this.bDef.disabled = dis;      // a wired or locked setting has nothing to put back
    if (isWired !== this.wasWired || force) {
      this.wasWired = isWired;
      if (isWired) { this.val.dataset.prev = "1"; [...this.val.children].forEach((c) => (c.hidden = true));
        if (!this.wl) { this.wl = document.createElement("span"); this.wl.className = "wired"; this.wl.textContent = "comes in by wire"; this.val.append(this.wl); }
        this.wl.hidden = false;
      } else { [...this.val.children].forEach((c) => (c.hidden = false)); if (this.wl) this.wl.hidden = true; }
    }
    if (this.el.contains(document.activeElement) && !force) return;   // never change what is being typed
    if (this.k === "combo") {
      const vals = comboValues(w).map((x) => (x && typeof x === "object" ? (x.content ?? x.name ?? JSON.stringify(x)) : String(x)));
      const sig = vals.length + "|" + vals[0] + "|" + vals[vals.length - 1];
      if (sig !== this.sig) {
        this.sig = sig; this.ctl.innerHTML = "";
        for (const v of vals) { const o = document.createElement("option"); o.value = v; o.textContent = v; this.ctl.append(o); }
      }
      const cur = String(w.value ?? "");
      if (![...this.ctl.options].some((o) => o.value === cur)) { const o = document.createElement("option"); o.value = cur; o.textContent = cur; this.ctl.append(o); this.sig = ""; }
      if (this.ctl.value !== cur) this.ctl.value = cur;
      this.ctl.disabled = dis;
    } else if (this.k === "number") {
      // show the number the way ComfyUI does: with the setting's own number of decimals ("1.00", not "1")
      const v = fmtNum(w);
      if (String(this.ctl.value) !== String(v)) this.ctl.value = v;
      if (this.range && String(this.range.value) !== String(v)) this.range.value = v;
      this.ctl.disabled = dis; if (this.range) this.range.disabled = dis;
      if (this.bMinus) { this.bMinus.disabled = dis; this.bPlus.disabled = dis; }
      if (this.ofn) {
        const n = this.node.__fpslCounts?.[w.name];
        const t = n == null ? "" : `of ${n}`;
        if (this.ofn.textContent !== t) this.ofn.textContent = t;
      }
    } else if (this.k === "toggle") {
      const v = !!w.value;
      this.bOn.classList.toggle("on", v); this.bOff.classList.toggle("on", !v);
      this.bOn.disabled = dis; this.bOff.disabled = dis;
    } else {
      const v = String(w.value ?? "");
      if (this.ctl.value !== v) this.ctl.value = v;
      this.ctl.readOnly = dis;
    }
  }
}

// ---------- the cards panel of one box ----------
class Panel {
  constructor(node, widgets) {
    this.node = node; this.heightHolders = {};
    this.fd = node.comfyClass === "FaceDetailer";
    this.el = document.createElement("div");
    this.el.className = "fcl" + (this.fd ? " fd" : "");
    if (this.fd && node.properties?.fcl_desc_ratio) this.el.style.setProperty("--cols", `154px 1fr ${node.properties.fcl_desc_ratio}fr`);
    stopKeys(this.el);
    this.rows = widgets.map((w) => new Row(this, w));
    const info = SHELF_INFO[node.comfyClass];
    for (const r of this.rows) {
      this.el.append(r.el); if (r.grip) this.el.append(r.grip);
      if (info && r.w.name === info.name) {
        const box = document.createElement("div"); box.className = "info"; box.textContent = info.text;
        this.el.append(box);
      }
    }
    for (const [k, h] of Object.entries(node.properties?.fcl_heights || {})) this.setHeight(k, h);
  }
  setHeight(k, h) {
    const row = this.rows.find((r) => r.w.name === k);
    const target = row?.k === "note" ? row.view : row?.ctl;
    target?.style.setProperty("--h", h + "px");
  }
  // The same grips as 1c: drag the bar under a tall box to change its height; the height is kept in the box's
  // properties, so it is saved with the workflow.
  makeGrip(rowEl, key, note) {
    const g = document.createElement("div"); g.className = "grip"; g.title = "Drag up or down to change the height of the box above";
    g.addEventListener("pointerdown", (e) => {
      e.preventDefault(); e.stopPropagation();
      const row = this.rows.find((r) => r.w.name === key);
      const target = note ? (row.editing ? row.edit : row.view) : row.ctl;   // a note's typing box while EDIT is on
      const y0 = e.clientY, h0 = target.getBoundingClientRect().height / (app.canvas?.ds?.scale || 1);
      g.setPointerCapture(e.pointerId);
      const move = (ev) => {
        const h = Math.max(24, Math.round(h0 + (ev.clientY - y0) / (app.canvas?.ds?.scale || 1)));
        target.style.setProperty("--h", h + "px");
        if (note) { row.view.style.setProperty("--h", h + "px"); row.edit.style.setProperty("--h", h + "px"); }
        this.node.properties = this.node.properties || {};
        this.node.properties.fcl_heights = { ...(this.node.properties.fcl_heights || {}), [key]: h };
      };
      const up = () => { g.removeEventListener("pointermove", move); g.removeEventListener("pointerup", up); this.node.setDirtyCanvas?.(true, true); };
      g.addEventListener("pointermove", move); g.addEventListener("pointerup", up);
    });
    return g;
  }
  // 10c's description column: drag its right edge (the width is kept in the box's properties, saved with the workflow)
  widthGrip(g) {
    g.addEventListener("pointerdown", (e) => {
      e.preventDefault(); e.stopPropagation();
      const desc = g.parentElement, sc = app.canvas?.ds?.scale || 1;
      const x0 = e.clientX, w0 = desc.getBoundingClientRect().width / sc;
      const rowW = desc.parentElement.getBoundingClientRect().width / sc, avail = rowW - 154;   // description + value
      const maxW = avail - 120;
      g.setPointerCapture(e.pointerId); g.classList.add("on");
      const move = (ev) => {
        const wpx = Math.max(80, Math.min(maxW, w0 - (ev.clientX - x0) / sc));   // the grip is on the left edge now
        const ratio = Math.round((wpx / (avail - wpx)) * 1000) / 1000;
        this.el.style.setProperty("--cols", `154px 1fr ${ratio}fr`);
        this.node.properties = this.node.properties || {}; this.node.properties.fcl_desc_ratio = ratio;
      };
      const up = () => { g.classList.remove("on"); g.removeEventListener("pointermove", move); g.removeEventListener("pointerup", up); this.node.setDirtyCanvas?.(true, true); };
      g.addEventListener("pointermove", move); g.addEventListener("pointerup", up);
    });
  }
  // the descriptions moved here from the 10a note (user, 2026-11-08: "match and transfer"); they live in this box's
  // properties (fcl_desc), so they are saved with the workflow
  descriptions() {
    if (!this.fd) return;
    const map = this.node.properties?.fcl_desc || {};
    const key = JSON.stringify(map);
    if (key === this.descKey) return;
    this.descKey = key;
    for (const r of this.rows) if (r.descText) r.descText.innerHTML = map[r.w.name] ? inline(map[r.w.name]) : "";
  }
  tick() {
    this.descriptions();
    for (const r of this.rows) {
      // another of our scripts took this setting over (it changes its type to "hidden"; this file never changes a
      // setting's type, and the page reports  w.hidden  as true for every setting this file hides): its card steps back
      const taken = r.w.type === "hidden";
      if (r.el.hidden !== taken) { r.el.hidden = taken; if (r.grip) r.grip.hidden = taken; }
      if (!taken) r.sync(false);
    }
  }
}

// ---------- 1c's card look on our own panels ----------
const GRAY = (c) => { const m = String(c).match(/\d+(\.\d+)?/g); if (!m) return true; const [r, g, b, a] = m.map(Number);
  return a === 0 || (Math.abs(r - g) < 14 && Math.abs(g - b) < 14); };
// A part keeps its own look when, before we touched it, it glowed or blinked (an animation), had a shadow or glow, or
// had a colored frame (the green "Loaded now"-style frames, the orange pulsing hint frames, ...). Decided once.
function keepsOwnLook(el) {
  if (el.__fclKeep !== undefined) return el.__fclKeep;
  const s = getComputedStyle(el);
  const framed = parseFloat(s.borderTopWidth) > 0 && s.borderTopStyle !== "none" && !GRAY(s.borderTopColor);
  el.__fclKeep = s.animationName !== "none" || s.boxShadow !== "none" || framed;
  return el.__fclKeep;
}
function setMark(el, key, on) {
  if (on) { if (el.dataset[key] !== "1") el.dataset[key] = "1"; }
  else if (key in el.dataset) delete el.dataset[key];
}
// 11b in a marked workflow (user, 2026-11-07): "Set Auto Save Folder" and the "Auto-save writes to" line sit right
// under the auto_save row. Only the order of 11b's own rows changes; its script finds them by name, not by place.
function arrangePreviewPick(node) {
  if (node.comfyClass !== "FreedomPreviewPick" || node.__fclArranged) return;
  const root = (node.widgets || []).map((w) => w.element).find((e) => e?.querySelector?.(".pp-foot .autorow"));
  if (!root) return;
  const autorow = root.querySelector(".pp-foot .autorow");
  const setRow = root.querySelector(".pp-foot .b-setauto")?.closest(".pp-row");
  const pathRow = root.querySelector(".pp-foot .auto-folder");
  if (!autorow || !setRow || !pathRow) return;
  const gapBefore = setRow.previousElementSibling;           // the space that sat above them before
  const lastRun = root.querySelector(".pp-lastrun");          // the last-run line goes right under auto_save (2nd round)
  if (lastRun) autorow.after(lastRun, setRow, pathRow); else autorow.after(setRow, pathRow);
  if (gapBefore?.classList.contains("gap")) gapBefore.remove();
  // the two folder rows: Set ... Folder and Open Folder on one card, filename_prefix: on its own card (user, 2026-11-07)
  for (const [setSel, openSel] of [[".b-setuser", ".b-open"], [".b-setauto", ".b-archive"]]) {
    const b1 = root.querySelector(".pp-foot " + setSel), b2 = root.querySelector(".pp-foot " + openSel);
    const row = b1?.closest(".pp-row");
    if (!row || !b2 || row.querySelector(".fcl-btngroup")) continue;
    const g = document.createElement("span"); g.className = "fcl-btngroup";
    row.insertBefore(g, b1); g.append(b1, b2);
    row.classList.add("fcl-split");
    const lbl = row.querySelector(".namebox .lbl");
    if (lbl && lbl.textContent.trim() === "filename_prefix") lbl.textContent = "filename_prefix:";
  }
  // the banner is hidden here, so the empty-pictures message points at the switch instead (user, 2026-11-07)
  const empty = root.querySelector(".pp-empty");
  if (empty) empty.textContent = empty.textContent.replace("Auto-save (banner above)", "The auto_save switch below");
  node.__fclArranged = true;
}
function watchAnimations(root) {
  if (root.__fclAnim) return;
  root.__fclAnim = true;
  // a blink or glow that starts later (a button press blinks the field it works on) shows in its own colors
  root.addEventListener("animationstart", (e) => { if (e.target.dataset) e.target.dataset.fclAnim = "1"; });
  root.addEventListener("animationend", (e) => { if (e.target.dataset) delete e.target.dataset.fclAnim; });
  root.addEventListener("animationcancel", (e) => { if (e.target.dataset) delete e.target.dataset.fclAnim; });
}
function styleOurPanel(root) {
  if (!root || root.classList.contains("f1c") || root.querySelector?.(".f1c")) return;   // 1c is the model
  watchAnimations(root);
  keepsOwnLook(root);
  setMark(root, "fclKeep", keepsOwnLook(root));
  setMark(root, "fclRoot", true);
  const kids = [...root.children].filter((c) => {
    const s = getComputedStyle(c);
    return s.position !== "fixed" && s.position !== "absolute" && s.display !== "inline" && c.tagName !== "STYLE" && c.tagName !== "SCRIPT";
  });
  // an empty part (a spacer, a message line with nothing in it yet) gets no card, so no empty bars show
  const filled = (el) => el.textContent.trim() !== "" || !!el.querySelector("input,select,textarea,button,img,canvas,video");
  const mark = (el) => { setMark(el, "fclKeep", keepsOwnLook(el)); setMark(el, "fclSec", filled(el)); };
  if (kids.length <= 1) mark(root);
  else for (const c of kids) if (c.tagName !== "TABLE" && c.tagName !== "BR" && c.tagName !== "HR") mark(c);
}

// Two line spaces between the main parts of a box (item 16; user: two, not 1c's four; "Remember the spaces!").
// A main part is one of our panels at least 60 pixels tall. A small part (a button row, a status line) stays
// tight under the part it belongs to. The cards panel gets its spaces from gap-top / gap-bottom.
const SPACE = 36;
function spaceParts(node) {
  if (STEP7.test(String(node.title || ""))) return evenSpaces(node);
  let prevBig = false;
  for (const w of node.widgets || []) {
    const el = w.element;
    if (!el || (w.options?.hidden) || w.name === PANEL) { if (w.name === PANEL) prevBig = false; continue; }
    const h = el.getBoundingClientRect().height / (app.canvas?.ds?.scale || 1);
    const big = h >= 60;
    const want = big && prevBig ? SPACE + "px" : "";
    if (el.style.marginTop !== want) el.style.marginTop = want;
    if (h > 0) prevBig = big;
  }
}

// STEP 7: exactly two line spaces (36 px) between the sections of every box, as you SEE them (user, 2026-11-09: "All
// group 7 nodes need the two spaces (not more spaces) between each section, that do not increase with the corner drag.
// If there are four spaces then reduce to two."). The 36 px margin above came ON TOP of each panel's own padding, the
// cards panel's 42 px gap padding, the hints chart's 36 px bottom margin and ComfyUI's 4 px gap between rows, so the
// spaces showed 46 to 76 px (measured 2026-11-09, logs\v04_formatting_2026-11-07\step7_spaces\). Here the space from
// the lowest drawn thing of one section (a card, box, button or line of text) to the highest drawn thing of the next is
// measured on screen, and the next section's top margin is set so that space is 36 px. The cards panel's gap padding and
// a big bottom margin that face another section are taken away first, so the margin alone makes the space.
// Three close pairs in 7h stay as they are (8 to 15 px): the count line under the page-1 box, the overflow box
// under that count line, and "At the last run" over its green button. In 7e (since 2026-11-11) only "At the last run"
// over its green button stays close; its border line between the Summary Signal box and the Overflow Box sits in the
// middle of the two line spaces. The corner drag does not change any of this
// (fitRows below keeps the extra height under the last section).
const STEP7 = /^(?:STEP )?7[a-z]/;           // a STEP 7 box: its title starts "7e" ("STEP 7e" in older workflows)
const TIGHT_BELOW = ".cfp-sec > .count";     // a section holding a count line sits close under the one above
const TIGHT_ABOVE = ".cfp-sec > .st";        // "At the last run" sits close over the one below
// Only what shows counts: a part scrolled out of sight inside a scrolling box (a long hints chart) is cut to that box.
function drawnEdges(el, sc) {
  let top = Infinity, bottom = -Infinity;
  const clear = (c) => !c || c === "transparent" || /rgba\(.*,\s*0\)$/.test(c);
  const walk = (e, clipTop, clipBottom) => {
    const s = getComputedStyle(e);
    if (s.display === "none" || parseFloat(s.opacity) === 0) return;
    const r = e.getBoundingClientRect();
    const t = Math.max(r.top, clipTop), b = Math.min(r.bottom, clipBottom);
    if (r.width >= 2 && b - t >= 2 && s.visibility !== "hidden") {
      const frame = parseFloat(s.borderTopWidth) + parseFloat(s.borderBottomWidth) > 0 && s.borderTopStyle !== "none" && !clear(s.borderTopColor);
      const words = e.children.length === 0 && e.textContent.trim() !== "";
      if (!clear(s.backgroundColor) || frame || words) { top = Math.min(top, t); bottom = Math.max(bottom, b); }
    }
    if (s.overflowY !== "visible") { clipTop = Math.max(clipTop, r.top); clipBottom = Math.min(clipBottom, r.bottom); }
    for (const k of e.children) walk(k, clipTop, clipBottom);
  };
  walk(el, -Infinity, Infinity);
  return top === Infinity ? null : { top: top / sc, bottom: bottom / sc };
}
function evenSpaces(node) {
  const sc = app.canvas?.ds?.scale || 1;
  const els = (node.widgets || []).filter((w) => w.element && !isHidden(w)).map((w) => w.element)
    .filter((el) => el.isConnected && el.getBoundingClientRect().height > 0);
  for (let i = 0; i < els.length; i++) {                    // padding and margins that face another section
    const el = els[i], above = i > 0, below = i < els.length - 1;
    if (el.classList.contains("fcl")) {
      if (above && el.style.paddingTop !== "6px") el.style.paddingTop = "6px";       // .fcl's own padding
      if (below && el.style.paddingBottom !== "6px") el.style.paddingBottom = "6px";
    }
    if (below && parseFloat(getComputedStyle(el).marginBottom) > 6 && el.style.marginBottom !== "0px") el.style.marginBottom = "0px";
  }
  for (let i = 1; i < els.length; i++) {
    const a = drawnEdges(els[i - 1], sc), b = drawnEdges(els[i], sc), el = els[i];
    if (!a || !b) continue;
    if (el.querySelector(TIGHT_BELOW) || els[i - 1].querySelector(TIGHT_ABOVE)) {
      if (el.style.marginTop) el.style.marginTop = "";      // its own close spacing, as built
      continue;
    }
    const m = parseFloat(getComputedStyle(el).marginTop) || 0;
    // 7e's border line between the Summary Signal box and the Overflow Box (user, 2026-11-11) sits in the middle of
    // the two line spaces: half a space above it and half below
    const half = (x) => x.classList.contains("cfp-gapline");
    const space = half(el) || half(els[i - 1]) ? SPACE / 2 : SPACE;
    const want = Math.max(0, Math.round((space - (b.top - a.bottom - m)) * 10) / 10);
    if (Math.abs(want - m) >= 0.5) el.style.marginTop = want + "px";
  }
}

// Read-only boxes are gray (the rule and the user's words are with the CSS above). The marks only say WHICH elements
// are boxes; whether one is gray right now is decided by the CSS from its state (read-only, switched off, or holding a
// typing box), so it turns black the moment EDIT or a double-click opens it for typing.
const RO_VIEWS = [
  ".fcl .note",                 // the notes (1a, 7a, 10a, 10b, ...); EDIT shows a black typing box in its place
  ".f1c tr:not(.gripr) > td",   // 1c's description chart
  ".f1c .addlog",               // 1c's "What the Add checkpoint/model button does"
  ".fls-box td.v > .val",       // 6c: the seven fields of each LoRA's box (rebuilt 2026-11-10)
  ".fls-addlog",                // 6c: "What the Add LoRA button does"
  ".cfp .trg-w",                // 7e: each trigger word in use (from Add LoRA and her face; user, 2026-11-10, Q158)
  ".fcs .where",                // 8b: where the picture sizes came from
  ".fks.maker .body",           // 9b: MAKER'S SETTINGS chart
  ".fhint .body",               // the hints charts
  ".fkw .body",                 // 7c / 7d word lists
  ".fpmd .txt",                 // 7g: Portrait Master's words (random face only)
  ".ffinal-text",               // 7j: the final prompt and DON'T WANT
  ".fcl.fd .desc",              // 10c: each setting's description
  ".sfs-top table.parts",       // 3b / 3c: the parts chart at the top
].join(", ");
const RO_SKIP = new Set(["range", "checkbox", "radio", "button", "hidden", "submit", "color", "file"]);
function markReadOnly(node) {
  const root = document.querySelector(`[data-node-id="${node.id}"] .lg-node-widgets`);
  if (!root) return;
  for (const e of root.querySelectorAll(RO_VIEWS)) if (!e.dataset.fclRov) e.dataset.fclRov = "1";
  for (const e of root.querySelectorAll("textarea, input"))
    if (!e.dataset.fclRof && !RO_SKIP.has(e.type)) e.dataset.fclRof = "1";
}

// The hints charts (7e, 7f, 7g, 7i) get a resize handle at their bottom-right corner (user, 2026-11-08: "check all
// of the editable text boxes"). The word lists (7c, 7d) get the bar under the box that 10b's note has instead (user,
// 2026-11-09: "7c and 7d text boxes need height controls at their bottom like 10b"). Both work in view and while
// editing; the height is kept in the box's properties (fcl_heights), so it is saved with the workflow. Only a height
// YOU drag is stored.
function heightGrip(node, target) {
  const g = document.createElement("div"); g.className = "grip"; g.title = "Drag up or down to change the height of the box above";
  g.addEventListener("pointerdown", (e) => {
    e.preventDefault(); e.stopPropagation();
    const sc = app.canvas?.ds?.scale || 1, y0 = e.clientY, h0 = target.getBoundingClientRect().height / sc;
    g.setPointerCapture(e.pointerId);
    const move = (ev) => { target.style.height = Math.max(60, Math.round(h0 + (ev.clientY - y0) / sc)) + "px"; };
    const up = () => { g.removeEventListener("pointermove", move); g.removeEventListener("pointerup", up); node.setDirtyCanvas?.(true, true); };
    g.addEventListener("pointermove", move); g.addEventListener("pointerup", up);
  });
  return g;
}
function resizableBodies(node) {
  for (const body of document.querySelectorAll(`[data-node-id="${node.id}"] .fhint .body, [data-node-id="${node.id}"] .fkw .body`)) {
    if (body.__fclRes) continue;
    body.__fclRes = true;
    const words = !body.closest(".fhint");
    const key = words ? "words_body" : "hints_body";
    body.style.overflow = "auto"; body.style.minHeight = "60px";
    if (words) body.after(heightGrip(node, body)); else body.style.resize = "vertical";
    const saved = node.properties?.fcl_heights?.[key];
    if (saved) { body.style.height = saved + "px"; body.__applied = saved; }
    else body.__applied = Math.round(parseFloat(body.style.height || getComputedStyle(body).height)) || 0;   // the box's own height: not a drag
    let t = null;
    new ResizeObserver(() => {
      clearTimeout(t);
      t = setTimeout(() => {
        const h = Math.round(parseFloat(body.style.height));
        if (!h || h === body.__applied) return;
        body.__applied = h;
        node.properties = node.properties || {};
        node.properties.fcl_heights = { ...(node.properties.fcl_heights || {}), [key]: h };
      }, 300);
    }).observe(body);
  }
}

// ---------- per box ----------
function setupNode(node) {
  if (node.__fcl !== undefined) return;
  node.__fcl = null;
  const ws = node.widgets || [];
  const ours = ws.filter((w) => w.element && w.name !== PANEL);
  const toCard = ws.filter((w) => w.name !== PANEL && CARDED.has(String(w.type)) && !isHidden(w));
  if (toCard.length) {
    const first = ws.indexOf(toCard[0]);
    for (const w of toCard) {
      w.__fclSize = w.computeSize;
      w.options = w.options || {};
      w.options.hidden = true;                 // not drawn; still saved and sent at Run
      w.computeSize = () => [0, -4];
    }
    const p = new Panel(node, toCard);
    if (ours.length) {                          // two line spaces between our panels and the cards
      const before = ws.slice(0, first).some((w) => w.element);
      const after = ws.slice(first).some((w) => w.element && !toCard.includes(w));
      if (before) p.el.classList.add("gap-top");
      if (after) p.el.classList.add("gap-bottom");
    }
    const dw = node.addDOMWidget(PANEL, "div", p.el, { serialize: false, hideOnZoom: false,
      getMinHeight: () => p.el.scrollHeight + 8 });
    dw.serialize = false;
    const i = node.widgets.indexOf(dw);
    node.widgets.splice(i, 1);
    node.widgets.splice(Math.max(0, node.widgets.indexOf(toCard[0])), 0, dw);
    node.__fcl = p;
  }
  node.__fclOurs = ours;
  node.setDirtyCanvas?.(true, true);
}

// Dragging a box's corner makes the box bigger, never the spaces between its parts (user, 2026-11-09: "it should
// not increase spaces between existing parts"). ComfyUI's page (frontend 1.57.6) puts every part in a grid row; a part
// made with addDOMWidget brings size rules (computeLayoutSize), which give it a row that shares the box's spare height,
// so the space under each part grew. Each of our parts here instead tells ComfyUI its own height (computeSize, the
// widget's published size call), which gives it a row that fits its content: the parts keep their spacing and the
// extra height stays at the bottom of the box. The page reads this when the box's list of parts changes, so the list
// is touched once after a change.
function fitRows(node) {
  const ws = node.widgets || [];
  let changed = false;
  for (const w of ws) {
    if (!w.element || w.__fclFit || w.options?.hidden || w.type === "hidden") continue;
    const el = w.element;
    w.__fclFit = true;
    w.computeLayoutSize = undefined;
    w.computeSize = (width) => [width || node.size[0], Math.ceil(el.scrollHeight) + 4];
    changed = true;
  }
  if (changed && ws.length) { const last = ws.pop(); ws.push(last); node.setDirtyCanvas?.(true, true); }
}

// Our panels that a script adds a moment AFTER the cards were set up (9b's presets box and MAKER'S SETTINGS chart,
// and 8b's size menu when it comes late) get the same two line spaces from the cards (user, 2026-11-08: "need two
// spaces"). Only boxes that had none of our panels at setup time are touched, so every box spaced at setup stays as
// it is (10c's own spacing too). 1c is the model and is left as it is.
function lateGaps(node) {
  const p = node.__fcl;
  if (!p || node.__fclOurs?.length || node.__f1c) return;
  const ws = node.widgets || [];
  const at = ws.findIndex((w) => w.name === PANEL);
  if (at < 0) return;
  const mine = (w) => w.element && w.name !== PANEL && !w.options?.hidden;
  const before = ws.slice(0, at).some(mine), after = ws.slice(at + 1).some(mine);
  if (p.el.classList.contains("gap-top") !== before) p.el.classList.toggle("gap-top", before);
  if (p.el.classList.contains("gap-bottom") !== after) p.el.classList.toggle("gap-bottom", after);
}

app.registerExtension({
  name: "freedom.card_look",
  async setup() {
    css();
    let n = 0;
    setInterval(() => {
      const active = on();
      document.body.classList.toggle("freedom-card", active);
      if (!active) return;
      n++;
      for (const node of app.graph?._nodes || []) {
        setupNode(node);
        lateGaps(node);
        fitRows(node);
        node.__fcl?.tick();
        if (n % 2 === 0) { for (const w of node.widgets || []) if (w.element && w.name !== PANEL) styleOurPanel(w.element); spaceParts(node); markReadOnly(node); }
        arrangePreviewPick(node);
        resizableBodies(node);
      }
    }, 500);
  },
});
