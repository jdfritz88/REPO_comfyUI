"""Builds Freedom_SDXL_v05.json = Freedom_SDXL_v04.json + STEP 12 (DDLC lifelike batch).

User, 2026-11-16: "take the current comfyui workflow04 and create 05. YES this will be new work flow" and
"Make sure the setup shows in the new 05 workflow so I can make corrections later."
v04 is copied unchanged; only STEP 12 is added, to the right of everything else (the phone page orders boxes
left to right). Every STEP 12 box carries its letter (repo rule) and a hidden role tag
(properties.freedom_ddlc_role) that ddlc_lifelike_batch.py uses to read the settings, so moving or
re-lettering a box doesn't break the batch.
Run once: python make_v05_ddlc_lifelike.py   (refuses to write over an existing v05)
"""
import copy
import json
import os
import sys

WF = r"F:\Apps\freedom_system\REPO_comfyUI\user\default\workflows"
SRC = os.path.join(WF, "Freedom_SDXL_v04.json")
DST = os.path.join(WF, "Freedom_SDXL_v05.json")

BODY = "#3d3550"     # this group's body colour; title bars #2a363b like every v04 box
TITLE = "#2a363b"

NOTE = """**STEP 12 - DDLC lifelike batch** (added 2026-11-16, for the Doki Doki AI Club demo)

Turns each of the demo's **153 character looks** (every face of Monika, Sayori, Natsuki and Yuri in every pose) into a **lifelike photo in modern everyday adult clothes**, with a **see-through background**, 960 x 960 PNG like the game's own pictures. The game then shows these photos instead of the drawings, and a copy of each goes to `F:\\Chest\\DDLC\\assets`.

**How it works, left to right**
- **{prompt_start}-{expression} - the words.** The instruction is: {prompt_start} (start) + that girl's look ({girl_Monika} Monika, {girl_Sayori} Sayori, {girl_Natsuki} Natsuki, {girl_Yuri} Yuri) + {prompt_end} (end) + {expression} (her expression: the batch puts each look's face word, such as "embarrassed", in place of {{face}}). Change a girl's clothes or hair words in her box. Keep "change the picture 1 to realistic photograph," at the start: it is the LoRA maker's own wording.
- **{look} - one look** to try on this page (starts as Sayori, relaxed, embarrassed: `input\\ddlc_look_try.png`). The 153 looks are in `input\\ddlc_looks\\` (made from the game's own pieces). This page's list only shows pictures that sit directly in `input`, so to try another look, use this box's upload button and pick it from `input\\ddlc_looks\\`. {join1} and {join2} join the words for this page try (Sayori's box; the batch uses each look's own girl and adds {expression}).
- **{unet}-{vae} - the models.** {unet} Qwen-Image-Edit 2511 (the editor), **{lora_real} Anything2Real 2601 A** (LoRA that turns illustrations into photos; maker: strength 1 to 0.75), **{lora_fast} Lightning 4-step** (speed LoRA: about 1 minute a picture instead of about 9).
- **{sampler} - the painting dial.** With {lora_fast} on: 4 steps, CFG 1. With {lora_fast} bypassed (Ctrl+B): 40 steps, CFG 4 (ComfyUI's own Qwen 2511 table).
- **{bg_model}-{bg_join} - see-through background** (ComfyUI's own "Remove Background (BiRefNet)" blueprint), then **{save}** saves.

**To try one look on this page:** pick it in {look}, right-click {save} and choose "Queue Selected Output Nodes" (Run would also run STEPS 1-11).

**To run all 153:** save this workflow, then run `workflow_tools\\ddlc_lifelike_batch.py` with ComfyUI's Python. It reads the settings from THIS STEP (saved file), so your corrections here are used. Add `--skip-done` to make only the missing ones. Record: `logs\\ddlc_lifelike_2026-11-16\\`."""

GIRLS = {
    "Monika": "a real woman in her twenties with long coral-brown hair in a high ponytail tied with a white bow and "
              "green eyes, wearing modern everyday clothes: a cream knit sweater and dark blue jeans",
    "Sayori": "a real woman in her twenties with short strawberry-blonde hair with a red bow and blue eyes, wearing "
              "modern everyday clothes: a light blue hoodie and light wash jeans",
    "Natsuki": "a real woman in her twenties with short pink hair with red hair clips and pink eyes, wearing modern "
               "everyday clothes: a pink t-shirt under an open denim jacket and black jeans",
    "Yuri": "a real woman in her twenties with long straight dark purple hair with purple hair clips and purple eyes, "
            "wearing modern everyday clothes: a long burgundy cardigan over a black top and dark trousers",
}
START = "change the picture 1 to realistic photograph,"
EXPRESSION = "Her facial expression: {face}, exactly as in picture 1."
END = ("Keep the same pose, the same framing and the same facial expression as picture 1. Real skin, real hair, "
       "natural soft daylight, plain white studio background. Show exactly one woman in the picture.")


