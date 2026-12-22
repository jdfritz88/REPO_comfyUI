"""Gives the iris back its own colour on the DDLC feeling photos whose eyes came out the wrong colour (2026-11-21).

What it fixes: the photos confirmed by eye in REPO_ddlc\\work\\eye_colour\\eye_colour_history.md (brown, grey or hazel
eyes instead of Monika's green, Sayori's blue, Natsuki's pink or Yuri's purple), in the uniform feeling set and the
same names in the fashion feeling set.

How:
1. The iris is found with REPO_ddlc's own measuring tool (tools\\measure_eye_colour.py, measure_eye): the face is cut
   out and enlarged, the eye opening comes from InsightFace's 106 face points, and the iris is the circle round the
   darkest pixels inside the opening, minus skin, the black pupil and lashes, and the white of the eye. The same finder
   made the list, so the fix touches exactly what was measured as wrong.
2. Only the colour changes, not the light: on the "Lab" colour scale, L (how light or dark a pixel is) is kept, and the
   two colour numbers a and b are moved by the gap between this iris's middle colour and her own colour (the middle
   value over her original game photos, work\\eye_colour.json "own_colour"). Moving every pixel by the same amount keeps
   the iris's own pattern, highlights and shading.
3. The iris mask found on the enlarged face is shrunk back to the photo's size; its share of each photo pixel becomes
   that pixel's strength, so the iris edge blends.
4. An eye is changed only when the tool reads it open and wrong (other colour name AND more than OFF from her colour).
   Eyes the check found closed or winking (their lid skin reads brown) are listed in SKIP_EYES and never touched.
5. Each photo's original is kept in logs\\ddlc_eye_colour_fix\\originals\\<set>\\<girl>\\ before it is written over;
   a photo whose original is already kept is skipped (so a re-run never fixes twice). The photo is measured again
   after the fix; one still wrong is put back from its original and reported.

Run (ComfyUI's Python, which has InsightFace):
    F:\\Apps\\freedom_system\\app_cabinet\\comfyui\\venv\\Scripts\\python.exe ddlc_eye_colour_fix.py [girl ...] [--dry]
"""
import argparse
import importlib.util
import json
import os
import shutil
import time

import cv2
import numpy as np
from PIL import Image, ImageDraw

DDLC = r"F:\Apps\freedom_system\REPO_ddlc"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGDIR = os.path.join(REPO, "logs", "ddlc_eye_colour_fix")
# Steps that changed the photos AFTER the eye fix, each keeping its own copy of what it started from. A --redo
# rebuilds from the eye fix's original, so it would undo them: the hand step (1.10 hands, 2026-11-21), Yuri's
# fashion feeling photos enlarged 1.13 to her base fashion framing (2026-11-22), Natsuki's left-of-head fix, and Yuri's
# uniform relaxed and feeling photos enlarged 1.1136 to her uniform explain framing (2026-11-23). A redo refuses them.
LATER = {"the hand step": os.path.join(REPO, "logs", "ddlc_hand_enlarge", "originals", "{set}", "{girl}", "{word}.png"),
         "Yuri's 1.13 enlargement": os.path.join(REPO, "logs", "ddlc_yuri_scale", "originals", "{girl}", "{word}.png"),
         "Natsuki's left-of-head fix": os.path.join(REPO, "logs", "ddlc_natsuki_head", "originals", "{set}", "{girl}",
                                                    "{word}.png"),
         "Yuri's uniform 1.11 enlargement": os.path.join(REPO, "logs", "ddlc_yuri_scale", "originals_uniform", "{set}",
                                                         "{girl}", "{word}.png")}
SETS = ("DDLC_assets_uniform_extra_emotions", "DDLC_assets_fashion_extra_emotions")

# Confirmed wrong by eye (eye_colour_history.md, 2026-11-20 and 2026-11-21).
WRONG = {
    "monika": "ashamed astonished calculated coy crazed eerie evasive fascinated mischievous obsessive ominous plea "
              "pleading sly speculative",
    "sayori": "awe daring dazed desperate hollow mocking",
    "natsuki": "apologetic averted_insecure condescending dazed deflecting desperate direct gruff guilty matter-of-fact "
               "mocking nostalgic noted perfunctory practical pragmatic reserved tentative",
    "yuri": "absorbed anticlimactic awe daring dazed expectant mocking nostalgic resolved teasing",
}
# Right colour name but too pale (REPO_ddlc's final swap check, 2026-11-23): the column-5 look-match remakes of
# Sayori's "full" pose (ddlc_grain_clean.py --set uniform_look / fashion_look) read b -3 to -8 against her own -14.5
# (her other base photos -11 to -27), so she changed eye colour going into that pose. These are moved to her own colour
# whatever the colour name, every open eye, in the base sets they live in; all 8 so the set stays even.
TOO_PALE = {"sayori": (("ddlc_assets_uniform", "ddlc_assets_fashion"),
                       "full__annoyed full__blushing full__nervous full__pouting")}
