// web/negative_panel.js
//
// STEP 8b "don't want" text, saved per model (user, 2026-10-02):
//   - 8b fills itself in with the text saved for the model STEP 1 (1c) has picked, and follows it
//     when the model changes.
//   - Two buttons, EDIT and SAVE (user: "EDIT and SAVE", no dropdown). The box is locked until
//     EDIT; SAVE keeps the box's text for the model picked in 1c, then locks it again.
//   - Stored one file per model in user/default/checkpoint_negative/ (__init__.py routes).
// The 8b box is found by its wire: the CLIPTextEncode that feeds a KSampler's "negative" input.
// Not used when that box's text comes in on a wire (STEP 7f Don't-want Prompt, 2026-10-03).
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const LOADERS = ["CheckpointLoaderSimple", "CheckpointLoader", "CheckpointLoaderNF4",
                 "ImageOnlyCheckpointLoader", "unCLIPCheckpointLoader"];
const PANEL = "freedom_neg_panel";

function stepOneModel() {
  const loaders = (app.graph?._nodes || []).filter((n) => LOADERS.includes(n.comfyClass) && n.mode !== 4 && n.mode !== 2);
  if (loaders.length !== 1) return { name: "", problem: loaders.length ? "more than one model picker - not guessing" : "no model picker found" };
  const w = (loaders[0].widgets || []).find((x) => x.name === "ckpt_name");
  return { name: w ? String(w.value || "") : "", problem: w ? null : "model picker has no ckpt_name" };
}
const shortName = (n) => String(n || "").replace(/\.safetensors$/i, "");

async function jget(url) { return (await api.fetchApi(url)).json(); }
async function jpost(url, body) {
  return (await api.fetchApi(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                    body: JSON.stringify(body) })).json();
}

// The CLIPTextEncode wired into a KSampler's "negative" input.
function negativeNode() {
  const g = app.graph;
  if (!g) return null;
  const link = (id) => (g.links?.get ? g.links.get(id) : g.links?.[id]) || null;
  for (const ks of g._nodes || []) {
    const inp = (ks.inputs || []).find((i) => i.name === "negative");
    if (!inp || inp.link == null) continue;
    const l = link(inp.link);
    const src = l && g.getNodeById(l.origin_id);
    // Since 2026-10-03 (user, answer 1) the don't-want text comes from the STEP 7f shelf box by a
    // wire and no longer follows the model: this panel then stands down and leaves the box alone.
    const fromWire = (src?.inputs || []).some((i) => i.name === "text" && i.link != null);
    if (src && src.comfyClass === "CLIPTextEncode" && !fromWire) return src;
  }
  return null;
}

