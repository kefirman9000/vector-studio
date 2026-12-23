"""And more after the references (own designs):
  art_studio   - a painters' studio seen from above, drawn in clear thin lines
  metro_block  - a stepped city block above a metro station, with something giant on the roof"""
import math

import pyclipper as pc

from .core import mix
from .geoart import AND, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart19 import C30, SKINS, Iso, _worker
from .geoart21 import _start
from .geoart5 import _off
from .retro3d import seal

# ---------------------------------------------------------------- the studio
#        page, walls (2), floor, carpet, wood, ink, coats
STUDIO = [("#F4EFE0", "#F6E7A8", "#EAD68C", "#D9CFB4", "#A98662", "#C79A63", "#1E1A1C", ["#C8323A", "#8A8378", "#5E6E8C", "#B7A48A"]), ("#E9F0EE", "#BFE0DA", "#A6CFC8", "#E6DCC6", "#8C6A86", "#C98F5E", "#1A2028", ["#E0563A", "#3E5E8C", "#F2B632", "#7D8F6A"]),
          ("#F7E8E2", "#F6C9B8", "#EBB3A0", "#E4D6C4", "#6E7FA0", "#B98558", "#2A1A24", ["#2F6F7E", "#D8453E", "#F2C14E", "#7A5A86"]), ("#22283C", "#6A7FB0", "#566A9C", "#C9C3B6", "#8C4A4E", "#C08E5C", "#11131F", ["#F2B632", "#E0563A", "#F4EEDC", "#5FA59A"])]


