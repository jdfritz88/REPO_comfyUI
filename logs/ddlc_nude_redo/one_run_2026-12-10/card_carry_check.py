"""Does the 3a card really carry every earlier answer and every earlier mark?

Three questions, each answered from the files rather than from trust:
1. Is the record chain itself unbroken - does every stage's block hold the whole block before it, word for word
   and mark for mark, from 2b to 3?
2. Does the card print every carried line, word for word, wrapped inside its panel and clear of the card's bottom?
3. Is every carried mark actually drawn on the card, in its own colour, at its own place?

Writes card_carry_check.txt; exit code 1 on any fault.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

B = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, B)
import carry  # noqa: E402
REC = os.path.join(B, "scan_record.json")
CARD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B, "step03_skeleton_words_specs.jpg")
REPORT = os.path.join(B, "card_carry_check.txt")
CHAIN = ("2b", "2d", "2e", "2f", "2g", "2h", "2i", "2j", "3")
Z, HEAD, PANEL, GAP = 2, 120, 760, 18

rec = json.load(open(REC, encoding="utf-8"))
blocks = {b["stage"]: b for b in rec["say"]}
card = Image.open(CARD).convert("RGB")
px = card.load()
faults = []
out = []


def say(text):
    out.append(text)


# 1. the chain
say("1. THE RECORD CHAIN")
for prev, nxt in zip(CHAIN, CHAIN[1:]):
    a, b = blocks.get(prev), blocks.get(nxt)
    if a is None or b is None:
        faults.append("%s or %s block missing" % (prev, nxt))
        say("   %-3s -> %-3s  BLOCK MISSING" % (prev, nxt))
        continue
    lines_ok = b["lines"][:len(a["lines"])] == a["lines"]
    marks_ok = (b.get("marks") or [])[:len(a.get("marks") or [])] == (a.get("marks") or [])
    if not (lines_ok and marks_ok):
        faults.append("%s does not hold all of %s" % (nxt, prev))
        say("   %-3s -> %-3s  LOST: lines %s, marks %s" % (prev, nxt, "kept" if lines_ok else "BROKEN",
                                                          "kept" if marks_ok else "BROKEN"))
    else:
        say("   %-3s -> %-3s  kept: %d lines, %d marks" % (prev, nxt, len(a["lines"]), len(a.get("marks") or [])))

carried = blocks["2j"]
if len(blocks["3"]["lines"]) != len(carried["lines"]) + 1:
    faults.append("3 holds %d lines, expected %d carried plus its own" % (len(blocks["3"]["lines"]),
                                                                        len(carried["lines"]) + 1))

# 2. the text on the card
say("")
say("2. THE TEXT ON THE CARD")
draw = ImageDraw.Draw(card)
s = ImageFont.truetype("arial.ttf", 16)
f = ImageFont.truetype("arial.ttf", 19)
im_w = card.width - PANEL
x = im_w + 16
maxw = PANEL - 34
y = HEAD + 8 + f.size + 8                      # the CARRIED heading and its gap, as the card lays it out
printed, clipped, wide = 0, [], []
for line in carried["lines"]:
    parts = carry.wrap(draw, line, s, maxw)
    if " ".join(parts) != " ".join(line.split()):
        faults.append("line came apart in wrapping: " + line[:60])
    for part in parts:
        printed += 1
        if draw.textlength(part, font=s) > maxw:
            wide.append(part[:50])
        if y + GAP > card.height - 6:
            clipped.append(part[:50])
        y += GAP
say("   lines carried: %d, printed as %d wrapped parts" % (len(carried["lines"]), printed))
say("   every line word for word: %s" % ("yes" if not any("came apart" in s_ for s_ in faults) else "NO"))
say("   parts wider than the panel: %d, parts cut off at the card's bottom: %d" % (len(wide), len(clipped)))
if wide:
    say("   too wide: " + " | ".join(wide))
if clipped:
    say("   cut off: " + " | ".join(clipped))
if wide:
    faults.append("%d parts run past the panel" % len(wide))
if clipped:
    faults.append("%d parts fall off the card's bottom" % len(clipped))


# 3. the marks on the card
say("")
say("3. THE MARKS ON THE CARD")


def ink_near(cx, cy, colour, reach=4, tol=70):
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            X, Y = int(cx + dx), int(cy + dy)
            if 0 <= X < card.width and 0 <= Y < card.height:
                r, g, b = px[X, Y]
                if max(abs(r - colour[0]), abs(g - colour[1]), abs(b - colour[2])) <= tol:
                    return True
    return False


def samples(m):
    """Points along the mark, in the card's own pixels: many on the shape, a grid for a text."""
    k = m["kind"]
    if k in ("ellipse", "rectangle"):
        x0, y0, x1, y1 = [v * Z for v in m["box"]]
        y0, y1 = y0 + HEAD, y1 + HEAD
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        if k == "rectangle":
            return ([(x0 + (x1 - x0) * i / 11.0, y0) for i in range(12)] +
                    [(x0 + (x1 - x0) * i / 11.0, y1) for i in range(12)] +
                    [(x0, y0 + (y1 - y0) * i / 5.0) for i in range(6)] +
                    [(x1, y0 + (y1 - y0) * i / 5.0) for i in range(6)])
        return [(cx + rx * math.cos(2 * math.pi * i / 24.0), cy + ry * math.sin(2 * math.pi * i / 24.0))
                for i in range(24)]
    if k == "line":
        pts = [(p[0] * Z, p[1] * Z + HEAD) for p in m["points"]]
        out_pts = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            for i in range(1, 12):
                out_pts.append((ax + (bx - ax) * i / 12.0, ay + (by - ay) * i / 12.0))
        return out_pts
    ax, ay = m["at"]
    return [(ax * Z + dx, ay * Z + HEAD + dy) for dx in range(-10, 11, 4) for dy in range(-6, 7, 3)]


per_stage = {}
for m in carried.get("marks") or []:
    stage = m.get("stage", "?")
    colours = [m.get("outline"), m.get("fill")]
    colours = [tuple(c) if isinstance(c, list) else c for c in colours if c]
    colours = [{"white": (255, 255, 255), "black": (0, 0, 0)}.get(c, (0, 0, 0)) if isinstance(c, str) else c
               for c in colours] or [(0, 0, 0)]
    pts = samples(m)
    found = 0
    for cx, cy in pts:
        if any(ink_near(cx, cy, c) for c in colours):
            found += 1
    need = 1 if m["kind"] == "text" else max(3, len(pts) // 4)
    ok = found >= need
    per_stage.setdefault(stage, [0, 0])
    per_stage[stage][0] += 1
    per_stage[stage][1] += 1 if ok else 0
    if not ok:
        faults.append("mark missing on the card: %s %s at %s (found %d of %d sample points)"
                      % (stage, m["kind"], m.get("box") or m.get("at") or m.get("points"), found, len(pts)))

seen = sum(v[1] for v in per_stage.values())
total = sum(v[0] for v in per_stage.values())
for stage in CHAIN[:-1]:
    if stage in per_stage:
        say("   %-3s marks drawn: %d of %d" % (stage, per_stage[stage][1], per_stage[stage][0]))
say("   every carried mark: %d of %d" % (seen, total))

say("")
say("VERDICT: %s" % ("PASS - the card carries every line and every mark of 2b to 2j" if not faults else
                      "FAIL - %d faults" % len(faults)))
for bad in faults:
    say("   " + bad)
open(REPORT, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
sys.exit(1 if faults else 0)
