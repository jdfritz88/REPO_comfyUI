r"""DDLC photos: every mouth must match its drawing (user, 2026-11-17: "Natsuki is gritting her teeth, where as the images
have her mouth closed" and then "none of the mouth expressions ... actually match the illustration mouth. CHECK ALL 153
... mouth expression MUST MATCH. NO exceptions.").

Why they didn't: the 153 photos were made before the face stage existed (the story scenes got it); the editor kept or
changed mouths as it liked. A whole-face stage was tried first (2026-11-17, logs\ddlc_hair_scale\mouth_test.png): it
changed her eye color (Natsuki's pink eyes went grey) and pulled a scowl over the whole face. So this stage repaints
ONLY THE MOUTH:
  1. the lips are found in the photo by color (the reddest wide patch inside the face the clothing model marks);
  2. an oval around them (wide enough for the drawing's widest mouth) is the only place painted - a mask file per look
     in input\ddlc_hair\mouth_masks\;
  3. FreedomFaceCrop cuts out that place from the photo (blanked with the skin around it) and from the drawing, enlarged;
     the editor paints the drawing's mouth there with words read from each drawing by eye (MOUTH below);
  4. FreedomFacePaste puts it back with a soft edge; the cut-out photo keeps its see-through-ness.
Starts from input\ddlc_hair\looks\ (the photos before the hair stage); writes input\ddlc_hair\looks_mouth\ - the hair
batch starts from those.
Run: <comfy venv python> ddlc_mouth_fix.py [--only a,b] [--dest folder]

The 35 story scenes (--scenes): the scene photos do not line up with the drawings at the mouth (the editor gave them
real-size lips, a little off the drawn spot), so each scene's drawn mouth and the photo's own lips were found and checked
by eye (logs\ddlc_hair_scale\scene_mouth_picks.json -> scene_mouth_check.py -> scene_mouth_boxes.json). The oval covers
both; the drawing is moved so its mouth sits on the photo's lips. No see-through part (the room stays).
Writes input\ddlc_hair\scenes_mouth\ - the hair batch starts from those.
"""
import argparse
import json
import os
import sys
import time

import ddlc_lifelike_batch as b
import ddlc_scenes_batch as sb
import ddlc_hair_batch as hb

