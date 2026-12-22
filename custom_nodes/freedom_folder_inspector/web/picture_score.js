// web/picture_score.js
// STEP 11c Score (user, 2026-11-09, plan part A3): the ratings given in the STEP 11b picture viewer (good, barely
// okay, bad), counted three ways - by art model, by prompt order (1-6, STEP 7k) and by set of LoRAs. Screen only;
// the counts come from the server (ratings.py, /freedom/ratings/summary) and refresh after every rating.
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const CLS = "FreedomPictureScore";
const CSS = `
.fsc{display:flex;flex-direction:column;gap:12px;padding:8px;color:#ddd;font:14px/1.4 sans-serif;box-sizing:border-box}
.fsc .intro{color:#cfcfcf}
.fsc h4{margin:0 0 4px 0;font:bold 14px sans-serif;color:#fff}
.fsc table{border-collapse:collapse;width:100%}
.fsc th,.fsc td{border:1px solid #555;padding:3px 6px;text-align:left;vertical-align:top}
.fsc th{background:#2a363b;color:#fff;font-weight:bold}
.fsc td.n,.fsc th.n{text-align:right;width:58px;white-space:nowrap}
.fsc .none{color:#aaa;font-style:italic}
.fsc .err{color:#f9a}
`;
const esc = (t) => String(t ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function table(title, rows) {
  const keys = Object.keys(rows || {}).sort((a, b) => {
    const ra = rows[a], rb = rows[b];
    return (rb.good + rb.okay + rb.bad) - (ra.good + ra.okay + ra.bad) || a.localeCompare(b);
  });
  if (!keys.length) return `<div><h4>${title}</h4><div class="none">No rated pictures yet.</div></div>`;
  return `<div><h4>${title}</h4><table><tr><th></th><th class="n">&#128077; good</th><th class="n">&#128528; okay</th>`
    + `<th class="n">&#128078; bad</th><th class="n">rated</th></tr>`
    + keys.map((k) => { const r = rows[k]; return `<tr><td>${esc(k)}</td><td class="n">${r.good}</td><td class="n">${r.okay}</td>`
      + `<td class="n">${r.bad}</td><td class="n">${r.good + r.okay + r.bad}</td></tr>`; }).join("")
    + `</table></div>`;
}

async function render(el) {
  let d = null;
  try { d = await (await api.fetchApi("/freedom/ratings/summary")).json(); } catch (e) { d = null; }
  if (!d || !d.ok) {
    el.innerHTML = `<div class="err">ComfyUI gave no answer for the ratings. If ComfyUI was just updated, restart it.</div>`;
    return;
  }
  el.innerHTML = `<div class="intro">Your ratings from the STEP 11b picture viewer (double-click a picture, then
    &#128077; good, &#128528; barely okay or &#128078; bad), counted three ways. Only rated pictures count:
    ${d.rated} of the ${d.pictures} pictures made since ratings began. Rating a picture again replaces its rating; a
    picture rated bad and then deleted still counts.</div>`
    + table("By art model (STEP 1c)", d.tables.model)
    + table("By prompt order (STEP 7k's six buttons)", d.tables.order)
    + table("By LoRAs (her face file and the STEP 6c LoRA bank, names only)", d.tables.loras);
}

app.registerExtension({
  name: "freedom.picture_score",
  async nodeCreated(node) {
    if ((node.comfyClass || node.type) !== CLS) return;
    if (!document.getElementById("fsc-css")) {
      const st = document.createElement("style"); st.id = "fsc-css"; st.textContent = CSS; document.head.append(st);
    }
    const el = document.createElement("div");
    el.className = "fsc";
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) el.addEventListener(ev, (e) => e.stopPropagation());
    node.addDOMWidget("freedom_score", "div", el, { serialize: false, hideOnZoom: false });
    node.__fsc = { el, render: () => render(el) };
    render(el);
    const again = () => { if (node.graph) render(el); };
    window.addEventListener("freedom-rated", again);
    api.addEventListener("executed", again);            // new pictures change "N pictures made"
    const timer = setInterval(() => { if (!node.graph) { clearInterval(timer); window.removeEventListener("freedom-rated", again); return; } }, 5000);
  },
});
