// web/checkpoint_prefix.js
//
// Panel for "STEP 7e Positive Summary Signal" (node class FreedomCheckpointStartingWords; called
// "Summary Signal" until 2026-10-30) and, since 2026-10-30, its don't-want twin "STEP 7h Negative
// Summary Signal" (FreedomCheckpointNegativeSignal) - see KINDS below.
// User, 2026-09-29: Q55 = 1, Q71 = 1, Q72 = 1 - the starting-words node and the summary
// signal box are ONE node.
// User, 2026-10-30: each box holds page 1 (75 places) and has an OVERFLOW BOX beneath it for 75 more;
// typing past page 1 flows into the overflow box instead of being refused.
//  - One box. It starts with the text saved for the model STEP 1 has picked (for
//    CyberRealistic Pony its score tags); your own words follow. The model's part is
//    locked in the box - "Edit model text" changes it, with Save / Cancel / Delete
//    (press twice) / Save as for another model. No browser dialogs.
//  - The counter counts with ComfyUI's own SDXL word-splitter (/freedom/summary/split):
//    model text + your words are cut at a whole phrase into page 1 (this box) and the
//    overflow box. Typing that would spill past the overflow box is refused.
//  - WATCHER: when STEP 1's model changes, the old model's text is taken out and the
//    new model's text put in, and then the box is checked for both. The result shows
//    on the node.
//  - "At the last run": this node's own page-1 check from the run.
//  - The finished prompt STEP 7d built shows on its own node, STEP 7b Prompt Watcher
//    (FreedomPromptWatcher, user 2026-09-30) - see WatchPanel below.
// Your words live in the node's hidden "signal" field, so they are saved with the
// workflow. The panel itself is not a setting: serialize = false.
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const NODE = "FreedomCheckpointStartingWords";
const PANEL = "freedom_ckpt_start_panel";
const NEG_NODE = "FreedomCheckpointNegativeSignal";           // STEP 7h Negative Summary Signal (user, 2026-10-30)
const NEG_PANEL = "freedom_ckpt_neg_panel";
const LOADERS = ["CheckpointLoaderSimple", "CheckpointLoader", "CheckpointLoaderNF4",
                 "ImageOnlyCheckpointLoader", "unCLIPCheckpointLoader"];
const SEP = ", ";                                   // same joiner as the server and STEP 7d
// the Overflow Box's label in 7e, in the user's words (2026-11-11), followed by its count
const left = (n) => `${n} place${n === 1 ? "" : "s"} left`;      // "68 places left", "1 place left"
const OVF_LABEL = "Positive Summary Signal page 2: Overflow Box, only receives words when the Positive Summary Signal is full";

function css() {
  if (document.getElementById("freedom-cfp-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-cfp-css";
  s.textContent = `
    .cfp { font: 13px/1.5 sans-serif; color: #ccc; padding: 6px 8px; margin: 0 4px;
           border: 1px solid #555; border-radius: 4px; background: #1c1c1c; }
    .cfp .t { font-weight: bold; color: #cde3ff; }
    .cfp .ex { color: #aaa; font-size: 12px; margin-bottom: 4px; }
    .cfp .ck { color: #ffd580; font-weight: bold; word-break: break-all; margin: 2px 0 4px; }
    .cfp textarea { width: 100%; box-sizing: border-box; min-height: 60px; background: #111; color: #eee;
                    border: 1px solid #666; border-radius: 3px; font: 13px sans-serif; padding: 3px; resize: vertical; }
    .cfp textarea[readonly] { color: #aaa; background: #181818; }
    /* the page-1 box and the overflow box: a gray frame (user, 2026-11-09: "change the green frame to a gray frame in
       these two boxes in this node plus in the negative summary node"; was the light green frame of 2026-09-30) */
    .cfp textarea.box { border: 2px solid #777; }
    .cfp textarea.modeltext { border-color: #d9a441; }
    .cfp textarea.ovf { border: 2px solid #777; flex: 1; height: 100%; resize: none; }   /* the overflow box */
    /* page 1 in two boxes (user, 2026-11-10, Q158 = 2): the locked start (the model's words, then the trigger words)
       in its own read-only box, your words in the typing box beneath it */
    .cfp textarea.lock { border: 2px solid #777; }
    .cfp .plab { color: #cde3ff; font-size: 12px; margin: 0 0 2px; }
    .cfp-sec textarea.lock { flex: 1; min-height: 40px; resize: none; }
    /* "Model picked in STEP 1:" and the model on one row, at the top of the box (user, 2026-11-09) */
    .cfp-sec.cfp-one { flex-direction: row; align-items: center; gap: 8px; }
    .cfp-one .mp { flex: none; }
    .cfp-one .ck { flex: 1; margin: 0; }
    .cfp .trg-x { color: #ccc; font-size: 12px; margin-bottom: 4px; }
    .cfp .ot { font-weight: bold; color: #cde3ff; margin-bottom: 2px; }
    .cfp .count { font-weight: bold; color: #9c9; margin: 2px 0; }
    .cfp .count.over { color: #f77; }
    .cfp .row { display: flex; gap: 6px; margin: 5px 0; flex-wrap: wrap; }
    .cfp button { font: 12px sans-serif; padding: 2px 10px; background: #333; color: #eee;
                  border: 1px solid #666; border-radius: 3px; cursor: pointer; }
    .cfp button:hover { background: #444; }
    .cfp button:disabled { opacity: 0.4; cursor: default; }
    .cfp button.danger { border-color: #a55; }
    .cfp .msg { color: #bbb; font-size: 12px; min-height: 14px; }
    .cfp .msg.err { color: #f99; }
    .cfp .wt { font-size: 12px; color: #9c9; min-height: 14px; }
    .cfp .trg-t { font-weight: bold; color: #eee; margin-bottom: 2px; }
    .cfp .trg-none { color: #888; font-style: italic; }
    .cfp .trg-row { display: flex; flex-wrap: wrap; gap: 4px 10px; align-items: center; padding: 3px 0;
                    border-top: 1px solid #333; }
    .cfp .trg-row:first-of-type { border-top: 0; }
    .cfp .trg-w { color: #fd9; font-family: monospace; flex: 1 1 100%; overflow-wrap: anywhere; }
    .cfp .trg-b { display: inline-flex; gap: 4px; align-items: center; font-size: 12px; color: #aaa; }
    .cfp .trg-b input { width: 4.2em; background: #111; color: #eee; border: 1px solid #555; border-radius: 3px;
                        padding: 1px 3px; font: 12px monospace; }
    .cfp .trg-b input[readonly] { cursor: pointer; }
    .cfp .trg-b input:not([readonly]) { border-color: #9c9; outline: 1px solid #9c9; }
    .cfp .wt.err { color: #f77; font-weight: bold; }
    .cfp .w { margin-top: 6px; border-top: 1px solid #444; padding-top: 5px; }
    .cfp .w .t { color: #b8f0b8; }
    .cfp .st { font-size: 12px; color: #9c9; }
    .cfp-sec { margin: 2px 4px; display: flex; flex-direction: column; }
    .cfp-sec textarea.box { flex: 1; min-height: 40px; resize: none; }
    .cfp .green { background: #1f7a33; color: #fff; border: 1px solid #39b35a; border-radius: 6px;
                  padding: 10px 14px; font-size: 14px; font-weight: 700; width: 100%; }
    .cfp .green:hover { background: #26933e; }
    .cfp .gmsg { font-size: 12px; color: #9cc4ff; min-height: 14px; }
    .cfp .gmsg.err { color: #f99; }
    /* 7e's three boxes (user, 2026-11-11, Q170): each box's label row with its count, then a small blue line naming
       the model - the same look as 6c's "Showing LoRAs trained for ..." line */
    .cfp .cnt { font-weight: bold; color: #cde3ff; margin: 0 0 2px; }
    .cfp .cnt.over { color: #f77; }
    .cfp .shw { color: #7fa8d9; font-size: 10.5px; margin: 0 0 3px; }
    .cfp-sec textarea.ovf { flex: 1; min-height: 40px; height: auto; }
    .cfp .msg[data-b]:empty { min-height: 0; }      /* an empty message line takes no room, so the spaces stay even */
    /* the one border line, between the Summary Signal box and the Overflow Box (user, 2026-11-11) */
    .cfp-gapline { margin: 0 4px; }
    .cfp-gapline > div { height: 2px; background: #8a8a8a; }`;
  document.head.appendChild(s);
}

function stepOneModel() {
  const loaders = (app.graph?._nodes || []).filter((n) => LOADERS.includes(n.comfyClass) && n.mode !== 4 && n.mode !== 2);
  if (loaders.length !== 1) return { name: "", problem: loaders.length ? "more than one model picker - not guessing" : "no model picker found" };
  const w = (loaders[0].widgets || []).find((x) => x.name === "ckpt_name");
  return { name: w ? String(w.value || "") : "", problem: w ? null : "model picker has no ckpt_name" };
}

async function jget(url) { return (await api.fetchApi(url)).json(); }
async function jpost(url, body) {
  return (await api.fetchApi(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                    body: JSON.stringify(body) })).json();
}
const countText = (text) => jpost("/freedom/summary/count", { text });
const shortName = (n) => String(n || "").replace(/\.safetensors$/i, "");

// --------------------------------------------------------------------------- //
// Rename in two steps (user, 2026-09-30) - every Rename button:
//   1st click: the name box gets the current name, selected, and blinks 3 times.
//   Then type the new name; Enter or a 2nd click ("Save new name") renames.
//   Esc puts the box back and renames nothing. (Same as prompt_slots.js.)
// --------------------------------------------------------------------------- //
function blinkThree(field) {
  try {
    field.animate([{ boxShadow: "0 0 0 3px #ffd479", backgroundColor: "#3a3215" },
                   { boxShadow: "0 0 0 3px transparent" }], { duration: 330, iterations: 3 });
  } catch (e) { /* an old browser simply skips the blink */ }
}

// The confirm/cancel box (user, 2026-10-01). A button that used to want a second
// press (Rename, Save as, Delete) opens this box under its row instead, and
// nothing happens until Confirm. Pressing the button again does nothing. Confirm
// ignores clicks for half a second, so a double-click can never reach it, and
// pressing Confirm or Cancel leaves the keyboard where it was (in the name box).
function askBox(button) {
  const box = document.createElement("div");
  box.style.cssText = "display:none;flex-direction:column;gap:5px;margin-top:5px;padding:6px;" +
    "border:1px solid #c66;border-radius:5px;background:#2a1c1c";
  const text = document.createElement("div");
  text.style.cssText = "color:#fbb;font-size:12px;font-weight:600;white-space:normal";
  const row = document.createElement("div");
  row.style.cssText = "display:flex;gap:5px;flex-wrap:wrap";
  const yes = document.createElement("button"), no = document.createElement("button");
  yes.textContent = "Confirm"; no.textContent = "Cancel";
  for (const b of [yes, no]) {
    b.className = button.className.replace(/\b(danger|warn)\b/g, "").trim();
    b.style.cssText = button.style.cssText;
    b.addEventListener("mousedown", (e) => e.preventDefault());
  }
  row.append(yes, no); box.append(text, row);
  let job = null;
  const close = () => { job = null; box.style.display = "none"; };
  yes.onclick = async () => {
    if (!job || performance.now() - job.at < 500) return;   // the 2nd half of a double-click
    const { onYes } = job; close(); await onYes();
  };
  no.onclick = () => { const j = job; close(); j?.onNo?.(); };
  const open = (message, onYes, onNo) => {
    const spot = button.parentElement || button;
    if (box.previousElementSibling !== spot) spot.after(box);
    text.textContent = message;
    box.style.display = "flex";
    job = { onYes, onNo, at: performance.now() };
  };
  return { open, close, isOpen: () => !!job };
}
function makeRenamer({ button, field, current, apply, say, blocked,
                       armedLabel = "Save new name", allowEmpty = false, requireChange = true }) {
  let armed = null;
  const label = button.textContent;
  const ask = askBox(button);
  const end = (restore) => {
    if (!armed) return;
    const { el: f, before, onKey } = armed;
    f.removeEventListener("keydown", onKey, true);
    if (restore) f.value = before;
    armed = null;
    ask.close();
    button.textContent = label;
  };
  const confirm = async () => {
    if (!armed) return;
    const v = String(armed.el.value || "").trim();
    const cur = String(current() || "").trim();
    end(false);
    if (!v) { say("Type a name first."); return; }
    if (requireChange && v === cur) { say("The name was not changed."); return; }
    await apply(v);
  };
  const click = async () => {
    if (armed) { armed.el.focus(); return; }   // a 2nd press does nothing - the box's Confirm does it
    const stop = blocked?.();
    if (stop) { say(stop); return; }
    const f = field(); const cur = current();
    if (!f || (!cur && !allowEmpty)) { say("There is nothing here to rename."); return; }
    const before = f.value;
    f.value = cur || (allowEmpty ? f.value : ""); f.focus(); f.select?.(); blinkThree(f);
    const onKey = (e) => {
      if (e.key === "Enter") { e.preventDefault(); e.stopPropagation(); confirm(); }
      else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); end(true); say("Rename cancelled - the name is unchanged."); }
    };
    f.addEventListener("keydown", onKey, true);
    armed = { el: f, before, onKey };
    ask.open(`${label}: pick the model in the menu, then press Confirm.`, confirm,
      () => { end(true); say("Cancelled - nothing was changed."); });
    say("Pick the model in the menu, then press Confirm (or Enter). Cancel or Esc stops.");
  };
  return { click };
}

