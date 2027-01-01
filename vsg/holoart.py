"""Things blown up of holographic foil, like the letters of holo.py: hearts, lips, bows, butterflies, padlocks, teddies ... One of them alone, a sheet of them, or some round a word."""
import math
import random

import numpy as np
import pyclipper as pc

from .airscenes import circ, smooth, stroke
from .core import Doc, Shape, mix
from .metalfin import off
from .overprint import SC, _to_path

TAU, F = math.tau, np.float32
U = 20000                                                                     # clipper's measure while a thing is put together
NAMES = {"heart": "Heart", "two": "Two Hearts", "arrow": "Heart With Arrow", "winged": "Winged Heart", "sacred": "Flaming Heart", "lips": "Lips", "bow": "Bow", "butterfly": "Butterfly", "cherries": "Cherries", "lock": "Heart Padlock", "key": "Heart Key",
         "letter": "Love Letter", "flower": "Flower", "rose": "Rose", "teddy": "Teddy Bear", "smiley": "Smiley With Heart Eyes", "chat": "Chat Bubble With Heart", "lolly": "Lollipop", "crown": "Crown", "ring": "Diamond Ring", "xo": "XO", "star": "Star", "spark": "Sparkle",
         "bolt": "Lightning Bolt", "moon": "Moon", "planet": "Ringed Planet", "cloud": "Cloud"}
LOVE = ["heart", "two", "arrow", "winged", "sacred", "lips", "bow", "butterfly", "cherries", "lock", "key", "letter", "flower", "rose", "teddy", "smiley", "chat", "lolly", "crown", "ring", "xo", "star", "spark"]
Y2K = ["heart", "star", "butterfly", "flower", "smiley", "cherries", "spark", "bolt", "moon", "planet", "cloud", "lips", "bow", "crown", "chat", "lolly"]


def _named():
    from .holoanimals import NAMES as zoo
    from .holothings import NAMES as more
    return {**more, **zoo}


_all = lambda: list(_named())


def _before():
    from .holothings import NAMES as more
    return list(more)


_SMALL = {"Halloween": ["star", "spark", "bat"], "Christmas": ["star", "spark", "snowflake"], "Easter": ["heart", "flower", "spark"], "Birthday Party": ["star", "heart", "spark"], "Lucky Charm": ["star", "heart", "spark"]}
THINGS = {"auto": "Random", **{k: v.capitalize() for k, v in NAMES.items()}}


def _u(*R):
    """Rings that grow together."""
    from .airscenes import union
    return [[(x / U, y / U) for x, y in r] for r in union([[(int(x * U), int(y * U)) for x, y in q] for q in R])]


def _line(P, w):
    """A line of one breadth with round ends."""
    return _u(stroke(P, w, False), circ(*P[0], w / 2, 24), circ(*P[-1], w / 2, 24))


def _turn(R, x=0.0, y=0.0, k=1.0, a=0.0, flip=False):
    c, s = math.cos(a) * k, math.sin(a) * k
    return [[(x + (-u if flip else u) * c - v * s, y + (-u if flip else u) * s + v * c) for u, v in r] for r in R]


def _oval(x, y, a, b, turn=0.0, n=60):
    c, s = math.cos(turn), math.sin(turn)
    return [[(x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c) for t in (TAU * i / n for i in range(n))]]


def _heart(k=1.0, x=0.0, y=0.0, a=0.0):
    return _turn([[(0.0605 * 16 * math.sin(t) ** 3, -0.0605 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - 0.10) for t in (TAU * i / 90 for i in range(90))]], x, y, k, a)


def _round(R, k):
    """Corners made round."""
    P = [[(int(x * U), int(y * U)) for x, y in r] for r in R]
    f = U / SC
    return [[(x / U, y / U) for x, y in r] for r in off(off(off(P, -k * f), 2 * k * f), -k * f)]


_MADE = {}


