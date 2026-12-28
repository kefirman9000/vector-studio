"""Holiday illusions (own designs): St Patrick's Day, Easter, Halloween and the Fourth of July. Nothing in them moves but the colours
(the edges of vsg/geoart76.py). A thing is a pile of parts, each a step later in the round of colours; whatever lies under something
else shows no edge there."""
import math

import pyclipper as pc

from . import params
from .core import mix
from .geoart import AND, SUB, _put
from .geoart70 import _shape
from .geoart76 import Stage, _star, asked
from .geoart78 import _end, _grow, _line, _right, _spin
from .geoart79 import FEAST, _say, _token
from .geoart86 import _soft
from .overprint import SC, _clip, _polys, _union

TAU = math.tau
DAYS = {
    "luck": dict(FEAST["luck"], sets=FEAST["luck"]["sets"] + [("Pot Of Gold", "#7A7A3A", ["#0A2A10", "#0F6A2A", "#3AC04A", "#D8F06A", "#FFF8C0", "#FFD02A", "#E08A0A", "#5A3A0A"])]),
    "egg": dict(FEAST["egg"], sets=FEAST["egg"]["sets"] + [("Candy Easter", "#B08AA8", ["#7A3AC0", "#C06AF0", "#FF9AD8", "#FFE4F0", "#FFF8C8", "#A8F0C8", "#5AC8F0", "#5A6AE0"])]),
    "spook": {"sets": [("Pumpkin Night", "#6E3E5A", ["#140620", "#3F0F78", "#8A2FD8", "#E86AC0", "#FFC05A", "#FF7A0A", "#C83A04", "#3A0A1A"]), ("Toxic Slime", "#4E6A52", ["#08140A", "#0F4A2A", "#1FA83A", "#8AF01F", "#F0FFA0", "#B87AF0", "#6A1FB8", "#1F0A3A"]),
                       ("Candy Corn", "#A87440", ["#3A0F04", "#A83004", "#FF6A0A", "#FFA81F", "#FFE06A", "#FFFFF0", "#FFD040", "#E0580A"]), ("Blood Moon", "#6A2E2A", ["#0A0204", "#4A040A", "#B00F14", "#FF4A1F", "#FFC87A", "#FFF4D8", "#E8785A", "#7A0A1A"])],
              "day": "Halloween", "tags": ["halloween", "spooky", "october", "trick or treat", "pumpkin", "bat"]},
    "july": {"sets": [("Red White And Blue", "#7E7E9C", ["#0A1240", "#1A3FB0", "#5A90F0", "#F4F8FF", "#FFE0D8", "#F04A4A", "#C8102E", "#4A0A2A"]), ("Vintage Americana", "#8E7E76", ["#141E3C", "#2F5078", "#7AA8B8", "#F4ECD4", "#FFE8B8", "#E07A54", "#B02A2A", "#4A1420"]),
                      ("Fireworks Night", "#2E2A5A", ["#06082A", "#1A1F9A", "#3A7AFF", "#E8F4FF", "#FFE88A", "#FF5A4A", "#D8104A", "#3A0A4A"])],
             "day": "Fourth Of July", "tags": ["4th of july", "independence day", "american", "usa", "patriotic", "stars and stripes", "july"]}}


# ---------------------------------------------------------------- the parts, all about 1 to every side round (0, 0)
def _oval(x, y, a, b=None, turn=0.0, n=110):
    b = a if b is None else b
    c, s = math.cos(turn), math.sin(turn)
    return [(x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c) for t in (TAU * i / n for i in range(n))]


FINE = 1000                                                                   # the parts are cut a thousand times larger, or their edges would be rough


def _big(P):
    return _polys([_right([(x * FINE, y * FINE) for x, y in P])])


def _small(G):
    return [[(a / SC / FINE, b / SC / FINE) for a, b in r] for r in G]


def _cut(P, *holes):
    """P without the holes, as rings of points."""
    G = _big(P)
    for h in holes:
        G = _clip(G, _big(h), SUB)
    return _small(G)


def _in(P, Q):
    return _small(_clip(_big(P), _big(Q), AND))


def _box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _mirror(P):
    """The right half of an outline from its top middle to its bottom middle, and its mirror image."""
    return P + [(-x, y) for x, y in P[::-1] if abs(x) > 1e-6]


def _bow(a, b, c, n=10):
    return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in (i / n for i in range(n))]


