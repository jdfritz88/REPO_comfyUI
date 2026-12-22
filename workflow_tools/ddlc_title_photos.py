"""DDLC title-screen photos (REPO_ddlc session "ddlc-redux", 2026-11-19, the user's Q80 = 3 and Q82 = 1).

Instructions followed to the letter: REPO_ddlc/logs/title_screen_photos/INSTRUCTIONS.md.
For each look (fashion, uniform), nine files with the original drawings' names and canvas sizes:
  menu_art_s/_y/_n/_m        a lifelike photo of the drawing: same pose, head to toe, same spot and size
  menu_art_*_ghost           made from that normal photo: hard black and white like the ghost drawing
  menu_art_s_break           the glitch picture: the drawing's slices, filled from the new Monika and Sayori photos

Normal photos: Qwen-Image 2.1 edit (same model and settings as ddlc_uniform_batch.py, ComfyUI's own template
image_qwen_image_2_1_image_edit.json). <image1> = the drawing on white, enlarged so her face has enough pixels,
padded to a multiple of 32 (resolution 0 keeps it at its own size, and the new picture is made at <image1>'s
size, so she stays where the drawing has her). Step 1 turns the drawing alone into a photo (pose, outline; the
fashion look already in her fashion outfit). Step 2 starts from that photo and repaints STEP2_DENOISE of it with
<image2> = her *__happy photo of that look (face, hair, clothes); three seeds, the best outline match is kept.
Background removed with ComfyUI's BiRefNet steps, then scaled back to the drawing's canvas and moved so her
outline box sits on the drawing's outline box.

Usage: python ddlc_title_photos.py [--look uniform|fashion] [--only s,y,n,m] [--step normal|ghost|break]
"""
import argparse
import json
import os
import shutil
import sys
import time

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ddlc_uniform_batch as ub  # noqa: E402  (shared settings, ComfyUI calls, uniform words)

ROOT = ub.ROOT
DDLC = os.path.join(ROOT, "REPO_ddlc")
DRAW = os.path.join(DDLC, "logs", "title_screen_photos", "original_drawings")
LOOKS = {"fashion": os.path.join(DDLC, "ddlc_assets_fashion"), "uniform": os.path.join(DDLC, "ddlc_assets_uniform")}
LOGDIR = os.path.join(ub.REPO, "logs", "ddlc_title_photos_2026-11-19")
PICS = os.path.join(LOGDIR, "pictures")
SRC_SUB = "ddlc_title_src"
OUT_SUB = "ddlc_title"
WORK_H = 1600                      # the drawing is enlarged to this height for the edit (1080 -> 1600)

GIRLS = {"s": ("Sayori", "sayori"), "y": ("Yuri", "yuri"), "n": ("Natsuki", "natsuki"), "m": ("Monika", "monika")}
# Her best match for the cheerful title face (INSTRUCTIONS rule 5): the *__happy photo showing the most of her.
FACE_REF = {"sayori": "relaxed__happy.png", "yuri": "relaxed__happy.png",
            "natsuki": "relaxed__happy.png", "monika": "relaxed__happy.png"}
