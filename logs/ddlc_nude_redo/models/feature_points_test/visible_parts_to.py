import numpy as np
from PIL import Image
from feature_points_test import HERE
import os

for i in (33, 34, 35):
    p = os.path.join(HERE, "keep", "yuri__menu_art_y.upto50d%02d.to.png" % i)
    im = Image.open(p).convert("RGB")
    # the checks' alpha is the background finder's, but a quick white-outline guess shows the frame
    a = np.asarray(im)
    white = (a.min(2) > 245)
    print(i, im.size, "white bottom row all:", bool(white[-1].all()), "white top row all:", bool(white[0].all()))
