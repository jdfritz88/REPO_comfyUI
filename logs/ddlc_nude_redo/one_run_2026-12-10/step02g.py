import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map")
import keep_test as kt  # noqa: E402
import nodes as pm  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carry  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
REC = os.path.join(OUT, "scan_record.json")
NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()

rec = json.load(open(REC, encoding="utf-8"))
pose, items = rec["pose"], rec["items"]
q = np.asarray(rec["q"], np.float32)
sure = lambda i: q[i, 2] >= pm.SURE                                   # noqa: E731

data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])
a = np.asarray(src.split()[3])

far = "picture right" if pose.get("nose_side") == "picture left" else "picture left"
near = "picture left" if far == "picture right" else "picture right"
items.update(pm.hip_items(pose, near, far, sure))                     # 2g writes the four items, not the scan

hip_w = float(pose.get("hip_w") or 0) * 0.5
cx = float(pose.get("_cx") or 0)
hip_y = int(pose.get("hip_y") or 0)
knee_sep = abs(float(q[11, 0] - q[8, 0])) if False else abs(float(q[11, 0] - q[8, 0]))
knee_pair = abs(float(q[12, 0] - q[9, 0]))

checks = []
run = np.nonzero(a[hip_y] > 128)[0] if hip_y else []
for tag, hi, kn in (("near", 8 if near == "picture left" else 11, 9 if near == "picture left" else 12),
                    ("far", 11 if near == "picture left" else 8, 12 if near == "picture left" else 9)):
    above = bool(hip_y < float(q[kn, 1])) if sure(kn) else False
    checks.append(("the %s hip sits above its own knee" % tag, above,
                   "hip row %d, knee row %d" % (hip_y, int(q[kn, 1])) if sure(kn) else "her knee is not read"))
checks.append(("the hip pair is wider than the knee pair", hip_w * 2 > knee_pair,
               "%.1f against %.1f" % (hip_w * 2, knee_pair)))
inside = all(len(run) and run.min() <= cx - hip_w and cx + hip_w <= run.max() for _ in [0]) if len(run) else False
checks.append(("both hip places lie inside her outline", inside,
               "outline %d to %d" % (int(run.min()), int(run.max())) if len(run) else "no outline on that row"))

z = 2
im = bg.resize((bg.width * z, bg.height * z), Image.LANCZOS)
im = ImageEnhance.Brightness(im).enhance(0.60)
CARRY, CMARKS = carry.earlier("2g")       # what the step before handed on: its lines and its marks
d = carry.Recorder(ImageDraw.Draw(im), z, "2g", CMARKS)
s = ImageFont.truetype("arial.ttf", 15)
f = ImageFont.truetype("arial.ttf", 17)
b = ImageFont.truetype("arial.ttf", 22)

if hip_w:
    for side, xx in (("picture left", cx - hip_w), ("picture right", cx + hip_w)):
        d.ellipse([xx * z - 9, hip_y * z - 9, xx * z + 9, hip_y * z + 9], outline=(0, 120, 220), width=3)
    d.text((cx * z - 70, hip_y * z + 14), "%s - %.1f px wide" % (pose.get("hip_w_state"), hip_w * 2),
           fill=(0, 80, 180), font=s)

head = 96
panel = 600
out = Image.new("RGB", (im.width + panel, head + im.height), (255, 255, 255))
dd = ImageDraw.Draw(out)
dd.text((12, 10), "STEP 2g  -  the hips and thighs: two places, two entries, their checks",
        fill=(0, 0, 0), font=b)
dd.text((12, 40), "Places only; nothing is read here. The arms (2f) came before.", fill=(60, 60, 60), font=f)
dd.text((12, 64), "FROM: %s" % os.path.basename(data["picture"]), fill=(60, 60, 60), font=s)
out.paste(im, (0, head))

x = im.width + 16
y = head + 10


def line(txt, font=s, colour=(0, 0, 0), gap=20):
    global y
    for part in carry.wrap(dd, txt, font, panel - 32):     # long lines break inside the panel, never off the card
        dd.text((x, y), part, fill=colour, font=font)
        y += gap


y = carry.print_carried(dd, x, y, CARRY, f, s, panel - 32)
line("THE TWO ENTRIES", f)
line("height: %s" % items["hip height"]["state"], s, (70, 70, 70))
line(items["hip height"]["why"], s, (110, 110, 110))
line("width: %s" % items["hip width"]["state"], s, (70, 70, 70))
line(items["hip width"]["why"], s, (110, 110, 110))
y += 8
line("THE PLACES", f)
line("one hip each side of her middle %.1f, half the width out" % cx, s, (70, 70, 70))
y += 8
line("CHECKS", f)
for name, ok, why in checks:
    line(("PASS  " if ok else "FAIL  ") + name, s, (0, 120, 0) if ok else (180, 0, 0))
    line("      " + why, s, (110, 110, 110))
y += 8
line("THIGHS", f)
line("near thigh %s, far thigh %s - the line from each hip to its own knee"
     % (items["near thigh"]["state"], items["far thigh"]["state"]), s, (70, 70, 70))

out = out.crop((0, 0, out.width, max(head + im.height, y + 20)))
out.save(os.path.join(OUT, "step02g_hips_thighs.jpg"), quality=93)

carry.write("2g", [
    "hip height " + items["hip height"]["state"],
    "hip width " + items["hip width"]["state"] + " - " + items["hip width"]["why"],
    "near hip " + items["near hip"]["state"] + ", far hip " + items["far hip"]["state"],
    "near thigh " + items["near thigh"]["state"] + ", far thigh " + items["far thigh"]["state"],
    "checks " + " | ".join(("%s=%s" % (n, "PASS" if ok else "FAIL")) for n, ok, _ in checks),
], d.marks)
fresh = json.load(open(REC, encoding="utf-8"))          # re-read, so the line 2g just wrote survives
fresh["items"], fresh["pose"] = rec["items"], rec["pose"]
json.dump(fresh, open(REC, "w", encoding="utf-8"), default=str)
print(os.path.join(OUT, "step02g_hips_thighs.jpg"))
print(" | ".join(("%s %s" % (n, "PASS" if ok else "FAIL")) for n, ok, _ in checks))
