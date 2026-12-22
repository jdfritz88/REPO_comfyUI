// ==========================================
// FREEDOM SYSTEM - ComfyUI "Preview & Pick" panel
// web/preview_pick.js
// ==========================================
// Shows each picture from the batch with a tick box. Nothing saves until you
// click "Save Image". The save folder lives in the node's `save_folder`
// widget, so it is remembered inside the workflow.

import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

// The six prompt orders of STEP 7k (user, 2026-11-09, Q144 = 4) - the same as freedom_prompt_slots nodes.py ORDER_WORDS
const PP_ORDER_WORDS = { 1: "looks, actions, camera", 2: "looks, camera, actions", 3: "actions, looks, camera",
                         4: "actions, camera, looks", 5: "camera, looks, actions", 6: "camera, actions, looks" };

const CSS = `
.pp-root{display:flex;flex-direction:column;height:100%;min-height:300px;font:13px/1.35 system-ui,Segoe UI,sans-serif;color:#ddd;background:#1e1e1e;border:1px solid #444;border-radius:6px;overflow:hidden}
.pp-grid{flex:1;min-height:0;overflow:auto;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;padding:8px} /* 2 across, a 3rd picture starts a new row (user, 2026-11-09: "reset the image box to two across"; 4 across 2026-11-04 to 11-09; 2 across from 2026-11-02, before that as many as fit) */
.pp-card{position:relative;border:2px solid #444;border-radius:6px;overflow:hidden;background:#111;cursor:pointer}
.pp-card.on{border-color:#3fb950;box-shadow:0 0 0 2px #3fb95055}
.pp-card img{display:block;width:100%;height:auto}
.pp-card .tick{position:absolute;top:6px;left:6px;width:20px;height:20px;accent-color:#3fb950;cursor:pointer}
.pp-card .idx{position:absolute;bottom:4px;right:6px;background:#000a;padding:1px 6px;border-radius:8px;font-size:12px}
.pp-empty{padding:24px;color:#888;text-align:center}
.pp-foot{display:flex;flex-direction:column;gap:6px;padding:8px;border-top:1px solid #444}
.pp-row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.pp-foot button{background:#333;color:#ddd;border:1px solid #555;border-radius:4px;padding:4px 10px;cursor:pointer;white-space:nowrap}
.pp-foot button:hover{background:#444}
.pp-foot .save{background:#1f5a2a;border-color:#2e7d3a;color:#e8ffe8;font-weight:700;padding:6px 16px;font-size:13.5px}
.pp-foot .save:disabled{opacity:.45;cursor:default}
.pp-foot .setfolder{background:#26364e;border-color:#39547a;color:#dce9ff}
.pp-foot .status{flex:1;min-width:120px;color:#9cc4ff;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pp-foot .status.err{color:#ff9c9c}
.pp-foot .folder{flex:1;min-width:140px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#cfe2ff}
.pp-foot .lbl{color:#999}
.pp-foot .pathrow{color:#cfe2ff;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;padding-left:2px}
.pp-foot .gap{height:10px}
.pp-foot .autorow{flex-wrap:nowrap}
.pp-foot .autorow .as-state{flex:none;min-width:64px;box-sizing:border-box;white-space:nowrap;text-align:center;background:#222;color:#ddd;border:1px solid #555;border-radius:4px;padding:3px 6px}
.pp-foot .autorow .sw{flex:1;display:flex;gap:4px;min-width:0}
.pp-foot .autorow .sw button{flex:1;min-width:0;background:#333;color:#888}
.pp-foot .autorow .sw .as-off.on{background:#5a5a5a;border-color:#777;color:#fff}
.pp-foot .autorow .sw .as-on.on{background:#2e8b3d;border-color:#3fb950;color:#fff}
.pp-foot .namebox{margin-left:auto;display:flex;gap:6px;align-items:center}
.pp-foot .namebox input{width:150px;background:#222;color:#ddd;border:1px solid #555;border-radius:4px;padding:3px 6px}
.pp-viewer{position:fixed;inset:0;z-index:100000;background:rgba(0,0,0,.88);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:12px 110px;box-sizing:border-box}
/* three rows, nothing on top of the picture (user, 2026-10-02): buttons + message, then the
   picture (it shrinks to fit), then the count. The arrows and the X sit in the side margins. */
.pp-viewer .pic{order:3;flex:0 1 auto;min-height:0;max-width:100%;max-height:100%;object-fit:contain;user-select:none;box-shadow:0 0 30px #000}
.pp-viewer .nav{position:fixed;top:50%;transform:translateY(-50%);width:84px;height:140px;border:none;border-radius:10px;background:rgba(255,255,255,.08);color:#fff;font:64px/1 sans-serif;cursor:pointer}
.pp-viewer .nav:hover{background:rgba(255,255,255,.22)}
.pp-viewer .prev{left:16px}.pp-viewer .next{right:16px}
.pp-viewer .close{position:fixed;top:14px;right:16px;width:52px;height:52px;border:none;border-radius:10px;background:rgba(255,255,255,.08);color:#fff;font:30px/1 sans-serif;cursor:pointer}
.pp-viewer .close:hover{background:rgba(255,80,80,.5)}
.pp-viewer .count{order:4;flex:none;color:#eee;font:20px sans-serif;background:rgba(0,0,0,.6);padding:5px 14px;border-radius:8px}
.pp-viewer .vbar{order:1;flex:none;max-width:100%;display:flex;flex-wrap:nowrap;justify-content:center;gap:10px;align-items:center;pointer-events:none}
.pp-viewer .vbar > *{pointer-events:auto;white-space:nowrap}
.pp-viewer .vbtn{border:none;border-radius:6px;padding:5px 11px;font:13px sans-serif;cursor:pointer;background:#2b5f9e;color:#fff}
.pp-viewer .vbtn:hover{background:#3a74ba}
.pp-viewer .vmsg{color:#eee;font:15px sans-serif;background:rgba(0,0,0,.6);padding:6px 12px;border-radius:8px}
.pp-viewer .vmsg:empty{display:none}
.pp-viewer .vbtn.vdel{background:#a32b2b}
.pp-viewer .vbtn.vdel:hover{background:#c23a3a}
.pp-viewer .vask{color:#fff;font:15px sans-serif;background:rgba(60,0,0,.85);padding:6px 10px;border-radius:8px;display:inline-flex;gap:8px;align-items:center}
.pp-viewer .vask[hidden]{display:none}
.pp-viewer .vmsg.err{color:#f9a}
/* (user, 2026-10-02) a message or the Delete question never changes the picture's size: they sit
   in this line of a fixed height, which is kept even when it is empty */
/* rating row (user, 2026-11-09): under "Send to video workflow queue" and DELETE, not on the picture */
.pp-viewer .vrate{order:1;flex:none;display:flex;gap:10px;justify-content:center;align-items:center}
.pp-viewer .vrate .vbtn{font:15px sans-serif;padding:6px 14px;background:#3a3a3a;border:2px solid transparent}
.pp-viewer .vrate .vbtn:hover{background:#4a4a4a}
.pp-viewer .vrate .vbtn.on{border-color:#ffd54a;background:#4d4526}
.pp-viewer .vrate .r-bad{background:#5a2626}.pp-viewer .vrate .r-bad:hover{background:#7a3030}
.pp-viewer .vrate .vnow{color:#ddd;font:14px sans-serif}
.pp-viewer .vline{order:2;flex:none;height:42px;max-width:100%;display:flex;align-items:center;justify-content:center;overflow:hidden}
.pp-viewer .vline .vmsg{white-space:normal;max-width:100%;text-align:center;font:13px/1.3 sans-serif;padding:3px 10px;
  display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.pp-viewer .vline .vask{font:13px sans-serif;padding:4px 8px}

/* AUTO-SAVE banner (user, 2026-11-01, Q46 = 1) - same look as STEP 7's "... IS IN CHARGE" banner */
.pp-banner { font: bold 13px/1.3 sans-serif; text-align: center; letter-spacing: 0.5px; padding: 5px 8px;
             border-radius: 4px; color: #cfe3a0; background: #232b1a; border: 2px solid #5a6b3a; margin-bottom: 4px; }
.pp-banner.off { color: #ffd9a8; background: #3a2a14; border-color: #e0953a;
                 animation: pppulse 2.4s ease-in-out infinite; }
@keyframes pppulse { 0%, 100% { box-shadow: 0 0 0 0 rgba(224,149,58,0.15); border-color: #b8772d; }
                     50% { box-shadow: 0 0 10px 2px rgba(224,149,58,0.55); border-color: #ffb45e; } }
.pp-lastrun { font-size: 12px; color: #9c9; text-align: center; margin-bottom: 6px; }
.pp-lastrun.bad { color: #f77; font-weight: bold; }
`;

