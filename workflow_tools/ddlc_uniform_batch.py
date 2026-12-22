"""DDLC uniform batch (user, 2026-11-19, relayed by the REPO_ddlc session).

Each fashion picture (REPO_ddlc/ddlc_assets_fashion) is re-made with only the clothes changed to the
club member's college uniform, taken from the original game drawing of the same look or scene.

Model and settings: ComfyUI's own template image_qwen_image_2_1_image_edit.json (Qwen-Image 2.1, the
"Replace costumes for the character" example): UNETLoader qwen_image_2.1_int8_convrot -> QwenImage21Cache
(auto, default) -> KSampler 25 steps, cfg 1, euler / simple; CLIPLoader qwen3vl_8b_int8_convrot (type
qwen_image); TextEncodeQwenImage21 resolution 0 (each reference keeps its own size), image_1 = the picture
to edit, image_2 = the reference; the prompt rewriter (refine_prompt) off, as the template ships.

Characters: the result is scaled to 960 x 960 and the background removed with ComfyUI's own BiRefNet
blueprint (RemoveBackground -> InvertMask -> JoinImageWithAlpha), as in the fashion set.
Scenes: scaled to 1280 x 720, room kept.

Output: plain PNGs (no job text) in REPO_ddlc/ddlc_assets_uniform/<girl|scenes>/<same name as fashion>.
Run pictures from ComfyUI are moved out of output/ into logs/ddlc_uniform_2026-11-19/pictures/.
Usage: python ddlc_uniform_batch.py [--only name,name] [--skip-done] [--scenes-only|--looks-only]
"""
import argparse
import json
import os
import shutil
import sys
import time
import urllib.request

from PIL import Image

SERVER = "http://127.0.0.1:8188"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(REPO)
FASHION = os.path.join(ROOT, "REPO_ddlc", "ddlc_assets_fashion")
UNIFORM = os.path.join(ROOT, "REPO_ddlc", "ddlc_assets_uniform")
INPUT = os.path.join(REPO, "input")
SRC_SUB = "ddlc_uniform_src"            # fashion pictures flattened on white, for LoadImage
OUT_SUB = "ddlc_uniform"
LOGDIR = os.path.join(REPO, "logs", "ddlc_uniform_2026-11-19")
PICS = os.path.join(LOGDIR, "pictures")

S = {
    "unet": "qwen_image_2.1_int8_convrot.safetensors",
    "clip": "qwen3vl_8b_int8_convrot.safetensors",
    "vae": "qwen_image_2.1_vae_bf16.safetensors",
    "bg_model": "birefnet.safetensors",
    "steps": 25, "cfg": 1.0, "sampler": "euler", "scheduler": "simple", "seed": 42,
}

KEEP = ("Keep everything else in <image1> exactly the same: her face and facial expression, eyes, eyebrows, "
        "nose, mouth, skin, hair, hairstyle and hair accessories, her pose, head angle, shoulders, arms, hands "
        "and every finger, legs, body shape, the camera angle and framing, the lighting, the background, and "
        "the realistic photographic look. ")
# The uniform as the game draws it (read by eye from each member's drawings, 2026-11-19; sheet
# logs/ddlc_uniform_2026-11-19/uniform_drawings.png). The drawing is still <image2>; these words make sure no part is lost.
UNIFORM_BASE = ("The uniform, exactly as drawn in <image2>: a blazer of smooth, fine, plain-woven fabric (not tweed, not "
                "flecked) in a soft pinkish taupe (mauve-gray-brown) color, with notched lapels, flap pockets and small "
                "shiny GOLD buttons; a crisp white collared shirt; a thin bright cherry-red ribbon tied in a small bow at "
                "the collar with long thin tails hanging down; a rust-orange-brown sweater vest knitted in a small "
                "diamond lattice pattern (a grid of little diamonds, not cable knit), clearly visible in the blazer's "
                "V-shaped front opening; and a navy-blue pleated skirt. ")
