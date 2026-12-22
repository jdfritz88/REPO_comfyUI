r"""DDLC story scenes batch (user, 2026-11-16, REPO_ddlc_chat Question 66): turns every version of the original game's
full-screen story scene pictures into a lifelike photo, with each girl in the same everyday clothes as her 153 photos,
keeping the room. 1280 x 720 PNG like the originals.

Same chain and settings as the lifelike batch (ddlc_lifelike_batch.py, read from STEP 12 of the saved
Freedom_SDXL_v05.json), with two differences: the instruction is 12b (start) + the girl's look box + 12ag (the story
scenes' instruction end), and there is no background removal (the scene keeps its room).

Starting pictures: input\ddlc_scenes\ (made by ddlc_scenes_inputs.py; _index.json lists them).
Finished pictures: logs\ddlc_lifelike_2026-11-16\scenes\ and a copy in F:\Chest\DDLC\assets\scenes\.
The demo's chats don't show these scene pictures, so nothing is placed in the game.
Run:  <comfy venv python> ddlc_scenes_batch.py [--only name1,name2] [--skip-done]
"""
import argparse
import json
import os
import shutil
import time
import uuid

import ddlc_lifelike_batch as b

INPUT = os.path.join(b.REPO, "input", "ddlc_scenes")
DEST = os.path.join(b.TOPIC, "scenes")
CHEST = os.path.join(b.CHEST_DIR, "scenes")
OUT_SUB = "ddlc_scenes"


def scene_end():
    with open(b.V05, encoding="utf-8") as f:
        w = json.load(f)
    r = b.step12(w)
    if "scene_end" in r:
        return r["scene_end"][0]
    raise SystemExit("v05 has no story scenes word box (its field 'Stage 1 instruction end' is missing)")


SCENE_END_1 = ("Copy picture 1 exactly as a real photograph: the same room and everything in it, the same camera "
    "angle, framing and composition; her same hairstyle with every lock of hair in the same place, the same bow and "
    "hair clips; the same head tilt and the same direction of her eyes; the same shoulders, arms, hands and every finger, "
    "the same legs and thighs, all in exactly the same position. Any other person in picture 1 stays exactly where they "
    "are, as a real person. Only the drawing style changes. Real skin, real hair, natural light.")
SCENE_CLOTHES_END = ("Remove the school uniform completely: no blazer, no school collar, no pleated skirt. Keep "
    "everything else in picture 1 exactly the same: her face and her facial expression, her eyes, eyebrows and mouth, "
    "her hair and every lock of hair, her bow and hair clips, her head tilt, her shoulders, arms, hands and every "
    "finger, her legs, any other person, the room and everything in it, the light and the framing. Her body keeps "
    "exactly the same size, shape and outline: the new clothes fill the whole area of the old clothes, with no "
    "background showing where her clothes were. Real photograph.")
FACE_STAGE = ("transform the image to realistic photograph. Picture 1 is a close-up photo of a real woman's face; "
    "her face in it is blank. Picture 2 is the drawing of the same face. Paint her face into the blank area as a real "
    "photograph with exactly the facial expression of picture 2: "
    "{face}. The same eyes open or closed as in picture 2, the same direction of her eyes, the same eyebrows, the same "
    "mouth shape, open or closed, with the same teeth showing. Keep her skin tone, hair, hair clips, head angle, "
    "lighting and everything else from picture 1. Real photograph, real skin.")
EAR_STAGE = ("transform the image to realistic photograph. Picture 1 is a close-up photo of the side of a real "
    "woman's head; the area to paint is blank. Picture 2 is the drawing of the same place. Paint the blank area as a "
    "real photograph exactly as picture 2 shows it: her long dark purple hair is tucked behind her ear, so her whole "
    "ear shows - a real human ear with real skin, its shape and size as in picture 2. Keep everything else from "
    "picture 1.")
REF_WORDS = ("The woman in picture 1 is the same woman as in picture 2: give her the face, skin, hair color and "
    "clothes of the woman in picture 2, but keep her pose, her facial expression and the direction of her eyes from "
    "picture 1.")


def scene_clothes_end():
    with open(b.V05, encoding="utf-8") as f:
        w = json.load(f)
    r = b.step12(w)
    if "scene_clothes_end" in r:
        return r["scene_clothes_end"][0]
    raise SystemExit("v05 has no story scenes word box (its field 'Stage 2 ending' is missing)")


