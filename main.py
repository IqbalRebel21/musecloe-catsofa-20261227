#!/usr/bin/env python3
"""The Cat Who Definitely Didn't Touch the Sofa.

One 1024x1024 image, drawn from scratch with the Python standard library
only (no Pillow in the grader): a tiny polygon rasterizer renders the
scene at 2x supersampling, box-downsamples it, and encodes a PNG with
zlib. The cat sits beside the sofa wearing complete innocence; the sofa
tells the truth -- claw scratches on the armrest, a cat-shaped dent in
the seat cushion, the other cushion toppled on the floor, orange fur
everywhere, and a puff of stuffing caught on the cat's raised paw.
"""
import math
import os
import struct
import zlib

S = 1024          # final image size
SS = 2            # supersampling factor
W = H = S * SS    # raster size

# palette
WALL_TOP = (250, 233, 199)
WALL_BOT = (243, 214, 163)
FLOOR = (176, 122, 74)
FLOOR_D = (150, 100, 58)
RUG = (217, 111, 90)
RUG_RING = (240, 196, 150)
TEAL = (31, 122, 120)
TEAL_L = (42, 148, 143)
TEAL_D = (22, 94, 93)
TEAL_DENT = (17, 72, 71)
OUT_SOFA = (16, 58, 57)
SCRATCH = (214, 240, 226)
STUFF = (255, 252, 244)
STUFF_SH = (232, 220, 196)
ORANGE = (245, 155, 60)
ORANGE_D = (217, 111, 30)
CREAM = (255, 241, 214)
OUT_CAT = (91, 52, 24)
PINK = (244, 150, 158)
NOSE = (232, 110, 128)
EYE_W = (255, 255, 255)
IRIS = (64, 160, 92)
PUPIL = (26, 22, 20)
COLLAR = (206, 54, 62)
GOLD = (250, 196, 64)
DARK = (52, 44, 42)


class Canvas:
    def __init__(self):
        self.buf = bytearray(W * H * 3)

    def poly(self, pts, color):
        """Scanline-fill a polygon given in 1024-space coordinates."""
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(H - 1, int(math.ceil(max(ys))))
        cb = bytes(color)
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1e = pts[i]
                x2, y2e = pts[(i + 1) % n]
                if (y1e <= yc < y2e) or (y2e <= yc < y1e):
                    xs.append(x1 + (yc - y1e) * (x2 - x1) / (y2e - y1e))
            if len(xs) < 2:
                continue
            xs.sort()
            row = y * W * 3
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i])))
                xb = min(W, int(math.ceil(xs[i + 1])))
                if xb > xa:
                    self.buf[row + xa * 3:row + xb * 3] = cb * (xb - xa)

    def ellipse(self, cx, cy, rx, ry, color, rot=0.0, outline=0, ocolor=OUT_CAT):
        if outline:
            self.ellipse(cx, cy, rx + outline, ry + outline, ocolor, rot)
        pts = []
        steps = 56
        cr, sr = math.cos(rot), math.sin(rot)
        for i in range(steps):
            a = 2 * math.pi * i / steps
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + ex * cr - ey * sr, cy + ex * sr + ey * cr))
        self.poly(pts, color)

    def rrect(self, cx, cy, w, h, r, color, rot=0.0, outline=0, ocolor=OUT_SOFA):
        if outline:
            self.rrect(cx, cy, w + 2 * outline, h + 2 * outline,
                       r + outline, ocolor, rot)
        pts = []
        corners = [(w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                   (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)]
        cr, sr = math.cos(rot), math.sin(rot)
        for ccx, ccy, start in corners:
            for i in range(9):
                a = math.radians(start + i * 11.25)
                ex = ccx + r * math.cos(a)
                ey = ccy + r * math.sin(a)
                pts.append((cx + ex * cr - ey * sr, cy + ex * sr + ey * cr))
        self.poly(pts, color)

    def line(self, p1, p2, width, color, outline=0, ocolor=OUT_CAT):
        if outline:
            self.line(p1, p2, width + 2 * outline, ocolor)
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        self.poly([(p1[0] + nx, p1[1] + ny), (p2[0] + nx, p2[1] + ny),
                   (p2[0] - nx, p2[1] - ny), (p1[0] - nx, p1[1] - ny)], color)
        self.ellipse(p1[0], p1[1], width / 2, width / 2, color)
        self.ellipse(p2[0], p2[1], width / 2, width / 2, color)

    def curve(self, p0, p1, p2, width, color, outline=0, ocolor=OUT_CAT):
        """Quadratic bezier as a thick polyline. Outline is a separate
        first pass over the whole curve, so segment joints do not rib."""
        pts = []
        for i in range(25):
            t = i / 24
            pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] +
                        t * t * p2[0],
                        (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] +
                        t * t * p2[1]))
        if outline:
            for a, b in zip(pts, pts[1:]):
                self.line(a, b, width + 2 * outline, ocolor)
        for a, b in zip(pts, pts[1:]):
            self.line(a, b, width, color)

    def outlined_poly(self, pts, color, outline=5, ocolor=OUT_CAT):
        self.poly(pts, color)
        for i in range(len(pts)):
            self.line(pts[i], pts[(i + 1) % len(pts)], outline * 2, ocolor)
        self.poly(pts, color)


