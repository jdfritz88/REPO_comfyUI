// ==========================================================================
// FREEDOM SYSTEM - two buttons on ComfyUI's Run bar (user, 2026-12-02: "can we MOVE it to this bar? We also need a
// favorite nodes drop down where i can add my favorite nodes"; Q243 = 1, favorite boxes in the workflow).
//
// "Jump": opens a small panel with a field and Go. Type a box's label (the number and letters at the start of its
// title, for example 12ef) or a group number (12); Enter or Go slides the canvas there (a box is also selected), then
// the panel closes. A wrong entry says why and the field blinks (node_jump.js jumpTo, Q247 = 1).
// "Favorites": opens a list of this workflow's favorite boxes. "Add the selected box" puts the box(es) selected
// on the canvas into the list. A click on a favorite slides the canvas to it and selects it. The x on a row asks
// for a second press within 5 seconds, then removes it. Each workflow has its own list, saved on the server
// (/freedom/favorites/..., __init__.py) the moment Add or Remove is pressed; the workflow file is never written.
// The buttons go through ComfyUI's own add-on button list for the Run bar (actionBarButtons), which takes buttons
// only, so each one opens its panel under itself. Only the view moves; nothing in the workflow changes.
// ==========================================================================
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { jumpTo, showNode } from "./node_jump.js";

const CSS = `
.frb-panel{position:fixed;z-index:10000;min-width:300px;max-width:520px;box-sizing:border-box;padding:10px;
  background:#1f2326;border:1px solid #4a5258;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.5);
  font:13px/1.4 system-ui,Segoe UI,sans-serif;color:#ddd}
.frb-title{font-weight:700;color:#cde3ff;margin-bottom:8px}
.frb-row{display:flex;align-items:center;gap:8px}
.frb-row input{flex:1;min-width:0;box-sizing:border-box;background:#111;color:#eee;border:1px solid #555;border-radius:3px;
  padding:5px 8px;font:16px system-ui,Segoe UI,sans-serif}
.frb-go,.frb-add{background:#2e7d32;color:#fff;border:0;border-radius:4px;padding:6px 16px;font:700 13px system-ui,Segoe UI,sans-serif;cursor:pointer}
.frb-go:hover,.frb-add:hover{filter:brightness(1.2)}
.frb-say{min-height:18px;margin-top:6px;color:#9bd1a0;overflow-wrap:anywhere}
.frb-say.bad{color:#ff9a8a}
.frb-list{display:flex;flex-direction:column;gap:4px;margin-top:8px;max-height:60vh;overflow:auto}
.frb-fav{display:flex;align-items:stretch;gap:4px}
.frb-open{flex:1;min-width:0;text-align:left;background:#2b3135;color:#eee;border:1px solid #3c454b;border-radius:4px;
  padding:6px 8px;font:13px system-ui,Segoe UI,sans-serif;cursor:pointer;overflow-wrap:anywhere}
.frb-open:hover{background:#354047}
.frb-open.gone{color:#999;font-style:italic}
.frb-del{flex:none;background:#3a2b2b;color:#ffb4a8;border:1px solid #5a3c3c;border-radius:4px;padding:0 10px;cursor:pointer;
  font:700 13px system-ui,Segoe UI,sans-serif}
.frb-del.again{background:#8b2d22;color:#fff}
.frb-empty{color:#aaa;font-style:italic;margin-top:8px}
@keyframes frb-blink{0%,100%{box-shadow:none}50%{box-shadow:0 0 0 3px #ffd54a;border-color:#ffd54a}}
.frb-blink{animation:frb-blink .45s 3}
`;
function css() {
  let s = document.getElementById("frb-css");
  if (!s) { s = document.createElement("style"); s.id = "frb-css"; document.head.appendChild(s); }
  s.textContent = CSS;
}

