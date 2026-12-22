// ==========================================================================
// FREEDOM SYSTEM - LoRA Stack panel (STEP 6c)
// Four LoRA rows, always shown. Never lists or applies a face LoRA - those are picked from the Face Shelf node.
//
// Rebuilt 2026-11-10 (user, Q151-Q155, go-ahead Q154 = 1):
//  - each row: ONE tick box (the row's own; unticked by default; ticked = the LoRA is used and ALL its trigger words
//    or word sets are copied into the Positive Summary Signal, 7e, or its overflow box - prompt_slots.js
//    triggerRows reads them from this panel), - / + and a drop-down menu with a scrollbar that lists only the LoRAs
//    of the loaded model's family, the strength, and the X that empties the row;
//  - under each row ONE text box with seven fields - Name, Family, Source, Description, Trigger words, Models it fits,
//    Extra notes - filled by the script (family.py / nodes.py box_info), with EDIT | SAVE like 1c's chart and a grip
//    under each field that changes its height (kept in the node's properties, saved with the workflow); one Civitai
//    picture made with the LoRA flush left; the Trigger words field starts with a plain-words line saying what the
//    words are and which prompt box they go in;
//  - two line spaces (36 px) under the model line at the top and between LoRAs;
//  - "Uninstall LoRA" under each row, like 1c's "Remove checkpoint/model" (type DELETE; Recycle Bin);
//  - "Add LoRA" at the bottom, like 1c's "Add checkpoint/model" (same size and blue), with its own steps box.
//
// The real per-row values live in hidden native widgets (enabled_i / lora_i / strength_i) so they are saved with
// the workflow and reach the Python node at Run - this panel is only their visible front end.
// Buttons are never disabled: a refused click says why and blinks the field it is about.
// ==========================================================================
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const FIELDS = [["name", "Name"], ["family", "Family"], ["source", "Source"], ["description", "Description"],
                ["trigger", "Trigger words"], ["fits", "Models it fits"], ["notes", "Extra notes"]];
const DEFAULT_H = { name: 46, family: 46, source: 80, description: 120, trigger: 80, fits: 80, notes: 120 };
const TRIGGER_SAYS = "These are the words the maker trained this LoRA with; writing them in the prompt calls up "
  + "what the LoRA learned. Each line is one word or word set. When this LoRA's tick box is ticked, all of them are "
  + "copied into the Positive Summary Signal box (STEP 7e), or into its overflow box beneath it when 7e is full.";
const TRIGGER_NONE = "The maker lists no trigger words for this LoRA, so ticking it copies nothing into the "
  + "Positive Summary Signal box (STEP 7e).";

// What Add LoRA does, step by step (checked line by line against nodes.py add_job and family.py _check_lora).
// When either changes, change this text too.
const ADD_HELP = `
<p><b>What the Add LoRA button does, step by step.</b> Nothing you saved with EDIT and SAVE is ever written over.</p>
<p><b>1. Picking the file.</b> The button opens a Windows file box on this PC. It may open behind this window.
Only a .safetensors file is accepted.</p>
<p><b>2. Checking the file.</b> The app reads the list of parts at the start of the file, without loading the whole
file. It accepts a LoRA made for the SDXL family (plain SDXL, Pony or Illustrious), and a LoRA made for Qwen-Image /
Qwen-Image-Edit, which STEP 12 (picture conversion) uses. A full model, or a LoRA for SD 1.5, Flux, Wan or another
kind, is refused and is not moved.</p>
<p><b>3. Moving the file.</b> The file is moved into the LoRA folder beside your SDXL models (Lora). If a LoRA with
the same name is already there, nothing is moved. A Qwen LoRA only shows in the LoRA box that is fed by a Qwen model
(STEP 12's), and an SDXL LoRA only in the box fed by STEP 1c's model.</p>
<p><b>4. The fingerprint.</b> The app works out the file's fingerprint (SHA256), a code made from every byte of the
file. Two files with the same fingerprint are the exact same file, so it finds the right LoRA even when the file was
renamed.</p>
<p><b>5. Civitai.</b> The app asks Civitai which LoRA has this fingerprint. It reads the LoRA's name, the version's
name, the Civitai model and version numbers, the date it was published, the base model it was made for (this sets
its family), every trigger word or word set the maker lists, the maker's whole description (the main page and the
version's notes), the maker's name, Civitai's tags, and every example picture the maker posted for this version with
the settings saved in it: the prompt, the don't-want words, the strength this LoRA was used at, the seed, the clip
skip, the other LoRAs used, and the picture's link. One of these pictures (the first still picture) is downloaded
for the box.</p>
<p><b>6. Not on Civitai.</b> The app reads the training notes inside the file. If they name the model the LoRA was
trained on, that model is looked up on Civitai to find the family. It also searches Hugging Face by the file's name
and uses a page only when it holds the exact same file; from that page it reads the maker's model card as the
description.</p>
<p><b>7. Three answers.</b> Each look-up gives one of three answers: found; not there; or failed (no internet, the
website busy, a time-out). A failed look-up saves nothing. It is tried again when the workflow opens or the model in
STEP 1c changes.</p>
<p><b>What it fills in.</b> The box under the LoRA's row: Name (the LoRA's name, version and file), Family (the
family and Civitai's base-model name), Source (the maker's page, the maker's name, the Civitai numbers and the
publish date), Description (the maker's whole description), Trigger words (one word or word set per line), Models
it fits (the models on this PC of the same family) and Extra notes (when it was looked up, who posted it, the tags,
and each example picture's settings and link). The picture goes on the left of the box. The LoRA then shows in the
menus whenever a model of its family is loaded in STEP 1c.</p>`;

