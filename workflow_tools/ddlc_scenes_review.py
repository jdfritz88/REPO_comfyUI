r"""Review page for the DDLC story scenes: every scene version as the original drawing next to its lifelike photo,
labelled with its name. Written to logs\ddlc_lifelike_2026-11-16\review_scenes.png (overwritten each run).
Run:  python ddlc_scenes_review.py
"""
import json
import os

from PIL import Image, ImageDraw

REPO = r"F:\Apps\freedom_system\REPO_comfyUI"
INPUT = os.path.join(REPO, "input", "ddlc_scenes")
TOPIC = os.path.join(REPO, "logs", "ddlc_lifelike_2026-11-16")
W, H, COLS, LABEL = 400, 225, 2, 18    # each pair is drawing | photo; two pairs per row


def main():
    with open(os.path.join(INPUT, "_index.json"), encoding="utf-8") as f:
        scenes = json.load(f)
    rows = (len(scenes) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * W * 2 + (COLS - 1) * 10, rows * (H + LABEL)), (205, 205, 205))
    d = ImageDraw.Draw(sheet)
    for i, s in enumerate(scenes):
        x, y = (i % COLS) * (W * 2 + 10), (i // COLS) * (H + LABEL)
        for j, path in enumerate((os.path.join(INPUT, s["file"]), os.path.join(TOPIC, "scenes", s["file"]))):
            if os.path.isfile(path):
                with Image.open(path) as im:
                    sheet.paste(im.convert("RGB").resize((W, H)), (x + j * W, y))
            else:
                d.text((x + j * W + 150, y + 100), "not made yet", fill=(120, 0, 0))
        d.text((x + 4, y + H + 3), s["name"], fill=(0, 0, 0))
    out = os.path.join(TOPIC, "review_scenes.png")
    sheet.save(out)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
