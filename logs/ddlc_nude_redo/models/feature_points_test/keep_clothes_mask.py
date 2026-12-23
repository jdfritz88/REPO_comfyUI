"""Builds the clothes-area mask of a copy-from picture for the keep test (keep_history.md): the area her clothes cover,
drawn as two rough polygons (her jacket, her skirt) and cut to her own pixels; her skin and her hair are taken out of it
by colour. Writes <name>.mask_clothes.png (white = clothes), <name>.mask_keep.png (the opposite: everything that must
stay) and a checker <name>.clothes_mask_check.jpg (the picture, the mask, and the mask laid over the picture).
    python keep_clothes_mask.py <name>
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SKIN = 42          # a pixel this close to her face skin's colour is skin
HAIR_RED = 45     # a pixel whose red is this much above its blue is her hair (or the red ribbon / orange vest: forced in)
FORCE = [(288, 392, 356, 450), (280, 435, 370, 632)]      # collar + ribbon, the orange vest: always clothes
POLY = [                                                        # the jacket, then the skirt, in picture pixels
    [(302, 392), (238, 465), (232, 615), (252, 715), (300, 790), (400, 800), (520, 800), (590, 780), (625, 700),
     (632, 560), (615, 450), (556, 396)],
    [(345, 738), (288, 848), (380, 892), (520, 892), (680, 878), (758, 800), (742, 745), (668, 700), (510, 712),
     (410, 715)],
]


def near(rgb, c, d):
    return np.sqrt(((rgb - np.asarray(c, float)) ** 2).sum(2)) < d


def build(name):
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    pic = Image.open(data["picture"]).convert("RGBA")
    rgb = np.asarray(pic.convert("RGB"), float)
    alpha = np.asarray(pic.split()[3]) > 128
    skin = np.asarray(data["face_skin_rgb"], float)
    h, w = alpha.shape
    box = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(box)
    for poly in POLY:
        d.polygon([(x * w / 960.0, y * h / 960.0) for x, y in poly], fill=255)
    force = Image.new("L", (w, h), 0)
    fd = ImageDraw.Draw(force)
    for x0, y0, x1, y1 in FORCE:
        fd.rectangle([x0 * w / 960.0, y0 * h / 960.0, x1 * w / 960.0, y1 * h / 960.0], fill=255)
    force = np.asarray(force) > 127
    hair = (rgb[..., 0] - rgb[..., 2]) > HAIR_RED          # her hair and the red ribbon are strongly red over blue
    clothes = alpha & (np.asarray(box) > 127) & ~near(rgb, skin, SKIN) & ~(hair & ~force)
    clothes |= force & alpha
    clothes = np.asarray(Image.fromarray((clothes * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 127
    clothes = np.asarray(Image.fromarray((clothes * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7))) > 127
    Image.fromarray((clothes * 255).astype(np.uint8)).save(os.path.join(HERE, name + ".mask_clothes.png"))
    Image.fromarray(((~clothes) * 255).astype(np.uint8)).save(os.path.join(HERE, name + ".mask_keep.png"))
    on = pic.convert("RGB").copy()
    red = Image.new("RGB", pic.size, (255, 0, 0))
    on.paste(red, mask=Image.fromarray((clothes * 255).astype(np.uint8)))
    sheet = Image.new("RGB", (w * 3, h), (255, 255, 255))
    sheet.paste(pic, (0, 0), pic)
    sheet.paste(Image.fromarray((clothes * 255).astype(np.uint8)).convert("RGB"), (w, 0))
    sheet.paste(on, (w * 2, 0))
    sheet.save(os.path.join(HERE, name + ".clothes_mask_check.jpg"), quality=88)
    print("clothes %d px of %d" % (clothes.sum(), alpha.sum()))


if __name__ == "__main__":
    build(sys.argv[1])
