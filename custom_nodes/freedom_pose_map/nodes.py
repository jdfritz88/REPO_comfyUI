"""FreedomPoseMap - the pose reading, the skeleton, the clothes mask and the pose words as a stage of the job.

The user, 2026-12-07: "The mapper needs to be part of the recipe and run on its own without AI." One node does what the
offline mapper used to do by hand:

- reads the pose from the copy-from picture (far eye, nose against the mouth, hidden arm, waist bend side, hip/buttock
  edge side, legs),
- draws her pose as a skeleton on plain grey (the Pose condition of the Qwen-Image 2.1 Fun ControlNet Union),
- finds her clothes area from her own colours and draws the two detail bands (breast, pubic) and the head box,
- writes the pose words for the prompt (Fashion Nude Rulebook rules C13 and B9).

Nothing here uses an AI service; the three models it leans on (the pose finder, the clothing model, the background
finder) are the ones the checks already use, and the numbers are the rulebook's.
"""
import json
import os
import re

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

SURE = 0.3
SKIN = 42
HAIR_RED = 45
ASKEW = 2.0          # a part this many face widths off the middle of her face is "not seen" for the side it names


def _tensor_to_rgba(image):
    a = (image[0].cpu().numpy() * 255).round().astype(np.uint8)
    if a.shape[-1] == 3:
        a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
    return Image.fromarray(a, "RGBA")


def _white(im):
    w = Image.new("RGB", im.size, (255, 255, 255))
    w.paste(im, mask=im.split()[3])
    return np.asarray(w, np.float32)


def _face_skin(rgb, alpha):
    """Her face skin's colour: the middle of the light warm pixels in the top of her outline."""
    h = rgb.shape[0]
    top = rgb[: int(h * 0.45)][alpha[: int(h * 0.45)] > 200]
    warm = top[(top[:, 0] >= 200) & (top[:, 0] >= top[:, 1]) & (top[:, 1] >= top[:, 2])
               & (top[:, 0] - top[:, 2] >= 10) & (top[:, 0] - top[:, 2] <= 90) & (top[:, 1] >= 170)]
    return np.median(warm, 0) if len(warm) else np.array([250.0, 225.0, 205.0])


def _people(rgb8, seed=None):
    import sys
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    repo = os.path.abspath(os.path.join(here, "..", ".."))
    src = os.path.join(repo, "custom_nodes", "comfyui_controlnet_aux", "src")
    if src not in sys.path:
        sys.path.append(src)
    from custom_controlnet_aux.dwpose.wholebody import Wholebody
    ck = os.path.join(repo, "custom_nodes", "comfyui_controlnet_aux", "ckpts", "yzd-v", "DWPose")
    people = Wholebody(os.path.join(ck, "yolox_l.onnx"), os.path.join(ck, "dw-ll_ucoco_384.onnx"))(rgb8)
    if people is not None and len(people):
        return people
    a = rgb8.min(2) < 245
    ys, xs = np.nonzero(a)
    if not len(ys):
        return people
    import custom_controlnet_aux.dwpose.wholebody as wb
    if seed is not None:
        box = np.array([seed], np.float32)
    else:
        box = np.array([[xs.min(), ys.min(), xs.max(), ys.max()]], np.float32)
    own = wb.inference_onnx_yolox
    wb.inference_onnx_yolox = lambda *a_, **k: box
    try:
        return Wholebody(os.path.join(ck, "yolox_l.onnx"), os.path.join(ck, "dw-ll_ucoco_384.onnx"))(rgb8)
    finally:
        wb.inference_onnx_yolox = own


def _row_run(mask, y, span=3):
    band = ndimage.binary_closing(mask[max(0, y - span):y + span + 1].any(0), np.ones(9))
    e = np.diff(np.concatenate([[0], band.astype(int), [0]]))
    s, t = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0] - 1
    return (s, t) if len(s) else (None, None)


def crotch_place(pose):
    """The crotch, extrapolated for 2h out of the record alone: 2d's hip row and legs answer, 2g's two hip places,
    2b's face width for a second scale, and the two anatomy facts - the pubic bone stands level with the hip joints
    and the perineum sits one to four centimetres below that bone, taken at two and a half. Returns
    (place, state, why); state is "seen" only where a bare row and a parted leg show a crotch to stand on,
    "hidden" where cloth covers that height, "unseen" where no sound base exists."""
    try:
        y0 = float(pose.get("hip_y"))
        span = float(pose.get("_bottom")) - float(pose.get("_top"))
        mid = float(pose.get("_cx"))
    except (TypeError, ValueError):
        return None, "unseen", "her hip row is not read"
    if str(pose.get("legs", "")).find("two") < 0:
        return None, "unseen", "her legs give no gap to stand a crotch on"
    if (pose.get("sitting") or "not seen") == "seen" or (pose.get("lying") or "not seen") == "seen":
        return None, "unseen", "her seat moves the crotch away from under her hips"
    drops, froms = [], []
    if span > 0:                                         # scale one: her own height
        drops.append(min(max(0.0147 * span, 0.0059 * span), 0.0235 * span))
        froms.append("her height")
    fw = float(pose.get("_fw") or 0)
    if fw > 0:                                           # scale two: her face width, 2b
        drops.append(min(max(0.29 * fw, 0.116 * fw), 0.462 * fw))
        froms.append("her face width")
    drop = sum(drops) / float(len(drops))
    state = "hidden" if (pose.get("hip_w_state") == "hidden") else "seen"
    return ({"x": mid, "y": y0 + drop, "drop": drop,
             "low": y0 + 0.0059 * span, "high": y0 + 0.0235 * span,
             "from": "her hip row %d plus %.0f pixels: two and a half centimetres of the one to four that the "
                     "perineum sits below the pubic bone, scaled by %s" % (int(y0), drop, " and ".join(froms))},
            state, "her clothing covers that height" if state == "hidden" else "her legs part and the row is bare")


def hip_items(pose, near, far, sure):
    """2g's items: the hips and thighs are their own step's answers, not the scan's, so the arms (2f) come first.
    Her hips and thighs show from behind as well as from the front, so the turn does not hide them (unlike an arm)."""
    out = {}
    out["hip height"] = {"state": "seen" if (sure(8) and sure(11)) else "not read",
                         "why": "row %d, the middle of her two hip joints" % int(pose.get("hip_y") or 0)
                         if (sure(8) and sure(11)) else ""}
    out["hip width"] = {"state": pose.get("hip_w_state") or "not read", "why": pose.get("hip_w_from") or ""}
    for tag, side in (("near", near), ("far", far)):
        hi, kn = (8, 9) if side == "picture left" else (11, 12)
        out["%s hip" % tag] = {"state": "seen" if sure(hi) else "not read",
                               "why": "" if sure(hi) else "the finder lost that hip joint"}
        out["%s thigh" % tag] = {"state": "seen" if (sure(hi) and sure(kn)) else "not read",
                                 "why": "" if (sure(hi) and sure(kn)) else "no hip and knee pair to run the thigh between"}
    return out


# Which step owns which answer (rule: a step keeps every earlier answer and adds only its own). The order below
# is the run order; carried() hands a step every answer owned by a step before it, word for word.
OWNS = (
    ("2b", ("face", "turn side", "far eye", "drop, far eye", "far ear", "drop, far ear", "mouth", "chin down / up")),
    ("2d", ("crop", "far breast")),
    ("2e", ("near toes", "near heel", "far toes", "far heel",
            "near toes on the ground", "near heel on the ground", "far toes on the ground", "far heel on the ground",
            "near foot pointing", "far foot pointing")),
    ("2f", ("near shoulder", "near elbow", "near wrist", "near hand",
            "far shoulder", "drop, far shoulder", "far elbow", "drop, far elbow", "far wrist", "drop, far wrist",
            "far hand", "drop, far hand")),
    ("2g", ("hip height", "hip width", "near hip", "far hip", "near thigh", "far thigh")),
    ("2h", ("crotch",)),
    ("2i", ("accessory, light", "accessory, red", "accessory, dark clip")),
    ("2k", ("hair colour", "hair length", "hair side", "hair over face", "hair over shoulder", "hair over breast",
            "hair down the back", "hair strands", "hair spread", "hair direction")),
    ("4c", ("mound",)),
    ("posture", ("sitting", "lying")),
)


def carried(items, stage, pose=None, upto=None):
    """Every answer written before `stage`, as "stage name state - why" lines: the same lines a card prints and a
    record line carries. `upto` stops at that stage instead (for a step that sits after others in the order)."""
    out = []
    for owner, names in OWNS:
        if owner == stage:
            break
        for n in names:
            if n == "face":
                if pose and pose.get("face"):
                    out.append("2b face %s - (kept as 2b wrote it)" % pose["face"])
                continue
            info = items.get(n)
            if info:
                out.append("%s %s %s - %s" % (owner, n, info.get("state", "not read"),
                                              info.get("why") or "(kept as %s wrote it)" % owner))
    return out


