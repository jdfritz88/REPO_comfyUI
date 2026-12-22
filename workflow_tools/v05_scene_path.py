r"""Adds the story scenes' own path to STEP 12 of the saved Freedom_SDXL_v05.json, IN PLACE (user, 2026-11-16: "Do the
35 scenes. The women in the 35 scenes must match the women in the 153 photos AND must exactly match the poses,
including legs arms thighs shoulders AND ESPECIALLY fingers AND MOST IMPORTANTLY expressions").

The scene path is a second row inside the STEP 12 frame, every box visible, wired and runnable on the page with one
try scene (input\ddlc_scene_try.png = natsuki_cg3_exp1_cake, input\ddlc_scene_try_keep.png its keep mask):

- stage 1, the person: the same chain as the looks (start from the drawing at 12's first_sigma, the drawing's outline
  as picture 2, the stage 1 LoRAs), with the scene words: start + her look + scene_end + the scene's pose words + her
  expression (the scene's face words in place of {face});
- stage 2, only the clothes: the clothing model (FreedomClothesMask, models\segformer_clothes) marks her clothes; the
  editor repaints only there (SetLatentNoiseMask), starting from scene_first_sigma2; another person's clothing (the
  keep mask) and her face, hair, arms and hands are never repainted; ImageCompositeMasked puts every other pixel back
  from stage 1;
- stage 3, the expression: FreedomFaceCrop cuts her face out of the photo and the drawing, enlarged; the editor
  paints her face into a blanked copy of the photo's face with the drawing's expression (scene_face_stage words);
  FreedomFacePaste puts it back through the face mask;
- 1280 x 720, a mode gate, Save Image (muted when built: unmute it with Ctrl+M to try the scene on the page; the 2a
  lock leaves a box you muted yourself alone).

ddlc_scenes_batch.py reads every setting from these boxes (properties.freedom_ddlc_role = scene_*). Then
v05_picture_conversion_layout.py lays STEP 12 out again (row 2 = these boxes) and gives the letters.
Backup before: _backups\scenes_exact_2026-11-16\Freedom_SDXL_v05.json
"""
import json
import os
import shutil
import sys

V05 = os.path.join(r"F:\Apps\freedom_system\REPO_comfyUI\user\default\workflows", "Freedom_SDXL_v05.json")
INPUT = r"F:\Apps\freedom_system\REPO_comfyUI\input"
FRAME, BODY = "#2a363b", "#3d3550"
sys.path.insert(0, os.path.dirname(__file__))
import ddlc_scenes_batch as sb  # noqa: E402  (the words chosen by the scene test)

TRY = "natsuki_cg3_exp1_cake"


