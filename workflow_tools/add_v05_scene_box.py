r"""Adds box "scene_end" to STEP 12 of the saved Freedom_SDXL_v05.json (user, 2026-11-16: the game's story scene
pictures must be lifelike too, in the same clothes; REPO_ddlc_chat Question 66). Edits the saved file in place, so
any corrections already made in v05 are kept. Does nothing if the box is already there.
The scene batch (ddlc_scenes_batch.py) uses: start + the girl's look box + THIS box, and no background removal.
Run once: python add_v05_scene_box.py
"""
import json, os

V05 = os.path.join(r"F:\Apps\freedom_system\REPO_comfyUI\user\default\workflows", "Freedom_SDXL_v05.json")
SCENE_END = ("Keep the same scene, the same room and everything in it, the same pose, the same camera angle, the same "
             "framing and composition as picture 1, all as a real photograph. Keep her facial expression exactly as in "
             "picture 1. Any other person in picture 1 stays, as a real person in modern everyday clothes. Real skin, "
             "real hair, natural light.")
NOTE_ADD = ("\n\n" r"**Story scenes (added 2026-11-16):** {box} holds the end of the instruction for the game's full-screen "
            r"story scene pictures (`game\images\cg`). The scene batch, `workflow_tools\ddlc_scenes_batch.py`, uses "
            r"{start} + the girl's look box + {box}, keeps the room (no background removal) and saves 1280 x 720. "
            r"Record: `logs\ddlc_lifelike_2026-11-16\RECORD.md`.")


def main():
    with open(V05, encoding="utf-8") as f:
        w = json.load(f)
    roles = {n.get("properties", {}).get("freedom_ddlc_role"): n for n in w["nodes"]}
    if "scene_end" in roles:
        print("already there"); return
    expr = roles["expression"]
    ex, ey = expr["pos"]
    # titles look like "STEP 12af  -  SaveImage  -  ..."; take the next free letter (12a..12z, 12aa..)
    used = set(n["title"].split()[1][2:] for n in w["nodes"] if n.get("title", "").startswith("STEP 12"))
    import string
    cands = list(string.ascii_lowercase) + ["a" + c for c in string.ascii_lowercase]
    letter = next(c for c in cands if c not in used)
    w["last_node_id"] += 1
    nid = w["last_node_id"]
    w["nodes"].append({"id": nid, "type": "PrimitiveStringMultiline", "pos": [ex, ey + 210], "size": [650, 190],
                       "flags": {}, "order": len(w["nodes"]), "mode": 0, "inputs": [],
                       "outputs": [{"name": "STRING", "type": "STRING", "links": []}],
                       "title": f"STEP 12{letter}  -  PrimitiveStringMultiline  -  Story scenes - instruction end (scene batch)",
                       "properties": {"Node name for S&R": "PrimitiveStringMultiline", "freedom_ddlc_role": "scene_end"},
                       "widgets_values": [SCENE_END], "color": "#2a363b", "bgcolor": "#3d3550"})
    note = roles["note"]
    note["widgets_values"][0] += NOTE_ADD.format(box="12" + letter, start=roles["prompt_start"]["title"].split()[1])
    for g in w["groups"]:
        if g["title"].startswith("STEP 12"):
            g["bounding"][3] = max(g["bounding"][3], ey + 210 + 190 + 80)
    tmp = V05 + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(w, f, indent=2)
    os.replace(tmp, V05)
    print("added", f"12{letter}", "node", nid)


if __name__ == "__main__":
    main()
