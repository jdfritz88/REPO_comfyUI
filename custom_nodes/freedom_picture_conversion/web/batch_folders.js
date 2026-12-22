// ==========================================================================
// FREEDOM SYSTEM - STEP 12's batch folders (user, 2026-11-24: "I wanted to pick the copy from folder and the copy
// to folder for batch").
//
// The batch box of the fashion set (FreedomSpringSource) makes a new fashion out of a finished one: every picture
// of the COPY FROM folder gets new clothes and is saved under the same name in the COPY TO folder. This panel
// shows both folders with a "Set ... Folder" button (a Windows folder window on the ComfyUI PC) and an "Open
// Folder" button, and under each folder how many pictures it holds and how many are still to make.
// A third part (user, 2026-11-30: "I need to be able to pick a photo or indicate a folder and subfolders") picks ONE
// photo instead of the folder: with a photo set, only that photo is made. A folder picked as the copy from folder is the
// whole set (it holds monika, natsuki, sayori, yuri, scenes and menu, and every folder inside them) or one of those
// folders by itself. The photo is kept in the box's own setting copy_from_photo.
// The folders are kept in the box's own settings source_folder and dest_folder (hidden here, saved with the
// workflow and sent at Run as always). Picking a folder creates nothing: the copy to folder is made when the
// first picture is saved into it.
// ==========================================================================
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const CSS = `
.fbf-root{display:flex;flex-direction:column;gap:8px;font:12px/1.4 system-ui,Segoe UI,sans-serif;color:#ddd;
  background:#1c1c1c;border:1px solid #444;border-radius:6px;padding:8px;box-sizing:border-box}
.fbf-root .t{font-weight:700;color:#cde3ff;letter-spacing:.3px}
.fbf-root .says{color:#9cc4ff;font-size:11.5px}
.fbf-part{display:flex;flex-direction:column;gap:5px;border:1px solid #444;background:#262626;border-radius:5px;padding:6px}
.fbf-row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.fbf-row .lbl{font-weight:700;color:#cde3ff;flex:1;min-width:10em}
.fbf-btn{font:12px sans-serif;padding:8px 12px;background:#333;color:#eee;border:1px solid #666;border-radius:3px;cursor:pointer}
.fbf-btn:hover{background:#444}
.fbf-btn.set{background:#2e8b3e;border-color:#3fa851;color:#fff;font-weight:700}
.fbf-path{background:#111;color:#f0c060;border:1px solid #444;border-radius:4px;padding:4px 6px;overflow-wrap:anywhere}
.fbf-count{color:#ccc;overflow-wrap:anywhere}
.fbf-count.err{color:#f99}
.fbf-msg{color:#9cc4ff;min-height:1.3em;overflow-wrap:anywhere}
.fbf-msg.err{color:#f99}
.fbf-blink{animation:fbfblink .35s ease-in-out 3}
@keyframes fbfblink{50%{outline:2px solid #f0c060;background:#4a3a10}}
`;
function css() {
  let s = document.getElementById("fbf-css");
  if (!s) { s = document.createElement("style"); s.id = "fbf-css"; document.head.appendChild(s); }
  s.textContent = CSS;
}
const blink = (el) => { if (!el) return; el.classList.remove("fbf-blink"); void el.offsetWidth; el.classList.add("fbf-blink"); };
async function jpost(url, body) {
  const r = await api.fetchApi(url, { method: "POST", headers: { "Content-Type": "application/json" },
                                      body: JSON.stringify(body) });
  try { return await r.json(); }
  catch (e) { throw new Error("ComfyUI answered with HTTP " + r.status + " and no readable answer"); }
}

const PARTS = [
  ["from", "source_folder", "COPY FROM folder", "Set Copy From Folder",
   "The finished fashion the batch starts from. Its pictures are only read, never changed."],
  ["to", "dest_folder", "COPY TO folder", "Set Copy To Folder",
   "Where the new fashion is saved, each picture under the same name. A picture already in here is kept and not made again; only a picked copy from photo with \"write over\" on is made again and saved over its old picture."],
];
// The one-photo part: not a folder, so it has its own wording and a Clear button.
const PHOTO = ["photo", "copy_from_photo", "COPY FROM photo (optional)", "Set Copy From Photo",
  "Pick one picture instead of the whole folder: only it is made. It must lie in a folder named monika, natsuki, sayori, yuri, scenes or menu. Press Clear to go back to the folder."];

