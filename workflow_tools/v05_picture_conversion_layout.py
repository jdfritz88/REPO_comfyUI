r"""Lays STEP 12 of the saved Freedom_SDXL_v05.json out again with the sizes the boxes really have on the page
(v05 has v04's card look, which draws boxes larger than the size stored in the file; measured 2026-11-16 in
ComfyUI, kept in v05_picture_conversion_sizes.json). Reading order, columns, 50 px between boxes, positions and sizes
on multiples of 50 (ComfyUI's snap to grid), so no two boxes overlap. Letters are given again top to bottom, left to
right. Only STEP 12's boxes and frame change.
"""
import json, os, re, string
HERE = os.path.dirname(__file__)
V05 = os.path.join(r"F:\Apps\freedom_system\REPO_comfyUI\user\default\workflows", "Freedom_SDXL_v05.json")
GIRLS = ("Monika", "Sayori", "Natsuki", "Yuri")
COLS = [["note", "templates"],
        ["prompt_start"] + ["girl_" + g for g in GIRLS] + ["prompt_end", "expression", "face_words", "look_extra"],
        ["clothes_" + g for g in GIRLS] + ["clothes_end"],
        ["look", "join1", "join2", "expr_fill", "join3", "join4", "join5", "join6"],
        ["unet", "clip", "vae", "lora_stack", "shift", "cfgnorm"],
        ["lora_stack2", "shift2", "cfgnorm2"],
        ["scale_in", "bg_model", "outline_mask", "outline", "outline_scale", "enc_pos", "enc_neg", "ref_pos",
         "ref_neg", "encode"],
        ["noise", "guider", "sampler_select", "scheduler", "first_sigma", "sampler", "decode"],
        ["scale2", "enc2_pos", "enc2_neg", "ref2_pos", "ref2_neg", "encode2", "sampler2", "decode2"],
        ["scale_out", "bg_mask", "bg_invert", "bg_join", "gate_pc", "save"]]
# row 2: the story scenes' own path (v05_scene_path.py, 2026-11-16), under row 1 in the same frame
SCENE_COLS = [["scene_end", "scene_pose", "scene_face_words", "scene_clothes_end", "scene_face_stage"],
              ["scene_look", "scene_keep", "scene_join1", "scene_join2", "scene_join3", "scene_expr", "scene_join4"],
              ["scene_join5", "scene_join6", "scene_join7", "scene_face_fill"],
              ["scene_scale_in", "scene_outline_mask", "scene_outline", "scene_outline_scale", "scene_enc_pos",
               "scene_enc_neg", "scene_ref_pos", "scene_ref_neg", "scene_encode"],
              ["scene_guider", "scene_sampler", "scene_decode"],
              ["scene_scale2", "scene_clothes_mask", "scene_enc2_pos", "scene_enc2_neg", "scene_ref2_pos",
               "scene_ref2_neg", "scene_encode2", "scene_noise_mask"],
              ["scene_guider2", "scene_scheduler2", "scene_first_sigma2", "scene_sampler2", "scene_decode2",
               "scene_composite"],
              ["scene_face_crop", "scene_face_pos", "scene_face_neg", "scene_face_ref_pos", "scene_face_ref_neg",
               "scene_face_encode", "scene_face_noise_mask"],
              ["scene_face_sampler", "scene_face_decode", "scene_face_paste"],
              ["scene_ear_stage", "scene_face_extra", "scene_ear_crop"],
              ["scene_ear_pos", "scene_ear_neg", "scene_ear_ref_pos", "scene_ear_ref_neg", "scene_ear_encode",
               "scene_ear_noise_mask"],
              ["scene_ear_sampler", "scene_ear_decode", "scene_ear_paste"],
              ["scene_scale_out", "scene_gate", "scene_save"]]
# row 3: the last stage, make the hair smaller (v05_hair_stage.py, 2026-11-17)
HAIR_COLS = [["hair_sizes", "hair_look_words", "hair_scene_words"], ["hair_try", "hair_shrink"],
             ["hair_pos", "hair_neg", "hair_ref_pos", "hair_ref_neg"], ["hair_encode", "hair_noise_mask", "hair_sampler",
             "hair_decode"], ["hair_composite", "hair_on_grey", "hair_bg", "hair_bg_invert"],
             ["hair_mask_keep", "hair_mask_new", "hair_mask_join", "hair_join", "hair_save"]]