def parts(kind):
    """What a thing is put together of, from the back to the front: (rings, what it is: a foil, the other foil, ink)."""
    if kind in _MADE:
        return _MADE[kind]
    from . import holoanimals, holothings
    for more in (holothings.MORE, holoanimals.MORE):
        if kind in more:
            _MADE[kind] = more[kind]()
            return _MADE[kind]
    A, B, I = "a", "b", "ink"
    if kind == "heart":
        return [(_heart(), A)]
    if kind == "two":
        return [(_heart(0.74, 0.34, -0.20, 0.24), B), (_heart(0.74, -0.28, 0.14, -0.22), A)]
    if kind == "arrow":
        d = (math.cos(-0.5), math.sin(-0.5))
        at = lambda t, n=0.0: (d[0] * t - d[1] * n, d[1] * t + d[0] * n)
        P = [(_line([at(-1.12), at(0.2)], 0.085), B), (_heart(0.80), A), (_line([at(0.42), at(1.0)], 0.085), B), (_round([[at(1.28), at(0.90, 0.21), at(0.98), at(0.90, -0.21)]], 0.02), B)]
        for s in (-1, 1):
            P += [(_round([[at(-1.16 + k, 0.02 * s), at(-1.30 + k, 0.23 * s), at(-1.14 + k, 0.23 * s), at(-1.00 + k, 0.02 * s)]], 0.02), B) for k in (0.0, 0.18)]
        return P
    if kind == "winged":
        P = []
        for s in (False, True):
            for i, (L, a) in enumerate(((0.62, 0.42), (0.80, 0.10), (0.98, -0.20), (1.06, -0.52))):
                f = smooth([(0.16, -0.05), (0.30 + 0.30 * L, -0.16), (0.24 + L, -0.10), (0.20 + 0.96 * L, 0.06), (0.30 + 0.45 * L, 0.11), (0.16, 0.08)], 8)
                P.append((_turn(_turn([f], a=a), y=-0.02, flip=s), B))
        return P + [(_heart(0.64, 0, 0.05), A)]
    if kind == "sacred":
        fl = smooth([(0.0, 0.10), (-0.34, -0.20), (-0.40, -0.62), (-0.22, -0.50), (-0.16, -0.92), (0.04, -1.22), (0.08, -0.84), (0.24, -0.66), (0.34, -0.84), (0.42, -0.46), (0.28, -0.14)], 8)
        inner = smooth([(0.0, 0.05), (-0.18, -0.22), (-0.10, -0.46), (0.02, -0.74), (0.10, -0.48), (0.20, -0.24)], 8)
        return [([fl], B), ([inner], A), (_heart(0.80, 0, 0.26), A)]
    if kind == "lips":
        up = smooth([(-1.06, 0.02), (-0.66, -0.34), (-0.28, -0.55), (0.0, -0.40), (0.28, -0.55), (0.66, -0.34), (1.06, 0.02), (0.62, 0.02), (0.26, -0.10), (0.0, -0.02), (-0.26, -0.10), (-0.62, 0.02)], 8)
        low = smooth([(-0.98, 0.10), (-0.60, 0.11), (-0.26, 0.02), (0.0, 0.09), (0.26, 0.02), (0.60, 0.11), (0.98, 0.10), (0.68, 0.44), (0.30, 0.64), (0.0, 0.68), (-0.30, 0.64), (-0.68, 0.44)], 8)
        gap = smooth([(-0.98, 0.05), (-0.3, -0.2), (0.3, -0.2), (0.98, 0.05), (0.4, 0.3), (-0.4, 0.3)], 8)
        return [([gap], I), ([low], A), ([up], A)]
    if kind == "bow":
        P = []
        for s in (False, True):
            P.append((_turn(_round([[(0.02, 0.04), (0.26, 0.10), (0.56, 0.62), (0.70, 1.00), (0.44, 0.88), (0.26, 1.04), (0.10, 0.50)]], 0.05), flip=s), A))
        for s in (False, True):
            P.append((_turn([smooth([(0.08, -0.06), (0.42, -0.48), (0.86, -0.66), (1.10, -0.40), (1.06, 0.06), (0.84, 0.30), (0.46, 0.20), (0.08, 0.10)], 8)], flip=s), A))
            P.append((_turn([smooth([(0.30, -0.05), (0.60, -0.24), (0.86, -0.26), (0.84, -0.06), (0.60, 0.04)], 8)], flip=s), I))
        return P + [(_round([[(-0.19, -0.20), (0.19, -0.20), (0.21, 0.20), (-0.21, 0.20)]], 0.09), B)]
    if kind == "butterfly":
        P = []
        for s in (False, True):
            P.append((_turn([smooth([(0.05, 0.02), (0.42, 0.04), (0.74, 0.28), (0.72, 0.66), (0.50, 0.90), (0.26, 0.66), (0.10, 0.34)], 8)], flip=s), A))
            P.append((_turn([smooth([(0.05, 0.06), (0.16, -0.36), (0.50, -0.82), (0.92, -0.92), (1.10, -0.56), (0.92, -0.08), (0.50, 0.12)], 8)], flip=s), A))
            P.append((_turn(_oval(0.66, -0.50, 0.17, 0.24, 0.6), flip=s), B))
            P.append((_turn(_oval(0.46, 0.44, 0.12, 0.17, -0.5), flip=s), B))
            P.append((_turn(_line([(0.03, -0.36), (0.10, -0.62), (0.24, -0.80)], 0.035), flip=s), B))
        return P + [(_line([(0, -0.34), (0, 0.0), (0, 0.46)], 0.16), B)]
    if kind == "cherries":
        leaf = smooth([(0.10, -0.92), (0.40, -1.10), (0.78, -0.98), (0.96, -0.72), (0.62, -0.62), (0.28, -0.70)], 8)
        return [(_line(smooth([(0.10, -0.92), (-0.20, -0.50), (-0.42, 0.10)], 10, False), 0.075), B), (_line(smooth([(0.10, -0.92), (0.34, -0.40), (0.44, 0.24)], 10, False), 0.075), B), ([leaf], B),
                (_oval(0.46, 0.52, 0.43, 0.41), A), (_oval(-0.46, 0.36, 0.45, 0.43), A)]
    if kind == "lock":
        arch = smooth([(-0.42, -0.10), (-0.42, -0.62), (-0.26, -0.98), (0.0, -1.10), (0.26, -0.98), (0.42, -0.62), (0.42, -0.10)], 10, False)
        hole = _u(circ(0, 0.14, 0.125, 40), [(-0.055, 0.16), (0.055, 0.16), (0.105, 0.50), (-0.105, 0.50)])
        return [(_line(arch, 0.20), B), (_heart(0.92, 0, 0.32), A), (_turn(hole, 0, 0.04), I)]
    if kind == "key":
        hole = _heart(0.27, 0, -0.60)[0]
        stem = _u(_heart(0.56, 0, -0.60)[0], *_line([(0, -0.20), (0, 1.02)], 0.17), *_round([[(0, 0.56), (0.36, 0.56), (0.36, 0.73), (0, 0.73)], [(0, 0.86), (0.44, 0.86), (0.44, 1.05), (0, 1.05)]], 0.02))
        return [(_turn([*stem, hole], a=0.45), A)]
    if kind == "letter":
        return [(_round([[(-1.02, -0.66), (1.02, -0.66), (1.02, 0.70), (-1.02, 0.70)]], 0.13), A), (_round([[(-0.96, -0.66), (0.96, -0.66), (0.0, 0.22)]], 0.07), A), (_heart(0.30, 0, 0.14), B)]
    if kind == "flower":
        return [(_oval(0.56 * math.sin(a), -0.56 * math.cos(a), 0.37, 0.48, a), A) for a in (TAU * i / 5 for i in range(5))] + [(_oval(0, 0, 0.27, 0.27), B)]
    if kind == "rose":
        P = [(_turn([smooth([(0.30, 0.42), (0.62, 0.42), (1.02, 0.74), (1.10, 1.06), (0.74, 1.02), (0.38, 0.80)], 8)], flip=s), B) for s in (False, True)]
        for n, R, a, b, t in ((5, 0.50, 0.50, 0.40, 0.2), (5, 0.34, 0.40, 0.31, 0.85), (3, 0.19, 0.31, 0.24, 0.3)):
            P += [(_oval(R * math.sin(q), -0.10 - R * math.cos(q), a, b, q), A) for q in (t + TAU * i / n for i in range(n))]
        return P + [(_oval(0.0, -0.10, 0.17, 0.15, 0.5), A)]
    if kind == "teddy":
        P = []
        for s in (-1, 1):
            P += [(_oval(s * 0.64, -0.66, 0.33, 0.33), A), (_oval(s * 0.64, -0.64, 0.17, 0.17), B)]
        P += [(_oval(0, 0.06, 0.95, 0.86), A), (_oval(0, 0.36, 0.42, 0.33), B)]
        P += [(_oval(s * 0.36, -0.10, 0.085, 0.105), I) for s in (-1, 1)]
        return P + [(_heart(0.145, 0, 0.24), I), (_line([(0, 0.33), (0, 0.46)], 0.035), I), (_line(smooth([(-0.17, 0.46), (-0.08, 0.53), (0, 0.46), (0.08, 0.53), (0.17, 0.46)], 6, False), 0.035), I)]
    if kind == "smiley":
        return [(_oval(0, 0, 0.98, 0.98), A), (_heart(0.25, -0.36, -0.20, -0.12), B), (_heart(0.25, 0.36, -0.20, 0.12), B), (_line(smooth([(-0.48, 0.26), (-0.26, 0.52), (0, 0.60), (0.26, 0.52), (0.48, 0.26)], 8, False), 0.075), I)]
    if kind == "chat":
        body = _u(*_round([[(-1.02, -0.72), (1.02, -0.72), (1.02, 0.48), (-1.02, 0.48)]], 0.30), [(-0.62, 0.30), (-0.10, 0.40), (-0.70, 0.94)])
        return [(_round(body, 0.03), A), (_heart(0.42, 0, -0.08), B)]
    if kind == "lolly":
        sp = [(0.09 * (0.35 + t) * math.cos(t) * 1.0, -0.32 + 0.09 * (0.35 + t) * math.sin(t)) for t in (i * 0.16 for i in range(46))]
        return [(_line([(0, 0.2), (0, 1.16)], 0.10), B), (_oval(0, -0.32, 0.80, 0.80), A), (_line(sp, 0.105), B)]
    if kind == "crown":
        P = [(_round([[(-0.80, 0.52), (-1.02, -0.34), (-0.50, 0.06), (0.0, -0.66), (0.50, 0.06), (1.02, -0.34), (0.80, 0.52)]], 0.05), A), (_round([[(-0.84, 0.44), (0.84, 0.44), (0.80, 0.74), (-0.80, 0.74)]], 0.07), B)]
        return P + [(_oval(x, y, 0.13, 0.13), B) for x, y in ((-1.02, -0.42), (0.0, -0.76), (1.02, -0.42))] + [(_heart(0.20, 0, 0.16), B)]
    if kind == "ring":
        gem = [[(-0.46, -0.76), (-0.27, -1.02), (0.27, -1.02), (0.46, -0.76), (0.0, -0.22)]]
        return [([circ(0, 0.40, 0.68, 80), circ(0, 0.40, 0.50, 80)], A), (_round(gem, 0.02), B), (_round([[(-0.19, -0.99), (0.19, -0.99), (0.13, -0.78), (-0.13, -0.78)]], 0.01), B)]
    if kind == "xo":
        return [(_u(*_line([(-0.98, -0.42), (-0.16, 0.42)], 0.27), *_line([(-0.16, -0.42), (-0.98, 0.42)], 0.27)), A), ([circ(0.56, 0, 0.56, 80), circ(0.56, 0, 0.29, 80)], B)]
    if kind == "star":
        return [(_round([[((1.06 if i % 2 == 0 else 0.52) * math.sin(math.pi * i / 5), 0.06 - (1.06 if i % 2 == 0 else 0.52) * math.cos(math.pi * i / 5)) for i in range(10)]], 0.10), A)]
    if kind == "spark":
        from .holo import _spark
        return [(_round([_spark()], 0.03), A)]
    if kind == "bolt":
        return [(_round([[(0.26, -1.08), (-0.62, 0.16), (-0.08, 0.16), (-0.30, 1.08), (0.64, -0.24), (0.10, -0.24), (0.58, -1.08)]], 0.05), A)]
    if kind == "moon":
        out = circ(0, 0, 1.0, 90)
        from .geoart import SUB, _clip
        R = _clip([[(int(x * U), int(y * U)) for x, y in out]], [[(int(x * U), int(y * U)) for x, y in circ(0.46, -0.16, 0.82, 90)]], SUB)
        return [(_round([[(x / U, y / U) for x, y in r] for r in R], 0.05), A), (_turn(parts("star")[0][0], 0.50, -0.24, 0.36, 0.2), B)]
    if kind == "planet":
        ring = [q[0] for q in (_oval(0, 0, 1.22, 0.36, -0.32, 90), _oval(0, 0, 0.98, 0.235, -0.32, 90))]
        front = []
        from .geoart import AND, _clip
        c, s = math.cos(-0.32), math.sin(-0.32)
        low = [(a * c - b * s, a * s + b * c) for a, b in ((-1.5, 0.02), (1.5, 0.02), (1.5, 1), (-1.5, 1))]
        i_ = lambda R: [[(int(x * U), int(y * U)) for x, y in r] for r in R]
        front = [[(x / U, y / U) for x, y in r] for r in _clip(i_(ring), i_([low]), AND)]
        return [(ring, B), (_oval(0, 0, 0.72, 0.72), A), (front, B)]
    return [(_u(circ(-0.56, 0.20, 0.42), circ(-0.16, -0.22, 0.54), circ(0.42, -0.06, 0.46), circ(0.70, 0.26, 0.34), [(-0.56, 0.2), (0.7, 0.2), (0.7, 0.60), (-0.56, 0.62)]), A)]      # a cloud


