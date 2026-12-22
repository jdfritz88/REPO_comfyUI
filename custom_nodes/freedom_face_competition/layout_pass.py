# Layout pass for the Face Competition workflow (user, 2026-11-03: "FIX IT" - no box may lie on another).
# The sizes written in the builder are not the sizes the page draws (boxes grow to fit their dials and our add-on
# panels), so this pass uses the sizes measured in the open page: drawn_sizes.json, node id -> [width, height],
# height including the 30-pixel title bar (exported with LGraphNode.getBounding()).
# It keeps each frame's boxes in the builder's reading order (columns left to right, top to bottom inside a column),
# stacks them with a gap, then places the frames themselves so no two touch. Everything sits on the 50 grid.
import json, math, os

TITLE = 30          # a box's title bar, drawn above its position
GAP = 20            # at least this much space between two boxes
FRAME_TOP = 100     # from a frame's top edge to its first box's position (room for the frame's own title)
PAD = 50            # frame edge to boxes on the left, right and bottom
COL_GAP = 50
FRAME_GAP = 100


def up50(v):
    return int(math.ceil(v / 50.0) * 50)


def _inside(pos, b):
    return b[0] <= pos[0] < b[0] + b[2] and b[1] <= pos[1] < b[1] + b[3]


def _flow(members, size):
    """Lays out one frame's boxes from (0, 0); returns {id: [x, y]} and the content's width and height."""
    cols = []
    for n in sorted(members, key=lambda n: (n["pos"][0], n["pos"][1], n["id"])):
        if cols and n["pos"][0] < cols[-1][0] + 100:
            cols[-1][1].append(n)
        else:
            cols.append([n["pos"][0], [n]])
    out, x, height = {}, 0, 0
    for _, col in cols:
        y = 0
        col.sort(key=lambda n: (n["pos"][1], n["id"]))
        for n in col:
            w, h = size(n)
            out[n["id"]] = [x, y]
            height = max(height, y - TITLE + h)
            y = up50(y + h + GAP)
        x = up50(x + max(size(n)[0] for n in col) + COL_GAP)
    return out, x - COL_GAP, height


def apply(nodes, groups, sizes_file):
    drawn = json.load(open(sizes_file, encoding="utf-8"))

    def size(n):
        w, h = drawn.get(str(n["id"]), [n["size"][0], n["size"][1] + TITLE])
        return max(w, n["size"][0]), max(h, n["size"][1] + TITLE)

    # which frame each box belongs to: the frame its position lies in; if none, the main frame of its method
    member = {i: [] for i in range(len(groups))}
    free = []
    tag_home = {"1": "METHOD 1  -", "2": "METHOD 2  -", "3": "METHOD 3  -", "4": "METHOD 4  -", "5": "METHOD 5  -"}
    for n in nodes:
        hits = [i for i, g in enumerate(groups) if _inside(n["pos"], g["bounding"])]
        if hits:
            member[min(hits, key=lambda i: groups[i]["bounding"][2] * groups[i]["bounding"][3])].append(n)
            continue
        tag = n["properties"].get("freedom_method")
        home = [i for i, g in enumerate(groups) if tag in tag_home and g["title"].startswith(tag_home[tag])]
        (member[home[0]] if home else free).append(n)

    def frame(i):
        return groups[i]["title"]

    def find(prefix):
        return [i for i in range(len(groups)) if frame(i).startswith(prefix)][0]

    # left column: the loose read-me notes, then SHARED; to its right, rows of frames in the old reading order
    rows = [["METHOD 1  -", "METHOD 1 + MEDIAPIPE", "METHOD 2  -"],
            ["METHOD 3  -", "METHOD 4  -", "METHOD 3 + MEDIAPIPE"],
            ["METHOD 5  -", "METHOD 5 + MEDIAPIPE"],
            ["HAIR TOOLS"], ["METHOD 1 HAIR FIX"], ["METHOD 4 HAIR FIX"]]
    placed = set()

    def put(i, fx, fy):
        rel, cw, ch = _flow(member[i], size)
        for n in member[i]:
            n["pos"] = [fx + PAD + rel[n["id"]][0], fy + FRAME_TOP + rel[n["id"]][1]]
            n["size"] = [size(n)[0], size(n)[1] - TITLE]
        groups[i]["bounding"] = [fx, fy, up50(PAD + cw + PAD), up50(FRAME_TOP + ch + PAD)]
        placed.add(i)
        return groups[i]["bounding"]

    # loose notes (no frame): one column at the far left, from y 0
    y = 50                                   # a box's position; its title bar is drawn 30 above it
    for n in sorted(free, key=lambda n: (n["pos"][1], n["id"])):
        w, h = size(n)
        n["pos"] = [0, y]
        n["size"] = [w, h - TITLE]
        y = up50(y + h + GAP)
    left_w = max([size(n)[0] for n in free] or [0])
    b = put(find("SHARED"), 0, up50(y + FRAME_GAP) if free else 0)
    left_w = max(left_w, b[2])
    x0 = up50(left_w + FRAME_GAP)
    y = 0
    for row in rows:
        x, bottom = x0, y
        for prefix in row:
            b = put(find(prefix), x, y)
            x = up50(b[0] + b[2] + FRAME_GAP)
            bottom = max(bottom, b[1] + b[3])
        y = up50(bottom + FRAME_GAP)
    missing = [frame(i) for i in range(len(groups)) if i not in placed]
    assert not missing, missing