def notice(rgb, alpha, q, sure, pose, parts, skin_c=None):
    """The notice stage (rulebook C0f-C0j): every item with seen / not seen / not read. Items without a detector are
    "not read", never dropped."""
    skin_c = skin_c if skin_c is not None else np.array([250.0, 225.0, 205.0])
    items = {}

    def put(name, state, why=""):
        items[name] = {"state": state, "why": why}

    rows = np.nonzero((alpha > 128).any(1))[0]
    cols = np.nonzero((alpha > 128).any(0))[0]
    if len(rows) and len(cols):
        touch = (rows.min() <= 2 or rows.max() >= alpha.shape[0] - 3 or cols.min() <= 2
                 or cols.max() >= alpha.shape[1] - 3)
        put("crop", "seen" if touch else "not seen", "her outline runs into the frame edge")
    else:
        put("crop", "not read")
    facing = pose.get("facing") or "front"
    away = facing in ("three-quarter", "side", "back")      # a turn hides the far side (rule C15)
    full_away = facing in ("side", "back")                  # a side or back view hides the whole far side
    far = "picture right" if pose.get("nose_side") == "picture left" else "picture left"
    # the far side: hidden by the turn itself, even where a finder still returns a point for it (rule C15)
    put("far eye", "not seen" if away else ("seen" if pose.get("far_eye") else "not read"), "the far side is turned away"
        if away else (pose.get("far_eye") or ""))
    put("far ear", "not seen" if away else "not read", "the far side is turned away" if away else "")
    put("far shoulder", "not seen" if away else "not read", "the far side is turned away" if away else "")
    near = "picture left" if far == "picture right" else "picture right"
    joints = {"picture left": (5, 6, 7, range(91, 112)), "picture right": (2, 3, 4, range(112, 133))}
    for tag, side in (("near", near), ("far", far)):
        sh, el, wr, hd = joints[side]
        away_side = tag == "far" and away
        for name, i_ in (("shoulder", sh), ("elbow", el), ("wrist", wr)):
            put("%s %s" % (tag, name), "not seen" if away_side else ("seen" if sure(i_) else "not read"),
                "the far side is turned away" if away_side else "")
        has = any(i_ < len(q) and sure(i_) for i_ in hd)
        put("%s hand" % tag, "not seen" if away_side else ("seen" if has else "not read"),
            "the far side is turned away" if away_side else "")
    # A part that is not showing comes off the stick map: its joints are dropped here, as its own answer, and the words
    # carry its place instead (one compensation per dropped part). The joints ride along as data for the drawer.
    show = "left" if far == "picture right" else "right"      # the cheek the turn shows
    fs = "right" if far == "picture right" else "left"        # the far side, said short
    eyes = (pose.get("face_points") or {}).get("eyes") or []
    eye_far = [45] if len(eyes) == 2 and (eyes[0][0] > eyes[1][0]) == (far == "picture right") else [36]
    DROP = {"far shoulder": ("behind the near one, level with the shoulder line and no wider than her body",
                             [2] if far == "picture right" else [5]),
            "far elbow": ("behind her back, level with the waist bend on the picture %s" % fs,
                          [3] if far == "picture right" else [6]),
            "far wrist": ("behind the small of her back at the hip row on the picture %s" % fs,
                          [4] if far == "picture right" else [7]),
            "far hand": ("at the small of her back at the hip row, past the picture %s edge of her back" % fs, []),
            "far eye": ("behind her head, past the cheek the turn shows on the picture %s" % show, eye_far),
            "far ear": ("behind her head, past the cheek the turn shows on the picture %s" % show,
                        [15, 17] if far == "picture right" else [14, 16]),
            "far toes": ("behind her, the toe end of her far foot turned from the viewer", [20, 21]),
            "far heel": ("behind her, the heel of her far foot turned from the viewer", [22])}
    for name, (place, joints_) in DROP.items():
        if (items.get(name) or {}).get("state") == "seen":
            continue                                           # a shown part keeps every dot it has
        items["drop, " + name] = {"state": "dropped", "joints": joints_,
                                  "why": place + " - " + ("%s %s come%s off the map"
                                                          % ("joint" if len(joints_) == 1 else "joints",
                                                             ", ".join(str(j) for j in joints_),
                                                             "" if len(joints_) > 1 else "s") if joints_
                                                          else "the hand has no dot of its own on the map")}
    # her feet, heel and toes, one answer each: the rules are the arm's (states, reasons, drops for the far side). Her
    # shoes' own gone-ness does not matter here: the foot shape in the outline is measured, and a photo's finder points
    # 17-22 are used where they are sure.
    FB0 = int(max(0, rows.max() - 0.05 * (rows.max() - rows.min()))) if len(rows) else 0
    fb = alpha[FB0:] > 128 if len(rows) else alpha[:0] > 128
    e2 = np.diff(np.concatenate([[0], fb.any(0).astype(int), [0]]))
    seg2 = list(zip(np.nonzero(e2 == 1)[0], np.nonzero(e2 == -1)[0] - 1))
    seg2 = sorted(seg2, key=lambda ab: 0.5 * (ab[0] + ab[1]))
    cut = bool(len(rows)) and rows.max() >= alpha.shape[0] - 3
    floor_row = int(rows.max()) if len(rows) else alpha.shape[0]
    FOOT = {"near toes": [18], "near heel": [19], "far toes": [20, 21], "far heel": [22]}
    for name, ids in FOOT.items():
        far_side = name.startswith("far")
        if far_side and away:
            put(name, "not seen", "the far side is turned away")
            continue
        if not seg2:
            put(name, "not read", "no foot shape in the lowest band of her outline")
            continue
        blob = seg2[-1] if far_side else seg2[0]        # the outward end is her far foot's, the inner end the near one's
        sure_any = any(i < len(q) and sure(i) for i in ids)
        if cut:
            put(name, "not read", "the picture cuts her at the foot")
        elif sure_any:
            put(name, "seen", "her finder's own point %s" % ("/".join(str(i) for i in ids)))
        else:
            put(name, "seen", "the foot shape at columns %d to %d of her outline" % (blob[0], blob[1]))
    # ground or raised, measured for each of the four, never assumed: her toes can be down while the heel is up.
    # The finder's own points where they are sure; otherwise the foot shape itself - its lowest row is the toes' row and
    # its highest row the heel's, because a foot in her picture lies toes-down.
    def foot_rows(name):
        ids = FOOT[name]
        pts = [q[i, :2] for i in ids if i < len(q) and sure(i)]
        if pts:
            return [float(p[1]) for p in pts]
        if not seg2:
            return []
        seg = seg2[-1] if name.startswith("far") else seg2[0]
        sub = fb[:, seg[0]:seg[1] + 1]
        rr = np.nonzero(sub.any(1))[0]
        if not len(rr):
            return []
        top_r, low_r = int(rr.min()), int(rr.max())
        return [float(FB0 + low_r)] if "toes" in name else [float(FB0 + top_r)]

    for name in FOOT:
        if (items.get(name) or {}).get("state") != "seen":
            put("%s on the ground" % name, "not seen" if (items.get(name) or {}).get("state") == "not seen" else "not read",
                "the part itself is not read")
            continue
        rr = foot_rows(name)
        if not rr:
            put("%s on the ground" % name, "not read", "no row to measure it at")
            continue
        row = min(rr)                                   # the lowest point of that part
        on = floor_row - row <= 0.02 * max(1, floor_row)
        put("%s on the ground" % name, "seen",
            "row %d against the floor row %d: %s" % (int(row), floor_row, "on the ground" if on else "raised"))

    # the way each foot points, from her heel to her toes, left as measured and never snapped to a set direction
    for pair, heel_name, toe_name in (("near", "near heel", "near toes"), ("far", "far heel", "far toes")):
        hr, tr = foot_rows(heel_name), foot_rows(toe_name)
        if not hr or not tr:
            put("%s foot pointing" % pair, "not read", "her heel and toes are not both read")
            continue
        seg = seg2[-1] if pair == "far" else seg2[0]
        x0, x1 = float(seg[0]), float(seg[1])
        hx = 0.5 * (x0 + x1) - (0.35 * (x1 - x0) if pair == "near" else -0.35 * (x1 - x0))
        tx = 0.5 * (x0 + x1) + (0.35 * (x1 - x0) if pair == "near" else -0.35 * (x1 - x0))
        hy, ty = float(np.mean(hr)), float(np.mean(tr))
        deg = (np.degrees(np.arctan2(ty - hy, tx - hx)) + 360.0) % 360.0
        put("%s foot pointing" % pair, "seen",
            "%.0f degrees from heel to toes, x %+d y %+d" % (deg, int(tx - hx), int(ty - hy)))
    put("far breast", "seen" if facing in ("front", "three-quarter") else "not seen",
        "edge only" if facing == "three-quarter" else ("hidden by the turn" if full_away else ""))
    put("mouth", "seen" if pose.get("mouth_side") else
        ("not seen" if facing == "back" else "not read"),
        "she is seen from behind" if (facing == "back" and not pose.get("mouth_side")) else "")
    bottom_cut = len(rows) and rows.max() >= alpha.shape[0] - 3
    put("mound", "not seen" if facing == "back" else
        ("not seen" if bottom_cut else "not read"),
        "she is seen from behind" if facing == "back" else
        ("the picture crops her below her hips" if bottom_cut else "no mound finder yet"))    # a pose that is not standing: lying (wide picture) and sitting (knees at or above the hips)
    h = float(rows.max() - rows.min() + 1) if len(rows) else 1.0
    w = float(cols.max() - cols.min() + 1) if len(cols) else 1.0
    if w / max(h, 1.0) > 1.15:
        put("lying", "seen", "her outline is wider than tall")
    else:
        put("lying", "not seen")
    if sure(9) and sure(12) and sure(8) and sure(11):
        put("sitting", "seen" if min(q[9, 1], q[12, 1]) <= max(q[8, 1], q[11, 1]) + 0.1 * h else "not seen")
    else:
        put("sitting", "not read")
    # accessories by their own colours, near the head
    head = rgb[int(rows.min()):int(rows.min() + 0.3 * h)] if len(rows) else rgb[:1]
    if len(head) >= 10:
        white = ((head.min(2) > 200) & (np.abs(head[..., 0] - head[..., 2]) < 25)).sum()
        red = ((head[..., 0] - head[..., 2] > 60) & (head[..., 0] > 130)).sum()
        dark = ((head.sum(2) < 260) & (head[..., 2] >= head[..., 0])).sum()
        put("accessory, light", "seen" if white >= 60 else "not seen", "%d light pixels by her head" % white)
        put("accessory, red", "seen" if red >= 25 else "not seen", "%d red pixels by her head" % red)
        put("accessory, dark clip", "seen" if dark >= 15 else "not seen")
    else:
        put("accessory, light", "not read")
        put("accessory, red", "not read")
        put("accessory, dark clip", "not read")
    # hair over the face: how much of the face's own box is still her skin
    eyes = [pose.get("eye_left"), pose.get("eye_right")]
    if all(eyes) and pose.get("mouth_y"):
        xs = [e[0] for e in eyes]
        ys = [e[1] for e in eyes] + [pose["mouth_y"]]
        fw = max(abs(xs[0] - xs[1]), 12.0)
        x0, x1 = int(max(0, min(xs) - 0.6 * fw)), int(min(rgb.shape[1], max(xs) + 0.6 * fw))
        y0, y1 = int(max(0, min(ys) - 0.6 * fw)), int(min(rgb.shape[0], max(ys) + 0.6 * fw))
        box = rgb[y0:y1, x0:x1]
        if box.size:
            near_skin = (np.sqrt(((box - skin_c) ** 2).sum(2)) < 40).mean()
            put("hair over face", "seen" if near_skin < 0.55 else "not seen", "%.0f%% skin" % (near_skin * 100))
        else:
            put("hair over face", "not read")
    else:
        put("hair over face", "not read")
    # chin down or up: the nose against the eye line
    if pose.get("nose_y") and eyes[0] and eyes[1]:
        ey = (eyes[0][1] + eyes[1][1]) / 2.0
        fh = max(12.0, abs(pose["nose_y"] - ey) * 2)
        if pose["nose_y"] > ey + 0.55 * fh:
            put("chin down / up", "seen", "chin down")
        elif pose["nose_y"] < ey - 0.15 * fh:
            put("chin down / up", "seen", "chin up")
        else:
            put("chin down / up", "not seen")
    else:
        put("chin down / up", "not read")
    return items


_HEAD = []


def _head_session():
    """The anime head detector (deepghs, MIT, ONNX), made once. It finds the head even when the face is turned away."""
    if not _HEAD:
        import onnxruntime as ort
        here = os.path.dirname(os.path.abspath(__file__))
        repo = os.path.abspath(os.path.join(here, "..", ".."))
        p = os.path.join(repo, "models", "anime_head_detection", "head_detect_v2.0_n_yv11", "model.onnx")
        _HEAD.append(ort.InferenceSession(p, providers=["CPUExecutionProvider"]))
    return _HEAD[0]


def head_box(rgb):
    """The biggest anime head at 0.365 or more, as (x0, y0, x1, y1, score); None when none is found."""
    import cv2
    here = os.path.dirname(os.path.abspath(__file__))
    if not os.path.exists(os.path.join(here, "..", "..", "models", "anime_head_detection",
                                       "head_detect_v2.0_n_yv11", "model.onnx")):
        return None
    h, w = rgb.shape[:2]
    z = 640.0 / max(h, w)
    r = cv2.resize(rgb, (int(w * z), int(h * z)), interpolation=cv2.INTER_AREA)
    c = np.full((640, 640, 3), 114, np.uint8)
    c[:r.shape[0], :r.shape[1]] = r
    x = (c[:, :, ::-1].astype(np.float32) / 255.0).transpose(2, 0, 1)[None]
    s = _head_session()
    o = s.run(None, {s.get_inputs()[0].name: x})[0][0].T          # 8400 x 5: x, y, w, h, logit
    conf = 1.0 / (1.0 + np.exp(-o[:, 4]))
    keep = conf >= 0.365
    if not keep.any():
        return None
    box = np.concatenate([o[keep, :2] - o[keep, 2:4] / 2.0, o[keep, :2] + o[keep, 2:4] / 2.0,
                          conf[keep, None]], 1)
    idx = cv2.dnn.NMSBoxes(box[:, :4].tolist(), box[:, 4].tolist(), 0.365, 0.45)
    if not len(idx):
        return None
    best = max(np.array(idx).ravel(), key=lambda i: box[i, 4])
    x0, y0, x1, y1 = box[best, :4] / z
    return (max(0.0, x0), max(0.0, y0), min(float(w), x1), min(float(h), y1), float(box[best, 4]))


_HAND = []
_DINO = []
_BODY_A = []


def picture_kind(rgb):
    """Step 2a's decision: is the FROM a photo or an illustration? Drawings have hard inked edges and stronger colour,
    photos are soft and muted (measured 2026-12-10: drawings 1,257-3,958 Laplacian variance and 33-45 saturation, photos
    550-666 and 21-23). Returns the kind and the two measurements, so the card can show why."""
    import cv2
    im = cv2.resize(rgb, (256, 256), interpolation=cv2.INTER_AREA)
    grey = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
    edge = float(cv2.Laplacian(grey, cv2.CV_32F).var())
    sat = float(cv2.cvtColor(im, cv2.COLOR_RGB2HSV)[..., 1].mean())
    return ("illustration" if (edge > 900.0 and sat > 27.0) else "photo"), edge, sat


def finders(rgb):
    """2a picks all three finders for the picture's kind and queues them: one for the face, one for the body, one for
    the hands. An illustration takes illustration finders, a photo takes photo finders."""
    kind, edge, sat = picture_kind(rgb)
    if kind == "illustration":
        out = {"kind": kind, "edge": edge, "sat": sat,
               "face": "anime head finder (deepghs) with the anime face finder (hysts)",
               "body": "anime pose finder (Stax124 RTMPose-x, 1,278 illustrations)",
               "hands": "anime hand finder (deepghs, hand_detect_v1.0_s)"}
    else:
        out = {"kind": kind, "edge": edge, "sat": sat,
               "face": "photo face finder (insightface)",
               "body": "photo pose finder (DWPose whole-body)",
               "hands": "photo hand points, DWPose whole-body"}
    return out


def _hand_session():
    """The anime hand detector (deepghs, openrail, ONNX), made once."""
    if not _HAND:
        import onnxruntime as ort
        here = os.path.dirname(os.path.abspath(__file__))
        repo = os.path.abspath(os.path.join(here, "..", ".."))
        p = os.path.join(repo, "models", "anime_hand_detection", "hand_detect_v1.0_s", "model.onnx")
        _HAND.append(ort.InferenceSession(p, providers=["CPUExecutionProvider"]))
    return _HAND[0]


def hand_boxes(rgb, threshold=0.395):
    """Every anime hand at the maker's own threshold, as (x0, y0, x1, y1, score), left to right."""
    import cv2
    here = os.path.dirname(os.path.abspath(__file__))
    if not os.path.exists(os.path.join(here, "..", "..", "models", "anime_hand_detection",
                                       "hand_detect_v1.0_s", "model.onnx")):
        return []
    h, w = rgb.shape[:2]
    z = 640.0 / max(h, w)
    r = cv2.resize(rgb, (int(w * z), int(h * z)), interpolation=cv2.INTER_AREA)
    c = np.full((640, 640, 3), 114, np.uint8)
    c[:r.shape[0], :r.shape[1]] = r
    x = (c[:, :, ::-1].astype(np.float32) / 255.0).transpose(2, 0, 1)[None]
    s = _hand_session()
    o = s.run(None, {s.get_inputs()[0].name: x})[0][0].T
    conf = 1.0 / (1.0 + np.exp(-o[:, 4]))
    keep = conf >= threshold
    if not keep.any():
        return []
    box = np.concatenate([o[keep, :2] - o[keep, 2:4] / 2.0, o[keep, :2] + o[keep, 2:4] / 2.0,
                          conf[keep, None]], 1)
    idx = cv2.dnn.NMSBoxes(box[:, :4].tolist(), box[:, 4].tolist(), threshold, 0.45)
    if not len(idx):
        return []
    out = []
    for i in np.array(idx).ravel():
        x0, y0, x1, y1 = box[i, :4] / z
        out.append((max(0.0, x0), max(0.0, y0), min(float(w), x1), min(float(h), y1), float(box[i, 4])))
    return sorted(out, key=lambda b: b[0])


