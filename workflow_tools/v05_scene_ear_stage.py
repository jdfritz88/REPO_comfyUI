r"""Adds the story scenes' stage 4 (an extra place on its own, e.g. Yuri scene 1's ear) to row 2 of STEP 12 in the
saved Freedom_SDXL_v05.json, IN PLACE (2026-11-17). The batch (ddlc_scenes_batch.py) runs this stage for every
scene that has an extra place in its scene list (input\ddlc_scenes\_index.json "face_extra"); it reads the words
from scene_ear_stage. On the page the stage is muted (the try scene, Natsuki's, has no extra place): the boxes show
how it is built. Its picture to try is input\ddlc_scene_try_faceextra.png (Yuri scene 1's ear box).
Then v05_picture_conversion_layout.py lays STEP 12 out again.
"""
import json
import os
import shutil
import sys

V05 = os.path.join(r"F:\Apps\freedom_system\REPO_comfyUI\user\default\workflows", "Freedom_SDXL_v05.json")
INPUT = r"F:\Apps\freedom_system\REPO_comfyUI\input"
FRAME, BODY = "#2a363b", "#3d3550"
sys.path.insert(0, os.path.dirname(__file__))
import ddlc_scenes_batch as sb  # noqa: E402


def main():
    w = json.load(open(V05, encoding="utf-8"))
    roles = {n["properties"]["freedom_ddlc_role"]: n for n in w["nodes"]
             if isinstance(n.get("properties"), dict) and n["properties"].get("freedom_ddlc_role")}
    if "scene_ear_crop" in roles:
        sys.exit("v05 already has stage 4 - not run again.")
    shutil.copyfile(os.path.join(INPUT, "ddlc_scenes", "_faceextra_yuri_cg1.png"),
                    os.path.join(INPUT, "ddlc_scene_try_faceextra.png"))
    order = [max(n.get("order", 0) for n in w["nodes"]) + 1]
    S = lambda nm: {"name": nm, "type": "STRING", "widget": {"name": nm}}
    I = lambda nm, ty: {"name": nm, "type": ty}

    def new(role, cls, title, size, widgets=(), inputs=(), outputs=()):
        w["last_node_id"] += 1
        n = {"id": w["last_node_id"], "type": cls, "pos": [0, 0], "size": list(size), "flags": {}, "order": order[0],
             "mode": 2, "inputs": [dict(i, link=None) for i in inputs],
             "outputs": [{"name": nm, "type": ty, "links": []} for nm, ty in outputs],
             "title": title, "properties": {"Node name for S&R": cls, "freedom_ddlc_role": role},
             "widgets_values": list(widgets), "color": FRAME, "bgcolor": BODY}
        order[0] += 1
        w["nodes"].append(n)
        roles[role] = n
        return n

    def L(src, out_i, dst, in_name):
        s, d = roles[src], roles[dst]
        i = [x["name"] for x in d["inputs"]].index(in_name)
        w["last_link_id"] += 1
        lid = w["last_link_id"]
        w["links"].append([lid, s["id"], out_i, d["id"], i, s["outputs"][out_i]["type"]])
        s["outputs"][out_i]["links"] = (s["outputs"][out_i].get("links") or []) + [lid]
        d["inputs"][i]["link"] = lid

    enc_in = [I("clip", "CLIP"), I("vae", "VAE"), I("image1", "IMAGE"), I("image2", "IMAGE"), I("image3", "IMAGE"),
              S("prompt")]
    seed = roles["scene_face_sampler"]["widgets_values"][0]
    new("scene_ear_stage", "PrimitiveStringMultiline", "Story scenes - stage 4 words: an extra place on its own "
        "(Yuri scene 1's ear; batch only - muted on the page)", (1000, 350), [sb.EAR_STAGE],
        outputs=[("STRING", "STRING")])
    new("scene_face_extra", "LoadImageMask", "Stage 4 - the extra place (white), from the drawing (try: Yuri scene "
        "1's ear; the batch loads each scene's own)", (1000, 530), ["ddlc_scene_try_faceextra.png", "red", "image"],
        outputs=[("MASK", "MASK")])
    new("scene_ear_crop", "FreedomFaceCrop", "Stage 4 - cut out the extra place (photo and drawing), enlarged",
        (650, 400), [sb.SC["seg_model"], 3.0, 1024, 8, "skin around the face", "only the add_mask area"],
        inputs=[I("photo", "IMAGE"), I("drawing", "IMAGE"), {"name": "add_mask", "type": "MASK", "shape": 7}],
        outputs=[("photo_face", "IMAGE"), ("drawing_face", "IMAGE"), ("face_mask", "MASK"), ("crop", "FREEDOM_CROP"),
                 ("photo_face_blank", "IMAGE")])
    L("scene_face_paste", 0, "scene_ear_crop", "photo"); L("scene_scale_in", 0, "scene_ear_crop", "drawing")
    L("scene_face_extra", 0, "scene_ear_crop", "add_mask")
    new("scene_ear_pos", "TextEncodeQwenImageEditPlus", "Stage 4 instruction (picture 1 = the place blanked, picture "
        "2 = the drawing)", (1000, 280), [""], inputs=enc_in, outputs=[("CONDITIONING", "CONDITIONING")])
    new("scene_ear_neg", "TextEncodeQwenImageEditPlus", "Stage 4 what to avoid (empty)", (600, 301), [""],
        inputs=enc_in[:5], outputs=[("CONDITIONING", "CONDITIONING")])
    for e in ("scene_ear_pos", "scene_ear_neg"):
        L("lora_stack", 1, e, "clip"); L("vae", 0, e, "vae"); L("scene_ear_crop", 4, e, "image1")
    L("scene_ear_crop", 1, "scene_ear_pos", "image2"); L("scene_ear_stage", 0, "scene_ear_pos", "prompt")
    for r, e in (("scene_ear_ref_pos", "scene_ear_pos"), ("scene_ear_ref_neg", "scene_ear_neg")):
        new(r, "FluxKontextMultiReferenceLatentMethod", "Reference method (blueprint)", (650, 198),
            ["index_timestep_zero"], inputs=[I("conditioning", "CONDITIONING")],
            outputs=[("CONDITIONING", "CONDITIONING")])
        L(e, 0, r, "conditioning")
    new("scene_ear_encode", "VAEEncode", "The place -> canvas", (600, 130), inputs=[I("pixels", "IMAGE"), I("vae", "VAE")],
        outputs=[("LATENT", "LATENT")])
    L("scene_ear_crop", 0, "scene_ear_encode", "pixels"); L("vae", 0, "scene_ear_encode", "vae")
    new("scene_ear_noise_mask", "SetLatentNoiseMask", "Repaint only the place", (600, 130),
        inputs=[I("samples", "LATENT"), I("mask", "MASK")], outputs=[("LATENT", "LATENT")])
    L("scene_ear_encode", 0, "scene_ear_noise_mask", "samples"); L("scene_ear_crop", 2, "scene_ear_noise_mask", "mask")
    new("scene_ear_sampler", "KSampler", "Stage 4: paint the place (stage 1 LoRAs; 4 steps, CFG 1, full noise there)",
        (800, 530), [seed, "fixed", 4, 1.0, "euler", "simple", 1.0],
        inputs=[I("model", "MODEL"), I("positive", "CONDITIONING"), I("negative", "CONDITIONING"),
                I("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")])
    L("cfgnorm", 0, "scene_ear_sampler", "model"); L("scene_ear_ref_pos", 0, "scene_ear_sampler", "positive")
    L("scene_ear_ref_neg", 0, "scene_ear_sampler", "negative")
    L("scene_ear_noise_mask", 0, "scene_ear_sampler", "latent_image")
    new("scene_ear_decode", "VAEDecode", "The new place", (600, 130), inputs=[I("samples", "LATENT"), I("vae", "VAE")],
        outputs=[("IMAGE", "IMAGE")])
    L("scene_ear_sampler", 0, "scene_ear_decode", "samples"); L("vae", 0, "scene_ear_decode", "vae")
    new("scene_ear_paste", "FreedomFacePaste", "Put the place back (soft edge) - the batch then goes on to 1280 x 720",
        (600, 230), [8], inputs=[I("photo", "IMAGE"), I("new_face", "IMAGE"), I("face_mask", "MASK"),
                                 I("crop", "FREEDOM_CROP")], outputs=[("IMAGE", "IMAGE")])
    L("scene_face_paste", 0, "scene_ear_paste", "photo"); L("scene_ear_decode", 0, "scene_ear_paste", "new_face")
    L("scene_ear_crop", 2, "scene_ear_paste", "face_mask"); L("scene_ear_crop", 3, "scene_ear_paste", "crop")
    tmp = V05 + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(w, f, indent=2)
    os.replace(tmp, V05)
    print("added stage 4:", sum(1 for r in roles if r.startswith("scene_ear") or r == "scene_face_extra"), "boxes")


if __name__ == "__main__":
    main()
