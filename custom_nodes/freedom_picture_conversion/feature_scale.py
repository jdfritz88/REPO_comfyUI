"""Natsuki's face parts made smaller inside her face (user, 2026-11-18: in the drawing her eyes, nose and head are
drawn oversized on purpose; in a lifelike photo that looks deformed - her eyes and nose, and maybe her mouth, must be
proportionately smaller to fit her smaller head).

How it works, like the "pinch" brush in a photo editor: each part (an eye, the nose, the mouth) is found by
insightface's 106-point face finder (buffalo_l). Inside an oval around the part, the picture is shrunk toward the
part's middle by `scale`; the skin around it is stretched a little to close the gap, fading back to unchanged a
short way out. Nothing is painted and nothing is invented: every pixel comes from the photo itself, so the
expression (the shape of the eyes, the brows, the gritted teeth) stays as it was, only smaller.

Point groups, read off a numbered picture of her photo (logs/ddlc_hair_scale/features/points.png), not from memory:
eye on the picture's left 33-42, eye on the right 87-96, brows 43-51 and 97-105, face outline 0-32, nose 72-86 (its lower part, 76-86 without 81, is what shrinks), mouth 52-71.
"""
import numpy as np

EYE_L = list(range(33, 43))
EYE_R = list(range(87, 97))
NOSE = list(range(72, 87))
NOSE_MID = [76, 77, 78, 79, 80, 82, 83, 84, 85, 86]   # the lower nose (81 sits up by the inner eye)
MOUTH = list(range(52, 72))
BROW_L = list(range(43, 52))
BROW_R = list(range(97, 106))
OUTLINE = list(range(0, 33))


def find_points(rgb8):
    """rgb8: H x W x 3 uint8 (RGB). Gives the 106 points of the biggest face (x, y)."""
    import cv2
    from insightface.app import FaceAnalysis
    fa = FaceAnalysis(name="buffalo_l", root=r"F:\Apps\freedom_system\REPO_comfyUI\models\insightface",
                      allowed_modules=["detection", "landmark_2d_106"], providers=["CPUExecutionProvider"])
    fa.prepare(ctx_id=-1, det_size=(640, 640))
    faces = fa.get(cv2.cvtColor(rgb8, cv2.COLOR_RGB2BGR))
    if not faces:
        raise ValueError("feature scale: no face found")
    f = max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))
    return f.landmark_2d_106.astype(np.float32)


PUPIL_L, PUPIL_R = 38, 88       # the middle of each pupil (read off points.png)


