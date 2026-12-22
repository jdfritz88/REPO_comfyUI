// ==========================================================================
// FREEDOM SYSTEM - STEP 2a's lock-out on the page (user, 2026-11-16: "picture_conversion ... locks out the other
// two modes and not related nodes, if random_face and face_trained have their own recipe or node path, then
// picture_conversion also has its own").
//
// Four workflows share the canvas (user, 2026-12-05: "We essentially have four different work flows now ... a drop
// down selection for group 12 and group 13. Whichever is selected, the other three are lockout from the Run button").
// When box 2a (FreedomFaceSource) is changed on the page:
//   picture_conversion          -> every box outside Group 2 and Group 12 is muted (greyed, not run);
//   copy_from_to_illustrations  -> every box outside Group 2 and Group 13 is muted;
//   off / trained / random      -> every box in Group 12 and Group 13 is muted (the make-a-picture path runs).
// Only boxes this script muted carry properties.freedom_mode_lock, and only those are switched back on, so a box
// you muted yourself stays muted. Opening a workflow does not change anything: it opens as it was saved.
// The server holds the same lock even without this page (phone page, scripts): FreedomModeGate in
// freedom_face_router, in front of each path's final box.
// ==========================================================================
import { app } from "../../scripts/app.js";

const MUTED = 2;          // LiteGraph mode "never" (Ctrl+M)
const ALWAYS = 0;

function inside(group, node) {
  const [gx, gy, gw, gh] = group._bounding || group.bounding || [0, 0, 0, 0];
  const [x, y] = node.pos;
  return x >= gx && y >= gy && x < gx + gw && y < gy + gh;
}

export function applyModeLock(mode) {
  const g = app.graph;
  if (!g) return { muted: 0, freed: 0 };
  const groups = g._groups || g.groups || [];
  const titled = (re) => groups.filter((x) => re.test(x.title || ""));
  const keep = titled(/^(?:Group|STEP) 2\b/);
  // each workflow's own group: 12 for picture_conversion, 13 for copy_from_to_illustrations
  const own = { picture_conversion: titled(/^(?:Group|STEP) 12\b/), copy_from_to_illustrations: titled(/^Group 13\b/) };
  const all = [...own.picture_conversion, ...own.copy_from_to_illustrations];
  if (!all.length) return { muted: 0, freed: 0 };             // a workflow without Group 12 or 13: nothing to lock
  let muted = 0, freed = 0;
  for (const n of g._nodes || []) {
    if (n.comfyClass === "FreedomFaceSource" || keep.some((k) => inside(k, n))) continue;
    const mine = own[mode];
    const lock = mine ? !mine.some((k) => inside(k, n)) : all.some((k) => inside(k, n));
    const p = n.properties || (n.properties = {});
    if (lock && n.mode === ALWAYS) { n.mode = MUTED; p.freedom_mode_lock = true; muted++; }
    else if (!lock && p.freedom_mode_lock) { n.mode = ALWAYS; delete p.freedom_mode_lock; freed++; }
  }
  g.setDirtyCanvas?.(true, true);
  console.log(`[Freedom] STEP 2a = ${mode}: ${muted} boxes locked out, ${freed} switched back on`);
  return { muted, freed };
}

app.registerExtension({
  name: "freedom.picture_conversion.mode_lock",
  async nodeCreated(node) {
    if ((node.comfyClass || node.type) !== "FreedomFaceSource") return;
    setTimeout(() => {
      const w = (node.widgets || []).find((x) => x.name === "mode");
      if (!w || w.__fpcLock) return;
      w.__fpcLock = true;
      const was = w.callback;
      w.callback = function (value) {
        const r = was?.apply(this, arguments);
        applyModeLock(value);
        return r;
      };
    }, 0);
  },
});
