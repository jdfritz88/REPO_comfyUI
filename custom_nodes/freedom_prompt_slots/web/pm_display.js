// web/pm_display.js
//
// STEP 7e while Portrait Master is in charge (user, 2026-10-03, answer 1):
// "7e displays, from the active node(s), only what will be sent to 7f and the Run button.
//  If a field is '-' or blank, or a node is not used - if it is not sent at Run - it does not
//  appear in 7e or 7f."
//   - Portrait Master is in charge when STEP 2a (FreedomFaceSource) is on "random_face".
//   - Then the typed Physical box is hidden (its text stays stored and comes back when
//     Portrait Master is off) and a read-only box shows Portrait Master's words for the next Run,
//     built by the server from the same steps a real Run takes (/freedom/pm/preview,
//     freedom_portrait_control/pm_preview.py). A random pick shows as e.g. (hair color:random).
//   - After each Run it also shows what was really sent (the face router reports it).
//   - window.__freedomPM.text is what 7g shows in its Physical spot in place of Portrait Master's
//     marker (since 2026-10-06, user: Portrait Master's words go through this box to 7g).
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const PHYSICAL_NODE = "FreedomPhysicalPrompt";
const BOX = "freedom_parts_physical_box";
const PM_CLASSES = /^(PortraitMaster|FreedomPortraitUserPreset|FreedomFaceSource|FreedomFaceRouter)/;

function css() {
  if (document.getElementById("freedom-pm-display-css")) return;
  const s = document.createElement("style");
  s.id = "freedom-pm-display-css";
  s.textContent = `
    .fpmd { font: 13px/1.45 sans-serif; color: #ccc; padding: 6px 8px; margin: 36px 4px 0; box-sizing: border-box;
            border: 1px solid #b8772d; border-radius: 4px; background: #241a10; display: flex; flex-direction: column; gap: 5px; }
    .fpmd .t { font-weight: bold; color: #ffd9a8; }
    .fpmd .txt { background: #120d08; border: 1px solid #5a4020; border-radius: 3px; padding: 6px; min-height: 5.8em;
                 max-height: 11em; overflow-y: auto; white-space: pre-wrap; overflow-wrap: anywhere; color: #f3e6d2; }
    .fpmd .txt.empty { color: #998; font-style: italic; }
    .fpmd .note { color: #c9a77a; font-size: 12px; }
    .fpmd .last { color: #b9c9a0; font-size: 12px; white-space: pre-wrap; overflow-wrap: anywhere; max-height: 6em; overflow-y: auto; }
    .fpmd .err { color: #f99; font-size: 12px; }`;
  document.head.appendChild(s);
}

function pmInCharge() {
  const src = (app.graph?._nodes || []).filter((n) => n.comfyClass === "FreedomFaceSource" && n.mode !== 4 && n.mode !== 2);
  if (src.length !== 1) return false;
  return String((src[0].widgets || []).find((w) => w.name === "mode")?.value || "") === "random_face";
}

// what the Portrait Master side looks like right now (to ask the server only when it changed)
function signature() {
  const parts = [];
  for (const n of app.graph?._nodes || []) {
    if (!PM_CLASSES.test(n.comfyClass || "")) continue;
    parts.push(n.id + ":" + n.mode + ":" + JSON.stringify((n.widgets || []).map((w) => (w.name === "seed" ? 0 : w.value))));
  }
  return parts.join("|");
}

class PmDisplay {
  constructor(node) {
    this.node = node; this.sig = null; this.busy = false;
    this.el = document.createElement("div");
    this.el.className = "fpmd";
    this.el.innerHTML = `
      <div class="t">PORTRAIT MASTER'S WORDS - this is what the next Run sends (read-only)</div>
      <div class="txt empty">Reading Portrait Master's settings...</div>
      <div class="note">Only words Portrait Master really sends are shown: fields on "-", switched-off boxes and unused boxes never appear.
        A random field shows as (name:random) - Portrait Master picks it at Run. These words fill the Physical spot of the FINAL COMBINED PROMPT (7k) by themselves whenever a Portrait Master dial changes; the green button below updates them at once. Your typed Physical text is kept, hidden, and comes back when STEP 2a is not on "random face".</div>
      <div class="last"></div>
      <div class="err"></div>`;
    this.q = (s) => this.el.querySelector(s);
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) this.el.addEventListener(ev, (e) => e.stopPropagation());
  }
  async refresh(force) {
    const sig = signature();
    if (!force && sig === this.sig) return;
    if (this.busy) return;
    this.busy = true; this.sig = sig;
    try {
      const p = await app.graphToPrompt();
      const r = await api.fetchApi("/freedom/pm/preview", { method: "POST", headers: { "Content-Type": "application/json" },
                                                             body: JSON.stringify({ prompt: p.output }) });
      const d = await r.json();
      const t = this.q(".txt");
      if (!d.ok) { this.q(".err").textContent = "Could not read Portrait Master's words: " + (d.error || "no answer"); return; }
      this.q(".err").textContent = "";
      if (!d.active) { window.__freedomPM = null; return; }
      t.textContent = d.text || "(Portrait Master sends nothing with these settings)";
      t.classList.toggle("empty", !d.text);
      window.__freedomPM = { text: d.text || "" };
    } catch (e) {
      this.q(".err").textContent = "Could not read Portrait Master's words: " + e;
    } finally {
      this.busy = false;
    }
  }
  showLast(text) {
    // the same rewrite 7f makes before sending (nodes.py plain_nationality_mix): [a:b:0.5] -> a and b
    const sent = String(text || "").replace(/\[([^\[\]:]+):([^\[\]:]+):\s*[0-9.]+\s*\]/g, (m, a, b) => `${a.trim()} and ${b.trim()}`);
    this.q(".last").textContent = "At the last Run Portrait Master sent: " + (sent || "(nothing)");
  }
}

function boxWidget(node) { return (node.widgets || []).find((w) => w.name === BOX); }

app.registerExtension({
  name: "freedom.pm_display",
  async setup() {
    css();
    api.addEventListener("executed", (e) => {
      const d = e.detail || {};
      const t = d.output && d.output.pm_text;
      if (!t) return;
      for (const n of app.graph?._nodes || []) if (n.__fpmd) n.__fpmd.showLast(Array.isArray(t) ? t[0] : t);
    });
    setInterval(() => {
      const on = pmInCharge();
      if (!on) window.__freedomPM = null;
      for (const n of app.graph?._nodes || []) {
        if (n.comfyClass !== PHYSICAL_NODE) continue;
        const bw = boxWidget(n);
        if (!n.__fpmd) {
          const d = new PmDisplay(n); n.__fpmd = d;
          const w = n.addDOMWidget("freedom_pm_display", "div", d.el,
            { serialize: false, hideOnZoom: false, getMinHeight: () => (n.__fpmdOn ? d.el.offsetHeight + 36 : 0) });
          w.serialize = false; n.__fpmdW = w;
          const ws = n.widgets; const i = ws.indexOf(w); const j = ws.indexOf(bw);
          if (j >= 0 && i !== j + 1) { ws.splice(i, 1); ws.splice(ws.indexOf(bw) + 1, 0, w); }   // right where the typed box is
        }
        if (n.__fpmdOn !== on) {
          n.__fpmdOn = on;
          n.__fpmd.el.style.display = on ? "" : "none";
          const box = bw && (bw.element || bw.inputEl);
          if (box) box.style.display = on ? "none" : "";
          n.setDirtyCanvas?.(true, true);
          if (on) n.__fpmd.refresh(true);
        } else if (on) {
          n.__fpmd.refresh(false);
        }
      }
    }, 1000);
  },
});
