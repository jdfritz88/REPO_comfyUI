import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "..", "..", "..", "custom_nodes", "freedom_pose_map"))
import keep_test as kt  # noqa: E402
import nodes as pm  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carry  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()
kt.setup_size(NAME)
kt.map_pose(NAME)
pose = kt.POSE["pose"]
notice = kt.POSE["notice"]
data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])
a = np.asarray(src.split()[3])
rows = np.nonzero((a > 128).any(1))[0]
top, bottom = int(rows.min()), int(rows.max())
z = 2
im = bg.resize((int(bg.width * z), int(bg.height * z)), Image.LANCZOS)
im = ImageEnhance.Brightness(im).enhance(0.60)
CARRY, CMARKS = carry.earlier("2d")       # what 2b handed on: its lines and its marks
d = carry.Recorder(ImageDraw.Draw(im), z, "2d", CMARKS)
s = ImageFont.truetype("arial.ttf", 13)
f = ImageFont.truetype("arial.ttf", 15)
b = ImageFont.truetype("arial.ttf", 21)

flat = np.asarray(bg)
q = pm._people(flat)
q = max(q, key=lambda p: p[:18, 2].sum())
sure = lambda i: q[i, 2] >= pm.SURE          # noqa: E731


def edge(y, side):
    row = np.nonzero(a[y] > 128)[0]
    if not len(row):
        return None
    return (float(row.min()) if side == "picture left" else float(row.max())) * z


def part_centre(name):
    qq = data["parts"].get(name)
    if not qq:
        return None
    bb = [qq["points"][k] for k in ("top", "bottom", "left", "right")]
    return (bb[2]["x"] + bb[3]["x"]) / 2 * z, (bb[0]["y"] + bb[1]["y"]) / 2 * z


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


def col(state):
    return {"seen": (0, 160, 0), "not seen": (200, 40, 40), "hidden": (150, 90, 200)}.get(
        state, (150, 110, 40))



NUM = {}
states = {}

# 1 waist, 2 hip edge, 3 legs, 4 planted foot
waist = pose.get("waist_bend_side")
hip = pose.get("hip_edge_side")
planted = pose.get("planted")
waist = pose.get("waist_bend_side")
hip = pose.get("hip_edge_side")
planted = pose.get("planted")
waist_y = int(pose.get("waist_y") or (top + 0.58 * (bottom - top)))
hip_y = int(pose.get("hip_y") or (top + 0.68 * (bottom - top)))
if waist:
    y = waist_y
    x = edge(y, waist)
    if x is not None:
        ring_badge(x, y * z, 26, x + (120 if waist == "picture left" else -120), y * z, "1", (0, 160, 0))
if hip:
    y = hip_y
    x = edge(y, hip)
    if x is not None:
        ring_badge(x, y * z, 30, x + (120 if hip == "picture left" else -120), y * z + 40, "2", (0, 160, 0))
y = int(top + 0.90 * (bottom - top))
for side in ("picture left", "picture right"):
    x = edge(y, side)
    if x is not None:
        ring_badge(x, y * z, 26, x + (-110 if side == "picture left" else 110), y * z, "3", (0, 160, 0))
if planted:
    y = int(bottom - 0.03 * (bottom - top))
    x = edge(y, planted)
    if x is not None:
        ring_badge(x, y * z, 24, x + (-110 if planted == "picture left" else 110), y * z, "4", (0, 120, 220))

head = 96
panel = 560
out = Image.new("RGB", (im.width + panel, head + im.height + 2000), (255, 255, 255))
dd = ImageDraw.Draw(out)
dd.text((12, 10), "STEP 2d  -  the body below the shoulders (waist, legs, feet), carrying every 2b answer above. Hips and thighs are 2f.", fill=(0, 0, 0), font=b)
dd.text((12, 38), "Waist and hip sit from %s. Her arms, both sides, are their own step, 2e."
        % pose.get("waist_hip_from", "her whole height"), fill=(60, 60, 60), font=f)
out.paste(im, (0, head))
x = im.width + 16
y = head + 6


def section(title, rows_):
    global y
    dd.text((x, y), title, fill=(0, 0, 0), font=f)
    y += 24
    for num, name, state, what in rows_:
        dd.text((x, y), "%s  %s" % (num, name), fill=(0, 0, 0), font=f)
        c = {"seen": (0, 120, 0), "not seen": (180, 0, 0), "hidden": (110, 60, 170)}.get(state, (120, 90, 30))
        dd.text((x, y + 16), state + " - " + what, fill=c, font=s)
        y += 34
    y += 8


y = carry.print_carried(dd, x, y, CARRY, f, s, panel - 32)
dd.text((x, y), "WHAT THE FINDER LOOKED FOR, PART BY PART", fill=(0, 0, 0), font=f)
y += 26
section("body", [
    ("1", "waist bend", waist or "not read", "the side her waist narrows on"),
    ("2", "hip edge", hip or "not read", "the side her hip and buttock edge widens on"),
    ("3", "legs", "both legs show" if str(pose.get("legs", "")).startswith("two") else "legs together or unseen",
     "both legs at the bottom band"),
    ("4", "planted foot", planted or "not read", "the foot carrying her; the other crosses behind"),
])
dd.text((x, y), "WHAT IT MEANS", fill=(0, 0, 0), font=f)
y += 24
for a_, c_ in (
        ("turn side", "the waist and hip agree" if waist and waist == hip else "waist and hip disagree - check"),
        ("far side", "turned away: its waist edge is the far side's, never a reading of the near one"),
        ("waist and hip", "from %s" % pose.get("waist_hip_from", "her whole height")),
        ("arms", "all four joints each side, read in step 2e"),
        ("use", "the skeleton's waist, hip and leg lines, and the words")):
    dd.text((x, y), a_ + ": " + c_, fill=(0, 0, 0), font=s)
    y += 20

out = out.crop((0, 0, out.width, max(head + im.height, y + 24)))
carry.write("2d", [
    "waist bend " + (waist or "not read"), "hip edge " + (hip or "not read"),
    "legs " + pose.get("legs", "not read"), "planted foot " + (planted or "not read")]
    + carry.item_lines(notice, ("crop", "far breast")), d.marks)
p = os.path.join(OUT, "step02d_body.jpg")
out.save(p, quality=93)
print(p)
