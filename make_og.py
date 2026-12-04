#!/usr/bin/env python3
"""Generate public/og.png (1200x630 share-card art): near-black ink, barber-pole rails,
serif wordmark, factual line. Shop identity only — no builder/preview markers."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
INK = (21, 22, 28); INK2 = (30, 32, 42); BONE = (245, 240, 230); DIM = (169, 172, 188)
RED = (183, 39, 59); BLUE = (44, 78, 126); BRASS = (184, 137, 47); EDGE = (217, 209, 188)

def font(sz, serif=True):
    for cand in (["Iowan Old Style.ttc"], ["Georgia.ttf"], ["Times New Roman.ttf"], ["Helvetica.ttc"]) if serif else ([], ["Helvetica.ttc"]):
        for p in cand:
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()

im = Image.new("RGB", (W, H), INK)
d = ImageDraw.Draw(im)

def stripe_band(y0, y1, hgt=18):
    x = -hgt
    i = 0
    cols = [RED, BONE, BLUE, BONE]
    while x < W + hgt:
        col = cols[i % 4]
        d.polygon([(x, y0), (x + hgt, y0), (x, y1), (x - hgt, y1)], fill=col)
        x += hgt
        i += 1
    d.rectangle((0, y0, W, y0 + 3), fill=BONE)
    d.rectangle((0, y1 - 3, W, y1), fill=BONE)

stripe_band(0, 42)
stripe_band(H - 42, H)

# barber-pole capsule on the right
cx0, cx1 = 968, 1064
top, bot = 120, 510
r = (cx1 - cx0) // 2
mask = Image.new("L", (W, H), 0)
dm = ImageDraw.Draw(mask)
dm.rounded_rectangle((cx0, top, cx1, bot), radius=r, fill=255)
pole = Image.new("RGB", (W, H), BONE)
dp = ImageDraw.Draw(pole)
step = 44
i = 0
y = top - 260
while y < bot + 120:
    col = RED if i % 2 == 0 else BLUE
    dp.polygon([(cx0 - 20, y + 130), (cx1 + 20, y), (cx1 + 20, y + step), (cx0 - 20, y + 130 + step)], fill=col)
    y += step * 2
    i += 1
im.paste(pole, (0, 0), mask)
d.rounded_rectangle((cx0, top, cx1, bot), radius=r, outline=BONE, width=4)
d.rounded_rectangle((cx0 - 14, top - 22, cx1 + 14, top - 4), radius=9, fill=BONE)
d.rounded_rectangle((cx0 - 14, bot + 4, cx1 + 14, bot + 22), radius=9, fill=BONE)

x0 = 74
d.text((x0, 84), "MURFREESBORO, TENNESSEE", font=font(24), fill=BRASS)
d.text((x0, 138), "ROCKY'S CLASSIC", font=font(76), fill=BONE)
d.text((x0, 224), "BARBERSHOP", font=font(76), fill=BONE)
d.rectangle((x0, 332, x0 + 300, 336), fill=RED)
d.text((x0, 366), "Hot towels · Straight razor shaves", font=font(30), fill=BONE)
d.text((x0, 412), "· Great haircuts ·", font=font(30), fill=BONE)
d.text((x0, 486), "2962 S. Rutherford Blvd, Suite E · open daily 10 a.m.–7 p.m., closed Sunday", font=font(21), fill=DIM)
d.text((x0, 520), "walk-ins & appointments · (615) 900-8473", font=font(21), fill=DIM)

im.save("/Users/rleon/sites/rockys-classic-barbershop-murfreesboro/public/og.png")
print("wrote og.png", im.size)
