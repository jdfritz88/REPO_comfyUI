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

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
sys.path.insert(0, OUT)
import carry  # noqa: E402
CARRY, CMARKS = carry.earlier("4c")      # everything the step before handed on
REC = os.path.join(OUT, "scan_record.json")
NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()

rec = json.load(open(REC, encoding="utf-8"))
BONES = len([m for m in CMARKS if m.get("stage") == "3"])
NOSHOW = pm.noshows(rec["items"])
pose, items = rec["pose"], rec["items"]
data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])

facing = pose.get("facing") or "front"
crop_cut = bool(pose.get("_bottom")) and False
state = "not seen" if facing == "back" else "not read"
why = "she is seen from behind" if facing == "back" else "no mound finder yet, so no mound row"
items["mound"] = {"state": state, "why": why}

z = 2
im = bg.resize((bg.width * z, bg.height * z), Image.LANCZOS)
im = ImageEnhance.Brightness(im).enhance(0.60)
d = ImageDraw.Draw(im)
s = ImageFont.truetype("arial.ttf", 15)
f = ImageFont.truetype("arial.ttf", 17)
b = ImageFont.truetype("arial.ttf", 22)

head = 96
panel = 600
out = Image.new("RGB", (im.width + panel, head + im.height), (255, 255, 255))
dd = ImageDraw.Draw(out)
dd.text((12, 10), "STEP 4c  -  the mound", fill=(0, 0, 0), font=b)
dd.text((12, 40), "A state only; no finder exists, so no mound row. The crotch is 2g's.", fill=(60, 60, 60), font=f)
dd.text((12, 64), "FROM: %s" % os.path.basename(data["picture"]), fill=(60, 60, 60), font=s)
out.paste(im, (0, head))
carry.draw_marks(ImageDraw.Draw(out), CMARKS, z, 0, head)   # every mark before this step

x = im.width + 16
y = head + 10


def line(txt, font=s, colour=(0, 0, 0), gap=20):
    global y
    dd.text((x, y), txt, fill=colour, font=font)
    y += gap


y = carry.print_skeleton_note(dd, x, y, BONES, f, s, panel - 34)
y = carry.print_noshows(dd, x, y, NOSHOW, f, s, panel - 34)
y = carry.print_carried(dd, x, y, CARRY, f, s, panel - 34)
line("MOUND", f)
line("state: %s" % state, s, (110, 60, 170))
line(why, s, (110, 110, 110))
y += 8
line("NOT READ WHEN", f)
line("no mound finder exists yet; a state is all this step can give", s, (70, 70, 70))
y += 8
line("USED BY", f)
line("the drawing program prefers a mound row over the joint row when one is ever read, printing both", s, (70, 70, 70))

out = out.crop((0, 0, out.width, max(head + im.height, y + 20)))
out.save(os.path.join(OUT, "step04c_mound.jpg"), quality=93)

json.dump(rec, open(REC, "w", encoding="utf-8"), default=str)      # the mound state joins the answers
carry.write("4c", ["mound " + state + " - " + why,
                   "skeleton acknowledged from 3b: %d bones drawn in 3b's own places, unchanged, no rescan" % BONES]
            + NOSHOW, [])
print(os.path.join(OUT, "step04c_mound.jpg"))
print("mound", state)
