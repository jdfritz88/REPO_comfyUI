import json
import numpy as np
import torch
from PIL import Image
import nodes

for p in (r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\gui\menu_art_y.png",
          r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\monika\full__playful-frown.png"):
    im = Image.open(p).convert("RGBA")
    t = torch.from_numpy(np.asarray(im, np.float32)[None] / 255.0)
    try:
        s, c, k, w, j = nodes.FreedomPoseMap().map_pose(t, 1536)
        print(p.split("\\")[-1], "->", json.loads(j).get("facing"), "|", w[:80])
    except Exception as e:                                          # noqa: BLE001
        print(p.split("\\")[-1], "FAIL", type(e).__name__, e)
