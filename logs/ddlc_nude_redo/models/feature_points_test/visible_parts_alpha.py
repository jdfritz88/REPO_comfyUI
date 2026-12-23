import json
import os
import numpy as np
from PIL import Image
from feature_points_test import HERE

name = "yuri__menu_art_y"
pic = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["picture"]
im = Image.open(pic).convert("RGBA")
a = np.asarray(im.split()[3])
rows = np.nonzero((a > 128).any(1))[0]
print("size", im.size, "top", rows.min(), "bottom", rows.max(), "frame bottom", a.shape[0] - 1,
      "crop-bottom?", rows.max() >= a.shape[0] - 3)
