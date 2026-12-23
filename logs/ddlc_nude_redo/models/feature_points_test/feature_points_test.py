"""Feature-points test: on a copy-from picture, finds each body part's four outer pixels - its top-most, bottom-most,
left-most and right-most pixel - and maps each to its distance from the picture's left, right, top and bottom edges.
Body parts: each eye, the nose, the mouth (its two corners are its left-most and right-most pixel), each shoulder, each
hand with its fingers (fully open, PARTIALLY OPEN or fisted; its visible fingertips or knuckles and the web spaces
between them), the outer edge of each breast, the waistline (the narrowest part of her waist) and her hips. Ordered by
the user on 2026-12-03 as an experiment in place of the stencil step; the four pixels, orphans, side angles and fingers
by the user on 2026-12-04 (Q290 = 1, "a check build for the rulebook checks"; Q291 = 2). History and purpose:
feature_points_test_history.md.

    python feature_points_test.py <copy-from picture.png> [<out name>]

The user's rules for this process (2026-12-04):
1. Each body part's outermost upper, lower, left and right pixel (four pixels per part), each mapped against the
   picture's edges.
2. If one of a pair is missing (a second eye, hand, shoulder, mouth corner or breast), the partner that is there is
   "orphaned".
3. The map then says that the woman is likely posing at a side angle.
4. At a side angle, the orphaned part's own four outer pixels are mapped as usual.
5. Each hand (or the one hand that shows) is judged fully open, PARTIALLY OPEN or fisted; a partly open hand is said
   loudly (in capitals). An open or partly open hand maps the outermost pixel of every VISIBLE fingertip and the web
   space between each two neighbouring fingers; a fisted hand maps its visible knuckles and the web spaces between
   them. Both alongside the hand's own outer pixels.
Parts are named by the side of the picture they are on (picture left, picture right): on a drawing the woman's own left
and right cannot be told for certain.

How each part is found (the numbers below the imports are Claude's):
- The pose finder (DWPose, the same one the save step uses) gives rough points for her face, shoulders, arms, hands and
  hips. They only say WHERE to look.
- Eyes, nose, mouth: her face is the biggest piece of face-skin colour above her shoulders; the "mark" pixels are the
  ones inside its outline whose colour is far from her skin and from her hair. Two marks side by side in the upper face
  are her eyes; when only one is found it is an orphaned eye. A mouth corner that lies on the edge of her visible face
  (hair or a hand over it) is cut off.
- Shoulders: her pixels, hair left out by colour, within SHOULDER_REACH of her shoulder width round the pose finder's
  shoulder point. The top and outer pixels follow her outline; the lower and inner ones are where that circle stops.
- Hands: her pixels round the pose finder's hand points, her sleeve's colour left out.
- Fingers: the pose finder gives 21 points per hand (the wrist, then four per finger: knuckle, two joints, tip). A
  finger is curled when the pose finder's tip point lies deep inside her hand (tucked in, TIP_INSIDE), otherwise straight,
  bent or curled by how far its tip reaches from the wrist compared with its knuckle (FINGER_STRAIGHT, FINGER_CURLED).
  Every visible finger but the thumb curled = fisted (a fist's thumb lies along it), all straight = fully open,
  anything else = PARTIALLY OPEN. A fingertip is visible
  when the pose finder is sure of it and her hand's pixels reach it; its pixel is the hand pixel farthest from the palm's
  middle near the tip point. A web space is the deepest notch in the hand's outline (the gap between the outline and the
  rubber band round it) between two neighbouring fingers. On a fist (the pose finder's knuckle points bunch together
  there) the knuckles are the bumps on the front of the fist's own outline, the part farthest from her wrist, and the
  web spaces the deepest notches between neighbouring bumps.
- Waistline: the narrowest straight line across her body between halfway down from her shoulders to her hips and near
  her hips, tilted up to TILT degrees; her arms (round the pose finder's arm lines) and hair left out. Both ends must
  reach the background; a side hidden by an arm or hair means not found.
- Breasts' outer edge: on each side, her outline from just below her shoulders down to her waistline; the stretch that
  bulges out past the straight line from its top to its bottom is the breast's outer edge. An outline hidden by an arm
  or hair there means not found.
- Hips: the longest line across her outline through the pose finder's two hip points, tilted up to TILT degrees and
  moved up to 0.05 of her torso length.
Writes <name>.points.json (every part's four pixels, each hand's fingers - their state, fingertips or knuckles and web
spaces - and every pixel's distances), <name>.points.png (the picture with every part marked: four dots and a box per
part, white dots for fingertips and knuckles, small squares for web spaces), <name>.sheet.jpg (the same, with the face
and hands enlarged) and <name>.map.png (the map: those pixels alone on an empty frame the size of the picture, a guide
from each pixel to the four edges, and the table of distances, each hand's fingers, orphans and side-angle notes).

    python feature_points_test.py run <name>

The natsuki-only words-only run: Qwen gets v05's words and pictures as a normal run does, and the map as its own mask
layers (Q292 = 1, "its own layer like a mask, not part of the image"): one black-and-white layer per kind of part, each
with its own words that steer Qwen only inside it. Qwen never sees the map as a picture. Writes <name>.mask_<part>.png
(each layer), <name>.to.png (Qwen's picture), <name>.from_mask_to.jpg (the copy-from picture, the mask layers with
their four pixels, and Qwen's picture side by side) and <name>.run_settings.json.

    python feature_points_test.py ways <name> [way ...]

Every mask function three ways (WAYS: Conditioning Set Mask, Set Latent Noise Mask, Differential Diffusion, Image
Composite Masked, inpainting, and Qwen's own mask given as picture 2), each built from the map only, on the same
picture, seed and words; each result is measured by this same mapper and compared with the copy-from picture (how far
every mapped part moved, and her hands). Writes into ways/. A way already done is not run again.

    python feature_points_test.py combo <name> <test> [test ...]

Ways 3b and 6c together: Differential Diffusion on her body area from the map holds where she is, and picture 2
(picture 1 with red circles round her eyes, mouth, hands, head and pubic place) carries her hair; her pubic hair comes
from words only; each test's settings in combo/tests.json; each result measured by the mapper and by the words-only
checks 5, 6 and 11 (the wig check paused, as for every run of this test). Writes into combo/."""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(REPO, "custom_nodes", "comfyui_controlnet_aux", "src"))
POSE = os.path.join(REPO, "custom_nodes", "comfyui_controlnet_aux", "ckpts", "yzd-v", "DWPose")

FACE = 24                       # where the pose finder's 68 face points start in its 134 points
LHAND, RHAND = 92, 113          # its two hands, 21 points each
MARK = 70                       # a pixel this far from her face skin's colour (0-441) is part of a mark
SKIN = 60                       # a pixel this close to her face skin's colour is skin (hands)
HAIR = 50                       # a pixel this close to her hair colour is hair, not a mark
SLEEVE = 70                     # a pixel this close to her forearm's colour is her sleeve, not her hand
COLOURS = {"eye": (0, 160, 255), "nose": (255, 140, 0), "mouth": (230, 0, 120), "hand": (140, 60, 255),
           "shoulder": (0, 150, 150), "breast": (200, 90, 0), "waistline": (120, 120, 0), "hips": (255, 40, 40)}
KIND_ORDER = ("eye", "nose", "mouth", "shoulder", "hand", "breast", "waistline", "hips")
PAIRS = ("eye", "shoulder", "hand", "breast")
SHOULDER_REACH = 0.25           # a shoulder: her pixels this far (in shoulder widths) round the pose finder's point
TILT = 5                        # lines across her body may tilt this many degrees either way
WAIST_FROM, WAIST_TO = 0.5, 0.95  # the waist is looked for from this share of the way from her shoulders to her hips to this
ARM_REACH = 0.13                # pixels this close (in shoulder widths) to the pose finder's arm lines are her arm
BREAST_FROM = 0.15              # the breast search starts this share of her torso length below her shoulder line
BULGE = 0.02                    # outline this far (in shoulder widths) past the straight line from top to bottom bulges
MOUTH_DARK = 25                 # a mouth mark is at least this much darker (0-255, mean of red, green, blue) than her skin
CORNER_EDGE = 0.02              # a mouth corner this close (in face widths) to her face's outline is cut off
SURE = 0.3                      # a pose finder point this sure or more is used
FINGERS = (("thumb", 2, 3, 4), ("index", 5, 6, 8), ("middle", 9, 10, 12), ("ring", 13, 14, 16), ("little", 17, 18, 20))
                                # each finger: the pose finder's knuckle, first joint and tip among the hand's 21 points
FINGER_STRAIGHT = 1.6           # tip this many times as far from the wrist as the knuckle = a straight finger
FINGER_CURLED = 1.15            # ... this many times or less = a curled finger; between = bent
THUMB_STRAIGHT, THUMB_CURLED = 1.35, 1.1   # the same for the thumb, whose tip reaches less far past its knuckle
TIP_NEAR = 0.15                 # a fingertip's pixel lies this far (in hand sizes) round the pose finder's tip point
FIST_FRONT = 0.3                # a fist's front: its outline this close (in hand sizes) to its point farthest from the wrist
KNUCKLE_GAP = 0.12              # knuckles on a fist's outline lie at least this far apart (in hand sizes)
TIP_INSIDE = 0.06               # a tip point this deep (in hand sizes) inside her hand's pixels is a tucked-in finger
WEB_DEPTH = 0.02                # a notch this deep (in hand sizes) in the hand's outline can be a web space
WEB_REACH = 0.15                # ... and lies this close (in hand sizes) to the middle between two knuckle points


def colour_of(label):
    """A part's colour: its kind's colour, darker on the picture's right side."""
    c = COLOURS[label.split(",")[0]]
    return tuple(int(v * 0.7) for v in c) if label.endswith("picture right") else c


