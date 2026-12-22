import json
import os
from PIL import Image, ImageDraw, ImageFont

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
os.makedirs(OUT, exist_ok=True)
src = json.load(open(os.path.join(HERE, "yuri__menu_art_y.points.json"), encoding="utf-8"))["picture"]
im = Image.open(src).convert("RGBA")
bg = Image.new("RGB", im.size, (255, 255, 255))
bg.paste(im, mask=im.split()[3])
head = 110
out = Image.new("RGB", (bg.width, head + bg.height), (255, 255, 255))
d = ImageDraw.Draw(out)
f = ImageFont.truetype("arial.ttf", 24)
s = ImageFont.truetype("arial.ttf", 15)
d.text((12, 10), "STEP 1  -  the FROM picture", fill=(0, 0, 0), font=f)
d.text((12, 44), "%s  -  %d x %d" % (os.path.basename(src), im.width, im.height), fill=(30, 30, 30), font=s)
d.text((12, 64), "Body turned away, head back over her shoulder, one hand up at her chin.", fill=(30, 30, 30), font=s)
d.text((12, 84), "Everything must match this drawing except that the clothes come off.", fill=(30, 30, 30), font=s)
out.paste(bg, (0, head))
p = os.path.join(OUT, "step01_from.jpg")
out.save(p, quality=92)
print(p)
