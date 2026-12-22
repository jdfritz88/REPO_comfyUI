"""Freedom_SDXL_v05: makes room in STEP 12 for the description charts that the loader boxes show
(web/part_description.js of freedom_checkpoint_prefix). First written 2026-11-25 for box 270 "New fashion editor:
Qwen-Image 2.1 edit"; since 2026-11-26 for every loader box whose file has a description: the 2511 editor, its
word-reader and its picture decoder, and the 2.1 word-reader and picture decoder.

Each box listed in NEEDS gets the height its chart needs (measured in the page, rounded up to the next 50: the canvas
snaps to 50) when it is shorter. Every box of the frame under its old bottom moves down by the same amount, so the
boxes keep their places relative to each other. The STEP 12 frame grows so it still holds them, and the script stops
without saving if any two boxes of the frame would overlap. A box already tall
enough is left alone, so the script can be run again at any time.
Run with ComfyUI's Python while no browser tab saves the workflow:  python make_room_v05_part_description.py"""
import json
import math

P = 'F:/Apps/freedom_system/REPO_comfyUI/user/default/workflows/Freedom_SDXL_v05.json'
# box id: the height it needs (LiteGraph computeSize in the page with the chart shown, 2026-11-25 / 2026-11-26).
# 200 "Where her clothes are" (scene path) has no chart: its settings reached under the box below it, found while
# checking the charts in the page on 2026-11-26
NEEDS = {129: 1313, 130: 1135, 131: 696, 270: 1603, 272: 887, 273: 613, 200: 484}
TITLE = 30                                     # a box's title bar sits above its position


def edges(n):
    x, y = n['pos']
    return x, y - TITLE, x + n['size'][0], y + n['size'][1]


def overlap(a, b):
    ax0, ay0, ax1, ay1 = edges(a)
    bx0, by0, bx1, by1 = edges(b)
    return ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1


w = json.load(open(P, encoding='utf-8'))
g = next(g for g in w['groups'] if g['title'].startswith('STEP 12 - picture conversion'))
fx, fy, fw, fh = g['bounding']
frame = [n for n in w['nodes'] if fx <= n['pos'][0] <= fx + fw and fy <= n['pos'][1] <= fy + fh]
N = {n['id']: n for n in frame}
grown = []
for i in sorted(NEEDS, key=lambda i: N[i]['pos'][1]):          # top to bottom
    box = N[i]
    tall = int(math.ceil((NEEDS[i] + 10) / 50.0) * 50)
    down = tall - box['size'][1]
    if down <= 0:
        continue
    x0, _, x1, old_bottom = edges(box)
    box['size'][1] = tall
    # everything in the frame under the box's old bottom moves down together, like a row put in: moving only its
    # column pushed the hair path onto the fashion row beside it (2026-11-26)
    moving = [n for n in frame if n is not box and n['pos'][1] - TITLE >= old_bottom]
    for m in moving:
        m['pos'][1] += down
    grown.append((i, tall, down, len(moving)))
for a in frame:
    for b in frame:
        assert a['id'] >= b['id'] or not overlap(a, b), ('overlap', a['id'], a.get('title', '')[:30], b['id'],
                                                         b.get('title', '')[:30])
bottom = max(n['pos'][1] + n['size'][1] for n in frame)
g['bounding'][3] = max(fh, bottom + 100 - fy)
raw = open(P, encoding='utf-8', newline='').read()
out = json.dumps(w, ensure_ascii=False, separators=(',', ':')) if '\n' not in raw.strip() else json.dumps(w, indent=2, ensure_ascii=False)
open(P, 'w', encoding='utf-8', newline='').write(out)
for i, tall, down, moved in grown:
    print('box %d %s: height %d (+%d), %d boxes moved down' % (i, N[i]['title'][:9], tall, down, moved))
print('ok: frame', g['bounding'])