def four(ys, xs, w, h):
    """A part's four outer pixels: the top-most, bottom-most, left-most and right-most of its pixels (when several tie,
    the middle one of them), each with its distances from the picture's edges."""
    ys, xs = np.asarray(ys), np.asarray(xs)

    def middle(sel, other):
        o = np.sort(other[sel])
        return o[len(o) // 2]
    top, bottom, left, right = ys.min(), ys.max(), xs.min(), xs.max()
    return {"top": edge_map((middle(ys == top, xs), top), w, h),
            "bottom": edge_map((middle(ys == bottom, xs), bottom), w, h),
            "left": edge_map((left, middle(xs == left, ys)), w, h),
            "right": edge_map((right, middle(xs == right, ys)), w, h)}


def line_pixels(p1, p2):
    n = int(max(abs(p2[0] - p1[0]), abs(p2[1] - p1[1]))) + 1
    return (np.round(np.linspace(p1[1], p2[1], n)).astype(int), np.round(np.linspace(p1[0], p2[0], n)).astype(int))


def colour_far(rgb, ref):
    return np.sqrt(((rgb - np.asarray(ref, np.float32)) ** 2).sum(-1))


def filled_hull(mask):
    """The convex hull of a mask's pixels, as a mask."""
    from matplotlib.path import Path as Outline
    from scipy.spatial import ConvexHull
    ys, xs = np.nonzero(mask)
    pts = np.stack([xs, ys], 1).astype(np.float64)
    try:
        ring = pts[ConvexHull(pts).vertices]
    except Exception:                                   # noqa: BLE001  pixels all in one line: no outline round them
        return mask.copy()
    h, w = mask.shape
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    inside = Outline(ring).contains_points(np.stack([xx.ravel(), yy.ravel()], 1), radius=0.5).reshape(yy.shape)
    out = np.zeros((h, w), bool)
    out[y0:y1 + 1, x0:x1 + 1] = inside
    return out


def face_parts(rgb, alpha, skin, neck_y):
    """Her eyes, nose and mouth as pixel masks, plus her face's outline, width and hair colour. Her face is the biggest
    piece of face-skin colour above her shoulders; the marks are the pixels inside its outline (convex hull) whose
    colour is far from her skin and her hair: whatever the picture has there - an open eye, a closed-eye line, a
    bracket, a dot. The two biggest marks side by side in the upper face are the eyes (one alone is an orphaned eye),
    the biggest mark below them the mouth, and the nose the mark nearest the middle between them (looked for with a
    lower colour step, since a drawn nose is often faint)."""
    h, w = alpha.shape
    rows = np.arange(h)[:, None] < neck_y
    skinlike = (alpha > 128) & (colour_far(rgb, skin) < 40) & rows
    lab, n = ndimage.label(skinlike)
    if n == 0:
        return {}, "no face skin found", None
    face = lab == (1 + int(np.argmax(ndimage.sum(skinlike, lab, range(1, n + 1)))))
    ys, xs = np.nonzero(face)
    fw = float(xs.max() - xs.min())
    hull = filled_hull(face)
    wide = ndimage.binary_dilation(hull, iterations=max(1, int(0.06 * fw)))
    above = rgb[:ys.min(), xs.min():xs.max() + 1][alpha[:ys.min(), xs.min():xs.max() + 1] > 200]
    hair = np.median(above, 0) if len(above) else None
    info = {"hull": hull, "fw": fw, "hair": hair, "mid_x": float(xs.mean())}

    def marks(step, area=None):
        feat = (hull if area is None else area) & (alpha > 128) & (colour_far(rgb, skin) > step)
        if hair is not None:
            feat &= colour_far(rgb, hair) > HAIR            # locks of hair that fall over her face
        lab2, n2 = ndimage.label(feat)
        out = []
        for k in range(1, n2 + 1):
            s = lab2 == k
            if s.sum() >= 4:
                py, px = np.nonzero(s)
                out.append({"mask": s, "area": int(s.sum()), "cx": float(px.mean()), "cy": float(py.mean()),
                            "dark": float(skin_l - rgb[s].mean(1).mean()),
                            "y0": int(py.min()), "y1": int(py.max()), "x0": int(px.min()), "x1": int(px.max())})
        return out

    skin_l = float(np.asarray(skin, np.float32).mean())
    found = marks(MARK)
    found_wide = marks(MARK, wide)
    top, bottom = ys.min(), ys.max()
    upper = sorted([m for m in found if m["cy"] < top + 0.65 * (bottom - top)], key=lambda m: -m["area"])
    eyes = None
    for i, m1 in enumerate(upper):
        for m2 in upper[i + 1:]:
            if abs(m1["cx"] - m2["cx"]) > 0.2 * fw and abs(m1["cy"] - m2["cy"]) < 0.25 * fw:
                eyes = sorted([m1, m2], key=lambda m: m["cx"])
                break
        if eyes:
            break
    parts = {}
    if not eyes:
        if not upper:
            return parts, "no eye found", info
        eyes = [upper[0]]                                   # one eye: the biggest mark in her upper face

    def whole(main, reach_x, reach_y):
        """A part is often drawn in pieces (an eyelash line, the iris, a highlight; a lip line and the opening): every
        mark whose box comes within reach of the main piece's box belongs to it, and so does every pixel inside the
        outline round them all whose colour is far from her skin (an iris coloured like her hair included)."""
        x0, x1 = main["x0"] - reach_x, main["x1"] + reach_x
        y0, y1 = main["y0"] - reach_y, main["y1"] + reach_y
        group = [m for m in found_wide if m["x1"] >= x0 and m["x0"] <= x1 and m["y1"] >= y0 and m["y0"] <= y1]
        union = np.zeros((h, w), bool)
        for m in group:
            union |= m["mask"]
        box = np.zeros((h, w), bool)
        box[int(max(0, y0)):int(y1) + 1, int(max(0, x0)):int(x1) + 1] = True
        union &= box
        return (filled_hull(union) & (alpha > 128) & (colour_far(rgb, skin) > MARK)) | union

    if len(eyes) == 2:
        parts["eye, picture left"] = whole(eyes[0], 0.12 * fw, 0.04 * fw)
        parts["eye, picture right"] = whole(eyes[1], 0.12 * fw, 0.04 * fw)
        mid_x = (eyes[0]["cx"] + eyes[1]["cx"]) / 2
    else:
        side = "picture left" if eyes[0]["cx"] < info["mid_x"] else "picture right"
        parts["eye, " + side] = whole(eyes[0], 0.12 * fw, 0.04 * fw)
        mid_x = info["mid_x"]
    eye_low = max(e["y1"] for e in eyes)
    # the mouth: a mark below her eyes, clearly darker than her skin (a blush is not), the biggest one, counted less the
    # farther it lies to the side of the middle between her eyes (a drawing's blush sits on her cheek)
    below = [m for m in found if m["cy"] > eye_low + 0.1 * fw and abs(m["cx"] - mid_x) < 0.35 * fw
             and m["dark"] >= MOUTH_DARK]
    mouth = max(below, key=lambda m: m["area"] / (1.0 + (abs(m["cx"] - mid_x) / (0.12 * fw)) ** 2)) if below else None
    if mouth:
        parts["mouth"] = whole(mouth, 0.05 * fw, 0.04 * fw)
    stop = mouth["y0"] if mouth else eye_low + 0.4 * fw
    nose = [m for m in marks(25) if eye_low - 0.05 * fw < m["cy"] < stop and m["area"] < 0.01 * fw * fw * 4
            and all(not (e["x0"] <= m["cx"] <= e["x1"]) for e in eyes)
            and (len(eyes) == 1 or eyes[0]["x1"] < m["cx"] < eyes[1]["x0"])]
    if nose:
        parts["nose"] = min(nose, key=lambda m: abs(m["cx"] - mid_x) + 0.5 * abs(m["cy"] - (eye_low + stop) / 2))["mask"]
    return parts, "", info


def hand_pixels(rgb, alpha, pts, skin, sleeve):
    """One hand: round the pose finder's points of the hand, every pixel of her that is not her sleeve's colour (so
    the hand's shading and drawn outline count), grown from her skin-coloured pixels there: the piece that holds most
    of her skin."""
    h, w = alpha.shape
    size = float(np.hypot(*(pts.max(0) - pts.min(0)))) or 20.0
    near = np.zeros((h, w), bool)
    yy, xx = np.mgrid[0:h, 0:w]
    for x, y in pts:
        near |= (xx - x) ** 2 + (yy - y) ** 2 <= (0.5 * size) ** 2
    seed = near & (alpha > 128) & (colour_far(rgb, skin) < SKIN)
    body = near & (alpha > 128)
    if sleeve is not None:
        body &= colour_far(rgb, sleeve) > SLEEVE
    lab, n = ndimage.label(body | seed)
    if n == 0:
        return seed
    counts = ndimage.sum(seed, lab, range(1, n + 1))
    return ndimage.binary_fill_holes(lab == (1 + int(np.argmax(counts))))


def sleeve_colour(rgb, alpha, q, elbow, wrist):
    """The middle colour along her forearm, between the pose finder's elbow and wrist points (her sleeve, or her
    skin when the arm is bare)."""
    if min(q[elbow, 2], q[wrist, 2]) < SURE:
        return None
    pts = [q[elbow, :2] + t * (q[wrist, :2] - q[elbow, :2]) for t in np.linspace(0.2, 0.7, 30)]
    px = [rgb[int(round(y)), int(round(x))] for x, y in pts if alpha[int(round(y)), int(round(x))] > 200]
    return np.median(px, 0) if px else None


def arm_mask(q, shape, reach):
    """Her arms: pixels within reach of the pose finder's shoulder - elbow - wrist lines (OpenPose 2-3-4 and 5-6-7)."""
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    out = np.zeros(shape, bool)
    for a, b in ((2, 3), (3, 4), (5, 6), (6, 7)):
        if min(q[a, 2], q[b, 2]) < SURE:
            continue
        p, r = q[a, :2].astype(np.float32), q[b, :2].astype(np.float32)
        d = r - p
        t = np.clip(((xx - p[0]) * d[0] + (yy - p[1]) * d[1]) / max(float(d @ d), 1e-6), 0, 1)
        out |= (xx - p[0] - t * d[0]) ** 2 + (yy - p[1] - t * d[1]) ** 2 <= reach ** 2
    return out


def finger_scan(mask, pts, w, h):
    """Her fingers on one hand (the user's rule 5): each finger straight, bent or curled, the hand fully open, PARTIALLY
    OPEN or fisted, and the pixels to map: every visible fingertip's outermost pixel and the web spaces between
    neighbouring fingers for an open or partly open hand; the visible knuckles and the web spaces between them for a
    fisted hand. pts: the pose finder's 21 points of this hand (x, y, sureness)."""
    import cv2
    out = {"state": "not judged", "fingers": {}, "tips": {}, "knuckles": {}, "webs": {}, "why": ""}
    if pts[0, 2] < SURE:
        out["why"] = "the pose finder is not sure of the wrist"
        return out
    wrist = pts[0, :2]
    sure_pts = pts[pts[:, 2] >= SURE, :2]
    size = float(np.hypot(*(sure_pts.max(0) - sure_pts.min(0)))) or 20.0
    inside = ndimage.distance_transform_edt(mask)          # how deep each pixel lies inside her hand
    for name, knuckle, joint, tip in FINGERS:
        if min(pts[knuckle, 2], pts[tip, 2]) < SURE:
            out["fingers"][name] = "not visible"
            continue
        tx, ty = int(round(pts[tip, 0])), int(round(pts[tip, 1]))
        if 0 <= tx < w and 0 <= ty < h and inside[ty, tx] > TIP_INSIDE * size:
            out["fingers"][name] = "curled"                 # its tip point lies deep inside her hand: tucked in
            continue
        reach = float(np.hypot(*(pts[tip, :2] - wrist))) / max(float(np.hypot(*(pts[knuckle, :2] - wrist))), 1.0)
        straight, curled = (THUMB_STRAIGHT, THUMB_CURLED) if name == "thumb" else (FINGER_STRAIGHT, FINGER_CURLED)
        out["fingers"][name] = ("straight" if reach >= straight else "curled" if reach <= curled else "bent")
    seen = [v for v in out["fingers"].values() if v != "not visible"]
    four = [out["fingers"][f[0]] for f in FINGERS[1:] if out["fingers"][f[0]] != "not visible"]
    if not seen:
        out["why"] = "no finger the pose finder is sure of"
        return out
    # a fist: every visible finger other than the thumb curled (the thumb of a fist lies along it, not tucked in)
    out["state"] = ("fisted" if four and all(v == "curled" for v in four) else
                    "fully open" if all(v == "straight" for v in seen) else "PARTIALLY OPEN")
    ys, xs = np.nonzero(mask)
    if len(ys) < 10:
        return out
    palm = pts[[0, 5, 9, 13, 17], :2][pts[[0, 5, 9, 13, 17], 2] >= SURE].mean(0)
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    contour = max(cs, key=cv2.contourArea)
    ring = contour[:, 0, :].astype(np.float64)
    notches = []
    hull = cv2.convexHull(contour, returnPoints=False)
    if len(hull) > 3:
        try:
            defects = cv2.convexityDefects(contour, hull)
        except cv2.error:
            defects = None
        if defects is not None:
            for _s, _e, f, depth in np.asarray(defects).reshape(-1, 4):
                if depth / 256.0 >= WEB_DEPTH * size:
                    notches.append(ring[f])
    if out["state"] == "fisted":
        return fist_marks(out, contour, wrist, xs, ys, w, h)
    tip_pts = np.array([pts[f[3], :2] for f in FINGERS])
    own = np.argmin(((xs[:, None] - tip_pts[None, :, 0]) ** 2 + (ys[:, None] - tip_pts[None, :, 1]) ** 2), 1)
    marks = {}                                                # finger name -> the point that stands for it
    for name, knuckle, joint, tip in FINGERS:
        if out["fingers"][name] == "not visible":
            continue
        t = pts[tip, :2]
        i = [f[0] for f in FINGERS].index(name)
        # this finger's own pixels near its tip: nearer its tip point than any other finger's
        near = ((xs - t[0]) ** 2 + (ys - t[1]) ** 2 <= (TIP_NEAR * size) ** 2) & (own == i)
        if not near.any():
            continue                                          # her hand's pixels do not reach this tip: not visible
        far = np.argmax((xs[near] - palm[0]) ** 2 + (ys[near] - palm[1]) ** 2)
        p = (xs[near][far], ys[near][far])
        out["tips"][name] = edge_map(p, w, h)
        marks[name] = np.array(p, np.float64)
    names = [f[0] for f in FINGERS if f[0] in marks]
    notches = [n for n in notches if all(float(np.hypot(*(n - m))) > 3 for m in marks.values())]
    for a, b in zip(names, names[1:]):
        if not notches:
            break
        # the web space: the notch in her hand's outline nearest the middle between the two fingers' knuckle points,
        # no farther from it than the two knuckles are apart (and at least WEB_REACH of her hand size)
        k = dict((f[0], f[1]) for f in FINGERS)
        base = (pts[k[a], :2] + pts[k[b], :2]) / 2.0
        reach = max(float(np.hypot(*(pts[k[a], :2] - pts[k[b], :2]))), WEB_REACH * size)
        best = min(notches, key=lambda n: float(np.hypot(*(n - base))))
        if float(np.hypot(*(best - base))) <= reach:
            out["webs"][a + "-" + b] = edge_map(best, w, h)
            notches = [n for n in notches if n is not best]      # one notch is one web space
    return out


def fist_marks(out, contour, wrist, xs, ys, w, h):
    """A fisted hand's visible knuckles and the web spaces between them, read from her hand's own outline (the pose
    finder's knuckle points bunch together on a drawn fist): the front of the fist is the part of the outline farthest
    from her wrist (within FIST_FRONT of her hand size); its bumps - corners of the rubber band round the outline - at
    least KNUCKLE_GAP apart are the knuckles (up to four, numbered across the fist), and the deepest notch between two
    neighbouring knuckles is their web space."""
    import cv2
    ring = contour[:, 0, :].astype(np.float64)
    size = float(np.hypot(xs.max() - xs.min(), ys.max() - ys.min())) or 20.0
    centre = np.array([xs.mean(), ys.mean()])
    u = centre - wrist
    u = u / max(float(np.hypot(*u)), 1e-6)
    v = np.array([-u[1], u[0]])
    proj, across = (ring - wrist) @ u, (ring - wrist) @ v
    front = proj >= proj.max() - FIST_FRONT * size
    hull = cv2.convexHull(contour, returnPoints=False).ravel()
    bumps = sorted([i for i in hull if front[i]], key=lambda i: -proj[i])
    kept = []
    for i in bumps:                                           # the farthest-out bump first; neighbours too close merge
        if all(abs(across[i] - across[j]) >= KNUCKLE_GAP * size for j in kept):
            kept.append(i)
        if len(kept) == 4:
            break
    kept.sort(key=lambda i: across[i])
    for n, i in enumerate(kept, 1):
        out["knuckles"]["knuckle %d" % n] = edge_map(ring[i], w, h)
    try:
        defects = cv2.convexityDefects(contour, cv2.convexHull(contour, returnPoints=False))
    except cv2.error:
        defects = None
    notches = []
    if defects is not None:
        notches = [(int(f), d / 256.0) for _s, _e, f, d in np.asarray(defects).reshape(-1, 4)
                   if front[f] and d / 256.0 >= WEB_DEPTH * size]
    for n, (a, b) in enumerate(zip(kept, kept[1:]), 1):
        lo, hi = sorted((across[a], across[b]))
        between = [(f, d) for f, d in notches if lo < across[f] < hi]
        if between:
            f = max(between, key=lambda fd: fd[1])[0]
            out["webs"]["knuckles %d-%d" % (n, n + 1)] = edge_map(ring[f], w, h)
    if not kept:
        out["why"] = "no knuckle shows on her fist's outline"
    return out


def walk(mask, c, u):
    """From c along u until mask ends: the last pixel inside, or None when c itself is outside."""
    h, w = mask.shape
    t, last = 0.0, None
    while True:
        p = c + t * u
        x, y = int(round(p[0])), int(round(p[1]))
        if not (0 <= x < w and 0 <= y < h) or not mask[y, x]:
            return last, (x, y)
        last, t = (x, y), t + 0.5


def hip_line(alpha, rh, lh, torso):
    """The longest line inside her outline through her hip area: lines through the middle of her hips, tilted up to
    TILT degrees either way and moved up to 0.05 of her torso length up or down her body."""
    inside = alpha > 128
    mid = (rh + lh) / 2.0
    base = np.arctan2(lh[1] - rh[1], lh[0] - rh[0])
    down = np.array([-np.sin(base), np.cos(base)])
    if down[1] < 0:
        down = -down
    best = None
    for shift in np.linspace(-0.05, 0.05, 11) * torso:
        c = mid + shift * down
        for tilt in np.radians(np.arange(-TILT, TILT + 1, 1)):
            u = np.array([np.cos(base + tilt), np.sin(base + tilt)])
            e1, e2 = walk(inside, c, -u)[0], walk(inside, c, u)[0]
            if e1 is None or e2 is None:
                continue
            length = float(np.hypot(e1[0] - e2[0], e1[1] - e2[1]))
            if best is None or length > best[2]:
                best = (e1, e2, length)
    return best


def waist_line(alpha, body, sm, hm):
    """The narrowest line across her body between WAIST_FROM and WAIST_TO of the way from her shoulders' middle (sm)
    to her hips' middle (hm), square to that way and tilted up to TILT degrees. Both ends must reach the background
    (not stop at her arm or hair). Returns (end 1, end 2, length, t) or None, and why not."""
    axis = hm - sm
    base = np.arctan2(axis[1], axis[0]) + np.pi / 2
    best, hidden = None, 0
    for t in np.linspace(WAIST_FROM, WAIST_TO, 23):
        c = sm + t * axis
        if not body[int(round(c[1])), int(round(c[0]))]:
            continue
        for tilt in np.radians(np.arange(-TILT, TILT + 1, 1)):
            u = np.array([np.cos(base + tilt), np.sin(base + tilt)])
            (e1, n1), (e2, n2) = walk(body, c, -u), walk(body, c, u)
            outside = [not (0 <= x < alpha.shape[1] and 0 <= y < alpha.shape[0]) or alpha[y, x] <= 128 for x, y in (n1, n2)]
            if not all(outside):
                hidden += 1
                continue
            length = float(np.hypot(e1[0] - e2[0], e1[1] - e2[1]))
            if best is None or length < best[2]:
                best = (e1, e2, length, float(t))
    if best is None:
        return None, ("her arms or hair cover the sides of her waist" if hidden else "her waist was not found")
    return best, ""


def breast_edge(alpha, body, sm, hm, sign, t_end, sw):
    """One breast's outer edge: her outline on one side (sign -1 or 1, along the line square to her body) from
    BREAST_FROM of her torso below her shoulders down to t_end; the stretch that bulges more than BULGE shoulder
    widths past the straight line from its top to its bottom. Returns (xs, ys) of that stretch, or None and why."""
    axis = hm - sm
    torso = float(np.hypot(*axis))
    u = np.array([axis[1], -axis[0]]) / max(torso, 1e-6) * sign
    prof = []
    for t in np.linspace(BREAST_FROM, t_end, max(8, int(torso * (t_end - BREAST_FROM)))):
        c = sm + t * axis
        if not body[int(round(c[1])), int(round(c[0]))]:
            prof.append(None)
            continue
        e, nxt = walk(body, c, u)
        x, y = nxt
        clean = not (0 <= x < alpha.shape[1] and 0 <= y < alpha.shape[0]) or alpha[y, x] <= 128
        prof.append((t, e, float((np.asarray(e) - c) @ u), clean))
    good = [p for p in prof if p is not None]
    if len(good) < 0.5 * len(prof) or sum(p[3] for p in good) < 0.5 * len(good):
        return None, "her outline on this side is hidden by her arm, hair or a turn"
    good = [p for p in good if p[3]]
    t0, d0 = good[0][0], good[0][2]
    t1, d1 = good[-1][0], good[-1][2]
    bulge = [p[2] - (d0 + (d1 - d0) * (p[0] - t0) / max(t1 - t0, 1e-6)) for p in good]
    k = int(np.argmax(bulge))
    if bulge[k] < BULGE * sw:
        return None, "no bulge past the straight line from below her shoulder to her waist"
    a = b = k
    while a > 0 and bulge[a - 1] >= BULGE * sw:
        a -= 1
    while b < len(good) - 1 and bulge[b + 1] >= BULGE * sw:
        b += 1
    pts = [good[i][1] for i in range(a, b + 1)]
    return (np.array([p[0] for p in pts]), np.array([p[1] for p in pts])), ""


def main(path, name):
    from custom_controlnet_aux.dwpose.wholebody import Wholebody
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    rgb, alpha = a[..., :3], a[..., 3]
    h, w = alpha.shape
    white = (rgb * (alpha[..., None] / 255.0) + 255.0 * (1 - alpha[..., None] / 255.0)).clip(0, 255).astype(np.uint8)
    finder = Wholebody(os.path.join(POSE, "yolox_l.onnx"), os.path.join(POSE, "dw-ll_ucoco_384.onnx"))
    found = finder(white)
    person_box = "the pose finder's own person finder"
    if found is None or len(found) == 0:
        # its person finder sees nobody in some drawings: her outline's box is given to it as the person instead
        import custom_controlnet_aux.dwpose.wholebody as wholebody
        ys, xs = np.nonzero(alpha > 128)
        box = np.array([[xs.min(), ys.min(), xs.max(), ys.max()]], np.float32)
        own = wholebody.inference_onnx_yolox
        wholebody.inference_onnx_yolox = lambda *args, **kwargs: box
        try:
            found = finder(white)
        finally:
            wholebody.inference_onnx_yolox = own
        person_box = "her outline's box (the pose finder's own person finder found nobody)"
    if found is None or len(found) == 0:
        raise SystemExit("the pose finder found nobody in " + path)
    q = found[int(np.argmax([p[:18, 2].sum() for p in found]))]      # the person it is surest of
    sure = lambda i: q[i, 2] >= SURE                                  # noqa: E731
    # her skin: the middle colour of the light, warm pixels above her shoulders (her face and neck)
    neck_y = int(min(q[2, 1], q[5, 1])) if sure(2) and sure(5) else h // 2
    head = rgb[:neck_y][alpha[:neck_y] > 200]
    warm = head[(head[:, 0] >= 200) & (head[:, 0] >= head[:, 1]) & (head[:, 1] >= head[:, 2])
                & (head[:, 0] - head[:, 2] >= 10) & (head[:, 0] - head[:, 2] <= 90) & (head[:, 1] >= 170)]
    skin = np.median(warm, 0) if len(warm) else np.array([250.0, 225.0, 205.0])
    parts, notes, masks, lines = {}, {}, {}, {}

    def add(label, ys, xs, source, mask=None, extra=None):
        if len(ys) < 1:
            notes[label] = "no pixels found"
            return
        parts[label] = {"from": source, "pixels": int(len(ys)), "points": four(ys, xs, w, h)}
        if extra:
            parts[label].update(extra)
        if mask is not None:
            masks[label] = mask

    def side_of(x, ref):
        return "picture left" if x < ref else "picture right"

    # ---- face
    fparts, why, finfo = face_parts(rgb, alpha, skin, neck_y)
    for label, m in fparts.items():
        ys, xs = np.nonzero(m)
        add(label, ys, xs, "the mark in her face whose colour is far from her skin", m)
    if not any(k.startswith("eye") for k in fparts):
        notes["eyes"] = why or "no eye found"
    if "nose" not in fparts:
        notes["nose"] = why or "no mark found there"
    if "mouth" in parts:
        dist = ndimage.distance_transform_edt(finfo["hull"])
        cut = []
        for side in ("left", "right"):
            p = parts["mouth"]["points"][side]
            if dist[p["y"], p["x"]] <= max(2.0, CORNER_EDGE * finfo["fw"]):
                cut.append("picture " + side)
        parts["mouth"]["corners_cut_off"] = cut
    else:
        notes["mouth"] = why or "no mark found there"
    hair = finfo["hair"] if finfo else None
    body_all = alpha > 128
    no_hair = body_all & (colour_far(rgb, hair) > HAIR) if hair is not None else body_all

    # ---- shoulders (OpenPose 1 neck, 2 right shoulder, 5 left shoulder)
    sw = None
    if sure(2) and sure(5):
        sw = float(np.hypot(*(q[2, :2] - q[5, :2])))
    elif sure(1) and (sure(2) or sure(5)):
        sw = 2 * float(np.hypot(*(q[1, :2] - q[2 if sure(2) else 5, :2])))
    ref_x = float(q[1, 0]) if sure(1) else w / 2.0
    if sw:
        yy, xx = np.mgrid[0:h, 0:w]
        for i in (2, 5):
            if not sure(i):
                continue
            x, y = q[i, :2]
            m = no_hair & ((xx - x) ** 2 + (yy - y) ** 2 <= (SHOULDER_REACH * sw) ** 2)
            ys, xs = np.nonzero(m)
            add("shoulder, " + side_of(x, ref_x), ys, xs, "her pixels (hair left out) within %.2f of her shoulder width "
                "round the pose finder's shoulder point; its lower and inner pixels are where that circle stops"
                % SHOULDER_REACH, m)
    else:
        notes["shoulders"] = "the pose finder is not sure of her shoulders"

    # ---- hands (OpenPose order: 3 right elbow, 4 right wrist, 6 left elbow, 7 left wrist)
    hand_notes = []
    for start, elbow, wrist in ((RHAND, 3, 4), (LHAND, 6, 7)):
        pts = q[start:start + 21]
        ok = pts[pts[:, 2] >= SURE, :2]
        if len(ok) < 3:
            hand_notes.append("the pose finder is not sure of one hand (%d of 21 points)" % len(ok))
            continue
        m = hand_pixels(rgb, alpha, ok, skin, sleeve_colour(rgb, alpha, q, elbow, wrist))
        ys, xs = np.nonzero(m)
        if len(ys) == 0:
            hand_notes.append("no pixels round one hand's points")
            continue
        label = "hand, " + side_of(xs.mean(), ref_x)
        if label in parts:                                   # both hands on one side of her neck: name them by x
            other = parts.pop(label)
            om = masks.pop(label)
            first = np.nonzero(om)[1].mean() < xs.mean()
            parts["hand, picture left" if first else "hand, picture right"] = other
            masks["hand, picture left" if first else "hand, picture right"] = om
            label = "hand, picture right" if first else "hand, picture left"
        add(label, ys, xs, "her pixels round %d of the pose finder's 21 hand points, her sleeve's colour left out"
            % len(ok), m)
        parts[label]["fingers"] = finger_scan(m, pts, w, h)
    if hand_notes:
        notes["hands"] = "; ".join(hand_notes)

    # ---- waistline, breasts, hips (need both shoulders and both hips)
    torso_ok = sure(2) and sure(5) and sure(8) and sure(11)
    if torso_ok:
        sm, hm = (q[2, :2] + q[5, :2]) / 2.0, (q[8, :2] + q[11, :2]) / 2.0
        torso = float(np.hypot(*(hm - sm)))
        body = no_hair & ~arm_mask(q, (h, w), ARM_REACH * sw)
        line, why_w = waist_line(alpha, body, sm, hm)
        t_end = WAIST_FROM
        if line:
            e1, e2, length, t_end = line
            ys, xs = line_pixels(e1, e2)
            add("waistline", ys, xs, "the narrowest line across her body between %.2f and %.2f of the way from her "
                "shoulders to her hips (tilted up to %d degrees), her arms and hair left out" % (WAIST_FROM, WAIST_TO, TILT),
                extra={"length_px": round(length, 1)})
            lines["waistline"] = (e1, e2)
        else:
            notes["waistline"] = why_w
        for sign in (-1, 1):
            got, why_b = breast_edge(alpha, body, sm, hm, sign, t_end, sw)
            at = sm + 0.3 * (hm - sm)
            probe = at + sign * np.array([(hm - sm)[1], -(hm - sm)[0]]) / max(torso, 1e-6) * 10
            label = "breast, " + side_of(probe[0], at[0])
            if got is None:
                notes[label] = why_b
            else:
                xs, ys = got
                add(label, ys, xs, "the stretch of her outline that bulges past the straight line from below her "
                    "shoulder to her waist")
        line = hip_line(alpha, q[8, :2], q[11, :2], torso)
        if line:
            e1, e2, length = line
            ys, xs = line_pixels(e1, e2)
            add("hips", ys, xs, "her outline, longest line through her hip points (tilted up to %d degrees, moved up to "
                "0.05 of her torso length)" % TILT, extra={"length_px": round(length, 1)})
            lines["hips"] = (e1, e2)
    else:
        for k in ("waistline", "breasts", "hips"):
            notes[k] = "the pose finder is not sure of both her shoulders and both her hips"

    # ---- pairs: one of a pair alone is orphaned, and she is likely posing at a side angle (the user, 2026-12-04)
    side_angle = []
    for kind in PAIRS:
        have = [k for k in parts if k.startswith(kind + ",")]
        if len(have) == 1:
            parts[have[0]]["orphaned"] = True
            side_angle.append("%s is orphaned (its partner is missing)" % have[0])
    if "mouth" in parts and len(parts["mouth"]["corners_cut_off"]) == 1:
        kept = "picture right" if parts["mouth"]["corners_cut_off"][0] == "picture left" else "picture left"
        parts["mouth"]["orphaned_corner"] = kept
        side_angle.append("the mouth corner on the %s is orphaned (the other is cut off)" % kept)
    if side_angle:
        side_angle.append("she is likely posing at a side angle; each orphaned part's own four outer pixels are mapped")

    # ---- the pose itself (the user, 2026-12-06): the turned body, the hidden side, and a skeleton Qwen can follow
    pose = pose_reading(q, sure, parts, finfo, alpha, no_hair, rgb, skin, w, h)
    pose["points"] = {str(k): [round(x, 1), round(y, 1), bool(seen)]
                      for k, (x, y, seen) in pose_points(pose, parts, alpha, no_hair, w, h).items()}
    draw_skeleton(Image.open(path).convert("RGBA"),
                  {int(k): v for k, v in pose["points"].items()}, parts,
                  os.path.join(HERE, name + ".skeleton.png"))

    # ---- the picture with every part marked, and the sheet with the face and hands enlarged
    tint = np.asarray(Image.fromarray(white).convert("RGB")).astype(np.float32)
    for label, m in masks.items():
        tint[m] = tint[m] * 0.45 + np.asarray(colour_of(label), np.float32) * 0.55
    out = Image.fromarray(tint.astype(np.uint8))
    mark_parts(ImageDraw.Draw(out), parts, lines, 1, 0, 0, 1)
    out.save(os.path.join(HERE, name + ".points.png"))
    font = ImageFont.truetype("arial.ttf", 22) if os.name == "nt" else ImageFont.load_default()
    crops = []
    face = [k for k in parts if k.split(",")[0] in ("eye", "nose", "mouth")]
    for title, labels, grow in (("face", face, 0.35),) + tuple((k, [k], 0.6) for k in parts if k.startswith("hand")):
        if not labels:
            continue
        xs = [p["x"] for k in labels for p in parts[k]["points"].values()]
        ys = [p["y"] for k in labels for p in parts[k]["points"].values()]
        m = grow * (max(xs) - min(xs) + 1)
        crops.append((title, (int(min(xs) - m), int(min(ys) - m), int(max(xs) + m), int(max(ys) + m)), labels))
    tiles = []
    for title, (x0, y0, x1, y1), labels in crops:
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
        if x1 <= x0 or y1 <= y0:
            continue
        z = 900.0 / max(1, (x1 - x0))
        tile = Image.fromarray(tint.astype(np.uint8)).crop((x0, y0, x1, y1)).resize(
            (max(1, int((x1 - x0) * z)), max(1, int((y1 - y0) * z))), Image.NEAREST)
        mark_parts(ImageDraw.Draw(tile), {k: parts[k] for k in labels}, {}, z, x0, y0, 3)
        tiles.append((title + " (enlarged %.1f times)" % z, tile))
    big = Image.fromarray(tint.astype(np.uint8)).resize((w * 2, h * 2), Image.NEAREST)
    mark_parts(ImageDraw.Draw(big), parts, lines, 2, 0, 0, 2)
    width = big.width + 40 + (max(t.width for _, t in tiles) if tiles else 0)
    height = max(big.height, sum(t.height + 40 for _, t in tiles)) + 60
    sheet = Image.new("RGB", (width, height), (255, 255, 255))
    sd = ImageDraw.Draw(sheet)
    sd.text((10, 10), "Feature points of " + os.path.basename(path) + " (%d x %d): each part's top, bottom, left and "
            "right pixel, and each hand's fingertips or knuckles and web spaces; the table is on the map" % (w, h),
            fill=(0, 0, 0), font=font)
    sheet.paste(big, (0, 50))
    y = 50
    for title, tile in tiles:
        sd.text((big.width + 40, y), title, fill=(0, 0, 0), font=font)
        sheet.paste(tile, (big.width + 40, y + 30))
        y += tile.height + 40
    sheet.save(os.path.join(HERE, name + ".sheet.jpg"), quality=90)
    for label, (e1, e2) in lines.items():
        parts[label]["line"] = [edge_map(e1, w, h), edge_map(e2, w, h)]
    json.dump({"picture": path, "size": [w, h], "person_box": person_box,
               "face_skin_rgb": [round(float(v)) for v in skin], "parts": parts, "side_angle": side_angle,
               "not_found": notes, "pose": pose},
              open(os.path.join(HERE, name + ".points.json"), "w"), indent=1)
    for k in sorted(parts, key=part_order):
        p = parts[k]["points"]
        print("%s%s: top %d,%d  bottom %d,%d  left %d,%d  right %d,%d" % (
            k, " (orphaned)" if parts[k].get("orphaned") else "", p["top"]["x"], p["top"]["y"], p["bottom"]["x"],
            p["bottom"]["y"], p["left"]["x"], p["left"]["y"], p["right"]["x"], p["right"]["y"]))
        f = parts[k].get("fingers")
        if f:
            print("   %s: fingers %s%s; %d fingertips, %d knuckles, %d web spaces mapped" % (
                k, "PARTIALLY OPEN - THE FINGERS ARE PARTIALLY OPEN" if f["state"] == "PARTIALLY OPEN" else f["state"],
                " (%s)" % f["why"] if f["why"] else "", len(f["tips"]), len(f["knuckles"]), len(f["webs"])))
    for k, v in notes.items():
        print("%s: %s" % (k, v))
    for s in side_angle:
        print(s)


def pose_reading(q, sure, parts, finfo, alpha, body, rgb, skin, w, h):
    """What the pose is, measured (the user, 2026-12-06): which side is turned away, which eye is the far one, where
    her nose points, which arm is hidden behind her back, where the waist bends in and the hip / buttock edge bulges,
    and whether both knees show from the front. Only measured facts; nothing is guessed from her name."""
    def mid(kind):
        p = parts.get(kind) or parts.get(kind + ", picture left") or parts.get(kind + ", picture right")
        if not p:
            return None
        e = p["points"]
        return ((e["left"]["x"] + e["right"]["x"]) / 2.0, (e["top"]["y"] + e["bottom"]["y"]) / 2.0)
    out = {"hands_hidden": not any(k.startswith("hand") for k in parts)}
    arms = {}
    for side, sh, el, wr in (("picture left", 5, 6, 7), ("picture right", 2, 3, 4)):
        arms[side] = "shown" if sure(sh) else "hidden"          # a shoulder it can see is an arm it can see
    out["arms"] = arms
    out["shoulder_side"] = next((s for s, i in (("picture left", 5), ("picture right", 2)) if sure(i)), None)
    out["hidden_arm"] = next((s for s, v in arms.items() if v == "hidden"), None)
    if out["shoulder_side"]:                                  # the side with no sure shoulder is the hidden side
        other = "picture right" if out["shoulder_side"] == "picture left" else "picture left"
        out["hidden_arm"] = other if arms[other] == "hidden" else out["hidden_arm"]
    nose, mouth = mid("nose"), mid("mouth")
    out["nose_side"] = (None if not nose or not mouth or abs(nose[0] - mouth[0]) < 4
                        else "picture left" if nose[0] < mouth[0] else "picture right")
    # the eye nearer the edge of her visible face is the far eye (the turned-away side)
    far = None
    if finfo and "hull" in finfo:
        d = ndimage.distance_transform_edt(finfo["hull"])
        eyes = {k: min(d[int(e["y"]), int(e["x"])] for e in p["points"].values())
                for k, p in parts.items() if k.startswith("eye")}
        if len(eyes) == 2:
            far = min(eyes, key=eyes.get).split(", ")[1]
    out["far_eye"] = far
    # the silhouette: the narrowest row between chest and hip is the waist (its smaller side is the bend in); the widest
    # row at the hips is the hip / buttock edge
    ys = np.nonzero(alpha.any(1))[0]
    top, bottom = int(ys.min()), int(ys.max())
    cx = nose[0] if nose else (mid("eye, picture left") or (w / 2,))[0]

    def widths(share):
        y = int(top + (bottom - top) * share)
        band = body[max(0, y - 3):y + 4].any(0)               # her pixels without her hair
        band = ndimage.binary_closing(band, np.ones(9))
        edges = np.diff(np.concatenate([[0], band.astype(int), [0]]))
        starts, ends = np.nonzero(edges == 1)[0], np.nonzero(edges == -1)[0] - 1
        if not len(starts):
            return None
        i = int(np.argmax(ends - starts))                     # the widest run of her body on this row
        return abs(cx - starts[i]), abs(ends[i] - cx)
    chest = widths(0.52)
    rows = [(s, widths(s)) for s in np.arange(0.56, 0.68, 0.01)]
    rows = [(s, wd) for s, wd in rows if wd]
    if rows and chest:
        s, narrow = min(rows, key=lambda r: r[1][0] + r[1][1])
        shrink = (chest[0] - narrow[0], chest[1] - narrow[1])           # how much each side has bent in
        side = 0 if shrink[0] > shrink[1] else 1
        out["waist_bend_side"] = ("picture left" if side == 0 else "picture right") if shrink[side] >= 3 else None
    hips = [(s, widths(s)) for s in np.arange(0.68, 0.82, 0.01)]
    hips = [(s, wd) for s, wd in hips if wd]
    if hips:
        wide = max(hips, key=lambda r: r[1][0] + r[1][1])[1]
        out["hip_edge_side"] = "picture left" if wide[0] > wide[1] else "picture right"
    out["knees"] = sum(1 for i in (9, 12) if sure(i))
    leg_band = alpha[int(top + (bottom - top) * 0.92):int(top + (bottom - top) * 0.999)] > 128
    runs = np.diff(np.concatenate([[0], leg_band.any(0).astype(int), [0]]))
    out["leg_columns"] = int((runs == 1).sum())
    band_rgb = rgb[int(top + (bottom - top) * 0.92):int(top + (bottom - top) * 0.999)]
    on_legs = np.sqrt(((band_rgb - skin) ** 2).sum(2)) < SKIN * 3.0
    out["legs_from_front"] = bool(on_legs.sum() > 0.5 * max(1, leg_band.sum()))
    out["knees"] = "two legs from the front" if out["legs_from_front"] else "not clear"
    out["turn_side"] = out["nose_side"] or out["hidden_arm"]
    out["sure"] = {"shoulders": sum(1 for i in (2, 5) if sure(i)), "elbows": sum(1 for i in (3, 6) if sure(i)),
                   "wrists": sum(1 for i in (4, 7) if sure(i)), "hips": sum(1 for i in (8, 11) if sure(i))}
    return out


def pose_points(pose, parts, alpha, body, w, h):
    """The body graph for the skeleton. The face comes from the map; the body is built from her own measured outline
    (neck under the chin, shoulders on the jacket's top, hips at the measured widest row, knees and ankles down each leg
    column) because the pose finder is barely sure of her body; her arms follow the silhouette, and the hidden arm's
    elbow and wrist are placed behind her back (inside the hip line). Returns {index: (x, y, built)}."""
    def c(kind):
        p = parts.get(kind)
        if not p:
            return None
        e = p["points"]
        return ((e["left"]["x"] + e["right"]["x"]) / 2.0, (e["top"]["y"] + e["bottom"]["y"]) / 2.0)
    eye_l, eye_r, nose, mouth = c("eye, picture left"), c("eye, picture right"), c("nose"), c("mouth")
    if not (eye_l or eye_r):
        return {}
    cx = np.mean([e[0] for e in (eye_l, eye_r) if e]) if (eye_l or eye_r) else w / 2.0
    fw = abs(eye_l[0] - eye_r[0]) if (eye_l and eye_r) else 0.12 * w
    chin = (mouth[1] if mouth else max(e[1] for e in (eye_l, eye_r) if e) + 0.6 * fw) + 0.45 * fw
    out = {}
    if nose:
        out[0] = (nose[0], nose[1], True)
    if eye_l:
        out[15] = (eye_l[0], eye_l[1], True)
    if eye_r:
        out[14] = (eye_r[0], eye_r[1], True)
    out[16] = (cx + 1.05 * fw, chin - 0.35 * fw, False)        # ears, at the face's own sides
    out[17] = (cx - 1.05 * fw, chin - 0.35 * fw, False)
    neck = (cx, chin + 0.12 * fw)
    out[1] = (neck[0], neck[1], False)
    ys = np.nonzero(alpha > 128)                  # body rows
    a = alpha > 128
    rows = np.nonzero(a.any(1))[0]
    top, bottom = int(rows.min()), int(rows.max())
    # the hip row: the widest run below the waist
    hip_y, hip_run = None, None
    for share in (0.68, 0.70, 0.66):
        y = int(top + (bottom - top) * share)
        band = ndimage.binary_closing(body[max(0, y - 3):y + 4].any(0), np.ones(9))
        e = np.diff(np.concatenate([[0], band.astype(int), [0]]))
        s, t = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0] - 1
        if len(s):
            i = int(np.argmax(t - s))
            hip_y, hip_run = y, (s[i], t[i], t[i] - s[i])
            break
    if hip_run is None:
        return out
    l_hip, r_hip = hip_run[0] + 0.22 * hip_run[2], hip_run[1] - 0.22 * hip_run[2]
    out[8] = (r_hip, hip_y, False)                            # picture right = index 8 side
    out[11] = (l_hip, hip_y, False)
    sh_w, sh_y = 1.15 * fw, chin + 0.5 * fw

    def outline_at(y, sign):
        band = ndimage.binary_closing(body[max(0, int(y) - 3):int(y) + 4].any(0), np.ones(7))
        edges = np.diff(np.concatenate([[0], band.astype(int), [0]]))
        s, t = np.nonzero(edges == 1)[0], np.nonzero(edges == -1)[0] - 1
        if not len(s):
            return cx
        i = int(np.argmin([0 if a_ <= cx <= b_ else min(abs(a_ - cx), abs(b_ - cx)) for a_, b_ in zip(s, t)]))
        return t[i] if sign > 0 else s[i]
    for side, sh_i, el_i, wr_i, sign in (("picture right", 2, 3, 4, 1), ("picture left", 5, 6, 7, -1)):
        sh = (outline_at(sh_y, sign) - sign * 0.02 * sh_w, sh_y)
        out[sh_i] = (sh[0], sh[1], False)
        hip = (r_hip if sign > 0 else l_hip, hip_y)
        hidden = pose.get("hidden_arm") == side
        el_y = sh[1] + (hip[1] - sh[1]) * 0.55
        wr_y = hip[1] + 0.04 * (bottom - hip_y)
        if hidden:                                            # behind her back: inside the outline
            el = (cx + sign * hip_run[2] * 0.18, el_y)
            wr = (cx + sign * hip_run[2] * 0.10, wr_y)
        else:                                                 # along her own sleeve's outline
            el = (outline_at(el_y, sign) - sign * 0.02 * hip_run[2], el_y)
            wr = (outline_at(wr_y, sign) - sign * 0.02 * hip_run[2], wr_y)
        out[el_i] = (el[0], el[1], False)
        out[wr_i] = (wr[0], wr[1], False)
    # knees and ankles down her leg columns
    band = body[int(bottom - 0.05 * (bottom - top)):]
    e = np.diff(np.concatenate([[0], band.any(0).astype(int), [0]]))
    s, t = np.nonzero(e == 1)[0], np.nonzero(e == -1)[0] - 1
    cols = sorted(zip(s, t), key=lambda c_: c_[0])[:2]
    if len(cols) == 1:                                        # the legs touch: split the one column in two
        (x0, x1), mid = cols[0], (cols[0][0] + cols[0][1]) / 2.0
        cols = [(x0, int(mid)), (int(mid), x1)]
    for i, (x0, x1) in enumerate(cols[:2]):
        x = (x0 + x1) / 2.0
        out[(9, 12)[i]] = (x, hip_y + 0.55 * (bottom - hip_y), False)
        out[(10, 13)[i]] = (x, bottom - 0.02 * (bottom - top), False)
    return out


