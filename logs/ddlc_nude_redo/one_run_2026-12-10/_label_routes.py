from PIL import Image, ImageDraw, ImageFont

P = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
ITEMS = [
    ("step04a_try14.png", "ROUTE 1  (try 14)  her own picture handed whole as a reference",
     "the hair comes back as separate clumps and loose thrown strands - the only route that moved - "
     "at the cost of a soft, painterly picture", (0, 110, 0)),
    ("step04a_try15.png", "ROUTE 2  (try 15)  the same reference, only over the hair mask",
     "no visible change: still one curtain", (160, 0, 0)),
    ("step04a_try16.png", "ROUTE 3  (try 16)  her hair's line drawing as the guide picture",
     "two thin wisps, no real change", (160, 0, 0)),
    ("step04a_try17.png", "ROUTE 4  (try 17)  the Krea2 detail LoRA over the hair mask",
     "no visible change", (160, 0, 0)),
]
NUMBERS = "every try, the same numbers: facing unclear, missing 0, hidden yet painted 9, clothes 0 px, faults 0"

W = 380
FONT = ImageFont.truetype("arial.ttf", 14)
BOLD = ImageFont.truetype("arialbd.ttf", 14)
im0 = Image.open(P + "\\" + ITEMS[0][0])
H = int(im0.height * W / im0.width)
probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))


def wrap(text, font, width):
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if not cur or probe.textlength(trial, font=font) <= width:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


blocks = [(wrap(t, BOLD, W - 20), wrap(s, FONT, W - 20)) for _, t, s, _ in ITEMS]
BAR = 20 + 18 * max(len(b[0]) + len(b[1]) for b in blocks)
TITLE_TXT = ("Four routes for her hair's shape, one seed (20261216) and the same settings in all four - the route is the "
             "only difference. The checks cannot tell them apart; only the eye can.")
TITLE = wrap(TITLE_TXT, BOLD, W * 4 - 20)
TOP = 8 + 19 * len(TITLE) + 24
sheet = Image.new("RGB", (W * 4, TOP + BAR + H + 6), (255, 255, 255))
d = ImageDraw.Draw(sheet)
y = 8
for part in TITLE:
    d.text((10, y), part, fill=(0, 0, 0), font=BOLD)
    y += 19
d.text((10, y + 2), NUMBERS, fill=(90, 90, 90), font=FONT)
for i, (name, label, note, colour) in enumerate(ITEMS):
    im = Image.open(P + "\\" + name).convert("RGB").resize((W, H), Image.LANCZOS)
    sheet.paste(im, (i * W, TOP + BAR))
    d.rectangle([i * W, TOP + BAR, i * W + W - 1, TOP + BAR + H], outline=(190, 190, 190))
    yy = TOP + 6
    for part in blocks[i][0]:
        d.text((i * W + 10, yy), part, fill=colour, font=BOLD)
        yy += 18
    for part in blocks[i][1]:
        d.text((i * W + 10, yy), part, fill=(90, 90, 90), font=FONT)
        yy += 18
sheet.save(P + r"\_routes_labelled.png")
print(P + r"\_routes_labelled.png", sheet.size)
