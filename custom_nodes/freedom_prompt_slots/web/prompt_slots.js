// =============================================================================
// FREEDOM SYSTEM - Prompt Slots and Phrase Slots (screen side)
//
// Draws, wherever ComfyUI's own page is open - this PC, or a phone at the plain
// address (NOT the CueForge mobile app at /mobile, which loads no custom node
// JavaScript at all):
//   - the buttons under the PROMPT SLOTS node   (Load, Save overwrite, Save as,
//     Create new, Save phrase, Delete)
//   - the buttons under the PHRASE SLOTS node   (Copy phrase, Save phrase, Delete)
//   - a single "Save phrase" button under your STEP 7 prompt box
//
// WHAT IS A WIDGET AND WHAT IS A BUTTON, AND WHY IT MATTERS
// --------------------------------------------------------
// The dial, the name and the two read-only windows are REAL widgets, declared in
// nodes.py. Real widgets travel with the workflow and are drawn by every client,
// including the CueForge mobile app - its number field is literally a minus
// button, the value, and a plus button. The buttons below are page elements, so
// they exist only where this file is loaded. That is why nothing the shelves need
// to REMEMBER is ever stored in a button.
//
// FINDING YOUR PROMPT BOX
// -----------------------
// Never by node id. Ids were handed out in the order the nodes were created and
// do not match the STEP numbers on screen - the box labelled STEP 7 is id 4. We
// follow the wire instead: your prompt box is whatever feeds `string_b` on the
// StringConcatenate that glues her trigger word onto the front of your text. So
// renaming, renumbering or moving nodes cannot break this.
//
// REMEMBERING WHAT YOU HIGHLIGHTED
// --------------------------------
// The Save phrase buttons do not read the highlight at the moment you click,
// because clicking a button can take the highlight away first. Every text box we
// care about gets a listener that remembers the last stretch of words you
// highlighted in it. The button saves that.
// =============================================================================
import { app } from "../../scripts/app.js";

// Every box font one bigger (user, 2026-09-30). This Chrome profile has a MINIMUM
// FONT SIZE of 18 px (measured: anything asked for below 18 shows at 18), so every
// box text - ComfyUI's own fields, menus, labels, notes, and our own panels - was
// showing at 18. One bigger is therefore 19 for all of it. (Our panels' own sizes
// were also raised by 1, which only shows if that Chrome minimum is ever lowered.)
// !important because some of our panels set their size inline.
(() => {
  if (document.getElementById("freedom-fonts-plus-one")) return;
  const s = document.createElement("style");
  s.id = "freedom-fonts-plus-one";
  s.textContent =
    `.lg-node .lg-node-widgets, .lg-node .lg-node-widgets * { font-size: 19px !important; }\n` +
    `.lg-node .comfy-markdown-content, .lg-node .comfy-markdown-content * { font-size: 19px !important; }`;
  document.head.appendChild(s);
})();

// Two-choice switches (e.g. auto_save "off | on - keep every picture", "face OFF |
// face ON"): the chosen side is always green, the other side gray (user, 2026-09-30).
// ComfyUI draws them as a role=group with one button per choice; the chosen one
// carries data-state="on".
(() => {
  if (document.getElementById("freedom-toggle-colors")) return;
  const s = document.createElement("style");
  s.id = "freedom-toggle-colors";
  s.textContent =
    `.lg-node [role=group] > button[data-state="on"] { background: #2e8b3e !important; color: #fff !important; }\n` +
    // inactive lettering: a mid gray, darker than before but apart from the button gray (user, 2026-10-01: #c8c8c8 -> #e2e2e2 too bright -> #a0a0a0)
    `.lg-node [role=group] > button[data-state="off"] { background: #55575c !important; color: #a0a0a0 !important; }\n` +
    `.lg-node [role=group] > button[data-state="off"]:hover { background: #6a6c72 !important; }`;
  document.head.appendChild(s);
})();

const PROMPT_NODE = "FreedomPromptSlots";
const PHRASE_NODE = "FreedomPhraseSlots";
const PARTS_NODE = "FreedomPromptParts";
// STEP 7 split (user, 2026-09-30): each prompt box is its own node, and the
// FINAL COMBINED PROMPT is a read-only node filled by green buttons.
const SCENE_NODE = "FreedomScenePrompt";          // STEP 7f Camera, framing, lighting, scene ("Scene Prompt" until 2026-11-09)
const ACTIONS_NODE = "FreedomActionsPrompt";      // STEP 7g Actions and poses (user, 2026-11-09: "clone 7f")
const PHYSICAL_NODE = "FreedomPhysicalPrompt";
const FINAL_NODE = "FreedomFinalPrompt";
const NEGATIVE_NODE = "FreedomNegativePrompt";   // STEP 7j Don't-want Prompt (was STEP 8b, user 2026-10-03; 7h until 2026-10-30, 7i until 2026-11-09)
const NEG_SIGNAL_NODE = "FreedomCheckpointNegativeSignal";   // STEP 7i Negative Summary Signal (user, 2026-10-30; 7h until 2026-11-09)
const PM_MARKER = "[Portrait Master's words - written at Run]";   // same as nodes.py
// Renamed 2026-11-09 (user, item 14: "7f becomes STEP 7f - Camera, framing, lighting, scene"); its actions and
// poses moved to their own box, 7g (items 13 and 15). The kind stays "scene", so its saved prompts stay where they are.
const SCENE_SPEC = { kind: "scene", slot: "scene_slot", name: "scene_name",
  saved: "scene_saved", box: "scene",
  title: "CAMERA, FRAMING, LIGHTING, SCENE - the kind of shot, the camera angle, the framing, the light, the place",
  boxLabel: "the camera, framing, lighting, scene box", finalKey: "scene", phrase: false,
  shelfTitle: "Camera, framing, lighting, scene Shelf - the shot, the angle, the framing, the light, the place",
  boxTitle: "Camera, framing, lighting, scene", boxGapPx: 36 };   // two line spaces above the typing field (user, 2026-09-30)
// STEP 7g Actions and poses (user, 2026-11-09): a clone of 7f with its own shelf (Q140 = 2, its list started as a
// copy of the Scene prompts saved that day) and its own spot in the FINAL COMBINED PROMPT.
const ACTIONS_SPEC = { kind: "actions", slot: "actions_slot", name: "actions_name",
  saved: "actions_saved", box: "actions",
  title: "ACTIONS AND POSES - what the people are doing: the pose, the position, the gestures, the movement",
  boxLabel: "the actions and poses box", finalKey: "actions", phrase: false, split: true,
  shelfTitle: "Actions and poses Shelf - the pose, the position, the gestures, the movement",
  boxTitle: "Actions and poses", boxGapPx: 36 };
const PHYSICAL_SPEC = { kind: "physical", slot: "physical_slot", name: "physical_name",
  saved: "physical_saved", box: "physical",
  title: "PHYSICAL DESCRIPTION - how she looks (body, face, hair, skin, clothing)",
  boxLabel: "the physical box", finalKey: "physical", phrase: false,
  shelfTitle: "Physical Shelf - how she looks (body, face, hair, skin, clothing)",
  boxTitle: "Physical Description Prompt", boxGapPx: 36 };   // same as Scene (user, 2026-09-30)
// STEP 7f (user, 2026-10-03): "the same button package and style as 7e", and (answer 4) "the same
// button package as 7d and 7e" - so it has the green button too: it puts the box's text into the
// final box 7g as its own DON'T WANT section, and Run sends that section as the don't-want prompt.
const NEGATIVE_SPEC = { kind: "negative", slot: "negative_slot", name: "negative_name",
  saved: "negative_saved", box: "negative",
  title: "DON'T WANT - what the picture must not have",
  boxLabel: "the don't-want box", finalKey: "negative", split: true, phrase: false,
  shelfTitle: "Don't-want Shelf - what the picture must not have",
  boxTitle: "Don't-want Prompt", boxGapPx: 36 };
SCENE_SPEC.split = true;
PHYSICAL_SPEC.split = true;
// Each STEP 7 shelf (7f, 7g, 7i) shows only the presets of the family of the model picked in STEP 1c
// (user, 2026-11-07, Q118 = 3; replaces "every preset shows for every model", 2026-10-03). The Physical
// shelf also shows only the presets of the face mode picked in STEP 2a (user, 2026-10-03).
PHYSICAL_SPEC.filterFace = true;

// --------------------------------------------------------------------------- //
// Preset names in STEP 7 (user, 2026-11-07, Q118 = 3, Q120 = 2; was [rf or tf]_[model]_ since 2026-10-03):
//   [rf or tf]_[family]_family_[the name you type]      e.g. rf_Illustrious_family_doggystyle
//   rf_ = random face, tf_ = trained face - taken from what is picked in STEP 2a (the same
//   switch the STEP 11 presets use). The family is the one of the model in STEP 1c: plainSDXL,
//   Pony or Illustrious (NoobAI models count as Illustrious), from the LoRA check's look-up.
// A preset without a family in its name keeps it until you press Save (overwrite) on it;
// then a box asks you to pick random/trained face and the family, and it gets the new name.
// --------------------------------------------------------------------------- //
const FACE_STYLE = /^(rf|tf)_/;
const FAMILY_STYLE = /^(rf|tf)_(plainSDXL|Pony|Illustrious|Qwen)_family_/;
const NEW_STYLE = FAMILY_STYLE;
const FAMILY_WORD = { sdxl: "plainSDXL", pony: "Pony", illustrious: "Illustrious", qwen: "Qwen" };
const FAMILY_WORDS = ["plainSDXL", "Pony", "Illustrious", "Qwen"];
function faceSwitchPrefix() {
  const src = (app.graph?._nodes || []).find((n) => n.comfyClass === "FreedomFaceSource" && n.mode !== 4 && n.mode !== 2);
  const mode = String((src?.widgets || []).find((w) => w.name === "mode")?.value || "");
  return mode === "trained_face" ? "tf_" : mode === "random_face" ? "rf_" : "";
}
const shortModel = (v) => String(v || "").replace(/\.safetensors$/i, "").split(/[\\/]/).pop();
function stepOneModelFull() {
  const loaders = (app.graph?._nodes || []).filter((n) => n.comfyClass === "CheckpointLoaderSimple" && n.mode !== 4 && n.mode !== 2);
  if (loaders.length !== 1) return "";
  return String((loaders[0].widgets || []).find((w) => w.name === "ckpt_name")?.value || "");
}
// The family of the model in STEP 1c, asked from the LoRA check (/freedom/lorastack/list, the same
// look-up the LoRA bank uses). "" while it is not known (checking, failed, another family).
// Asked again every 1.5 seconds while it is not known, and whenever the model changes.
const familyState = { model: null, word: "", code: "", asking: false };
async function askFamily() {
  const m = stepOneModelFull();
  if (familyState.asking) return;
  if (m === familyState.model && familyState.word) return;
  familyState.asking = true;
  try {
    let code = "";
    if (m) {
      const d = await getJson("/freedom/lorastack/list?checkpoint=" + encodeURIComponent(m));
      code = String(d?.family || "");
    }
    familyState.model = m; familyState.code = code; familyState.word = FAMILY_WORD[code] || "";
  } catch (e) { familyState.model = m; familyState.code = "error"; familyState.word = ""; }
  finally { familyState.asking = false; }
}
setInterval(askFamily, 1500);
function familyWord() { return familyState.model === stepOneModelFull() ? familyState.word : ""; }
function familyLabelNow() {
  const c = familyState.code;
  if (!stepOneModelFull()) return "no model is picked in STEP 1c";
  if (familyState.model !== stepOneModelFull() || c === "" || c === "checking") return "the family of the model in STEP 1c is still being looked up";
  if (c === "failed") return "the family look-up for the model in STEP 1c failed (it is tried again at the next check)";
  if (c === "error") return "ComfyUI did not answer the family look-up for the model in STEP 1c";
  return "the model in STEP 1c is not plainSDXL, Pony or Illustrious";
}
function presetFamily(entry) {
  const m = String(entry?.name || "").match(FAMILY_STYLE);
  return m ? m[2] : "";
}
function stepOneModelShort() {
  const loaders = (app.graph?._nodes || []).filter((n) => n.comfyClass === "CheckpointLoaderSimple" && n.mode !== 4 && n.mode !== 2);
  if (loaders.length !== 1) return "";
  return shortModel((loaders[0].widgets || []).find((w) => w.name === "ckpt_name")?.value);
}
// Which face mode a preset belongs to: its rf_ / tf_ name, or - for one saved before the naming
// rule - the user's rule for the physical presets (2026-10-03): her trained trigger word in the
// text makes it trained face, otherwise random face.
let trainedTriggers = [];
async function loadTriggers() {
  try {
    const d = await getJson("/freedom/faceshelf/list");
    trainedTriggers = [...new Set((d.cards || []).map((c) => String(c.trigger || "").trim().toLowerCase()).filter(Boolean))];
  } catch (e) { /* no face shelf answer: old presets count as random face */ }
}
function presetFace(entry) {
  const n = String(entry?.name || "");
  if (FACE_STYLE.test(n)) return n.slice(0, 3);
  const t = String(entry?.text || "").toLowerCase();
  return trainedTriggers.some((w) => t.includes(w)) ? "tf_" : "rf_";
}
function buildPresetName(prefix, family, typed) {
  let name = String(typed || "").trim();
  if (FACE_STYLE.test(name)) name = name.slice(3);              // a prefix typed by hand is not doubled
  for (const f of FAMILY_WORDS) {                               // nor a family typed by hand
    if (name.toLowerCase().startsWith(f.toLowerCase() + "_family_")) { name = name.slice(f.length + 8); break; }
  }
  return name ? prefix + family + "_family_" + name : "";
}