# the mouths, as the drawings show them (read from logs\ddlc_hair_scale\mouths_*.png)
W = {
    "closed_smile": "a closed-mouth smile: her lips are pressed together and closed all the way, the corners turned "
                    "up, no teeth showing at all, no gap between her lips",
    "closed_flat": "her lips are closed all the way in a small, straight, relaxed line, no teeth and no gap showing",
    "closed_down": "her lips are closed in a small line with the corners turned slightly down, no teeth showing",
    "pout": "a pout: her lips are closed and pushed forward, small and puffed, no teeth showing",
    "tiny_open": "her lips are only very slightly parted, a tiny small opening in the middle, no teeth showing",
    "small_open": "her mouth is slightly open in a small rounded shape, dark inside, no teeth showing",
    # the open mouths never name the tongue: any mention of it ("resting inside, not sticking out" too) gave a tongue
    # sticking out over her lower lip (Natsuki, Monika "nervous", 2026-11-17); "the inside of her mouth dark" did not
    "open": "her mouth is clearly open in a rounded shape, about as tall as it is wide, as when speaking, the edge of "
            "her upper teeth showing at the top, the inside of her mouth dark",
    "wide": "her mouth is wide open in a large rounded shape, taller than it is wide, the edge of her upper teeth "
            "showing at the top, the inside of her mouth dark",
    "open_smile": "an open-mouthed smile: her mouth is clearly open with the corners turned up, a row of her upper "
                  "teeth showing at the top, the inside of her mouth dark",
    "open_teeth": "her mouth is clearly open in a rounded shape, a row of her upper teeth showing at the top, the "
                  "inside of her mouth dark",
    "fang_open": "her mouth is clearly open in a rounded shape, about as tall as it is wide, one small pointed fang "
                 "tooth showing at the top, the inside of her mouth dark",
    "fang_smile": "an open-mouthed smile with the corners turned up, her mouth clearly open, one small pointed fang "
                  "tooth showing at the top, the inside of her mouth dark",
    "scream": "her mouth is wide open in horror, taller than it is wide, both her upper and lower teeth showing, the "
              "inside of her mouth dark",
    "clenched": "teeth gritted in anger: her lips are parted and both rows of her white teeth are clenched together "
                "and clearly visible between her lips",
    "grin": "a big happy toothy grin: her lips are drawn wide and both rows of her white teeth show, clenched "
            "together, between her lips",
    "wavy": "an awkward, flustered grimace: her lips are slightly parted in a small wavy line and her upper and lower "
            "teeth are clenched together and visible between her lips",
    "wavy_open": "a frightened grimace: her mouth is open in a wavy shape and both her upper teeth and her lower teeth "
                 "are visible, with a small dark gap between them",
    "small_oval": "a small, narrow mouth: her thin lips are parted in a small oval, much narrower than a smile, and the "
                  "edges of her upper and lower teeth show inside it, close together",
}
BY_FACE = {
    "natsuki": {"angry": "clenched", "annoyed": "fang_open", "blushing": "fang_smile", "concerned": "small_open",
                "curious": "small_open", "embarrassed": "fang_open", "explaining": "fang_open",
                "flustered": "fang_open", "glad": "grin", "happy": "closed_smile", "horrified": "scream",
                "nervous": "small_open", "prideful": "fang_smile", "pouting": "pout", "sad": "closed_down",
                "smiling": "closed_smile", "scared": "small_open", "shocked": "fang_open", "worried": "small_open"},
    "sayori": {"annoyed": "pout", "nervous": "open_smile", "pouting": "pout", "blushing": "open_smile",
               "angry": "open", "concerned": "wide", "crying": "wide", "curious": "tiny_open", "embarrassed": "wide",
               "explaining": "open", "excited": "open_smile", "flustered": "tiny_open", "glad": "open_smile",
               "happy": "closed_smile", "relieved": "closed_smile", "sad": "closed_flat", "smiling": "closed_smile",
               "scared": "open", "shocked": "wide", "worried": "tiny_open"},
    "yuri": {"angry": "small_open", "annoyed": "tiny_open", "blushing": "wavy", "concerned": "small_open",
             "curious": "tiny_open", "embarrassed": "wavy", "flustered": "wavy", "glad": "open_smile",
             "happy": "open_smile", "nervous": "open_smile", "really happy": "open_smile", "resolve": "small_open",
             "sad": "small_open", "scared": "wavy_open", "serious": "tiny_open", "smiling": "closed_smile",
             "shocked": "wavy_open", "worried": "small_open"},
    "monika": {"playful frown": "small_open", "playful smile": "closed_smile", "angry": "small_oval",
               "annoyed": "closed_flat", "blushing": "closed_smile", "concerned": "closed_flat",
               "crying": "closed_flat", "curious": "closed_flat", "embarrassed": "open_smile", "flirty": "closed_smile",
               "glad": "closed_smile", "happy": "closed_smile", "horrified": "closed_smile", "nervous": "open_teeth",
               "oh": "small_oval", "really happy": "open_smile", "resolve": "closed_flat", "sad": "small_oval",
               "scared": "open_teeth", "serious": "closed_flat", "shocked": "open_teeth", "worried": "small_oval"},
}
SKIP = {"natsuki__full__vomit"}      # her mouth is hidden behind her hand and the vomit in the drawing
# picture 1 = the start (photo, old lips wiped, the drawn mouth put in) and picture 2 = the drawing. Tried on
# 2026-11-17: picture 1 = the wiped photo without the drawn mouth stopped the drawing's ink outline being copied but
# left open mouths too closed; with the drawn tongue darkened (FreedomColorMatch) and the tongue left out of the words,
# the start as picture 1 gives the drawn opening without a tongue sticking out (Natsuki annoyed, Monika relaxed nervous).
MOUTH_STAGE = ("transform the image to realistic photograph. Picture 1 is a close-up photo of a real woman's face; the "
               "area around her mouth is still a drawing. Picture 2 is the drawing of the same place. Make her mouth a "
               "real photograph, keeping exactly the shape, size and opening of the drawn mouth: {mouth}. Keep her skin "
               "tone, lip color, nose, cheeks, chin and lighting from picture 1. Real photograph, real skin, real lips "
               "and teeth, no drawn outlines.")
CONTEXT, SIZE, GROW, FEATHER = 1.8, 1024, 6, 14
MASKS = os.path.join(hb.SRC, "mouth_masks")
DEST = os.path.join(hb.SRC, "looks_mouth")
OUT_SUB = "ddlc_mouth"


def mouth_words(look):
    g, face = look["girl"].lower(), look["face"]
    return W[BY_FACE[g][face]]