X0, TITLE = 20150, 50          # a box's title bar sits above its position; leave room for it
up = lambda v: -(-int(v) // 50) * 50


def main():
    w = json.load(open(V05, encoding="utf-8"))
    sizes = json.load(open(os.path.join(HERE, "v05_picture_conversion_sizes.json"), encoding="utf-8"))
    roles = {n["properties"]["freedom_ddlc_role"]: n for n in w["nodes"]
             if isinstance(n.get("properties"), dict) and n["properties"].get("freedom_ddlc_role")}
    letters = list(string.ascii_lowercase) + ["a" + c for c in string.ascii_lowercase] + \
        ["b" + c for c in string.ascii_lowercase] + ["c" + c for c in string.ascii_lowercase] + \
        ["d" + c for c in string.ascii_lowercase] + ["e" + c for c in string.ascii_lowercase] +         ["f" + c for c in string.ascii_lowercase]
    g12 = next(g for g in w["groups"] if g["title"].startswith("STEP 12"))
    X0, Y0 = g12["bounding"][0] + 50, g12["bounding"][1]       # wherever the STEP 12 frame is now (row 3 since
    x, li, bottom = X0, 0, 0                                    # the flow-chart layout, 2026-11-16)
    old_letter = {}
    scene_cols = [[r for r in c if r in roles] for c in SCENE_COLS]
    rows = [COLS] + ([[c for c in scene_cols if c]] if "scene_clothes_mask" in roles else [])
    hair_cols = [[r for r in c if r in roles] for c in HAIR_COLS]
    rows += [[c for c in hair_cols if c]] if "hair_shrink" in roles else []
    allcols = [(ri, c) for ri, cs in enumerate(rows) for c in cs]
    row_top, right = Y0 + 100, X0
    for k, (ri, col) in enumerate(allcols):
        if k and ri != allcols[k - 1][0]:                   # a new row starts under the one above
            row_top, right, x = bottom + 150, max(right, x), X0
        y = row_top
        width = 0
        for r in col:
            n = roles[r]
            sw, sh = sizes.get(r, n["size"])
            n["size"] = [up(max(sw, n["size"][0])), up(max(sh, n["size"][1]))]
            n["pos"] = [x, y]
            y += n["size"][1] + TITLE + 50
            width = max(width, n["size"][0])
            m = re.match(r"STEP 12(\w+)  -  ", n["title"])
            old_letter[r] = m.group(1) if m else None
            body = n["title"].split("  -  ", 2)[-1] if m else n["title"]
            n["title"] = "STEP 12%s  -  %s  -  %s" % (letters[li], n["type"], body)
            li += 1
        bottom = max(bottom, y)
        x += width + 100
    right = max(right, x)
    g12["bounding"] = [X0 - 50, Y0, right - X0, bottom - Y0 + 50]
    # the read-me names boxes by letter: put the new letters in
    new_letter = {r: n["title"].split()[1][2:] for r, n in roles.items() if n["title"].startswith("STEP 12")}
    note = roles["note"]["widgets_values"][0]
    swap = {"12" + old_letter[r]: "\0" + r + "\0" for r in old_letter if old_letter[r]}
    note = re.sub(r"\b12[a-z]{1,2}\b", lambda m: swap.get(m.group(0), m.group(0)), note)
    note = re.sub("\0" + r"(\w+)" + "\0", lambda m: "12" + new_letter[m.group(1)], note)
    roles["note"]["widgets_values"][0] = note
    tmp = V05 + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(w, f, indent=2)
    os.replace(tmp, V05)
    # check: no two boxes in the frame overlap (title bars counted)
    box = lambda n: (n["pos"][0], n["pos"][1] - TITLE, n["pos"][0] + n["size"][0], n["pos"][1] + n["size"][1])
    ns = [roles[r] for _, c in allcols for r in c]
    hits = [(a["title"][:9], b["title"][:9]) for i, a in enumerate(ns) for b in ns[i + 1:]
            if box(a)[0] < box(b)[2] and box(b)[0] < box(a)[2] and box(a)[1] < box(b)[3] and box(b)[1] < box(a)[3]]
    print("frame", g12["bounding"], "| overlaps:", hits or "none", "| last letter", new_letter["save"])


if __name__ == "__main__":
    main()
