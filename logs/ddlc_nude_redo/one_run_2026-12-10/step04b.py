import json
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\models\feature_points_test"
sys.path.insert(0, HERE)
sys.path.insert(0, r"F:\Apps\freedom_system\REPO_comfyUI\custom_nodes\freedom_pose_map")
import keep_test as kt  # noqa: E402
import feature_points_test as fp  # noqa: E402
import nodes as pm  # noqa: E402

OUT = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
sys.path.insert(0, OUT)
import carry  # noqa: E402

NAME = "yuri__menu_art_y"
pm.GIRL = NAME.split("__")[0].capitalize()
REC = os.path.join(OUT, "scan_record.json")
KEEP = os.path.join(HERE, "keep")
os.makedirs(KEEP, exist_ok=True)

CARRY, CMARKS = carry.earlier("4b")          # everything the step before handed on: every line and mark from 2b on
BONES = len([m for m in CMARKS if m.get("stage") == "3b"])        # 3b's own bones, carried as marks

rec = json.load(open(REC, encoding="utf-8"))
items, pose = rec["items"], rec["pose"]
NOSHOW = pm.noshows(items)                   # every part tagged as not showing, no exceptions (B20)
DROP_LINES = ["%s off the map - %s" % (p, pl) for p, pl in pm.drops(items)]    # the drops it received, never reworked
HIDE = pm.dropped_joints(items)
pose["_hide"] = HIDE
SKEL = pm.record_skeleton(rec, os.path.join(HERE, NAME + ".points.json"), kt.SIZEW, kt.SIZEH)   # no dot for a drop
FROM_PIC = json.load(open(os.path.join(HERE, NAME + ".points.json"), encoding="utf-8"))["picture"]
WORDS = open(os.path.join(OUT, "step03c_words.txt"), encoding="utf-8").read()      # the prompt, written by 3b
# no LoRA is loaded: the angle LoRA was uninstalled on 2026-12-22 and the map and the words carry the angle alone

# the job is built from the record and her saved points only - no finder runs here (no map_pose)
kt.setup_size(NAME)
kt.POSE = {"words": WORDS, "notice": items, "facing": pose.get("facing"), "hip_y": pose.get("hip_y"),
           "hip_w": pose.get("hip_w"), "mound_y": pose.get("mound_y"), "skeleton": SKEL}

ARG = sys.argv[1:]
TRY = "upto50d%02d" % (int(ARG[0]) if ARG and ARG[0].isdigit() else 1)
OPTS = dict(a.split("=", 1) for a in ARG if "=" in a)
spec = dict(kt.NEW[TRY]) if TRY in kt.NEW else dict(kt.NEW["upto50d01"])   # the table stops at 50
spec["tag"] = TRY
spec["window"] = "0-0.3"
spec["neg"] = []
spec["mask_image"] = None
if OPTS.get("neg") == "keep":
    spec["neg"] = list(kt.NEG_D)
for key in ("start", "sampler", "scheduler", "refnode", "vae", "unet"):
    if key in OPTS:
        spec[key] = OPTS[key]
for key in ("denoise", "cfg", "steps"):
    if key in OPTS:
        spec[key] = float(OPTS[key]) if key == "denoise" else int(OPTS[key])
if OPTS.get("canvas") == "pic":
    spec["canvas_pic"] = True
LORA_FILES = {"consistency": "qwen-image-2.1-consistency.safetensors",
              "turbo": "qwen_image_2.1_turbo_lora.safetensors",
              "lightning": "qwen_image_2.1_lightning_lora.safetensors"}
if OPTS.get("lora") in LORA_FILES:
    spec["lora"] = LORA_FILES[OPTS["lora"]]
    spec["lora_strength"] = float(OPTS.get("lora_strength", 0.2 if OPTS["lora"] == "consistency" else 1.0))
if "2511" in str(OPTS.get("unet", "")):
    spec["control"] = "none"       # the 2.1 union patch does not fit the 2511 blocks
    spec["clip"] = "qwen_2.5_vl_7b_fp8_scaled.safetensors"   # 2511 uses its own 7B encoder
    spec["clip_type"] = "qwen_image"
    if not OPTS.get("vae"):
        spec["vae"] = "qwen_image_vae.safetensors"           # and its own VAE       # the 2.1 union patch does not fit the 2511 blocks