# how strongly the editor repaints (user test 2026-11-17, logs/ddlc_hair_scale/mouth_test_history.md): closed mouths
# at 0.75 (at 0.85 Monika's closed smile showed teeth), open mouths and teeth at 0.85 (at 0.75 Sayori's open mouth
# stayed nearly shut)
CLOSED = {"closed_smile", "closed_flat", "closed_down", "pout", "tiny_open", "small_oval"}  # small_oval: at 0.85 Monika "angry" got big full lips


def strength(look):
    return 0.75 if BY_FACE[look["girl"].lower()][look["face"]] in CLOSED else 0.85


# where the color finder took her pink eyeshadow for lips (logs/ddlc_hair_scale/mask_sheet.png, 2026-11-17): the lips
# read by eye from a zoomed, gridded view (x0, y0, x1, y1 in the 960 x 960 photo)
LIPS_BY_HAND = {"natsuki__explain__annoyed": (429, 406, 469, 419),
                "natsuki__relaxed__explaining": (427, 400, 465, 424)}


def make_masks(names):
    """the oval around her lips, per look (white = paint here)"""
    sys.path.insert(0, os.path.join(b.REPO, "logs", "ddlc_hair_scale"))
    import numpy as np
    from PIL import Image, ImageDraw
    from lips_find import lips, white
    os.makedirs(MASKS, exist_ok=True)
    for n in names:
        p = os.path.join(MASKS, n + ".png")
        im = white(os.path.join(hb.SRC, "looks", n + ".png"))
        bx = LIPS_BY_HAND.get(n) or lips(im)
        if not bx:
            raise RuntimeError("no lips found in " + n)
        x0, y0, x1, y1 = bx
        cx, cy, w = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, 20)
        m = Image.new("L", im.size, 0)
        # the lower face: from just under the nose to the chin, cheek to cheek (a small oval round the lips let the
        # editor copy the old lips back from its edge - Monika's open smile stayed, test 2026-11-17); eyes stay out
        ImageDraw.Draw(m).ellipse((cx - w * 1.15, cy - w * 0.55, cx + w * 1.15, cy + w * 0.95), fill=255)
        m.save(p)


# the drawn mouth is put in, then repainted by strength(look) (1.0 = from nothing: the editor then painted its own
# toothy smile whatever the words said - Monika "happy", test 2026-11-17)


SCENE_BOXES = os.path.join(hb.TOPIC, "scene_mouth_boxes.json")
SCENE_MASKS = os.path.join(hb.SRC, "scene_mouth_masks")
SCENE_DRAWINGS = os.path.join(hb.SRC, "scene_drawings")
SCENE_DEST = os.path.join(hb.SRC, "scenes_mouth")


def scene_inputs(names, boxes):
    """per scene: the oval mask (drawn mouth + the photo's own lips) and the drawing moved onto the photo's lips"""
    import numpy as np
    from PIL import Image, ImageDraw
    os.makedirs(SCENE_MASKS, exist_ok=True)
    os.makedirs(SCENE_DRAWINGS, exist_ok=True)
    for n in names:
        info = boxes[n]
        ph = Image.open(os.path.join(hb.SRC, "scenes", n + ".png"))
        sx, sy = ph.size[0] / 1280, ph.size[1] / 720  # the boxes are in 1280 x 720 pixels
        bx, lp = info["box"], info["lips"] or info["box"]
        u = [min(bx[0], lp[0]), min(bx[1], lp[1]), max(bx[2], lp[2]), max(bx[3], lp[3])]
        g = max(10, 0.35 * max(u[2] - u[0], u[3] - u[1]))
        m = Image.new("L", ph.size, 0)
        ImageDraw.Draw(m).ellipse(((u[0] - g) * sx, (u[1] - g) * sy, (u[2] + g) * sx, (u[3] + g) * sy), fill=255)
        m.save(os.path.join(SCENE_MASKS, n + ".png"))
        dx = round(((lp[0] + lp[2]) - (bx[0] + bx[2])) / 2 * sx)
        dy = round(((lp[1] + lp[3]) - (bx[1] + bx[3])) / 2 * sy)
        dr = np.asarray(Image.open(os.path.join(sb.INPUT, n + ".png")).convert("RGB").resize(ph.size, Image.BICUBIC))
        dr = np.roll(dr, (dy, dx), axis=(0, 1))
        Image.fromarray(dr).save(os.path.join(SCENE_DRAWINGS, n + ".png"))


