from PIL import Image, ImageDraw, ImageFont

P = r"F:\Apps\freedom_system\REPO_comfyUI\logs\ddlc_nude_redo\one_run_2026-12-10"
ITEMS = [
    ("keep_run1_overlap.png", "TEST 1 - recorded points taken as they are, overlap accepted (try 03)", (0, 0, 0)),
    ("keep_run2_nojoints.png", "TEST 2 - hidden joints dropped, the words carry each one (try 04). THIS IS THE ONE "
                               "INSTALLED IN upto50e", (160, 0, 0)),
    ("keep_run3_lora.png", "TEST 3 - the angle LoRA installed (try 05)", (0, 0, 0)),
    ("keep_run4_sidewords.png", "TEST 4 - the side view named in the files (try 06)", (0, 0, 0)),
    ("keep_try08_drops.png", "TODAY try 08 - the drop reaching the paint: far arm gone, but softer, hair spiked, far "
                             "foot missing", (0, 90, 0)),
]

W = 344
FONT = ImageFont.truetype("arial.ttf", 14)
im0 = Image.open(P + "\\" + ITEMS[0][0])
H = int(im0.height * W / im0.width)
probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))


def wrap(text, width):
    out, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if not cur or probe.textlength(trial, font=FONT) <= width:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


blocks = [wrap(lbl, W - 16) for _, lbl, _ in ITEMS]
BAR = 18 * max(len(b) for b in blocks) + 12
sheet = Image.new("RGB", (W * len(ITEMS), BAR + H + 6), (255, 255, 255))
d = ImageDraw.Draw(sheet)
for i, (name, label, colour) in enumerate(ITEMS):
    im = Image.open(P + "\\" + name).convert("RGB").resize((W, H), Image.LANCZOS)
    sheet.paste(im, (i * W, BAR))
    d.rectangle([i * W, BAR, i * W + W - 1, BAR + H], outline=(190, 190, 190))
    y = 6
    for part in blocks[i]:
        d.text((i * W + 8, y), part, fill=colour, font=FONT)
        y += 18
sheet.save(P + r"\_tests_labelled.png")
print(P + r"\_tests_labelled.png", sheet.size)
