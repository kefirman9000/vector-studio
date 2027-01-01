"""Signs for the bling letters: the warning signs that stand on labs, barrels and fences, and a few emblems of the street. Each is an outline of one or more
pieces, 1 from its middle to its edge, that is then made of metal and stones like a letter (bling.py)."""
import math

import pyclipper as pc

TAU = math.tau
KINDS = {"none": "None", "auto": "Random", "biohazard": "Biohazard", "radio": "Radioactive", "volt": "High voltage", "poison": "Poison (skull and bones)", "fire": "Flammable", "aim": "Crosshair", "skull": "Skull", "crown": "Crown", "dollar": "Dollar", "star": "Star"}
HAZARD = ("biohazard", "biohazard", "radio", "radio", "volt", "poison", "fire")
NAMES = {"biohazard": "Biohazard Symbol", "radio": "Radioactive Symbol", "volt": "High Voltage Sign", "poison": "Poison Skull and Crossbones", "fire": "Flammable Sign", "aim": "Crosshair", "skull": "Skull", "crown": "Crown", "dollar": "Dollar Sign", "star": "Star"}
K = 100000


def _do(how, A, B):
    o = pc.Pyclipper()
    o.AddPaths([q for q in A if len(q) > 2], pc.PT_SUBJECT, True)
    if B:
        o.AddPaths([q for q in B if len(q) > 2], pc.PT_CLIP, True)
    return o.Execute(how, pc.PFT_NONZERO, pc.PFT_NONZERO)


def _or(*L):
    return _do(pc.CT_UNION, [q for P in L for q in P], [])


def _less(A, *L):
    return _do(pc.CT_DIFFERENCE, A, [q for P in L for q in P])


def _and(A, B):
    return _do(pc.CT_INTERSECTION, A, B)


def _poly(P):
    q = [(int(x * K), int(y * K)) for x, y in P]
    return [q if pc.Orientation(q) else q[::-1]]


def _oval(x, y, a, b=None, n=120, turn=0.0):
    b = a if b is None else b
    c, s = math.cos(turn), math.sin(turn)
    return _poly([(x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c) for t in (TAU * i / n for i in range(n))])


def _off(P, d, round_=True):
    o = pc.PyclipperOffset(4, 60)
    o.AddPaths(P, pc.JT_ROUND if round_ else pc.JT_MITER, pc.ET_CLOSEDPOLYGON)
    return o.Execute(d * K)


def _soft(P, r):
    """Its corners rounded, both ways."""
    return _off(_off(_off(P, -r), 2 * r), -r)


def _bar(x0, y0, x1, y1, w):
    d = math.hypot(x1 - x0, y1 - y0)
    u, v = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2
    return _poly([(x0 + u, y0 + v), (x1 + u, y1 + v), (x1 - u, y1 - v), (x0 - u, y0 - v)])


def _sector(r0, r1, a0, a1, n=40):
    return _poly([(r1 * math.cos(a0 + (a1 - a0) * i / n), r1 * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)] + [(r0 * math.cos(a1 + (a0 - a1) * i / n), r0 * math.sin(a1 + (a0 - a1) * i / n)) for i in range(n + 1)])


def _biohazard():
    """After the measures it is given in: three open rings that meet in the middle, and a ring that runs through them."""
    u = 1 / 26.0
    up = [-math.pi / 2 + TAU * i / 3 for i in range(3)]
    at = lambda r, a: (r * u * math.cos(a), r * u * math.sin(a))
    P = _or(*[_oval(*at(11, a), 15 * u) for a in up])
    P = _less(P, *[_oval(*at(15, a), 10.5 * u) for a in up])
    P = _less(P, _oval(0, 0, 3 * u), *[_bar(0, 0, *at(9, a), 1.3 * u) for a in up], *[_bar(*at(20, a), *at(32, a), 4.6 * u) for a in up])
    ring = _less(_oval(0, 0, 13.6 * u), _oval(0, 0, 9.9 * u))
    ring = _and(ring, _or(*[_oval(*at(15, a), 9.3 * u) for a in up]))
    return _off(_or(P, ring), 0.012)


def _radio():
    P = _or(_oval(0, 0, 0.145), *[_sector(0.235, 0.80, -math.pi / 2 + math.pi / 6 + TAU * i / 3, -math.pi / 2 + math.pi / 2 + TAU * i / 3) for i in range(3)])
    return _or(_soft(P, 0.012), _less(_oval(0, 0, 1.0), _oval(0, 0, 0.885)))


def _three(w=0.13):
    """The frame of a warning sign: a triangle with round corners."""
    T = _off(_poly([(0.80 * math.cos(-math.pi / 2 + TAU * i / 3), 0.80 * math.sin(-math.pi / 2 + TAU * i / 3)) for i in range(3)]), 0.24)
    return _less(T, _off(T, -w))


def _volt():
    bolt = _poly([(0.10, -0.56), (-0.24, 0.10), (-0.02, 0.10), (-0.12, 0.60), (0.27, -0.12), (0.04, -0.12), (0.20, -0.56)])
    return _or(_three(), [[(int(x * 0.98), int(y * 0.86 + 0.02 * K)) for x, y in q] for q in _soft(bolt, 0.008)])