def art_studio(rng, W, H, pal=None):
    bg, w1, w2, floor, rugc, wood, ink, coats = _colors(rng, STUDIO)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    w, d, h = 8.6, 8.0, 3.7
    hues = ["#E23B2E", "#EF6A2A", "#F59A23", "#F9C62B", "#F4E23A", "#A6CC3A", "#3FA84A", "#2A9C94", "#2F6FC0", "#4A48A8", "#7A3F9E", "#B9377E"]
    pri = ["#D8322E", "#F2C12E", "#2F5FB0"]
    s = min(X * 0.95 / ((w + d) * C30), Y * 0.95 / ((w + d) / 2 + h + 0.3))
    I = Iso(k, X / 2 - 0.0, Y / 2 - ((w + d) / 2 + 0.3 - h) * s / 2, s, ink, 0.0017)
    I.way = rng.choice([1, -1])
    I.cx = X / 2 - I.way * (w - d) * C30 * s / 2
    I.floor = floor
    F = I.face
    # shell of the room: floor, carpet, two walls with an edge
    I.box(0, 0, -0.25, w, d, 0.25, mix(floor, ink, 0.1), top=floor)
    F([(0.6, 0.5, 0.002), (w * 0.62, 0.5, 0.002), (w * 0.62, d * 0.5, 0.002), (0.6, d * 0.5, 0.002)], rugc)
    F([(0.78, 0.68, 0.003), (w * 0.62 - 0.18, 0.68, 0.003), (w * 0.62 - 0.18, d * 0.5 - 0.18, 0.003), (0.78, d * 0.5 - 0.18, 0.003)], mix(rugc, WHITE, 0.14), lw=0.7)
    # a carpet of coloured pieces
    rx, ry, rw, rd = 0.7, d * 0.56, 2.7, 3.0
    cells = [(0, 0, 1, 1)]
    for _ in range(13):
        cells.sort(key=lambda q: -(q[2] - q[0]) * (q[3] - q[1]))
        x0, y0, x1, y1 = cells.pop(rng.randrange(min(3, len(cells))))
        t = rng.uniform(0.35, 0.65)
        cells += [(x0, y0, x0 + (x1 - x0) * t, y1), (x0 + (x1 - x0) * t, y0, x1, y1)] if (x1 - x0) * rw > (y1 - y0) * rd else [(x0, y0, x1, y0 + (y1 - y0) * t), (x0, y0 + (y1 - y0) * t, x1, y1)]
    patch = [*pri, "#1E1A1C", "#F4EEDC", "#7D9A8C", "#C98F5E", "#8FA6C0", "#E8DDB8"]
    rng.shuffle(patch)
    for i, (x0, y0, x1, y1) in enumerate(cells):
        F([(rx + rw * x0, ry + rd * y0, 0.004), (rx + rw * x1, ry + rd * y0, 0.004), (rx + rw * x1, ry + rd * y1, 0.004), (rx + rw * x0, ry + rd * y1, 0.004)], patch[i % len(patch)], lw=0.7)
    t = 0.16
    F([(-t, -t, h), (w, -t, h), (w, 0, h), (0, 0, h), (0, d, h), (-t, d, h)], mix(w1, WHITE, 0.4))
    F([(w, -t, -0.25), (w, 0, -0.25), (w, 0, h), (w, -t, h)], mix(w2, ink, 0.12))
    F([(-t, d, -0.25), (0, d, -0.25), (0, d, h), (-t, d, h)], mix(w1, ink, 0.06))
    F([(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)], w1)                       # wall behind (faces y)
    F([(0, 0, 0), (0, d, 0), (0, d, h), (0, 0, h)], w2)                       # wall at the side (faces x)
    for q in ([(0, 0.004, 0.2), (w, 0.004, 0.2)], [(0.004, 0, 0.2), (0.004, d, 0.2)]):
        I.line(q, 0.7)

    def on_y(u, v, z=0.01):                                                   # a point on the wall behind
        return (u, z, v)

    def on_x(u, v, z=0.01):
        return (z, u, v)
    # colour wheel poster
    big = rng.choice(["wheel", "wheel", "forms"])
    cx, cz = 2.1, 2.25
    F([on_y(cx - 1.25, cz - 1.3), on_y(cx + 1.25, cz - 1.3), on_y(cx + 1.25, cz + 1.3), on_y(cx - 1.25, cz + 1.3)], WHITE)
    if big == "wheel":
        for i in range(12):
            a0, a1 = TAU * i / 12, TAU * (i + 1) / 12
            F([on_y(cx + r_ * math.sin(a), cz + r_ * math.cos(a), 0.011) for r_, rngs in ((1.02, range(9)), (0.7, range(8, -1, -1))) for a in (a0 + (a1 - a0) * j / 8 for j in rngs)], hues[i], lw=0.7)
        for i in range(3):
            a = TAU * i / 3
            q = [on_y(cx, cz, 0.012), on_y(cx + 0.34 * math.sin(a + TAU / 6), cz + 0.34 * math.cos(a + TAU / 6), 0.012), on_y(cx + 0.62 * math.sin(a), cz + 0.62 * math.cos(a), 0.012), on_y(cx + 0.34 * math.sin(a - TAU / 6), cz + 0.34 * math.cos(a - TAU / 6), 0.012)]
            F(q, hues[(i * 4) % 12], lw=0.7)
            b = a + TAU / 6
            F([on_y(cx + 0.34 * math.sin(b), cz + 0.34 * math.cos(b), 0.0121), on_y(cx + 0.62 * math.sin(a), cz + 0.62 * math.cos(a), 0.0121), on_y(cx + 0.62 * math.sin(b), cz + 0.62 * math.cos(b), 0.0121), on_y(cx + 0.62 * math.sin(a + TAU / 3), cz + 0.62 * math.cos(a + TAU / 3), 0.0121)], hues[(i * 4 + 2) % 12], lw=0.7)
    else:
        F([on_y(cx + 0.42 * math.cos(TAU * i / 60) - 0.45, cz + 0.42 * math.sin(TAU * i / 60) + 0.45, 0.012) for i in range(60)], pri[2], lw=0.8)
        F([on_y(cx + 0.15, cz + 0.05, 0.012), on_y(cx + 0.95, cz + 0.05, 0.012), on_y(cx + 0.95, cz + 0.85, 0.012), on_y(cx + 0.15, cz + 0.85, 0.012)], pri[0], lw=0.8)
        F([on_y(cx - 0.75, cz - 0.95, 0.012), on_y(cx + 0.55, cz - 0.95, 0.012), on_y(cx - 0.1, cz + 0.0, 0.012)], pri[1], lw=0.8)
    # door with panes, and a clock
    dx = w - 2.1
    F([on_y(dx - 0.08, 0), on_y(dx + 1.38, 0), on_y(dx + 1.38, 3.05), on_y(dx - 0.08, 3.05)], WHITE)
    F([on_y(dx, 0, 0.012), on_y(dx + 1.3, 0, 0.012), on_y(dx + 1.3, 2.95, 0.012), on_y(dx, 2.95, 0.012)], mix("#8FB8D8", bg, 0.15))
    for i in range(1, 3):
        I.line([on_y(dx + 1.3 * i / 3, 0.0, 0.013), on_y(dx + 1.3 * i / 3, 2.95, 0.013)], 1.6)
    for j in range(1, 6):
        I.line([on_y(dx, 2.95 * j / 6, 0.013), on_y(dx + 1.3, 2.95 * j / 6, 0.013)], 1.6)
    F([on_y(dx, 0, 0.0135), on_y(dx + 1.3, 0, 0.0135), on_y(dx + 1.3, 0.5, 0.0135), on_y(dx, 0.5, 0.0135)], ink)
    F([on_y(5.35 + 0.36 * math.cos(TAU * i / 50), 2.75 + 0.36 * math.sin(TAU * i / 50)) for i in range(50)], WHITE)
    I.line([on_y(5.35, 3.0, 0.02), on_y(5.35, 2.75, 0.02), on_y(5.55, 2.68, 0.02)], 1.6)
    # shelf and pictures on the side wall
    for i in range(3):
        y = 1.0 + 1.75 * i
        z = 2.15 + (0.12 if i == 1 else 0)
        a, b = 0.62, (0.72, 0.6, 0.72)[i]
        F([on_x(y - a, z - b), on_x(y + a, z - b), on_x(y + a, z + b), on_x(y - a, z + b)], WHITE)
        c = rng.sample([*pri, ink, "#7D9A8C"], 4)
        q = lambda u0, v0, u1, v1, col, e: F([on_x(y + u0, z + v0, e), on_x(y + u1, z + v0, e), on_x(y + u1, z + v1, e), on_x(y + u0, z + v1, e)], col, lw=0.6)
        kind = rng.choice(["nest", "grid", "circle", "lines"])
        q(-a + 0.09, -b + 0.09, a - 0.09, b - 0.09, c[0], 0.012)
        if kind == "nest":
            for j in range(1, 3):
                e = 0.09 + 0.15 * j
                q(-a + e, -b + e, a - e, b - e, c[j], 0.012 + 0.001 * j)
        elif kind == "grid":
            q(-0.1, -b + 0.09, a - 0.09, 0.1, c[1], 0.013)
            q(-a + 0.09, 0.1, -0.1, b - 0.09, WHITE, 0.013)
            q(0.2, 0.25, a - 0.09, b - 0.09, c[2], 0.013)
        elif kind == "circle":
            F([on_x(y + 0.36 * math.cos(TAU * j / 50), z + 0.36 * math.sin(TAU * j / 50), 0.013) for j in range(50)], c[1], lw=0.6)
            F([on_x(y + 0.36 * math.cos(math.pi * j / 25), z + 0.36 * math.sin(math.pi * j / 25), 0.014) for j in range(26)], c[2], lw=0.6)
        else:
            for j in range(4):
                q(-a + 0.17 + 0.25 * j, -b + 0.09, -a + 0.28 + 0.25 * j, b - 0.09, c[1 + j % 3], 0.013)
    # canvases that lean on the wall behind
    for i, c in enumerate(rng.sample(pri, 3)):
        x = 3.95 + 0.78 * i if big else 0
        c2 = pri[(pri.index(c) + 1) % 3]
        def lean(x=x, c=c, c2=c2):
            for j, (e, col) in enumerate(((0, c), (0.13, ink if c2 == pri[1] else c2), (0.24, c))):
                f = lambda u, v: (x + u, 0.34 - 0.3 * v / 0.8 + 0.002 * j, 0.02 + v)
                F([f(e, e), f(0.7 - e, e), f(0.7 - e, 0.8 - e), f(e, 0.8 - e)], col, lw=0.8)
        I.add((x, 0.03, 0, x + 0.7, 0.36, 0.85), lean)

    # ------------------------------------------------ easels with paintings
    def art(P3, a, b, col, kind):
        """A picture on a canvas; P3(u, v) gives the place, u in -a..a, v in 0..b."""
        c = rng2.sample([*pri, "#7D9A8C", "#F4EEDC", ink], 5)
        F([P3(-a, 0), P3(a, 0), P3(a, b), P3(-a, b)], WHITE)
        q = lambda pts, cc: F([P3(u, v) for u, v in pts], cc, lw=0.6)
        if kind == "still":
            q([(-a, 0), (a, 0), (a, b * 0.35), (-a, b * 0.35)], c[0])
            q([(-0.3 * a, b * 0.2), (0.2 * a, b * 0.2), (0.12 * a, b * 0.62), (-0.22 * a, b * 0.62)], c[1])
            q([(0.42 * a + 0.24 * a * math.cos(TAU * i / 30), b * 0.3 + 0.24 * a * math.sin(TAU * i / 30)) for i in range(30)], c[2])
            q([(-0.95 * a, b * 0.15), (-0.45 * a, b * 0.15), (-0.7 * a, b * 0.52)], c[3])
        elif kind == "blocks":
            q([(-0.8 * a, b * 0.1), (0.1 * a, b * 0.1), (0.1 * a, b * 0.55), (-0.8 * a, b * 0.55)], c[0])
            q([(-0.2 * a, b * 0.4), (0.8 * a, b * 0.4), (0.8 * a, b * 0.9), (-0.2 * a, b * 0.9)], c[1])
            q([(-0.2 * a, b * 0.4), (0.1 * a, b * 0.4), (0.1 * a, b * 0.55), (-0.2 * a, b * 0.55)], c[2])
            q([(0.3 * a, b * 0.12), (0.8 * a, b * 0.12), (0.55 * a, b * 0.32)], c[3])
        elif kind == "sun":
            q([(-a, 0), (a, 0), (a, b * 0.45), (-a, b * 0.4)], c[0])
            q([(0.1 * a + 0.4 * a * math.cos(TAU * i / 40), b * 0.66 + 0.4 * a * math.sin(TAU * i / 40)) for i in range(40)], c[1])
            q([(-a, 0), (-0.1 * a, b * 0.36), (0.6 * a, 0)], c[2])
        else:
            for i in range(5):
                q([(-a + 0.4 * a * i, 0), (-a + 0.4 * a * i + 0.22 * a, 0), (-0.8 * a + 0.4 * a * i + 0.22 * a, b), (-0.8 * a + 0.4 * a * i, b)], c[i])

    class rng2:                                                               # picks inside the drawing keep the same order
        _r = __import__("random").Random(rng.random())
        sample = staticmethod(lambda L, n, r=_r: r.sample(L, n))

    def easel(x, y, to, kind, z=0.0):
        """An easel whose canvas faces y (to='y') or x."""
        a, b = 0.62, 1.05
        T = (lambda u, v, q: (x + u, y + v, z + q)) if to == "y" else (lambda u, v, q: (x + v, y + u, z + q))
        back = 0.34

        def f():
            def bar(p, q, th=0.07):
                """A square bar between two points, as seen on the page."""
                A, B_ = I.p(*p), I.p(*q)
                S = pen(k, [A, B_], th * s, False, False)
                k.put(_off(S, I.lw * k.U * 0.5, pc.JT_MITER), ink)
                k.put(S, wood)
            bar(T(0, -0.55, 0), T(0, -0.02, 2.15))
            for u in (-0.5, 0.5):
                bar(T(u, 0.32, 0), T(u * 0.3, 0.02, 2.15))
            tilt = lambda u, v: T(u, 0.3 - 0.13 * v / b * 1.6, 0.82 + v)
            # canvas with its edge
            e = 0.07
            if to == "y":
                F([tilt(a, 0), (tilt(a, 0)[0], tilt(a, 0)[1] - e, tilt(a, 0)[2]), (tilt(a, b)[0], tilt(a, b)[1] - e, tilt(a, b)[2]), tilt(a, b)], mix(WHITE, ink, 0.25))
            else:
                F([tilt(a, 0), (tilt(a, 0)[0] - e, tilt(a, 0)[1], tilt(a, 0)[2]), (tilt(a, b)[0] - e, tilt(a, b)[1], tilt(a, b)[2]), tilt(a, b)], mix(WHITE, ink, 0.1))
            F([tilt(-a, b), tilt(a, b), T(a, 0.3 - 0.13 * 1.6 - e, 0.82 + b), T(-a, 0.3 - 0.13 * 1.6 - e, 0.82 + b)], WHITE)
            art(tilt, a, b, None, kind)
            bar(T(-0.62, 0.36, 0.78), T(0.62, 0.36, 0.78), 0.085)
            bar(T(0, 0.12, 1.87), T(0, 0.05, 2.35), 0.09)
        del back
        I.add((x - 0.65, y - 0.5, z, x + 0.65, y + 0.36, z + 2.35) if to == "y" else (x - 0.5, y - 0.65, z, x + 0.36, y + 0.65, z + 2.35), f)
    arts = rng.sample(["still", "blocks", "sun", "stripes"], 4)
    look = (coats, mix(ink, "#6A5A4A", 0.35), None, SKINS)
    person = lambda x, y, pose=None, z=0.0: _worker(I, rng, x, y, z, 1.55, look, pose)
    easel(4.55, 5.0, "y", arts[0])
    person(4.35, 6.05, "point")
    easel(2.2, 4.15, "y", arts[1])
    person(2.0, 5.2, "board")
    easel(5.4, 2.05, "x", arts[2])
    person(6.75, 2.1, "point")
    person(1.3, 1.5, rng.choice(["stand", "up"]))
    person(3.3, 2.3, rng.choice(["up", "point", "walk"]))
    # a big table with tools, a lamp and small wooden figures
    tx, ty, tw, td = w - 2.6, d - 2.35, 2.2, 1.9

    def table():
        for a in (0.08, tw - 0.22):
            for b in (0.08, td - 0.22):
                I.box(tx + a, ty + b, 0, 0.14, 0.14, 1.0, wood)
        I.box(tx, ty, 1.0, tw, td, 0.1, WHITE)
    I.add((tx, ty, 0, tx + tw, ty + td, 1.1), table)
    z = 1.1

    def lamp():
        x, y = tx + 0.38, ty + 0.4
        I.tube((x, y, z), 0.22, 0.06, "z", mix(WHITE, ink, 0.2))
        I.tube((x, y, z + 0.06), 0.035, 0.42, "z", "#C9A227")
        I.tube((x, y, z + 0.46), 0.36, 0.34, "z", "#FFF0C4", r2=0.17)
    I.add((tx + 0.1, ty + 0.1, z, tx + 0.7, ty + 0.7, z + 0.9), lamp)
    for i, (u, v) in enumerate(((1.0, 0.45), (1.45, 0.5), (1.85, 0.4))):      # little figures
        c = pri[i]

        def fig(x=tx + u, y=ty + v, c=c, i=i):
            I.tube((x, y, z), 0.13, 0.36, "z", c, r2=0.07)
            I.tube((x, y, z + 0.36), 0.12, 0.05, "z", ink if i % 2 else WHITE)
            u_, v_ = I.p(x, y, z + 0.52)
            B = k.ell(u_, v_, 0.13 * s)
            k.put(_off(B, I.lw * k.U * 0.6, pc.JT_ROUND), ink)
            k.put(B, "#F2D3A8")
            for q in (-1, 1):
                k.put(k.ell(u_ + q * 0.045 * s, v_, 0.018 * s), ink)
        I.add((tx + u - 0.14, ty + v - 0.14, z, tx + u + 0.14, ty + v + 0.14, z + 0.7), fig)
    for i in range(4):                                                        # paint pots with brushes
        x, y = tx + 0.35 + 0.42 * i, ty + 1.3 + 0.12 * (i % 2)

        def pot(x=x, y=y, c=(*pri, "#3FA84A")[i], i=i):
            if i % 2:
                for q in (-0.05, 0.02, 0.08):
                    I.line([(x, y, z + 0.15), (x + q, y - 0.03, z + 0.6 + q)], 2.0, wood)
                    I.line([(x + q, y - 0.03, z + 0.52 + q), (x + q * 1.1, y - 0.03, z + 0.62 + q)], 2.8)
            I.tube((x, y, z), 0.13, 0.24, "z", mix(WHITE, ink, 0.12), cap=c)
        I.add((x - 0.13, y - 0.13, z, x + 0.13, y + 0.13, z + 0.65), pot)
    # chair, stool with a jug, crates of canvases
    cx, cy = 7.2, 3.7

    def chair():
        c = "#7C86B8" if w1 != "#6A7FB0" else "#E0563A"
        for a in (0, 0.62):
            I.box(cx + a, cy, 0, 0.09, 0.09, 1.35 if a == 0 else 0.72, wood)
            I.box(cx + a, cy + 0.62, 0, 0.09, 0.09, 1.35 if a == 0 else 0.72, wood)
        I.box(cx, cy, 0.42, 0.71, 0.71, 0.09, c)
        I.box(cx, cy + 0.02, 0.95, 0.07, 0.67, 0.3, c)
        for b in (0, 0.62):
            I.box(cx, cy + b, 0.72, 0.8, 0.09, 0.06, wood)
    I.add((cx, cy, 0, cx + 0.8, cy + 0.75, 1.36), chair)

    def stool():
        x, y = 0.75, 3.15
        for a, b in ((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2)):
            I.line([(x + a * 0.6, y + b * 0.6, 0.7), (x + a * 1.2, y + b * 1.2, 0)], 3.4)
            I.line([(x + a * 0.6, y + b * 0.6, 0.7), (x + a * 1.2, y + b * 1.2, 0)], 1.8, wood)
        I.tube((x, y, 0.7), 0.34, 0.07, "z", wood)
        from .geoart26 import _lathe
        _lathe(I, x, y, 0.77, [(0.1, 0.0), (0.2, 0.14), (0.18, 0.3), (0.08, 0.42), (0.11, 0.52)], "#2F5FB0")
        u, v = I.p(x, y, 1.29)
        for i, (a, b, c) in enumerate(((-0.24, -0.42, pri[0]), (0.02, -0.55, pri[1]), (0.26, -0.38, WHITE))):
            k.put(pen(k, [(u, v), (u + a * s, v + b * s)], I.lw * 1.6), "#2F7A4A")
            for j in range(6):
                t_ = TAU * j / 6
                E = k.ell(u + a * s + 0.09 * s * math.cos(t_), v + b * s + 0.09 * s * math.sin(t_), 0.062 * s)
                k.put(_off(E, I.lw * k.U * 0.4, pc.JT_ROUND), ink)
                k.put(E, c)
            k.put(k.ell(u + a * s, v + b * s, 0.05 * s), "#F2B632")
    I.add((0.4, 2.8, 0, 1.1, 3.5, 2.0), stool)

    def stack():
        x, y = w - 0.95, 0.35
        for i in range(4):
            I.box(x + 0.12 * i, y, 0.02, 0.06, 0.95 - 0.07 * i, 1.25 - 0.12 * i, (WHITE, *pri)[i])
    I.add((w - 0.95, 0.35, 0, w - 0.4, 1.3, 1.3), stack)
    for i in range(7):                                                        # paper and tubes on the floor
        x, y = rng.uniform(3.7, 6.2), rng.uniform(6.6, d - 0.4)
        a = rng.uniform(0, TAU)
        c = rng.choice([WHITE, *pri])
        F([(x + p, y + q, 0.003) for p, q in _rot([(-0.16, -0.12), (0.16, -0.12), (0.16, 0.12), (-0.16, 0.12)], a)], c, lw=0.7)
    I.flush()
    seal(doc, W, H)
    title = "Painters At Work In An Art Studio With Easels, Color Wheel And Abstract Paintings, Isometric Clear Line Illustration"
    return doc, _out("art_studio", "Isometric Art Studio", title, ["Art Studio With Painters", "Isometric Atelier Interior", "Art School Illustration"], "Painters stand at their easels in a studio with a color wheel, wooden figures, a big table and pictures on the walls.",
                     ["art studio", "painter", "easel", "isometric", "color wheel", "atelier", "art school", "creativity", "workshop", "interior", "clear line", "modern art", "people"], [w1, rugc, *pri[:2]], bg)


