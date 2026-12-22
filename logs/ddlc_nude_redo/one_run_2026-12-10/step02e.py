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
CARRY, CMARKS = carry.earlier("2e")       # what 2d handed on: its lines and its marks
d = carry.Recorder(ImageDraw.Draw(im), z, "2e", CMARKS)
s = ImageFont.truetype("arial.ttf", 13)
f = ImageFont.truetype("arial.ttf", 15)
b = ImageFont.truetype("arial.ttf", 21)

flat = np.asarray(bg)
q = pm._people(flat)
q = max(q, key=lambda p: p[:18, 2].sum())
sure = lambda i: q[i, 2] >= pm.SURE          # noqa: E731
LOW = 0.08                                   # a joint candidate: the finder's weak line, only on her and in reach

far_side = "picture right" if pose.get("nose_side") == "picture left" else "picture left"
sides = (("near", "picture left" if far_side == "picture right" else "picture right"), ("far", far_side))
joints = {"picture left": (5, 6, 7, range(91, 112)), "picture right": (2, 3, 4, range(112, 133))}
NUM = {"near shoulder": "1", "near elbow": "2", "near wrist": "3", "near hand": "4",
       "far shoulder": "5", "far elbow": "6", "far wrist": "7", "far hand": "8"}
states = {k: (notice.get(k) or {}).get("state", "not read") for k in NUM}


def on_body(x, y):
    xi, yi = int(x), int(y)
    return 0 <= yi < a.shape[0] and 0 <= xi < a.shape[1] and a[yi, xi] > 128


def col(state):
    return {"seen": (0, 160, 0), "not seen": (200, 40, 40)}.get(state, (150, 110, 40))


def ring(x, y, r, colour):
    d.ellipse([x - r, y - r, x + r, y + r], outline=colour, width=3)


def badge(x, y, text, colour):
    d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=colour, outline=(255, 255, 255), width=2)
    box = d.textbbox((0, 0), text, font=s)
    d.text((x - (box[2] - box[0]) / 2, y - (box[3] - box[1]) / 2 - 1), text, fill=(255, 255, 255), font=s)


marked = {}                                  # every joint that has a place to show
for tag, side in sides:
    sh, el, wr, hd = joints[side]
    away = tag == "far"
    shoulder = q[sh, :2] if sure(sh) else None

    # what the finder offers for these three, on her and at the weak line
    offers = {}
    for name, i in (("elbow", el), ("wrist", wr)):
        p = q[i, :2]
        offers[name] = p if (i < len(q) and q[i, 2] >= LOW and on_body(*p)) else None
    hands = [q[i, :2] for i in hd if i < len(q) and q[i, 2] >= LOW and on_body(q[i, 0], q[i, 1])]

    # one arm's reach, measured on what the finder offers for this arm
    reach = 0.20 * (bottom - top)
    if shoulder is not None:
        far_pt = max([float(np.hypot(*(p - shoulder))) for p in
                      [v for v in offers.values() if v is not None] + hands], default=0.0)
        reach = max(reach, 1.3 * far_pt)
        d.ellipse([shoulder[0] * z - reach * z, shoulder[1] * z - reach * z,
                   shoulder[0] * z + reach * z, shoulder[1] * z + reach * z],
                  outline=(120, 120, 255), width=2)
        d.text((shoulder[0] * z - 118, shoulder[1] * z - 22), "one arm's reach", fill=(90, 90, 220), font=s)
        if away:
            pass
    # a candidate past the reach is not a joint of this arm
    for name in ("elbow", "wrist"):
        p = offers[name]
        if p is not None and reach and float(np.hypot(*(p - shoulder))) > reach + 6:
            offers[name] = None

    # a hand is where several of its points gather
    groups = []
    for p in hands:
        for g in groups:
            if np.hypot(*(p - np.mean(g, 0))) < 45:
                g.append(p)
                break
        else:
            groups.append([p])
    groups = [g for g in groups if len(g) >= 2]
    groups.sort(key=lambda g: -len(g))
    hand = np.mean(groups[0], 0) if groups else None

    marked["%s shoulder" % tag] = shoulder
    marked["%s elbow" % tag] = offers["elbow"]
    marked["%s wrist" % tag] = offers["wrist"]
    marked["%s hand" % tag] = hand
    marked["%s groups" % tag] = groups

    places = {"shoulder": shoulder, "elbow": offers["elbow"], "wrist": offers["wrist"], "hand": hand}
    for name, p in places.items():
        if p is None:
            continue
        colour = col(states["%s %s" % (tag, name)])
        ring(p[0] * z, p[1] * z, 22 if name == "hand" else 18, colour)
        bx = p[0] * z + (-150 if side == "picture left" else 150)
        by = p[1] * z - 40
        d.line([p[0] * z + (-22 if side == "picture left" else 22), p[1] * z - 6, bx, by], fill=colour, width=2)
        badge(bx, by, NUM["%s %s" % (tag, name)], colour)

# the card
head = 100
tile = 220
sheet_w = im.width + 470
out = Image.new("RGB", (sheet_w, head + im.height + 2 * (tile + 26) + 40), (255, 255, 255))
dd = ImageDraw.Draw(out)
dd.text((12, 10), "STEP 2e  -  her two arms, joint by joint, where they lie", fill=(0, 0, 0), font=b)
dd.text((12, 40), "Only the arms. Nothing of the arm is assumed: her outline and one arm's reach bound every joint,",
        fill=(60, 60, 60), font=f)
