import json
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map")
import keep_test as kt  # noqa: E402
import feature_points_test as fp  # noqa: E402
import nodes as pm  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
sys.path.insert(0, OUT)
import carry  # noqa: E402

NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()
REC = os.path.join(OUT, "scan_record.json")
KEEP = os.path.join(HERE, "keep")
os.makedirs(KEEP, exist_ok=True)

CARRY, CMARKS = carry.earlier("4a")          # everything the step before handed on: every line and mark from 2b on
BONES = len([m for m in CMARKS if m.get("stage") == "3"])        # 3a's own bones, carried as marks

rec = json.load(open(REC, encoding="utf-8"))
items, pose = rec["items"], rec["pose"]
NOSHOW = pm.noshows(items)                   # every part tagged as not showing, no exceptions (B20)
DROP_LINES = ["%s off the map - %s" % (p, pl) for p, pl in pm.drops(items)]    # the drops it received, never reworked
HIDE = pm.dropped_joints(items)
pose["_hide"] = HIDE
SKEL = pm.record_skeleton(rec, os.path.join(HERE, NAME + ".points.json"), kt.SIZEW, kt.SIZEH)   # no dot for a drop
FROM_PIC = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))["picture"]
WORDS = open(os.path.join(OUT, "step03b_words.txt"), encoding="utf-8").read()      # the prompt, written by 3b
# no LoRA is loaded: the angle LoRA was uninstalled on 2026-12-22 and the map and the words carry the angle alone

# the job is built from the record and her saved points only - no finder runs here (no map_pose)
kt.setup_size(NAME)
kt.POSE = {"words": WORDS, "notice": items, "facing": pose.get("facing"), "hip_y": pose.get("hip_y"),
           "hip_w": pose.get("hip_w"), "mound_y": pose.get("mound_y"), "skeleton": SKEL}

ARG = sys.argv[1:]
TRY = "upto50d%02d" % (int(ARG[0]) if ARG and ARG[0].isdigit() else 1)      # a try number can be given; 01 otherwise
SWITCH = {a for a in ARG if "=" not in a}
SEED = next((int(a.split("=", 1)[1]) for a in ARG if a.startswith("seed=")), None)
RERUN2 = "run2" in SWITCH            # try 04's own lever: the control's window 0-0.2, the don't-want words kept
ROUTE = next((a for a in ("refmask", "lineart", "hairlora", "ref") if a in SWITCH), "")
ROUTE_TXT = {"": "no route: words and the mask alone",
             "ref": "route 1: her picture handed whole as the reference",
             "refmask": "route 2: the reference over the hair mask only",
             "lineart": "route 3: a lineart of her hair as the control picture",
             "hairlora": "route 4: the Krea2 detail LoRA over the hair mask"}[ROUTE]
spec = dict(kt.NEW[TRY])                     # the try table's own settings and seed for try 01
if RERUN2:
    spec["window"] = "0-0.2"
else:
    spec["window"] = "0-0.3"                 # try 08's lever: the default window and the don't-want words removed
    spec["neg"] = []
if SEED is not None:
    spec["seed"] = SEED
spec["mask_image"] = None
LEVERS_TXT = "run 2's lever (window 0-0.2, don't-want words kept)" if RERUN2 else \
    "no run 2 lever (window 0-0.3, don't-want words removed)"
REF = None
if ROUTE in ("ref", "refmask"):      # her own picture, whole, as a reference in slot 1
    REF = FROM_PIC
    WORDS = ("Her hair is exactly as in image 1: the same colour, the same length, the same way it falls, strand for "
             "strand. ") + WORDS
    if ROUTE == "ref":
        spec["ref1"] = REF           # the reference goes into the first pass itself, over the whole picture


def lineart_of(pic_path):
    """Her own edges as a lineart picture, from the FROM, through the installed Realistic Lineart preprocessor, kept
    inside her hair alone."""
    import shutil
    _, bsrc, brun = fp.base_job(NAME)
    name_in = "fpt_keep_la_in.png"
    shutil.copy(pic_path, os.path.join(fp.REPO, "input", name_in))
    job = {"1": {"class_type": "LoadImage", "inputs": {"image": name_in}},
           "2": {"class_type": "LineArtPreprocessor",
                 "inputs": {"image": ["1", 0], "coarse": "disable", "resolution": 1536}},
           "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0],
                                                       "filename_prefix": "feature_points_test/la"}}}
    made, _secs, _status, _ = fp.queue(job, bsrc, brun, ["3"])
    return Image.open(made["3"]).convert("L")


