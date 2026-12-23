import json
import os
import numpy as np
import torch
from PIL import Image

import feature_points_test as fp
from feature_points_test import HERE
import sys
sys.path.insert(0, os.path.join(fp.REPO, "custom_nodes", "freedom_pose_map"))
import nodes as pm

name = "yuri__menu_art_y"
pic = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["picture"]
im = Image.open(pic).convert("RGBA")
t = torch.from_numpy(np.asarray(im, np.float32)[None] / 255.0)
sk, cl, keep, words, js = pm.FreedomPoseMap().map_pose(t, 1536)
d = json.loads(js)
print("map_pose facing:", d["pose"]["facing"], "| legs:", d["pose"]["legs"], "| feet_back:", d["pose"]["feet_back"])
for k, v in d["notice"].items():
    if v["state"] != "seen":
        print("  ", k, v["state"], v["why"])
print("WORDS:", words)
