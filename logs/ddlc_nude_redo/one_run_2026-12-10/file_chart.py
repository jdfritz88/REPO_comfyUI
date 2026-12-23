"""The upto50d file chart, served live: every file the run and its steps rest on, with the time each was last
changed, whether that was within this hour, and one sentence saying what the file is for. Refreshes itself; the
column widths can be dragged and are remembered.

Run: python file_chart.py    then open http://127.0.0.1:8192/
"""
import datetime
import glob
import html
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RUN = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(RUN, "..", "..", ".."))
POINTS = os.path.join(REPO, "logs", "ddlc_nude_redo", "models", "feature_points_test")
PORT = 8192

ELSEWHERE = [
    (r"custom_nodes\freedom_pose_map\nodes.py", "the whole pose reading: the plot of joints, hips, crotch, words and cards"),
    (r"custom_nodes\freedom_picture_conversion\sansclothes.py", "the painting and the checks"),
    (r"codex\Fashion_Nude_Rulebook.md", "your standing rules for the set"),
    (r"codex\Claudes_Fashion_Nude_Playbook.md", "Claude's recipe: every step, setting and check in order"),
    (r"user\default\workflows\Freedom_SDXL_v05.json", "the workflow the run's job is made from"),
    (r"logs\ddlc_nude_redo\models\feature_points_test\keep_test.py", "the harness: map, masks, job, run"),
    (r"logs\ddlc_nude_redo\models\feature_points_test\carry.py", "the record rule as code: carried lines and marks"),
]