// STEP 7 in two boxes: each box has its own shelf (see nodes.py).
const PART_SPECS = [
  { kind: "physical", slot: "physical_slot", name: "physical_name",
    saved: "physical_saved", box: "physical",
    title: "PHYSICAL - how she looks (body, face, hair, skin, clothing)",
    boxLabel: "the physical box" },
  { kind: "scene", slot: "scene_slot", name: "scene_name",
    saved: "scene_saved", box: "everything_else",
    title: "EVERYTHING ELSE - pose, action, scene, camera, light, style",
    boxLabel: "the everything-else box" },
];

// --------------------------------------------------------------------------- //
// small helpers
// --------------------------------------------------------------------------- //
const el = (tag, props = {}, children = []) => {
  const e = Object.assign(document.createElement(tag), props);
  for (const c of children) e.append(c);
  return e;
};

const graphNodes = (type) => (app.graph?._nodes || []).filter((n) => n.type === type);
const widget = (node, name) => (node?.widgets || []).find((w) => w.name === name) || null;

// A multiline widget draws a real <textarea> on the page. Depending on the
// front-end version the widget hands us the textarea itself or a box containing
// it, so check both.
function textareaOf(w) {
  const root = w?.element || w?.inputEl || w?.domElement;
  if (!root) return null;
  if (root.tagName === "TEXTAREA" || root.tagName === "INPUT") return root;
  return root.querySelector("textarea, input") || null;
}

// The textarea does not always exist the instant the node does. Keep looking for
// a couple of seconds, then give up quietly.
function whenTextarea(w, fn) {
  const found = textareaOf(w);
  if (found) { fn(found); return; }
  let tries = 0;
  const timer = setInterval(() => {
    const ta = textareaOf(w);
    if (ta) { clearInterval(timer); fn(ta); }
    else if (++tries > 40) clearInterval(timer);
  }, 100);
}

async function getJson(route) {
  const r = await fetch(route);
  return await r.json();
}

async function postJson(route, body) {
  const r = await fetch(route, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body || {}),
  });
  return await r.json();
}

// Write a value into a real widget and make sure the page shows it.
function setWidget(node, name, value) {
  const w = widget(node, name);
  if (!w) return false;
  w.__freedomQuiet = true;
  w.value = value;
  const ta = textareaOf(w);
  if (ta) ta.value = value;
  try { w.callback?.(value); } catch (e) { /* a widget without a callback is fine */ }
  w.__freedomQuiet = false;
  node.setDirtyCanvas?.(true, true);
  return true;
}

const widgetValue = (node, name) => widget(node, name)?.value ?? "";

// Copy to the clipboard. The modern call only works on localhost or https; the
// older one works over plain http too, which is how the phone reaches this PC.
async function copyToClipboard(text) {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch (e) { /* fall through to the old way */ }
  const scratch = el("textarea", { value: text });
  scratch.style.cssText = "position:fixed;top:-1000px;left:-1000px;opacity:0;";
  document.body.append(scratch);
  scratch.focus();
  scratch.select();
  let ok = false;
  try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
  scratch.remove();
  return ok;
}

// --------------------------------------------------------------------------- //
// buttons that throw something away ask twice
// --------------------------------------------------------------------------- //
// Create new empties your prompt box; Delete takes a slot off the shelf. Neither
// should happen on one stray tap. The first press only changes the label on the
// button itself - no pop-up box, because a pop-up freezes the whole page until
// it is answered. Pressing any other button in the panel calms them down again.
function twoStep(button, calmLabel, armedLabel, warning, act, say) {
  let armed = false;
  const calm = () => { armed = false; button.textContent = calmLabel; };
  button.__calm = calm;
  button.onclick = async () => {
    if (!armed) { armed = true; button.textContent = armedLabel; say(warning); return; }
    calm();
    await act();
  };
  return calm;
}

// Put every two-click button in a panel back to its resting label.
function calmAll(root) {
  for (const b of root.querySelectorAll(".fpsl-btn")) b.__calm?.();
}

// --------------------------------------------------------------------------- //
// what you last highlighted, and where
// --------------------------------------------------------------------------- //
const lastSelection = { text: "", from: "" };

function rememberSelections(textarea, label) {
  if (textarea.__freedomWatched) return;
  textarea.__freedomWatched = true;
  const remember = () => {
    const picked = String(textarea.value || "")
      .substring(textarea.selectionStart, textarea.selectionEnd);
    if (picked && picked.trim()) {
      lastSelection.text = picked.trim();
      lastSelection.from = label;
    }
  };
  for (const ev of ["mouseup", "keyup", "select", "touchend"]) {
    textarea.addEventListener(ev, remember);
  }
}

// --------------------------------------------------------------------------- //
// the two shelves, held in memory so the dial feels instant
// --------------------------------------------------------------------------- //
const shelf = { prompts: [], phrases: [], parts: { physical: [], scene: [], actions: [] } };
const panels = [];                       // every panel refreshes when anything changes

async function reloadPrompts() {
  try { shelf.prompts = (await getJson("/freedom/promptslots/list")).prompts || []; }
  catch (e) { shelf.prompts = []; }
}

async function reloadPhrases() {
  try { shelf.phrases = (await getJson("/freedom/phrases/list")).phrases || []; }
  catch (e) { shelf.phrases = []; }
}

async function reloadParts() {
  // physical + scene (PART_SPECS) and, since 2026-10-03, the STEP 7f don't-want shelf
  for (const kind of [...PART_SPECS.map((s) => s.kind), ACTIONS_SPEC.kind, NEGATIVE_SPEC.kind]) {
    try { shelf.parts[kind] = (await getJson(`/freedom/partslots/${kind}/list`)).items || []; }
    catch (e) { shelf.parts[kind] = []; }
  }
}

function refreshAll() {
  for (const p of panels) { try { p.refresh(); } catch (e) { /* node gone */ } }
}

// --------------------------------------------------------------------------- //
// finding your STEP 7 prompt box by following the wire
// --------------------------------------------------------------------------- //
function promptBoxNode() {
  const graph = app.graph;
  if (!graph) return null;
  for (const node of graph._nodes || []) {
    if (node.type !== "StringConcatenate") continue;
    const slot = (node.inputs || []).findIndex((i) => i.name === "string_b");
    if (slot < 0) continue;
    let origin = null;
    try { origin = node.getInputNode?.(slot); } catch (e) { origin = null; }
    if (!origin) {
      const link = graph.links?.[node.inputs[slot].link];
      if (link) origin = graph.getNodeById?.(link.origin_id);
    }
    if (origin) return origin;
  }
  // Nothing wired yet - fall back to the only plain multiline text node there is.
  return (graph._nodes || []).find((n) => n.type === "PrimitiveStringMultiline") || null;
}

function promptBoxText() {
  const node = promptBoxNode();
  if (!node) return null;
  const w = widget(node, "value");
  if (!w) return null;
  const ta = textareaOf(w);
  return ta ? String(ta.value || "") : String(w.value || "");
}

function setPromptBoxText(text) {
  const node = promptBoxNode();
  if (!node) return false;
  return setWidget(node, "value", text);
}

// --------------------------------------------------------------------------- //
// styling
// --------------------------------------------------------------------------- //
const CSS = `
.fpsl-root{display:flex;flex-direction:column;gap:6px;
  font:12px/1.35 system-ui,Segoe UI,sans-serif;color:#ddd;background:#1c1c1c;
  border:1px solid #444;border-radius:6px;padding:8px}
.fpsl-row{display:flex;flex-wrap:wrap;gap:5px}
.fpsl-btn{background:#2b2b2b;color:#ddd;border:1px solid #555;border-radius:4px;
  padding:4px 9px;cursor:pointer;font-size:11.5px;white-space:nowrap}
.fpsl-btn:hover{background:#3a3a3a;border-color:#6a8cb8}
.fpsl-btn:disabled{opacity:.4;cursor:default}
.fpsl-btn.warn{border-color:#a66;color:#fbb}
.fpsl-ask{display:flex;flex-direction:column;gap:5px;border:1px solid #c66;background:#2a1c1c;
  border-radius:5px;padding:6px}
.fpsl-ask-text{color:#fbb;font-size:12px;font-weight:600}
.fpsl-where{color:#cde3ff;font-size:11px;font-weight:600;letter-spacing:.3px}
.fpsl-status{color:#9cc4ff;font-size:11px;min-height:13px}
.fpsl-status.bad{color:#f2a0a0}
.fpsl-shelf-title{flex:none;font:700 15px system-ui,sans-serif;color:#cde3ff;padding:2px 2px 4px;
  border-bottom:1px solid #444;letter-spacing:.3px}
.fpsl-text{flex:1;width:100%;box-sizing:border-box;min-height:40px;background:#111;color:#eee;
  border:1px solid #666;border-radius:3px;font:13px/1.4 sans-serif;padding:4px;resize:none}
.fpsl-text.ro{color:#bbb;background:#181818}
/* the prompt boxes you type in get a light green frame (user, 2026-09-30) */
.fpsl-text:not(.ro){border:2px solid #90ee90}
.fpsl-green{background:#1f7a33;color:#fff;border:1px solid #39b35a;border-radius:6px;
  padding:10px 14px;cursor:pointer;font-size:14px;font-weight:700;width:100%}
.fpsl-green:hover{background:#26933e}
.fpsl-blue{background:#2b5f9e;color:#fff;border:1px solid #4a86c8;border-radius:6px;
  padding:10px 14px;cursor:pointer;font-size:14px;font-weight:700;width:100%}
.fpsl-blue:hover{background:#3a74ba}
.ffinal-text{flex:1;background:#141414;border:1px solid #3a3a3a;border-radius:4px;padding:6px;
  color:#eee;font:13px/1.45 system-ui,sans-serif;white-space:pre-wrap;word-break:break-word;
  user-select:none;-webkit-user-select:none;cursor:default;outline:none}
.ffinal-text.empty{color:#777;font-style:italic}
.ffinal-watch{font-size:12px;font-weight:600}
.ffinal-watch.ok{color:#8fd19e}
.ffinal-watch.bad{color:#f0b060}
.ffinal-last{flex:1;width:100%;box-sizing:border-box;min-height:50px;background:#181818;color:#aaa;
  border:1px solid #555;border-radius:3px;font:13px sans-serif;padding:4px;resize:none}
`;

const ORDER_CSS = `
.ford-all{display:flex;align-items:center;gap:8px;margin:0;padding:6px 8px;background:#1d2a33;border:1px solid #4a86c8;
  border-bottom:none;border-radius:6px 6px 0 0;color:#ddd;font:13px/1.35 sans-serif;cursor:pointer}
.ford-all .ford-tick{width:18px;height:18px;margin:0;flex:none;cursor:pointer}
.ford-head{display:flex;flex-direction:column;gap:0;margin:0;padding:0}
.ford-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin:0}
.ford-btn{width:100%;text-align:left}
`;
function installCss() {
  if (document.getElementById("fpsl-css")) return;
  document.head.append(el("style", { id: "fpsl-css", textContent: CSS + ORDER_CSS }));
}

