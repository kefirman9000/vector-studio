"""Isometric places to meet (own designs):
  bowling_alley - lanes, pins, ball racks and score screens
  record_store  - bins full of records, covers on the walls
  retro_diner   - counter, stools, booths and a jukebox"""
import math
from types import SimpleNamespace

import pyclipper as pc

from .core import luminance, mix
from .geoart import _out
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart19 import C30, SKINS, Iso, _worker
from .geoart20 import _merge, _star
from .geoart21 import _start
from .geoart5 import _off
from .retro3d import seal

#        page, walls (2), floor, line, lights (5), wood
HALLS = [("#1A1040", "#5A2A9A", "#47207E", "#2A1860", "#0C0624", ["#FF4FA8", "#3FE0E8", "#FFD23F", "#8CF06A", "#FF8A3A"], "#E8A860"), ("#F7D9C4", "#F2845C", "#DE6E4A", "#F9EBDD", "#33140E", ["#E8306A", "#2FA8B8", "#FFC93C", "#7A4FD0", "#F2743A"], "#C8783E"), ("#0B2C3E", "#1C6E8A", "#155A74", "#103F55", "#041620", ["#FF7A9A", "#FFD95A", "#5CE8D0", "#B48AF8", "#FF9F4A"], "#E0A868"),
         ("#BFE6DF", "#4FB3A5", "#3C9C90", "#F4F7EA", "#10302E", ["#F2545B", "#FFD166", "#2F7FC1", "#F9A03F", "#FFFFFF"], "#C98A4E"), ("#F9C74F", "#E8505B", "#CF3F4C", "#FFF3D6", "#2C1018", ["#1F8A9E", "#FFFFFF", "#F9844A", "#3F4FA0", "#7AC74F"], "#B8703A"), ("#F6C2D6", "#D85A9A", "#C24786", "#FBE6EE", "#34102C", ["#FF5A8A", "#3FB8D8", "#FFD84A", "#8A5AE0", "#4FCF9A"], "#E8B080")]


def _hall(rng, W, H, w, d, h):
    """A room cut open: page, floor and two walls -> everything needed to furnish it."""
    from .geoart28 import _sign, _wide
    bg, w1, w2, fl, ink, lit, wood = _colors(rng, HALLS)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    s = min(X * 0.96 / ((w + d) * C30), Y * 0.95 / ((w + d) / 2 + h + 0.3))
    I = Iso(k, X / 2, Y / 2 - ((w + d) / 2 + 0.3 - h) * s / 2, s, ink, 0.0016)
    I.way = rng.choice([1, -1])
    I.cx = X / 2 - I.way * (w - d) * C30 * s / 2
    I.floor = fl
    F, t = I.face, 0.18
    I.box(0, 0, -0.25, w, d, 0.25, mix(fl, ink, 0.2), top=fl)
    F([(-t, -t, h), (w, -t, h), (w, 0, h), (0, 0, h), (0, d, h), (-t, d, h)], mix(w1, WHITE, 0.35))
    F([(w, -t, -0.25), (w, 0, -0.25), (w, 0, h), (w, -t, h)], mix(w2, ink, 0.2))
    F([(-t, d, -0.25), (0, d, -0.25), (0, d, h), (-t, d, h)], mix(w1, ink, 0.12))
    F([(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)], w1)
    F([(0, 0, 0), (0, d, 0), (0, d, h), (0, 0, h)], w2)
    on_y, on_x = (lambda u, z, e=0.01: (u, e, z)), (lambda u, z, e=0.01: (e, u, z))
    look = (lit, ink if luminance(ink) > 0.03 else mix(ink, w1, 0.3), None, SKINS)

    def stripes(z, cs, th=0.12):
        for i, c in enumerate(cs):
            for on, L in ((on_y, w), (on_x, d)):
                F([on(0, z + th * i), on(L, z + th * i), on(L, z + th * i + th), on(0, z + th * i + th)], c if on is on_y else mix(c, ink, 0.12), False)

    def sign(word, on, a, z, most, big, c, c2):
        hh = min(big, most / _wide(word.replace(" ", "") + ("I" if " " in word else ""), 1.0))
        b = _wide(word.replace(" ", "") + ("I" if " " in word else ""), hh) / 2 + 0.28
        pt = on_y if on == "y" else on_x
        Z = [pt(a + p, z + hh / 2 + q, 0.02) for p, q in [(x_ * (b - 0.2) + 0.2 * math.cos(t_), y_ * (hh / 2 + 0.05) + 0.2 * math.sin(t_)) for x_, y_, t0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for t_ in (t0 + math.pi / 2 * i / 8 for i in range(9))]]
        F(Z, mix(ink, w1, 0.15), lw=1.2)
        I.line([*Z, Z[0]], 2.8, c2)
        for e, col in ((0.03, mix(c, ink, 0.45)), (0.045, c)):
            _sign(I, word, on, e, a + (0.03 if e < 0.04 else 0), z - (0.03 if e < 0.04 else 0), hh, col)

    def checks(c, g=0.8, x0=0, y0=0, x1=None, y1=None):
        x1, y1 = x1 or w, y1 or d
        for i in range(int(math.ceil((x1 - x0) / g))):
            for j in range(int(math.ceil((y1 - y0) / g))):
                if (i + j) % 2:
                    a, b = x0 + i * g, y0 + j * g
                    F([(a, b, 0.001), (min(x1, a + g), b, 0.001), (min(x1, a + g), min(y1, b + g), 0.001), (a, min(y1, b + g), 0.001)], c, False)
    who = lambda x, y, pose=None, z=0, coat=None: _worker(I, rng, x, y, z, 1.2, look if coat is None else ([coat], *look[1:]), pose)
    solid = lambda x, y, z, a, b, c, col, top=None: I.add((x, y, z, x + a, y + b, z + c), lambda: I.box(x, y, z, a, b, c, col, top=top))
    return SimpleNamespace(bg=bg, w1=w1, w2=w2, fl=fl, ink=ink, lit=lit, wood=wood, doc=doc, k=k, X=X, Y=Y, m=m, s=s, I=I, F=F, on_y=on_y, on_x=on_x, stripes=stripes, sign=sign, checks=checks, who=who, solid=solid, dark=luminance(fl) < 0.2)


