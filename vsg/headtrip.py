"""A third set of abstract portraits from the reference head (vsg/sculpt.py), for the Underground: ram's horns, a city on top, mushrooms, spikes, coils round it, a face that comes out of a cube, clockwork, a keyhole,
hands over the eyes; and as neon outlines, a swirl, bent stripes, a colour test of dots, torn posters, a reflection in water, a constellation."""
import math
import random

import numpy as np

from . import anim
from . import retro3d  # noqa: F401  (must come first: the modules below are taken in by it)
from . import sculpt as S
from .core import Doc, Path, Shape, circle, luminance, mix
from .headart import SEEN, _alone, _head
from .headdream import _shifted
from .headodd import _main, _moved, _paint, _sets, _view
from .headwild import HUES, TURN, _behind, _tall, _worn
from .ugkit import Ras, ramp, specks

F32 = np.float32
TRIP = {"horns": "Ram's horns", "city": "City on top", "shrooms": "Mushrooms growing on it", "spikes": "Spikes", "coil": "Wrapped in coils", "cube": "A face out of a cube", "gears": "Clockwork inside", "keyhole": "Keyhole", "hands": "Hands over the eyes",
        "neon": "Neon outlines", "swirl": "Swirl", "bent": "Bent stripes", "dots": "Color test dots", "torn": "Torn posters", "water": "Reflected in water", "stars": "Constellation"}
CALLED = {"horns": "Horned Head", "city": "City Head", "shrooms": "Mushroom Head", "spikes": "Spiked Head", "coil": "Head Wrapped In Coils", "cube": "Face Coming Out Of A Cube", "gears": "Clockwork Head", "keyhole": "Keyhole Head", "hands": "Hands Over The Eyes",
          "neon": "Neon Outline Portrait", "swirl": "Swirling Portrait", "bent": "Bent Stripes Portrait", "dots": "Color Test Dots Portrait", "torn": "Torn Poster Portrait", "water": "Portrait Reflected In Water", "stars": "Constellation Portrait"}
WORDS = {"horns": ["horns", "ram", "demon", "devil", "mythical"], "city": ["city", "buildings", "skyline", "urban", "mind"], "shrooms": ["mushroom", "mushrooms", "fungi", "psychedelic", "nature"], "spikes": ["spikes", "punk", "thorns"], "coil": ["coils", "wrapped", "tube", "snake"],
         "cube": ["cube", "box", "emerging", "geometric"], "gears": ["gears", "clockwork", "steampunk", "machine", "robot"], "keyhole": ["keyhole", "secret", "lock", "mystery"], "hands": ["hands", "covered eyes", "blind", "hidden"],
         "neon": ["neon", "outline", "glowing", "line art"], "swirl": ["swirl", "vortex", "hypnotic", "psychedelic"], "bent": ["stripes", "op art", "optical illusion", "lines"], "dots": ["dots", "circles", "color blind test", "pointillism"],
         "torn": ["torn paper", "ripped poster", "collage", "layers"], "water": ["reflection", "water", "lake", "mirror"], "stars": ["constellation", "stars", "space", "night sky", "zodiac"]}
FLOATS = ("swirl", "dots", "stars", "cube")                                     # better without a neck
CLEAN = tuple(k for k in TRIP if k not in ("neon", "swirl", "torn", "water"))


def _roots(f, D, c):
    """Where rays from c in the directions D leave the head."""
    t = np.linspace(0.15, 1.20, 90).astype(F32)
    d = f((c[None, None] + D[:, None] * t[None, :, None]).reshape(-1, 3).astype(F32)).reshape(len(D), -1)
    i = np.array([np.nonzero(r < 0)[0][-1] if (r < 0).any() else 0 for r in d])
    i = np.minimum(i, len(t) - 2)
    a, b = d[np.arange(len(D)), i], d[np.arange(len(D)), i + 1]
    s = t[i] + (t[1] - t[0]) * np.clip(-a / np.where(np.abs(b - a) < 1e-6, 1, b - a), 0, 1)
    return (c + D * s[:, None]).astype(F32)


def _sprout(f, seed, n, keep, reach):
    """Things that grow out of the head: p -> (along, aside, which one) for the two nearest."""
    g = np.random.default_rng(seed)
    k = np.arange(n) + 0.5
    y, a = 1 - 2 * k / n, k * 2.39996 + g.uniform(0, 6)
    r = np.sqrt(1 - y * y)
    D = np.stack([r * np.cos(a), y, r * np.sin(a)], 1) + g.normal(0, 0.05, (n, 3))
    D = (D / np.linalg.norm(D, axis=1)[:, None]).astype(F32)
    B = _roots(f, D, S.V(0, 0.12, -0.08).astype(F32))
    ok = keep(B)
    B, D = B[ok], D[ok]
    long = g.uniform(0.7, 1.25, len(B)).astype(F32)
    M = B + D * F32(reach * 0.45)

    def near(p):
        q = ((p[:, None] - M[None]) ** 2).sum(2)
        out = []
        for _ in range(2):
            i = q.argmin(1)
            v = p - B[i]
            h = (v * D[i]).sum(1)
            out.append((h, np.sqrt(np.maximum((v * v).sum(1) - h * h, 0)), i, long[i]))
            q[np.arange(len(p)), i] = 99
        return out
    return near


