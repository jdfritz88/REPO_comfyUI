// ==========================================================================
// FREEDOM SYSTEM - Jump (user, 2026-12-01: "create a node box that has a field that allows me to type in a node
// number and it jumps to that node"). Since 2026-12-02 the jump is a Run bar button (run_bar.js); this file also keeps
// it as a box (FreedomNodeJump).
//
// What you type (user, 2026-12-02, Q247 = 1: "I wanna be able to type the actual note number like 12 EF"):
// - a box's label, the number and letters at the start of its title ("12ef  -  Compare ..."): the canvas slides so
//   that box is in the middle and the box is selected. Spaces, capitals and a typed "STEP" do not matter.
// - a number alone ("12"): the canvas slides to the top of that group's frame ("Group 12 - ...").
// ComfyUI's hidden box numbers are not used here (the plumbing boxes have no letter, so Jump cannot reach them).
// Nothing in the workflow changes: only the view moves. A wrong entry says why and the field blinks (house rule:
// buttons are never disabled; a refused click says why and blinks the field it works on).
// The Favorites list (run_bar.js) keeps its boxes by ComfyUI's box number and slides to them with showNode().
// ==========================================================================
import { app } from "../../scripts/app.js";

const CSS = `
.fnj-root{display:flex;flex-direction:column;gap:6px;box-sizing:border-box;padding:6px;font:13px/1.4 system-ui,Segoe UI,sans-serif;color:#ddd}
.fnj-row{display:flex;align-items:center;gap:8px}
.fnj-row label{color:#cde3ff;font-weight:700}
.fnj-row input{width:140px;box-sizing:border-box;background:#111;color:#eee;border:1px solid #555;border-radius:3px;padding:5px 8px;font:16px system-ui,Segoe UI,sans-serif}
.fnj-row button{background:#2e7d32;color:#fff;border:0;border-radius:4px;padding:6px 18px;font:700 13px system-ui,Segoe UI,sans-serif;cursor:pointer}
.fnj-row button:hover{filter:brightness(1.2)}
.fnj-say{min-height:18px;color:#9bd1a0;overflow-wrap:anywhere}
.fnj-say.bad{color:#ff9a8a}
@keyframes fnj-blink{0%,100%{box-shadow:none}50%{box-shadow:0 0 0 3px #ffd54a;border-color:#ffd54a}}
.fnj-row input.blink{animation:fnj-blink .45s 3}
`;
function css() {
  let s = document.getElementById("fnj-css");
  if (!s) { s = document.createElement("style"); s.id = "fnj-css"; document.head.appendChild(s); }
  s.textContent = CSS;
}

// The label at the start of a box title: "12ef  -  Compare ..." -> "12ef" (older workflows: "STEP 12ef  -  ...").
// A title whose number has no letter right after it ("10 GATE 1 of 3") has no label.
const labelOf = (node) => (String(node?.title || "").match(/^\s*(?:STEP\s+)?(\d{1,3}[a-z]+)(?![a-z0-9])/i)?.[1] || "").toLowerCase();
// A group frame's number: "Group 12 - picture conversion" -> "12" (older workflows: "STEP 12 - ...").
const groupNumberOf = (g) => String(g?.title || "").match(/^\s*(?:Group|STEP)\s+(\d+)(?!\d|[a-z])/i)?.[1] || "";

// What was typed, made plain: "Step 12 EF" -> "12ef", "group 12" -> "12".
const plain = (raw) => String(raw ?? "").toLowerCase().replace(/\s+/g, "").replace(/^(?:step|group)/, "");

// Slides the canvas to what was typed (a box label or a group number). Used by the box below and by the Run bar's
// Jump button (run_bar.js). Returns { ok, text } for the message line.
export function jumpTo(raw) {
  const t = plain(raw);
  if (!t) return { ok: false, text: "Type a box label, for example 12ef, or a group number, for example 12." };
  if (/^\d+$/.test(t)) {
    const n = String(parseInt(t, 10));
    const g = (app.graph?._groups || app.graph?.groups || []).find((x) => groupNumberOf(x) === n);
    if (!g) return { ok: false, text: `This workflow has no Group ${n}.` };
    return showGroup(g);
  }
  if (!/^\d+[a-z]+$/.test(t)) return { ok: false, text: "Type a box label (the number and letters at the start of its title, for example 12ef) or a group number, for example 12." };
  const hits = (app.graph?._nodes || []).filter((x) => labelOf(x) === t);
  if (!hits.length) return { ok: false, text: `This workflow has no box labeled ${t}.` };
  const r = showNode(hits[0]);
  if (hits.length > 1) r.text += ` (${hits.length} boxes carry this label; this is the first.)`;
  return r;
}

