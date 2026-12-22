"""DDLC exact-match test: which settings make the lifelike photos copy the drawing's hair, pose and expression
exactly (user, 2026-11-16: "Keep the same fashion style but pose and expression AND ESPECIALLY HAIR!!! needs to be
exact"; open_questions Q172 = 1).

One test, several options. Each option is a set of changes to the STEP 12 settings read from the saved
Freedom_SDXL_v05 (ddlc_lifelike_batch.settings()); v05 itself is not changed by this test.
Pictures: logs\\ddlc_exact_match_test\\<option>\\<look>.png (overwritten on each run, same names).
Measures (measure()): the drawing's exact outline = the game pieces' see-through layers stacked; the photo's
outline = its see-through background. Numbers: overlap of the whole figure, overlap of the head-and-hair band,
and the average distance in pixels between the two outlines.

Run:  <comfy venv python> ddlc_exact_match_test.py [--options a,b] [--looks x,y] [--measure-only]
"""
import argparse
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import ddlc_lifelike_batch as B  # noqa: E402

TEST = os.path.join(B.REPO, "logs", "ddlc_exact_match_test")
PIECES = os.path.join("F:" + os.sep, "Apps", "freedom_system", "app_cabinet", "Doki Doki AI Club", "game", "images")
LOOKS = ["monika__relaxed__happy", "monika__explain__curious", "sayori__excited__happy",
         "natsuki__explain__angry", "natsuki__relaxed__smiling", "yuri__relaxed__shocked"]

EXACT_END = ("Copy picture 1 exactly: the same hairstyle, the same hair length, shape and outline, the same bangs "
             "with every lock of hair in the same place, the same bow and hair clips in the same place; the same face "
             "shape, eyes, eyebrows and mouth; the same head tilt, the same body angle, the same arm, hand and finger "
             "positions; the same framing and size. Only the clothes and the drawing style change. Real skin, real "
             "hair, natural soft daylight, plain white studio background. Show exactly one woman in the picture.")

A2R = "anything2real_2601_A_final_patched.safetensors"
A2RC = "AnythingtoRealCharacters2511_20.safetensors"
FAST = "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors"
A2RC_START = "transform the image to realistic photograph,"
LINES_END = (" Picture 2 is the line drawing of picture 1 without her face: follow its outlines exactly for the hair, "
             "the head, the hands and the pose.")

OUTLINE_END = (" Picture 2 is the outline of her whole figure in picture 1: keep her hair, head, arms and body exactly "
               "inside this outline.")

CLOTHES_END = ("Remove the school uniform completely: no blazer, no school collar, no neck ribbon, no pleated skirt. "
               "Keep everything else in picture 1 exactly the same: her face, her expression, her hair, hairstyle and "
               "every lock of hair, her bow and hair clips, her pose, her hands and the framing. Real photograph, plain "
               "white studio background. Show exactly one woman in the picture.")

CLOTHES = {"Monika": "a cream knit sweater and dark blue jeans",
           "Sayori": "a light blue hoodie and light wash jeans",
           "Natsuki": "a pink t-shirt under an open denim jacket and black jeans",
           "Yuri": "a long burgundy cardigan over a black top and dark trousers"}

