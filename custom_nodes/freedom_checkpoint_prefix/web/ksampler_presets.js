// web/ksampler_presets.js
//
// STEP 10b - 9b once STEP 8 is removed (the KSampler that makes the picture) - one preset per
// model (user, 2026-10-03).
//   - Top of the box: the presets package (Load, Save, Save as, Rename, Delete), like the face
//     repaint box's. A preset holds the four settings the makers talk about: sampler_name,
//     scheduler, steps and cfg. Nothing saves by itself.
//   - Each model's own preset is named after the model (file name without .safetensors). It is
//     loaded INTO 10b when the model in STEP 1c changes. The loading is done for the STEP 7c
//     WATCHER (checkpoint_prefix.js) through window.__freedomKS.ensure(), and the watcher then
//     checks the four dials itself and says so on its line (user: "the same existing watcher").
//   - Bottom of the box: "MAKER'S SETTINGS" - the makers' own settings for the model loaded in
//     STEP 1c, with sources (user/default/checkpoint_settings/<model>.json, read-only here).
//   - Presets are stored by freedom_portrait_control's routes with scope "ksampler":
//     user/default/portrait_presets/ksampler/<name>.json  {"node", "model", "values", "_saved"}
//   - Only the KSampler titled "... Make the picture" gets this (other workflows keep theirs).
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const SCOPE = "ksampler";
const TOP = "freedom_ks_presets";
const BOTTOM = "freedom_ks_maker";
const KEYS = ["sampler_name", "scheduler", "steps", "cfg"];
const LOADERS = ["CheckpointLoaderSimple", "CheckpointLoader", "CheckpointLoaderNF4",
                 "ImageOnlyCheckpointLoader", "unCLIPCheckpointLoader"];
const short = (n) => String(n || "").replace(/\.safetensors$/i, "");
// The box is found by what it does, not by its step number (STEP 8 is being removed, so this
// box moves from 10b to 9b - the user's answer 2 in another session, 2026-10-03): the KSampler
// titled "... Make the picture". Its step label is read from its own title for every message.
const is10b = (n) => n.comfyClass === "KSampler" && /Make the picture/i.test(String(n.title || ""));
// the box's label from the start of its title ("9b  -  ..." -> "STEP 9b"; older workflows wrote "STEP 9b")
const stepLabel = (n) => { const m = String(n?.title || "").match(/^(?:STEP\s+)?(\d{1,2}[a-z]*)(?=\s|$)/); return m ? "STEP " + m[1] : "the Make-the-picture box"; };

async function jget(url) { return (await api.fetchApi(url)).json(); }
async function jpost(url, body) {
  return (await api.fetchApi(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                    body: JSON.stringify(body) })).json();
}

function loadedModel() {
  const loaders = (app.graph?._nodes || []).filter((n) => LOADERS.includes(n.comfyClass) && n.mode !== 4 && n.mode !== 2);
  if (loaders.length !== 1) return { name: "", problem: loaders.length ? "more than one model picker - not guessing" : "no model picker found" };
  const w = (loaders[0].widgets || []).find((x) => x.name === "ckpt_name");
  return { name: w ? String(w.value || "") : "", problem: w ? null : "model picker has no ckpt_name" };
}