# Closed or winking eyes inside those photos (the same notes, plus monika eerie's closed left eye, found on the
# 2026-11-21 dry-run sheet: its lashes turned green): their lid skin reads brown; never recoloured.
SKIP_EYES = {("sayori", "daring"): "left", ("sayori", "mocking"): "left", ("monika", "coy"): "left",
             ("monika", "mischievous"): "right", ("monika", "eerie"): "left", ("natsuki", "matter-of-fact"): "right",
             ("yuri", "mocking"): "right", ("yuri", "nostalgic"): "right", ("yuri", "resolved"): "right",
             ("yuri", "teasing"): "right"}

# Redo list (REPO_ddlc check of 2026-11-21, tools\\check_eye_fix.py, plus this session's 8x look): the measuring tool's
# iris missed part of these irises (lower halves close to the skin colour were dropped; on sideways or narrowed eyes its
# darkest-8% centre sat on the lashes), or read a grey eye as "open pink". These are redone from their kept originals
# with the opening method (opening_mask): only the listed eyes change, the other eye stays exactly as in the original.
# U = uniform feeling set, F = fashion feeling set.
REDO = {
    ("U", "sayori", "awe"): "left right wide", ("F", "sayori", "awe"): "left right wide",
    ("U", "sayori", "desperate"): "left right", ("F", "sayori", "desperate"): "left right",
    ("U", "sayori", "mocking"): "right", ("F", "sayori", "mocking"): "right",
    ("F", "sayori", "dazed"): "left right",
    ("U", "natsuki", "deflecting"): "left right", ("F", "natsuki", "deflecting"): "left right",
    ("F", "natsuki", "gruff"): "left right",
    ("U", "natsuki", "averted_insecure"): "left right", ("F", "natsuki", "averted_insecure"): "left right",
    ("U", "natsuki", "condescending"): "left", ("F", "natsuki", "condescending"): "left",
    ("F", "natsuki", "mocking"): "left right", ("F", "natsuki", "reserved"): "left right",
    ("U", "natsuki", "apologetic"): "left right", ("U", "yuri", "dazed"): "left right",
    ("F", "natsuki", "revulsion"): "left",
}
OPEN_SCALE = (0.85, 0.8)   # the eye opening, shrunk toward its middle (x, y) so the lid skin stays out
WIDE_SCALE = (1.0, 1.35)   # "wide" in a REDO entry: sayori/awe's drawn irises reach past the face points' eye outline.
SCLERA = (60.0, 12.0)      # ... there the eye white is lighter than [0] and has less colour than [1]; the iris is the
                           # largest connected patch of everything else, holes filled, so its dark parts, its light gold
                           # flecks and its pupil are one disc, and lid corners (cut off by the white) stay out. Tried
                           # first: a plain wide opening (tinted the white's corners blue) and the largest patch of
                           # colourful pixels (broke into pieces at the iris's dull dark parts). Width 1.1 at first
                           # also took a lid corner (a small blue triangle); height 1.15 left the irises' lower band
                           # brown. Thin joins (the lash line to a lid corner) are cut with a 3x3 opening first.
WIDE_KEEP = 0.35           # ... and each pixel keeps only this share of its colour's distance from the iris's middle
                           # colour, so the gold flecks turn light blue instead of staying warm (lightness unchanged)
LASH_L = 8.0               # darker than this = the black of lashes or pupil, left alone (22 at first left most of
                           # sayori/awe's dark brown iris unchanged, 2026-11-21 redo sheet)
RIM_L = 68.0               # lighter than this = the lid's wet rim or a shining eye white, left alone (natsuki/deflecting's
                           # lower rim turned bright pink)
