"""Logo symbols: original marks without any text, put together from simple shapes by rule.

Every family below builds its marks from construction rules (turning a blade round a centre, cutting stripes, weaving a
band, filling a small grid ...), so nothing is traced from an existing mark. Layouts that would come out close to a
well-known company sign, or to a hate symbol, are left out on purpose - see the notes marked KEEP OUT.

A mark is a list of pieces (polygons in a unit box, tone number). Pieces are painted in order and each one cuts a clean
gap into those below it, which keeps a mark readable in a single colour."""
import math
import random

import pyclipper as pc

from .core import Doc, Path, Shape, luminance, mix

K = 100000.0
TAU = 2 * math.pi
AND, SUB, UNI, XOR = pc.CT_INTERSECTION, pc.CT_DIFFERENCE, pc.CT_UNION, pc.CT_XOR


# ---------------------------------------------------------------- shapes in the unit box (y down, 0 in the middle)
def P(*rings):
    return [[(int(round(x * K)), int(round(y * K))) for x, y in r] for r in rings if len(r) > 2]


def clip(a, b, op):
    if not a:
        return list(b) if op in (UNI, XOR) and b else []
    c = pc.Pyclipper()
    a = [r for r in a if len(r) > 2 and pc.Area(r)]
    b = [r for r in b if len(r) > 2 and pc.Area(r)]
    if not a:
        return b if op in (UNI, XOR) else []
    c.AddPaths(a, pc.PT_SUBJECT, True)
    if b:
        c.AddPaths(b, pc.PT_CLIP, True)
    return c.Execute(op, pc.PFT_NONZERO, pc.PFT_NONZERO)


def join(*many):
    c = pc.Pyclipper()
    rs = [r if pc.Orientation(r) else r[::-1] for m in many for r in m if len(r) > 2 and pc.Area(r)]
    if not rs:
        return []
    c.AddPaths(rs, pc.PT_SUBJECT, True)
    return c.Execute(UNI, pc.PFT_NONZERO, pc.PFT_NONZERO)