def _thing(J, k, what, ink, c2, c3, lit):
    """One big object in the middle of a small plate."""
    dot = lambda x, y, z, r, c: [k.put(k.ell(*J.p(x, y, z), r * J.s + 0.0011), ink), k.put(k.ell(*J.p(x, y, z), r * J.s), c)]
    if what == "pin":
        for x, y in ((-0.35, -0.3), (0.35, -0.35)):
            u, v = J.p(x, y, 0)
            Pf = smooth([(0.1, 0.0), (0.19, 0.3), (0.21, 0.55), (0.11, 0.95), (0.09, 1.1), (0.14, 1.3), (0.09, 1.5), (0.0, 1.54)], False, 8)
            A = k.poly([(u + a * J.s * 1.15, v - b * J.s) for a, b in Pf] + [(u - a * J.s * 1.15, v - b * J.s) for a, b in reversed(Pf)])
            k.put(_off(A, 0.0012 * k.U, pc.JT_ROUND), ink)
            k.put(A, WHITE)
            for z in (1.02, 1.12):
                k.put(k.poly([(u - 0.115 * J.s, v - z * J.s), (u + 0.115 * J.s, v - z * J.s), (u + 0.115 * J.s, v - (z + 0.05) * J.s), (u - 0.115 * J.s, v - (z + 0.05) * J.s)]), "#E8304E")
        dot(0.1, 0.45, 0.42, 0.42, c2)
        a, b = J.p(0.1, 0.45, 0.42)
        k.put(k.ell(a - 0.16 * J.s, b - 0.18 * J.s, 0.1 * J.s, 0.07 * J.s), mix(c2, WHITE, 0.6))
        for p, q in ((0.1, -0.12), (0.2, -0.05), (0.09, 0.02)):
            k.put(k.ell(a + p * J.s, b + q * J.s, 0.042 * J.s), ink)
    elif what == "trophy":
        J.box(-0.42, -0.42, 0, 0.84, 0.84, 0.35, mix(ink, c2, 0.3))
        J.tube((0, 0, 0.35), 0.24, 0.1, "z", "#F2B62E")
        J.tube((0, 0, 0.45), 0.07, 0.35, "z", "#F2B62E")
        for z in (-1, 1):
            a, b = J.p(0, 0, 1.2)
            P = [(a + z * (0.34 + 0.2 * math.sin(math.pi * i / 16)) * J.s, b + (-0.2 + 0.36 * i / 16) * J.s) for i in range(17)]
            k.put(pen(k, P, 0.1 * J.s + 0.0024), ink)
            k.put(pen(k, P, 0.1 * J.s), "#F2B62E")
        J.tube((0, 0, 0.8), 0.14, 0.7, "z", "#FFC93C", r2=0.42)
        a, b = J.p(0, 0, 1.17)
        k.put(k.poly(_star(a, b, 0.17 * J.s, 5, 0.5)), WHITE)
    elif what == "burger":
        J.tube((0, 0, 0), 0.62, 0.2, "z", "#E8A04A")
        J.tube((0, 0, 0.2), 0.68, 0.09, "z", "#7AC74F")
        J.tube((0, 0, 0.29), 0.63, 0.2, "z", "#7A3A1E")
        J.face([(0.62, -0.62, 0.5), (0.62, 0.62, 0.5), (-0.62, 0.62, 0.5), (-0.62, -0.62, 0.5)], "#FFC93C")
        J.tube((0, 0, 0.51), 0.6, 0.09, "z", "#E8403A")
        a, b = J.p(0, 0, 0.6)
        r = 0.64 * J.s
        D = k.poly([(a + r * math.cos(math.pi * i / 40), b + 0.5 * r * math.sin(math.pi * i / 40)) for i in range(41)] + [(a - r * math.cos(math.pi * i / 40), b - 0.95 * r * math.sin(math.pi * i / 40) ** 0.8) for i in range(41)])
        k.put(_off(D, 0.0012 * k.U, pc.JT_ROUND), ink)
        k.put(D, "#F2B25C")
        for p, q in ((-0.5, -0.3), (-0.2, -0.62), (0.15, -0.4), (0.5, -0.38), (-0.12, -0.18), (0.32, -0.68), (0.28, -0.08), (-0.62, -0.02)):
            k.put(k.ell(a + p * r, b + q * r, 0.06 * r, 0.04 * r), "#FFF3D0")
    elif what == "fries":
        for i in range(5):
            for j in range(3):
                x, y = -0.3 + 0.15 * i, -0.2 + 0.18 * j
                J.box(x, y, 0.5, 0.1, 0.1, 0.72 + 0.13 * ((i * 3 + j * 2) % 4), "#FFD35A")
        A, B = [(-0.4, 0.3), (0.45, 0.3)], [(0.45, 0.3), (0.45, -0.32)]
        J.face([(*B[0], 0), (*B[1], 0), (0.52, -0.38, 0.85), (0.52, 0.36, 0.85)], mix(c2, ink, 0.25))
        J.face([(*A[0], 0), (*A[1], 0), (0.52, 0.36, 0.85), (0.05, 0.33, 0.7), (-0.47, 0.36, 0.85)], c2)
        J.face([(0.02 + p, 0.335, 0.36 + q) for p, q in _star(0, 0, 0.18, 5, 0.5)], WHITE, lw=0.6)
    elif what == "shake":
        J.tube((0, 0, 0), 0.34, 0.07, "z", WHITE)
        J.tube((0, 0, 0.07), 0.1, 0.2, "z", mix(WHITE, c2, 0.3))
        J.tube((0, 0, 0.27), 0.22, 0.85, "z", mix(c2, WHITE, 0.45), r2=0.42)
        for x, y, z, r in ((-0.18, 0.05, 1.2, 0.24), (0.2, 0.05, 1.2, 0.24), (0, 0.1, 1.2, 0.26), (0, 0, 1.42, 0.22)):
            dot(x, y, z, r, WHITE)
        J.line([(0.15, 0, 1.3), (0.35, 0, 2.0)], 5.5)
        J.line([(0.15, 0, 1.3), (0.35, 0, 2.0)], 3.6, c3)
        dot(0, 0, 1.68, 0.12, "#F0304E")
    elif what == "coffee":
        J.tube((0, 0, 0), 0.72, 0.07, "z", WHITE)
        a, b = J.p(0.45, -0.45, 0.42)
        P = [(a + 0.2 * J.s * math.cos(TAU * i / 40), b + 0.2 * J.s * math.sin(TAU * i / 40)) for i in range(40)]
        k.put(pen(k, P, 0.11 * J.s + 0.0024, True), ink)
        k.put(pen(k, P, 0.11 * J.s, True), c2)
        J.tube((0, 0, 0.07), 0.3, 0.62, "z", c2, r2=0.46)
        J.disc((0, 0, 0.695), 0.4, "z", "#5A2E16", lw=0.7)
        for z in (-1, 0, 1):
            a, b = J.p(0, 0, 0.95)
            k.put(pen(k, [(a + z * 0.22 * J.s + 0.06 * J.s * math.sin(i * 0.5), b - 0.6 * J.s * i / 16) for i in range(17)], 0.06 * J.s), mix(WHITE, c3, 0.25))
    elif what == "donut":
        for z, c in ((0.0, "#E8A860"), (0.16, c2)):
            J.tube((0, 0, z), 0.72, 0.16 if z else 0.17, "z", c)
        J.disc((0, 0, 0.322), 0.24, "z", "#C98440")
        for i in range(22):
            a, q = i * 2.4, 0.36 + 0.28 * ((i * 7) % 10) / 10
            J.line([(q * math.cos(a), q * math.sin(a), 0.325), (q * math.cos(a) + 0.09 * math.cos(3 * a), q * math.sin(a) + 0.09 * math.sin(3 * a), 0.325)], 2.4, (WHITE, c3, "#FFD23F")[i % 3])
    elif what == "pie":
        J.tube((0, 0, 0), 0.42, 0.3, "z", WHITE)
        J.tube((0, 0, 0.3), 0.85, 0.06, "z", WHITE)
        J.tube((0, 0, 0.36), 0.7, 0.24, "z", "#E8A860", r2=0.78)
        J.disc((0, 0, 0.602), 0.64, "z", "#D8323E", lw=0.6)
        for q in (-0.4, -0.13, 0.14, 0.41):
            L = math.sqrt(0.66 ** 2 - q * q)
            J.face([(q - 0.055, -L, 0.605), (q + 0.055, -L, 0.605), (q + 0.055, L, 0.605), (q - 0.055, L, 0.605)], "#F2C27A", lw=0.5)
            J.face([(-L, q - 0.055, 0.61), (L, q - 0.055, 0.61), (L, q + 0.055, 0.61), (-L, q + 0.055, 0.61)], "#F2C27A", lw=0.5)
    elif what == "vinyl":
        for i in range(4):
            J.box(-0.75, -0.75, 0.09 * i, 1.5, 1.5, 0.09, lit[(i * 2) % 5])
        for r, z in ((0.62, ink), (0.5, mix(ink, WHITE, 0.22)), (0.47, ink), (0.22, c2), (0.04, ink)):
            J.disc((0, 0, 0.361), r, "z", z, False)
    elif what == "deck":
        J.box(-0.85, -0.7, 0, 1.7, 1.4, 0.3, c2)
        for r, z in ((0.55, ink), (0.42, mix(ink, WHITE, 0.22)), (0.4, ink), (0.18, c3), (0.035, WHITE)):
            J.disc((-0.2, 0, 0.302), r, "z", z, False)
        J.tube((0.6, -0.45, 0.3), 0.11, 0.12, "z", WHITE)
        J.line([(0.6, -0.45, 0.45), (0.55, 0.2, 0.42), (0.12, 0.25, 0.34)], 3.4)
        J.line([(0.6, -0.45, 0.45), (0.55, 0.2, 0.42), (0.12, 0.25, 0.34)], 1.9, WHITE)
        for q in range(2):
            J.tube((0.42 + 0.22 * q, 0.5, 0.3), 0.08, 0.07, "z", lit[q])
    elif what == "phones":                                                    # head phones on a stand
        J.tube((0, 0, 0), 0.4, 0.1, "z", mix(ink, c2, 0.3))
        J.tube((0, 0, 0.1), 0.07, 1.15, "z", WHITE)
        a, b = J.p(0, 0, 0.9)
        P = [(a + 0.5 * J.s * math.cos(math.pi + math.pi * i / 30), b - 0.05 * J.s + 0.56 * J.s * math.sin(math.pi + math.pi * i / 30)) for i in range(31)]
        k.put(pen(k, P, 0.14 * J.s + 0.0024), ink)
        k.put(pen(k, P, 0.14 * J.s), c2)
        for z in (-1, 1):
            for r, c in ((0.0012, ink), (0, c3)):
                k.put(k.box(a + z * 0.5 * J.s - 0.15 * J.s - r, b - 0.12 * J.s - r, a + z * 0.5 * J.s + 0.15 * J.s + r, b + 0.4 * J.s + r, 0.13 * J.s), c)
    elif what == "guitar":
        a, b = J.p(0, 0, 0)
        G = lambda pts, sm=True: k.poly([(a + p * J.s, b - q * J.s) for p, q in (smooth(pts, True, 10) if sm else pts)])
        for A, c in ((G([(-0.07, 0.8), (0.07, 0.8), (0.055, 2.0), (-0.055, 2.0)], False), "#7A4A2A"), (G([(-0.11, 1.95), (0.11, 1.95), (0.15, 2.3), (-0.15, 2.3)], False), c3), (G([(0, 0.02), (0.36, 0.06), (0.46, 0.34), (0.27, 0.62), (0.36, 0.86), (0.2, 1.06), (0, 1.0), (-0.2, 1.06), (-0.36, 0.86), (-0.27, 0.62), (-0.46, 0.34), (-0.36, 0.06)]), c2)):
            k.put(_off(A, 0.0012 * k.U, pc.JT_ROUND), ink)
            k.put(A, c)
        k.put(k.ell(a, b - 0.68 * J.s, 0.14 * J.s), ink)
        k.put(k.poly([(a - 0.17 * J.s, b - 0.3 * J.s), (a + 0.17 * J.s, b - 0.3 * J.s), (a + 0.17 * J.s, b - 0.24 * J.s), (a - 0.17 * J.s, b - 0.24 * J.s)]), ink)
        k.put(k.poly([(a - 0.055 * J.s, b - 1.0 * J.s), (a + 0.055 * J.s, b - 1.0 * J.s), (a + 0.05 * J.s, b - 1.95 * J.s), (a - 0.05 * J.s, b - 1.95 * J.s)]), "#7A4A2A")
        for q in range(3):
            k.put(pen(k, [(a + (q - 1) * 0.03 * J.s, b - 0.28 * J.s), (a + (q - 1) * 0.03 * J.s, b - 2.1 * J.s)], 0.0009), WHITE)
    elif what == "tape":
        J.box(-0.8, -0.1, 0, 1.6, 0.26, 1.05, c2)
        J.face([(-0.66, 0.162, 0.34), (0.66, 0.162, 0.34), (0.66, 0.162, 0.93), (-0.66, 0.162, 0.93)], WHITE, lw=0.6)
        J.face([(-0.42, 0.164, 0.46), (0.42, 0.164, 0.46), (0.42, 0.164, 0.76), (-0.42, 0.164, 0.76)], ink, False)
        for x in (-0.25, 0.25):
            J.disc((x, 0.166, 0.61), 0.11, "y", WHITE, False)
            J.disc((x, 0.168, 0.61), 0.045, "y", ink, False)
    else:                                                                     # a bowling shoe
        Pf = [(-0.7, 0.1), (0.75, 0.1), (0.78, 0.26), (0.62, 0.42), (0.2, 0.52), (-0.02, 0.8), (-0.62, 0.86), (-0.7, 0.5)]
        y0, y1 = -0.26, 0.26
        J.box(-0.73, y0 - 0.03, 0, 1.53, y1 - y0 + 0.06, 0.1, mix(ink, WHITE, 0.2))
        J.face([(0.75, y0, 0.1), (0.75, y1, 0.1), (0.78, y1, 0.26), (0.78, y0, 0.26)], mix(c2, ink, 0.3), lw=0.6)
        for p, q in zip(Pf[2:6], Pf[3:7]):
            J.face([(p[0], y0, p[1]), (p[0], y1, p[1]), (q[0], y1, q[1]), (q[0], y0, q[1])], mix(c2, WHITE, 0.25), lw=0.6)
        J.face([(-0.55, y0 + 0.07, 0.86), (-0.08, y0 + 0.07, 0.81), (-0.08, y1 - 0.07, 0.81), (-0.55, y1 - 0.07, 0.86)], ink, False)
        J.face([(p, y1, q) for p, q in Pf], c2)
        J.face([(-0.7, y1 + 0.002, 0.1), (-0.3, y1 + 0.002, 0.1), (-0.34, y1 + 0.002, 0.84), (-0.62, y1 + 0.002, 0.86), (-0.7, y1 + 0.002, 0.5)], c3, lw=0.6)
        for q in range(4):
            J.line([(-0.05 + 0.09 * q, y1 + 0.004, 0.68 - 0.07 * q), (0.1 + 0.1 * q, y1 + 0.004, 0.52 - 0.05 * q)], 1.6, WHITE)