def head_seed(head, w, h):
    """A person box worked out from the face finder's head box: the head sits at the top of a body about five heads
    tall, so this is a body-shaped box round her, not a box round everything solid."""
    x0, y0, x1, y1 = [float(v) for v in head[:4]]
    hh = max(y1 - y0, 8.0)
    cx = (x0 + x1) / 2.0
    half = 1.55 * hh
    return (max(0.0, cx - half), max(0.0, y0 - 0.30 * hh), min(float(w), cx + half), min(float(h), y1 + 4.3 * hh))


def _body_a(rgb, seed=None):
    """The anime pose finder (Stax124, Apache-2.0, ONNX): her largest person, 17 COCO joints as (x, y, score). The face
    finder's head box seeds the crop when the person detector finds nobody."""
    import cv2
    here = os.path.dirname(os.path.abspath(__file__))
    repo = os.path.abspath(os.path.join(here, "..", ".."))
    d = os.path.join(repo, "models", "pose_illustration")
    if not os.path.exists(os.path.join(d, "anime-pose-rtmpose-x-v1.onnx")):
        return None
    if not _BODY_A:
        import onnxruntime as ort
        _BODY_A.append(ort.InferenceSession(os.path.join(d, "person_detect_v1.3_s.onnx"),
                                            providers=["CPUExecutionProvider"]))
        _BODY_A.append(ort.InferenceSession(os.path.join(d, "anime-pose-rtmpose-x-v1.onnx"),
                                            providers=["CPUExecutionProvider"]))
    person, keypoints = _BODY_A[0], _BODY_A[1]
    im = Image.fromarray(rgb)
    mean, std = np.array([123.675, 116.28, 103.53]), np.array([58.395, 57.12, 57.375])
    scale = 640 / max(im.size)
    width, height = round(im.width * scale), round(im.height * scale)
    left, top = (640 - width) // 2, (640 - height) // 2
    canvas = Image.new("RGB", (640, 640), (114, 114, 114))
    canvas.paste(im.resize((width, height), Image.BILINEAR), (left, top))
    pixels = np.asarray(canvas, np.float32).transpose(2, 0, 1)[None] / 255
    output = person.run(None, {person.get_inputs()[0].name: pixels})[0][0]
    keep = output[4] >= 0.324
    if keep.any():
        x, y, w, h = output[:4, keep]
        boxes = (np.stack([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 1) - [left, top, left, top]) / scale
        boxes = boxes.clip(0, [im.width, im.height] * 2)
    elif seed is not None:
        boxes = np.asarray([seed], np.float32)
    else:
        return None
    best = None
    for index in np.argsort(-output[4, keep]):
        box = boxes[index]
        centre = (box[:2] + box[2:]) / 2
        bw, bh = (box[2:] - box[:2]) * 1.25
        step = max(bw / 288, bh / 384)
        co = (step, 0, centre[0] - 144.5 * step + 0.5, 0, step, centre[1] - 192.5 * step + 0.5)
        crop = im.transform((288, 384), Image.AFFINE, co, Image.BILINEAR)
        px = ((np.asarray(crop, np.float32) - mean) / std).transpose(2, 0, 1)[None].astype(np.float32)
        sx, sy = keypoints.run(None, {"input": px})
        px_ = centre[0] + (sx[0].argmax(-1) / 2 - 144) * step
        py_ = centre[1] + (sy[0].argmax(-1) / 2 - 192) * step
        sc = np.minimum(sx[0].max(-1), sy[0].max(-1))
        arr = np.stack([px_, py_, sc], 1)
        if best is None or arr[:, 2].sum() > best[:, 2].sum():
            best = arr
    return best


def body_q(rgb, kind, face=None):
    """The body joints in the whole-body layout this file reads, with its own "sure" line. **The face finder is read
    first**: its head box seeds the person crop for whichever body finder is picked, and its chin and head height give the
    waist and hip their place when the body finder has no hip points. The illustration body finder's 17 COCO joints are
    put into that layout; the hand points stay the hand finder's."""
    q = np.zeros((134, 3), np.float32)
    h, w = rgb.shape[:2]
    seed = head_seed(face["head"], w, h) if (face and face.get("head")) else None
    if kind != "illustration":
        people = _people(rgb, seed)
        if people is None or not len(people):
            return q, (lambda i: False)
        got = np.asarray(max(people, key=lambda p: p[:18, 2].sum()), np.float32)
        q[:min(134, len(got))] = got[:134]
        return q, (lambda i: q[i, 2] >= SURE)
    got = _body_a(rgb, seed)
    if got is None:
        return q, (lambda i: False)
    for a_i, wb_i in ((0, 0), (1, 15), (2, 14), (3, 17), (4, 16), (5, 5), (6, 2), (7, 6), (8, 3),
                      (9, 7), (10, 4), (11, 11), (12, 8), (13, 12), (14, 9), (15, 13), (16, 10)):
        q[wb_i] = got[a_i]
    return q, (lambda i: q[i, 2] >= SURE)


GIRL = None            # the girl of the current scan, set by the step scripts
RULEBOOK = None


def _rulebook():
    global RULEBOOK
    if RULEBOOK is None:
        here = os.path.dirname(os.path.abspath(__file__))
        RULEBOOK = os.path.join(here, "..", "..", "codex", "Fashion_Nude_Rulebook.md")
    return RULEBOOK


ACCESSORY_COLOURS = ("dark red", "white", "red", "purple", "pink", "brown", "blue", "black")


def _accessory_clauses(girl):
    """Her accessory clauses and her hair colour, read from EACH WOMAN'S SPECS."""
    import re
    try:
        text = open(_rulebook(), encoding="cp1252", errors="replace").read()
    except OSError:
        return [], ""
    m = re.search(r"C\d+\.\s*" + re.escape(girl) + r"\b(.*?)(?=\nC\d+\.|\nSummary:)", text, re.S)
    if not m:
        return [], ""
    am = re.search(r"-\s*Accessories:\s*(.+?)(?=\n\s*-\s|\nSummary:)", m.group(1), re.S)
    hair = re.search(r"-\s*Official hair color[^:]*:\s*(.+?)(?=\n\s*-\s|\Z)", m.group(1), re.S)
    clauses = [c.strip() for c in re.split(r";\s*", " ".join(am.group(1).split()))] if am else []
    return clauses, (" ".join(hair.group(1).split()).lower() if hair else "")


def _dino():
    import torch
    from transformers import AutoProcessor, AutoModelForZeroShotObjectDetection
    if not _DINO:
        mid = "IDEA-Research/grounding-dino-tiny"
        _DINO.append((AutoProcessor.from_pretrained(mid),
                      AutoModelForZeroShotObjectDetection.from_pretrained(mid).to("cpu")))
    return _DINO[0]


def _dino_boxes(img, phrase, box_th=0.15, text_th=0.12):
    import torch
    pr, md = _dino()
    inputs = pr(images=img, text=phrase.lower().rstrip(".") + ".", return_tensors="pt").to("cpu")
    with torch.no_grad():
        out = md(**inputs)
    res = pr.post_process_grounded_object_detection(
        out, inputs.input_ids, threshold=box_th, text_threshold=text_th, target_sizes=[img.size[::-1]])[0]
    return [(float(b[0]), float(b[1]), float(b[2]), float(b[3]), float(s)) for b, s in zip(res["boxes"], res["scores"])]


def _patch_med(rgb, x, y, r=6):
    h, w = rgb.shape[:2]
    x, y = int(x), int(y)
    part = rgb[max(0, y - r):min(h, y + r), max(0, x - r):min(w, x + r)].reshape(-1, 3)
    return np.median(part, 0) if part.size else np.array([128.0, 128.0, 128.0])


def _colour_hits(rgb, alpha, zone, colour, skin, hair):
    from scipy import ndimage
    R, G, B = rgb[:, :, 0].astype(int), rgb[:, :, 1].astype(int), rgb[:, :, 2].astype(int)
    if colour == "white":
        m = (R > 205) & (G > 205) & (B > 205) & (alpha > 200)
    elif colour == "red":
        m = (R > 110) & (R - G > 45) & (R - B > 30)
    elif colour == "dark red":
        m = (R > 80) & (R < 195) & (R - G > 35) & (R - B > 20)
    elif colour == "purple":
        m = (R > 110) & (B > 90) & (G < 130) & (R - G > 45) & (B - G > 35)
    else:
        return []
    m = m & (np.sqrt(((rgb.astype(int) - skin) ** 2).sum(2)) > 50) & \
        (np.sqrt(((rgb.astype(int) - hair) ** 2).sum(2)) > 50)
    x0, y0, x1, y1 = [int(v) for v in zone]
    sub = m[max(0, y0):y1, max(0, x0):x1]
    area = max(1, (x1 - x0) * (y1 - y0))
    lab, n = ndimage.label(sub)
    hits = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        if 8 <= len(xs) <= max(200, int(0.25 * area)):
            hits.append((float(xs.mean() + x0), float(ys.mean() + y0), len(xs)))
    return hits


def _place_patches(head):
    hx0, hy0, hx1, hy1 = [float(v) for v in head[:4]]
    hh, hw = max(hy1 - hy0, 8.0), max(hx1 - hx0, 8.0)
    return {"top": (hx0 - 0.30 * hw, hy0 - 0.5 * hh, hx1 + 0.30 * hw, hy0 + 0.35 * hh),
            "left": (hx0 - 0.45 * hw, hy0 - 0.4 * hh, hx0 + 0.5 * hw, hy0 + 0.7 * hh),
            "right": (hx1 - 0.5 * hw, hy0 - 0.4 * hh, hx1 + 0.45 * hw, hy0 + 0.7 * hh),
            "throat": (hx0, hy1 - 0.2 * hh, hx1, hy1 + 0.55 * hh),
            "back": (hx0 - 0.45 * hw, hy0 - 0.3 * hh, hx1 + 0.45 * hw, hy0 + 0.5 * hh)}


def accessory_find(rgb, alpha, face, girl=None):
    """Her accessories, named from C12 and searched with DINO plus a colour fallback inside a place patch from her
    face. One answer per item: seen with a place, not seen, or unread when her landmarks are missing."""
    girl = girl or GIRL
    if not girl:
        return []
    clauses, hair = _accessory_clauses(girl)
    if not clauses:
        return []
    head = (face or {}).get("head")
    zones = _place_patches(head) if head else None
    img = Image.fromarray(np.asarray(rgb, np.uint8))
    eyes = (face or {}).get("eyes")
    if head and eyes:
        skin = _patch_med(np.asarray(rgb), (eyes[0][0] + eyes[1][0]) / 2,
                          (eyes[0][1] + eyes[1][1]) / 2 + 0.30 * (head[3] - head[1]))
        hairref = _patch_med(np.asarray(rgb), (head[0] + head[2]) / 2, head[1] - 0.10 * (head[3] - head[1]))
    else:
        skin = hairref = np.array([128.0, 128.0, 128.0])
    out = []
    for clause in clauses:
        low = clause.lower()
        colour = next((c for c in ACCESSORY_COLOURS if c in low), next((c for c in ACCESSORY_COLOURS if c in hair), ""))
        noun = ("hair clip" if "clip" in low else "bow" if "bow" in low else
                "ribbon" if "ribbon" in low else "accessory")
        side = "left" if "left" in low else "right" if "right" in low else ""
        keys = (["left", "right"] if side else ["top", "left", "right"] if "each side" in low else
                ["throat"] if "throat" in low else ["back"] if "ponytail" in low else ["top"])
        count = 2 if re.search(r"\btwo\b|\bpair\b|each side", low) else 1
        if count == 2 and not side:
            seq = [["left"], ["right"]]          # a pair with no side named sits one on each temple
        else:
            seq = [keys] * count
        for pair_keys in seq:
            keys = pair_keys
            item = {"name": ("%s %s" % (colour, noun)).strip(), "clause": clause, "colour": colour,
                    "kind": noun, "side": side, "where": keys[0], "state": "not read", "place": None,
                    "how": "no face landmarks"}
            if zones:
                box, hit = None, None
                for k in keys:
                    for b in _dino_boxes(img, item["name"]):
                        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                        z = zones[k]
                        if z[0] <= cx <= z[2] and z[1] <= cy <= z[3] and (box is None or b[4] > box[4]):
                            box = b
                    for h in _colour_hits(np.asarray(rgb), alpha, zones[k], colour, skin, hairref):
                        if hit is None or h[2] > hit[2]:
                            hit = h
                if box:
                    item.update(state="seen", place=[(box[0] + box[2]) / 2, (box[1] + box[3]) / 2],
                                how="phrase box %.2f" % box[4])
                elif hit:
                    item.update(state="seen", place=[hit[0], hit[1]], how="colour %d px" % hit[2])
                elif colour:
                    item.update(state="not seen", how="no box, no colour")
                else:
                    item.update(state="not read", how="no colour word")
            out.append(item)
    return out


def hands_into(q, rgb, alpha, sure):
    """The anime hand finder's boxes as points of the two hand ranges. **The face and body results are read first**: a
    box is placed on the arm whose wrist it sits nearest - shoulder, elbow and wrist all come from the body finder, the
    head from the face finder - so the hand does not need a straight shoulder-to-hand line and a box far from every
    wrist is dropped. Returns how many boxes were placed."""
    boxes = hand_boxes(rgb)
    if not boxes:
        return 0
    rows = np.nonzero((alpha > 128).any(1))[0]
    reach = 0.18 * float(rows.max() - rows.min()) if len(rows) else 40.0
    placed = 0
    for lo, hi, wr in ((91, 112, 7), (112, 133, 4)):          # picture left wrist 7, picture right wrist 4
        if not sure(wr):
            continue
        best = None
        for x0, y0, x1, y1, score in boxes:
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            d = float(np.hypot(cx - q[wr, 0], cy - q[wr, 1]))
            if d <= reach and (best is None or d < best[0]):
                best = (d, x0, y0, x1, y1, score)
        if best is None:
            continue
        _, x0, y0, x1, y1, score = best
        pts = np.stack([np.linspace(x0, x1, 7), np.linspace(y0, y1, 3).repeat(7)[:7]], 1)
        pts = np.concatenate([pts, pts[[0, 6, 6, 0]], pts[[0, 0, 6, 6]]])
        for i, k in enumerate(range(lo, min(hi, lo + len(pts)))):
            q[k, :2] = pts[i]
            q[k, 2] = score
        placed += 1
    return placed


def looks_like_drawing(rgb):
    """A drawing or a photo, from the whole picture: drawings have hard inked edges and stronger colour; photos are
    soft and muted (measured 2026-12-10: drawings 1,257-3,958 Laplacian variance and 33-45 saturation, photos 550-666
    and 21-23)."""
    import cv2
    im = cv2.resize(rgb, (256, 256), interpolation=cv2.INTER_AREA)
    grey = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
    edge = float(cv2.Laplacian(grey, cv2.CV_32F).var())
    sat = float(cv2.cvtColor(im, cv2.COLOR_RGB2HSV)[..., 1].mean())
    return edge > 900.0 and sat > 27.0


_ANIME = []


def _anime_read(rgb, box):
    """The 28 anime face points on an enlarged head crop, put back on the picture. Points: 0-4 chin outline, 5-7 left
    brow, 8-10 right brow, 11-16 left eye, 17-22 right eye, 23 nose, 24-27 mouth. None when no face is found."""
    import cv2
    if not _ANIME:
        from anime_face_detector import create_detector
        _ANIME.append(create_detector("yolov3", device="cpu"))
    x0, y0, x1, y1 = box
    crop = np.ascontiguousarray(rgb[y0:y1, x0:x1])
    if crop.size == 0:
        return None
    z = max(512.0 / max(crop.shape[:2]), 1.0)
    big = cv2.resize(crop, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
    preds = _ANIME[0](cv2.cvtColor(big, cv2.COLOR_RGB2BGR))
    if not preds:
        return None
    f = max(preds, key=lambda g: g["bbox"][4])
    if float(f["bbox"][4]) < 0.5:
        return None
    p = np.asarray(f["keypoints"], np.float64)[:, :2].copy()
    p[:, 0] = p[:, 0] / z + x0
    p[:, 1] = p[:, 1] / z + y0
    return p, float(f["bbox"][4])


def _anime_face(rgb, box, w, h):
    got = _anime_read(rgb, box)
    if got is None:
        return None
    p, score = got
    eyes_l, eyes_r = p[11:17].mean(0), p[17:23].mean(0)
    mouth = p[24:28].mean(0)
    nose = p[23]
    fw = float(np.hypot(*(eyes_l - eyes_r)))
    if fw < 4:
        return None
    side = "picture left" if nose[0] - mouth[0] < 0 else "picture right"
    far = "picture right" if side == "picture left" else "picture left"
    skin = _face_skin(rgb, np.full((h, w), 255.0, np.float32))
    xa = int(max(0, min(eyes_l[0], eyes_r[0]) - 0.6 * fw))
    xb = int(min(w, max(eyes_l[0], eyes_r[0]) + 0.6 * fw))
    ya = int(max(0, min(eyes_l[1], eyes_r[1]) - 0.6 * fw))
    yb = int(min(h, max(eyes_l[1], eyes_r[1], mouth[1]) + 0.6 * fw))
    part = rgb[ya:yb, xa:xb]
    near_skin = float((np.sqrt(((part - skin) ** 2).sum(2)) < 40).mean()) if part.size else 1.0
    return {"score": score, "eyes": (tuple(eyes_l), tuple(eyes_r)), "nose": tuple(nose), "mouth": tuple(mouth),
            "far_eye": far, "nose_side": side, "turn": float((nose[0] - mouth[0]) / fw), "fw": fw,
            "skin": near_skin, "box": (xa, ya, xb, yb), "outline": [tuple(v) for v in p[0:5]]}


_FACE = []


def _face_app():
    """insightface's face finder, made once (the checks' own finder)."""
    if not _FACE:
        from insightface.app import FaceAnalysis
        here = os.path.dirname(os.path.abspath(__file__))
        repo = os.path.abspath(os.path.join(here, "..", ".."))
        fa = FaceAnalysis(name="buffalo_l", root=os.path.join(repo, "models", "insightface"),
                          allowed_modules=["detection", "landmark_2f_106"], providers=["CPUExecutionProvider"])
        fa.prepare(ctx_id=-1, det_thresh=0.15, det_size=(1024, 1024))
        _FACE.append(fa)
    return _FACE[0]


def _face_at(app, rgb, box):
    """The face points on one enlarged crop, put back on the picture's own pixels."""
    import cv2
    x0, y0, x1, y1 = box
    crop = np.ascontiguousarray(rgb[y0:y1, x0:x1])
    if crop.size == 0:
        return None
    hit = None
    for target in (512.0, 768.0, 1024.0):
        z = max(target / max(crop.shape[:2]), 1.0)
        big = cv2.resize(crop, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
        faces = app.get(cv2.cvtColor(big, cv2.COLOR_RGB2BGR))
        if faces:
            hit = (faces, z)
            break
    if hit is None:
        return None
    faces, z = hit
    f = max(faces, key=lambda g: (g.bbox[2] - g.bbox[0]) * (g.bbox[3] - g.bbox[1]))
    p = np.asarray(f.landmark_2f_106, np.float64).copy()
    p[:, 0] = p[:, 0] / z + x0
    p[:, 1] = p[:, 1] / z + y0
    return p, float(f.det_score)


def face_read(rgb, alpha, q=None, sure=None):
    """The face or the head, on a crop of its own, enlarged (the user's step 2a split, 2026-12-10). A drawing is read
    with the anime head and face finders, a photo with the photo face finder; the finders' points are put back on the
    picture. A turned-away head still gets its head box, so the crop and the skeleton work, and only the face points are
    missing. Returns None when neither a face nor a head is found."""
    import cv2
    h, w = rgb.shape[:2]
    rows = np.nonzero((alpha > 128).any(1))[0]
    if not len(rows):
        return None
    top, bottom = int(rows.min()), int(rows.max())
    drawing = looks_like_drawing(rgb)
    head = head_box(rgb)

    if drawing:
        if head:
            m = 0.25 * max(head[2] - head[0], head[3] - head[1])
            box = (int(max(0, head[0] - m)), int(max(0, head[1] - m)),
                   int(min(w, head[2] + m)), int(min(h, head[3] + m)))
        else:
            box = (0, top, w, int(top + 0.55 * (bottom - top)))
        got = _anime_face(rgb, box, w, h)
        if got:
            got["mode"] = "drawing"
            got["head"] = head
            return got
        if head:                                    # a head without a visible face: the crop and the skeleton still work
            return {"mode": "head", "head": head, "eyes": None, "score": head[4]}
        return None

    app = _face_app()
    faces = app.get(np.ascontiguousarray(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)))
    found = bool(faces)
    if found:
        f = max(faces, key=lambda g: (g.bbox[2] - g.bbox[0]) * (g.bbox[3] - g.bbox[1]))
        bx0, by0, bx1, by1 = [float(v) for v in f.bbox]
    elif head:
        bx0, by0, bx1, by1 = head[:4]
    elif q is not None and sure is not None and sure(36) and sure(45) and \
            abs(float(q[36, 0]) - float(q[45, 0])) < 0.35 * h:
        ex = (float(q[36, 0]) + float(q[45, 0])) / 2.0
        ey = (float(q[36, 1]) + float(q[45, 1])) / 2.0
        e = max(abs(float(q[36, 0]) - float(q[45, 0])), 12.0)
        bx0, bx1 = ex - 2.2 * e, ex + 2.2 * e
        by0, by1 = ey - 1.8 * e, ey + 2.0 * e
    else:
        bx0, bx1 = 0.0, float(w)
        by0, by1 = float(top), float(top + 0.65 * (bottom - top))
    bw, bh = max(bx1 - bx0, 1.0), max(by1 - by0, 1.0)
    m = max(0.8 * max(bw, bh), 100.0)
    box = (int(max(0, bx0 - m)), int(max(0, by0 - 0.8 * m)),
           int(min(w, bx1 + m)), int(min(h, by1 + m)))
    got = _face_at(app, rgb, box)
    if got is None or got[1] < 0.15:
        for b in ((0, top, w, int(top + 0.75 * (bottom - top))), (0, 0, w, h)):
            got = _face_at(app, rgb, b)
            if got and got[1] >= 0.15:
                break
    if got is None or got[1] < 0.15:
        if head:
            return {"mode": "head", "head": head, "eyes": None, "score": head[4]}
        return None
    p, score = got
    eyes_l, eyes_r = p[33:43].mean(0), p[87:97].mean(0)
    mouth = p[55:71].mean(0)
    nose = p[73:87][int(np.argmax(p[73:87, 1]))]
    fw = float(np.hypot(*(eyes_l - eyes_r)))
    if fw < 6:
        return {"mode": "head", "head": head, "eyes": None, "score": score} if head else None
    out_left, out_right = float(p[0:33, 0].min()), float(p[0:33, 0].max())
    far = "picture right" if (eyes_l[0] - out_left) < (out_right - eyes_r[0]) else "picture left"
    side = "picture left" if nose[0] - mouth[0] < 0 else "picture right"
    skin = _face_skin(rgb, alpha)
    xa = int(max(0, min(eyes_l[0], eyes_r[0]) - 0.6 * fw))
    xb = int(min(w, max(eyes_l[0], eyes_r[0]) + 0.6 * fw))
    ya = int(max(0, min(eyes_l[1], eyes_r[1]) - 0.6 * fw))
    yb = int(min(h, max(eyes_l[1], eyes_r[1], mouth[1]) + 0.6 * fw))
    part = rgb[ya:yb, xa:xb]
    near_skin = float((np.sqrt(((part - skin) ** 2).sum(2)) < 40).mean()) if part.size else 1.0
    return {"mode": "photo", "score": score, "eyes": (tuple(eyes_l), tuple(eyes_r)), "nose": tuple(nose),
            "mouth": tuple(mouth), "far_eye": far, "nose_side": side, "turn": float((nose[0] - mouth[0]) / fw),
            "fw": fw, "skin": near_skin, "box": (xa, ya, xb, yb), "head": head,
            "outline": [tuple(v) for v in p[0:33]]}


def scan_for(rgb, alpha, long_side=1536):
    """One picture's own scan, returned as one record: the kind and finders, the face, the joints with their scores, the
    pose reading, the clip places and the items. Everything after stage 2 reads this record, so the bones and the words
    describe one body."""
    rgb = np.asarray(rgb, np.uint8)
    alpha = np.asarray(alpha, np.float32)
    f = finders(rgb)
    h, w = alpha.shape[:2]
    face = face_read(rgb, alpha)                              # 2b: the face finder runs first
    frame = None
    if face and face.get("head"):
        hb = [float(v) for v in face["head"]]
        hh = max(hb[3] - hb[1], 8.0)
        frame = {"waist_y": hb[3] + 1.55 * hh, "hip_y": hb[3] + 1.95 * hh}
    q, sure = body_q(rgb, f["kind"], face)                     # the body finder reads the face first
    placed = hands_into(q, rgb, alpha, sure) if f["kind"] == "illustration" else 0
    skin = _face_skin(rgb, alpha)
    pose = pose_reading(q, sure, rgb, alpha, w, h, frame, skin)
    pose["kind"] = f["kind"]
    pose["finders"] = f
    pose["hands_placed"] = placed
    if face and face.get("eyes"):
        pose["face"] = "found"
        pose["far_eye"] = face["far_eye"]
        pose["nose_side"] = face["nose_side"]
        pose["mouth_side"] = True
        pose["eye_left"], pose["eye_right"] = face["eyes"]
        pose["nose_y"], pose["mouth_y"] = face["nose"][1], face["mouth"][1]
    if face:
        fp = dict(face)
        if face.get("eyes"):                               # a face turned away can be found with no eyes at all
            fp["eyes"] = [[float(v) for v in e] for e in face["eyes"]]
        else:
            fp.pop("eyes", None)
        for k in ("nose", "mouth", "head", "box"):
            if face.get(k) is not None:
                fp[k] = [float(v) for v in face[k]]
        fp["outline"] = [[float(v) for v in p] for p in face.get("outline", [])]
        pose["face_points"] = fp
        if face.get("head") is not None:
            pose["head_box"] = [float(v) for v in face["head"]]
    items = notice(rgb, alpha, q, sure, pose, None, skin)
    pose["_hide"] = dropped_joints(items)                     # the same map the record keeps, for a fresh scan too
    clips = []
    if f["kind"] == "illustration":
        try:
            clips = [{"x": float(b[0]), "y": float(b[1]), "w": float(b[2] - b[0]),
                      "h": float(b[3] - b[1]), "score": float(b[4])} for b in hand_boxes(rgb)]
        except Exception:                                        # noqa: BLE001
            clips = []
    record = {"kind": f["kind"], "finders": f, "pose": pose, "items": items,
              "q": np.asarray(q, np.float32).tolist(), "face": pose.get("face_points"),
              "clips": clips, "long_side": long_side, "say": [],
              "accessories": accessory_find(rgb, alpha, pose.get("face_points"))}
    return record


def record_add(path, stage, lines):
    """Append what a substep found to the shared record, so every later substep reads every earlier one."""
    try:
        rec = json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        rec = {}
    say = [s for s in rec.get("say", []) if s.get("stage") != stage]
    say.append({"stage": stage, "lines": lines})     # one line per stage, so re-running a stage never doubles it
    rec["say"] = say
    json.dump(rec, open(path, "w", encoding="utf-8"), default=str)


def notice_for(rgb, alpha, long_side=1536):
    """The pose reading and the notice stage, from the one scan (rule C0f-C0j)."""
    rec = scan_for(rgb, alpha, long_side)
    return rec["pose"], rec["items"]


def pose_reading(q, sure, rgb, alpha, w, h, frame=None, skin_c=None):
    """The measured pose. Her face comes from the pose finder's face points; a back-turned body has no usable face, and
    then the head's own place is her only reference and the words say so."""
    out = {}
    eyes = [q[i, :2] for i in (36, 45) if sure(i)]
    nose = q[30, :2] if sure(30) else (np.mean(eyes, 0) if eyes else None)
    mouth = q[48, :2] if sure(48) else None
    out["face"] = "found" if len(eyes) >= 2 else "back or turned far"
    fw = abs(float(eyes[0][0] - eyes[1][0])) if len(eyes) >= 2 else 0.12 * w
    cx = float(np.mean([e[0] for e in eyes])) if eyes else w / 2.0
    out["far_eye"] = None
    if len(eyes) == 2:
        out["far_eye"] = "picture left" if eyes[0][0] < eyes[1][0] else "picture right"
    out["mouth_side"] = bool(mouth is not None)
    out["eye_left"] = tuple(map(float, q[45, :2])) if sure(45) else None
    out["eye_right"] = tuple(map(float, q[36, :2])) if sure(36) else None
    out["nose_y"] = float(nose[1]) if nose is not None else None
    out["mouth_y"] = float(mouth[1]) if mouth is not None else None
    out["nose_side"] = None
    if nose is not None and mouth is not None and abs(float(nose[0] - mouth[0])) >= 3:
        out["nose_side"] = "picture left" if nose[0] < mouth[0] else "picture right"
    out["arms"] = {s: ("shown" if sure(i) else "hidden") for s, i in (("picture left", 5), ("picture right", 2))}
    out["arm_up"] = {}
    for side, sh, wr in (("picture left", 5, 7), ("picture right", 2, 4)):
        if sure(sh) and sure(wr):
            out["arm_up"][side] = bool(q[wr, 1] < q[sh, 1] + 0.25 * (q[11, 1] - q[5, 1] if q[11, 1] > q[5, 1] else 1))
    out["hidden_arm"] = next((s for s, v in out["arms"].items() if v == "hidden"), None)
    out["arm_up_unsure"] = None                          # a raised arm whose wrist the finder lost: judge by the elbow
    torso = float(q[11, 1] - q[5, 1]) if q[11, 1] > q[5, 1] else 200.0
    for side, sh, el, wr in (("picture left", 5, 9, 7), ("picture right", 2, 6, 4)):
        if sure(sh) and sure(el) and not sure(wr) and q[el, 1] < q[sh, 1] + 0.20 * torso:
            out["arm_up_unsure"] = side
            break
    rows = np.nonzero(alpha > 128)[0]
    top, bottom = int(rows.min()), int(rows.max())
    out["waist_bend_side"] = out["hip_edge_side"] = None
    # where the waist and hip sit: between her own shoulders and hips when the body finder has them, else from the face
    # finder's chin and head height, else the plain share of her height (which is her hair and shoes, not her body)
    span = float(bottom - top)
    sh_y = float((q[5, 1] + q[2, 1]) / 2.0) if (sure(5) and sure(2)) else None
    if sure(11) and sure(8):
        hip_y = float((q[11, 1] + q[8, 1]) / 2.0)
        waist_y = (sh_y + 0.55 * (hip_y - sh_y)) if sh_y is not None else hip_y - 0.30 * span
        out["waist_hip_from"] = "her own shoulders and hips"
    elif frame:
        waist_y, hip_y = frame["waist_y"], frame["hip_y"]
        out["waist_hip_from"] = "the head box and her chin"
    else:
        waist_y, hip_y = top + 0.58 * span, top + 0.68 * span
        out["waist_hip_from"] = "her whole height"
    out["waist_y"], out["hip_y"] = int(waist_y), int(hip_y)
    chest = _row_run(alpha > 128, int(waist_y - 0.10 * span))
    if chest[0] is not None:
        i = int(np.argmin(np.abs(chest[0] - cx)))
        ch_l, ch_r = abs(cx - chest[0][i]), abs(chest[1][i] - cx)
        rows_w = [_row_run(alpha > 128, int(waist_y + span * s)) for s in np.arange(-0.06, 0.06, 0.01)]
        rows_w = [r for r in rows_w if r[0] is not None]
        if rows_w:
            narrows = [(abs(cx - r[0][0]), r[1][0] - cx) for r in rows_w]
            nl = min(n[0] for n in narrows)
            nr = min(n[1] for n in narrows)
            if ch_l - nl >= 3 or ch_r - nr >= 3:
                out["waist_bend_side"] = "picture left" if (ch_l - nl) >= (ch_r - nr) else "picture right"
    # the hip edge side comes from her own hip joints when the finder has both; the outline arithmetic is the fallback
    if out["hip_edge_side"] is None and sure(11) and sure(8):
        out["hip_edge_side"] = "picture left" if abs(float(q[11, 0]) - cx) > abs(float(q[8, 0]) - cx) else "picture right"
    hips = [_row_run(alpha > 128, int(hip_y + span * s)) for s in np.arange(-0.07, 0.07, 0.01)]
    hips = [r for r in hips if r[0] is not None]
    if hips and out["hip_edge_side"] is None:
        widest = max(hips, key=lambda r: max(r[1] - r[0]))
        i = int(np.argmax(widest[1] - widest[0]))
        out["hip_edge_side"] = "picture left" if abs(cx - widest[0][i]) > abs(widest[1][i] - cx) else "picture right"
    band = alpha[int(bottom - 0.06 * (bottom - top)):] > 128
    e = np.diff(np.concatenate([[0], band.any(0).astype(int), [0]]))
    out["legs"] = "two legs from the front" if int((e == 1).sum()) >= 2 else "legs together or unseen"
    # her feet: when both shoes show and their pointed ends face the bottom edge, her toes point away from the viewer
    # and her body is turned away (a front body's shoes point towards the viewer or outward)
    foot_band = alpha[int(bottom - 0.05 * (bottom - top)):] > 128
    e2 = np.diff(np.concatenate([[0], foot_band.any(0).astype(int), [0]]))
    s2, t2 = np.nonzero(e2 == 1)[0], np.nonzero(e2 == -1)[0] - 1
    back = False
    if len(s2) == 2:
        narrow = []
        for x0, x1 in zip(s2, t2):
            low = foot_band[:, x0:x1 + 1].any(1)[-1] if (x1 - x0) else False
            last = foot_band[-1, x0:x1 + 1].sum()
            up = foot_band[-max(1, int(0.25 * foot_band.shape[0])):, x0:x1 + 1].any(1).sum()
            narrow.append(last <= 0.6 * max(1, up) and low is not False)
        back = all(narrow)
    out["crotch"] = None                                  # 2h writes the crotch, not the scan
    out["planted"], out["crossed"] = None, False
    if len(s2) == 2:                                     # the lower foot carries her, the higher one is lifted
        info = []
        for x0, x1 in zip(s2, t2):
            rows_i = np.nonzero(foot_band[:, x0:x1 + 1].any(1))[0]
            info.append((int(rows_i.max()) if len(rows_i) else 0, 0.5 * (x0 + x1)))
        if info[0][0] != info[1][0]:
            low, high = max(info), min(info)
            out["planted"] = "picture left" if low[1] < cx else "picture right"
            out["crossed"] = (high[1] - low[1]) * (low[1] - cx) < 0     # the lifted foot on the far side of it
    out["facing"] = "back" if back else ("three-quarter" if out["nose_side"] else "front")
    # a side view was unsayable: the shoulders' own spread against her hip width is the yardstick of a body turned
    # side-on, and until now nothing could reach the word. Read after the hip width below, applied there.
    out["pubic_view"] = "not in view" if back else "in view"      # from behind her mound is hidden by her body
    out["feet_back"] = bool(back)
    # ---- the hip width. The hip is two entries and no body part is ever found from clothing: the row is her skin or
    # it is hidden, and a hidden row is estimated from her hip joints and her face width, the middle of the two.
    out["hip_w"], out["hip_w_state"], out["hip_w_from"] = None, "not read", ""
    run = _row_run(alpha > 128, int(hip_y))
    el, er = (int(run[0].min()), int(run[1].max())) if run[0] is not None else (None, None)
    edges_skin = 0
    if skin_c is not None and el is not None and (er - el) > 0.05 * w:
        for xx in (el + 1, er - 1):
            box = rgb[max(0, int(hip_y) - 2):int(hip_y) + 3, max(0, xx - 1):xx + 2].reshape(-1, 3)
            if box.size and float(np.sqrt(((box - skin_c) ** 2).sum(1)).min()) < 40:
                edges_skin += 1
    if edges_skin == 2:
        out["hip_w"], out["hip_w_state"] = float(er - el), "seen"
        out["hip_w_from"] = "her own two edges at row %d" % int(hip_y)
    else:
        out["hip_w_state"] = "hidden"
        jr = abs(float(q[11, 0] - q[8, 0])) * 2.08 if (sure(8) and sure(11)) else None
        fr = float(fw) * 1.75 if fw else None
        if out["facing"] == "three-quarter":
            jr = jr / 0.819 if jr else None
            fr = fr / 0.819 if fr else None
        elif out["facing"] in ("side", "back"):
            jr = jr / 1.0 if out["facing"] == "back" else None
            fr = fr / 1.0 if out["facing"] == "back" else None
        if jr and fr:
            out["hip_w"] = 0.5 * (jr + fr)
            out["hip_w_from"] = ("under her clothing: her hip joints x 2.08 = %.0f pixels and her face x 1.75 = "
                                 "%.0f pixels, the middle of the two" % (jr, fr))
        elif jr or fr:
            out["hip_w"] = jr or fr
            out["hip_w_from"] = ("under her clothing: %s alone" % ("her hip joints x 2.08" if jr else "her face x 1.75"))
        else:
            out["hip_w_from"] = ("she is turned too far to carry a width" if out["facing"] == "side"
                                 else "no sure hip points and no face width")
    if (out.get("facing") in ("back", "three-quarter") and sure(2) and sure(5) and out.get("hip_w")
            and abs(q[2, 0] - q[5, 0]) < 0.6 * float(out["hip_w"])):
        out["facing"] = "side"                               # the pair has collapsed onto itself: one side is behind
    out["turn_side"] = out["nose_side"] or out["far_eye"]
    out["_cx"], out["_fw"], out["_top"], out["_bottom"] = cx, fw, top, bottom
    return out


def skeleton_photo(q, sure, pose, parts, size_w, size_h, clothes_mask=None, src_w=960, src_h=1080, face=None,
                    bones=None):
    """Her pose on plain grey: the face from the pose finder, neck/shoulders/hips/knees/ankles from her outline, the
    shown arm on the outline and the hidden arm behind the back. The place points are in the FROM's own pixels, so they
    are scaled by the FROM's size, not by a fixed 960 x 1080."""
    img = Image.new("RGB", (size_w, size_h), (235, 235, 235))
    d = ImageDraw.Draw(img)
    zx, zy = size_w / float(src_w), size_h / float(src_h)
    pts = {}
    for i in (0, 14, 15, 16, 17, 30, 36, 45, 48):
        if sure(i):
            pts[i] = (q[i, 0] * zx, q[i, 1] * zy)
    if face and face.get("eyes"):                      # the face finder's own points, not the pose finder's guesses
        for i, pt in ((45, face["eyes"][0]), (36, face["eyes"][1]), (30, face["nose"]), (48, face["mouth"])):
            pts[i] = (pt[0] * zx, pt[1] * zy)
        if face.get("outline"):
            for i, k in ((14, 1), (15, 2), (16, 3), (17, 4)):
                pts[i] = (face["outline"][k][0] * zx, face["outline"][k][1] * zy)
    elif face and face.get("head"):
        hx0, hy0, hx1, hy1, _s = face["head"]
        pts[0] = (((hx0 + hx1) / 2) * zx, ((hy0 + hy1) / 2) * zy)
        for i, (fx, fy) in ((14, (0.3, 0.1)), (15, (0.7, 0.1)), (16, (0.15, 0.9)), (17, (0.85, 0.9))):
            pts[i] = ((hx0 + fx * (hx1 - hx0)) * zx, (hy0 + fy * (hy1 - hy0)) * zy)
    if pose.get("facing") == "back" and pose.get("turn_side"):
        # her head is turned back over her shoulder: her face dots go to that side of her head, so the control reads a
        # turned head and not a face looking straight out
        side = 1 if pose["turn_side"].endswith("right") else -1
        for i in list(pts):
            pts[i] = (pts[i][0] + side * 0.28 * pose["_fw"] * zx, pts[i][1])
    cx, fw, top, bottom = pose["_cx"], pose["_fw"], pose["_top"], pose["_bottom"]
    chin_y = max([pts[i][1] / zy for i in pts if i in (48, 30)] or [top + 0.2 * (bottom - top)])
    chin = (cx, chin_y + 0.02 * (bottom - top))
    neck = (cx, chin[1] + 0.06 * (bottom - top))
    pts[1] = (neck[0] * zx, neck[1] * zy)
    # the recorded hip row and width, the mound's own row over the joint row when one was seen, and only when the
    # record has neither the plain shares. Nothing is measured off her clothing: the width is the record's own.
    y = int(pose.get("mound_y") or pose.get("hip_y") or 0) or int(top + 0.70 * (bottom - top))
    half = 0.5 * float(pose.get("hip_w") or 0.60 * fw)
    hip = (y, cx - half, cx + half)
    pts[8], pts[11] = (hip[2] * zx, y * zy), (hip[1] * zx, y * zy)
    if sure(2) and sure(5):                                  # the pose finder's own shoulders are the true ones
        pts[5], pts[2] = (q[5, 0] * zx, q[5, 1] * zy), (q[2, 0] * zx, q[2, 1] * zy)
        sy = int((q[5, 1] + q[2, 1]) / 2)
        sl, sr = q[5, 0], q[2, 0]
    else:
        sy = int(chin[1] + 1.0 * fw)
        # the row at the shoulders is her hair: take the width from her hips instead, so the arms do not hang inward
        half = 0.40 * (hip[2] - hip[1])
        sl, sr = cx - half, cx + half
        pts[5], pts[2] = (sl * zx, sy * zy), (sr * zx, sy * zy)
    # a collapsed pair is her real reading, not a fault: in three dimensions one point is behind the other. Keep the
    # pair collapsed and push the deltoid out only a little, instead of stretching it to a share of her hips.
    # the recorded places go in as they are: no deltoid push, no stretch to her hips, no hip clamping. An overlapping
    # pair is her reading and is accepted; the words carry the body instead (test 1).
    hide = set(pose.get("_hide") or ())                      # the joints the drop answers took off the map
    shw = abs(pts[2][0] - pts[5][0])
    for side, sh, el, wr, sign in (("picture right", 2, 3, 4, 1), ("picture left", 5, 6, 7, -1)):
        hidden = pose.get("hidden_arm") == side
        ey = (sy + hip[0]) / 2.0
        if sure(sh + 1) and sure(sh + 2):                      # the pose finder saw the elbow and the wrist
            el, wr = q[sh + 1, :2], q[sh + 2, :2]
        elif sure(sh + 1):
            el = q[sh + 1, :2]
            wr = ((cx + sign * 0.10 * (hip[2] - hip[1])) if hidden else
                  ((sr if sign > 0 else sl) - sign * 8), hip[0] + 0.04 * (bottom - hip[0]))
        else:
            el = ((cx + sign * 0.18 * (hip[2] - hip[1])) if hidden else
                  ((sr if sign > 0 else sl) - sign * 8), ey)
            wr = ((cx + sign * 0.10 * (hip[2] - hip[1])) if hidden else
                  ((sr if sign > 0 else sl) - sign * 8), hip[0] + 0.04 * (bottom - hip[0]))
        pts[sh + 1] = (el[0] * zx, el[1] * zy)
        pts[sh + 2] = (wr[0] * zx, wr[1] * zy)
    band = parts["body"][int(bottom - 0.05 * (bottom - top)):]
    e = np.diff(np.concatenate([[0], band.any(0).astype(int), [0]]))
    cols = sorted(zip(np.nonzero(e == 1)[0], np.nonzero(e == -1)[0] - 1), key=lambda c: c[0])[:2]
    if len(cols) == 1:
        (x0, x1), mid = cols[0], (cols[0][0] + cols[0][1]) // 2
        cols = [(x0, mid), (mid, x1)]
    for i, (x0, x1) in enumerate(cols):
        x = (x0 + x1) / 2.0
        pts[9 if i == 0 else 12] = (x * zx, (hip[0] + 0.55 * (bottom - hip[0])) * zy)
        pts[10 if i == 0 else 13] = (x * zx, (bottom - 0.02 * (bottom - top)) * zy)
    if pose.get("crossed") and pose.get("planted") and 10 in pts and 13 in pts:
        near, far = (10, 13) if pose["planted"].endswith("left") else (13, 10)   # the cross stays at the ankles
        pts[far] = (pts[near][0] + 0.25 * (pts[far][0] - pts[near][0]), pts[far][1])
    limbs = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13)]
    f, cxs, cys = 1.0, size_w / 2.0, size_h * 0.5           # no margin shrink: the bones sit on her, ankles on the shoes
    pts = {i: (cxs + (p[0] - cxs) * f, cys + (p[1] - cys) * f) for i, p in pts.items()}
    for a, b in limbs:
        if a in pts and b in pts and not (a in hide or b in hide):
            d.line([pts[a], pts[b]], fill=(20, 20, 20), width=max(5, int(7 * (zx + zy) / 2)))
            if bones is not None:                        # the same bones, in the picture's own pixels, for the record
                bones.append({"kind": "line", "width": max(2, int(7 * (zx + zy) / 2)),
                              "points": [[round(float(pts[a][0]) / zx, 2), round(float(pts[a][1]) / zy, 2)],
                                         [round(float(pts[b][0]) / zx, 2), round(float(pts[b][1]) / zy, 2)]],
                              "fill": [255, 30, 30]})
    for i, out_x in ((10, 6), (13, -6)):                     # her feet: a short stub, toes round to her front
        if i in pts:
            ty = min(pts[i][1] + 0.045 * size_h, size_h - 2.0)
            d.line([pts[i], (pts[i][0] + out_x, ty)], fill=(20, 20, 20),
                   width=max(5, int(7 * (zx + zy) / 2)))
    for i, p in pts.items():
        if i in hide:
            continue                                         # a hidden joint keeps no dot at all
        r = max(4, int(5 * (zx + zy) / 2))
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(20, 20, 20))
    return img