def _parts(kind):
    """[(rings, step in the round, how it seems to move, how thick its edge is)], the lowest first. How: go = with the whole thing, out = it swells, spin."""
    if kind in ("shamrock", "clover"):
        T = _token("luck", 3 if kind == "shamrock" else 4)
        return [(T[-1], 0.45, "go", 0.7)] + [(q, i * 0.13, "go", 1.0) for i, q in enumerate(T[:-1])]
    if kind == "coin":
        T = _token("luck", 3)[:-1]
        return [([_oval(0, 0, 0.94)], 0.0, "go", 1.0), ([_oval(0, 0, 0.74)], 0.30, "out", 0.8)] + [([[(x * 0.56, y * 0.56) for x, y in q[0]]], 0.66 + i * 0.05, "go", 0.55) for i, q in enumerate(T)]
    if kind == "shoe":
        A = [math.radians(-52 + 284 * i / 60) for i in range(61)]
        P = [(0.92 * math.cos(a), 0.96 * math.sin(a)) for a in A] + [(0.50 * math.cos(a), 0.56 * math.sin(a)) for a in A[::-1]]
        return [([P], 0.0, "go", 1.0)] + [([_oval(0.71 * math.cos(a), 0.76 * math.sin(a), 0.062, n=20)], 0.5, "out", 0.35) for a in (math.radians(-34 + 41.3 * i) for i in range(7))]
    if kind == "hat":
        crown = [(-0.50, 0.52), (-0.60, -0.70)] + _bow((-0.60, -0.70), (0, -0.92), (0.60, -0.70)) + [(0.60, -0.70), (0.50, 0.52)]
        return [([_oval(0, 0.56, 0.98, 0.24)], 0.10, "go", 0.9), ([crown], 0.0, "go", 1.0), (_in(_box(-1, 0.12, 1, 0.40), crown), 0.40, "go", 0.7), (_cut(_box(-0.20, 0.05, 0.20, 0.47), _box(-0.10, 0.15, 0.10, 0.37)), 0.75, "out", 0.5)]
    if kind == "pot":
        body = [(-0.66, -0.10)] + [(0.86 * math.cos(a), 0.26 + 0.70 * math.sin(a)) for a in (math.radians(200 - 220 * i / 40) for i in range(41))] + [(0.66, -0.10)]
        L = [([_oval(x, y, 0.21, n=40)], 0.35 + i * 0.13, "out", 0.6) for i, (x, y) in enumerate(((-0.20, -0.62), (0.20, -0.62), (0.0, -0.78), (-0.44, -0.42), (0.44, -0.42), (0.0, -0.46), (-0.24, -0.34), (0.24, -0.34)))]
        return L + [([body], 0.0, "go", 1.0), ([_oval(0, -0.12, 0.80, 0.15)], 0.22, "go", 0.8)]
    if kind in ("egg", "egg2", "egg3"):
        egg = _token("egg")[0][0]
        U = [-1 + 2 * j / 60 for j in range(61)]
        wave = {"egg": lambda a: 0.07 * math.sin(a * 13), "egg2": lambda a: 0.17 * (abs((a * 2.5) % 1.0 * 2 - 1) - 0.5), "egg3": lambda a: 0.0}[kind]
        L = [([egg], 0.0, "go", 1.0)]
        for i, (y0, y1) in enumerate(((-0.62, -0.42), (-0.20, 0.14), (0.36, 0.58))):
            U_ = U if kind != "egg2" else [-1 + 0.2 * j for j in range(11)]
            L.append((_in([(a, y0 + wave(a)) for a in U_] + [(a, y1 + wave(a)) for a in U_[::-1]], egg), 0.30 + 0.17 * i, "go", 0.7))
        if kind == "egg3":
            L += [([_oval(x, -0.03, 0.085, n=24)], 0.0, "out", 0.4) for x in (-0.48, -0.24, 0.0, 0.24, 0.48)]
        return L
    if kind == "bunny":
        L = []
        for s in (-1, 1):
            L += [([_oval(s * 0.27, -0.52, 0.165, 0.46, s * 0.16)], 0.12, "go", 0.9), ([_oval(s * 0.275, -0.50, 0.078, 0.32, s * 0.16)], 0.50, "out", 0.5)]
        return L + [([_oval(0, 0.38, 0.60, 0.54)], 0.0, "go", 1.0), ([_oval(-0.17, 0.58, 0.20, 0.155)], 0.28, "out", 0.5), ([_oval(0.17, 0.58, 0.20, 0.155)], 0.28, "out", 0.5),
                    ([_oval(-0.25, 0.24, 0.075, 0.11, n=30)], 0.62, "out", 0.4), ([_oval(0.25, 0.24, 0.075, 0.11, n=30)], 0.62, "out", 0.4), ([[(x * 0.12, y * 0.10 + 0.45) for x, y in _shape("heart", 0.98, 40)]], 0.80, "out", 0.4)]
    if kind == "chick":
        return [([_oval(-0.72, 0.16, 0.30, 0.17, -0.5)], 0.25, "go", 0.7), ([_oval(0.72, 0.16, 0.30, 0.17, 0.5)], 0.25, "go", 0.7), ([_oval(-0.24, 0.84, 0.17, 0.10)], 0.72, "go", 0.5), ([_oval(0.24, 0.84, 0.17, 0.10)], 0.72, "go", 0.5),
                ([_oval(-0.12, -0.84, 0.06, 0.17, -0.45)], 0.3, "go", 0.5), ([_oval(0.12, -0.84, 0.06, 0.17, 0.45)], 0.3, "go", 0.5), ([_oval(0, -0.88, 0.065, 0.19)], 0.4, "go", 0.5), ([_oval(0, 0, 0.74, 0.78)], 0.0, "go", 1.0),
                ([_oval(-0.44, 0.02, 0.13, 0.08, n=30)], 0.22, "out", 0.4), ([_oval(0.44, 0.02, 0.13, 0.08, n=30)], 0.22, "out", 0.4),
                ([_oval(-0.27, -0.22, 0.10, n=30)], 0.60, "out", 0.4), ([_oval(0.27, -0.22, 0.10, n=30)], 0.60, "out", 0.4), ([[(-0.19, 0.0), (0, -0.11), (0.19, 0.0), (0, 0.17)]], 0.80, "out", 0.45)]
    if kind == "tulip":
        side = [(0, 0.30), (-0.50, 0.12), (-0.60, -0.32), (-0.52, -0.86), (-0.20, -0.52), (0, -0.30)]
        leaf = [(0, 0.98), (-0.34, 0.78), (-0.62, 0.30), (-0.30, 0.50), (0, 0.98)]
        f = lambda P, s: _right([(s * x, y) for x, y in _soft(P)[:-1]])
        return [([_box(-0.045, 0.1, 0.045, 0.98)], 0.50, "go", 0.5), ([f(leaf, 1)], 0.58, "go", 0.7), ([f(leaf, -1)], 0.58, "go", 0.7), ([f(side, 1)], 0.0, "go", 0.9), ([f(side, -1)], 0.12, "go", 0.9),
                ([f([(0, 0.34), (-0.30, 0.10), (-0.30, -0.42), (0, -0.88), (0.30, -0.42), (0.30, 0.10), (0, 0.34)], 1)], 0.26, "go", 0.9)]
    if kind == "daisy":
        return [([_oval(0.60 * math.cos(a), 0.60 * math.sin(a), 0.38, 0.20, a)], i / 8 * 2 % 1, "spin", 0.8) for i, a in enumerate(TAU * i / 8 for i in range(8))] + [([_oval(0, 0, 0.30)], 0.4, "out", 0.8)]
    if kind == "pumpkin":
        L = [([[(-0.10, -0.60), (-0.07, -0.86), (-0.20, -0.98), (0.10, -0.98), (0.12, -0.60)]], 0.55, "go", 0.6)]
        L += [([_oval(x, 0.08, w, h)], p, "go", 0.9) for x, w, h, p in ((-0.62, 0.36, 0.64, 0.0), (0.62, 0.36, 0.64, 0.0), (-0.33, 0.38, 0.72, 0.10), (0.33, 0.38, 0.72, 0.10), (0.0, 0.34, 0.76, 0.20))]
        mouth = _bow((-0.62, 0.22), (0, 0.52), (0.62, 0.22), 24) + [(0.62, 0.22)] + _bow((0.62, 0.22), (0, 1.02), (-0.62, 0.22), 24)
        mouth = _cut(mouth, _box(-0.27, 0.20, -0.11, 0.45), _box(0.11, 0.20, 0.27, 0.45), _box(-0.08, 0.52, 0.08, 0.80))
        return L + [([[(-0.44, 0.02), (-0.27, -0.32), (-0.12, 0.02)]], 0.62, "out", 0.6), ([[(0.44, 0.02), (0.27, -0.32), (0.12, 0.02)]], 0.62, "out", 0.6), ([[(-0.07, 0.17), (0, 0.05), (0.07, 0.17)]], 0.62, "out", 0.4), (mouth, 0.62, "out", 0.6)]
    if kind == "bat":
        P = [(0, -0.17), (0.05, -0.18), (0.12, -0.38), (0.17, -0.12)] + _bow((0.17, -0.12), (0.26, -0.02), (0.36, -0.16)) + _bow((0.36, -0.16), (0.52, -0.46), (0.99, -0.40), 14)
        P += _bow((0.99, -0.40), (0.76, -0.16), (0.80, 0.20)) + _bow((0.80, 0.20), (0.60, 0.00), (0.46, 0.27)) + _bow((0.46, 0.27), (0.30, 0.10), (0.17, 0.34)) + [(0.17, 0.34), (0, 0.52)]
        return [([_mirror(P)], 0.0, "go", 1.0), ([_oval(-0.065, -0.07, 0.036, n=16)], 0.5, "out", 0.3), ([_oval(0.065, -0.07, 0.036, n=16)], 0.5, "out", 0.3)]
    if kind == "ghost":
        n = 40
        P = [(0.66 * math.cos(a), -0.28 + 0.66 * math.sin(a)) for a in (math.pi + math.pi * i / n for i in range(n + 1))] + [(0.72, 0.72)]
        P += [(0.72 - 1.44 * i / 60, 0.78 + 0.15 * math.cos(TAU * 3 * i / 60 + math.pi)) for i in range(61)] + [(-0.72, 0.72)]
        return [([P], 0.0, "go", 1.0), ([_oval(-0.23, -0.30, 0.125, 0.19)], 0.55, "out", 0.55), ([_oval(0.23, -0.30, 0.125, 0.19)], 0.55, "out", 0.55), ([_oval(0, 0.12, 0.13, 0.17)], 0.70, "out", 0.5)]
    if kind == "corn":
        P = _soft([(0, -0.94), (0.26, -0.62), (0.64, 0.50), (0.52, 0.84), (0, 0.92), (-0.52, 0.84), (-0.64, 0.50), (-0.26, -0.62), (0, -0.94)])[:-1]
        return [([P], 0.0, "go", 1.0), (_in(_box(-1, -0.30, 1, 1), P), 0.30, "go", 0.7), (_in(_box(-1, 0.36, 1, 1), P), 0.62, "go", 0.7)]
    if kind == "eye":
        lid = _bow((-1.0, 0.0), (0, -1.16), (1.0, 0.0), 40) + _bow((1.0, 0.0), (0, 1.16), (-1.0, 0.0), 40)                       # a cat's eye
        slit = _bow((0, -0.40), (0.20, 0), (0, 0.40), 16) + _bow((0, 0.40), (-0.20, 0), (0, -0.40), 16)
        L = [([[(0.46 * z - 0.05, -0.36 - 0.10 * (1 - abs(z))), (0.60 * z, -0.80 - 0.16 * (1 - abs(z))), (0.46 * z + 0.05, -0.36 - 0.10 * (1 - abs(z)))]], 0.5, "go", 0.4) for z in (-1.0, -0.5, 0.0, 0.5, 1.0)]
        return L + [([lid], 0.0, "go", 1.0), ([_oval(0, 0, 0.47)], 0.38, "out", 0.8), ([slit], 0.80, "out", 0.5)]
    if kind == "hub":
        return [([_oval(0, 0, 0.94)], 0.0, "out", 1.0), ([_oval(0, 0, 0.50)], 0.40, "out", 0.8)]
    if kind == "star":
        P = _star(5, 1.0, 0.47, -math.pi / 2)
        return [([P], 0.0, "go", 1.0), ([[(x * 0.55, y * 0.55) for x, y in P]], 0.42, "go", 0.7)]
    if kind == "rocket":
        body = _box(-0.25, -0.46, 0.25, 0.62)
        L = [([_mirror([(0, 0.66), (0.10, 0.70), (0.19, 0.62), (0.13, 0.84), (0, 1.0)])], 0.72, "go", 0.6), ([[(0.24, 0.24), (0.56, 0.72), (0.24, 0.60)]], 0.50, "go", 0.6), ([[(-0.24, 0.24), (-0.56, 0.72), (-0.24, 0.60)]], 0.50, "go", 0.6), ([body], 0.0, "go", 0.9)]
        L += [(_in([(-0.4, y + 0.10), (0.4, y - 0.10), (0.4, y + 0.06), (-0.4, y + 0.26)], body), 0.45, "go", 0.55) for y in (-0.28, 0.04, 0.36)]
        return L + [([[(-0.36, -0.44), (0, -0.98), (0.36, -0.44)]], 0.25, "go", 0.9)]
    if kind == "topper":
        crown = _box(-0.56, -0.82, 0.56, 0.50)
        L = [([_oval(0, 0.54, 0.98, 0.23)], 0.12, "go", 0.9), ([crown], 0.0, "go", 1.0)] + [(_in(_box(x - 0.08, -1, x + 0.08, 0.10), crown), 0.46, "go", 0.6) for x in (-0.32, 0.0, 0.32)]
        L.append((_in(_box(-1, 0.10, 1, 0.50), crown), 0.74, "go", 0.7))
        return L + [([[(x * 0.15 + z, y * 0.15 + 0.30) for x, y in _star(5, 1.0, 0.47, -math.pi / 2)]], 0.22, "out", 0.4) for z in (-0.36, 0.0, 0.36)]
    raise KeyError(kind)


