"""Syrup over the bling letters: a foam cup (or two, one in the other) tips over the word, and what is in it lands on the letters, runs over their tops and
down their fronts in thick drops. One and the same liquid for pictures and videos: a small field of heights is worked out and lit; a picture gets its bands of
light as flat shapes, a video the field itself, laid on the front of the letters as they turn."""
import functools
import math
import random

import numpy as np

from .core import Shape, hex_to_rgb, mix
from .overprint import SC

TAU = math.tau
KINDS = {"auto": "Random", "none": "None", "cup": "A cup pours it over the letters", "runs": "It runs down, no cup"}
COLOURS = {"auto": "Random", "purple": "Purple", "pink": "Pink", "red": "Red", "orange": "Orange", "green": "Green", "blue": "Blue", "gold": "Gold", "black": "Black"}
CUPS = {"auto": "Random", "double": "Double cup", "one": "One cup"}
RIDE = {"auto": "Automatic", "with": "Hovers with the word", "still": "Stays where it is"}
BLOBS = {"auto": "Random", "thin": "Thin drips", "fat": "Fat blobs", "huge": "Huge blobs"}
FAR = {"auto": "Random", "short": "Short drips", "middle": "Middle", "long": "Long drips"}
SHOW = {"auto": "Random", "story": "Tips over, pours, runs off", "steady": "Keeps on pouring"}
CLEAR = {"auto": "Random", "solid": "Thick and shiny", "clear": "See-through"}
#        from its depth to the light on it
RAMP = {"purple": ["#16002B", "#33076A", "#5C14AE", "#8A2FE3", "#BC6BFF", "#E9C4FF", "#FFFFFF"], "pink": ["#3A0022", "#7D0A50", "#C61A85", "#F0459F", "#FF86C4", "#FFD0E8", "#FFFFFF"],
        "red": ["#2A0004", "#690010", "#AE0A1E", "#E22A34", "#FF6A66", "#FFC3B8", "#FFFFFF"], "orange": ["#3A1000", "#8A2E00", "#D65A00", "#FF861A", "#FFB45C", "#FFE2B4", "#FFFFFF"],
        "green": ["#06240A", "#0D5418", "#1C8F22", "#45C62C", "#93EE5A", "#DEFFB6", "#FFFFFF"], "blue": ["#02103A", "#08308A", "#1560D6", "#3A96FF", "#86C8FF", "#D4EEFF", "#FFFFFF"],
        "gold": ["#3A1C02", "#7E4608", "#C07C10", "#EDB022", "#FFD95C", "#FFF2B4", "#FFFFFF"], "black": ["#000002", "#08080D", "#14151D", "#282A36", "#5A5E70", "#B9BECC", "#FFFFFF"]}
FOAM = ["#8E91A2", "#B4B7C3", "#D3D5DC", "#E9EAED", "#F6F6F5", "#FFFFFF"]
INK = "#0B0713"
EDGE = "#8E8A9E"                                                                # of a cup, without the black line
LIGHT = np.array([-0.50, -0.62, 0.61])


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _at(ramp, v):
    v = min(0.9999, max(0.0, v)) * (len(ramp) - 1)
    return mix(ramp[int(v)], ramp[int(v) + 1], round((v - int(v)) * 12) / 12)


class Cup:
    """A foam cup, as wide and as high as they are: a broad band under the rim, a step, a wall that runs in, a groove above its foot. (x, y) is the middle of its
    opening, h its height, roll how far it is tipped over, look how much from above we see it."""
    TOP, BAND, NECK, FOOT = 0.381, 0.362, 0.345, 0.236

    def __init__(o, x, y, h, roll, look=0.30):
        o.x, o.y, o.h, o.roll, o.s = x, y, h, roll, math.sin(look)
        o.up = (math.sin(roll) * math.cos(look), -math.cos(roll) * math.cos(look))
        o.flat = (math.cos(roll), math.sin(roll))
        o.far = (math.sin(roll), -math.cos(roll))

    def at(o, w, r, z):
        """The place at the angle w round it (0..pi is the side away from us), r from its axis, z below its rim (all in heights of a cup)."""
        a, b = r * math.cos(w), r * math.sin(w) * o.s
        return o.x + o.h * (o.flat[0] * a + o.far[0] * b - o.up[0] * z), o.y + o.h * (o.flat[1] * a + o.far[1] * b - o.up[1] * z)

    def ring(o, r, z=0.0, n=56):
        return [o.at(TAU * i / n, r, z) for i in range(n)]

    def lip(o):
        """Where it runs over: the lowest place of the opening, and its angle."""
        w = max((TAU * i / 180 for i in range(180)), key=lambda q: o.at(q, 0.352, 0.0)[1])
        return (*o.at(w, 0.352, 0.0), w)

    def lit(o, w, more=0.0):
        """How bright the wall is at an angle: the light comes from above on the left, whichever way it is tipped."""
        c, s = math.cos(w), math.sin(w)
        n = np.array([o.flat[0] * c + o.far[0] * s * o.s * 0.6, o.flat[1] * c + o.far[1] * s * o.s * 0.6, abs(s)])
        n = n / np.linalg.norm(n)
        v = float(n @ LIGHT)
        return 0.40 + 0.52 * v - 0.16 * (1 - abs(s)) ** 3 + more

    def wall(o, P, ends, more=0.0, n=26, glow=None):
        """Rings of wall from one (r, z) to the next, only what faces us."""
        for (r0, z0), (r1, z1) in zip(ends, ends[1:]):
            for i in range(n):
                a, b = math.pi * (1 + i / n) - 0.004, math.pi * (1 + (i + 1) / n) + 0.004
                c = _at(FOAM, o.lit((a + b) / 2, more))
                if glow:
                    c = mix(c, glow, 0.10)
                P.append(([[o.at(a, r0, z0), o.at(b, r0, z0), o.at(b, r1, z1), o.at(a, r1, z1)]], c))

    def side(o, grow=0.0, high=1.0):
        """Its outline."""
        g = grow
        F = [o.at(TAU * i / 60, r + g, z) for r, z in ((o.TOP, -0.6 * g), (o.BAND, 0.16), (o.FOOT, high + 0.6 * g)) for i in range(60)]
        return _hull(F)

    def draw(o, P, own=0, glow=None, line=0.018, inside=True, detail=True, ink=None):
        g = random.Random(own)
        if line:
            P.append(([o.side(line)], ink or INK))
        o.wall(P, [(0.243, 0.925), (o.FOOT, 1.0)], -0.03, 20, glow)
        o.wall(P, [(o.NECK, 0.165), (0.243, 0.925)], 0.0, 26, glow)
        P.append(([[o.at(math.pi * (1 + i / 24), 0.2445, 0.918) for i in range(25)] + [o.at(math.pi * (2 - i / 24), 0.2435, 0.930) for i in range(25)]], FOAM[1]))
        o.wall(P, [(o.NECK, 0.160), (o.NECK - 0.002, 0.205)], -0.20, 20, glow)      # the shade under the band
        o.wall(P, [(o.TOP, 0.012), (o.BAND, 0.165)], 0.03, 26, glow)
        P.append(([[o.at(math.pi * (1 + i / 24), o.BAND + 0.001, 0.153) for i in range(25)] + [o.at(math.pi * (2 - i / 24), o.BAND, 0.168) for i in range(25)]], FOAM[1]))
        if detail:                                                            # the beads it is baked from
            for _ in range(170):
                w, z = math.pi * (1 + g.uniform(0.03, 0.97)), g.uniform(0.02, 0.98)
                r = o.TOP + (o.BAND - o.TOP) * z / 0.165 if z < 0.15 else o.NECK + (0.243 - o.NECK) * (z - 0.165) / 0.76
                if 0.145 < z < 0.21 or z > 0.90:
                    continue
                q, v = g.uniform(0.007, 0.013), g.choice((-0.055, -0.04, 0.05, 0.07))
                P.append(([[o.at(w + q / r * math.cos(TAU * i / 6 + v), r + 0.0005, z + q * math.sin(TAU * i / 6 + v)) for i in range(6)]], _at(FOAM, o.lit(w, v))))
        o.rim(P, glow, inside)

    def rim(o, P, glow=None, inside=True):
        P.append(([o.ring(o.TOP)], FOAM[4]))
        P.append(([[o.at(math.pi * (1 + i / 30), o.TOP, 0.0) for i in range(31)] + [o.at(math.pi * (2 - i / 30), o.TOP - 0.010, 0.0) for i in range(31)]], FOAM[5]))
        if not inside:
            return
        P.append(([o.ring(0.352)], FOAM[1]))
        n = 24                                                                # the wall within, on the far side
        for i in range(n):
            a, b = math.pi * i / n, math.pi * (i + 1) / n + 0.01
            c = _at(FOAM, 0.62 - 0.34 * o.lit((a + b) / 2) + 0.12)
            P.append(([[o.at(a, 0.352, 0.0), o.at(b, 0.352, 0.0), o.at(b, 0.0, 0.0), o.at(a, 0.0, 0.0)]], mix(c, glow, 0.16) if glow else c))


def _hull(P):
    P = sorted(set(P))
    out = []
    for L in (P, P[::-1]):
        part = []
        for q in L:
            while len(part) > 1 and (part[-1][0] - part[-2][0]) * (q[1] - part[-2][1]) - (part[-1][1] - part[-2][1]) * (q[0] - part[-2][0]) <= 0:
                part.pop()
            part.append(q)
        out += part[:-1]
    return out


