r"""Lays the saved Freedom_SDXL_v05.json out like a flow chart (user, 2026-11-16: "there are now three 2a options.
The layout should be like a flow chart: top row is flow of first choice in drop down; second row is second dropdown
choice, third row in the flow is the third choice in the 2a drop down. At the end they all merge come back into
whatever node they have in common.").

- Start, on the left: STEP 1 (the art model) and STEP 2 (the 2a switch) stay where they are.
- Row 1 = 2a's first choice, trained_face: STEP 3 (pick her face), at the top.
- Row 2 = 2a's second choice, random_face: STEP 4 (Portrait Master), right under row 1.
- Row 3 = 2a's third choice, picture_conversion: STEP 12, under row 2.
- Rows 1 and 2 merge into the boxes they share: STEP 5 (the face router) and everything after it (STEP 6-11 and the
  plumbing) - moved to the right so they start after the wider of rows 1 and 2. Row 3 shares no box with them: it
  ends in its own Save Image.
- A note box 2b under 2a says this in plain words. Frames keep their contents (every box moves with its frame).
Edits in place; backup first. Overlaps are checked on the page afterwards (real drawn sizes).
"""
import json
import os

V05 = os.path.join(r"F:\Apps\freedom_system\REPO_comfyUI\user\default\workflows", "Freedom_SDXL_v05.json")
GAP = 300

NOTE_2B = r"""**STEP 2 - the three rows of this workflow** (2026-11-16)

STEP 2a decides which row runs when you press Run. The rows read left to right, like a flow chart:

- **Row 1 - trained_face** (2a's first choice): STEP 3, *pick her face* - her trained face LoRA.
- **Row 2 - random_face** (2a's second choice): STEP 4, *Portrait Master* - a new random face from its dials.
- **Row 3 - picture_conversion** (2a's third choice): STEP 12 - turns an existing picture (a game drawing) into a
  lifelike photo.

Rows 1 and 2 meet again at **STEP 5** (the face router): from there on both use the same boxes - STEP 6 LoRAs,
STEP 7 prompt, STEP 8 size, STEP 9 make the picture, STEP 10 repaint the face, STEP 11 see it & save it.
Row 3 shares no box with them and ends in its own Save Image (inside STEP 12).

**off** (2a's first entry) runs rows 1-2's shared path with no face words. In **picture_conversion** every box outside
STEP 2 and STEP 12 is greyed out and does not run; in the other choices STEP 12 is greyed out."""


def main():
    w = json.load(open(V05, encoding="utf-8"))
    G = {g["title"].split(" - ")[0]: g for g in w["groups"]}
    if any((n.get("title") or "").startswith("STEP 2b") for n in w["nodes"]):
        raise SystemExit("v05 is already laid out as a flow chart - not run again.")

    def members(g):
        x, y, ww, h = g["bounding"]
        return [n for n in w["nodes"] if x <= n["pos"][0] < x + ww and y <= n["pos"][1] < y + h]

    groups_nodes = {k: members(g) for k, g in G.items()}

    def move(key, dx, dy):
        g = G[key]
        g["bounding"][0] += dx
        g["bounding"][1] += dy
        for n in groups_nodes[key]:
            n["pos"] = [n["pos"][0] + dx, n["pos"][1] + dy]

    s3, s4 = G["STEP 3"]["bounding"], G["STEP 4"]["bounding"]
    x_rows = s3[0]
    # row 2 right under row 1, same left edge
    move("STEP 4", x_rows - s4[0], s3[1] + s3[3] + GAP - s4[1])
    s4 = G["STEP 4"]["bounding"]
    # row 3 under row 2
    s12 = G["STEP 12"]["bounding"]
    move("STEP 12", x_rows - s12[0], s4[1] + s4[3] + GAP - s12[1])
    # the shared tail starts after the wider of rows 1 and 2
    start = max(s3[0] + s3[2], s4[0] + s4[2]) + 400
    dx = start - G["STEP 5"]["bounding"][0]
    for key in ("STEP 5", "STEP 6", "STEP 7", "STEP 8", "STEP 9", "STEP 10", "STEP 11", "BEHIND THE SCENES"):
        move(key, dx, 0)
    # row labels on the frames
    G["STEP 3"]["title"] += "  (row 1: 2a = trained_face)"
    G["STEP 4"]["title"] += "  (row 2: 2a = random_face)"
    G["STEP 5"]["title"] += "  (rows 1 and 2 meet here)"
    G["STEP 12"]["title"] = G["STEP 12"]["title"].replace("(2a = picture_conversion; DDLC lifelike batch)",
                                                          "(row 3: 2a = picture_conversion; DDLC lifelike batch)")
    # 2b: the note under 2a, and the STEP 2 frame grows to hold it
    s2 = G["STEP 2"]["bounding"]
    a2 = next(n for n in w["nodes"] if n["type"] == "FreedomFaceSource")
    w["last_node_id"] += 1
    y2b = a2["pos"][1] + a2["size"][1] + 100
    w["nodes"].append({"id": w["last_node_id"], "type": "MarkdownNote", "pos": [a2["pos"][0], y2b], "size": [700, 700],
                       "flags": {}, "order": max(n.get("order", 0) for n in w["nodes"]) + 1, "mode": 0,
                       "inputs": [], "outputs": [], "title": "STEP 2b - the three rows (how this workflow flows)",
                       "properties": {}, "widgets_values": [NOTE_2B],
                       "color": a2.get("color"), "bgcolor": a2.get("bgcolor")})
    s2[3] = max(s2[3], y2b + 700 + 100 - s2[1])
    tmp = V05 + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(w, f, indent=2)
    os.replace(tmp, V05)
    for g in sorted(w["groups"], key=lambda g: (g["bounding"][1], g["bounding"][0])):
        print(g["bounding"], g["title"][:70])


if __name__ == "__main__":
    main()