NAMES = {"shamrock": "Shamrocks", "clover": "Four Leaf Clovers", "coin": "Lucky Gold Coins", "shoe": "Lucky Horseshoes", "hat": "Leprechaun Hats", "pot": "Pots Of Gold", "egg": "Easter Eggs", "egg2": "Easter Eggs", "egg3": "Easter Eggs", "bunny": "Easter Bunnies",
         "chick": "Easter Chicks", "tulip": "Spring Tulips", "daisy": "Spring Daisies", "pumpkin": "Jack O Lanterns", "bat": "Halloween Bats", "ghost": "Ghosts", "corn": "Candy Corn", "eye": "Spooky Cat Eyes", "star": "American Stars", "rocket": "Firework Rockets", "topper": "Patriotic Top Hats"}
_KEPT = {}


class Pile:
    """Everything on the page, the lowest first, laid at the end in one go."""

    def __init__(p, S, hair):
        p.S, p.hair, p.L = S, hair, []

    def put(p, G, x, y, ph, go, hair, flat, out=0):
        G = _clip(G, p.S.wide, AND) if G else []
        if G:
            p.L.append((G, x, y, ph, go, hair, flat, out))

    def thing(p, kind, x, y, r, go, ph, turn=0.0, out=0, hair=None):
        """One thing r large at (x, y)."""
        if kind not in _KEPT:
            _KEPT[kind] = _parts(kind)
        c, s = math.cos(turn), math.sin(turn)
        w = p.hair * min(1.55, 0.45 + r / p.S.m * 6) if hair is None else hair
        m = p.S.m
        if not (-r - m * 0.05 < x < p.S.doc.width + r + m * 0.05 and -r - m * 0.05 < y < p.S.doc.height + r + m * 0.05):
            return
        for rings, step, how, thick in _KEPT[kind]:
            G = _polys([[(x + (a * c - b * s) * r, y + (a * s + b * c) * r) for a, b in q] for q in rings])
            if len(rings) == 1:
                G = _polys([_right([(a / SC, b / SC) for a, b in G[0]])]) if G else G
            Q = [q for z in rings for q in z]
            mx, my = (min(q[0] for q in Q) + max(q[0] for q in Q)) / 2, (min(q[1] for q in Q) + max(q[1] for q in Q)) / 2
            X, Y = x + (mx * c - my * s) * r, y + (mx * s + my * c) * r
            o = out or (1 if how == "out" else 0)
            if how == "spin":                                                 # round the middle of the thing, not of the part
                d = _spin(1 if ph * 7 % 2 < 1 else -1)(X - x, Y - y)
                p.put(G, X, Y, ph + step, _line(*d), w * thick, (math.cos(math.atan2(Y - y, X - x)), math.sin(math.atan2(Y - y, X - x)), r * 2.6), 0)
            else:
                p.put(G, X, Y, ph + step, go, w * thick, (-s, c, r * 2.8), o)

    def lay(p):
        free, left = [], p.S.wide
        for G, *_q in p.L[::-1]:
            free.append(left)
            left = _clip(left, _union(G), SUB)
        for (G, x, y, ph, go, hair, flat, out), f in zip(p.L, free[::-1]):
            if ph is None:
                _put(p.S.doc, "Shapes", _clip(G, p.S.page, AND), str(p.S.ring[0]))
            elif f and _clip(G, f, AND):
                p.S.lay(G, x, y, lambda _a, _b, ph=ph: ph, go, hair, None, flat, out, f)


