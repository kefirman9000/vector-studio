"""Blocks, tunnels and collage (own designs):
  sign_cubes    - cubes with one loud flat sign on every face
  grain_forms   - a collage of squares, bars and discs in neon and grey, faded with square grain
  holo_blocks   - isometric blocks with round holes, every face a flowing blend like foil
  nineties_wall - a wall of colour blocks, checkers, speckles, arcs and squiggles
  tri_tunnel    - frames of triangles running down a corridor
  mosaic_city   - flat bright towers whose windows are little colour charts
  stripe_shards - sharp triangles filled with stripes that run on over each other
  toy_machine   - blocks packed with ridges, balls, buttons and tiles, like a giant toy
  beam_frame    - beams that turn corners in space, in three tones, seen through a bevelled frame"""
import math

from . import anim
from .core import Doc, Shape, luminance, mix
from .geoart import AND, SUB, _clip, _ell, _out, _page, _polys, _put
from .geoart16 import _colors
from .geoart57 import _fade, blend
from .geoart5 import _letter
from .geoart7 import _ink
from .grain import level, rects
from .overprint import SC, _to_path, _union
from .retro3d import seal

TAU = math.tau
C30 = math.cos(math.pi / 6)


class Face:
    """A flat parallelogram on the page with its own coordinates, 0 to 1 both ways."""

    def __init__(o, doc, layer, p, a, b, page):
        o.d, o.layer, o.p, o.a, o.b = doc, layer, p, a, b
        o.P = _clip(_polys([[o.at(0, 0), o.at(1, 0), o.at(1, 1), o.at(0, 1)]]), page, AND)

    def at(o, u, w):
        return o.p[0] + o.a[0] * u + o.b[0] * w, o.p[1] + o.a[1] * u + o.b[1] * w

    def put(o, R, c, cut=True):
        """Rings in face coordinates (None before a hole)."""
        Q = _polys([[o.at(*q) for q in r] if r else None for r in R])
        Q = _clip(Q, o.P, AND) if cut else Q
        _put(o.d, o.layer, Q, c)

    def fill(o, c):
        _put(o.d, o.layer, o.P, c)

    def box(o, u0, w0, u1, w1, c):
        o.put([[(u0, w0), (u1, w0), (u1, w1), (u0, w1)]], c)

    def disc(o, u, w, r, c, r2=None):
        o.put([_ell(u, w, r, r2 or r, n=72)], c)


def _cube_faces(doc, layer, x, y, dx, dy, dz, u, page):
    """The three faces of a block; x, y is its lowest corner on the page. Top, left, right: u runs right, w runs down."""
    X, Y = (C30 * u, -0.5 * u), (-C30 * u, -0.5 * u)                          # to the back right, to the back left
    a, b, h = (X[0] * dx, X[1] * dx), (Y[0] * dy, Y[1] * dy), dz * u
    left = Face(doc, layer, (x + b[0], y + b[1] - h), (-b[0], -b[1]), (0, h), page)
    right = Face(doc, layer, (x, y - h), a, (0, h), page)
    top = Face(doc, layer, (x + b[0], y + b[1] - h), a, (-b[0], -b[1]), page)
    return top, left, right


# ---------------------------------------------------------------- cubes with signs
SIGN = [("#0000FF", ["#33990A", "#FF00FF", "#FFFFFF", "#000000", "#FF0000", "#FF66FF"]), ("#FFE600", ["#FF2A2A", "#1E46FF", "#FFFFFF", "#0A0A0A", "#00B46E", "#FF9AD2"]), ("#FF3C14", ["#0A0A0A", "#FFF0DC", "#00A0A0", "#FFC800", "#3C1EC8", "#FFFFFF"]),
        ("#0A0A0A", ["#00E678", "#FF5AC8", "#FFFFFF", "#5A28FF", "#FFE600", "#FF4614"]), ("#F5F0E6", ["#E6321E", "#141414", "#2850DC", "#FFBE00", "#0A8C5A", "#FF96B4"]), ("#FF7AC6", ["#1428C8", "#FFFFFF", "#FF3214", "#0A0A0A", "#FFDC00", "#00B4A0"])]


def _sign(rng, f, C, kind, used=()):
    """One flat sign on a face."""
    ch, v = rng.choice, rng.uniform
    L = C[:]
    rng.shuffle(L)
    L.sort(key=lambda c: c in used)                                           # no two sides of a cube on the same colour
    bg, L = L[0], L[1:]
    rng.shuffle(L)
    a, b, c = L[:3]
    f.fill(bg)
    ring = lambda r0, r1, n=96: [_ell(0.5, 0.5, r0, r0, n=n), None, _ell(0.5, 0.5, r1, r1, n=n)]
    if kind == "virus":                                                       # a round body with knobs, all in one line
        n = ch([6, 8, 10])
        P = []
        for i in range(420):
            t = TAU * i / 420
            q = 0.5 + 0.5 * math.cos(n * t)
            P.append((t, 0.27 + 0.18 * q ** 0.8))
        B = [[(0.5 + r * math.cos(t), 0.5 + r * math.sin(t)) for t, r in P]]
        B += [_ell(0.5 + 0.405 * math.cos(TAU * i / n), 0.5 + 0.405 * math.sin(TAU * i / n), 0.068, 0.068, n=40) for i in range(n)]
        for q in B:
            f.put([q], a)
        f.disc(0.5, 0.5, 0.2, b)
    elif kind == "target":
        f.disc(0.5, 0.5, 0.5, a)
        n = ch([3, 4, 5])
        R = v(0.26, 0.42)
        for i in range(n):
            f.disc(0.5, 0.5, R * (1 - i / n), [b, c][i % 2])
    elif kind == "letter":
        t = ch(list("AEFGHKNPSXYZ25678&?!"))
        P = _letter(t, "montserrat_bold")[0]
        xs, ys = [p[0] / SC for r in P for p in r], [p[1] / SC for r in P for p in r]
        k = 0.5 / max(max(xs) - min(xs), max(ys) - min(ys))
        mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        f.put(ring(0.48, 0.385), a)
        Q = [[tuple(int(z * SC) for z in f.at(0.5 + (x / SC - mx) * k, 0.5 + (y / SC - my) * k)) for x, y in r] for r in P]
        _put(f.d, f.layer, _clip(_ink(Q), f.P, AND), a)
    elif kind == "smile":
        f.disc(0.5, 0.5, 0.44, a)
        for x in (0.36, 0.64):
            f.disc(x, 0.4, 0.05, b, 0.095)
        A = [(0.5 + 0.27 * math.cos(t), 0.52 + 0.25 * math.sin(t)) for t in (math.pi * i / 40 for i in range(41))]
        f.put([A + [(0.5 + 0.19 * math.cos(t), 0.52 + 0.165 * math.sin(t)) for t in (math.pi - math.pi * i / 40 for i in range(41))]], b)
    elif kind == "star":
        n = ch([5, 8, 12, 16])
        r = {5: 0.42, 8: 0.6, 12: 0.72, 16: 0.7}[n]
        f.put([[(0.5 + 0.46 * (1 if i % 2 == 0 else r) * math.sin(math.pi * i / n), 0.5 - 0.46 * (1 if i % 2 == 0 else r) * math.cos(math.pi * i / n)) for i in range(2 * n)]], a)
        f.disc(0.5, 0.5, 0.17 if n == 5 else 0.24, b)
        if n > 5:
            f.disc(0.5, 0.5, 0.12, c)
    elif kind == "eye":
        w = [(0.06 + 0.88 * i / 50, 0.5 - 0.3 * math.sin(math.pi * i / 50)) for i in range(51)]
        f.put([w + [(x, 1 - y) for x, y in w[::-1]]], a)
        f.disc(0.5, 0.5, 0.225, b)
        f.disc(0.5, 0.5, 0.115, c)
        f.disc(0.56, 0.43, 0.04, a)
    elif kind == "check":
        n = ch([4, 5, 6])
        for i in range(n):
            for j in range(n):
                if (i + j) % 2:
                    f.box(i / n, j / n, (i + 1) / n, (j + 1) / n, a)
        f.disc(0.5, 0.5, 0.27, b)
    elif kind == "flower":
        n = ch([5, 6, 8])
        for i in range(n):
            t = TAU * i / n
            f.disc(0.5 + 0.25 * math.cos(t), 0.5 + 0.25 * math.sin(t), 0.62 / n + 0.07, a)
        f.disc(0.5, 0.5, 0.2 if n < 8 else 0.25, a)
        f.disc(0.5, 0.5, 0.135, b)
    elif kind == "bolt":
        f.disc(0.5, 0.5, 0.46, a)
        f.put([[(0.58, 0.1), (0.25, 0.55), (0.46, 0.55), (0.4, 0.9), (0.75, 0.42), (0.54, 0.42)]], b)
    elif kind == "arrow":
        f.put([[(0.5, 0.08), (0.92, 0.5), (0.68, 0.5), (0.68, 0.92), (0.32, 0.92), (0.32, 0.5), (0.08, 0.5)]], a)
        f.disc(0.5, 0.52, 0.12, b)
    elif kind == "heart":
        P = [(0.5 + 0.026 * 16 * math.sin(t) ** 3, 0.47 - 0.026 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 120 for i in range(120))]
        f.put([P], a)
        f.put([[(0.5 + (x - 0.5) * 0.5, 0.47 + (y - 0.47) * 0.5) for x, y in P]], b)
    elif kind == "spiral":
        n, k = 3, 260
        o_ = lambda t, d: (0.5 + (0.03 + 0.43 * t + d) * math.cos(TAU * n * t), 0.5 + (0.03 + 0.43 * t + d) * math.sin(TAU * n * t))
        f.put([[o_(i / k, 0.033) for i in range(k + 1)] + [o_(i / k, -0.033) for i in range(k, -1, -1)]], a)
    elif kind == "pills":
        for i in range(4):
            y = 0.2 + 0.2 * i
            x0, x1 = (0.14, 0.7) if i % 2 else (0.3, 0.86)
            f.put([_ell(x0 + 0.07, y, 0.07, 0.07, math.pi / 2, 1.5 * math.pi, n=24) + _ell(x1 - 0.07, y, 0.07, 0.07, -math.pi / 2, math.pi / 2, n=24)], [a, b][i % 2])
    else:                                                                     # quarter rounds
        for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)):
            q = [(0, 0), (1, 0), (1, 1), (0, 1)][ch([0, 1, 2, 3])]
            t = {(0, 0): 0, (1, 0): 0.5, (1, 1): 1, (0, 1): 1.5}[q] * math.pi
            x, y = (i + q[0]) / 2, (j + q[1]) / 2
            f.put([[(x, y)] + _ell(x, y, 0.5, 0.5, t, t + math.pi / 2, n=40)], [a, b, a, c][i + 2 * j])
    return bg


