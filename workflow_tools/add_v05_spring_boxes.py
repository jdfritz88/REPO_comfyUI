"""Adds the spring fashion set to STEP 12 of Freedom_SDXL_v05 (STEP 2a's third choice, picture_conversion), in place.

User, 2026-11-23: "update the third node 2a recipe. I especially want to manually control the detail of spring fashion
so this needs to be a separate prompt box. I will manually click run to make it start. I want the workflow to look at
the existing fashion line up and build copies of each image AND ALL SCENES." Question 184 = 1: keep each finished
photo's own face, hair, hands and arms and repaint only her clothes.

What it adds (a new row at the bottom of the STEP 12 frame, which grows to hold it), letters 12ex-12ft:
- 12ex the spring note; 12ey "Run makes" (FreedomStep12Job): spring fashion set / one look try / one scene try;
- 12ez the spring mode gate; 12fa the spring source (the next fall picture not yet in the spring folder);
- 12fb-12fe each woman's spring clothes (empty: the user writes them); 12ff the spring ending; 12fg what to avoid;
- 12fh-12fk the Qwen-Image 2.1 editor, its cache, word reader and VAE (the settings of the grain fix: 1328, cfg 2.5);
- 12fl the clothes mask; 12fm the instruction; 12fn-12fo the starting picture and "repaint only the clothes";
- 12fp the repaint (KSampler, 25 steps, cfg 2.5, seed increments for each job); 12fq decode; 12fr-12fs the background
  finder (her new outline where the clothes changed shape); 12ft save.
It also wires the two existing STEP 12 gates (look try 12bk, scene try 12dz) to "Run makes", so a press of Run makes
only the chosen job. Every new box gets a hidden role tag (properties.freedom_ddlc_role), like the rest of STEP 12.

Run once:  python add_v05_spring_boxes.py   (refuses if the spring boxes are already there; backs up v05 first)
"""
import json
import os
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V05 = os.path.join(REPO, "user", "default", "workflows", "Freedom_SDXL_v05.json")
BACKUP = os.path.join(REPO, "_backups", "spring_step12_2026-11-23", "Freedom_SDXL_v05_before_spring.json")
DDLC = os.path.join(os.path.dirname(REPO), "REPO_ddlc")
COLOR, BG = "#2a363b", "#3d3550"

