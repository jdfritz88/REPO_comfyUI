// ==========================================================================
// FREEDOM SYSTEM - the mode gates show what they guard as plain text (user, 2026-11-24: "review node 12dp. Does it
// need to be a drop down menu node?").
//
// A mode gate (FreedomModeGate, freedom_face_router) stands in front of one job's final box and lets that job run
// only in its own mode. Which job a gate guards is its "path" setting. That setting was shown as a menu, which
// looked like a choice to make; it is not one - it is set once when the gate is placed, and the job is chosen in
// STEP 2a and STEP 12's "Run makes". So the menu is hidden here (the setting stays in the box, is saved with the
// workflow and sent at Run as always) and a line of text says what the gate guards and when it opens.
// ==========================================================================
import { app } from "../../scripts/app.js";

const CSS = `
.fgl-root{font:12px/1.4 system-ui,Segoe UI,sans-serif;color:#ddd;background:#1c1c1c;border:1px solid #444;
  border-radius:6px;padding:8px;box-sizing:border-box;overflow-wrap:anywhere}
.fgl-root b{color:#f0c060}
.fgl-root .why{color:#9cc4ff;font-size:11.5px;margin-top:4px}
`;
function css() {
  let s = document.getElementById("fgl-css");
  if (!s) { s = document.createElement("style"); s.id = "fgl-css"; document.head.appendChild(s); }
  s.textContent = CSS;
}
const esc = (t) => String(t).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
const list = (a) => a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " or " + a[a.length - 1];

app.registerExtension({
  name: "freedom.picture_conversion.gate_label",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== "FreedomModeGate") return;
    css();
    const modes = nodeData.input?.required?.path?.[1]?.freedom_modes || {};     // path -> the 2a modes it runs in
    const show = (node) => {
      const root = node.__fgl;
      if (!root) return;
      const path = String(node.widgets?.find((w) => w.name === "path")?.value ?? "");
      const job = path.includes(": ") ? path.split(": ")[1] : "";
      const jobWired = (node.inputs || []).some((i) => i.name === "step12_job" && i.link != null);
      root.innerHTML = `This gate guards: <b>${esc(job || path)}</b>.<br>It opens when STEP 2a is on `
        + `<b>${esc(list(modes[path] || []))}</b>` + (job && jobWired ? ` and "Run makes" is on <b>${esc(job)}</b>` : "")
        + `. Otherwise the boxes behind it do not run and nothing is saved.`
        + `<div class="why">There is nothing to set here. You choose the job in STEP 2a`
        + (job && jobWired ? ` and in "Run makes"` : "") + `.</div>`;
    };
    const onCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      onCreated?.apply(this, arguments);
      const p = this.widgets?.find((w) => w.name === "path");
      if (p) { p.type = "hidden"; p.options = p.options || {}; p.options.hidden = true; p.computeSize = () => [0, -4]; }
      const root = this.__fgl = document.createElement("div");
      root.className = "fgl-root";
      const w = this.addDOMWidget("freedom_gate_label", "FREEDOM_GATE_LABEL", root,
        { serialize: false, hideOnZoom: false, getMinHeight: () => Math.max(70, root.scrollHeight + 8) });
      w.serialize = false;            // kept out of the saved settings list
      show(this);
    };
    const onConfigure = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function () {
      onConfigure?.apply(this, arguments);
      show(this);
    };
    const onConn = nodeType.prototype.onConnectionsChange;
    nodeType.prototype.onConnectionsChange = function () {
      onConn?.apply(this, arguments);
      show(this);
    };
  },
});
