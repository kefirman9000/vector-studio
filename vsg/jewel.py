"""What a jeweller does to the bling letters: rims of metal that is really round and mirrors a room, borders of beads, stones or rope, brilliant cut stones
held by claws, an even glow, and frames for a page made in the same way."""
import math
import random

import pyclipper as pc

from . import params
from .core import Shape, mix
from .geoart import AND, SUB
from .overprint import SC

TAU = math.tau
BORDERS = {"auto": "Random", "plain": "Round metal", "double": "Two rails", "beads": "Beaded edge", "stones": "Set with stones", "rope": "Twisted rope", "duo": "Two metals"}
WIDE = {"plain": 1.20, "double": 1.50, "beads": 1.65, "stones": 1.95, "rope": 1.60, "duo": 1.55}
INNER = ["#260C04", "#5E2610", "#A04E24", "#CF7E48", "#F0B48A", "#FFE6D2", "#FFFFFF"], ["#050608", "#23282E", "#5B636C", "#9AA3AB", "#D8DEE2", "#F7F9FA", "#FFFFFF"]      # copper in gold, steel in all others


def _env(u, v, z):
    """What polished metal mirrors: a bright sky, a dark line where it ends, warm ground below. (u, v, z): the way its surface faces (y goes down)."""
    e = -0.88 * v - 0.42 * u + 0.12 * z
    if e > 0.62:
        return 0.80 + 0.20 * min(1.0, (e - 0.62) / 0.22)
    if e > 0.12:
        return 0.55 + 0.25 * (e - 0.12) / 0.50
    if e > -0.10:
        return 0.55 - 1.45 * (0.12 - e)
    if e > -0.55:
        return 0.23 + 0.30 * (-0.10 - e) / 0.45
    return max(0.22, 0.53 - 0.9 * (-0.55 - e))


def _contours(F, w, join=pc.JT_ROUND):
    from .bling import off
    return off(F, w, join)


def tube(T, F, w0, w1, ramp, h, steps=9, join=pc.JT_ROUND, tone=None, wave=0.05, gain=0.0, put=None):
    """A rail of round metal that runs round F, from w0 (outside) in to w1."""
    from . import realstones
    from .bling import BIGGER, Tones, _edges, _even, _facets, _tone
    tone = tone or _tone
    if put and realstones.real():                                             # (on small letters no finer than can be seen)
        steps = max(6, min(round(steps * 1.8), math.ceil((w0 - w1) / (0.00085 * BIGGER.get()))))
    all_, d = T, (w0 - w1) / steps
    long = 0.10 * h
    for i in range(steps):
        a = math.radians(74) * (1 - 2 * (i + 0.5) / steps)                    # how far this strip leans out
        s, c = math.sin(a), math.cos(a)
        P = _contours(F, w0 - i * d, join)
        T = Tones() if put else all_
        if realstones.real():
            for R, u, v, x, y in _facets(_even(P, 0.0004 * h), d * (2.2 if put and i < steps - 1 else 1.10), h):
                T.put(tone(ramp, _env(u * s, v * s, c) + gain + wave * math.sin((x + 0.6 * y) / h * 5.2)), R)
            if put:
                T.lay(*put)
            continue
        for ax, ay, bx, by, u, v in _edges(P):
            q = math.hypot(bx - ax, by - ay)
            n = max(1, min(60, int(q / long)))
            tx, ty = (bx - ax) / q, (by - ay) / q
            m = d * 1.10
            for j in range(n):
                x0, y0, x1, y1 = ax + tx * q * j / n, ay + ty * q * j / n, ax + tx * (q * (j + 1) / n + 0.004 * h), ay + ty * (q * (j + 1) / n + 0.004 * h)
                k = _env(u * s, v * s, c) + gain + wave * math.sin((x0 + 0.6 * y0) / h * 5.2)
                T.put(tone(ramp, k), [(x0, y0), (x1, y1), (x1 - u * m, y1 - v * m), (x0 - u * m, y0 - v * m)])
        if put:
            T.lay(*put)


