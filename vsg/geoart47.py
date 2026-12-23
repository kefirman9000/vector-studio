"""Pieces for the holiday rooms (geoart44) and the fairground behind the shaded clown (geoart29). Own designs."""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart20 import _merge, _star
from .geoart27 import _soft

#        gap, whites, ink, plants, water, room walls (7), bright things (5), window, name
XMAS = [("#1F3A34", "#FFF6E8", "#1A2430", "#2F7A54", "#A8DCF0", ["#C8484A", "#3F8A6A", "#F2C98A", "#8FB8C8", "#E89A80", "#5A7AA0", "#F0E0C4"], ["#D8303A", "#2F6FB0", "#F7C23A", "#1F8A5A", "#A0508A"], "#CFEAF6", "Christmas"), ("#5A1E2A", "#FFF8F0", "#2E1218", "#3F8A5A", "#B4E0F0", ["#E8B0A8", "#F4D8A8", "#A8CCB8", "#D8605A", "#B8C8E0", "#4F8A78", "#F7EAD8"], ["#C82838", "#3F7FB8", "#F2B830", "#2F8A5A", "#C86A9A"], "#D8EEF8", "Christmas")]
SPOOKY = [("#1A1030", "#EDE6FA", "#140A24", "#4A7A4A", "#5A6AC0", ["#6A4A9A", "#D8703A", "#4A3F7A", "#8A3F6A", "#3F6A7A", "#C89A4A", "#5A5A8A"], ["#F2702E", "#7A5FE0", "#FFC83A", "#6ACB5A", "#E0407A"], "#FFD25A", "Halloween"), ("#3A1E2E", "#FFF0DC", "#20101A", "#7A8A3F", "#6A7AB0", ["#E8903A", "#7A4A7A", "#C8502E", "#F2C878", "#5A4A6A", "#A83A4A", "#6A7A6A"], ["#E8562A", "#6A4AA8", "#FFC23A", "#5A9A4A", "#C8325A"], "#FFE07A", "Halloween")]
LOVE = [("#7A1E44", "#FFF6F2", "#3A1024", "#5FA880", "#B8E0F0", ["#F7A8B8", "#F27A92", "#FFD0C4", "#D86A9A", "#F7C8A0", "#C890C8", "#FFE4E0"], ["#E82E50", "#6F8FD8", "#FFC24A", "#4FA88A", "#B04AA0"], "#FFF0D8", "Valentine"), ("#4A2A5A", "#FFF4F8", "#2A1434", "#6AA88A", "#C0DCF4", ["#E8A0C8", "#C8A8E8", "#F7B8B0", "#9A8AD0", "#F2D0E0", "#E87A9A", "#FFDCC0"], ["#E83A6A", "#7A6AD8", "#FFC85A", "#5AB09A", "#D858A8"], "#FFF4E0", "Valentine")]

