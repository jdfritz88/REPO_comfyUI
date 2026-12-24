import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map")
import keep_test as kt  # noqa: E402
import nodes as pm  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
sys.path.insert(0, OUT)
import carry  # noqa: E402
CARRY, CMARKS = carry.earlier("3b")      # everything 2l handed on: every line and mark from 2b to 2l
RULEBOOK = r"F:\Apps\freedom_system\REPO_comfyUI\codex\Fashion_Nude_Rulebook.md"
NAME = "yuri__menu_art_y"

data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])
kt.setup_size(NAME)
REC_PATH = os.path.join(OUT, "scan_record.json")
if os.path.exists(REC_PATH):
    rec = json.load(open(REC_PATH, encoding="utf-8"))
    pose, items = rec["pose"], rec["items"]
    q = np.asarray(rec["q"], np.float32)
    sure = lambda i: q[i, 2] >= pm.SURE          # noqa: E731
    HIDE = pm.dropped_joints(items)               # off the map: what 2b and 2f dropped, received here, never worked out
    pose["_hide"] = HIDE
    DROP_LINES = []
    for part, place in pm.drops(items):           # one line per dropped part, with its joints, so the drop travels
        j = (items.get("drop, " + part) or {}).get("joints") or []
        DROP_LINES.append("%s off the map - %s%s" % (part, place, " - joints " + ", ".join(str(x) for x in j)
                                                     if j else " - no dot of its own"))
    words = pm.words(pose, items)                # the words from the same saved record
    BONES = []                                    # the drawer hands back what it draws, in the picture's own pixels
    skel_img = pm.record_skeleton(rec, os.path.join(HERE, NAME + ".points.json"), kt.SIZEW, kt.SIZEH, bones=BONES)
    kt.POSE["skeleton"] = skel_img
    SOURCE = "the saved stage 2 record (read at 2b to 2k)"
else:
    kt.map_pose(NAME)
    pose = kt.POSE["pose"]
    items = kt.POSE["notice"]
    words = kt.POSE["words"]
    HIDE = pm.dropped_joints(items)
    DROP_LINES = []
    SOURCE = "a fresh scan (no saved record)"

KIND = (rec.get("kind") if os.path.exists(REC_PATH) else pose.get("kind")) or "illustration"
CLAUSES = pm.pose_clauses(pose, items)     # head, shoulders, hips, feet - from their own answers
NOSHOW = pm.noshows(items if "items" in dir() else {})    # every part tagged as not showing, no exceptions (B20)



girl = NAME.split("__")[0].capitalize()
text = open(RULEBOOK, encoding="cp1252", errors="replace").read()
m = re.search(r"C\d+\.\s*" + re.escape(girl) + r"\b(.*?)(?=\nC\d+\.|\nSummary:)", text, re.S)
section = m.group(1) if m else ""
specs = []
for key in ("Concept height", "Canon build & physical details", "Breasts", "Official hair color",
            "Hairstyle", "Accessories", "Eyes"):
    km = re.search(r"-\s*" + re.escape(key) + r"[^:]*:\s*(.+?)(?=\n\s*-\s|\nC\d+\.|\Z)", section, re.S)
    if km:
        specs.append((key, " ".join(km.group(1).split())))

z = 2
im = bg.resize((bg.width * z, bg.height * z), Image.LANCZOS).convert("RGBA")
panel = 760
head = 120
out = Image.new("RGB", (im.width + panel, head + im.height), (255, 255, 255))
out.paste(im.convert("RGB"), (0, head))
d = ImageDraw.Draw(out)
f = ImageFont.truetype("arial.ttf", 19)
s = ImageFont.truetype("arial.ttf", 16)
b = ImageFont.truetype("arial.ttf", 23)

d.text((12, 10), "STEP 3b  -  the skeleton (then the words and the specs)", fill=(0, 0, 0), font=b)
d.text((12, 44), "Bones, words and specs from %s. No measurement here." % SOURCE, fill=(60, 60, 60), font=f)

sk = kt.POSE.get("skeleton")
if sk is not None:
    arr = sk.convert("RGB") if hasattr(sk, "convert") else Image.fromarray(np.asarray(sk)).convert("RGB")
    sk_im = arr.resize((im.width, im.height), Image.LANCZOS)
    base = im.convert("RGB").point(lambda v: int(v * 0.45))
    sk_np = np.asarray(sk_im).max(axis=2)
    b_np = np.asarray(base).copy()
    m = sk_np < 120
    b_np[m] = (255, 30, 30)
    over = Image.fromarray(b_np)
    out.paste(over, (0, head))
else:
    d.text((16, head + 16), "skeleton missing", fill=(180, 0, 0), font=f)

carry.draw_marks(ImageDraw.Draw(out), CMARKS, z, 0, head)     # every mark from 2b to 2l, drawn on her first

x = im.width + 16
maxw = panel - 34
y = head + 8
y = carry.print_clauses(d, x, y, CLAUSES, f, s, maxw)
y = carry.print_noshows(d, x, y, NOSHOW, f, s, maxw) + 6
y = carry.print_dropped(d, x, y, DROP_LINES, f, s, maxw)
y = carry.print_carried(d, x, y, CARRY, f, s, maxw) + 12


def wrap(txt, font, width):
    line, lines = "", []
    for word in txt.split():
        trial = (line + " " + word).strip()
        if d.textlength(trial, font=font) <= width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


d.text((x, y), "THE WORDS (her pose, both directions)", fill=(0, 0, 0), font=f)
y += 28
for line in wrap(words, s, maxw):
    d.text((x, y), line, fill=(0, 0, 0), font=s)
    y += 20

y += 16
d.text((x, y), "HER SPECS (from EACH WOMAN'S SPECS, rule C12)", fill=(0, 0, 0), font=f)
y += 28
for key, val in specs:
    d.text((x, y), key, fill=(90, 90, 90), font=s)
    y += 18
    for line in wrap(val, s, maxw):
        d.text((x, y), line, fill=(0, 0, 0), font=s)
        y += 20
    y += 8

p = os.path.join(OUT, "step03b_skeleton_words_specs.jpg")
out = out.crop((0, 0, out.width, max(head + im.height, y + 24)))
out.save(p, quality=92)
open(os.path.join(OUT, "step03b_words.txt"), "w", encoding="utf-8").write(words)
BONES = globals().get("BONES") or []
carry.write("3b", ["skeleton drawn from the record by the %s drawer, %d spec lines read from C12, no measurement"
                  % ("drawing" if KIND == "illustration" else "photo", len(specs))] + ["clause: " + c for c in CLAUSES]
            + NOSHOW + ["dropped: " + ln for ln in DROP_LINES]
            + ["%d joints off the map, received from the drop answers 2b and 2f wrote, and %d compensations owed by 3c"
               % (len(HIDE), len(DROP_LINES)),
               "%d bones kept as marks, so every later card draws the same skeleton" % len(BONES)],
            [dict(b, stage="3b") for b in BONES])        # the skeleton travels as marks: no later step rescans her
print(p)
print("carried", len(CARRY), "lines and", len(CMARKS), "marks | words chars", len(words), "| spec keys", len(specs))