const CSS = `
.fls-root{display:flex;flex-direction:column;gap:6px;font:12px/1.35 system-ui,Segoe UI,sans-serif;
  color:#ddd;background:#1c1c1c;border:1px solid #444;border-radius:6px;padding:8px;box-sizing:border-box}
.fls-bar{display:flex;align-items:center;gap:6px}
.fls-bar .t{font-weight:700;color:#cde3ff;font-size:12px;letter-spacing:.3px;flex:1}
.fls-btn{background:#2b2b2b;color:#ddd;border:1px solid #555;border-radius:4px;padding:3px 9px;cursor:pointer;font-size:11px}
.fls-btn:hover{background:#3a3a3a}
/* All OFF | All ON (user, 2026-10-01): the side the rows are on is green, the other gray; mixed = both gray */
.fls-pair{display:inline-flex;gap:2px}
.fls-pair .fls-btn{background:#55575c;color:#a0a0a0;border-color:#55575c}
/* every button has rounded corners on all four sides (user, 2026-11-24), the two of a pair too */
.fls-pair .fls-btn:hover{background:#6a6c72}
.fls-pair .fls-btn.on{background:#2e8b3e;color:#fff;border-color:#2e8b3e}
/* two line spaces (36 px) under the model line and between LoRAs (user, 2026-11-10) */
.fls-compat{color:#7fa8d9;font-size:10.5px;margin-bottom:36px}
.fls-compat.unknown{color:#a08040}
.fls-set{display:flex;flex-direction:column;gap:4px;margin-bottom:36px}
.fls-row{background:#161616;border:1px solid #333;border-radius:5px;padding:5px 6px;display:flex;gap:6px;align-items:center}
.fls-row input[type=checkbox]{width:18px;height:18px;flex-shrink:0;cursor:pointer}
.fls-row .step{background:#2b2b2b;color:#ddd;border:1px solid #555;border-radius:4px;width:26px;font:bold 14px/1 system-ui;padding:3px 0;cursor:pointer}
.fls-row .step:hover{background:#3a3a3a}
.fls-row .dd{flex:1;min-width:0;display:flex;align-items:center;gap:6px;background:#111;color:#f0c060;border:1px solid #444;
  border-radius:4px;padding:3px 6px;font-size:11.5px;cursor:pointer;text-align:left}
.fls-row .dd .lab{flex:1;overflow-wrap:anywhere}
.fls-row .dd .car{color:#aaa;flex-shrink:0}
.fls-row .dd.none{color:#888}
.fls-row .dd.off{color:#c98a4a}
.fls-row .strength{width:52px;background:#111;color:#ddd;border:1px solid #444;border-radius:4px;font-size:11.5px;padding:2px 4px}
.fls-row .x{color:#a66;cursor:pointer;font-size:13px;padding:0 3px;flex-shrink:0}
.fls-row .x:hover{color:#e88}
/* the drop-down list: always a scrollbar, only the loaded model's family */
.fls-ddlist{max-height:13.5em;overflow-y:scroll;background:#111;border:1px solid #4a86c8;border-radius:4px}
.fls-ddlist[hidden]{display:none}
.fls-ddlist div{padding:4px 8px;cursor:pointer;color:#ddd;overflow-wrap:anywhere;border-bottom:1px solid #222}
.fls-ddlist div:hover{background:#2b5f9e;color:#fff}
.fls-ddlist div.cur{color:#f0c060}
.fls-ddlist div.none{color:#888}
.fls-unrow{display:flex;justify-content:flex-end}
/* the same height as 1c's Load / Remove (10 px above and below the letters) and Remove's red */
.fls-btn.uninstall{font:12px sans-serif;padding:10px 10px;background:#333;color:#f99;border:1px solid #7a3a3a;border-radius:3px}
.fls-btn.uninstall:hover{background:#444}
.fls-confirm{display:flex;flex-direction:column;gap:5px;border:1px solid #c66;background:#2a1c1c;border-radius:5px;padding:6px}
.fls-confirm[hidden]{display:none}
.fls-confirm .ask{color:#fbb;font-size:12px;font-weight:600}
.fls-confirm label{color:#fbb;font-size:12px;display:flex;flex-direction:column;gap:3px}
.fls-confirm input{background:#111;color:#eee;border:1px solid #a66;border-radius:3px;padding:3px 6px;font:13px monospace;letter-spacing:1px}
.fls-confirm .rowb{display:flex;gap:6px}
.fls-confirm button{font:12px sans-serif;padding:2px 10px;background:#333;color:#eee;border:1px solid #666;border-radius:3px;cursor:pointer}
.fls-confirm button.yes{border-color:#a66;color:#fbb}
/* the LoRA's box: title line with EDIT | SAVE, then the picture flush left and the seven fields */
.fls-box{display:flex;flex-direction:column;gap:6px}
.fls-box .titlerow{position:relative;display:flex;align-items:center;gap:10px;border:1px solid #444;border-radius:6px;background:#1c1c1c;padding:3px 6px}
.fls-box .title{flex:none;font:12px sans-serif;color:#eee}
.fls-box .msg{flex:1;text-align:right;color:#9cc4ff;font-size:11px;overflow-wrap:anywhere}
.fls-box .msg.err{color:#f99}
.fls-box .eb{display:flex;gap:6px;flex:none}
.fls-box .eb button{font:12px sans-serif;padding:2px 10px;background:#333;color:#eee;border:1px solid #666;border-radius:3px;cursor:pointer}
.fls-box .eb button:hover{background:#444}
.fls-box .eb button.on{background:#2b5f9e;border-color:#4a86c8}
.fls-box .body{display:flex;gap:8px;align-items:flex-start}
.fls-box .pic{flex:none;width:150px;margin:0;align-self:flex-start}
.fls-box .pic img{display:block;width:150px;height:auto;border-radius:4px;border:1px solid #444}
.fls-box .pic .nopic{width:150px;box-sizing:border-box;border:1px dashed #555;border-radius:4px;padding:8px;color:#999;font-size:11px}
.fls-box table{flex:1;min-width:0;border-collapse:separate;border-spacing:0;table-layout:fixed;width:100%}
.fls-box th,.fls-box td{border:1px solid #444;padding:4px 6px;vertical-align:top;text-align:left}
.fls-box th{width:26%;color:#cde3ff;font-weight:normal;background:#232a33;border-right:none;border-radius:6px 0 0 6px}
.fls-box td.v{background:#1c1c1c;border-radius:0 6px 6px 0}
.fls-box td.v > .val{height:var(--h);overflow-y:auto;white-space:pre-wrap;overflow-wrap:anywhere;color:#ccc}
.fls-box td.v .says{color:#9cc4ff;font-size:11px;margin-bottom:4px;white-space:normal}
.fls-box td.v textarea{width:100%;height:var(--h);box-sizing:border-box;resize:none;display:block;
  font:12px/1.35 sans-serif;background:#111;color:#eee;border:1px solid #4a86c8}
.fls-box tr.gripr td{border:none;padding:0;background:none;border-radius:0}
.fls-grip{height:14px;overflow:hidden;cursor:ns-resize;touch-action:none;display:flex;align-items:center;justify-content:center}
.fls-grip::before{content:"";width:44px;height:3px;border-radius:2px;background:#aaa}
.fls-grip:hover::before{background:#fff}
/* Add LoRA: the same size and blue as 1c's Add checkpoint/model (checkpoint_picker.js .f1c button.add) */
.fls-addrow{display:flex;border:1px solid #444;border-radius:6px;background:#1c1c1c;padding:0 6px}
.fls-btn.addlora{font:700 12px sans-serif;padding:10px 126px;background:#2b5f9e;border:1px solid #4a86c8;color:#fff;border-radius:3px}
.fls-btn.addlora:hover{background:#3a74ba}
.fls-addlog{height:var(--h,9em);box-sizing:border-box;overflow-y:auto;font-size:12px;color:#bbb;background:#1c1c1c;
  border:1px solid #444;border-radius:6px;padding:4px 6px}
.fls-addlog p{margin:0 0 6px}
.fls-addlog b{color:#ddd}
.fls-addlog .bad,.fls-addlog.err{color:#f99}
.fls-addlog .prog{color:#9cc4ff}
.fls-empty{color:#888;padding:6px 2px}
.fls-blink{animation:flsblink .35s ease-in-out 3}
@keyframes flsblink{50%{outline:2px solid #f0c060;background:#4a3a10}}
`;
function css() {
  let s = document.getElementById("fls-css");
  if (!s) { s = document.createElement("style"); s.id = "fls-css"; document.head.appendChild(s); }
  s.textContent = CSS;
}