SIGNS = ["virus", "target", "letter", "smile", "star", "eye", "check", "flower", "bolt", "arrow", "heart", "spiral", "pills", "quarters"]


def sign_cubes(rng, W, H, pal=None):
    bg, C = _colors(rng, SIGN)
    doc = Doc(W, H, bg)
    ch, m = rng.choice, min(W, H)
    page = _page(W, H)
    how = ch(["one", "one", "field", "stack", "row"])
    if how == "row" and max(W, H) < m * 1.2:
        how = "one"
    K, seen = [], []

    def kind():
        if not K:
            K.extend(rng.sample(SIGNS, len(SIGNS)))
        seen.append(K.pop())
        return seen[-1]

    def cube(x, y, s):
        """x, y: the middle of the cube."""
        F = _cube_faces(doc, "Cubes", x, y + s, 1, 1, 1, s, page)
        used = []
        for f in F:
            used.append(_sign(rng, f, [c for c in C if c != bg], kind(), used))
    if how == "one":
        cube(W / 2, H / 2, m * 0.44)
    elif how == "row":
        n = 3 if max(W, H) > m * 1.7 else 2
        s = min(m * 0.36, max(W, H) / (n * (1.9 if W > H else 2.2)))
        for i in range(n):
            q = (i + 0.5) / n
            cube(*((W * q, H / 2) if W >= H else (W / 2, H * q)), s)
    elif how == "stack":                                                      # one on top of the others, in a corner
        s = m * 0.235
        for x, y in ((0, 0), (C30, 0.5), (-C30, 0.5), (0, -1)):
            cube(W / 2 + x * s, H / 2 + (y + 0.25) * s, s)
    else:                                                                     # the whole page
        s = m / ch([3.0, 3.8, 4.6])
        for j in range(-1, int(H / (1.5 * s)) + 3):
            for i in range(-1, int(W / (2 * C30 * s)) + 3):
                cube((i + 0.5 * (j % 2)) * 2 * C30 * s, j * 1.5 * s, s)
    seal(doc, W, H)
    say = {"virus": "Splat", "target": "Target", "letter": "Ringed Letter", "smile": "Smile", "star": "Star", "eye": "Eye", "check": "Checker", "flower": "Flower", "bolt": "Lightning", "arrow": "Arrow", "heart": "Heart", "spiral": "Spiral", "pills": "Bar", "quarters": "Curve"}
    a, b, c = [say[k] for k in dict.fromkeys(seen[-3:])]
    title = f"Isometric Cube{'' if how == 'one' else 's'} With Bold Flat Signs On Every Side, {a}, {b} And {c} Symbols, Loud Pop Color Poster Art"
    return doc, _out("sign_cubes", "Cubes With Loud Signs", title, ["Pop Art Cube", "Isometric Symbol Cube", "Bold Color Block Cube"], "A cube with a different sign on every side.", ["isometric", "cube", "pop art", "symbols", "bold", "flat color", "icons", "poster", "bright", "graphic"], C[:4], bg)


# ---------------------------------------------------------------- collage in square grain
NEON = [("#CFCDC6", "#0E0E0E", "#6A6A6A", ["#FF14C8", "#DCFF00", "#7800FF", "#FFA000"]), ("#111116", "#F2F0E8", "#55555F", ["#00F0C8", "#FF3C78", "#3C46FF", "#FFE100"]), ("#F2E9DA", "#1B1B2A", "#8C8478", ["#FF4B1E", "#14C8B4", "#FFC31E", "#3C32DC"]),
        ("#DDE4EA", "#0C1420", "#6E7C8A", ["#0050FF", "#FF5A3C", "#00DC8C", "#FFD200"]), ("#1A0F28", "#F6EAF8", "#5E4A78", ["#FF50DC", "#50FF96", "#FF8228", "#5AB4FF"])]


def grain_forms(rng, W, H, pal=None):
    paper, ink, grey, N = _colors(rng, NEON)
    doc = Doc(W, H, paper)
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    cell = m / ch([230, 260])
    N = rng.sample(N, len(N))

    def tone(P, a, b, f):
        """A clean shape in colour a, with colour b coming in as square grain where f nears 1."""
        P = _clip(P, page, AND)
        if not P:
            return
        _put(doc, "Forms", P, a)
        xs, ys = [q[0] / SC for r in P for q in r], [q[1] / SC for r in P for q in r]
        G = [(i, j) for j in range(int(min(ys) / cell) - 1, int(max(ys) / cell) + 1) for i in range(int(min(xs) / cell) - 1, int(max(xs) / cell) + 1) if f((i + 0.5) * cell, (j + 0.5) * cell) > level(i, j)]
        if G:
            _put(doc, "Forms", _clip(rects(G, cell), P, AND), b)

    def run(x0, y0, x1, y1, how=None, lo=0.0, hi=1.0):
        how = how or ch(["down", "up", "side", "back", "corner"])
        f = {"down": lambda x, y: (y - y0) / (y1 - y0), "up": lambda x, y: 1 - (y - y0) / (y1 - y0), "side": lambda x, y: (x - x0) / (x1 - x0), "back": lambda x, y: 1 - (x - x0) / (x1 - x0), "corner": lambda x, y: ((x - x0) / (x1 - x0) + (y - y0) / (y1 - y0)) / 2}[how]
        return lambda x, y: lo + (hi - lo) * f(x, y)
    box = lambda x0, y0, x1, y1: _polys([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])

    def rect(x0, y0, x1, y1, a, b=None, **k):
        if b:
            tone(box(x0, y0, x1, y1), a, b, run(x0, y0, x1, y1, **k))
        else:
            _put(doc, "Forms", _clip(box(x0, y0, x1, y1), page, AND), a)

    def ball(x, y, r):
        tone(_polys([_ell(x, y, r, r, n=120)]), grey if luminance(paper) > 0.3 else mix(ink, grey, 0.3), min(ink, paper, key=luminance), lambda a, b: 0.95 * math.hypot(a - x + r * 0.42, b - y + r * 0.42) / (1.5 * r) - 0.02)

    def lines(x0, y0, x1, y1, c, ang, step, share=0.4):
        from .geoart import _stripes
        _put(doc, "Lines", _clip(_stripes(box(x0, y0, x1, y1), ang, step, share), page, AND), c)

    def dashes(x, y, L, c, t, up=False):
        n = max(5, int(L / (t * 4)))
        for i in range(n):
            a, b = L * i / n, L * (i + 0.68) / n
            rect(*((x, y + a, x + t, y + b) if up else (x + a, y, x + b, y + t)), c)
    X = lambda q: W / 2 + (q - 0.5) * W * 0.9
    Y = lambda q: H / 2 + (q - 0.5) * H * 0.86
    flip, turn = rng.random() < 0.5, rng.random() < 0.5
    wide = W >= H
    u = m

    def R(x0, y0, x1, y1):
        if not wide:
            x0, y0, x1, y1 = y0, x0, y1, x1
        if flip:
            x0, x1 = 1 - x1, 1 - x0
        if turn:
            y0, y1 = 1 - y1, 1 - y0
        return X(x0), Y(y0), X(x1), Y(y1)

    def Q(x, y):
        a = R(x, y, x, y)
        return a[0], a[1]
    j = lambda s=0.03: v(-s, s)
    a, b, c = v(0.34, 0.42), v(0.6, 0.68), v(0.36, 0.48)
    # ---- the grey ground: big dark planes, some fading
    rect(*R(0.0, 0.05 + j(), 0.16 + j(), 0.36 + j()), grey, ink)
    rect(*R(0.12 + j(), 0.0, a + 0.1, 0.4), mix(paper, grey, 0.6), ink, how=ch(["down", "side"]), lo=0.2, hi=1.0)
    rect(*R(0.05 + j(), 0.3, a + 0.02, 0.8 + j()), ink, grey, hi=0.35)
    rect(*R(a + 0.06, 0.05 + j(), 0.95, c), ink, grey, hi=0.8)
    rect(*R(b, c - 0.04, 0.95, 0.8 + j()), mix(paper, grey, 0.45), grey, hi=0.7)
    rect(*R(b - 0.06, 0.8, 0.95, 0.94), ink, grey, hi=0.3)
    # ---- one strong plane
    rect(*R(a, c - 0.06, b, 1.0), N[2], mix(N[2], "#000000", 0.35), how=ch(["up", "down"]), lo=0.0, hi=0.7)
    # ---- hatching behind the bars
    lines(*R(0.2, 0.8, a, 1.0), N[0], ch([-0.7, 0.7]), u * 0.02)
    lines(*R(0.74, 0.08, 0.97, 0.42), N[1], ch([-0.8, 0.8]), u * 0.021, 0.3)
    lines(*R(0.04, 0.44, 0.13, 0.8), N[0], 0.9, u * 0.03, 0.42)
    # ---- the loud ones
    rect(*R(0.56 + j(), 0.0, 0.78, 0.25 + j()), N[0], N[1], lo=-0.2, hi=0.75)
    rect(*R(0.85, 0.09, 0.9, 0.5 + j(0.05)), N[0])
    rect(*R(0.955, 0.02, 0.972, 0.5), N[1])
    rect(*R(0.11, 0.52 + j(), 0.17, 0.9), N[1], mix(N[1], grey, 0.6), how="up", hi=0.6)
    rect(*R(0.19, 0.585, a + 0.12, 0.635), N[0], paper, how="down")
    rect(*R(0.19, 0.53, a + 0.05, 0.547), ink if luminance(ink) > 0.5 else paper)
    rect(*R(0.95, 0.56, 1.0, 0.8), N[2], N[0], how=ch(["up", "down"]))
    rect(*R(0.01, 0.38, 0.07, 0.45), N[2], N[0])
    light = max(ink, paper, key=luminance)
    p, q = R(0.17, 0.44, a, 0.5)[:2], R(0.17, 0.44, a, 0.5)[2:]
    for i in range(3):
        if wide:
            dashes(p[0], p[1] + (q[1] - p[1]) * i / 2, q[0] - p[0], light, u * 0.0055)
        else:
            dashes(p[0] + (q[0] - p[0]) * i / 2, p[1], q[1] - p[1], light, u * 0.0055, True)
    x0, y0, x1, y1 = R(0.475, 0.03, 0.49, 0.32)
    if wide:
        dashes(x0, y0, y1 - y0, light, x1 - x0, True)
    else:
        dashes(x0, y0, x1 - x0, light, y1 - y0)
    # ---- discs
    x, y = Q(0.28 + j(), 0.27 + j())
    r = u * v(0.145, 0.165)
    how = ch(["down", "up", "corner"])
    tone(_polys([_ell(x, y, r, r, n=140)]), N[0], N[1], run(x - r, y - r, x + r, y + r, how))
    s = v(0.6, 1.0)
    ball(x + r * math.cos(s), y + r * math.sin(s), r * 0.32)
    x, y = Q(b + 0.01, 0.56 + j())                                            # the big one, cut in four
    r = u * v(0.215, 0.24)
    D = _polys([_ell(x, y, r, r, n=160)])
    cx, cy = x + r * v(-0.12, 0.14), y + r * v(-0.12, 0.12)
    parts = [(N[3], None), (N[1], mix(N[2], N[1], 0.3)), (light, ink if ink != light else grey), (mix(ink, grey, 0.5) if luminance(ink) < 0.5 else grey, grey if luminance(ink) < 0.5 else paper)]
    rng.shuffle(parts)
    for (x0, y0, x1, y1), (g, h) in zip(((x - r, y - r, cx, cy), (cx, y - r, x + r, cy), (cx, cy, x + r, y + r), (x - r, cy, cx, y + r)), parts):
        P = _clip(D, box(x0, y0, x1, y1), AND)
        if h:
            tone(P, g, h, run(x0, y0, x1, y1, hi=0.9))
        else:
            _put(doc, "Forms", P, g)
    _put(doc, "Forms", _clip(D, box(cx - r * 0.34, y - r * 0.88, cx, cy), AND), N[0])
    _put(doc, "Forms", _clip(D, box(x - r, cy - r * 0.03, x + r, cy + r * 0.03), AND), N[1])
    x, y = Q(0.22 + j(), 0.82 + j(0.02))
    ball(x, y, u * v(0.095, 0.115))
    lines(x, y + u * 0.02, x + u * 0.14, y + u * 0.13, N[0], 0.75, u * 0.016, 0.3)
    for i in range(2):
        x, y = Q(a + 0.06 + 0.07 * i, 0.9 - 0.06 * i)
        _put(doc, "Forms", _polys([_ell(x, y, u * 0.009, u * 0.009, n=40)]), N[0])
        _put(doc, "Forms", _polys([_ell(x, y, u * 0.004, u * 0.004, n=30)]), light)
    seal(doc, W, H)
    title = "Abstract Geometric Collage With Neon Discs, Bars And Dark Planes In Dithered Grain, Modern Suprematist Style Poster"
    return doc, _out("grain_forms", "Neon Grain Collage", title, ["Dithered Geometric Collage", "Neon Shapes Poster", "Grain Gradient Composition"], "Discs, bars and planes, faded with square grain.", ["dither", "grain", "neon", "collage", "geometric", "circle", "suprematism", "poster", "gradient", "composition"], N, paper)


