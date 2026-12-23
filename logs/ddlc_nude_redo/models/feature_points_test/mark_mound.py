from PIL import Image, ImageDraw, ImageFont

src = "yuri__menu_art_y.k13.to.png"
im = Image.open(src).convert("RGB")
d = ImageDraw.Draw(im)
font = ImageFont.truetype("arial.ttf", 30)

d.ellipse((628, 830, 790, 950), outline=(255, 0, 0), width=7)
d.text((800, 820), "the tuft as painted: top of the buttock cleft", fill=(255, 0, 0), font=font)

d.ellipse((596, 1010, 726, 1210), outline=(0, 120, 255), width=7)
d.text((732, 1120), "where the mound is: front, between the thighs, hidden", fill=(0, 120, 255), font=font)

im.save("yuri__menu_art_y.k13.mound-marked.jpg", quality=90)
im.crop((350, 780, 1152, 1300)).save("yuri__menu_art_y.k13.mound-closeup.jpg", quality=92)
print("ok")
