"""Overlay the picture part of a 2j card over a painted test picture, half and half, for comparison.

The 2j card holds her own picture with every earlier step's marks on it; the test picture is the paint. Resize the card's
picture to the paint's size and blend, so the differences sit in one frame. Writes compare_<test>.jpg in the run folder.
"""
import sys

from PIL import Image

RUN = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
SCAN = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"

test = sys.argv[1] if len(sys.argv) > 1 else "step04a_try06.png"
head_h = 150                                     # the 2j card's header height, taken from its own program

card = Image.open(RUN + r"\step02j_assembled_scan.jpg").convert("RGB")
paint = Image.open(RUN + "\\" + test).convert("RGB")
pic = card.crop((0, head_h, card.width, card.height))
# the picture area is as wide as her picture at the card's zoom, so cut it to that width before resizing
w = int(round(481 * 2))
pic = pic.crop((0, 0, w, min(pic.height, int(round(1080 * 2)))))
pic = pic.resize(paint.size, Image.LANCZOS)

out = Image.blend(paint, pic, 0.5)
name = "compare_" + test.rsplit(".", 1)[0] + ".jpg"
out.save(RUN + "\\" + name, quality=93)
print(RUN + "\\" + name, out.size)
