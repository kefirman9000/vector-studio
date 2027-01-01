"""Neon rainbow of the 1990s: bright little animals with shiny eyes, airbrushed from hot pink to lime, under rainbow skies; prints of rainbow leopard and zebra; sheets of stickers; words. All drawn here: the animals of holoanimals.py and the things of holoart.py."""
import math
import random

import numpy as np
import pyclipper as pc

from .core import Doc, Path, Shape, mix
from .metalfin import bounds, off
from .overprint import SC, _to_path

TAU, F = math.tau, np.float32
INK = "#1A0636"
RUN = {"rainbow": ["#FFF21F", "#FFA41A", "#FF2E8E", "#DB1ADB", "#7A2CF2", "#1F74FF", "#12DCFF", "#3CF57E"], "sunset": ["#FFF21F", "#FFB01A", "#FF5A3C", "#FF1F8E", "#C41AE0", "#6A22E8"], "ocean": ["#5CFFC4", "#12E4FF", "#1F8CFF", "#5A3CF5", "#B42CF0", "#FF3CC0"],
       "jungle": ["#F6FF1F", "#86F522", "#12E090", "#10C8F0", "#2A6CFF", "#8A2CF2"], "candy": ["#FFC41F", "#FF5AA8", "#FF1FC0", "#A82CFA", "#4A5CFF", "#1FD0FF"], "berry": ["#FF8AE0", "#FF2EB0", "#C01AE8", "#6A2CF5", "#2A6CFF", "#20E0F0"]}
RUNS = {"auto": "Random", "rainbow": "All of the rainbow", "sunset": "Yellow to purple", "ocean": "Sea green to pink", "jungle": "Lime to violet", "candy": "Orange to blue", "berry": "Pink to aqua"}
SKIES = {"auto": "Random", "rainbow": "Rainbow clouds of color", "galaxy": "Galaxy", "arch": "Rainbow and clouds", "rays": "Rays", "leopard": "Rainbow leopard", "zebra": "Rainbow zebra", "checks": "Rainbow checks", "hearts": "Hearts in hearts", "white": "White"}
PRINTS = {"auto": "Random", "leopard": "Leopard", "zebra": "Zebra", "tiger": "Tiger", "cow": "Cow", "giraffe": "Giraffe", "hearts": "Hearts", "stars": "Stars", "checks": "Checks"}
PAT = {"auto": "Random", "plain": "Plain", "leopard": "Leopard spots", "zebra": "Zebra stripes", "stars": "Stars", "hearts": "Hearts"}
FACES = ["kitten", "tiger", "leopard", "lion", "puppy", "panda", "koala", "rabbit", "fox", "unicorn", "piglet", "frog", "monkey", "penguin", "owl"]
BODIES = ["dolphin", "whale", "koi", "turtle", "octopus", "seahorse", "jelly", "flamingo", "parrot", "duck", "swan", "dino", "bee", "ladybug", "snail", "starfish"]
SAY = [q.strip() for q in "RAINBOW, DREAM BIG, BE WILD, RADICAL, TOTALLY RAD, GROOVY, STAY WILD, GOOD VIBES, BESTIES, WILD CHILD, SPARKLE, SHINE ON, SO FLY, COOL CATS, MAGIC, PURRFECT, NEON, FUNKY, PARTY ANIMAL, AS IF, FREE SPIRIT, STARLIGHT, WHATEVER, SUNSHINE, YOU ROCK, WILD THING, BFF, DAYDREAM, TOO COOL, ROLLER GIRL".split(",")]


def _ring(C, n, closed=False):
    """n colours that run evenly through C."""
    from .core import mix as mx
    k = len(C) if closed else len(C) - 1
    out = []
    for i in range(n):
        x = i / n * k if closed else i / (n - 1) * k
        j = min(int(x), k - 1)
        out.append(mx(C[j], C[(j + 1) % len(C)], x - j))
    return out


def _there(C):
    return [*C, *C[-2:0:-1]]                                                  # forth and back: it has no seam


_AT = [(0.0, "#2A0560", 0.70), (0.30, "#4A108A", 0.34), (0.46, "#5A18A0", 0.0), (0.62, "#FFFFFF", 0.06), (0.80, "#FFFFFF", 0.36), (0.97, "#FFFFFF", 1.0)]


def _shades(C, nh, nl, closed=False):
    """The run of colours at every light, dark to white: (where each light begins, colours)."""
    R = _ring(C, nh, closed)
    V = [0.97 * j / (nl - 1) for j in range(nl)]
    out = []
    for v in V:
        j = max(i for i, q in enumerate(_AT) if q[0] <= v + 1e-9)
        a, b = _AT[j], _AT[min(j + 1, len(_AT) - 1)]
        t = (v - a[0]) / max(1e-6, b[0] - a[0]) if b is not a else 0
        k = a[2] + (b[2] - a[2]) * t if (a[1] == "#FFFFFF") == (b[1] == "#FFFFFF") or a[2] == 0 else a[2] * (1 - t)
        out.append([mix(c, b[1] if a[2] == 0 and t > 0 else a[1], k) for c in R])
    return V, out