# Read by eye from the four drawings (2026-11-19): what she wears below the skirt, and her pose.
DRAWN = {
    "Sayori": "white knee-high socks and white shoes with light blue toes and soles",
    "Yuri": "white knee-high socks and white shoes with light blue soles",
    "Natsuki": "white knee-high socks and white shoes with light blue toes",
    "Monika": "black thigh-high stockings and white shoes with pink toes",
}
POSE = {
    "Sayori": ("She faces the camera, leaning forward a little from the hips, her head tilted to one side, her mouth wide "
               "open in a big happy smile. Both hands are raised open beside her chin, palms up, fingers curled a little. "
               "Her knees are close together and slightly bent; one foot is lifted back on its toe. Her skirt swings out "
               "wide to the right side of the picture, as if she had just turned."),
    "Yuri": ("She is seen from behind and to the side: her back and the back of her skirt face the camera, and she looks "
             "back over her right shoulder at the camera with a shy, gentle look. One hand is raised with a finger touching "
             "her chin; the other arm holds a red book against her body. Her very long straight hair falls down her back "
             "past her hips, with loose strands swinging out to the left. She stands on straight legs, heels lifted "
             "slightly, her pleated skirt flaring out."),
    "Natsuki": ("She stands facing the camera, turned a little to the side, both hands on her hips with the elbows out, "
                "her head tilted, a small pout on her lips. Her legs are crossed at the knees, one foot forward and one "
                "back; her skirt flares out wide."),
    "Monika": ("She stands turned a little to the side, smiling with her mouth open. Her right hand is raised near her "
               "shoulder holding a small pen between her fingers; her left arm reaches out to the right side of the "
               "picture with the open hand, palm up, fingers spread. Her long ponytail streams out to the right in a big "
               "curl. Her legs are long and slightly crossed, one foot stepping forward; her skirt flares out."),
}


# Step 1 words, read by eye from her *__happy photos (2026-11-19, sheet in the log folder): her real hair colour,
# and for the fashion look her outfit, so step 1 already dresses her and step 2 only has to settle face and detail.
HAIR = {
    "Sayori": "smooth coral-pink (peach-pink) short hair",
    "Yuri": "very long, straight, deep violet-purple hair",
    "Natsuki": "bright candy-pink hair",
    "Monika": "long coral-brown (chestnut) hair",
}
FASHION_OUTFIT = {
    "Sayori": "a light blue pullover hoodie with white drawstrings and light blue jeans, with white sneakers",
    "Yuri": "a long dark burgundy (wine-red) button-up cardigan, open over a black top, and dark navy trousers, with "
            "black flat shoes",
    "Natsuki": "a blue denim jacket over a pink t-shirt and black jeans, with white sneakers",
    "Monika": "a soft cream-white knit sweater and dark blue jeans, with white sneakers",
}


def prompt_photo(look, girl):
    """Step 1: the drawing becomes a photo of the same pose (this keeps the pose and outline; tested 2026-11-19)."""
    wear = ("her clothes exactly as drawn" if look == "uniform" else
            f"instead of the drawn school uniform she wears {FASHION_OUTFIT[girl]}, fitted to the same pose")
    return ("Turn this anime illustration into a real, lifelike photograph of a real young woman. Keep everything exactly "
            "as it is in <image1>: her pose, the tilt and turn of her head, her expression, both hands and every finger, "
            "what she holds, her arms, the lean of her body, her legs and feet, the way her hair falls and swings, her "
            f"size and her place in the picture, shown whole from the top of her hair to her shoes. She has {HAIR[girl]}, "
            f"with the same hair accessories as drawn; {wear}. Real skin, real hair and real fabric with natural folds, "
            "soft studio light, plain white background. Only the drawing style changes into a photograph.")


def clothes_words(look, girl):
    if look == "uniform":
        base = ub.UNIFORM_BASE.replace("exactly as drawn in <image2>", "exactly as she wears it in <image2>")
        return ("She wears the college uniform exactly as in the photo <image2>, every layer and color the same. " +
                base + ub.UNIFORM_WAY.get(girl, "") +
                f"Below the skirt she keeps what <image1> shows: {DRAWN[girl]}. ")
    return ("Change her clothes to exactly the clothes she wears in the photo <image2>: the same top, jacket or "
            "sweater, the same trousers or jeans, the same colors, fabric, fit and details, worn the same way, fitted to "
            "her pose in <image1>, with no school uniform, skirt or knee socks left. Where <image2> does not show her "
            "lower legs and feet, she wears plain casual shoes that suit that outfit, placed where <image1>'s feet are. ")


