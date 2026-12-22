"""DDLC Fashion Club feeling photos (REPO_ddlc session "ddlc-redux", 2026-11-19, user: "do the exact same for fashion").

Instructions followed to the letter: REPO_ddlc/logs/extra_feeling_photos/INSTRUCTIONS_fashion.md.

Grain fix (logs/ddlc_grain_fix_2026-11-19/RECORD.md): made at the model's working size 1328 with guidance 2.5 and the
"not grainy" don't-want words (ddlc_feeling_photos.fixed_job), scaled back to 960. The first 62 fashion photos still in place on 2026-11-20 were
made at 960 with guidance 1 from the then-grainy uniform photos; they are kept as a record in
logs/ddlc_fashion_feeling_photos_2026-11-19/made_from_grainy_sources/.

Each photo starts from an ACCEPTED College Uniform feeling photo (REPO_ddlc/DDLC_assets_uniform_extra_emotions/<girl>/
<word>.png) and changes only the clothes to her Fashion Club outfit. Same model and settings as the uniform batch
(Qwen-Image 2.1 edit, 25 steps, cfg 1, euler/simple):
- <image1> = the accepted uniform feeling photo, on white (face, expression, hair, pose, view, held items, framing);
- <image2> = her fashion photo of the same mood the uniform photo was made from (relaxed__<mood>.png, the mood table of
  ddlc_feeling_photos.py), which shows the outfit's exact colours, fit and details.
After the model: BiRefNet background removal, placed by the eyes (eye midpoint to the median of her FASHION set, same
InsightFace finder as the uniform batch), the same no-feet / edge refusals and the pose check, then the light rim is
taken off with the same edge clean as ddlc_edge_feather.py, and she is enlarged around her eyes to her base fashion
photos' framing where that differs from the uniform photos' (SIZE, fit: Yuri 1.13 since 2026-11-22), before saving.

--hold D (arm hold, logs/arm_hold_test/, 2026-11-21): for photos refused on every seed because an arm moved by the same
amount each time. Each try starts from the uniform photo itself (VAE-encoded) and paints over D of it (0.95), and a
stick-figure map of the uniform photo's body points (DWPose, OpenPose colours) goes in as <image3> with HOLD_WORDS.
Tested on yuri/prudent (pose kept, cardigan, grain 2.51); starting from the photo alone at 0.9 only recoloured the
blazer, 0.95-0.97 still moved the arm, and the stick figure alone did not hold monika/calculated.

Output: REPO_ddlc/DDLC_assets_fashion_extra_emotions/<girl>/<word>.png (960 x 960, see-through).
When every seed is refused, the try that kept the pose with the lowest grain is saved, finished, to
logs/ddlc_fashion_feeling_photos_2026-11-19/closest/<girl>/<word>.png (never into REPO_ddlc). ddlc_grain_clean.py and
face_keep.py start from it when the photo is missing, so the grain clean with her face put back can still make it
(natsuki's last six were refused on grain at 4.65-5.50 against 4.56 on 2026-11-22).
--from-raw: use a try's kept raw picture (pictures/<girl>__<word>_seed<N>[_hold<D>]_raw.png) instead of making it
again, when it is there; the steps after the model run as usual.
--preview: a remake for the DDLC session to check before it goes into the game (2026-11-22, monika/twisted remade from
the new uniform twisted): the photo is written to logs/ddlc_fashion_feeling_photos_2026-11-19/preview/<girl>/<word>.png
instead of REPO_ddlc, and the photo already in the game is left as it is (so --redo is implied).
Record: logs/ddlc_fashion_feeling_photos_2026-11-19/ (run.log, raw pictures).
Usage: python ddlc_fashion_feeling_photos.py [--girl sayori,yuri] [--only word1,word2] [--redo] [--seeds 42,7,1234]
       [--max N] [--hold 0.95] [--ref fashion_photo.png] [--from-raw] [--preview]
"""
import argparse
import functools
import os
import sys
import time

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ddlc_uniform_batch as ub      # noqa: E402  (settings, ComfyUI calls, KEEP words)
import ddlc_title_photos as tp       # noqa: E402  (job builder, run_job, save_plain)
import ddlc_feeling_photos as fp     # noqa: E402  (mood table, eye finder, place, check)
from ddlc_edge_feather import clean  # noqa: E402  (light-rim removal)