function injectCss() {
    if (document.getElementById("pp-css")) return;
    const s = document.createElement("style");
    s.id = "pp-css";
    s.textContent = CSS;
    document.head.appendChild(s);
}

async function postJSON(route, body) {
    return (await api.fetchApi(route, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body || {}),
    })).json();
}

class PickPanel {
    constructor(node) {
        this.node = node;
        this.files = [];
        this.prefix = "freedom";
        this.root = document.createElement("div");
        this.root.className = "pp-root";
        this.root.innerHTML = `
          <div class="pp-banner"></div>
          <div class="pp-lastrun"></div>
          <div class="pp-grid"><div class="pp-empty">Press Run. Your pictures appear here. Auto-save (banner above) decides whether every picture is also kept in the auto-save folder; "Save Image" keeps the ones you tick in your own folder.</div></div>
          <div class="pp-foot">
            <div class="pp-row autorow">
              <span class="lbl">auto_save</span>
              <span class="as-state"></span>
              <span class="sw" title="On: every picture is also kept in the auto-save folder the moment it is made. Off: only the pictures you save are kept.">
                <button class="as-off">off</button>
                <button class="as-on">on - keep every picture</button>
              </span>
            </div>
            <div class="gap"></div>
            <div class="pp-row">
              <button class="save" disabled>Save Image</button>
              <button class="b-all">Select all</button>
              <button class="b-none">Select none</button>
              <span class="status"></span>
            </div>
            <div class="pp-row">
              <button class="setfolder b-setuser" title="Pick the folder that Save Image writes to - a folder inside REPO_comfyUI\\output (Windows folder window)">Set User Save Folder</button>
              <button class="b-open" title="Open that folder in Explorer">Open Folder</button>
              <span class="namebox"><span class="lbl">filename_prefix</span><input class="user-prefix" type="text" title="The start of the names Save Image gives your pictures, e.g. freedom_00001_.png. Used at the next Save Image press."></span>
            </div>
            <div class="pathrow folder" title=""></div>
            <div class="gap"></div>
            <div class="pp-row">
              <button class="setfolder b-setauto" title="Pick the folder auto-save writes every picture to - a folder inside REPO_comfyUI\\output (Windows folder window)">Set Auto Save Folder</button>
              <button class="b-archive" title="Open the auto-save folder in Explorer - every picture, kept automatically">Open Folder</button>
              <span class="namebox"><span class="lbl">filename_prefix</span><input class="auto-prefix" type="text" title="The start of the names auto-save gives every picture, e.g. img_00001_.png. Used from the next Run."></span>
            </div>
            <div class="pathrow auto-folder" title=""></div>
            <div class="gap"></div>
            <div class="pp-row">
              <button class="tovideo setfolder" title="Send the ticked pictures to the 9-slot video queue">Send selected image to video workflow queue</button>
              <span class="lbl" style="opacity:.8">To send an image to the video generation queue, click the image (or several for a batch), then click this button.</span>
            </div>
          </div>`;
        this.grid = this.root.querySelector(".pp-grid");
        this.saveBtn = this.root.querySelector(".save");
        this.status = this.root.querySelector(".status");
        this.folderEl = this.root.querySelector(".folder");
        this.root.querySelector(".b-setuser").onclick = () => this.setFolder();
        this.root.querySelector(".b-setauto").onclick = () => this.setAutoFolder();
        this.root.querySelector(".tovideo").onclick = () => this.sendToVideoQueue();
        this.root.querySelector(".b-open").onclick = () => postJSON("/freedom/save/open", { folder: this.folder() });
        // The same GET route the old "about AUTO-SAVE" note linked to.
        this.root.querySelector(".b-archive").onclick = () =>
            api.fetchApi("/freedom/save/open_folder?sub=" + encodeURIComponent(this.archiveDir()));
        // STEP 11b layout (user, 2026-11-04, Q78 = 1): each kind of saving has its own rows - Set User Save
        // Folder with Save Image's name and folder, then Set Auto Save Folder with auto-save's own name and
        // folder. The box's own filename_prefix / save_folder / archive_prefix settings are hidden; these
        // fields write them, so they are still saved with the workflow and sent at Run in the same places.
        // Both folders must be inside REPO_comfyUI\output (user, Q79 = 1, "this goes for manual save and auto save").
        this.autoFolderEl = this.root.querySelector(".auto-folder");
        this.userPrefixEl = this.root.querySelector(".user-prefix");
        this.autoPrefixEl = this.root.querySelector(".auto-prefix");
        this.userPrefixEl.onchange = () => this.setNamed("filename_prefix", this.userPrefixEl.value.trim() || "freedom");
        this.autoPrefixEl.onchange = () => {
            const name = this.autoPrefixEl.value.trim().replace(/[\\/]/g, "") || "img";
            const dir = this.archiveDir();
            this.setNamed("archive_prefix", dir ? dir + "/" + name : name);
        };
        for (const el of [this.userPrefixEl, this.autoPrefixEl]) el.addEventListener("keydown", e => e.stopPropagation());
        this.outputDir = "";
        api.fetchApi("/freedom/save/settings").then(r => r.json())
            .then(j => { this.outputDir = j.output || ""; this.refreshFolderDisplay(); }).catch(() => {});
        // AUTO-SAVE banner (user, 2026-11-01, Q46 = 1): follows the auto_save switch at once, and the line
        // under it says what the LAST RUN really did, read from the server - a job sent by a script or by
        // Claude never reaches this page as a live message, so the page asks every few seconds.
        // The auto_save row sits under the pictures, above the Save Image row (user, 2026-11-06). The box's own
        // auto_save setting is hidden and these two buttons write it, the same way as the name and folder fields,
        // so it keeps its place in the saved settings and the phone page still reads it.
        this.asOff = this.root.querySelector(".as-off");
        this.asOn = this.root.querySelector(".as-on");
        this.asState = this.root.querySelector(".as-state");
        this.asOff.onclick = () => { this.setNamed("auto_save", false); this.showBanner(); };
        this.asOn.onclick = () => { this.setNamed("auto_save", true); this.showBanner(); };
        this.banner = this.root.querySelector(".pp-banner");
        this.lastRunEl = this.root.querySelector(".pp-lastrun");
        this.showBanner();
        this.bannerTimer = setInterval(() => {
            if (!this.node.graph) { clearInterval(this.bannerTimer); return; }
            this.showBanner();
        }, 500);
        this.pollLastRun();
        this.lastRunTimer = setInterval(() => {
            if (!this.node.graph) { clearInterval(this.lastRunTimer); return; }
            this.pollLastRun();
        }, 4000);
        this.root.querySelector(".b-all").onclick = () => this.setAll(true);
        this.root.querySelector(".b-none").onclick = () => this.setAll(false);
        this.saveBtn.onclick = () => this.save();
        for (const ev of ["pointerdown", "mousedown", "wheel", "contextmenu"]) {
            this.root.addEventListener(ev, e => e.stopPropagation());
        }
        this.refreshFolderDisplay();
    }