def prompt_normal(look, girl):
    """Step 2's words. <image1> is the drawing (the pose), <image2> her photo; the sampler starts from step 1's photo.
    (Tried 2026-11-19: step 2 with step 1's photo as <image1> ignored <image2>; step 2 from noise lost the pose.)"""
    return (f"Turn this anime illustration <image1> into a real, lifelike photograph of the real young woman ({girl}) in "
            "the photo <image2>. Keep the pose exactly as it is in <image1>. " + POSE[girl] + " Keep her size and her "
            "place in the picture exactly as in <image1>, shown whole from the top of her hair to her shoes, nothing cut "
            "off. Her face is exactly the face in <image2> (the same eyes, eyebrows, nose, mouth, face shape and skin), "
            "with the expression of <image1>. Her hair is exactly as in <image2> (the same color and hair accessories), "
            "shaped and falling the way <image1> draws it. " + clothes_words(look, girl) +
            "Real skin, real hair and real fabric with natural folds, soft studio light, plain white background. Do not "
            "keep the drawing style of <image1>.")


def prepare(code):
    """The drawing on white, enlarged to WORK_H, padded right to a multiple of 32. Returns (input name, scale, w)."""
    im = Image.open(os.path.join(DRAW, f"menu_art_{code}.png")).convert("RGBA")
    k = WORK_H / im.height
    w = round(im.width * k)
    big = im.resize((w, WORK_H), Image.LANCZOS)
    W = -(-w // 32) * 32
    bg = Image.new("RGBA", (W, WORK_H), (255, 255, 255, 255))
    bg.alpha_composite(big)
    os.makedirs(os.path.join(ub.INPUT, SRC_SUB), exist_ok=True)
    bg.convert("RGB").save(os.path.join(ub.INPUT, SRC_SUB, f"menu_art_{code}.png"))
    return f"{SRC_SUB}/menu_art_{code}.png", w


def ref_input(look, folder):
    """Her happy photo of this look, on white (LoadImage drops see-through)."""
    src = os.path.join(LOOKS[look], folder, FACE_REF[folder])
    im = Image.open(src).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    name = f"{look}__{folder}__{FACE_REF[folder]}"
    bg.convert("RGB").save(os.path.join(ub.INPUT, SRC_SUB, name))
    return f"{SRC_SUB}/{name}"


def job(src, ref, prompt, prefix, seed, init=None, denoise=1.0):
    S = ub.S
    j = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": S["unet"], "weight_dtype": "default"}},
        "2": {"class_type": "QwenImage21Cache", "inputs": {"model": ["1", 0], "device": "auto", "dtype": "default"}},
        "3": {"class_type": "CLIPLoader", "inputs": {"clip_name": S["clip"], "type": "qwen_image", "device": "default"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": S["vae"]}},
        "5": {"class_type": "LoadImage", "inputs": {"image": src}},
        "7": {"class_type": "TextEncodeQwenImage21", "inputs": {
            "clip": ["3", 0], "vae": ["4", 0], "prompt": prompt, "negative_prompt": "", "resolution": 0,
            "images.image_1": ["5", 0]}},
        "8": {"class_type": "KSampler", "inputs": {
            "model": ["2", 0], "positive": ["7", 0], "negative": ["7", 1], "latent_image": ["7", 2],
            "seed": seed, "steps": S["steps"], "cfg": S["cfg"], "sampler_name": S["sampler"],
            "scheduler": S["scheduler"], "denoise": 1.0}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["4", 0]}},
        "11": {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": S["bg_model"]}},
        "12": {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["11", 0], "image": ["9", 0]}},
        "13": {"class_type": "InvertMask", "inputs": {"mask": ["12", 0]}},
        "14": {"class_type": "JoinImageWithAlpha", "inputs": {"image": ["9", 0], "alpha": ["13", 0]}},
        "20": {"class_type": "SaveImage", "inputs": {"images": ["14", 0], "filename_prefix": prefix}},
    }
    if ref:
        j["6"] = {"class_type": "LoadImage", "inputs": {"image": ref}}
        j["7"]["inputs"]["images.image_2"] = ["6", 0]
    if init:   # start from this picture instead of from noise; denoise = how much of it is painted over
        j["15"] = {"class_type": "LoadImage", "inputs": {"image": init}}
        j["16"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["15", 0], "vae": ["4", 0]}}
        j["8"]["inputs"]["latent_image"] = ["16", 0]
        j["8"]["inputs"]["denoise"] = denoise
    return j


