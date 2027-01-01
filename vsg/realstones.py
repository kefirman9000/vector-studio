"""Stones as they really look: near black beside pure white, here and there a flash of colour, and no two alike. How light goes through a cut diamond was
worked out beforehand (stonecuts.py); here they are laid down, and set close together as a jeweller does it."""
import base64
import contextvars
import functools
import math
import struct
import zlib

import numpy as np
import pyclipper as pc

from . import clearcuts, params, stonecuts
from .core import mix
from .overprint import SC

TAU = math.tau
FIRE = ["#FF9A5A", "#FFE58A", "#9BF5B8", "#8FE9FF", "#8AA8FF", "#D9A4FF"]
CLEAR = ["#07090C", "#1B252D", "#43545D", "#7C9199", "#B3C6CB", "#DDEAEB", "#F4FAFA", "#FEFEFF"]      # (with a touch of ice)
real = lambda: params.get().word_set >= 34


@functools.lru_cache(maxsize=3)
def _all(kind):
    return _read(stonecuts.DATA[kind], stonecuts.MANY[kind])


def _read(data, many):
    b, at, out = zlib.decompress(base64.b85decode(data)), 0, []
    for _i in range(many):
        levels = []
        for _l in range(stonecuts.LEVELS):
            L, n = [], b[at]
            at += 1
            for _s in range(n):
                shade, m = b[at], b[at + 1]
                at += 2
                R = []
                for _r in range(m):
                    k = b[at]
                    q = struct.unpack_from(f"{2 * k}b", b, at + 1)
                    at += 1 + 2 * k
                    R.append([(q[j] / 120, q[j + 1] / 120) for j in range(0, 2 * k, 2)])
                L.append((shade, R))
            levels.append(L)
        out.append(levels)
    return out


TURN = contextvars.ContextVar("vector_studio_stone_light", default=0)         # how many steps (of clearcuts.PHASES) the stones have rocked on


@functools.lru_cache(maxsize=3)
def _rocking(kind):
    return _read(clearcuts.DATA[kind], clearcuts.LOOKS[kind] * clearcuts.PHASES)


def _clear(kind, x, y, side):
    """The clear stone for this place: those that lie together have the light from nearly the same side, each with a mind of its own."""
    q, n = math.sin(x / side * 9127.13 + y / side * 3571.7) * 43758.5453 % 1.0, clearcuts.PHASES
    step = int(n * ((x + 0.6 * y) / side * 1.3 + 0.55 * q)) + TURN.get()
    return _rocking(kind)[int(q * 977) % clearcuts.LOOKS[kind] * n + step % n]


@functools.lru_cache(maxsize=64)
def shades(C):
    """Eight shades of a stone from its six (a tuple): deeper darks, and all of its colour in the middle."""
    if C[0] == "#39424F":                                                     # (a diamond has none)
        return CLEAR
    out = [mix(C[0], "#000000", 0.62)]
    for v in (0.15, 0.95, 1.75, 2.45, 3.15, 4.05):
        i = int(v)
        out.append(mix(C[i], C[min(5, i + 1)], v - i))
    return out + [mix(C[5], C[4], 0.03)]


def ready(T, C):
    """Make sure that the shades of a stone are painted from dark to light, whichever comes first."""
    S = shades(tuple(C))
    for c in S:
        T.setdefault(c, [])
    if S is CLEAR:
        for c in FIRE:
            T.setdefault(c, [])
    return S


def small(doc_side):
    """How large a stone of the levels is at most, on a page with this short side."""
    return 0.0040 * doc_side, 0.0070 * doc_side, 0.0135 * doc_side, 0.030 * doc_side