if "seed" in OPTS:
    spec["seed"] = int(OPTS["seed"])
REF = FROM_PIC
if OPTS.get("refprep") == "soft":                      # a softened, background-flattened copy of her picture
    from PIL import Image as _I, ImageFilter as _F
    _p = _I.open(FROM_PIC).convert("RGBA")
    _flat = _I.new("RGB", _p.size, (128, 128, 128))
    _flat.paste(_p, mask=_p.split()[3])
    _soft = _flat.filter(_F.GaussianBlur(1.2))
    _sp = os.path.join(OUT, "_ref_soft.png")
    _soft.save(_sp)
    REF = _sp
spec["ref1"] = REF
FEET = OPTS.get("feet", "1") == "1"
HAIRPASS = OPTS.get("hairpass", "0") == "1"
FACE = OPTS.get("face", "0") == "1"
WORDS = ("Her hair is exactly as in image 1: the same colour, the same length, the same way it falls, strand for strand. "
         + WORDS)


def clean(temps):
    for t in temps or []:
        try:
            os.remove(t)
        except OSError:
            pass


# 1. the first pass
p, src, run_dir, temps = kt.job(NAME, TRY, spec)
made, secs, status, _ = fp.queue(p, src, run_dir, ["9205"])
clean(temps)
first = os.path.join(KEEP, "%s.%s.to.png" % (NAME, TRY))
shutil.move(made["9205"], first)

FACEFIRST = OPTS.get("passorder") == "facefirst"


def feet_pass(before):
    # the feet pass, with the skeleton taken off, over the result
    if FEET:
        p2, src2, run2, temps2 = kt.second(NAME, TRY + "b", TRY, spec.get("detail"), spec.get("detail_control", 0.7),
                                           spec.get("detail_inpaint", True), spec.get("neg"), spec.get("detail_words"),
                                           spec.get("detail_denoise", 1.0))
        made2, secs2, status2, _ = fp.queue(p2, src2, run2, ["9205"])
        clean(temps2)
        shutil.move(made2["9205"], before)
        return before, "success", secs2
    return before, "dropped", 0


def hair_pass(before):
    """A painting round over the captured hair mask alone, on the picture in `before`."""
    hname = str(((rec.get("pose") or {}).get("hair_mask")) or (NAME + ".hair_mask.png"))
    hm = os.path.join(OUT, hname)
    if not os.path.isfile(hm):
        return before, "no mask", 0
    band = np.asarray(Image.open(hm).convert("L").resize((kt.SIZEW, kt.SIZEH), Image.LANCZOS))
    hair_words = [x for x in WORDS.split(". ") if "hair" in x.lower()][:2] + ["Her hair is exactly as in image 1."]
    hspec = {"control": "skeleton", "strength": 0.25, "window": "0-1", "cfg": 2.5, "mask_image": band,
             "ctl_inpaint": True, "denoise": 0.55, "neg": spec.get("neg"), "words": hair_words, "ref1": REF,
             "start": "pic"}
    hp, hsrc, hrun, htemps = kt.job(NAME, TRY + "h", hspec, picture=before)
    hmade, hsecs, hstatus, _ = fp.queue(hp, hsrc, hrun, ["9205"])
    clean(htemps)
    shutil.move(hmade["9205"], before)
    return before, hstatus, hsecs


