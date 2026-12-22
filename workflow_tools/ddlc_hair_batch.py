r"""DDLC last stage: make the hair smaller (user, 2026-11-17): "Last stage for all 35 scenes and 153 photos: keep every
expression, every pose, every eye, legs, fingers, mouths, shoulders as is ... SCALE down all hair styles to be
proportionate with the heads. Right now ALL 153 final photos and scene hairs look like WIGS ... ALL OTHER ELEMENTS must
match the illustrations."

Starts from the FINISHED pictures (the 153 photos and the 35 scene photos) and changes only her hair:
  1. FreedomHairShrink: her face stays where it is; hair past her face edge is pulled in toward it (scale), clips and
     ribbons move with it; the places it uncovers become the fill mask.
  2. The editor (Qwen-Image-Edit 2511 + the stage 1 LoRAs, 4 steps, full noise) paints ONLY inside the fill mask: what is
     behind her hair (the room, her clothes, her shoulders) or, for a cut-out photo, the plain background.
  3. Every pixel outside the fill mask comes back from step 1 (ImageCompositeMasked). A cut-out photo gets its
     see-through-ness back: unchanged outside the fill mask, BiRefNet's inside it.
Settings are read from STEP 12 of the saved Freedom_SDXL_v05.json (roles hair_*, built by v05_hair_stage.py).

The pictures it starts from are copied once into input\ddlc_hair\ (looks\ and scenes\), so a rerun always starts from
the pictures before the hair change, never from an already-shrunk one.
Run: <comfy venv python> ddlc_hair_batch.py [--only a,b] [--kind looks|scenes|both] [--dest test_folder] [--scale 0.7]
"""
import argparse
import json
import os
import shutil
import time
import uuid

import ddlc_lifelike_batch as b
import ddlc_scenes_batch as sb

SRC = os.path.join(b.REPO, "input", "ddlc_hair")
LOOKS_DONE = os.path.join(b.TOPIC, "pictures")
SCENES_DONE = os.path.join(b.TOPIC, "scenes")
TOPIC = os.path.join(b.REPO, "logs", "ddlc_hair_scale")
OUT_SUB = "ddlc_hair"

HAIR_SCALE = 0.92        # user, 2026-11-17: halfway between today's photo and 0.85
HEAD_SCALE = 0.95        # photos only (scenes are close-ups: framing kept). ANSUR II: shoulders 3.37 x face width; Sayori 3.22, Natsuki 3.18 in the photos
HAIR_GROW = 4
HAIR_LOOK_WORDS = ("transform the image to realistic photograph. Picture 1 is a photo of a real woman on a plain light "
                   "grey background. Paint the flat grey patches beside her hair with exactly what is behind them: "
                   "where her top, her shoulders or her neck continue behind her hair, continue them with the same "
                   "cloth, color and light; everywhere else, the same plain light grey background. Do not paint any "
                   "hair, strands or ribbons in the grey patches. Keep her hair, face, hands and clothes exactly as "
                   "they are.")
HAIR_SCENE_WORDS = ("transform the image to realistic photograph. Picture 1 is a photo of a real woman in a room. "
                    "Paint the flat grey patches beside her hair with exactly what is behind them: the room and its "
                    "things, her clothes, her shoulders and her neck, continued with the same colors and light. Do not "
                    "paint any hair or strands in the grey patches. Keep her hair, face, hands, clothes and the rest of "
                    "the picture exactly as they are.")
H = {"scale": HAIR_SCALE, "head_scale": HEAD_SCALE, "grow": HAIR_GROW, "look_words": HAIR_LOOK_WORDS, "scene_words": HAIR_SCENE_WORDS,
     "seed": 1, "steps": 4, "cfg": 1.0, "sampler": "euler", "scheduler": "simple", "seg_model": sb.CLOTHES_MODEL}


# each woman's own sizes (user's ticks on the pick page, https://claude.ai/artifact/C6B5UYKYTyMXBQspYvCUpT): hair = how
# far her hair reaches past her face, head = her head's size, both compared with today. Read from v05's box
# "hair_sizes" (one line per woman: name hair head); a woman with no line is not run yet.
SIZES_TEXT = ("monika 0.88 0.92\nsayori 0.88 0.92\nyuri 0.88 0.92\n"
              "natsuki - waiting for the user's pick (hair 0.80-0.86, head 0.88-0.90 on the pick page)")


def parse_sizes(text):
    out = {}
    for line in text.splitlines():
        p = line.split()
        if len(p) >= 3:
            try:
                out[p[0].lower()] = (float(p[1]), float(p[2]))
            except ValueError:
                pass
    return out


