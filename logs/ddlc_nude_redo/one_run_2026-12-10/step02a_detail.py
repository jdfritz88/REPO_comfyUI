import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "..", "..", "..", "custom_nodes", "freedom_pose_map"))
import feature_points_test as fp  # noqa: E402
import nodes as pm  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
NAME = "yuri__menu_art_y"
data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
flat = Image.new("RGB", src.size, (255, 255, 255))
flat.paste(src, mask=src.split()[3])
alpha = np.asarray(flat.convert("RGBA").split()[3]).astype(np.float32)
rgb8 = np.asarray(flat)
q = pm._people(rgb8)
q = max(q, key=lambda p: p[:18, 2].sum())
sure = lambda i: q[i, 2] >= pm.SURE
skin = pm._face_skin(rgb8, alpha)
pose = pm.pose_reading(q, sure, rgb8, alpha, src.width, src.height)
notice = pm.notice(rgb8, alpha, q, sure, pose, None, skin)

S = fp.sansclothes_module(cpu=True)
face = max(S._faces(rgb8), key=lambda z: (z.bbox[2] - z.bbox[0]) * (z.bbox[3] - z.bbox[1]))
lm = np.asarray(face.landmark_2e_106, np.float64)

z = 2
im = flat.resize((flat.width * z, flat.height * z), Image.LANCZOS)
im = ImageEnhance.Brightness(im).enhance(0.60)
d = ImageDraw.Draw(im)
s = ImageFont.truetype("arial.ttf", 13)
f = ImageFont.truetype("arial.ttf", 15)
b = ImageFont.truetype("arial.ttf", 21)


def P(i):
    return q[i, 0] * z, q[i, 1] * z


def ring_badge(ax, ay, r_part, bx, by, text, colour):
    """A circle on the body part, a numbered circle beside it in the same colour, and a line joining the two rings.
    The line stops at the rings, so neither circle is crossed."""
    import math
    ax, ay, bx, by = float(ax), float(ay), float(bx), float(by)
    bx = min(max(bx, 22), im.width - 22)
    by = min(max(by, 22), im.height - 22)
    d.ellipse([ax - r_part, ay - r_part, ax + r_part, ay + r_part], outline=colour, width=3)
    d.ellipse([ax - 2, ay - 2, ax + 2, ay + 2], fill=colour)
    dx, dy = bx - ax, by - ay
    n = max(math.hypot(dx, dy), 1.0)
    ux, uy = float(dx / n), float(dy / n)
    d.line([(ax + ux * r_part, ay + uy * r_part), (bx - ux * 16, by - uy * 16)], fill=colour, width=2)
    r = 15
    d.ellipse([bx - r, by - r, bx + r, by + r], fill=colour, outline=(255, 255, 255), width=2)
    box = d.textbbox((0, 0), text, font=s)
    d.text((bx - (box[2] - box[0]) / 2, by - (box[3] - box[1]) / 2 - 1), text, fill=(255, 255, 255), font=s)


def cross(x, y, colour):
    """The scan's own point, small, so its error can be seen against the part ring."""
    x, y = float(x), float(y)
    d.line([(x - 7, y), (x + 7, y)], fill=colour, width=2)
    d.line([(x, y - 7), (x, y + 7)], fill=colour, width=2)


eye_left = lm[33:43].mean(0) * z
eye_right = lm[87:97].mean(0) * z
nose_pt = lm[85] * z
mouth_pt = lm[55:71].mean(0) * z
fw = abs(eye_right[0] - eye_left[0])
eye_src = abs(lm[87:97].mean(0)[0] - lm[33:43].mean(0)[0])
face_h_src = abs(mouth_pt[1] / z - (eye_left[1] + eye_right[1]) / 2 / z)
shrink = eye_src / max(face_h_src, 1.0)
turn = (q[30, 0] - q[48, 0]) / max(abs(q[36, 0] - q[45, 0]), 1.0)
skin_pct = notice["hair over face"]["why"]
mouth_sure = sure(48)
far = pose.get("far_eye")

x0 = max(0, min(eye_left[0], eye_right[0]) - 0.9 * fw)
x1 = min(im.width, max(eye_left[0], eye_right[0]) + 0.9 * fw)
y0 = max(0, min(eye_left[1], eye_right[1]) - 0.7 * fw)
y1 = min(im.height, mouth_pt[1] + 0.9 * fw)
d.rectangle([x0, y0, x1, y1], outline=(255, 255, 255), width=2)