def stuffing(c, cx, cy, r):
    """A puff of cushion stuffing: overlapping cream circles."""
    for dx, dy, rr in [(-0.55, 0.15, 0.62), (0.5, 0.2, 0.58), (0, -0.35, 0.7),
                       (-0.2, 0.35, 0.55), (0.25, 0.42, 0.5)]:
        c.ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.85, STUFF_SH)
    for dx, dy, rr in [(-0.5, 0.05, 0.58), (0.45, 0.1, 0.54), (0, -0.42, 0.66),
                       (-0.15, 0.25, 0.5)]:
        c.ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.85, STUFF)


def fur_tuft(c, cx, cy, r, rot=0.0):
    """A soft clump of shed orange fur: overlapping elongated ellipses
    with two darker flecks. Strands read as insects and stars as
    sparkles; a clump reads as fur at every size."""
    c.ellipse(cx, cy, r * 1.15, r * 0.42, ORANGE, rot)
    c.ellipse(cx - r * 0.35, cy - r * 0.22, r * 0.7, r * 0.34, ORANGE,
              rot + 0.5)
    c.ellipse(cx + r * 0.4, cy + r * 0.18, r * 0.66, r * 0.3, ORANGE_D,
              rot - 0.4)
    c.ellipse(cx + r * 0.05, cy - r * 0.08, r * 0.55, r * 0.26, ORANGE,
              rot + 0.15)


def scratches(c, x, y, length, angle, count=4, gap=17, width=7):
    """Parallel claw tears."""
    dx, dy = math.cos(angle), math.sin(angle)
    nx, ny = -dy, dx
    for i in range(count):
        ox, oy = nx * (i - (count - 1) / 2) * gap, ny * (i - (count - 1) / 2) * gap
        c.curve((x + ox, y + oy),
                (x + ox + dx * length * 0.5 + nx * 8,
                 y + oy + dy * length * 0.5 + ny * 8),
                (x + ox + dx * length, y + oy + dy * length),
                width, SCRATCH)


