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
data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])
a = np.asarray(src.split()[3])

place, cstate, why = pm.crotch_place(pose)          # out of 2d's hip row and legs answer, 2f's hip places, 2b's face
items["crotch"] = {"state": cstate, "why": (place["from"] if place else why)}
inside = False
if place:
    row = int(place["y"])
    run = np.nonzero(a[row] > 128)[0]
    inside = bool(len(run) and run.min() <= place["x"] <= run.max())
    items["crotch"]["inside"] = inside
    pose["crotch"] = (round(place["x"], 1), round(place["y"], 1))
    pose["crotch_x"], pose["crotch_y"] = place["x"], place["y"]
else:
    pose["crotch"] = pose["crotch_x"] = pose["crotch_y"] = None
pose["crotch_state"] = cstate

z = 2
im = bg.resize((bg.width * z, bg.height * z), Image.LANCZOS)
im = ImageEnhance.Brightness(im).enhance(0.60)
CARRY, CMARKS = carry.earlier("2g")       # what the step before handed on: its lines and its marks
d = carry.Recorder(ImageDraw.Draw(im), z, "2g", CMARKS)
s = ImageFont.truetype("arial.ttf", 15)
f = ImageFont.truetype("arial.ttf", 17)
b = ImageFont.truetype("arial.ttf", 22)

if place:
    px, py = place["x"] * z, place["y"] * z
    d.line([px - 14, py, px + 14, py], fill=(220, 60, 60), width=3)
    d.line([px, py - 14, px, py + 14], fill=(220, 60, 60), width=3)
    d.line([place["x"] * z, int(pose["hip_y"]) * z, px, py - 16], fill=(200, 120, 120), width=2)
    d.text((px + 16, py - 8), "crotch %s" % cstate, fill=(220, 60, 60), font=s)
    d.text((px + 16, py + 10), "%.0f px below her hip row" % place["drop"], fill=(120, 60, 60), font=s)

head = 96
panel = 620
out = Image.new("RGB", (im.width + panel, head + im.height), (255, 255, 255))
dd = ImageDraw.Draw(out)
dd.text((12, 10), "STEP 2g  -  the crotch, worked out below her hips", fill=(0, 0, 0), font=b)
dd.text((12, 40), "Worked out from the record alone: her hip row (2d), her hip places (2f), her face width (2b) and the",
        fill=(60, 60, 60), font=f)
dd.text((12, 64), "anatomy facts. Nothing of it looks at the picture.", fill=(60, 60, 60), font=f)
dd.text((12, 88), "FROM: %s" % os.path.basename(data["picture"]), fill=(60, 60, 60), font=s)
out.paste(im, (0, head))

x = im.width + 16
y = head + 10


def line(txt, font=s, colour=(0, 0, 0), gap=20):
    global y
    for part in carry.wrap(dd, txt, font, panel - 32):     # long lines break inside the panel, never off the card
        dd.text((x, y), part, fill=colour, font=font)
        y += gap


y = carry.print_carried(dd, x, y, CARRY, f, s, panel - 32)
line("CROTCH", f)
line("state: %s" % items["crotch"]["state"], s, (110, 60, 170) if cstate != "seen" else (0, 120, 0))
if place:
    line(items["crotch"]["why"], s, (70, 70, 70))
    line("across: her hips' middle, %.1f" % place["x"], s, (70, 70, 70))
    line("row: %.1f" % place["y"], s, (70, 70, 70))
    line("inside her outline at that row: %s" % ("yes" if inside else "no - check"), s,
         (0, 120, 0) if inside else (180, 0, 0))
else:
    line(items["crotch"]["why"], s, (180, 0, 0))
y += 8
line("READ FROM", f)
line("2d: her hip row %s" % int(pose.get("hip_y") or 0), s, (70, 70, 70))
line("2f: her two hip places, middle %.1f" % float(pose.get("_cx") or 0), s, (70, 70, 70))
line("2b: her face width, for the second scale", s, (70, 70, 70))
y += 8
line("NOT READ WHEN", f)
line("her hip row is not read, her legs give no gap, or she sits or lies", s, (70, 70, 70))

out = out.crop((0, 0, out.width, max(head + im.height, y + 20)))
out.save(os.path.join(OUT, "step02g_crotch.jpg"), quality=93)

carry.write("2g", [
    "crotch " + cstate + " - " + items["crotch"]["why"],
    "crotch inside her outline " + ("yes" if inside else ("no" if place else "n/a")),
], d.marks)
fresh = json.load(open(REC, encoding="utf-8"))
fresh["items"], fresh["pose"] = rec["items"], rec["pose"]
json.dump(fresh, open(REC, "w", encoding="utf-8"), default=str)
print(os.path.join(OUT, "step02g_crotch.jpg"))
print("crotch", cstate, "inside", inside)