// The two Summary Signal boxes (user, 2026-10-30): the same panel, two kinds.
//  pos - STEP 7e Positive Summary Signal: the model's starting words + trigger words + your words.
//  neg - STEP 7h Negative Summary Signal: the model's own don't-want words + your words (Q36 = 1, with the
//        same buttons as the positive one).
// Each box holds page 1 (75 places). The OVERFLOW BOX right beneath it holds up to 75 more (Q39): words
// that do not fit in the box above go there, so the overflow box only has words when the box above is full.
// Both boxes are one text cut at a whole phrase (/freedom/summary/split), and the green button sends both.
const KINDS = {
  pos: {
    node: NODE, panel: PANEL, finalKey: "front", triggers: true,
    title: "STEP 7e POSITIVE SUMMARY SIGNAL - page 1 of the prompt",
    // 7e's three boxes (user, 2026-11-11, Q170): Summary Signal (page 1), Overflow Box, User defined Summary Signal
    explain: `The art model sums up page 1 (the first 75 places of the prompt) and keeps that
        summary in mind for the whole picture. The Summary Signal box below is page 1: the loaded model's own
        words first, then every trigger word in use. When they need more than 75 places, the rest goes into
        the Overflow Box beneath it (75 more places), so nothing is lost. Your own words go in the User defined
        Summary Signal box under them: they come right after, in front of every other part of the prompt, in
        all six orders. All three boxes are read-only until you press their EDIT button. The green button
        sends the three boxes, in that order, to the FINAL COMBINED PROMPT. The trigger words are listed below
        with their numbers - double-click a number to change it; it changes the dial it is linked to as well
        (STEP 3b, 3c or the LoRA bank 6c), and turning that dial changes it here.`,
    entry: "/freedom/ckptstart/entry", save: "/freedom/ckptstart/save", del: "/freedom/ckptstart/delete",
    field: "starting_words",
    lockLabel: "Locked: the model's own words, then the trigger words in use",
    lockNone: "(none - this model has no words of its own here, and no trigger word is in use)",
  },
  neg: {
    node: NEG_NODE, panel: NEG_PANEL, finalKey: "negfront", triggers: false,
    title: "STEP 7i NEGATIVE SUMMARY SIGNAL - page 1 of the don't-want prompt",
    explain: `The don't-want prompt has a page 1 too: the art model sums up its first 75 places and keeps
        that summary in mind as what to avoid. This box is page 1: the loaded model's own don't-want words
        first (locked - they change by themselves when you pick another model in STEP 1), then your own
        words. When this box is full, the rest goes into the overflow box beneath it (75 more places). The
        green button puts both boxes at the front of the DON'T WANT part of the FINAL COMBINED PROMPT
        (7k), before the Don't-want Prompt (7j).`,
    entry: "/freedom/ckptneg/entry", save: "/freedom/ckptneg/save", del: "/freedom/ckptneg/delete",
    field: "negative",
    lockLabel: "Locked: the model's own don't-want words",
    lockNone: "(none - this model has no don't-want words of its own here)",
  },
};

// Cut at every sep outside brackets - "(a, b:1.2)" stays one phrase (same as page_split in __init__.py).
function topLevel(text, sep) {
  const out = []; let depth = 0, cur = "";
  for (const ch of String(text || "")) {
    if ("([{".includes(ch)) depth++;
    else if (")]}".includes(ch)) depth = Math.max(0, depth - 1);
    if (ch === sep && depth === 0) { out.push(cur.trim()); cur = ""; } else cur += ch;
  }
  out.push(cur.trim());
  return out.filter(Boolean);
}
const norm = (t) => topLevel(t, ",").join(", ");     // the same spacing the server's split gives back
const splitText = (text) => jpost("/freedom/summary/split", { text });

class Panel {
  constructor(node, kind) {
    this.node = node; this.kind = kind; this.K = KINDS[kind];
    this.ckpt = null; this.startingWords = ""; this.mode = "words";
    this.lastGood = { lock: "", box: "", ovf: "" }; this.countSeq = 0;
    this.el = document.createElement("div"); this.el.className = "cfp";
    this.pos = kind === "pos";
    if (this.pos) { this.buildPos(); return; }
    this.el.innerHTML = `
      <div class="t">${this.K.title}</div>
      <div class="ex">${this.K.explain}</div>
      <div class="mp">Model picked in STEP 1:</div><div class="ck">-</div>
      <div class="plab">${this.K.lockLabel}</div>
      <textarea class="lock" readonly></textarea>
      <div class="plab mylab">Your words</div>
      <textarea class="box"></textarea>
      <div class="count">-</div>
      <div class="ot">OVERFLOW BOX - page 2, up to 75 more places. It only gets words when the box above is full.</div>
      <textarea class="ovf"></textarea>
      <div class="count ocount">-</div>
      <div class="wt"></div>
      <div class="row"><button class="edit">Edit model text</button><button class="save">Save model text</button>
        <button class="cancel">Cancel</button><button class="del danger">Delete model text</button></div>
      <div class="row"><select class="other" title="Save the model text as another model's entry"></select>
        <button class="saveas">Save as</button></div>
      <div class="msg"></div>
      <div class="st">At the last run: (nothing run yet)</div>`;
    // Each section is its own adjustable field (user, 2026-09-30): the parts built
    // above are moved into separate boxes, each drawn as its own node widget.
    const kids = [...this.el.children];
    const pick = (from, to) => kids.slice(from, to);
    // "Model picked in STEP 1" first, at the top of the box, on one row (user, 2026-11-09: "both should be on one row",
    // "move to the top of each applicable node"); the box's title and explanation come next.
    const groups = [["model", pick(2, 4)], ["explain", pick(0, 2)], ["locked", pick(4, 6)], ["box", pick(6, 8)],
                    ["count", pick(8, 9)], ["overflow", pick(9, 12)], ["check", pick(12, 13)], ["buttons", pick(13, 16)],
                    ["status", pick(16, 17)]];
    this.sections = groups.map(([name, els]) => {
      const s = document.createElement("div"); s.className = "cfp cfp-sec" + (name === "model" ? " cfp-one" : "");
      s.append(...els);
      for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"])
        s.addEventListener(ev, (e) => e.stopPropagation());
      return [name, s];
    });
    if (this.K.triggers) this.sections.splice(2, 0, ["triggers", this.triggerSection()]);
    this.q = (s) => { for (const [, sec] of this.sections) { const f = sec.querySelector(s); if (f) return f; } return null; };
    this.q(".edit").onclick = () => this.edit();
    this.q(".save").onclick = () => this.save();
    this.q(".cancel").onclick = () => this.cancel();
    this.q(".del").onclick = () => this.del();
    this.delAsk = askBox(this.q(".del"));          // Delete asks in the box (user, 2026-10-01)
    this.wireSaveAs();
    this.q(".lock").addEventListener("input", () => this.typed(this.q(".lock")));
    this.q(".box").addEventListener("input", () => this.typed(this.q(".box")));
    this.q(".ovf").addEventListener("input", () => this.typed(this.q(".ovf")));
    this.fillModels();
    this.buttons();
  }
  // Save as (user, 2026-09-30): 1st click points you at the model menu (it blinks and takes the focus); pick the
  // model, then Enter or a 2nd click saves. Replacing another model's words asks in the box first.
  wireSaveAs() {
    this.replaceAsk = askBox(this.q(".saveas"));
    const saveAser = makeRenamer({
      button: this.q(".saveas"), field: () => this.q(".other"),
      armedLabel: "Save as new", allowEmpty: true, requireChange: false,
      current: () => "",
      say: (t) => this.say(t, false, "sig"),
      apply: async (model) => { this.q(".other").value = model; await this.saveAs(); },
    });
    this.q(".saveas").onclick = () => saveAser.click();
  }