PURPOSE = {
    # the steps: each program draws its own card and writes its own line
    "step01.py": "1a: prints the FROM card - her picture, its edges, its kind - so the run starts from a named picture",
    "step02a.py": "2a: measures the picture, answers photo or illustration, and queues the three finders for that kind",
    "step02a_detail.py": "an earlier version of 2a's face card, kept beside the run and not run by it",
    "step02a_edit.py": "an earlier version of 2a's edited face card, kept and not run",
    "step02a_new.py": "an earlier version of 2a's face program, kept and not run",
    "step02b.py": "2b: reads her face in an enlarged crop, puts the points back, decides which way her head turns and records it",
    "step02j.py": "2j: finds her hair on her own picture by its colour, records length, side and where it lies, and outlines it on the card",
    "yuri__menu_art_y.hair_soft.png": "her hair as a soft matte from 2j, the mask the hair pass paints through",
    "yuri__menu_art_y.hair_mask.png": "her hair as a hard mask from 2j, the one the score is measured on",
    "hair_score.py": "the hair score: overlap and edge distance of a capture against a hand outline",
    "_hair_test_250_cut.png": "capture test 1 (test 1 = the first of the four runs): the cut at the paper size, clips cut",
    "_hair_test_250_in.png": "capture test, paper size, clips left in",
    "_hair_test_768_cut.png": "capture test, half size, clips cut",
    "_hair_test_1536_cut.png": "capture test, full size, clips cut",
    "step02j_hair.jpg": "2j's card: the hair it found outlined, every hair answer and the carried block",
    "step02d.py": "2d: reads her body below the shoulders - crop, far breast, waist bend, hip edge, legs, planted foot",
    "step02e.py": "2e: reads both arms joint by joint and shows each joint in a four-times window",
    "step02f.py": "2f: places her hip joints and width, runs its four checks and writes the hips and thighs",
    "step02g.py": "2g: works the crotch place out of the record and refuses it with a tag where it cannot be read",
    "step02h.py": "2h: names the accessories her specs give her, one row each",
    "step02i.py": "2i: searches where each accessory sits and marks it seen at a place or not seen",
    "step02k.py": "2k: carries every earlier answer in as it stands, scans only what no earlier step covers and prints the assembled card",
    "step03b.py": "3b: draws the skeleton from the record, writes the four clauses, the not-seen list and the OWNS handover",
    "step03c.py": "3c: writes her pose in words, both directions, including the four clauses and what stands in for hidden parts",
    "step03d.py": "3d: writes her fixed spec lines and the accessory sentence, acknowledging the parts that cannot be seen",
    "step04b.py": "4b: paints one try from her whole picture in the reference slot and the saved points, then scans the output and runs the checks",
    "step04c.py": "4c: gives the mound its state only, since no mound finder exists yet",
    # cards and pictures (each named for the step that prints it)
    "step01_from.jpg": "1a's card: her FROM picture with its edges and its kind",
    "step02a_face.jpg": "2a's card: her face, and the kind of picture she is",
    "step02a_face_detail.jpg": "an earlier 2a card: her face held up large",
    "step02a_face_edited.jpg": "an earlier 2a card: her face after the edit pass",
    "step02a_face_new.jpg": "an earlier 2a card: her face, the newest of those three",
    "step02b_face_crop.jpg": "2b's card: the crop, the same crop enlarged with the finder's points, and the points put back",
    "step02d_body.jpg": "2d's card: her body with its bands and every body answer",
    "step02e_arms.jpg": "2e's card: her arms ringed at each joint and each joint enlarged",
    "step02e_hands.jpg": "2e's card of her hands alone, each finger counted",
    "step02f_hips_thighs.jpg": "2f's card: her hip joints and width with the four checks and their results",
    "step02g_crotch.jpg": "2g's card: the crotch place, its working and its state",
    "step02g_accessories.jpg": "a leftover card under 2g's name that shows the accessory names instead",
    "step02g_mound_crotch.jpg": "an earlier card of the crotch judged together with the mound",
    "step02h_accessories.jpg": "2h's card: every accessory she wears, named",
    "step02h_accessory_locations.jpg": "a leftover card under 2h's name that shows accessory places instead",
    "step02i_accessory_locations.jpg": "2i's card: a box per accessory place and a clip mark where it cuts her",
    "step02k_assembled_scan.jpg": "2k's card: every answer on one sheet with its carrier, coverage row and deleted list",
    "step03b_skeleton_words_specs.jpg": "3b's card: the skeleton on her, the four clauses, the not-seen list, the words and the spec lines",
    "step03c_words.jpg": "3c's card: the words in both directions, the clauses, the not-seen list and the carried block",
    "step03d_specs.jpg": "3d's card: her spec lines, the clip places, the clauses, the not-seen list and the carried block",
    "step03b_words.txt": "the words 3b printed beside its card, saved as text",
    "step03c_words.txt": "the words 3c wrote - the instruction text 4b sends to the painter",
    "step03d_specs.txt": "her spec lines as text, beside 3d's card",
    "step04b_first_pass.jpg": "4b's card: the painted try, its output scan, the verdicts and the clauses",
    "step04b_try01.png": "the first painted try, kept beside the run",
    "step04b_try02.png": "the second painted try; its setting raised the strength and widened the window",
    "step04b_try03.png": "the third painted try: test 1, bone places taken as recorded, overlap included",
    "step04b_try04.png": "the fourth painted try: test 2, hidden joints off the map and their places in the words",
    "step04b_try05.png": "the fifth painted try: test 3, the angle LoRA loaded",
    "step04b_try06.png": "the sixth painted try: test 4, the side view named in the words",
    "step04c_mound.jpg": "4c's card: the mound with its state, the clauses and the carried block",
    "step04c_mound_crotch.jpg": "an earlier card of the mound judged together with the crotch",
    # the copies kept of each test
    "keep_run1_card.jpg": "test 1's card, copied out before the next test overwrote the step's own card",
    "keep_run1_overlap.png": "test 1's picture: the bone places taken as they are, the shoulder overlap included",
    "keep_run2_card.jpg": "test 2's card, copied out before the next test",
    "keep_run2_nojoints.png": "test 2's picture: every hidden joint off the map, its place carried by a sentence",
    "keep_run3_card.jpg": "test 3's card, copied out before the next test",
    "keep_run3_lora.png": "test 3's picture: the angle LoRA loaded, a clean back-left quarter view",
    "keep_run4_card.jpg": "test 4's card, copied out",
    "keep_try07_hair.png": "try 07 before the hair pass, the hair as a flat curtain",
    "keep_try07_hairpass.png": "try 07 again, now through the captured hair mask: a wider mass with split tips",
    "keep_run4_sidewords.png": "test 4's picture: the side view named, with the words that say so",
    "keep_run4_backfacing.png": "test 4's first attempt, painted before the facing answer could say side",
    # the machinery of the run
    "steps.md": "the step list: every stage and step, its letters and its work, the one place the carrying chain is read from",
    "titles_page.py": "the stage-and-step list page: reads steps.md every refresh, served at port 8193",
    "scan_record.json": "the record: every answer and mark the run wrote, one block per step",
    "carry.py": "the carrying rule as code: takes the earlier lines and marks, writes them back unchanged, then the step's own",
    "stage_keep_check.py": "the keep check: marks the earlier step's line and mark, runs the next step and fails if either is lost",
    "stage_keep_check.txt": "the keep check's last verdict, one line per step pair",
    "card_carry_check.py": "the card check: looks for every carried line and mark on one card and fails where one is missing",
    "card_carry_check.txt": "the card check's last verdict, step by step",
    "_control_missing.jpg": "a copy of the 3b card with three marks wiped, used to prove the card check can fail",
    "_control_words.txt": "a copy of the 3c words with two sentences cut, used to prove the words check can fail",
    "words_cover_check.py": "the words check: fails if any answer on the record is missing from the words or the compensations",
    "words_cover_check.txt": "the words check's last verdict, answer by answer",
    "data_audit.py": "the audit: counts every answer, state and field in the record, so a missing or doubled one shows",
    "overlay_compare.html": "the comparison page: test 2 with 2k and 3c laid over it, one opacity slider each",
    "overlay_2k.png": "2k's picture cut from its card and scaled to the paint, marks included, for the overlay",
    "overlay_3c.png": "3c's picture cut from its card and scaled to the paint, no marks, for the overlay",
    "make_overlay_layer.py": "the program that cut those two pictures out and matched their size",
    "compare_overlay.py": "the program that blends the 2k picture over a test picture into one flat file",
    "file_chart.py": "this chart: the file list, its times and these descriptions, served at port 8192",
    "index.html": "the old page that lists every card of the run in order, to click through",
    "show_image.html": "an old page that shows the body card alone",
    "show_02d.html": "an old page that shows the arms card alone",
    "show_02g.html": "an old page that shows the accessory card alone",
    "before_the_telling_hand.html": "an old page showing where the fallback once put her near hand",
    "before_the_telling_hand.jpg": "that page's picture: a cross on her thigh where the old fallback wrongly put her hand",
    "check_1_2_close.jpg": "an early look at whether knee point one and knee point two land close together, ringed on her thigh",
    "pelvis_widths.jpg": "the picture behind the hip width rule: the joints, the knees and her real hips drawn side by side",
    "face_points.png": "the face finder's own sixty-eight numbered points, marked on her face at large size",
    "from_labelled.png": "her picture with the six points chosen by hand lettered and named, picture left and right marked",
    "hands_crop.png": "a four-times enlargement of her chin, near hand and the book, cut out to judge the hand places",
    "hands_crop.py": "the small program that cut and enlarged that hand crop",
    "label_from.py": "the program that lettered and named the six chosen points on her picture",
    "probe_face.py": "a small probe that asks the painting code for her face points alone, to see what it finds",
    "_2b_crop.png": "2b's enlarged face crop on its own, kept so the face can be looked at big",
    "_skel_only.png": "her grey silhouette with the skeleton and face dots on it and no words, to judge the bones alone",
    "_3b_shoulders.png": "a cut of the 3b card around her shoulders, made for the shoulder talk",
    "_3b_top_panel.png": "a cut of the 3b card's top panel, made to read the clauses",
    "_3d_skel_block.png": "a cut of the 3d card around its skeleton block",
    "_3d_top_panel.png": "a cut of the 3d card's top panel",
    "_4b_panel.png": "a cut of the 4b card's panel",
    "_4b_head.png": "a cut of the 4b card's header",
    "_4b_corner.png": "a cut of a 4b card corner, made to see a padding fault",
}
SUFFIX = {".jpg": "a picture of the run, not described here yet", ".png": "a picture of the run, not described here yet",
          ".json": "a data file of the run, not described here yet", ".txt": "a written result of the run, not described here yet",
          ".md": "a written note of the run, not described here yet", ".py": "a program of the run, not described here yet"}