NOTE = """**STEP 12 - the spring fashion set** (added 2026-11-23)

**What it does:** it makes a spring copy of every picture in the Fashion Club line-up (`REPO_ddlc\\ddlc_assets_fashion_fall`):
each woman's photos, all 35 story scenes and the title-screen pictures. Each copy is saved under the same name in
`REPO_ddlc\\ddlc_assets_fashion_spring`, so the fall, spring and uniform sets match picture for picture.

**Only her clothes change.** The editor repaints only inside her clothes. Her face and expression, eyes, hair and bow,
arms, hands and fingers, her see-through outline, her place in the picture and the scene's room stay exactly as in the
finished fall picture. So none of the face, eye, hand or size fixes are needed again.

**How to use it:**
1. STEP 2a on **picture_conversion**.
2. **12ey "Run makes"** on **spring fashion set**.
3. Write each woman's spring clothes in **12fb-12fe** (for example "a pale yellow sundress with thin
   straps, under a light blue denim jacket"). Change these words whenever you like; the next Run uses what the boxes
   say then.
4. Press **Run** once. This is a batch: the page counts every picture of the source folder that is not yet in the
   spring folder and queues one job for each (like typing that number next to Run). Each new picture is saved in the
   spring folder under exactly the same name. You can stop at any time; the next Run goes on where it stopped.

**The batch checkbox in 12fa** ("batch_whole_folder") is checked from the start: every picture in the source folder.
Uncheck it for a short test first (3 photos of each woman, 2 scenes, 1 title picture), to look at an outfit before
the long run.

**Nothing is ever written over.** A picture already in the spring folder is left as it is. To make one again (for
example after changing her outfit words), take it out of the spring folder and press Run.

**The same outfit in every picture.** From the first spring photo saved of each woman, the recipe cuts out her
clothes alone and keeps them as her "outfit card". Every later picture of her is shown that card as "picture 2", so
her skirt length, colours and details stay the same. So look at her first photo before the long run (the short test
is for this). If you change her outfit words, the next photo saved with the new words makes a new card. The switch
"same_outfit_in_every_picture" in 12fa turns this off.

**Checks on every picture, and refused pictures.** A try is refused, and not saved, when:
- a feeling photo's skin comes out grainier than her limit (her base photos, the scenes and the title pictures are not
  held to the limit, the same rule as the DDLC session's grain check);
- white flecks are left on her (40 pixels or more);
- a new arm or hand shows: sleeves that came out shorter than in the fall photo, or a second hand beside her own.
  Her finished hands and arms are never repainted, so a newly painted arm or hand does not fit them;
- a scene has a blank white patch where the room should be.
Loose specks that hang in the air beside her are taken out by themselves.
A refused try goes to `logs\\ddlc_spring\\refused\\` and the picture is tried again with a new seed. Run queues some spare
jobs for this, so one press usually finishes the set. A picture refused 3 times is saved anyway, so the set is always
complete.

**After a run, open `logs\\ddlc_spring\\needs_a_look.txt`.** It lists every picture you should look at with your own
eyes and says why: a picture saved with a fault after 3 tries, or a fall photo that itself has small see-through dots
inside her body (the spring copy keeps those). Everything else is written down in `logs\\ddlc_spring\\run.log`.

**What the checks cannot see.** They measure grain, white flecks, new arms and hands, and blank white patches. They
cannot judge the look of the outfit: a hem that sticks out oddly, a pale line where new cloth meets old, an opening
between an arm and her body, a thin hanging ribbon of her bow that was painted over, a dent in a hem where the floor
showed between her legs in the fall photo (the room is never repainted), a thin line of the old hem at an ankle, a
bit of the old clothes under loose wisps of her hair, or a fault that was already in the fall photo (such as a hand
the fall photo does not show). Look through the finished set once.

**What the words can and cannot change:**
- They change everything she wears on her body: tops, jackets, dresses, skirts, trousers. Shorter, slimmer or wider
  clothes are fine: the editor paints bare skin where the old clothes were, and her see-through outline follows the
  new clothes.
- Her **shoes** and **hair accessories** stay as they are (they are not part of the clothes area).
- **Sleeves keep the length they have in the fall photo.** Write the same sleeve length her fall outfit has. Short
  sleeves where the fall photo has long ones are refused (see the checks above).
- Skin that is **bare now stays bare**: her arms and hands are never repainted, so long sleeves cannot cover an arm
  that is bare in the fall picture. A skirt can become trousers (her bare legs are part of the clothes area).
- Describe **one whole outfit** per woman, piece by piece, with colour, fabric and length. Plain, exact words give
  the best first photo, and that photo then sets her outfit for all the others.

**The special title pictures** are built without the editor, after her normal title pictures: the black-and-white
ghost pictures get the new clothes as solid black and bare skin as white, and the glitch picture is cut from the four
spring title pictures the same way the fall one was.

**Saving outfits for later:** box 12b (prompt templates) saves and loads the spring boxes with its Save as button.
On the phone page, one press of Run makes one picture."""

SPRING_END = ("Change only her clothes: she now wears {clothes}. Take off all of her old clothes completely: nothing of "
              "the old top, jacket, trousers or skirt is left, and where the new clothes do not cover her, her bare skin "
              "shows. Keep everything else in picture 1 exactly the same: "
              "her face and her facial expression, her eyes, eyebrows and mouth, her hair and every lock of hair, her "
              "bow and hair clips, her head tilt, her shoulders, arms, hands and every finger, her legs, any other "
              "person, the room and everything in it, the light and the framing. Her body keeps exactly the same size, "
              "shape and pose. Her sleeves keep exactly the length they have in picture 1, and her arms and hands stay "
              "exactly where they are. Where her bare skin shows, it has the same skin tone as her face, with the natural "
              "skin of a real photograph, not paler and not smoother. Real fabric with natural folds. Real photograph.")
NEG = ("oversharpened, grainy, noisy, harsh skin texture, visible pores, wrinkles, speckled skin, wiry hair, aged face, "
       "gaunt face, washed out, faded colors, the old clothes, a school uniform")


