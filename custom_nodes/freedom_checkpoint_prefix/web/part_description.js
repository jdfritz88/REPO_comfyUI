// ==========================================================================
// FREEDOM SYSTEM - the description of a split model part, shown in the box that loads it (user, 2026-11-25:
// "Make sure this is in the description for qwen when the user chooses to load it").
//
// A whole SDXL model has its description chart in STEP 1c. A newer kind of model comes as separate files (the main
// model, its word-reader, its picture decoder - for example Qwen-Image 2.1), and each file is picked in one of
// ComfyUI's own loader boxes. Add checkpoint/model keeps a record for such a file in user/default/model_info/. When
// that record holds a "description", this script shows it as a read-only chart at the bottom of the loader box, and
// changes it when another file is picked. A file without a description gets no chart, so every other loader box
// looks as before. The record is read with ComfyUI's own user-file route; nothing is written from here.
// ==========================================================================
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

// UnetLoaderGGUF (ComfyUI-GGUF add-on) loads a main model packed smaller as a .gguf file, such as STEP 12's
// Qwen-Image-Edit 2511 (user, 2026-11-26: its files get descriptions too)
const LOADERS = { UNETLoader: "unet_name", UnetLoaderGGUF: "unet_name", CLIPLoader: "clip_name", VAELoader: "vae_name" };
const ROWS = [["based", "Based on"],
              ["what", "What it is"],
              ["pictures", "Pictures it can work from"],
              ["adult", "Made for adult content? (maker's own words)"],
              ["language", "Preferred prompt language"],
              ["source", "Where this comes from"]];
const PANEL = "freedom_part_description";
const CSS = `
.fpd-root{font:13px/1.45 sans-serif;color:#ddd;padding:6px 8px;margin:0 4px;box-sizing:border-box}
.fpd-root .title{color:#f0c060;font-weight:bold;margin-bottom:6px}
.fpd-root table{width:100%;border-collapse:separate;border-spacing:0 4px;table-layout:fixed}
.fpd-root th{width:24%;text-align:left;vertical-align:top;font-weight:normal;color:#cde3ff;background:#262626;
  border:1px solid #444;border-right:none;border-radius:6px 0 0 6px;padding:4px 6px;overflow-wrap:anywhere}
.fpd-root td{vertical-align:top;background:#262626;border:1px solid #444;border-radius:0 6px 6px 0;padding:4px 8px;
  white-space:pre-wrap;overflow-wrap:anywhere}
.fpd-root .why{color:#9cc4ff;font-size:12px;margin-top:4px}
`;
function css() {
  let s = document.getElementById("fpd-css");
  if (!s) { s = document.createElement("style"); s.id = "fpd-css"; document.head.appendChild(s); }
  s.textContent = CSS;
}
const esc = (t) => String(t).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
const safe = (n) => String(n || "").replace(/[\\/:*?"<>|]+/g, "_").trim() || "_";       // as model_adder.py _safe

async function record(file) {
  try {
    const r = await api.fetchApi("/userdata/" + encodeURIComponent("model_info/" + safe(file) + ".json"), { cache: "no-store" });
    return r.ok ? await r.json() : null;
  } catch (e) { return null; }
}

function show(node, file, desc) {
  let w = (node.widgets || []).find((x) => x.name === PANEL);
  if (!desc) {                                   // no description saved for this file: no chart
    if (w) { node.widgets.splice(node.widgets.indexOf(w), 1); w.element?.remove(); w.onRemove?.(); node.setDirtyCanvas?.(true, true); }
    return;
  }
  if (!w) {
    const root = document.createElement("div");
    root.className = "fpd-root";
    w = node.addDOMWidget(PANEL, "FREEDOM_PART_DESCRIPTION", root,
      { serialize: false, hideOnZoom: false, getMinHeight: () => root.scrollHeight + 8 });
    w.serialize = false;                         // kept out of the saved settings list
  }
  w.element.innerHTML = `<div class="title">Checkpoint/model description</div><table>`
    + ROWS.filter(([k]) => desc[k]).map(([k, label]) => `<tr><th>${label}</th><td>${esc(desc[k])}</td></tr>`).join("")
    + `</table><div class="why">This describes ${esc(file)}. It is read-only here; it is kept in that file's record `
    + `from Add checkpoint/model.</div>`;
  node.setDirtyCanvas?.(true, true);
}

app.registerExtension({
  name: "freedom.part_description",
  async setup() {
    css();
    setInterval(async () => {
      for (const node of app.graph?._nodes || []) {
        const name = LOADERS[node.type];
        if (!name) continue;
        const file = String(node.widgets?.find((x) => x.name === name)?.value ?? "");
        if (node.__fpdFile === file) continue;
        node.__fpdFile = file;
        const rec = file ? await record(file) : null;
        if (node.__fpdFile !== file) continue;   // another file was picked while the record was being read
        const d = rec?.description;
        show(node, file, d && typeof d === "object" ? d : null);
      }
    }, 1000);
  },
});