def make_refs():
    """her relaxed-happy photo from the 153, on white, as picture 2 of stage 2 (variant ref)"""
    from PIL import Image
    for g in ("monika", "sayori", "natsuki", "yuri"):
        im = Image.open(os.path.join(b.TOPIC, "pictures", g + "__relaxed__happy.png")).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        bg.convert("RGB").save(os.path.join(INPUT, "_ref_%s.png" % g))


def instruction(s, end, scene):
    """stage 1: start + her look + the scene ending + this scene's pose + her expression"""
    return (s["start"] + s["sep1"] + s["girls"][scene["girl"]] + s["sep2"] + end + " " + scene["pose_words"] + " "
            + s["expression"].replace("{face}", scene["face_words"]))


def instruction2(s, clothes_end, scene, ref=False):
    """stage 2: her clothes + the scene clothes ending + pose and expression again (so the clothes pass keeps them)"""
    t = s["clothes"][scene["girl"]] + " " + clothes_end
    if ref:
        t += " " + REF_WORDS
    return (t + " " + scene["pose_words"] + " " + s["expression"].replace("{face}", scene["face_words"]))


CLOTHES_MODEL, CLOTHES_GROW, FACE_CONTEXT = "segformer_b2_clothes", 16, 2.2
# the scene path's settings: the words and numbers chosen by the scene test (--test-words), or - for the real run -
# read from the story scenes' own boxes in STEP 12 of the saved v05 (scene_settings)
SC = {"face_stage": FACE_STAGE, "seg_model": CLOTHES_MODEL, "grow": CLOTHES_GROW, "legs_too": True, "keep_hff": True,
      "context": FACE_CONTEXT, "face_size": 1024, "face_grow": 12, "feather": 12, "sigma2": 1.0, "face_seed": None,
      "face_steps": None, "face_cfg": None, "face_sampler": None, "face_scheduler": None, "out": (1280, 720),
      "out_method": "lanczos", "ear_stage": None, "ear_context": 3.0, "ear_size": 1024, "ear_grow": 8,
      "ear_feather": 8}


def scene_settings():
    """reads the story scenes' boxes (roles scene_*) of the SAVED v05 into SC, so corrections made there are used"""
    with open(b.V05, encoding="utf-8") as f:
        w = json.load(f)
    r = b.step12(w)
    cm, fc, fs, so = r["scene_clothes_mask"], r["scene_face_crop"], r["scene_face_sampler"], r["scene_scale_out"]
    SC.update({"face_stage": r["scene_face_stage"][0], "seg_model": cm[0], "grow": int(cm[1]), "legs_too": bool(cm[2]),
               "keep_hff": bool(cm[3]), "context": float(fc[1]), "face_size": int(fc[2]), "face_grow": int(fc[3]),
               "feather": int(r["scene_face_paste"][0]), "sigma2": float(r["scene_first_sigma2"][0]),
               "face_seed": int(fs[0]), "face_steps": int(fs[2]), "face_cfg": float(fs[3]), "face_sampler": fs[4],
               "face_scheduler": fs[5], "out": (int(so[1]), int(so[2])), "out_method": so[0]})
    if "scene_ear_stage" in r:              # stage 4 (an extra place on its own), added 2026-11-17
        ec = r["scene_ear_crop"]
        SC.update({"ear_stage": r["scene_ear_stage"][0], "ear_context": float(ec[1]), "ear_size": int(ec[2]),
                   "ear_grow": int(ec[3]), "ear_feather": int(r["scene_ear_paste"][0])})
REF_PHOTO = "ddlc_scenes/_ref_{girl}.png"      # her relaxed-happy photo from the 153 (on white), for "ref"