# Each option: changes to the settings, and "two_pass" for a realism pass followed by a clothes pass.
OPTIONS = {
    "a_now": {"reuse": os.path.join(B.TOPIC, "pictures")},          # the first try's photos, as made
    "b_exact_words": {"end": EXACT_END},
    "c_exact_words_denoise085": {"end": EXACT_END, "denoise": 0.85},
    "d_exact_words_denoise070": {"end": EXACT_END, "denoise": 0.70},
    "e_two_pass": {"two_pass": True},
    # ComfyUI's KSampler with denoise < 1 builds int(steps / denoise) steps and keeps the last steps + 1 of them
    # (comfy/samplers.py set_steps): with Lightning's 4 steps, 0.85 is still 4 steps = no change (option c, measured);
    # 0.6 = 6 steps, the last 5 kept; 0.5 = 8 steps, the last 5 kept.
    # Start from the drawing with a chosen share of noise: ComfyUI's flow models start from
    # sigma * noise + (1 - sigma) * drawing (comfy/model_sampling.py CONST.noise_scaling). Option d (denoise 0.70 =
    # first sigma 0.925 with shift 3.1) kept the drawing look and the uniform; option a starts at 1.0.
    # BasicScheduler (simple, 4 steps) -> SetFirstSigma -> SamplerCustomAdvanced, all ComfyUI's own boxes.
    "i_exact_words_sigma095": {"end": EXACT_END, "first_sigma": 0.95},
    "j_exact_words_sigma097": {"end": EXACT_END, "first_sigma": 0.97},
    "k_exact_words_sigma099": {"end": EXACT_END, "first_sigma": 0.99},   # stopped: j (0.97) already lost the shape
    "l_exact_words_sigma093": {"end": EXACT_END, "first_sigma": 0.93},
    "f_exact_words_lineart": {"end": EXACT_END + " Picture 2 is the line drawing of picture 1: follow its outlines "
                              "exactly for the hair, the face, the hands and the pose.", "lineart": True},
    # f (outlines hold the shape) and then i's setting on f's photo (95 % noise, the photo finish)
    "n_lineart_then_sigma095": {"chain": True},
    "p_lineart_then_sigma097": {"chain": True, "chain_sigma": 0.97},
    # LoRAs by their official names (Add LoRA, 2026-11-16). A2R = Anything2Real 2601 A (lrzjason);
    # A2RC = Anything to Real Characters 2511 (AIGC_Singularity, trigger "transform the image to realistic photograph").
    "q_noface_lines_a2r": {"end": EXACT_END + LINES_END, "noface": True, "loras": [(A2R, 1.0), (FAST, 1.0)]},
    "r_a2rc_sigma095": {"start": A2RC_START, "end": EXACT_END, "first_sigma": 0.95, "loras": [(A2RC, 1.0), (FAST, 1.0)]},
    "s_noface_lines_a2rc": {"start": A2RC_START, "end": EXACT_END + LINES_END, "noface": True,
                            "loras": [(A2RC, 1.0), (FAST, 1.0)]},
    # picture 2 = only the figure's outer outline (BiRefNet mask -> FreedomOutlineFromMask), start 0.95 (option i)
    "u_outline_sigma095_a2r": {"end": EXACT_END + OUTLINE_END, "outline": True, "first_sigma": 0.95,
                               "loras": [(A2R, 1.0), (FAST, 1.0)]},
    "v_outline_sigma095_a2rc": {"start": A2RC_START, "end": EXACT_END + OUTLINE_END, "outline": True,
                                "first_sigma": 0.95, "loras": [(A2RC, 1.0), (FAST, 1.0)]},
    # v (exact hair / pose / face), then a clothes-only edit on v's photo: no drawing-to-photo LoRA, full noise
    "w_v_then_clothes": {"then_clothes": "v_outline_sigma095_a2rc"},
    "m_sigma095_lineart": {"end": EXACT_END + " Picture 2 is the line drawing of picture 1: follow its outlines "
                           "exactly for the hair, the face, the hands and the pose.", "lineart": True, "first_sigma": 0.95},
}


_BASE_JOB = B.job   # the batch's own job builder, kept before B.job is swapped for lineart_job


def _swap_lines(j, lines_job):
    """the picture-2 boxes of lines_job added to job j."""
    for k in ("30", "31", "32", "33"):
        j[k] = lines_job[k]
    for k in ("9", "10"):
        j[k]["inputs"]["image2"] = ["32", 0]
    return j


def outline_parts(s, look):
    """picture 2 = the figure's outer outline: BiRefNet's mask of the starting picture -> FreedomOutlineFromMask."""
    return {"50": {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": s["bg_model"]}},
            "51": {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["50", 0], "image": ["8", 0]}},
            "52": {"class_type": "FreedomOutlineFromMask", "inputs": {"mask": ["51", 0], "thickness": 4}},
            "53": {"class_type": "FluxKontextImageScale", "inputs": {"image": ["52", 0]}}}


