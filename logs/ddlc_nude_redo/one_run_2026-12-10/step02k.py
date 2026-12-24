import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map")
import keep_test as kt  # noqa: E402
import nodes as pm  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carry  # noqa: E402
from scipy import ndimage  # noqa: E402
from skimage import measure  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
REC = os.path.join(OUT, "scan_record.json")
NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()
CARRY, CMARKS = carry.earlier("2k")      # everything 2j handed on: every line and mark from 2b to 2j

rec = json.load(open(REC, encoding="utf-8"))
pose, items, face = rec["pose"], rec["items"], rec.get("face")
data = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))
src = Image.open(data["picture"]).convert("RGBA")
bg = Image.new("RGB", src.size, (255, 255, 255))
bg.paste(src, mask=src.split()[3])
rgb = np.asarray(bg)
alpha = np.asarray(src.split()[3]) > 128
H, W = alpha.shape
clothes = Image.open(os.path.join(HERE, NAME + ".mask_clothes.png")).convert("L")
boxes = [[pw["place"][0] - 26, pw["place"][1] - 26, pw["place"][0] + 26, pw["place"][1] + 26]
         for pw in (rec.get("accessories") or []) if pw.get("place")]

# the capture itself: seeds, sure background, a half-size cut, the cluster and strand rules, the matte
soft, facts = pm.hair_capture(rgb, alpha, pose, face, clothes, boxes, scale=768)
mask = soft > 0.5
n = int(mask.sum())
hx0, hy0, hx1, hy1 = [int(v) for v in (face or {}).get("head", [0, 0, W, H])[:4]]
hh, hw = max(8, hy1 - hy0), max(8, hx1 - hx0)
_, colword = pm._accessory_clauses(pm.GIRL)

if n < 200:
    for k in ("hair colour", "hair length", "hair side", "hair over face", "hair over shoulder", "hair over breast",
              "hair down the back", "hair strands", "hair spread", "hair direction"):
        items[k] = {"state": "not read", "why": "the capture found too little hair"}
else:
    items["hair colour"] = {"state": "seen", "why": colword or "her crown colour"}
    low = int(np.nonzero(mask.any(1))[0].max())
    reach = (low - hy1) / float(hh)
    bucket = ("to her shoulder" if reach < 0.6 else "to her chest" if reach < 1.6 else "to her waist" if reach < 2.6
              else "to her hip" if reach < 3.6 else "past her hip")
    items["hair length"] = {"state": "seen", "why": bucket}
    below = mask[hy1:, :]
    cx = (hx0 + hx1) / 2.0
    xs = np.nonzero(below.any(0))[0]
    mid = float(xs.mean()) if len(xs) else cx
    items["hair side"] = {"state": "seen",
                          "why": "down the back" if abs(mid - cx) < 0.25 * hw else
                                 ("her picture left" if mid < cx else "her picture right")}

    def share(box):
        x0, y0, x1, y1 = [int(v) for v in box]
        area = max(1, (min(x1, W) - max(x0, 0)) * (min(y1, H) - max(y0, 0)))
        return float(mask[max(y0, 0):y1, max(x0, 0):x1].sum()) / area

    items["hair over face"] = {"state": "seen" if share((hx0, hy0, hx1, hy1)) > 0.05 else "not seen",
                               "why": "%.0f%% of her face box" % (share((hx0, hy0, hx1, hy1)) * 100)}
    sh_y = int(hy1 + 0.15 * hh)
    items["hair over shoulder"] = {"state": "seen" if share((hx0 - 0.6 * hw, sh_y - 0.3 * hh, hx1 + 0.6 * hw,
                                                             sh_y + 0.3 * hh)) > 0.12 else "not seen",
                                   "why": "%.0f%% of the shoulder band" % (share((hx0 - 0.6 * hw, sh_y - 0.3 * hh,
                                                                                 hx1 + 0.6 * hw, sh_y + 0.3 * hh)) * 100)}
    br_y = sh_y + 1.1 * hh
    items["hair over breast"] = {"state": "seen" if share((hx0 - 0.5 * hw, br_y - 0.5 * hh, hx1 + 0.5 * hw,
                                                           br_y + 0.5 * hh)) > 0.08 else "not seen",
                                 "why": "%.0f%% of the breast band" % (share((hx0 - 0.5 * hw, br_y - 0.5 * hh,
                                                                             hx1 + 0.5 * hw, br_y + 0.5 * hh)) * 100)}
    waist = int(pose.get("hip_y") or (hy1 + 2 * hh)) - int(0.25 * hh)
    back = mask[sh_y:min(H, waist), :]
    body = alpha[sh_y:min(H, waist), :]
    back_share = float(back.sum()) / max(1, body.sum())          # hair against her whole back, not a centre strip
    items["hair down the back"] = {"state": "seen" if back_share > 0.25 else "not seen",
                                   "why": "%.0f%% of the bare band below her shoulders" % (back_share * 100)}

    lab_img, num = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab_img, range(1, num + 1)) if num else []
    strands = int(sum(1 for sz in sizes if 40 <= sz < 6000))
    items["hair strands"] = {"state": "seen" if strands else "not seen", "why": "%d loose strands" % strands}
    masses = int(sum(1 for sz in sizes if sz >= 800)) if len(sizes) else 0
    widths = mask.sum(1)
    widest = int(np.argmax(widths))
    items["hair spread"] = {"state": "seen" if masses else "not seen",
                            "why": "%d masses, widest row %d at %.0f%% of her width"
                                   % (masses, widest, 100.0 * widths[widest] / max(1, W))}
    # direction: the spread of each mass against the head line, out and down, or hanging
    from skimage.feature import structure_tensor, structure_tensor_eigenvalues
    g = np.asarray(bg.convert("L") if hasattr(bg, "convert") else bg).astype(float)
    Arr = structure_tensor(g, sigma=2, order="rc")
    l1, l2 = structure_tensor_eigenvalues(Arr)
    if masses:
        main = int(np.argmax(sizes)) + 1
        yy, xx = np.nonzero(lab_img == main)
        slope = float(np.polyfit(xx, yy, 1)[0]) if len(xx) > 50 else 0.0
        spread = float(np.percentile(np.abs(xx - cx), 90) / max(1, W) * 100)
        dirword = ("thrown outward and down" if spread > 12 and slope >= -0.4 else
                   "hanging straight down" if slope > 0.4 else "swept to one side")
        items["hair direction"] = {"state": "seen",
                                   "why": "%s, %d masses, the outer tips %.0f%% of her width from her middle"
                                          % (dirword, masses, spread)}
    else:
        items["hair direction"] = {"state": "not seen", "why": "no mass big enough to judge"}