const MAX_ROWS = 4;
const STARTER_ROWS = 4;
const emptyRow = () => ({ enabled: false, lora: "", strength: 0.8 });   // unticked by default (user, 2026-11-10)
const blink = (el) => { if (!el) return; el.classList.remove("fls-blink"); void el.offsetWidth; el.classList.add("fls-blink"); };
async function jget(url) { return (await api.fetchApi(url)).json(); }
async function jpost(url, body) {
  return (await api.fetchApi(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                    body: JSON.stringify(body) })).json();
}

class Stack {
  constructor(node) {
    this.node = node;
    this.loraChoices = [];
    this.info = {};
    this.root = document.createElement("div");
    this.root.className = "fls-root";
    this.root.innerHTML = `
      <div class="fls-bar">
        <span class="t">GENERAL LORA STACK - both face modes, never her face</span>
        <span class="fls-pair">
          <button class="fls-btn alloff" title="Untick every row">All OFF</button><button class="fls-btn allon" title="Tick every row">All ON</button>
        </span>
        <button class="fls-btn refresh">Refresh list</button>
      </div>
      <div class="fls-compat"></div>
      <div class="fls-rows"></div>
      <div class="fls-addrow"><button class="fls-btn addlora" title="Pick a LoRA file; the app moves it in, looks it up and fills its box">Add LoRA</button></div>
      <div class="fls-addlog">${ADD_HELP}</div>
      <div class="fls-grip" data-g="addlog" title="Drag up or down to change the height of the box above"></div>`;
    this.rowsEl = this.root.querySelector(".fls-rows");
    this.compatEl = this.root.querySelector(".fls-compat");
    this.root.querySelector(".refresh").onclick = () => this.loadChoices(true);
    this.allOffBtn = this.root.querySelector(".alloff");
    this.allOnBtn = this.root.querySelector(".allon");
    const setAll = (on) => { this.rows.forEach((r) => { r.enabled = on; }); this.sync(); this.render(); };
    this.allOffBtn.onclick = () => setAll(false);
    this.allOnBtn.onclick = () => setAll(true);
    this.root.querySelector(".addlora").onclick = () => this.addLora();
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"])
      this.root.addEventListener(ev, (e) => e.stopPropagation());
    this.grip(this.root.querySelector('.fls-grip[data-g="addlog"]'), "addlog", () => this.root.querySelector(".fls-addlog"));
    const hAdd = this.heights().addlog;
    if (hAdd) this.root.querySelector(".fls-addlog").style.setProperty("--h", hAdd + "px");

    // hide the real per-row widgets - they carry the data, they are just not drawn
    for (let i = 1; i <= MAX_ROWS; i++) {
      for (const suf of ["enabled_", "lora_", "strength_"]) {
        const w = this.widget(suf + i);
        if (w) { w.type = "hidden"; w.options = w.options || {}; w.options.hidden = true; w.computeSize = () => [0, -4]; }
      }
    }
    this.rows = this.readRowsFromWidgets();
    this.loadChoices(false);
  }