def grain(doc, layer, F, w0, w1, ramp, h, m, join=pc.JT_ROUND):
    """Fine grain and the marks of the brush on a rail that tube() has laid: along it, as it was polished."""
    import random

    import numpy as np
    from .bling import Tones, _flakes
    P, T = _contours(F, (w0 + w1) / 2, join), Tones()
    w, s = (w0 - w1) / 2, 0.00100 * m
    much = float(params.get().bd_grain)
    if w < 2.2 * s or much < 0.03:
        return
    step = max(2.2 * s, 5.5 * s * 4.2 * s / w) / much
    L = walk(P, step, 3)[:16000]
    if not L:
        return
    Q = np.array(L)
    g = np.random.default_rng(random.Random(f"{len(L)}{Q[0][0]:.1f}").getrandbits(32))
    n = len(Q)
    side = np.concatenate([[1.0 if pc.Orientation(r) else -1.0] * len(walk([r], step, 3)) for r in P])[:n]
    u, v = Q[:, 3] * side, -Q[:, 2] * side
    t = g.uniform(-0.86, 0.86, n)                                             # 1: its outer edge
    a = np.radians(74) * t
    k = np.array([_env(p * q, r * q, c) for p, r, q, c in zip(u, v, np.sin(a), np.cos(a))])
    e = g.exponential(1.0, n)
    k = k + np.where(g.random(n) < 0.58, 0.07 * e, -0.07 * e)
    from .bling import SOLID, scratched
    if SOLID.get():                                                           # (in a video they are lit as they turn)
        x0, y0, x1, y1 = Q[:, 0].min(), Q[:, 1].min(), Q[:, 0].max(), Q[:, 1].max()
        scratched(doc, layer, _contours(F, w0, join), np.column_stack([Q[:, 0] + u * w * t, Q[:, 1] + v * w * t]), g.uniform(3, 11, n) * s, np.arctan2(Q[:, 3], Q[:, 2]), (x0, y0, x1, y1), None, g)
        return
    long = np.where(k > 0.72, g.uniform(4, 13, n), g.uniform(0.9, 2.6, n)) * s
    _flakes(T, ramp, Q[:, 0] + u * w * t, Q[:, 1] + v * w * t, k, long, s * g.uniform(0.3, 0.7, n), np.arctan2(Q[:, 3], Q[:, 2]), g)
    T.lay(doc, layer, _contours(F, w0, join))


def flat(T, F, w0, w1, c, join=pc.JT_ROUND):
    from .bling import _clip
    for r in _clip(_contours(F, w0, join), _contours(F, w1, join), SUB):
        T.setdefault(c, []).append([(x / SC, y / SC) for x, y in r])


def walk(P, step, least=3):
    """Places along closed lines, evenly apart: [(x, y, along x, along y)]."""
    out = []
    for r in P:
        q = [(x / SC, y / SC) for x, y in r]
        S = [0.0]
        for a, b in zip(q, q[1:] + q[:1]):
            S.append(S[-1] + math.dist(a, b))
        n = round(S[-1] / step)
        if n < least:
            continue
        i = 0
        for j in range(n):
            at = S[-1] * j / n
            while S[i + 1] <= at and i < len(q) - 1:
                i += 1
            a, b = q[i], q[(i + 1) % len(q)]
            d = max(1e-9, S[i + 1] - S[i])
            f = (at - S[i]) / d
            out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, (b[0] - a[0]) / d, (b[1] - a[1]) / d))
    return out