function css() {
  if (document.getElementById("freedom-ks-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-ks-css";
  s.textContent = `
    .fks { font: 13px/1.5 sans-serif; color: #ccc; padding: 6px 8px; margin: 0 4px;
           border: 1px solid #555; border-radius: 4px; background: #1c1c1c; box-sizing: border-box; }
    .fks .t { font-weight: bold; color: #cde3ff; margin-bottom: 4px; }
    .fks .own { color: #ffd580; font-weight: bold; margin-bottom: 4px; overflow-wrap: anywhere; }
    .fks .row { display: flex; gap: 6px; align-items: center; margin-bottom: 6px; flex-wrap: wrap; }
    .fks select, .fks input { background: #111; color: #eee; border: 1px solid #666; border-radius: 3px;
                              font: 13px sans-serif; padding: 2px 4px; flex: 1; min-width: 120px; }
    .fks button { font: 12px sans-serif; padding: 2px 8px; background: #333; color: #eee;
                  border: 1px solid #666; border-radius: 3px; cursor: pointer; }
    .fks button:hover { background: #444; }
    .fks button.danger { border-color: #a55; }
    .fks .msg { color: #bbb; font-size: 12px; min-height: 14px; }
    .fks .msg.err { color: #f99; }
    /* fills exactly the space the box gives it; the chart scrolls inside, never spills out */
    /* ComfyUI 1.53.6 draws nodes as page elements and gives every widget "flex: 1" (fill the spare
       space); "flex: none" keeps these panels at their own height instead */
    .fks { flex: none !important; }
    .fks.maker { border-color: #5a6b3a; background: #1b1f16; height: 280px; display: flex; flex-direction: column;
                 overflow: hidden; }
    .fks.maker .t { color: #d6e8a8; flex: none; }
    .fks.maker .body { flex: 1; min-height: 0; overflow-y: auto; }
    .fks.maker .msg { flex: none; max-height: 3.2em; overflow-y: auto; }
    .fks.maker table { width: 100%; border-collapse: collapse; table-layout: fixed; }
    .fks.maker th, .fks.maker td { border: 1px solid #3d4a2a; padding: 3px 6px; vertical-align: top; text-align: left;
                                   white-space: pre-wrap; overflow-wrap: anywhere; }
    .fks.maker th { width: 32%; color: #cfe3a0; font-weight: normal; background: #232b1a; }
    .fks.maker td.full { background: #20261a; color: #e6efcf; }
    .fks .blink { animation: fksblink 0.33s ease-in-out 3; }
    @keyframes fksblink { 50% { outline: 3px solid #ffd479; background: #3a3215; } }`;
  document.head.appendChild(s);
}

// "label | text" lines -> chart rows; other lines -> full-width rows (same as the hints boxes)
function chart(text) {
  const t = document.createElement("table");
  for (const line of String(text || "").split(/\r?\n/)) {
    if (!line.trim()) continue;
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
function dial(node, key) { return (node.widgets || []).find((w) => w.name === key); }
function isWired(node, key) {
  const inp = (node.inputs || []).find((i) => i.name === key || i.widget?.name === key);
  return !!(inp && inp.link != null);
}
function capture(node) {
  const out = {};
  for (const k of KEYS) { const w = dial(node, k); if (w) out[k] = w.value; }
  return out;
}
// Puts the values into the dials. A value the dial does not offer is refused, not forced.
function applyValues(node, values) {
  const changed = [], refused = [], wired = [];
  for (const k of KEYS) {
    if (!(k in values)) continue;
    const w = dial(node, k);
    if (!w) { refused.push(k + " (no such dial)"); continue; }
    if (isWired(node, k)) { wired.push(k); continue; }
    const opts = w.options?.values;
    if (Array.isArray(opts) && !opts.includes(values[k])) { refused.push(`${k} '${values[k]}' (not offered)`); continue; }
    if (w.value !== values[k]) {
      w.value = values[k];
      try { w.callback?.(w.value); } catch (e) { /* no callback is fine */ }
      changed.push(k);
    }
  }
  node.setDirtyCanvas?.(true, true);
  return { changed, refused, wired };
}
const describe = (v) => v ? `${v.sampler_name} / ${v.scheduler} / ${v.steps} steps / CFG ${v.cfg}` : "-";

class Panel {
  constructor(node) {
    this.node = node; this.model = null;
    this.el = document.createElement("div");
    this.el.className = "fks";
    this.el.innerHTML = `
      <div class="t"><span class="lbl">-</span> KSampler Presets - one preset per model, loaded when a new checkpoint/model is loaded in node Group 1</div>
      <div class="own">This model's preset: -</div>
      <div class="row"><select class="list"></select>
        <button class="load">Load</button><button class="save">Save</button></div>
      <div class="row"><input class="name" placeholder="name for Save as / Rename">
        <button class="saveas">Save as</button><button class="rename">Rename</button>
        <button class="delete danger">Delete</button></div>
      <div class="msg"></div>`;
    this.maker = document.createElement("div");
    this.maker.className = "fks maker";
    this.maker.innerHTML = `<div class="t">MAKER'S SETTINGS for -</div><div class="body"></div><div class="msg"></div>`;
    this.q = (s) => this.el.querySelector(s);
    this.q(".load").onclick = () => this.selected() ? this.load(this.selected()) : this.need(".list", "Pick the preset to load.");
    this.q(".save").onclick = () => this.selected() ? this.save() : this.need(".list", "Pick the preset to save over, or use Save as.");
    this.q(".saveas").onclick = () => this.saveAs();
    this.q(".rename").onclick = () => this.selected() ? this.rename() : this.need(".list", "Pick the preset to rename.");
    this.q(".delete").onclick = () => this.selected() ? this.del() : this.need(".list", "Pick the preset to delete.");
    this.delAsk = askBox(this.q(".delete"));               // Delete asks in the box (user, 2026-10-01)
    for (const el of [this.el, this.maker])
      for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"])
        el.addEventListener(ev, (e) => e.stopPropagation());
  }
  say(t, err) { const m = this.q(".msg"); m.textContent = t || ""; m.classList.toggle("err", !!err); }
  need(sel, text) {                                          // buttons are never disabled: the field blinks
    const f = this.q(sel); this.say(text, true);
    f.classList.remove("blink"); void f.offsetWidth; f.classList.add("blink"); f.focus?.();
  }
  selected() { return this.q(".list").value; }

  async refresh(keep) {
    const sel = this.q(".list");
    const want = keep ?? sel.value;
    let d; try { d = await jget(`/freedom/pm/presets?scope=${SCOPE}`); } catch (e) { d = {}; }
    const names = (d.presets || []).map((p) => p.name);
    sel.innerHTML = `<option value="">-- pick a preset --</option>` +
      names.map((n) => `<option value="${n.replace(/"/g, "&quot;")}">${n}</option>`).join("");
    sel.value = names.includes(want) ? want : "";
  }
  async read(name) {
    const d = await jget(`/freedom/pm/preset?scope=${SCOPE}&name=${encodeURIComponent(name)}`);
    return d && d.ok ? (d.data?.values || null) : null;
  }
  async load(name, auto) {
    const values = await this.read(name);
    if (!values) { this.say(`No preset called ${name}.`, true); return { ok: false, problem: `no preset called '${name}'` }; }
    const r = applyValues(this.node, values);
    const bad = [...r.refused.map((x) => "refused " + x), ...r.wired.map((x) => x + " is wired - left alone")];
    this.say((auto ? "Model changed - loaded " : "Loaded ") + `${name}: ${describe(values)}` +
             (bad.length ? ". " + bad.join("; ") : "."), !!bad.length);
    await this.refresh(name);
    return { ok: !bad.length, name, values, problem: bad.join("; ") || null };
  }
  async write(name, overwrite) {
    const m = loadedModel();
    const d = await jpost("/freedom/pm/preset/save",
      { scope: SCOPE, name, overwrite, data: { node: "KSampler", model: m.name || "", values: capture(this.node) } });
    if (!d.ok) { this.say(d.error || "Could not save.", true); return false; }
    await this.refresh(d.name);
    this.say(`Saved ${d.name}: ${describe(capture(this.node))}.`);
    this.model = null; this.follow();
    return true;
  }
  async save() { await this.write(this.selected(), true); }
  async saveAs() {
    const name = this.q(".name").value.trim();
    if (!name) return this.need(".name", "Type a name for the new preset, then press Save as.");
    if (await this.write(name, false)) this.q(".name").value = "";
  }
  async rename() {
    const name = this.selected(), to = this.q(".name").value.trim();
    if (!to) return this.need(".name", "Type the new name, then press Rename.");
    const d = await jpost("/freedom/pm/preset/rename", { scope: SCOPE, name, new_name: to });
    if (!d.ok) return this.say(d.error || "Could not rename.", true);
    this.q(".name").value = ""; await this.refresh(d.name);
    this.say(`Renamed ${name} to ${d.name}.`);
  }
  del() {
    const name = this.selected();
    this.say("");
    this.delAsk.open(`Delete the preset ${name} for good?`, async () => {
      if (this.selected() !== name) return this.say("The menu changed before Confirm - nothing was deleted.", true);
      const d = await jpost("/freedom/pm/preset/delete", { scope: SCOPE, name });
      if (!d.ok) return this.say(d.error || "Could not delete.", true);
      await this.refresh(""); this.say(`Deleted ${name}.`);
    }, () => this.say("Cancelled - nothing was changed."));
  }

  // the bottom box follows the model loaded in STEP 1c
  async follow() {
    const lbl = stepLabel(this.node);
    if (this.q(".lbl").textContent !== lbl) this.q(".lbl").textContent = lbl;
    const m = loadedModel();
    const key = m.problem ? "!" + m.problem : m.name;
    if (key === this.model) return;
    this.model = key;
    const t = this.maker.querySelector(".t"), body = this.maker.querySelector(".body"), msg = this.maker.querySelector(".msg");
    this.q(".own").textContent = "This model's preset: " + (m.problem ? "(no model)" : short(m.name));
    t.textContent = "MAKER'S SETTINGS for " + (m.problem ? "(no model)" : short(m.name));
    body.innerHTML = ""; msg.textContent = "";
    if (m.problem) { msg.textContent = m.problem; return; }
    let d; try { d = await jget(`/freedom/ckptsettings/entry?ckpt=${encodeURIComponent(m.name)}`); } catch (e) { d = null; }
    if (this.model !== key) return;
    if (!d || !d.ok) { msg.textContent = "Could not read the maker's settings" + (d?.error ? ": " + d.error : ""); return; }
    if (!d.exists) { msg.textContent = `No maker's settings saved for ${short(m.name)} yet.`; return; }
    body.append(chart(d.text));
    if (d.sources) msg.textContent = "Sources: " + d.sources;
  }
}

const tenB = () => (app.graph?._nodes || []).filter((n) => is10b(n) && n.mode !== 4 && n.mode !== 2);

// For the STEP 7c WATCHER: load the model's own 10b preset. Never guesses: no box, two boxes,
// or no preset for the model are reported back as the problem.
window.__freedomKS = {
  async ensure(modelName) {
    const boxes = tenB();
    if (boxes.length !== 1) return { ok: false, problem: boxes.length ? "more than one Make-the-picture box - not guessing" : "no Make-the-picture box in this workflow" };
    const p = boxes[0].__fks;
    if (!p) return { ok: false, problem: "the presets panel is not ready yet" };
    return p.load(short(modelName), true);
  },
  async presetValues(modelName) {
    const d = await jget(`/freedom/pm/preset?scope=${SCOPE}&name=${encodeURIComponent(short(modelName))}`);
    return d && d.ok ? (d.data?.values || null) : null;
  },
  dials() { const b = tenB(); return b.length === 1 ? capture(b[0]) : null; },
  label() { const b = tenB(); return b.length === 1 ? stepLabel(b[0]) : "Make-the-picture box"; },
};

app.registerExtension({
  name: "freedom.ksampler_presets",
  async setup() {
    css();
    // The title is only known after the workflow's saved settings arrive, so the box is
    // found by looking (same way as hints_panel.js), not in nodeCreated.
    setInterval(() => {
      for (const n of app.graph?._nodes || []) {
        if (!is10b(n) || n.__fks) continue;
        const p = new Panel(n); n.__fks = p;
        const top = n.addDOMWidget(TOP, "FREEDOM_KS_PRESETS", p.el, { serialize: false, hideOnZoom: false, getMinHeight: () => 150 });
        top.serialize = false;
        n.widgets.splice(n.widgets.indexOf(top), 1);
        n.widgets.unshift(top);                              // presets at the top of the box
        const bottom = n.addDOMWidget(BOTTOM, "FREEDOM_KS_MAKER", p.maker, { serialize: false, hideOnZoom: false, getMinHeight: () => 290, getMaxHeight: () => 290 });
        bottom.serialize = false;                            // maker's settings at the bottom
        p.refresh();
      }
      for (const n of tenB()) n.__fks?.follow();
    }, 700);
  },
});