UNIFORM_WAY = {
    "Monika": "Her blazer is CLOSED: buttoned with its gold buttons at the waist, below the chest. Above that button the "
              "lapels open into a deep V from the collar down to below the chest, and the diamond-knit vest fills that V. ",
    "Natsuki": "Her blazer is CLOSED: buttoned with its gold buttons at the waist, below the chest. Above that button the "
               "lapels open into a V from the collar down to the chest, and the diamond-knit vest fills that V. ",
    "Sayori": "Her blazer is completely open and unbuttoned, hanging loose at both sides, so the whole diamond-knit vest "
              "shows from the collar down to the skirt, with the shirt collar a little loose. ",
    "Yuri": "Her blazer is longer and FULLY BUTTONED SHUT: its two front edges meet and overlap down the center of her "
            "body, fastened by three gold buttons in a vertical line from the middle of the chest down to the waist, so "
            "the blazer hugs her waist and its hem flares slightly over the skirt. Only above the top button do the "
            "lapels part, in a narrow V from the collar, where the red ribbon and a little of the diamond-knit vest "
            "show. Whatever <image1> shows her wearing open (a cardigan, a jacket), the blazer is NOT open. ",
}


def uniform_words(girl):
    return UNIFORM_BASE + UNIFORM_WAY.get(girl, "")


UNIFORM_WORDS = ("dress her in the exact college uniform she wears in the illustration <image2>: the same "
                 "blazer, collared shirt, neck ribbon, the knit sweater vest worn under the blazer whenever "
                 "<image2> shows one, skirt, socks and shoes that <image2> shows, every layer included, with the "
                 "same colors, knit texture, cut, buttons and pleats, and worn the same way (open or closed, tucked or untucked) as "
                 "in <image2>. The uniform is real fabric photographed in real life, with natural folds, seams "
                 "and stitching, fitted to her pose in <image1>. Only parts of the uniform that show in <image1>'s "
                 "framing appear. ")


# Looks whose own drawing shows no uniform (the mod's undressed "full" drawings, checked by eye 2026-11-19):
# the uniform comes from the same club member's own game drawing in uniform instead.
REF_OVERRIDE = {
    "monika__full__playful-frown.png": "monika__relaxed__happy.png",
    "monika__full__playful-smile.png": "monika__relaxed__happy.png",
}


# Pictures whose fashion photo holds something the first full run dropped (checked by eye against the
# fashion set, 2026-11-19, sheet logs/ddlc_uniform_2026-11-19/final_odd.png). These words name that thing.
_HANDS = ("Keep the second person's two hands and forearms in their dark sleeves, coming in from the bottom "
          "edge of the picture and holding her wrists, exactly where they are in <image1>. ")
_CLOSE = ("Keep the same close-up framing as <image1>: the camera stays this close, her head and shoulders fill "
          "the picture the same way, and the cloth she holds to her face stays. Do not zoom out. ")
_GLITCH = ("Keep the square and rectangular glitch blocks (the broken-picture squares of green, brown and white) "
           "floating over the left side of <image1> exactly where they are, in front of the new clothes. ")
KEEP_EXTRA = {
    "scene__natsuki_cg3": _HANDS, "scene__natsuki_cg3_exp1": _HANDS,
    "scene__natsuki_cg3_exp1_cake": _HANDS, "scene__natsuki_cg3_exp2_cake": _HANDS,
    "scene__yuri_cg3": _CLOSE, "scene__yuri_cg3_exp1": _CLOSE,
    "monika__explain__horrified": _GLITCH, "monika__relaxed__horrified": _GLITCH,
}


def prompt_look(girl, name=""):
    return (f"Change only the clothes of the young woman ({girl}) in <image1>: " + UNIFORM_WORDS +
            uniform_words(girl) + KEEP + KEEP_EXTRA.get(name, "") +
            "Do not copy the drawing style, face or pose of <image2>; take only the clothes from it.")