  widget(name) { return (this.node.widgets || []).find((w) => w.name === name); }
  heights() { return this.node.properties?.fls_heights || {}; }

  // A grip under a box changes its height; the height is kept in the node's properties (saved with the workflow).
  grip(g, key, boxOf) {
    g.addEventListener("pointerdown", (e) => {
      e.preventDefault(); e.stopPropagation();
      const box = boxOf();
      if (!box) return;
      const zoom = box.getBoundingClientRect().height / (box.offsetHeight || 1) || 1;
      const y0 = e.clientY, h0 = box.offsetHeight;
      let h = h0;
      g.setPointerCapture(e.pointerId);
      const holder = box.closest("tr[data-k]") || box;
      const move = (m) => {
        h = Math.max(24, Math.round(h0 + (m.clientY - y0) / zoom));
        holder.style.setProperty("--h", h + "px");
        this.fitNode();
      };
      const up = () => {
        g.removeEventListener("pointermove", move); g.removeEventListener("pointerup", up); g.removeEventListener("pointercancel", up);
        const p = this.node.properties || (this.node.properties = {});
        p.fls_heights = { ...(p.fls_heights || {}), [key]: h };
        this.node.setDirtyCanvas?.(true, true);
      };
      g.addEventListener("pointermove", move); g.addEventListener("pointerup", up); g.addEventListener("pointercancel", up);
    });
  }
  fitNode() {
    const need = this.node.computeSize?.()[1] || 0;
    if (this.node.size[1] < need) this.node.setSize([this.node.size[0], need]);
  }

