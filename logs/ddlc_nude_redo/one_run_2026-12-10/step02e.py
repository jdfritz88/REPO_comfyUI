import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "..", "..", "..", "custom_nodes", "freedom_pose_map"))
import keep_test as kt  # noqa: E402
import nodes as pm  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carry  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()
kt.setup_size(NAME)
kt.map_pose(NAME)
pose = kt.POSE["pose"]
notice = kt.POSE["notice"]
data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])
a = np.asarray(src.split()[3])
rows = np.nonzero((a > 128).any(1))[0]
top, bottom = int(rows.min()), int(rows.max())
z = 2
im = bg.resize((int(bg.width * z), int(bg.height * z)), Image.LANCZOS)
im = ImageEnhance.Brightness(im).enhance(0.60)
CARRY, CMARKS = carry.earlier("2e")       # what 2d handed on: its lines and its marks
d = carry.Recorder(ImageDraw.Draw(im), z, "2e", CMARKS)
s = ImageFont.truetype("arial.ttf", 13)
f = ImageFont.truetype("arial.ttf", 15)
b = ImageFont.truetype("arial.ttf", 21)

flat = np.asarray(bg)
q = pm._people(flat)
q = max(q, key=lambda p: p[:18, 2].sum())
sure = lambda i: q[i, 2] >= pm.SURE          # noqa: E731

# the rules are the arm's: the same places found by the finder, or measured off her outline; the same states
FOOT = ("near toes", "near heel", "far toes", "far heel")
JOINTS = {"near toes": (18,), "near heel": (19,), "far toes": (20, 21), "far heel": (22,)}
NUM = {"near toes": "1", "near heel": "2", "far toes": "3", "far heel": "4"}
states = {k: (notice.get(k) or {}).get("state", "not read") for k in FOOT}


def col(state):
    return {"seen": (0, 160, 0), "not seen": (200, 40, 40)}.get(state, (150, 110, 40))


band = a[int(max(0, bottom - 0.05 * (bottom - top))):] > 128 if a.any() else a
e = np.diff(np.concatenate([[0], band.any(0).astype(int), [0]]))
segs = sorted(zip(np.nonzero(e == 1)[0], np.nonzero(e == -1)[0] - 1), key=lambda ab: 0.5 * (ab[0] + ab[1]))
rows_band = np.nonzero(band.any(1))[0]

places = {}
for name in FOOT:
    ids = JOINTS[name]
    pts = [q[i, :2] for i in ids if i < len(q) and sure(i)]
    if pts:
        places[name] = [(float(p[0]), float(p[1])) for p in pts]
    elif segs:
        seg = segs[-1] if name.startswith("far") else segs[0]
        x = 0.5 * (seg[0] + seg[1])
        y = float(bottom - 0.01 * (bottom - top)) if rows_band.size else float(bottom)
        places[name] = [(x, y)] * len(ids)

for name, pts in places.items():
    for px, py in pts:
        d.ellipse([px * z - 16, py * z - 16, px * z + 16, py * z + 16], outline=col(states[name]), width=3)
    px, py = pts[0]
    bx, by = px * z + (-140 if name.startswith("near") else 140), py * z - 44
    d.line([px * z, py * z - 6, bx, by], fill=col(states[name]), width=2)
    box = d.textbbox((0, 0), NUM[name], font=s)
    d.ellipse([bx - 14, by - 14, bx + 14, by + 14], fill=col(states[name]), outline=(255, 255, 255), width=2)
    d.text((bx - (box[2] - box[0]) / 2, by - (box[3] - box[1]) / 2 - 1), NUM[name], fill=(255, 255, 255), font=s)

# the card
head = 104
tile = 210
out = Image.new("RGB", (im.width + 470, head + im.height + 3 * (tile + 26) + 40), (255, 255, 255))
dd = ImageDraw.Draw(out)
dd.text((12, 10), "STEP 2e  -  her heels and toes, the near pair and the far pair", fill=(0, 0, 0), font=b)
dd.text((12, 40), "Her heels and toes, the same rules as her arms: the finder's own points where it is sure, otherwise "
                  "measured off her outline.", fill=(60, 60, 60), font=f)
dd.text((12, 62), "Ground or raised is measured for each of the four, so a toe can be down while its heel is up.",
        fill=(60, 60, 60), font=f)
out.paste(im, (0, head))

# windows, four across, for every place found
order = [(n, p) for n in FOOT for p in places.get(n, [])]
y0 = head + im.height + 30
for i, (name, p) in enumerate(order[:12]):
    hw = 30
    cx, cy = int(p[0]), int(p[1])
    box = (max(0, cx - hw), max(0, cy - hw), min(bg.width, cx + hw), min(bg.height, cy + hw))
    crop = bg.crop(box)
    E = 4
    crop = crop.resize((crop.width * E, crop.height * E), Image.LANCZOS)
    cd = ImageDraw.Draw(crop)
    cd.ellipse([(cx - box[0]) * E - 6, (cy - box[1]) * E - 6, (cx - box[0]) * E + 6, (cy - box[1]) * E + 6],
               outline=(30, 90, 220), width=2)
    tx = 12 + (i % 4) * (tile + 6)
    ty = y0 + (i // 4) * (tile + 26) + 18
    out.paste(crop, (tx, ty))
    dd.text((tx, ty - 17), "%s %s - %s" % (NUM[name], name, states[name]), fill=col(states[name]), font=s)

# the answers, each with its state and its reason
x = im.width + 16
maxw = 470 - 32
y = head + 6
y = carry.print_carried(dd, x, y, CARRY, f, s, maxw) + 2
dd.text((x, y), "HER HEELS AND TOES", fill=(0, 0, 0), font=f)
y += 28
LINES = []
for name in FOOT:
    LINES += carry.item_lines(notice, [name])
for name in ("near toes", "near heel", "far toes", "far heel"):
    LINES += carry.item_lines(notice, ["%s on the ground" % name])
for name in ("near", "far"):
    LINES += carry.item_lines(notice, ["%s foot pointing" % name])
for ln in LINES:
    for part in carry.wrap(dd, ln, s, maxw):
        dd.text((x, y), part, fill=(0, 110, 0) if " seen " in " " + part else (120, 90, 30), font=s)
        y += 18
    y += 3
y += 6
dd.text((x, y), "WHAT IT MEANS", fill=(0, 0, 0), font=f)
y += 24
for a_, c_ in (("states", "seen, hidden, not seen or not read, the same words as every part"),
               ("dropped", "a far heel or far toes that is not seen comes off the map and is said instead"),
               ("ground", "measured per part, never assumed: a raised heel with the toes down is the fairy pose"),
               ("pointing", "her heel to her toes, left as measured, never snapped to a set direction")):
    dd.text((x, y), a_ + ": " + c_, fill=(0, 0, 0), font=s)
    y += 20

out = out.crop((0, 0, out.width, max(head + im.height, y + 24)))
p = os.path.join(OUT, "step02e_heels_toes.jpg")
out.save(p, quality=93)
carry.write("2e", LINES, d.marks)
print(p)
print(" | ".join("%s %s" % (k, states[k]) for k in FOOT))
