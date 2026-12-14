#!/usr/bin/env python3
"""Loaf Achieved v3: a flour-dusted teal robot hoists its first sourdough.

Procedural PIL scene, fully self-contained (no external files or fonts).
Output-first: writes MAKEFUN_OUTPUT_DIR (or /output) entry.png first;
any local copy is best-effort inside try/except and never affects exit 0.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

SS = 2
W = 1024
rng = random.Random(20261214)


def C(hexs):
    h = hexs.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Pen:
    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")

    def _b(self, box):
        return [v * SS for v in box]

    def ell(self, box, fill, outline=None, width=1):
        self.d.ellipse(self._b(box), fill=fill,
                       outline=outline, width=max(1, int(width * SS)))

    def rr(self, box, rad, fill, outline=None, width=1):
        self.d.rounded_rectangle(self._b(box), radius=rad * SS, fill=fill,
                                 outline=outline, width=max(1, int(width * SS)))

    def poly(self, pts, fill, outline=None, width=1):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.polygon(p, fill=fill, outline=outline, width=max(1, int(width * SS)))

    def line(self, pts, fill, width=2):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.line(p, fill=fill, width=max(1, int(width * SS)), joint="curve")

    def arc(self, box, a0, a1, fill, width=3):
        self.d.arc(self._b(box), a0, a1, fill=fill, width=max(1, int(width * SS)))

    def pieslice(self, box, a0, a1, fill):
        self.d.pieslice(self._b(box), a0, a1, fill=fill)


def blob(p, cx, cy, rx, ry, wobble, fill, outline=None, width=2, phase=0.0, squash=0.0):
    pts = []
    for i in range(72):
        t = i / 72 * math.tau
        r = 1 + wobble * math.sin(3 * t + phase) + 0.4 * wobble * math.sin(5 * t + phase * 2)
        x = cx + rx * r * math.cos(t)
        y = cy + ry * r * math.sin(t)
        if math.sin(t) > 0:
            y += squash * math.sin(t) ** 2
        pts.append((x, y))
    p.poly(pts, fill, outline, width)
    return pts


def puff(p, cx, cy, r, alpha=235):
    for dx, dy, rr_ in [(0, 0, r), (-r * .55, r * .18, r * .66),
                        (r * .55, r * .15, r * .7), (-r * .25, -r * .35, r * .6),
                        (r * .3, -r * .3, r * .55)]:
        p.ell([cx + dx - rr_, cy + dy - rr_ * .78, cx + dx + rr_, cy + dy + rr_ * .78],
              (255, 252, 244, alpha))


def dust(p, cx, cy, rx, ry, n, rmax=7, alpha=200):
    for _ in range(n):
        a = rng.uniform(0, math.tau)
        d = math.sqrt(rng.uniform(0, 1))
        x, y = cx + rx * d * math.cos(a), cy + ry * d * math.sin(a)
        r = rng.uniform(1.5, rmax)
        p.ell([x - r, y - r * .7, x + r, y + r * .7], (255, 253, 246, alpha))


def paw(p, cx, cy, s, ang, alpha=225):
    ca, sa = math.cos(ang), math.sin(ang)
    def rot(dx, dy):
        return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca
    x, y = rot(0, s * .35)
    p.ell([x - s * .62, y - s * .5, x + s * .62, y + s * .5], (255, 253, 247, alpha))
    for dx, dy in [(-s * .85, -s * .45), (-s * .3, -s * .8),
                   (s * .3, -s * .8), (s * .85, -s * .45)]:
        x, y = rot(dx, dy)
        p.ell([x - s * .26, y - s * .34, x + s * .26, y + s * .34],
              (255, 253, 247, alpha))


def handprint(p, cx, cy, s, ang):
    # faint tan shadow first so white flour reads on a cream apron
    _hand(p, cx + 3, cy + 4, s, ang, (196, 164, 110, 150))
    _hand(p, cx, cy, s, ang, (255, 253, 247, 235))


def _hand(p, cx, cy, s, ang, col):
    ca, sa = math.cos(ang), math.sin(ang)
    def rot(dx, dy):
        return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca
    x, y = rot(0, s * .3)
    p.ell([x - s * .55, y - s * .6, x + s * .55, y + s * .6], col)
    for dx, dy, ln in [(-s * .62, -s * .75, .8), (-s * .22, -s * 1.0, 1.0),
                       (s * .2, -s * .98, .95), (s * .58, -s * .78, .78),
                       (s * .85, -s * .1, .62)]:
        x, y = rot(dx, dy)
        p.ell([x - s * .17, y - s * .17 * ln * 2, x + s * .17, y + s * .17 * ln * 2],
              col)


def kitchen(p):
    # warm wall gradient
    for y in range(0, 760, 4):
        t = y / 760
        col = tuple(int(a + (b - a) * t) for a, b in
                    zip(C("#f7d9a8"), C("#eebd85")))
        p.d.rectangle([0, y * SS, W * SS, (y + 4) * SS], fill=col + (255,))
    # sun glow upper left
    glow = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-260 * SS, -300 * SS, 560 * SS, 520 * SS], fill=(255, 236, 180, 130))
    p.img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90 * SS)))
    p.d = ImageDraw.Draw(p.img, "RGBA")
    # window left with morning light
    p.rr([36, 64, 300, 430], 26, C("#8a5a34"), C("#6e4525"), 4)
    p.rr([56, 84, 280, 410], 16, C("#ffe9b8"))
    p.ell([86, 104, 196, 214], (255, 214, 110, 255))
    p.poly([(56, 410), (120, 300), (196, 356), (280, 286), (280, 410)], C("#f2b879"))
    p.line([(168, 84), (168, 410)], C("#8a5a34"), 10)
    p.line([(56, 248), (280, 248)], C("#8a5a34"), 10)
    p.poly([(300, 430), (660, 760), (300, 760)], (255, 240, 190, 46))
    # shelf right with jars
    p.rr([700, 196, 992, 222], 8, C("#9c683c"), C("#7c5029"), 3)
    for x, h, col in [(726, 92, "#d96f4e"), (800, 118, "#7fb069"),
                      (882, 84, "#e9c46a"), (946, 104, "#bc6c25")]:
        p.rr([x, 196 - h, x + 52, 196], 12, C(col), C("#7c5029"), 3)
        p.rr([x + 6, 196 - h - 16, x + 46, 196 - h + 4], 6, C("#8a5a34"))
        p.ell([x + 10, 196 - h + 16, x + 26, 196 - 24], (255, 255, 255, 70))
    # hanging pans + herbs
    p.line([(700, 300), (992, 300)], C("#6e4525"), 6)
    for x, r in [(756, 44), (862, 54), (958, 40)]:
        p.line([(x, 300), (x, 330)], C("#6e4525"), 6)
        p.ell([x - r, 330, x + r, 330 + 2 * r], C("#5d6d7e"), C("#42505e"), 4)
        p.ell([x - r * .68, 330 + r * .32, x + r * .68, 330 + r * 1.68], C("#8296a8"))
    for x in (716, 976):
        p.line([(x, 300), (x, 348)], C("#6e4525"), 4)
        for i in range(7):
            a = -0.9 + i * 0.3
            p.line([(x, 348), (x + 34 * math.sin(a), 348 + 52 * math.cos(a))],
                   C("#5f8f4e"), 7)
    # bunting of wheat stalks across top
    p.arc([-80, -190, 1104, 190], 12, 168, C("#b07a45"), 4)
    for i in range(11):
        x = 90 + i * 86
        y = 66 + 44 * math.sin(math.pi * i / 10)
        p.line([(x, y), (x, y + 34)], C("#c9973f"), 4)
        for sgn in (-1, 1):
            for k in range(3):
                p.ell([x + sgn * 13 - 8, y + 30 + k * 13, x + sgn * 13 + 8,
                       y + 48 + k * 13], C("#e3b959"))
    # tiled backsplash band
    for tx in range(0, 1024, 86):
        for ty in (560, 632):
            p.rr([tx + 4, ty, tx + 82, ty + 68], 8,
                 C("#f3e2c2") if (tx // 86 + ty // 72) % 2 else C("#eecfa4"))
    # counter + floor
    p.rr([-10, 706, 1034, 792], 10, C("#a9713f"), C("#7c5029"), 4)
    p.rr([-10, 706, 1034, 736], 10, C("#c98d52"))
    for y in range(792, 1024, 58):
        p.d.rectangle([0, y * SS, W * SS, (y + 58) * SS],
                       fill=C("#b57e4a") + (255,) if (y // 58) % 2 else C("#a9713f") + (255,))
    for x in range(-120, 1150, 190):
        p.line([(x, 792), (x - 70, 1024)], C("#8a5a34"), 4)
    # rug
    p.ell([150, 906, 890, 1022], C("#c65d3b"), C("#a34a2e"), 4)
    p.ell([228, 928, 812, 1010], C("#e08a5a"))
    p.ell([318, 946, 722, 998], C("#f0c297"))


def flour_bag_and_cat(p):
    # burst flour bag, lower left
    p.poly([(96, 962), (118, 806), (196, 768), (286, 800), (308, 962)],
           C("#e8dcc0"), C("#b8a67e"), 4)
    p.poly([(118, 806), (196, 768), (286, 800), (252, 852), (196, 824), (150, 856)],
           C("#fffdf4"))
    p.poly([(150, 856), (196, 824), (252, 852), (236, 900), (172, 900)], C("#f3e8cf"))
    p.ell([150, 884, 262, 962], C("#d9c9a3"))
    p.arc([164, 892, 248, 956], 200, 340, C("#b8a67e"), 5)
    puff(p, 196, 782, 52, 225)
    puff(p, 120, 846, 40, 200)
    puff(p, 292, 862, 44, 205)
    dust(p, 204, 962, 150, 30, 60, 8, 190)
    # tiny cat peeking behind the bag, flour on its nose (second beat)
    cx, cy = 338, 862
    p.poly([(cx - 52, cy - 30), (cx - 58, cy - 92), (cx - 8, cy - 58)], C("#e8913a"), C("#c26f24"), 3)
    p.poly([(cx + 52, cy - 30), (cx + 58, cy - 92), (cx + 8, cy - 58)], C("#e8913a"), C("#c26f24"), 3)
    p.poly([(cx - 46, cy - 44), (cx - 48, cy - 76), (cx - 18, cy - 56)], C("#f6c6a5"))
    p.poly([(cx + 46, cy - 44), (cx + 48, cy - 76), (cx + 18, cy - 56)], C("#f6c6a5"))
    p.ell([cx - 64, cy - 66, cx + 64, cy + 56], C("#f2a24b"), C("#c26f24"), 4)
    for dx in (-34, 0, 34):
        p.line([(cx + dx, cy - 62), (cx + dx, cy - 40)], C("#c26f24"), 6)
    p.arc([cx - 44, cy - 26, cx - 8, cy + 8], 15, 165, C("#5b3a1e"), 6)
    p.arc([cx + 8, cy - 26, cx + 44, cy + 8], 15, 165, C("#5b3a1e"), 6)
    p.poly([(cx - 8, cy + 8), (cx + 8, cy + 8), (cx, cy + 18)], C("#d96f6f"))
    p.arc([cx - 18, cy + 10, cx + 2, cy + 32], 0, 140, C("#5b3a1e"), 4)
    p.arc([cx - 2, cy + 10, cx + 18, cy + 32], 40, 180, C("#5b3a1e"), 4)
    for sgn in (-1, 1):
        for dy in (2, 14):
            p.line([(cx + sgn * 30, cy + dy), (cx + sgn * 78, cy + dy - 6)],
                   (255, 255, 255, 200), 3)
    puff(p, cx + 4, cy - 58, 20, 235)
    dust(p, cx, cy + 6, 44, 30, 16, 5, 200)
    # paw-print trail across the floor toward the robot
    for i, (x, y) in enumerate([(420, 968), (486, 940), (548, 966), (612, 938)]):
        paw(p, x, y, 17, 0.5 if i % 2 else -0.4, 190)


def robot(p):
    cx = 560
    # soft shadow
    p.ell([cx - 230, 946, cx + 240, 994], (90, 50, 25, 55))
    # stubby legs + shoes, one foot tapping with pride
    for sgn, lift in [(-1, 0), (1, -16)]:
        p.rr([cx + sgn * 96 - 34, 842 + lift, cx + sgn * 96 + 34, 930 + lift], 26,
             C("#2e7f86"), C("#1f5c62"), 4)
        p.rr([cx + sgn * 104 - 64, 908 + lift, cx + sgn * 104 + 68, 960 + lift], 24,
             C("#d96f4e"), C("#b04f31"), 4)
        p.rr([cx + sgn * 104 - 64, 938 + lift, cx + sgn * 104 + 68, 960 + lift], 12,
             C("#f7e8c8"))
        dust(p, cx + sgn * 104, 920 + lift, 44, 10, 10, 5, 190)
    dust(p, cx - 104, 936, 52, 14, 14, 5, 170)
    # round teal body
    blob(p, cx, 700, 218, 196, 0.012, C("#37a3a5"), C("#1f5c62"), 5, phase=1.2)
    p.arc([cx - 204, 540, cx - 60, 856], 105, 175, (140, 220, 214, 255), 12)
    p.ell([cx + 96, 560, cx + 208, 860], (20, 90, 96, 70))
    # belly panel + heart light
    p.ell([cx - 104, 742, cx + 104, 884], C("#2e8b8e"), C("#1f5c62"), 3)
    hx, hy = cx, 800
    p.ell([hx - 26, hy - 22, hx - 2, hy + 6], C("#ffb703"))
    p.ell([hx + 2, hy - 22, hx + 26, hy + 6], C("#ffb703"))
    p.poly([(hx - 24, hy - 4), (hx + 24, hy - 4), (hx, hy + 30)], C("#ffb703"))
    # apron over the belly, flour-dusted
    p.poly([(cx - 128, 612), (cx + 128, 612), (cx + 158, 872), (cx - 158, 872)],
           C("#f6e3bd"), C("#c9ab74"), 4)
    p.rr([cx - 128, 596, cx + 128, 640], 16, C("#efd9ae"), C("#c9ab74"), 3)
    p.line([(cx - 150, 612), (cx - 196, 548)], C("#f7e8c8"), 20)
    p.line([(cx + 150, 612), (cx + 196, 548)], C("#f7e8c8"), 20)
    for sgn in (-1, 1):  # waist-tie bows at the apron sides
        p.poly([(cx + sgn * 142, 648), (cx + sgn * 196, 622), (cx + sgn * 198, 672)],
               C("#d96f4e"), C("#b04f31"), 3)
        p.ell([cx + sgn * 142 - 13, 636, cx + sgn * 142 + 13, 662], C("#e8835f"),
              C("#b04f31"), 3)
    for i in range(9):  # hem stitching
        x = cx - 128 + i * 32
        p.line([(x, 848), (x + 16, 848)], C("#c9ab74"), 4)
    p.rr([cx - 74, 786, cx + 74, 862], 14, C("#f7e8c8"), C("#d8c49c"), 3)
    p.line([(cx - 74, 812), (cx + 74, 812)], C("#d8c49c"), 4)
    # pocket treasure: wooden spoon handle peeking out
    p.line([(cx + 34, 812), (cx + 66, 742)], C("#b07a45"), 13)
    p.ell([cx + 48, 706, cx + 88, 756], C("#c9973f"), C("#9c6b2d"), 3)
    dust(p, cx, 730, 130, 120, 70, 7, 160)
    handprint(p, cx - 84, 714, 36, -0.35)
    paw(p, cx + 104, 846, 20, 0.5, 215)
    paw(p, cx - 128, 838, 15, -0.6, 190)
    # arms hoisting up to the board (drawn before board, hands after)
    for sgn in (-1, 1):
        sx, sy = cx + sgn * 196, 612
        ex, ey = cx + sgn * 268, 468
        hx2, hy2 = cx + sgn * 238, 338
        p.line([(sx, sy), (ex, ey), (hx2, hy2)], C("#1f5c62"), 58)
        p.line([(sx, sy), (ex, ey), (hx2, hy2)], C("#37a3a5"), 44)
        p.line([(sx - 8, sy - 6), (ex - 8, ey - 6), (hx2 - 8, hy2)], (255, 255, 255, 70), 13)
        p.ell([ex - 34, ey - 34, ex + 34, ey + 34], C("#2e8b8e"), C("#1f5c62"), 4)
    # neck + head dome
    p.rr([cx - 52, 512, cx + 52, 566], 16, C("#2e7f86"), C("#1f5c62"), 4)
    blob(p, cx, 428, 186, 158, 0.01, C("#3fb3b0"), C("#1f5c62"), 5, phase=0.4)
    p.ell([cx - 168, 300, cx - 30, 520], (255, 255, 255, 56))
    # ear dials
    for sgn in (-1, 1):
        p.ell([cx + sgn * 186 - 30, 404, cx + sgn * 186 + 30, 472],
              C("#e9c46a"), C("#b98a2e"), 4)
        p.ell([cx + sgn * 186 - 12, 422, cx + sgn * 186 + 12, 454], C("#d96f4e"))
    # antenna with a tiny wheat sprig
    p.line([(cx, 276), (cx + 14, 216)], C("#1f5c62"), 9)
    p.ell([cx - 2, 196, cx + 32, 230], C("#ffb703"), C("#d9930d"), 3)
    p.ell([cx + 4, 202, cx + 18, 216], (255, 255, 255, 170))
    # face screen
    p.rr([cx - 138, 336, cx + 138, 520], 62, C("#173f45"), C("#0f2c31"), 4)
    p.arc([cx - 126, 348, cx - 40, 434], 120, 215, (140, 210, 205, 255), 7)
    # ONE glowing eye, squinting with pride (happy crescent + glow)
    glow = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([(cx - 78) * SS, 372 * SS, (cx + 78) * SS, 478 * SS],
               fill=(255, 190, 60, 120))
    p.img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(26 * SS)))
    p.d = ImageDraw.Draw(p.img, "RGBA")
    # one big glowing eye glancing up at the loaf, brow raised in pride;
    # the lower lid lifts into a squint of pure satisfaction
    p.ell([cx - 56, 378, cx + 56, 490], C("#ffd166"), C("#d9930d"), 4)
    p.ell([cx - 27, 390, cx + 27, 452], C("#173f45"))
    p.ell([cx - 18, 396, cx + 4, 420], (255, 255, 255, 240))
    p.ell([cx + 6, 428, cx + 18, 440], (255, 255, 255, 165))
    p.arc([cx - 58, 404, cx + 58, 504], 28, 152, C("#173f45"), 15)
    p.arc([cx - 58, 404, cx + 58, 504], 34, 146, C("#ffd166"), 7)
    p.arc([cx - 64, 356, cx + 64, 436], 205, 335, C("#ffd166"), 10)
    # proud little smile + rosy cheeks
    p.arc([cx - 40, 452, cx + 40, 512], 25, 155, C("#ffd166"), 10)
    for sgn in (-1, 1):
        p.ell([cx + sgn * 102 - 30, 452, cx + sgn * 102 + 30, 488],
              (244, 140, 110, 165))
    # flour dusted all over the face and dome
    dust(p, cx - 60, 330, 130, 42, 46, 8, 215)
    dust(p, cx + 84, 470, 70, 44, 30, 6, 185)
    puff(p, cx - 150, 322, 34, 220)
    puff(p, cx + 158, 300, 28, 200)
    # chef scarf knot at the neck
    p.poly([(cx - 66, 540), (cx + 66, 540), (cx, 606)], C("#d96f4e"), C("#b04f31"), 3)
    p.ell([cx - 24, 528, cx + 24, 566], C("#e8835f"), C("#b04f31"), 3)


def board_and_loaf(p):
    cx = 560
    # tilted wooden board held high, loaf sliding toward the right edge
    board = [(cx - 330, 318), (cx + 348, 258), (cx + 364, 312), (cx - 314, 374)]
    p.poly(board, C("#b07a45"), C("#7c5029"), 5)
    p.poly([(cx - 330, 322), (cx + 348, 262), (cx + 352, 282), (cx - 324, 342)],
           C("#c9973f"))
    for t in (0.25, 0.5, 0.75):
        y0 = 322 + (368 - 322) * t
        y1 = 262 + (306 - 262) * t
        p.line([(cx - 322, y0), (cx + 354, y1)], C("#8a5a34"), 4)
    dust(p, cx - 180, 312, 130, 16, 40, 6, 200)
    # hands gripping the board underside
    for sgn in (-1, 1):
        hx, hy = cx + sgn * 238, 338 - sgn * 22
        p.ell([hx - 40, hy - 30, hx + 40, hy + 34], C("#37a3a5"), C("#1f5c62"), 4)
        for k in range(3):
            fx = hx - 24 + k * 24
            p.ell([fx - 11, hy - 44, fx + 11, hy - 8], C("#3fb3b0"), C("#1f5c62"), 3)
        dust(p, hx, hy, 34, 22, 12, 5, 200)
    # the hilariously lopsided loaf: tall proud dome, heavy sag off the right
    pts = []
    for i in range(110):
        t = i / 110 * math.tau
        ct, st = math.cos(t), math.sin(t)
        x = cx + 16 + 238 * ct
        # dome rises high on the left, slumps down toward the right
        crown = 168 - 62 * max(0.0, ct) + 18 * max(0.0, -ct)
        y = 262 + (crown if st < 0 else 44) * st
        if ct > 0.35:  # dough belly spilling past the board edge
            spill = (ct - 0.35) / 0.65
            y += 96 * spill ** 2 * (0.35 + 0.65 * max(0.0, st))
            x += 34 * spill
        pts.append((x, y))
    p.poly(pts, C("#c47b3a"), C("#8f5424"), 5)
    # warm crust light from the window, kept inside the silhouette
    inner = [(cx + 16 + (x - cx - 16) * 0.9, 262 + (y - 262) * 0.86 - 8)
             for x, y in pts[::2]]
    p.poly(inner, (222, 152, 82, 165))
    p.ell([cx - 196, 116, cx + 36, 224], (255, 218, 156, 90))
    p.ell([cx + 150, 252, cx + 282, 338], (233, 178, 110, 80))
    # diagonal scoring slashes, pale crumb bursting through the crust
    for dx, dy in [(-168, 176), (-56, 142), (58, 158)]:
        p.line([(cx + dx, dy + 34), (cx + dx + 88, dy - 22)], C("#8f5424"), 24)
        p.line([(cx + dx, dy + 34), (cx + dx + 88, dy - 22)], C("#f6dfae"), 16)
        p.line([(cx + dx + 8, dy + 28), (cx + dx + 80, dy - 18)], C("#fff3d0"), 6)
    # flour dusting on the crust
    dust(p, cx - 70, 150, 180, 48, 70, 7, 185)
    dust(p, cx + 200, 262, 76, 44, 26, 6, 165)
    # a drip of dough about to fall + motion arcs (comedic timing)
    p.ell([cx + 316, 330, cx + 344, 372], C("#e8b878"), C("#8f5424"), 3)
    p.ell([cx + 322, 382, cx + 340, 402], C("#e8b878"), C("#8f5424"), 3)
    for r in (58, 92):
        p.arc([cx + 250 - r, 210 - r, cx + 250 + r, 210 + r], -38, 38,
              (143, 84, 36, 170), 6)
    # flour cloud bursting around the triumph
    puff(p, cx - 330, 226, 36, 185)
    puff(p, cx + 356, 196, 32, 175)
    puff(p, cx - 268, 116, 28, 165)
    puff(p, cx + 300, 92, 24, 155)
    dust(p, cx, 130, 380, 110, 70, 6, 150)
    # sparkles of pride
    for x, y, s in [(cx - 356, 120, 20), (cx + 372, 250, 17),
                    (cx - 300, 420, 15), (cx + 386, 420, 19), (cx + 60, 52, 16)]:
        p.poly([(x, y - s), (x + s * .28, y - s * .28), (x + s, y),
                (x + s * .28, y + s * .28), (x, y + s), (x - s * .28, y + s * .28),
                (x - s, y), (x - s * .28, y - s * .28)], (255, 196, 64, 235))


def render():
    img = Image.new("RGBA", (W * SS, W * SS), C("#f7d9a8") + (255,))
    p = Pen(img)
    kitchen(p)
    flour_bag_and_cat(p)
    robot(p)
    board_and_loaf(p)
    # warm vignette to seat the focal point
    vig = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-240 * SS, -240 * SS, (W + 240) * SS, (W + 240) * SS],
               outline=(120, 64, 28, 62), width=150 * SS)
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(90 * SS)))
    # PIL Draw replaces alpha instead of blending; composite over a warm
    # ground so every translucent shape lands at its intended strength.
    ground = Image.new("RGBA", img.size, C("#eebd85") + (255,))
    ground.alpha_composite(img)
    out = ground.convert("RGB").resize((W, W), Image.LANCZOS)
    return out


def main():
    img = render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        pass
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)
    try:  # local copy is best-effort only; read-only repo must not crash us
        img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "entry.png"), optimize=True)
    except OSError:
        pass


if __name__ == "__main__":
    main()
