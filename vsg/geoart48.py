"""Two quieter looks after the fabric and pond references (own designs):
  toile_tales - one-ink engraved country scenes, like old printed cloth, but odd visitors have joined in
  koi_pond    - koi between lily pads, seen from above"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge
from .geoart21 import _start
from .geoart27 import _move, _petal, _soft
from .geoart5 import _off
from .overprint import SC
from .retro3d import seal

TOILE = [("#F7F1E1", "#2B3F6B"), ("#FBF6EA", "#A32638"), ("#F4F1E4", "#3F6B45"), ("#F9E4E2", "#8A2F4F"), ("#EAF0F2", "#1F5A6B"), ("#FFF7E0", "#B5642A"), ("#23345C", "#EFE6CF"), ("#1F1D22", "#E8D9B4"), ("#F6EEDD", "#5A3A6B"), ("#5E1F2E", "#F4DCC8")]


def toile_tales(rng, W, H, pal=None):
    paper, ink = rng.choice(TOILE)
    doc, k, X, Y, m = _start(W, H, paper)
    v, ch = rng.uniform, rng.choice
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    S = 0.43 * v(0.95, 1.04)                                                  # size of one scene
    lw = 0.0014

    def bbox(A):
        xs, ys = [p for r in A for p, _ in r], [q for r in A for _, q in r]
        return min(xs), min(ys), max(xs), max(ys)

    def lens(x0, y0, x1, y1, w):
        """One engraved stroke: thin at both ends."""
        dx, dy = x1 - x0, y1 - y0
        d = math.hypot(dx, dy) or 1e-9
        nx, ny = -dy / d * w / 2, dx / d * w / 2
        c = ((x0 + x1) / 2, (y0 + y1) / 2)
        q = [(x0 * 0.72 + x1 * 0.28, y0 * 0.72 + y1 * 0.28), (x0 * 0.28 + x1 * 0.72, y0 * 0.28 + y1 * 0.72)]
        return [(x0, y0), (q[0][0] + nx * 0.8, q[0][1] + ny * 0.8), (c[0] + nx, c[1] + ny), (q[1][0] + nx * 0.8, q[1][1] + ny * 0.8), (x1, y1), (q[1][0] - nx * 0.8, q[1][1] - ny * 0.8), (c[0] - nx, c[1] - ny), (q[0][0] - nx * 0.8, q[0][1] - ny * 0.8)]

    def hatch(A, ang, g, w):
        if not A:
            return
        x0, y0, x1, y1 = [q / SC for q in bbox(A)]
        x0, y0, x1, y1 = (x0 - k.cx) / k.U, (y0 - k.cy) / k.U, (x1 - k.cx) / k.U, (y1 - k.cy) / k.U
        cx, cy, R = (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0) / 2 + g
        c, s = math.cos(ang), math.sin(ang)
        Ls = []
        for i in range(-int(R / g) - 1, int(R / g) + 2):
            o = i * g + 0.15 * g * math.sin(i * 2.7)
            a, b = cx - s * o, cy + c * o
            Ls += k.poly([(a - c * R, b - s * R + 0.0), (a + s * w / 2, b - c * w / 2), (a + c * R, b + s * R), (a - s * w / 2, b + c * w / 2)])
        Z = _clip(fix(Ls), A, AND)
        if Z:
            k.put(Z, ink)

    def P_(A, deep=0.35, ang=0.75, turn=None, dens=1.0, fill=None, edge=1.0):
        """A solid piece: outline, paper inside, hatching on the side away from the light."""
        if not A:
            return
        k.put(_off(A, lw * edge * k.U, pc.JT_ROUND), ink)
        k.put(A, fill or paper)
        if not deep or fill == ink:
            return
        x0, y0, x1, y1 = bbox(A)
        size = min(x1 - x0, y1 - y0)
        t = turn if turn is not None else ang + 2.2
        g = 0.0036 / dens
        for d, a2, w in ((deep, t, 0.0013), (deep * 0.5, t + 0.9, 0.0012)):
            D = _clip(A, _move(A, -math.cos(ang) * size * d, -math.sin(ang) * size * d), SUB)
            hatch(D, a2, g, w)

    class Pen:
        """Local units: u right (mirrored by f), w up, one unit is s pages."""

        def __init__(o, x, y, s, f=1, a=0.0):
            o.x, o.y, o.s, o.f, o.a = x, y, s, f, a

        def q(o, pts):
            return [(o.x + o.f * p * o.s, o.y - w * o.s) for p, w in (_rot(pts, o.a) if o.a else pts)]

        def T(o, pts):
            return k.poly(o.q(pts))

        def M(o, pts, n=8):
            return k.poly(o.q(smooth(pts, True, n)))

        def C(o, u, w, r, r2=None, n=40):
            return k.poly(o.q([(u + r * math.cos(TAU * i / n), w + (r2 or r) * math.sin(TAU * i / n)) for i in range(n)]))

        def limb(o, pts, w0, w1, n=10):
            Q = smooth(pts, False, n) if len(pts) > 2 else [(pts[0][0] + (pts[1][0] - pts[0][0]) * i / 6, pts[0][1] + (pts[1][1] - pts[0][1]) * i / 6) for i in range(7)]
            m_ = len(Q)
            up, lo = [], []
            for i in range(m_):
                (ax, ay), (bx, by) = Q[max(0, i - 1)], Q[min(m_ - 1, i + 1)]
                d = math.hypot(bx - ax, by - ay) or 1e-9
                w = (w0 + (w1 - w0) * i / (m_ - 1)) / 2
                up.append((Q[i][0] - (by - ay) / d * w, Q[i][1] + (bx - ax) / d * w))
                lo.append((Q[i][0] + (by - ay) / d * w, Q[i][1] - (bx - ax) / d * w))
            return fix(o.T(up + lo[::-1]))

        def line(o, pts, w=1.0, n=8):
            """A drawn line of the engraving."""
            Q = o.q(smooth(pts, False, n) if len(pts) > 2 else pts)
            k.put(fix(pen(k, Q, lw * 1.05 * w)), ink)

        def dot(o, u, w, r):
            k.put(o.C(u, w, r, None, 20), ink)

        def at(o, u, w, s=1.0, f=1, a=0.0):
            p = o.q([(u, w)])[0]
            return Pen(p[0], p[1], o.s * s, o.f * f, a)

    # ================================================================ trees, plants, ground
    def clump(o, u, w, r):
        n = 8
        A = fix(sum((o.C(u + 0.62 * r * math.cos(TAU * i / n), w + 0.5 * r * math.sin(TAU * i / n), r * v(0.36, 0.5), None, 20) for i in range(n)), []) + o.C(u, w, 0.66 * r, 0.54 * r))
        P_(A, 0.45, 0.9, 0.5, 0.95)
        Z = []
        for i in range(int(12 + 60 * r)):                                     # little leaves
            a, d = v(0, TAU), v(0.0, 0.85) ** 0.6 * r
            p, q = u + d * math.cos(a), w + 0.8 * d * math.sin(a)
            g = 0.028
            t = v(-0.6, 0.6)
            Z += pen(k, o.q([(p + b, q + c) for b, c in _rot([(-g, 0), (-g * 0.4, g * 0.55), (0, 0), (g * 0.4, g * 0.55), (g, 0)], t)]), lw * 0.8)
        k.put(fix(Z), ink)

    def tree(o, u, w, h, lean=0.1, bare=False):
        P_(o.limb([(u - 0.02, w), (u + lean * 0.4 * h, w + 0.28 * h), (u + lean * 0.2 * h, w + 0.5 * h), (u + lean * h, w + 0.78 * h)], 0.11 * h, 0.035 * h), 0.5, 0.2, 1.45)
        for e in (-1, 1):
            P_(o.limb([(u, w + 0.02 * h), (u + e * 0.06 * h, w + 0.012 * h), (u + e * 0.13 * h, w - 0.012 * h)], 0.045 * h, 0.01 * h), 0.4)
        for a, b, c in ((-0.32, 0.66, 0.4), (0.36, 0.7, 0.46), (-0.12, 0.92, 0.5)):
            P_(o.limb([(u + lean * 0.3 * h, w + c * h), (u + (a * 0.5 + lean * 0.4) * h, w + (b + c) / 2 * h), (u + (a + lean * 0.5) * h, w + b * h)], 0.045 * h, 0.012 * h), 0.4)
        for a, b, r in ((-0.36, 0.62, 0.13), (0.42, 0.66, 0.13), (-0.2, 0.96, 0.14), (0.3, 0.94, 0.14), (0.05, 1.05, 0.15), (-0.34, 0.8, 0.14), (0.38, 0.8, 0.13), (-0.06, 0.82, 0.16), (0.16, 0.78, 0.13)):
            clump(o, u + (a + lean * 0.7) * h, w + b * h, r * h)

    def poplar(o, u, w, h):
        P_(o.limb([(u, w), (u, w + 0.3 * h)], 0.05 * h, 0.03 * h), 0.5, 0.2)
        A = o.M([(u - 0.09 * h, w + 0.2 * h), (u - 0.13 * h, w + 0.45 * h), (u - 0.08 * h, w + 0.8 * h), (u, w + 1.0 * h), (u + 0.08 * h, w + 0.8 * h), (u + 0.13 * h, w + 0.45 * h), (u + 0.09 * h, w + 0.2 * h)])
        P_(A, 0.5, 0.2, -1.1)
        for i in range(9):
            b = 0.26 + 0.075 * i
            o.line([(u - 0.06 * h * (1.2 - 0.08 * i), w + b * h), (u - 0.01 * h, w + (b + 0.05) * h), (u + 0.02 * h, w + (b + 0.01) * h)], 0.7)

    def grass(o, u, w, n=5, s=0.05):
        for i in range(n):
            t = (i / (n - 1) - 0.5) * 1.7 if n > 1 else 0
            o.line([(u + 0.012 * (i - n / 2), w), (u + 0.012 * (i - n / 2) + t * s * 0.35, w + s * 0.7), (u + 0.012 * (i - n / 2) + t * s * 0.9, w + s * (1 - 0.3 * abs(t)))], 0.8)

    def land(o, w0=0.5, bumps=True):
        """Ground for a scene: strokes that thin out below."""
        E = [(-w0 + 2 * w0 * i / 16, 0.015 * math.sin(i * 1.3) - 0.03 * abs(i / 8 - 1) ** 2) for i in range(17)]
        o.line(E, 1.3, 4)
        for j in range(1, 8):
            ww = w0 * (1 - 0.1 * j) * v(0.92, 1.02)
            n = 5 + j
            for i in range(n):
                a = -ww + 2 * ww * (i + v(0.05, 0.3)) / n
                b = a + 2 * ww / n * v(0.35, 0.75)
                y = -0.018 * j - 0.03 * abs((a + b) / 2 / w0) ** 2
                k.put(k.poly(lens(*o.q([(a, y)])[0], *o.q([(b, y + v(-0.005, 0.005))])[0], 0.0016 * (1 - 0.07 * j))), ink)
        for _ in range(5):
            grass(o, v(-w0 * 0.92, w0 * 0.92), v(-0.08, -0.01), ch([3, 5]), v(0.04, 0.06))
        for u in (v(-0.4, -0.2), v(0.15, 0.4)):
            P_(o.M([(u - 0.035, -0.06), (u - 0.025, -0.025), (u + 0.01, -0.018), (u + 0.04, -0.045), (u + 0.035, -0.065)], 5), 0.5)

    def hills(o, w, h, n=3):
        for i in range(n):
            c = (i - (n - 1) / 2) * 0.34
            A = o.M([(c - 0.3, w), (c - 0.12, w + h * v(0.7, 1.0)), (c + 0.06, w + h * v(0.8, 1.1)), (c + 0.3, w), (c, w - 0.01)], 6)
            P_(A, 0.3, 0.6, 0.35, 0.7, None, 0.7)

    def cloud(o, u, w, s):
        A = fix(o.C(u, w, 0.09 * s, 0.05 * s) + o.C(u - 0.09 * s, w - 0.01 * s, 0.07 * s, 0.035 * s) + o.C(u + 0.1 * s, w - 0.01 * s, 0.075 * s, 0.035 * s) + o.C(u + 0.03 * s, w + 0.03 * s, 0.06 * s, 0.045 * s))
        P_(A, 0.4, 1.4, 0.0, 0.8, None, 0.7)

    def birds(o, u, w, n=3):
        for i in range(n):
            a, b = u + 0.06 * i, w + 0.03 * ((i * 2) % 3)
            o.line([(a - 0.025, b + 0.01), (a - 0.01, b + 0.016), (a, b), (a + 0.01, b + 0.016), (a + 0.025, b + 0.01)], 0.9, 4)

    # ================================================================ who lives here
    def face(o, u, w, r, hair=None):
        P_(o.C(u, w, r, r * 1.12), 0.3)
        o.dot(u + 0.3 * r, w + 0.1 * r, 0.11 * r)
        o.dot(u + 0.72 * r, w + 0.1 * r, 0.09 * r)
        o.line([(u + 0.3 * r, w - 0.42 * r), (u + 0.5 * r, w - 0.5 * r), (u + 0.72 * r, w - 0.4 * r)], 0.8, 4)

    def lady(o, act="stand", hat=True):
        """One unit tall."""
        A = o.M([(-0.1, 0.56), (-0.2, 0.42), (-0.36, 0.12), (-0.38, 0.0), (0, -0.03), (0.38, 0.0), (0.36, 0.12), (0.2, 0.42), (0.1, 0.56)])
        P_(A, 0.4, 0.35, 1.25)
        for i in range(-3, 4):
            o.line([(0.025 * i, 0.54), (0.055 * i, 0.3), (0.1 * i, 0.02)], 0.8)
        for j in range(8):                                                    # ruffle
            a = -0.34 + 0.68 * (j + 0.5) / 8
            o.line([(a - 0.04, 0.075), (a, 0.045), (a + 0.04, 0.075)], 0.8, 4)
        P_(o.M([(-0.1, 0.74), (-0.075, 0.56), (0.075, 0.56), (0.1, 0.74), (0.0, 0.77)], 5), 0.4)
        o.line([(0, 0.72), (0, 0.58)], 0.7)
        arms = {"stand": [[(-0.09, 0.72), (-0.2, 0.62), (-0.13, 0.52)], [(0.09, 0.72), (0.2, 0.62), (0.13, 0.52)]], "wave": [[(-0.09, 0.72), (-0.2, 0.62), (-0.13, 0.52)], [(0.09, 0.72), (0.22, 0.8), (0.27, 0.96)]], "hold": [[(-0.09, 0.72), (-0.15, 0.6), (0.1, 0.6)], [(0.09, 0.72), (0.2, 0.66), (0.3, 0.72)]], "swing": [[(-0.09, 0.72), (-0.2, 0.82), (-0.2, 0.98)], [(0.09, 0.72), (0.2, 0.82), (0.2, 0.98)]], "cup": [[(-0.09, 0.72), (-0.17, 0.6), (-0.05, 0.53)], [(0.09, 0.72), (0.2, 0.64), (0.2, 0.78)]]}[act]
        for a in arms:
            P_(o.limb(a, 0.07, 0.04), 0.4)
            P_(o.C(*a[-1], 0.025), 0)
        P_(o.limb([(0, 0.74), (0.005, 0.82)], 0.05, 0.045), 0.3)
        P_(o.M([(-0.1, 0.92), (-0.08, 1.03), (0.02, 1.07), (0.08, 0.98), (0.02, 0.9), (-0.07, 0.82)]), 0.5, 0.75, None, 1.3)
        face(o, 0.015, 0.89, 0.072)
        if hat:
            P_(o.M([(-0.19, 0.99), (0, 0.955), (0.19, 0.99), (0.0, 1.02)]), 0.3)
            P_(o.M([(-0.08, 1.0), (-0.06, 1.07), (0.06, 1.07), (0.08, 1.0), (0, 0.985)], 5), 0.4)
            o.line([(-0.12, 0.98), (-0.16, 0.86), (-0.12, 0.78)], 1.4)

    def man(o, act="stand", tool=None):
        for e, kx in ((-1, -0.02), (1, 0.03)):
            P_(o.limb([(e * 0.05, 0.5), (e * 0.07 + kx, 0.27)], 0.11, 0.075), 0.4)
            P_(o.limb([(e * 0.07 + kx, 0.27), (e * 0.075 + kx, 0.03)], 0.055, 0.04), 0.3)
            P_(o.M([(e * 0.075 + kx - 0.035, 0.0), (e * 0.075 + kx - 0.03, 0.045), (e * 0.075 + kx + 0.03, 0.045), (e * 0.075 + kx + 0.085, 0.012), (e * 0.075 + kx + 0.08, -0.005)], 5), 0, fill=ink)
        P_(o.M([(-0.13, 0.76), (-0.14, 0.55), (-0.21, 0.27), (-0.04, 0.3), (0.0, 0.5), (0.04, 0.3), (0.19, 0.28), (0.13, 0.55), (0.13, 0.76), (0, 0.8)], 6), 0.45, 0.35, 1.2)
        for i in range(4):
            o.dot(0.02, 0.72 - 0.065 * i, 0.009)
        arms = {"stand": [[(-0.12, 0.74), (-0.21, 0.6), (-0.14, 0.48)], [(0.12, 0.74), (0.21, 0.6), (0.15, 0.48)]], "wave": [[(-0.12, 0.74), (-0.21, 0.6), (-0.14, 0.48)], [(0.12, 0.74), (0.24, 0.84), (0.28, 1.0)]], "fish": [[(-0.1, 0.72), (0.05, 0.6), (0.2, 0.62)], [(0.12, 0.74), (0.2, 0.62), (0.29, 0.64)]], "push": [[(-0.08, 0.72), (0.1, 0.7), (0.26, 0.74)], [(0.12, 0.74), (0.2, 0.68), (0.3, 0.7)]]}[act]
        for a in arms:
            P_(o.limb(a, 0.075, 0.05), 0.4)
            P_(o.C(*a[-1], 0.027), 0)
        P_(o.M([(-0.05, 0.8), (0.05, 0.8), (0.06, 0.72), (0.0, 0.66), (-0.04, 0.73)], 4), 0.2)
        P_(o.M([(-0.09, 0.95), (-0.1, 0.85), (-0.16, 0.76), (-0.08, 0.78), (0.0, 0.86)], 5), 0.5, None or 0.75, None, 1.2)
        face(o, 0.015, 0.89, 0.07)
        P_(o.M([(-0.17, 0.97), (-0.1, 1.0), (-0.06, 1.05), (0.06, 1.05), (0.1, 1.0), (0.18, 0.96), (0.02, 0.935)], 5), 0.6, 0.75, None, 1.4)
        if tool == "rod":
            o.line([(0.24, 0.6), (0.7, 1.0), (0.98, 1.0)], 1.5)
            o.line([(0.98, 1.0), (0.99, 0.3)], 0.6)

    def sheep(o, s_=1.0):
        for a in (-0.24, -0.14, 0.12, 0.22):
            P_(o.limb([(a, 0.25), (a, 0.0)], 0.055, 0.045), 0, fill=ink)
        n = 13
        A = fix(sum((o.C(0.27 * math.cos(TAU * i / n), 0.4 + 0.17 * math.sin(TAU * i / n), 0.095, None, 18) for i in range(n)), []) + o.C(0, 0.4, 0.29, 0.19))
        P_(A, 0.35)
        for i in range(12):
            a, b = -0.24 + 0.16 * (i % 4), 0.3 + 0.1 * (i // 4)
            o.line([(a + 0.03, b), (a + 0.012, b + 0.032), (a - 0.028, b + 0.015), (a - 0.012, b - 0.02), (a + 0.01, b - 0.002)], 0.75, 5)
        P_(o.M([(0.26, 0.6), (0.3, 0.68), (0.4, 0.68), (0.5, 0.54), (0.44, 0.47), (0.32, 0.48)], 6), 0.35)
        P_(o.M([(0.27, 0.64), (0.17, 0.6), (0.22, 0.55), (0.3, 0.6)], 4), 0.5)
        o.dot(0.39, 0.6, 0.017)

    def astronaut(o, act="stand", tool=None):
        P_(o.T([(-0.2, 0.42), (0.02, 0.42), (0.02, 0.82), (-0.2, 0.82)]), 0.5)
        for e in (-1, 1):
            P_(o.limb([(e * 0.07, 0.44), (e * 0.085, 0.06)], 0.13, 0.12), 0.4)
            P_(o.M([(e * 0.085 - 0.08, -0.01), (e * 0.085 - 0.075, 0.1), (e * 0.085 + 0.07, 0.1), (e * 0.085 + 0.11, 0.0)], 5), 0.4)
            o.line([(e * 0.085 - 0.06, 0.24), (e * 0.085, 0.225), (e * 0.085 + 0.06, 0.24)], 0.8, 4)
        P_(o.M([(-0.15, 0.74), (-0.16, 0.42), (0.16, 0.42), (0.15, 0.74), (0, 0.8)], 6), 0.4)
        P_(o.T([(-0.06, 0.55), (0.08, 0.55), (0.08, 0.67), (-0.06, 0.67)]), 0.4)
        for i in range(3):
            o.dot(-0.03 + 0.04 * i, 0.61, 0.011)
        arms = {"stand": [[(-0.13, 0.72), (-0.24, 0.6), (-0.2, 0.46)], [(0.13, 0.72), (0.24, 0.6), (0.2, 0.46)]], "wave": [[(-0.13, 0.72), (-0.24, 0.6), (-0.2, 0.46)], [(0.13, 0.72), (0.26, 0.82), (0.3, 1.0)]], "fish": [[(-0.1, 0.7), (0.06, 0.6), (0.2, 0.62)], [(0.13, 0.72), (0.22, 0.62), (0.29, 0.64)]], "push": [[(-0.08, 0.72), (0.1, 0.7), (0.26, 0.74)], [(0.12, 0.74), (0.2, 0.68), (0.3, 0.7)]], "cup": [[(-0.13, 0.72), (-0.24, 0.6), (-0.14, 0.5)], [(0.13, 0.72), (0.25, 0.64), (0.24, 0.8)]]}[act]
        for a in arms:
            P_(o.limb(a, 0.11, 0.09), 0.4)
            P_(o.C(*a[-1], 0.05), 0.3)
        P_(o.C(0, 0.95, 0.165), 0.3)
        P_(o.C(0.03, 0.95, 0.12, 0.1), 0.9, 0.75, 0.75, 1.3)
        P_(o.M([(-0.03, 1.0), (0.0, 1.03), (0.05, 1.03), (0.02, 0.99)], 4), 0)
        if tool == "rod":
            o.line([(0.24, 0.6), (0.7, 1.0), (0.98, 1.0)], 1.5)
            o.line([(0.98, 1.0), (0.99, 0.3)], 0.6)

    def robot(o, act="push"):
        for e in (-1, 1):
            P_(o.T([(e * 0.09 - 0.045, 0.08), (e * 0.09 + 0.045, 0.08), (e * 0.09 + 0.045, 0.36), (e * 0.09 - 0.045, 0.36)]), 0.4)
            P_(o.T([(e * 0.09 - 0.08, 0.0), (e * 0.09 + 0.1, 0.0), (e * 0.09 + 0.07, 0.09), (e * 0.09 - 0.06, 0.09)]), 0.4)
        P_(o.T([(-0.18, 0.35), (0.18, 0.35), (0.18, 0.74), (-0.18, 0.74)]), 0.4)
        P_(o.C(0.0, 0.58, 0.08), 0.4)
        o.line([(0, 0.58), (0.045, 0.62)], 1.2)
        for i in range(4):
            o.dot(-0.12 + 0.08 * i, 0.42, 0.014)
        for a in ([(-0.18, 0.7), (-0.06, 0.6), (0.24, 0.66)], [(0.18, 0.68), (0.26, 0.62), (0.34, 0.68)]) if act == "push" else ([(-0.18, 0.7), (-0.3, 0.6), (-0.26, 0.44)], [(0.18, 0.68), (0.3, 0.78), (0.32, 0.95)]):
            P_(o.limb(a, 0.06, 0.06), 0.4)
            P_(o.C(*a[-1], 0.045), 0.4)
        P_(o.T([(-0.05, 0.74), (0.05, 0.74), (0.05, 0.8), (-0.05, 0.8)]), 0.5)
        P_(o.T([(-0.16, 0.8), (0.16, 0.8), (0.16, 1.04), (-0.16, 1.04)]), 0.35)
        for e in (0.0, 0.1):
            P_(o.C(e, 0.94, 0.036), 0)
            o.dot(e + 0.008, 0.94, 0.016)
        o.line([(-0.04, 0.85), (0.12, 0.85)], 1.2)
        o.line([(0, 1.04), (0, 1.14)], 1.3)
        P_(o.C(0, 1.16, 0.025), 0, fill=ink)

    def yeti(o, act="cup"):
        def furry(P, n, amp):
            Q = smooth(P, True, 10)
            st = len(Q) / n
            cx, cy = sum(a for a, _ in Q) / len(Q), sum(b for _, b in Q) / len(Q)
            R = []
            for i in range(n):
                for q, g in ((0, 0), (0.55, 1.0)):
                    a, b = Q[int((i + q) * st) % len(Q)]
                    d = math.hypot(a - cx, b - cy) or 1
                    R.append((a + (a - cx) / d * amp * g, b + (b - cy) / d * amp * g))
            return o.T(R)
        for e in (-1, 1):
            P_(furry([(e * 0.04, 0.36), (e * 0.22, 0.34), (e * 0.2, 0.04), (e * 0.28, 0.0), (e * 0.06, 0.0)], 14, 0.018), 0.4)
        P_(furry([(-0.24, 0.36), (-0.28, 0.66), (-0.16, 0.9), (0.16, 0.9), (0.28, 0.66), (0.24, 0.36), (0, 0.3)], 32, 0.024), 0.4)
        for i in range(16):
            a, b = -0.17 + 0.115 * (i % 4) + 0.03 * (i // 4 % 2), 0.42 + 0.1 * (i // 4)
            o.line([(a - 0.02, b + 0.02), (a, b - 0.012), (a + 0.02, b + 0.02)], 0.8, 4)
        for a in ([(-0.22, 0.8), (-0.36, 0.6), (-0.26, 0.44)], [(0.22, 0.8), (0.36, 0.66), (0.3, 0.84)]) if act == "cup" else ([(-0.22, 0.8), (-0.38, 0.62), (-0.34, 0.4)], [(0.22, 0.8), (0.4, 0.94), (0.42, 1.14)]):
            P_(o.limb(a, 0.12, 0.085), 0.4)
        P_(furry([(-0.15, 0.96), (-0.13, 1.14), (0, 1.22), (0.13, 1.14), (0.15, 0.96), (0, 0.86)], 20, 0.02), 0.35)
        P_(o.M([(-0.07, 0.98), (-0.05, 1.08), (0.05, 1.09), (0.12, 1.06), (0.12, 0.96), (0.03, 0.91)], 6), 0.2)
        for e in (0.0, 0.075):
            o.dot(e, 1.03, 0.014)
        o.line([(-0.01, 0.965), (0.04, 0.945), (0.09, 0.97)], 1.0, 4)

    def teapot(o, u, w, s=1.0):
        q = o.at(u, w, s)
        P_(q.limb([(0.09, 0.05), (0.17, 0.07), (0.19, 0.15)], 0.045, 0.025), 0.3)
        P_(_clip(q.C(-0.11, 0.09, 0.065), q.C(-0.11, 0.09, 0.04), SUB), 0)
        P_(q.M([(-0.09, 0.01), (-0.12, 0.09), (-0.05, 0.17), (0.05, 0.17), (0.12, 0.09), (0.09, 0.01)], 6), 0.4)
        P_(q.M([(-0.05, 0.17), (0, 0.21), (0.05, 0.17)], 4), 0.3)
        P_(q.C(0, 0.215, 0.018), 0)

    def cup(o, u, w):
        P_(o.M([(u - 0.04, w + 0.06), (u - 0.03, w), (u + 0.03, w), (u + 0.04, w + 0.06)], 4), 0.4)

    # ================================================================ the scenes; o is about one unit wide
    def swing(o, odd):
        land(o)
        tree(o, 0.27, 0.0, 0.8, -0.16)
        for u in (-0.23, -0.05):
            o.line([(u + 0.04, 0.6), (u, 0.17)], 1.1)
        P_(o.limb([(-0.3, 0.6), (0.0, 0.62), (0.2, 0.52)], 0.018, 0.035), 0.4)
        clump(o, -0.3, 0.62, 0.09)
        q = o.at(-0.14, 0.13, 0.36, -1, 0.1)
        lady(q, "swing")
        P_(o.T([(-0.27, 0.16), (-0.02, 0.17), (-0.02, 0.185), (-0.27, 0.175)]), 0)
        (robot if odd else man)(o.at(0.2 - 0.6, 0.0, 0.34, 1), "push")
        birds(o, -0.42, 0.78)
        sheep(o.at(0.4, -0.03, 0.2, -1))

    def saucer(o, odd):
        land(o)
        hills(o, 0.02, 0.18)
        poplar(o, 0.4, 0.0, 0.5)
        poplar(o, 0.3, 0.0, 0.38)
        # the cottage
        P_(o.T([(0.02, 0.0), (0.22, 0.0), (0.22, 0.2), (0.02, 0.2)]), 0.35, 0.1)
        P_(o.T([(-0.03, 0.19), (0.04, 0.34), (0.2, 0.34), (0.27, 0.19)]), 0.6, 1.2, 1.35)
        P_(o.T([(0.16, 0.3), (0.2, 0.3), (0.2, 0.41), (0.16, 0.41)]), 0.4)
        P_(o.T([(0.05, 0.0), (0.1, 0.0), (0.1, 0.12), (0.05, 0.12)]), 0, fill=ink)
        for u in (0.145,):
            P_(o.T([(u, 0.07), (u + 0.045, 0.07), (u + 0.045, 0.13), (u, 0.13)]), 0)
            o.line([(u + 0.0225, 0.07), (u + 0.0225, 0.13)], 0.8)
        o.line([(0.18, 0.42), (0.16, 0.47), (0.2, 0.52), (0.17, 0.58)], 0.8)
        if odd:
            for i in range(9):
                t0 = 0.6 - 0.063 * i
                a = 0.05 + 0.012 * i
                k.put(k.poly(lens(*o.q([(-0.24 - a, t0)])[0], *o.q([(-0.24 + a, t0)])[0], 0.0022)), ink)
            for e in (-1, 1):
                o.line([(-0.24 + e * 0.05, 0.64), (-0.24 + e * 0.17, 0.0)], 0.8)
            sheep(o.at(-0.25, 0.26, 0.2, 1, 0.25))
            P_(o.C(-0.24, 0.735, 0.085, 0.08), 0.4)
            face(o, -0.25, 0.745, 0.032)
            P_(o.C(-0.24, 0.68, 0.2, 0.055), 0.6, 1.3, 0.1, 1.1)
            for i in range(6):
                P_(o.C(-0.38 + 0.056 * i, 0.665 - 0.012 * math.sin(math.pi * (i + 0.5) / 6), 0.011), 0)
        else:
            cloud(o, -0.24, 0.68, 1.3)
            sheep(o.at(-0.3, 0.0, 0.22))
        man(o.at(-0.42 if odd else -0.1, 0.0, 0.3, 1), "wave")
        sheep(o.at(-0.06, -0.05, 0.17, -1))

    def temple(o, odd):
        land(o)
        poplar(o, -0.44, 0.0, 0.52)
        # the ruin
        for i, h in enumerate((0.42, 0.42, 0.42, 0.24)):
            u = -0.36 + 0.1 * i
            P_(o.T([(u - 0.02, 0.05), (u + 0.02, 0.05), (u + 0.018, 0.05 + h), (u - 0.018, 0.05 + h)]), 0.55, 0.0, 1.57)
            P_(o.T([(u - 0.03, 0.03), (u + 0.03, 0.03), (u + 0.026, 0.06), (u - 0.026, 0.06)]), 0.3)
            if h > 0.3:
                P_(o.T([(u - 0.028, 0.04 + h), (u + 0.028, 0.04 + h), (u + 0.032, 0.07 + h), (u - 0.032, 0.07 + h)]), 0.3)
        P_(o.T([(-0.41, 0.49), (-0.11, 0.49), (-0.11, 0.54), (-0.41, 0.54)]), 0.4)
        P_(o.T([(-0.42, 0.54), (-0.1, 0.54), (-0.26, 0.63)]), 0.35)
        P_(o.T([(-0.42, 0.0), (0.0, 0.0), (-0.02, 0.035), (-0.4, 0.035)]), 0.5)
        grass(o, -0.06, 0.3, 5, 0.06)
        if odd:                                                               # a long neck has come for the leaves
            tree(o, 0.42, 0.0, 0.66, 0.1)
            P_(o.limb([(0.02, 0.2), (-0.16, 0.12), (-0.3, 0.05)], 0.09, 0.012), 0.45)
            for a in (0.08, 0.2):
                P_(o.limb([(a, 0.18), (a + 0.01, 0.0)], 0.06, 0.05), 0.45)
            A = o.M([(0.0, 0.24), (0.06, 0.32), (0.18, 0.33), (0.25, 0.42), (0.27, 0.56), (0.25, 0.66), (0.28, 0.71), (0.36, 0.7), (0.38, 0.66), (0.33, 0.63), (0.34, 0.5), (0.32, 0.34), (0.26, 0.16), (0.12, 0.11), (0.02, 0.15)])
            P_(A, 0.4)
            for a in (0.04, 0.23):
                P_(o.limb([(a, 0.17), (a + 0.01, -0.01)], 0.065, 0.055), 0.45)
            for i in range(9):
                a, b = 0.06 + 0.045 * (i % 4), 0.2 + 0.05 * (i // 4)
                o.line([(a - 0.012, b), (a, b + 0.012), (a + 0.012, b)], 0.8, 4)
            o.dot(0.32, 0.685, 0.008)
            o.line([(0.37, 0.665), (0.34, 0.655), (0.32, 0.66)], 0.9, 4)
        else:
            tree(o, 0.3, 0.0, 0.75, 0.08)
        lady(o.at(-0.1 if odd else 0.0, -0.05, 0.3, 1 if odd else -1), "wave")
        sheep(o.at(-0.3, -0.05, 0.18))
        birds(o, 0.02, 0.76)

    def bridge(o, odd):
        hills(o, 0.1, 0.14)
        tree(o, -0.42, 0.12, 0.55, -0.05)
        # water
        for j in range(8):
            for i in range(5):
                a = -0.46 + 0.19 * i + 0.07 * (j % 2)
                b = -0.02 - 0.02 * j
                o.line([(a, b), (a + 0.035, b + 0.007), (a + 0.07, b), (a + 0.105, b + 0.007)], 0.8, 4)
        A = _clip(o.T([(-0.48, 0.0), (-0.48, 0.13)] + [(-0.48 + 0.72 * i / 20, 0.13 + 0.09 * math.sin(math.pi * i / 20)) for i in range(21)] + [(0.24, 0.0)]), fix(o.C(-0.12, 0.0, 0.15, 0.13)), SUB)
        P_(A, 0.3, 0.8, 0.0)
        for i in range(4):
            for j in range(9):
                a, b = -0.46 + 0.078 * j + 0.03 * (i % 2), 0.02 + 0.035 * i
                if math.hypot((a + 0.12) / 0.19, b / 0.17) > 1 and a < 0.2:
                    o.line([(a, b), (a, b + 0.03)], 0.7)
        o.line([(-0.48 + 0.72 * i / 20, 0.155 + 0.09 * math.sin(math.pi * i / 20)) for i in range(21)], 1.6, 2)
        for i in range(15):
            a = 0.155 + 0.17 * math.cos(math.pi * i / 14) * 0
            t = math.pi * i / 14
            del a
            o.line([(-0.12 + 0.15 * math.cos(t), 0.13 * math.sin(t)), (-0.12 + 0.19 * math.cos(t), 0.17 * math.sin(t))], 0.8)
        (astronaut if odd else man)(o.at(-0.06, 0.225, 0.36), "fish", "rod")
        # a boat
        q = o.at(0.32, -0.12, 0.34, -1)
        lady(q.at(0.05, 0.12, 0.9), "hold", True)
        P_(q.M([(-0.5, 0.26), (-0.34, 0.05), (0.34, 0.05), (0.5, 0.26), (0, 0.2)], 6), 0.5, 1.2, 0.05)
        o.line([(0.16, -0.14), (0.26, 0.02)], 1.6)
        for i in range(4):                                                    # reeds
            a = 0.4 + 0.022 * i
            o.line([(a, -0.02), (a + 0.008, 0.12 + 0.03 * (i % 2))], 1.0)
            P_(o.C(a + 0.008, 0.13 + 0.03 * (i % 2), 0.008, 0.022), 0, fill=ink)
        poplar(o, 0.44, 0.12, 0.42)
        birds(o, 0.1, 0.72)

    def mill(o, odd):
        land(o)
        hills(o, 0.0, 0.13)
        P_(o.T([(0.02, 0.0), (0.26, 0.0), (0.21, 0.42), (0.07, 0.42)]), 0.4, 0.05, 1.5)
        P_(o.M([(0.05, 0.41), (0.08, 0.5), (0.14, 0.53), (0.2, 0.5), (0.23, 0.41)], 6), 0.5)
        P_(o.T([(0.1, 0.0), (0.18, 0.0), (0.18, 0.1)] + [(0.14 + 0.04 * math.cos(math.pi * i / 8), 0.1 + 0.04 * math.sin(math.pi * i / 8)) for i in range(9)] + [(0.1, 0.1)]), 0, fill=ink)
        P_(o.T([(0.12, 0.24), (0.16, 0.24), (0.16, 0.3), (0.12, 0.3)]), 0)
        t0 = v(0.1, 0.7)
        for i in range(4):                                                    # sails
            a = t0 + math.pi / 2 * i
            R = lambda pts: [(0.14 + p, 0.44 + q) for p, q in _rot(pts, a)]
            P_(o.T(R([(0.05, 0.005), (0.34, 0.005), (0.34, 0.075), (0.05, 0.075)])), 0.35)
            o.line(R([(0, 0), (0.36, 0)]), 1.7)
            for j in range(1, 6):
                o.line(R([(0.05 + 0.048 * j, 0.005), (0.05 + 0.048 * j, 0.075)]), 0.7)
            o.line(R([(0.05, 0.04), (0.34, 0.04)]), 0.7)
        P_(o.C(0.14, 0.44, 0.02), 0, fill=ink)
        lady(o.at(-0.2, -0.02, 0.36), "hold")
        o.line([(-0.092, -0.03), (-0.092, 0.32), (-0.07, 0.36), (-0.045, 0.34), (-0.055, 0.31)], 1.7)
        sheep(o.at(-0.4, -0.02, 0.22))
        if odd:                                                               # one of the flock is not a sheep
            q = o.at(0.4, -0.02, 0.25, -1)
            P_(q.limb([(-0.2, 0.3), (-0.36, 0.2), (-0.5, 0.24)], 0.15, 0.02), 0.4)
            for a in (-0.08, 0.1):
                P_(q.limb([(a, 0.26), (a - 0.03, 0.12), (a + 0.02, 0.0)], 0.13, 0.07), 0.4)
            P_(q.M([(-0.24, 0.36), (-0.16, 0.52), (0.06, 0.62), (0.12, 0.8), (0.24, 0.9), (0.44, 0.86), (0.52, 0.76), (0.44, 0.68), (0.28, 0.66), (0.24, 0.44), (0.12, 0.26), (-0.1, 0.22)]), 0.4)
            P_(q.limb([(0.2, 0.5), (0.3, 0.46), (0.34, 0.52)], 0.05, 0.03), 0.3)
            q.dot(0.3, 0.81, 0.022)
            for i in range(4):
                P_(q.T([(0.33 + 0.04 * i, 0.7), (0.36 + 0.04 * i, 0.7), (0.345 + 0.04 * i, 0.665)]), 0)
            P_(q.M([(0.08, 0.92), (0.24, 0.93), (0.4, 0.92), (0.24, 0.97)], 5), 0.3)      # in a bonnet
            P_(q.M([(0.14, 0.94), (0.16, 1.02), (0.3, 1.02), (0.33, 0.94)], 5), 0.4)
        else:
            sheep(o.at(0.4, -0.02, 0.22, -1))
        cloud(o, -0.28, 0.66, 1.1)
        birds(o, -0.12, 0.56)

    def kraken(o, odd):
        for j in range(9):
            for i in range(6):
                a = -0.5 + 0.17 * i + 0.07 * (j % 2)
                b = 0.02 - 0.02 * j
                o.line([(a, b), (a + 0.03, b + 0.007), (a + 0.06, b), (a + 0.09, b + 0.007)], 0.8, 4)
        P_(o.M([(-0.5, 0.05), (-0.42, 0.16), (-0.32, 0.2), (-0.24, 0.12), (-0.18, 0.04), (-0.34, 0.02)], 6), 0.45)
        P_(o.T([(-0.38, 0.17), (-0.29, 0.17), (-0.305, 0.44), (-0.365, 0.44)]), 0.5, 0.0, 1.5)
        for j in range(2):
            P_(o.T([(-0.378 + 0.004 * j, 0.24 + 0.1 * j), (-0.292 - 0.004 * j, 0.24 + 0.1 * j), (-0.295 - 0.004 * j, 0.28 + 0.1 * j), (-0.375 + 0.004 * j, 0.28 + 0.1 * j)]), 0, fill=ink)
        P_(o.T([(-0.36, 0.44), (-0.31, 0.44), (-0.31, 0.51), (-0.36, 0.51)]), 0)
        P_(o.T([(-0.375, 0.51), (-0.295, 0.51), (-0.335, 0.57)]), 0.5)
        for e, a in ((-1, 0.15), (-1, -0.15), (1, 0.15), (1, -0.12)):
            o.line([(-0.335 + e * 0.05, 0.475 + a * 0.15), (-0.335 + e * 0.13, 0.475 + a * 0.6)], 0.9)
        if odd:
            for pts in ([(0.12, 0.0), (0.02, 0.1), (0.08, 0.24), (-0.02, 0.32), (-0.06, 0.26)], [(0.36, 0.0), (0.46, 0.12), (0.4, 0.26), (0.48, 0.36), (0.44, 0.42)], [(0.02, -0.02), (-0.08, 0.05), (-0.06, 0.13), (-0.12, 0.17)]):
                P_(o.limb(pts, 0.065, 0.015), 0.45)
                Q = smooth(pts, False, 5)
                for i in range(3, len(Q) - 3, 3):
                    P_(o.C(Q[i][0] + 0.008, Q[i][1], 0.0085), 0, edge=0.7)
            P_(o.M([(0.12, 0.02), (0.1, 0.18), (0.13, 0.34), (0.24, 0.42), (0.35, 0.34), (0.38, 0.18), (0.36, 0.02), (0.24, -0.01)]), 0.4)
            for e in (0.19, 0.29):
                P_(o.C(e, 0.17, 0.033), 0)
                o.dot(e - 0.008, 0.168, 0.016)
            o.line([(0.2, 0.09), (0.24, 0.075), (0.28, 0.09)], 1.2, 4)
        else:
            P_(o.T([(0.22, 0.12), (0.23, 0.12), (0.23, 0.6), (0.22, 0.6)]), 0)
            P_(o.M([(0.235, 0.56), (0.42, 0.36), (0.4, 0.18), (0.235, 0.17)], 6), 0.35)
            P_(o.M([(0.215, 0.5), (0.08, 0.3), (0.1, 0.18), (0.215, 0.17)], 6), 0.35)
            P_(o.M([(0.04, 0.12), (0.1, 0.01), (0.36, 0.01), (0.44, 0.12), (0.24, 0.1)], 6), 0.5, 1.2, 0.05)
        q = o.at(-0.05, -0.11, 0.33, 1)
        man(q.at(-0.02, 0.1, 0.85), "wave")
        P_(q.M([(-0.5, 0.3), (-0.34, 0.06), (0.34, 0.06), (0.5, 0.3), (0, 0.22)], 6), 0.5, 1.2, 0.05)
        o.line([(0.02, -0.12), (0.1, 0.02)], 1.6)
        cloud(o, 0.02, 0.62, 1.3)
        birds(o, -0.2, 0.6, 4)

    def tea(o, odd):
        land(o)
        tree(o, -0.4, 0.0, 0.66, 0.04)
        P_(o.limb([(0.05, 0.0), (0.05, 0.2)], 0.03, 0.03), 0.4)
        P_(o.M([(-0.02, 0.0), (0.05, 0.03), (0.12, 0.0), (0.05, -0.01)], 4), 0.3)
        (yeti if odd else man)(o.at(0.3, -0.01, 0.42, -1), "cup" if odd else "stand")
        lady(o.at(-0.18, -0.02, 0.36), "cup")
        P_(o.M([(-0.09, 0.21), (-0.1, 0.12), (0.2, 0.12), (0.19, 0.21), (0.05, 0.2)], 5), 0.35, 1.0, 1.4)
        P_(o.C(0.05, 0.21, 0.14, 0.022), 0)
        teapot(o, 0.05, 0.212, 0.6)
        cup(o.at(0, 0, 0.6), -0.07, 0.36)
        P_(o.C(-0.04, 0.225, 0.02, 0.012), 0.3)
        o.line([(0.05, 0.36), (0.035, 0.41), (0.065, 0.45), (0.045, 0.5)], 0.9)
        sheep(o.at(0.02, -0.1, 0.17))
        birds(o, 0.1, 0.66)

    def balloon(o, odd):
        hills(o, 0.0, 0.18)
        land(o)
        P_(o.C(0.05, 0.56, 0.19, 0.21), 0.4)
        for t in (-0.62, -0.22, 0.22, 0.62):
            o.line([(0.05 + 0.02 * t, 0.77), (0.05 + 0.27 * t, 0.62), (0.05 + 0.27 * t, 0.5), (0.05 + 0.1 * t, 0.36)], 1.0)
        for j, b in enumerate((0.62, 0.5)):
            for i in range(6):
                a = -0.12 + 0.068 * i
                o.line([(a, b), (a + 0.017, b - 0.018), (a + 0.034, b), (a + 0.051, b - 0.018), (a + 0.068, b)] if i < 5 else [(a, b), (a + 0.017, b - 0.015)], 0.8, 4)
        for e in (-1, 1):
            o.line([(0.05 + e * 0.09, 0.375), (0.05 + e * 0.05, 0.24)], 0.9)
        (astronaut if odd else lady)(o.at(0.05, 0.13, 0.24), "wave")
        P_(o.T([(-0.01, 0.12), (0.11, 0.12), (0.12, 0.23), (-0.02, 0.23)]), 0.4, 0.8, 0.8)
        for j in range(3):
            o.line([(-0.015, 0.15 + 0.027 * j), (0.115, 0.15 + 0.027 * j)], 0.7)
        tree(o, -0.38, 0.0, 0.5, -0.05)
        poplar(o, 0.44, 0.0, 0.44)
        lady(o.at(-0.13, -0.04, 0.28), "wave")
        (robot if odd else man)(o.at(0.3, -0.04, 0.29, -1), "wave")
        cloud(o, 0.36, 0.66, 1.0)
        cloud(o, -0.3, 0.68, 0.9)

    def sprig(x, y, s, a):
        """A flower branch between the scenes."""
        o = Pen(x, y, s, ch([1, -1]), a)
        o.line([(-0.5, -0.05), (-0.2, 0.06), (0.15, 0.0), (0.5, 0.08)], 1.6)
        for i in range(8):
            t = -0.42 + 0.115 * i
            b = 0.05 * math.sin(4 * t + 1)
            e = 1 if i % 2 else -1
            L = 0.17
            P_(o.T([(t + p, b + q) for p, q in _petal(L, 0.075, 0.9 * e + 0.2)]), 0.45)
            o.line([(t, b), (t + L * 0.85 * math.cos(0.9 * e + 0.2), b + L * 0.85 * math.sin(0.9 * e + 0.2))], 0.7)
        for u, w, r, n in ((-0.02, 0.06, 0.17, 6), (0.34, 0.04, 0.11, 5), (-0.36, 0.03, 0.1, 5)):
            for ring, g in ((1.0, 0.0), (0.68, 0.5), (0.4, 0.2)):
                for i in range(n):
                    t = TAU * (i + g) / n
                    P_(o.T([(u + p, w + q) for p, q in _petal(r * ring, r * ring * 0.95, t, 1.5, 12)]), 0.35, 0.75, t + 0.4)
            P_(o.C(u, w, r * 0.14), 0.6)

    scenes = [swing, saucer, temple, bridge, mill, kraken, tea, balloon]
    nx = max(1, round(X / 0.56))
    w = X / nx
    S = min(S, w * 0.77)
    rowh = S * 0.98
    ny = math.ceil(Y / rowh) + 1
    deck, told = [], []
    off = v(0.0, 0.3)
    for j in range(ny):
        for i in range(-1, nx + 1):
            x = (i + 0.5 + 0.5 * (j % 2)) * w
            y = (j + 0.62 - off) * rowh
            if x < -0.5 * S or x > X + 0.5 * S:
                continue
            if not deck:
                deck = rng.sample(scenes, len(scenes))
                if told and deck[-1].__name__ == told[-1]:
                    deck.reverse()
            sprig(x + 0.5 * w, y - 0.12 * S, S * 0.36, v(-0.5, 0.5))
            q = deck.pop()
            told.append(q.__name__)
            o = Pen(x, y, S, ch([1, -1]))
            if q in (kraken, tea, bridge):                                    # low scenes leave room above for a branch
                sprig(x + 0.06 * S, y - 0.86 * S, S * 0.4, v(-0.25, 0.25))
            q(o, rng.random() < 0.8)
    seal(doc, W, H)
    title = "Funny Toile Fabric With Engraved Country Scenes, UFO, Dinosaur, Yeti Tea Party And Astronaut Among Trees And Sheep, One Color Vintage Print"
    return doc, _out("toile_tales", "Odd Toile Country Scenes", title, ["Vintage Toile Print", "Engraved Country Scenes", "Funny Fabric Design"], "Old printed cloth in one ink: swings, sheep and windmills, and visitors who do not belong there.",
                     ["toile", "vintage", "engraving", "fabric", "one color", "countryside", "sheep", "windmill", "ufo", "dinosaur", "funny", "wallpaper", "hatching", "etching"], [ink, mix(ink, paper, 0.5)], paper)


# ---------------------------------------------------------------- koi
#        deep, light water, pads (3), lotus, fish white, patches (4)
POND = [("#0E3B4A", "#1F6F7A", ["#2F8A5A", "#4FA86A", "#1F6B52"], "#F9A8C0", "#FFF8EC", ["#F2502E", "#1E1A22", "#F9A82E", "#D8323A"]), ("#1A2350", "#3A56A0", ["#3F8A8A", "#5FB09A", "#2F6A80"], "#F7C6E0", "#FFFFFF", ["#FF6A3A", "#1A1630", "#FFC23A", "#E8405A"]), ("#CFE8E2", "#EAF7F2", ["#5FA87A", "#8FC48A", "#3F8A6A"], "#F290A8", "#FFFFFF", ["#F2603A", "#2A2A33", "#F7B03A", "#D83A3A"]),
        ("#2A1A3A", "#5A3A78", ["#4F7A8A", "#7AA08A", "#3A5A78"], "#FFB8A0", "#FFF4E4", ["#FF7A4A", "#17121E", "#FFCB4A", "#F2506A"]), ("#143A2E", "#2F7A5A", ["#7AA83F", "#A0C45A", "#4F8A3A"], "#FFE0EA", "#FFFBEE", ["#F2562E", "#1A1C1A", "#FFB52E", "#C8303A"]), ("#F4E4CC", "#FBF3E4", ["#7A9A6A", "#A8B88A", "#5A7F62"], "#E8788A", "#FFFFFF", ["#D8482E", "#2A2430", "#E89A2E", "#B82E38"])]


def koi_pond(rng, W, H, pal=None):
    deep, light, pads, lotus, white, inks = _colors(rng, POND)
    doc, k, X, Y, m = _start(W, H, deep)
    v, ch = rng.uniform, rng.choice
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    dk = mix(deep, "#06080F", 0.55) if luminance(deep) < 0.35 else mix(deep, "#3A5A5A", 0.6)
    S = lambda P, c, a=0.8, s=0.03, to=0.7, light_=0.0: _soft(k, P, c, dk, a, s, to, None, light_)
    # ---- water: light that gathers in the middle, then rings
    cx, cy = X * v(0.35, 0.65), Y * v(0.35, 0.65)
    for i in range(60):
        q = 1 - i / 60
        k.put(k.ell(cx, cy, 0.95 * q * max(X, 0.9), 0.95 * q * max(Y, 0.9)), mix(deep, light, 0.75 * (i / 59) ** 1.3))
    wave = mix(light, WHITE, 0.25)

    def ring(x, y, r, n, c):
        for i in range(n):
            g = r * (i + 1) / n
            A = _clip(k.ell(x, y, g), k.ell(x, y, g - 0.0022 - 0.0012 * (n - i) / n), SUB)
            k.put(A, mix(c, mix(deep, light, 0.5), 0.25 + 0.55 * i / n))
    # ---- who swims where: spines first, so that nobody crosses anybody
    fish, solid = [], []
    want = max(3, round(X * Y * 6.5))
    tries = 0
    while len(fish) < want and tries < 900:
        tries += 1
        L = v(0.3, 0.44) * (0.92 if X * Y < 1.2 else 1.0) * (1 if tries < 300 else 0.8 if tries < 600 else 0.62)
        x, y, a, bend = v(-0.02, X + 0.02), v(-0.02, Y + 0.02), v(0, TAU), v(-1.5, 1.5)
        P = []
        n = 40
        t = a
        px, py = x, y
        for i in range(n + 1):
            P.append((px, py))
            t += bend / n * math.sin(math.pi * 1.3 * i / n + 0.4)
            px, py = px - L / n * math.cos(t), py - L / n * math.sin(t)
        rad = 0.125 * L
        pts = [(P[i][0], P[i][1], rad * 1.5) for i in (0, 5, 10, 15, 20, 25, 30, 35, 40)] + [(P[-1][0] + (P[-1][0] - P[-6][0]) * 1.5, P[-1][1] + (P[-1][1] - P[-6][1]) * 1.5, rad)]
        inside = sum(0.03 < p[0] < X - 0.03 and 0.03 < p[1] < Y - 0.03 for p in pts)
        if inside < 7 or any(math.hypot(p[0] - q[0], p[1] - q[1]) < p[2] + q[2] for p in pts for q in solid):
            continue
        fish.append((P, L))
        solid += pts
    # ---- pads float in the gaps
    leaves = []
    tries = 0
    while tries < 1400 and len(leaves) < X * Y * 22:
        tries += 1
        r = v(0.05, 0.105) if tries < 700 else v(0.022, 0.05)
        x, y = v(-0.04, X + 0.04), v(-0.04, Y + 0.04)
        if any(math.hypot(x - q[0], y - q[1]) < r + q[2] * 0.95 for q in solid) or any(math.hypot(x - q[0], y - q[1]) < (r + q[2]) * 0.93 for q in leaves):
            continue
        leaves.append((x, y, r))
    for x, y, r in rng.sample(leaves, min(len(leaves), max(3, int(3.5 * X * Y)))):
        ring(x, y, r * 2.3, 6, wave)
    for _ in range(int(70 * X * Y)):                                          # glints
        x, y, L = v(0, X), v(0, Y), v(0.015, 0.05)
        k.put(k.poly([(x - L, y), (x, y - 0.0016), (x + L, y + 0.001), (x, y + 0.0018)]), mix(mix(deep, light, 0.6), WHITE, 0.16))

    def koi(P, L):
        n = len(P) - 1

        def frame(i):
            i = max(0, min(n, i))
            (ax, ay), (bx, by) = P[max(0, i - 1)], P[min(n, i + 1)]
            d = math.hypot(bx - ax, by - ay) or 1e-9
            return P[i], ((bx - ax) / d, (by - ay) / d)                      # towards the tail
        wd = lambda t: 0.118 * L * (0.36 + 0.64 * math.sin(math.pi / 2 * t / 0.17) ** 0.8 if t < 0.17 else 1.0) * (1 - max(0, (t - 0.3) / 0.7) ** 1.35 * 0.86)

        def at(t, s):
            """A point of the body: t from nose to tail, s across in body widths."""
            i = t * n
            (x, y), (dx, dy) = frame(int(round(i)))
            w = wd(min(1, max(0.0, t)))
            return (x - dy * w * s, y + dx * w * s)
        nose = (P[0][0] - (P[1][0] - P[0][0]) * 1.1, P[0][1] - (P[1][1] - P[0][1]) * 1.1)
        body = fix(k.poly(smooth([nose] + [at(i / 24, 1.0) for i in range(25)] + [at(1 - i / 24, -1.0) for i in range(25)], True, 3)))
        kind = ch(["kohaku", "kohaku", "sanke", "gold", "black", "red", "spot"])
        base, marks = {"kohaku": (white, [inks[0]]), "sanke": (white, [inks[0], inks[1]]), "gold": (inks[2], [mix(inks[2], WHITE, 0.55)]), "black": (inks[1], [inks[0], white]), "red": (inks[0], [white]), "spot": (white, [inks[3]])}[kind]
        finc = mix(base, WHITE, 0.35) if kind != "black" else mix(inks[1], light, 0.35)

        def fin(root0, root1, tip, spread, c, rays=7):
            """A fin that opens like a fan between two points of the body."""
            a, b = root0, root1
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dx, dy = tip[0] - mx, tip[1] - my
            d = math.hypot(dx, dy) or 1e-9
            E = []
            for i in range(rays):
                f = (i / (rays - 1) - 0.5) * 2
                ex, ey = _rot([(dx, dy)], f * spread)[0]
                g = 1 - 0.22 * f * f
                E.append((mx + ex * g, my + ey * g))
            edge = []
            for i, e in enumerate(E):
                edge.append(e)
                if i < rays - 1:
                    q = E[i + 1]
                    edge.append(((e[0] + q[0]) / 2 - dx * 0.02, (e[1] + q[1]) / 2 - dy * 0.02))
            A = fix(k.poly([a] + smooth(edge, False, 4) + [b]))
            S(A, c, 0.8, 0.02, 0.35)
            Z = []
            for i, e in enumerate(E):
                f = i / (rays - 1)
                s0 = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
                Z += pen(k, [s0, (s0[0] + (e[0] - s0[0]) * 0.93, s0[1] + (e[1] - s0[1]) * 0.93)], 0.0016)
            Z = _clip(fix(Z), A, AND)
            if Z:
                k.put(Z, mix(c, dk, 0.28))
        parts = []
        sway = v(-0.25, 0.25)
        for s in (-1, 1):
            (x, y), (dx, dy) = frame(int(0.27 * n))
            nx, ny = -dy * s, dx * s
            parts.append((at(0.22, s * 0.8), at(0.34, s * 0.85), (x + nx * 0.29 * L + dx * (0.17 + 0.08 * sway * s) * L, y + ny * 0.29 * L + dy * (0.17 + 0.08 * sway * s) * L), 0.52 * -s, 7))
            (x, y), (dx, dy) = frame(int(0.6 * n))
            nx, ny = -dy * s, dx * s
            parts.append((at(0.56, s * 0.8), at(0.64, s * 0.8), (x + nx * 0.15 * L + dx * 0.12 * L, y + ny * 0.15 * L + dy * 0.12 * L), 0.42 * -s, 5))
        (x, y), (dx, dy) = frame(n)
        tdx, tdy = _rot([(dx, dy)], sway)[0]
        # shadow on the ground of the pond
        off = (0.018, 0.032)
        sh_ = [(p + off[0], q + off[1]) for p, q in smooth([at(i / 24, 1.0) for i in range(25)] + [at(1 - i / 24, -1.0) for i in range(25)], True, 2)]
        T_ = [(x + off[0], y + off[1]), (x + tdx * 0.27 * L - tdy * 0.12 * L + off[0], y + tdy * 0.27 * L + tdx * 0.12 * L + off[1]), (x + tdx * 0.2 * L + off[0], y + tdy * 0.2 * L + off[1]), (x + tdx * 0.27 * L + tdy * 0.12 * L + off[0], y + tdy * 0.27 * L - tdx * 0.12 * L + off[1])]
        shade = fix(k.poly(sh_) + k.poly(T_) + sum((k.poly([(p + off[0], q + off[1]) for p, q in (a, b, c)]) for a, b, c, _s, _r in parts), []))
        k.put(shade, mix(deep, dk, 0.55) if luminance(deep) < 0.35 else mix(deep, dk, 0.35))
        for a, b, tip, sp, rays in parts:
            fin(a, b, tip, sp, finc, rays)
        for s in (-1, 1):                                                     # tail: two lobes
            tx, ty = _rot([(tdx, tdy)], 0.42 * s)[0]
            fin(at(0.985, 0.9 * s), at(0.985, -0.5 * s), (x + tx * 0.3 * L, y + ty * 0.3 * L), 0.3 * s, finc, 6)
        S(body, base, 0.8, 0.045 * L / 0.4, 0.55, 0.15)
        for i, c in enumerate(marks):                                         # patches
            for q in range(ch([2, 3, 4]) if i == 0 else ch([3, 4, 6])):
                t = v(0.02, 0.2) if q == 0 and i == 0 and rng.random() < 0.6 else v(0.18, 0.95)
                s0, g = v(-0.6, 0.6), (v(0.07, 0.15) if i == 0 else v(0.02, 0.05))
                B = []
                for j in range(9):
                    b = TAU * j / 9
                    rr = v(0.72, 1.25)
                    B.append(at(min(1, max(0.0, t + g * rr * math.cos(b))), s0 + (1.15 if i == 0 else 0.42) * rr * math.sin(b)))
                A = _clip(fix(k.poly(smooth(B, True, 6))), body, AND)
                if A:
                    S(A, c, 0.8, 0.02, 0.45)
        # scales, as fine arcs along the back
        Z = []
        for i in range(9, 33):
            t = i / n
            for j in range(-3, 4):
                s = (j + 0.5 * (i % 2)) / 3.4
                if abs(s) > 0.86:
                    continue
                p, q, r = at(t - 0.008, s - 0.15), at(t + 0.018, s), at(t - 0.008, s + 0.15)
                Z += pen(k, smooth([p, q, r], False, 4), 0.0012)
        Z = _clip(fix(Z), body, AND)
        if Z:
            k.put(Z, mix(base, dk, 0.24) if kind != "black" else mix(inks[1], WHITE, 0.25))
        fin(at(0.4, 0.05), at(0.66, 0.05), at(0.78, 0.55 if sway > 0 else -0.55), 0.3 if sway > 0 else -0.3, mix(finc, base, 0.4), 6)
        k.put(fix(pen(k, smooth([at(0.17, -0.82), at(0.195, -0.3), at(0.2, 0.0), at(0.195, 0.3), at(0.17, 0.82)], False, 8), 0.002)), mix(base, dk, 0.35))
        for s in (-1, 1):
            (x, y), (dx, dy) = frame(int(0.075 * n))
            e = at(0.09, 0.64 * s)
            k.put(k.ell(*e, 0.0105 * L / 0.4), mix(base, dk, 0.2))
            k.put(k.ell(*e, 0.0078 * L / 0.4), "#120E16")
            k.put(k.ell(e[0] - 0.003, e[1] - 0.004, 0.0024 * L / 0.4), WHITE)
            h = at(0.012, 0.6 * s)                                            # whiskers
            (x, y), (dx, dy) = frame(0)
            k.put(fix(pen(k, smooth([h, (h[0] - dx * 0.02 * L - dy * 0.03 * L * s, h[1] - dy * 0.02 * L + dx * 0.03 * L * s), (h[0] - dx * 0.012 * L - dy * 0.065 * L * s, h[1] - dy * 0.012 * L + dx * 0.065 * L * s), (h[0] + dx * 0.03 * L - dy * 0.085 * L * s, h[1] + dy * 0.03 * L + dx * 0.085 * L * s)], False, 8), 0.0028)), mix(base, dk, 0.18))

    def pad(x, y, r, c, a):
        n = 160
        E = []
        for i in range(n + 1):
            t = 0.2 + (TAU - 0.4) * i / n
            E.append((r * (1 + 0.007 * math.sin(9 * t)) * math.cos(t), r * (1 + 0.007 * math.sin(9 * t)) * math.sin(t)))
        G = lambda pts: [(x + p, y + q) for p, q in _rot(pts, a)]
        A = k.poly(G([(0.06 * r, 0)] + E))
        k.put(k.poly([(p + 0.011, q + 0.018) for p, q in G([(0.06 * r, 0)] + E)]), mix(deep, dk, 0.5) if luminance(deep) < 0.35 else mix(deep, dk, 0.35))
        S(A, c, 0.8, 0.34 * r, 0.5, 0.18)
        Z = []
        for i in range(9):
            t = 0.45 + (TAU - 0.9) * i / 8
            Z += pen(k, G([(0.05 * r, 0), (0.55 * r * math.cos(t), 0.55 * r * math.sin(t))]), 0.0022)
            for e in (-0.16, 0.16):
                Z += pen(k, G([(0.55 * r * math.cos(t), 0.55 * r * math.sin(t)), (0.88 * r * math.cos(t + e), 0.88 * r * math.sin(t + e))]), 0.0016)
        k.put(_clip(fix(Z), A, AND), mix(c, WHITE, 0.3))

    def flower(x, y, r):
        for ringr, n, g in ((1.0, 9, 0.0), (0.78, 8, 0.4), (0.52, 6, 0.1)):
            for i in range(n):
                t = TAU * (i + g) / n
                S(k.poly([(x + p, y + q) for p, q in _petal(r * ringr, r * 0.5 * ringr, t, 1.1)]), mix(lotus, WHITE, 0.55 * (1 - ringr)), t + 1.4, 0.16 * r, 0.42)
        S(k.ell(x, y, r * 0.2), "#FFD24A", 0.8, 0.1 * r, 0.5)
        for i in range(8):
            t = TAU * i / 8
            k.put(k.ell(x + 0.27 * r * math.cos(t), y + 0.27 * r * math.sin(t), 0.035 * r), "#FFE48A")
    for P, L in fish:
        koi(P, L)
    big = sorted(leaves, key=lambda q: -q[2])
    for x, y, r in leaves:
        pad(x, y, r, ch(pads), v(0, TAU))
    for x, y, r in big[:max(2, round(X * Y * 3))]:
        flower(x + 0.2 * r, y - 0.1 * r, r * v(0.62, 0.75))
    seal(doc, W, H)
    title = "Koi Fish Swimming Between Lily Pads And Lotus Flowers, Pond Seen From Above, Japanese Style Illustration"
    return doc, _out("koi_pond", "Koi Pond With Lotus", title, ["Koi Fish Pond", "Lily Pads And Lotus", "Japanese Style Nature"], "Koi with bright patches glide between lily pads and lotus flowers, seen from above.",
                     ["koi", "fish", "pond", "lotus", "lily pad", "japanese", "water", "carp", "nature", "top view", "zen", "garden", "swimming", "asian art"], [inks[0], inks[2], pads[0], white], deep)


STYLES = {"toile_tales": "Engraved toile scenes with odd visitors", "koi_pond": "Koi pond from above"}
GENERATORS = {"toile_tales": toile_tales, "koi_pond": koi_pond}
