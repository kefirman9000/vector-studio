"""More from the busy city (own designs):
  giant_town - a huge toy animal sits in the middle of the city and everybody comes to look
  duo_city   - the busy city printed in two inks on paper
  room_hive  - rooms stacked like steps, open to the viewer, with somebody at home in each"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, _clip, _out
from .geoart14 import TAU, WHITE, smooth
from .geoart20 import _star
from .geoart43 import _city
from .retro3d import seal


def _rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


# ---------------------------------------------------------------- somebody large has come to town
def _giants(who, coat, **kw):
    def draw_it(ns, cx, cy):
        k, I, s, z0, ink, acc, v, ch = ns.k, ns.I, ns.s, ns.z0, ns.ink, ns.acc, ns.v, ns.ch
        sh, lt = ns.sh, ns.lt
        c, c2 = coat
        ns.B  # the helpers of the city do the rest
        x, y, BL = cx - ns.BL / 2, cy - ns.BL / 2, ns.BL
        if who == "clown" and kw.get("melt"):                                 # it runs into the street
            ns.pool_(cx, cy, 3.4, 3.4, coat[0], 0.002, sh(coat[0], 0.25))
            for a, b, r in ((2.9, -1.9, 0.75), (-2.1, 2.9, 0.8), (3.1, 1.3, 0.6)):
                ns.pool_(cx + a, cy + b, r, r, coat[1], 0.002)
        elif who == "duck":
            ns.pool_(cx, cy, 3.3, 3.3, ns.water, 0.002, lt(ns.water, 0.55))
        else:
            ns.pool_(cx, cy, 3.4, 3.4, ns.lawn)

        def beast():
            T, L, C = ns.flat(cx + 0.7, cy + 0.7, z0, 1.0, I.way)
            M = lambda pts, n=7: T(smooth(pts, True, n))
            wd = 1.5

            def put(S, col, d=0.22, light=True):
                """A soft toy part: outline, body, shade on one side, light on the other."""
                from .geoart5 import _off
                k.put(_off(S, I.lw * wd * k.U, pc.JT_ROUND), ink)
                k.put(S, col)
                sx = d * s * k.U * 256.0
                from .overprint import SC
                sx = d * s * k.U * SC
                mv = lambda a, b: [[(int(p + a), int(q + b)) for p, q in r] for r in S]
                D = _clip(S, mv(-sx * I.way, -sx), pc.CT_DIFFERENCE)
                if D:
                    k.put(D, sh(col, 0.2))
                if light:
                    A = _clip(_clip(S, mv(sx * 0.5 * I.way, sx * 0.5), AND), mv(sx * 1.05 * I.way, sx * 1.05), pc.CT_DIFFERENCE)
                    if A:
                        k.put(A, lt(col, 0.35))

            def eye(a, b, r, r2=None, look=0.12):
                put(C(a, b, r, r2 or r), WHITE, 0.0001, False)
                k.put(C(a + look * r, b - 0.05 * r, r * 0.62, (r2 or r) * 0.66), "#17141C")
                k.put(C(a + look * r + 0.2 * r, b + 0.3 * r, r * 0.22), WHITE)
            line = lambda pts, w=0.13: k.put(L(pts, w, 8), ink)
            u, w = I.p(cx + 0.7, cy + 0.7, z0)
            if who not in ("duck", "clown", "robot", "alien", "monster"):
                k.put(k.ell(u, w, 4.0 * s, 1.35 * s), mix(ns.lawn, ink, 0.3))
            if who == "cat":
                put(L([(1.6, 0.6), (3.2, 0.35), (3.9, 1.4), (3.4, 2.5), (3.7, 3.2)], 0.8, 10), c)
                put(M([(-2.0, 0.1), (-2.35, 1.6), (-1.6, 3.7), (0, 4.7), (1.6, 3.7), (2.35, 1.6), (2.0, 0.1), (0, -0.2)]), c)
                k.put(C(0, 2.0, 1.0, 1.6), lt(c2, 0.2))
                for e in (-1, 1):
                    put(C(e * 1.95, 0.75, 1.0, 0.95), c)
                    put(M([(e * 0.25, 2.6), (e * 1.15, 2.5), (e * 1.2, 0.6), (e * 1.35, 0.0), (e * 0.7, -0.35), (e * 0.1, 0.0), (e * 0.22, 0.7)]), c)
                    for q in (0.5, 0.85):
                        line([(e * q, -0.24), (e * q, 0.08)], 0.09)
                    for q in range(3):
                        k.put(_clip(M([(e * 2.6, 2.0 + 0.55 * q), (e * 1.4, 2.12 + 0.5 * q), (e * 2.6, 2.3 + 0.55 * q)], 5), M([(-2.0, 0.1), (-2.35, 1.6), (-1.6, 3.7), (0, 4.7), (1.6, 3.7), (2.35, 1.6), (2.0, 0.1), (0, -0.2)]), AND), sh(c, 0.4))
                    put(M([(e * 0.55, 6.5), (e * 1.62, 8.0), (e * 2.0, 5.9)], 4), c)
                    k.put(M([(e * 0.95, 6.55), (e * 1.58, 7.4), (e * 1.72, 6.2)], 4), "#F7A8B8")
                put(C(0, 5.5, 2.2, 1.65), c)
                for q in (-0.42, 0, 0.42):
                    k.put(L([(q, 7.08 - abs(q) * 0.2), (q * 0.8, 6.45)], 0.2, 4), sh(c, 0.4))
                k.put(C(0, 4.85, 0.85, 0.6), lt(c2, 0.35))
                for e in (-1, 1):
                    eye(e * 0.85, 5.65, 0.46, 0.52)
                    k.put(C(e * 1.45, 4.95, 0.32, 0.2), "#F7A8B8")
                    for q in (-0.14, 0.12):
                        line([(e * 1.3, 4.85 + q), (e * 2.7, 4.8 + 2.4 * q)], 0.06)
                k.put(M([(-0.2, 5.12), (0.2, 5.12), (0, 4.88)], 4), "#E8607A")
                line([(-0.42, 4.66), (-0.2, 4.55), (0, 4.8), (0.2, 4.55), (0.42, 4.66)], 0.09)
                put(L([(-1.35, 4.1), (0, 3.8), (1.35, 4.1)], 0.3, 8), acc[0], 0.05)
                put(C(0, 3.55, 0.3), "#FFD23F", 0.08)
            elif who == "bear":
                for e in (-1, 1):
                    put(C(e * 1.55, 6.75, 0.8), c)
                    k.put(C(e * 1.55, 6.7, 0.45), c2)
                put(C(0, 2.2, 2.3, 2.3), c)
                k.put(C(0, 2.0, 1.45, 1.5), lt(c, 0.28))
                line([(0, 3.9), (0, 0.9)], 0.08)
                for q in range(5):
                    line([(-0.18, 3.5 - 0.55 * q), (0.18, 3.5 - 0.55 * q)], 0.08)
                for e in (-1, 1):
                    put(M([(e * 1.3, 3.9), (e * 2.4, 3.3), (e * 3.2, 1.9), (e * 2.7, 1.3), (e * 2.0, 1.9), (e * 1.3, 2.6)]), c)
                    put(C(e * 2.05, 0.65, 1.1, 1.15), c)
                    k.put(C(e * 2.1, 0.55, 0.66, 0.72), c2)
                    for a, b in ((-0.42, 0.55), (0, 0.75), (0.42, 0.55)):
                        k.put(C(e * 2.1 + a, 0.72 + b, 0.15), c2)
                put(C(0, 5.35, 2.15, 1.85), c)
                put(C(0, 4.8, 0.95, 0.72), c2, 0.12)
                k.put(C(0, 5.12, 0.36, 0.25), ink)
                line([(0, 4.95), (0, 4.65), (-0.4, 4.42)], 0.09)
                line([(0, 4.65), (0.4, 4.42)], 0.09)
                for e in (-1, 1):
                    k.put(C(e * 0.95, 5.65, 0.25, 0.29), "#17141C")
                    k.put(C(e * 0.95 + 0.08, 5.75, 0.08), WHITE)
                    k.put(C(e * 1.5, 5.0, 0.33, 0.21), "#F2908A")
                    put(M([(0, 3.75), (e * 1.05, 4.15), (e * 1.15, 3.3)], 5), acc[0], 0.08)
                put(C(0, 3.72, 0.24), acc[2], 0.06)
                put(T([(-1.75, 5.9), (-1.05, 6.15), (-0.85, 6.75), (-1.45, 6.75)]), acc[1], 0.05)
            elif who == "duck":
                put(M([(-3.0, 1.2), (-3.6, 3.4), (-2.2, 2.9), (-0.4, 2.8), (1.4, 3.6), (2.7, 2.4), (2.4, 0.6), (1.0, -0.25), (-1.4, -0.25)]), c, 0.3)
                put(C(1.0, 4.9, 1.75, 1.7), c, 0.28)
                k.put(_clip(M([(-3.0, 1.2), (-3.6, 3.4), (-2.2, 2.9), (-0.4, 2.8), (1.4, 3.6), (2.7, 2.4), (2.4, 0.6), (1.0, -0.25), (-1.4, -0.25)]), C(1.0, 4.6, 1.72, 1.6), AND), c)
                put(M([(-1.9, 2.1), (-0.2, 2.2), (0.9, 1.7), (0.2, 0.7), (-1.2, 0.7), (-2.3, 1.4)]), lt(c, 0.12), 0.16)
                put(M([(2.3, 5.1), (3.2, 5.05), (4.0, 4.85), (3.9, 4.45), (2.9, 4.2), (2.2, 4.3)]), "#F2702E", 0.12)
                line([(2.35, 4.62), (3.1, 4.55), (3.85, 4.68)], 0.09)
                eye(1.55, 5.45, 0.36, 0.44)
                k.put(C(0.75, 4.5, 0.34, 0.22), "#F7A05A")
                put(L([(-0.3, 3.55), (1.0, 3.2), (2.2, 3.6)], 0.34, 8), acc[0], 0.06)
                for a in (-2.6, -1.2, 0.3, 1.8):                              # it floats
                    k.put(L([(a - 0.6, -0.22), (a, -0.05), (a + 0.6, -0.22)], 0.12, 6), lt(ns.water, 0.6))
            elif who == "robot":
                m1, m2 = c, c2
                for e in (-1, 1):
                    put(T([(e * 0.55, 0.3), (e * 1.35, 0.3), (e * 1.35, 1.9), (e * 0.55, 1.9)]), sh(m2, 0.12), 0.12)
                    for q in range(3):
                        line([(e * 0.55, 0.75 + 0.35 * q), (e * 1.35, 0.75 + 0.35 * q)], 0.07)
                    put(M([(e * 0.35, -0.15), (e * 1.75, -0.15), (e * 1.85, 0.4), (e * 1.4, 0.75), (e * 0.5, 0.7)], 5), m1, 0.12)
                put(L([(-1.7, 4.1), (-2.7, 3.7), (-2.75, 2.6)], 0.5, 8), sh(m2, 0.1), 0.1)
                put(L([(1.7, 4.1), (2.7, 4.4), (3.0, 5.6)], 0.5, 8), sh(m2, 0.1), 0.1)
                for a, b, d in ((-2.75, 2.3, -1), (3.05, 6.0, 1)):
                    A = _clip(C(a, b + 0.15 * d, 0.62), T([(a - 0.27, b + 0.15 * d), (a + 0.27, b + 0.15 * d), (a + 0.36, b + 1.2 * d), (a - 0.36, b + 1.2 * d)]), pc.CT_DIFFERENCE)
                    put(A, m1, 0.12)
                put(k.box(u - 1.75 * s, w - 4.7 * s, u + 1.75 * s, w - 1.75 * s, 0.35 * s), m1, 0.24)
                put(k.box(u - 1.2 * s, w - 4.3 * s, u + 1.2 * s, w - 2.5 * s, 0.18 * s), "#F4F0E4", 0.08, False)
                put(T([(-0.55 + p * 0.03, 3.45 + q * 0.03) for p, q in ((16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in (TAU * i / 40 for i in range(40)))]), acc[0], 0.05)
                put(C(0.6, 3.7, 0.36), WHITE, 0.03, False)
                line([(0.6, 3.7), (0.82, 3.92)], 0.08)
                for i in range(4):
                    put(C(0.18 + 0.28 * i, 2.85, 0.1), acc[i], 0.02, False)
                put(T([(-0.45, 4.65), (0.45, 4.65), (0.45, 5.15), (-0.45, 5.15)]), sh(m2, 0.12), 0.06)
                for q in (4.82, 4.99):
                    line([(-0.45, q), (0.45, q)], 0.06)
                for e in (-1, 1):
                    put(k.box(u + I.way * e * 1.75 * s - 0.3 * s, w - 6.75 * s, u + I.way * e * 1.75 * s + 0.3 * s, w - 5.95 * s, 0.12 * s), acc[0], 0.08)
                put(L([(0, 7.4), (0, 8.2)], 0.12), ink, 0.0001, False)
                put(C(0, 8.35, 0.28), acc[0], 0.08)
                put(k.box(u - 1.7 * s, w - 7.5 * s, u + 1.7 * s, w - 5.1 * s, 0.45 * s), m2, 0.24)
                put(k.box(u - 1.35 * s, w - 7.15 * s, u + 1.35 * s, w - 5.45 * s, 0.3 * s), "#1E2A44", 0.0001, False)
                for e in (-1, 1):
                    k.put(C(e * 0.6, 6.5, 0.34, 0.4), "#7AF0E0")
                    k.put(C(e * 0.6 + 0.08, 6.55, 0.14, 0.18), WHITE)
                k.put(L([(-0.5, 5.92), (0, 5.74), (0.5, 5.92)], 0.13, 8), "#7AF0E0")
            elif who == "alien":
                put(L([(-0.9, 1.2), (-2.2, 0.6), (-3.1, 0.9), (-3.4, 0.4)], 0.62, 10), c, 0.12)
                put(L([(0.9, 1.2), (2.2, 0.6), (3.1, 0.9), (3.4, 0.4)], 0.62, 10), c, 0.12)
                put(L([(-0.5, 1.0), (-1.1, 0.1), (-1.9, -0.15)], 0.7, 10), c, 0.12)
                put(L([(0.5, 1.0), (1.1, 0.1), (1.9, -0.15)], 0.7, 10), c, 0.12)
                put(L([(1.2, 3.2), (2.3, 3.4), (2.9, 4.6), (2.7, 5.4)], 0.55, 10), c, 0.12)
                put(L([(-1.2, 3.2), (-2.3, 2.8), (-2.6, 1.9)], 0.55, 10), c, 0.12)
                put(M([(-1.3, 0.8), (-1.45, 2.4), (-0.9, 3.8), (0.9, 3.8), (1.45, 2.4), (1.3, 0.8), (0, 0.4)]), c, 0.24)
                k.put(C(0, 2.0, 0.85, 1.25), lt(c2, 0.2))
                for q in range(4):
                    k.put(L([(-0.6, 1.3 + 0.45 * q), (0, 1.18 + 0.45 * q), (0.6, 1.3 + 0.45 * q)], 0.07, 6), sh(c2, 0.18))
                for e in (-1, 1):
                    put(L([(e * 0.9, 7.2), (e * 1.3, 8.0), (e * 1.25, 8.6)], 0.2, 8), c, 0.04)
                    put(C(e * 1.25, 8.8, 0.32), acc[2], 0.08)
                put(M([(0, 3.5), (-1.3, 4.0), (-2.4, 5.4), (-1.9, 7.0), (0, 7.7), (1.9, 7.0), (2.4, 5.4), (1.3, 4.0)]), c, 0.28)
                for a, b, r in ((-1.75, 6.2, 0.2), (1.7, 6.4, 0.24), (-1.3, 6.9, 0.14), (1.3, 4.35, 0.15)):
                    k.put(C(a, b, r), sh(c, 0.22))
                eye(-1.0, 5.5, 0.55, 0.66)
                eye(1.0, 5.5, 0.55, 0.66)
                eye(0, 6.45, 0.5, 0.58)
                Mo = M([(-0.8, 4.65), (0, 4.45), (0.8, 4.65), (0.45, 4.05), (0, 3.92), (-0.45, 4.05)])
                put(Mo, "#5A1030", 0.0001, False)
                k.put(_clip(C(0, 3.95, 0.4, 0.28), Mo, AND), "#FF7A8A")
                put(T([(2.3, 5.55), (3.1, 5.55), (2.7, 4.75)]), "#E8A860", 0.04)      # somebody gave it an ice cream
                put(C(2.7, 5.85, 0.45), "#FFB0C8", 0.1)
                put(C(2.7, 6.45, 0.36), WHITE, 0.08)
                put(C(2.7, 6.9, 0.14), "#E8303A", 0.03)
            elif who == "monster":
                def fluff(P, n, amp):
                    """An outline with tufts of fur."""
                    Q = smooth(P, True, 14)
                    st = len(Q) / n
                    cx_, cy_ = sum(a for a, _ in Q) / len(Q), sum(b for _, b in Q) / len(Q)
                    out = []
                    for i in range(n):
                        for q, g in ((0.0, 0.0), (0.35, 0.8), (0.6, 1.0), (0.8, 0.35)):
                            a, b = Q[int((i + q) * st) % len(Q)]
                            d = math.hypot(a - cx_, b - cy_) or 1
                            out.append((a + (a - cx_) / d * amp * g, b + (b - cy_) / d * amp * g))
                    return T(out)
                for e in (-1, 1):
                    put(M([(e * 0.9, 7.2), (e * 1.2, 8.3), (e * 1.9, 8.9), (e * 1.85, 7.9), (e * 1.7, 6.9)], 6), "#FFF0D0", 0.12)
                    put(fluff([(e * 0.5, 0.1), (e * 0.5, 1.1), (e * 1.9, 1.2), (e * 2.2, 0.3), (e * 1.4, -0.2)], 12, 0.12), c, 0.14)
                    for q in range(3):
                        put(M([(e * (0.75 + 0.45 * q), -0.12), (e * (0.95 + 0.45 * q), -0.35), (e * (1.15 + 0.45 * q), -0.08), (e * (0.95 + 0.45 * q), 0.12)], 4), WHITE, 0.03, False)
                put(fluff([(-2.0, 4.6), (-3.1, 3.6), (-3.2, 2.0), (-2.5, 1.8), (-2.2, 3.0), (-1.5, 3.6)], 20, 0.14), c, 0.14)
                put(fluff([(2.0, 4.4), (3.0, 5.2), (3.6, 6.7), (3.0, 7.0), (2.4, 6.0), (1.5, 5.2)], 20, 0.14), c, 0.14)
                put(fluff([(0, 0.4), (-1.9, 0.9), (-2.4, 3.2), (-2.1, 5.8), (-1.2, 7.2), (0, 7.6), (1.2, 7.2), (2.1, 5.8), (2.4, 3.2), (1.9, 0.9)], 44, 0.2), c, 0.3)
                for a, b in ((-1.5, 2.6), (1.4, 2.2), (-0.7, 1.7), (0.7, 3.0), (-1.7, 4.3), (1.75, 4.4), (0, 1.3)):
                    k.put(L([(a - 0.2, b + 0.08), (a, b - 0.1), (a + 0.2, b + 0.08)], 0.08, 5), sh(c, 0.3))
                eye(-0.72, 5.55, 0.7, 0.78, 0.1)                              # one large eye, one small
                eye(0.85, 5.75, 0.48, 0.54, 0.1)
                put(M([(-0.35, 7.5), (-0.2, 8.4), (0.1, 7.9), (0.3, 8.5), (0.45, 7.45)], 4), sh(c, 0.12), 0.06)
                Mo = M([(-1.25, 4.25), (0, 3.95), (1.25, 4.25), (0.85, 3.3), (0, 3.0), (-0.85, 3.3)])
                put(Mo, "#4A1030", 0.0001, False)
                for a in (-0.75, -0.25, 0.25, 0.75):
                    k.put(_clip(T([(a - 0.18, 4.35), (a + 0.18, 4.35), (a, 3.72)]), Mo, AND), WHITE)
                k.put(_clip(C(0, 3.0, 0.7, 0.4), Mo, AND), "#FF7A8A")
                for e in (-1, 1):
                    k.put(C(e * 1.55, 4.75, 0.34, 0.22), "#F7908A")
            elif who == "clown":
                h1, h2, sk = c, c2, "#FFF8F0"
                melt = kw.get("melt")

                def drips(a0, a1_, b, col, lens):
                    """Paint that runs down from an edge."""
                    n = len(lens)
                    st = (a1_ - a0) / n
                    P = [(a0, b + 0.25)]
                    for q, l_ in enumerate(lens):
                        m0 = a0 + st * (q + 0.5)
                        P += [(m0 - st * 0.3, b), (m0 - st * 0.26, b - l_ + 0.1), (m0, b - l_ - 0.05), (m0 + st * 0.26, b - l_ + 0.1), (m0 + st * 0.3, b), (m0 + st * 0.5, b + 0.1)]
                    P += [(a1_, b + 0.25), ((a0 + a1_) / 2, b + 0.55)]
                    put(T(smooth(P, True, 6)), col, 0.08)
                for e in (-1, 1):                                             # legs and long shoes
                    put(L([(e * 0.8, 1.0), (e * 2.0, 0.75)], 1.25), acc[1] if e < 0 else acc[2], 0.15)
                    put(M([(e * 1.7, 0.1), (e * 1.6, 1.3), (e * 2.4, 1.75), (e * 3.3, 1.35), (e * 3.55, 0.45), (e * 3.0, -0.1)]), h1, 0.2)
                    k.put(L([(e * 1.75, 0.22), (e * 2.6, 0.02), (e * 3.42, 0.32)], 0.14, 8), WHITE)
                put(M([(-1.7, 0.4), (-1.75, 2.2), (-1.0, 3.6), (1.0, 3.6), (1.75, 2.2), (1.7, 0.4), (0, 0.0)]), acc[1], 0.25)
                Bd = M([(-1.7, 0.4), (-1.75, 2.2), (-1.0, 3.6), (1.0, 3.6), (1.75, 2.2), (1.7, 0.4), (0, 0.0)])
                k.put(_clip(Bd, T([(0, -1), (3, -1), (3, 5), (0, 5)]), AND), acc[2])
                D = _clip(_clip(Bd, T([(0, -1), (3, -1), (3, 5), (0, 5)]), AND), C(-0.3, 1.9, 1.85, 2.1), pc.CT_DIFFERENCE)
                if D:
                    k.put(D, sh(acc[2], 0.2))
                for a, b in ((-1.1, 1.9), (-0.8, 1.0)):
                    k.put(C(a, b, 0.2), WHITE)
                for a, b in ((1.05, 1.9), (0.8, 1.0)):
                    k.put(T([(a + p, b - q) for p, q in _star(0, 0, 0.26, 5, 0.5)]), WHITE)
                for b in (2.45, 1.5):
                    put(C(0, b, 0.27), h1, 0.07)
                for e in (-1, 1):                                             # arms, gloves
                    put(M([(e * 0.9, 3.5), (e * 2.0, 3.3), (e * 3.0, 2.2), (e * 2.6, 1.7), (e * 1.9, 2.2), (e * 1.3, 2.5)]), acc[2] if e < 0 else acc[1], 0.16)
                    put(C(e * 2.85, 1.8, 0.3, 0.26), WHITE, 0.06)
                    put(M([(e * 2.5, 1.7), (e * 2.5, 1.05), (e * 2.85, 0.8), (e * 3.3, 0.95), (e * 3.35, 1.55), (e * 3.05, 1.85)]), WHITE, 0.12)
                n = 9                                                         # ruff
                for row, (rx, b0, cc) in enumerate(((2.05, 3.55, WHITE), (1.7, 3.8, h2))):
                    for q in sorted(range(n), key=lambda q: -abs(q - (n - 1) / 2)):
                        t = (q / (n - 1) - 0.5) * 2
                        put(C(t * rx, b0 - 0.35 * (1 - t * t), 0.42, 0.46), cc if q % 2 == 0 or row else h1, 0.1)
                for e in (-1, 1):                                             # hair
                    for a, b, r in ((1.75, 6.65, 0.85), (2.35, 5.75, 0.95), (2.05, 4.95, 0.8)):
                        put(C(e * a, b, r), h1 if e < 0 or not kw.get("split") else h2, 0.2)
                    if melt:
                        drips(e * 2.2 - 1.05, e * 2.2 + 1.05, 4.7, h1 if e < 0 or not kw.get("split") else h2, (0.7, 1.35, 0.95, 1.6) if e < 0 else (1.5, 0.8, 1.25, 0.6))
                put(C(0, 5.55, 1.95, 1.85), sk, 0.24, False)
                if melt:
                    drips(-1.35, 1.35, 3.98, sk, (0.35, 0.9, 0.5, 1.15, 0.45))
                    k.put(_clip(C(0, 5.55, 1.9, 1.8), T([(-1.05, 3.6), (1.05, 3.6), (0.8, 4.2), (-0.8, 4.2)]), AND), sk)
                for e, cc in ((-1, acc[1]), (1, h2 if h2 != sk else acc[3])):  # round the eyes
                    k.put(M([(e * 0.8, 7.0), (e * 1.3, 5.95), (e * 0.85, 4.75), (e * 0.4, 5.95)], 8), cc)
                    put(C(e * 0.8, 6.0, 0.52, 0.68), WHITE, 0.0001, False)
                    P_ = C(e * 0.72, 5.86, 0.32, 0.46)
                    k.put(_clip(P_, T([(e * 0.72, 5.9), (e * 0.72 + 0.6, 6.65), (e * 0.72 + 0.72, 6.05)]), pc.CT_DIFFERENCE), "#17141C")
                    k.put(C(e * 1.42, 4.95, 0.36, 0.26), "#F7908A")
                Mo = M([(-1.2, 4.95), (-0.6, 4.7), (0, 4.62), (0.6, 4.7), (1.2, 4.95), (0.85, 4.25), (0, 3.95), (-0.85, 4.25)])
                put(Mo, "#D8263A", 0.0001, False)
                k.put(_clip(M([(-0.95, 4.72), (0, 4.45), (0.95, 4.72), (0.65, 4.3), (0, 4.12), (-0.65, 4.3)]), Mo, AND), "#5A1020")
                k.put(_clip(T([(-0.85, 4.8), (0.85, 4.8), (0.8, 4.42), (-0.8, 4.42)]), M([(-0.95, 4.72), (0, 4.45), (0.95, 4.72), (0.65, 4.3), (0, 4.12), (-0.65, 4.3)]), AND), WHITE)
                put(C(0, 5.3, 0.48), "#F0303A", 0.12)
                k.put(C(-0.15 * 1, 5.46, 0.12), WHITE)
                if melt:
                    put(M([(-0.16, 4.98), (0.16, 4.98), (0.12, 4.45), (0, 4.3), (-0.12, 4.45)], 5), "#F0303A", 0.03, False)
                put(T([(-0.95, 7.1), (0.95, 7.1), (0.12, 8.75), (-0.12, 8.75)]), h2, 0.18)
                for q in (0.32, 0.95):
                    k.put(_clip(T([(-0.95, 7.1), (0.95, 7.1), (0.12, 8.75), (-0.12, 8.75)]), T([(-1, 7.1 + q), (1, 7.3 + q), (1, 7.55 + q), (-1, 7.35 + q)]), AND), acc[0] if acc[0] != h2 else WHITE)
                put(C(0, 8.8, 0.3), WHITE, 0.08)
                put(M([(-1.1, 7.2), (0, 7.38), (1.1, 7.2), (1.05, 6.95), (0, 7.1), (-1.05, 6.95)]), WHITE, 0.05)
            elif who == "frog":
                for e in (-1, 1):
                    put(C(e * 2.35, 1.2, 1.2, 1.15), c)
                put(C(0, 2.0, 2.2, 2.1), c)
                k.put(C(0, 1.75, 1.45, 1.6), lt(c2, 0.15))
                for e in (-1, 1):
                    put(M([(e * 1.2, 2.7), (e * 1.75, 2.3), (e * 1.6, 0.6), (e * 2.0, -0.1), (e * 1.3, -0.05), (e * 1.05, -0.35), (e * 0.8, -0.05), (e * 0.2, -0.15), (e * 0.9, 0.7)], 6), c, 0.12)
                    put(C(e * 1.35, 5.75, 0.95), c)
                put(M([(-2.7, 4.3), (-1.9, 5.5), (0, 5.8), (1.9, 5.5), (2.7, 4.3), (1.7, 3.2), (0, 2.9), (-1.7, 3.2)]), c, 0.25)
                k.put(M([(-1.9, 3.75), (0, 3.55), (1.9, 3.75), (1.3, 3.3), (0, 3.02), (-1.3, 3.3)]), lt(c2, 0.15))
                for e in (-1, 1):
                    eye(e * 1.35, 5.85, 0.62, 0.62, -0.1 * e)
                    k.put(C(e * 1.95, 4.05, 0.36, 0.22), "#F7908A")
                    k.put(C(e * 0.22, 4.7, 0.07), ink)
                line([(-1.95, 4.2), (-1.1, 3.8), (0, 3.68), (1.1, 3.8), (1.95, 4.2)], 0.13)
                for a, b, r in ((-0.6, 5.25, 0.16), (0.5, 5.3, 0.12), (2.6, 1.5, 0.22), (-2.7, 1.6, 0.18), (-2.3, 0.8, 0.13)):
                    k.put(C(a, b, r), sh(c, 0.25))
                put(T([(-0.62, 5.72), (-0.78, 6.75), (-0.36, 6.35), (0, 6.95), (0.36, 6.35), (0.78, 6.75), (0.62, 5.72)]), "#FFD23F", 0.08)
                for a in (-0.36, 0, 0.36):
                    k.put(C(a, 5.98, 0.1), acc[0])
            else:                                                             # a dinosaur, from the side
                sp = [(-3.6, 1.1), (-2.7, 2.0), (-2.0, 3.0), (-1.6, 4.1), (-1.2, 5.2), (-0.75, 6.3), (0.0, 7.15)]
                for (a, b), (a2, b2) in zip(sp, sp[1:]):
                    nx, ny = -(b2 - b), a2 - a
                    q = math.hypot(nx, ny)
                    put(M([(a, b), ((a + a2) / 2 + nx / q * 0.75, (b + b2) / 2 + ny / q * 0.75), (a2, b2)], 4), acc[2], 0.06)
                put(C(0.9, 0.35, 0.95, 0.5), sh(c, 0.25), 0.1)
                B_ = M([(-4.6, 0.3), (-3.4, 1.4), (-2.2, 2.8), (-1.5, 4.6), (-1.0, 6.2), (0.1, 7.25), (1.5, 7.2), (2.9, 6.5), (3.3, 5.7), (2.8, 5.1), (1.4, 4.9), (1.35, 4.1), (1.95, 2.7), (1.6, 0.9), (0.3, 0.1), (-1.6, 0.05), (-3.0, 0.0)], 8)
                put(B_, c, 0.28)
                k.put(_clip(B_, C(1.9, 2.4, 1.15, 2.1), AND), lt(c2, 0.2))
                for q in range(6):
                    k.put(_clip(_clip(B_, C(1.9, 2.4, 1.15, 2.1), AND), L([(0.6, 0.95 + 0.55 * q), (2.2, 0.8 + 0.55 * q)], 0.07), AND) or C(1.4, 2.0, 0.01), sh(c2, 0.2))
                put(C(-0.55, 1.35, 1.15, 1.3), c, 0.2)
                put(M([(-1.2, 0.5), (-1.0, -0.15), (0.3, -0.3), (1.1, -0.15), (0.9, 0.35), (0.1, 0.6)]), c, 0.1)
                for a in (0.4, 0.75):
                    line([(a, -0.22), (a + 0.05, 0.08)], 0.08)
                put(L([(0.9, 3.7), (1.7, 3.3), (2.2, 3.75)], 0.5, 6), c, 0.1)
                eye(1.35, 6.45, 0.42, 0.48)
                k.put(C(2.9, 6.05, 0.09, 0.12), ink)
                line([(1.7, 5.45), (2.4, 5.35), (3.12, 5.7)], 0.12)
                for a in (2.1, 2.6):
                    k.put(T([(a, 5.42), (a + 0.26, 5.45), (a + 0.12, 5.18)]), WHITE)
                k.put(C(1.55, 5.75, 0.34, 0.22), "#F7908A")
                for a, b, r in ((-1.6, 3.3, 0.28), (-0.9, 4.4, 0.24), (-2.6, 1.5, 0.24), (-0.6, 5.5, 0.2), (-1.4, 2.4, 0.18)):
                    k.put(C(a, b, r), sh(c, 0.25))
                put(L([(2.2, 3.75), (2.45, 5.0)], 0.1), ink, 0.0001, False)   # it was given a flower
                for q in range(6):
                    put(C(2.5 + 0.34 * math.cos(q * TAU / 6), 4.55 + 0.34 * math.sin(q * TAU / 6), 0.24), acc[4], 0.05, False)
                put(C(2.5, 4.55, 0.22), "#FFD23F", 0.04, False)
        ns.add(cx - 0.4, cy - 0.4, z0 + 0.0002, cx + 0.8, cy + 0.8, z0 + 6.0, beast)
        folk, corner = ns.folk, ns.corner
        fl = {"floor": ns.lawn}
        if who not in ("duck", "clown", "robot", "alien", "monster"):
            top = {"cat": 6.9, "bear": 7.0, "frog": 6.75, "dino": 7.05}[who]
            off = {"dino": 0.55}.get(who, 0.75 if who == "frog" else 0.0)
            if who != "frog":                                                 # one is brave
                folk(cx + 0.7 + off * 0.58, cy + 0.7 - off * 0.58, "cheer", z0 + top, extra=None, floor=coat[0])
        # a ladder, ropes, and everybody else
        for q in range(26):
            t = math.pi * (-0.12 + 1.24 * (q + 0.5) / 26) - math.pi / 4 + math.pi / 4
            r = 3.0 + 0.55 * (q % 2) + v(-0.1, 0.1)
            a, b = r * math.cos(t - math.pi / 4 + math.pi / 4 * 0), r * math.sin(t)
            # the half ring in front of it
            t = -math.pi / 4 + math.pi * (q + 0.5) / 26
            a, b = r * math.cos(t), r * math.sin(t)
            folk(cx + a, cy + b, ch(["photo", "point", "cheer", "wave", "photo", "phone", "stand", "jump"]), kid=q % 5 == 0, hold=ch([None] * 6 + ["balloons", "ice", "sign"]))
        for q in range(9):
            t = math.pi * 0.75 + math.pi * (q + 0.5) / 9
            folk(cx + 3.2 * math.cos(t), cy + 3.2 * math.sin(t), ch(["photo", "point", "cheer"]))
        for a, b in ((-1.15, 2.2), (2.2, -1.15), (0.9, 1.85), (1.85, 0.9)):
            folk(cx + 0.35 + a, cy + 0.35 + b, ch(["hug", "point", "cheer", "read"]), extra=None, **fl) if who not in ("duck", "clown", "robot", "alien", "monster") else None
        kd = ["kiosk", "busker", "bench", "dogs"]
        for q, (a, b) in enumerate(((3.35, -2.9), (-3.3, 2.2), (3.3, 2.3), (-0.6, 0.0))[:2]):
            corner(kd[q], cx + a, cy + b)
        ns.dog(cx + 2.4, cy + 2.6)
    return draw_it


GIANT = {"cat": (("#F2A04A", "#FFF0D8"), ("#8A93A8", "#F2F4F8"), ("#3E3A4A", "#F0E8E0")), "bear": (("#B87A4A", "#F0D0A0"), ("#F2A0B8", "#FFE4EA"), ("#8FA8D8", "#E4ECFA")), "duck": (("#FFD02E", "#FFF0A0"),), "frog": (("#6CC04A", "#F0F6C0"), ("#3FB0A0", "#E8F6D8")), "dino": (("#4FB88A", "#F6F0B8"), ("#7A8FE0", "#F6E8C8"), ("#F2805A", "#FFECC0"))}
NAME = {"cat": "Cat", "bear": "Teddy Bear", "duck": "Rubber Duck", "frog": "Frog", "dino": "Dinosaur"}


def giant_town(rng, W, H, pal=None):
    who = rng.choice(list(GIANT))
    coat = rng.choice(GIANT[who])
    doc, info = _city(rng, W, H, giant=_giants(who, coat))
    n = NAME[who]
    title = "Giant %s Sitting In The Middle Of A Busy Isometric City With Crowds, Shops And Traffic, Detailed Fun Illustration" % n
    return doc, _out("giant_town", "Giant %s In The City" % n, title, ["Giant %s" % n, "Busy Isometric City", "Search And Find Illustration"], "A huge %s has sat down in town, and everybody comes to look." % n.lower(),
                     ["giant", n.lower(), "city", "isometric", "crowd", "people", "funny", "cute", "surreal", "busy", "detailed", "toy", "street"], [coat[0], coat[1], "#E8404A", "#2F7FC8"], doc.background)


def giant_visitor(rng, W, H, pal=None):
    who = rng.choice(["robot", "alien", "monster"])
    coat = rng.choice({"robot": [("#F2603A", "#B8C8D8"), ("#3F8FD8", "#F2D08A"), ("#2FA88A", "#E8E0D0"), ("#F2B82E", "#A8B4CC")], "alien": [("#7ACB5A", "#E8F6B0"), ("#8A7AE0", "#E4DCFF"), ("#4FC0B8", "#E0F8E0"), ("#F27AB0", "#FFE4F0")], "monster": [("#F2C23A", "#FFFFFF"), ("#E86AA8", "#FFFFFF"), ("#F28A3A", "#FFFFFF"), ("#D8564A", "#FFFFFF")]}[who])
    doc, info = _city(rng, W, H, giant=_giants(who, coat))
    n = {"robot": "Robot", "alien": "Alien", "monster": "Furry Monster"}[who]
    title = "Giant Friendly %s In The Middle Of A Busy Isometric City With Crowds, Shops And Traffic, Funny Detailed Illustration" % n
    return doc, _out("giant_visitor", "Giant %s In The City" % n, title, ["Giant %s" % n, "Busy Isometric City", "Search And Find Illustration"], "A huge friendly %s visits the town, and everybody comes to say hello." % n.lower(),
                     ["giant", n.lower(), "city", "isometric", "crowd", "people", "funny", "friendly", "science fiction", "busy", "detailed", "street"], [coat[0], coat[1], "#E8404A", "#2F7FC8"], doc.background)


def giant_clown(rng, W, H, pal=None):
    c, c2 = rng.choice([("#F2502E", "#FFC62E"), ("#2FB07A", "#F77FBE"), ("#8A5AD8", "#FFD23F"), ("#FF5F9A", "#4FC0E8"), ("#2F8FE0", "#FF8A2E"), ("#F2A01E", "#7A5AD0")])
    melt = rng.random() < 0.6
    doc, info = _city(rng, W, H, giant=_giants("clown", (c, c2), melt=melt, split=rng.random() < 0.5))
    n = "Melting Clown" if melt else "Clown"
    title = "Giant %s Sitting In The Middle Of A Busy Isometric City With Crowds, Shops And Traffic, Funny Surreal Illustration" % n
    return doc, _out("giant_clown", "Giant %s In The City" % n, title, ["Giant %s" % n, "Busy Isometric City", "Funny Surreal Illustration"], "A huge %s has sat down in town, and everybody comes to look." % n.lower(),
                     ["clown", "giant", "city", "isometric", "crowd", "people", "funny", "surreal", "retro eyes", "busy", "detailed", "street"] + (["melting", "drips"] if melt else []), [c, c2, "#E8404A", "#2F7FC8"], doc.background)


# ---------------------------------------------------------------- two inks
#        paper, first ink (lines), second ink, light tint of the first
INKS = [("#FFFFFF", "#1A22D8", "#F0282E", "#B9C6FF"), ("#FFF8EC", "#0E5A56", "#FF6F61", "#A8DCD0"), ("#FFF6E0", "#3A1F78", "#FF9A1F", "#CDBDF2"), ("#FFFFFF", "#1C1A2E", "#FFC815", "#C9CCD8"), ("#FFF4F2", "#7A1240", "#FF5C8A", "#F9C2CE"), ("#F6FAF0", "#12407A", "#6CC24A", "#B4D8F0")]


def duo_city(rng, W, H, pal=None):
    paper, a, b, t = rng.choice(INKS)
    set_ = [(paper, paper, a, t, t, [b, a, paper, b, t, a, paper], [b, a, b, a, t], paper, "Two Inks")]
    doc, info = _city(rng, W, H, pals=set_, skins=[paper], hairs=[a, a, b, a, b, a, a, b, b], zoom=1.22)
    _two(doc, paper, a, b, t)
    title = "Two Color Isometric City Full Of People, Shops And Traffic, Bold Screen Print Style Illustration"
    return doc, _out("duo_city", "Busy City In Two Inks", title, ["Two Color Isometric City", "Busy Street With People", "Screen Print Illustration"], "Streets full of people and little stories, printed in two inks with one light tint.",
                     ["isometric", "city", "two color", "duotone", "screen print", "people", "crowd", "street", "shops", "graphic", "limited palette", "busy"], [a, b, t], paper)


def _two(doc, paper, a, b, t):
    """Every colour becomes the nearest of the paper, two inks and one tint."""
    inks = [paper, a, b, t]
    rgb = [_rgb(c) for c in inks]
    seen = {}

    def near(c):
        if c not in seen:
            q = _rgb(c)
            seen[c] = inks[min(range(4), key=lambda i: sum(w * (x - y) ** 2 for w, x, y in zip((0.3, 0.45, 0.25), q, rgb[i])))]
        return seen[c]
    for _n, shapes in doc.layers:
        for f in shapes:
            if f.fill:
                f.fill = near(f.fill)
            if f.stroke:
                f.stroke = near(f.stroke)
    doc.background = near(doc.background)


# ---------------------------------------------------------------- rooms like steps
#        gap (page), whites, ink, plants, water, room walls (7), bright things (5), window, name
HIVE = [("#2A2F55", "#F7F1E6", "#1E2036", "#5FB072", "#5FC4E4", ["#F28B6B", "#F7C85A", "#7FC4C0", "#E86A7A", "#8F8AD8", "#F4B6C4", "#6FA8DC"], ["#E8404A", "#2F6FC8", "#FFC62E", "#2FA07A", "#8A4AC8"], "#CFEFFA", "Bright"), ("#1C1838", "#F0EAF8", "#120E28", "#3F9A78", "#4FA0E0", ["#C8507A", "#4A58B8", "#E88A4A", "#2F8A90", "#7A4AA8", "#D8A83F", "#3F6A9A"], ["#FF5F7A", "#4FC8F0", "#FFD84A", "#5FE0A0", "#C07AFF"], "#FFE9A8", "Evening"), ("#7A4A3A", "#FFF6E8", "#3A1E1A", "#8FA84A", "#7AC0C0", ["#E8A05A", "#D8684A", "#F2D49A", "#8FB0A0", "#C88A7A", "#F6C0A0", "#7A9AA8"], ["#C8323A", "#1F7F8F", "#F2AE2E", "#5F8F3F", "#8A4A7A"], "#E6F4F0", "Warm")]


def _hive(rng, W, H, holiday=None, **print_):
    def scene(ns):
        k, I, F, B, add, folk, acc, ink, v, ch = ns.k, ns.I, ns.F, ns.B, ns.add, ns.folk, ns.acc, ns.ink, ns.v, ns.ch
        sh, lt, wood, stack, flat, walls, lawn, water, glass, pt = ns.sh, ns.lt, ns.wood, ns.stack, ns.flat, ns.walls, ns.lawn, ns.water, ns.glass, ns.pt
        a1, a2, a3, a4, a5 = acc
        s, X, Y = ns.s, ns.X, ns.Y
        D, h = 3.6, 2.3
        white = ns.walk

        class Room:
            def __init__(r, x, y, z, c, c2, fl):
                r.x, r.y, r.z, r.c, r.c2, r.fl, r.on = x, y, z, c, c2, fl, []
                r.floors = []

            def shell(r):
                x, y, z, c, c2 = r.x, r.y, r.z, r.c, r.c2

                def fl_():
                    F([(x, y, z), (x + D, y, z), (x + D, y + D, z), (x, y + D, z)], r.fl, lw=0.9)
                    for q in r.floors:
                        q()

                def wl():
                    F([(x, y, z), (x + D, y, z), (x + D, y, z + h), (x, y, z + h)], c, lw=0.9)
                    F([(x, y, z), (x, y + D, z), (x, y + D, z + h), (x, y, z + h)], c2, lw=0.9)
                    for q in r.on:
                        q()
                    F([(x, y + 0.0045, z), (x + D, y + 0.0045, z), (x + D, y + 0.0045, z + 0.14), (x, y + 0.0045, z + 0.14)], white, lw=0.5)
                    F([(x + 0.0045, y, z), (x + 0.0045, y + D, z), (x + 0.0045, y + D, z + 0.14), (x + 0.0045, y, z + 0.14)], mix(white, ink, 0.12), lw=0.5)
                    for A in ([(x, y, z + h), (x + D, y, z + h), (x + D, y - 0.13, z + h), (x - 0.13, y - 0.13, z + h)], [(x, y, z + h), (x, y + D, z + h), (x - 0.13, y + D, z + h), (x - 0.13, y - 0.13, z + h)]):
                        F(A, white, lw=0.6)
                add(x, y, z, x + D, y + D, z, fl_)
                add(x - 0.0001, y - 0.0001, z, x + D, y, z + h, wl)

            # ---- on the walls: w = "y" (left to right at the back) or "x"
            def P(r, w, a, q, e=0.004):
                return (r.x + a, r.y + e, r.z + q) if w == "y" else (r.x + e, r.y + a, r.z + q)

            def rect(r, w, a0, q0, a1_, q1, c, e=0.004, lw=0.8):
                c = c if w == "y" else sh(c, 0.12)
                r.on.append(lambda: F([r.P(w, a0, q0, e), r.P(w, a1_, q0, e), r.P(w, a1_, q1, e), r.P(w, a0, q1, e)], c, lw > 0, lw or 1))

            def disc(r, w, a, q, rad, c, e=0.006, lw=0.7):
                r.on.append(lambda: F([r.P(w, a + rad * math.cos(TAU * i / 36), q + rad * math.sin(TAU * i / 36), e) for i in range(36)], c, lw > 0, lw or 1))

            def window(r, w, a, q, wd=1.0, ht=0.95, night=False):
                r.rect(w, a - 0.06, q - 0.06, a + wd + 0.06, q + ht + 0.06, white)
                r.rect(w, a, q, a + wd, q + ht, "#1F2A5A" if night else glass, 0.006, 0.5)
                if night:
                    r.disc(w, a + wd * 0.68, q + ht * 0.66, 0.16, "#FFF0B0", 0.008, 0)
                    for i in range(5):
                        r.disc(w, a + wd * (0.12 + 0.2 * i % 0.9), q + ht * (0.2 + 0.33 * i % 0.75), 0.022, WHITE, 0.008, 0)
                else:
                    r.on.append(lambda: [F([r.P(w, a + wd * p, q + 0.03, 0.008), r.P(w, a + wd * (p + g), q + 0.03, 0.008), r.P(w, a + wd * (p + g + 0.3), q + ht - 0.03, 0.008), r.P(w, a + wd * (p + 0.3), q + ht - 0.03, 0.008)], WHITE, False) for p, g in ((0.12, 0.16), (0.4, 0.08))])
                r.on.append(lambda: (I.line([r.P(w, a + wd / 2, q, 0.01), r.P(w, a + wd / 2, q + ht, 0.01)], 1.6, white), I.line([r.P(w, a, q + ht / 2, 0.01), r.P(w, a + wd, q + ht / 2, 0.01)], 1.6, white)))

            def picture(r, w, a, q, wd=0.6, ht=0.7):
                c = ch(acc)
                r.rect(w, a, q, a + wd, q + ht, ch([white, wood, ink]))
                r.rect(w, a + 0.07, q + 0.07, a + wd - 0.07, q + ht - 0.07, lt(c, 0.5), 0.006, 0.5)
                t = rng.randrange(3)
                if t == 0:
                    r.disc(w, a + wd / 2, q + ht / 2, min(wd, ht) * 0.27, c, 0.008, 0)
                elif t == 1:
                    r.on.append(lambda: F([r.P(w, a + 0.1, q + 0.1, 0.008), r.P(w, a + wd - 0.1, q + 0.1, 0.008), r.P(w, a + wd / 2, q + ht - 0.15, 0.008)], c, False))
                else:
                    r.on.append(lambda: F([r.P(w, a + wd / 2 + p, q + ht / 2 - p2, 0.008) for p, p2 in _star(0, 0, min(wd, ht) * 0.32, 5, 0.5)], c, False))

            def tiles(r, w, c, n=12, q1=h):
                def dr():
                    d = D / n
                    m_ = int(q1 / d)
                    for i in range(n):
                        for j in range(m_):
                            if (i + j) % 2:
                                F([r.P(w, d * i, d * j, 0.003), r.P(w, d * i + d, d * j, 0.003), r.P(w, d * i + d, d * j + d, 0.003), r.P(w, d * i, d * j + d, 0.003)], c if w == "y" else sh(c, 0.12), False)
                r.on.insert(0, dr)

            def stripes(r, c, n=9):
                def dr():
                    for w in ("y", "x"):
                        for i in range(n):
                            F([r.P(w, D * (i + 0.25) / n, 0.14, 0.003), r.P(w, D * (i + 0.75) / n, 0.14, 0.003), r.P(w, D * (i + 0.75) / n, h, 0.003), r.P(w, D * (i + 0.25) / n, h, 0.003)], c if w == "y" else sh(c, 0.12), False)
                r.on.insert(0, dr)

            def check(r, c, n=8):
                def dr():
                    d = D / n
                    for i in range(n):
                        for j in range(n):
                            if (i + j) % 2:
                                F([(r.x + d * i, r.y + d * j, r.z), (r.x + d * i + d, r.y + d * j, r.z), (r.x + d * i + d, r.y + d * j + d, r.z), (r.x + d * i, r.y + d * j + d, r.z)], c, False)
                r.floors.append(dr)

            def planks(r):
                r.floors.append(lambda: [I.line([(r.x, r.y + D * i / 9, r.z), (r.x + D, r.y + D * i / 9, r.z)], 0.5, sh(r.fl, 0.25)) for i in range(1, 9)])

            def rug(r, a, b, w, d, c, c2):
                R = lambda g, col, lw: F([(r.x + a + g, r.y + b + g, r.z), (r.x + a + w - g, r.y + b + g, r.z), (r.x + a + w - g, r.y + b + d - g, r.z), (r.x + a + g, r.y + b + d - g, r.z)], col, lw)
                r.floors.append(lambda: (R(0, c, True), R(0.12, c2, False), R(0.2, c, False)))

            def b(r, a, b, q, w, d, ht, c, top=None):
                ns.solid(r.x + a, r.y + b, r.z + q, w, d, ht, c, top)

            def p(r, a, b, act, q=0.0, **o):
                o.setdefault("floor", r.fl)
                if not holiday or "wear" in o:
                    o.setdefault("hat", None if rng.random() < 0.8 else ch(["cap", "beanie", "phones"]))
                o.setdefault("extra", None)
                folk(r.x + a, r.y + b, act, r.z + q, h=o.pop("h", 1.22), **o)

            def tube(r, a, b, q, rad, ht, c, cap=None, r2=None):
                kw = {}
                if cap:
                    kw["cap"] = cap
                if r2 is not None:
                    kw["r2"] = r2
                add(r.x + a - rad, r.y + b - rad, r.z + q, r.x + a + rad, r.y + b + rad, r.z + q + ht, lambda: I.tube((r.x + a, r.y + b, r.z + q), rad, ht, "z", c, **kw))

            def pic(r, a, b, q, size, fn, tall=0.8):
                """An upright flat drawing at a place in the room."""
                add(r.x + a - 0.12, r.y + b - 0.12, r.z + q, r.x + a + 0.12, r.y + b + 0.12, r.z + q + tall, lambda: fn(*flat(r.x + a, r.y + b, r.z + q, size)))

            def plant(r, a, b, size=1.0, q=0.0):
                c = ch([a1, white, a2, a3])
                g = ch([lawn, mix(lawn, a4, 0.5)])

                def dr(T, L, C):
                    st = [(T([(-0.05, 0.3), (e * 0.35 - 0.04, 0.75 + 0.35 * f), (e * 0.62, 0.95 + 0.5 * f), (e * 0.42 + 0.06, 0.62 + 0.3 * f), (0.05, 0.3)], 5), g if i % 2 else lt(g, 0.15)) for i, (e, f) in enumerate(((-1, 0.1), (1, 0.15), (-0.6, 0.7), (0.65, 0.75), (0.05, 1.0)))]
                    stack(st + [(T([(-0.24, 0.36), (0.24, 0.36), (0.17, 0.0), (-0.17, 0.0)]), c)])
                r.pic(a, b, q, size, dr, 1.4 * size)

            def cat(r, a, b, q=0.0, c=None):
                c = c or ch(["#2A2630", "#F2A04A", "#F4F0E8", "#8A8794"])

                def dr(T, L, C):
                    stack([(L([(-0.3, 0.2), (-0.62, 0.36), (-0.55, 0.78)], 0.12, 6), c), (C(0, 0.35, 0.32, 0.36), c), (C(0.06, 0.82, 0.26, 0.22), c), (T([(-0.17, 0.9), (-0.15, 1.2), (0.03, 1.02)]), c), (T([(0.29, 0.9), (0.27, 1.2), (0.09, 1.02)]), c)])
                    for e in (-0.03, 0.16):
                        k.put(C(e, 0.84, 0.035, 0.045), ink if c != "#2A2630" else "#FFE36A")
                r.pic(a, b, q, 0.62, dr, 0.7)

            def lamp(r, a, b, c):
                add(r.x + a - 0.1, r.y + b - 0.1, r.z, r.x + a + 0.1, r.y + b + 0.1, r.z + 1.7, lambda: (I.tube((r.x + a, r.y + b, r.z), 0.16, 0.05, "z", ink), I.line([(r.x + a, r.y + b, r.z), (r.x + a, r.y + b, r.z + 1.3)], 1.8), I.tube((r.x + a, r.y + b, r.z + 1.25), 0.3, 0.36, "z", c, r2=0.17, cap="#FFF6C8")))

            def shelf(r, w, a0, a1_, q0, rows, dep=0.3):
                """Shelves with books and things."""
                x0, y0 = (r.x + a0, r.y) if w == "y" else (r.x, r.y + a0)
                wd, dp = (a1_ - a0, dep) if w == "y" else (dep, a1_ - a0)
                ht = 0.44 * rows + 0.06

                def dr():
                    B(x0, y0, r.z + q0, wd, dp, ht, wood)
                    e = dep + 0.003
                    for j in range(rows):
                        q = q0 + 0.06 + 0.44 * j
                        c = sh(wood, 0.45)
                        F([r.P(w, a0 + 0.05, q, e), r.P(w, a1_ - 0.05, q, e), r.P(w, a1_ - 0.05, q + 0.38, e), r.P(w, a0 + 0.05, q + 0.38, e)], c, lw=0.6)
                        u = a0 + 0.08
                        while u < a1_ - 0.16:
                            t = v(0.07, 0.13)
                            if rng.random() < 0.88:
                                hh = v(0.22, 0.33)
                                bc = ch(acc + [white, walls[0]])
                                F([r.P(w, u, q, e + 0.003), r.P(w, u + t, q, e + 0.003), r.P(w, u + t, q + hh, e + 0.003), r.P(w, u, q + hh, e + 0.003)], bc if w == "y" else sh(bc, 0.12), lw=0.4)
                            u += t + 0.008
                add(x0, y0, r.z + q0, x0 + wd, y0 + dp, r.z + q0 + ht, dr)

            def table(r, a, b, w, d, ht=0.55, c=None):
                c = c or wood
                for e, g in ((0.03, 0.03), (w - 0.11, 0.03), (0.03, d - 0.11), (w - 0.11, d - 0.11)):
                    r.b(a + e, b + g, 0, 0.08, 0.08, ht - 0.07, sh(c, 0.25))
                r.b(a, b, ht - 0.07, w, d, 0.07, c)

            def bulbs(r, w="y"):
                cs = acc
                r.on.append(lambda: (I.line([r.P(w, D * i / 24, h - 0.2 - 0.16 * math.sin(math.pi * (i % 8) / 8), 0.01) for i in range(25)], 0.8), [k.put(k.ell(*I.p(*r.P(w, D * i / 24, h - 0.24 - 0.16 * math.sin(math.pi * (i % 8) / 8), 0.01)), 0.05 * s), cs[i % 5]) for i in range(1, 24, 2)]))

        # ------------------------------------------------ who lives where
        def living(r):
            c = ch(acc)
            r.planks()
            r.rug(0.9, 1.2, 2.0, 1.7, a3, a1)
            r.picture("y", 0.6, 1.25, 0.7, 0.65)
            r.picture("y", 1.5, 1.35, 0.5, 0.5)
            r.window("x", 1.3, 1.05, 1.2, 0.85)
            r.b(0.4, 0.15, 0.0, 2.1, 0.25, 0.95, lt(c, 0.12))
            r.b(0.4, 0.4, 0.0, 2.1, 0.6, 0.42, c)
            r.p(0.95, 1.19, "sit", 0.04, f=1)
            r.p(1.65, 1.19, "sit", 0.12, f=-1, kid=True)
            r.cat(2.2, 0.72, 0.42)
            r.b(1.3, 1.95, 0, 0.9, 0.55, 0.32, white)
            r.tube(1.6, 2.2, 0.32, 0.1, 0.16, a1)
            r.lamp(3.0, 0.4, a3)
            r.plant(0.4, 2.9, 1.1)
            r.b(2.9, 1.5, 0, 0.35, 1.2, 0.35, wood)
            r.b(3.05, 1.6, 0.36, 0.1, 1.0, 0.62, ink)

        def kitchen(r):
            r.check(lt(r.fl, 0.5) if luminance(r.fl) < 0.6 else a1, 9)
            r.tiles("y", lt(r.c, 0.35), 18, 1.6)
            r.b(0.1, 0.1, 0, 0.75, 0.65, 1.75, a1 if r.c != a1 else a2)
            add(r.x + 0.851, r.y + 0.1, r.z + 0.2, r.x + 0.852, r.y + 0.75, r.z + 1.6, lambda: (I.line([(r.x + 0.854, r.y + 0.1, r.z + 0.75), (r.x + 0.854, r.y + 0.75, r.z + 0.75)], 1.2), I.line([(r.x + 0.854, r.y + 0.62, r.z + 0.85), (r.x + 0.854, r.y + 0.62, r.z + 1.2)], 2.0), I.line([(r.x + 0.854, r.y + 0.62, r.z + 0.4), (r.x + 0.854, r.y + 0.62, r.z + 0.65)], 2.0)))
            r.b(0.9, 0.1, 0, 2.6, 0.6, 0.72, white, lt(wood, 0.2))
            for a in (1.0, 1.65, 2.3, 2.95):
                add(r.x + a, r.y + 0.701, r.z + 0.1, r.x + a + 0.5, r.y + 0.702, r.z + 0.6, lambda a=a: (F([(r.x + a, r.y + 0.703, r.z + 0.1), (r.x + a + 0.5, r.y + 0.703, r.z + 0.1), (r.x + a + 0.5, r.y + 0.703, r.z + 0.6), (r.x + a, r.y + 0.703, r.z + 0.6)], lt(a2, 0.3), lw=0.6), I.line([(r.x + a + 0.14, r.y + 0.705, r.z + 0.5), (r.x + a + 0.36, r.y + 0.705, r.z + 0.5)], 1.2)))
            r.b(1.0, 0.1, 1.5, 2.4, 0.35, 0.5, a3)
            r.tube(1.35, 0.4, 0.72, 0.18, 0.22, ink)
            r.tube(2.75, 0.4, 0.72, 0.2, 0.16, a1)
            r.pic(1.35, 0.4, 0.98, 1, lambda T, L, C: [k.put(L([(e, 0), (e + 0.07, 0.12), (e - 0.05, 0.24), (e + 0.04, 0.36)], 0.045, 6), white) for e in (-0.07, 0.07)], 0.4)
            r.window("x", 1.4, 1.0)
            r.p(1.9, 1.05, "hold", hat="chef", wear="vest", top=WHITE)
            r.table(1.3, 1.9, 1.5, 0.95)
            for a, b, c in ((1.6, 2.15, a1), (2.1, 2.4, a3), (2.5, 2.1, lawn)):
                r.tube(a, b, 0.55, 0.15, 0.06, white)
                r.tube(a, b, 0.61, 0.09, 0.09, c)
            r.p(0.8, 2.4, "point", kid=True)
            r.plant(3.2, 3.1, 0.9)

        def bath(r):
            r.check(lt(water, 0.35), 12)
            r.tiles("y", lt(water, 0.45), 14, 1.5)
            r.tiles("x", lt(water, 0.45), 14, 1.5)
            r.window("x", 1.9, 1.15, 0.8, 0.75)
            sk = ch(ns.SK)
            r.p(1.3, 0.72, "cheer", 0.1, wear="tee", top=sk, skin=sk, hat=None, style="bun")
            r.b(0.35, 1.01, 0.12, 2.0, 0.12, 0.5, white)

            def foam():
                P = [I.p(r.x + 0.55 + 0.16 * q, r.y + 0.96, r.z + 0.6 + 0.05 * (q % 2)) for q in range(11)]
                stack([(k.ell(*p, (0.12 + 0.03 * (q % 3)) * s), WHITE) for q, p in enumerate(P)], 0.5)
            r.b(0.35, 0.2, 0.12, 2.0, 0.1, 0.5, white)
            add(r.x + 0.4, r.y + 0.9, r.z + 0.3, r.x + 2.3, r.y + 1.0, r.z + 0.8, foam)
            r.b(0.35, 0.3, 0.12, 0.1, 0.7, 0.5, white)
            r.b(2.25, 0.3, 0.12, 0.1, 0.7, 0.5, white)
            r.pic(0.6, 1.5, 0.0, 0.6, lambda T, L, C: stack([(T([(-0.4, 0.3), (-0.5, 0.6), (0.1, 0.45), (0.45, 0.5), (0.4, 0.1), (-0.2, 0.05)], 5), "#FFD02E"), (C(0.25, 0.68, 0.24), "#FFD02E"), (T([(0.45, 0.74), (0.72, 0.68), (0.45, 0.58)]), "#F2702E")]), 0.6)
            r.b(0.05, 2.3, 0.0, 0.5, 0.8, 0.75, white)
            r.rect("x", 2.3, 1.05, 3.1, 1.9, glass)
            r.rug(1.3, 1.6, 1.3, 0.8, a1, a3)
            r.p(2.4, 2.4, "stand", wear="dress", top=WHITE, style="long", hat=None)
            r.b(2.9, 0.2, 0, 0.55, 0.6, 0.45, white)
            r.b(2.9, 0.2, 0.45, 0.55, 0.2, 0.5, white)
            r.plant(3.1, 3.2, 0.8)

        def bedroom(r):
            c = ch(acc)
            r.planks()
            r.rug(1.9, 1.0, 1.4, 1.9, a5, a3)
            r.window("y", 1.8, 1.0, 1.1, 0.95, night=True)
            r.picture("x", 0.6, 1.3)
            r.b(0.15, 0.15, 0, 0.14, 1.7, 1.05, wood)
            r.b(0.29, 0.2, 0.0, 2.3, 1.6, 0.4, white)
            r.b(0.35, 0.45, 0.4, 0.5, 1.0, 0.14, WHITE)
            r.b(1.02, 0.2, 0.4, 1.6, 1.62, 0.2, c)
            skin, hair = ch(ns.SK), ch(ns.HR[:6])
            r.pic(0.72, 1.05, 0.54, 1.0, lambda T, L, C: (stack([(C(0, 0.1, 0.17, 0.16), skin), (T([(-0.18, 0.1), (-0.13, 0.27), (0.1, 0.28), (0.17, 0.14), (0.0, 0.2)], 5), hair)], 0.6), k.put(L([(-0.02, 0.07), (0.03, 0.05), (0.07, 0.07)], 0.018, 4), ink)), 0.3)
            r.pic(0.9, 0.9, 1.1, 1.0, lambda T, L, C: [k.put(T([(a, b), (a + q, b), (a + q, b - q * 0.22), (a + q * 0.4, b - q * 0.8), (a + q, b - q * 0.8), (a + q, b - q), (a, b - q), (a, b - q * 0.8), (a + q * 0.6, b - q * 0.22), (a, b - q * 0.22)]), white) for a, b, q in ((0.0, 0.2, 0.14), (0.18, 0.42, 0.19), (0.42, 0.72, 0.25))], 0.7)
            r.cat(2.2, 0.9, 0.6)
            r.b(0.15, 2.0, 0, 0.5, 0.5, 0.45, wood)
            r.tube(0.4, 2.25, 0.45, 0.14, 0.28, a3, r2=0.08, cap="#FFF6C8")
            r.b(0.15, 2.7, 0, 0.6, 0.75, 1.5, lt(wood, 0.25))
            r.plant(3.1, 0.45, 1.1)
            r.b(2.5, 2.9, 0, 0.3, 0.2, 0.1, a1)
            r.b(2.95, 3.0, 0, 0.3, 0.2, 0.1, a1)

        def gamer(r):
            r.stripes(sh(r.c, 0.15))
            r.bulbs("y")
            r.table(0.4, 0.15, 2.4, 0.75, 0.62, ink)
            for a in (0.55, 1.45):
                r.b(a, 0.25, 0.72, 0.8, 0.06, 0.5, ink)
                add(r.x + a + 0.04, r.y + 0.311, r.z + 0.76, r.x + a + 0.76, r.y + 0.312, r.z + 1.18, lambda a=a, c=ch([a4, a5, a1]): (F([(r.x + a + 0.05, r.y + 0.313, r.z + 0.77), (r.x + a + 0.75, r.y + 0.313, r.z + 0.77), (r.x + a + 0.75, r.y + 0.313, r.z + 1.17), (r.x + a + 0.05, r.y + 0.313, r.z + 1.17)], c, False), F([(r.x + a + 0.05, r.y + 0.314, r.z + 0.77), (r.x + a + 0.75, r.y + 0.314, r.z + 0.77), (r.x + a + 0.75, r.y + 0.314, r.z + 0.87), (r.x + a + 0.45, r.y + 0.314, r.z + 1.03), (r.x + a + 0.25, r.y + 0.314, r.z + 0.89)], a3, False)))
            r.b(1.15, 1.02, 0.0, 0.55, 0.45, 0.38, a1)
            r.p(1.42, 1.66, "sit", 0.0, hat="phones", f=1)
            r.picture("x", 0.6, 1.0, 0.7, 0.9)
            r.picture("x", 1.6, 1.0, 0.7, 0.9)
            r.shelf("x", 2.5, 3.4, 0.0, 2)
            for i, (a, b) in enumerate(((2.8, 2.6), (3.05, 2.75), (2.85, 2.95))):
                r.b(a, b, 0.0, 0.3, 0.3, 0.12 + 0.05 * i, (a3, "#D8A868", a1)[i])
            r.tube(2.2, 2.6, 0, 0.42, 0.3, a5, r2=0.3)
            r.p(2.2, 2.62, "sit", 0.05, hold="tray")
            r.cat(1.2, 2.9)

        def band(r):
            r.rug(0.5, 0.6, 2.7, 2.4, a1, a3)
            r.tiles("y", sh(r.c, 0.12), 12)
            r.p(1.3, 0.55, "cheer", 0.05)

            def drums(x=r.x + 1.3, y=r.y + 0.95, z=r.z):
                I.tube((x - 0.3, y - 0.1, z), 0.2, 0.42, "z", a2, cap=WHITE)
                I.tube((x + 0.35, y - 0.1, z), 0.2, 0.42, "z", a2, cap=WHITE)
                I.disc((x, y + 0.1, z + 0.32), 0.32, "y", a2)
                I.disc((x, y + 0.104, z + 0.32), 0.26, "y", WHITE, False)
                for e in (-0.6, 0.62):
                    I.line([(x + e, y, z), (x + e, y, z + 0.85)], 1.2)
                    I.disc((x + e, y, z + 0.86), 0.24, "z", a3, lw=0.6)
            add(r.x + 0.6, r.y + 0.72, r.z, r.x + 2.1, r.y + 1.06, r.z + 0.9, drums)
            r.p(0.7, 1.9, "guitar", style="long")
            r.p(1.7, 2.3, "sing")
            r.p(2.6, 1.6, "guitar", f=-1)
            for a in (2.75,):
                r.b(a, 0.15, 0, 0.7, 0.4, 0.8, mix(ink, WHITE, 0.12))
                add(r.x + a + 0.05, r.y + 0.551, r.z + 0.05, r.x + a + 0.65, r.y + 0.552, r.z + 0.7, lambda a=a: (I.disc((r.x + a + 0.35, r.y + 0.553, r.z + 0.36), 0.25, "y", mix(ink, WHITE, 0.35)), I.disc((r.x + a + 0.35, r.y + 0.555, r.z + 0.36), 0.11, "y", a1, False)))
            r.picture("x", 0.5, 1.0, 0.7, 0.9)
            r.picture("x", 1.6, 1.15, 0.8, 0.8)
            r.bulbs("x")
            r.cat(3.1, 2.9)

        def studio(r):
            r.planks()
            r.window("x", 0.6, 0.9, 1.6, 1.1)
            for a, q, w, t in ((0.3, 1.1, 0.8, 0.8), (1.3, 1.3, 0.6, 0.6), (2.1, 1.0, 1.0, 0.95)):
                r.picture("y", a, q, w, t)

            def easel(x=r.x + 1.5, y=r.y + 1.5, z=r.z):
                I.line([(x - 0.3, y, z), (x, y - 0.12, z + 1.4), (x + 0.3, y, z)], 1.8, wood)
                F([(x - 0.42, y + 0.02, z + 0.45), (x + 0.42, y + 0.02, z + 0.45), (x + 0.42, y + 0.02, z + 1.25), (x - 0.42, y + 0.02, z + 1.25)], WHITE)
                I.disc((x - 0.1, y + 0.023, z + 0.9), 0.22, "y", a1, False)
                F([(x - 0.36, y + 0.025, z + 0.5), (x + 0.36, y + 0.025, z + 0.5), (x + 0.36, y + 0.025, z + 0.66), (x, y + 0.025, z + 0.8), (x - 0.36, y + 0.025, z + 0.62)], a2, False)
            add(r.x + 1.05, r.y + 1.38, r.z, r.x + 1.95, r.y + 1.53, r.z + 1.4, easel)
            r.p(1.9, 2.0, "point", f=-1, hat="beanie", hatc=a1)
            r.b(0.3, 0.3, 0, 0.7, 0.7, 0.35, white)
            r.p(0.65, 0.68, "dance", 0.35)
            r.table(2.6, 0.5, 0.8, 1.3, 0.55, white)
            for i in range(5):
                r.tube(2.85 + 0.27 * (i % 2), 0.75 + 0.2 * i, 0.55, 0.08, 0.16, WHITE, cap=acc[i])
            for i in range(4):
                a, b = 1.0 + 0.6 * i, 2.7 + 0.25 * (i % 2)
                r.floors.append(lambda a=a, b=b, i=i: F([(r.x + a + (0.2 + 0.05 * math.sin(3 * t)) * math.cos(t), r.y + b + (0.16 + 0.04 * math.cos(4 * t)) * math.sin(t), r.z) for t in (TAU * q / 24 for q in range(24))], acc[i], False))
            r.plant(0.4, 3.1, 1.0)

        def gym(r):
            r.check(sh(r.fl, 0.12), 6)
            r.rect("y", 0.4, 0.5, 2.9, 1.95, glass)
            r.on.append(lambda: [I.line([r.P("y", a, 0.6, 0.01), r.P("y", a + 0.6, 1.85, 0.01)], 3.0, WHITE) for a in (0.7, 0.95)])
            r.b(0.3, 0.9, 0, 1.3, 0.55, 0.14, ink)
            r.b(1.5, 0.9, 0.14, 0.1, 0.55, 0.85, a1)
            r.p(0.9, 1.15, "run", 0.14, wear="shorts", floor=ink)
            r.b(2.1, 0.9, 0, 1.2, 0.35, 0.3, a1)

            def bar(x=r.x + 1.2, y=r.y + 2.6, z=r.z + 1.36):
                I.line([(x - 0.75, y, z), (x + 0.75, y, z)], 2.4, mix(ink, WHITE, 0.4))
                for e in (-0.7, -0.58, 0.58, 0.7):
                    I.disc((x + e, y, z), 0.26 if abs(e) < 0.65 else 0.2, "x", (a2, a3)[abs(e) < 0.65])
            r.p(1.2, 2.5, "cheer", wear="shorts", hat=None, beard=True)
            add(r.x + 0.4, r.y + 2.7, r.z + 1.1, r.x + 2.0, r.y + 2.72, r.z + 1.7, bar)
            r.floors.append(lambda: F([(r.x + 2.3, r.y + 1.9, r.z), (r.x + 3.2, r.y + 1.9, r.z), (r.x + 3.2, r.y + 3.3, r.z), (r.x + 2.3, r.y + 3.3, r.z)], a5))
            r.p(2.75, 2.6, "yoga", floor=a5, wear="tee")
            for i in range(3):
                r.tube(0.25, 1.9 + 0.5 * i, 0, 0.2, 0.36, acc[i])

        def library(r):
            r.planks()
            r.shelf("y", 0.35, 3.5, 0.0, 4)
            r.shelf("x", 0.35, 2.3, 0.0, 4)
            r.rug(1.1, 1.2, 1.9, 1.7, a4, a3)

            def ladder(x=r.x + 2.7, y=r.y + 0.32, z=r.z):
                for e in (0, 0.34):
                    I.line([(x + e, y + 0.45, z), (x + e, y, z + 1.75)], 1.9, "#F2D8A0")
                for i in range(7):
                    t = (i + 0.5) / 7
                    I.line([(x, y + 0.45 * (1 - t), z + 1.75 * t), (x + 0.34, y + 0.45 * (1 - t), z + 1.75 * t)], 1.4, "#F2D8A0")
            add(r.x + 2.7, r.y + 0.31, r.z, r.x + 3.05, r.y + 0.78, r.z + 1.7, ladder)
            r.p(2.87, 0.95, "point", 0.55)
            r.b(1.0, 1.35, 0, 0.8, 0.2, 0.95, a1)
            r.b(1.0, 1.55, 0, 0.8, 0.55, 0.4, a1)
            r.p(1.4, 2.29, "sit", 0.04, f=1, style="bald", beard="#FFFFFF")
            r.lamp(0.75, 2.6, a3)
            for i in range(5):
                r.b(2.5 + 0.03 * (i % 2), 2.4, 0.13 * i, 0.42, 0.34, 0.13, acc[i])
            r.cat(2.7, 2.56, 0.65)
            r.p(1.9, 3.1, "read", kid=True)

        def green(r):
            r.window("y", 0.4, 0.7, 1.3, 1.3)
            r.window("y", 2.0, 0.7, 1.3, 1.3)
            r.window("x", 0.5, 0.7, 1.3, 1.3)
            r.check(lt(lawn, 0.3), 9)
            r.table(0.4, 0.2, 2.9, 0.55, 0.5, wood)
            for i in range(5):
                r.plant(0.7 + 0.58 * i, 0.48, v(0.6, 0.85), 0.5)
            for a, b, q in ((0.35, 1.5, 1.3), (0.4, 2.4, 1.0), (0.45, 3.1, 1.25), (3.1, 1.5, 1.2), (3.2, 2.9, 1.0), (1.9, 3.2, 0.8)):
                r.plant(a, b, q)
            r.p(1.6, 1.8, "hold", hat="straw", hold=None, wear="vest")
            r.pic(1.95, 2.05, 0.35, 0.8, lambda T, L, C: stack([(L([(0.2, 0.2), (0.55, 0.42)], 0.09), a1), (T([(-0.2, 0), (0.24, 0), (0.2, 0.36), (-0.16, 0.36)]), a1)]), 0.5)
            r.b(2.2, 2.2, 0, 0.6, 0.5, 0.22, wood, "#6A4428")
            r.cat(1.0, 2.8)

        def laundry(r):
            r.check(lt(a2, 0.6), 8)
            for i in range(3):
                a = 0.3 + 1.0 * i
                r.b(a, 0.15, 0, 0.85, 0.7, 1.0, white)
                add(r.x + a, r.y + 0.851, r.z + 0.05, r.x + a + 0.85, r.y + 0.852, r.z + 0.95, lambda a=a, i=i: (I.disc((r.x + a + 0.42, r.y + 0.853, r.z + 0.45), 0.3, "y", mix(ink, WHITE, 0.4)), I.disc((r.x + a + 0.42, r.y + 0.855, r.z + 0.45), 0.23, "y", water), I.disc((r.x + a + 0.36, r.y + 0.857, r.z + 0.4), 0.11, "y", acc[i], False), F([(r.x + a + 0.1, r.y + 0.854, r.z + 0.82), (r.x + a + 0.4, r.y + 0.854, r.z + 0.82), (r.x + a + 0.4, r.y + 0.854, r.z + 0.9), (r.x + a + 0.1, r.y + 0.854, r.z + 0.9)], acc[(i + 1) % 5], False)))
                r.b(a + 0.15, 0.25, 1.0, 0.4, 0.35, 0.22, acc[(i + 2) % 5])

            def line(x=r.x + 0.25, y=r.y + 1.3, z=r.z):
                I.line([(x, y, z + 1.6), (x, y + 2.1, z + 1.6)], 1.0)
                for i in range(5):
                    b = y + 0.1 + 0.42 * i
                    c = sh(acc[i], 0.1)
                    F([(x, b, z + 1.6), (x, b + 0.32, z + 1.6), (x, b + 0.32, z + 1.05 + 0.12 * (i % 2)), (x, b, z + 1.05 + 0.12 * (i % 2))], c, lw=0.7)
            add(r.x + 0.24, r.y + 1.3, r.z + 1.0, r.x + 0.26, r.y + 3.4, r.z + 1.62, line)
            r.p(1.3, 1.5, "read")
            r.b(1.9, 1.6, 0, 0.6, 0.45, 0.32, a3)
            r.pic(2.2, 1.82, 0.34, 1.0, lambda T, L, C: stack([(C(-0.12, 0.06, 0.16, 0.12), a1), (C(0.12, 0.08, 0.16, 0.12), a2), (C(0, 0.16, 0.14, 0.1), WHITE)]), 0.3)
            r.p(2.6, 2.4, "carry", hold="box")
            r.p(1.3, 2.7, "dance")
            r.cat(3.1, 1.3)

        def dining(r):
            r.planks()
            r.stripes(lt(r.c, 0.22))
            r.picture("y", 1.2, 1.1, 1.2, 0.8)
            r.window("x", 1.1, 1.0, 1.2, 0.9)
            for a, b, f in ((0.85, 1.35, 1), (1.65, 1.05, 1), (2.4, 1.05, -1)):
                r.p(a, b, "sit", 0.1, f=f)
            r.table(1.1, 1.35, 1.7, 1.1, 0.6, white)
            r.tube(1.95, 1.9, 0.6, 0.3, 0.05, white)
            r.pic(1.95, 1.9, 0.66, 1, lambda T, L, C: stack([(C(0, 0.12, 0.26, 0.17), "#C87A3A"), (L([(0.2, 0.12), (0.38, 0.22)], 0.07), WHITE)]), 0.3)
            for a, b, c in ((1.35, 1.6, a1), (2.5, 1.6, a2), (1.4, 2.2, a3), (2.5, 2.2, a4)):
                r.tube(a, b, 0.6, 0.12, 0.03, white)
                r.tube(a + 0.2, b - 0.1, 0.6, 0.05, 0.16, c)
            r.tube(3.15, 1.75, 0, 0.2, 0.38, a1)
            r.p(3.15, 2.13, "sit", 0.0, f=-1)
            r.p(1.5, 2.95, "hold", hold="tray", wear="suit", top=ink)
            r.lamp(0.4, 0.45, a1)
            r.plant(3.15, 0.5, 1.2)

        def nursery(r):
            r.rug(0.7, 1.0, 2.4, 2.1, a2, a3)
            for i in range(7):
                r.on.append(lambda i=i: F([r.P("y", 0.35 + 0.5 * i + p, 1.65 + 0.22 * (i % 2) - p2, 0.006) for p, p2 in _star(0, 0, 0.13, 5, 0.5)], (a3, white, a1)[i % 3], False))
            r.b(0.2, 0.2, 0, 1.9, 0.75, 0.32, a1)
            r.b(0.2, 0.2, 1.05, 1.9, 0.75, 0.16, a1, a3)
            for a in (0.2, 2.0):
                r.b(a, 0.87, 0.32, 0.09, 0.09, 0.73, wood)
            r.p(1.2, 0.65, "jump", 1.21, kid=True, h=1.3)
            r.p(1.0, 0.68, "sit", 0.05, kid=True, h=1.3)
            for i, (a, b, q) in enumerate(((2.3, 1.4, 0), (2.65, 1.45, 0), (2.48, 1.43, 1), (0.7, 2.6, 0), (3.0, 2.3, 0))):
                r.b(a, b, 0.32 * q, 0.32, 0.32, 0.32, acc[i])
            r.p(1.6, 2.0, "cheer", kid=True, h=1.3)
            r.p(2.3, 2.7, "sit", -0.2, kid=True, h=1.3)

            def teddy(T, L, C):
                c = "#B87A4A"
                stack([(C(-0.2, 1.08, 0.12), c), (C(0.2, 1.08, 0.12), c), (C(-0.32, 0.5, 0.13, 0.2), c), (C(0.32, 0.5, 0.13, 0.2), c), (C(0, 0.42, 0.3, 0.34), c), (C(-0.2, 0.12, 0.16, 0.14), c), (C(0.2, 0.12, 0.16, 0.14), c), (C(0, 0.88, 0.28, 0.25), c), (C(0, 0.8, 0.12, 0.09), "#F0D0A0")])
                for e in (-0.1, 0.1):
                    k.put(C(e, 0.94, 0.03), ink)
                k.put(C(0, 0.84, 0.04, 0.03), ink)
            r.pic(1.2, 2.9, 0, 0.8, teddy, 0.9)
            r.window("x", 1.5, 1.0)
            r.b(0.1, 2.6, 0, 0.5, 0.8, 0.6, a4)

        def fish(r):
            r.fl_dark = True
            for w, a0, a1_ in (("y", 0.4, 3.3), ("x", 0.5, 3.2)):
                r.rect(w, a0 - 0.08, 0.32, a1_ + 0.08, 2.0, ink)
                r.rect(w, a0, 0.4, a1_, 1.92, water, 0.006)
                r.rect(w, a0, 0.4, a1_, 0.58, "#F2D8A0", 0.007, 0)
                for i in range(5):
                    r.on.append(lambda i=i, w=w, a0=a0, a1_=a1_: [F([r.P(w, a0 + 0.2 + 0.55 * i + 0.09 * math.sin(q * 1.3 + i) + e, 0.5 + 0.11 * q, 0.009) for q in range(6 + i % 3)] + [r.P(w, a0 + 0.2 + 0.55 * i + 0.09 * math.sin(q * 1.3 + i) + e + 0.09, 0.5 + 0.11 * q, 0.009) for q in reversed(range(6 + i % 3))], (a4, a1, lawn)[i % 3], False) for e in (0,)])
                for i in range(5):
                    a, q, c = a0 + 0.35 + 0.5 * i, 0.95 + 0.33 * ((i * 2) % 3), acc[(i * 2 + (w == "x")) % 5]
                    if c == water:
                        c = a3
                    r.on.append(lambda a=a, q=q, c=c, w=w, g=1 if i % 2 else -1: (F([r.P(w, a + g * p, q + p2, 0.012) for p, p2 in smooth([(-0.14, 0.0), (0, 0.11), (0.17, 0.0), (0, -0.11)], True, 5)], c, lw=0.6), F([r.P(w, a - g * 0.12, q, 0.012), r.P(w, a - g * 0.27, q + 0.1, 0.012), r.P(w, a - g * 0.27, q - 0.1, 0.012)], c, lw=0.6), F([r.P(w, a + g * (0.09 + 0.022 * math.cos(t)), q + 0.02 + 0.022 * math.sin(t), 0.014) for t in (TAU * j / 10 for j in range(10))], ink, False)))
            r.p(1.3, 1.3, "point")
            r.p(1.9, 1.5, "photo", kid=True)
            r.p(1.1, 2.4, "stand")
            r.b(2.4, 2.0, 0, 0.35, 1.1, 0.32, white)
            r.p(2.55, 2.6, "sit", 0.05, hold="ice")

        def disco(r):
            n = 6
            cs = [a1, a3, a5, a4, a2]
            r.floors.append(lambda: [F([(r.x + D * i / n, r.y + D * j / n, r.z), (r.x + D * (i + 1) / n, r.y + D * j / n, r.z), (r.x + D * (i + 1) / n, r.y + D * (j + 1) / n, r.z), (r.x + D * i / n, r.y + D * (j + 1) / n, r.z)], cs[(i * 2 + j * 3) % 5], lw=0.6) for i in range(n) for j in range(n)])
            r.rect("y", 0, 0.14, D, h, "#241B45", 0.002, 0)
            r.rect("x", 0, 0.14, D, h, "#241B45", 0.002, 0)
            for i in range(26):
                r.disc(("y", "x")[i % 2], 0.2 + (i * 0.71) % 3.2, 0.4 + (i * 0.47) % 1.7, 0.05, (white, a3, a1)[i % 3], 0.006, 0)

            def ball(x=r.x + 1.6, y=r.y + 1.2, z=r.z + 1.95):
                T, L, C = flat(x, y, z, 1.0)
                k.put(L([(0, 0.3), (0, 1.0)], 0.02), white)
                stack([(C(0, 0, 0.3), "#D8DCF0")])
                for i in range(-3, 4):
                    for j in range(-3, 4):
                        if (i + j) % 2 and i * i + j * j < 10:
                            k.put(_clip(C(0, 0, 0.29), T([(i * 0.085 - 0.04, j * 0.085 - 0.04), (i * 0.085 + 0.04, j * 0.085 - 0.04), (i * 0.085 + 0.04, j * 0.085 + 0.04), (i * 0.085 - 0.04, j * 0.085 + 0.04)]), AND) or C(0, 0, 0.01), (WHITE, a2, a5)[(i * i + j) % 3])
            for a, b, act in ((0.8, 0.9, "dance"), (2.0, 0.8, "jump"), (2.9, 1.3, "dance"), (0.9, 2.1, "cheer"), (1.9, 2.0, "dance"), (2.8, 2.6, "dance"), (1.5, 3.0, "jump")):
                r.p(a, b, act)
            add(r.x + 1.5, r.y + 1.1, r.z + 1.75, r.x + 1.7, r.y + 1.3, r.z + 2.25, ball)

        def robot(r):
            r.check(sh(r.fl, 0.15), 5)
            for i in range(9):
                r.on.append(lambda i=i: I.line([r.P("y", 0.4 + 0.3 * i, 1.8, 0.01), r.P("y", 0.4 + 0.3 * i + 0.05 * (i % 2), 1.35 + 0.08 * (i % 3), 0.01)], 3.4, (mix(ink, WHITE, 0.45), a1, wood)[i % 3]))
            r.rect("y", 0.25, 1.82, 3.2, 1.9, wood)
            r.table(0.4, 0.3, 2.2, 0.7, 0.55)

            def bot(T, L, C):
                m = "#B8C4D8"
                stack([(L([(0, 1.62), (0, 1.86)], 0.04), ink), (C(0, 1.9, 0.07), a1), (L([(-0.36, 0.95), (-0.62, 0.7), (-0.5, 0.48)], 0.1), m), (L([(0.36, 0.95), (0.66, 1.1), (0.6, 1.38)], 0.1), m), (T([(-0.2, 0), (-0.04, 0), (-0.04, 0.42), (-0.2, 0.42)]), m), (T([(0.04, 0), (0.2, 0), (0.2, 0.42), (0.04, 0.42)]), m), (T([(-0.38, 0.4), (0.38, 0.4), (0.38, 1.08), (-0.38, 1.08)]), a2), (T([(-0.32, 1.14), (0.32, 1.14), (0.32, 1.62), (-0.32, 1.62)]), m)])
                for e in (-0.14, 0.14):
                    stack([(C(e, 1.42, 0.09), "#FFE36A")], 0.4)
                    k.put(C(e, 1.42, 0.035), ink)
                k.put(T([(-0.16, 1.22), (0.16, 1.22), (0.16, 1.28), (-0.16, 1.28)]), ink)
                stack([(C(0, 0.76, 0.16), a3)], 0.4)
            r.pic(1.9, 1.9, 0, 0.95, bot, 1.8)
            r.p(1.1, 1.7, "point", hat=None, style="spike", wear="coat", top=WHITE)
            r.p(2.8, 2.5, "read", wear="coat", top=WHITE)
            for i, (a, b) in enumerate(((0.7, 0.6), (1.4, 0.6), (2.1, 0.65))):
                r.tube(a, b, 0.55, 0.13, (0.3, 0.2, 0.26)[i], (a4, a1, a3)[i], r2=(0.05, 0.13, 0.09)[i])
            r.b(0.15, 2.0, 0, 0.6, 1.2, 1.2, mix(ink, WHITE, 0.25))
            add(r.x + 0.751, r.y + 2.0, r.z + 0.1, r.x + 0.752, r.y + 3.2, r.z + 1.1, lambda: [I.disc((r.x + 0.755, r.y + 2.2 + 0.27 * (i % 4), r.z + 0.35 + 0.32 * (i // 4)), 0.085, "x", acc[i % 5], lw=0.5) for i in range(8)])
            r.cat(1.4, 3.0)

        def pool(r):
            r.floors.append(lambda: (F([(r.x + 0.5, r.y + 0.7, r.z), (r.x + 3.2, r.y + 0.7, r.z), (r.x + 3.2, r.y + 2.9, r.z), (r.x + 0.5, r.y + 2.9, r.z)], white), F([(r.x + 0.65, r.y + 0.85, r.z), (r.x + 3.05, r.y + 0.85, r.z), (r.x + 3.05, r.y + 2.75, r.z), (r.x + 0.65, r.y + 2.75, r.z)], water, lw=0.7), [I.line([(r.x + 0.9 + 0.55 * i + 0.09 * q, r.y + 1.2 + 0.4 * (i % 4) + 0.05 * (q % 2), r.z) for q in range(6)], 1.3, WHITE) for i in range(4)]))
            r.tiles("y", lt(water, 0.5), 16, 0.9)
            r.tiles("x", lt(water, 0.5), 16, 0.9)
            r.window("y", 0.7, 1.1, 1.0, 0.85)
            r.window("y", 2.0, 1.1, 1.0, 0.85)
            sk, hr = ch(ns.SK), ch(ns.HR[:6])
            r.pic(2.4, 1.5, 0, 1.0, lambda T, L, C: (stack([(L([(-0.1, 0.05), (-0.3, 0.22)], 0.09), sk), (L([(0.12, 0.05), (0.34, 0.2)], 0.09), sk), (C(0, 0.16, 0.14), sk), (T([(-0.14, 0.16), (-0.1, 0.32), (0.1, 0.33), (0.15, 0.18)], 5), a1)], 0.6), [k.put(C(e, 0.15, 0.017), ink) for e in (0.0, 0.07)]), 0.4)
            r.pic(1.3, 1.75, 0, 1.0, lambda T, L, C: (stack([(C(0, 0.06, 0.38, 0.17), a1)], 0.7), stack([(C(0, 0.09, 0.17, 0.07), water)], 0.4)), 0.3)
            r.p(0.35, 0.5, "jump", wear="shorts", hat=None)
            r.p(3.35, 3.2, "stand", wear="shorts", hat=None, hold="ice")
            r.p(1.8, 3.25, "hold", hat="cap", wear="tee", top=a1)
            r.plant(0.3, 3.2, 1.0)

        def stars(r):
            for w in ("y", "x"):
                r.rect(w, 0, 0.14, D, h, "#1A2150", 0.002, 0)
                for i in range(16):
                    r.disc(w, 0.15 + (i * 0.83) % 3.3, 0.35 + (i * 0.59) % 1.8, 0.02 + 0.012 * (i % 3), WHITE, 0.005, 0)
            r.disc("y", 2.5, 1.5, 0.36, a3, 0.006)
            r.disc("y", 2.62, 1.6, 0.3, "#1A2150", 0.007, 0)
            r.disc("x", 1.1, 1.45, 0.3, a1, 0.006)
            r.on.append(lambda: I.line([r.P("x", 1.1 + 0.52 * math.cos(TAU * i / 30), 1.45 + 0.17 * math.sin(TAU * i / 30) + 0.12 * math.cos(TAU * i / 30), 0.01) for i in range(31)], 1.8, a3))
            r.planks()

            def scope(T, L, C):
                stack([(L([(0, 0.8), (-0.35, 0)], 0.05), wood), (L([(0, 0.8), (0.35, 0)], 0.05), wood), (L([(0, 0.8), (0, -0.05)], 0.05), wood), (L([(-0.4, 0.72), (0.65, 1.32)], 0.22), a5), (L([(0.55, 1.26), (0.78, 1.39)], 0.3), a3), (L([(-0.55, 0.63), (-0.38, 0.73)], 0.13), a3)])
            r.pic(1.7, 1.3, 0, 1.0, scope, 1.4)
            r.p(1.1, 1.75, "photo", f=I.way)
            r.p(2.5, 2.3, "point", kid=True)
            r.table(0.3, 2.3, 0.8, 1.1, 0.55)
            r.pic(0.7, 2.8, 0.55, 0.9, lambda T, L, C: (stack([(T([(-0.18, 0), (0.18, 0), (0.05, 0.1), (-0.05, 0.1)]), wood), (C(0, 0.32, 0.24), water)], 0.6), k.put(T([(-0.18, 0.4), (0.0, 0.5), (0.06, 0.32), (-0.08, 0.2)], 5), lawn)), 0.6)
            r.rug(1.4, 2.4, 1.6, 0.9, a5, a3)
            r.cat(2.0, 2.85)
            r.shelf("y", 0.2, 1.1, 0, 2)

        def barber(r):
            r.check(ink if luminance(r.fl) > 0.3 else white, 8)
            for a in (0.5, 1.9):
                r.rect("y", a, 0.95, a + 0.95, 1.9, white)
                r.rect("y", a + 0.08, 1.03, a + 0.87, 1.82, glass, 0.006, 0.5)
            r.b(0.3, 0.1, 0.0, 2.9, 0.4, 0.62, a2, white)
            for i in range(7):
                r.tube(0.5 + 0.4 * i, 0.3, 0.62, 0.06, 0.2 + 0.06 * (i % 3), acc[i % 5])
            for a in (0.95, 2.35):
                r.tube(a, 1.35, 0, 0.13, 0.25, mix(ink, WHITE, 0.5))
                r.b(a - 0.27, 1.05, 0.25, 0.54, 0.14, 0.75, a1)
                r.b(a - 0.27, 1.19, 0.25, 0.54, 0.4, 0.14, a1)
                r.p(a, 1.78, "sit", 0.0, wear="coat", top=WHITE, hat=None, style=ch(["afro", "long", "spike"]))
                r.p(a + 0.58, 1.9, "point", f=-1, wear="vest", top=a4)

            def pole(x=r.x + 0.12, y=r.y + 2.8, z=r.z + 0.7):
                I.tube((x + 0.05, y, z), 0.12, 0.9, "z", WHITE)
                for i in range(4):
                    F([(x + 0.05 + 0.123 * math.cos(t), y + 0.123 * math.sin(t), z + 0.06 + 0.2 * i + 0.06 * t) for t in (-0.7, 0.0, 0.8, 1.6, 2.2)] + [(x + 0.05 + 0.123 * math.cos(t), y + 0.123 * math.sin(t), z + 0.15 + 0.2 * i + 0.06 * t) for t in (2.2, 1.6, 0.8, 0.0, -0.7)], (a1, a2)[i % 2], False)
            add(r.x + 0.02, r.y + 2.68, r.z + 0.7, r.x + 0.3, r.y + 2.92, r.z + 1.6, pole)
            r.b(0.4, 3.0, 0, 1.3, 0.4, 0.32, a3)
            r.p(0.9, 2.7, "read")
            r.p(2.6, 3.0, "sweep")

        def ghosts(r):
            r.planks()
            r.stripes(sh(r.c, 0.12))
            r.window("y", 1.9, 1.0, 1.0, 0.95, night=True)
            r.picture("y", 0.6, 1.1, 0.8, 0.9)
            r.picture("x", 0.7, 1.15, 0.7, 0.8)
            for a, b in ((0.95, 1.4), (2.6, 1.4)):
                r.b(a - 0.2, b - 0.2, 0, 0.4, 0.4, 0.4, a1)
                ns.ghost(r.x + a, r.y + b, r.z + 0.42, 1.0)
            r.tube(1.8, 1.65, 0, 0.08, 0.5, wood)
            r.tube(1.8, 1.65, 0.5, 0.5, 0.06, white)
            r.tube(1.65, 1.55, 0.56, 0.12, 0.16, a4)
            r.tube(2.0, 1.8, 0.56, 0.07, 0.1, a1)
            r.p(1.5, 2.94, "sit", 0.0, style="bun", hair="#D8D4D0", wear="dress", top=a5)
            r.b(1.29, 2.34, 0, 0.42, 0.4, 0.38, a1)
            r.cat(2.8, 2.7, c="#2A2630")
            r.lamp(0.4, 2.9, a3)
            r.shelf("x", 1.9, 2.6, 0, 3)

        def party(r):
            r.bulbs("y")
            r.bulbs("x")
            for i in range(24):
                r.floors.append(lambda i=i: I.disc((r.x + 0.2 + (i * 0.77) % 3.2, r.y + 0.3 + (i * 1.31) % 3.1, r.z), 0.055, "z", acc[i % 5], False))
            r.table(1.0, 1.0, 1.5, 0.9, 0.55, white)

            def cake(x=r.x + 1.75, y=r.y + 1.45, z=r.z + 0.55):
                I.tube((x, y, z), 0.42, 0.24, "z", "#F7B8C8", cap=WHITE)
                I.tube((x, y, z + 0.24), 0.28, 0.2, "z", a3, cap=WHITE)
                for i in range(5):
                    a, b = x + 0.17 * math.cos(TAU * i / 5), y + 0.17 * math.sin(TAU * i / 5)
                    I.line([(a, b, z + 0.44), (a, b, z + 0.62)], 1.8, a2)
                    k.put(k.ell(*I.p(a, b, z + 0.67), 0.035 * s, 0.055 * s), "#FF9A2E")
            add(r.x + 1.3, r.y + 1.05, r.z + 0.551, r.x + 2.2, r.y + 1.87, r.z + 1.2, cake)
            for a, b, act, o in ((0.6, 1.0, "cheer", {}), (1.3, 0.6, "wave", {"hold": "balloons"}), (2.3, 0.6, "cheer", {}), (3.0, 1.3, "photo", {}), (1.1, 2.5, "jump", {"kid": True}), (2.0, 2.6, "dance", {"kid": True}), (2.9, 2.5, "cheer", {"kid": True})):
                r.p(a, b, act, hat="witch" if False else ch(["crown", None, "cap"]), **o)
            for i, (a, b) in enumerate(((0.3, 2.7), (0.7, 3.0), (0.35, 3.15))):
                ns.gift(r.x + a, r.y + b, acc[i], WHITE, 0.34, 0.3, r.z)

        def office(r):
            r.window("y", 0.5, 0.9, 1.2, 1.0)
            r.rect("y", 2.1, 0.9, 3.3, 1.8, WHITE)
            for i, q in enumerate((0.3, 0.5, 0.42, 0.65)):
                r.rect("y", 2.22 + 0.26 * i, 1.0, 2.4 + 0.26 * i, 1.0 + q, acc[i], 0.006, 0)
            r.shelf("x", 0.3, 1.3, 0, 3)
            for b in (0.9, 2.2):
                r.table(1.0, b, 1.6, 0.7, 0.58, white)
                r.b(1.5, b + 0.1, 0.62, 0.6, 0.06, 0.42, ink)
                r.b(2.25, b + 0.15, 0.58, 0.22, 0.3, 0.07, acc[1])
                r.tube(1.2, b + 0.3, 0.58, 0.05, 0.12, a1)
            r.p(1.8, 0.75, "sit", 0.12, f=1)
            r.p(1.75, 2.05, "sit", 0.12, f=-1, hat="phones")
            r.p(3.1, 1.6, "phone", wear="suit")
            r.p(0.7, 1.9, "drink")
            r.plant(0.4, 3.1, 1.1)
            r.b(2.95, 2.9, 0, 0.35, 0.35, 0.4, a4)

        rooms = [living, kitchen, bath, bedroom, gamer, band, studio, gym, library, green, laundry, dining, nursery, fish, disco, robot, pool, stars, barber, ghosts, party, office]
        themed, dress = [], None
        if holiday:
            from .geoart47 import holiday_rooms
            themed, dress, named = holiday_rooms(ns, D, h, holiday)
        floors = [lt(wood, 0.25), white, lt(walls[2], 0.3), lt(walls[1], 0.35), sh(wood, 0.1), lt(walls[4], 0.4)]
        ox, oy = v(-1.8, 1.8), v(-1.8, 1.8)
        N, cells = 9, []
        for i in range(-N, N + 1):
            for j in range(-N, N + 1):
                x, y, z = ox + i * D, oy + j * D, -(i + j) * h
                P = [I.p(x + a, y + b, z + q) for a in (0, D) for b in (0, D) for q in (0, h)]
                if max(p[0] for p in P) > 0 and min(p[0] for p in P) < X and max(p[1] for p in P) > 0 and min(p[1] for p in P) < Y:
                    cells.append((i, j, x, y, z))
        cells.sort(key=lambda c: (lambda p: math.hypot(p[0] - X / 2, p[1] - Y / 2))(I.p(c[2] + D / 2, c[3] + D / 2, c[4] + h / 2)))
        deck, told, col, had = [], [], {}, {}
        for i, j, x, y, z in cells:
            if not deck:
                deck = rng.sample(rooms, len(rooms))
                if themed:                                                    # two holiday rooms for every ordinary one
                    a, b = rng.sample(themed, len(themed)), rng.sample([q for q in rooms if q not in themed], len(themed) // 2)
                    deck = [q for i_, q in enumerate(a) for q in ([q, b[i_ // 2]] if i_ % 2 and i_ // 2 < len(b) else [q])]
            near = [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1), (i + 1, j - 1), (i - 1, j + 1), (i + 1, j + 1), (i - 1, j - 1)]
            q = next((n for n, f in enumerate(deck) if f not in [had.get(e) for e in near]), 0)
            f = deck.pop(q)
            had[(i, j)] = f
            told.append(f.__name__)
            c = ch([c for c in walls if c not in [col.get(e) for e in near]] or walls)
            col[(i, j)] = c
            r = Room(x, y, z, c, sh(c, 0.16), ch(floors))
            f(r)
            if dress:
                dress(r)
            r.shell()
        I.flush()
        seal(ns.doc, W, H)
        nice = {"living": "Living Room", "kitchen": "Kitchen", "bath": "Bathroom", "bedroom": "Bedroom", "gamer": "Gaming Room", "band": "Band Practice", "studio": "Art Studio", "gym": "Gym", "library": "Library", "green": "Greenhouse", "laundry": "Laundry", "dining": "Dining Room", "nursery": "Kids Room", "fish": "Aquarium", "disco": "Disco", "robot": "Robot Workshop", "pool": "Swimming Pool", "stars": "Observatory", "barber": "Barber Shop", "ghosts": "Haunted Room", "party": "Birthday Party", "office": "Office"}
        if holiday:
            nice.update(named)
        T3 = [nice[q] for q in told[:3]]
        if holiday:
            word, key, more = {"xmas": ("Christmas", "room_xmas", ["christmas", "santa", "holiday", "winter", "gifts"]), "spook": ("Halloween", "room_spooky", ["halloween", "spooky", "pumpkin", "costumes", "ghosts"]), "love": ("Valentine's Day", "room_valentine", ["valentine", "love", "hearts", "romantic", "couple"])}[holiday]
            title = "%s House With Many Isometric Rooms, %s, %s And %s, Detailed Search And Find Illustration" % (word, *T3)
            return ns.doc, _out(key, "%s Rooms: %s, %s, %s" % (word, *T3), title, ["%s House Interior" % word, "Isometric Rooms", "Search And Find Illustration"], "A house full of little %s rooms: %s." % (word, ", ".join(nice[q].lower() for q in told[:6])),
                                more + ["isometric", "rooms", "house", "interior", "cutaway", "people", "detailed", "search and find"], [walls[0], *acc[:3]], ns.road)
        title = "Isometric Rooms Stacked Like Steps With %s, %s And %s, Cutaway House Full Of People, Detailed Illustration" % tuple(T3)
        return ns.doc, _out("room_hive", "Hive Of Rooms: %s, %s, %s" % tuple(T3), title, ["Isometric Rooms", "Cutaway House With People", "Daily Life Illustration"], "Little open rooms climb over each other: %s." % ", ".join(nice[q].lower() for q in told[:6]),
                            ["isometric", "rooms", "house", "interior", "cutaway", "people", "home", "daily life", "apartment", "detailed", "search and find", *[q.lower() for q in T3[:2]]], [walls[0], *acc[:3]], ns.road)
    return _city(rng, W, H, **{"pals": HIVE, "zoom": 1.12, "scene": scene, **print_})


def room_hive(rng, W, H, pal=None):
    return _hive(rng, W, H)


def duo_hive(rng, W, H, pal=None):
    paper, a, b, t = rng.choice(INKS)
    set_ = [(paper, paper, a, t, t, [b, t, paper, a, b, t, paper], [b, a, b, a, t], paper, "Two Inks")]
    doc, info = _hive(rng, W, H, pals=set_, skins=[paper], hairs=[a, a, b, a, b, a, a, b, b], zoom=1.25)
    _two(doc, paper, a, b, t)
    title = "Two Color Isometric Rooms Stacked Like Steps, Cutaway House Full Of People, Bold Screen Print Style Illustration"
    return doc, _out("duo_hive", "Hive Of Rooms In Two Inks", title, ["Two Color Isometric Rooms", "Cutaway House With People", "Screen Print Illustration"], "Little open rooms climb over each other, printed in two inks with one light tint.",
                     ["isometric", "rooms", "house", "interior", "two color", "duotone", "screen print", "people", "daily life", "cutaway", "graphic", "limited palette"], [a, b, t], paper)


def room_xmas(rng, W, H, pal=None):
    from .geoart47 import XMAS
    return _hive(rng, W, H, holiday="xmas", theme="winter", pals=XMAS)


def room_spooky(rng, W, H, pal=None):
    from .geoart47 import SPOOKY
    return _hive(rng, W, H, holiday="spook", theme="spook", pals=SPOOKY)


def room_valentine(rng, W, H, pal=None):
    from .geoart47 import LOVE
    return _hive(rng, W, H, holiday="love", pals=LOVE)


STYLES = {"giant_visitor": "Giant robot, alien or monster in the busy city (isometric)", "room_xmas": "Christmas house of little rooms (isometric)", "room_spooky": "Halloween house of little rooms (isometric)", "room_valentine": "Valentine house of little rooms (isometric)", "giant_clown": "Giant clown in the busy city (isometric)", "duo_hive": "Hive of little rooms in two inks (isometric)", "giant_town": "Giant toy animal in the busy city (isometric)", "duo_city": "Busy city in two inks (isometric)", "room_hive": "Hive of little open rooms (isometric)"}
GENERATORS = {"giant_visitor": giant_visitor, "room_xmas": room_xmas, "room_spooky": room_spooky, "room_valentine": room_valentine, "giant_clown": giant_clown, "duo_hive": duo_hive, "giant_town": giant_town, "duo_city": duo_city, "room_hive": room_hive}
