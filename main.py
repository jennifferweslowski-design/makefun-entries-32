"""Draw one picture: the cat who definitely didn't touch the sofa.

Pure standard library. A cat sits bolt upright beside a sofa wearing a
face of total innocence, while the cushion behind it carries claw
marks, a cat-shaped dent and a snowfall of fur, and one cushion lies
toppled on the floor. Renders a 1024x1024 PNG to /output/entry.png.
"""

import os
import struct
import zlib

W = 1024
H = 1024
PX = [[(0.0, 0.0, 0.0)] * W for _ in range(H)]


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
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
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


def room():
    for y in range(760):
        t = y / 760
        c = (240 - 18 * t, 228 - 16 * t, 204 - 14 * t)
        for x in range(W):
            PX[y][x] = c
    for y in range(760, H):
        t = (y - 760) / (H - 760)
        c = (172 - 24 * t, 138 - 18 * t, 104 - 14 * t)
        for x in range(W):
            PX[y][x] = c
    for yy in (830, 916):
        fill_rect(0, yy, W, yy + 5, (146, 114, 84), 0.55)
    # framed picture on the wall, slightly crooked like everything here
    fill_poly([(120, 130), (330, 112), (336, 268), (126, 286)], (120, 92, 64))
    fill_poly([(138, 146), (314, 130), (319, 254), (143, 270)], (178, 206, 220))
    fill_ellipse(228, 196, 40, 26, (240, 200, 120))


def sofa():
    fabric = (122, 148, 178)
    dark = (98, 122, 152)
    light = (146, 170, 198)
    # back and arms
    fill_rect(96, 380, 760, 620, fabric)
    fill_rect(64, 470, 150, 720, dark)
    fill_rect(674, 470, 760, 720, dark)
    # seat cushions
    fill_rect(150, 590, 428, 700, light)
    fill_rect(436, 590, 674, 700, light)
    # base and feet
    fill_rect(96, 700, 760, 756, dark)
    fill_rect(120, 756, 152, 792, (90, 70, 52))
    fill_rect(672, 756, 704, 792, (90, 70, 52))
    # THE EVIDENCE on the left cushion: a cat-shaped dent
    fill_ellipse(289, 640, 104, 34, (104, 128, 158))
    fill_ellipse(232, 612, 26, 18, (104, 128, 158))
    fill_ellipse(346, 612, 26, 18, (104, 128, 158))
    # claw marks raked down the left arm
    for i, dx in enumerate((86, 104, 122)):
        thick_line(dx, 500 + i * 6, dx - 12, 640 + i * 4, 5, (226, 232, 238))
        thick_line(dx + 4, 506 + i * 6, dx - 6, 646 + i * 4, 3, (170, 186, 204))
    # stuffing escaping from a split seam on the right cushion
    thick_line(560, 606, 640, 640, 6, (80, 100, 126))
    for dx, dy, r in ((618, 622, 17), (646, 606, 13), (596, 646, 12)):
        fill_ellipse(dx, dy, r, r * 0.8, (250, 248, 244))
    # fur snowfall on both cushions
    seed = 31
    for _ in range(120):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = 160 + seed % 500
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = 596 + seed % 96
        fill_ellipse(x, y, 5, 2, (240, 226, 204), 0.9)
    # the toppled cushion on the floor, claw side up
    fill_poly([(540, 806), (724, 782), (748, 884), (566, 908)], light)
    for i in range(4):
        thick_line(596 + i * 34, 812, 580 + i * 34, 884, 5, (226, 232, 238))
    # a trail of stuffing puffs across the floor, ending right at the cat
    for dx, dy, r in ((486, 838, 12), (520, 872, 9), (700, 922, 10),
                      (742, 900, 8)):
        fill_ellipse(dx, dy, r, r * 0.8, (250, 248, 244))


def cat():
    cx, base = 856, 906
    fur = (240, 226, 204)
    shade = (214, 196, 172)
    pink = (238, 168, 164)
    # tail curled neatly around the paws, not guilty at all
    thick_line(cx - 96, base - 6, cx - 30, base + 8, 22, fur)
    thick_line(cx - 100, base - 8, cx - 118, base - 44, 20, fur)
    # body sitting bolt upright, chest out
    fill_ellipse(cx, base - 108, 82, 112, fur)
    fill_ellipse(cx, base - 88, 54, 82, (250, 244, 234))
    # front paws placed together, very proper
    fill_ellipse(cx - 30, base - 2, 20, 10, fur)
    fill_ellipse(cx + 30, base - 2, 20, 10, fur)
    # head held high
    fill_ellipse(cx, base - 268, 72, 62, fur)
    # ears, extra straight
    fill_poly([(cx - 64, base - 306), (cx - 44, base - 368),
               (cx - 12, base - 314)], fur)
    fill_poly([(cx + 12, base - 314), (cx + 44, base - 368),
               (cx + 64, base - 306)], fur)
    fill_poly([(cx - 52, base - 312), (cx - 42, base - 348),
               (cx - 24, base - 316)], pink)
    fill_poly([(cx + 24, base - 316), (cx + 42, base - 348),
               (cx + 52, base - 312)], pink)
    # eyes looking up and away, wide and innocent
    fill_ellipse(cx - 26, base - 276, 11, 15, (40, 44, 40))
    fill_ellipse(cx + 26, base - 276, 11, 15, (40, 44, 40))
    fill_ellipse(cx - 29, base - 283, 4, 5, (255, 255, 255))
    fill_ellipse(cx + 23, base - 283, 4, 5, (255, 255, 255))
    # raised brows of pure surprise
    thick_line(cx - 40, base - 306, cx - 14, base - 312, 4, shade)
    thick_line(cx + 14, base - 312, cx + 40, base - 306, 4, shade)
    # nose and a tiny sealed mouth
    fill_poly([(cx - 8, base - 246), (cx + 8, base - 246), (cx, base - 236)],
              pink)
    thick_line(cx, base - 236, cx, base - 228, 3, (150, 120, 110))
    thick_line(cx, base - 228, cx - 10, base - 224, 3, (150, 120, 110))
    thick_line(cx, base - 228, cx + 10, base - 224, 3, (150, 120, 110))
    # whiskers
    for dy in (-240, -230):
        thick_line(cx - 34, base + dy, cx - 84, base + dy - 6, 3, shade)
        thick_line(cx + 34, base + dy, cx + 84, base + dy - 6, 3, shade)
    # one incriminating tuft of sofa-blue fluff stuck to a back paw
    fill_ellipse(cx - 88, base - 30, 16, 11, (122, 148, 178))
    fill_ellipse(cx - 96, base - 42, 10, 8, (146, 170, 198))


def main():
    room()
    sofa()
    cat()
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
