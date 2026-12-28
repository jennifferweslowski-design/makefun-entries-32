"""Draw one picture: a friendly little robot trying to bake bread.

Pure standard library. A small round robot, dusted head to toe in flour,
proudly holds up a hilariously lopsided loaf of sourdough in a warm
kitchen. Renders a 1024x1024 PNG to /output/entry.png.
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


def kitchen():
    # warm wall with a soft vertical gradient
    for y in range(700):
        t = y / 700
        c = (238 - 26 * t, 205 - 22 * t, 160 - 18 * t)
        for x in range(W):
            PX[y][x] = c
    # tiled backsplash band
    for y in range(560, 700):
        for x in range(W):
            PX[y][x] = (196, 216, 208)
    for gx in range(0, W, 128):
        fill_rect(gx, 560, gx + 4, 700, (238, 240, 232))
    fill_rect(0, 694, W, 700, (150, 168, 158))
    # wooden counter
    for y in range(700, H):
        t = (y - 700) / (H - 700)
        c = (168 - 30 * t, 118 - 20 * t, 74 - 12 * t)
        for x in range(W):
            PX[y][x] = c
    for i, yy in enumerate((762, 838, 918)):
        fill_rect(0, yy, W, yy + 5, (140, 96, 58), 0.6)
    # window with morning light, left
    fill_rect(64, 92, 330, 420, (120, 92, 64))
    fill_rect(82, 110, 312, 402, (186, 224, 238))
    fill_rect(188, 110, 200, 402, (120, 92, 64))
    fill_rect(82, 244, 312, 256, (120, 92, 64))
    fill_ellipse(140, 168, 30, 30, (250, 226, 140))
    # hanging pan and utensils, right
    thick_line(838, 60, 838, 130, 8, (90, 84, 80))
    fill_ellipse(838, 196, 62, 66, (104, 108, 116))
    fill_ellipse(838, 190, 48, 52, (140, 146, 154))
    thick_line(934, 60, 934, 150, 7, (90, 84, 80))
    fill_ellipse(934, 168, 16, 30, (196, 120, 60))


def flour_clouds():
    for cx, cy, r in ((210, 690, 46), (300, 706, 34), (806, 700, 40),
                      (716, 712, 28), (512, 720, 30)):
        fill_ellipse(cx, cy, r, r * 0.55, (250, 248, 242), 0.9)


def robot():
    cx = 512
    metal = (168, 178, 190)
    dark = (88, 96, 108)
    # feet and legs
    fill_ellipse(cx - 62, 884, 52, 16, dark)
    fill_ellipse(cx + 62, 884, 52, 16, dark)
    fill_rect(cx - 84, 800, cx - 40, 876, metal)
    fill_rect(cx + 40, 800, cx + 84, 876, metal)
    # round body
    fill_ellipse(cx, 690, 168, 128, metal)
    fill_ellipse(cx, 690, 168, 128, (0, 0, 0), 0.0)
    # belly panel with a heart light
    fill_ellipse(cx, 706, 104, 82, (206, 214, 222))
    fill_ellipse(cx - 17, 700, 19, 17, (226, 84, 84))
    fill_ellipse(cx + 17, 700, 19, 17, (226, 84, 84))
    fill_poly([(cx - 34, 706), (cx + 34, 706), (cx, 748)], (226, 84, 84))
    # arms: left arm down with a wooden spoon, right arm raised high
    thick_line(cx - 150, 640, cx - 226, 760, 44, metal)
    fill_ellipse(cx - 232, 776, 22, 34, (178, 128, 76))
    thick_line(cx + 150, 620, cx + 268, 470, 44, metal)
    fill_ellipse(cx + 276, 458, 26, 20, dark)
    # head: dome with antenna
    fill_ellipse(cx, 452, 148, 118, metal)
    thick_line(cx, 340, cx, 292, 10, dark)
    fill_ellipse(cx, 282, 17, 17, (250, 196, 84))
    # face: happy closed eyes and a wide grin
    thick_line(cx - 78, 446, cx - 38, 432, 11, (30, 34, 44))
    thick_line(cx + 38, 432, cx + 78, 446, 11, (30, 34, 44))
    fill_ellipse(cx - 58, 486, 20, 12, (240, 150, 140), 0.8)
    fill_ellipse(cx + 58, 486, 20, 12, (240, 150, 140), 0.8)
    for t in range(21):
        import math
        a = math.pi * (0.15 + 0.7 * t / 20)
        fill_ellipse(cx + 52 * math.cos(a), 470 + 40 * math.sin(a),
                     6, 6, (30, 34, 44))
    # chef hat, crooked, on the dome
    fill_poly([(cx - 118, 372), (cx + 96, 348), (cx + 104, 300),
               (cx - 104, 322)], (250, 248, 244))
    fill_ellipse(cx - 66, 306, 52, 40, (250, 248, 244))
    fill_ellipse(cx + 6, 292, 58, 46, (250, 248, 244))
    fill_ellipse(cx + 72, 312, 44, 34, (250, 248, 244))
    # flour dusting all over the robot
    for dx, dy, r in ((-96, 560, 26), (60, 590, 20), (-30, 800, 24),
                      (110, 720, 18), (-130, 690, 16), (24, 420, 15),
                      (-70, 380, 13), (90, 500, 14), (0, 640, 17)):
        fill_ellipse(cx + dx, dy, r, r * 0.7, (252, 250, 246), 0.95)


def loaf():
    # the hilariously lopsided loaf, balanced on the raised hand
    cx, cy = 792, 372
    crust = (196, 128, 62)
    light = (226, 170, 100)
    fill_ellipse(cx, cy, 148, 84, crust)
    fill_ellipse(cx - 108, cy - 58, 62, 58, crust)   # the runaway bulge
    fill_ellipse(cx - 108, cy - 58, 44, 40, light)
    fill_ellipse(cx + 20, cy - 26, 108, 56, light)
    # scoring slashes, one slid right off the side
    thick_line(cx - 40, cy - 62, cx + 6, cy - 20, 9, (240, 214, 160))
    thick_line(cx + 44, cy - 52, cx + 88, cy - 12, 9, (240, 214, 160))
    thick_line(cx + 118, cy - 6, cx + 150, cy + 34, 9, (240, 214, 160))
    # a wisp of steam, still warm
    thick_line(cx - 20, cy - 128, cx - 34, cy - 168, 7, (255, 255, 255), 0.65)
    thick_line(cx + 40, cy - 122, cx + 54, cy - 162, 7, (255, 255, 255), 0.65)


def props():
    # flour sack tipped over on the counter, left
    fill_poly([(96, 806), (226, 806), (246, 928), (76, 928)], (232, 222, 200))
    fill_rect(96, 806, 226, 836, (206, 84, 74))
    fill_ellipse(250, 922, 86, 18, (250, 248, 242))
    # mixing bowl with dough escaping, right
    fill_poly([(742, 830), (950, 830), (906, 922), (786, 922)], (178, 64, 54))
    fill_ellipse(846, 828, 108, 22, (240, 226, 196))
    fill_ellipse(806, 812, 40, 26, (240, 226, 196))
    fill_ellipse(884, 806, 30, 20, (240, 226, 196))
    # eggs, one cracked
    fill_ellipse(648, 916, 20, 26, (250, 246, 236))
    fill_ellipse(690, 922, 22, 14, (250, 246, 236))
    fill_ellipse(690, 918, 9, 6, (248, 178, 60))


def main():
    kitchen()
    loaf()
    robot()
    props()
    flour_clouds()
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
