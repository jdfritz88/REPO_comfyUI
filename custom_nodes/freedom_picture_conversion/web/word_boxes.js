// ==========================================================================
// FREEDOM SYSTEM - STEP 12's word boxes: one box per job, many text fields in it (user, 2026-11-24:
// "Combine the multiline nodes into one node with many boxes, each box having the ability to resize by width and
// length", grouped by job: photo first pass, photo second pass, story scenes, hair job, spring fashion set).
//
// The server side (../__init__.py, WORD_BOXES) gives each job's box one text setting per field. This panel shows
// every field with its label and a corner to drag: the corner changes that field's width and height, and nothing
// else. The sizes are kept with the workflow (properties.freedom_box_sizes), the words in the box's own settings
// (hidden here, saved and sent at Run as always). Each field's role tag is written into
// properties.freedom_ddlc_roles, in field order, for the batch scripts that read the saved workflow.
//
// wordBox(role) is how the other scripts of this folder find a field (templates_panel.js, spring_run.js).
// ==========================================================================
import { app } from "../../scripts/app.js";

const CSS = `
.fwb-root{display:flex;flex-wrap:wrap;align-items:flex-start;gap:8px;font:12px/1.4 system-ui,Segoe UI,sans-serif;
  color:#ddd;box-sizing:border-box;padding:2px}
.fwb-box{position:relative;display:flex;flex-direction:column;gap:4px;box-sizing:border-box;max-width:100%;
  background:#1c1c1c;border:1px solid #444;border-radius:6px;padding:6px 6px 16px}
.fwb-box label{color:#cde3ff;font-weight:700;overflow-wrap:anywhere}
.fwb-box textarea{width:100%;box-sizing:border-box;resize:none;background:#111;color:#eee;border:1px solid #555;
  border-radius:3px;padding:4px 6px;font:12px/1.4 system-ui,Segoe UI,sans-serif}
.fwb-grip{position:absolute;right:0;bottom:0;width:18px;height:18px;cursor:nwse-resize;touch-action:none;
  background:linear-gradient(135deg,transparent 50%,#8ab 50%,#8ab 58%,transparent 58%,transparent 70%,#8ab 70%,#8ab 78%,transparent 78%)}
.fwb-grip:hover{filter:brightness(1.6)}
`;
function css() {
  let s = document.getElementById("fwb-css");
  if (!s) { s = document.createElement("style"); s.id = "fwb-css"; document.head.appendChild(s); }
  s.textContent = CSS;
}

const MIN_W = 250, MIN_H = 40, START = [700, 150], GRID = 10;
const snap = (v) => Math.round(v / GRID) * GRID;
// tells ComfyUI's own change check to look again, so the workflow's tab shows that there is something to save
const changed = () => app.extensionManager?.workflow?.activeWorkflow?.changeTracker?.checkState?.();

class Panel {
  constructor(node, fields) {
    this.node = node;
    this.fields = fields.map((f) => ({ ...f }));        // {role, name, label} + widget, box, ta
    const root = this.root = document.createElement("div");
    root.className = "fwb-root";
    this.fields.forEach((f, i) => {
      f.widget = (node.widgets || []).find((w) => w.name === f.name);
      if (f.widget) {                                      // the real setting steps back; this panel shows it
        f.widget.type = "hidden";
        f.widget.options = f.widget.options || {};
        f.widget.options.hidden = true;
        f.widget.computeSize = () => [0, -4];
        f.widget.callback = (v) => { if (f.ta.value !== String(v ?? "")) f.ta.value = String(v ?? ""); };
      }
      f.box = document.createElement("div"); f.box.className = "fwb-box"; f.box.dataset.name = f.name;
      const label = document.createElement("label"); label.textContent = `${i + 1}. ${f.label}`;
      f.ta = document.createElement("textarea"); f.ta.spellcheck = false;
      f.ta.addEventListener("input", () => { if (f.widget) f.widget.value = f.ta.value; });
      f.ta.addEventListener("change", changed);
      const grip = document.createElement("div"); grip.className = "fwb-grip";
      grip.title = "Drag this corner to make this text field wider, narrower, taller or shorter.";
      grip.addEventListener("pointerdown", (e) => this.drag(e, f, grip));
      f.box.append(label, f.ta, grip);
      root.appendChild(f.box);
    });
    for (const ev of ["pointerdown", "contextmenu", "keydown", "keyup", "dblclick"]) root.addEventListener(ev, (e) => e.stopPropagation());
    // the wheel scrolls a text field that has more words than fit; anywhere else it zooms the canvas as usual
    root.addEventListener("wheel", (e) => {
      const t = e.target;
      if (t.tagName === "TEXTAREA" && t.scrollHeight > t.clientHeight && !e.ctrlKey) { e.stopPropagation(); return; }
      e.preventDefault(); e.stopPropagation();
      app.canvas?.processMouseWheel?.(e);
    }, { passive: false });
    this.read();
  }