def _plates(rng, R, things):
    """The four corners of the page: a big thing on a small plate each."""
    X, Y, k = R.X, R.Y, R.k
    q_ = min(0.088, X * 0.075) if Y < 1.3 else 0.13
    at = [(0.125 * X, 0.135), (X - 0.125 * X, 0.135), (0.125 * X, Y - 0.115), (X - 0.125 * X, Y - 0.115)] if Y < 1.3 else [(X * 0.22, Y * 0.13), (X * 0.78, Y * 0.13), (X * 0.22, Y * 0.89), (X * 0.78, Y * 0.89)]
    for (u, v), what, c in zip(at, rng.sample(things, 4), rng.sample(R.lit, 4)):
        J = Iso(k, u, v, q_ * 0.62, R.ink, 0.0018)
        J.floor = c
        J.way = rng.choice([1, -1])
        c2, c3 = rng.sample([z for z in R.lit if z not in (c, WHITE)] + ["#E8505B"], 2)
        J.box(-1, -1, -0.24, 2, 2, 0.24, c)
        J.face([(-0.8, -0.8, 0.001), (0.8, -0.8, 0.001), (0.8, 0.8, 0.001), (-0.8, 0.8, 0.001)], mix(c, WHITE, 0.55) if c != WHITE else mix(c, R.w1, 0.25), lw=0.7)
        _thing(J, k, what, R.ink, c2, c3, R.lit)


def _stool(R, x, y, c):
    I = R.I
    I.add((x - 0.2, y - 0.2, 0, x + 0.2, y + 0.2, 0.58), lambda: (I.tube((x, y, 0), 0.15, 0.04, "z", mix(R.ink, WHITE, 0.55)), I.tube((x, y, 0.04), 0.045, 0.42, "z", mix(R.ink, WHITE, 0.55)), I.tube((x, y, 0.45), 0.2, 0.12, "z", c)))


def _table(R, x, y, r, c, busy=True):
    I = R.I

    def f():
        I.tube((x, y, 0), 0.07, 0.5, "z", mix(R.ink, WHITE, 0.55))
        I.tube((x, y, 0.5), r, 0.07, "z", c)
        if busy:
            I.tube((x - 0.12, y - 0.1, 0.57), 0.07, 0.2, "z", R.lit[0])
            I.tube((x + 0.15, y + 0.12, 0.57), 0.07, 0.2, "z", R.lit[1])
    I.add((x - r, y - r, 0, x + r, y + r, 0.78), f)