def skeleton_draw(q, sure, pose, parts, size_w, size_h, clothes_mask=None, src_w=960, src_h=1080, face=None,
                  bones=None):
    """Her pose on plain grey, drawn ONLY from the stage 2 record: knees and ankles are the recorded points, so no outline strip, no cross rule and no foot stubs. The face from the pose finder, neck/shoulders/hips/knees/ankles from her outline, the
    shown arm on the outline and the hidden arm behind the back. The place points are in the FROM's own pixels, so they
    are scaled by the FROM's size, not by a fixed 960 x 1080."""
    img = Image.new("RGB", (size_w, size_h), (235, 235, 235))
    d = ImageDraw.Draw(img)
    zx, zy = size_w / float(src_w), size_h / float(src_h)
    pts = {}
    for i in (0, 14, 15, 16, 17, 30, 36, 45, 48):
        if sure(i):
            pts[i] = (q[i, 0] * zx, q[i, 1] * zy)
    if face and face.get("eyes"):                      # the face finder's own points, not the pose finder's guesses
        for i, pt in ((45, face["eyes"][0]), (36, face["eyes"][1]), (30, face["nose"]), (48, face["mouth"])):
            pts[i] = (pt[0] * zx, pt[1] * zy)
        if face.get("outline"):
            for i, k in ((14, 1), (15, 2), (16, 3), (17, 4)):
                pts[i] = (face["outline"][k][0] * zx, face["outline"][k][1] * zy)
    elif face and face.get("head"):
        hx0, hy0, hx1, hy1, _s = face["head"]
        pts[0] = (((hx0 + hx1) / 2) * zx, ((hy0 + hy1) / 2) * zy)
        for i, (fx, fy) in ((14, (0.3, 0.1)), (15, (0.7, 0.1)), (16, (0.15, 0.9)), (17, (0.85, 0.9))):
            pts[i] = ((hx0 + fx * (hx1 - hx0)) * zx, (hy0 + fy * (hy1 - hy0)) * zy)
    if pose.get("facing") == "back" and pose.get("turn_side"):
        # her head is turned back over her shoulder: her face dots go to that side of her head, so the control reads a
        # turned head and not a face looking straight out
        side = 1 if pose["turn_side"].endswith("right") else -1
        for i in list(pts):
            pts[i] = (pts[i][0] + side * 0.28 * pose["_fw"] * zx, pts[i][1])
    cx, fw, top, bottom = pose["_cx"], pose["_fw"], pose["_top"], pose["_bottom"]
    chin_y = max([pts[i][1] / zy for i in pts if i in (48, 30)] or [top + 0.2 * (bottom - top)])
    chin = (cx, chin_y + 0.02 * (bottom - top))
    neck = (cx, chin[1] + 0.06 * (bottom - top))
    pts[1] = (neck[0] * zx, neck[1] * zy)
    # the recorded hip row and width, the mound's own row over the joint row when one was seen, and only when the
    # record has neither the plain shares. Nothing is measured off her clothing: the width is the record's own.
    y = int(pose.get("mound_y") or pose.get("hip_y") or 0) or int(top + 0.70 * (bottom - top))
    half = 0.5 * float(pose.get("hip_w") or 0.60 * fw)
    hip = (y, cx - half, cx + half)
    pts[8], pts[11] = (hip[2] * zx, y * zy), (hip[1] * zx, y * zy)
    if sure(2) and sure(5):                                  # the pose finder's own shoulders are the true ones
        pts[5], pts[2] = (q[5, 0] * zx, q[5, 1] * zy), (q[2, 0] * zx, q[2, 1] * zy)
        sy = int((q[5, 1] + q[2, 1]) / 2)
        sl, sr = q[5, 0], q[2, 0]
    else:
        sy = int(chin[1] + 1.0 * fw)
        # the row at the shoulders is her hair: take the width from her hips instead, so the arms do not hang inward
        half = 0.40 * (hip[2] - hip[1])
        sl, sr = cx - half, cx + half
        pts[5], pts[2] = (sl * zx, sy * zy), (sr * zx, sy * zy)
    for i, sign in ((5, -1), (2, 1)):                        # the deltoid lies out past the joint point
        pts[i] = (pts[i][0] + sign * 0.5 * fw * zx, pts[i][1])
    shw = abs(pts[2][0] - pts[5][0])
    if shw < 0.8 * (hip[2] - hip[1]):                        # the finder put them on the hair: use her hips' width
        mid, half = cx, 0.4 * (hip[2] - hip[1])
        pts[5], pts[2] = ((mid - half) * zx, pts[5][1]), ((mid + half) * zx, pts[2][1])
        shw = abs(pts[2][0] - pts[5][0])
    hw = abs(pts[8][0] - pts[11][0])
    if hw > 1.5 * shw:                                       # hips never run away from the shoulders her body gave
        mid, hw2 = (pts[8][0] + pts[11][0]) / 2.0, 1.5 * shw / 2.0
        pts[8], pts[11] = (mid - hw2, pts[8][1]), (mid + hw2, pts[11][1])
    elif hw < 0.85 * shw:                                    # ... and never narrow to nothing
        mid, hw2 = (pts[8][0] + pts[11][0]) / 2.0, 0.85 * shw / 2.0
        pts[8], pts[11] = (mid - hw2, pts[8][1]), (mid + hw2, pts[11][1])
    for side, sh, el, wr, sign in (("picture right", 2, 3, 4, 1), ("picture left", 5, 6, 7, -1)):
        hidden = pose.get("hidden_arm") == side
        ey = (sy + hip[0]) / 2.0
        if sure(sh + 1) and sure(sh + 2):                      # the pose finder saw the elbow and the wrist
            el, wr = q[sh + 1, :2], q[sh + 2, :2]
        elif sure(sh + 1):
            el = q[sh + 1, :2]
            wr = ((cx + sign * 0.10 * (hip[2] - hip[1])) if hidden else
                  ((sr if sign > 0 else sl) - sign * 8), hip[0] + 0.04 * (bottom - hip[0]))
        else:
            el = ((cx + sign * 0.18 * (hip[2] - hip[1])) if hidden else
                  ((sr if sign > 0 else sl) - sign * 8), ey)
            wr = ((cx + sign * 0.10 * (hip[2] - hip[1])) if hidden else
                  ((sr if sign > 0 else sl) - sign * 8), hip[0] + 0.04 * (bottom - hip[0]))
        pts[sh + 1] = (el[0] * zx, el[1] * zy)
        pts[sh + 2] = (wr[0] * zx, wr[1] * zy)
    for i in (9, 10, 12, 13):                                 # knees and ankles are the recorded points
        if sure(i):
            pts[i] = (q[i, 0] * zx, q[i, 1] * zy)
    hide = set(pose.get("_hide") or ())                       # the joints the drop answers took off the map
    limbs = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13)]
    f, cxs, cys = 1.0, size_w / 2.0, size_h * 0.5           # no margin shrink: the bones sit on her, ankles on the shoes
    pts = {i: (cxs + (p[0] - cxs) * f, cys + (p[1] - cys) * f) for i, p in pts.items()}
    for a, b in limbs:
        if a in pts and b in pts and not (a in hide or b in hide):
            d.line([pts[a], pts[b]], fill=(20, 20, 20), width=max(5, int(7 * (zx + zy) / 2)))
            if bones is not None:                        # the same bones, in the picture's own pixels, for the record
                bones.append({"kind": "line", "width": max(2, int(7 * (zx + zy) / 2)),
                              "points": [[round(float(pts[a][0]) / zx, 2), round(float(pts[a][1]) / zy, 2)],
                                         [round(float(pts[b][0]) / zx, 2), round(float(pts[b][1]) / zy, 2)]],
                              "fill": [255, 30, 30]})
    for i, p in pts.items():
        if i in hide:
            continue                                         # a dropped joint keeps no dot at all
        r = max(4, int(5 * (zx + zy) / 2))
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(20, 20, 20))
    return img