// --------------------------------------------------------------------------- //
// PROMPT SLOTS panel
// --------------------------------------------------------------------------- //
function buildPromptPanel(node) {
  const root = el("div", { className: "fpsl-root" });
  const where = el("div", { className: "fpsl-where" });
  const status = el("div", { className: "fpsl-status" });

  const btnLoad = el("button", { className: "fpsl-btn", textContent: "Load" });
  const btnSave = el("button", { className: "fpsl-btn", textContent: "Save (overwrite)" });
  const btnSaveAs = el("button", { className: "fpsl-btn", textContent: "Save as" });
  const btnNew = el("button", { className: "fpsl-btn warn", textContent: "Create new" });
  const btnDelete = el("button", { className: "fpsl-btn warn", textContent: "Delete" });
  const btnPhrase = el("button", { className: "fpsl-btn", textContent: "Save phrase" });
  const btnRename = el("button", { className: "fpsl-btn", textContent: "Rename" });

  root.append(where,
    el("div", { className: "fpsl-row" }, [btnLoad, btnSave, btnSaveAs, btnNew]),
    el("div", { className: "fpsl-row" }, [btnRename, btnPhrase, btnDelete]),
    status);

  // The canvas swallows clicks and scrolls unless we stop them here.
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) {
    root.addEventListener(ev, (e) => e.stopPropagation());
  }

  const say = (message, bad) => {
    status.textContent = message || "";
    status.className = "fpsl-status" + (bad ? " bad" : "");
  };

  const slotNow = () => Math.max(1, parseInt(widgetValue(node, "slot"), 10) || 1);

  const disarm = () => calmAll(root);

  function refresh() {
    const slot = slotNow();
    const entry = shelf.prompts[slot - 1];
    setWidget(node, "name", entry ? entry.name : "");
    setWidget(node, "saved_prompt", entry ? entry.positive : "");
    where.textContent = entry
      ? `slot ${slot} of ${shelf.prompts.length} saved`
      : (shelf.prompts.length
        ? `slot ${slot} is empty - ${shelf.prompts.length} saved, dial down to see them`
        : "nothing saved yet - type a name and press Save as");
    btnLoad.disabled = !entry;
    btnSave.disabled = !entry;
    btnRename.disabled = !entry;
    btnDelete.disabled = !entry;
  }

  const renamer = makeRenamer({
    button: btnRename, say,
    field: () => nativeField(node, "name"),
    current: () => shelf.prompts[slotNow() - 1]?.name || "",
    apply: async (newName) => {
      const slot = slotNow();
      setWidget(node, "name", newName);
      const result = await postJson("/freedom/promptslots/rename", { slot, name: newName });
      if (!result.ok) { say(result.error || "rename failed", true); refresh(); return; }
      shelf.prompts = result.prompts;
      refreshAll();
      say(`renamed "${result.old}" to "${shelf.prompts[slot - 1].name}" - its text is unchanged`);
    },
  });
  btnRename.onclick = () => { disarm(); renamer.click(); };

  btnLoad.onclick = () => {
    disarm();
    const entry = shelf.prompts[slotNow() - 1];
    if (!entry) { say("that slot is empty", true); return; }
    if (!setPromptBoxText(entry.positive)) { say("could not find your STEP 7 box", true); return; }
    say(`loaded "${entry.name}" into your STEP 7 box - edit it there`);
  };

  btnSave.onclick = async () => {
    disarm();
    const text = promptBoxText();
    if (text === null) { say("could not find your STEP 7 box", true); return; }
    const slot = slotNow();
    const result = await postJson("/freedom/promptslots/save", {
      slot, name: widgetValue(node, "name"), positive: text,
    });
    if (!result.ok) { say(result.error || "save failed", true); return; }
    shelf.prompts = result.prompts;
    refreshAll();
    say(`slot ${slot} written over with what is in your STEP 7 box`);
  };

  const saveAser = makeRenamer({
    button: btnSaveAs, say, armedLabel: "Save as new", allowEmpty: true, requireChange: false,
    field: () => nativeField(node, "name"),
    current: () => shelf.prompts[slotNow() - 1]?.name || "",
    apply: async (newName) => {
      const text = promptBoxText();
      if (text === null) { say("could not find your STEP 7 box", true); return; }
      setWidget(node, "name", newName);
      const result = await postJson("/freedom/promptslots/saveas", { name: newName, positive: text });
      if (!result.ok) { say(result.error || "save failed", true); refresh(); return; }
      shelf.prompts = result.prompts;
      setWidget(node, "slot", result.slot);
      refreshAll();
      say(`saved as "${newName}" in slot ${result.slot}`);
    },
  });
  btnSaveAs.onclick = () => { disarm(); saveAser.click(); };

  twoStep(btnNew, "Create new", "Clear the box - click again",
    "this empties your STEP 7 box. Click again to go ahead, or click anything else.",
    () => {
      setPromptBoxText("");
      const fresh = Math.min(shelf.prompts.length + 1, 99);
      setWidget(node, "slot", fresh);
      setWidget(node, "name", "");
      setWidget(node, "saved_prompt", "");
      refresh();
      say(`box emptied. You are on slot ${fresh}, which is free. Type your prompt, ` +
          "then a name here, then press Save as.");
    }, say);

  twoStep(btnDelete, "Delete", "Delete this one - click again",
    "this takes the prompt you are dialled to off the shelf for good. Click again " +
    "to go ahead, or click anything else.",
    async () => {
      const slot = slotNow();
      const result = await postJson("/freedom/promptslots/delete", { slot });
      if (!result.ok) { say(result.error || "could not delete that one", true); return; }
      shelf.prompts = result.prompts;
      // Everything after the deleted one moved up a slot, so stay in range.
      setWidget(node, "slot", Math.min(slot, Math.max(1, shelf.prompts.length)));
      refreshAll();
      say(`"${result.deleted}" is gone. ${shelf.prompts.length} left, and anything ` +
          "that was below it has moved up a slot.");
    }, say);

  btnPhrase.onclick = async () => {
    disarm();
    await savePhrase(say);
  };

  node.addDOMWidget("freedom_prompt_slots_buttons", "div", root,
    { serialize: false, hideOnZoom: false });

  // The window onto the shelf is a window, not a notepad - you read it here and
  // edit in the STEP 7 box. It still allows highlighting, which Save phrase needs.
  whenTextarea(widget(node, "saved_prompt"), (ta) => {
    ta.readOnly = true;
    ta.title = "Read-only. Press Load to edit this in your STEP 7 box.";
    rememberSelections(ta, "the saved-prompt window");
  });

  // Turning the dial re-reads the shelf entry under it.
  const dial = widget(node, "slot");
  if (dial) {
    const original = dial.callback;
    dial.callback = function (value) {
      const r = original ? original.apply(this, arguments) : undefined;
      if (!dial.__freedomQuiet) setTimeout(refresh, 0);
      return r;
    };
  }

  const panel = { node, refresh };
  panels.push(panel);
  return panel;
}

// --------------------------------------------------------------------------- //
// PHRASE SLOTS panel
// --------------------------------------------------------------------------- //
function buildPhrasePanel(node) {
  const root = el("div", { className: "fpsl-root" });
  const where = el("div", { className: "fpsl-where" });
  const status = el("div", { className: "fpsl-status" });

  const btnCopy = el("button", { className: "fpsl-btn", textContent: "Copy phrase" });
  const btnSave = el("button", { className: "fpsl-btn", textContent: "Save phrase" });
  const btnRename = el("button", { className: "fpsl-btn", textContent: "Rename" });
  const btnSaveAs = el("button", { className: "fpsl-btn", textContent: "Save as" });
  const btnDelete = el("button", { className: "fpsl-btn warn", textContent: "Delete" });

  root.append(where,
    el("div", { className: "fpsl-row" }, [btnCopy, btnSave, btnRename, btnSaveAs, btnDelete]),
    status);
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) {
    root.addEventListener(ev, (e) => e.stopPropagation());
  }

  const say = (message, bad) => {
    status.textContent = message || "";
    status.className = "fpsl-status" + (bad ? " bad" : "");
  };

  const slotNow = () => Math.max(1, parseInt(widgetValue(node, "slot"), 10) || 1);

  function refresh() {
    const slot = slotNow();
    const phrase = shelf.phrases[slot - 1];
    setWidget(node, "phrase", phrase || "");
    where.textContent = phrase
      ? `slot ${slot} of ${shelf.phrases.length} saved`
      : (shelf.phrases.length
        ? `slot ${slot} is empty - ${shelf.phrases.length} saved, dial down to see them`
        : "no phrases yet - highlight some words in STEP 7 and press Save phrase");
    btnCopy.disabled = !phrase;
    btnRename.disabled = !phrase;
    btnSaveAs.disabled = !phrase;
    btnDelete.disabled = !phrase;
  }

  // A phrase has no separate name - its words are its name. So Rename opens the
  // window above with the words selected and blinking (user, 2026-09-30); change
  // them, then Enter or "Save new name" saves them back to the same slot.
  const phraseArea = () => nativeField(node, "phrase");
  const renamer = makeRenamer({
    button: btnRename, say,
    field: phraseArea,
    current: () => shelf.phrases[slotNow() - 1] || "",
    apply: async (text) => {
      const slot = slotNow();
      const result = await postJson("/freedom/phrases/rename", { slot, text });
      if (!result.ok) { say(result.error || "rename failed", true); refresh(); return; }
      shelf.phrases = result.phrases;
      refreshAll();
      say(`phrase in slot ${slot} renamed`);
    },
  });
  const stopEditing = () => renamer.release();
  btnRename.onclick = () => { calmAll(root); renamer.click(); };

  // Save as (user, 2026-09-29): the words in the window - changed or not - go on the
  // shelf as a NEW phrase; the phrase you are dialled to stays as it was. Use Rename,
  // then change the words, then Save as, to keep both.
  const saveAser = makeRenamer({
    button: btnSaveAs, say, armedLabel: "Save as new", allowEmpty: true, requireChange: false,
    field: phraseArea,
    current: () => shelf.phrases[slotNow() - 1] || "",
    apply: async (text) => { await savePhraseAs(text); },
  });
  btnSaveAs.onclick = () => { calmAll(root); stopEditing(); saveAser.click(); };
  const savePhraseAs = async (text) => {
    if (!text) { say("the window is empty - nothing to save", true); return; }
    const result = await postJson("/freedom/phrases/add", { text });
    if (!result.ok) { say(result.error || "could not save that phrase", true); refresh(); return; }
    shelf.phrases = result.phrases;
    setWidget(node, "slot", result.slot);
    refreshAll();
    say(result.already ? `those words are already on the shelf, at slot ${result.slot}`
                       : `saved as a new phrase in slot ${result.slot}; the old one is unchanged`);
  };

  btnCopy.onclick = async () => {
    calmAll(root);
    const phrase = shelf.phrases[slotNow() - 1];
    if (!phrase) { say("that slot is empty", true); return; }
    const ok = await copyToClipboard(phrase);
    say(ok
      ? "copied. Click into your STEP 7 box and paste it where you want it."
      : "the browser would not let me copy - highlight it in the window above " +
        "and press Ctrl+C instead", !ok);
  };

  btnSave.onclick = () => { calmAll(root); return savePhrase(say); };

  twoStep(btnDelete, "Delete", "Delete this one - click again",
    "this takes the phrase you are dialled to off the shelf for good. Click again " +
    "to go ahead, or click anything else.",
    async () => {
      const slot = slotNow();
      const result = await postJson("/freedom/phrases/delete", { slot });
      if (!result.ok) { say(result.error || "could not delete that one", true); return; }
      shelf.phrases = result.phrases;
      setWidget(node, "slot", Math.min(slot, Math.max(1, shelf.phrases.length)));
      refreshAll();
      const short = String(result.deleted).length > 40
        ? String(result.deleted).slice(0, 40) + "..." : result.deleted;
      say(`"${short}" is gone. ${shelf.phrases.length} left, and anything below it ` +
          "has moved up a slot.");
    }, say);

  node.addDOMWidget("freedom_phrase_slots_buttons", "div", root,
    { serialize: false, hideOnZoom: false });

  whenTextarea(widget(node, "phrase"), (ta) => {
    ta.readOnly = true;
    ta.title = "Read-only. Press Copy phrase, then paste into your STEP 7 box.";
    rememberSelections(ta, "the phrase window");
  });

  const dial = widget(node, "slot");
  if (dial) {
    const original = dial.callback;
    dial.callback = function (value) {
      const r = original ? original.apply(this, arguments) : undefined;
      if (!dial.__freedomQuiet) setTimeout(refresh, 0);
      return r;
    };
  }

  const panel = { node, refresh };
  panels.push(panel);
  return panel;
}

