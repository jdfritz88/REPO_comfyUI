import os
import numpy as np
import torch
from PIL import Image

import feature_points_test as fp
from feature_points_test import HERE

S = fp.sansclothes_module(cpu=True)
p = os.path.join(HERE, "keep", "yuri__menu_art_y.upto50d03.to.png")
im = Image.open(p).convert("RGB")
rgb = np.asarray(im).astype(np.float32)
t = torch.from_numpy(np.asarray(im).astype(np.float32) / 255.0)[None]
with torch.inference_mode():
    alpha = S._outline_of(t)[0].cpu().numpy() * 255.0
solid = alpha >= 250
lab = S._labels(Image.fromarray(np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)))
skin = solid & np.isin(lab, S.SKIN_PARTS)
share = rgb / np.maximum(rgb.sum(-1, keepdims=True), 1.0)
far = np.abs(share - np.median(share[skin], 0)).max(-1) > S.CLOTHES_NOT_SKIN
hair = solid & (lab == 2)
hp = np.median(share[hair], 0)
far &= ~(np.abs(share - hp).max(-1) < S.CLOTHES_NOT_SKIN * 1.4)
m = solid & np.isin(lab, (4, 5, 6, 7, 8, 17)) & far
out = np.asarray(im).copy()
out[m] = (255, 0, 0)
Image.fromarray(out).save(os.path.join(HERE, "keep", "clothes_probe2.png"))
print("mask", int(m.sum()), "hair rgb", np.median(rgb[hair], 0))
