"""Score the hair capture against a hand outline: overlap and edge distance.

The outline is a picture the same size as her picture, black except a line round her hair (any brightness). Any bright
pixels count as the outline; its enclosed area is the hand mask. Writes nothing but the numbers.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

RUN = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
NAME = "yuri__menu_art_y"

outline = sys.argv[1] if len(sys.argv) > 1 else RUN + "\\" + NAME + ".hair_outline.png"
if __import__("os").path.isfile(outline):
    line = np.asarray(Image.open(outline).convert("L").resize(
        Image.open(RUN + "\\" + NAME + ".hair_mask.png").size, Image.NEAREST)) > 60
    hand = ndimage.binary_fill_holes(ndimage.binary_dilation(line, np.ones((3, 3))))
    cap = np.asarray(Image.open(RUN + "\\" + NAME + ".hair_mask.png").convert("L")) > 128
    inter = float((hand & cap).sum())
    union = float((hand | cap).sum()) or 1.0
    iou = inter / union
    # edge distance: the hand line against the capture edge
    edge = ndimage.binary_dilation(cap, np.ones((3, 3))) & ~ndimage.binary_erosion(cap, np.ones((3, 3)))
    dist = ndimage.distance_transform_edt(~edge)
    near = dist[line]
    print("outline: %s" % outline)
    print("hand area %d, capture area %d, overlap %d" % (int(hand.sum()), int(cap.sum()), int(inter)))
    print("overlap score (IoU) %.3f   mean edge distance %.1f dots   furthest %.1f"
          % (iou, float(near.mean()) if len(near) else -1, float(near.max()) if len(near) else -1))
    print("missing hair (hand, not captured) %d   extra (captured, not hand) %d"
          % (int((hand & ~cap).sum()), int((cap & ~hand).sum())))
else:
    print("no outline at %s - save it there first" % outline)
