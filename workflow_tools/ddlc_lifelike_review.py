"""Review sheets for the DDLC lifelike batch: for each girl, every look as drawing | photo, with its face word.
Written to logs/ddlc_lifelike_2026-11-16/review_<girl>.png (one sheet per girl, overwritten each time).
Run:  python ddlc_lifelike_review.py
"""
import json
import os

from PIL import Image, ImageDraw

REPO = r"F:\Apps\freedom_system\REPO_comfyUI"
INPUT = os.path.join(REPO, "input", "ddlc_looks")
TOPIC = os.path.join(REPO, "logs", "ddlc_lifelike_2026-11-16")
PICS = os.path.join(TOPIC, "pictures")
T = 200          # thumbnail size
COLS = 4         # pairs per row


def main():
    looks = json.load(open(os.path.join(INPUT, "_index.json"), encoding="utf-8"))
    for girl in ("Monika", "Sayori", "Natsuki", "Yuri"):
        mine = [l for l in looks if l["girl"] == girl]
        rows = (len(mine) + COLS - 1) // COLS
        sheet = Image.new("RGB", (COLS * T * 2, rows * (T + 18)), (205, 205, 205))
        d = ImageDraw.Draw(sheet)
        for i, l in enumerate(mine):
            x, y = (i % COLS) * T * 2, (i // COLS) * (T + 18)
            for j, path in enumerate((os.path.join(INPUT, l["file"]), os.path.join(PICS, l["file"]))):
                if os.path.isfile(path):
                    im = Image.open(path).convert("RGBA").resize((T, T))
                    bg = Image.new("RGBA", im.size, (205, 205, 205, 255))
                    bg.alpha_composite(im)
                    sheet.paste(bg.convert("RGB"), (x + j * T, y))
                else:
                    d.text((x + j * T + 60, y + 90), "not made yet", fill=(120, 0, 0))
            d.text((x + 4, y + T + 2), f"{l['pose'] or 'full'} / {l['face']}", fill=(0, 0, 0))
        out = os.path.join(TOPIC, f"review_{girl.lower()}.png")
        sheet.save(out)
        print(out)


if __name__ == "__main__":
    main()
