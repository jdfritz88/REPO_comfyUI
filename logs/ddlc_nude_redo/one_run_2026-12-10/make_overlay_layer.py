"""Cut the picture areas of the 2j and 3b cards out and match them to the test picture, for a slider overlay page.

2j's picture sits at the top of its card under a 150 px header at twice her size; 3b's under a 120 px header at her own
size. Both are cropped to the picture only and resized to the test picture's size, so the three line up in one frame.
"""
from PIL import Image

RUN = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
TEST = Image.open(RUN + r"\keep_run2_nojoints.png").convert("RGB")
W, H = TEST.size

for card, head, zoom, out in (("step02j_assembled_scan.jpg", 150, 2, "overlay_2j.png"),
                              ("step03b_words.jpg", 120, 1, "overlay_3b.png")):
    im = Image.open(RUN + "\\" + card).convert("RGB")
    pic = im.crop((0, head, int(round(481 * zoom)), min(im.height, head + int(round(1080 * zoom)))))
    pic.resize((W, H), Image.LANCZOS).save(RUN + "\\" + out)
    print(out, pic.size, "->", (W, H))
