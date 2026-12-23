"""Visible-parts test (2026-12-09): the scan's own answer, on the FROM and on the three perfect TOs.

The scan (the mapper's notice stage, rule C0f-C0j) must say which parts a pose hides; the checks must print that
answer and pass a part that cannot show. No job, no repair.

    python visible_parts_test.py
"""
import json
import os

import numpy as np
import torch
from PIL import Image

import feature_points_test as fp
from feature_points_test import HERE

NAME = "yuri__menu_art_y"
S = fp.sansclothes_module(cpu=True)
MAP = S._mapper()


def scan(path):
    im = Image.open(path).convert("RGB")
    t = torch.from_numpy(np.asarray(im).astype(np.float32) / 255.0)[None]
    with torch.inference_mode():
        a = S._outline_of(t)[0].cpu().numpy() * 255.0
    pose, items = MAP.notice_for(np.asarray(im), a.astype(np.float32))
    away = {k: v for k, v in items.items() if v.get("state") != "seen"}
    return pose.get("facing"), away


def main():
    frm = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))["picture"]
    facing, away = scan(frm)
    print("FROM facing %s; not seen/not read: %s" % (facing, ", ".join(sorted(away)) or "none"))
    for i in (33, 34, 35):
        to = os.path.join(HERE, "keep", "%s.upto50d%02d.to.png" % (NAME, i))
        facing, away = scan(to)
        print("TO %02d facing %s; not seen/not read: %s" % (i, facing, ", ".join(sorted(away)) or "none"))
    # the checks on the three perfect TOs must print the same answer and pass the hidden parts
    fall = Image.open(frm).convert("RGBA")
    for i in (33, 34, 35):
        to = os.path.join(HERE, "keep", "%s.upto50d%02d.to.png" % (NAME, i))
        out = os.path.join(HERE, "visible_parts_check")
        os.makedirs(out, exist_ok=True)
        item = {"rel": os.path.basename(frm), "woman": "yuri", "source": os.path.dirname(frm), "dest": out,
                "words_only": True}
        keep_wig = S.SIDE_HAIR_CHECK
        S.SIDE_HAIR_CHECK = set()
        picture = torch.from_numpy(np.asarray(Image.open(to).convert("RGB")).astype(np.float32) / 255.0)[None]
        try:
            with torch.inference_mode():
                S.FreedomSpringSave()._words_only(item, picture, fall)
        finally:
            S.SIDE_HAIR_CHECK = keep_wig
        p = os.path.join(out, os.path.basename(frm)[:-4] + ".checks.txt")
        lines = open(p, encoding="utf-8").read().splitlines()
        print("--- checks %02d ---" % i)
        for ln in lines:
            if ln.startswith(("TO SCAN", "FROM SCAN", "PICTURE", "4.", "5.", "6.")):
                print("  " + ln)


if __name__ == "__main__":
    main()