  findCheckpointName() { return this.findCheckpointWidget()?.value || ""; }
  findCheckpointWidget() {
    let node = this.node;
    for (let hop = 0; hop < 12 && node; hop++) {
      // ckpt_name: STEP 1c's checkpoint; unet_name: a separate diffusion model, such as STEP 12's Qwen editor
      const ckw = (node.widgets || []).find((w) => w.name === "ckpt_name" || w.name === "unet_name");
      if (ckw) return ckw;
      const idx = (node.inputs || []).findIndex((i) => i.type === "MODEL");
      if (idx < 0) return null;
      const input = node.inputs[idx];
      if (!input.link) return null;
      const link = app.graph.links[input.link];
      if (!link) return null;
      node = app.graph.getNodeById(link.origin_id);
    }
    return null;
  }
  hookCheckpointWidget() {
    const w = this.findCheckpointWidget();
    if (!w || w.__flsHooked) return;
    w.__flsHooked = true;
    const prev = w.callback;
    const self = this;
    w.callback = function () {
      const r = prev ? prev.apply(this, arguments) : undefined;
      self.loadChoices(true);
      return r;
    };
  }

  readRowsFromWidgets() {
    let lastUsed = 0;
    for (let i = 1; i <= MAX_ROWS; i++) {
      const en = this.widget("enabled_" + i)?.value;
      const lo = this.widget("lora_" + i)?.value;
      if (en || (lo && lo.length)) lastUsed = i;
    }
    const rows = [];
    for (let i = 1; i <= Math.max(STARTER_ROWS, lastUsed); i++) {
      rows.push({ enabled: !!this.widget("enabled_" + i)?.value, lora: this.widget("lora_" + i)?.value || "",
                  strength: this.widget("strength_" + i)?.value ?? 0.8 });
    }
    return rows;
  }

  async loadChoices() {
    this.hookCheckpointWidget();
    const ckpt = this.findCheckpointName();
    let info = null;
    try {
      const r = await api.fetchApi("/freedom/lorastack/list" + (ckpt ? "?checkpoint=" + encodeURIComponent(ckpt) : ""));
      info = await r.json();
      this.loraChoices = info.loras || [];
      this.info = info.info || {};
      if (info.pending) { clearTimeout(this.__retry); this.__retry = setTimeout(() => this.loadChoices(true), 4000); }
    } catch (e) {
      this.loraChoices = [];
      info = null;
    }
    this.renderCompatBar(ckpt, info);
    this.render();
  }

  renderCompatBar(ckpt, info) {
    // STEP 12's box (fed by the Qwen editor, picture_conversion) gets its own title (2026-11-16)
    const t = this.root.querySelector(".fls-bar .t");
    if (t) t.textContent = this.findCheckpointWidget()?.name === "unet_name"
      ? "PICTURE CONVERSION LORAS - for STEP 12's editor"
      : "GENERAL LORA STACK - both face modes, never her face";
    if (!ckpt) {
      this.compatEl.textContent = "No model found feeding this box - no LoRA can be matched to a family, so none is offered.";
      this.compatEl.className = "fls-compat unknown";
      return;
    }
    if (!info || info.checkpoint_base === "unknown") {
      this.compatEl.textContent = `Could not identify "${ckpt}"'s architecture.`;
      this.compatEl.className = "fls-compat unknown";
      return;
    }
    // LoRAs for other families simply stay out of the menu - no count, no reasons (user, 2026-10-03).
    this.compatEl.textContent = `Showing LoRAs trained for ${info.family_label} - the family of ${ckpt}`
      + (info.pending ? " - still checking some files..." : "");
    this.compatEl.className = "fls-compat" + (["unknown", "checking", "failed"].includes(info.family) ? " unknown" : "");
  }

  deleteRow(idx) { this.rows[idx] = emptyRow(); this.sync(); this.render(); }

  sync() {
    for (let i = 1; i <= MAX_ROWS; i++) {
      const row = this.rows[i - 1];
      const wEn = this.widget("enabled_" + i), wLo = this.widget("lora_" + i), wSt = this.widget("strength_" + i);
      if (wEn) wEn.value = row ? row.enabled : false;
      if (wLo) wLo.value = row ? row.lora : "";
      if (wSt) wSt.value = row ? row.strength : 0.8;
    }
    this.node.setDirtyCanvas(true, true);
  }

  showAllState() {
    const all = this.rows.length > 0 && this.rows.every((r) => r.enabled);
    const none = this.rows.every((r) => !r.enabled);
    this.allOnBtn.classList.toggle("on", all);
    this.allOffBtn.classList.toggle("on", none && !all);
  }