NEAR_OWN = 10.0            # (opening method) distance from her colour, a/b plane, below which a pixel moves less
DARK_GREY = (2.0, 4.0)     # dark pixels fade in from 2 to 6 colour strength: near-neutral lashes stay untinted

_spec = importlib.util.spec_from_file_location("mec", os.path.join(DDLC, "tools", "measure_eye_colour.py"))
mec = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mec)
OWN = json.load(open(os.path.join(DDLC, "work", "eye_colour.json"), encoding="utf-8"))["own_colour"]


def face_box(path):
    """The same cut-out as mec.enlarged_face, returning also the box in the photo."""
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    full = bg.convert("RGB")
    f = mec.biggest_face(np.asarray(full))
    if f is None:
        return None
    x0, y0, x1, y1 = f.bbox
    cx, cy, side = (x0 + x1) / 2, (y0 + y1) / 2, 1.6 * max(x1 - x0, y1 - y0)
    box = tuple(int(v) for v in (cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2))
    rgb = np.asarray(full.crop(box).resize((mec.FACE_PX, mec.FACE_PX), Image.BICUBIC))
    f2 = mec.biggest_face(rgb)
    if f2 is None:
        return None
    return box, rgb, f2.landmark_2d_106.astype(np.float64)


def lab_of(rgb):
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float64)
    return lab[..., 0] * 100 / 255, lab[..., 1] - 128, lab[..., 2] - 128


FADE = 6.0       # colour strength over which the change fades in above grey (mec.GREY), on light pixels only
WHITE_L = 55.0   # lightness above which a nearly grey pixel is taken for eye white
GROW_DEG = 30.0  # a pixel within this many degrees of the iris's own hue counts as iris too
GROW_R = 0.42    # ... when it lies inside the eye opening and this share of the eye's width from the pupil


def grow(mask, rgb, lab, lm, spec, res):
    """The measuring tool's iris is a circle of 0.24 eye widths round the pupil. Sayori's wide "awe" irises are bigger,
    so brown flecks stayed outside it (2026-11-21 dry-run sheet). Add the pixels inside the eye opening, up to GROW_R
    eye widths from the circle's middle, whose colour is close to the iris's own and that are not white or black."""
    L, A, B = lab
    pts = lm[list(spec["all"])]
    c = pts.mean(0)
    opening = np.zeros(mask.shape, np.uint8)
    cv2.fillConvexPoly(opening, cv2.convexHull((c + (pts - c) * [0.9, 0.95]).astype(np.int32)), 1)
    width = float(np.hypot(*(lm[spec["corners"][1]] - lm[spec["corners"][0]])))
    ys, xs = np.nonzero(mask)
    cy, cx = ys.mean(), xs.mean()
    yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
    near = (xx - cx) ** 2 + (yy - cy) ** 2 < (GROW_R * width) ** 2
    # same shade: within GROW_DEG of the iris's own hue angle on the a/b plane, and not grey. A distance in a/b (the
    # first try) missed the bright gold flecks of sayori/awe, which are the same hue but stronger.
    hue = np.degrees(np.arctan2(B, A))
    gap = np.abs((hue - np.degrees(np.arctan2(res["b"], res["a"])) + 180) % 360 - 180)
    same = (gap < GROW_DEG) & (np.hypot(A, B) > mec.GREY)
    white = (L > 78) & (np.hypot(A, B) < 8)
    # brown lid skin has the same hue as a brown iris (monika/ashamed's half-shut eye turned green along the lid), so
    # pixels near the colour of the skin round the eye (the measuring tool's own skin test, mec.SKIN) stay out
    s = res["skin_around"]
    skin = np.sqrt((L - s[0]) ** 2 + (A - s[1]) ** 2 + (B - s[2]) ** 2) < mec.SKIN
    return (mask.astype(bool) | (opening.astype(bool) & near & same & ~white & ~skin & (L > 14))).astype(np.uint8)