def outline(kind, x, y, r, turn=0.0):
    """All of it in one, on the page."""
    c = pc.Pyclipper()
    for rings, _w in parts(kind):                                             # (a ring keeps its hole)
        c.AddPaths(pc.SimplifyPolygons([[(int(a * SC), int(b * SC)) for a, b in q] for q in _turn(rings, x, y, r, turn)], pc.PFT_EVENODD), pc.PT_SUBJECT, True)
    return c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)


def _wide(P):
    """How broad it is at its broadest, about: twice its area by its edge."""
    a = abs(sum(pc.Area(q) if i == 0 else -abs(pc.Area(q)) * (1 if pc.Area(P[0]) > 0 else -1) for i, q in enumerate(P)))
    e = sum(math.dist(p, q) for r in P for p, q in zip(r, r[1:] + r[:1]))
    return 2 * a / max(1, e) / SC


def draw(doc, g, kind, x, y, r, turn, foil, foil2, layer, fine=1.0, levels=44):
    """Blow one up. fine: how closely it is looked at."""
    from . import holo
    doc.group = len(doc.foil)
    for rings, what in parts(kind):
        P = [[(int(a * SC), int(b * SC)) for a, b in q] for q in _turn(rings, x, y, r, turn)]
        P = pc.SimplifyPolygons(P, pc.PFT_EVENODD)
        f = foil if what == "a" else foil2 if what in ("b", "i") else "opal" if "opal" not in (foil, foil2) else "silver"
        C = holo.FOIL[f]
        if what == "s":                                                       # a white light in an eye
            doc.add(layer, Shape(_to_path(P), fill="#FFFFFF", evenodd=True))
            _mark(doc, P, "#FFFFFF", 24)
            continue
        if what == "ink":
            doc.add(layer, Shape(_to_path(P), fill=mix(holo.FOIL[foil][0], "#08040E", 0.55), evenodd=True))
            _mark(doc, P, mix(holo.FOIL[foil][0], "#08040E", 0.55))
            continue
        w = _wide(P)
        seam = off(P, 0.012 * r)
        doc.add(layer, Shape(_to_path(seam), fill=mix(C[0], C[1], 0.45), evenodd=True))
        big = max(max(q[i] for q in P[0]) - min(q[i] for q in P[0]) for i in (0, 1)) / SC
        holo._letters(doc, [P], max(5.2 * w, 0.30 * big), f, g, 230, layer=layer, res=int(max(26, min(250, 150 * fine * (big / (2 * r)) ** 0.6))), levels=levels)