# the masks go down beside the run's pictures, one soft and one hard, for the later steps and the paint
Image.fromarray((soft * 255).astype(np.uint8)).save(os.path.join(OUT, NAME + ".hair_soft.png"))
Image.fromarray((mask * 255).astype(np.uint8)).save(os.path.join(OUT, NAME + ".hair_mask.png"))
pose["hair_mask"] = NAME + ".hair_mask.png"
pose["hair_soft"] = NAME + ".hair_soft.png"
json.dump(rec, open(REC, "w", encoding="utf-8"), default=str)

# the card: her at twice size with the capture's outline and the mass marks, then every answer
z = 2
im = ImageEnhance.Brightness(bg.resize((bg.width * z, bg.height * z), Image.LANCZOS)).enhance(0.62)
d = carry.Recorder(ImageDraw.Draw(im), z, "2k", CMARKS)
if n:
    for contour in sorted(measure.find_contours(mask.astype(float), 0.5), key=len, reverse=True)[:4]:
        line = [(float(c[1]) * z, float(c[0]) * z) for c in contour[::3]]
        if len(line) > 3:
            d.line(line, fill=(150, 60, 190), width=3)
    lab_img, num = ndimage.label(mask)
    for i in range(1, num + 1):
        part = lab_img == i
        if part.sum() >= 800:
            ys, xs = np.nonzero(part)
            d.line([(float(xs.mean()) * z, float(ys.min()) * z), (float(xs.mean()) * z, float(ys.max()) * z)],
                   fill=(220, 120, 0), width=2)

panel = 700
headh = 100
out = Image.new("RGB", (im.width + panel, headh + im.height), (255, 255, 255))
out.paste(im, (0, headh))
dd = ImageDraw.Draw(out)
b = ImageFont.truetype("arial.ttf", 22)
f = ImageFont.truetype("arial.ttf", 17)
s = ImageFont.truetype("arial.ttf", 15)
dd.text((12, 10), "STEP 2k  -  her hair, captured from her own picture", fill=(0, 0, 0), font=b)
dd.text((12, 40), "Seeds from her crown, a graph cut bounded by her clothes, face and outline, then a matte.", fill=(60, 60, 60), font=f)
dd.text((12, 64), "FROM: %s   cut %d dots at size %d, %d clusters kept, %d specks out, %d loose strands kept"
        % (os.path.basename(data["picture"]), facts["cut_px"], facts["scale"], facts["kept_clusters"],
           facts["specks"], facts["orphans_kept"]), fill=(60, 60, 60), font=s)

x = im.width + 16
maxw = panel - 34
y = headh + 10
y = carry.print_carried(dd, x, y, CARRY, f, s, maxw)
dd.text((x, y + 6), "HER HAIR", fill=(0, 0, 0), font=f)
y += 30
HAIR = ("hair colour", "hair length", "hair side", "hair over face", "hair over shoulder", "hair over breast",
        "hair down the back", "hair strands", "hair spread", "hair direction")
for name in HAIR:
    info = items[name]
    for part in carry.wrap(dd, "%s: %s - %s" % (name, info["state"], info.get("why") or ""), s, maxw):
        dd.text((x, y), part, fill=(110, 60, 170) if info["state"] == "seen" else (120, 120, 120), font=s)
        y += 18
    y += 4
out = out.crop((0, 0, out.width, max(headh + im.height, y + 20)))
p = os.path.join(OUT, "step02k_hair.jpg")
out.save(p, quality=93)
carry.write("2k", carry.item_lines(items, HAIR), d.marks)
print(p)
print("hair dots", n, "| masses", items["hair spread"]["why"], "| direction", items["hair direction"]["why"])