# ---------------------------------------------------------------- a plan cut into plots, the back ones first
def _plots(rng, x0, y0, x1, y1, small, big, out, seen):
    w, d = x1 - x0, y1 - y0
    if not seen(x0, y0, x1, y1):
        return
    if max(w, d) <= big and (min(w, d) <= small * 1.7 or rng.random() < 0.34) and max(w, d) < 2.6 * min(w, d):
        out.append((x0, y0, x1, y1))
        return
    f = rng.choice([0.36, 0.42, 0.5, 0.58, 0.64])
    if w >= d:
        c = x0 + max(small, min(w - small, w * f))
        _plots(rng, x0, y0, c, y1, small, big, out, seen)
        _plots(rng, c, y0, x1, y1, small, big, out, seen)
    else:
        c = y0 + max(small, min(d - small, d * f))
        _plots(rng, x0, y0, x1, c, small, big, out, seen)
        _plots(rng, x0, c, x1, y1, small, big, out, seen)


def _ground(rng, W, H, u, small, big, up):
    """Plots that cover the page, seen from above. up = the tallest thing."""
    N = (W / C30 + 2 * H + 2 * up * u) / u / 2 + big
    cx = lambda x, y: W / 2 + (y - x) * 0 + (x - y) * C30 * u
    cy = lambda x, y: H / 2 + (x + y) * 0.5 * u
    out = []

    def seen(x0, y0, x1, y1):
        return cx(x1, y0) > 0 and cx(x0, y1) < W and cy(x1, y1) > 0 and cy(x0, y0) < H + up * u
    _plots(rng, -N, -N, N, N, small, big, out, seen)
    return out, lambda x, y, z: (cx(x, y), cy(x, y) - z * u)


HOLO = [("#1A1450", [["#28F0C8", "#3C78F0", "#6A3CE0", "#28D2E6"], ["#FF1EC8", "#F07AB4", "#B4F0F0", "#5078F0"], ["#F0F078", "#F0B43C", "#F078A0", "#C81E8C"], ["#5AF0DC", "#8CB4F0", "#C88CF0", "#5050DC"], ["#D21E6E", "#8C1E78", "#5A28B4", "#3CA0E6"]]),
        ("#0A2A3C", [["#F0FFF0", "#78F0C8", "#14A0B4", "#1450A0"], ["#FFC8A0", "#FF7864", "#C83C8C", "#6428A0"], ["#C8F0FF", "#78A0FF", "#5A50E6", "#B478F0"], ["#FFF0A0", "#A0E68C", "#28B4A0", "#146E8C"]]),
        ("#4A1236", [["#FFE6C8", "#FFAA78", "#FF5078", "#B41E78"], ["#FFC8F0", "#F06EDC", "#A03CDC", "#5028A0"], ["#FFF5B4", "#FFC83C", "#FF7832", "#DC2850"], ["#C8F5FF", "#78B4F0", "#8C64E6", "#DC64C8"]]),
        ("#C9D4F2", [["#FFFFFF", "#D2DCFF", "#AAB4F0", "#F0D2F5"], ["#FFE6F0", "#F5BEDC", "#BEC8FA", "#D2FAF0"], ["#F0FFFA", "#BEF0E6", "#AAC8F5", "#E1D2FF"], ["#FFFADC", "#FFDCC8", "#F5C3E1", "#C3CDFF"]])]


def holo_blocks(rng, W, H, pal=None):
    bg, R = _colors(rng, HOLO)
    doc = Doc(W, H, bg)
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    u = m * ch([0.1, 0.12])
    step = m * 0.006
    B, to = _ground(rng, W, H, u, 1.3, 3.6, 4.2)
    lw = m * 0.0022

    def foil(f, dark=0.0):
        r = ch(R)
        k = rng.randrange(4)
        r = r[k:] + r[:k]
        r = [mix(c, bg if luminance(bg) < 0.3 else "#5A5AA0", dark) for c in r]
        a, b = ch([((0, 0), (1, 1)), ((1, 0), (0, 1)), ((0, 0.2), (1, 0.8)), ((0.3, 0), (0.7, 1))])
        _fade(doc, "Blocks", f.P, f.at(*a), f.at(*b), r, step)
    for x0, y0, x1, y1 in B:
        g = 0.02
        z = ch([0.5, 0.8, 1.2, 1.6, 2.2, 3.0]) * v(0.9, 1.1)
        dx, dy = x1 - x0 - g, y1 - y0 - g
        x, y = to(x1 - g / 2, y1 - g / 2, 0)
        Y = Face(doc, "Blocks", to(x0 + g / 2, y1 - g / 2, z), ((dx) * C30 * u, dx * 0.5 * u), (0, z * u), page)       # the left side
        X = Face(doc, "Blocks", to(x1 - g / 2, y1 - g / 2, z), (dy * C30 * u, -dy * 0.5 * u), (0, z * u), page)
        T = Face(doc, "Blocks", to(x0 + g / 2, y0 + g / 2, z), (dx * C30 * u, dx * 0.5 * u), (-dy * C30 * u, dy * 0.5 * u), page)
        size = {id(T): (dx, dy), id(Y): (dx, z), id(X): (dy, z)}
        for f, dk in ((T, 0.0), (Y, 0.1), (X, 0.24)):
            if not f.P:
                continue
            foil(f, dk)
            w, h = size[id(f)]
            q = min(w, h)
            if q > 0.75 and rng.random() < (0.5 if f is not T else 0.42):     # a round hole, with its inside
                n = 1 if max(w, h) < 1.9 * q else 2
                rr = q * v(0.2, 0.33)
                for i in range(n):
                    cu, cw = ((i + 0.5) / n, 0.5) if w >= h else (0.5, (i + 0.5) / n)
                    E = lambda k, a=0.0, b=0.0, cu=cu, cw=cw, rr=rr, w=w, h=h: [f.at(cu + (rr * k * math.cos(t) + a) / w, cw + (rr * k * math.sin(t) + b) / h) for t in (TAU * s / 80 for s in range(80))]
                    hole = _clip(_polys([E(1.0)]), page, AND)
                    r2 = ch(R)
                    _fade(doc, "Holes", hole, E(1)[0], E(1)[40], [mix(c, "#000000", 0.35 if luminance(bg) < 0.3 else 0.14) for c in r2], step)
                    # looking down into it, the far wall shows and the floor of the hole is shifted
                    if f is T:
                        sh = [(px, py + rr * 0.42 * u) for px, py in E(1.0)]
                    elif f is Y:
                        sh = [(px + rr * 0.42 * C30 * u, py - rr * 0.42 * 0.5 * u) for px, py in E(1.0)]
                    else:
                        sh = [(px - rr * 0.42 * C30 * u, py - rr * 0.42 * 0.5 * u) for px, py in E(1.0)]
                    r3 = ch(R)
                    P2 = _clip(_polys([sh]), hole, AND)
                    if P2:
                        _fade(doc, "Holes", P2, sh[10], sh[50], r3, step)
            elif q > 1.0 and rng.random() < 0.16 and f is not T:              # or a half round, flush
                P = _clip(_polys([[f.at(0.5 + q * 0.42 * math.cos(t) / w, 1 - q * 0.42 * 2 * math.sin(t) / 2 / h) for t in (math.pi * s / 60 for s in range(61))]]), page, AND)
                if P:
                    _fade(doc, "Holes", P, f.at(0.2, 1), f.at(0.8, 0.4), ch(R), step)
        glow = mix(ch(R)[0], "#FFFFFF", 0.65)                                 # edges that catch the light
        a, b, c, d = to(x0, y1 - g / 2, z), to(x1 - g / 2, y1 - g / 2, z), to(x1 - g / 2, y0, z), to(x1 - g / 2, y1 - g / 2, 0)
        for p, q in ((a, b), (b, c), (b, d)):
            L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
            nx, ny = -(q[1] - p[1]) / L * lw / 2, (q[0] - p[0]) / L * lw / 2
            _put(doc, "Blocks", _clip(_polys([[(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)]]), page, AND), glow)
    seal(doc, W, H)
    title = "Iridescent Isometric Blocks With Round Holes, Holographic Foil Gradients, Shiny Futuristic 3D Background"
    return doc, _out("holo_blocks", "Holographic Blocks", title, ["Iridescent 3D Blocks", "Holographic Cube City", "Foil Gradient Blocks"], "Blocks with round holes and faces like holographic foil.", ["isometric", "holographic", "iridescent", "gradient", "blocks", "3d", "cubes", "futuristic", "vibrant", "foil"], [r[0] for r in R[:4]], bg)