// --------------------------------------------------------------------------- //
// STEP 7 in two boxes - one shelf section per box
// --------------------------------------------------------------------------- //
// Same package as the prompt shelf, but Load / Save read and write the node's
// OWN box, so no wire-following is needed. The buttons are slotted in directly
// under each section's read-only window, above its typing box, so every save,
// load and preset control sits at the top of its section.
function buildPartsSection(node, spec) {
  const root = el("div", { className: "fpsl-root" });
  const head = el("div", { className: "fpsl-where", textContent: spec.title });
  const where = el("div", { className: "fpsl-status" });
  const status = el("div", { className: "fpsl-status" });

  const btnLoad = el("button", { className: "fpsl-btn", textContent: "Load" });
  const btnSave = el("button", { className: "fpsl-btn", textContent: "Save (overwrite)" });
  const btnSaveAs = el("button", { className: "fpsl-btn", textContent: "Save as" });
  const btnNew = el("button", { className: "fpsl-btn warn", textContent: "Create new" });
  const btnDelete = el("button", { className: "fpsl-btn warn", textContent: "Delete" });
  const btnPhrase = el("button", { className: "fpsl-btn", textContent: "Save phrase" });
  const btnRename = el("button", { className: "fpsl-btn", textContent: "Rename" });

  // The split boxes (Scene, Physical) have no Save phrase: the phrase shelf was
  // taken out of the workflow (user, 2026-09-30).
  // A box with a shelf title at its top has no second heading on the buttons (user, 2026-09-30).
  // Delete and Create new ask first, in a small box (user, 2026-10-01): one click
  // opens it, and nothing happens until Confirm. It sits BELOW the buttons and
  // ignores Confirm for half a second, so a double-click can never get through.
  // An in-page box, not a browser pop-up - a pop-up freezes the whole page.
  const ask = el("div", { className: "fpsl-ask" });
  const askText = el("div", { className: "fpsl-ask-text" });
  const btnYes = el("button", { className: "fpsl-btn warn", textContent: "Confirm" });
  const btnNo = el("button", { className: "fpsl-btn", textContent: "Cancel" });
  // Save (overwrite) on a preset from before the naming rule asks for these two (user, 2026-10-03).
  const pickFace = el("select", { className: "fpsl-btn" });
  pickFace.append(el("option", { value: "", textContent: "pick random or trained face..." }),
    el("option", { value: "rf_", textContent: "rf_  random face" }),
    el("option", { value: "tf_", textContent: "tf_  trained face" }));
  const pickModel = el("select", { className: "fpsl-btn" });
  const picks = el("div", { className: "fpsl-row" }, [pickFace, pickModel]);
  picks.style.display = "none";
  ask.append(askText, picks, el("div", { className: "fpsl-row" }, [btnYes, btnNo]));
  ask.style.display = "none";

  root.append(...(spec.shelfTitle ? [] : [head]), where,
    el("div", { className: "fpsl-row" }, [btnLoad, btnSave, btnSaveAs, btnNew]),
    el("div", { className: "fpsl-row" },
      spec.phrase === false ? [btnRename, btnDelete] : [btnRename, btnPhrase, btnDelete]),
    ask, status);
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) {
    root.addEventListener(ev, (e) => e.stopPropagation());
  }

  const say = (message, bad) => {
    status.textContent = message || "";
    status.className = "fpsl-status" + (bad ? " bad" : "");
  };

  let pending = null;                        // what Confirm will do, and when the box opened
  const closeAsk = () => { pending = null; ask.style.display = "none"; picks.style.display = "none"; };
  const openAsk = (message, act) => {
    askText.textContent = message;
    ask.style.display = "";
    pending = { act, at: performance.now() };
    say("");
  };
  btnYes.onclick = async () => {
    if (!pending || performance.now() - pending.at < 500) return;   // the 2nd half of a double-click
    const act = pending.act;
    closeAsk();
    await act();
  };
  btnNo.onclick = () => { closeAsk(); say("cancelled - nothing was changed"); };
  // The dial walks items(): the whole shelf, or (Physical) only the face mode picked in STEP 2a.
  // The server counts slots on the whole shelf, so every call sends abs(slot).
  const all = () => shelf.parts[spec.kind] || [];
  const faceNow = () => (spec.filterFace ? faceSwitchPrefix() : "");
  const items = () => {
    const fam = familyWord();
    if (!fam) return [];                     // family not known: nothing from another family can slip in
    const f = faceNow();
    return all().filter((e) => presetFamily(e) === fam && (!f || presetFace(e) === f));
  };
  const abs = (viewSlot) => all().indexOf(items()[viewSlot - 1]) + 1;
  const viewOf = (absSlot) => items().indexOf(all()[absSlot - 1]) + 1;
  const slotNow = () => Math.max(1, parseInt(widgetValue(node, spec.slot), 10) || 1);
  const boxText = () => {
    const w = widget(node, spec.box);
    if (!w) return null;
    const ta = textareaOf(w);
    return ta ? String(ta.value || "") : String(w.value || "");
  };
  // Any other shelf button closes the confirm box and stops a half-done rename.
  // (renamer and saveAser are made further down; this only runs on a click.)
  const disarm = (keep) => {
    closeAsk();
    if (keep !== renamer) renamer.cancel();
    if (keep !== saveAser) saveAser.cancel();
  };

  function refresh() {
    const slot = slotNow();
    const entry = items()[slot - 1];
    setWidget(node, spec.name, entry ? entry.name : "");
    setWidget(node, spec.saved, entry ? entry.text : "");
    // Scene and Physical: no "slot 1 of 2 saved" line (user, 2026-09-30); the
    // empty-slot and nothing-saved messages stay.
    node.__fpslCounts = { ...(node.__fpslCounts || {}), [spec.slot]: items().length };   // "of N" beside the slot
    where.textContent = !familyWord()
      ? `No saved prompts are shown: ${familyLabelNow()}. Saved prompts are kept by family, so the shelf waits until the family is known.`
      : entry
      ? (spec.split ? "" : `slot ${slot} of ${items().length} saved`)
      : (items().length
        ? `slot ${slot} is empty - ${items().length} saved for the ${familyWord()} family, dial down to see them`
        : `nothing saved yet for the ${familyWord()} family - type in the box below, a name above, then Save as`);
    where.style.display = where.textContent ? "" : "none";     // no empty gap
    // never switched off - on an empty slot a click makes the dial blink (user, 2026-09-30)
    btnLoad.disabled = false;
    btnSave.disabled = false;
    btnRename.disabled = false;
    btnDelete.disabled = false;
    if (waiting && entry) {                  // the dial reached a saved one: say what to press
      const f = dialField(); if (f) f.style.outline = "";
      const then = waiting; waiting = null; setTimeout(then, 0);
    }
  }

  // These buttons work on the slot the DIAL points at, so on an empty slot the dial is
  // the field that blinks 3 times and stays highlighted until it reaches a saved one.
  // Reaching it only shows a message - no button ever acts by itself later on
  // (user, 2026-10-01: a forgotten Load used to fill the box on its own).
  let waiting = null;
  const dialField = () => {
    const root = document.querySelector(`[data-node-id="${node.id}"]`);
    const row = [...(root?.querySelectorAll(".lg-node-widgets > *") || [])]
      .find((r) => (r.textContent || "").trim().startsWith(spec.slot));
    return row?.querySelector("input") || null;
  };
  const needSlot = (message, then) => {
    say(message);
    const f = dialField();
    if (f) { blinkThree(f); f.style.outline = "3px solid #ffd479"; f.style.outlineOffset = "1px"; }
    waiting = then;
  };
  const hasEntry = () => !!items()[slotNow() - 1];

  // No answer, or a garbled one, from ComfyUI is reported - never silent (user, 2026-10-01).
  let busy = false;                          // one shelf change at a time
  const post = async (action, body) => {
    let result = null;
    try { result = await postJson(`/freedom/partslots/${spec.kind}/${action}`, body); }
    catch (e) { result = null; }
    if (!result || typeof result !== "object") {
      return { ok: false, error: "ComfyUI gave no proper answer, so this may not have happened. " +
                                 "Turn the dial away and back to check." };
    }
    if (result.ok && result.items) shelf.parts[spec.kind] = result.items;
    return result;
  };
  const once = async (job) => {
    if (busy) { say("still working on the last click - wait a moment"); return; }
    busy = true;
    try { await job(); } finally { busy = false; }
  };

  btnLoad.onclick = () => {
    disarm();
    const entry = items()[slotNow() - 1];
    if (!entry) {
      needSlot("turn the dial to the saved one to load",
        () => say(`now press Load to load "${items()[slotNow() - 1].name}"`));
      return;
    }
    setWidget(node, spec.box, entry.text);
    say(`loaded "${entry.name}" into ${spec.boxLabel} - edit it there`);
  };

  btnSave.onclick = async () => {
    disarm();
    if (!hasEntry()) {
      needSlot("turn the dial to the saved one to save over",
        () => say(`now press Save (overwrite) to save over "${items()[slotNow() - 1].name}"`));
      return;
    }
    const text = boxText();
    if (text === null) { say(`could not find ${spec.boxLabel}`, true); return; }
    const slot = slotNow();
    const oldName = items()[slot - 1].name;
    const write = (name) => once(async () => {
      if (items()[slot - 1]?.name !== oldName) {      // the shelf changed meanwhile
        say("the shelf changed before Confirm - nothing was saved", true); return;
      }
      const r = await post("save", { slot: abs(slot), name, text });
      if (!r.ok) { say(r.error || "save failed", true); return; }
      refreshAll();
      say(name === oldName ? `slot ${slot} written over with what is in ${spec.boxLabel}`
                           : `slot ${slot} written over and renamed "${oldName}" -> "${name}"`);
    });
    if (NEW_STYLE.test(oldName)) { await write(oldName); return; }
    // A preset without a family in its name: pick random/trained face and the family first.
    pickFace.value = "";
    pickModel.innerHTML = "";
    pickModel.append(el("option", { value: "", textContent: "pick the family..." }),
      ...FAMILY_WORDS.map((m) => el("option", { value: m, textContent: m })));
    openAsk(`"${oldName}" has no family in its name. Pick random or trained face and the family, ` +
            "then Confirm: it is written over with the box's text and renamed " +
            "[rf or tf]_[family]_family_" + oldName + ".", async () => {
      if (!pickFace.value || !pickModel.value) {
        say("pick both - random/trained face and the family - then press Save (overwrite) again. Nothing was saved.", true);
        return;
      }
      await write(buildPresetName(pickFace.value, pickModel.value, oldName));
    });
    picks.style.display = "";
  };

  // Save as on a slot that holds a saved one (user, 2026-10-04): the dial first moves to the
  // next free slot and the name box is emptied, so the new one gets a fresh name. Cancel puts
  // the dial back where it was. saveAsFrom is that slot, or null when the dial was not moved.
  let saveAsFrom = null;
  const saveAser = makeRenamer({
    button: btnSaveAs, say, armedLabel: "Save as new", allowEmpty: true, requireChange: false,
    field: () => nativeField(node, spec.name),
    current: () => items()[slotNow() - 1]?.name || "",
    onCancel: () => {
      if (saveAsFrom === null) return;
      const back = saveAsFrom;
      saveAsFrom = null;
      setWidget(node, spec.slot, back);
      refresh();
      say(`Save as cancelled - nothing was saved, and the dial is back on slot ${back}`);
    },
    apply: async (typed) => {
      saveAsFrom = null;                     // confirmed: the dial stays on the free slot
      const text = boxText();
      if (text === null) { say(`could not find ${spec.boxLabel}`, true); return; }
      const prefix = faceSwitchPrefix();
      if (!prefix) {
        say("STEP 2a is off - pick random face (rf_) or trained face (tf_) there first. Nothing was saved.", true);
        refresh(); return;
      }
      const family = familyWord();
      if (!family) { say(`${familyLabelNow()} - saved prompts are kept by family, so nothing was saved.`, true); refresh(); return; }
      const newName = buildPresetName(prefix, family, typed);
      if (!newName) { say("type a name first", true); refresh(); return; }
      await once(async () => {
        setWidget(node, spec.name, newName);
        const r = await post("saveas", { name: newName, text });
        if (!r.ok) { say(r.error || "save failed", true); refresh(); return; }
        const shown = viewOf(r.slot) || r.slot;   // the slot the dial shows, not the whole shelf's count
        setWidget(node, spec.slot, shown);
        refreshAll();
        say(`saved as "${newName}" in slot ${shown}`);
      });
    },
  });
  btnSaveAs.onclick = () => {
    disarm(saveAser);
    if (saveAser.isArmed()) { saveAser.click(); return; }    // already waiting: just back to the name box
    saveAsFrom = null;
    if (!hasEntry()) { saveAser.click(); return; }           // a free slot: a name typed there is kept
    if (all().length >= 99) { say("the shelf is full at 99 - delete one first. Nothing was saved.", true); return; }
    const from = slotNow();
    const oldName = items()[from - 1].name;
    const fresh = items().length + 1;
    setWidget(node, spec.slot, fresh);       // quiet: the dial's own watcher does not call this off
    refresh();                               // empties the name box and the saved window
    const f = nativeField(node, spec.name);
    if (f && f.value) { f.value = ""; f.dispatchEvent(new Event("input", { bubbles: true })); }
    saveAsFrom = from;
    saveAser.click();
    say(`slot ${from} holds "${oldName}", so Save as moved to slot ${fresh}, which is free. ` +
        "Type a name for the new one, then press Confirm (or Enter). Cancel or Esc goes back.");
  };

  btnNew.onclick = () => {
    disarm();
    openAsk(`Empty ${spec.boxLabel}? What is typed there now will be lost. ` +
            "Your saved ones on the shelf stay as they are.", () => {
      setWidget(node, spec.box, "");
      const fresh = Math.min(items().length + 1, 99);
      setWidget(node, spec.slot, fresh);
      setWidget(node, spec.name, "");
      setWidget(node, spec.saved, "");
      refresh();
      say(`box emptied. You are on slot ${fresh}, which is free. Type, name it, ` +
          "then press Save as.");
    });
  };

  btnDelete.onclick = () => {
    disarm();
    if (!hasEntry()) {
      needSlot("turn the dial to the saved one to delete",
        () => say(`now press Delete to delete "${items()[slotNow() - 1].name}"`));
      return;
    }
    const slot = slotNow();
    const name = items()[slot - 1].name;
    openAsk(`Delete "${name}" (slot ${slot}) from the shelf for good? The ones below it move up a slot.`,
      () => once(async () => {
        if (items()[slot - 1]?.name !== name) {        // the shelf changed meanwhile
          say("the shelf changed before Confirm - nothing was deleted", true); return;
        }
        const r = await post("delete", { slot: abs(slot) });
        if (!r.ok) { say(r.error || "could not delete that one", true); return; }
        setWidget(node, spec.slot, Math.min(slot, Math.max(1, items().length)));
        refreshAll();
        say(`"${r.deleted}" is gone. ${items().length} left, and anything below it ` +
            "has moved up a slot.");
      }));
  };

  btnPhrase.onclick = async () => { disarm(); await savePhrase(say); };

  const renamer = makeRenamer({
    button: btnRename, say,
    field: () => nativeField(node, spec.name),
    current: () => items()[slotNow() - 1]?.name || "",
    apply: async (newName) => {
      const slot = slotNow();
      await once(async () => {
        setWidget(node, spec.name, newName);
        const r = await post("rename", { slot: abs(slot), name: newName });
        if (!r.ok) { say(r.error || "rename failed", true); refresh(); return; }
        refreshAll();
        say(`renamed "${r.old}" to "${items()[slot - 1].name}" - its text is unchanged`);
      });
    },
  });
  btnRename.onclick = () => {
    disarm(renamer);
    if (!hasEntry()) {
      needSlot("turn the dial to the saved one to rename",
        () => say(`now press Rename to rename "${items()[slotNow() - 1].name}"`));
      return;
    }
    renamer.click();
  };

  // Add the buttons, then move them to sit right under this section's window.
  const domName = `freedom_parts_${spec.kind}_buttons`;
  if (spec.split) makeAdjustable(node, domName, root);
  node.addDOMWidget(domName, "div", root, { serialize: false, hideOnZoom: false });
  const ws = node.widgets || [];
  const from = ws.findIndex((w) => w.name === domName);
  const after = ws.findIndex((w) => w.name === spec.saved);
  if (from !== -1 && after !== -1 && from !== after + 1) {
    const [moved] = ws.splice(from, 1);
    ws.splice(ws.findIndex((w) => w.name === spec.saved) + 1, 0, moved);
  }

  {
    // STEP 1c's model changed to another family (or its family became known): back to slot 1 (user, 2026-11-07)
    let lastFam = familyWord();
    setInterval(() => {
      const fam = familyWord();
      if (fam === lastFam) return;
      lastFam = fam;
      disarm();
      setWidget(node, spec.slot, 1);
      refresh();
      say(fam ? `STEP 1c's model is in the ${fam} family - showing the ${fam} family's saved prompts`
              : `No saved prompts are shown: ${familyLabelNow()}.`);
    }, 1000);
  }

  if (spec.filterFace) {
    let lastFace = faceNow();
    setInterval(() => {
      const f = faceNow();
      if (f === lastFace) return;
      lastFace = f;
      disarm();
      setWidget(node, spec.slot, 1);
      refresh();
      say(f ? `STEP 2a changed - showing the ${f === "tf_" ? "trained-face (tf_)" : "random-face (rf_)"} looks`
            : "STEP 2a is off - showing every look");
    }, 1000);
  }

  if (spec.split) {
    // Split boxes (Scene, Physical, Don't-want): ComfyUI's own two text fields are hidden and
    // drawn by us instead, each in its own adjustable field (user, 2026-09-30).
    // Their values stay in the real widgets, so saving and the server are unchanged.
    ownTextField(node, spec.saved, `freedom_parts_${spec.kind}_window`, true,
      `Read-only. Press Load to edit this in ${spec.boxLabel}.`, "the saved one you are dialled to");
    ownTextField(node, spec.box, `freedom_parts_${spec.kind}_box`, false,
      spec.boxTitle || spec.title,
      spec.finalKey ? `type here, then press the green button` : `type here - this text is sent at Run`, spec.boxGapPx);
  } else {
    whenTextarea(widget(node, spec.saved), (ta) => {
      ta.readOnly = true;
      ta.title = `Read-only. Press Load to edit this in ${spec.boxLabel}.`;
      rememberSelections(ta, `the saved ${spec.kind} window`);
    });
    whenTextarea(widget(node, spec.box), (ta) => rememberSelections(ta, spec.boxLabel));
  }

  const dial = widget(node, spec.slot);
  if (dial) {
    const original = dial.callback;
    dial.callback = function (value) {
      const r = original ? original.apply(this, arguments) : undefined;
      if (!dial.__freedomQuiet) {
        // A new slot is a different saved one: a waiting Confirm or a half-typed
        // name was meant for the old one, so both are called off (user, 2026-10-01).
        const was = pending || renamer.isArmed() || saveAser.isArmed();
        disarm();
        if (was) say("the dial moved, so that was cancelled - nothing was changed");
        setTimeout(refresh, 0);
      }
      return r;
    };
  }

  const panel = { node, refresh };
  panels.push(panel);
  return panel;
}