def full(P, x, y, h, roll, look, own, ramp, double=True, tilt=0.0, detail=True, line=0.022):
    """A cup that stands or hovers with its drink in it. tilt: how far the drink leans."""
    C = Cup(x, y, h, roll, look)
    glow, ink = ramp[4], INK
    from .things import SOFT
    if SOFT.get():
        line, ink = 0.0045, EDGE
    if double:
        D = Cup(x - 0.15 * h * C.up[0], y - 0.15 * h * C.up[1], h * 1.015, roll, look)
        P.append(([_hull(C.side(line) + D.side(line))], ink))
        C.draw(P, own, glow, 0, True, False)
        _shell(P, D, own, detail)
    else:
        C.draw(P, own, glow, line, True, detail, ink)
    z = 0.085                                                                 # the drink, a little below the rim
    top = lambda q, n=48: [(a + 0, b + tilt * q * h * 0.352 * math.cos(TAU * i / n)) for i in range(n) for a, b in [C.at(TAU * i / n, 0.348 * q, z)]]
    clip = C.ring(0.352)
    for q, c in ((1.0, ramp[1]), (0.93, ramp[2]), (0.80, ramp[3])):
        R = _clip(top(q), clip)
        if R:
            P.append((R, c))
    for a0, a1, q0, q1, c in ((2.35, 3.05, 0.86, 0.70, ramp[5]), (2.5, 2.85, 0.82, 0.74, ramp[6]), (5.6, 6.1, 0.72, 0.62, ramp[4])):
        n = 10
        R = _clip([C.at(a0 + (a1 - a0) * i / n, 0.348 * q0, z) for i in range(n + 1)] + [C.at(a1 - (a1 - a0) * i / n, 0.348 * (q1 + (q0 - q1) * abs(2 * i / n - 1) ** 2), z) for i in range(n + 1)], clip)
        if R:
            P.append((R, c))


def _shell(P, D, own, detail=True):
    """The outer one of two cups: only its front, the other stands in it."""
    front = [D.at(math.pi * (1 + i / 30), D.TOP, 0.0) for i in range(31)]
    P.append(([front + [D.at(math.pi * (2 - i / 30), D.TOP + 0.004, -0.020) for i in range(31)]], "#7B7E90"))      # the shade between them
    g = random.Random(own + 5)
    D.wall(P, [(0.243, 0.925), (D.FOOT, 1.0)], -0.03, 20)
    D.wall(P, [(D.NECK, 0.165), (0.243, 0.925)], 0.0, 26)
    P.append(([[D.at(math.pi * (1 + i / 24), 0.2445, 0.918) for i in range(25)] + [D.at(math.pi * (2 - i / 24), 0.2435, 0.930) for i in range(25)]], FOAM[1]))
    D.wall(P, [(D.NECK, 0.160), (D.NECK - 0.002, 0.205)], -0.20, 20)
    D.wall(P, [(D.TOP, 0.0), (D.BAND, 0.165)], 0.03, 26)
    P.append(([[D.at(math.pi * (1 + i / 24), D.BAND + 0.001, 0.153) for i in range(25)] + [D.at(math.pi * (2 - i / 24), D.BAND, 0.168) for i in range(25)]], FOAM[1]))
    P.append(([front + [D.at(math.pi * (2 - i / 30), D.TOP, 0.013) for i in range(31)]], FOAM[5]))
    if detail:
        for _ in range(170):
            w, z = math.pi * (1 + g.uniform(0.03, 0.97)), g.uniform(0.03, 0.98)
            if 0.145 < z < 0.21 or z > 0.90:
                continue
            r = D.TOP + (D.BAND - D.TOP) * z / 0.165 if z < 0.15 else D.NECK + (0.243 - D.NECK) * (z - 0.165) / 0.76
            q, v = g.uniform(0.007, 0.013), g.choice((-0.055, -0.04, 0.05, 0.07))
            P.append(([[D.at(w + q / r * math.cos(TAU * i / 6 + v), r + 0.0005, z + q * math.sin(TAU * i / 6 + v)) for i in range(6)]], _at(FOAM, D.lit(w, v))))


def _clip(a, b):
    import pyclipper as pc
    c = pc.Pyclipper()
    try:
        c.AddPath([(int(x * 256), int(y * 256)) for x, y in a], pc.PT_SUBJECT, True)
        c.AddPath([(int(x * 256), int(y * 256)) for x, y in b], pc.PT_CLIP, True)
    except pc.ClipperException:
        return []
    return [[(x / 256, y / 256) for x, y in q] for q in c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO)]


# ---------------------------------------------------------------- the syrup
@functools.lru_cache(maxsize=8)
def _lut(kind):
    C = np.array([hex_to_rgb(c) for c in RAMP[kind]], np.float32)
    x = np.linspace(0, len(C) - 1, 256)
    return np.stack([np.interp(x, np.arange(len(C)), C[:, i]) for i in range(3)], 1).astype(np.uint8)