def draw_skeleton(pic, pose_pts, parts, path, size=1536):
    """<name>.skeleton.png: her pose drawn as a body graph on grey (the Pose condition of the Qwen control net), with
    each mapped part's box. White dots are points the pose finder gave; small dim dots are points built from her
    outline. Her own picture stays faintly behind it."""
    w, h = pic.size
    z = size / float(max(w, h))
    img = Image.new("RGB", (size, size), (96, 96, 96))
    src = pic.convert("RGBA")
    white = Image.new("RGB", src.size, (96, 96, 96))
    white.paste(src, mask=src.split()[3])
    img.paste(white.resize((size, size), Image.LANCZOS))
    img = Image.blend(img, Image.new("RGB", img.size, (96, 96, 96)), 0.45)
    d = ImageDraw.Draw(img)
    limbs = [((1, 2), (255, 0, 0)), ((1, 5), (0, 255, 0)), ((2, 3), (255, 0, 0)), ((3, 4), (255, 0, 0)),
             ((5, 6), (0, 255, 0)), ((6, 7), (0, 255, 0)), ((1, 8), (255, 128, 0)), ((8, 9), (255, 128, 0)),
             ((9, 10), (255, 128, 0)), ((1, 11), (0, 128, 255)), ((11, 12), (0, 128, 255)),
             ((12, 13), (0, 128, 255)), ((1, 0), (255, 255, 0)), ((0, 14), (255, 255, 0)),
             ((14, 16), (255, 255, 0)), ((0, 15), (255, 255, 0)), ((15, 17), (255, 255, 0))]
    r = max(4, int(5 * z))
    for (a_, b_), c_ in limbs:
        if a_ in pose_pts and b_ in pose_pts:
            d.line([tuple(np.array(pose_pts[a_][:2]) * z), tuple(np.array(pose_pts[b_][:2]) * z)],
                   fill=c_, width=max(5, int(7 * z)))
    for i, (x, y, seen) in pose_pts.items():
        x, y = x * z, y * z
        if seen:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=(0, 0, 0))
        else:
            rr = r * 0.7
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(210, 210, 210), outline=(60, 60, 60))
    for p in parts.values():
        e = p["points"]
        d.rectangle([e["left"]["x"] * z, e["top"]["y"] * z, e["right"]["x"] * z, e["bottom"]["y"] * z],
                    outline=(255, 255, 255), width=2)
    img.save(path)