def face_pass(before):
    """FaceDetailer over the finished picture, with her face box detector."""
    fpict = "fpt_keep_face_%s.png" % TRY
    shutil.copy(before, os.path.join(fp.REPO, "input", fpict))
    _, bsrc, brun = fp.base_job(NAME)
    pj = {"1": {"class_type": "LoadImage", "inputs": {"image": fpict}},
          "2": {"class_type": "UltralyticsDetectorProvider", "inputs": {"model_name": "bbox/face_yolov8m.pt"}},
          "3": {"class_type": "LoadImage", "inputs": {"image": fpict}},
          "4": {"class_type": "TextEncodeQwenImage21", "inputs": {
              "prompt": "her face, the same face as in image 1, her hair around it unchanged, <image1>",
              "negative_prompt": " ", "resolution": 0, "clip": ["6", 0], "vae": ["7", 0],
              "images.image_1": ["3", 0]}},
          "5": {"class_type": "FaceDetailer", "inputs": {
              "image": ["1", 0], "model": ["8", 0], "clip": ["6", 0], "vae": ["7", 0], "bbox_detector": ["2", 0],
              "guide_size": 512, "guide_size_for": True, "max_size": 1024, "seed": spec.get("seed", 1),
              "steps": spec.get("steps_detail", 20), "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple",
              "positive": ["4", 0], "negative": ["4", 1], "denoise": 0.4, "feather": 5, "noise_mask": True,
              "force_inpaint": True, "bbox_threshold": 0.5, "bbox_dilation": 10, "bbox_crop_factor": 3.0,
              "sam_detection_hint": "center-1", "sam_dilation": 0, "sam_threshold": 0.93, "sam_bbox_expansion": 0,
              "sam_mask_hint_threshold": 0.7, "sam_mask_hint_use_negative": "False", "drop_size": 10,
              "wildcard": "", "cycle": 1, "inpaint_model": False, "noise_mask_feather": 20, "tiled_encode": False,
              "tiled_decode": False}},
          "6": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_8b_int8_convrot.safetensors",
                                                       "type": "qwen_image"}},
          "7": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_2.1_vae_bf16.safetensors"}},
          "8": {"class_type": "UNETLoader", "inputs": {"unet_name": "qwen_image_2.1_int8_convrot.safetensors",
                                                       "weight_dtype": "default"}},
          "9": {"class_type": "SaveImage", "inputs": {"images": ["5", 0], "filename_prefix": "feature_points_test/fd"}}}
    made, secs, status, _ = fp.queue(pj, bsrc, brun, ["9"])
    shutil.move(made["9"], before)
    return before, status, secs


if FACEFIRST and FACE:
    first, fstatus, fsecs = face_pass(first)
    first, status2, secs2 = feet_pass(first)
elif FACEFIRST:
    fstatus, fsecs = "dropped", 0
    first, status2, secs2 = feet_pass(first)
else:
    first, status2, secs2 = feet_pass(first)
    if FACE:
        first, fstatus, fsecs = face_pass(first)
    else:
        fstatus, fsecs = "dropped", 0
if HAIRPASS:
    first, hstatus, hsecs = hair_pass(first)
else:
    hstatus, hsecs = "dropped", 0
pic = os.path.join(OUT, "step04b_try%s.png" % TRY[-2:])
shutil.copy(first, pic)

# 3. the output's own scan and 4. the checks - these read the painted picture, never her
S = fp.sansclothes_module(cpu=True)
moved = fp.measure(S, pic, "%s.%s" % (NAME, TRY), NAME, "keep")
chk = kt.checks(S, pic, "%s.%s" % (NAME, TRY), NAME)

# the card: the painted picture, then what was set, what the output's scan said, then the earlier answers
z = 1
im = Image.open(pic).convert("RGB")
panel = 980
s = ImageFont.truetype("arial.ttf", 15)
f = ImageFont.truetype("arial.ttf", 17)
b = ImageFont.truetype("arial.ttf", 22)
probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
HEAD = [("STEP 4b  -  the first pass, the feet pass, the output's own scan and the checks", b, (0, 0, 0)),
        ("Built from the record and her saved points: no finder runs, her FROM picture is never scanned.", f, (60, 60, 60)),
        ("try %s: her whole picture in the reference slot, no mask, no hair pass, no LoRA" % TRY, f, (0, 90, 0)),
        ("try %s   seed %s   control %s   strength %s   window %s   cfg %s"
         % (TRY, spec.get("seed"), spec.get("control"), spec.get("strength"), spec.get("window"), spec.get("cfg")),
         s, (60, 60, 60)),
        ("first pass %s in %d s, feet pass %s in %d s, hair pass %s in %d s, face pass %s in %d s"
         % (status, secs, status2, secs2, hstatus, hsecs, fstatus, fsecs), s, (60, 60, 60))]