def job(s, end, clothes_end, scene, variant="plain", stage1=False, sigma2=1.0):
    """variant: plain = the looks' two stages (outline as picture 2 in stage 1); noline = no outline;
    ref = plain + her own photo from the 153 as picture 2 of stage 2 (same face, hair and clothes)"""
    j = b.job(s, {"file": scene["file"], "girl": scene["girl"], "face": scene["face_words"]})
    j["7"]["inputs"]["image"] = "ddlc_scenes/" + scene["file"]
    j["9"]["inputs"]["prompt"] = instruction(s, end, scene)
    j["10"]["inputs"].pop("image2", None)                    # the don't-want text gets the drawing only
    if variant == "noline":
        j["9"]["inputs"].pop("image2", None)
        for k in ("51", "52", "53"):
            del j[k]
    j["61"]["inputs"]["prompt"] = instruction2(s, clothes_end, scene, variant == "ref")
    if variant == "ref":
        j["70"] = {"class_type": "LoadImage", "inputs": {"image": REF_PHOTO.format(girl=scene["girl"].lower())}}
        j["71"] = {"class_type": "FluxKontextImageScale", "inputs": {"image": ["70", 0]}}
        j["61"]["inputs"]["image2"] = ["71", 0]
    if sigma2 < 1.0:          # stage 2 starts from stage 1's photo (like stage 1 starts from the drawing), so the
        k = j["66"]["inputs"]  # framing and pose of stage 1 stay
        j["80"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": k["seed"]}}
        j["81"] = {"class_type": "CFGGuider", "inputs": {"model": k["model"], "positive": k["positive"],
                                                          "negative": k["negative"], "cfg": k["cfg"]}}
        j["82"] = {"class_type": "KSamplerSelect", "inputs": {"sampler_name": k["sampler_name"]}}
        j["83"] = {"class_type": "BasicScheduler", "inputs": {"model": k["model"], "scheduler": k["scheduler"],
                                                               "steps": k["steps"], "denoise": 1.0}}
        j["84"] = {"class_type": "SetFirstSigma", "inputs": {"sigmas": ["83", 0], "sigma": sigma2}}
        j["66"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["80", 0], "guider": ["81", 0],
                                                                      "sampler": ["82", 0], "sigmas": ["84", 0],
                                                                      "latent_image": ["65", 0]}}
    if variant == "mask":      # stage 2 generates the whole scene again (no stencil since 2026-12-03, Fashion Nude
                               # Rulebook rule C1): FreedomClothesMask answers with the whole picture, so the two
                               # ComfyUI boxes after it pass the whole generated scene on; the words ask the editor
                               # to change only her clothes
        j["90"] = {"class_type": "FreedomClothesMask", "inputs": {"image": ["60", 0], "model": SC["seg_model"],
                                                                   "grow": SC["grow"], "legs_too": SC["legs_too"],
                                                                   "keep_hands_face_hair": SC["keep_hff"],
                                                                   "also_repaint": scene.get("also_repaint", "")}}
        if scene.get("keep"):   # the scene's keep picture is still wired in; the box does not read it
            j["93"] = {"class_type": "LoadImageMask", "inputs": {"image": "ddlc_scenes/" + scene["keep"],
                                                                  "channel": "red"}}
            j["90"]["inputs"]["keep"] = ["93", 0]
        j["91"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["65", 0], "mask": ["90", 0]}}
        j["66"]["inputs"]["latent_image"] = ["91", 0]
        j["92"] = {"class_type": "ImageCompositeMasked", "inputs": {"destination": ["60", 0], "source": ["67", 0],
                                                                     "x": 0, "y": 0, "resize_source": False,
                                                                     "mask": ["90", 0]}}
        j["16"]["inputs"]["image"] = ["92", 0]
        # stage 2 uses the stage 1 LoRAs too (Anything to Real Characters + Lightning): with Lightning alone the
        # masked repaint left flat grey patches where her jacket shows between strands of hair (Yuri scene 2, test
        # s2_lora1 against s2_grow4 and mask, 2026-11-17)
        j["66"]["inputs"]["model"] = ["4", 0]
    if variant == "mask" and scene.get("face_stage", True):   # stage 3: her expression from the drawing
        j["100"] = {"class_type": "FreedomFaceCrop", "inputs": {"photo": ["92", 0], "drawing": ["8", 0],
                                                                 "model": SC["seg_model"], "context": SC["context"],
                                                                 "size": SC["face_size"], "grow": SC["face_grow"],
                                                                 "blank_style": "skin around the face"}}
        if scene.get("face_extra"):          # also repaint this place with her face (e.g. Yuri's ear)
            j["98"] = {"class_type": "LoadImageMask", "inputs": {"image": "ddlc_scenes/" + scene["face_extra"],
                                                                  "channel": "red"}}
            j["100"]["inputs"]["add_mask"] = ["98", 0]
        b._encode(j, s, ("103", "104", "105", "106"), ["100", 4],
                  SC["face_stage"].replace("{face}", scene["face_words"]), ["100", 1])
        j["104"]["inputs"].pop("image2", None)
        j["107"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["100", 0], "vae": ["6", 0]}}
        j["108"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["107", 0], "mask": ["100", 2]}}
        j["109"] = {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["105", 0],
                                                          "negative": ["106", 0], "latent_image": ["108", 0],
                                                          "seed": int(os.environ.get("FPC_FACE_SEED") or
                                                                      scene.get("face_seed") or SC["face_seed"] or
                                                                      s["seed"]),
                                                          "steps": SC["face_steps"] or s["steps"],
                                                          "cfg": SC["face_cfg"] or s["cfg"],
                                                          "sampler_name": SC["face_sampler"] or s["sampler"],
                                                          "scheduler": SC["face_scheduler"] or s["scheduler"],
                                                          "denoise": 1.0}}
        j["110"] = {"class_type": "VAEDecode", "inputs": {"samples": ["109", 0], "vae": ["6", 0]}}
        if scene.get("face_blank"):          # the drawing's face is blank (Natsuki cg1b): her face becomes blank skin,
            j["100"]["inputs"]["blank_style"] = "her face blurred"
            for k in ("103", "104", "105", "106", "107", "108", "109", "110"):  # nothing is painted
                del j[k]
        j["111"] = {"class_type": "FreedomFacePaste", "inputs": {"photo": ["92", 0],
                                                                  "new_face": ["100", 4] if scene.get("face_blank")
                                                                  else ["110", 0],
                                                                  "face_mask": ["100", 2], "crop": ["100", 3],
                                                                  "feather": SC["feather"]}}
        j["16"]["inputs"]["image"] = ["111", 0]
        if scene.get("face_extra"):          # stage 4: the extra place on its own (Yuri's ear), from the drawing
            j["120"] = {"class_type": "FreedomFaceCrop", "inputs": {"photo": ["111", 0], "drawing": ["8", 0],
                                                                     "model": SC["seg_model"],
                                                                     "context": SC["ear_context"],
                                                                     "size": SC["ear_size"], "grow": SC["ear_grow"],
                                                                     "blank_style": "skin around the face",
                                                                     "add_mask": ["98", 0],
                                                                     "find": "only the add_mask area"}}
            b._encode(j, s, ("123", "124", "125", "126"), ["120", 4], SC["ear_stage"] or EAR_STAGE, ["120", 1])
            j["124"]["inputs"].pop("image2", None)
            j["127"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["120", 0], "vae": ["6", 0]}}
            j["128"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["127", 0], "mask": ["120", 2]}}
            j["129"] = dict(j["109"], inputs=dict(j["109"]["inputs"], positive=["125", 0], negative=["126", 0],
                                                  latent_image=["128", 0]))
            j["130"] = {"class_type": "VAEDecode", "inputs": {"samples": ["129", 0], "vae": ["6", 0]}}
            j["131"] = {"class_type": "FreedomFacePaste", "inputs": {"photo": ["111", 0], "new_face": ["130", 0],
                                                                      "face_mask": ["120", 2], "crop": ["120", 3],
                                                                      "feather": SC["ear_feather"]}}
            j["16"]["inputs"]["image"] = ["131", 0]
    j["16"]["inputs"]["width"], j["16"]["inputs"]["height"] = SC["out"]
    j["16"]["inputs"]["upscale_method"] = SC["out_method"]
    for k in ("18", "19", "20"):                             # no background removal: the scene keeps its room
        del j[k]
    if variant == "noline":
        del j["17"]
    j["21"]["inputs"]["images"] = ["16", 0]
    j["21"]["inputs"]["filename_prefix"] = f"{OUT_SUB}/{scene['name']}"
    if stage1 and "92" in j:                                 # tests: also keep stage 2's photo
        j["23"] = {"class_type": "SaveImage", "inputs": {"images": ["92", 0],
                                                         "filename_prefix": f"{OUT_SUB}/{scene['name']}_stage2"}}
    if stage1:                                               # tests: also keep stage 1's photo
        j["22"] = {"class_type": "SaveImage", "inputs": {"images": ["15", 0],
                                                         "filename_prefix": f"{OUT_SUB}/{scene['name']}_stage1"}}
    return j