def main():
    w = json.load(open(V05, encoding="utf-8"))
    if any((n.get("properties") or {}).get("freedom_ddlc_role") == "spring_source" for n in w["nodes"]):
        sys.exit("The spring boxes are already in v05; nothing changed.")
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(V05, BACKUP)
    N = {n["id"]: n for n in w["nodes"]}
    role = {(n.get("properties") or {}).get("freedom_ddlc_role"): n for n in w["nodes"]}
    face = next(n for n in w["nodes"] if n["type"] == "FreedomFaceSource")
    nid = [w["last_node_id"]]
    lid = [w["last_link_id"]]
    order = [max(n.get("order", 0) for n in w["nodes"])]

    def node(letter, typ, label, r, pos, size, widgets, inputs=(), outputs=()):
        nid[0] += 1
        order[0] += 1
        n = {"id": nid[0], "type": typ, "pos": list(pos), "size": list(size), "flags": {}, "order": order[0],
             "mode": 2, "inputs": [dict(i, link=None) for i in inputs],
             "outputs": [{"name": o, "type": t, "links": []} for o, t in outputs],
             "title": f"STEP 12{letter}  -  {typ}  -  {label}",
             "properties": {"Node name for S&R": typ, "freedom_ddlc_role": r, "freedom_mode_lock": True},
             "widgets_values": widgets, "color": COLOR, "bgcolor": BG}
        w["nodes"].append(n)
        return n

    def link(a, aslot, b, bname):
        lid[0] += 1
        out = a["outputs"][aslot]
        inp = next(i for i in b["inputs"] if i["name"] == bname)
        if inp.get("link") is not None:           # an existing input being rewired
            old = inp["link"]
            w["links"] = [l for l in w["links"] if l[0] != old]
            for n in w["nodes"]:
                for o in n.get("outputs", []):
                    if o.get("links") and old in o["links"]:
                        o["links"].remove(old)
        inp["link"] = lid[0]
        out.setdefault("links", []).append(lid[0])
        w["links"].append([lid[0], a["id"], aslot, b["id"], b["inputs"].index(inp), inp.get("type") or out["type"]])

    S = lambda name: {"name": name, "type": "STRING"}                                        # noqa: E731
    y0, x = 17850, -50
    note = node("ex", "MarkdownNote", "Spring fashion set - read me first", "spring_note", (x, y0), (700, 1600), [NOTE])
    job = node("ey", "FreedomStep12Job", "Run makes (what one press of Run makes in STEP 12)", "step12_job",
               (750, y0), (700, 150), ["spring fashion set"], outputs=[("job", "STRING")])
    gate = node("ez", "FreedomModeGate", "Mode gate - the spring set runs only with 2a on picture_conversion and Run "
                "makes the spring fashion set", "gate_spring", (750, y0 + 250), (700, 200),
                ["random_face", "picture conversion: spring fashion set"],
                inputs=[{"name": "mode", "type": "COMBO", "widget": {"name": "mode"}},
                        {"name": "value", "type": "*", "shape": 7}, {"name": "step12_job", "type": "STRING", "shape": 7}],
                outputs=[("value", "*")])
    src = node("fa", "FreedomSpringSource", "Spring source - the next fall picture not yet in the spring folder",
               "spring_source", (750, y0 + 550), (700, 650),
               [os.path.join(DDLC, "ddlc_assets_fashion_fall"), os.path.join(DDLC, "ddlc_assets_fashion_spring"),
                True, 1328, True],
               inputs=[{"name": "go", "type": "*"}] + [S(f"{g}_spring") for g in ("monika", "sayori", "natsuki", "yuri")]
               + [S("spring_ending")],
               outputs=[("picture_1", "IMAGE"), ("keep", "MASK"), ("prompt", "STRING"), ("spring_item", "FREEDOM_SPRING"),
                        ("picture_2", "IMAGE"), ("cut_out", "BOOLEAN"),
                        ("also_repaint", "STRING")])
    boxes = {}
    for i, (letter, g) in enumerate((("fb", "Monika"), ("fc", "Sayori"), ("fd", "Natsuki"), ("fe", "Yuri"))):
        boxes[g] = node(letter, "PrimitiveStringMultiline", f"Spring fashion - {g}'s spring clothes (you write them)",
                        f"spring_{g}", (1550, y0 + i * 350), (700, 300), [""], outputs=[("STRING", "STRING")])
    end = node("ff", "PrimitiveStringMultiline", "Spring fashion - ending ({clothes} = her spring clothes)", "spring_end",
               (2350, y0), (700, 500), [SPRING_END], outputs=[("STRING", "STRING")])
    neg = node("fg", "PrimitiveStringMultiline", "Spring fashion - what to avoid", "spring_negative",
               (2350, y0 + 600), (700, 250), [NEG], outputs=[("STRING", "STRING")])
    unet = node("fh", "UNETLoader", "Spring editor: Qwen-Image 2.1 edit (the grain-fix settings)", "spring_unet",
                (3150, y0), (700, 150), ["qwen_image_2.1_int8_convrot.safetensors", "default"],
                outputs=[("MODEL", "MODEL")])
    cache = node("fi", "QwenImage21Cache", "Spring editor cache (lossless default)", "spring_cache", (3150, y0 + 250),
                 (700, 150), ["auto", "default"], inputs=[{"name": "model", "type": "MODEL"}], outputs=[("MODEL", "MODEL")])
    clip = node("fj", "CLIPLoader", "Spring word reader", "spring_clip", (3150, y0 + 500), (700, 150),
                ["qwen3vl_8b_int8_convrot.safetensors", "qwen_image", "default"], outputs=[("CLIP", "CLIP")])
    vae = node("fk", "VAELoader", "Spring VAE", "spring_vae", (3150, y0 + 750), (700, 100),
               ["qwen_image_2.1_vae_bf16.safetensors"], outputs=[("VAE", "VAE")])
    mask = node("fl", "FreedomClothesMask", "Spring: where her clothes are - only there is repainted (face, hair, arms "
                "and hands never)", "spring_clothes_mask", (3950, y0), (700, 400),
                ["segformer_b2_clothes", 16, True, True, "", True, 1.0, 96, 16],
                inputs=[{"name": "image", "type": "IMAGE"},
                        {"name": "also_repaint", "type": "STRING", "widget": {"name": "also_repaint"}},
                        {"name": "keep", "type": "MASK", "shape": 7}, {"name": "cut_out", "type": "BOOLEAN", "shape": 7}],
                outputs=[("clothes_mask", "MASK"), ("sampler_mask", "MASK")])
    enc = node("fm", "TextEncodeQwenImage21", "Spring instruction (picture 1 = the fall picture at working size, picture 2 = her outfit card; resolution 0 = each at its own size)",
               "spring_encode", (3950, y0 + 500), (700, 350), ["", "", 0],
               inputs=[{"name": "clip", "type": "CLIP"},
                       {"name": "prompt", "type": "STRING", "widget": {"name": "prompt"}},
                       {"name": "negative_prompt", "type": "STRING", "widget": {"name": "negative_prompt"}},
                       {"name": "images.image_1", "type": "IMAGE", "shape": 7},
                       {"name": "images.image_2", "type": "IMAGE", "shape": 7},
                       {"name": "vae", "type": "VAE", "shape": 7}],
               outputs=[("positive", "CONDITIONING"), ("negative", "CONDITIONING"), ("latent", "LATENT")])
    venc = node("fn", "VAEEncode", "Spring: the fall picture -> canvas", "spring_vae_encode", (4750, y0), (700, 100),
                [], inputs=[{"name": "pixels", "type": "IMAGE"}, {"name": "vae", "type": "VAE"}],
                outputs=[("LATENT", "LATENT")])
    nmask = node("fo", "SetLatentNoiseMask", "Spring: repaint only inside her clothes", "spring_noise_mask",
                 (4750, y0 + 200), (700, 100), [], inputs=[{"name": "samples", "type": "LATENT"},
                                                           {"name": "mask", "type": "MASK"}],
                 outputs=[("LATENT", "LATENT")])
    ks = node("fp", "KSampler", "Spring: paint the new clothes (25 steps, cfg 2.5; the seed moves on for each job)",
              "spring_sampler", (4750, y0 + 400), (700, 550), [20261123, "increment", 25, 2.5, "euler", "simple", 1.0],
              inputs=[{"name": "model", "type": "MODEL"}, {"name": "positive", "type": "CONDITIONING"},
                      {"name": "negative", "type": "CONDITIONING"}, {"name": "latent_image", "type": "LATENT"}],
              outputs=[("LATENT", "LATENT")])
    dec = node("fq", "VAEDecode", "Spring: the repainted picture", "spring_decode", (5550, y0), (700, 100), [],
               inputs=[{"name": "samples", "type": "LATENT"}, {"name": "vae", "type": "VAE"}],
               outputs=[("IMAGE", "IMAGE")])
    bgm = node("fr", "LoadBackgroundRemovalModel", "Spring: background finder (BiRefNet)", "spring_bg_model",
               (5550, y0 + 200), (700, 100), ["birefnet.safetensors"], outputs=[("bg_model", "BACKGROUND_REMOVAL")])
    bg = node("fs", "RemoveBackground", "Spring: her outline in the repainted picture (so no white edge is left "
              "where the new clothes are slimmer)", "spring_outline", (5550, y0 + 400), (700, 100), [],
              inputs=[{"name": "bg_removal_model", "type": "BACKGROUND_REMOVAL"}, {"name": "image", "type": "IMAGE"}],
              outputs=[("mask", "MASK")])
    save = node("ft", "FreedomSpringSave", "Spring: new clothes onto the fall picture, saved under the same name",
                "spring_save", (5550, y0 + 600), (700, 300), [3, True],
                inputs=[{"name": "repainted", "type": "IMAGE"}, {"name": "clothes_mask", "type": "MASK"},
                        {"name": "spring_item", "type": "FREEDOM_SPRING"}, {"name": "new_outline", "type": "MASK"}])

    link(face, 0, gate, "mode")
    link(job, 0, gate, "value")
    link(job, 0, gate, "step12_job")
    link(gate, 0, src, "go")
    for g, b in boxes.items():
        link(b, 0, src, f"{g.lower()}_spring")
    link(end, 0, src, "spring_ending")
    link(unet, 0, cache, "model")
    link(src, 0, mask, "image")
    link(src, 1, mask, "keep")
    link(src, 5, mask, "cut_out")
    link(src, 6, mask, "also_repaint")
    link(clip, 0, enc, "clip")
    link(src, 2, enc, "prompt")
    link(neg, 0, enc, "negative_prompt")
    link(src, 0, enc, "images.image_1")
    link(src, 4, enc, "images.image_2")
    link(vae, 0, enc, "vae")
    link(src, 0, venc, "pixels")
    link(vae, 0, venc, "vae")
    link(venc, 0, nmask, "samples")
    link(mask, 1, nmask, "mask")          # whole editor squares; the save box takes the exact area (output 0)
    link(cache, 0, ks, "model")
    link(enc, 0, ks, "positive")
    link(enc, 1, ks, "negative")
    link(nmask, 0, ks, "latent_image")
    link(ks, 0, dec, "samples")
    link(vae, 0, dec, "vae")
    link(dec, 0, save, "repainted")
    link(mask, 0, save, "clothes_mask")
    link(src, 3, save, "spring_item")
    link(bgm, 0, bg, "bg_removal_model")
    link(dec, 0, bg, "image")
    link(bg, 0, save, "new_outline")

    # the two existing STEP 12 paths answer to "Run makes" too
    for r, path in (("gate_pc", "picture conversion: one look try"), ("scene_gate", "picture conversion: one scene try")):
        g = role[r]
        g["widgets_values"][1] = path
        g["inputs"].append({"name": "step12_job", "type": "STRING", "shape": 7, "link": None})
        link(job, 0, g, "step12_job")

    grp = next(g for g in w["groups"] if g["title"].startswith("STEP 12"))
    gx, gy, gw, gh = grp["bounding"]
    grp["bounding"] = [gx, gy, gw, max(gh, y0 + 1700 - gy)]
    w["last_node_id"], w["last_link_id"] = nid[0], lid[0]
    tmp = V05 + ".tmp"
    json.dump(w, open(tmp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    os.replace(tmp, V05)
    print(f"added {nid[0] - max(N)} boxes (ids {max(N) + 1}-{nid[0]}), links up to {lid[0]}; STEP 12 frame now "
          f"{grp['bounding']}; backup {BACKUP}")


if __name__ == "__main__":
    main()
