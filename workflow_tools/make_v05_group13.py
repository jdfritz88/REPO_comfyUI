"""Freedom_SDXL_v05: Group 13 "Copy-from-to Illustrations" (user, 2026-12-05).

- The whole copy-from-to recipe leaves Group 12 for its own Group 13, below Group 12 (so the phone page lists it
  right after Group 12): its note (now 13a, a general description), the picture-faults note (12b -> 13b), the gate,
  batch folders, compare box, each person's words, the loaders, the canvas, the word reader, the sampler and the save
  box, in reading order, every box collapsed.
- New word boxes for every prompt word that was written in code or in Claude's test script (Fashion Nude Rulebook
  rule A10): size sentence, card sentence, and the test boxes (hands, picture 2 circles, mask ways, don't-want
  changes). Their words are MOVED: this script reads them from the backed-up code
  (_backups/group13_2026-12-05/), it holds none itself.
- The gate runs on box 2a's new choice copy_from_to_illustrations, fed by 2a instead of Group 12's "Run makes" box,
  so Group 13 runs with every Group 12 box muted.
- Group 12 is re-lettered from 12b on (12b went to Group 13), in titles and notes.

Run once with ComfyUI's Python while no browser tab holds v05; the file is backed up in _backups/group13_2026-12-05/.
"""
import ast
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = os.path.join(ROOT, "user", "default", "workflows", "Freedom_SDXL_v05.json")
BK = os.path.join(ROOT, "_backups", "group13_2026-12-05")

w = json.load(open(WF, encoding="utf-8"))
N = {n["id"]: n for n in w["nodes"]}
assert not any((g["title"] or "").startswith("Group 13") for g in w["groups"]), "Group 13 is already there"


# ---- the words, read from the backed-up code -------------------------------------------------------------------------
def constants(path):
    """Module-level NAME = <literal> assignments of a Python file, and its functions' syntax trees."""
    tree = ast.parse(open(path, encoding="utf-8").read())
    out, funcs = {}, {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                out[node.targets[0].id] = ast.literal_eval(node.value)
            except ValueError:
                pass
        elif isinstance(node, ast.FunctionDef):
            funcs[node.name] = node
    return out, funcs


def strings(func):
    return [n.value for n in ast.walk(func) if isinstance(n, ast.Constant) and isinstance(n.value, str)]


S, _ = constants(os.path.join(BK, "sansclothes.py"))
T, F = constants(os.path.join(BK, "feature_points_test.py"))
tests = json.load(open(os.path.join(BK, "tests.json"), encoding="utf-8"))

hand_one = next(x for x in strings(F["hand_sentence"]) if "of the picture is" in x)       # "her hand on the %s ..."
hands_start = next(x for x in strings(F["hand_sentence"]) if x.startswith("As in picture 1"))
names = next(ast.literal_eval(n) for n in ast.walk(F["combo_words"]) if isinstance(n, ast.Dict))
pubic_plain = next(x for x in strings(F["combo_words"]) if "red circle" in x and "%s" not in x)
pubic_named = next(x for x in strings(F["combo_words"]) if "red circle" in x and "%s" in x)
circles = tests["t01"]["words"]
head = tests["t02"]["words"][len(circles):]
assert tests["t07"]["words"].count("{pubic_plain}") == 1
strands = tests["t07"]["words"].split("{pubic_plain}")[1]
out6 = tests["t06"]["avoid_remove"]
out4 = tests["t04"]["avoid_remove"]
assert out6[:len(out4)] == out4 and tests["t05"]["avoid_add"] == tests["t10"]["avoid_add"]

WORDS = {
    "FreedomWordsSizeSentence": {"size_cut_out": S["BODY_SIZE_CUT_OUT"].strip(), "size_kept": S["BODY_SIZE_KEPT"].strip()},
    "FreedomWordsCardSentence": {"card_body": S["SAME_BODY"].strip(), "card_outfit": S["SAME_OUTFIT"].strip()},
    "FreedomWordsTestHands": {
        "hands_sentence": hands_start.strip().rstrip(",") + ", {hands}.",
        "hand_one": hand_one.replace("%s", "{side}", 1).replace("%s", "{state}", 1),
        "hand_and": "and",
        "hand_fisted": T["HAND_WORDS"]["fisted"], "hand_open": T["HAND_WORDS"]["fully open"],
        "hand_partly": T["HAND_WORDS"]["PARTIALLY OPEN"],
        "hand_unknown": next(x for x in strings(F["mask_layers"]) if x == "as it is")},
    "FreedomWordsTestCircles": {
        "circles_sentence": circles, "circle_eye": names["eye"], "circle_mouth": names["mouth"],
        "circle_hand": names["hand"], "circle_and": "and", "head_sentence": head.strip(),
        **{"hair_" + k: v[1] for k, v in T["WOMAN_HAIR"].items()},
        **{"colour_" + k: v[0] for k, v in T["WOMAN_HAIR"].items()},
        "pubic_plain": pubic_plain.strip(), "pubic_named": pubic_named.strip().replace("%s", "{colour}"),
        "strands_sentence": strands.strip()},
    "FreedomWordsTestMasks": {**{"part_" + k: v for k, v in T["PART_WORDS"].items()},
                              **{"mask_" + k: v for k, v in T["OWN_MASK_WORDS"].items()}},
    "FreedomWordsTestAvoid": {
        "pubic_from": T["PUBIC_OLD"], "pubic_to": T["PUBIC_NEW"],
        "avoid_always": T["PUBIC_AVOID"].lstrip(", "),
        "avoid_out": ", ".join(out4), "avoid_out_more": ", ".join(out6[len(out4):]),
        "avoid_add": tests["t05"]["avoid_add"].lstrip(", ")},
}

# the field order and labels are the server's (custom_nodes/freedom_picture_conversion/__init__.py WORD_BOXES)
INIT = open(os.path.join(ROOT, "custom_nodes", "freedom_picture_conversion", "__init__.py"), encoding="utf-8").read()
tree = ast.parse(INIT)
BOXES = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
             and getattr(n.targets[0], "id", "") == "WORD_BOXES")

