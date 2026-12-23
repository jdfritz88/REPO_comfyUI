import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map")
import nodes as pm  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carry  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()
REC_PATH = os.path.join(OUT, "scan_record.json")
CARRY, CMARKS = carry.earlier("2k")       # what 2j handed on: every line and mark from 2b to 2j

data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])
rgb = np.asarray(bg)
alpha = np.asarray(src.split()[3]).astype(np.float32)

# 1. read first: everything 2b to 2h already answered
old = json.load(open(REC_PATH, encoding="utf-8"))
carried = dict(old.get("items") or {})
history = old.get("say") or []
accessories = old.get("accessories") or []      # 2h's answers; 2i only borrows them

# 2. only the parts no earlier stage covers are scanned here
NEW_ONLY = ("far ear", "far breast", "mouth", "hair over face", "chin down / up", "crop", "mound",
            "sitting", "lying", "accessory, dark clip", "accessory, light", "accessory, red")

rec = pm.scan_for(rgb, alpha)
for _k in ("crotch", "crotch_x", "crotch_y", "crotch_state"):   # 2g's working, the scan cannot know it
    rec["pose"][_k] = (old.get("pose") or {}).get(_k)
fresh = rec["items"]
adopted = False
if not accessories:                      # the record has none at all: take the scan's own answers once and write those
    accessories = rec.get("accessories") or []
    adopted = True

final = {}
deleted = []
for name, info in carried.items():
    final[name] = dict(info)                 # the whole answer: any data it carries (a drop's joints) stays with it
    final[name]["state"] = info.get("state", "not read")
    final[name]["why"] = info.get("why", "")
    f = fresh.get(name)
    if f and f.get("state") and f["state"] != final[name]["state"]:
        deleted.append({"item": name, "carried": final[name]["state"], "fresh": f["state"],
                        "why": f.get("why", "")})
for name in NEW_ONLY:
    if name in fresh:
        final[name] = fresh[name]
for name, info in fresh.items():
    if name not in final and name not in carried:
        final[name] = info

rec["items"] = final
history = [s for s in history if s["stage"] != "2k"]
rec["say"] = history
rec["accessories"] = accessories          # whatever was loaded wins: 2h's own answers, or the scan's only when there were none
rec["deleted"] = deleted
json.dump(rec, open(REC_PATH, "w", encoding="utf-8"), default=str)
print("record merged, carried kept")

STAGE = {}


def stage_of(name):
    low = name.lower()
    if "shoulder" in low or "elbow" in low or "wrist" in low or "hand" in low:
        return "2e arms"
    if low in ("far eye", "far ear", "mouth", "hair over face"):
        return "2b face"
    if low == "mound":
        return "4b mound"
    if low == "crotch":
        return "2g crotch"
    if "hip" in low or "thigh" in low:
        return "2f hips"
    if low in ("crop", "far breast"):
        return "2d body"
    if low.startswith("accessory"):
        return "2h accessories"
    return "posture"


order = ("2b face", "2d body", "2e arms", "2f hips", "2g crotch", "2h accessories", "2i clip places", "2j hair", "4c mound", "posture")
grouped = {}

SKIP = ("state", "name")


def show(v):
    if isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
        return "(%d, %d)" % (round(v[0]), round(v[1]))
    return v


def add_row(stage, name, state, item):
    """Every field the item holds is written out, so a field a later stage adds appears here by itself."""
    fields = ["%s: %s" % (k, show(v)) for k, v in item.items() if k not in SKIP and v]
    grouped.setdefault(stage, []).append((name, state, fields))


for name, info in final.items():
    add_row(stage_of(name), name, info.get("state", "not read"), info)
for it in accessories:
    add_row("2h clip places", it["name"], it["state"], it)

counts = {}
for stage in order:
    for _n, st, _w in grouped.get(stage, []):
        counts[st] = counts.get(st, 0) + 1

z = 2
im = ImageEnhance.Brightness(bg.resize((int(bg.width * z), int(bg.height * z)), Image.LANCZOS)).enhance(0.6)
f = ImageFont.truetype("arial.ttf", 19)
s = ImageFont.truetype("arial.ttf", 17)
b = ImageFont.truetype("arial.ttf", 23)

head_h = 150
panel = 1000
out = Image.new("RGB", (im.width + panel, head_h + im.height + 2600), (255, 255, 255))
d = ImageDraw.Draw(out)
d.text((12, 10), "STEP 2k  -  the assembled scan", fill=(0, 0, 0), font=b)
d.text((12, 44), "Everything 2b to 2j answered is carried in as it stands. Only the parts no earlier stage covers are scanned here.",
       fill=(60, 60, 60), font=f)