def noface_job(s, look):
    """picture 2 = the drawing's outlines with the face's inside blanked (FreedomBlankFaceLines)."""
    j = lineart_job(s, look)
    j["33"] = {"class_type": "FreedomBlankFaceLines", "inputs": {"drawing": ["8", 0], "lines": ["31", 0], "keep_edge": 8}}
    j["32"]["inputs"]["image"] = ["33", 0]
    return j


def sigma_job(first_sigma, lineart=False):
    """B.job (or the lineart job) with the KSampler replaced by ComfyUI's custom sampler that starts at first_sigma."""
    def build(s, look):
        j = lineart_job(s, look) if lineart else _BASE_JOB(s, look)
        j["40"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": s["seed"]}}
        j["41"] = {"class_type": "CFGGuider", "inputs": {"model": ["4", 0], "positive": ["11", 0],
                                                          "negative": ["12", 0], "cfg": s["cfg"]}}
        j["42"] = {"class_type": "KSamplerSelect", "inputs": {"sampler_name": s["sampler"]}}
        j["43"] = {"class_type": "BasicScheduler", "inputs": {"model": ["4", 0], "scheduler": s["scheduler"],
                                                               "steps": s["steps"], "denoise": 1.0}}
        j["44"] = {"class_type": "SetFirstSigma", "inputs": {"sigmas": ["43", 0], "sigma": first_sigma}}
        j["14"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["40", 0], "guider": ["41", 0],
                                                                      "sampler": ["42", 0], "sigmas": ["44", 0],
                                                                      "latent_image": ["13", 0]}}
        return j
    return build


def lineart_job(s, look):
    """B.job plus picture 2: an outline drawing of the starting picture (controlnet_aux AnimeLineArtPreprocessor,
    inverted to black lines on white), given to both Qwen text boxes as image2."""
    j = _BASE_JOB(s, look)
    j["30"] = {"class_type": "AnimeLineArtPreprocessor", "inputs": {"image": ["8", 0], "resolution": 1024}}
    j["31"] = {"class_type": "ImageInvert", "inputs": {"image": ["30", 0]}}
    j["32"] = {"class_type": "FluxKontextImageScale", "inputs": {"image": ["31", 0]}}
    j["9"]["inputs"]["image2"] = ["32", 0]
    j["10"]["inputs"]["image2"] = ["32", 0]
    return j


def stack_alpha(look):
    """The drawing's exact outline: the game pieces' see-through layers stacked (same 960x960 canvas)."""
    import numpy as np
    from PIL import Image
    a = None
    for p in look["pieces"]:
        al = np.array(Image.open(os.path.join(PIECES, look["girl"].lower(), p)).convert("RGBA"))[:, :, 3] > 127
        a = al if a is None else (a | al)
    return a


def measure(look, photo):
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    d = stack_alpha(look)
    p = np.array(Image.open(photo).convert("RGBA").resize(d.shape[::-1]))[:, :, 3] > 127
    iou = (d & p).sum() / max((d | p).sum(), 1)
    ys = np.where(d.any(1))[0]
    top, bot = ys.min(), ys.max()
    band = slice(top, top + int(0.45 * (bot - top)))        # head-and-hair band of the drawing
    db, pb = d[band], p[band]
    iou_head = (db & pb).sum() / max((db | pb).sum(), 1)
    edge = lambda m: m ^ ndimage.binary_erosion(m)
    ed, ep = edge(d), edge(p)
    dist_to_p = ndimage.distance_transform_edt(~ep)
    dist_to_d = ndimage.distance_transform_edt(~ed)
    outline = (dist_to_p[ed].mean() + dist_to_d[ep].mean()) / 2
    return {"overlap_all": round(float(iou), 3), "overlap_head_hair": round(float(iou_head), 3),
            "outline_px": round(float(outline), 1)}