def hair_settings():
    """the hair stage's boxes in the saved v05 (if they are there yet), else the values above"""
    w = json.load(open(b.V05, encoding="utf-8"))
    roles = b.step12(w)
    if "hair_shrink" not in roles:
        return False
    v = roles.__getitem__
    H["seg_model"], H["scale"], H["head_scale"], H["grow"] = (v("hair_shrink")[0], float(v("hair_shrink")[1]),
                                                       float(v("hair_shrink")[2]), int(v("hair_shrink")[3]))
    H["look_words"], H["scene_words"] = v("hair_look_words")[0], v("hair_scene_words")[0]
    H["sizes"] = parse_sizes(v("hair_sizes")[0]) if "hair_sizes" in roles else {}
    k = v("hair_sampler")
    H.update(seed=int(k[0]), steps=int(k[2]), cfg=float(k[3]), sampler=k[4], scheduler=k[5])
    return True


def sources():
    """copies the finished pictures into input\\ddlc_hair\\ once (the 'before' set)"""
    for kind, done in (("looks", LOOKS_DONE), ("scenes", SCENES_DONE)):
        d = os.path.join(SRC, kind)
        if os.path.isdir(d) and len(os.listdir(d)) >= len([n for n in os.listdir(done) if n.endswith(".png")]):
            continue
        os.makedirs(d, exist_ok=True)
        for n in os.listdir(done):
            if n.endswith(".png") and not os.path.exists(os.path.join(d, n)):
                shutil.copyfile(os.path.join(done, n), os.path.join(d, n))


def job(s, kind, name, keep=None, scale=None, head=None):
    cut = kind == "looks"
    j = {"1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": s["unet"]}},
         "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": s["clip"], "type": s["clip_type"], "device": "default"}},
         "6": {"class_type": "VAELoader", "inputs": {"vae_name": s["vae"]}},
         # a photo whose mouth was fixed first (ddlc_mouth_fix.py) starts from the fixed one
         "7": {"class_type": "LoadImage", "inputs": {"image": "ddlc_hair/%s/%s.png" % (
             (kind + "_mouth") if os.path.isfile(os.path.join(SRC, kind + "_mouth", name + ".png")) else kind, name)}},
         "70": {"class_type": "FreedomHairShrink", "inputs": {"image": ["7", 0], "model": H["seg_model"],
                                                              "scale": scale or H["scale"],
                                                              "head_scale": (head or H["head_scale"]) if cut else 1.0,
                                                              "grow": H["grow"]}}}
    if cut:
        j["70"]["inputs"]["see_through"] = ["7", 1]
    if keep:
        j["69"] = {"class_type": "LoadImageMask", "inputs": {"image": "ddlc_scenes/" + keep, "channel": "red"}}
        j["70"]["inputs"]["keep"] = ["69", 0]
    m1 = b._model(j, s, s["loras"], "")
    b._encode(j, s, ("71", "72", "73", "74"), ["70", 1], H["look_words"] if cut else H["scene_words"])
    j.update({
        "75": {"class_type": "VAEEncode", "inputs": {"pixels": ["70", 1], "vae": ["6", 0]}},
        "76": {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["75", 0], "mask": ["70", 2]}},
        "77": {"class_type": "KSampler", "inputs": {"model": [m1, 0], "positive": ["73", 0], "negative": ["74", 0],
                                                    "latent_image": ["76", 0], "seed": H["seed"], "steps": H["steps"],
                                                    "cfg": H["cfg"], "sampler_name": H["sampler"],
                                                    "scheduler": H["scheduler"], "denoise": 1.0}},
        "78": {"class_type": "VAEDecode", "inputs": {"samples": ["77", 0], "vae": ["6", 0]}},
        "79": {"class_type": "ImageCompositeMasked", "inputs": {"destination": ["70", 0], "source": ["78", 0], "x": 0,
                                                                "y": 0, "resize_source": False, "mask": ["70", 2]}},
    })
    if not cut:
        j["21"] = {"class_type": "SaveImage", "inputs": {"images": ["79", 0], "filename_prefix": f"{OUT_SUB}/{name}"}}
        return j
    j.update({
        # BiRefNet reads the painted picture on grey; its answer counts only inside the fill mask
        "80": {"class_type": "ImageCompositeMasked", "inputs": {"destination": ["70", 1], "source": ["78", 0], "x": 0,
                                                                "y": 0, "resize_source": False, "mask": ["70", 2]}},
        "17": {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": s["bg_model"]}},
        "81": {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["17", 0], "image": ["80", 0]}},
        "82": {"class_type": "InvertMask", "inputs": {"mask": ["81", 0]}},
        "83": {"class_type": "MaskComposite", "inputs": {"destination": ["70", 3], "source": ["70", 2], "x": 0, "y": 0,
                                                         "operation": "subtract"}},
        "84": {"class_type": "MaskComposite", "inputs": {"destination": ["82", 0], "source": ["70", 2], "x": 0, "y": 0,
                                                         "operation": "multiply"}},
        "85": {"class_type": "MaskComposite", "inputs": {"destination": ["83", 0], "source": ["84", 0], "x": 0, "y": 0,
                                                         "operation": "add"}},
        "86": {"class_type": "JoinImageWithAlpha", "inputs": {"image": ["79", 0], "alpha": ["85", 0]}},
        "87": {"class_type": "FreedomJawRepair", "inputs": {"images": ["86", 0]}},       # as in v05's hair path
        "21": {"class_type": "SaveImage", "inputs": {"images": ["87", 0], "filename_prefix": f"{OUT_SUB}/{name}"}},
    })
    return j