def part_order(label):
    kind = label.split(",")[0]
    return (KIND_ORDER.index(kind), label)


def mark_parts(d, parts, lines, z, x0, y0, width):
    """Each part's four pixels as dots and the box through them, in the part's colour; the waist and hip lines."""
    def at(p):
        return ((p["x"] - x0 + 0.5) * z, (p["y"] - y0 + 0.5) * z)
    for label, (e1, e2) in lines.items():
        d.line([at({"x": e1[0], "y": e1[1]}), at({"x": e2[0], "y": e2[1]})], fill=colour_of(label), width=width)
    r = 2 + 2 * width
    for label, p in parts.items():
        c = colour_of(label)
        pts = p["points"]
        d.rectangle([at(pts["left"])[0], at(pts["top"])[1], at(pts["right"])[0], at(pts["bottom"])[1]], outline=c,
                    width=width)
        for e in pts.values():
            x, y = at(e)
            d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=(0, 0, 0))
        f = p.get("fingers") or {}
        for e in list(f.get("tips", {}).values()) + list(f.get("knuckles", {}).values()):
            x, y = at(e)                                      # fingertips and knuckles: white dots ringed in her colour
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=c, width=max(1, width))
        for e in f.get("webs", {}).values():
            x, y = at(e)                                      # web spaces: small squares in her colour
            d.rectangle([x - r, y - r, x + r, y + r], fill=c, outline=(255, 255, 255))