def two_pass_jobs(s, look):
    """Pass 1: realism only, the uniform kept (the LoRA maker's template, nothing else changes).
    Pass 2: the same chain without the realism LoRA, on pass 1's photo: change only the clothes."""
    s1 = dict(s, start="change the picture 1 to realistic photograph, a real woman in her twenties.",
              girls={g: "" for g in s["girls"]}, sep1="", sep2="", end=EXACT_END.replace(
                  " Only the clothes and the drawing style change.", " Only the drawing style changes."))
    s2 = dict(s, loras=[l for l in s["loras"] if "anything2real" not in l[0].lower()],
              start="", sep1="", sep2="",
              girls={g: f"Change only her clothes to modern everyday clothes: {c}." for g, c in CLOTHES.items()},
              end=("Keep everything else in picture 1 exactly the same: her hair, hairstyle and every lock of hair, "
                   "her bow and hair clips, her face, her expression, her pose, her hands and the framing. "
                   "Real photograph, plain white studio background. Show exactly one woman in the picture."))
    return s1, s2


def run(option, looks, log):
    cfg = OPTIONS[option]
    out = os.path.join(TEST, option)
    os.makedirs(out, exist_ok=True)
    if "reuse" in cfg:
        for l in looks:
            shutil.copy2(os.path.join(cfg["reuse"], l["file"]), os.path.join(out, l["file"]))
        return
    base = B.settings()
    for l in looks:
        final = os.path.join(out, l["file"])
        if cfg.get("then_clothes"):
            from PIL import Image
            first = os.path.join(TEST, cfg["then_clothes"], l["file"])      # stage 1 = that option's photo
            if not os.path.isfile(first):
                raise RuntimeError("no photo of %s for %s" % (cfg["then_clothes"], l["file"]))
            mid = os.path.join(B.INPUT, "_exact_mid.png")
            ph = Image.open(first).convert("RGBA")
            bg = Image.new("RGBA", ph.size, (255, 255, 255, 255))
            bg.alpha_composite(ph)
            bg.convert("RGB").save(mid)
            s2 = dict(base, loras=[(FAST, 1.0)], start="", sep1="", sep2=" ",
                      girls={g: "Change only her clothes to modern everyday clothes: %s." % c for g, c in CLOTHES.items()},
                      end=CLOTHES_END, expression="")
            src = B.run_one(s2, dict(l, file="_exact_mid.png"), log)
            os.remove(mid)
        elif cfg.get("noface") or "loras" in cfg or "start" in cfg:
            s = dict(base, **{k: v for k, v in cfg.items() if k not in ("noface", "first_sigma", "lineart", "outline")})
            if cfg.get("outline"):
                inner = sigma_job(cfg["first_sigma"]) if cfg.get("first_sigma") else _BASE_JOB

                def build(st, lk, inner=inner):
                    j = inner(st, lk)
                    j.update(outline_parts(st, lk))
                    j["9"]["inputs"]["image2"] = ["53", 0]
                    j["10"]["inputs"]["image2"] = ["53", 0]
                    return j
                B.job = build
            elif cfg.get("first_sigma"):
                B.job = sigma_job(cfg["first_sigma"], lineart=False)
                if cfg.get("noface"):
                    inner = B.job
                    B.job = lambda st, lk: _swap_lines(inner(st, lk), noface_job(st, lk))
            else:
                B.job = noface_job if cfg.get("noface") else _BASE_JOB
            try:
                src = B.run_one(s, l, log)
            finally:
                B.job = _BASE_JOB
        elif cfg.get("chain"):
            from PIL import Image
            f_cfg = OPTIONS["f_exact_words_lineart"]
            B.job = lineart_job
            try:
                src1 = B.run_one(dict(base, end=f_cfg["end"]), l, log)
            finally:
                B.job = _BASE_JOB
            mid = os.path.join(B.INPUT, "_exact_mid.png")      # pass 2 reads pass 1 from input\ddlc_looks (removed after)
            ph = Image.open(src1).convert("RGBA")
            bg = Image.new("RGBA", ph.size, (255, 255, 255, 255))
            bg.alpha_composite(ph)
            bg.convert("RGB").save(mid)
            os.remove(src1)
            B.job = sigma_job(cfg.get("chain_sigma", 0.95))
            try:
                src = B.run_one(dict(base, end=EXACT_END), dict(l, file="_exact_mid.png"), log)
            finally:
                B.job = _BASE_JOB
            os.remove(mid)
        elif cfg.get("two_pass"):
            s1, s2 = two_pass_jobs(base, l)
            src1 = B.run_one(s1, l, log)
            mid = os.path.join(B.INPUT, "_exact_mid.png")      # pass 2 reads pass 1 from input\ddlc_looks (removed after)