# ---------------------------------------------------------------- the nineties
WALL = [("#000000", "#FFFFFF", ["#EFB817", "#00A39A", "#236CC1", "#EF42AF", "#A67FD0", "#5F3A8E"], "#F4A87C", "#FFF01E"), ("#14142A", "#FFF6E6", ["#FF6F59", "#2EC4B6", "#FFD23F", "#3A5BD9", "#FF9FD0", "#7A3FB5"], "#BFF0D8", "#FF2E63"),
        ("#101010", "#F6F0E0", ["#D9482B", "#F0A830", "#2A7F62", "#F2C6B4", "#30508C", "#7A2A3E"], "#F6E3A1", "#F0F0F0"), ("#1A0A3A", "#FFFFFF", ["#FF3CAC", "#784BFF", "#2BD2FF", "#FFE45C", "#00D49C", "#FF7A3C"], "#D6FF3C", "#FF3C3C")]


def _speckle(rng, P, step, page):
    """Loose little worms and crumbs inside P."""
    if not P:
        return []
    xs, ys = [q[0] / SC for r in P for q in r], [q[1] / SC for r in P for q in r]
    out = []
    y = min(ys)
    k = 0
    while y < max(ys) + step:
        x = min(xs) + (k % 2) * step * 0.5
        while x < max(xs) + step:
            cx, cy = x + rng.uniform(-0.2, 0.2) * step, y + rng.uniform(-0.2, 0.2) * step
            a = rng.uniform(0, TAU)
            L = step * rng.choice([0.12, 0.2, 0.42, 0.55, 0.62])
            w = step * rng.uniform(0.1, 0.16)
            b = rng.uniform(-1.3, 1.3)
            pts = [(cx + math.cos(a + b * (t - 0.5)) * L * (t - 0.5), cy + math.sin(a + b * (t - 0.5) * 2) * L * (t - 0.5)) for t in (0, 0.25, 0.5, 0.75, 1)]
            for i, p in enumerate(pts):
                r = w * rng.uniform(0.75, 1.2)
                out.append(_ell(p[0], p[1], r, r, n=10))
                if i:
                    q = pts[i - 1]
                    d = math.hypot(p[0] - q[0], p[1] - q[1]) or 1
                    nx, ny = -(p[1] - q[1]) / d * w * 0.75, (p[0] - q[0]) / d * w * 0.75
                    out.append([(q[0] + nx, q[1] + ny), (p[0] + nx, p[1] + ny), (p[0] - nx, p[1] - ny), (q[0] - nx, q[1] - ny)])
            x += step
        y += step * 0.86
        k += 1
    return _clip(_union(_polys(out)), P, AND)


def _thick(pts, w):
    """A round-ended line with an even width."""
    out = []
    for i, p in enumerate(pts):
        out.append(_ell(p[0], p[1], w / 2, w / 2, n=28))
        if i:
            q = pts[i - 1]
            d = math.hypot(p[0] - q[0], p[1] - q[1])
            if d > 1e-9:
                nx, ny = -(p[1] - q[1]) / d * w / 2, (p[0] - q[0]) / d * w / 2
                out.append([(q[0] + nx, q[1] + ny), (p[0] + nx, p[1] + ny), (p[0] - nx, p[1] - ny), (q[0] - nx, q[1] - ny)])
    return _union(_polys(out))