    say(msg, err) { this.status.textContent = msg; this.status.className = "status" + (err ? " err" : ""); }

    // the auto_save switch as it is now (a box without the switch runs with it on - save_pick.py's default)
    // the folder auto-save writes to, read from the archive_prefix setting itself, so the banner and the
    // "Open Auto-save Folder" button always name the real place (user renamed it 2026-11-02, Q51 = 1)
    archiveDir() {
        const w = (this.node.widgets || []).find(x => x.name === "archive_prefix");
        const p = String((w && w.value) || "freedom_auto_save/img").replace(/\\/g, "/");
        return p.includes("/") ? p.slice(0, p.lastIndexOf("/")) : "";
    }
    autoSaveOn() {
        const w = (this.node.widgets || []).find(x => x.name === "auto_save");
        return w ? w.value !== false : true;
    }
    showBanner() {
        const on = this.autoSaveOn();
        this.asOn.classList.toggle("on", on);
        this.asOff.classList.toggle("on", !on);
        this.asState.textContent = on ? "is on" : "is off";
        const key = on + "|" + this.archiveDir();
        if (this.bannerOn === key) return;
        this.bannerOn = key;
        this.banner.textContent = on ? "AUTO-SAVE IS ON - every picture is kept in output/" + this.archiveDir()
                                     : "AUTO-SAVE IS OFF - only the pictures you save are kept";
        this.banner.classList.toggle("off", !on);
        this.showLastRun();
    }
    async pollLastRun() {
        try {
            const r = await (await api.fetchApi("/freedom/save/autosave_status")).json();
            this.lastRun = r && r.last ? r.last : null;
            this.lastRunErr = null;
        } catch (e) { this.lastRunErr = String(e); }
        this.showLastRun();
    }
    showLastRun() {
        const el = this.lastRunEl;
        if (this.lastRunErr) { el.textContent = "Could not ask ComfyUI about the last run (" + this.lastRunErr + ")."; el.className = "pp-lastrun bad"; return; }
        const l = this.lastRun;
        if (!l) { el.textContent = "No run recorded yet."; el.className = "pp-lastrun"; return; }
        const mismatch = !!l.auto_save !== this.autoSaveOn();
        el.textContent = l.line + (mismatch
            ? " PROBLEM - that does not match the switch now (it was changed after the run, or the run came from outside this page)."
            : "");
        el.className = "pp-lastrun" + (mismatch ? " bad" : "");
    }

