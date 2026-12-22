import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map")
import keep_test as kt  # noqa: E402
import nodes as pm  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carry  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()
kt.setup_size(NAME)
kt.map_pose(NAME)
face = kt.POSE["pose"]["face_points"]
pose = kt.POSE["pose"]
notice = kt.POSE["notice"]
data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])
W, H = bg.size

x0, y0, x1, y1, _s = face["head"]
m = 0.25 * max(x1 - x0, y1 - y0)
cx0, cy0 = int(max(0, x0 - m)), int(max(0, y0 - m))
cx1, cy1 = int(min(W, x1 + m)), int(min(H, y1 + m))
crop = bg.crop((cx0, cy0, cx1, cy1))
z = 3
big = crop.resize((crop.width * z, crop.height * z), Image.LANCZOS)

eyes = [tuple((v[0] - cx0) * z for v in face["eyes"]), tuple((v[1] - cy0) * z for v in face["eyes"])]
eyes = [((face["eyes"][i][0] - cx0) * z, (face["eyes"][i][1] - cy0) * z) for i in (0, 1)]
nose = ((face["nose"][0] - cx0) * z, (face["nose"][1] - cy0) * z)
mouth = ((face["mouth"][0] - cx0) * z, (face["mouth"][1] - cy0) * z)
d = ImageDraw.Draw(big)
for e in eyes:
    d.ellipse([e[0] - 20, e[1] - 20, e[0] + 20, e[1] + 20], outline=(0, 200, 0), width=4)
d.ellipse([nose[0] - 12, nose[1] - 12, nose[0] + 12, nose[1] + 12], outline=(0, 200, 0), width=4)
d.ellipse([mouth[0] - 16, mouth[1] - 16, mouth[0] + 16, mouth[1] + 16], outline=(0, 200, 0), width=4)

left = bg.copy()
MARKS = []
dl = carry.Recorder(ImageDraw.Draw(left), 1, "2b", marks=MARKS)
dl.rectangle([cx0, cy0, cx1, cy1], outline=(30, 80, 220), width=5)
tb = dl.textbbox((cx0 + 6, cy0 + 6), "CROP", font=ImageFont.truetype("arial.ttf", 28))
dl.rectangle([tb[0] - 4, tb[1] - 3, tb[2] + 4, tb[3] + 3], fill=(30, 80, 220))
dl.text((cx0 + 6, cy0 + 6), "CROP", fill=(255, 255, 255), font=ImageFont.truetype("arial.ttf", 28))

# the head's direction is decided here, from the face alone, and written down as this step's own answer
DIR = face.get("nose_side") or (("picture left" if face.get("far_eye") == "picture right" else "picture right")
                               if face.get("far_eye") else None)
DIR_STATE = "seen" if DIR else "not read"
DIR_WHY = ("her nose points to the %s, so her head is turned that way" % DIR) if DIR else "the face gives no nose side"
kt.POSE["pose"]["turn_side"] = DIR
REC = os.path.join(OUT, "scan_record.json")
_r = json.load(open(REC, encoding="utf-8"))
_r["items"].update(notice)                      # this step owns the scan, so the scan's answers go in with it
_r["items"]["turn side"] = {"state": DIR_STATE, "why": DIR_WHY}
_r["pose"] = pose                               # the fresh reading, facing included, replaces the old one
_r["pose"]["turn_side"] = DIR
_r["face"] = face
json.dump(_r, open(REC, "w", encoding="utf-8"), default=str)

right = bg.copy()
dr = carry.Recorder(ImageDraw.Draw(right), 1, "2b", marks=MARKS)
far = face["far_eye"]
for side, e in zip(("picture left", "picture right"), face["eyes"]):
    x, y = e
    col = (200, 40, 40) if side == far else (0, 160, 0)
    dr.ellipse([x - 16, y - 16, x + 16, y + 16], outline=col, width=4)
x, y = face["nose"]
dr.ellipse([x - 10, y - 10, x + 10, y + 10], outline=(0, 160, 0), width=4)
x, y = face["mouth"]
dr.ellipse([x - 13, y - 13, x + 13, y + 13], outline=(0, 160, 0), width=4)

head = 96
panel = 470
gap = 14
sh = Image.new("RGB", (left.width + big.width + right.width + gap * 2, head + max(left.height, big.height) + 300), (255, 255, 255))
dd = ImageDraw.Draw(sh)
f = ImageFont.truetype("arial.ttf", 16)
s = ImageFont.truetype("arial.ttf", 14)
b = ImageFont.truetype("arial.ttf", 22)
dd.text((14, 10), "STEP 2b  -  the face: crop, enlarge, read, put the points back", fill=(0, 0, 0), font=b)
dd.text((14, 40), "1. the crop rectangle on the FROM        2. the same crop, 3x bigger, with the finder's points"
                  "        3. the points put back on the FROM", fill=(70, 70, 70), font=f)
sh.paste(left, (0, head))
sh.paste(big, (left.width + gap, head + (left.height - big.height) // 2))
sh.paste(right, (left.width + big.width + gap * 2, head))
# the big crop is taller than the FROM? keep the canvas the tallest of the three
base_y = head + max(left.height, big.height) + 12
OWN_DROPS = pm.dropped_joints({"drop, far eye": notice.get("drop, far eye") or {},
                               "drop, far ear": notice.get("drop, far ear") or {}})
lines = [
    ("A crop is a window cut round her head.", "The finder gets that window alone, so her face fills its view and no longer shares the frame with her whole body."),
    ("The crop is enlarged 3x.", "Every pixel the finder sees becomes nine. The eyes, nose and mouth get room to be found; the drawing itself is unchanged."),
    ("The points are put back.", "Each point is divided by the same 3 and moved back by the crop's corner, so a point on her eye in the crop lands on her eye in the picture. Nothing is redrawn."),
    ("The head box comes from the anime head finder.", "It sees the head even when the face is turned away, so this step has a crop on a back view too."),
    ("Read here: far eye %s, nose %s at %.2g eye spacings, mouth %s." % (face["far_eye"], face["nose_side"], face["turn"], kt.POSE["notice"]["mouth"]["state"]), ""),
    ("The head's direction: %s - %s." % (DIR_STATE, DIR_WHY),
     "Decided here, from the face alone, and recorded as this step's answer: every step after this one carries it."),
    ("Off the map: %s." % (", ".join("joint %d" % j for j in OWN_DROPS) or "no dot of hers"),
     "The far eye and the far ear are dropped here as their own answers, with their place: the words carry that place "
     "and the paint is handed no dot or bone for them."),
    ("Changed 2026-12-10: the crop and the finder choice are step 2a's and 2b's own; code stamp aa8f9584e5.", ""),
]
y = base_y
for a, c in lines:
    dd.text((14, y), a, fill=(0, 0, 0), font=f)
    if c:
        dd.text((14, y + 20), c, fill=(90, 90, 90), font=s)
        y += 42
    else:
        y += 24
big.save(os.path.join(OUT, "_2b_crop.png"))
carry.write("2b", ["turn side " + DIR_STATE + " - " + DIR_WHY,
              "face " + pose.get("face", "not found"),
              "far eye " + str(far or "cannot be read"), "nose points " + str(nose or "cannot be read"),
              "mouth " + notice.get("mouth", {}).get("state", "not read")]
            + carry.item_lines(notice, ("far eye", "drop, far eye", "far ear", "drop, far ear", "chin down / up")), MARKS)
p = os.path.join(OUT, "step02b_face_crop.jpg")
sh.save(p, quality=92)
print(p)
