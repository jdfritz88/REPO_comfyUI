# =============================================================================
# FREEDOM SYSTEM - picture conversion: blank the face in the outline picture (2026-11-16)
#
# Why: the outline picture (the drawing's lines, given to the Qwen editor as picture 2) holds the hair, the head,
# the hands and the pose exactly where the drawing has them - but it also holds the drawing's big eye and mouth
# lines, and the photo's face then stays doll-like (measured in logs\ddlc_exact_match_test, options f / m / n).
# This whitens the outline picture inside the face, so the face can become a real one while everything around it
# stays traced. The face's own outline (jaw, cheeks) is kept: only the inside, shrunk by `keep_edge` pixels, goes.
#
# How the face is found, from the drawing itself: skin = bright, lightly coloured, warm pixels (red >= green >=
# blue, saturation 0.04-0.30, brightness > 0.85); the largest patch of skin is the face (hands and neck are
# smaller); its convex hull covers the eyes, brows and mouth, which are not skin colour. Checked by eye on six looks
# of all four women on 2026-11-16 (logs\picture_conversion_2026-11-16\RECORD.md).
# =============================================================================
import numpy as np


def face_mask(drawing, keep_edge=8):
    """drawing: HxWx3 floats 0-1. Returns an HxW bool mask of the face's inside (False everywhere if no face)."""
    from scipy import ndimage
    from scipy.spatial import ConvexHull
    from matplotlib.path import Path
    r, g, b = drawing[..., 0], drawing[..., 1], drawing[..., 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    skin = (mx > 0.85) & (sat > 0.04) & (sat < 0.30) & (r >= g) & (g >= b - 0.02)
    lab, n = ndimage.label(skin)
    if n == 0:
        return np.zeros(skin.shape, bool)
    sizes = ndimage.sum(skin, lab, range(1, n + 1))
    face = lab == (1 + int(np.argmax(sizes)))
    ys, xs = np.nonzero(face)
    pts = np.stack([xs, ys], 1)
    hull = pts[ConvexHull(pts).vertices]
    yy, xx = np.mgrid[0:skin.shape[0], 0:skin.shape[1]]
    inside = Path(hull).contains_points(np.stack([xx.ravel(), yy.ravel()], 1)).reshape(skin.shape)
    if keep_edge > 0:
        inside = ndimage.binary_erosion(inside, iterations=int(keep_edge))
    return inside


def blank_face(drawing, lines, keep_edge=8):
    """drawing, lines: HxWx3 floats 0-1 (lines = black lines on white, any size). Returns lines with the face's
    inside made white, and the mask used (at the lines' size)."""
    from PIL import Image
    mask = face_mask(drawing, keep_edge)
    if mask.shape != lines.shape[:2]:
        mask = np.array(Image.fromarray(mask.astype(np.uint8) * 255).resize(
            (lines.shape[1], lines.shape[0]), Image.NEAREST)) > 127
    out = lines.copy()
    out[mask] = 1.0
    return out, mask