def nineties_wall(rng, W, H, pal=None):
    ink, white, C, soft, loud = _colors(rng, WALL)
    doc = Doc(W, H, C[0])
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    g = m / 22                                                                # everything sits on this grid
    nx, ny = math.ceil(W / g), math.ceil(H / g)
    box = lambda x0, y0, x1, y1: _polys([[(x0 * g, y0 * g), (x1 * g, y0 * g), (x1 * g, y1 * g), (x0 * g, y1 * g)]])
    put = lambda P, c, layer="Wall": _put(doc, layer, _clip(P, page, AND), c)
    # ---- the ground: big colour fields, neighbours never alike
    plots = []

    def split(x0, y0, x1, y1):
        w, h = x1 - x0, y1 - y0
        if max(w, h) <= 11 and (w * h < 60 or rng.random() < 0.4):
            plots.append((x0, y0, x1, y1))
        elif w > h * v(0.8, 1.25):
            c = x0 + max(3, min(w - 3, round(w * v(0.32, 0.68))))
            split(x0, y0, c, y1)
            split(c, y0, x1, y1)
        else:
            c = y0 + max(3, min(h - 3, round(h * v(0.32, 0.68))))
            split(x0, y0, x1, c)
            split(x0, c, x1, y1)
    split(0, 0, nx, ny)
    done = []
    for i, p in enumerate(plots):
        near = {c for q, c in done if p[0] <= q[2] and p[2] >= q[0] and p[1] <= q[3] and p[3] >= q[1]}
        c = ch([k for k in C[:5] + ([ink] if i % 5 == 0 else []) if k not in near] or C)
        done.append((p, c))
        put(box(*p), c)
    # ---- one or two checkers
    big = sorted(plots, key=lambda p: -(p[2] - p[0]) * (p[3] - p[1]))
    taken = []
    clear = lambda b, k=0.3: all(min(b[2], t[2]) - max(b[0], t[0]) <= 0 or min(b[3], t[3]) - max(b[1], t[1]) <= 0 or (min(b[2], t[2]) - max(b[0], t[0])) * (min(b[3], t[3]) - max(b[1], t[1])) < k * (b[2] - b[0]) * (b[3] - b[1]) for t in taken)
    for x0, y0, x1, y1 in big[:2]:
        x0, y0, x1, y1 = max(0, x0 - 1), max(0, y0 - 2), min(nx, x1 + 2), min(ny, y1 + 1)
        put(box(x0, y0, x1, y1), white)
        put(_union([q for i in range(x0, x1) for j in range(y0, y1) if (i + j) % 2 for q in box(i, j, i + 1, j + 1)]), ink)
        taken.append((x0, y0, x1, y1))

    def place(w, h, k=0.3, tries=80):
        for _ in range(tries):
            x, y = rng.randint(0, max(0, nx - w)), rng.randint(0, max(0, ny - h))
            b = (x, y, x + w, y + h)
            if clear(b, k):
                taken.append(b)
                return b
        return None

    def under(x, y):
        for p, c in done:
            if p[0] <= x < p[2] and p[1] <= y < p[3]:
                return c
        return C[0]
    pick = lambda b, L: ch([c for c in L if c not in (under(b[0], b[1]), under((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))] or L)
    n = max(1, round(W * H / m / m * 1.6))
    for i in range(n):                                                        # speckled triangles with a ball on the slope
        s = ch([5, 6, 8, 9])
        b = place(s, s, 0.45)
        if b:
            x0, y0, x1, y1 = b
            c = pick(b, C[3:5] + C[:1])
            o = ch([0, 1])
            T = _clip(_polys([[(x0 * g, y0 * g), (x1 * g, y1 * g), (x0 * g, y1 * g)] if o else [(x1 * g, y0 * g), (x1 * g, y1 * g), (x0 * g, y1 * g)]]), page, AND)
            put(T, c)
            put(_speckle(rng, T, g * 0.62, page), ink)
            put(_polys([_ell((x0 + s * (0.36 if o else 0.64)) * g, (y0 + s * 0.36) * g, s * 0.2 * g, s * 0.2 * g)]), ch([k for k in C if k != c]))
    for i in range(max(1, n // 2)):                                           # speckled slabs
        b = place(ch([3, 4]), ch([8, 11]), 0.4) if rng.random() < 0.6 else place(ch([8, 11]), ch([3, 4]), 0.4)
        if b:
            P = _clip(box(*b), page, AND)
            put(P, pick(b, C))
            put(_speckle(rng, P, g * 0.62, page), ink)
    for i in range(n + 2):                                                    # bars, one below the other
        k = rng.randint(4, 8)
        w = ch([3, 4, 5])
        b = place(w, k, 0.35)
        if b:
            c = pick(b, C)
            for j in range(k):
                y = b[1] + j + 0.2
                put(box(b[0], y, b[2], y + ch([0.55, 0.55]) if w > 3 else y + 0.35), c, "Lines")
    for i in range(n + 1):                                                    # arcs, rings and half rings
        s = ch([3, 4, 5, 6])
        b = place(s, s, 0.5)
        if not b:
            continue
        c = pick(b, [soft, C[2], C[3], soft, white])
        k = ch(["quarter", "quarter", "half", "ring"])
        t = {"quarter": math.pi / 2, "half": math.pi, "ring": TAU}[k]
        a = ch([0, 1, 2, 3]) * math.pi / 2
        x, y = {0: (b[0], b[1]), 1: (b[2], b[1]), 2: (b[2], b[3]), 3: (b[0], b[3])}[round(a / (math.pi / 2))] if k == "quarter" else ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        r = s if k == "quarter" else s / 2
        w = 0.62
        if k == "ring":
            put(_clip(_polys([_ell(x * g, y * g, r * g, r * g)]), _polys([_ell(x * g, y * g, (r - w) * g, (r - w) * g)]), SUB), c, "Lines")
        else:
            put(_polys([_ell(x * g, y * g, r * g, r * g, a, a + t) + _ell(x * g, y * g, (r - w) * g, (r - w) * g, a + t, a)]), c, "Lines")
    for i in range(n + 2):                                                    # thin white rules
        L = ch([6, 8, 9])
        b = place(L, 1, 0.6) if rng.random() < 0.6 else place(1, L, 0.6)
        if b:
            put(box(b[0], b[1], b[2], b[1] + 0.3) if b[2] - b[0] > 1 else box(b[0], b[1], b[0] + 0.3, b[3]), white, "Lines")
    for i in range(n + 1):                                                    # wavy lines
        b = place(2, 8, 0.12)
        if b:
            pts = [((b[0] + 1 + 0.5 * math.sin(t * TAU * 2)) * g, (b[1] + 0.5 + 7 * t) * g) for t in (k / 90 for k in range(91))]
            put(_thick(pts, g * 0.6), pick(b, [C[5], loud, white]), "Lines")
    for i in range(n + 2):
        b = place(1, 1, 0.9)
        if b:
            put(box(*b), ink if under(b[0], b[1]) != ink else white, "Lines")
    # ---- one line written over it all
    for _ in range(40):                                                       # a loose scribble, never the same twice
        k, ph, k2, p2 = ch([1.5, 2, 2.5, 3]), v(0, TAU), v(0.6, 1.4), v(0, TAU)
        L, amp, lean, fl = W * v(0.34, 0.5), m * v(0.09, 0.15), v(0.2, 0.75) * ch([-1, 1]), ch([-1, 1])
        x0, y, tilt = W * v(0.12, 0.88) - L / 2, H * v(0.3, 0.7), v(-0.35, 0.35)
        pts = []
        for i in range(181):
            t = i / 180
            q = amp * math.sin(TAU * k * t + ph) * (0.6 + 0.5 * math.sin(TAU * k2 * t + p2))
            a, b = L * t + q * lean, fl * q
            pts.append((x0 + a * math.cos(tilt) - b * math.sin(tilt), y + a * math.sin(tilt) + b * math.cos(tilt)))
        if all(g < a < W - g and g < b < H - g for a, b in pts):
            break
    put(_thick(pts, g * 0.32), loud, "Lines")
    seal(doc, W, H)
    title = "Retro Nineties Pattern Wall With Color Blocks, Checkers, Speckled Triangles, Arcs And Squiggles, Bold Memphis Style Background"
    return doc, _out("nineties_wall", "Nineties Color Wall", title, ["Retro 90s Background", "Memphis Style Collage", "Checker And Squiggle Art"], "Checkers, speckles, arcs and squiggles on colour blocks.", ["90s", "memphis", "retro", "checkerboard", "squiggle", "terrazzo", "color block", "pattern", "playful", "bold"], C[:4], C[0])


# ---------------------------------------------------------------- a tunnel of triangles
TRI = [["#00B400", "#5A96FF", "#FF5050", "#B482B4"], ["#FFC800", "#E63232", "#1E3C96", "#F5F0E6"], ["#00C8C8", "#FF3C96", "#28286E", "#FFE650"], ["#141414", "#FFFFFF", "#FF5A1E", "#A0A0AA"], ["#F078C8", "#5A3CDC", "#FFA03C", "#28C8A0"], ["#0A5A50", "#F0D28C", "#E6643C", "#8CC8BE"], ["#2D1450", "#FF7864", "#FFC896", "#8C46B4"]]


def tri_tunnel(rng, W, H, pal=None):
    C = _colors(rng, TRI)
    doc = Doc(W, H, C[0])
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    C = rng.sample(C, 4)
    s0 = m / ch([10, 12])                                                     # one tile of the first frame
    nx, ny = max(6, round(W / s0)), max(6, round(H / s0))
    nx, ny = nx + nx % 2, ny + ny % 2
    vx, vy = W / 2 + W * v(-0.1, 0.1) * ch([0, 1]), H / 2 + H * v(-0.1, 0.1) * ch([0, 1])
    # sizes along the corridor: a frame faces us, then a stretch of wall runs back
    k = v(0.68, 0.76)
    cuts = ch([4, 5])                                                         # tiles across a stretch of wall
    order = ch([(0, 1, 2, 3), (0, 1, 2, 3), (0, 2, 1, 3)])
    quilt = ch(["pin", "pin", "slant", "star"])
    out = {}

    def tile(p, i, j, f):
        """p(u, w) gives the place on the page of a corner of the tile."""
        a, b, c, d, o = p(0, 0), p(1, 0), p(1, 1), p(0, 1), p(0.5, 0.5)
        t = ((a, b, o), (b, c, o), (c, d, o), (d, a, o))
        r = 0 if quilt == "pin" else (i + j) % 4 if quilt == "slant" else ((i % 2) + (j % 2) * 2) if quilt == "star" else 0
        for q in range(4):
            out.setdefault(f(C[order[(q + r) % 4]]), []).append(list(t[q]))

    def flush():
        for c, R in out.items():
            Q = _polys(R)
            if anim.t() is not None:                                          # far away the tiles can be thinner than anything one could draw
                Q = [q for q in Q if abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]))) > 60]
            if Q:
                _put(doc, "Tunnel", _clip(_union(Q), page, AND), c)
        out.clear()
    grey = mix(mix(C[0], C[1], 0.5), mix(C[2], C[3], 0.5), 0.5)
    if anim.t() is not None:
        doc.background = grey

    def far(c, size):
        """In a video very small tiles take the colour they have together, so nothing far away flickers."""
        f = min(1.0, max(0.0, (size / m * 1080 - 2.0) / 9.0))
        return c if anim.t() is None else mix(grey, c, f * f * (3 - 2 * f))
    dark = mix(min(C, key=luminance), "#000000", 0.45)

    def fog(c, high):
        """In a video the far end is lost in the dark: high is how tall the corridor is there, on the page."""
        f = min(1.0, max(0.0, (high / m - 0.01) / 0.062))
        return c if anim.t() is None else mix(dark, c, f * f * (3 - 2 * f))
    tones = [("#FFFFFF", v(0.45, 0.6)), ("#000000", v(0.35, 0.5)), ("#FFFFFF", v(0.2, 0.32)), ("#000000", v(0.14, 0.24))]
    if rng.random() < 0.4:
        rng.shuffle(tones)
    floor, left, right, roof = tones
    z = 1.0
    fly = 0.0 if anim.t() is None else (anim.t() * anim.per_loop(3.4)) % 1.0
    cx_, cy_ = vx + (W / 2 - vx) * k ** -fly, vy + (H / 2 - vy) * k ** -fly   # in a video we fly in: every frame grows into the one before it
    W, H = W * (k * (1 - 2 / nx)) ** -fly, H * (k * (1 - 2 / ny)) ** -fly
    ox, oy = cx_ - W / 2, cy_ - H / 2
    at = lambda x, y, z, ox=ox, oy=oy: (vx + (x + ox - vx) * z, vy + (y + oy - vy) * z)
    tx, ty = W / nx, H / ny
    same = lambda c: fog(far(c, min(tx, ty)), H)
    fold = 1
    for ring in range(9 if anim.t() is None else 20):
        # the frame that faces us, one tile wide
        for i in range(nx):
            for j in range(ny):
                if min(i, j, nx - 1 - i, ny - 1 - j) < fold:
                    tile(lambda u, w: at((i + u) * tx, (j + w) * ty, z), i, j, same)
        flush()
        x0, y0, x1, y1 = fold * tx, fold * ty, W - fold * tx, H - fold * ty
        z2 = z * k
        D = [1 / (1 / z + (1 / z2 - 1 / z) * i / cuts) for i in range(cuts + 1)]          # even steps in depth
        for i in range(cuts):
            dep = lambda w, i=i: 1 / (1 / D[i] + (1 / D[i + 1] - 1 / D[i]) * w)
            sz = min(tx * dep(0.5), ty * dep(0.5), (vy - at(x0, y0, 1)[1]) * (dep(0) - dep(1)), (vx - at(x0, y0, 1)[0]) * (dep(0) - dep(1)))
            for j in range(fold, nx - fold):
                tile(lambda u, w: at((j + u) * tx, y1, dep(w)), j, i, lambda c: fog(mix(far(c, sz), *floor), H * dep(0.5)))
                tile(lambda u, w: at((j + u) * tx, y0, dep(w)), j, i, lambda c: fog(mix(far(c, sz), *roof), H * dep(0.5)))
            for j in range(fold, ny - fold):
                tile(lambda u, w: at(x0, (j + u) * ty, dep(w)), j, i, lambda c: fog(mix(far(c, sz), *left), H * dep(0.5)))
                tile(lambda u, w: at(x1, (j + u) * ty, dep(w)), j, i, lambda c: fog(mix(far(c, sz), *right), H * dep(0.5)))
        flush()
        # the next frame sits in the opening that is left
        nx, ny = nx - 2 * fold, ny - 2 * fold
        z3 = z2
        vx0, vy0 = at(x0, y0, z3)
        vx1, vy1 = at(x1, y1, z3)
        if nx < 4 or ny < 4 or min(vx1 - vx0, vy1 - vy0) < m * (0.16 if anim.t() is None else 0.009):
            break
        nx, ny = nx + 2, ny + 2                                               # tiles keep their number, so the pattern never thins out
        tx, ty = (vx1 - vx0) / nx, (vy1 - vy0) / ny
        ox, oy = vx0, vy0
        at = lambda x, y, z, ox=ox, oy=oy: (vx + (x + ox - vx) * z, vy + (y + oy - vy) * z)
        W_, H_ = vx1 - vx0, vy1 - vy0
        W, H = W_, H_
        z = 1.0
    if anim.t() is not None:                                                  # nothing but dark there in a video
        _put(doc, "Tunnel", _polys([[(vx0, vy0), (vx1, vy0), (vx1, vy1), (vx0, vy1)]]), dark)
        nx = 0
    for i in range(nx):                                                       # the wall at the end
        for j in range(ny):
            e0, e1 = vx0 + (vx1 - vx0) * i / nx, vy0 + (vy1 - vy0) * j / ny
            tile(lambda u, w: (e0 + (vx1 - vx0) / nx * u, e1 + (vy1 - vy0) / ny * w), i, j, same)
    flush()
    seal(doc, doc.width, doc.height)
    title = "Geometric Tunnel Of Triangles, Optical Illusion Corridor With Colorful Pyramid Tiles Running Into The Distance"
    return doc, _out("tri_tunnel", "Triangle Tunnel", title, ["Op Art Corridor", "Triangle Tile Tunnel", "Optical Illusion Hallway"], "Frames of triangle tiles running down a corridor.", ["op art", "tunnel", "triangles", "optical illusion", "perspective", "corridor", "tiles", "geometric", "depth", "pattern"], C, C[0])


