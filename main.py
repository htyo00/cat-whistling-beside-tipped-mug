#!/usr/bin/env python3
"""The cat clearly did not knock over that mug.

A square visual-comedy picture drawn entirely in code with the Python
standard library: an orange tabby sits primly beside a tipped red coffee
mug, whistling at the ceiling with one paw raised in a shrug, while a
single coffee droplet hangs from that paw and the spill spreads toward it.

The scene is rasterised at twice the final size and box-downsampled, so
edges stay smooth without any third-party imaging library.  The grader
runs this file and reads /output/entry.png (1024 by 1024, under 1 MiB).
"""

import math
import os
import struct
import zlib

S = 2            # supersampling factor
W = 1024         # final width and height
CW = W * S       # canvas width and height

# Palette: teal kitchen wall, pale wooden table, orange tabby, red mug.
# The table stays light so the dark coffee spill reads at a glance.
WALL_TOP = (40, 96, 100)
WALL_BOT = (24, 62, 68)
WALL_LIGHT = (48, 110, 112)
TABLE_TOP = (202, 154, 100)
TABLE_BOT = (162, 112, 66)
TABLE_EDGE = (112, 74, 42)
FUR = (233, 140, 64)
FUR_DARK = (198, 104, 42)
FUR_LIGHT = (247, 178, 104)
CREAM = (253, 239, 216)
PINK = (241, 152, 152)
NOSE = (215, 97, 111)
EYE_GREEN = (58, 148, 94)
INK = (38, 28, 24)
MUG_RED = (200, 48, 54)
MUG_DARK = (152, 30, 40)
MUG_LIGHT = (232, 102, 100)
COFFEE = (66, 36, 20)
COFFEE_LIGHT = (128, 82, 46)
CREMA = (196, 148, 96)
TABLE_SHADOW = (132, 88, 50)
NOTE = (253, 226, 152)
STEAM = (216, 234, 232)

canvas = [bytearray(CW * 3) for _ in range(CW)]


def _row_fill(y, x0, x1, color):
    if y < 0 or y >= CW:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    row = canvas[y]
    row[x0 * 3:(x1 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x, y, w, h, color):
    for yy in range(int(y * S), int((y + h) * S)):
        _row_fill(yy, int(x * S), int((x + w) * S) - 1, color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _row_fill(yy, int(cx - dx), int(cx + dx), color)


def polygon(points, color):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _row_fill(yy, int(nodes[i]), int(nodes[i + 1]), color)


def capsule(x1, y1, x2, y2, r, color):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(dist / max(2.0, r * 0.45)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, color)


def arc(cx, cy, rx, ry, a0, a1, r, color):
    steps = max(8, int(abs(a1 - a0) * 40))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a), r, r, color)


def rotated_ellipse(cx, cy, rx, ry, angle, color):
    pts = []
    ca, sa = math.cos(angle), math.sin(angle)
    for i in range(56):
        a = 2 * math.pi * i / 56
        ex, ey = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    polygon(pts, color)


def gradient(y0, y1, top, bot):
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0))
        color = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        rect(0, y, W, 1, color)


def background():
    gradient(0, 692, WALL_TOP, WALL_BOT)
    # Diagonal shaft of window light falling toward the mug.
    polygon([(600, 0), (1024, 0), (1024, 692), (856, 692)], WALL_LIGHT)
    rect(0, 556, W, 9, (20, 52, 58))          # wainscot rail
    # Pale wooden table; its front edge meets the wall at y=692.
    gradient(692, 1024, TABLE_TOP, TABLE_BOT)
    rect(0, 688, W, 8, TABLE_EDGE)
    for x in (170, 450, 720, 940):            # plank seams
        capsule(x, 706, x - 66, 1024, 3, TABLE_EDGE)
    capsule(0, 826, 1024, 800, 2, (178, 128, 78))
    # Framed fish print the cat is pointedly not looking at.
    rect(756, 84, 198, 152, (234, 222, 198))
    rect(772, 100, 166, 120, (152, 198, 202))
    ellipse(846, 160, 54, 27, (92, 142, 172))
    polygon([(894, 160), (930, 132), (930, 188)], (92, 142, 172))
    ellipse(822, 150, 6, 6, INK)
    arc(856, 168, 30, 14, 0.3, 2.4, 4, (70, 116, 146))
    # Pendant lamp, top left.
    capsule(132, 0, 132, 70, 5, INK)
    polygon([(76, 132), (188, 132), (154, 70), (110, 70)], (242, 192, 92))
    ellipse(132, 144, 25, 13, (253, 228, 162))