def apart(L, d, keep=2):
    """Those of the places L that no other one (but its neighbours in the row) comes nearer than d: where two borders run into one there is one row."""
    cells, out = {}, []
    for i, q in enumerate(L):
        k = int(q[0] // d), int(q[1] // d)
        if all(i - j <= keep and math.dist(q[:2], p[:2]) > 0.6 * d or math.dist(q[:2], p[:2]) > d for u in (-1, 0, 1) for v in (-1, 0, 1) for j, p in cells.get((k[0] + u, k[1] + v), ())):
            out.append(q)
            cells.setdefault(k, []).append((i, q))
    return out


def disc(x, y, r, n=14):
    return [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]


def bead(T, x, y, r, ramp, n=14):
    T.put(ramp[0], disc(x, y, r * 1.10, n))
    T.put(ramp[2], disc(x, y, r, n))
    T.put(ramp[3], disc(x - 0.10 * r, y - 0.13 * r, r * 0.80, n))
    T.put(ramp[4], disc(x - 0.20 * r, y - 0.26 * r, r * 0.52, n - 3))
    T.put(ramp[6], disc(x - 0.28 * r, y - 0.36 * r, r * 0.24, 8))
    T.put(ramp[4], [(x + r * k * math.cos(a), y + r * k * math.sin(a)) for a, k in [(0.55 + 1.1 * i / 6, 0.88) for i in range(7)] + [(1.65 - 1.1 * i / 6, 0.74) for i in range(7)]])


def brilliant(T, x, y, r, C, a0, key=0, fine=2):
    """A round brilliant from above: the girdle, its 16 small slopes, eight kites and stars, and in the table the dark arrows and bright fields of its depth.
    fine: 0 (tiny) .. 2 (large)."""
    from . import realstones
    if realstones.real():
        from .bling import BIGGER
        q = math.sin(key * 12.9898 + 4.1) * 43758.5453
        return realstones.lay(T, "round", x, y, r, C, 0.0, q - math.floor(q), BIGGER.get())
    at = lambda a, q: (x + q * r * math.cos(a), y + q * r * math.sin(a))
    w = lambda i, k: (math.sin((i * 12.9898 + key * 78.233 + k * 37.719) * 1.0) * 43758.5453) % 1.0
    c = lambda v: C[max(0, min(5, int(round(v * 5))))]
    n = 8 if fine else 6
    T.put(C[1], [at(a0 + TAU * i / (2 * n), 1.0) for i in range(2 * n)])
    lit = lambda a: -(0.45 * math.cos(a) + 0.89 * math.sin(a))
    if fine > 1:
        for i in range(2 * n):                                                # the slopes at the edge
            a, b = a0 + TAU * i / (2 * n), a0 + TAU * (i + 1) / (2 * n)
            m = (a + b) / 2
            k = a if i % 2 == 0 else b
            T.put(c(0.42 + 0.34 * lit(m) + (0.18 if i % 2 else -0.16) + 0.30 * (w(i, 1) - 0.5)), [at(a, 0.98), at(b, 0.98), at(k, 0.74)])
    for i in range(n):                                                        # the kites
        m = a0 + TAU * i / n + math.pi / n
        T.put(c(0.60 + 0.34 * lit(m) + 0.28 * (w(i, 2) - 0.5)), [at(m, 0.99 if fine > 1 else 0.96), at(m + math.pi / n, 0.74 if fine > 1 else 0.90), at(m, 0.50), at(m - math.pi / n, 0.74 if fine > 1 else 0.90)])
    for i in range(n):                                                        # the stars between them
        a = a0 + TAU * i / n
        T.put(c(0.50 - 0.30 * lit(a) + 0.40 * (w(i, 3) - 0.5)), [at(a, 0.76 if fine > 1 else 0.88), at(a + math.pi / n, 0.50), at(a - math.pi / n, 0.50)])
    T.put(C[4], [at(a0 + math.pi / n + TAU * i / n, 0.52) for i in range(n)])
    if not fine:
        T.put(C[5], [at(a0 + 3.7 + 0.2 * w(0, 4), 0.46), at(a0 + 4.9, 0.46), at(0, 0.0)])
        T.put(C[2], [at(a0 + 0.8, 0.46), at(a0 + 1.8, 0.46), at(0, 0.0)])
        return
    for i in range(n):                                                        # into its depth: arrows
        a = a0 + TAU * i / n + math.pi / n
        T.put(C[(1, 5, 2, 5, 3, 5, 1, 3)[int(8 * w(i, 5)) % 8]], [at(a - 0.21, 0.40), at(a, 0.50), at(a + 0.21, 0.40), at(a, 0.07)])
    T.put(C[5], disc(x - 0.13 * r, y - 0.17 * r, 0.10 * r, 6))


def claws(T, x, y, r, ramp, a0):
    """Four little beads of metal that hold a stone."""
    for i in range(4):
        a = a0 + TAU * i / 4
        u, v = x + 0.99 * r * math.cos(a), y + 0.99 * r * math.sin(a)
        T.put(ramp[0], disc(u, v, 0.165 * r, 8))
        T.put(ramp[4], disc(u, v, 0.125 * r, 8))
        T.put(ramp[6], disc(u - 0.03 * r, v - 0.04 * r, 0.055 * r, 6))


def rim(doc, layer, F, L, w, h, kind, base, C):
    """The border of the letters F, w wide. base: what of it there is (a ring in a video, all of it in a picture)."""
    from .bling import Tones, _to_path, off
    ramp = L.mt
    join = pc.JT_MITER if getattr(L, "thorny", False) else pc.JT_ROUND
    inn = -0.10 * w
    doc.add(layer, Shape(_to_path(base), fill=ramp[1], evenodd=True))
    ring = None
    lay = lambda T: T.lay(doc, layer, ring)
    T = Tones()
    if kind == "plain":
        tube(T, F, w, 0.80 * w, ramp, h, 2, join, gain=-0.12, put=(doc, layer))
        tube(T, F, 0.80 * w, inn, ramp, h, 10, join, put=(doc, layer))
        if float(params.get().bd_grain) > 1.02:                               # (only when asked for)
            grain(doc, layer, F, 0.80 * w, inn, ramp, h, min(doc.width, doc.height), join)
        lay(T)
    elif kind == "duo":                                                       # a broad edge cut at a slant, a groove, and a thin rail of another metal
        warm = int(ramp[3][1:3], 16) > int(ramp[3][5:7], 16) + 40
        tube(T, F, w, 0.42 * w, ramp, h, 9, join, put=(doc, layer), wave=0.09)
        grain(doc, layer, F, w, 0.42 * w, ramp, h, min(doc.width, doc.height), join)
        T = Tones()
        flat(T, F, 0.42 * w, 0.32 * w, ramp[0], join)
        for c, R in T.items():
            doc.add(layer, Shape(_to_path([[(int(x * SC), int(y * SC)) for x, y in r] for r in R]), fill=c, evenodd=True))
        T = Tones()
        tube(T, F, 0.32 * w, inn, INNER[0 if warm else 1], h, 6, join, put=(doc, layer), wave=0.08)
    elif kind == "double":
        tube(T, F, w, 0.50 * w, ramp, h, 8, join, put=(doc, layer))
        lay(T)
        T = Tones()
        flat(T, F, 0.50 * w, 0.38 * w, ramp[0], join)
        for c, R in T.items():
            doc.add(layer, Shape(_to_path([[(int(x * SC), int(y * SC)) for x, y in r] for r in R]), fill=c, evenodd=True))
        T = Tones()
        tube(T, F, 0.38 * w, inn, ramp, h, 7, join, put=(doc, layer))
        lay(T)
    else:
        lo, hi = (0.12, 0.88) if kind != "rope" else (0.04, 0.96)
        T = Tones()
        flat(T, F, hi * w, lo * w, ramp[0] if kind != "stones" else mix(ramp[0], ramp[1], 0.5), join)
        for c, R in T.items():
            doc.add(layer, Shape(_to_path([[(int(x * SC), int(y * SC)) for x, y in r] for r in R]), fill=c, evenodd=True))
        T = Tones()
        tube(T, F, w, hi * w, ramp, h, 3, join, gain=0.05, put=(doc, layer))
        tube(T, F, lo * w, inn, ramp, h, 4, join, put=(doc, layer))
        lay(T)
        mid, r = off(F, (lo + hi) / 2 * w, join), (hi - lo) / 2 * w
        T = Tones()
        if kind == "beads":
            for x, y, _a, _b in apart(walk(mid, 2.12 * r), 1.75 * r):
                bead(T, x, y, 0.94 * r, ramp)
        elif kind == "stones":
            B, k = Tones(), 0
            for x, y, a, b in apart(walk(mid, 2.14 * r), 1.80 * r):
                k += 1
                brilliant(T, x, y, 0.95 * r, C, math.atan2(b, a) + 0.3 * math.sin(k * 2.4), k, 1 if r > 0.0045 * min(doc.width, doc.height) else 0)
                for s in (-1, 1):                                             # grains between them
                    u, v = x + a * 1.07 * r - b * 0.62 * r * s, y + b * 1.07 * r + a * 0.62 * r * s
                    B.put(ramp[4], disc(u, v, 0.17 * r, 6))
                    B.put(ramp[6], disc(u - 0.03 * r, v - 0.04 * r, 0.07 * r, 5))
            order(T, C, True).lay(doc, layer)
            T = B
        else:
            rope(T, mid, r, ramp)
        T.lay(doc, layer)


def order(T, C, girdle=False):
    """Pieces that lie on one another go in the order they were put: the dark girdle first, the rest as it came."""
    return T


def rope(T, P, r, ramp):
    """Strands that run slantwise over a round cord."""
    for x, y, a, b in apart(walk(P, 0.62 * r), 0.95 * r):
        at = lambda u, v: (x + a * u * r - b * v * r, y + b * u * r + a * v * r)
        for w0, w1, c in ((-0.66, 0.66, ramp[0]), (-0.56, 0.56, ramp[1]), (-0.56, 0.42, ramp[2]), (-0.48, 0.22, ramp[3]), (-0.36, 0.04, ramp[4]), (-0.25, -0.10, ramp[6])):
            k = 1.12 if w1 > 0.4 else 0.92 if w1 > 0.2 else 0.70 if w1 > 0.0 else 0.42
            s = [(0.88 * k * math.sin(math.pi / 2 * j / 4), 0) for j in range(-4, 5)]      # (round at both ends, as a cord is)
            sh = -0.06 * (-b * 0.5 + a * 0.86)
            T.put(c, [at(v * 0.55 + w0 * 0.80 * (1 - 0.55 * (abs(v) / 0.99) ** 3), v + sh) for v, _q in s] + [at(v * 0.55 + w1 * 0.80 * (1 - 0.55 * (abs(v) / 0.99) ** 3), v + sh) for v, _q in s[::-1]])


# ---------------------------------------------------------------- frames for a page
def frame(doc, W, H, a, b, L, C):
    """Two rails and between them stones, a large one and two small ones in turn; at the corners a plate with a big one. a: from the edge, b: how wide."""
    from .bling import Tones, _to_path
    ramp, m = L.mt, min(W, H)
    F = [[(int(x * SC), int(y * SC)) for x, y in ((a + b, a + b), (W - a - b, a + b), (W - a - b, H - a - b), (a + b, H - a - b))]]      # (it grows out from its opening)
    J = pc.JT_MITER
    T = Tones()
    flat(T, F, b, 0.0, ramp[0], J)
    for c, R in T.items():
        doc.add("Wall", Shape(_to_path([[(int(x * SC), int(y * SC)) for x, y in r] for r in R]), fill=c, evenodd=True))
    T, h = Tones(), 0.5 * m
    tube(T, F, b, 0.80 * b, ramp, h, 8, J)
    tube(T, F, 0.20 * b, 0.0, ramp, h, 8, J)
    T.lay(doc, "Wall")
    S, B = Tones(), Tones()
    c, r = a + b / 2, 0.275 * b
    k = 0
    for (ax, ay), (bx, by) in (((c, c), (W - c, c)), ((W - c, c), (W - c, H - c)), ((W - c, H - c), (c, H - c)), ((c, H - c), (c, c))):
        d = math.dist((ax, ay), (bx, by)) - 1.9 * b
        unit = 3.45 * r
        n = max(2, round((d - 2 * r) / unit))
        ux, uy = (bx - ax) / (d + 1.9 * b), (by - ay) / (d + 1.9 * b)
        for i in range(n + 1):
            t = 0.95 * b + r + (d - 2 * r) * i / n
            x, y = ax + ux * t, ay + uy * t
            k += 1
            brilliant(S, x, y, r, C, 0.39 + 0.2 * math.sin(k), k, 2)
            claws(B, x, y, r, ramp, TAU / 8)
            if i < n:
                t += (d - 2 * r) / n / 2
                for s in (-1, 1):
                    x, y = ax + ux * t - uy * s * 0.50 * r, ay + uy * t + ux * s * 0.50 * r
                    brilliant(S, x, y, 0.46 * r, C, 0.2, k + 99 * s, 1)
                for s, q in ((-1, 0.62), (1, 0.62)):
                    bead(B, ax + ux * (t + s * q * r), ay + uy * (t + s * q * r), 0.13 * r, ramp, 8)
    S.lay(doc, "Wall")
    B.lay(doc, "Wall")
    corners(doc, W, H, c, 0.62 * b, L, C)


def corners(doc, W, H, c, r, L, C):
    from .bling import Tones
    ramp = L.mt
    T, S, B = Tones(), Tones(), Tones()
    for sx in (0, 1):
        for sy in (0, 1):
            x, y = (W - c if sx else c), (H - c if sy else c)
            for q, col in ((1.06, ramp[0]), (1.0, ramp[2])):
                T.put(col, disc(x, y, r * q, 40))
            for i in range(40):                                               # a round plate, its edge a rail
                a, b = TAU * i / 40, TAU * (i + 1) / 40 + 0.01
                for j in range(6):
                    s = math.radians(74) * (1 - 2 * (j + 0.5) / 6)
                    u, v = math.cos((a + b) / 2), math.sin((a + b) / 2)
                    from .bling import _tone
                    q0, q1 = r * (1 - 0.042 * j), r * (1 - 0.042 * (j + 1.1))
                    T.put(_tone(ramp, _env(u * math.sin(s), v * math.sin(s), math.cos(s))), [(x + q0 * math.cos(a), y + q0 * math.sin(a)), (x + q0 * math.cos(b), y + q0 * math.sin(b)), (x + q1 * math.cos(b), y + q1 * math.sin(b)), (x + q1 * math.cos(a), y + q1 * math.sin(a))])
            T.put(ramp[0], disc(x, y, 0.75 * r, 32))
            for i in range(12):
                a = TAU * i / 12
                brilliant(S, x + 0.62 * r * math.cos(a), y + 0.62 * r * math.sin(a), 0.135 * r, C, a, i, 0)
            brilliant(S, x, y, 0.45 * r, C, 0.39, sx + 2 * sy, 2)
            claws(B, x, y, 0.45 * r, ramp, TAU / 8)
    T.lay(doc, "Wall")
    S.lay(doc, "Wall")
    B.lay(doc, "Wall")


def carved(doc, W, H, b, L, C):
    """A heavy frame: rails, a row of beads, and between them scrolls that run along with leaves in their bends."""
    from .bling import Tones, _to_path
    ramp, m = L.mt, min(W, H)
    J = pc.JT_MITER
    F = [[(int(x * SC), int(y * SC)) for x, y in ((b, b), (W - b, b), (W - b, H - b), (b, H - b))]]
    doc.add("Wall", Shape(_to_path([[(int(x * SC), int(y * SC)) for x, y in ((-2, -2), (W + 2, -2), (W + 2, H + 2), (-2, H + 2))], F[0][::-1]]), fill=ramp[0], evenodd=True))
    T, h = Tones(), 0.5 * m
    tube(T, F, 1.02 * b, 0.86 * b, ramp, h, 8, J)
    tube(T, F, 0.83 * b, 0.77 * b, ramp, h, 4, J)
    tube(T, F, 0.23 * b, 0.17 * b, ramp, h, 4, J)
    tube(T, F, 0.065 * b, 0.0, ramp, h, 5, J)
    flat(T, F, 0.77 * b, 0.23 * b, mix(ramp[0], ramp[1], 0.55), J)
    solid = T.pop(mix(ramp[0], ramp[1], 0.55))
    doc.add("Wall", Shape(_to_path([[(int(x * SC), int(y * SC)) for x, y in r] for r in solid]), fill=mix(ramp[0], ramp[1], 0.55), evenodd=True))
    T.lay(doc, "Wall")
    B = Tones()
    for x, y, _a, _b in walk(_contours(F, 0.117 * b, J), 0.098 * b):
        bead(B, x, y, 0.040 * b, ramp, 9)
    B.lay(doc, "Wall")
    c, s = 0.50 * b, 0.235 * b
    low, one, two, three = Tones(), Tones(), Tones(), Tones()

    def ribbon(P, w, T_, col, dx=0.0, dy=0.0):
        """A line that thins out: P = [(x, y)], w = its half widths."""
        A, Z = [], []
        for i, (x, y) in enumerate(P):
            (x0, y0), (x1, y1) = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
            d = math.hypot(x1 - x0, y1 - y0) or 1
            nx, ny = -(y1 - y0) / d, (x1 - x0) / d
            A.append((x + nx * w[i] + dx, y + ny * w[i] + dy))
            Z.append((x - nx * w[i] + dx, y - ny * w[i] + dy))
        T_.put(col, A + Z[::-1])
    for (ax, ay), (bx, by) in (((b, c), (W - b, c)), ((W - c, b), (W - c, H - b)), ((W - b, H - c), (b, H - c)), ((c, H - b), (c, b))):
        d = math.dist((ax, ay), (bx, by))
        n = 2 * max(2, round(d / (0.66 * b) / 2))
        ux, uy = (bx - ax) / d, (by - ay) / d
        for i in range(n):
            t, way, up = (i + 0.5) / n, 1 if i < n // 2 else -1, 1 if i % 2 else -1
            x, y, k = ax + (bx - ax) * t, ay + (by - ay) * t, d / n
            at = lambda p, q: (x + ux * way * p * k - uy * up * q * s, y + uy * way * p * k + ux * up * q * s)
            S = [at(-0.62 + 0.62 * j / 8, 0.92 * math.sin(math.pi * (0.5 + j / 8)) * -1.0) for j in range(9)]      # it swings over from the last one ..
            for j in range(1, 27):                                            # .. and rolls up
                w = math.pi * (0.5 - 2.7 * j / 26)
                q = math.exp(-1.55 * j / 26)
                S.append(at(0.0 + 0.40 * q * math.cos(w) * 1.0 + 0.0, 0.0 + 0.92 * q * math.sin(w)))
            wd = [0.150 * s * (0.35 + 0.65 * min(1.0, j / 7)) * (1 - 0.62 * max(0, j - 9) / 25) for j in range(len(S))]
            ribbon(S, [q * 1.55 for q in wd], low, ramp[0])
            ribbon(S, wd, one, ramp[2])
            ribbon(S, [q * 0.70 for q in wd], two, ramp[4], -0.10 * wd[9], -0.20 * wd[9])
            ribbon(S, [q * 0.26 for q in wd], three, ramp[6], -0.20 * wd[9], -0.42 * wd[9])
            ex, ey = S[-1]
            bead(three, ex, ey, 0.17 * s, ramp, 10)
            for p, q, turn, z in ((0.33, 0.70, 0.75, 1.0), (0.44, 0.30, 0.25, 0.85), (-0.40, 0.62, 2.30, 0.80)):      # leaves in the corners it leaves
                lx, ly = at(p, q)
                g = math.atan2(uy, ux) if way > 0 else math.atan2(-uy, -ux)
                g += turn * up * way
                leaf = lambda f, sh=0.0: [(lx + z * s * (u * math.cos(g) - v * f * math.sin(g)) + sh, ly + z * s * (u * math.sin(g) + v * f * math.cos(g)) + sh) for u, v in [(0, 0), (0.18, 0.17), (0.42, 0.20), (0.62, 0.10), (0.80, 0), (0.62, -0.10), (0.42, -0.20), (0.18, -0.17)]]
                low.put(ramp[0], leaf(1.5))
                one.put(ramp[3], leaf(1.0))
                two.put(ramp[5], leaf(0.38, -0.02 * s))
    for q in (low, one, two, three):
        q.lay(doc, "Wall")
    corners(doc, W, H, c, 0.56 * b, L, C)