let open = null;   // { kind, el, button }
function closePanel() {
  if (!open) return;
  open.el.remove();
  document.removeEventListener("pointerdown", outside, true);
  document.removeEventListener("keydown", escKey, true);
  open = null;
}
function outside(e) { if (open && !open.el.contains(e.target) && !open.button.contains(e.target)) closePanel(); }
function escKey(e) { if (e.key === "Escape") closePanel(); }

function showPanel(kind, button, el) {
  const again = open && open.kind === kind;
  closePanel();
  if (again) return null;              // a second click on the same button closes its panel
  css();
  el.classList.add("frb-panel");
  document.body.appendChild(el);
  const r = button.getBoundingClientRect();
  const w = el.offsetWidth;
  el.style.top = `${Math.round(r.bottom + 6)}px`;
  el.style.left = `${Math.round(Math.max(8, Math.min(r.left, window.innerWidth - w - 8)))}px`;
  for (const ev of ["keydown", "keyup", "wheel"]) el.addEventListener(ev, (e) => e.stopPropagation());
  open = { kind, el, button };
  document.addEventListener("pointerdown", outside, true);
  document.addEventListener("keydown", escKey, true);
  return el;
}

function blink(el) { el.classList.remove("frb-blink"); void el.offsetWidth; el.classList.add("frb-blink"); }
function make(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }

// ---------------------------------------------------------------- Jump
function openJump(event) {
  const el = make("div");
  el.append(make("div", "frb-title", "Jump to a box label or a group"));
  const row = make("div", "frb-row");
  const input = make("input");
  // the phone's normal keyboard with a "Go" key (its number pad has no Enter key, so the jump could not start)
  input.type = "text"; input.enterKeyHint = "go"; input.autocomplete = "off"; input.placeholder = "for example 12ef";
  input.spellcheck = false; input.setAttribute("autocapitalize", "off"); input.setAttribute("autocorrect", "off");
  const go = make("button", "frb-go", "Go"); go.type = "button";
  go.title = "Slide the canvas to the box with this label (12ef) and select it, or to a group (12). Only the view moves.";
  row.append(input, go);
  const say = make("div", "frb-say");
  el.append(row, say);
  const jump = () => {
    const r = jumpTo(input.value);
    if (r.ok) return closePanel();
    say.textContent = r.text; say.classList.add("bad");
    blink(input); input.focus();
  };
  go.addEventListener("click", jump);
  input.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); jump(); } });
  if (showPanel("jump", event.currentTarget, el)) input.focus();
}

// ---------------------------------------------------------------- Favorites
function workflowPath() { return app.extensionManager?.workflow?.activeWorkflow?.path || ""; }
function workflowName(p) { return String(p).replace(/^workflows\//, "").replace(/\.json$/i, ""); }

async function loadFavs(path) {
  const r = await api.fetchApi(`/freedom/favorites/list?workflow=${encodeURIComponent(path)}`);
  const d = await r.json();
  if (!d.ok) throw new Error(d.error || "the server did not give the list");
  return d.favorites;
}
async function saveFavs(path, favorites) {
  const r = await api.fetchApi("/freedom/favorites/save", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ workflow: path, favorites }),
  });
  const d = await r.json();
  if (!d.ok) throw new Error(d.error || "the server did not save the list");
  return d.favorites;
}