def _mark(doc, P, c, n=66):
    """Flat ink on a thing, for videos: it moves with the foil."""
    b = [min(q[0] for r in P for q in r) / SC, min(q[1] for r in P for q in r) / SC, max(q[0] for r in P for q in r) / SC, max(q[1] for r in P for q in r) / SC]
    from . import film, holo
    pad = 0.05 * max(b[2] - b[0], b[3] - b[1])
    M, s, _blur = holo._blown(P, (b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad), n)
    from .ugkit import gauss
    doc.foil.append((lambda p, z=np.zeros_like(M): z, (gauss(M, 0.5) - 0.48) * 8, (b[0] - pad + 0.5 * s, b[1] - pad + 0.5 * s, s), film.colours([c, c]), getattr(doc, "group", None)))


def under(doc, P, r, S, dark, layer, cut):
    """Its shadow, and a white border if it is a sticker."""
    base = [q for q in off(P, 0.085 * r) if pc.Orientation(q)] if cut else P   # (a sticker is cut in one piece)
    low = [[(a + int(0.035 * r * SC), b + int((0.07 if cut else 0.13) * r * SC)) for a, b in q] for q in base]
    n = 9
    for i in range(n):
        doc.add(layer, Shape(_to_path(off(low, (0.06 if cut else 0.15) * r * (1 - 1.5 * i / n))), fill=mix(S, "#4A2A72" if not dark else "#000000", 0.03 + (0.20 if cut else 0.24) * i / n), evenodd=True))
    if cut:
        doc.add(layer, Shape(_to_path([q for q in off(off(base, 0.05 * r), -0.05 * r)]), fill="#FFFFFF", evenodd=True))


