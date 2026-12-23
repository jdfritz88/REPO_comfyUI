import json
import os
import re
import sys

sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map")
import nodes as pm  # noqa: E402

from PIL import Image, ImageDraw, ImageFont

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
sys.path.insert(0, OUT)
import carry  # noqa: E402
CARRY, CMARKS = carry.earlier("3d")      # everything the step before handed on
RULEBOOK = r"F:\Apps\freedom_system\REPO_comfyUI\codex\Fashion_Nude_Rulebook.md"
NAME = "yuri__menu_art_y"

data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])

girl = NAME.split("__")[0].capitalize()
raw = open(RULEBOOK, encoding="cp1252", errors="replace").read()
m = re.search(r"C\d+\.\s*" + re.escape(girl) + r"\b(.*?)(?=\nC\d+\.|\nSummary:)", raw, re.S)
sec = m.group(1) if m else ""
specs = {}
for key in ("Concept height", "Canon build & physical details", "Breasts", "Official hair color",
            "Hairstyle", "Accessories", "Eyes"):
    km = re.search(r"-\s*" + re.escape(key) + r"[^:]*:\s*(.+?)(?=\n\s*-\s|\nC\d+\.|\Z)", sec, re.S)
    if km:
        specs[key] = " ".join(km.group(1).split())

rec = json.load(open(os.path.join(OUT, "scan_record.json"), encoding="utf-8"))
places = rec.get("accessories") or []
BONES = len([m for m in CMARKS if m.get("stage") == "3b"])   # 3b's own bones, carried as marks
NOSHOW = pm.noshows(rec["items"])        # every part tagged as not showing, acknowledged here (B20)
DROPPED = pm.drops(rec["items"])         # the joints 2b and 2e took off the map, each with its place
WHERE = {"left": "her picture-left temple", "right": "her picture-right temple",
         "top": "the top of her head", "throat": "her throat", "back": "the base of her ponytail"}

accessory = []
for p in places:
    where = WHERE.get(p.get("where", ""), "its place")
    if p["state"] == "seen":
        accessory.append("The %s shows at %s." % (p.get("name", "accessory"), where))
    else:
        accessory.append("The %s is not seen; %s shows bare." % (p.get("name", "accessory"), where))

TAG_CLAUSE = {k: " - %s here" % rec["items"][k]["state"] for k in ("far breast", "far eye") if k in rec["items"]}

sentences = [
    "She is %s." % specs.get("Concept height", ""),
    "Her build is %s" % specs.get("Canon build & physical details", "").rstrip(".") + ".",
    "Her breasts are %s%s." % (specs.get("Breasts", ""),
                                TAG_CLAUSE.get("far breast", "")),
    "Her skin is very pale, the same tone as her face in picture 1.",
    "Her eyes are %s, the same colour as in picture 1%s." % (specs.get("Eyes", "").lower(),
                                                           TAG_CLAUSE.get("far eye", "")),
    "Her hair is %s, the same colour as in picture 1." % specs.get("Official hair color", "").lower(),
    "She wears %s: %s" % (specs.get("Accessories", ""), " ".join(accessory)),
]

z = 1
im = bg.resize((bg.width, bg.height), Image.LANCZOS)
head = 120
panel = 980
out = Image.new("RGB", (im.width + panel, head + im.height + 3000), (255, 255, 255))
d = ImageDraw.Draw(out)
f = ImageFont.truetype("arial.ttf", 19)
s = ImageFont.truetype("arial.ttf", 21)
b = ImageFont.truetype("arial.ttf", 23)

d.text((12, 10), "STEP 3d  -  her specs", fill=(0, 0, 0), font=b)
d.text((12, 44), "Named from C12. The accessory is placed by 2h, and only where 2h says it is seen.",
       fill=(60, 60, 60), font=f)
d.text((12, 72), "Read from the record and the 2h places. No measurement here.", fill=(60, 60, 60), font=f)
out.paste(im, (0, head))
carry.draw_marks(ImageDraw.Draw(out), CMARKS, z, 0, head)   # every mark before this step

x = im.width + 16
maxw = panel - 32
y = head + 10
for txt in sentences:
    line, yy = "", y
    for word in txt.split():
        trial = (line + " " + word).strip()
        if d.textlength(trial, font=s) <= maxw or not line:
            line = trial
        else:
            d.text((x, yy), line, fill=(0, 0, 0), font=s)
            yy += 27
            line = word
    d.text((x, yy), line, fill=(0, 0, 0), font=s)
    y = yy + 38

y += 10
d.text((x, y), "2h answered, per clip", fill=(0, 0, 0), font=f)
y += 30
for p in places:
    colour = (0, 120, 0) if p["state"] == "seen" else (180, 0, 0)
    place = p.get("place")
    where = " at (%d, %d)" % (round(place[0]), round(place[1])) if place else " (no place)"
    d.text((x, y), "%s - %s%s" % (p.get("name", "accessory"), p["state"], where), fill=colour, font=f)
    y += 26

y += 14
d.text((x, y), "MEASURE NOTE", fill=(0, 0, 0), font=f)
y += 28
note = "Skin is stated in colour words only, pointing at picture 1 for reference."
line = ""
for word in note.split():
    trial = (line + " " + word).strip()
    if d.textlength(trial, font=s) <= maxw or not line:
        line = trial
    else:
        d.text((x, y), line, fill=(60, 60, 60), font=s)
        y += 24
        line = word
d.text((x, y), line, fill=(60, 60, 60), font=s)
y += 24

y += 16
y = carry.print_skeleton_note(d, x, y, BONES, f, s, maxw)
y = carry.print_noshows(d, x, y, NOSHOW, f, s, maxw) + 6
y = carry.print_dropped(d, x, y, ["acknowledged off the map: %s - %s" % (p, pl) for p, pl in DROPPED], f, s, maxw)
y = carry.print_carried(d, x, y, CARRY, f, s, maxw)

out = out.crop((0, 0, out.width, max(head + im.height, y + 24)))
p = os.path.join(OUT, "step03d_specs.jpg")
out.save(p, quality=92)
open(os.path.join(OUT, "step03d_specs.txt"), "w", encoding="utf-8").write("\n".join(sentences))
carry.write("3d", ["%d spec lines read from C12, %d clip places taken from 2h" % (len(sentences), len(places))]
            + ["acknowledged, no spec forced: " + ln for ln in NOSHOW]
            + ["acknowledged, dropped and compensated: %s - %s" % (p, pl) for p, pl in DROPPED]
            + ["skeleton acknowledged from 3b: %d bones drawn in 3b's own places, unchanged, no rescan" % BONES], [])
print(p)
for s_ in sentences:
    print("-", s_)