async function openFavorites(event) {
  const path = workflowPath();
  const el = make("div");
  const title = make("div", "frb-title", path ? `Favorite boxes in ${workflowName(path)}` : "Favorite boxes");
  const add = make("button", "frb-add", "Add the selected box"); add.type = "button";
  add.title = "Select one or more boxes on the canvas, then press this to put them in this workflow's list.";
  const say = make("div", "frb-say");
  const list = make("div", "frb-list");
  el.append(title, add, say, list);
  if (!showPanel("favorites", event.currentTarget, el)) return;

  const tell = (text, bad) => { say.textContent = text || ""; say.classList.toggle("bad", !!bad); };
  if (!path) { tell("No workflow is open, so there is no list to show.", true); return; }

  let favs = [];
  const draw = () => {
    list.replaceChildren();
    if (!favs.length) {
      list.append(make("div", "frb-empty", "No favorite boxes yet. Select a box on the canvas and press Add the selected box."));
      return;
    }
    for (const f of favs) {
      const node = app.graph?.getNodeById?.(f.id);
      const row = make("div", "frb-fav");
      const btn = make("button", "frb-open"); btn.type = "button";
      if (node) {
        btn.textContent = node.title || node.type;
        btn.title = "Slide the canvas to this box and select it.";
        btn.addEventListener("click", () => { const r = showNode(node); if (r.ok) closePanel(); else tell(r.text, true); });
      } else {
        btn.classList.add("gone");
        btn.textContent = `${f.title ? `"${f.title}"` : "This box"} is not in this workflow any more.`;
        btn.addEventListener("click", () => tell(`${f.title || "This box"} is not in this workflow any more. Press its x twice to take it off the list.`, true));
      }
      const del = make("button", "frb-del", "x"); del.type = "button";
      del.title = "Take this box off the list (press twice).";
      let armed = 0, timer = 0;
      del.addEventListener("click", async () => {
        if (!armed || Date.now() - armed > 5000) {
          armed = Date.now(); del.classList.add("again"); del.textContent = "Press again to remove";
          clearTimeout(timer);
          timer = setTimeout(() => { armed = 0; del.classList.remove("again"); del.textContent = "x"; }, 5000);
          return tell(`Press the button again within 5 seconds to take ${f.title || "this box"} off the list.`);
        }
        clearTimeout(timer);
        if (busy) return tell("Still saving the last change; press again in a moment.", true);
        busy = true;
        try {
          favs = await saveFavs(path, favs.filter((x) => x.id !== f.id));
          tell(`${f.title || "The box"} is off the list.`);
        } catch (e) { tell(`${f.title || "The box"} could not be taken off the list: ${e.message}.`, true); }
        finally { busy = false; }
        draw();
      });
      row.append(btn, del);
      list.append(row);
    }
  };

  let busy = false;   // one save at a time, so a quick second press sees the list the first one saved
  add.addEventListener("click", async () => {
    if (busy) return tell("Still saving the last change; press again in a moment.", true);
    busy = true;
    try { await addPicked(); } finally { busy = false; }
  });
  async function addPicked() {
    const picked = Object.values(app.canvas?.selected_nodes || {});
    if (!picked.length) { tell("No box is selected. Click a box on the canvas first, then press Add the selected box.", true); return blink(add); }
    // ComfyUI keeps box numbers as text ("263") in this version; the list keeps them as numbers
    const known = new Set(favs.map((f) => Number(f.id)));
    const fresh = picked.filter((n) => !known.has(Number(n.id)));
    if (!fresh.length) { tell(picked.length === 1 ? `${picked[0].title || picked[0].type} is already in the list.` : "These boxes are already in the list.", true); return blink(add); }
    try {
      favs = await saveFavs(path, favs.concat(fresh.map((n) => ({ id: Number(n.id), title: n.title || n.type }))));
      tell(fresh.length === 1 ? `Added ${fresh[0].title || fresh[0].type}.` : `Added ${fresh.length} boxes.`);
    } catch (e) { tell(`The list could not be saved: ${e.message}.`, true); }
    draw();
  }

  try { favs = await loadFavs(path); }
  catch (e) { tell(`The list could not be read: ${e.message}.`, true); }
  draw();
}

app.registerExtension({
  name: "freedom.run_bar",
  actionBarButtons: [
    { icon: "icon-[lucide--crosshair] size-4", label: "Jump", tooltip: "Jump to a node number", onClick: openJump },
    { icon: "icon-[lucide--star] size-4", label: "Favorites", tooltip: "Favorite boxes in this workflow", onClick: openFavorites },
  ],
});
