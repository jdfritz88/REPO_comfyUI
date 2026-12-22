import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
data = json.load(open(os.path.join(HERE, "yuri__menu_art_y.points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])

z = 2
im = bg.resize((bg.width * z, bg.height * z), Image.LANCZOS)
ml, mr, mt, mb, panel = 130, 130, 80, 80, 640
W = ml + im.width + mr + panel
H = mt + im.height + mb
canvas = Image.new("RGB", (W, H), (255, 255, 255))
canvas.paste(im, (ml, mt))
d = ImageDraw.Draw(canvas)

f = ImageFont.truetype("arial.ttf", 22)
s = ImageFont.truetype("arial.ttf", 19)


def rot_text(text, angle):
    t = Image.new("RGBA", (340, 44), (0, 0, 0, 0))
    td = ImageDraw.Draw(t)
    td.text((4, 8), text, fill=(0, 0, 0, 255), font=f)
    return t.rotate(angle, expand=True)


def paste_rot(text, cx, cy, angle):
    t = rot_text(text, angle)
    canvas.paste(t, (int(cx - t.width / 2), int(cy - t.height / 2)), t)


paste_rot("IMAGE LEFT", ml / 2, H / 2, 90)
paste_rot("IMAGE RIGHT", ml + im.width + mr / 2, H / 2, -90)
d.rectangle([ml, mt, ml + im.width, mt + im.height], outline=(0, 0, 0), width=3)


def badge(x, y, letter, colour):
    d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=colour, outline=(255, 255, 255), width=3)
    box = d.textbbox((0, 0), letter, font=f)
    d.text((x - (box[2] - box[0]) / 2, y - (box[3] - box[1]) / 2 - 2), letter, fill=(255, 255, 255), font=f)


items = [
    ("A", (187, 133), (0, 160, 0), (-120, -80),
     "near eye - picture-LEFT eye, her RIGHT eye"),
    ("B", (240, 128), (200, 40, 40), (110, -90),
     "far eye - picture-RIGHT eye, her LEFT eye"),
    ("C", (267, 99), (150, 60, 200), (120, -40),
     "seen hair clip - picture-RIGHT, above B"),
    ("D", (214, 168), (30, 80, 220), (-140, 40),
     "chin centre - picture-LEFT of the face's middle"),
    ("E", (200, 182), (0, 160, 0), (-140, 90),
     "chin hand - picture-LEFT, below her RIGHT side of the chin"),
    ("F", (148, 348), (200, 40, 40), (-130, -50),
     "book hand - picture-LEFT of her body, on the red book"),
]
for letter, (x, y), colour, (dx, dy), _txt in items:
    cx, cy = ml + x * z, mt + y * z
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=colour, width=4)
    bx, by = cx + dx, cy + dy
    vx, vy = bx - cx, by - cy
    n = max(math.hypot(vx, vy), 1.0)
    ux, uy = vx / n, vy / n
    d.line([(cx + ux * 34, cy + uy * 34), (bx - ux * 24, by - uy * 24)], fill=colour, width=3)
    badge(bx, by, letter, colour)

x = ml + im.width + mr + 24
y = mt + 10
d.text((x, y), "WHAT THE LETTERS MARK", fill=(0, 0, 0), font=f)
y += 36
for letter, _pt, colour, _off, txt in items:
    badge(x + 24, y + 12, letter, colour)
    line, yy = "", y
    for word in txt.split():
        trial = (line + " " + word).strip()
        if d.textlength(trial, font=s) <= panel - 130 or not line:
            line = trial
        else:
            d.text((x + 58, yy), line, fill=(0, 0, 0), font=s)
            yy += 24
            line = word
    d.text((x + 58, yy), line, fill=(0, 0, 0), font=s)
    y = yy + 44

y += 12
d.text((x, y), "IMAGE EDGES", fill=(0, 0, 0), font=f)
y += 30
for line in ("IMAGE LEFT: along the left border.",
             "IMAGE RIGHT: along the right border.",
             "Picture-left means viewer left.",
             "Her left and right are the reverse."):
    d.text((x, y), line, fill=(60, 60, 60), font=s)
    y += 26

p = os.path.join(OUT, "from_labelled.png")
canvas.save(p)
print(p)