def run_one(s, end, clothes_end, scene, log, variant="plain", stage1=False, sigma2=1.0):
    t0 = time.time()
    pid = b.post("/prompt", {"prompt": job(s, end, clothes_end, scene, variant, stage1, sigma2), "client_id": str(uuid.uuid4())})["prompt_id"]
    while True:
        time.sleep(3)
        h = b.get("/history/" + pid)
        if pid in h:
            break
        if time.time() - t0 > 3600:
            raise RuntimeError("no result after an hour")
    entry = h[pid]
    if entry.get("status", {}).get("status_str") != "success":
        msgs = [m for m in entry["status"].get("messages", []) if m[0] == "execution_error"]
        raise RuntimeError(json.dumps(msgs)[:2000])
    img = entry["outputs"]["21"]["images"][0]
    src = os.path.join(b.REPO, "output", img.get("subfolder", ""), img["filename"])
    log(f"{scene['file']}: done in {time.time() - t0:.0f} s")
    if stage1:
        i1 = entry["outputs"]["22"]["images"][0]
        extra = [os.path.join(b.REPO, "output", i1.get("subfolder", ""), i1["filename"])]
        if "23" in entry["outputs"]:
            i2 = entry["outputs"]["23"]["images"][0]
            extra.append(os.path.join(b.REPO, "output", i2.get("subfolder", ""), i2["filename"]))
        return src, extra
    return src


