import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map")
import nodes as pm  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
sys.path.insert(0, OUT)
import carry  # noqa: E402
CARRY, CMARKS = carry.earlier("3c")      # everything the step before handed on
NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()

data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])

rec = json.load(open(os.path.join(OUT, "scan_record.json"), encoding="utf-8"))
pose, items = rec["pose"], rec["items"]
words = pm.words(pose, items)
# the paint is handed her own picture, so the words open on it and say her hair is that picture's hair
words = ("Her hair is exactly as in image 1: the same colour, the same length, the same way it falls, strand for "
         "strand. " + words)
BONES = len([m for m in CMARKS if m.get("stage") == "3b"])   # 3b's own bones, carried as marks
CLAUSES = pm.pose_clauses(pose, items)     # head, shoulders, hips, feet - from their own answers
NOSHOW = pm.noshows(items)               # every part tagged as not showing, no exceptions (B20)
COMP = pm.compensations(pose, items)     # one sentence per dropped joint, built from the drop answer it received

z = 1
im = bg.resize((bg.width * z, bg.height * z), Image.LANCZOS)
im = ImageEnhance.Brightness(im).enhance(0.60)

head = 120
panel = 1000
out = Image.new("RGB", (im.width + panel, head + im.height + 3000), (255, 255, 255))
d = ImageDraw.Draw(out)
f = ImageFont.truetype("arial.ttf", 19)
s = ImageFont.truetype("arial.ttf", 21)
b = ImageFont.truetype("arial.ttf", 23)

d.text((12, 10), "STEP 3c  -  the words", fill=(0, 0, 0), font=b)
d.text((12, 44), "Both directions from the saved stage 2 record: what must show, and what must stay hidden.",
       fill=(60, 60, 60), font=f)
d.text((12, 72), "%d characters, %d items of the scan feed it. No measurement here." % (len(words), len(items)),
       fill=(60, 60, 60), font=f)
out.paste(im, (0, head))
carry.draw_marks(ImageDraw.Draw(out), CMARKS, z, 0, head)   # every mark before this step

sentences = [x.strip() for x in words.split(". ") if x.strip()]
x = im.width + 16
maxw = panel - 32
y = head + 10
for i, sentence in enumerate(sentences, 1):
    txt = sentence if sentence.endswith(".") else sentence + "."
    if d.textlength(txt, font=s) > maxw:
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
        y = yy + 36
    else:
        d.text((x, y), txt, fill=(0, 0, 0), font=s)
        y += 34

y += 18
y = carry.print_skeleton_note(d, x, y, BONES, f, s, maxw)
y = carry.print_clauses(d, x, y, CLAUSES, f, s, maxw)
y = carry.print_noshows(d, x, y, NOSHOW, f, s, maxw) + 8
y = carry.print_dropped(d, x, y, ["compensation: " + c for c in COMP], f, s, maxw)
y = carry.print_carried(d, x, y, CARRY, f, s, maxw)

out = out.crop((0, 0, out.width, max(head + im.height, y + 24)))
p = os.path.join(OUT, "step03c_words.jpg")
out.save(p, quality=92)
open(os.path.join(OUT, "step03c_words.txt"), "w", encoding="utf-8").write(words)
carry.write("3c", ["words: %d characters from %d items, %d sentences, both directions"
                   % (len(words), len(items), len(sentences))] + ["skeleton acknowledged from 3b: %d bones drawn in 3b's own places, unchanged, no rescan" % BONES]
            + ["clause: " + c for c in CLAUSES] + NOSHOW + ["compensation: " + c for c in COMP], [])
print(p)
print(len(sentences), "sentences")