def scene_job(s, n, info, denoise=None):
    """the same mouth stage for a story scene: no cut-out, no grey, the room kept"""
    look = {"file": n + ".png", "girl": n.split("_")[0], "face": n, "face_words": ""}
    j = job(s, look, denoise or (0.75 if info["type"] in CLOSED else 0.85), words=W[info["type"]])
    for k in ("95", "96", "97", "112"):
        j.pop(k)
    j["7"]["inputs"]["image"] = "ddlc_hair/scenes/" + n + ".png"
    j["8"]["inputs"]["image"] = "ddlc_hair/scene_drawings/" + n + ".png"
    j["98"]["inputs"]["image"] = "ddlc_hair/scene_mouth_masks/" + n + ".png"
    j["100"]["inputs"]["photo"] = ["7", 0]
    j["111"]["inputs"]["photo"] = ["7", 0]
    j["21"]["inputs"]["images"] = ["111", 0]
    return j


# a different random start for a photo where the first one missed (checked by eye; logs/ddlc_hair_scale/mouth_redo.txt)
SEED = {"sayori__excited__angry": 2, "sayori__relaxed__angry": 2, "yuri__relaxed__scared": 2}  # seed 1 left them
# nearly closed / oddly outlined; seed 2 matches (logs/ddlc_hair_scale/mouth_test_history.md, 2026-11-17)


def job(s, look, denoise=None, words=None):
    name = look["file"][:-4]
    j = {"1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": s["unet"]}},
         "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": s["clip"], "type": s["clip_type"], "device": "default"}},
         "6": {"class_type": "VAELoader", "inputs": {"vae_name": s["vae"]}},
         "7": {"class_type": "LoadImage", "inputs": {"image": "ddlc_hair/looks/" + look["file"]}},
         "8": {"class_type": "LoadImage", "inputs": {"image": "ddlc_looks/" + look["file"]}},
         # the cut-out photo on plain grey (its empty background would show the editor stray colors)
         "95": {"class_type": "EmptyImage", "inputs": {"width": 960, "height": 960, "batch_size": 1, "color": 0xC8C8C8}},
         "96": {"class_type": "InvertMask", "inputs": {"mask": ["7", 1]}},
         "97": {"class_type": "ImageCompositeMasked", "inputs": {"destination": ["95", 0], "source": ["7", 0], "x": 0,
                                                                 "y": 0, "resize_source": False, "mask": ["96", 0]}},
         "98": {"class_type": "LoadImageMask", "inputs": {"image": "ddlc_hair/mouth_masks/" + look["file"],
                                                          "channel": "red"}},
         "100": {"class_type": "FreedomFaceCrop", "inputs": {"photo": ["97", 0], "drawing": ["8", 0],
                                                              "model": sb.SC["seg_model"], "context": CONTEXT,
                                                              "size": SIZE, "grow": GROW,
                                                              "blank_style": "skin around the face",
                                                              "add_mask": ["98", 0], "find": "only the add_mask area"}}}
    m1 = b._model(j, s, s["loras"], "")
    # only the mouth's shape, not the expression's name: "happy - a closed-mouth smile ..." still got a toothy grin
    # (Natsuki "happy", three seeds); the same words without "happy" gave the closed smile (2026-11-17)
    mouth = words or mouth_words(look)
    # the drawing's mouth area pasted into the photo's crop: the starting picture and picture 1
    j["94"] = {"class_type": "FreedomColorMatch", "inputs": {"drawing": ["100", 1], "photo": ["100", 0],
                                                             "mask": ["100", 2], "ring": 24}}
    j["99"] = {"class_type": "ImageCompositeMasked", "inputs": {"destination": ["94", 2], "source": ["94", 0],
                                                                "x": 0, "y": 0, "resize_source": False,
                                                                "mask": ["94", 1]}}
    b._encode(j, s, ("103", "104", "105", "106"), ["99", 0], MOUTH_STAGE.replace("{mouth}", mouth), ["100", 1])
    j["104"]["inputs"].pop("image2", None)
    j.update({
        "107": {"class_type": "VAEEncode", "inputs": {"pixels": ["99", 0], "vae": ["6", 0]}},
        # the editor repaints a little more than is pasted back: its repaint edge is blocky (8-pixel steps) and showed as a
        # hard oval when the softened paste edge reached past it (2026-11-17)
        "114": {"class_type": "GrowMask", "inputs": {"mask": ["94", 3], "expand": 24, "tapered_corners": True}},
        "108": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["107", 0], "mask": ["114", 0]}},
        "109": {"class_type": "KSampler", "inputs": {"model": [m1, 0], "positive": ["105", 0], "negative": ["106", 0],
                                                      "latent_image": ["108", 0],
                                                      "seed": SEED.get(name) or sb.SC["face_seed"] or s["seed"],
                                                      "steps": sb.SC["face_steps"] or s["steps"],
                                                      "cfg": sb.SC["face_cfg"] or s["cfg"],
                                                      "sampler_name": sb.SC["face_sampler"] or s["sampler"],
                                                      "scheduler": sb.SC["face_scheduler"] or s["scheduler"],
                                                      "denoise": denoise or strength(look)}},
        "110": {"class_type": "VAEDecode", "inputs": {"samples": ["109", 0], "vae": ["6", 0]}},
        "111": {"class_type": "FreedomFacePaste", "inputs": {"photo": ["97", 0], "new_face": ["110", 0],
                                                              "face_mask": ["94", 3], "crop": ["100", 3],
                                                              "feather": FEATHER}},
        "112": {"class_type": "JoinImageWithAlpha", "inputs": {"image": ["111", 0], "alpha": ["7", 1]}},
        "21": {"class_type": "SaveImage", "inputs": {"images": ["112", 0], "filename_prefix": f"{OUT_SUB}/{name}"}},
    })
    return j


