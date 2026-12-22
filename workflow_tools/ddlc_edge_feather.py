"""Take the light halo off the edges of the DDLC women's see-through pictures (user, 2026-11-19).

Why there is a halo: every picture was made on a white background, and the background remover leaves a thin band of
half-see-through pixels along her outline that still carry some of that white. On the game's darker backgrounds that
band shows as a light rim.

What this does to each picture (very slight, as asked):
1. Edge colour: every half-see-through pixel near her body takes the colour of the nearest solid pixel of her body,
   so no white is left in the rim.
2. Pull in: the see-through edge is pulled in by 1 pixel (a 3 x 3 minimum), which drops the outermost white-ish ring.
3. Feather: the edge is softened with a blur of 0.7 pixel, so it does not turn jagged.
Inside her body nothing changes; only the edge band is touched.

The originals are copied first to logs/ddlc_edge_feather_2026-11-19/originals/ (same folder layout), so any picture can
be put back.

Usage: python ddlc_edge_feather.py [--test]   (--test writes before/after zooms for a few pictures, changes nothing)
"""
import argparse
import os
import shutil

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, grey_erosion

DDLC = r"F:\Apps\freedom_system\REPO_ddlc"
LOGDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs", "ddlc_edge_feather_2026-11-19")
FOLDERS = [os.path.join("ddlc_assets_fashion", f) for f in ("sayori", "natsuki", "yuri", "monika", "menu")] + \
          [os.path.join("ddlc_assets_uniform", f) for f in ("sayori", "natsuki", "yuri", "monika", "menu")] + \
          [os.path.join("DDLC_assets_uniform_extra_emotions", f) for f in ("sayori", "natsuki", "yuri", "monika")]
SOLID = 250          # alpha at or above this counts as her solid body
PULL = 3             # 3 x 3 minimum = pull the edge in by 1 pixel
FEATHER = 0.7        # blur of the edge, in pixels


def clean(im):
    a = np.asarray(im.getchannel("A")).astype(np.float32)
    rgb = np.asarray(im.convert("RGB")).astype(np.float32)
    solid = a >= SOLID
    if not solid.any():
        return im
    # 1. edge colour from the nearest solid pixel of her body
    _, (iy, ix) = distance_transform_edt(~solid, return_indices=True)
    edge = (a > 0) & ~solid
    rgb[edge] = rgb[iy[edge], ix[edge]]
    # 2 + 3. pull the edge in by 1 pixel, then soften it a little; never more opaque than before
    a2 = gaussian_filter(grey_erosion(a, size=(PULL, PULL)), FEATHER)
    a2 = np.minimum(a2, a)
    out = np.dstack([rgb, a2]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def pictures():
    for f in FOLDERS:
        folder = os.path.join(DDLC, f)
        for name in sorted(os.listdir(folder)):
            if name.lower().endswith(".png"):
                yield f, name


def zoom_sheet(pairs, out):
    """Before (top) and after (bottom) of a crop on a dark background, 4x enlarged."""
    tiles = []
    for before, after, box in pairs:
        row = []
        for im in (before, after):
            bg = Image.new("RGBA", im.size, (30, 30, 40, 255))
            bg.alpha_composite(im)
            c = bg.crop(box)
            row.append(c.resize((c.width * 4, c.height * 4), Image.NEAREST))
        tiles.append(row)
    w, h = tiles[0][0].size
    s = Image.new("RGB", (w * len(tiles), h * 2))
    for i, (b, a) in enumerate(tiles):
        s.paste(b, (i * w, 0))
        s.paste(a, (i * w, h))
    s.save(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true")
    args = ap.parse_args()
    os.makedirs(LOGDIR, exist_ok=True)
    if args.test:
        tests = [(r"ddlc_assets_uniform\yuri", "relaxed__happy.png", (560, 300, 660, 400)),
                 (r"ddlc_assets_fashion\sayori", "relaxed__happy.png", (560, 300, 660, 400)),
                 (r"ddlc_assets_uniform\natsuki", "relaxed__happy.png", (230, 380, 330, 480)),
                 (r"ddlc_assets_fashion\monika", "relaxed__happy.png", (300, 200, 400, 300))]
        pairs = []
        for f, name, box in tests:
            im = Image.open(os.path.join(DDLC, f, name)).convert("RGBA")
            pairs.append((im, clean(im), box))
        zoom_sheet(pairs, os.path.join(LOGDIR, "test_before_after.png"))
        return
    log = open(os.path.join(LOGDIR, "run.log"), "a", encoding="utf-8")
    n = 0
    for f, name in pictures():
        src = os.path.join(DDLC, f, name)
        keep = os.path.join(LOGDIR, "originals", f, name)
        if os.path.exists(keep):          # already done: never feather twice
            continue
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        shutil.copy2(src, keep)
        im = Image.open(src)
        if im.mode != "RGBA":
            continue
        out = clean(im)
        tmp = src + ".part"
        out.save(tmp, format="PNG")
        os.replace(tmp, src)
        n += 1
        log.write(f"{f}\\{name}\n")
    print(f"feathered {n} pictures")


if __name__ == "__main__":
    main()
