"""The hair scale-down for the DDLC photos and story scenes (user, 2026-11-17: "SCALE down all hair styles to be
proportionate with the heads ... ALL OTHER ELEMENTS must match the illustrations").

Plain numpy / scipy / OpenCV, no ComfyUI, so the same code serves the ComfyUI box (FreedomHairShrink) and the tests.

How it works, like shrinking a photo of a hairdo on a copier while the face stays glued in place:
1. The clothing model's labels say where her hair is (label 2) and her face (11). Hair clips, bows and ribbons that
   sit on the hair move with it: a hat (1) always, and any small piece that touches the hair, is not her body and is
   not lower than her chin (Monika's white ribbon is marked "Upper-clothes" by the model, so it is found that way).
   Only hair that touches HER face counts (another person's hair in a scene stays), and a keep mask is never moved.
2. Seen from the middle of her face, every direction has a face edge. Hair beyond that edge is pulled in toward it:
   a strand that was d pixels past the edge ends up scale x d pixels past it. The face never moves, the bangs shorten
   toward the brows, the sides get thinner, long hair gets shorter by the same share.
3. Hair is only drawn where hair was before and never over her face, arms, hands or a keep area, so the shrink can
   only uncover things. What it uncovers ("fill" mask) is painted afterwards by the picture editor: what is behind
   her hair (the room, her clothes, her shoulders) or, in a cut-out photo, the empty background.
"""
import numpy as np

HAIR, HAT, FACE = 2, 1, 11
ARMS = (14, 15)
BODY_NOT_ACCESSORY = (5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)   # skirt, pants, dress, belt, shoes, face, legs, arms
GREY = 0.78                                                     # the cut-out photos' empty background, for the editor


def _largest(mask):
    from scipy import ndimage
    lab, n = ndimage.label(mask)
    if n == 0:
        return mask
    return lab == (1 + int(np.argmax(ndimage.sum(mask, lab, range(1, n + 1)))))


def hair_layer(seg, face, cutout=None, keep=None, rgb=None):
    """her hair plus what sits on it (clips, bows, ribbons). cutout: H x W bool of the cut-out photo's figure"""
    from scipy import ndimage
    hair = np.isin(seg, (HAIR, HAT))
    if keep is not None:
        hair &= ~keep
    # only hair that touches her face (another person's hair in a scene is left alone)
    lab, n = ndimage.label(hair)
    if n:
        near_face = ndimage.binary_dilation(face, iterations=6)
        hit = np.unique(lab[near_face & hair])
        hair = np.isin(lab, hit[hit > 0])
    if not hair.any():
        return hair
    near = ndimage.binary_dilation(hair, iterations=12)    # thin ribbon ends hang a little apart from the hair
    cand = ~np.isin(seg, BODY_NOT_ACCESSORY + (HAIR, HAT))
    if cutout is not None:
        cand &= cutout
    else:
        # in a scene, label 0 is the room; but a ribbon end against a wall is marked 0 too (Natsuki scene 3,
        # 2026-11-17): a room pixel next to her hair counts only if its color stands out from the room around it
        room = seg == 0
        if rgb is not None:
            w = (room & ~ndimage.binary_dilation(hair, iterations=3)).astype(np.float32)
            den = np.maximum(ndimage.gaussian_filter(w, 20), 1e-4)
            est = np.stack([ndimage.gaussian_filter(rgb[..., c] * w, 20) for c in range(3)], -1) / den[..., None]
            odd = (np.linalg.norm(rgb - est, axis=-1) > 0.25) & ndimage.binary_dilation(hair, iterations=20)
            cand &= ~room | odd
        else:
            cand &= ~room
    if keep is not None:
        cand &= ~keep
    lab, n = ndimage.label(cand)
    if n:
        sizes = ndimage.sum(cand, lab, range(1, n + 1))
        touch = ndimage.maximum(near, lab, range(1, n + 1))
        cms = ndimage.center_of_mass(cand, lab, range(1, n + 1))
        fbot = np.nonzero(face.any(1))[0].max()
        for k in range(n):
            if touch[k] and sizes[k] < 0.15 * hair.sum() and cms[k][0] < fbot:
                hair |= lab == k + 1
    if cutout is not None:
        # loose pieces of the cut-out floating near her head (Natsuki's ribbon ends trail well away from her hair):
        # they move with the hair, or the shrink leaves them hanging where the old hair edge was (2026-11-17)
        lab, n = ndimage.label(cutout)
        if n > 1:
            sizes = ndimage.sum(cutout, lab, range(1, n + 1))
            main = 1 + int(np.argmax(sizes))
            xs = np.nonzero(hair.any(0))[0]
            reach = ndimage.distance_transform_edt(~hair) < max(12, 0.3 * (xs.max() - xs.min()))
            cms = ndimage.center_of_mass(cutout, lab, range(1, n + 1))
            fbot = np.nonzero(face.any(1))[0].max()
            hit = np.unique(lab[reach & cutout])
            for k in hit[hit > 0]:
                if k != main and sizes[k - 1] < 0.05 * hair.sum() and cms[k - 1][0] < fbot:
                    hair |= lab == k
    return hair