def bowling_alley(rng, W, H, pal=None):
    w, d, h = 10.8, 10.4, 4.2
    R = _hall(rng, W, H, w, d, h)
    I, F, k, ink, lit, wood, s = R.I, R.F, R.k, R.ink, R.lit, R.wood, R.s
    n1, n2, n3, n4, n5 = lit
    R.stripes(2.42, (n1, n3, n2), 0.1)
    word = rng.choice(["BOWL", "STRIKE", "LANES", "BOWLING"])
    R.sign(word, "y", w * 0.6, 2.95, 4.6, 0.9, n1, n2)
    R.sign(rng.choice(["SHOES", "SNACKS", "LEAGUE"]), "x", d * 0.42, 2.95, 3.4, 0.62, n3, n1)
    for q in range(3):                                                        # pins on the side wall
        c = 7.0 + 0.85 * q
        Pf = smooth([(0.08, 0.0), (0.17, 0.3), (0.18, 0.5), (0.09, 0.85), (0.08, 0.95), (0.12, 1.1), (0.07, 1.25), (0.0, 1.28)], False, 6)
        F([R.on_x(c + a, 2.8 + b + (0.12 if q == 1 else 0), 0.02) for a, b in Pf] + [R.on_x(c - a, 2.8 + b + (0.12 if q == 1 else 0), 0.02) for a, b in reversed(Pf)], WHITE)
        F([R.on_x(c + a, 2.8 + b + (0.12 if q == 1 else 0), 0.021) for a, b in ((-0.085, 0.87), (0.085, 0.87), (0.085, 0.96), (-0.085, 0.96))], n1, False)
    # carpet with confetti where people walk
    for i in range(70):
        x, y, a, c = rng.uniform(0.3, w - 0.3), rng.uniform(0.3, d - 0.3), rng.uniform(0, 6), rng.choice(lit)
        if x > 3.0 and y < 7.9:
            continue
        Z = [[(0.15 * math.cos(TAU * z / 3), 0.15 * math.sin(TAU * z / 3)) for z in range(3)], [(0.09 * math.cos(TAU * z / 16), 0.09 * math.sin(TAU * z / 16)) for z in range(16)], [(-0.2, -0.03), (0.2, -0.03), (0.2, 0.03), (-0.2, 0.03)]][i % 3]
        F([(x + p * math.cos(a) - q * math.sin(a), y + p * math.sin(a) + q * math.cos(a), 0.001) for p, q in Z], mix(c, R.fl, 0.4), False)
    # ------------------------------------------------ the lanes run towards the back wall
    x0, n, g = 3.2, 5, 1.46
    boards = mix(wood, WHITE, 0.35)
    F([(x0, 0.75, 0.002), (x0 + n * g, 0.75, 0.002), (x0 + n * g, 7.8, 0.002), (x0, 7.8, 0.002)], boards)
    F([(x0, 6.3, 0.003), (x0 + n * g, 6.3, 0.003), (x0 + n * g, 7.8, 0.003), (x0, 7.8, 0.003)], mix(wood, WHITE, 0.12), lw=0.7)
    for i in range(n):
        a = x0 + i * g
        L0, L1 = a + 0.22, a + g - 0.22
        F([(a + 0.02, 0.75, 0.004), (a + 0.2, 0.75, 0.004), (a + 0.2, 6.3, 0.004), (a + 0.02, 6.3, 0.004)], mix(ink, R.w1, 0.35), lw=0.6)          # gutters
        F([(a + g - 0.2, 0.75, 0.004), (a + g - 0.02, 0.75, 0.004), (a + g - 0.02, 6.3, 0.004), (a + g - 0.2, 6.3, 0.004)], mix(ink, R.w1, 0.35), lw=0.6)
        c = lit[i % 5]
        F([(L0, 0.75, 0.005), (L1, 0.75, 0.005), (L1, 6.3, 0.005), (L0, 6.3, 0.005)], mix(c, WHITE, 0.55) if R.dark else mix(boards, WHITE, 0.3), lw=0.6)
        for q in range(1, 5):
            I.line([(L0 + (L1 - L0) * q / 5, 0.75, 0.006), (L0 + (L1 - L0) * q / 5, 6.3, 0.006)], 0.45, mix(wood, ink, 0.2))
        for q in range(-2, 3):                                                # arrows
            u, y = (L0 + L1) / 2 + q * 0.17, 4.6 + 0.16 * abs(q)
            F([(u - 0.05, y + 0.12, 0.007), (u + 0.05, y + 0.12, 0.007), (u, y - 0.12, 0.007)], c if not R.dark else ink, False)
        F([(L0, 6.22, 0.008), (L1, 6.22, 0.008), (L1, 6.32, 0.008), (L0, 6.32, 0.008)], ink, False)
    # the machine above the pins, with pictures
    pics = ["ball", "star", "bolt", "sun", "crown"]
    rng.shuffle(pics)

    def front():
        I.box(x0, 0.06, 1.02, n * g, 0.7, 1.12, mix(ink, R.w1, 0.3))
        for i in range(n):
            a, c = x0 + i * g + g / 2, lit[(i + 2) % 5]
            F([(a - g / 2 + 0.07, 0.763, 1.08), (a + g / 2 - 0.07, 0.763, 1.08), (a + g / 2 - 0.07, 0.763, 2.08), (a - g / 2 + 0.07, 0.763, 2.08)], c if c != WHITE else mix(R.w1, WHITE, 0.4), lw=0.7)
            pt = lambda P, col, e=0.766: F([(a + p, e, 1.58 + q) for p, q in P], col, lw=0.6)
            kd = pics[i]
            cc = WHITE if luminance(c) < 0.7 and c != WHITE else ink
            if kd == "ball":
                pt([(0.36 * math.cos(TAU * j / 40), 0.36 * math.sin(TAU * j / 40)) for j in range(40)], ink)
                for p, q in ((0.08, 0.14), (0.18, 0.05), (0.05, 0.0)):
                    pt([(p + 0.045 * math.cos(TAU * j / 14), q + 0.045 * math.sin(TAU * j / 14)) for j in range(14)], WHITE, 0.768)
            elif kd == "star":
                pt([(p, -q) for p, q in _star(0, 0, 0.42, 5, 0.5)], cc)
            elif kd == "bolt":
                pt([(0.1, 0.44), (-0.26, -0.06), (-0.03, -0.06), (-0.12, -0.44), (0.27, 0.1), (0.04, 0.1), (0.22, 0.44)], cc)
            elif kd == "sun":
                pt([((0.42 if j % 2 else 0.27) * math.cos(TAU * j / 24), (0.42 if j % 2 else 0.27) * math.sin(TAU * j / 24)) for j in range(24)], cc)
            else:
                pt([(-0.34, -0.26), (-0.42, 0.24), (-0.18, 0.0), (0, 0.38), (0.18, 0.0), (0.42, 0.24), (0.34, -0.26)], cc)
    I.add((x0, 0.06, 1.02, x0 + n * g, 0.76, 2.14), front)
    I.add((x0, 0.02, 0, x0 + n * g, 0.05, 1.0), lambda: F([(x0, 0.03, 0), (x0 + n * g, 0.03, 0), (x0 + n * g, 0.03, 1.02), (x0, 0.03, 1.02)], ink, False))
    for i in range(n + 1):
        R.solid(x0 + i * g - 0.05 if i else x0, 0.06, 0, 0.1, 0.7, 1.02, mix(ink, R.w1, 0.45))
    for i in range(n):                                                        # the pins
        a = x0 + i * g + g / 2
        hit = rng.random() < 0.25
        for r in range(4):
            for q in range(r + 1):
                if hit and rng.random() < 0.6:
                    continue
                x, y = a + (q - r / 2) * 0.22, 1.42 - 0.17 * r

                def pin(x=x, y=y):
                    u, v = I.p(x, y, 0)
                    Pf = smooth([(0.045, 0.0), (0.08, 0.15), (0.045, 0.33), (0.06, 0.45), (0.0, 0.54)], False, 5)
                    A = k.poly([(u + p * s, v - z * s) for p, z in Pf] + [(u - p * s, v - z * s) for p, z in reversed(Pf)])
                    k.put(_off(A, I.lw * 0.7 * k.U, pc.JT_ROUND), ink)
                    k.put(A, WHITE)
                    k.put(k.poly([(u - 0.045 * s, v - 0.36 * s), (u + 0.045 * s, v - 0.36 * s), (u + 0.045 * s, v - 0.31 * s), (u - 0.045 * s, v - 0.31 * s)]), "#E8304E")
                I.add((x - 0.06, y - 0.06, 0, x + 0.06, y + 0.06, 0.55), pin)
        if rng.random() < 0.65:                                               # a ball on its way
            y = rng.uniform(2.4, 5.6)

            def roll(y=y, a=a + rng.uniform(-0.2, 0.2), c=lit[(i + 1) % 5] if lit[(i + 1) % 5] != WHITE else n1):
                u, v = I.p(a, y, 0.17)
                k.put(k.ell(u, v + 0.12 * s, 0.2 * s, 0.09 * s), mix(boards, ink, 0.35))
                k.put(k.ell(u, v, 0.18 * s + I.lw * 0.7), ink)
                k.put(k.ell(u, v, 0.18 * s), c)
                k.put(k.ell(u - 0.06 * s, v - 0.07 * s, 0.05 * s, 0.035 * s), WHITE)
            I.add((a - 0.4, y - 0.18, 0, a + 0.4, y + 0.18, 0.36), roll)
        R.who(a + rng.uniform(-0.25, 0.25), rng.uniform(6.75, 7.4), rng.choice(["point", "up", "stand", "walk"]))
    for i in (0, 2):                                                          # ball returns between the lanes
        x, y = x0 + (i + 1) * g - 0.26, 7.95

        def back(x=x, y=y):
            I.box(x, y, 0, 0.52, 1.0, 0.36, n4)
            for q in range(3):
                u, v = I.p(x + 0.26, y + 0.2 + 0.3 * q, 0.5)
                c = [z for z in lit if z != WHITE][q]
                k.put(k.ell(u, v, 0.16 * s + I.lw * 0.7), ink)
                k.put(k.ell(u, v, 0.16 * s), c)
                k.put(k.ell(u - 0.05 * s, v - 0.06 * s, 0.045 * s, 0.03 * s), WHITE)
        I.add((x, y, 0, x + 0.52, y + 1.0, 0.68), back)
    for i in range(3):                                                        # benches and score desks
        x = 3.5 + 2.55 * i

        def bench(x=x, c=(n1, n2, n3)[i] if (n1, n2, n3)[i] != WHITE else n5):
            I.box(x, 9.5, 0, 1.5, 0.45, 0.36, c)
            I.box(x, 9.95, 0, 1.5, 0.14, 0.8, mix(c, WHITE, 0.15))
            for q in range(1, 3):
                I.line([(x + 0.5 * q, 10.09, 0.0), (x + 0.5 * q, 10.09, 0.8)], 0.8)
        I.add((x, 9.5, 0, x + 1.5, 10.09, 0.8), bench)
    for x, y in ((5.3, 9.15), (7.7, 8.55), (9.6, 8.6), (3.6, 8.7)):
        R.who(x, y, rng.choice(["stand", "walk", "carry"]))
    # ------------------------------------------------ along the side wall: ball racks, shoe counter, snacks

    def rack(y):
        def f():
            I.box(0.12, y, 0, 0.55, 1.7, 0.1, mix(ink, R.w1, 0.3))
            for r in range(3):
                z = 0.12 + 0.5 * r
                I.box(0.12, y, z + 0.0, 0.5, 1.7, 0.07, wood)
                for q in range(4):
                    u, v = I.p(0.4, y + 0.24 + 0.41 * q, z + 0.26)
                    c = [z_ for z_ in lit if z_ != WHITE][(q + r) % 4]
                    k.put(k.ell(u, v, 0.18 * s + I.lw * 0.7), ink)
                    k.put(k.ell(u, v, 0.18 * s), c)
                    k.put(k.ell(u - 0.06 * s, v - 0.07 * s, 0.05 * s, 0.035 * s), WHITE)
        I.add((0.12, y, 0, 0.67, y + 1.7, 1.65), f)
    rack(0.35)
    R.who(1.5, 1.2, "point")

    def shoes():
        I.box(0.05, 2.7, 0, 0.42, 2.6, 2.0, wood)
        for r in range(4):
            for c in range(5):
                y0, z0 = 2.8 + 0.5 * c, 0.1 + 0.47 * r
                F([(0.473, y0, z0), (0.473, y0 + 0.43, z0), (0.473, y0 + 0.43, z0 + 0.38), (0.473, y0, z0 + 0.38)], mix(ink, wood, 0.25), lw=0.5)
                cc = lit[(r + c * 2) % 5]
                F([(0.476, y0 + a, z0 + b) for a, b in ((0.06, 0.05), (0.37, 0.05), (0.37, 0.12), (0.24, 0.17), (0.2, 0.26), (0.06, 0.26))], cc, lw=0.5)
    I.add((0.05, 2.7, 0, 0.48, 5.3, 2.0), shoes)
    R.who(0.95, 3.7, "stand")
    I.add((1.35, 2.75, 0, 1.95, 5.2, 0.95), lambda: (I.box(1.35, 2.75, 0, 0.6, 2.45, 0.92, n5 if n5 != WHITE else n1, top=mix(wood, WHITE, 0.25)), [F([(1.953, 2.9 + 0.38 * q + 0.0, 0.12), (1.953, 3.12 + 0.38 * q, 0.12), (1.953, 3.12 + 0.38 * q, 0.78), (1.953, 2.9 + 0.38 * q, 0.78)], (n3, WHITE)[q % 2], lw=0.5) for q in range(6)]))
    R.who(2.45, 3.4, "point")
    R.who(2.5, 4.6, "stand")
    _table(R, 1.2, 6.6, 0.55, n3)
    _table(R, 1.2, 8.6, 0.55, n2 if n2 != WHITE else n1)
    for x, y in ((1.2, 5.75), (0.45, 7.2), (2.05, 6.9), (1.2, 7.75), (2.05, 8.9), (0.4, 9.2)):
        _stool(R, x, y, n1 if n1 != WHITE else n5)
    R.who(2.3, 7.7, "carry")
    R.who(1.4, 9.65, "stand")
    I.flush()
    _plates(rng, R, ["pin", "shoe", "trophy", "burger", "shake", "fries"])
    seal(R.doc, W, H)
    title = "Retro Bowling Alley With Lanes, Pins, Ball Racks, Shoe Counter And Players, Isometric Fifties Interior"
    return R.doc, _out("bowling_alley", "Isometric Bowling Alley", title, ["Isometric Bowling Alley", "Retro Bowling Interior", "Fifties Bowling Night"], "Five lanes full of players, with ball racks, a wall of rental shoes and tables for snacks.",
                       ["bowling", "bowling alley", "pins", "strike", "isometric", "1950s", "retro", "sport", "leisure", "interior", "people", "game", "shoes"], [R.w1, *lit[:3]], R.bg)


