"""Things that hover round the bling letters beside the balls (orbs.py): signs of metal and stones, and what goes with the music and the money. Each is a
handful of flat shapes that is turned in space for a picture or for a frame of a video: fn(P, x, y, r, t, own, C, turns) adds [(rings, colour)] to P.
C: a stone in six shades; own: a number of its own; turns: how often it moves to and fro in the time of the video."""
import contextvars
import functools
import math
import random

import pyclipper as pc

from . import traced
from . import japanart
from .core import mix

TAU = math.tau
GOLD = ["#3E1F04", "#7A4508", "#B87412", "#E8A820", "#FFD95A", "#FFF3B8", "#FFFFFF"]
STEEL = ["#14181F", "#39424F", "#6E7A8A", "#A4B0BE", "#D3DBE4", "#F3F7FA", "#FFFFFF"]
INK = "#0A0610"
BIG = contextvars.ContextVar("vs_big", default=0)                             # from this radius on it is drawn finely
SWAY = contextvars.ContextVar("vs_sway", default=False)                       # heads turn to and fro, not all the way round
SKULL = contextvars.ContextVar("vs_skull", default="auto")                       # which colour hovering skulls have (airskull.HUES)
SOFT = contextvars.ContextVar("vector_studio_soft_edges", default=False)      # hardly any outline: designs made since 1.324
PAGE = contextvars.ContextVar("vector_studio_things_page", default=None)     # the page as seen through clear things (orbs.about), if there is one
LIVE = contextvars.ContextVar("vector_studio_things_move", default=0)     # for a frame of a video (the short side of the page), not for a picture (0)
SIGNS = {"biohazard": "Biohazard signs", "radio": "Radioactive signs", "volt": "High voltage signs", "fire": "Flammable signs", "poison": "Poison signs", "aim": "Crosshairs", "skull": "Skulls", "crown": "Crowns", "dollar": "Dollar signs", "star": "Stars", "grill": "Grills (gold teeth)", **japanart.SIGNS}
KINDS = {"hazard": "Hazard signs, mixed", **{"s_" + k: v for k, v in SIGNS.items()}, "diamond": "Cut diamonds", "ring": "Diamond rings", "coin": "Gold coins", "bar": "Gold bars", "cash": "Stacks of cash", "iced": "Blinged out dollar bills", "tape": "Cassettes", "record": "Records",
         "cd": "CDs", "speaker": "Speakers", "mic": "Microphones", "wheel": "Spinning rims", "eight": "8-balls", "lock": "Padlocks", "boombox": "Boomboxes", "cup": "Double cups of purple", "pager": "Pagers", "tag": "Dog tags", "card": "Playing cards", "koban": "Old Japanese gold coins", "japan": "All Japanese things mixed", "street": "All street things mixed"}
HAZARD = ["s_biohazard", "s_radio", "s_volt", "s_fire", "s_poison"]
STREET = ["diamond", "ring", "coin", "bar", "cash", "tape", "tape", "record", "cd", "speaker", "mic", "wheel", "eight", "boombox", "pager", "lock", "tag", "card", "s_dollar", "s_crown", "s_skull", "s_grill"]
FINISH = {"auto": "Random", "gold": "Gold", "chrome": "Chrome", "stones": "Set with stones", "holo": "Holographic"}


HOLO = (["#3A1F4E", "#7A3A8E", "#E070C0", "#FFC08A", "#F8F09A", "#8AE8F4", "#FFFFFF"], ["#1E2A6A", "#4A5AD0", "#8A8CF8", "#F08AD8", "#FFD8B8", "#C8FFE8", "#FFFFFF"])      # foil, in two ways


def _turned(yaw, pitch, roll):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)

    def go(X, Y, Z=0.0):
        X, Y = X * cr - Y * sr, X * sr + Y * cr
        X, Z = X * cy + Z * sy, -X * sy + Z * cy
        return X, Y * cp - Z * sp, Y * sp + Z * cp
    return go


def _sway(own, t, turns, much=0.55, tilt=0.22):
    """To and fro: (yaw, pitch, roll)."""
    g = random.Random(own)
    a, b, c = g.uniform(0, TAU), g.uniform(0, TAU), g.uniform(-0.38, 0.38)
    return much * math.sin(TAU * turns * t + a), tilt * math.sin(TAU * turns * t + b), c + 0.10 * math.sin(TAU * turns * t + a + 1)


def _round(r, n=40, x=0.0, y=0.0, b=None):
    return [(x + r * math.cos(TAU * i / n), y + (r if b is None else b) * math.sin(TAU * i / n)) for i in range(n)]


