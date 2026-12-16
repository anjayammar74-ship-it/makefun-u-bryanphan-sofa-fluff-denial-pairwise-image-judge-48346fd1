#!/usr/bin/env python3
"""Sofa Fluff Denial: a golden retriever, proudly innocent, amid exploded
sofa-cushion fluff. Pure-stdlib procedural cartoon -> /output/entry.png
(1024x1024 PNG). Rendered at 2x and box-downsampled for smooth edges."""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024
CW, CH = W * S, H * S
px = bytearray(CW * CH * 3)

# palette
WALL   = (168, 205, 198)
WALL_D = (148, 188, 182)
FLOOR  = (176, 124, 82)
FLOOR_D= (152, 104, 66)
SOFA   = (146, 44, 62)
SOFA_D = (116, 32, 48)
SOFA_L = (172, 66, 84)
INK    = (62, 36, 28)
GOLD   = (232, 168, 76)
GOLD_D = (198, 128, 48)
GOLD_L = (248, 205, 128)
CREAM  = (252, 238, 205)
FLUFF  = (255, 252, 246)
FLUFF_S= (214, 210, 198)
WHITE  = (255, 255, 255)
BLACK  = (38, 28, 26)
PINK   = (238, 138, 150)
TEAL   = (44, 110, 112)
YELLOW = (250, 205, 70)
RED    = (205, 52, 48)


