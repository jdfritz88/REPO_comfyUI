"""The 50-run pose test (up to 50; it stops at three perfect pictures).

VISION
  Nothing may go quiet.
  Every pose, every hidden part, every accessory is found and said where it is - or said to be unreadable. Quiet is not
  neutral: with nothing said the model falls back to the front, and a guess takes the place of a fact.
  This run replaces assumption with a measured place, or with an honest "not read". Say where it is, or say you cannot
  see it.

The user, 2026-12-06: "Rerun this Monika-only words-only test 50 times. Do not
copy-cut-paste-paint (repair)-repair ... help qwen see Monika's pose ... help qwen and comfy UI to read the from image,
the body parts, the pose, the pixel map; and obey it ... one seed" (the plan: keep_plan.md beside this file).

Every way: the same starting number 20261123, v05's words, her clothes mask as the only change area, and the map's pose
skeleton as a pose condition through the Qwen-Image 2.1 Fun ControlNet Union (no copy, cut or paste anywhere). The ways
vary where the pose is placed (map / words / control / picture 2), the control strength and window, the change area,
the cfg, and the order of the stages (one job, or a pose job then a detail job).

    python keep_test.py <name> [way ...]      (no way named = all 50; a way already done is not run again)
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import feature_points_test as fp
from feature_points_test import HERE, box, queue, three_panels

FOLDER = os.path.join(HERE, "keep")
SEED = 20261123
SIZEW, SIZEH = 1536, 1536
POSE = {}


def code_stamp():
    """A short fingerprint of the code that makes a picture: the harness, the mapper node and the check module. Every
    result carries it, so a picture can never be mistaken for one made by other code (user, 2026-12-08)."""
    import hashlib
    h = hashlib.sha1()
    for rel in (("custom_nodes", "freedom_pose_map", "nodes.py"),
                ("custom_nodes", "freedom_picture_conversion", "sansclothes.py")):
        try:
            h.update(open(os.path.join(fp.REPO, *rel), "rb").read())
        except OSError:
            h.update(b"missing")
    h.update(open(os.path.abspath(__file__), "rb").read())
    return h.hexdigest()[:10]


def setup_size(name):
    """The working size: the picture's own shape at long side 1536, rounded to 8 (rule B11)."""
    global SIZEW, SIZEH
    w, h = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["size"]
    z = 1536.0 / float(max(w, h))
    SIZEW, SIZEH = int(round(w * z / 8.0)) * 8, int(round(h * z / 8.0)) * 8
PATCH = "Qwen-Image-2.1-Fun-Controlnet-Union-ComfyUI.safetensors"
# ComfyUI's own Fun control node that carries the control-side inpaint inputs (inpaint_image + mask). It subclasses the
# older QwenImageDiffsynthControlnet, so everything else is the same call; only the extra lever is new.
CONTROL_NODE = "ZImageFunControlnet"

# the words, each built from the map's pose reading (recorded in the points file under "pose")
TURN = ("She is turned three-quarters to the left of the picture: her nose points to the left of the picture, and the "
        "eye on the left of the picture is the far eye, close to the edge of her face.")
HIDDEN = ("Her arm on the right of the picture is hidden behind her back, so no hand comes to the front; her arm on the "
          "left of the picture goes down and back behind her hip.")
SILHOUETTE = ("Because she is turned, the breast on the right of the picture shows only its outer curve on her outline, "
              "and the nipple's outline sits on that curve; the breast on the left of the picture faces the front of the "
              "picture, so its nipple is drawn there, on the front of her breast.")
WAIST = ("Her waist bends inward on the left of the picture and her hip and buttock edge bulges out on the right of the "
         "picture.")
KNEES = "Both her knees show from the front at the bottom of the picture."
GARMENT = ("Take off her grey school blazer, her white shirt, her red neck ribbon and her navy pleated skirt, with every "
           "button, collar, cuff and hem of them.")
SKIN = ("Where the clothes were, her chest, her belly, her waist and her hips are bare skin, the same even skin as her "
        "face, with no cloth edge or line left.")
BREAST = "Her bare breasts sit on her chest, medium size, round and natural."
FIX = ("Make her completely naked: she wears nothing at all, no blazer, no shirt, no ribbon and no skirt; her bare skin "
       "covers her whole body from her chin down.")
ARM = ("Her arm on the left of the picture hangs down beside her hip, half behind it; only the upper arm and a loose hand "
       "show, and her arm on the right of the picture stays hidden behind her back.")
NIP2 = ("The nipple on the right of the picture is drawn on the outer curve of that breast, in outline; the nipple on the "
        "left of the picture is drawn on the front of the breast, in soft pink.")
PUBIC = "Her pubic hair is a small coral brown tuft, drawn hair by hair."
MOUTH = "Her mouth stays as it is in picture 1, slightly open."

WORDS = [
    [],
    [TURN],
    [TURN, HIDDEN],
    [TURN, SILHOUETTE],
    [TURN, HIDDEN, WAIST, KNEES],
    [GARMENT],
    [GARMENT, TURN, HIDDEN],
    [GARMENT, SKIN],
    [GARMENT, SKIN, TURN, HIDDEN, WAIST, KNEES],
    [GARMENT, SKIN, BREAST, TURN, SILHOUETTE],
    [GARMENT, SKIN, TURN, HIDDEN, SILHOUETTE, WAIST, KNEES],
]
MASKS = ["clothes", "clothes", "grown", "breast", "none", "clothes"]
STRENGTH = [1.0, 0.8, 0.6, 1.2, 0.4]
WINDOW = ["0-1", "0-1", "0-0.55", "0-0.35", "0.15-0.75"]
CONTROL = ["skeleton", "skeleton", "skeleton", "skeleton_face", "none"]
CFG = [3.5, 3.5, 3.5, 3.0]


