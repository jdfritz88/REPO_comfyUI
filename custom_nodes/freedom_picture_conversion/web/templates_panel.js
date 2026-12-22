// ==========================================================================
// FREEDOM SYSTEM - STEP 12b: picture conversion prompt templates (user, 2026-11-16)
// A menu of the saved templates (user/default/picture_conversion_templates, server: ../__init__.py), the picked
// one's plain-words description beneath it, and:
//   Load    - fills the text fields of STEP 12's word boxes (found by their hidden role tag, word_boxes.js) and
//             sets STEP 12's "Run makes" box to the job the template is for, so there is no second choice to make;
//   Save    - writes the boxes' words over the picked template (asks first);
//   Save as - a new template with a name and a description (a used name is refused); it remembers the job
//             "Run makes" is on at that moment;
//   Rename  - the picked template gets a new name; its words and description stay (a used name is refused);
//   Delete  - the picked template to the Windows Recycle Bin (type DELETE first).
// Nothing saves by itself (house rule). Buttons are never disabled: a refused click says why and blinks the field.
// ==========================================================================
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { wordBox } from "./word_boxes.js";

const CSS = `
.fpt-root{display:flex;flex-direction:column;gap:8px;font:12px/1.4 system-ui,Segoe UI,sans-serif;color:#ddd;
  background:#1c1c1c;border:1px solid #444;border-radius:6px;padding:8px;box-sizing:border-box}
.fpt-root .t{font-weight:700;color:#cde3ff;letter-spacing:.3px}
.fpt-root .says{color:#9cc4ff;font-size:11.5px}
.fpt-row{display:flex;gap:6px;align-items:center}
.fpt-row select{flex:1;min-width:0;background:#111;color:#f0c060;border:1px solid #444;border-radius:4px;padding:4px 6px;font-size:12px}
.fpt-row .of{color:#aaa;flex:none}
.fpt-desc{min-height:5.5em;max-height:14em;overflow-y:auto;white-space:pre-wrap;background:#262626;color:#ccc;
  border:1px solid #444;border-radius:4px;padding:6px}
.fpt-btn{font:12px sans-serif;padding:8px 12px;background:#333;color:#eee;border:1px solid #666;border-radius:3px;cursor:pointer}
.fpt-btn:hover{background:#444}
.fpt-btn.load{background:#2e8b3e;border-color:#3fa851;color:#fff;font-weight:700;flex:1}
.fpt-btn.del{color:#f99;border-color:#7a3a3a}
.fpt-job{color:#f0c060}
.fpt-box{display:flex;flex-direction:column;gap:5px;border:1px solid #4a86c8;background:#1a2230;border-radius:5px;padding:6px}
.fpt-box[hidden]{display:none}
.fpt-box.warn{border-color:#c66;background:#2a1c1c}
.fpt-box input,.fpt-box textarea{background:#111;color:#eee;border:1px solid #555;border-radius:3px;padding:4px 6px;font:12px sans-serif}
.fpt-box textarea{height:5em;resize:vertical}
.fpt-msg{color:#9cc4ff;min-height:2.8em;max-height:2.8em;overflow-y:auto;overflow-wrap:anywhere}
.fpt-msg.err{color:#f99}
.fpt-blink{animation:fptblink .35s ease-in-out 3}
@keyframes fptblink{50%{outline:2px solid #f0c060;background:#4a3a10}}
`;
function css() {
  let s = document.getElementById("fpt-css");
  if (!s) { s = document.createElement("style"); s.id = "fpt-css"; document.head.appendChild(s); }
  s.textContent = CSS;
}
const blink = (el) => { if (!el) return; el.classList.remove("fpt-blink"); void el.offsetWidth; el.classList.add("fpt-blink"); };
async function jget(url) { return (await api.fetchApi(url)).json(); }
async function jpost(url, body) {
  return (await api.fetchApi(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                    body: JSON.stringify(body) })).json();
}