rows = []
for txt, font, colour in HEAD:                     # the header wraps, so no line runs off the card
    for part in carry.wrap(probe, txt, font, im.width + panel - 24):
        rows.append((part, font, colour))
head = 12 + sum(font.size + 5 for _, font, _ in rows) + 4
out = Image.new("RGB", (im.width + panel, head + im.height), (255, 255, 255))
out.paste(im, (0, head))
d = ImageDraw.Draw(out)
hy = 10
for part, font, colour in rows:
    d.text((12, hy), part, fill=colour, font=font)
    hy += font.size + 5

x = im.width + 16
maxw = panel - 34
y = head + 8


def put(txt, font=s, colour=(0, 0, 0), gap=20):
    global y
    for part in carry.wrap(d, txt, font, maxw):
        d.text((x, y), part, fill=colour, font=font)
        y += gap


put("THE OUTPUT'S OWN SCAN", f)
put(chk["scan"] or "-", s, (40, 60, 120))
y += 6
put("THE CHECKS (1-11, nothing repaired, nothing refused)", f)
put("faults %d | must-show missing %d | hidden yet painted %d | clothes %s px | perfect %s"
    % (len(chk["faults"]), len(chk["missing_shown"]), len(chk["extra_shown"]), chk["clothes"], chk["perfect"]),
    s, (160, 30, 30) if not chk["perfect"] else (0, 110, 0))
for ln in chk["faults"]:
    put("- " + ln, s, (160, 30, 30), 18)
for p_ in chk["missing_shown"]:
    put("missing: " + p_, s, (160, 30, 30), 18)
for p_ in chk["extra_shown"]:
    put("hidden yet painted: " + p_, s, (160, 30, 30), 18)
y += 10
y = carry.print_skeleton_note(d, x, y, BONES, f, s, maxw)
y = carry.print_noshows(d, x, y, NOSHOW, f, s, maxw)
y = carry.print_dropped(d, x, y, DROP_LINES, f, s, maxw)
y = carry.print_carried(d, x, y, CARRY, f, s, maxw)

need = max(head + im.height, y + 20)                 # the panel can run past the picture: pad with white, not black
if need > out.height:
    wide = Image.new("RGB", (out.width, need), (255, 255, 255))
    wide.paste(out, (0, 0))
    out = wide
else:
    out = out.crop((0, 0, out.width, need))
out.save(os.path.join(OUT, "step04b_first_pass.jpg"), quality=93)

carry.write("4b", [
                   "the hair goes in as her whole picture in the reference slot: no mask, no hair pass, no LoRA",
                   "try %s, seed %s, control %s strength %s window %s cfg %s, built from the record with no FROM scan"
                   % (TRY, spec.get("seed"), spec.get("control"), spec.get("strength"), spec.get("window"),
                      spec.get("cfg")),
                   "first pass %s in %d s, feet pass %s in %d s, hair pass %s in %d s, face pass %s in %d s"
                   % (status, secs, status2, secs2, hstatus, hsecs, fstatus, fsecs),
                   "output scan: " + (chk["scan"] or "-"),
                   "checks: faults %d, must-show missing %d, hidden yet painted %d, clothes %s px, perfect %s"
                   % (len(chk["faults"]), len(chk["missing_shown"]), len(chk["extra_shown"]), chk["clothes"],
                      chk["perfect"]),
                   "moved %s px on average" % moved.get("mean_moved_px"),
                   "skeleton acknowledged from 3b: %d bones drawn in 3b's own places, unchanged, no rescan" % BONES,
                   "map handed to the paint: %d joints dropped as received, no dot and no bone for any of them" % len(HIDE)]
            + ["dropped: " + ln for ln in DROP_LINES] + NOSHOW, [])
print(os.path.join(OUT, "step04b_first_pass.jpg"))
print("try", TRY, "| status", status, status2, "| perfect", chk["perfect"], "| faults", len(chk["faults"]))