# ---- links ---------------------------------------------------------------------------------------------------------
links = {l[0]: l for l in w["links"]}
next_link = [w["last_link_id"]]
next_node = [w["last_node_id"]]


def unlink(lid):
    l = links.pop(lid)
    src, dst = N[l[1]], N[l[3]]
    src["outputs"][l[2]]["links"].remove(lid)
    dst["inputs"][l[4]]["link"] = None


def link(src, slot, dst, name, typ):
    next_link[0] += 1
    lid = next_link[0]
    i = next(k for k, x in enumerate(dst["inputs"]) if x["name"] == name)
    assert dst["inputs"][i].get("link") is None, (dst["id"], name)
    dst["inputs"][i]["link"] = lid
    src["outputs"][slot].setdefault("links", []).append(lid)
    links[lid] = [lid, src["id"], slot, dst["id"], i, typ]


# the gate: fed by 2a (box 24) instead of "Run makes" (261), its path is Group 13's
gate, job, face = N[262], N[261], N[24]
assert links[399][1] == 261 and links[400][1] == 261
unlink(399)
unlink(400)
link(face, 0, gate, "value", "*")
gate["widgets_values"][1] = "copy-from-to illustrations (Group 13)"
gate["title"] = "12dt  -  Mode gate - this group runs only with 2a on copy_from_to_illustrations"
job["widgets_values"] = ["one look try"]            # "new fashion set" left Group 12's choices
job["title"] = "12ds  -  Run makes (what one press of Run makes in Group 12)"
job["pos"] = [1200, 20600]

# ---- move the recipe down into Group 13 ------------------------------------------------------------------------------
RECIPE = [260, 262, 263, 293, 287, 270, 291, 271, 272, 273, 274, 275, 278, 282]
DY = 300
for i in RECIPE:
    N[i]["pos"] = [N[i]["pos"][0], N[i]["pos"][1] + DY]
faults = N[288]
faults["pos"] = [-50, 22000]
faults["size"] = [1150, 1700]                  # column 1 is as wide as the note above it
for i in RECIPE + [288]:
    N[i]["flags"] = {"collapsed": True}

