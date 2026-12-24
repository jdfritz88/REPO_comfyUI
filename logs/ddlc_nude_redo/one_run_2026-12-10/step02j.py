import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map")
import nodes as pm  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carry  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()

data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])

rec = json.load(open(os.path.join(OUT, "scan_record.json"), encoding="utf-8"))
items = rec.get("accessories") or []

z = 2
im = ImageEnhance.Brightness(bg.resize((int(bg.width * z), int(bg.height * z)), Image.LANCZOS)).enhance(0.6)
CARRY, CMARKS = carry.earlier("2j")       # what 2i handed on: its lines and its marks
d = carry.Recorder(ImageDraw.Draw(im), z, "2j", CMARKS)
s = ImageFont.truetype("arial.ttf", 14)
f = ImageFont.truetype("arial.ttf", 18)
b = ImageFont.truetype("arial.ttf", 21)

head = rec.get("face", {}).get("head") if isinstance(rec.get("face"), dict) else None
zones = pm._place_patches(head) if head else {}

for n, it in enumerate(items, 1):
    colour = (0, 160, 0) if it["state"] == "seen" else ((200, 40, 40) if it["state"] == "not seen" else (150, 110, 40))
    if it.get("place"):
        px, py = it["place"][0] * z, it["place"][1] * z
        d.ellipse([px - 20, py - 20, px + 20, py + 20], outline=colour, width=3)
        d.text((px + 24, py - 8), "%d %s" % (n, it["name"]), fill=colour, font=s)
if zones:
    for k in ("top", "left", "right", "throat"):
        zz = zones[k]
        d.rectangle([zz[0] * z, zz[1] * z, zz[2] * z, zz[3] * z], outline=(90, 140, 255), width=2)

head_h = 100
panel = 700
out = Image.new("RGB", (im.width + panel, head_h + im.height + 1200), (255, 255, 255))
dd = ImageDraw.Draw(out)
dd.text((12, 10), "STEP 2j  -  accessory places for %s" % pm.GIRL, fill=(0, 0, 0), font=b)
dd.text((12, 44), "Read from the record's accessory answers, one per C12 item. Blue boxes are the place patches.",
        fill=(60, 60, 60), font=f)
out.paste(im, (0, head_h))

x = im.width + 16
maxw = panel - 32
y = head_h + 10
y = carry.print_carried(dd, x, y, CARRY, f, s, maxw) + 6
for n, it in enumerate(items, 1):
    colour = (0, 120, 0) if it["state"] == "seen" else ((180, 0, 0) if it["state"] == "not seen" else (120, 90, 30))
    dd.text((x, y), "%d %s" % (n, it["name"]), fill=(0, 0, 0), font=f)
    y += 22
    where = ("at (%d, %d)" % (round(it["place"][0]), round(it["place"][1]))) if it.get("place") else "(no place)"
    line, yy = "", y
    for word in ("%s - %s %s" % (it["state"], it["how"], where)).split():
        trial = (line + " " + word).strip()
        if dd.textlength(trial, font=s) <= maxw or not line:
            line = trial
        else:
            dd.text((x, yy), line, fill=colour, font=s)
            yy += 18
            line = word
    dd.text((x, yy), line, fill=colour, font=s)
    y = yy + 26
    for chunk in [it["clause"][i:i + 80] for i in range(0, len(it["clause"]), 80)]:
        dd.text((x, y), chunk, fill=(90, 90, 90), font=s)
        y += 18
    y += 10

p = os.path.join(OUT, "step02j_accessory_locations.jpg")
out.crop((0, 0, out.width, max(head_h + im.height, y + 20))).save(p, quality=93)
carry.write("2j", ["%s: %s %s" % (it["name"], it["state"],
                                   ("at (%d, %d)" % (round(it["place"][0]), round(it["place"][1])))
                                   if it.get("place") else "") for it in items], d.marks)
print(p)
for it in items:
    print(it["name"], it["state"], it.get("place"), it["how"])
