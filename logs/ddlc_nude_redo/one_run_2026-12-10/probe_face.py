import json
import os
import sys

import numpy as np
from PIL import Image

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
import feature_points_test as fp  # noqa: E402

S = fp.sansclothes_module(cpu=True)
data = json.load(open(os.path.join(HERE, "yuri__menu_art_y.points.json"), encoding="utf-8"))
rgb = np.asarray(Image.open(data["picture"]).convert("RGB"))
faces = S._faces(rgb)
print("faces", len(faces))
f = max(faces, key=lambda z: (z.bbox[2] - z.bbox[0]) * (z.bbox[3] - z.bbox[1]))
p = np.asarray(f.landmark_2e_106, np.float64)
for a, b, name in ((33, 43, "eyeA"), (87, 97, "eyeB"), (43, 52, "browA"), (97, 106, "browB"),
                   (52, 60, "nose?"), (60, 72, "mouth?"), (72, 87, "junk?")):
    r = p[a:b]
    print(name, "mid", np.round(r.mean(0), 1), "y range", round(r[:, 1].min(), 1), round(r[:, 1].max(), 1))
print("nose54", np.round(p[54], 1), "chin1", np.round(p[1], 1))
