r"""Rebuilds STEP 12 of the saved Freedom_SDXL_v05.json IN PLACE as the picture conversion path (user, 2026-11-16):

- STEP 2a gets its third choice "picture_conversion" (freedom_face_router); its title says so.
- STEP 12 = the exact-match set-up chosen by the test (workflow_tools\ddlc_exact_match_test.py, option w; record
  logs\picture_conversion_2026-11-16\RECORD.md), every box visible and lettered in reading order:
  stage 1 makes the person (the drawing + its outer outline as picture 2, Anything to Real Characters 2511 + Lightning,
  start from the drawing at sigma 0.95); stage 2 changes only the clothes (Lightning only, full noise); then
  background removal and Save Image. 12b is the prompt templates package.
- The words already in v05's boxes are kept (each woman's look, her expression, the story scenes' ending, the try
  picture); the instruction start and end take the exact-match words.
- Two FreedomModeGate boxes: in front of STEP 12's Save Image (runs only in picture_conversion) and in front of
  STEP 11b Preview & Pick (runs in the other modes; in the plumbing frame, no letter).
- The boxes the current 2a mode does not use are muted, as web/mode_lock.js does on the page.
The batch (ddlc_lifelike_batch.py settings/job) builds the same chain from these boxes. Run once.
Backup of v05 before: _backups\picture_conversion_2026-11-16\Freedom_SDXL_v05.json
"""
import json
import os
import string
import sys

V05 = os.path.join(r"F:\Apps\freedom_system\REPO_comfyUI\user\default\workflows", "Freedom_SDXL_v05.json")
GIRLS = ("Monika", "Sayori", "Natsuki", "Yuri")
A2RC = "AnythingtoRealCharacters2511_20.safetensors"
A2R = "anything2real_2601_A_final_patched.safetensors"
FAST = "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors"
START = "transform the image to realistic photograph,"
END = ("Copy picture 1 exactly: the same hairstyle, the same hair length, shape and outline, the same bangs with every "
       "lock of hair in the same place, the same bow and hair clips in the same place; the same face shape, eyes, "
       "eyebrows and mouth; the same head tilt, the same body angle, the same arm, hand and finger positions; the same "
       "framing and size. Only the clothes and the drawing style change. Real skin, real hair, natural soft daylight, "
       "plain white studio background. Show exactly one woman in the picture. Picture 2 is the outline of her whole "
       "figure in picture 1: keep her hair, head, arms and body exactly inside this outline.")
CLOTHES = {"Monika": "a cream knit sweater and dark blue jeans",
           "Sayori": "a light blue hoodie and light wash jeans",
           "Natsuki": "a pink t-shirt under an open denim jacket and black jeans",
           "Yuri": "a long burgundy cardigan over a black top and dark trousers"}
CLOTHES_END = ("Remove the school uniform completely: no blazer, no school collar, no neck ribbon, no pleated skirt. "
               "Keep everything else in picture 1 exactly the same: her face, her expression, her hair, hairstyle and "
               "every lock of hair, her bow and hair clips, her pose, her hands and the framing. Real photograph, plain "
               "white studio background. Show exactly one woman in the picture.")
FRAME, BODY = "#2a363b", "#3d3550"
X0 = 20150


