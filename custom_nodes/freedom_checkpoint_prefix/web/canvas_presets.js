// web/canvas_presets.js
//
// STEP 8b - the picture size (ComfyUI's EmptyLatentImage), one set of size presets per model (user, 2026-11-08,
// Q127 = 1).
//   - Add checkpoint/model finds every picture size for a model - in the maker's words, the maker's own example
//     pictures and other people's pictures of that version - and marks one as the "default/preferred/commonly
//     used" size (canvas_sizes.py). They are saved in user/default/canvas_sizes/<model>.json and read here through
//     /freedom/canvas/entry.
//   - The top of 8b: a menu of the loaded model's sizes, the default marked, and where each size came from.
//     Picking one puts its width and height into 8b's own width and height (the real settings, saved and sent at
//     Run). The number of pictures (batch_size) is never changed here.
//   - Load checkpoint/model (checkpoint_picker.js) calls window.__freedomCanvas.loadDefault(): the default's width
//     and height go into 8b. The STEP 7e WATCHER (checkpoint_prefix.js) checks it through
//     window.__freedomCanvas.check().
//   - The box is found by what it does, not by its title: the EmptyLatentImage wired into the latent_image of the
//     KSampler titled "... Make the picture" (STEP 9b).
//   - Two buttons under the menu (user, 2026-11-08, Q132 = 1), both for the size now in 8b's width and height:
//     "Make ... the default" (the loaded model's default from now on; added to the menu first if it is not there) and
//     "Add ... to the menu". They save through /freedom/canvas/change; nothing else here saves anything. Buttons are
//     never switched off: when a press cannot do anything, the menu blinks and the line under it says why.
//   - A model whose size could not be determined gets ComfyUI's own default as a stand-in ("substitute" in its
//     file); the menu marks it as such.
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const PANEL = "freedom_canvas_presets";
const LOADERS = ["CheckpointLoaderSimple", "CheckpointLoader", "CheckpointLoaderNF4",
                 "ImageOnlyCheckpointLoader", "unCLIPCheckpointLoader"];
const DEFAULT_WORDS = "default/preferred/commonly used";
const short = (n) => String(n || "").replace(/\.safetensors$/i, "");
const sizeText = (w, h) => `${w} x ${h}`;
// the box's label from the start of its title ("8b  -  ..." -> "STEP 8b"; older workflows wrote "STEP 8b")
const stepLabel = (n) => { const m = String(n?.title || "").match(/^(?:STEP\s+)?(\d{1,2}[a-z]*)(?=\s|$)/); return m ? "STEP " + m[1] : "the picture-size box"; };

// A ComfyUI that was started before the picture-size code existed (or whose add-on did not load) answers 404 with
// an empty page; that is said in plain words instead of a JSON error (user, 2026-11-08: "this is not right").
const NOT_LOADED = "ComfyUI does not know the picture-size code yet (it answered 404, not found). It was started before "
  + "this code was added, or this add-on did not load. Restart ComfyUI";
async function answer(res) {
  if (res.status === 404) return { ok: false, error: NOT_LOADED, notLoaded: true };
  const text = await res.text();
  try { return JSON.parse(text); } catch (e) { return { ok: false, error: `ComfyUI answered ${res.status} with something that is not a list (${text.slice(0, 80) || "empty"})` }; }
}
async function jget(url) { return answer(await api.fetchApi(url)); }
async function jpost(url, body) {
  return answer(await api.fetchApi(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                          body: JSON.stringify(body) }));
}

function loadedModel() {
  const loaders = (app.graph?._nodes || []).filter((n) => LOADERS.includes(n.comfyClass) && n.mode !== 4 && n.mode !== 2);
  if (loaders.length !== 1) return { name: "", problem: loaders.length ? "more than one model picker - not guessing" : "no model picker found" };
  const w = (loaders[0].widgets || []).find((x) => x.name === "ckpt_name");
  return { name: w ? String(w.value || "") : "", problem: w ? null : "model picker has no ckpt_name" };
}

// the EmptyLatentImage boxes that feed the Make-the-picture KSampler's latent_image
function sizeBoxes() {
  const g = app.graph; if (!g) return [];
  const out = [];
  for (const k of g._nodes || []) {
    if (k.comfyClass !== "KSampler" || !/Make the picture/i.test(String(k.title || "")) || k.mode === 4 || k.mode === 2) continue;
    const inp = (k.inputs || []).find((i) => i.name === "latent_image");
    const link = inp?.link != null ? (g.links?.get?.(inp.link) || g.links?.[inp.link]) : null;
    const from = link ? g.getNodeById(link.origin_id) : null;
    if (from && from.comfyClass === "EmptyLatentImage" && !out.includes(from)) out.push(from);
  }
  return out;
}
const dial = (node, name) => (node.widgets || []).find((w) => w.name === name);
const isWired = (node, name) => (node.inputs || []).some((i) => i.name === name && i.link != null);