def lay(T, kind, x, y, r, C, turn, bright, side, wide=1.0):
    """One stone, r the half of its height. bright: 0 (a dark one) .. 1; wide: how much wider than it was cut; side: the short side of the page."""
    S = ready(T, C)
    if params.get().word_set >= 44 and hasattr(T, "stones"):                  # (Tones.lay makes the other pictures of them that a video needs)
        T.stones.append((kind, x, y, r, C, turn, bright, side, wide))
    level = sum(r > q for q in small(side))
    if params.get().word_set >= 44:                                           # clear ones, with a window that mirrors in them
        lv = _clear(kind, x, y, side)[level]
    else:
        D = _all(kind)
        lv = D[max(0, min(len(D) - 1, int(bright * len(D))))][level]
    c, s = math.cos(turn) * r, math.sin(turn) * r
    if kind == "round":
        n = 18 if r > small(side)[1] else 10
        T[S[0]].append([(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)])
    else:
        h = 0.42 if kind == "long" else 1.0
        T[S[0]].append([(x + c * u * wide - s * v, y + s * u * wide + c * v) for u, v in ((-h, -1), (h, -1), (h, 1), (-h, 1))])
    fire = float(params.get().bd_fire)
    if fire != 1.0:                                                           # more or fewer flashes: single facets take a colour, or lose it
        q = math.sin(x * 12.9898 + y * 78.233) * 43758.5453 % 1.0
        for c_ in FIRE:
            T.setdefault(c_, [])
        out = []
        for i, (shade, R) in enumerate(lv):
            if shade > 7 and q > fire:
                continue
            out.append((shade, R))
            if fire > 1 and 4 <= shade <= 7 and (q + 0.37 * i) % 1.0 < 0.16 * (fire - 1):
                few = [p for p in R if (max(u for u, _v in p) - min(u for u, _v in p)) * (max(v for _u, v in p) - min(v for _u, v in p)) < 0.34]      # (one facet, not the whole stone)
                if few:
                    k = max(1, round(len(few) * 0.25 * min(2.0, fire - 1)))
                    out.append((8 + int(q * 97 + i) % 6, few[int(q * 31) % len(few):][:k]))
                elif R and shade > 4 and (q * 7.31) % 1.0 < 0.06 * (fire - 1):      # (the smallest have no facets to speak of: now and then one that is all colour)
                    out.append((8 + int(q * 97) % 6, R[:1]))
        lv = out
    for shade, R in lv:
        if shade > 7 and S is not CLEAR and fire <= 1:                                      # (a coloured stone shows its own)
            continue
        T[FIRE[shade - 8] if shade > 7 else S[shade]].extend([[(x + c * u * wide - s * v, y + s * u * wide + c * v) for u, v in q] for q in R])


def sheen(x, y, h, g, own=0.26):
    """How bright the stone at this place is: light lies over the whole word in soft bands, and every stone does as it likes."""
    k = float(params.get().bd_cut)
    q = 0.50 + k * 0.20 * math.sin((x + 0.7 * y) / h * 3.1 + 0.6) + k * 0.10 * math.sin((x - 0.5 * y) / h * 7.3)
    return max(0.0, min(0.999, q + k * g.gauss(0, own)))


def pack(F, radii, step=6.5, edge=None):
    """Round stones that fill the letter F as closely as they go: first a row along its edge, then each where it fits most snugly, the large ones first.
    -> [(x, y, radius)], [(x, y, how much room)] of the gaps that are left."""
    from .bling import _inside, bounds, off
    from .jewel import walk
    R = radii[0]
    if not F:
        return [], []
    x0, y0, x1, y1 = [q / SC for q in bounds(F)]
    d = min(R, (radii[1] if len(radii) > 1 else R) * 1.4) / step
    d = max(d, math.sqrt((x1 - x0) * (y1 - y0) / 90000))
    X, Y = np.meshgrid(np.arange(x0, x1 + d, d), np.arange(y0, y1 + d, d))
    P = np.column_stack([X.ravel(), Y.ravel()])
    ok = _inside(P, F)
    E = []
    for r in F:
        for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / SC / (2.5 * d)))
            E += [((ax + (bx - ax) * i / n) / SC, (ay + (by - ay) * i / n) / SC) for i in range(n)]
    E = np.array(E)
    D = np.full(len(P), -1.0)
    I = np.nonzero(ok)[0]
    for i in range(0, len(I), 500):
        q = P[I[i:i + 500]]
        D[I[i:i + 500]] = np.sqrt(((q[:, None, 0] - E[None, :, 0]) ** 2 + (q[:, None, 1] - E[None, :, 1]) ** 2).min(1))
    D = D.reshape(X.shape)
    out = []

    def put(x, y, r):
        out.append((float(x), float(y), float(r)))
        i0, i1 = max(0, int((y - y0 - r - 2.2 * R) / d)), int((y - y0 + r + 2.2 * R) / d) + 2
        j0, j1 = max(0, int((x - x0 - r - 2.2 * R) / d)), int((x - x0 + r + 2.2 * R) / d) + 2
        S = np.s_[i0:i1, j0:j1]
        D[S] = np.minimum(D[S], np.hypot(X[S] - x, Y[S] - y) - r)
    first = edge or R
    for x, y, _u, _v in walk(off(F, -first * 1.02), 2.03 * first, 1):         # the row along the edge
        if all((x - a) ** 2 + (y - b) ** 2 > (1.94 * first) ** 2 for a, b, _r in out):
            put(x, y, first * 0.985)
    for r in radii:
        while True:
            q = np.where(D >= r * 0.985, D, 1e9)
            i = int(q.argmin())
            if q.flat[i] >= 1e9:
                break
            put(X.flat[i], Y.flat[i], min(float(D.flat[i]), r) * 0.985)
    gaps = []
    least = 0.13 * R
    while len(gaps) < 3 * len(out) + 20:                                      # and what no stone fits in
        i = int(D.argmax())
        r = float(D.flat[i])
        if r < least:
            break
        gaps.append((float(X.flat[i]), float(Y.flat[i]), r))
        x, y = X.flat[i], Y.flat[i]
        i0, i1, j0, j1 = max(0, int((y - y0 - R) / d)), int((y - y0 + R) / d) + 2, max(0, int((x - x0 - R) / d)), int((x - x0 + R) / d) + 2
        S = np.s_[i0:i1, j0:j1]
        D[S] = np.minimum(D[S], np.hypot(X[S] - x, Y[S] - y) - r)
    return out, gaps