def main():
    w = json.load(open(V05, encoding="utf-8"))
    old = {n["properties"]["freedom_ddlc_role"]: n for n in w["nodes"]
           if isinstance(n.get("properties"), dict) and n["properties"].get("freedom_ddlc_role")}
    if "clothes_end" in old:
        sys.exit("v05 already has the picture conversion set-up - not run again.")
    byid = {n["id"]: n for n in w["nodes"]}
    keep_words = {r: old[r]["widgets_values"][0] for r in
                  ["girl_" + g for g in GIRLS] + ["expression", "scene_end"] if r in old}
    try_pic = old["look"]["widgets_values"][0] if "look" in old else "ddlc_look_try.png"
    seed = old["sampler"]["widgets_values"][0] if "sampler" in old else 20261116

    def unlink(lid):
        for l in list(w["links"]):
            if l[0] == lid:
                w["links"].remove(l)
                s, d = byid.get(l[1]), byid.get(l[3])
                if s:
                    s["outputs"][l[2]]["links"] = [x for x in s["outputs"][l[2]].get("links") or [] if x != lid]
                if d:
                    d["inputs"][l[4]]["link"] = None

    # ---- the old STEP 12 boxes go (their words are kept above) ----
    g12 = next(g for g in w["groups"] if g["title"].startswith("STEP 12"))
    gx, gy, gw, gh = g12["bounding"]
    for n in [n for n in w["nodes"] if gx <= n["pos"][0] < gx + gw and gy <= n["pos"][1] < gy + gh]:
        for i in n.get("inputs") or []:
            if i.get("link"):
                unlink(i["link"])
        for o in n.get("outputs") or []:
            for lid in list(o.get("links") or []):
                unlink(lid)
        w["nodes"].remove(n)
        del byid[n["id"]]

    roles = {}
    order = [max(n.get("order", 0) for n in w["nodes"]) + 1]
    S = lambda nm: {"name": nm, "type": "STRING", "widget": {"name": nm}}
    I = lambda nm, t: {"name": nm, "type": t}

    def new(role, cls, title, size, widgets=(), inputs=(), outputs=()):
        w["last_node_id"] += 1
        n = {"id": w["last_node_id"], "type": cls, "pos": [0, 0], "size": list(size), "flags": {}, "order": order[0],
             "mode": 0, "inputs": [dict(i, link=None) for i in inputs],
             "outputs": [{"name": nm, "type": t, "links": []} for nm, t in outputs],
             "title": title, "properties": {"Node name for S&R": cls, "freedom_ddlc_role": role},
             "widgets_values": list(widgets), "color": FRAME, "bgcolor": BODY}
        order[0] += 1
        w["nodes"].append(n)
        roles[role] = n
        byid[n["id"]] = n
        return n

    def link(src, out_i, dst, in_name):
        s = roles[src] if isinstance(src, str) else src
        d = roles[dst] if isinstance(dst, str) else dst
        i = [x["name"] for x in d["inputs"]].index(in_name)
        if d["inputs"][i].get("link"):
            unlink(d["inputs"][i]["link"])
        w["last_link_id"] += 1
        lid = w["last_link_id"]
        w["links"].append([lid, s["id"], out_i, d["id"], i, s["outputs"][out_i]["type"]])
        s["outputs"][out_i]["links"] = (s["outputs"][out_i].get("links") or []) + [lid]
        d["inputs"][i]["link"] = lid

    def text(role, title, value, h=160):
        return new(role, "PrimitiveStringMultiline", title, (650, h), [value], outputs=[("STRING", "STRING")])

    # ---- column 1: read-me and the templates package ----
    new("note", "MarkdownNote", "Picture conversion - read me first", (700, 1500), [""])
    new("templates", "FreedomPictureTemplates", "Prompt templates (load / save / save as / rename / delete)", (650, 750), [""])
    # ---- column 2: stage 1's words ----
    text("prompt_start", "Stage 1 - instruction start (the LoRA maker's trigger words)", START, 140)
    for g in GIRLS:
        text("girl_" + g, "Stage 1 - %s's look (hair, eyes, clothes)" % g, keep_words.get("girl_" + g, ""), 190)
    text("prompt_end", "Stage 1 - instruction end: copy the drawing exactly (same for every look)", END, 260)
    text("expression", "Stage 1 - her expression (the face word goes in place of {face})",
         keep_words.get("expression", "Her facial expression: {face}, exactly as in picture 1."), 140)
    text("face_words", "Face words for the page try - put in place of {face} (the batch uses each look's own)",
         "embarrassed", 140)
    text("look_extra", "Extra words at the very end (page try; the batch uses each look's own, e.g. Monika's glitch)",
         "", 160)
    text("scene_end", "Story scenes - instruction end (scene batch)", keep_words.get("scene_end", ""), 220)
    # ---- column 3: stage 2's words ----
    for g in GIRLS:
        text("clothes_" + g, "Stage 2 - %s's clothes" % g,
             "Change only her clothes to modern everyday clothes: %s." % CLOTHES[g], 160)
    text("clothes_end", "Stage 2 - clothes ending: remove the uniform, keep everything else", CLOTHES_END, 260)
    # ---- column 4: the try picture and the word joins ----
    new("look", "LoadImage", "One look to try on this page (the batch loads all 153)", (600, 700), [try_pic, "image"],
        outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")])
    two = [S("string_a"), S("string_b")]
    new("join1", "StringConcatenate", "start + her look (page try: Sayori's look)", (600, 180), ["", "", " "],
        inputs=two, outputs=[("STRING", "STRING")])
    new("join2", "StringConcatenate", "+ end", (600, 180), ["", "", ". "], inputs=two, outputs=[("STRING", "STRING")])
    new("expr_fill", "StringReplace", "her expression with the face words in place of {face}", (600, 200),
        ["", "{face}", ""], inputs=[S("string"), S("replace")], outputs=[("STRING", "STRING")])
    new("join3", "StringConcatenate", "+ her expression", (600, 180), ["", "", " "], inputs=two,
        outputs=[("STRING", "STRING")])
    new("join4", "StringConcatenate", "+ extra words  (= stage 1's instruction)", (600, 180), ["", "", " "],
        inputs=two, outputs=[("STRING", "STRING")])
    new("join5", "StringConcatenate", "her clothes + clothes ending  (= stage 2's instruction; page try: Sayori)",
        (600, 180), ["", "", " "], inputs=two, outputs=[("STRING", "STRING")])
    # ---- column 5: the models ----
    new("unet", "UnetLoaderGGUF", "The editor: Qwen-Image-Edit 2511 (the model its LoRAs were made for)", (600, 90),
        ["qwen-image-edit-2511-Q4_K_M.gguf"], outputs=[("MODEL", "MODEL")])
    new("clip", "CLIPLoader", "Its word-reader", (600, 130), ["qwen_2.5_vl_7b_fp8_scaled.safetensors", "qwen_image",
                                                              "default"], outputs=[("CLIP", "CLIP")])
    new("vae", "VAELoader", "Its developer", (600, 90), ["qwen_image_vae.safetensors"], outputs=[("VAE", "VAE")])
    stack_in = [I("model", "MODEL"), I("clip", "CLIP")]
    for i in range(1, 5):
        stack_in += [{"name": f"enabled_{i}", "shape": 7, "type": "BOOLEAN", "widget": {"name": f"enabled_{i}"}},
                     {"name": f"lora_{i}", "shape": 7, "type": "STRING", "widget": {"name": f"lora_{i}"}},
                     {"name": f"strength_{i}", "shape": 7, "type": "FLOAT", "widget": {"name": f"strength_{i}"}}]
    new("lora_stack", "FreedomLoraStack", "Stage 1 LoRAs: Anything to Real Characters 2511 + Lightning 4 steps",
        (700, 1100), [True, A2RC, 1.0, True, FAST, 1.0, False, A2R, 1.0, False, "", 0.8, ""],
        inputs=stack_in, outputs=[("model", "MODEL"), ("clip", "CLIP")])
    new("shift", "ModelSamplingAuraFlow", "Stage 1 shift (ComfyUI's Qwen 2511 blueprint: 3.1)", (600, 90), [3.1],
        inputs=[I("model", "MODEL")], outputs=[("MODEL", "MODEL")])
    new("cfgnorm", "CFGNorm", "Stage 1 CFG norm (blueprint: 1)", (600, 110), [1.0, False],
        inputs=[I("model", "MODEL")], outputs=[("patched_model", "MODEL")])
    new("lora_stack2", "FreedomLoraStack", "Stage 2 LoRAs: Lightning 4 steps only (no drawing-to-photo LoRA)",
        (700, 1100), [True, FAST, 1.0, False, "", 0.8, False, "", 0.8, False, "", 0.8, ""],
        inputs=stack_in, outputs=[("model", "MODEL"), ("clip", "CLIP")])
    new("shift2", "ModelSamplingAuraFlow", "Stage 2 shift (blueprint: 3.1)", (600, 90), [3.1],
        inputs=[I("model", "MODEL")], outputs=[("MODEL", "MODEL")])
    new("cfgnorm2", "CFGNorm", "Stage 2 CFG norm (blueprint: 1)", (600, 110), [1.0, False],
        inputs=[I("model", "MODEL")], outputs=[("patched_model", "MODEL")])
    # ---- column 6: stage 1's pictures and instruction ----
    enc_in = [I("clip", "CLIP"), I("vae", "VAE"), I("image1", "IMAGE"), I("image2", "IMAGE"), I("image3", "IMAGE"),
              S("prompt")]
    new("scale_in", "FluxKontextImageScale", "Picture 1: the drawing, fitted to the editor's size", (600, 80),
        inputs=[I("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    new("bg_model", "LoadBackgroundRemovalModel", "Background finder (BiRefNet) - for the outline and the end",
        (600, 90), ["birefnet.safetensors"], outputs=[("bg_model", "BACKGROUND_REMOVAL")])
    new("outline_mask", "RemoveBackground", "Find her figure in the drawing", (600, 80),
        inputs=[I("bg_removal_model", "BACKGROUND_REMOVAL"), I("image", "IMAGE")], outputs=[("mask", "MASK")])
    new("outline", "FreedomOutlineFromMask", "Picture 2: her figure's outer outline (holds hair, head and pose)",
        (600, 110), [4], inputs=[I("mask", "MASK")], outputs=[("outline", "IMAGE")])
    new("outline_scale", "FluxKontextImageScale", "Fit picture 2 to the editor's size", (600, 80),
        inputs=[I("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    new("enc_pos", "TextEncodeQwenImageEditPlus", "Stage 1 instruction (from the word joins)", (600, 200), [""],
        inputs=enc_in, outputs=[("CONDITIONING", "CONDITIONING")])
    new("enc_neg", "TextEncodeQwenImageEditPlus", "Stage 1 what to avoid (empty, as in the blueprint)", (600, 200),
        [""], inputs=enc_in[:5], outputs=[("CONDITIONING", "CONDITIONING")])
    for r, t in (("ref_pos", "CONDITIONING"), ("ref_neg", "CONDITIONING")):
        new(r, "FluxKontextMultiReferenceLatentMethod", "Reference method (blueprint)", (600, 90),
            ["index_timestep_zero"], inputs=[I("conditioning", t)], outputs=[("CONDITIONING", t)])
    new("encode", "VAEEncode", "The drawing -> canvas (the photo starts from it)", (600, 80),
        inputs=[I("pixels", "IMAGE"), I("vae", "VAE")], outputs=[("LATENT", "LATENT")])
    # ---- column 7: stage 1's photo ----
    new("noise", "RandomNoise", "Stage 1 noise (seed)", (600, 130), [seed, "fixed"], outputs=[("NOISE", "NOISE")])
    new("guider", "CFGGuider", "Stage 1 guidance (Lightning: CFG 1)", (600, 160), [1.0],
        inputs=[I("model", "MODEL"), I("positive", "CONDITIONING"), I("negative", "CONDITIONING")],
        outputs=[("GUIDER", "GUIDER")])
    new("sampler_select", "KSamplerSelect", "Stage 1 sampler", (600, 90), ["euler"], outputs=[("SAMPLER", "SAMPLER")])
    new("scheduler", "BasicScheduler", "Stage 1 steps (Lightning: 4)", (600, 160), ["simple", 4, 1.0],
        inputs=[I("model", "MODEL")], outputs=[("SIGMAS", "SIGMAS")])
    new("first_sigma", "SetFirstSigma",
        "How much noise the photo starts from: 0.95 = 95 % noise + 5 % drawing (keeps hair, face and pose)",
        (600, 110), [0.95], inputs=[I("sigmas", "SIGMAS")], outputs=[("SIGMAS", "SIGMAS")])
    new("sampler", "SamplerCustomAdvanced", "Stage 1: make the person", (600, 200),
        inputs=[I("noise", "NOISE"), I("guider", "GUIDER"), I("sampler", "SAMPLER"), I("sigmas", "SIGMAS"),
                I("latent_image", "LATENT")], outputs=[("output", "LATENT"), ("denoised_output", "LATENT")])
    new("decode", "VAEDecode", "Stage 1 photo", (600, 80), inputs=[I("samples", "LATENT"), I("vae", "VAE")],
        outputs=[("IMAGE", "IMAGE")])
    # ---- column 8: stage 2, only the clothes ----
    new("scale2", "FluxKontextImageScale", "Stage 2 picture 1: stage 1's photo", (600, 80),
        inputs=[I("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    new("enc2_pos", "TextEncodeQwenImageEditPlus", "Stage 2 instruction: only the clothes", (600, 200), [""],
        inputs=enc_in, outputs=[("CONDITIONING", "CONDITIONING")])
    new("enc2_neg", "TextEncodeQwenImageEditPlus", "Stage 2 what to avoid (empty)", (600, 200), [""],
        inputs=enc_in[:5], outputs=[("CONDITIONING", "CONDITIONING")])
    for r in ("ref2_pos", "ref2_neg"):
        new(r, "FluxKontextMultiReferenceLatentMethod", "Reference method (blueprint)", (600, 90),
            ["index_timestep_zero"], inputs=[I("conditioning", "CONDITIONING")],
            outputs=[("CONDITIONING", "CONDITIONING")])
    new("encode2", "VAEEncode", "Stage 1 photo -> canvas", (600, 80),
        inputs=[I("pixels", "IMAGE"), I("vae", "VAE")], outputs=[("LATENT", "LATENT")])
    new("sampler2", "KSampler", "Stage 2: change the clothes (Lightning: 4 steps CFG 1, full noise)", (600, 480),
        [seed, "fixed", 4, 1.0, "euler", "simple", 1.0],
        inputs=[I("model", "MODEL"), I("positive", "CONDITIONING"), I("negative", "CONDITIONING"),
                I("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")])
    new("decode2", "VAEDecode", "Stage 2 photo", (600, 80), inputs=[I("samples", "LATENT"), I("vae", "VAE")],
        outputs=[("IMAGE", "IMAGE")])
    # ---- column 9: the end ----
    new("scale_out", "ImageScale", "Back to the game's size, 960 x 960", (600, 170), ["lanczos", 960, 960, "disabled"],
        inputs=[I("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    new("bg_mask", "RemoveBackground", "Find her (mask)", (600, 80),
        inputs=[I("bg_removal_model", "BACKGROUND_REMOVAL"), I("image", "IMAGE")], outputs=[("mask", "MASK")])
    new("bg_invert", "InvertMask", "Flip the mask (as in ComfyUI's blueprint)", (600, 80), inputs=[I("mask", "MASK")],
        outputs=[("MASK", "MASK")])
    new("bg_join", "JoinImageWithAlpha", "See-through background", (600, 80),
        inputs=[I("image", "IMAGE"), I("alpha", "MASK")], outputs=[("IMAGE", "IMAGE")])
    gate_in = [{"name": "mode", "type": "COMBO", "widget": {"name": "mode"}}, {"name": "value", "type": "*", "shape": 7}]
    new("gate_pc", "FreedomModeGate", "Mode gate - this path runs only when STEP 2a is on picture_conversion",
        (600, 130), ["random_face", "picture conversion (STEP 12)"], inputs=gate_in, outputs=[("value", "*")])
    new("save", "SaveImage", "Save the try (output\\ddlc_lifelike_try)", (600, 700), ["ddlc_lifelike_try/look"],
        inputs=[I("images", "IMAGE")])
    gate_pics = new("gate_pics", "FreedomModeGate",
                    "STEP 11  -  FreedomModeGate  -  Preview & Pick runs only when STEP 2a is NOT on picture_conversion",
                    (750, 150), ["random_face", "make a new picture (STEP 1-11)"], inputs=gate_in,
                    outputs=[("value", "*")])
    gate_pics["pos"] = [19050, 1100]                       # the free spot in the plumbing frame (no letter there)
    gate_pics["bgcolor"] = byid[36].get("bgcolor", BODY)

    # ---- wires ----
    src = byid[24]                                         # STEP 2a FreedomFaceSource
    assert src["type"] == "FreedomFaceSource"
    src["title"] = "STEP 2a  -  FreedomFaceSource  -  Face source switch (trained / random / picture conversion / off)"
    L = link
    L("prompt_start", 0, "join1", "string_a"); L("girl_Sayori", 0, "join1", "string_b")
    L("join1", 0, "join2", "string_a"); L("prompt_end", 0, "join2", "string_b")
    L("expression", 0, "expr_fill", "string"); L("face_words", 0, "expr_fill", "replace")
    L("join2", 0, "join3", "string_a"); L("expr_fill", 0, "join3", "string_b")
    L("join3", 0, "join4", "string_a"); L("look_extra", 0, "join4", "string_b")
    L("clothes_Sayori", 0, "join5", "string_a"); L("clothes_end", 0, "join5", "string_b")
    for st, sh, cn in (("lora_stack", "shift", "cfgnorm"), ("lora_stack2", "shift2", "cfgnorm2")):
        L("unet", 0, st, "model"); L("clip", 0, st, "clip"); L(st, 0, sh, "model"); L(sh, 0, cn, "model")
    L("look", 0, "scale_in", "image")
    L("bg_model", 0, "outline_mask", "bg_removal_model"); L("scale_in", 0, "outline_mask", "image")
    L("outline_mask", 0, "outline", "mask"); L("outline", 0, "outline_scale", "image")
    for enc in ("enc_pos", "enc_neg"):
        L("lora_stack", 1, enc, "clip"); L("vae", 0, enc, "vae"); L("scale_in", 0, enc, "image1")
        L("outline_scale", 0, enc, "image2")
    L("join4", 0, "enc_pos", "prompt")
    L("enc_pos", 0, "ref_pos", "conditioning"); L("enc_neg", 0, "ref_neg", "conditioning")
    L("scale_in", 0, "encode", "pixels"); L("vae", 0, "encode", "vae")
    L("cfgnorm", 0, "guider", "model"); L("ref_pos", 0, "guider", "positive"); L("ref_neg", 0, "guider", "negative")
    L("cfgnorm", 0, "scheduler", "model"); L("scheduler", 0, "first_sigma", "sigmas")
    L("noise", 0, "sampler", "noise"); L("guider", 0, "sampler", "guider"); L("sampler_select", 0, "sampler", "sampler")
    L("first_sigma", 0, "sampler", "sigmas"); L("encode", 0, "sampler", "latent_image")
    L("sampler", 0, "decode", "samples"); L("vae", 0, "decode", "vae")
    L("decode", 0, "scale2", "image")
    for enc in ("enc2_pos", "enc2_neg"):
        L("lora_stack2", 1, enc, "clip"); L("vae", 0, enc, "vae"); L("scale2", 0, enc, "image1")
    L("join5", 0, "enc2_pos", "prompt")
    L("enc2_pos", 0, "ref2_pos", "conditioning"); L("enc2_neg", 0, "ref2_neg", "conditioning")
    L("scale2", 0, "encode2", "pixels"); L("vae", 0, "encode2", "vae")
    L("cfgnorm2", 0, "sampler2", "model"); L("ref2_pos", 0, "sampler2", "positive")
    L("ref2_neg", 0, "sampler2", "negative"); L("encode2", 0, "sampler2", "latent_image")
    L("sampler2", 0, "decode2", "samples"); L("vae", 0, "decode2", "vae")
    L("decode2", 0, "scale_out", "image")
    L("bg_model", 0, "bg_mask", "bg_removal_model"); L("scale_out", 0, "bg_mask", "image")
    L("bg_mask", 0, "bg_invert", "mask"); L("scale_out", 0, "bg_join", "image"); L("bg_invert", 0, "bg_join", "alpha")
    L(src, 0, "gate_pc", "mode"); L("bg_join", 0, "gate_pc", "value"); L("gate_pc", 0, "save", "images")
    pick = byid[9]                                          # STEP 11b FreedomPreviewPick
    feed = pick["inputs"][[i["name"] for i in pick["inputs"]].index("images")]["link"]
    l0 = next(l for l in w["links"] if l[0] == feed)
    L(src, 0, "gate_pics", "mode"); L(byid[l0[1]], l0[2], "gate_pics", "value"); L("gate_pics", 0, pick, "images")
    roles["templates"]["inputs"] = []

    # ---- layout in reading order + letters (sizes rounded to 50: ComfyUI's snap to grid) ----
    cols = [["note", "templates"],
            ["prompt_start"] + ["girl_" + g for g in GIRLS] + ["prompt_end", "expression", "face_words", "look_extra",
                                                               "scene_end"],
            ["clothes_" + g for g in GIRLS] + ["clothes_end"],
            ["look", "join1", "join2", "expr_fill", "join3", "join4", "join5"],
            ["unet", "clip", "vae", "lora_stack", "shift", "cfgnorm", "lora_stack2", "shift2", "cfgnorm2"],
            ["scale_in", "bg_model", "outline_mask", "outline", "outline_scale", "enc_pos", "enc_neg", "ref_pos",
             "ref_neg", "encode"],
            ["noise", "guider", "sampler_select", "scheduler", "first_sigma", "sampler", "decode"],
            ["scale2", "enc2_pos", "enc2_neg", "ref2_pos", "ref2_neg", "encode2", "sampler2", "decode2"],
            ["scale_out", "bg_mask", "bg_invert", "bg_join", "gate_pc", "save"]]
    letters = list(string.ascii_lowercase) + ["a" + c for c in string.ascii_lowercase] + \
        ["b" + c for c in string.ascii_lowercase]
    x, li, bottom = X0, 0, 0
    for col in cols:
        y, width = 100, max(roles[r]["size"][0] for r in col)
        for r in col:
            n = roles[r]
            n["pos"] = [x, y]
            n["size"][1] = -(-int(n["size"][1]) // 50) * 50
            y += n["size"][1] + 50
            n["title"] = "STEP 12%s  -  %s  -  %s" % (letters[li], n["type"], n["title"])
            li += 1
        bottom = max(bottom, y)
        x += -(-(width + 50) // 50) * 50
    Lt = {r: "12" + n["title"].split()[1][2:] for r, n in roles.items() if n["title"].startswith("STEP 12")}
    g12["title"] = "STEP 12 - picture conversion (2a = picture_conversion; DDLC lifelike batch)"
    g12["bounding"] = [X0 - 50, 0, x - X0 + 50, bottom + 50]
    roles["note"]["widgets_values"] = [NOTE.format(**Lt)]

    # ---- the current 2a mode's lock-out, as web/mode_lock.js does it ----
    mode = src["widgets_values"][0]
    keep = [g["bounding"] for g in w["groups"] if g["title"].startswith("STEP 2 ")]
    pcg = [g12["bounding"]]
    inside = lambda b, n: b[0] <= n["pos"][0] < b[0] + b[2] and b[1] <= n["pos"][1] < b[1] + b[3]
    muted = 0
    for n in w["nodes"]:
        if n["id"] == 24 or any(inside(b, n) for b in keep):
            continue
        in_pc = any(inside(b, n) for b in pcg)
        lock = (not in_pc) if mode == "picture_conversion" else in_pc
        if lock and n.get("mode", 0) == 0:
            n["mode"] = 2
            n.setdefault("properties", {})["freedom_mode_lock"] = True
            muted += 1

    w.setdefault("extra", {})["freedom_note"] = (
        "v05 = v04 + STEP 12 (picture conversion), built 2026-11-16 by workflow_tools/make_v05_ddlc_lifelike.py and "
        "rebuilt for 2a's picture_conversion by workflow_tools/v05_picture_conversion.py "
        "(records logs/ddlc_lifelike_2026-11-16/ and logs/picture_conversion_2026-11-16/).")
    tmp = V05 + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(w, f, indent=2)
    os.replace(tmp, V05)
    print("written: STEP 12 = %d boxes (12a-%s), %d boxes muted for 2a = %s, nodes %d, links %d" % (
        len(Lt), Lt["save"], muted, mode, len(w["nodes"]), len(w["links"])))


NOTE = r"""**STEP 12 - picture conversion** (STEP 2a = picture_conversion; rebuilt 2026-11-16)

**What it does:** turns an existing picture - here each Doki Doki character look, a drawing - into a lifelike photo
that copies the drawing's hair, face, expression and pose, in modern everyday clothes, with a see-through background.

**When it runs:** only when STEP 2a is on **picture_conversion**. Then every box outside STEP 2 and STEP 12 is greyed
out (muted) and does not run, and STEP 12's boxes are switched on; in the other three 2a modes STEP 12 is greyed out
instead. The gate boxes ({gate_pc} here, and one in the plumbing frame in front of 11b) hold the same rule on the
server, so it also holds from the phone page.

**{templates} - prompt templates.** Load fills the word boxes with a saved template: the first try, Monika's glitch
looks, the story scenes, or the exact match. Save writes over the picked template (it asks first), Save as makes a new
one, Delete sends one to the Recycle Bin. Nothing saves by itself.

**Stage 1 - the person** ({prompt_start}-{decode}). Picture 1 is the drawing ({scale_in}); picture 2 ({outline}) is only
her figure's outer outline, found by the background finder ({outline_mask}): it holds the hair, the head and the pose
without the drawing's inner lines (a full line drawing made the faces look like dolls). The words: {prompt_start} (the
LoRA maker's trigger) + her look ({girl_Monika}-{girl_Yuri}) + {prompt_end} + {expression} + {look_extra}. The photo
starts from the drawing itself: {first_sigma} = 0.95, i.e. 95 % noise and 5 % drawing (ComfyUI's flow models start
from noise x sigma + drawing x (1 - sigma)). Less noise (0.93) leaves the school uniform; more (0.97) lets the hair
and pose go. LoRAs in {lora_stack}: Anything to Real Characters 2511 (drawing -> real person) + Lightning 4 steps.

**Stage 2 - only the clothes** ({scale2}-{decode2}). Picture 1 is stage 1's photo; the words are her clothes
({clothes_Monika}-{clothes_Yuri}) + {clothes_end} (remove the uniform, keep everything else). LoRAs in {lora_stack2}:
Lightning only. Then the background is removed and the photo is saved at the game's 960 x 960.

**The models** ({unet}-{vae}): the editor Qwen-Image-Edit 2511 (the model its LoRAs were made for), its word-reader
and developer, as in ComfyUI's own Qwen 2511 guide. All three LoRAs were added through Add LoRA (family Qwen).

**Page try:** {look} is one look (Sayori's words are joined in {join1}-{join5}); its face word is in {face_words}.
**The batch:** `workflow_tools\ddlc_lifelike_batch.py` (153 looks) reads these boxes from the SAVED workflow; each
look brings its own face word and extra words. Records: `logs\picture_conversion_2026-11-16\RECORD.md`."""


if __name__ == "__main__":
    main()