def draw():
    c = Canvas()

    # ---- room ------------------------------------------------------------
    for i in range(38):  # wall gradient
        t = i / 37
        col = tuple(int(WALL_TOP[k] + (WALL_BOT[k] - WALL_TOP[k]) * t)
                    for k in range(3))
        c.poly([(0, i * 20), (1024, i * 20), (1024, i * 20 + 21),
                (0, i * 20 + 21)], col)
    c.poly([(0, 748), (1024, 748), (1024, 772), (0, 772)], (255, 246, 226))
    c.poly([(0, 772), (1024, 772), (1024, 1024), (0, 1024)], FLOOR)
    for y in (820, 872, 928, 988):  # floor planks
        c.line((0, y), (1024, y), 4, FLOOR_D)
    for x, y in [(180, 796), (620, 796), (400, 846), (860, 846),
                 (240, 900), (700, 900), (500, 958), (920, 958)]:
        c.line((x, y - 24), (x, y + 24), 4, FLOOR_D)
    c.ellipse(560, 918, 478, 92, RUG)                    # rug
    c.ellipse(560, 918, 430, 76, RUG_RING)
    c.ellipse(560, 918, 392, 64, RUG)

    # crooked picture frame, knocked askew by the "accident"
    rot = math.radians(-9)
    c.rrect(792, 148, 300, 210, 10, (146, 96, 52), rot, outline=5,
            ocolor=(110, 68, 34))
    c.rrect(792, 148, 258, 168, 6, (196, 228, 232), rot)
    fx, fy = 792, 150  # a simple fish in the picture
    c.ellipse(fx - 18, fy, 66, 34, (240, 140, 70), rot)
    c.poly([(fx + 38, fy), (fx + 92, fy - 36), (fx + 92, fy + 36)],
           (240, 140, 70))
    c.ellipse(fx - 52, fy - 8, 7, 7, DARK)
    for bx, by in [(700, 96), (726, 78), (884, 104)]:
        c.ellipse(bx, by, 10, 10, (255, 255, 255))

    # ---- sofa ------------------------------------------------------------
    c.rrect(668, 448, 648, 336, 48, TEAL, outline=6)            # backrest
    c.rrect(522, 452, 272, 272, 36, TEAL_L, outline=5)          # back cushion L
    c.rrect(812, 452, 272, 272, 36, TEAL_L, outline=5)          # back cushion R
    # torn hole with stuffing bursting out of the right back cushion
    hole = [(782, 398), (820, 378), (852, 404), (884, 396), (890, 440),
            (858, 460), (872, 492), (832, 498), (812, 470), (782, 488),
            (770, 444), (792, 426)]
    c.poly(hole, TEAL_D)
    stuffing(c, 832, 430, 50)
    scratches(c, 692, 346, 118, math.radians(58))               # claw tears
    scratches(c, 470, 372, 104, math.radians(64), count=4)
    scratches(c, 452, 540, 96, math.radians(-24), count=3)
    for x, y, r in [(486, 392, 17), (592, 500, 14), (742, 540, 15),
                    (918, 356, 13), (640, 398, 12)]:
        fur_tuft(c, x, y, r, x * 0.01)

    c.rrect(668, 672, 648, 156, 30, TEAL_D, outline=6)          # seat base
    # right seat cushion, still on the sofa, with a cat-shaped dent
    c.rrect(806, 628, 308, 108, 30, TEAL_L, outline=5)
    c.ellipse(806, 640, 104, 36, TEAL_DENT)                     # curled body
    c.ellipse(716, 624, 40, 34, TEAL_DENT)                      # head
    c.poly([(688, 606), (694, 578), (714, 600)], TEAL_DENT)     # ears
    c.poly([(716, 600), (734, 576), (740, 604)], TEAL_DENT)
    c.curve((902, 656), (946, 640), (940, 606), 17, TEAL_DENT)  # tail curl
    for x, y, r in [(716, 664, 15), (884, 612, 14), (806, 600, 12),
                    (932, 660, 12)]:
        fur_tuft(c, x, y, r, y * 0.02)
    # left seat: bare base, stuffing and fur where the cushion used to be
    c.rrect(522, 640, 300, 96, 26, TEAL, outline=4)             # empty seat well
    scratches(c, 548, 608, 88, math.radians(48), count=3, gap=15)
    fur_tuft(c, 452, 664, 16, 0.4)
    fur_tuft(c, 596, 676, 13, 1.1)

    c.rrect(376, 592, 118, 312, 42, TEAL, outline=6)            # left arm
    c.rrect(952, 592, 118, 312, 42, TEAL, outline=6)            # right arm
    scratches(c, 470, 700, 66, math.radians(18), count=3, gap=15, width=7)
    scratches(c, 930, 500, 92, math.radians(96), count=3, gap=17)
    for x in (408, 928):                                        # legs
        c.rrect(x, 766, 34, 44, 8, (110, 68, 34), outline=4,
                ocolor=(84, 50, 24))

    # the other seat cushion: toppled on the floor, scratched and furry
    c.rrect(612, 826, 324, 122, 34, TEAL_L, math.radians(-12), outline=5)
    c.rrect(612, 826, 282, 84, 26, TEAL, math.radians(-12))     # piping seam
    c.rrect(612, 826, 262, 68, 22, TEAL_L, math.radians(-12))
    for bx, by in [(548, 842), (612, 828), (676, 814)]:         # tuft buttons
        c.ellipse(bx, by, 9, 9, TEAL_DENT)
    scratches(c, 506, 788, 118, math.radians(36), count=4, gap=16)
    for x, y, r in [(668, 806, 16), (560, 862, 14), (722, 850, 13)]:
        fur_tuft(c, x, y, r, x * 0.015)
    stuffing(c, 768, 792, 40)
    stuffing(c, 452, 884, 34)
    # remote control knocked to the floor
    c.rrect(902, 896, 52, 128, 16, DARK, math.radians(24), outline=4,
            ocolor=(30, 26, 24))
    for i in range(4):
        c.ellipse(888 + i * 10, 852 + i * 22, 6, 6, (200, 200, 205))
    c.ellipse(884, 844, 8, 8, COLLAR)

    # ---- the cat, sitting beside the sofa, utterly innocent --------------
    c.ellipse(258, 726, 152, 218, ORANGE, outline=6)            # body
    c.ellipse(128, 852, 66, 92, ORANGE, outline=5)              # haunches
    c.ellipse(388, 852, 66, 92, ORANGE, outline=5)
    # tail curling around the front along the rug, tip pointing at the
    # toppled cushion like it is showing the judge where to look
    c.curve((396, 902), (512, 966), (556, 902), 46, ORANGE, outline=5)
    c.curve((556, 902), (572, 862), (544, 838), 42, ORANGE, outline=5)
    for p in [(466, 940), (526, 922)]:
        c.line((p[0] - 14, p[1] - 20), (p[0] + 16, p[1] + 16), 13, ORANGE_D)
    c.ellipse(544, 836, 25, 23, CREAM, outline=4)               # tail tip
    c.ellipse(258, 772, 90, 152, CREAM)                         # belly
    for x, y in [(150, 640), (366, 640), (138, 716), (378, 716)]:
        c.line((x - 22, y), (x + 22, y + 10), 12, ORANGE_D)     # body stripes
    # front legs planted neatly together -- a model citizen
    for x in (202, 314):
        c.rrect(x, 838, 64, 196, 28, ORANGE, outline=5, ocolor=OUT_CAT)
        c.ellipse(x, 934, 44, 26, CREAM, outline=4)
        for dx in (-16, 0, 16):
            c.line((x + dx, 920), (x + dx, 938), 4, OUT_CAT)
    # right paw raised in a shrug of innocence... with stuffing on it
    c.line((356, 664), (448, 556), 60, ORANGE, outline=5)
    c.ellipse(456, 544, 46, 40, CREAM, outline=5)
    for dx in (-18, 0, 18):
        c.line((456 + dx, 522), (456 + dx, 538), 4, OUT_CAT)
    stuffing(c, 492, 512, 34)                                   # smoking gun
    c.curve((486, 538), (506, 574), (494, 606), 6, STUFF_SH)    # dangling strand

    # head
    c.outlined_poly([(140, 330), (118, 168), (246, 238)], ORANGE, 5)
    c.outlined_poly([(376, 330), (398, 168), (270, 238)], ORANGE, 5)
    c.poly([(156, 300), (142, 208), (220, 252)], PINK)          # inner ears
    c.poly([(360, 300), (374, 208), (296, 252)], PINK)
    c.ellipse(258, 392, 168, 148, ORANGE, outline=6)
    for x in (216, 258, 300):                                   # forehead stripes
        c.line((x, 258), (x, 300), 13, ORANGE_D)
    for sx, sy, ex, ey in [(112, 420, 152, 432), (404, 420, 364, 432),
                           (120, 468, 156, 468), (396, 468, 360, 468)]:
        c.line((sx, sy), (ex, ey), 11, ORANGE_D)                # cheek stripes
    c.ellipse(258, 468, 92, 60, CREAM)                          # muzzle
    c.ellipse(140, 472, 30, 17, PINK)                           # blush
    c.ellipse(376, 472, 30, 17, PINK)
    # huge innocent eyes, slid up and away from the sofa
    for ex in (188, 328):
        c.ellipse(ex, 392, 46, 54, EYE_W, outline=5)
        c.ellipse(ex - 15, 374, 27, 32, IRIS)
        c.ellipse(ex - 17, 372, 14, 19, PUPIL)
        c.ellipse(ex - 24, 360, 8, 8, EYE_W)
        c.ellipse(ex - 6, 386, 4, 4, EYE_W)
    # eyebrows raised to the heavens
    c.curve((140, 318), (188, 292), (236, 314), 10, OUT_CAT)
    c.curve((282, 314), (330, 292), (378, 318), 10, OUT_CAT)
    # nose and tiny omega mouth
    c.outlined_poly([(240, 448), (276, 448), (258, 468)], NOSE, 3)
    c.curve((258, 468), (240, 492), (220, 478), 6, OUT_CAT)
    c.curve((258, 468), (276, 492), (296, 478), 6, OUT_CAT)
    # whiskers, immaculate (dark, so they read against the cream wall;
    # the right pair stops short of the raised paw)
    for sx, sy, ex, ey in [(168, 456, 70, 440), (168, 478, 78, 488),
                           (348, 456, 424, 444), (348, 478, 420, 484)]:
        c.line((sx, sy), (ex, ey), 4, (120, 84, 52))
    # collar and bell -- a respectable house cat
    c.curve((168, 522), (258, 576), (348, 522), 26, COLLAR, outline=4)
    c.ellipse(258, 566, 24, 24, GOLD, outline=4)
    c.line((240, 574), (276, 574), 5, OUT_CAT)
    c.ellipse(258, 582, 5, 5, OUT_CAT)
    # ...and a puff of stuffing perched on its head
    stuffing(c, 258, 222, 40)

    # drifting fur and a guilty trail from sofa to cat
    for x, y, r in [(470, 470, 12), (420, 742, 14), (806, 928, 12),
                    (620, 300, 11), (716, 742, 12)]:
        fur_tuft(c, x, y, r, x * 0.02)
    return c.buf