def put(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(CH, y1)):
        i = (y * CW + max(0, x0)) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if y < 0 or y >= CH:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = max(0, int(cx - dx)), min(CW, int(cx + dx))
        i = (y * CW + x0) * 3
        px[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(CH, int(max(ys)) + 1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            x0, x1 = max(0, int(nodes[i])), min(CW, int(nodes[i + 1]))
            if x1 > x0:
                j = (y * CW + x0) * 3
                px[j:j + (x1 - x0) * 3] = bytes(c) * (x1 - x0)


def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)


def outlined_ellipse(cx, cy, rx, ry, c, w=5):
    ellipse(cx, cy, rx + w, ry + w, INK)
    ellipse(cx, cy, rx, ry, c)


def fluff(cx, cy, r):
    """A puff of cushion stuffing: shaded cloud cluster."""
    blobs = [(0, 0, 1.0), (-0.62, 0.18, 0.66), (0.62, 0.16, 0.7),
             (-0.3, -0.42, 0.62), (0.34, -0.4, 0.66), (0, 0.34, 0.72)]
    for dx, dy, k in blobs:
        circle(cx + dx * r, cy + dy * r + r * 0.14, r * k, FLUFF_S)
    for dx, dy, k in blobs:
        circle(cx + dx * r, cy + dy * r, r * k, FLUFF)


# 5x7 bitmap font (only the glyphs this picture needs)
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'X': ["10001", "01010", "00100", "00100", "00100", "01010", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ' ': ["00000"] * 7,
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def text(cx, y, s, scale, c):
    x = cx - text_width(s, scale) / 2
    for ch in s:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale


def scene():
    # ---- room ----
    rect(0, 0, 1024, 1024, WALL)
    for i in range(6):                       # wallpaper stripes
        rect(60 + i * 170, 0, 96 + i * 170, 760, WALL_D)
    rect(0, 748, 1024, 1024, FLOOR)
    for i in range(5):                       # floor boards
        rect(0, 792 + i * 52, 1024, 797 + i * 52, FLOOR_D)
    rect(0, 740, 1024, 756, (120, 84, 54))   # skirting

    # crooked picture frame, knocked askew by the "explosion"
    poly([(66, 96), (238, 66), (262, 212), (90, 244)], (120, 84, 54))
    poly([(84, 108), (228, 84), (246, 198), (102, 224)], (214, 232, 226))
    circle(150, 140, 26, YELLOW)             # little sun in the picture
    poly([(96, 220), (160, 158), (206, 204), (240, 196), (242, 200),
          (104, 222)], TEAL)

    # wall clock knocked crooked by the blast, top right
    circle(932, 128, 58, INK)
    circle(932, 128, 50, WHITE)
    line(932, 128, 932, 92, 7, INK)
    line(932, 128, 958, 146, 7, INK)
    circle(932, 128, 7, RED)
    fluff(932, 66, 22)

    # ---- sofa ----
    rrect(118, 372, 906, 712, 56, SOFA_D)            # back, shadow edge
    rrect(132, 386, 892, 700, 50, SOFA)              # back
    rrect(160, 410, 492, 640, 38, SOFA_L)            # left back cushion
    rrect(532, 410, 864, 640, 38, SOFA_L)            # right back cushion
    rrect(96, 540, 226, 780, 44, SOFA_D)             # left arm
    rrect(108, 552, 214, 766, 38, SOFA)
    rrect(798, 540, 928, 780, 44, SOFA_D)            # right arm
    rrect(810, 552, 916, 766, 38, SOFA)
    rrect(196, 636, 828, 792, 30, SOFA_D)            # seat base
    rrect(210, 626, 520, 716, 26, SOFA_L)            # left seat cushion
    rrect(532, 626, 814, 716, 26, SOFA_L)            # right seat cushion
    rect(238, 788, 268, 836, INK)                    # legs
    rect(756, 788, 786, 836, INK)
    # button tufts
    for bx in (250, 330, 410, 620, 700, 780):
        circle(bx, 520, 9, SOFA_D)

    # ---- the exploded cushion: torn shell on the left seat ----
    poly([(226, 706), (248, 578), (330, 536), (412, 578), (434, 706),
          (380, 674), (342, 712), (300, 670), (260, 708)], TEAL)
    poly([(276, 668), (300, 592), (344, 572), (386, 598), (396, 668),
          (354, 640), (326, 672), (300, 644)], (30, 76, 80))
    fluff(340, 596, 46)                              # stuffing bursting out
    fluff(282, 644, 32)
    fluff(400, 640, 34)
    # evidence tag hanging off the shell, clear of the dog
    line(300, 700, 300, 728, 4, INK)
    rrect(216, 726, 412, 780, 10, WHITE)
    line(216, 726, 412, 726, 5, INK)
    line(216, 780, 412, 780, 5, INK)
    line(216, 726, 216, 780, 5, INK)
    line(412, 726, 412, 780, 5, INK)
    circle(314, 726, 7, RED)
    text(314, 741, "EXHIBIT A", 3.3, INK)

    # ---- fluff everywhere ----
    for cx, cy, r in [(180, 470, 34), (856, 540, 32), (760, 596, 30),
                      (196, 862, 46), (430, 856, 64), (660, 842, 58),
                      (856, 812, 48), (120, 896, 44), (920, 922, 52),
                      (540, 936, 46), (300, 952, 40), (700, 700, 34),
                      (168, 640, 30), (884, 640, 28)]:
        fluff(cx, cy, r)
    # airborne tufts with motion ticks
    for cx, cy, r in [(150, 330, 26), (880, 300, 24), (700, 250, 20),
                      (300, 268, 18), (958, 520, 20), (70, 540, 18)]:
        fluff(cx, cy, r)
    for x, y in [(196, 356), (836, 330), (668, 282), (338, 296)]:
        line(x, y, x + 26, y + 14, 6, INK)

    # ---- the golden retriever, sitting proudly centre-right ----
    # tail thumping behind, feathery
    arc(700, 716, 128, 62, -30, 130, 44, GOLD_D)
    arc(700, 716, 128, 62, -30, 130, 30, GOLD)
    # haunches + body (chest out)
    outlined_ellipse(586, 716, 150, 96, GOLD)
    poly([(486, 800), (500, 560), (560, 470), (640, 470), (694, 560),
          (700, 800)], GOLD)
    line(500, 560, 486, 800, 9, INK)
    line(694, 560, 700, 800, 9, INK)
    ellipse(594, 640, 86, 150, CREAM)                # proud cream chest
    # front leg planted straight (the honest one)
    rrect(520, 690, 572, 828, 24, GOLD)
    line(520, 706, 520, 812, 8, INK)
    line(572, 706, 572, 812, 8, INK)
    outlined_ellipse(546, 838, 44, 24, GOLD_L)       # paw
    line(530, 826, 530, 848, 5, INK)
    line(556, 826, 556, 848, 5, INK)
    # raised paw, swearing an oath (clear of the ear)
    line(664, 590, 806, 442, 54, INK)
    line(664, 590, 806, 442, 42, GOLD)
    outlined_ellipse(824, 416, 48, 54, GOLD_L)
    for dx in (-27, 0, 27):                          # toe beans
        ellipse(824 + dx, 382, 13, 17, PINK)
    ellipse(824, 426, 22, 18, PINK)
    # hind paw sticking out
    outlined_ellipse(478, 826, 52, 26, GOLD_L)
    line(462, 814, 462, 838, 5, INK)
    line(490, 814, 490, 838, 5, INK)

    # ears (floppy, darker gold) behind the head
    for ex, sgn in ((452, -1), (716, 1)):
        for i in range(9):
            t = i / 8
            circle(ex + sgn * 26 * math.sin(t * 2.2), 356 + t * 150,
                   52 - 20 * t, GOLD_D)
    # head held high
    outlined_ellipse(584, 392, 138, 122, GOLD)
    ellipse(584, 452, 88, 62, GOLD_L)                # muzzle block
    # fluff wig: a tuft balanced on top, unnoticed
    fluff(584, 268, 44)
    fluff(516, 292, 26)
    # nose
    outlined_ellipse(584, 428, 34, 24, BLACK, 3)
    ellipse(572, 420, 10, 6, (120, 110, 110))
    # smug closed smile + one guilty fluff strand at the mouth corner
    arc(584, 452, 52, 34, 25, 155, 8, INK)
    fluff(646, 478, 17)
    # eyes: half-lidded, glancing sideways away from the cushion
    for ex in (516, 652):
        outlined_ellipse(ex, 382, 34, 38, WHITE, 4)
        circle(ex - 13, 374, 15, BLACK)              # pupils look left/up
        circle(ex - 18, 368, 5, WHITE)
        poly([(ex - 38, 352), (ex + 38, 352), (ex + 38, 372),
              (ex - 38, 380)], GOLD)                 # heavy innocent lids
        line(ex - 38, 376, ex + 38, 368, 7, INK)
    # raised brows: pure innocence
    arc(516, 330, 42, 26, 200, 335, 10, GOLD_D)
    arc(652, 330, 42, 26, 205, 340, 10, GOLD_D)
    # cheek blush
    ellipse(478, 448, 26, 15, PINK)
    ellipse(690, 448, 26, 15, PINK)
    # collar with tag
    arc(584, 486, 96, 62, 20, 160, 20, RED)
    circle(584, 556, 17, YELLOW)
    circle(584, 556, 17, YELLOW)
    line(584, 539, 584, 573, 4, INK)

    # fluff drifted onto the dog: shoulder + planted paw
    fluff(486, 560, 26)
    fluff(700, 660, 24)
    fluff(546, 806, 20)

    # ---- speech bubble: the denial ----
    poly([(470, 228), (542, 228), (562, 282)], WHITE)   # tail
    line(470, 228, 562, 282, 6, INK)
    line(542, 228, 562, 282, 6, INK)
    rrect(196, 26, 828, 244, 46, INK)
    rrect(206, 36, 818, 234, 40, WHITE)
    text(512, 50, "I HAVE NEVER", 7.4, INK)
    text(512, 112, "SEEN THAT CUSHION", 5.7, INK)
    text(512, 170, "IN MY LIFE.", 7.4, RED)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
    return out


def png_bytes(rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    scene()
    data = png_bytes(downsample())
    for dest in ("/output/entry.png", "out/entry.png"):
        try:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as f:
                f.write(data)
            os.chmod(dest, 0o644)
            print("wrote", dest, len(data), "bytes")
            return
        except OSError:
            continue
    raise SystemExit("no writable output path")


if __name__ == "__main__":
    main()
