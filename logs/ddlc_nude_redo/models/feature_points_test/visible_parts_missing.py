import os
import json
import numpy as np
import torch
from PIL import Image
from feature_points_test import HERE
import feature_points_test as fp

S = fp.sansclothes_module(cpu=True)
name = "yuri__menu_art_y"
frm = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["picture"]
fall = Image.open(frm).convert("RGBA")
out = os.path.join(HERE, "visible_parts_check")
for k in ("k19", "k30"):
    to = os.path.join(HERE, "keep", "%s.%s.to.png" % (name, k))
    item = {"rel": os.path.basename(frm), "woman": "yuri", "source": os.path.dirname(frm), "dest": out,
            "words_only": True}
    pic = torch.from_numpy(np.asarray(Image.open(to).convert("RGB")).astype(np.float32) / 255.0)[None]
    keep = S.SIDE_HAIR_CHECK
    S.SIDE_HAIR_CHECK = set()
    try:
        with torch.inference_mode():
            S.FreedomSpringSave()._words_only(item, pic, fall)
    finally:
        S.SIDE_HAIR_CHECK = keep
    p = os.path.join(out, os.path.basename(frm)[:-4] + ".checks.txt")
    print("---", k, "---")
    for ln in open(p, encoding="utf-8").read().splitlines():
        if ln.startswith(("SCAN", "3.", "4.", "5.", "6.")):
            print(" ", ln[:150])