def draw_map(name):
    """<name>.map.png: the map of the points alone, on an empty frame the size of the copy-from picture. Each part's
    four outer pixels and the box through them, a thin guide from every pixel to each of the four edges, and beside it
    the table of every pixel's distance from the left, right, top and bottom edges, with orphans, side-angle notes and
    the parts not found."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    w, h = data["size"]
    z = 2                                                    # the map is drawn twice the picture's size
    pad = 60
    font = ImageFont.truetype("arial.ttf", 20) if os.name == "nt" else ImageFont.load_default()
    small = ImageFont.truetype("arial.ttf", 16) if os.name == "nt" else ImageFont.load_default()
    order = sorted(data["parts"], key=part_order)
    rows = [(k, side, data["parts"][k]["points"][side]) for k in order for side in ("top", "bottom", "left", "right")]
    for k in order:
        f = data["parts"][k].get("fingers") or {}
        for kind, word in (("tips", "tip"), ("knuckles", "knuckle"), ("webs", "web space")):
            rows += [(k, "%s %s" % (word, n), e) for n, e in f.get(kind, {}).items()]
    notes = []
    for k in order:
        p = data["parts"][k]
        f = p.get("fingers")
        if f:
            if f["state"] == "PARTIALLY OPEN":
                notes.append(("!", "%s: FINGERS PARTIALLY OPEN - THE FINGERS ARE PARTIALLY OPEN" % k))
            else:
                notes.append((k, "%s: fingers %s%s" % (k, f["state"], " (%s)" % f["why"] if f["why"] else "")))
            notes.append((k, "%s: %s" % (k, ", ".join("%s %s" % (n, v) for n, v in f["fingers"].items()))))
        if p.get("orphaned"):
            notes.append((k, "%s: ORPHANED - its partner is missing" % k))
        if k == "mouth" and p.get("corners_cut_off"):
            notes.append((k, "mouth: corner cut off on the %s" % " and ".join(p["corners_cut_off"])))
        if k.startswith("shoulder"):
            notes.append((k, "%s: its lower and inner pixels are where the search circle stops" % k))
        if "length_px" in p:
            notes.append((k, "%s: %.0f px long" % (k, p["length_px"])))
    for s in data.get("side_angle", []):
        notes.append(("", s))
    if data.get("person_box", "").startswith("her outline"):
        notes.append(("", "pose finder given " + data["person_box"]))
    for k, why in data.get("not_found", {}).items():
        notes.append(("", "%s: not found - %s" % (k, why)))
    table_w, line_h = 860, 22
    table_h = 60 + line_h * (len(rows) + len(notes) + 3)
    img = Image.new("RGB", (pad * 2 + w * z + table_w, max(pad * 2 + h * z + 40, pad + 30 + table_h)), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.text((pad, 15), "Map of %s: each part's top, bottom, left and right pixel, and each hand's fingertips or knuckles "
           "and web spaces, on a frame the size of the copy-from picture (%d x %d), drawn twice its size"
           % (os.path.basename(data["picture"]), w, h), fill=(0, 0, 0), font=font)
    x0, y0 = pad, pad + 30
    d.rectangle([x0, y0, x0 + w * z, y0 + h * z], outline=(0, 0, 0), width=2)
    for k, side, e in rows:                                  # the guides first, so the boxes and points lie on top
        c = tuple(int(v * 0.3 + 255 * 0.7) for v in colour_of(k))
        x, y = x0 + e["x"] * z, y0 + e["y"] * z
        d.line([(x0, y), (x0 + w * z, y)], fill=c, width=1)
        d.line([(x, y0), (x, y0 + h * z)], fill=c, width=1)
    lines = {k: [(p["x"], p["y"]) for p in data["parts"][k]["line"]] for k in order if "line" in data["parts"][k]}
    sub = {k: data["parts"][k] for k in order}
    mark_parts(d, sub, lines, z, -x0 / z, -y0 / z, 2)
    for n, (k, side, e) in enumerate(rows, 1):
        x, y = x0 + (e["x"] + 0.5) * z, y0 + (e["y"] + 0.5) * z
        d.text((x + 6, y - 18), str(n), fill=colour_of(k), font=small)
    tx = x0 + w * z + 30
    for col, head in zip((0, 40, 270, 330, 390, 470, 540, 610), ("No.", "part, pixel", "x", "y", "from left", "right",
                                                                  "top", "bottom")):
        d.text((tx + col, y0), head, fill=(0, 0, 0), font=small)
    for n, (k, side, e) in enumerate(rows, 1):
        yy = y0 + 26 + line_h * (n - 1)
        d.text((tx, yy), "%2d" % n, fill=colour_of(k), font=small)
        d.text((tx + 40, yy), "%s, %s" % (k, side), fill=colour_of(k), font=small)
        for col, v in zip((270, 330, 400, 470, 540, 610), (e["x"], e["y"], e["from_left"], e["from_right"], e["from_top"],
                                                           e["from_bottom"])):
            d.text((tx + col, yy), "%4d" % v, fill=(0, 0, 0), font=small)
    yy = y0 + 26 + line_h * len(rows) + 16
    for k, t in notes:
        if k == "!":                                         # PARTIALLY OPEN fingers are said loudly
            d.text((tx, yy), t, fill=(220, 0, 0), font=font)
            yy += 6
        else:
            d.text((tx, yy), t, fill=colour_of(k) if k else (0, 0, 0), font=small)
        yy += line_h
    img.save(os.path.join(HERE, name + ".map.png"))


# ---- the run: the map in place of the stencil step (user, 2026-12-03: "Run one natsuki-only words-only test using the
# pixel mapping in place of the stencil step. Do not run the checks. Show me the image from and to images upon
# completion.") -------------------------------------------------------------------------------------------------------
HOST = "http://127.0.0.1:8188"
BASE_JOB = os.path.join(os.path.dirname(HERE), "head_cut_test", "base_job.json")    # the job v05 queued for the Rerun
# The map as its own layers (user, 2026-12-04, Q292 = 1: "the pixel maps need to be its own layer like a mask, not part
# of the image"): each kind of part becomes a black-and-white mask layer, the box through its four pixels grown by
# MASK_GROW, and its own words (Claude's) steer Qwen only inside that mask (ComfyUI's ConditioningSetMask). Qwen is never
# shown the map as a picture: picture 2 stays her outfit card, as in v05.
MASK_GROW = 0.02                # each part's box grows this share of the picture's size on every side (lines get height)
# Every word this test gives Qwen lives in a word box of v05's Group 13 (user
# 2026-12-05: "all prompt words must be removed from script and added to the appropriate existing prompt box"); the
# test reads them from the saved workflow at every run. Group 13's boxes: each person's words (13f), the size and card
# sentences (13g, 13h), and the test words: her hands (13i), picture 2 circles (13j), the mask ways (13k), don't-want
# changes (13l; her pubic hair change: user, 2026-12-03, Q264 = 1).
V05 = os.path.join(REPO, "user", "default", "workflows", "Freedom_SDXL_v05.json")


def box(kind):
    """The texts of v05's word box of this kind (its class name), by field name, as saved in the workflow."""
    found = [n for n in json.load(open(V05, encoding="utf-8"))["nodes"] if n["type"] == kind]
    if len(found) != 1:
        raise SystemExit("v05 has %d word boxes of the kind %s (one is needed): the words live there, so the test "
                         "stops" % (len(found), kind))
    names = [x["name"] for x in found[0]["inputs"] if x.get("widget")]
    return dict(zip(names, found[0]["widgets_values"]))


def hand_states():
    """The words for each hand state the finger scan gives (box 13i)."""
    h = box("FreedomWordsTestHands")
    return {"fisted": h["hand_fisted"], "fully open": h["hand_open"], "PARTIALLY OPEN": h["hand_partly"]}, h


def mask_picture(name, layers, size):
    """The mask layers as one picture to look at: each layer in its part's colour on black, and every part's four pixels
    as white dots, at the given size. Qwen is never given this picture."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    w, h = data["size"]
    img = np.zeros((h, w, 3), np.float32)
    for layer, words, m in layers:
        c = np.asarray(COLOURS[layer.split("_")[0]], np.float32)
        img[np.asarray(m) > 127] = c
    pic = Image.fromarray(img.astype(np.uint8)).resize(size, Image.NEAREST)
    d = ImageDraw.Draw(pic)
    zx, zy = size[0] / float(w), size[1] / float(h)
    for k, part in data["parts"].items():
        for e in part["points"].values():
            x, y = e["x"] * zx, e["y"] * zy
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255), outline=(0, 0, 0))
    return pic


def mask_layers(name):
    """The map as mask layers, one per kind of part (both eyes in one layer, both hands in one layer when they are in
    the same state): white inside each part's box (its four pixels, grown by MASK_GROW), black elsewhere, the size of
    the copy-from picture. Returns [(layer name, words, mask picture)]."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    w, h = data["size"]
    grow = MASK_GROW * max(w, h)
    groups = {}
    parts = box("FreedomWordsTestMasks")
    states, hands = hand_states()
    for k in sorted(data["parts"], key=part_order):
        part = data["parts"][k]
        kind = k.split(",")[0]
        words = parts["part_" + kind]
        if kind == "hand":
            state = (part.get("fingers") or {}).get("state")
            words = words.format(state=states.get(state, hands["hand_unknown"]))
        layer = kind if kind != "hand" else "hand " + words
        g = groups.setdefault(layer, [kind, words, Image.new("L", (w, h), 0)])
        pts = part["points"]
        ImageDraw.Draw(g[2]).rectangle([pts["left"]["x"] - grow, pts["top"]["y"] - grow, pts["right"]["x"] + grow,
                                        pts["bottom"]["y"] + grow], fill=255)
    out, n = [], {}
    for kind, words, img in groups.values():
        n[kind] = n.get(kind, 0) + 1
        out.append((kind if n[kind] == 1 else "%s_%d" % (kind, n[kind]), words, img))
    return out