_S = []


def _seg():
    """sansclothes loaded from its file, for the clothing model's part numbers (the same model the checks use)."""
    if _S:
        return _S[0]
    import importlib.util
    import os
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    repo = os.path.abspath(os.path.join(here, "..", ".."))
    app = os.path.join(os.path.dirname(repo), "app_cabinet", "comfyui")
    for p in (app, repo):
        if p not in sys.path:
            sys.path.insert(0, p)
    spec = importlib.util.spec_from_file_location(
        "sansclothes", os.path.join(repo, "custom_nodes", "freedom_picture_conversion", "sansclothes.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _S.append(mod)
    return mod


def clothes(rgb, alpha, skin, size_w, size_h):
    """Her clothes area: the clothing model's cloth parts, plus the white-blue socks and shoes, inside her outline."""
    body = alpha > 128
    rows = np.nonzero(body.any(1))[0]
    t, b = int(rows.min()), int(rows.max())
    rgb8 = np.asarray(Image.fromarray(rgb.clip(0, 255).astype(np.uint8)))
    lab = _seg()._labels(Image.fromarray(rgb8))
    sockish = (rgb.min(2) > 205) & (rgb[:, :, 2] >= rgb[:, :, 0] - 6)
    cloth = np.isin(lab, (4, 5, 6, 7, 8, 17)) | sockish
    m = body & cloth
    m[: int(t + 0.09 * (b - t))] = False                     # her head and hair
    m = ndimage.binary_closing(m, np.ones((9, 9)))
    m = ndimage.binary_opening(m, np.ones((5, 5)))
    m = ndimage.binary_fill_holes(m) & body
    im = Image.fromarray((m * 255).astype(np.uint8)).resize((size_w, size_h), Image.NEAREST)
    keep = Image.fromarray(((~m) * 255).astype(np.uint8)).resize((size_w, size_h), Image.NEAREST)
    return im, keep


def _unread(name):
    return "%s cannot be read from this picture" % name


NOSHOW = ("unseen", "not seen", "hidden")     # every tag that means "this part must not be painted"


def dropped_joints(items):
    """Every joint a dropped part takes off the map, in map order. The drop answers are the source: 2b writes the eye's
    and the ear's, 2f the arm's, and the drawer takes the numbers from here so nothing is worked out twice."""
    out = set()
    for name, info in (items or {}).items():
        if name.startswith("drop, "):
            out |= set((info or {}).get("joints") or ())
    return sorted(out)


def drops(items):
    """Every dropped part, in the steps' own order, as (part, place) from its own answer."""
    order = {n: i for i, (_, names) in enumerate(OWNS) for n in names}
    names = sorted((n for n in (items or {}) if n.startswith("drop, ")), key=lambda n: order.get(n, 999))
    return [(n[len("drop, "):], str(((items.get(n) or {}).get("why") or "")).split(" - ")[0]) for n in names]


def noshows(items):
    """Every answer tagged as not showing, as "name tag - reason", in the steps' own order (B20). Nothing is left out:
    B20 makes each of 3b and 3c list the whole set in its own words and its own record lines."""
    order = {}
    for stage, names in OWNS:
        for n in names:
            order.setdefault(n, len(order))
    out = []
    for name in sorted(items, key=lambda k: order.get(k, 999)):
        info = items.get(name) or {}
        if info.get("state") not in NOSHOW:
            continue
        why = (info.get("why") or "").strip()
        step = next((st for st, names in OWNS if name in names), "")
        out.append((step + " " if step else "") + "%s %s" % (name, info["state"])
                   + (" - " + why if why and why != "-" else ""))
    return out


def pose_clauses(pose, items):
    """The four clauses of her pose, each built only from the answers that own it: head, shoulders, hips, feet. A
    collapsed pair of points means one part is behind the other, so the words name the side and never claim a level or
    a spread nothing measured (B21)."""
    def st(name):
        return (items.get(name) or {}).get("state", "not read")

    out = []
    side = str((items.get("turn side") or {}).get("why") or pose.get("turn_side") or "")
    if "picture left" in side:
        out.append("Her head is turned to the picture left: her nose points that way and her far eye is on that side.")
    elif "picture right" in side:
        out.append("Her head is turned to the picture right: her nose points that way and her far eye is on that side.")
    else:
        out.append("Her head is straight: %s."
                   % ((items.get("turn side") or {}).get("why") or "no side could be read"))

    out.append("Her near shoulder is %s and her far shoulder is %s."
               % ("shown" if st("near shoulder") == "seen" else st("near shoulder"),
                  "hidden by the turn" if st("far shoulder") == "not seen" else st("far shoulder")))

    bits = []
    hh, hw = items.get("hip height") or {}, items.get("hip width") or {}
    bits.append("her hip joints sit at %s" % (hh.get("why") or hh.get("state") or "no row"))
    if hw.get("state") in NOSHOW:
        bits.append("the width across her hips is %s by her clothing and is estimated from her joints and her face "
                    "width" % hw["state"])
    else:
        bits.append("the width across her hips is %s" % hw.get("state", "not read"))
    bits.append("her near hip and near thigh are %s" % st("near hip"))
    bits.append("her far hip and far thigh are %s" % st("far hip"))
    out.append("For her hips: %s." % "; ".join(bits))

    if st("hair length") == "seen":
        places = [t for k, t in (("hair over face", "lies over her face"), ("hair over shoulder", "lies over a shoulder"),
                                 ("hair over breast", "lies over a breast"), ("hair down the back", "falls down her back"))
                  if (items.get(k) or {}).get("state") == "seen"]
        bits = "%s and %s" % ((items.get("hair colour") or {}).get("why") or "her colour",
                               (items.get("hair length") or {}).get("why") or "to her shoulder")
        side = (items.get("hair side") or {}).get("why")
        if side and side != "down the back":
            bits += ", falling on %s" % side
        out.append("Her hair is %s%s." % (bits, ("; it " + " and ".join(places)) if places else ""))
        if (items.get("hair direction") or {}).get("state") == "seen":
            out.append("Its masses are %s." % (items["hair direction"].get("why") or "as the card shows"))
        why_str = str((items.get("hair strands") or {}).get("why") or "")
        n_str = int(why_str.split()[0]) if why_str and why_str.split()[0].isdigit() else 0
        if n_str:
            out.append("%d loose strands hang free of it." % n_str)

    if drops(items):
        out.extend(compensations(pose, items))

    planted, crossed = pose.get("planted"), pose.get("crossed")
    for pair in ("near", "far"):
        toes = items.get("%s toes" % pair) or {}
        heel = items.get("%s heel" % pair) or {}
        for part, word in (("toes", "are"), ("heel", "is")):
            info = items.get("%s %s on the ground" % (pair, part)) or {}
            if info.get("state") != "seen":
                out.append("Her %s %s %s %s." % (pair, part, word,
                                                 "behind her" if info.get("state") == "not seen" else "not read"))
        pinfo = items.get("%s foot pointing" % pair) or {}
        if pinfo.get("state") != "seen":
            out.append("Her %s foot pointing %s." % (pair, "is behind her" if pinfo.get("state") == "not seen"
                                                     else "cannot be read"))
        if toes.get("state") == "seen":
            t_on = (items.get("%s toes on the ground" % pair) or {}).get("state")
            h_on = (items.get("%s heel on the ground" % pair) or {}).get("state")
            t_why = str((items.get("%s toes on the ground" % pair) or {}).get("why") or "")
            line = "Her %s toes are %s" % (pair, "raised" if "raised" in t_why else "down on the ground")
            if heel.get("state") == "seen":
                h_why = str((items.get("%s heel on the ground" % pair) or {}).get("why") or "")
                line += " and her %s heel is %s" % (pair, "raised" if "raised" in h_why else "down on the ground")
            p_dir = items.get("%s foot pointing" % pair) or {}
            if p_dir.get("state") == "seen":
                line += ", the foot pointing %s degrees" % str(p_dir.get("why") or "").split()[0]
            out.append(line + ".")
    if planted:
        other = "picture right" if planted == "picture left" else "picture left"
        out.append("Her weight is on her straight %s leg, planted; her %s leg is %s, that foot off the ground, its "
                   "heel up." % (planted, other, "bent and crossed behind it" if crossed else "bent"))
    else:
        out.append("Her feet stay as they are in picture 1.")
    return out


def compensations(pose, items):
    """One sentence for every part the map dropped: its place, from that part's own drop answer, then its do-not. A
    dropped part is never drawn, so the words must say both where it is and that it stays out of view."""
    return ["Her %s is %s; nothing of it comes past her outline." % (part, place) for part, place in drops(items)]


def record_skeleton(rec, points_path, size_w, size_h, bones=None):
    """The skeleton drawn from the record alone, her saved points exactly as they are and every dropped joint left off
    the map. 3b's card and 4b's control picture both come from here, so what the paint is handed is the map the steps
    drew - never a fresh reading."""
    pose = dict(rec.get("pose") or {})
    pose["_hide"] = dropped_joints(rec.get("items") or {})
    q = np.asarray(rec["q"], np.float32)
    alpha = np.asarray(Image.open(json.load(open(points_path, encoding="utf-8"))["picture"]).convert("RGBA").split()[3])
    h, w = alpha.shape
    parts = {"body": alpha > 128}
    sure = lambda i: q[i, 2] >= SURE                      # noqa: E731
    if (rec.get("kind") or pose.get("kind")) == "illustration":
        return skeleton_draw(q, sure, pose, parts, size_w, size_h, None, w, h, rec.get("face"), bones=bones)
    return skeleton_photo(q, sure, pose, parts, size_w, size_h, None, w, h, rec.get("face"))


HAIR_CUT_SCALE = 768            # the long side the cut runs at; 768 kept about twice the thin strands of 250


def hair_capture(rgb, alpha, pose, face, clothes=None, boxes=None, scale=HAIR_CUT_SCALE, clips_in_background=True):
    """Her hair, captured from her own picture without a learned model.

    Seeds: colour bunches of her crown and the hair masses beside her head. Sure background: outside her outline, her
    clothes, her face skin and the clip boxes. A low-resolution grabCut in mask mode grows the seeds; K-means keeps the
    bunches that match her hair after the paper's brightness and colour-band tests; anything not connected to the crown
    survives only if it runs with the strand direction; small specks go, small holes fill; a guided filter mattes the
    edge band. Returns (soft mask 0..1, facts)."""
    import cv2
    from scipy import ndimage
    from skimage.feature import structure_tensor, structure_tensor_eigenvalues
    from skimage.color import rgb2lab

    h, w = alpha.shape
    out = {"seeds": 0, "cut_px": 0, "kept_clusters": 0, "orphans_kept": 0, "specks": 0, "holes": 0,
           "boxes_cut": 0, "scale": scale}
    if face is None or not face.get("head"):
        return np.zeros((h, w), np.float32), out
    hx0, hy0, hx1, hy1 = [int(v) for v in face["head"][:4]]
    hh, hw = max(8, hy1 - hy0), max(8, hx1 - hx0)

    # 1. seeds: the crown band's own colours, and the masses beside her head
    crown = np.zeros_like(alpha)
    crown[max(0, hy0):min(h, hy0 + int(0.45 * hh)), max(0, hx0):min(w, hx1)] = True
    crown &= alpha
    side = np.zeros_like(alpha)
    side[max(0, hy0):min(h, hy1 + int(0.6 * hh)), max(0, hx0 - int(1.2 * hw)):min(w, hx1 + int(1.2 * hw))] = True
    side &= alpha
    if crown.sum() < 40:
        return np.zeros((h, w), np.float32), out
    lab = rgb2lab(rgb.astype(np.float32) / 255.0)
    band = lab[crown]
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5)
    _, labels, centres = cv2.kmeans(band.reshape(-1, 3).astype(np.float32), 3, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    dist = [np.linalg.norm(lab - c, axis=2) for c in centres]
    nearest = np.argmin(np.stack(dist), axis=0)
    seeds = (nearest != -1) & side & (np.min(np.stack(dist), axis=0) < 22)     # near a bunch of HER crown
    seeds &= alpha
    out["seeds"] = int(seeds.sum())
    if seeds.sum() < 50:
        return np.zeros((h, w), np.float32), out

    # 2. sure background: outside her, her clothes, her face skin, the clip boxes
    skin = np.zeros_like(alpha)
    if face.get("eyes"):
        xs = [e[0] for e in face["eyes"]]
        ys = [e[1] for e in face["eyes"]] + [face.get("mouth", [0, hy1])[1]]
        fw = max(10.0, abs(xs[0] - xs[1]))
        skin = np.zeros_like(alpha)
        skin[int(max(0, min(ys) - 0.35 * fw)):int(min(h, max(ys) + 0.35 * fw)),
             int(max(0, min(xs) - 0.4 * fw)):int(min(w, max(xs) + 0.4 * fw))] = True
        skin &= alpha
    bg = (~alpha) | skin
    if clothes is not None:
        cl = np.asarray(clothes)
        if cl.shape != alpha.shape:                        # the clothes mask arrives at the working size
            cl = cv2.resize((cl > 128).astype(np.uint8) * 255, (w, h), interpolation=cv2.INTER_NEAREST)
        bg |= (cl > 128)
    if boxes:
        m = np.zeros_like(alpha)
        for b in boxes:
            x0, y0, x1, y1 = [int(v) for v in b[:4]]
            m[max(0, y0):min(h, y1), max(0, x0):min(w, x1)] = True
        out["boxes_cut"] = int((m & alpha).sum())
        if clips_in_background:
            bg |= m
    bg &= ~seeds

    # 3. the cut, small, in mask mode, then back up
    z = float(scale) / float(max(h, w))
    sw, sh = max(32, int(round(w * z))), max(32, int(round(h * z)))
    small = lambda m: cv2.resize(m.astype(np.uint8) * 255, (sw, sh), interpolation=cv2.INTER_NEAREST)
    gc = np.full((sh, sw), cv2.GC_PR_BGD, np.uint8)
    gc[small(seeds) > 0] = cv2.GC_FGD
    gc[small(bg) > 0] = cv2.GC_BGD
    gc[small(~alpha) > 0] = cv2.GC_BGD
    img_small = cv2.resize(rgb.astype(np.uint8), (sw, sh), interpolation=cv2.INTER_AREA)
    bgm, fgm = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(img_small, gc, None, bgm, fgm, 5, cv2.GC_INIT_WITH_MASK)
    except cv2.error:
        pass
    cut = cv2.resize(np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8),
                     (w, h), interpolation=cv2.INTER_NEAREST) > 0
    cut &= alpha
    out["cut_px"] = int(cut.sum())
    if cut.sum() < 50:
        return np.zeros((h, w), np.float32), out

    # 4. K-means on the cut: keep the bunches near her hair, with the paper's brightness and colour-band tests
    cutlab = lab[cut]
    _, lab2, cent2 = cv2.kmeans(cutlab.reshape(-1, 3).astype(np.float32), 3, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    Y = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])
    keep = np.zeros(3, bool)
    hairL = float(np.median(lab[seeds][:, 0]))
    hairY = float(np.median(Y[seeds]))
    flat, ycut = lab2.ravel(), Y[cut]
    for i, c in enumerate(cent2):
        mine = flat == i
        if not mine.any():
            continue
        if c[0] <= hairL + 8 and float(np.median(ycut[mine])) < 1.35 * (hairY + 6):
            keep[i] = True
    if not keep.any():
        keep[int(np.argmin([c[0] for c in cent2]))] = True
    out["kept_clusters"] = int(keep.sum())
    kept = np.zeros_like(cut)
    kept[cut] = keep[lab2.ravel()]                     # the labels only cover the cut pixels

    # 5. connectivity to the crown, plus the strand-direction test for pieces that are not joined
    lab_img, num = ndimage.label(kept)
    if not num:
        return np.zeros((h, w), np.float32), out
    core = int(np.bincount(lab_img[seeds], minlength=num + 1)[1:].argmax()) + 1
    last = kept.copy()
    Arr = structure_tensor(cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(float), sigma=2, order="rc")
    l1, l2 = structure_tensor_eigenvalues(Arr)           # the larger and the smaller eigenvalue
    coher = (l1 - l2) / (l1 + l2 + 1e-6)
    yes = np.zeros(num + 1, bool)
    yes[core] = True
    for i in range(1, num + 1):
        if i == core:
            continue
        piece = lab_img == i
        if piece.sum() < 12:
            continue
        if (ndimage.binary_dilation(piece, np.ones((5, 5))) & (lab_img == core)).any():
            yes[i] = True
        elif float(np.median(coher[piece])) > 0.55:           # a strand that runs with its neighbours
            yes[i] = True
            out["orphans_kept"] += 1
    kept = yes[lab_img]

    # 6. specks out, small holes in
    lab_img, num = ndimage.label(kept)
    sizes = ndimage.sum(kept, lab_img, range(1, num + 1))
    for i, sz in enumerate(sizes, 1):
        if sz < 0.0004 * w * h:
            kept[lab_img == i] = False
            out["specks"] += 1
    holes = ndimage.binary_fill_holes(kept) & ~kept
    hl, hn = ndimage.label(holes)
    if hn:
        hs = ndimage.sum(holes, hl, range(1, hn + 1))
        for i, sz in enumerate(hs, 1):
            if sz < 0.0004 * w * h:
                kept[hl == i] = True
                out["holes"] += 1

    # 7. the matte: soft edges with a guided filter over the edge band
    soft = cv2.ximgproc.guidedFilter(cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2BGR).astype(np.float32),
                                     (kept.astype(np.float32) * 255), 9, 60.0)
    soft = np.clip(soft / 255.0, 0.0, 1.0)
    soft[~alpha] = 0.0
    return soft.astype(np.float32), out