d.line([tuple(map(float, eye_left)), tuple(map(float, eye_right))], fill=(0, 200, 0), width=1)
ring_badge(eye_left[0], eye_left[1], 18, eye_left[0] - 110, eye_left[1] - 60, "1", (0, 160, 0))
ring_badge(eye_right[0], eye_right[1], 18, eye_right[0] + 110, eye_right[1] - 60, "2", (200, 40, 40))
ring_badge(nose_pt[0], nose_pt[1], 13, nose_pt[0] + 120, nose_pt[1] + 10, "3",
           (0, 160, 0) if sure(30) else (110, 110, 110))
ring_badge(mouth_pt[0], mouth_pt[1], 14, mouth_pt[0] + 150, mouth_pt[1] + 30, "4",
           (0, 160, 0) if mouth_sure else (220, 120, 0))
mid = ((eye_left[0] + eye_right[0]) / 2, (eye_left[1] + eye_right[1]) / 2)
ring_badge(mid[0], mid[1], 14, mid[0] - 120, mid[1] + 90, "5", (0, 160, 0))
ring_badge(x0, y0, 12, x0 - 26, y0 - 26, "6", (40, 40, 40))

# the scan's own four points, as crosses, so its places can be compared with the part rings
cross(*P(45), (0, 160, 0))
cross(*P(36), (200, 40, 40))
cross(*P(30), (0, 160, 0) if sure(30) else (110, 110, 110))
cross(*P(48), (0, 160, 0) if mouth_sure else (220, 120, 0))

# the nose's direction, drawn as its own arrow below the nose
dx = -130 if pose.get("nose_side") == "picture left" else 130
d.line([nose_pt[0], nose_pt[1] + 16, nose_pt[0] + dx, nose_pt[1] + 16], fill=(255, 220, 0), width=3)
d.polygon([(nose_pt[0] + dx, nose_pt[1] + 16), (nose_pt[0] + dx - (20 if dx > 0 else -20), nose_pt[1] + 7),
           (nose_pt[0] + dx - (20 if dx > 0 else -20), nose_pt[1] + 25)], fill=(255, 220, 0))

head = 70
panel = 430
foot = 26
out = Image.new("RGB", (im.width + panel, head + im.height + foot), (255, 255, 255))
dd = ImageDraw.Draw(out)
dd.text((12, 10), "STEP 2a  -  the face and the head", fill=(0, 0, 0), font=b)
dd.text((12, 38), "Ring = the part itself. Cross = the scan's own point. One pass of the finder; another pass can differ.", fill=(60, 60, 60), font=f)
out.paste(im, (0, head))

x = im.width + 16
y = head + 6
dd.text((x, y), "WHAT THE SCAN READ", fill=(0, 0, 0), font=f)
y += 28
rows = [
    ("1  near eye", "finder %.2g, %s" % (q[45, 2], "sure" if sure(45) else "not sure"),
     "the eye on the side towards us"),
    ("2  FAR eye", "finder %.2g, %s" % (q[36, 2], "sure" if sure(36) else "not sure"),
     "the eye on the side turned away"),
    ("3  nose", "finder %.2g, %s" % (q[30, 2], "sure" if sure(30) else "not sure"),
     "the yellow arrow is its direction: %s" % pose.get("nose_side")),
    ("4  mouth", "finder %.2g, %s" % (q[48, 2], "sure" if mouth_sure else "not sure"),
     "a sure mouth is a seen mouth"),
    ("5  eye line", "%.0f px, %.2g of the face height" % (eye_src, shrink),
     "0.34 or more = square to us; under 0.16 = side-on"),
    ("6  face box", "%s skin" % (skin_pct or "?"), "under 45% skin = hair lies over the face"),
]
for title, value, meaning in rows:
    dd.text((x, y), title, fill=(0, 0, 0), font=f)
    dd.text((x, y + 18), value, fill=(40, 40, 40), font=s)
    dd.text((x, y + 34), meaning, fill=(95, 95, 95), font=s)
    y += 56

y += 8
dd.text((x, y), "WHAT IT MEANS", fill=(0, 0, 0), font=f)
y += 24
verdict = [
    ("face", "found - the scan does not have to guess", True),
    ("far eye", "%s - correct side for a head turned %s" % (far, pose.get("nose_side")), True),
    ("nose", "%.2g eye spacings off the middle; over 0.10 = turned" % turn, True),
    ("mouth", "%s - %s" % (notice["mouth"]["state"], "correct, it is visible"
                           if notice["mouth"]["state"] == "seen" else "WRONG, it is visible"),
     notice["mouth"]["state"] == "seen"),
    ("note", "the finder's exact places are rough on this drawing", None),
]
for name, text, good in verdict:
    dd.text((x, y), name + ": " + text, fill=(0, 120, 0) if good else ((180, 0, 0) if good is False else (90, 90, 90)),
            font=s)
    y += 20

p = os.path.join(OUT, "step02a_face_detail.jpg")
out.save(p, quality=93)
print(p)