# ---- the new word boxes, under each person's words (287) -------------------------------------------------------------
STYLE = {"color": N[287].get("color"), "bgcolor": N[287].get("bgcolor")}
PLACES = {"FreedomWordsSizeSentence": (22400, 350, "13x  -  Size sentence (after her words, when her body is new)"),
          "FreedomWordsCardSentence": (22800, 450, "13x  -  Card sentence (last, when picture 2 is her card)"),
          "FreedomWordsTestHands": (23300, 650, "13x  -  Test words: her hands"),
          "FreedomWordsTestCircles": (24000, 1500, "13x  -  Test words: picture 2 circles"),
          "FreedomWordsTestMasks": (25550, 1100, "13x  -  Test words: the mask ways"),
          "FreedomWordsTestAvoid": (26700, 600, "13x  -  Test words: don't-want changes")}
new = {}
for cls, (y, h, title) in PLACES.items():
    fields = BOXES[cls][1]
    words = WORDS[cls]
    assert set(words) == {name for _, name, _ in fields}, (cls, set(words) ^ {name for _, name, _ in fields})
    next_node[0] += 1
    n = {"id": next_node[0], "type": cls, "pos": [2300, y], "size": [1500, h], "flags": {"collapsed": True},
         "order": 50, "mode": 0,
         "inputs": [{"label": lab, "localized_name": name, "name": name, "type": "STRING", "widget": {"name": name},
                     "link": None} for _, name, lab in fields],
         "outputs": [{"label": lab, "localized_name": name, "name": name, "type": "STRING", "links": []}
                     for _, name, lab in fields],
         "title": title,
         "properties": {"Node name for S&R": cls, "freedom_ddlc_roles": [r for r, _, _ in fields]},
         "widgets_values": [words[name] for _, name, _ in fields], **STYLE}
    w["nodes"].append(n)
    N[n["id"]] = n
    new[cls] = n

# the batch box reads the size and card sentences
src = N[263]
for name in ("size_cut_out", "size_kept", "card_body", "card_outfit"):
    src["inputs"].append({"localized_name": name, "name": name, "shape": 7, "type": "STRING", "link": None})
size, card = new["FreedomWordsSizeSentence"], new["FreedomWordsCardSentence"]
link(size, 0, src, "size_cut_out", "STRING")
link(size, 1, src, "size_kept", "STRING")
link(card, 0, src, "card_body", "STRING")
link(card, 1, src, "card_outfit", "STRING")

# ---- notes -----------------------------------------------------------------------------------------------------------
note = N[260]
note["title"] = "13x  -  Copy-from-to Illustrations - read me first"
note["properties"] = {"Node name for S&R": "MarkdownNote", "freedom_ddlc_role": "spring_note"}
note["widgets_values"] = [open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "group13_note.md"),
                               encoding="utf-8").read().strip()]
t = faults["widgets_values"][0]
for a, b in (("**STEP 12 - picture faults: what is repaired, and what is made again**",
              "**Group 13 - picture faults: what is repaired, and what is made again**"),
             ("The new fashion set checks every picture before it saves it.",
              "This group checks every picture before it saves it.")):
    assert t.count(a) == 1, a
    t = t.replace(a, b)
faults["widgets_values"][0] = t
faults["title"] = re.sub(r"^12b ", "13x ", faults["title"])
first = N[105]
a = " and 12dv for the new fashion set."
assert first["widgets_values"][0].count(a) == 1
first["widgets_values"][0] = first["widgets_values"][0].replace(
    a, ". The copy-from-to recipe keeps its own word boxes in Group 13.")
assert "12cw for the hair job." in first["widgets_values"][0]
first["widgets_values"][0] = first["widgets_values"][0].replace("12d for the photo job's first pass (the person), "
                                                                "12e for its second pass (her clothes), 12av for "
                                                                "the story scenes, 12cw for the hair job.",
                                                                "12d for the photo job's first pass (the person), "
                                                                "12e for its second pass (her clothes), 12av for "
                                                                "the story scenes and 12cw for the hair job.")