d.text((12, 70), "A fresh answer that disagrees with a carried one is deleted; the carried one stands.",
       fill=(60, 60, 60), font=f)
d.text((12, 100), "seen %d   |   not seen %d   |   not read %d   |   deleted answers %d"
       % (counts.get("seen", 0), counts.get("not seen", 0), counts.get("not read", 0), len(deleted)),
       fill=(0, 0, 0), font=f)
fi = rec.get("finders") or {}
d.text((12, 126), "picture: %s   |   2a queued - face: %s   body: %s   hands: %s"
       % (rec.get("kind", "not decided"), fi.get("face", "-"), fi.get("body", "-"), fi.get("hands", "-")),
       fill=(60, 60, 60), font=s)
md = carry.Recorder(ImageDraw.Draw(im), z, "2k", CMARKS)   # every mark from 2b to 2i, drawn on her first
out.paste(im, (0, head_h))

x0 = im.width + 16
cols = max(3, (len(order) + 2) // 3)      # the rows may need a fourth column now the hair has joined them
colw = (panel - 44) // cols
ends = [head_h + 8] * cols
for n, stage in enumerate(order):
    rows = grouped.get(stage, [])
    if not rows:
        continue
    ci = n // 3
    cx = x0 + colw * ci
    y = ends[ci]
    d.text((cx, y), stage.upper(), fill=(0, 0, 0), font=f)
    y += 26
    for name, state, fields in sorted(rows):
        col = {"seen": (0, 120, 0), "not seen": (180, 0, 0)}.get(state, (120, 90, 30))
        d.text((cx, y), name, fill=(0, 0, 0), font=s)
        y += 19

        def wrap(txt, colour):
            global_y = [y]
            line = ""

            def put(word, first):
                if first:
                    d.text((cx, global_y[0]), word, fill=colour, font=s)
                    global_y[0] += 18
                    return
                trial = (line + " " + word).strip()
                if d.textlength(trial, font=s) <= colw - 12 or not line:
                    return trial
                d.text((cx, global_y[0]), line, fill=colour, font=s)
                global_y[0] += 18
                return word

            for word in txt.split():
                line = put(word, False)
            if line:
                d.text((cx, global_y[0]), line, fill=colour, font=s)
                global_y[0] += 18
            return global_y[0]

        y = wrap(state, col)
        for f_ in fields:
            y = wrap(f_, (120, 120, 120))
        y += 8
    y += 10
    ends[ci] = y

# the card must speak for every stage; this is checked, not remembered
COVER = []
COVER.append(("2a", bool(fi)))
for _st in ("2b", "2d", "2e", "2f", "2g", "2h", "2i", "2j"):    # each earlier step's own lines reached 2k
    COVER.append((_st, any(l.startswith(_st + " ") for l in CARRY)))
COVER.append(("2k", True))
missing = [k for k, ok in COVER if not ok]

y = max(ends) + 14
d.text((x0, y), "DELETED FRESH ANSWERS", fill=(0, 0, 0), font=f)
y += 30
if not deleted:
    d.text((x0, y), "none - every fresh answer agreed with the carried one", fill=(0, 120, 0), font=s)
    y += 24
for dl in deleted:
    line = "%s: kept %s, deleted %s" % (dl["item"], dl["carried"], dl["fresh"])
    d.text((x0, y), line, fill=(150, 60, 0), font=s)
    y += 22

y += 12
d.text((x0, y), "2K ITSELF: carried %d, scanned %d new, deleted %d"
       % (len(carried), len(NEW_ONLY), len(deleted)), fill=(0, 0, 0), font=s)
y += 24

y += 8
if missing:
    d.text((x0, y), "COVERAGE: MISSING %s" % ", ".join(missing), fill=(180, 0, 0), font=f)
else:
    d.text((x0, y), "COVERAGE: 2a to 2k all on this card", fill=(0, 120, 0), font=f)
y += 26

y += 10
y = carry.print_carried(d, x0, y, CARRY, f, s, panel - 32)

p = os.path.join(OUT, "step02k_assembled_scan.jpg")
out.crop((0, 0, out.width, max(head_h + im.height, y + 24))).save(p, quality=93)
carry.write("2k", carry.item_lines(final, [k for k in NEW_ONLY            # only what no earlier step wrote
                                            if not any(l[3:].startswith(k + " ") for l in CARRY)]) + ["its own: carried %d items, scanned %d new, deleted %d, coverage %s"
                   % (len(carried), len(NEW_ONLY), len(deleted),
                      "missing " + ",".join(missing) if missing else "2a-2k complete")], md.marks)
print(p, "carried", len(carried), "deleted", len(deleted), "coverage", missing or "2a-2k complete")
