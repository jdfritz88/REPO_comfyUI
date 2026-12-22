"""DDLC lifelike batch: turns each of the demo's 153 character looks into a lifelike photo in modern everyday
adult clothes, with a see-through background, 960x960 RGBA PNG like the game's own pictures.

User, 2026-11-16 (REPO_ddlc_chat Question 65 = 2): all 153 looks, shown in the game instead of the drawings;
copies of every new picture in F:\\Chest\\DDLC\\assets; same PNG format; lifelike; build it as workflow
Freedom_SDXL_v05 (made from v04) so the setup can be corrected later; Claude picks and downloads a LoRA.

The chain (every setting from its maker):
- Qwen-Image-Edit 2511 (GGUF Q4_K_M, ComfyUI-GGUF), ComfyUI's own blueprint "Image Edit (Qwen 2511)":
  ModelSamplingAuraFlow 3.1, CFGNorm 1, FluxKontextImageScale, TextEncodeQwenImageEditPlus,
  FluxKontextMultiReferenceLatentMethod index_timestep_zero, KSampler 40 steps, CFG 4.0 (the "Qwen" column of
  the blueprint's table), euler, simple, denoise 1.
- LoRA Anything2Real 2601 A (lrzjason, Hugging Face, sha256 d4cbbabf...), strength 1.0 (maker: "1-0.75"),
  prompt "change the picture 1 to realistic photograph, [description of your image]" (maker's template).
- Background: ComfyUI's own blueprint "Remove Background (BiRefNet)": RemoveBackground -> InvertMask ->
  JoinImageWithAlpha, model Comfy-Org birefnet.safetensors (sha256 9ab37426...).
- Then scaled back to 960x960 (the game's size).

Input pictures: REPO_comfyUI\\input\\ddlc_looks\\ (made from the game's pieces; _index.json lists them).
Settings: read from STEP 12 of the saved Freedom_SDXL_v05.json (see settings()).
Run:  <comfy venv python> ddlc_lifelike_batch.py [--only name1,name2] [--limit N] [--skip-done]

Per-look extras in input\\ddlc_looks\\_index.json (optional): "face_words" replaces the face word in the expression
line, and "extra" is added to the end of the instruction. Used by Monika's two glitch looks (horrified = the original
game's glitch picture g1.png), whose starting picture is g1.png alone: the demo stacks g1.png, a whole glitched
Monika, on top of her normal body, and that stack came out as two women (user, 2026-11-16: "create the images but
with the glitch").
"""
import argparse
import json
import os
import shutil
import sys
import time
import urllib.request
import uuid

REPO = r"F:\Apps\freedom_system\REPO_comfyUI"
INPUT = os.path.join(REPO, "input", "ddlc_looks")
OUT_SUB = "ddlc_lifelike"                     # ComfyUI writes into output\ddlc_lifelike\ first
TOPIC = os.path.join(REPO, "logs", "ddlc_lifelike_2026-11-16")
SERVER = "http://127.0.0.1:8188"
V05 = os.path.join(REPO, "user", "default", "workflows", "Freedom_SDXL_v05.json")
BYPASSED = 4   # ComfyUI's node mode for "bypass" (Ctrl+B)


def _stack(vals):
    """the ticked rows of a FreedomLoraStack box: [(lora, strength), ...] in row order."""
    return [(vals[i * 3 + 1], float(vals[i * 3 + 2])) for i in range(4)
            if vals[i * 3] and str(vals[i * 3 + 1] or "").strip()]


def step12(w):
    """STEP 12 of a saved workflow as {role: that box's settings, in order}. A word box holds several text fields
    (properties.freedom_ddlc_roles, in field order); each of its fields is given here under its own role as a
    one-item list, so  step12(w)["prompt_end"][0]  is that field's words."""
    out = {}
    for n in w["nodes"]:
        p = n.get("properties")
        if not isinstance(p, dict):
            continue
        if p.get("freedom_ddlc_role"):
            out[p["freedom_ddlc_role"]] = n.get("widgets_values")
        if isinstance(p.get("freedom_ddlc_roles"), list):
            out.update((role, [text]) for role, text in zip(p["freedom_ddlc_roles"], n.get("widgets_values") or []))
    return out


