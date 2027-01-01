"""After the poster and still life references (own designs, general techniques):
  shaded_still  - flowers, fruit and vases as flat cut shapes with soft dark edges on black
  rainbow_hair  - a dark profile with a cloud of striped, coloured locks
  stripe_faces  - a face built only from flowing stripes
  poured_words  - words poured into a heart, flame, vase or mushroom like on old concert posters"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge
from .geoart21 import _start
from .geoart5 import _letter, _off
from .overprint import SC
from .retro3d import seal


def _move(P, dx, dy):
    return [[(int(x + dx), int(y + dy)) for x, y in r] for r in P]


def _soft(k, P, col, dark, ang=0.8, size=0.05, to=0.85, n=None, light=0.0):
    """A flat piece that fades to dark along one side. ang: where the light comes from, size: how far the dark reaches in."""
    if not P:
        return
    k.put(P, col)
    n = n or max(12, min(44, int(size * 300)))
    if light:
        for q in range(6):
            D = size * 0.9 * (1 - q / 6) * k.U * SC
            S = _clip(P, _move(P, math.cos(ang) * D, math.sin(ang) * D), SUB)
            if S:
                k.put(S, mix(col, WHITE, light * (q + 1) / 6))
    for q in range(n):
        t = (q + 1) / n
        D = size * (1 - q / n) * k.U * SC
        S = _clip(P, _move(P, -math.cos(ang) * D, -math.sin(ang) * D), SUB)
        if S:
            k.put(S, mix(col, dark, to * t ** 1.5))


# ---------------------------------------------------------------- still life
#        ground, disc behind, leaves, whites, bright colours, cloth
STILL = [("#0B0709", "#191216", "#128A4A", "#FFFFFF", ["#FF5A3C", "#FFC21A", "#FF4FA3", "#FF8A1E"], "#1450B8"), ("#101A3C", "#1C2A5C", "#1FA37A", "#FFF3DC", ["#FF6B4A", "#FFD23F", "#F77FBE", "#7FD6F2"], "#C22F5E"),
         ("#26102E", "#3A1B46", "#3FA66B", "#FFE9D6", ["#FF7A3D", "#FFC93C", "#F2478A", "#5BC8E8"], "#5A35C8"), ("#F6E7CE", "#F0C27A", "#1D7A52", "#FFFFFF", ["#E8432E", "#F5A81C", "#E0568F", "#2F7FC4"], "#1E3F8A"), ("#07302F", "#0E4644", "#5FBF5A", "#FFF6E2", ["#FF6A4D", "#FFCB2E", "#FF8FB8", "#F2902E"], "#D6344B")]


def _petal(L, w, a, tip=0.75, n=26):
    """A pointed petal from the origin, L long, w wide, towards angle a."""
    A = [(L * t, w * math.sin(math.pi * t ** tip) ** 0.85 / 2) for t in (i / n for i in range(n + 1))]
    return _rot(A + [(x, -y) for x, y in A[-2:0:-1]], a)


def _blooms(k, rng, S, pick, leaf, white, dk):
    """Shaded flowers: each takes its centre, size and turn. S(region, colour, light from, reach, depth, light=) fills one part.
    Returns the flowers and a leaf (from a point, length, width, angle)."""
    at = lambda x, y, pts: [(x + a, y + b) for a, b in pts]

    def tulip(x, y, r, a):
        c = pick()
        R = lambda pts: k.poly(at(x, y, _rot(pts, a)))
        back = mix(c, dk, 0.25)
        for s in (-1, 1):
            S(R(smooth([(0, 0.25 * r), (s * 0.62 * r, -0.1 * r), (s * 0.7 * r, -1.0 * r), (s * 0.15 * r, -0.62 * r)], True, 12)), back, a - 1.57, 0.4 * r)
        S(R(smooth([(0, 0.4 * r), (-0.42 * r, 0.05 * r), (-0.3 * r, -0.6 * r), (0, -1.08 * r), (0.3 * r, -0.6 * r), (0.42 * r, 0.05 * r)], True, 12)), c, a + 2.6, 0.45 * r, light=0.2)
        for s in (-1, 1):
            S(R([(0, 0.42 * r)] + smooth([(0, 0.42 * r), (s * 0.55 * r, 0.3 * r), (s * 0.78 * r, -0.2 * r), (s * 0.66 * r, -0.78 * r)], False, 12) + smooth([(s * 0.66 * r, -0.78 * r), (s * 0.28 * r, -0.2 * r), (0, 0.42 * r)], False, 12)), c, a + (0 if s < 0 else math.pi), 0.3 * r)

    def lotus(x, y, r, a):
        c = pick()
        n = rng.choice([7, 9])
        for row, (L, sp, sh) in enumerate(((1.25, 1.25, 0.18), (1.0, 1.05, 0.0), (0.72, 0.7, -0.05))):
            nn = n - 2 * row
            order = sorted(range(nn), key=lambda q: -abs(q - (nn - 1) / 2))
            for q in order:
                f = (q - (nn - 1) / 2) / ((nn - 1) / 2)
                P = _petal(L * r * (1 - 0.12 * abs(f)), 0.52 * r, a - math.pi / 2 + f * sp)
                S(k.poly(at(x, y + 0.25 * r, P)), mix(c, dk, max(0, sh)) if row < 2 else mix(c, WHITE, 0.12), a - math.pi / 2 + f * sp + (1.7 if f > 0 else -1.7 if f < 0 else math.pi), 0.24 * r)
        S(k.poly(at(x, y, _rot(smooth([(-0.34 * r, 0.12 * r), (0, 0.02 * r), (0.34 * r, 0.12 * r), (0.16 * r, 0.46 * r), (-0.16 * r, 0.46 * r)], True, 10), a))), leaf, -1.5, 0.16 * r)

    def daisy(x, y, r, a):
        c, d = pick(), None
        d = pick(c)
        n = rng.choice([8, 9, 11])
        for q in range(n):
            b = TAU * q / n + a
            S(k.poly(at(x, y, _petal(r * 1.05, 0.62 * r, b, 1.25))), c, b + 1.5, 0.22 * r)
        S(k.ell(x, y, 0.36 * r), d, 0.8, 0.26 * r)
        for q in range(7):
            b = TAU * q / 7 + a
            k.put(k.ell(x + 0.2 * r * math.cos(b), y + 0.2 * r * math.sin(b), 0.035 * r), dk)

    def poppy(x, y, r, a):
        c = pick()
        for q, b in enumerate((0.4, 2.2, 3.9, 5.3)):
            S(k.poly(at(x, y, smooth([(0, 0)] + [(r * (0.94 + 0.06 * math.cos(3 * t)) * math.cos(a + b + t), r * (0.94 + 0.06 * math.cos(3 * t)) * math.sin(a + b + t)) for t in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)], True, 10))), c if q % 2 else mix(c, WHITE, 0.1), a + b + 1.4, 0.4 * r)
        S(k.ell(x, y, 0.3 * r), leaf, 0.8, 0.18 * r)
        for q in range(12):
            b = TAU * q / 12
            k.put(pen(k, [(x + 0.32 * r * math.cos(b), y + 0.32 * r * math.sin(b)), (x + 0.46 * r * math.cos(b), y + 0.46 * r * math.sin(b))], 0.03 * r), dk)
            k.put(k.ell(x + 0.48 * r * math.cos(b), y + 0.48 * r * math.sin(b), 0.045 * r), white)

    def spike(x, y, r, a):                                                    # rows of small buds, narrowing upwards
        c = pick()
        L = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
        S(k.poly([L(0, -1.35 * r), L(0.5 * r, 0.3 * r), L(-0.5 * r, 0.3 * r)]), mix(c, dk, 0.3), 0.8, 0.1 * r)
        for row in range(6):
            w, v = 0.55 * r * (0.25 + 0.75 * row / 5), -1.3 * r + 0.32 * r * row
            for q in range(1 + (row + 1) // 2):
                nn = 1 + (row + 1) // 2
                u = 0 if nn == 1 else (q / (nn - 1) - 0.5) * 2 * w
                p = L(u, v)
                S(k.poly(at(*p, _rot(smooth([(0, -0.3 * r), (0.21 * r, 0.05 * r), (0, 0.24 * r), (-0.21 * r, 0.05 * r)], True, 10), a + u / r * 0.5))), mix(c, WHITE, 0.06 * (5 - row)), 0.8, 0.2 * r)

    FL = [tulip, lotus, daisy, poppy, spike]

    def leaf_(x, y, L, w, a, c=None):
        c = c or leaf
        A = smooth([(0, 0), (L * 0.35, -w * 0.62), (L, -w * 0.1)], False, 14)
        B = smooth([(0, 0), (L * 0.4, w * 0.35), (L, -w * 0.1)], False, 14)
        mid = smooth([(0, 0), (L * 0.4, -w * 0.12), (L, -w * 0.1)], False, 14)
        S(k.poly(at(x, y, _rot(A + mid[::-1], a))), c, a + 1.57, w * 0.5)
        S(k.poly(at(x, y, _rot(B + mid[::-1], a))), mix(c, WHITE, 0.14), a - 1.57 + math.pi, w * 0.4)
    return FL, leaf_


def shaded_still(rng, W, H, pal=None):
    bg, ring, leaf, white, br, cloth = _colors(rng, STILL)
    doc, k, X, Y, m = _start(W, H, bg)
    dk = bg if luminance(bg) < 0.4 else mix(cloth, "#120A1E", 0.6)
    S = (lambda P, c, a=0.8, s=0.05, to=0.88, light=0.0: _soft(k, P, c, dk, a, s, to, None, light))
    at = lambda x, y, pts: [(x + a, y + b) for a, b in pts]
    table = Y * 0.8
    k.put(k.ell(X / 2, Y * 0.47, min(X, Y) * 0.46 if X < 1.7 else 0.47), ring)
    # the cloth: a table edge, and folds that fall over the front
    edge = table + 0.125
    S(k.poly([(-0.1, table), (X + 0.1, table), (X + 0.1, Y + 0.1), (-0.1, Y + 0.1)]), cloth, 1.57, 0.05, 0.4)
    n = max(5, round(X / 0.13))
    for q in range(n + 1):
        x0, x1 = X * (q - 0.5) / n, X * (q + 0.62) / n
        F = [(x0, edge), (x1, edge)] + smooth([(x1, edge), (x1 + 0.012, Y - 0.05), (x1 + 0.03, Y + 0.1)], False, 10) + smooth([(x0 + 0.0, Y + 0.1), (x0 - 0.01, Y - 0.05), (x0, edge)], False, 10)
        S(k.poly(F), mix(cloth, dk, 0.12), math.pi, X / n * 0.75, 0.62)
    k.put(k.poly([(-0.1, edge - 0.004), (X + 0.1, edge - 0.004), (X + 0.1, edge + 0.004), (-0.1, edge + 0.004)]), mix(cloth, WHITE, 0.25))
    pick = lambda *no: rng.choice([c for c in br if c not in no])

    FL, leaf_ = _blooms(k, rng, S, pick, leaf, white, dk)

    def stem(p, q, bend, front, w=0.012, leaves=2):
        o, p = p, (p[0] + (p[0] - p[2]) * 0.35, p[1] - 0.05)                  # up through the opening first, then outwards
        up = min(0.09, (p[1] - q[1]) * 0.3)
        P = smooth([o[:2], p, (p[0] + (q[0] - p[0]) * 0.16, p[1] - up), ((p[0] + q[0]) / 2 + (q[0] - p[0]) * 0.12 + bend, (p[1] + q[1]) / 2 - up * 0.3), q], False, 16)
        S(_clip(pen(k, P, w), front, SUB) if front else pen(k, P, w), leaf, 0, w * 0.8)            # the lower end stands behind the front of the vase
        for j in range(leaves):
            i = int(len(P) * (0.35 + 0.28 * j + rng.uniform(-0.05, 0.05)))
            i = min(len(P) - 2, i)
            a = math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0])
            s = 1 if (j % 2) == (bend > 0) else -1
            leaf_(*P[i], rng.uniform(0.1, 0.15), rng.uniform(0.045, 0.065), a + s * rng.uniform(0.55, 0.9))

    # ------------------------------------------------ vases: outline by half widths, then cut into halves that slip
    PROF = {"round": [(0.26, 1.0), (0.2, 0.86), (0.24, 0.76), (0.5, 0.44), (0.42, 0.12), (0.26, 0.0)], "tall": [(0.34, 1.0), (0.2, 0.82), (0.24, 0.6), (0.38, 0.32), (0.3, 0.08), (0.24, 0)],
            "jug": [(0.32, 1.0), (0.24, 0.8), (0.46, 0.5), (0.5, 0.2), (0.4, 0.0)], "bowl": [(0.56, 1.0), (0.52, 0.66), (0.36, 0.26), (0.2, 0.0)]}

    fronts = {}

    def vase(x, w, h, kind, c, slip=True):
        R = smooth(PROF[kind], False, 12)
        V = [(x + a * w, table + 0.03 - b * h) for a, b in R] + [(x - a * w, table + 0.03 - b * h) for a, b in reversed(R)]
        k.put(k.ell(x + 0.03 * w, table + 0.032, PROF[kind][-1][0] * w * 1.25, 0.1 * w), mix(cloth, dk, 0.55))
        P = _merge(k.poly(V) + k.ell(x, table + 0.03, PROF[kind][-1][0] * w, 0.045 * w))
        if kind == "jug":
            s = rng.choice([1, -1])
            hd = smooth([(x + s * 0.24 * w, table - 0.8 * h), (x + s * 0.78 * w, table - 0.76 * h), (x + s * 0.72 * w, table - 0.4 * h), (x + s * 0.44 * w, table - 0.3 * h)], False, 14)
            S(pen(k, hd, 0.11 * w), mix(c, dk, 0.1), 0.8, 0.05)
        how = rng.choice(["halves", "bands", "zig", "plain"]) if slip else "plain"
        big = lambda x0, y0, x1, y1: k.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        if how == "halves":                                                   # one side in shade
            c2 = mix(c, dk, 0.0) if c == white else pick(c)
            S(P, c, math.pi, 0.3 * w)
            S(_clip(P, big(x, -1, x + 2, 3), AND), c2, 0.0, 0.45 * w, 0.75)
        elif how == "bands":
            c2 = pick(c)
            S(P, c, math.pi, 0.42 * w)
            for q in range(3):
                y0 = table - h * (0.62 - 0.2 * q)
                S(_clip(P, k.poly([(x - 1, y0), (x + 1, y0), (x + 1, y0 + 0.09 * h), (x - 1, y0 + 0.09 * h)]), AND), c2, math.pi, 0.42 * w)
        elif how == "zig":
            c2 = pick(c)
            S(P, c, math.pi, 0.42 * w)
            y0 = table - 0.42 * h
            Z = [(x - w + 2 * w * q / 16, y0 + (0.05 * h if q % 2 else -0.05 * h)) for q in range(17)]
            S(_clip(P, k.poly(Z + [(a, b + 0.15 * h) for a, b in reversed(Z)]), AND), c2, math.pi, 0.42 * w)
        else:
            S(P, c, math.pi, 0.42 * w)
        a = PROF[kind][0][0]
        rim = k.ell(x, table + 0.03 - h, a * w, a * w * 0.18)
        k.put(rim, mix(c, dk, 0.6))
        k.put(_clip(rim, k.ell(x, table + 0.03 - h + 0.006, a * w, a * w * 0.18), SUB), mix(c, WHITE, 0.25))       # light on the far side of the rim
        fronts[x] = _clip(P, rim, SUB)

    # ------------------------------------------------ things on the table
    warm = [c for c in br if int(c[1:3], 16) > 190]
    behind = [None]                                                           # colour of the vase next to it: the fruit takes another one
    fruit = lambda: rng.choice([c for c in warm if c != behind[0]] or warm)

    def shadow(x, y, w):
        k.put(k.ell(x + 0.02, y, w, w * 0.2), mix(cloth, dk, 0.55))

    def pear(x, y, r):
        c = fruit()
        shadow(x, y + 0.92 * r, r)
        t = rng.uniform(-0.5, 0.5)
        P = lambda pts: k.poly(at(x, y, _rot(pts, t)))
        S(P(smooth([(0, -1.25 * r), (0.36 * r, -0.95 * r), (0.45 * r, -0.4 * r), (0.85 * r, 0.25 * r), (0.5 * r, 0.9 * r), (-0.5 * r, 0.9 * r), (-0.85 * r, 0.25 * r), (-0.45 * r, -0.4 * r), (-0.36 * r, -0.95 * r)], True, 10)), c, 0.6, 0.75 * r)
        s = _rot([(0, -1.2 * r), (0.1 * r, -1.65 * r)], t)
        k.put(pen(k, at(x, y, s), 0.1 * r), dk if luminance(bg) > 0.4 else mix(leaf, dk, 0.4))
        leaf_(x + s[1][0], y + s[1][1] + 0.12 * r, 0.7 * r, 0.4 * r, t - 0.3)

    def orange(x, y, r):                                                      # one whole, one cut open in front of it
        c = fruit()
        shadow(x, y + 0.9 * r, 1.1 * r)
        S(k.ell(x, y, r), c, 0.7, 0.8 * r)
        u, v, q_ = x + 0.95 * r, y + 0.2 * r, 0.82 * r
        S(k.ell(u, v, q_), c, 0.7, 0.2 * r)
        k.put(k.ell(u, v, q_ * 0.9), mix(c, WHITE, 0.75))
        for q in range(8):
            a = TAU * q / 8 + 0.2
            S(k.poly(at(u + 0.05 * r * math.cos(a), v + 0.05 * r * math.sin(a), [(0, 0)] + [(0.76 * q_ * math.cos(a + d), 0.76 * q_ * math.sin(a + d)) for d in (-0.33 + 0.066 * i for i in range(11))])), mix(c, WHITE, 0.12), a + 1.57, 0.18 * r)

    def melon(x, y, r):
        c = fruit()
        t = rng.choice([1, -1]) * rng.uniform(0.1, 0.28)
        shadow(x, y + 0.72 * r, 0.9 * r)
        arc = lambda q: [(q * math.cos(a), q * 0.92 * math.sin(a) - 0.45 * r) for a in (math.pi * i / 50 for i in range(51))]
        S(k.poly(at(x, y, _rot(arc(1.3 * r), t))), leaf, -1.2, 0.3 * r)
        k.put(k.poly(at(x, y, _rot(arc(1.14 * r), t))), white)
        S(k.poly(at(x, y, _rot(arc(1.04 * r), t))), c, 1.2 + (1 if t > 0 else 0.6), 0.6 * r)
        for q in range(9):
            a, d = math.pi * (0.12 + 0.76 * q / 8), (0.8 if q % 2 else 0.55) * r
            p = _rot([(d * math.cos(a), d * 0.92 * math.sin(a) - 0.42 * r)], t)[0]
            k.put(k.poly(at(x + p[0], y + p[1], _rot(smooth([(0, -0.1 * r), (0.055 * r, 0.03 * r), (0, 0.08 * r), (-0.055 * r, 0.03 * r)], True, 8), t + math.pi + 0.5 * math.cos(a)))), dk)

    def cherries(x, y, r):
        c = fruit()
        shadow(x, y + 0.6 * r, 1.0 * r)
        top = (x + 0.15 * r, y - 1.7 * r)
        for s in (-1, 1):
            k.put(pen(k, smooth([(x + s * 0.55 * r, y), (x + s * 0.4 * r, y - 1.0 * r), top], False, 14), 0.075 * r), leaf)
        leaf_(*top, 0.95 * r, 0.45 * r, 0.25)
        for s in (-1, 1):
            S(k.ell(x + s * 0.55 * r, y + 0.1 * r, 0.52 * r), c, 0.7, 0.45 * r)
            k.put(k.ell(x + s * 0.55 * r - 0.17 * r, y - 0.1 * r, 0.09 * r), mix(c, WHITE, 0.7))

    def bananas(x, y, r):
        c = "#FFC21A" if "#FFC21A" in br else br[1]
        shadow(x, y + 0.86 * r, 1.1 * r)
        s = rng.choice([1, -1])
        for q in range(3):
            g = 0.24 * q
            A = [(1.5 * r * math.cos(a), (1.0 + g * 0.6) * r * math.sin(a) - 0.35 * r) for a in (0.12 + (math.pi - 0.3) * i / 30 for i in range(31))]
            B = [(1.36 * r * math.cos(a), (0.45 + g * 0.6) * r * math.sin(a) - 0.35 * r) for a in (0.12 + (math.pi - 0.3) * i / 30 for i in range(31))]
            S(k.poly([(x + s * a, y + b) for a, b in A + B[::-1]]), mix(c, WHITE, 0.08 * q), 1.4, 0.32 * r, 0.75)
        k.put(k.ell(x + s * 1.44 * r, y - 0.22 * r, 0.1 * r, 0.16 * r), dk)

    def grapes(x, y, r):
        c = pick()
        shadow(x, y + 0.8 * r, 1.1 * r)
        for row, n_ in enumerate((2, 3, 4, 3)):
            for q in range(n_):
                S(k.ell(x + (q - (n_ - 1) / 2) * 0.5 * r + 0.12 * r * (row - 1.5), y - 0.75 * r + 0.42 * r * row, 0.29 * r), mix(c, WHITE, 0.08 * (row % 2)), 0.7, 0.3 * r)
        leaf_(x - 0.3 * r, y - 1.0 * r, 0.9 * r, 0.5 * r, -0.4)

    def fish(x, y, r):
        c, c2 = pick(), pick()
        k.put(k.ell(x, y + 0.45 * r, 1.75 * r, 0.42 * r), mix(cloth, dk, 0.55))
        S(k.ell(x, y + 0.34 * r, 1.7 * r, 0.42 * r), white, 0.6, 0.12 * r)
        k.put(k.ell(x, y + 0.3 * r, 1.35 * r, 0.3 * r), mix(white, dk, 0.16))
        s = rng.choice([1, -1])
        F = lambda pts: k.poly([(x + s * a * r, y + b * r) for a, b in pts])
        S(F(smooth([(1.0, -0.05), (1.6, -0.6), (1.45, 0.0), (1.6, 0.42)], True, 10)), c2, 0, 0.2 * r)
        B = F(smooth([(-1.35, 0.08), (-0.8, -0.42), (0.1, -0.5), (1.15, -0.02), (0.1, 0.42), (-0.8, 0.4)], True, 12))
        S(B, c, -1.57 + math.pi, 0.5 * r)
        for q in range(4):
            u = -0.35 + 0.33 * q
            S(_clip(B, F(smooth([(u, -0.7), (u + 0.24, 0), (u, 0.7)], False, 12) + smooth([(u + 0.13, 0.7), (u + 0.37, 0), (u + 0.13, -0.7)], False, 12)), AND), c2, 1.2, 0.3 * r)
        k.put(k.ell(x - s * 0.92 * r, y - 0.08 * r, 0.12 * r), white)
        k.put(k.ell(x - s * 0.92 * r, y - 0.08 * r, 0.065 * r), dk)

    # ------------------------------------------------ the table is set
    nv = 1 if X < 0.8 else 2 if X < 1.2 else 3 if X < 1.9 else 4
    slots = [X * (q + 0.5) / nv + rng.uniform(-0.03, 0.03) for q in range(nv)]
    cols = br[:] + [white, white]
    rng.shuffle(cols)
    kinds = rng.sample(list(PROF), 4) if nv > 1 else [rng.choice(["round", "tall", "jug"])]
    hs = [Y * rng.uniform(0.27, 0.36) if kinds[q] != "bowl" else Y * 0.16 for q in range(nv)]
    bouquet = []
    for q, x in enumerate(slots):
        w = min(0.27, X / nv * 0.62) if kinds[q] != "bowl" else min(0.34, X / nv * 0.7)
        nf = 7 if nv < 3 else 6
        room = min(X / nv * (0.44 if nv > 1 else 0.4), 0.27)
        top = table + 0.03 - hs[q]
        mouth = PROF[kinds[q]][0][0] * w
        flat = kinds[q] == "bowl"
        for j in range(nf):
            f = (j - (nf - 1) / 2) / ((nf - 1) / 2)
            r = min(0.082, room * 0.36) * rng.uniform(0.85, 1.15)
            fx = x + f * room * (1.0 if j % 2 == 0 else 0.62)
            fy = top - (top - 0.09) * ((0.45 + 0.52 * (1 - abs(f))) if j % 2 == 0 else (0.98 if abs(f) < 0.3 else 0.5)) * (0.72 if flat else 1.0) * rng.uniform(0.92, 1.0)
            fy = max(0.11, fy)
            bouquet.append((x, (x + f * mouth * 0.5, top + 0.05, x), (min(X - 0.09, max(0.09, fx)), fy), f, r))
        bouquet.append((None, x, w, hs[q], kinds[q], cols[q % len(cols)]))
    heads = [[*b[2], b[4]] for b in bouquet if b[0] is not None]              # the flowers make room for each other
    low = {j: b[1][1] - 0.05 - b[4] * 1.3 for j, b in enumerate(b for b in bouquet if b[0] is not None)}
    for _ in range(60):
        for i_, a in enumerate(heads):
            for c_ in heads[:i_]:
                dx, dy = a[0] - c_[0], a[1] - c_[1]
                d, want = math.hypot(dx, dy) or 1e-6, 1.02 * (a[2] + c_[2])
                if d < want:
                    g = (want - d) / d * 0.25
                    a[0], a[1], c_[0], c_[1] = a[0] + dx * g, a[1] + dy * g, c_[0] - dx * g, c_[1] - dy * g
        for j, a in enumerate(heads):
            a[0], a[1] = min(X - a[2] * 1.1, max(a[2] * 1.1, a[0])), max(a[2] * 1.7, min(low[j], a[1]))
    it = iter(heads)
    bouquet = [(b[0], b[1], tuple(next(it)[:2]), b[3], b[4]) if b[0] is not None else b for b in bouquet]
    for b in bouquet:
        if b[0] is None:
            vase(*b[1:])
    for b in bouquet:
        if b[0] is not None:
            m_, p, t, f, r = b
            stem(p, t, f * 0.05 + rng.uniform(-0.015, 0.015), fronts.get(m_))
    deck = []
    order = [b for b in bouquet if b[0] is not None]
    rng.shuffle(order)
    for _m, p, t, f, r in order:
        if not deck:
            deck = rng.sample(FL, len(FL))
        deck.pop()(t[0], t[1], r, f * 0.5)
    things = [pear, orange, melon, cherries, bananas, grapes, fish]
    rng.shuffle(things)
    nt = max(2, round(X / 0.36))
    for q in range(nt):
        x = X * (q + 0.5) / nt + rng.uniform(-0.03, 0.03)
        r = min(0.082, X / nt * 0.27) * rng.uniform(0.92, 1.08)
        f = things[q % len(things)]
        r *= 0.86 if f in (bananas, fish) else 1.12 if f in (cherries, grapes) else 1
        behind[0] = min((abs(b[1] - x), b[5]) for b in bouquet if b[0] is None)[1]
        foot = {pear: 0.95, orange: 1.02, melon: 0.78, cherries: 0.64, bananas: 0.94, grapes: 0.82, fish: 0.78}[f]
        f(min(X - 1.75 * r, max(1.5 * r, x)), table + (0.074 if q % 2 else 0.1) - foot * r, r)                       # it stands on the table, not over the edge
    seal(doc, W, H)
    title = "Bold Still Life With Flowers, Fruit And Vases, Flat Cut Shapes With Soft Dark Shading, Modern Poster Illustration"
    return doc, _out("shaded_still", "Shaded Flower And Fruit Still Life", title, ["Bold Flower Still Life", "Fruit And Vase Illustration", "Modern Floral Poster"], "Flowers in vases and fruit on a cloth, made of flat bright shapes that fade into the dark.",
                     ["still life", "flowers", "fruit", "vase", "floral", "bouquet", "food", "poster", "shading", "bold", "kitchen art", "table", "botanical"], br[:3] + [leaf], bg)


# ---------------------------------------------------------------- a profile with coloured hair
#        page, head, cloud, colours, thin line
HAIR = [("#F6EBDD", "#17131C", ["#FF5A4E", "#FFB52E", "#1FA99B", "#2F6BD8", "#F58FB8", "#FFF6E6", "#7A3FB8"]), ("#FFD34E", "#1D1433", ["#E8385A", "#FF8A3C", "#12968C", "#3C49C8", "#FFE9C8", "#F07AB0", "#6BC8E0"]), ("#BFE4E0", "#1B2140", ["#F2503C", "#F9B233", "#7B2D8E", "#FFFFFF", "#1E8F7E", "#F48FB0", "#2C5FC0"]),
        ("#F7B8C6", "#2A0F2E", ["#C81E5A", "#FF7A3C", "#FFD25A", "#1F8FA0", "#FFF1DE", "#5A35B8", "#3FBF8A"]), ("#EFE6D0", "#3A1E1A", ["#C8432E", "#E89A2E", "#2F6F62", "#F3D9A8", "#8A3B4E", "#5F9FA8", "#D9785A"])]


def rainbow_hair(rng, W, H, pal=None):
    bg, ink, cs = _colors(rng, HAIR)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    way = rng.choice([1, -1])
    form = rng.choice(["cloud", "sweep", "tower"])
    hx, hy, s = X * 0.5 + way * 0.03, Y * (0.56 if form != "tower" else 0.62) , 0.47 if X > 1.25 else 0.4
    if Y > 1.25:                                                              # tall page: the shoulders still stand on the lower edge
        s = 0.42
        hy = Y - 0.96 * s
    P_ = lambda p: (hx + way * p[0] * s, hy + p[1] * s)                       # the face looks to the left
    lw = 0.0034
    glow = rng.choice(["disc", "rays", "plain", "half"])
    tint = mix(bg, WHITE if luminance(bg) < 0.85 else cs[1], 0.42)
    if glow == "disc":
        k.put(k.ell(X / 2, Y / 2, 0.47), tint)
    elif glow == "rays":
        for q in range(20):
            a = TAU * q / 20
            k.put(k.poly([(X / 2, Y / 2), (X / 2 + 3 * math.cos(a), Y / 2 + 3 * math.sin(a)), (X / 2 + 3 * math.cos(a + TAU / 40), Y / 2 + 3 * math.sin(a + TAU / 40))]), tint)
    elif glow == "half":
        k.put(k.poly([(X / 2, -1), (X / 2 - way * 5, -1), (X / 2 - way * 5, Y + 1), (X / 2, Y + 1)]), tint)
    v = lambda a: rng.uniform(-a, a)
    nose, lip, chin = v(0.02), v(0.012), v(0.02)
    A = smooth([(-0.18, -0.62), (-0.37, -0.45), (-0.425, -0.28), (-0.405, -0.16), (-0.425, -0.1), (-0.5 - nose, 0.045), (-0.525 - nose, 0.085), (-0.49 - nose, 0.115)], False, 12)
    B = smooth([(-0.49 - nose, 0.115), (-0.435, 0.128), (-0.425, 0.155), (-0.47 - lip, 0.19), (-0.462 - lip, 0.212), (-0.435, 0.222)], False, 10)
    C = smooth([(-0.435, 0.222), (-0.465 - lip, 0.243), (-0.455 - lip, 0.275), (-0.415, 0.295), (-0.41, 0.325), (-0.435 - chin, 0.37), (-0.41 - chin, 0.425), (-0.33, 0.455), (-0.2, 0.44), (-0.09, 0.43), (-0.06, 0.5), (-0.075, 0.64), (-0.15, 0.78), (-0.42, 0.9), (-0.66, 1.1)], False, 12)
    D = smooth([(0.98, 1.2), (0.72, 0.92), (0.42, 0.78), (0.33, 0.62), (0.34, 0.4), (0.42, 0.14), (0.46, -0.16), (0.36, -0.5), (0.08, -0.68), (-0.18, -0.62)], False, 12)
    head = k.poly([P_(p) for p in A + B[1:] + C[1:] + D])
    jew = rng.choice(cs)

    def lock(path, w, cols, line=True):
        """One lock: bands in each other, all round at the end."""
        path = [P_(p) for p in path]
        k.put(pen(k, path, w * s + 2 * lw), ink)
        n = len(cols)
        for q, c in enumerate(cols):
            f = 1 - q / n
            if q:
                k.put(pen(k, path, w * s * f + 1.4 * lw), ink)
            k.put(pen(k, path, w * s * f), c)

    def curl(x, y, a, L, turn, r, spin=1.35, bend=0.0):
        """From (x, y) towards a, L long, then rolled up with radius r; turn: +1 or -1."""
        pts = [(x, y)]
        n = 26
        for q in range(n):
            b = a + bend * math.sin(math.pi * q / n) + 0.0
            x, y = x + L / n * math.cos(b), y + L / n * math.sin(b)
            pts.append((x, y))
        n = 60
        for q in range(n):
            t = q / n
            rr = r * (1.25 - 0.4 * t)
            a += turn * spin * math.pi / n
            x, y = x + rr * spin * math.pi / n * math.cos(a), y + rr * spin * math.pi / n * math.sin(a)
            pts.append((x, y))
        return pts
    # where hair grows: from the forehead over the crown to the neck
    S_ = smooth([(-0.4, -0.36), (-0.27, -0.55), (-0.02, -0.68), (0.24, -0.6), (0.42, -0.36), (0.46, -0.08), (0.4, 0.2)], False, 20)
    at = lambda t: S_[int(max(0, min(1, t)) * (len(S_) - 1))]
    out = lambda t: math.atan2(at(t)[1] + 0.12, at(t)[0] - 0.02)
    deck = []

    def pick(n):
        got = []
        while len(got) < n:
            if not deck:
                deck.extend(rng.sample(cs, len(cs)))
            c = deck.pop()
            if not got or c != got[-1]:
                got.append(c)
        return got
    k.put(_off(head, lw * k.U * 0, pc.JT_ROUND) if False else head, ink)
    J = []                                                                    # (how far back, path, width)
    if form == "cloud":
        for row, (n, L, w) in enumerate(((11, 0.36, 0.2), (9, 0.2, 0.18), (8, 0.05, 0.15))):
            for q in range(n):
                t = (q + 0.5) / n
                x, y = at(t)
                tn = 1 if t > 0.42 + v(0.08) else -1
                J.append((row + rng.random() * 0.5, curl(x * 0.8, y * 0.8, out(t) + v(0.12), L + 0.2 + v(0.03), tn, w * 0.72, 1.3 + v(0.15), -tn * 0.35), w))
    elif form == "sweep":                                                     # everything blown back
        for row, (n, L, w) in enumerate(((9, 0.62, 0.17), (8, 0.36, 0.16), (7, 0.14, 0.14))):
            for q in range(n):
                t = (q + 0.4) / n
                x, y = at(t)
                a = -0.75 + 1.25 * t + v(0.08)
                J.append((row + (1 - t) * 0.8, curl(x * 0.84, y * 0.84, a, L + 0.16 + v(0.05), -1 if q % 3 else 1, w * 0.74, 1.2 + v(0.2), -0.5), w))
    else:                                                                     # piled up high
        for row, (n, L, w) in enumerate(((7, 0.62, 0.19), (7, 0.4, 0.18), (7, 0.2, 0.16), (7, 0.06, 0.14))):
            for q in range(n):
                t = (q + 0.5) / n
                x, y = at(0.04 + 0.7 * t)
                a = -math.pi / 2 + (t - 0.5) * (1.5 + 0.3 * row) + v(0.08)
                J.append((row + rng.random() * 0.5, curl(x * 0.84, y * 0.84, a, L + 0.14, 1 if t > 0.5 else -1, w * 0.72, 1.3 + v(0.15), 0), w))
        for q in range(4):
            x, y = at(0.72 + 0.09 * q)
            J.append((4 + q * 0.1, curl(x * 0.9, y * 0.95, 1.2 - 0.1 * q, 0.1 + 0.05 * q, -1, 0.1, 1.3), 0.13))
    for _r, path, w in sorted(J, key=lambda q: q[0]):
        lock(path, w, pick(rng.choice([3, 4, 4])))
    # the face stays in front of the roots, then a fringe over it
    F = k.poly([P_(p) for p in A[6:] + B[1:] + C[1:] + [(0.3, 0.8), (0.3, 0.3), (0.1, -0.12), (-0.1, -0.3), (-0.3, -0.42)]])
    k.put(F, ink)
    for q, t in enumerate((0.62, 0.46, 0.3, 0.16, 0.03)):
        x, y = at(t)
        tn = -1
        lock(curl(x * 0.55 + 0.02, y * 0.55 + 0.04, out(t) + 0.5, 0.13, tn, 0.095, 1.25 + v(0.1), 0.2), 0.12, pick(3))
    if rng.random() < 0.75:                                                   # an earring
        ex, ey = 0.12, 0.23
        kind = rng.choice(["ring", "drop", "disc"])
        e = P_((ex, ey))
        if kind == "ring":
            k.put(pen(k, [(e[0] + 0.04 * math.cos(TAU * i / 60), e[1] + 0.04 * math.sin(TAU * i / 60)) for i in range(60)], 0.011, True), jew)
        elif kind == "drop":
            for q, c in enumerate(pick(3)):
                k.put(k.ell(e[0], e[1] - 0.03 + 0.034 * q, 0.011 + 0.004 * q), c)
        else:
            for q, c in enumerate(pick(3)):
                k.put(k.ell(*e, 0.042 - 0.013 * q), c)
    if rng.random() < 0.5:                                 # a collar in the same stripes
        for q, c in enumerate(pick(4)):
            k.put(_clip(pen(k, [P_(p) for p in smooth([(-0.4, 0.66 + 0.055 * q), (-0.04, 0.72 + 0.055 * q), (0.2, 0.7 + 0.055 * q), (0.7, 0.52 + 0.055 * q)], False, 16)], 0.0185), head, AND), c)
    seal(doc, W, H)
    title = "Profile Silhouette With Rainbow Striped Curly Hair, Psychedelic Sixties Poster Style Portrait"
    return doc, _out("rainbow_hair", "Rainbow Hair Profile", title, ["Rainbow Hair Portrait", "Psychedelic Profile Silhouette", "Sixties Poster Portrait"], "A dark face in profile under a cloud of curled locks, each one striped in several colours.",
                     ["portrait", "profile", "silhouette", "hair", "curls", "rainbow", "psychedelic", "1960s", "retro", "poster", "colorful", "imagination", "music"], cs[:4], bg)


# ---------------------------------------------------------------- a face from stripes
#         ground, stripes, second ground
ZEBRA = [("#E0201C", "#F6EFDC", "#2B3FA8"), ("#FF5FA2", "#1B1446", "#FFD94A"), ("#12307A", "#FF9BC4", "#F2452E"), ("#F7B500", "#1A1A1A", "#E8372C"), ("#0E7C66", "#FFE9C7", "#F2643D"), ("#5B2BB5", "#FFD84A", "#FF5C8A"), ("#F2ECDD", "#161616", "#E8402F"), ("#17131C", "#7CF2C8", "#FF4F8B")]


def _marks(f, W, H):
    """Closed outlines (in page units) of where the grid f is above zero."""
    from .trends2 import _contours
    f = f.copy()
    f[0, :] = f[-1, :] = f[:, 0] = f[:, -1] = -1.0
    out = []
    for q in _contours(f, 0.0, W, H):
        if len(q) > 6 and math.dist(q[0], q[-1]) < 1e-6:
            q = q[:-1]
            n = len(q)
            for _ in range(3):                                                # even out the steps of the grid
                q = [((q[i - 1][0] + 2 * q[i][0] + q[(i + 1) % n][0]) / 4, (q[i - 1][1] + 2 * q[i][1] + q[(i + 1) % n][1]) / 4) for i in range(n)]
            out.append(q)
    return out


def stripe_faces(rng, W, H, pal=None):
    import numpy as np
    bg, fg, two = _colors(rng, ZEBRA)
    doc, k, X, Y, m = _start(W, H, bg, fg)
    look = rng.choice(["rays", "rings", "waves"])
    cx, cy = X / 2, Y * 0.44
    pair = X > 1.3 and rng.random() < 0.3
    quiet = mix(bg, WHITE if luminance(bg) < 0.12 else fg if luminance(bg) > 0.75 else "#140A20", 0.15)
    if look == "rays":
        for q in range(28):
            a = TAU * q / 28
            k.put(k.poly([(cx, cy), (cx + 3 * math.cos(a), cy + 3 * math.sin(a)), (cx + 3 * math.cos(a + TAU / 56), cy + 3 * math.sin(a + TAU / 56))]), quiet)
    elif look == "rings":
        for q in range(12, 0, -1):
            k.put(k.ell(cx, cy, 0.4 + 0.085 * q, 0.47 + 0.085 * q), quiet if q % 2 else bg)
    elif look == "waves":
        for q in range(-2, int(Y / 0.09) + 3):
            L = [(x / 40 * X * 1.1 - 0.05 * X, 0.09 * q + 0.03 * math.sin(x / 40 * X * 9 + q * 0.35)) for x in range(41)]
            k.put(pen(k, L, 0.036), quiet)
    n = 330
    gx, gy = np.meshgrid(np.linspace(-1.35, 1.35, n), np.linspace(-1.3, 1.75, int(n * 3.05 / 2.7)))
    g = lambda x0, y0, sx, sy: np.exp(-((gx - x0) / sx) ** 2 - ((gy - y0) / sy) ** 2)
    sg = lambda a: 1 / (1 + np.exp(-a))
    two_ = lambda x0, y0, sx, sy: g(x0, y0, sx, sy) + g(-x0, y0, sx, sy)
    v = lambda a, b: rng.uniform(a, b)

    def face():
        wide, jaw = v(0.72, 0.78), v(0.0, 0.12)
        width = wide * (1 - (0.2 - jaw) * sg((gy - 0.4) * 5) * np.clip(gy, 0, 1.2))
        r2 = np.abs(gx / width) ** 2.25 + np.abs((gy - 0.0) / 0.98) ** 2.25
        inside = r2 < 1
        z = 0.55 * np.sqrt(np.clip(1 - r2, 0, None)) + 0.45 * np.clip(1 - r2, 0, None)
        nose, eye, mouth = v(0.085, 0.12), v(0.29, 0.33), v(0.24, 0.32)
        ny = 0.33
        z = z + 0.27 * np.exp(-(gx / (nose * (1.1 + 0.5 * sg((gy - 0.14) * 9)))) ** 2) * sg((gy + 0.18) * 9) * sg((ny + 0.05 - gy) * 26) * (0.45 + 0.75 * np.clip((gy + 0.2) / 0.5, 0, 1))
        z = z + 0.12 * two_(nose * 1.55, ny - 0.02, 0.075, 0.07)                                                    # the wings of the nose
        z = z + 0.13 * two_(eye, -0.27, 0.26, 0.07) - 0.15 * two_(eye * 0.94, -0.1, 0.2, 0.08) + 0.2 * two_(eye, -0.05, 0.13, 0.085)      # brows, hollows, lids
        z = z + 0.1 * two_(0.42, 0.2, 0.17, 0.15) - 0.07 * two_(0.36, 0.5, 0.12, 0.16)                              # cheeks
        z = z + 0.13 * g(0, 0.515, mouth, 0.05) + 0.15 * g(0, 0.64, mouth * 0.85, 0.055) - 0.2 * g(0, 0.575, mouth * 1.1, 0.02) - 0.07 * g(0, 0.76, 0.2, 0.045)
        z = z + 0.1 * g(0, 0.86, 0.2, 0.11) + 0.05 * g(0, -0.55, 0.45, 0.25)
        return z, inside, eye, mouth, ny, nose
    z, inside, eye, mouth, ny, nose = face()
    from . import headnet
    real = headnet.on()                                                       # the relief of the reference head
    if real:
        deep, there, inside = headnet.relief(n)
        z = np.clip(deep + 0.25, 0, None) * 1.62
        eye, mouth, ny, nose = 0.235, 0.20, 0.345, 0.055
    lines = rng.choice([13, 15, 17])
    light = v(-0.4, 0.4)
    zy, zx = np.gradient(z, gy[1, 0] - gy[0, 0], gx[0, 1] - gx[0, 0])
    nz = 1 / np.sqrt(1 + zx ** 2 + zy ** 2)
    shade = np.clip((nz * 0.75 + (zx * light * -1 + zy * 0.35) * nz * 0.8), -0.2, 1.1)
    thr = 0.5 - 0.95 * shade
    f = np.sin(TAU * lines * (z * 0.62 + 0.035 * gy)) - np.clip(thr, -0.62, 0.72)
    f = np.where(inside, f, -1.0)
    # neck and shoulders: the same stripes, following a post that widens
    ww = 0.4 + 0.95 * sg((gy - 1.42) * 9) * np.clip((gy - 1.1) / 0.6, 0, 1.0)
    zn = np.sqrt(np.clip(1 - (gx / ww) ** 2, 0, None)) + 0.12 * two_(0.2, 1.3, 0.05, 0.3)
    fn = np.sin(TAU * (6.5 * zn + 1.6 * gy)) - 0.12 - 0.3 * np.clip(np.abs(gx) / ww, 0, 1)
    under = np.exp(-np.clip(gy - 0.86 + 0.35 * gx ** 2, 0, None) / 0.12)                                          # the chin throws a shadow
    fn = np.where((np.abs(gx) < ww * 0.985) & (gy > 0.6), fn - 1.6 * under, -1.0)
    ear = np.zeros_like(gx) - 1.0
    for s in (-1, 1):
        q = ((gx - s * 0.77) / 0.105) ** 2 + ((gy - 0.02 - 0.0) / 0.23) ** 2
        ear = np.maximum(ear, np.where((q < 1) & ~inside, np.sin(TAU * 2.1 * np.sqrt(np.clip(q, 0, 1)) + 2.0) - 0.05, -1.0))
    if real:                                                                  # its ears belong to it
        ear = np.zeros_like(gx) - 1.0
    F = np.where(inside, f, np.maximum(fn, ear))
    s = min(0.44 * X, Y / 2.72)
    ox, oy = cx, Y - 1.62 * s
    heads = [ox] if not pair else [X * 0.27, X * 0.73]
    Wg, Hg = 2.7, 3.05
    M = _marks(F, Wg, Hg)
    body = _marks(np.where(inside | (np.abs(gx) < ww) & (gy > 0.6) | (ear > -1), 1.0, -1.0), Wg, Hg)
    for j, hx in enumerate(heads):
        a, b = (bg, fg) if j == 0 else (fg, bg)
        w = 1 if j == 0 else -1
        T = lambda q: [(hx + w * (x - Wg / 2) * s, oy + (y - 1.3) * s) for x, y in q]
        B = _off(k.poly(*[T(q) for q in body]), 0.004 * k.U, pc.JT_ROUND)
        k.put(_off(B, 0.022 * k.U, pc.JT_ROUND), a if j == 0 else fg)
        k.put(B, a)
        S = [q for q in pc.SimplifyPolygons(k.poly(*[T(q) for q in M]), pc.PFT_EVENODD) if abs(pc.Area(q)) > (0.0075 * k.U * SC) ** 2]
        k.put(S, b)
        # closed eyes, nostrils and the line of the mouth hold the face together
        P = lambda x, y: (hx + w * x * s, oy + y * s)
        for e in (-1, 1):
            lid = smooth([P(e * (eye - 0.15), -0.03), P(e * eye, 0.025), P(e * (eye + 0.16), -0.045)] if not real else [P(e * (eye - 0.105), 0.035), P(e * eye, 0.075), P(e * (eye + 0.115), 0.030)], False, 14)
            k.put(pen(k, lid, 0.05 * s), a)
            k.put(pen(k, lid, 0.026 * s), b)
            for q in range(4):
                u = lid[int((0.35 + 0.2 * q) * (len(lid) - 1))]
                k.put(pen(k, [u, (u[0] + w * e * (0.012 + 0.014 * q) * s, u[1] + (0.06 - 0.006 * q) * s)], 0.016 * s), b)
            k.put(k.ell(*P(e * nose * 0.95, ny + 0.055), 0.04 * s, 0.022 * s), a)
        lip = smooth([P(-mouth * 1.02, 0.565), P(-mouth * 0.4, 0.572), P(0, 0.585), P(mouth * 0.4, 0.572), P(mouth * 1.02, 0.565)], False, 12)
        k.put(pen(k, lip, 0.034 * s), a)
    seal(doc, W, H)
    title = "Calm Human Face Drawn Only With Flowing Stripes, Two Color Op Art Portrait, Psychedelic Sixties Poster Look"
    return doc, _out("stripe_faces", "Striped Op Art Face", title, ["Striped Face Op Art", "Psychedelic Portrait Poster", "Zebra Line Face"], "Curved stripes follow the forehead, nose, lips and neck, so a face appears without any outline.",
                     ["face", "portrait", "op art", "stripes", "psychedelic", "zebra", "1960s", "poster", "optical illusion", "lines", "meditation", "mind", "two color"], [bg, fg, two], bg)


# ---------------------------------------------------------------- words poured into a shape
#         ground, letters, thin edge, rings
POUR = [("#1E8A3C", "#F23D2E", "#FFD9A8", "#167032"), ("#F2452E", "#FFD23F", "#7A1450", "#D9331F"), ("#3A1A78", "#FF8A2B", "#FFE9B0", "#4C2796"), ("#FF6FA8", "#1F3FB8", "#FFF3D6", "#F2558F"), ("#0F6E74", "#FFB52E", "#F2452E", "#0A595F"),
        ("#F7B21E", "#C2185B", "#FFF3D0", "#EFA00C"), ("#C81E4E", "#8FE0E8", "#FFF1D0", "#AE1641"), ("#1B1440", "#FF5C9A", "#FFD84A", "#2A2058")]
POEMS = {"any": [["PEACE", "LOVE", "MUSIC"], ["FEEL", "THE SUN", "ALL DAY"], ["GOOD", "PEOPLE", "GOOD", "MOOD"], ["COSMIC", "GARDEN", "DANCE"], ["SING", "DANCE", "SHINE", "REPEAT"], ["LET THE", "MUSIC", "FLOW"], ["MAKE", "SOME", "NOISE"], ["SLOW", "DOWN", "AND GLOW"], ["MOON", "LIGHT", "SESSION"], ["SUMMER", "OF SOUND", "PARTY"]],
         "heart": [["ALWAYS", "DREAM", "BIG"], ["FOLLOW", "YOUR", "JOY"], ["SPREAD", "GOOD", "FUN"], ["TOGETHER", "WE GROW", "UP"], ["SUNSHINE", "FOR", "ALL"], ["LISTEN", "TO THE", "SEA"], ["DANCING", "UNDER", "THE", "SUN"]],
         "mushroom": [["MAGICAL", "GARDEN", "CLUB"], ["LET YOUR", "WONDER", "GROW"], ["FOREST", "WANDER", "DAYS"], ["DREAMING", "OUT LOUD", "TODAY"]],
         "drop": [["GO", "WITH", "THE FLOW"], ["LET", "GOOD", "THINGS", "HAPPEN"], ["BE", "KIND", "ALWAYS"], ["THE", "RIVER", "SINGS ON"], ["STAY", "GOLDEN", "SUNSHINE"]]}


def _bent(rings, n=7):
    """More points on long sides, so that a warp bends them."""
    out = []
    for q in rings:
        z = []
        for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
            m = max(1, min(40, int(math.hypot(c - a, d - b) * n)))
            z += [(a + (c - a) * i / m, b + (d - b) * i / m) for i in range(m)]
        out.append(z)
    return out


def poured_words(rng, W, H, pal=None):
    bg, fg, edge, ring = _colors(rng, POUR)
    doc, k, X, Y, m = _start(W, H, bg, edge)
    kind = rng.choice(["heart", "flame", "vase", "mushroom", "drop", "sun"])
    words = rng.choice(POEMS.get(kind, POEMS["any"]))
    n = len(words)
    si = math.sin
    # each form: left and right edge at height v, and how far the top and bottom edge dip at u; everything in a unit box
    ph = rng.uniform(0, TAU)
    ip = lambda pts: (lambda v: next((a[1] + (b[1] - a[1]) * (lambda t: t * t * (3 - 2 * t))((v - a[0]) / (b[0] - a[0])) for a, b in zip(pts, pts[1:]) if v <= b[0]), pts[-1][1]))
    if kind == "heart":
        hw = lambda v: 0.5 * (1 - max(0, (v - 0.16)) ** 1.55 / 0.84 ** 1.55 * 0.78) if v > 0.16 else 0.5 - 0.09 * ((0.16 - v) / 0.16) ** 2
        top, bot = (lambda u: 0.0 + 0.2 * math.exp(-((u - 0.5) / 0.13) ** 2) + 0.14 * abs(2 * u - 1) ** 3.5), (lambda u: -0.07 * abs(2 * u - 1) ** 1.5)
        asp = 1.02
    elif kind == "flame":
        hw = ip([(0, 0.46), (0.3, 0.4), (0.62, 0.5), (0.88, 0.4), (1, 0.27)])
        top, bot = (lambda u: 0.075 * si(u * TAU * 2.5 + ph) + 0.16 * abs(2 * u - 1) ** 1.6 - 0.05), (lambda u: -0.09 * abs(2 * u - 1) ** 2)
        asp = 0.78
    elif kind == "vase":
        hw = ip([(0, 0.4), (0.24, 0.25), (0.62, 0.5), (1, 0.3)])
        top, bot = (lambda u: 0.05 * math.cos((u - 0.5) * math.pi) - 0.03), (lambda u: 0.05 * math.cos((u - 0.5) * math.pi) - 0.03)
        asp = 0.76
    elif kind == "mushroom":
        hw = ip([(0, 0.4), (0.3, 0.5), (0.56, 0.47), (0.7, 0.2), (0.86, 0.19), (1, 0.27)])
        top, bot = (lambda u: 0.26 * abs(2 * u - 1) ** 2.3), (lambda u: -0.04 * abs(2 * u - 1) ** 2)
        asp = 0.98
    elif kind == "drop":
        hw = ip([(0, 0.15), (0.3, 0.3), (0.68, 0.46), (0.88, 0.4), (1, 0.26)])
        top, bot = (lambda u: -0.06 * math.cos((u - 0.5) * math.pi)), (lambda u: 0.07 * math.cos((u - 0.5) * math.pi) - 0.03)
        asp = 0.8
    else:
        hw = lambda v: 0.5 * math.sqrt(max(0.0, 1 - (abs(2 * v - 1) * 0.8) ** 2))
        top, bot = (lambda u: 0.2 * abs(2 * u - 1) ** 2 - 0.0), (lambda u: -0.2 * abs(2 * u - 1) ** 2)
        asp = 1.0
    h = min(0.82, Y * 0.82, X * 0.84 / asp)
    w = h * asp
    x0, y0 = X / 2, Y / 2 - h / 2 - 0.004
    # lines: thicker where the form is narrow for the length of the word
    need = [(1.0 / (0.6 + 0.12 * len(q))) for q in words]
    mid = [0.75 + 0.5 * hw((j + 0.5) / n) / 0.5 for j in range(n)]
    hs = [a * b for a, b in zip(need, mid)]
    cut = [0]
    for q in hs:
        cut.append(cut[-1] + q / sum(hs))
    amp, wv, tilt = 0.026 * rng.uniform(0.8, 1.3), rng.choice([1.0, 1.5, 2.0]), rng.uniform(-0.02, 0.02)
    def seam(j, u):                                                           # the wavy line between two rows
        if j == 0:
            return top(u)
        if j == n:
            return 1 + bot(u)
        c = cut[j]
        return c + top(u) * (1 - c) ** 2 * 0.8 + bot(u) * c ** 2 * 0.8 + amp * si(u * TAU * wv + ph + j * 1.9) + tilt * (u - 0.5) * 3
    def at(j, u, t, g=0.0):
        a, b = seam(j, u), seam(j + 1, u)
        v = a + g + (b - a - 2 * g) * t
        return x0 + (2 * u - 1) * hw(min(1, max(0, v))) * w, y0 + v * h
    face = rng.choice(["bebas", "bebas", "montserrat_bold", "oswald"])
    gap = 0.011
    L = []
    lines = []
    for j, word in enumerate(words):
        parts, x = [], 0.0
        for ch in word:
            if ch == " ":
                x += 230
                continue
            P, lwid = _letter(ch, face)
            wide = max(lwid, 330 if ch != "I" else 200)
            parts.append(([[(a / SC / lwid, b / SC / 1000) for a, b in q] for q in P], x, wide))
            x += wide + 42
        tot = x - 42
        for q, x_, wd in parts:
            j_ = j
            box = _bent([[(a, b) for a, b in z] for z in q], 26)
            rings = [[at(j_, (x_ + min(1, max(0, a)) * wd) / tot, min(1, max(0, b)), gap) for a, b in z] for z in box]
            L.append(pc.SimplifyPolygons(k.poly(*rings), pc.PFT_EVENODD))
        lines.append(k.poly([at(j, u / 60, 0) for u in range(61)] + [at(j, 1, u / 20) for u in range(1, 20)] + [at(j, u / 60, 1) for u in range(60, -1, -1)] + [at(j, 0, 1 - u / 20) for u in range(1, 20)]))
    form = _off(_off(_merge([q for z in lines for q in z]), 0.03 * k.U, pc.JT_ROUND), -0.018 * k.U, pc.JT_ROUND)
    # rings of the form run out to the edge of the page
    deco = rng.choice(["rings", "rings", "rays", "stars"])
    if deco == "rings":
        N = int(max(X, Y) / 0.045) + 2
        for q in range(N, 0, -1):
            k.put(_off(form, (0.03 + 0.043 * q) * k.U, pc.JT_ROUND), ring if q % 2 else bg)
        k.put(_off(form, 0.03 * k.U, pc.JT_ROUND), bg)
    elif deco == "rays":
        for q in range(36):
            a = TAU * q / 36
            P = [(X / 2 + 0.02 * r * 3 * math.cos(a + 0.09 * si(r * 0.45) + s), Y / 2 + 0.06 * r * si(a + 0.09 * si(r * 0.45) + s)) for s, R in ((0, range(0, 40)), (TAU / 72, range(39, -1, -1))) for r in R]
            k.put(k.poly(P), ring)
        k.put(_off(form, 0.05 * k.U, pc.JT_ROUND), bg)
    else:
        k.put(_off(form, 0.075 * k.U, pc.JT_ROUND), ring)
        k.put(_off(form, 0.05 * k.U, pc.JT_ROUND), bg)
        for _ in range(int(40 * X * Y)):
            a, b = rng.uniform(0.03, X - 0.03), rng.uniform(0.03, Y - 0.03)
            r = rng.uniform(0.012, 0.03)
            S = k.poly([(a + (r if q % 2 == 0 else r * 0.28) * math.cos(TAU * q / 8 + 0.0), b + (r if q % 2 == 0 else r * 0.28) * si(TAU * q / 8)) for q in range(8)])
            if not _clip(_off(form, 0.1 * k.U, pc.JT_ROUND), S, AND):
                k.put(S, edge if rng.random() < 0.4 else ring)
    A = [q for z in L for q in z]
    r_ = 0.0028 * k.U                                                         # soft, inky corners
    A = _off(_off(_off(A, r_, pc.JT_ROUND), -2 * r_, pc.JT_ROUND), r_, pc.JT_ROUND)
    k.put(_off(A, 0.0052 * k.U, pc.JT_ROUND), edge)
    k.put(_off(A, 0.0016 * k.U, pc.JT_ROUND), bg)
    k.put(A, fg)
    seal(doc, W, H)
    text = " ".join(words).title()
    name = {"heart": "Heart", "flame": "Flame", "vase": "Vase", "mushroom": "Mushroom", "drop": "Drop", "sun": "Round"}[kind]
    title = "Psychedelic Sixties Lettering In A %s Shape, Melting Words Poster, %s" % (name, text)
    return doc, _out("poured_words", "Melting %s Lettering" % name, title, ["Psychedelic Lettering Poster", "Sixties Concert Poster Style", "Melting Words %s" % name], "The words %s are bent to fill the shape, like on concert posters of the sixties." % text,
                     ["lettering", "psychedelic", "1960s", "typography", "poster", "groovy", "hippie", "music", "concert", "retro", "melting", "words", name.lower()], [bg, fg, edge], bg)


STYLES = {"poured_words": "Psychedelic words poured into a shape", "stripe_faces": "Face made of flowing stripes", "rainbow_hair": "Profile with rainbow curls", "shaded_still": "Flower and fruit still life with soft shading"}
GENERATORS = {k: globals()[k] for k in STYLES}
