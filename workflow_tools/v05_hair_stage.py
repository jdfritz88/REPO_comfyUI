r"""Adds the DDLC last stage, "make the hair smaller" (user, 2026-11-17), to STEP 12 of the saved Freedom_SDXL_v05.json
as row 3, IN PLACE. The batch (ddlc_hair_batch.py) reads every hair setting from these boxes (roles hair_*).

The row works on one finished photo to try (input\ddlc_hair_try.png = Monika's "explain, happy" photo before the
hair change): Freedom hair shrink -> the editor paints only the uncovered places -> everything else back from the
shrink -> see-through-ness: unchanged outside the fill mask, BiRefNet's inside it -> Save (muted, Ctrl+M to try).
The story scenes use the same boxes without the see-through part and with head scale 1.0 (the batch does that).
Then v05_picture_conversion_layout.py lays STEP 12 out again.
Run: python v05_hair_stage.py <hair scale> <head scale>
"""
import json
import os
import shutil
import sys

V05 = os.path.join(r"F:\Apps\freedom_system\REPO_comfyUI\user\default\workflows", "Freedom_SDXL_v05.json")
INPUT = r"F:\Apps\freedom_system\REPO_comfyUI\input"
FRAME, BODY = "#2a363b", "#3d3550"
sys.path.insert(0, os.path.dirname(__file__))
import ddlc_hair_batch as hb  # noqa: E402