function css() {
  if (document.getElementById("freedom-neg-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-neg-css";
  s.textContent = `
    .fneg { font: 13px/1.45 sans-serif; color: #ccc; padding: 6px 8px; margin: 0 4px;
            border: 1px solid #555; border-radius: 4px; background: #1c1c1c; }
    .fneg .t { font-weight: bold; color: #cde3ff; }
    .fneg .ck { color: #f0c060; }
    .fneg .row { display: flex; gap: 6px; margin: 5px 0; }
    .fneg button { font: 12px sans-serif; padding: 3px 12px; background: #333; color: #eee;
                   border: 1px solid #666; border-radius: 3px; cursor: pointer; }
    .fneg button:hover { background: #444; }
    .fneg button.on { background: #2b5f9e; border-color: #4a86c8; }
    .fneg .msg { color: #9cc4ff; font-size: 12px; min-height: 15px; }
    .fneg .msg.err { color: #f99; }
    textarea.fneg-locked { color: #aaa !important; background: #181818 !important; }`;
  document.head.appendChild(s);
}

class NegPanel {
  constructor(node) {
    this.node = node; this.ckpt = null; this.editing = false;
    this.el = document.createElement("div");
    this.el.className = "fneg";
    this.el.innerHTML = `
      <div class="t">STEP 8b - "don't want" text, saved for each model</div>
      <div>Model picked in STEP 1: <span class="ck">-</span></div>
      <div class="row"><button class="edit">EDIT</button><button class="save">SAVE</button></div>
      <div class="msg"></div>`;
    this.q = (s) => this.el.querySelector(s);
    this.q(".edit").onclick = () => this.edit();
    this.q(".save").onclick = () => this.save();
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"])
      this.el.addEventListener(ev, (e) => e.stopPropagation());
  }
  w() { return (this.node.widgets || []).find((x) => x.name === "text"); }
  ta() {
    const w = this.w(); const root = w?.element || w?.inputEl;
    if (root && root.tagName === "TEXTAREA") return root;
    const nodeEl = document.querySelector(`[data-node-id="${this.node.id}"]`);
    return root?.querySelector?.("textarea") || nodeEl?.querySelector("textarea") || null;
  }
  say(t, err) { const m = this.q(".msg"); m.textContent = t || ""; m.classList.toggle("err", !!err); }
  lock(locked) {
    const ta = this.ta();
    if (ta) { ta.readOnly = locked; ta.classList.toggle("fneg-locked", locked); }
    this.q(".edit").classList.toggle("on", !locked);
  }
  setText(text) {
    const w = this.w(); if (!w) return;
    if (String(w.value ?? "") === text) return;
    w.value = text;
    const ta = this.ta(); if (ta) ta.value = text;
    try { w.callback?.(text); } catch (e) { /* no callback is fine */ }
    this.node.setDirtyCanvas?.(true, true);
  }
  async follow() {
    if (!this.editing) this.lock(true);                   // the box re-draws now and then; keep it locked
    const m = stepOneModel();
    const key = m.problem ? "!" + m.problem : m.name;
    if (key === this.ckpt) return;
    this.ckpt = key;
    this.q(".ck").textContent = m.problem ? "WARNING: " + m.problem : m.name;
    if (this.editing) {                                   // never overwrite an edit in progress
      this.say(`STEP 1 changed while editing - SAVE now keeps this text for ${shortName(m.name)}.`, true);
      return;
    }
    if (m.problem) { this.say(m.problem + " - 8b left as it is.", true); return; }
    let d;
    try { d = await jget(`/freedom/ckptneg/entry?ckpt=${encodeURIComponent(m.name)}`); }
    catch (e) { d = null; }
    if (this.ckpt !== key) return;                        // the model changed again meanwhile
    if (!d || !d.ok) { this.say("Could not read the saved text for this model" + (d?.error ? ": " + d.error : "") + " - 8b left as it is.", true); return; }
    if (d.exists) {
      this.setText(String(d.negative || ""));
      this.say(`Loaded ${shortName(m.name)}'s saved "don't want" text.`);
    } else {
      this.noEntry(m.name);
    }
  }
  // A model with nothing saved keeps 8b's previous text (user, 2026-10-02: option 2, then each
  // model gets its own text worked out from its Civitai page, maker and community).
  noEntry(name) {
    this.say(`Nothing saved for ${shortName(name)} yet - 8b keeps the text it had. Press EDIT, then SAVE to give ${shortName(name)} its own.`, true);
  }
  edit() {
    const m = stepOneModel();
    if (m.problem) return this.say("Can't edit: " + m.problem, true);
    this.editing = true; this.lock(false);
    const ta = this.ta(); ta?.focus();
    this.say(`Editing ${shortName(m.name)}'s "don't want" text - press SAVE to keep it for ${shortName(m.name)}.`);
  }
  async save() {
    const m = stepOneModel();
    if (m.problem) return this.say("Can't save: " + m.problem, true);
    const ta = this.ta(); const w = this.w();
    const text = String((ta ? ta.value : w?.value) ?? "").trim();
    if (w && ta && w.value !== ta.value) { w.value = ta.value; try { w.callback?.(ta.value); } catch (e) {} }
    let d;
    try { d = await jpost("/freedom/ckptneg/save", { ckpt: m.name, negative: text }); }
    catch (e) { d = null; }
    if (!d || !d.ok) return this.say("Not saved: " + (d?.error || "ComfyUI gave no proper answer"), true);
    this.editing = false; this.lock(true); this.ckpt = m.name;
    this.say(`Saved as ${shortName(m.name)}'s "don't want" text.`);
  }
}

app.registerExtension({
  name: "freedom.negative_panel",
  async setup() {
    css();
    setInterval(() => {
      const n = negativeNode();
      if (!n) return;
      if (!n.__fneg) {
        const p = new NegPanel(n); n.__fneg = p;
        const w = n.addDOMWidget(PANEL, "div", p.el, { serialize: false, hideOnZoom: false });
        w.serialize = false;
        n.widgets.splice(n.widgets.indexOf(w), 1);
        n.widgets.unshift(w);                              // at the top of the 8b box
        n.setDirtyCanvas?.(true, true);
      }
      n.__fneg.follow();
    }, 700);
  },
});
