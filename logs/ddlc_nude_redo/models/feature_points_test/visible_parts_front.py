import json
import os
import numpy as np
from PIL import Image

import feature_points_test as fp
from feature_points_test import HERE
import sys
sys.path.insert(0, os.path.join(fp.REPO, "custom_nodes", "freedom_pose_map"))
import nodes as pm

for name in ("monika__full__playful-frown", "sayori__3b", "yuri__cuts"):
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    im = Image.open(data["picture"]).convert("RGBA")
    white = Image.new("RGB", im.size, (255, 255, 255))
    white.paste(im, mask=im.split()[3])
    pose = pm.pose_reading(np.zeros((134, 3), np.float32), lambda i: False, np.asarray(white),
                           np.asarray(im.split()[3]).astype(np.float32), im.width, im.height)
    # the reading needs DWPose for a fair answer; use the node's own scan
    pose, items = pm.notice_for(np.asarray(white), np.asarray(im.split()[3]).astype(np.float32))
    away = ["%s=%s" % (k, v["state"]) for k, v in items.items() if v["state"] != "seen"]
    print(name, "->", pose.get("facing"), "|", ", ".join(away))