def _rect(w, h, e=0.0, x=0.0, y=0.0):
    """A rectangle, half as wide as w and half as high as h, with round corners."""
    if not e:
        return [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]
    return [(x + sx * (w - e) + e * math.cos(a0 + i * math.pi / 10), y + sy * (h - e) + e * math.sin(a0 + i * math.pi / 10)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for i in range(6)]


def _plate(P, x, y, r, way, body, art, deep, side, line=0.045):
    """A flat thing of some thickness: its body, seen a little from the side, and what is on its front. body, art: rings, 1 from the middle to the edge."""
    go = _turned(*way)
    at = lambda q, z: [(x + r * X, y + r * Y) for X, Y, _z in (go(a, b, z) for a, b in q)]
    n = max(3, min(12 if deep < 0.2 else 30, int(2 + deep * (26 if deep < 0.2 else 110) * max(abs(math.sin(way[0])), abs(math.sin(way[1]))))))
    soft = SOFT.get()
    big = _grown(body, 0.26 * line if soft else line)
    ink = mix(side[0], INK, 0.35) if soft else INK
    for i in range(n + 1):
        P.append(([at(q, -deep + 2 * deep * i / n) for q in big], ink))
    for i in range(n + 1):
        P.append(([at(q, -deep + 2 * deep * i / n) for q in body], mix(side[0], side[1], 0.35 + 0.65 * i / n)))
    for rings, c in art:
        P.append(([at(q, deep) for q in rings], c))


def _grown(rings, d):
    key = (len(rings), tuple(rings[0][0]), tuple(rings[-1][-1]), len(rings[0]), round(d, 3))
    if key not in _GREW:
        o = pc.PyclipperOffset(3, 300)
        o.AddPaths(_int(rings), pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        _GREW[key] = _real(o.Execute(d * 1e5))
    return _GREW[key]


_GREW = {}
_int = lambda rings: [[(int(a * 1e5), int(b * 1e5)) for a, b in q] for q in rings]
_real = lambda rings: [[(a / 1e5, b / 1e5) for a, b in q] for q in rings]


def _grill():
    from .emblems import _bar, _less, _oval, _or, _poly, _soft
    T = []
    for i, (w, h) in enumerate(((0.21, 0.40), (0.18, 0.36), (0.19, 0.42), (0.16, 0.32))):
        x = (0.0, 0.40, 0.74, 1.06)[i] + 0.205
        for s in (-1, 1):
            up = 0.10 * x * x
            T.append(_soft(_poly([(s * (x - w), -0.34 + up), (s * (x + w), -0.34 + up), (s * (x + 0.86 * w), -0.34 + up + 2 * h), (s * (x - 0.86 * w), -0.34 + up + 2 * h)]), 0.05))
    return _less(_or(*T), *[_bar(s * x, -0.5, s * x, 0.7, 0.028) for x in (0.0, 0.405, 0.775, 1.11) for s in (-1, 1)])


@functools.lru_cache(maxsize=64)
def _sign(kind):
    """Outline of a sign, its face (a little within) and where stones stand on it, all 1 from the middle to the edge."""
    from . import bling, emblems
    from .overprint import SC
    if kind == "grill":
        P = pc.SimplifyPolygons(_grill(), pc.PFT_EVENODD)
        X, Y = [a for q in P for a, _b in q], [b for q in P for _a, b in q]
        k, cx, cy = 2 / (max(X) - min(X)), (max(X) + min(X)) / 2, (max(Y) + min(Y)) / 2
        G = bling._pieces([[(int((a - cx) * k * 100 * SC), int((b - cy) * k * 100 * SC)) for a, b in q] for q in P])
    else:
        G = emblems.letter(kind, 0, 0, 100)
    G = [pc.CleanPolygons(g, 0.05 * SC) for g in G]
    small = lambda g: [[(a / SC / 100, b / SC / 100) for a, b in q] for q in g if len(q) > 2]
    out = pc.PyclipperOffset(3, 0.2 * SC)
    out.AddPaths([q for g in G for q in g if len(q) > 2], pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    body = small(out.Execute(3.6 * SC))
    face, stones, rng = [], [], random.Random(kind)
    for g in G:
        g = [q for q in g if len(q) > 2]
        if not g:
            continue
        face += small(g)
        for a, b, d in bling._gems(rng, g, 5.4):
            if d > 1.5:
                stones.append((a / 100, b / 100, 0.97 * d / 100))
    return body, face, stones


def sign(kind):
    def go(P, x, y, r, t, own, C, turns, finish="gold"):
        body, face, stones = _sign(kind)
        if finish == "stones" and kind in ("cat", "daruma", "seal"):          # (stones would hide their faces)
            finish = "gold"
        way = _sway(own, t, turns, 0.62)
        ramp = HOLO[own % 2] if finish == "holo" else STEEL if finish == "chrome" or finish == "stones" and own % 3 == 0 else GOLD
        art = [(body, ramp[3]), (_moved(body, 0.010, 0.014), ramp[1]), (face, ramp[2])]
        lie = math.sin(way[0]) * 1.5 + 0.4 * math.sin(way[1]) + (own % 7) * 0.3
        if finish == "stones":
            art = [(body, ramp[4]), (_moved(body, 0.012, 0.016), ramp[2]), (face, ramp[1])]
        F = _int(face)
        for i in range(0 if finish == "stones" else 15):                      # the light that slides over it as it turns
            a, w = -1.7 + 3.4 * i / 15, 3.4 / 15
            v = 0.52 + 0.34 * math.sin(2.7 * a + 3.2 * lie) + 0.20 * math.sin(6.1 * a - 4 * lie)
            strip = _int([[(a - 0.55, -1.2), (a + w * 1.06 - 0.55, -1.2), (a + w * 1.06 + 0.55, 1.2), (a + 0.55, 1.2)]])
            o = pc.Pyclipper()
            o.AddPaths(F, pc.PT_SUBJECT, True)
            o.AddPaths(strip, pc.PT_CLIP, True)
            Q = o.Execute(pc.CT_INTERSECTION, pc.PFT_EVENODD, pc.PFT_NONZERO)
            if Q:
                v = max(0.0, min(0.999, v)) * 5
                art.append((_real(Q), mix(ramp[1 + int(v)], ramp[2 + int(v)], round((v - int(v)) * 4) / 4)))
        if finish == "stones":
            go_ = _turned(*way)
            for k in range(3):
                by = {}
                for i, (a, b, q) in enumerate(stones):
                    h = (math.sin(i * 91.7 + own) * 43758.5453) % 1.0
                    v = 0.50 + 0.10 * (-a - b) + 0.34 * math.sin(9 * lie + 40 * h)
                    j = max(0, min(5, int(v * 6)))
                    s, c = ((1.0, max(0, j - 1)), (0.76, j), (0.40, min(5, j + 1)))[k]
                    e = 0.0 if k < 2 else 0.18 * q
                    by.setdefault(c, []).append(_round(q * s, 9 if k < 2 else 6, a - e, b - e))
                for c, L in by.items():
                    art.append((L, C[c]))
        _plate(P, x, y, r, way, body, art, 0.10, ramp)
    return go


def _moved(rings, dx, dy):
    return [[(a + dx, b + dy) for a, b in q] for q in rings]


def _solid(P, x, y, r, way, V, F, shade, line=1.06):
    """A body with flat sides: V its corners, F its sides (numbers of corners, seen from outside), shade(side, normal): its colour, or a list of more to draw on it."""
    go = _turned(*way)
    W = [go(*v) for v in V]
    seen = []
    for no, f in enumerate(F):
        a, b, c = W[f[0]], W[f[1]], W[f[2]]
        u, w = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        q = math.sqrt(sum(e * e for e in n)) or 1.0
        n = [e / q for e in n]
        m = [sum(W[i][k] for i in f) / len(f) for k in range(3)]
        mid = [sum(p[k] for p in W) / len(W) for k in range(3)]
        if sum(e * (g - h) for e, g, h in zip(n, m, mid)) < 0:
            n = [-e for e in n]
        if n[2] > 0.0:
            seen.append((m[2], no, f, n))
    line = 1 + 0.28 * (line - 1) if SOFT.get() else line
    pts = [(x + r * line * p[0], y + r * line * p[1]) for p in W]
    from .orbs import _hull
    P.append(([_hull(pts)], INK))
    for _z, no, f, n in sorted(seen):
        P.append(([[(x + r * W[i][0], y + r * W[i][1]) for i in f]], shade(no, n)))
    return go, seen


def _lit(ramp, n, more=0.0):
    v = max(0.0, min(0.999, 0.44 + 0.40 * (-0.45 * n[0] - 0.75 * n[1]) + 0.16 * n[2] + more)) * (len(ramp) - 1)
    return mix(ramp[int(v)], ramp[int(v) + 1], v - int(v))


def diamond(P, x, y, r, t, own, C, turns, finish=None):
    n, V, F = 8, [], []
    ring = lambda q, h, o=0.0: [(q * math.cos(TAU * (i + o) / n), h, q * math.sin(TAU * (i + o) / n)) for i in range(n)]
    V = ring(0.56, -0.62, 0.5) + ring(0.80, -0.44) + ring(1.0, -0.20, 0.5) + [(0, 0.96, 0)] + ring(0.52, 0.40)
    T, S, G, K = range(0, n), range(n, 2 * n), range(2 * n, 3 * n), 3 * n
    L = range(3 * n + 1, 4 * n + 1)
    F.append(tuple(T))
    for i in range(n):
        j = (i + 1) % n
        F += [(T[i], T[j], S[j]), (S[i], T[i], S[j]), (S[i], S[j], G[i]), (S[j], G[i], G[j])]
        F += [(G[i], G[j], L[j]), (L[i], L[j], G[i]), (L[i], L[j], K)]
    g = random.Random(own)
    yaw = TAU * turns * t / n * 2 + g.uniform(0, TAU)

    def shade(no, m):
        h = (math.sin(no * 12.9 + own) * 43758.5) % 1.0
        v = 0.55 + 0.24 * (-0.4 * m[0] - 0.7 * m[1]) + 0.42 * math.sin(7 * m[0] + 5 * m[1] + 9 * h)
        v = max(0.0, min(0.999, v)) * 5
        return mix(C[int(v)], C[int(v) + 1], v - int(v))
    roll = g.uniform(-0.4, 0.4)
    c, s = math.cos(yaw), math.sin(yaw)
    V = [(a * c + b * s, h, -a * s + b * c) for a, h, b in V]
    _solid(P, x, y, r, (0.0, 0.42 + 0.12 * math.sin(TAU * turns * t + own), roll), V, F, shade, 1.04)
    _flare(P, x - 0.30 * r, y - 0.34 * r, 0.42 * r * (0.65 + 0.35 * math.sin(TAU * 2 * turns * t + own)))


def _flare(P, x, y, q, c="#FFFFFF"):
    P.append(([[(x + q * k * math.cos(TAU * i / 8), y + q * k * math.sin(TAU * i / 8)) for i, k in enumerate((1, 0.12) * 4)]], c))


def ring(P, x, y, r, t, own, C, turns, finish=None):
    ramp = GOLD if own % 3 else STEEL
    way = _sway(own, t, turns, 0.6)
    rings = [_round(0.72, 48, 0, 0.26), _round(0.54, 48, 0, 0.26)[::-1]]
    art = [([_round(0.72 - e, 48, 0, 0.26), _round(0.72 - e - 0.036, 48, 0, 0.26)[::-1]], ramp[c]) for e, c in ((0.0, 3), (0.03, 5), (0.06, 4), (0.09, 2), (0.12, 1), (0.148, 3))]
    art.append(([[(-0.30, -0.30), (0.30, -0.30), (0.16, -0.62 + 0.24), (-0.16, -0.62 + 0.24)]], ramp[2]))
    _plate(P, x, y, r, way, rings, art, 0.13, ramp)
    X, Y, _z = _turned(*way)(0, -0.60, 0)
    diamond(P, x + r * X, y + r * Y, 0.46 * r, t, own, C, turns)


def coin(P, x, y, r, t, own, C, turns, finish=None):
    way = _sway(own, t, turns, 0.85)
    face = _sign("dollar")[1]
    lie = 2 * way[0] + own % 5
    art = [([_round(0.94)], GOLD[4]), ([_round(0.80)], GOLD[1]), ([_round(0.775, 40, 0.008, 0.012)], GOLD[2]), ([_round(0.94), _round(0.90)[::-1]], GOLD[5])]
    for i in range(3):
        a = lie + i * 2.1
        art.append(([[(0, 0)] + [(0.775 * math.cos(a + 0.09 * j), 0.775 * math.sin(a + 0.09 * j)) for j in range(6 + 2 * i)]], mix(GOLD[2], GOLD[4], 0.55)))
    k = lambda d: [[(0.60 * a + d, 0.60 * b + d) for a, b in q] for q in face]
    art += [(k(0.022), GOLD[0]), (k(0.0), GOLD[4]), (k(-0.010), GOLD[5])]
    art[-1] = (k(0.0), mix(GOLD[4], GOLD[5], 0.35))
    art += [([_round(0.022, 8, 0.86 * math.cos(TAU * i / 28), 0.86 * math.sin(TAU * i / 28)) for i in range(28)], GOLD[2])]
    _plate(P, x, y, r, way, [_round(0.94)], art, 0.075, GOLD[1:])


def _box(w, h, d, top=1.0):
    V = [(sx * w * (top if sy < 0 else 1), sy * h, sz * d * (top if sy < 0 else 1)) for sy in (-1, 1) for sz in (-1, 1) for sx in (-1, 1)]
    return V, [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]


def bar(P, x, y, r, t, own, C, turns, finish=None):
    a, _b, c = _sway(own, t, turns, 0.5)
    way = (a + (0.6 if own % 2 else -0.6), -0.55 + 0.12 * math.sin(TAU * turns * t + own), c)
    V, F = _box(0.95, 0.26, 0.42, 0.80)
    go, seen = _solid(P, x, y, r, way, V, F, lambda no, n: _lit(GOLD[1:6], n, 0.16 * math.sin(5 * n[0] + 3 * way[0])))
    for _z, no, f, n in sorted(seen):
        W = [V[i] for i in f]
        m = [sum(q[k] for q in W) / 4 for k in range(3)]
        put = lambda s, c: P.append(([[(x + r * p[0], y + r * p[1]) for p in (go(*[m[k] + (q[k] - m[k]) * s for k in range(3)]) for q in W)]], c))
        put(0.93, _lit(GOLD[1:7], n, 0.22))
        put(0.84, _lit(GOLD[1:6], n, 0.02))
        if no == 0:                                                           # stamped on its top
            line = lambda u0, u1, v0, v1, c: P.append(([[(x + r * p[0], y + r * p[1]) for p in (go(0.76 * u, -0.26, 0.336 * v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))]], c))
            for u0, u1, v0, v1 in ((-0.5, 0.5, -0.30, -0.10), (-0.34, 0.34, 0.14, 0.30)):
                line(u0, u1, v0, v1, GOLD[2])
                line(u0 + 0.01, u1, v0 + 0.06, v1, mix(GOLD[3], GOLD[4], 0.5))


PAPER = ("#8B9484", "#C3C9B8", "#E3E7D8", "#F3F5EA")
PRINT = ("#2B3A31", "#55695C", "#8FA091")


HEADS = ("head_buzz", "head_both", "head_hair", "head_none", "punk_none", "skull2_none")     # whose head is on the money: the modelled one of the Underground in sunglasses, or its skull


@functools.lru_cache(maxsize=8)
def bill(who=HEADS[0]):
    """The face of a bank note of no country, seen from -1 to 1 both ways: [(rings, colour)]. Made up; only its paper, its inks and where things stand are like the real ones."""
    from . import fonts
    from .core import subpaths

    def word(txt, x, y, h, font="arvo"):
        R = [[(a / 500, b / 500) for a, b in q] for s in fonts.text(font, txt, 0, 0, 1000, None, "#000000", True)[0] for q in subpaths(s.path, 2) if len(q) > 2]
        x0, x1, y0, y1 = min(a for q in R for a, _ in q), max(a for q in R for a, _ in q), min(b for q in R for _, b in q), max(b for q in R for _, b in q)
        k = 2 * h / (y1 - y0)
        return [[(x + (a - (x0 + x1) / 2) * k / 2.35, y + (b - (y0 + y1) / 2) * k) for a, b in q] for q in R]
    oval = lambda q, n=40, x=0.0, y=0.0: _round(q / 2.35, n, x, y, q)
    frame = lambda w, h, d: [_rect(w, h), _rect(w - d / 2.35, h - d)[::-1]]
    A = [(frame(0.955, 0.89, 0.15), PRINT[1])]
    A.append(([_rect(0.0065, 0.030, 0, -0.80 + 0.032 * i, s * 0.815) for i in range(51) for s in (-1, 1)] + [_rect(0.013, 0.018, 0, s * 0.923, -0.66 + 0.074 * i) for i in range(19) for s in (-1, 1)], PAPER[2]))
    A.append((frame(0.875, 0.715, 0.022), PRINT[2]))
    for i in range(9):                                                        # waves in the paper
        q = [(-0.86 + 0.043 * k, -0.60 + 0.15 * i + 0.035 * math.sin(0.62 * k + i)) for k in range(41)]
        A.append(([q + [(a, b + 0.016) for a, b in q[::-1]]], "#CBD3C2"))
    for sx in (-1, 1):                                                        # the numbers in the corners
        for sy in (-1, 1):
            A.append(([_rect(0.125, 0.185, 0.03, sx * 0.825, sy * 0.69)], PAPER[3]))
            A.append((word("100", sx * 0.825, sy * 0.69, 0.125), PRINT[0]))
    A.append(([_rect(0.40, 0.072, 0, 0.0, 0.815)], PRINT[1]))
    A.append((word("ONE HUNDRED", 0.0, 0.815, 0.052), PAPER[3]))
    A += [([oval(0.735)], PAPER[2]), ([oval(0.70)], PRINT[0]), ([oval(0.665)], "#A9B4A4")]
    A += [([[(-w, h), (w, h), (w, h + 0.017), (-w, h + 0.017)] for h in [-0.60 + 0.052 * i for i in range(24)] for w in [math.sqrt(max(0.0, 0.655 ** 2 - (h + 0.01) ** 2)) / 2.35]], PRINT[1])]
    for lv, R in traced.head(who):
        A.append(([[(a / 2.35, b) for a, b in q] for q in R], ("#26332B", "#4F6356", "#82968A", "#B4C2B6", PAPER[3], "#1E2A23")[lv]))
    A.append(([[(0.53 + 0.17 * k / 2.35 * math.cos(TAU * i / 48), -0.02 + 0.17 * k * math.sin(TAU * i / 48)) for i, k in enumerate((1.18, 1) * 24)], oval(0.125, 24, 0.53, -0.02)[::-1], oval(0.085, 20, 0.53, -0.02)], "#2F8A55"))
    A.append(([oval(0.15, 26, -0.53, -0.02), oval(0.115, 24, -0.53, -0.02)[::-1], oval(0.07, 16, -0.53, -0.02)], PRINT[1]))
    A.append((word("7A 0194 1998 B", 0.56, -0.44, 0.062) + word("7A 0194 1998 B", -0.56, 0.42, 0.062), "#2F8A55"))
    A.append(([_rect(0.17, 0.016, 0, s * 0.56, h) for s, h in ((-1, -0.42), (-1, -0.34), (1, 0.34), (1, 0.42))], PRINT[2]))
    return A


@functools.lru_cache(maxsize=16)
def loose(plain=False, who=HEADS[0]):
    """The same for a note that bends: long sides have places between their ends."""
    def more(q):
        out = []
        for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
            n = max(1, math.ceil(abs(c - a) / 0.16))
            out += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
        return out
    size = lambda q: min(2.35 * (max(a for a, _ in q) - min(a for a, _ in q)), max(b for _, b in q) - min(b for _, b in q))
    B = [([q for q in R if size(q) > 0.27], c) for R, c in bill(who)] if plain else bill(who)
    return [([more(q) for q in R], c) for R, c in B if R]


def _bundle(P, x, y, r, go, own, C, low, size=(0.95, 0.20, 0.405), dx=0.0, dz=0.0, yaw=0.0, who=HEADS[0]):
    """A bundle of notes; low: where it stands."""
    g = random.Random(own)
    w, h, d = size
    ca, sa = math.cos(yaw), math.sin(yaw)

    def at(u, v, q):
        a, b = u * w, q * d
        X, Y, _z = go(dx + a * ca - b * sa, low - h * (v + 1), dz + a * sa + b * ca)
        return x + r * X, y + r * Y
    front = lambda a, b: go(a * ca - b * sa, 0, a * sa + b * ca)[2] > 0
    C8 = [at(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    mx, my = sum(q[0] for q in C8) / 8, sum(q[1] for q in C8) / 8
    H = sorted(set(C8))
    hull = []
    for L in (H, H[::-1]):                                                    # the line round it
        part = []
        for q in L:
            while len(part) > 1 and (part[-1][0] - part[-2][0]) * (q[1] - part[-2][1]) - (part[-1][1] - part[-2][1]) * (q[0] - part[-2][0]) <= 0:
                part.pop()
            part.append(q)
        hull += part[:-1]
    e_ = 0.012 if SOFT.get() else 0.045
    P.append(([[(a + e_ * r * (a - mx) / (math.hypot(a - mx, b - my) + 1e-9), b + e_ * r * (b - my) / (math.hypot(a - mx, b - my) + 1e-9)) for a, b in hull]], INK))
    rag = [(g.uniform(-0.016, 0.010), g.uniform(-0.03, 0.012)) for _ in range(12)]
    N = 11
    for long, s in ((1, -1), (1, 1), (0, -1), (0, 1)):                        # the edges of the notes, none quite like the next
        if not front(*((0, s) if long else (s, 0))):
            continue
        dim = 0.0 if long else 0.22
        for i in range(N):
            v0, v1 = -1 + 2 * i / N, -1 + 2 * (i + 1) / N + 0.02
            k = 1 + (rag[i][1] if long else rag[i][0])
            line = lambda v: [at(e, v + 0.05 * math.sin(3 * e + i), s * k) if long else at(s * k, v, e) for e in (-1, -0.5, 0, 0.5, 1)]
            lo, md, hi = line(v0), line(v0 + 0.55 * (v1 - v0)), line(v1)
            tone = 0.35 + 0.35 * ((i * 0.618 + own * 0.137) % 1.0) + 0.02 * i
            P.append(([lo + hi[::-1]], mix(mix(PAPER[1], PAPER[2], tone), INK, dim)))
            P.append(([lo + md[::-1]], mix(mix(PAPER[0], PAPER[1], tone), INK, dim)))
    top = lambda L: [at(u, 1, v) for u, v in L]
    lean = [at(-1, 1, -1), at(1, 1, -1), at(1, 1, 1), at(-1, 1, 1)]
    P.append(([lean], PAPER[2]))
    P.append(([top([(-1, -1), (0.25, -1), (-0.25, 1), (-1, 1)])], PAPER[3]))
    for R, c in bill(who):
        P.append(([top(q) for q in R], c))

    def tie(u0, u1, c, over=0.02):
        for s in (-1, 1):
            if front(0, s):
                P.append(([[at(u0, 1, s * 1.012), at(u1, 1, s * 1.012), at(u1, -1, s * 1.012), at(u0, -1, s * 1.012)]], mix(c, INK, 0.16)))
        P.append(([[at(u0, 1 + over, -1.012), at(u1, 1 + over, -1.012), at(u1, 1 + over, 1.012), at(u0, 1 + over, 1.012)]], c))
    if own % 3:                                                               # rubber bands
        for u in (-0.47 + 0.05 * (own % 5) / 5, 0.40 + 0.05 * (own % 7) / 7):
            tie(u, u + 0.050, "#B9794E")
            tie(u + 0.007, u + 0.036, "#E3AC80")
    else:                                                                     # or the paper of the bank
        for a, b, c in ((-0.245, 0.245, "#EFE6CC"), (-0.245, -0.205, "#C98A1E"), (0.205, 0.245, "#C98A1E")):
            tie(a, b, c)
        P.append(([[at(u / 0.95 * 0.42, 1.03, v / 0.405 * 0.42) for u, v in q] for q in [[(0.36 * a, 0.36 * b) for a, b in q] for q in _sign("dollar")[1]]], "#8E5A0C"))


def cash(P, x, y, r, t, own, C, turns, finish=None):
    """One bundle of notes, or a small pile of them."""
    a, _b, c = _sway(own, t, turns, 0.5)
    go = _turned(a + (0.45 if own % 2 else -0.45), -0.68 + 0.12 * math.sin(TAU * turns * t + own), 0.7 * c)
    g = random.Random(own ^ 77)
    n, who = (1, 2, 3, 3)[own % 4], HEADS[own // 4 % len(HEADS)]
    if n == 1:
        return _bundle(P, x, y, r, go, own, C, 0.24, (0.98, 0.24, 0.417), who=who)
    k = 0.88 if n == 2 else 0.84
    for i in range(n):
        _bundle(P, x, y, r, go, own + 5 * i, C, (0.17 if n == 2 else 0.17) * n - 0.34 * i, (k, 0.17, k / 2.35), g.uniform(-0.06, 0.06), g.uniform(-0.05, 0.05), g.uniform(-0.20, 0.20) if i else 0.0, who)


def tape(P, x, y, r, t, own, C, turns, finish=None):
    way = _sway(own, t, turns, 0.55)
    shell = ["#15161C", "#2B2D36", "#454955"] if own % 3 else ["#C9CED8", "#E6EAF0", "#FFFFFF"]
    label, spin = ("#F4EEDC", "#D8CDB0"), TAU * 3 * turns * t
    art = [([_rect(1.0, 0.63, 0.07)], shell[1]), ([_rect(0.97, 0.60, 0.06)], shell[1]), ([_rect(1.0, 0.63, 0.07), _rect(0.965, 0.595, 0.055)[::-1]], shell[2]), ([_rect(0.87, 0.40, 0.05, 0, -0.12)], label[0])]
    for i, c in enumerate((C[2], C[3], C[4])):
        art.append(([_rect(0.87, 0.045, 0, 0, 0.02 + 0.09 * i)], c))
    art += [([_rect(0.72, 0.012, 0, 0, -0.40 + 0.09 * i)], label[1]) for i in range(2)]
    art += [([_rect(0.60, 0.165, 0.16, 0, -0.06)], shell[0]), ([_rect(0.25, 0.10, 0.02, 0, -0.06)], "#3A2C22")]
    k = 0.5 + 0.4 * math.sin(TAU * turns * t)
    art += [([_round(0.10 + 0.05 * k, 20, -0.25, -0.06)], "#5A4434"), ([_round(0.15 - 0.05 * k, 20, 0.25, -0.06)], "#5A4434")]
    for s in (-1, 1):
        art.append(([_round(0.125, 24, s * 0.38, -0.06)], "#F2F2F0"))
        art.append(([_round(0.085, 20, s * 0.38, -0.06)], shell[0]))
        art.append(([[(s * 0.38 + q * math.cos(a) - w * math.sin(a), -0.06 + q * math.sin(a) + w * math.cos(a)) for q, w in ((0.055, -0.016), (0.105, -0.016), (0.105, 0.016), (0.055, 0.016))] for a in (spin + TAU * i / 6 for i in range(6))], "#F2F2F0"))
    art += [([[(-0.56, 0.63), (-0.50, 0.38), (0.50, 0.38), (0.56, 0.63)]], shell[2]), ([_round(0.035, 12, q, 0.52) for q in (-0.34, -0.14, 0.14, 0.34)], shell[0])]
    art += [([_round(0.035, 12, sx * 0.92, sy * 0.55) for sx in (-1, 1) for sy in (-1, 1)], shell[0])]
    _plate(P, x, y, r, way, [_rect(1.0, 0.63, 0.07)], art, 0.085, shell)


def record(P, x, y, r, t, own, C, turns, finish=None):
    way = _sway(own, t, turns, 0.60, 0.30)
    spin = TAU * 2 * turns * t + own
    art = [([_round(0.97, 60)], "#101116")]
    art += [([_round(q, 60), _round(q - 0.012, 60)[::-1]], "#2A2C36") for q in (0.90, 0.82, 0.74, 0.66, 0.58, 0.50)]
    for a in (-2.2, -2.2 + math.pi):                                          # two fans of light, which stay while it turns
        for w, c in ((0.42, "#23252E"), (0.26, "#4A4E5C"), (0.10, "#A8AEBE")):
            art.append(([[(q * math.cos(a + e), q * math.sin(a + e)) for q, e in ((0.42, -w * 0.6), (0.94, -w), (0.94, -w / 3), (0.94, w / 3), (0.94, w), (0.42, w * 0.6))]], c))
    art += [([_round(q, 60), _round(q - 0.007, 60)[::-1]], "#101116") for q in (0.86, 0.78, 0.70, 0.62, 0.54)]
    art += [([_round(0.36, 40)], C[2]), ([_round(0.36, 40), _round(0.325, 40)[::-1]], C[4]), ([[(0.0, 0.0)] + [(0.325 * math.cos(spin + e * 0.11), 0.325 * math.sin(spin + e * 0.11)) for e in range(15)]], C[3])]
    art += [([[(q * math.cos(spin + 3.6 + w), q * math.sin(spin + 3.6 + w)) for q, w in ((0.12, -0.5), (0.28, -0.4), (0.28, 0.4), (0.12, 0.5))]], C[0]), ([_round(0.045, 16)], "#F2F2F0")]
    _plate(P, x, y, r, way, [_round(0.97, 60)], art, 0.022, ["#050508", "#23252E"], 0.03)


def cd(P, x, y, r, t, own, C, turns, finish=None):
    way = _sway(own, t, turns, 0.60, 0.30)
    lie = 1.8 * way[0] + 1.2 * way[1] + own % 6
    body = [_round(0.97, 60), _round(0.13, 24)[::-1]]
    art = [(body, "#C6CED8")]
    n = 60
    for i in range(n):
        a = TAU * i / n
        v = math.cos(2 * (a - lie))                                           # rainbows in two fans
        if v > -0.2:
            q = (v + 0.2) / 1.2
            hue = ["#C6CED8", "#8A7CF0", "#4CB4F8", "#5CE8A8", "#F4F07A", "#FF9A6A", "#FF7AC0", "#FFFFFF"]
            e = ((a - lie + math.pi / 2) % math.pi) / math.pi * 6.999
            c = mix(mix(hue[int(e)], hue[int(e) + 1] if int(e) < 7 else hue[7], e - int(e)), "#FFFFFF", 0.25)
            art.append(([[(g * math.cos(a + w), g * math.sin(a + w)) for g, w in ((0.38, -0.004), (0.93, -0.004), (0.93, TAU / n + 0.004), (0.38, TAU / n + 0.004))]], mix("#C6CED8", c, min(1.0, 1.4 * q))))
    art += [([_round(0.97, 60), _round(0.935, 60)[::-1]], "#F4F7FA"), ([_round(0.38, 40), _round(0.13, 24)[::-1]], "#E4E9EF"), ([_round(0.27, 40), _round(0.245, 40)[::-1]], "#98A2B0"), ([_round(0.38, 40), _round(0.365, 40)[::-1]], "#98A2B0")]
    _plate(P, x, y, r, way, body, art, 0.02, ["#5A6472", "#C6CED8"], 0.03)


def _driver(art, cx, cy, q, push, ramp, frame=True):
    """A loudspeaker chassis, q from its middle to its edge: a cast plate with screws and in it a real one, traced (traced.py)."""
    if frame:
        ring = lambda k: [(cx + q * k * math.cos(w), cy + q * k * math.sin(w)) for w in [TAU * i / 48 for i in range(48)]]
        for k, c in ((1.0, ramp[0]), (0.985, ramp[4]), (0.955, ramp[3])):
            art.append(([ring(k)], c))
        art.extend(([[(cx + q * k * math.cos(w), cy + q * k * math.sin(w)) for w, k in [(a0 + b0 * i / 14, 0.982) for i in range(15)] + [(a0 + b0 - b0 * i / 14, 0.89) for i in range(15)]] for a0, b0 in ((A0, B0),)], c0) for A0, B0, c0 in ((-0.1, 1.9, ramp[2]), (0.35, 1.0, ramp[1]), (-2.9, 1.6, ramp[4]), (-2.65, 1.05, ramp[5]), (-2.4, 0.5, ramp[6])))
        for i in range(8):
            u, v = cx + 0.915 * q * math.cos(TAU * (i + 0.5) / 8), cy + 0.915 * q * math.sin(TAU * (i + 0.5) / 8)
            art += [([_round(0.042 * q, 12, u, v)], ramp[1]), ([_round(0.030 * q, 12, u, v)], "#20232B"), ([_rect(0.020 * q, 0.005 * q, 0, u, v)], ramp[5])]
        k = 0.86 * q
    else:
        k = q
    rim, cone = traced.woofer()
    art.append(([_round(k, 48, cx, cy)], "#0A0B0E"))
    ink = lambda v: mix(mix("#0B0C10", "#6E7480", min(1.0, v * 1.55)), "#F2F5F8", max(0.0, v - 0.55) / 0.45)
    for lv, R in rim:
        art.append(([[(cx + k * a, cy + k * b) for a, b in p] for p in R], ink(0.62 * lv)))
    art.append(([_round(0.795 * k, 48, cx, cy)], "#08090C"))
    for lv, R in cone:
        e = 1 + (push - 1) * (0.5 + 0.5 * lv)
        art.append(([[(cx + k * e * a, cy + k * e * b) for a, b in p] for p in R], ink(lv)))


def speaker(P, x, y, r, t, own, C, turns, finish=None):
    a, b, c = _sway(own, t, turns, 0.45)
    way = (a, b, 0.6 * c)
    w = 0.66
    push = 1 + 0.035 * max(0.0, math.sin(TAU * 8 * turns * t + own)) ** 2
    ramp = GOLD if own % 2 else STEEL
    wood = own % 5 == 0
    base = ("#4A2412", "#6B371B", "#8A4D28") if wood else ("#101116", "#191B21", "#2B2E37")
    art = [([_rect(w, 1.0, 0.03)], base[2]), ([_rect(w - 0.012, 0.988, 0.025)], base[1])]
    if wood:
        g = random.Random(own)
        for i in range(16):
            u, k = -w + 0.04 + (2 * w - 0.08) * i / 15, g.uniform(0, 6)
            q = [(u + 0.012 * math.sin(k + 0.5 * j), -0.985 + 1.97 * j / 12) for j in range(13)]
            art.append(([q + [(a0 + g.uniform(0.004, 0.016), b0) for a0, b0 in q[::-1]]], base[0]))
    else:
        art.append(([[(-w + 0.012, -0.988), (0.30, -0.988), (-0.36, 0.988), (-w + 0.012, 0.988)]], "#1F2129"))
    if own % 3 == 0:                                                          # two big ones
        _driver(art, 0, -0.47, 0.455, push, ramp)
        _driver(art, 0, 0.47, 0.455, push, ramp)
    else:
        _driver(art, 0, 0.32, 0.585, push, ramp)
        q = 0.225
        art += [([_rect(0.52, 0.285, 0.05, 0, -0.625)], "#07080B"), ([_rect(0.505, 0.27, 0.045, 0, -0.625)], ramp[3]), ([_rect(0.485, 0.25, 0.035, 0, -0.625)], "#14161B")]
        _driver(art, -0.215, -0.625, q, 1 + (push - 1) * 0.5, ramp, False)
        art += [([_round(0.125, 30, 0.255, -0.665)], ramp[2]), ([_round(0.113, 30, 0.255, -0.665)], "#0B0C10"), ([_round(0.072, 24, 0.255, -0.665)], ramp[1]), ([_round(0.062, 24, 0.250, -0.671)], ramp[3]), ([_round(0.034, 18, 0.240, -0.683)], ramp[5]), ([_round(0.013, 10, 0.234, -0.690)], ramp[6])]
        art += [([_rect(0.10, 0.030, 0.008, 0.255, -0.47)], ramp[4]), ([_rect(0.075, 0.006, 0, 0.255, -0.47)], ramp[1])]
    art.append(([_round(0.020, 10, sx * (w - 0.055), sy * 0.945) for sx in (-1, 1) for sy in (-1, 1)], ramp[2]))
    _plate(P, x, y, r, way, [_rect(w, 1.0, 0.03)], art, 0.26, ["#2A140A", "#5A2E17"] if wood else ["#050608", "#121318"])


def mic(P, x, y, r, t, own, C, turns, finish=None):
    a, b, c = _sway(own, t, turns, 0.4)
    ramp, body = (GOLD, C) if own % 2 else (STEEL, ["#07080C", "#15161C", "#2C2F39", "#4A4E5C", "#8A90A0", "#FFFFFF"])
    roll = c * 0.8 + (0.6 if own % 4 < 2 else -0.6)
    R = lambda q: [(u * math.cos(roll) - v * math.sin(roll), u * math.sin(roll) + v * math.cos(roll)) for u, v in q]
    cone = lambda k0, k1: [(-0.20 + 0.40 * k0, -0.14), (-0.20 + 0.40 * k1, -0.14), (-0.115 + 0.23 * k1, 0.96), (-0.115 + 0.23 * k0, 0.96)]
    grow = lambda q, d: _grown([q], d)[0]
    head, hand = _round(0.36, 40, 0, -0.54), cone(0, 1)
    neck = _rect(0.235, 0.075, 0.03, 0, -0.19)
    P.append(([[(x + r * u, y + r * v) for u, v in R(q)] for q in ()] or [[(x + r * u, y + r * v) for u, v in R(grow(head, 0.012 if SOFT.get() else 0.045))]], INK))
    for q in (hand, neck):
        P.append(([[(x + r * u, y + r * v) for u, v in R(grow(q, 0.012 if SOFT.get() else 0.045))]], INK))
    put = lambda q, col: P.append(([[(x + r * u, y + r * v) for u, v in R(q)]], col))
    for i in range(10):
        v = [1, 2, 3, 4, 3, 2, 2, 1, 1, 0][i]
        put(cone(i / 10, min(1.0, (i + 1.15) / 10)), body[v])
    for i in range(9):
        q = 1 - 0.085 * i
        put(_round(0.36 * q, 40, -0.075 * (1 - q), -0.54 - 0.11 * (1 - q)), mix(ramp[1], ramp[4], i / 8))
    lie = 0.12 * math.sin(TAU * turns * t + own)                              # the wire round it
    for k in range(-4, 5):
        for s in (-1, 1):
            L = []
            for j in range(17):
                u = -0.98 + 1.96 * j / 16
                v = max(-1.0, min(1.0, 0.24 * k + lie * s * 0.5))
                w = math.sqrt(max(0.0, 1 - u * u)) * v
                e = math.pi / 4 * s
                L.append((0.35 * (u * math.cos(e) - w * math.sin(e)), -0.54 + 0.35 * (u * math.sin(e) + w * math.cos(e))))
            put([(p, q - 0.007) for p, q in L] + [(p, q + 0.007) for p, q in L[::-1]], ramp[0])
    for i in range(8):
        put(_rect(0.235 / 8 * 1.1, 0.075, 0, -0.235 + 0.47 * (i + 0.5) / 8, -0.19), ramp[[2, 3, 5, 6, 4, 3, 2, 1][i]])
    put(_rect(0.045, 0.07, 0.03, -0.01, 0.12), ramp[2])
    put(_rect(0.030, 0.04, 0.02, -0.01, 0.10), ramp[5])
    X = R([(-0.12, -0.70)])[0]
    _flare(P, x + r * X[0], y + r * X[1], 0.22 * r)


def wheel(P, x, y, r, t, own, C, turns, finish=None):
    way = _sway(own, t, turns, 0.60)
    ramp = GOLD if own % 4 == 0 else STEEL
    n, spin = 5 + own % 3, TAU * 2 * turns * t * (1 if own % 2 else -1)
    art = [([_round(0.97, 60)], "#121318"), ([_round(0.93, 60), _round(0.90, 60)[::-1]], "#2C2F39"), ([_round(0.80, 60)], ramp[1]), ([_round(0.78, 60)], ramp[5]), ([_round(0.735, 60)], ramp[2]), ([_round(0.70, 60)], "#0B0C10"), ([_round(0.48, 40), _round(0.40, 40)[::-1]], "#3A3F4A"),
           ([_round(0.70, 60), _round(0.675, 60)[::-1]], ramp[4])]
    for i in range(n):
        a = spin + TAU * i / n
        pt = lambda q, w: (q * math.cos(a) - w * math.sin(a), q * math.sin(a) + w * math.cos(a))
        v = 0.5 + 0.5 * math.sin(2 * a + 1.0)
        art.append(([[pt(0.12, -0.13), pt(0.40, -0.075), pt(0.71, -0.17), pt(0.71, 0.17), pt(0.40, 0.075), pt(0.12, 0.13)]], ramp[1]))
        art.append(([[pt(0.12, -0.10), pt(0.40, -0.055), pt(0.70, -0.14), pt(0.70, 0.0), pt(0.12, 0.0)]], mix(ramp[3], ramp[6], v)))
        art.append(([[pt(0.12, 0.10), pt(0.40, 0.055), pt(0.70, 0.14), pt(0.70, 0.0), pt(0.12, 0.0)]], mix(ramp[4], ramp[2], v)))
    art += [([_round(0.21, 30)], ramp[1]), ([_round(0.185, 30)], ramp[4]), ([_round(0.125, 30)], C[1]), ([_round(0.11, 24)], C[3]), ([_round(0.05, 16, -0.03, -0.03)], C[5])]
    _plate(P, x, y, r, way, [_round(0.97, 60)], art, 0.20, ["#050508", "#1A1B22"])


def eight(P, x, y, r, t, own, C, turns, finish=None):
    a, b, roll = _sway(own, t, turns, 0.55, 0.35)
    P.append(([_round(r * (1.008 if SOFT.get() else 1.03), 64, x, y)], "#000000"))
    for i in range(12):
        f = i / 11
        P.append(([_round(r * (1 - 0.72 * f), 50, x - 0.24 * r * f, y - 0.30 * r * f)], mix("#050508", "#4A4E5E", f ** 1.8)))
    P.append(([_round(r * 0.97, 50, x, y), _round(r * 0.955, 50, x - 0.02 * r, y - 0.02 * r)[::-1]], "#2A2C38"))
    go = _turned(a, b, roll)

    def cap(q, u=0.0, v=0.0, n=30, sy=1.0):                                   # a round on the ball, about the place it turns to us
        L = []
        for i in range(n):
            e = TAU * i / n
            p, s = u + q * math.cos(e), v + q * sy * math.sin(e)
            X, Y, _z = go(p, s, math.sqrt(max(0.0, 1 - p * p - s * s)))
            L.append((x + r * X, y + r * Y))
        return L
    P.append(([cap(0.46)], "#F6F4EC"))
    P.append(([cap(0.165, 0, -0.135), cap(0.070, 0, -0.135)[::-1]], "#0A0A0E"))
    P.append(([cap(0.200, 0, 0.140), cap(0.095, 0, 0.140)[::-1]], "#0A0A0E"))
    P.append(([_round(0.15 * r, 24, x - 0.46 * r, y - 0.62 * r, 0.075 * r)], "#FFFFFF"))
    P.append(([_round(0.05 * r, 14, x + 0.48 * r, y + 0.52 * r)], "#8A90A8"))


def _suit(k):
    if k in (0, 1):                                                           # heart, diamond
        if k == 1:
            return [[(0, -1), (0.72, 0), (0, 1), (-0.72, 0)]]
        L = []
        for i in range(40):
            a = TAU * i / 40
            L.append((16 * math.sin(a) ** 3 / 17, -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17))
        return [L]
    foot = [(0, 0.10), (0.10, 0.60), (0.36, 0.98), (-0.36, 0.98), (-0.10, 0.60)]
    if k == 2:                                                                # spade
        return [[(u, -v * 0.86 - 0.12) for u, v in _suit(0)[0]], foot]
    return [_round(0.42, 24, 0, -0.52), _round(0.42, 24, -0.50, 0.16), _round(0.42, 24, 0.50, 0.16), foot]


def card(P, x, y, r, t, own, C, turns, finish=None):
    way = _sway(own, t, turns, 0.62)
    k = own % 4
    c = "#D8142C" if k < 2 else "#101116"
    S = _suit(k)
    put = lambda s, cx, cy, up=1: [([[(cx + s * u * up, cy + s * v * up) for u, v in q]], c) for q in S]
    w, h = 0.68, 0.97
    A = [[(-0.5, 1), (-0.13, -1), (0.13, -1), (0.5, 1), (0.24, 1), (0.13, 0.42), (-0.13, 0.42), (-0.24, 1)], [(0, -0.50), (-0.09, 0.14), (0.09, 0.14)]]
    art = [([_rect(w, h, 0.09)], "#FBFAF5"), ([_rect(w, h, 0.09), _rect(w - 0.022, h - 0.022, 0.08)[::-1]], "#D6D2C6"), *put(0.34, 0, 0)]
    for s in (-1, 1):
        art.append(([[(s * (-w + 0.15 + 0.10 * u), s * (-h + 0.19 + 0.10 * v)) for u, v in q] for q in A], c))
        art += put(0.080, s * (-w + 0.15), s * (-h + 0.42), s)
    if own % 9 == 0:                                                          # one of them in gold
        art = [(q, {"#FBFAF5": GOLD[4], "#D6D2C6": GOLD[2]}.get(e, GOLD[0])) for q, e in art]
    _plate(P, x, y, r, way, [_rect(w, h, 0.09)], art, 0.014, ["#8A867C", "#D6D2C6"], 0.035)


def lock(P, x, y, r, t, own, C, turns, finish=None):
    ramp = STEEL if finish == "chrome" or finish == "stones" and own % 2 else GOLD
    way = _sway(own, t, turns, 0.55)
    bow = lambda q: [(q * math.cos(a), -0.30 + 1.05 * q * math.sin(a)) for a in (math.pi + math.pi * i / 24 for i in range(25))]
    arch = lambda a, b: bow(a) + [(a, 0.0), (b, 0.0)] + bow(b)[::-1] + [(-b, 0.0), (-a, 0.0)]
    _plate(P, x, y, r, way, [arch(0.56, 0.36)], [([arch(0.55 - 0.02 * i, 0.55 - 0.02 * i - 0.024)], STEEL[c]) for i, c in enumerate((1, 2, 4, 6, 5, 4, 3, 2, 1))], 0.10, STEEL)
    lie = 2.4 * math.sin(way[0]) + own % 5
    art = [([_rect(0.80, 0.52, 0.10, 0, 0.45)], ramp[3])]
    for i in range(14):
        a = -0.78 + 1.56 * i / 14
        art.append(([_rect(1.56 / 28 + 0.004, 0.50 if 0 < i < 13 else 0.44, 0, a + 1.56 / 28, 0.45)], _tone(ramp[1:6], 0.55 + 0.42 * math.sin(3.1 * a + lie) + 0.12 * math.sin(8 * a - lie))))
    art += [([_rect(0.80, 0.52, 0.10, 0, 0.45), _rect(0.765, 0.485, 0.08, 0, 0.45)[::-1]], ramp[5]), ([_round(0.155, 24, 0, 0.36)], ramp[1]), ([_round(0.125, 24, 0, 0.36), [(-0.045, 0.40), (0.045, 0.40), (0.085, 0.70), (-0.085, 0.70)]], INK)]
    if finish == "stones":
        L = [(-0.68 + 1.36 * i / 13, y0) for i in range(14) for y0 in (0.03, 0.87)] + [(s * 0.68, 0.03 + 0.84 * j / 8) for j in range(1, 8) for s in (-1, 1)]
        for s, d in ((1.0, 0), (0.76, 1), (0.40, 2)):
            by = {}
            for i, (a, b) in enumerate(L):
                k = max(0, min(5, int(6 * (0.45 + 0.34 * math.sin(4 * lie + i * 2.1))) + d - 1))
                by.setdefault(C[k], []).append(_round(0.047 * s, 9, a - 0.008 * d, b - 0.008 * d))
            art += [(q, c) for c, q in by.items()]
    _plate(P, x, y, r, way, [_rect(0.80, 0.52, 0.10, 0, 0.45)], art, 0.20, ramp)


def _tone(ramp, v):
    v = max(0.0, min(0.999, v)) * (len(ramp) - 1)
    return mix(ramp[int(v)], ramp[int(v) + 1], round((v - int(v)) * 5) / 5)


def boombox(P, x, y, r, t, own, C, turns, finish=None):
    a, b, c = _sway(own, t, turns, 0.45)
    way = (a, b, 0.7 * c)
    ramp = GOLD if own % 3 == 0 else STEEL
    push = 1 + 0.06 * max(0.0, math.sin(TAU * 8 * turns * t + own)) ** 2
    grip = [(-0.66, -0.40), (-0.66, -0.66), (-0.58, -0.74), (0.58, -0.74), (0.66, -0.66), (0.66, -0.40), (0.56, -0.40), (0.56, -0.60), (0.52, -0.64), (-0.52, -0.64), (-0.56, -0.60), (-0.56, -0.40)]
    _plate(P, x, y, r, way, [grip], [([grip], ramp[3])], 0.05, ramp)
    art = [([_rect(1.0, 0.50, 0.06, 0, 0.06)], ramp[2]), ([_rect(0.965, 0.465, 0.05, 0, 0.06)], "#1B1D25"), ([_rect(0.965, 0.10, 0.03, 0, -0.30)], ramp[3]), ([_rect(0.40, 0.045, 0.01, -0.46, -0.30)], "#0B0C10"), ([_rect(0.37, 0.016, 0, -0.46, -0.30)], C[4]), ([_rect(0.012, 0.045, 0, -0.62 + 0.24 * (own % 5) / 5, -0.30)], "#FF3B30")]
    art += [([_rect(0.036, 0.040, 0.008, 0.10 + 0.105 * i, -0.30) for i in range(5)], ramp[1]), ([_rect(0.028, 0.026, 0.006, 0.10 + 0.105 * i, -0.308) for i in range(5)], ramp[5]), ([_round(0.055, 20, 0.78, -0.30)], ramp[1]), ([_round(0.043, 20, 0.775, -0.305)], ramp[5])]
    for s in (-1, 1):
        _driver(art, s * 0.61, 0.17, 0.345, 1 + (push - 1) * 0.6, ramp)
    spin = TAU * 3 * turns * t
    art += [([_rect(0.235, 0.20, 0.03, 0, 0.12)], ramp[3]), ([_rect(0.205, 0.17, 0.02, 0, 0.12)], "#0B0C10"), ([_rect(0.185, 0.115, 0.015, 0, 0.12)], C[3]), ([_rect(0.13, 0.045, 0.04, 0, 0.12)], "#F4EEDC")]
    for s in (-1, 1):
        art += [([_round(0.033, 14, s * 0.085, 0.12)], "#15161C"), ([[(s * 0.085 + 0.033 * k * math.cos(spin + TAU * i / 12), 0.12 + 0.033 * k * math.sin(spin + TAU * i / 12)) for i, k in enumerate((1, 0.5) * 6)]], "#F4EEDC")]
    for i in range(7):                                                        # the bars that dance to it
        h = 0.02 + 0.06 * abs(math.sin(TAU * 4 * turns * t + i * 1.7 + own))
        art.append(([[(-0.19 + 0.055 * i, 0.46), (-0.15 + 0.055 * i, 0.46), (-0.15 + 0.055 * i, 0.46 - h), (-0.19 + 0.055 * i, 0.46 - h)]], ["#38E07A", "#38E07A", "#9CF03C", "#FFD23C", "#FFD23C", "#FF8A1E", "#FF3B30"][i]))
    _plate(P, x, y, r, way, [_rect(1.0, 0.50, 0.06, 0, 0.06)], art, 0.17, ["#0B0C10", ramp[1]])


def pager(P, x, y, r, t, own, C, turns, finish=None):
    way = _sway(own, t, turns, 0.55)
    body = C if own % 3 == 0 else ["#07080C", "#15161C", "#2C2F39", "#4A4E5C", "#8A90A0", "#FFFFFF"]
    lit = math.sin(TAU * 3 * turns * t + own) > -0.4
    art = [([_rect(0.92, 0.60, 0.16)], body[2]), ([_rect(0.92, 0.60, 0.16), _rect(0.87, 0.55, 0.13)[::-1]], body[3]), ([_rect(0.74, 0.25, 0.05, 0, -0.17)], "#08090C"), ([_rect(0.69, 0.20, 0.03, 0, -0.17)], "#B6E86A" if lit else "#6E8C48")]
    seg = {"0": "abcdef", "1": "bc", "4": "bcfg", "7": "abc", "9": "abcdfg", "3": "abcdg"}
    for i, n in enumerate(("901", "404", "143", "770", "411", "007")[own % 6]):    # numbers of the old days
        cx, w, h, e = -0.32 + 0.32 * i, 0.085, 0.135, 0.017
        bar = dict(a=(0, -h, w, e), d=(0, h, w, e), g=(0, 0, w, e), f=(-w, -h / 2, e, h / 2), e=(-w, h / 2, e, h / 2), b=(w, -h / 2, e, h / 2), c=(w, h / 2, e, h / 2))
        art.append(([_rect(q[2], q[3], 0, cx + q[0], -0.17 + q[1]) for q in (bar[k] for k in seg[n])], "#20300E" if lit else "#46592E"))
    for i, w in enumerate((0.13, 0.13, 0.24)):
        cx = (-0.52, -0.16, 0.42)[i]
        art += [([_rect(w, 0.085, 0.05, cx, 0.32)], body[0]), ([_rect(w - 0.015, 0.068, 0.045, cx - 0.004, 0.313)], C[3] if i == 2 else body[4])]
    _plate(P, x, y, r, way, [_rect(0.92, 0.60, 0.16)], art, 0.16, body)


def tag(P, x, y, r, t, own, C, turns, finish="gold"):
    ramp = STEEL if finish == "chrome" or own % 2 else GOLD
    way = _sway(own, t, turns, 0.62)
    hole = _round(0.085, 20, 0, -0.76)
    body, lie = [_rect(0.62, 0.97, 0.36), hole[::-1]], 2.4 * math.sin(way[0]) + own % 5
    art = [(body, ramp[4]), ([_rect(0.54, 0.89, 0.30), hole[::-1]], ramp[1])]
    F = _int([_rect(0.52, 0.87, 0.29), hole[::-1]])
    for i in range(12):
        a = -1.3 + 2.6 * i / 12
        o = pc.Pyclipper()
        o.AddPaths(F, pc.PT_SUBJECT, True)
        o.AddPaths(_int([[(a - 0.4, -1), (a - 0.4 + 0.222, -1), (a + 0.4 + 0.222, 1), (a + 0.4, 1)]]), pc.PT_CLIP, True)
        Q = o.Execute(pc.CT_INTERSECTION, pc.PFT_EVENODD, pc.PFT_NONZERO)
        if Q:
            art.append((_real(Q), _tone(ramp[2:6], 0.45 + 0.40 * math.sin(3 * a + lie) + 0.15 * math.sin(8 * a - lie))))
    kind = ("star", "skull", "dollar", "crown", "biohazard")[own % 5]
    for d, c in ((0.018, ramp[0]), (0.0, ramp[1])):
        art.append(([[(0.40 * a + d, 0.08 + 0.40 * b + d) for a, b in q] for q in _sign(kind)[1]], c))
    if finish == "stones":
        E = _rect(0.575, 0.925, 0.33)
        D = [0.0]
        for p, q in zip(E, E[1:] + E[:1]):
            D.append(D[-1] + math.dist(p, q))
        L = []
        for i in range(34):
            s = D[-1] * i / 34
            j = max(k for k in range(len(E)) if D[k] <= s)
            p, q = E[j], E[(j + 1) % len(E)]
            f = (s - D[j]) / max(1e-9, D[j + 1] - D[j])
            L.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
        for s, d in ((1.0, 0), (0.76, 1), (0.40, 2)):
            by = {}
            for i, (a, b) in enumerate(L):
                k = max(0, min(5, int(6 * (0.45 + 0.34 * math.sin(4 * lie + i * 2.1))) + d - 1))
                by.setdefault(C[k], []).append(_round(0.062 * s, 9, a - 0.01 * d, b - 0.01 * d))
            art += [(q, c) for c, q in by.items()]
    _plate(P, x, y, r, way, body, art, 0.05, ramp)


def cup(P, x, y, r, t, own, C, turns, finish=None):
    """Foam cups, one in the other, full of syrup."""
    from . import drank
    a, b, c = _sway(own, t, turns, 0.30)
    way = 0.0 if t is None else TAU * turns * t + own
    ramp = drank.RAMP["purple" if own % 4 else "pink"]
    roll = 0.16 * (1 if own % 2 else -1) + 0.10 * math.sin(way) + 0.5 * c
    h = 1.72 * r
    drank.full(P, x + 0.5 * h * math.sin(roll) * 0.8, y - 0.44 * h * math.cos(roll), h, roll, 0.50 + 0.10 * math.sin(way + 1), own, ramp, own % 5 > 0, 0.16 * math.sin(way + 0.8) - 0.6 * roll, r > 60)


MAKE = {"cup": cup, "lock": lock, "boombox": boombox, "pager": pager, "tag": tag, "diamond": diamond, "ring": ring, "coin": coin, "bar": bar, "cash": cash, "tape": tape, "record": record, "cd": cd, "speaker": speaker, "mic": mic, "wheel": wheel, "eight": eight, "card": card, **{"s_" + k: sign(k) for k in SIGNS}}

from . import riches      # noqa: E402  (it draws with what is above)
MAKE.update(riches.MAKE)


def _iced(*a, **k):
    from .icedbill import iced
    iced(*a, **k)


MAKE["iced"] = _iced
MAKE["koban"] = japanart.koban
KINDS.update(riches.KINDS)
from . import airskull as _skulls  # noqa: E402  (airbrushed skulls that turn)
KINDS.update(_skulls.KINDS)
MAKE.update(_skulls.MAKE)
