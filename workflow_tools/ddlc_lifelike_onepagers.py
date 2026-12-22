r"""Eight one-page sheets for the DDLC lifelike batch (user, 2026-11-16), two per girl, same looks in the same order:
  onepager_<girl>_originals.png - her original game looks (the starting pictures in input\ddlc_looks)
  onepager_<girl>_lifelike.png  - her lifelike photos (game\ddae_lifelike, the ones the game shows)
Written to logs/ddlc_lifelike_2026-11-16/ (overwritten each run).  Run:  python ddlc_lifelike_onepagers.py
"""
import json, os
from PIL import Image, ImageDraw

REPO = r"F:\Apps\freedom_system\REPO_comfyUI"
INPUT = os.path.join(REPO, "input", "ddlc_looks")
GAME = os.path.join("F:" + os.sep, "Apps", "freedom_system", "app_cabinet", "Doki Doki AI Club", "game", "ddae_lifelike")
TOPIC = os.path.join(REPO, "logs", "ddlc_lifelike_2026-11-16")
T, COLS, LABEL = 320, 7, 16


def photo(l):
    return os.path.join(GAME, l["girl"].lower(), "%s__%s.png" % ((l["pose"] or "full").replace(" ", "-"), l["face"].replace(" ", "-")))


def sheet(looks, path_of, title, out):
    rows = (len(looks) + COLS - 1) // COLS
    im = Image.new("RGB", (COLS * T, 30 + rows * (T + LABEL)), (205, 205, 205))
    d = ImageDraw.Draw(im)
    d.text((8, 8), title, fill=(0, 0, 0))
    for i, l in enumerate(looks):
        x, y = (i % COLS) * T, 30 + (i // COLS) * (T + LABEL)
        p = path_of(l)
        if os.path.isfile(p):
            pic = Image.open(p).convert("RGBA").resize((T, T))
            bg = Image.new("RGBA", pic.size, (205, 205, 205, 255))
            bg.alpha_composite(pic)
            im.paste(bg.convert("RGB"), (x, y))
        else:
            d.text((x + 30, y + 70), "missing", fill=(150, 0, 0))
        d.text((x + 2, y + T), f"{l['girl'][0]} {l['pose'] or 'full'}/{l['face']}"[:44], fill=(0, 0, 0))
    im.save(out)
    print(out, im.size)


looks = json.load(open(os.path.join(INPUT, "_index.json"), encoding="utf-8"))
for girl in ("Monika", "Sayori", "Natsuki", "Yuri"):
    mine = sorted([l for l in looks if l["girl"] == girl], key=lambda l: (l["pose"] or "", l["face"]))
    g = girl.lower()
    sheet(mine, lambda l: os.path.join(INPUT, l["file"]),
          f"{girl} - original game looks ({len(mine)}), starting pictures made from the game's own pieces",
          os.path.join(TOPIC, f"onepager_{g}_originals.png"))
    sheet(mine, photo, f"{girl} - lifelike photos ({len(mine)}), what the game shows now (Freedom_SDXL_v05 STEP 12)",
          os.path.join(TOPIC, f"onepager_{g}_lifelike.png"))