// The saved workflow holds ONLY the node's real values, in the order nodes.py
// declares them. The phone (CueForge) draws no button panels and reads values
// in that order, so a panel's empty slot in the middle would shift every value
// after it. Strip the panel slots when saving; put them back when loading.
function keepPanelsOutOfSavedValues(node) {
  const isPanel = (w) => String(w?.name || "").startsWith("freedom_parts_");
  const realCount = () => (node.widgets || []).filter((w) => !isPanel(w)).length;

  const onSerialize = node.onSerialize;
  node.onSerialize = function (o) {
    const r = onSerialize ? onSerialize.apply(this, arguments) : undefined;
    if (o && Array.isArray(o.widgets_values)) {
      o.widgets_values = (this.widgets || [])
        .map((w, i) => (isPanel(w) ? undefined : o.widgets_values[i]))
        .filter((_, i) => !isPanel(this.widgets[i]));
    }
    return r;
  };

  // Load: let ComfyUI restore however it does, then put every value back BY NAME -
  // from the file's named copy if it has one, else from the plain list in
  // nodes.py order. (Frontend 1.53.6 sometimes restores by position against the
  // screen order, which would shift values past the panels.)
  const realOrder = (node.widgets || []).filter((w) => !isPanel(w)).map((w) => w.name);
  const configure = node.configure;
  node.configure = function (info) {
    const r = configure.call(this, info);
    if (info) {
      const named = info.widgets_values_named;
      const vals = info.widgets_values;
      let want = null;
      if (named && typeof named === "object" && !Array.isArray(named)) want = named;
      else if (Array.isArray(vals) && vals.length === realCount()) {
        want = Object.fromEntries(realOrder.map((n, i) => [n, vals[i]]));
      } else if (Array.isArray(vals) && vals.length === (this.widgets || []).length) {
        want = Object.fromEntries((this.widgets || []).map((w, i) => [w.name, vals[i]]));
      }
      if (want) {
        for (const w of this.widgets || []) {
          if (isPanel(w) || !(w.name in want) || want[w.name] === undefined) continue;
          w.value = want[w.name];
          const ta = textareaOf(w);
          if (ta) ta.value = want[w.name];
        }
      }
    }
    return r;
  };
}

// --------------------------------------------------------------------------- //
// saving whatever you last highlighted, from wherever you highlighted it
// --------------------------------------------------------------------------- //
async function savePhrase(say) {
  if (!lastSelection.text) {
    say("highlight some words first - in your STEP 7 box or in either window here", true);
    return;
  }
  const result = await postJson("/freedom/phrases/add", { text: lastSelection.text });
  if (!result.ok) { say(result.error || "could not save that phrase", true); return; }
  shelf.phrases = result.phrases;
  // Park every phrase dial on the phrase that just landed, so you can see it did.
  for (const p of panels) {
    if (p.node?.type === PHRASE_NODE) setWidget(p.node, "slot", result.slot);
  }
  refreshAll();
  const short = lastSelection.text.length > 40
    ? lastSelection.text.slice(0, 40) + "..."
    : lastSelection.text;
  say(result.already
    ? `already on the shelf at slot ${result.slot}: "${short}"`
    : `saved to phrase slot ${result.slot}: "${short}"`);
}

// --------------------------------------------------------------------------- //
// the Save phrase button that sits under your STEP 7 prompt box
// --------------------------------------------------------------------------- //
function attachToPromptBox() {
  // Only bother if one of the shelves is actually on the canvas. A workflow
  // without them should not grow a button it has no use for.
  if (!graphNodes(PROMPT_NODE).length && !graphNodes(PHRASE_NODE).length) return;

  const node = promptBoxNode();
  if (!node || node.__freedomPhraseButton) return;
  node.__freedomPhraseButton = true;

  const root = el("div", { className: "fpsl-root" });
  const status = el("div", { className: "fpsl-status" });
  const btn = el("button", { className: "fpsl-btn", textContent: "Save phrase" });
  root.append(
    el("div", { className: "fpsl-where", textContent: "HIGHLIGHT WORDS ABOVE, THEN:" }),
    el("div", { className: "fpsl-row" }, [btn]),
    status);
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) {
    root.addEventListener(ev, (e) => e.stopPropagation());
  }

  const say = (message, bad) => {
    status.textContent = message || "";
    status.className = "fpsl-status" + (bad ? " bad" : "");
  };
  btn.onclick = () => savePhrase(say);

  node.addDOMWidget("freedom_save_phrase", "div", root,
    { serialize: false, hideOnZoom: false });
  whenTextarea(widget(node, "value"), (ta) => rememberSelections(ta, "your STEP 7 box"));
}

// --------------------------------------------------------------------------- //
// STEP 7 split: adjustable fields, green buttons, FINAL COMBINED PROMPT
// (user, 2026-09-30)
// --------------------------------------------------------------------------- //

// "Adjustable": the field has its own drag handle on its bottom edge, so it can be
// made taller or shorter on its own. The height is kept in the node's properties,
// so it is saved with the workflow.
function makeAdjustable(node, name, elem, minH = 40) {
  elem.style.resize = "vertical";
  elem.style.overflow = "auto";
  // ComfyUI stretches every add-on field to share the free space evenly, which
  // overrides its own height; switching that off lets each field keep its height.
  elem.style.flex = "none";
  elem.style.minHeight = minH + "px";
  elem.style.boxSizing = "border-box";
  // A node's fields are built BEFORE its saved settings arrive, so the saved
  // heights are put back once they have (onConfigure), not here.
  rememberAdjustable(node, name, elem);
  // A height is stored only when YOU drag the handle - never because code or a
  // load changed it (that once overwrote a saved height with the starting one).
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
      setTimeout(() => { window.__freedomNoOverlap?.(node); markChanged(); }, 50);
    }, 300);
  }).observe(elem);
  return elem;
}

function markChanged() {
  // Tell ComfyUI at once, so the tab shows unsaved changes and Save keeps the change.
  app.extensionManager?.workflow?.activeWorkflow?.changeTracker?.checkState?.();
}