def words(pose, items):
    """What this picture must show and must hide, one sentence per notice item (rules C0f-C0j, C13-C15). Every item is
    said both ways: seen -> where it shows, not seen -> hidden or out of view, not read -> cannot be read. The picture
    creator gets this list as its pose words; the checks compare the output's own scan with it."""
    out = []

    def st(name):
        return (items.get(name) or {}).get("state", "not read")

    def put(name, seen, unseen, unread):
        state = st(name)
        out.append(seen if state == "seen" else (unseen if state == "not seen" else unread))

    said = str((items.get("turn side") or {}).get("why") or pose.get("turn_side") or "")
    far = "picture left" if "picture left" in said else ("picture right" if "picture right" in said else "")
    facing = pose.get("facing") or "front"

    if st("lying") == "seen":
        out.append("She is lying down, her body across the picture.")
    elif st("sitting") == "seen":
        out.append("She is sitting, her knees up near her hips.")
    elif st("sitting") == "not read" or st("lying") == "not read":
        out.append(_unread("whether she is standing, sitting or lying") + ".")
    else:
        out.append("She is standing upright.")

    if facing == "side":
        out.append("She is seen from her side: one shoulder, one hip and one leg stand in front of the other, and her "
                   "back is towards us. Paint her edge-on, not square to the viewer.")
        out.extend(pose_clauses(pose, items))
    elif facing == "back":
        out.append("Her BODY IS TURNED AWAY FROM THE VIEWER: her back and her buttocks face the viewer. Paint her from "
                   "behind, not from the front, and keep her face on the cheek turned to us. Her whole bare back is "
                   "visible. Both breasts sit inside her outline; no "
                   "breast projects past it and the far one does not show. If the gap between her legs shows any of her "
                   "pubic hair, it is only a small, closely trimmed tuft, no wider than her mound.")
        out.extend(pose_clauses(pose, items))
    if pose.get("turn_side") and facing == "three-quarter":
        out.append("She is turned three-quarters to the %s of the picture." % far)
    if far and facing != "front" and facing != "back":
        out.append("Her head is turned to the %s of the picture: her nose points that way and her far eye is on that "
                   "side." % far)

    put("crop", "The picture crops her: her outline runs out of the frame.",
        "Her whole body fits in the picture, with room around it.", _unread("whether the picture crops her") + ".")

    # the far side and what the turn hides, part by part (rule C15)
    put("far eye",
        ("The eye on the %s of the picture is the far eye, close to the edge of her face." % far if far else
         "The far eye is close to the edge of her face."),
        "Her far eye is hidden by the turn.", _unread("her far eye") + ".")
    put("far ear", "Her far ear shows at the edge of her head.",
        "Her far ear is hidden by the turn.", _unread("her far ear") + ".")
    near_side = "picture right" if far == "picture left" else "picture left"
    for tag, side in (("near", near_side), ("far", far)):
        for joint in ("shoulder", "elbow", "wrist"):
            put("%s %s" % (tag, joint),
                "Her %s %s is shown." % (tag, joint),
                "Her %s %s is hidden by the turn." % (tag, joint),
                _unread("her %s %s" % (tag, joint)) + ".")
        put("%s hand" % tag,
            ("Her near hand shows, with every finger whole, fully inside the picture." if tag == "near"
             else "Her far hand is shown, fully inside the picture."),
            "Her %s hand is hidden by the turn." % tag,
            _unread("her %s hand" % tag) + ".")
    if facing == "back" and st("near hand") != "seen":
        out.append("Her near hand is up at her chin, her fingers curled.")
    for tag in ("near", "far"):
        for part in ("hip", "thigh"):
            put("%s %s" % (tag, part),
                "Her %s %s is shown." % (tag, part),
                "Her %s %s is hidden by the turn." % (tag, part),
                _unread("her %s %s" % (tag, part)) + ".")

    for side, up in (pose.get("arm_up") or {}).items():
        if up:
            out.append("Her arm on the %s of the picture is bent up, her hand up near her chin." % side.split()[-1])
    if pose.get("arm_up_unsure") and not any((pose.get("arm_up") or {}).values()):
        out.append("Her arm on the %s of the picture is bent up, her hand up near her chin."
                   % pose["arm_up_unsure"].split()[-1])
    if pose.get("waist_bend_side"):
        out.append("Her waist bends inward on the %s of the picture." % pose["waist_bend_side"].split()[-1])
    if pose.get("hip_edge_side"):
        out.append("Her hip and buttock edge bulges out on the %s of the picture." % pose["hip_edge_side"].split()[-1])
    if pose["legs"].startswith("two"):
        out.append("Both her legs show, her bare heels at the bottom of the picture." if facing == "back" else
                   "Both her legs show at the bottom of the picture.")
    else:
        out.append("Her legs stay as they are in picture 1.")
    if pose.get("planted"):
        other = "picture right" if pose["planted"] == "picture left" else "picture left"
        if pose.get("crossed"):
            out.append("Her weight is on her straight %s leg, planted; her %s leg is bent and crossed behind it, that "
                       "foot off the ground, its heel up." % (pose["planted"], other))
        else:
            out.append("Her weight is on her straight %s leg, planted." % pose["planted"])

    if facing == "back":
        put("far breast", "Both her breasts show as soft edges; no nipple is painted on their front.",
            "Both her breasts show only as soft edges or not at all; no nipple is painted on their front.",
            _unread("her far breast") + ".")
    elif facing == "side":
        put("far breast",
            "Only the breast on the near side shows, as a silhouette on her outline; the far breast is hidden and "
            "carries no nipple.",
            "Only the breast on the near side shows, as a silhouette on her outline; the far breast is hidden and "
            "carries no nipple.", _unread("her far breast") + ".")
    else:
        put("far breast",
            ("Because she is turned, the breast on the turned-away side shows only its outer curve, and the nipple's "
             "outline sits on that curve; the breast that faces the picture front carries the nipple."
             if facing == "three-quarter" else "Both her breasts face the viewer; the nipple is drawn on the front of each."),
            "Both her breasts face the viewer; the nipple is drawn on the front of each.",
            _unread("her far breast") + ".")

    put("mouth", "Her mouth stays as it is in picture 1, slightly open.",
        "Her mouth is hidden from behind.", _unread("her mouth") + ".")
    put("hair over face", "Hair lies over her face.",
        "No hair lies over her face.", _unread("whether hair lies over her face") + ".")
    chin = str((items.get("chin down / up") or {}).get("why") or "")
    put("chin down / up", "Her chin is %s." % ("down" if "down" in chin else "up"),
        "Her chin is level.", _unread("whether her chin is down or up") + ".")

    put("mound", "Her mound is in view; her pubic hair is drawn on it.",
        ("Her mound is out of view from this angle." if facing == "back" else
         "The picture crops her at the hips: her mound and her pubic hair are out of view, so none is drawn."),
        _unread("her mound") + ", so no pubic hair is drawn.")

    hw = items.get("hip width") or {}
    if hw.get("state") in NOSHOW:
        out.append("The width across her hips is %s by her clothing; it is taken from her hip joints and her face "
                   "width, and the card gives both figures and the middle." % hw["state"])
    elif hw.get("state") == "not read":
        out.append(_unread("the width across her hips") + ".")
    cr = items.get("crotch") or {}
    if cr.get("state") in NOSHOW:
        out.append("Her crotch is %s, so no crotch line is drawn and the working stays on the card." % cr["state"])
    elif cr.get("state") == "not read":
        out.append(_unread("her crotch") + ".")

    return " ".join(s[0].upper() + s[1:] if s else s for s in out)


