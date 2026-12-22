// web/hints_panel.js
//
// "Hints for <model>" boxes in STEP 7c, 7d, 7e and 7f (user, 2026-10-03; since 2026-11-09 each chart is titled
// "<its box's name> hints for <model>", for example "Scene Prompt hints for <model>").
//   - One box per node, between the saved box and the prompt box, two line spaces (36 px)
//     from the boxes around it (the same gap the user set for 7d/7e on 2026-09-30).
//       7c: under "Model picked in STEP 1", above the Positive Summary Signal text box.
//       7d / 7e: under the saved window and its buttons, above the Scene / Physical prompt box.
//   - 7e only: while STEP 2a is on "random face" (Portrait Master in charge) the box shows the ONE shared
//     Portrait Master entry instead (user, 2026-10-03: one box, one section, switches with who is in charge).
//   - It follows the model LOADED in STEP 1c (ComfyUI's own ckpt_name - the model the next Run
//     uses), so it changes when "Load this checkpoint" is pressed.
//   - Shown as a small chart: each line "label | text" is one row; a line without "|" is a
//     full-width row. Locked until EDIT; SAVE keeps it for the loaded model (one file per model in
//     user/default/checkpoint_hints/, routes in __init__.py). Nothing saves by itself.
//   - Buttons are never disabled: a refused click says why and blinks the box.
//   - Under the saved text, read-only rows from the server (user, 2026-11-10: "If there is data, it's supposed to go
//     somewhere!"): where the chart's hints came from; in 7e also where the front words came from and the prompt of
//     each of the maker's example pictures; in 7j where the 7i don't-want words came from and each picture's
//     don't-want words (__init__.py _hint_extra). They are never put in the EDIT box, so SAVE never writes them.
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const LOADERS = ["CheckpointLoaderSimple", "CheckpointLoader", "CheckpointLoaderNF4",
                 "ImageOnlyCheckpointLoader", "unCLIPCheckpointLoader"];
const GAP = 36;                                   // two line spaces
const PARTS = [
  // part, node class, widget the box goes right BEFORE (falls back to the end)
  { part: "7c", cls: "FreedomCheckpointStartingWords", before: "freedom_ckpt_start_panel_locked" },   // page 1 starts with the locked box since 2026-11-10 (Q158)
  { part: "7d", cls: "FreedomScenePrompt", before: "freedom_parts_scene_box" },
  // 7g Actions and poses (user, 2026-11-09, Q142 = 4): its own chart - the pose rows that were in the Scene chart and
  // the makers' advice on actions and poses; titled "Actions and poses hints for <model>" from the box's own title
  { part: "actions", cls: "FreedomActionsPrompt", before: "freedom_parts_actions_box" },
  { part: "7e", cls: "FreedomPhysicalPrompt", before: "freedom_parts_physical_box" },
  // 7f Don't-want Prompt (user, 2026-10-03, answer 2): the maker's don't-want advice for the loaded model
  { part: "7f", cls: "FreedomNegativePrompt", before: "freedom_parts_negative_box" },
];
const short = (n) => String(n || "").replace(/\.safetensors$/i, "");

function loadedModel() {
  const loaders = (app.graph?._nodes || []).filter((n) => LOADERS.includes(n.comfyClass) && n.mode !== 4 && n.mode !== 2);
  if (loaders.length !== 1) return { name: "", problem: loaders.length ? "more than one model picker - not guessing" : "no model picker found" };
  const w = (loaders[0].widgets || []).find((x) => x.name === "ckpt_name");
  return { name: w ? String(w.value || "") : "", problem: w ? null : "model picker has no ckpt_name" };
}
// Portrait Master is in charge of 7e when STEP 2a (FreedomFaceSource) is on "random_face" - the
// mode in which STEP 5 (face router) sends Portrait Master's words into the prompt.
function pmInCharge() {
  const src = (app.graph?._nodes || []).filter((n) => n.comfyClass === "FreedomFaceSource" && n.mode !== 4 && n.mode !== 2);
  if (src.length !== 1) return false;
  const w = (src[0].widgets || []).find((x) => x.name === "mode");
  return String(w?.value || "") === "random_face";
}
async function jget(url) { return (await api.fetchApi(url)).json(); }
async function jpost(url, body) {
  return (await api.fetchApi(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                    body: JSON.stringify(body) })).json();
}