HEART = [(16 * math.sin(t) ** 3 / 16, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in (TAU * i / 48 for i in range(48))]


def holiday_rooms(ns, D, h, what):
    """Rooms for one holiday, what hangs on every wall, and the names of the rooms."""
    k, I, F, B, add, folk, acc, ink, v, ch, rng = ns.k, ns.I, ns.F, ns.B, ns.add, ns.folk, ns.acc, ns.ink, ns.v, ns.ch, ns.rng
    sh, lt, wood, stack, flat, lawn, water, glass, white, s = ns.sh, ns.lt, ns.wood, ns.stack, ns.flat, ns.lawn, ns.water, ns.glass, ns.walk, ns.s
    a1, a2, a3, a4, a5 = acc
    red = "#D8303A"
    heart = lambda a, b, r: [(a + p * r, b + q * r) for p, q in HEART]

    def wall_heart(r, w, a, q, g, c, e=0.007, lw=0.7):
        r.on.append(lambda: F([r.P(w, p, b, e) for p, b in heart(a, q, g)], c, lw > 0, lw or 1))

    def pic3(r, a, b, q, size, parts, tall):
        r.pic(a, b, q, size, lambda T, L, C: stack(parts(T, L, C)), tall)

    def fire(r, w, a, hang=None):
        """A brick fireplace against wall w around a."""
        x0, y0 = (r.x + a - 0.6, r.y) if w == "y" else (r.x, r.y + a - 0.6)
        wd, dp = (1.2, 0.35) if w == "y" else (0.35, 1.2)
        ns.solid(x0, y0, r.z, wd, dp, 1.15, "#B8604A")
        ns.solid(x0 - 0.06, y0 - 0.0, r.z + 1.15, wd + (0.12 if w == "y" else 0.12), dp + 0.08, 0.1, white)

        def front():
            e = 0.353
            R = lambda u0, q0, u1, q1, c, g=0.0, lw=0.7: F([r.P(w, u0, q0, e + g), r.P(w, u1, q0, e + g), r.P(w, u1, q1, e + g), r.P(w, u0, q1, e + g)], c, lw > 0, lw or 1)
            for i in range(5):
                for j in range(4):
                    u = a - 0.58 + 0.3 * j + 0.12 * (i % 2)
                    R(u, 0.06 + 0.22 * i, min(a + 0.58, u + 0.22), 0.2 + 0.22 * i, "#D07A5E", 0.001, 0)
            R(a - 0.4, 0.0, a + 0.4, 0.75, "#2A1418", 0.002)
            for g, c, hh in ((0.28, "#FF7A2E", 0.55), (0.18, "#FFB62E", 0.4), (0.09, "#FFF0A0", 0.24)):
                F([r.P(w, a + p * g, 0.05 + q * hh, e + 0.004) for p, q in smooth([(-1, 0), (-0.8, 0.45), (-0.35, 0.4), (-0.1, 1.0), (0.3, 0.55), (0.7, 0.7), (1, 0)], True, 5)], c, False)
            if hang:
                for i in range(3):                                            # stockings
                    u = a - 0.36 + 0.36 * i
                    F([r.P(w, u + p, 1.14 - q, e + 0.02) for p, q in ((-0.08, 0), (0.08, 0), (0.08, 0.26), (0.17, 0.34), (0.12, 0.42), (-0.08, 0.38))], (red, a4, a2)[i], lw=0.7)
                    R(u - 0.1, 1.06, u + 0.1, 1.15, WHITE, 0.022)
        if w == "y":
            add(x0, y0 + dp + 0.0005, r.z, x0 + wd, y0 + dp + 0.001, r.z + 1.1, front)
        else:
            add(x0 + dp + 0.0005, y0, r.z, x0 + dp + 0.001, y0 + wd, r.z + 1.1, front)

    # ================================================================ Christmas
    def fir(r, a, b, H_=2.05, star=True):
        def dr(T, L, C):
            stack([(T([(-0.09, 0), (0.09, 0), (0.09, 0.3), (-0.09, 0.3)]), "#7A4828"), (T([(-0.26, 0), (0.26, 0), (0.2, 0.22), (-0.2, 0.22)]), red)])
            g = "#1F7A4E"
            for i in range(4):
                w, b0, hh = 0.8 - 0.17 * i, 0.26 + 0.42 * i, 0.72 - 0.05 * i
                n = 5
                E = [(0, b0 + hh)] + [(w * (1 - j / n), b0 - (0.06 if j % 2 else 0) + 0.07 * abs(1 - j / n)) for j in range(2 * n + 1)]
                A = T(E)
                stack([(A, mix(g, WHITE, 0.06 * i))])
                P = [(w * 0.8 * (2 * j / 10 - 1), b0 + 0.13 + 0.08 * (2 * j / 10 - 1) ** 2) for j in range(11)]
                S_ = _clip(L(P, 0.035, 4), A, AND)
                if S_:
                    k.put(S_, "#FFD23F")
                for j in range(1, 10, 2):
                    stack([(C(P[j][0], P[j][1] + 0.1, 0.055), (red, "#FFD23F", a2, a5, WHITE)[(i + j) % 5])], 0.4)
            if star:
                stack([(T([(p, 2.1 - q) for p, q in _star(0, 0, 0.2, 5, 0.5)]), "#FFD23F")])
        r.pic(a, b, 0, H_ / 2.05, dr, H_)

    def presents(r, spots):
        for i, (a, b) in enumerate(spots):
            c = acc[i % 5]
            ns.gift(r.x + a, r.y + b, c, WHITE if i % 2 or c == a3 else a3, v(0.28, 0.4), v(0.22, 0.38), r.z)

    def treeroom(r):
        r.planks()
        r.rug(0.7, 1.0, 2.3, 2.1, red, WHITE)
        fire(r, "x", 1.9, True)
        r.window("y", 2.2, 1.0, 0.95, 0.9, night=True)
        fir(r, 1.35, 0.75)
        presents(r, ((0.75, 1.15), (1.2, 1.3), (1.75, 1.05), (2.1, 0.75)))
        r.p(1.5, 2.2, "sit", -0.2, kid=True, h=1.3, hold="gift")
        r.p(2.3, 1.9, "cheer", kid=True, h=1.3)
        r.p(2.9, 1.2, "photo")
        r.p(1.0, 3.0, "drink")
        r.cat(2.3, 2.9)

    def chimney(r):
        r.planks()
        fire(r, "y", 1.7)
        r.window("x", 1.3, 1.0, 1.0, 0.95, night=True)
        r.p(1.7, 0.8, "walk", h=1.45, top=red, legs=red, wear="tee", hat="santa", hatc=red, beard="#FFFFFF", style="bald", shoe=ink)
        pic3(r, 0.95, 0.95, 0, 0.85, lambda T, L, C: [(T(smooth([(-0.42, 0.0), (0.42, 0.0), (0.5, 0.4), (0.24, 0.78), (0.3, 0.98), (-0.3, 0.98), (-0.22, 0.78), (-0.5, 0.4)], True, 5)), "#A8703E"), (T([(-0.24, 0.74), (0.24, 0.74), (0.24, 0.82), (-0.24, 0.82)]), a3), (T([(-0.24, 0.98), (0.02, 0.98), (0.02, 1.2), (-0.24, 1.2)]), a2), (C(0.16, 1.06, 0.12), a5)], 1.1)
        r.rug(1.0, 1.3, 1.7, 1.2, a4, red)
        r.b(2.7, 2.0, 0, 0.8, 0.2, 0.95, a2)
        r.b(2.7, 2.2, 0, 0.8, 0.5, 0.4, a2)
        r.p(2.9, 3.05, "photo", kid=True, h=1.3, f=-1)
        r.tube(0.6, 2.4, 0, 0.07, 0.5, wood)
        r.tube(0.6, 2.4, 0.5, 0.35, 0.05, white)
        for i, (a, b) in enumerate(((0.5, 2.3), (0.7, 2.35), (0.6, 2.55))):
            r.tube(a, b, 0.55, 0.09, 0.05, ("#C88A4A", "#C88A4A", WHITE)[i])
        fir(r, 3.1, 0.55, 1.5)
        r.cat(1.6, 2.9)

    def elves(r):
        r.check(sh(r.fl, 0.12), 6)
        r.shelf("y", 0.3, 1.7, 1.0, 2, 0.28)
        r.rect("y", 2.1, 1.0, 3.2, 1.9, wood)
        for i in range(5):
            r.on.append(lambda i=i: I.line([r.P("y", 2.25 + 0.2 * i, 1.8, 0.01), r.P("y", 2.25 + 0.2 * i, 1.2 + 0.1 * (i % 3), 0.01)], 3.2, (mix(ink, WHITE, 0.5), red, a2)[i % 3]))
        r.table(0.5, 0.45, 2.6, 0.7, 0.5)

        def train(T, L, C):
            stack([(T([(-0.3, 0.1), (0.3, 0.1), (0.3, 0.3), (0.05, 0.3), (0.05, 0.48), (-0.3, 0.48)]), red), (T([(0.14, 0.3), (0.24, 0.3), (0.26, 0.46), (0.12, 0.46)]), a2)] + [(C(e, 0.08, 0.08), a3) for e in (-0.2, 0.02, 0.22)])
        r.pic(1.0, 0.85, 0.5, 1, train, 0.5)
        pic3(r, 1.7, 0.85, 0.5, 0.5, lambda T, L, C: [(C(-0.2, 1.08, 0.12), "#B87A4A"), (C(0.2, 1.08, 0.12), "#B87A4A"), (C(0, 0.42, 0.34, 0.36), "#B87A4A"), (C(0, 0.88, 0.28, 0.25), "#B87A4A"), (C(0, 0.8, 0.12, 0.09), "#F0D0A0")], 0.6)
        r.b(2.3, 0.65, 0.5, 0.26, 0.26, 0.26, a5)
        g = "#2F9A5A"
        for a, b, act, hold in ((0.9, 1.55, "point", None), (1.9, 1.5, "hold", "gift"), (2.8, 1.6, "sweep", None), (1.2, 2.6, "carry", "gift"), (2.3, 2.6, "cheer", None)):
            r.p(a, b, act, kid=True, h=1.45, top=(g, red)[int(a * 10) % 2], legs=(red, g)[int(a * 10) % 2], wear="tee", hat="santa", hatc=(g, red)[int(a * 10) % 2], hold=hold)
        presents(r, ((0.2, 2.6), (0.2, 3.0), (0.55, 3.0), (3.0, 2.7), (3.05, 3.1)))

    def ginger(r):
        r.check(red if luminance(r.fl) > 0.4 else WHITE, 9)
        r.tiles("y", lt(r.c, 0.35), 18, 1.6)
        r.b(0.2, 0.1, 0, 0.9, 0.65, 0.95, white)
        r.on.append(lambda: None)
        add(r.x + 0.2, r.y + 0.751, r.z + 0.1, r.x + 1.1, r.y + 0.752, r.z + 0.9, lambda: (F([(r.x + 0.3, r.y + 0.753, r.z + 0.15), (r.x + 1.0, r.y + 0.753, r.z + 0.15), (r.x + 1.0, r.y + 0.753, r.z + 0.65), (r.x + 0.3, r.y + 0.753, r.z + 0.65)], "#FFA83A"), I.line([(r.x + 0.35, r.y + 0.76, r.z + 0.75), (r.x + 0.95, r.y + 0.76, r.z + 0.75)], 2.0)))
        r.b(1.2, 0.1, 0, 2.2, 0.6, 0.72, a4, lt(wood, 0.2))
        for i in range(6):
            r.tube(1.4 + 0.35 * i, 0.4, 0.72, 0.08, 0.12 + 0.05 * (i % 3), acc[i % 5])
        r.table(1.0, 1.55, 1.7, 1.1, 0.5)

        def house(T, L, C):
            gb = "#C8824A"
            stack([(T([(-0.42, 0), (0.42, 0), (0.42, 0.5), (0, 0.95), (-0.42, 0.5)]), gb), (T([(-0.13, 0), (0.13, 0), (0.13, 0.32), (0, 0.42), (-0.13, 0.32)]), red), (L([(-0.56, 0.42), (0, 1.02), (0.56, 0.42)], 0.13), WHITE)])
            for i, (a, b) in enumerate(((-0.28, 0.3), (0.28, 0.3), (0, 0.65), (-0.3, 0.1), (0.3, 0.1), (-0.4, 0.62), (0.4, 0.62), (-0.2, 0.84), (0.2, 0.84))):
                k.put(C(a, b, 0.05), (a2, a3, red, a4, a5)[i % 5])
        r.pic(1.85, 2.05, 0.5, 1.0, house, 1.0)
        for a, b in ((1.25, 2.4), (1.5, 2.45), (2.35, 2.4)):
            r.tube(a, b, 0.5, 0.08, 0.04, "#C8824A")
        r.p(0.7, 2.0, "point", hat="chef", wear="vest", top=WHITE)
        r.p(3.05, 1.9, "hold", hold="tray", hat="chef", wear="vest", top=WHITE, f=-1)
        r.p(1.9, 3.05, "cheer", kid=True, h=1.3)

    def carols(r):
        r.planks()
        r.window("x", 1.2, 0.95, 1.2, 1.0, night=True)
        r.rug(0.8, 1.5, 2.3, 1.5, a2, a3)
        r.b(0.4, 0.2, 0, 1.4, 0.4, 1.05, "#3A2430")
        r.b(0.4, 0.6, 0.5, 1.4, 0.24, 0.08, "#3A2430")
        add(r.x + 0.45, r.y + 0.62, r.z + 0.581, r.x + 1.75, r.y + 0.82, r.z + 0.582, lambda: (F([(r.x + 0.45, r.y + 0.63, r.z + 0.583), (r.x + 1.75, r.y + 0.63, r.z + 0.583), (r.x + 1.75, r.y + 0.82, r.z + 0.583), (r.x + 0.45, r.y + 0.82, r.z + 0.583)], WHITE, lw=0.5), [F([(r.x + 0.53 + 0.11 * i, r.y + 0.63, r.z + 0.584), (r.x + 0.59 + 0.11 * i, r.y + 0.63, r.z + 0.584), (r.x + 0.59 + 0.11 * i, r.y + 0.74, r.z + 0.584), (r.x + 0.53 + 0.11 * i, r.y + 0.74, r.z + 0.584)], ink, False) for i in range(11)]))
        r.p(1.1, 1.15, "hold", f=1)
        for i in range(5):
            r.p(0.9 + 0.5 * i, 2.35 + 0.12 * (i % 2), "read" if i % 2 == 0 else "sing", hat="santa", wear="coat", top=(red, a4)[i % 2], kid=i == 4)
        fir(r, 2.8, 0.7, 1.75)
        presents(r, ((2.2, 0.9), (2.95, 1.15)))
        r.pic(2.1, 1.6, 1.0, 1.0, lambda T, L, C: [(k.put(C(a, b, 0.055, 0.045), ink), k.put(L([(a + 0.045, b), (a + 0.045, b + 0.24)], 0.025), ink)) for a, b in ((0, 0), (0.3, 0.2), (-0.3, 0.28))], 0.6)

    def wrapping(r):
        r.planks()
        r.shelf("x", 0.4, 1.8, 0, 3)
        r.table(0.7, 0.4, 2.2, 0.8, 0.52, white)
        ns.gift(r.x + 1.5, r.y + 0.6, red, WHITE, 0.45, 0.35, r.z + 0.52)
        for i in range(4):
            add(r.x + 2.3 + 0.11 * i, r.y + 0.45, r.z + 0.52, r.x + 2.4 + 0.11 * i, r.y + 1.1, r.z + 0.63, lambda i=i: I.tube((r.x + 2.35 + 0.11 * i, r.y + 0.45, r.z + 0.58), 0.055, 0.65, "y", (red, a3, a4, a2)[i]))
        r.p(1.1, 1.65, "hold", hat="santa")
        r.p(2.2, 1.6, "point", hold=None)
        for lv, spots in ((0, ((2.4, 2.2), (2.85, 2.2), (2.4, 2.65), (2.85, 2.65), (1.95, 2.7))), (1, ((2.5, 2.3), (2.9, 2.55))), (2, ((2.7, 2.42),))):
            for i, (a, b) in enumerate(spots):
                c = acc[(i * 2 + lv) % 5]
                ns.gift(r.x + a, r.y + b, c, WHITE if c != WHITE else red, 0.42, 0.34, r.z + 0.34 * lv)
        r.p(0.7, 2.7, "carry", hold="gift")
        r.p(1.5, 3.1, "carry", hold="gift", kid=True, h=1.35)
        r.cat(1.3, 2.4)

    def stable(r):
        r.planks()
        for i in range(7):
            r.rect("y", 0.06 + 0.5 * i, 0.14, 0.12 + 0.5 * i, h, sh(wood, 0.2), 0.003, 0)
            r.rect("x", 0.06 + 0.5 * i, 0.14, 0.12 + 0.5 * i, h, sh(wood, 0.2), 0.003, 0)
        r.window("y", 1.2, 1.0, 1.0, 0.9, night=True)
        for i, (a, b) in enumerate(((0.9, 1.0), (2.1, 0.9), (1.3, 2.0))):
            ns.stag(r.x + a, r.y + b, r.z, f=I.way if i != 1 else -I.way, nose=i == 0)
        for a, b, q in ((2.6, 0.3, 0), (3.0, 0.75, 0), (2.7, 0.4, 0.36)):
            r.b(a, b, q, 0.55, 0.42, 0.36, "#E8C060")
        r.p(2.6, 1.8, "hold", hold="ice" if False else None, hat="santa", hatc="#2F9A5A", top="#2F9A5A", legs=red, wear="tee", kid=True, h=1.45, f=-1)
        r.p(2.2, 2.9, "sweep", hat="santa", hatc="#2F9A5A", top=red, legs="#2F9A5A", wear="tee", kid=True, h=1.45)
        r.b(0.4, 2.7, 0, 0.8, 0.4, 0.3, wood, "#F2703A")

    def snowroom(r):
        r.fl = "#FFFFFF"
        for w in ("y", "x"):
            r.rect(w, 0, 0.14, D, h, "#2A3A78", 0.002, 0)
            for i in range(18):
                r.disc(w, 0.15 + (i * 0.83) % 3.3, 0.35 + (i * 0.59) % 1.8, 0.03 + 0.012 * (i % 3), WHITE, 0.005, 0)
        ns.snowman(r.x + 1.0, r.y + 1.0, 1.25, r.z)
        ns.snowman(r.x + 2.4, r.y + 1.5, 0.9, r.z)
        r.p(1.7, 1.2, "point", kid=True, h=1.35)
        r.p(2.0, 2.4, "cheer", kid=True, h=1.35)
        r.p(1.0, 2.5, "jump")
        fir(r, 2.7, 0.6, 1.8)
        fir(r, 0.5, 3.0, 1.0, False)
        ns.dog(r.x + 2.9, r.y + 2.7, r.z)

    # ================================================================ Halloween
    def cauldron(r):
        r.planks()
        r.shelf("x", 0.4, 1.9, 0.0, 3)
        r.rect("y", 0.3, 1.25, 1.9, 1.32, wood)
        for i in range(6):
            a, c, g = 0.45 + 0.26 * i, ("#8AE05A", a1, a2, a5, a3)[i % 5], i % 3
            r.on.append(lambda a=a, c=c, g=g: (F([r.P("y", a + p, 1.32 + q, 0.02) for p, q in smooth([(-0.09, 0.0), (0.09, 0.0), (0.1, 0.16), (0.035, 0.24), (0.035, 0.34 + 0.05 * g), (-0.035, 0.34 + 0.05 * g), (-0.035, 0.24), (-0.1, 0.16)], True, 4)], c, lw=0.7), F([r.P("y", a - 0.03, 1.34 + 0.32 + 0.05 * g, 0.021), r.P("y", a + 0.03, 1.34 + 0.32 + 0.05 * g, 0.021), r.P("y", a + 0.03, 1.42 + 0.32 + 0.05 * g, 0.021), r.P("y", a - 0.03, 1.42 + 0.32 + 0.05 * g, 0.021)], wood, lw=0.5)))
        r.window("y", 2.3, 1.0, 0.9, 0.95, night=True)

        def pot(T, L, C):
            for a, hh in ((-0.35, 0.3), (-0.12, 0.42), (0.12, 0.38), (0.35, 0.32)):
                k.put(T(smooth([(a - 0.14, 0), (a - 0.1, hh * 0.6), (a, hh), (a + 0.12, hh * 0.5), (a + 0.14, 0)], True, 4)), "#FF9A2E")
            stack([(T(smooth([(-0.62, 0.95), (-0.72, 0.55), (-0.5, 0.16), (0, 0.06), (0.5, 0.16), (0.72, 0.55), (0.62, 0.95)], True, 5)), "#3A3450"), (C(0, 0.95, 0.7, 0.24), "#4A4462"), (C(0, 0.95, 0.58, 0.18), "#8AE05A")])
            for a, b, g in ((-0.25, 1.02, 0.12), (0.12, 1.08, 0.15), (0.34, 1.0, 0.09), (-0.05, 1.4, 0.08), (0.2, 1.55, 0.09)):
                stack([(C(a, b, g), "#A8F07A")], 0.5)
        r.pic(1.7, 1.6, 0, 0.95, pot, 1.5)
        r.p(1.7, 0.75, "cheer", hat="witch", wear="dress", top="#4A2F7A", style="long", costume=None)
        r.p(2.7, 1.6, "point", f=-1, hat="witch", wear="dress", top="#4A2F7A", style="long", costume=None, skin="#A8D07A")
        r.p(0.8, 2.3, "sweep", hat="witch", wear="dress", top="#4A2F7A", style="long", costume=None)
        r.cat(2.6, 2.7, c="#2A2630")
        ns.pumpkin(r.x + 1.6, r.y + 3.0, 0.26, r.z)

    def bats(r, w="y"):
        half = [(0.0, 0.1), (0.1, 0.24), (0.14, 0.08), (0.4, 0.32), (0.9, 0.22), (0.76, -0.1), (0.58, 0.0), (0.44, -0.16), (0.28, -0.05), (0.12, -0.24), (0.0, -0.32)]
        P = half + [(-a, b) for a, b in half[-2:0:-1]]
        for a, q, g in ((0.6, 1.7, 0.3), (1.5, 1.95, 0.22), (2.8, 1.75, 0.27)):
            r.on.append(lambda a=a, q=q, g=g: F([r.P(w, a + p * g, q + b * g, 0.012) for p, b in P], "#1A1028", lw=0.6))

    def vampire(r):
        r.planks()
        bats(r)
        r.window("x", 1.4, 0.95, 1.1, 1.0, night=True)
        r.rug(1.4, 0.9, 1.9, 1.9, "#A8203A", a3)
        c = "#5A3420"
        r.b(0.5, 0.5, 0, 0.9, 2.1, 0.1, c)
        r.b(0.5, 0.5, 0.1, 0.1, 2.1, 0.4, c)
        r.b(0.6, 0.5, 0.1, 0.8, 0.1, 0.4, c)
        r.p(0.98, 1.15, "wave", 0.05, hat=None, costume="cape", wear="suit", top=ink, legs=ink, skin="#E4E0F0", hair="#1A1028", style="short")
        r.b(1.3, 0.5, 0.1, 0.1, 2.1, 0.4, c)
        r.b(0.6, 2.5, 0.1, 0.8, 0.1, 0.4, c)

        def candles(T, L, C):
            stack([(L([(0, 0), (0, 0.95)], 0.06), a3), (L([(-0.3, 1.1), (-0.3, 0.85), (0, 0.72), (0.3, 0.85), (0.3, 1.1)], 0.05, 5), a3), (L([(-0.16, 0), (0.16, 0)], 0.08), a3)] + [(T([(a - 0.05, b), (a + 0.05, b), (a + 0.05, b + 0.22), (a - 0.05, b + 0.22)]), WHITE) for a, b in ((-0.3, 1.1), (0, 0.95), (0.3, 1.1))])
            for a, b in ((-0.3, 1.32), (0, 1.17), (0.3, 1.32)):
                k.put(C(a, b + 0.07, 0.045, 0.08), "#FFB62E")
        r.pic(2.9, 0.6, 0, 1.0, candles, 1.4)
        r.picture("y", 1.9, 1.0, 0.6, 0.75)
        r.p(2.3, 2.0, "dance", costume="cape", hat=None, wear="dress", top="#A8203A", style="long", skin="#E4E0F0")
        r.cat(2.9, 2.8, c="#2A2630")

    def carving(r):
        r.check(sh(r.fl, 0.14), 7)
        r.window("x", 1.3, 1.0, night=True)
        r.table(0.6, 0.9, 2.3, 0.9, 0.5)
        for a, q in ((1.0, 0.24), (1.75, 0.3), (2.5, 0.22)):
            ns.pumpkin(r.x + a, r.y + 1.35, q, r.z + 0.5)
        for a in (1.0, 1.8, 2.5):
            r.p(a, 0.6, ch(["cheer", "point", "hold"]), kid=a != 1.8, h=1.3)
        r.p(1.3, 2.3, "point", kid=True, h=1.3)
        for i, (a, b, q) in enumerate(((2.6, 2.4, 0.34), (3.0, 2.8, 0.26), (2.4, 2.95, 0.28), (0.5, 2.6, 0.3), (0.8, 3.05, 0.22), (3.1, 0.6, 0.36))):
            ns.pumpkin(r.x + a, r.y + b, q, r.z, face=i % 3 != 1)

    def bones(r):
        r.rug(0.5, 0.6, 2.7, 2.4, "#4A2F7A", a3)
        bats(r, "x")
        for i, (a, b, act) in enumerate(((0.8, 1.6, "guitar"), (1.7, 1.9, "sing"), (2.6, 1.4, "guitar"), (1.5, 0.6, "cheer"), (0.8, 2.9, "dance"), (2.4, 2.8, "dance"))):
            r.p(a, b, act, costume="bones", hat=ch([None, "tophat"]) if i < 4 else None, wear="tee", style="bald", f=-1 if a > 2.3 else 1, top="#2A2438", legs="#2A2438")

        def drums(x=r.x + 1.5, y=r.y + 1.0, z=r.z):
            I.tube((x - 0.3, y - 0.1, z), 0.2, 0.42, "z", a1, cap=WHITE)
            I.tube((x + 0.35, y - 0.1, z), 0.2, 0.42, "z", a1, cap=WHITE)
            I.disc((x, y + 0.1, z + 0.32), 0.32, "y", a1)
            I.disc((x, y + 0.104, z + 0.32), 0.26, "y", WHITE, False)
        add(r.x + 0.9, r.y + 0.8, r.z, r.x + 2.1, r.y + 1.11, r.z + 0.7, drums)
        ns.pumpkin(r.x + 3.1, r.y + 0.5, 0.32, r.z)
        r.rect("y", 0.4, 1.0, 1.1, 1.8, white)
        r.disc("y", 0.75, 1.48, 0.17, WHITE, 0.008)
        for e in (-0.07, 0.07):
            r.disc("y", 0.75 + e, 1.5, 0.045, ink, 0.01, 0)
        r.rect("y", 0.68, 1.2, 0.82, 1.34, WHITE, 0.0085)

    def monster(r):
        r.check(sh(r.fl, 0.15), 5)
        m = mix(ink, WHITE, 0.35)

        def coil(T, L, C):
            stack([(L([(0, 0), (0, 1.35)], 0.1), wood)] + [(C(0, 0.25 + 0.14 * i, 0.22 - 0.012 * i, 0.07), "#D88A3A") for i in range(6)] + [(C(0, 1.42, 0.2), m)])
            for e in (-1, 1):
                k.put(L([(e * 0.18, 1.5), (e * 0.4, 1.62), (e * 0.36, 1.4), (e * 0.66, 1.52)], 0.05), "#FFE36A")
        r.pic(0.6, 0.7, 0, 1.0, coil, 1.6)
        r.pic(3.0, 0.5, 0, 1.0, coil, 1.6)
        for i in range(3):
            a = 1.2 + 0.5 * i
            r.tube(a, 0.3, 0, 0.18, 1.25, ("#8AE05A", a2, a5)[i], cap=m)
        r.b(1.0, 1.1, 0.35, 1.7, 0.7, 0.12, m)
        for a in (1.05, 2.5):
            r.b(a, 1.35, 0, 0.15, 0.2, 0.35, sh(m, 0.2))
        r.p(1.8, 1.65, "cheer", 0.47, h=1.5, skin="#8AC86A", hair="#1A1A24", hat=None, costume=None, wear="coat", top="#5A4A3A", legs="#3A3448", style="short", shoe=ink)
        r.p(0.7, 2.2, "point", hat=None, costume=None, style="spike", hair="#E8E4F0", wear="coat", top=WHITE)
        r.p(2.8, 2.5, "read", hat=None, costume=None, wear="coat", top=WHITE)
        for i in range(9):
            r.disc("x", 0.5 + 0.3 * i, 1.5 + 0.25 * (i % 2), 0.09, acc[i % 5], 0.006)
        r.rug(1.2, 2.5, 1.2, 0.8, a5, a3)

    def webroom(r):
        r.planks()

        def web():
            P3 = lambda g, i: r.P("y", 1.8 + g * math.cos(TAU * i / 12), 1.2 + 0.62 * g * math.sin(TAU * i / 12), 0.01)
            for i in range(12):
                I.line([P3(0, 0), P3(1.55, i)], 1.4, "#F4F2FF")
            for g in (0.4, 0.75, 1.1, 1.45):
                I.line([p for i in range(12) for p in (P3(g, i), P3(g * 0.92, i + 0.5))] + [P3(g, 0)], 1.2, "#F4F2FF")
        r.on.append(web)

        def sp(T, L, C):
            c = "#4A3478"
            st = [(L([(e * 0.15, 0.5), (e * a * 0.62, hh), (e * a, b)], 0.08, 7), sh(c, 0.2)) for e in (-1, 1) for a, hh, b in ((1.1, 1.0, -0.1), (0.95, 1.25, 0.25), (0.8, 0.85, -0.35), (0.55, 0.75, -0.5))]
            stack(st + [(C(0, 0.8, 0.46, 0.42), c), (C(0, 0.36, 0.3, 0.27), lt(c, 0.12))])
            for a, b, g in ((-0.11, 0.42, 0.09), (0.11, 0.42, 0.09)):
                k.put(C(a, b, g), WHITE)
                k.put(C(a + 0.02, b - 0.02, g * 0.5), ink)
            for e in (-1, 1):
                k.put(T([(e * 0.04, 0.2), (e * 0.1, 0.2), (e * 0.06, 0.08)]), WHITE)
        r.pic(1.7, 0.8, 0.55, 0.95, sp, 1.3)
        r.p(1.0, 2.0, "run", f=-1)
        r.p(2.3, 2.1, "photo")
        r.p(2.8, 2.8, "cheer", kid=True, h=1.3)
        r.b(0.3, 1.9, 0, 0.5, 0.9, 0.5, wood)
        r.lamp(3.1, 1.2, a1)
        ns.pumpkin(r.x + 1.4, r.y + 3.0, 0.24, r.z)

    def treats(r):
        r.planks()
        r.rect("x", 0.6, 0.14, 1.7, 1.95, wood)
        r.rect("x", 0.7, 0.14, 1.6, 1.85, a5, 0.006)
        r.disc("x", 1.48, 0.95, 0.05, a3, 0.009)
        r.disc("x", 1.15, 1.45, 0.17, a1, 0.009)
        r.rug(0.5, 0.7, 0.9, 1.0, a1, a3)
        r.p(1.1, 1.0, "hold", f=1, hold="tray", hat="witch", wear="dress", top="#4A2F7A", costume=None)
        for i, (a, b, c) in enumerate(((1.8, 1.0, "sheet"), (2.2, 1.35, "bones"), (2.6, 1.0, "pumpkin"), (2.9, 1.7, "devil"), (2.1, 2.0, "cape"), (2.7, 2.5, "sheet"))):
            r.p(a, b, ("cheer", "stand", "wave")[i % 3], kid=True, h=1.35, f=-I.way, costume=c, hold="bucket")
        r.b(0.6, 2.4, 0, 0.9, 0.7, 0.4, wood)
        for i in range(12):
            r.pic(0.72 + 0.2 * (i % 4), 2.5 + 0.2 * (i // 4), 0.42, 1.0, lambda T, L, C, i=i: stack([(T([(-0.13, 0.04), (-0.07, 0.07), (-0.13, 0.1)]), acc[i % 5]), (T([(0.13, 0.04), (0.07, 0.07), (0.13, 0.1)]), acc[i % 5]), (C(0, 0.07, 0.075, 0.06), acc[i % 5])], 0.4), 0.15)
        r.window("y", 1.9, 1.0, 1.0, 0.95, night=True)
        ns.pumpkin(r.x + 1.6, r.y + 3.0, 0.3, r.z)

    # ================================================================ Valentine's Day
    def dinner(r):
        r.planks()
        r.rug(0.7, 0.9, 2.2, 2.0, a1, white)
        r.window("x", 1.2, 0.95, 1.2, 1.0, night=True)
        for i in range(3):
            wall_heart(r, "y", 0.8 + 0.9 * i, 1.55 + 0.15 * (i % 2), 0.2, (a1, white, a5)[i])
        for a in (1.0, 2.45):
            r.tube(a, 1.72, 0, 0.2, 0.38, a5)
        r.p(1.0, 2.0, "sit", 0.0, f=1, wear="suit", top="#2E3048")
        r.tube(1.72, 1.8, 0, 0.07, 0.55, wood)
        r.tube(1.72, 1.8, 0.55, 0.46, 0.05, WHITE)
        r.pic(1.72, 1.8, 0.6, 1.0, lambda T, L, C: (stack([(T([(-0.04, 0), (0.04, 0), (0.04, 0.3), (-0.04, 0.3)]), WHITE), (T(heart(0.26, 0.08, 0.1)), a1), (C(-0.25, 0.03, 0.12, 0.05), "#F2D8A0")], 0.6), k.put(C(0, 0.37, 0.04, 0.075), "#FFA62E")), 0.5)
        r.p(2.45, 2.0, "sit", 0.0, f=-1, wear="dress", top=a1)
        r.p(3.0, 0.9, "guitar", f=-1, hat="brim")
        r.p(0.6, 0.8, "hold", hold="tray", wear="suit", top=ink)
        r.plant(0.4, 3.1, 1.0)
        pic3(r, 2.9, 3.0, 0, 0.8, lambda T, L, C: [(T([(-0.2, 0), (0.2, 0), (0.26, 0.4), (-0.26, 0.4)]), white)] + [(C(a, b, 0.14), (a1, "#FF8FA8", a1, "#FF8FA8", a1)[i]) for i, (a, b) in enumerate(((-0.22, 0.56), (0.22, 0.56), (0, 0.52), (-0.1, 0.76), (0.13, 0.76)))], 0.9)

    def florist(r):
        r.check(lt(lawn, 0.5), 9)
        r.stripes(lt(r.c, 0.25))
        cols = [a1, "#FF9AB0", white, a3, a5]

        def bunch(a, b, c, q=0.0, size=0.8):
            pic3(r, a, b, q, size, lambda T, L, C: [(T([(-0.18, 0), (0.18, 0), (0.24, 0.4), (-0.24, 0.4)]), mix(ink, WHITE, 0.6))] + [(C(p, g, 0.13), c if i % 2 == 0 else lt(c, 0.3)) for i, (p, g) in enumerate(((-0.24, 0.58), (0.24, 0.58), (0, 0.52), (-0.12, 0.78), (0.13, 0.8), (0, 0.98)))], 0.9)
        r.table(0.3, 0.2, 3.0, 0.5, 0.5, wood)
        for i in range(5):
            bunch(0.6 + 0.6 * i, 0.45, cols[i], 0.5, 0.7)
        for i in range(4):
            bunch(0.4, 1.2 + 0.62 * i, cols[(i + 2) % 5])
        for i in range(3):
            bunch(0.95, 1.5 + 0.62 * i, cols[(i + 4) % 5])
        r.b(2.0, 1.4, 0, 1.2, 0.5, 0.65, a4, white)
        r.p(2.6, 1.15, "hold", hold="flowers", wear="vest")
        r.p(2.1, 2.4, "hold", hold="flowers")
        r.p(2.9, 2.6, "phone", hold=None)
        r.cat(1.7, 3.0)

    def chocolate(r):
        r.tiles("y", lt(r.c, 0.4), 16, 1.5)
        r.check(lt(r.fl, 0.4), 8)
        r.b(0.3, 0.9, 0, 3.0, 0.7, 0.5, mix(ink, WHITE, 0.45), mix(ink, WHITE, 0.25))
        for i in range(6):
            pic3(r, 0.6 + 0.48 * i, 1.25, 0.5, 1.0, lambda T, L, C, i=i: [(T(heart(0, 0.13, 0.15)), ("#7A4428", "#E8607A", "#F4E0C8")[i % 3])], 0.3)
        r.b(0.3, 0.1, 0, 0.8, 0.6, 1.5, a5)
        r.tube(1.7, 0.4, 0, 0.36, 0.95, a3, cap="#7A4428")
        r.p(2.4, 0.55, "hold", hat="chef", wear="vest", top=WHITE, hold="tray")
        r.p(1.2, 2.1, "point", hat="chef", wear="vest", top=WHITE)

        def box(T, L, C):
            stack([(T(heart(0, 0.3, 0.42)), a1), (T(heart(0, 0.31, 0.32)), lt(a1, 0.35))])
            for a, b in ((-0.13, 0.42), (0.13, 0.42), (0, 0.24), (-0.1, 0.28), (0.1, 0.28)):
                k.put(C(a, b, 0.05), "#7A4428")
        r.pic(2.3, 2.3, 0.4, 1.0, box, 0.8)
        r.b(1.9, 2.15, 0, 0.8, 0.5, 0.4, white)
        r.p(2.9, 2.9, "hold", hold="gift")
        r.p(0.7, 3.0, "cheer", kid=True, h=1.3)
        wall_heart(r, "x", 1.8, 1.4, 0.36, a1)

    def post(r):
        r.planks()
        for i in range(6):
            for j in range(3):
                r.rect("y", 0.35 + 0.48 * i, 0.8 + 0.42 * j, 0.79 + 0.48 * i, 1.18 + 0.42 * j, sh(wood, 0.3))
                if (i * 5 + j * 3) % 4:
                    r.rect("y", 0.4 + 0.48 * i, 0.84 + 0.42 * j, 0.72 + 0.48 * i, 1.02 + 0.42 * j, (white, "#FFC8D4", white)[(i + j) % 3], 0.007, 0.5)
                    wall_heart(r, "y", 0.56 + 0.48 * i, 0.93 + 0.42 * j, 0.05, a1, 0.009, 0)
        r.table(0.7, 0.8, 1.9, 0.75, 0.52)

        def letters(T, L, C):
            for i, (a, b, t) in enumerate(((-0.4, 0, 0.1), (0.3, 0.02, -0.1), (-0.05, 0.1, 0.2), (0.15, 0.2, -0.25))):
                R = lambda P: T([(a + p, b + 0.12 + q) for p, q in _rot(P, t)])
                stack([(R([(-0.24, -0.14), (0.24, -0.14), (0.24, 0.14), (-0.24, 0.14)]), (white, "#FFC8D4")[i % 2])], 0.6)
                k.put(R([(-0.24, 0.14), (0, -0.03), (0.24, 0.14), (0.24, 0.115), (0, -0.055), (-0.24, 0.115)]), ink)
                k.put(R([(p, q - 0.03) for p, q in heart(0, 0, 0.06)]), a1)
        r.pic(1.6, 1.2, 0.54, 1.0, letters, 0.5)
        r.p(1.0, 1.95, "read", hat="cap", hatc=a1)
        r.p(2.2, 2.0, "read")

        def mailbox(T, L, C):
            stack([(T([(-0.22, 0), (0.22, 0), (0.22, 0.14), (-0.22, 0.14)]), ink), (T([(-0.28, 0.12), (0.28, 0.12)] + [(0.28 * math.cos(math.pi * i / 14), 0.95 + 0.24 * math.sin(math.pi * i / 14)) for i in range(15)]), red)])
            k.put(T([(-0.17, 0.86), (0.17, 0.86), (0.17, 0.92), (-0.17, 0.92)]), ink)
            k.put(T(heart(0, 0.52, 0.13)), WHITE)
        r.pic(2.95, 1.3, 0, 1.0, mailbox, 1.2)
        r.p(2.8, 2.8, "carry", hold="box")
        r.p(0.7, 2.9, "phone")
        r.cat(1.7, 3.0)

    def propose(r):
        r.rug(0.8, 0.8, 2.2, 2.2, "#FFD8E0", a1)

        def arch(T, L, C):
            P = [(1.05 * math.cos(math.pi * i / 16), 0.75 + 1.15 * math.sin(math.pi * i / 16)) for i in range(17)]
            P = [(1.05, 0.1), (1.05, 0.42)] + P + [(-1.05, 0.42), (-1.05, 0.1)]
            stack([(C(a, b, 0.17 + 0.03 * (i % 2)), (a1, "#FF9AB0", white, a5)[i % 4]) for i, (a, b) in enumerate(P)])
        r.pic(1.7, 0.7, 0, 1.05, arch, 2.0)
        r.p(1.3, 1.6, "point", -0.14, f=1, wear="suit", top="#2E3048")
        r.p(2.2, 1.5, "cheer", f=-1, wear="dress", top=WHITE, style="long")
        pic3(r, 1.78, 1.6, 0.62, 1.0, lambda T, L, C: [(T([(-0.09, 0), (0.09, 0), (0.09, 0.09), (-0.09, 0.09)]), a1), (C(0, 0.16, 0.05), "#FFD23F")], 0.3)
        r.p(0.6, 2.6, "photo", f=1)
        r.p(2.9, 2.7, "sing", f=-1)
        for i in range(10):
            a, b = 1.0 + (i * 0.71) % 1.9, 1.9 + (i * 0.47) % 1.1
            r.floors.append(lambda a=a, b=b: F([(r.x + a + p, r.y + b + q, r.z) for p, q in heart(0, 0, 0.09)], a1, False))
        wall_heart(r, "x", 1.0, 1.4, 0.26, a1)
        wall_heart(r, "x", 1.9, 1.55, 0.2, white)
        wall_heart(r, "x", 2.7, 1.35, 0.26, a5)

    def slow(r):
        n = 5
        r.floors.append(lambda: [F([(r.x + D * i / n, r.y + D * j / n, r.z), (r.x + D * (i + 1) / n, r.y + D * j / n, r.z), (r.x + D * (i + 1) / n, r.y + D * (j + 1) / n, r.z), (r.x + D * i / n, r.y + D * (j + 1) / n, r.z)], (a1, "#FFB0C0", white, "#FF8FA8")[(i + 2 * j) % 4], lw=0.6) for i in range(n) for j in range(n)])
        for w in ("y", "x"):
            r.rect(w, 0, 0.14, D, h, "#5A1E48", 0.002, 0)
            for i in range(10):
                wall_heart(r, w, 0.3 + (i * 0.97) % 3.0, 0.5 + (i * 0.53) % 1.5, 0.09 + 0.02 * (i % 3), (a1, "#FF9AB0", white)[i % 3], 0.006, 0)
        for a, b in ((0.9, 1.0), (2.4, 0.9), (1.7, 2.0), (0.8, 2.7), (2.8, 2.5)):
            r.p(a - 0.17, b + 0.1, "hug", f=I.way)
            r.p(a + 0.17, b - 0.1, "hug", f=-I.way)

    def booth(r):
        r.planks()

        def big(T, L, C):
            A = _clip(T(heart(0, 1.05, 1.05)), C(0, 1.05, 0.52, 0.5), pc.CT_DIFFERENCE)
            stack([(A, a1)])
            k.put(_clip(A, T(heart(-0.08, 1.12, 1.0)), pc.CT_DIFFERENCE) or C(0, 0, 0.001), sh(a1, 0.2))
        r.p(1.45, 0.9, "hug", 0.28, f=I.way, wear="suit")
        r.p(1.85, 0.75, "hug", 0.28, f=-I.way)
        r.b(1.0, 0.5, 0, 1.3, 0.7, 0.28, white)
        r.b(1.45, 1.22, 0, 0.5, 0.2, 0.36, a5)
        r.pic(1.7, 1.33, 0.36, 1.0, big, 2.1)

        def cam(T, L, C):
            stack([(L([(0, 0.75), (-0.26, 0)], 0.05), wood), (L([(0, 0.75), (0.26, 0)], 0.05), wood), (L([(0, 0.75), (0.02, -0.06)], 0.05), wood), (T([(-0.24, 0.72), (0.24, 0.72), (0.24, 1.06), (-0.24, 1.06)]), ink), (C(0.0, 0.89, 0.13), glass), (T([(-0.1, 1.06), (0.1, 1.06), (0.1, 1.16), (-0.1, 1.16)]), a3)])
        r.pic(1.9, 2.5, 0, 1.0, cam, 1.1)
        r.p(2.5, 2.8, "photo", f=-1)
        r.p(0.7, 2.4, "hug", f=I.way)
        r.p(1.05, 2.3, "hug", f=-I.way)
        for i in range(4):
            r.picture("x", 0.5 + 0.68 * i, 1.15, 0.5, 0.6)
        r.p(3.0, 1.7, "stand", hold="balloons", kid=True, h=1.3)

    def bearroom(r):
        r.rug(0.6, 0.7, 2.4, 2.2, a5, white)

        def bear(T, L, C):
            c, c2 = "#C88A5A", "#F2D4A8"
            stack([(C(-0.62, 2.0, 0.3), c), (C(0.62, 2.0, 0.3), c), (C(0, 0.75, 0.85, 0.78), c), (C(-0.62, 0.22, 0.4, 0.34), c), (C(0.62, 0.22, 0.4, 0.34), c), (C(0, 1.55, 0.76, 0.66), c), (C(0, 1.35, 0.34, 0.26), c2)])
            for e in (-1, 1):
                k.put(C(e * 0.62, 2.0, 0.16), c2)
                k.put(C(e * 0.64, 0.2, 0.2, 0.17), c2)
                k.put(C(e * 0.32, 1.68, 0.09, 0.1), ink)
                k.put(C(e * 0.52, 1.42, 0.13, 0.08), "#F7908A")
            k.put(C(0, 1.46, 0.12, 0.085), ink)
            stack([(T(heart(0, 0.72, 0.5)), a1), (C(-0.62, 0.82, 0.2, 0.26), c), (C(0.62, 0.82, 0.2, 0.26), c)])
        r.pic(1.6, 1.1, 0, 0.95, bear, 2.2)
        r.p(2.6, 1.5, "hug", kid=True, h=1.35, f=-I.way)
        r.p(0.7, 2.0, "cheer", kid=True, h=1.35)
        r.p(2.2, 2.7, "photo")
        r.window("x", 1.2, 1.0)
        for i in range(3):
            ns.gift(r.x + 2.9, r.y + 0.3 + 0.45 * i, (a1, a5, "#FF9AB0")[i], WHITE, 0.36, 0.32, r.z)
        r.cat(1.2, 3.0)

    # ================================================================ what hangs on every wall
    def dress(r):
        def garland():
            for w in ("y", "x"):
                if what == "xmas":
                    for g, c in ((0.075, ink), (0.055, "#1F7A4E")):
                        for i in range(46):
                            q = h - 0.17 - 0.13 * math.sin(math.pi * (i % 23) / 23)
                            k.put(k.ell(*I.p(*r.P(w, D * i / 45, q, 0.03)), g * s * 1.15), c)
                    for i in range(1, 46, 3):
                        q = h - 0.19 - 0.13 * math.sin(math.pi * (i % 23) / 23)
                        k.put(k.ell(*I.p(*r.P(w, D * i / 45, q, 0.03)), 0.036 * s), (red, "#FFD23F", WHITE, a2)[(i // 3) % 4])
                elif what == "love":
                    I.line([r.P(w, D * i / 36, h - 0.1 - 0.15 * math.sin(math.pi * (i % 12) / 12), 0.02) for i in range(37)], 0.9)
                    for i in range(11):
                        a = D * (i + 0.5) / 11
                        q = h - 0.2 - 0.15 * math.sin(math.pi * ((36 * (i + 0.5) / 11) % 12) / 12)
                        F([r.P(w, a + p, q + b, 0.024) for p, b in heart(0, 0, 0.095)], (a1, white, "#FF9AB0", a5)[i % 4], lw=0.6)
                else:
                    I.line([r.P(w, D * i / 36, h - 0.06 - 0.12 * math.sin(math.pi * (i % 18) / 18), 0.02) for i in range(37)], 0.9)
                    for i in range(12):
                        a0, a1_ = D * i / 12 + 0.02, D * (i + 1) / 12 - 0.02
                        qf = lambda a: h - 0.06 - 0.12 * math.sin(math.pi * ((36 * a / D) % 18) / 18)
                        F([r.P(w, a0, qf(a0), 0.022), r.P(w, a1_, qf(a1_ - 0.001), 0.022), r.P(w, (a0 + a1_) / 2, qf((a0 + a1_) / 2) - 0.2, 0.022)], (a1, "#2A1840", "#6A4AC0")[i % 3], lw=0.6)
            if what == "spook":                                               # a web in the corner
                for w in ("y", "x"):
                    for i in range(4):
                        t = -math.pi / 2 * i / 3
                        I.line([r.P(w, 0, h, 0.026), r.P(w, 0.62 * math.cos(t), h + 0.62 * math.sin(t), 0.026)], 0.9, "#F4F2FF")
                    for g in (0.2, 0.36, 0.52):
                        I.line([r.P(w, g * (1 if i % 2 == 0 else 0.86) * math.cos(-math.pi / 2 * i / 6), h + g * (1 if i % 2 == 0 else 0.86) * math.sin(-math.pi / 2 * i / 6), 0.026) for i in range(7)], 0.8, "#F4F2FF")
        r.on.append(garland)
        if what == "spook" and rng.random() < 0.4:
            ns.pumpkin(r.x + 3.25, r.y + 3.2, 0.24, r.z)
    sets = {"xmas": [treeroom, chimney, elves, ginger, carols, wrapping, stable, snowroom], "spook": [cauldron, vampire, carving, bones, monster, webroom, treats], "love": [dinner, florist, chocolate, post, propose, slow, booth, bearroom]}
    names = {"treeroom": "Christmas Tree", "chimney": "Santa At The Fireplace", "elves": "Elf Workshop", "ginger": "Gingerbread Bakery", "carols": "Carol Singers", "wrapping": "Gift Wrapping", "stable": "Reindeer Stable", "snowroom": "Snowmen", "cauldron": "Witch Kitchen", "vampire": "Vampire", "carving": "Pumpkin Carving", "bones": "Skeleton Band", "monster": "Monster Lab", "webroom": "Giant Spider", "treats": "Trick Or Treat", "dinner": "Dinner For Two", "florist": "Flower Shop", "chocolate": "Chocolate Factory", "post": "Love Letters", "propose": "Proposal", "slow": "Slow Dance", "booth": "Photo Booth", "bearroom": "Giant Teddy Bear"}
    return sets[what], dress, names


# ---------------------------------------------------------------- the fair behind the shaded clown
def fairground(k, rng, X, Y, side, bg, disc, dk, white, red, br, leaf):
    """Wheel, tents, coaster, lights and balloons; the clown stands on the given side in front of them."""
    v = rng.uniform
    S = lambda P, c, a=0.8, s=0.03, to=0.85, light=0.0: _soft(k, P, c, dk, a, s, to, None, light)
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    tall = X < 1.2
    for i in range(40):                                                       # glow over the ground
        q = 1 - i / 40
        k.put(k.ell(X / 2, Y * 0.98, 0.95 * q * max(X, 0.9), 0.75 * q), mix(bg, disc, min(1.0, 1.3 * i / 39)))
    bright = [c for c in br if c != bg] + [red]
    # ---- a coaster that climbs across the back
    f = -side
    P = lambda t: (X * (0.5 - f * 0.56 + f * 1.12 * t), Y * (0.62 if not tall else 0.5) - 0.17 * math.sin(6.8 * t + 0.6) - 0.06 * math.sin(12 * t))
    rail = [P(i / 90) for i in range(91)]
    base = mix(bg, white, 0.28) if luminance(bg) < 0.5 else mix(bg, dk, 0.35)
    for i in range(0, 91, 3):
        x, y = rail[i]
        k.put(k.poly([(x - 0.0022, y), (x + 0.0022, y), (x + 0.0022, Y), (x - 0.0022, Y)]), mix(base, bg, 0.45))
        if i + 3 < 91:
            x2, y2 = rail[i + 3]
            k.put(fix(pen(k, [(x, y + 0.06), (x2, y2 + 0.13)], 0.003)), mix(base, bg, 0.45))
    k.put(fix(pen(k, [(x, y + 0.014) for x, y in rail], 0.006)), base)
    k.put(fix(pen(k, rail, 0.009)), base)
    for q in range(4):                                                        # the train
        i = 24 + 4 * q
        (x, y), (x2, y2) = rail[i], rail[i + 3]
        a = math.atan2(y2 - y, x2 - x)
        a = a if abs(a) < 1.57 else a - math.pi
        G = lambda pts: k.poly([(x + p, y + r) for p, r in _rot(pts, a)])
        c = bright[q % len(bright)]
        for e in (-0.012, 0.012):                                             # heads
            S(k.poly([(x + p, y + r) for p, r in _rot([(e + 0.009 * math.cos(t), -0.05 + 0.01 * math.sin(t)) for t in (TAU * j / 20 for j in range(20))], a)]), ("#F2B98A", "#A8683E", "#FFDCC0")[(q + (e > 0)) % 3], 0.8, 0.006, 0.6)
        S(G(smooth([(-0.024, -0.04), (0.024, -0.04), (0.027, -0.01), (-0.027, -0.01)], True, 5)), c, 0.8, 0.018)
    c0 = [c for c in bright if c != white]
    metal = mix(white, dk, 0.12)
    # ---- strings of lamps from corner to corner
    for q, (ya, yb, sag) in enumerate(((0.05, 0.12, 0.1), (0.14, 0.03, 0.13))):
        L_ = [(X * i / 60, Y * 0 + ya + (yb - ya) * i / 60 + sag * math.sin(math.pi * i / 60)) for i in range(61)]
        k.put(fix(pen(k, L_, 0.0035)), metal)
        m_ = max(8, round(X * 13))
        for i in range(m_):
            x, y = L_[int(60 * (i + 0.5) / m_)]
            S(k.ell(x, y + 0.016, 0.0125, 0.0155), (["#FFE36A"] + c0)[(i + q) % (len(c0) + 1)], 0.8, 0.01, 0.55, 0.35)
    # ---- the wheel
    wx, wy, R = (X * (0.5 - 0.25 * side), Y * 0.4, 0.3) if not tall else (X * (0.5 - 0.12 * side), Y * 0.25, min(0.32, X * 0.36))
    foot = Y * 0.97 if not tall else Y * 0.62
    metal = mix(white, dk, 0.12)
    for e in (-1, 1):
        S(fix(pen(k, [(wx, wy), (wx + e * R * 0.62, foot)], 0.02)), bright[0], 0.0, 0.012)
    k.put(fix(pen(k, [(wx - R * 0.37, wy + (foot - wy) * 0.6), (wx + R * 0.37, wy + (foot - wy) * 0.6)], 0.009)), bright[0])
    n = 12
    t0 = v(0, 0.5)
    for i in range(n):
        a = t0 + TAU * i / n
        k.put(fix(pen(k, [(wx, wy), (wx + R * math.cos(a), wy + R * math.sin(a))], 0.0045)), metal)
        b = t0 + TAU * (i + 1) / n
        k.put(fix(pen(k, [(wx + 0.62 * R * math.cos(a), wy + 0.62 * R * math.sin(a)), (wx + R * math.cos(b), wy + R * math.sin(b))], 0.003)), mix(metal, bg, 0.35))
    for g, w in ((1.0, 0.02), (0.9, 0.008), (0.62, 0.011)):
        A = _clip(k.ell(wx, wy, R * g + w / 2), k.ell(wx, wy, R * g - w / 2), SUB)
        S(A, metal, 0.8, 0.007, 0.6)
    for i in range(48):                                                       # bulbs
        a = TAU * i / 48
        k.put(k.ell(wx + R * math.cos(a), wy + R * math.sin(a), 0.0052), ("#FFE36A", "#FFFFFF")[i % 2] if luminance(bg) < 0.5 else (red, "#FFE36A")[i % 2])
    for i in range(n):
        a = t0 + TAU * i / n
        x, y, c = wx + R * math.cos(a), wy + R * math.sin(a), bright[i % len(bright)]
        r = R * 0.105
        G = lambda pts: k.poly([(x + p * r, y + q * r) for p, q in pts])
        k.put(fix(pen(k, [(x, y), (x, y + 0.7 * r)], 0.005)), metal)
        S(G([(-0.12, 0.5), (0.12, 0.5), (0.12, 1.8), (-0.12, 1.8)]), metal, 0.8, 0.004)
        for e in (-0.42, 0.42):
            if (i + (e > 0)) % 3:
                S(k.ell(x + e * r, y + 1.18 * r, 0.27 * r), ("#F2B98A", "#A8683E", "#FFDCC0", "#6E4426")[(i * 2 + (e > 0)) % 4], 0.8, 0.006, 0.6)
        S(G([(-1.0 * math.cos(math.pi * j / 20), 1.4 + 0.85 * math.sin(math.pi * j / 20)) for j in range(21)]), c, 0.8, 0.02)
        S(G([(-1.08, 0.72), (0, 0.08), (1.08, 0.72), (0.54, 0.62), (0, 0.74), (-0.54, 0.62)]), white if i % 2 else c, 0.8, 0.012, 0.6)
    S(k.ell(wx, wy, R * 0.16), red, 0.8, 0.03, 0.85, 0.2)
    S(k.poly([(wx + p, wy + q) for p, q in _star(0, 0, R * 0.11, 5, 0.5)]), "#FFD23F", 0.8, 0.012)

    # ---- striped tents
    def tent(x, y, w, hh, c, c2):
        n_ = 8
        e = w / 2
        roof = lambda t: (x - e + w * t, y - hh * 0.46 + 0.0 * t)
        for i in range(n_):                                                   # walls
            a, b = i / n_, (i + 1) / n_
            S(k.poly([(x - e * 0.86 + 0.86 * w * a, y - hh * 0.5), (x - e * 0.86 + 0.86 * w * b, y - hh * 0.5), (x - e * 0.92 + 0.92 * w * b, y), (x - e * 0.92 + 0.92 * w * a, y)]), c if i % 2 else c2, 0.0, 0.86 * w / n_ * 0.8, 0.6)
        S(k.poly(smooth([(x, y - hh * 0.4), (x - w * 0.05, y - hh * 0.22), (x - w * 0.12, y)], False, 8) + smooth([(x + w * 0.12, y), (x + w * 0.05, y - hh * 0.22), (x, y - hh * 0.4)], False, 8)), dk, 0.8, 0.01)
        top = (x, y - hh)
        for i in range(n_):                                                   # roof
            a, b = roof(i / n_), roof((i + 1) / n_)
            sag = lambda p: smooth([top, ((top[0] * 0.45 + p[0] * 0.55), top[1] * 0.45 + p[1] * 0.55 + hh * 0.07), p], False, 10)
            S(k.poly(sag(a) + [(p, q) for p, q in ((a[0] + (b[0] - a[0]) * j / 10, a[1] + hh * 0.075 * math.sin(math.pi * j / 10)) for j in range(11))] + sag(b)[::-1]), c2 if i % 2 else c, 0.0 if i >= n_ / 2 else math.pi, w / n_ * 0.7, 0.65)
        k.put(fix(pen(k, [top, (x, y - hh * 1.17)], 0.006)), metal)
        S(k.poly(smooth([(x, y - hh * 1.17), (x + 0.03, y - hh * 1.16), (x + 0.07, y - hh * 1.13), (x + 0.03, y - hh * 1.08), (x, y - hh * 1.08)], True, 6)), bright[1 % len(bright)], 0.8, 0.012)
    c0 = [c for c in bright if c != white]
    if tall:
        ts = [(X * 0.18, Y * 0.8, 0.42, 0.34), (X * 0.86, Y * 0.78, 0.38, 0.3)]
    else:
        ts = [(X * (0.5 - 0.42 * side), Y * 0.99, 0.46, 0.36), (X * (0.5 - 0.13 * side), Y * 1.0, 0.34, 0.27), (X * (0.5 + 0.47 * side), Y * 0.98, 0.42, 0.33)]
    # the ground
    S(k.poly(smooth([(-0.05, (0.93 if not tall else 0.76) * Y), (X * 0.3, (0.915 if not tall else 0.75) * Y), (X * 0.7, (0.935 if not tall else 0.77) * Y), (X + 0.05, (0.92 if not tall else 0.755) * Y)], False, 10) + [(X + 0.05, Y + 0.05), (-0.05, Y + 0.05)]), mix(leaf, bg, 0.35), -1.57, 0.05, 0.55)
    for i, (x, y, w, hh) in enumerate(ts):
        tent(x, y, w, hh, c0[i % len(c0)], white)
    # ---- balloons that got away
    spots = [(X * (0.5 - 0.02 * side), 0.36), (X * (0.5 + 0.44 * side), 0.3), (X * (0.5 + 0.4 * side), 0.42)] if not tall else [(X * 0.12, Y * 0.4), (X * 0.88, Y * 0.36), (X * 0.9, Y * 0.48)]
    for i, (x, y) in enumerate(spots):
        x, y, r, c = x + v(-0.02, 0.02), y + v(-0.03, 0.03), 0.042, c0[(i * 2 + 1) % len(c0)]
        k.put(fix(pen(k, smooth([(x, y + r * 1.2), (x + 0.012, y + r * 2.0), (x - 0.01, y + r * 2.9), (x + 0.006, y + r * 3.7)], False, 8), 0.003)), metal)
        S(k.poly([(x, y + r * 1.15), (x - r * 0.16, y + r * 1.4), (x + r * 0.16, y + r * 1.4)]), c, 0.8, 0.006)
        S(k.ell(x, y, r, r * 1.2), c, 0.8, 0.034, 0.85, 0.3)