  sizes() { return (this.node.properties = this.node.properties || {}).freedom_box_sizes || {}; }

  // the saved workflow -> the panel: role tags for the batch scripts, each field's words and size
  read() {
    const p = this.node.properties = this.node.properties || {};
    p.freedom_ddlc_roles = this.fields.map((f) => f.role);
    const saved = this.sizes();
    for (const f of this.fields) {
      f.ta.value = String(f.widget?.value ?? "");
      const [w, h] = Array.isArray(saved[f.name]) ? saved[f.name] : START;
      f.box.style.width = Math.max(MIN_W, w) + "px";
      f.ta.style.height = Math.max(MIN_H, h) + "px";
    }
  }

  drag(e, f, grip) {
    e.preventDefault(); e.stopPropagation();
    grip.setPointerCapture(e.pointerId);
    const node = this.node, x0 = e.clientX, y0 = e.clientY, w0 = f.box.offsetWidth, h0 = f.ta.offsetHeight;
    const room = this.root.clientWidth, nodeW0 = node.size[0];
    const move = (m) => {
      const sc = app.canvas?.ds?.scale || 1;
      const w = Math.max(MIN_W, snap(w0 + (m.clientX - x0) / sc)), h = Math.max(MIN_H, snap(h0 + (m.clientY - y0) / sc));
      if (w > room) node.setSize([nodeW0 + (w - room), node.size[1]]);     // the box grows so the field is never cut
      f.box.style.width = w + "px"; f.ta.style.height = h + "px";
      node.setDirtyCanvas?.(true, true);
    };
    const up = () => {
      grip.removeEventListener("pointermove", move); grip.removeEventListener("pointerup", up);
      grip.removeEventListener("pointercancel", up);
      const p = node.properties = node.properties || {};
      p.freedom_box_sizes = { ...(p.freedom_box_sizes || {}), [f.name]: [f.box.offsetWidth, f.ta.offsetHeight] };
      this.fit(true);
      changed();
    };
    grip.addEventListener("pointermove", move); grip.addEventListener("pointerup", up); grip.addEventListener("pointercancel", up);
  }

  // the box is as tall as its fields need: never shorter (a field would be cut), and after a drag not taller either
  fit(exact) {
    requestAnimationFrame(() => {
      const need = this.node.computeSize?.()[1] || 0;
      if (need && (exact ? Math.abs(this.node.size[1] - need) > 1 : this.node.size[1] < need)) this.node.setSize([this.node.size[0], need]);
      this.node.setDirtyCanvas?.(true, true);
    });
  }
}

// One text field of STEP 12's word boxes, by its role tag.
export function wordBox(role) {
  for (const node of app.graph?._nodes || []) {
    const f = node.__fwb?.fields.find((x) => x.role === role);
    if (!f) continue;
    return {
      node, label: f.label, found: !!f.widget,
      get: () => String(f.widget?.value ?? ""),
      set: (text) => { f.widget.value = String(text ?? ""); f.ta.value = f.widget.value; node.setDirtyCanvas?.(true, true); changed(); },
    };
  }
  return { node: null, found: false, get: () => "", set: () => {} };
}

app.registerExtension({
  name: "freedom.picture_conversion.word_boxes",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    const req = nodeData?.input?.required || {};
    const fields = Object.entries(req).filter(([, spec]) => spec?.[1]?.freedom_role)
      .map(([name, spec]) => ({ name, role: spec[1].freedom_role, label: spec[1].freedom_label || name }));
    if (!fields.length || !/^FreedomWords/.test(nodeData.name)) return;
    css();
    const onCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      onCreated?.apply(this, arguments);
      const p = this.__fwb = new Panel(this, fields);
      const dw = this.addDOMWidget("freedom_word_boxes", "FREEDOM_WORD_BOXES", p.root,
        { serialize: false, hideOnZoom: false, getMinHeight: () => p.root.scrollHeight + 8 });
      dw.serialize = false;
    };
    const onConfigure = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function () {
      onConfigure?.apply(this, arguments);
      this.__fwb?.read();
    };
  },
});
