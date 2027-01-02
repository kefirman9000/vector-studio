"""Syrup poured over the reference head (vsg/sculpt.py), for the Underground: a foam cup tips over the crown, the syrup lies on the skin as a body of its own, runs
down over the glasses and the face, and drips from the chin. All of it is one solid that turns with the head. The cup, the colours and the way every drip lives are
those of the bling lettering (vsg/drank.py)."""
import math
import random
from types import SimpleNamespace

import numpy as np

from . import anim, drank, params
from . import retro3d  # noqa: F401  (must come first: the modules below are taken in by it)
from . import sculpt as S
from .core import Doc, Path, Shape, circle, hex_to_rgb, mix
from .headart import SEEN, _head
from .headwild import TURN
from .ugkit import Ras

F32, TAU, ease = np.float32, math.tau, drank.ease
CAST = {"gold": "Gold", "silver": "Chrome", "rose": "Rose gold", "black": "Black steel", "marble": "White marble", "bronze": "Bronze"}
ROOM = {"rays": "Beams of light", "smoke": "Colored smoke", "night": "In the dark", "storm": "Stormy sky", "burst": "Explosion", "black": "Plain black", "white": "Plain white"}
STUFF = {"marble": ["#1B1624", "#4C4559", "#8B8398", "#C3BDCB", "#E6E2EA", "#F8F6FA", "#FFFFFF"], "bronze": ["#120804", "#3A1B0D", "#6E3A1E", "#A86637", "#D79A62", "#F4CFA0", "#FFF4E2"]}
CELL, HIGH, ROUND, PAD = 0.005, 500, 640, 72                                  # the syrup laid out flat: rows from the crown down, columns round the head
SKIN = 0.012                                                                  # what lies thinner than this is not there
MIST = {"purple": ["#07020F", "#1A0636", "#3B0F78", "#6A22C4", "#A65CF0", "#E6C6FF"]}


def _metal(kind):
    from .bling import METAL
    return STUFF.get(kind) or METAL[kind]


def _under(D, names):
    """What the syrup lies on: the skin and the glasses. Hair and beard only make it thicker, for how far off they are is not told well away from them."""
    skin = D[0]
    b, glass = skin.copy(), None
    for d, k in zip(D[1:], names[1:]):
        if k == 2:
            glass = d
        else:
            b = np.minimum(b, skin - np.clip(skin - d, 0, 0.055))
    return b if glass is None else S.smin(b, glass, 0.042)


_EVEN, _FAR = {}, {}


def _far(key, solids, names):
    """What the syrup lies on, as a block of true distances. (The modelled head only knows how far off a place is when it is close by; thick syrup reaches further.)"""
    if key not in _FAR:
        _FAR.clear()
        B = S.Block(lambda z: _under(solids(z), names))
        G = B.G.reshape(B.n)
        c, near = F32(S.Block.CELL), 0.040
        D = np.where(G < near, G, F32(9.0))
        for _ in range(9):                                                    # from every place to those round it, step by step
            E = D
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    for k in (-1, 0, 1):
                        n = abs(i) + abs(j) + abs(k)
                        if n:
                            a, b = (tuple(slice(max(0, q * v), None if q * v >= 0 else q * v) for v in (i, j, k)) for q in (1, -1))
                            N = E[b] + c * F32(math.sqrt(n))
                            D = D.copy() if D is E else D
                            np.minimum(D[a], N, out=D[a])
        w = np.clip((G - 0.02) / 0.02, 0, 1)
        B.G = (G * (1 - w) + np.minimum(D, 0.30) * w).ravel().astype(F32)
        _FAR[key] = B
    return _FAR[key]


def _even(key, solids, names):
    """The head without its small hollows and edges: what thick syrup makes of it, for it runs together over them."""
    if key not in _EVEN:
        _EVEN.clear()
        cv = anim.opencv()
        B = _far(key, solids, names)
        G = B.G.reshape(B.n).copy()
        for _ in range(3):                                                    # one way after the other
            G = np.stack([cv.GaussianBlur(q, (0, 0), sigmaX=2.6, sigmaY=0.01) for q in G]).transpose(1, 2, 0)
        _EVEN[key] = (np.ascontiguousarray(G).ravel().astype(F32), np.array(B.n))
    return _EVEN[key]


def _read(G, n, p):
    q = np.clip((p - S.Block.LO.astype(F32)) / F32(S.Block.CELL), 0, (n - 1.001).astype(F32))
    i = q.astype(np.int64)
    t = q - i
    a, b = n[1] * n[2], n[2]
    k = i[:, 0] * a + i[:, 1] * b + i[:, 2]
    x, y, z = t[:, 0], t[:, 1], t[:, 2]
    lo = (G[k] * (1 - z) + G[k + 1] * z) * (1 - y) + (G[k + b] * (1 - z) + G[k + b + 1] * z) * y
    hi = (G[k + a] * (1 - z) + G[k + a + 1] * z) * (1 - y) + (G[k + a + b] * (1 - z) + G[k + a + b + 1] * z) * y
    return lo * (1 - x) + hi * x