def _solid(kind, worn, alone, seed, wild):
    solids, names = _head(*worn, alone=alone)
    g = np.random.default_rng(seed)
    f = lambda p: solids(p).min(0)
    plain = lambda p: names[solids(p).argmin(0)]
    if kind in ("spikes", "shrooms"):
        far = 0.30 * wild ** 0.6 if kind == "spikes" else 0.27 * wild ** 0.5
        face = lambda B: ~((B[:, 2] > 0.18) & (B[:, 1] < 0.36)) & (B[:, 1] > (-0.40 if kind == "spikes" else 0.05)) & ~((np.abs(B[:, 0]) > 0.33) & (np.abs(B[:, 1] + 0.10) < 0.24))
        near = _sprout(f, seed, 160 if kind == "spikes" else 92, face, far)

        def grown(p):
            """(how far, which part)"""
            best, k = np.full(len(p), 9.0, F32), np.zeros(len(p), int)
            for h, r, i, ln in near(p):
                if kind == "spikes":
                    L = far * ln
                    d = np.maximum((r - 0.070 * np.clip(1 - h / L, 0, 1)) * 0.96, np.maximum(-h - 0.05, h - L))
                    m = np.where(h > L * 0.55, 5, 4)
                else:
                    L = far * ln * 0.62
                    c = 0.105 * ln
                    stem = np.maximum(r - 0.026 - 0.012 * np.clip(1 - h / L, 0, 1), np.maximum(-h - 0.05, h - L))
                    cap = np.maximum((np.sqrt((r / c) ** 2 + ((h - L) / (c * 0.85)) ** 2) - 1) * c * 0.8, L - 0.008 - h)
                    d = np.minimum(stem, cap)
                    m = np.where(cap < stem, 5, 3)
                    u = np.cos(r / c * 7.5) * np.cos(h / c * 9 + i * 2.1)
                    m = np.where((cap < stem) & (u > 0.55), 1, m)
                k = np.where(d < best, m, k)
                best = np.minimum(best, d)
            return best, k

        def dist(p):
            d = f(p)
            on = np.nonzero(d < far * 1.7 + 0.05)[0]
            e = np.full(len(p), 9.0, F32)
            if len(on):
                e[on] = np.concatenate([grown(q)[0] for q in np.array_split(p[on], max(1, len(on) // 30000))])
            e = np.where(d < far * 1.7 + 0.05, e, d - far * 1.7)
            return S.smin(d, e, 0.025) * 0.80

        def what(p):
            b, k = grown(p)
            return np.where(b < f(p), np.where(k == 3, 7, np.where(k == 1, 8, k)), plain(p))
        return dist, what
    if kind == "horns":
        n = 15
        t = np.linspace(-0.45, 5.3 * min(1.15, 0.45 + 0.55 * wild), n)
        rad = 0.375 * np.exp(-0.155 * np.clip(t, 0, None))
        C = np.stack([0.24 + 0.115 * (t + 0.45), 0.36 + rad * np.cos(t), -0.10 - rad * np.sin(t)], 1)
        w = 0.128 * (1 - np.linspace(0, 1, n)) ** 0.75 + 0.012

        def horn(p):
            s = S.sym(p)
            best, k = np.full(len(p), 9.0, F32), np.zeros(len(p))
            for i in range(n - 1):
                d = S.cone(s, tuple(C[i]), tuple(C[i + 1]), w[i], w[i + 1])
                v = C[i + 1] - C[i]
                along = i + np.clip(((s - C[i].astype(F32)) @ v.astype(F32)) / (v @ v), 0, 1)
                k = np.where(d < best, along, k)
                best = np.minimum(best, d)
            return best + 0.010 * np.sin(k * 6.3) * (k < n - 2.5), k
        return (lambda p: S.smin(f(p), horn(p)[0], 0.035) * 0.85), (lambda p: (lambda h, k: np.where(h < f(p), np.where(np.sin(k * 6.3) > 0.35, 4, 5), plain(p)))(*horn(p)))
    if kind == "city":
        base, c = 0.235, 0.142
        G = np.arange(-7, 8)
        X, Z = np.meshgrid(G * c, G * c - 0.06, indexing="ij")
        inside = f(np.stack([X.ravel(), np.full(X.size, base), Z.ravel()], 1).astype(F32)).reshape(X.shape) < -0.055
        tall = (0.10 + g.uniform(0, 1, X.shape) ** 1.6 * 0.60 * wild ** 0.6) * (1.12 - 0.9 * np.hypot(X, Z + 0.06))
        tall = np.where(inside, np.maximum(tall, 0.05), -0.3).astype(F32)
        half = g.uniform(0.044, 0.060, X.shape).astype(F32)

        def town(p):
            i, j = np.clip(np.round(p[:, 0] / c).astype(int) + 7, 0, 14), np.clip(np.round((p[:, 2] + 0.06) / c).astype(int) + 7, 0, 14)
            x, z = np.abs(p[:, 0] - (i - 7) * F32(c)), np.abs(p[:, 2] + 0.06 - (j - 7) * F32(c))
            h = p[:, 1] - base - tall[i, j]
            own = np.maximum(np.maximum(x, z) - half[i, j], h)
            step = np.maximum(np.maximum(x, z) - half[i, j] * 0.55, h - 0.045)        # set back at the top
            own = np.minimum(own, step)
            return np.minimum(own, np.maximum(0.076 - np.maximum(x, z), 0.012)), i, j, h
        ground = lambda p: S.smax(f(p), p[:, 1] - base, 0.012)

        def dist(p):
            t = np.maximum(town(p)[0], -(p[:, 1] - base) - 0.05)
            return np.minimum(ground(p), np.where(p[:, 1] < base + 0.95, t, p[:, 1] - base - 0.90)) * 0.9

        def what(p):
            t, i, j, h = town(p)
            a, b = np.abs(p[:, 0] - (i - 7) * c), np.abs(p[:, 2] + 0.06 - (j - 7) * c)
            side = np.where(a > b, p[:, 2] + 0.06 - (j - 7) * c, p[:, 0] - (i - 7) * c)
            u, v = side / 0.026 + 0.5, (p[:, 1] - base) / 0.046
            lit = (np.abs(u - np.round(u)) > 0.22) & (np.abs(v - np.round(v)) < 0.27) & (h < -0.012) & (np.sin(np.floor(v + 0.5) * 12.9 + np.round(u) * 4.1 + i * 7.7 + j * 3.3) > -0.25)
            return np.where((t < ground(p)) & (p[:, 1] > base + 0.004), np.where(lit, 5, 4), np.where(p[:, 1] > base - 0.006, 6, plain(p)))
        return dist, what
    if kind == "coil":
        pitch, r = 0.40, 0.062

        def tube(p):
            a = np.arctan2(p[:, 0], p[:, 2] + 0.08) / math.tau
            h = (p[:, 1] - 0.255) / pitch - a
            d = np.sqrt((f(p) - 0.030) ** 2 + ((h - np.round(h)) * pitch * 0.96) ** 2) - r
            return np.maximum(d, np.maximum(p[:, 1] - 0.74, -1.02 - p[:, 1])), a + np.round(h)
        return (lambda p: np.minimum(f(p), tube(p)[0]) * 0.70), (lambda p: (lambda d, a: np.where(d < f(p), np.where(np.sin(a * 82) > 0.1, 5, 4), plain(p)))(*tube(p)))
    if kind == "cube":
        s = 0.68 * min(1.10, 0.8 + 0.2 * wild)

        def box(p):
            q = np.abs(p - S.V(0, -0.02, -0.38).astype(F32)) - F32(s - 0.03)
            return np.sqrt((np.maximum(q, 0) ** 2).sum(1)) + np.minimum(q.max(1), 0) - 0.03
        return (lambda p: S.smin(f(p), box(p), 0.13)), (lambda p: np.where(box(p) < f(p), 4, plain(p)))
    if kind == "gears":
        t = (anim.t() or 0.0) if anim.t() is not None else 0.13
        m = 0.0185                                                             # radius per tooth: so they mesh
        G = [(0.02, 0.12, 14, 1, 0.250, 5)]
        for ang, n, par, z, c in ((-1.95, 9, 0, 0.250, 4), (-0.75, 11, 0, 0.250, 4), (-1.25, 8, 1, 0.250, 5), (1.15, 8, 0, 0.250, 4), (2.35, 7, 0, 0.250, 4), (-1.9, 10, 2, 0.250, 5)):
            q = G[par]
            R = (n + q[2]) * m
            G.append((q[0] + R * math.cos(ang), q[1] + R * math.sin(ang), n, -q[3], z, c))

        def wheels(p):
            best, k = np.full(len(p), 9.0, F32), np.zeros(len(p), int)
            for x, y, n, way, z, c in G:
                u, v = p[:, 0] - x, p[:, 1] - y
                r = np.sqrt(u * u + v * v)
                a = np.arctan2(v, u) - way * math.tau * 12 * t / n + (0 if way > 0 else math.pi / n)
                rim = r - n * m - 0.020 * np.clip(np.sin(a * n) * 2.2, -1, 1)
                spoke = np.maximum(np.maximum(0.40 * n * m - r, r - 0.72 * n * m), 0.030 - np.abs(np.sin(a * 2)) * r) if n > 9 else 0.022 - r
                d = np.maximum(np.maximum(rim, spoke if n <= 9 else -np.minimum(np.minimum(r - 0.36 * n * m, 0.76 * n * m - r), np.abs(np.sin(a * 2.0)) * r * 0.5 - 0.020)), np.abs(p[:, 2] - z) - 0.040)
                k = np.where(d < best, c, k)
                best = np.minimum(best, d)
            return best, k
        bowl = lambda p: np.maximum(S.ell(np.stack([p[:, 0], p[:, 1] + 0.05, 0 * p[:, 2]], 1), (0, 0, 0), (0.385, 0.55, 0.36)), 0.14 - p[:, 2])
        inside = lambda p: S.ell(np.stack([p[:, 0], p[:, 1] + 0.05, 0 * p[:, 2]], 1), (0, 0, 0), (0.392, 0.557, 0.36))
        W = lambda p: np.maximum(wheels(p)[0], inside(p))
        return (lambda p: np.minimum(S.smax(f(p), -bowl(p), 0.018), W(p)) * 0.72), (lambda p: np.where(W(p) < 0.006, wheels(p)[1], np.where(bowl(p) < 0.010, 6, plain(p))))
    if kind == "keyhole":
        def hole(p):
            x, y = np.abs(p[:, 0]), p[:, 1] - 0.02 - 0.08 * p[:, 2]
            ring = np.sqrt(x * x + (y - 0.17) ** 2) - 0.175
            leg = np.maximum((x - 0.075 - 0.24 * (0.17 - y)) * 0.97, np.maximum(-0.43 - y, y - 0.17))
            return np.minimum(ring, leg)
        return (lambda p: S.smax(f(p), -hole(p), 0.022)), (lambda p: np.where(hole(p) < 0.010, 5, plain(p)))
    if kind == "hands":
        s = 0.60
        from . import handpose
        real = handpose.on()
        two, lay = [], S.hand_parts("reach")
        for q in (-1, 1):
            M = S.rz(q * 0.34) @ S.ry(math.pi) @ S.rx(-0.10)
            two.append((S.V(q * 0.285, -0.30, 0.625).astype(F32), M.astype(F32), q))

        def each(p):
            out = []
            for o, M, q in two:
                v = ((p - o) @ M) / F32(s)
                v[:, 0] *= q
                far = S.cone(v, (-0.08, 0.72, 0.18), (0.0, -2.2, -0.05), 0.72, 0.42)      # roughly round it: most places need no more than that
                e = np.maximum(far, 0.10).astype(F32)
                on = np.nonzero(far < 0.10)[0]
                if len(on):
                    e[on] = handpose.arm(v[on], "reach") if real else S.hand(v[on], "reach", lay)
                out.append(e * s)
            return np.stack(out)
        near = lambda p: np.nonzero(p[:, 2] > -0.10)[0]

        def dist(p):
            d, on = f(p), near(p)
            if len(on):
                d[on] = np.minimum(d[on], each(p[on]).min(0))
            return d * 0.9
        return dist, (lambda p: (lambda h: np.where(h.min(0) < f(p), 5, plain(p)))(each(p)))
    return f, plain


def _pack(R, seed, sizes, gap):
    """Circles of several sizes, close together, that fill the page: (x, y, r)."""
    g = np.random.default_rng(seed)
    C = np.zeros((0, 3))
    area = 4 * R.ax * R.ay
    for r in sizes:
        P = g.uniform((-R.ax, -R.ay), (R.ax, R.ay), (int(area / (r * r) * 0.9), 2))
        cell = {}
        big = max(sizes) + r + gap
        for x, y, q in C:
            cell.setdefault((int(x // big), int(y // big)), []).append((x, y, q))
        new = []
        for x, y in P:
            i, j = int(x // big), int(y // big)
            if all((x - a) ** 2 + (y - b) ** 2 >= (r + q + gap) ** 2 for u in (-1, 0, 1) for v in (-1, 0, 1) for a, b, q in cell.get((i + u, j + v), ())):
                cell.setdefault((i, j), []).append((x, y, r))
                new.append((x, y, r))
        C = np.concatenate([C, np.array(new).reshape(-1, 3)])
    return C


_KEPT = {}


def head_trip(rng, W, H, pal=None):
    from .underground import _dial, _look, _moment, _one, _pick, _pose, _say
    kind, view = _one(rng, "ug_trip", TRIP), _one(rng, "ug_view", SEEN)
    if _pick("ug_view", "auto") == "auto":                                    # from where it is seen best
        soft = "quarter" if view == "side" else view
        view = {"horns": soft, "city": soft, "cube": "quarter", "gears": soft, "keyhole": soft, "hands": "front", "coil": soft, "swirl": soft, "bent": soft, "dots": soft, "stars": soft, "shrooms": soft, "neon": soft}.get(kind, view)
    shape, grown, glasses, brows = _worn(rng, "gold" if kind in CLEAN else "plain")
    if kind not in CLEAN and _pick("ug_glasses", "auto") == "auto":
        glasses = rng.random() < 0.3
    if kind in ("gears", "keyhole", "hands", "coil"):
        glasses = False
    if kind in ("city", "horns", "spikes", "shrooms") and _pick("ug_grown", "auto") in ("hair", "both", "buzz"):
        grown = "beard" if grown == "both" else "none"                        # that place is taken
    alone = (_alone(rng, 0.85 if kind in FLOATS else 0.15) or kind == "cube") and kind not in ("hands", "water")
    worn = (shape, grown, glasses, brows)
    pose, up = _pose()
    left = rng.choice((-1, 1))
    name, cols = _look(rng, "ug_c_wild", HUES)
    page, skin, second, spot = cols
    seed, grit = rng.randrange(1 << 30), _dial("ug_grit")
    wild, wide = _dial("lt_wild", 0.0, 2.2), _dial("lt_weight", 0.5, 1.6)
    live = anim.t() is not None
    g = random.Random(seed)
    if kind in ("neon", "stars") and luminance(page) > 0.06:                  # these need the dark
        page = {"neon": "#0D0A1C", "stars": "#0A0E26"}[kind]
    d = Doc(W, H, page)
    R = Ras(W, H, 420 if live else 560 if kind == "torn" else 700)
    f, what = _solid(kind, worn, alone, seed, max(wild, 0.05))
    size, at = _tall(kind, R.ay, {"horns": 0.76, "city": 0.76, "shrooms": 0.80, "spikes": 0.76, "cube": 0.74, "water": 0.62, "hands": 0.88}.get(kind, 0.90) * wide ** 0.25,
                     (0.0, {"city": 0.27, "shrooms": 0.13, "spikes": 0.12, "horns": 0.06, "water": -0.34, "cube": 0.0}.get(kind, 0.0) - up), 0.10 if kind in ("horns", "cube", "water") else 0.20 if kind in ("city", "shrooms", "spikes", "torn") else 0.36, alone)
    if kind == "water":
        at = (0.0, -0.34 * R.ay ** 0.5 - up)
    key = ("trip", kind, seed, wild, worn, alone) if live else None
    fine = None if kind in ("gears", "city", "spikes", "shrooms", "hands", "horns") else key      # these are too thin for the grid that videos remember a solid in
    TURNS = {**TURN, "quarter": 0.40} if kind in ("gears", "keyhole") else TURN
    turn = lambda a, b=0.05: pose @ S.rx(b) @ S.ry(a * left)
    see = lambda M: _view(R, f, what, M, size, at, left, fine, {"city": 150, "spikes": 130, "shrooms": 130, "coil": 140, "gears": 150, "horns": 110, "hands": 130}.get(kind, 90))
    main = _main(skin, second, spot)
    main[7], main[8] = mix(skin, "#FFFFFF", 0.45), "#FFF4E2"
    if kind == "city":                                                        # evening: the windows are lit
        main[4], main[5], main[6] = mix(second, "#FFFFFF", 0.42) if luminance(second) < 0.12 else second, "#FFE27A", mix(skin, "#07060F", 0.35)
    elif kind == "cube":
        main[4] = spot if abs(luminance(spot) - luminance(page)) > 0.02 else mix(spot, second, 0.5)
    ink = max((skin, second, spot), key=lambda c: abs(luminance(c) - luminance(page)))
    if kind == "neon":
        V = see(turn(TURN[view]))
        e = R.blur(R.cells(V["on"]), 0.005)
        v = R.blur(np.where(V["on"], V["v"], 0), 0.013) / np.maximum(R.blur(V["on"].astype(float), 0.013), 0.3)
        slope = np.maximum(np.hypot(*np.gradient(v)) / R.u, 0.35)
        bright = [mix(c, "#FFFFFF", 0.12) for c in (skin, spot, second) if luminance(c) > 0.10] + ["#FF3FA4", "#22E3FF", "#F7F36B"]
        a, b, c3 = bright[0], bright[1], bright[2]
        lines = [(np.minimum(-np.abs(v - lv) / slope, e - 0.012), c, w) for lv, c, w in ((0.30, b, 0.0050), (0.52, a, 0.0055), (0.78, c3, 0.0045))]
        for k in (1, 2, 3):
            if (V["w"] == k).any():
                lines.append((np.minimum(-np.abs(R.blur(R.cells(V["w"] == k), 0.005)), e), c3 if k == 2 else b, 0.0070))
        lines.append((-np.abs(e), a, 0.0095))
        Q = Ras(W, H, 260)                                                    # the glow is soft: no fine grid needed
        near = [(_moved(R, np.maximum(F, -0.2), Q.X, Q.Y), c, w) for F, c, w in lines]
        for more, dim in ((0.050, 0.90), (0.030, 0.78), (0.016, 0.58)):
            for F, c, w in near:
                Q.put(d, "Glow", F + w * wide + more, mix(c, page, dim), True)
        for F, c, w in lines:
            R.put(d, "Neon", F + w * wide, c)
        for F, c, w in lines:
            R.put(d, "Neon", F + w * wide * 0.38, mix(c, "#FFFFFF", 0.80))
    elif kind == "swirl":
        V = see(turn(TURN[view]))
        cx, cy = at[0] + 0.05 * left * size, at[1] + 0.02 * size
        x, y = R.X - cx, R.Y - cy
        r = np.hypot(x, y)
        a = left * 2.0 * wild * np.clip(r / size - 0.30, 0, None) ** 1.25
        X, Y = cx + x * np.cos(a) - y * np.sin(a), cy + x * np.sin(a) + y * np.cos(a)
        th = np.arctan2(Y - cy, X - cx)
        n = 11
        for i, c in enumerate((mix(page, spot, 0.62), mix(page, second, 0.55))):
            R.put(d, "Swirl", (np.cos(th * n + i * math.tau / 3) - 0.5) * r / n, c)
        _paint(d, R, _shifted(R, V, X, Y), main, page, None, 9)
    elif kind == "bent":
        V = see(turn(TURN[view]))
        z = np.where(V["on"], np.clip((V["z"] + 0.75) / 1.45, 0, 1), 0.0)
        z = np.where(V["on"], R.blur(z, 0.008) / np.maximum(R.blur(V["on"].astype(float), 0.008), 0.4), 0)
        c, a = 0.054 / max(0.5, wide) ** 0.5, 0.5 * left
        u = R.X * math.sin(a) + R.Y * math.cos(a)
        F = np.sin(math.pi * (u - 0.62 * wild ** 0.7 * size * z) / c)
        F = F / np.maximum(np.hypot(*np.gradient(F)) / R.u, 1.0)
        F = np.where(V["on"], F, np.sin(math.pi * u / c) * c / math.pi)
        e = R.cells(V["on"])
        R.put(d, "Stripes", np.minimum(F, -e), mix(page, ink, 0.80))
        _paint(d, R, V, main, page, None, 6)
        dark = _main(spot if abs(luminance(spot) - luminance(skin)) > 0.10 else second, second, spot)
        _paint(d, R, V, dark, page, F, 6)
    elif kind == "dots":
        V = see(turn(TURN[view]))
        k = ("dots", seed, W, H)
        if k not in _KEPT:
            _KEPT.clear()
            _KEPT[k] = _pack(R, seed, (0.029, 0.0215, 0.0155, 0.0105), 0.0032)
        far = {}
        warm = [mix(skin, "#1A0B34", 0.72), mix(skin, "#1A0B34", 0.40), skin, mix(skin, spot, 0.45), mix(skin, "#FFFFFF", 0.55)] if luminance(page) < 0.25 else [mix(skin, "#120822", 0.80), mix(skin, "#120822", 0.55), mix(skin, "#120822", 0.25), skin, mix(skin, spot, 0.6)]
        cold = [mix(page, c, t) for c, t in ((spot, 0.55), (spot, 0.35), (second, 0.22), ("#FFFFFF", 0.22), ("#000000", 0.12))]
        q = random.Random(seed)
        m = R.m
        for x, y, r in _KEPT[k]:
            j, i = int(np.clip((y - R.Y[0, 0]) / R.u, 0, R.ny - 1)), int(np.clip((x - R.X[0, 0]) / R.u, 0, R.nx - 1))
            u, w = q.random(), V["w"][j, i]
            if w < 0:
                c = cold[int(u * len(cold))]
            else:
                t = V["v"][j, i] * (0.45 if w in (1, 3) else 0.05 if w == 2 else 1)
                c = warm[int(np.clip((t - 0.16) / 0.66 * 5 + (u - 0.5) * 0.7, 0, 4))]
            far.setdefault(c, Path()).cmds.extend(circle(W / 2 + x * m, H / 2 + y * m, r * m * (0.90 + 0.10 * q.random()) * min(1.1, wide ** 0.5)).cmds)
        for c, p in far.items():
            d.add("Dots", Shape(p, fill=c))
    elif kind == "torn":
        views = [see(turn(a)) for a in ((TURN[view], 1.42, 0.0) if view != "side" else (1.42, 0.35, 0.0))]
        sets = _sets(cols, g)
        _paint(d, R, views[0], main, page, None, 7)
        rough = R.noise(g, 0.045) * 0.011 + R.noise(g, 0.013) * 0.004
        for i in range(1, 2 + int(round(min(2, 1.5 * wild)))):
            F = R.noise(g, 0.62) * 0.20 + 0.10 * math.cos(i * 2.1) * R.X / R.ax + 0.05 * math.sin(i * 1.7) * R.Y / R.ay - 0.010
            F = F / np.maximum(R.blur(np.hypot(*np.gradient(F)) / R.u, 0.05), 0.12) + rough
            s = next((q for q in g.sample(sets, len(sets)) if q[0] != page), sets[i % len(sets)])
            R.put(d, "Shadow", np.roll(np.roll(F, int(0.018 / R.u), 0), int(0.012 / R.u), 1) + 0.034, mix(page, "#07050C", 0.75))
            R.put(d, "Paper", F + 0.026 + rough * 1.4 + 0.010 * R.noise(g, 0.09), "#F6F1E6")
            R.put(d, "Paper", F, s[0], True)
            _paint(d, R, views[i % 3], _main(s[1], s[2], spot if spot != s[1] else skin), s[0], F, 7, "Paper")
    elif kind == "water":
        V = see(turn(TURN[view]))
        line = at[1] + 0.98 * size
        sun = np.hypot(R.X, R.Y - at[1] + 0.10 * size)
        lake = mix(page, spot if spot != skin else second, 0.42)
        R.put(d, "Behind", np.minimum(0.86 * size - sun, line - R.Y), mix(page, spot, 0.78), True)
        _paint(d, R, V, main, page, line - R.Y, 9)
        deep = np.maximum(R.Y - line, 0)
        t = (anim.t() or 0.0) * math.tau
        rip = (0.010 + 0.075 * deep) * wild * np.sin(30 * np.sqrt(deep + 0.02) * 2.4 - 2 * t) + (0.004 + 0.02 * deep) * wild * np.sin(R.Y * 71 + R.X * 3 + 3 * t)
        X, Y = R.X + rip, line - deep * 0.92
        R.put(d, "Water", R.Y - line, lake, True)
        R.put(d, "Water", np.minimum(0.86 * size - np.hypot(X, Y - at[1] + 0.10 * size), R.Y - line), mix(lake, spot, 0.62), True)
        soft = {k: mix(c, lake, 0.36) for k, c in main.items()}
        _paint(d, R, _shifted(R, V, X, Y), soft, lake, R.Y - line, 6, "Water")
        glint = np.sin(30 * np.sqrt(deep + 0.02) * 2.4 - 2 * t + 1.2 * np.sin(R.X * 4 + 1)) + 0.7 * np.sin(R.X * 6 + R.Y * 9 + seed % 9) + 0.5 * np.sin(R.X * 13 - R.Y * 21) - 1.62
        R.put(d, "Water", np.minimum(glint * 0.02, R.Y - line - 0.012), mix(lake, "#FFFFFF", 0.62))
        R.put(d, "Water", 0.0040 - np.abs(R.Y - line), mix(lake, "#FFFFFF", 0.70))
    elif kind == "stars":
        k = ("stars", seed, worn, alone)
        if k not in _KEPT:
            _KEPT.clear()
            q = np.random.default_rng(seed)
            n = int(900 * max(0.5, wild) ** 0.5)
            D = q.normal(size=(n * 2, 3))
            D[n:] = D[n:] * (0.30, 0.46, 0.20) + (0, -0.16, 0.85)                # more of them in the face
            D = (D / np.linalg.norm(D, axis=1)[:, None]).astype(F32)
            P = _roots(f, D, S.V(0, 0.0, -0.04).astype(F32))
            keep = []
            for i in range(len(P)):                                           # not too close together
                if all(((P[i] - P[j]) ** 2).sum() > (0.032 if P[i][2] > 0.28 and P[i][1] < 0.30 else 0.075) ** 2 for j in keep):
                    keep.append(i)
            P = P[keep]
            e = 0.004
            N = np.stack([f(P + S.V(*(e if a == b else 0 for b in range(3))).astype(F32)) - f(P) for a in range(3)], 1)
            N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9)
            Q = ((P[:, None] - P[None]) ** 2).sum(2)
            E = sorted({tuple(sorted((i, int(j)))) for i in range(len(P)) for j in np.argsort(Q[i])[1:4]})
            _KEPT[k] = (P, N, E, q.random(len(P)))
        P, N, E, u = _KEPT[k]
        M = turn(TURN[view])
        A, B = P @ M.T, N @ M.T
        lamp = np.array([0.5 * left, 0.6, 0.62]) / np.linalg.norm((0.5, 0.6, 0.62))
        v = np.clip(B @ lamp, 0, 1)
        m = R.m
        px, py = W / 2 + (at[0] + A[:, 0] * size) * m, H / 2 + (at[1] - A[:, 1] * size) * m
        see_ = B[:, 2] > 0.04
        V = see(M)
        iy, ix = (np.clip(np.round((q_ / m - h_ - o_[0]) / R.u).astype(int), 0, k_ - 1) for q_, h_, o_, k_ in ((py, H / 2 / m, R.Y[:, 0], R.ny), (px, W / 2 / m, R.X[0], R.nx)))
        v = np.where(V["on"][iy, ix], np.clip((V["v"][iy, ix] - 0.12) / 0.75, 0, 1), v)
        glow = [c for c in (skin, spot, second) if luminance(c) > 0.12] or ["#FFFFFF"]
        q = random.Random(seed)
        e = R.blur(R.cells(V["on"]), 0.01)
        for i, c in enumerate((0.0, 0.05, 0.10)):
            R.put(d, "Sky", e + (0.16 - i * 0.075), mix(page, glow[0], 0.05 + 0.045 * i), True)
        shade = R.blur(np.where(V["on"], V["v"], 0), 0.008)                    # the face itself, only just to be seen
        for i, lv in enumerate((0.22, 0.38, 0.54, 0.70, 0.86)):
            R.put(d, "Sky", np.minimum(shade - lv, e), mix(page, glow[0], 0.20 + 0.085 * i), True)
        dust = Path()
        for _ in range(int(240 * R.ax * R.ay)):
            dust.cmds.extend(circle(q.uniform(0, W), q.uniform(0, H), m * q.choice((0.0016, 0.0022, 0.0022, 0.0040))).cmds)
        d.add("Stars", Shape(dust, fill=mix(page, "#FFFFFF", 0.70)))
        for lo, hi, t, w in ((0.0, 0.22, 0.34, 0.0016), (0.22, 0.5, 0.62, 0.0024), (0.5, 2.0, 0.92, 0.0032)):
            p = Path()
            for i, j in E:
                if see_[i] and see_[j] and lo <= (v[i] + v[j]) / 2 < hi:
                    p.M(float(px[i]), float(py[i])).L(float(px[j]), float(py[j]))
            if p.cmds:
                d.add("Lines", Shape(p, stroke=mix(page, glow[0], t), width=w * m * wide, cap="round"))
        for i in np.nonzero(see_)[0]:
            r = (0.0030 + 0.0110 * v[i] ** 1.3 * (0.5 + 0.7 * u[i])) * m * wide ** 0.5
            c = mix(glow[int(u[i] * 7) % len(glow)] if u[i] > 0.7 else glow[0], "#FFFFFF", 0.25 + 0.5 * v[i])
            x, y = float(px[i]), float(py[i])
            if u[i] > 0.965 and v[i] > 0.4:                                   # some twinkle
                s = r * 4.2
                p = Path().M(x, y - s)
                for a, b in ((r * 0.55, -r * 0.55), (s, 0), (r * 0.55, r * 0.55), (0, s), (-r * 0.55, r * 0.55), (-s, 0), (-r * 0.55, -r * 0.55)):
                    p.L(x + a, y + b)
                d.add("Stars", Shape(p.Z(), fill=c))
            else:
                d.add("Stars", Shape(circle(x, y, r), fill=c))
    else:
        V = see(turn(TURNS[view], 0.12 if kind == "city" else 0.05))
        _behind(d, R, random.Random(seed), kind, cols, live)
        if kind == "city":
            V["v"] = np.where(V["w"] == 5, 0.80, np.where(V["w"] == 4, 0.18 + 0.80 * V["v"], V["v"]))
        _paint(d, R, V, main, page, None, 9)
    if live:
        _moment(d)
    elif grit > 0.04 and kind not in ("neon", "stars"):
        specks(d, R, rng, grit, 0.08 if kind == "dots" else 0.18)
    called = CALLED[kind]
    return d, _say("head_trip", called, f"{called} In {name}, Abstract 3D Portrait{' With Glasses' if glasses == 'clear' else ' With Sunglasses' if glasses else ''}, Surreal Modern Art Poster Graphic, Underground Street Art Print", [called, "Abstract Portrait", "Surreal Face Art"],
                   "A modelled head, stranger every time.", WORDS[kind] + ["abstract", "portrait", "surreal", "head", "face", "sculpture", "3d", "man", "poster", "street art"], list(cols[1:]), page)
