"""Makes the DDLC club members' hands bigger in their photos (user, 2026-11-21: Sayori's hands "seem like baby hands";
size chosen in question 180: 1.10 times their current size; question 182 = 1: run on all photos once the DDLC
session's close check of the hand test passes). The hand test (logs\\ddlc_hand_size\\hand_test.py) uses this same code.
Record: logs\\ddlc_hand_size\\RECORD.md.

Per photo:
1. DWPose (REPO_ddlc\\tools\\measure_hand_size.py's finder) finds the 21 hand points and the face points.
2. SAM ViT-B (models\\sams\\sam_vit_b_01ec64.pth, Meta's segment_anything package) cuts out the hand.
   - Clicks: the hand points the finder is 0.3+ sure of.
   - "Not this" clicks: the forearm, halfway from elbow to wrist, the nose and the neck.
   - A box around the hand points, widened by 0.6 palm (a quarter palm cut thumb tips flat). The mask is cut to that
     box and to the pieces joined to the hand points, because SAM alone spread to the neck and chin on sayori/soothing.
   - multimask_output=False, as SAM's guide advises for many clicks.
   - Then cut to the pixels segformer_b2_clothes (models\\segformer_clothes) labels as a bare arm or hand, or within 3 px
     of it (the label leaves fingernails out). Round 1 of the test caught bits of black jeans and hoodie cuffs, which
     the growing then smeared over the fingers and cuffs. A skin-colour cut let Monika's light hair in and left her
     pale fingertips out.
3. Skipped hands, so nothing but a visible, free hand is changed:
   - a hand touching her face (the face area, widened): the face must not change;
   - a hidden hand: under half of SAM's cut-out is labelled arm or hand (round 1 warped sayori/affirming's jacket
     pocket over a hand hidden behind it);
   - two hands touching each other (crossed hands, fingertips together): round 1 gave blotches and hard edges.
4. The hand is stretched outward from the wrist, the way a photo editor's "bloat" tool does it. The wrist line stays
   put and the growth ramps up over the first 0.6 palm (REPO_ddlc\\tools\\enlarge_hands.py's RAMP). The whole hand,
   with a 3 px margin for its soft outline, grows at full size. Outside it the stretch fades smoothly to nothing over
   BAND palm lengths, so the clothes and background beside the hand are pushed aside a few pixels instead of patched.
   It fades out FACE_BAND palm before her face, and EDGE_BAND palm before the picture's edge: the full job's first run
   pushed fingertips of hands hanging at the bottom (Monika's "relaxed" pose) and other bits past the frame, where
   they were cut off. It works on premultiplied colour, so the soft edge does not turn dark.
   Until 2026-11-21 the old hand was cut out, a bigger copy pasted on, and the uncovered bits patched (OpenCV inpaint,
   then Qwen-Image in ComfyUI on clothes). The DDLC session's close check of the 1.10 hand test found 7 of 12 photos
   flawed by that: thin ghost lines of the old outline, a thumb tip cut flat where the cut-out missed it, patch seams
   in shirts and cuffs, and bits of the old hand in finger gaps. A smooth stretch has no cut edge and leaves nothing
   behind, so it needs no patching and no ComfyUI.
5. Four checks per photo, which must all read 0 (see one()). A photo that fails is not changed.

All photos (`python ddlc_hand_enlarge.py [woman ...]`):
- The four sets of each woman in REPO_ddlc. Before a photo is replaced, its original is copied to
  logs\\ddlc_hand_enlarge\\originals\\<set>\\<woman>\\<name>.png; a photo whose original is already kept is done.
- The two feeling-photo sets are written in place. The base uniform and fashion sets are folders the DDLC session
  installs into (as with the bow fix), so their results go to logs\\ddlc_hand_enlarge\\after\\<set>\\<woman>\\ for it.
- A photo where every hand was skipped is left alone. A photo whose checks are not all 0 is left alone too, and the
  try goes to logs\\ddlc_hand_enlarge\\held\\ to look at. Each photo's notes go to logs\\ddlc_hand_enlarge\\enlarge.log.
"""
import os, sys, io, contextlib, shutil, time
import numpy as np, cv2
from PIL import Image
R = r"F:\Apps\freedom_system"
sys.path.insert(0, os.path.join(R, "REPO_ddlc", "tools"))
import measure_hand_size as mhs, enlarge_hands as eh
from segment_anything import sam_model_registry, SamPredictor