def _cover(F, pt, c, rng, cs, ink, kind=None):
    """A record sleeve of side 1 drawn with pt(a, b) -> point; c its ground colour."""
    a, b = rng.sample([z for z in cs if z != c], 2)
    kind = kind or rng.choice(["disc", "sun", "stripes", "split", "eye", "rings", "wave", "tri"])
    q = lambda P, col: F([pt(u, v) for u, v in P], col, False)
    O = lambda x, y, r, n=30: [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]
    if kind == "disc":
        q(O(0.5, 0.5, 0.32), a)
        q(O(0.5, 0.5, 0.14), b)
    elif kind == "sun":
        q(O(0.5, 0.52, 0.3), a)
        for i in range(4):
            q([(0.1, 0.12 + 0.12 * i), (0.9, 0.12 + 0.12 * i), (0.9, 0.12 + 0.12 * i + 0.055), (0.1, 0.12 + 0.12 * i + 0.055)], c)
        q([(0.0, 0.0), (1, 0), (1, 0.2), (0, 0.2)], b)
    elif kind == "stripes":
        for i in range(4):
            q([(0.08 + 0.23 * i, 0.08), (0.21 + 0.23 * i, 0.08), (0.21 + 0.23 * i, 0.92), (0.08 + 0.23 * i, 0.92)], a if i % 2 else b)
    elif kind == "split":
        q([(0, 0), (1, 0), (1, 1)], a)
        q(O(0.36, 0.66, 0.15), b)
    elif kind == "eye":
        q([(0.1 + 0.8 * i / 12, 0.5 + 0.24 * math.sin(math.pi * i / 12)) for i in range(13)] + [(0.9 - 0.8 * i / 12, 0.5 - 0.24 * math.sin(math.pi * i / 12)) for i in range(13)], WHITE if c != WHITE else a)
        q(O(0.5, 0.5, 0.17), b)
        q(O(0.5, 0.5, 0.08), ink)
    elif kind == "rings":
        for i, z in enumerate((a, b, a, b)):
            q(O(0.5, 0.5, 0.42 - 0.1 * i), z)
    elif kind == "wave":
        for i, z in enumerate((a, b, a)):
            q([(0.02 + 0.96 * j / 16, 0.7 - 0.2 * i + 0.07 * math.sin(j * 0.8 + i)) for j in range(17)] + [(0.98, 0.03), (0.02, 0.03)], z)
    else:
        q([(0.12, 0.15), (0.88, 0.15), (0.5, 0.88)], a)
        q([(0.33, 0.24), (0.67, 0.24), (0.5, 0.56)], b)