def settings():
    """Reads STEP 12 of the SAVED Freedom_SDXL_v05.json, box by box (step12 above), so the user's corrections in the
    workflow are what the batch uses.

    Since 2026-11-16 (exact match, logs\\picture_conversion_2026-11-16\\RECORD.md) STEP 12 has two stages:
    stage 1 makes the person (drawing + its outer outline, start from the drawing at first_sigma), stage 2 changes
    only the clothes on stage 1's photo."""
    w = json.load(open(V05, encoding="utf-8"))
    v = step12(w).__getitem__
    girls = ("Monika", "Sayori", "Natsuki", "Yuri")
    k2 = v("sampler2")
    return {
        "unet": v("unet")[0], "clip": v("clip")[0], "clip_type": v("clip")[1], "vae": v("vae")[0],
        "loras": _stack(v("lora_stack")), "loras2": _stack(v("lora_stack2")),
        "shift": float(v("shift")[0]), "cfgnorm": float(v("cfgnorm")[0]), "ref": v("ref_pos")[0],
        "shift2": float(v("shift2")[0]), "cfgnorm2": float(v("cfgnorm2")[0]),
        "outline_thickness": int(v("outline")[0]),
        "seed": int(v("noise")[0]), "steps": int(v("scheduler")[1]), "scheduler": v("scheduler")[0],
        "cfg": float(v("guider")[0]), "sampler": v("sampler_select")[0], "first_sigma": float(v("first_sigma")[0]),
        "seed2": int(k2[0]), "steps2": int(k2[2]), "cfg2": float(k2[3]), "sampler2": k2[4], "scheduler2": k2[5],
        "denoise2": float(k2[6]),
        "size": (int(v("scale_out")[1]), int(v("scale_out")[2])), "scale_method": v("scale_out")[0],
        "bg_model": v("bg_model")[0], "neg": v("enc_neg")[0],
        "start": v("prompt_start")[0], "end": v("prompt_end")[0], "expression": v("expression")[0],
        # the joins: a space after the instruction start, ". " after her look - the same two the word boxes use
        # for a try on the page (custom_nodes/freedom_picture_conversion/__init__.py, AFTER_START and AFTER_LOOK)
        "sep1": " ", "sep2": ". ",
        "girls": {g: v("girl_" + g)[0] for g in girls},
        "clothes": {g: v("clothes_" + g)[0] for g in girls}, "clothes_end": v("clothes_end")[0],
    }


def instruction(s, girl, face, extra=""):
    """stage 1's words: start + her look + end + her expression (face word in place of {face}) + extra words"""
    text = (s["start"] + s["sep1"] + s["girls"][girl] + s["sep2"] + s["end"] + " "
            + s["expression"].replace("{face}", face))
    return text + (" " + extra if extra else "")


def instruction2(s, girl, extra=""):
    """stage 2's words: her clothes sentence + the clothes ending + the look's extra words (so that, for example,
    Monika's glitch survives the clothes pass - without them stage 2 cleaned the glitch away, 2026-11-16)"""
    return s["clothes"][girl] + " " + s["clothes_end"] + (" " + extra if extra else "")