def opening_mask(lab, lm, spec, wide=False):
    """The opening method: every pixel inside the (shrunk) eye opening that is not eye white (light and nearly grey)
    and not lashes or pupil (darker than LASH_L). No skin test and no circle, so a brown iris's lower half (close to
    the skin colour) and a sideways iris are both taken whole. Returns the mask and the middle a/b of what it took."""
    L, A, B = lab
    pts = lm[list(spec["all"])]
    c = pts.mean(0)
    m = np.zeros(L.shape, np.uint8)
    cv2.fillConvexPoly(m, cv2.convexHull((c + (pts - c) * (WIDE_SCALE if wide else OPEN_SCALE)).astype(np.int32)), 1)
    if wide:
        sclera = (L > SCLERA[0]) & (np.hypot(A, B) < SCLERA[1])
        m = (m.astype(bool) & ~sclera).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, lab_img, stats, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
        if n > 1:
            m = (lab_img == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    else:
        white = (L > WHITE_L) & (np.hypot(A, B) < mec.GREY + FADE)
        m = (m.astype(bool) & ~white & (L > LASH_L) & (L < RIM_L)).astype(np.uint8)
    if m.sum() < 10:
        return None, None
    return m, {"a": round(float(np.median(A[m > 0])), 1), "b": round(float(np.median(B[m > 0])), 1)}


def wrong(res, own):
    if res.get("state") != "open":
        return False
    return (res["colour"] != own["colour"]
            and np.hypot(res["a"] - own["a"], res["b"] - own["b"]) > mec.OFF)


def fix(path, girl, word, sides=None, pale=False):
    """Returns (new RGBA image or None, notes). sides (a REDO entry): only those eyes, by the opening method.
    pale (TOO_PALE): every open eye moves to her colour, whatever its colour name."""
    got = face_box(path)
    if got is None:
        return None, "no face found"
    box, rgb, lm = got
    own = OWN[girl]
    lab = lab_of(rgb)
    im = Image.open(path).convert("RGBA")
    arr = np.asarray(im).astype(np.float64)
    W, H = im.size
    bw, bh = box[2] - box[0], box[3] - box[1]
    notes, changed = [], False
    for side, spec in mec.EYES.items():
        if sides is not None:
            if side not in sides.split():
                notes.append(f"{side}: not on the redo list - kept as in the original")
                continue
            mask, res = opening_mask(lab, lm, spec, wide="wide" in sides.split())
            if mask is None:
                notes.append(f"{side}: opening method found too few pixels - left alone")
                continue
            res["colour"] = "opening"
        else:
            if SKIP_EYES.get((girl, word)) == side:
                notes.append(f"{side}: skipped (closed or winking)")
                continue
            res, mask, _ = mec.measure_eye(rgb, lab, lm, spec)
            if not (res.get("state") == "open" if pale else wrong(res, own)):
                notes.append(f"{side}: {res.get('state')} {res.get('colour', '')} - left alone")
                continue
            mask = grow(mask, rgb, lab, lm, spec, res)
        da, db = own["a"] - res["a"], own["b"] - res["b"]
        # the enlarged-face mask back at the photo's own size: its share of each photo pixel
        m = cv2.resize(mask.astype(np.float32), (bw, bh), interpolation=cv2.INTER_AREA)
        full = np.zeros((H, W), np.float32)
        x0, y0 = max(box[0], 0), max(box[1], 0)
        x1, y1 = min(box[2], W), min(box[3], H)
        full[y0:y1, x0:x1] = m[y0 - box[1]:y1 - box[1], x0 - box[0]:x1 - box[0]]
        sel = full > 0.02
        px = arr[..., :3][sel].astype(np.uint8).reshape(-1, 1, 3)
        pl = cv2.cvtColor(px, cv2.COLOR_RGB2LAB).astype(np.float64)
        w = full[sel].reshape(-1, 1)
        # light, nearly grey pixels are eye white, not iris: monika/ashamed's narrow eye had its grey-white turned
        # green. Above WHITE_L lightness the change fades in from GREY to GREY + FADE colour strength. Darker pixels
        # keep full strength, because a dull brown iris (ashamed's right eye) is nearly grey too and still needs it.
        chroma = np.hypot(pl[..., 1] - 128, pl[..., 2] - 128).reshape(-1, 1)
        light = (pl[..., 0].reshape(-1, 1) * 100 / 255) > WHITE_L
        w = np.where(light, w * np.clip((chroma - mec.GREY) / FADE, 0, 1),
                     w if sides is None else w * np.clip((chroma - DARK_GREY[0]) / DARK_GREY[1], 0, 1))
        if sides is not None:
            # a pixel already near her colour barely moves (natsuki/averted_insecure's pink eye corners turned hot pink):
            # full strength from NEAR_OWN away from her colour, none on it
            near = np.hypot(pl[..., 1] - 128 - own["a"], pl[..., 2] - 128 - own["b"]).reshape(-1, 1)
            w = w * np.clip(near / NEAR_OWN, 0, 1)
        if sides is not None and "wide" in sides.split():
            # squeeze toward her colour: target + WIDE_KEEP x (pixel - iris middle)
            da = (own["a"] + 128 + WIDE_KEEP * (pl[..., 1] - 128 - res["a"])) - pl[..., 1]
            db = (own["b"] + 128 + WIDE_KEEP * (pl[..., 2] - 128 - res["b"])) - pl[..., 2]
            da, db = da.reshape(-1, 1), db.reshape(-1, 1)
        pl[..., 1] += (da * w).reshape(pl[..., 1].shape)   # OpenCV 8-bit Lab: a, b offset by 128, Lab unit kept
        pl[..., 2] += (db * w).reshape(pl[..., 2].shape)
        pl = np.clip(pl, 0, 255).astype(np.uint8)
        arr[..., :3][sel] = cv2.cvtColor(pl, cv2.COLOR_LAB2RGB).reshape(-1, 3)
        mv = (own["a"] - res["a"], own["b"] - res["b"])
        notes.append(f"{side}: {res['colour']} (a {res['a']}, b {res['b']}) moved by a {mv[0]:+.1f}, b {mv[1]:+.1f}, "
                     f"{int(sel.sum())} photo pixels")
        changed = True
    if not changed:
        return None, "; ".join(notes)
    return Image.fromarray(arr.round().astype(np.uint8), "RGBA"), "; ".join(notes)


def sheet(items, name, zoom=6):
    """Before | after close-ups of the eye band, one row per (label, before photo, after photo)."""
    rows = []
    for word, before, after in items:
        got = face_box(before) if os.path.exists(after) else None
        if got is None:
            continue
        x0, y0, x1, y1 = got[0]
        band = (x0, y0 + int((y1 - y0) * 0.30), x1, y0 + int((y1 - y0) * 0.55))
        pair = [Image.open(f).convert("RGB").crop(band) for f in (before, after)]
        rows.append((word, [im.resize((im.width * zoom, im.height * zoom), Image.LANCZOS) for im in pair]))
    if not rows:
        return None
    tw = max(r[1][0].width for r in rows)
    th = max(r[1][0].height for r in rows)
    out = Image.new("RGB", (tw * 2 + 10, (th + 20) * len(rows)), "white")
    d = ImageDraw.Draw(out)
    for i, (word, (a, b)) in enumerate(rows):
        y = i * (th + 20)
        d.text((5, y + 3), f"{word}   before | after", fill="black")
        out.paste(a, (0, y + 20))
        out.paste(b, (tw + 10, y + 20))
    dest = os.path.join(LOGDIR, f"{name}_eye_check.png")
    out.save(dest)
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("girls", nargs="*", default=list(WRONG))
    ap.add_argument("--dry", action="store_true", help="write the fixed photos to logs\\ddlc_eye_colour_fix\\dry only")
    ap.add_argument("--redo", action="store_true", help="only the REDO list, by the opening method, from the originals")
    ap.add_argument("--pale", action="store_true", help="only the TOO_PALE list")
    a = ap.parse_args()
    os.makedirs(LOGDIR, exist_ok=True)
    logf = open(os.path.join(LOGDIR, "eye_fix.log"), "a", encoding="utf-8")

    def log(m):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + m
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    counts = {"fixed": 0, "left": 0, "kept_before": 0, "put_back": 0, "missing": 0}
    items_p = []
    if a.redo:
        items = []
        for (short, girl, word), sides in REDO.items():
            if girl not in a.girls:
                continue
            s = SETS[0] if short == "U" else SETS[1]
            path = os.path.join(DDLC, s, girl, word + ".png")
            keep = os.path.join(LOGDIR, "originals", s, girl, word + ".png")
            before = keep if os.path.exists(keep) else path
            later = [step for step, pat in LATER.items()
                     if os.path.exists(pat.format(set=s, girl=girl, word=word))
                     and (step != "Yuri's 1.13 enlargement" or s == SETS[1])]
            if later and os.path.exists(keep):   # only when rebuilding from the eye fix's original
                counts["left"] += 1
                log(f"REDO {short} {girl}/{word}: NOT REDONE - {' and '.join(later)} changed it after the eye fix, "
                    "and rebuilding from the eye fix's original would undo that")
                continue
            new, notes = fix(before, girl, word, sides)
            if new is None:
                counts["left"] += 1
                log(f"REDO {short} {girl}/{word}: not changed - {notes}")
                continue
            if a.dry:
                out = os.path.join(LOGDIR, "dry", s, girl, word + ".png")
                os.makedirs(os.path.dirname(out), exist_ok=True)
                new.save(out)
                items.append((f"{short} {girl} {word}", before, out))
                log(f"REDO {short} {girl}/{word}: DRY - {notes}")
            else:
                if not os.path.exists(keep):
                    os.makedirs(os.path.dirname(keep), exist_ok=True)
                    shutil.copy2(path, keep)
                new.save(path)
                log(f"REDO {short} {girl}/{word}: fixed from the original - {notes}")
            counts["fixed"] += 1
        if a.dry:
            log(f"redo check sheet {sheet(items, 'redo')}")
        log(f"done: {json.dumps(counts)}")
        return
    for girl in ([] if a.pale else a.girls):
        for word in WRONG[girl].split():
            for s in SETS:
                path = os.path.join(DDLC, s, girl, word + ".png")
                if not os.path.exists(path):
                    counts["missing"] += 1
                    log(f"{s}/{girl}/{word}: no photo yet")
                    continue
                keep = os.path.join(LOGDIR, "originals", s, girl, word + ".png")
                if os.path.exists(keep) and not a.dry:
                    counts["kept_before"] += 1
                    continue
                new, notes = fix(path, girl, word)
                if new is None:
                    counts["left"] += 1
                    log(f"{s}/{girl}/{word}: not changed - {notes}")
                    continue
                if a.dry:
                    out = os.path.join(LOGDIR, "dry", s, girl, word + ".png")
                    os.makedirs(os.path.dirname(out), exist_ok=True)
                    new.save(out)
                    log(f"{s}/{girl}/{word}: DRY - {notes}")
                    counts["fixed"] += 1
                    continue
                os.makedirs(os.path.dirname(keep), exist_ok=True)
                shutil.copy2(path, keep)
                new.save(path)
                after, _, _ = mec.measure(path)
                still = [sd for sd in ("left", "right")
                         if SKIP_EYES.get((girl, word)) != sd and wrong(after.get(sd, {}), OWN[girl])]
                if still:
                    shutil.copy2(keep, path)
                    os.remove(keep)
                    counts["put_back"] += 1
                    log(f"{s}/{girl}/{word}: PUT BACK - still wrong after the fix ({', '.join(still)}); {notes}")
                    continue
                counts["fixed"] += 1
                log(f"{s}/{girl}/{word}: fixed - {notes}")
    for girl in a.girls:
        sets, words = TOO_PALE.get(girl, ((), ""))
        for s in sets:
            for word in words.split():
                path = os.path.join(DDLC, s, girl, word + ".png")
                keep = os.path.join(LOGDIR, "originals", s, girl, word + ".png")
                if os.path.exists(keep) and not a.dry:
                    counts["kept_before"] += 1
                    continue
                new, notes = fix(path, girl, word, pale=True)
                if new is None:
                    counts["left"] += 1
                    log(f"TOO PALE {s}/{girl}/{word}: not changed - {notes}")
                    continue
                if a.dry:
                    out = os.path.join(LOGDIR, "dry", s, girl, word + ".png")
                    os.makedirs(os.path.dirname(out), exist_ok=True)
                    new.save(out)
                    items_p.append((f"{s[12:]} {word}", path, out))
                    log(f"TOO PALE {s}/{girl}/{word}: DRY - {notes}")
                else:
                    os.makedirs(os.path.dirname(keep), exist_ok=True)
                    shutil.copy2(path, keep)
                    new.save(path)
                    log(f"TOO PALE {s}/{girl}/{word}: fixed - {notes}")
                counts["fixed"] += 1
    if a.dry and items_p:
        log(f"too pale check sheet {sheet(items_p, 'too_pale')}")
    if a.dry and not a.pale:
        for girl in a.girls:
            items = [(w, os.path.join(DDLC, SETS[0], girl, w + ".png"), os.path.join(LOGDIR, "dry", SETS[0], girl,
                                                                                    w + ".png"))
                     for w in WRONG[girl].split()]
            log(f"{girl}: check sheet {sheet(items, girl)}")
    log(f"done: {json.dumps(counts)}")


if __name__ == "__main__":
    main()