  // ---- STEP 7e's layout since 2026-11-11 (user, Q170) ------------------------------------------------------
  // Three boxes, all read-only until their EDIT is pressed:
  //   Summary Signal  - page 1: the loaded model's own words, then the trigger words in use (75 places)
  //   Overflow Box    - page 2: what of those does not fit in page 1 (75 more places); never your words
  //   User defined    - your words; they never go into the two boxes above
  // The green button sends them in that order (prompt_slots.js liveParts: model words, trigger words, your words).
  // The WATCHER sits under the green button and checks that the model has Summary Signal words and that they sit in
  // the two boxes, cut at 75 places at a whole phrase.
  buildPos() {
    this.editing = null;                            // "sig" | "ovf" | "user" while a box is being edited
    const btns = (b) => `<div class="row"><button data-b="${b}" data-a="edit">EDIT</button>` +
      `<button data-b="${b}" data-a="save">SAVE</button><button data-b="${b}" data-a="cancel">CANCEL</button></div>`;
    this.el.innerHTML = `
      <div class="t">${this.K.title}</div>
      <div class="ex">${this.K.explain}</div>
      <div class="mp">Model picked in STEP 1:</div><div class="ck">-</div>
      <div class="cnt sigc">Page 1 Positive Summary Signal: -</div>
      <div class="shw">Showing Summary Signal for -</div>
      <textarea class="lock" readonly></textarea>
      ${btns("sig")}
      <div class="row"><select class="other" title="Save the model's Summary Signal words as another model's entry"></select>
        <button class="saveas">Save as</button></div>
      <div class="msg" data-b="sig"></div>
      <div class="cnt ovfc">${OVF_LABEL}: -</div>
      <div class="shw">Showing Summary Signal for -</div>
      <textarea class="ovf" readonly></textarea>
      ${btns("ovf")}
      <div class="msg" data-b="ovf"></div>
      <div class="cnt">User defined Summary Signal: words that need to remain at the front of the other remaining
        prompts such as "1girl, 1boy" or "hetero".</div>
      <textarea class="box" readonly></textarea>
      ${btns("user")}
      <div class="msg" data-b="user"></div>
      <div class="st">At the last run: (nothing run yet)</div>
      <div class="wt"></div>`;
    for (const btn of this.el.querySelectorAll("button[data-b]")) {
      const b = btn.dataset.b, a = btn.dataset.a;
      btn.onclick = () => (a === "edit" ? this.editBox(b) : a === "save" ? this.saveBox(b) : this.cancelBox(b));
    }
    const kids = [...this.el.children];
    const pick = (from, to) => kids.slice(from, to);
    const groups = [["model", pick(2, 4)], ["explain", pick(0, 2)], ["sig", pick(4, 10)], ["overflow", pick(10, 15)],
                    ["user", pick(15, 19)], ["status", pick(19, 20)], ["check", pick(20, 21)]];
    this.sections = groups.map(([name, els]) => {
      const s = document.createElement("div"); s.className = "cfp cfp-sec" + (name === "model" ? " cfp-one" : "");
      s.append(...els);
      for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) s.addEventListener(ev, (e) => e.stopPropagation());
      return [name, s];
    });
    this.sections.splice(2, 0, ["triggers", this.triggerSection()]);
    this.q = (s) => { for (const [, sec] of this.sections) { const f = sec.querySelector(s); if (f) return f; } return null; };
    this.qa = (s) => this.sections.flatMap(([, sec]) => [...sec.querySelectorAll(s)]);
    this.delAsk = null;                             // no Delete any more (user, 2026-11-11: rows removed)
    this.wireSaveAs();
    this.q(".lock").addEventListener("input", () => { if (this.editing === "sig") this.recountEdit("sig"); });
    this.q(".ovf").addEventListener("input", () => { if (this.editing === "ovf") this.recountEdit("ovf"); });
    this.fillModels();
  }
  boxEl(which) { return this.q(which === "sig" ? ".lock" : which === "ovf" ? ".ovf" : ".box"); }
  boxName(which) {
    return which === "sig" ? "Summary Signal box" : which === "ovf" ? "Overflow Box" : "User defined Summary Signal box";
  }
  // "Showing Summary Signal for [model]" over the Summary Signal box and the Overflow Box
  showFor() {
    const m = stepOneModel();
    const t = m.problem ? `Showing Summary Signal for: no model (${m.problem})`
      : `Showing Summary Signal for ${shortName(m.name)}` + (this.enabled() ? "" : " - switched OFF (the enabled switch below), so its words are left out");
    for (const e of this.qa(".shw")) e.textContent = t;
  }
  // Put the model's words (and the trigger words) in the Summary Signal box up to 75 places, the rest in the Overflow
  // Box, and your words in the User defined box. Counted with ComfyUI's own SDXL word-splitter.
  async renderPos() {
    if (this.editing === "sig" || this.editing === "ovf") return null;     // the model's words are being edited
    const l = this.q(".lock"), o = this.q(".ovf"), b = this.q(".box");
    l.readOnly = true; o.readOnly = true;
    l.placeholder = "(none - this model has no Summary Signal words saved, and no trigger word is in use)";
    if (this.editing !== "user") { b.readOnly = true; b.value = this.words(); b.placeholder = "(none - press EDIT to add your words)"; }
    this.showFor();
    const seq = ++this.countSeq;
    let r;
    try { r = await splitText(norm(this.locked())); } catch (e) { r = { ok: false, error: String(e) }; }
    if (seq !== this.countSeq || this.editing === "sig" || this.editing === "ovf") return null;
    const sc = this.q(".sigc"), oc = this.q(".ovfc");
    if (!r.ok) {
      sc.textContent = "Page 1 Positive Summary Signal: could not count - " + (r.error || "no answer");
      sc.classList.add("over"); this.split = null; return null;
    }
    if (norm(l.value) !== r.page1) l.value = r.page1;
    if (norm(o.value) !== r.rest) o.value = r.rest;
    const L = r.limit;
    sc.textContent = `Page 1 Positive Summary Signal: ${r.used1} of ${L} places used - ${left(L - r.used1)}.`;
    sc.classList.remove("over");
    oc.textContent = r.fits ? `${OVF_LABEL}: ${r.used_rest} of ${L} places used - ${left(L - r.used_rest)}.`
      : `${OVF_LABEL}: about ${r.used_rest - L} places too many - the end lands on page 3. Shorten the model's words.`;
    oc.classList.toggle("over", !r.fits);
    this.split = r;
    return r;
  }
  async editBox(which) {
    const el = this.boxEl(which);
    if (this.editing === which) { el.focus(); blinkThree(el); return this.say("This box is open for typing. Press SAVE to keep the change, or CANCEL.", false, which); }
    if (this.editing) {
      blinkThree(this.boxEl(this.editing));
      return this.say(`Finish the ${this.boxName(this.editing)} first: press its SAVE or CANCEL.`, true, which);
    }
    if (which === "user") {
      this.editing = "user";
      el.readOnly = false; el.value = this.words(); el.placeholder = ""; el.focus(); el.setSelectionRange?.(el.value.length, el.value.length);
      return this.say("Type your words, then press SAVE. CANCEL puts them back as they were.", false, which);
    }
    const m = stepOneModel();
    if (m.problem) return this.say("Can't edit: " + m.problem, true, which);
    this.editing = which; this.countSeq++;
    let r;
    try { r = await splitText(norm(this.startingWords)); } catch (e) { r = { ok: false, error: String(e) }; }
    if (this.editing !== which) return;
    if (!r.ok) { this.editing = null; this.render(); return this.say("Could not count: " + (r.error || "no answer"), true, which); }
    this.modelSplit = r;
    // while the model's words are edited, both boxes show only the model's own words (the trigger words are not
    // part of them - they come from her face and the LoRA bank)
    const l = this.q(".lock"), o = this.q(".ovf");
    l.value = r.page1; o.value = r.rest;
    el.readOnly = false; el.focus(); el.setSelectionRange?.(el.value.length, el.value.length);
    this.recountEdit(which);
    const trg = this.trigger() ? " The trigger words are not part of the model's words, so they are set aside while you edit and come back after." : "";
    this.say(which === "sig"
      ? `Editing ${shortName(m.name)}'s Summary Signal words on page 1.${trg} SAVE keeps the change; words past 75 places move into the Overflow Box. CANCEL changes nothing.`
      : `Editing the end of ${shortName(m.name)}'s Summary Signal words, in the Overflow Box.${trg} SAVE keeps the change. CANCEL changes nothing.`, false, which);
  }
  async recountEdit(which) {
    const seq = ++this.countSeq;
    let r;
    try { r = await countText(norm(this.boxEl(which).value)); } catch (e) { r = { ok: false, error: String(e) }; }
    if (seq !== this.countSeq || this.editing !== which) return;
    const lab = this.q(which === "sig" ? ".sigc" : ".ovfc");
    const head = which === "sig" ? "Page 1 Positive Summary Signal" : OVF_LABEL;
    if (!r.ok) { lab.textContent = `${head}: could not count - ${r.error || "no answer"}`; lab.classList.add("over"); return; }
    const L = r.limit, u = r.used;
    lab.textContent = u <= L ? `${head}: ${u} of ${L} places used - ${left(L - u)}.`
      : which === "sig" ? `${head}: ${u} places typed - ${u - L} more than page 1 holds. When you SAVE, the words past ${L} places move into the Overflow Box.`
      : `${head}: ${u} places typed - ${u - L} more than the Overflow Box holds. Shorten the words before you SAVE.`;
    lab.classList.toggle("over", u > L && which === "ovf");
  }
  // The model's whole words as they would be saved now: the box being edited, with the other box's model words.
  modelTextNow() {
    if (this.editing === "sig") return norm([norm(this.q(".lock").value), this.modelSplit?.rest || ""].filter(Boolean).join(SEP));
    if (this.editing === "ovf") return norm([this.modelSplit?.page1 || "", norm(this.q(".ovf").value)].filter(Boolean).join(SEP));
    return norm(this.startingWords);
  }
  async saveBox(which) {
    const el = this.boxEl(which);
    if (this.editing !== which) {
      blinkThree(this.editing ? this.boxEl(this.editing) : el);
      return this.say(this.editing ? `You are editing the ${this.boxName(this.editing)}. Press its SAVE.`
                                   : "Nothing to save - press EDIT first to change this box.", !!this.editing, which);
    }
    if (which === "user") {
      const v = norm(el.value);
      this.setWords(v); this.editing = null;
      this.node.setDirtyCanvas?.(true, true);
      app.extensionManager?.workflow?.activeWorkflow?.changeTracker?.checkState?.();
      await this.render();
      return this.say((v ? "Saved." : "Saved as empty.") + " Press the green button to send it to the FINAL COMBINED PROMPT. "
        + "Your words are kept in this workflow, so save the workflow too (Ctrl+S).", false, which);
    }
    const m = stepOneModel();
    if (m.problem) return this.say("Can't save: " + m.problem, true, which);
    const text = this.modelTextNow();
    let r;
    try { r = await splitText(text); } catch (e) { r = { ok: false, error: String(e) }; }
    if (!r.ok) return this.say("Could not count: " + (r.error || "no answer"), true, which);
    if (!r.fits) return this.say(`The model's words would be about ${r.used_rest - r.limit} places too long for the Summary Signal box and the Overflow Box together. Shorten them, then press SAVE.`, true, which);
    const d = await jpost(this.K.save, { ckpt: m.name, [this.K.field]: text });
    if (!d.ok) return this.say(d.error || "Could not save.", true, which);
    const oldStarting = this.startingWords;
    this.editing = null; this.startingWords = String(d[this.K.field] || "").trim();
    await this.render();
    await this.check(m.name, oldStarting, m.name);
    this.say(this.startingWords
      ? `Saved as ${shortName(m.name)}'s Summary Signal words. Press the green button to send them to the FINAL COMBINED PROMPT.`
      : `Saved as empty - ${shortName(m.name)} now has no Summary Signal words.`, false, which);
  }
  cancelBox(which) {
    if (this.editing !== which) return this.say("Nothing to cancel - this box is not being edited.", false, which);
    this.editing = null; this.render();
    this.say("Nothing changed.", false, which);
  }
  // The WATCHER's Summary Signal check for 7e (user, 2026-11-11: "the WATCHER should be checking that the loaded
  // checkpoint/model even has summary signals, and that they are placed into the two boxes appropriately").
  async checkPos(oldName, oldStarting, name) {
    if (this.editing === "sig" || this.editing === "ovf") return;
    const short = shortName(name), problems = [];
    if (!this.startingWords) problems.push(`${short} has no Summary Signal words saved. Type them with EDIT, or press Add checkpoint/model in STEP 1c`);
    const l = norm(this.q(".lock").value), o = norm(this.q(".ovf").value), want = norm(this.locked());
    const shown = norm([l, o].filter(Boolean).join(SEP));
    let r = null;
    if (shown !== want) {
      problems.push(`the Summary Signal box and the Overflow Box do not hold ${short}'s words` + (this.trigger() ? " and the trigger words" : "") + " in order");
    } else {
      try { r = await splitText(want); } catch (e) { r = { ok: false, error: String(e) }; }
      if (!r.ok) problems.push("could not count the Summary Signal (" + (r.error || "no answer") + ")");
      else if (l !== r.page1 || o !== r.rest) problems.push("the words are not cut at 75 places between the Summary Signal box and the Overflow Box");
      else if (!r.fits) problems.push(`the words are about ${r.used_rest - r.limit} places too long for the Overflow Box`);
    }
    if (oldStarting && oldStarting !== this.startingWords && shown.startsWith(norm(oldStarting)))
      problems.push("the Summary Signal box still starts with the old model's words");
    if (problems.length) return this.watcher("PROBLEM - " + problems.join("; ") + ".", true);
    const where = `${r.used1} of ${r.limit} places in the Summary Signal box` + (r.rest ? `, ${r.used_rest} in the Overflow Box` : ", the Overflow Box empty");
    const gone = oldName && oldStarting && oldStarting !== this.startingWords ? ` Taken out: '${oldStarting}'.` : "";
    this.watcher(`${short} - its Summary Signal words '${this.startingWords}' ` +
      (this.enabled() ? `are in place (${where})` : "are saved but switched OFF") + `.${gone} Checked.`);
  }

  // TRIGGER WORDS (user, 2026-10-06): one row per trigger word that is sent, its numbers linked
  // both ways to their dials. Built from window.__freedomFinal.triggerRows() (prompt_slots.js).
  triggerSection() {
    {
      const trg = document.createElement("div"); trg.className = "cfp cfp-sec";
      // what a trigger word is, in plain words (user, 2026-11-09: "This row should have an elementary schoool for adults
      // in complete sentences explaination of trigger words")
      trg.innerHTML = `<div class="trg-t">Trigger words in use</div>
        <div class="trg-x">A trigger word is a special word that switches on an add-on file. A LoRA is a small add-on file
        that teaches the art model one thing, such as her face or a style. Her face file is a LoRA made from her pictures.
        Many LoRAs work well only when their trigger word is in the prompt, so this box puts each word in for you, after
        the model's own words and before your own words. Each word below has strength numbers. A higher number makes the
        add-on count for more in the picture, and a number that is too high can spoil the picture. Double-click a number
        to change it, and the dial it is linked to (STEP 3b, 3c or the LoRA bank 6c) changes with it. When an add-on is
        switched off, its word leaves this list and is not sent.</div>
        <div class="trg"></div>`;
      for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) trg.addEventListener(ev, (e) => e.stopPropagation());
      return trg;
    }
  }
  w(name) { return (this.node.widgets || []).find((x) => x.name === name); }
  words() { return String(this.w("signal")?.value ?? ""); }
  setWords(v) { const w = this.w("signal"); if (w) w.value = v; }
  enabled() { return this.w("enabled")?.value !== false; }
  // Her trigger word, shown locked after the model's text in trained-face mode (user, 2026-10-01,
  // choice 2). Read from the FINAL COMBINED PROMPT code so both always agree; its weight comes from
  // the Face Shelf's trigger_weight dial and cannot be typed here.
  trigger() {
    if (!this.K.triggers) return "";
    try { return window.__freedomFinal?.triggerDisplay?.() || ""; } catch (e) { return ""; }
  }
  rows() { try { return window.__freedomFinal?.triggerRows?.() || []; } catch (e) { return []; } }
  // Draw the trigger rows. Skipped while a number is being edited, and when nothing changed.
  renderTriggers() {
    const box = this.q(".trg");
    if (!box || box.querySelector("input:not([readonly])")) return;
    const rows = this.rows();
    const sig = JSON.stringify(rows.map((r) => [r.key, r.shown, r.boxes.map((b) => [b.label, b.node?.widgets?.find((w) => w.name === b.name)?.value])]));
    if (sig === this.trgSig) return;
    this.trgSig = sig;
    box.innerHTML = "";
    if (!rows.length) {
      box.innerHTML = `<div class="trg-none">No trigger word in use (no face file in trained face, and no LoRA in use that has a trigger word).</div>`;
      return;
    }
    for (const r of rows) {
      const row = document.createElement("div"); row.className = "trg-row";
      const word = document.createElement("div"); word.className = "trg-w"; word.textContent = r.shown;
      row.append(word);
      for (const b of r.boxes) {
        const w = b.node?.widgets?.find((x) => x.name === b.name);
        if (!w) continue;
        const lab = document.createElement("label"); lab.className = "trg-b";
        const inp = document.createElement("input");
        inp.type = "number"; inp.step = String(w.options?.step2 ?? w.options?.round ?? 0.05); inp.readOnly = true;
        inp.value = String(w.value); inp.title = "Double-click to change";
        let before = inp.value;
        inp.addEventListener("dblclick", () => { before = inp.value; inp.readOnly = false; inp.focus(); inp.select(); });
        const commit = () => {
          if (inp.readOnly) return;
          inp.readOnly = true;
          const v = Number(inp.value);
          if (!Number.isFinite(v) || inp.value === before) { inp.value = before; return; }
          this.setLinked(b, v);
        };
        inp.addEventListener("keydown", (e) => {
          if (e.key === "Enter") { e.preventDefault(); commit(); }
          else if (e.key === "Escape") { inp.value = before; inp.readOnly = true; }
        });
        inp.addEventListener("blur", commit);
        lab.append(document.createTextNode(b.label), inp);
        row.append(lab);
      }
      box.append(row);
    }
  }
  // Change the dial a trigger-row number is linked to, the same way turning that dial does.
  setLinked(b, v) {
    const n = b.node, w = n?.widgets?.find((x) => x.name === b.name);
    if (!w) return this.say("That dial is no longer there.", true);
    const lo = w.options?.min, hi = w.options?.max;
    if (lo !== undefined) v = Math.max(lo, v);
    if (hi !== undefined) v = Math.min(hi, v);
    v = +v.toFixed(3);
    w.value = v;
    try { w.callback?.(v); } catch (e) { /* a dial without a callback is fine */ }
    if (b.bankRow && n.__fls) {                     // the LoRA bank keeps its own copy of the rows
      const row = n.__fls.rows?.[b.bankRow - 1];
      if (row) row.strength = v;
      n.__fls.sync?.(); n.__fls.render?.();
    }
    n.__ffs?.syncTrigger?.();                       // the face shelf re-formats her word
    n.setDirtyCanvas?.(true, true);
    app.extensionManager?.workflow?.activeWorkflow?.changeTracker?.checkState?.();
    this.trgSig = null;
    this.say(`${b.label} set to ${v} (also on its own dial).`);
  }
  // The locked start: the model's own text, then (positive box) the trigger words.
  locked() {
    return [this.enabled() && this.startingWords ? this.startingWords : "", this.trigger()].filter(Boolean).join(SEP);
  }
  fullText() { return norm([this.locked(), this.words()].filter((x) => String(x).trim()).join(SEP)); }
  say(t, err, which) {
    if (!this.pos) { const m = this.q(".msg"); m.textContent = t || ""; m.classList.toggle("err", !!err); return; }
    // 7e: each box has its own message line; the others are cleared so no old message is left standing
    which = which || this.editing || this.sayAt || "sig"; this.sayAt = which;
    for (const m of this.qa(".msg")) {
      const on = m.dataset.b === which;
      m.textContent = on ? (t || "") : ""; m.classList.toggle("err", on && !!err);
    }
  }
  // The WATCHER line has two parts: the model's starting words (watcher) and, since 2026-10-03,
  // the Make-the-picture box's preset for that model (watch10b). Either part in trouble turns the line red.
  watcher(t, err) { this.wStarting = t ? { t, err: !!err } : null; this.showWatcher(); }
  watch10b(t, err) { this.wKs = t ? { t, err: !!err } : null; this.showWatcher(); }
  // and since 2026-11-08 (user, Q127 = 1): STEP 8b's picture size - that Add checkpoint/model saved the model's
  // sizes, and that Load checkpoint/model put its default/preferred/commonly used size into 8b
  watchCanvas(t, err) { this.wCanvas = t ? { t, err: !!err } : null; this.showWatcher(); }
  watchLoras(t, err) { this.wLora = t ? { t, err: !!err } : null; this.showWatcher(); }
  // and since 2026-10-30 (user): the automatic look-up of a new model's front and back words
  watchAuto(t, err) { this.wAuto = t ? { t, err: !!err } : null; this.showWatcher(); }
  // and since 2026-10-06 (user): that 7g caught up after STEP 2 or Portrait Master's pair was switched
  watch7g() {
    if (this.kind !== "pos") return;
    const r = window.__freedomFinal?.switchCheck?.() || null;
    const t = r ? r.text : "";
    if ((this.w7g?.t || "") === t) return;
    this.w7g = r ? { t, err: !!r.err } : null; this.showWatcher();
  }
  // and since 2026-10-08 (user): that 7c Poses and Positions and 7d Other words show the loaded model's words
  watchKeywords() {
    if (this.kind !== "pos") return;
    const r = window.__freedomKeywords?.check?.() || null;
    const t = r ? r.text : "";
    if ((this.wKw?.t || "") === t) return;
    this.wKw = r ? { t, err: !!r.err } : null; this.showWatcher();
  }
  showWatcher() {
    const named = [["starting", this.wStarting], ["auto", this.wAuto], ["ks", this.wKs], ["canvas", this.wCanvas],
                   ["lora", this.wLora], ["7j", this.w7g], ["kw", this.wKw]];
    const parts = named.map(([, x]) => x).filter(Boolean);
    const m = this.q(".wt");
    // every box named in full on screen (user, 2026-11-11, Q171 = 1); the pop-up gets the short sentences, which its
    // explanations are matched against, and names the boxes in full itself
    const full = (t) => (window.__freedomFullNames ? window.__freedomFullNames(t) : t);
    m.textContent = parts.length ? "WATCHER: " + parts.map((x) => full(x.t)).join("  |  ") : "";
    m.classList.toggle("err", parts.some((x) => x.err));
    // every problem also goes to the pop-up box with its plain explanation (watcher_popup.js; user, 2026-11-09, Q135)
    window.__freedomWatcherPopup?.report(this.kind, named.filter(([, x]) => x && x.err).map(([key, x]) => ({ key, text: x.t })),
                                         this.node.id);
  }
  buttons() {
    if (this.pos) return;                           // 7e's buttons are never greyed out; a wrong press says why
    const model = this.mode === "model";
    this.q(".edit").disabled = model;
    this.q(".save").disabled = !model;
    this.q(".cancel").disabled = !model;
  }

  // ---- the box and its overflow box ----------------------------------------
  render() {                                        // words mode: model text + your words, cut at page 1
    if (this.pos) return this.renderPos();
    if (this.mode !== "words") return;
    const l = this.q(".lock"), b = this.q(".box"), o = this.q(".ovf");
    l.readOnly = true; b.readOnly = false; o.readOnly = false; l.classList.remove("modeltext");
    l.placeholder = this.K.lockNone; b.placeholder = "";
    return this.layout(this.fullText(), false, null);
  }
  // Put page 1 in the box and the rest in the overflow box. A box is only rewritten when the cut moved
  // words between the two, so ordinary typing is left alone.
  async layout(full, fromTyping, typedIn) {
    const seq = ++this.countSeq;
    let r;
    try { r = await splitText(full); } catch (e) { r = { ok: false, error: String(e) }; }
    if (seq !== this.countSeq || this.mode !== "words") return;    // a newer one is on its way
    const l = this.q(".lock"), b = this.q(".box"), o = this.q(".ovf"), c = this.q(".count"), oc = this.q(".ocount");
    if (!r.ok) { c.textContent = "Could not count: " + (r.error || "no answer"); c.classList.add("over"); return; }
    if (!r.fits && fromTyping) {                    // refuse the words that would spill past the overflow box
      l.value = this.lastGood.lock; b.value = this.lastGood.box; o.value = this.lastGood.ovf;
      this.setWords(this.wordsFrom(this.shownText()) ?? this.words());
      this.say("That would not fit in the overflow box either, so it was not added. Shorten your words to add more.", true);
      return this.render();
    }
    const put = (el, v) => {
      if (norm(el.value) === v) return;
      el.value = v;
      if (el === typedIn) el.setSelectionRange?.(v.length, v.length);
    };
    // page 1 is shown in two boxes: the locked start in its own box, your words beneath (user, 2026-11-10, Q158 = 2).
    // When the locked start alone is longer than page 1, page 1 is all locked and its end goes on in the overflow box.
    const lk = norm(this.locked()), p1 = r.page1;
    let lockPart = "", mine = p1;
    if (lk && p1 === lk) { lockPart = p1; mine = ""; }
    else if (lk && p1.startsWith(lk + ", ")) { lockPart = lk; mine = p1.slice(lk.length + 2); }
    else if (lk) { lockPart = p1; mine = ""; }
    put(l, lockPart); put(b, mine); put(o, r.rest);
    this.lastGood = { lock: l.value, box: b.value, ovf: o.value };
    if (fromTyping) this.say("");
    c.textContent = `Page 1 (the two boxes above together): ${r.used1} of ${r.limit} places used - ${r.limit - r.used1} left`;
    c.classList.remove("over");
    if (!r.fits) {
      oc.textContent = `Overflow box: about ${r.used_rest - r.limit} places too many - the end lands on page 3. Shorten it.`;
      oc.classList.add("over");
    } else {
      oc.textContent = r.rest ? `Overflow box (page 2): ${r.used_rest} of ${r.limit} places used - ${r.limit - r.used_rest} left`
                              : "Overflow box: empty - it fills only when the box above is full.";
      oc.classList.remove("over");
    }
  }
  // What the three boxes show, read as one text (the locked box, your words, the overflow box).
  shownText() {
    return norm([this.q(".lock").value, this.q(".box").value, this.q(".ovf").value].filter((x) => x.trim()).join(SEP));
  }
  // Your words out of the boxes' text, or null when the locked start is not intact.
  wordsFrom(combined) {
    const lock = norm(this.locked());
    if (!lock) return combined;
    if (combined === lock) return "";
    if (combined.startsWith(lock + ", ")) return combined.slice(lock.length + 2);
    return null;
  }
  typed(el) {
    if (this.mode === "model") { if (el === this.q(".lock")) this.recountModel(); return; }
    const l = this.q(".lock"), b = this.q(".box"), o = this.q(".ovf");
    const words = this.wordsFrom(this.shownText());
    if (words === null) {                           // the model's part is locked in these boxes
      l.value = this.lastGood.lock; b.value = this.lastGood.box; o.value = this.lastGood.ovf;
      return this.say("The start of the box is this model's own text. To change it, press Edit model text.", true);
    }
    this.setWords(words);
    this.layout(this.fullText(), true, el);
  }
  // Edit model text: the whole model text in the box; its count shows how it would sit in the two boxes.
  async recountModel() {
    const seq = ++this.countSeq;
    let r;
    try { r = await splitText(norm(this.q(".lock").value)); } catch (e) { r = { ok: false, error: String(e) }; }
    if (seq !== this.countSeq || this.mode !== "model") return;
    const c = this.q(".count");
    if (!r.ok) { c.textContent = "Could not count: " + (r.error || "no answer"); c.classList.add("over"); return; }
    c.textContent = r.fits
      ? `The model's text fills ${r.used1} of ${r.limit} places on page 1` + (r.rest ? ` and ${r.used_rest} in the overflow box.` : ".")
      : `The model's text is about ${r.used_rest - r.limit} places too long for the box and its overflow box - shorten it.`;
    c.classList.toggle("over", !r.fits);
  }

  // ---- following STEP 1 (the watcher) --------------------------------------
  async follow() {
    if (this.kind === "pos") {
      this.renderTriggers();                        // the trigger rows follow every source and dial
      // the trigger words appear, change or disappear with STEP 2, the Face Shelf and the LoRA bank
      const t = this.trigger();
      if (t !== this.lastTrig) {
        const seen = this.lastTrig !== undefined;
        this.lastTrig = t;
        if (seen && !this.editing) {
          // the trigger words moved in the Summary Signal box: render, then the WATCHER checks the boxes again
          Promise.resolve(this.render()).then(() => { const m = stepOneModel(); if (!m.problem && !this.editing) this.check(null, null, m.name); });
        }
      }
      this.follow10b();                             // the Make-the-picture preset follows the model too
      this.followCanvas();                          // and STEP 8b's picture size (user, 2026-11-08)
      this.followLoras();                           // and the LoRA bank's rows (user, 2026-10-04)
    }
    const m = stepOneModel();
    const key = m.problem ? "!" + m.problem : m.name;
    if (key === this.ckpt || this.mode === "model" || this.editing === "sig" || this.editing === "ovf") return;
    const first = this.ckpt === null;
    const oldStarting = this.startingWords, oldName = this.ckpt;
    this.ckpt = key; this.delAsk?.close(); this.replaceAsk.close();   // they were about the old model
    this.q(".ck").textContent = m.problem ? "WARNING: " + m.problem : m.name;
    if (this.pos) this.showFor();
    if (m.problem) { this.startingWords = ""; this.render(); return this.watcher(m.problem + " - no model text used", true); }
    // The workflow opened or STEP 1c's model changed: the automatic check (user, 2026-10-30, Q41 = 1).
    if (this.kind === "pos" && oldName !== key) this.kickChecks(m.name);
    const d = await jget(`${this.K.entry}?ckpt=${encodeURIComponent(m.name)}`);
    if (this.ckpt !== key) return;                  // the model changed again meanwhile
    this.startingWords = d.exists && d[this.K.field] ? String(d[this.K.field]).trim() : "";
    await this.render();
    if (this.ckpt !== key) return;
    this.check(first ? null : oldName, oldStarting, m.name);
  }
  // Confirm both actions actually happened: read the two boxes as they are on screen (call it after render()).
  check(oldName, oldStarting, name) {
    if (this.pos) return this.checkPos(oldName, oldStarting, name);
    const v = this.shownText();
    const problems = [];
    if (this.wordsFrom(v) === null) problems.push("the box does not start with " + shortName(name) + "'s text");
    if (oldStarting && oldStarting !== this.startingWords && v.startsWith(norm(oldStarting)))
      problems.push("the box still starts with the old model's text");
    if (problems.length) return this.watcher("PROBLEM - " + problems.join("; ") + ".", true);
    const what = this.kind === "neg" ? "don't-want words" : "text";
    const now = this.startingWords
      ? (this.enabled() ? (this.kind === "neg" ? `its own ${what} are at the start` : `'${this.startingWords}' is at the start`)
                        : `its ${what} are saved but switched OFF`)
      : `it has no model ${what} (n/a)`;
    const gone = oldName && oldStarting && oldStarting !== this.startingWords
      ? (this.kind === "neg" ? " The old model's words were taken out." : ` Taken out: '${oldStarting}'.`) : "";
    this.watcher(`${shortName(name)} - ${now}.${gone} Checked.`);
  }

  // ---- the automatic check (user, 2026-10-30, Q41 = 1 and Q44 = 1) ---------
  // No timer any more: when the workflow opens and when STEP 1c's model changes, the server checks the
  // loaded model and every new or changed LoRA (family.py), and - for a model with no saved words - looks
  // up the maker's front and back words (model_adder.py auto_words). When words were written, both
  // Summary Signal boxes load them at once.
  async kickChecks(name) {
    jpost("/freedom/lorastack/check", { checkpoint: name }).catch(() => null);
    let r;
    try { r = await jpost("/freedom/autowords/check", { ckpt: name }); } catch (e) { r = null; }
    this.showAuto(name, r);
    if (r && r.state === "looking up") this.pollAuto(name);
  }
  async pollAuto(name) {
    clearTimeout(this.autoTimer);
    this.autoTimer = setTimeout(async () => {
      let r;
      try { r = await jget(`/freedom/autowords/status?ckpt=${encodeURIComponent(name)}`); } catch (e) { r = null; }
      if (stepOneModel().name !== name) return;
      this.showAuto(name, r);
      if (r && r.state === "looking up") return this.pollAuto(name);
      if (r && /wrote/.test(r.result || "")) for (const p of panels()) { p.ckpt = null; p.follow(); }
    }, 2000);
  }
  showAuto(name, r) {
    if (!r) return this.watchAuto("New-model words: PROBLEM - could not ask the server.", true);
    if (r.state === "looking up") return this.watchAuto(`New model: looking up ${shortName(name)}'s front and back words on the maker's pages...`);
    if (r.state === "done" && r.steps) {
      const bad = /error|FAILED/.test(r.result || "");
      return this.watchAuto(`Words look-up for ${shortName(name)}: ${r.result}.${bad ? "" : " Checked."}`, bad);
    }
    this.watchAuto("");
  }

  // ---- the Make-the-picture box's preset - STEP 10b, 9b once STEP 8 is removed (user,
  // 2026-10-03: "the same existing watcher needs to make sure the proper presets get loaded") ----
  // When the model changes, the model's own preset is loaded into that box (ksampler_presets.js
  // does the loading), then this watcher reads the preset file and the box's four dials itself
  // and compares. Messages name the box by the step label in its own title.
  async follow10b() {
    if (this.ks10bBusy) return;
    const m = stepOneModel();
    const key = m.problem ? "!" + m.problem : m.name;
    if (key === this.ksKey) return;
    const ks = window.__freedomKS;
    const L = () => (ks ? ks.label() : "Make-the-picture box");
    if (m.problem) { this.ksKey = key; return this.watch10b(L() + ": " + m.problem + " - no preset loaded", true); }
    if (!ks) { this.ksKey = key; return this.watch10b("PROBLEM - the Make-the-picture presets code is not loaded.", true); }
    this.ks10bBusy = true;
    try {
      const r = await ks.ensure(m.name);
      if (r.problem === "the presets panel is not ready yet") return;              // try again next tick
      this.ksKey = key;
      if (r.problem && /Make-the-picture box/.test(r.problem)) return this.watch10b("PROBLEM - " + r.problem + ".", true);
      const want = await ks.presetValues(m.name), have = ks.dials();
      if (stepOneModel().name !== m.name) { this.ksKey = null; return; }          // changed again meanwhile
      if (!want) return this.watch10b(`${L()}: PROBLEM - no preset saved for ${shortName(m.name)}, so ${L()} was left as it was.`, true);
      if (!have) return this.watch10b(`${L()}: PROBLEM - cannot read its dials.`, true);
      const off = Object.keys(want).filter((k) => have[k] !== want[k]);
      if (off.length) return this.watch10b(`${L()}: PROBLEM - ` + off.map((k) => `${k} is ${have[k]}, the preset says ${want[k]}`).join("; ") + ".", true);
      this.watch10b(`${L()}: preset '${shortName(m.name)}' loaded - ${want.sampler_name} / ${want.scheduler} / ${want.steps} steps / CFG ${want.cfg}. Checked.`);
    } finally { this.ks10bBusy = false; }
  }

  // ---- STEP 8b's picture size (user, 2026-11-08, Q127 = 1: "the existing watcher must insure that the add model
  // and load model task occurred"). Add checkpoint/model saves the model's sizes (canvas_sizes.py); Load
  // checkpoint/model puts the default into 8b (canvas_presets.js). Checked again whenever the model, 8b's width or
  // height, or a Load press changes. Red: no sizes saved for the model, or Load could not put the default in.
  async followCanvas() {
    if (this.canvasBusy) return;
    const m = stepOneModel(), c = window.__freedomCanvas;
    const key = (m.problem ? "!" + m.problem : m.name) + "|" + (c ? c.stamp() : "no code");
    if (key === this.canvasKey) return;
    if (m.problem) { this.canvasKey = key; return this.watchCanvas(""); }       // the model part already says why
    if (!c) { this.canvasKey = key; return this.watchCanvas("Picture size: PROBLEM - the picture-size code is not loaded.", true); }
    this.canvasBusy = true;
    try {
      const r = await c.check(m.name);
      if (r.wait) return;                                                        // the 8b menu is not built yet
      if (stepOneModel().name !== m.name) return;                                // changed again meanwhile
      this.canvasKey = key;
      if (r.problem) return this.watchCanvas(`Picture size: PROBLEM - ${r.problem}.`, true);
      const L = r.label, name = shortName(m.name), size = (x) => `${x[0]} x ${x[1]}`;
      if (!r.exists) return this.watchCanvas(`${L}: PROBLEM - no picture sizes saved for ${name}. Press Add checkpoint/model and pick its file (it only adds what is missing).`, true);
      if (!r.def) return this.watchCanvas(`${L}: PROBLEM - no default size is set for ${name}. Pick a size in ${L} and press its "Make ... the default" button.`, true);
      if (r.lastLoad && !r.lastLoad.ok) return this.watchCanvas(`${L}: PROBLEM - Load did not put in ${name}'s ${c.DEFAULT_WORDS} size: ${r.lastLoad.problem}.`, true);
      if (!r.now) return this.watchCanvas(`${L}: PROBLEM - cannot read its width and height.`, true);
      const n = r.sizes.length, isDef = r.now[0] === r.def.w && r.now[1] === r.def.h;
      const one = r.sizes.some((s) => s.w === r.now[0] && s.h === r.now[1]);
      const how = r.pickedBy && r.pickedBy.model === m.name ? r.pickedBy.how : "";
      if (how === "load" && !isDef) return this.watchCanvas(`${L}: PROBLEM - Load put in ${size([r.def.w, r.def.h])} but it shows ${size(r.now)}.`, true);
      this.watchCanvas(`${L}: ${size(r.now)} - ` + (isDef ? (r.substitute ? `ComfyUI's own default, standing in because ${name}'s own size could not be determined` : `${name}'s ${c.DEFAULT_WORDS} size`) + (how === "load" ? ", put in by Load" : "")
        : one ? `one of ${name}'s sizes` + (how === "menu" ? ", picked in its menu" : "")
        : `not one of ${name}'s sizes (its menu has them)`) + ` (${n} size${n === 1 ? "" : "s"} saved). Checked.`);
    } finally { this.canvasBusy = false; }
  }

  // ---- the LoRA bank's rows (user, 2026-10-04: "hide the lora from incompatible models ...
  // this needs a process or the existing watcher") -------------------------------------------
  // Every 10 s, and at once when the model changes: each row of the general LoRA bank that is
  // switched on and holds a LoRA must be made for the loaded model's family (the same list the
  // bank's menu offers). A row that is not is named in red - the bank skips it when you Run.
  // Also shows the automatic check (family.py): "looking up new LoRAs" while it works.
  // Nothing is changed in the rows; nothing about hidden LoRAs is counted or listed.
  async followLoras() {
    const m = stepOneModel();
    const key = m.problem ? "!" : m.name;
    const now = Date.now();
    if (this.loraBusy || (key === this.loraKey && now - (this.loraAt || 0) < 10000)) return;
    this.loraBusy = true; this.loraKey = key; this.loraAt = now;
    let B = "";                                     // the LoRA bank's step ("STEP 6c"), named in full on screen (Q171)
    try {
      const banks = (app.graph?._nodes || []).filter((n) => n.comfyClass === "FreedomLoraStack" && n.mode !== 4 && n.mode !== 2);
      if (!banks.length || m.problem) return this.watchLoras("");
      const bm = String(banks[0].title || "").match(/^(?:STEP\s+)?(\d{1,2}[a-z]*)(?=\s|$)/);
      B = bm ? "STEP " + bm[1] : "LoRA bank";
      const auto = await jget("/freedom/lorastack/autocheck").catch(() => null);
      const d = await jget(`/freedom/lorastack/list?checkpoint=${encodeURIComponent(m.name)}`);
      if (stepOneModel().name !== m.name) { this.loraKey = null; return; }
      const allowed = new Set(d.loras || []);
      const bad = [];
      for (const n of banks) {
        const w = (k) => (n.widgets || []).find((x) => x.name === k)?.value;
        for (let i = 1; i <= 8; i++) {
          const name = String(w(`lora_${i}`) || "").trim();
          if (!name || w(`enabled_${i}`) === false || !Number(w(`strength_${i}`))) continue;
          if (!allowed.has(name)) bad.push(`row ${i} "${name.replace(/\.safetensors$/i, "")}"`);
        }
      }
      const fam = d.family_label || d.family || "unknown";
      const busy = auto && (auto.state === "checking" || auto.state === "looking up" || auto.pending)
        ? " New LoRAs are still being looked up." : "";
      // A look-up that broke is not an answer (user, 2026-11-04, Q91 = 1): the file stays hidden, nothing is
      // saved, and it is asked again at the next check.
      const failed = (auto && auto.failed) || [];
      const fails = failed.length
        ? ` Civitai look-up FAILED for ${failed.join("; ")} - not saved, tried again when the workflow opens or the model changes.`
        : "";
      if (bad.length) return this.watchLoras(`${B}: PROBLEM - ${bad.join(", ")} is not made for ${fam} models; ` +
                                             `it is skipped when you Run.${busy}${fails}`, true);
      if (fails) return this.watchLoras(`${B}: PROBLEM -${fails}${busy}`, true);
      this.watchLoras(`${B}: every LoRA in use is made for ${fam} models.${busy} Checked.`);
    } catch (e) {
      this.watchLoras((B || "LoRA bank") + ": PROBLEM - could not check the LoRA bank (" + e + ").", true);
    } finally { this.loraBusy = false; }
  }

  // ---- the model-text package ----------------------------------------------
  edit() {
    const m = stepOneModel(); if (m.problem) return this.say("Can't edit: " + m.problem, true);
    this.mode = "model"; this.buttons(); this.countSeq++;
    // the locked box opens for typing (black again) with the model's own words; your words are set aside meanwhile
    const l = this.q(".lock"), b = this.q(".box"), o = this.q(".ovf");
    l.readOnly = false; l.classList.add("modeltext"); l.placeholder = ""; l.value = this.startingWords; l.focus();
    b.readOnly = true; b.value = ""; b.placeholder = "(your words are set aside while you edit the model's own words above)";
    o.readOnly = true; o.value = "";
    this.q(".ocount").textContent = "";
    this.recountModel();
    this.say(`Editing ${shortName(m.name)}'s own text (your words are set aside meanwhile). Save model text, or Cancel.`);
  }
  cancel() {
    this.mode = "words"; this.buttons(); this.render();
    this.say("Nothing changed.");
  }
  async save() {
    const m = stepOneModel(); if (m.problem) return this.say("Can't save: " + m.problem, true);
    const text = norm(this.q(".lock").value);
    const r = await splitText(text);
    if (r.ok && !r.fits) return this.say("The model text alone does not fit in the box and its overflow box. Shorten it.", true);
    const d = await jpost(this.K.save, { ckpt: m.name, [this.K.field]: text });
    if (!d.ok) return this.say(d.error || "Could not save.", true);
    const oldStarting = this.startingWords;
    this.mode = "words"; this.buttons(); this.startingWords = String(d[this.K.field] || "").trim(); await this.render();
    this.check(m.name, oldStarting, m.name);
    this.say(d[this.K.field] ? "Saved as " + shortName(m.name) + "'s text." : "Saved as empty - n/a for " + shortName(m.name) + ".");
  }
  async del() {
    const m = stepOneModel(); if (m.problem) return this.say("Can't delete: " + m.problem, true);
    this.say("");
    this.delAsk.open("Remove " + shortName(m.name) + "'s model text for good? Your words are kept.",
      () => this.doDel(m), () => this.say("Cancelled - nothing was changed."));
  }
  async doDel(m) {
    const d = await jpost(this.K.del, { ckpt: m.name });
    if (!d.ok) return this.say(d.error || "Could not delete.", true);
    const oldStarting = this.startingWords;
    this.mode = "words"; this.buttons(); this.startingWords = ""; await this.render();
    this.check(m.name, oldStarting, m.name);
    this.say("Deleted " + shortName(m.name) + "'s model text. Your words are kept.");
  }
  async fillModels() {                            // every checkpoint ComfyUI knows, for "Save as"
    try {
      const d = await jget("/object_info/CheckpointLoaderSimple");
      const list = d.CheckpointLoaderSimple.input.required.ckpt_name[0] || [];
      const sel = this.q(".other");
      sel.innerHTML = `<option value="">${this.pos ? "-- save the Summary Signal words as which model? --" : "-- save model text as which model? --"}</option>` +
        list.map((n) => `<option value="${n.replace(/"/g, "&quot;")}">${n}</option>`).join("");
    } catch (e) { this.say("Could not list the models for Save as.", true); }
  }
  async saveAs(replace) {
    const target = this.q(".other").value;
    if (!target) return this.say("Pick the model to save this model text for, then press Save as.", true);
    const text = this.pos ? this.modelTextNow() : this.mode === "model" ? norm(this.q(".lock").value) : this.startingWords;
    const had = (await jget(`${this.K.entry}?ckpt=${encodeURIComponent(target)}`)).exists;
    if (had && !replace) {
      this.say("");
      return this.replaceAsk.open(shortName(target) + " already has model text. Replace it with this one?",
        () => this.saveAs(true), () => this.say("Cancelled - nothing was changed."));
    }
    const d = await jpost(this.K.save, { ckpt: target, [this.K.field]: text });
    if (!d.ok) return this.say(d.error || "Could not save.", true);
    this.say("Saved this model text as " + shortName(target) + "'s entry.");
    if (target === stepOneModel().name) { this.mode = "words"; this.editing = null; this.buttons(); this.ckpt = null; this.follow(); }
  }
  status(s) { this.q(".st").textContent = "At the last run: " + s; }
}