# ---------------------------------------------------------------- towers with colour charts for windows
CITY = [("#FAC850", "#141414", [("#FF325A", "#DC3246"), ("#FF7828", "#DC781E"), ("#4688C3", "#3C8A8C"), ("#5A5FC8", "#4B5F96"), ("#FF5F3C", "#D75A2D"), ("#FFA06E", "#DCA050"), ("#969696", "#829B6E")]),
        ("#1E1E3C", "#0A0A1E", [("#FF5AA0", "#C83C8C"), ("#5ADCE6", "#3C96C8"), ("#FFD25A", "#E69646"), ("#7D5AE6", "#503CB4"), ("#FF7864", "#C8465A"), ("#A0F0C8", "#50B4A0")]),
        ("#F0E6D2", "#2A2320", [("#D2502D", "#A03723"), ("#E6AA3C", "#C3822D"), ("#5A8C82", "#3C6464"), ("#F0C8AA", "#D29B7D"), ("#3C5078", "#283250"), ("#AAB48C", "#82906A")]),
        ("#BEE6F0", "#16324A", [("#FF6E82", "#DC465F"), ("#FFFFFF", "#D2DCE6"), ("#FFC846", "#F0963C"), ("#3C82E6", "#285AB4"), ("#50C8A0", "#328C82"), ("#A078E6", "#7850BE")]),
        ("#F5B4C8", "#3A0F2E", [("#E63C5A", "#AA2850"), ("#FFE1B4", "#F0B48C"), ("#8C3CAA", "#5F2882"), ("#FF8C5A", "#DC5F46"), ("#3CAAA0", "#287882"), ("#FFFFFF", "#F0D2DC")])]


def mosaic_city(rng, W, H, pal=None):
    ground, ink, C = _colors(rng, CITY)
    doc = Doc(W, H, ground)
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    u = m * ch([0.055, 0.065, 0.078])
    B, to = _ground(rng, W, H, u, 1.5, 3.4, 9)
    lw = m * 0.0013
    f1, f2 = v(0, 6), v(0, 6)

    def panes(f, w, h, nx, L):
        if not f.P:
            return
        e = min(0.16 * w, 0.4)
        gap = 0.05
        cw = (w - 2 * e) / nx
        rows = max(1, int((h - 2 * e) / cw))
        by = {}
        for i in range(nx):
            for j in range(rows):
                x0, y0 = e + i * cw + gap / 2, e + j * cw + gap / 2
                by.setdefault(ch(L), []).append([(x0 / w, y0 / h), ((x0 + cw - gap) / w, y0 / h), ((x0 + cw - gap) / w, (y0 + cw - gap) / h), (x0 / w, (y0 + cw - gap) / h)])
        for c, R in by.items():
            P = _clip(_polys([[f.at(*q) for q in r] for r in R]), page, AND)
            if P:
                doc.add("City", Shape(evenodd=True, path=_to_path(P), fill=c, stroke=ink, width=lw * 0.8, join="miter"))
    last = None
    for x0, y0, x1, y1 in B:
        a, b = to((x0 + x1) / 2, (y0 + y1) / 2, 0)
        if rng.random() < 0.1:
            continue                                                          # an open square
        g = ch([0.08, 0.14, 0.2])
        x0, y0, x1, y1 = x0 + g, y0 + g, x1 - g, y1 - g
        w, d = x1 - x0, y1 - y0
        z = max(0.7, 2.6 + 1.7 * math.sin(a / m * 5 + f1) + 1.7 * math.sin(b / m * 6 + f2) + v(-1.3, 2.4))
        if min(w, d) < 1.2:
            z *= 0.7
        c = ch([p for p in C if p != last])
        last = c
        T = Face(doc, "City", to(x0, y0, z), (w * C30 * u, w * 0.5 * u), (-d * C30 * u, d * 0.5 * u), page)
        L = Face(doc, "City", to(x0, y1, z), (w * C30 * u, w * 0.5 * u), (0, z * u), page)
        R = Face(doc, "City", to(x1, y1, z), (d * C30 * u, -d * 0.5 * u), (0, z * u), page)
        for f, q in ((T, c[0]), (L, c[0]), (R, c[1])):
            if f.P:
                doc.add("City", Shape(evenodd=True, path=_to_path(f.P), fill=q, stroke=ink, width=lw, join="round"))
        if rng.random() < 0.62 and z > 1.3:
            lite, deep = [p[0] for p in C if p != c], [p[1] for p in C if p != c]
            n = ch([2, 2, 3, 4, 5, 6])
            k = ch([0, 0, 1, 2])
            if k < 2:
                panes(L, w, z, n, lite)
            if k != 1:
                panes(R, d, z, max(2, round(n * d / w)), deep)
        elif rng.random() < 0.3 and min(w, d) > 1.3:                          # a smaller block on the roof
            e, h = 0.24, v(0.4, 1.0)
            c2 = ch([p for p in C if p != c])
            X0, Y0, X1, Y1 = x0 + w * e, y0 + d * e, x1 - w * e, y1 - d * e
            w2, d2 = X1 - X0, Y1 - Y0
            for f, q in ((Face(doc, "City", to(X0, Y0, z + h), (w2 * C30 * u, w2 * 0.5 * u), (-d2 * C30 * u, d2 * 0.5 * u), page), c2[0]), (Face(doc, "City", to(X0, Y1, z + h), (w2 * C30 * u, w2 * 0.5 * u), (0, h * u), page), c2[0]),
                         (Face(doc, "City", to(X1, Y1, z + h), (d2 * C30 * u, -d2 * 0.5 * u), (0, h * u), page), c2[1])):
                if f.P:
                    doc.add("City", Shape(evenodd=True, path=_to_path(f.P), fill=q, stroke=ink, width=lw, join="round"))
    title = "Colorful Isometric City Of Flat Towers With Mosaic Windows, Bright Skyline Of Blocks, Playful Urban Background"
    return doc, _out("mosaic_city", "City Of Colored Windows", title, ["Isometric Color City", "Mosaic Window Towers", "Bright Block Skyline"], "Towers whose windows are little colour charts.", ["isometric", "city", "towers", "buildings", "colorful", "windows", "skyline", "urban", "blocks", "flat"], [c[0] for c in C[:4]], ground)


# ---------------------------------------------------------------- shards of stripes
SHARD = [["#000000", "#ED1C24", "#F7902C", "#FFC814", "#006837", "#323296"], ["#0F0F1E", "#FF3C78", "#00BEC8", "#FFDC50", "#7850DC", "#FFFFFF"], ["#F5EBD7", "#D7372D", "#1E1E1E", "#2D6E8C", "#F0AA32", "#7DA08C"], ["#1E0A32", "#FF6432", "#FFB43C", "#E61E6E", "#5A28BE", "#28C8B4"],
         ["#0A2828", "#F0F0DC", "#FF7846", "#14A08C", "#F0C846", "#0A5A78"], ["#FFFFFF", "#0A0A0A", "#0050FF", "#FF2828", "#FFD200", "#00A050"]]


def _mesh(P):
    """Triangles between points (Delaunay)."""
    n = len(P)
    P = P + [(-1e5, -1e5), (3e5, -1e5), (-1e5, 3e5)]
    T = {(n, n + 1, n + 2)}

    def inside(t, p):
        (ax, ay), (bx, by), (cx, cy) = (P[i] for i in t)
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(d) < 1e-9:
            return True
        ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
        uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
        return (p[0] - ux) ** 2 + (p[1] - uy) ** 2 < (ax - ux) ** 2 + (ay - uy) ** 2
    for i in range(n):
        bad = [t for t in T if inside(t, P[i])]
        E = {}
        for t in bad:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                E[(min(a, b), max(a, b))] = E.get((min(a, b), max(a, b)), 0) + 1
        T -= set(bad)
        T |= {(a, b, i) for (a, b), q in E.items() if q == 1}
    return [t for t in sorted(T) if max(t) < n]


