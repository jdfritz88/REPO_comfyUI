import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageEnhance

# ---------------------------------------------------------------------------------------------------------------
# WHY THE WORDS CARRY FACTS AND THE SKELETON CARRIES PLACES
#
# The user asked, 2026-12-15:
#   "Why is this? If im trying to get the TO image pose as close to FROM image pose, would coordinates help?
#    Yes or no, they would or would not help."
#
# The answer is no, coordinates in the prompt would not help the picture:
#
# - The prompt reader is Qwen's text encoder. It turns words into a meaning vector. It has no idea where pixel 265 is
#   on a 481-wide sheet, and has never been trained to read numbers tied to a canvas. Feed it "(265, 100)" and it
#   treats the digits as tokens, not as a place.
# - The place still reaches the painter, by a different door: the skeleton. That is a picture, and its bones sit on her
#   measured joints. So the coordinates are already used, in the form the painter can read.
# - Numbers in words add a third, weaker voice, and can conflict: 265 in the prompt is meaningless to the encoder while
#   the skeleton's 265 is exact. A coordinate list mainly lengthens the prompt.
# - Numbers do earn their place in the rulebook's spec table, as measurements for checking, not for the words. The skin
#   colour triple removed from the words on 2026-12-14 is the same lesson.
# - The exception worth naming: when the skeleton is wrong at one place, saying it in coordinates will not repair it,
#   but saying it in words will. So fixes go into the skeleton code, never into the prompt.
# ---------------------------------------------------------------------------------------------------------------

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
import keep_test as kt  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
NAME = "yuri__menu_art_y"
kt.setup_size(NAME)
kt.map_pose(NAME)
data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
pose = kt.POSE["pose"]
notice = kt.POSE["notice"]
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])
z = 2
im = bg.resize((int(bg.width * z), int(bg.height * z)), Image.LANCZOS)
im = ImageEnhance.Brightness(im).enhance(0.55)
d = ImageDraw.Draw(im)
f = ImageFont.truetype("arial.ttf", 22)
s = ImageFont.truetype("arial.ttf", 15)


def at(name):
    q = data["parts"].get(name)
    if not q:
        return None
    box = [q["points"][k] for k in ("top", "bottom", "left", "right")]
    x0 = (box[2]["x"] + box[3]["x"]) / 2 * z
    y0 = (box[0]["y"] + box[1]["y"]) / 2 * z
    return x0, y0


far = pose.get("far_eye")
nose = pose.get("nose_side")
for name in ("eye, picture left", "eye, picture right"):
    q = at(name)
    if q:
        r = 22
        d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], outline=(0, 200, 0), width=3)
        if name.endswith(far or "?"):
            d.text((q[0] - 10, q[1] - 44), "FAR", fill=(255, 80, 80), font=s)
mouth = at("mouth")
if mouth:
    d.ellipse([mouth[0] - 12, mouth[1] - 12, mouth[0] + 12, mouth[1] + 12], outline=(0, 140, 255), width=3)
    if nose:
        dx = -90 if nose == "picture left" else 90
        d.line([mouth[0], mouth[1], mouth[0] + dx, mouth[1]], fill=(255, 220, 0), width=3)
        d.polygon([(mouth[0] + dx, mouth[1]), (mouth[0] + dx - (18 if dx > 0 else -18), mouth[1] - 8),
                   (mouth[0] + dx - (18 if dx > 0 else -18), mouth[1] + 8)], fill=(255, 220, 0))

head = 290
out = Image.new("RGB", (im.width, head + im.height + 2400), (255, 255, 255))
d2 = ImageDraw.Draw(out)
fi = pose.get("finders") or {}
kind = fi.get("kind", "not decided")
lines = [
    ("STEP 2a  -  photo or illustration, then the three finders", f, (0, 0, 0)),
    ("the picture is: %s" % kind, f, (0, 110, 0) if kind == "illustration" else (150, 60, 0)),
    ("read from: edge sharpness %.0f (drawing 1,257-3,958, photo 550-666), colour %.1f (drawing 33-45, photo 21-23)"
     % (fi.get("edge", 0.0), fi.get("sat", 0.0)), s, (60, 60, 60)),
    ("queued for the face: %s" % fi.get("face", "-"), s, (30, 30, 30)),
    ("queued for the body: %s" % fi.get("body", "-"), s, (30, 30, 30)),
    ("queued for the hands: %s" % fi.get("hands", "-"), s, (30, 30, 30)),
    ("face read: %s, the far eye %s, the nose points %s"
     % (pose.get("face", "not found"), far or "cannot be read", nose or "cannot be read"), s, (30, 30, 30)),
    ("hair over the face: %s skin, so %s" % (notice.get("hair over face", {}).get("why") or "not read",
                                             notice.get("hair over face", {}).get("state", "not read")), s, (30, 30, 30)),
    ("mouth: %s" % notice.get("mouth", {}).get("state", "not read"), s, (30, 30, 30)),
]
for i, (text, font, colour) in enumerate(lines):
    d2.text((12, 10 + i * 26), text, fill=colour, font=font)
out.paste(im, (0, head))
out = out.crop((0, 0, out.width, head + im.height))
p = os.path.join(OUT, "step02a_face.jpg")
out.save(p, quality=92)
print(p)
