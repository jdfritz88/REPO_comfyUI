// ==========================================================================
// FREEDOM SYSTEM - compare copy from and copy to (user, 2026-12-02).
//
// A screen-only box (FreedomFolderCompare) with two columns side by side. Column 1 shows the COPY FROM folder and
// column 2 the COPY TO folder of box 13d's batch folders box (FreedomSpringSource); both follow that box by
// themselves, and each column's Browse button sets that box's folder. Browse opens a folder list inside the box (the
// ComfyUI PC's folders: tap one to go in, Up, Drives, "Use this folder"), so it works on the phone as on the PC; the
// copy to column can also name a new folder, made when the first picture is saved. Only pictures are shown (png, jpg,
// webp, gif, bmp, tiff, avif, heic; user, 2026-12-02, Q246 = 1). In each column: row 1 the folder and Browse, then
// the sub-folder row (user, 2026-12-02, Q249 = 2: "let me dial into the sub folders"): where you are ("images >
// complete > natsuki"), All, Up, and a button per folder inside that holds pictures. Dialling in only narrows what the
// column shows - box 13d's folders stay as they are. When one column dials into a folder, the other dials into the
// folder with the same name too, when it has one; Up follows when the other sits in a folder of the same name; All
// always follows. Row 2 a strip of three thumbnails with an arrow on each side that slides through the sub-folder's
// pictures (and those of the folders inside it), row 3 a large view. A click on a thumbnail shows it in its own
// column's view, finds the picture with the same name in the other column (the same path inside each column's
// sub-folder), shows it there and slides that column's strip so it sits in the middle of the three. Both columns work the same way; the one clicked last leads. Column 2, row 4: the green
// Rerun button makes the shown picture again through Qwen (it sets 13d's copy from photo to that picture with
// "write over" on, queues it the way Run does, and puts 13d's settings back). Every part can be made bigger or
// smaller by its corner handle; the thumbnails and the view's picture grow and shrink with their part.
// Server side: /freedom/compare/list, /freedom/compare/folders and /freedom/compare/image (../__init__.py).
// ==========================================================================
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const CSS = `
.ffc-root{display:flex;gap:8px;font:12px/1.4 system-ui,Segoe UI,sans-serif;color:#ddd;background:#1c1c1c;
  border:1px solid #444;border-radius:6px;padding:8px;box-sizing:border-box;align-items:flex-start;overflow:auto}
.ffc-col{display:flex;flex-direction:column;gap:6px;border:1px solid #444;background:#262626;border-radius:5px;
  padding:6px;box-sizing:border-box;flex:1 1 0;min-width:220px;resize:horizontal;overflow:auto}
.ffc-row1{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.ffc-lbl{font-weight:700;color:#cde3ff}
.ffc-path{background:#111;color:#f0c060;border:1px solid #444;border-radius:4px;padding:4px 6px;overflow-wrap:anywhere;
  flex:1 1 100%;resize:vertical;overflow:auto;min-height:1.6em}
.ffc-btn{font:12px sans-serif;padding:6px 10px;background:#333;color:#eee;border:1px solid #666;border-radius:3px;cursor:pointer}
.ffc-btn:hover{background:#444}
.ffc-strip{display:flex;gap:4px;align-items:stretch;height:130px;min-height:50px;resize:vertical;overflow:hidden;
  border:1px solid #3a3a3a;border-radius:4px;padding:3px;box-sizing:border-box}
.ffc-arrow{font:20px sans-serif;width:30px;flex:0 0 30px;background:#333;color:#eee;border:1px solid #666;border-radius:3px;cursor:pointer}
.ffc-arrow:hover{background:#444}
.ffc-thumb{flex:1 1 0;min-width:0;display:flex;flex-direction:column;align-items:center;cursor:pointer;border:2px solid transparent;
  border-radius:4px;background:#1a1a1a;overflow:hidden}
.ffc-thumb.sel{border-color:#3fa851}
.ffc-thumb img{flex:1 1 0;min-height:0;width:100%;object-fit:contain}
.ffc-thumb span{font-size:10.5px;color:#bbb;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
.ffc-count{color:#9cc4ff;font-size:11px}
.ffc-view{height:420px;min-height:80px;resize:vertical;overflow:hidden;border:1px solid #3a3a3a;border-radius:4px;
  background:#e9e9e9;display:flex;align-items:center;justify-content:center;box-sizing:border-box}
.ffc-view img{max-width:100%;max-height:100%;object-fit:contain}
.ffc-view .none{color:#555;padding:8px;text-align:center}
.ffc-cap{color:#ccc;overflow-wrap:anywhere;min-height:1.3em}
.ffc-rerun{font:14px sans-serif;padding:10px 14px;background:#2e8b3e;border:1px solid #3fa851;color:#fff;font-weight:700;
  border-radius:4px;cursor:pointer}
.ffc-rerun:hover{background:#38a04a}
.ffc-rerun.again{background:#b8860b;border-color:#e0a82e}
.ffc-msg{color:#9cc4ff;min-height:1.3em;overflow-wrap:anywhere}
.ffc-sub{display:flex;flex-direction:column;gap:4px;border:1px solid #3a3a3a;border-radius:4px;padding:4px}
.ffc-sub .bar{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.ffc-sub .where{color:#cde3ff;flex:1 1 auto;overflow-wrap:anywhere}
.ffc-sub .dirs{display:flex;gap:4px;flex-wrap:wrap;max-height:120px;overflow:auto;resize:vertical}
.ffc-sub .dirs:empty{display:none}
.ffc-sub .ffc-dir{padding:5px 8px}
.ffc-pick{display:none;flex-direction:column;gap:6px;border:1px solid #5a6a7a;background:#1d242b;border-radius:5px;padding:6px}
.ffc-pick.open{display:flex}
.ffc-pick .where{color:#f0c060;overflow-wrap:anywhere}
.ffc-pick .note{color:#aaa;font-size:11px}
.ffc-pick .bar{display:flex;gap:6px;flex-wrap:wrap}
.ffc-use{font:12px sans-serif;padding:6px 10px;background:#2e8b3e;border:1px solid #3fa851;color:#fff;font-weight:700;border-radius:3px;cursor:pointer}
.ffc-dirs{display:flex;flex-direction:column;gap:3px;max-height:260px;overflow:auto;resize:vertical}
.ffc-dir{text-align:left;font:13px sans-serif;padding:8px;background:#2b3135;color:#eee;border:1px solid #3c454b;border-radius:3px;cursor:pointer;overflow-wrap:anywhere}
.ffc-dir:hover{background:#354047}
.ffc-new{box-sizing:border-box;width:100%;background:#111;color:#eee;border:1px solid #555;border-radius:3px;padding:5px 8px;font:16px system-ui,Segoe UI,sans-serif}
.ffc-msg.err{color:#f99}
`;
function css() {
  let s = document.getElementById("ffc-css");
  if (!s) { s = document.createElement("style"); s.id = "ffc-css"; document.head.appendChild(s); }
  s.textContent = CSS;
}
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
async function jpost(url, body) {
  const r = await api.fetchApi(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  try { return await r.json(); } catch (e) { return { ok: false, error: "ComfyUI answered with HTTP " + r.status }; }
}
const batchBox = () => (app.graph?._nodes || []).find((n) => n.comfyClass === "FreedomSpringSource" || n.type === "FreedomSpringSource");
const wOf = (node, name) => node?.widgets?.find((w) => w.name === name);
const imgURL = (folder, rel, t, size) => api.apiURL("/freedom/compare/image?folder=" + encodeURIComponent(folder)
  + "&rel=" + encodeURIComponent(rel) + (size ? "&size=" + size : "") + "&t=" + encodeURIComponent(t || 0));

class Column {
  constructor(panel, key, title, widget, browseWhich) {
    Object.assign(this, { panel, key, widget, browseWhich, folder: "", pics: [], times: {}, start: 0, selected: "" });
    this.root = el("div", "ffc-col");
    const r1 = el("div", "ffc-row1");
    r1.append(el("span", "ffc-lbl", title));
    const browse = el("button", "ffc-btn", "Browse");
    browse.title = "Pick another folder of the ComfyUI PC from a list in this box. It also changes this folder in box 13d.";
    browse.onclick = () => this.browse();
    r1.append(browse);
    this.path = el("div", "ffc-path", "(no folder)");
    r1.append(this.path);
    // the folder list Browse opens, inside the box
    this.pickEl = el("div", "ffc-pick");
    this.pickWhere = el("div", "where");
    this.pickNote = el("div", "note");
    const bar = el("div", "bar");
    const up = el("button", "ffc-btn", "Up"), drives = el("button", "ffc-btn", "Drives");
    const use = el("button", "ffc-use", "Use this folder"), cancel = el("button", "ffc-btn", "Cancel");
    up.title = "Go to the folder that holds this one."; drives.title = "Show the PC's drives.";
    use.title = "Set this column's folder, here and in box 13d."; cancel.title = "Close the list; nothing changes.";
    up.onclick = () => this.listFolders(this.pickParent ?? "");
    drives.onclick = () => this.listFolders("");
    use.onclick = () => this.useFolder();
    cancel.onclick = () => this.pickEl.classList.remove("open");
    bar.append(up, drives, use, cancel);
    this.pickEl.append(this.pickWhere, this.pickNote, bar);
    if (key === "to") {
      this.newName = el("input", "ffc-new");
      this.newName.type = "text"; this.newName.enterKeyHint = "done"; this.newName.spellcheck = false;
      this.newName.placeholder = "Or type a new folder's name to make inside it";
      this.newName.title = "A new folder inside the folder shown above; it is made when the first picture is saved into it.";
      this.pickEl.append(this.newName);
    }
    this.pickDirs = el("div", "ffc-dirs");
    this.pickEl.append(this.pickDirs);
    this.count = el("div", "ffc-count");
    const strip = el("div", "ffc-strip");
    const left = el("button", "ffc-arrow", "◀"), right = el("button", "ffc-arrow", "▶");
    left.title = "Slide the pictures left"; right.title = "Slide the pictures right";
    left.onclick = () => this.slide(-1); right.onclick = () => this.slide(1);
    this.slots = [0, 1, 2].map(() => {
      const t = el("div", "ffc-thumb"); const im = el("img"); const s = el("span");
      im.draggable = false; t.append(im, s); t.onclick = () => this.pick(t.dataset.rel || ""); return t;
    });
    strip.append(left, ...this.slots, right);
    this.view = el("div", "ffc-view");
    this.cap = el("div", "ffc-cap");
    // the sub-folder row
    this.sub = "";
    this.all = [];
    this.subEl = el("div", "ffc-sub");
    const subBar = el("div", "bar");
    this.crumb = el("span", "where");
    const allB = el("button", "ffc-btn", "All"), upB = el("button", "ffc-btn", "Up");
    allB.title = "Show every picture of this column's folder again (the other column follows).";
    upB.title = "Go back one folder.";
    allB.onclick = () => { this.setSub(""); this.panel.follow(this, "all"); };
    upB.onclick = () => {
      if (!this.sub) return this.panel.say("This column already shows its whole folder.", true);
      const left = this.sub.split("/").pop();
      this.setSub(this.sub.split("/").slice(0, -1).join("/"));
      this.panel.follow(this, "up", left);
    };
    subBar.append(this.crumb, allB, upB);
    this.subDirs = el("div", "dirs");
    this.subEl.append(subBar, this.subDirs);
    this.root.append(r1, this.pickEl, this.subEl, this.count, strip, this.view, this.cap);
  }
  browse() {
    if (!batchBox()) return this.panel.say("box 13d (the batch folders box) is not in this workflow.", true);
    if (this.pickEl.classList.toggle("open")) this.listFolders(this.folder);   // a second press closes the list
  }
  async listFolders(folder) {
    const d = await jpost("/freedom/compare/folders", { folder });
    if (!d.ok) return this.panel.say("The folder list could not be read: " + (d.error || "no answer"), true);
    this.pickAt = d.folder; this.pickParent = d.parent;
    this.pickWhere.textContent = d.drives ? "The PC's drives" : d.folder;
    this.pickNote.textContent = d.drives ? "Tap a drive to open it."
      : `${d.pictures} picture${d.pictures === 1 ? "" : "s"} directly in this folder (folders inside it count too). Tap a folder to open it.`;
    this.pickDirs.replaceChildren();
    if (!d.folders.length) this.pickDirs.append(el("div", "note", "No folders inside this one."));
    for (const name of d.folders) {
      const b = el("button", "ffc-dir", "📁 " + name);
      b.onclick = () => this.listFolders(d.drives ? name : d.folder.replace(/[\\/]+$/, "") + "\\" + name);
      this.pickDirs.append(b);
    }
    this.pickDirs.scrollTop = 0;
  }
  useFolder() {
    const box = batchBox();
    if (!box) return this.panel.say("box 13d (the batch folders box) is not in this workflow.", true);
    if (!this.pickAt) return this.panel.say("Open a drive and a folder first; a drive list is not a folder.", true);
    const extra = (this.newName?.value || "").trim();
    if (/[<>:"|?*]/.test(extra) || extra.startsWith("..")) return this.panel.say("A folder name cannot hold < > : \" | ? * or start with ..", true);
    const folder = this.pickAt.replace(/[\\/]+$/, "") + (extra ? "\\" + extra.replace(/\//g, "\\") : "");
    const w = wOf(box, this.widget);
    if (w) { w.value = folder; w.callback?.(folder); }
    box.setDirtyCanvas?.(true, true);
    if (this.newName) this.newName.value = "";
    this.pickEl.classList.remove("open");
    this.panel.say("Folder set, here and in box 13d: " + folder + (extra ? " (made when the first picture is saved into it)" : ""));
    this.panel.refresh(true);
  }
  async load(folder) {
    if (folder !== this.folder) this.sub = "";              // another folder: start at its top again
    this.folder = folder;
    this.path.textContent = folder || "(no folder)";
    if (!folder) { this.all = []; this.times = {}; return this.setSub("", true); }
    const d = await jpost("/freedom/compare/list", { folder });
    if (!d.ok) { this.all = []; this.times = {}; this.setSub("", true); this.count.textContent = d.error; return; }
    this.all = d.pictures.map((p) => p[0]);
    this.times = Object.fromEntries(d.pictures);
    this.setSub(this.all.some((r) => r.startsWith(this.sub + "/")) ? this.sub : "", true);
  }
  // A picture's path inside this column's sub-folder, and back: "images/complete/natsuki/x.png" <-> "x.png".
  local(rel) { return this.sub && rel.startsWith(this.sub + "/") ? rel.slice(this.sub.length + 1) : rel; }
  full(key) { return this.sub ? this.sub + "/" + key : key; }
  // The folders right inside the sub-folder that hold pictures (in them or deeper).
  children() {
    const pre = this.sub ? this.sub + "/" : "", out = new Set();
    for (const r of this.all) if (r.startsWith(pre)) { const rest = r.slice(pre.length).split("/"); if (rest.length > 1) out.add(rest[0]); }
    return [...out].sort((a, b) => a.localeCompare(b, undefined, { sensitivity: "base" }));
  }
  // Show one sub-folder ("" = the whole folder). keep = the same sub-folder, reloaded: the strip stays where it was.
  setSub(sub, keep = false) {
    const pre = sub ? sub + "/" : "";
    if (!keep || sub !== this.sub) this.start = 0;
    this.sub = sub;
    this.pics = this.all.filter((r) => r.startsWith(pre));
    this.start = Math.max(0, Math.min(this.start, this.pics.length - 3));
    this.crumb.textContent = "Sub-folder: " + (sub ? sub.split("/").join(" > ") : "(all)");
    const kids = this.children();
    this.subDirs.replaceChildren(...kids.map((name) => {
      const b = el("button", "ffc-dir", "📁 " + name);
      b.title = "Show only the pictures in " + name + " (the other column follows when it has a folder with this name).";
      b.onclick = () => { this.setSub(this.full(name)); this.panel.follow(this, "in", name); };
      return b;
    }));
    this.draw();
  }
  slide(step) {
    this.start = Math.max(0, Math.min(this.start + step, this.pics.length - 3));
    this.draw();
  }
  centre(rel) {
    const i = this.pics.indexOf(rel);
    if (i >= 0) this.start = Math.max(0, Math.min(i - 1, this.pics.length - 3));
  }
  pick(rel) {
    if (rel) this.panel.lead(this, rel);
  }
  show(rel) {
    this.selected = rel;
    const key = this.folder + "|" + rel + "|" + (this.times[rel] ?? "none");
    if (key === this.shown) return this.draw();          // the same picture, unchanged: no reload, no flicker
    this.shown = key;
    this.view.innerHTML = "";
    if (!rel) { this.cap.textContent = ""; return this.draw(); }
    if (this.times[rel] == null) {
      this.view.append(el("div", "none", "Not in this folder: " + rel));
      this.cap.textContent = rel + " - not in this folder" + (this.key === "to" ? " yet" : "");
    } else {
      const im = el("img"); im.src = imgURL(this.folder, rel, this.times[rel]); im.draggable = false;
      this.view.append(im);
      this.cap.textContent = rel;
    }
    this.draw();
  }
  draw() {
    const n = this.pics.length;
    this.count.textContent = n ? `${n} pictures - showing ${this.start + 1} to ${Math.min(this.start + 3, n)}`
      : (this.folder ? (this.sub ? "No pictures in this sub-folder." : "No pictures in this folder.") : "");
    this.slots.forEach((t, k) => {
      const rel = this.pics[this.start + k] || "";
      t.dataset.rel = rel;
      t.classList.toggle("sel", !!rel && rel === this.selected);
      const im = t.querySelector("img"), s = t.querySelector("span");
      s.textContent = rel ? this.local(rel) : "";
      t.title = rel;
      const src = rel ? imgURL(this.folder, rel, this.times[rel], 320) : "";
      if (im.dataset.src !== src) { im.dataset.src = src; if (src) im.src = src; else im.removeAttribute("src"); }
      t.style.visibility = rel ? "visible" : "hidden";
    });
  }
}

class Panel {
  constructor(node) {
    css();
    this.node = node;
    this.root = el("div", "ffc-root");
    this.from = new Column(this, "from", "Column 1 - COPY FROM folder", "source_folder", "from");
    this.to = new Column(this, "to", "Column 2 - COPY TO folder", "dest_folder", "to");
    const r4 = el("div", "ffc-row1");
    this.rerunBtn = el("button", "ffc-rerun", "Rerun");
    this.rerunBtn.title = "Make the picture shown in column 2 again through Qwen; its new picture is saved over it.";
    this.rerunBtn.onclick = () => this.rerun();
    r4.append(this.rerunBtn);
    this.to.root.append(r4);
    this.msg = el("div", "ffc-msg");
    const wrap = el("div"); wrap.style.cssText = "display:flex;flex-direction:column;gap:6px;width:100%";
    const cols = el("div"); cols.style.cssText = "display:flex;gap:8px;align-items:flex-start;width:100%";
    cols.append(this.from.root, this.to.root);
    wrap.append(cols, this.msg);
    this.root.append(wrap);
    this.armed = 0;
    this.timer = setInterval(() => this.refresh(false), 5000);
    setTimeout(() => this.refresh(true), 300);
  }
  say(text, bad = false) { this.msg.textContent = text; this.msg.classList.toggle("err", !!bad); }
  folders() {
    const box = batchBox();
    return box ? [wOf(box, "source_folder")?.value || "", wOf(box, "dest_folder")?.value || ""] : ["", ""];
  }
  async refresh(force) {
    if (this.busy) return;
    this.busy = true;
    try {
      const [f, t] = this.folders();
      if (!batchBox()) this.say("box 13d (the batch folders box) is not in this workflow, so there are no folders to show.", true);
      await this.from.load(f);
      await this.to.load(t);
      if (this.leader) {
        this.from.show(this.from.selected);
        this.to.show(this.to.selected);
      }
    } finally { this.busy = false; }
  }
  // One column dialled in, up or to All: the other follows (Q249 = 2) - into a folder with the same name when it has
  // one, up when it sits in a folder with the name just left, and always to All.
  follow(col, how, name) {
    const other = col === this.from ? this.to : this.from;
    if (how === "all") other.setSub("");
    else if (how === "in" && other.children().includes(name)) other.setSub(other.full(name));
    else if (how === "up" && other.sub && other.sub.split("/").pop() === name) other.setSub(other.sub.split("/").slice(0, -1).join("/"));
  }
  lead(col, rel) {
    this.leader = col;
    const other = col === this.from ? this.to : this.from;
    const orel = other.full(col.local(rel));               // the same name inside the other column's sub-folder
    col.show(rel);
    other.centre(orel);
    other.show(orel);
    this.armed = 0;
    this.rerunBtn.classList.remove("again");
    this.rerunBtn.textContent = "Rerun";
    this.say(other.times[orel] == null ? `${orel} is not in ${other.key === "to" ? "the copy to folder yet" : "the copy from folder"}.` : "");
  }
  async rerun() {
    const rel = this.from.selected;                        // the copy from picture of the pair shown
    const box = batchBox();
    if (!rel) return this.say("Click a picture first; Rerun makes the picture shown in column 2 again.", true);
    if (!box) return this.say("box 13d (the batch folders box) is not in this workflow.", true);
    if (this.from.times[rel] == null) return this.say(`${rel} is not in the copy from folder, so it cannot be made again.`, true);
    if (!rel.toLowerCase().endsWith(".png")) return this.say(`${rel} is not a .png picture. Rerun works on .png pictures only, because the STEP 12 batch reads .png pictures only.`, true);
    if (Date.now() - this.armed > 5000) {
      // a second press within 5 seconds starts it: the new picture is saved over the one in the copy to folder
      this.armed = Date.now();
      this.rerunBtn.classList.add("again");
      this.rerunBtn.textContent = `Press again to rerun ${rel}`;
      return this.say(`Rerun makes ${rel} again through Qwen and saves the new picture over the one in the copy to folder. Press the button again within 5 seconds to start.`);
    }
    this.armed = 0;
    this.rerunBtn.classList.remove("again");
    this.rerunBtn.textContent = "Rerun";
    const photo = this.from.folder.replace(/[\\/]+$/, "") + "\\" + rel.split("/").join("\\");
    const wp = wOf(box, "copy_from_photo"), wo = wOf(box, "write_over");
    if (!wp || !wo) return this.say("box 13d has no copy from photo or write over setting: restart ComfyUI so its new code is loaded.", true);
    const keep = [wp.value, wo.value];
    wp.value = photo; wo.value = true;
    try {
      await app.queuePrompt(0, 1);
      this.say(`${rel} is queued to be made again; its new picture replaces the old one when it is saved.`);
    } catch (e) {
      this.say("Not queued: " + (e && e.message || e), true);
    } finally {
      wp.value = keep[0]; wo.value = keep[1];
      box.setDirtyCanvas?.(true, true);
    }
  }
  remove() { clearInterval(this.timer); }
}

app.registerExtension({
  name: "freedom.picture_conversion.folder_compare",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== "FreedomFolderCompare") return;
    const created = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      const r = created?.apply(this, arguments);
      const p = new Panel(this);
      this._ffc = p;
      this.addDOMWidget("freedom_folder_compare", "FREEDOM_FOLDER_COMPARE", p.root,
        { serialize: false, hideOnZoom: false, getMinHeight: () => Math.max(400, p.root.scrollHeight + 8) });
      if (!this.size || this.size[0] < 900) this.setSize([1050, 900]);
      return r;
    };
    const removed = nodeType.prototype.onRemoved;
    nodeType.prototype.onRemoved = function () {
      this._ffc?.remove();
      return removed?.apply(this, arguments);
    };
  },
});