def _model(j, s, loras, tag):
    """the editor with these LoRAs -> shift -> CFG norm; returns the CFG norm box's id."""
    model = ["1", 0]
    for i, (lora, strength) in enumerate(loras):
        j[f"L{tag}{i}"] = {"class_type": "LoraLoaderModelOnly",
                           "inputs": {"model": model, "lora_name": lora, "strength_model": strength}}
        model = [f"L{tag}{i}", 0]
    k = "2" if tag else ""                      # stage 2 has its own shift and CFG norm boxes
    j[f"3{tag}"] = {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": model, "shift": s["shift" + k]}}
    j[f"4{tag}"] = {"class_type": "CFGNorm", "inputs": {"model": [f"3{tag}", 0], "strength": s["cfgnorm" + k]}}
    return f"4{tag}"


def _encode(j, s, ids, image1, prompt, image2=None):
    """the instruction and the empty don't-want text, each with the reference method (ComfyUI's Qwen 2511 blueprint)"""
    pos, neg, rpos, rneg = ids
    for nid, text in ((pos, prompt), (neg, s["neg"])):
        inp = {"clip": ["5", 0], "vae": ["6", 0], "image1": image1, "prompt": text}
        if image2:
            inp["image2"] = image2
        j[nid] = {"class_type": "TextEncodeQwenImageEditPlus", "inputs": inp}
    j[rpos] = {"class_type": "FluxKontextMultiReferenceLatentMethod",
               "inputs": {"conditioning": [pos, 0], "reference_latents_method": s["ref"]}}
    j[rneg] = {"class_type": "FluxKontextMultiReferenceLatentMethod",
               "inputs": {"conditioning": [neg, 0], "reference_latents_method": s["ref"]}}


def job(s, look):
    """The API job for one look, the same chain as STEP 12 (node ids are strings, links [id, output])."""
    name = look["file"][:-4]
    face = look.get("face_words") or look["face"]
    j = {"1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": s["unet"]}},
         "5": {"class_type": "CLIPLoader", "inputs": {"clip_name": s["clip"], "type": s["clip_type"], "device": "default"}},
         "6": {"class_type": "VAELoader", "inputs": {"vae_name": s["vae"]}},
         "7": {"class_type": "LoadImage", "inputs": {"image": "ddlc_looks/" + look["file"]}},
         "8": {"class_type": "FluxKontextImageScale", "inputs": {"image": ["7", 0]}},
         # picture 2: the figure's outer outline (BiRefNet's mask of the drawing)
         "17": {"class_type": "LoadBackgroundRemovalModel", "inputs": {"bg_removal_name": s["bg_model"]}},
         "51": {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["17", 0], "image": ["8", 0]}},
         "52": {"class_type": "FreedomOutlineFromMask", "inputs": {"mask": ["51", 0], "thickness": s["outline_thickness"]}},
         "53": {"class_type": "FluxKontextImageScale", "inputs": {"image": ["52", 0]}}}
    m1 = _model(j, s, s["loras"], "")
    m2 = _model(j, s, s["loras2"], "b")
    # stage 1: the person - start from the drawing with first_sigma of noise
    _encode(j, s, ("9", "10", "11", "12"), ["8", 0], instruction(s, look["girl"], face, look.get("extra", "")), ["53", 0])
    j.update({
        "13": {"class_type": "VAEEncode", "inputs": {"pixels": ["8", 0], "vae": ["6", 0]}},
        "40": {"class_type": "RandomNoise", "inputs": {"noise_seed": s["seed"]}},
        "41": {"class_type": "CFGGuider", "inputs": {"model": [m1, 0], "positive": ["11", 0], "negative": ["12", 0],
                                                      "cfg": s["cfg"]}},
        "42": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": s["sampler"]}},
        "43": {"class_type": "BasicScheduler", "inputs": {"model": [m1, 0], "scheduler": s["scheduler"],
                                                           "steps": s["steps"], "denoise": 1.0}},
        "44": {"class_type": "SetFirstSigma", "inputs": {"sigmas": ["43", 0], "sigma": s["first_sigma"]}},
        "14": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["40", 0], "guider": ["41", 0],
                                                                  "sampler": ["42", 0], "sigmas": ["44", 0],
                                                                  "latent_image": ["13", 0]}},
        "15": {"class_type": "VAEDecode", "inputs": {"samples": ["14", 0], "vae": ["6", 0]}},
        # stage 2: only the clothes, on stage 1's photo
        "60": {"class_type": "FluxKontextImageScale", "inputs": {"image": ["15", 0]}},
        "65": {"class_type": "VAEEncode", "inputs": {"pixels": ["60", 0], "vae": ["6", 0]}},
    })
    _encode(j, s, ("61", "62", "63", "64"), ["60", 0], instruction2(s, look["girl"], look.get("extra", "")))
    j.update({
        "66": {"class_type": "KSampler", "inputs": {"model": [m2, 0], "positive": ["63", 0], "negative": ["64", 0],
                                                    "latent_image": ["65", 0], "seed": s["seed2"], "steps": s["steps2"],
                                                    "cfg": s["cfg2"], "sampler_name": s["sampler2"],
                                                    "scheduler": s["scheduler2"], "denoise": s["denoise2"]}},
        "67": {"class_type": "VAEDecode", "inputs": {"samples": ["66", 0], "vae": ["6", 0]}},
        "16": {"class_type": "ImageScale", "inputs": {"image": ["67", 0], "upscale_method": s["scale_method"],
                                                      "width": s["size"][0], "height": s["size"][1], "crop": "disabled"}},
        "18": {"class_type": "RemoveBackground", "inputs": {"bg_removal_model": ["17", 0], "image": ["16", 0]}},
        "19": {"class_type": "InvertMask", "inputs": {"mask": ["18", 0]}},
        "20": {"class_type": "JoinImageWithAlpha", "inputs": {"image": ["16", 0], "alpha": ["19", 0]}},
        "22": {"class_type": "FreedomJawRepair", "inputs": {"images": ["20", 0]}},       # as in v05's look path
        "21": {"class_type": "SaveImage", "inputs": {"images": ["22", 0], "filename_prefix": f"{OUT_SUB}/{name}"}},
    })
    return j