DDLC = fp.DDLC
SRC = os.path.join(DDLC, "DDLC_assets_uniform_extra_emotions")
DEST = os.path.join(DDLC, "DDLC_assets_fashion_extra_emotions")
FASHION = os.path.join(DDLC, "ddlc_assets_fashion")
LOGDIR = os.path.join(ub.REPO, "logs", "ddlc_fashion_feeling_photos_2026-11-19")
PICS = os.path.join(LOGDIR, "pictures")
CLOSEST = os.path.join(LOGDIR, "closest")
PREVIEW = os.path.join(LOGDIR, "preview")
SRC_SUB = "ddlc_fashion_feeling_src"
OUT_SUB = "ddlc_fashion_feeling"
GIRLS = ("sayori", "natsuki", "yuri", "monika")

# Her Fashion Club outfit, as INSTRUCTIONS_fashion.md names it and as her fashion photos show it.
OUTFIT = {
    "sayori": ("a sky-blue pullover hoodie with white drawstrings and a front pouch pocket, and light-wash blue jeans. "
               "Her red bow and her hair clip stay in her hair. "),
    "natsuki": ("a blue denim jacket worn open over a plain pink T-shirt, and black jeans. Her red X-shaped hair clips "
                "and red ribbons stay in her hair. "),
    "yuri": ("a long deep burgundy (wine-red) button cardigan worn open over a black top, and dark navy trousers. Her "
             "purple hair clips stay in her hair. "),
    "monika": "a soft cream-white knit pullover sweater, and dark-blue jeans. Her white hair ribbon stays in her hair. ",
}


# Pilot of 2026-11-19 (sheet pilot_4.png): the jeans came out as shorts with bare thighs (Sayori, Natsuki), Monika
# kept her blazer and skirt, and Natsuki took the hands-on-hips pose of <image2>. These words answer each one.
LEGS = ("Her jeans or trousers are full-length and cover both legs completely down past the bottom edge of the "
        "picture: no shorts, no bare thighs, no skin showing below the waist. ")
OFF = ("Take the whole school uniform off her: the pinkish-brown blazer and its gold buttons, the white collared shirt, "
       "the red neck ribbon, the knitted sweater vest and the navy pleated skirt are all gone, replaced by the outfit "
       "above. ")
POSE = ("Her pose stays exactly as in <image1>, NOT the pose of <image2>: her arms, elbows, hands and every finger "
        "stay exactly where they are in <image1>, making the same gesture, and her head, shoulders, body lean and "
        "legs do not move. ")
# Her own plain pose in <image2> pulls the new photo toward it (the same plain poses as ddlc_feeling_photos.PLAIN).
NOT_PLAIN = {
    "natsuki": "Her hands do not go onto her hips and not into her pockets unless <image1> shows them there. ",
    "yuri": "Her hands do not go behind her back unless <image1> shows them there. ",
    # Sayori's and Monika's outfit photos stand with the arms a little out from the sides; the first full run copied
    # that onto poses whose hands are behind the back or on the hip (outline check, 2026-11-20: distant, final, ...).
    "sayori": ("Her arms are NOT held out from her sides as in <image2>: a hand that is behind her back, on her hip or "
               "against her body in <image1> stays exactly there. "),
    "monika": ("Her arms are NOT held out from her sides as in <image2>: a hand that is behind her back, on her hip or "
               "against her body in <image1> stays exactly there. "),
}


def clothes_ref(girl, word):
    """Her fashion photo of the feeling's mood (the nearest remaining mood if it was removed on 2026-11-19): her outfit
    is the same in every fashion photo, so it only shows the clothes. Face, expression and pose come from <image1>."""
    return fp.ref_name(girl, word, os.path.join(FASHION, girl))