def comfy_post(path, body):
    """POST to the running ComfyUI."""
    import urllib.request
    req = urllib.request.Request(HOST + path, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        raise SystemExit("ComfyUI refused the job: %s" % e.read().decode("utf-8", "replace")[:3000])


def woman_of_map(name):
    """The copy-from picture the map was made from, and the woman (her folder's name, or the first of the four names
    found along the path when the picture sits in another folder)."""
    pic = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["picture"]
    folder = os.path.basename(os.path.dirname(os.path.normpath(pic)))
    if folder in ("monika", "sayori", "natsuki", "yuri"):
        return os.path.normpath(pic), folder
    parts = [p.lower() for p in os.path.normpath(pic).split(os.sep)]
    for w in ("monika", "sayori", "natsuki", "yuri"):
        if w in parts:
            return os.path.normpath(pic), w
    stem = os.path.splitext(os.path.basename(pic))[0].lower()
    for w in ("monika", "sayori", "natsuki", "yuri"):
        if w in stem:
            return os.path.normpath(pic), w
    for tail, w in (("_m", "monika"), ("_s", "sayori"), ("_n", "natsuki"), ("_y", "yuri")):   # menu art
        if stem.endswith(tail) or (tail + "_ghost") in stem:
            return os.path.normpath(pic), w
    return os.path.normpath(pic), folder


def base_job(name):
    """v05's job for the words-only test (the tests' job copy), as every run of this test uses it, on the picture the
    map was made from (its batch box's copy-from photo and folder): the words of v05's word boxes as saved now, this
    test's pubic hair words (box 13l), her hands as the finger scan found them added to v05's words, no save box (no
    checks), the picture decoded (box 9204) and saved (box 9205). Returns (job, its batch box's inputs, the run
    folder)."""
    p = json.load(open(BASE_JOB, encoding="utf-8"))
    src = p["263"]["inputs"]
    assert src["words_only_test"] is True and src["working_size"] == 1536, src
    pic, woman = woman_of_map(name)
    src["copy_from_photo"], src["source_folder"] = pic, os.path.dirname(os.path.dirname(pic))
    run_dir = os.path.join(HERE, "run")
    src["dest_folder"], src["write_over"] = run_dir, True
    src.update(box("FreedomWordsSizeSentence"))
    src.update(box("FreedomWordsCardSentence"))
    words = p["287"]["inputs"]
    words.update(box("FreedomWordsSpring"))
    change = box("FreedomWordsTestAvoid")
    key = woman + "_spring"
    assert words[key].count(change["pubic_from"]) == 1, "her pubic hair words are not as box 13l expects"
    words[key] = words[key].replace(change["pubic_from"], change["pubic_to"])
    words["spring_avoid"] = words["spring_avoid"].rstrip() + ", " + change["avoid_always"]
    hands = hand_sentence(name)
    if hands:
        p["9202"] = {"class_type": "StringConcatenate", "inputs": {"string_a": p["275"]["inputs"]["prompt"],
                                                                    "string_b": hands, "delimiter": " "}}
        p["275"]["inputs"]["prompt"] = ["9202", 0]
    del p["282"]
    p["9204"] = {"class_type": "VAEDecode", "inputs": {"samples": ["278", 0], "vae": ["273", 0]}}
    p["9205"] = {"class_type": "SaveImage", "inputs": {"images": ["9204", 0], "filename_prefix": "feature_points_test/run"}}
    return p, src, run_dir


def hand_sentence(name):
    """Her hands as the finger scan found them in picture 1, as words ("" when no hand was judged)."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    states, h = hand_states()
    said = []
    for k in sorted(data["parts"], key=part_order):
        state = (data["parts"][k].get("fingers") or {}).get("state")
        if state in states:
            said.append(h["hand_one"].format(side=k.split(", ")[1].replace("picture ", ""), state=states[state]))
    return h["hands_sentence"].format(hands=(" %s " % h["hand_and"]).join(said)) if said else ""


def queue(p, src, run_dir, outputs):
    """Sends one job (only the boxes the outputs need), waits for it, moves each output picture out of output/ into
    this folder and returns ({output box: picture path}, seconds, status, the job sent)."""
    import shutil
    import time
    import urllib.request
    keep, grow = set(outputs), True
    while grow:                                          # only the boxes this picture needs
        grow = False
        for k in list(keep):
            for v in p[k]["inputs"].values():
                if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0] in p and v[0] not in keep:
                    keep.add(v[0])
                    grow = True
    p = {k: v for k, v in p.items() if k in keep}
    # what pressing Run does first: the batch box forgets which pictures it already tried
    s = comfy_post("/freedom/spring/start", {"source_folder": src["source_folder"], "dest_folder": run_dir,
                                             "batch_whole_folder": src["batch_whole_folder"],
                                             "copy_from_photo": src["copy_from_photo"], "words_only_test": True,
                                             "write_over": True})
    if not s.get("ok") or not s.get("left"):
        raise SystemExit("the batch box has nothing to make: %s" % s)
    started = time.time()
    pid = comfy_post("/prompt", {"prompt": p, "client_id": "feature_points_test"})["prompt_id"]
    print("queued (%d boxes), job %s" % (len(p), pid), flush=True)
    while True:
        time.sleep(10)
        h = json.load(urllib.request.urlopen(HOST + "/history/" + pid, timeout=60))
        if pid in h:
            break
    st = h[pid]["status"]
    secs = round(time.time() - started)
    print("finished: %s after %d s" % (st.get("status_str"), secs), flush=True)
    for m in st.get("messages", []):
        if m[0] in ("execution_error", "execution_interrupted"):
            raise RuntimeError("ComfyUI: %s" % {k: str(v)[:400] for k, v in m[1].items()})
    made = {}
    for o in outputs:
        img = h[pid]["outputs"][o]["images"][0]
        tmp = os.path.join(HERE, "_made_%s.png" % o)
        shutil.move(os.path.join(REPO, "output", img["subfolder"], img["filename"]), tmp)  # test pictures live in logs
        made[o] = tmp
    shutil.rmtree(run_dir, ignore_errors=True)           # the batch box's own copy-to folder (nothing is saved there)
    return made, secs, st.get("status_str"), p


def three_panels(name, middle, middle_title, to, out_path, to_title="TO: Qwen's picture, no checks"):
    """FROM (the copy-from picture), a middle picture and TO side by side, at the size Qwen worked at."""
    frm = Image.open(json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["picture"]).convert("RGBA")
    frm_white = Image.new("RGB", frm.size, (255, 255, 255))
    frm_white.paste(frm, mask=frm.split()[3])
    out = Image.open(to).convert("RGB")
    frm_white = frm_white.resize(out.size, Image.LANCZOS)
    sheet = Image.new("RGB", (out.width * 3 + 60, out.height + 70), (255, 255, 255))
    font = ImageFont.truetype("arial.ttf", 34) if os.name == "nt" else ImageFont.load_default()
    d = ImageDraw.Draw(sheet)
    d.text((10, 15), "FROM: the copy-from picture", fill=(0, 0, 0), font=font)
    d.text((out.width + 40, 15), middle_title, fill=(0, 0, 0), font=font)
    d.text((out.width * 2 + 70, 15), to_title, fill=(0, 0, 0), font=font)
    sheet.paste(frm_white, (0, 70))
    sheet.paste(middle.convert("RGB").resize(out.size, Image.NEAREST), (out.width + 30, 70))
    sheet.paste(out, (out.width * 2 + 60, 70))
    sheet.save(out_path, quality=92)


def run(name):
    """The natsuki-only words-only run with the map as its own mask layers (each layer's words steer Qwen only inside
    it, ComfyUI's ConditioningSetMask)."""
    import shutil
    p, src, run_dir = base_job(name)
    in_dir = os.path.join(REPO, "input")
    layers = mask_layers(name)
    for layer, words, img in layers:                     # LoadImageMask reads only from input; a copy stays here
        img.save(os.path.join(HERE, "%s.mask_%s.png" % (name, layer)))
        img.save(os.path.join(in_dir, "feature_points_test_mask_%s.png" % layer))
    p["278"]["inputs"]["positive"] = masked_words(p, layers, "feature_points_test_mask_%s.png", 1.0, "default")
    try:
        made, secs, status, sent = queue(p, src, run_dir, ["9205"])
    finally:
        for layer, words, img in layers:
            os.remove(os.path.join(in_dir, "feature_points_test_mask_%s.png" % layer))
    to = os.path.join(HERE, name + ".to.png")
    shutil.move(made["9205"], to)
    three_panels(name, mask_picture(name, layers, Image.open(to).size), "MASK: the map's layers and their four pixels",
                 to, os.path.join(HERE, name + ".from_mask_to.jpg"))
    change = box("FreedomWordsTestAvoid")
    json.dump({"seconds": secs, "status": status, "hands_added": hand_sentence(name),
               "mask_layers": {layer: words for layer, words, img in layers}, "dont_want_added": change["avoid_always"],
               "words_changed": {"from": change["pubic_from"], "to": change["pubic_to"]},
               "sampler": {k: v for k, v in sent["278"]["inputs"].items() if not isinstance(v, list)},
               "boxes": len(sent)}, open(os.path.join(HERE, name + ".run_settings.json"), "w", encoding="utf-8"), indent=1)
    print("saved", to)


def masked_words(p, layers, file_pattern, strength, area, first=9210):
    """Each layer's words, read with the same pictures as v05's own words (box 275), steering Qwen only inside that
    layer's mask (ConditioningSetMask), all combined with v05's own words. Returns the combined words' output."""
    positive, nid = ["275", 0], first
    for layer, words, img in layers:
        enc = dict(p["275"]["inputs"])
        enc["prompt"], enc["negative_prompt"] = words, ""
        p[str(nid)] = {"class_type": "TextEncodeQwenImage21", "inputs": enc}
        p[str(nid + 1)] = {"class_type": "LoadImageMask", "inputs": {"image": file_pattern % layer, "channel": "red"}}
        p[str(nid + 2)] = {"class_type": "ConditioningSetMask", "inputs": {"conditioning": [str(nid), 0],
                                                                           "mask": [str(nid + 1), 0],
                                                                           "strength": strength, "set_cond_area": area}}
        p[str(nid + 3)] = {"class_type": "ConditioningCombine", "inputs": {"conditioning_1": positive,
                                                                           "conditioning_2": [str(nid + 2), 0]}}
        positive, nid = [str(nid + 3), 0], nid + 10
    return positive


# ---- the mask ways (user, 2026-12-04: "Work through each mask function three different ways each, including the two
# masks we used, force qwen to use the pixel map to guide it where to place the body parts it mapped. Use code script.
# Read all relevant manuals. ... DO NOT ASK QUESTIONS.") ---------------------------------------------------------------
AREA_GROW = 0.06                # her body area from the map: the outline round all mapped pixels, grown this share
FEATHER = 0.02                  # soft mask edges: blurred this share of the picture's size
WAYS = [
    ("1a", "Conditioning Set Mask", "each part's own words only inside its mask, strength 1.0 (the run before)"),
    ("1b", "Conditioning Set Mask", "the same, strength 3.0"),
    ("1c", "Conditioning Set Mask", "strength 1.5, each layer worked out on its own box only (mask bounds)"),
    ("2a", "Set Latent Noise Mask", "picture 1 kept where her eyes, nose, mouth and hands are; Qwen changes the rest"),
    ("2b", "Set Latent Noise Mask", "Qwen changes only inside her body area from the map; outside stays picture 1"),
    ("2c", "Set Latent Noise Mask", "2b, and her eyes, nose, mouth and hands kept from picture 1"),
    ("3a", "Differential Diffusion", "how much Qwen may change: face parts 30%, hands 40%, the rest 100%"),
    ("3b", "Differential Diffusion", "100% inside her body area from the map, 0% outside, soft edge"),
    ("3c", "Differential Diffusion", "every mapped part's box 60%, the rest 100%"),
    ("4a", "Image Composite Masked", "Qwen's picture, then picture 1's eyes, nose and mouth laid back on (soft edge)"),
    ("4b", "Image Composite Masked", "Qwen's picture, then picture 1's hands laid back on (soft edge)"),
    ("4c", "Image Composite Masked", "Qwen's picture, then picture 1's face parts and hands laid back on"),
    ("5a", "VAE Encode for Inpaint", "her body area from the map redrawn from grey, the rest kept"),
    ("5b", "Inpaint Model Conditioning", "her body area from the map, the inpaint box's words and latent"),
    ("5c", "VAE Encode for Inpaint", "her body area redrawn, her face parts and hands kept"),
    ("6a", "Qwen's own mask (picture 2)", "white boxes where each mapped part is, given as picture 2, with words"),
    ("6b", "Qwen's own mask (picture 2)", "her body area from the map in white, given as picture 2, with words"),
    ("6c", "Qwen's own mask (circles)", "picture 1 with red circles round her eyes, mouth and hands, as picture 2"),
]
# the words of ways 6a, 6b and 6c are in v05's box 13k (fields mask_6a, mask_6b, mask_6c)


def way_masks(name, size):
    """The masks the ways use, at Qwen's working size (size x size), from the map only: white boxes round her face
    parts, her hands and every mapped part (each grown by MASK_GROW), and her body area (the outline round all mapped
    pixels and the space above her shoulders up to the top of the picture, grown by AREA_GROW), as true/false arrays."""
    from matplotlib.path import Path as Outline
    from scipy.spatial import ConvexHull
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    w, h = data["size"]
    z = size / float(max(w, h))
    grow = MASK_GROW * size

    def boxes(kinds):
        img = Image.new("L", (size, size), 0)
        d = ImageDraw.Draw(img)
        for k, part in data["parts"].items():
            if k.split(",")[0] in kinds:
                q = part["points"]
                d.rectangle([q["left"]["x"] * z - grow, q["top"]["y"] * z - grow, q["right"]["x"] * z + grow,
                             q["bottom"]["y"] * z + grow], fill=255)
        return np.asarray(img) > 127
    pts = np.array([(e["x"] * z, e["y"] * z) for part in data["parts"].values() for e in part["points"].values()])
    sh = [e for k, part in data["parts"].items() if k.startswith("shoulder") for e in part["points"].values()]
    if sh:                                               # the space above her shoulders: her head and hair
        xs = [e["x"] * z for e in sh]
        pts = np.vstack([pts, [[min(xs), 0], [max(xs), 0]]])
    ring = pts[ConvexHull(pts).vertices]
    yy, xx = np.mgrid[0:size, 0:size]
    hull = Outline(ring).contains_points(np.stack([xx.ravel(), yy.ravel()], 1)).reshape(size, size)
    if not sh or "hips" not in data["parts"]:            # no body on the map (the pose finder was not sure of it):
        frm = Image.open(data["picture"]).convert("RGBA").resize((size, size), Image.NEAREST)   # her outline instead
        hull |= np.asarray(frm)[..., 3] > 128
    area = ndimage.distance_transform_edt(~hull) <= AREA_GROW * size
    every = set(k.split(",")[0] for k in data["parts"])
    return {"face": boxes({"eye", "nose", "mouth"}), "hands": boxes({"hand"}), "parts": boxes(every), "area": area}


def soft(m, size):
    """A true/false mask with a soft edge (blurred FEATHER of the size), as 0-255."""
    from PIL import ImageFilter
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(FEATHER * size)))


def sansclothes_module(cpu=False):
    """sansclothes.py loaded the way ComfyUI loads it (its folders and models), for the checks and the background
    finder. cpu: everything on the processor, so it does not need the graphics card ComfyUI is using."""
    import importlib.util
    app = os.path.join(os.path.dirname(REPO), "app_cabinet", "comfyui")
    if app not in sys.path:
        sys.path.insert(0, app)
    from comfy.cli_args import args
    args.base_directory = REPO                           # as ComfyUI's start does (--base-directory)
    if cpu:
        args.cpu = True
    import folder_paths                                  # noqa: F401  (reads args.base_directory)
    from utils.extra_config import load_extra_path_config
    load_extra_path_config(os.path.join(REPO, "extra_model_paths.yaml"))
    spec = importlib.util.spec_from_file_location(
        "sansclothes", os.path.join(REPO, "custom_nodes", "freedom_picture_conversion", "sansclothes.py"))
    S = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(S)
    return S


def measure(S, to, label, name, folder="ways"):
    """Qwen's picture measured by this same mapper: her outline from the background finder (as the checks find it),
    brought to the copy-from picture's size, then every part's four pixels. Compared with the copy-from picture:
    each part found in both, how far its middle moved (in copy-from pixels) and how its box's size changed."""
    import torch
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    w, h = data["size"]
    rgb = Image.open(to).convert("RGB")
    t = torch.from_numpy(np.asarray(rgb).astype(np.float32) / 255.0)[None]
    with torch.inference_mode():
        her = (S._outline_of(t)[0].cpu().numpy() * 255).clip(0, 255).astype(np.uint8)
    rgba = rgb.copy()
    rgba.putalpha(Image.fromarray(her).resize(rgb.size, Image.BILINEAR))
    path = os.path.join(HERE, folder, label + ".measured_input.png")
    rgba.resize((w, h), Image.LANCZOS).save(path)
    try:
        main(path, folder + "/" + label + ".measured")
    except SystemExit as e:
        return {"error": str(e)}
    got = json.load(open(os.path.join(HERE, folder, label + ".measured.points.json"), encoding="utf-8"))
    out = {"parts": {}, "missing": [], "hands": {}}
    for k, part in data["parts"].items():
        if k not in got["parts"]:
            out["missing"].append(k)
            continue
        a, b = part["points"], got["parts"][k]["points"]
        ca = np.mean([[e["x"], e["y"]] for e in a.values()], 0)
        cb = np.mean([[e["x"], e["y"]] for e in b.values()], 0)
        wa, ha = a["right"]["x"] - a["left"]["x"] + 1, a["bottom"]["y"] - a["top"]["y"] + 1
        wb, hb = b["right"]["x"] - b["left"]["x"] + 1, b["bottom"]["y"] - b["top"]["y"] + 1
        out["parts"][k] = {"moved_px": round(float(np.hypot(*(cb - ca))), 1), "width": round(wb / wa, 2),
                           "height": round(hb / ha, 2)}
        if k.startswith("hand"):
            out["hands"][k] = (got["parts"][k].get("fingers") or {}).get("state")
    moved = [v["moved_px"] for v in out["parts"].values()]
    out["mean_moved_px"] = round(float(np.mean(moved)), 1) if moved else None
    return out


