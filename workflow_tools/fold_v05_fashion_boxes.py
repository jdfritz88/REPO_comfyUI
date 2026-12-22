"""Takes five boxes out of the new fashion set's row in Freedom_SDXL_v05, because the Freedom boxes beside them now
do that work themselves (user, 2026-11-25: "Some of those non-user interaction boxes in 12 group need to be in the
node").

The five were boxes nobody sets anything on:
- VAE Encode and Set Latent Noise Mask (the copy from picture -> the editor's canvas, to be repainted only inside
  her clothes): now inside the clothes-area box (FreedomClothesMask, output canvas_to_repaint);
- VAE Decode, Load Background Removal Model and Remove Background (the result -> a picture, and her outline in it):
  now inside the save box (FreedomSpringSave).
Inside, the same ComfyUI code runs as in the five boxes, so the pictures come out the same.

The boxes with a choice on them stay (the editor, its cache, the word reader, the VAE), and so do the boxes of the
other two jobs: the batch scripts for the looks and the story scenes build their jobs from those boxes.

Run once with any Python, while the workflow is not being saved from a browser tab:
    python fold_v05_fashion_boxes.py
convert() below does the same to a job that was queued from the old boxes; the batch is put back with it."""
import json
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = os.path.join(REPO, "user", "default", "workflows", "Freedom_SDXL_v05.json")
GONE = ("spring_vae_encode", "spring_noise_mask", "spring_decode", "spring_bg_model", "spring_outline")


def convert(job, ids):
    """A queued job (ComfyUI's job form) with the five boxes taken out and the wires moved. ids: the box number of
    each role, as numbers(workflow) gives it."""
    job = {k: {"class_type": v["class_type"], "inputs": dict(v["inputs"]), **({"_meta": v["_meta"]} if "_meta" in v else {})}
           for k, v in job.items() if k not in [str(ids[r]) for r in GONE]}
    mask, vae, sampler, save = (str(ids[r]) for r in ("spring_clothes_mask", "spring_vae", "spring_sampler", "spring_save"))
    job[mask]["inputs"]["vae"] = [vae, 0]
    job[sampler]["inputs"]["latent_image"] = [mask, 2]
    s = job[save]["inputs"]
    s.pop("repainted", None), s.pop("new_outline", None)
    s["painted"], s["vae"] = [sampler, 0], [vae, 0]
    return job


def numbers(w):
    return {n["properties"]["freedom_ddlc_role"]: n["id"] for n in w["nodes"]
            if str(n.get("properties", {}).get("freedom_ddlc_role", "")).startswith("spring_")}


if __name__ == "__main__":
    w = json.load(open(WF, encoding="utf-8"))
    by = {n["properties"].get("freedom_ddlc_role"): n for n in w["nodes"] if n.get("properties", {}).get("freedom_ddlc_role")}
    assert all(r in by for r in GONE), "the five boxes are not in the file (already taken out?)"
    gone = {by[r]["id"] for r in GONE}
    mask, vae, sampler, save = by["spring_clothes_mask"], by["spring_vae"], by["spring_sampler"], by["spring_save"]

    # ---- wires: everything to or from the five boxes goes
    dead = {l[0] for l in w["links"] if l[1] in gone or l[3] in gone}
    w["links"] = [l for l in w["links"] if l[0] not in dead]
    for n in w["nodes"]:
        for i in n.get("inputs") or []:
            if i.get("link") in dead:
                i["link"] = None
        for o in n.get("outputs") or []:
            if o.get("links"):
                o["links"] = [x for x in o["links"] if x not in dead]
    w["nodes"] = [n for n in w["nodes"] if n["id"] not in gone]

    def wire(a, a_slot, b, b_slot, kind):
        w["last_link_id"] += 1
        w["links"].append([w["last_link_id"], a["id"], a_slot, b["id"], b_slot, kind])
        a["outputs"][a_slot].setdefault("links", [])
        a["outputs"][a_slot]["links"] = (a["outputs"][a_slot]["links"] or []) + [w["last_link_id"]]
        b["inputs"][b_slot]["link"] = w["last_link_id"]

    def slot(n, name):
        return next(i for i, x in enumerate(n["inputs"]) if x["name"] == name)

    # ---- the clothes-area box: the VAE comes in, the canvas goes out
    at = slot(mask, "cut_out") + 1
    mask["inputs"].insert(at, {"localized_name": "vae", "name": "vae", "shape": 7, "type": "VAE", "link": None})
    for l in w["links"]:
        if l[3] == mask["id"] and l[4] >= at:
            l[4] += 1
    mask["outputs"].append({"localized_name": "canvas_to_repaint", "name": "canvas_to_repaint", "type": "LATENT", "links": []})
    wire(vae, 0, mask, at, "VAE")
    wire(mask, 2, sampler, slot(sampler, "latent_image"), "LATENT")

    # ---- the save box: the sampler's result and the VAE come in; the picture and the outline wires are gone
    keep = {i["name"]: i for i in save["inputs"]}
    save["inputs"] = [{"localized_name": "painted", "name": "painted", "type": "LATENT", "link": None},
                      {"localized_name": "vae", "name": "vae", "type": "VAE", "link": None},
                      keep["clothes_mask"], keep["spring_item"], keep["feather"], keep["grain_check"]]
    for l in w["links"]:
        if l[3] == save["id"]:
            l[4] = next(i for i, x in enumerate(save["inputs"]) if x.get("link") == l[0])
    wire(sampler, 0, save, 0, "LATENT")
    wire(vae, 0, save, 1, "VAE")

    # ---- the two boxes after the five close up: place and letter
    sampler["pos"], save["pos"] = [5900, 17900], [6750, 17900]
    mask["title"] = re.sub(r"  -  .*", "  -  New fashion: where her clothes are - only there is repainted (face, hair, "
                           "arms and hands never). It also gets the canvas ready for the editor", mask["title"])
    sampler["title"] = re.sub(r"^STEP 12[a-z]+", "STEP 12ea", sampler["title"])
    save["title"] = re.sub(r"^STEP 12[a-z]+", "STEP 12eb", save["title"])
    letters = [re.match(r"STEP 12[a-z]+", n["title"]).group(0) for n in w["nodes"] if (n.get("title") or "").startswith("STEP 12")]
    assert len(letters) == len(set(letters))
    json.dump(w, open(WF, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
    print("ok: %d boxes left in the file; the row now ends with %s and %s" % (len(w["nodes"]), sampler["title"][:10], save["title"][:10]))