def main():
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--dest", default=DEST)
    ap.add_argument("--skip-done", action="store_true")
    ap.add_argument("--denoise", type=float, default=0.0, help="test only")
    ap.add_argument("--limit", type=int, default=0, help="at most this many photos not done yet (runs in parts)")
    ap.add_argument("--scenes", action="store_true", help="the 35 story scenes instead of the 153 photos")
    ap.add_argument("--seed", type=int, default=0, help="test only: another random start")
    a = ap.parse_args()
    if a.seed:
        for n in a.only.split(","):
            SEED[n] = a.seed
    s = b.settings()
    sb.scene_settings()
    hb.sources()
    if a.scenes:
        return scenes_main(a, s)
    looks = {l["file"][:-4]: l for l in json.load(open(os.path.join(b.INPUT, "_index.json"), encoding="utf-8"))}
    todo = [n for n in sorted(looks) if n not in SKIP and (not a.only or n in a.only.split(","))]
    if a.skip_done:
        todo = [n for n in todo if not os.path.exists(os.path.join(a.dest, n + ".png"))]
    if a.limit:
        todo = todo[:a.limit]
    make_masks(todo)
    os.makedirs(a.dest, exist_ok=True)
    logf = open(os.path.join(hb.TOPIC, "mouth_run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    log(f"mouth fix: {len(todo)} photos -> {a.dest}")
    for n in todo:
        if a.skip_done and os.path.exists(os.path.join(a.dest, n + ".png")):
            continue
        try:
            src = hb.run_one(job(s, looks[n], a.denoise or None), n, log)
            for _ in range(30):
                try:
                    with Image.open(src) as im:
                        im.convert("RGBA").save(os.path.join(a.dest, n + ".png"), format="PNG")
                    os.remove(src)
                    break
                except PermissionError:
                    time.sleep(1)
        except Exception as e:  # noqa: BLE001
            log(f"{n}: FAILED {e}")
    log("mouth fix finished")


def scenes_main(a, s):
    from PIL import Image
    boxes = json.load(open(SCENE_BOXES, encoding="utf-8"))
    dest = SCENE_DEST if a.dest == DEST else a.dest
    # scenes whose photo mouth was checked by eye and already matches its drawing are not repainted
    todo = [n for n in sorted(boxes) if not boxes[n].get("already_matches") and (not a.only or n in a.only.split(","))]
    if a.skip_done:
        todo = [n for n in todo if not os.path.exists(os.path.join(dest, n + ".png"))]
    if a.limit:
        todo = todo[:a.limit]
    scene_inputs(todo, boxes)
    os.makedirs(dest, exist_ok=True)
    logf = open(os.path.join(hb.TOPIC, "mouth_run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    log(f"scene mouth fix: {len(todo)} scenes -> {dest}")
    for n in todo:
        try:
            src = hb.run_one(scene_job(s, n, boxes[n], a.denoise or None), n, log)
            for _ in range(30):
                try:
                    with Image.open(src) as im:
                        im.convert("RGB").save(os.path.join(dest, n + ".png"), format="PNG")
                    os.remove(src)
                    break
                except PermissionError:
                    time.sleep(1)
        except Exception as e:  # noqa: BLE001
            log(f"{n}: FAILED {e}")
    log("scene mouth fix finished")


if __name__ == "__main__":
    main()