def main(hair_scale, head_scale):
    w = json.load(open(V05, encoding="utf-8"))
    roles = {n["properties"]["freedom_ddlc_role"]: n for n in w["nodes"]
             if isinstance(n.get("properties"), dict) and n["properties"].get("freedom_ddlc_role")}
    if "hair_shrink" in roles:
        sys.exit("v05 already has the hair stage - not run again.")
    shutil.copyfile(os.path.join(INPUT, "ddlc_hair", "looks", "monika__explain__happy.png"),
                    os.path.join(INPUT, "ddlc_hair_try.png"))
    order = [max(n.get("order", 0) for n in w["nodes"]) + 1]
    S = lambda nm: {"name": nm, "type": "STRING", "widget": {"name": nm}}
    I = lambda nm, ty: {"name": nm, "type": ty}

    def new(role, cls, title, size, widgets=(), inputs=(), outputs=(), mode=2):
        w["last_node_id"] += 1
        n = {"id": w["last_node_id"], "type": cls, "pos": [0, 0], "size": list(size), "flags": {}, "order": order[0],
             "mode": mode, "inputs": [dict(i, link=None) for i in inputs],
             "outputs": [{"name": nm, "type": ty, "links": []} for nm, ty in outputs],
             "title": title, "properties": {"Node name for S&R": cls, "freedom_ddlc_role": role},
             "widgets_values": list(widgets), "color": FRAME, "bgcolor": BODY}
        order[0] += 1
        w["nodes"].append(n)
        roles[role] = n

    def L(src, out_i, dst, in_name):
        s, d = roles[src], roles[dst]
        i = [x["name"] for x in d["inputs"]].index(in_name)
        w["last_link_id"] += 1
        lid = w["last_link_id"]
        w["links"].append([lid, s["id"], out_i, d["id"], i, s["outputs"][out_i]["type"]])
        s["outputs"][out_i]["links"] = (s["outputs"][out_i].get("links") or []) + [lid]
        d["inputs"][i]["link"] = lid

    new("hair_look_words", "PrimitiveStringMultiline", "Hair stage words for the 153 photos (cut-out): what the "
        "editor paints in the places the smaller hair uncovered", (1000, 300), [hb.HAIR_LOOK_WORDS],
        outputs=[("STRING", "STRING")])
    new("hair_scene_words", "PrimitiveStringMultiline", "Hair stage words for the 35 story scenes (the room stays): "
        "batch only", (1000, 300), [hb.HAIR_SCENE_WORDS], outputs=[("STRING", "STRING")])
    new("hair_sizes", "PrimitiveStringMultiline", "Hair stage sizes, one line per woman: name, hair, head (hair = how "
        "far her hair reaches past her face, head = her head's size, both compared with today). A woman with no "
        "numbers is not run yet", (1000, 200), [hb.SIZES_TEXT], outputs=[("STRING", "STRING")])
    new("hair_try", "LoadImage", "The finished photo to try (Monika, explain, happy - before the hair change)",
        (650, 700), ["ddlc_hair_try.png", "image"], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")])
    new("hair_shrink", "FreedomHairShrink", "Make her hair (and, photos only, her head) smaller - face, expression, "
        "hands, clothes untouched; gives the places to fill", (650, 330),
        [hb.H["seg_model"], hair_scale, head_scale, hb.HAIR_GROW],
        inputs=[I("image", "IMAGE"), {"name": "see_through", "type": "MASK", "shape": 7},
                {"name": "keep", "type": "MASK", "shape": 7}],
        outputs=[("photo", "IMAGE"), ("for_editor", "IMAGE"), ("fill_mask", "MASK"), ("see_through", "MASK")])
    L("hair_try", 0, "hair_shrink", "image"); L("hair_try", 1, "hair_shrink", "see_through")
    enc_in = [I("clip", "CLIP"), I("vae", "VAE"), I("image1", "IMAGE"), I("image2", "IMAGE"), I("image3", "IMAGE"),
              S("prompt")]
    new("hair_pos", "TextEncodeQwenImageEditPlus", "Hair stage instruction (picture 1 = the photo, gaps grey)",
        (1000, 280), [""], inputs=enc_in, outputs=[("CONDITIONING", "CONDITIONING")])
    new("hair_neg", "TextEncodeQwenImageEditPlus", "Hair stage what to avoid (empty)", (600, 301), [""],
        inputs=enc_in[:5], outputs=[("CONDITIONING", "CONDITIONING")])
    for e in ("hair_pos", "hair_neg"):
        L("lora_stack", 1, e, "clip"); L("vae", 0, e, "vae"); L("hair_shrink", 1, e, "image1")
    L("hair_look_words", 0, "hair_pos", "prompt")
    for r, e in (("hair_ref_pos", "hair_pos"), ("hair_ref_neg", "hair_neg")):
        new(r, "FluxKontextMultiReferenceLatentMethod", "Reference method (blueprint)", (650, 198),
            ["index_timestep_zero"], inputs=[I("conditioning", "CONDITIONING")],
            outputs=[("CONDITIONING", "CONDITIONING")])
        L(e, 0, r, "conditioning")
    new("hair_encode", "VAEEncode", "The photo -> canvas", (600, 130), inputs=[I("pixels", "IMAGE"), I("vae", "VAE")],
        outputs=[("LATENT", "LATENT")])
    L("hair_shrink", 1, "hair_encode", "pixels"); L("vae", 0, "hair_encode", "vae")
    new("hair_noise_mask", "SetLatentNoiseMask", "Repaint only the uncovered places", (600, 130),
        inputs=[I("samples", "LATENT"), I("mask", "MASK")], outputs=[("LATENT", "LATENT")])
    L("hair_encode", 0, "hair_noise_mask", "samples"); L("hair_shrink", 2, "hair_noise_mask", "mask")
    new("hair_sampler", "KSampler", "Hair stage: paint the uncovered places (stage 1 LoRAs; 4 steps, CFG 1, full "
        "noise there)", (800, 530), [hb.H["seed"], "fixed", hb.H["steps"], hb.H["cfg"], hb.H["sampler"],
                                     hb.H["scheduler"], 1.0],
        inputs=[I("model", "MODEL"), I("positive", "CONDITIONING"), I("negative", "CONDITIONING"),
                I("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")])
    L("cfgnorm", 0, "hair_sampler", "model"); L("hair_ref_pos", 0, "hair_sampler", "positive")
    L("hair_ref_neg", 0, "hair_sampler", "negative"); L("hair_noise_mask", 0, "hair_sampler", "latent_image")
    new("hair_decode", "VAEDecode", "The painted places", (600, 130), inputs=[I("samples", "LATENT"), I("vae", "VAE")],
        outputs=[("IMAGE", "IMAGE")])
    L("hair_sampler", 0, "hair_decode", "samples"); L("vae", 0, "hair_decode", "vae")
    comp_in = [I("destination", "IMAGE"), I("source", "IMAGE"), I("mask", "MASK")]
    new("hair_composite", "ImageCompositeMasked", "Only the uncovered places change (the rest from the shrink)",
        (600, 270), [0, 0, False], inputs=comp_in, outputs=[("IMAGE", "IMAGE")])
    L("hair_shrink", 0, "hair_composite", "destination"); L("hair_decode", 0, "hair_composite", "source")
    L("hair_shrink", 2, "hair_composite", "mask")
    new("hair_on_grey", "ImageCompositeMasked", "The same on grey, for BiRefNet (photos)", (600, 270), [0, 0, False],
        inputs=comp_in, outputs=[("IMAGE", "IMAGE")])
    L("hair_shrink", 1, "hair_on_grey", "destination"); L("hair_decode", 0, "hair_on_grey", "source")
    L("hair_shrink", 2, "hair_on_grey", "mask")
    new("hair_bg", "RemoveBackground", "BiRefNet: what is her and what is background (counts only in the "
        "uncovered places)", (600, 130), inputs=[I("bg_removal_model", "BACKGROUND_REMOVAL"), I("image", "IMAGE")],
        outputs=[("mask", "MASK")])
    L("bg_model", 0, "hair_bg", "bg_removal_model"); L("hair_on_grey", 0, "hair_bg", "image")
    new("hair_bg_invert", "InvertMask", "Background = white", (600, 130), inputs=[I("mask", "MASK")],
        outputs=[("MASK", "MASK")])
    L("hair_bg", 0, "hair_bg_invert", "mask")
    mc_in = [I("destination", "MASK"), I("source", "MASK")]
    new("hair_mask_keep", "MaskComposite", "See-through outside the uncovered places: unchanged", (600, 230),
        [0, 0, "subtract"], inputs=mc_in, outputs=[("MASK", "MASK")])
    L("hair_shrink", 3, "hair_mask_keep", "destination"); L("hair_shrink", 2, "hair_mask_keep", "source")
    new("hair_mask_new", "MaskComposite", "See-through inside them: BiRefNet's", (600, 230), [0, 0, "multiply"],
        inputs=mc_in, outputs=[("MASK", "MASK")])
    L("hair_bg_invert", 0, "hair_mask_new", "destination"); L("hair_shrink", 2, "hair_mask_new", "source")
    new("hair_mask_join", "MaskComposite", "The two together", (600, 230), [0, 0, "add"], inputs=mc_in,
        outputs=[("MASK", "MASK")])
    L("hair_mask_keep", 0, "hair_mask_join", "destination"); L("hair_mask_new", 0, "hair_mask_join", "source")
    new("hair_join", "JoinImageWithAlpha", "The finished cut-out photo", (600, 130),
        inputs=[I("image", "IMAGE"), I("alpha", "MASK")], outputs=[("IMAGE", "IMAGE")])
    L("hair_composite", 0, "hair_join", "image"); L("hair_mask_join", 0, "hair_join", "alpha")
    new("hair_save", "SaveImage", "Save the try (muted: Ctrl+M to try; the batch does all 188)", (650, 700),
        ["ddlc_hair_try/look"], inputs=[I("images", "IMAGE")], mode=2)
    L("hair_join", 0, "hair_save", "images")
    tmp = V05 + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(w, f, indent=2)
    os.replace(tmp, V05)
    print("added the hair stage:", sum(1 for r in roles if r.startswith("hair_")), "boxes")


if __name__ == "__main__":
    main(float(sys.argv[1]), float(sys.argv[2]))