// Remember each adjustable field; once the node's saved settings are in, give every
// field its saved height.
function rememberAdjustable(node, name, elem) {
  (node.__adjustables = node.__adjustables || []).push([name, elem]);
  const now = node.properties?.freedom_heights?.[name];
  if (now) { elem.style.height = now + "px"; elem.__applied = Math.round(parseFloat(now)); }
  if (node.__adjHooked) return;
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

// --------------------------------------------------------------------------- //
// No overlap, ever (user, 2026-09-30). When a box grows, every box below it that
// shares its column moves down by the same amount (on the 50 grid, keeping a 50
// gap), and any frame holding them grows to fit. Boxes never move up by themselves.
// --------------------------------------------------------------------------- //
const GRID = 50, GAP = 50;
function nodeBox(n) {
  const ds = app.canvas.ds;
  const title = LiteGraph.NODE_TITLE_HEIGHT || 30;
  const el = document.querySelector(`[data-node-id="${n.id}"]`);
  const h = el ? el.getBoundingClientRect().height / ds.scale : n.size[1] + title;
  return { x0: n.pos[0], x1: n.pos[0] + n.size[0], y0: n.pos[1] - title, y1: n.pos[1] - title + h };
}
window.__freedomNoOverlap = function (grown) {
  const g = app.graph; if (!g) return;
  const a = nodeBox(grown);
  const below = g._nodes.filter((n) => n !== grown).map((n) => [n, nodeBox(n)])
    .filter(([, b]) => b.x0 < a.x1 && a.x0 < b.x1 && b.y0 >= a.y0)
    .sort((p, q) => p[1].y0 - q[1].y0);
  if (!below.length) return;
  const need = a.y1 + GAP - below[0][1].y0;          // how far the nearest one is too high
  if (need <= 0) return;
  const shift = Math.ceil(need / GRID) * GRID;
  for (const [n] of below) n.pos[1] += shift;
  // frames: any frame that held the grown box or a moved box grows to fit them all
  for (const fr of g._groups || []) {
    const [fx, fy, fw, fh] = fr._bounding;
    const inside = [grown, ...below.map(([n]) => n)].filter((n) => n.pos[0] >= fx && n.pos[0] < fx + fw);
    if (!inside.length) continue;
    const want = Math.ceil((Math.max(...inside.map((n) => nodeBox(n).y1)) + GAP - fy) / GRID) * GRID;
    if (want > fh) fr._bounding[3] = want;
  }
  g.setDirtyCanvas(true, true);
};

// ComfyUI draws its own multiline fields in this front-end and redraws them when
// the node scrolls into view, so they cannot be given a drag handle from here.
// Instead the real widget is hidden (it still holds the value that is saved and
// sent) and we draw our own text field for it, in its own adjustable box.
function ownTextField(node, widgetName, domName, readOnly, label, placeholder, gapPx = 0) {
  const w = widget(node, widgetName);
  if (!w) return;
  w.type = "hidden"; w.computeSize = () => [0, -4];
  w.options = w.options || {}; w.options.hidden = true;
  const hideNative = () => { const r = w.element || w.inputEl; if (r) { r.style.display = "none"; return true; } return false; };
  if (!hideNative()) { let n = 0; const t = setInterval(() => { if (hideNative() || ++n > 20) clearInterval(t); }, 100); }

  const root = el("div", { className: "fpsl-root" });
  const ta = el("textarea", { className: "fpsl-text", readOnly, placeholder, title: label });
  if (readOnly) ta.classList.add("ro");
  root.append(el("div", { className: "fpsl-where", textContent: readOnly ? "SAVED - " + placeholder : label }), ta);
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) root.addEventListener(ev, (e) => e.stopPropagation());
  ta.value = String(w.value ?? "");
  if (!readOnly) ta.addEventListener("input", () => { w.value = ta.value; try { w.callback?.(ta.value); } catch (e) {} node.setDirtyCanvas?.(true, true); });
  // Load, Create new and a saved workflow change the real value; show it here.
  const sync = setInterval(() => {
    if (!node.graph) { clearInterval(sync); return; }            // node was removed
    if (document.activeElement !== ta && ta.value !== String(w.value ?? "")) ta.value = String(w.value ?? "");
  }, 300);
  makeAdjustable(node, domName, root, 80);
  if (gapPx) root.style.marginTop = gapPx + "px";        // space above this field
  if (!node.properties?.freedom_heights?.[domName]) { root.style.height = (readOnly ? 130 : 200) + "px"; root.__applied = Math.round(parseFloat((readOnly ? 130 : 200))); }
  node.addDOMWidget(domName, "div", root, { serialize: false, hideOnZoom: false });
}

// --------------------------------------------------------------------------- //
// Rename in two steps (user, 2026-09-30) - every Rename button:
//   1st click: the name field gets the current name, selected, and blinks 3 times,
//   and the confirm/cancel box opens under the buttons (user, 2026-10-01).
//   Then type the new name; Enter or Confirm renames. A 2nd click does nothing.
//   Esc puts the field back and renames nothing.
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
function makeRenamer({ button, field, current, apply, say, armedLabel = "Save new name",
                       allowEmpty = false, requireChange = true, onCancel = null }) {
  let armed = null;
  const label = button.textContent;
  const ask = askBox(button);
  const end = (restore) => {
    if (!armed) return;
    const { el: f, before, onKey } = armed;
    f.removeEventListener("keydown", onKey, true);
    if (restore) { f.value = before; f.dispatchEvent(new Event("input", { bubbles: true })); }
    armed = null;
    ask.close();
    button.textContent = label;
  };
  const confirm = async () => {
    if (!armed) return;
    const v = String(armed.el.value || "").trim();
    const cur = String(current() || "").trim();
    const after = armed.after; end(false); after?.();
    if (!v) { say?.("type a name first"); return; }
    if (requireChange && v === cur) { say?.("the name was not changed"); return; }
    await apply(v);
  };
  const cancel = () => {
    const after = armed?.after; end(true); after?.(); say?.("rename cancelled - the name is unchanged");
    onCancel?.();
  };
  const click = async () => {
    if (armed) { armed.el.focus(); return; }   // a 2nd press does nothing - the box's Confirm does it
    const f = field(); const cur = current();
    if (!f) { say?.("could not find the name field", true); return; }
    if (!cur && !allowEmpty) { say?.("there is nothing here to rename", true); return; }
    const before = f.value;
    const after = f.readOnly ? (() => { f.readOnly = true; }) : null;   // a read-only window opens for typing
    f.readOnly = false;
    if (cur) { f.value = cur; f.dispatchEvent(new Event("input", { bubbles: true })); }
    f.focus(); f.select?.(); blinkThree(f);
    const onKey = (e) => {
      if (e.key === "Enter") { e.preventDefault(); e.stopPropagation(); confirm(); }
      else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); cancel(); }
    };
    f.addEventListener("keydown", onKey, true);
    armed = { el: f, before, onKey, after, at: performance.now() };
    ask.open(`${label}: type the name in the name box, then press Confirm.`, confirm, () => cancel());
    say?.("type the name, then press Confirm (or Enter). Cancel or Esc stops.");
  };
  // release: stop waiting without renaming and without putting the old text back
  const release = () => { const after = armed?.after; end(false); after?.(); };
  return { click, release, isArmed: () => !!armed, cancel: () => armed && cancel() };
}

// A text field ComfyUI draws itself (Vue): found on the page by its widget name.
function nativeField(node, widgetName) {
  const w = widget(node, widgetName);
  const own = w && (w.element || w.inputEl);
  if (own && /INPUT|TEXTAREA/.test(own.tagName)) return own;
  const root = document.querySelector(`[data-node-id="${node.id}"]`);
  return root?.querySelector(`input[placeholder="${widgetName}"], input[aria-label="${widgetName}"], `
    + `textarea[placeholder="${widgetName}"], textarea[aria-label="${widgetName}"]`) || textareaOf(w);
}

const firstNode = (type) => graphNodes(type)[0] || null;
const cleanPart = (s) => String(s ?? "").trim();

// What each part of the final prompt would be RIGHT NOW, read from the page.
// TRIGGER WORDS (user, 2026-10-06): every source that sends a trigger word lands in the Positive Summary
// Signal (7e), one row each, after the model's starting words and before your own words:
//  - trained face: her word as the Face Shelf formats it, e.g. "(lorasusana:1.1)" (not when the
//    shelf's strength is 0); its row carries the shelf's trigger weight and strength and the three
//    pass strengths, each linked both ways to its own dial;
//  - random face: no row here. Since 2026-10-06 (user) Portrait Master's words go through the
//    Physical box (7e) and fill 7g's Physical spot instead (liveParts below);
//  - every LoRA bank row that is on, has a LoRA and that LoRA has a trigger word: "(word:strength)",
//    one box linked both ways to the row's strength.
// A source switched off or removed: its row is gone and its word is not sent.
function triggerRows() {
  const rows = [];
  const mode = widgetValue(firstNode("FreedomFaceSource"), "mode");
  if (mode === "trained_face") {
    const shelf = firstNode("FreedomFaceShelf");
    const t = Number(widgetValue(shelf, "strength")) === 0 ? "" : cleanPart(shelf?.__ffs?.trigEl?.dataset?.text);
    if (t) {
      const stack = firstNode("FreedomSelectedFaceLoraStack");
      const boxes = [{ node: shelf, name: "trigger_weight", label: "word weight" },
                     { node: shelf, name: "strength", label: "face file strength" }];
      for (const i of [1, 2, 3])
        if (stack && widgetValue(stack, "enabled_" + i) !== false) boxes.push({ node: stack, name: "strength_" + i, label: "pass " + i });
      rows.push({ key: "face", text: t, shown: t, boxes });
    }
  }
  for (const bank of graphNodes("FreedomLoraStack")) {
    if (bank.mode === 2 || bank.mode === 4) continue;           // muted / bypassed box sends nothing
    const info = bank.__fls?.info || {};
    for (let i = 1; i <= 12; i++) {
      const lw = widget(bank, "lora_" + i);
      if (!lw) break;
      const lora = cleanPart(lw.value);
      if (!lora || !widgetValue(bank, "enabled_" + i)) continue;
      // each word or word set the maker lists gets its own bracket (user, 2026-11-10: a ticked LoRA copies ALL its
      // word sets); one bracket per set lets 7e cut at a whole set when page 1 is full and the rest goes to its
      // overflow box. One giant bracket could not be cut (Orgasm Face's 7 sets = about 91 places, page 1 holds 75).
      const sets = (info[lora]?.trigger_sets || [info[lora]?.trigger]).map(cleanPart).filter(Boolean);
      if (!sets.length) continue;
      const st = Number(widgetValue(bank, "strength_" + i));
      const w = Number.isFinite(st) ? +st.toFixed(3) : st;
      const text = sets.map((t) => `(${t}:${w})`).join(", ");
      rows.push({ key: "lora" + i, text, shown: text, boxes: [{ node: bank, name: "strength_" + i, label: "LoRA strength", bankRow: i }] });
    }
  }
  return rows;
}
// All trigger words as they are sent, joined; the Portrait Master row sends its marker.
function liveTrigger() { return triggerRows().map((r) => r.text).join(", "); }
// The same, as shown on screen (Portrait Master's actual words instead of the marker).
function triggerDisplay() { return triggerRows().map((r) => r.shown).join(", "); }

// Her trigger word lives in the Positive Summary Signal part, right after the model's text (user,
// 2026-10-01, choice 2: shown locked in 7c; the weight is still set on the Face Shelf). So the
// Positive Summary Signal part is: model text, trigger word, your words. Random-face mode is unchanged:
// Portrait Master's words go in the face part, written at Run.
function liveParts() {
  const live = { front: "", face: "", physical: "", actions: "", scene: "", model: "", trig: "" };
  const sig = firstNode("FreedomCheckpointStartingWords")?.__cfp;
  const mode = widgetValue(firstNode("FreedomFaceSource"), "mode");
  const trig = liveTrigger();
  if (sig) {
    live.model = sig.enabled() && sig.startingWords ? cleanPart(sig.startingWords) : "";
    live.trig = trig;
    live.front = [live.model, trig, cleanPart(sig.words())].filter(Boolean).join(", ");
  }
  if (mode === "trained_face") live.face = sig ? "" : trig;   // no Positive Summary Signal box: as before
  const boxOf = (type, name) => {
    const n = firstNode(type); const w = widget(n, name);
    if (!w) return "";
    const ta = textareaOf(w);
    return cleanPart(ta ? ta.value : w.value);
  };
  // Random face (user, 2026-10-06): Portrait Master's words ARE the Physical words. 7e shows them
  // read-only (pm_display.js; your typed words are kept, hidden) and 7g's Physical spot holds the
  // marker, which shows Portrait Master's current words and is filled with the real ones at Run.
  // So the blue order button moves Portrait Master's words in front of or behind the Scene.
  live.physical = mode === "random_face" ? PM_MARKER : boxOf(PHYSICAL_NODE, "physical");
  live.scene = boxOf(SCENE_NODE, "scene");
  live.actions = boxOf(ACTIONS_NODE, "actions");
  live.negative = boxOf(NEGATIVE_NODE, "negative");
  // STEP 7h Negative Summary Signal (user, 2026-10-30): the model's don't-want words, then your words.
  const neg = firstNode(NEG_SIGNAL_NODE)?.__cfp;
  live.negfront = neg ? [neg.enabled() && neg.startingWords ? cleanPart(neg.startingWords) : "", cleanPart(neg.words())]
    .filter(Boolean).join(", ") : "";
  return live;
}

