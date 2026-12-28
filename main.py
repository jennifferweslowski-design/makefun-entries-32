"""Draw one picture: a penguin on the night shift at a tiny lighthouse.

Pure standard library. Renders a 1024x1024 PNG to /output/entry.png
(or ./entry.png when run locally without /output).
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# Canvas of (r, g, b) floats.
PX = [[(10.0, 16.0, 44.0)] * W for _ in range(H)]


def blend(x, y, color, alpha):
    if 0 <= x < W and 0 <= y < H:
        r, g, b = PX[y][x]
        PX[y][x] = (r + (color[0] - r) * alpha,
                    g + (color[1] - g) * alpha,
                    b + (color[2] - b) * alpha)


def fill_rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def fill_ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        for x in range(max(0, int(cx - rx)), min(W, int(cx + rx) + 1)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                blend(x, y, color, alpha)


def fill_poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(steps + 1):
        t = i / steps
        fill_ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                     width / 2, width / 2, color, alpha)


def sky():
    top = (8, 14, 46)
    mid = (24, 38, 92)
    low = (52, 74, 138)
    for y in range(H):
        t = y / H
        if t < 0.55:
            c = tuple(top[i] + (mid[i] - top[i]) * (t / 0.55) for i in range(3))
        else:
            c = tuple(mid[i] + (low[i] - mid[i]) * ((t - 0.55) / 0.45)
                      for i in range(3))
        for x in range(W):
            PX[y][x] = c


def stars():
    seed = 7
    for _ in range(190):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % W
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 430
        r = 1 + seed % 3
        fill_ellipse(x, y, r, r, (235, 240, 255), 0.85)


def moon():
    fill_ellipse(872, 128, 62, 62, (246, 240, 214))
    fill_ellipse(846, 112, 54, 54, (8, 14, 46), 0.92)


def sea():
    for y in range(742, H):
        t = (y - 742) / (H - 742)
        c = (16 + 14 * t, 34 + 16 * t, 74 + 26 * t)
        for x in range(W):
            PX[y][x] = c
    # moonlit sparkle path
    for i in range(46):
        y = 756 + i * 6
        wdt = 12 + (i % 5) * 9
        cx = 858 + ((i * 37) % 41) - 20
        fill_rect(cx - wdt // 2, y, cx + wdt // 2, y + 3, (214, 226, 250), 0.5)


def lighthouse():
    # rocky islet, wide enough to hold both the tower and the penguin
    fill_poly([(196, 790), (268, 706), (420, 690), (560, 716), (640, 742),
               (792, 756), (838, 800), (820, 842), (230, 842)], (44, 46, 60))
    fill_poly([(268, 706), (420, 690), (470, 724), (300, 742)], (66, 68, 84))
    fill_poly([(560, 716), (640, 742), (700, 758), (580, 752)], (58, 60, 74))
    # tower: red and white bands, slightly tapered
    bands = [((214, 60, 52), 560, 648), ((244, 240, 230), 648, 724),
             ((214, 60, 52), 724, 790)]
    for color, y0, y1 in bands:
        t0 = (y0 - 560) / 230
        t1 = (y1 - 560) / 230
        x_top = 356 + 26 * t0
        x_bot = 356 + 26 * t1
        fill_poly([(x_top, y0), (492 - 26 * t0, y0), (492 - 26 * t1, y1),
                   (x_bot, y1)], color)
    # gallery and lamp room
    fill_rect(344, 528, 504, 562, (38, 40, 54))
    fill_rect(380, 452, 468, 530, (30, 32, 46))
    fill_rect(392, 464, 456, 518, (255, 196, 84))
    fill_ellipse(424, 491, 17, 24, (255, 240, 190))
    fill_poly([(368, 452), (480, 452), (424, 402)], (178, 44, 40))
    fill_ellipse(424, 402, 8, 8, (255, 214, 100))
    # a small warm door at the tower base, lamplit from inside
    fill_rect(402, 716, 446, 788, (70, 44, 34))
    fill_rect(408, 722, 440, 782, (255, 178, 92))
    fill_ellipse(434, 754, 3, 3, (70, 44, 34))


def beam():
    glow = (255, 214, 110)
    for radius, alpha in ((300, 0.05), (210, 0.08), (130, 0.12)):
        fill_ellipse(424, 491, radius, radius * 0.62, glow, alpha)
    # beam sweeping right toward the boats
    fill_poly([(456, 470), (986, 372), (986, 520), (456, 512)], glow, 0.20)
    fill_poly([(456, 478), (986, 404), (986, 496), (456, 504)], glow, 0.22)


def boat(cx, cy, scale, hull):
    fill_poly([(cx - 74 * scale, cy), (cx + 74 * scale, cy),
               (cx + 48 * scale, cy + 30 * scale),
               (cx - 48 * scale, cy + 30 * scale)], hull)
    thick_line(cx, cy, cx, cy - 74 * scale, 6 * scale, (96, 74, 52))
    fill_poly([(cx + 4 * scale, cy - 70 * scale), (cx + 4 * scale, cy - 6 * scale),
               (cx + 52 * scale, cy - 6 * scale)], (238, 232, 214))
    # sleepy face on the sail: closed eye and small zzz puffs
    thick_line(cx + 18 * scale, cy - 40 * scale, cx + 32 * scale,
               cy - 40 * scale, 3.4 * scale, (70, 70, 84))
    for i, (dx, dy, r) in enumerate(((58, -84, 7), (76, -104, 10),
                                     (98, -128, 13))):
        fill_ellipse(cx + dx * scale, cy + dy * scale, r * scale, r * scale,
                     (196, 216, 248), 0.75)


def penguin():
    cx, base = 668, 800
    # feet
    fill_ellipse(cx - 30, base + 4, 26, 10, (244, 152, 48))
    fill_ellipse(cx + 30, base + 4, 26, 10, (244, 152, 48))
    # body
    fill_ellipse(cx, base - 92, 74, 96, (24, 26, 38))
    fill_ellipse(cx, base - 70, 48, 68, (246, 244, 238))
    # flippers: left one waves toward the boats, right one holds a mug
    fill_poly([(cx - 66, base - 140), (cx - 128, base - 208),
               (cx - 104, base - 218), (cx - 44, base - 158)], (24, 26, 38))
    fill_poly([(cx + 62, base - 128), (cx + 116, base - 96),
               (cx + 106, base - 76), (cx + 52, base - 104)], (24, 26, 38))
    # cocoa mug in the right flipper, with steam
    fill_rect(cx + 96, base - 116, cx + 140, base - 76, (206, 64, 54))
    fill_rect(cx + 96, base - 116, cx + 140, base - 106, (120, 70, 40))
    thick_line(cx + 118, base - 132, cx + 112, base - 152, 5, (220, 228, 240), 0.7)
    thick_line(cx + 130, base - 130, cx + 136, base - 150, 5, (220, 228, 240), 0.7)
    # head
    fill_ellipse(cx, base - 216, 56, 50, (24, 26, 38))
    fill_ellipse(cx - 18, base - 206, 15, 19, (246, 244, 238))
    fill_ellipse(cx + 18, base - 206, 15, 19, (246, 244, 238))
    # sleepy half-closed eyes: curved lids
    thick_line(cx - 27, base - 212, cx - 9, base - 208, 5, (16, 16, 24))
    thick_line(cx + 9, base - 208, cx + 27, base - 212, 5, (16, 16, 24))
    # beak, mid-yawn
    fill_ellipse(cx, base - 188, 13, 9, (244, 152, 48))
    # nightcap: floppy striped cap with a pompom
    fill_poly([(cx - 52, base - 248), (cx + 40, base - 256),
               (cx + 96, base - 300), (cx + 62, base - 268),
               (cx + 20, base - 282), (cx - 40, base - 276)], (70, 110, 190))
    fill_rect(cx - 56, base - 256, cx + 46, base - 240, (226, 84, 74))
    fill_ellipse(cx + 98, base - 302, 15, 15, (246, 244, 238))
    # scarf
    fill_rect(cx - 44, base - 168, cx + 44, base - 150, (226, 84, 74))
    fill_rect(cx + 22, base - 150, cx + 44, base - 104, (226, 84, 74))


def main():
    sky()
    stars()
    moon()
    beam()
    sea()
    lighthouse()
    boat(806, 800, 1.0, (122, 74, 48))
    boat(620, 884, 0.72, (84, 96, 128))
    penguin()
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    raw = bytearray()
    for row in PX:
        raw.append(0)
        for r, g, b in row:
            raw += bytes((max(0, min(255, round(r))),
                          max(0, min(255, round(g))),
                          max(0, min(255, round(b)))))
    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    print(path, len(png))


if __name__ == "__main__":
    main()