# ---------------------------------------------------------------- how they stand on the page
def _whirl(P, rng, K, W, H, m, cx, cy):
    arms, k = rng.choice([10, 12, 14]), rng.choice([-1, 1])
    q = {10: 1.66, 12: 1.53, 14: 1.44}[arms]
    bend, r, j, L, way = math.pi / arms * rng.choice([1.0, 0.8]) * k, m * 0.135, 0, [], rng.choice([-1, 1])
    lead = math.atan2(bend, math.log(q))
    while r < math.hypot(W, H) / 2 * 1.2:
        for i in range(arms):
            a = TAU * i / arms + bend * j
            g = a + lead
            L.append((K[i % len(K)], cx + r * math.cos(a), cy + r * math.sin(a), r * math.pi / arms * 1.04 * (0.80 if K[0] == "bat" else 1.0), _line(way * math.cos(g), way * math.sin(g)), i / arms * 2 + j * 0.10, a + math.pi / 2))
        r *= q
        j += 1
    for q in L[::-1]:
        P.thing(*q)
    P.thing(K[0], cx, cy, m * 0.082, _grow(1), 0.0, 0.0, 1)
    return f"Vortex Of {NAMES[K[0]]}"


def _bloom(P, rng, K, W, H, m, cx, cy):
    """As the seeds stand in a sunflower: every next one a golden angle on, larger the farther out."""
    far, c, k, L = math.hypot(W, H) / 2 * 1.15, m * rng.choice([0.075, 0.090]), rng.choice([1, 1, -1]), []
    n = 1
    while True:
        r = c * n ** 0.62
        if r > far:
            break
        a = n * 2.399963
        if r < m * 0.105 + c * 0.80 * n ** 0.12:                              # room for the one in the middle
            n += 1
            continue
        L.append((K[n % len(K)], cx + r * math.cos(a), cy + r * math.sin(a), c * 0.80 * n ** 0.12, _line(k * math.cos(a), k * math.sin(a)), r / m * 1.3 + (n % 3) * 0.06, math.sin(n * 1.7) * 0.22))
        n += 1
    for q in L[::-1]:
        P.thing(*q)
    P.thing(K[0], cx, cy, m * 0.098, _grow(1), 0.0, 0.0, 1)
    return f"Exploding {NAMES[K[0]]}"