def round_(doc, g, taken, how, foil, other, m, T, cols, s, dark, love):
    """Foil things where there is room for them round a word; balloons have strings."""
    from . import bling as B
    W, H = doc.width, doc.height
    at = lambda x, y: cols[int(max(0, min(0.999, float(T[min(T.shape[0] - 1, int(y / s) + 1), min(T.shape[1] - 1, int(x / s) + 1)]))) * len(cols))]
    from .holothings import SETS
    pool = ["heart"] if how == "balloons" else list(SETS[how][0]) if how in SETS else ["heart", "lips", "bow", "heart", "butterfly", "cherries", "star", "spark", "arrow", "lock", "flower", "winged", "ring", "key"] if love else ["heart", "star", "butterfly", "flower", "spark", "moon", "planet", "bolt", "cloud", "smiley", "cherries", "lips"]
    put, todo = [], []
    taken = [B._sides(t) for t in taken]
    g.shuffle(pool)
    for i in range(3000):
        q = m * (0.120 if len(put) < 4 else 0.085 if len(put) < 9 else 0.048) * g.uniform(0.85, 1.12)
        x, y = g.uniform(1.15 * q, W - 1.15 * q), g.uniform(1.15 * q, H - 1.15 * q)
        if any(math.hypot(x - a, y - b) < 1.28 * (q + c) for a, b, c in put):
            continue
        ring = np.array([(x + 1.12 * q * k * math.cos(TAU * j / 12), y + 1.12 * q * k * math.sin(TAU * j / 12)) for j in range(12) for k in (0.5, 1.0)])
        if any(B._inside(ring, t).any() for t in taken):
            continue
        put.append((x, y, q))
        todo.append((pool[len(todo) % len(pool)] if q > 0.06 * m else g.choice(["heart", "spark"] if love or how == "balloons" else ["star", "spark", "heart"]) if how != "balloons" else "heart", x, y, q, g.uniform(-0.28, 0.28)))
        if len(put) > 15:
            break
    for kind, x, y, q, t in todo:
        if how == "balloons" and q > 0.06 * m:                                # its string hangs down in a curl, behind everything
            L = [(x - math.sin(t) * 0.93 * q + 0.10 * q * math.sin(4.2 * k) * k * 1.6, y + 0.90 * q + k * q * 2.1) for k in (j / 24 for j in range(25))]
            doc.add("Stickers", Shape(_to_path([[(int(a * SC), int(b * SC)) for a, b in stroke(L, 0.028 * q, False)]]), fill=mix(at(x, min(H - 1, y + q)), "#FFFFFF" if not dark else "#C8B8E8", 0.8)))
    for kind, x, y, q, t in todo:
        under(doc, outline(kind, x, y, q, t), q, at(x, y), dark, "Stickers", False)
        doc.group = len(doc.foil)
        draw(doc, g, kind, x, y, q, t, *g.choice([(other, foil), (other, foil), (foil, other)]), "Things", 0.50, 28)
    doc.group = None