\
            from PIL import Image
            Image.open(src1).convert("RGB").save(mid)
            os.remove(src1)
            src = B.run_one(s2, dict(l, file="_exact_mid.png"), log)
            os.remove(mid)
        elif cfg.get("first_sigma"):
            s = dict(base, **{k: v for k, v in cfg.items() if k not in ("first_sigma", "lineart")})
            B.job = sigma_job(cfg["first_sigma"], lineart=bool(cfg.get("lineart")))
            try:
                src = B.run_one(s, l, log)
            finally:
                B.job = _BASE_JOB
        elif cfg.get("lineart"):
            s = dict(base, **{k: v for k, v in cfg.items() if k != "lineart"})
            B.job = lineart_job          # B.run_one builds its job with the module's job()
            try:
                src = B.run_one(s, l, log)
            finally:
                B.job = _BASE_JOB
        else:
            s = dict(base, **{k: v for k, v in cfg.items()})
            src = B.run_one(s, l, log)
        shutil.move(src, final)    # repo rule: script pictures leave output\ right after the run
        log(f"{option} {l['file']}: saved")


def sheet(looks, options):
    """One row per look: drawing, then each option's photo with the drawing's outline drawn on it in red."""
    import numpy as np
    from PIL import Image, ImageDraw
    from scipy import ndimage
    t = 300
    W = t * (1 + len(options))
    img = Image.new("RGB", (W, t * len(looks) + 30), "white")
    dr = ImageDraw.Draw(img)
    for i, o in enumerate(["drawing"] + options):
        dr.text((i * t + 4, 4), o, fill="black")
    for r, l in enumerate(looks):
        y = 30 + r * t
        drawing = Image.open(os.path.join(B.INPUT, l["file"])).convert("RGB")
        img.paste(drawing.resize((t, t)), (0, y))
        d = stack_alpha(l)
        edge = d ^ ndimage.binary_erosion(d, iterations=2)
        for c, o in enumerate(options, 1):
            p = os.path.join(TEST, o, l["file"])
            if not os.path.isfile(p):
                continue
            ph = Image.open(p).convert("RGBA")
            bg = Image.new("RGBA", ph.size, (235, 235, 235, 255))
            bg.alpha_composite(ph)
            a = np.array(bg.convert("RGB"))
            a[edge] = (255, 0, 0)
            img.paste(Image.fromarray(a).resize((t, t)), (c * t, y))
    img.save(os.path.join(TEST, "compare_sheet.png"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--options", default=",".join(OPTIONS))
    ap.add_argument("--looks", default=",".join(LOOKS))
    ap.add_argument("--measure-only", action="store_true")
    a = ap.parse_args()
    options = a.options.split(",")
    index = {l["file"][:-4]: l for l in json.load(open(os.path.join(B.INPUT, "_index.json"), encoding="utf-8"))}
    looks = [index[n] for n in a.looks.split(",")]
    os.makedirs(TEST, exist_ok=True)
    logf = open(os.path.join(TEST, "ddlc_exact_match_test.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    if not a.measure_only:
        for o in options:
            try:
                run(o, looks, log)
            except Exception as e:
                log(f"{o}: FAILED {e}")
    all_opts = [o for o in OPTIONS if os.path.isdir(os.path.join(TEST, o))]
    results = {}
    for o in all_opts:
        rows = {}
        for l in looks:
            p = os.path.join(TEST, o, l["file"])
            if os.path.isfile(p):
                rows[l["file"][:-4]] = measure(l, p)
        if rows:
            avg = {k: round(sum(r[k] for r in rows.values()) / len(rows), 3) for k in next(iter(rows.values()))}
            results[o] = {"average": avg, "looks": rows}
            log(f"{o}: average {avg}")
    json.dump(results, open(os.path.join(TEST, "results.json"), "w"), indent=1)
    sheet(looks, all_opts)
    log("test finished")


if __name__ == "__main__":
    main()
