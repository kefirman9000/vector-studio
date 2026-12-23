"""Isometric scenes after the references (own designs, general techniques):
  toy_blocks     - wooden toys from plain solids in poster colours, without outlines
  sunset_strip   - a street corner in a few evening colours that fills the page
  ribbon_numbers - giant numbers made of a folded band, with ladders and climbers"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _out, _page
from .geoart12 import Kit
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart17 import ALL
from .geoart19 import SKINS, Iso, _worker
from .geoart20 import _merge
from .geoart21 import _start
from .geoart25 import _fine
from .geoart5 import _letter, _off
from .overprint import SC
from .retro3d import seal

# ---------------------------------------------------------------- wooden toys
#       page, big shapes behind (2), the four paints
TOYS = [("#F2EEE4", "#161616", "#D9D4C6", ["#D9263A", "#1F55B5", "#F2B51D", "#161616"]), ("#F6C22E", "#1B1B3A", "#FFFFFF", ["#E0392B", "#2A6FDB", "#FFF4DC", "#1B1B3A"]), ("#CFE3E8", "#1E2A44", "#F6F1E4", ["#F0642E", "#1C7F86", "#F6C445", "#1E2A44"]),
        ("#F3C9C2", "#3A1230", "#FFF3E6", ["#C8325A", "#3A54B0", "#F2A52E", "#3A1230"]), ("#1E2347", "#F2B51D", "#E4E0F4", ["#F0463C", "#3E8EF0", "#F2B51D", "#F6F1E4"])]


def toy_blocks(rng, W, H, pal=None):
    bg, big, pale, paint = _colors(rng, TOYS)
    doc, k, X, Y, m = _start(W, H, bg, "#15121C")
    R, B, G, K = paint
    ink = "#15121C"
    # poster shapes behind
    a = rng.choice([1, -1])
    fx = (lambda x: x) if a > 0 else (lambda x: X - x)
    lay = rng.choice(["wedge", "rounds", "bars", "blocks"])
    if lay == "wedge":
        k.put(k.poly([(fx(0), Y * 0.42), (fx(X * 0.62), -0.1), (fx(X * 0.98), -0.1), (fx(0), Y * 0.98)]), big)
        k.put(k.poly([(fx(X), Y * 0.55), (fx(X), Y + 0.1), (fx(X * 0.25), Y + 0.1)]), pale)
        for q in range(3):
            u = X * (0.78 + 0.08 * q)
            k.put(k.poly([(fx(u), -0.1), (fx(u + 0.05), -0.1), (fx(u + 0.05 - 0.72 * (Y + 0.2)), Y + 0.1), (fx(u - 0.72 * (Y + 0.2)), Y + 0.1)]), (R, B, G)[q])
        k.put(k.ell(fx(X * 0.12), Y * 0.16, 0.075), R)
        k.put(k.poly([(fx(X * 0.9) - 0.07, Y * 0.9), (fx(X * 0.9) + 0.07, Y * 0.9), (fx(X * 0.9), Y * 0.9 - 0.12)]), G if G != pale else B)
    elif lay == "rounds":
        r = 0.46
        k.put(k.ell(X / 2, Y / 2, r), big)
        k.put(k.poly([(fx(X / 2), Y / 2 + r)] + [(fx(X / 2 + r * math.sin(t)), Y / 2 + r * math.cos(t)) for t in (math.pi * i / 60 for i in range(61))]), pale)
        for (u, v), c in zip(((0, 0), (X, 0), (X, Y), (0, Y)), rng.sample([R, B, G, big], 4)):
            for q, z in enumerate((c, bg, c)):
                k.put(k.ell(u, v, 0.27 - 0.075 * q), z)
    elif lay == "bars":
        k.put(k.poly([(-0.1, Y * 0.62), (X + 0.1, Y * 0.62), (X + 0.1, Y + 0.1), (-0.1, Y + 0.1)]), big)
        for q in range(7):
            u = X * (0.06 + 0.15 * q)
            k.put(k.poly([(u, -0.1), (u + X * 0.05, -0.1), (u + X * 0.05, Y * 0.62), (u, Y * 0.62)]), pale)
        k.put(_clip(k.ell(fx(X * 0.7), Y * 0.62, 0.42), k.poly([(-0.1, -0.1), (X + 0.1, -0.1), (X + 0.1, Y * 0.62), (-0.1, Y * 0.62)]), AND), R if R != big else B)
        k.put(k.poly([(-0.1, Y * 0.62), (X + 0.1, Y * 0.62), (X + 0.1, Y * 0.64), (-0.1, Y * 0.64)]), G if G != big else B)
    else:
        n = 3 if X < 1.3 else 4
        w_, h_ = X / n, Y / max(2, round(Y / (X / n)))
        cs_ = [big, pale, bg, big, bg, pale]
        for i in range(n):
            for j in range(max(2, round(Y / w_))):
                u, v = i * w_, j * h_
                c = cs_[(i * 2 + j * 3) % 6]
                sq = k.poly([(u, v), (u + w_, v), (u + w_, v + h_), (u, v + h_)])
                k.put(sq, c)
                f = [z for z in (big, pale, bg) if z != c][(i + j) % 2]
                q = (i * 3 + j * 5) % 4
                if q == 0:
                    k.put(k.poly([(u, v), (u + w_, v), (u, v + h_)]), f)
                elif q == 1:
                    k.put(_clip(k.ell(u, v + h_, min(w_, h_)), sq, AND), f)
                elif q == 2:
                    for z in range(4):
                        k.put(k.poly([(u + w_ * z / 4, v), (u + w_ * (z + 0.5) / 4, v), (u + w_ * (z + 0.5) / 4, v + h_), (u + w_ * z / 4, v + h_)]), f)
                else:
                    k.put(k.ell(u + w_ / 2, v + h_ / 2, min(w_, h_) * 0.36), f)
    kind = rng.choice(["train", "truck", "plane", "robot", "ship", "tractor", "snail"])
    S = []                                                                    # solids: (box, function)
    I = Iso(k, 0, 0, 1, ink, 0.0)
    I.way = rng.choice([1, -1])
    box = lambda x, y, z, w, d, h, c, r=None, t=None: S.append(((x, y, z, x + w, y + d, z + h), lambda: I.box(x, y, z, w, d, h, c, right=r or mix(c, ink, 0.32), top=t or mix(c, WHITE, 0.25), line=False)))

    def tube(x, y, z, r, L, ax, c, cap=None, r2=None):
        q = max(r, r2 or 0)
        b = {"x": (x, y - q, z - q, x + L, y + q, z + q), "y": (x - q, y, z - q, x + q, y + L, z + q), "z": (x - q, y - q, z, x + q, y + q, z + L)}[ax]
        S.append((b, lambda: I.tube((x, y, z), r, L, ax, c, cap=cap or mix(c, WHITE, 0.2), r2=r2, bands=7)))

    def wheel(x, y, r, c, cap, t=0.34):
        def f():
            I.tube((x, y, r), r, t, "y", c, cap=cap, bands=7)
            I.disc((x, y + t + 0.001, r), r * 0.34, "y", c, False)
            I.disc((x, y + t + 0.002, r), r * 0.1, "y", ink, False)
        S.append(((x - r, y, 0, x + r, y + t, 2 * r), f))

    def face_y(x, y, z, r, wide=0.0):                                         # a plain eye on a side that faces y
        S.append(((x - r, y, z - r, x + r, y + 0.01, z + r), lambda: [I.disc((x, y, z), r, "y", WHITE, False), I.disc((x + r * 0.2, y, z), r * 0.5, "y", ink, False)]))
    c4 = [R, B, G]
    if kind == "train":
        for x, c, cap in ((0.75, B, R), (2.35, R, G), (3.75, G, B)):
            wheel(x, 0.0, 0.62 if x < 1 else 0.48, c, cap)
            wheel(x, 2.05, 0.62 if x < 1 else 0.48, c, cap)
        box(0.0, 0.42, 0.62, 4.6, 1.55, 0.3, K if K != big else R)
        box(0.0, 0.42, 0.92, 1.4, 1.55, 2.0, G, R, B)
        box(-0.15, 0.27, 2.92, 1.7, 1.85, 0.22, B, mix(B, ink, 0.3), mix(B, WHITE, 0.2))
        S.append(((0.4, 1.97, 1.9, 1.0, 1.98, 2.6), lambda: I.face([(0.35, 1.975, 1.85), (1.05, 1.975, 1.85), (1.05, 1.975, 2.55), (0.35, 1.975, 2.55)], pale, False)))
        tube(1.4, 1.2, 1.65, 0.72, 2.75, "x", R, B)
        tube(3.55, 1.2, 2.3, 0.2, 1.15, "z", G, mix(G, ink, 0.4), 0.34)
        tube(2.35, 1.2, 2.3, 0.3, 0.32, "z", B)
        box(4.6, 0.6, 0.2, 0.35, 1.2, 0.5, G, R, B)
        box(-2.9, 0.42, 0.62, 2.4, 1.55, 0.25, B, R, G)
        wheel(-2.25, 2.05, 0.45, R, B)
        wheel(-1.1, 2.05, 0.45, G, R)
        box(-0.5, 1.05, 0.68, 0.5, 0.3, 0.16, ink)
        for q, (c, r_) in enumerate(((R, 0.36), (G, 0.36), (B, 0.36))):
            tube(-2.45 + 0.78 * q, 0.55, 1.23, r_, 1.3, "y", c, mix(c, WHITE, 0.35))
        tube(-2.06, 0.55, 1.86, 0.36, 1.3, "y", B, G)
        tube(-1.28, 0.55, 1.86, 0.36, 1.3, "y", R, G)
    elif kind == "truck":
        for x in (0.6, 1.75, 3.95):
            wheel(x, 0.0, 0.55, ink if big != ink else B, G)
            wheel(x, 2.1, 0.55, B, G if x < 3 else R)
        box(0.0, 0.45, 0.62, 4.9, 1.6, 0.28, ink)
        box(3.1, 0.45, 0.9, 1.0, 1.6, 1.75, R, G, B)
        box(4.1, 0.45, 0.9, 0.85, 1.6, 0.85, B, R, G)
        S.append(((3.3, 2.05, 1.7, 3.9, 2.06, 2.4), lambda: I.face([(3.28, 2.055, 1.7), (3.92, 2.055, 1.7), (3.92, 2.055, 2.4), (3.28, 2.055, 2.4)], pale, False)))
        for y in (0.7, 1.5):
            S.append(((4.95, y, 1.2, 4.96, y + 0.3, 1.5), lambda y=y: I.disc((4.955, y + 0.15, 1.35), 0.17, "x", WHITE, False)))
        box(-0.2, 0.35, 0.9, 3.1, 1.8, 0.22, G, R, B)
        box(-0.2, 0.35, 1.12, 0.22, 1.8, 0.9, R)
        for q, c in enumerate((B, G, R, G, R, B)):
            x_, y_ = 0.12 + 0.92 * (q % 3), 0.45 + 0.8 * (q // 3)
            box(x_, y_, 1.12, 0.84, 0.74, 0.7, c)
        tube(0.95, 1.1, 1.82, 0.42, 0.8, "z", R, G, 0.01)
        tube(1.95, 0.55, 2.2, 0.38, 1.1, "y", B, G)
    elif kind == "plane":
        tube(0.0, 2.6, 1.7, 0.3, 1.5, "x", B, B, 0.72)
        tube(1.5, 2.6, 1.7, 0.72, 2.6, "x", R, B)
        tube(4.1, 2.6, 1.7, 0.62, 0.45, "x", G, R, 0.42)
        tube(4.55, 2.6, 1.7, 0.16, 0.4, "x", ink)
        box(4.72, 2.47, 0.5, 0.12, 0.26, 2.4, G, B, R)
        box(4.72, 1.4, 1.57, 0.12, 2.4, 0.26, G, B, R)
        box(2.1, 0.0, 1.95, 1.35, 1.9, 0.2, G, R, B)
        box(2.1, 3.25, 1.95, 1.35, 1.95, 0.2, G, R, B)
        box(1.9, 0.0, 3.35, 1.45, 5.2, 0.2, B, R, G)
        for y in (0.8, 4.3):
            for x in (2.25, 3.1):
                tube(x, y, 2.15, 0.07, 1.2, "z", ink)
        box(0.05, 2.5, 1.95, 0.85, 0.2, 1.25, R, G, B)
        box(0.0, 1.6, 1.78, 0.8, 2.0, 0.16, G, R, B)
        wheel(3.3, 1.85, 0.42, B, G, 0.25)
        wheel(3.3, 3.25, 0.42, B, G, 0.25)
        tube(3.3, 2.0, 0.42, 0.07, 1.4, "y", ink)
        box(3.2, 2.5, 0.42, 0.2, 0.2, 0.7, ink)
    elif kind == "robot":
        for y, c in ((0.35, B), (1.65, R)):
            box(0.35, y, 0.0, 1.5, 0.85, 0.45, c)
            tube(0.95, y + 0.42, 0.45, 0.3, 1.0, "z", G if c == R else R)
        box(0.2, 0.2, 1.45, 1.55, 2.45, 2.0, R, B, G)
        for q, (y, z, c) in enumerate(((0.85, 2.95, G), (1.45, 2.95, WHITE), (2.05, 2.95, G))):
            S.append(((1.75, y - 0.2, z - 0.2, 1.76, y + 0.2, z + 0.2), lambda y=y, z=z, c=c: I.disc((1.755, y, z), 0.21, "x", c, False)))
        S.append(((1.75, 0.6, 1.75, 1.76, 2.3, 2.4), lambda: [I.face([(1.755, 0.6, 1.75), (1.755, 2.3, 1.75), (1.755, 2.3, 2.5), (1.755, 0.6, 2.5)], pale, False)] + [I.face([(1.757, 0.75 + 0.3 * q, 1.85), (1.757, 0.93 + 0.3 * q, 1.85), (1.757, 0.93 + 0.3 * q, 1.95 + h_), (1.757, 0.75 + 0.3 * q, 1.95 + h_)], (R, B, G, R, B)[q], False) for q, h_ in enumerate((0.15, 0.4, 0.28, 0.45, 0.2))]))
        tube(0.95, 1.42, 3.45, 0.35, 0.28, "z", ink)
        box(0.1, 0.45, 3.73, 1.7, 1.95, 1.35, G, R, B)
        for y in (0.98, 1.87):
            S.append(((1.8, y - 0.3, 4.2, 1.81, y + 0.3, 4.8), lambda y=y: [I.disc((1.805, y, 4.52), 0.31, "x", WHITE, False), I.disc((1.806, y, 4.5), 0.15, "x", ink, False)]))
        S.append(((1.8, 0.8, 3.9, 1.81, 2.1, 4.1), lambda: I.face([(1.805, 0.85, 3.9), (1.805, 2.0, 3.9), (1.805, 2.0, 4.06), (1.805, 0.85, 4.06)], ink, False)))
        tube(0.95, 1.42, 5.08, 0.06, 0.55, "z", ink)
        tube(0.95, 1.42, 5.6, 0.2, 0.3, "z", R, B)
        tube(0.95, 2.4, 4.4, 0.28, 0.25, "y", B, R)
        tube(0.95, 2.65, 3.05, 0.3, 0.45, "y", B, G)
        up = rng.random() < 0.6
        tube(0.95, 3.2, 3.05 if up else 1.5, 0.24, 1.55, "z", G, R)
        tube(0.95, 3.2, 4.6 if up else 1.1, 0.34, 0.4, "z", R, B)
        tube(0.95, -0.35, 1.45, 0.24, 1.55, "z", G, R)
        tube(0.95, -0.25, 3.05, 0.3, 0.45, "y", B, G)
    elif kind == "ship":
        P0 = [(0.0, 0.35), (4.2, 0.35), (5.4, 1.2), (4.2, 2.05), (0.0, 2.05)]

        def hull(z0, h, c, c2, t, e=0.0):
            P = [(x + (e if x > 5 else 0), y) for x, y in P0]
            def f():
                I.face([(*P[4], z0), (*P[3], z0), (*P[3], z0 + h), (*P[4], z0 + h)], c, False)
                I.face([(*P[3], z0), (*P[2], z0), (*P[2], z0 + h), (*P[3], z0 + h)], c2, False)
                I.face([(*p, z0 + h) for p in P], t, False)
            S.append(((0, 0.35, z0, 5.4, 2.05, z0 + h), f))
        hull(0.0, 0.6, B, mix(B, ink, 0.35), B)
        hull(0.6, 0.55, R, mix(R, ink, 0.32), G)
        box(0.5, 0.6, 1.15, 2.9, 1.2, 0.75, G, B, pale)
        for q in range(4):
            S.append(((0.8 + 0.7 * q, 1.8, 1.3, 1.2 + 0.7 * q, 1.81, 1.7), lambda q=q: [I.disc((0.92 + 0.68 * q, 1.805, 1.54), 0.2, "y", WHITE, False), I.disc((0.92 + 0.68 * q, 1.806, 1.54), 0.12, "y", ink, False)]))
        box(1.5, 0.75, 1.9, 1.7, 0.9, 0.7, R, G, B)
        box(1.35, 0.65, 2.6, 2.0, 1.1, 0.15, pale)
        tube(1.05, 1.2, 1.9, 0.3, 1.5, "z", B, ink)
        tube(1.9, 1.2, 2.75, 0.3, 1.1, "z", R, ink)
        tube(2.7, 1.2, 2.75, 0.3, 0.8, "z", G, ink)
        tube(4.2, 1.2, 1.15, 0.06, 2.4, "z", ink)
        S.append(((4.25, 1.19, 2.7, 5.1, 1.21, 3.5), lambda: I.face([(4.26, 1.2, 3.5), (5.15, 1.2, 3.15), (4.26, 1.2, 2.8)], R, False)))
    elif kind == "tractor":
        wheel(0.95, -0.2, 1.05, ink if big != ink else B, G, 0.5)
        wheel(3.6, 0.0, 0.58, R, B, 0.4)
        box(0.3, 0.45, 0.85, 3.9, 1.3, 0.35, B)
        tube(1.9, 1.1, 1.75, 0.6, 2.2, "x", R, G)
        box(0.1, 0.4, 1.2, 1.7, 1.4, 0.6, G, B, R)
        for x in (0.2, 1.6):
            for y in (0.5, 1.6):
                tube(x, y, 1.8, 0.07, 1.5, "z", ink)
        box(-0.05, 0.3, 3.3, 1.95, 1.6, 0.2, B, R, G)
        tube(3.2, 1.1, 2.3, 0.14, 1.3, "z", G, ink)
        wheel(0.95, 1.9, 1.05, R, B, 0.5)
        wheel(3.6, 1.85, 0.58, R, B, 0.4)
        box(-2.9, 0.5, 0.7, 2.5, 1.3, 0.25, R, G, B)
        box(-0.4, 1.0, 0.75, 0.6, 0.25, 0.15, ink)
        wheel(-1.7, 1.85, 0.5, B, G, 0.3)
        for q, c in enumerate((G, B, G)):
            tube(-2.45 + 0.82 * q, 0.6, 1.35, 0.4, 1.1, "y", c, R)
    else:                                                                     # a snail on wheels
        wheel(0.8, 0.1, 0.42, B, G, 0.3)
        wheel(3.6, 0.1, 0.42, B, G, 0.3)
        wheel(0.8, 1.6, 0.42, B, G, 0.3)
        wheel(3.6, 1.6, 0.42, B, G, 0.3)
        box(0.0, 0.4, 0.5, 4.6, 1.2, 0.5, G, R, mix(G, WHITE, 0.3))
        def shell():
            for r_, c, q in ((1.35, R, 0), (1.02, G, 1), (0.7, B, 2), (0.4, pale, 3), (0.16, R, 4)):
                if q == 0:
                    I.tube((1.75, 0.45, 2.3), r_, 1.05, "y", c, cap=c, bands=7)
                else:
                    I.disc((1.75, 1.501, 2.3), r_, "y", c, False)
        S.append(((0.4, 0.45, 1.0, 3.1, 1.5, 3.65), shell))
        box(3.75, 0.45, 1.0, 0.8, 1.1, 1.7, G, R, B)
        face_y(4.15, 1.56, 2.2, 0.26)
        for y in (0.65, 1.3):
            tube(4.15, y, 2.7, 0.07, 0.75, "z", ink)
            tube(4.15, y, 3.4, 0.17, 0.3, "z", R, G)
        box(-0.9, 0.7, 0.55, 0.9, 0.6, 0.3, B)
    # the board it stands on: one step, or several on tall pages
    bx0, by0, bx1, by1 = min(b[0] for b, _f in S), min(b[1] for b, _f in S), max(b[3] for b, _f in S), max(b[4] for b, _f in S)
    feet = [b for b, _f in S if b[2] < 0.05]
    steps = [(0.55, 0.4)] if Y < 1.3 else [(0.4, 0.45), (0.75, 2.6)]
    tc = rng.sample([c for c in (R, B, G, pale) if c != big] or [R, B, G], 3)
    tc.sort(key=lambda c: luminance(c) < 0.75 and c != pale)                  # pale ones on top, so the block stands out from the page
    if luminance(tc[1]) >= 0.75 or tc[1] == pale:
        tc[1] = R
    sea = kind == "ship"

    def board(z1, e, h, c, c2, first):
        def f():
            x0_, y0_, x1_, y1_ = bx0 - e, by0 - e, bx1 + e, by1 + e
            I.box(x0_, y0_, z1 - h, x1_ - x0_, y1_ - y0_, h, c, right=mix(c, ink, 0.32), top=mix(c, WHITE, 0.16), line=False)
            I.face([(x0_, y1_, z1 - h * 0.62), (x1_, y1_, z1 - h * 0.62), (x1_, y1_, z1 - h * 0.38), (x0_, y1_, z1 - h * 0.38)], c2, False)
            I.face([(x1_, y0_, z1 - h * 0.62), (x1_, y1_, z1 - h * 0.62), (x1_, y1_, z1 - h * 0.38), (x1_, y0_, z1 - h * 0.38)], mix(c2, ink, 0.32), False)
            if not first:
                return
            top = mix(c, WHITE, 0.16)
            if sea:                                                           # waves
                y = y0_ + 0.22
                while y < y1_ - 0.12:
                    k.put(pen(k, [I.p(x0_ + 0.15 + (x1_ - x0_ - 0.3) * i / 80, y + 0.07 * math.sin(i * 0.55), z1) for i in range(81)], 0.045 * I.s), mix(top, WHITE, 0.45))
                    y += 0.34
            elif kind == "train":                                             # rails on sleepers
                x = x0_ + 0.25
                while x < x1_ - 0.35:
                    I.face([(x, by0 - 0.12, z1), (x + 0.24, by0 - 0.12, z1), (x + 0.24, by1 + 0.12, z1), (x, by1 + 0.12, z1)], mix(top, ink, 0.45), False)
                    x += 0.55
                for y in (by0 + 0.1, by1 - 0.24):
                    I.face([(x0_, y, z1), (x1_, y, z1), (x1_, y + 0.13, z1), (x0_, y + 0.13, z1)], mix(pale, ink, 0.12), False)
            else:                                                             # a stripe along the edge
                for q, z in ((0.14, c2), (0.24, top)):
                    I.face([(x0_ + q, y0_ + q, z1), (x1_ - q, y0_ + q, z1), (x1_ - q, y1_ - q, z1), (x0_ + q, y1_ - q, z1)], z, False)
            Z = []                                                            # shadows, right where it touches the board
            for b in feet:
                a = 0.3 * (b[3] - b[0]) if b[5] - b[2] > 0.7 and b[4] - b[1] < 0.6 else 0.0        # a wheel touches in the middle only
                Z += k.poly([I.p(b[0] + a, b[1], z1), I.p(b[3] - a, b[1], z1), I.p(min(x1_ - 0.05, b[3] - a + 0.34), b[1] + 0.2, z1), I.p(min(x1_ - 0.05, b[3] - a + 0.34), min(y1_ - 0.05, b[4] + 0.2), z1), I.p(b[0] + a + 0.34, min(y1_ - 0.05, b[4] + 0.2), z1), I.p(b[0] + a, b[4], z1)])
            k.put(_merge([r if pc.Orientation(r) else r[::-1] for r in Z]), mix(top, ink, 0.42))
        S.append(((bx0 - e, by0 - e, z1 - h, bx1 + e, by1 + e, z1), f))
    z_ = 0.0
    for i, (e, h) in enumerate(steps):
        c = B if sea and i == 0 else tc[i % 3]
        board(z_, e, h, c, tc[(i + 1) % 3] if tc[(i + 1) % 3] != c else pale, i == 0)
        z_ -= h
    # fit it all to the page
    pts = [(I.way * (x - y) * math.cos(math.pi / 6), (x + y) / 2 - z) for b, _f in S for x in (b[0], b[3]) for y in (b[1], b[4]) for z in (b[2], b[5])]
    x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    I.s = min(X * 0.93 / (x1 - x0), Y * 0.9 / (y1 - y0))
    I.cx, I.cy = X / 2 - (x0 + x1) / 2 * I.s, Y * 0.5 - (y0 + y1) / 2 * I.s
    for b, f in S:
        I.add(b, f)
    I.flush()
    seal(doc, W, H)
    name = {"train": "Train", "truck": "Truck", "plane": "Airplane", "robot": "Robot", "ship": "Ship", "tractor": "Tractor", "snail": "Snail"}[kind]
    title = "Wooden Toy %s Built From Cylinders, Cubes And Cones In Primary Colors, Bauhaus Style Isometric Poster" % name
    return doc, _out("toy_blocks", "Geometric Toy %s" % name, title, ["Geometric Toy %s" % name, "Bauhaus Toy Poster", "Wooden Toy Illustration"], "A toy %s made of plain solids in a few strong colors in front of bold diagonal shapes." % name.lower(),
                     ["toy", name.lower(), "wooden toy", "bauhaus", "isometric", "geometry", "cylinder", "cube", "primary colors", "kids room", "nursery", "constructivism", "poster"], [R, B, G, big], bg)


# ---------------------------------------------------------------- a street in a few colours
#         ink, dark teal, teal, pale teal, coral, pale coral, cream, yellow, blue, green
STRIP = [("#0A2230", "#0E5A66", "#6CC0BA", "#A9DCD3", "#F4694C", "#FBA98E", "#FFE9C9", "#FFC94A", "#3BA6E0", "#2FB57C"), ("#2A1038", "#5B2A7A", "#C48AD8", "#E6C6F0", "#FF6F61", "#FFB09C", "#FFF0D6", "#FFC43D", "#5B8DEF", "#3FBF9A"),
         ("#1B1B3A", "#2C4A8A", "#7FB2E5", "#BFDDF5", "#F9627D", "#FFB3BF", "#FFF4E0", "#FFD166", "#4F6FE0", "#4DBE8E"), ("#33150F", "#8A3B2A", "#E8A87C", "#F8D5B4", "#D9443A", "#F28A6A", "#FFF3DA", "#F2B134", "#2F8FA0", "#5F9F5A")]
NAMES = ["DINER", "MOTEL", "TACOS", "VINYL", "CINEMA", "SURF", "PIZZA", "BOOKS", "DONUTS", "RAMEN", "ARCADE", "COFFEE", "FLOWERS", "BAKERY"]


def _sign(I, word, on, m, a, z, h, c, face="bebas", stretch=1.0):
    """Letters on a wall. on: 'y' (wall faces y, text runs along x) or 'x' (text runs along y). a: middle of the word."""
    parts, x = [], 0.0
    for ch in word:
        if ch == " ":
            x += 300
            continue
        P, w = _letter(ch, face)
        parts.append((P, x))
        x += w + 60
    x -= 60
    f = h / 1000 * stretch
    way = I.way
    R = []
    for P, o in parts:
        for q in P:
            pts = [((u / SC + o - x / 2) * f, (1000 - v / SC) * h / 1000) for u, v in q]
            if on == "y":
                pts = [(a + way * u, m, z + v) for u, v in pts]
            else:
                pts = [(m, a - way * u, z + v) for u, v in pts]
            R.append([I.p(*p) for p in pts])
    k = I.k
    k.put(pc.SimplifyPolygons(k.poly(*R), pc.PFT_EVENODD), c)
    return x * f


def _wide(word, h, face="bebas"):
    return (sum(_letter(c, face)[1] + 60 for c in word if c != " ") - 60) * h / 1000


def _palm(I, rng, x, y, h, cols, z=0.0):
    ink, trunk, leaf, leaf2 = cols
    lean = rng.uniform(-0.35, 0.35)
    turn = rng.uniform(0, 1)

    def f():
        k = I.k
        u, v = I.p(x, y, z)
        s = I.s
        T = smooth([(u, v), (u + 0.25 * lean * s, v - 0.5 * h * s), (u + lean * s, v - h * s)], False, 16)
        n = len(T)
        L = [(a - (0.095 - 0.05 * i / n) * s, b) for i, (a, b) in enumerate(T)]
        R = [(a + (0.095 - 0.05 * i / n) * s, b) for i, (a, b) in enumerate(T)]
        P = k.poly(L + R[::-1])
        k.put(_off(P, I.lw * k.U * 0.6, pc.JT_ROUND), ink)
        k.put(P, trunk)
        for i in range(3, n - 1, 3):
            k.put(pen(k, [L[i], ((L[i][0] + R[i][0]) / 2, L[i][1] + 0.035 * s), R[i]], I.lw * 0.9), ink)
        a0, b0 = T[-1]
        order = sorted(range(10), key=lambda q: math.sin(TAU * (q + turn) / 10))
        for q in order:
            t = TAU * (q + turn) / 10
            dx, dy = math.cos(t), math.sin(t) * 0.5
            Lf = 1.22 * s * (0.9 + 0.12 * math.sin(q * 2.3))
            sp = smooth([(a0, b0), (a0 + dx * Lf * 0.5, b0 + dy * Lf * 0.42 - 0.3 * s), (a0 + dx * Lf, b0 + dy * Lf + 0.24 * s)], False, 14)
            m = len(sp)
            U, D = [], []
            for i, (a, b) in enumerate(sp):
                c, d = sp[min(m - 1, i + 1)], sp[max(0, i - 1)]
                ex, ey = c[0] - d[0], c[1] - d[1]
                e = math.hypot(ex, ey) or 1
                w = 0.15 * s * math.sin(math.pi * min(1, (i + 1.2) / m)) ** 0.7
                g = w * (1.0 if i % 3 else 0.5)
                U.append((a + ey / e * w * 0.7, b - ex / e * w * 0.7))
                D.append((a - ey / e * g, b + ex / e * g + 0.03 * s * (i % 3 > 0)))
            F = k.poly(U + D[::-1])
            k.put(_off(F, I.lw * k.U * 0.6, pc.JT_ROUND), ink)
            k.put(F, leaf if dy > -0.12 else leaf2)
            k.put(pen(k, sp[:-2], I.lw * 0.8), ink)
        for q in range(3):
            c = k.ell(a0 + (q - 1) * 0.07 * s, b0 + 0.05 * s, 0.055 * s)
            k.put(_off(c, I.lw * k.U * 0.6, pc.JT_ROUND), ink)
            k.put(c, trunk)
    I.add((x - 0.12, y - 0.12, z, x + 0.12, y + 0.12, z + h + 0.4), f)


def _auto(I, x, y, along, kind, c, c2, glass, ink, z=0.0):
    """A car of 2.1 by 0.95 with its middle at (x, y). along: 'x' or 'y'."""
    L, B_ = 2.15, 0.94
    P3 = (lambda a, b, h: (x + a, y + b, z + h)) if along == "x" else (lambda a, b, h: (x + b, y + a, z + h))
    side = lambda pts, b, col, lw=1.0: I.face([P3(a, b, h) for a, h in pts], col, lw=lw)
    dark = mix(c, ink, 0.28)

    def f():
        k = I.k
        b0, b1 = -B_ / 2, B_ / 2
        I.face([P3(-L / 2 - 0.05, b0 + 0.05, 0.001), P3(L / 2 + 0.05, b0 + 0.05, 0.001), P3(L / 2 + 0.05, b1 + 0.12, 0.001), P3(-L / 2 - 0.05, b1 + 0.12, 0.001)], mix(I.floor, ink, 0.45), False)
        body = [(-L / 2, 0.16), (L / 2, 0.16), (L / 2, 0.44), (-L / 2, 0.5)]
        hood = lambda a: 0.5 - 0.06 * (a + L / 2) / L
        sd, end = (c, dark) if along == "x" else (dark, c)
        for w in (-0.66, 0.66):
            I.disc(P3(w, b1 - 0.02, 0.18), 0.19, "y" if along == "x" else "x", ink, False)
        side(body, b1, sd)
        I.face([P3(L / 2, b0, 0.16), P3(L / 2, b1, 0.16), P3(L / 2, b1, 0.44), P3(L / 2, b0, 0.44)], end)
        I.face([P3(-L / 2, b0, 0.5), P3(L / 2, b0, 0.44), P3(L / 2, b1, 0.44), P3(-L / 2, b1, 0.5)], mix(c, WHITE, 0.22))
        for w in (-0.66, 0.66):                                               # wheels in their arches
            I.disc(P3(w, b1 + 0.003, 0.18), 0.2, "y" if along == "x" else "x", ink, False)
            I.disc(P3(w, b1 + 0.004, 0.18), 0.1, "y" if along == "x" else "x", c2, False)
        side([(-L / 2 + 0.05, 0.33), (L / 2 - 0.05, 0.3), (L / 2 - 0.05, 0.33), (-L / 2 + 0.05, 0.36)], b1 + 0.004, c2, 0.0)
        for b in (b0 + 0.16, b1 - 0.16):
            I.disc(P3(L / 2 + 0.004, b, 0.35), 0.075, "x" if along == "x" else "y", "#FFF6D8", lw=0.7)
        I.face([P3(L / 2 + 0.004, b0 + 0.3, 0.29), P3(L / 2 + 0.004, b1 - 0.3, 0.29), P3(L / 2 + 0.004, b1 - 0.3, 0.38), P3(L / 2 + 0.004, b0 + 0.3, 0.38)], ink, False)
        if kind == "open":                                                    # no roof: seats and a wind screen
            I.face([P3(-0.62, b0 + 0.09, 0.49), P3(0.26, b0 + 0.09, 0.47), P3(0.26, b1 - 0.09, 0.47), P3(-0.62, b1 - 0.09, 0.49)], ink, False)
            for a in (-0.56, -0.12):
                I.face([P3(a, b0 + 0.13, 0.5), P3(a + 0.24, b0 + 0.13, 0.5), P3(a + 0.24, b1 - 0.13, 0.5), P3(a, b1 - 0.13, 0.5)], c2, lw=0.6)
                I.face([P3(a, b0 + 0.13, 0.68), P3(a, b1 - 0.13, 0.68), P3(a + 0.03, b1 - 0.13, 0.5), P3(a + 0.03, b0 + 0.13, 0.5)], mix(c2, WHITE, 0.3), lw=0.6)
            I.face([P3(0.32, b0 + 0.07, 0.46), P3(0.32, b1 - 0.07, 0.46), P3(0.2, b1 - 0.1, 0.72), P3(0.2, b0 + 0.1, 0.72)], glass, lw=0.8)
        else:
            a0, a1, t0, t1 = {"car": (-0.72, 0.42, -0.5, 0.16), "van": (-1.05, 0.72, -1.02, 0.5), "pickup": (-0.1, 0.55, -0.04, 0.32)}[kind]
            h0, h1 = 0.47, 0.84 if kind != "van" else 1.02
            if kind == "pickup":
                I.face([P3(-L / 2 + 0.07, b0 + 0.08, 0.51), P3(-0.16, b0 + 0.08, 0.5), P3(-0.16, b1 - 0.08, 0.5), P3(-L / 2 + 0.07, b1 - 0.08, 0.51)], ink, False)
                I.face([P3(-L / 2 + 0.12, b0 + 0.12, 0.52), P3(-0.2, b0 + 0.12, 0.52), P3(-0.2, b1 - 0.12, 0.52), P3(-L / 2 + 0.12, b1 - 0.12, 0.52)], c2, False)
            e = 0.08
            side([(a0, h0), (a1, h0), (t1, h1), (t0, h1)], b1 - 0.05, sd)
            n = 2 if kind != "van" else 3
            for q in range(n if kind != "pickup" else 1):
                n_ = n if kind != "pickup" else 1
                u0, u1 = q / n_, (q + 1) / n_
                lo = lambda u: a0 + 0.07 + (a1 - a0 - 0.14) * u
                hi = lambda u: t0 + 0.05 + (t1 - t0 - 0.1) * u
                side([(lo(u0) + 0.02, h0 + 0.05), (lo(u1) - 0.02, h0 + 0.05), (hi(u1) - 0.02, h1 - 0.05), (hi(u0) + 0.02, h1 - 0.05)], b1 - 0.046, glass, 0.6)
            I.face([P3(a1, b0 + 0.05, h0), P3(a1, b1 - 0.05, h0), P3(t1, b1 - 0.05, h1), P3(t1, b0 + 0.05, h1)], end)
            g = lambda a, h: a1 + (t1 - a1) * a
            I.face([P3(g(0.12, 0), b0 + 0.11, h0 + (h1 - h0) * 0.12), P3(g(0.12, 0), b1 - 0.11, h0 + (h1 - h0) * 0.12), P3(g(0.86, 0), b1 - 0.11, h0 + (h1 - h0) * 0.86), P3(g(0.86, 0), b0 + 0.11, h0 + (h1 - h0) * 0.86)], glass, lw=0.6)
            I.face([P3(t0, b0 + 0.05, h1), P3(t1, b0 + 0.05, h1), P3(t1, b1 - 0.05, h1), P3(t0, b1 - 0.05, h1)], mix(c, WHITE, 0.3))
            del e, k
    if along == "x":
        I.add((x - L / 2, y - B_ / 2, z, x + L / 2, y + B_ / 2, z + 0.9), f)
    else:
        I.add((x - B_ / 2, y - L / 2, z, x + B_ / 2, y + L / 2, z + 0.9), f)


def sunset_strip(rng, W, H, pal=None):
    ink, dteal, teal, pale, coral, pcoral, cream, yel, blue, green = C = _colors(rng, STRIP)
    walk, road = pale, mix(dteal, ink, 0.25)
    doc = Doc(W, H, road)
    doc.layer("Scene")
    m = min(W, H)
    k = Kit(doc, "Scene", ink)
    k.frame(0, 0, m, _page(W, H))
    X, Y = W / m, H / m
    BL, RD = 6.4, 3.0                                                         # a block and the road next to it
    P = BL + RD
    s = max(0.052, 0.62 / (5.6 * 2)) * rng.uniform(1.0, 1.12)
    I = Iso(k, X / 2, Y / 2, s, ink, 0.0016)
    I.way = rng.choice([1, -1])
    I.floor = walk
    ox, oy = rng.uniform(2.6, 4.6), rng.uniform(2.6, 4.6)
    I.cy += 1.0 * s
    names = rng.sample(NAMES, len(NAMES))
    look = ([coral, cream, blue, yel, WHITE], ink, None, SKINS)
    seen = lambda x0, y0, x1, y1, top: (lambda q: min(a for a, _ in q) < X + 0.02 and max(a for a, _ in q) > -0.02 and min(b for _, b in q) < Y + 0.02 and max(b for _, b in q) > -0.02)([I.p(a, b, c) for a in (x0, x1) for b in (y0, y1) for c in (0, top)])
    walls = [(coral, pcoral), (cream, coral), (teal, pale), (pcoral, cream), (blue, pale), (yel, cream)]
    glass = mix(blue, WHITE, 0.45)
    sh = lambda c: mix(c, ink, 0.3)
    recent = []

    def wall_colour():
        q = rng.choice([w for w in walls if w not in recent[-2:]])
        recent.append(q)
        return q
    rect = lambda on, m_, a0, z0, a1, z1: [(a0, m_, z0), (a1, m_, z0), (a1, m_, z1), (a0, m_, z1)] if on == "y" else [(m_, a0, z0), (m_, a1, z0), (m_, a1, z1), (m_, a0, z1)]

    def window(on, m_, a0, z0, a1, z1, frame, bars=1):
        I.face(rect(on, m_, a0, z0, a1, z1), frame, lw=0.8)
        d = 0.05
        g = glass if on == "y" else mix(glass, ink, 0.3)
        I.face(rect(on, m_, a0 + d, z0 + d, a1 - d, z1 - d), g, lw=0.6)
        w = a1 - a0 - 2 * d
        T = [(a0 + d + 0.15 * w, z0 + d), (a0 + d + 0.38 * w, z0 + d), (a0 + d + 0.72 * w, z1 - d), (a0 + d + 0.49 * w, z1 - d)]
        I.face([(a, m_, z) if on == "y" else (m_, a, z) for a, z in T], mix(g, WHITE, 0.45), False)
        for q in range(1, bars + 1):
            a = a0 + (a1 - a0) * q / (bars + 1)
            I.line([(a, m_, z0) if on == "y" else (m_, a, z0), (a, m_, z1) if on == "y" else (m_, a, z1)], 1.6)

    def awning(on, m_, a0, a1, z, c, out=0.5):
        n = max(4, round((a1 - a0) / 0.24))
        for q in range(n):
            b0, b1 = a0 + (a1 - a0) * q / n, a0 + (a1 - a0) * (q + 1) / n
            col = c if q % 2 else WHITE
            pt = (lambda a, o, h: (a, m_ + o, h)) if on == "y" else (lambda a, o, h: (m_ + o, a, h))
            if on == "x":
                col = mix(col, ink, 0.14)
            I.face([pt(b0, 0, z + 0.36), pt(b1, 0, z + 0.36), pt(b1, out, z), pt(b0, out, z)], col, lw=0.6)
            I.face([pt(b0, out, z)] + [pt(b0 + (b1 - b0) * j / 8, out, z - 0.1 - 0.07 * math.sin(math.pi * j / 8)) for j in range(9)] + [pt(b1, out, z)], mix(col, ink, 0.12), lw=0.6)

    def roof(x, y, z, w, d, c, busy=True):
        """A flat roof with a rim, and what stands on it."""
        I.face([(x, y, z), (x + w, y, z), (x + w, y + d, z), (x, y + d, z)], mix(c, WHITE, 0.3))
        e = 0.13
        lo = {coral: pcoral, cream: teal, teal: pale, pcoral: cream, blue: pale, yel: pcoral}.get(c, pale)
        I.face([(x + e, y + e, z), (x + w - e, y + e, z), (x + w - e, y + d - e, z), (x + e, y + d - e, z)], mix(lo, dteal, 0.45), lw=0.8)
        I.face([(x + e, y + e + 0.14, z), (x + e + 0.14, y + e + 0.14, z), (x + w - e, y + e + 0.14, z), (x + w - e, y + d - e, z), (x + e + 0.14, y + d - e, z), (x + e + 0.14, y + e + 0.14, z)][1:], lo, False)

    def on_roof(x, y, z, w, d, c):
        what = rng.sample(["ac", "ac", "tank", "garden", "board", "sat", "party", "sky"], 3)
        spots = [(x + w * 0.27, y + d * 0.28), (x + w * 0.72, y + d * 0.3), (x + w * 0.42, y + d * 0.72)]
        for (u, v), q in zip(spots, what):
            if q == "ac":
                def f(u=u, v=v):
                    I.box(u - 0.32, v - 0.27, z, 0.64, 0.54, 0.38, pale)
                    I.disc((u, v, z + 0.382), 0.2, "z", dteal, lw=0.7)
                    I.disc((u, v, z + 0.384), 0.07, "z", pale, False)
                    for j in range(3):
                        I.line([(u - 0.25, v + 0.272, z + 0.1 + 0.09 * j), (u + 0.25, v + 0.272, z + 0.1 + 0.09 * j)], 0.7)
                I.add((u - 0.32, v - 0.27, z, u + 0.32, v + 0.27, z + 0.38), f)
            elif q == "tank":
                def f(u=u, v=v):
                    for a, b in ((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2)):
                        I.line([(u + a, v + b, z), (u + a, v + b, z + 0.42)], 2)
                    I.tube((u, v, z + 0.4), 0.36, 0.62, "z", pcoral)
                    I.tube((u, v, z + 1.02), 0.4, 0.3, "z", coral, r2=0.03)
                I.add((u - 0.36, v - 0.36, z, u + 0.36, v + 0.36, z + 1.4), f)
            elif q == "garden":
                def f(u=u, v=v):
                    I.box(u - 0.5, v - 0.26, z, 1.0, 0.52, 0.18, coral)
                    for j in range(5):
                        a, b = I.p(u - 0.36 + 0.18 * j, v + 0.02 * (-1) ** j, z + 0.34)
                        B = k.ell(a, b, 0.17 * s)
                        k.put(_off(B, I.lw * k.U * 0.5, pc.JT_ROUND), ink)
                        k.put(B, green if j % 2 else mix(green, WHITE, 0.25))
                I.add((u - 0.5, v - 0.26, z, u + 0.5, v + 0.26, z + 0.5), f)
            elif q == "sat":
                def f(u=u, v=v):
                    I.line([(u, v, z), (u, v, z + 0.4)], 2.4)
                    a, b = I.p(u, v, z + 0.55)
                    for r_, c_ in ((0.3, ink), (0.27, WHITE), (0.17, pale)):
                        k.put(k.ell(a, b, r_ * s, r_ * s * 0.8, rot=-0.5), c_)
                    I.line([(u, v, z + 0.55), (u + 0.1, v - 0.25, z + 0.7)], 1.2)
                I.add((u - 0.25, v - 0.25, z, u + 0.25, v + 0.25, z + 0.85), f)
            elif q == "sky":
                def f(u=u, v=v):
                    I.box(u - 0.42, v - 0.32, z, 0.84, 0.64, 0.14, cream, top=glass)
                    I.line([(u, v - 0.32, z + 0.14), (u, v + 0.32, z + 0.14)], 1.2)
                    I.line([(u - 0.42, v, z + 0.14), (u + 0.42, v, z + 0.14)], 1.2)
                I.add((u - 0.42, v - 0.32, z, u + 0.42, v + 0.32, z + 0.14), f)
            elif q == "party":
                parasol(u, v, z, rng.choice([coral, yel, blue]))
                _worker(I, rng, u + 0.35, v + 0.3, z, 0.8, look)
            else:                                                             # a billboard
                c2 = rng.choice([coral, blue, yel])
                pic = rng.choice(["sun", "eye", "cola", "wave"])
                def f(u=u, v=v, c2=c2, pic=pic):
                    for a in (-0.7, 0.0, 0.7):
                        I.line([(u + a, v, z), (u + a, v, z + 0.4)], 2.2)
                        I.line([(u + a, v - 0.3, z), (u + a, v, z + 0.8)], 1.4)
                    I.box(u - 0.95, v - 0.05, z + 0.35, 1.9, 0.12, 1.05, cream)
                    q_ = v + 0.075
                    I.face(rect("y", q_, u - 0.87, z + 0.42, u + 0.87, z + 1.33), c2, lw=0.7)
                    el = lambda a, b, r_, t0=0, t1=TAU, sq=1.0: [(u + a + r_ * math.cos(t0 + (t1 - t0) * j / 40), q_ + 0.002, z + 0.42 + b + r_ * sq * math.sin(t0 + (t1 - t0) * j / 40)) for j in range(41)]
                    if pic == "sun":
                        I.face(el(0.0, 0.18, 0.55, 0, math.pi), yel if c2 != yel else coral, False)
                        for j in range(3):
                            I.face(rect("y", q_ + 0.003, u - 0.87, z + 0.44 + 0.09 * j, u + 0.87, z + 0.47 + 0.09 * j), cream, False)
                    elif pic == "eye":
                        I.face(el(0, 0.45, 0.6, sq=0.55), WHITE, False)
                        I.face(el(0, 0.45, 0.28), ink, False)
                        I.face(el(-0.09, 0.54, 0.09), WHITE, False)
                    elif pic == "cola":
                        I.face([(u + a, q_ + 0.002, z + 0.42 + b) for a, b in ((-0.52, 0.08), (-0.18, 0.08), (-0.12, 0.72), (-0.58, 0.72))], WHITE, False)
                        I.line([(u - 0.35, q_ + 0.002, z + 1.1), (u - 0.22, q_ + 0.002, z + 1.31)], 2.0)
                        _sign(I, "ICE", "y", q_ + 0.002, u + 0.38, z + 0.68, 0.36, WHITE)
                    else:
                        for j in range(3):
                            I.face([(u - 0.87 + 1.74 * i / 30, q_ + 0.002 + 0.001 * j, z + 0.42 + 0.62 - 0.2 * j + 0.07 * math.sin(i / 30 * 13 + j)) for i in range(31)] + [(u + 0.87, q_ + 0.002 + 0.001 * j, z + 0.42), (u - 0.87, q_ + 0.002 + 0.001 * j, z + 0.42)], (cream, teal, dteal)[j], False)
                I.add((u - 0.95, v - 0.3, z, u + 0.95, v + 0.08, z + 1.45), f)

    def parasol(u, v, z, c):
        def f():
            I.tube((u, v, z), 0.26, 0.05, "z", WHITE)
            I.line([(u, v, z), (u, v, z + 0.8)], 2.0)
            n = 8
            ring = [(u + 0.55 * math.cos(TAU * (j + 0.25) / n), v + 0.55 * math.sin(TAU * (j + 0.25) / n), z + 0.68) for j in range(n)]
            for j in sorted(range(n), key=lambda j: math.cos(TAU * (j + 0.75) / n - math.pi / 4)):
                I.face([ring[j], ring[(j + 1) % n], (u, v, z + 0.98)], c if j % 2 else WHITE, lw=0.6)
        I.add((u - 0.45, v - 0.45, z, u + 0.45, v + 0.45, z + 1.0), f)

    def shop(x, y, w, d, h, z=0.1, name=None):
        c, trim = wall_colour()
        aw = rng.choice([a for a in (coral, blue, yel, dteal) if a != c])
        n_ = name if name is not None else names.pop() if names else ""
        base = rng.choice(["awning", "glass", "arch"])

        def f():
            I.box(x, y, z, w, d, h, c)
            I.face(rect("y", y + d + 0.002, x, z, x + w, z + 0.16), sh(c), False)
            y1, x1 = y + d + 0.003, x + w + 0.003
            band = z + 1.42                                                   # the shop front, then the sign, then upper windows
            dw = 0.62
            door = x + w * 0.5 - dw / 2
            for a0, a1 in ((x + 0.18, door - 0.14), (door + dw + 0.14, x + w - 0.18)):
                if a1 - a0 > 0.35:
                    window("y", y1, a0, z + 0.24, a1, z + 1.12, trim, 1 if a1 - a0 > 0.9 else 0)
            I.face(rect("y", y1, door, z, door + dw, z + 1.12), dteal, lw=0.9)
            I.face(rect("y", y1 + 0.001, door + 0.09, z + 0.3, door + dw - 0.09, z + 1.02), glass, lw=0.5)
            I.disc((door + dw - 0.05, y1 + 0.002, z + 0.55), 0.025, "y", yel, False)
            for q in range(max(1, int(d / 1.5))):
                a = y + d * (q + 0.5) / max(1, int(d / 1.5))
                window("x", x1, a - 0.5, z + 0.3, a + 0.5, z + 1.1, trim, 1)
            if n_:
                hh = min(0.42, (w - 0.5) / max(0.1, _wide(n_, 1.0)))
                sg = rng2.choice([ink, coral, dteal, blue])
                I.face(rect("y", y1, x + w / 2 - _wide(n_, hh) / 2 - 0.18, band + 0.12, x + w / 2 + _wide(n_, hh) / 2 + 0.18, band + 0.12 + hh + 0.2), sg if sg != c else ink, lw=0.9)
                _sign(I, n_, "y", y1 + 0.001, x + w / 2, band + 0.22, hh, cream)
            up = band + 0.85
            while up + 0.8 < z + h - 0.1:                                     # flats above
                nw = max(2, int(w / 0.85))
                for q in range(nw):
                    a = x + w * (q + 0.5) / nw
                    window("y", y1, a - 0.24, up, a + 0.24, up + 0.62, trim, 0)
                    I.box(a - 0.28, y1, up - 0.08, 0.56, 0.1, 0.06, trim)
                nd = max(2, int(d / 0.95))
                for q in range(nd):
                    a = y + d * (q + 0.5) / nd
                    window("x", x1, a - 0.24, up, a + 0.24, up + 0.62, trim, 0)
                up += 1.02
            I.face(rect("y", y1, x, z + h - 0.12, x + w, z + h - 0.06), trim, False)
            I.face(rect("x", x1, y, z + h - 0.12, y + d, z + h - 0.06), sh(trim), False)
            roof(x, y, z + h, w, d, c)
            if base == "awning":
                awning("y", y1, x + 0.08, x + w - 0.08, z + 1.14, aw)
            elif base == "arch":
                I.box(x + 0.0, y1, z + 1.2, w, 0.3, 0.08, trim)
        I.add((x, y, z, x + w, y + d, z + h), f)
        on_roof(x, y, z + h, w, d, c)

    class rng2:                                                               # picks inside the drawing keep the same order
        choice = staticmethod(lambda L, r=__import__("random").Random(rng.random()): r.choice(L))

    def tree(x, y, z=0.1, r=0.42):
        def f():
            I.line([(x, y, z), (x, y, z + 0.7)], 3.4)
            a, b = I.p(x, y, z + 1.0)
            B = _merge(k.ell(a, b, r * s) + k.ell(a - 0.26 * s, b + 0.14 * s, 0.3 * s) + k.ell(a + 0.27 * s, b + 0.12 * s, 0.3 * s) + k.ell(a, b - 0.24 * s, 0.32 * s))
            k.put(_off(B, I.lw * k.U * 0.6, pc.JT_ROUND), ink)
            k.put(B, mix(green, ink, 0.22))
            k.put(_clip(B, k.ell(a - 0.1 * s, b - 0.14 * s, r * 1.08 * s), AND), green)
            for q in range(5):
                k.put(k.ell(a + 0.3 * s * math.cos(q * 2.4), b + 0.2 * s * math.sin(q * 2.4) - 0.05 * s, 0.05 * s), mix(green, WHITE, 0.4))
        I.add((x - 0.2, y - 0.2, z, x + 0.2, y + 0.2, z + 1.5), f)

    def lamp(x, y, to, z=0.1):
        def f():
            u, v = I.p(x, y, z)
            q = smooth([(u, v), (u, v - 1.6 * s), (u + to * 0.16 * s, v - 2.0 * s), (u + to * 0.55 * s, v - 2.05 * s)], False, 12)
            k.put(pen(k, q, 0.075 * s + 2 * I.lw), ink)
            k.put(pen(k, q, 0.075 * s), blue)
            k.put(k.ell(u + to * 0.6 * s, v - 2.0 * s, 0.17 * s + I.lw, 0.075 * s + I.lw), ink)
            k.put(k.ell(u + to * 0.6 * s, v - 2.0 * s, 0.17 * s, 0.075 * s), yel)
        I.add((x - 0.08, y - 0.08, z, x + 0.08, y + 0.08, z + 2.2), f)

    def pool_yard(x, y):                                                      # a motel round a pool
        c, trim = coral, cream
        z = 0.1

        def wing():
            I.box(x, y, z, BL, 1.7, 2.5, c)
            n = 6
            for fl in (0, 1):
                z0 = z + 1.25 * fl
                for q in range(n):
                    a = x + BL * (q + 0.5) / n
                    I.face(rect("y", y + 1.703, a - 0.38, z0 + 0.02, a - 0.02, z0 + 0.84), (dteal, blue, yel)[(q + fl) % 3], lw=0.7)
                    window("y", y + 1.703, a + 0.06, z0 + 0.3, a + 0.42, z0 + 0.8, trim, 0)
            for q in range(2):
                window("x", x + BL + 0.003, y + 0.25 + 0.75 * q, z + 1.5, y + 0.75 + 0.75 * q, z + 2.1, trim, 0)
                window("x", x + BL + 0.003, y + 0.25 + 0.75 * q, z + 0.3, y + 0.75 + 0.75 * q, z + 0.9, trim, 0)
            roof(x, y, z + 2.5, BL, 1.7, c)
        I.add((x, y, z, x + BL, y + 1.7, z + 2.5), wing)

        def rail():
            I.box(x, y + 1.7, z + 1.12, BL, 0.42, 0.1, cream)
            for q in range(27):
                a = x + BL * q / 26
                I.line([(a, y + 2.12, z + 1.22), (a, y + 2.12, z + 1.6)], 0.9)
            I.line([(x, y + 2.12, z + 1.6), (x + BL, y + 2.12, z + 1.6)], 2.2)
            for q in range(5):
                a = x + BL * q / 4 * 0.98 + 0.05
                I.line([(a, y + 2.1, z), (a, y + 2.1, z + 1.12)], 2.0)
        I.add((x, y + 1.7, z + 1.1, x + BL, y + 2.14, z + 1.62), rail)

        def pool():
            px, py, pw, pd = x + 0.8, y + 3.0, 3.7, 2.3
            R = lambda e: [(px + pw / 2 + (pw / 2 + e) * (abs(math.cos(t)) ** 0.45) * (1 if math.cos(t) > 0 else -1), py + pd / 2 + (pd / 2 + e) * (abs(math.sin(t)) ** 0.45) * (1 if math.sin(t) > 0 else -1), z + 0.003) for t in (TAU * i / 80 for i in range(80))]
            I.face(R(0.22), WHITE)
            I.face(R(0.0), mix(blue, ink, 0.25), lw=0.8)
            A = k.poly([I.p(*q) for q in R(0.0)])
            k.put(_clip(A, k.poly([I.p(a, b, z - 0.16) for a, b, _ in R(0.0)]), AND), mix(blue, WHITE, 0.25))
            for q in range(7):
                a, b = px + 0.5 + (q * 0.83) % (pw - 0.9), py + 0.45 + (q * 0.61) % (pd - 0.7)
                L = [I.p(a + 0.09 * j, b, z - 0.05) for j in range(6)]
                k.put(_clip(pen(k, [(u, v + 0.03 * s * (-1) ** j) for j, (u, v) in enumerate(L)], I.lw * 1.4), A, AND), WHITE)
            for a, b, c_ in ((px + 1.0, py + 1.5, coral), (px + 2.8, py + 0.9, yel)):
                I.disc((a, b, z + 0.02), 0.3, "z", c_, lw=0.8)
                I.disc((a, b, z + 0.02), 0.14, "z", mix(blue, WHITE, 0.25), lw=0.7)
        I.add((x + 0.5, y + 2.7, z, x + 4.8, y + 5.6, z + 0.01), pool)
        for q in range(3):
            def bed(a=x + 5.15, b=y + 2.9 + 0.95 * q, c_=(coral, yel, blue)[q]):
                I.box(a, b, z + 0.12, 0.85, 0.42, 0.06, c_)
                I.face([(a + 0.85, b, z + 0.18), (a + 0.85, b + 0.42, z + 0.18), (a + 1.05, b + 0.42, z + 0.5), (a + 1.05, b, z + 0.5)], mix(c_, WHITE, 0.3))
            I.add((x + 5.15, y + 2.9 + 0.95 * q, z, x + 6.2, y + 3.32 + 0.95 * q, z + 0.4), bed)
        _worker(I, rng, x + 4.95, y + 5.3, z, 0.85, look)
        _worker(I, rng, x + 0.35, y + 3.8, z, 0.85, look, "up")
        _palm(I, rng, x + 0.4, y + 2.6, 3.0, (ink, pcoral, green, mix(green, ink, 0.25)), z)
        _palm(I, rng, x + 5.9, y + 5.95, 2.7, (ink, pcoral, green, mix(green, ink, 0.25)), z)
        tall_sign(x + 0.55, y + 5.85, "MOTEL")

    def tall_sign(x, y, word, z=0.1):
        c = rng.choice([blue, coral, dteal])

        def f():
            for a in (0.0, 1.05):
                I.box(x + a, y - 0.06, z, 0.12, 0.12, 2.1, cream)
            hh = 0.52
            w = _wide(word, hh) + 0.4
            I.box(x + 0.58 - w / 2, y - 0.09, z + 1.7, w, 0.2, 0.85, c)
            _sign(I, word, "y", y + 0.112, x + 0.58, z + 1.87, hh, WHITE)
            for q in range(int(w / 0.18)):
                I.disc((x + 0.58 - w / 2 + 0.1 + 0.18 * q, y + 0.112, z + 1.77), 0.03, "y", yel, False)
                I.disc((x + 0.58 - w / 2 + 0.1 + 0.18 * q, y + 0.112, z + 2.48), 0.03, "y", yel, False)
            cx, cz = x + 0.58, z + 2.95
            S = [(cx + (0.4 if j % 2 == 0 else 0.17) * math.cos(TAU * j / 10 + math.pi / 2), y + 0.05, cz + (0.4 if j % 2 == 0 else 0.17) * math.sin(TAU * j / 10 + math.pi / 2)) for j in range(10)]
            I.face(S, yel)
        I.add((x - 0.4, y - 0.09, z, x + 1.6, y + 0.12, z + 3.3), f)

    def diner(x, y):
        z = 0.1
        w, d, h = 4.6, 2.6, 1.7

        def f():
            I.box(x, y, z, w, d, h, cream)
            for q, c_ in enumerate((coral, dteal, coral)):
                I.face(rect("y", y + d + 0.002, x, z + 0.1 + 0.13 * q, x + w, z + 0.17 + 0.13 * q), c_, False)
                I.face(rect("x", x + w + 0.002, y, z + 0.1 + 0.13 * q, y + d, z + 0.17 + 0.13 * q), sh(c_), False)
            window("y", y + d + 0.004, x + 0.2, z + 0.6, x + 2.6, z + 1.35, coral, 4)
            window("y", y + d + 0.004, x + 3.6, z + 0.6, x + w - 0.2, z + 1.35, coral, 1)
            I.face(rect("y", y + d + 0.004, x + 2.8, z, x + 3.4, z + 1.35), dteal)
            I.face(rect("y", y + d + 0.005, x + 2.88, z + 0.35, x + 3.32, z + 1.27), glass, lw=0.6)
            window("x", x + w + 0.004, y + 0.2, z + 0.6, y + d - 0.2, z + 1.35, coral, 4)
            I.box(x - 0.12, y - 0.12, z + h, w + 0.24, d + 0.24, 0.16, coral)
            roof(x - 0.12, y - 0.12, z + h + 0.16, w + 0.24, d + 0.24, pcoral)
        I.add((x, y, z, x + w, y + d, z + h + 0.16), f)

        def top():
            zz = z + h + 0.16
            hh = 0.8
            wd = _wide("DINER", hh)
            for a in (-0.9, 0.0, 0.9):
                I.line([(x + w / 2 + a, y + d - 0.5, zz), (x + w / 2 + a, y + d - 0.5, zz + 0.3)], 2)
            for q in range(4, -1, -1):
                _sign(I, "DINER", "y", y + d - 0.5 - 0.02 * q, x + w / 2, zz + 0.25, hh, ink if q else yel)
            del wd
        I.add((x + 0.6, y + d - 0.62, z + h + 0.17, x + w - 0.6, y + d - 0.45, z + h + 1.4), top)
        on_spot = [(x + 1.0, y + 0.9), (x + 3.4, y + 0.8)]
        for u, v in on_spot:
            def ac(u=u, v=v):
                I.box(u - 0.35, v - 0.28, z + h + 0.16, 0.7, 0.56, 0.36, pale)
                I.disc((u, v, z + h + 0.522), 0.2, "z", dteal, lw=0.7)
            I.add((u - 0.35, v - 0.28, z + h + 0.17, u + 0.35, v + 0.28, z + h + 0.52), ac)
        for q in range(3):
            parasol(x + 0.7 + 1.45 * q, y + d + 1.0, z, (coral, blue, yel)[q])
            _worker(I, rng, x + 1.2 + 1.45 * q, y + d + 1.25, z, 0.85, look)
        for q in range(3):
            _auto(I, x + 0.9 + 1.5 * q, y + 5.15, "y", ("open", "car", "pickup")[q], (blue, yel, coral)[q], cream, glass, ink, z)

        _palm(I, rng, x + 5.4, y + 0.6, 3.2, (ink, pcoral, green, mix(green, ink, 0.25)), z)
        tree(x + 5.5, y + 2.4)
        tree(x + 5.7, y + 3.9)
        tall_sign(x + 4.7, y + 5.95, "OPEN")

    def fuel(x, y):
        z = 0.1
        shop(x, y, 3.0, 2.3, 2.0, name="")

        def snacks():                                                         # the sign stands on the roof, clear of the canopy
            hh = 0.62
            for a in (-0.75, 0.75):
                I.line([(x + 1.5 + a, y + 2.1, z + 2.0), (x + 1.5 + a, y + 2.1, z + 2.35)], 2)
            b = _wide("SNACKS", hh) / 2 + 0.16
            I.box(x + 1.5 - b, y + 2.05, z + 2.3, 2 * b, 0.1, hh + 0.24, ink)
            _sign(I, "SNACKS", "y", y + 2.152, x + 1.5, z + 2.42, hh, yel)
        I.add((x + 0.3, y + 2.04, z + 2.01, x + 2.7, y + 2.16, z + 3.2), snacks)

        def can():
            for a in (0.4, 3.9):
                I.box(x + 1.0 + a, y + 4.1, z, 0.16, 0.16, 2.0, cream)
            I.box(x + 1.0, y + 3.1, z + 2.0, 4.6, 2.1, 0.3, coral)
            I.face(rect("y", y + 5.203, x + 1.0, z + 2.1, x + 5.6, z + 2.2), cream, False)
            I.face(rect("x", x + 5.603, y + 3.1, z + 2.1, y + 5.2, z + 2.2), sh(cream), False)
            I.face([(x + 1.15, y + 3.25, z + 2.3), (x + 5.45, y + 3.25, z + 2.3), (x + 5.45, y + 5.05, z + 2.3), (x + 1.15, y + 5.05, z + 2.3)], pale, lw=0.8)
            S = [(x + 3.3 + (0.72 if j % 2 == 0 else 0.3) * math.cos(TAU * j / 10), y + 4.15 + (0.72 if j % 2 == 0 else 0.3) * math.sin(TAU * j / 10), z + 2.301) for j in range(10)]
            I.face(S, yel)
        I.add((x + 1.0, y + 3.1, z + 1.95, x + 5.6, y + 5.2, z + 2.3), can)
        for q in range(2):
            def pump(a=x + 2.3 + 1.7 * q, b=y + 4.0):
                I.box(a, b, z, 0.34, 0.28, 0.85, coral)
                I.face(rect("y", b + 0.283, a + 0.05, z + 0.5, a + 0.29, z + 0.75), cream, lw=0.6)
                I.disc((a + 0.17, b + 0.14, z + 1.0), 0.17, "y", yel)
            I.add((x + 2.3 + 1.7 * q, y + 4.0, z, x + 2.64 + 1.7 * q, y + 4.28, z + 1.2), pump)
        _auto(I, x + 3.4, y + 5.55, "x", "open", rng.choice([blue, yel]), cream, glass, ink, z)
        _auto(I, x + 4.6, y + 1.3, "y", "van", teal, cream, glass, ink, z)
        _palm(I, rng, x + 0.45, y + 5.2, 3.0, (ink, pcoral, green, mix(green, ink, 0.25)), z)
        _worker(I, rng, x + 1.4, y + 2.9, z, 0.85, look)
        tree(x + 5.8, y + 0.5)

    def row(x, y):                                                            # shops side by side, with a yard in front
        a = x
        z = 0.1
        for w in rng.choice([(2.2, 2.0, 2.2), (3.0, 3.4), (2.4, 4.0), (3.6, 2.8)]):
            shop(a, y, w, 3.5, rng.choice([2.3, 3.4, 3.4, 4.4]))
            a += w
        for q in range(3):
            u = x + 1.0 + 2.1 * q
            if rng.random() < 0.5:
                parasol(u, y + 4.7, z, rng.choice([coral, yel, blue]))
            else:
                tree(u, y + 5.0)
            _worker(I, rng, u + 0.7, y + 4.6 + rng.uniform(-0.2, 0.6), z, 0.85, look)
        _palm(I, rng, x + rng.uniform(0.6, 5.6), y + 5.95, 2.15, (ink, pcoral, green, mix(green, ink, 0.25)), z)

    def corner(x, y):
        z = 0.1
        shop(x, y, 3.0, 3.0, rng.choice([3.4, 4.4]))
        shop(x + 3.4, y, 3.0, 2.6, 2.3)
        shop(x, y + 3.4, 2.7, 3.0, 2.3)
        # a small square with a mushroom sculpture or a stage
        def plaza():
            I.face([(x + 3.1, y + 3.2, z + 0.002), (x + BL, y + 3.2, z + 0.002), (x + BL, y + BL, z + 0.002), (x + 3.1, y + BL, z + 0.002)], pcoral, lw=0.7)
            for i in range(6):
                for j in range(6):
                    if (i + j) % 2:
                        a, b = x + 3.1 + 0.55 * i, y + 3.2 + 0.533 * j
                        I.face([(a, b, z + 0.003), (a + 0.55, b, z + 0.003), (a + 0.55, b + 0.533, z + 0.003), (a, b + 0.533, z + 0.003)], cream, False)
        I.add((x + 3.05, y + 3.15, z, x + BL, y + BL, z + 0.004), plaza)
        cx, cy = x + 4.7, y + 4.7

        def shroom():
            I.box(cx - 0.55, cy - 0.55, z + 0.005, 1.1, 1.1, 0.3, teal)
            I.tube((cx, cy, z + 0.3), 0.15, 0.75, "z", cream, r2=0.14)
            from .geoart26 import _lathe
            _lathe(I, cx, cy, z + 1.0, [(0.1, 0.04), (0.56, 0.0), (0.6, 0.1), (0.46, 0.35), (0.2, 0.5), (0.01, 0.54)], coral)
            for a, b, r_ in ((-0.14, 0.29, 0.09), (0.25, 0.21, 0.08), (0.08, -0.08, 0.09), (-0.29, 0.0, 0.07), (0.38, -0.07, 0.065)):
                u, v = I.p(cx + a, cy + b, z + 1.36 - 0.6 * (a * a + b * b))
                k.put(k.ell(u, v, r_ * s * 1.1, r_ * s * 0.8), WHITE)
        I.add((cx - 0.55, cy - 0.55, z + 0.005, cx + 0.55, cy + 0.55, z + 1.8), shroom)
        for u, v in ((3.6, 5.9), (5.9, 3.7), (5.8, 5.9), (3.5, 4.2)):
            _worker(I, rng, x + u, y + v, z, 0.85, look)
        _palm(I, rng, x + 3.35, y + 6.1, 2.4, (ink, pcoral, green, mix(green, ink, 0.25)), z)

    kinds = [pool_yard, diner, corner, fuel, row, row, corner, row]
    first = rng.sample([pool_yard, diner, corner, fuel], 4)                   # the middle blocks are the special ones
    span = 6
    spots = []
    for i in range(-span, span):
        for j in range(-span, span):
            x0, y0 = i * P - ox + RD / 2, j * P - oy + RD / 2
            if seen(x0, y0, x0 + BL, y0 + BL, 4.6):
                c = I.p(x0 + BL / 2, y0 + BL / 2, 0.8)
                spots.append((math.hypot(c[0] - X / 2, c[1] - Y / 2), i, j, x0, y0))
    spots.sort()
    # roads: lines, crossings
    for i in range(-span, span + 1):
        c = i * P - ox
        for along in "xy":
            for q in range(-70, 70):
                a = q * 1.0
                if min(abs(a - ((j_ * P) - (oy if along == "x" else ox))) for j_ in range(-span, span + 1)) < RD / 2 + 0.9:
                    continue
                pt = [(c - 0.045, a), (c + 0.045, a), (c + 0.045, a + 0.55), (c - 0.045, a + 0.55)] if along == "x" else [(a, c_ - 0.0) for c_ in ()]
                if along == "y":
                    c2 = i * P - oy
                    pt = [(a, c2 - 0.045), (a + 0.55, c2 - 0.045), (a + 0.55, c2 + 0.045), (a, c2 + 0.045)]
                if seen(pt[0][0], pt[0][1], pt[2][0], pt[2][1], 0):
                    I.face([(u, v, 0) for u, v in pt], yel, False)
    for i in range(-span, span + 1):
        for j in range(-span, span + 1):
            cx, cy = i * P - ox, j * P - oy
            if not seen(cx - 3, cy - 3, cx + 3, cy + 3, 0):
                continue
            for q in range(7):
                a = -RD / 2 + 0.22 + 0.39 * q
                for sg in (-1, 1):
                    b0, b1 = sorted((sg * (RD / 2 + 0.12), sg * (RD / 2 + 0.85)))
                    I.face([(cx + a, cy + b0, 0), (cx + a + 0.2, cy + b0, 0), (cx + a + 0.2, cy + b1, 0), (cx + a, cy + b1, 0)], cream, False)
                    I.face([(cx + b0, cy + a, 0), (cx + b1, cy + a, 0), (cx + b1, cy + a + 0.2, 0), (cx + b0, cy + a + 0.2, 0)], cream, False)
    cars = [coral, blue, yel, cream, teal, pcoral]
    for n_, (_d, i, j, x0, y0) in enumerate(spots):
        def ground(x0=x0, y0=y0):
            I.box(x0 - 0.45, y0 - 0.45, 0, BL + 0.9, BL + 0.9, 0.1, walk)
            for q in range(1, 8):
                a = -0.45 + (BL + 0.9) * q / 8
                I.line([(x0 + a, y0 - 0.45, 0.1), (x0 + a, y0 + BL + 0.45, 0.1)], 0.5, mix(walk, ink, 0.18))
                I.line([(x0 - 0.45, y0 + a, 0.1), (x0 + BL + 0.45, y0 + a, 0.1)], 0.5, mix(walk, ink, 0.18))
        I.add((x0 - 0.45, y0 - 0.45, 0, x0 + BL + 0.45, y0 + BL + 0.45, 0.1), ground)
        if n_ < 4:
            first[n_](x0, y0)
        else:
            kinds[(i * 3 + j * 5) % 8](x0, y0) if n_ % 2 else row(x0, y0)
        lamp(x0 - 0.25, y0 + BL * 0.5, -1 * I.way)
        lamp(x0 + BL + 0.2, y0 + BL * 0.55, 1 * I.way)
        lamp(x0 + BL * 0.45, y0 + BL + 0.2, -1 * I.way)
        for q in range(2):
            _worker(I, rng, x0 + rng.uniform(0.4, 6.0), y0 + BL + 0.2, 0.1, 0.85, look)
            _worker(I, rng, x0 + BL + 0.2, y0 + rng.uniform(0.4, 6.0), 0.1, 0.85, look)
        # traffic on the roads next to this block
        ty = lambda: rng.choice(["open", "car", "car", "pickup", "van"])
        if rng.random() < 0.8:
            _auto(I, x0 + rng.uniform(1.6, 4.8), y0 + BL + 0.82 + 0.0, "x", ty(), rng.choice(cars), cream, glass, ink)
        if rng.random() < 0.6:
            _auto(I, x0 + rng.uniform(1.6, 4.8), y0 + BL + 2.2, "x", ty(), rng.choice(cars), cream, glass, ink)
        if rng.random() < 0.8:
            _auto(I, x0 + BL + 0.82, y0 + rng.uniform(1.6, 4.8), "y", ty(), rng.choice(cars), cream, glass, ink)
        if rng.random() < 0.6:
            _auto(I, x0 + BL + 2.2, y0 + rng.uniform(1.6, 4.8), "y", ty(), rng.choice(cars), cream, glass, ink)
    I.flush()
    seal(doc, W, H)
    title = "Sunny Boulevard With Diner, Motel Pool, Palm Trees And Vintage Cars, Isometric City Street In Coral And Teal"
    return doc, _out("sunset_strip", "Retro Palm Boulevard", title, ["Isometric Boulevard Scene", "Palm Tree City Street", "Retro Diner And Motel"], "A sunny street corner seen from above with shops, palm trees, a pool, small people and old cars, in only a few colors.",
                     ["isometric", "city", "street", "palm trees", "diner", "motel", "pool", "retro", "california style", "cars", "shops", "summer", "travel"], [coral, teal, dteal, yel], walk)


# ---------------------------------------------------------------- numbers from a folded band
#         sky, clouds, outside, inside, edge, hills, second pair
BAND = [("#8FC1EE", "#FFFFFF", "#F0603A", "#1F3F9E", "#FFFFFF", "#3E8E7E", ("#F7B7C4", "#F9E3D2")), ("#FFD9C2", "#FFFFFF", "#2F6FD0", "#17235C", "#FFFFFF", "#E8806A", ("#7CC4B4", "#CDEBDD")), ("#1E2A5A", "#5566A8", "#FFC23A", "#E8562E", "#FFF3DC", "#3B4C93", ("#9C7BE0", "#E3D2FF")),
        ("#BFE6DC", "#FFFFFF", "#E8436E", "#7A1450", "#FFFFFF", "#4FA08C", ("#FFC96B", "#FFEFC9")), ("#F6C1D1", "#FFFFFF", "#1E9A8A", "#0F4A52", "#FFFFFF", "#D9698F", ("#6FA8E8", "#D3E6FB"))]


def ribbon_numbers(rng, W, H, pal=None):
    sky, cloud, outer, inner, edge, hill, (far, far2) = _colors(rng, BAND)
    ink = mix(inner, "#0C0A1E", 0.6)
    doc, k, X, Y, m = _start(W, H, sky, ink)
    lw = 0.0022
    # quiet bands and hills behind
    for q in range(3):
        y0 = Y * (0.12 + 0.34 * q) + rng.uniform(-0.03, 0.03)
        k.put(k.poly([(-0.1, y0), (X + 0.1, y0 - 0.2 * X), (X + 0.1, y0 - 0.2 * X + 0.13), (-0.1, y0 + 0.13)]), mix(sky, (far, far2, far)[q], 0.4))

    def trees(base, c, h, step):
        T = []
        x = -0.05
        while x < X + 0.05:
            hh = h * rng.uniform(0.6, 1.15)
            for q in range(3):
                w_ = hh * (0.2 + 0.09 * q)
                T += k.poly([(x - w_, base - hh * 0.62 + hh * 0.26 * (q + 0.2)), (x, base - hh + hh * 0.22 * q), (x + w_, base - hh * 0.62 + hh * 0.26 * (q + 0.2))])
            x += step * rng.uniform(0.7, 1.3)
        k.put(_merge(T + k.poly([(-0.1, base - h * 0.42), (X + 0.1, base - h * 0.42), (X + 0.1, Y + 0.1), (-0.1, Y + 0.1)])), c)
    trees(Y * 0.94, mix(hill, sky, 0.5), 0.2, 0.05)
    trees(Y * 1.04, hill, 0.19, 0.06)

    def puff(x, y, r):
        B = _merge(k.ell(x, y, r, r * 0.42) + k.ell(x - r * 0.4, y - r * 0.18, r * 0.42, r * 0.36) + k.ell(x + r * 0.15, y - r * 0.34, r * 0.5, r * 0.44) + k.ell(x + r * 0.62, y - r * 0.08, r * 0.38, r * 0.3))
        B = _clip(B, k.poly([(x - 2 * r, y - 2 * r), (x + 2 * r, y - 2 * r), (x + 2 * r, y + r * 0.2), (x - 2 * r, y + r * 0.2)]), AND)
        k.put(B, cloud)
    for _ in range(int(5 * X) + 2):
        puff(rng.uniform(0, X), rng.uniform(0.05, Y * 0.72), rng.uniform(0.03, 0.06))
    # the figure: one or two digits, or a short word
    word = rng.choice(["".join(rng.choice("0235678923580") for _ in range(2)), "".join(rng.choice("0235678923580") for _ in range(2)), rng.choice(["3", "8", "5", "2", "6", "9"]), rng.choice(["UP", "GO", "YES", "BOOM", "HEY"])])
    if word[0] == "0" and len(word) == 2:
        word = word[::-1] if word[1] != "0" else "80"
    tall = Y > 1.25 * X and len(word) > 1                                     # one above the other
    L, x, wide = [], 0.0, 0.0
    for n_, ch in enumerate(word):
        g = ALL[ch]
        g0 = min(a for z in g for a, _ in z)
        g = [[(a - g0, b) for a, b in z] for z in g]
        w_ = max(a for z in g for a, _ in z)
        if tall:
            L.append(([[(a - w_ / 2, b + 1.32 * n_) for a, b in z] for z in g], 0.0))
            wide = max(wide, w_)
        else:
            L.append((g, x))
        x += max(0.2, w_) + 0.42
    x -= 0.42
    high = 1.0
    if tall:
        x, high = wide, 1.32 * len(word) - 0.32
        L = [(g, wide / 2) for g, _ in L]
    side, up = rng.choice([1, -1]), -1
    D = (side * 0.34, up * 0.2)                                               # the band runs back this far
    s = min(X * 0.8 / (x + abs(D[0])), Y * 0.76 / (high + abs(D[1])))
    ox, oy = X / 2 - (x + D[0]) * s / 2, Y / 2 - (high + D[1]) * s / 2 + 0.01
    N = 26
    strips = []
    for g, gx in L:
        for q in g:
            P = _fine([(ox + (a + gx) * s, oy + b * s) for a, b in q], 6)
            strips.append(P)
    dx, dy = D[0] * s, D[1] * s
    up_ = lambda P: [z if pc.Orientation(z) else z[::-1] for z in P or [] if abs(pc.Area(z)) > 1]
    segs = []
    for si_, P in enumerate(strips):
        for a, b in zip(P, P[1:]):
            if math.dist(a, b) < 1e-7:
                continue
            f = ((b[0] - a[0]) * dy - (b[1] - a[1]) * dx) > 0
            segs.append((a, b, f, si_))
    # nearest slices first; a slice further back shows only where nothing nearer covers it
    show = {True: [], False: []}
    over = []
    for q in range(N):
        t0, t1 = q / N, (q + 1) / N
        parts = {True: [], False: []}
        for a, b, f, _i in segs:
            parts[f] += up_(k.poly([(a[0] + dx * t0, a[1] + dy * t0), (b[0] + dx * t0, b[1] + dy * t0), (b[0] + dx * t1, b[1] + dy * t1), (a[0] + dx * t1, a[1] + dy * t1)]))
        new = []
        for f in (True, False):
            if not parts[f]:
                continue
            P = _merge(parts[f])
            Q = _clip(P, over, SUB) if over else P
            show[f] += Q or []
            new += P
        over = _merge(over + new)
    whole = over
    k.put([[(int(u + 0.03 * k.U * SC), int(v + 0.045 * k.U * SC)) for u, v in r] for r in whole], mix(sky, ink, 0.16))
    k.put(_off(whole, lw * k.U, pc.JT_ROUND), ink)
    A, B = _off(_merge(show[True]), 0.0007 * k.U, pc.JT_ROUND), _off(_merge(show[False]), 0.0007 * k.U, pc.JT_ROUND)
    A = _clip(_off(_off(A, -0.0018 * k.U, pc.JT_MITER), 0.0018 * k.U, pc.JT_MITER), whole, AND)                # crumbs where two sides meet go to the other one
    B = _clip(whole, A, SUB)
    k.put(A, outer)
    k.put(B, inner)
    k.put(_clip(_off(A, lw * 0.5 * k.U, pc.JT_ROUND), _off(B, lw * 0.5 * k.U, pc.JT_ROUND), AND), ink)
    # a line pattern on the inside
    pat = rng.choice(["net", "lines", "none"])
    if pat != "none":
        T = []
        for q in range(-60, 90):
            T += pen(k, [(q * 0.045 - 0.6, -0.1), (q * 0.045 + 0.6 * Y - 0.6 + 0.12, Y + 0.1)], 0.0024)
            if pat == "net":
                T += pen(k, [(q * 0.045 - 0.6 + 0.6 * Y + 0.12, -0.1), (q * 0.045 - 0.6, Y + 0.1)], 0.0024)
        k.put(_clip(_merge(T), B, AND), mix(inner, WHITE, 0.24))
    for P in strips:                                                          # the bright front edge
        lp = math.dist(P[0], P[-1]) < 1e-6
        E = pen(k, P[:-1] if lp else P, 0.0125, lp)
        E = [z for z in E if pc.Orientation(z) or abs(pc.Area(z)) > (0.02 * k.U * SC) ** 2]
        k.put(_off(E, lw * 0.8 * k.U, pc.JT_ROUND), ink)
        k.put(E, edge)
    # where can one stand: parts of the band that face up and lie open
    spots = []
    for a, b, f, i in segs:
        if abs(b[1] - a[1]) < 0.45 * abs(b[0] - a[0]):
            for t in (0.3, 0.62):
                p = ((a[0] + b[0]) / 2 + dx * t, (a[1] + b[1]) / 2 + dy * t)
                spot = k.ell(p[0], p[1], 0.008)
                body = k.poly([(p[0] - 0.012, p[1] - 0.075), (p[0] + 0.012, p[1] - 0.075), (p[0] + 0.012, p[1] - 0.014), (p[0] - 0.012, p[1] - 0.014)])
                hit = _clip(spot, (A if f else B), AND)
                if hit and sum(abs(pc.Area(z)) for z in hit) > 0.8 * abs(pc.Area(spot[0])):
                    spots.append((p, not _clip(body, whole, AND)))
    ladders = 0

    def ladder(x0, y0, x1, y1, w=0.03):
        n = max(3, int(math.dist((x0, y0), (x1, y1)) / 0.021))
        for c, z in ((ink, 0.0066), (edge, 0.0034)):
            for q in (-w / 2, w / 2):
                k.put(pen(k, [(x0 + q, y0), (x1 + q, y1 - 0.012)], z), c)
            for j in range(1, n):
                t = j / n
                k.put(pen(k, [(x0 + (x1 - x0) * t - w / 2, y0 + (y1 - y0) * t), (x0 + (x1 - x0) * t + w / 2, y0 + (y1 - y0) * t)], z), c)
    CO = ["#FFFFFF", far, "#FFD34E", outer if outer != "#FFFFFF" else inner, far2, "#1C1C2E"]
    hair = ["#1C1420", "#5A2E1A", "#C98A3A", "#1C1420"]

    def person(x, y, pose, h=0.074):
        w = rng.choice([1, -1])
        q = lambda *pts: [(x + w * a * h, y - b * h) for a, b in pts]
        skin, top, leg = rng.choice(SKINS), rng.choice(CO), rng.choice(["#1C1C2E", inner, "#FFFFFF", far])
        ps = {"stand": (([(-0.07, 0.48), (-0.08, 0.02)], [(0.07, 0.48), (0.08, 0.02)]), [(-0.13, 0.76), (-0.2, 0.5)], [(0.13, 0.76), (0.2, 0.5)]),
              "wave": (([(-0.07, 0.48), (-0.1, 0.02)], [(0.07, 0.48), (0.1, 0.02)]), [(-0.13, 0.76), (-0.2, 0.52)], [(0.13, 0.76), (0.28, 1.04)]),
              "walk": (([(-0.05, 0.48), (-0.17, 0.02)], [(0.05, 0.48), (0.18, 0.02)]), [(-0.12, 0.76), (-0.24, 0.54)], [(0.12, 0.76), (0.24, 0.56)]),
              "climb": (([(-0.07, 0.48), (-0.12, 0.24), (-0.1, 0.02)], [(0.07, 0.48), (0.14, 0.36), (0.1, 0.2)]), [(-0.13, 0.76), (-0.15, 1.02)], [(0.13, 0.76), (0.15, 0.94)]),
              "look": (([(-0.07, 0.48), (-0.08, 0.02)], [(0.07, 0.48), (0.08, 0.02)]), [(-0.13, 0.76), (-0.22, 0.6), (-0.1, 0.52)], [(0.13, 0.76), (0.26, 0.9), (0.12, 0.98)])}[pose]
        legs = _merge([r for l in ps[0] for r in pen(k, q(*l), 0.115 * h)])
        shoes = _merge([r for l in ps[0] for r in k.ell(*q((l[-1][0] + 0.04, l[-1][1] - 0.0))[0], 0.085 * h, 0.045 * h)])
        body = k.poly(smooth(q((-0.12, 0.44), (0.12, 0.44), (0.16, 0.78), (0.0, 0.84), (-0.16, 0.78)), True, 8))
        arms = _merge([r for l in ps[1:] for r in pen(k, q(*l), 0.075 * h)])
        head = k.ell(*q((0, 0.96))[0], 0.105 * h)
        hr = _merge(k.ell(*q((-0.03, 1.01))[0], 0.115 * h) + (k.ell(*q((-0.12, 0.9))[0], 0.07 * h, 0.12 * h) if rng.random() < 0.5 else []))
        hr = _clip(hr, k.ell(*q((0.07, 0.93))[0], 0.09 * h), SUB)
        for S, c in ((legs, leg), (shoes, "#1C1C2E"), (body, top), (arms, skin), (head, skin), (hr, rng.choice(hair))):
            k.put(_off(S, 0.0011 * k.U, pc.JT_ROUND), ink)
            k.put(S, c)
    rng.shuffle(spots)
    used = []
    free = lambda p, d: all(math.dist(p, u) > d for u in used)
    # ladders from one level up to the next
    lv = sorted(spots, key=lambda z: z[0][1])
    for a, _o in lv:
        for b, _o2 in lv:
            if ladders < 4 and 0.12 < b[1] - a[1] < 0.42 and abs(a[0] - b[0]) < 0.05 and free(a, 0.16) and free(b, 0.12):
                ladder(b[0], b[1], a[0], a[1])
                if rng.random() < 0.8:
                    t = rng.uniform(0.3, 0.6)
                    person(b[0] + (a[0] - b[0]) * t, b[1] + (a[1] - b[1]) * t, "climb")
                used += [a, b, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)]
                ladders += 1
                break
    n = 0
    for p, open_ in spots:
        if n < 9 and free(p, 0.1):
            person(p[0], p[1], rng.choice(["stand", "wave", "walk", "look"]))
            used.append(p)
            n += 1
    for _ in range(int(3 * X) + 2):                                          # a few clouds in front, balls in the air
        puff(rng.uniform(0, X), rng.uniform(0.15, Y * 0.95), rng.uniform(0.025, 0.045))
    for _ in range(int(9 * X)):
        B_ = k.ell(rng.uniform(0.03, X - 0.03), rng.uniform(0.03, Y * 0.85), 0.0085)
        k.put(_off(B_, 0.0012 * k.U, pc.JT_ROUND), ink)
        k.put(B_, rng.choice(["#FFE04E", far, edge]))
    seal(doc, W, H)
    title = "Giant %s Made Of A Folded Ribbon With Tiny People Climbing Ladders In The Clouds, Surreal Anniversary Illustration" % (("Number " + word) if word[0].isdigit() and word.isdigit() else "Word " + word.title())
    return doc, _out("ribbon_numbers", "Ribbon %s With Climbers" % word.title(), title, ["Ribbon Number Illustration", "Tiny People On Giant Number", "Anniversary Number Art"], "A wide band folds into giant figures; small people climb ladders and stand on it among clouds.",
                     ["number", "ribbon", "typography", "anniversary", "ladder", "tiny people", "clouds", "surreal", "3d lettering", "birthday", "success", "growth", "teamwork"], [outer, inner, sky, hill], sky)


STYLES = {"ribbon_numbers": "Giant ribbon numbers with climbers", "sunset_strip": "Palm boulevard with diner, motel and cars (isometric)", "toy_blocks": "Toys from plain solids, Bauhaus colors (isometric)"}
GENERATORS = {k: globals()[k] for k in STYLES}