def prompt_scene(girl, name=""):
    return ("Change only the clothes of every person in <image1>: dress each one in the exact college uniform "
            "she wears in the illustration <image2>: the same blazer, collared shirt, neck ribbon, the knit "
            "sweater vest worn under the blazer whenever <image2> shows one, skirt, socks and shoes that <image2> "
            "shows, every layer included, with the same colors, cut, buttons and pleats, and worn the same way "
            "as in <image2>. " + uniform_words(girl) + "The uniform is real fabric photographed in real life, with "
            "natural folds, seams and stitching. Keep everything else in <image1> exactly the same: each person's face and facial "
            "expression, eyes, nose, mouth, skin, hair and hair accessories, pose, shoulders, arms, hands and "
            "every finger, legs, the room and every object in it, the camera angle and framing, the lighting, and "
            "the realistic photographic look. " + KEEP_EXTRA.get(name, "") + "Do not copy the drawing style of <image2>; take only the clothes "
            "from it.")


def items():
    out = []
    looks = json.load(open(os.path.join(INPUT, "ddlc_looks", "_index.json"), encoding="utf-8"))
    for lk in looks:
        girl_dir, rest = lk["file"].split("__", 1)
        fash = os.path.join(FASHION, girl_dir, rest)
        out.append({"name": lk["file"][:-4], "kind": "look", "girl": lk["girl"], "fashion": fash,
                    "ref": "ddlc_looks/" + REF_OVERRIDE.get(lk["file"], lk["file"]), "dest": os.path.join(UNIFORM, girl_dir, rest)})
    for f in sorted(os.listdir(os.path.join(FASHION, "scenes"))):
        if not f.endswith(".png"):
            continue
        ref = os.path.join(INPUT, "ddlc_scenes", f)
        out.append({"name": "scene__" + f[:-4], "kind": "scene", "girl": None,
                    "fashion": os.path.join(FASHION, "scenes", f),
                    "ref": "ddlc_scenes/" + f if os.path.exists(ref) else None,
                    "dest": os.path.join(UNIFORM, "scenes", f)})
    return out


def flatten(it):
    """The fashion look is see-through; LoadImage drops the alpha, so put it on white first."""
    os.makedirs(os.path.join(INPUT, SRC_SUB), exist_ok=True)
    dst = os.path.join(INPUT, SRC_SUB, it["name"] + ".png")
    im = Image.open(it["fashion"])
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg
    im.convert("RGB").save(dst, format="PNG")
    return SRC_SUB + "/" + it["name"] + ".png"


def job(it, src):
    look = it["kind"] == "look"
    w, h = (960, 960) if look else (1280, 720)
    j = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": S["unet"], "weight_dtype": "default"}},
        "2": {"class_type": "QwenImage21Cache", "inputs": {"model": ["1", 0], "device": "auto", "dtype": "default"}},
        "3": {"class_type": "CLIPLoader", "inputs": {"clip_name": S["clip"], "type": "qwen_image", "device": "default"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": S["vae"]}},
        "5": {"class_type": "LoadImage", "inputs": {"image": src}},
        "6": {"class_type": "LoadImage", "inputs": {"image": it["ref"]}},
        "7": {"class_type": "TextEncodeQwenImage21", "inputs": {
            "clip": ["3", 0], "vae": ["4", 0], "prompt": prompt_look(it["girl"], it["name"]) if look else prompt_scene(it["girl"], it["name"]),
            "negative_prompt": "", "resolution": 0, "images.image_1": ["5", 0], "images.image_2": ["6", 0]}},
        "8": {"class_type": "KSampler", "inputs": {
            "model": ["2", 0], "positive": ["7", 0], "negative": ["7", 1], "latent_image": ["7", 2],
            "seed": S["seed"], "steps": S["steps"], "cfg": S["cfg"], "sampler_name": S["sampler"],
            "scheduler": S["scheduler"], "denoise": 1.0}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["4", 0]}},
        "10": {"class_type": "ImageScale", "inputs": {"image": ["9", 0], "upscale_method": "lanczos",
                                                       "width": w, "height": h, "crop": "disabled"}},
    }
    last = ["10", 0]
    if look:
        j["11"] = {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": S["bg_model"]}}
        j["12"] = {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["11", 0], "image": ["10", 0]}}
        j["13"] = {"class_type": "InvertMask", "inputs": {"mask": ["12", 0]}}
        j["14"] = {"class_type": "JoinImageWithAlpha", "inputs": {"image": ["10", 0], "alpha": ["13", 0]}}
        j["15"] = {"class_type": "FreedomJawRepair", "inputs": {"images": ["14", 0]}}   # STEP 12's jaw check and repair
        last = ["15", 0]
    j["20"] = {"class_type": "SaveImage", "inputs": {"images": last, "filename_prefix": f"{OUT_SUB}/{it['name']}"}}
    return j


