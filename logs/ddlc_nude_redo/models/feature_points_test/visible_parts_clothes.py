import os
import numpy as np
import torch
from PIL import Image

import feature_points_test as fp
from feature_points_test import HERE

S = fp.sansclothes_module(cpu=True)
p = os.path.join(HERE, "keep", "yuri__menu_art_y.upto50d03.to.png")
rgb = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
t = torch.from_numpy(np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0)[None]
with torch.inference_mode():
    alpha = S._outline_of(t)[0].cpu().numpy() * 255.0
solid = alpha >= 250
labs = S._labels(Image.fromarray(np.where(solid[..., None], rgb, 255.0).clip(0, 255).astype(np.uint8)))
cloth = solid & np.isin(labs, (4, 5, 6, 7, 8, 17))
skin = solid & np.isin(labs, S.SKIN_PARTS)
share = rgb / np.maximum(rgb.sum(-1, keepdims=True), 1.0)
far = np.abs(share - np.median(share[skin], 0)).max(-1) > S.CLOTHES_NOT_SKIN
hair = solid & (labs == 2)
m = cloth & far & ~hair
print("count", int(m.sum()))
out = np.asarray(Image.open(p).convert("RGB")).copy()
out[m] = (255, 0, 0)
Image.fromarray(out).save(os.path.join(HERE, "keep", "clothes_probe.png"))
print([(int(i), int((labs == i).sum())) for i in np.unique(labs)])