    _widget() { return (this.node.widgets || []).find(w => w.name === "save_folder"); }
    _named(name) { return (this.node.widgets || []).find(w => w.name === name); }
    setNamed(name, v) {
        const w = this._named(name);
        if (w) { w.value = v; if (w.callback) w.callback(v); }
        this.refreshFolderDisplay();
        this.node.setDirtyCanvas(true, true);
    }

    folder() { const w = this._widget(); return (w && w.value ? String(w.value) : "").trim(); }

    setWidget(path) {
        const w = this._widget();
        if (w) { w.value = path; if (w.callback) w.callback(path); }
        this.refreshFolderDisplay();
        this.node.setDirtyCanvas(true, true);   // mark workflow dirty so it serializes
    }

    refreshFolderDisplay() {
        const f = this.folder();
        this.folderEl.textContent = "Save Image writes to: " + (f || "(not set - click Set User Save Folder)");
        this.folderEl.title = f || "";
        const sub = this.archiveDir().replace(/\//g, "\\");
        const out = this.outputDir || "ComfyUI's output folder";
        const af = sub ? out + "\\" + sub : out;
        this.autoFolderEl.textContent = "Auto-save writes to: " + af;
        this.autoFolderEl.title = af;
        const up = this._named("filename_prefix"), ap = this._named("archive_prefix");
        if (up && document.activeElement !== this.userPrefixEl) this.userPrefixEl.value = String(up.value ?? "");
        if (document.activeElement !== this.autoPrefixEl) {
            const a = String((ap && ap.value) || "freedom_auto_save/img").replace(/\\/g, "/");
            this.autoPrefixEl.value = a.includes("/") ? a.slice(a.lastIndexOf("/") + 1) : a;
        }
    }

    async setFolder() {
        this.say("Folder window is open on your desktop (it may be behind ComfyUI)...");
        const r = await postJSON("/freedom/save/browse", { folder: this.folder() });
        if (r.ok) { this.setWidget(r.folder); this.say("Save folder set to " + r.folder); }
        else this.say(r.cancelled ? "Folder unchanged." : (r.outside ? r.error : "Could not open folder window: " + (r.error || "")), !r.cancelled);
    }

    // Set Auto Save Folder (user, 2026-11-04, Q78 = 1, Q79 = 1): a folder inside REPO_comfyUI\output; auto-save's
    // own setting holds it as "<folder inside output>/<name>", which is what ComfyUI's saving code takes.
    async setAutoFolder() {
        this.say("Folder window is open on your desktop (it may be behind ComfyUI)...");
        const dir = this.archiveDir();
        const start = this.outputDir ? (dir ? this.outputDir + "\\" + dir.replace(/\//g, "\\") : this.outputDir) : "";
        const r = await postJSON("/freedom/save/browse", { folder: start, kind: "auto" });
        if (r.ok) {
            const name = (this.autoPrefixEl.value || "img").trim() || "img";
            this.setNamed("archive_prefix", r.sub ? r.sub + "/" + name : name);
            this.say("Auto-save folder set to " + r.folder + " (from the next Run)");
        } else this.say(r.cancelled ? "Folder unchanged." : (r.outside ? r.error : "Could not open folder window: " + (r.error || "")), !r.cancelled);
    }

    render(message) {
        const files = (message && message.freedom_files) || [];
        if (message && message.freedom_folder && message.freedom_folder[0]) {
            // server resolved the folder (e.g. filled a blank widget with the default)
            const resolved = message.freedom_folder[0];
            if (!this.folder()) this.setWidget(resolved); else this.refreshFolderDisplay();
        }
        this.refreshFolderDisplay();
        const arch = (message && Array.isArray(message.freedom_archived)) ? message.freedom_archived : [];
        // archive copy i belongs to picture i (save_pick.py makes them in the same order)
        // which prompt order (1-6) made each picture, from STEP 7k (user, 2026-11-09); one entry per picture
        const ords = (message && Array.isArray(message.freedom_order)) ? message.freedom_order : [];
        this.files = files.map((f, i) => ({ ...f, on: files.length === 1, archived: arch[i] || null, order: ords[i] || null }));
        this.drawGrid();
        if (!files.length) { this.grid.innerHTML = `<div class="pp-empty">No pictures came out of this run.</div>`; return; }
        this.pollLastRun();                              // this run's auto-save result, from the server
        this.say(files.length === 1
            ? "1 picture ready. Click \"Save Image\" to keep it in your folder."
            : files.length + " pictures. Tick the ones you want, then \"Save Selected Images\".");
    }

    // The picture cards, drawn from this.files - also after a DELETE, so the box, the
    // viewer's list and the Save button always describe the same pictures.
    drawGrid() {
        this.urls = [];                       // every picture still here, for the viewer
        this.grid.innerHTML = "";
        if (!this.files.length) {
            this.grid.innerHTML = `<div class="pp-empty">No pictures here.</div>`;
            this.updateButtons();
            return;
        }
        const total = this.files.length;
        this.files.forEach((f, i) => {
            const card = document.createElement("div");
            card.className = "pp-card" + (f.on ? " on" : "");
            const url = api.apiURL("/view?filename=" + encodeURIComponent(f.filename)
                + "&subfolder=" + encodeURIComponent(f.subfolder) + "&type=temp&t=" + Date.now());
            card.innerHTML = `<img src="${url}" alt=""><input class="tick" type="checkbox" ${f.on ? "checked" : ""}>`
                + `<span class="idx">${i + 1} of ${total}${f.width ? " - " + f.width + "x" + f.height : ""}`
                + `${f.order ? " - order " + f.order : ""}</span>`;
            const tick = card.querySelector(".tick");
            const toggle = (v) => { f.on = v; tick.checked = v; card.classList.toggle("on", v); this.updateButtons(); };
            card.onclick = (e) => { if (e.target !== tick) toggle(!f.on); };
            tick.onchange = () => toggle(tick.checked);
            this.urls.push(url);
            card.ondblclick = () => this.openViewer(i);
            card.title = (f.order ? `Made with prompt order ${f.order} (${PP_ORDER_WORDS[f.order] || ""}).
` : "")
                + "Click = select / unselect.  Double-click = open full size.";
            this.grid.appendChild(card);
        });
        this.updateButtons();
    }

    // DELETE (user, 2026-10-01, choice 3): every copy of one picture - the 12b copy, its
    // archive copy, and any Save Image copy - goes to the Windows Recycle Bin. The picture
    // leaves this box only when nothing went wrong; a copy already gone is not a problem.
    async deletePicture(f) {
        let r = null;
        try {
            r = await postJSON("/freedom/save/delete", { file: f.filename, archive: f.archived });
        } catch (e) { r = null; }
        if (!r || typeof r !== "object" || r.ok === undefined) {
            return { ok: false, text: "ComfyUI gave no proper answer - nothing was deleted from this box. (Was ComfyUI restarted after the update?)" };
        }
        if (!r.ok) {
            return { ok: false, text: "Not deleted: " + (r.errors || []).join("; ")
                + (r.removed && r.removed.length ? " (already moved to the Recycle Bin: " + r.removed.join(", ") + ")" : "") };
        }
        const k = this.files.indexOf(f);
        if (k !== -1) this.files.splice(k, 1);
        this.drawGrid();
        const gone = (r.removed || []).join(", ") || "nothing (no copies were left)";
        this.say(`Deleted: ${gone} -> Recycle Bin. ${this.files.length} picture(s) left.`);
        return { ok: true, text: `Moved to the Recycle Bin: ${gone}.` };
    }

    // Double-click a picture: it opens large ON TOP OF ComfyUI (no new tab, so Chrome
    // can never block it), with arrows left and right, the arrow keys, a "2 of 4" count,
    // and an X. Esc or a click on the dark area closes it (user, 2026-09-30, Q = 1).
    // Top bar (user, 2026-10-01): "Send to video workflow queue" and "DELETE".
    openViewer(start) {
        if (!(this.urls || []).length) return;
        document.querySelector(".pp-viewer")?.remove();
        const v = document.createElement("div");
        v.className = "pp-viewer";
        v.innerHTML = `<img class="pic" alt="">
          <button class="nav prev" title="Previous picture (left arrow key)">&#8249;</button>
          <button class="nav next" title="Next picture (right arrow key)">&#8250;</button>
          <button class="close" title="Close (Esc)">&#10005;</button>
          <div class="vbar">
            <button class="vbtn v-video" title="Send the picture you are looking at to the 9-slot video queue">Send to video workflow queue</button>
            <button class="vbtn vdel v-del" title="Move every copy of this picture to the Recycle Bin">DELETE</button>
          </div>
          <div class="vrate">
            <button class="vbtn r-good" title="Rate this picture good. STEP 11c counts it by art model, prompt order and LoRAs.">&#128077; good</button>
            <button class="vbtn r-okay" title="Rate this picture barely okay. STEP 11c counts it.">&#128528; barely okay</button>
            <button class="vbtn r-bad" title="Rate this picture bad: STEP 11c counts it, then it is deleted like DELETE (you confirm first).">&#128078; bad</button>
            <span class="vnow"></span>
          </div>
          <div class="vline">
            <span class="vask" hidden>Delete this picture everywhere (12b, the archive, your save folder)?
              <button class="vbtn vdel v-yes">Confirm</button><button class="vbtn v-no">Cancel</button></span>
            <span class="vmsg"></span>
          </div>
          <div class="count"></div>`;
        const pic = v.querySelector(".pic"), count = v.querySelector(".count"), vmsg = v.querySelector(".vmsg");
        const ask = v.querySelector(".vask");
        let i = Math.min(start, this.urls.length - 1), askedAt = 0, busy = false;
        const many = () => this.urls.length > 1;
        const tell = (t, err) => { vmsg.textContent = t; vmsg.className = "vmsg" + (err ? " err" : ""); };
        const closeAsk = () => { ask.hidden = true; askedAt = 0; };
        // Ratings (user, 2026-11-09): good and barely okay only record; bad records, then does DELETE's own
        // Confirm / Cancel. Rating a picture again replaces its earlier rating. The rating stays after a delete.
        const RATE_WORDS = { good: "good", okay: "barely okay", bad: "bad" };
        const rateBtns = { good: v.querySelector(".r-good"), okay: v.querySelector(".r-okay"), bad: v.querySelector(".r-bad") };
        const vnow = v.querySelector(".vnow");
        const showRating = (r) => {
            for (const [k, b] of Object.entries(rateBtns)) b.classList.toggle("on", k === r);
            vnow.textContent = r ? "rated: " + RATE_WORDS[r] : "not rated yet";
        };
        const loadRating = async () => {
            const f = this.files[i]; if (!f) return;
            let r = null;
            try { r = await (await api.fetchApi("/freedom/ratings/get?file=" + encodeURIComponent(f.filename))).json(); } catch (e) { r = null; }
            if (this.files[i] === f) showRating(r && r.picture ? r.picture.rating : null);
        };
        const rateNow = async (rating) => {
            const f = this.files[i];
            if (!f) return false;
            let r = null;
            try { r = await postJSON("/freedom/ratings/rate", { file: f.filename, rating }); } catch (e) { r = null; }
            if (!r || !r.ok) { tell((r && r.error) || "ComfyUI gave no proper answer - the rating was not saved. (Was ComfyUI restarted after the update?)", true); return false; }
            showRating(rating);
            window.dispatchEvent(new CustomEvent("freedom-rated"));
            return true;
        };
        for (const k of ["good", "okay"]) rateBtns[k].onclick = async (e) => {
            e.stopPropagation(); closeAsk();
            if (await rateNow(k)) tell(`Rated ${RATE_WORDS[k]} - counted in STEP 11c.`);
        };
        rateBtns.bad.onclick = async (e) => {
            e.stopPropagation();
            if (busy) return;
            if (!(await rateNow("bad"))) return;
            ask.hidden = false; askedAt = performance.now();
            tell("Rated bad - counted in STEP 11c. Confirm to delete it, or Cancel to keep it (the rating stays).");
        };
        const show = () => {
            pic.src = this.urls[i];
            showRating(null); loadRating();
            const o = this.files[i]?.order;
            count.textContent = (i + 1) + " of " + this.urls.length
                + (o ? " - prompt order " + o + " (" + (PP_ORDER_WORDS[o] || "") + ")" : "");
            [v.querySelector(".prev"), v.querySelector(".next")].forEach(n => { n.style.display = many() ? "" : "none"; });
        };
        const step = (d) => { const n = this.urls.length; i = (i + d + n) % n; closeAsk(); tell(""); show(); };
        const close = () => { v.remove(); document.removeEventListener("keydown", onKey, true); };
        v.querySelector(".v-video").onclick = (e) => {
            e.stopPropagation(); closeAsk();
            this.sendToVideoQueue([this.files[i]], tell, `picture ${i + 1}`);
        };
        v.querySelector(".v-del").onclick = (e) => {
            e.stopPropagation();
            if (busy) return;
            ask.hidden = false; askedAt = performance.now(); tell("");
        };
        v.querySelector(".v-no").onclick = (e) => { e.stopPropagation(); closeAsk(); tell("Cancelled - nothing was deleted."); };
        v.querySelector(".v-yes").onclick = async (e) => {
            e.stopPropagation();
            if (!askedAt || performance.now() - askedAt < 500 || busy) return;   // no double-click through
            closeAsk(); busy = true; tell("Deleting...");
            const f = this.files[i];
            const r = f ? await this.deletePicture(f) : { ok: false, text: "That picture is no longer here." };
            busy = false;
            if (!r.ok) { tell(r.text, true); return; }
            if (!this.urls.length) { close(); return; }          // the last one: nothing left to show
            i = Math.min(i, this.urls.length - 1);               // the next picture moves into its place
            show(); tell(r.text);
        };
        // Keys go to the viewer only while it is open, so ComfyUI's own shortcuts don't fire.
        const onKey = (e) => {
            if (e.key === "ArrowLeft" && many()) step(-1);
            else if (e.key === "ArrowRight" && many()) step(1);
            else if (e.key === "Escape") { if (!ask.hidden) closeAsk(); else close(); }
            else return;
            e.preventDefault(); e.stopPropagation();
        };
        v.querySelector(".prev").onclick = (e) => { e.stopPropagation(); step(-1); };
        v.querySelector(".next").onclick = (e) => { e.stopPropagation(); step(1); };
        v.querySelector(".close").onclick = (e) => { e.stopPropagation(); close(); };
        pic.onclick = (e) => e.stopPropagation();          // clicking the picture keeps it open
        // The dark area does NOT close the viewer (user, 2026-10-02) - only the X or Esc do.
        for (const ev of ["pointerdown", "mousedown", "wheel", "contextmenu", "dblclick"]) {
            v.addEventListener(ev, e => e.stopPropagation());
        }
        document.addEventListener("keydown", onKey, true);
        document.body.appendChild(v);
        show();
    }

    setAll(v) {
        this.files.forEach(f => f.on = v);
        [...this.grid.querySelectorAll(".pp-card")].forEach(c => {
            c.classList.toggle("on", v);
            c.querySelector(".tick").checked = v;
        });
        this.updateButtons();
    }

    updateButtons() {
        const n = this.files.filter(f => f.on).length;
        this.saveBtn.disabled = n === 0;
        this.saveBtn.textContent = this.files.length <= 1 ? "Save Image" : "Save Selected Images (" + n + ")";
    }

    // Box button: the ticked pictures. Viewer button: the picture on screen (list, tell, label).
    async sendToVideoQueue(list, tell, label) {
        const say = tell || ((t, err) => this.say(t, err));
        const picked = (list || this.files.filter(f => f.on)).filter(Boolean);
        if (!picked.length) { say("Click the picture(s) you want first, then Send selected image to video workflow queue.", true); return; }
        const refs = picked.map(f => ({ filename: f.filename, subfolder: f.subfolder, type: "temp" }));
        try {
            const r = await postJSON("/freedom/video/enqueue", { images: refs, prompt: "" });
            if (!r || !r.ok) { say("Video queue error" + (r && r.error ? ": " + r.error : "") + " - nothing was sent.", true); return; }
            let msg = (r.added
                ? `Sent ${label || r.added} to the video queue`
                : "Not sent") + (r.full ? ` (the queue is full - ${picked.length - r.added} didn't fit)` : "") + ".";
            // Auto-start presses Run on the workflow on screen - only right when that IS the video
            // workflow. From the picture workflow it would start another round of pictures
            // (found 2026-10-01), so there the picture just waits in the queue.
            const hasVideoQueue = (window.app?.graph?._nodes || []).some(n => n.comfyClass === "FreedomVideoQueue");
            if (r.auto_start && r.added && hasVideoQueue && window.app.queuePrompt) {
                window.app.queuePrompt(0, 1);
                msg += "  Auto-starting...";
            } else if (r.added) {
                msg += "  It is waiting in the queue - open the video workflow and press Run to make the video.";
            }
            say(msg, !r.added);
        } catch (e) {
            say("Video queue not found - add a 'Freedom: Video Queue' node / open the video workflow. (" + e + ")", true);
        }
    }

    async save() {
        const picked = this.files.filter(f => f.on).map(f => f.filename);
        if (!picked.length) return;
        if (!this.folder()) { this.say("Set a save folder first (button below).", true); return; }
        this.saveBtn.disabled = true;
        this.say("Saving...");
        // the name as the field shows it now, not as it was at the last run (user, 2026-11-04: "WORKING")
        const pw = this._named("filename_prefix");
        const r = await postJSON("/freedom/save/pick", { files: picked, prefix: String((pw && pw.value) || "freedom"), folder: this.folder() });
        if (r.saved && r.saved.length) {
            const names = r.saved.map(p => p.split(/[\\/]/).pop()).join(", ");
            this.say("Saved " + r.saved.length + " to " + r.folder + "  (" + names + ")"
                + (r.errors && r.errors.length ? "  - problems: " + r.errors.join("; ") : ""),
                !!(r.errors && r.errors.length));
        } else {
            this.say("Nothing saved: " + ((r.errors || []).join("; ") || r.error || "unknown error"), true);
        }
        this.updateButtons();
    }
}

app.registerExtension({
    name: "freedom.preview_pick",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== "FreedomPreviewPick") return;
        injectCss();
        const onNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            if (onNodeCreated) onNodeCreated.apply(this, arguments);
            const panel = new PickPanel(this);
            this.__pp = panel;
            const pw = this.addDOMWidget("preview_pick", "FREEDOM_PREVIEW_PICK", panel.root, { serialize: false, hideOnZoom: false });
            // The panel takes NO spot in the saved settings (user, 2026-11-01, Q47 = 1). It used to save an empty
            // spot between save_folder and auto_save; the phone page reads the saved settings by position from the
            // box's inputs (which have no panel), so auto_save got that empty spot and archive_prefix got "True" -
            // phone runs archived nothing, or wrote output/True_NNNNN_.png. ComfyUI skips a widget whose own
            // serialize is false, both when saving and when reading back (the options flag alone did not do that).
            if (pw) pw.serialize = false;
            // One picture display, not two: the server still reports the pictures
            // under "images" (the phone and /history need that), but the desktop
            // must not draw them a second time under the picker. hideOutputImages
            // is the frontend's own switch for this (used by its ImageCompositor).
            this.hideOutputImages = true;
            // auto_save is created from INPUT_TYPES BEFORE the picker panel, but
            // workflows saved before it existed store [prefix, folder, <panel>].
            // Keep the panel's slot third so those old values land where they
            // belong and auto_save falls back to its default (on).
            // Same for archive_prefix: both new settings go after the panel, in
            // this order, so old saves never shift into them.
            const ws = this.widgets || [];
            for (const name of ["auto_save", "archive_prefix"]) {
                const ai = ws.findIndex(x => x.name === name);
                const pi = ws.findIndex(x => x.name === "preview_pick");
                if (ai !== -1 && pi !== -1 && ai < pi) ws.push(ws.splice(ai, 1)[0]);
            }
            // filename_prefix, save_folder, archive_prefix (Q78 = 1) and auto_save (user, 2026-11-06) are shown
            // and changed in the panel's own rows
            for (const w of this.widgets || []) {
                if (["filename_prefix", "save_folder", "archive_prefix", "auto_save"].includes(w.name)) {
                    w.type = "hidden"; w.hidden = true; w.computeSize = () => [0, -4];
                }
            }
            this.setSize([640, 720]);
            // keep the folder line in sync if the user edits the widget text directly
            const w = (this.widgets || []).find(x => x.name === "save_folder");
            if (w) {
                const cb = w.callback;
                w.callback = (v) => { if (cb) cb(v); panel.refreshFolderDisplay(); };
            }
        };
        // Workflows saved before 2026-11-01 hold the panel's empty spot third: [prefix, folder, ""] or
        // [prefix, folder, "", auto_save, archive_prefix]. Read back by position, auto_save would get the "" -
        // so put every value where it belongs. The new layout never has "" third (auto_save is true/false).
        const onConfigure = nodeType.prototype.onConfigure;
        nodeType.prototype.onConfigure = function (info) {
            const r = onConfigure ? onConfigure.apply(this, arguments) : undefined;
            const wv = info && info.widgets_values;
            if (Array.isArray(wv) && (wv.length === 3 || wv.length === 5) && wv[2] === "") {
                const set = (name, v) => { const w = (this.widgets || []).find(x => x.name === name); if (w) w.value = v; };
                set("filename_prefix", wv[0]);
                set("save_folder", wv[1]);
                set("auto_save", wv.length === 5 ? wv[3] !== false : true);
                set("archive_prefix", wv.length === 5 && typeof wv[4] === "string" && wv[4].trim() ? wv[4] : "freedom_auto_save/img");
            }
            if (this.__pp) this.__pp.refreshFolderDisplay();
            return r;
        };
        const onExecuted = nodeType.prototype.onExecuted;
        nodeType.prototype.onExecuted = function (message) {
            if (onExecuted) onExecuted.apply(this, arguments);
            if (this.__pp) this.__pp.render(message);
        };
    },
});