GAME_DIR = os.path.join("F:" + os.sep, "Apps", "freedom_system", "app_cabinet", "Doki Doki AI Club", "game", "ddae_lifelike")
CHEST_DIR = os.path.join("F:" + os.sep, "Chest", "DDLC", "assets")


def deploy(look, picture):
    """Puts a finished photo where it is used (user, 2026-11-16): in the game, shown instead of the drawing
    (game/ddae_lifelike, read by game/ddae_lifelike.rpy), and a copy in F:/Chest/DDLC/assets. Saved as a
    plain 960x960 RGBA PNG like the game's own pictures (ComfyUI's job text left out)."""
    from PIL import Image
    rel = "%s/%s__%s.png" % (look["girl"].lower(), (look["pose"] or "full").replace(" ", "-"), look["face"].replace(" ", "-"))
    img = Image.open(picture).convert("RGBA")
    for root in (GAME_DIR, CHEST_DIR):
        dest = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        img.save(dest, format="PNG")
    index_path = os.path.join(GAME_DIR, "_index.json")
    try:
        index = json.load(open(index_path, encoding="utf-8"))
    except (OSError, ValueError):
        index = []
    index = [e for e in index if e["photo"] != rel]
    index.append({"photo": rel, "girl": look["girl"], "pose": look["pose"], "face": look["face"],
                  "pieces": look["pieces"]})
    tmp = index_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(sorted(index, key=lambda e: e["photo"]), f, indent=1)
    os.replace(tmp, index_path)
    return rel


def post(path, data):
    req = urllib.request.Request(SERVER + path, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def get(path):
    return json.loads(urllib.request.urlopen(SERVER + path, timeout=60).read())


def run_one(s, look, log):
    t0 = time.time()
    pid = post("/prompt", {"prompt": job(s, look), "client_id": str(uuid.uuid4())})["prompt_id"]
    while True:
        time.sleep(3)
        h = get("/history/" + pid)
        if pid in h:
            break
        if time.time() - t0 > 3600:
            raise RuntimeError("no result after an hour")
    entry = h[pid]
    status = entry.get("status", {})
    if status.get("status_str") != "success":
        msgs = [m for m in status.get("messages", []) if m[0] == "execution_error"]
        raise RuntimeError(json.dumps(msgs)[:2000])
    img = entry["outputs"]["21"]["images"][0]
    src = os.path.join(REPO, "output", img.get("subfolder", ""), img["filename"])
    log(f"{look['file']}: done in {time.time() - t0:.0f} s -> {src}")
    return src


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--skip-done", action="store_true")
    ap.add_argument("--no-deploy", action="store_true", help="test pictures: don't put them in the game or F:/Chest")
    ap.add_argument("--dest", default=os.path.join(TOPIC, "pictures"))
    a = ap.parse_args()
    s = settings()
    looks = json.load(open(os.path.join(INPUT, "_index.json"), encoding="utf-8"))
    if a.only:
        want = set(a.only.split(","))
        looks = [l for l in looks if l["file"][:-4] in want]
    os.makedirs(a.dest, exist_ok=True)
    logf = open(os.path.join(TOPIC, "batch_run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    done = 0
    for look in looks:
        final = os.path.join(a.dest, look["file"])
        if a.skip_done and os.path.isfile(final):
            continue
        try:
            src = run_one(s, look, log)
            shutil.move(src, final)   # repo rule: script pictures leave output\ right after the run
            if not a.no_deploy:
                log(f"{look['file']}: in the game and in F:/Chest as {deploy(look, final)}")
        except Exception as e:
            log(f"{look['file']}: FAILED {e}")
            continue
        done += 1
        if a.limit and done >= a.limit:
            break
    log(f"batch finished: {done} made")


if __name__ == "__main__":
    main()