def prompt(girl):
    name = fp.NAMES[girl]
    return (f"Change only the clothes of the young woman ({name}) in <image1>: dress her in exactly the clothes she "
            f"wears in the photo <image2>: {OUTFIT[girl]}" + OFF + LEGS +
            "The same colors, fabric, fit and details as in <image2>, real fabric photographed in real life with "
            "natural folds, seams and stitching, fitted to her pose in <image1>. Only parts of the outfit that show "
            "in <image1>'s framing appear. "
            + POSE + NOT_PLAIN[girl] + ub.KEEP +
            "Anything she holds in <image1> (a book, a sheet of paper) stays exactly as it is, in the same hand. "
            "Keep the same camera distance and framing as <image1>: the picture is cut off at her upper thighs, so "
            "her knees, lower legs and feet are not in the picture. "
            "Do not copy the face, facial expression or pose of <image2>; take only the clothes from it.")


MAX_JOINT_MOVE = 50   # px (of 960) an elbow or wrist may move from the uniform photo's place
JOINTS = {3: "right elbow", 4: "right wrist", 6: "left elbow", 7: "left wrist"}   # OpenPose body order


_WB = None
SHOWN, HIDDEN = 0.5, 0.15   # a joint counts as "shown" / "hidden" only at these finder confidences (see pose_moved)


def pose_points(img, name=""):
    """Her body points with the finder's confidence: DWPose (comfyui_controlnet_aux's own Wholebody class and the models
    already in its ckpts folder, on the processor), an 18 x 3 array of x, y (px) and confidence 0-1, OpenPose order.
    Called directly instead of through ComfyUI's DWPreprocessor node, because the node drops every joint under 0.3
    confidence (wholebody.py format_result) and so cannot tell a borderline wrist from a hidden one."""
    global _WB
    if _WB is None:
        sys.path.insert(0, os.path.join(ub.REPO, "custom_nodes", "comfyui_controlnet_aux", "src"))
        from custom_controlnet_aux.dwpose.wholebody import Wholebody
        c = os.path.join(ub.REPO, "custom_nodes", "comfyui_controlnet_aux", "ckpts", "yzd-v", "DWPose")
        _WB = Wholebody(det_model_path=os.path.join(c, "yolox_l.onnx"),
                        pose_model_path=os.path.join(c, "dw-ll_ucoco_384.onnx"))
    bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
    bg.alpha_composite(img.convert("RGBA"))
    k = _WB(np.asarray(bg.convert("RGB"))[:, :, ::-1])
    return None if k is None or len(k) == 0 else k[0][:18, :3].astype(float)


LIMBS = [(1, 2), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (9, 10), (1, 11), (11, 12), (12, 13),
         (1, 0), (0, 14), (14, 16), (0, 15), (15, 17)]   # OpenPose 18-point body
COLORS = [(255, 0, 0), (255, 85, 0), (255, 170, 0), (255, 255, 0), (170, 255, 0), (85, 255, 0), (0, 255, 0),
          (0, 255, 85), (0, 255, 170), (0, 255, 255), (0, 170, 255), (0, 85, 255), (0, 0, 255), (85, 0, 255),
          (170, 0, 255), (255, 0, 255), (255, 0, 170), (255, 0, 85)]
HOLD_WORDS = (" <image3> is only a stick-figure map of her body pose, not part of the photo: her shoulders, elbows, "
              "wrists and hands are exactly where the lines and dots of <image3> put them, as in <image1>.")


def skeleton(src_path, name):
    """The uniform photo's body points drawn as an OpenPose stick figure on black, into ComfyUI's input folder."""
    im = Image.open(src_path)
    k = pose_points(im)
    canvas = np.zeros((im.height, im.width, 3), np.uint8)
    for n, (a, b) in enumerate(LIMBS):
        if k[a, 2] >= 0.3 and k[b, 2] >= 0.3:
            cv2.line(canvas, tuple(int(v) for v in k[a, :2]), tuple(int(v) for v in k[b, :2]), COLORS[n], 8)
    for n in range(18):
        if k[n, 2] >= 0.3:
            cv2.circle(canvas, tuple(int(v) for v in k[n, :2]), 8, COLORS[n], -1)
    os.makedirs(os.path.join(ub.INPUT, SRC_SUB), exist_ok=True)
    Image.fromarray(canvas).save(os.path.join(ub.INPUT, SRC_SUB, name))
    return f"{SRC_SUB}/{name}"