  render() {
    // keep scroll positions of the open boxes while the list re-renders
    this.rowsEl.innerHTML = "";
    if (!this.loraChoices.length) {
      const d = document.createElement("div");
      d.className = "fls-empty";
      d.textContent = "No LoRAs are trained for this model's family yet. Press Add LoRA to add one, or Refresh list after changing STEP 1c's model.";
      this.rowsEl.appendChild(d);
    }
    this.rows.forEach((row, idx) => this.rowsEl.appendChild(this.renderSet(row, idx)));
    this.showAllState();
    this.sync();
    this.fitNode();
  }

  renderSet(row, idx) {
    const set = document.createElement("div");
    set.className = "fls-set";
    const el = document.createElement("div");
    el.className = "fls-row";

    // ONE tick box for the whole LoRA (user, 2026-11-10): ticked = used, and its trigger words go into 7e
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.checked = row.enabled;
    cb.title = "Ticked: this LoRA is used, and its trigger words are copied into the Positive Summary Signal (7e)";
    cb.onchange = () => { row.enabled = cb.checked; this.sync(); this.showAllState(); };

    const list = ["", ...this.loraChoices];
    const allowed = !row.lora || this.loraChoices.includes(row.lora);
    const dd = document.createElement("button");
    dd.className = "dd" + (!row.lora ? " none" : allowed ? "" : " off");
    dd.title = "Open the list of LoRAs for the loaded model's family";
    dd.innerHTML = `<span class="lab"></span><span class="car">▾</span>`;
    dd.querySelector(".lab").textContent = !row.lora ? "(no LoRA)" : allowed ? row.lora
      : `${row.lora}  (not for this model's family - it will not be offered again)`;
    const ddl = document.createElement("div");
    ddl.className = "fls-ddlist";
    ddl.hidden = !row.__open;
    for (const n of list) {
      const it = document.createElement("div");
      it.textContent = n || "(no LoRA)";
      it.className = (n === row.lora ? "cur" : "") + (n ? "" : " none");
      it.onclick = () => { row.__open = false; this.pick(row, n); };
      ddl.appendChild(it);
    }
    dd.onclick = () => { row.__open = !row.__open; ddl.hidden = !row.__open; this.fitNode(); };

    const step = (d) => {
      let i = list.indexOf(row.lora);
      if (i < 0) i = d > 0 ? 0 : list.length;
      const j = i + d;
      if (j < 0 || j >= list.length) return blink(dd);
      this.pick(row, list[j]);
    };
    const minus = document.createElement("button");
    minus.className = "step"; minus.textContent = "−"; minus.title = "previous LoRA"; minus.onclick = () => step(-1);
    const plus = document.createElement("button");
    plus.className = "step"; plus.textContent = "+"; plus.title = "next LoRA"; plus.onclick = () => step(1);

    const st = document.createElement("input");
    st.className = "strength"; st.type = "number"; st.step = "0.05"; st.min = "-2"; st.max = "2";
    st.value = row.strength; st.title = "strength";
    st.onchange = () => { row.strength = parseFloat(st.value) || 0; this.sync(); };

    const x = document.createElement("span");
    x.className = "x"; x.title = "empty this row"; x.textContent = "✕";
    x.onclick = () => this.deleteRow(idx);

    el.append(cb, minus, dd, plus, st, x);
    set.append(el, ddl);
    if (row.lora) set.append(this.renderUninstall(row, idx, cb), this.renderBox(row, idx));
    return set;
  }

  pick(row, name) {
    if (row.editing) { row.msg = ["SAVE the box first - picking another LoRA would lose your edit.", true]; return this.render(); }
    row.lora = name; row.msg = null;
    this.sync(); this.render();
  }

