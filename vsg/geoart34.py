"""After the references (own designs):
  facet_pets   - animal portraits cut into bright facets
  lounge_pets  - an elegant animal in a patterned coat on cushions before a fan of rainbow rays
  gradient_pile - blocks, arches and balls in glowing gradients with white lines, isometric
  pop_burst    - a comic burst with rays, dots and flying stars"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart19 import C30, Iso
from .geoart20 import _merge, _star
from .geoart21 import _start
from .geoart5 import _off
from .retro3d import seal


# ---------------------------------------------------------------- facets
def _tris(P):
    """Delaunay triangles of the points P, as triples of indices."""
    n = len(P)
    Q = P + [(-50, -50), (50, -50), (0, 80)]

    def circ(a, b, c):
        (ax, ay), (bx, by), (cx, cy) = Q[a], Q[b], Q[c]
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(d) < 1e-12:
            return 0, 0, 1e9
        A, B, C = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
        u, v = (A * (by - cy) + B * (cy - ay) + C * (ay - by)) / d, (A * (cx - bx) + B * (ax - cx) + C * (bx - ax)) / d
        return u, v, (u - ax) ** 2 + (v - ay) ** 2
    T = {(n, n + 1, n + 2): circ(n, n + 1, n + 2)}
    for i in range(n):
        x, y = Q[i]
        bad = [t for t, (u, v, r) in T.items() if (x - u) ** 2 + (y - v) ** 2 < r]
        E = {}
        for t in bad:
            del T[t]
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                e = (min(a, b), max(a, b))
                E[e] = E.get(e, 0) + 1
        for (a, b), c in E.items():
            if c == 1:
                T[(a, b, i)] = circ(a, b, i)
    return [t for t in T if max(t) < n]


def _in(P, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


_sym = lambda R: R + [(-x, y) for x, y in reversed(R) if abs(x) > 1e-6]
_mir = lambda R: [(-x, y) for x, y in reversed(R)]
#        page (2), then colours from dark to light: fur, second fur, pale, dark
FACET = [("#BFE05A", "#8FC23C", ["#5A1A6E", "#C8186E", "#F0403A", "#FF7A2E", "#FFB52E", "#FFE36A"], ["#123F6E", "#1583B0", "#2BB8B0", "#7ADBC0", "#D8F2C8"], ["#8FD8E8", "#FFC9A8", "#FFE9B8", "#F4FBFF", "#FFFFFF"], ["#1C0F2E", "#33165A", "#1E2F66", "#7A1650"]),
         ("#1D1740", "#2E2466", ["#7A1870", "#E0207A", "#FF4F4F", "#FF8A3A", "#FFC83A", "#FFF08A"], ["#1C4FA0", "#1E9AD0", "#2FD0C0", "#8FF0C8", "#E8FFD8"], ["#A8C8F8", "#FFC0D8", "#FFE2C0", "#FFFFFF", "#F4F8FF"], ["#0E0A24", "#2A1056", "#12356E", "#5A1050"]),
         ("#FF6F91", "#FF9671", ["#3A1F78", "#7A2FB0", "#D83A9E", "#FF7A5C", "#FFC24A", "#FFF09A"], ["#0F4C75", "#1B8FA8", "#38C6B8", "#A0E8C0", "#F0FFD8"], ["#A8D8F0", "#FFD0B8", "#FFF0C8", "#FFFFFF", "#F0FAFF"], ["#1E1038", "#401860", "#1A3A70", "#6E1848"]),
         ("#2FB7C4", "#1F93A8", ["#8E1E4E", "#D8283E", "#F4582E", "#FF9A2E", "#FFCF3E", "#FFF3A0"], ["#2A2F7E", "#4A5AC8", "#7A8FF0", "#A8D0FF", "#E0F4FF"], ["#B8D8E8", "#FFC8B0", "#FFE8C0", "#FFFFFF", "#F6FAF0"], ["#160F2C", "#3A1450", "#143A5E", "#641A3A"]),
         ("#F9C22E", "#F39C12", ["#4A148C", "#8E24AA", "#E91E63", "#FF5252", "#FF9E40", "#FFE57F"], ["#0D3C78", "#1976D2", "#26B8D8", "#80E4DA", "#DCFCE4"], ["#A0D0F0", "#F8BBD0", "#FFE0B2", "#FFFFFF", "#F1F8FF"], ["#170B2E", "#38105E", "#0F2F60", "#6A1040"])]


def _cutter(rng, k, P, fur, fur2, pale, night):
    """-> facets(outline, colours f/g/p/n, lightness): fills an outline with bright facets."""
    v = rng.uniform
    sets = {"f": fur, "g": fur2, "p": pale, "n": night}
    hair = 0.0009 * k.U                                                       # facets lap over each other, so no line shows between them

    def facets(R, cls, base, amp=0.32, g=0.115):
        """Fill the outline R with facets; base: how light it is, 0 to 1. The light comes from the upper left."""
        A = P(R)
        if not A:
            return
        C = sets[cls]
        k.put(A, C[min(len(C) - 1, int(base * len(C)))])
        x0, x1, y0, y1 = min(p for p, _ in R), max(p for p, _ in R), min(q for _, q in R), max(q for _, q in R)
        Q = list(R)
        for (a, b), (c, d) in zip(R, R[1:] + R[:1]):
            n = int(math.hypot(c - a, d - b) / (g * 1.5))
            Q += [(a + (c - a) * i / (n + 1), b + (d - b) * i / (n + 1)) for i in range(1, n + 1)]
        j = 0
        y = y0 + g * 0.5
        while y < y1:
            x = x0 + (g * 0.5 if j % 2 else 0)
            while x < x1:
                p, q = x + v(-0.33, 0.33) * g, y + v(-0.33, 0.33) * g
                if _in(R, p, q) and all(math.hypot(p - a, q - b) > g * 0.45 for a, b in Q):
                    Q.append((p, q))
                x += g
            y += g
            j += 1
        Q = [(a + v(-1, 1) * 1e-5, b + v(-1, 1) * 1e-5) for a, b in dict.fromkeys(Q)]
        for t in _tris(Q):
            T = [Q[i] for i in t]
            u, w = sum(a for a, _ in T) / 3, sum(b for _, b in T) / 3
            light = base + amp * (0.5 * -(u - (x0 + x1) / 2) / (x1 - x0 + 0.1) - 0.75 * (w - (y0 + y1) / 2) / (y1 - y0 + 0.1)) + v(-0.17, 0.17)
            c = C[max(0, min(len(C) - 1, int(light * len(C))))]
            if cls in "fp" and rng.random() < 0.1:                            # a cool one between the warm ones
                D = fur2 if cls == "f" else pale
                c = D[max(0, min(len(D) - 1, int(light * len(D))))]
            Z = P(T)
            Z = _off(Z, hair, pc.JT_MITER) if Z else None
            Z = _clip(Z, A, AND) if Z else None
            if Z:
                k.put(Z, c)
    return facets


def _shards(rng, k, X, Y, b0, b1):
    """What lies behind a portrait: large shards in two tones and a lighter plate."""
    v = rng.uniform
    c0 = (X * 0.5, Y * 0.52)
    n = 22
    A_ = [TAU * i / n + v(-0.06, 0.06) for i in range(n)]
    for i in range(n):
        a, b = A_[i], A_[(i + 1) % n] + (TAU if i == n - 1 else 0)
        k.put(k.poly([c0, (c0[0] + 3 * math.cos(a), c0[1] + 3 * math.sin(a)), (c0[0] + 3 * math.cos(b + 0.003), c0[1] + 3 * math.sin(b + 0.003))]), mix(b0, b1, [0.0, 0.7, 0.25, 1.0][i % 4]))
    ring = [(c0[0] + (0.41 + (0.035 if i % 2 else 0)) * math.cos(TAU * i / 14 + 0.2) * min(1.15, X), c0[1] + (0.41 + (0.035 if i % 2 else 0)) * math.sin(TAU * i / 14 + 0.2)) for i in range(14)]
    for i in range(14):
        k.put(k.poly([c0, ring[i], ring[(i + 1) % 14]]), mix(mix(b0, b1, [0.2, 0.8][i % 2]), WHITE, 0.3 if luminance(b0) > 0.2 else 0.14))


def facet_pets(rng, W, H, pal=None):
    b0, b1, fur, fur2, pale, night = _colors(rng, FACET)
    doc, k, X, Y, m = _start(W, H, b0, night[0])
    v = rng.uniform
    kind = rng.choice(["cat", "fox", "wolf", "lion", "tiger", "panda", "owl", "cat", "bear"])
    s = min(0.86, X * 0.8) if Y < 1.3 else min(0.98, X * 0.92)
    cx, cy = X / 2, Y / 2 + 0.06 * s
    G = lambda pts: [(cx + a * s, cy + b * s) for a, b in pts]
    P = lambda pts: k.poly(G(pts))
    facets = _cutter(rng, k, P, fur, fur2, pale, night)
    both = lambda R, *a, **o: (facets(R, *a, **o), facets(_mir(R), *a, **o))
    # ------------------------------------------------ behind: large shards in two tones
    _shards(rng, k, X, Y, b0, b1)
    # ------------------------------------------------ the animal
    warm = rng.random() < 0.72
    F, S = ("f", "g") if warm else ("g", "f")
    # shoulders
    BODY = _sym([(0.0, 0.2), (0.24, 0.24), (0.33, 0.36), (0.42, 0.5), (0.52, 0.62), (0.6, 0.8), (0.64, 1.3), (0, 1.3)])
    if kind == "panda":
        facets(BODY, "n", 0.4, 0.5, 0.16)
    else:
        facets(BODY, F if kind != "wolf" else S, 0.36, 0.42, 0.15)
        if kind in ("fox", "wolf", "cat", "tiger"):
            facets(_sym([(0, 0.2), (0.16, 0.3), (0.24, 0.42), (0.18, 0.5), (0.2, 0.6), (0.12, 0.68), (0.1, 0.8), (0, 0.9)]), "p", 0.6, 0.5, 0.12)

    def ears(R, I, cls=F, val=0.5):
        both(R, cls, val, 0.4, 0.13)
        if I:
            both(I, "n", 0.6, 0.6, 0.1)

    def eye(u, w, r, tilt=0.18, col=None):
        for z in (-1, 1):
            E = _rot([(-1.15 * r, 0.12 * r), (-0.5 * r, -0.55 * r), (0.45 * r, -0.6 * r), (1.2 * r, -0.1 * r), (0.5 * r, 0.55 * r), (-0.4 * r, 0.6 * r)], -tilt)
            T = lambda pts: P([(z * (u + a), w + b) for a, b in pts])
            k.put(T([(a * 1.38, b * 1.45) for a, b in E]), night[0])
            k.put(T(E), col or "#FFD83A")
            k.put(_clip(T(E), T([(-2 * r, -2 * r), (2 * r, -2 * r), (2 * r, -0.12 * r), (-2 * r, 0.0)]), AND), mix(col or "#FFD83A", night[2], 0.45))
            k.put(_clip(T(E), T([(0.0, 0.0), (2 * r, 0.1 * r), (r, 2 * r)]), AND), mix(col or "#FFD83A", WHITE, 0.6))
            k.put(T([(0.36 * r * math.cos(TAU * i / 8 + 0.4), 0.46 * r * math.sin(TAU * i / 8 + 0.4)) for i in range(8)]), night[0])
            k.put(P([(z * u + a, w + b) for a, b in ((-0.3 * r, -0.36 * r), (0.0, -0.42 * r), (-0.06 * r, -0.12 * r), (-0.26 * r, -0.1 * r))]), WHITE)

    def nose(y, r):
        facets(_sym([(0, y - 0.45 * r), (0.7 * r, y - 0.5 * r), (r, y - 0.1 * r), (0.5 * r, y + 0.55 * r), (0, y + 0.75 * r)]), "n", 0.55, 1.0, 0.05)
        k.put(P([(-0.55 * r, y - 0.36 * r), (0.2 * r, y - 0.38 * r), (0.05 * r, y - 0.14 * r), (-0.5 * r, y - 0.12 * r)]), pale[0])

    def mouth(y, w):
        for z in (-1, 1):
            k.put(P([(z * a, b) for a, b in ((0, y - 0.06), (0.008, y - 0.06), (0.01, y + 0.004), (w * 0.5, y + 0.026), (w * 1.05, y - 0.004), (w * 0.55, y + 0.044), (0, y + 0.022))]), night[0])
        k.put(P(_sym([(0, y + 0.052), (w * 0.4, y + 0.056), (w * 0.2, y + 0.07), (0, y + 0.074)])), mix(pale[1], night[0], 0.35))

    def whiskers(y):
        for z in (-1, 1):
            for j in range(3):
                a, b = (z * 0.13, y + 0.025 * j), (z * (0.5 - 0.03 * j), y - 0.05 + 0.075 * j)
                k.put(P([(a[0], a[1] - 0.004), b, (a[0], a[1] + 0.004)]), pale[3])
    ny = 0.16
    if kind in ("cat", "tiger"):
        if kind == "cat":
            ears([(0.05, -0.3), (0.17, -0.46), (0.31, -0.62), (0.36, -0.42), (0.38, -0.1)], [(0.17, -0.32), (0.29, -0.53), (0.33, -0.2)])
        else:
            ears([(0.14, -0.3), (0.19, -0.45), (0.3, -0.5), (0.4, -0.42), (0.42, -0.26), (0.34, -0.12)], [(0.23, -0.32), (0.29, -0.43), (0.37, -0.36), (0.34, -0.2)])
        facets(_sym([(0, -0.34), (0.13, -0.33), (0.26, -0.25), (0.37, -0.1), (0.4, 0.03), (0.47, 0.11), (0.4, 0.14), (0.43, 0.23), (0.35, 0.23), (0.35, 0.31), (0.25, 0.32), (0.15, 0.42), (0, 0.45)]), F, 0.6, 0.55)
        both([(0.02, -0.03), (0.09, -0.16), (0.21, -0.2), (0.3, -0.13), (0.2, -0.14), (0.1, -0.08)], "p", 0.7)
        both([(0.16, 0.08), (0.3, 0.05), (0.46, 0.112), (0.395, 0.14), (0.425, 0.225), (0.345, 0.228), (0.345, 0.305), (0.25, 0.315), (0.18, 0.33)], "p", 0.5, 0.5)
        facets(_sym([(0, 0.13), (0.08, 0.1), (0.17, 0.15), (0.2, 0.25), (0.14, 0.35), (0.08, 0.41), (0, 0.43)]), "p", 0.72, 0.5, 0.09)
        St = [[(0.0, -0.33), (0.035, -0.32), (0.02, -0.17), (0.0, -0.14)], [(0.07, -0.33), (0.13, -0.31), (0.07, -0.19)], [(0.17, -0.3), (0.23, -0.26), (0.14, -0.21)], [(0.39, 0.0), (0.28, -0.02), (0.38, -0.06)], [(0.45, 0.11), (0.3, 0.1), (0.4, 0.06)]]
        if kind == "tiger":
            St += [[(0.02, -0.1), (0.1, -0.24), (0.06, -0.08)], [(0.4, 0.21), (0.26, 0.19), (0.38, 0.16)], [(0.33, 0.3), (0.22, 0.25), (0.33, 0.25)], [(0.35, -0.11), (0.25, -0.1), (0.31, -0.17)]]
            both([(0.3, 0.45), (0.46, 0.56), (0.28, 0.54)], "n", 0.3)
            both([(0.24, 0.6), (0.52, 0.7), (0.22, 0.7)], "n", 0.3)
        for R in St:
            both(R, "n", 0.4, 0.5, 0.2)
        facets(_sym([(0, -0.12), (0.045, -0.1), (0.05, 0.03), (0.085, 0.12), (0, 0.12)]), F, 0.75, 0.4, 0.08)
        eye(0.175, -0.035, 0.078, 0.2, rng.choice(["#9BEB4A", "#FFD83A", "#4AE0D0"]))
        nose(ny, 0.062)
        mouth(0.27, 0.1)
        whiskers(0.23)
    elif kind in ("fox", "wolf"):
        A, B = (F, S) if kind == "fox" else (S, F)
        ears([(0.06, -0.24), (0.15, -0.46), (0.3, -0.66), (0.37, -0.4), (0.37, -0.12)], [(0.19, -0.34), (0.28, -0.55), (0.32, -0.36), (0.31, -0.2)], A)
        facets(_sym([(0, -0.27), (0.14, -0.27), (0.27, -0.2), (0.37, -0.06), (0.41, 0.06), (0.5, 0.18), (0.39, 0.17), (0.4, 0.27), (0.29, 0.25), (0.21, 0.32), (0.12, 0.42), (0.06, 0.47), (0, 0.48)]), A, 0.56, 0.55)
        both([(0.09, 0.4), (0.12, 0.2), (0.19, 0.08), (0.31, 0.06), (0.41, 0.09), (0.49, 0.18), (0.38, 0.18), (0.39, 0.27), (0.28, 0.25), (0.19, 0.33)], "p", 0.66, 0.55)
        if kind == "wolf":
            facets(_sym([(0, -0.27), (0.1, -0.26), (0.05, -0.12), (0.0, -0.06)]), "n", 0.7, 0.6, 0.1)
            both([(0.05, -0.05), (0.13, -0.15), (0.22, -0.15), (0.14, -0.09)], "p", 0.8)
        facets(_sym([(0, -0.1), (0.05, -0.08), (0.08, 0.06), (0.1, 0.2), (0.085, 0.29), (0, 0.29)]), A, 0.72, 0.5, 0.09)
        facets(_sym([(0, 0.3), (0.09, 0.27), (0.13, 0.31), (0.09, 0.42), (0.05, 0.46), (0, 0.47)]), "p", 0.6, 0.6, 0.08)
        eye(0.18, 0.0, 0.066, 0.32, rng.choice(["#FFD83A", "#4AE0F0", "#FFA82E"]))
        nose(0.285, 0.064)
        mouth(0.375, 0.09)
    elif kind == "lion":
        M_ = []
        for i in range(19):                                                   # the mane, a ring of tufts
            a = -math.pi / 2 + math.pi * i / 18
            r = (0.66 if i % 2 == 0 else 0.5) + 0.03 * math.sin(i * 2)
            M_.append((abs(r * math.cos(a)) * 0.98 if i not in (0, 18) else 0.0, r * math.sin(a) + 0.02))
        facets(_sym(M_), S if rng.random() < 0.45 else F, 0.32, 0.5, 0.15)
        M2 = []
        for i in range(17):
            a = -math.pi / 2 + math.pi * i / 16
            r = 0.52 if i % 2 == 0 else 0.42
            M2.append((abs(r * math.cos(a)) if i not in (0, 16) else 0.0, r * math.sin(a) + 0.02))
        facets(_sym(M2), F, 0.5, 0.45, 0.14)
        ears([(0.2, -0.26), (0.25, -0.38), (0.35, -0.38), (0.39, -0.27), (0.32, -0.15)], [(0.27, -0.26), (0.3, -0.33), (0.35, -0.28), (0.31, -0.19)])
        facets(_sym([(0, -0.28), (0.13, -0.28), (0.26, -0.2), (0.33, -0.06), (0.33, 0.1), (0.28, 0.24), (0.2, 0.34), (0.12, 0.42), (0, 0.44)]), F, 0.74, 0.5)
        both([(0.03, -0.04), (0.09, -0.14), (0.22, -0.16), (0.28, -0.08), (0.18, -0.1), (0.1, -0.05)], "p", 0.7)
        facets(_sym([(0, 0.17), (0.08, 0.13), (0.18, 0.19), (0.2, 0.28), (0.14, 0.37), (0.08, 0.43), (0, 0.44)]), "p", 0.7, 0.5, 0.09)
        facets(_sym([(0, -0.16), (0.05, -0.12), (0.06, 0.03), (0.11, 0.15), (0, 0.15)]), F, 0.85, 0.4, 0.08)
        facets(_sym([(0, 0.4), (0.09, 0.4), (0.06, 0.52), (0, 0.6)]), "n", 0.6, 0.6, 0.09)
        eye(0.16, -0.01, 0.062, 0.2, "#FFD83A" if not warm else "#7AE05A")
        nose(0.19, 0.078)
        mouth(0.305, 0.12)
    elif kind in ("panda", "bear"):
        A = "p" if kind == "panda" else F
        ears([(0.17, -0.27), (0.2, -0.42), (0.3, -0.5), (0.41, -0.45), (0.44, -0.33), (0.38, -0.18)], [(0.27, -0.32), (0.31, -0.4), (0.38, -0.37), (0.36, -0.26)] if kind == "bear" else None, "n" if kind == "panda" else F, 0.45)
        facets(_sym([(0, -0.35), (0.14, -0.35), (0.28, -0.27), (0.39, -0.12), (0.44, 0.04), (0.46, 0.16), (0.38, 0.28), (0.27, 0.36), (0.14, 0.42), (0, 0.44)]), A, 0.78 if kind == "panda" else 0.55, 0.62)
        if kind == "panda":
            both([(0.07, -0.03), (0.13, -0.12), (0.23, -0.12), (0.3, -0.01), (0.31, 0.12), (0.23, 0.17), (0.14, 0.1)], "n", 0.45, 0.6, 0.1)
        else:
            both([(0.05, -0.04), (0.1, -0.13), (0.22, -0.14), (0.29, -0.05), (0.18, -0.08), (0.1, -0.05)], F, 0.95)
        facets(_sym([(0, 0.04), (0.1, 0.05), (0.18, 0.15), (0.19, 0.27), (0.13, 0.37), (0, 0.41)]), "p", 0.62, 0.7, 0.09)
        eye(0.19, 0.015, 0.05, 0.1, "#FFB03A")
        nose(0.15, 0.072)
        mouth(0.28, 0.1)
        if kind == "panda":                                                   # a twig of bamboo
            for z, L_ in ((1, 0.62),):
                a0 = (-0.02, 0.33)
                k.put(P([(a0[0] - 0.2, a0[1] + 0.075), (a0[0] + 0.5, a0[1] - 0.12), (a0[0] + 0.505, a0[1] - 0.1), (a0[0] - 0.195, a0[1] + 0.1)]), "#2F8F3A")
                for i in range(8):
                    u = 0.12 + 0.055 * i
                    b0_ = (a0[0] + u, a0[1] + 0.0 - 0.26 * (u - 0.08))
                    t = -0.25 + (0.55 if i % 2 else -0.75) + v(-0.12, 0.12)
                    l = v(0.2, 0.3)
                    for half, col in ((1, "#3FB54A"), (-1, "#1F7A3A")):
                        k.put(P([(b0_[0] + a, b0_[1] + b) for a, b in _rot([(0, 0), (l * 0.35, half * 0.032), (l, 0)], t)]), col if i % 3 else mix(col, "#D8F04A", 0.45))
    else:                                                                     # owl
        both([(0.1, -0.3), (0.2, -0.4), (0.4, -0.58), (0.38, -0.36), (0.4, -0.14)], S, 0.35, 0.4)
        facets(_sym([(0, -0.3), (0.16, -0.36), (0.3, -0.32), (0.41, -0.16), (0.45, 0.04), (0.43, 0.24), (0.5, 0.46), (0.54, 0.8), (0.5, 1.3), (0, 1.3)]), F, 0.45, 0.6, 0.14)
        for j in range(5):                                                    # breast feathers in rows
            for i in range(-2, 3):
                u, w = i * 0.115 + (0.057 if j % 2 else 0), 0.4 + j * 0.095
                if abs(u) < 0.29:
                    facets([(u - 0.06, w - 0.05), (u, w - 0.075), (u + 0.06, w - 0.05), (u + 0.04, w + 0.05), (u, w + 0.085), (u - 0.04, w + 0.05)], "p" if (i + j) % 2 else S, 0.6, 0.6, 0.2)
        D = [(0.195 + 0.2 * (1 if i % 2 else 0.88) * math.cos(TAU * i / 22), -0.03 + 0.205 * (1 if i % 2 else 0.88) * math.sin(TAU * i / 22)) for i in range(22)]
        both(D, "p", 0.62, 0.6, 0.1)
        D = [(0.19 + 0.125 * math.cos(TAU * i / 12), -0.03 + 0.125 * math.sin(TAU * i / 12)) for i in range(12)]
        both(D, S, 0.5, 0.7, 0.09)
        for z in (-1, 1):
            O = lambda r, n=10, dx=0.0, dy=0.0: P([(z * 0.19 + dx + r * math.cos(TAU * i / n), -0.03 + dy + r * math.sin(TAU * i / n)) for i in range(n)])
            k.put(O(0.092), night[0])
            k.put(O(0.08), "#FFB52E")
            k.put(_clip(O(0.08), P([(-1, -1), (1, -1), (1, -0.05), (-1, -0.03)]), AND), "#F0602E")
            k.put(O(0.045, 9), night[0])
            k.put(O(0.018, 5, -0.03, -0.035), WHITE)
        both([(0.0, -0.1), (0.05, -0.2), (0.2, -0.27), (0.42, -0.3), (0.3, -0.19), (0.13, -0.15), (0.04, -0.02)], "n", 0.55, 0.6, 0.12)
        facets(_sym([(0, 0.0), (0.05, 0.04), (0.045, 0.12), (0, 0.2)]), "f", 0.8, 0.8, 0.06)
    glasses = kind != "owl" and rng.random() < 0.3
    if glasses:                                                               # dark glasses with a gleam
        gy = 0.0
        k.put(P([(-0.09, gy - 0.05), (0.09, gy - 0.05), (0.09, gy - 0.015), (-0.09, gy - 0.02)]), night[0])
        for z in (-1, 1):
            L_ = [(0.05, gy - 0.085), (0.34, gy - 0.105), (0.33, gy + 0.03), (0.26, gy + 0.095), (0.12, gy + 0.09), (0.06, gy + 0.02)]
            k.put(P([(z * a, b) for a, b in L_]), night[0])
            I_ = [(0.075, gy - 0.062), (0.315, gy - 0.08), (0.307, gy + 0.022), (0.25, gy + 0.073), (0.13, gy + 0.068), (0.082, gy + 0.012)]
            A = P([(z * a, b) for a, b in I_])
            C = [fur2[1], fur2[2], fur[1], fur[3]]
            for j in range(4):
                Z = _clip(A, P([(-0.4 + 0.2 * 0 + (z > 0) * 0.38 + 0.09 * j - 0.03, 1), (-0.4 + (z > 0) * 0.38 + 0.09 * j + 0.13, -1), (-0.4 + (z > 0) * 0.38 + 0.09 * j + 0.45, -1), (-0.4 + (z > 0) * 0.38 + 0.09 * j + 0.3, 1)]), AND)
                k.put(Z, C[j]) if Z else None
            k.put(_clip(A, P([(z * 0.19 - 0.08, gy + 0.12), (z * 0.19 - 0.02, gy - 0.12), (z * 0.19 + 0.02, gy - 0.12), (z * 0.19 - 0.04, gy + 0.12)]), AND), WHITE)
    seal(doc, W, H)
    nm = kind.title()
    title = "Colorful %s Portrait Made Of Geometric Facets%s, Bright Polygon Pop Art Animal Head" % (nm, " With Sunglasses" if glasses else "")
    return doc, _out("facet_pets", "Pop Art Facet %s" % nm, title, ["%s Pop Art Portrait" % nm, "Polygon Animal Head", "Colorful Geometric %s" % nm], "A %s looks straight ahead, its face cut into bright facets from violet to yellow." % kind,
                     [kind, "animal", "portrait", "pop art", "polygon", "facets", "geometric", "colorful", "low poly", "head", "wildlife", "modern art", "t shirt"], [fur[1], fur[3], fur2[1], fur2[2]], b0)


# ---------------------------------------------------------------- lounging
#         wall, rays, sofa, coat (3), fur, line, cushions
LOUNGE = [("#1E4FC0", ["#F9C83A", "#F2873A", "#E8322E", "#E8309A", "#A878C8", "#2FA0E0", "#3FA83A", "#A8C832"], "#8A4038", ["#F4A8CE", "#3A3048", "#DCE8EE"], "#F3D9BE", "#1C1420", ["#E8B478", "#B08FC0", "#B8C890", "#F2B83A", "#F28C7A"]),
          ("#0E3B3A", ["#F6E3A8", "#F4B942", "#F0803C", "#E0452E", "#B02A5C", "#6A3FA0", "#2F7FB8", "#3FB59A"], "#B4452E", ["#F9C24A", "#17323E", "#FFF1D6"], "#E8A05A", "#0B1A1C", ["#E07A4A", "#4FA8A0", "#F2D08A", "#C85A7A", "#7A9AC8"]),
          ("#F2C23C", ["#FFFFFF", "#F7A8B8", "#F0607A", "#D8324E", "#8A3FA0", "#3F6FC8", "#2FA8B0", "#7FC06A"], "#2F6E78", ["#7FC8D8", "#1E2A5A", "#FFFFFF"], "#4A4658", "#1B1626", ["#F28C5A", "#8A6FC0", "#F9B8C8", "#3F9A8A", "#F6E2B0"]),
          ("#3A1F5E", ["#FFE58A", "#FFB04A", "#FF6F5C", "#F0489A", "#B45AE0", "#5A7AF0", "#3FC8D8", "#8AE0A0"], "#A8324E", ["#FF8F5C", "#2A1040", "#FFE8C8"], "#F6F0EA", "#160A28", ["#F2A8C8", "#5AB0C0", "#F9C85A", "#8A6FD8", "#E8705A"]),
          ("#D8432E", ["#FFF0C8", "#FFD04A", "#FF9A3C", "#F9B4B4", "#F27AA0", "#9A5AB8", "#3F8FC8", "#4FB89A"], "#23425E", ["#F9D25A", "#2F2A5A", "#FF8FA0"], "#C8CCD8", "#22101A", ["#4FA8A8", "#F6D8A8", "#E88A4A", "#7A6FC0", "#F2A8B8"])]


def lounge_pets(rng, W, H, pal=None):
    wall, rays, sofa, coat, fur, ink, cush = _colors(rng, LOUNGE)
    doc, k, X, Y, m = _start(W, H, wall, ink)
    v = rng.uniform
    f = rng.choice([1, -1])
    lw = 0.0038
    tall = Y > 1.3
    s = min(0.8, X * 0.78) if not tall else min(1.05, X * 0.98)
    ox, oy = X / 2 + f * 0.02, Y * (0.9 if not tall else 0.84)
    G = lambda pts: [(ox + f * a * s, oy + b * s) for a, b in pts]
    P = lambda pts: k.poly(G(pts))
    M = lambda pts, n=14: P(smooth(pts, True, n))
    E = lambda a, b, r, r2=None, t=0.0: P([(a + p, b + q) for p, q in _rot([(r * math.cos(TAU * i / 70), (r2 or r) * math.sin(TAU * i / 70)) for i in range(70)], t)])
    L = lambda pts, w, n=14: pen(k, G(smooth(pts, False, n) if n else pts), w * s)

    def put(R, c, w=1.0):
        if R:
            k.put(_off(R, lw * w * k.U, pc.JT_ROUND), ink)
            k.put(R, c)
    # ------------------------------------------------ the rays start at the raised paw
    src = (-0.33, -0.66)
    px, py = G([src])[0]
    n = len(rays)
    for z, (a0, a1) in ((0, (-0.62, 0.32)), (1, (math.pi - 0.55 if X > 1.2 else math.pi - 0.2, math.pi + 0.95))):
        for i in range(n if z == 0 else 5):
            q = n if z == 0 else 5
            a, b = a0 + (a1 - a0) * i / q, a0 + (a1 - a0) * (i + 1) / q
            if z == 0 and i == n // 2 and False:
                continue
            T = [(px, py), (px + f * 4 * math.cos(a), py + 4 * math.sin(a)), (px + f * 4 * math.cos(b), py + 4 * math.sin(b))]
            R = k.poly(T)
            k.put(_off(R, 0.0014 * k.U, pc.JT_MITER), ink)
            k.put(R, rays[i] if z == 0 else rays[(i * 3 + 1) % n])
    # ------------------------------------------------ patterns
    def print_(A, kind, c, c2, c3, g=0.05):
        """A printed cloth on the shape A."""
        if not A:
            return
        from .overprint import SC
        xs, ys = [p / SC for r in A for p, _ in r], [q / SC for r in A for _, q in r]
        x0, x1, y0, y1 = [(t - (k.cx if i < 2 else k.cy)) / k.U for i, t in enumerate((min(xs), max(xs), min(ys), max(ys)))]
        cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
        t = rng.choice([0.3, -0.35, 0.5, 0.0])
        R = max(x1 - x0, y1 - y0) * 0.75
        N = int(R / g) + 1
        Q = lambda pts: k.poly([(cx_ + p, cy_ + q) for p, q in _rot(pts, t)])
        out = {}

        def add(z, col):
            out.setdefault(col, []).extend(_clip(z, A, AND) or [])
        if kind == "stripes":
            for i in range(-N, N + 1):
                add(Q([(i * g * 1.5, -R), (i * g * 1.5 + g * 0.55, -R), (i * g * 1.5 + g * 0.55, R), (i * g * 1.5, R)]), c2)
                add(Q([(i * g * 1.5 + g * 0.8, -R), (i * g * 1.5 + g * 0.95, -R), (i * g * 1.5 + g * 0.95, R), (i * g * 1.5 + g * 0.8, R)]), c3)
        elif kind == "check":
            for i in range(-N, N + 1):
                for j in range(-N, N + 1):
                    if (i + j) % 2:
                        add(Q([(i * g, j * g), (i * g + g, j * g), (i * g + g, j * g + g), (i * g, j * g + g)]), c2)
        else:
            for i in range(-N, N + 1):
                for j in range(-N, N + 1):
                    a, b = (i + (0.5 if j % 2 else 0)) * g * 1.35, j * g * 1.15
                    r = g * 0.42
                    if kind == "dots":
                        add(Q([(a + r * 0.75 * math.cos(TAU * q / 20), b + r * 0.75 * math.sin(TAU * q / 20)) for q in range(20)]), c2 if (i + j) % 3 else c3)
                    elif kind == "flowers":
                        for q in range(5):
                            u, w = a + r * 0.62 * math.cos(TAU * q / 5), b + r * 0.62 * math.sin(TAU * q / 5)
                            add(Q([(u + r * 0.42 * math.cos(TAU * z / 14), w + r * 0.42 * math.sin(TAU * z / 14)) for z in range(14)]), c2)
                        add(Q([(a + r * 0.36 * math.cos(TAU * z / 14), b + r * 0.36 * math.sin(TAU * z / 14)) for z in range(14)]), c3)
                    else:                                                     # paisley
                        D = smooth([(0, -1.15), (0.7, -0.5), (0.78, 0.35), (0.1, 0.9), (-0.62, 0.45), (-0.5, -0.25), (0.0, -0.5), (0.16, -0.85)], True, 6)
                        z = 1 if j % 2 else -1
                        add(Q([(a + z * p * r, b + z * q * r) for p, q in D]), c2)
                        add(Q([(a + z * (0.08 + p * 0.45) * r, b + z * (0.16 + q * 0.45) * r) for p, q in D]), c)
                        add(Q([(a + z * 0.1 * r + r * 0.17 * math.cos(TAU * w / 10), b + z * 0.3 * r + r * 0.17 * math.sin(TAU * w / 10)) for w in range(10)]), c3)
        for col, z in out.items():
            if z:
                k.put(_merge(z) if kind not in ("check",) else z, col)
    kinds = ["paisley", "dots", "stripes", "flowers", "check", "paisley"]
    rng.shuffle(kinds)

    def cushion(x, y, w, h, t, c, i, front=False):
        """A soft square with pulled corners, piping and tassels."""
        R = []
        for a, b, a1, b1 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            nx, ny = (b1 - b) / 2, -(a1 - a) / 2
            for q in range(16):
                u = q / 16
                e = 0.1 * math.sin(math.pi * u) * (1 if True else 0) - 0.09 * (abs(2 * u - 1) ** 6 - 1) * 0
                R.append(((a + (a1 - a) * u) * (1 - 0.0) + nx * e, (b + (b1 - b) * u) + ny * e))
        T = lambda pts: P([(x + p, y + q) for p, q in _rot([(a * w / 2, b * h / 2) for a, b in pts], t)])
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p, q = _rot([(a * w / 2 * 1.02, b * h / 2 * 1.02)], t)[0]
            put(E(x + p, y + q, 0.022), rays[(i + 1) % n], 0.8)
        A = T(R)
        put(A, c)
        c2 = mix(c, WHITE, 0.62) if luminance(c) < 0.55 else mix(c, ink, 0.45)
        I_ = T([(a * 0.8, b * 0.8) for a, b in R])
        B = _clip(A, I_, SUB)
        k.put(B, mix(c, ink, 0.16))
        print_(I_, kinds[i % len(kinds)], c, c2, rays[(i * 2 + 1) % n], 0.06 if kinds[i % len(kinds)] == "paisley" else 0.042)
        k.put(_clip(_off(I_, lw * 0.7 * k.U, pc.JT_ROUND), I_, SUB), ink)
        # a fold from two corners
        for a in (-1, 1):
            k.put(T([(a * 0.96, -0.95), (a * 0.7, -0.62), (a * 0.73, -0.6)]), ink)
    # ------------------------------------------------ sofa and cushions
    back = -0.18
    w_ = X / s / 2 + 0.2
    Bk = P(smooth([(-w_, back + 0.0), (-w_ * 0.6, back - 0.035), (0, back - 0.02), (w_ * 0.6, back - 0.035), (w_, back + 0.0)], False, 14) + [(w_, 1.2), (-w_, 1.2)])
    put(Bk, sofa)
    cs = [q for q in cush if q != coat[0]]
    rng.shuffle(cs)
    row = [(-0.62, 0.38, 0.4), (0.64, 0.42, 0.4), (-0.98, 0.36, 0.38), (1.02, 0.38, 0.4), (0.33, 0.36, 0.36), (-0.36, 0.36, 0.34)]
    for i, (x, w, h) in enumerate(row):
        if abs(x) < w_ + 0.1:
            cushion(x, -0.17 + (0.0 if abs(x) < 0.7 else 0.02), w, h, v(0.12, 0.32) * (1 if x < 0 else -1) * (1 if i % 2 else -1), cs[i % len(cs)], i)
    seat = P(smooth([(-w_, 0.0), (-w_ * 0.5, 0.012), (0, 0.02), (w_ * 0.5, 0.012), (w_, 0.0)], False, 14) + [(w_, 1.2), (-w_, 1.2)])
    put(seat, mix(sofa, WHITE, 0.1))
    k.put(P(smooth([(-w_, 0.1), (0, 0.125), (w_, 0.1)], False, 14) + [(w_, 1.2), (-w_, 1.2)]), mix(sofa, ink, 0.18))
    k.put(L([(-w_, 0.1), (0, 0.125), (w_, 0.1)], 0.007), ink)
    # ------------------------------------------------ the animal: seated, half turned, one paw in the air
    who = rng.choice(["cat", "fox", "rabbit", "hound", "cat"])
    if who == "fox":
        fur = "#E8793A" if wall not in ("#D8432E",) else "#F6E8D8"
    pale = mix(fur, WHITE, 0.65)
    dkf = mix(fur, ink, 0.3)
    # tail
    Tl = {"cat": ([(0.3, -0.02), (0.56, 0.02), (0.68, -0.14), (0.6, -0.34), (0.7, -0.46)], 0.075), "fox": ([(0.28, -0.04), (0.5, 0.0), (0.66, -0.14), (0.66, -0.34)], 0.16), "hound": ([(0.3, -0.02), (0.52, 0.02), (0.68, -0.08), (0.74, -0.24)], 0.045), "rabbit": ([(0.32, -0.08), (0.36, -0.1)], 0.13)}[who]
    TR = L(Tl[0], Tl[1])
    put(TR, fur)
    if who in ("cat", "fox"):
        e = Tl[0][-1]
        Z = _clip(TR, E(e[0], e[1], 0.13 if who == "fox" else 0.09), AND)
        put(Z, pale if who == "fox" else dkf, 0.7)
    # far, resting arm behind the body
    Cs = lambda pts, w: L(pts, w)
    armb = [(0.13, -0.5), (0.31, -0.36), (0.2, -0.17)]
    # the coat: chest, waist, hips and lap in one line
    B = M([(-0.09, -0.6), (0.1, -0.6), (0.18, -0.5), (0.155, -0.32), (0.25, -0.18), (0.36, -0.04), (0.3, 0.06), (0.05, 0.085), (-0.24, 0.07), (-0.4, 0.0), (-0.36, -0.09), (-0.2, -0.16), (-0.13, -0.3), (-0.17, -0.5)])
    # legs hang over the front of the seat
    for a, b, c in (((-0.27, 0.03), (-0.36, 0.17), (-0.33, 0.36)), ((-0.12, 0.05), (-0.2, 0.2), (-0.14, 0.38))):
        put(L([a, b, c], 0.105), fur)
        put(M([(c[0] + 0.05, c[1] - 0.03), (c[0] + 0.06, c[1] + 0.035), (c[0] - 0.12, c[1] + 0.045), (c[0] - 0.14, c[1] + 0.0), (c[0] - 0.05, c[1] - 0.04)]), coat[1])
    put(B, coat[0])

    def cloth(A):
        """The swirling print of the coat."""
        for c, q in ((coat[1], 46), (coat[2], 40), (mix(coat[0], coat[1], 0.3), 26)):
            Z = []
            for _ in range(q):
                x, y, r, t = v(-0.45, 0.42), v(-0.64, 0.12), v(0.014, 0.034), v(-0.9, 0.9)
                pts = smooth([((1 + v(-0.35, 0.35)) * r * (1.9 if j % 4 == 0 else 1.0) * math.cos(TAU * j / 8), (1 + v(-0.35, 0.35)) * r * 0.75 * math.sin(TAU * j / 8)) for j in range(8)], True, 6)
                Z += P([(x + a, y + b) for a, b in _rot(pts, t)])
            k.put(_clip(_merge([r if pc.Orientation(r) else r[::-1] for r in Z]), A, AND), c)
    cloth(B)
    Ab = _clip(_off(L(armb, 0.12), lw * k.U, pc.JT_ROUND), _off(B, lw * k.U, pc.JT_ROUND), SUB)
    k.put(Ab, ink)
    Ab = _clip(L(armb, 0.12), _off(B, lw * k.U, pc.JT_ROUND), SUB)
    k.put(Ab, coat[0])
    cloth(Ab)
    k.put(L([(-0.2, -0.155), (-0.05, -0.12), (0.12, -0.17)], 0.006), ink)    # folds
    k.put(L([(-0.34, 0.02), (-0.12, -0.03), (0.02, -0.1)], 0.006), ink)
    put(L([(-0.137, -0.26), (0.0, -0.235), (0.158, -0.265)], 0.022), rays[0], 0.8)    # belt
    for i in range(7):
        put(E(-0.12 + 0.043 * i, -0.243 - 0.014 * abs(i - 3) / 3 + (0.006), 0.017), rays[0] if i % 2 else rays[2], 0.7)
    # hand on the hip
    put(E(0.185, -0.185, 0.055, 0.045, 0.4), fur, 1.0)
    put(L([(0.225, -0.235), (0.255, -0.2)], 0.03, 0), rays[0], 0.8)
    # neck and head
    put(L([(0.0, -0.58), (-0.01, -0.68), (-0.02, -0.7)], 0.12), fur)
    for i in range(9):                                                        # beads
        t = math.pi * (0.08 + 0.84 * i / 8)
        put(E(-0.005 + 0.1 * math.cos(t), -0.62 + 0.055 * math.sin(t), 0.018), rays[(0, 2, 5)[i % 3]], 0.7)
    hx, hy = -0.03, -0.8
    H_ = lambda pts: M([(hx + a, hy + b) for a, b in pts])
    HP = lambda pts: P([(hx + a, hy + b) for a, b in pts])
    HE = lambda a, b, r, r2=None, t=0.0: E(hx + a, hy + b, r, r2, t)
    HL = lambda pts, w, n=10: L([(hx + a, hy + b) for a, b in pts], w, n)
    if who == "rabbit":
        for a, t in ((-0.06, -0.12), (0.055, 0.22)):
            Er = [(a + p, -0.1 + q) for p, q in _rot(smooth([(-0.035, 0.0), (-0.052, -0.17), (0.0, -0.31), (0.052, -0.17), (0.035, 0.0)], True, 10), t)]
            put(HP(Er), fur)
            k.put(HP([(a + p, -0.1 + q) for p, q in _rot(smooth([(-0.016, -0.03), (-0.026, -0.16), (0.0, -0.26), (0.026, -0.16), (0.016, -0.03)], True, 10), t)]), "#F59AA8")
    elif who == "hound":
        pass
    else:
        q = 1.25 if who == "fox" else 1.0
        for z in (-1, 1):
            put(HP([(z * 0.035, -0.1), (z * 0.115, -0.13 - 0.12 * q), (z * 0.155, -0.02)]), fur)
            k.put(HP([(z * 0.07, -0.105), (z * 0.112, -0.13 - 0.075 * q), (z * 0.135, -0.05)]), "#F59AA8" if who == "cat" else ink)
    if who == "cat":
        put(H_([(0, -0.135), (0.1, -0.115), (0.16, -0.02), (0.13, 0.075), (0.05, 0.13), (-0.05, 0.13), (-0.13, 0.075), (-0.16, -0.02), (-0.1, -0.115)]), fur)
        for z in (-1, 0, 1):
            k.put(HL([(z * 0.035, -0.128 + 0.008 * abs(z)), (z * 0.026, -0.08)], 0.014, 0), dkf)
        for z in (-1, 1):
            for j in range(2):
                k.put(HP([(z * 0.158, -0.02 + 0.035 * j), (z * 0.105, -0.01 + 0.03 * j), (z * 0.153, 0.0 + 0.035 * j)]), dkf)
        k.put(H_([(0, 0.03), (0.055, 0.04), (0.07, 0.085), (0.03, 0.12), (-0.03, 0.12), (-0.07, 0.085), (-0.055, 0.04)]), pale)
    elif who == "fox":
        Hd = H_([(0, -0.125), (0.09, -0.115), (0.16, -0.02), (0.175, 0.05), (0.09, 0.085), (0.03, 0.15), (-0.03, 0.15), (-0.09, 0.085), (-0.175, 0.05), (-0.16, -0.02), (-0.09, -0.115)])
        put(Hd, fur)
        for z in (-1, 1):
            k.put(_clip(H_([(z * 0.0, 0.16), (z * 0.02, 0.06), (z * 0.09, 0.015), (z * 0.2, 0.03), (z * 0.12, 0.16)]), Hd, AND), WHITE)
    elif who == "rabbit":
        put(H_([(0, -0.12), (0.09, -0.1), (0.135, 0.0), (0.12, 0.08), (0.05, 0.13), (-0.05, 0.13), (-0.12, 0.08), (-0.135, 0.0), (-0.09, -0.1)]), fur)
        k.put(H_([(0, 0.03), (0.055, 0.045), (0.06, 0.085), (0, 0.115), (-0.06, 0.085), (-0.055, 0.045)]), pale)
    else:
        put(H_([(0, -0.13), (0.075, -0.115), (0.11, -0.03), (0.085, 0.04), (0.055, 0.12), (0, 0.155), (-0.055, 0.12), (-0.085, 0.04), (-0.11, -0.03), (-0.075, -0.115)]), fur)
        k.put(H_([(0, -0.12), (0.018, -0.08), (0.022, 0.02), (0.048, 0.1), (0, 0.145), (-0.048, 0.1), (-0.022, 0.02), (-0.018, -0.08)]), pale)
        for z in (-1, 1):
            put(H_([(z * 0.07, -0.115), (z * 0.13, -0.1), (z * 0.17, 0.0), (z * 0.155, 0.1), (z * 0.11, 0.09), (z * 0.1, -0.02)]), dkf)
    # face: half closed eyes with colour on the lid
    ey = -0.005 if who != "hound" else -0.03
    ex = 0.068 if who != "hound" else 0.052
    for z in (-1, 1):
        W_ = H_([(z * (ex - 0.036), ey + 0.012), (z * ex, ey - 0.026), (z * (ex + 0.042), ey - 0.012), (z * (ex + 0.004), ey + 0.024)])
        put(W_, WHITE, 0.8)
        k.put(_clip(HE(z * ex - 0.004, ey + 0.002, 0.019, 0.021), W_, AND), "#2FA06A" if who == "cat" else "#7A4A1E")
        k.put(_clip(HE(z * ex - 0.004, ey + 0.002, 0.009, 0.019), W_, AND), ink)
        k.put(_clip(HP([(z * ex - 0.07, ey - 0.06), (z * ex + 0.07, ey - 0.06), (z * ex + 0.07, ey - 0.006), (z * ex - 0.07, ey - 0.006)]), W_, AND), rays[5])
        k.put(HL([(z * (ex - 0.036), ey + 0.012), (z * ex, ey - 0.027), (z * (ex + 0.058), ey - 0.03)], 0.011), ink)
        for j in range(2):
            k.put(HL([(z * (ex + 0.03 + 0.012 * j), ey - 0.022), (z * (ex + 0.05 + 0.016 * j), ey - 0.045 + 0.008 * j)], 0.006, 0), ink)
        k.put(HE(z * (0.1 if who != "hound" else 0.07), 0.055 if who != "hound" else 0.035, 0.022, 0.014), mix(fur, "#F0405A", 0.35))
    nz = {"cat": 0.052, "fox": 0.135, "rabbit": 0.048, "hound": 0.125}[who]
    k.put(H_([(-0.022, nz - 0.012), (0.022, nz - 0.012), (0.0, nz + 0.014)]), "#E8506A" if who in ("cat", "rabbit") else ink)
    if who in ("cat", "rabbit"):
        k.put(H_([(-0.03, nz + 0.034), (-0.01, nz + 0.024), (0, nz + 0.029), (0.01, nz + 0.024), (0.03, nz + 0.034), (0, nz + 0.05)]), rays[2])
        for z in (-1, 1):
            for j in range(3):
                k.put(HL([(z * 0.05, nz + 0.014 + 0.01 * j), (z * 0.19, nz - 0.012 + 0.026 * j)], 0.0035, 0), ink)
    put(HE(0.135 if who != "hound" else 0.14, 0.085 if who != "hound" else 0.12, 0.02), rays[0], 0.8)        # ear drops
    put(HE(-0.135 if who != "hound" else -0.14, 0.085 if who != "hound" else 0.12, 0.02), rays[0], 0.8)
    # the raised arm, in front
    up = [(-0.14, -0.51), (-0.31, -0.35), (-0.3, -0.52)]
    Sl = L(up[:2] + [(-0.325, -0.42)], 0.12)
    put(L([(-0.318, -0.38), (-0.32, -0.5), (-0.325, -0.6)], 0.078), fur)
    put(Sl, coat[0])
    cloth(Sl)
    put(L([(-0.355, -0.468), (-0.29, -0.458)], 0.032, 0), rays[0], 0.8)
    for z in (-0.026, 0.0, 0.026):
        pass
    put(M([(-0.29, -0.58), (-0.28, -0.64), (-0.31, -0.68), (-0.36, -0.67), (-0.375, -0.62), (-0.355, -0.57)]), fur)
    for z in (-0.02, 0.008):
        k.put(L([(-0.33 + z, -0.672), (-0.332 + z, -0.64)], 0.006, 0), ink)
    seal(doc, W, H)
    nm = {"cat": "Cat", "fox": "Fox", "rabbit": "Rabbit", "hound": "Greyhound"}[who]
    title = "Elegant %s In Patterned Dress On Sofa With Cushions And Rainbow Rays, Seventies Fashion Pop Illustration" % nm
    return doc, _out("lounge_pets", "Seventies Fashion %s" % nm, title, ["Elegant %s Fashion Art" % nm, "Rainbow Rays Seventies Poster", "Fashion Animal Illustration"], "A %s in a swirling dress sits among patterned cushions while rainbow rays shoot from its paw." % nm.lower(),
                     [nm.lower(), "fashion", "1970s", "rainbow", "sofa", "cushions", "elegant", "pop art", "dress", "animal", "retro", "glamour", "paisley"], [wall, coat[0], rays[1], rays[3]], wall)


# ---------------------------------------------------------------- glowing blocks
#        page, line, warm, cool, deep, extra
GLOW = [("#000000", "#FFFFFF", "#FFC21E", "#1E9AF0", "#2A3FC0", "#6FE8C8"), ("#12062A", "#FFFFFF", "#FF8A4A", "#D63AC8", "#4A1FB0", "#FFD86A"), ("#021A1C", "#F4FFF8", "#F4E04A", "#1FB89A", "#0F5A8A", "#FF8F7A"), ("#FFFFFF", "#141034", "#FFB03A", "#F0508A", "#4A3FD0", "#5AD8E0"), ("#0A1030", "#FFFFFF", "#7AF0D0", "#3F6FF0", "#7A2FC0", "#FF9AC8"), ("#FFE9D2", "#2A1024", "#FFD04A", "#FF6A4A", "#A82F7A", "#3FB8C0")]


def _glow(rng, k, I, cols):
    """Solids with glowing gradients on the isometric grid I -> their drawing functions by name."""
    bg, ink, warm, cool, deep, extra = cols
    F = I.face
    ch = rng.choice
    TOP = [[mix(warm, WHITE, 0.45), warm], [extra, mix(extra, WHITE, 0.4)], [mix(cool, WHITE, 0.55), cool], [warm, extra], [mix(extra, WHITE, 0.5), cool]]
    LEFT = [[cool, extra], [warm, cool], [extra, cool], [cool, deep]]
    RIGHT = [[deep, cool], [cool, deep], [deep, mix(deep, bg, 0.35)]]
    if luminance(bg) > 0.5:
        RIGHT[2] = [deep, mix(deep, cool, 0.4)]

    def block(x, y, z, w, d, h, sk=None):
        a, b, c = sk or (ch(LEFT), ch(RIGHT), ch(TOP))
        F([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], a)
        F([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], b)
        F([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], c)
        return a, b, c

    def outline(P, c, side=True):
        k.put(_off(P, I.lw * k.U / 2, pc.JT_ROUND), ink)
        k.put(P, c, side=side)

    def ball(x, y, z, r, c=None):
        """A ball that rests on height z."""
        u, v = I.p(x, y, z + r * 0.86)
        R = r * I.s
        B = k.ell(u, v, R)
        c = c or ch([[mix(warm, WHITE, 0.5), warm, cool], [mix(extra, WHITE, 0.5), extra, deep], [mix(cool, WHITE, 0.5), cool, deep]])
        outline(B, c, False)
        t = rng.randrange(4)
        if t == 0:                                                            # wavy lines
            for j in range(-2, 3):
                k.put(_clip(pen(k, [(u - R + 2 * R * i / 40, v + j * R * 0.36 + R * 0.08 * math.sin(i * 0.5 + j)) for i in range(41)], I.lw), B, AND), ink)
        elif t == 1:
            for j in range(-2, 3):
                k.put(pen(k, [(u + R * math.cos(math.asin(j / 3)) * math.cos(TAU * i / 60) * 0 + R * j / 3 * 0 + R * (j / 2.6) * math.cos(math.pi * i / 40 - math.pi / 2), v + R * math.sin(math.pi * i / 40 - math.pi / 2)) for i in range(41)], I.lw), ink)

    def tube(x, y, z, r, h, r2=None, c=None):
        """An upright round body, as one shape with a gradient across."""
        r2 = r if r2 is None else r2
        A, B = [I.p(*q) for q in I.ring((x, y, z), r, "z", 60)], [I.p(*q) for q in I.ring((x, y, z + h), max(r2, 0.001), "z", 60)]
        S = _merge([q if pc.Orientation(q) else q[::-1] for q in k.poly(A) + (k.poly(B) if r2 > 0.01 else []) + [t for i in range(60) for t in k.poly([A[i], A[(i + 1) % 60], B[(i + 1) % 60], B[i]])]])
        outline(S, c or ch([[mix(warm, WHITE, 0.3), extra, cool, deep], [mix(cool, WHITE, 0.6), cool, deep], [extra, cool, mix(warm, WHITE, 0.1), deep]]))
        if r2 > 0.05:
            outline(k.poly(B), ch(TOP))

    def vase(x, y, z, r, h):
        Pf = [(0.0, 0.5), (0.12, 0.62), (0.3, 0.92), (0.5, 1.0), (0.7, 0.72), (0.84, 0.42), (0.93, 0.46), (1.0, 0.66)]
        u, v = I.p(x, y, z)
        L_ = smooth([(q, t) for t, q in Pf], False, 10)
        S = [(u + q * r * I.s * 1.2, v - t * h * I.s) for q, t in L_]
        T = [(u - q * r * I.s * 1.2, v - t * h * I.s) for q, t in reversed(L_)]
        base = k.ell(u, v, 0.5 * r * I.s * 1.2, 0.25 * r * I.s * 1.2)
        B = _merge([q if pc.Orientation(q) else q[::-1] for q in k.poly(S + T) + base])
        outline(B, [mix(extra, WHITE, 0.5), warm, cool])
        for j in range(3):
            y0 = v - h * I.s * (0.3 + 0.16 * j)
            k.put(_clip(pen(k, [(u - r * I.s * 1.3 + 2.6 * r * I.s * i / 40, y0 + 0.05 * I.s * math.sin(i * 0.7 + j) + 0.05 * I.s * math.cos((i - 20) / 20 * 1.5)) for i in range(41)], I.lw), B, AND), ink)
        outline(k.ell(u, v - h * I.s, 0.66 * r * I.s * 1.2, 0.33 * r * I.s * 1.2), [deep, cool])

    def pyramid(x, y, z, w, h):
        t = (x + w / 2, y + w / 2, z + h)
        F([(x, y + w, z), (x + w, y + w, z), t], ch(LEFT))
        F([(x + w, y, z), (x + w, y + w, z), t], ch(RIGHT))

    def stairs(x, y, z, w, d, h, n_=4):
        sk = (ch(LEFT), ch(RIGHT), ch(TOP))
        for i in range(n_):                                                   # steps climb towards the back
            y0, y1 = y + d * (n_ - 1 - i) / n_, y + d * (n_ - i) / n_
            del y1
            block(x, y, z + h * i / n_, w, y0 + d / n_ - y, h / n_, sk)

    def arch(x, y, z, w, d, h):
        """A gate, open to the left viewer."""
        r = w * 0.32
        c = x + w / 2
        zc = z + h - w * 0.5
        sk = ch(LEFT), ch(RIGHT), ch(TOP)
        # inside of the opening first
        F([(c - r, y + d, z), (c - r, y, z), (c - r, y, zc), (c - r, y + d, zc)], [deep, cool])
        F([(c - r, y, z), (c + r, y, z), (c + r, y + d, z), (c - r, y + d, z)], [deep, mix(deep, bg, 0.4)])
        O = [(c - r, y + d, z), (c - r, y + d, zc)] + [(c - r * math.cos(math.pi * i / 30), y + d, zc + r * math.sin(math.pi * i / 30)) for i in range(31)] + [(c + r, y + d, zc), (c + r, y + d, z)]
        Bk = [(c - r * math.cos(math.pi * i / 30), y, zc + r * math.sin(math.pi * i / 30)) for i in range(31)]
        hole = k.poly([I.p(*q) for q in O])
        k.put(hole, [mix(deep, bg, 0.5), deep])
        Z = _clip(k.poly([I.p(*q) for q in Bk] + [I.p(c + r, y, z), I.p(c - r, y, z)]), hole, AND)
        if Z:
            k.put(Z, bg)
            k.put(_clip(pen(k, [I.p(*q) for q in [(c - r, y, z)] + Bk + [(c + r, y, z)]], I.lw), hole, AND), ink)
        S = _clip(k.poly([I.p(x, y + d, z), I.p(x + w, y + d, z), I.p(x + w, y + d, z + h), I.p(x, y + d, z + h)]), hole, SUB)
        outline_ = _clip(_off(S, I.lw * k.U / 2, pc.JT_MITER), S, SUB)
        k.put(S, sk[0])
        k.put(outline_, ink)
        F([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], sk[1])
        F([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], sk[2])
        for q in (0.16,):
            k.put(_clip(pen(k, [I.p(c - (r + q * w * 0.6) * math.cos(math.pi * i / 30), y + d, zc + (r + q * w * 0.6) * math.sin(math.pi * i / 30)) for i in range(31)], I.lw), S, AND), ink)

    def eye(x, y, z, r):
        """A round eye on a foot, looking to the left viewer."""
        u, v = I.p(x, y, z + r)
        for q, c in ((1.0, [mix(cool, WHITE, 0.75), WHITE, mix(warm, WHITE, 0.6)]), (0.62, [cool, extra, warm]), (0.32, [ink if luminance(ink) < 0.3 else bg] * 2)):
            outline(k.ell(u - (1 - q) * 0.12 * r * I.s * I.way, v, q * r * I.s), c, False)
        k.put(k.ell(u - 0.42 * r * I.s, v - 0.42 * r * I.s, 0.17 * r * I.s), WHITE)

    def ring(x, y, z, r):
        """A ring that stands on its edge, open to the left viewer."""
        t, d = 0.3 * r, 0.26
        c = (x, y, z + r)
        A, B = I.ring((c[0], c[1] + d, c[2]), r, "y", 80), I.ring((c[0], c[1] + d, c[2]), r - t, "y", 80)
        A2, B2 = I.ring(c, r, "y", 80), I.ring(c, r - t, "y", 80)
        q = lambda R: k.poly([I.p(*p) for p in R])
        side = _merge([z_ if pc.Orientation(z_) else z_[::-1] for i in range(80) for z_ in k.poly([I.p(*A[i]), I.p(*A[(i + 1) % 80]), I.p(*A2[(i + 1) % 80]), I.p(*A2[i])])] + q(A2) + q(A))
        inner = _clip(q(B), q(B2), AND)
        outline(_clip(side, inner, SUB), [deep, cool])
        W_ = _clip(q(B), inner, SUB)
        k.put(W_, [cool, deep])
        k.put(_clip(_off(inner, I.lw * k.U / 2, pc.JT_ROUND), _merge(inner), SUB), ink)
        Fr = _clip(q(A), q(B), SUB)
        k.put(_clip(_off(Fr, I.lw * k.U / 2, pc.JT_ROUND), Fr, SUB), ink)
        k.put(Fr, [warm, extra, cool])

    def slats(x, y, z, w, h):
        for i in range(4):
            block(x, y, z + h * i / 4, w, w, h / 4 * 0.62)
            if i < 3:
                block(x + w * 0.2, y + w * 0.2, z + h * (i / 4 + 0.155), w * 0.6, w * 0.6, h * 0.095)
    return dict(locals())


def gradient_pile(rng, W, H, pal=None):
    bg, ink, warm, cool, deep, extra = _colors(rng, GLOW)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    n = 5 if X < 1.2 else 6
    nx, ny = (n, n) if X < 1.2 else (n + 1, n + 1)
    hmax = 4.6 if Y < 1.3 else 8.0
    s = min(X * 0.94 / ((nx + ny) * C30), Y * 0.93 / ((nx + ny) / 2 + hmax * 0.72 + 0.7))
    I = Iso(k, X / 2, Y / 2 - ((nx + ny) / 2 + 0.6 - hmax * 0.72) * s / 2, s, ink, 0.0026)
    I.way = rng.choice([1, -1])
    from types import SimpleNamespace
    G_ = SimpleNamespace(**_glow(rng, k, I, (bg, ink, warm, cool, deep, extra)))
    F, ch, block, ball, tube, vase, pyramid, stairs, arch, eye, ring, slats = (getattr(G_, q) for q in ("F", "ch", "block", "ball", "tube", "vase", "pyramid", "stairs", "arch", "eye", "ring", "slats"))
    # ------------------------------------------------ a plate, then plots filled from the back with lower things in front
    def plate():
        block(-0.25, -0.25, -0.55, nx + 0.5, ny + 0.5, 0.55, ([cool, mix(cool, WHITE, 0.5), cool], [deep, cool], [mix(cool, WHITE, 0.25), cool, deep]))
        for i in range(1, nx):                                                # a fine grid on the plate
            I.line([(i, 0, 0), (i, ny, 0)], 0.35)
        for j in range(1, ny):
            I.line([(0, j, 0), (nx, j, 0)], 0.35)
    I.add((-0.25, -0.25, -0.55, nx + 0.25, ny + 0.25, 0.0), plate)
    free = {(i, j) for i in range(nx) for j in range(ny)}
    last = [None]
    q_ = [(i, j) for i in range(nx) for j in range(ny)]
    q_.sort(key=lambda t: (t[0] + t[1], rng.random()))
    for i, j in q_:
        if (i, j) not in free:
            continue
        depth = (i + j) / (nx + ny - 2)                                       # 0 back, 1 front
        cap = hmax * (1 - depth) ** 0.85 + 0.5
        if rng.random() < 0.1 + 0.12 * depth:
            free.discard((i, j))
            continue
        w = 2 if rng.random() < 0.4 and (i + 1, j) in free and i + 1 < nx else 1
        d = 2 if rng.random() < 0.35 and all((i + a, j + 1) in free for a in range(w)) else 1
        for a in range(w):
            for b in range(d):
                free.discard((i + a, j + b))
        x, y, w0, d0 = i + 0.07, j + 0.07, w - 0.14, d - 0.14
        z = 0.0
        if cap > 1.2:                                                         # a body, sometimes in two steps
            h = cap * rng.uniform(0.35, 0.72)
            kind = "tube" if w == d == 1 and rng.random() < 0.3 else "slats" if w == d == 1 and rng.random() < 0.18 else "block"
            if kind == "tube":
                I.add((x, y, z, x + w0, y + d0, z + h), lambda a=(x + w0 / 2, y + d0 / 2, z, w0 / 2, h): tube(*a))
            elif kind == "slats":
                I.add((x, y, z, x + w0, y + d0, z + h), lambda a=(x, y, z, w0, h): slats(*a))
            else:
                def bl(a=(x, y, z, w0, d0, h), q=rng.random(), t=rng.randrange(5)):
                    block(*a)
                    x, y, z, w0, d0, h = a
                    if q < 0.6:                                               # windows, lines or a disc on the side
                        Y1 = y + d0
                        if t == 0:
                            for r in range(max(2, int(h / 0.32)) - 1):
                                I.line([(x + 0.1, Y1, z + 0.32 * (r + 1)), (x + w0 - 0.1, Y1, z + 0.32 * (r + 1))], 1.0)
                        elif t == 1 and h > 0.8:
                            F([(x + w0 / 2 + 0.28 * math.cos(TAU * e / 50), Y1, z + h - 0.45 + 0.28 * math.sin(TAU * e / 50)) for e in range(50)], [warm, extra])
                        elif t == 2 and h > 0.8:
                            for e in range(int(w0 / 0.42)):
                                X0 = x + 0.13 + 0.42 * e
                                F([(X0, Y1, z + h - 0.62), (X0 + 0.26, Y1, z + h - 0.62), (X0 + 0.26, Y1, z + h - 0.16), (X0, Y1, z + h - 0.16)], [mix(warm, WHITE, 0.3), warm])
                        elif t == 3:
                            for e in range(int(d0 / 0.24)):
                                I.line([(x + w0, y + 0.13 + 0.24 * e, z + 0.1), (x + w0, y + 0.13 + 0.24 * e, z + h - 0.1)], 1.0)
                I.add((x, y, z, x + w0, y + d0, z + h), bl)
            z = h
        # what stands on it
        r_ = min(w0, d0) / 2
        mx, my = x + w0 / 2, y + d0 / 2
        opts = ["ball", "vase", "pyramid", "tube", "cone", "eye", "stairs", "arch", "ring", "low"]
        if w * d == 1:
            opts = ["ball", "vase", "pyramid", "cone", "tube", "stairs", "eye", "low", "ring"]
        t = ch([o for o in opts if o not in last[-4:]])
        last.append(t)
        lim = max(0.8, min(1.9, cap - z + 0.4))
        if t == "ball":
            I.add((mx - r_, my - r_, z, mx + r_, my + r_, z + 2 * r_), lambda a=(mx, my, z, r_ * 0.92): ball(*a))
        elif t == "vase":
            h = min(1.7, lim * 1.1)
            I.add((mx - r_, my - r_, z, mx + r_, my + r_, z + h), lambda a=(mx, my, z, r_ * 0.9, h): vase(*a))
        elif t == "pyramid":
            h = min(1.4, lim) * (1.2 if r_ > 0.6 else 1)
            I.add((mx - r_, my - r_, z, mx + r_, my + r_, z + h), lambda a=(mx - r_, my - r_, z, 2 * r_, h): pyramid(*a))
        elif t in ("tube", "cone"):
            h = min(1.3, lim)
            I.add((mx - r_, my - r_, z, mx + r_, my + r_, z + h), lambda a=(mx, my, z, r_, h, 0.0 if t == "cone" else r_ * 0.7): tube(*a))
        elif t == "eye":
            def ey(a=(mx, my, z, r_)):
                tube(a[0], a[1], a[2], a[3] * 0.55, 0.16)
                eye(a[0], a[1], a[2] + 0.1, a[3] * 0.95)
            I.add((mx - r_, my - r_, z, mx + r_, my + r_, z + 0.1 + 2 * r_), ey)
        elif t == "stairs":
            h = min(1.1, lim)
            I.add((x, y, z, x + w0, y + d0, z + h), lambda a=(x, y, z, w0, d0, h, 4 if d == 1 else 6): stairs(*a))
        elif t == "arch":
            aw = w0 if w == 2 else w0
            h = max(aw * 0.95, min(1.8, lim))
            I.add((x, y, z, x + w0, y + d0, z + h), lambda a=(x, y, z, w0, d0, h): arch(*a))
        elif t == "ring":
            I.add((mx - r_, my - 0.14, z, mx + r_, my + 0.14, z + 2 * r_), lambda a=(mx, my - 0.13, z, r_): ring(*a))
        else:
            h = min(0.7, lim)

            def low(a=(x, y, z, w0, d0, h), b=(mx, my, r_)):
                block(*a)
                x, y, z, w0, d0, h = a
                F([(x + 0.16, y + 0.16, z + h), (x + w0 - 0.16, y + 0.16, z + h), (x + w0 - 0.16, y + d0 - 0.16, z + h), (x + 0.16, y + d0 - 0.16, z + h)], [deep, cool])
            I.add((x, y, z, x + w0, y + d0, z + h), low)
    I.flush()
    seal(doc, W, H)
    nm = {"#FFC21E": "Blue And Yellow", "#FF8A4A": "Violet And Orange", "#F4E04A": "Green And Yellow", "#FFB03A": "Pink And Orange", "#7AF0D0": "Blue And Mint", "#FFD04A": "Red And Yellow"}[warm]
    title = "Isometric Geometric Shapes With %s Gradients, Blocks, Arches, Balls And Stairs, Abstract Surreal Structure With Line Art" % nm
    return doc, _out("gradient_pile", "%s Gradient Structure" % nm, title, ["Isometric Abstract Structure", "Gradient Geometric Shapes", "Surreal Line Art City"], "Blocks, arches, stairs, vases and balls in glowing gradients stand close together on a plate.",
                     ["isometric", "gradient", "geometric", "abstract", "blocks", "arches", "stairs", "surreal", "shapes", "3d", "line art", "futuristic", "eye"], [warm, cool, deep, extra], bg)


# ---------------------------------------------------------------- comic burst
#        rays, burst, core, line
POP = [(["#19B4D8", "#FFE81E", "#1E48A8", "#F0147E", "#48C4CE", "#F99A1E"], ["#D0187A", "#F99A1E", "#FFE81E"], "#2A0A2E"), (["#7A2FD0", "#FF4FA0", "#FFD02E", "#3FD0C0", "#5A48E0", "#FF8A3A"], ["#19C0B0", "#FFE23A", "#FF4F7A"], "#160A34"), (["#F0382E", "#FFD02E", "#FF7A2E", "#FFF0C8", "#D01E4E", "#F9A83A"], ["#1E78C8", "#5AD0E8", "#FFE84A"], "#2A0E14"),
       (["#2FB86A", "#FFE84A", "#128A7A", "#B4E04A", "#1E5AA8", "#FF9A3A"], ["#F0386A", "#FF9A4A", "#FFF07A"], "#0A2028"), (["#FF9AC0", "#FFE89A", "#8AD8F0", "#FFFFFF", "#B49AF0", "#FFB88A"], ["#F0488A", "#FFD84A", "#FFFFFF"], "#2E1440")]


def pop_burst(rng, W, H, pal=None):
    rays, burst, ink = _colors(rng, POP)
    doc, k, X, Y, m = _start(W, H, rays[0], ink)
    v = rng.uniform
    cx, cy = X / 2, Y / 2
    lw = 0.0042

    def put(R, c, w=1.0):
        if R:
            k.put(_off(R, lw * w * k.U, pc.JT_MITER), ink)
            k.put(R, c)
    # rays of uneven width, no two alike side by side
    a, A = v(0, 1), []
    while a < TAU:
        A.append(a)
        a += rng.choice([0.07, 0.11, 0.16, 0.2])
    t0 = A[0]
    A = [t0 + (q - t0) * TAU / (a - t0) for q in A]
    last, pts = [None, None], (lambda q, r: (cx + r * math.cos(q), cy + r * math.sin(q)))
    first = None
    Rays = []
    for i, q in enumerate(A):
        q1 = A[i + 1] if i + 1 < len(A) else A[0] + TAU
        c = rng.choice([z for z in rays if z not in last[-2:] and not (i == len(A) - 1 and z == first)])
        first = first or c
        last.append(c)
        R = k.poly([(cx, cy), pts(q, 3), pts(q1, 3)])
        k.put(R, c)
        Rays.append((q, q1, c))
        if q1 - q > 0.1 and rng.random() < 0.55:                              # a lighter strip within
            k.put(k.poly([(cx, cy), pts(q + (q1 - q) * 0.12, 3), pts(q + (q1 - q) * 0.36, 3)]), mix(c, WHITE, 0.3))
    # dots that grow towards the corners, on every other ray
    g = 0.021
    for i, (q, q1, c) in enumerate(Rays):
        if i % 2 and q1 - q > 0.09:
            Wd = k.poly([(cx, cy), pts(q, 3), pts(q1, 3)])
            Z = []
            r0 = 0.42
            r = r0
            while r < math.hypot(X, Y) / 2 + 0.05:
                n = max(1, int((q1 - q) * r / g))
                for j in range(-1, n + 1):
                    t = q + (q1 - q) * (j + 0.5 + (0.5 if int(r / g) % 2 else 0)) / n
                    x, y = pts(t, r)
                    if -0.02 < x < X + 0.02 and -0.02 < y < Y + 0.02:
                        Z += k.ell(x, y, min(0.46 * g, 0.0015 + 0.022 * (r - r0)))
                r += g * 0.87
            Z = _clip(Z, Wd, AND) if Z else None
            if Z:
                k.put(Z, mix(c, ink, 0.45) if luminance(c) > 0.35 else mix(c, WHITE, 0.45))
    for q, _q1, _c in Rays:
        k.put(k.poly([(cx, cy), pts(q - 0.0022, 3), pts(q + 0.0022, 3)]), ink)
    # flying things
    R0 = min(0.42, X * 0.4)
    sp = []
    tries = 0
    want = int(20 * X * Y) + 8
    while len(sp) < want and tries < 900:
        tries += 1
        x, y, r = v(0.03, X - 0.03), v(0.03, Y - 0.03), rng.choice([0.014, 0.02, 0.034, 0.046])
        if math.hypot(x - cx, y - cy) > R0 * 1.12 + r and all(math.hypot(x - p, y - q) > r + t + 0.025 for p, q, t in sp):
            sp.append((x, y, r))
    for x, y, r in sp:
        t = math.atan2(y - cy, x - cx)
        c = rng.choice(burst + rays[1:4])
        if r > 0.03 and rng.random() < 0.72:                                  # a star with thickness
            S = _star(0, 0, r, 5, 0.48, v(0, 6))
            B = k.poly([(x + p + math.cos(t) * -0.012, y + q + math.sin(t) * -0.012) for p, q in S])
            put(B, mix(c, ink, 0.45))
            put(k.poly([(x + p, y + q) for p, q in S]), "#FFE23A" if c in rays[:1] else c)
            k.put(k.poly([(x + p * 0.45, y + q * 0.45) for p, q in S]), mix(c, WHITE, 0.5))
        elif r > 0.018:                                                       # a shard that flies outwards
            Q = _rot([(-r * 1.2, 0), (-r * 0.1, -r * 0.55), (r * 1.5, -r * 0.1), (r * 0.2, r * 0.6)], t)
            put(k.poly([(x + p, y + q) for p, q in Q]), c)
            Q = _rot([(-r * 1.2, 0), (r * 1.5, -r * 0.1), (r * 0.2, r * 0.6)], t)
            k.put(k.poly([(x + p, y + q) for p, q in Q]), mix(c, ink, 0.3))
        else:
            put(k.ell(x, y, r * 0.6), c, 0.8)
    # the burst itself: spiky plates over each other, with a deep shadow
    n = rng.choice([12, 14, 16])
    J = [v(0.86, 1.14) for _ in range(n)]
    t1 = v(0, 1)

    def spike(q, inner, dx=0.0, dy=0.0, sharp=1.0):
        R = []
        for i in range(n * 2):
            a = t1 + math.pi * i / n
            r = R0 * q * (J[i // 2] if i % 2 == 0 else inner)
            R.append((cx + dx + r * math.cos(a) * min(1.18, max(1, X * 0.8)), cy + dy + r * math.sin(a)))
        return k.poly(R)
    c1, c2, c3 = burst
    k.put(spike(1.1, 0.64, 0.014, 0.022), ink)
    put(spike(1.05, 0.66), mix(c1, ink, 0.42))
    put(spike(0.98, 0.64), c1)
    B = spike(0.98, 0.64)
    S = _clip(B, spike(0.98, 0.64, -0.014, -0.018), SUB)
    if S:
        k.put(S, mix(c1, ink, 0.26))
    # confetti dots in the plate
    Z, tries = [], 0
    In = spike(0.8, 0.62)
    while len(Z) < 26 and tries < 400:
        tries += 1
        a, r, q = v(0, TAU), v(0.56, 0.8) * R0 * 0.9, v(0.005, 0.014)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if all(math.hypot(x - p, y - w) > q + t + 0.008 for p, w, t in Z):
            Z.append((x, y, q))
    for x, y, q in Z:
        D = k.ell(x, y, q)
        E = _clip(D, In, AND)
        if E and abs(sum(pc.Area(r) for r in E)) > 0.97 * abs(sum(pc.Area(r) for r in D)):
            k.put(E, rng.choice([mix(c1, WHITE, 0.6), c2, c3]))
    # the thing in the middle
    what = rng.choice(["star", "bolt", "heart", "crown", "star", "eye", "diamond"])
    q = R0 * 0.62
    T = lambda pts: k.poly([(cx + a * q, cy + b * q) for a, b in pts])
    e = 0.062
    shapes = {"star": _star(0, 0.06, 1.0, 5, 0.5), "bolt": [(0.22, -1.0), (-0.62, 0.12), (-0.08, 0.12), (-0.3, 1.0), (0.64, -0.24), (0.1, -0.24), (0.5, -1.0)], "heart": [(e * 15 * math.sin(t) ** 3, 0.0 - e * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 120 for i in range(120))],
              "crown": [(-0.8, 0.55), (-0.95, -0.42), (-0.45, 0.0), (0, -0.75), (0.45, 0.0), (0.95, -0.42), (0.8, 0.55)], "diamond": [(-0.5, -0.6), (0.5, -0.6), (0.95, -0.12), (0, 0.9), (-0.95, -0.12)], "eye": smooth([(-1.0, 0), (-0.5, -0.45), (0, -0.6), (0.5, -0.45), (1.0, 0)], False, 14) + smooth([(1.0, 0), (0.5, 0.42), (0, 0.55), (-0.5, 0.42), (-1.0, 0)], False, 14)[1:-1]}
    Sh = shapes[what]
    C = T(Sh)
    jt = pc.JT_ROUND if what == "heart" else pc.JT_MITER
    k.put(_off(C, 0.05 * k.U, jt), ink)
    if what in ("heart", "star", "diamond") and c3 == "#FFFFFF":
        c3 = "#FF5A78"
    k.put(_off(C, 0.043 * k.U, jt), mix(c2, ink, 0.12))
    k.put(_off(C, 0.026 * k.U, jt), c2)
    k.put(_off(C, lw * 1.3 * k.U, jt), ink)
    k.put(C, c3)
    if what in ("star", "bolt", "heart", "crown"):                            # one side in shade
        k.put(_clip(C, T([(a + 0.07, b + 0.09) for a, b in Sh]), SUB), mix(c3, WHITE, 0.6))
        k.put(_clip(C, T([(a - 0.08, b - 0.1) for a, b in Sh]), SUB), mix(c3, c2, 0.55))
    if what == "crown":
        for a, b in ((-0.95, -0.42), (0, -0.75), (0.95, -0.42)):
            put(k.ell(cx + a * q, cy + (b - 0.06) * q, 0.11 * q), c2)
        for i, a in enumerate((-0.5, 0, 0.5)):
            put(k.poly([(cx + (a + p) * q, cy + (0.3 + w) * q) for p, w in ((0, -0.14), (0.11, 0), (0, 0.14), (-0.11, 0))]), rays[i], 0.8)
        put(T([(-0.8, 0.5), (0.8, 0.5), (0.78, 0.66), (-0.78, 0.66)]), c2, 0.8)
    elif what == "diamond":
        for R, c in (([(-0.5, -0.6), (-0.95, -0.12), (-0.4, -0.12)], mix(c2, WHITE, 0.45)), ([(-0.5, -0.6), (0, -0.6), (-0.4, -0.12)], WHITE), ([(0, -0.6), (0.4, -0.12), (-0.4, -0.12)], mix(rays[0], WHITE, 0.5)), ([(0, -0.6), (0.5, -0.6), (0.4, -0.12)], mix(c3, WHITE, 0.5)), ([(0.5, -0.6), (0.95, -0.12), (0.4, -0.12)], rays[0]), ([(-0.95, -0.12), (-0.4, -0.12), (0, 0.9)], c3), ([(-0.4, -0.12), (0.4, -0.12), (0, 0.9)], mix(rays[0], WHITE, 0.25)), ([(0.4, -0.12), (0.95, -0.12), (0, 0.9)], mix(rays[0], ink, 0.35))):
            put(T(R), c, 0.55)
    elif what == "eye":
        k.put(C, WHITE)
        for r, c in ((0.44, rays[0]), (0.36, mix(rays[0], ink, 0.4)), (0.22, ink)):
            put(_clip(k.ell(cx, cy - 0.02 * q, r * q), C, AND), c, 0.6)
        for i in range(12):
            a = TAU * i / 12
            k.put(k.poly([(cx + 0.24 * q * math.cos(a), cy - 0.02 * q + 0.24 * q * math.sin(a)), (cx + 0.35 * q * math.cos(a - 0.07), cy - 0.02 * q + 0.35 * q * math.sin(a - 0.07)), (cx + 0.35 * q * math.cos(a + 0.07), cy - 0.02 * q + 0.35 * q * math.sin(a + 0.07))]), c3)
        k.put(k.ell(cx - 0.12 * q, cy - 0.16 * q, 0.1 * q), WHITE)
    seal(doc, W, H)
    nm = {"star": "Star", "bolt": "Lightning Bolt", "heart": "Heart", "crown": "Crown", "eye": "Eye", "diamond": "Diamond"}[what]
    title = "Comic Explosion With %s, Bright Sunburst Rays, Halftone Dots And Flying Stars, Pop Art Background" % nm
    return doc, _out("pop_burst", "Pop Art Burst With %s" % nm, title, ["Comic Burst Background", "Pop Art Explosion", "Retro Sunburst With %s" % nm], "A spiky comic burst with a %s in the middle throws out bright rays, stars and dots." % nm.lower(),
                     ["comic", "burst", "explosion", "pop art", "sunburst", "rays", "halftone", nm.lower(), "stars", "background", "retro", "bang", "bright"], [*burst, rays[0]], rays[0])


STYLES = {"facet_pets": "Animal portraits in bright facets", "lounge_pets": "Seventies fashion animals with rainbow rays", "gradient_pile": "Glowing gradient blocks (isometric)", "pop_burst": "Comic burst with rays and stars"}
GENERATORS = {k: globals()[k] for k in STYLES}