def puff(doc, P, h, T, C, layer, res, flat=False, marks=None, closed=False):
    """One part: airbrushed, round, with a wet light on it. T(x, y): where in the run of colours C a place is, 0 to 1. marks: ink printed on it."""
    from . import film, holo
    from .trippy import _over, _path
    from .ugkit import gauss
    b = [q / SC for q in bounds(P)]
    pad = 0.05 * max(b[2] - b[0], b[3] - b[1])
    M, s, blur = holo._blown(P, (b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad), res)
    u = h / s
    U = sum(w * np.clip(2 * blur(u * q) - 1, 0, 1) for q, w in ((0.020, 0.14), (0.045, 0.24), (0.085, 0.34), (0.14, 0.28)))
    Z = gauss(np.sqrt(np.clip(U, 0, 1) * (2 - np.clip(U, 0, 1))).astype(F), max(0.8, 0.016 * u))
    gy, gx = np.gradient(Z * u * 0.19)
    k = 1 / np.sqrt(gx * gx * 2.2 + gy * gy * 2.2 + 1)
    n1, n2, n3 = -gx * 1.48 * k, -gy * 1.48 * k, k
    ny, nx = Z.shape
    Y, X = np.mgrid[0:ny, 0:nx].astype(F)
    px, py = b[0] - pad + (X + 0.5) * s, b[1] - pad + (Y + 0.5) * s
    lit = -0.46 * n1 - 0.62 * n2 + 0.63 * n3
    V = np.clip(0.53 + 0.66 * (lit - 0.63), 0.0, 0.78)                       # soft light and shade
    V = np.maximum(V, np.clip((lit - 0.955) * 22, 0, 1) * 0.99 * (n3 < 0.95)) if not flat else V
    V = np.maximum(V, 0.60 * np.clip((-lit + 0.16) * 2.4, 0, 1))              # light from below, along the far edge
    V = gauss(V.astype(F), 0.8)
    H = np.asarray(T(px, py), F)
    H = (H % 1.0) * 0.999 if closed else np.clip(H, 0, 0.999)
    part = (gauss(M, 0.5) - 0.48) * 8
    back = (b[0] - pad + 0.5 * s, b[1] - pad + 0.5 * s, s)
    NH, nl = (40, 13) if res > 120 else (26, 10) if res > 60 else (18, 8)
    LIGHT, S = _shades(C, NH, nl, closed)
    for j, v in enumerate(LIGHT):
        A = (V - v) * 14 if j else part
        if j and float(A.max()) <= 0:
            break
        A = np.minimum(A, part)
        for i in range(NH):
            G = A if i == 0 else np.minimum(A, H * NH - i)
            if float(G.max()) <= 0 or i + 1 < NH and not ((A > -0.5) & (H * NH < i + 1.5)).any():
                continue
            p = _path(_over(G, 0.0), back)
            if p is not None:
                doc.add(layer, Shape(p, evenodd=True, fill=S[j][i]))
            if j == len(LIGHT) - 1:
                break                                                         # (white is white)
    if getattr(doc, "foil", None) is not None:
        lutx = np.stack([film.colours(q) for q in S])                         # light by hue, for videos: the colours run through the coat
        at = np.array([0.5 * (a + b_) for a, b_ in zip(LIGHT, [*LIGHT[1:], 1.0])], F)

        def tone(p, V=V, H=H):
            q = H + 0.10 * math.sin(p) if not closed else H + p / TAU
            q = np.abs((q + 1) % 2 - 1) if not closed else q % 1.0
            hue = (np.clip(q, 0, 0.999) * lutx.shape[1]).astype(np.int32)
            y = np.interp(V, at, np.arange(len(at)))
            lo = np.minimum(y.astype(np.int32), len(at) - 2)
            f = (y - lo)[..., None].astype(F)
            c = lutx[lo, hue] * (1 - f) + lutx[lo + 1, hue] * f
            return c
        doc.foil.append((tone, part, back, None, getattr(doc, "group", None)))
    if marks:
        ink(doc, marks, layer)


def ink(doc, P, layer, c=INK, n=None):
    if not P:
        return
    doc.add(layer, Shape(_to_path(P), fill=c, evenodd=True))
    if getattr(doc, "foil", None) is not None:
        from .holoart import _mark
        _mark(doc, P, c, n or 90)


def spots(P, g, size, how):
    """What is printed on a coat or a letter: ink in the shape of P."""
    from .geoart import AND, _clip
    x0, y0, x1, y1 = [q / SC for q in bounds(P)]
    R = []
    if how == "zebra":
        from .airscenes import smooth
        y = y0 - size
        while y < y1 + size:
            a, w = [], size * g.uniform(0.30, 0.46)
            n = max(3, int((x1 - x0) / size) + 2)
            for i in range(n + 1):
                a.append((x0 - 0.3 * size + (x1 - x0 + 0.6 * size) * i / n, y + 0.42 * size * math.sin(1.7 * i + y / size) + g.uniform(-0.12, 0.12) * size))
            up, lo = [(u, v - w * (0.35 + 0.65 * abs(math.sin(0.9 * i + y)))) for i, (u, v) in enumerate(a)], [(u, v + w * 0.3) for u, v in a]
            R.append(smooth(up + lo[::-1], 5))
            y += size * 1.25
    else:
        at = []
        for _ in range(900):
            x, y = g.uniform(x0, x1), g.uniform(y0, y1)
            if all(math.hypot(x - a, y - b) > 1.15 * size for a, b in at):
                at.append((x, y))
        for x, y in at:
            R += mark(how, x, y, size * g.uniform(0.38, 0.50), g)
    return _clip(pc.SimplifyPolygons([[(int(a * SC), int(b * SC)) for a, b in r] for r in R], pc.PFT_NONZERO), off(P, -0.06 * size), AND)