def _move(src, dst):
    """ComfyUI may still hold a just-saved file for a moment (WinError 32 seen 2026-11-16): try again for 30 s"""
    for _ in range(30):
        try:
            shutil.move(src, dst)
            return
        except PermissionError:
            time.sleep(1)
    shutil.move(src, dst)


def main():
    from PIL import Image
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--skip-done", action="store_true")
    ap.add_argument("--variant", default="plain", choices=("plain", "noline", "ref", "mask"))
    ap.add_argument("--dest", default=DEST, help="test pictures go elsewhere and are not copied to F:/Chest")
    ap.add_argument("--sigma2", type=float, default=1.0, help="stage 2's first sigma; 1.0 = full noise")
    ap.add_argument("--test-words", action="store_true", help="use the words in this file, not v05's boxes")
    a = ap.parse_args()
    s = b.settings()
    end, clothes_end = (SCENE_END_1, SCENE_CLOTHES_END) if a.test_words else (scene_end(), scene_clothes_end())
    if not a.test_words:
        scene_settings()
        a.variant = "mask"                       # the real run: the chosen set-up (three stages)
        a.sigma2 = SC["sigma2"]
    if a.variant == "ref":
        make_refs()
    with open(os.path.join(INPUT, "_index.json"), encoding="utf-8") as f:
        scenes = json.load(f)
    if a.only:
        want = set(a.only.split(","))
        scenes = [x for x in scenes if x["name"] in want]
    deploy = os.path.normcase(a.dest) == os.path.normcase(DEST)
    os.makedirs(a.dest, exist_ok=True)
    os.makedirs(CHEST, exist_ok=True)
    logf = open(os.path.join(b.TOPIC, "scenes_run.log"), "a", encoding="utf-8")

    def log(msg):
        line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    done = 0
    for scene in scenes:
        final = os.path.join(a.dest, scene["file"])
        if a.skip_done and os.path.isfile(final):
            continue
        try:
            src = run_one(s, end, clothes_end, scene, log, a.variant, not deploy, a.sigma2)
            if not deploy:
                src, extra = src
                for k, x in enumerate(extra):
                    _move(x, os.path.join(a.dest, scene["name"] + "_stage%d.png" % (k + 1)))
            for _ in range(30):                  # ComfyUI may still hold the file for a moment
                try:
                    with Image.open(src) as im:  # plain RGBA PNG like the game's own scene pictures
                        im.convert("RGBA").save(final, format="PNG")
                    os.remove(src)
                    break
                except PermissionError:
                    time.sleep(1)
            else:
                raise RuntimeError("could not move " + src)   # (script pictures leave output\ right after the run)
            if deploy:
                shutil.copyfile(final, os.path.join(CHEST, scene["file"]))
            done += 1
        except Exception as e:  # noqa: BLE001 - log it and go on with the next scene
            log(f"{scene['file']}: FAILED {e}")
    log(f"scenes finished: {done} made")
    logf.close()


if __name__ == "__main__":
    main()