const FINAL_KEYS = ["front", "face", "physical", "actions", "scene"];      // order 1 (user, 2026-11-09, Q139 = 1)
const PART_NAMES = { front: "Positive Summary Signal", face: "trigger word",
                     physical: "Physical Description", actions: "Actions and poses",
                     scene: "Camera, framing, lighting, scene", negative: "Don't-want",
                     negfront: "Negative Summary Signal" };
// The six orders of the three parts after the Positive Summary Signal (user, 2026-11-09, Q144 = 4) - the same
// as nodes.py ORDERS. Looks = Physical, actions = 7g, camera = 7f (camera, framing, lighting and scene together).
const ORDER_KEYS = { 1: ["physical", "actions", "scene"], 2: ["physical", "scene", "actions"],
                     3: ["actions", "physical", "scene"], 4: ["actions", "scene", "physical"],
                     5: ["scene", "physical", "actions"], 6: ["scene", "actions", "physical"] };
const ORDER_WORDS = { 1: "looks, actions, camera", 2: "looks, camera, actions", 3: "actions, looks, camera",
                      4: "actions, camera, looks", 5: "camera, looks, actions", 6: "camera, actions, looks" };
// The don't-want parts are not joined into the wanted words; they are their own section of 7j:
// the Negative Summary Signal first, then the Don't-want box (user, 2026-10-30, Q42 = 1).
const watchedKeys = () => FINAL_KEYS.concat(firstNode(NEG_SIGNAL_NODE) ? ["negfront"] : [])
  .concat(firstNode(NEGATIVE_NODE) ? ["negative"] : []);
const joinNegative = (p) => ["negfront", "negative"].map((k) => cleanPart(p && p[k]).replace(/^,+|,+$/g, "").trim())
  .filter(Boolean).join(", ");

function finalParts(node) {
  try { const p = JSON.parse(widgetValue(node, "final_parts") || "{}"); return p && typeof p === "object" ? p : {}; }
  catch (e) { return {}; }
}
// The six numbered buttons under the final box pick the order (user, 2026-11-09); the choice is kept in the
// saved parts as "order" (1-6), which the server reads too (nodes.py order_number / join_final). The old blue
// button's "scene_first" (Scene before Physical, 2026-10-02) is order 5; nothing saved is order 1.
const orderNum = (p) => {
  const o = p && p.order;
  if (o === "scene_first") return 5;
  const n = parseInt(o, 10);
  return ORDER_KEYS[n] ? n : 1;
};
const orderOf = (p) => ["front", "face", ...ORDER_KEYS[orderNum(p)]];
// Portrait Master in charge: the marker sits in 7g's Physical part (since 2026-10-06, user), and the
// final box shows Portrait Master's words there as 7e shows them. Older saved layouts kept the marker
// in the face part or the Positive Summary Signal part; for those the typed Physical words are still left out.
const pmInCharge = (p) => cleanPart(p && p.physical) === PM_MARKER || cleanPart(p && p.face) === PM_MARKER
  || String((p && p.front) || "").includes(PM_MARKER);
const pmOldLayout = (p) => cleanPart(p && p.physical) !== PM_MARKER
  && (cleanPart(p && p.face) === PM_MARKER || String((p && p.front) || "").includes(PM_MARKER));
const pmText = () => window.__freedomPM?.text;
// Each part loses its own first and last commas before the parts are joined with ", ", so there is never a ",,"
// (user, 2026-11-11, Q168 = 1) - the same rule as trim_commas in nodes.py.
const trimCommas = (s) => String(s ?? "").replace(/^[\s,]+|[\s,]+$/g, "");
const joinParts = (p) => orderOf(p).filter((k) => !(k === "physical" && pmOldLayout(p)))
  .map((k) => trimCommas(pmText() ? cleanPart(p[k]).split(PM_MARKER).join(pmText()) : cleanPart(p[k])))
  .filter(Boolean).join(", ");

// Pressing a green button: that box's text goes into the final box. The face
// part (trigger word / Portrait Master marker) has no box of its own, so every
// green button refreshes it too.
function updateFinal(key) {
  const node = firstNode(FINAL_NODE);
  if (!node) return "There is no FINAL COMBINED PROMPT box in this workflow.";
  const live = liveParts();
  const parts = finalParts(node);
  parts[key] = live[key];
  if (key === "front") { parts.model = live.model; parts.trig = live.trig; }
  parts.face = live.face;
  // Every green button keeps her trigger word current (as it always kept the face part current),
  // without taking in Positive Summary Signal words that its own green button has not been pressed for.
  if (key !== "front") refreshTrigger(parts, live);
  setWidget(node, "final_parts", JSON.stringify(parts));
  node.__final?.render();
  return null;
}

// Put the live trigger word into the saved Positive Summary Signal part, in place of the one stored
// there (or after the model's text when none was stored), leaving the rest of it alone.
function refreshTrigger(parts, live) {
  if (!firstNode("FreedomCheckpointStartingWords")) return;
  const old = cleanPart(parts.trig), now = cleanPart(live.trig);
  if (old === now && parts.trig !== undefined) return;
  let front = cleanPart(parts.front);
  if (old && front.includes(old)) {
    front = front.replace(old, now);
  } else if (now) {
    const model = cleanPart(parts.model !== undefined ? parts.model : live.model);
    front = model && front.startsWith(model)
      ? model + ", " + now + front.slice(model.length)
      : (front ? now + ", " + front : now);
  }
  parts.front = front.replace(/(\s*,\s*){2,}/g, ", ").replace(/^\s*,\s*|\s*,\s*$/g, "");
  parts.trig = now;
}
// Switching the face source (STEP 2: trained face / random face / off) or Portrait Master's pair
// (4c Face Generator / 4d Base Character; 4c and 4d swapped 2026-11-03, Q76 = 1) updates 7g by itself, the same as pressing 7e's green button
// (user, 2026-10-06 - the one exception to "only the green buttons change 7g"). 7g kept the face part
// of the mode it was last filled in: Portrait Master's marker while STEP 2 was on trained face left
// the Physical words out at Run. The STEP 7c WATCHER checks the result through switchCheck().
const SETTLE_MS = 3000;                 // a workflow that is still loading is not a switch
function switchState() {
  return { mode: String(widgetValue(firstNode("FreedomFaceSource"), "mode") ?? ""),
           pair: String(widgetValue(firstNode("FreedomPortraitUserPreset"), "active_of_pair") ?? "") };
}
function autoOnSwitch(node) {
  const now = switchState();
  const a = node.__auto || (node.__auto = { born: Date.now(), last: null });
  const trigNow = liveTrigger();
  if (Date.now() - a.born < SETTLE_MS || a.mode === undefined) { a.mode = now.mode; a.pair = now.pair; a.trig = trigNow; return; }
  // trigger words changed (a LoRA row on/off, a dial, the face shelf) with no mode switch: put the new
  // trigger words into 7j's Positive Summary Signal part, leaving everything else as its green buttons left it
  if (trigNow !== a.trig && now.mode === a.mode && now.pair === a.pair) {
    const was = a.trig; a.trig = trigNow;
    const parts = finalParts(node), live = liveParts();
    refreshTrigger(parts, live);
    setWidget(node, "final_parts", JSON.stringify(parts));
    markChanged(); node.__final?.render();
    const ok = cleanPart(finalParts(node).trig) === cleanPart(live.trig);
    a.last = { when: new Date().toLocaleTimeString(), what: `trigger words '${was || "none"}' -> '${trigNow || "none"}'`, err: ok ? null : "7k did not take the new trigger words" };
    return;
  }
  a.trig = trigNow;
  const what = [];
  if (now.mode !== a.mode) what.push(`STEP 2 ${a.mode || "(none)"} -> ${now.mode || "(none)"}`);
  if (now.pair !== a.pair) what.push(`Portrait Master pair ${a.pair || "(none)"} -> ${now.pair || "(none)"}`);
  a.mode = now.mode; a.pair = now.pair;
  if (!what.length) return;
  const err = updateFinal("physical");
  if (!err) markChanged();
  // confirm it really landed: 7g's face part and Physical part now match the boxes
  const parts = finalParts(node), live = liveParts();
  const landed = !err && cleanPart(parts.face) === cleanPart(live.face) && cleanPart(parts.physical) === cleanPart(live.physical);
  a.last = { when: new Date().toLocaleTimeString(), what: what.join("; "), err: err || (landed ? null : "7k did not take the new text") };
}
const MODE_WORDS = { trained_face: "trained face", random_face: "random face", off: "face off",
                     picture_conversion: "picture conversion (STEP 12; the prompt boxes here are not used)" };
// For the STEP 7c WATCHER: { text, err } or null when there is no 7g in this workflow.
function switchCheck() {
  const node = firstNode(FINAL_NODE);
  if (!node) return null;
  const parts = finalParts(node), live = liveParts();
  const mode = switchState().mode;
  const want = MODE_WORDS[mode] || mode || "(no STEP 2 box)";
  const has = pmInCharge(parts) ? "random face (Portrait Master's words)" : "trained face (her trigger word)";
  const last = node.__auto?.last;
  if (last?.err) return { text: `7k: PROBLEM - after ${last.what} at ${last.when}: ${last.err}.`, err: true };
  if (cleanPart(parts.face) !== cleanPart(live.face) || pmInCharge(parts) !== (mode === "random_face"))
    return { text: `7k: PROBLEM - 7k is still set for ${has} but STEP 2 is on ${want}; press 7h's button.`, err: true };
  if (mode === "random_face" && cleanPart(parts.physical) !== PM_MARKER)
    return { text: "7k: PROBLEM - 7k's Physical spot does not hold Portrait Master's words; press 7h's green button.", err: true };
  if (firstNode("FreedomCheckpointStartingWords") && cleanPart(parts.trig) !== cleanPart(live.trig))
    return { text: `7k: PROBLEM - the trigger words in 7k ('${parts.trig || "none"}') are not the ones shown in 7e ('${live.trig || "none"}'); press 7e's green button.`, err: true };
  const pmNote = mode === "random_face" ? " Portrait Master's words are in 7k's Physical spot." : "";
  return { text: (last ? `7k: updated by itself after ${last.what} at ${last.when}. Checked.`
                       : `7k: matches STEP 2 (${want}). Checked.`) + pmNote, err: false };
}
window.__freedomFinal = { update: updateFinal, liveParts, liveTrigger, switchCheck, triggerRows, triggerDisplay };

// The big green button under a prompt box.
function greenButton(node, name, key) {
  const root = el("div", { className: "fpsl-root" });
  const btn = el("button", { className: "fpsl-green", textContent: "Update the FINAL COMBINED PROMPT" });
  const msg = el("div", { className: "fpsl-status" });
  root.append(btn, msg);
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) root.addEventListener(ev, (e) => e.stopPropagation());
  // Under 7e in random face (user, 2026-10-06) the button reads Portrait Master's
  // dials now, puts the words in this box and so in 7g's Physical spot. (The box also follows every
  // Portrait Master dial change by itself; this is the "update now".)
  const pmMode = () => key === "physical" && widgetValue(firstNode("FreedomFaceSource"), "mode") === "random_face";
  const look = () => {
    const on = pmMode();
    if (btn.__pm === on) return;
    btn.__pm = on;
    btn.className = "fpsl-green";                // green like every other update button (user, 2026-11-02; was yellow)
    btn.textContent = on ? "Update now from Portrait Master's dials" : "Update the FINAL COMBINED PROMPT";
  };
  look();
  const timer = setInterval(() => { if (!node.graph) { clearInterval(timer); return; } look(); }, 500);
  btn.onclick = async () => {
    const pm = pmMode();
    if (pm && node.__fpmd) await node.__fpmd.refresh(true);
    const err = updateFinal(key);
    if (!err) { markChanged(); firstNode(FINAL_NODE)?.__final?.render(); }
    msg.textContent = err || (pm
      ? `done - Portrait Master's words are in this box and in the FINAL COMBINED PROMPT (${new Date().toLocaleTimeString()})`
      : `done - the FINAL COMBINED PROMPT now has this box's text (${new Date().toLocaleTimeString()})`);
    msg.className = "fpsl-status" + (err ? " bad" : "");
  };
  makeAdjustable(node, name, root);
  node.addDOMWidget(name, "div", root, { serialize: false, hideOnZoom: false });
}

