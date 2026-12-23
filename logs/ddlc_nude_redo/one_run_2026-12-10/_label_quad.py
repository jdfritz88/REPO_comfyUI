from PIL import Image, ImageDraw, ImageFont

P = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
SEED = "seed 20261216 (the same seed in all four)"
ITEMS = [
    ("keep_quad_1_nolever_nolora.png", "1 - NO run 2 lever | NO LoRA", "facing unclear, missing 0, hidden yet painted 9",
     (0, 0, 0)),
    ("keep_quad_2_lever_nolora.png", "2 - YES run 2 lever | NO LoRA", "facing unclear, missing 0, hidden yet painted 9",
     (0, 0, 0)),
    ("keep_quad_3_nolever_lora.png", "3 - NO run 2 lever | YES LoRA", "facing three-quarter, missing 1 (near wrist), "
     "hidden yet painted 3", (0, 0, 0)),
    ("keep_quad_4_lever_lora.png", "4 - YES run 2 lever | YES LoRA", "facing three-quarter, missing 0, hidden yet "
     "painted 3", (0, 90, 0)),
]

W = 400
FONT = ImageFont.truetype("arial.ttf", 15)
BOLD = ImageFont.truetype("arialbd.ttf", 15)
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
BAR = 26 + 20 * max(len(b[1]) for b in blocks)
TITLE_TXT = ("Four tries, one seed, two switches: does the run 2 lever or the LoRA change the picture?  (lever = try 04's "
             "own: window 0-0.2 and the don't-want words kept; no lever = window 0-0.3 and the don't-want words removed. "
             + SEED + ")")
TITLE_LINES = wrap(TITLE_TXT, BOLD, W * 4 - 20)
TITLE = 8 + 20 * len(TITLE_LINES)
sheet = Image.new("RGB", (W * 4, TITLE + BAR + H + 6), (255, 255, 255))
d = ImageDraw.Draw(sheet)
ty = 8
for part in TITLE_LINES:
    d.text((10, ty), part, fill=(0, 0, 0), font=BOLD)
    ty += 20
for i, (name, label, nums, colour) in enumerate(ITEMS):
    im = Image.open(P + "\\" + name).convert("RGB").resize((W, H), Image.LANCZOS)
    sheet.paste(im, (i * W, TITLE + BAR))
    d.rectangle([i * W, TITLE + BAR, i * W + W - 1, TITLE + BAR + H], outline=(190, 190, 190))
    y = TITLE + 6
    for part in blocks[i][0]:
        d.text((i * W + 10, y), part, fill=colour, font=BOLD)
        y += 20
    for part in blocks[i][1]:
        d.text((i * W + 10, y), part, fill=(90, 90, 90), font=FONT)
        y += 20
sheet.save(P + r"\_quad_labelled.png")
print(P + r"\_quad_labelled.png", sheet.size)