const cache = new Map();                                  // model -> its entry from the server
async function entry(model, fresh = false) {
  if (!fresh && cache.has(model)) return cache.get(model);
  let d; try { d = await jget(`/freedom/canvas/entry?ckpt=${encodeURIComponent(model)}`); } catch (e) { d = { ok: false, error: String(e) }; }
  if (d && d.ok) cache.set(model, d);
  return d;
}

function css() {
  if (document.getElementById("freedom-canvas-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-canvas-css";
  s.textContent = `
    .fcs { font: 13px/1.5 sans-serif; color: #ccc; padding: 6px 8px; margin: 0 4px;
           border: 1px solid #555; border-radius: 4px; background: #1c1c1c; box-sizing: border-box; }
    .fcs .t { font-weight: bold; color: #cde3ff; margin-bottom: 4px; overflow-wrap: anywhere; }
    .fcs select { background: #111; color: #eee; border: 1px solid #666; border-radius: 3px; font: 13px sans-serif;
                  padding: 2px 4px; width: 100%; box-sizing: border-box; }
    /* the sentences scroll inside five lines, so a long explanation never stretches 8b past its frame and the box
       keeps one height whichever size is picked */
    .fcs .where { margin-top: 4px; color: #aaa; overflow-wrap: anywhere; height: 7.5em; overflow-y: auto; }
    .fcs .btns { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 6px; }
    .fcs button { font: 12px sans-serif; padding: 2px 8px; background: #333; color: #eee;
                  border: 1px solid #666; border-radius: 3px; cursor: pointer; }
    .fcs button:hover { background: #444; }
    .fcs .msg { min-height: 14px; color: #9cc4ff; overflow-wrap: anywhere; max-height: 4.5em; overflow-y: auto; }
    .fcs .msg.err { color: #f99; }
    .fcs .blink { animation: fcsblink 0.33s ease-in-out 3; }
    @keyframes fcsblink { 50% { outline: 3px solid #ffd479; background: #3a3215; } }`;
  document.head.appendChild(s);
}

class Panel {
  constructor(node) {
    this.node = node; this.key = null; this.data = null; this.pickedBy = null;
    this.el = document.createElement("div");
    this.el.className = "fcs";
    this.el.innerHTML = `
      <div class="t"></div>
      <select class="list" title="Pick a size: its width and height go into this box"></select>
      <div class="btns">
        <button class="mkdef" title="The size now in this box becomes the loaded model's default/preferred/commonly used size; Load checkpoint/model puts it in from now on"></button>
        <button class="add" title="The size now in this box becomes a new choice in the loaded model's menu"></button>
      </div>
      <div class="where"></div>
      <div class="msg"></div>`;
    this.q = (s) => this.el.querySelector(s);
    this.q(".list").addEventListener("change", () => this.pick());
    this.q(".mkdef").addEventListener("click", () => this.change("default"));
    this.q(".add").addEventListener("click", () => this.change("add"));
  }
  blink(sel) { const e = this.q(sel); if (!e) return; e.classList.remove("blink"); void e.offsetWidth; e.classList.add("blink"); }
  say(t, err = false) { const m = this.q(".msg"); m.textContent = t || ""; m.classList.toggle("err", !!err); }
  now() { const w = dial(this.node, "width"), h = dial(this.node, "height"); return w && h ? [w.value, h.value] : null; }
  // puts a size into the box's own width and height (wired or missing ones are refused, not forced)
  apply(w, h) {
    const bad = ["width", "height"].filter((k) => !dial(this.node, k) || isWired(this.node, k));
    if (bad.length) return { ok: false, problem: `${stepLabel(this.node)}'s ${bad.join(" and ")} cannot be set here (missing or wired)` };
    for (const [k, v] of [["width", w], ["height", h]]) {
      const d = dial(this.node, k);
      if (d.value !== v) { d.value = v; try { d.callback?.(v); } catch (e) { /* no callback is fine */ } }
    }
    this.node.setDirtyCanvas?.(true, true);
    return { ok: true };
  }
  options() {
    const sel = this.q(".list"), cur = this.now();
    sel.innerHTML = "";
    const sizes = this.data?.sizes || [];
    const match = cur ? sizes.findIndex((s) => s.w === cur[0] && s.h === cur[1]) : -1;
    if (match < 0) {
      const o = document.createElement("option"); o.value = "";
      o.textContent = cur ? `${sizeText(cur[0], cur[1])} - now in this box (not one of this model's sizes)` : "(no size)";
      sel.append(o);
    }
    sizes.forEach((s, i) => {
      const o = document.createElement("option"); o.value = String(i);
      o.textContent = sizeText(s.w, s.h) + (!s.default ? "" : this.data?.substitute
        ? " - ComfyUI's default, standing in (this model's own size is not known)" : ` - ${DEFAULT_WORDS}`);
      sel.append(o);
    });
    sel.value = match < 0 ? "" : String(match);
    const s = sizes[match];
    // the size's own sentences, then where this model's sizes were looked up (user, 2026-11-10: "If there is data,
    // it's supposed to go somewhere!" - canvas_sizes "sources" was saved but never shown)
    const src = String(this.data?.sources || "").trim();
    this.q(".where").textContent = s ? s.where.join(" ") + (src ? ` Where this came from: ${src}.` : "") : "";
    const now = cur ? sizeText(cur[0], cur[1]) : "this size";
    this.q(".mkdef").textContent = `Make ${now} the default`;
    this.q(".add").textContent = `Add ${now} to the menu`;
  }
  // the two buttons (user, 2026-11-08, Q132 = 1): save the size now in this box for the loaded model
  async change(action) {
    const model = this.model, cur = this.now();
    if (!model) { this.say("No model is loaded in STEP 1c, so there is no model to save a size for.", true); return this.blink(".list"); }
    if (!cur) { this.say(`${stepLabel(this.node)} has no width and height to save.`, true); return this.blink(".list"); }
    const wired = ["width", "height"].filter((k) => isWired(this.node, k));
    if (wired.length) { this.say(`${stepLabel(this.node)}'s ${wired.join(" and ")} come${wired.length === 1 ? "s" : ""} from a wire, so the size in this box is not the one used - nothing saved.`, true); return this.blink(".list"); }
    const size = sizeText(cur[0], cur[1]), name = short(model);
    const has = (this.data?.sizes || []).find((s) => s.w === cur[0] && s.h === cur[1]);
    if (action === "default" && has?.default && !this.data?.substitute) { this.say(`${size} is already ${name}'s ${DEFAULT_WORDS} size.`); return this.blink(".list"); }
    if (action === "add" && has) { this.say(`${size} is already in ${name}'s menu.`); return this.blink(".list"); }
    let r; try { r = await jpost("/freedom/canvas/change", { ckpt: model, action, w: cur[0], h: cur[1] }); } catch (e) { r = { ok: false, error: String(e) }; }
    if (!r || !r.ok) { this.say("Not saved: " + (r?.error || "no answer from ComfyUI") + ".", true); return this.blink(".list"); }
    if (!r.changed) { this.say(r.why + "."); return this.blink(".list"); }
    await entry(model, true);                              // the fresh list first, then the watcher looks again
    window.__freedomCanvas.saves++;
    if (this.model !== model) return;
    this.key = null; await this.follow();
    this.say(action === "default"
      ? `Saved: ${size} is now ${name}'s ${DEFAULT_WORDS} size. Load checkpoint/model puts it in from now on; the old default stays in the menu.`
      : `Saved: ${size} is now in ${name}'s menu.`);
    this.blink(".list");
  }
  pick() {
    const s = (this.data?.sizes || [])[Number(this.q(".list").value)];
    if (!s) return this.options();
    const r = this.apply(s.w, s.h);
    if (!r.ok) { this.say(r.problem + ".", true); return this.options(); }
    this.pickedBy = { how: "menu", model: this.model, w: s.w, h: s.h };
    this.say(`Picked ${sizeText(s.w, s.h)}${s.default ? ` - ${short(this.model)}'s ${DEFAULT_WORDS} size` : ""}.`);
    this.options();
  }
  // the menu follows the model loaded in STEP 1c and the box's own width and height
  async follow() {
    const m = loadedModel(), cur = this.now();
    const key = (m.problem ? "!" + m.problem : m.name) + "|" + (cur ? cur.join("x") : "");
    if (key === this.key) return;
    this.key = key;
    // a width or height changed by hand after Load or the menu: the size is now the person's own
    if (this.pickedBy && cur && (cur[0] !== this.pickedBy.w || cur[1] !== this.pickedBy.h)) this.pickedBy = { how: "hand", model: this.model };
    const changed = this.model !== (m.problem ? "" : m.name);
    this.model = m.problem ? "" : m.name;
    if (changed) this.say("");
    this.q(".t").textContent = `${stepLabel(this.node)} picture sizes for ` + (m.problem ? "(no model)" : short(m.name));
    if (m.problem) { this.data = null; this.options(); return this.say(m.problem + ".", true); }
    const d = await entry(m.name);
    if (this.model !== m.name) return;
    if (!d || !d.ok) {
      this.data = null; this.options();
      setTimeout(() => { if (this.key === key) this.key = null; }, 5000);   // ask again in 5 seconds
      this.readFailed = true;
      return this.say("Could not read this model's sizes" + (d?.error ? ": " + d.error : "") + ".", true);
    }
    this.data = d;
    this.options();
    if (this.readFailed) { this.readFailed = false; this.say(""); }          // it answers again: the old error goes
    if (!d.exists) this.say(`No picture sizes saved for ${short(m.name)}. Add checkpoint/model finds them (press it and pick this model's file; it only adds what is missing).`, true);
  }
}

// For Load checkpoint/model (checkpoint_picker.js) and the STEP 7e WATCHER (checkpoint_prefix.js). Never guesses:
// no box or two boxes, or no sizes saved for the model, come back as the problem.
window.__freedomCanvas = {
  DEFAULT_WORDS,
  lastLoad: null,                                         // {model, result} of the last Load checkpoint/model press
  saves: 0,                                               // how many times 8b's buttons saved (the watcher looks again)
  async loadDefault(modelName) {
    const result = await this._loadDefault(modelName);
    this.lastLoad = { model: modelName, result };
    return result;
  },
  async _loadDefault(modelName) {
    const boxes = sizeBoxes();
    if (boxes.length !== 1) return { ok: false, problem: boxes.length ? "more than one picture-size box - not guessing" : "no picture-size box (EmptyLatentImage) feeds the Make-the-picture box" };
    const p = boxes[0].__fcs;
    if (!p) return { ok: false, problem: "the picture-size menu is not ready yet" };
    const d = await entry(modelName, true);
    if (!d || !d.ok) return { ok: false, problem: "could not read the saved sizes" + (d?.error ? " (" + d.error + ")" : "") };
    const s = (d.sizes || []).find((x) => x.default);
    if (!d.exists) return { ok: false, problem: `no picture sizes saved for ${short(modelName)}` };
    if (!s) return { ok: false, problem: `no default size is set for ${short(modelName)} - pick a size in ${stepLabel(boxes[0])} and press its "Make ... the default" button` };
    const r = p.apply(s.w, s.h);
    if (!r.ok) return r;
    p.pickedBy = { how: "load", model: modelName, w: s.w, h: s.h };
    p.key = null; await p.follow();
    p.say(d.substitute
      ? `Load put in ComfyUI's own default size, ${sizeText(s.w, s.h)}: ${short(modelName)}'s own size could not be determined.`
      : `Load put in ${short(modelName)}'s ${DEFAULT_WORDS} size, ${sizeText(s.w, s.h)}.`);
    return { ok: true, w: s.w, h: s.h, label: stepLabel(boxes[0]), substitute: !!d.substitute };
  },
  // what the watcher reads: the box, its size now, the model's saved sizes, and what put the size there
  async check(modelName) {
    const boxes = sizeBoxes();
    if (boxes.length !== 1) return { problem: boxes.length ? "more than one picture-size box - not guessing" : "no picture-size box (EmptyLatentImage) feeds the Make-the-picture box" };
    const p = boxes[0].__fcs;
    if (!p) return { wait: true };
    const d = await entry(modelName);
    if (!d || !d.ok) return { problem: "could not read the saved sizes" + (d?.error ? " (" + d.error + ")" : "") };
    return { label: stepLabel(boxes[0]), now: p.now(), exists: !!d.exists, sizes: d.sizes || [], substitute: !!d.substitute,
             def: (d.sizes || []).find((x) => x.default) || null, pickedBy: p.pickedBy,
             lastLoad: this.lastLoad && this.lastLoad.model === modelName ? this.lastLoad.result : null };
  },
  stamp() {
    const b = sizeBoxes(); const p = b.length === 1 ? b[0].__fcs : null;
    // p.data: whether the menu could read the sizes - when a failed read recovers, the watcher looks again
    return JSON.stringify([b.length, p ? p.now() : null, p ? p.pickedBy : null, this.lastLoad, this.saves, p ? !!p.data : null]);
  },
};

app.registerExtension({
  name: "freedom.canvas_presets",
  async setup() {
    css();
    setInterval(() => {
      for (const n of sizeBoxes()) {
        if (!n.__fcs) {
          const p = new Panel(n); n.__fcs = p;
          const w = n.addDOMWidget(PANEL, "FREEDOM_CANVAS_PRESETS", p.el, { serialize: false, hideOnZoom: false, getMinHeight: () => 140 });
          w.serialize = false;
          n.widgets.splice(n.widgets.indexOf(w), 1);
          n.widgets.unshift(w);                              // the menu at the top of the box
        }
        n.__fcs.follow();
      }
    }, 700);
  },
});
