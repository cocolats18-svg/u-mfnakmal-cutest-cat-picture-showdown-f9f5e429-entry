#!/usr/bin/env python3
"""Cutest Cat Picture Showdown — original cartoon kitten, pure stdlib.

Scene: a tiny orange kitten mid-yawn, wedged snugly in a cardboard box,
one paw draped over the rim, a red ball of yarn beside it, a toy fish on
a rug. Warm soft palette, clean centred composition, drawn entirely from
code with a small software rasterizer (scanline fills, thick lines, arcs)
and a hand-rolled PNG encoder (zlib + struct).

No third-party imports: only os, sys, zlib, struct, math.
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def _row(y):
    return y * W * 3


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = _row(y) + x * 3
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]


def fill_rect(x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W - 1, x1)
    y1 = min(H - 1, y1)
    if x1 < x0 or y1 < y0:
        return
    span = bytes(color) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = _row(y) + x0 * 3
        buf[i:i + len(span)] = span


def fill_ellipse(cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    for y in range(max(0, cy - ry), min(H - 1, cy + ry) + 1):
        t = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - t * t)))
        x0 = max(0, cx - dx)
        x1 = min(W - 1, cx + dx)
        span = bytes(color) * (x1 - x0 + 1)
        i = _row(y) + x0 * 3
        buf[i:i + len(span)] = span


def fill_ellipse_box(x0, y0, x1, y1, color):
    """Ellipse inscribed in the bounding box, Pillow-style."""
    fill_ellipse((x0 + x1) // 2, (y0 + y1) // 2,
                 (x1 - x0) // 2, (y1 - y0) // 2, color)


def fill_polygon(points, color):
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    y0, y1 = max(0, min(ys)), min(H - 1, max(ys))
    n = len(points)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x_a, y_a = points[i]
            x_b, y_b = points[(i + 1) % n]
            if y_a == y_b:
                continue
            if (y_a <= yc < y_b) or (y_b <= yc < y_a):
                t = (yc - y_a) / (y_b - y_a)
                xs.append(x_a + t * (x_b - x_a))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.ceil(xs[k])))
            xb = min(W - 1, int(math.floor(xs[k + 1])))
            if xb >= xa:
                span = bytes(color) * (xb - xa + 1)
                i = _row(y) + xa * 3
                buf[i:i + len(span)] = span


def _disc(cx, cy, r, color):
    if r <= 0:
        set_px(cx, cy, color)
        return
    fill_ellipse(cx, cy, r, r, color)


def thick_line(x0, y0, x1, y1, color, width=1):
    r = max(0, width // 2)
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        t = s / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        _disc(x, y, r, color)


def poly_outline(points, color, width=1):
    n = len(points)
    for i in range(n):
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % n]
        thick_line(x0, y0, x1, y1, color, width)


def arc(x0, y0, x1, y1, start_deg, end_deg, color, width=1):
    """Arc of the ellipse inscribed in the box, Pillow-style angles.

    Pillow measures angles in degrees clockwise from 3 o'clock.
    An end angle smaller than the start wraps past 360, as in Pillow.
    """
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = (x1 - x0) / 2.0
    ry = (y1 - y0) / 2.0
    if end_deg < start_deg:
        end_deg += 360.0
    span = end_deg - start_deg
    steps = max(8, int(span / 3))
    prev = None
    for s in range(steps + 1):
        a = math.radians(start_deg + span * s / steps)
        x = int(round(cx + rx * math.cos(a)))
        y = int(round(cy + ry * math.sin(a)))
        if prev is not None:
            thick_line(prev[0], prev[1], x, y, color, width)
        prev = (x, y)


# ------------------------------------------------------------ tiny font
# 5x7 bitmaps, only the glyphs we need.
GLYPHS = {
    "Z": (
        "11111",
        "00001",
        "00010",
        "00100",
        "01000",
        "10000",
        "11111",
    ),
    "z": (
        "00000",
        "00000",
        "01110",
        "00010",
        "00100",
        "01000",
        "01110",
    ),
}


def draw_text(x, y, ch, scale, color):
    glyph = GLYPHS[ch]
    for gy, row in enumerate(glyph):
        for gx, bit in enumerate(row):
            if bit == "1":
                fill_rect(x + gx * scale, y + gy * scale,
                          x + gx * scale + scale - 1,
                          y + gy * scale + scale - 1, color)


def heart(cx, cy, s, color):
    fill_ellipse_box(cx - s, cy - s, cx, cy + s // 3, color)
    fill_ellipse_box(cx, cy - s, cx + s, cy + s // 3, color)
    fill_polygon([(cx - s, cy), (cx + s, cy), (cx, cy + s)], color)


# ---------------------------------------------------------------- scene
def draw_scene():
    # ---- soft background: warm wall + floor ----
    fill_rect(0, 0, W - 1, 640, (255, 224, 178))
    fill_rect(0, 640, W - 1, H - 1, (232, 190, 150))
    # gentle sun glow
    for r in range(260, 0, -12):
        fill_ellipse(512, 210, r, r, (255, 236, 205))
    fill_ellipse(512, 210, 90, 90, (255, 244, 214))

    # ---- rug ----
    fill_ellipse_box(172, 700, 852, 980, (214, 148, 132))
    fill_ellipse_box(212, 730, 812, 950, (238, 186, 158))
    fill_ellipse_box(252, 760, 772, 920, (250, 214, 184))

    # ---- cardboard box ----
    box = [(300, 560), (724, 560), (700, 900), (324, 900)]
    fill_polygon(box, (196, 138, 84))
    poly_outline(box, (140, 92, 52), 6)
    # box flaps
    fill_polygon([(300, 560), (400, 500), (512, 560), (424, 620)],
                 (214, 160, 100))
    fill_polygon([(724, 560), (624, 500), (512, 560), (600, 620)],
                 (178, 122, 70))
    # tape strip
    fill_polygon([(492, 560), (532, 560), (524, 900), (500, 900)],
                 (226, 176, 112))
    # box label heart
    fill_polygon([(360, 700), (390, 670), (420, 700), (390, 740)],
                 (214, 90, 90))

    # ---- kitten body (sitting in box) ----
    # ears
    fill_polygon([(400, 470), (430, 350), (478, 448)], (245, 158, 66))
    fill_polygon([(624, 470), (594, 350), (546, 448)], (245, 158, 66))
    fill_polygon([(416, 448), (432, 380), (462, 436)], (255, 183, 197))
    fill_polygon([(608, 448), (592, 380), (562, 436)], (255, 183, 197))
    # head
    fill_ellipse_box(384, 400, 640, 620, (250, 176, 88))
    # stripes on head
    for x0, x1 in [(440, 462), (500, 522), (562, 584)]:
        fill_polygon([(x0, 408), (x1, 408), (x1 - 6, 452), (x0 + 6, 452)],
                     (226, 128, 48))
    # closed happy eyes (curved)
    arc(428, 470, 488, 530, 200, 340, (90, 50, 30), 8)
    arc(536, 470, 596, 530, 200, 340, (90, 50, 30), 8)
    # big yawn mouth
    fill_ellipse_box(482, 540, 542, 600, (120, 40, 44))
    fill_ellipse_box(496, 566, 528, 592, (255, 140, 150))
    # nose
    fill_polygon([(500, 512), (524, 512), (512, 532)], (214, 90, 110))
    # whiskers
    for y, dy in [(520, -14), (536, 0), (552, 14)]:
        thick_line(392, y, 452, y + dy, (120, 80, 50), 4)
        thick_line(632, y, 572, y + dy, (120, 80, 50), 4)
    # blush
    fill_ellipse_box(420, 540, 462, 566, (255, 150, 130))
    fill_ellipse_box(562, 540, 604, 566, (255, 150, 130))

    # ---- paw draped over box rim ----
    fill_ellipse_box(596, 560, 700, 640, (250, 176, 88))
    fill_ellipse_box(600, 556, 700, 600, (255, 200, 120))
    for x in (612, 640, 668):
        thick_line(x, 596, x, 622, (226, 128, 48), 4)

    # ---- ball of yarn beside the box ----
    fill_ellipse_box(700, 780, 860, 940, (214, 70, 70))
    for a in range(0, 360, 30):
        arc(706, 786, 854, 934, a, a + 22, (160, 40, 40), 5)
    thick_line(700, 830, 560, 900, (214, 70, 70), 7)
    thick_line(560, 900, 640, 940, (214, 70, 70), 7)

    # ---- floating hearts (freshness / cuteness) ----
    heart(250, 300, 26, (240, 110, 110))
    heart(790, 260, 20, (240, 110, 110))
    heart(830, 430, 16, (245, 150, 150))

    # ---- sleepy "Zzz" drifting up from the yawning kitten ----
    draw_text(660, 330, "Z", 5, (140, 92, 52))
    draw_text(700, 290, "z", 4, (160, 110, 70))
    draw_text(736, 254, "z", 3, (180, 130, 90))

    # ---- tiny toy fish on the rug (the kitten's prize) ----
    fill_ellipse_box(220, 880, 320, 940, (120, 180, 220))
    fill_polygon([(318, 896), (352, 876), (352, 934), (318, 924)],
                 (100, 160, 200))
    fill_ellipse_box(232, 896, 248, 912, (40, 60, 80))
    arc(280, 900, 306, 928, 300, 60, (60, 110, 150), 4)  # gill (wraps)


# ---------------------------------------------------------------- PNG
def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        i = _row(y)
        raw += buf[i:i + W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


def main():
    draw_scene()
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png())
    print("saved", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
