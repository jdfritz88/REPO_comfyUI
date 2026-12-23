import os
import numpy as np
import torch
from PIL import Image

import feature_points_test as fp
from feature_points_test import HERE

S = fp.sansclothes_module(cpu=True)
for k in ("upto50d01", "upto50d02", "upto50d03"):
    p = os.path.join(HERE, "keep", "yuri__menu_art_y.%s.to.png" % k)
    im = Image.open(p).convert("RGB")
    t = torch.from_numpy(np.asarray(im).astype(np.float32) / 255.0)[None]
    with torch.inference_mode():
        a = S._outline_of(t)[0].cpu().numpy() * 255.0
    print(k, S.clothes_left(np.asarray(im).astype(np.float32), a, a >= 128, False))