def main():
    w = json.load(open(V05, encoding="utf-8"))
    roles = {n["properties"]["freedom_ddlc_role"]: n for n in w["nodes"]
             if isinstance(n.get("properties"), dict) and n["properties"].get("freedom_ddlc_role")}
    if "scene_clothes_mask" in roles:
        sys.exit("v05 already has the story scenes path - not run again.")
    byid = {n["id"]: n for n in w["nodes"]}
    scenes = {x["name"]: x for x in json.load(open(os.path.join(INPUT, "ddlc_scenes", "_index.json"), encoding="utf-8"))}
    t = scenes[TRY]
    shutil.copyfile(os.path.join(INPUT, "ddlc_scenes", t["file"]), os.path.join(INPUT, "ddlc_scene_try.png"))
    shutil.copyfile(os.path.join(INPUT, "ddlc_scenes", t["keep"]), os.path.join(INPUT, "ddlc_scene_try_keep.png"))
    order = [max(n.get("order", 0) for n in w["nodes"]) + 1]
    S = lambda nm: {"name": nm, "type": "STRING", "widget": {"name": nm}}
    I = lambda nm, ty: {"name": nm, "type": ty}

    def new(role, cls, title, size, widgets=(), inputs=(), outputs=()):
        w["last_node_id"] += 1
        n = {"id": w["last_node_id"], "type": cls, "pos": [0, 0], "size": list(size), "flags": {}, "order": order[0],
             "mode": 0, "inputs": [dict(i, link=None) for i in inputs],
             "outputs": [{"name": nm, "type": ty, "links": []} for nm, ty in outputs],
             "title": title, "properties": {"Node name for S&R": cls, "freedom_ddlc_role": role},
             "widgets_values": list(widgets), "color": FRAME, "bgcolor": BODY}
        order[0] += 1
        w["nodes"].append(n)
        roles[role] = n
        byid[n["id"]] = n
        return n

    def L(src, out_i, dst, in_name):
        s = roles[src] if isinstance(src, str) else src
        d = roles[dst] if isinstance(dst, str) else dst
        i = [x["name"] for x in d["inputs"]].index(in_name)
        assert not d["inputs"][i].get("link"), (dst, in_name)
        w["last_link_id"] += 1
        lid = w["last_link_id"]
        w["links"].append([lid, s["id"], out_i, d["id"], i, s["outputs"][out_i]["type"]])
        s["outputs"][out_i]["links"] = (s["outputs"][out_i].get("links") or []) + [lid]
        d["inputs"][i]["link"] = lid

    def text(role, title, value, h=200):
        return new(role, "PrimitiveStringMultiline", title, (650, h), [value], outputs=[("STRING", "STRING")])

    two = [S("string_a"), S("string_b")]

    def join(role, title, sep, a, b):
        new(role, "StringConcatenate", title, (600, 200), ["", "", sep], inputs=two, outputs=[("STRING", "STRING")])
        L(a, 0, role, "string_a")
        L(b, 0, role, "string_b")

    enc_in = [I("clip", "CLIP"), I("vae", "VAE"), I("image1", "IMAGE"), I("image2", "IMAGE"), I("image3", "IMAGE"),
              S("prompt")]
    seed = roles["noise"]["widgets_values"][0]

    # ---- the words ----
    roles["scene_end"]["widgets_values"] = [sb.SCENE_END_1]
    roles["scene_end"]["title"] = roles["scene_end"]["title"].replace(
        "Story scenes - instruction end (scene batch)", "Story scenes - stage 1 instruction end: copy the drawing exactly")
    text("scene_pose", "Story scenes - the try scene's pose words (the batch uses each scene's own)", t["pose_words"], 400)
    text("scene_face_words", "Story scenes - the try scene's face words, in place of {face} (the batch uses each "
         "scene's own)", t["face_words"], 200)
    text("scene_clothes_end", "Story scenes - stage 2 ending: remove the uniform, keep everything else",
         sb.SCENE_CLOTHES_END, 300)
    text("scene_face_stage", "Story scenes - stage 3 words: paint her face with the drawing's expression ({face} = the "
         "face words)", sb.FACE_STAGE, 350)
    new("scene_look", "LoadImage", "Story scenes - one scene to try on this page (the batch loads all 35)", (600, 500),
        ["ddlc_scene_try.png", "image"], outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")])
    new("scene_keep", "LoadImageMask", "Story scenes - another person's clothing, never repainted (white = keep; "
        "the batch loads each scene's own)", (600, 500), ["ddlc_scene_try_keep.png", "red", "image"],
        outputs=[("MASK", "MASK")])
    join("scene_join1", "start + her look (try: Natsuki)", " ", "prompt_start", "girl_Natsuki")
    join("scene_join2", "+ scene ending", ". ", "scene_join1", "scene_end")
    join("scene_join3", "+ the scene's pose", " ", "scene_join2", "scene_pose")
    new("scene_expr", "StringReplace", "her expression with the scene's face words in place of {face}", (600, 200),
        ["", "{face}", ""], inputs=[S("string"), S("replace")], outputs=[("STRING", "STRING")])
    L("expression", 0, "scene_expr", "string"); L("scene_face_words", 0, "scene_expr", "replace")
    join("scene_join4", "+ her expression  (= stage 1's instruction)", " ", "scene_join3", "scene_expr")
    join("scene_join5", "her clothes + stage 2 ending (try: Natsuki)", " ", "clothes_Natsuki", "scene_clothes_end")
    join("scene_join6", "+ the scene's pose", " ", "scene_join5", "scene_pose")
    join("scene_join7", "+ her expression  (= stage 2's instruction)", " ", "scene_join6", "scene_expr")
    new("scene_face_fill", "StringReplace", "stage 3 words with the face words in place of {face}", (600, 200),
        ["", "{face}", ""], inputs=[S("string"), S("replace")], outputs=[("STRING", "STRING")])
    L("scene_face_stage", 0, "scene_face_fill", "string"); L("scene_face_words", 0, "scene_face_fill", "replace")

    # ---- stage 1: the person (the drawing + its outline; shares 12's models, noise, sampler and first sigma) ----
    new("scene_scale_in", "FluxKontextImageScale", "Story scenes - picture 1: the drawing, fitted", (600, 100),
        inputs=[I("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    L("scene_look", 0, "scene_scale_in", "image")
    new("scene_outline_mask", "RemoveBackground", "Find the figures in the drawing", (600, 100),
        inputs=[I("bg_removal_model", "BACKGROUND_REMOVAL"), I("image", "IMAGE")], outputs=[("mask", "MASK")])
    L("bg_model", 0, "scene_outline_mask", "bg_removal_model"); L("scene_scale_in", 0, "scene_outline_mask", "image")
    new("scene_outline", "FreedomOutlineFromMask", "Picture 2: the figures' outer outline", (600, 150), [4],
        inputs=[I("mask", "MASK")], outputs=[("outline", "IMAGE")])
    L("scene_outline_mask", 0, "scene_outline", "mask")
    new("scene_outline_scale", "FluxKontextImageScale", "Fit picture 2", (600, 100), inputs=[I("image", "IMAGE")],
        outputs=[("IMAGE", "IMAGE")])
    L("scene_outline", 0, "scene_outline_scale", "image")
    new("scene_enc_pos", "TextEncodeQwenImageEditPlus", "Stage 1 instruction (scene)", (600, 250), [""],
        inputs=enc_in, outputs=[("CONDITIONING", "CONDITIONING")])
    new("scene_enc_neg", "TextEncodeQwenImageEditPlus", "Stage 1 what to avoid (empty)", (600, 250), [""],
        inputs=enc_in[:5], outputs=[("CONDITIONING", "CONDITIONING")])
    for enc in ("scene_enc_pos", "scene_enc_neg"):
        L("lora_stack", 1, enc, "clip"); L("vae", 0, enc, "vae"); L("scene_scale_in", 0, enc, "image1")
    L("scene_outline_scale", 0, "scene_enc_pos", "image2")
    L("scene_join4", 0, "scene_enc_pos", "prompt")
    for r, e in (("scene_ref_pos", "scene_enc_pos"), ("scene_ref_neg", "scene_enc_neg")):
        new(r, "FluxKontextMultiReferenceLatentMethod", "Reference method (blueprint)", (600, 100),
            ["index_timestep_zero"], inputs=[I("conditioning", "CONDITIONING")],
            outputs=[("CONDITIONING", "CONDITIONING")])
        L(e, 0, r, "conditioning")
    new("scene_encode", "VAEEncode", "The drawing -> canvas", (600, 100), inputs=[I("pixels", "IMAGE"), I("vae", "VAE")],
        outputs=[("LATENT", "LATENT")])
    L("scene_scale_in", 0, "scene_encode", "pixels"); L("vae", 0, "scene_encode", "vae")
    new("scene_guider", "CFGGuider", "Stage 1 guidance (scene; Lightning: CFG 1)", (600, 200), [1.0],
        inputs=[I("model", "MODEL"), I("positive", "CONDITIONING"), I("negative", "CONDITIONING")],
        outputs=[("GUIDER", "GUIDER")])
    L("cfgnorm", 0, "scene_guider", "model"); L("scene_ref_pos", 0, "scene_guider", "positive")
    L("scene_ref_neg", 0, "scene_guider", "negative")
    new("scene_sampler", "SamplerCustomAdvanced", "Stage 1: make the person (scene)", (600, 250),
        inputs=[I("noise", "NOISE"), I("guider", "GUIDER"), I("sampler", "SAMPLER"), I("sigmas", "SIGMAS"),
                I("latent_image", "LATENT")], outputs=[("output", "LATENT"), ("denoised_output", "LATENT")])
    L("noise", 0, "scene_sampler", "noise"); L("scene_guider", 0, "scene_sampler", "guider")
    L("sampler_select", 0, "scene_sampler", "sampler"); L("first_sigma", 0, "scene_sampler", "sigmas")
    L("scene_encode", 0, "scene_sampler", "latent_image")
    new("scene_decode", "VAEDecode", "Stage 1 photo (scene)", (600, 100), inputs=[I("samples", "LATENT"), I("vae", "VAE")],
        outputs=[("IMAGE", "IMAGE")])
    L("scene_sampler", 0, "scene_decode", "samples"); L("vae", 0, "scene_decode", "vae")

    # ---- stage 2: only her clothes, through the clothes mask ----
    new("scene_scale2", "FluxKontextImageScale", "Stage 2 picture 1: stage 1's photo", (600, 100),
        inputs=[I("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    L("scene_decode", 0, "scene_scale2", "image")
    new("scene_clothes_mask", "FreedomClothesMask", "Where her clothes are (the clothing model) - only there is "
        "repainted", (650, 300), [sb.CLOTHES_MODEL, sb.CLOTHES_GROW, True, True],
        inputs=[I("image", "IMAGE"), {"name": "keep", "type": "MASK", "shape": 7}], outputs=[("clothes_mask", "MASK")])
    L("scene_scale2", 0, "scene_clothes_mask", "image"); L("scene_keep", 0, "scene_clothes_mask", "keep")
    new("scene_enc2_pos", "TextEncodeQwenImageEditPlus", "Stage 2 instruction: only the clothes (scene)", (600, 250),
        [""], inputs=enc_in, outputs=[("CONDITIONING", "CONDITIONING")])
    new("scene_enc2_neg", "TextEncodeQwenImageEditPlus", "Stage 2 what to avoid (empty)", (600, 250), [""],
        inputs=enc_in[:5], outputs=[("CONDITIONING", "CONDITIONING")])
    for enc in ("scene_enc2_pos", "scene_enc2_neg"):
        L("lora_stack2", 1, enc, "clip"); L("vae", 0, enc, "vae"); L("scene_scale2", 0, enc, "image1")
    L("scene_join7", 0, "scene_enc2_pos", "prompt")
    for r, e in (("scene_ref2_pos", "scene_enc2_pos"), ("scene_ref2_neg", "scene_enc2_neg")):
        new(r, "FluxKontextMultiReferenceLatentMethod", "Reference method (blueprint)", (600, 100),
            ["index_timestep_zero"], inputs=[I("conditioning", "CONDITIONING")],
            outputs=[("CONDITIONING", "CONDITIONING")])
        L(e, 0, r, "conditioning")
    new("scene_encode2", "VAEEncode", "Stage 1 photo -> canvas", (600, 100),
        inputs=[I("pixels", "IMAGE"), I("vae", "VAE")], outputs=[("LATENT", "LATENT")])
    L("scene_scale2", 0, "scene_encode2", "pixels"); L("vae", 0, "scene_encode2", "vae")
    new("scene_noise_mask", "SetLatentNoiseMask", "Repaint only inside the clothes mask", (600, 100),
        inputs=[I("samples", "LATENT"), I("mask", "MASK")], outputs=[("LATENT", "LATENT")])
    L("scene_encode2", 0, "scene_noise_mask", "samples"); L("scene_clothes_mask", 0, "scene_noise_mask", "mask")
    new("scene_guider2", "CFGGuider", "Stage 2 guidance (Lightning: CFG 1)", (600, 200), [1.0],
        inputs=[I("model", "MODEL"), I("positive", "CONDITIONING"), I("negative", "CONDITIONING")],
        outputs=[("GUIDER", "GUIDER")])
    L("cfgnorm2", 0, "scene_guider2", "model"); L("scene_ref2_pos", 0, "scene_guider2", "positive")
    L("scene_ref2_neg", 0, "scene_guider2", "negative")
    new("scene_scheduler2", "BasicScheduler", "Stage 2 steps (Lightning: 4)", (600, 200), ["simple", 4, 1.0],
        inputs=[I("model", "MODEL")], outputs=[("SIGMAS", "SIGMAS")])
    L("cfgnorm2", 0, "scene_scheduler2", "model")
    new("scene_first_sigma2", "SetFirstSigma", "How much noise the new clothes start from (1.0 = all noise; less keeps "
        "more of her outline)", (600, 150), [1.0], inputs=[I("sigmas", "SIGMAS")], outputs=[("SIGMAS", "SIGMAS")])
    L("scene_scheduler2", 0, "scene_first_sigma2", "sigmas")
    new("scene_sampler2", "SamplerCustomAdvanced", "Stage 2: change only the clothes (scene)", (600, 250),
        inputs=[I("noise", "NOISE"), I("guider", "GUIDER"), I("sampler", "SAMPLER"), I("sigmas", "SIGMAS"),
                I("latent_image", "LATENT")], outputs=[("output", "LATENT"), ("denoised_output", "LATENT")])
    L("noise", 0, "scene_sampler2", "noise"); L("scene_guider2", 0, "scene_sampler2", "guider")
    L("sampler_select", 0, "scene_sampler2", "sampler"); L("scene_first_sigma2", 0, "scene_sampler2", "sigmas")
    L("scene_noise_mask", 0, "scene_sampler2", "latent_image")
    new("scene_decode2", "VAEDecode", "Stage 2 picture", (600, 100), inputs=[I("samples", "LATENT"), I("vae", "VAE")],
        outputs=[("IMAGE", "IMAGE")])
    L("scene_sampler2", 0, "scene_decode2", "samples"); L("vae", 0, "scene_decode2", "vae")
    new("scene_composite", "ImageCompositeMasked", "Her new clothes onto stage 1's photo - every other pixel stays",
        (600, 250), [0, 0, False], inputs=[I("destination", "IMAGE"), I("source", "IMAGE"), I("mask", "MASK")],
        outputs=[("IMAGE", "IMAGE")])
    L("scene_scale2", 0, "scene_composite", "destination"); L("scene_decode2", 0, "scene_composite", "source")
    L("scene_clothes_mask", 0, "scene_composite", "mask")

    # ---- stage 3: her expression from the drawing ----
    new("scene_face_crop", "FreedomFaceCrop", "Cut out her face (photo and drawing), enlarged", (650, 300),
        [sb.CLOTHES_MODEL, sb.FACE_CONTEXT, 1024, 12], inputs=[I("photo", "IMAGE"), I("drawing", "IMAGE")],
        outputs=[("photo_face", "IMAGE"), ("drawing_face", "IMAGE"), ("face_mask", "MASK"), ("crop", "FREEDOM_CROP"),
                 ("photo_face_blank", "IMAGE")])
    L("scene_composite", 0, "scene_face_crop", "photo"); L("scene_scale_in", 0, "scene_face_crop", "drawing")
    new("scene_face_pos", "TextEncodeQwenImageEditPlus", "Stage 3 instruction: her expression (picture 1 = her "
        "face blanked, picture 2 = the drawing's face)", (600, 250), [""], inputs=enc_in,
        outputs=[("CONDITIONING", "CONDITIONING")])
    new("scene_face_neg", "TextEncodeQwenImageEditPlus", "Stage 3 what to avoid (empty)", (600, 250), [""],
        inputs=enc_in[:5], outputs=[("CONDITIONING", "CONDITIONING")])
    for enc in ("scene_face_pos", "scene_face_neg"):
        L("lora_stack", 1, enc, "clip"); L("vae", 0, enc, "vae"); L("scene_face_crop", 4, enc, "image1")
    L("scene_face_crop", 1, "scene_face_pos", "image2"); L("scene_face_fill", 0, "scene_face_pos", "prompt")
    for r, e in (("scene_face_ref_pos", "scene_face_pos"), ("scene_face_ref_neg", "scene_face_neg")):
        new(r, "FluxKontextMultiReferenceLatentMethod", "Reference method (blueprint)", (600, 100),
            ["index_timestep_zero"], inputs=[I("conditioning", "CONDITIONING")],
            outputs=[("CONDITIONING", "CONDITIONING")])
        L(e, 0, r, "conditioning")
    new("scene_face_encode", "VAEEncode", "Her face -> canvas", (600, 100), inputs=[I("pixels", "IMAGE"), I("vae", "VAE")],
        outputs=[("LATENT", "LATENT")])
    L("scene_face_crop", 0, "scene_face_encode", "pixels"); L("vae", 0, "scene_face_encode", "vae")
    new("scene_face_noise_mask", "SetLatentNoiseMask", "Repaint only her face", (600, 100),
        inputs=[I("samples", "LATENT"), I("mask", "MASK")], outputs=[("LATENT", "LATENT")])
    L("scene_face_encode", 0, "scene_face_noise_mask", "samples"); L("scene_face_crop", 2, "scene_face_noise_mask", "mask")
    new("scene_face_sampler", "KSampler", "Stage 3: paint her expression (stage 1 LoRAs; 4 steps, CFG 1, full noise "
        "in the face)", (600, 500), [seed, "fixed", 4, 1.0, "euler", "simple", 1.0],
        inputs=[I("model", "MODEL"), I("positive", "CONDITIONING"), I("negative", "CONDITIONING"),
                I("latent_image", "LATENT")], outputs=[("LATENT", "LATENT")])
    L("cfgnorm", 0, "scene_face_sampler", "model"); L("scene_face_ref_pos", 0, "scene_face_sampler", "positive")
    L("scene_face_ref_neg", 0, "scene_face_sampler", "negative")
    L("scene_face_noise_mask", 0, "scene_face_sampler", "latent_image")
    new("scene_face_decode", "VAEDecode", "Her new face", (600, 100), inputs=[I("samples", "LATENT"), I("vae", "VAE")],
        outputs=[("IMAGE", "IMAGE")])
    L("scene_face_sampler", 0, "scene_face_decode", "samples"); L("vae", 0, "scene_face_decode", "vae")
    new("scene_face_paste", "FreedomFacePaste", "Put her new face back (soft edge)", (600, 200), [12],
        inputs=[I("photo", "IMAGE"), I("new_face", "IMAGE"), I("face_mask", "MASK"), I("crop", "FREEDOM_CROP")],
        outputs=[("IMAGE", "IMAGE")])
    L("scene_composite", 0, "scene_face_paste", "photo"); L("scene_face_decode", 0, "scene_face_paste", "new_face")
    L("scene_face_crop", 2, "scene_face_paste", "face_mask"); L("scene_face_crop", 3, "scene_face_paste", "crop")

    # ---- the end ----
    new("scene_scale_out", "ImageScale", "The game's scene size, 1280 x 720", (600, 200), ["lanczos", 1280, 720, "disabled"],
        inputs=[I("image", "IMAGE")], outputs=[("IMAGE", "IMAGE")])
    L("scene_face_paste", 0, "scene_scale_out", "image")
    gate_in = [{"name": "mode", "type": "COMBO", "widget": {"name": "mode"}}, {"name": "value", "type": "*", "shape": 7}]
    src = byid[24]
    assert src["type"] == "FreedomFaceSource"
    new("scene_gate", "FreedomModeGate", "Mode gate - runs only when STEP 2a is on picture_conversion", (600, 150),
        ["random_face", "picture conversion (STEP 12)"], inputs=gate_in, outputs=[("value", "*")])
    L(src, 0, "scene_gate", "mode"); L("scene_scale_out", 0, "scene_gate", "value")
    save = new("scene_save", "SaveImage", "Save the scene try (output\\ddlc_scene_try) - muted: Ctrl+M to try a scene",
               (600, 600), ["ddlc_scene_try/scene"], inputs=[I("images", "IMAGE")])
    L("scene_gate", 0, "scene_save", "images")
    save["mode"] = 2                       # muted by hand (no freedom_mode_lock), so the 2a lock leaves it muted
    # boxes in the STEP 12 frame follow 2a's lock like the others: v05 is saved in random_face, so STEP 12 is locked
    mode = src["widgets_values"][0]
    for r, n in roles.items():
        if r.startswith("scene_") and r not in ("scene_end", "scene_save") and n["mode"] == 0 and mode != "picture_conversion":
            n["mode"] = 2
            n["properties"]["freedom_mode_lock"] = True
    tmp = V05 + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(w, f, indent=2)
    os.replace(tmp, V05)
    print("added", sum(1 for r in roles if r.startswith("scene_")) - 1, "scene boxes; nodes", len(w["nodes"]))


if __name__ == "__main__":
    main()
