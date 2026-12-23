import json
import shutil
import os
import time

P = r"F:\Apps\freedom_system\REPO_comfyUI\user\default\workflows\Freedom_SDXL_v05.json"
B = r"F:\Apps\freedom_system\REPO_comfyUI\_backups\mapper_into_v05_2026-12-08"
os.makedirs(B, exist_ok=True)
shutil.copy(P, os.path.join(B, "Freedom_SDXL_v05_before_mapper.json"))

d = json.load(open(P, encoding="utf-8"))
nodes = {n["id"]: n for n in d["nodes"]}
assert "9560" not in nodes

def add(n):
    d["nodes"].append(n)

# the mapper box, beside 13d in the batch column
batch = nodes[263]
x, y = batch["pos"]
add({"id": 9560, "type": "FreedomPoseMap", "pos": [x, y + 220], "size": [340, 130], "flags": {}, "order": 0,
     "mode": 0, "inputs": [], "outputs": [], "properties": {"Node name for S&R": "FreedomPoseMap"},
     "widgets_values": [1536], "title": "13da  -  Pose map - reading, skeleton, clothes, words"})
add({"id": 9601, "type": "ModelPatchLoader", "pos": [x + 400, y + 220], "size": [320, 60], "flags": {}, "order": 1,
     "mode": 0, "inputs": [], "outputs": [], "properties": {"Node name for S&R": "ModelPatchLoader"},
     "widgets_values": ["Qwen-Image-2.1-Fun-Controlnet-Union-ComfyUI.safetensors"],
     "title": "13db  -  ControlNet Union patch (the pose tool)"})
add({"id": 9603, "type": "QwenImageDiffsynthControlnet", "pos": [x + 400, y + 320], "size": [320, 180], "flags": {},
     "order": 2, "mode": 0, "inputs": [], "outputs": [], "properties": {"Node name for S&R": "QwenImageDiffsynthControlnet"},
     "widgets_values": [0.8, 0.0, 1.0], "title": "13dc  -  The pose is given to the model (0.8, whole run)"})
add({"id": 9562, "type": "StringConcatenate", "pos": [x - 380, y + 220], "size": [340, 120], "flags": {}, "order": 3,
     "mode": 0, "inputs": [], "outputs": [], "properties": {"Node name for S&R": "StringConcatenate"},
     "widgets_values": ["", "", " "], "title": "13dd  -  Pose words after her words"})

# wiring
n9560 = nodes.get(9560) or next(n for n in d["nodes"] if n["id"] == 9560)
n9560["outputs"] = [{"name": "skeleton", "type": "IMAGE", "links": []}, {"name": "clothes", "type": "MASK", "links": []},
                    {"name": "keep", "type": "MASK", "links": []}, {"name": "pose_words", "type": "STRING", "links": []},
                    {"name": "pose_json", "type": "STRING", "links": []}]
n9562 = next(n for n in d["nodes"] if n["id"] == 9562)
n9562["inputs"] = [{"name": "string_a", "type": "STRING", "link": None},
                   {"name": "string_b", "type": "STRING", "link": None}]
n9603 = next(n for n in d["nodes"] if n["id"] == 9603)
n9603["inputs"] = [{"name": "model", "type": "MODEL", "link": None},
                   {"name": "model_patch", "type": "MODEL_PATCH", "link": None},
                   {"name": "vae", "type": "VAE", "link": None},
                   {"name": "image", "type": "IMAGE", "link": None},
                   {"name": "mask", "type": "MASK", "link": None}]
n9601 = next(n for n in d["nodes"] if n["id"] == 9601)
n9601["outputs"] = [{"name": "MODEL_PATCH", "type": "MODEL_PATCH", "links": []}]

links = d["links"]
next_id = max(l[0] for l in links) + 1 if links else 1

def link(a, aslot, b, bslot, typ):
    global next_id
    links.append([next_id, a, aslot, b, bslot, typ])
    next_id += 1
    for n in d["nodes"]:
        if n["id"] == a and n.get("outputs") and aslot < len(n["outputs"]):
            n["outputs"][aslot]["links"].append(next_id - 1)
        if n["id"] == b and n.get("inputs") and bslot < len(n["inputs"]):
            n["inputs"][bslot]["link"] = next_id - 1

link(263, 0, 9560, 0, "IMAGE")                 # her picture at working size -> the mapper
link(9601, 0, 9603, 1, "MODEL_PATCH")
link(273, 0, 9603, 2, "VAE")
link(9560, 0, 9603, 3, "IMAGE")                # the skeleton -> control image
link(9560, 2, 9603, 4, "MASK")                 # the keep/clothes mask
# model chain: 271 -> control -> sampler
for l in list(links):
    if l[3] == 278 and l[4] == 0:              # old 271 -> 278.model
        links.remove(l)
        for n in d["nodes"]:
            if n["id"] == 271 and n["outputs"]:
                n["outputs"][0]["links"] = [x for x in n["outputs"][0].get("links", []) if x != l[0]]
link(271, 0, 9603, 0, "MODEL")
link(9603, 0, 278, 0, "MODEL")
# prompt: 275.prompt -> concat -> 275.prompt
for l in list(links):
    if l[0] == 275 and l[1] == 0:              # old source of 275.prompt (863 etc.)
        pass
p275 = nodes[275]
prompt_slot = next(i for i, x in enumerate(p275["inputs"]) if x["name"] == "prompt")
old = [l for l in links if l[3] == 275 and l[4] == prompt_slot]
if old:
    for l in old:                              # the old words source: it feeds the concat, not the prompt any more
        links.remove(l)
        src = [n for n in d["nodes"] if n["id"] == l[1]][0]
        if src.get("outputs"):
            src["outputs"][l[2]]["links"] = [x for x in src["outputs"][l[2]].get("links", []) if x != l[0]]
        link(l[1], l[2], 9562, 0, "STRING")
link(9560, 3, 9562, 1, "STRING")               # the pose words into string_b
link(9562, 0, 275, prompt_slot, "STRING")      # the combined text is the prompt
json.dump(d, open(P, "w", encoding="utf-8"), indent=1)
print("written; links", len(links))
