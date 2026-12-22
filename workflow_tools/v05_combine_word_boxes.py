"""Freedom_SDXL_v05, STEP 12 made friendlier, on the SAVED workflow in place (user, 2026-11-24).

  1. combine: the 29 single text boxes become five word boxes, one per job ("Combine the multiline nodes into one
     node with many boxes, each box having the ability to resize by width and length", grouped by job).
  2. fold_joins: the 16 joining boxes (StringConcatenate, StringReplace) go; the photo and story scene word boxes
     hand out the finished instruction themselves ("you have string concatenate nodes all over the place").
  3. titles: plain names; no box type name that starts with "Freedom" in a title.
  4. tidy: the story scene, hair and spring rows are packed again column by column, 50 apart, nothing on top of
     anything else. The photo row (the 12a note, 12b, the two word boxes under it) is the user's own layout and is
     not moved; the other word boxes take its pattern (every text field 700 wide).
  5. reletter: STEP 12 is lettered again from top to bottom, and the two notes name the new letters.

Every step looks at what the file holds now and does nothing when its work is already done, so the script can be run
again on a workflow the user has saved in between. Backups: _backups/step12_text_boxes_2026-11-24/.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
V05 = os.path.join(REPO, "user", "default", "workflows", "Freedom_SDXL_v05.json")
sys.path.insert(0, os.path.join(REPO, "custom_nodes", "freedom_picture_conversion"))

# class, where it goes when it is first made, its width then
BOXES = [
    ("FreedomWordsPhotoPerson", [1550, 7450], 1100),
    ("FreedomWordsPhotoClothes", [2850, 6900], 800),
    ("FreedomWordsStoryScenes", [-50, 12350], 750),
    ("FreedomWordsHair", [-50, 15650], 750),
    ("FreedomWordsSpring", [1550, 17850], 1500),
]
TITLES = {"FreedomWordsPhotoPerson": "First pass words  -  the person",
          "FreedomWordsPhotoClothes": "Second pass words  -  her clothes",
          "FreedomWordsStoryScenes": "Story scene words",
          "FreedomWordsHair": "Hair job words",
          "FreedomWordsSpring": "Spring fashion words  -  each woman's spring clothes"}
# The height each word box needs, measured on the page (node.computeSize) and rounded up to the 10 grid of its fields.
HEIGHTS = {"FreedomWordsPhotoPerson": 1880, "FreedomWordsPhotoClothes": 1200, "FreedomWordsStoryScenes": 2250,
           "FreedomWordsHair": 850, "FreedomWordsSpring": 1150}
FIELD_W = 700            # the user's own pattern in the two photo word boxes: every text field 700 wide, box 750
# The sockets of the three word boxes that hand out finished instructions (custom_nodes/freedom_picture_conversion).
SOCKETS = {
    "FreedomWordsPhotoPerson": {"combo": "Sayori", "ins": [],
                                "outs": [("first_pass_instruction", "STRING"), ("person_words", "FREEDOM_WORDS")]},
    "FreedomWordsPhotoClothes": {"combo": None, "ins": ["person_words"],
                                 "outs": [("second_pass_instruction", "STRING"), ("clothes_words", "FREEDOM_WORDS")]},
    "FreedomWordsStoryScenes": {"combo": "Natsuki", "ins": ["person_words", "clothes_words"],
                                "outs": [("stage_1_instruction", "STRING"), ("stage_2_instruction", "STRING"),
                                         ("stage_3_instruction", "STRING"), ("stage_4_instruction", "STRING")]},
}
# which finished instruction each word reader gets: the role of the box that fed it before -> (word box, output)
FEEDS = {"join4": ("FreedomWordsPhotoPerson", 0), "join6": ("FreedomWordsPhotoClothes", 0),
         "scene_join4": ("FreedomWordsStoryScenes", 0), "scene_join7": ("FreedomWordsStoryScenes", 1),
         "scene_face_fill": ("FreedomWordsStoryScenes", 2)}


def word_boxes():
    """WORD_BOXES of the node pack, read from its source (the pack itself only loads inside ComfyUI)."""
    import ast
    src = open(os.path.join(REPO, "custom_nodes", "freedom_picture_conversion", "__init__.py"), encoding="utf-8").read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "WORD_BOXES":
            return ast.literal_eval(node.value)
    raise SystemExit("WORD_BOXES not found in the node pack")


def letters():
    for a in [""] + list("abcdefghijklmnopqrstuvwxyz"):
        for b in "abcdefghijklmnopqrstuvwxyz":
            yield a + b


def letter_of(n):
    m = re.match(r"STEP 12([a-z]{1,2})\b", n.get("title", ""))
    return m.group(1) if m else None


def order_key(letter):
    return (len(letter), letter)


def combine(w, defs):
    """step 1; returns {old letter: (class, field number)} for the notes"""
    gone = {}
    if any(n["type"] in defs for n in w["nodes"]):
        return gone
    by_role = {n["properties"]["freedom_ddlc_role"]: n for n in w["nodes"]
               if n["type"] == "PrimitiveStringMultiline" and (n.get("properties") or {}).get("freedom_ddlc_role")}
    links = {l[0]: l for l in w["links"]}
    for cls, pos, width in BOXES:
        tag, fields = defs[cls]
        old = [by_role[role] for role, _, _ in fields]
        w["last_node_id"] += 1
        first = min(old, key=lambda n: order_key(letter_of(n)))
        node = {
            "id": w["last_node_id"], "type": cls, "pos": list(pos), "size": [width, 1000], "flags": {},
            "order": first.get("order", 0), "mode": first.get("mode", 0),
            "inputs": [{"localized_name": name, "name": name, "type": "STRING", "widget": {"name": name}, "link": None}
                       for _, name, _ in fields],
            "outputs": [], "title": "STEP 12%s  -  %s" % (letter_of(first), TITLES[cls]),
            "properties": {"Node name for S&R": cls, "freedom_ddlc_role": tag,
                           "freedom_ddlc_roles": [role for role, _, _ in fields], "freedom_box_sizes": {}},
            "widgets_values": [], "widgets_values_named": {},
            "color": first.get("color"), "bgcolor": first.get("bgcolor"),
        }
        for i, ((role, name, _), o) in enumerate(zip(fields, old)):
            text = o["widgets_values"][0]
            node["widgets_values"].append(text)
            node["widgets_values_named"][name] = text
            # the field is as wide as the old box was (never wider than this box) and as tall as its text part was
            node["properties"]["freedom_box_sizes"][name] = [int(min(o["size"][0], width - 50)), int(max(60, o["size"][1] - 100))]
            out = {"localized_name": name, "name": name, "type": "STRING", "links": []}
            for lid in (o["outputs"][0].get("links") or []):
                links[lid][1], links[lid][2] = node["id"], i
                out["links"].append(lid)
            node["outputs"].append(out)
            gone[letter_of(o)] = (cls, i + 1)
        ids = {o["id"] for o in old}
        w["nodes"] = [n for n in w["nodes"] if n["id"] not in ids] + [node]
    return gone


def frame(w):
    return next(g for g in w["groups"] if g["title"].startswith("STEP 12"))


def in_frame(w):
    x, y, gw, gh = frame(w)["bounding"]
    return [n for n in w["nodes"] if x <= n["pos"][0] < x + gw and y <= n["pos"][1] < y + gh]


def up50(v):
    return int(-(-v // 50) * 50)


def role(n):
    return (n.get("properties") or {}).get("freedom_ddlc_role")


def fold_joins(w, defs):
    """step 2; returns {old letter: (class, None)} for the notes"""
    gone = {}
    nodes = {n["id"]: n for n in w["nodes"]}
    joins = [n for n in in_frame(w) if n["type"] in ("StringConcatenate", "StringReplace")]
    if not joins:
        return gone
    box = {n["type"]: n for n in w["nodes"] if n["type"] in defs}
    links = {l[0]: l for l in w["links"]}
    by_role = {role(n): n for n in joins}
    keep = {}                                           # link id -> (word box, output number)
    for r, (cls, out) in FEEDS.items():
        for lid in by_role[r]["outputs"][0].get("links") or []:
            keep[lid] = (cls, out)
    # the extra-place stage of the story scenes went straight from its text field to its reader
    scenes = box["FreedomWordsStoryScenes"]
    for lid in scenes["outputs"][5].get("links") or []:
        keep[lid] = ("FreedomWordsStoryScenes", 3)
    join_ids = {n["id"] for n in joins}
    fed = {"FreedomWordsPhotoPerson": box["FreedomWordsPhotoPerson"]["id"], "FreedomWordsPhotoClothes": box["FreedomWordsPhotoClothes"]["id"],
           "FreedomWordsStoryScenes": scenes["id"]}
    w["links"] = [l for l in w["links"] if l[0] in keep or not (l[1] in join_ids or l[3] in join_ids or l[1] in fed.values())]
    for cls, sock in SOCKETS.items():
        n, fields = box[cls], defs[cls][1]
        n["inputs"] = [i for i in n["inputs"] if i["name"] in {name for _, name, _ in fields}]
        if sock["combo"]:
            n["inputs"].append({"localized_name": "try_on_this_page_with", "name": "try_on_this_page_with", "type": "COMBO",
                                "widget": {"name": "try_on_this_page_with"}, "link": None})
            n["widgets_values"] = n["widgets_values"][:len(fields)] + [sock["combo"]]
            n["widgets_values_named"]["try_on_this_page_with"] = sock["combo"]
        n["inputs"] += [{"localized_name": name, "name": name, "type": "FREEDOM_WORDS", "link": None} for name in sock["ins"]]
        n["outputs"] = [{"localized_name": name, "name": name, "type": t, "links": []} for name, t in sock["outs"]]
    for lid, (cls, out) in keep.items():
        links[lid][1], links[lid][2] = box[cls]["id"], out
        box[cls]["outputs"][out]["links"].append(lid)
    for src, out, dst, name in (("FreedomWordsPhotoPerson", 1, "FreedomWordsPhotoClothes", "person_words"),
                                ("FreedomWordsPhotoPerson", 1, "FreedomWordsStoryScenes", "person_words"),
                                ("FreedomWordsPhotoClothes", 1, "FreedomWordsStoryScenes", "clothes_words")):
        w["last_link_id"] += 1
        slot = next(i for i, x in enumerate(box[dst]["inputs"]) if x["name"] == name)
        w["links"].append([w["last_link_id"], box[src]["id"], out, box[dst]["id"], slot, "FREEDOM_WORDS"])
        box[src]["outputs"][out]["links"].append(w["last_link_id"])
        box[dst]["inputs"][slot]["link"] = w["last_link_id"]
    for n in joins:
        cls = "FreedomWordsStoryScenes" if role(n).startswith("scene_") else (
            "FreedomWordsPhotoClothes" if role(n) in ("join5", "join6") else "FreedomWordsPhotoPerson")
        gone[letter_of(n)] = (cls, None)
    w["nodes"] = [n for n in w["nodes"] if n["id"] not in join_ids]
    return gone


def titles(w):
    """step 3: the word boxes get their plain names; no other STEP 12 title keeps a box type name starting 'Freedom'"""
    for n in in_frame(w):
        L = letter_of(n)
        if not L:
            continue
        if n["type"] in TITLES:
            n["title"] = "STEP 12%s  -  %s" % (L, TITLES[n["type"]])
        else:
            n["title"] = re.sub(r"^(STEP 12[a-z]{1,2})  -  Freedom\w+  -  ", r"\1  -  ", n["title"])


def tidy(w, defs):
    """step 4"""
    nodes = in_frame(w)
    box = {n["type"]: n for n in nodes if n["type"] in defs}
    for cls in ("FreedomWordsStoryScenes", "FreedomWordsHair"):          # the user's pattern: fields 700 wide
        n = box[cls]
        for name, (fw, fh) in n["properties"]["freedom_box_sizes"].items():
            n["properties"]["freedom_box_sizes"][name] = [FIELD_W, fh]
        n["size"][0] = FIELD_W + 50
    for cls, h in HEIGHTS.items():
        box[cls]["size"][1] = h
    tops = sorted(box[c]["pos"][1] for c in ("FreedomWordsStoryScenes", "FreedomWordsHair", "FreedomWordsSpring"))
    fx, fy, fw, fh = frame(w)["bounding"]
    for k, top in enumerate(tops):
        bottom = tops[k + 1] if k + 1 < len(tops) else fy + fh
        row = [n for n in nodes if top <= n["pos"][1] < bottom]
        cols = {}
        for n in row:
            cols.setdefault(n["pos"][0], []).append(n)
        x = min(cols)
        for old_x in sorted(cols):
            for n in cols[old_x]:
                n["pos"][0] = x
            x = up50(x + max(n["size"][0] for n in cols[old_x]) + 50)
    right = max(n["pos"][0] + n["size"][0] for n in nodes)
    low = max(n["pos"][1] + n["size"][1] for n in nodes)
    frame(w)["bounding"] = [fx, fy, max(fw, up50(right + 50 - fx)), max(fh, up50(low + 50 - fy))]


def overlaps(w):
    ns = in_frame(w)
    box = lambda n: (n["pos"][0], n["pos"][1] - 30, n["pos"][0] + n["size"][0], n["pos"][1] + n["size"][1])
    out = []
    for i, a in enumerate(ns):
        for b in ns[i + 1:]:
            A, B = box(a), box(b)
            if A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]:
                out.append((a["title"][:14], b["title"][:14]))
    return out


def reletter(w, gone):
    """step 3: letters in the old order with the word boxes where their first text box was; the notes follow"""
    nodes = sorted((n for n in in_frame(w) if letter_of(n)), key=lambda n: order_key(letter_of(n)))
    new = {}
    cls_letter = {}
    for n, L in zip(nodes, letters()):
        new[letter_of(n)] = L
        if n["type"].startswith("FreedomWords"):
            cls_letter[n["type"]] = L
    if all(k == v for k, v in new.items()) and not gone:
        return 0
    for n in nodes:
        n["title"] = re.sub(r"^STEP 12[a-z]{1,2}\b", "STEP 12" + new[letter_of(n)], n["title"])

    def one(L):                                    # an old letter -> (new letter, field number or None)
        if L in gone:
            return cls_letter[gone[L][0]], gone[L][1]            # (word box letter, field number or None)
        return new.get(L, L), None

    def rng(m):
        (a, fa), (b, fb) = one(m.group(1)), one(m.group(2))
        if a == b and fa and fb:
            return "12%s fields %d to %d" % (a, fa, fb)
        return "12%s-12%s" % (a, b)

    def single(m):
        a, fa = one(m.group(1))
        return "12%s field %d" % (a, fa) if fa else "12" + a

    changed = 0
    for n in in_frame(w):
        if n["type"] != "MarkdownNote":
            continue
        t = n["widgets_values"][0]
        t2 = re.sub(r"\b12([a-z]{1,2})-12([a-z]{1,2})\b", rng, t)
        # a letter already rewritten by the range pass is protected by the marker until the single pass is done
        parts = re.split(r"(12[a-z]{1,2} fields \d+ to \d+|12[a-z]{1,2}-12[a-z]{1,2})", t2)
        t2 = "".join(p if i % 2 else re.sub(r"\b12([a-z]{1,2})\b", single, p) for i, p in enumerate(parts))
        if t2 != t:
            n["widgets_values"][0] = t2
            if isinstance(n.get("widgets_values_named"), dict):
                for k, v in n["widgets_values_named"].items():
                    if v == t:
                        n["widgets_values_named"][k] = t2
            changed += 1
    return changed


def main():
    defs = word_boxes()
    w = json.load(open(V05, encoding="utf-8"))
    gone = combine(w, defs)
    gone.update(fold_joins(w, defs))
    titles(w)
    tidy(w, defs)
    notes = reletter(w, gone)
    bad = overlaps(w)
    ids = {n["id"] for n in w["nodes"]}
    assert all(l[1] in ids and l[3] in ids for l in w["links"]), "a wire points at a box that is gone"
    json.dump(w, open(V05, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("boxes now:", len(w["nodes"]), "| boxes taken out:", len(gone), "| notes re-lettered:", notes,
          "| boxes lying on each other:", bad or "none")


if __name__ == "__main__":
    main()
