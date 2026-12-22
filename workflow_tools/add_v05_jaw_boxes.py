"""Adds the box "Jaw check and repair" (FreedomJawRepair) to the two STEP 12 paths of Freedom_SDXL_v05 that save a
cut-out photo without it (user, 2026-11-26: "Add this indent check and this better nudge/painting repair to the 12node
work flow for all templates"):
- the one look try path: mode gate -> NEW BOX -> Save the try (the templates looks_first_try, looks_exact,
  monika_glitch). After the gate, so it runs only when that path runs;
- the hair path (muted, like the rest of it): the finished cut-out photo -> NEW BOX -> Save the try.
The new fashion set already has the same check and repair inside its save box. The scene path makes a whole scene with
the room behind her: no cut-out edge, so no jaw dip to check, and it gets no box.

Every STEP 12 letter after each new box moves on (in titles and in every text of the frame), so the letters keep
reading in order. The fault note 12b is written again from sansclothes.py fault_note(). The save boxes move 250 down to
make room (multiples of 50: the canvas snaps to 50).

Run once, with ComfyUI's own Python, after a backup by hand:  python add_v05_jaw_boxes.py"""
import importlib.util
import json
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = os.path.join(REPO, "user", "default", "workflows", "Freedom_SDXL_v05.json")
_sp = importlib.util.spec_from_file_location("spring", os.path.join(REPO, "custom_nodes", "freedom_picture_conversion",
                                                                    "sansclothes.py"))
S = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(S)
TOKEN = re.compile(r"(?<![A-Za-z0-9])12([a-z]{1,2})(?![A-Za-z0-9])")
TITLE = "Jaw check and repair - a dip in her jaw line is filled with her own skin before the photo is saved"


def number(letters):
    n = 0
    for c in letters:
        n = n * 26 + ord(c) - 96
    return n


def letters(n):
    out = ""
    while n:
        n, r = divmod(n - 1, 26)
        out = chr(97 + r) + out
    return out


w = json.load(open(WF, encoding="utf-8"))
assert not any(n["type"] == "FreedomJawRepair" for n in w["nodes"]), "the jaw boxes are already there"
frame = next(g for g in w["groups"] if g["title"].startswith("STEP 12"))["bounding"]
inside = [n for n in w["nodes"] if frame[0] <= n["pos"][0] <= frame[0] + frame[2]
          and frame[1] <= n["pos"][1] <= frame[1] + frame[3]]
role = {n["properties"].get("freedom_ddlc_role"): n for n in inside}
links = {l[0]: l for l in w["links"]}

# where each new box goes: (the box it follows, the save box it feeds, its role)
places = [(role["gate_pc"], role["save"], "jaw_repair"), (role["hair_join"], role["hair_save"], "hair_jaw_repair")]
after = sorted(number(re.match(r"STEP 12([a-z]+)\b", a["title"]).group(1)) for a, _, _ in places)


def moved(n):
    """A letter's new number: one step on for every new box placed before it."""
    return n + sum(1 for a in after if n > a)


def shift(o):
    if isinstance(o, str):
        return TOKEN.sub(lambda m: "12" + letters(moved(number(m.group(1)))), o)
    if isinstance(o, list):
        return [shift(x) for x in o]
    if isinstance(o, dict):
        return {k: shift(v) for k, v in o.items()}
    return o


for n in inside:
    for key in ("title", "widgets_values", "widgets_values_named"):
        if key in n:
            n[key] = shift(n[key])

for before, save, r in places:
    letter = letters(number(re.match(r"STEP 12([a-z]+)\b", before["title"]).group(1)) + 1)
    x, y = before["pos"][0], before["pos"][1] + before["size"][1] + 100   # 70 clear under the box above, as its neighbours
    size = [max(before["size"][0], 600), 150]
    save["pos"][1] += 250                                    # room for the new box
    for n in inside:
        if n is save or n is before:
            continue
        for p, s in (([x, y], size), (save["pos"], save["size"])):
            assert not (n["pos"][0] < p[0] + s[0] and n["pos"][0] + n["size"][0] > p[0] and n["pos"][1] < p[1] + s[1]
                        and n["pos"][1] + n["size"][1] > p[1]), ("would lie over", n["title"])
    w["last_node_id"] += 1
    nid = w["last_node_id"]
    old = links[save["inputs"][0]["link"]]                   # before -> save: now before -> new box
    old[3], old[4] = nid, 0
    w["last_link_id"] += 1
    lid = w["last_link_id"]
    w["links"].append([lid, nid, 0, save["id"], 0, "IMAGE"])
    save["inputs"][0]["link"] = lid
    w["nodes"].append({
        "id": nid, "type": "FreedomJawRepair", "pos": [x, y], "size": size, "flags": {}, "order": save["order"],
        "mode": save["mode"], "title": "STEP 12%s  -  %s" % (letter, TITLE),
        "inputs": [{"name": "images", "type": "IMAGE", "link": old[0]}],
        "outputs": [{"name": "images", "type": "IMAGE", "links": [lid], "slot_index": 0}],
        "properties": {"Node name for S&R": "FreedomJawRepair", "freedom_ddlc_role": r},
        "widgets_values": [], "color": save.get("color"), "bgcolor": save.get("bgcolor")})
    print("STEP 12%s added at %s, after %s" % (letter, [x, y], before["title"][:40]))

note = role["fault_note"]
note["widgets_values"][0] = note["widgets_values_named"]["text"] = S.fault_note()
json.dump(w, open(WF, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
print("ok")