# ---- frames ----------------------------------------------------------------------------------------------------------
g12 = next(g for g in w["groups"] if g["title"].startswith("Group 12"))
g12["bounding"] = [g12["bounding"][0], g12["bounding"][1], g12["bounding"][2], 20800 - g12["bounding"][1]]
members = RECIPE + [288] + [n["id"] for n in new.values()]
right = max(N[i]["pos"][0] + N[i]["size"][0] for i in members) + 100
bottom = max(N[i]["pos"][1] + N[i]["size"][1] for i in members) + 100
g13 = {"id": max(g.get("id", 0) for g in w["groups"]) + 1, "title": "Group 13 - Copy-from-to Illustrations",
       "bounding": [-100, 20900, right + 100, bottom - 20900], "color": g12["color"], "flags": {}}
w["groups"].append(g13)


def inside(g, n):
    x, y, gw, gh = g["bounding"]
    return x <= n["pos"][0] < x + gw and y <= n["pos"][1] < y + gh


assert all(inside(g13, N[i]) for i in members)
assert not any(inside(g12, N[i]) for i in members) and inside(g12, job)

# no two boxes of either group overlap (at their open size)
for g in (g12, g13):
    box = [n for n in w["nodes"] if inside(g, n)]
    for a_ in box:
        for b_ in box:
            if a_["id"] != b_["id"] and a_["id"] in set(members) | {261}:
                ax, ay = a_["pos"]; aw, ah = a_["size"]; bx, by = b_["pos"]; bw, bh = b_["size"]
                assert ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay, (a_["id"], b_["id"])

# ---- letters ---------------------------------------------------------------------------------------------------------
def seq():
    import string
    for c in string.ascii_lowercase:
        yield c
    for c in string.ascii_lowercase:
        for d in string.ascii_lowercase:
            yield c + d


letters = list(seq())
# Group 13, in reading order: column by column (left to right), top to bottom
order13 = sorted(members, key=lambda i: (N[i]["pos"][0], N[i]["pos"][1]))
assert order13[:2] == [260, 288], order13[:2]
GONE = {}
for k, i in enumerate(order13):
    was = re.match(r"^(12[a-z]+)\s", N[i]["title"] or "")
    if was:
        GONE[was.group(1)] = "13" + letters[k]
    N[i]["title"] = re.sub(r"^(?:12[a-z]+|13x)\s", "13%s " % letters[k], N[i]["title"])
    assert N[i]["title"].startswith("13" + letters[k] + " "), N[i]["title"]
# Group 12: the same order as before, without the boxes that left (12b and the recipe)
old12 = sorted(((re.match(r"^12([a-z]+)\s", n["title"] or "").group(1), n) for n in w["nodes"]
                if inside(g12, n) and re.match(r"^12[a-z]+\s", n["title"] or "")),
               key=lambda p: letters.index(p[0]))
MAP = {}
for k, (old, n) in enumerate(old12):
    MAP["12" + old] = "12" + letters[k]
    n["title"] = "12%s%s" % (letters[k], n["title"][2 + len(old):])
MAP.update(GONE)
LABEL = re.compile(r"\b(12(?:[a-z]|[a-e][a-z]))\b")


def relabel(text):
    return LABEL.sub(lambda m: MAP.get(m.group(1), m.group(1)), text)


for n in w["nodes"]:
    if n["type"] == "MarkdownNote" and inside(g12, n):
        n["widgets_values"][0] = relabel(n["widgets_values"][0])
    if inside(g12, n) and n["title"]:
        n["title"] = n["title"][:5] + relabel(n["title"][5:])

w["links"] = sorted(links.values())
w["last_link_id"] = next_link[0]
w["last_node_id"] = next_node[0]
with open(WF + ".tmp", "w", encoding="utf-8") as f:
    json.dump(w, f, indent=2, ensure_ascii=False)
os.replace(WF + ".tmp", WF)
json.dump(MAP, open(os.path.join(BK, "label_map.json"), "w", encoding="utf-8"), indent=1)
print("Group 13:", [(N[i]["title"][:60]) for i in order13])
print("Group 12 relettered:", len(old12), "boxes; map saved to", os.path.join(BK, "label_map.json"))