def main():
    if os.path.exists(DST):
        sys.exit(f"{DST} already exists - not written over.")
    w = json.load(open(SRC, encoding="utf-8"))
    w = copy.deepcopy(w)
    nid = [w["last_node_id"]]
    lid = [w["last_link_id"]]
    order = [max(n.get("order", 0) for n in w["nodes"]) + 1]
    made = {}

    letters = []

    def next_letter():
        i = len(letters)
        s = "abcdefghijklmnopqrstuvwxyz"
        letters.append(s[i] if i < 26 else s[i // 26 - 1] + s[i % 26])
        return letters[-1]

    def node(role, _old_letter, ntype, label, pos, size, widgets=None, inputs=(), outputs=(), mode=0):
        letter = next_letter()
        nid[0] += 1
        n = {"id": nid[0], "type": ntype, "pos": list(pos), "size": list(size), "flags": {"collapsed": False},
             "order": order[0], "mode": mode,
             "inputs": [dict(i, link=None) for i in inputs],
             "outputs": [{"name": o, "type": t, "links": []} for o, t in outputs],
             "title": f"STEP 12{letter}  -  {ntype}  -  {label}" if ntype != "MarkdownNote" else f"STEP 12{letter} - {label}",
             "properties": {"Node name for S&R": ntype, "freedom_ddlc_role": role},
             "widgets_values": widgets if widgets is not None else [],
             "color": TITLE, "bgcolor": BODY}
        order[0] += 1
        w["nodes"].append(n)
        made[role] = n
        n["_letter"] = letter
        return n

    def link(src_role, out_i, dst_role, in_name):
        s, d = made[src_role], made[dst_role]
        lid[0] += 1
        t = s["outputs"][out_i]["type"]
        s["outputs"][out_i]["links"].append(lid[0])
        for i in d["inputs"]:
            if i["name"] == in_name:
                i["link"] = lid[0]
                break
        else:
            raise KeyError(f"{dst_role} has no input {in_name}")
        w["links"].append([lid[0], s["id"], out_i, d["id"], [x["name"] for x in d["inputs"]].index(in_name), t])

    X = 20150
    S = lambda n: {"name": n, "type": "STRING", "widget": {"name": n}}
    # column 1: the description
    node("note", "a", "MarkdownNote", "DDLC lifelike batch - read me first", (X, 100), (700, 1150), [NOTE])
    # column 2: the words
    x = X + 750
    node("prompt_start", "b", "PrimitiveStringMultiline", "Instruction start (the LoRA maker's words)", (x, 100), (650, 140),
         [START], outputs=[("STRING", "STRING")])
    for i, (g, letter) in enumerate(zip(GIRLS, "cdef")):
        node("girl_" + g, letter, "PrimitiveStringMultiline", f"{g}'s look (hair, eyes, clothes)", (x, 290 + i * 230),
             (650, 190), [GIRLS[g]], outputs=[("STRING", "STRING")])
    node("prompt_end", "g", "PrimitiveStringMultiline", "Instruction end (same for every look)", (x, 1220), (650, 160),
         [END], outputs=[("STRING", "STRING")])
    node("expression", "", "PrimitiveStringMultiline", "Her expression - the batch puts each look's face word in place of {face}",
         (x, 1430), (650, 140), [EXPRESSION], outputs=[("STRING", "STRING")])
    # column 3: one look to try + joining the words
    x += 700
    node("look", "h", "LoadImage", "One look to try on this page (the batch loads all 153)", (x, 100), (600, 700),
         ["ddlc_look_try.png", "image"], inputs=[],
         outputs=[("IMAGE", "IMAGE"), ("MASK", "MASK")])
    node("join1", "i", "StringConcatenate", "start + her look (page try only; the batch picks each look's girl)",
         (x, 850), (600, 180), ["", "", " "], inputs=[S("string_a"), S("string_b")], outputs=[("STRING", "STRING")])
    node("join2", "j", "StringConcatenate", "+ end", (x, 1080), (600, 180), ["", "", ". "],
         inputs=[S("string_a"), S("string_b")], outputs=[("STRING", "STRING")])
    # column 4: models
    x += 650
    node("unet", "k", "UnetLoaderGGUF", "The editor: Qwen-Image-Edit 2511", (x, 100), (600, 90),
         ["qwen-image-edit-2511-Q4_K_M.gguf"], outputs=[("MODEL", "MODEL")])
    node("lora_real", "l", "LoraLoaderModelOnly", "Anything2Real 2601 A (illustration -> photo)", (x, 240), (600, 120),
         ["qwen_image_edit_2511\\anything2real_2601_A_final_patched.safetensors", 1.0],
         inputs=[{"name": "model", "type": "MODEL"}], outputs=[("MODEL", "MODEL")])
    node("lora_fast", "m", "LoraLoaderModelOnly", "Lightning 4 steps (speed; Ctrl+B to bypass)", (x, 410), (600, 120),
         ["qwen_image_edit_2511\\Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors", 1.0],
         inputs=[{"name": "model", "type": "MODEL"}], outputs=[("MODEL", "MODEL")])
    node("shift", "n", "ModelSamplingAuraFlow", "shift (ComfyUI's Qwen 2511 blueprint: 3.1)", (x, 580), (600, 90), [3.1],
         inputs=[{"name": "model", "type": "MODEL"}], outputs=[("MODEL", "MODEL")])
    node("cfgnorm", "o", "CFGNorm", "CFG norm (blueprint: 1)", (x, 720), (600, 110), [1.0, False],
         inputs=[{"name": "model", "type": "MODEL"}], outputs=[("patched_model", "MODEL")])
    node("clip", "p", "CLIPLoader", "Its word-reader", (x, 880), (600, 130),
         ["qwen_2.5_vl_7b_fp8_scaled.safetensors", "qwen_image", "default"], outputs=[("CLIP", "CLIP")])
    node("vae", "q", "VAELoader", "Its developer", (x, 1060), (600, 90), ["qwen_image_vae.safetensors"],
         outputs=[("VAE", "VAE")])
    # column 5: the instruction
    x += 650
    node("scale_in", "r", "FluxKontextImageScale", "Fit the look to the editor's size", (x, 100), (600, 80),
         inputs=[{"name": "image", "type": "IMAGE"}], outputs=[("IMAGE", "IMAGE")])
    enc_in = [{"name": "clip", "type": "CLIP"}, {"name": "vae", "type": "VAE"}, {"name": "image1", "type": "IMAGE"},
              {"name": "image2", "type": "IMAGE"}, {"name": "image3", "type": "IMAGE"}, S("prompt")]
    node("enc_pos", "s", "TextEncodeQwenImageEditPlus", "The instruction (filled from 12b-12g)", (x, 230), (600, 200),
         [""], inputs=enc_in, outputs=[("CONDITIONING", "CONDITIONING")])
    node("enc_neg", "t", "TextEncodeQwenImageEditPlus", "What to avoid (empty, as in the blueprint)", (x, 480), (600, 200),
         [""], inputs=[i for i in enc_in if i["name"] != "prompt"] + [{"name": "prompt", "type": "STRING",
                                                                       "widget": {"name": "prompt"}}],
         outputs=[("CONDITIONING", "CONDITIONING")])
    made["enc_neg"]["inputs"] = [i for i in made["enc_neg"]["inputs"] if i["name"] != "prompt"]
    made["enc_neg"]["widgets_values"] = [""]
    made["enc_pos"]["inputs"] = [i for i in made["enc_pos"]["inputs"]]
    node("ref_pos", "u", "FluxKontextMultiReferenceLatentMethod", "Reference method (blueprint)", (x, 730), (600, 90),
         ["index_timestep_zero"], inputs=[{"name": "conditioning", "type": "CONDITIONING"}],
         outputs=[("CONDITIONING", "CONDITIONING")])
    node("ref_neg", "v", "FluxKontextMultiReferenceLatentMethod", "Reference method (blueprint)", (x, 870), (600, 90),
         ["index_timestep_zero"], inputs=[{"name": "conditioning", "type": "CONDITIONING"}],
         outputs=[("CONDITIONING", "CONDITIONING")])
    node("encode", "w", "VAEEncode", "Look -> canvas", (x, 1010), (600, 80),
         inputs=[{"name": "pixels", "type": "IMAGE"}, {"name": "vae", "type": "VAE"}], outputs=[("LATENT", "LATENT")])
    # column 6: painting
    x += 650
    node("sampler", "x", "KSampler", "Make the photo (Lightning: 4 steps CFG 1; without: 40 steps CFG 4)", (x, 100),
         (600, 480), [20261116, "fixed", 4, 1.0, "euler", "simple", 1.0],
         inputs=[{"name": "model", "type": "MODEL"}, {"name": "positive", "type": "CONDITIONING"},
                 {"name": "negative", "type": "CONDITIONING"}, {"name": "latent_image", "type": "LATENT"}],
         outputs=[("LATENT", "LATENT")])
    node("decode", "y", "VAEDecode", "Develop", (x, 630), (600, 80),
         inputs=[{"name": "samples", "type": "LATENT"}, {"name": "vae", "type": "VAE"}], outputs=[("IMAGE", "IMAGE")])
    node("scale_out", "z", "ImageScale", "Back to the game's size, 960 x 960", (x, 760), (600, 170),
         ["lanczos", 960, 960, "disabled"], inputs=[{"name": "image", "type": "IMAGE"}], outputs=[("IMAGE", "IMAGE")])
    # column 7: background + save
    x += 650
    node("bg_model", "aa", "LoadBackgroundRemovalModel", "Background finder (BiRefNet)", (x, 100), (600, 90),
         ["birefnet.safetensors"], outputs=[("bg_model", "BACKGROUND_REMOVAL")])
    node("bg_mask", "ab", "RemoveBackground", "Find her (mask)", (x, 240), (600, 80),
         inputs=[{"name": "bg_removal_model", "type": "BACKGROUND_REMOVAL"}, {"name": "image", "type": "IMAGE"}],
         outputs=[("mask", "MASK")])
    node("bg_invert", "ac", "InvertMask", "Flip the mask (as in ComfyUI's blueprint)", (x, 370), (600, 80),
         inputs=[{"name": "mask", "type": "MASK"}], outputs=[("MASK", "MASK")])
    node("bg_join", "ad", "JoinImageWithAlpha", "See-through background", (x, 500), (600, 80),
         inputs=[{"name": "image", "type": "IMAGE"}, {"name": "alpha", "type": "MASK"}], outputs=[("IMAGE", "IMAGE")])
    node("save", "ae", "SaveImage", "Save the try (output\\ddlc_lifelike_try)", (x, 630), (600, 700),
         ["ddlc_lifelike_try/look"], inputs=[{"name": "images", "type": "IMAGE"}])

    link("prompt_start", 0, "join1", "string_a")
    link("girl_Sayori", 0, "join1", "string_b")
    link("join1", 0, "join2", "string_a")
    link("prompt_end", 0, "join2", "string_b")
    link("join2", 0, "enc_pos", "prompt")
    link("unet", 0, "lora_real", "model")
    link("lora_real", 0, "lora_fast", "model")
    link("lora_fast", 0, "shift", "model")
    link("shift", 0, "cfgnorm", "model")
    link("look", 0, "scale_in", "image")
    for enc in ("enc_pos", "enc_neg"):
        link("clip", 0, enc, "clip")
        link("vae", 0, enc, "vae")
        link("scale_in", 0, enc, "image1")
    link("enc_pos", 0, "ref_pos", "conditioning")
    link("enc_neg", 0, "ref_neg", "conditioning")
    link("scale_in", 0, "encode", "pixels")
    link("vae", 0, "encode", "vae")
    link("cfgnorm", 0, "sampler", "model")
    link("ref_pos", 0, "sampler", "positive")
    link("ref_neg", 0, "sampler", "negative")
    link("encode", 0, "sampler", "latent_image")
    link("sampler", 0, "decode", "samples")
    link("vae", 0, "decode", "vae")
    link("decode", 0, "scale_out", "image")
    link("bg_model", 0, "bg_mask", "bg_removal_model")
    link("scale_out", 0, "bg_mask", "image")
    link("bg_mask", 0, "bg_invert", "mask")
    link("scale_out", 0, "bg_join", "image")
    link("bg_invert", 0, "bg_join", "alpha")
    link("bg_join", 0, "save", "images")

    L = {r: "12" + n.pop("_letter") for r, n in made.items()}
    made["note"]["widgets_values"] = [NOTE.format(**{k: v for k, v in L.items()})]
    w["last_node_id"] = nid[0]
    w["last_link_id"] = lid[0]
    w["groups"].append({"id": max(g.get("id", 0) for g in w["groups"]) + 1, "title": "STEP 12 - DDLC lifelike batch",
                        "bounding": [X - 50, 0, x + 650 - X + 50, 1650], "color": BODY, "flags": {}})
    w.setdefault("extra", {})["freedom_note"] = (
        "v05 = v04 + STEP 12 (DDLC lifelike batch), built 2026-11-16 by workflow_tools/make_v05_ddlc_lifelike.py "
        "(record logs/ddlc_lifelike_2026-11-16/).")
    tmp = DST + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(w, f, indent=2)
    os.replace(tmp, DST)
    print(f"written {DST}: {len(made)} STEP 12 boxes, nodes {len(w['nodes'])}, links {len(w['links'])}")


if __name__ == "__main__":
    main()