PATH_WHY = {
    r"custom_nodes\freedom_pose_map\nodes.py": "the whole reading and drawing code: the finders, the words, the bones, the clauses and the cards",
    r"custom_nodes\freedom_picture_conversion\sansclothes.py": "the painting and the eleven checks, including the output scan that judges a try",
    r"codex\Fashion_Nude_Rulebook.md": "your standing rules for the set, B1 to B20, the rulebook",
    r"codex\Claudes_Fashion_Nude_Playbook.md": "the recipe book for this run: upto50d, its settings, its clauses and its checks",
    r"user\default\workflows\Freedom_SDXL_v05.json": "the saved workflow the job is built from, box by box",
}


def purpose(path):
    """What the file is and what it is for. Named files are described in PURPOSE; anything else is placed by its folder and
    name, so nothing shows a bare kind."""
    name = os.path.basename(path)
    if name in PURPOSE:
        return PURPOSE[name]
    for rel, why in PATH_WHY.items():
        if path.replace("/", os.sep).endswith(rel):
            return why
    folder = os.path.basename(os.path.dirname(path))
    if name.endswith(".points.json"):
        return "her saved numbered points for %s: the measurement every step after 2b reads" % os.path.splitext(name)[0]
    if name.endswith(".points.png"):
        return "the same points drawn on her picture for %s, for the eye" % os.path.splitext(name)[0]
    if name.endswith(".map.png"):
        return "the map for %s: the measured pixels alone with their guide lines and distances" % os.path.splitext(name)[0]
    if name.endswith(".mask_clothes.png"):
        return "the clothes mask for %s: white where her clothes are, so the paint knows what to take off" % os.path.splitext(name)[0]
    if name.endswith(".skeleton.png"):
        return "the pose condition image for %s: the bones alone on grey" % os.path.splitext(name)[0]
    if folder == "feature_points_test":
        return "part of the harness in `models\feature_points_test`: the runner that maps, masks and queues a job"
    if name.startswith("step") and name.endswith(".py"):
        return "a step program whose entry is not described yet"
    return SUFFIX.get(os.path.splitext(name)[1], "a file of the run, not described here yet")