class Panel {
  constructor(node) {
    this.node = node;
    this.list = [];
    this.roles = [];
    this.prefix = "pc_Qwen_family_";
    const root = this.root = document.createElement("div");
    root.className = "fpt-root";
    root.innerHTML = `
      <div class="t">PROMPT TEMPLATES - picture conversion</div>
      <div class="says">A template is a saved set of words for STEP 12's word boxes: the instruction start, each
        person's look and clothes, the endings, the expression, face words and extra words. Load puts a template's
        words into those text fields; the next run - on this page or the batch - uses them once the workflow is saved.</div>
      <div class="fpt-row"><select class="menu"></select><span class="of"></span></div>
      <div class="fpt-desc"></div>
      <div class="fpt-job"></div>
      <div class="fpt-row"><button class="fpt-btn load">Load into the STEP 12 word boxes</button></div>
      <div class="fpt-row"><button class="fpt-btn save">Save</button><button class="fpt-btn saveas">Save as</button>
        <button class="fpt-btn ren">Rename</button><button class="fpt-btn del">Delete</button></div>
      <div class="fpt-box ask" hidden><div class="q"></div>
        <div class="fpt-row"><button class="fpt-btn yes">Confirm</button><button class="fpt-btn no">Cancel</button></div></div>
      <div class="fpt-box newbox" hidden>
        <label>Name of the new template (it starts with <b class="pre"></b>):</label><input class="nname" type="text" spellcheck="false">
        <label>What it is for, in plain words:</label><textarea class="ndesc"></textarea>
        <div class="fpt-row"><button class="fpt-btn yes2">Save as new</button><button class="fpt-btn no2">Cancel</button></div></div>
      <div class="fpt-box renbox" hidden><div class="q4"></div>
        <label>New name (it starts with <b class="pre4"></b>):</label><input class="rname" type="text" spellcheck="false">
        <div class="fpt-row"><button class="fpt-btn yes4">Rename</button><button class="fpt-btn no4">Cancel</button></div></div>
      <div class="fpt-box warn delbox" hidden><div class="q2"></div>
        <label>Type <b>DELETE</b> (in capitals) to confirm:</label><input class="typed" type="text" autocomplete="off" spellcheck="false">
        <div class="fpt-row"><button class="fpt-btn yes3">Confirm</button><button class="fpt-btn no3">Cancel</button></div></div>
      <div class="fpt-msg"></div>`;
    const q = (s) => root.querySelector(s);
    this.q = q;
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) root.addEventListener(ev, (e) => e.stopPropagation());
    const w = this.widget();
    if (w) { w.type = "hidden"; w.options = w.options || {}; w.options.hidden = true; w.computeSize = () => [0, -4]; }
    q(".menu").onchange = () => { this.setPicked(q(".menu").value); this.show(); };
    q(".load").onclick = () => this.load();
    q(".save").onclick = () => this.askSave();
    q(".saveas").onclick = () => { q(".pre").textContent = this.prefix; q(".nname").value = ""; q(".ndesc").value = "";
      q(".newbox").hidden = false; q(".nname").focus(); this.fit(); };
    q(".no2").onclick = () => { q(".newbox").hidden = true; this.say("Cancelled - nothing was saved."); };
    q(".yes2").onclick = () => this.saveAs();
    q(".ren").onclick = () => this.askRename();
    q(".no4").onclick = () => { q(".renbox").hidden = true; this.say("Cancelled - nothing was renamed."); };
    q(".yes4").onclick = () => this.rename();
    q(".del").onclick = () => this.askDelete();
    q(".no3").onclick = () => { q(".delbox").hidden = true; this.say("Cancelled - nothing was deleted."); };
    q(".yes3").onclick = () => this.del();
    q(".no").onclick = () => { q(".ask").hidden = true; this.say("Cancelled - nothing was saved."); };
    this.refresh();
  }

  widget() { return (this.node.widgets || []).find((w) => w.name === "template"); }
  picked() { return this.widget()?.value || ""; }
  setPicked(v) { const w = this.widget(); if (w) w.value = v; this.node.setDirtyCanvas?.(true, true); }
  say(t, err) { const m = this.q(".fpt-msg"); m.textContent = t; m.classList.toggle("err", !!err); }
  fit() { const need = this.node.computeSize?.()[1] || 0; if (this.node.size[1] < need) this.node.setSize([this.node.size[0], need]); }
  current() { return this.list.find((t) => t.name === this.picked()); }
  // STEP 12's "Run makes" box: which job one press of Run does
  jobWidget() {
    const n = (app.graph?._nodes || []).find((x) => x.comfyClass === "FreedomStep12Job" || x.type === "FreedomStep12Job");
    return n?.widgets?.find((w) => w.name === "run_makes");
  }

  async refresh() {
    let d;
    try { d = await jget("/freedom/pictureconv/templates"); } catch (e) { d = null; }
    if (!d || !d.ok) { this.say("Could not read the saved templates - ComfyUI gave no proper answer.", true); return; }
    this.list = d.templates || []; this.roles = d.roles || []; this.prefix = d.prefix || this.prefix;
    this.show();
  }

  show() {
    const sel = this.q(".menu");
    sel.innerHTML = "";
    const none = document.createElement("option"); none.value = ""; none.textContent = "(pick a template)"; sel.appendChild(none);
    for (const t of this.list) { const o = document.createElement("option"); o.value = o.textContent = t.name; sel.appendChild(o); }
    sel.value = this.current() ? this.picked() : "";
    const i = this.list.findIndex((t) => t.name === sel.value);
    this.q(".of").textContent = (i >= 0 ? i + 1 : "-") + " of " + this.list.length;
    const t = this.current();
    this.q(".fpt-desc").textContent = t ? (t.description || "needs description")
      : "Pick a template to see what it is for. Nothing changes until you press Load.";
    this.q(".fpt-job").textContent = !t ? "" : t.job
      ? `Load also sets "Run makes" to: ${t.job}.`
      : `This template names no job. Load leaves "Run makes" as it is.`;
    this.fit();
  }

  fields() {
    const out = {}, missing = [];
    for (const [role, label] of this.roles) {
      const b = wordBox(role);
      if (!b.found) { missing.push(label); continue; }
      out[role] = b.get();
    }
    return { out, missing };
  }

  load() {
    const t = this.current();
    if (!t) { this.say("Pick a template in the menu first.", true); return blink(this.q(".menu")); }
    const missing = [], kept = [];
    for (const [role, label] of this.roles) {
      if (!(role in (t.fields || {}))) { kept.push(label); continue; }   // the template has no words for this box
      const b = wordBox(role);
      if (!b.found) { missing.push(label); continue; }
      b.set(t.fields[role]);
    }
    let job = "";
    const jw = this.jobWidget();
    if (t.job && jw) {
      if (jw.value !== t.job) { jw.value = t.job; jw.callback?.(t.job); }
      job = ` "Run makes" is on ${t.job}.`;
    }
    app.graph?.setDirtyCanvas?.(true, true);
    try { app.extensionManager?.workflow?.activeWorkflow?.changeTracker?.checkState?.(); } catch (e) { /* older page */ }
    this.say(missing.length ? `Loaded ${t.name}, but these text fields are not in this workflow: ${missing.join(", ")}.`
      : `Loaded ${t.name} into the STEP 12 word boxes.` + (kept.length ? ` It filled ${this.roles.length - kept.length} `
        + `of the ${this.roles.length} text fields; the others were left as they are.` : "") + job + ` Save the workflow so the batch uses it too.`, missing.length > 0);
  }

  askSave() {
    const t = this.current();
    if (!t) { this.say("Pick the template to write over first - or use Save as for a new one.", true); return blink(this.q(".menu")); }
    this.q(".q").textContent = `Write the words now in STEP 12's boxes over the template "${t.name}"? Its old words are replaced.`;
    this.q(".ask").hidden = false;
    this.q(".yes").onclick = async () => {
      this.q(".ask").hidden = true;
      const { out, missing } = this.fields();
      if (missing.length) { this.say("Not saved: these text fields are not in this workflow: " + missing.join(", "), true); return; }
      let d; try { d = await jpost("/freedom/pictureconv/templates/save", { name: t.name, fields: out, job: this.jobWidget()?.value || "" }); } catch (e) { d = null; }
      if (!d || !d.ok) { this.say("Not saved: " + (d?.error || "ComfyUI gave no proper answer"), true); return; }
      this.list = d.templates; this.show(); this.say(`Saved - ${t.name} now holds the words in STEP 12's boxes.`);
    };
    this.fit();
  }

  async saveAs() {
    const name = this.q(".nname").value.trim(), desc = this.q(".ndesc").value.trim();
    if (!name) { this.say("Type a name for the new template.", true); return blink(this.q(".nname")); }
    if (!desc) { this.say("Write what the template is for, so the menu can show it.", true); return blink(this.q(".ndesc")); }
    const { out, missing } = this.fields();
    if (missing.length) { this.say("Not saved: these text fields are not in this workflow: " + missing.join(", "), true); return; }
    let d; try { d = await jpost("/freedom/pictureconv/templates/saveas", { name, description: desc, fields: out, job: this.jobWidget()?.value || "" }); } catch (e) { d = null; }
    if (!d || !d.ok) { this.say("Not saved: " + (d?.error || "ComfyUI gave no proper answer"), true); return blink(this.q(".nname")); }
    this.q(".newbox").hidden = true;
    this.list = d.templates; this.setPicked(d.template.name); this.show();
    this.say(`Saved as ${d.template.name}.`);
  }

  askRename() {
    const t = this.current();
    if (!t) { this.say("Pick the template to rename first.", true); return blink(this.q(".menu")); }
    this.q(".q4").textContent = `Give the template "${t.name}" a new name. Its words and its description stay as they are.`;
    this.q(".pre4").textContent = this.prefix;
    this.q(".rname").value = t.name.startsWith(this.prefix) ? t.name.slice(this.prefix.length) : t.name;
    this.q(".renbox").hidden = false; this.q(".rname").focus(); this.q(".rname").select(); this.fit();
  }

  async rename() {
    const t = this.current(), name = this.q(".rname").value.trim();
    if (!t) { this.q(".renbox").hidden = true; this.say("Pick the template to rename first.", true); return blink(this.q(".menu")); }
    if (!name) { this.say("Type the new name.", true); return blink(this.q(".rname")); }
    let d; try { d = await jpost("/freedom/pictureconv/templates/rename", { name: t.name, new_name: name }); } catch (e) { d = null; }
    if (!d || !d.ok) { this.say("Not renamed: " + (d?.error || "ComfyUI gave no proper answer"), true); return blink(this.q(".rname")); }
    this.q(".renbox").hidden = true;
    this.list = d.templates; this.setPicked(d.template.name); this.show();
    this.say(`Renamed ${t.name} to ${d.template.name}.`);
  }

  askDelete() {
    const t = this.current();
    if (!t) { this.say("Pick the template to delete first.", true); return blink(this.q(".menu")); }
    this.q(".q2").textContent = `Delete the template "${t.name}"? Its file goes to the Windows Recycle Bin and can be restored from there.`;
    this.q(".typed").value = ""; this.q(".delbox").hidden = false; this.q(".typed").focus(); this.fit();
  }

  async del() {
    const t = this.current();
    if (this.q(".typed").value !== "DELETE") { this.say("Type DELETE in capitals, then press Confirm.", true); return blink(this.q(".typed")); }
    this.q(".delbox").hidden = true;
    let d; try { d = await jpost("/freedom/pictureconv/templates/delete", { name: t?.name }); } catch (e) { d = null; }
    if (!d || !d.ok) { this.say("Not deleted: " + (d?.error || "ComfyUI gave no proper answer"), true); return; }
    this.list = d.templates; this.setPicked(""); this.show(); this.say(`Deleted ${t.name} (in the Recycle Bin).`);
  }
}

app.registerExtension({
  name: "freedom.picture_conversion.templates",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== "FreedomPictureTemplates") return;
    css();
    const onCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      onCreated?.apply(this, arguments);
      const p = new Panel(this);
      this.__fpt = p;
      this.addDOMWidget("freedom_templates", "FREEDOM_TEMPLATES", p.root,
        { serialize: false, hideOnZoom: false, getMinHeight: () => Math.max(260, p.root.scrollHeight + 8) });
    };
    const onConfigure = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function () {
      onConfigure?.apply(this, arguments);
      this.__fpt?.show();
    };
  },
});