class Pour:
    """What stays the same from frame to frame. d: the choices."""

    def __init__(o, W, H, d):
        o.W, o.H, o.d = W, H, d
        g = random.Random(d["seed"])
        o.m = min(W, H) / 2                                                   # units: from the middle of the page, 1 = half its short side; y goes down
        ay = H / 2 / o.m
        tall = min(1.0, max(0.0, (ay - 1.05) / 0.35))
        o.sc = (0.80 + 0.14 * tall + 0.20 * min(1.0, max(0.0, (ay - 1.45) / 0.35))) * d["size"]
        ch = 0.60 + 0.16 * tall
        o.crown = -ay + (0.715 + 0.115 * tall) + 0.22 * max(0.0, ay - 1.0)
        o.mid = o.crown + 0.80 * o.sc
        o.dir = d["dir"]
        o.c = SimpleNamespace(m=2.0, k=1.0, dir=o.dir, ch=ch, roll=o.dir * math.radians(105), kind=d["colour"], cx=0.0, cy=0.0, d=dict(soft=True, real=True, calm=True, cup=True, own=d["seed"] % 100000, double=d["double"]))
        C = drank.Cup(0, 0, ch, o.c.roll, drank.LOOK)
        lx, ly, _w = C.lip()
        o.c.cx, o.c.cy = -o.dir * 0.10 - lx, o.crown - 0.215 - ly
        o.solids, o.names = _head(*d["head"])
        o.key = ("pour", *d["head"])
        o.fat = {"thin": 0, "fat": 1, "huge": 2}[d["blobs"]]
        o.flow = SimpleNamespace(cv=anim.opencv(), h=HIGH, w=ROUND + 2 * PAD, L=[None], d={}, fat=o.fat)
        big, small = ((0.032, 0.046), (0.052, 0.078), (0.080, 0.112))[o.fat], ((0.018, 0.028), (0.028, 0.044), (0.040, 0.060))[o.fat]
        gap = ((0.05, 0.16), (0.08, 0.20), (0.11, 0.26))[o.fat]
        far = {"short": 0.6, "middle": 1.0, "long": 1.3}[d["far"]]
        o.drips = []                                                          # (column, where it begins, how long, how broad, its own moment, side, speed), in cells
        o.lead = g.uniform(0.13, 0.24) * g.choice((-1, 1))                    # one of them runs over the face to the chin
        spot = lambda a: ROUND / 2 + a / TAU * ROUND
        o.drips.append((spot(o.lead), 0.56 / CELL, (1.86 - 0.56) / CELL, 0.80 * g.uniform(*big) / CELL, g.random(), 0.0, 1.0))
        x, turn = spot(o.lead) + (0.10 + g.uniform(*gap)) / CELL, 0
        stop = spot(o.lead) + ROUND - 0.12 / CELL
        while x < stop:
            thick = turn % 2 == 0 or g.random() < 0.25
            w = g.uniform(*(big if thick else small)) / CELL
            x += w
            end = 0.56 + far * ((g.uniform(0.62, 1.45) if g.random() < 0.62 else g.uniform(0.28, 0.6)) if thick else g.uniform(0.16, 0.62))
            if x < stop:
                o.drips.append((x % ROUND, 0.54 / CELL, (end - 0.54) / CELL, w, g.random(), g.uniform(-1, 1), g.uniform(0.8, 1.15)))
            x += w + g.uniform(*gap) / CELL
            turn += 1
        o.balls = None
        if d["balls"] != "none":
            from . import bling, orbs
            from .overprint import SC
            u = lambda P: [(W / 2 + x * o.m, H / 2 + y * o.m) for x, y in P]
            sides = [u([(0.60 * o.sc * math.cos(TAU * i / 40), o.mid - 0.08 * o.sc + 0.80 * o.sc * math.sin(TAU * i / 40)) for i in range(40)]),
                     u([(-0.46 * o.sc, o.mid + 0.3 * o.sc), (0.46 * o.sc, o.mid + 0.3 * o.sc), (0.50 * o.sc, o.mid + 0.95 * o.sc), (1.12 * o.sc, o.mid + 1.25 * o.sc), (1.12 * o.sc, o.mid + 3 * o.sc), (-1.12 * o.sc, o.mid + 3 * o.sc), (-1.12 * o.sc, o.mid + 1.25 * o.sc), (-0.50 * o.sc, o.mid + 0.95 * o.sc)]),
                     u(drank.Cup(o.c.cx, o.c.cy, ch, o.c.roll, drank.LOOK).side(0.02))]
            taken = [(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12) for q in sides for a, b in zip(q, q[1:] + q[:1]) for i in range(12)]
            hits = lambda P: np.any([bling._inside(P, [[(int(x * SC), int(y * SC)) for x, y in q]]) for q in sides], 0)
            st = [bling.STONE[q] for q in ("purple", "sapphire", "ruby", "emerald", "canary", "pink")]
            o.balls = orbs.plan(d["seed"], W, H, d["balls"], taken, hits, st, params.get())
        o.wave = [(n, g.uniform(0, TAU), q) for n, q in ((3, 0.035), (5, 0.028), (9, 0.018), (14, 0.008))]
        n = np.random.default_rng(d["seed"])
        q = n.random((9, 40)).astype(F32)
        q = np.concatenate([q[:, -4:], q, q[:, :4]], 1)
        o.folds = o.flow.cv.resize(q, (ROUND + 2 * PAD, HIGH), interpolation=o.flow.cv.INTER_CUBIC) - 0.5

    # ---- the syrup on the head, laid out flat
    def sheet(o, s):
        """How thick it lies: rows from the crown down, columns round the head."""
        cv, t = o.flow.cv, s["t"]
        wide = ROUND + 2 * PAD
        M = np.zeros((HIGH, wide), np.uint8)
        a = (np.arange(wide) - PAD) / ROUND * TAU
        w = sum(q * np.sin(n * a + p) for n, p, q in o.wave)
        e = ease(s["spread"] / 1.0)
        low = (0.64 + w) * e ** 0.8 / CELL
        high = (s["drain"] * 2.9 + (0.5 * w - 0.12) * min(1.0, 6 * s["drain"])) / CELL if s["drain"] > 0 else np.zeros(wide)
        rows = np.arange(HIGH)[:, None]
        M[(rows < low[None]) & (rows >= high[None])] = 1
        fill = lambda P: cv.fillPoly(M, [np.round(np.array(P) * 16).astype(np.int32)], 1, cv.LINE_8, 4)
        u = 2.4 / 1.6 / CELL
        for x, y, long, r, own, side, fast in o.drips:
            there = 1.0 if t is None else min(1.0, max(0.0, s["run"] * (0.80 + 0.45 * own))) * ease((s["spread"] - 0.45) / 0.35)
            for turn in (-ROUND, 0, ROUND):
                X = x + PAD + turn
                if -40 < X < wide + 40 and there > 0.02:
                    drank.Syrup.dripping(o.flow, M, fill, s, (X, y, long, r, own, side, fast), u, long * there, there, 0)
        r = round((0.020, 0.030, 0.038)[o.fat] / CELL)
        M = cv.morphologyEx(M, cv.MORPH_CLOSE, cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        q = cv.GaussianBlur(M.astype(F32), (0, 0), (2.2, 3.0, 3.8)[o.fat])
        D = cv.distanceTransform((q > 0.5).astype(np.uint8), cv.DIST_L2, 5)
        R = (0.034, 0.050, 0.066)[o.fat] / CELL
        q = np.clip(D / R, 0, 1)
        T = 0.92 * R * np.sqrt(np.maximum(0, 1 - (1 - q) ** 2)) + 0.16 * cv.GaussianBlur(np.minimum(D, 2.4 * R), (0, 0), 0.6 * R)
        T += o.folds * 0.52 * R * np.clip(D / (1.4 * R), 0, 1) * np.clip((rows * CELL - 0.10) / 0.35, 0, 1).astype(F32)
        T = cv.GaussianBlur(T, (0, 0), 2.6) * CELL
        live = s["flow"] * (1 - s["tail"]) * (s["head"] >= 1)
        if live > 0:                                                          # it heaps up where it lands, and rings run out from there
            q = rows * CELL
            n = max(1, round(s.get("secs", 6) * 0.8))
            T += (live * (0.030 * np.exp(-(q / 0.13) ** 2) + 0.0040 * np.sin(TAU * (q / 0.085 - n * (t or 0.0))) * np.exp(-(q / 0.30) ** 2) * np.clip(q / 0.06, 0, 1)) * (D > 0)).astype(F32)
        return T[:, PAD - 1:PAD + ROUND + 2].astype(F32)

    def lies(o, T, p):
        """How thick it lies at the places p of the head."""
        cv = o.flow.cv
        n = 2000
        k = -len(p) % n
        a = np.arctan2(p[:, 0], p[:, 2] + 0.10)
        r = np.hypot(p[:, 0], p[:, 2] + 0.10)
        y = np.where(p[:, 1] > 0.28, 0.5 * np.arctan2(r, np.maximum(p[:, 1] - 0.28, 1e-4)), 0.5 * math.pi / 2 + 0.28 - p[:, 1])      # the way from the crown: round the skull, then straight down
        x, y = (a / TAU + 0.5) * ROUND + 1, y / CELL
        x, y = (np.pad(q.astype(F32), (0, k)).reshape(-1, n) for q in (x, y))
        return cv.remap(T, x, y, cv.INTER_LINEAR, borderMode=cv.BORDER_CONSTANT, borderValue=0).ravel()[:len(p)]

    # ---- what falls: from the cup, and from the chin (seen from where we stand: x to the right, y up, z to us; in measures of the head)
    def falls(o, C, s, M, at):
        view = lambda x, y: ((x - at[0]) / o.sc, -(y - at[1]) / o.sc)
        out, t = {}, s["t"]
        if C is not None and s["flow"] > 0.01 and s["head"] - s["tail"] > 0.02:
            L = drank.Syrup.lip(o.c, C, s)
            if L:
                (xa, ya), (xb, yb) = L[-1]
                x0, y0 = view((xa + xb) / 2, (ya + yb) / 2)
                x1, y1, z1 = M @ np.array([0.0, 0.83, -0.05])
                w0 = math.dist(L[-1][0], L[-1][1]) / 2 / o.sc
                out["rope"] = (x0, y0, w0, x1, y1, z1, s["tail"], s["head"], s["flow"], t or 0.0, max(1, round(s.get("secs", 6) / 3)))
        x, y, long, r, own, _s, fast = o.drips[0]                             # from the chin: the same life as that of the drip that feeds it
        there = 1.0 if t is None else ease((min(1.0, max(0.0, s["run"] * (0.80 + 0.45 * own))) - 0.93) / 0.07) * ease((0.22 - s["drain"]) / 0.12)
        if there > 0.02:
            secs = s.get("secs", 6)
            n = max(1, round(secs / 3.2)) if t is not None else 1
            T = secs / n if t is not None else 3.0
            p = ((t or 0.0) * n + o.d["hang"]) % 1.0
            w = (0.024, 0.036, 0.048)[o.fat]
            A, B = 0.50, 0.76
            drop, neck, bulb = None, 0.62 * w, 1.05 * w
            if p < A:
                e = ease(p / A)
                L, bulb = (0.8 + 2.4 * e) * w, bulb * (0.75 + 0.60 * e)
            elif p < B:
                e = (p - A) / (B - A)
                L, bulb, neck = (3.2 + 8.0 * (0.15 * e + 0.85 * e ** 2.6)) * w, bulb * 1.35, neck * (1 - 0.90 * ease(e))
            else:
                v = (p - B) * T
                L, bulb = (0.8 + 2.4 * math.exp(-v / 0.4) + 3.0 * math.exp(-v / 0.16) * math.cos(7 * v)) * w, bulb * (0.50 + 0.25 * ease(v / 0.6))
                drop = (11.2 * w + 0.5 * v + 2.3 * v * v, 1.05 * 1.35 * w * 0.95 * there)
            a = o.lead
            out["hang"] = (M @ np.array([0.62 * math.sin(a), -0.640, 0.405]), max(0.3 * w, L) * there, neck * there, bulb * there, drop)
        return out

    def loose(o, p, F):
        """How far the places p (seen from here) are from what falls."""
        d = np.full(len(p), 9.0, F32)
        if "rope" in F:
            x0, y0, w0, x1, y1, z1, a, b, flow, t, turns = F["rope"]
            q = np.clip((y0 - p[:, 1]) / max(0.02, y0 - y1), 0, 1.0)
            q = np.clip((-0.35 + np.sqrt(0.1225 + 2.6 * q)) / 1.3, 0.0, 1.0)
            x = x0 + (x1 - x0) * (1 - (1 - q) ** 2.2) + 0.010 * np.sin(TAU * turns * t + 2.2 * q) * q * (1 - q) * 4
            thin = min((0.026, 0.040, 0.056)[o.fat], (0.85, 0.95, 1.15)[o.fat] * w0)
            w = thin + (0.96 * w0 - thin) * np.exp(-(q / 0.26) ** 1.4)
            w = w * (1 + 0.045 * np.sin(TAU * (2.0 * q - turns * 2 * t)) * np.minimum(1, 4 * q) * (1 - q)) * flow ** 0.5
            fall = (y0 - y1)
            if b >= 1:
                w = w + 1.3 * thin * np.exp(-(1 - q) * fall / 0.05)
            else:
                e = (b - q) * fall / thin
                w = np.where(e > 0, w * (1 + 0.75 * np.exp(-((e - 1.7) / 1.5) ** 2)) * np.sqrt(np.maximum(0, 1 - np.maximum(0, 1 - np.maximum(e, 0) / 1.6) ** 2)), -0.02)
            if a > 0:
                w = np.where(q > a, w * np.minimum(1.0, 0.16 + 1.5 * (q - a) / max(0.05, b - a)), -0.02)
            k = np.hypot(p[:, 0] - x, (p[:, 2] - z1) * 1.0) - w
            d = np.maximum(k * (0.55 + 0.35 * np.minimum(1, 2 * q)), np.maximum(p[:, 1] - y0, y1 - 0.03 - p[:, 1]))
        if "hang" in F:
            c, L, neck, bulb, drop = F["hang"]
            r = np.hypot(p[:, 0] - c[0], p[:, 2] - c[2])
            y = c[1] - p[:, 1]
            f = np.clip(y / max(L, 1e-3), 0, 1)
            w = neck * (1 + 1.6 * np.exp(-(np.maximum(y, 0) / (1.6 * bulb + 0.005)) ** 2)) + np.maximum(0, 0.96 * bulb - neck) * np.exp(-((L - np.clip(y, 0, L)) / (1.35 * bulb + 1e-4)) ** 2)
            k = np.where((y > 0) & (y < L), (r - w) * 0.8, np.sqrt(r * r + (y - np.clip(y, 0, L)) ** 2) - np.where(f > 0.5, bulb, w))
            d = np.minimum(d, k)
            if drop:
                y, r1 = drop
                q = (p - np.array([c[0], c[1] - y, c[2]]).astype(F32)) * np.array([1, 0.80, 1], F32)
                d = np.minimum(d, S._len(q) - r1)
        return d

    # ---- the whole of it
    def solid(o, p, M, T, F, exact):
        """(how far off the head is, how far off the syrup) for places seen from here."""
        q = p @ M
        if exact:
            D = o.solids(q)
            a = D.min(0)
            b = _under(D, o.names)
            w = np.clip((b - 0.02) / 0.02, 0, 1)
            on = np.nonzero(w > 0)[0]
            if len(on):
                b[on] = b[on] * (1 - w[on]) + _far(o.key, o.solids, o.names)(q[on]) * w[on]
        else:
            a = S.block(o.key, S.nearest(o.solids))(q)
            b = _far(o.key, o.solids, o.names)(q)
        syrup = np.full(len(p), 9.0, F32)
        near = np.nonzero(b < 0.35)[0]
        if len(near):
            thick = o.lies(T, q[near])
            k = np.clip((thick - 0.004) / 0.035, 0, 1)                         # where it lies thick it bridges what is under it
            G, n = _even(o.key, o.solids, o.names)
            wide = S._grid(q[near], G, S.Block.LO.astype(F32), S.Block.CELL, n) if exact == 2 else _read(G, n, q[near])
            z = S.smin(b[near], b[near] * (1 - k) + (wide - 0.020) * k, 0.0001 + 0.02 * k) - thick + SKIN
            syrup[near] = z
        far = b >= 0.35
        syrup[far] = b[far] - 0.16
        if F:
            on = np.zeros(len(p), bool)                                       # (the way in goes straight ahead: what stands beside it does not matter)
            if "rope" in F:
                x0, y0, w0, x1, y1 = F["rope"][:5]
                on |= (p[:, 0] > min(x0, x1) - w0 - 0.24) & (p[:, 0] < max(x0, x1) + w0 + 0.24) & (p[:, 1] > y1 - 0.12)
            if "hang" in F:
                c = F["hang"][0]
                on |= (np.abs(p[:, 0] - c[0]) < 0.20) & (p[:, 1] < c[1] + 0.12)
            on = np.nonzero(on)[0]
            if len(on):
                syrup[on] = S.smin(syrup[on], o.loose(p[on], F), 0.045)
        return a, syrup

    def look(o, X, Y, M, at, T, F, fast=True):
        """What is seen at every place of the page: marched step by step into the solid."""
        x, y = (X - at[0]) / o.sc, -(Y - at[1]) / o.sc
        sh = X.shape
        P = np.stack([x.ravel(), y.ravel(), np.full(X.size, 1.02)], 1).astype(F32)
        both = lambda p, exact=False: np.minimum(*(lambda a, b: (a, 0.62 * b))(*o.solid(p, M, T, F, exact)))
        clear = lambda p: np.minimum(*o.solid(p, M, T, F, False))
        c = 6                                                                 # first a coarse look: where could it be at all?
        q = P.reshape(*sh, 3)[::c, ::c].reshape(-1, 3).copy()
        low, on = np.full(len(q), 9.0, F32), np.arange(len(q))
        for _ in range(24):
            d = both(q[on])
            low[on] = np.minimum(low[on], d)
            q[on, 2] -= np.maximum(d, 0.012)
            on = on[(d > 0) & (q[on, 2] > -1.2)]
            if not len(on):
                break
        reach = 1.7 * c * abs(float(x[0, 1] - x[0, 0])) + 0.02
        z0 = (low < reach).reshape(X[::c, ::c].shape).repeat(c, 0).repeat(c, 1)[:sh[0], :sh[1]]
        live, hit = np.nonzero(z0.ravel())[0], np.zeros(len(P), bool)
        for _ in range(120):
            d = both(P[live])
            h = d < 0.010
            hit[live[h]] = True
            P[live, 2] -= np.maximum(d, 0.004) * 0.88
            live = live[~h & (P[live, 2] > -1.2)]
            if not len(live):
                break
        on = np.nonzero(hit)[0]
        for i in range(9):                                                    # the last bit exactly
            d = both(P[on], 1)
            P[on, 2] -= np.clip(d, -0.02, 0.05) * 1.1
            if i >= 2:
                on = on[np.abs(d) > 0.0015]
                if not len(on):
                    break
        on = np.nonzero(hit)[0]
        a, b = o.solid(P[on], M, T, F, 2)
        hit[on] = np.minimum(a, b) < 0.030
        on, a, b = on[hit[on]], a[hit[on]], b[hit[on]]
        Q, wet = P[on], b < a
        e = 0.005
        N = []
        for i in range(3):
            z = Q.copy()
            z[:, i] += e
            u, v = o.solid(z, M, T, F, 2)
            N.append(np.where(wet, v - b, u - a))
        N = np.stack(N, 1)
        N[:, 2] = np.maximum(N[:, 2], 1e-3)
        N /= S._len(N)[:, None] + 1e-9
        ao = np.zeros(len(Q))
        for h, w in ((0.05, 1.1), (0.13, 0.9), (0.28, 0.6)):
            ao += w * np.clip(h - clear(Q + N * h), 0, None) / h
        ao = np.clip(ao / 1.8, 0, 1)
        l = np.array([-0.50, 0.66, 0.60])
        l /= np.linalg.norm(l)
        dark, t = np.ones(len(Q)), 0.04
        for _ in range(9):
            dark = np.minimum(dark, np.clip(8 * clear(Q + N * 0.015 + (l * t).astype(F32)) / t, 0, 1))
            t *= 1.42
        out = {}
        W = np.where(wet, 9, o.names[o.solids(Q @ M).argmin(0)])
        for k, v, z in (("nx", N[:, 0], 0), ("ny", N[:, 1], 0), ("nz", N[:, 2], 0), ("ao", ao, 0), ("lit", dark, 0), ("what", W, -1)):
            q = np.full(len(P), z, F32)
            q[on] = v
            out[k] = q.reshape(sh)
        at_ = np.zeros((len(P), 3), F32)
        at_[on] = Q @ M
        out["at"] = at_.reshape(*sh, 3)
        cv = o.flow.cv
        there = (out["what"] >= 0).astype(np.uint8)                           # a gap no wider than a few points is none: a way in that slipped past
        gap = (cv.morphologyEx(there, cv.MORPH_CLOSE, cv.getStructuringElement(cv.MORPH_ELLIPSE, (7, 7))) > 0) & (there == 0)
        if gap.any():
            k = np.maximum(cv.blur(there.astype(F32), (9, 9)), 1e-3)
            for q in ("nx", "ny", "nz", "ao", "lit"):
                out[q] = np.where(gap, cv.blur(out[q].astype(F32), (9, 9)) / k, out[q])
            for i in range(3):
                out["at"][..., i] = np.where(gap, cv.blur(out["at"][..., i], (9, 9)) / k, out["at"][..., i])
            much = cv.blur((out["what"] == 9).astype(F32), (9, 9)) / k > 0.4
            out["what"] = np.where(gap, np.where(much, 9, np.maximum(0, cv.dilate(np.where(out["what"] == 9, 0, out["what"]).astype(F32), np.ones((9, 9), np.uint8)))), out["what"])
        wet = out["what"] == 9                                                # single places that the way in missed take the light of those round them
        for k in ("nx", "ny", "nz", "ao", "lit"):
            for m in (wet, (out["what"] >= 0) & ~wet):
                inner = cv.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
                far = cv.medianBlur(np.where(m, out[k], cv.blur(np.where(m, out[k], 0), (7, 7)) / np.maximum(cv.blur(m.astype(F32), (7, 7)), 1e-3)).astype(F32), 5)
                out[k] = np.where(m & (~inner | (np.abs(out[k] - far) > 0.10) & m), far, out[k])
        return out

    def moment(o, t, secs, show, turned):
        """(the state of it, the cup, how the head is turned, where its middle is)"""
        M, up = turned
        M = M @ S.rx(0.05) @ S.ry(o.d["turn"])
        s = drank.Syrup.state(o.c, t, secs, show)
        s["rock"] *= 0.7
        at = (0.0, o.mid - up)
        o.c.d["up"] = up
        C = None
        if s["gone"] < 0.999:
            C = drank.Syrup.cup(o.c, s)
            C = drank.Cup(C.x + 0.006 * math.sin(TAU * max(1, round(secs / 4)) * (t or 0)), C.y - up, C.h, C.roll, drank.LOOK)
        return s, C, M, at

    def cup(o, C, s):
        """[(rings, colour)] of the cup and of what stands in it, on the page."""
        P = drank.Syrup.cups(o.c, C)
        _q, shade = drank.Syrup.basin(o.c, C, s)
        return P + shade


# ---------------------------------------------------------------- the light: how bright every place is, 0..1, and the colours from dark to light
def _syrup_light(nx, ny, nz, ao, lit):
    """As in the bling lettering: a deep colour, a lamp with a clear edge, a softer one from the other side. (ny: up)"""
    l = drank.LIGHT
    ny = -ny
    f = np.maximum(0, nx * l[0] + ny * l[1] + nz * l[2])
    v = 0.13 + 0.34 * f ** 1.5 * (0.45 + 0.55 * lit) + 0.16 * np.clip(1 - nz, 0, 1) ** 2 * np.clip(0.5 + 0.8 * ny, 0, 1)
    h = l + np.array([0, 0, 1.0])
    h = h / np.linalg.norm(h)
    sp = np.maximum(0, nx * h[0] + ny * h[1] + nz * h[2])
    v = v + 0.66 * np.clip((sp ** 40 - 0.22) * 1.9, 0, 1) * (0.35 + 0.65 * lit)
    rx, ry = 2 * nz * nx, -2 * nz * ny                                        # what it mirrors: a wide soft window above on the left, a strip on the right (ry: up)
    soft = lambda q, a, b: np.clip((q - a) / (b - a), 0, 1)
    window = soft(ry, 0.52, 0.64) * soft(-ry, -0.98, -0.86) * soft(rx, -0.86, -0.74) * soft(-rx, 0.10, 0.22)
    strip = soft(rx, 0.60, 0.70) * soft(-rx, -0.86, -0.78) * soft(ry, -0.35, 0.10) * soft(-ry, -0.75, -0.5)
    v = v + (0.34 * window + 0.17 * strip) * (0.4 + 0.6 * lit) + 0.10 * np.clip(ry - 0.1, 0, 1) * lit
    back = np.maximum(0, nx * 0.72 + ny * 0.40 + nz * 0.50)
    v = v + 0.24 * np.clip((back ** 14 - 0.30) * 1.7, 0, 1)
    return np.clip(1.06 * v * (1 - 0.34 * ao) + 0.015, 0, 0.999)


def _cast_light(kind, nx, ny, nz, ao, lit, p):
    """A head of polished metal mirrors a bright sky, a dark line and warm ground; stone only takes the light."""
    l = np.array([-0.50, 0.66, 0.60])
    l = l / np.linalg.norm(l)
    f = np.clip(nx * l[0] + ny * l[1] + nz * l[2], 0, 1)
    h = l + np.array([0, 0, 1.0])
    h = h / np.linalg.norm(h)
    sp = np.clip(nx * h[0] + ny * h[1] + nz * h[2], 0, 1)
    edge = np.clip(nx * 0.90 + ny * 0.15 - nz * 0.35, 0, 1) ** 1.3
    if kind in STUFF:
        v = 0.10 + 0.66 * f * (0.30 + 0.70 * lit) + 0.10 * np.clip(ny, 0, 1) + 0.26 * edge + (0.22 * np.clip((sp ** 22 - 0.2) * 1.4, 0, 1) if kind == "marble" else 0.42 * np.clip((sp ** 18 - 0.15) * 1.4, 0, 1)) * lit
        if kind == "marble":
            v = v + 0.06
        return np.clip(v * (1 - 0.62 * ao), 0, 0.999)
    rx, ry = 2 * nz * nx, 2 * nz * ny                                         # which way it mirrors
    e = 0.80 * ry - 0.52 * rx + 0.07 * np.sin(5 * p[..., 1] + 3 * nx) + 0.05 * np.sin(8 * p[..., 0] + 4 * ny) - 0.06
    v = np.interp(e, (-1.2, -0.80, -0.52, -0.30, -0.14, -0.04, 0.10, 0.34, 0.55, 0.72, 0.90, 1.15), (0.20, 0.42, 0.50, 0.30, 0.12, 0.16, 0.42, 0.56, 0.66, 0.94, 0.99, 0.72))
    v = 0.70 * v + 0.20 * f * (0.3 + 0.7 * lit) + 0.26 * edge + 0.55 * np.clip((sp ** 70 - 0.35) * 2.4, 0, 1) * lit
    return np.clip(((v - 0.46) * 1.22 + 0.52) * (1 - 0.72 * ao) * (0.74 + 0.26 * lit) + 0.02, 0, 0.999)


def _glass_light(nx, ny, nz, ao, p):
    s = np.abs(p[..., 1] - 0.03 + 0.7 * (p[..., 0] - 0.2 * np.sign(p[..., 0])))
    v = 0.06 + 0.24 * np.clip(0.2 + 0.7 * ny - 0.3 * nx, 0, 1) + 0.30 * np.clip(nx - 0.3, 0, 1)
    v = v + np.where((s < 0.020) & (p[..., 2] > 0.40), 0.62, 0.0) + np.where((s > 0.034) & (s < 0.041) & (p[..., 2] > 0.40), 0.40, 0.0)
    return np.clip(v * (1 - 0.4 * ao), 0, 0.999)


DARK = ["#050408", "#12101A", "#262336", "#4A4662", "#8A86A8", "#D8D6EA", "#FFFFFF"]


def _parts(o, B):
    """[(where it is, how light, its colours)] of the materials, the lowest first."""
    nx, ny, nz, ao, lit, p, w = B["nx"], B["ny"], B["nz"], B["ao"], B["lit"], B["at"], B["what"]
    cast = o.d["cast"]
    C = list(_metal(cast))
    deep = drank.RAMP[o.d["colour"]]                                          # (the syrup shines back into its shadows)
    C[0], C[1], C[2] = mix(C[0], deep[1], 0.45), mix(C[1], deep[2], 0.26), mix(C[2], deep[3], 0.08)
    skin = _cast_light(cast, nx, ny, nz, ao, lit, p)
    hair = np.clip(skin * (0.62 + 0.20 * np.sin(np.arctan2(p[..., 0], p[..., 1] + 0.6) * 70)), 0, 0.999)
    return [("skin", w == 0, skin, C), ("hair", (w == 1) | (w == 3) | (w == 4), hair, C if cast != "marble" else STUFF["marble"]), ("glass", w == 2, _glass_light(nx, ny, nz, ao, p), DARK), ("syrup", w == 9, _syrup_light(nx, ny, nz, ao, lit), drank.RAMP[o.d["colour"]])]


def _lut(C, n=256):
    a = np.array([hex_to_rgb(c) for c in C], np.float32)
    x = np.linspace(0, len(C) - 1, n)
    return np.stack([np.interp(x, np.arange(len(C)), a[:, i]) for i in range(3)], 1)


# ---------------------------------------------------------------- the room
_ROOMS = {}


def _room(d, W, H, doc=None):
    """What is behind it: one of the skies of the bling lettering."""
    from . import bling
    key = (d["room"], d["seed"], W, H, d["colour"])
    if doc is None and key in _ROOMS:
        return _ROOMS[key]
    q = doc if doc is not None else Doc(W, H, "#000000")
    q.layer("Wall")
    r = drank.RAMP[d["colour"]]
    mist = MIST.get(d["colour"]) or [mix(r[0], "#000000", 0.6), mix(r[0], r[1], 0.4), r[1], r[2], r[4], r[5]]
    L = SimpleNamespace(page=None, mist=mist, edge="full", metal="gold", stone="diamond", st=bling.STONE["diamond"], mt=bling.METAL["gold"])
    wall = bling._behind(q, random.Random(d["seed"]), d["room"], W, H, L)
    if hasattr(wall, "ready"):
        wall.ready(q)
    _ROOMS.clear()
    _ROOMS[key] = (getattr(q, "field", None), q.background)
    return _ROOMS[key]


# ---------------------------------------------------------------- a frame
_KEPT = {}


def _keep(W, H, d):
    key = (W, H, repr(sorted(d.items())))
    if key not in _KEPT:
        _KEPT.clear()
        _KEPT[key] = Pour(W, H, d)
    return _KEPT[key]


def _frame(W, H, d, turned, t, secs, w, h):
    cv = anim.opencv()
    o = _keep(W, H, d)
    s, C, M, at = o.moment(t, secs, d["show"], turned)
    field, back = _room(d, W, H)
    if field is not None:
        img = np.ascontiguousarray(field.paint(w, h, t or 0.0, secs, cv)).copy()
    else:
        img = np.empty((h, w, 3), np.uint8)
        img[:] = hex_to_rgb(back)
    k = min(w, h) / 2                                                         # points of the frame for a unit
    n = min(1.0, 600 / min(w, h)) if min(w, h) > 520 else 0.70
    a, b = max(8, round(w * n)), max(8, round(h * n))
    Y, X = np.mgrid[0:b, 0:a].astype(np.float64)
    X, Y = ((X + 0.5) / a * w - w / 2) / k, ((Y + 0.5) / b * h - h / 2) / k
    T = o.sheet(s)
    F = o.falls(C, s, M, at)
    B = o.look(X, Y, M, at, T, F)
    on = B["what"] >= 0
    put = lambda L: [cv.fillPoly(img, [np.round(((np.array(r) * k + (w / 2, h / 2)) - 0.5) * 16).astype(np.int32) for r in R], hex_to_rgb(c), cv.LINE_AA, 4) for R, c in L]
    # its light on the room
    z = cv.GaussianBlur(cv.resize(on.astype(F32), (max(8, w // 8), max(8, h // 8)), interpolation=cv.INTER_AREA), (0, 0), 0.05 * min(w, h) / 8)
    z = cv.resize(z, (w, h), interpolation=cv.INTER_LINEAR)[..., None]
    if sum(hex_to_rgb(back)) < 380:
        glow = np.array(hex_to_rgb(drank.RAMP[d["colour"]][4]), F32)
        img = np.clip(img.astype(F32) * (1 - 0.25 * z) + glow * 0.42 * z, 0, 255).astype(np.uint8)
    if o.balls:
        from . import orbs
        orbs.draw(img, o.balls, t or 0.0, w / W, secs, cv)
    if C is not None:
        put(o.cup(C, s))
    if not on.any():
        return img
    ys, xs = np.nonzero(on.any(1))[0], np.nonzero(on.any(0))[0]
    pad = 4
    j0, j1, i0, i1 = max(0, ys[0] - pad), min(b, ys[-1] + pad + 1), max(0, xs[0] - pad), min(a, xs[-1] + pad + 1)
    y0, y1, x0, x1 = round(j0 / b * h), round(j1 / b * h), round(i0 / a * w), round(i1 / a * w)
    Sx = np.float32([[a / w, 0, (x0 + 0.5) * a / w - 0.5], [0, b / h, (y0 + 0.5) * b / h - 0.5]])
    big = lambda q, how=cv.INTER_LINEAR: cv.warpAffine(q.astype(F32), Sx, (x1 - x0, y1 - y0), flags=how | cv.WARP_INVERSE_MAP, borderMode=cv.BORDER_REPLICATE)
    page = img[y0:y1, x0:x1].astype(F32)
    G = {}
    wet = B["what"] == 9
    for name, M_ in (("dry", on & ~wet), ("wet", wet)):                       # each surface runs on a little beyond its edge, so that the edge can be cut finely
        m = M_.astype(F32)
        q = {}
        for key in ("nx", "ny", "nz", "ao", "lit"):
            soft = 0.75 if name == "dry" and key[0] == "n" else 1.1
            f = cv.GaussianBlur(B[key] * m, (0, 0), soft) / np.maximum(cv.GaussianBlur(m, (0, 0), soft), 1e-4)
            far = cv.GaussianBlur(B[key] * m, (0, 0), 3.0) / np.maximum(cv.GaussianBlur(m, (0, 0), 3.0), 1e-4)
            q[key] = big(np.where(cv.GaussianBlur(m, (0, 0), soft) > 0.05, f, far))
        l = np.sqrt(q["nx"] ** 2 + q["ny"] ** 2 + q["nz"] ** 2) + 1e-6
        q["nx"], q["ny"], q["nz"] = q["nx"] / l, q["ny"] / l, q["nz"] / l
        P_ = np.stack([cv.GaussianBlur(B["at"][..., i] * m, (0, 0), 1.0) / np.maximum(cv.GaussianBlur(m, (0, 0), 1.0), 1e-4) for i in range(3)], 2)
        q["at"] = np.stack([big(P_[..., i]) for i in range(3)], 2)
        G[name] = q
    cut = lambda m, hard=2.4: np.clip((big(cv.GaussianBlur(m.astype(F32), (0, 0), 0.8)) - 0.5) * max(1.2, hard * w / a / 1.6) + 0.5, 0, 1)[..., None]
    all_ = cut(on)
    what = {"skin": (B["what"] == 0) | wet, "hair": (B["what"] == 1) | (B["what"] == 3) | (B["what"] == 4), "glass": B["what"] == 2, "syrup": wet}
    col = page.copy()
    for name in ("skin", "hair", "glass", "syrup"):
        m = what[name]
        if not m.any():
            continue
        q = dict(G["wet" if name == "syrup" else "dry"], what=np.zeros(1))
        q["what"] = np.zeros(q["nx"].shape)
        v, ramp_ = next((v, c) for k_, _m, v, c in _parts(o, q) if k_ == name)
        c = _lut(ramp_)[np.clip(v * 255, 0, 255).astype(np.uint8)]
        e = 1.0 if name == "skin" else cut(m)
        if name == "syrup":                                                   # a fine dark line where it lies on something, as every drop has one
            r = cut(cv.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) & on.astype(np.uint8))
            deep = np.array(hex_to_rgb(mix(ramp_[0], ramp_[1], 0.4)), F32)
            col = col * (1 - 0.55 * r) + deep * 0.55 * r
        col = col * (1 - e) + c * e
    img[y0:y1, x0:x1] = np.clip(page * (1 - all_) + col * all_, 0, 255).astype(np.uint8)
    return img


# ---------------------------------------------------------------- a picture
def _still(doc, d):
    W, H = doc.width, doc.height
    o = Pour(W, H, d)
    s, C, M, at = o.moment(None, 6, d["show"], (np.eye(3), 0.0))
    _room(d, W, H, doc)
    R = Ras(W, H, 940)
    T = o.sheet(s)
    F = o.falls(C, s, M, at)
    B = o.look(R.X, R.Y, M, at, T, F)

    def flat(L, layer):
        for Q, c in L:
            p = Path()
            for r in Q:
                r = [(W / 2 + x * o.m, H / 2 + y * o.m) for x, y in r]
                p.M(*r[0])
                for q in r[1:]:
                    p.L(*q)
                p.Z()
            if Q:
                doc.add(layer, Shape(p, fill=c, evenodd=True))
    if o.balls:
        from . import orbs
        doc.layer("Balls").extend(orbs.shapes(o.balls))
        orbs.look(doc, o.balls)
    flat(o.cup(C, s), "Cup")
    for m in (B["what"] == 9, (B["what"] >= 0) & (B["what"] != 9)):           # every surface evened out by itself
        k = np.maximum(R.blur(m.astype(float), 0.0030), 0.05)
        for q in ("nx", "ny", "nz", "ao", "lit"):
            B[q] = np.where(m, R.blur(np.where(m, B[q], 0), 0.0030) / k, B[q])
    on = B["what"] >= 0
    e = R.cells(on)
    deep = drank.RAMP[d["colour"]]
    for name, m, v, ramp_ in _parts(o, B):
        if not m.any():
            continue
        soft = 0.0036 if name == "syrup" else 0.0024
        g = R.blur(np.where(m, v, 0), soft) / np.maximum(R.blur(m.astype(float), soft), 0.2)
        part = np.minimum(R.cells(m | (on & (B["what"] == 9)) if name == "skin" else m) + R.u * (0.0 if name == "syrup" else 0.45), e)
        part = np.minimum(R.blur(part, 0.0018), e + R.u * 0.3)
        n = 15 if name != "glass" else 9
        lut = _lut(ramp_)
        tone = ["#%02X%02X%02X" % tuple(int(q) for q in lut[min(255, int((i + 0.5) / n * 256))]) for i in range(n)]
        if name == "syrup":
            R.put(doc, "Syrup", np.minimum(part + 0.0032, e), mix(deep[0], deep[1], 0.4), True)
        R.cuts(doc, "Syrup" if name == "syrup" else "Head", g, part, [(i + 1) / n for i in range(n - 1)], tone)


def head_drank(rng, W, H, pal=None):
    from .radiant import _pick
    from .underground import _dial, _moment, _one, _pose, _say
    p = params.get()
    cast, room = _one(rng, "hp_cast", CAST), None
    asked = _pick("hp_room", rng.choice(["rays", "rays", "smoke", "smoke", "storm", "night", "burst"]))
    room = asked if asked in ROOM else "rays"
    view = _one(rng, "ug_view", {"quarter": 1, "front": 1} if p.ug_view == "auto" else SEEN)
    glasses = {"on": True, "off": False, "clear": "clear"}.get(_pick("ug_glasses", "on" if rng.random() < 0.65 else "off"), True)
    grown = _pick("ug_grown", rng.choice(("none", "none", "none", "beard")))
    shape = _pick("ug_head", "auto")
    head = (shape if shape in S.HEADS else "ultimate", grown if grown in ("none", "buzz", "hair", "beard", "both") else "none", glasses, _pick("ug_brow", "auto") == "on")
    colour = _pick("bl_drank", rng.choice(["purple"] * 8 + ["pink", "green"]))
    d = dict(seed=rng.randrange(1 << 30), cast=cast, room=room, head=head, turn=TURN[view] * rng.choice((-1, 1)), dir=rng.choice((-1, 1)), colour=colour if colour in drank.RAMP else "purple",
             double=_pick("bl_cups", rng.choice(["double", "double", "one"])) == "double", blobs=_pick("bl_blobs", rng.choice(["fat", "fat", "huge"])), far=_pick("bl_drips", rng.choice(["middle", "middle", "long", "short"])),
             show=_pick("bl_pours", rng.choice(["story", "steady"])), size=_dial("lt_weight", 0.5, 1.6) ** 0.35, hang=rng.random())
    balls = _pick("bl_balls", rng.choice(["goblet", "goblet", "watch", "crown3", "sack", "disco", "ice", "gob", "diamond", "coin", "eye", "bar"]) if rng.random() < (0.6 if W > 1.15 * H else 0.25) else "none")
    from .orbs import CLEAR, KINDS
    d["balls"] = balls if balls in KINDS and balls != "auto" and balls not in CLEAR else "none"
    d["set"] = (p.ball_many, p.ball_scale, p.ball_move, p.bl_more, p.bl_finish, p.bl_skull, p.ball_trail) if d["balls"] != "none" else None
    d["blobs"], d["far"] = d["blobs"] if d["blobs"] in ("thin", "fat", "huge") else "fat", d["far"] if d["far"] in ("short", "middle", "long") else "middle"
    doc = Doc(W, H, "#000000")
    live = anim.t() is not None
    if live:
        t, secs, turned = anim.t(), anim.seconds() or 6.0, _pose()
        doc.background = _room(d, W, H)[1]
        _moment(doc)

        def paint(w, h):
            from PIL import Image
            k = min(1.0, 1440 / min(w, h))
            im = Image.fromarray(_frame(W, H, d, turned, anim.t() if anim.t() is not None else t, secs, round(w * k), round(h * k)))
            return im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)
        doc.paint = paint
    else:
        _still(doc, d)
    named = CAST[cast]
    worn = " With Sunglasses" if glasses is True else " With Glasses" if glasses else ""
    title = f"Foam Cup Pouring {d['colour'].title()} Syrup Over A {named} Head{worn}, Glossy Dripping Liquid On A 3D Male Portrait Bust, Surreal Hip Hop Poster Art"
    return doc, _say("head_drank", f"{named} Head Under {d['colour'].title()} Syrup", title, ["Dripping Syrup Head", f"Syrup Poured On {named} Bust", "Surreal Drip Portrait"], "Thick syrup poured over a modelled head.",
                     ["syrup", "dripping", "drip", "pour", "liquid", "foam cup", "head", "bust", "portrait", "sculpture", "3d", "hip hop", "surreal", named.lower(), d["colour"]], _metal(cast)[2:5] + drank.RAMP[d["colour"]][2:4], doc.background)