def rows():
    out = []
    for name in sorted(os.listdir(RUN)):
        p = os.path.join(RUN, name)
        if os.path.isfile(p):
            out.append(p)
    for rel, _why in ELSEWHERE:
        p = os.path.join(REPO, rel)
        if os.path.isfile(p):
            out.append(p)
    for pat in ("*.points.json", "*.points.png", "*.mask_clothes.png", "*.map.png", "*.skeleton.png"):
        out.extend(sorted(glob.glob(os.path.join(POINTS, pat))))
    return out


def body():
    now = time.time()
    tr = []
    for p in rows():
        try:
            st = os.stat(p)
        except OSError:
            continue
        when = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        this_hour = (now - st.st_mtime) < 3600
        tr.append("<tr class='%s'><td class='p'>%s</td><td>%s</td><td class='y'>%s</td><td>%s</td></tr>" % (
            "new" if this_hour else "", html.escape(os.path.relpath(p, REPO)), when,
            "YES" if this_hour else "", html.escape(purpose(p))))
    return {"count": len(tr), "html": "\n".join(tr), "at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}


PAGE = """<!doctype html><meta charset="utf-8"><title>upto50d files</title>
<style>
 body{font:14px/1.45 system-ui,sans-serif;margin:16px;background:#fff;color:#111}
 h1{font-size:18px;margin:0 0 4px} p.sub{margin:0 0 12px;color:#555}
 #wrap{overflow-x:auto}
 table{border-collapse:collapse;table-layout:fixed;width:auto}
 th,td{border-bottom:1px solid #e3e3e3;padding:5px 8px;vertical-align:top;overflow-wrap:anywhere}
 th{position:sticky;top:0;background:#f4f4f4;text-align:left;user-select:none}
 th{border-right:2px solid #cfcfcf} th:last-child{border-right:0}
 th .grab{position:absolute;right:-6px;top:-10px;bottom:-10px;width:12px;height:auto;cursor:col-resize;background:transparent;touch-action:none}
 th .grab:hover, body.dragging th .grab{background:#bdbdbd}
 th{position:sticky;top:0}
 td.p{font-family:ui-monospace,Consolas,monospace;font-size:12.5px}
 tr.new{background:#fff8d8} td.y{color:#a60;font-weight:600}
 col{width:auto}
</style>
<h1>upto50d — every file the run rests on</h1>
<p class="sub"><span id="n">…</span> files · refreshed <span id="at">…</span> · the list reloads every 5 seconds (paused while you drag a column edge) · drag an edge to set a column's width, and it is remembered · highlighted rows changed within the hour</p>
<div id="wrap"><table id="t">
 <colgroup><col class="c1"><col class="c2"><col class="c3"><col class="c4"></colgroup>
 <thead><tr>
  <th>file<span class="grab" data-i="0"></span></th>
  <th>last changed<span class="grab" data-i="1"></span></th>
  <th>this hour<span class="grab" data-i="2"></span></th>
  <th>what it is for<span class="grab" data-i="3"></span></th>
 </tr></thead>
 <tbody id="b"></tbody>
</table></div>
<script>
const KEY = "upto50d.columnwidths";
const cols = [...document.querySelectorAll("col")];
const table = document.getElementById("t");

function applyWidths(w) {
  let sum = 0;
  for (let i = 0; i < 4; i++) {
    const px = Math.max(60, Math.round(w[i]));
    cols[i].style.width = px + "px";
    sum += px;
  }
  table.style.width = sum + "px";      // the table is exactly as wide as its columns, so a drag is never re-shared
}
function loadWidths() {
  try { const w = JSON.parse(localStorage.getItem(KEY)); if (Array.isArray(w)) { applyWidths(w); return; } } catch (e) {}
  const total = Math.max(600, document.getElementById("wrap").clientWidth || 900);
  applyWidths([total * 0.5, total * 0.18, total * 0.1, total * 0.22]);
}
loadWidths();

let dragging = null;

function endDrag() {
  if (!dragging) return;
  localStorage.setItem(KEY, JSON.stringify([...cols].map((c) => Math.round(c.getBoundingClientRect().width))));
  dragging = null;
  document.body.classList.remove("dragging");
}

document.querySelectorAll(".grab").forEach((g) => {
  const i = +g.dataset.i;
  // the handle takes hold of the pointer itself, so the drag keeps working even when it leaves the handle
  g.addEventListener("pointerdown", (e) => {
    if (e.button !== 0) return;
    e.preventDefault();
    try { g.setPointerCapture(e.pointerId); } catch (err) {}
    dragging = { i, x: e.clientX, w0: cols[i].getBoundingClientRect().width };
    document.body.classList.add("dragging");
  });
  const move = (e) => {
    if (!dragging || dragging.i !== i) return;
    const w = [...cols].map((c) => c.getBoundingClientRect().width);
    w[i] = Math.max(60, dragging.w0 + (e.clientX - dragging.x));
    applyWidths(w);
  };
  g.addEventListener("pointermove", move);
  g.addEventListener("pointerup", endDrag);
  g.addEventListener("pointercancel", endDrag);
});
// the same moves also on the window, in case the handle loses the pointer
window.addEventListener("pointermove", (e) => {
  if (!dragging) return;
  const w = [...cols].map((c) => c.getBoundingClientRect().width);
  w[dragging.i] = Math.max(60, dragging.w0 + (e.clientX - dragging.x));
  applyWidths(w);
});
window.addEventListener("pointerup", endDrag);

async function tick() {
  if (dragging) return;
  try {
    const r = await fetch("/rows", { cache: "no-store" });
    const d = await r.json();
    document.getElementById("b").innerHTML = d.html;
    document.getElementById("n").textContent = d.count;
    document.getElementById("at").textContent = d.at;
  } catch (e) {}
}
tick();
setInterval(tick, 5000);
</script>"""


class H(BaseHTTPRequestHandler):
    def _send(self, text, kind="text/html; charset=utf-8"):
        b = text.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/rows"):
            self._send(json.dumps(body()), "application/json; charset=utf-8")
        else:
            d = body()
            page = PAGE.replace('<span id="n">…</span>', str(d["count"])).replace('<span id="at">…</span>', d["at"])
            page = page.replace('<tbody id="b"></tbody>', '<tbody id="b">%s</tbody>' % d["html"])
            self._send(page)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("chart on http://127.0.0.1:%d/  (%d files)" % (PORT, len(rows())))
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