def clean(temps):
    for t in temps or []:
        try:
            os.remove(t)
        except OSError:
            pass


# 1. the first pass
p, src, run_dir, temps = kt.job(NAME, TRY, spec)
made, secs, status, _ = fp.queue(p, src, run_dir, ["9205"])
clean(temps)
first = os.path.join(KEEP, "%s.%s.to.png" % (NAME, TRY))
shutil.move(made["9205"], first)

# 2. the feet pass, with the skeleton taken off, over the first result
p2, src2, run2, temps2 = kt.second(NAME, TRY + "b", TRY, spec.get("detail"), spec.get("detail_control", 0.7),
                                   spec.get("detail_inpaint", True), spec.get("neg"), spec.get("detail_words"),
                                   spec.get("detail_denoise", 1.0))
made2, secs2, status2, _ = fp.queue(p2, src2, run2, ["9205"])
clean(temps2)
shutil.move(made2["9205"], first)
pic = os.path.join(OUT, "step04a_try%s.png" % TRY[-2:])
shutil.copy(first, pic)

# 2b. the hair pass: the captured hair mask steers one more round over the hair alone
hname = str(((rec.get("pose") or {}).get("hair_mask")) or (NAME + ".hair_mask.png"))   # a later scan may drop the key
hm = os.path.join(OUT, hname)
if hname and os.path.isfile(hm) and ROUTE != "ref":
    band = np.asarray(Image.open(hm).convert("L").resize((kt.SIZEW, kt.SIZEH), Image.LANCZOS))
    hair_words = [s for s in WORDS.split(". ") if "hair" in s.lower()][:2]
    hspec = {"control": "skeleton", "strength": 0.25, "window": "0-1", "cfg": 2.5, "mask_image": band,
             "ctl_inpaint": True, "denoise": 0.55, "neg": spec.get("neg"), "words": hair_words}
    if ROUTE == "refmask":
        hspec["ref1"] = REF
        hair_words.append("Her hair is exactly as in image 1.")
    elif ROUTE == "hairlora":
        hspec["lora"] = "qwen_image_2.1\\krea2_film_texture_qwen21_r64.safetensors"
    elif ROUTE == "lineart":
        la = lineart_of(FROM_PIC)                       # her own edges, from the FROM
        la = la.resize((kt.SIZEW, kt.SIZEH), Image.LANCZOS)
        keep_in = np.asarray(la, np.float32) * (band > 128)     # only her hair's edges
        hspec["control_image"] = Image.fromarray(keep_in.clip(0, 255).astype(np.uint8)).convert("RGB")
    hp, hsrc, hrun, htemps = kt.job(NAME, TRY + "h", hspec, picture=first)
    hmade, hsecs, hstatus, _ = fp.queue(hp, hsrc, hrun, ["9205"])
    clean(htemps)
    shutil.move(hmade["9205"], first)
    shutil.copy(first, pic) if "pic" in dir() else None
else:
    hstatus, hsecs = "skipped", 0

# 3. the output's own scan and 4. the checks - these read the painted picture, never her
S = fp.sansclothes_module(cpu=True)
moved = fp.measure(S, pic, "%s.%s" % (NAME, TRY), NAME, "keep")
chk = kt.checks(S, pic, "%s.%s" % (NAME, TRY), NAME)

# the card: the painted picture, then what was set, what the output's scan said, then the earlier answers
z = 1
im = Image.open(pic).convert("RGB")
panel = 980
s = ImageFont.truetype("arial.ttf", 15)
f = ImageFont.truetype("arial.ttf", 17)
b = ImageFont.truetype("arial.ttf", 22)
probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
HEAD = [("STEP 4a  -  the first pass, the feet pass, the output's own scan and the checks", b, (0, 0, 0)),
        ("Built from the record and her saved points: no finder runs, her FROM picture is never scanned.", f, (60, 60, 60)),
        ("this try: %s | %s | no LoRA is loaded" % (LEVERS_TXT, ROUTE_TXT), f, (0, 90, 0)),
        ("try %s   seed %s   control %s   strength %s   window %s   cfg %s"
         % (TRY, spec.get("seed"), spec.get("control"), spec.get("strength"), spec.get("window"), spec.get("cfg")),
         s, (60, 60, 60)),
        ("first pass %s in %d s, feet pass %s in %d s" % (status, secs, status2, secs2), s, (60, 60, 60))]