dd.text((12, 62), "and each joint with a place is cut out 4x and looked at there. A ring is a candidate, not a reading.",
        fill=(60, 60, 60), font=f)

out.paste(im, (0, head))

# windows, in joint order, 4 across
order = []
for tag in ("near", "far"):
    for name in ("shoulder", "elbow", "wrist", "hand"):
        p = marked.get("%s %s" % (tag, name))
        if p is not None:
            order.append((tag, name, p))

y0 = head + im.height + 30
for i, (tag, name, p) in enumerate(order):
    colm = i % 4
    rown = i // 4
    hw = 28
    cx, cy = int(p[0]), int(p[1]) + (26 if name == "hand" else 0)
    box = (max(0, cx - hw), max(0, cy - hw), min(bg.width, cx + hw), min(bg.height, cy + hw))
    crop = bg.crop(box)
    E = 4
    crop = crop.resize((crop.width * E, crop.height * E), Image.LANCZOS)
    cd = ImageDraw.Draw(crop)
    if name == "hand":
        for g in marked["%s groups" % tag]:
            for pt in g:
                cd.ellipse([(pt[0] - box[0]) * E - 4, (pt[1] - box[1]) * E - 4,
                            (pt[0] - box[0]) * E + 4, (pt[1] - box[1]) * E + 4], fill=(30, 90, 220))
    tx = 12 + colm * (tile + 6)
    ty = y0 + rown * (tile + 26) + 18
    out.paste(crop, (tx, ty))
    dd.text((tx, ty - 17), "%s %s - %s" % (NUM["%s %s" % (tag, name)], name, states["%s %s" % (tag, name)]),
            fill=col(states["%s %s" % (tag, name)]), font=s)

x = im.width + 16
y = head + 6


def section(title, rows_):
    global y
    dd.text((x, y), title, fill=(0, 0, 0), font=f)
    y += 24
    for num, name, state, what in rows_:
        dd.text((x, y), "%s  %s" % (num, name), fill=(0, 0, 0), font=f)
        c = {"seen": (0, 120, 0), "not seen": (180, 0, 0)}.get(state, (120, 90, 30))
        dd.text((x, y + 16), state + " - " + what, fill=c, font=s)
        y += 34
    y += 8


y = carry.print_carried(dd, x, y, CARRY, f, s, sheet_w - x - 16) + 2
dd.text((x, y), "WHAT THE FINDER LOOKED FOR", fill=(0, 0, 0), font=f)
y += 26
section("near arm", [
    ("1", "near shoulder", states["near shoulder"], "the joint at the top of the near arm; its reach is drawn from here"),
    ("2", "near elbow", states["near elbow"], "the bend of the near arm"),
    ("3", "near wrist", states["near wrist"], "the end of the near forearm"),
    ("4", "near hand", states["near hand"], "her near hand, where its points gather"),
])
section("far arm", [
    ("5", "far shoulder", states["far shoulder"], "the shoulder on the turned-away side"),
    ("6", "far elbow", states["far elbow"], "hidden with the far arm"),
    ("7", "far wrist", states["far wrist"], "hidden with the far arm"),
    ("8", "far hand", states["far hand"], "hidden, unless it crosses into view"),
])
dd.text((x, y), "OFF THE MAP - every far-arm part that is not seen is dropped here", fill=(0, 0, 0), font=f)
y += 24
for num in ("far shoulder", "far elbow", "far wrist", "far hand"):
    for part in carry.wrap(dd, "%s comes off the map - joint %s" % (
            num, ", ".join(str(j) for j in (notice.get("drop, " + num) or {}).get("joints") or []) or "none: a hand "
            "has no dot of its own"), s, sheet_w - x - 16):
        dd.text((x, y), part, fill=(150, 40, 40), font=s)
        y += 18
y += 10
dd.text((x, y), "HOW EACH ANSWER WAS GOT", fill=(0, 0, 0), font=f)
y += 24
for tag in ("near", "far"):
    n = sum(1 for name in ("elbow", "wrist") if marked["%s %s" % (tag, name)] is not None)
    h = len(marked["%s groups" % tag])
    dd.text((x, y), "%s arm: %d of 2 joints on her, in reach; %d hand place%s -> states as listed"
            % (tag, n, h, "" if h == 1 else "s"), fill=(60, 60, 60), font=s)
    y += 18
y += 8
dd.text((x, y), "WHAT IT MEANS", fill=(0, 0, 0), font=f)
y += 24
for a_, c_ in (
        ("reach", "no joint of hers can lie past the blue circle"),
        ("weak points", "they are candidates only, and are said so"),
        ("far side", "stamped not seen by the turn; only a hand may cross into view"),
        ("use", "the windows above, and the skeleton's arm line")):
    dd.text((x, y), a_ + ": " + c_, fill=(0, 0, 0), font=s)
    y += 20

out = out.crop((0, 0, out.width, out.height))
carry.write("2e", [k + " " + (notice.get(k) or {}).get("state", "not read")
                   for k in sorted(NUM, key=lambda s: NUM[s])]
            + carry.item_lines(notice, ("drop, far shoulder", "drop, far elbow", "drop, far wrist", "drop, far hand")),
            d.marks)
p = os.path.join(OUT, "step02e_arms.jpg")
out.save(p, quality=93)
print(p)