def _begin(rng, W, H, love, about=None):
    from . import bling as B, holo, params
    p = params.get()
    g = random.Random(rng.getrandbits(40))
    if about:
        foil, page = rng.choice(about[1]), rng.choice(about[2])
    elif love:
        foil = rng.choice(["holo"] * 4 + ["candy"] * 4 + ["ember"] * 3 + ["pink", "pink", "red", "red", "oil", "opal"])
        page = rng.choice({"red": ["pastel", "blush", "peach", "swirl"], "ember": ["blush", "pastel", "black", "swirl"], "oil": ["hot", "pastel", "black"], "opal": ["hot", "blush"]}.get(foil, ["pastel", "blush", "peach", "hot", "black", "night"]))
    else:
        foil = rng.choice(["holo"] * 6 + ["candy"] * 2 + ["ice"] * 3 + ["oil"] * 2 + ["opal", "silver", "silver", "pink", "gold", "lilac"])
        page = rng.choice({"opal": ["hot", "night", "black"]}.get(foil, ["pastel"] * 3 + ["peach", "mint", "night", "black", "chrome", "swirl", "butter"]))
    foil, page = holo.neon(rng, foil, page if p.background == "palette" else None, love)
    page = page or "pastel"
    foil = B._pick("hl_foil", foil)
    page = "hot" if foil == "oil" and page in holo.DARK else page             # (dark on dark)
    foil = foil if foil in holo.FOIL else "holo"
    page = B._pick("hl_page", {"dark": "night", "white": "chrome", "light": "chrome"}.get(p.background) or page)
    page = page if page in holo.PAGE else "pastel"
    other = holo.partner(rng, foil, love)
    doc = Doc(W, H, holo.PAGE[page][1])
    for n in ("Wall", "Stickers", "Things", "Letters"):
        doc.layer(n)
    doc.gems, doc.stars, doc.lit, doc.fronts, doc.foil = [], [], [], [], []
    T, cols, C = holo.ground(doc, rng, page)
    at = lambda x, y: cols[int(max(0, min(0.999, float(T[min(T.shape[0] - 1, max(0, int(y / holo.grid(W, H)) + 1)), min(T.shape[1] - 1, max(0, int(x / holo.grid(W, H)) + 1))]))) * len(cols))]
    return g, foil, other, page, page in holo.DARK, doc, at, C


