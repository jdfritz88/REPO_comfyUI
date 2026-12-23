import sys
import numpy as np
from PIL import Image

sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\comfyui_controlnet_aux\src")
from custom_controlnet_aux.depth_anything_v2 import DepthAnythingV2Detector  # noqa: E402

p = r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\gui\menu_art_y.png"
im = Image.open(p).convert("RGBA")
w = Image.new("RGB", im.size, (255, 255, 255))
w.paste(im, mask=im.split()[3])
det = DepthAnythingV2Detector.from_pretrained("depth-anything/Depth-Anything-V2-Small")
det.to("cpu")
out = det(w, detect_resolution=1024)
out.save(r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\yuri.depth.png")
print("saved")