def face_edge(face, cy, cx, bins=720):
    """for every direction from (cy, cx): how far her face reaches (pixels), smoothed"""
    from scipy import ndimage
    ys, xs = np.nonzero(face)
    ang = np.arctan2(ys - cy, xs - cx)
    rad = np.hypot(ys - cy, xs - cx)
    b = ((ang + np.pi) / (2 * np.pi) * bins).astype(int) % bins
    r = np.zeros(bins)
    np.maximum.at(r, b, rad)
    if (r == 0).any():
        good = np.nonzero(r > 0)[0]
        r = np.interp(np.arange(bins), good, r[good], period=bins)
    return ndimage.uniform_filter1d(r, 9, mode="wrap")


def shrink(rgb, seg, scale, alpha=None, keep=None, grow=4, head_scale=1.0):
    """rgb H x W x 3 (0-1), seg H x W labels, alpha H x W (0-1) for a cut-out photo or None for a scene, keep H x W
    bool (never moved, never covered) or None. head_scale < 1 also makes her whole head smaller (face, neck and hair
    together, expression unchanged), held at the bottom of her face/neck so it stays joined to her collar
    (user, 2026-11-17: "Head seems slightly bigger than body proportion").
    Gives a dict: photo (straight colors, uncovered places grey), editor (the same over grey: what the picture editor
    sees), fill (bool: the places the editor must paint), alpha (the new see-through-ness, 0-1), hair (bool: the
    moved hair), old_hair (bool), face (bool)."""
    import cv2
    from scipy import ndimage
    H, W = seg.shape
    face = _largest(seg == FACE)
    if not face.any():
        raise ValueError("hair scale: the clothing model found no face")
    cut = alpha is not None
    A = alpha.astype(np.float32) if cut else np.ones((H, W), np.float32)
    keep = np.zeros((H, W), bool) if keep is None else keep
    old = hair_layer(seg, face, (A > 0.5) if cut else None, keep, None if cut else rgb)
    # gaps the clothing model left inside her hair (a shine, a strand marked as something else) move with it - else
    # the old hair shows through the moved hair (scenes, 2026-11-17)
    solid = ndimage.binary_fill_holes(ndimage.binary_closing(old, iterations=3)) & ~face & ~np.isin(seg, ARMS) & ~keep
    gaps = solid & ~old & ~np.isin(seg, BODY_NOT_ACCESSORY)
    lab, n = ndimage.label(gaps)                       # only small gaps (never a stretch of her top that her hair
    if n:                                              # happens to surround)
        sizes = ndimage.sum(gaps, lab, range(1, n + 1))
        old = old | np.isin(lab, 1 + np.nonzero(sizes < 0.01 * old.sum())[0])
    head = head_scale < 1.0
    protect = (np.zeros_like(face) if head else face) | np.isin(seg, ARMS) | keep
    # the layer that moves: the hair, and in a cut-out photo the see-through strands at its rim (they belong to it)
    L = old.astype(np.float32)
    if cut:
        # (only pixels the model calls background, hat or sunglasses: never the edge of her top)
        rim = ndimage.binary_dilation(old, iterations=6) & np.isin(seg, (0, 1, 3)) & ~keep & (A > 0.01)
        L = np.maximum(L, rim.astype(np.float32))
    if head:
        L = np.maximum(L, face.astype(np.float32))    # the face moves too
    region = L > 0
    la, ba = A * L, A * (1 - L)                       # the layer's see-through-ness and what is left without it
    ys, xs = np.nonzero(face)
    cy, cx = (ys.min() + ys.max()) / 2.0, (xs.min() + xs.max()) / 2.0
    bins = 720
    edge = face_edge(face, cy, cx, bins)
    # a direction in which her hair runs out of the picture is not shrunk (the hair beyond the frame is not there to
    # pull in - it left a band at the top of Natsuki scene 3, 2026-11-17); blended over about 15 degrees
    by, bx = np.nonzero(old)
    out_b = ((np.arctan2(by - cy, bx - cx) + np.pi) / (2 * np.pi) * bins).astype(int) % bins
    hit = (by <= 1) | (by >= H - 2) | (bx <= 1) | (bx >= W - 2)
    sb = np.full(bins, float(scale))
    sb[np.unique(out_b[hit])] = 1.0
    sb = ndimage.minimum_filter1d(sb, 1, mode="wrap")
    sb = ndimage.uniform_filter1d(ndimage.maximum_filter1d(sb, 11, mode="wrap"), 31, mode="wrap")
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    if head:                                           # first undo the head shrink, then the hair shrink. The
        ay, ax = float(ys.max()), cx                   # bottom of her face/neck stays put (joined to her collar);
        fh = float(ys.max() - ys.min())                # the shrink grows to head_scale by the middle of her face
        hs = 1.0 - (1.0 - head_scale) * np.clip((ay - gy) / (0.5 * fh), 0.0, 1.0)
        gy, gx = ay + (gy - ay) / hs, ax + (gx - ax) / hs
    dy, dx = gy - cy, gx - cx
    r = np.hypot(dy, dx)
    bi = ((np.arctan2(dy, dx) + np.pi) / (2 * np.pi) * bins).astype(int) % bins
    re, sc = edge[bi], sb[bi]
    src_r = np.where(r > re, re + (r - re) / sc, r)      # beyond the face edge, take the color from farther out
    k = np.where(r > 0, src_r / np.maximum(r, 1e-6), 1.0)
    mx, my = (cx + dx * k).astype(np.float32), (cy + dy * k).astype(np.float32)
    wrgb = cv2.remap(rgb.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wa = cv2.remap(la, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if not cut:                                        # a scene: a 1-pixel soft rim so the outline is not jagged
        wa = np.clip(cv2.GaussianBlur(wa, (0, 0), 0.7), 0, 1)
    wa = wa * region * ~protect                        # only where hair (or her face) was, never over hands, keep
    oa = wa + ba * (1 - wa)
    with np.errstate(invalid="ignore", divide="ignore"):
        orgb = (wrgb * wa[..., None] + rgb * (ba * (1 - wa))[..., None]) / oa[..., None]
    orgb = np.where(oa[..., None] > 1e-4, orgb, GREY)
    # what the editor paints: inside the old hair place, wherever the moved hair does not fully cover it now
    if cut:
        fill = region & (wa < 0.5)
    else:
        fill = region & (oa < 0.99)
    fill = ndimage.binary_dilation(fill, iterations=grow) & ~protect & ~(wa > 0.5)
    if cut and alpha is not None:
        # leftover bits: strands of the old hair that were not counted as hair stay where they were, and once the hair
        # around them moves in they float on their own (Monika's ponytail tip by her hip, 2026-11-17). A small piece
        # that floats now, did not move, and was joined to her body before is taken out. Pieces that floated before
        # (Natsuki's ribbon ends) moved with the hair and stay.
        was_body = _largest(alpha > 0.5)
        lab, n = ndimage.label(oa > 0.5)
        if n > 1:
            sizes = ndimage.sum(oa > 0.5, lab, range(1, n + 1))
            main = 1 + int(np.argmax(sizes))
            for k in range(1, n + 1):
                part = lab == k
                if k != main and sizes[k - 1] < 0.02 * sizes[main - 1] and (wa[part] < 0.5).mean() > 0.5 \
                        and was_body[part].mean() > 0.5:
                    oa = np.where(ndimage.binary_dilation(part, iterations=2), 0.0, oa)
    photo = np.where(fill[..., None], GREY, orgb)
    editor = photo * oa[..., None] + GREY * (1 - oa[..., None]) if cut else photo
    # the places to paint are pre-filled with the colors around them, not flat grey: grey the editor did not fully
    # paint over stayed as light flecks along Yuri's cardigan where her hair had been (2026-11-18)
    # The colors come only from what is around the places other than her moved hair (the background, her neck,
    # her clothes): with her hair counted in, a big shrink pre-filled them with hair-colored blobs and the editor
    # painted a ghost of her old hair there (Natsuki at hair 0.68, 2026-11-18)
    # (scenes too: with flat grey patches instead, the editor left them flat grey - Natsuki scene cg1, 2026-11-18)
    if fill.any():
        e8 = (np.clip(np.where(fill[..., None], GREY, editor), 0, 1) * 255).astype(np.uint8)
        unknown = fill | ((wa > 0.5) & ~fill)
        e8 = cv2.inpaint(e8, unknown.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
        editor = np.where(fill[..., None], e8.astype(np.float32) / 255.0, editor)
    return {"photo": photo.astype(np.float32), "editor": editor.astype(np.float32), "fill": fill,
            "alpha": oa.astype(np.float32), "hair": wa > 0.5, "old_hair": old, "face": face}