rows = []
for txt, font, colour in HEAD:                     # the header wraps, so no line runs off the card
    for part in carry.wrap(probe, txt, font, im.width + panel - 24):
        rows.append((part, font, colour))
head = 12 + sum(font.size + 5 for _, font, _ in rows) + 4
out = Image.new("RGB", (im.width + panel, head + im.height), (255, 255, 255))
out.paste(im, (0, head))
d = ImageDraw.Draw(out)
hy = 10
for part, font, colour in rows:
    d.text((12, hy), part, fill=colour, font=font)
    hy += font.size + 5

x = im.width + 16
maxw = panel - 34
y = head + 8


def put(txt, font=s, colour=(0, 0, 0), gap=20):
    global y
    for part in carry.wrap(d, txt, font, maxw):
        d.text((x, y), part, fill=colour, font=font)
        y += gap


put("THE OUTPUT'S OWN SCAN", f)
put(chk["scan"] or "-", s, (40, 60, 120))
y += 6
put("THE CHECKS (1-11, nothing repaired, nothing refused)", f)
put("faults %d | must-show missing %d | hidden yet painted %d | clothes %s px | perfect %s"
    % (len(chk["faults"]), len(chk["missing_shown"]), len(chk["extra_shown"]), chk["clothes"], chk["perfect"]),
    s, (160, 30, 30) if not chk["perfect"] else (0, 110, 0))
for ln in chk["faults"]:
    put("- " + ln, s, (160, 30, 30), 18)
for p_ in chk["missing_shown"]:
    put("missing: " + p_, s, (160, 30, 30), 18)
for p_ in chk["extra_shown"]:
    put("hidden yet painted: " + p_, s, (160, 30, 30), 18)
y += 10
y = carry.print_skeleton_note(d, x, y, BONES, f, s, maxw)
y = carry.print_noshows(d, x, y, NOSHOW, f, s, maxw)
y = carry.print_dropped(d, x, y, DROP_LINES, f, s, maxw)
y = carry.print_carried(d, x, y, CARRY, f, s, maxw)

need = max(head + im.height, y + 20)                 # the panel can run past the picture: pad with white, not black
if need > out.height:
    wide = Image.new("RGB", (out.width, need), (255, 255, 255))
    wide.paste(out, (0, 0))
    out = wide
else:
    out = out.crop((0, 0, out.width, need))
out.save(os.path.join(OUT, "step04a_first_pass.jpg"), quality=93)

carry.write("4a", ["hair pass %s in %d s over the captured mask" % (hstatus, hsecs),
                   "this try: %s | %s | no LoRA is loaded" % (LEVERS_TXT, ROUTE_TXT),
                   "try %s, seed %s, control %s strength %s window %s cfg %s, built from the record with no FROM scan"
                   % (TRY, spec.get("seed"), spec.get("control"), spec.get("strength"), spec.get("window"),
                      spec.get("cfg")),
                   "first pass %s in %d s, feet pass %s in %d s" % (status, secs, status2, secs2),
                   "output scan: " + (chk["scan"] or "-"),
                   "checks: faults %d, must-show missing %d, hidden yet painted %d, clothes %s px, perfect %s"
                   % (len(chk["faults"]), len(chk["missing_shown"]), len(chk["extra_shown"]), chk["clothes"],
                      chk["perfect"]),
                   "moved %s px on average" % moved.get("mean_moved_px"),
                   "skeleton acknowledged from 3a: %d bones drawn in 3a's own places, unchanged, no rescan" % BONES,
                   "map handed to the paint: %d joints dropped as received, no dot and no bone for any of them" % len(HIDE)]
            + ["dropped: " + ln for ln in DROP_LINES] + NOSHOW, [])
print(os.path.join(OUT, "step04a_first_pass.jpg"))
print("try", TRY, "| status", status, status2, "| perfect", chk["perfect"], "| faults", len(chk["faults"]))