def stripe_shards(rng, W, H, pal=None):
    C = _colors(rng, SHARD)
    bg, C = C[0], C[1:]
    doc = Doc(W, H, bg)
    from .geoart import _stripes
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    n = rng.randint(9, 15)
    P = []
    for _ in range(900):
        p = (W * v(0.06, 0.94), H * v(0.06, 0.94))
        if len(P) < n and all(math.hypot(p[0] - q[0], p[1] - q[1]) > m * 0.2 for q in P):
            P.append(p)
    e = m * 0.12
    for i in range(4):
        t = (i + v(0.2, 0.8)) / 4
        P += [(W * t, -e), (W * t, H + e), (-e, H * t), (W + e, H * t)]
    P += [(-e, -e), (W + e, -e), (-e, H + e), (W + e, H + e)]
    T = _mesh(P)
    near = {}
    last = {}
    for t in T:
        Q = _clip(_polys([[P[i] for i in t]]), page, AND)
        if not Q:
            continue
        used = {last[k] for k in ((min(a, b), max(a, b)) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))) if k in last}
        c = ch([q for q in C + [bg, bg] if q not in used] or C)
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            last[(min(a, b), max(a, b))] = c
        near[t] = c
        _put(doc, "Shards", Q, c)
        k = rng.random()
        if k < 0.68:                                                          # stripes, along one of the sides or from a corner
            a, b = P[t[0]], P[t[1]]
            ang = math.atan2(b[1] - a[1], b[0] - a[0]) + ch([0, 0, math.pi / 2, 0.5])
            c2 = ch([q for q in C + [bg] if q != c])
            step = m * ch([0.018, 0.026, 0.036, 0.055])
            _put(doc, "Stripes", _stripes(Q, ang, step, ch([0.35, 0.5, 0.5, 0.22])), c2)
    # ---- larger shards of stripes that run on over the others
    core = list(range(n))
    over = []
    for _ in range(rng.randint(3, 5)):
        for _t in range(60):                                                  # from corner to corner, so they start and stop where the others do
            i, j, k = rng.sample(range(len(P)), 3)
            i = ch(core)
            x, y = P[i]
            a, b = math.atan2(P[j][1] - y, P[j][0] - x), math.atan2(P[k][1] - y, P[k][0] - x)
            w = (b - a + math.pi) % TAU - math.pi
            L = [math.hypot(P[q][0] - x, P[q][1] - y) for q in (j, k)]
            if 0.25 < abs(w) < 0.75 and min(L) > m * 0.38 and max(L) < m * 1.1 and not any(_clip(_polys([[P[i], P[j], P[k]]]), q, AND) for q in over):
                break
        else:
            break
        tri = [P[i], P[j], P[k]]
        over.append(_polys([tri]))
        Q = _clip(_polys([tri]), page, AND)
        ang = a + ch([w / 2 + math.pi / 2, 0, w, w / 2 + 1.1])
        step = m * ch([0.03, 0.045, 0.06])
        A = _stripes(Q, ang, step, ch([0.4, 0.5, 0.2]))
        _put(doc, "Stripes", A, ch(C + [bg]))
    seal(doc, W, H)
    title = "Sharp Triangles Filled With Colorful Stripes, Folded Paper Facets In Bold Colors, Dynamic Geometric Line Background"
    return doc, _out("stripe_shards", "Shards Of Stripes", title, ["Striped Triangle Facets", "Bold Stripe Shards", "Dynamic Triangle Pattern"], "Triangles meet at sharp points, each with its own stripes.", ["triangles", "stripes", "facets", "shards", "bold", "lines", "dynamic", "geometric", "colorful", "origami"], C[:4], bg)


# ---------------------------------------------------------------- the toy machine
TOY = [("#1E0F32", ["#5F2DAA", "#A06EDC", "#FFFFFF", "#F0AF1E", "#DC2341", "#82C828", "#3C8CC8", "#F07DB4"]), ("#142332", ["#1E6478", "#50B4AA", "#FFFFF0", "#FF7846", "#FFC83C", "#C83250", "#A0D7D2", "#28466E"]), ("#28140F", ["#C8502D", "#F0A03C", "#FFF0D7", "#2D6E64", "#8C2D37", "#F0C8A0", "#3C465F", "#A0B478"]),
       ("#0F1446", ["#2850E6", "#64B4FF", "#FFFFFF", "#FF50A0", "#FFDC3C", "#00C8A0", "#8C50F0", "#FF8246"])]


def toy_machine(rng, W, H, pal=None):
    ink, C = _colors(rng, TOY)
    doc = Doc(W, H, ink)
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    u = m * ch([0.085, 0.1])
    B, to = _ground(rng, W, H, u, 1.7, 4.0, 4.6)
    lw = m * 0.0021
    main = [C[0], C[1], C[2], C[0]]

    def piece(P, c, layer="Machine", w=1.0):
        P = _clip(P, page, AND)
        if P:
            doc.add(layer, Shape(evenodd=True, path=_to_path(P), fill=c, stroke=ink, width=lw * w, join="round"))

    def ball(x, y, r, c):
        """A shiny ball: a dark rim, softer towards the light."""
        if x + r < 0 or x - r > W or y + r < 0 or y - r > H:
            return
        d = mix(c, ink, 0.45)
        n = 9 if r > m * 0.012 else 5
        piece(_polys([_ell(x, y, r, r, n=56)]), d)
        for i in range(1, n):
            t = i / n
            q = r * (0.98 - 0.86 * t)
            _put(doc, "Machine", _clip(_polys([_ell(x - r * 0.34 * t, y - r * 0.38 * t, q, q, n=44)]), page, AND), blend([d, c, c, mix(c, "#FFFFFF", 0.5)], t))
        _put(doc, "Machine", _clip(_polys([_ell(x - r * 0.36, y - r * 0.42, r * 0.13, r * 0.1, n=24)]), page, AND), "#FFFFFF")

    def rail(f, u0, w0, u1, w1, c, across):
        """A rounded bar: light on one edge, dark on the other."""
        P = _polys([[f.at(u0, w0), f.at(u1, w0), f.at(u1, w1), f.at(u0, w1)]])
        piece(P, c)
        q = 0.24
        lit, dim = ((u0, w0, u0 + (u1 - u0) * q, w1), (u1 - (u1 - u0) * q, w0, u1, w1)) if across else ((u0, w0, u1, w0 + (w1 - w0) * q), (u0, w1 - (w1 - w0) * q, u1, w1))
        s = lw * 0.5
        for (a, b, c_, d), k in ((lit, mix(c, "#FFFFFF", 0.42)), (dim, mix(c, ink, 0.32))):
            R = _polys([[f.at(a, b), f.at(c_, b), f.at(c_, d), f.at(a, d)]])
            from .geoart5 import _off
            _put(doc, "Machine", _clip(_off(R, -s), page, AND), k)

    def panel(f, w, h, dark, depth=0):
        """Dress a face of w by h units."""
        if not f.P or w < 0.05 or h < 0.05:
            return
        tint = lambda c: mix(c, ink, dark)
        L = rng.sample(C, len(C))
        K = ["rails", "rails", "tiles", "balls", "frames", "button", "plain", "split", "split", "beads"]
        if w * h < 0.8:
            K = ["plain", "button", "rails", "tiles"]
        if depth == 0 and w * h > 2.0:
            K = ["split", "split", "rails", "frames", "balls", "tiles"]
        k = ch(K)
        whole = _polys([[f.at(0, 0), f.at(1, 0), f.at(1, 1), f.at(0, 1)]])
        sub = lambda u0, w0, u1, w1: Face(doc, "Machine", f.at(u0, w0), (f.a[0] * (u1 - u0), f.a[1] * (u1 - u0)), (f.b[0] * (w1 - w0), f.b[1] * (w1 - w0)), page)
        if k == "split" and depth < 3:
            q = ch([0.33, 0.5, 0.67])
            if w > h:
                panel(sub(0, 0, q, 1), w * q, h, dark, depth + 1)
                panel(sub(q, 0, 1, 1), w * (1 - q), h, dark, depth + 1)
            else:
                panel(sub(0, 0, 1, q), w, h * q, dark, depth + 1)
                panel(sub(0, q, 1, 1), w, h * (1 - q), dark, depth + 1)
            return
        base = tint(ch(main))
        piece(whole, base)
        if k == "rails":
            across = rng.random() < 0.5
            n = max(3, round((w if across else h) / ch([0.17, 0.22, 0.3])))
            two = ch([L[:2], L[:2], L[:5], [C[0], C[1]], [C[2], C[0]]])
            for i in range(n):
                c = tint(two[i % len(two)])
                rail(f, *((i / n, 0, (i + 1) / n, 1) if across else (0, i / n, 1, (i + 1) / n)), c, across)
        elif k == "tiles":
            s = ch([0.26, 0.34])
            nx, ny = max(2, round(w / s)), max(2, round(h / s))
            pick = ch([L[:3], [C[2]], [L[0]], [L[0], C[2]]])
            for i in range(nx):
                for j in range(ny):
                    c = tint(ch(pick) if len(pick) != 2 else pick[(i + j) % 2])
                    piece(_polys([[f.at((i + a) / nx, (j + b) / ny) for a, b in ((0.05, 0.05), (0.95, 0.05), (0.95, 0.95), (0.05, 0.95))]]), c, w=0.7)
        elif k == "frames":
            n = max(2, min(5, int(min(w, h) / 0.24)))
            two = ch([[C[2], C[0]], L[:3], [L[0], C[2]]])
            for i in range(n):
                e = i * 0.5 / (n + 0.3)
                piece(_polys([[f.at(e, e), f.at(1 - e, e), f.at(1 - e, 1 - e), f.at(e, 1 - e)]]), tint(two[i % len(two)]))
            if rng.random() < 0.5:
                x, y = f.at(0.5, 0.5)
                ball(x, y, min(w, h) * u * 0.11, L[4])
        elif k in ("balls", "beads"):
            s = ch([0.42, 0.55, 0.7]) if k == "balls" else 0.3
            nx, ny = max(1, round(w / s)), max(1, round(h / s))
            if k == "beads":
                if w > h:
                    ny = 1
                else:
                    nx = 1
            pick = ch([[L[0]], [L[0], C[2]], L[:4]])
            r = min(w / nx, h / ny, 0.75) * u * (0.36 if k == "balls" else 0.38)
            for j in range(ny):
                for i in range(nx):
                    if k == "balls" and len(pick) == 4 and rng.random() < 0.2:
                        continue
                    x, y = f.at((i + 0.5) / nx, (j + 0.5) / ny)
                    ball(x, y, r * (v(0.55, 1) if len(pick) == 4 else 1), ch(pick) if len(pick) != 2 else pick[(i + j) % 2])
        elif k == "button":
            q = min(w, h)
            P = lambda r: _polys([[f.at(0.5 + r * q * math.cos(t) / w, 0.5 + r * q * math.sin(t) / h) for t in (TAU * i / 64 for i in range(64))]])
            piece(P(0.36), tint(L[0]))
            piece(P(0.25), tint(L[1]))
            if q > 0.6:
                x, y = f.at(0.5, 0.5)
                ball(x, y, q * u * 0.13, L[2])
        elif w * h > 0.3 and rng.random() < 0.6:
            n = ch([2, 3, 4])
            for i in range(n):
                for j in range(n):
                    x, y = f.at((i + 0.5) / n, (j + 0.5) / n)
                    piece(_polys([_ell(x, y, u * 0.045, u * 0.045, n=24)]), ink if base != ink else C[2], w=0.3)

    def block(x0, y0, x1, y1, z0, z1):
        w, d, h = x1 - x0, y1 - y0, z1 - z0
        T = Face(doc, "Machine", to(x0, y0, z1), (w * C30 * u, w * 0.5 * u), (-d * C30 * u, d * 0.5 * u), page)
        L = Face(doc, "Machine", to(x0, y1, z1), (w * C30 * u, w * 0.5 * u), (0, h * u), page)
        R = Face(doc, "Machine", to(x1, y1, z1), (d * C30 * u, -d * 0.5 * u), (0, h * u), page)
        panel(L, w, h, 0.0)
        panel(R, d, h, 0.22)
        return T, w, d
    for x0, y0, x1, y1 in B:
        z = ch([0.6, 1.0, 1.5, 2.1, 2.8, 3.6])
        T, w, d = block(x0, y0, x1, y1, 0, z)
        if min(w, d) > 1.5 and rng.random() < 0.4:                            # something smaller stands on it
            piece(_polys([[T.at(0, 0), T.at(1, 0), T.at(1, 1), T.at(0, 1)]]), C[2] if rng.random() < 0.5 else C[1])
            e = v(0.16, 0.26) * min(w, d)
            T2, w2, d2 = block(x0 + e, y0 + e, x1 - e, y1 - e, z, z + v(0.4, 0.9))
            panel(T2, w2, d2, 0.0)
        else:
            panel(T, w, d, 0.0)
    title = "Isometric Toy Machine Packed With Ridges, Balls, Buttons And Tiles, Intricate Colorful 3D Block Maze Illustration"
    return doc, _out("toy_machine", "The Toy Machine", title, ["Intricate Isometric Blocks", "Colorful Toy City", "Detailed Block Maze"], "Blocks packed with ridges, balls, buttons and tiles.", ["isometric", "intricate", "toy", "blocks", "balls", "machine", "maze", "detailed", "colorful", "3d"], C[:4], ink)