def post(path, data):
    req = urllib.request.Request(SERVER + path, data=json.dumps(data).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def get(path):
    return json.loads(urllib.request.urlopen(SERVER + path, timeout=60).read())


def deploy(it, picture):
    os.makedirs(os.path.dirname(it["dest"]), exist_ok=True)
    img = Image.open(picture)
    img.load()
    clean = Image.new(img.mode, img.size)
    clean.paste(img)
    tmp = it["dest"] + ".part"
    clean.save(tmp, format="PNG")          # no text chunks: plain PNG
    os.replace(tmp, it["dest"])            # the game sees the file only when it is whole


def run_one(it, log):
    if not it["ref"]:
        log(f"SKIP {it['name']}: no original drawing found in input/ddlc_scenes")
        return False
    src = flatten(it)
    t0 = time.time()
    pid = post("/prompt", {"prompt": job(it, src), "client_id": "ddlc_uniform"})["prompt_id"]
    while True:
        time.sleep(3)
        h = get("/history/" + pid)
        if pid in h:
            break
    st = h[pid].get("status", {})
    if st.get("status_str") != "success":
        log(f"FAILED {it['name']}: {json.dumps(st.get('messages', []))[:1500]}")
        return False
    imgs = [im for o in h[pid]["outputs"].values() for im in o.get("images", [])]
    im = imgs[0]
    path = os.path.join(REPO, "output", im["subfolder"], im["filename"])
    os.makedirs(PICS, exist_ok=True)
    kept = os.path.join(PICS, it["name"] + ".png")
    shutil.move(path, kept)
    deploy(it, kept)
    log(f"OK {it['name']} in {time.time() - t0:.0f} s -> {it['dest']}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--skip-done", action="store_true")
    ap.add_argument("--scenes-only", action="store_true")
    ap.add_argument("--looks-only", action="store_true")
    a = ap.parse_args()
    os.makedirs(LOGDIR, exist_ok=True)
    logf = open(os.path.join(LOGDIR, "batch_run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    todo = items()
    if a.only:
        want = set(a.only.split(","))
        todo = [i for i in todo if i["name"] in want]
    if a.scenes_only:
        todo = [i for i in todo if i["kind"] == "scene"]
    if a.looks_only:
        todo = [i for i in todo if i["kind"] == "look"]
    if a.skip_done:
        todo = [i for i in todo if not os.path.exists(i["dest"])]
    log(f"START {len(todo)} pictures, settings {json.dumps(S)}")
    ok = 0
    for it in todo:
        try:
            ok += bool(run_one(it, log))
        except Exception as e:  # keep going; the log names the failure
            log(f"ERROR {it['name']}: {type(e).__name__}: {e}")
    log(f"END {ok} of {len(todo)} made")


if __name__ == "__main__":
    sys.exit(main())