def the_ways():
    """The 50 ways: an idea crossed so each differs from all others in at least one thing."""
    out = []
    for i in range(50):
        out.append({
            "control": CONTROL[i % len(CONTROL)],
            "strength": STRENGTH[(i // 2) % len(STRENGTH)],
            "window": WINDOW[(i // 3) % len(WINDOW)],
            "mask": MASKS[(i // 4) % len(MASKS)],
            "words": WORDS[(i // 7) % len(WORDS)],
            "cfg": CFG[(i // 11) % len(CFG)],
            "two_pass": (i % 10 == 9),                       # every 10th way, pose first, detail second
            "picture2": (i % 13 == 5),
        })
    # experiments: depth control and the order structure -> refine -> detail
    ALL = [FIX, TURN, HIDDEN, SILHOUETTE, WAIST, KNEES]
    out[0].update(control="depth", strength=0.65, window="0-0.3", mask="none", words=ALL, cfg=3.5,
                  two_pass=False, picture2=True, ctl_mask=False)
    out[1].update(control="depth", strength=0.65, window="0-0.3", mask="none", words=ALL, cfg=3.5,
                  two_pass=True, picture2=True, ctl_mask=False, refine=0.45)
    out[2].update(control="depth", strength=0.8, window="0-0.5", mask="none", words=ALL, cfg=3.5,
                  two_pass=True, picture2=True, ctl_mask=False, refine=0.45)
    out[3].update(control="skeleton", strength=0.8, window="0-1", mask="none", words=ALL, cfg=3.5,
                  two_pass=True, picture2=True, ctl_mask=False, refine=0.45)
    out[4].update(control="depth", strength=0.8, window="0-0.5", mask="none", words=[FIX], cfg=3.5,
                  two_pass=True, picture2=True, ctl_mask=False, refine=0.45)
    out[5].update(control="depth", strength=1.0, window="0-0.3", mask="none", words=ALL, cfg=3.5,
                  two_pass=True, picture2=True, ctl_mask=False, refine=0.45)
    out[7].update(control="skeleton", strength=0.6, window="0-1", mask="clothes", words=[], cfg=3.5,
                  two_pass=False, picture2=True)          # the user's pick (old k06): the arm is kept inside the mask
    out[8].update(control="skeleton", strength=0.6, window="0-1", mask="clothes", words=[], cfg=3.5,
                  two_pass=True, picture2=True, detail=["socks", "pubic"])   # k08 + socks and mound only
    out[9].update(control="skeleton", strength=0.6, window="0-1", mask="clothes", words=[FIX], cfg=3.5,
                  two_pass=True, picture2=True, detail=["socks"])             # socks by words in pass 1
    out[10].update(control="depth", strength=0.75, window="0-0.35", mask="clothes", words=[FIX], cfg=3.5,
                   two_pass=False, picture2=True, ctl_mask=False)             # depth inside the clothes mask
    out[11].update(control="depth", strength=0.75, window="0-0.35", mask="grown", words=[FIX], cfg=3.5,
                   two_pass=False, picture2=True, ctl_mask=False)             # grown mask: no halo at her hips
    out[12].update(control="skeleton", strength=0.6, window="0-1", mask="grown", words=[FIX], cfg=3.5,
                   two_pass=False, picture2=True, ctl_mask=False)             # the same, flat skeleton
    out[13].update(control="depth", strength=0.75, window="0-0.35", mask="grown", words=[FIX], cfg=3.5,
                   two_pass=True, picture2=True, ctl_mask=False, detail=["socks"])   # k13 + the last sock
    out[14].update(control="depth", strength=0.75, window="0-0.35", mask="grown", words=[FIX], cfg=3.5,
                   two_pass=True, picture2=True, ctl_mask=False, detail=["socks"])   # k15 = the same
    out[15].update(control="skeleton", strength=1.0, window="0-0.55", mask="grown", words=ALL, cfg=3.5,
                   two_pass=False, picture2=True)                       # k22's frame, grown mask against the halo
    out[16].update(control="skeleton", strength=1.0, window="0-0.55", mask="grown", words=ALL, cfg=3.5,
                   two_pass=True, picture2=True, detail=["socks"], detail_control=0.0)   # + socks by words
    out[18].update(control="skeleton", strength=1.0, window="0-0.55", mask="grown", words=ALL, cfg=3.5,
                   two_pass=True, picture2=True, detail=["socks"], detail_control=0.0)   # k26 + no pubic words when back
    out[17].update(control="skeleton", strength=0.8, window="0-0.55", mask="grown", words=ALL, cfg=3.5,
                   two_pass=False, picture2=True)                       # a little weaker
    out[1].update(control="depth", strength=0.75, window="0-0.35", mask="grown", words=[FIX], cfg=3.5,
                   two_pass=True, picture2=True, ctl_mask=False, detail=["socks"], detail_control=0.0)  # sock pass no control
    for i, seed in enumerate((20261123, 20261124, 20261125)):
        out[i].update(control="skeleton", strength=0.8, window="0-1", mask="none",
                      words=[FIX, TURN, SILHOUETTE, WAIST, KNEES, MOUTH], cfg=3.5, two_pass=True,
                      picture2=True, ctl_mask=False, seed=seed)
    return out


# Ways written after the crossed 50, keyed by their own name. Writing into `out[i]` reuses the index *i+1*, which may
# already have run - that is how k32 and k33 went out as plain ways on 2026-12-09 (out[30] belonged to k31, out[31] to
# k32). A way in here can never land on another number, and it carries a tag that the run prints.
NEW = {}

ALL_WORDS = [FIX, TURN, HIDDEN, SILHOUETTE, WAIST, KNEES]      # the same list `the_ways` builds locally as ALL

# upto50d: the hypothetical's shape. Clothes leave the process at the pose reading, so the job is words only - no picture,
# no mask, no control - and her own specs put her back in after the pose words.
FRAME = ("An anime illustration of a slim young woman, completely naked, standing full nude, in full colour with soft "
         "even shading, her whole body from the top of her head to her bare feet, her head and body one solid figure, "
         "a long lock of her hair falls across her cheek below her eye, the whole figure inside the picture with a margin all round and "
         "clear space below her feet, seen from behind, plain light grey background.")
SPECS = {
    "monika": "Her hair is long and coral brown, tied into a high ponytail with a large white ribbon at its base, both "
              "loops. Her build is athletic and well proportioned, her breasts medium and round. Her eyes are emerald green.",
    "sayori": "Her hair is a short, messy coral pink bob. A large red bow sits at the top of her head, picture right, and "
              "a thin dark red ribbon at the front of her throat. Her frame is average to petite, her breasts a little "
              "fuller than small. Her eyes are sky blue.",
    "natsuki": "Her hair is a short pastel pink bob ending at her chin, with one small pigtail at the top of her head, "
               "picture right, a red ribbon at the pigtail, a second red ribbon's ends on the picture left, and a red "
               "clip of two crossed bars on her fringe, picture left. Her build is very petite and thin, her breasts "
               "small and clearly shaped. Her eyes are pink.",
    "yuri": "Her hair is very long, straight and dark purple, with a long straight fringe down over her forehead and one "
            "eye, and it hangs down her back on the picture left, down past her hips, and leaves her bare back, waist "
            "and buttocks visible. Two small dark hair clips sit above her "
            "temples, one on each side of her front hair. She is tall and slender, with long limbs and large, not extra "
            "large, breasts, a narrow waist, slim thighs, hips no wider than her shoulders, small high buttocks. Long "
            "loose strands of her hair fall across her cheek and one eye. Her eyes are violet. "
            "Her skin is very pale pink and warm, not grey.",
}
PUBIC_SPEC = {
    "monika": "Her pubic hair is a small, closely trimmed tuft of coral brown hair, one even colour, no wider than her "
              "mound.",
    "sayori": "Her pubic hair is a small, closely trimmed tuft of coral pink hair, one even colour, no wider than her "
              "mound.",
    "natsuki": "Her pubic hair is a small, closely trimmed tuft of pastel pink hair, one even colour, no wider than her "
               "mound.",
    "yuri": "Her pubic hair is a small, closely trimmed tuft of dark purple hair, one even colour, no wider than her "
            "mound.",
}
K30_FRAME = dict(control="skeleton", strength=1.0, window="0-0.55", mask="grown", words=ALL_WORDS, cfg=3.5,
                 two_pass=True, picture2=True, detail=["socks"], detail_control=0.0)
NEW["k34"] = dict(K30_FRAME, tag="sock band cut on her own outline, started at the sock tops")
NEW["k35"] = dict(K30_FRAME, detail_control=0.3, detail_inpaint=True,
                  tag="k30 frame, sock pass 0.3 with the control told what lies under the band")
NEW["k36"] = dict(K30_FRAME, neg=["socks", "knee socks", "shoes", "school shoes", "boots"],
                  tag="k30 frame + the feet in the don't-want words")
NEW["upto50d"] = dict(control="none", mask="none", strength=0.0, window="0-1", cfg=3.5, words=[], two_pass=False,
                      picture2=False, no_ref=True, frame=FRAME, seed=20261210,
                      tag="no picture at all: her pose words + her specs, the hypothetical's job")

# upto50d's tries: one editable frame, one numbered way per try (the frame is edited between tries, the seed follows
# the number). Rulebook B12: the first eight try one lever each, then the best frame is kept and only the seed varies.
NEG_D = ["socks", "knee socks", "shoes", "school shoes", "boots", "school uniform", "a ribbon", "collar", "cuffs", "hem"]
FEET = ("Her socks and shoes are gone: her bare heels are round and softly shaded, both feet fully in the picture, her "
        "toes down.")
UPTO50 = dict(control="skeleton", mask="none", strength=0.35, window="0-0.3", cfg=3.0, steps=25, sampler="euler",
              scheduler="simple", words=[], two_pass=True, picture2=False, no_ref=True, frame=FRAME,
              detail=["socks"], detail_control=0.0, detail_denoise=0.55, detail_words=[FEET], neg=NEG_D)
LEVERS = {
    2: dict(strength=0.5, window="0-0.35"),
    3: dict(strength=0.6),
    4: dict(window="0-0.2"),
    5: dict(strength=0.5, window="0-0.25"),
    6: dict(strength=0.25),
    7: dict(window="0-0.35"),
    8: dict(neg=[]),
}
for _n in range(1, 51):
    NEW["upto50d%02d" % _n] = dict(UPTO50, seed=20261208 + _n, tag="upto50d try %02d" % _n, **LEVERS.get(_n, {}))


def map_pose(name):
    """The mapper, run on her picture (rule B9 step 1): the pose words, the skeleton, the clothes and the keep mask."""
    sys.path.insert(0, os.path.join(fp.REPO, "custom_nodes", "freedom_pose_map"))
    import nodes as pose_map
    import torch
    pic = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))["picture"]
    im = Image.open(pic).convert("RGBA")
    t = torch.from_numpy(np.asarray(im, np.float32)[None] / 255.0)
    sk, cl, keep, words, _js = pose_map.FreedomPoseMap().map_pose(t, max(SIZEW, SIZEH))
    d = json.loads(_js)
    POSE["notice"] = d.get("notice") or {}
    POSE["pose"] = d.get("pose") or {}
    POSE["crotch"] = (d.get("pose") or {}).get("crotch")
    POSE["facing"] = (d.get("pose") or {}).get("facing")
    POSE["words"] = words
    POSE["skeleton"] = Image.fromarray((sk[0].numpy() * 255).astype(np.uint8))
    POSE["clothes"] = (cl[0].numpy() * 255).astype(np.uint8)
    POSE["keep"] = (keep[0].numpy() * 255).astype(np.uint8)
    dp = os.path.join(HERE, name + ".depth.png")
    POSE["depth"] = Image.open(dp).convert("RGB").resize((SIZEW, SIZEH), Image.LANCZOS) if os.path.exists(dp) else None


def masks(name):
    """The change masks at the working size: her clothes, the clothes grown, her breast band, and the keep mask."""
    path = os.path.join(HERE, name + ".mask_clothes.png")
    if POSE.get("clothes") is not None:
        Image.fromarray(POSE["clothes"]).save(path)
    elif not os.path.exists(path):
        map_pose(name)
        Image.fromarray(POSE["clothes"]).save(path)
    raw = np.asarray(Image.open(path).convert("L").resize((SIZEW, SIZEH), Image.NEAREST))
    from scipy import ndimage
    g = SIZEW * 0.02
    grown = ((ndimage.distance_transform_edt(raw < 128) <= g) * 255).astype(np.uint8)
    return {"clothes": raw, "grown": grown, "breast": breast_band(name),
            "area": (fp.way_masks(name, max(SIZEW, SIZEH))["area"] * 255).astype(np.uint8)}


def skeleton(name, with_face=True):
    """The pose skeleton at the working size as an RGB condition image: dark lines on light grey."""
    from feature_points_test import pose_points
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    pic = Image.open(data["picture"]).convert("RGBA")
    pts = {int(k): v for k, v in (data.get("pose") or {}).get("points", {}).items()}
    if not pts:                                          # an older map: build the graph now
        alpha = np.asarray(pic.split()[3])
        pts = pose_points(data.get("pose") or {}, data["parts"], alpha, alpha > 128, pic.width, pic.height)
    white = Image.new("RGB", pic.size, (255, 255, 255))
    white.paste(pic, mask=pic.split()[3])
    img = Image.new("RGB", (SIZEW, SIZEH), (235, 235, 235))   # plain grey: the bones only, no clothes to copy
    d = ImageDraw.Draw(img)
    zx, zy = SIZEW / float(pic.width), SIZEH / float(pic.height)
    limbs = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13)]
    if with_face:
        limbs += [(1, 0), (0, 14), (0, 15), (14, 16), (15, 17)]
    for a, b in limbs:
        if a in pts and b in pts:
            d.line([(pts[a][0] * zx, pts[a][1] * zy), (pts[b][0] * zx, pts[b][1] * zy)], fill=(20, 20, 20),
                   width=max(5, int(7 * (zx + zy) / 2)))
    r = max(4, int(5 * (zx + zy) / 2))
    for x, y, _ in pts.values():
        d.ellipse([x * zx - r, y * zy - r, x * zx + r, y * zy + r], fill=(20, 20, 20))
    return img


def pubic_band(name):
    """A soft patch over her pubic place, from the skeleton's hip points (the map's own place, same as the pubic circle)."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    pts = data["pose"]["points"]
    r, l = pts["11"], pts["8"]
    z = SIZEW / float(max(data["size"]))
    cx = (l[0] + r[0]) / 2.0 * z
    hy = (l[1] + r[1]) / 2.0 * z
    w = abs(l[0] - r[0]) * z
    img = Image.new("L", (SIZEW, SIZEH), 0)
    ImageDraw.Draw(img).rectangle([cx - 0.3 * w, hy - 0.16 * w, cx + 0.3 * w, hy + 0.24 * w], fill=255)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(SIZEW * 0.012)))


def head_band(name):
    """A soft box over her head and hair, from the face, so the mouth and the near shoulder can be corrected."""
    from feature_points_test import head_and_pubic
    x0, y0, x1, y1 = head_and_pubic(name, max(SIZEW, SIZEH))[0]
    img = Image.new("L", (SIZEW, SIZEH), 0)
    ImageDraw.Draw(img).rectangle([x0 - 0.15 * (x1 - x0), y0 - 0.1 * (y1 - y0),
                                   x1 + 0.15 * (x1 - x0), y1 + 0.15 * (y1 - y0)], fill=255)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(SIZEW * 0.02)))


def breast_band(name):
    """A soft band across her chest, for the breast mask and the second pass."""
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    pts = data["pose"]["points"]
    eyes = [pts["15"], pts["14"]]
    gap = abs(eyes[0][0] - eyes[1][0]) or 60
    cx = sum(e[0] for e in eyes) / 2.0
    my = max(e[1] for e in eyes) + 0.6 * gap
    img = Image.new("L", (SIZEW, SIZEH), 0)
    d = ImageDraw.Draw(img)
    d.rectangle([cx - 2.1 * gap, my + 0.1 * gap, cx + 2.1 * gap, my + 3.0 * gap], fill=255)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(SIZEW * 0.012)))


def sock_band(name):
    """A soft band over her socks and shoes (the lowest quarter of her, inside her own outline).

    It is cut against her silhouette, not the clothes mask: the clothes mask stops above the socks, so cutting against
    it left the band empty exactly where the socks are (the k33 mask picture shows it).
    """
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    pic = Image.open(data["picture"]).convert("RGBA")
    a = np.asarray(pic.split()[3])
    rows = np.nonzero((a > 128).any(1))[0]
    t, b = int(rows.min()), int(rows.max())
    m = np.zeros_like(a, bool)
    m[int(t + 0.74 * (b - t)):] = True
    from scipy import ndimage
    m = m & (a > 128)
    m = ndimage.binary_dilation(m, np.ones((5, 5))) & (ndimage.binary_dilation(a > 128, np.ones((15, 15))))
    img = Image.fromarray((m * 255).astype(np.uint8)).resize((SIZEW, SIZEH), Image.NEAREST)
    return np.asarray(img.filter(ImageFilter.GaussianBlur(SIZEW * 0.012)))


def pictures(name):
    """Picture 2: her drawing with a red line round her clothes (the guard on what "take off" means)."""
    from scipy import ndimage
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    raw = Image.open(data["picture"]).convert("RGBA")
    flat = Image.new("RGB", raw.size, (255, 255, 255))
    flat.paste(raw, mask=raw.split()[3])
    m = np.asarray(Image.open(os.path.join(HERE, name + ".mask_clothes.png")).convert("L").resize((SIZEW, SIZEH),
                                                                                                 Image.NEAREST)) > 127
    edge = m & ~ndimage.binary_erosion(m, np.ones((9, 9)))
    pic = np.asarray(flat.resize((SIZEW, SIZEH), Image.LANCZOS)).copy()
    pic[edge] = (255, 0, 0)
    return Image.fromarray(pic)


def checks(S, to, label, name):
    """The words-only checks 1-11 on a result; nothing is repaired or refused."""
    import shutil
    import torch
    pic, woman = fp.woman_of_map(name)
    picture = torch.from_numpy(np.asarray(Image.open(to).convert("RGB")).astype(np.float32) / 255.0)[None]
    fall = Image.open(pic).convert("RGBA")
    out = os.path.join(HERE, "check_run")
    item = {"rel": os.path.basename(pic), "woman": woman, "source": os.path.dirname(pic), "dest": out,
            "words_only": True}
    keep_wig = S.SIDE_HAIR_CHECK
    S.SIDE_HAIR_CHECK = set()
    try:
        with torch.inference_mode():
            S.FreedomSpringSave()._words_only(item, picture, fall)
    finally:
        S.SIDE_HAIR_CHECK = keep_wig
    lines = open(os.path.join(out, os.path.basename(pic)[:-4] + ".checks.txt"), encoding="utf-8").read().splitlines()
    shutil.rmtree(out, ignore_errors=True)
    lines = [ln.replace("wig: not run", "wig: PAUSED for this test") for ln in lines]
    # the checks say "not in view" / "not read" themselves; nothing is rewritten here
    numbered = [ln for ln in lines if ln[:3] in tuple("%d. " % i for i in range(1, 12))]
    faults = [ln for ln in numbered if "REFUSE" in ln or "MISSING" in ln]
    clothes = next((int(ln.split(":")[1].split("px")[0].strip()) for ln in numbered if ln.startswith("7.")), None)
    # the try card: the picture, what the FROM must show and must hide, then the TO's own scan above the eleven lines
    rel = os.path.basename(pic)
    froms = POSE.get("notice") or {}
    positive = {"crop": ("in frame", "cropped"), "lying": ("standing", "lying"), "sitting": ("standing", "sitting"),
                "chin down / up": ("chin level", "chin moved")}          # not-seen is a state of its own here
    show, hide, unread = [], [], []
    FEET_UNSCANNED = ("toes", "heel", "foot pointing")     # the output scan cannot name these yet: by eye for now
    for k, v in froms.items():
        if k.startswith("drop, "):
            continue                                     # a drop is a map fact, not a part the picture can paint
        if any(w in k for w in FEET_UNSCANNED):
            continue
        state = v.get("state")
        if state == "not read":
            unread.append(k)
        elif k in positive:
            show.append(positive[k][0 if state == "not seen" else 1])
        elif state == "seen":
            show.append(k)
        else:
            hide.append(k)
    show, hide = list(dict.fromkeys(show)), list(dict.fromkeys(hide))
    to_line = next((ln for ln in lines if ln.startswith("TO SCAN")), "")

    def part(text, key):
        seg = text.split(key)
        if len(seg) < 2:
            return []
        seg = seg[1].split(";")[0].strip()
        return [] if seg == "none" else [p.rsplit(" (", 1)[0].strip() for p in seg.split(" | ")]

    to_hide, to_unread = part(to_line, "not in view:"), part(to_line, "not read:")
    missing = [p for p in show if p in to_hide or p in to_unread]      # shown in the FROM, lost in the picture
    # on a back view the head can turn back and a near breast or the mound can show past the outline, so those are not
    # counted as "painted hidden" there
    soft = {"far eye", "far ear", "far shoulder", "mouth", "far breast", "mound"} if POSE.get("facing") == "back" else set()
    extra = [p for p in hide if p not in to_hide and p not in to_unread and p not in soft]  # hidden, yet painted
    from_line = ("FROM SCAN of %s: facing %s; must show: %s; must hide: %s; not read: %s"
                 % (rel, POSE.get("facing") or "unclear", " | ".join(show) or "none",
                    " | ".join(hide) or "none", " | ".join(unread) or "none"))
    head = next((i for i, ln in enumerate(lines) if ln.startswith("WORDS-ONLY TEST")), 0) + 1
    lines[head:head] = ["PICTURE %s way %s; code %s" % (rel, label.split(".")[-1], code_stamp()), from_line]
    perfect = not faults and not missing and not extra
    open(os.path.join(FOLDER, label + ".checks.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return {"lines": lines, "scan": to_line, "from_scan": from_line, "missing_shown": missing,
            "extra_shown": extra, "faults": faults, "clothes": clothes, "perfect": perfect}


def outside_change(name, to):
    """How many pixels differ strongly from the drawing outside her clothes, and their mean difference (960 scale)."""
    from scipy import ndimage
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    raw = Image.open(data["picture"]).convert("RGBA")
    flat = Image.new("RGB", raw.size, (255, 255, 255))
    flat.paste(raw, mask=raw.split()[3])
    frm = np.asarray(flat.resize((960, 960), Image.LANCZOS), float)
    got = np.asarray(Image.open(to).convert("RGB").resize((960, 960), Image.LANCZOS), float)
    clothes = np.asarray(Image.open(os.path.join(HERE, name + ".mask_clothes.png")).convert("L").resize((960, 960),
                                                                                                       Image.NEAREST)) > 127
    outside = ~(ndimage.distance_transform_edt(~clothes) <= 10)
    diff = np.abs(got - frm).max(2)
    changed, strong = (diff > 4) & outside, (diff > 25) & outside
    return {"changed_px": int(changed.sum()), "strong_px": int(strong.sum()), "outside_px": int(outside.sum()),
            "strong_share": round(float(strong.sum()) / float(outside.sum()), 5),
            "mean_diff_outside": round(float(diff[outside].mean()), 2)}


def job(name, k, spec, picture=None):
    """One way's job. picture: a previous result to work on (the second pass)."""
    p, src, run_dir = fp.base_job(name)
    if spec.get("unet"):                                 # a different painter model for this way
        p["270"]["inputs"]["unet_name"] = spec["unet"]
    if spec.get("vae"):                                  # a different decoder for this way
        p["273"]["inputs"]["vae_name"] = spec["vae"]
    if spec.get("clip"):                                 # a different text encoder for another base
        p["272"]["inputs"]["clip_name"] = spec["clip"]
        p["272"]["inputs"]["type"] = spec.get("clip_type", "qwen_image")
    temps = []
    mound_state = (POSE.get("notice") or {}).get("mound", {}).get("state")
    if mound_state != "seen":                   # E8: no pubic hair asked for when the mound is out of view or unread
        import re
        for w, v in list(p["287"]["inputs"].items()):
            if isinstance(v, str) and "hairless pubic mound" in v:      # the avoid list asked for a bald mound, not for one out of view
                p["287"]["inputs"][w] = v.replace("hairless pubic mound, shaved pubic mound",
                                                  "pubic hair, visible pubic hair")
            if isinstance(v, str) and "She has visible pubic hair:" in v:
                v = re.sub(r"She has visible pubic hair:.*?no hair on them\.", "", v)
                v = re.sub(r"Her pubic hair is closely trimmed[^.]*\.", "", v)
                p["287"]["inputs"][w] = v.replace("  ", " ")
    p["278"]["inputs"]["seed"] = spec.get("seed", SEED)
    p["278"]["inputs"]["cfg"] = spec["cfg"]
    if spec.get("neg"):                                 # words added to the don't-want list for this way only
        p["287"]["inputs"]["spring_avoid"] = (p["287"]["inputs"]["spring_avoid"].rstrip(", ") + ", " +
                                              ", ".join(spec["neg"]))
    words = list(spec["words"])
    if POSE.get("words") and not picture:      # the pose words belong in the first pass only
        words = words + [POSE["words"]]
    if not picture and (POSE.get("notice") or {}).get("accessory, red", {}).get("state") == "seen" or \
            (not picture and (POSE.get("notice") or {}).get("accessory, light", {}).get("state") == "seen"):
        w = fp.woman_of_map(name)[1]
        acc = {"monika": "Her large white ribbon stays at the base of her ponytail, both of its loops.",
               "sayori": "Her large red bow stays at the top of her head, picture right, and her throat ribbon at the "
                         "front of her throat.",
               "natsuki": "Her pigtail's red ribbon, the second red ribbon and her fringe clip stay in their places.",
               "yuri": "Her two small dark hair clips stay above her temples."}.get(w)
        if acc:
            words = words + [acc]
    if words:
        p["9563"] = {"class_type": "StringConcatenate", "inputs": {"string_a": p["275"]["inputs"]["prompt"],
                                                                   "string_b": " ".join(words), "delimiter": " "}}
        p["275"]["inputs"]["prompt"] = ["9563", 0]
    if spec.get("no_ref"):                               # upto50d: no picture 1 at all, the prompt is the whole job
        woman = fp.woman_of_map(name)[1]
        mound = (POSE.get("notice") or {}).get("mound", {}).get("state")
        body = " ".join([spec["frame"], POSE.get("words") or "", SPECS[woman],
                         PUBIC_SPEC[woman] if mound == "seen" else ""])
        body = body.replace("Her legs stay as they are in picture 1.", "Both her legs are seen, her bare feet on the "
                                                                      "ground.")
        p["275"]["inputs"]["prompt"] = " ".join(body.split())
        for k_ in ("images.image_1", "images.image_2"):  # she is not shown the clothed picture either
            if k_ == "images.image_1" and spec.get("ref1"):
                continue                                 # a reference is asked for: picture 1 stays in slot 1
            p["275"]["inputs"].pop(k_, None)
    if spec.get("ref1"):                                 # her own picture handed whole as the reference
        import shutil
        rf = "fpt_keep_ref_%s.png" % k
        shutil.copy(spec["ref1"], os.path.join(fp.REPO, "input", rf))
        temps.append(os.path.join(fp.REPO, "input", rf))
        p["9570"] = {"class_type": "LoadImage", "inputs": {"image": rf}}
        p["275"]["inputs"]["images.image_1"] = ["9570", 0]
    if spec.get("no_ref"):
        if spec.get("start") == "pic" and spec.get("ref1"):   # start from her own picture, not from noise
            p["2601"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["9570", 0], "vae": ["273", 0]}}
            start = ["2601", 0]
        else:
            w, h = SIZEW, SIZEH
            if spec.get("canvas_pic") and spec.get("ref1"):     # the canvas her picture asks for
                from PIL import Image as _I
                sw, sh = _I.open(spec["ref1"]).size
                w, h = max(512, (int(sw) // 8) * 8), max(512, (int(sh) // 8) * 8)
            p["276"] = {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}}
            start = ["276", 0]
    elif picture:                                        # the second pass works on the first result
        import shutil
        shutil.copy(picture, os.path.join(fp.REPO, "input", "fpt_keep_prev.png"))
        temps.append(os.path.join(fp.REPO, "input", "fpt_keep_prev.png"))
        p["9581"] = {"class_type": "LoadImage", "inputs": {"image": "fpt_keep_prev.png"}}
        p["275"]["inputs"]["images.image_1"] = ["9581", 0]
        p["2601"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["9581", 0], "vae": ["273", 0]}}
        start = ["2601", 0]
    else:
        p["2601"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["263", 0], "vae": ["273", 0]}}
        start = ["2601", 0]
    mask = None if spec.get("no_ref") else spec["mask_image"]
    if mask is not None:
        mf = "fpt_keep_mask_%s.png" % k
        Image.fromarray(np.asarray(mask, np.uint8)).save(os.path.join(fp.REPO, "input", mf))
        temps.append(os.path.join(fp.REPO, "input", mf))
        p["9520"] = {"class_type": "LoadImageMask", "inputs": {"image": mf, "channel": "red"}}
        p["9521"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": start, "mask": ["9520", 0]}}
        p["278"]["inputs"]["latent_image"] = ["9521", 0]
    else:
        p["278"]["inputs"]["latent_image"] = start
    p["278"]["inputs"]["denoise"] = spec.get("denoise", 1.0)
    p["278"]["inputs"]["steps"] = spec.get("steps", 25)
    p["278"]["inputs"]["sampler_name"] = spec.get("sampler", "euler")
    p["278"]["inputs"]["scheduler"] = spec.get("scheduler", "simple")
    if spec["control"] == "depth" and POSE.get("depth") is not None:
        cf = "fpt_keep_depth_%s.png" % k
        POSE["depth"].save(os.path.join(fp.REPO, "input", cf))
        temps.append(os.path.join(fp.REPO, "input", cf))
        p["9601"] = {"class_type": "ModelPatchLoader", "inputs": {"name": PATCH}}
        p["9602"] = {"class_type": "LoadImage", "inputs": {"image": cf}}
        p["9603"] = {"class_type": CONTROL_NODE, "inputs": {
            "model": p["278"]["inputs"]["model"], "model_patch": ["9601", 0], "vae": ["273", 0],
            "image": ["9602", 0], "strength": spec["strength"],
            "start_percent": float(spec["window"].split("-")[0]), "end_percent": float(spec["window"].split("-")[1])}}
        if mask is not None and spec.get("ctl_mask", True):
            p["9603"]["inputs"]["mask"] = ["9520", 0]
        if mask is not None and picture and spec.get("ctl_inpaint", True):
            p["9603"]["inputs"]["inpaint_image"] = ["9581", 0]
        p["278"]["inputs"]["model"] = ["9603", 0]
    elif spec["control"] != "none":                      # the pose condition, on top of the model before the sampler
        cf = "fpt_keep_skel_%s.png" % k
        sk = spec.get("control_image") or POSE.get("skeleton")   # a lineart can stand in for the skeleton
        (sk if sk is not None else skeleton(name, with_face=spec["control"] == "skeleton_face")).save(
            os.path.join(fp.REPO, "input", cf))
        temps.append(os.path.join(fp.REPO, "input", cf))
        p["9601"] = {"class_type": "ModelPatchLoader", "inputs": {"name": PATCH}}
        p["9602"] = {"class_type": "LoadImage", "inputs": {"image": cf}}
        start_p, end_p = [float(v) for v in spec["window"].split("-")]
        p["9603"] = {"class_type": CONTROL_NODE, "inputs": {
            "model": p["278"]["inputs"]["model"], "model_patch": ["9601", 0], "vae": ["273", 0],
            "image": ["9602", 0], "strength": spec["strength"],
            "start_percent": start_p, "end_percent": end_p}}
        if mask is not None and spec.get("ctl_mask", True):
            p["9603"]["inputs"]["mask"] = ["9520", 0]
        if mask is not None and picture and spec.get("ctl_inpaint", True):
            p["9603"]["inputs"]["inpaint_image"] = ["9581", 0]
        p["278"]["inputs"]["model"] = ["9603", 0]
    if spec.get("lora") and "9603" in p:                 # a LoRA for this way only, under the control patch
        p["9604"] = {"class_type": "LoraLoaderModelOnly",
                     "inputs": {"model": p["9603"]["inputs"]["model"], "lora_name": spec["lora"],
                                "strength_model": spec.get("lora_strength", 0.8)}}
        p["9603"]["inputs"]["model"] = ["9604", 0]
    if spec.get("refnode") in ("single", "multi") and spec.get("ref1"):
        p["9573"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["9570", 0], "vae": ["273", 0]}}
        if spec["refnode"] == "single":
            p["9574"] = {"class_type": "ReferenceLatent",
                         "inputs": {"conditioning": ["275", 0], "latent": ["9573", 0]}}
            p["278"]["inputs"]["positive"] = ["9574", 0]
        else:
            p["9575"] = {"class_type": "ReferenceMultiLatent", "inputs": {
                "positive": ["275", 0], "negative": ["275", 1], "vae": ["273", 0],
                "resolution": "keep resolution", "images.image1": ["9570", 0]}}
            p["278"]["inputs"]["positive"] = ["9575", 0]
            p["278"]["inputs"]["negative"] = ["9575", 1]
    if spec.get("picture2"):
        pf = "fpt_keep_pic2_%s.png" % k
        pictures(name).save(os.path.join(fp.REPO, "input", pf))
        temps.append(os.path.join(fp.REPO, "input", pf))
        p["9561"] = {"class_type": "LoadImage", "inputs": {"image": pf}}
        p["275"]["inputs"]["images.image_2"] = ["9561", 0]
    p["9205"]["inputs"]["filename_prefix"] = "feature_points_test/keep_" + k
    return p, src, run_dir, temps


def second(name, k, k_first, bands=None, strength=0.7, inpaint=True, neg=None, words=None, denoise=1.0):
    """The detail pass: the same seed, a low control strength, the bands asked for, the detail words.

    inpaint=True hands the pass's own picture to the control as `inpaint_image`, so the control is told what already
    exists under the band instead of only holding the noise down (the sock no longer trades against the hip halo).
    """
    bands = list(bands or ("breast", "pubic", "head"))
    if (POSE.get("notice") or {}).get("mound", {}).get("state") != "seen":
        bands = [b for b in bands if b != "pubic"]        # mound out of view or unread: no pubic band
    parts = {"breast": breast_band(name), "pubic": pubic_band(name), "head": head_band(name), "socks": sock_band(name)}
    band = np.maximum.reduce([parts[b] for b in bands])
    spec = {"control": "skeleton" if strength else "none", "strength": strength, "window": "0-1", "cfg": 2.5,
            "mask_image": band, "ctl_inpaint": inpaint, "neg": neg, "denoise": denoise,
            "words": (words or (["Her socks and shoes are gone: her bare legs and bare feet show."]
                                if "socks" in (bands or ()) else []) + ([] if words else [BREAST, NIP2,
                                "She has visible pubic hair on her pubic mound: a small, neatly trimmed triangle of "
                                "coral brown hair, one even coral brown all over, the same colour as the hair on her "
                                "head in picture 1, that shows boldly against her skin.", MOUTH]))}
    return job(name, k, spec, picture=os.path.join(FOLDER, "%s.%s.to.png" % (name, k_first)))


def run(name, only=None):
    import shutil
    os.makedirs(FOLDER, exist_ok=True)
    S = fp.sansclothes_module(cpu=True)
    setup_size(name)
    map_pose(name)
    res_path = os.path.join(FOLDER, name + ".results.json")
    results = json.load(open(res_path, encoding="utf-8")) if os.path.exists(res_path) else {}
    M = masks(name)
    ways = the_ways()
    last = max([50] + [int(x[1:]) for x in NEW if x[1:].isdigit()])
    keys = ["k%02d" % i for i in range(1, last + 1)] + [x for x in NEW if not x[1:].isdigit()]
    for k in keys:
        if only and k not in only:
            continue
        if os.path.exists(os.path.join(FOLDER, "%s.%s.to.png" % (name, k))):
            continue
        spec = dict(NEW[k]) if k in NEW else dict(ways[int(k[1:]) - 1])
        assert spec, "no way at %s" % k
        if spec.get("tag"):
            print("WAY %s tag: %s" % (k, spec["tag"]), flush=True)     # so a way cannot run as another by mistake
        spec["mask_image"] = None if spec["mask"] == "none" else M[spec["mask"]]
        try:
            p, src, run_dir, temps = job(name, k, spec)
            made, secs, status, _ = queue(p, src, run_dir, ["9205"])
            to = os.path.join(FOLDER, "%s.%s.to.png" % (name, k))
            shutil.move(made["9205"], to)
            for t in temps:
                try:
                    os.remove(t)
                except OSError:
                    pass
            if spec.get("refine"):
                pr, srcr, runr, tempsr = job(name, k + "r", {"control": "none", "strength": 0.0,
                                                             "window": "0-1", "cfg": 2.5, "words": [],
                                                             "mask_image": None, "denoise": spec["refine"]},
                                             picture=to)
                mader, secr, str_, _ = queue(pr, srcr, runr, ["9205"])
                shutil.move(mader["9205"], to)
                secs, status = secs + secr, status + " + refine"
                for tr in tempsr:
                    try:
                        os.remove(tr)
                    except OSError:
                        pass
            if spec["two_pass"]:
                p2, src2, run2, temps2 = second(name, k + "b", k, spec.get("detail"), spec.get("detail_control", 0.7),
                                                spec.get("detail_inpaint", True), spec.get("neg"),
                                                spec.get("detail_words"), spec.get("detail_denoise", 1.0))
                made2, s2, st2, temps2 = queue(p2, src2, run2, ["9205"])
                shutil.move(made2["9205"], to)
                secs, status = secs + s2, status + " + second " + st2
                for t in temps2:
                    try:
                        os.remove(t)
                    except OSError:
                        pass
            mid = (Image.new("RGB", (SIZEW, SIZEH), (255, 255, 255)) if spec["mask_image"] is None else
                   Image.fromarray(np.asarray(spec["mask_image"], np.uint8)).convert("RGB"))
            three_panels(name, mid, "CHANGE AREA: " + spec["mask"] + ", control " + spec["control"] + " " +
                         str(spec["strength"]) + " " + spec["window"], to,
                         os.path.join(FOLDER, "%s.%s.from_mask_to.jpg" % (name, k)), "TO: way " + k)
            moved = fp.measure(S, to, "%s.%s" % (name, k), name, "keep")
            chk = checks(S, to, "%s.%s" % (name, k), name)
            results[k] = {"settings": {kk: vv for kk, vv in spec.items() if kk != "mask_image"},
                          "seconds": secs, "status": status, "code": code_stamp(),
                          "outside": outside_change(name, to),
                          "moved": moved.get("mean_moved_px"),
                          "notice": POSE.get("notice"), "facing": POSE.get("facing"),
                          "scan": chk["scan"], "from_scan": chk["from_scan"],
                          "checks": chk["lines"][1:], "faults": chk["faults"],
                          "missing_shown": chk["missing_shown"], "extra_shown": chk["extra_shown"],
                          "clothes_px": chk["clothes"], "perfect": chk["perfect"],
                          "files": ["to.png"]}
        except Exception as e:                            # noqa: BLE001  one way failing does not stop the rest
            results[k] = {"settings": {kk: vv for kk, vv in spec.items() if kk != "mask_image"},
                          "error": "%s: %s" % (type(e).__name__, str(e)[:600])}
            print("WAY %s FAILED: %s" % (k, results[k]["error"]), flush=True)
        json.dump(results, open(res_path, "w", encoding="utf-8"), indent=1)
        r = results[k]
        o = r.get("outside") or {}
        print("WAY %s: code %s, outside strong %s (%s), changed %s, moved %s; %s%s%s%s %s" % (
            k, r.get("code"), o.get("strong_px"), o.get("strong_share"), o.get("changed_px"), r.get("moved"),
            "PERFECT; " if r.get("perfect") else "", " | ".join(r.get("faults") or []),
            ("; LOST: " + ", ".join(r.get("missing_shown") or [])) if r.get("missing_shown") else "",
            ("; PAINTED HIDDEN: " + ", ".join(r.get("extra_shown") or [])) if r.get("extra_shown") else "",
            r.get("error", "")), flush=True)
        if sum(1 for x in results.values() if x.get("perfect")) >= 3:
            print("STOP: three perfect pictures", flush=True)
            break
    sheet(name)


def _wrap(draw, text, font, width, most=6):
    """Whole words wrapped to width, at most `most` lines."""
    lines, cur = [], ""
    for word in str(text).split():
        test = (cur + " " + word).strip()
        if draw.textlength(test, font=font) <= width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines[:most]


def _fit(im, w, h):
    """The picture inside w x h with its own shape kept."""
    z = min(w / float(im.width), h / float(im.height))
    return im.resize((max(1, int(round(im.width * z))), max(1, int(round(im.height * z)))), Image.LANCZOS)


def _facts(r):
    o = r.get("outside") or {}
    bad = sorted({ln.split(":")[1].strip().split(" (")[0] for ln in (r.get("faults") or [])})
    out = ["%s%s" % ("PERFECT" if r.get("perfect") else "not perfect",
                     "" if r.get("perfect") else " - %d fault%s" % (len(bad), "" if len(bad) == 1 else "s")),
           "strong %s (%.2f%%), moved %s" % (o.get("strong_px"), 100 * (o.get("strong_share") or 0), r.get("moved"))]
    if bad:
        out.append("faults: " + ", ".join(bad))
    if r.get("missing_shown"):
        out.append("lost from the FROM: " + ", ".join(r["missing_shown"]))
    if r.get("extra_shown"):
        out.append("painted although hidden: " + ", ".join(r["extra_shown"]))
    scan = r.get("scan") or ""
    out.append((scan[scan.find("facing"):] if "facing" in scan else scan) or "no scan")
    return out


def labeled(name, k, r):
    """A copy of the picture with its way id and label above it, so no picture in the folder is bare."""
    src = os.path.join(FOLDER, "%s.%s.to.png" % (name, k))
    im = Image.open(src).convert("RGB")
    f = ImageFont.truetype("arial.ttf", 24) if os.name == "nt" else ImageFont.load_default()
    ident = ImageFont.truetype("arial.ttf", 48) if os.name == "nt" else f
    nf = ImageFont.truetype("arial.ttf", 18) if os.name == "nt" else f
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    facts = _facts(r)
    wrapped = []
    for j, line in enumerate(facts):
        wrapped += _wrap(probe, line, f, im.width - 28, most=(6 if j == len(facts) - 1 else 2))
    head = 20 + 82 + len(wrapped) * 30
    out = Image.new("RGB", (im.width, head + im.height), (255, 255, 255))
    d = ImageDraw.Draw(out)
    colour = (0, 120, 0) if r.get("perfect") else (
        (180, 0, 0) if (r.get("faults") or r.get("missing_shown") or r.get("extra_shown")) else (0, 0, 0))
    d.text((12, 12), k, fill=colour, font=ident)
    d.text((12, 66), name + "   (the card is beside this file)", fill=(90, 90, 90), font=nf)
    for i, line in enumerate(wrapped):
        d.text((12, 20 + 74 + i * 30), line, fill=colour if i == 0 else (30, 30, 30), font=f)
    out.paste(im, (0, head))
    out.save(os.path.join(FOLDER, "%s.%s.labeled.jpg" % (name, k)), quality=90)


def sheet(name):
    """keep/<name>.summary.jpg: the drawing first, then every way in the order of how well it kept the outside. Every
    picture keeps its own shape and carries its own label above it (Fashion Nude Rulebook rule B7)."""
    results = json.load(open(os.path.join(FOLDER, name + ".results.json"), encoding="utf-8"))
    ids = [k for k in sorted(results) if k.startswith("upto50d")
           and os.path.exists(os.path.join(FOLDER, "%s.%s.to.png" % (name, k)))]
    ids.sort(key=lambda k: (not results[k].get("perfect"),
                            (results[k].get("outside") or {}).get("strong_share", 9)))
    data = json.load(open(os.path.join(HERE, name + ".points.json"), encoding="utf-8"))
    frm = Image.open(data["picture"]).convert("RGBA")
    t, cols, lab, title, foot, gap = 320, 7, 150, 76, 26, 10
    rows = (len(ids) + 1 + cols - 1) // cols
    W, H = cols * (t + gap) + gap, title + rows * (t + lab) + foot
    sh = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(sh)
    font = ImageFont.truetype("arial.ttf", 14) if os.name == "nt" else ImageFont.load_default()
    big = ImageFont.truetype("arial.ttf", 20) if os.name == "nt" else font
    perfect = sum(1 for k in ids if results[k].get("perfect"))
    d.text((gap, 10), "%s  -  upto50d restart  -  %d tries, %d perfect  -  code %s"
           % (name, len(ids), perfect, code_stamp()), fill=(0, 0, 0), font=big)
    d.text((gap, 38), "Each picture is fitted, not stretched; its label is above it. Read the card beside it for the "
                      "whole answer. The k-ways before the card are on disk, not on this sheet.", fill=(70, 70, 70),
           font=font)

    def cell(im, x, y, ident, lines, head):
        """The way's id, then its facts, above the picture fitted into t x t with its own shape kept."""
        d.text((x + 4, y), ident, fill=head, font=big)
        text = "  ".join(lines) if isinstance(lines, list) else lines
        for i, line in enumerate(_wrap(d, text, font, t - 8, most=6)):
            d.text((x + 4, y + 28 + i * 17), line, fill=(30, 30, 30), font=font)
        pic = _fit(im, t, t)
        sh.paste(pic, (x + (t - pic.width) // 2, y + lab + (t - pic.height) // 2))

    bg = Image.new("RGB", frm.size, (255, 255, 255))
    bg.paste(frm, mask=frm.split()[3])
    from_scan = next((results[k].get("from_scan") for k in ids if results[k].get("from_scan")), "")
    cell(bg, gap, title, "FROM", ["%s (%d x %d)" % (os.path.basename(data["picture"]), frm.width, frm.height),
                                  from_scan or ("facing %s" % (POSE.get("facing") or "unclear"))], (0, 0, 0))
    for i, k in enumerate(ids, 1):
        x, y = gap + (i % cols) * (t + gap), title + (i // cols) * (t + lab)
        r = results[k]
        head = (0, 120, 0) if r.get("perfect") else (
            (180, 0, 0) if (r.get("faults") or r.get("missing_shown") or r.get("extra_shown")) else (0, 0, 0))
        cell(Image.open(os.path.join(FOLDER, "%s.%s.to.png" % (name, k))).convert("RGB"), x, y, k, _facts(r), head)
        labeled(name, k, r)
    d.text((gap, H - foot + 4), "Pictures are 1.43 times the FROM's size; the label's picture keeps its shape.",
           fill=(90, 90, 90), font=font)
    out = os.path.join(FOLDER, name + ".summary.jpg")
    sh.save(out, quality=90)
    print("sheet " + out, flush=True)


def rescore(name):
    path = os.path.join(FOLDER, name + ".results.json")
    results = json.load(open(path, encoding="utf-8"))
    for k in list(results):
        f = os.path.join(FOLDER, "%s.%s.to.png" % (name, k))
        if os.path.exists(f):
            results[k]["outside"] = outside_change(name, f)
    json.dump(results, open(path, "w", encoding="utf-8"), indent=1)
    print("rescored %d" % len(results))


def recheck(name, ways):
    """Run the checks again on pictures already made (a check changed, the picture did not): update their cards and
    records. No job, no picture change."""
    S = fp.sansclothes_module(cpu=True)
    setup_size(name)
    map_pose(name)
    path = os.path.join(FOLDER, name + ".results.json")
    results = json.load(open(path, encoding="utf-8"))
    for k in ways:
        to = os.path.join(FOLDER, "%s.%s.to.png" % (name, k))
        if not os.path.exists(to):
            print("no picture at %s" % k)
            continue
        chk = checks(S, to, "%s.%s" % (name, k), name)
        r = results.get(k) or {}
        r.update({"code": code_stamp(), "scan": chk["scan"], "from_scan": chk["from_scan"],
                  "checks": chk["lines"][1:], "faults": chk["faults"], "missing_shown": chk["missing_shown"],
                  "extra_shown": chk["extra_shown"], "clothes_px": chk["clothes"], "perfect": chk["perfect"]})
        results[k] = r
        print("%s: clothes %s, faults %d, perfect %s" % (k, chk["clothes"], len(chk["faults"]), chk["perfect"]))
    json.dump(results, open(path, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "rescore":
        rescore(sys.argv[2])
    elif sys.argv[1] == "recheck":
        recheck(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == "sheet":
        sheet(sys.argv[2])
    else:
        run(sys.argv[1], sys.argv[2:] or None)