# ---------------------------------------------------------------- beams in a frame
BEAM = [("#2B3285", "#FF96B0", "#FC6786", "#1A1C42", "#FF96B0", "#87002D"), ("#F2C230", "#F5F0E6", "#E6452D", "#7A1E28", "#F5F0E6", "#D2963C"), ("#0F5A5A", "#F0E6C8", "#FFAA50", "#0A2832", "#FFAA50", "#C85A32"), ("#F0DCD2", "#5A78F0", "#A0C8FF", "#1E1E64", "#5A78F0", "#1E1E64"),
        ("#141428", "#00E6B4", "#F0FFF0", "#3C3CC8", "#3C3CC8", "#00B496"), ("#FF6E50", "#FFE6B4", "#FFFFFF", "#5A1E64", "#FFE6B4", "#5A1E64"), ("#C8DCC8", "#FF8264", "#FFC8AA", "#2D4B46", "#2D4B46", "#50786E")]


def beam_frame(rng, W, H, pal=None):
    bg, left, top, right, f1, f2 = _colors(rng, BEAM)
    doc = Doc(W, H, bg)
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    e = m * v(0.055, 0.08)
    view = _polys([[(e, e), (W - e, e), (W - e, H - e), (e, H - e)]])
    s = m * ch([0.052, 0.062, 0.072])
    az, el = v(0.55, 1.0), v(0.3, 0.52)
    # x runs to the lower right, y to the lower left, z up
    X, Y, Z = (math.sin(az) * s, math.cos(az) * math.sin(el) * s), (-math.cos(az) * s, math.sin(az) * math.sin(el) * s), (0, -math.cos(el) * s)
    N = int(max(W / (X[0] - Y[0]), H / (X[1] + Y[1] + -Z[1])) * 1.0) + 3
    V = set()
    at = lambda x, y, z: (W / 2 + X[0] * x + Y[0] * y, H / 2 + X[1] * x + Y[1] * y + Z[1] * z)
    inside = lambda p, k=0.0: e + W * k < at(*p)[0] < W - e - W * k and e + H * k < at(*p)[1] < H - e - H * k
    step = 3
    cols, rows = max(2, round(W / m * 2)), max(2, round(H / m * 2))
    spots = [((i + 0.5) / cols, (j + 0.5) / rows) for i in range(cols) for j in range(rows)]
    rng.shuffle(spots)
    for b, (su, sw) in enumerate(spots):                                                        # each beam wanders at right angles, keeping clear of the rest
        for _ in range(400):
            p = tuple(step * rng.randint(-N // 2, N // 2) for _ in range(3))
            if inside(p, 0.06) and abs(at(*p)[0] / W - su) < 0.6 / cols and abs(at(*p)[1] / H - sw) < 0.6 / rows and not any(q in V for q in (p, (p[0] + 1, p[1], p[2]), (p[0], p[1], p[2] + 1))):
                break
        else:
            continue
        a0 = None
        for leg in range(rng.randint(3, 6)):
            a = ch([i for i in range(3) if i != a0])
            a0 = a
            d = ch([-1, 1])
            t = tuple(c + (d * 6 if i == a else 0) for i, c in enumerate(p))
            if not inside(t):
                d = -d
            L = step * rng.randint(2, 4)
            if leg == 0 and rng.random() < 0.6:
                L = step * 9                                                  # some come in from outside
            for i in range(L + 1):
                V.add(tuple(c + (d * i if j == a else 0) for j, c in enumerate(p)))
            p = tuple(c + (d * L if j == a else 0) for j, c in enumerate(p))
    # ---- back to front, cutting away what each cube hides; every tone ends up in one piece
    R = {left: [], top: [], right: []}
    ring = lambda *q: [at(*p) for p in q]
    for x, y, z in sorted(V, key=lambda p: (p[0] * math.cos(az) + p[1] * math.sin(az)) * math.cos(el) + p[2] * math.sin(el)):
        F = []
        if (x, y, z + 1) not in V:
            F.append((top, ring((x, y, z + 1), (x + 1, y, z + 1), (x + 1, y + 1, z + 1), (x, y + 1, z + 1))))
        if (x, y + 1, z) not in V:
            F.append((left, ring((x, y + 1, z), (x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x, y + 1, z + 1))))
        if (x + 1, y, z) not in V:
            F.append((right, ring((x + 1, y, z), (x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x + 1, y, z + 1))))
        for c, r in F:
            P = _clip(_polys([r]), view, AND)
            if not P:
                continue
            for k in R:
                if k != c and R[k]:
                    R[k] = _clip(R[k], P, SUB)
            R[c] = _union(R[c] + P)
    from .geoart5 import _off
    for c, P in R.items():
        P = _clip(_off(_off(P, m * 0.0006), -m * 0.0006), view, AND)          # closes hairs between the cubes
        _put(doc, "Beams", P, c)
    for P, c in (([(0, 0), (W, 0), (W - e, e), (e, e)], f1), ([(0, H), (W, H), (W - e, H - e), (e, H - e)], f1), ([(0, 0), (e, e), (e, H - e), (0, H)], f2), ([(W, 0), (W - e, e), (W - e, H - e), (W, H)], f2)):
        _put(doc, "Frame", _polys([P]), c)
    seal(doc, W, H)
    title = "Crossing Beams That Turn In Space Inside A Bevelled Frame, Three Tone Isometric Illusion, Minimal Geometric Poster"
    return doc, _out("beam_frame", "Beams In A Frame", title, ["Geometric Beam Maze", "Three Tone Illusion", "Crossing Beams Poster"], "Beams turn corners in space behind a bevelled frame.", ["beams", "isometric", "illusion", "frame", "minimal", "architecture", "maze", "geometric", "poster", "flat color"], [bg, left, top, right], bg)


STYLES = {"sign_cubes": "Cubes with loud signs", "grain_forms": "Neon grain collage", "holo_blocks": "Holographic blocks", "nineties_wall": "Nineties color wall", "tri_tunnel": "Triangle tunnel", "mosaic_city": "City of colored windows", "stripe_shards": "Shards of stripes", "toy_machine": "The toy machine", "beam_frame": "Beams in a frame"}
GENERATORS = {"sign_cubes": sign_cubes, "grain_forms": grain_forms, "holo_blocks": holo_blocks, "nineties_wall": nineties_wall, "tri_tunnel": tri_tunnel, "mosaic_city": mosaic_city, "stripe_shards": stripe_shards, "toy_machine": toy_machine, "beam_frame": beam_frame}
