import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
src = os.path.join(OUT, "step02a_face.jpg")
base = Image.open(src).convert("RGB")
W, H = base.size
panel = 430
out = Image.new("RGB", (W + panel, H), (255, 255, 255))
out.paste(base, (0, 0))
d = ImageDraw.Draw(out)
s = ImageFont.truetype("arial.ttf", 13)
f = ImageFont.truetype("arial.ttf", 15)
b = ImageFont.truetype("arial.ttf", 21)

# the marks of the FIRST pass (already on this image): eye circles, mouth circle, FAR text, yellow arrow
parts = {
    "1": (372, 543),   # the near eye circle already drawn by the first pass
    "2": (406, 543),   # the far eye circle
    "3": (394, 524),   # the nose, between the eye line and the arrow
    "4": (363, 531),   # the mouth circle
    "5": (389, 543),   # the eye line
    "6": (330, 501),   # the face box corner
}
badges = {
    "1": (285, 470), "2": (505, 470), "3": (480, 590),
    "4": (480, 640), "5": (280, 620), "6": (280, 430),
}
colours = {"1": (0, 160, 0), "2": (200, 40, 40), "3": (0, 160, 0), "4": (0, 120, 220),
           "5": (0, 160, 0), "6": (40, 40, 40)}

# the face box around the existing marks
d.rectangle([330, 501, 448, 585], outline=(255, 255, 255), width=2)

for k, (ax, ay) in parts.items():
    bx, by = badges[k]
    dx, dy = bx - ax, by - ay
    n = max(math.hypot(dx, dy), 1.0)
    ux, uy = dx / n, dy / n
    d.line([(ax + ux * 20, ay + uy * 20), (bx - ux * 16, by - uy * 16)], fill=colours[k], width=2)
    d.ellipse([bx - 15, by - 15, bx + 15, by + 15], fill=colours[k], outline=(255, 255, 255), width=2)
    box = d.textbbox((0, 0), k, font=s)
    d.text((bx - (box[2] - box[0]) / 2, by - (box[3] - box[1]) / 2 - 1), k, fill=(255, 255, 255), font=s)

x = W + 16
d.text((x, 12), "WHAT THE FIRST PASS SAID", fill=(0, 0, 0), font=f)
rows = [
    ("1  near eye", "green circle already drawn", "the eye towards us"),
    ("2  FAR eye", "red - the FAR text marks it", "the eye turned away"),
    ("3  nose", "the yellow arrow is its direction", "picture left"),
    ("4  mouth", "blue circle", "the first pass says: not seen"),
    ("5  eye line", "between the two eye circles", "how the turn is measured"),
    ("6  face box", "the white box", "where the skin and hair are counted"),
]
y = 40
for a, b_, c in rows:
    d.text((x, y), a, fill=(0, 0, 0), font=f)
    d.text((x, y + 18), b_, fill=(40, 40, 40), font=s)
    d.text((x, y + 34), c, fill=(95, 95, 95), font=s)
    y += 54
y += 6
d.text((x, y), "OF THE FIRST PASS", fill=(0, 0, 0), font=f)
y += 24
d.text((x, y), "face: found", fill=(0, 120, 0), font=s)
d.text((x, y + 20), "far eye: picture right", fill=(0, 120, 0), font=s)
d.text((x, y + 40), "hair over the face: 25% skin, seen", fill=(0, 120, 0), font=s)
d.text((x, y + 60), "mouth: NOT seen", fill=(180, 0, 0), font=s)
d.text((x, y + 86), "This image is the first draw, edited only.", fill=(90, 90, 90), font=s)
d.text((x, y + 104), "No new scan was run. The first pass kept", fill=(90, 90, 90), font=s)
d.text((x, y + 122), "no confidence numbers, so none are shown.", fill=(90, 90, 90), font=s)

p = os.path.join(OUT, "step02a_face_edited.jpg")
out.save(p, quality=93)
print(p)