  // Uninstall LoRA - like 1c's Remove checkpoint/model: type DELETE, everything to the Recycle Bin
  renderUninstall(row, idx, cb) {
    const wrap = document.createElement("div");
    wrap.innerHTML = `<div class="fls-unrow"><button class="fls-btn uninstall">Uninstall LoRA</button></div>
      <div class="fls-confirm" hidden><div class="ask"></div>
        <label><span>Type <b>DELETE</b> (in capitals) to confirm:</span><input class="typed" type="text" autocomplete="off" spellcheck="false" placeholder="DELETE"></label>
        <div class="rowb"><button class="yes">Confirm</button><button class="no">Cancel</button></div></div>`;
    const q = (s) => wrap.querySelector(s);
    q(".uninstall").onclick = () => {
      if (row.enabled) { row.msg = [`${row.lora} is ticked - untick it first, then uninstall it.`, true]; this.showMsg(idx, row); return blink(cb); }
      q(".ask").textContent = `Uninstall ${row.lora}? This moves the LoRA file, the files beside it with the same name `
        + `(its preview picture and LoRA Manager's notes), its looked-up information, its picture and your saved edits `
        + `to the Windows Recycle Bin. They can be restored from there.`;
      q(".typed").value = "";
      q(".fls-confirm").hidden = false;
      wrap.__askAt = performance.now();
      q(".typed").focus();
      this.fitNode();
    };
    q(".no").onclick = () => { q(".fls-confirm").hidden = true; row.msg = ["Cancelled - nothing was uninstalled.", false]; this.showMsg(idx, row); };
    q(".yes").onclick = async () => {
      if (performance.now() - (wrap.__askAt || 0) < 500) return;          // the 2nd half of a double-click
      if (q(".typed").value !== "DELETE") { row.msg = ["Type DELETE in capitals in the box above, then press Confirm.", true]; this.showMsg(idx, row); return blink(q(".typed")); }
      q(".fls-confirm").hidden = true;
      const name = row.lora;
      let d;
      try { d = await jpost("/freedom/lorastack/uninstall", { lora: name, ticked: row.enabled }); } catch (e) { d = null; }
      if (!d || !d.ok) { row.msg = ["Not uninstalled: " + (d?.error || "ComfyUI gave no proper answer"), true]; return this.showMsg(idx, row); }
      for (const r of this.rows) if (r.lora === name) { r.lora = ""; r.enabled = false; r.editing = null; }
      this.sync();
      this.compatEl.textContent = `Uninstalled ${name} - ${(d.removed || []).length} files went to the Recycle Bin.`;
      await this.loadChoices(true);
    };
    return wrap;
  }

  showMsg(idx, row) {
    const m = this.rowsEl.children[idx + (this.loraChoices.length ? 0 : 1)]?.querySelector(".fls-box .msg");
    if (!m) return;
    m.textContent = row.msg?.[0] || ""; m.classList.toggle("err", !!row.msg?.[1]);
  }

  renderBox(row, idx) {
    const inf = this.info[row.lora];
    const box = document.createElement("div");
    box.className = "fls-box";
    box.innerHTML = `<div class="titlerow"><div class="title">LoRA description</div><div class="msg"></div>
      <div class="eb"><button class="edit">EDIT</button><button class="save">SAVE</button></div></div>
      <div class="body"><figure class="pic"></figure><table></table></div>`;
    const q = (s) => box.querySelector(s);
    const msg = q(".msg");
    if (row.msg) { msg.textContent = row.msg[0]; msg.classList.toggle("err", !!row.msg[1]); }
    if (!inf) {
      q(".body").textContent = "No information - this LoRA is not in the list for the loaded model.";
      q(".edit").onclick = q(".save").onclick = () => { msg.textContent = "This LoRA is not in the list for the loaded model."; msg.classList.add("err"); };
      return box;
    }
    // the picture, flush left
    const pic = q(".pic");
    if (inf.picture) {
      const img = document.createElement("img");
      img.src = api.apiURL("/freedom/lorastack/picture?lora=" + encodeURIComponent(row.lora));
      img.alt = "A picture made with this LoRA, from the maker's Civitai page";
      img.onload = () => this.fitNode();
      pic.appendChild(img);
    } else {
      const n = document.createElement("div"); n.className = "nopic";
      n.textContent = "No picture: " + (inf.picture_how || "the look-up found none");
      pic.appendChild(n);
    }
    const tb = q("table");
    const H = this.heights();
    for (const [k, label] of FIELDS) {
      const tr = document.createElement("tr"); tr.dataset.k = k;
      const hk = `${idx}_${k}`;
      tr.style.setProperty("--h", (H[hk] || DEFAULT_H[k]) + "px");
      const th = document.createElement("th"); th.textContent = label + ((inf.edited || []).includes(k) ? " (edited)" : "");
      const td = document.createElement("td"); td.className = "v";
      const text = row.editing ? row.editing[k] : (inf.fields?.[k] ?? "");
      if (k === "trigger") {
        const says = document.createElement("div"); says.className = "says";
        says.textContent = (row.editing || text.trim()) ? TRIGGER_SAYS : TRIGGER_NONE;
        td.appendChild(says);
      }
      if (row.editing) {
        const ta = document.createElement("textarea"); ta.value = text;
        ta.oninput = () => { row.editing[k] = ta.value; };
        td.appendChild(ta);
      } else {
        const v = document.createElement("div"); v.className = "val"; v.textContent = text;
        td.appendChild(v);
      }
      tr.append(th, td);
      const gr = document.createElement("tr"); gr.className = "gripr";
      const gtd = document.createElement("td"); gtd.colSpan = 2;
      const g = document.createElement("div"); g.className = "fls-grip"; g.title = "Drag up or down to change the height of the box above";
      this.grip(g, hk, () => td.querySelector(".val, textarea"));
      gtd.appendChild(g); gr.appendChild(gtd);
      tb.append(tr, gr);
    }
    q(".edit").classList.toggle("on", !!row.editing);
    q(".edit").onclick = () => {
      if (row.editing) { msg.textContent = `Already editing - press SAVE to keep it for ${row.lora}.`; msg.classList.remove("err"); return; }
      row.editing = { ...inf.fields };
      row.msg = [`Editing ${row.lora}'s box - press SAVE to keep it.`, false];
      this.render();
    };
    q(".save").onclick = async () => {
      if (!row.editing) { msg.textContent = "Nothing to save - press EDIT first."; msg.classList.add("err"); return blink(tb); }
      let d;
      try { d = await jpost("/freedom/lorastack/fields/save", { lora: row.lora, fields: row.editing }); } catch (e) { d = null; }
      if (!d || !d.ok) { row.msg = ["Not saved: " + (d?.error || "ComfyUI gave no proper answer"), true]; this.showMsg(idx, row); return blink(tb); }
      this.info[row.lora] = { ...inf, ...d };
      row.editing = null;
      row.msg = [`Saved ${row.lora}'s box.` + ((d.edited || []).length ? "" : " Every field is back to what the script filled in."), false];
      this.render();
    };
    return box;
  }

