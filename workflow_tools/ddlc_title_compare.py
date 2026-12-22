"""Side-by-side sheet for the DDLC title photos: drawing | photo | photo over the drawing's outline (red)."""
import os, sys
import numpy as np
from PIL import Image
import ddlc_title_photos as tp

def sheet(pairs, out):
    tiles = []
    for draw_p, photo_p in pairs:
        d = Image.open(draw_p).convert("RGBA"); W, H = d.size
        p = Image.open(photo_p).convert("RGBA") if os.path.exists(photo_p) else Image.new("RGBA", (W, H))
        def on_grey(im):
            g = Image.new("RGBA", im.size, (200, 200, 200, 255)); g.alpha_composite(im); return g
        ov = on_grey(p).convert("RGB")
        a = np.asarray(d.getchannel("A")) >= 128
        edge = a ^ np.roll(a, 1, 0) | a ^ np.roll(a, 1, 1)
        arr = np.asarray(ov).copy(); arr[edge] = (255, 0, 0)
        row = Image.new("RGB", (W * 3, H), (200, 200, 200))
        row.paste(on_grey(d).convert("RGB"), (0, 0)); row.paste(on_grey(p).convert("RGB"), (W, 0)); row.paste(Image.fromarray(arr), (2 * W, 0))
        tiles.append(row)
    tw = sum(t.width for t in tiles); sh = Image.new("RGB", (tw, 1080), (200, 200, 200)); x = 0
    for t in tiles: sh.paste(t, (x, 0)); x += t.width
    sh.save(out)

if __name__ == "__main__":
    look, codes, out = sys.argv[1], sys.argv[2].split(","), sys.argv[3]
    sheet([(os.path.join(tp.DRAW, f"menu_art_{c}.png"), os.path.join(tp.LOOKS[look], "menu", f"menu_art_{c}.png")) for c in codes], out)