const panels = () => (app.graph?._nodes || []).filter((n) => n.__cfp).map((n) => n.__cfp);

// "Adjustable": its own drag handle on the bottom edge; the height is kept in the
// node's properties so it is saved with the workflow (same as prompt_slots.js).
function makeAdjustable(node, name, elem, minH = 24) {
  elem.style.resize = "vertical"; elem.style.overflow = "auto";
  elem.style.flex = "none";          // keep its own height (ComfyUI would share space evenly)
  elem.style.minHeight = minH + "px"; elem.style.boxSizing = "border-box";
  // Saved heights are put back once the node's saved settings have arrived, and a
  // height is stored only on a real drag (same as prompt_slots.js).
  (node.__adjustables = node.__adjustables || []).push([name, elem]);
  const now = node.properties?.freedom_heights?.[name];
  if (now) { elem.style.height = now + "px"; elem.__applied = Math.round(parseFloat(now)); }
  if (!node.__adjHooked) {
    node.__adjHooked = true;
    const orig = node.onConfigure;
    node.onConfigure = function () {
      const r = orig ? orig.apply(this, arguments) : undefined;
      for (const [nm, el] of this.__adjustables || []) {
        const h = this.properties?.freedom_heights?.[nm];
        if (h) { el.style.height = h + "px"; el.__applied = Math.round(parseFloat(h)); }
      }
      return r;
    };
  }
  // A height is stored only when YOU change it. Each field remembers the last
  // height the CODE gave it (__applied); any other height came from a drag. (Chrome
  // sends no pointer events for its own resize handle, so those cannot be used.)
  let t = null;
  new ResizeObserver(() => {
    clearTimeout(t);
    t = setTimeout(() => {
      if (!elem.isConnected || !elem.style.height) return;
      const h = Math.round(parseFloat(elem.style.height));
      if (!h || h === elem.__applied) return;           // the code set it - not a change
      elem.__applied = h;
      if (node.properties?.freedom_heights?.[name] === h) return;
      node.properties = node.properties || {};
      node.properties.freedom_heights = { ...(node.properties.freedom_heights || {}), [name]: h };
      setTimeout(() => { window.__freedomNoOverlap?.(node); app.extensionManager?.workflow?.activeWorkflow?.changeTracker?.checkState?.(); }, 50);
    }, 300);
  }).observe(elem);
}