def mark(how, x, y, r, g):
    """One mark of a print."""
    from .holoart import _heart, _turn
    from .holothings import star
    if how == "hearts":
        return _turn(_heart(), x, y, 0.8 * r, g.uniform(-0.5, 0.5))
    if how == "stars":
        return _turn(star(1.0), x, y, 0.9 * r, g.uniform(-0.5, 0.5))
    from .airscenes import circ
    from .holoart import _u
    out, t, n = [], g.uniform(0, TAU), g.choice([2, 3, 3])                    # a rosette: two or three pieces of a ring, round at their ends, no two alike
    sq, lean = g.uniform(0.68, 0.95), g.uniform(-0.6, 0.6)
    for i in range(n):
        a0 = t + TAU * i / n + g.uniform(-0.15, 0.15)
        L = TAU / n * g.uniform(0.50, 0.66)
        fat, tip = g.uniform(0.25, 0.34), g.uniform(0.3, 0.7)
        for j in range(9):
            a, k = a0 + L * j / 8, 0.80
            w = r * fat * (0.62 + 0.38 * math.sin(math.pi * min(1, max(0, j / 8 * 0.9 + 0.1 * tip))))
            p, q = k * r * math.cos(a), k * r * sq * math.sin(a)
            out.append(circ(x + p * math.cos(lean) - q * math.sin(lean), y + p * math.sin(lean) + q * math.cos(lean), w, 14))
    z = max(1.0, r) * 4                                                       # (_u measures in small units)
    return [[(x + u * z, y + v * z) for u, v in q] for q in _u(*[[((u - x) / z, (v - y) / z) for u, v in q] for q in out])]