  // Add LoRA - like 1c's Add checkpoint/model: the server does the work (nodes.py add_job); this shows its steps
  async addLora() {
    const log = this.root.querySelector(".fls-addlog");
    if (this.adding) return blink(log);
    let d;
    try { d = await jpost("/freedom/lorastack/add/start", {}); } catch (e) { d = null; }
    if (!d || !d.ok) { log.textContent = "Could not start: " + (d?.error || "ComfyUI gave no proper answer"); log.classList.add("err"); return; }
    this.adding = true; log.classList.remove("err");
    log.textContent = "Starting - a Windows file box opens on this PC (it may be behind this window).";
    const tick = async () => {
      let s;
      try { s = await jget("/freedom/lorastack/add/status"); } catch (e) { s = null; }
      // an older version of the same LoRA is installed: the job waits for an answer (user, 2026-11-19)
      if (s && s.state === "waiting" && s.ask && this.askShown !== s.ask.id && window.freedomChoicePopup) {
        this.askShown = s.ask.id;
        window.freedomChoicePopup(s.ask, "/freedom/lorastack/add/answer");
      }
      if (s && s.steps) {
        log.innerHTML = "";
        for (const stp of s.steps) {
          const line = document.createElement("div");
          line.textContent = (stp.ok ? "✓ " : "✗ ") + stp.text;
          if (!stp.ok) line.className = "bad";
          log.append(line);
        }
        if (s.state !== "done") { const p = document.createElement("div"); p.className = "prog"; p.textContent = "… " + s.state; log.append(p); }
        log.scrollTop = log.scrollHeight;
      }
      if (s && s.state === "done") {
        this.adding = false;
        try { await app.refreshComboInNodes?.(); } catch (e) { /* the list refreshes on the next page load */ }
        await this.loadChoices(true);
        return;
      }
      setTimeout(tick, 1000);
    };
    setTimeout(tick, 800);
  }
}

app.registerExtension({
  name: "freedom.lora_stack",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== "FreedomLoraStack") return;
    css();
    const onCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      if (onCreated) onCreated.apply(this, arguments);
      const s = new Stack(this);
      this.__fls = s;
      this.addDOMWidget("lora_stack", "FREEDOM_LORA_STACK", s.root,
        { serialize: false, hideOnZoom: false, getMinHeight: () => Math.max(300, s.root.scrollHeight + 8) });
      this.setSize([700, 640]);
    };
    // a workflow just loaded from disk - widget values are restored by now
    const onConfigure = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function () {
      if (onConfigure) onConfigure.apply(this, arguments);
      if (this.__fls) {
        this.__fls.rows = this.__fls.readRowsFromWidgets();
        this.__fls.render();
      }
    };
    const onConn = nodeType.prototype.onConnectionsChange;
    nodeType.prototype.onConnectionsChange = function () {
      const r = onConn ? onConn.apply(this, arguments) : undefined;
      if (this.__fls && !app.configuringGraph) this.__fls.loadChoices(true);
      return r;
    };
  },
  // Frontend 1.53.6 runs this hook once the whole graph, wires included, is loaded.
  async afterConfigureGraph() {
    for (const node of app.graph?.nodes || []) {
      if (node.__fls) await node.__fls.loadChoices(true);
    }
  },
});