# ---------------------------------------------------------------- a block with the metro underneath
#        page, plate, plate shade, walls, dark, accents (4), glass
BLOCK = [("#2C74B8", "#3C86CC", "#1F5C98", "#C4CAD6", "#1A2138", ["#F2572B", "#F7C62F", "#FFFFFF", "#2F56C0"], "#BFE3F5"), ("#F2A33A", "#F7B75A", "#C97A1E", "#F4E9D8", "#3A1A2A", ["#D8385E", "#2B8C8C", "#FFFFFF", "#5A3FA0"], "#CDEBE6"), ("#7A5CD0", "#9176E0", "#5638A8", "#E9E2F6", "#1F1440", ["#FF6FA0", "#FFD23F", "#4FD0C0", "#FF8A3D"], "#D3F1F4"),
         ("#1E8F86", "#2FA79C", "#116A64", "#EFE8D6", "#0E2A33", ["#F2643D", "#F7C948", "#FFFFFF", "#26559C"], "#CFEAF2"), ("#EE7F8E", "#F59AA6", "#C6546A", "#FFF1E6", "#3B1438", ["#3E5FC8", "#FFC93C", "#2FA58F", "#FFFFFF"], "#D8F0F6")]


def metro_block(rng, W, H, pal=None):
    from .geoart26 import _lathe
    from .geoart28 import _palm, _sign, _wide
    bg, plate, deep, wall, ink, acc, glass = _colors(rng, BLOCK)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    a1, a2, a3, a4 = acc
    w, d, top = 11.0, 11.0, 7.4
    s = min(X * 0.97 / ((w + d) * C30), Y * 0.97 / ((w + d) / 2 + top * 0.86 + 1.5))
    I = Iso(k, X / 2, Y / 2 - ((w + d) / 2 + 1.5 - top * 0.86) * s / 2, s, ink, 0.0016)
    I.way = rng.choice([1, -1])
    I.floor = plate
    F = I.face
    look = ([a1, a2, a3, a4], ink, None, SKINS)
    who = lambda x, y, z=0.0, pose=None: _worker(I, rng, x, y, z, 0.82, look, pose)
    # ribbons of colour sweep over the page behind the plate
    n, ys = rng.choice([4, 5, 6]), [rng.uniform(0.1, 0.8)]
    while len(ys) < n:
        ys.append(max(0.06, min(0.9, ys[-1] + rng.choice([-1, 1]) * rng.uniform(0.16, 0.4))))
    if rng.random() < 0.7:
        for q, c in enumerate((a1, a2, mix(bg, WHITE, 0.25))):
            L = smooth([(-0.12 + (X + 0.24) * i / (n - 1), Y * y + 0.045 * q) for i, y in enumerate(ys)], False, 24)
            k.put(pen(k, L, 0.03), mix(c, bg, 0.35))
    else:
        for i in range(int(9 * X)):                                           # or quiet clouds
            x, y, r = rng.uniform(0, X), rng.uniform(0.04, Y * 0.96), rng.uniform(0.03, 0.06)
            C = pc.SimplifyPolygons([q if pc.Orientation(q) else q[::-1] for u, v, z in ((0, 0, 0.6), (-0.75, 0.15, 0.42), (0.75, 0.12, 0.46), (0.25, -0.3, 0.5)) for q in k.ell(x + u * r, y + v * r, z * r)] + k.poly([(x + 1.1 * r, y + 0.1 * r), (x + 1.1 * r, y + 0.55 * r), (x - 1.1 * r, y + 0.55 * r), (x - 1.1 * r, y + 0.1 * r)]), pc.PFT_NONZERO)
            k.put(_clip(C, k.poly([(x - 2 * r, y - 2 * r), (x + 2 * r, y - 2 * r), (x + 2 * r, y + 0.55 * r), (x - 2 * r, y + 0.55 * r)]), AND), mix(bg, WHITE, 0.32))
    # ground: an upper plate and the pit of the metro in front
    I.box(0, 0, -1.5, w, d, 0.25, deep, top=mix(deep, ink, 0.25))
    pit = 3.1                                                                 # the pit runs along the front edge (large x)
    I.add((0, 0, -1.25, w - pit, d, 0.0), lambda: [I.box(0, 0, -1.25, w - pit, d, 1.25, mix(plate, ink, 0.12), right=mix(wall, ink, 0.22), top=plate), crossing()])      # with what is painted on the ground
    x0 = w - pit

    def tiles():
        for j in range(1, int(d / 0.55)):                                     # tiled wall of the platform
            I.line([(x0 + 0.002, 0.55 * j, -1.25), (x0 + 0.002, 0.55 * j, 0)], 0.5, mix(wall, ink, 0.4))
        for z in (-0.9, -0.55):
            I.line([(x0 + 0.002, 0, z), (x0 + 0.002, d, z)], 0.5, mix(wall, ink, 0.4))
        F([(x0 + 0.003, 0, -0.3), (x0 + 0.003, d, -0.3), (x0 + 0.003, d, -0.14), (x0 + 0.003, 0, -0.14)], a1, False)
        for y in (2.0, 5.8, 10.25):
            F([(x0 + 0.004, y - 0.7, -0.98), (x0 + 0.004, y + 0.7, -0.98), (x0 + 0.004, y + 0.7, -0.5), (x0 + 0.004, y - 0.7, -0.5)], a4 if a4 != WHITE else a1, lw=0.8)
            _sign(I, "METRO", "x", x0 + 0.006, y, -0.9, 0.32, WHITE)
        # platform and rails
        F([(x0, 0, -1.248), (x0 + 0.75, 0, -1.248), (x0 + 0.75, d, -1.248), (x0, d, -1.248)], mix(wall, ink, 0.1), lw=0.7)
        F([(x0 + 0.6, 0, -1.246), (x0 + 0.72, 0, -1.246), (x0 + 0.72, d, -1.246), (x0 + 0.6, d, -1.246)], a2, False)
        for j in range(int(d / 0.42)):
            y = 0.1 + 0.42 * j
            F([(x0 + 1.15, y, -1.247), (x0 + 2.75, y, -1.247), (x0 + 2.75, y + 0.16, -1.247), (x0 + 1.15, y + 0.16, -1.247)], mix(deep, ink, 0.6), False)
        for x in (x0 + 1.4, x0 + 2.5):
            I.line([(x, 0, -1.2), (x, d, -1.2)], 2.6, mix(wall, ink, 0.15))
    I.add((x0, 0, -1.25, x0 + 0.01, d, -0.01), tiles)
    # the train
    ty0, cars = rng.uniform(0.15, 0.35), 2
    tc = rng.choice([a1, a2, a4 if a4 != WHITE else a1])
    for c_ in range(cars):
        y0, L = ty0 + 4.7 * c_, 4.5

        def car(y0=y0, L=L, front=c_ == cars - 1):
            x, z = x0 + 1.05, -1.02
            tw, th = 1.8, 1.7
            for q in range(3):
                I.box(x + 0.15, y0 + 0.35 + 1.5 * q, z - 0.18, tw - 0.3, 0.7, 0.18, ink)
            I.box(x, y0, z, tw, L, th, wall, right=mix(wall, WHITE, 0.25), top=mix(wall, WHITE, 0.5))
            e = x + tw + 0.003
            F([(e, y0, z + 0.12), (e, y0 + L, z + 0.12), (e, y0 + L, z + 0.42), (e, y0, z + 0.42)], tc, lw=0.7)
            F([(e, y0, z + 1.44), (e, y0 + L, z + 1.44), (e, y0 + L, z + 1.56), (e, y0, z + 1.56)], tc, False)
            for q in range(3):
                b = y0 + 0.28 + 1.45 * q
                F([(e + 0.001, b, z + 0.65), (e + 0.001, b + 0.62, z + 0.65), (e + 0.001, b + 0.62, z + 1.3), (e + 0.001, b, z + 1.3)], ink, lw=0.7)
                F([(e + 0.002, b + 0.1, z + 0.65), (e + 0.002, b + 0.25, z + 0.65), (e + 0.002, b + 0.5, z + 1.3), (e + 0.002, b + 0.35, z + 1.3)], mix(glass, ink, 0.45), False)
                if q < 2:
                    for r in (0, 0.29):
                        F([(e + 0.001, b + 0.78 + r, z + 0.12), (e + 0.001, b + 1.05 + r, z + 0.12), (e + 0.001, b + 1.05 + r, z + 1.38), (e + 0.001, b + 0.78 + r, z + 1.38)], tc, lw=0.7)
                        F([(e + 0.002, b + 0.83 + r, z + 0.65), (e + 0.002, b + 1.0 + r, z + 0.65), (e + 0.002, b + 1.0 + r, z + 1.26), (e + 0.002, b + 0.83 + r, z + 1.26)], ink, lw=0.5)
            for q in range(3):
                I.box(x + 0.45, y0 + 0.5 + 1.35 * q, z + th, 0.9, 0.8, 0.12, mix(wall, ink, 0.08))
            if front:
                f = y0 + L + 0.003
                F([(x + 0.15, f, z + 0.75), (x + tw - 0.15, f, z + 0.75), (x + tw - 0.15, f, z + 1.45), (x + 0.15, f, z + 1.45)], ink)
                F([(x + 0.3, f + 0.001, z + 0.75), (x + 0.55, f + 0.001, z + 0.75), (x + 0.95, f + 0.001, z + 1.45), (x + 0.7, f + 0.001, z + 1.45)], mix(glass, ink, 0.4), False)
                F([(x, f, z + 0.12), (x + tw, f, z + 0.12), (x + tw, f, z + 0.42), (x, f, z + 0.42)], tc, lw=0.7)
                for u in (0.28, tw - 0.28):
                    I.disc((x + u, f + 0.002, z + 0.57), 0.1, "y", "#FFF3B8")
        I.add((x0 + 1.05, y0, -1.2, x0 + 2.85, y0 + L, 0.8), car)
    for y in (1.0, 3.6, 4.4, 7.2, 9.9):
        who(x0 + 0.38, y + rng.uniform(-0.2, 0.2), -1.248)

    def steps(x, y, z0, z1, wd, along, n=None, col=None):
        """A flight of steps that rises towards smaller x or y."""
        n = n or max(4, round((z1 - z0) / 0.16))
        run, c = 0.21, col or mix(wall, WHITE, 0.3)

        def f():
            for q in range(n):                                                # from the top step down, the lowest is nearest
                z = z1 - (z1 - z0) * (q + 1) / n
                hh = z - z0 + (z1 - z0) / n
                if along == "y":
                    I.box(x, y + run * q, z0, wd, run, hh, c)
                else:
                    I.box(x + run * q, y, z0, run, wd, hh, c)
            for e in (0, 1):
                if along == "y":
                    P = [(x + wd * e, y, z1 + 0.42), (x + wd * e, y + run * n, z0 + 0.42)]
                    I.line([(x + wd * e, y, z1), P[0], P[1], (x + wd * e, y + run * n, z0)], 1.7, a1)
                else:
                    P = [(x, y + wd * e, z1 + 0.42), (x + run * n, y + wd * e, z0 + 0.42)]
                    I.line([(x, y + wd * e, z1), P[0], P[1], (x + run * n, y + wd * e, z0)], 1.7, a1)
        I.add((x, y, z0, x + wd, y + run * n, z1 + 0.1) if along == "y" else (x, y, z0, x + run * n, y + wd, z1 + 0.1), f)
        return run * n

    def windows(on, m_, a, b, z, h, n, fill=None):
        for q in range(n):
            u0, u1 = a + (b - a) * (q + 0.1) / n, a + (b - a) * (q + 0.9) / n
            pt = (lambda u, v, e=0.0: (u, m_ + e, v)) if on == "y" else (lambda u, v, e=0.0: (m_ + e, u, v))
            g = glass if on == "y" else mix(glass, ink, 0.22)
            F([pt(u0, z), pt(u1, z), pt(u1, z + h), pt(u0, z + h)], g, lw=0.9)
            t_ = u1 - u0
            F([pt(u0 + 0.12 * t_, z, 0.001), pt(u0 + 0.32 * t_, z, 0.001), pt(u0 + 0.7 * t_, z + h, 0.001), pt(u0 + 0.5 * t_, z + h, 0.001)], mix(g, WHITE, 0.5), False)
            if fill:
                fill(pt, u0, u1, z, q)

    def rim(x, y, z, bw, bd, c, floor):
        """Parapet round a flat roof."""
        F([(x, y, z), (x + bw, y, z), (x + bw, y + bd, z), (x, y + bd, z)], mix(c, WHITE, 0.45))
        F([(x + 0.14, y + 0.14, z), (x + bw - 0.14, y + 0.14, z), (x + bw - 0.14, y + bd - 0.14, z), (x + 0.14, y + bd - 0.14, z)], floor, lw=0.8)

    def shoe(pt, u0, u1, z, q):                                               # things on show
        c, um = (a1, a2, a4 if a4 != WHITE else a1)[q % 3], (u0 + u1) / 2
        F([pt(um - 0.25, z + 0.05, 0.002), pt(um + 0.25, z + 0.05, 0.002), pt(um + 0.25, z + 0.3, 0.002), pt(um - 0.25, z + 0.3, 0.002)], mix(wall, ink, 0.2), lw=0.6)
        F([pt(um + p_, z + 0.3 + q_, 0.003) for p_, q_ in ((-0.2, 0.0), (0.22, 0.0), (0.2, 0.09), (0.03, 0.14), (-0.05, 0.26), (-0.2, 0.26))], c, lw=0.7)
    h1, h2, h3 = 1.75, 1.7, 1.5
    B1 = (0.55, 0.55, 6.6, 7.4)                                               # x, y, width, depth
    B2 = (0.55, 0.55, 4.6, 4.7)
    B3 = (0.55, 0.55, 2.7, 2.7)
    deck = rng.choice([a1, a4 if a4 != WHITE else a2, mix(plate, WHITE, 0.2)])

    def first():
        x, y, bw, bd = B1
        I.box(x, y, 0, bw, bd, h1, wall, right=mix(wall, ink, 0.16))
        rim(x, y, h1, bw, bd, wall, mix(plate, WHITE, 0.12))
        windows("y", y + bd + 0.003, x + 0.25, x + 3.1, 0.16, 1.05, 3, shoe)
        windows("x", x + bw + 0.003, y + 0.3, y + 2.9, 0.16, 1.05, 2, shoe)
        F([(x + bw + 0.003, y + 3.3, 0), (x + bw + 0.003, y + 4.5, 0), (x + bw + 0.003, y + 4.5, 1.2), (x + bw + 0.003, y + 3.3, 1.2)], ink)
        F([(x + bw + 0.004, y + 3.42, 0), (x + bw + 0.004, y + 3.86, 0), (x + bw + 0.004, y + 3.86, 1.1), (x + bw + 0.004, y + 3.42, 1.1)], a2, lw=0.7)
        F([(x + bw + 0.004, y + 3.94, 0), (x + bw + 0.004, y + 4.38, 0), (x + bw + 0.004, y + 4.38, 1.1), (x + bw + 0.004, y + 3.94, 1.1)], a2, lw=0.7)
        windows("x", x + bw + 0.003, y + 4.8, y + bd - 0.25, 0.16, 1.05, 2, shoe)
        F([(x + bw + 0.004, y, h1 - 0.34), (x + bw + 0.004, y + bd, h1 - 0.34), (x + bw + 0.004, y + bd, h1 - 0.1), (x + bw + 0.004, y, h1 - 0.1)], a1, lw=0.7)
        F([(x, y + bd + 0.004, h1 - 0.34), (x + bw, y + bd + 0.004, h1 - 0.34), (x + bw, y + bd + 0.004, h1 - 0.1), (x, y + bd + 0.004, h1 - 0.1)], a1, lw=0.7)
        # court on the first roof
        cx0, cy0, cx1, cy1 = x + 4.85, y + 0.35, x + bw - 0.25, y + bd - 0.3
        F([(cx0, cy0, h1 + 0.002), (cx1, cy0, h1 + 0.002), (cx1, cy1, h1 + 0.002), (cx0, cy1, h1 + 0.002)], deck, lw=0.7)
        I.line([(x + 0.3, y + 5.1, h1 + 0.003), (x + 4.6, y + 5.1, h1 + 0.003)], 0.8, WHITE)
    I.add((B1[0], B1[1], 0, B1[0] + B1[2], B1[1] + B1[3], h1), first)

    def second():
        x, y, bw, bd = B2
        I.box(x, y, h1, bw, bd, h2, mix(wall, WHITE, 0.25), right=mix(wall, ink, 0.08))
        rim(x, y, h1 + h2, bw, bd, wall, mix(a2, WHITE, 0.15) if a2 != WHITE else plate)
        windows("y", y + bd + 0.003, x + 0.25, x + bw - 0.25, h1 + 0.2, 0.75, 4)
        windows("x", x + bw + 0.003, y + 0.25, y + bd - 0.25, h1 + 0.2, 0.75, 4)
        nm = rng2.choice(["ARCADE", "RECORDS", "SNEAKERS", "RAMEN BAR", "SKATE CLUB"])
        hh = min(0.42, (bw - 0.7) / _wide(nm.replace(" ", ""), 1.0) * 0.9)
        F([(x + 0.2, y + bd + 0.004, h1 + 1.06), (x + bw - 0.2, y + bd + 0.004, h1 + 1.06), (x + bw - 0.2, y + bd + 0.004, h1 + 1.6), (x + 0.2, y + bd + 0.004, h1 + 1.6)], ink, lw=0.8)
        _sign(I, nm, "y", y + bd + 0.006, x + bw / 2, h1 + 1.33 - hh / 2, hh, a2)
        F([(x + bw + 0.004, y + 0.2, h1 + 1.06), (x + bw + 0.004, y + bd - 0.2, h1 + 1.06), (x + bw + 0.004, y + bd - 0.2, h1 + 1.6), (x + bw + 0.004, y + 0.2, h1 + 1.6)], a1 if a1 != wall else a4, lw=0.8)
        for q in range(9):
            y_ = y + 0.45 + 0.475 * q
            F([(x + bw + 0.006, y_, h1 + 1.1), (x + bw + 0.006, y_ + 0.2, h1 + 1.1), (x + bw + 0.006, y_ + 0.36, h1 + 1.56), (x + bw + 0.006, y_ + 0.16, h1 + 1.56)], WHITE, False)

    class rng2:
        choice = staticmethod(lambda L, r=__import__("random").Random(rng.random()): r.choice(L))
    I.add((B2[0], B2[1], h1, B2[0] + B2[2], B2[1] + B2[3], h1 + h2), second)

    def third():
        x, y, bw, bd = B3
        z = h1 + h2
        I.box(x, y, z, bw, bd, h3, a4 if a4 != WHITE else a1)
        rim(x, y, z + h3, bw, bd, wall, mix(wall, ink, 0.12))
        windows("y", y + bd + 0.003, x + 0.2, x + bw - 0.2, z + 0.25, 0.9, 2)
        windows("x", x + bw + 0.003, y + 0.2, y + bd - 0.2, z + 0.25, 0.9, 2)
    I.add((B3[0], B3[1], h1 + h2, B3[0] + B3[2], B3[1] + B3[3], h1 + h2 + h3), third)
    zt = h1 + h2 + h3
    # something giant on the very top
    giant = rng.choice(["can", "tape", "mic", "ball"])
    gx, gy = B3[0] + 1.35, B3[1] + 1.35

    def hero():
        c = a1
        if giant == "can":
            I.tube((gx, gy, zt), 0.8, 1.7, "z", c, bands=7)
            I.tube((gx, gy, zt + 0.55), 0.803, 0.6, "z", WHITE, cap=WHITE, bands=7)
            I.tube((gx, gy, zt + 1.15), 0.8, 0.55, "z", c, bands=7)
            _lathe(I, gx, gy, zt + 1.7, [(0.8, 0.0), (0.76, 0.1), (0.5, 0.26), (0.34, 0.3)], mix(wall, ink, 0.1))
            I.tube((gx, gy, zt + 2.0), 0.24, 0.32, "z", a2)
        elif giant == "tape":
            I.box(gx - 1.15, gy - 0.2, zt + 0.0, 2.3, 0.5, 1.55, ink)
            f = gy + 0.303
            F([(gx - 0.98, f, zt + 0.38), (gx + 0.98, f, zt + 0.38), (gx + 0.98, f, zt + 1.42), (gx - 0.98, f, zt + 1.42)], "#FFF4E2")
            for q, col in enumerate((a1, a2, a4 if a4 != WHITE else a3)):
                F([(gx - 0.98, f + 0.001, zt + 0.52 + 0.15 * q), (gx + 0.98, f + 0.001, zt + 0.52 + 0.15 * q), (gx + 0.98, f + 0.001, zt + 0.67 + 0.15 * q), (gx - 0.98, f + 0.001, zt + 0.67 + 0.15 * q)], col, False)
            F([(gx - 0.66, f + 0.002, zt + 0.55), (gx + 0.66, f + 0.002, zt + 0.55), (gx + 0.66, f + 0.002, zt + 0.99), (gx - 0.66, f + 0.002, zt + 0.99)], ink)
            for q in (-0.4, 0.4):
                I.disc((gx + q, f + 0.003, zt + 0.77), 0.17, "y", WHITE)
                I.disc((gx + q, f + 0.004, zt + 0.77), 0.08, "y", ink, False)
        elif giant == "mic":
            I.tube((gx, gy, zt), 0.7, 0.16, "z", ink)
            I.tube((gx, gy, zt + 0.16), 0.13, 0.9, "z", mix(wall, ink, 0.2))
            I.tube((gx, gy, zt + 0.95), 0.46, 0.22, "z", c, r2=0.6)
            I.blob([(gx, gy, zt + 1.7, 0.66)], mix(wall, ink, 0.08))
            u, v = I.p(gx, gy, zt + 1.7)
            r_ = 0.66 * 1.2247 * s
            C = _off(k.ell(u, v, r_), -0.06 * r_ * k.U, pc.JT_ROUND)
            for q in range(-4, 5):
                for sg in (-1, 1):
                    L = [(u + (q * 0.26 + 0.7 * sg * t) * r_, v + t * r_) for t in (-1.2, 1.2)]
                    k.put(_clip(pen(k, L, I.lw * 0.9), C, AND), mix(wall, ink, 0.55))
            k.put(_clip(pen(k, [(u - r_, v + 0.25 * r_), (u + r_, v + 0.25 * r_)], 0.16 * r_, False, False), k.ell(u, v, r_), AND), c)
        else:
            I.tube((gx, gy, zt), 0.62, 0.22, "z", ink)
            I.blob([(gx, gy, zt + 1.15, 1.0)], "#F0803A")
            u, v = I.p(gx, gy, zt + 1.15)
            r_ = s * 1.2247
            C = k.ell(u, v, r_, r_)
            for L in ([(u - r_, v), (u, v + 0.28 * r_), (u + r_, v)], [(u, v - r_), (u - 0.2 * r_, v), (u, v + r_)], [(u - 0.78 * r_, v - 0.7 * r_), (u - 0.45 * r_, v), (u - 0.72 * r_, v + 0.72 * r_)], [(u + 0.78 * r_, v - 0.7 * r_), (u + 0.4 * r_, v), (u + 0.72 * r_, v + 0.72 * r_)]):
                k.put(_clip(pen(k, smooth(L, False, 16), I.lw * 2.4), _off(C, -0.1 * r_ * k.U, pc.JT_ROUND) or C, AND), ink)
    I.add((B3[0], B3[1], zt, B3[0] + B3[2], B3[1] + B3[3], zt + 2.2), hero)
    # stairs: street to first roof, first to second
    steps(B1[0] + 3.5, B1[1] + B1[3], 0, h1, 1.5, "y")
    steps(B2[0] + B2[2], B2[1] + 2.0, h1, h1 + h2, 0.9, "x", 8)
    # second roof: turntable, speakers, tables
    z2 = h1 + h2

    def deck2():
        x, y = B2[0] + 3.35, B2[1] + 0.6
        I.box(x, y, z2, 0.95, 1.5, 0.5, ink)
        for q in (0.4, 1.1):
            I.disc((x + 0.47, y + q, z2 + 0.502), 0.3, "z", "#2A2430", lw=0.7)
            I.disc((x + 0.47, y + q, z2 + 0.504), 0.1, "z", a1, lw=0.6)
    I.add((B2[0] + 3.35, B2[1] + 0.6, z2, B2[0] + 4.3, B2[1] + 2.1, z2 + 0.5), deck2)
    who(B2[0] + 3.1, B2[1] + 1.3, z2, "up")
    for q in range(2):
        def speaker(x=B2[0] + 0.35 + 1.05 * q, y=B2[1] + 3.0):
            I.box(x, y, z2, 0.75, 0.6, 1.25, ink)
            for v, r_ in ((0.36, 0.26), (0.9, 0.17)):
                I.disc((x + 0.375, y + 0.603, z2 + v), r_, "y", a2, lw=0.8)
                I.disc((x + 0.375, y + 0.604, z2 + v), r_ * 0.5, "y", ink, False)
        I.add((B2[0] + 0.35 + 1.05 * q, B2[1] + 3.0, z2, B2[0] + 1.1 + 1.05 * q, B2[1] + 3.6, z2 + 1.25), speaker)
    for x, y in ((2.7, 3.9), (3.5, 3.4), (4.0, 4.1), (3.2, 4.2)):
        who(B2[0] + x, B2[1] + y, z2, rng.choice(["up", "up", "point", "walk"]))
    # first roof: hoop and players
    hx, hy = B1[0] + 5.6, B1[1] + 0.55

    def hoop():
        I.box(hx - 0.06, hy - 0.06, h1, 0.12, 0.12, 1.5, ink)
        I.box(hx - 0.5, hy + 0.06, h1 + 1.15, 1.0, 0.06, 0.7, WHITE)
        F([(hx - 0.2, hy + 0.123, h1 + 1.28), (hx + 0.2, hy + 0.123, h1 + 1.28), (hx + 0.2, hy + 0.123, h1 + 1.56), (hx - 0.2, hy + 0.123, h1 + 1.56)], a1, lw=0.7)
        F([(hx - 0.13, hy + 0.124, h1 + 1.34), (hx + 0.13, hy + 0.124, h1 + 1.34), (hx + 0.13, hy + 0.124, h1 + 1.5), (hx - 0.13, hy + 0.124, h1 + 1.5)], WHITE, False)
        C = [(hx + 0.19 * math.cos(TAU * i / 30), hy + 0.33 + 0.19 * math.sin(TAU * i / 30), h1 + 1.27) for i in range(31)]
        for i in range(0, 30, 3):
            I.line([C[i], (hx + 0.1 * math.cos(TAU * i / 30), hy + 0.33 + 0.1 * math.sin(TAU * i / 30), h1 + 0.95)], 0.7, WHITE)
        I.line(C, 2.6, "#E8432E")
    I.add((hx - 0.5, hy - 0.06, h1, hx + 0.5, hy + 0.55, h1 + 1.85), hoop)

    def lines():
        z = h1 + 0.004
        I.line([(hx - 0.45, hy - 0.1, z), (hx - 0.45, hy + 1.7, z), (hx + 0.45, hy + 1.7, z), (hx + 0.45, hy - 0.1, z)], 1.2, WHITE)
        I.line([(hx + 0.45 * math.cos(math.pi * i / 20), hy + 1.7 + 0.45 * math.sin(math.pi * i / 20), z) for i in range(21)], 1.2, WHITE)
        I.line([(hx - 0.7, hy + 4.0, z), (hx + 0.72, hy + 4.0, z)], 1.2, WHITE)
        I.line([(hx + 0.4 * math.cos(TAU * i / 40), hy + 4.0 + 0.4 * math.sin(TAU * i / 40), z) for i in range(41)], 1.2, WHITE)
    I.add((B1[0] + 4.85, B1[1] + 0.35, h1 + 0.001, B1[0] + B1[2], B1[1] + B1[3], h1 + 0.005), lines)
    for x, y, p_ in ((5.35, 1.7, "up"), (6.0, 2.6, "up"), (5.4, 3.4, "walk"), (6.1, 5.4, "point")):
        who(B1[0] + x, B1[1] + y, h1, p_)
    for q in range(2):                                                        # tables with parasols
        px, py = B1[0] + 1.1 + 1.55 * q, B1[1] + 6.3

        def table(px=px, py=py, c=(a1, a2)[q]):
            I.tube((px, py, h1), 0.27, 0.32, "z", WHITE)
            I.line([(px, py, h1), (px, py, h1 + 1.15)], 2.0)
            R = [(px + 0.7 * math.cos(TAU * (j + 0.25) / 8), py + 0.7 * math.sin(TAU * (j + 0.25) / 8), h1 + 0.95) for j in range(8)]
            for j in sorted(range(8), key=lambda j: math.cos(TAU * (j + 0.75) / 8 - math.pi / 4)):
                F([R[j], R[(j + 1) % 8], (px, py, h1 + 1.33)], c if j % 2 else WHITE, lw=0.6)
        I.add((px - 0.5, py - 0.5, h1, px + 0.5, py + 0.5, h1 + 1.35), table)
        who(px + 0.75, py + 0.45, h1)
    # street: machines, scooters, trees, people
    def booth():
        x, y = 0.8, d - 2.1
        for q, c in enumerate((a1, a2, a4 if a4 != WHITE else a3)):
            I.box(x + 0.72 * q, y, 0, 0.68, 0.6, 1.25, c)
            F([(x + 0.72 * q + 0.08, y + 0.603, 0.42), (x + 0.72 * q + 0.6, y + 0.603, 0.42), (x + 0.72 * q + 0.6, y + 0.603, 1.12), (x + 0.72 * q + 0.08, y + 0.603, 1.12)], glass, lw=0.7)
            for i in range(3):
                for j in range(3):
                    F([(x + 0.72 * q + 0.14 + 0.15 * i, y + 0.604, 0.5 + 0.2 * j), (x + 0.72 * q + 0.23 + 0.15 * i, y + 0.604, 0.5 + 0.2 * j), (x + 0.72 * q + 0.23 + 0.15 * i, y + 0.604, 0.64 + 0.2 * j), (x + 0.72 * q + 0.14 + 0.15 * i, y + 0.604, 0.64 + 0.2 * j)], (a1, a2, ink)[(i + j) % 3], False)
            F([(x + 0.72 * q + 0.12, y + 0.603, 0.1), (x + 0.72 * q + 0.56, y + 0.603, 0.1), (x + 0.72 * q + 0.56, y + 0.603, 0.28), (x + 0.72 * q + 0.12, y + 0.603, 0.28)], ink, False)
    I.add((0.8, d - 2.1, 0, 2.95, d - 1.5, 1.25), booth)
    pl = (ink, mix(a2, "#A8623A", 0.6), "#2FA36B", "#1F7A55")
    _palm(I, rng, 0.45, d - 0.6, 2.6, pl)
    _palm(I, rng, x0 - 0.45, 0.4, 2.8, pl)
    _palm(I, rng, x0 - 0.45, d - 0.5, 2.6, pl)

    def crossing():
        for q in range(7):
            F([(3.9 + 0.42 * q, d - 0.75, 0.003), (4.12 + 0.42 * q, d - 0.75, 0.003), (4.12 + 0.42 * q, d - 0.05, 0.003), (3.9 + 0.42 * q, d - 0.05, 0.003)], WHITE, False)
        I.line([(x0 - 0.14, 0.05, 0.004), (x0 - 0.14, d - 0.05, 0.004)], 3.4, a2)
        for j in range(1, 6):
            I.line([(0, d * j / 6, 0.002), (x0, d * j / 6, 0.002)], 0.5, mix(plate, ink, 0.2))
            I.line([(x0 * j / 6, 0, 0.002), (x0 * j / 6, d, 0.002)], 0.5, mix(plate, ink, 0.2))
    for x, y in ((3.4, d - 1.0), (6.9, d - 1.4), (7.4, 4.6), (7.45, 7.2), (5.9, d - 0.6), (1.5, d - 1.0), (7.4, 2.4), (6.4, d - 2.1)):
        who(x + rng.uniform(-0.1, 0.1), y + rng.uniform(-0.1, 0.1))
    for y in (1.6, 6.0, 9.6):                                                 # rail and lamps at the edge of the pit
        def lamp(y=y):
            I.line([(x0 - 0.3, y, 0), (x0 - 0.3, y, 1.9)], 2.6)
            I.tube((x0 - 0.3, y, 1.9), 0.17, 0.2, "z", "#FFF3B8")
        I.add((x0 - 0.42, y - 0.1, 0, x0 - 0.2, y + 0.1, 2.1), lamp)
    I.flush()
    seal(doc, W, H)
    nm = {"can": "Spray Can", "tape": "Cassette", "mic": "Microphone", "ball": "Basketball"}[giant]
    title = "Isometric City Block With Metro Station, Rooftop Basketball Court, Shops And A Giant %s, Street Culture Illustration" % nm
    return doc, _out("metro_block", "Metro Block With Giant %s" % nm, title, ["Isometric Metro Station Block", "Street Culture Illustration", "Rooftop Party And Court"], "A stepped building with shops, a rooftop court and a party stands above a metro train, with a giant %s on top." % nm.lower(),
                     ["isometric", "metro", "subway", "train", "city", "street culture", "basketball", "rooftop", "party", "shop", "building", "people", nm.lower()], [plate, a1, a2, wall], bg)


STYLES = {"metro_block": "City block above the metro (isometric)", "art_studio": "Painters' studio (isometric)"}
GENERATORS = {k: globals()[k] for k in STYLES}