def hold_job(src, ref, words, prefix, seed, skel, denoise):
    """fp.fixed_job's settings, started from the uniform photo, with the stick figure as <image3>."""
    j = tp.job(src, ref, words + HOLD_WORDS, prefix, seed, init=src, denoise=denoise)
    j["7"]["inputs"]["resolution"] = fp.WORK
    j["7"]["inputs"]["negative_prompt"] = fp.NEG
    j["8"]["inputs"]["cfg"] = fp.CFG
    j["17"] = {"class_type": "LoadImage", "inputs": {"image": skel}}
    j["7"]["inputs"]["images.image_3"] = ["17", 0]
    return j


# Joints the finder misreads in a uniform photo, left out of that photo's check (girl, word): joint names.
# monika/calculated: her left elbow and wrist were read on her ponytail (0.82 / 0.79), while the arm is behind her back;
# every fashion try put the same hand at the same place by her waist and was refused for "left elbow moved ~150 px"
# (logs/arm_hold_test/monika_points.png, 2026-11-21). Her eerie, focused and suspicious are read on the arms
# (monika_points_3.png) and keep the full check.
# yuri/ominous: her left wrist was read on her red ribbon (0.22) while the left hand hangs hidden at her side in both
# photos; every try kept the pointing pose and was refused for "left wrist moved ~273 px"
# (logs/arm_hold_test/yuri_ominous_points.png, 2026-11-22).
JOINT_SKIP = {("monika", "calculated"): ("left elbow", "left wrist"),
              ("yuri", "ominous"): ("left wrist",)}
BODY = (1, 2, 5)   # neck and both shoulders: where her body sits, which the arms are measured from


def pose_moved(out, src_path):
    """Refuse a try whose arms moved: an elbow or wrist more than MAX_JOINT_MOVE px from the uniform photo's, measured
    from her body (the joint's move minus the average move of her neck and shoulders, those seen 0.5+ in both photos),
    or a joint clearly seen in one photo (confidence 0.5+) and clearly hidden in the other (under 0.15): a hand gone
    behind her back. In between, the joint is only compared by distance: natsuki/hollow's right wrist read 0.39 in the
    uniform photo and 0.21 in the fashion one, 6 px apart, and the old 0.3 cut-off called it "showing now" on every seed.
    Measured from her body because the fashion photos place Natsuki's whole figure about 42 px lower than her uniform
    photos (nose, neck and shoulders alike, also in passed ones such as accepting), so measuring from the picture's
    corner spent most of the 50 px on that and refused six unchanged poses at 51-55 px (2026-11-22,
    logs/arm_hold_test/natsuki_points.png). This replaced an outline check (2026-11-20) that missed hands moving behind
    the body and refused Natsuki's boxier denim jacket as a moved arm.
    Tested: sayori distant / final (hands moved) and natsuki abandoned (hands to hips) refused; natsuki accepting
    (same shrug, jacket only) passed with every joint within 22 px."""
    u = pose_points(Image.open(src_path))
    f = pose_points(out)
    if u is None or f is None:
        return "her body points were not found"
    seen = [b for b in BODY if u[b, 2] >= SHOWN and f[b, 2] >= SHOWN]
    shift = (f[seen, :2] - u[seen, :2]).mean(0) if seen else np.zeros(2)
    key = (os.path.basename(os.path.dirname(src_path)), os.path.splitext(os.path.basename(src_path))[0])
    for i, joint in JOINTS.items():
        if joint in JOINT_SKIP.get(key, ()):
            continue
        su, sf = u[i, 2], f[i, 2]
        if (su >= SHOWN and sf < HIDDEN) or (sf >= SHOWN and su < HIDDEN):
            return f"the pose moved (her {joint} is {'hidden' if su >= SHOWN else 'showing'} now)"
        if su >= HIDDEN and sf >= HIDDEN:
            dist = float(np.hypot(*(f[i, :2] - u[i, :2] - shift)))
            if dist > MAX_JOINT_MOVE:
                return f"the pose moved (her {joint} moved {dist:.0f} px)"
    return None