def grow(a, d, sharp=False):
    if not a:
        return []
    o = pc.PyclipperOffset(3.0, K * 0.00004)
    o.AddPaths(a, pc.JT_MITER if sharp else pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    return o.Execute(d * K)


def soft(a, r):
    """Rounds the outer corners of a shape."""
    return grow(grow(a, -r, True), r)


def line(pts, w, cap=True):
    o = pc.PyclipperOffset(3.0, K * 0.00004)
    o.AddPath([(int(x * K), int(y * K)) for x, y in pts], pc.JT_ROUND, pc.ET_OPENROUND if cap else pc.ET_OPENBUTT)
    return o.Execute(w / 2 * K)


def ell(x, y, rx, ry=None, a0=0.0, a1=TAU, rot=0.0):
    ry = rx if ry is None else ry
    n = max(12, int(140 * min(1.0, 0.3 + 2.2 * max(rx, ry)) * abs(a1 - a0) / TAU))
    full = abs(a1 - a0) > TAU - 1e-6
    pts = [(rx * math.cos(a0 + (a1 - a0) * i / n), ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n if full else n + 1)]
    c, s = math.cos(rot), math.sin(rot)
    return P([(x + u * c - v * s, y + u * s + v * c) for u, v in pts])


def rect(x0, y0, x1, y1, r=0.0):
    a = P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    return soft(a, r) if r else a


def ngon(n, r, rot=-math.pi / 2, x=0.0, y=0.0):
    return P([(x + r * math.cos(rot + TAU * i / n), y + r * math.sin(rot + TAU * i / n)) for i in range(n)])


def pie(x, y, r, a0, a1):
    n = max(8, int(140 * abs(a1 - a0) / TAU))
    return P([(x, y)] + [(x + r * math.cos(a0 + (a1 - a0) * i / n), y + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)])


def turn(a, t, x=0.0, y=0.0):
    c, s = math.cos(t), math.sin(t)
    x, y = x * K, y * K
    return [[(int(round(x + (u - x) * c - (v - y) * s)), int(round(y + (u - x) * s + (v - y) * c))) for u, v in r] for r in a]


def move(a, dx, dy, s=1.0):
    return [[(int(round(u * s + dx * K)), int(round(v * s + dy * K))) for u, v in r] for r in a]


def flip(a):
    return [[(-u, v) for u, v in r][::-1] for r in a]


def lens(x, y, h, w, rot=0.0):
    """A leaf: two arcs that meet in two points; h long, w wide."""
    h, w = h / 2, w / 2
    R = (h * h + w * w) / (2 * w)
    t = math.asin(min(1, h / R))
    a = [(R - w - R * math.cos(q), R * math.sin(q)) for q in (-t + 2 * t * i / 40 for i in range(41))]
    b = [(-(R - w) + R * math.cos(q), R * math.sin(q)) for q in (t - 2 * t * i / 40 for i in range(41))]
    return turn(move(P(a + b[1:-1]), x, y), rot, x, y)


def drop(x, y, r, h, rot=0.0):
    """A drop of radius r whose tip is h above its middle."""
    t = math.acos(r / h)
    a = [(r * math.cos(q), r * math.sin(q)) for q in (-math.pi / 2 + t + (TAU - 2 * t) * i / 110 for i in range(111))]
    return turn(move(P(a + [(0, -h)]), x, y), rot, x, y)


# ---------------------------------------------------------------- containers and cut-out symbols
def shield(w=0.42, h=0.5):
    pts = [(-w, -h * 0.86), (0, -h), (w, -h * 0.86)] + [(w * math.cos(q) ** 0.8, h * 0.02 + h * 0.98 * math.sin(q)) for q in (math.pi / 2 * i / 40 for i in range(41))]
    pts += [(-w * math.cos(q) ** 0.8, h * 0.02 + h * 0.98 * math.sin(q)) for q in (math.pi / 2 * i / 40 for i in range(39, -1, -1))]
    return soft(P(pts), 0.03)


def body(rng, skip=()):
    k = rng.choice([q for q in ("circle", "squircle", "hexagon", "shield", "drop", "arch", "octagon", "leafbox", "bloom", "egg") if q not in skip])
    return k, {"circle": lambda: ell(0, 0, 0.5), "squircle": lambda: rect(-0.47, -0.47, 0.47, 0.47, 0.17), "hexagon": lambda: soft(ngon(6, 0.52), 0.06), "shield": shield,
               "drop": lambda: drop(0, 0.13, 0.37, 0.64), "arch": lambda: join(ell(0, -0.1, 0.4), rect(-0.4, -0.1, 0.4, 0.5)), "octagon": lambda: soft(ngon(8, 0.52, math.pi / 8), 0.05),
               "leafbox": lambda: join(ell(0, 0, 0.47), rect(-0.47, -0.47, 0, 0), rect(0, 0, 0.47, 0.47)), "bloom": lambda: join(*[ell(0.27 * math.cos(q * TAU / 6), 0.27 * math.sin(q * TAU / 6), 0.23) for q in range(6)], ell(0, 0, 0.3)),
               "egg": lambda: ell(0, 0, 0.4, 0.5)}[k]()


def _peaks():
    return P([(-0.6, 0.6), (-0.6, 0.27), (-0.2, -0.17), (0.0, 0.08), (0.12, -0.05), (0.6, 0.45), (0.6, 0.6)])


def _wave(y, t, amp=0.07, f=1.0, ph=0.0):
    up = [(x, y + amp * math.sin(TAU * f * x + ph)) for x in (-0.7 + 1.4 * i / 90 for i in range(91))]
    return P(up + [(x, v + t) for x, v in up[::-1]])


def _bolt():
    return P([(0.09, -0.36), (-0.2, 0.06), (-0.02, 0.06), (-0.09, 0.36), (0.2, -0.08), (0.02, -0.08)])


def _bird():
    a = clip(ell(-0.13, -0.17, 0.33), ell(-0.2, -0.3, 0.33), SUB)
    b = clip(ell(0.1, 0.0, 0.27), ell(0.17, -0.15, 0.27), SUB)
    return move(join(a, b), 0.02, 0.06, 0.82)


def _spark(r=0.36, k=0.62):
    """Four slim points with hollow sides."""
    pts = []
    for q in range(4):
        for i in range(30):
            t = math.pi / 2 * i / 30
            x, y = math.cos(t) ** (2 / k) * r, math.sin(t) ** (2 / k) * r
            c, s = math.cos(q * math.pi / 2), math.sin(q * math.pi / 2)
            pts.append((x * c - y * s, x * s + y * c))
    return P(pts)


def _flame(k=1.0, dy=0.0):
    p = [(0.02, -0.45), (0.06, -0.25), (0.3, -0.14), (0.3, 0.12), (0.3, 0.32), (0.17, 0.42), (0, 0.42), (-0.17, 0.42), (-0.3, 0.31), (-0.3, 0.12),
         (-0.3, -0.02), (-0.22, -0.1), (-0.17, -0.2), (-0.14, -0.12), (-0.1, -0.08), (-0.06, -0.07), (-0.1, -0.2), (-0.07, -0.35), (0.02, -0.45)]
    pts = [_bez(p[i:i + 4], t / 24) for i in range(0, 18, 3) for t in range(24)]
    return P([(x * k, y * k + dy) for x, y in pts])


def _road():
    """A road that winds away and narrows."""
    L, Q = [], []
    for i in range(61):
        t = i / 60
        y = 0.62 - 0.9 * t
        x = 0.13 * math.sin(t * 6.6 + 0.4) * (1 - 0.55 * t)
        w = 0.17 * (1 - t) ** 1.5 + 0.022
        L.append((x - w, y))
        Q.append((x + w, y))
    return P(L + Q[::-1])


CUTS = {"mountain": _peaks, "wave": lambda: join(_wave(-0.12, 0.09, ph=0.4), _wave(0.08, 0.09, ph=0.4), _wave(0.28, 0.09, ph=0.4)), "leaf": lambda: clip(lens(0.02, -0.02, 0.72, 0.36, 0.7), line([(-0.26, 0.3), (0.12, -0.13)], 0.035), SUB),
        "bolt": _bolt, "bird": _bird, "spark": _spark, "flame": lambda: clip(_flame(0.86), _flame(0.36, 0.19), SUB), "sprout": lambda: join(line([(0, 0.36), (0, -0.02)], 0.06, False), lens(-0.15, -0.09, 0.36, 0.18, -0.95), lens(0.17, -0.17, 0.42, 0.21, 0.85)),
        "sunrise": lambda: join(clip(ell(0, 0.14, 0.19), rect(-1, -1, 1, 0.14), AND), rect(-0.36, 0.19, 0.36, 0.245), *[turn(rect(-0.022, -0.2, 0.022, -0.09), (q - 2) * 0.62, 0, 0.14) for q in range(5)]),
        "keyhole": lambda: join(ell(0, -0.1, 0.14), P([(-0.05, -0.05), (0.05, -0.05), (0.12, 0.29), (-0.12, 0.29)])), "path": _road,
        "heart": lambda: join(ell(-0.12, -0.09, 0.155), ell(0.12, -0.09, 0.155), P([(-0.247, -0.0), (0, -0.14), (0.247, -0.0), (0, 0.28)])), "arrow": lambda: P([(0, -0.34), (0.27, -0.03), (0.1, -0.03), (0.1, 0.3), (-0.1, 0.3), (-0.1, -0.03), (-0.27, -0.03)]),
        "eye": lambda: clip(lens(0, 0, 0.8, 0.42, math.pi / 2), clip(ell(0, 0, 0.14), ell(0, 0, 0.065), SUB), SUB)}
WORDS = {"mountain": "Mountain", "wave": "Waves", "leaf": "Leaf", "bolt": "Lightning", "bird": "Bird", "spark": "Spark", "flame": "Flame", "sprout": "Sprout", "sunrise": "Sunrise", "keyhole": "Keyhole", "path": "Road", "heart": "Heart", "arrow": "Arrow", "eye": "Eye"}


# ---------------------------------------------------------------- families: each gives (pieces, word)
def spin(rng):
    """One blade turned round the centre; neighbours overlap like the leaves of a shutter."""
    kind = rng.choice(["petal", "half", "drop", "leaf", "crescent", "wing", "round"])
    n = rng.choice([5, 6, 7, 8, 9])        # KEEP OUT: hooked shapes in threes and fours, three diamonds, separate straight rays
    step = TAU / n
    wid = 2 * math.sin(step / 2)
    B = {"petal": lambda: ell(0, -0.29, min(0.23, wid * 0.32), 0.21, rot=rng.choice([0, 0.5, 0.8])),
         "half": lambda: turn(ell(0, -0.27, 0.22, a0=0, a1=math.pi), rng.choice([0.5, 1.0, 1.57]), 0, -0.27),
         "drop": lambda: turn(drop(0, -0.33, 0.13, 0.27, math.pi), rng.choice([0, 0.45]), 0, -0.2),
         "leaf": lambda: lens(0, -0.29, 0.44, 0.2, rng.choice([0.0, 0.5, 0.75])),
         "crescent": lambda: clip(ell(0.05, -0.26, 0.22), ell(0.16, -0.22, 0.2), SUB),
         "wing": lambda: clip(ell(0.0, -0.22, 0.25), rect(0.0, -1, 1, 1), AND),
         "round": lambda: ell(0, -0.27, 0.215)}[kind]()
    blades = [turn(B, q * step) for q in range(n)]
    gap = rng.choice([0.018, 0.026])
    out = []
    lap = rng.random() < 0.5 and kind in ("petal", "round", "half", "wing", "leaf")
    for q in range(n):
        b = clip(blades[q], grow(blades[(q + 1) % n], gap), SUB)
        if lap and n > 3:
            b = clip(b, grow(blades[(q + 2) % n], gap), SUB)
        out.append((b, q % 2 if n % 2 == 0 else (q * 3) // n))
    if rng.random() < 0.25:
        c = ell(0, 0, 0.075)
        out = [(clip(b, grow(c, gap), SUB), t) for b, t in out] + [(c, 2)]
    return out, rng.choice(["Blossom", "Spinning Petals", "Turning Blades"])


def grid(rng):
    """A two by two or three by three grid of quarter rounds, mirrored so it stays calm."""
    n = rng.choice([2, 3, 3, 4])
    s = 1.0 / n
    g = rng.choice([0.0, 0.03])

    def cell(k):
        h = s / 2 - g / 2
        a = rect(-h, -h, h, h)
        if k < 4:                                                             # quarter round, its corner in one of four places
            x, y = ((-h, -h), (h, -h), (h, h), (-h, h))[k]
            return clip(ell(x, y, 2 * h), a, AND)
        if k < 6:                                                             # leaf
            x, y = ((-h, -h), (h, -h))[k - 4]
            return clip(clip(ell(x, y, 2 * h), ell(-x, -y, 2 * h), AND), a, AND)
        if k == 6:
            return ell(0, 0, h)
        if k < 9:                                                             # half rounds
            return clip(ell(0, h if k == 7 else -h, h), a, AND)
        return a
    mir = {0: 1, 1: 0, 2: 3, 3: 2, 4: 5, 5: 4}
    ver = {0: 3, 3: 0, 1: 2, 2: 1, 4: 5, 5: 4, 7: 8, 8: 7}
    both = rng.random() < 0.55
    lay = {}
    for i in range((n + 1) // 2):
        for j in range((n + 1) // 2 if both else n):
            mid, mj = n % 2 and i == n // 2, both and n % 2 and j == n // 2
            ks = [6, 9] if (mid and (mj or not both)) else [7, 8, 6, 9] if mid else [6, 9] if mj else [0, 1, 2, 3, 0, 1, 2, 3, 4, 5, 6, 9]
            if mid and mj:
                ks.append(None)
            k, t = rng.choice(ks), rng.choice([0, 0, 1, 2])
            for a, kk in {(i, j): k, (n - 1 - i, j): mir.get(k, k)}.items():
                lay[a] = (kk, t)
                if both:
                    lay[(a[0], n - 1 - a[1])] = (ver.get(kk, kk), t)
    kinds = [k for k, _ in lay.values()]
    if len(set(kinds)) < 2 or kinds.count(9) * 2 > len(kinds):                # KEEP OUT: plain squares side by side
        return None
    if n == 2 and [lay[a][0] for a in ((0, 0), (1, 0), (1, 1), (0, 1))] == [2, 3, 0, 1]:   # KEEP OUT: a disc in quarters
        return None
    out = [(move(cell(k), (i + 0.5) * s - 0.5, (j + 0.5) * s - 0.5), t) for (i, j), (k, t) in lay.items() if k is not None]
    if not g:                                                                 # touching cells of one tone become one shape
        out = [(join(*[p for p, t in out if t == q]), q) for q in range(3)]
        out = [(p, t) for p, t in out if p]
    return out, rng.choice(["Geometric Tiles", "Quarter Circles", "Modular Blocks"])


def stripes(rng):
    """A simple body cut into bands that grow from thin to thick."""
    k, B = body(rng, skip=("bloom",))
    n = rng.choice([4, 5, 6, 7])
    lean = rng.choice([0.45, 0.785, 1.1, -0.785, math.pi / 2])                # KEEP OUT: level bands on a ball
    if k not in ("circle", "egg") and rng.random() < 0.3:
        lean = 0.0
    bend = rng.choice([0, 0, 0.09, 0.16])
    grow_ = rng.choice([1.0, 1.35, 1.6])
    ws = [grow_ ** q for q in range(n)]
    gap = rng.choice([0.028, 0.038])
    free = 1.12 - gap * (n - 1)
    y, out = -0.56, []
    for q, w in enumerate(ws):
        h = free * w / sum(ws)

        def edge(v):
            return [(x, v + (bend * math.sin(TAU * x * 0.9) if bend else 0)) for x in (-0.8 + 1.6 * i / 70 for i in range(71))]
        band = turn(P(edge(y if q else -2) + edge(y + h if q < n - 1 else 2)[::-1]), lean)     # the outer two run on past the edge
        got = clip(B, band, AND)
        if _area(got) < 0.012:
            return None                                                       # a crumb at the edge: draw another one
        out.append((got, min(2, q * 3 // n)))
        y += h + gap
    return out, {"circle": "Striped Globe"}.get(k, "Striped " + {"squircle": "Square", "leafbox": "Leaf", "drop": "Drop", "arch": "Arch", "egg": "Oval"}.get(k, k.title()))


def cutout(rng):
    """A solid body with a sign cut out of it."""
    w = rng.choice(list(CUTS))
    k, B = body(rng, skip=("bloom",) if w in ("mountain", "path", "wave") else ())
    if (k == "circle" and w in ("bolt", "spark")) or (k == "drop" and w == "heart"):
        return None
    S = CUTS[w]()
    dy = {"drop": 0.13, "arch": 0.04}.get(k, 0)
    sc = {"drop": 0.8, "egg": 0.85, "shield": 0.92, "arch": 0.9}.get(k, 1.0) if w not in ("mountain", "wave", "path") else 1
    S = move(S, 0, dy, sc)
    if w in ("mountain", "path"):
        hole = clip(S, B, AND)
        g = rng.choice([0.03, 0.04])
        out = [(clip(B, grow(hole, g), SUB), 0), (hole, 1)]
        if w == "mountain":
            sun = ell(0.17, dy - 0.23, 0.085)
            out = [(clip(out[0][0], sun, SUB), 0), (hole, 1)]
    else:
        out = [(clip(B, S, SUB), 0)]
        how = rng.random()
        if how < 0.35:                                                       # two halves in two tones
            t = rng.choice([0, 0.6])
            left = turn(rect(-2, -2, 0, 2), t)
            out = [(clip(out[0][0], left, AND), 0), (clip(out[0][0], left, SUB), 1)]
        elif how < 0.6 and w in ("bolt", "heart", "spark", "arrow", "leaf", "eye"):
            out.append((S, 2))
            out[0] = (clip(B, grow(S, 0.03), SUB), 0)
        elif how < 0.75:                                                     # a ring round the body
            out = [(clip(grow(B, 0.09), grow(B, 0.045), SUB), 1)] + out
    return out, WORDS[w]


def weave(rng):
    """One endless band that passes over and under itself."""
    k = rng.choice(["trefoil", "knot", "knot", "wave", "wave"])
    n = {"trefoil": 3, "knot": rng.choice([5, 7, 9]), "wave": rng.choice([3, 4, 5, 6, 8])}[k]
    N = 400
    pts, lev = [], []
    for i in range(N):
        t = TAU * i / N
        if k in ("trefoil", "knot"):                                          # a torus knot seen from above
            q = 2
            a = q * t
            r = 0.31 + {3: 0.15, 5: 0.13, 7: 0.115, 9: 0.105}[n] * math.cos(n * t)
            pts.append((r * math.cos(a), r * math.sin(a)))
            lev.append(math.sin(n * t))
        else:
            r = 0.36 + 0.09 * math.cos(n * t)
            pts.append((r * math.cos(t), r * math.sin(t)))
            lev.append(0)
    w = {"trefoil": 0.12, "knot": {5: 0.085, 7: 0.07, 9: 0.055}.get(n, 0.08), "wave": 0.085 if n < 6 else 0.07}[k]
    rot = rng.choice([-math.pi / 2, 0])
    if k == "wave":                                                           # two wavy rings plaited together
        out = []
        two = [[((0.36 + s * 0.085 * math.sin(n * TAU * i / N)) * math.cos(TAU * i / N), (0.36 + s * 0.085 * math.sin(n * TAU * i / N)) * math.sin(TAU * i / N)) for i in range(N)] for s in (1, -1)]
        half = N / (2 * n)
        for s, ring in enumerate(two):
            for q in range(n):
                a = int(half * (2 * q - (1 if s > 0 else 0)))
                seg = [ring[z % N] for z in range(a, a + int(2 * half) + 2)]
                out.append((seg, s, q))
        parts = [(line(seg, w, False), s) for seg, s, q in out]
        overs = []
        for (seg, s, q) in out:                                               # the middle of each piece lies on top
            m = len(seg)
            overs.append(line(seg[m // 4: m - m // 4 + 1], w, False))
        res = []
        for i, (p, s) in enumerate(parts):
            top = [grow(o, 0.018) for j, o in enumerate(overs) if out[j][1] != s]
            res.append((clip(p, join(*top), SUB), s))
        res = [(join(*[p for p, t in res if t == q]), q) for q in (0, 1)]
        return res, "Braided Ring"
    segs, cur = [], None
    start = next(i for i in range(N) if lev[i - 1] <= 0 < lev[i])
    for j in range(N + 1):
        i = (start + j) % N
        up = lev[i] > 0
        if cur is None or cur[0] != up:
            if cur:
                cur[1].append(pts[i])
                segs.append(cur)
            cur = (up, [pts[i]])
        else:
            cur[1].append(pts[i])
    over = [line(p, w, False) for u, p in segs if u]
    under = [line(p, w, False) for u, p in segs if not u]
    top = join(*over)
    lo = clip(join(*under), join(*[grow(o, 0.02) for o in [line(p[len(p) // 6: -max(1, len(p) // 6)], w, False) for u, p in segs if u]]), SUB)
    if rng.random() < 0.45:
        return [(turn(join(top, lo), rot), 0)], {"trefoil": "Trefoil Knot"}.get(k, "Endless Knot")
    lo2 = clip(lo, top, SUB)
    return [(turn(lo2, rot), 1), (turn(top, rot), 0)], {"trefoil": "Trefoil Knot"}.get(k, "Endless Knot")


def overlap(rng):
    """Clear shapes laid over each other; where they cross a darker tone appears."""
    k = rng.choice(["ellipse", "leaf", "square", "petal", "petal"])
    n = rng.choice([3, 4, 5, 6]) if k != "square" else rng.choice([2, 3])     # KEEP OUT: two plain discs side by side
    if k == "ellipse":
        S = [ell(0, 0, 0.5, rng.choice([0.2, 0.25]) if q == 0 else 0.0 + 0.22, rot=q * math.pi / n) for q in range(n)]
    elif k == "leaf":
        S = [turn(lens(0, -0.24, 0.52, 0.27), q * TAU / n * 1.0) for q in range(n)] if n > 3 else [turn(lens(0, -0.05, 0.9, 0.36), (q - 1) * 0.55, 0, 0.42) for q in range(3)]
    elif k == "square":
        S = [move(rect(-0.3, -0.3, 0.3, 0.3, 0.1), d * 0.17, d * 0.17) for d in ((-1, 1) if n == 2 else (-1.2, 0, 1.2))]
        if rng.random() < 0.5:
            S = [flip(s) for s in S]
    else:
        n = max(4, n)
        S = [turn(ell(0, -0.22, 0.17, 0.27), q * TAU / n) for q in range(n)]
    depth = []
    for s in S:                                                               # areas covered once, twice, three times
        new = []
        carry = s
        for d in depth:
            both = clip(d, carry, AND)
            new.append(clip(d, carry, UNI))
            carry = both
        new.append(carry)
        depth = [d for d in new if d]
    out = []
    for q, d in enumerate(depth[:3]):
        deeper = depth[q + 1] if q + 1 < len(depth) and q < 2 else []
        out.append((clip(d, deeper, SUB) if deeper else d, ("a", "b", "c")[q]))
    return out, {"ellipse": "Orbit", "leaf": "Crossing Leaves", "square": "Overlapping Squares", "petal": "Clear Petals"}[k]


def cubes(rng):
    """Small cubes in a corner, seen at an angle."""
    n = rng.choice([2, 2, 3])
    u = 0.5 / n / 0.98
    H = {}
    for x in range(n):
        for y in range(n):
            H[(x, y)] = rng.randint(0, n) if (x, y) != (0, 0) else n
    for x in range(n):                                                        # never higher than its neighbours behind, so all is seen
        for y in range(n):
            if x:
                H[(x, y)] = min(H[(x, y)], H[(x - 1, y)])
            if y:
                H[(x, y)] = min(H[(x, y)], H[(x, y - 1)])
    if rng.random() < 0.6:                                                    # the same on both sides
        for x in range(n):
            for y in range(x):
                H[(x, y)] = H[(y, x)]
    tot = sum(H.values())
    if tot < n + 1 or tot == n ** 3:
        return None
    c, s = math.cos(math.pi / 6), 0.5
    pt = lambda x, y, z: ((x - y) * c * u, (x + y) * s * u - z * u)
    F = {0: [], 1: [], 2: []}
    one = rng.random() < 0.5
    for (x, y), h in sorted(H.items(), key=lambda q: sum(q[0])):
        F[0].append(P([pt(x, y, h), pt(x + 1, y, h), pt(x + 1, y + 1, h), pt(x, y + 1, h)])) if h else None
        for z in range(h):
            if H.get((x, y + 1), 0) <= z:
                F[1].append(P([pt(x, y + 1, z), pt(x + 1, y + 1, z), pt(x + 1, y + 1, z + 1), pt(x, y + 1, z + 1)]))
            if H.get((x + 1, y), 0) <= z:
                F[2].append(P([pt(x + 1, y, z), pt(x + 1, y + 1, z), pt(x + 1, y + 1, z + 1), pt(x + 1, y, z + 1)]))
    out = []
    for t, fs in F.items():
        fs = [join(*fs)] if one else fs
        out += [(grow(f, -0.011, True), t) for f in fs if f]
    return out, rng.choice(["Stacked Cubes", "Building Blocks", "Isometric Steps"])


def dots(rng):
    """Dots that swell and shrink by a rule."""
    k = rng.choice(["rings", "seed", "ball", "swirl"])
    out = []
    if k == "rings":
        n = rng.choice([8, 10, 12, 14])
        rows = rng.choice([3, 4])
        for r in range(rows):
            R = 0.47 * (0.72 ** r)
            for q in range(n):
                a = TAU * (q + (0.5 if r % 2 else 0)) / n
                out.append((ell(R * math.cos(a), R * math.sin(a), min(R * math.pi / n * 0.8, R * 0.125)), r % 3))
    elif k == "seed":
        n = rng.choice([55, 70, 90])
        for q in range(4, n):
            a, R = q * 2.399963, 0.46 * math.sqrt(q / n)
            out.append((ell(R * math.cos(a), R * math.sin(a), 0.008 + 0.024 * q / n), q * 3 // n))
    elif k == "ball":
        n = rng.choice([7, 9])
        lx, ly = rng.choice([(-0.2, -0.2), (0.2, -0.2), (0, 0.28)])
        for i in range(n):
            for j in range(n):
                x, y = (i - (n - 1) / 2) / n, (j - (n - 1) / 2) / n
                if math.hypot(x, y) < 0.47:
                    r = 0.44 / n * min(1, 0.22 + 1.35 * math.hypot(x - lx, y - ly))
                    out.append((ell(x, y, r), 0 if r > 0.36 / n else 1 if r > 0.26 / n else 2))
    else:
        arms = rng.choice([3, 4, 5, 6])
        for q in range(arms):
            for i in range(7):
                a, R = TAU * q / arms + i * 0.3, 0.1 + 0.058 * i
                out.append((ell(R * math.cos(a), R * math.sin(a), 0.014 + 0.0085 * i), q % 3 if arms != 4 else q % 2))
    return out, {"rings": "Dot Rings", "seed": "Sunflower Dots", "ball": "Halftone Ball", "swirl": "Dot Swirl"}[k]


def nature(rng):
    """Leaves, water, hills, flames and birds from arcs and drops."""
    k = rng.choice(["sprout", "lotus", "flame", "scene", "tree", "shell", "drops", "butterfly", "fish", "moon"])
    g = 0.022
    if k == "sprout":
        a, b = lens(-0.2, -0.04, 0.58, 0.3, -0.75), lens(0.19, -0.16, 0.68, 0.34, 0.6)
        stem = line([(0.0, 0.5), (0.0, 0.2)], 0.07)
        cut = line([(-0.0, 0.2), (0.34, -0.37)], 0.022)
        return [(clip(a, grow(b, g), SUB), 1), (clip(b, cut, SUB), 0), (clip(stem, grow(join(a, b), g), SUB), 0)], "Sprout"
    if k == "lotus":
        n = rng.choice([5, 7])
        L = [(turn(lens(0, -0.05, 0.62 - 0.05 * abs(q), 0.27), q * 0.42 * (5 / n) ** 0.6, 0, 0.27), abs(q)) for q in range(-(n // 2), n // 2 + 1)]
        L.sort(key=lambda z: -z[1])
        out = []
        for i, (p, t) in enumerate(L):                                       # each petal keeps a clear edge towards those in front
            front = [grow(z, g) for z, _ in L[i + 1:]]
            out.append((clip(p, join(*front), SUB) if front else p, min(2, t)))
        return out, "Lotus"
    if k == "flame":
        a, b = clip(_flame(), _flame(0.56, 0.17), SUB), _flame(0.42, 0.2)
        return [(a, 0), (b, 1)], "Flame"
    if k == "scene":
        kk, B = body(rng, skip=("bloom", "leafbox"))
        sun = ell(rng.choice([-0.15, 0.15]), -0.14, 0.13)
        h1, h2, h3 = _wave(0.02, 2, 0.06, 0.8, 0.5), _wave(0.16, 2, 0.06, 0.8, 2.4), _wave(0.3, 2, 0.05, 0.8, 4.4)
        ring = rng.random() < 0.5
        out = [(clip(q, B, AND), t) for q, t in ((sun, 1), (h1, 2), (h2, 0), (h3, 1))]
        if ring:
            out = [(clip(grow(B, 0.075), grow(B, 0.03), SUB), 0)] + out
        return out, "Sun And Hills"
    if k == "tree":
        n = rng.choice([5, 6, 7])
        fan = lambda R, h, w, m, c, sp: [(turn(lens(0, -R, h, w), (q - (m - 1) / 2) * sp, 0, 0.0), (q + c) % 3) for q in range(m)]
        out = [(move(p, 0, -0.05), t) for p, t in fan(0.35, 0.29, 0.16, n, 0, 0.52 * 5 / n * 1.1) + fan(0.13, 0.22, 0.12, 3, 1, 0.85)]
        trunk = P([(-0.028, -0.02), (0.028, -0.02), (0.05, 0.42), (-0.05, 0.42)])
        return out + [(clip(trunk, grow(join(*[p for p, _ in out]), g), SUB), 0)], "Tree"
    if k == "shell":
        n = rng.choice([5, 7])
        out = []
        for q in range(n):
            a0 = -math.pi / 2 - 0.95 + 1.9 * q / n
            seg = join(pie(0, 0.36, 0.74, a0 + 0.02, a0 + 1.9 / n - 0.02))
            am = a0 + 0.95 / n
            tip = ell(0.74 * math.cos(am), 0.36 + 0.74 * math.sin(am), 0.74 * math.sin(0.95 / n - 0.02))
            out.append((clip(join(seg, tip), ell(0, 0.36, 0.13), SUB), min(q, n - 1 - q) % 3))
        return out + [(ell(0, 0.36, 0.09), 0)], "Shell"
    if k == "drops":
        a = drop(0, 0.12, 0.36, 0.62)
        w = _wave(0.1, 0.5, 0.05, 1.3, rng.uniform(0, 6))
        w2 = clip(w, _wave(0.24, 0.6, 0.05, 1.3, rng.uniform(0, 6)), SUB)
        lo = clip(w, w2, SUB)
        return [(clip(a, grow(w, 0.012), SUB), 1), (clip(a, w2, AND), 0), (clip(a, grow(clip(lo, move(w2, 0, 0), SUB), -0.012), AND), 2)], "Water Drop"
    if k == "butterfly":
        a, b = turn(ell(0.22, -0.16, 0.25, 0.19), -0.6, 0.22, -0.16), turn(ell(0.17, 0.19, 0.17, 0.13), 0.7, 0.17, 0.19)
        spot = ell(0.27, -0.2, 0.07)
        half = [(clip(clip(a, rect(0.025, -1, 1, 1), AND), spot, SUB), 0), (clip(clip(b, rect(0.025, -1, 1, 1), AND), grow(a, g), SUB), 1)]
        return half + [(flip(p), t) for p, t in half], "Butterfly"
    if k == "fish":
        A = lens(-0.08, 0, 0.8, 0.44, math.pi / 2)
        tail = clip(P([(0.2, 0), (0.5, -0.24), (0.42, 0), (0.5, 0.24)]), grow(A, g), SUB)
        out = [(clip(A, ell(-0.42, 0, 0.27), SUB), 0)]
        head = clip(clip(A, grow(clip(A, ell(-0.42, 0, 0.27), SUB), g), SUB), ell(-0.29, -0.045, 0.03), SUB)
        bands = [ell(x, 0, 0.24) for x in (-0.24, -0.06)]
        body_ = out[0][0]
        for b in bands:
            body_ = clip(body_, clip(grow(b, 0.011), grow(b, -0.011), SUB), SUB)
        return [(body_, 0), (head, 1), (tail, 1)], "Fish"
    m = clip(ell(-0.03, 0, 0.46), ell(0.14, -0.08, 0.36), SUB)
    s = move(_spark(0.17), 0.2, -0.1)
    return [(m, 0), (s, 1)], "Moon And Spark"


def arcs(rng):
    """Broken rings with round ends, each turned a little further."""
    n = rng.choice([3, 4, 5])
    w = 0.42 / n * rng.choice([0.56, 0.66])
    step = 0.5 / (n + 0.35)
    out = []
    a, turnby = rng.uniform(0, TAU), rng.choice([0.5, 0.9, 1.57, 2.1])
    span = rng.choice([3.4, 4.0, 4.7])                                        # KEEP OUT: closed rings round a dot
    for q in range(n):
        R = 0.5 - w / 2 - q * step
        s = span - (0.25 * q if span > 3.5 else 0)
        m = 90
        out.append((line([(R * math.cos(a + s * i / m), R * math.sin(a + s * i / m)) for i in range(m + 1)], w), q % 3))
        a += turnby
    return out, rng.choice(["Orbit Rings", "Turning Arcs", "Signal Rings"])


def crest(rng):
    """A shield split into clean fields."""
    B = shield()
    g = rng.choice([0.03, 0.036])
    k = rng.choice(["chevrons", "bend", "halves", "peak", "rays", "steps"])
    out = []
    if k == "chevrons":
        n = rng.choice([3, 4])
        h = 1.25 / n
        for q in range(n + 1):
            y = -0.75 + q * h
            out.append((clip(B, P([(-0.6, y), (0, y + 0.3), (0.6, y), (0.6, y + h - g * 1.2), (0, y + 0.3 + h - g * 1.2), (-0.6, y + h - g * 1.2)]), AND), q % 3))
    elif k == "bend":
        n = rng.choice([3, 5])
        for q in range(n):
            y0 = -0.75 + 1.5 * q / n
            out.append((clip(B, turn(rect(-1, y0 + g / 2, 1, y0 + 1.5 / n - g / 2), 0.7), AND), (0, 1, 2, 1, 0)[q] if n == 5 else (0, 1, 0)[q]))
    elif k == "halves":
        w = rng.choice(["leaf", "bolt", "flame", "keyhole", "spark", "sprout", "arrow"])
        S = move(CUTS[w](), 0, 0, 0.86)
        L, R = rect(-1, -1, 0, 1), rect(0, -1, 1, 1)
        out = [(clip(clip(B, S, SUB), L, AND), 0), (clip(S, R, AND), 0)]
        ring = clip(grow(B, 0.0), grow(B, -0.045), SUB)
        out.append((clip(clip(ring, R, AND), S, SUB), 0))
        return [(p, t) for p, t in out if p], WORDS[w] + " Shield"
    elif k == "peak":
        out = [(clip(B, grow(_peaks(), g), SUB), 0), (clip(B, _peaks(), AND), 1)]
        out[0] = (clip(out[0][0], ell(0.16, -0.22, 0.075), SUB), 0)
    elif k == "rays":
        n = rng.choice([5, 7])
        for q in range(n):
            a0 = math.pi + math.pi * q / n
            out.append((clip(B, clip(pie(0, 0.16, 2, a0 + 0.035, a0 + math.pi / n - 0.035), ell(0, 0.16, 0.2), SUB), AND), q % 2))
        out.append((clip(B, clip(ell(0, 0.16, 0.16), rect(-1, -1, 1, 0.16), AND), AND), 2))
        out.append((clip(B, rect(-1, 0.16 + g, 1, 1), AND), 0))
    else:
        n = rng.choice([3, 4])
        for q in range(n):
            x0 = -0.44 + 0.88 * q / n
            out.append((clip(B, rect(x0 + g / 2, 0.24 - 0.62 * (q + 1) / n, x0 + 0.88 / n - g / 2, 1), AND), q % 3))
        top = join(*[rect(-0.44 + 0.88 * q / n - g / 2, 0.24 - 0.62 * (q + 1) / n - g, 1, 2) for q in range(n)])
        out.append((clip(B, top, SUB), 1))
    return [(p, t) for p, t in out if p and _area(p) > 0.012], "Shield"


def fold(rng):
    """Strips of paper folded over each other round an open middle, each one ending on the next."""
    n = rng.choice([5, 6, 6, 7])                                              # KEEP OUT: pinwheels of three and four arms
    r = 0.5
    w = rng.choice([0.17, 0.21, 0.25]) * (1 if n < 7 else 0.85)
    ap = r * math.cos(math.pi / n)
    B = ngon(n, r)
    if rng.random() < 0.4:
        B = soft(B, 0.09)
    strip = [clip(turn(rect(-1, -ap, 1, -ap + w), TAU * q / n + math.pi / n), B, AND) for q in range(n)]
    g = rng.choice([0.018, 0.024])
    two = rng.random() < 0.5
    res = []
    for q in range(n):
        s = clip(strip[q], grow(strip[(q + 1) % n], g, True), SUB)
        res.append((s, (q % 2 if n % 2 == 0 else (0, 1, 2, 0, 1, 2, 1)[q])))
        if two:                                                               # the shaded part where a strip dives under
            t = clip(s, turn(rect(-1, -1, -0.02, 1), TAU * q / n + math.pi / n), AND)
            res[-1] = (clip(s, t, SUB), 0)
            res.append((t, 1))
    if rng.random() < 0.35:
        res.append((ngon(n, (ap - w) * 0.62), 2))
    return res, rng.choice(["Folded Ring", "Folded Polygon", "Paper Fold"])


FAMILIES = {"spin": spin, "grid": grid, "stripes": stripes, "cutout": cutout, "weave": weave, "overlap": overlap, "cubes": cubes, "dots": dots, "nature": nature, "arcs": arcs, "crest": crest, "fold": fold}
TABLE = []                                                                    # the order never changes: a mark's code holds its place in here


def code_for(rng, fam=None, look=None):
    """A mark's code: a number that always gives the same mark in the same colours (kind, colours and shape in one). It is
    also the seed of the one-logo styles, so a mark seen on a sheet can be opened, varied and exported on its own."""
    f = TABLE.index(fam) if fam else rng.randrange(len(TABLE))
    return f + 64 * ((look if look is not None else rng.randrange(len(PALS) * 6)) + 90 * rng.randrange(1, 90000))


LOOK = 64 * 90 * 90000                                                        # a look (see logos3) sits above the mark's own code


def with_look(code, k):
    return code % LOOK + LOOK * (k + 1)


def look_of(code):
    k = code // LOOK - 1
    return k if 0 <= k < 60 else None


def layout(n, W, H):
    """Columns and rows for n marks on this page."""
    a, b = SPREAD[n]
    if W > 1.7 * H:
        return {4: (4, 1), 6: (3, 2), 9: (5, 2), 12: (4, 3), 16: (6, 3), 20: (7, 3)}[n]
    if H > 1.7 * W:
        return {4: (1, 4), 6: (2, 3), 9: (2, 5), 12: (3, 4), 16: (3, 6), 20: (3, 7)}[n]
    return (a, b) if W >= H else (b, a)


def read_code(code):
    """-> family, its three colours, and the random stream for its shape."""
    code %= LOOK
    f = code % 64
    fam = TABLE[f] if f < len(TABLE) else TABLE[(code // 64) % len(TABLE)]
    q = (code // 64) % (len(PALS) * 6)
    p = PALS[q // 6]
    a, b, c = ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0))[q % 6]
    return fam, [p[a], p[b], p[c]], random.Random(code)


def _seed(rng):
    return getattr(rng, "seed_no", None) or rng.randrange(1, 10 ** 8)




def _box(pieces):
    xs = [x for p, _ in pieces for r in p for x, _ in r]
    ys = [y for p, _ in pieces for r in p for _, y in r]
    return min(xs), min(ys), max(xs), max(ys)


def _area(p):
    return sum(abs(pc.Area(r)) if pc.Orientation(r) else -abs(pc.Area(r)) for r in p) / K / K


def make_mark(rng, fam):
    """One finished mark: slivers removed, scaled to a unit box round its middle."""
    for _ in range(40):
        got = FAMILIES[fam](rng)
        if not got:
            continue
        pieces = []
        for p, t in got[0]:
            p = grow(grow(p, -0.004), 0.004, True)                           # opens the shape: hair-thin bits vanish
            p = [r for r in p if abs(pc.Area(r)) / K / K > 0.00035]
            p = pc.CleanPolygons(p, K * 0.00003) if p else p
            p = [r for r in p if len(r) > 2]
            if p:
                pieces.append((p, t))
        if not pieces:
            continue
        x0, y0, x1, y1 = _box(pieces)
        s = 1.0 / (max(x1 - x0, y1 - y0) / K)
        cx, cy = (x0 + x1) / 2 / K, (y0 + y1) / 2 / K
        pieces = [([[((x / K - cx) * s, (y / K - cy) * s) for x, y in r] for r in p], t) for p, t in pieces]
        ink = sum(_area(P(*p)) for p, _ in pieces)
        if 0.13 < ink < 0.9 and min((x1 - x0), (y1 - y0)) / max(x1 - x0, y1 - y0) > 0.55:
            return pieces, got[1]
    return make_mark(rng, "dots")


# ---------------------------------------------------------------- clean curves: few points, true arcs
def _bez(p, q):
    a = 1 - q
    k0, k1, k2, k3 = a ** 3, 3 * a * a * q, 3 * a * q * q, q ** 3
    p0, p1, p2, p3 = p
    return (k0 * p0[0] + k1 * p1[0] + k2 * p2[0] + k3 * p3[0], k0 * p0[1] + k1 * p1[1] + k2 * p2[1] + k3 * p3[1])


def _fit(pts, t1, t2, tol, depth=0):
    """Cubic curves through a run of points (Schneider's method)."""
    a, b = pts[0], pts[-1]
    if len(pts) == 2:
        d = math.dist(a, b) / 3
        return [(a, (a[0] + t1[0] * d, a[1] + t1[1] * d), (b[0] + t2[0] * d, b[1] + t2[1] * d), b)]
    u = [0.0]
    for p, q in zip(pts, pts[1:]):
        u.append(u[-1] + math.dist(p, q))
    run = u[-1]
    u = [x / run for x in u]
    worst = best = None
    for _ in range(4):
        c00 = c01 = c11 = x0 = x1 = 0.0
        for p, t in zip(pts, u):
            b1, b2 = 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t)
            e, f = (1 - t) ** 3 + b1, t ** 3 + b2
            A, B = (t1[0] * b1, t1[1] * b1), (t2[0] * b2, t2[1] * b2)
            d = (p[0] - a[0] * e - b[0] * f, p[1] - a[1] * e - b[1] * f)
            c00 += A[0] ** 2 + A[1] ** 2
            c01 += A[0] * B[0] + A[1] * B[1]
            c11 += B[0] ** 2 + B[1] ** 2
            x0 += A[0] * d[0] + A[1] * d[1]
            x1 += B[0] * d[0] + B[1] * d[1]
        det = c00 * c11 - c01 * c01
        L = math.dist(a, b)
        l1, l2 = ((x0 * c11 - x1 * c01) / det, (c00 * x1 - c01 * x0) / det) if abs(det) > 1e-14 else (L / 3, L / 3)
        if l1 < L * 0.01 or l2 < L * 0.01 or max(l1, l2) > run * 0.75:       # handles longer than the piece itself would shoot past a tip
            l1 = l2 = run / 3
        cv = (a, (a[0] + t1[0] * l1, a[1] + t1[1] * l1), (b[0] + t2[0] * l2, b[1] + t2[1] * l2), b)
        errs = [math.dist(_bez(cv, t), p) for p, t in zip(pts, u)]
        worst = max(range(len(errs)), key=errs.__getitem__)
        best = cv
        if errs[worst] < tol:
            return [cv]
        nu = []
        for p, t in zip(pts, u):                                              # better places along the curve
            q = _bez(cv, t)
            d1 = [3 * ((1 - t) ** 2 * (cv[1][i] - cv[0][i]) + 2 * t * (1 - t) * (cv[2][i] - cv[1][i]) + t * t * (cv[3][i] - cv[2][i])) for i in (0, 1)]
            den = d1[0] ** 2 + d1[1] ** 2
            nu.append(min(1, max(0, t - ((q[0] - p[0]) * d1[0] + (q[1] - p[1]) * d1[1]) / den if den else t)))
        u = nu if all(x <= y for x, y in zip(nu, nu[1:])) else u
    if depth > 12:
        return [best]
    k = min(max(1, worst), len(pts) - 2)
    d = (pts[k - 1][0] - pts[k + 1][0], pts[k - 1][1] - pts[k + 1][1])
    m = math.hypot(*d) or 1
    d = (d[0] / m, d[1] / m)
    return _fit(pts[:k + 1], t1, d, tol, depth + 1) + _fit(pts[k:], (-d[0], -d[1]), t2, tol, depth + 1)


def clean_path(ring, path, f):
    """Adds a ring to a path: straight sides stay lines, round parts become a few smooth curves."""
    n = len(ring)
    if n > 11:                                                                # a circle: four exact arcs
        mx, my = (min(x for x, _ in ring) + max(x for x, _ in ring)) / 2, (min(y for _, y in ring) + max(y for _, y in ring)) / 2
        ds = [math.hypot(x - mx, y - my) for x, y in ring]
        R = sum(ds) / n
        if max(ds) - min(ds) < 0.0004 + R * 0.004 and max(math.dist(ring[z - 1], ring[z]) for z in range(n)) < R * 0.5:
            q = R * 0.5522847498
            path.M(*f(mx + R, my))
            path.C(*f(mx + R, my + q), *f(mx + q, my + R), *f(mx, my + R))
            path.C(*f(mx - q, my + R), *f(mx - R, my + q), *f(mx - R, my))
            path.C(*f(mx - R, my - q), *f(mx - q, my - R), *f(mx, my - R))
            path.C(*f(mx + q, my - R), *f(mx + R, my - q), *f(mx + R, my))
            path.Z()
            return
    unit = lambda p, q: ((q[0] - p[0]) / (math.dist(p, q) or 1), (q[1] - p[1]) / (math.dist(p, q) or 1))
    dirs = [unit(ring[i], ring[(i + 1) % n]) for i in range(n)]
    long_ = [math.dist(ring[i], ring[(i + 1) % n]) > 0.03 for i in range(n)]
    cut = []
    for i in range(n):
        a, b = dirs[i - 1], dirs[i]
        ang = abs(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))
        if ang > 0.42 or long_[i - 1] or long_[i]:
            cut.append(i)
    if not cut:
        cut = [0]
        smooth = True
    else:
        smooth = False
    path.M(*f(*ring[cut[0]]))
    for z, i in enumerate(cut):
        j = cut[(z + 1) % len(cut)]
        m = (j - i) % n or n
        run = [ring[(i + q) % n] for q in range(m + 1)]
        if m == 1:
            path.L(*f(*run[-1]))
            continue

        def end(p0, p1, p2):                                                  # direction at the very end, a little ahead of the first chord
            d1, d2 = unit(p0, p1), unit(p1, p2)
            h = math.atan2(d1[0] * d2[1] - d1[1] * d2[0], d1[0] * d2[0] + d1[1] * d2[1]) / 2
            h = max(-0.12, min(0.12, h))
            return d1[0] * math.cos(h) + d1[1] * math.sin(h), -d1[0] * math.sin(h) + d1[1] * math.cos(h)
        if smooth:
            d = unit(run[-2], run[1])
            t1, t2 = d, (-d[0], -d[1])
        elif m == 2:
            t1, t2 = unit(run[0], run[1]), unit(run[2], run[1])
        else:
            t1, t2 = end(*run[:3]), end(run[-1], run[-2], run[-3])
        for a, b, c, d in _fit(run, t1, t2, 0.0003):
            path.C(*f(*b), *f(*c), *f(*d))
    path.Z()


def _union(ps, d):
    c = pc.Pyclipper()
    for p in ps:                                                              # holes keep their direction, so they stay holes
        g = grow(p, d, True)
        if g:
            c.AddPaths(g, pc.PT_SUBJECT, True)
    return c.Execute(UNI, pc.PFT_NONZERO, pc.PFT_NONZERO)


def draw(doc, layer, pieces, cx, cy, size, tones, fade=None):
    f = lambda x, y: (cx + x * size, cy + y * size)
    if fade:
        return _draw_fade(doc, layer, pieces, f, tones, fade)
    by = {}
    for p, t in pieces:                                                       # pieces of one colour that touch become one shape, so no hairline is left between them
        by.setdefault(tones[t], []).append(P(*p))
    for c, ps in by.items():
        a = grow(_union(ps, 0.0014), -0.0006 if len(by) > 1 else -0.0014, True)
        path = Path()
        for r in a:
            clean_path([(x / K, y / K) for x, y in r], path, f)
        if path.cmds:
            doc.add(layer, Shape(path, fill=c, evenodd=True))


def _blend(a, b, t):
    """From one colour to another round the colour wheel, so the middle stays bright instead of turning grey."""
    from .recolor import _from_lch, _lch
    (l0, c0, h0), (l1, c1, h1) = _lch(a), _lch(b)
    if min(c0, c1) < 0.04:
        return mix(a, b, t)
    d = (h1 - h0 + math.pi) % TAU - math.pi
    return _from_lch(l0 + (l1 - l0) * t, c0 + (c1 - c0) * t, (h0 + d * t) % TAU)


def _cut(a, b):
    """a inside b, for outlines whose holes run the other way round."""
    c = pc.Pyclipper()
    c.AddPaths(a, pc.PT_SUBJECT, True)
    c.AddPaths(b, pc.PT_CLIP, True)
    return c.Execute(AND, pc.PFT_EVENODD, pc.PFT_NONZERO)


def dense(a):
    """The outline as smooth curves, then as many points along them (for areas that are cut into steps afterwards)."""
    out = []
    for r in a:
        if len(r) < 3:
            continue
        q = Path()
        clean_path([(x / K, y / K) for x, y in r], q, lambda x, y: (x, y))
        pts = []
        for cmd in q.cmds:
            if cmd[0] in "ML":
                pts.append(cmd[1:])
            elif cmd[0] == "C":
                b = (pts[-1], cmd[1:3], cmd[3:5], cmd[5:7])
                m = max(16, min(48, int(math.dist(b[0], b[3]) * 90)))
                pts += [_bez(b, z / m) for z in range(1, m + 1)]
        out.append([(int(round(x * K)), int(round(y * K))) for x, y in pts])
    return out


def _draw_fade(doc, layer, pieces, f, tones, ang):
    """Every piece runs from its own colour to the next one, in flat steps (stock sites don't take real gradients)."""
    c, s = math.cos(ang), math.sin(ang)
    N = max(22, min(64, int(math.dist(f(0, 0), f(1, 0)) / 32)))
    order = {0: (0, 1), 1: (1, 2), 2: (2, 0), "a": ("a", "b"), "b": ("b", "c"), "c": ("c", "b")}
    whole = {}
    for p, t in pieces:
        whole.setdefault(t, []).append(P(*p))
    for t, ps in whole.items():
        a = grow(_union(ps, 0.0014), -0.0008, True)
        if not a:
            continue
        a = dense(a)
        ts = [(x * c + y * s) / K for r in a for x, y in r]
        lo, hi = min(ts), max(ts)
        c0, c1 = tones[order[t][0]], tones[order[t][1]]
        if c0 == c1:
            c1 = mix(c0, "#FFFFFF", 0.45)
        for i in range(N):
            u = lo + (hi - lo) * i / N if i else lo - 1
            band = P([(u * c - 3 * s, u * s + 3 * c), (u * c + 3 * s, u * s - 3 * c), ((hi + 1) * c + 3 * s, (hi + 1) * s - 3 * c), ((hi + 1) * c - 3 * s, (hi + 1) * s + 3 * c)])
            if i < N - 1:                                                    # runs on under exactly one more step: no line can show, and the outer edge stays even
                v = lo + (hi - lo) * (i + 2) / N + (1 if i > N - 3 else 0)
                band = P([(u * c - 3 * s, u * s + 3 * c), (u * c + 3 * s, u * s - 3 * c), (v * c + 3 * s, v * s - 3 * c), (v * c - 3 * s, v * s + 3 * c)])
            path = Path()
            for r in _cut(a, band):                                      # exact points here: curves fitted step by step wouldn't meet cleanly
                path.M(*f(r[0][0] / K, r[0][1] / K))
                for x, y in r[1:]:
                    path.L(*f(x / K, y / K))
                path.Z()
            if path.cmds:
                doc.add(layer, Shape(path, fill=_blend(c0, c1, i / (N - 1)), evenodd=True))


# ---------------------------------------------------------------- colour
PALS = [["#1F4FE0", "#13B5C8", "#FF8A3D"], ["#E5383B", "#2B2D42", "#F4A261"], ["#0B7A5B", "#7BC043", "#F2B705"], ["#6A3DE8", "#FF5C8A", "#FFB03A"], ["#0F4C5C", "#E36414", "#FB8B24"], ["#D81159", "#218380", "#FFBC42"],
        ["#14213D", "#FCA311", "#7C8DB5"], ["#00796B", "#26C6DA", "#004D54"], ["#B5179E", "#4361EE", "#4CC9F0"], ["#C2452D", "#E9A23B", "#34675C"], ["#22577A", "#38A3A5", "#80ED99"], ["#3D348B", "#F18701", "#7678ED"],
        ["#111827", "#E11D48", "#9CA3AF"], ["#7F4F24", "#A68A64", "#414833"], ["#FF4D3D", "#FFB23E", "#24305E"]]
ONE = ["#1F4FE0", "#E5383B", "#0B7A5B", "#6A3DE8", "#111111", "#D9480F", "#0F4C5C", "#B5179E"]


def _tones(rng, mode, bg, pal=None):
    """Colours for the tone numbers 0-2 and for areas covered once, twice, three times (a, b, c)."""
    dark = luminance(bg) < 0.25
    if mode == "mono":
        c = pal[0]
        t = {0: c, 1: c, 2: c}
        over = (mix(c, bg, 0.62), mix(c, bg, 0.3), c)
    elif mode == "tint":
        c = pal[0]
        t = {0: c, 1: mix(c, bg, 0.36), 2: mix(c, bg, 0.62)}
        over = (mix(c, bg, 0.62), mix(c, bg, 0.3), c)
    else:
        q = pal[:]
        t = dict(enumerate(q))
        over = (q[1], q[0], mix(q[0], "#000000" if not dark else "#FFFFFF", 0.4))
    if dark:
        t = {k: mix(v, "#FFFFFF", 0.3) if luminance(v) < 0.12 else v for k, v in t.items()}
        over = tuple(mix(v, "#FFFFFF", 0.3) if luminance(v) < 0.12 else v for v in over)
    t.update(a=over[0], b=over[1], c=over[2])
    return t


SPREAD = {4: (2, 2), 6: (3, 2), 9: (3, 3), 12: (4, 3), 16: (4, 4), 20: (5, 4)}
ABOUT = {"spin": ("Rotating Petals", "Rotating Abstract Symbols", ["rotation", "flower", "petals", "radial"]), "grid": ("Geometric Tile", "Modular Geometric Symbols", ["grid", "modular", "quarter circle", "shapes"]),
         "stripes": ("Striped", "Striped Abstract Symbols", ["stripes", "lines", "speed", "dynamic"]), "cutout": ("Negative Space", "Negative Space Symbols", ["negative space", "bold", "nature", "energy"]),
         "weave": ("Endless Knot", "Interlaced Knot Symbols", ["knot", "infinity", "loop", "connection"]), "overlap": ("Overlapping", "Overlapping Shape Symbols", ["overlap", "transparent", "harmony", "layers"]),
         "cubes": ("Isometric Cube", "Isometric Cube Symbols", ["cube", "isometric", "blocks", "technology"]), "dots": ("Dotted", "Dotted Abstract Symbols", ["dots", "halftone", "network", "data"]),
         "nature": ("Nature", "Simple Nature Symbols", ["nature", "leaf", "water", "eco"]), "arcs": ("Orbit Ring", "Orbit Ring Symbols", ["rings", "orbit", "circle", "signal"]),
         "crest": ("Shield", "Modern Shield Symbols", ["shield", "security", "protection", "crest"]), "fold": ("Folded Ribbon", "Folded Polygon Symbols", ["fold", "ribbon", "polygon", "hexagon"])}


def _sheet(style, fams, name):
    def make(rng, W, H, pal=None):
        n = rng.choice([4, 6, 9, 9, 12, 12, 16] if fams else [9, 12, 12, 16, 20])
        cols, rows = layout(n, W, H)
        n = cols * rows
        look = "fade" if style == "marks_fade" else rng.choice(["mono", "color", "color", "color", "tint", "tiles", "dark"])
        bg = rng.choice(["#FFFFFF", "#FFFFFF", "#F7F5F0", "#F3F5F8"]) if look != "dark" else rng.choice(["#101421", "#16161A", "#0E2230"])
        doc = Doc(W, H, bg)
        layer = "Symbols"
        doc.layer("Tiles") if look == "tiles" else None
        doc.layer(layer)
        gw, gh = W / (cols + 0.35), H / (rows + 0.35)
        ox, oy = (W - gw * cols) / 2, (H - gh * rows) / 2
        cell = min(gw, gh)
        ink = rng.choice(ONE)
        shared = rng.random() < 0.5
        mode = rng.choice(["color", "tint"]) if look == "dark" else "color" if look == "fade" else look
        fade = rng.choice([0.0, 0.785, math.pi / 2, 2.36]) if look == "fade" else None
        one_look = rng.randrange(len(PALS) * 6)
        order = []
        while len(order) < n:
            q = TABLE[:]
            rng.shuffle(q)
            order += q
        seen, words, used, cells = set(), [], [], []
        for i in range(n):
            fam = fams or order[i]
            for _ in range(24):                                               # no two alike on one sheet
                code = code_for(rng, fam, one_look if shared else None)
                _f, p, mr = read_code(code)
                pieces, word = make_mark(mr, fam)
                key = tuple(sorted((len(p_), t if isinstance(t, int) else 9, round(sum(abs(pc.Area([(int(x * 60), int(y * 60)) for x, y in r])) for r in p_) / 60)) for p_, t in pieces))
                if key not in seen and (words.count(word) == 0 or _ > (10 if len(set(words)) > len(words) * 0.85 else 1)):
                    break
            seen.add(key)
            words.append(word)
            cx, cy = ox + gw * (i % cols + 0.5), oy + gh * (i // cols + 0.5)
            cells.append((cx, cy, cell * 0.42, code))
            if look == "tiles":
                c = p[0] if luminance(p[0]) < 0.5 else p[1]
                s = cell * 0.82
                tile = Path()
                for r in soft(rect(-0.5, -0.5, 0.5, 0.5), 0.2):
                    clean_path([(x / K, y / K) for x, y in r], tile, lambda x, y: (cx + x * s, cy + y * s))
                doc.add("Tiles", Shape(tile, fill=c, evenodd=True))
                draw(doc, layer, pieces, cx, cy, cell * 0.46, _tones(rng, "tint", c, ["#FFFFFF"]))
                used += [c]
            else:
                q = p if mode == "color" else [("#FFFFFF" if look == "dark" and mode == "tint" else ink)]
                t = _tones(rng, mode, bg, q)
                draw(doc, layer, pieces, cx, cy, cell * 0.6, t, fade)
                used += [t[0], t[1]]
        u = list(dict.fromkeys(words))
        what = ABOUT[fams] if fams else ("Abstract", "Abstract Business Symbols", ["variety", "collection", "startup", "technology"])
        many = ", ".join(u[:3])
        full = f"Set Of {n} {what[1]}, {many} Emblems, Simple Geometric Vector Icons For Company Identity, Apps And Startups"
        shorts = [f"Set Of {n} {what[1]}", what[1] + " Set", what[1]]
        desc = f"Set of {n} original {what[1].lower()} without text, drawn as clean flat shapes for company identity, apps and packaging."
        if look == "fade":
            full = full.replace("Simple Geometric Vector Icons", "Bright Gradient Vector Icons")
            desc = desc.replace("clean flat shapes", "smooth colour blends")
        info = _info(style, "Symbols", u, what[2] + (["gradient", "colorful"] if look == "fade" else []), full, shorts, desc, used, bg)
        info["cells"] = cells                                                 # where each mark sits, and its code
        return doc, info
    return make


def _info(style, subject, motifs, tags, full, shorts, desc, cols, bg):
    return {"kind": "ornament", "style": style, "subject": subject, "motifs": [m.lower() for m in motifs[:6]],
            "tags": ["symbol", "emblem", "abstract", "geometric"] + tags + ["icon", "business", "company", "corporate", "identity", "startup", "minimal", "sign", "modern"] + [m.lower() for m in motifs[:4]],
            "colors": [bg] + list(dict.fromkeys(cols))[:8], "bg": bg, "size_class": "design_elements", "title_parts": (full, shorts, desc), "must": ["symbol", "emblem", "corporate identity"], "generic_key": "logo"}


def symbol_one(rng, W, H, pal=None):
    """One large symbol in the middle of a plain page."""
    code = _seed(rng)
    fam, p, mr = read_code(code)
    pieces, word = make_mark(mr, fam)
    look = mr.choice(["color", "color", "color", "color", "bold", "fade"])
    bg = mr.choice(["#FFFFFF", "#FFFFFF", "#F7F5F0", "#F3F5F8"]) if look != "bold" else (p[0] if luminance(p[0]) < 0.45 else "#14213D")
    doc = Doc(W, H, bg)
    t = _tones(mr, "tint", bg, ["#FFFFFF"]) if look == "bold" else _tones(mr, "color", bg, p)
    draw(doc, "Symbol", pieces, W / 2, H / 2, min(W, H) * 0.58, t, 0.785 if look == "fade" else None)
    a = ABOUT[fam]
    full = f"{word} Symbol, {a[0]} Abstract Emblem In {'Bright Gradient' if look == 'fade' else 'Flat'} Colors, Simple Geometric Vector Icon For Company Identity, App Or Startup"
    return doc, _info("symbol_one", word + " Symbol", [word], a[2], full, [f"{word} Symbol", f"Abstract {word} Emblem", "Abstract Symbol"],
                      f"A single original {word.lower()} symbol without text, drawn as clean shapes.", [t[0], t[1]], bg)


def _tile(doc, layer, x, y, w, h, r, c):
    """A rounded panel."""
    q = Path()
    m = max(w, h)
    for ring in soft(rect(-w / m / 2, -h / m / 2, w / m / 2, h / m / 2), min(r / m, w / m / 2.01, h / m / 2.01)) if r else rect(-w / m / 2, -h / m / 2, w / m / 2, h / m / 2):
        clean_path([(u / K, v / K) for u, v in ring], q, lambda u, v: (x + w / 2 + u * m, y + h / 2 + v * m))
    doc.add(layer, Shape(q, fill=c, evenodd=True))


def symbol_board(rng, W, H, pal=None):
    """One symbol shown the way a company would use it: full colour, black, white, one colour, app icon and small sizes."""
    code = _seed(rng)
    fam, p, mr = read_code(code)
    pieces, word = make_mark(mr, fam)
    paper = "#FFFFFF"
    dark = min(p, key=luminance)
    dark = mix(dark, "#0B0F1A", 0.45) if luminance(dark) > 0.08 else dark
    main = p[0] if luminance(p[0]) < 0.5 else p[1] if luminance(p[1]) < 0.5 else dark
    doc = Doc(W, H, "#E9EBEF")
    doc.layer("Panels")
    m = min(W, H)
    g, R = m * 0.022, m * 0.03
    wide = W >= H
    L, S = (W, H) if wide else (H, W)
    big = min(L * 0.56, S * 1.05)
    boxes = [(g, g, big - g, S - 2 * g)]
    x0 = big + g
    rw = L - x0 - g
    rows = 3
    ch = (S - g * (rows + 1)) / rows
    for j in range(rows):
        for i in range(2):
            boxes.append((x0 + i * (rw + g) / 2, g + j * (ch + g), (rw - g) / 2, ch))
    if not wide:
        boxes = [(y, x, h, w) for x, y, w, h in boxes]
    col = _tones(mr, "color", paper, p)
    light = mix(main, "#FFFFFF", 0.86)
    looks = [(paper, col, 0.62, None), (dark, _tones(mr, "color", dark, [q if luminance(q) > 0.16 else mix(q, "#FFFFFF", 0.55) for q in p]), 0.6, None), (paper, _tones(mr, "tint", paper, ["#111111"]), 0.6, None),
             (main, _tones(mr, "tint", main, ["#FFFFFF"]), 0.6, None), (light, _tones(mr, "tint", light, [main]), 0.6, None), ("app", _tones(mr, "tint", main, ["#FFFFFF"]), 0.34, None), ("sizes", col, 0.0, None)]
    for (x, y, w, h), (bg, t, sc, _z) in zip(boxes, looks):
        s, cx, cy = min(w, h), x + w / 2, y + h / 2
        _tile(doc, "Panels", x, y, w, h, R, bg if bg.startswith("#") else paper if bg == "sizes" else mix(main, "#FFFFFF", 0.7))
        if bg == "app":
            a = s * 0.6
            _tile(doc, "Panels", cx - a / 2, cy - a / 2, a, a, a * 0.23, main)
        if bg == "sizes":
            flat = w > h * 0.8
            at = -0.445
            for z in (0.4, 0.22, 0.12):
                q = (at + z / 2) * s * 0.95
                draw(doc, "Symbol", pieces, cx + (q if flat else 0), cy + (0 if flat else q), s * z * 0.9, t)
                at += z + 0.075
        else:
            draw(doc, "Symbol", pieces, cx, cy, s * sc, t)
    a = ABOUT[fam]
    full = f"{word} Symbol Identity Board, {a[0]} Emblem In Full Color, Black, White And App Icon Versions, Company Identity Presentation Template"
    return doc, _info("symbol_board", word + " Symbol Board", [word], ["identity board", "presentation", "app icon", "color versions"] + a[2], full, [f"{word} Symbol Board", "Identity Board", "Emblem Color Versions"],
                      f"One original {word.lower()} symbol in full colour, black, white, a single colour, as an app icon and at small sizes.", p, "#E9EBEF")


def symbol_like(rng, W, H, pal=None):
    """The symbol of this code in the first place, and eight relatives: other colours, a badge, an outline, a blend, and new marks of the same kind."""
    code = _seed(rng) % LOOK
    fam, p, mr = read_code(code)
    pieces, word = make_mark(mr, fam)
    bg = "#FFFFFF"
    doc = Doc(W, H, bg)
    doc.layer("Badges")
    doc.layer("Symbols")
    cols, rows = (3, 3) if max(W, H) < 1.5 * min(W, H) else (4, 2) if W > H else (2, 4)
    if max(W, H) > 1.9 * min(W, H):
        cols, rows = (5, 2) if W > H else (2, 5)
    n = cols * rows
    gw, gh = W / (cols + 0.35), H / (rows + 0.35)
    ox, oy = (W - gw * cols) / 2, (H - gh * rows) / 2
    cell = min(gw, gh)
    look = (code // 64) % (len(PALS) * 6)
    shape = code // 64 // 90
    fresh = []
    own = (word, round(sum(_area(P(*z)) for z, _t in pieces), 2), len(pieces))
    rr = random.Random(code ^ 0x51AE)
    for want in (True, False):                                                # the same subject first, then the same kind
        for _ in range(60):
            if len(fresh) >= n:
                break
            c = TABLE.index(fam) + 64 * (look + 90 * rr.randrange(1, 90000))
            q, w = make_mark(read_code(c)[2], fam)
            key = (w, round(sum(_area(P(*z)) for z, _t in q), 2), len(q))
            if key != own and key not in [z[2] for z in fresh] and (w == word or not want):
                fresh.append((c, q, key))
    recol = [(look // 6 * 6 + z) for z in range(6) if z != look % 6]
    far = [z for z in range(len(PALS) * 6) if z // 6 != look // 6]
    slots = ["self", "swap", "badge", "new", "new", "new", "other", "fade", "new", "new"][:n]
    if n == 8:
        slots = ["self", "swap", "badge", "new", "new", "other", "fade", "new"]
    cells, used, k = [], [], 0
    for i, what in enumerate(slots):
        cx, cy = ox + gw * (i % cols + 0.5), oy + gh * (i // cols + 0.5)
        c, q = code, pieces
        if what in ("swap", "other"):
            c = code % 64 + 64 * ((rr.choice(recol) if what == "swap" else rr.choice(far)) + 90 * shape)
        elif what == "new" and k < len(fresh):
            c, q = fresh[k][0], fresh[k][1]
            k += 1
        if code // 64 // 90 < 1 or code % 64 >= len(TABLE):                   # an ordinary seed that isn't a full code: colours can't be swapped by number
            c = code if what != "new" else c
        cl = read_code(c)[1] if what not in ("swap", "other") else (lambda z: [PALS[z // 6][y] for y in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0))[z % 6]])((c // 64) % (len(PALS) * 6))
        if what == "badge":
            m_ = cl[0] if luminance(cl[0]) < 0.5 else cl[1] if luminance(cl[1]) < 0.5 else "#14213D"
            a = cell * 0.74
            _tile(doc, "Badges", cx - a / 2, cy - a / 2, a, a, a * (0.5 if code % 2 else 0.23), m_)
            draw(doc, "Symbols", q, cx, cy, cell * 0.4, _tones(mr, "tint", m_, ["#FFFFFF"]))
        else:
            draw(doc, "Symbols", q, cx, cy, cell * 0.6, _tones(mr, "color", bg, cl), 0.785 if what == "fade" else None)
        cells.append((cx, cy, cell * 0.42, c))
        used += cl[:2]
    a = ABOUT[fam]
    full = f"{word} Symbol In {n} Versions, {a[0]} Emblem Ideas With Color, Badge And Gradient Options, Geometric Vector Icons For Company Identity"
    info = _info("symbol_like", word + " Symbols", [word], ["versions", "options", "ideas"] + a[2], full, [f"{word} Symbol Versions", a[1] + " Set", a[1]],
                 f"{n} versions of one original {word.lower()} symbol: colours, badge, blend and close relatives.", used, bg)
    info["cells"] = cells
    return doc, info


def symbol_plan(rng, W, H, pal=None):
    """One symbol with its drawing lines: grid, circles and centre lines."""
    fam, _p, rng = read_code(_seed(rng))
    pieces, word = make_mark(rng, fam)
    bg, c, g = rng.choice([("#FFFFFF", "#1F4FE0", "#B9C6E6"), ("#0F2A5C", "#FFFFFF", "#4A6AA8"), ("#F7F5F0", "#E5383B", "#D8CDBB"), ("#12151C", "#FFB23E", "#3F4656"), ("#0B5D4B", "#FFFFFF", "#4C9684")])
    doc = Doc(W, H, bg)
    doc.layer("Grid")
    m = min(W, H)
    S = m * 0.54
    cx, cy = W / 2, H / 2
    st = S / 8
    lw = m * 0.0011
    ln = lambda x0, y0, x1, y1, w=lw, col=g: doc.add("Grid", Shape(Path().M(x0, y0).L(x1, y1), stroke=col, width=w, cap="butt"))
    faint = mix(g, bg, 0.55)
    i = -int(cx / st)
    while cx + i * st < W:
        ln(cx + i * st, 0, cx + i * st, H, lw * 0.8, faint)
        i += 1
    i = -int(cy / st)
    while cy + i * st < H:
        ln(0, cy + i * st, W, cy + i * st, lw * 0.8, faint)
        i += 1
    draw(doc, "Symbol", pieces, cx, cy, S, _tones(rng, "tint", bg, [c]))
    doc.layer("Guides")

    def ring(r):
        q = Path()
        clean_path([(r * math.cos(TAU * z / 120), r * math.sin(TAU * z / 120)) for z in range(120)], q, lambda x, y: (cx + x * S, cy + y * S))
        doc.add("Guides", Shape(q, stroke=g, width=lw * 1.5))
    gl = lambda x0, y0, x1, y1: doc.add("Guides", Shape(Path().M(x0, y0).L(x1, y1), stroke=g, width=lw * 1.5, cap="butt"))
    for r in (0.5, 0.5 * math.sqrt(0.5), 0.25, 0.5 * math.sqrt(2)):
        ring(r)
    e = S * 0.72
    for a in (0, 45, 90, 135):
        x, y = e * math.cos(math.radians(a)), e * math.sin(math.radians(a))
        gl(cx - x, cy - y, cx + x, cy + y)
    h = S / 2
    for d in (-h, h):
        gl(cx + d, cy - e, cx + d, cy + e)
        gl(cx - e, cy + d, cx + e, cy + d)
    full = f"{word} Symbol With Construction Grid And Guide Circles, Geometric Emblem Blueprint, Proportion Drawing For Company Identity Presentation"
    return doc, _info("symbol_plan", word + " Symbol", [word], ["construction grid", "blueprint", "guidelines", "proportion"], full, [f"{word} Symbol On Grid", "Symbol Construction Grid", "Emblem Blueprint"],
                      f"An original {word.lower()} symbol shown with its grid, circles and centre lines.", [c, g], bg)


from . import logos2 as _more  # noqa: E402
FAMILIES.update(_more.NEW)
ABOUT.update(_more.ABOUT)
TABLE.extend(["spin", "grid", "stripes", "cutout", "weave", "overlap", "cubes", "dots", "nature", "arcs", "crest", "fold", "people", "animals", "arrows", "contour", "facets", "homes", "tech", "stars", "food", "care"])   # add new ones at the end only

STYLES = {"symbol_one": "One logo symbol (no text)", "mixed_marks": "Mixed logo symbols (set)", "symbol_like": "One logo in many versions", "symbol_board": "Logo color board (black, white, app icon)", "symbol_plan": "Logo symbol with construction grid",
          "marks_fade": "Gradient logo symbols", "marks_cutout": "Cut-out symbols (negative space)", "marks_spin": "Turning petals and blades",
          "marks_grid": "Quarter circle and tile symbols", "marks_stripes": "Striped shapes", "marks_weave": "Knots and braided rings", "marks_overlap": "Overlapping clear shapes", "marks_cubes": "Isometric cube symbols", "marks_fold": "Folded polygon symbols",
          "marks_dots": "Dot symbols", "marks_nature": "Leaf, water and flower symbols", "marks_arcs": "Orbit ring symbols", "marks_crest": "Modern shields"}
STYLES.update({"marks_" + k: v for k, v in _more.LABELS.items()})
GENERATORS = {"symbol_one": symbol_one, "symbol_plan": symbol_plan, "symbol_board": symbol_board, "symbol_like": symbol_like, "mixed_marks": _sheet("mixed_marks", None, "Mixed"), "marks_fade": _sheet("marks_fade", None, "Gradient")}
GENERATORS.update({"marks_" + k: _sheet("marks_" + k, k, k) for k in FAMILIES})
from . import logos3 as _looks  # noqa: E402
STYLES.update({"symbol_styled": "One logo in a retro or modern look", "symbol_looks": "One logo in 12 looks"})
GENERATORS.update({"symbol_styled": _looks.symbol_styled, "symbol_looks": _looks.symbol_looks})
for _k, _row in enumerate(_looks.LOOKS):
    STYLES["looks_" + _row[0]] = _looks.NAMES[_row[0]][1]
    GENERATORS["looks_" + _row[0]] = _looks.look_sheet(_k)
BY_CODE = ("symbol_one", "symbol_like", "symbol_board", "symbol_plan", "symbol_styled", "symbol_looks")       # styles whose seed is the code of one mark
