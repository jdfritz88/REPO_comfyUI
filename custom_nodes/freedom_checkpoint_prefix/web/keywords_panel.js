// web/keywords_panel.js
//
// STEP 7c "Poses and Positions" and STEP 7d "Other words" (user, 2026-10-08).
//   - Two nodes of their own (FreedomKeywordsPoses / FreedomKeywordsOther, screen only - never run by the server),
//     right after 7b Hints. They show the words the LOADED model (STEP 1c's ckpt_name) learned:
//       7c: the developer's full pose and position list, grouped by position, with how often the model saw each;
//       7d: the most-used words for the other kinds (expressions, body, camera and framing, light).
//   - Read-only chart (one row per line, "label | text"; a line without "|" spans the row). Locked until EDIT;
//     SAVE keeps it for the loaded model (user/default/checkpoint_keywords/<model>.json, routes in __init__.py).
//     Nothing saves by itself. Buttons are never disabled: a refused click says why and blinks the box.
//   - The STEP 7e WATCHER line checks that both nodes show the loaded model (window.__freedomKeywords.check()).
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const LOADERS = ["CheckpointLoaderSimple", "CheckpointLoader", "CheckpointLoaderNF4",
                 "ImageOnlyCheckpointLoader", "unCLIPCheckpointLoader"];
const NODES = {
  // Since 2026-11-10 (user, Q141 = 2, for all models): the expression and body words are in 7c with the poses, and 7d
  // keeps camera and framing, and light (7c / 7d renamed 2026-11-09 to "... for actions and poses" / "... for camera,
  // framing, lighting, scene").
  FreedomKeywordsPoses: { part: "poses", title: "ACTIONS AND POSES - poses and positions, then expressions and body", bodyPx: 520 },
  FreedomKeywordsOther: { part: "other", title: "CAMERA, FRAMING AND LIGHT", bodyPx: 340 },
};
const short = (n) => String(n || "").replace(/\.safetensors$/i, "");

