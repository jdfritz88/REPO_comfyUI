import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
import keep_test as kt  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
NAME = "yuri__menu_art_y"
kt.setup_size(NAME)
kt.map_pose(NAME)
pose = kt.POSE["pose"]
notice = kt.POSE["notice"]
face = pose["face_points"]
data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])
z = 2
im = bg.resize((bg.width * z, bg.height * z), Image.LANCZOS)
im = ImageEnhance.Brightness(im).enhance(0.60)
d = ImageDraw.Draw(im)
s = ImageFont.truetype("arial.ttf", 13)
f = ImageFont.truetype("arial.ttf", 15)
b = ImageFont.truetype("arial.ttf", 21)


def ring_badge(ax, ay, r, bx, by, text, colour):
    import math
    ax, ay, bx, by = float(ax), float(ay), float(bx), float(by)
    d.ellipse([ax - r, ay - r, ax + r, ay + r], outline=colour, width=3)
    d.ellipse([ax - 2, ay - 2, ax + 2, ay + 2], fill=colour)
    dx, dy = bx - ax, by - ay
    n = max(math.hypot(dx, dy), 1.0)
    ux, uy = dx / n, dy / n
    d.line([(ax + ux * r, ay + uy * r), (bx - ux * 16, by - uy * 16)], fill=colour, width=2)
    d.ellipse([bx - 15, by - 15, bx + 15, by + 15], fill=colour, outline=(255, 255, 255), width=2)
    box = d.textbbox((0, 0), text, font=s)
    d.text((bx - (box[2] - box[0]) / 2, by - (box[3] - box[1]) / 2 - 1), text, fill=(255, 255, 255), font=s)


eyes_l = tuple(v * z for v in face["eyes"][0])
eyes_r = tuple(v * z for v in face["eyes"][1])
nose = tuple(v * z for v in face["nose"])
mouth = tuple(v * z for v in face["mouth"])
box = [int(v * z) for v in face["box"]]
far = face["far_eye"]
far_pt, near_pt = (eyes_r, eyes_l) if far == "picture right" else (eyes_l, eyes_r)
d.rectangle(box, outline=(255, 255, 255), width=2)
d.line([tuple(map(float, eyes_l)), tuple(map(float, eyes_r))], fill=(0, 200, 0), width=1)
ring_badge(near_pt[0], near_pt[1], 18, near_pt[0] - 100, near_pt[1] - 70, "1", (0, 160, 0))
ring_badge(far_pt[0], far_pt[1], 18, far_pt[0] + 110, far_pt[1] - 70, "2", (200, 40, 40))
ring_badge(nose[0], nose[1], 13, nose[0] + 120, nose[1] + 10, "3", (0, 160, 0))
ring_badge(mouth[0], mouth[1], 14, mouth[0] + 150, mouth[1] + 30, "4", (0, 160, 0))
mid = ((eyes_l[0] + eyes_r[0]) / 2, (eyes_l[1] + eyes_r[1]) / 2)
ring_badge(mid[0], mid[1], 14, mid[0] - 120, mid[1] + 90, "5", (0, 160, 0))
ring_badge(box[0], box[1], 12, box[0] - 28, box[1] - 28, "6", (40, 40, 40))
dx = -130 if face["nose_side"] == "picture left" else 130
d.line([(nose[0], nose[1] + 16), (nose[0] + dx, nose[1] + 16)], fill=(255, 220, 0), width=3)
d.polygon([(nose[0] + dx, nose[1] + 16), (nose[0] + dx - (20 if dx > 0 else -20), nose[1] + 7),
           (nose[0] + dx - (20 if dx > 0 else -20), nose[1] + 25)], fill=(255, 220, 0))

head = 74
panel = 430
out = Image.new("RGB", (im.width + panel, head + im.height), (255, 255, 255))
dd = ImageDraw.Draw(out)
dd.text((12, 10), "STEP 2a  -  the finder chosen, the head and face scanned", fill=(0, 0, 0), font=b)
dd.text((12, 38), "This picture is a drawing (hard edges, strong colour), so the anime finders are used and the head is read even with the face turned. Rings are the parts.", fill=(60, 60, 60), font=f)
out.paste(im, (0, head))
x = im.width + 16
y = head + 6
dd.text((x, y), "WHAT THE FACE FINDER READ", fill=(0, 0, 0), font=f)
y += 28
rows = [
    ("finder", "%s - %s" % (face["mode"], "anime head + anime face" if face["mode"] == "drawing" else "photo finder")),
    ("1  near eye", "the eye towards us"),
    ("2  FAR eye", far + " - the side turned away"),
    ("3  nose", "points %s, %.2h eye spacings" % (face["nose_side"], face["turn"])),
    ("4  mouth", notice["mouth"]["state"]),
    ("5  eye line", "%.0f px, %.2h of the face height" % (face["fw"], face["fw"] / max(face["mouth"][1] - (face["eyes"][0][1] + face["eyes"][1][1]) / 2.0, 1.0))),
    ("6  face box", "%s skin, %s hair" % (round(face["skin"] * 100), 100 - round(face["skin"] * 100))),
]
for a, c in rows:
    dd.text((x, y), a, fill=(0, 0, 0), font=f)
    dd.text((x, y + 18), c, fill=(40, 40, 40), font=s)
    y += 44
y += 8
dd.text((x, y), "WHAT IT MEANS", fill=(0, 0, 0), font=f)
y += 24
for name, text, good in (
        ("face", "found on the crop", True),
        ("hair over the face", notice["hair over face"]["state"] + " - " + notice["hair over face"]["why"], True),
        ("turn", "%.2h, over the 0.10 line" % face["turn"], True),
        ("mouth", notice["mouth"]["state"], notice["mouth"]["state"] == "seen")):
    dd.text((x, y), "%s: %s" % (name, text), fill=(0, 120, 0) if good else (180, 0, 0), font=s)
    y += 20
y += 8
dd.text((x, y), "Changed 2026-12-10: face on an enlarged head crop, points put back.", fill=(90, 90, 90), font=s)

p = os.path.join(OUT, "step02a_face_new.jpg")
out.save(p, quality=93)
print(p)