// STEP 7j - the final box, its watcher line, and the Prompt Watcher field (7f until 2026-10-03, 7i until 2026-10-30).
function buildFinal(node) {
  const pw = widget(node, "final_parts");
  if (pw) {                                   // the saved parts field stays, hidden
    pw.type = "hidden"; pw.computeSize = () => [0, -4];
    whenTextarea(pw, (ta) => { const box = ta.closest(".dom-widget, .comfy-multiline-input") || ta; box.style.display = "none"; ta.style.display = "none"; });
  }
  const top = el("div", { className: "fpsl-root" });
  top.innerHTML = `<div class="fpsl-where">FINAL COMBINED PROMPT - what goes to the engine at Run</div>
    <div class="fpsl-status">Read-only. Only the green buttons change it. Order: the Positive Summary Signal first (the model's text, trigger words, your words - its box and the overflow box beneath it), then three parts in the order picked with the numbered buttons below: looks (Physical Description - Portrait Master's words in random-face mode), actions (Actions and poses) and camera (Camera, framing, lighting, scene).</div>
    <div class="ffinal-text"></div>
    <div class="fpsl-where ffinal-neg-head">DON'T WANT - sent to the engine at Run as the don't-want prompt: STEP 7i Negative Summary Signal (and its overflow box), then STEP 7j Don't-want Prompt (from their green buttons)</div>
    <div class="ffinal-text ffinal-neg"></div>`;
  const text = top.querySelector(".ffinal-text");
  const negText = top.querySelector(".ffinal-neg");
  const negHead = top.querySelector(".ffinal-neg-head");
  // Closed to the mouse and keyboard: no clicking in, no selecting, no typing. A
  // plain block with no tabindex can never take the cursor.
  for (const ev of ["mousedown", "pointerdown", "keydown", "focus", "selectstart", "copy", "cut", "paste", "contextmenu", "dblclick"])
    for (const t of [text, negText]) t.addEventListener(ev, (e) => { e.preventDefault(); e.stopPropagation(); }, true);
  makeAdjustable(node, "freedom_parts_final_text", top, 120);
  node.addDOMWidget("freedom_parts_final_text", "div", top, { serialize: false, hideOnZoom: false });

  // Six numbered order buttons right under the final box, three rows of two (user, 2026-11-09, Q144 = 4: "Replace
  // the one button with Six buttons, three rows, labeled AND numbered"), with a tick box flush above the first row:
  // ticked, one Run makes all six orders (six times the pictures set in STEP 8b, all with the same seed). The button
  // in use is green; the rest keep the old button's blue. Saved with the workflow, in the final box's own saved parts
  // ("order" 1-6, "all_orders"). Replaces the blue "Switch the order" button (2026-10-02).
  const swap = el("div", { className: "fpsl-root ford" });
  const allBox = el("input", { type: "checkbox", className: "ford-tick" });
  const allRow = el("label", { className: "ford-all" }, [allBox,
    el("span", { textContent: "Make all six orders in one Run (six times the number of pictures set in STEP 8b, all with the same seed)" })]);
  const grid = el("div", { className: "ford-grid" });
  const orderBtns = Object.keys(ORDER_KEYS).map((k) => {
    const n = Number(k);
    const b = el("button", { className: "fpsl-blue ford-btn", textContent: `${n}  -  ${ORDER_WORDS[n]}` });
    b.onclick = () => {
      const parts = finalParts(node);
      parts.order = n;
      setWidget(node, "final_parts", JSON.stringify(parts));
      markChanged();
      node.__final?.render();
    };
    grid.append(b);
    return b;
  });
  const swapLine = el("div", { className: "fpsl-status" });
  // the tick box and the buttons share one wrapper with no space between them, so the tick box sits flush on the first row
  swap.append(el("div", { className: "ford-head" }, [allRow, grid]), swapLine);
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) swap.addEventListener(ev, (e) => e.stopPropagation());
  allBox.onchange = () => {
    const parts = finalParts(node);
    if (allBox.checked) parts.all_orders = true; else delete parts.all_orders;
    setWidget(node, "final_parts", JSON.stringify(parts));
    markChanged();
    node.__final?.render();
  };
  const showOrder = () => {
    const parts = finalParts(node), n = orderNum(parts), all = parts.all_orders === true;
    orderBtns.forEach((b, i) => { b.className = (i + 1 === n ? "fpsl-green" : "fpsl-blue") + " ford-btn"; });
    if (allBox.checked !== all) allBox.checked = all;
    swapLine.textContent = all
      ? `The tick box is on: one Run makes all six orders, 1 to 6, each with the number of pictures set in STEP 8b. `
        + `With the tick box off, Run uses order ${n} (${ORDER_WORDS[n]}).`
      : `Order now: ${n} - ${ORDER_WORDS[n]}. The Positive Summary Signal always comes first.`;
  };
  makeAdjustable(node, "freedom_parts_final_order", swap, 60);
  node.addDOMWidget("freedom_parts_final_order", "div", swap, { serialize: false, hideOnZoom: false });

  const watch = el("div", { className: "fpsl-root" });
  const line = el("div", { className: "ffinal-watch" });
  watch.append(el("div", { className: "fpsl-where", textContent: "WATCHER - is every box in the final prompt?" }), line);
  makeAdjustable(node, "freedom_parts_final_watch", watch, 50);
  node.addDOMWidget("freedom_parts_final_watch", "div", watch, { serialize: false, hideOnZoom: false });

  const pwBox = el("div", { className: "fpsl-root" });
  pwBox.innerHTML = `<div class="fpsl-where">PROMPT WATCHER - what the engine got on the last run</div>
    <textarea class="ffinal-last" readonly placeholder="Run a picture to see here exactly what the engine got."></textarea>`;
  for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) pwBox.addEventListener(ev, (e) => e.stopPropagation());
  makeAdjustable(node, "freedom_parts_final_last", pwBox, 90);
  if (!node.properties?.freedom_heights?.freedom_parts_final_last) { pwBox.style.height = "160px"; pwBox.__applied = 160; }
  node.addDOMWidget("freedom_parts_final_last", "div", pwBox, { serialize: false, hideOnZoom: false });

  const render = () => {
    const parts = finalParts(node);
    const joined = joinParts(parts);
    text.textContent = joined || "(empty - press a green button on a prompt box)";
    text.classList.toggle("empty", !joined);
    const hasNeg = !!(firstNode(NEGATIVE_NODE) || firstNode(NEG_SIGNAL_NODE));
    negHead.style.display = negText.style.display = hasNeg ? "" : "none";
    const neg = joinNegative(parts);
    negText.textContent = neg || "(empty - press the green buttons on STEP 7i Negative Summary Signal and STEP 7j Don't-want Prompt)";
    negText.classList.toggle("empty", !neg);
    showOrder();
  };
  const check = () => {
    const parts = finalParts(node), live = liveParts();
    const stale = watchedKeys().filter((k) => cleanPart(parts[k]) !== cleanPart(live[k]));
    if (!stale.length) { line.textContent = "Up to date - the final prompt matches every box."; line.className = "ffinal-watch ok"; return; }
    // Only her trigger word changed inside the Positive Summary Signal part? Any green button fixes that.
    const t = { ...parts }; refreshTrigger(t, live);
    const onlyTrigger = cleanPart(t.front) === cleanPart(live.front);
    // one note for everything any green button fixes (her trigger word / Portrait Master's slot)
    const anyBtn = stale.filter((k) => k === "face" || (k === "front" && onlyTrigger));
    const tips = (anyBtn.length ? ["her trigger word / Portrait Master changed - press any green button"] : [])
      .concat(stale.filter((k) => !anyBtn.includes(k)).map((k) => `${PART_NAMES[k]} changed - press its green button`));
    line.textContent = "Out of date: " + tips.join("; ") + ".";
    line.className = "ffinal-watch bad";
  };
  node.__final = { render, check, last: pwBox.querySelector(".ffinal-last") };
  render(); check();
  const timer = setInterval(() => { if (!node.graph) { clearInterval(timer); return; } autoOnSwitch(node); render(); check(); }, 500);
}

// --------------------------------------------------------------------------- //
// registration
// --------------------------------------------------------------------------- //
async function refreshEverything() {
  await Promise.all([reloadPrompts(), reloadPhrases(), reloadParts(), loadTriggers()]);
  attachToPromptBox();
  refreshAll();
}

app.registerExtension({
  name: "freedom.prompt_slots",

  async setup() {
    // The Prompt Watcher field in STEP 7g: what the engine got on the last run.
    const { api } = await import("../../scripts/api.js");
    api.addEventListener("executed", ({ detail }) => {
      const out = detail?.output || {};
      const n = app.graph?.getNodeById?.(Number(detail?.node));
      if (out.finished_prompt && n?.comfyClass === FINAL_NODE && n.__final) {
        const ords = out.finished_orders || [];
        const many = out.finished_prompt.length > 1;
        n.__final.last.value = out.finished_prompt
          .map((t, i) => (ords[i] ? `ORDER ${ords[i]} (${ORDER_WORDS[ords[i]] || ""}): ` : "") + (t ?? ""))
          .join(many ? "\n\n" : "") +
          (out.finished_negative ? "\n\nDON'T WANT: " + (out.finished_negative[0] ?? "") : "");
      }
    });
  },

  async nodeCreated(node) {
    const cls = node.comfyClass || node.type;
    if (cls === SCENE_NODE || cls === ACTIONS_NODE || cls === PHYSICAL_NODE || cls === NEGATIVE_NODE) {
      installCss();
      const spec = cls === SCENE_NODE ? SCENE_SPEC : cls === ACTIONS_NODE ? ACTIONS_SPEC
        : cls === PHYSICAL_NODE ? PHYSICAL_SPEC : NEGATIVE_SPEC;
      if (spec.shelfTitle) {
        // The shelf's title, at the very top, above the slot dial (user, 2026-09-30).
        const head = el("div", { className: "fpsl-shelf-title", textContent: spec.shelfTitle });
        node.addDOMWidget(`freedom_parts_${spec.kind}_heading`, "div", head, { serialize: false, hideOnZoom: false });
      }
      buildPartsSection(node, spec);
      if (spec.finalKey) greenButton(node, `freedom_parts_${spec.kind}_update`, spec.finalKey);
      // Reading order: dial, name, saved window, shelf buttons, the box, green button.
      // (The two hidden real fields keep their nodes.py order, which is what is saved.)
      const want = [`freedom_parts_${spec.kind}_heading`, spec.slot, spec.name, spec.saved, `freedom_parts_${spec.kind}_window`,
        `freedom_parts_${spec.kind}_buttons`, spec.box, `freedom_parts_${spec.kind}_box`,
        `freedom_parts_${spec.kind}_update`];
      node.widgets.sort((a, b) => {
        const ia = want.indexOf(a.name), ib = want.indexOf(b.name);
        return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib);
      });
      keepPanelsOutOfSavedValues(node);
      setTimeout(refreshEverything, 0);
      return;
    }
    if (cls === FINAL_NODE) {
      installCss();
      buildFinal(node);
      keepPanelsOutOfSavedValues(node);
      return;
    }
    if (cls !== PROMPT_NODE && cls !== PHRASE_NODE && cls !== PARTS_NODE) return;
    installCss();
    if (cls === PARTS_NODE) {
      // Built at once, not later: the button panels sit in the MIDDLE of the
      // widget list (under each window), and they must be in place before a
      // saved workflow's values are poured back in.
      PART_SPECS.forEach((s) => buildPartsSection(node, s));
      keepPanelsOutOfSavedValues(node);
      setTimeout(refreshEverything, 0);
      return;
    }
    setTimeout(() => {
      if (cls === PROMPT_NODE) buildPromptPanel(node);
      else buildPhrasePanel(node);
      refreshEverything();
    }, 0);
  },

  // Runs once the whole workflow is on the canvas and the wires are joined up,
  // which is the earliest moment we can follow a wire to find your prompt box.
  async afterConfigureGraph() {
    setTimeout(refreshEverything, 100);
  },
});