def run_job(j, name, log):
    pid = ub.post("/prompt", {"prompt": j, "client_id": "ddlc_title"})["prompt_id"]
    while True:
        time.sleep(3)
        h = ub.get("/history/" + pid)
        if pid in h:
            break
    st = h[pid].get("status", {})
    if st.get("status_str") != "success":
        log(f"FAILED {name}: {json.dumps(st.get('messages', []))[:1500]}")
        return None
    im = [im for o in h[pid]["outputs"].values() for im in o.get("images", [])][0]
    os.makedirs(PICS, exist_ok=True)
    kept = os.path.join(PICS, name + "_raw.png")
    shutil.move(os.path.join(ub.REPO, "output", im["subfolder"], im["filename"]), kept)
    return kept


def bbox(alpha, thr=128):
    ys, xs = np.nonzero(np.asarray(alpha) >= thr)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def fit_to_drawing(raw_path, code, w_used):
    """Crop the padding off, scale to the drawing's canvas, then scale/move so her outline box sits on the drawing's."""
    draw = Image.open(os.path.join(DRAW, f"menu_art_{code}.png")).convert("RGBA")
    W, H = draw.size
    im = Image.open(raw_path).convert("RGBA")
    im = im.crop((0, 0, w_used, im.height)).resize((W, H), Image.LANCZOS)
    dx0, dy0, dx1, dy1 = bbox(draw.getchannel("A"))
    px0, py0, px1, py1 = bbox(im.getchannel("A"))
    k = (dy1 - dy0) / (py1 - py0)                 # height decides the size (head to shoes)
    fig = im.crop((px0, py0, px1, py1))
    fig = fig.resize((max(1, round(fig.width * k)), dy1 - dy0), Image.LANCZOS)
    # horizontal place: line up the centres of the outline boxes
    cx_d = (dx0 + dx1) / 2
    x = round(cx_d - fig.width / 2)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(fig, (x, dy0), fig)            # empty canvas, so paste with her own outline is exact
    return out, (dx0, dy0, dx1, dy1), bbox(out.getchannel("A")), k