def run_one(j, label, log):
    t0 = time.time()
    pid = b.post("/prompt", {"prompt": j, "client_id": str(uuid.uuid4())})["prompt_id"]
    while True:
        time.sleep(2)
        h = b.get("/history/" + pid)
        if pid in h:
            break
        if time.time() - t0 > 1800:
            raise RuntimeError("no result after 30 minutes")
    entry = h[pid]
    if entry.get("status", {}).get("status_str") != "success":
        msgs = [m for m in entry["status"].get("messages", []) if m[0] == "execution_error"]
        raise RuntimeError(json.dumps(msgs)[:2000])
    img = entry["outputs"]["21"]["images"][0]
    log(f"{label}: done in {time.time() - t0:.0f} s")
    return os.path.join(b.REPO, "output", img.get("subfolder", ""), img["filename"])


def main():
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--kind", default="both", choices=("looks", "scenes", "both"))
    ap.add_argument("--dest", default="", help="a test folder: pictures go there and are not deployed")
    ap.add_argument("--scale", type=float, default=0.0, help="test only: another scale than v05's box")
    ap.add_argument("--head", type=float, default=0.0, help="test only: another head scale than v05's box")
    ap.add_argument("--skip-done", action="store_true", help="skip pictures already done (in --dest, or for the real "
                    "run: listed in logs/ddlc_hair_scale/hair_done.txt)")
    a = ap.parse_args()
    s = b.settings()
    from_v05 = hair_settings()
    if not a.dest and (not from_v05 or a.scale or a.head):
        raise SystemExit("the real run reads the hair stage from v05's boxes: build them first (v05_hair_stage.py), "
                         "and no --scale")
    sources()
    looks = {l["file"][:-4]: l for l in json.load(open(os.path.join(b.INPUT, "_index.json"), encoding="utf-8"))}
    scenes = {x["name"]: x for x in json.load(open(os.path.join(sb.INPUT, "_index.json"), encoding="utf-8"))}
    todo = []
    if a.kind in ("looks", "both"):
        todo += [("looks", n) for n in sorted(looks)]
    if a.kind in ("scenes", "both"):
        todo += [("scenes", n) for n in sorted(scenes)]
    if a.only:
        want = set(a.only.split(","))
        todo = [t for t in todo if t[1] in want]
    sizes = H.get("sizes") or {}
    woman = lambda n: n.split("_")[0].lower()
    if not a.dest:   # the real run: each woman with her own sizes; a woman without them waits
        waiting = sorted({woman(n) for _, n in todo if woman(n) not in sizes})
        todo = [t for t in todo if woman(t[1]) in sizes]
    done_file = os.path.join(TOPIC, "hair_done.txt")
    done_set = set(open(done_file).read().split()) if os.path.isfile(done_file) else set()
    os.makedirs(TOPIC, exist_ok=True)
    logf = open(os.path.join(TOPIC, "hair_run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    log(f"hair stage: {len(todo)} pictures, sizes {sizes if not a.dest else (a.scale or H['scale'], a.head or H['head_scale'])}, "
        f"from v05 boxes: {from_v05}, dest {a.dest or 'the finished folders + game + F:/Chest'}"
        + ("" if a.dest or not waiting else f", waiting for sizes: {waiting}"))
    done = 0
    for kind, name in todo:
        final = os.path.join(a.dest, kind, name + ".png") if a.dest else \
            os.path.join(LOOKS_DONE if kind == "looks" else SCENES_DONE, name + ".png")
        if a.skip_done and a.dest and os.path.isfile(final):
            continue
        if a.skip_done and not a.dest and f"{kind}/{name}" in done_set:
            continue
        sc, hd = (a.scale or None, a.head or None) if a.dest else sizes[woman(name)]
        try:
            keep = scenes[name].get("keep") if kind == "scenes" else None
            src = run_one(job(s, kind, name, keep, sc, hd), f"{kind}/{name}", log)
            os.makedirs(os.path.dirname(final), exist_ok=True)
            for _ in range(30):                   # ComfyUI may still hold the file for a moment
                try:
                    with Image.open(src) as im:   # plain RGBA PNG like the game's own pictures
                        im.convert("RGBA").save(final, format="PNG")
                    os.remove(src)
                    break
                except PermissionError:
                    time.sleep(1)
            else:
                raise RuntimeError("could not move " + src)
            if not a.dest:
                if kind == "looks":
                    log(f"looks/{name}: in the game and in F:/Chest as {b.deploy(looks[name], final)}")
                else:
                    shutil.copyfile(final, os.path.join(sb.CHEST, name + ".png"))
                with open(done_file, "a") as f:
                    f.write(f"{kind}/{name}\n")
            done += 1
        except Exception as e:  # noqa: BLE001 - log it and go on
            log(f"{kind}/{name}: FAILED {e}")
    log(f"hair stage finished: {done} made")


if __name__ == "__main__":
    main()