def _end(doc, W, H, style, love, foil, C, name, title, tags, about=None):
    from . import bling as B, holo
    for n in [n for n, q in doc.layers if not q]:
        doc.layers = [e for e in doc.layers if e[0] != n]
    B._reach(doc, W, H)
    B.thin.drawing(doc)
    day = ["valentines day", "valentine", "love", "romantic"] if love else list(about[3]) if about else []
    inf = B._out(style, name, title, [name, f"{holo.WHAT[foil]} 3D Icons" if "Set" in name else f"{holo.WHAT[foil]} Icon", "Y2K Aesthetic Clip Art"], f"{name}, shiny and inflated like a foil balloon{', for Valentines Day' if love else ''}.",
                 [*day, *tags, "y2k", "holographic" if foil in holo.RAIN else "chrome", "balloon", "inflated", "3d", "foil", "icon", "iridescent", "2000s", "glossy", "cute", "sticker", "clip art"], [holo.FOIL[foil][len(holo.FOIL[foil]) // 2], C[0], C[2]], doc.background)
    if love:
        inf["must"] = ["valentine", "love"]
    return doc, inf


def _icon(rng, W, H, love, style, about=None):
    from . import bling as B, holo, params
    g, foil, other, page, dark, doc, at, C = _begin(rng, W, H, love, about)
    kind = B._pick("hl_thing", rng.choice(about[0] if about[4] in ("Zodiac Sign", "Abstract Y2K Shape", "Celestial", "Retro Tech") else about[0][:8]) if about else rng.choice(["heart"] * 3 + ["two", "arrow", "arrow", "winged", "winged", "sacred"] + LOVE[5:-2] if love else [*Y2K, *(_all() if params.get().word_set >= holo.NEWER else _before())]))
    kind = kind if kind in {**NAMES, **_named()} else "heart"
    m = min(W, H)
    r = 0.385 * m * min(1.15, B.size())
    x, y, turn = W / 2, H / 2 + (0.02 * m if kind in ("lock", "sacred") else 0), g.uniform(-0.16, 0.16)
    P = outline(kind, x, y, r, turn)
    under(doc, P, 0.9 * r, at(x, y), dark, "Stickers", g.random() < 0.28)
    draw(doc, g, kind, x, y, r, turn, foil, other, "Letters", 1.55, 130)
    far = off(P, 0.05 * m)
    put = []
    small = [q for q in about[0] if q != kind][:0] + _SMALL.get(about[4], ["star", "spark"]) if about else ["heart", "heart", "spark", "heart"] if love else ["star", "spark", "heart", "spark"]
    for i in range(1600):                                                     # a few small ones that float round it
        q = m * (0.085 if len(put) < 3 else 0.050 if len(put) < 7 else 0.030) * g.uniform(0.85, 1.15)
        a, b = g.uniform(1.4 * q, W - 1.4 * q), g.uniform(1.4 * q, H - 1.4 * q)
        if any(math.hypot(a - c, b - d) < 1.5 * (q + e) + 0.03 * m for c, d, e in put) or B._inside(np.array([(a + 1.3 * q * k * math.cos(TAU * j / 8), b + 1.3 * q * k * math.sin(TAU * j / 8)) for j in range(8) for k in (0.5, 1)]), far).any():
            continue
        one, t = g.choice(small), g.uniform(-0.5, 0.5)
        under(doc, outline(one, a, b, q, t), q, at(a, b), dark, "Stickers", False)
        draw(doc, g, one, a, b, q, t, g.choice([foil, other]), foil, "Things", 0.42, 26)
        put.append((a, b, q))
        if len(put) > 15:
            break
    for i in range(4):
        q = g.choice(P)
        a, b = min(q, key=lambda z: z[1] * g.uniform(0.9, 1.1) + 0.5 * z[0])
        doc.add("Letters", Shape(B._flare(a / SC + 0.14 * r, b / SC + 0.16 * r, r * g.uniform(0.07, 0.15)), fill="#FFFFFF"))
    title = {**NAMES, **_named()}[kind]
    name = f"{holo.WHAT[foil]} {title}"
    return _end(doc, W, H, style, love, foil, C, name, f"{name}, {'Valentines Day ' if love else ''}Inflated 3D Foil Balloon Icon, Glossy Y2K Aesthetic Illustration", [kind, *title.lower().split()[:2]], about)


def _set(rng, W, H, love, style, about=None):
    from . import holo
    g, foil, other, page, dark, doc, at, C = _begin(rng, W, H, love, about)
    a = W / H
    nx, ny = (4, 3) if 1.15 < a < 1.55 else (5, 3) if a >= 1.55 else (3, 4) if a > 0.62 and a < 0.87 else (3, 5) if a <= 0.62 else (4, 4)
    pool = list(about[0] if about else LOVE if love else Y2K)
    if about and about[4] == "Zodiac Sign":                                   # all twelve, in their order
        nx, ny = (4, 3) if a > 1.1 else (3, 4) if a < 1.1 and a > 0.5 else (2, 6)
    else:
        g.shuffle(pool)
    nx, ny = (nx, ny) if nx * ny <= len(pool) else ((5, 2) if a > 1.1 else (2, 5) if a < 0.75 else (3, 3)) if len(pool) < 12 else (5, 3) if a > 1.1 else (3, 5) if a < 0.9 else (3, 3)
    if "heart" in pool[nx * ny:]:
        pool[g.randrange(nx * ny)] = "heart"
    K = pool[:nx * ny]
    c = min(W * 0.95 / nx, H * 0.95 / ny)
    sx, sy = min(1.25 * c, W * 0.95 / nx), min(1.25 * c, H * 0.95 / ny)
    cut = g.random() < 0.4
    mixed = g.random() < 0.35
    for i, kind in enumerate(K):
        x, y = W / 2 + (i % nx - (nx - 1) / 2) * sx, H / 2 + (i // nx - (ny - 1) / 2) * sy
        P0 = outline(kind, 0, 0, 1000.0)
        b = [min(q[0] for r in P0 for q in r) / SC, min(q[1] for r in P0 for q in r) / SC, max(q[0] for r in P0 for q in r) / SC, max(q[1] for r in P0 for q in r) / SC]
        r = 0.84 * c / max(b[2] - b[0], b[3] - b[1], 1900) * 1000
        x, y = x - (b[0] + b[2]) / 2000 * r, y - (b[1] + b[3]) / 2000 * r
        t = g.uniform(-0.14, 0.14)
        f, o = (foil, other) if not mixed or i % 2 else (other, foil)
        under(doc, outline(kind, x, y, r, t), r, at(x, y), dark, "Stickers", cut)
        draw(doc, g, kind, x, y, r, t, f, o, "Letters", 0.66, 30)
    name = f"{holo.WHAT[foil]} {about[4] + ' ' if about else 'Love ' if love else 'Y2K '}Icon Set"
    return _end(doc, W, H, style, love, foil, C, name, f"{name}, {'Valentines Day ' if love else ''}Inflated 3D Foil Balloon {'Stickers' if cut else 'Shapes'}, {', '.join({**NAMES, **_named()}[k] for k in K[:3])} And More", ["set", "collection", *[k for k in K if k in ("heart", "lips", "butterfly", "cherries", "rose", "flower", "star")]], about)


def _styled(make, style, love):
    def design(rng, W, H, pal=None):
        from . import film
        one = lambda rng, W, H: make(rng, W, H, love, style)
        one.__module__ = style                                                # (film.py keeps what it has drawn by this name)
        return film.made(rng, W, H, one, film.shimmer) or one(rng, W, H)
    return design


STYLES = {"bling_holoicon": "One holographic foil balloon", "bling_holoset": "Set of holographic foil icons"}
GENERATORS = {"bling_holoicon": _styled(_icon, "bling_holoicon", False), "bling_holoset": _styled(_set, "bling_holoset", False)}
LOVE_STYLES = {"bling_loveicon": "One holographic love balloon", "bling_loveset": "Set of holographic love icons"}
LOVE_GENERATORS = {"bling_loveicon": _styled(_icon, "bling_loveicon", True), "bling_loveset": _styled(_set, "bling_loveset", True)}

from .holoanimals import NAMES as _zoo  # noqa: E402
from .holothings import NAMES as _more  # noqa: E402
THINGS.update({k: (v if v.isupper() else v.capitalize()).replace("Ufo", "UFO").replace("Cd", "CD") for k, v in {**_more, **_zoo}.items()})
