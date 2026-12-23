"""Make Yuri's depth map through ComfyUI (the depth model runs on the card there)."""
import json
import shutil
import time
import urllib.request

HOST = "http://127.0.0.1:8188"
SRC = r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\gui\menu_art_y.png"
IN = r"F:\Apps\freedom_system\REPO_comfyUI\input\yuri_depth_src.png"
OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test\yuri.depth.png"

shutil.copy(SRC, IN)
p = {
    "1": {"class_type": "LoadImage", "inputs": {"image": "yuri_depth_src.png"}},
    "2": {"class_type": "DepthAnythingV2Preprocessor", "inputs": {"image": ["1", 0], "resolution": 1024}},
    "3": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": "yuri_depth"}},
}
req = urllib.request.Request(HOST + "/prompt", data=json.dumps({"prompt": p}).encode(), method="POST")
pid = json.load(urllib.request.urlopen(req))["prompt_id"]
while True:
    time.sleep(3)
    h = json.load(urllib.request.urlopen(HOST + "/history/" + pid))
    if pid in h:
        outs = h[pid]["outputs"]
        img = outs["3"]["images"][0]
        shutil.move(r"F:\Apps\freedom_system\REPO_comfyUI\output" + "\\" + img["subfolder"] + "\\" + img["filename"], OUT)
        print("saved", OUT)
        break