SCALE = 1.1                          # the user chose 1.15, then 1.10, on 2026-11-21 (question 180)
BAND = 0.8                           # the stretch fades out over this many palm lengths beyond the hand
FACE_BAND = 0.3                      # and is gone this many palm lengths before her face
EDGE_BAND = 0.3                      # and this many palm lengths before the picture's edge
D = os.path.join(R, "REPO_ddlc")
WOMEN = ["sayori", "natsuki", "yuri", "monika"]
IN_PLACE = ["DDLC_assets_uniform_extra_emotions", "DDLC_assets_fashion_extra_emotions"]
HANDED_OVER = ["ddlc_assets_uniform", "ddlc_assets_fashion"]      # the DDLC session installs these
LOGDIR = os.path.join(R, "REPO_comfyUI", "logs", "ddlc_hand_enlarge")
BODY = {"left": (6, 7), "right": (3, 4)}        # OpenPose elbow, wrist for DWPose's left / right hand

_SEG = None


def body_parts(rgb):
    """segformer_b2_clothes (models\\segformer_clothes, the maker's README usage): True where the pixel is a bare arm or
    hand (labels 14 Left-arm, 15 Right-arm), so hair, sleeves, cuffs, jeans and the face are left out."""
    global _SEG
    import torch
    from transformers import SegformerImageProcessor, AutoModelForSemanticSegmentation
    if _SEG is None:
        f = os.path.join(R, "REPO_comfyUI", "models", "segformer_clothes", "segformer_b2_clothes")
        _SEG = (SegformerImageProcessor.from_pretrained(f), AutoModelForSemanticSegmentation.from_pretrained(f).eval())
    proc, model = _SEG
    with torch.no_grad():
        logits = model(**proc(images=Image.fromarray(rgb), return_tensors="pt")).logits
    up = torch.nn.functional.interpolate(logits, size=rgb.shape[:2], mode="bilinear", align_corners=False)
    lab = up.argmax(dim=1)[0].numpy()
    return (lab == 14) | (lab == 15)


def sam():
    m = sam_model_registry["vit_b"](checkpoint=os.path.join(R, "REPO_comfyUI", "models", "sams", "sam_vit_b_01ec64.pth"))
    return SamPredictor(m)