def _flame(k=1.0, dx=0.0, dy=0.0):
    A = [(0.00, 0.62), (0.26, 0.55), (0.42, 0.34), (0.42, 0.08), (0.30, -0.16), (0.24, 0.02), (0.17, 0.05), (0.18, -0.20), (0.06, -0.46), (-0.12, -0.62), (-0.06, -0.36), (-0.16, -0.14), (-0.24, 0.00), (-0.29, -0.13), (-0.40, 0.06), (-0.43, 0.30), (-0.30, 0.52)]
    n, out = len(A), []
    for i in range(n):                                                        # a smooth line through them
        p0, p1, p2, p3 = (A[(i + j - 1) % n] for j in range(4))
        for t in (j / 10 for j in range(10)):
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) * k + e for a, b, c, d, e in ((p0[0], p1[0], p2[0], p3[0], dx), (p0[1], p1[1], p2[1], p3[1], dy))))
    return _poly(out)


def _fire():
    return _or(_three(), _less(_flame(0.70, 0.0, 0.07), _flame(0.30, 0.02, 0.24)))


def _head(k=1.0, dy=0.0):
    """A skull from the front."""
    P = _or(_oval(0, -0.20, 0.66, 0.62), _soft(_poly([(-0.40, 0.10), (0.40, 0.10), (0.36, 0.74), (-0.36, 0.74)]), 0.06), _oval(-0.44, 0.13, 0.19, 0.17), _oval(0.44, 0.13, 0.19, 0.17))
    P = _soft(P, 0.03)
    eye = _oval(-0.255, -0.04, 0.215, 0.185, turn=0.30)
    eye2 = [[(-x, y) for x, y in q][::-1] for q in eye]
    nose = _soft(_poly([(0, 0.14), (0.105, 0.34), (0.03, 0.36), (0, 0.32), (-0.03, 0.36), (-0.105, 0.34)]), 0.012)
    teeth = [_bar(x, 0.52, x, 0.80, 0.036) for x in (-0.18, 0.0, 0.18)]
    P = _less(P, eye, eye2, nose, *teeth)
    return [[(int(x * k), int(y * k + dy * K)) for x, y in q] for q in P]


def _poison():
    head = _head(0.76, -0.30)
    B = []
    for s in (-1, 1):
        a, b = (-0.80 * s, 0.30), (0.80 * s, 0.86)
        B += [_bar(*a, *b, 0.15)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        u, v = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        for (x, y), t in ((a, -1), (b, 1)):
            B += [_oval(x + t * 0.04 * u - 0.095 * v * e, y + t * 0.04 * v + 0.095 * u * e, 0.115) for e in (-1, 1)]
    solid = _off(_oval(0, -0.45, 0.50, 0.47), 0.05)
    bones = _less(_soft(_or(*B), 0.015), _off(head, 0.055), solid)
    return _or(head, [q for q in bones if abs(pc.Area(q)) > 0.004 * K * K])


def _aim():
    P = _less(_oval(0, 0, 0.80), _oval(0, 0, 0.66))
    P = _or(P, *[_bar(0.42 * c, 0.42 * s, 1.0 * c, 1.0 * s, 0.13) for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))])
    return _or(P, _oval(0, 0, 0.13))


def _crown():
    P = _poly([(-0.80, 0.44), (-0.94, -0.36), (-0.50, 0.02), (-0.40, -0.52), (-0.14, -0.06), (0, -0.66), (0.14, -0.06), (0.40, -0.52), (0.50, 0.02), (0.94, -0.36), (0.80, 0.44)])
    P = _or(_soft(P, 0.012), _oval(-0.94, -0.40, 0.095), _oval(-0.40, -0.56, 0.095), _oval(0, -0.70, 0.115), _oval(0.40, -0.56, 0.095), _oval(0.94, -0.40, 0.095))
    return _or(P, _soft(_poly([(-0.82, 0.53), (0.82, 0.53), (0.80, 0.74), (-0.80, 0.74)]), 0.03))


def _dollar():
    from . import bling
    G, w = bling._glyphs("$", "abril", 0.02)
    P = [q for g in G for q in g]
    ys = [y for q in P for _x, y in q]
    k, y0 = 2 / (max(ys) - min(ys)), (max(ys) + min(ys)) / 2
    return [[(int((x - w / 2) * k * K), int((y - y0) * k * K)) for x, y in q] for q in P]


def _star():
    P = _soft(_poly([((1 if i % 2 == 0 else 0.44) * math.cos(-math.pi / 2 + TAU * i / 10), (1 if i % 2 == 0 else 0.44) * math.sin(-math.pi / 2 + TAU * i / 10)) for i in range(10)]), 0.02)
    return _or(_less(P, _off(P, -0.10)), _off(P, -0.17))


_MAKE = {"biohazard": _biohazard, "radio": _radio, "volt": _volt, "poison": _poison, "fire": _fire, "aim": _aim, "skull": _head, "crown": _crown, "dollar": _dollar, "star": _star}
_KEPT = {}


def letter(kind, x, y, r):
    """The sign on the page, as [polygons of a piece], its middle at (x, y), 2 r wide or high."""
    from .overprint import SC
    if kind not in _KEPT:
        P = pc.SimplifyPolygons(_MAKE[kind](), pc.PFT_EVENODD)
        X, Y = [a for q in P for a, _b in q], [b for q in P for _a, b in q]
        cx, cy, k = (min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2, 2 / max(max(X) - min(X), max(Y) - min(Y))
        _KEPT[kind] = [[((a - cx) * k, (b - cy) * k) for a, b in q] for q in P]
    P = [[(int((x + a * r) * SC), int((y + b * r) * SC)) for a, b in q] for q in _KEPT[kind]]
    from .bling import _pieces
    return _pieces(P)

from . import japanart  # noqa: E402  (signs from Japan: japanart.py)

KINDS.update(japanart.SIGNS)
NAMES.update(japanart.TITLES)
_MAKE.update(japanart.MAKE)