def spill():
    """The coffee puddle: big, glossy, and reaching the cat's paw."""
    ellipse(748, 916, 284, 62, COFFEE)
    ellipse(566, 892, 128, 36, COFFEE)
    ellipse(912, 940, 118, 34, COFFEE)
    ellipse(680, 902, 170, 34, COFFEE_LIGHT)
    ellipse(800, 926, 120, 22, COFFEE_LIGHT)
    # Crema swirls and a bright specular streak sell the liquid.
    arc(700, 908, 96, 24, 3.3, 5.9, 6, CREMA)
    arc(836, 930, 62, 16, 3.4, 5.8, 5, CREMA)
    capsule(596, 896, 720, 884, 6, (238, 214, 178))
    # Satellite droplets, one landing by the cat's front paw.
    for x, y, r in ((452, 916, 13), (486, 956, 9), (976, 884, 10),
                    (420, 872, 8), (1002, 946, 8)):
        ellipse(x, y, r, r * 0.66, COFFEE)


def mug():
    """A red mug on its side, mouth toward the cat, still steaming."""
    # Handle arcs above the body, small enough to read as a handle.
    arc(852, 646, 60, 56, -2.9, 0.35, 18, MUG_DARK)
    arc(852, 646, 60, 56, -2.9, 0.35, 12, MUG_RED)
    # Cylindrical body lying tilted: a thick capsule, mouth low-left.
    capsule(690, 792, 892, 716, 96, MUG_DARK)
    capsule(690, 786, 892, 710, 92, MUG_RED)
    capsule(712, 742, 876, 674, 34, MUG_LIGHT)     # top highlight band
    # Base disc at the far end.
    rotated_ellipse(898, 712, 34, 92, -0.36, MUG_DARK)
    rotated_ellipse(904, 710, 24, 80, -0.36, (176, 40, 48))
    # A cream heart on the body.
    ellipse(838, 722, 16, 14, CREAM)
    ellipse(866, 716, 16, 14, CREAM)
    polygon([(824, 730), (880, 722), (854, 760)], CREAM)
    # Mouth: pale rim, dark coffee inside, one drip escaping.
    rotated_ellipse(682, 790, 44, 92, -0.36, CREAM)
    rotated_ellipse(682, 790, 34, 80, -0.36, COFFEE)
    rotated_ellipse(674, 756, 16, 34, -0.36, COFFEE_LIGHT)
    capsule(658, 850, 652, 898, 9, COFFEE)         # pour stream
    ellipse(652, 904, 18, 9, COFFEE)
    # Steam curls: the spill is fresh.
    for x, phase in ((676, 0.0), (742, 1.5)):
        pts = [(x + 20 * math.sin(phase + (i / 30) * 5.0), 676 - (i / 30) * 116)
               for i in range(31)]
        for i in range(len(pts) - 1):
            capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                    6 - 2.5 * i / len(pts), STEAM)