class Panel {
  constructor(node) {
    this.node = node;
    const root = this.root = document.createElement("div");
    root.className = "fbf-root";
    root.innerHTML = `
      <div class="t">BATCH FOLDERS - copy from, copy to</div>
      <div class="says">One press of Run takes every picture of the copy from folder, has Qwen generate the whole
        picture from it and the words of the fashion word box, and saves it in the copy to folder. For the game to offer the new fashion,
        the copy to folder is named ddlc_assets_fashion_ and then the fashion's name, next to the fall folder. The copy
        from folder may be the whole set (every folder inside it is used) or one woman's folder, scenes or menu by
        itself. To make one picture only, pick it as the copy from photo.</div>`
      + PARTS.map(([k, , label, btn, says]) => `
      <div class="fbf-part ${k}">
        <div class="fbf-row"><span class="lbl">${label}</span>
          <button class="fbf-btn set">${btn}</button><button class="fbf-btn open">Open Folder</button></div>
        <div class="says">${says}</div>
        <div class="fbf-path"></div>
        <div class="fbf-count"></div>
      </div>`).join("") + `
      <div class="fbf-part photo">
        <div class="fbf-row"><span class="lbl">${PHOTO[2]}</span>
          <button class="fbf-btn set">${PHOTO[3]}</button><button class="fbf-btn clear">Clear</button></div>
        <div class="says">${PHOTO[4]}</div>
        <div class="fbf-path"></div>
        <div class="fbf-count"></div>
      </div><div class="fbf-msg"></div>`;
    for (const ev of ["pointerdown", "wheel", "contextmenu", "keydown"]) root.addEventListener(ev, (e) => e.stopPropagation());
    for (const [k, name] of PARTS) {
      const w = this.widget(name);
      if (w) {
        w.type = "hidden"; w.options = w.options || {}; w.options.hidden = true; w.computeSize = () => [0, -4];
        const cb = w.callback;
        w.callback = (...a) => { const r = cb?.apply(w, a); this.show(); return r; };
      }
      root.querySelector(`.${k} .set`).onclick = () => this.pick(k, name);
      root.querySelector(`.${k} .open`).onclick = () => this.open(k, name);
    }
    {
      const w = this.widget(PHOTO[1]);
      if (w) {
        w.type = "hidden"; w.options = w.options || {}; w.options.hidden = true; w.computeSize = () => [0, -4];
        const cb = w.callback;
        w.callback = (...a) => { const r = cb?.apply(w, a); this.show(); return r; };
      }
      root.querySelector(".photo .set").onclick = () => this.pick("photo", PHOTO[1]);
      root.querySelector(".photo .clear").onclick = () => this.clearPhoto();
    }
    const whole = this.widget("batch_whole_folder");
    if (whole) { const cb = whole.callback; whole.callback = (...a) => { const r = cb?.apply(whole, a); this.show(); return r; }; }
    this.show();
  }

  widget(name) { return (this.node.widgets || []).find((w) => w.name === name); }
  val(name) { return String(this.widget(name)?.value ?? ""); }
  say(t, err) { const m = this.root.querySelector(".fbf-msg"); m.textContent = t; m.classList.toggle("err", !!err); }
  fit() { const need = this.node.computeSize?.()[1] || 0; if (this.node.size[1] < need) this.node.setSize([this.node.size[0], need]); }