class FreedomPoseMap:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"image": ("IMAGE",), "long_side": ("INT", {"default": 1536, "min": 512, "max": 4096})},
                "optional": {}}

    RETURN_TYPES = ("IMAGE", "MASK", "MASK", "STRING", "STRING")
    RETURN_NAMES = ("skeleton", "clothes", "keep", "pose_words", "pose_json")
    FUNCTION = "map_pose"
    CATEGORY = "freedom/pose"

    def map_pose(self, image, long_side=1536):
        im = _tensor_to_rgba(image)
        w, h = im.size
        z = long_side / float(max(w, h))
        sw, sh = (int(round(w * z / 8.0)) * 8, int(round(h * z / 8.0)) * 8)
        rgb = _white(im)
        alpha = np.asarray(im.split()[3], np.float32)
        skin = _face_skin(rgb, alpha)
        body = alpha > 128
        rec = scan_for(rgb.astype(np.uint8), alpha, long_side)      # one scan, used for bones and words alike
        pose, items = rec["pose"], rec["items"]
        q = np.asarray(rec["q"], np.float32)
        sure = lambda i: q[i, 2] >= SURE                            # noqa: E731
        cl, keep = clothes(rgb, alpha, skin, sw, sh)
        drawer = skeleton_draw if pose.get("kind") == "illustration" else skeleton_photo
        skel = drawer(q, sure, pose, {"body": body}, sw, sh, cl, w, h, pose.get("face_points"))
        if pose.get("facing") == "back":
            # the skeleton alone reads as a front view whatever the words say: on a back-turned body the control image
            # also carries her own back's outline (buttocks, shoulder line) as a soft grey body behind the bones. It is
            # shrunk to the same margin as the bones, so the painter leaves space below her feet.
            sil = Image.new("RGB", (sw, sh), (255, 255, 255))
            body_small = Image.fromarray(((body) * 255).astype(np.uint8)).resize((sw, sh), Image.NEAREST)
            bw, bh = sw, sh
            body_small = body_small.resize((bw, bh), Image.NEAREST)
            ox, oy = 0, 0
            sil.paste(Image.new("RGB", (bw, bh), (150, 150, 150)), (ox, oy), body_small)
            lines = Image.eval(skel.convert("L"), lambda v: 255 if v < 80 else 0)
            sil.paste(skel, (0, 0), lines)
            skel = sil
        text = words(pose, items)
        pub = dict(pose)
        return (torch.from_numpy(np.asarray(skel, np.float32)[None] / 255.0),
                torch.from_numpy(np.asarray(cl, np.float32)[None] / 255.0),
                torch.from_numpy(np.asarray(keep, np.float32)[None] / 255.0),
                text, json.dumps({"pose": {k: v for k, v in pub.items() if not k.startswith("_")},
                                  "notice": items}, default=str))


NODE_CLASS_MAPPINGS = {"FreedomPoseMap": FreedomPoseMap}
NODE_DISPLAY_NAME_MAPPINGS = {"FreedomPoseMap": "Pose map - reading, skeleton, clothes, words"}