def ways(name, only=None):
    """Each mask function three ways (WAYS), one job each (the paste-back ways 4a-4c share one job), on the same
    copy-from picture, seed and words; every result measured by this mapper and compared with the copy-from picture.
    Writes ways/<name>.<way>.to.png, .from_mask_to.jpg, .measured.*, ways/<name>.summary.json and
    ways/<name>.summary.jpg (every file starts with her map's name). A way already done is not run again."""
    import shutil
    folder = os.path.join(HERE, "ways")
    os.makedirs(folder, exist_ok=True)
    in_dir = os.path.join(REPO, "input")
    size = 1536
    M = way_masks(name, size)
    S = sansclothes_module(cpu=True)
    summary_path = os.path.join(folder, name + ".summary.json")
    summary = json.load(open(summary_path, encoding="utf-8")) if os.path.exists(summary_path) else {}
    layers = mask_layers(name)
    sent = []

    def put(fname, arr):                                 # a mask or picture into input/ (LoadImage reads only there)
        img = arr if isinstance(arr, Image.Image) else Image.fromarray(np.asarray(arr).astype(np.uint8))
        img.save(os.path.join(in_dir, fname))
        img.save(os.path.join(folder, fname.replace("fpt_", name + ".mask_")))
        sent.append(fname)
        return img

    shared = {}
    for wid, fn, how in WAYS:
        if only and wid not in only:
            continue
        if wid in summary and "error" not in summary[wid] and os.path.exists(os.path.join(folder, "%s.%s.to.png" % (name, wid))):
            continue
        sent = []
        p, src, run_dir = base_job(name)
        outputs, middle, key = ["9205"], None, "9205"
        try:
            if wid.startswith("1"):
                strength, area = {"1a": (1.0, "default"), "1b": (3.0, "default"), "1c": (1.5, "mask bounds")}[wid]
                for layer, words, img in layers:
                    put("fpt_%s_%s.png" % (wid, layer), img)
                p["278"]["inputs"]["positive"] = masked_words(p, layers, "fpt_" + wid + "_%s.png", strength, area)
                middle = mask_picture(name, layers, (size, size))
            elif wid[0] in "235":
                if wid[0] == "3":
                    grey = {"3a": np.where(M["face"], 0.3, np.where(M["hands"], 0.4, 1.0)),
                            "3b": soft(M["area"], size) / 255.0,
                            "3c": np.where(M["parts"], 0.6, 1.0)}[wid]
                    middle = put("fpt_%s.png" % wid, (grey * 255).round())
                    p["9531"] = {"class_type": "DifferentialDiffusion", "inputs": {"model": p["278"]["inputs"]["model"],
                                                                                   "strength": 1.0}}
                    p["278"]["inputs"]["model"] = ["9531", 0]
                else:
                    change = {"2a": ~(M["face"] | M["hands"]), "2b": M["area"],
                              "2c": M["area"] & ~(M["face"] | M["hands"]), "5a": M["area"], "5b": M["area"],
                              "5c": M["area"] & ~(M["face"] | M["hands"])}[wid]
                    middle = put("fpt_%s.png" % wid, change * 255)
                p["9520"] = {"class_type": "LoadImageMask", "inputs": {"image": "fpt_%s.png" % wid, "channel": "red"}}
                if wid in ("5a", "5c"):
                    p["9521"] = {"class_type": "VAEEncodeForInpaint", "inputs": {"pixels": ["263", 0], "vae": ["273", 0],
                                                                                 "mask": ["9520", 0], "grow_mask_by": 6}}
                    p["278"]["inputs"]["latent_image"] = ["9521", 0]
                elif wid == "5b":
                    p["9521"] = {"class_type": "InpaintModelConditioning", "inputs": {
                        "positive": p["278"]["inputs"]["positive"], "negative": p["278"]["inputs"]["negative"],
                        "vae": ["273", 0], "pixels": ["263", 0], "mask": ["9520", 0], "noise_mask": True}}
                    p["278"]["inputs"]["positive"], p["278"]["inputs"]["negative"] = ["9521", 0], ["9521", 1]
                    p["278"]["inputs"]["latent_image"] = ["9521", 2]
                else:
                    p["9522"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["263", 0], "vae": ["273", 0]}}
                    p["9521"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["9522", 0],
                                                                                "mask": ["9520", 0]}}
                    p["278"]["inputs"]["latent_image"] = ["9521", 0]
            elif wid.startswith("4"):
                key = {"4a": "9641", "4b": "9643", "4c": "9645"}[wid]
                if "4" not in shared:                    # 4a-4c are laid back onto the same Qwen picture: one job
                    for sub, m in (("4a", M["face"]), ("4b", M["hands"]), ("4c", M["face"] | M["hands"])):
                        put("fpt_%s.png" % sub, soft(m, size))
                        n = {"4a": 9541, "4b": 9543, "4c": 9545}[sub]
                        p[str(n)] = {"class_type": "LoadImageMask", "inputs": {"image": "fpt_%s.png" % sub,
                                                                               "channel": "red"}}
                        p[str(n + 1)] = {"class_type": "ImageCompositeMasked", "inputs": {
                            "destination": ["9204", 0], "source": ["263", 0], "x": 0, "y": 0, "resize_source": True,
                            "mask": [str(n), 0]}}
                        p[str(n + 100)] = {"class_type": "SaveImage", "inputs": {
                            "images": [str(n + 1), 0], "filename_prefix": "feature_points_test/" + sub}}
                    shared["4"] = queue(p, src, run_dir, ["9205", "9641", "9643", "9645"])
                middle = Image.open(os.path.join(folder, "%s.mask_%s.png" % (name, wid)))
            elif wid.startswith("6"):
                if wid == "6c":
                    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
                    z = size / float(max(data["size"]))
                    frm = Image.open(data["picture"]).convert("RGBA")
                    pic = Image.new("RGB", frm.size, (255, 255, 255))
                    pic.paste(frm, mask=frm.split()[3])
                    pic = pic.resize((size, size), Image.LANCZOS)
                    d = ImageDraw.Draw(pic)
                    g = MASK_GROW * size
                    for k, part in data["parts"].items():
                        if k.split(",")[0] in ("eye", "mouth", "hand"):
                            q = part["points"]
                            d.ellipse([q["left"]["x"] * z - g, q["top"]["y"] * z - g, q["right"]["x"] * z + g,
                                       q["bottom"]["y"] * z + g], outline=(255, 0, 0), width=6)
                    middle = put("fpt_6c.png", pic)
                else:
                    m = M["parts"] if wid == "6a" else M["area"]
                    middle = put("fpt_%s.png" % wid, Image.fromarray((m * 255).astype(np.uint8)).convert("RGB"))
                p["9561"] = {"class_type": "LoadImage", "inputs": {"image": "fpt_%s.png" % wid}}
                p["275"]["inputs"]["images.image_2"] = ["9561", 0]
                p["9562"] = {"class_type": "StringConcatenate", "inputs": {"string_a": p["275"]["inputs"]["prompt"],
                                                                            "string_b": box("FreedomWordsTestMasks")["mask_" + wid],
                                                                            "delimiter": " "}}
                p["275"]["inputs"]["prompt"] = ["9562", 0]
            made, secs, status, sent_job = shared["4"] if wid.startswith("4") else queue(p, src, run_dir, outputs)
            to = os.path.join(folder, "%s.%s.to.png" % (name, wid))
            shutil.copy(made[key], to)
            three_panels(name, middle, "MASK: " + fn, to, os.path.join(folder, "%s.%s.from_mask_to.jpg" % (name, wid)),
                         "TO: way " + wid)
            result = measure(S, to, "%s.%s" % (name, wid), name)
            summary[wid] = {"function": fn, "how": how, "seconds": secs, "status": status, "result": result}
        except Exception as e:                           # noqa: BLE001  one way failing does not stop the others
            summary[wid] = {"function": fn, "how": how, "error": "%s: %s" % (type(e).__name__, str(e)[:600])}
            print("WAY %s FAILED: %s" % (wid, summary[wid]["error"]), flush=True)
        finally:
            for f in sent:
                try:
                    os.remove(os.path.join(in_dir, f))
                except OSError:
                    pass
        json.dump(summary, open(summary_path, "w", encoding="utf-8"), indent=1)
        r = summary[wid].get("result") or {}
        print("WAY %s (%s): moved %s px on average, hands %s, missing %s" % (
            wid, fn, r.get("mean_moved_px"), r.get("hands"), r.get("missing")), flush=True)
    for f in os.listdir(HERE):                           # the shared job's pictures, once every way has its copy
        if f.startswith("_made_"):
            os.remove(os.path.join(HERE, f))
    summary_sheet(name, summary, folder)


