"""Adds the note "Picture faults" to STEP 12 of Freedom_SDXL_v05 as 12b, and moves every later box back by one
letter (user, 2026-11-25: "Push current node 12b and all following nodes back by one letter. 12b needs to list which
image issues cause you to attempt repairs first and which issues cause you to regenerate the image").

Run once, with ComfyUI's own Python, while the workflow is not being saved from a browser tab:
    python add_v05_fault_note.py <json of the jobs now waiting, or "none">

What it does to the file (a backup is made by hand first):
- every STEP 12 letter from b on moves one step (12b -> 12c ... 12z -> 12aa ... 12ef -> 12eg), in the box titles and
  in every note and text of the STEP 12 frame that names a letter;
- the new note sits under 12a. Its words are not typed here: they come from sansclothes.py fault_note(), which is built
  from the same list the save box follows, so the note and the code cannot drift apart
  (logs/ddlc_spring_test/spring_checks_test.py checks it);
- the new fashion set's "read me first" note points to 12b for the checks and no longer says short sleeves are
  refused (that check was taken out on 2026-11-24);
- when the jobs file is given: the folders box and the new fashion words box are saved the way the waiting jobs hold
  them. Those jobs were queued from the user's open page, so reopening the changed workflow loses nothing of it."""
import importlib.util
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = os.path.join(REPO, "user", "default", "workflows", "Freedom_SDXL_v05.json")
_sp = importlib.util.spec_from_file_location("spring", os.path.join(REPO, "custom_nodes", "freedom_picture_conversion",
                                                                    "sansclothes.py"))
S = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(S)
TOKEN = re.compile(r"(?<![A-Za-z0-9])12([a-z]{1,2})(?![A-Za-z0-9])")


def number(letters):
    """a = 1 ... z = 26, aa = 27 ..."""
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


def shift_text(text, last):
    """Every STEP 12 letter from b up to the last one in use moves one step."""
    return TOKEN.sub(lambda m: "12" + letters(number(m.group(1)) + 1) if 2 <= number(m.group(1)) <= last
                     else m.group(0), text)


def shift(o, last):
    if isinstance(o, str):
        return shift_text(o, last)
    if isinstance(o, list):
        return [shift(x, last) for x in o]
    if isinstance(o, dict):
        return {k: shift(v, last) for k, v in o.items()}
    return o


def set_text(node, text):
    node["widgets_values"][0] = text
    node["widgets_values_named"]["text"] = text


def swap(text, old, new):
    assert text.count(old) == 1, (old[:60], text.count(old))
    return text.replace(old, new)


w = json.load(open(WF, encoding="utf-8"))
frame = next(g for g in w["groups"] if g["title"].startswith("STEP 12"))["bounding"]
inside = [n for n in w["nodes"] if frame[0] <= n["pos"][0] <= frame[0] + frame[2]
          and frame[1] <= n["pos"][1] <= frame[1] + frame[3]]
titled = [re.match(r"STEP 12([a-z]+)\b", n.get("title") or "") for n in inside]
assert all(titled), "a box in the STEP 12 frame has no letter"
assert not any((n.get("title") or "").endswith("Picture faults: what is repaired, and what is made again")
               for n in inside), "the note is already there"
last = max(number(m.group(1)) for m in titled)
first_note = next(n for n in inside if n["title"].startswith("STEP 12a "))
fashion_note = next(n for n in inside if n["properties"].get("freedom_ddlc_role") == "spring_note"
                    or "New fashion set - read me first" in n["title"])

# ---- the user's page: what the waiting jobs hold
if len(sys.argv) > 1 and sys.argv[1] != "none":
    job = json.load(open(sys.argv[1], encoding="utf-8"))
    for n in inside:
        if n["type"] in ("FreedomSpringSource", "FreedomWordsSpring"):
            held = job[str(n["id"])]["inputs"]
            names = list(n["widgets_values_named"])
            for i, name in enumerate(names):
                assert name in held and not isinstance(held[name], list), name
                n["widgets_values"][i] = held[name]
                n["widgets_values_named"][name] = held[name]

# ---- every letter from b on moves one step, in titles and in every text of the frame
for n in inside:
    for key in ("title", "widgets_values", "widgets_values_named"):
        if key in n:
            n[key] = shift(n[key], last)

# ---- the new fashion note: the checks are listed in one place only (the new 12b); sleeves are no longer refused
# (after the letters moved, so the "12b" written here stays 12b)
t = fashion_note["widgets_values"][0]
a, b = t.index("**Checks on every picture, and refused pictures.**"), t.index("**After a run, open")
t = t[:a] + ("**Checks on every picture.** Every picture is checked before it is saved. Most faults are repaired in the "
             "picture itself, which takes a moment. A few cannot be repaired, and then the picture is made again with "
             "a new starting number. The note **12b \"Picture faults\"** lists every fault and what is done about it.\n"
             "A try that is made again goes to `logs\\ddlc_spring\\refused\\`. Run queues some spare jobs for this, so "
             "one press usually finishes the set. A picture refused 3 times is saved anyway, so the set is always "
             "complete.\n\n") + t[b:]
t = swap(t, "**What the checks cannot see.** They measure grain, white flecks, new arms and hands, and blank white patches. They\ncannot judge the look of the outfit:",
         "**What the checks cannot see.** They look for the faults listed in 12b. They cannot judge the look of the outfit:")
a, b = t.index("- **Sleeves keep the length they have in the copy from photo.**"), t.index("- Skin that is **bare now stays bare**")
t = t[:a] + ("- **Sleeves may get shorter or go away.** Where a sleeve was and the new clothes have none, the editor "
             "paints her bare arm, and it joins her own hand, which is kept.\n") + t[b:]
set_text(fashion_note, t)

# ---- the new note, under the first one (the places and sizes are multiples of 50: the canvas snaps to 50)
x, y = first_note["pos"][0], first_note["pos"][1] + first_note["size"][1] + 50
size = [first_note["size"][0], 1300]
for n in inside:
    over = (n["pos"][0] < x + size[0] and n["pos"][0] + n["size"][0] > x and n["pos"][1] < y + size[1]
            and n["pos"][1] + n["size"][1] > y)
    assert not over, ("the new note would lie over", n["title"])
w["last_node_id"] += 1
text = S.fault_note()
w["nodes"].append({
    "id": w["last_node_id"], "type": "MarkdownNote", "pos": [x, y], "size": size, "flags": {},
    "order": first_note["order"], "mode": 0, "inputs": [], "outputs": [],
    "title": "STEP 12b  -  MarkdownNote  -  Picture faults: what is repaired, and what is made again",
    "properties": {"Node name for S&R": "MarkdownNote", "freedom_ddlc_role": "fault_note"},
    "widgets_values": [text], "widgets_values_named": {"text": text},
    "color": first_note["color"], "bgcolor": first_note["bgcolor"]})
json.dump(w, open(WF, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
print("ok: %d boxes moved one letter (12b-12%s are now 12c-12%s); the new note is box %d at %s" % (
    len(inside) - 1, letters(last), letters(last + 1), w["last_node_id"], [x, y]))
