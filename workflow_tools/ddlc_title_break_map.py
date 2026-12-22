"""Find how the original broken title picture (menu_art_s_break) was cut from the four normal title drawings.

For every pixel of the broken picture: which drawing (s, y, n, m) it came from and how far it was moved (dx, dy),
or none (a block of colour drawn in, kept as it is). How: every drawing is tried at every shift on a half-size copy;
for each pixel the colour difference is averaged over the 9 x 9 patch around it (so edges and shapes count, not one
flat colour); each pixel takes the drawing and shift with the smallest patch difference. Then that answer is checked
at full size, where the shift is fine-tuned by up to 1 pixel. Writes break_map.npz in the log folder.
"""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter
import ddlc_title_photos as tp

W, H = 602, 1080
CODES = "symn"
MAX_ERR = 14            # mean colour difference over the patch (0-255) still counted as "came from there"


def canvas(code):
    """The drawing on the broken picture's 602 x 1080 canvas, left-aligned (the canvases are all 1080 tall)."""
    im = Image.open(os.path.join(tp.DRAW, f"menu_art_{code}.png")).convert("RGBA")
    c = Image.new("RGBA", (W, H))
    c.paste(im, (0, 0))
    return np.asarray(c).astype(np.float32)


def shifted(a, dx, dy):
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    xs, xd = (0, dx) if dx >= 0 else (-dx, 0)
    ys, yd = (0, dy) if dy >= 0 else (-dy, 0)
    out[yd:yd + h - abs(dy), xd:xd + w - abs(dx)] = a[ys:ys + h - abs(dy), xs:xs + w - abs(dx)]
    return out


def patch_err(brk, src, size):
    """Mean colour difference over the patch; pixels where either side is see-through count as far apart."""
    both = (brk[..., 3] > 128) & (src[..., 3] > 128)
    d = np.abs(brk[..., :3] - src[..., :3]).max(-1)
    d[~both] = 255
    return uniform_filter(d, size)


def build(brk, step, rng_x, rng_y, size):
    best = np.full(brk.shape[:2], 1e9, np.float32)
    who = np.full(brk.shape[:2], -1, np.int32)
    sx = np.zeros(brk.shape[:2], np.int32)
    sy = np.zeros(brk.shape[:2], np.int32)
    for ci, code in enumerate(CODES):
        src = canvas(code)[::step, ::step]
        for dx in rng_x:
            for dy in rng_y:
                e = patch_err(brk, shifted(src, dx, dy), size)
                m = e < best
                best[m], who[m], sx[m], sy[m] = e[m], ci, dx * step, dy * step
    return best, who, sx, sy


def main():
    full = np.asarray(Image.open(os.path.join(tp.DRAW, "menu_art_s_break.png")).convert("RGBA")).astype(np.float32)
    half = full[::2, ::2]
    best, who, sx, sy = build(half, 2, range(-60, 151), range(-60, 61), 5)
    # back to full size, then fine-tune each piece's shift by up to 1 pixel
    up = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1)[:H, :W]
    who, sx, sy = up(who), up(sx), up(sy)
    err = np.full((H, W), 1e9, np.float32)
    fx, fy = sx.copy(), sy.copy()
    srcs = [canvas(c) for c in CODES]
    keys = np.stack([who, sx, sy], -1).reshape(-1, 3)
    for ci, dx, dy in np.unique(keys, axis=0):
        if ci < 0:
            continue
        m = (who == ci) & (sx == dx) & (sy == dy)
        ys, xs = np.nonzero(m)
        y0, y1, x0, x1 = max(0, ys.min() - 6), ys.max() + 7, max(0, xs.min() - 6), xs.max() + 7
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                e = patch_err(full[y0:y1, x0:x1], shifted(srcs[ci], dx + a, dy + b)[y0:y1, x0:x1], 9)
                sub = m[y0:y1, x0:x1] & (e < err[y0:y1, x0:x1])
                err[y0:y1, x0:x1][sub] = e[sub]
                fx[y0:y1, x0:x1][sub] = dx + a
                fy[y0:y1, x0:x1][sub] = dy + b
    vis = full[..., 3] > 0
    took = vis & (err <= MAX_ERR)
    who = np.where(took, who, -1)
    print(f"explained {took.sum()} of {vis.sum()} visible pixels")
    for ci, code in enumerate(CODES):
        print(code, int((who == ci).sum()))
    np.savez_compressed(os.path.join(tp.LOGDIR, "break_map.npz"), who=who, dx=fx, dy=fy, err=err)
    # a picture of the map: each drawing its own colour, unexplained = the original pixel greyed
    pal = {0: (90, 160, 255), 1: (150, 60, 200), 2: (255, 120, 180), 3: (60, 200, 90)}
    vis_img = np.zeros((H, W, 3), np.uint8) + 40
    for ci, c in pal.items():
        vis_img[who == ci] = c
    Image.fromarray(vis_img).save(os.path.join(tp.LOGDIR, "break_map.png"))


if __name__ == "__main__":
    main()