function css() {
  if (document.getElementById("freedom-hints-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-hints-css";
  s.textContent = `
    .fhint { font: 13px/1.4 sans-serif; color: #ccc; padding: 6px 8px; margin: 0 4px;
             border: 1px solid #5a6b3a; border-radius: 4px; background: #1b1f16; box-sizing: border-box;
             display: flex; flex-direction: column; gap: 5px; }
    .fhint .t { font-weight: bold; color: #d6e8a8; }
    .fhint .body { height: 220px; overflow-y: auto; }
    .fhint table { width: 100%; border-collapse: collapse; table-layout: fixed; }
    .fhint th, .fhint td { border: 1px solid #3d4a2a; padding: 3px 6px; vertical-align: top; text-align: left;
                           white-space: pre-wrap; overflow-wrap: anywhere; }
    .fhint th { width: 32%; color: #cfe3a0; font-weight: normal; background: #232b1a; }
    .fhint td.full { background: #20261a; color: #e6efcf; }
    .fhint textarea { width: 100%; height: 100%; box-sizing: border-box; resize: none;
                      font: 12px/1.4 monospace; background: #111; color: #eee; border: 1px solid #4a86c8; }
    .fhint .row { display: flex; gap: 6px; }
    .fhint button { font: 12px sans-serif; padding: 2px 10px; background: #333; color: #eee;
                    border: 1px solid #666; border-radius: 3px; cursor: pointer; }
    .fhint button:hover { background: #444; }
    .fhint button.on { background: #2b5f9e; border-color: #4a86c8; }
    /* the message line takes room only while it shows a message (user, 2026-11-10, Q161 = 1); it was always 2.9em tall */
    .fhint .msg { color: #9cc4ff; font-size: 12px; max-height: 2.9em; overflow-y: auto; }
    .fhint .msg:empty { display: none; }
    .fhint .msg.err { color: #f99; }
    .fhint .blink { animation: fhintblink 0.35s ease-in-out 3; }
    @keyframes fhintblink { 50% { outline: 2px solid #f0c060; background: #4a3a10; } }
    /* banner: who is in charge. Still for the model; a softly pulsing frame for Portrait Master */
    .fhint-root { margin-left: 4px; margin-right: 4px; display: flex; flex-direction: column; gap: 6px; }
    .fhint-root .fhint { margin: 0; }
    .fhint-banner { font: bold 13px/1.3 sans-serif; text-align: center; letter-spacing: 0.5px; padding: 5px 8px;
                    border-radius: 4px; color: #cfe3a0; background: #232b1a; border: 2px solid #5a6b3a; }
    .fhint-banner.pm { color: #ffd9a8; background: #3a2a14; border-color: #e0953a;
                       animation: fhintpulse 2.4s ease-in-out infinite; }
    @keyframes fhintpulse { 0%, 100% { box-shadow: 0 0 0 0 rgba(224,149,58,0.15); border-color: #b8772d; }
                            50% { box-shadow: 0 0 10px 2px rgba(224,149,58,0.55); border-color: #ffb45e; } }
    /* The banner is its own part at the very top of its box, its words flush left, with 11b's glowing frame (the
       yellow frame of 11b's auto_save button: 3 px #d4a72c, 2 px out, glowing every 2.4 s) (user, 2026-11-09, Q143:
       "that requested banner format of "LOADED..." should be moved to the very top of its respective node with the same
       glowing frame format of node 11b"). The padding leaves room for the glow. Portrait Master's banner (7g in random
       face) is the same part, so it moves to the top too, and keeps its own orange pulsing look. */
    .fhint-top { margin: 0 4px; padding: 8px 6px; box-sizing: border-box; }
    .fhint-banner:not(.pm) { text-align: left; outline: 3px solid #d4a72c; outline-offset: 2px;
                             animation: fhintglow 2.4s ease-in-out infinite; }
    @keyframes fhintglow { 0%, 100% { box-shadow: 0 0 0 2px rgba(240,192,96,0.25); outline-color: #d4a72c; }
                           50% { box-shadow: 0 0 12px 5px rgba(240,192,96,0.85); outline-color: #ffd479; } }`;
  document.head.appendChild(s);
}

// "label | text" lines -> chart rows; other lines -> full-width rows
function chart(text) {
  const t = document.createElement("table");
  for (const line of String(text || "").split(/\r?\n/)) {
    if (!line.trim()) {                       // a blank line keeps its space (user, 2026-11-08)
      const tr = document.createElement("tr"); const td = document.createElement("td");
      td.colSpan = 2; td.className = "blankline"; td.style.cssText = "height:1.4em;border:none;background:none;padding:0";
      tr.append(td); t.append(tr); continue;
    }
    const tr = document.createElement("tr");
    const i = line.indexOf("|");
    if (i > 0) {
      const th = document.createElement("th"); th.textContent = line.slice(0, i).trim();
      const td = document.createElement("td"); td.textContent = line.slice(i + 1).trim();
      tr.append(th, td);
    } else {
      const td = document.createElement("td"); td.colSpan = 2; td.className = "full"; td.textContent = line.trim();
      tr.append(td);
    }
    t.append(tr);
  }
  return t;
}

class Hints {
  constructor(node, part) {
    this.node = node; this.part = part; this.model = null; this.editing = false; this.text = ""; this.extra = "";
    // root = the banner (who is in charge, user 2026-10-03: option 1) above the hints box
    this.root = document.createElement("div");
    this.root.className = "fhint-root";
    this.root.style.marginTop = GAP + "px";
    if (part === "7c") this.root.style.marginBottom = GAP + "px";   // 7c's text box has no gap of its own
    this.banner = document.createElement("div");
    this.banner.className = "fhint-banner";
    this.top = document.createElement("div");             // the banner's own part, at the very top of the box
    this.top.className = "fhint-top";
    this.top.append(this.banner);
    this.el = document.createElement("div");
    this.el.className = "fhint";
    this.root.append(this.el);
    this.el.innerHTML = `
      <div class="t">Hints for -</div>
      <div class="body"></div>
      <div class="row"><button class="edit">EDIT</button><button class="save">SAVE</button></div>
      <div class="msg"></div>`;
    this.q = (s) => this.el.querySelector(s);
    this.q(".edit").onclick = () => this.edit();
    this.q(".save").onclick = () => this.save();
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) {
      this.root.addEventListener(ev, (e) => e.stopPropagation());
      this.top.addEventListener(ev, (e) => e.stopPropagation());
    }
  }
  // Portrait Master in charge: softly pulsing frame. The model in charge: still banner.
  setBanner(w) {
    const pm = !!w.pm;
    // "LOADED MODEL:" was "THE MODEL IS IN CHARGE:" (user, 2026-11-09)
    this.banner.textContent = pm ? "PORTRAIT MASTER IS IN CHARGE" : "LOADED MODEL: " + w.label;
    this.banner.classList.toggle("pm", pm);
  }
  say(t, err) { const m = this.q(".msg"); m.textContent = t || ""; m.classList.toggle("err", !!err); }
  blink() { const b = this.q(".body"); b.classList.remove("blink"); void b.offsetWidth; b.classList.add("blink"); }
  show(text) {
    this.text = text; const b = this.q(".body"); b.innerHTML = ""; b.append(chart(text));
    if (this.extra) { const t = chart(this.extra); t.className = "extra"; b.append(t); }   // the read-only rows
  }
  // who the box is for right now: Portrait Master (7e only, when it is in charge) or the loaded model
  who() {
    if (this.part === "7e" && pmInCharge()) return { pm: true, label: "Portrait Master", key: "PM" };
    const m = loadedModel();
    return { pm: false, problem: m.problem, name: m.name, label: m.problem ? "(no model)" : short(m.name),
             key: m.problem ? "!" + m.problem : m.name };
  }
  // The chart is named after its box (user, 2026-11-09, Q138 = 4: "Leave the hints charts in their respective nodes but
  // the charts for be renamed for example Hints for realism..." Should be "Action and poses hints for realisim...").
  // The box's name is the part of its title after its label ("7x - ") and before the next " - ", so the chart follows when the
  // box is renamed: "7f  -  Scene Prompt" -> "Scene Prompt hints for <model>".
  chartTitle(w) {
    const t = String(this.node.title || "").replace(/^(?:STEP\s+)?\d{1,2}[a-z]*\s*-\s*/, "").split(/\s+-\s+/)[0].trim();
    return (t && !/^(?:STEP\b|\d)/.test(t) ? t + " hints for " : "Hints for ") + w.label;
  }
  async follow() {
    const w = this.who();
    const title = this.chartTitle(w);
    if (this.q(".t").textContent !== title) this.q(".t").textContent = title;
    if (w.key === this.model) return;
    this.model = w.key;
    this.setBanner(w);
    if (this.editing) { this.say(`Switched to ${w.label} while editing - SAVE now keeps this for ${w.label}.`, true); return; }
    this.extra = "";
    if (w.problem) { this.show(""); return this.say(w.problem, true); }
    let d;
    const url = w.pm ? `/freedom/ckpthints/entry?pm=1&part=${this.part}`
                     : `/freedom/ckpthints/entry?ckpt=${encodeURIComponent(w.name)}&part=${this.part}`;
    try { d = await jget(url); } catch (e) { d = null; }
    if (this.model !== w.key) return;                     // switched again meanwhile
    if (!d || !d.ok) { this.show(""); return this.say("Could not read the hints" + (d?.error ? ": " + d.error : ""), true); }
    this.extra = d.extra || "";
    this.show(d.text || "");
    this.say(d.exists ? "" : `No hints saved for ${w.label} yet - press EDIT, then SAVE.`, !d.exists);
  }
  edit() {
    const w = this.who();
    if (w.problem) { this.say("Can't edit: " + w.problem, true); return this.blink(); }
    if (this.editing) return this.say(`Already editing - press SAVE to keep it for ${w.label}.`);
    this.editing = true;
    const ta = document.createElement("textarea"); ta.value = this.text;
    ta.title = 'One row per line. "label | text" makes two columns; a line without "|" spans the row.';
    const b = this.q(".body"); b.innerHTML = ""; b.append(ta); ta.focus();
    this.q(".edit").classList.add("on");
    this.say(`Editing the hints for ${w.label} - "label | text" per line. Press SAVE to keep it.`);
  }
  async save() {
    if (!this.editing) { this.say("Nothing to save - press EDIT first.", true); return this.blink(); }
    const w = this.who();
    if (w.problem) { this.say("Can't save: " + w.problem, true); return this.blink(); }
    const text = this.q(".body textarea")?.value ?? "";
    let d;
    try { d = await jpost("/freedom/ckpthints/save", w.pm ? { pm: true, part: this.part, text }
                                                        : { ckpt: w.name, part: this.part, text }); } catch (e) { d = null; }
    if (!d || !d.ok) { this.say("Not saved: " + (d?.error || "ComfyUI gave no proper answer"), true); return this.blink(); }
    this.editing = false; this.q(".edit").classList.remove("on"); this.model = w.key;
    // the read-only rows of the model saved for (the model may have changed while editing)
    if (!w.pm) {
      try {
        const e = await jget(`/freedom/ckpthints/entry?ckpt=${encodeURIComponent(w.name)}&part=${this.part}`);
        this.extra = e && e.ok ? (e.extra || "") : "";
      } catch (err) { this.extra = ""; }
    } else this.extra = "";
    this.show(d.text || "");
    this.say(`Saved the hints for ${w.label}.`);
  }
}

function place(node, w, before) {
  const ws = node.widgets || [];
  const from = ws.indexOf(w);
  const to = ws.findIndex((x) => x.name === before);
  if (to === -1 || from === to - 1) return;               // target not drawn yet, or already in place
  ws.splice(from, 1);
  ws.splice(ws.findIndex((x) => x.name === before), 0, w);
  node.setDirtyCanvas?.(true, true);
}

app.registerExtension({
  name: "freedom.hints_panel",
  async setup() {
    css();
    setInterval(() => {
      for (const n of app.graph?._nodes || []) {
        const spec = PARTS.find((p) => p.cls === n.comfyClass);
        if (!spec) continue;
        if (!n.__fhint) {
          const h = new Hints(n, spec.part); n.__fhint = h;
          const w = n.addDOMWidget(`freedom_hints_${spec.part}`, "div", h.root,
            { serialize: false, hideOnZoom: false,
              getMinHeight: () => h.root.offsetHeight + GAP + (spec.part === "7c" ? GAP : 0) });
          w.serialize = false; n.__fhintW = w;
          const tw = n.addDOMWidget(`freedom_hints_banner_${spec.part}`, "div", h.top,
            { serialize: false, hideOnZoom: false, getMinHeight: () => h.top.offsetHeight });
          tw.serialize = false; n.__fhintTopW = tw;
        }
        place(n, n.__fhintW, spec.before);                // the other panels may add their widgets later
        const ws = n.widgets || [], ti = ws.indexOf(n.__fhintTopW);
        if (ti > 0) { ws.splice(ti, 1); ws.unshift(n.__fhintTopW); n.setDirtyCanvas?.(true, true); }   // the very top
        n.__fhint.follow();
      }
    }, 700);
  },
});