def shrink_iris(rgba, points, scale):
    """The drawing's anime eyes give her irises (the colored circles) that fill the whole eye opening; a real adult's
    iris is about 40% of the eye's width, with white showing on both sides (user, 2026-11-18: "Eyes still way too
    big!"). Each iris (with its pupil, dark rim and shine) is made `scale` times its size around its own middle, so
    where she looks does not change. Her eyelids and lashes stay where they are; the place the iris leaves inside
    the eye opening gets the white of her eye, a little darker under the upper lid, as in a real eye."""
    import cv2
    from scipy import ndimage
    H, W = rgba.shape[:2]
    out = rgba.astype(np.float32).copy()
    rgb8 = (np.clip(rgba[..., :3], 0, 1) * 255).astype(np.uint8)
    hsv = cv2.cvtColor(rgb8, cv2.COLOR_RGB2HSV)
    for idx in (EYE_L, EYE_R):
        q = points[idx]
        c0 = q.mean(0)
        ring = q[np.argsort(np.arctan2(q[:, 1] - c0[1], q[:, 0] - c0[0]))]
        opening = np.zeros((H, W), np.uint8)
        cv2.fillPoly(opening, [np.round(ring).astype(np.int32)], 1)
        opening = opening.astype(bool)
        # the iris is found by its color (her irises are strongly colored, skin and white are not), inside the opening
        # minus a thin strip along the lash line. Its widest row gives the circle's middle and size (the lids cut its
        # top and bottom, never its width); it never sits on the pupil point alone, which is high in the iris.
        inner = ndimage.binary_erosion(opening, iterations=1)
        col = (hsv[..., 1] > 90) & (hsv[..., 2] > 70) & inner
        if col.sum() < 6:
            continue
        lab, n = ndimage.label(col)
        k = 1 + int(np.argmax(ndimage.sum(col, lab, range(1, n + 1))))
        colm = ndimage.binary_fill_holes(lab == k)
        widths = colm.sum(1)
        ys = np.nonzero(widths >= 0.85 * widths.max())[0]
        cy = float(ys.mean())
        row = colm[int(round(cy))]
        xs = np.nonzero(row)[0]
        cx = (xs.min() + xs.max()) / 2.0
        r = (xs.max() - xs.min() + 1) / 2.0 + 1.0           # plus its thin dark rim
        gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
        disk = (gx - cx) ** 2 + (gy - cy) ** 2 <= r * r
        iris = disk & inner
        # the white of her eye: the median of the opening's light, low-color pixels; a little shade under the lid
        white = opening & ~ndimage.binary_dilation(iris, iterations=1) & (hsv[..., 2] > 150) & (hsv[..., 1] < 80)
        sclera = np.median(out[..., :3][white], 0) if white.sum() >= 4 else np.array([0.93, 0.90, 0.90], np.float32)
        top = np.nonzero(opening.any(1))[0]
        shade = 1.0 - 0.18 * np.clip(1.0 - (gy - top.min()) / max(1.0, 0.45 * (top.max() - top.min())), 0, 1)
        fillc = sclera[None, None, :] * shade[..., None]
        gone = iris
        base = out[..., :3].copy()
        base[gone] = fillc[gone]
        # the smaller iris: colors taken 1/scale farther out from the pupil; only what was iris counts
        mx = (cx + (gx - cx) / scale).astype(np.float32)
        my = (cy + (gy - cy) / scale).astype(np.float32)
        small = cv2.remap(out[..., :3], mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        sa = cv2.remap(iris.astype(np.float32), mx, my, cv2.INTER_LINEAR)
        sa = cv2.GaussianBlur(sa, (0, 0), 0.6) * inner
        out[..., :3] = base * (1 - sa[..., None]) + small * sa[..., None]
        # soften the new white's edge against the lids so it does not look cut out
        edge = ndimage.binary_dilation(gone, iterations=1) & ~ndimage.binary_erosion(gone, iterations=1)
        soft = cv2.GaussianBlur(out[..., :3], (0, 0), 0.7)
        out[..., :3] = np.where(edge[..., None] & (sa[..., None] < 0.5), soft, out[..., :3])
    return np.clip(out, 0.0, 1.0)


def _oval(p, idx, mid=None, pad_x=1.35, pad_y=1.8):
    q = p[idx]
    c = p[mid].mean(0) if mid else (q.min(0) + q.max(0)) / 2
    ax = max(4.0, (q[:, 0].max() - q[:, 0].min()) / 2 * pad_x)
    ay = max(4.0, (q[:, 1].max() - q[:, 1].min()) / 2 * pad_y)
    return c, ax, ay


def _unit(p, idx, mid, pad_x=1.12, pad_y=1.18):
    """an oval centered on the eye that holds the whole eye and brow (the eye shrinks in place; the brow comes
    down toward it by the same share)"""
    c = (p[mid].min(0) + p[mid].max(0)) / 2
    q = p[idx] - c
    return c, max(4.0, np.abs(q[:, 0]).max() * pad_x), max(4.0, np.abs(q[:, 1]).max() * pad_y)


def _dist(c, ax, ay, pts):
    return np.sqrt(((pts[:, 0] - c[0]) / ax) ** 2 + ((pts[:, 1] - c[1]) / ay) ** 2)


def _radial(d, scale, reach):
    """dest distance d (in the part's oval units) -> source distance. Up to d = scale the part itself, shrunk evenly
    (source = d / scale, so the whole part up to its oval edge 1 lands inside d <= scale); from scale to `reach` the
    skin around it is stretched to close the gap (a smooth curve that only goes up, so nothing folds); past
    `reach` nothing moves."""
    a, b = scale, reach
    m0, m1, dl = 1.0 / scale, 1.0, (b - 1.0) / (b - a)          # end slopes and the average slope between
    al, be = m0 / dl, m1 / dl
    if al * al + be * be > 9.0:                                  # keeps the curve rising (Fritsch-Carlson)
        tau = 3.0 / np.sqrt(al * al + be * be)
        m0, m1 = tau * al * dl, tau * be * dl
    t = np.clip((d - a) / (b - a), 0.0, 1.0)
    h = b - a
    mid = ((2 * t ** 3 - 3 * t ** 2 + 1) * 1.0 + (t ** 3 - 2 * t ** 2 + t) * h * m0
           + (-2 * t ** 3 + 3 * t ** 2) * b + (t ** 3 - t ** 2) * h * m1)
    return np.where(d <= a, d / scale, np.where(d >= b, d, mid))


def shrink_features(rgba, points, scale, mouth=False, eye_scale=None):
    """rgba: H x W x 4 float 0-1 (a cut-out photo; alpha is carried along). Each eye WITH its brow (one unit, so the
    look between brow and eye - the expression - stays), the nose (and the mouth if asked) are made `scale` times
    their size, each in place (`eye_scale`, when given, is the eyes' own size; the nose and mouth use `scale`). The skin around a part is stretched to fill in, and the stretch ends before any
    part that keeps its place (the mouth when it keeps its size, her jaw and cheek outline below the nose), so
    those never move (2026-11-18: the first try pulled her brows down into a squint and her upper lip up over her
    teeth). Gives the new H x W x 4."""
    import cv2
    H, W = rgba.shape[:2]
    nose_low = points[NOSE, 1].max()
    parts = [(_unit(points, EYE_L + BROW_L, EYE_L), EYE_L + BROW_L), (_unit(points, EYE_R + BROW_R, EYE_R), EYE_R + BROW_R),
             (_unit(points, NOSE_MID, NOSE_MID, 1.1, 1.1), NOSE_MID)]
    if mouth:
        parts.append((_unit(points, MOUTH, MOUTH, 1.15, 1.3), MOUTH))
    # a part's stretch ends before every other part (shrunk or not: the nose must not drag her upper lip up) and
    # before her jaw and cheek outline below the nose (at eye height the outline is her temple, under her hair)
    jaw = [i for i in OUTLINE if points[i, 1] > nose_low]
    others = {i: jaw + [j for (_, idx) in parts if idx is not own for j in idx] + ([] if mouth else MOUTH)
              for i, (_, own) in enumerate(parts)}
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    mx, my = gx.copy(), gy.copy()                      # one combined map, so the picture is resampled only once
    eye_scale = scale if eye_scale is None else eye_scale
    for n, ((c, ax, ay), own) in enumerate(parts):
        sc = eye_scale if n < 2 else scale
        reach = min(2.2, 0.97 * float(_dist(c, ax, ay, points[others[n]]).min()))
        # parts that sit very close (Natsuki "annoyed", 2026-11-18): a small least stretch, so the neighbor moves a
        # little; the fold check below still stops anything that would turn the picture over
        reach = max(reach, 1.25)
        d = np.sqrt(((gx - c[0]) / ax) ** 2 + ((gy - c[1]) / ay) ** 2)
        k = np.where(d > 1e-6, _radial(d, sc, reach) / np.maximum(d, 1e-6), 1.0 / sc).astype(np.float32)
        px, py = c[0] + (gx - c[0]) * k, c[1] + (gy - c[1]) * k
        mx, my = cv2.remap(mx, px, py, cv2.INTER_LINEAR), cv2.remap(my, px, py, cv2.INTER_LINEAR)
    # no fold anywhere: the map's local area stays positive
    jac = np.gradient(mx, axis=1) * np.gradient(my, axis=0) - np.gradient(mx, axis=0) * np.gradient(my, axis=1)
    if jac.min() <= 0.02:
        raise ValueError("feature scale: scale %.2f / eyes %.2f folds the picture (smallest local area %.2f)" % (scale, eye_scale, jac.min()))
    out = cv2.remap(rgba.astype(np.float32), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(out, 0.0, 1.0)


def move_eyes(rgba, points, gap_ratio=0.95, keep_right=0.3):
    """Puts her eyes where a real face has them (user, 2026-11-18: "the eyes ... are still in the wrong position,
    especially the left side eye"). Measured on version 7: the gap between her eyes was 1.3 eye widths (a real face
    has about 1, less when the head is turned) and her left eye had almost no cheek beside it. Each eye moves with its
    brow toward her nose until the gap is `gap_ratio` eye widths; the left eye takes most of the move (`keep_right` =
    the right eye's share). The skin around is stretched smoothly; nothing past the stretch moves."""
    import cv2
    H, W = rgba.shape[:2]
    L, Rr = points[EYE_L], points[EYE_R]
    width = (np.ptp(L[:, 0]) + np.ptp(Rr[:, 0])) / 2.0
    gap = Rr[:, 0].min() - L[:, 0].max()
    need = max(0.0, gap - gap_ratio * width)
    moves = [(EYE_L + BROW_L, EYE_L, need * (1 - keep_right)), (EYE_R + BROW_R, EYE_R, -need * keep_right)]
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    mx, my = gx.copy(), gy.copy()
    for idx, mid, dx in moves:
        c, ax, ay = _unit(points, idx, mid)
        ax2, ay2 = ax + abs(dx), ay + abs(dx) * 0.5          # room for the move
        d = np.sqrt(((gx - c[0] - dx) / ax2) ** 2 + ((gy - c[1]) / ay2) ** 2)
        t = np.clip((d - 0.8) / 1.0, 0.0, 1.0)
        w = (1.0 - t * t * (3 - 2 * t)).astype(np.float32)
        px, py = gx - dx * w, gy
        mx, my = cv2.remap(mx, px, py, cv2.INTER_LINEAR), cv2.remap(my, px, py, cv2.INTER_LINEAR)
    jac = np.gradient(mx, axis=1) * np.gradient(my, axis=0) - np.gradient(mx, axis=0) * np.gradient(my, axis=1)
    if jac.min() <= 0.02:
        raise ValueError("move eyes: the move folds the picture (smallest local area %.2f)" % jac.min())
    return np.clip(cv2.remap(rgba.astype(np.float32), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1)


def bulge(rgba, center, rx, ry, amount=1.18, reach=1.5):
    """makes a round part bigger in place, like a cheek puffed with air (user, 2026-11-18, Natsuki vomit: "Cheeks
    should be puffy"): inside the oval the picture is enlarged up to `amount` at the middle, fading to nothing at
    `reach` oval radii, so the outline bows outward. The picture editor would not puff her cheeks from words."""
    import cv2
    H, W = rgba.shape[:2]
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((gx - center[0]) / rx) ** 2 + ((gy - center[1]) / ry) ** 2)
    t = np.clip(d / reach, 0, 1)
    w = 1 - t * t * (3 - 2 * t)
    k = 1 - (1 - 1 / amount) * w
    mx, my = center[0] + (gx - center[0]) * k, center[1] + (gy - center[1]) * k
    jac = np.gradient(mx, axis=1) * np.gradient(my, axis=0) - np.gradient(mx, axis=0) * np.gradient(my, axis=1)
    if jac.min() <= 0.02:
        raise ValueError("bulge folds the picture")
    return np.clip(cv2.remap(rgba.astype(np.float32), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC,
                             borderMode=cv2.BORDER_REPLICATE), 0, 1)


def look_toward(rgba, points, fx=-0.28, fy=0.18):
    """turns her eyes: each iris (found by its color, as in shrink_iris) is moved inside its eye opening by fx eye
    widths across and fy eye heights down (negative fx = toward the picture's left), the place it leaves gets the
    white of her eye (user, 2026-11-18, Natsuki vomit: "Eyes should be look to lower left")."""
    import cv2
    from scipy import ndimage
    H, W = rgba.shape[:2]
    out = rgba.astype(np.float32).copy()
    hsv = cv2.cvtColor((np.clip(rgba[..., :3], 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
    for idx in (EYE_L, EYE_R):
        q = points[idx]; c0 = q.mean(0)
        ring = q[np.argsort(np.arctan2(q[:, 1] - c0[1], q[:, 0] - c0[0]))]
        op = np.zeros((H, W), np.uint8); cv2.fillPoly(op, [np.round(ring).astype(np.int32)], 1)
        opening = op.astype(bool); inner = ndimage.binary_erosion(opening, iterations=1)
        # the pink of her iris only (dark lashes along the lid were taken too at first and smeared her eyes); the
        # iris is that pink area's filled outline, so the dark pupil inside it comes along
        pink = ((hsv[..., 0] > 135) | (hsv[..., 0] < 8)) & (hsv[..., 1] > 50) & (hsv[..., 2] > 70) & inner
        lab, n = ndimage.label(pink)
        if not n:
            continue
        pink = lab == 1 + int(np.argmax(ndimage.sum(pink, lab, range(1, n + 1))))
        hull = np.zeros((H, W), np.uint8)
        cv2.fillConvexPoly(hull, cv2.convexHull(np.argwhere(pink)[:, ::-1].astype(np.int32)), 1)
        iris = hull.astype(bool) & inner
        dx, dy = fx * np.ptp(q[:, 0]), fy * np.ptp(q[:, 1])
        white = opening & ~ndimage.binary_dilation(iris, iterations=1) & (hsv[..., 2] > 130) & (hsv[..., 1] < 70)
        sclera = np.median(out[..., :3][white], 0) if white.sum() >= 4 else np.array([0.9, 0.86, 0.86], np.float32)
        base = out[..., :3].copy(); base[iris] = sclera
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        moved = cv2.warpAffine(out[..., :3], M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        ma = cv2.GaussianBlur(cv2.warpAffine(iris.astype(np.float32), M, (W, H)), (0, 0), 0.6) * inner
        out[..., :3] = base * (1 - ma[..., None]) + moved * ma[..., None]
    return np.clip(out, 0, 1)