// ---- STEP 7b Prompt Watcher: its own node (user, 2026-09-30) -------------------
// Split out of the Summary Signal (now the Positive Summary Signal). Screen only: FreedomPromptWatcher has no inputs
// or outputs, so the server never runs it; the page fills it after each run.
const WATCHER = "FreedomPromptWatcher";
const WATCH_PANEL = "freedom_prompt_watcher_panel";

class WatchPanel {
  constructor(node) {
    this.node = node;
    this.el = document.createElement("div"); this.el.className = "cfp";
    this.el.innerHTML = `
      <div class="t">PROMPT WATCHER - the finished prompt from the last run</div>
      <div class="ex">Every word the art model got for the last picture made from this page, in the
        order it got them: the Positive Summary Signal, your physical and everything-else boxes, her trigger
        word, and Portrait Master's words. Use it to spot a word that is missing, doubled or in the
        wrong place. Read-only. It starts empty when the page loads and fills after the next Run.</div>
      <textarea class="watch" readonly placeholder="Run a picture to see the finished prompt here."></textarea>`;
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"])
      this.el.addEventListener(ev, (e) => e.stopPropagation());
  }
  watch(finished) { this.el.querySelector(".watch").value = finished; }
}

const watchPanels = () => (app.graph?._nodes || []).filter((n) => n.__cfw).map((n) => n.__cfw);