def rows(F, R):
    """Very small stones, thousands of them: row after row along the edge of the letter F, as they are set by hand, and smaller ones in what is left. -> [(x, y, radius)]"""
    from .bling import _inside, bounds, off
    from .jewel import walk
    if not F:
        return []
    out, cell, k, s = [], {}, 0, 2 * R

    def room(x, y, most):
        """How large a stone at this place can be."""
        i, j = int(x // s), int(y // s)
        for a in (i - 1, i, i + 1):
            for b in (j - 1, j, j + 1):
                for u, v, r in cell.get((a, b), ()):
                    q = math.hypot(x - u, y - v) - r
                    if q < most:
                        most = q
        return most

    def put(x, y, r):
        out.append((x, y, r))
        cell.setdefault((int(x // s), int(y // s)), []).append((x, y, r))
    inner = off(F, -R)
    while inner and k < 400:
        for x, y, _u, _v in walk(inner, 2.0 * R, 1):
            q = room(x, y, R)
            if q > 0.86 * R:
                put(x, y, q)
        k += 1
        inner = off(F, -R * (1 + 1.80 * k))
    for least in (0.62, 0.40):                                                # and into the gaps
        G = off(F, -least * R)
        if not G:
            break
        x0, y0, x1, y1 = [q / SC for q in bounds(G)]
        d = R * 0.30
        X, Y = np.meshgrid(np.arange(x0, x1 + d, d), np.arange(y0, y1 + d, d))
        P = np.column_stack([X.ravel(), Y.ravel()])
        free = np.ones(X.shape, bool)
        n = int(1.7 * R / d) + 2
        for x, y, r in out:
            i, j = int((y - y0) / d), int((x - x0) / d)
            S = np.s_[max(0, i - n):i + n + 1, max(0, j - n):j + n + 1]
            free[S] &= (X[S] - x) ** 2 + (Y[S] - y) ** 2 > (r + least * R) ** 2
        P = P[free.ravel()]
        if len(P):
            P = P[_inside(P, G)]
        for x, y in P.tolist():
            q = room(x, y, least * R * 1.12)
            if q >= least * R * 0.98:
                put(x, y, q)
    return out


def grains(T, gaps, ramp, most):
    """The little beads that a jeweller raises from the metal to hold the stones."""
    for c in (ramp[1], ramp[4], ramp[6]):
        T.setdefault(c, [])
    for x, y, r in gaps:
        r = min(r * 0.92, most)
        ring = lambda a, b, q, n: [(a + q * math.cos(TAU * i / n), b + q * math.sin(TAU * i / n)) for i in range(n)]
        T[ramp[1]].append(ring(x, y, r, 9))
        T[ramp[4]].append(ring(x - 0.08 * r, y - 0.12 * r, 0.74 * r, 8))
        T[ramp[6]].append(ring(x - 0.24 * r, y - 0.32 * r, 0.32 * r, 6))


def face(doc, layer, rng, letters, L, h, box, gem, side):
    """The letters set with stones: packed round ones, large and small ones, square ones without a gap, or long ones in rows."""
    from .bling import Tones, _inside, _join, _ramp, bounds, off
    seen, U, m = [], _join(letters), min(doc.width, doc.height)
    metal = Tones()
    if L.face in ("baguette", "princess"):
        for g in letters:
            g_ = off(g, -0.004 * h)
            if not g_:
                continue
            x0, y0, x1, y1 = [q / SC for q in bounds(g_)]
            T, bars = Tones(), Tones()
            if L.face == "princess":
                a = max(0.074 * h * gem, 0.0105 * side)
                nx, ny = max(1, round((x1 - x0) / a)), max(1, round((y1 - y0) / a))
                a, b = (x1 - x0) / nx, (y1 - y0) / ny
                for j in range(ny):
                    for i in range(nx):
                        x, y = x0 + (i + 0.5) * a, y0 + (j + 0.5) * b
                        lay(T, "square", x, y, 0.488 * b, _ramp(L, x, box), 0.0, sheen(x, y, h, rng), side, a / b)
                        seen.append((x, y, b / 2))
            else:
                b = max(0.118 * h * gem, 0.018 * side)
                ny = max(1, round((y1 - y0) / b))
                b = (y1 - y0) / ny
                bar = 0.055 * b
                for j in range(ny):
                    x, y = x0 - rng.uniform(0, 0.4) * b, y0 + (j + 0.5) * b
                    if j:                                                     # a thin bar of metal between the rows
                        for k, c in ((1.0, L.mt[1]), (0.62, L.mt[4]), (0.20, L.mt[6])):
                            bars.put(c, [(x0, y - b / 2 - bar * k), (x1, y - b / 2 - bar * k), (x1, y - b / 2 + bar * k * 0.6), (x0, y - b / 2 + bar * k * 0.6)])
                    while x < x1:
                        a = b * rng.uniform(0.36, 0.50)
                        lay(T, "long", x + a / 2, y, 0.5 * b - bar * 1.2, _ramp(L, x, box), 0.0 if rng.random() < 0.5 else math.pi, sheen(x, y, h, rng), side, 0.95 * a / 2 / 0.42 / (0.5 * b - bar * 1.2))
                        seen.append((x + a / 2, y + b * rng.uniform(-0.25, 0.25), a / 2))
                        x += a
            T.lay(doc, layer, g_)
            bars.lay(doc, layer, g_)
        q = np.array([p[:2] for p in seen]) if seen else np.zeros((0, 2))
        good = _inside(q, U) if len(q) else []
        return [p for p, o in zip(seen, good) if o]
    T = Tones()
    R = max(0.037 * h * gem, 0.0052 * side)
    radii = (R, 0.80 * R, 0.62 * R, 0.46 * R) if L.face != "clusters" else (2.3 * R, 1.55 * R, 1.05 * R, 0.72 * R, 0.50 * R)
    if L.face == "iced":                                                      # as small as they come: thousands of them
        area = abs(sum(pc.Area(q) for q in U)) / SC ** 2
        R = max(0.0165 * h * gem, 0.0028 * side, math.sqrt(area * 0.80 / math.pi / 5200))
        radii = (R,)
    for g in letters:
        S, gaps = (rows(off(g, -0.003 * h), R), []) if L.face == "iced" else pack(off(g, -0.004 * h), radii, edge=R if L.face == "clusters" else None)
        for x, y, r in S:
            lay(T, "round", x, y, r, _ramp(L, x, box), 0.0, sheen(x, y, h, rng, 0.36 if L.face == "iced" else 0.26) * (0.7 if r > 1.2 * R else 1) + (0.3 if r > 1.2 * R else 0), side)
            seen.append((x, y, r))
        if L.face != "iced":
            grains(metal, gaps, L.mt, 0.30 * R)
    T.lay(doc, layer)
    metal.lay(doc, layer)
    return seen