def summary_sheet(name, summary, folder):
    """ways/summary.jpg: the copy-from picture, then every way's Qwen picture with its way, mask function and how far
    the mapped parts moved on average."""
    first = Image.open(json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["picture"]).convert("RGBA")
    tiles = [("FROM", None, first)]
    for wid, fn, how in WAYS:
        f = os.path.join(folder, "%s.%s.to.png" % (name, wid))
        if os.path.exists(f):
            tiles.append((wid, summary.get(wid, {}), Image.open(f).convert("RGB")))
    t, cols = 400, 5
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (t + 10), rows * (t + 70)), (255, 255, 255))
    font = ImageFont.truetype("arial.ttf", 18) if os.name == "nt" else ImageFont.load_default()
    d = ImageDraw.Draw(sheet)
    for i, (wid, info, img) in enumerate(tiles):
        x, y = (i % cols) * (t + 10), (i // cols) * (t + 70)
        if img.mode == "RGBA":
            bg = Image.new("RGB", img.size, (255, 255, 255))
            bg.paste(img, mask=img.split()[3])
            img = bg
        sheet.paste(img.resize((t, t), Image.LANCZOS), (x, y + 60))
        if info is None:
            d.text((x, y + 5), "FROM: the copy-from picture", fill=(0, 0, 0), font=font)
            continue
        r = info.get("result") or {}
        d.text((x, y + 5), "%s  %s" % (wid, info.get("function", "")), fill=(0, 0, 0), font=font)
        d.text((x, y + 28), ("moved %s px on average; hands %s" % (
            r.get("mean_moved_px"), ", ".join(str(v) for v in r.get("hands", {}).values()) or "-"))
               if "error" not in info else "FAILED", fill=(180, 0, 0) if "error" in info else (0, 0, 0), font=font)
    sheet.save(os.path.join(folder, name + ".summary.jpg"), quality=90)


# ---- 3b and 6c together (user, 2026-12-04: "Create a full combination where both ways work together to focus. Pay
# extra attention to hair and pubic. Give the version that got closer to her hair style that hair and pubic task ...
# Run 10 tests, making adjustments or complete changes. Reread all the manuals. ... DO NOT ASK ME QUESTIONS.")
# Way 3b (Differential Diffusion on her body area from the map) holds where she is; way 6c (picture 1 with red circles,
# given as picture 2) got her hair closest, so it also carries the hair task: a circle round her head, and one at the
# place of her pubic hair with nothing in it. Her pubic hair comes from words only (user, 2026-12-04: "this is supposed
# to be words-only!!! No cut, copy, paste!!!"). Each test's settings are in combo/tests.json (Claude's), each result
# measured by the mapper and checked by the words-only checks.
def head_and_pubic(name, size):
    """From the map: an ellipse round her head (from her eyes and mouth) and her pubic place (below the middle of her
    hip line), at size x size. Returns ((x0, y0, x1, y1) head, (x0, y0, x1, y1) pubic triangle box)."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    z = size / float(max(data["size"]))
    P = data["parts"]

    def mid(k):
        return np.mean([[e["x"], e["y"]] for e in P[k]["points"].values()], 0) * z
    eyes = [mid(k) for k in P if k.startswith("eye")]
    gap = float(np.hypot(*(eyes[0] - eyes[-1]))) if len(eyes) == 2 else 0.12 * size
    cx = float(np.mean([e[0] for e in eyes]))
    ey = float(np.mean([e[1] for e in eyes]))
    my = mid("mouth")[1] if "mouth" in P else ey + 0.6 * gap
    head = (cx - 1.7 * gap, ey - 2.1 * gap, cx + 1.7 * gap, my + 0.9 * gap)
    if "hips" not in P:
        return head, None                                # no hips on the map: no pubic place
    hp = P["hips"]["points"]
    hx = (hp["left"]["x"] + hp["right"]["x"]) / 2.0 * z
    hy = (hp["top"]["y"] + hp["bottom"]["y"]) / 2.0 * z
    hw = (hp["right"]["x"] - hp["left"]["x"]) * z
    pubic = (hx - PUBIC_W * hw / 2, hy + PUBIC_DOWN * hw, hx + PUBIC_W * hw / 2, hy + (PUBIC_DOWN + PUBIC_H) * hw)
    return head, pubic


PUBIC_W, PUBIC_H, PUBIC_DOWN = 0.26, 0.18, 0.02   # her pubic triangle: width and height as shares of her hip width,
                                                  # its top this share below her hip line (Claude's)


def combo_words(name, t):
    """A test's words for this woman, from v05's box 13j (picture 2 circles): the sentences t["sentences"] names, in
    that order - "circles" (with the names of her circled parts), "head" (with her hairstyle), "pubic_plain" or
    "pubic_named" (with her hair colour; left out when her pubic place has no circle) and "strands"."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    woman = woman_of_map(name)[1]
    c = box("FreedomWordsTestCircles")
    have = [k.split(",")[0] for k in data["parts"]]
    circled = [c["circle_" + k] for k in ("eye", "mouth", "hand") if k in t.get("circles", []) and k in have]
    circled = ((", ".join(circled[:-1]) + " %s " % c["circle_and"] + circled[-1]) if len(circled) > 1
               else (circled[0] if circled else ""))
    pubic = "pubic" in t.get("circles", []) and head_and_pubic(name, 1536)[1] is not None
    said = {"circles": c["circles_sentence"].format(circled=circled),
            "head": c["head_sentence"].format(hair=c["hair_" + woman]),
            "pubic_plain": c["pubic_plain"] if pubic else "",
            "pubic_named": c["pubic_named"].format(colour=c["colour_" + woman]) if pubic else "",
            "strands": c["strands_sentence"]}
    return " ".join(said[s].strip() for s in t["sentences"] if said[s].strip())


def combo_picture2(name, size, t):
    """Picture 2 for a combination test: picture 1 on white with red circles (t["circles"]: eye, mouth, hand, head,
    pubic). Words only: nothing of her pubic hair is drawn, cut or pasted into any picture (user, 2026-12-04: "this
    is supposed to be words-only!!! No cut, copy, paste!!!"); a circle at her pubic place holds nothing."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    z = size / float(max(data["size"]))
    frm = Image.open(data["picture"]).convert("RGBA")
    pic = Image.new("RGB", frm.size, (255, 255, 255))
    pic.paste(frm, mask=frm.split()[3])
    pic = pic.resize((size, size), Image.LANCZOS)
    head, pubic = head_and_pubic(name, size)
    d = ImageDraw.Draw(pic)
    g = MASK_GROW * size
    width = t.get("circle_width", 6)
    for k, part in data["parts"].items():
        if k.split(",")[0] in t.get("circles", []):
            q = part["points"]
            d.ellipse([q["left"]["x"] * z - g, q["top"]["y"] * z - g, q["right"]["x"] * z + g, q["bottom"]["y"] * z + g],
                      outline=(255, 0, 0), width=width)
    if "head" in t.get("circles", []):
        d.ellipse(list(head), outline=(255, 0, 0), width=width)
    if "pubic" in t.get("circles", []) and pubic:
        x0, y0, x1, y1 = pubic
        gx = 0.35 * (x1 - x0)
        d.ellipse([x0 - gx, y0 - gx, x1 + gx, y1 + gx], outline=(255, 0, 0), width=width)
    return pic


def words_only_checks(S, to, label, name):
    """The words-only test's checks 5 (groin: pubic hair strands), 6 (pubic hair colour) and 11 (Natsuki's own check:
    her side hair, eyebrows' place, clip, pigtail with its ribbon) on a picture, as a words-only Run measures it."""
    import shutil
    import torch
    pic, woman = woman_of_map(name)
    source, rel = os.path.dirname(pic), os.path.basename(pic)
    picture = torch.from_numpy(np.asarray(Image.open(to).convert("RGB")).astype(np.float32) / 255.0)[None]
    fall = Image.open(pic).convert("RGBA")
    out = os.path.join(HERE, "check_run")
    item = {"rel": rel, "woman": woman, "source": source, "dest": out, "words_only": True}
    keep_wig = S.SIDE_HAIR_CHECK
    if "wig" in PAUSED:
        S.SIDE_HAIR_CHECK = set()                        # the wig check (in check 11) is paused for this test
    try:
        with torch.inference_mode():
            S.FreedomSpringSave._words_only(item, picture, fall)
    finally:
        S.SIDE_HAIR_CHECK = keep_wig
    lines = open(os.path.join(out, rel[:-4] + ".checks.txt"), encoding="utf-8").read().splitlines()
    shutil.rmtree(out, ignore_errors=True)
    if "wig" in PAUSED:
        lines = [ln.replace("wig: not run", "wig: PAUSED for this test (%s)" % PAUSED["wig"]) for ln in lines]
    keep = [ln for ln in lines if ln[:3] in ("5. ", "6. ", "11.")]
    open(os.path.join(HERE, "combo", label + ".checks.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return keep


def combo(name, ids):
    """Runs the combination tests named (combo/tests.json): way 3b's Differential Diffusion on her body area, plus
    picture 2 with circles and her hair and pubic hair (combo_picture2), plus each test's own words and don't-want
    changes. Writes combo/<name>.<test>.to.png, .from_mask_to.jpg (FROM, picture 2, TO), .checks.txt, .measured.*,
    combo/<name>.results.json and combo/<name>.summary.jpg: every file starts with her map's name, so each woman's
    run has its own files (user, 2026-12-05: "test pics must start with woman's name then your additional data")."""
    import shutil
    folder = os.path.join(HERE, "combo")
    tests = json.load(open(os.path.join(folder, "tests.json"), encoding="utf-8"))
    res_path = os.path.join(folder, name + ".results.json")
    results = json.load(open(res_path, encoding="utf-8")) if os.path.exists(res_path) else {}
    in_dir = os.path.join(REPO, "input")
    size = 1536
    M = way_masks(name, size)
    S = sansclothes_module(cpu=True)
    for tid in ids:
        t = tests[tid]
        lab = "%s.%s" % (name, tid)                      # every file of this test starts with her map's name
        sent = []
        try:
            p, src, run_dir = base_job(name)
            if t.get("dd", True):                        # way 3b: change her body area, keep the rest
                dd = soft(M["area"], size).astype(np.float32)
                start = ["263", 0]
                mimg = Image.fromarray(dd.clip(0, 255).astype(np.uint8))
                mimg.save(os.path.join(in_dir, "fpt_combo_dd.png"))
                mimg.save(os.path.join(folder, lab + ".dd_mask.png"))
                sent.append("fpt_combo_dd.png")
                p["9520"] = {"class_type": "LoadImageMask", "inputs": {"image": "fpt_combo_dd.png", "channel": "red"}}
                p["9522"] = {"class_type": "VAEEncode", "inputs": {"pixels": start, "vae": ["273", 0]}}
                p["9521"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["9522", 0], "mask": ["9520", 0]}}
                p["278"]["inputs"]["latent_image"] = ["9521", 0]
                p["9531"] = {"class_type": "DifferentialDiffusion", "inputs": {"model": p["278"]["inputs"]["model"],
                                                                               "strength": t.get("dd_strength", 1.0)}}
                p["278"]["inputs"]["model"] = ["9531", 0]
            pic2 = combo_picture2(name, size, t)          # also the sheet's middle picture
            if t.get("picture2", True):                  # off: Qwen gets picture 1 only, as in a normal v05 job
                pic2.save(os.path.join(in_dir, "fpt_combo_pic2.png"))
                pic2.save(os.path.join(folder, lab + ".picture2.png"))
                sent.append("fpt_combo_pic2.png")
                p["9561"] = {"class_type": "LoadImage", "inputs": {"image": "fpt_combo_pic2.png"}}
                p["275"]["inputs"]["images.image_2"] = ["9561", 0]
            words = combo_words(name, t)
            t = dict(t, words_sent=words)
            if words:
                p["9562"] = {"class_type": "StringConcatenate", "inputs": {"string_a": p["275"]["inputs"]["prompt"],
                                                                            "string_b": words, "delimiter": " "}}
                p["275"]["inputs"]["prompt"] = ["9562", 0]
            avoid = p["287"]["inputs"]
            change = box("FreedomWordsTestAvoid")         # box 13l: t["avoid"] names which of its fields this test uses
            for field in ("avoid_out", "avoid_out_more"):  # don't-want words taken out for this test
                if field in t.get("avoid", []):
                    for word in change[field].split(", "):
                        avoid["spring_avoid"] = avoid["spring_avoid"].replace(", " + word, "").replace(word + ", ", "")
            if "avoid_add" in t.get("avoid", []):
                avoid["spring_avoid"] += ", " + change["avoid_add"]
            if "seed" in t:
                p["278"]["inputs"]["seed"] = t["seed"]
            made, secs, status, sent_job = queue(p, src, run_dir, ["9205"])
            to = os.path.join(folder, lab + ".to.png")
            shutil.move(made["9205"], to)
            three_panels(name, pic2, ("PICTURE 2 (Qwen sees it)" if t.get("picture2", True) else "NO PICTURE 2 (picture 1 only)")
                         + (" - mask: her body area" if t.get("dd", True) else " - no mask"), to,
                         os.path.join(folder, lab + ".from_mask_to.jpg"), "TO: test " + tid)
            m = measure(S, to, lab, name, "combo")
            checks = words_only_checks(S, to, lab, name)
            results[tid] = {"settings": t, "seconds": secs, "status": status, "moved": m.get("mean_moved_px"),
                            "hands": m.get("hands"), "missing": m.get("missing"), "parts": m.get("parts"),
                            "checks": checks}
        except Exception as e:                           # noqa: BLE001
            results[tid] = {"settings": t, "error": "%s: %s" % (type(e).__name__, str(e)[:800])}
        finally:
            for f in sent:
                try:
                    os.remove(os.path.join(in_dir, f))
                except OSError:
                    pass
        json.dump(results, open(res_path, "w", encoding="utf-8"), indent=1)
        r = results[tid]
        print("TEST %s: moved %s, hands %s, checks %s %s" % (tid, r.get("moved"), r.get("hands"), r.get("checks"),
                                                              r.get("error", "")), flush=True)
    combo_sheet(name)


def combo_sheet(name):
    """combo/<name>.summary.jpg: every combination test's picture of her and a close-up of her pubic area (the middle
    of her hips, from Qwen's picture), with how far her parts moved and the words-only checks 5, 6 and 11."""
    import re
    folder = os.path.join(HERE, "combo")
    results = json.load(open(os.path.join(folder, name + ".results.json"), encoding="utf-8"))
    ids = [k for k in sorted(results) if os.path.exists(os.path.join(folder, "%s.%s.to.png" % (name, k)))]
    t, cols = 420, 5
    ch = int(t * 356 / 420)
    rowh = 80 + t + ch + 20
    rows = max(1, (len(ids) + cols - 1) // cols)
    sheet = Image.new("RGB", (cols * (t + 14), rows * rowh), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("arial.ttf", 16) if os.name == "nt" else ImageFont.load_default()
    for i, k in enumerate(ids):
        x, y = (i % cols) * (t + 14), (i // cols) * rowh
        im = Image.open(os.path.join(folder, "%s.%s.to.png" % (name, k)))
        r = results[k]
        gp = (r.get("parts") or {}).get("hips")
        sheet.paste(im.resize((t, t)), (x, y + 80))
        cx, cy = im.width // 2, int(im.height * 0.85)               # no hips measured: low middle of the picture
        mj = os.path.join(folder, "%s.%s.measured.points.json" % (name, k))
        if os.path.exists(mj):
            mp = json.load(open(mj, encoding="utf-8"))
            if "hips" in mp["parts"]:
                q = mp["parts"]["hips"]["points"]
                zz = im.width / float(mp["size"][0])
                cx, cy = int((q["left"]["x"] + q["right"]["x"]) / 2 * zz), int((q["top"]["y"] + q["bottom"]["y"]) / 2 * zz)
        box = (cx - 210, cy - 150, cx + 210, cy + 206)
        sheet.paste(im.crop(box).resize((t, ch)), (x, y + 80 + t))
        c = r.get("checks") or ["", "", ""]
        s5 = re.search(r"strands on her mound ([\d.]+)", c[0])
        s6 = re.search(r"spread ([\d.]+)", c[1]) if len(c) > 1 else None
        own = c[2] if len(c) > 2 else ""
        d.text((x, y + 4), "%s   moved %s px" % (k, r.get("moved")), fill=(0, 0, 0), font=font)
        d.text((x, y + 24), "pubic strands %s  (1.20 wanted)" % (s5.group(1) if s5 else "-"), fill=(0, 0, 0), font=font)
        d.text((x, y + 44), "pubic colour spread %s  (12 most)" % (s6.group(1) if s6 else "-"), fill=(0, 0, 0), font=font)
        d.text((x, y + 62), "her own check: %s" % ("none yet" if "no checks of her own" in own else
                                                    "passes" if "->" not in own else own[own.find("(") + 1:][:40]),
               fill=(0, 0, 0), font=font)
    sheet.save(os.path.join(folder, name + ".summary.jpg"), quality=88)


# the wig check, not run here; since 2026-12-03 it is part of check 11, Natsuki's own check (rulebook rule E16)
PAUSED = {"wig": 'the user, 2026-12-03: "Pause check 2 for this natsuki-only words-only test"'}


def check(name, source=r"F:\Apps\freedom_system\REPO_ddlc\ddlc_assets_original_game\complete\natsuki",
          rel="explain__curious.png", woman="natsuki"):
    """The words-only test's checks (sansclothes.FreedomSpringSave._words_only, the same code a words-only Run uses) on
    the saved <name>.to.png: every check, 1 to 11, measures it and writes its number and what a normal run would have
    done; no repair, nothing refused. Writes <name>.to.checks.txt and <name>.to.her_map.png (the background finder's
    her / not-her map the checks use)."""
    import shutil
    import torch
    S = sansclothes_module()
    to = Image.open(os.path.join(HERE, name + ".to.png")).convert("RGB")
    picture = torch.from_numpy(np.asarray(to).astype(np.float32) / 255.0)[None]
    fall = Image.open(os.path.join(source, rel)).convert("RGBA")
    if "wig" in PAUSED:
        S.SIDE_HAIR_CHECK = set()                        # the wig check (in check 11) is not measured
    out = os.path.join(HERE, "check_run")
    item = {"rel": rel, "woman": woman, "source": source, "dest": out, "words_only": True}
    with torch.inference_mode():                         # as ComfyUI runs every box
        print(S.FreedomSpringSave._words_only(item, picture, fall)["ui"]["text"][0])
    base = os.path.join(out, rel[:-4])
    shutil.move(base + ".checks.txt", os.path.join(HERE, name + ".to.checks.txt"))
    shutil.move(base + ".her_map.png", os.path.join(HERE, name + ".to.her_map.png"))
    shutil.rmtree(out)                                   # its copy of the picture is <name>.to.png itself
    txt = os.path.join(HERE, name + ".to.checks.txt")
    lines = open(txt, encoding="utf-8").read().splitlines()
    for i, line in enumerate(lines):
        if "wig" in PAUSED and line.startswith("11.") and "wig: not run" in line:
            lines[i] = line.replace("wig: not run", "wig: PAUSED for this test (%s)" % PAUSED["wig"])
    open(txt, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(open(os.path.join(HERE, name + ".to.checks.txt"), encoding="utf-8").read())


def edge_map(p, w, h):
    x, y = int(p[0]), int(p[1])
    return {"x": x, "y": y, "from_left": x, "from_right": w - 1 - x, "from_top": y, "from_bottom": h - 1 - y}


if __name__ == "__main__":
    if sys.argv[1] == "run":                             # feature_points_test.py run <name>
        run(sys.argv[2])
    elif sys.argv[1] == "check":                         # feature_points_test.py check <name>
        check(sys.argv[2])
    elif sys.argv[1] == "ways":                          # feature_points_test.py ways <name> [way ...]
        ways(sys.argv[2], sys.argv[3:] or None)
    elif sys.argv[1] == "combo":                         # feature_points_test.py combo <name> <test> [test ...]
        combo(sys.argv[2], sys.argv[3:])
    else:
        src = sys.argv[1]
        out_name = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(os.path.basename(src))[0]
        main(src, out_name)
        draw_map(out_name)