def cat():
    # Sitting body: a prim pear shape, haunches spread on the table.
    ellipse(372, 928, 252, 44, TABLE_SHADOW)
    ellipse(366, 688, 208, 236, FUR_DARK)
    ellipse(360, 678, 202, 230, FUR)
    ellipse(212, 812, 108, 100, FUR)
    ellipse(514, 812, 108, 100, FUR)
    ellipse(360, 718, 98, 172, CREAM)              # chest bib
    # Front legs; the paws are drawn after the tail so they stay visible.
    capsule(300, 692, 294, 876, 36, FUR)
    capsule(420, 692, 426, 876, 36, FUR)
    # Body stripes.
    for x, y, ln in ((206, 626, 56), (198, 696, 62), (520, 626, 56),
                     (528, 696, 62), (224, 560, 44), (502, 560, 44)):
        capsule(x - ln / 2, y, x + ln / 2, y + 10, 10, FUR_DARK)
    # Tail curled low in front, striped, tip dipped toward the spill.
    arc(362, 848, 252, 88, 0.15, 2.95, 30, FUR_DARK)
    arc(362, 848, 252, 88, 0.15, 2.95, 24, FUR)
    for a in (0.65, 1.15, 1.65, 2.15, 2.6):
        x = 362 + 252 * math.cos(a)
        y = 848 + 88 * math.sin(a)
        capsule(x, y - 17, x, y + 17, 9, FUR_DARK)
    ellipse(606, 864, 30, 24, CREAM)
    ellipse(620, 876, 13, 10, COFFEE)
    # Neatly paired front paws, in front of the tail.
    ellipse(294, 896, 58, 30, CREAM)
    ellipse(428, 896, 58, 30, CREAM)
    for x in (274, 300, 408, 434):
        capsule(x, 878, x, 906, 4, FUR_DARK)
    # Raised shrug paw on the mug side, pad showing to the viewer.
    capsule(516, 612, 622, 524, 40, FUR_DARK)
    capsule(516, 612, 622, 524, 34, FUR)
    ellipse(644, 500, 54, 60, FUR)
    ellipse(644, 506, 36, 42, CREAM)
    ellipse(644, 526, 18, 15, PINK)
    for dx, dy in ((-25, -17), (0, -26), (25, -17)):
        ellipse(644 + dx, 506 + dy, 10, 12, PINK)
    # The incriminating droplet, falling from that paw.
    polygon([(644, 568), (629, 598), (659, 598)], COFFEE)
    ellipse(644, 602, 16, 14, COFFEE)
    ellipse(644, 642, 8, 12, COFFEE)
    # Head: big and round.
    polygon([(210, 322), (232, 156), (364, 250)], FUR_DARK)
    polygon([(514, 322), (492, 156), (360, 250)], FUR_DARK)
    polygon([(234, 298), (250, 194), (332, 256)], PINK)
    polygon([(490, 298), (474, 194), (392, 256)], PINK)
    ellipse(362, 384, 194, 174, FUR_DARK)
    ellipse(362, 376, 188, 168, FUR)
    ellipse(362, 446, 116, 90, CREAM)              # muzzle
    for x in (306, 362, 418):                      # forehead stripes
        capsule(x, 230, x, 284, 10, FUR_DARK)
    capsule(224, 352, 278, 364, 9, FUR_DARK)
    capsule(500, 352, 446, 364, 9, FUR_DARK)
    # Wide eyes glancing up and away from the mug.
    for cx in (290, 434):
        ellipse(cx, 380, 43, 47, (255, 255, 255))
        ellipse(cx - 18, 364, 26, 31, EYE_GREEN)
        ellipse(cx - 20, 362, 12, 19, INK)
        ellipse(cx - 28, 348, 8, 8, (255, 255, 255))
    arc(290, 322, 47, 26, 3.5, 5.9, 7, FUR_DARK)   # raised brows
    arc(434, 322, 47, 26, 3.5, 5.9, 7, FUR_DARK)
    # Nose, puffed cheek, tiny pursed whistling mouth.
    polygon([(342, 440), (382, 440), (362, 462)], NOSE)
    ellipse(308, 492, 34, 26, CREAM)
    ellipse(362, 494, 15, 18, INK)
    ellipse(362, 494, 8, 11, (128, 62, 68))
    # Whiskers; the mug-side one is coffee-tipped.
    for y0, y1 in ((446, 430), (466, 466), (486, 502)):
        capsule(268, y0, 186, y1, 4, CREAM)
        capsule(456, y0, 586, y1, 4, CREAM)
    ellipse(586, 466, 9, 6, COFFEE)
    ellipse(240, 456, 29, 17, (245, 170, 142))     # rosy cheeks
    ellipse(484, 456, 29, 17, (245, 170, 142))


def music_notes():
    # Notes drifting up-left from the whistling mouth, clear of whiskers.
    for x, y, s in ((172, 566, 1.15), (104, 452, 0.9)):
        ellipse(x, y, 19 * s, 14 * s, NOTE)
        capsule(x + 17 * s, y - 4 * s, x + 17 * s, y - 70 * s, 6 * s, NOTE)
        polygon([(x + 17 * s, y - 70 * s), (x + 50 * s, y - 56 * s),
                 (x + 50 * s, y - 32 * s), (x + 17 * s, y - 46 * s)], NOTE)


def downsample():
    rows = []
    for y in range(W):
        top = canvas[2 * y]
        bot = canvas[2 * y + 1]
        out = bytearray(W * 3)
        for x in range(W):
            i = 6 * x
            j = 3 * x
            out[j] = (top[i] + top[i + 3] + bot[i] + bot[i + 3]) >> 2
            out[j + 1] = (top[i + 1] + top[i + 4] + bot[i + 1] + bot[i + 4]) >> 2
            out[j + 2] = (top[i + 2] + top[i + 5] + bot[i + 2] + bot[i + 5]) >> 2
        rows.append(bytes(out))
    return rows


def write_png(path, rows):
    raw = b"".join(b"\x00" + row for row in rows)

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    background()
    cat()
    spill()
    mug()
    music_notes()
    if os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        os.makedirs("output", exist_ok=True)
        out = os.path.join("output", "entry.png")
    size = write_png(out, downsample())
    print(f"wrote {out}: {W}x{W}, {size} bytes")


if __name__ == "__main__":
    main()