def hand_mask(pred, k, h, side, palm, alpha, arm, dark_ok):
    pts = h[h[:, 2] >= 0.3][:, :2]
    neg = []
    e, w = BODY[side]
    if min(k[e, 2], k[w, 2]) >= 0.3:
        neg.append((k[e, :2] + k[w, :2]) / 2)
    if k[0, 2] >= 0.3:
        neg.append(k[0, :2])                       # the nose
    if k[1, 2] >= 0.3:
        neg.append(k[1, :2])                       # the neck
    coords = np.vstack([pts] + ([np.array(neg)] if neg else []))
    labels = np.array([1] * len(pts) + [0] * len(neg))
    pad = 0.6 * palm
    box = np.array([pts[:, 0].min() - pad, pts[:, 1].min() - pad, pts[:, 0].max() + pad, pts[:, 1].max() + pad])
    masks, scores, _ = pred.predict(point_coords=coords, point_labels=labels, box=box, multimask_output=False)
    m = masks[0] & (alpha > 128)
    # SAM does not stop at the box by itself: on sayori/soothing it also took her neck and chin (same skin). Keep only
    # what lies inside the box and is joined to the hand points.
    H, W = m.shape
    x0, y0, x1, y1 = [int(round(v)) for v in (max(0, box[0]), max(0, box[1]), min(W - 1, box[2]), min(H - 1, box[3]))]
    inbox = np.zeros_like(m); inbox[y0:y1 + 1, x0:x1 + 1] = True
    m &= inbox
    n, lab = cv2.connectedComponents(m.astype(np.uint8))
    keep = {lab[int(min(H - 1, max(0, y))), int(min(W - 1, max(0, x)))] for x, y in pts} - {0}
    m = np.isin(lab, list(keep))
    share = float((m & arm).sum()) / max(1, m.sum())
    # keep SAM's pixels that lie within 3 px of the arm/hand label: the label leaves fingernails out, and a strict cut
    # left holes there that showed Natsuki's black jeans through her nails
    near = cv2.dilate(arm.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    sm = m
    m = cv2.morphologyEx((sm & near).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool) & sm
    # SAM also takes the narrow gaps between fingers; over black jeans those pixels were stretched into dark spots on
    # the nails. Skin is never this dark.
    m &= dark_ok
    n, lab = cv2.connectedComponents(m.astype(np.uint8))
    keep = {lab[int(min(H - 1, max(0, y))), int(min(W - 1, max(0, x)))] for x, y in pts} - {0}
    m = np.isin(lab, list(keep))
    # small gaps inside the cut-out (natsuki/explain__explaining had two) were cleared as "old hand left over" and
    # showed the background through the new hand: fill every enclosed gap smaller than a twentieth of a palm square
    n, lab, st, _ = cv2.connectedComponentsWithStats((~m).astype(np.uint8), connectivity=4)
    for i in range(1, n):
        x, y, bw, bh, area = st[i]
        if x > 0 and y > 0 and x + bw < W and y + bh < H and area < 0.05 * palm * palm:
            m[lab == i] = True
    return m, float(scores[0]), share


def enlarge(w, pred, path, scale=SCALE):
    """Returns the photo with bigger hands, notes, how many hands were made bigger, which pixels changed, the fold
    check's smallest local size, and her face area."""
    rgba = np.array(Image.open(path).convert("RGBA"))
    with contextlib.redirect_stdout(io.StringIO()):
        k = w(mhs.on_white(path))[0]
    face = k[mhs.FACE0:mhs.FACE0 + 68]
    fh = mhs.dist(face, 27, 8)
    fmask = eh.face_mask(rgba, face, fh)
    fnear = cv2.dilate(fmask.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    bg = Image.new("RGBA", (rgba.shape[1], rgba.shape[0]), (255, 255, 255, 255))
    bg.alpha_composite(Image.fromarray(rgba))
    pred.set_image(np.asarray(bg.convert("RGB")))
    rgb = np.asarray(bg.convert("RGB"))
    arm = body_parts(rgb)
    out = rgba.copy()
    notes = []
    hands = {}
    for side, start in (("left", mhs.LHAND0), ("right", mhs.RHAND0)):
        h = k[start:start + 21]
        if min(h[[0, 5, 9, 17], 2]) < mhs.SURE:
            notes.append(f"{side} hand not found clearly"); continue
        palm = mhs.dist(h, 0, 9)
        m, sc, share = hand_mask(pred, k, h, side, palm, rgba[..., 3], arm, rgb.mean(axis=2) > 70)
        if share < 0.5:
            notes.append(f"{side} hand hidden (only {share:.0%} of it is arm or hand): skipped"); continue
        if (m & fnear).sum() > 20:
            notes.append(f"{side} hand touches her face: skipped"); continue
        hands[side] = (h, palm, m, sc)
    if len(hands) == 2:
        a, b = hands["left"][2], hands["right"][2]
        near = cv2.dilate(a.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
        if (near & b).sum() > 20:
            notes.append("her two hands touch each other: both skipped")
            hands = {}
    H, W = rgba.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dface = cv2.distanceTransform((~fnear).astype(np.uint8), cv2.DIST_L2, 5)
    dedge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))    # pixels to the picture's edge
    changed = np.zeros((H, W), bool)
    worst = 1.0
    for side, (h, palm, m, sc) in hands.items():
        wrist, knuckle = h[0, :2], h[9, :2]
        u = (knuckle - wrist) / max(1e-6, np.linalg.norm(knuckle - wrist))
        dx, dy = xx - wrist[0], yy - wrist[1]
        t = np.clip((dx * u[0] + dy * u[1]) / (eh.RAMP * palm), 0, 1)
        ramp = t * t * (3 - 2 * t)                   # 0 at the wrist line, 1 from RAMP palm onwards (enlarge_hands.py)
        # where the hand lies once grown at full size: the cut-out, grown, with a 3 px margin for its soft outline
        kf = 1 + (scale - 1) * ramp
        grown = cv2.remap(m.astype(np.float32), (wrist[0] + dx / kf).astype(np.float32),
                          (wrist[1] + dy / kf).astype(np.float32), cv2.INTER_LINEAR) >= 0.5
        full = cv2.dilate((grown | m).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
        # outside it the stretch fades smoothly to nothing over BAND palm lengths, and it never reaches her face
        d = np.clip(cv2.distanceTransform((~full).astype(np.uint8), cv2.DIST_L2, 5) / (BAND * palm), 0, 1)
        wgt = 1 - d * d * (3 - 2 * d)
        f = np.clip(dface / (FACE_BAND * palm), 0, 1)
        wgt *= f * f * (3 - 2 * f)
        e = np.clip(dedge / (EDGE_BAND * palm), 0, 1)
        wgt *= e * e * (3 - 2 * e)
        k = 1 + (scale - 1) * ramp * wgt
        mx = (wrist[0] + dx / k).astype(np.float32)
        my = (wrist[1] + dy / k).astype(np.float32)
        moved = k > 1 + 1e-4
        # fold check: how much each spot of the photo is squeezed or spread by the stretch (the determinant of the
        # map). Above 0 everywhere means nothing is folded over, so nothing can be cut, doubled or left behind.
        gxy, gxx = np.gradient(mx); gyy, gyx = np.gradient(my)
        det = gxx * gyy - gxy * gyx
        if moved.any():
            worst = min(worst, float(det[moved].min()))
        # premultiplied colour, so the hand's soft edge does not take on the black of see-through pixels
        pm = out.astype(np.float32); pm[..., :3] *= pm[..., 3:4] / 255
        lay = cv2.remap(pm, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        la = lay[..., 3:4]
        lay[..., :3] = np.where(la > 0, lay[..., :3] * 255 / np.maximum(la, 1e-3), 0)
        new = np.clip(np.rint(lay), 0, 255).astype(np.uint8)
        out[moved] = new[moved]                 # every pixel the stretch does not move stays exactly as it was
        changed |= moved
        part = int((full & (ramp > 0) & (wgt < 0.999)).sum())
        notes.append(f"{side} hand x{scale} (SAM score {sc:.2f}, palm {palm:.0f} px"
                     + (f", {part} pixels of it grown less because her face or the picture's edge is near" if part else "") + ")")
    return out, notes, len(hands), changed, worst, fmask


def pieces(alpha, box):
    """How many separate solid pieces and see-through gaps the picture has inside box (see-through value 40 or more
    counts as solid). A stretch that cuts nothing and leaves nothing behind keeps both numbers the same. Pieces under
    3 pixels are not counted: the first full run held 3 photos for a 1-2 pixel speck that comes and goes with the
    redraw (resampling) of a soft edge, while the ghost strips this check is for were 7 pixels and more."""
    x0, y0, x1, y1 = box
    a = alpha[y0:y1, x0:x1] >= 40
    def count(m):
        n, _, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        return int((st[1:, 4] >= 3).sum())
    return count(a), count(~a)


def one(w, pred, path, scale=SCALE):
    """Bigger hands for one photo: (picture, or None when every hand was skipped; notes; whether the checks passed).
    The notes end with the four checks, which must read 0:
    - folds: spots where the stretch folds the photo over itself (that is what cuts tips or leaves old edges behind);
    - new or lost pieces: solid bits or gaps that appeared or vanished around the hands (a ghost strip of the old
      outline is a new piece; a cut-off fingertip floating free, or a filled gap, also changes the count);
    - face: changed pixels in her face;
    - frame: changed pixels on the picture's outer edge (a fingertip pushed out of the picture changes them)."""
    orig = np.array(Image.open(path).convert("RGBA"))
    out, notes, n, changed, worst, fmask = enlarge(w, pred, path, scale)
    if n == 0:
        return None, notes, True
    ys, xs = np.nonzero(changed)
    H, W = changed.shape
    box = (max(0, xs.min() - 6), max(0, ys.min() - 6), min(W, xs.max() + 7), min(H, ys.max() + 7))
    pb, pa = pieces(orig[..., 3], box), pieces(out[..., 3], box)
    diff = abs(pa[0] - pb[0]) + abs(pa[1] - pb[1])
    folds = 0 if worst > 0.05 else 1
    face = int((changed & fmask).sum())
    rim = np.zeros((H, W), bool); rim[0, :] = rim[-1, :] = rim[:, 0] = rim[:, -1] = True
    frame = int((rim & (np.abs(out.astype(np.int16) - orig.astype(np.int16)).max(axis=2) > 0)).sum())
    notes.append(f"checks: {folds} folds (smallest local size {worst:.2f}), {diff} new or lost pieces "
                 f"({pb[0]} solid / {pb[1]} gaps before, {pa[0]} / {pa[1]} after), {face} face pixels changed, "
                 f"{frame} frame pixels changed")
    return out, notes, folds == 0 and diff == 0 and face == 0 and frame == 0


def main():
    women = [a for a in sys.argv[1:] if a in WOMEN] or WOMEN
    w = mhs.finder(); pred = sam()
    os.makedirs(LOGDIR, exist_ok=True)
    log = open(os.path.join(LOGDIR, "enlarge.log"), "a", encoding="utf-8")
    for g in women:
        for s in IN_PLACE + HANDED_OVER:
            folder = os.path.join(D, s, g)
            if not os.path.isdir(folder):
                continue
            for f in sorted(os.listdir(folder)):
                if not f.endswith(".png"):
                    continue
                keep = os.path.join(LOGDIR, "originals", s, g, f)
                if os.path.exists(keep):
                    continue                        # done in an earlier run
                t = time.time()
                final, notes, ok = one(w, pred, os.path.join(folder, f))
                if not ok:                          # a check failed: the photo stays, the try is kept to look at
                    held = os.path.join(LOGDIR, "held", s, g, f)
                    os.makedirs(os.path.dirname(held), exist_ok=True)
                    Image.fromarray(final).save(held)
                    line = (f"{time.strftime('%Y-%m-%d %H:%M:%S')} {g}/{s}/{f} HELD, a check failed: "
                            + "; ".join(notes))
                    print(line, flush=True); log.write(line + "\n"); log.flush()
                    continue
                os.makedirs(os.path.dirname(keep), exist_ok=True)
                shutil.copy2(os.path.join(folder, f), keep)
                if final is not None:
                    dest = (os.path.join(folder, f) if s in IN_PLACE
                            else os.path.join(LOGDIR, "after", s, g, f))
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    Image.fromarray(final).save(dest)
                line = (f"{time.strftime('%Y-%m-%d %H:%M:%S')} {g}/{s}/{f} "
                        f"{'changed' if final is not None else 'left as it was'} in {time.time() - t:.0f} s: "
                        + "; ".join(notes))
                print(line, flush=True); log.write(line + "\n"); log.flush()


if __name__ == "__main__":
    main()