def record_store(rng, W, H, pal=None):
    w, d, h = 10.4, 10.0, 4.2
    R = _hall(rng, W, H, w, d, h)
    I, F, k, ink, lit, wood, s = R.I, R.F, R.k, R.ink, R.lit, R.wood, R.s
    n1, n2, n3, n4, n5 = lit
    cs = [z for z in lit] + [R.w1, mix(ink, R.w1, 0.2)]
    g = 0.5                                                                   # floor boards
    for i in range(1, int(w / g) + 1):
        I.line([(i * g, 0, 0.001), (i * g, d, 0.001)], 0.35, mix(R.fl, ink, 0.25))
    for r, c in ((1.75, mix(ink, R.w1, 0.15)), (1.45, mix(ink, WHITE, 0.2)), (1.41, mix(ink, R.w1, 0.15)), (1.15, mix(ink, WHITE, 0.2)), (1.11, mix(ink, R.w1, 0.15)), (0.68, n1), (0.12, ink)):          # a rug like a record
        F([(8.0 + r * math.cos(TAU * i / 80), 7.7 + r * math.sin(TAU * i / 80), 0.002) for i in range(80)], c, r == 1.75)
    word = rng.choice(["VINYL", "RECORDS", "WAX", "MUSIC"])
    R.sign(word, "y", w * 0.5, 3.2, 4.4, 0.72, n1, n2)
    R.sign(rng.choice(["NEW", "JAZZ", "SOUL", "FUNK"]), "x", d * 0.5, 3.25, 2.4, 0.62, n3, n1)
    # sleeves in rows on both walls
    for on, L, a0 in (("y", w, 0.45), ("x", d, 0.45)):
        n = int((L - 0.8) / 1.02)
        for r in range(2):
            for i in range(n):
                a, z = a0 + 1.02 * i, 1.23 + 0.9 * r
                if on == "y" and i in (0, 1) and r == 0 or on == "x" and i == 0 and r == 0:
                    continue
                pt = (lambda u, v, a=a, z=z: (a + 0.8 * u, 0.02, z + 0.8 * v)) if on == "y" else (lambda u, v, a=a, z=z: (0.02, a + 0.8 * u, z + 0.8 * v))
                c = cs[(i * 3 + r * 2 + (on == "x")) % len(cs)]
                F([pt(0, 0), pt(1, 0), pt(1, 1), pt(0, 1)], c if on == "y" else mix(c, ink, 0.08))
                _cover(F, pt, c, rng, cs, ink)
                if rng.random() < 0.16:                                       # the record peeps out
                    F([pt(0.98, 0.92)] + [pt(0.98 + 0.2 * math.sin(math.pi * j / 14), 0.5 + 0.42 * math.cos(math.pi * j / 14)) for j in range(15)], ink, False)
            zz = 1.18 + 0.9 * r
            F([(R.on_y if on == "y" else R.on_x)(u, v, 0.03) for u, v in ((0.35, zz), (L - 0.3, zz), (L - 0.3, zz + 0.05), (0.35, zz + 0.05))], wood, lw=0.6)

    def bin_(x, y, L, along="x"):
        """A stand full of records that one can flip through."""
        n = round(L / 0.8)
        T = (lambda u, v, z: (x + u, y + v, z)) if along == "x" else (lambda u, v, z: (x + v, y + u, z))
        B = (x, y, 0, x + L, y + 1.1, 1.25) if along == "x" else (x, y, 0, x + 1.1, y + L, 1.25)
        c0 = rng.choice([z for z in lit if z != WHITE])
        covers = [[(rng.choice(cs), rng.random()) for _ in range(9)] for _ in range(n)]
        import random
        r2 = random.Random(rng.random())

        def f():
            a, b = (L, 1.1) if along == "x" else (1.1, L)
            I.box(x + 0.06, y + 0.06, 0, a - 0.12, b - 0.12, 0.3, mix(ink, wood, 0.4))
            # the tray: back and far side first, then sleeves, then front
            zt = 0.86
            F([T(0, 0, 0.3), T(L, 0, 0.3), T(L, 0, 0.95), T(0, 0, 0.95)], mix(wood, ink, 0.35))
            F([(x, y, 0.8), (x + a, y, 0.8), (x + a, y + b, 0.8), (x, y + b, 0.8)], mix(ink, wood, 0.35), False)
            for i in range(n):
                for q, (c, t) in enumerate(covers[i]):
                    v = 0.1 + 0.096 * q
                    u0, u1 = i * 0.8 + 0.06, i * 0.8 + 0.74
                    z1 = 1.12 + 0.07 * t
                    F([T(u0, v, 0.72), T(u1, v, 0.72), T(u1, v - 0.09, z1), T(u0, v - 0.09, z1)], c, lw=0.55)
                    if q == 8:
                        _cover(F, lambda p, r, u0=u0, v=v, z1=z1: T(u0 + 0.68 * p, v - 0.09 * r + 0.004, 0.72 + (z1 - 0.72) * r), c, r2, cs, ink)
            if along == "x":
                F([(x, y + b, 0.3), (x + a, y + b, 0.3), (x + a, y + b, zt), (x, y + b, zt)], c0)
                F([(x + a, y, 0.3), (x + a, y + b, 0.3), (x + a, y + b, zt), (x + a, y, 0.95)], mix(c0, ink, 0.32))
                for i in range(n):
                    F([(x + i * 0.8 + 0.2, y + b + 0.003, 0.48), (x + i * 0.8 + 0.6, y + b + 0.003, 0.48), (x + i * 0.8 + 0.6, y + b + 0.003, 0.68), (x + i * 0.8 + 0.2, y + b + 0.003, 0.68)], WHITE if c0 != WHITE else n1, lw=0.5)
            else:
                F([(x, y + b, 0.3), (x + a, y + b, 0.3), (x + a, y + b, zt), (x, y + b, 0.95)], c0)
                F([(x + a, y, 0.3), (x + a, y + b, 0.3), (x + a, y + b, zt), (x + a, y, zt)], mix(c0, ink, 0.32))
                for i in range(n):
                    F([(x + a + 0.003, y + i * 0.8 + 0.2, 0.48), (x + a + 0.003, y + i * 0.8 + 0.6, 0.48), (x + a + 0.003, y + i * 0.8 + 0.6, 0.68), (x + a + 0.003, y + i * 0.8 + 0.2, 0.68)], WHITE if c0 != WHITE else n1, lw=0.5)
        I.add(B, f)
    bin_(3.0, 0.15, 6.4)
    bin_(0.15, 3.1, 4.8, "y")
    bin_(3.0, 3.1, 3.2)
    bin_(7.0, 3.1, 2.4)
    bin_(3.0, 5.6, 2.4)
    for x, y, p in ((4.0, 1.75, "point"), (6.1, 1.8, "stand"), (8.5, 1.75, "point"), (1.75, 4.1, "point"), (1.75, 6.4, "stand"), (3.9, 4.65, "point"), (5.4, 4.7, "stand"), (8.0, 4.65, "point"), (4.3, 7.15, "carry"), (6.6, 6.5, "walk"), (9.6, 5.6, "stand")):
        R.who(x, y, p)
    # ------------------------------------------------ in the corner: listening on headphones

    def listen():
        I.box(0.15, 0.15, 0, 2.0, 0.75, 0.95, n2 if n2 != WHITE else n5, top=mix(wood, WHITE, 0.25))
        for x in (0.62, 1.55):
            I.box(x - 0.34, 0.22, 0.95, 0.68, 0.55, 0.12, mix(ink, R.w1, 0.3))
            I.disc((x - 0.06, 0.5, 1.073), 0.22, "z", ink, False)
            I.disc((x - 0.06, 0.5, 1.074), 0.08, "z", n1 if x < 1 else n3, False)
        for x in (0.62, 1.55):
            F([(x - 0.3, 0.903, 0.2), (x + 0.3, 0.903, 0.2), (x + 0.3, 0.903, 0.75), (x - 0.3, 0.903, 0.75)], mix(ink, R.w1, 0.25), lw=0.6)
            I.disc((x, 0.905, 0.47), 0.2, "y", mix(ink, WHITE, 0.35), False)
            I.disc((x, 0.907, 0.47), 0.09, "y", n3, False)
    I.add((0.15, 0.15, 0, 2.15, 0.91, 1.1), listen)
    R.who(0.7, 1.5, "stand")
    R.who(1.6, 1.55, "up")
    # ------------------------------------------------ the till, in front on the left

    def till():
        I.box(0.3, 8.6, 0, 3.4, 0.75, 0.95, n4, top=mix(wood, WHITE, 0.25))
        for q in range(7):
            u = 0.62 + 0.46 * q
            I.disc((u, 9.353, 0.48), 0.17, "y", ink, lw=0.5)
            I.disc((u, 9.355, 0.48), 0.07, "y", lit[q % 5], False)
        I.box(0.6, 8.72, 0.95, 0.6, 0.5, 0.28, mix(ink, R.w1, 0.3))
        F([(0.65, 8.95, 1.23), (1.15, 8.95, 1.23), (1.15, 8.82, 1.5), (0.65, 8.82, 1.5)], n2, lw=0.6)
        for q in range(5):
            I.box(1.75, 8.72, 0.95 + 0.05 * q, 0.5, 0.5, 0.05, cs[q])
        I.box(2.6, 8.7, 0.95, 0.85, 0.58, 0.1, wood)
        I.disc((2.95, 9.0, 1.052), 0.25, "z", ink, False)
        I.disc((2.95, 9.0, 1.053), 0.09, "z", n1, False)
    I.add((0.3, 8.6, 0, 3.7, 9.36, 1.5), till)
    R.who(1.6, 8.15, "stand")
    R.who(2.9, 9.75, "point")
    R.who(1.1, 9.75, "stand")

    def sofa():                                                               # a seat to listen
        I.box(9.3, 6.7, 0, 0.8, 2.0, 0.42, n1 if n1 != WHITE else n5)
        for q in range(1, 3):
            I.line([(9.3, 6.7 + 0.67 * q, 0.42), (10.1, 6.7 + 0.67 * q, 0.42), (10.1, 6.7 + 0.67 * q, 0)], 0.8)
    I.add((9.3, 6.7, 0, 10.1, 8.7, 0.42), sofa)
    for x, y, r in ((5.3, 8.5, 5), (5.9, 9.2, 3)):                            # crates on the floor
        def crate(x=x, y=y, r=r):
            I.box(x, y, 0, 0.75, 0.55, 0.42, wood)
            for q in range(r):
                F([(x + 0.06, y + 0.12 + 0.08 * q, 0.42), (x + 0.69, y + 0.12 + 0.08 * q, 0.42), (x + 0.69, y + 0.08 + 0.08 * q, 0.68), (x + 0.06, y + 0.08 + 0.08 * q, 0.68)], cs[(q * 2 + r) % len(cs)], lw=0.5)
        I.add((x, y, 0, x + 0.75, y + 0.55, 0.7), crate)

    def plant(x=9.8, y=9.4):
        I.tube((x, y, 0), 0.24, 0.42, "z", n5 if n5 != WHITE else n1, r2=0.3)
        for i in range(9):
            a = TAU * i / 9
            u, v = I.p(x, y, 0.45)
            L = (0.75 + 0.2 * math.sin(i * 2)) * s
            A = k.poly(smooth([(u, v), (u + 0.5 * L * math.cos(a) - 0.1 * L, v - 0.75 * L), (u + L * 0.8 * math.cos(a), v - L * (0.75 + 0.3 * math.sin(a))), (u + 0.5 * L * math.cos(a) + 0.12 * L, v - 0.45 * L)], True, 8))
            k.put(_off(A, I.lw * 0.6 * k.U, pc.JT_ROUND), ink)
            k.put(A, mix("#3FA06A", WHITE, 0.0 if i % 2 else 0.2))
    I.add((9.5, 9.1, 0, 10.1, 9.7, 1.4), plant)
    R.who(8.2, 7.6, "up")
    I.flush()
    _plates(rng, R, ["vinyl", "deck", "phones", "guitar", "tape", "coffee"])
    seal(R.doc, W, H)
    title = "Record Store Interior With Vinyl Bins, Album Covers On The Walls, Listening Station And Customers, Isometric Retro Music Shop"
    return R.doc, _out("record_store", "Isometric Record Store", title, ["Isometric Record Store", "Vinyl Shop Interior", "Retro Music Store"], "People flip through bins of records under walls full of invented covers.",
                       ["record store", "vinyl", "music", "records", "shop", "isometric", "retro", "album covers", "turntable", "headphones", "interior", "people", "1970s"], [R.w1, *lit[:3]], R.bg)