def _rows(P, rng, K, W, H, m, cx, cy, up=False):
    n = rng.choice([3, 4])
    A, B = (H, W) if up else (W, H)
    rows = max(2, round(B / m * n))
    h = B / rows
    cols = max(2, round(A / (h * 1.02)))
    d = A / cols
    for j in range(rows):
        s = 1 if j % 2 == 0 else -1
        for i in range(-1, cols + 1):
            a, b = (i + 0.5 + 0.5 * (j % 2)) * d, (j + 0.5) * h
            x, y = (b, a) if up else (a, b)
            P.thing(K[(i + j) % len(K)] if len(K) < 3 else K[(i + 2 * j) % len(K)], x, y, min(h, d) * (0.52 if K[0] == "bat" and len(K) == 1 else 0.45), _line(0.0, -float(s)) if up else _line(float(s), 0.0), i * 0.14 + j * 0.21)
    return f"{'Floating' if up else 'Marching'} {NAMES[K[0]]}"


def _wheel(P, rng, K, W, H, m, cx, cy):
    r0, j = m * 0.285, 0
    P.thing(K[0], cx, cy, m * 0.165, _grow(1), 0.0, 0.0, 1)
    while r0 < math.hypot(W, H) / 2 + m * 0.12:
        z = m * 0.074 * (1 + 0.17 * j)
        cnt = max(6, round(TAU * r0 / (z * 2.15) / 2) * 2)
        s = 1 if j % 2 == 0 else -1
        for i in range(cnt):
            a = TAU * i / cnt
            P.thing(K[(i + j) % len(K)], cx + r0 * math.cos(a), cy + r0 * math.sin(a), z, _line(-s * math.sin(a), s * math.cos(a)), i / cnt * 2 + j * 0.15, a + math.pi / 2)
        r0 += z * 2.22
        j += 1
    return f"Rings Of Turning {NAMES[K[0]]}"


def _sun(P, rng, kind, W, H, m, cx, cy):
    """A large one before rays that seem to turn, rings of rays one against the other."""
    far, n, k = math.hypot(W, H) / 2 * 1.1, rng.choice([20, 24, 30]), rng.choice([-1, 1])
    r, j = m * 0.14, 0
    while r < far:
        q = r * rng.choice([1.55, 1.75])
        for i in range(n):
            a0 = TAU * (i + 0.5 * (j % 2)) / n
            a1 = a0 + TAU / n * 0.54
            A = [a0 + (a1 - a0) * z / 6 for z in range(7)]
            s = k if j % 2 == 0 else -k
            G = _polys([_right([(cx + r * math.cos(a), cy + r * math.sin(a)) for a in A] + [(cx + q * 0.985 * math.cos(a), cy + q * 0.985 * math.sin(a)) for a in A[::-1]])])
            a = (a0 + a1) / 2
            P.put(G, cx, cy, i / n * 3 * s + j * 0.3, _line(-math.sin(a) * s, math.cos(a) * s), P.hair * min(1.5, 0.6 + r / m), (math.cos(a), math.sin(a), m * 1.6))
        r = q
        j += 1
    P.thing(kind, cx, cy, m * 0.36, _grow(1), 0.0, 0.0, 1, P.hair * 1.25)
    one = NAMES[kind][:-3] + "y" if NAMES[kind].endswith("ies") else NAMES[kind].rstrip("s")
    return f"Giant {one} On Turning Rays"