app.registerExtension({
  name: "freedom.checkpoint_prefix",
  async setup() {
    api.addEventListener("executed", ({ detail }) => {
      const n = app.graph?.getNodeById?.(Number(detail?.node));
      const out = detail?.output || {};
      if (out.finished_prompt && (!n || n.comfyClass === "FreedomPromptParts"))
        for (const p of watchPanels()) p.watch(out.finished_prompt[0] ?? "");
      if (out.status && n?.__cfp) n.__cfp.status(out.status[0] ?? "");
    });
    setInterval(() => { for (const p of panels()) { p.follow(); p.watch7g(); p.watchKeywords(); } }, 700);
  },
  async afterConfigureGraph() {                     // a loaded workflow brings its own words
    for (const p of panels()) { p.ckpt = null; p.ksKey = null; p.mode = "words"; p.editing = null; p.buttons(); p.follow(); }
  },
  async nodeCreated(node) {
    if (LOADERS.includes(node.comfyClass)) {
      // React the moment STEP 1's model changes. The timer in setup() is only a backup:
      // Chrome slows timers in tabs that are not on screen (found in testing, 2026-09-29).
      const w = (node.widgets || []).find((x) => x.name === "ckpt_name");
      if (w && !w.__cfpHooked) {
        const orig = w.callback;
        w.callback = function (...args) {
          const r = orig?.apply(this, args);
          for (const p of panels()) p.follow();
          return r;
        };
        w.__cfpHooked = true;
      }
      return;
    }
    if (node.comfyClass === WATCHER) {
      css();
      const p = new WatchPanel(node); node.__cfw = p;
      const w = node.addDOMWidget(WATCH_PANEL, "FREEDOM_PROMPT_WATCHER", p.el,
        { serialize: false, hideOnZoom: false, getMinHeight: () => 200 });
      w.serialize = false;
      return;
    }
    if (node.comfyClass !== NODE && node.comfyClass !== NEG_NODE) return;
    css();
    const kind = node.comfyClass === NEG_NODE ? "neg" : "pos";
    const p = new Panel(node, kind); node.__cfp = p;
    const PANEL_ID = KINDS[kind].panel;
    // Your words are kept in the hidden "signal" field (saved with the workflow); the
    // panel's box is where you see and type them.
    const sw = (node.widgets || []).find((x) => x.name === "signal");
    if (sw) {
      // A multiline STRING widget draws its own textarea, so the element is hidden too
      // (same way as STEP 4b's hidden "state" field in freedom_portrait_control).
      sw.type = "hidden"; sw.computeSize = () => [0, -4];
      const hideEl = () => {
        const el = sw.element || sw.inputEl || sw.domElement;
        if (el) { el.style.display = "none"; return true; }
        return false;
      };
      if (!hideEl()) {
        let tries = 0;
        const t = setInterval(() => { if (hideEl() || ++tries > 20) clearInterval(t); }, 100);
      }
    }
    const ew = (node.widgets || []).find((x) => x.name === "enabled");
    if (ew) {
      const orig = ew.callback;
      ew.callback = function (...args) { const r = orig?.apply(this, args); p.render(); return r; };
    }
    // One adjustable field per section, in reading order, at the top of the node,
    // then the big green button (user, 2026-09-30).
    const added = [];
    // 7e (user, 2026-11-11): the three boxes get their own heights; the WATCHER goes under the green button
    const first = { locked: 110, box: 90, overflow: 130, sig: 290, user: 250 };
    if (kind === "pos") first.overflow = 270;
    let check = null;
    for (const [name, sec] of p.sections) {
      if (kind === "pos" && name === "check") { check = sec; continue; }
      const tall = name in first;
      makeAdjustable(node, name, sec, tall ? 60 : 24);
      if (tall && !node.properties?.freedom_heights?.[name]) { sec.style.height = first[name] + "px"; sec.__applied = first[name]; }
      if (kind === "pos" && name === "overflow") {
        // the one border line, between the Summary Signal box and the Overflow Box; card_look.js puts it in the middle
        // of the two line spaces
        // (a clear holder with the 2-pixel line at its top: ComfyUI gives every box a few pixels of its own, and only
        // the line itself is measured by card_look.js)
        const line = document.createElement("div"); line.className = "cfp-gapline"; line.innerHTML = "<div></div>";
        const lw = node.addDOMWidget(`${PANEL_ID}_gapline`, "FREEDOM_CKPT_START", line,
          { serialize: false, hideOnZoom: false, getMinHeight: () => 12, getMaxHeight: () => 12 });
        lw.serialize = false; added.push(lw);
      }
      const w = node.addDOMWidget(`${PANEL_ID}_${name}`, "FREEDOM_CKPT_START", sec, { serialize: false, hideOnZoom: false });
      w.serialize = false; added.push(w);
    }
    const g = document.createElement("div"); g.className = "cfp cfp-sec";
    g.innerHTML = `<button class="green">Update the FINAL COMBINED PROMPT</button><div class="gmsg"></div>`;
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) g.addEventListener(ev, (e) => e.stopPropagation());
    g.querySelector(".green").onclick = () => {
      const err = window.__freedomFinal ? window.__freedomFinal.update(KINDS[kind].finalKey) : "The FINAL COMBINED PROMPT code is not loaded.";
      const m = g.querySelector(".gmsg");
      const t = new Date().toLocaleTimeString();
      m.textContent = err || (kind === "pos"
        ? `done - the FINAL COMBINED PROMPT now has the Summary Signal, the Overflow Box and the User defined Summary Signal, in that order (${t})`
          + (p.editing ? `. The ${p.boxName(p.editing)} is still open for typing: its unsaved change was NOT sent - press its SAVE, then this button again.` : "")
        : `done - the FINAL COMBINED PROMPT now has this box's and its overflow box's text (${t})`);
      m.classList.toggle("err", !!err || !!p.editing);
    };
    makeAdjustable(node, "green", g, 40);
    const gw = node.addDOMWidget(`${PANEL_ID}_green`, "FREEDOM_CKPT_START", g, { serialize: false, hideOnZoom: false });
    gw.serialize = false; added.push(gw);
    if (check) {                                    // 7e: the WATCHER under the green button, above "enabled"
      makeAdjustable(node, "check", check, 24);
      const cw = node.addDOMWidget(`${PANEL_ID}_check`, "FREEDOM_CKPT_START", check, { serialize: false, hideOnZoom: false });
      cw.serialize = false; added.push(cw);
    }
    for (const w of added) node.widgets.splice(node.widgets.indexOf(w), 1);
    node.widgets.unshift(...added);
    p.follow();
  },
});