class Syrup:
    """W, H: the page. lines: [(outlines of a line of letters, how high it is)] from the top to the bottom. fine: points on the short side of the page."""

    def __init__(o, W, H, d, fine=760):
        from .anim import opencv
        cv = o.cv = opencv()
        o.W, o.H, o.m, o.d = W, H, min(W, H), d
        g = random.Random(f"syrup{d['own']}")
        k = o.k = fine / o.m
        o.w, o.h = math.ceil(W * k), math.ceil(H * k)
        o.kind, o.dir = d["colour"], d["dir"]
        L = sorted(d["lines"], key=lambda q: min(y for r in q[0] for _x, y in r))
        hs = [min(max(y for r in F for _x, y in r) / SC - min(y for r in F for _x, y in r) / SC, 0.42 * o.m) for F, _h in L]
        o.size = o.u = max(0.10 * o.m, float(np.mean(hs))) * k                # a letter's height, in points
        o.L, o.x1 = [], None
        far = {"short": 0.55, "middle": 1.0, "long": 1.75}[d["far"]]
        fat = o.fat = {"fat": 1, "huge": 2}.get(d.get("blobs"), 0)
        for no, (F, _h) in enumerate(L):
            ink = np.zeros((o.h, o.w), np.uint8)
            cv.fillPoly(ink, [np.round(np.array(r, float) / SC * k * 16).astype(np.int32) for r in F], 1, cv.LINE_8, 4)
            if not ink.any():
                continue
            u = hs[no] * k
            fat = min(o.fat, 1) if hs[no] < 0.80 * max(hs) else o.fat      # (a small line would drown in it)
            q = max(1, round(0.020 * u))
            wide_ = cv.dilate(ink, cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * q + 1, 2 * q + 1)))
            D, N = np.zeros((o.h, o.w), np.float32), np.zeros((o.h, o.w), np.float32)      # how far below a surface that looks up, and the how manieth it is
            run, n = np.zeros(o.w, np.float32), np.zeros(o.w, np.float32)
            for y in range(o.h):
                on = wide_[y] > 0
                n += on & (run == 0)
                run = np.where(on, run + 1, 0)
                D[y], N[y] = run, n
            has = wide_.any(0)
            top = np.where(has, wide_.argmax(0), o.h).astype(np.float32)
            low = np.where(has, o.h - 1 - wide_[::-1].argmax(0), 0).astype(np.float32)
            xs = np.nonzero(has)[0]
            if o.x1 is None:                                                  # where it lands
                want = d.get("land") or W * (0.5 + 0.10 * o.dir * g.uniform(0.2, 1.0))
                s = cv.GaussianBlur(top[None], (0, 0), 0.05 * u)[0]
                o.x1 = float(min(xs, key=lambda x: s[x] + 0.55 * abs(x - want * k)))
                o.y1 = float(s[int(o.x1)])
            lo, hi, x, drips = xs[0], xs[-1], xs[0] + g.uniform(0.04, 0.12) * u, []
            if fat:                                                           # heavy ones: few, each of its own size, with room between them to read the word
                x, last, big = xs[0] + g.uniform(0.10, 0.22) * u, 0.0, g.random() < 0.5
                while x < hi - 0.06 * u:
                    near = math.exp(-((x - o.x1) / (0.30 * (hi - lo) + 1)) ** 2)
                    w = u * (g.uniform(0.058, 0.088) if fat == 1 else g.uniform(0.088, 0.132)) * (1 + 0.15 * near) if big else u * (g.uniform(0.030, 0.050) if fat == 1 else g.uniform(0.042, 0.066))
                    a, b = max(lo, int(x - 1.2 * w)), min(hi, int(x + 1.2 * w))
                    if has[int(x)] and b > a and np.ptp(top[a:b + 1]) < 0.30 * u:
                        tall = low[int(x)] - top[int(x)]
                        if big and g.random() < 0.34 + 0.30 * near:
                            long = tall + u * g.uniform(0.12, 0.42) * far
                        else:
                            long = tall * g.uniform(0.34, 0.66 if big else 0.52) * min(1.25, 0.55 + 0.45 * far)
                        drips.append((x, top[int(x)], max(long, 3.2 * w), w, g.random(), g.uniform(-1, 1), g.uniform(0.75, 1.1)))
                        last, big = w, not big if g.random() < 0.8 else big
                        x += 1.6 * last + u * (g.uniform(0.10, 0.26) if fat == 1 else g.uniform(0.14, 0.34)) + 0.8 * w
                    else:
                        x += 0.05 * u
                x = hi
            while x < hi - 0.03 * u:
                i = int(x)
                if has[i] and np.ptp(top[max(lo, i - 3):i + 4]) < 0.25 * u:
                    near = math.exp(-((x - o.x1) / (0.30 * (hi - lo) + 1)) ** 2)
                    tall = low[i] - top[i]
                    r = g.random()
                    if r < 0.30 + 0.20 * near:                                # over its foot and on
                        long = tall + u * g.uniform(0.06, 0.40) * far
                    else:
                        long = tall * g.uniform(0.24, 0.62) * min(1.25, 0.55 + 0.45 * far)
                    drips.append((x, top[i], long, u * g.uniform(0.020, 0.036) * (1 + 0.45 * near), g.random(), g.uniform(-1, 1), g.uniform(0.75, 1.25)))
                x += u * g.uniform(0.13, 0.36) * (1.0 if far > 0.6 else 1.2)
            X = np.arange(o.w, dtype=np.float32)
            wave = sum(a * np.sin(X / u * f + g.uniform(0, 6)) for a, f in (((0.45, 9.0), (0.35, 17.0), (0.25, 31.0)) if not fat else ((0.65, 5.5), (0.40, 10.0), (0.12, 19.0))))
            under = np.zeros(o.w, np.float32)                                 # on what lies lower there is some only where a drop runs past
            for q in drips:
                if q[2] > 0.45 * u:
                    under = np.maximum(under, np.exp(-((X - q[0]) / (0.13 * u + 1.3 * fat * q[3])) ** 4))
            o.L.append(dict(fat_=fat, under=under, u=u, fat=wide_, ink=ink, D=D, N=N, top=top, drips=drips, wave=wave, x0=lo, x1=hi))
        n = np.random.default_rng(g.getrandbits(30))
        q = n.random((o.h // 60 + 3, max(4, int(o.w / (0.060 * o.u))) + 2)).astype(np.float32)      # it runs in folds
        o.folds = cv.GaussianBlur(cv.resize(q, (o.w, o.h), interpolation=cv.INTER_CUBIC), (0, 0), 0.012 * o.u) - 0.5
        o.near = np.zeros((o.h, o.w), np.uint8)
        for q in o.L:
            o.near |= q["fat"]
        o.seed = g.random()
        o.up = 0.0
        if d["cup"]:
            o.place(g)

    # ---- the cup
    def place(o, g):
        m, x1, y1 = o.m, o.x1 / o.k, o.y1 / o.k
        o.ch = min(0.38 * m, max(0.27 * m, 0.95 * (y1 + 0.02 * m)))
        o.roll = o.dir * math.radians(g.uniform(110, 118))
        if o.d.get("real"):                                                   # as a hand would tip it: a little past level
            o.ch, o.roll = (0.78 if o.d.get("calm") else 0.84) * o.ch, o.roll * 0.92
        C = Cup(0, 0, o.ch, o.roll, LOOK)
        lx, ly, _w = C.lip()
        if o.d.get("calm"):                                                   # high enough to see it fall
            y = max(0.015 * m - min(q[1] for q in C.side(0.03)), y1 - 0.17 * m - ly)
            o.cx, o.cy = x1 - o.dir * 0.055 * m - lx, min(y, y1 - 0.075 * m - ly)
            return
        y = max(0.02 * m - min(q[1] for q in C.side(0.03)), y1 - 0.13 * m - ly)      # its lip a little above the letters, all of it on the page
        o.cx, o.cy = x1 - o.dir * 0.035 * m - lx, min(y, y1 - 0.05 * m - ly)

    def cup(o, s):
        """The cup at this moment."""
        e = s["tip"]
        up = s["gone"]
        x, y = o.cx, o.cy
        return Cup(x - o.dir * 0.10 * o.m * (1 - e) - o.dir * 0.05 * o.m * up, y - 0.86 * o.ch * (1 - e) ** 1.3 - up * (1.5 * o.ch + y), o.ch, o.roll * (0.06 + 0.94 * e) + s["rock"], LOOK)

    def riding(o, C, Z, k, t, secs):
        """The cup when it hovers with the word: where the page of the letters has gone (Z, in points; k of them for a unit), as large as it is there, leaning as it leans."""
        cx, cy = o.cx * k, (o.cy + 0.30 * o.ch) * k

        def go(x, y):
            q = Z @ np.array([x, y, 1.0])
            return np.array([q[0] / q[2], q[1] / q[2]])
        e = 0.02 * o.m * k
        c = go(cx, cy)
        a, b = (go(cx + e, cy) - go(cx - e, cy)) / (2 * e), (go(cx, cy + e) - go(cx, cy - e)) / (2 * e)
        big = min(1.35, max(0.75, math.sqrt(abs(a[0] * b[1] - a[1] * b[0]))))
        lean = max(-0.35, min(0.35, math.atan2(a[1] - b[0], a[0] + b[1])))
        x, y = C.x - o.cx, C.y - o.cy - 0.30 * o.ch
        u = TAU * max(1, round(secs / 4)) * (t or 0.0)                         # and a little by itself, for nothing holds it
        x, y = big * (x * math.cos(lean) - y * math.sin(lean)), big * (x * math.sin(lean) + y * math.cos(lean))
        return Cup(c[0] / k + x + 0.004 * o.m * math.sin(u + 1.0), c[1] / k + y + 0.007 * o.m * math.sin(u), C.h * big, C.roll + lean + 0.018 * math.sin(u + 2.0), LOOK)

    def state(o, t, secs, show):
        """What happens at t (0..1). Pictures are taken where most of it is there: at 0."""
        rest = dict(tip=1.0, gone=0.0, rock=0.0, flow=1.0, head=1.0, tail=0.0, spread=1.6, run=1.0, drain=0.0, t=None)
        if t is None:
            return rest
        turns = max(1, round(secs / 5))
        s = dict(rest, t=t, secs=secs, rock=0.030 * math.sin(TAU * turns * t) * o.dir)
        if show == "steady":
            return s
        u = (t + 0.52) % 1.0                                                  # tips over, pours, runs off; at the start it is in the midst of it
        s["gone"] = 1 - ease(u / 0.10) if u < 0.5 else ease((u - 0.76) / 0.10)
        s["tip"] = ease((u - 0.07) / 0.11) * (1 - ease((u - 0.62) / 0.10))
        s["full"] = u < 0.5
        s["flow"] = ease((u - 0.145) / 0.05) * (1 - ease((u - 0.62) / 0.055))
        s["head"] = min(1.0, max(0.0, (u - 0.15) / 0.045)) ** 1.6
        s["tail"] = min(1.0, max(0.0, (u - 0.655) / 0.045)) ** 1.6 if u > 0.5 else 0.0
        s["spread"] = 1.6 * min(1.0, max(0.0, (u - 0.19) / 0.36)) ** 0.75
        s["run"] = ease((u - 0.24) / 0.42)
        s["drain"] = max(0.0, (u - 0.70) / 0.27) ** 1.5
        return s

    def held(o, a, t, secs):
        """How it stands for a word that lands and leaves (the moves that slam): a from 0 (nothing) to 1."""
        s = o.state(0.0, secs, "steady")
        s.update(t=t, full=a < 0.5, gone=1 - ease(a / 0.25), tip=ease((a - 0.12) / 0.25), flow=ease((a - 0.30) / 0.10), head=min(1.0, max(0.0, (a - 0.30) / 0.08)), spread=1.6 * max(0.0, (a - 0.36) / 0.50), run=ease((a - 0.42) / 0.58))
        return s

    # ---- the field
    def stream(o, s, lip):
        """The outline of what falls, from the opening of the cup to the letters."""
        (xa, ya), (xb, yb) = lip[-1]
        x0, y0, half = (xa + xb) / 2, (ya + yb) / 2, max(0.022 * o.m * o.k, math.dist(lip[-1][0], lip[-1][1]) / 2)
        x1, y1 = o.x1, o.y1 + 0.05 * o.u
        a, b, t = s["tail"], s["head"], s["t"] or 0.0
        if y1 - y0 < 4 or s["flow"] <= 0.01 or b - a < 0.03:
            return None
        A, B, n = [], [], 34
        if a <= 0:
            f = s["flow"] ** 0.5
            for p, q in lip[:-1]:
                mx = (p[0] + q[0]) / 2
                A.append((mx + (p[0] - mx) * f, p[1]))
                B.append((mx + (q[0] - mx) * f, q[1]))
        wob = max(1, round(s.get("secs", 6) * 1.4))
        thin = (0.056, 0.095, 0.135)[o.fat] * o.u + 0.006 * o.m * o.k
        half = max(half, 0.8 * thin) if o.fat and not o.d.get("real") else min(half, thin) if o.d.get("real") else half
        for i in range(n + 1):
            q = a + (b - a) * i / n
            v = q ** 1.5
            x, y = x0 + (x1 - x0) * (1 - (1 - q) ** 2) ** 1.25, y0 + (y1 - y0) * v
            c = 1 - min(1.0, v * 1.9)
            w = thin + (half - thin) * c * c * (3 - 2 * c)
            w *= s["flow"] ** 0.6 * (1 + (0.09 * math.sin(11 * v - TAU * wob * t) + 0.05 * math.sin(19 * v - TAU * 2 * wob * t + 1)) * min(1.0, 3 * v))
            x += 0.005 * o.m * o.k * math.sin(5 * v - TAU * max(1, wob // 2) * t) * min(1.0, 3 * v) * (1 - v)
            if a > 0:
                w *= min(1.0, 0.35 + 5 * (q - a))
            if b < 1:
                w *= min(1.0, 0.45 + 6 * (b - q))
            A.append((x - w, y))
            B.append((x + w, y))
        return A + B[::-1]

    def rope(o, s, lip):
        """What falls, as thick syrup does: a sheet over the lip that draws together to a smooth rope, faster and thinner on its way, and broadens again where it lies down."""
        a, b, t = s["tail"], s["head"], s["t"] or 0.0
        (xa, ya), (xb, yb) = lip[-1]
        x0, y0, w0 = (xa + xb) / 2, (ya + yb) / 2, math.dist(lip[-1][0], lip[-1][1]) / 2
        x1, y1 = o.x1, o.y1 + 0.02 * o.u
        if y1 - y0 < 4 or s["flow"] <= 0.01 or b - a < 0.02:
            return None
        n, A, B = 60, [], []
        if a <= 0:
            for p, q in lip[:-1]:
                A.append(p)
                B.append(q)
        thin = (0.030, 0.046, 0.062)[o.fat] * o.u + 0.004 * o.m * o.k
        thin = min(thin, (0.85, 0.95, 1.15)[o.fat] * w0)
        turns = max(1, round(s.get("secs", 6) / 3))
        fall = (y1 - y0) / o.u
        for i in range(n + 1):
            q = a + (b - a) * i / n
            y = y0 + (y1 - y0) * (0.35 * q + 0.65 * q * q)                    # slow over the edge, then faster
            x = x0 + (x1 - x0) * (1 - (1 - q) ** 2.2)                         # it leaves the way the wall of the cup points, and then hangs straight
            x += 0.010 * o.u * math.sin(TAU * turns * t + 2.2 * q) * q * (1 - q) * 4
            w = thin + (w0 * 0.96 - thin) * math.exp(-(q / 0.26) ** 1.4)
            w *= 1 + 0.045 * math.sin(TAU * (2.0 * q - turns * 2 * t)) * min(1.0, 4 * q) * (1 - q)
            w *= s["flow"] ** 0.5
            if b >= 1:                                                        # it lies down on what is there already
                w += 1.5 * thin * math.exp(-(1 - q) * fall / 0.085)
            else:                                                             # its first drop, heavy and round
                e = (b - q) * (y1 - y0) / thin
                w *= 1 + 0.75 * math.exp(-((e - 1.7) / 1.5) ** 2)
                w *= math.sqrt(max(0.0, 1 - max(0.0, 1 - e / 1.6) ** 2))
            if a > 0:                                                         # and its end a thread
                w *= min(1.0, 0.16 + 1.5 * (q - a) / max(0.05, b - a))
            A.append((x - w, y))
            B.append((x + w, y))
        return A + B[::-1]

    def dripping(o, M, fill, s, q, u, L, there, no):
        """One drip and its life: a lump runs down in it, its end swells, sinks and draws a thread, the thread tears, the drop falls, and what is left springs back.
        In a picture every one of them is at another moment of it."""
        cv, t = o.cv, s["t"]
        x, y, long, w, own, side, fast = q
        secs = s.get("secs", 6)
        n = max(1, round(secs / 3.6 * fast)) if t is not None else 1
        p = ((t or 0.0) * n + own * 7.31) % 1.0
        T = secs / n if t is not None else 3.4                                # how long one round of it takes
        over = long > 0.9 * u                                                 # past the foot of the letters it hangs free; on their fronts it runs
        y0, drain = y, s["drain"]
        if drain > 0:
            y0 += drain * 1.6 * u * fast
            L += drain * 1.1 * u * fast * there
        if there < 0.05 or L < 0.5 * w:
            return
        A, B, C = 0.52, 0.76, 1.0                                             # it gathers until A, stretches until B, and springs back
        free = there > 0.6 and drain < 0.25                                   # (only once it has run down does it let go)
        sure = ease((there - 0.6) / 0.3) * ease((0.25 - drain) / 0.10)             # (nothing comes or goes at a stroke)
        reach = min(0.70 * u, 6.0 * w) * (1.0 if over else 0.75) * (0.2 + 0.8 * sure)
        base, much = 0.80 * L, 0.0                                            # how far its end hangs, and how far it has been drawn out from there
        bulb, neck, lump = 1.12 * w, 0.72 * w, None
        if p < A:
            e = ease(p / A)
            base += 0.20 * L * e
            bulb *= 0.92 + 0.36 * e
            lump = (0.05 + 0.95 * (p / A) ** 1.4, 0.42 * w * math.sin(math.pi * min(1.0, p / A)) ** 0.7)
        elif free and p < B:
            e = (p - A) / (B - A)
            base = L
            much = reach * (0.18 * e + 0.82 * e ** 2.6)
            bulb *= 1.28
            neck *= 1 - 0.93 * ease(e) ** 0.8
        elif free:
            v = (p - B) * T
            back = math.exp(-v / 0.16) * math.cos(7.0 * v)
            base = 0.80 * L + (0.20 * L) * math.exp(-v / 0.5) + 0.45 * reach * back * (v < 0.30 or back > 0)
            bulb *= 0.62 + 0.30 * ease(v / 0.7)
            neck *= 0.30 + 0.70 * ease(v / 0.45)
        else:
            base = L * (1.0 - 0.20 * ease((p - A) / (C - A)))
            bulb *= 1.28 - 0.36 * ease((p - A) / (C - A))
        end = y0 + base + much - bulb                                         # the middle of its round end
        end = max(y0 + 0.25 * w, end)
        x2 = x + 0.25 * side * w
        P, Q, m = [], [], 40
        tall = max(1e-6, end - y0)
        for i in range(m + 1):
            f = i / m
            yy = y0 + tall * f
            a, b = (yy - y0) / w, (end - yy) / bulb
            thick = 0.78 * w                                                  # of what runs down; from where it is drawn out it gets thinner and thinner
            if much > 0 or p >= B:
                k = min(1.0, max(0.0, (yy - y0 - 0.55 * base) / max(1.0, 0.45 * base + much)))
                thick = thick + (neck - thick) * ease(k * 1.25)
            hw = thick + (0.95 * w * math.exp(-(a / 0.95) ** 2) if drain <= 0 else -0.30 * w * math.exp(-(a / 1.2) ** 2))
            if lump:
                hw += lump[1] * math.exp(-((yy - y0 - lump[0] * tall) / (1.5 * w)) ** 2)
            hw += max(0.0, bulb * 0.985 - thick) * math.exp(-(b / (1.0 + 0.9 * min(1.0, much / (2 * w)))) ** 2)
            xx = x + (x2 - x) * f
            P.append((xx - hw, yy))
            Q.append((xx + hw, yy))
        fill(P + Q[::-1])
        dot = lambda cx, cy, rx, ry: cv.ellipse(M, (round(cx * 16), round(cy * 16)), (max(1, round(rx * 16)), max(1, round(ry * 16))), 0, 0, 360, 1, -1, cv.LINE_8, 4)
        dot(x2, end, bulb, bulb)
        if free and p >= B:                                                   # the drop on its way
            v = (p - B) * T
            speed = 0.95 * o.h * (1.0 if over else 0.42)
            fall = 0.9 * u * v * (1.0 if over else 0.6) + speed * v * v
            r0 = 1.12 * 1.28 * w * (0.95 - 0.07 * min(1.0, 4 * v)) * sure
            yy = y0 + L + reach - 1.12 * 1.28 * w + fall
            stop = o.h + 4 * w
            if no + 1 < len(o.L):                                             # it goes into what lies on the line below
                q = o.L[no + 1]
                i = min(o.w - 1, max(0, int(x2)))
                if q["top"][i] < o.h and q["top"][i] > y0 + L + reach - 0.5 * w:      # (unless it hangs past that already)
                    stop = float(q["top"][i]) + 0.4 * w
            long_ = 1 + min(0.55, 0.9 * fall / u) * math.exp(-3.0 * v) + (0.0 if over else 0.25)      # drawn out behind at first, then round
            long_ = 1 + (long_ - 1) * min(1.0, max(0.0, (stop - yy) / (3.0 * r0 + 1)))                 # (it goes in round)
            if yy < stop and r0 > 1:
                k = 26
                L_ = []
                for i in range(k):
                    a = TAU * i / k
                    c, z = math.cos(a), math.sin(a)
                    up = max(0.0, -z)
                    L_.append((x2 + r0 * c * (1 - 0.55 * (long_ - 1) * up * up), yy + r0 * z * (1 + (long_ - 1) * 1.9 * up * up)))
                fill(L_)
            if v < 0.9:                                                       # and what the thread leaves behind: a bead or two that follow it
                for j, (k, z) in enumerate(((0.30, 0.55), (0.20, 0.30))):
                    y3 = y0 + L + reach * z + 0.55 * u * v * (0.6 + z) + speed * v * v * 0.92
                    if y3 < min(stop, yy - 1.2 * r0) and y3 > end + bulb:
                        dot(x2, y3, k * r0, 1.25 * k * r0)

    def field(o, s, lip=None):
        """(where it is, how light it is) on a small page. lip: where it leaves the cup, on this page."""
        cv, U, calm = o.cv, o.u, o.d.get("calm")
        M = np.zeros((o.h, o.w), np.uint8)
        t = s["t"]
        X = np.arange(o.w, dtype=np.float32)
        fill = lambda P: cv.fillPoly(M, [np.round(np.array(P) * 16).astype(np.int32)], 1, cv.LINE_8, 4)
        for no, q in enumerate(o.L):
            u, late = q["u"], 0.22 * no
            wide = max(40.0, q["x1"] - q["x0"])
            e = np.clip((s["spread"] - late * 1.4 - np.abs(X - o.x1) / (0.62 * wide)) / 0.30, 0, 1)
            e = e * e * (3 - 2 * e)
            if o.fat:                                                         # its front is a thick round lip, not a thin tongue
                z = np.clip((s["spread"] - late * 1.4 - np.abs(X - o.x1) / (0.62 * wide)) / 0.11, 0, 1)
                e = np.sqrt(np.maximum(0.0, 1 - (1 - z) ** 2)).astype(np.float32)
            F_ = q["fat_"]
            swing = 0.0 if t is None else 0.020 * np.sin(X / u * 7 + TAU * t * max(1, round(s.get("secs", 6) / 3)))
            deep = u * ((0.105, 0.150, 0.190)[F_] + (0.042, 0.055, 0.070)[F_] * q["wave"] + swing + 0.12 * np.exp(-((X - o.x1) / ((0.20, 0.28, 0.36)[o.fat] * u)) ** 2) * (no == 0)) * e * (0.70 if o.fat and o.d.get("clear") and not calm else 0.62 if o.d.get("clear") and o.fat else 0.72 if calm and o.fat else 1.0)
            gone = s["drain"] * (1.15 * u) - 0.02 * u
            on = (q["fat"] > 0) & (q["D"] < deep[None] * np.where(q["N"] > 1, 0.55 * q["under"][None], 1.0))
            if s["drain"] > 0:
                on &= q["D"] > gone * (0.7 + 0.3 * q["wave"][None])
            if calm:                                                          # it stands thick on their upper edges and has no thorns
                ball = lambda z: cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * max(1, round(z * u)) + 1,) * 2)
                on = cv.morphologyEx(on.astype(np.uint8), cv.MORPH_OPEN, ball((0.020, 0.030, 0.038)[F_]))
                on = cv.dilate(on, ball((0.012, 0.020, 0.028)[F_])) > 0
            M |= on.astype(np.uint8)
            for x, y, long, w, own, side, fast in q["drips"]:
                g = float(e[min(o.w - 1, int(x))])
                r = min(1.0, max(0.0, (s["run"] - late * 0.6) * (0.75 + 0.5 * own))) if t is not None and s["run"] < 1 else 1.0
                L = long * r * g
                y0 = y
                drop = None
                if o.d.get("drip"):
                    o.dripping(M, fill, s, (x, y, long, w, own, side, fast), u, L, r * g, no)
                    continue
                if t is not None:                                             # it hangs, swells, and lets a drop go now and then
                    n = max(1, round(s.get("secs", 6) / 4.5 * fast))
                    p = (t * n + own) % 1.0
                    if long > 0.9 * u:
                        L *= 1 + 0.09 * ease(p / 0.72) * (1 - ease((p - 0.72) / 0.10))
                        if p > 0.74 and s["drain"] < 0.2 and r > 0.8 and g > 0.8 and L > 0:
                            f = (p - 0.74) / 0.26 * (s.get("secs", 6) / n * 0.26)
                            drop = y + long * 1.06 + 1.9 * o.h * f * f
                    else:
                        L *= 1 + 0.05 * math.sin(TAU * (t * n + own))
                    if s["drain"] > 0:
                        y0 += s["drain"] * 1.6 * u * fast
                        L += s["drain"] * 1.1 * u * fast * r
                if L < 0.6 * w or g < 0.05:
                    continue
                y2 = y + L
                if y2 - y0 < w:
                    continue
                x2 = x + 0.25 * side * w
                bulb = w * (1.30 + 0.10 * (own > 0.5))
                if o.fat:                                                     # it sags: broad where it leaves the letters, narrow, and a heavy round end
                    full = min(1.0, L / (4.5 * w))
                    A, B, n_ = [], [], 26
                    end = max(y0 + 0.2 * w, y2 - bulb)
                    for i in range(n_ + 1):
                        f = i / n_
                        yy = y0 + (end - y0) * f
                        a_, b_ = (yy - y0) / w, (end - yy) / w
                        hw = w * (0.74 + (0.95 * math.exp(-(a_ / 0.95) ** 2) if y0 == y else -0.30 * math.exp(-(a_ / 1.2) ** 2)) + (bulb / w * 0.985 - 0.74) * math.exp(-(b_ / (1.15 + 0.5 * full)) ** 2))
                        xx = x + (x2 - x) * f
                        A.append((xx - hw, yy))
                        B.append((xx + hw, yy))
                    fill(A + B[::-1])
                    cv.circle(M, (round(x2 * 16), round(end * 16)), round(bulb * 16), 1, -1, cv.LINE_8, 4)
                    if drop is not None and drop < o.h + 3 * w:
                        cv.ellipse(M, (round(x2 * 16), round(drop * 16)), (round(w * 1.02 * 16), round(w * 1.30 * 16)), 0, 0, 360, 1, -1, cv.LINE_8, 4)
                    continue
                neck = w * (0.80 if y0 == y else 0.62)
                fill([(x - 1.9 * w * (y0 == y) - 0.4 * w, y0 + 0.4 * w), (x - neck, y0 + min(2.6 * w, 0.4 * (y2 - y0))), (x2 - neck * 0.92, y2 - 1.8 * bulb), (x2 - bulb * 0.96, y2 - 0.45 * bulb),
                      (x2 + bulb * 0.96, y2 - 0.45 * bulb), (x2 + neck * 0.92, y2 - 1.8 * bulb), (x + neck, y0 + min(2.6 * w, 0.4 * (y2 - y0))), (x + 1.9 * w * (y0 == y) + 0.4 * w, y0 + 0.4 * w)])
                cv.circle(M, (round(x2 * 16), round((y2 - 0.30 * bulb) * 16)), round(bulb * 16), 1, -1, cv.LINE_8, 4)
                if drop is not None and drop < o.h + 3 * w:
                    cv.ellipse(M, (round(x2 * 16), round(drop * 16)), (round(w * 1.02 * 16), round(w * 1.40 * 16)), 0, 0, 360, 1, -1, cv.LINE_8, 4)
        if s.get("pool"):
            fill(s["pool"])
        fall_ = None
        if lip:
            P = o.rope(s, lip) if calm else o.stream(s, lip)
            if P and calm:
                fall_ = np.zeros((o.h, o.w), np.uint8)
                cv.fillPoly(fall_, [np.round(np.array(P) * 16).astype(np.int32)], 1, cv.LINE_8, 4)
                M |= fall_
                if s["head"] >= 1:                                            # a mound where it lies down, that flows apart again once nothing comes any more
                    live = s["flow"] * (1 - s["tail"])
                    r = (0.105, 0.150, 0.190)[o.fat] * U * (0.35 + 0.65 * live)
                    cv.ellipse(M, (round(o.x1 * 16), round((o.y1 + 0.050 * U) * 16)), (round(1.75 * r * 16), round(0.48 * r * 16)), 0, 0, 360, 1, -1, cv.LINE_8, 4)
            elif P:
                fill(P)
                if s["head"] >= 1 and s["tail"] <= 0:                         # it heaps up where it lands
                    r = (0.115, 0.165, 0.215)[o.fat] * U * s["flow"]
                    cv.ellipse(M, (round(o.x1 * 16), round((o.y1 + 0.055 * U) * 16)), (round(1.55 * r * 16), round(0.72 * r * 16)), 0, 0, 360, 1, -1, cv.LINE_8, 4)
                    if o.fat and not calm and t is not None and s["flow"] > 0.5:           # and it splashes
                        n_ = max(1, round(s.get("secs", 6) * 1.1))
                        for i in range(9):
                            h_ = lambda q: (math.sin(i * 12.9898 + q * 78.233 + o.seed * 9) * 43758.5453) % 1.0
                            p = (t * n_ + h_(1)) % 1.0
                            sx = (-1 if i % 2 else 1) * (0.25 + 0.75 * h_(2))
                            f = p * (0.75 + 0.5 * h_(3))
                            q_ = U * (0.016 + 0.026 * h_(4)) * (1 - 0.5 * p) * min(1.0, 8 * p) * min(1.0, 6 * (1 - p))
                            if q_ > 1:
                                cv.circle(M, (round((o.x1 + sx * U * (0.10 + 0.95 * f)) * 16), round((o.y1 - U * ((0.9 + 0.5 * h_(5)) * f - 1.75 * f * f)) * 16)), round(q_ * 16), 1, -1, cv.LINE_8, 4)
        r = max(1, round(((0.020, 0.032, 0.040) if calm else (0.017, 0.030, 0.040))[o.fat] * U))
        if calm and fall_ is not None:                                        # (what falls stays a clean line: only what lies on the letters runs together)
            lies = cv.morphologyEx(M, cv.MORPH_CLOSE, cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
            z = min(o.h, max(0, int(o.y1 - 0.05 * U)))
            M[z:] = lies[z:]
        else:
            M = cv.morphologyEx(M, cv.MORPH_CLOSE, cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        S = cv.GaussianBlur(M.astype(np.float32), (0, 0), max(0.9, (0.0125, 0.017, 0.022)[o.fat] * U))
        solid = (S > 0.5).astype(np.uint8)
        d = cv.distanceTransform(solid, cv.DIST_L2, 5)
        R = (0.052, 0.082, 0.115)[o.fat] * U
        q = np.clip(d / R, 0, 1)
        high = R * np.sqrt(np.maximum(0.0, 1 - (1 - q) ** 2)) * 0.95 + 0.35 * cv.GaussianBlur(np.minimum(d, 2.2 * R), (0, 0), 0.03 * U)
        folds = o.folds
        if t is not None:                                                     # the folds wander down with it
            n = max(1, round(s.get("secs", 6) / 6))
            a = (t * n) % 1.0
            b = (a + 0.5) % 1.0
            down = lambda v: cv.warpAffine(folds, np.float32([[1, 0, 0], [0, 1, (v - 0.5) * 0.5 * U]]), (o.w, o.h), borderMode=cv.BORDER_REFLECT)
            k = 0.5 - 0.5 * math.cos(TAU * a)
            folds = (down(a) * k + down(b) * (1 - k)) / math.hypot(k, 1 - k)
        amp = (0.115, 0.085, 0.075)[o.fat]
        if calm:                                                              # calm: long soft lights in place of many small ones, none on what falls
            amp = amp * 0.42
            if fall_ is not None:
                amp = amp * (1 - np.clip(1.6 * cv.GaussianBlur(cv.dilate(fall_, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.030 * U), 0, 1))
                if s["head"] >= 1:                                            # rings run out from where it lies down, one after the other
                    Y_, X_ = np.mgrid[0:o.h, 0:o.w].astype(np.float32)
                    g_ = np.hypot((X_ - o.x1) / 1.9, Y_ - (o.y1 + 0.03 * U)) / U
                    live = s["flow"] * (1 - s["tail"])
                    n = max(1, round(s.get("secs", 6) * 0.8))
                    high += live * U * (0.050 * np.exp(-(g_ / 0.085) ** 2) + 0.0075 * np.sin(TAU * (g_ / 0.070 - n * (t or 0.0))) * np.exp(-(g_ / 0.16) ** 2) * np.clip(g_ / 0.04, 0, 1)) * np.clip(d / (0.6 * R), 0, 1)
        high += folds * amp * U * np.clip(d / (1.3 * R), 0, 1)
        high = cv.GaussianBlur(high, (0, 0), max(0.8, (0.0085, 0.012, 0.016)[o.fat] * U))
        nx, ny = -cv.Sobel(high, cv.CV_32F, 1, 0, scale=1 / 8), -cv.Sobel(high, cv.CV_32F, 0, 1, scale=1 / 8)
        n = 1 / np.sqrt(nx * nx + ny * ny + 1)
        nx, ny = nx * n, ny * n
        l = LIGHT
        lit = np.maximum(0, nx * l[0] + ny * l[1] + n * l[2])
        thin = 1 - np.clip(d / (0.9 * R), 0, 1)
        v = 0.15 + 0.36 * lit ** 1.5 + 0.10 * thin * np.clip(0.4 + 0.8 * ny, 0, 1)
        half = l + np.array([0, 0, 1.0])
        half = half / np.linalg.norm(half)
        sp = np.maximum(0, nx * half[0] + ny * half[1] + n * half[2])
        v += 0.62 * np.clip((sp ** 46 - 0.18) * 1.7, 0, 1)                    # a lamp, with a clear edge
        back = np.maximum(0, nx * 0.66 + ny * 0.52 + n * 0.54)                # and a softer one from the other side
        v += 0.20 * np.clip((back ** 16 - 0.25) * 1.6, 0, 1)
        near = 0.60 * np.clip((sp ** 46 - 0.18) * 1.7, 0, 1) + 0.34 * np.clip((back ** 16 - 0.25) * 1.6, 0, 1)      # (only its lights, for one that is clear)
        return S, np.clip(v, 0, 1).astype(np.float32), dict(nx=nx.astype(np.float32), ny=ny.astype(np.float32), d=d / R, light=near.astype(np.float32))

    def lip(o, C, s, to=None):
        """What leads out of the cup, on the small page: [(left, right)], from where it lies in the opening to where it lets go of the lip. to: the way there (letters
        turn, the cup does not)."""
        k = o.k
        x, y, _w = C.lip()
        go = to or (lambda p: (p[0] * k, p[1] * k))
        E = C.ring(0.366, 0.0, 180)
        out = []
        for i in range(9):
            q = i / 8
            yy = y - ((0.125 - 0.115 * q) if not o.d.get("real") else (0.048 - 0.024 * q) if o.d.get("calm") else (0.080 - 0.055 * q)) * C.h
            X = [a[0] + (b[0] - a[0]) * (yy - a[1]) / (b[1] - a[1]) for a, b in zip(E, E[1:] + E[:1]) if (a[1] - yy) * (b[1] - yy) < 0]
            if len(X) >= 2:
                out.append((go((min(X), yy)), go((max(X), yy))))
        return out or None

    def basin(o, C, s):
        """(its outline in the opening of the cup, the shade over it on the wall): it is part of the same thick mass that runs out, and swells towards the lip."""
        if not o.d.get("soft") or s["tip"] < 0.45:
            return None, []
        h, t = C.h, s["t"]
        inner = [C.at(TAU * i / 120, 0.349, 0.0) for i in range(120)]
        top, foot = min(q[1] for q in inner), max(q[1] for q in inner)
        if o.d.get("real"):                                                   # what is left runs along the lower wall to the lip, no higher than it has to stand to get over it
            a = ease((s["tip"] - 0.62) / 0.34) * (0.075 + 0.085 * s["flow"]) * (1.0 if s.get("full") or s["flow"] > 0 else 0.0)
        else:
            a = 0.40 + 0.24 * s["flow"]
        a = a if o.d.get("real") else a + (0.97 - a) * (1 - ease((s["tip"] - 0.45) / 0.50)) if s.get("full") else a * ease((s["tip"] - 0.40) / 0.45)
        if a < 0.03:
            return None, []
        x, level = sum(q[0] for q in inner) / len(inner), foot - (foot - top) * a
        slosh = (0.0 if t is None else 0.030 * math.sin(TAU * max(1, round(s.get("secs", 6) / 2.5)) * t)) - 0.10 * o.dir

        def under(dy, arch):
            n = 24
            L = []
            for i in range(n + 1):
                u = i / n * 2 - 1
                L.append((x + u * 0.42 * h, level + dy * h - arch * h * (1 - u * u) + slosh * u * 0.42 * h))
            return _clip(L + [(x + 9 * h, foot + h), (x - 9 * h, foot + h)], inner)
        Q = under(0.0, 0.022)
        if not Q:
            return None, []
        wall = RAMP[o.kind][3]
        if o.d.get("real"):                                                   # level from wall to wall, a line of light where it touches the far one; what runs out lies over it
            ramp = RAMP[o.kind]
            if o.d.get("calm"):                                                # (what runs out begins in its dark front, without an edge of its own)
                return None, [(R, c) for R, c in ((under(-0.016, 0.006), mix(FOAM[0], wall, 0.30)), (under(0.0, 0.006), ramp[4]), (under(0.007, 0.004), ramp[2]), (under(0.020, 0.0), ramp[1])) if R]
            return max(under(0.020, 0.0) or Q, key=len), [(R, c) for R, c in ((under(-0.016, 0.006), mix(FOAM[0], wall, 0.30)), (under(0.0, 0.006), ramp[4]), (under(0.007, 0.004), ramp[2]), (under(0.022, 0.0), mix(ramp[1], ramp[2], 0.6))) if R]
        return max(Q, key=len), [(R, c) for R, c in ((under(-0.050, 0.022), mix(FOAM[1], wall, 0.22)), (under(-0.026, 0.022), mix(FOAM[0], wall, 0.42))) if R]

    def pool(o, C, s):
        """What is seen of it in the cup: level, as it always lies, from the far wall to the lip; it covers the root of what falls."""
        e = ease((s["tip"] - 0.40) / 0.45)
        ramp, h, t = RAMP[o.kind], C.h, s["t"]
        if o.d.get("real"):                                                   # (upright it stands too deep in it to be seen from here)
            return []
        if s.get("full") and s["tip"] < 0.45:                                 # still upright, and full
            rim_, out = C.ring(0.351, 0.0, 60), []
            for q, c in ((1.0, ramp[1]), (0.93, ramp[2]), (0.78, ramp[3])):
                R = _clip([C.at(TAU * i / 48, 0.348 * q, 0.07 * (1 - s["tip"] / 0.45)) for i in range(48)], rim_)
                if R:
                    out.append((R, c))
            if o.d.get("soft"):                                               # it shines there too
                z = 0.07 * (1 - s["tip"] / 0.45)
                for a0, a1, q0, q1, c in ((2.2, 3.2, 0.88, 0.70, ramp[4]), (2.4, 3.0, 0.84, 0.75, ramp[6]), (5.5, 6.2, 0.80, 0.68, ramp[4])):
                    R = _clip([C.at(a0 + (a1 - a0) * i / 14, 0.348 * q0, z) for i in range(15)] + [C.at(a1 - (a1 - a0) * i / 14, 0.348 * (q1 + (q0 - q1) * abs(2 * i / 14 - 1) ** 2), z) for i in range(15)], rim_)
                    if R:
                        out.append((R, c))
            return out
        if e <= 0.02 or o.d.get("soft"):
            return []
        x, y, _w = C.lip()
        inner = [C.at(TAU * i / 90, 0.351, 0.0) for i in range(90)]
        sway = 0.0 if t is None else 0.035 * math.sin(TAU * max(1, round(s.get("secs", 6) / 2.5)) * t)
        top, foot = min(q[1] for q in inner), y
        level = foot - (foot - top) * (0.40 + 0.22 * s["flow"]) * e           # as high as it stands in the opening
        out = []

        def under(dy, arch, c, right=9.0):
            """All of the opening below a level that is a little round, as a round wall makes it."""
            n = 24
            L = [(x + (i / n * 2 - 1) * 0.40 * h, level + dy * h - arch * h * (1 - (i / n * 2 - 1) ** 2) + sway * (i / n * 2 - 1) * 0.4 * h) for i in range(n + 1)]
            R = _clip(L + [(x + right * h, y + h), (x - 9 * h, y + h)], inner)
            if R:
                out.append((R, c))
        under(-0.012, 0.030, mix(ramp[1], ramp[0], 0.5))                      # its shade on the wall
        under(0.0, 0.030, ramp[4])                                            # light along its edge
        for i in range(8):                                                    # and darker or lighter down to the lip
            under(0.011 + 0.052 * i * e, 0.030 * (1 - i / 9), mix(mix(ramp[1], ramp[2], 0.45), ramp[3], (i / 7) ** 1.3 * 0.55))
        n = 26
        low = [(x + (i / n * 2 - 1) * 0.40 * h, level + 0.035 * h - 0.02 * h * (1 - (i / n * 2 - 1) ** 2)) for i in range(n + 1)] + [(x + 9 * h, y + 0.02 * h), (x - 9 * h, y + 0.02 * h)]
        _x, _y, w0 = C.lip()
        for far, a, b, r0, r1, c in ((1, 0.10, 0.95, 0.325, 0.235, ramp[3]), (1, 0.18, 0.80, 0.312, 0.262, ramp[4]), (1, 0.26, 0.62, 0.302, 0.278, ramp[6]), (-1, 0.12, 0.85, 0.335, 0.290, ramp[4])):      # light runs down its sides, as on what falls
            side = far if math.sin(w0 + 0.6) > 0 else -far
            q = [C.at(w0 + side * (a + (b - a) * i / 20), r0, 0.0) for i in range(21)] + [C.at(w0 + side * (b - (b - a) * i / 20), r1 + (r0 - r1) * abs(2 * i / 20 - 1) ** 2, 0.0) for i in range(21)]
            R = _clip(q, low)
            if R:
                out.append((R, c))
        for dy, a, b, c in ((0.040, 0.050, 0.010, ramp[4]), (0.040, 0.030, 0.0055, ramp[6])):
            q = [(x - o.dir * 0.02 * h + a * h * math.cos(TAU * i / 24), level + dy * h + b * h * math.sin(TAU * i / 24)) for i in range(24)]
            R = _clip(q, inner)
            if R:
                out.append((R, c))
        return out

    # ---- a picture
    def shapes(o, under=None):
        """(all of the cup, the syrup): flat shapes, the lowest first."""
        cv, s = o.cv, o.state(None, 6, "steady")
        P, lip, pool = [], None, []
        ramp = RAMP[o.kind]
        if o.d["cup"]:
            C = o.cup(s)
            P = o.cups(C)
            lip, pool = o.lip(C, s), o.pool(C, s)
            q, shade = o.basin(C, s)
            s["pool"] = [(a * o.k, b * o.k) for a, b in q] if q else None
            P = P + shade
        S, v, more = o.field(s, lip)
        k = o.k

        def rings(B, eps, least):
            out = []
            for q in cv.findContours(B.astype(np.uint8), cv.RETR_CCOMP, cv.CHAIN_APPROX_NONE)[0]:
                if cv.contourArea(q) < least:
                    continue
                q = q[:, 0, :].astype(np.float32)
                n = 5
                q = np.stack([np.convolve(np.r_[q[-(n // 2):, i], q[:, i], q[:n // 2, i]], np.ones(n) / n, "valid") for i in (0, 1)], 1).astype(np.float32)
                q = cv.approxPolyDP(q[:, None, :], eps, True)[:, 0, :]
                if len(q) > 2:
                    out.append([((x + 0.5) / k, (y + 0.5) / k) for x, y in q.tolist()])
            return out
        U = o.u
        soft = o.d.get("soft")                                                # (no black line: only a little of its own deep shade)
        r = 1 if soft else max(1, round(0.011 * U))
        solid = S > 0.5
        Q = [(rings(cv.dilate(solid.astype(np.uint8), cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), 0.45, 12), mix(ramp[0], ramp[1], 0.6) if soft and not o.d.get("clear") else ramp[2] if soft else mix(ramp[0], "#000000", 0.45)), (rings(solid, 0.40, 12), _hex(_lut(o.kind)[int(0.13 * 255)]))]
        if o.d.get("clear"):
            return P, Q[:1] + o.through(rings, S, more, (under or []) + (P if soft else [])) + pool
        v = cv.GaussianBlur(np.where(solid, v, 0.12).astype(np.float32), (0, 0), 0.7)
        for a, b in zip(LEVELS, LEVELS[1:] + [1.0]):
            R = rings((v > a) & solid, 0.45, 5)
            if R:
                Q.append((R, _hex(_lut(o.kind)[int(min(0.999, (a + b) / 2) * 255)])))
        return P, Q + pool

    def through(o, rings, S, more, under):
        """Clear syrup as flat shapes. under: [(outlines, colour)] of the page, the lowest first. What lies under it is bent as its surface bends it, and takes on
        its colour, the more the thicker it is. It is worked out in tiles, or every little stone would be cut by the outline of all of it."""
        import pyclipper as pc
        cv, k, d, K = o.cv, o.k, more["d"], 64
        solid = S > 0.5
        Dx, Dy = (cv.GaussianBlur(more[q], (0, 0), 1.2) * BEND * o.u / k for q in ("nx", "ny"))
        hh, ww = Dx.shape

        def seen(x, y):                                                       # where a place of the page is seen
            i, j = min(ww - 1, max(0, int(x * k))), min(hh - 1, max(0, int(y * k)))
            return int((x - float(Dx[j, i])) * K), int((y - float(Dy[j, i])) * K)
        bands = [(rings(solid, 0.45, 12), 0), (rings(solid & (d > 0.16), 0.45, 12), 1), (rings(solid & (d > 0.75), 0.5, 12), 2)]
        ys, xs = np.nonzero(solid)
        x0, y0, x1, y1 = xs.min() / k, ys.min() / k, xs.max() / k + 1, ys.max() / k + 1
        n = max(3, round((x1 - x0) / (0.13 * o.m)))
        n2 = max(2, round((y1 - y0) / (0.13 * o.m)))
        tx, ty = (x1 - x0) / n, (y1 - y0) / n2
        many = cv.integral(solid.astype(np.uint8))
        far = BEND * o.u / k
        parts = []
        for G, c in under:                                                    # only what comes near it
            X, Y = [q[0] for g in G for q in g], [q[1] for g in G for q in g]
            a, b, c_, e = min(X) - far, min(Y) - far, max(X) + far, max(Y) + far
            i0, j0, i1, j1 = (min(ww, max(0, int(a * k))), min(hh, max(0, int(b * k))), min(ww, max(0, int(c_ * k) + 1)), min(hh, max(0, int(e * k) + 1)))
            if (c_ - a) * (e - b) < (0.0032 * o.m + 2 * far) ** 2 or not many[j1, i1] - many[j0, i1] - many[j1, i0] + many[j0, i0]:
                continue
            fine = 0.016 * o.m
            H = []
            for g in G:
                u0, w0, u1, w1 = min(q[0] for q in g) - far, min(q[1] for q in g) - far, max(q[0] for q in g) + far, max(q[1] for q in g) + far
                i0, j0, i1, j1 = (min(ww, max(0, int(u0 * k))), min(hh, max(0, int(w0 * k))), min(ww, max(0, int(u1 * k) + 1)), min(hh, max(0, int(w1 * k) + 1)))
                if not many[j1, i1] - many[j0, i1] - many[j1, i0] + many[j0, i0]:      # (a ring that has nothing to do with it)
                    continue
                q = []
                for (ax, ay), (bx, by) in zip(g, g[1:] + g[:1]):
                    m = max(1, min(400, int(math.hypot(bx - ax, by - ay) / fine)))
                    q += [seen(ax + (bx - ax) * i / m, ay + (by - ay) * i / m) for i in range(m)]
                H.append((u0 * K, w0 * K, u1 * K, w1 * K, q))
            if H:
                parts.append((a, b, c_, e, [q[4] for q in H], c, np.array([q[:4] for q in H])))
        ramp, out = RAMP[o.kind], []

        tol, small = 0.00022 * o.m * K, (0.0009 * o.m * K) ** 2              # what nobody sees is left out: the file has to stay under 45 MB

        def cut(A, B, how=pc.CT_INTERSECTION):
            C = pc.Pyclipper()
            try:
                C.AddPaths(A, pc.PT_SUBJECT, True)
                C.AddPaths(B, pc.PT_CLIP, True)
            except pc.ClipperException:
                return []
            return [q for q in C.Execute(how, pc.PFT_EVENODD, pc.PFT_EVENODD) if abs(pc.Area(q)) > 2.2 * K * K]

        def tidy(R):
            R = [cv.approxPolyDP(np.array(q, np.float32)[:, None, :], tol, True)[:, 0, :].tolist() for q in R if abs(pc.Area(q)) > small]
            return back([q for q in R if len(q) > 2])
        back = lambda R: [[(x / K, y / K) for x, y in q] for q in R]
        page = o.d.get("page", "#000000")
        thin = [cv.erode((solid & (d > q)).astype(np.uint8), np.ones((5, 5), np.uint8)) for q in (0.16, 0.75)]
        hid = [[[(int(x * K), int(y * K)) for x, y in q] for q in rings(B > 0, 0.45, 40)] for B in thin] + [[]]
        for R, no in bands:
            out.append((R, _dyed(page, o.kind, no)))
            B = [[(int(x * K), int(y * K)) for x, y in q] for q in R]
            for i in range(n):
                for j in range(n2):
                    a, b, c_, e = x0 + i * tx, y0 + j * ty, x0 + (i + 1) * tx, y0 + (j + 1) * ty
                    g = max(0.6, 0.0005 * o.m)
                    T = cut(B, [[(int((a - g) * K), int((b - g) * K)), (int((c_ + g) * K), int((b - g) * K)), (int((c_ + g) * K), int((e + g) * K)), (int((a - g) * K), int((e + g) * K))]])
                    if T and hid[no]:                                         # (what the thicker syrup covers again)
                        T = cut(T, hid[no], pc.CT_DIFFERENCE)
                    if not T:
                        continue
                    all_, got = abs(sum(pc.Area(q) for q in T)), []
                    for p in reversed(parts):                                 # from the top down, until one covers all of the tile
                        if p[0] < c_ and p[2] > a and p[1] < e and p[3] > b:
                            z = p[6]
                            near = np.nonzero((z[:, 0] < (c_ + g) * K) & (z[:, 2] > (a - g) * K) & (z[:, 1] < (e + g) * K) & (z[:, 3] > (b - g) * K))[0]
                            q = cut([p[4][x] for x in near], T) if len(near) else None
                            w = tidy(q) if q else None
                            if w:
                                got.append((w, _dyed(p[5], o.kind, no)))
                                if abs(sum(pc.Area(x) for x in q)) > 0.9995 * all_:
                                    break
                    out += got[::-1]
        l = cv.GaussianBlur(np.where(solid, more["light"], 0).astype(np.float32), (0, 0), 0.6)
        for v, c in ((0.10, ramp[4]), (0.24, ramp[5]), (0.42, ramp[6])):
            R = rings((l > v) & solid, 0.4, 5)
            if R:
                out.append((R, c))
        return out

    def cups(o, C):
        """The cup, or the two of them, tipped over."""
        P, glow, thin = [], RAMP[o.kind][4], o.d.get("soft")
        if o.d["double"]:
            D = Cup(C.x - 0.15 * C.h * C.up[0], C.y - 0.15 * C.h * C.up[1], C.h * 1.015, C.roll, LOOK)
            P.append(([_hull(C.side(0.0045 if thin else 0.020) + D.side(0.0045 if thin else 0.020))], EDGE if thin else INK))
            C.draw(P, o.d["own"], glow, 0, True, False)
            _shell(P, D, o.d["own"])
        else:
            C.draw(P, o.d["own"], glow, 0.0045 if thin else 0.020, ink=EDGE if thin else INK)
        return P

    # ---- a video
    def lay(o, page, k, t, secs, Z, show, s=None, turn=None):
        """On a frame. k: its points for a unit of the page; Z: the way of the fronts of the letters from the flat page to the frame (in points)."""
        cv = o.cv
        h, w = page.shape[:2]
        s = s or o.state(t, secs, show)
        seen = np.zeros((h, w), np.uint8)
        A = np.diag([k / o.k, k / o.k, 1.0])                                  # from the small page to a flat frame
        F = Z @ A
        lip, pool = None, []
        if o.d["cup"] and s["gone"] < 0.999:
            C = o.cup(s)
            if o.d.get("ride") and turn is None:                              # (in a full turn it stays: it would swing right round the word)
                C = o.riding(C, Z, k, t, secs)
            back = np.linalg.inv(F)

            def to(p):
                q = back @ np.array([p[0] * k, p[1] * k, 1.0])
                return q[0] / q[2], q[1] / q[2]
            cv.fillPoly(seen, [np.round(np.array(r) * k * 16).astype(np.int32) for r in o.cups(C)[0][0]], 255, cv.LINE_AA, 4)
            for R, c in o.cups(C):
                cv.fillPoly(page, [np.round(np.array(r) * k * 16).astype(np.int32) for r in R], hex_to_rgb(c), cv.LINE_AA, 4)
            lip, pool = o.lip(C, s, to), o.pool(C, s)
            q, shade = o.basin(C, s)
            s["pool"] = [to(p) for p in q] if q else None
            o.over(page, shade, k)
        S, v, more = o.field(s, lip)
        if not (S > 0.5).any():
            return o.over(page, pool, k), seen
        warp = lambda q, M: cv.warpPerspective(q, M, (w, h), flags=cv.INTER_LINEAR)
        big = warp(S, F)
        soft = max(1.0, k / o.k)
        g = 0.42 * o.u * 0.0125 * 2.5 * soft                                  # (how many points its edge is wide, once it is that large)
        a = np.clip((big - 0.5) * max(1.4, g) + 0.5, 0, 1)
        thin = o.d.get("soft")
        r = 1 if thin else max(1, round(0.011 * o.u))
        rim = np.clip((warp(cv.dilate(S, cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), F) - 0.5) * max(1.4, g) + 0.5, 0, 1)
        dark = np.array(hex_to_rgb(mix(RAMP[o.kind][0], RAMP[o.kind][1], 0.6) if thin and not o.d.get("clear") else RAMP[o.kind][2] if thin else mix(RAMP[o.kind][0], "#000000", 0.45)), np.float32)
        ys, xs = np.nonzero(rim.max(1) > 0)[0], np.nonzero(rim.max(0) > 0)[0]
        if not len(ys):
            return o.over(page, pool, k), seen
        cut = np.s_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        a, rim = a[cut][..., None], rim[cut][..., None]
        seen[cut] = np.maximum(seen[cut], (rim[..., 0] * 255).astype(np.uint8))
        if o.d.get("clear"):
            f = BEND * o.u * k / o.k
            Y, X = np.mgrid[cut].astype(np.float32)
            mx, my = warp(more["nx"], F)[cut] * f + X, warp(more["ny"], F)[cut] * f + Y
            col = cv.remap(page, mx, my, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT).astype(np.float32)
            d = warp(more["d"].astype(np.float32), F)[cut]
            q = np.clip(np.stack([1 - d / 0.30, np.minimum(d / 0.30, 1) * np.clip(1.6 - d, 0, 1), np.clip(d - 0.6, 0, 1)], 2), 0, 1)
            q /= q.sum(2, keepdims=True) + 1e-6
            T = _dye(o.kind)
            col = col * (q @ T[0]) + q @ T[1]
            l = np.clip((warp(more["light"], F)[cut] - 0.06) * 2.6, 0, 1)[..., None]
            shine = np.array(hex_to_rgb(RAMP[o.kind][5]), np.float32)
            col = col * (1 - l) + (shine * (1 - l) + 255 * l) * l
        else:
            col = _lut(o.kind)[(np.clip(warp(np.where(S > 0.05, v, 0.2).astype(np.float32), F)[cut], 0, 1) * 255).astype(np.uint8)].astype(np.float32)
        under = page[cut].astype(np.float32) * (1 - rim) + dark * rim
        page[cut] = np.clip(under * (1 - a) + col * a, 0, 255).astype(np.uint8)
        return o.over(page, pool, k), seen

    def over(o, page, L, k):
        for R, c in L:
            o.cv.fillPoly(page, [np.round(np.array(r) * k * 16).astype(np.int32) for r in R], hex_to_rgb(c), o.cv.LINE_AA, 4)
        return page


LOOK = 0.20                                                                   # from how high the cup is seen when it pours: nearly from its side
BEND = 0.085                                                                  # how far it bends what lies under it, in heights of a letter


@functools.lru_cache(maxsize=16)
def _dye(kind):
    """What clear syrup does to the light: (how much of each colour comes through, what it adds), at its edge, in it, where it is thick."""
    A, B = np.array(hex_to_rgb(RAMP[kind][4]), np.float32) / 255, np.array(hex_to_rgb(RAMP[kind][3]), np.float32)
    A = A / A.max()
    return np.stack([A ** 1.9 * 0.60, A ** 0.95 * 1.02, A ** 1.6 * 0.98]).astype(np.float32), np.stack([B * 0.20, B * 0.20, B * 0.30]).astype(np.float32)


@functools.lru_cache(maxsize=8192)
def _dyed(c, kind, no):
    T = _dye(kind)
    return _hex(np.clip(np.array(hex_to_rgb(c), np.float32) * T[0][no] + T[1][no], 0, 255))


LEVELS = [0.19, 0.25, 0.31, 0.37, 0.43, 0.49, 0.56, 0.64, 0.74, 0.86]


def _hex(c):
    return "#%02X%02X%02X" % tuple(int(q) for q in c)


def plan(own, lines, p, rolled="cup", colour="purple"):
    """What pours, or None."""
    from . import params
    g = random.Random(f"drank{own}")
    pick = lambda key, q: q if (getattr(p, key, "auto") or "auto") == "auto" else getattr(p, key)
    kind = pick("bl_syrup", rolled)
    params.note(bl_syrup=kind)
    if kind not in ("cup", "runs") or not lines:
        return None
    col, cups, far, show = pick("bl_drank", colour), pick("bl_cups", g.choice(["double"] * 3 + ["one"])), pick("bl_drips", g.choice(["middle", "middle", "long", "short"])), pick("bl_pours", g.choice(["story", "story", "steady"]))
    clear = pick("bl_clear", g.choice(["solid", "solid", "clear"]))
    fat = pick("bl_blobs", ("fat" if clear == "clear" and g.random() < 0.6 else g.choice(["fat", "huge"])) if p.word_set >= 27 else "thin")
    ride = pick("bl_ride", "with" if p.word_set >= 29 else "still")
    params.note(bl_blobs=fat, bl_ride=ride)
    params.note(bl_drank=col, bl_cups=cups, bl_drips=far, bl_pours=show, bl_clear=clear)
    return dict(drip=p.word_set >= 33, calm=p.word_set >= 31, real=p.word_set >= 30, ride=ride == "with", soft=p.word_set >= 27, blobs=fat, clear=clear == "clear", own=own, lines=lines, cup=kind == "cup", colour=col if col in RAMP else "purple", double=cups == "double", far=far if far in FAR and far != "auto" else "middle", show=show if show in ("story", "steady") else "story", dir=g.choice([-1, 1]))


def shapes(d, W, H, doc=None):
    from .core import Path, subpaths
    under = []
    if d["clear"] and doc:
        d["page"] = doc.background or "#000000"
        under = [(G, q.fill) for n, L in doc.layers if n != "Rain" for q in L if q.fill and q.fill != "none" for G in [[p for p in subpaths(q.path, 3) if len(p) > 2]] if G]

    def flat(L):
        out = []
        for R, c in L:
            p = Path()
            for r in R:
                p.M(*r[0])
                for q in r[1:]:
                    p.L(*q)
                p.Z()
            if R:
                out.append(Shape(p, fill=c, evenodd=True))
        return out
    P, Q = Syrup(W, H, d, 900).shapes(under)
    return flat(P) + flat(Q)