def grain_of(img):
    """REPO_ddlc/tools/measure_photo_grain.py's grain number for a picture."""
    import importlib.util
    global _MPG
    if "_MPG" not in globals():
        spec = importlib.util.spec_from_file_location("mpg", os.path.join(DDLC, "tools", "measure_photo_grain.py"))
        _MPG = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_MPG)
    tmp = os.path.join(PICS, "_grain_check.png")
    img.save(tmp)
    return _MPG.grain(tmp)


def white_input(path, name):
    """LoadImage drops see-through, so the picture goes in on white."""
    os.makedirs(os.path.join(ub.INPUT, SRC_SUB), exist_ok=True)
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(os.path.join(ub.INPUT, SRC_SUB, name))
    return f"{SRC_SUB}/{name}"


@functools.lru_cache(maxsize=None)
def target(girl):
    """Where her eyes sit in her FASHION photos: the middle value over all of them."""
    folder = os.path.join(FASHION, girl)
    spots = [fp.eye_spot(Image.open(os.path.join(folder, f))) for f in sorted(os.listdir(folder))
             if f.lower().endswith(".png")]
    spots = np.array([e for e in spots if e])
    return float(np.median(spots[:, 0])), float(np.median(spots[:, 1]))


# How much bigger she is framed in her base FASHION photos than in her uniform photos, which the new photo copies.
# yuri: her 31 base fashion photos are framed 1.13 times bigger (REPO_ddlc session's finding, 2026-11-22: face height
# median 154 against 136; measured here as neck-to-hip 1.126, shoulders 1.125, hips 1.138, face box 1.111;
# logs/ddlc_yuri_scale/), so in the Fashion Club look she grew and shrank on almost every line. The other three match
# within 2% (Natsuki 142 / 142, Sayori 159 / 162, Monika 157 / 157) and are left as they are.
# On 2026-11-23 her uniform relaxed and feeling photos, which this tool copies, were themselves enlarged x1.1136 to her
# uniform explain framing (logs/ddlc_yuri_scale/scale_yuri_uniform.py), so only the rest is left: 1.13 / 1.1136.
SIZE = {"yuri": 1.015}