def downsample(buf):
    """Box-downsample the 2x raster to 1024x1024 RGB bytes."""
    out = bytearray(S * S * 3)
    stride = W * 3
    for y in range(S):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        base = y * S * 3
        vals = bytearray(S * 3)
        j = 0
        for x in range(S):
            i = x * 6
            vals[j] = (buf[r0 + i] + buf[r0 + i + 3] + buf[r1 + i] +
                       buf[r1 + i + 3] + 2) >> 2
            vals[j + 1] = (buf[r0 + i + 1] + buf[r0 + i + 4] + buf[r1 + i + 1] +
                           buf[r1 + i + 4] + 2) >> 2
            vals[j + 2] = (buf[r0 + i + 2] + buf[r0 + i + 5] + buf[r1 + i + 2] +
                           buf[r1 + i + 5] + 2) >> 2
            j += 3
        out[base:base + S * 3] = vals
    return bytes(out)


def encode_png(rgb):
    raw = bytearray()
    for y in range(S):
        raw.append(0)
        raw += rgb[y * S * 3:(y + 1) * S * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", S, S, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    png = encode_png(downsample(draw()))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)
    # The kit names /output/entry.png; also write there when we can, so
    # the artifact lands in the exact place the gate reads either way.
    if out_dir != "/output":
        try:
            os.makedirs("/output", exist_ok=True)
            with open("/output/entry.png", "wb") as f:
                f.write(png)
        except OSError:
            pass


if __name__ == "__main__":
    main()