function loadedModel() {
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

function css() {
  if (document.getElementById("freedom-keywords-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-keywords-css";
  s.textContent = `
    .fkw { font: 13px/1.4 sans-serif; color: #ccc; padding: 6px 8px; margin: 0 4px; box-sizing: border-box;
           border: 1px solid #3a5a6b; border-radius: 4px; background: #161c1f; display: flex; flex-direction: column; gap: 5px; }
    .fkw .t { font-weight: bold; color: #a8d6e8; }
    .fkw .src { color: #8fb3c4; font-size: 12px; white-space: pre-wrap; overflow-wrap: anywhere; max-height: 4.5em; overflow-y: auto; }
    .fkw .body { overflow-y: auto; }
    .fkw table { width: 100%; border-collapse: collapse; table-layout: fixed; }
    .fkw th, .fkw td { border: 1px solid #2a3d4a; padding: 2px 6px; vertical-align: top; text-align: left;
                       white-space: pre-wrap; overflow-wrap: anywhere; }
    .fkw th { width: 62%; color: #e6eef2; font-weight: normal; background: #1a2328; }
    .fkw td { color: #a8c8d8; }
    .fkw td.full { background: #23343d; color: #cfe8f3; font-weight: bold; }
    .fkw textarea { width: 100%; height: 100%; box-sizing: border-box; resize: none;
                    font: 12px/1.4 monospace; background: #111; color: #eee; border: 1px solid #4a86c8; }
    .fkw .row { display: flex; gap: 6px; }
    .fkw button { font: 12px sans-serif; padding: 2px 10px; background: #333; color: #eee;
                  border: 1px solid #666; border-radius: 3px; cursor: pointer; }
    .fkw button:hover { background: #444; }
    .fkw button.on { background: #2b5f9e; border-color: #4a86c8; }
    .fkw .msg { color: #9cc4ff; font-size: 12px; min-height: 1.4em; }
    .fkw .msg.err { color: #f99; }
    .fkw .blink { animation: fkwblink 0.35s ease-in-out 3; }
    @keyframes fkwblink { 50% { outline: 2px solid #f0c060; background: #4a3a10; } }`;
  document.head.appendChild(s);
}

// "label | text" lines -> rows; other lines -> full-width group headings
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

class Keywords {
  constructor(node, spec) {
    this.node = node; this.spec = spec; this.model = null; this.shown = null; this.editing = false; this.text = "";
    this.el = document.createElement("div");
    this.el.className = "fkw";
    this.el.innerHTML = `
      <div class="t">${spec.title} - for -</div>
      <div class="src"></div>
      <div class="body" style="height:${spec.bodyPx}px"></div>
      <div class="row"><button class="edit">EDIT</button><button class="save">SAVE</button></div>
      <div class="msg"></div>`;
    this.q = (s) => this.el.querySelector(s);
    this.q(".edit").onclick = () => this.edit();
    this.q(".save").onclick = () => this.save();
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) this.el.addEventListener(ev, (e) => e.stopPropagation());
  }
  say(t, err) { const m = this.q(".msg"); m.textContent = t || ""; m.classList.toggle("err", !!err); }
  blink() { const b = this.q(".body"); b.classList.remove("blink"); void b.offsetWidth; b.classList.add("blink"); }
  show(text) { this.text = text; const b = this.q(".body"); b.innerHTML = ""; b.append(chart(text)); }
  async follow() {
    const m = loadedModel();
    const key = m.problem ? "!" + m.problem : m.name;
    if (key === this.model) return;
    this.model = key;
    const label = m.problem ? "(no model)" : short(m.name);
    this.q(".t").textContent = `${this.spec.title} - for ${label}`;
    if (this.editing) { this.say(`Switched to ${label} while editing - SAVE now keeps this for ${label}.`, true); return; }
    if (m.problem) { this.show(""); this.q(".src").textContent = ""; this.shown = null; return this.say(m.problem, true); }
    let d;
    try { d = await jget(`/freedom/ckptkeywords/entry?ckpt=${encodeURIComponent(m.name)}&part=${this.spec.part}`); } catch (e) { d = null; }
    if (this.model !== key) return;                       // switched again meanwhile
    if (!d || !d.ok) { this.show(""); this.shown = null; return this.say("Could not read the words" + (d?.error ? ": " + d.error : ""), true); }
    this.show(d.text || "");
    this.q(".src").textContent = d.sources ? "Where these words come from: " + d.sources : "";
    this.shown = { model: m.name, exists: !!d.exists };
    this.say(d.exists ? "" : `No words saved for ${label} yet - press EDIT, then SAVE.`, false);
  }
  edit() {
    const m = loadedModel();
    if (m.problem) { this.say("Can't edit: " + m.problem, true); return this.blink(); }
    if (this.editing) return this.say(`Already editing - press SAVE to keep it for ${short(m.name)}.`);
    this.editing = true;
    const ta = document.createElement("textarea"); ta.value = this.text;
    ta.title = 'One row per line. "word | how often" makes two columns; a line without "|" is a group heading.';
    const b = this.q(".body"); b.innerHTML = ""; b.append(ta); ta.focus();
    this.q(".edit").classList.add("on");
    this.say(`Editing the words for ${short(m.name)}. Press SAVE to keep it.`);
  }
  async save() {
    if (!this.editing) { this.say("Nothing to save - press EDIT first.", true); return this.blink(); }
    const m = loadedModel();
    if (m.problem) { this.say("Can't save: " + m.problem, true); return this.blink(); }
    const text = this.q(".body textarea")?.value ?? "";
    let d;
    try { d = await jpost("/freedom/ckptkeywords/save", { ckpt: m.name, part: this.spec.part, text }); } catch (e) { d = null; }
    if (!d || !d.ok) { this.say("Not saved: " + (d?.error || "ComfyUI gave no proper answer"), true); return this.blink(); }
    this.editing = false; this.q(".edit").classList.remove("on"); this.model = m.name;
    this.show(d.text || ""); this.shown = { model: m.name, exists: true };
    this.say(`Saved the words for ${short(m.name)}.`);
  }
}

// For the STEP 7e WATCHER line: { text, err } or null when the workflow has neither node.
function check() {
  const nodes = (app.graph?._nodes || []).filter((n) => NODES[n.comfyClass] && n.mode !== 4 && n.mode !== 2);
  if (!nodes.length) return null;
  const m = loadedModel();
  if (m.problem) return { text: "7c/7d: PROBLEM - " + m.problem + ".", err: true };
  const bad = [], none = [];
  for (const n of nodes) {
    const k = n.__fkw;
    const label = n.comfyClass === "FreedomKeywordsPoses" ? "7c" : "7d";
    if (!k || !k.shown || k.shown.model !== m.name) bad.push(label);
    else if (!k.shown.exists) none.push(label);
  }
  if (bad.length) return { text: `7c/7d: PROBLEM - ${bad.join(" and ")} not showing ${short(m.name)}'s words yet.`, err: true };
  return { text: `7c/7d: show ${short(m.name)}'s words${none.length ? " (none saved yet for " + none.join(", ") + ")" : ""}. Checked.`, err: false };
}
window.__freedomKeywords = { check };

app.registerExtension({
  name: "freedom.keywords_panel",
  async setup() {
    css();
    setInterval(() => {
      for (const n of app.graph?._nodes || []) {
        const spec = NODES[n.comfyClass];
        if (!spec) continue;
        if (!n.__fkw) {
          const k = new Keywords(n, spec); n.__fkw = k;
          const w = n.addDOMWidget(`freedom_keywords_${spec.part}`, "div", k.el,
            { serialize: false, hideOnZoom: false, getMinHeight: () => k.el.offsetHeight + 8 });
          w.serialize = false;
        }
        n.__fkw.follow();
      }
    }, 700);
  },
});