def _tunnel(P, rng, kind, W, H, m, cx, cy):
    """One inside the other without end."""
    out = {"clover": None, "egg": _token("egg")[0][0], "pumpkin": None, "star": _star(5, 1.0, 0.52, -math.pi / 2)}[kind]
    if out is None:
        U = _union([q for z in _parts(kind)[1:5 if kind == "clover" else 6] for q in _big(z[0][0])])
        o = pc.PyclipperOffset(2.0, 0.05 * SC)                              # a little wider, so that the parts are one
        o.AddPaths(U, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        out = _small([max(o.Execute(0.05 * FINE * SC), key=lambda q: abs(pc.Area(q)))])[0]
    q, k, turn = rng.choice([1.27, 1.34]), rng.choice([1, 1, -1]), rng.choice([0.0, 0.06, -0.06])
    turn = 0.0 if kind != "egg" else turn                    # (their waists would run into the next ring)
    r, j = m * 0.13, 0
    N = []
    while r < math.hypot(W, H) * 1.3:
        N.append((r, r * (1 + (q - 1) * 0.58), j))
        r *= q
        j += 1
    for a, b, j in N:
        c, s = math.cos(turn * j), math.sin(turn * j)
        ring = lambda z: _polys([_right([(cx + (x * c - y * s) * z, cy + (x * s + y * c) * z) for x, y in out])])
        P.put(_clip(ring(b), ring(a), SUB), cx, cy, j * 0.13 * k, _grow(k), P.hair * min(1.7, 0.5 + b / m * 2.0), (0.0, 1.0, m * 40), k)
    P.thing(kind, cx, cy, m * 0.112, _grow(k), 0.0, 0.0, k)
    return f"Endless Tunnel Of {NAMES[kind]}"


# ---------------------------------------------------------------- one scene of its own for every day
def _rainbow(P, rng, W, H, m, cx, cy):
    """A pot of gold, and over it rainbows whose bricks seem to run into it."""
    y0 = H * 0.80
    r, j = m * 0.40, 0
    w = m * 0.085
    while r < math.hypot(W / 2, y0) + w:
        n = max(6, round(math.pi * r / (w * 1.55)))
        s = 1 if j % 2 == 0 else -1
        for i in range(-3, n + 3):
            a0 = math.pi + math.pi * (i + 0.5 * (j % 2)) / n
            a1 = a0 + math.pi / n * 0.80
            A = [a0 + (a1 - a0) * z / 6 for z in range(7)]
            G = _polys([_right([(cx + r * math.cos(a), y0 + r * math.sin(a)) for a in A] + [(cx + (r + w * 0.84) * math.cos(a), y0 + (r + w * 0.84) * math.sin(a)) for a in A[::-1]])])
            a = (a0 + a1) / 2
            P.put(G, cx, y0, i / n * 2.0 * s + j * 0.125, _line(-math.sin(a) * s, math.cos(a) * s), P.hair, (math.cos(a), math.sin(a), m * 1.6))
        r += w
        j += 1
    step = m * 0.115                                                          # clovers on the ground beside it
    for q in range(-1, math.ceil((H - y0) / step) + 2):
        for i in range(-math.ceil(W / step / 2) - 1, math.ceil(W / step / 2) + 2):
            x, y = cx + (i + 0.5 * (q % 2)) * step, y0 + step * 0.72 + q * step * 0.86
            if y > y0 + step * 0.5:
                P.thing("shamrock", x, y, step * 0.47, _line(1.0 if q % 2 else -1.0, 0.0), i * 0.17 + q * 0.2)
    P.thing("pot", cx, y0 - m * 0.10, m * 0.30, _grow(1), 0.0, 0.0, 1, P.hair * 1.1)
    return "Rainbow And Pot Of Gold"


def _garden(P, rng, W, H, m, cx, cy):
    """Daisies that seem to turn against each other, eggs between them."""
    n = rng.choice([2, 2.6, 3])
    nx, ny = max(1, round(W / m * n)), max(1, round(H / m * n))
    cw, ch = W / nx, H / ny
    R = min(cw, ch) * 0.50
    for j in range(ny):
        for i in range(nx):
            x, y = (i + 0.5) * cw, (j + 0.5) * ch
            k, ph = 1 if (i + j) % 2 == 0 else -1, i * 0.19 + j * 0.27
            for z in range(10):
                a = TAU * (z + 0.5 * (i % 2)) / 10
                X, Y = x + R * 0.62 * math.cos(a), y + R * 0.62 * math.sin(a)
                P.put(_polys([_right(_oval(X, Y, R * 0.37, R * 0.165, a))]), X, Y, ph + z / 10 * 2, _line(-k * math.sin(a), k * math.cos(a)), P.hair * (0.6 + R / m), (math.cos(a), math.sin(a), R * 2.4))
            P.thing("hub", x, y, R * 0.27, _grow(1), ph + 0.4, 0.0, 1)
    for j in range(-1, ny):
        for i in range(-1, nx):
            P.thing(rng.choice(["egg", "egg2", "egg3"]), (i + 1) * cw, (j + 1) * ch, (math.hypot(cw, ch) / 2 - R) * 1.02, _line(0.0, -1.0), 0.3 + i * 0.13 + j * 0.2, 0.0)
    return "Turning Daisies And Easter Eggs"


def _web(P, rng, W, H, m, cx, cy):
    """A cobweb that seems to draw everything in, and who made it."""
    n, q, k = rng.choice([14, 16, 18]), 1.27, -1
    r, j = m * 0.17, 0
    while r < math.hypot(W, H) / 2 * 1.25:
        t = r * (1 + (q - 1) * 0.84)
        for i in range(n):
            a0, a1 = TAU * (i + 0.05) / n, TAU * (i + 0.95) / n
            sag = lambda z, f: r * z * (1 - 0.20 * math.sin(math.pi * f))
            up = [(cx + sag(1, f) * math.cos(a0 + (a1 - a0) * f), cy + sag(1, f) * math.sin(a0 + (a1 - a0) * f)) for f in (g / 10 for g in range(11))]
            lo = [(cx + sag(t / r, f) * math.cos(a0 + (a1 - a0) * f), cy + sag(t / r, f) * math.sin(a0 + (a1 - a0) * f)) for f in (g / 10 for g in range(11))]
            a = (a0 + a1) / 2
            P.put(_polys([_right(up + lo[::-1])]), cx, cy, j * 0.12 + (i % 2) * 0.5, _line(k * math.cos(a), k * math.sin(a)), P.hair * min(1.5, 0.5 + r / m * 1.6), (math.cos(a), math.sin(a), m * 3.0))
        r *= q
        j += 1
    R = m * 0.18
    P.put(_polys([_right(_oval(cx, cy, R * 0.94))]), cx, cy, 0.25, _grow(1), P.hair, (0.0, 1.0, m), 1)
    for s in (-1, 1):                                                         # the spider: legs, back, head, eyes
        for z, (x1, y1, x2, y2) in enumerate(((0.62, -0.72, 0.86, -1.30), (0.86, -0.36, 1.42, -0.52), (0.86, 0.16, 1.42, 0.42), (0.62, 0.60, 0.88, 1.28))):
            L = [(0.10, -0.12 + 0.10 * z), (x1, y1), (x2, y2)]
            w = 0.075
            side = lambda e: [(s * (a + e * w * (1 if z in (1, 2) else 1.0)), b + e * w * (-1 if z < 2 else 1) * -1) for a, b in L]
            P.put(_polys([_right([(cx + a * R, cy + b * R) for a, b in side(1) + side(-1)[::-1]])]), cx, cy, 0.75 + z * 0.05, _line(0.0, 1.0), P.hair * 0.5, (0.0, 1.0, R * 4))
    P.put(_polys([_right(_oval(cx, cy + R * 0.34, R * 0.44, R * 0.52))]), cx, cy + R * 0.34, 0.70, _grow(1), P.hair * 0.8, (0.0, 1.0, R * 3), 1)
    P.put(_polys([_right(_oval(cx, cy - R * 0.30, R * 0.27))]), cx, cy - R * 0.30, 0.86, _grow(1), P.hair * 0.6, (0.0, 1.0, R * 3), 1)
    for s in (-1, 1):
        P.put(_polys([_right(_oval(cx + s * R * 0.10, cy - R * 0.36, R * 0.055, n=20))]), cx + s * R * 0.1, cy - R * 0.36, 0.36, _grow(1), P.hair * 0.3, (0.0, 1.0, R * 3), 1)
    return "Endless Spider Web"


def _moon(P, rng, W, H, m, cx, cy):
    """Rings of moonlight, bats that seem to fly round, a pumpkin before the moon."""
    r, j = m * 0.40, 0
    while r < math.hypot(W, H) / 2 * 1.1:
        P.put(_clip(_polys([_right(_oval(cx, cy, r + m * 0.040, n=160))]), _polys([_right(_oval(cx, cy, r, n=160))]), SUB), cx, cy, -j * 0.12, _grow(1), P.hair, (0.0, 1.0, m * 40), 1)
        r += m * 0.072
        j += 1
    for q, (R, n, z) in enumerate(((m * 0.50, 7, m * 0.128), (m * 0.80, 9, m * 0.165), (m * 1.14, 12, m * 0.18))):
        s = 1 if q % 2 == 0 else -1
        for i in range(n):
            a = TAU * (i + 0.5 * q) / n
            P.thing("bat", cx + R * math.cos(a), cy + R * math.sin(a), z, _line(-s * math.sin(a), s * math.cos(a)), 0.5 + i / n * 2 + q * 0.2, a + math.pi / 2)
    P.put(_polys([_right(_oval(cx, cy, m * 0.355, n=140))]), cx, cy, 0.0, _grow(1), P.hair, (0.0, 1.0, m * 1.7), 1)
    P.thing(rng.choice(["pumpkin", "pumpkin", "ghost"]), cx, cy, m * 0.27, _grow(1), 0.45, 0.0, 1, P.hair * 1.05)
    return "Bats Around A Haunted Moon"


def _works(P, rng, W, H, m, cx, cy):
    """Fireworks that seem to burst for ever; each has its own part of the sky."""
    C = []
    for _ in range(max(3, round(W * H / m / m / rng.choice([0.24, 0.30, 0.40])))):              # every next one where the most room is
        T = [(rng.uniform(0.04, 0.96) * W, rng.uniform(0.04, 0.96) * H) for _q in range(60)]
        C.append(max(T, key=lambda t: min([math.hypot(t[0] - a, t[1] - b) for a, b in C] or [0])))
    for z, (X, Y) in enumerate(C):
        n, r, j = rng.choice([16, 20, 24]), m * 0.055, 0
        ph = rng.random()
        while r < m * 0.9:
            q = r * 1.36
            for i in range(n):
                a = TAU * (i + 0.5 * (j % 2)) / n
                x, y = X + (r + q) / 2 * math.cos(a), Y + (r + q) / 2 * math.sin(a)
                L, B = (q - r) * 0.60, min(r * math.pi / n * 0.94, m * 0.026)
                room = min((math.hypot(x - a_, y - b_) - math.hypot(x - X, y - Y)) for a_, b_ in C if (a_, b_) != (X, Y)) if len(C) > 1 else 9e9
                if room < L * 1.35:
                    continue
                D = [(L * t, B * math.sin(math.pi * ((t + 1) / 2) ** 1.7)) for t in (-1 + 2 * g / 16 for g in range(17))]
                G = D + [(u, -w) for u, w in D[-2:0:-1]]
                G = _polys([_right([(x + u * math.cos(a) - w * math.sin(a), y + u * math.sin(a) + w * math.cos(a)) for u, w in G])])
                P.put(G, x, y, ph - j * 0.15, _line(math.cos(a), math.sin(a)), P.hair * min(1.2, 0.55 + r / m * 2), (math.cos(a), math.sin(a), m * 0.9))
            r = q
            j += 1
        P.thing("star", X, Y, m * 0.050, _grow(1), ph + 0.2, 0.0, 1)
    near = [(x, y) for _G, x, y, *_q in P.L]
    for i in range(1500):                                                     # stars in what is left of the sky
        x, y, z = rng.uniform(0, 1) * W, rng.uniform(0, 1) * H, m * rng.choice([0.034, 0.024, 0.016])
        if all(math.hypot(x - a, y - b) > z + m * 0.034 for a, b in near):
            near.append((x, y))
            P.thing("star", x, y, z, _grow(1), i * 0.37, 0.0, 1)
    return "Fireworks That Burst Forever"


def _flag(P, rng, W, H, m, cx, cy):
    """Waving stripes that slide against each other, and a field of stars."""
    n = rng.choice([9, 11, 13])
    h, amp, lam = H / n, H * 0.045, W / rng.choice([1, 2]) * 1.0
    wave = lambda x: amp * math.sin(TAU * x / lam) + amp * 0.35 * math.sin(TAU * 2 * x / lam + 1.0)
    d = m * 0.115
    for j in range(-2, n + 2):
        s = 1 if j % 2 == 0 else -1
        for i in range(-1, math.ceil(W / d) + 2):
            x0, x1 = (i + 0.5 * (j % 2)) * d, (i + 0.5 * (j % 2) + 0.82) * d
            U = [x0 + (x1 - x0) * z / 6 for z in range(7)]
            lean = h * 0.30 * s
            y0, y1 = j * h + h * 0.08, (j + 1) * h - h * 0.08
            G = _polys([_right([(x - lean, y0 + wave(x)) for x in U] + [((x0 + x1) / 2 + lean * 1.4, (y0 + y1) / 2 + wave(x1))][:0] + [(x + lean, y1 + wave(x)) for x in U[::-1]])])
            P.put(G, (x0 + x1) / 2, (y0 + y1) / 2, i * d / W * 2.0 + j * 0.5, _line(float(s), 0.0), P.hair, (1.0, 0.0, W * 0.9))
    w, k = W * 0.46, max(4, n // 2 + 1)                                       # the field, on the top left
    U = [-m * 0.1 + (w + m * 0.1) * z / 40 for z in range(41)]
    P.put(_polys([_right([(x, -m * 0.2) for x in U] + [(x, k * h + wave(x)) for x in U[::-1]])]), w / 2, k * h / 2, None, _line(1.0, 0.0), P.hair, (0.0, 1.0, H * 5))      # (this one keeps its dark blue)
    rows = 4
    cols = max(3, round(w / (k * h) * rows))
    for j in range(rows):
        for i in range(cols):
            x = (i + 0.5 + (0.22 if j % 2 else -0.22)) * w / cols
            y = (j + 0.5) * k * h / rows
            P.thing("star", x, y + wave(x) * 0.9, min(w / cols, k * h / rows) * 0.43, _line(1.0 if j % 2 else -1.0, 0.0), 0.35 + i * 0.12 + j * 0.2)
    return "Sliding Stars And Stripes"


PLAN = {
    "luck": ([["shamrock"], ["clover"], ["coin", "shamrock"], ["hat", "shoe"], ["shoe", "clover"], ["pot", "hat", "coin"]], ["pot", "hat", "coin", "clover"], "clover", [_rainbow, _rainbow, _rainbow]),
    "egg": ([["egg", "egg2"], ["bunny", "egg3"], ["chick", "egg2"], ["bunny", "chick", "tulip"], ["tulip", "daisy"], ["daisy", "egg"]], ["bunny", "chick", "egg2", "bunny"], "egg", [_garden, _garden, _garden]),
    "spook": ([["pumpkin"], ["bat"], ["ghost", "pumpkin"], ["bat", "eye"], ["corn", "ghost"], ["pumpkin", "bat", "corn"], ["eye"]], ["pumpkin", "ghost", "pumpkin", "eye"], "pumpkin", [_web, _web, _moon, _moon]),
    "july": ([["star"], ["star", "rocket"], ["topper", "star"], ["rocket"]], ["star", "topper", "star"], "star", [_works, _works, _flag, _flag])}


def _make(day):
    key = day + "_trance"

    def make(rng, W, H, pal=None):
        D = DAYS[day]
        nm, bg, C = asked(rng.choice(D["sets"]))
        want = params.get().background
        bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.35), "dark": mix(bg, "#000000", 0.45)}.get(want, bg)
        S = Stage(W, H, bg, C, min(W, H))
        P = Pile(S, S.m * 0.0058)
        packs, big, hole, own = PLAN[day]
        lay = rng.choice([_whirl, _bloom, _rows, "up", _wheel, _sun, _tunnel] + own)
        K = rng.choice(packs)
        a = (W, H, S.m, W / 2, H / 2)
        if lay == "up":
            what = _rows(P, rng, K, *a, up=True)
        elif lay is _sun:
            what = _sun(P, rng, rng.choice(big), *a)
        elif lay is _tunnel:
            what = _tunnel(P, rng, hole, *a)
        elif lay in own:
            what = lay(P, rng, *a)
        else:
            what = lay(P, rng, K, *a)
        P.lay()
        doc, inf = _end(S, key, nm, C, what, f"{D['day']} art that stands still: only its colours run, and it seems to move.", D["tags"])
        return doc, _say(inf, f", {D['day']} Background")
    make.__name__ = key
    return make


STYLES = {"luck_trance": "Pots of gold, hats, clovers (motion illusion)", "egg_trance": "Bunnies, eggs, daisies (motion illusion)", "spook_trance": "Pumpkins, bats, cobwebs (motion illusion)", "july_trance": "Fireworks, stars and stripes (motion illusion)"}
GENERATORS = {day + "_trance": _make(day) for day in PLAN}
