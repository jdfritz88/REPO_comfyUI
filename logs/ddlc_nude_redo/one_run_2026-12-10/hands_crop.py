import json
from PIL import Image
HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
d = json.load(open(HERE + r"\yuri__menu_art_y.points.json", encoding="utf-8"))
im = Image.open(d["picture"]).convert("RGBA")
bg = Image.new("RGB", im.size, (255, 255, 255))
bg.paste(im, mask=im.split()[3])
# the chin, the near hand and the book with the far hand
box = (120, 240, 360, 560)
c = bg.crop(box).resize(((box[2]-box[0])*4, (box[3]-box[1])*4), Image.LANCZOS)
c.save(OUT + r"\hands_crop.png")
print(OUT + r"\hands_crop.png")