def critter(doc, g, kind, x, y, r, turn, run, layer="Things", fine=1.0, border=None, coat=None):
    """An animal or a thing in neon colours, with a dark line round each of its parts."""
    from . import holoart
    doc.group = len(doc.foil) if getattr(doc, "foil", None) is not None else None
    C = RUN[run]
    D = [*C[len(C) // 2:], *C[:len(C) // 2]]
    pale = [mix(c, "#FFFFFF", 0.70) for c in _there(C)]
    iris = g.choice([["#12E8FF", "#2A6CFF", "#8A2CF2"], ["#8AFF3C", "#12D890", "#1078E0"], ["#FFE81F", "#FF7A1F", "#FF1F8E"], ["#FF8AE0", "#C01AE8", "#3A3CF5"]])
    a, tilt = g.uniform(0.0, 0.14), g.uniform(-0.35, 0.35)
    T = lambda px, py: a + 0.80 * ((py - y) * math.cos(tilt) + (px - x) * math.sin(tilt) + 1.05 * r) / (2.1 * r)
    P0 = holoart.outline(kind, x, y, r, turn)
    if border:
        ink(doc, off(P0, 0.105 * r), layer, border, int(150 * max(0.6, fine)))
    ink(doc, off(P0, 0.040 * r), layer, INK, int(170 * max(0.6, fine)))
    first = True
    for rings, what in holoart.parts(kind):
        P = pc.SimplifyPolygons([[(int(p * SC), int(q * SC)) for p, q in ring] for ring in holoart._turn(rings, x, y, r, turn)], pc.PFT_EVENODD)
        if what in ("ink", "s"):
            ink(doc, P, layer, INK if what == "ink" else "#FFFFFF", 50)
            continue
        big = max(max(q[i] for q in P[0]) - min(q[i] for q in P[0]) for i in (0, 1)) / SC
        if what != "i":
            ink(doc, off(P, 0.017 * r), layer, INK, 90)
        wide = holoart._wide(P)
        res = int(max(18, min(230, 150 * fine * (big / (2 * r)) ** 0.7)))
        if what == "i":
            b = [q / SC for q in bounds(P)]
            puff(doc, P, 9 * wide, lambda px, py: (py - b[1]) / max(1e-6, b[3] - b[1]), iris, layer, max(18, res // 2), True)
            continue
        m = None
        if coat and what == "a" and big > 1.1 * r:
            m = spots(P, g, 0.17 * r, coat)
        if what == "b":
            b = [q / SC for q in bounds(P)]
            k = g.uniform(0.0, 0.3)
            puff(doc, P, max(5.5 * wide, 0.3 * big), lambda px, py: k + 0.62 * (py - b[1]) / max(1e-6, b[3] - b[1]), D, layer, res)
        else:
            puff(doc, P, max(5.5 * wide, 0.3 * big), T, pale if what == "w" else C, layer, res, marks=m)
        first = False


def glint(doc, x, y, r, c="#FFFFFF", layer="Things"):
    from .bling import _flare
    doc.add(layer, Shape(_flare(x, y, r), fill=c))


# ---------------------------------------------------------------- what is behind
def field(doc, T, cols, s, layer="Wall", first=True):
    from .trippy import _over, _path
    T = np.clip(T, 0, 0.999) * len(cols)
    lo = int(T.min())
    if first:
        doc.background = cols[lo]
    for i in range(lo + 1, min(len(cols), int(T.max()) + 1)):
        q = _path(_over(T, i), (-1.5 * s, -1.5 * s, s))
        if q is not None:
            doc.add(layer, Shape(q, evenodd=True, fill=cols[i]))


def sky(doc, rng, kind, run, busy=1.0):
    """The page behind: a sky no sky ever was. What it returns: whether it is dark."""
    from . import bling as B
    from .airscenes import circ, union
    from .holoart import _heart, _turn
    W, H = doc.width, doc.height
    m = min(W, H)
    g = random.Random(rng.getrandbits(32))
    a = np.random.default_rng(rng.getrandbits(32))
    s = max(W, H) / 170
    Y, X = np.mgrid[0:int(H / s) + 4, 0:int(W / s) + 4].astype(F)
    px, py = (X - 1.5) * s, (Y - 1.5) * s
    u, v = (px - W / 2) / m, (py - H / 2) / m
    C = RUN[run]
    low = lambda k: B._noise(a, *X.shape, max(3, int(m / s / k))) - 0.5
    pts = lambda P: [[(int(x * SC), int(y * SC)) for x, y in r] for r in P]
    dark = False
    if kind == "white":
        doc.background = "#FFFFFF"
        return False
    if kind == "galaxy":
        dark = True
        N = low(1.6) + 0.55 * low(3.4) + 0.25 * low(8)
        band = np.exp(-((v * 0.9 + u * 0.35 * g.choice([-1, 1]) + 0.35 * low(1.5)) / 0.30) ** 2)
        T = 0.10 + 0.62 * band * (0.72 + 1.0 * N) + 0.34 * np.clip(N + 0.1, 0, 1)
        field(doc, T, B._soft(_ring(["#12042E", "#25086A", "#4A12B4", "#8A1ADB", "#DB1ADB", "#FF2E9E", "#FF7A5A", "#FFD24A"], 46), 1.5, 90), s)
    elif kind in ("rainbow", "leopard", "zebra", "arch"):
        c, d = math.cos(g.uniform(0.5, 1.0)), math.sin(g.uniform(0.5, 1.0))
        T = 0.5 + 0.42 * (u * d * g.choice([-1, 1]) * min(1, H / W * 1.3) + v * c) + 0.55 * low(1.5) * (0 if kind == "arch" else 1)
        R = ["#2A0A8A", "#5A1AD0", "#B01AE8", "#FF2EB0", "#FF7A9A", "#FFC46A"] if kind == "arch" else C
        field(doc, T if kind != "arch" else np.clip(0.5 + 0.48 * 2 * v * m / H, 0, 1) + 0.10 * low(2), B._soft(_ring(R, 46), 1.5, 100), s)
    elif kind == "rays":
        cx, cy, n = W / 2, H / 2, 24
        R = _ring(_there(C), n, True)
        doc.background = R[0]
        L = math.hypot(W, H)
        for i in range(n):
            t, e = TAU * i / n, TAU * (i + 1.02) / n
            doc.add("Wall", Shape(_to_path(pts([[(cx, cy), (cx + L * math.cos(t), cy + L * math.sin(t)), (cx + L * math.cos(e), cy + L * math.sin(e))]])), fill=mix(R[i], "#FFFFFF", 0.20 if i % 2 else 0.0)))
    elif kind == "checks":
        n = 14
        d = m / n
        R = _ring(C, 40)
        doc.background = INK
        for i in range(int(W / d) + 2):
            for j in range(int(H / d) + 2):
                if (i + j) % 2:
                    t = min(0.99, max(0, 0.5 + 0.45 * ((i * d - W / 2) / W + (j * d - H / 2) / H)))
                    doc.add("Wall", Shape(_to_path(pts([[(i * d, j * d), ((i + 1) * d, j * d), ((i + 1) * d, (j + 1) * d), (i * d, (j + 1) * d)]])), fill=R[int(t * 40)]))
        dark = True
    elif kind == "hearts":
        R = _ring(_there(C), 18, True)
        L = 0.98 * math.hypot(W, H)
        doc.background = R[0]
        for i in range(18):
            doc.add("Wall", Shape(_to_path(pts(_turn(_heart(), W / 2, H / 2 + 0.05 * L * (1 - i / 18), L * (1 - i / 18)))), fill=R[i]))
    if kind == "arch":                                                        # the rainbow itself, and clouds at its feet
        cx, cy, R = W / 2, H * 1.02, 0.94 * min(H, 0.62 * W)
        bow = ["#FF2E5A", "#FF8A1A", "#FFF21F", "#3CF57E", "#12DCFF", "#3A5CFF", "#A82CFA"]
        k = 0.42 * R / len(bow)
        ring = lambda q: pts([circ(cx, cy, q, 160)])
        doc.add("Wall", Shape(_to_path(ring(R + 0.10 * k)), fill="#FFFFFF"))
        for i in range(len(bow) * 4):
            j = i / 4
            c = mix(bow[int(j)], bow[min(len(bow) - 1, int(j) + 1)], max(0, (j % 1) - 0.5))
            doc.add("Wall", Shape(_to_path(ring(R - j * k)), fill=c))
        doc.add("Wall", Shape(_to_path(ring(R - len(bow) * k)), fill="#FFD9F2"))
        for side in (-1, 1):
            for lift, c in ((0.0, "#B48AF8"), (0.018, "#E4C4FF"), (0.036, "#FFFFFF")):
                g2 = random.Random(7 + side)
                P = [circ(W / 2 + side * (0.18 + 0.05 * i) * 1.0 * W + g2.uniform(-0.01, 0.01) * W, H * (1.02 - lift) - (0.05 * m if i % 2 else 0.0), m * g2.uniform(0.10, 0.17), 50) for i in range(9)]
                doc.add("Wall", Shape(_to_path(union(pts(P))), fill=c))
        dark = True
    if kind in ("leopard", "zebra"):
        P = pts([[(-0.1 * m, -0.1 * m), (W + 0.1 * m, -0.1 * m), (W + 0.1 * m, H + 0.1 * m), (-0.1 * m, H + 0.1 * m)]])
        doc.add("Wall", Shape(_to_path(spots(P, g, 0.125 * m, kind)), fill=INK, evenodd=True))
    if kind in ("galaxy", "rainbow", "arch"):                                 # stars, and bubbles with a light in them
        for i in range(int(150 * busy)):
            x, y, r = g.uniform(0, W), g.uniform(0, H * (1 if kind != "arch" else 0.75)), m * g.choice([0.0018, 0.0026, 0.0036, 0.005])
            doc.add("Wall", Shape(_to_path(pts([circ(x, y, r, 10)])), fill="#FFFFFF" if i % 4 else mix(g.choice(C), "#FFFFFF", 0.5)))
        for i in range(int(16 * busy)):
            glint(doc, g.uniform(0, W), g.uniform(0, H * 0.9), m * g.uniform(0.014, 0.045), "#FFFFFF", "Wall")
    return dark


def bubbles(doc, g, taken, n, run, m, big=0.060):
    """Small stars, hearts and balls where there is room."""
    from . import bling as B
    W, H = doc.width, doc.height
    put = []
    for _ in range(2500):
        r = m * big * (1.0 if len(put) < n * 0.3 else 0.62 if len(put) < n * 0.65 else 0.36) * g.uniform(0.85, 1.15)
        x, y = g.uniform(0.8 * r, W - 0.8 * r), g.uniform(0.8 * r, H - 0.8 * r)
        if any(math.hypot(x - a, y - b) < 1.35 * (r + c) for a, b, c in put):
            continue
        ring = np.array([(x + 1.2 * r * k * math.cos(TAU * j / 10), y + 1.2 * r * k * math.sin(TAU * j / 10)) for j in range(10) for k in (0.5, 1)])
        if any(B._inside(ring, t).any() for t in taken):
            continue
        put.append((x, y, r))
        critter(doc, g, g.choice(["heart", "star", "heart", "star", "spark", "flower", "moon", "planet"] if r > 0.045 * m else ["heart", "star"]), x, y, r, g.uniform(-0.4, 0.4), g.choice([run, *RUN]), fine=0.42, border="#FFFFFF" if g.random() < 0.3 else None)
        if len(put) >= n:
            break


def _open(rng, W, H):
    from . import bling as B
    doc = Doc(W, H, "#FFFFFF")
    for n in ("Wall", "Stickers", "Things"):
        doc.layer(n)
    doc.gems, doc.stars, doc.lit, doc.fronts, doc.foil = [], [], [], [], []
    return doc, random.Random(rng.getrandbits(40)), min(W, H)


def _done(doc, W, H, style, name, title, shorts, desc, tags, run):
    from . import bling as B
    for n in [n for n, q in doc.layers if not q]:
        doc.layers = [e for e in doc.layers if e[0] != n]
    doc.group = None
    B._reach(doc, W, H)
    B.thin.drawing(doc)
    return doc, B._out(style, name, title, shorts, desc, [*tags, "neon", "rainbow", "90s", "1990s", "nostalgia", "colorful", "vibrant", "retro", "psychedelic", "cute", "bright"], [RUN[run][2], RUN[run][0], RUN[run][-2]], doc.background)


def _things():
    from . import holoanimals
    return holoanimals.NAMES


def _pal(rng, W, H, style):
    """One animal, large."""
    from . import bling as B, holoart
    doc, g, m = _open(rng, W, H)
    run = B._pick("rb_run", rng.choice(["rainbow"] * 4 + ["sunset", "ocean", "ocean", "jungle", "candy", "candy", "berry", "berry"]))
    kind = B._pick("rb_animal", rng.choice(FACES * 3 + BODIES * 2))
    kind = kind if kind in _things() else "kitten"
    way = B._pick("rb_sky", rng.choice(["galaxy"] * 4 + ["rainbow"] * 4 + ["arch"] * 3 + ["rays", "rays", "leopard", "zebra", "checks", "hearts"]))
    behind = run if way == "galaxy" else rng.choice([q for q in RUN if q != run])
    sky(doc, rng, way if way in SKIES else "galaxy", behind)
    r = 0.385 * m * min(1.15, B.size())
    y = H / 2 + (0.06 * m if kind in ("unicorn", "rabbit", "parrot") else 0)
    turn = g.uniform(-0.10, 0.10)
    coat = B._pick("rb_coat", rng.choice(["plain"] * 7 + ["leopard", "stars", "hearts"]) if kind not in ("tiger", "leopard", "koi", "turtle") else "plain")
    critter(doc, g, kind, W / 2, y, r, turn, run, fine=1.5, border="#FFFFFF", coat=coat if coat != "plain" else None)
    P = off(holoart.outline(kind, W / 2, y, r, turn), 0.15 * r)
    bubbles(doc, g, [P], rng.choice([12, 15, 18]), run, m, 0.070)
    title = _things()[kind]
    name = f"Neon Rainbow {title}"
    return _done(doc, W, H, style, name, f"{name}, Cute 90s Style Animal With Sparkling Eyes, Bright Psychedelic Illustration", [name, f"Cute {title} in Rainbow Colors", f"Retro 90s {title}"], f"A bright little {title.lower()} airbrushed in neon colors under a rainbow sky.", [kind, *title.lower().split(), "animal", "stars", "hearts"], run)


def _sheet(rng, W, H, style):
    """Stickers in rows."""
    from . import bling as B, holoart
    doc, g, m = _open(rng, W, H)
    run = B._pick("rb_run", rng.choice(list(RUN)))
    way = B._pick("rb_sky", rng.choice(["white"] * 4 + ["galaxy"] * 3 + ["rainbow"] * 3))
    sky(doc, rng, way if way in SKIES else "white", run, 0.6)
    a = W / H
    nx, ny = (5, 3) if a > 1.5 else (4, 3) if a > 1.1 else (3, 5) if a < 0.62 else (3, 4) if a < 0.9 else (4, 4)
    pool = rng.sample(FACES + BODIES, nx * ny - 4) + rng.sample(["heart", "star", "butterfly", "cherries", "flower", "smiley", "lips", "moon", "planet", "lolly", "cupcake", "crown"], 4)
    rng.shuffle(pool)
    c = min(W * 0.95 / nx, H * 0.95 / ny)
    sx, sy = min(1.25 * c, W * 0.95 / nx), min(1.25 * c, H * 0.95 / ny)
    runs = list(RUN)
    for i, kind in enumerate(pool):
        P0 = holoart.outline(kind, 0, 0, 1000.0)
        b = [q / SC for q in bounds(P0)]
        r = 0.80 * c / max(b[2] - b[0], b[3] - b[1], 1900) * 1000
        x, y = W / 2 + (i % nx - (nx - 1) / 2) * sx - (b[0] + b[2]) / 2000 * r, H / 2 + (i // nx - (ny - 1) / 2) * sy - (b[1] + b[3]) / 2000 * r
        t = g.uniform(-0.12, 0.12)
        if way == "white":
            for k in range(6):
                doc.add("Stickers", Shape(_to_path(off([[(p + int(0.03 * r * SC), q + int(0.06 * r * SC)) for p, q in z] for z in holoart.outline(kind, x, y, r, t)], (0.16 - 0.016 * k) * r)), fill=mix("#FFFFFF", "#8A7AB0", 0.05 + 0.08 * k)))
        critter(doc, g, kind, x, y, r, t, runs[(i * 5 + i // nx) % len(runs)], fine=0.55, border="#FFFFFF")
    name = "Neon Rainbow Animal Sticker Set"
    return _done(doc, W, H, style, name, f"{name}, Cute 90s Style Animals, Hearts and Stars, Bright Psychedelic Clip Art", [name, "Cute Rainbow Stickers", "Retro 90s Sticker Sheet"], "A sheet of bright little animals and charms.", [*[k for k in pool if k in _things()][:6], "sticker", "set", "collection", "clip art", "animals"], run)


def _print(rng, W, H, style):
    """A fur no animal has: rainbow under ink. Both repeat without a seam."""
    from . import bling as B
    from .geoart import _clip
    from .trippy import _over, _path
    doc, g, m = _open(rng, W, H)
    run = B._pick("rb_run", rng.choice(list(RUN)))
    how = B._pick("rb_print", rng.choice(["leopard"] * 4 + ["zebra"] * 3 + ["tiger", "tiger", "cow", "giraffe", "giraffe", "hearts", "stars", "checks"]))
    C = _there(RUN[run])
    s = max(W, H) / 260
    nx, ny = int(round(W / s)), int(round(H / s))
    sx, sy = W / nx, H / ny
    Y, X = np.mgrid[0:ny + 3, 0:nx + 3].astype(F)
    u, v = (X - 1) / nx, (Y - 1) / ny                                         # (whole waves across the page: the other side goes on where this one ends)
    wave = lambda lo, hi, n, e=1.0: sum(g.uniform(0.6, 1) * np.sin(TAU * (g.choice([-1, 1]) * g.randint(lo, hi) * u + g.choice([-1, 1]) * g.randint(lo, hi) * v) + g.uniform(0, TAU)) for _ in range(n)) / n ** 0.5
    way = g.choice([(1, 1), (-1, 1), (1, 0), (0, 1)])
    T = way[0] * u + way[1] * v + 0.10 * wave(1, 2, 3)
    back = (-1 * sx, -1 * sy, sx)
    cols = _ring(C, 60, True)
    q = (T % 1.0) * 60
    low = T - np.floor(T.min())
    top = int(math.ceil(float(low.max()) * 60))
    doc.background = cols[int(float(low.min()) * 60) % 60]

    def lay(field_, c, layer="Wall"):
        p = _path(_over(field_, 0.0), back)
        if p is not None:
            doc.add(layer, Shape(p, evenodd=True, fill=c))
    for i in range(int(float(low.min()) * 60) + 1, top + 1):
        lay(low * 60 - i, cols[i % 60])
    size = m * rng.choice([0.10, 0.12, 0.145])
    if how in ("zebra", "tiger"):
        n = max(3, round((H if how == "zebra" else W) / size / 1.1))
        warp = wave(1, 3, 4) * 0.42 + wave(3, 6, 4) * 0.16
        Z = np.sin(TAU * (n * v + 2 * u * 0 + warp)) + 0.55 * wave(4, 9, 5) - 0.05 if how == "zebra" else np.sin(TAU * (n * u + warp)) + 0.85 * wave(1, 3, 6) + 0.25 * np.sin(TAU * 2 * (n * u + warp) + 1) - 0.40
        lay(Z * 3, INK, "Things")
    elif how == "cow":
        k = max(3, round(W / size / 3))
        lay((wave(max(1, k - 2), k + 1, 7) - 0.42) * 3, INK, "Things")
    elif how == "checks":
        k, j = 2 * max(3, round(W / size / 2)), 2 * max(3, round(H / size / 2))
        for a in range(k):
            for b in range(j):
                if (a + b) % 2:
                    P = [(a * W / k, b * H / j), ((a + 1) * W / k, b * H / j), ((a + 1) * W / k, (b + 1) * H / j), (a * W / k, (b + 1) * H / j)]
                    doc.add("Things", Shape(_to_path([[(int(x * SC), int(y * SC)) for x, y in P]]), fill=INK))
    else:
        way_ = lambda a, b, z: min(abs(a - b), z - abs(a - b))
        at = []
        for _ in range(9000):
            x, y = g.uniform(0, W), g.uniform(0, H)
            if all(math.hypot(way_(x, a, W), way_(y, b, H)) > (0.94 if how == "leopard" else 1.06) * size for a, b in at):
                at.append((x, y))
        if how == "giraffe":                                                  # patches with light lines between
            D1, D2 = np.full(u.shape, 9e9), np.full(u.shape, 9e9)
            ex, ey = 0.02 * wave(3, 6, 4), 0.02 * wave(3, 6, 4)
            for a, b in at:
                dx, dy = np.abs(((u + ex) * W - a + W / 2) % W - W / 2), np.abs(((v + ey) * H - b + H / 2) % H - H / 2)
                d = np.hypot(dx, dy)
                D2 = np.where(d < D1, D1, np.minimum(D2, d))
                D1 = np.minimum(D1, d)
            lay((D2 - D1) / size * 6 - 1.1, INK, "Things")
        else:
            for x, y in at:
                seed = g.getrandbits(30)
                for dx in (-W, 0, W):
                    for dy in (-H, 0, H):
                        if -size < x + dx < W + size and -size < y + dy < H + size:
                            g2 = random.Random(seed)
                            r = size * g2.uniform(0.38, 0.52)
                            P = mark(how, x + dx, y + dy, r, g2)
                            doc.add("Things", Shape(_to_path([[(int(a * SC), int(b * SC)) for a, b in z] for z in P]), fill=INK, evenodd=True))
    doc.foil = None
    what = {"cow": "Cow Print", "checks": "Checkerboard", "hearts": "Hearts", "stars": "Stars", "giraffe": "Giraffe Print", "zebra": "Zebra Print", "tiger": "Tiger Stripes", "leopard": "Leopard Print"}[how if how in PRINTS and how != "auto" else "leopard"]
    name = f"Neon Rainbow {what}"
    B.thin.drawing(doc)
    return doc, B._out(style, name, f"{name} Seamless Pattern, Bright 90s Style Psychedelic Background", [f"{name} Pattern", f"Seamless Rainbow {what}", "Retro 90s Pattern"], "Ink on a rainbow; the pattern repeats without a seam.", ["seamless", "pattern", "repeating", *what.lower().split(), "animal print" if how not in ("hearts", "stars", "checks") else how, "neon", "rainbow", "90s", "textile", "fabric", "wallpaper", "background", "colorful", "psychedelic", "retro"], [RUN[run][2], RUN[run][0], INK], doc.background)


def _word(rng, W, H, style):
    from . import bling as B, holoart
    doc, g, m = _open(rng, W, H)
    run = B._pick("rb_run", rng.choice(["rainbow"] * 3 + ["sunset", "ocean", "jungle", "candy", "berry"]))
    way = B._pick("rb_sky", rng.choice(["galaxy"] * 5 + ["rainbow"] * 2 + ["arch"] * 2 + ["rays", "zebra", "leopard", "white"]))
    sky(doc, rng, way if way in SKIES else "galaxy", rng.choice([q for q in RUN if q != run]) if way != "galaxy" else run)
    lines, typed = B._lines(rng, 3)
    if not typed:
        lines = [rng.choice(SAY)]
    K = B.Look()
    K.font, K.bend, K.arch = B._pick("bl_font", rng.choice(["fredoka"] * 4 + ["shrikhand"] * 3 + ["montserrat_bold", "lobster"])), B._pick("bl_bend", rng.choice(["arc", "arc", "bulge", "wave", "rise", "straight"])), 0.5
    K.lt = {"fredoka": 0.030, "montserrat_bold": 0.012}.get(K.font, 0.0)
    K.bend = "arc" if K.bend == "bridge" else K.bend
    k = min(1.2, B.size())
    w, h = 0.72 * W * k, (0.42 if W > 0.8 * H else 0.36) * H * k
    w, h = min(w, 0.9 * W), min(h, 0.7 * H)
    G = [(L, q) for L, q in B._stack(rng, lines[0], K, (W / 2 - w / 2, H / 2 - h / 2, W / 2 + w / 2, H / 2 + h / 2), lines if len(lines) > 1 else B._wrap(lines[0], w / h)) if L]
    coat = B._pick("rb_coat", rng.choice(["plain"] * 3 + ["leopard"] * 3 + ["zebra"] * 2 + ["stars", "hearts"]))
    hh = sum(q for _L, q in G) / len(G)
    everything = B._join([P for L, _h in G for P in L])
    C = RUN[run]
    edge = [q for q in off(off(everything, 0.20 * hh), -0.07 * hh) if pc.Orientation(q)]      # (no holes)
    doc.group = 0
    ink(doc, off(edge, 0.025 * hh), "Things", INK, 200)
    ink(doc, edge, "Things", "#FFFFFF", 200)
    ink(doc, off(everything, 0.055 * hh), "Things", INK, 200)
    for L, q in G:
        for P in L:
            if not P:
                continue
            b = [z / SC for z in bounds(P)]
            T = lambda px, py: 0.04 + 0.90 * (py - b[1]) / max(1e-6, b[3] - b[1])
            puff(doc, P, q, T, C, "Things", 96, marks=spots(P, g, 0.17 * q, coat) if coat in ("leopard", "zebra", "stars", "hearts") else None)
    doc.group = None
    put = []                                                                  # animals and charms round it
    pool = rng.sample(FACES + BODIES, 8)
    taken = off(edge, 0.03 * m)
    for no in range(4200):
        size = [0.155, 0.125, 0.095, 0.050][no // 1050]
        if len(put) >= [2, 5, 9, 15][no // 1050]:
            continue
        r = m * size * g.uniform(0.9, 1.1)
        x, y = g.uniform(1.15 * r, W - 1.15 * r), g.uniform(1.15 * r, H - 1.15 * r)
        ring = np.array([(x + 1.16 * r * j * math.cos(TAU * i / 12), y + 1.16 * r * j * math.sin(TAU * i / 12)) for i in range(12) for j in (0.5, 1)])
        if any(math.hypot(x - a, y - b) < 1.22 * (r + c) for a, b, c in put) or B._inside(ring, taken).any():
            continue
        put.append((x, y, r))
        critter(doc, g, pool[len(put) % 8] if r > 0.07 * m else g.choice(["heart", "star"]), x, y, r, g.uniform(-0.2, 0.2), g.choice(list(RUN)), fine=0.55, border="#FFFFFF")
    said = " ".join(" ".join(lines).title().split())
    name = f"{said} Neon Rainbow Lettering"
    return _done(doc, W, H, style, name, f"{name}, {'' if coat == 'plain' else coat.title() + ' Print '}Letters With Cute Animals, Bright 90s Style Typography", [name, "Neon Rainbow Typography", "Retro 90s Lettering"], f"{said} in neon rainbow letters with bright little animals.", ["typography", "lettering", "word", "text", "animals", *said.lower().split()[:3]], run)


def _styled(make, style, still=False):
    def design(rng, W, H, pal=None):
        from . import film
        one = lambda rng, W, H: make(rng, W, H, style)
        one.__module__ = style                                                # (film.py keeps what it has drawn by this name)
        return (None if still else film.made(rng, W, H, one, film.shimmer)) or one(rng, W, H)
    return design


STYLES = {"rb_pal": "Neon rainbow animal", "rb_sheet": "Sheet of neon rainbow stickers", "rb_word": "Neon rainbow words with animals", "rb_print": "Seamless rainbow leopard, zebra and other prints"}
GENERATORS = {k: _styled(f, k, k == "rb_print") for k, f in (("rb_pal", _pal), ("rb_sheet", _sheet), ("rb_word", _word), ("rb_print", _print))}


def _options():
    from .bling import BENDS, FONTS
    one = {"auto": "Random", **_things()}
    c, s, p = ("rb_run", "Colors", RUNS), ("rb_sky", "Behind it", SKIES), ("rb_coat", "Print on it", PAT)
    return ((("rb_pal",), [("rb_animal", "Animal", one), c, s, p]), (("rb_sheet",), [c, s]), (("rb_word",), [c, s, ("rb_coat", "Print on the letters", PAT), ("bl_font", "Lettering", FONTS), ("bl_bend", "Bend", BENDS)]),
            (("rb_print",), [("rb_print", "Print", PRINTS), c]))