  async show() {
    for (const [k, name] of PARTS)
      this.root.querySelector(`.${k} .fbf-path`).textContent = this.val(name) || "(no folder picked)";
    this.root.querySelector(".photo .fbf-path").textContent = this.val(PHOTO[1]) || "(no photo picked: the whole folder is made)";
    let d;
    try {
      d = await jpost("/freedom/spring/folders", { source_folder: this.val("source_folder"), dest_folder: this.val("dest_folder"),
                                                   copy_from_photo: this.val(PHOTO[1]),
                                                   batch_whole_folder: this.widget("batch_whole_folder")?.value !== false });
    } catch (e) { d = null; }
    const from = this.root.querySelector(".from .fbf-count"), to = this.root.querySelector(".to .fbf-count");
    if (!d || !d.ok) {
      from.textContent = to.textContent = "";
      this.say("Could not count the pictures - ComfyUI gave no proper answer.", true);
    } else {
      from.textContent = d.from_text; from.classList.toggle("err", !!d.from_problem);
      to.textContent = d.to_text; to.classList.toggle("err", !!d.to_problem);
      const ph = this.root.querySelector(".photo .fbf-count");
      ph.textContent = d.photo_text || ""; ph.classList.toggle("err", !!d.photo_problem);
    }
    this.fit();
  }

  async pick(k, name) {
    const part = this.root.querySelector(`.${k} .fbf-path`);
    this.say(k === "photo" ? "A file window is open on the ComfyUI PC. Pick the photo there."
                           : "A folder window is open on the ComfyUI PC. Pick the folder there.");
    let d, why = ""; try { d = await jpost("/freedom/spring/browse", { which: k, folder: this.val(name) }); } catch (e) { d = null; why = " (" + (e && e.message || e) + ")"; }
    if (!d) { this.say("Nothing was set - ComfyUI gave no proper answer" + why + ". The photo or folder you picked was NOT kept: press the button and pick it again.", true); return blink(part); }
    if (!d.ok) { this.say(d.cancelled ? "Cancelled - it is as it was." : "Nothing was set: " + d.error, !d.cancelled); return blink(part); }
    const w = this.widget(name);
    if (w) w.value = d.folder;
    this.node.setDirtyCanvas?.(true, true);
    try { app.extensionManager?.workflow?.activeWorkflow?.changeTracker?.checkState?.(); } catch (e) { /* older page */ }
    await this.show();
    this.say(k === "photo" ? "Copy from photo set: only this photo is made. Save the workflow to keep it."
                           : `${k === "from" ? "Copy from" : "Copy to"} folder set. Save the workflow to keep it.`);
    blink(part);
  }

  async clearPhoto() {
    const w = this.widget(PHOTO[1]);
    if (w) w.value = "";
    this.node.setDirtyCanvas?.(true, true);
    try { app.extensionManager?.workflow?.activeWorkflow?.changeTracker?.checkState?.(); } catch (e) { /* older page */ }
    await this.show();
    this.say("Copy from photo cleared: the copy from folder is made again. Save the workflow to keep it.");
    blink(this.root.querySelector(".photo .fbf-path"));
  }

  async open(k, name) {
    const part = this.root.querySelector(`.${k} .fbf-path`);
    let d; try { d = await jpost("/freedom/spring/open", { folder: this.val(name) }); } catch (e) { d = null; }
    if (!d || !d.ok) { this.say("Not opened: " + (d?.error || "ComfyUI gave no proper answer"), true); return blink(part); }
    this.say("Opened on the ComfyUI PC: " + d.folder);
  }
}

app.registerExtension({
  name: "freedom.picture_conversion.batch_folders",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== "FreedomSpringSource") return;
    css();
    const onCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      onCreated?.apply(this, arguments);
      const p = new Panel(this);
      this.__fbf = p;
      const w = this.addDOMWidget("freedom_batch_folders", "FREEDOM_BATCH_FOLDERS", p.root,
        { serialize: false, hideOnZoom: false, getMinHeight: () => Math.max(300, p.root.scrollHeight + 8) });
      // the folders come first in the box, above its dials. serialize = false on the widget itself keeps it out of
      // the saved settings list, so the settings saved after it keep their places.
      w.serialize = false;
      this.widgets.splice(this.widgets.indexOf(w), 1);
      this.widgets.unshift(w);
    };
    const onConfigure = nodeType.prototype.onConfigure;
    nodeType.prototype.onConfigure = function () {
      onConfigure?.apply(this, arguments);
      this.__fbf?.show();
    };
  },
});
