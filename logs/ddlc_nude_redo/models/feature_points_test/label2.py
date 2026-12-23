from PIL import Image, ImageDraw, ImageFont

font = ImageFont.truetype("arial.ttf", 30)
jobs = [
    ("yuri__menu_art_y.k13.to.png", "k13  depth 0.75 inside the grown mask - back held, arm kept, mound right, one sock left (progress)"),
    ("yuri__menu_art_y.k17.to.png", "k17  k13 + sock pass, no control, 'no socks, no shoes' - clothes now PASS (1322 px) but the frame zoomed and hair strands hang"),
]
for src, text in jobs:
    im = Image.open(src).convert("RGB")
    bar = 140
    out = Image.new("RGB", (im.width, im.height + bar), (255, 255, 255))
    out.paste(im, (0, bar))
    d = ImageDraw.Draw(out)
    words, line, y = text.split(), "", 14
    for w in words:
        if d.textlength(line + " " + w, font=font) > im.width - 40:
            d.text((18, y), line, fill=(0, 0, 0), font=font)
            y += 36
            line = w
        else:
            line = (line + " " + w).strip()
    d.text((18, y), line, fill=(0, 0, 0), font=font)
    out.save(src.replace(".to.png", ".labelled.jpg"), quality=88)
    print("ok", src)