// Slides the canvas so the top-left corner of a group's frame sits near the top-left of the screen.
function showGroup(g) {
  const c = app.canvas, ds = c?.ds;
  const b = g._bounding || g.bounding || (g.pos && g.size ? [g.pos[0], g.pos[1], g.size[0], g.size[1]] : null);
  if (!b || !ds) return { ok: false, text: "The canvas is not ready yet; try again in a moment." };
  c.deselectAll?.();
  ds.offset[0] = 40 / ds.scale - b[0];
  ds.offset[1] = 40 / ds.scale - b[1];
  c.setDirty?.(true, true);
  return { ok: true, text: `Jumped to ${g.title}.` };
}

// Slides the canvas to this box and selects it. Used by jumpTo() and by the Run bar's Favorites list.
export function showNode(target) {
  if (!target) return { ok: false, text: "That box is not in this workflow." };
  const id = target.id;
  const c = app.canvas;
  c.deselectAll?.();
  c.selectNode?.(target);
  // Centre on what is drawn: a collapsed box is only its title bar (boundingRect follows that). A box taller than
  // the screen is placed with its title bar near the top, so the title is always in view.
  const b = target.boundingRect, ds = c.ds, el = c.canvas;
  if (b && ds && el?.clientWidth) {
    const s = ds.scale, cw = el.clientWidth, ch = el.clientHeight;
    const cy = b[3] * s > ch - 80 ? b[1] + (ch / 2 - 40) / s : b[1] + b[3] / 2;
    ds.offset[0] = cw / (2 * s) - (b[0] + b[2] / 2);
    ds.offset[1] = ch / (2 * s) - cy;
  } else {
    c.centerOnNode?.(target);
  }
  c.setDirty?.(true, true);
  const folded = target.flags?.collapsed ? " It is collapsed: click the dot at the left of its title bar to open it." : "";
  return { ok: true, text: `Jumped to ${target.title || target.type}.${folded}`, node: target, id };
}

function build() {
  const root = document.createElement("div"); root.className = "fnj-root";
  const row = document.createElement("div"); row.className = "fnj-row";
  const label = document.createElement("label"); label.textContent = "Box label or group";
  const input = document.createElement("input");
  // the phone's normal keyboard with a "Go" key (its number pad has no Enter key, so the jump could not start)
  input.type = "text"; input.enterKeyHint = "go"; input.autocomplete = "off"; input.placeholder = "for example 12ef";
  input.spellcheck = false; input.setAttribute("autocapitalize", "off"); input.setAttribute("autocorrect", "off");
  const go = document.createElement("button"); go.type = "button"; go.textContent = "Go";
  go.title = "Slide the canvas to the box with this label (12ef) and select it, or to a group (12). Only the view moves.";
  row.append(label, input, go);
  const say = document.createElement("div"); say.className = "fnj-say";
  root.append(row, say);

  const tell = (text, bad) => { say.textContent = text; say.classList.toggle("bad", !!bad); };
  const blink = () => { input.classList.remove("blink"); void input.offsetWidth; input.classList.add("blink"); input.focus(); };

  function jump() {
    const r = jumpTo(input.value);
    tell(r.text, !r.ok);
    if (!r.ok) blink();
  }
  go.addEventListener("click", jump);
  input.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); jump(); } });

  // the canvas must not act on clicks and keys meant for this box; the wheel zooms the canvas as everywhere else
  for (const ev of ["pointerdown", "contextmenu", "keydown", "keyup", "dblclick"]) root.addEventListener(ev, (e) => e.stopPropagation());
  root.addEventListener("wheel", (e) => { e.preventDefault(); e.stopPropagation(); app.canvas?.processMouseWheel?.(e); }, { passive: false });
  return root;
}

app.registerExtension({
  name: "freedom.node_jump",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData?.name !== "FreedomNodeJump") return;
    css();
    const onCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      onCreated?.apply(this, arguments);
      const root = build();
      const dw = this.addDOMWidget("freedom_node_jump", "FREEDOM_NODE_JUMP", root,
        { serialize: false, hideOnZoom: false, getMinHeight: () => root.scrollHeight + 8 });
      dw.serialize = false;
    };
  },
});