def fit(img, girl, spot):
    """Enlarge her by SIZE[girl] around her eye spot, the same for every photo, so she matches her base fashion photos.
    Works on premultiplied colour, so the see-through edge does not turn dark; whatever grows past the frame is cut."""
    s = SIZE.get(girl, 1.0)
    if s == 1.0:
        return img
    a = np.asarray(img.convert("RGBA")).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:]
    m = np.float32([[s, 0, spot[0] * (1 - s)], [0, s, spot[1] * (1 - s)]])
    b = cv2.warpAffine(a, m, img.size, flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    b = np.clip(b, 0, 1)
    b[..., :3] = np.where(b[..., 3:] > 1e-4, b[..., :3] / np.maximum(b[..., 3:], 1e-4), 0)
    return Image.fromarray((np.clip(b, 0, 1) * 255).round().astype(np.uint8), "RGBA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--girl", default=",".join(GIRLS))
    ap.add_argument("--only", default="")
    ap.add_argument("--redo", action="store_true", help="make it again even if the file is already there")
    ap.add_argument("--seeds", default="42,7,1234")
    ap.add_argument("--hold", type=float, default=0, help="arm hold: start from the uniform photo at this denoise, "
                                                           "with its stick figure as <image3> (0 = off)")
    ap.add_argument("--ref", default="", help="take the clothes from this fashion photo instead of the mood's own")
    ap.add_argument("--max", type=int, default=0,
                    help="stop after this many new photos (short foreground chunks; the low-memory stop hits long "
                         "background runs)")
    ap.add_argument("--from-raw", action="store_true", help="use a try's kept raw picture instead of making it again")
    ap.add_argument("--preview", action="store_true", help="write to the log folder's preview/ for the DDLC session's "
                                                            "check; the game's photo is left as it is")
    a = ap.parse_args()
    made = 0
    only = set(w for w in a.only.split(",") if w)
    seeds = [int(s) for s in a.seeds.split(",")]
    os.makedirs(PICS, exist_ok=True)
    logf = open(os.path.join(LOGDIR, "run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    tp.PICS = PICS                     # run_job keeps the raw pictures here
    global LIMITS
    grain_of(Image.new("RGBA", (8, 8)))  # loads the measuring tool
    LIMITS = _MPG.limits()             # her grainiest original uniform photo + 0.3 (measure_photo_grain.py)
    for girl in a.girl.split(","):
        files = sorted(f for f in os.listdir(os.path.join(SRC, girl)) if f.lower().endswith(".png"))
        refs = {}
        spot = None
        for f in files:
            word = f[:-4]
            if only and word not in only:
                continue
            dest = os.path.join(PREVIEW if a.preview else DEST, girl, f)
            if os.path.exists(dest) and not (a.redo or a.preview):
                continue
            if a.max and made >= a.max:
                return
            made += 1
            if spot is None:
                spot = target(girl)
                log(f"{girl}: eye target in her fashion set = ({spot[0]:.1f}, {spot[1]:.1f})")
            ref = a.ref or clothes_ref(girl, word)
            if ref not in refs:
                refs[ref] = white_input(os.path.join(FASHION, girl, ref), f"{girl}__fashion__{ref}")
            src = white_input(os.path.join(SRC, girl, f), f"{girl}__uniform__{f}")
            name = f"{girl}__{word}"
            done = False
            closest = None                   # (grain, picture, seed): the try that kept the pose with the least grain
            for seed in seeds:
                t0 = time.time()
                tag = f"{name}_seed{seed}" + (f"_hold{a.hold}" if a.hold else "")
                kept = os.path.join(PICS, tag + "_raw.png")
                if a.from_raw and os.path.exists(kept):
                    raw_path = kept
                    log(f"{tag}: using the kept raw picture")
                else:
                    if a.hold:
                        j = hold_job(src, refs[ref], prompt(girl), f"{OUT_SUB}/{name}", seed,
                                     skeleton(os.path.join(SRC, girl, f), f"{girl}__{word}_skel.png"), a.hold)
                    else:
                        j = fp.fixed_job(src, refs[ref], prompt(girl), f"{OUT_SUB}/{name}", seed)
                    raw_path = tp.run_job(j, tag, log)
                if not raw_path:
                    continue
                raw = Image.open(raw_path).convert("RGBA")
                if raw.size != (960, 960):
                    raw = raw.resize((960, 960), Image.LANCZOS)
                out = fp.place(raw, *spot)
                why = fp.check(out, raw) or pose_moved(out, os.path.join(SRC, girl, f))
                if why:
                    log(f"refused {name} seed {seed} ({time.time() - t0:.0f} s): {why}")
                    continue
                out = fit(clean(out), girl, spot)   # after the pose check, which compares with the uniform size
                g = grain_of(out)
                if g > LIMITS[girl]:         # REPO_ddlc check of 2026-11-20: 6 Natsuki fashion photos came out over
                    log(f"refused {name} seed {seed}: grain {g:.2f} over her limit {LIMITS[girl]:.2f}")
                    if closest is None or g < closest[0]:
                        closest = (g, out, seed)
                    continue
                tp.save_plain(out, dest)
                log(f"OK {name} seed {seed}{f' hold {a.hold}' if a.hold else ''} in {time.time() - t0:.0f} s "
                    f"(clothes from {ref}) -> {dest}")
                done = True
                break
            if not done:
                log(f"NOT MADE {name}: every seed was refused")
                if closest:
                    keep = os.path.join(CLOSEST, girl, f)
                    os.makedirs(os.path.dirname(keep), exist_ok=True)
                    tp.save_plain(closest[1], keep)
                    log(f"kept {name} seed {closest[2]} (grain {closest[0]:.2f}, pose kept) for the grain clean -> {keep}")


if __name__ == "__main__":
    main()
