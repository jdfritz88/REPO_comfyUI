import json
import os
import re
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
RULEBOOK = r"F:\Apps\freedom_system\REPO_comfyUI\codex\Fashion_Nude_Rulebook.md"
NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()

kt.setup_size(NAME)
data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])

girl_key = NAME.split("__")[0]
girl = girl_key.capitalize()
text = open(RULEBOOK, encoding="cp1252", errors="replace").read()

m = re.search(r"C\d+\.\s*" + re.escape(girl) + r"\b(.*?)(?=\nC\d+\.|\nSummary:)", text, re.S)
section = m.group(1) if m else ""
am = re.search(r"-\s*Accessories:\s*(.+?)(?=\n\s*-\s|\nSummary:)", section, re.S)
written = " ".join(am.group(1).split()) if am else "accessories line missing in the written spec"

header_idx = None
table_val = "accessories cell missing in the summary table"
for line in text.splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if "Monika" in cells and "Yuri" in cells and not line.startswith("| Accessories"):
        header_idx = cells.index(girl)
    if line.startswith("| Accessories") and header_idx is not None:
        vals = [c.strip() for c in line.strip().strip("|").split("|")]
        if header_idx < len(vals):
            table_val = vals[header_idx]
        break

z = 2
im = bg.resize((bg.width * z, bg.height * z), Image.LANCZOS)
im = ImageEnhance.Brightness(im).enhance(0.60)
CARRY, CMARKS = carry.earlier("2h")       # what 2g handed on: its lines and its marks
md = carry.Recorder(ImageDraw.Draw(im), z, "2h", CMARKS)   # 2h draws nothing of its own on her
f = ImageFont.truetype("arial.ttf", 20)
s = ImageFont.truetype("arial.ttf", 17)
b = ImageFont.truetype("arial.ttf", 24)

head = 110
panel = 620
out = Image.new("RGB", (im.width + panel, head + im.height), (255, 255, 255))
d = ImageDraw.Draw(out)
d.text((12, 10), "STEP 2h  -  accessories pulled for %s" % girl, fill=(0, 0, 0), font=b)
d.text((12, 44), "Pulled from the written specs and the summary table in the rulebook. Locations come in 2i.",
       fill=(60, 60, 60), font=f)
d.text((12, 72), "FROM: %s" % os.path.basename(data["picture"]), fill=(60, 60, 60), font=s)
out.paste(im, (0, head))

x = im.width + 16
maxw = panel - 32
y = head + 10


def wrap(txt, font):
    words = txt.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(title, body, colour=(0, 0, 0)):
    global y
    d.text((x, y), title, fill=(0, 0, 0), font=f)
    y += 30
    for line in wrap(body, s):
        d.text((x, y), line, fill=colour, font=s)
        y += 22
    y += 14


y = carry.print_carried(d, x, y, CARRY, f, s, maxw) + 6
block("GIRL", "%s - from the FROM picture name %s" % (girl, NAME))
block("WRITTEN SPEC - EACH WOMAN'S SPECS", written)
block("SUMMARY TABLE - Accessories row, %s column" % girl, table_val)
d.text((x, y), "PULLED FOR THIS FROM", fill=(0, 0, 0), font=f)
y += 30
for line in wrap(written, s):
    d.text((x, y), line, fill=(0, 110, 0), font=s)
    y += 22

carry.write("2h", ["C12: " + written, "table: " + table_val]
            + carry.item_lines(carry.load().get("items"), ("accessory, light", "accessory, red", "accessory, dark clip")),
            md.marks)
p = os.path.join(OUT, "step02h_accessories.jpg")
out.save(p, quality=93)
print(p)
print("written:", written)
print("table:", table_val)
