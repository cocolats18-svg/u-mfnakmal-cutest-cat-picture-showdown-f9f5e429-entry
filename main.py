#!/usr/bin/env python3
"""Cutest Cat Picture Showdown — original cartoon kitten drawn with Pillow.

Scene: a tiny orange kitten mid-yawn, wedged snugly in a cardboard box,
one paw draped over the rim, a red ball of yarn beside it. Warm soft
palette, clean centred composition, drawn entirely from code.
"""
import os
from PIL import Image, ImageDraw

W = H = 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(OUT, exist_ok=True)

img = Image.new("RGB", (W, H), (255, 226, 188))
d = ImageDraw.Draw(img)

# ---- soft background: warm wall + floor ----
d.rectangle([0, 0, W, 640], fill=(255, 224, 178))
d.rectangle([0, 640, W, H], fill=(232, 190, 150))
# gentle sun glow
for r in range(260, 0, -12):
    d.ellipse([512 - r, 210 - r, 512 + r, 210 + r], fill=(255, 236, 205))
d.ellipse([512 - 90, 210 - 90, 512 + 90, 210 + 90], fill=(255, 244, 214))

# ---- rug ----
d.ellipse([172, 700, 852, 980], fill=(214, 148, 132))
d.ellipse([212, 730, 812, 950], fill=(238, 186, 158))
d.ellipse([252, 760, 772, 920], fill=(250, 214, 184))

# ---- cardboard box ----
d.polygon([(300, 560), (724, 560), (700, 900), (324, 900)], fill=(196, 138, 84))
d.polygon([(300, 560), (724, 560), (700, 900), (324, 900)], outline=(140, 92, 52), width=6)
# box flaps
d.polygon([(300, 560), (400, 500), (512, 560), (424, 620)], fill=(214, 160, 100))
d.polygon([(724, 560), (624, 500), (512, 560), (600, 620)], fill=(178, 122, 70))
# tape strip
d.polygon([(492, 560), (532, 560), (524, 900), (500, 900)], fill=(226, 176, 112))
# box label heart
d.polygon([(360, 700), (390, 670), (420, 700), (390, 740)], fill=(214, 90, 90))

# ---- kitten body (sitting in box) ----
# ears
d.polygon([(400, 470), (430, 350), (478, 448)], fill=(245, 158, 66))
d.polygon([(624, 470), (594, 350), (546, 448)], fill=(245, 158, 66))
d.polygon([(416, 448), (432, 380), (462, 436)], fill=(255, 183, 197))
d.polygon([(608, 448), (592, 380), (562, 436)], fill=(255, 183, 197))
# head
d.ellipse([384, 400, 640, 620], fill=(250, 176, 88))
# stripes on head
for x0, x1 in [(440, 462), (500, 522), (562, 584)]:
    d.polygon([(x0, 408), (x1, 408), (x1 - 6, 452), (x0 + 6, 452)], fill=(226, 128, 48))
# closed happy eyes (curved)
d.arc([428, 470, 488, 530], start=200, end=340, fill=(90, 50, 30), width=8)
d.arc([536, 470, 596, 530], start=200, end=340, fill=(90, 50, 30), width=8)
# big yawn mouth
d.ellipse([482, 540, 542, 600], fill=(120, 40, 44))
d.ellipse([496, 566, 528, 592], fill=(255, 140, 150))
# nose
d.polygon([(500, 512), (524, 512), (512, 532)], fill=(214, 90, 110))
# whiskers
for y, dy in [(520, -14), (536, 0), (552, 14)]:
    d.line([(392, y), (452, y + dy)], fill=(120, 80, 50), width=4)
    d.line([(632, y), (572, y + dy)], fill=(120, 80, 50), width=4)
# blush
d.ellipse([420, 540, 462, 566], fill=(255, 150, 130))
d.ellipse([562, 540, 604, 566], fill=(255, 150, 130))

# ---- paw draped over box rim ----
d.ellipse([596, 560, 700, 640], fill=(250, 176, 88))
d.ellipse([600, 556, 700, 600], fill=(255, 200, 120))
for i, x in enumerate([612, 640, 668]):
    d.line([(x, 596), (x, 622)], fill=(226, 128, 48), width=4)

# ---- ball of yarn beside the box ----
d.ellipse([700, 780, 860, 940], fill=(214, 70, 70))
for a in range(0, 360, 30):
    d.arc([706, 786, 854, 934], start=a, end=a + 22, fill=(160, 40, 40), width=5)
d.line([(700, 830), (560, 900)], fill=(214, 70, 70), width=7)
d.line([(560, 900), (640, 940)], fill=(214, 70, 70), width=7)

# ---- floating hearts (freshness / cuteness) ----
def heart(cx, cy, s, color):
    d.ellipse([cx - s, cy - s, cx, cy + s // 3], fill=color)
    d.ellipse([cx, cy - s, cx + s, cy + s // 3], fill=color)
    d.polygon([(cx - s, cy), (cx + s, cy), (cx, cy + s)], fill=color)

heart(250, 300, 26, (240, 110, 110))
heart(790, 260, 20, (240, 110, 110))
heart(830, 430, 16, (245, 150, 150))

# ---- sleepy "Zzz" drifting up from the yawning kitten ----
d.text((660, 330), "Z", fill=(140, 92, 52))
d.text((700, 290), "z", fill=(160, 110, 70))
d.text((736, 254), "z", fill=(180, 130, 90))

# ---- tiny toy fish on the rug (the kitten's prize) ----
d.ellipse([220, 880, 320, 940], fill=(120, 180, 220))
d.polygon([(318, 896), (352, 876), (352, 934), (318, 924)], fill=(100, 160, 200))
d.ellipse([232, 896, 248, 912], fill=(40, 60, 80))
d.arc([280, 900, 306, 928], start=300, end=60, fill=(60, 110, 150), width=4)

img.save(os.path.join(OUT, "entry.png"), "PNG")
print("saved", os.path.join(OUT, "entry.png"))
