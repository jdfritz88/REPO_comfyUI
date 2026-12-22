import numpy as np
from PIL import Image
import nodes as n

im = Image.open(r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\gui\menu_art_y.png").convert("RGBA")
a = np.asarray(im.split()[3], np.float32)
rgb = n._white(im)
pl = n._people(np.asarray(Image.fromarray(rgb.astype(np.uint8)).convert("RGB")))
q = max(pl, key=lambda p: p[:18, 2].sum())
sure = lambda i: q[i, 2] >= n.SURE
pose = n.pose_reading(q, sure, rgb, a, im.size[0], im.size[1])
print("top/bottom", pose["_top"], pose["_bottom"], "cx", round(pose["_cx"], 1), "fw", round(pose["_fw"], 1))
img = n.skeleton_photo(q, sure, pose, {"body": a > 128}, 688, 1536)
arr = np.asarray(img)
dark = arr.min(2) < 80
ys, xs = np.nonzero(dark)
print("bbox", xs.min(), xs.max(), ys.min(), ys.max(), "img", img.size)