def retro_diner(rng, W, H, pal=None):
    w, d, h = 10.6, 10.0, 4.2
    R = _hall(rng, W, H, w, d, h)
    I, F, k, ink, lit, wood, s = R.I, R.F, R.k, R.ink, R.lit, R.wood, R.s
    n1, n2, n3, n4, n5 = lit
    col = [z for z in lit if z != WHITE]
    R.checks(mix(ink, R.w1, 0.25) if not R.dark else mix(R.fl, WHITE, 0.22), 0.7)
    # tiles low on the walls, chrome bands above
    for on, L, c in ((R.on_y, w, mix(R.w1, WHITE, 0.55)), (R.on_x, d, mix(R.w2, WHITE, 0.45))):
        F([on(0, 0), on(L, 0), on(L, 1.3), on(0, 1.3)], c, False)
        for i in range(1, int(L / 0.45)):
            I.line([on(0.45 * i, 0), on(0.45 * i, 1.3)], 0.35, mix(c, ink, 0.3))
        for z in (0.43, 0.86):
            I.line([on(0, z), on(L, z)], 0.35, mix(c, ink, 0.3))
        for z, q in ((1.3, n1), (1.38, WHITE), (1.46, n1)):
            F([on(0, z), on(L, z), on(L, z + 0.08), on(0, z + 0.08)], q, False)
    R.sign(rng.choice(["DINER", "EAT", "MILK BAR", "BURGERS"]), "y", w * 0.3, 2.95, 4.0, 0.88, n1, n2)
    # menu boards
    for q in range(3):
        a = 6.3 + 1.35 * q
        F([R.on_y(a, 2.6, 0.02), R.on_y(a + 1.2, 2.6, 0.02), R.on_y(a + 1.2, 3.85, 0.02), R.on_y(a, 3.85, 0.02)], WHITE)
        F([R.on_y(a, 3.55, 0.022), R.on_y(a + 1.2, 3.55, 0.022), R.on_y(a + 1.2, 3.85, 0.022), R.on_y(a, 3.85, 0.022)], col[q % len(col)], False)
        for j in range(5):
            F([R.on_y(a + 0.1, 2.72 + 0.16 * j, 0.022), R.on_y(a + 0.55 + 0.12 * ((j * 2 + q) % 3), 2.72 + 0.16 * j, 0.022), R.on_y(a + 0.55 + 0.12 * ((j * 2 + q) % 3), 2.78 + 0.16 * j, 0.022), R.on_y(a + 0.1, 2.78 + 0.16 * j, 0.022)], mix(ink, WHITE, 0.35), False)
            F([R.on_y(a + 0.95, 2.72 + 0.16 * j, 0.022), R.on_y(a + 1.1, 2.72 + 0.16 * j, 0.022), R.on_y(a + 1.1, 2.78 + 0.16 * j, 0.022), R.on_y(a + 0.95, 2.78 + 0.16 * j, 0.022)], col[0], False)
    # windows on the side wall with an evening outside
    for q in range(3):
        a = 0.7 + 3.1 * q
        W_ = lambda u, z, e: R.on_x(a + u, z, e)
        F([W_(0, 1.75, 0.02), W_(2.5, 1.75, 0.02), W_(2.5, 3.7, 0.02), W_(0, 3.7, 0.02)], WHITE)
        for i in range(12):
            z = 1.85 + 1.75 * i / 12
            F([W_(0.1, z, 0.021), W_(2.4, z, 0.021), W_(2.4, z + 0.15 + (0 if i == 11 else 0.02), 0.021), W_(0.1, z + 0.15 + (0 if i == 11 else 0.02), 0.021)], mix(mix(n5 if n5 != WHITE else n4, WHITE, 0.45), mix(R.w1, ink, 0.45), i / 11), False)
        u = 0.1
        j = q
        while u < 2.35:                                                       # a skyline
            b = min(2.4 - u, 0.24 + 0.09 * (j * 5 % 4))
            t = 0.35 + 0.17 * (j * 7 % 5)
            F([W_(u, 1.85, 0.023), W_(u + b, 1.85, 0.023), W_(u + b, 1.85 + t, 0.023), W_(u, 1.85 + t, 0.023)], mix(ink, R.w1, 0.35 + 0.15 * (j % 2)), False)
            for e in range(int(t / 0.17)):
                if (e + j) % 2:
                    F([W_(u + b * 0.35, 1.9 + 0.16 * e, 0.024), W_(u + b * 0.65, 1.9 + 0.16 * e, 0.024), W_(u + b * 0.65, 1.97 + 0.16 * e, 0.024), W_(u + b * 0.35, 1.97 + 0.16 * e, 0.024)], n3 if n3 != WHITE else n2, False)
            u += b
            j += 1
        F([W_(1.21, 1.85, 0.026), W_(1.29, 1.85, 0.026), W_(1.29, 3.6, 0.026), W_(1.21, 3.6, 0.026)], WHITE, False)
    # ------------------------------------------------ the counter: an L with stools; the cooks work behind it
    steel = mix(WHITE, ink, 0.22)

    def stove():
        I.box(3.3, 0.06, 0, 6.6, 0.75, 0.9, steel)
        for i in range(8):
            F([(3.42 + 0.82 * i, 0.813, 0.1), (4.12 + 0.82 * i, 0.813, 0.1), (4.12 + 0.82 * i, 0.813, 0.76), (3.42 + 0.82 * i, 0.813, 0.76)], mix(steel, WHITE, 0.35), lw=0.5)
        for x in (3.8, 4.5):                                                  # pans
            I.tube((x, 0.42, 0.9), 0.26, 0.09, "z", ink)
            I.disc((x, 0.42, 0.992), 0.12, "z", "#FFC93C" if x < 4 else "#B8502E", False)
        I.box(5.2, 0.15, 0.9, 0.6, 0.5, 0.55, col[1])                         # coffee machine
        I.tube((5.5, 0.75, 0.92), 0.1, 0.2, "z", "#5A2E16")
        for i in range(5):
            I.tube((6.3 + 0.3 * i, 0.4, 0.9), 0.1, 0.24, "z", mix(col[i % len(col)], WHITE, 0.3))
        I.box(8.2, 0.12, 0.9, 1.4, 0.6, 0.12, wood)
        for i in range(3):
            I.tube((8.45 + 0.44 * i, 0.42, 1.02), 0.19, 0.1, "z", "#E8A04A")
            I.tube((8.45 + 0.44 * i, 0.42, 1.12), 0.19, 0.12, "z", "#F2B25C", r2=0.1)
    I.add((3.3, 0.06, 0, 9.9, 0.82, 1.5), stove)
    cook = WHITE
    for x, p in ((4.2, "stand"), (6.4, "carry"), (8.9, "point")):
        R.who(x, 1.35, p, coat=cook)

    def counter():
        I.box(3.3, 2.0, 0, 6.6, 0.75, 0.95, col[0], top=WHITE)
        for z in (0.2, 0.34, 0.48, 0.62):
            F([(3.3, 2.753, z), (9.9, 2.753, z), (9.9, 2.753, z + 0.06), (3.3, 2.753, z + 0.06)], WHITE, False)
        I.tube((4.2, 2.35, 0.95), 0.3, 0.05, "z", WHITE)                      # cake under glass
        I.tube((4.2, 2.35, 1.0), 0.24, 0.17, "z", "#F9B8C8")
        I.tube((4.2, 2.35, 1.17), 0.24, 0.05, "z", WHITE)
        for i, x in enumerate((5.2, 6.2, 7.3, 8.3)):
            I.tube((x, 2.45, 0.95), 0.2, 0.03, "z", WHITE)
            if i % 2:
                I.tube((x, 2.45, 0.98), 0.12, 0.13, "z", "#E8A04A")
            else:
                I.tube((x, 2.45, 0.98), 0.14, 0.05, "z", "#FFD35A")
            I.tube((x + 0.36, 2.4, 0.95), 0.08, 0.24, "z", col[(i + 1) % len(col)])
        I.box(9.25, 2.15, 0.95, 0.5, 0.45, 0.35, mix(ink, R.w1, 0.3))
    I.add((3.3, 2.0, 0, 9.9, 2.76, 1.35), counter)
    for i in range(7):
        x = 3.75 + 0.93 * i
        _stool(R, x, 3.2, col[1])
    for x, p in ((4.68, "stand"), (6.54, "point"), (9.33, "stand")):
        R.who(x, 3.72, p)
    # ------------------------------------------------ booths along the windows, and two in the middle

    def booth(x, y, c):
        """Two benches with a table between, set along y."""
        def seat(y0, back):
            def f():
                I.box(x, y0, 0, 1.55, 0.5, 0.42, c)
                I.box(x, y0 - 0.16 if back else y0 + 0.5, 0, 1.55, 0.16, 1.0, mix(c, WHITE, 0.15), top=WHITE)
                for q in range(1, 4):
                    I.line([(x + 1.55 * q / 4, y0 + 0.5, 0.0), (x + 1.55 * q / 4, y0 + 0.5, 0.42)] if back else [(x + 1.55 * q / 4, y0 + 0.66, 0.0), (x + 1.55 * q / 4, y0 + 0.66, 1.0)], 0.7)
            I.add((x, y0 - (0.16 if back else 0), 0, x + 1.55, y0 + 0.5 + (0 if back else 0.16), 1.0), f)
        seat(y, True)

        def table():
            I.box(x + 0.5, y + 0.82, 0, 0.35, 0.3, 0.55, steel)
            I.box(x + 0.05, y + 0.6, 0.55, 1.4, 0.74, 0.08, WHITE)
            F([(x + 1.453, y + 0.6, 0.57), (x + 1.453, y + 1.34, 0.57), (x + 1.453, y + 1.34, 0.61), (x + 1.453, y + 0.6, 0.61)], c, False)
            for a, b, q in ((0.38, 0.78, 0), (1.0, 1.12, 1)):
                I.tube((x + a, y + b, 0.63), 0.16, 0.03, "z", mix(col[1], WHITE, 0.55))
                I.tube((x + a, y + b, 0.66), 0.1, 0.1, "z", "#E8A04A" if q else "#FFD35A")
            I.tube((x + 0.95, y + 0.78, 0.63), 0.07, 0.24, "z", col[2 % len(col)])
            I.tube((x + 0.35, y + 1.14, 0.63), 0.07, 0.24, "z", col[0])
        I.add((x + 0.05, y + 0.6, 0, x + 1.45, y + 1.34, 0.9), table)
        seat(y + 1.44, False)
    for i in range(3):
        booth(0.12, 1.0 + 2.95 * i, col[(i * 0) % len(col)])
    booth(4.4, 5.3, col[1])
    booth(6.9, 5.3, col[1])
    for x, y in ((0.85, 1.25), (0.85, 4.2), (0.7, 7.15), (5.1, 5.5), (7.8, 5.5)):          # guests who sit: only their upper half shows over the seat
        _worker(I, rng, x, y, 0.1, 1.2, (col, ink if luminance(ink) > 0.03 else mix(ink, R.w1, 0.3), None, SKINS), "stand")
    # ------------------------------------------------ jukebox, waitresses, guests

    def juke(x=9.6, y=5.2):
        a = 0.75
        I.box(x, y, 0, a, 1.1, 1.35, wood)
        F([(x + 0.0, y + 1.103, 0.1), (x + a, y + 1.103, 0.1), (x + a, y + 1.103, 1.3), (x, y + 1.103, 1.3)], mix(wood, ink, 0.12), lw=0.6)
        F([(x + a + 0.003, y + 0.1, 0.12), (x + a + 0.003, y + 1.0, 0.12), (x + a + 0.003, y + 1.0, 0.72), (x + a + 0.003, y + 0.1, 0.72)], col[0], lw=0.8)
        for i in range(4):
            F([(x + a + 0.005, y + 0.2 + 0.19 * i, 0.2), (x + a + 0.005, y + 0.3 + 0.19 * i, 0.2), (x + a + 0.005, y + 0.3 + 0.19 * i, 0.64), (x + a + 0.005, y + 0.2 + 0.19 * i, 0.64)], n3, False)
        Arc = lambda r, e: [(x + e, y + 0.55 + r * math.cos(math.pi * i / 24), 1.35 + r * math.sin(math.pi * i / 24)) for i in range(25)]
        A, B = [I.p(*q) for q in Arc(0.55, 0.0)], [I.p(*q) for q in Arc(0.55, a)]
        S = _merge([r if pc.Orientation(r) else r[::-1] for r in k.poly(A) + k.poly(B) + [z for i in range(24) for z in k.poly([A[i], A[i + 1], B[i + 1], B[i]])]])
        k.put(_off(S, I.lw * k.U / 2, pc.JT_ROUND), ink)
        k.put(S, mix(wood, WHITE, 0.2))
        for r, c in ((0.55, col[1]), (0.44, n3), (0.33, mix(ink, R.w1, 0.2))):
            F(Arc(r, a + 0.002), c, lw=0.6)
    I.add((9.6, 5.2, 0, 10.36, 6.31, 1.92), juke)
    R.who(9.9, 7.0, "point")
    for x, y, p in ((3.1, 5.0, "carry"), (3.0, 7.6, "carry"), (5.9, 8.9, "walk"), (8.4, 8.8, "stand"), (9.3, 9.2, "point"), (2.6, 9.3, "stand"), (4.6, 9.2, "up")):
        R.who(x, y, p)
    _table(R, 7.1, 9.0, 0.5, WHITE)
    I.flush()
    _plates(rng, R, ["burger", "fries", "shake", "coffee", "donut", "pie"])
    seal(R.doc, W, H)
    title = "Retro American Diner With Counter, Bar Stools, Booths, Jukebox And Checkered Floor, Isometric Fifties Restaurant Interior"
    return R.doc, _out("retro_diner", "Isometric Retro Diner", title, ["Isometric Diner Interior", "Fifties American Diner", "Retro Restaurant"], "Guests sit in booths by the window and on stools at the counter while cooks and waiters are at work.",
                       ["diner", "restaurant", "1950s", "americana", "isometric", "burger", "milkshake", "jukebox", "booth", "retro", "interior", "people", "cafe"], [R.w1, *lit[:3]], R.bg)


STYLES = {"bowling_alley": "Bowling alley (isometric)", "record_store": "Record store (isometric)", "retro_diner": "Fifties diner (isometric)"}
GENERATORS = {k: globals()[k] for k in STYLES}