def save_plain(img, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    clean = Image.new("RGBA", img.size)
    clean.paste(img)
    clean.save(tmp, format="PNG")
    os.replace(tmp, dest)


def overlap(out, code):
    """How well her outline covers the drawing's: shared area / combined area (1.0 = the same outline)."""
    d = np.asarray(Image.open(os.path.join(DRAW, f"menu_art_{code}.png")).getchannel("A")) >= 128
    p = np.asarray(out.getchannel("A")) >= 128
    return (d & p).sum() / (d | p).sum()


STEP2_DENOISE = 0.8   # how much of the step-1 photo step 2 paints over (0.75 kept the pose; the face needs a bit more)


def white_input(path, name):
    im = Image.open(path).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(os.path.join(ub.INPUT, SRC_SUB, name + ".png"))
    return f"{SRC_SUB}/{name}.png"


def do_normal(look, code, log, seeds):
    """Step 1: the drawing as a photo (pose and outline). Step 2, per seed: start from step 1 and repaint
    STEP2_DENOISE of it with her photo <image2> as face, hair and clothes. The seed whose outline best covers
    the drawing's goes to the game folder."""
    girl, folder = GIRLS[code]
    src, w_used = prepare(code)
    ref = ref_input(look, folder)
    name = f"{look}__menu_art_{code}"
    raw1 = run_job(job(src, None, prompt_photo(look, girl), f"{OUT_SUB}/{name}_step1", seeds[0]), f"{name}_step1", log)
    if not raw1:
        return False
    init = white_input(raw1, f"{name}_step1")
    best = None
    for seed in seeds:
        t0 = time.time()
        raw = run_job(job(src, ref, prompt_normal(look, girl), f"{OUT_SUB}/{name}_seed{seed}", seed,
                          init, STEP2_DENOISE), f"{name}_seed{seed}", log)
        if not raw:
            continue
        out, db, pb, k = fit_to_drawing(raw, code, w_used)
        out.save(os.path.join(PICS, f"{name}_seed{seed}.png"))
        ov = overlap(out, code)
        log(f"made {name} seed {seed} in {time.time() - t0:.0f} s: outline overlap {ov:.3f}, size x{k:.3f}")
        if best is None or ov > best[0]:
            best = (ov, seed, out)
    if not best:
        return False
    dest = os.path.join(LOOKS[look], "menu", f"menu_art_{code}.png")
    save_plain(best[2], dest)
    log(f"OK {name}: seed {best[1]} kept (outline overlap {best[0]:.3f}) -> {dest}")
    return True


GHOST_FACE = {
    "Sayori": "two round solid black eye holes and her open mouth as a black shape, nothing else",
    "Yuri": "two round solid black eye holes, nothing else",
    "Natsuki": "two round solid black eye holes, nothing else",
    "Monika": "two round solid black eye holes and her open smiling mouth as a black shape, nothing else",
}


def prompt_ghost(look, girl):
    clothes = ("" if look == "uniform" else
               f"Her clothes are the ones in <image1> ({FASHION_OUTFIT[girl]}): every piece of them, the jacket, the top or "
               "shirt under it, light-coloured "
               "ones too, becomes solid black, keeping their shapes from <image1>; do not copy the clothes or bare legs "
               "of <image2>. ")
    return (clothes + "Redraw the photo <image1> in exactly the style of the black-and-white picture <image2>: hard pure black and "
            "pure white only, no grey and no colour, like a stencil. Her hair and all her clothes, socks or stockings "
            "and shoes become solid black, with thin white lines only where <image2> shows edges and folds. Her skin "
            "becomes plain white. Her face becomes a blank white face with " + GHOST_FACE[girl] + ": no eyebrows, no nose, "
            "no other features. Keep <image1>'s pose, outline, size and place exactly; plain white background.")


def do_ghost(look, code, log, seed):
    """Start from the finished normal photo; hard black and white like the ghost drawing; its outline kept exactly."""
    girl, _ = GIRLS[code]
    normal = Image.open(os.path.join(LOOKS[look], "menu", f"menu_art_{code}.png")).convert("RGBA")
    k = WORK_H / normal.height
    w = round(normal.width * k)
    big = normal.resize((w, WORK_H), Image.LANCZOS)
    bg = Image.new("RGBA", (-(-w // 32) * 32, WORK_H), (255, 255, 255, 255))
    bg.alpha_composite(big)
    src = f"{SRC_SUB}/{look}__menu_art_{code}_normal.png"
    bg.convert("RGB").save(os.path.join(ub.INPUT, src))
    g = Image.open(os.path.join(DRAW, f"menu_art_{code}_ghost.png")).convert("RGBA")
    gb = Image.new("RGBA", g.size, (255, 255, 255, 255))
    gb.alpha_composite(g)
    ref = f"{SRC_SUB}/menu_art_{code}_ghost_drawing.png"
    gb.convert("RGB").save(os.path.join(ub.INPUT, ref))
    name = f"{look}__menu_art_{code}_ghost"
    t0 = time.time()
    raw = run_job(job(src, ref, prompt_ghost(look, girl), f"{OUT_SUB}/{name}", seed), name, log)
    if not raw:
        return False
    im = Image.open(raw).convert("L").crop((0, 0, w, WORK_H)).resize(normal.size, Image.LANCZOS)
    bw = np.where(np.asarray(im.filter(ImageFilter.MedianFilter(3))) >= 128, 255, 0).astype(np.uint8)
    out = Image.merge("RGBA", [Image.fromarray(bw)] * 3 + [normal.getchannel("A")])
    out.save(os.path.join(PICS, name + ".png"))
    dest = os.path.join(LOOKS[look], "menu", f"menu_art_{code}_ghost.png")
    save_plain(out, dest)
    log(f"OK {name} in {time.time() - t0:.0f} s -> {dest}")
    return True


def do_break(look, log):
    """The broken picture, cut the same way as the original from this look's new normal photos.
    break_map.npz (ddlc_title_break_map.py) says, for each pixel, which drawing it came from and its shift.
    Pixels the map could not place: a flat block of colour in the original (little change around it) is kept as
    drawn; any other (mostly edges next to see-through areas) takes the piece of its nearest placed neighbour."""
    from scipy.ndimage import distance_transform_edt, uniform_filter
    import ddlc_title_break_map as bm
    mp = np.load(os.path.join(LOGDIR, "break_map.npz"))
    who, sx, sy = mp["who"], mp["dx"], mp["dy"]
    brk = np.asarray(Image.open(os.path.join(DRAW, "menu_art_s_break.png")).convert("RGBA")).astype(np.float32)
    vis = brk[..., 3] > 0
    lum = brk[..., :3].mean(-1)
    flat = (uniform_filter(lum ** 2, 7) - uniform_filter(lum, 7) ** 2) < 6.0      # colour hardly changes nearby
    block = vis & (who < 0) & flat
    fill = vis & (who < 0) & ~flat
    _, (iy, ix) = distance_transform_edt(who < 0, return_indices=True)
    who = np.where(fill, who[iy, ix], who)
    sx = np.where(fill, sx[iy, ix], sx)
    sy = np.where(fill, sy[iy, ix], sy)
    out = np.zeros_like(brk)
    H, W = who.shape
    yy, xx = np.mgrid[0:H, 0:W]
    for ci, code in enumerate(bm.CODES):
        photo = Image.open(os.path.join(LOOKS[look], "menu", f"menu_art_{code}.png")).convert("RGBA")
        c = Image.new("RGBA", (W, H))
        c.paste(photo, (0, 0))
        c = np.asarray(c).astype(np.float32)
        m = vis & (who == ci)
        srcy = np.clip(yy - sy, 0, H - 1)
        srcx = np.clip(xx - sx, 0, W - 1)
        out[m] = c[srcy[m], srcx[m]]
    out[block] = brk[block]
    out[..., 3] = np.minimum(out[..., 3], brk[..., 3])          # the original's see-through areas stay see-through
    img = Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")
    name = f"{look}__menu_art_s_break"
    img.save(os.path.join(PICS, name + ".png"))
    dest = os.path.join(LOOKS[look], "menu", "menu_art_s_break.png")
    save_plain(img, dest)
    log(f"OK {name}: {int((who >= 0).sum())} pixels from the new photos, {int(block.sum())} colour-block pixels "
        f"kept as drawn -> {dest}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--look", default="uniform,fashion")
    ap.add_argument("--only", default="s,y,n,m")
    ap.add_argument("--step", default="normal")
    ap.add_argument("--seeds", default="42,7,1234")
    a = ap.parse_args()
    os.makedirs(LOGDIR, exist_ok=True)
    logf = open(os.path.join(LOGDIR, "run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    for look in a.look.split(","):
        for code in a.only.split(","):
            try:
                if a.step == "normal":
                    do_normal(look, code, log, [int(x) for x in a.seeds.split(",")])
                elif a.step == "ghost":
                    do_ghost(look, code, log, int(a.seeds.split(",")[0]))
                elif a.step == "break":
                    do_break(look, log)
                    break
            except Exception as e:
                log(f"ERROR {a.step} {look} {code}: {type(e).__name__}: {e}")


if __name__ == "__main__":
    sys.exit(main())
