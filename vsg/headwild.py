"""The reference head (vsg/sculpt.py) in ways that cannot be, for the Underground: liquid chrome, half a skull, a peeled ribbon, slabs that slide apart, paint running
down it, cracks filled with gold, a cut crystal, blown to pieces, set in letters or pixels; and pages of several heads. All are solids: in videos they turn."""
import math
import random

import numpy as np

from . import anim
from . import retro3d  # noqa: F401  (must come first: the modules below are taken in by it)
from . import sculpt as S
from .core import Doc, Path, Shape, circle, luminance, mix, polygon
from .headart import SEEN, _alone, _head
from .lettering import glyph
from .ugkit import CHROMES, Ras, ramp, starp, specks

F32 = np.float32
WILD = {"chrome": "Liquid chrome", "skull": "Half a skull", "ribbon": "Peeled ribbon", "slabs": "Slabs that slide apart", "paint": "Paint running down", "melt": "Melting", "gold": "Cracks filled with gold",
        "crystal": "Cut crystal", "dust": "Blown to pieces", "faces": "Three faces in one", "open": "Open head", "letters": "Set in letters", "pixels": "Big pixels"}
WHOLE = ("melt", "crystal")                                                    # these have no body anyway
MANY = {"grid": "In a grid", "four": "Four in a grid", "row": "Three in a row", "echo": "Echo"}
# page, head, second, spot
HUES = {"Bone And Red": ("#C8261E", "#EFE6D6", "#1A1518", "#FFC531"), "Violet And Acid": ("#24123F", "#B79BFF", "#C9FF3B", "#FF4FA0"), "Pink And Black": ("#FF7DB4", "#FFF1E8", "#17131A", "#E4123B"), "Navy And Gold": ("#101A38", "#E9E4DA", "#D9A02B", "#5BC8FF"),
        "Mint And Coral": ("#BFE8D4", "#FF7A5C", "#123F3A", "#FFE27A"), "Black And Orange": ("#0E0D10", "#FF7A1F", "#F4EDE2", "#7A2BFF"), "Paper And Blue": ("#F1EADB", "#2F5BFF", "#14162B", "#FF5A36"), "Lime And Violet": ("#C6F135", "#7B3BFF", "#170B2B", "#FF8A2B")}
SHINE = {"Bone And Red": "Silver", "Violet And Acid": "Oil", "Pink And Black": "Silver", "Navy And Gold": "Gold", "Mint And Coral": "Copper", "Black And Orange": "Copper", "Paper And Blue": "Ice", "Lime And Violet": "Violet"}
BARE = {"faces", "ribbon", "gold", "crystal", "skull", "melt"}                         # these are best without hair unless it is asked for


# ---------------------------------------------------------------- the solids: (how far every place is from it, what it is made of there)
# 0 skin, 1 hair, 2 glasses, 3 beard, 4 second colour, 5 spot, 6 dark inside
def _wave(p, k):
    """Soft lumps, about -1..1, fixed in the head."""
    x, y, z = p[:, 0] * k, p[:, 1] * k, p[:, 2] * k
    return (np.sin(x * 1.7 + 1.3 * np.sin(y * 1.1 + z)) + np.sin(y * 1.9 + 1.2 * np.sin(z * 1.3 + x * 0.7)) + np.sin(z * 1.6 + 1.4 * np.sin(x * 1.2 + y * 0.8))) / 3


def _solid(kind, solids, names, seed, wild):
    g = np.random.default_rng(seed)
    f = lambda p: solids(p).min(0)
    plain = lambda p: names[solids(p).argmin(0)]
    if kind == "ribbon":                                                      # a skin with a spiral cut out of it
        thick, pitch, wide = 0.040, 0.215, 0.34

        def gap(p):
            a = np.arctan2(p[:, 0], p[:, 2] + 0.12) / math.tau
            h = (p[:, 1] + 0.22 * p[:, 0] * wild) / pitch + a
            return (np.abs(h - np.round(h)) - wide) * pitch * 0.80
        return (lambda p: (lambda d: S.smax(np.maximum(d, -d - thick), gap(p), 0.008))(f(p))), (lambda p: (lambda d, w: np.where(d < -thick * 0.62, 5, np.where((gap(p) > -0.010) & (d < -0.006), 4, w)))(f(p), plain(p)))
    if kind == "slabs":
        high = 0.205
        push = g.uniform(0.07, 0.20, 24) * np.where(np.arange(24) % 2, 1, -1) * wild
        push[g.permutation(24)[:7]] *= 0.25
        to = g.uniform(-0.5, 0.5, 24)

        def part(p, i):
            q = p.copy()
            q[:, 0] -= (push * np.cos(to))[i].astype(F32); q[:, 2] -= (push * np.sin(to))[i].astype(F32)
            return q

        def slab(p):
            h = (p[:, 1] + 0.26 * p[:, 0] + 3.0) / high
            return h, np.clip(np.floor(h).astype(int), 0, 23)

        def dist(p):
            h, i = slab(p)
            t = (h - i - 0.5) * high * 0.96
            j = np.clip(i + np.where(t > 0, 1, -1), 0, 23)
            own = np.maximum(f(part(p, i)), np.abs(t) - high * 0.47)
            return np.minimum(own, np.maximum(f(part(p, j)), high * 0.51 - np.abs(t)))
        return dist, (lambda p: (lambda q: np.where(f(q) < -0.007, 5, plain(q)))(part(p, slab(p)[1])))
    if kind == "skull":                                                       # the skin torn away from one half
        def bone(p):
            return S.skull((p - S.V(0, 0.035, 0.005).astype(F32)) / F32(0.785)) * 0.785

        def off(p):
            edge = 0.05 + 0.035 * np.sin(p[:, 1] * 11 + 2 * np.sin(p[:, 1] * 5)) * wild + 0.014 * np.sin(p[:, 1] * 37 + p[:, 2] * 20)
            low = -0.60 + 0.05 * np.sin(p[:, 0] * 16 + p[:, 2] * 12) * wild
            return -S.smin(p[:, 0] - edge, p[:, 1] - low, 0.05)               # less than 0: torn away

        def dist(p):
            d = solids(p)
            skin = d.min(0)
            k = -off(p)                                                       # more than 0: torn away
            left = S.smax(skin, k, 0.012)
            shell = np.where(p[:, 1] > -0.52, np.maximum(left, np.minimum(-skin - 0.055, 0.09)), left)
            return np.minimum(shell, S.smax(bone(p), -k - 0.004, 0.01))
        return dist, (lambda p: (lambda d, b, k: np.where((b < 0.006) & (k < 0.012), 4, np.where(d < -0.008, 5, plain(p))))(f(p), bone(p), off(p)))
    if kind == "paint":
        ph = g.uniform(0, 9, 4)
        a0 = np.linspace(-math.pi, math.pi, 23)[:-1] + g.uniform(-0.07, 0.07, 22)
        ln, wd = g.uniform(0.10, 1.0, 22) ** 1.4 * 0.95 * wild + 0.05, g.uniform(0.040, 0.078, 22)

        def coat(p):
            """How far under the edge of the paint (less than 0: covered)."""
            a = np.arctan2(p[:, 0], p[:, 2] + 0.10)
            r = np.sqrt(p[:, 0] ** 2 + (p[:, 2] + 0.10) ** 2)
            top = 0.40 + 0.06 * np.sin(a * 3 + ph[0]) + 0.03 * np.sin(a * 7 + ph[1])
            e = top - p[:, 1]
            for q, l, w in zip(a0, ln, wd):
                x = np.abs((a - q + math.pi) % math.tau - math.pi) * np.maximum(r, 0.2)
                y = p[:, 1] - (top - l)
                run = np.where(y > 0, x - w * (0.72 + 0.28 * np.clip(1 - y / 0.10, 0, 1)), np.sqrt(x * x + y * y) - w)
                e = S.smin(e, np.maximum(run, p[:, 1] - top - 0.05), 0.045)
            return e

        def dist(p):
            d = f(p)
            on = np.nonzero(np.abs(d) < 0.12)[0]
            if len(on):
                d[on] = np.minimum(d[on], S.smax(d[on] - 0.030, coat(p[on]) + 0.004, 0.030))
            return d
        return dist, (lambda p: np.where((f(p) > 0.004) & (coat(p) < 0.02), 4, plain(p)))
    if kind == "melt":
        ph = g.uniform(0, 9, 5)

        def run(p):
            a = np.arctan2(p[:, 0], p[:, 2] + 0.12)
            t = np.clip((0.02 - p[:, 1]) / 0.80, 0, 1)
            k = 0.5 + 0.5 * np.sin(a * 5 + ph[0] + 0.8 * np.sin(a * 3 + ph[1]))
            k = 0.10 + 1.0 * k ** 2 + 0.35 * (0.5 + 0.5 * np.sin(a * 13 + ph[2])) ** 3
            q = p.copy()
            q[:, 1] += (k * t ** 1.7 * 0.52 * wild).astype(F32)
            q[:, [0, 2]] *= (1 + 0.34 * t * t * wild)[:, None].astype(F32)
            q[:, 0] += (0.030 * wild * t * np.sin(p[:, 1] * 6 + ph[3])).astype(F32)
            return q

        def pool(p):
            a = np.arctan2(p[:, 0], p[:, 2] + 0.10)
            r = np.sqrt(p[:, 0] ** 2 + (p[:, 2] + 0.10) ** 2) / (1 + 0.17 * np.sin(a * 3 + ph[4]) + 0.10 * np.sin(a * 5 + ph[1]) + 0.05 * np.sin(a * 9 + ph[2]))
            q = np.stack([r, p[:, 1] + 1.10, 0 * r], 1)
            return S.ell(q.astype(F32), (0, 0, 0), (0.82, 0.09, 0.82))

        def dist(p):
            q = run(p)
            d = np.maximum(f(q), -1.10 - p[:, 1])
            neck = S.smax(d, np.sqrt(p[:, 0] ** 2 + (p[:, 2] + 0.12) ** 2) - 0.60, 0.05)
            return S.smin(neck, pool(p), 0.16) * 0.72
        return dist, (lambda p: np.where(p[:, 1] < -0.92 + 0.03 * np.sin(p[:, 0] * 9), 0, plain(run(p))))
    if kind == "gold":                                                        # broken, and mended with gold
        seeds = np.stack([g.uniform(-0.62, 0.62, 46), g.uniform(-1.05, 0.90, 46), g.uniform(-0.85, 0.75, 46)], 1).astype(F32)

        def crack(p):
            q = p + (0.030 * np.stack([_wave(p, 9), _wave(p[:, [1, 2, 0]], 9), _wave(p[:, [2, 0, 1]], 9)], 1)).astype(F32)
            D = np.sqrt(((q[:, None, :] - seeds[None]) ** 2).sum(2))
            n = np.partition(D, 1, 1)
            return n[:, 1] - n[:, 0] - (0.020 + 0.012 * _wave(p, 6)) * (0.6 + 0.4 * wild)

        def dist(p):
            d = f(p)
            on = np.nonzero(np.abs(d) < 0.03)[0]
            if len(on):
                d[on] -= (0.009 * np.clip(1 - crack(p[on]) / 0.012, 0, 1)).astype(d.dtype)
            return d
        return dist, (lambda p: np.where(crack(p) < 0.004, 5, plain(p)))
    if kind == "faces":
        spin = [S.ry(a).astype(F32) for a in (-1.02, 0.0, 1.02)]
        at = [S.V(*q).astype(F32) for q in ((-0.20, 0, -0.10), (0, 0, 0.06), (0.20, 0, -0.10))]

        def each(p):
            low = p[:, 1] < -0.70
            return np.stack([np.where(low & (i != 1), 9, 0) + solids((p - a) @ M).reshape(len(names), -1) for i, (a, M) in enumerate(zip(at, spin))])
        return (lambda p: (lambda d: S.smin(S.smin(d[0], d[2], 0.05), d[1], 0.05))(each(p).min(1))), (lambda p: names[each(p).min(0).argmin(0)])
    if kind == "open":                                                        # the lid lifted off, and something round floats in there
        L, up = S.rx(-0.30).astype(F32), S.V(0, 0.36, -0.10).astype(F32)
        cut = lambda p: p[:, 1] - 0.300 - 0.10 * p[:, 2]
        bowl = lambda p: S.ell(p, (0, 0.24, -0.10), (0.365, 0.36, 0.47))
        inner = lambda p: S.ell(p, (0, 0.22, -0.10), (0.365, 0.44, 0.47))
        lid = lambda p: (p - up) @ L

        def ball(p):
            return np.sqrt(p[:, 0] ** 2 + (p[:, 1] - 0.41) ** 2 + (p[:, 2] + 0.02) ** 2) - 0.235

        def dist(p):
            q = lid(p)
            return np.minimum(np.minimum(np.maximum(np.maximum(f(p), cut(p)), -bowl(p)), np.maximum(np.maximum(f(q), -cut(q)), -inner(q))), ball(p))

        def what(p):
            q = lid(p)
            a, b = np.maximum(f(p), cut(p)), np.maximum(f(q), -cut(q))
            top = b < a
            k, s = np.where(top, f(q), f(p)), np.where(top, plain(q), plain(p))
            return np.where(ball(p) < 0.006, 5, np.where(k < -0.006, 4, s))
        return dist, what
    return f, plain


# ---------------------------------------------------------------- the skin as a net of triangles
_NET = {}


def _ico(n):
    if n in _NET:
        return _NET[n]
    q = (1 + 5 ** 0.5) / 2
    V = [(-1, q, 0), (1, q, 0), (-1, -q, 0), (1, -q, 0), (0, -1, q), (0, 1, q), (0, -1, -q), (0, 1, -q), (q, 0, -1), (q, 0, 1), (-q, 0, -1), (-q, 0, 1)]
    V = [np.array(v, float) / np.linalg.norm(v) for v in V]
    T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        mid, U = {}, []

        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                v = V[a] + V[b]
                mid[k] = len(V)
                V.append(v / np.linalg.norm(v))
            return mid[k]
        for a, b, c in T:
            x, y, z = m(a, b), m(b, c), m(c, a)
            U += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        T = U
    _NET[n] = np.array(V), np.array(T)
    return _NET[n]


def _shell(solids, seed, n, shake):
    """Points on the skin seen from the middle of the head, and the triangles between them; more of them in the face."""
    V, T = _ico(n)
    g = np.random.default_rng(seed)
    V = V + g.normal(0, shake, V.shape)
    V = V + np.array([0, -0.10, 0.55]) * (0.6 + 0.4 * V[:, 2:3])
    V = (V / np.linalg.norm(V, axis=1)[:, None]).astype(F32)
    mid = S.V(0, -0.02, -0.06).astype(F32)
    f = lambda p: np.maximum(np.maximum(solids(p).min(0), -0.90 - p[:, 1]), np.where(p[:, 1] < -0.62, np.hypot(p[:, 0], p[:, 2] + 0.14) - 0.46, -9))
    r = np.full(len(V), 1.5, F32)
    for _ in range(60):
        r = np.maximum(r - np.maximum(f(mid + V * r[:, None]), 0.0) * 0.8, 0.05)
    return mid + V * r[:, None], T, f


def _facets(kind, d, R, M, sc, at, solids, names, seed, cols, name, lamp, wild, big=1.0):
    """Cut crystal: every triangle in one tone, by how it lies to the light."""
    P, T, f = _shell(solids, seed, 4, 0.011)
    what = names[solids(P.astype(F32)).argmin(0)]
    page, skin, second, spot = cols
    Q = P @ M.T
    a, b, c = (Q[T[:, i]] for i in range(3))
    N = np.cross(b - a, c - a)
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    if ((P[T].mean(1) - P.mean(0)) * np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])).sum() < 0:
        N = -N
    l = np.array([0.5 * lamp, 0.62, 0.60]); l /= np.linalg.norm(l)
    g = np.random.default_rng(seed + 1)
    dif, rim = np.clip(N @ l, 0, 1), np.clip(-N[:, 0] * np.sign(lamp), 0, 1) ** 2
    glint = np.clip(N @ ((l + [0, 0, 1]) / np.linalg.norm(l + [0, 0, 1])), 0, 1) ** 18
    tone = 0.08 + 0.62 * dif + 0.35 * glint + g.uniform(-0.09, 0.09, len(T)) * wild
    book = {k: ramp([mix(c, page, 0.35) if k == 0 else mix(c, "#000000", 0.75), mix(c, "#0A0720", 0.55), c, mix(c, "#FFFFFF", 0.55), "#FFFFFF"], 24) for k, c in {0: skin, 1: second, 2: "#15131A", 3: second}.items()}
    glow = ramp([mix(spot, "#0A0720", 0.45), spot, mix(spot, "#FFFFFF", 0.5)], 24)
    put = lambda q: (R.W / 2 + (at[0] + q[0] * sc) * R.m, R.H / 2 + (at[1] - q[1] * sc) * R.m)
    thin = R.m * sc * 0.0022
    for i in np.argsort(Q[T].mean(1)[:, 2]):
        if N[i, 2] < 0.0:
            continue
        w = int(np.median(what[T[i]]))
        k = int(np.clip(tone[i], 0, 0.999) * 24)
        col = glow[min(23, int((rim[i] - 0.3) * 32))] if rim[i] > 0.42 and dif[i] < 0.30 and w != 2 else book[w][k]
        d.add("Facets", Shape(polygon([put(q) for q in Q[T[i]]]), fill=col, stroke=col, width=thin))
        if g.random() < 0.30 and w != 2:                                      # the light inside: one corner of it lighter
            A, B, C = Q[T[i]]
            d.add("Facets", Shape(polygon([put(A), put(A * 0.45 + B * 0.55), put(A * 0.5 + C * 0.5)]), fill=mix(col, "#FFFFFF", 0.20)))


# ---------------------------------------------------------------- drawing
def _tones(c, n, page):
    dark = luminance(c) < 0.05
    return ramp([mix(c, "#07060F", 0.82), mix(c, "#120C22", 0.52), mix(c, "#1A1030", 0.14), c, mix(c, "#FFFFFF", 0.42)] if not dark else [mix(c, "#000000", 0.4), c, mix(c, "#FFFFFF", 0.12), mix(c, "#FFFFFF", 0.30), mix(c, "#FFFFFF", 0.7)], n)


def _draw(d, R, rng, kind, seed, solids, names, cols, name, M, sc, at, lamp, wild, wide, key=None, n=9):
    """One head on a part R of the page."""
    page, skin, second, spot = cols
    if kind == "crystal":
        return _facets(kind, d, R, M, sc, at, solids, names, seed, cols, name, lamp, wild)
    if kind == "dust":
        return _dust(d, R, M, sc, at, solids, names, seed, cols, lamp, wild, wide, key, n)
    f, what = _solid(kind, solids, names, seed, wild)
    o = S.look(f, R, M, sc, at, light=(0.55 * lamp, 0.65, 0.62), key=key, fine=14, steps={"ribbon": 150, "slabs": 130, "melt": 130, "open": 130, "skull": 110, "faces": 100}.get(kind, 80))
    on = o["mask"]
    if not on.any():
        return
    w = np.full(on.shape, -1)
    w[on] = what(o["at"][on].astype(F32))
    g = np.clip(o["shade"], 0, 1.2)
    p = o["at"]
    g = np.where(w == 1, g * (0.72 + 0.28 * np.sin(np.arctan2(p[..., 0], p[..., 1] + 0.6) * 70)), g)
    e = R.cells(on)
    if kind == "letters":
        return _letters(d, R, rng, g, w, on, cols, wide)
    if kind == "pixels":
        return _pixels(d, R, g, w, on, cols, wide)
    lens = np.abs(p[..., 1] - 0.03 + 0.7 * (p[..., 0] - 0.2 * np.sign(p[..., 0])))
    main = {0: skin, 1: second, 2: "#121016", 3: mix(second, skin, 0.22), 4: second, 5: spot, 6: "#100C18"}
    if kind == "skull":
        main.update({4: "#F2E9D2", 5: mix(spot, "#B0122A", 0.55)})
    elif kind == "gold":
        main.update({5: "#E8B12C"})
    v = R.blur(np.where(on, g, 0), 0.0035) / np.maximum(R.blur(on.astype(float), 0.0035), 0.2)
    nx, ny, nz = o["nx"], o["ny"], o["nz"]
    soft = 0.006 if kind == "chrome" else 0.003
    nx, ny = (R.blur(q, soft) / np.maximum(R.blur(on.astype(float), soft), 0.25) for q in (nx, ny))
    v = np.where((w == 5) & (kind in ("slabs", "ribbon", "skull")), 0.40 + 0.55 * v, v)       # the cut faces glow a little
    layer = "Head"
    R.put(d, layer, e, mix(skin, "#07060F", 0.80), True)
    for k in sorted(set(np.unique(w[on]).tolist())):
        part = np.minimum(R.cells(w == k) + R.u * 0.45, e)
        c = main.get(k, skin)
        gloss = kind == "paint" and k == 4 or kind == "melt" or kind == "open" and k == 5
        if kind == "chrome" and k != 2 or kind == "gold" and k == 5 or kind == "open" and k == 5:
            t = ny * 0.62 + nx * 0.24 * lamp + 0.10 * np.sin(p[..., 1] * 7 + nx * 5) + 0.05 * np.sin(p[..., 0] * 11 + ny * 6)
            tab = CHROMES[SHINE[name] if kind == "chrome" and k in (0, 5) or kind == "open" else "Gold" if kind == "gold" else "Violet" if SHINE[name] != "Violet" else "Silver"]
            m = 13
            t = t * (0.95 if kind == "chrome" else 0.8) - 0.55 * np.where(on, o["ao"], 0) * 0.35
            R.cuts(d, layer, t, part, [-0.62 + 1.30 * (i + 1) / m for i in range(m - 1)], ramp(tab, m)[::-1] if kind == "chrome" else ramp(tab[:6][::-1], m))
        else:
            C = _tones(c, n, page)
            R.cuts(d, layer, v, part, [0.06 + 0.98 * (i + 1) / n for i in range(n - 1)], C)
            if gloss:
                hv = np.array([0.42 * lamp, 0.55, 0.72]); hv /= np.linalg.norm(hv)
                s = nx * hv[0] + ny * hv[1] + nz * hv[2]
                R.put(d, layer, np.minimum(s - 0.955, part - R.u), mix(c, "#FFFFFF", 0.62))
                R.put(d, layer, np.minimum(s - 0.982, part - R.u), "#FFFFFF")
        if k == 2:
            R.put(d, layer, np.minimum(np.minimum(0.020 - lens, p[..., 2] - 0.40), part), "#F4F2EE")


def _dust(d, R, M, sc, at, solids, names, seed, cols, lamp, wild, wide, key, n):
    """The back of the head breaks into splinters that the wind takes along."""
    page, skin, second, spot = cols
    side = -1 if (M @ np.array([0, 0, 1.0]))[0] > 0 else 1                    # it blows away from the face
    wind = np.array([side * 0.86, 0.42, -0.1]) @ M                            # fixed on the page
    wind0 = np.array([0.0, 0.40, -0.92])
    if key:
        wind = wind0 / np.linalg.norm(wind0)
    f0 = lambda p: solids(p).min(0)
    gone = lambda p: p @ wind.astype(F32) + 0.17 * _wave(p, 5) + 0.10 * _wave(p, 13) - 0.24
    f = lambda p: S.smax(np.maximum(f0(p), -f0(p) - 0.05), gone(p) * 0.55, 0.004)
    o = S.look(f, R, M, sc, at, light=(0.55 * lamp, 0.65, 0.62), key=key, fine=14, steps=120)
    on = o["mask"]
    main = {0: skin, 1: second, 2: "#121016", 3: mix(second, skin, 0.2), 5: spot}
    books = {k: _tones(c, n, page) for k, c in main.items()}
    P, T, _ = _shell(solids, seed, 4, 0.010)
    g = np.random.default_rng(seed + 5)
    C = P[T].mean(1)
    t = gone(C.astype(F32))
    pick = np.nonzero((t > -0.02) & (C[:, 1] > -0.80))[0]
    E = P[T]
    nrm = np.cross(E[:, 1] - E[:, 0], E[:, 2] - E[:, 0]); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-9
    nrm *= np.where((nrm * C).sum(1) < 0, -1, 1)[:, None]
    mat = names[solids(C.astype(F32)).argmin(0)]
    l = np.array([0.55 * lamp, 0.65, 0.62]); l /= np.linalg.norm(l)
    items = []
    for i in pick:
        q = max(0.0, float(t[i]))
        for z in range(2 if q > 0.15 else 1):
            far = (q * (0.5 + 1.5 * g.random() ** 2) + z * 0.18 * g.random()) * wild
            c = C[i] + wind * far * 1.15 + nrm[i] * far * 0.35 + g.normal(0, 0.07, 3) * far
            size = (1.0 - 0.60 * min(1, far)) * (1 if z == 0 else 0.55) * (0.7 + 0.5 * g.random())
            turn = S.rx(g.normal(0, 2.2) * far) @ S.ry(g.normal(0, 2.2) * far)
            items.append((c, (E[i] - C[i]) @ turn.T * size * 1.05, nrm[i] @ turn.T, 5 if g.random() < 0.10 else int(mat[i])))
    put = lambda q: (R.W / 2 + (at[0] + q[0] * sc) * R.m, R.H / 2 + (at[1] - q[1] * sc) * R.m)

    def shards(front):
        for c, tri, nn, k in sorted(items, key=lambda q: float((M @ q[0])[2])):
            v = M @ c
            if (v[2] > 0) != front:
                continue
            s = abs(float((M @ nn) @ l)) if front or key else abs(float((M @ nn) @ l)) * 0.6
            d.add("Splinters", Shape(polygon([put(M @ (c + a)) for a in tri]), fill=books.get(k, books[0])[int(min(0.99, 0.15 + 0.75 * s) * n)]))
    shards(False)
    if on.any():
        w = np.full(on.shape, -1)
        q = o["at"][on].astype(F32)
        w[on] = np.where(f0(q) < -0.03, 5, names[solids(q).argmin(0)])
        v = R.blur(np.where(on, np.clip(o["shade"], 0, 1.2), 0), 0.0035) / np.maximum(R.blur(on.astype(float), 0.0035), 0.2)
        e = R.cells(on)
        R.put(d, "Head", e, mix(skin, "#07060F", 0.8))
        for k in np.unique(w[on]).tolist():
            R.cuts(d, "Head", v, np.minimum(R.cells(w == k) + R.u * 0.45, e), [0.06 + 0.98 * (i + 1) / n for i in range(n - 1)], books.get(k, books[0]))
    shards(True)


SAYS = ("UNDERGROUND ", "NO SLEEP ", "LOUD ", "HEAD FIRST ", "NOISE ", "STAY WILD ", "OUT OF MIND ")


def _letters(d, R, rng, g, w, on, cols, wide):
    """Rows of words; how heavy a letter is goes by the light."""
    page, skin, second, spot = cols
    dark = luminance(page) < 0.25
    words = rng.choice(SAYS).replace(" ", "")
    h = 0.0235 * min(2.0, max(0.7, wide))
    s_ = g[on]
    lo, hi = np.percentile(s_, (4, 96))
    g = np.clip((g - lo) / (hi - lo + 1e-6), 0, 1)
    b = h * 0.80
    pen = {0: skin if abs(luminance(skin) - luminance(page)) > 0.15 else second, 1: spot, 2: second if abs(luminance(second) - luminance(page)) > 0.15 else skin, 3: spot}
    lay = {}
    ny, nx = g.shape
    x0, y0 = float(R.X[0, 0]), float(R.Y[0, 0])
    k = 0
    for r in range(int(2 * R.ay / h) + 1):
        y = -R.ay + (r + 0.5) * h
        j = int((y - y0) / R.u)
        k = r * 7
        for c in range(int(2 * R.ax / b) + 1):
            x = -R.ax + (c + 0.5) * b
            i = int((x - x0) / R.u)
            ch = words[k % len(words)]; k += 1
            if not (2 < j < ny - 2 and 2 < i < nx - 2) or not on[j, i] or ch == " ":
                continue
            v = float(g[j - 2:j + 3, i - 2:i + 3].mean())
            v = v if dark else 1 - v
            if v < 0.03:
                continue
            fat = round((0.15 + 2.6 * v ** 1.25) * 5) / 5 + 0.05
            adv, strokes = glyph(ch, fat)
            s = h * 0.78 / 6
            sx = s * min(1.0, (b * 0.92 / s - fat) / max(adv, 0.1)) if adv else s
            kk = int(w[j, i])
            p = lay.setdefault((kk, fat), Path())
            for q in strokes:
                pts = [(R.W / 2 + (x + (a - adv / 2) * sx) * R.m, R.H / 2 + (y + (z - 3) * s) * R.m) for a, z in (q[1] if isinstance(q, tuple) else q)]
                p.M(*pts[0])
                for z in pts[1:]:
                    p.L(*z)
    for (kk, fat), p in sorted(lay.items()):
        d.add("Letters", Shape(p, stroke=pen.get(kk, skin), width=fat * h * 0.78 / 6 * R.m, cap="round", join="round"))


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32


def _pixels(d, R, g, w, on, cols, wide):
    page, skin, second, spot = cols
    c = 0.0225 * min(2.4, max(0.55, wide))
    nx, ny = int(math.ceil(R.ax / c)), int(math.ceil(R.ay / c))
    I, J = np.meshgrid(np.arange(-nx, nx), np.arange(-ny, ny))
    q = lambda F: F[np.clip(((J + 0.5) * c - R.Y[0, 0]) / R.u, 0, F.shape[0] - 1).astype(int), np.clip(((I + 0.5) * c - R.X[0, 0]) / R.u, 0, F.shape[1] - 1).astype(int)]
    v, k, m = q(R.blur(np.where(on, g, 0), c * 0.3)), q(w), q(on.astype(float)) > 0.5
    sets = {0: [mix(skin, "#0B0616", 0.86), mix(skin, "#1C0E38", 0.52), skin, mix(skin, "#FFFFFF", 0.62)], 1: [mix(second, "#000000", 0.6), second, mix(second, spot, 0.55), spot], 2: ["#0B0910", "#17131F", "#3B3350", "#FFFFFF"]}
    sets[3] = sets[1]
    lv = np.clip(np.floor(np.clip(v, 0, 0.999) * 3.4 + BAYER[J % 4, I % 4] - 0.15), 0, 3).astype(int)
    full = np.where(m, np.clip(k, 0, 3) * 4 + lv, -1)
    paths = {}
    s = c * R.m
    for j in range(full.shape[0]):
        row = full[j]
        cut = np.concatenate([[0], np.nonzero(np.diff(row))[0] + 1, [len(row)]])
        y = R.H / 2 + (j - ny) * s
        for a, b in zip(cut[:-1], cut[1:]):
            if row[a] >= 0:
                x, X = R.W / 2 + (a - nx) * s, R.W / 2 + (b - nx) * s
                paths.setdefault(int(row[a]), Path()).M(x, y).L(X, y).L(X, y + s).L(x, y + s).Z()
    for z, p in sorted(paths.items()):
        col = sets[z // 4][z % 4]
        d.add("Pixels", Shape(p, fill=col, stroke=col, width=s * 0.03))


# ---------------------------------------------------------------- the pages
def _behind(d, R, rng, kind, cols, live):
    """Something simple and large behind it."""
    page, skin, second, spot = cols
    W, H, m = R.W, R.H, R.m
    c = mix(page, "#FFFFFF" if luminance(page) < 0.35 else "#000000", 0.09)
    far = spot if abs(luminance(spot) - luminance(page)) > 0.06 and spot != skin else second
    how = rng.choice(("disc", "rays", "rings", "plain")) if kind not in ("letters", "dust") else "plain"
    if how == "disc":
        d.add("Behind", Shape(circle(W / 2, H / 2 - 0.10 * m, 0.80 * m), fill=mix(page, far, 0.72)))
    elif how == "rings":
        for i in range(9, 0, -1):
            d.add("Behind", Shape(circle(W / 2, H / 2 - 0.10 * m, 0.19 * i * m), fill=c if i % 2 else page))
    elif how == "rays":
        r = math.hypot(W, H)
        for i in range(18):
            a = math.tau * i / 18
            d.add("Behind", Shape(polygon([(W / 2, H / 2)] + [(W / 2 + r * math.cos(a + z), H / 2 + r * math.sin(a + z)) for z in (0, math.tau / 36)]), fill=c))


def _worn(rng, kind):
    from .underground import GROWN, _pick
    grown = _pick("ug_grown", "none" if kind in BARE else rng.choice(("none", "none", "buzz", "hair", "both")))
    grown = grown if grown in GROWN else "none"
    if kind == "paint":                                                       # paint runs over short hair only
        grown = {"hair": "buzz", "both": "beard"}.get(grown, grown)
    worn = rng.random() < (0.35 if kind in ("chrome", "paint", "letters", "pixels", "slabs") else 0.0)
    glasses = {"on": True, "off": False, "clear": "clear"}.get(_pick("ug_glasses", "on" if worn else "off"), worn)
    glasses = glasses if kind != "melt" else False                                      # they would sink into it
    shape = _pick("ug_head", "auto")
    return shape if shape in S.HEADS or shape.startswith(("hand", "palm")) else "ultimate", grown, glasses, _pick("ug_brow", "auto") == "on"


TURN = {"quarter": 0.62, "front": 0.08, "side": 1.42}
CALLED = {"chrome": "Liquid Chrome Head", "skull": "Half Face Half Skull", "ribbon": "Peeled Ribbon Head", "slabs": "Sliced Head", "paint": "Dripping Paint Head", "melt": "Melting Head", "gold": "Kintsugi Head With Golden Cracks",
          "crystal": "Low Poly Crystal Head", "dust": "Shattering Head", "faces": "Three Faced Head", "open": "Open Minded Head", "letters": "Typography Head", "pixels": "Pixel Art Head"}
WORDS = {"chrome": ["chrome", "liquid metal", "y2k", "reflection"], "skull": ["skull", "bone", "anatomy", "half face"], "ribbon": ["spiral", "ribbon", "peeled", "hollow"], "slabs": ["sliced", "glitch", "layers", "displaced"], "paint": ["dripping", "paint", "drip"],
         "melt": ["melting", "wax", "drip"], "gold": ["kintsugi", "gold", "cracks", "broken"], "crystal": ["low poly", "crystal", "polygon", "facets"], "dust": ["shattered", "dispersion", "fragments", "explosion"], "faces": ["three faces", "multiple", "triple"],
         "open": ["open mind", "imagination", "ideas"], "letters": ["typography", "letters", "words"], "pixels": ["pixel art", "8 bit", "dither", "retro game"]}


def _tall(kind, ay, size, at, more=0.36, alone=False):
    """On a tall page it is larger and stands on the lower edge; without a neck it floats in the middle."""
    if alone:
        size *= 1.05 + 0.6 * more * min(1, max(0.0, ay - 1.2) / 0.5)
        return size, (at[0], at[1] + 0.02 * size)
    if ay <= 1.2:
        return size, at
    from .underground import FORCED
    if FORCED.get():                                                          # a hand: wider than a head, and it ends higher than a bust
        size *= 1 + min(more, 0.08) * min(1, (ay - 1.2) / 0.5)
        return size, (at[0], at[1] + max(0.0, ay - 1.07 * size))
    size *= 1 + more * min(1, (ay - 1.2) / 0.5)
    low = {"melt": 1.22, "crystal": 1.0}.get(kind, 1.30)
    return size, (at[0], at[1] + max(0.0, ay - low * size - (0.25 if kind in ("melt", "crystal") else 0)) * (0.5 if kind in ("melt", "crystal") else 1))


def head_wild(rng, W, H, pal=None):
    from .underground import _dial, _look, _moment, _one, _pose, _say
    kind, view = _one(rng, "ug_wild", WILD), _one(rng, "ug_view", SEEN)
    shape, grown, glasses, brows = _worn(rng, kind)
    alone = kind not in WHOLE and _alone(rng)
    solids, names = _head(shape, grown, glasses, brows, alone=alone)
    pose, up = _pose()
    left = rng.choice((-1, 1))
    if kind == "skull":
        left = -1 if view == "side" else -1
    name, cols = _look(rng, "ug_c_wild", HUES)
    seed, grit = rng.randrange(1 << 30), _dial("ug_grit")
    wild, wide = _dial("lt_wild", 0.0, 2.2), _dial("lt_weight", 0.5, 1.6)
    live = anim.t() is not None
    M = pose @ S.rx(0.30 if kind == "open" else 0.20 if kind == "slabs" else 0.16 if kind == "melt" else 0.05) @ S.ry((0.22 if kind == "faces" else TURN[view]) * left)
    d = Doc(W, H, cols[0])
    R = Ras(W, H, 420 if live else 760)
    _behind(d, R, random.Random(seed), kind, cols, live)
    size = {"open": 0.76, "melt": 0.80, "faces": 0.86, "dust": 0.80}.get(kind, 0.92) * (wide ** 0.25 if kind not in ("letters", "pixels") else 1)
    at = ({"dust": -0.16 * (1 if (M @ np.array([0, 0, 1.0]))[0] <= 0 else -1) if not live else 0.0}.get(kind, 0.0), {"open": 0.12, "melt": -0.12, "dust": 0.05}.get(kind, 0.0) - up)
    size, at = _tall(kind, R.ay, size, at, alone=alone)
    _draw(d, R, rng, kind, seed, solids, names, cols, name, M, size, at, 1 * left, wild, wide, key=("wild", kind, seed, wild, shape, grown, glasses, brows, alone) if live else None)
    if live:
        _moment(d)
    elif grit > 0.04:
        specks(d, R, rng, grit, 0.14 if kind in ("chrome", "crystal", "pixels", "letters") else 0.24)
    called = CALLED[kind]
    return d, _say("head_wild", called, f"{called} In {name}, Surreal 3D Male Portrait Bust{' With Glasses' if glasses == 'clear' else ' With Sunglasses' if glasses else ''}, Modern Sculpture Poster Graphic, Underground Street Art Print", [called, "Surreal 3D Portrait", "Sculpture Poster Art"],
                   "A modelled head in a way that cannot be.", WORDS[kind] + ["surreal", "head", "face", "portrait", "bust", "sculpture", "3d", "man", "poster", "street art"], list(cols[1:]), cols[0])


def head_many(rng, W, H, pal=None):
    """Several of them on one page, every one something else."""
    from .underground import _dial, _look, _moment, _one, _pose, _say
    lay, view = _one(rng, "ug_many", MANY), _one(rng, "ug_view", SEEN)
    pose, up = _pose()
    name, first = _look(rng, "ug_c_wild", HUES)
    seed, grit = rng.randrange(1 << 30), _dial("ug_grit")
    wild, wide = _dial("lt_wild", 0.0, 2.2), _dial("lt_weight", 0.5, 1.6)
    live = anim.t() is not None
    d = Doc(W, H, first[0])
    page = Ras(W, H, 420 if live else 800)
    ax, ay = page.ax, page.ay
    g = random.Random(seed)
    key = lambda *a: ("many", seed, wild, *a) if live else None
    if lay == "echo":                                                         # the same head again and again behind itself, in flat colours
        shape, grown, glasses, brows = _worn(rng, "paint")
        alone = _alone(rng)
        solids, names = _head(shape, grown, glasses, brows, alone=alone)
        left = g.choice((-1, 1))
        n = 6
        M = pose @ S.rx(0.05) @ S.ry(TURN[view] * left)
        f = lambda p: solids(p).min(0)
        sc = 0.86
        dx, dy = 0.115 * left * (0.6 + 0.4 * wild), 0.022
        sc, at = _tall("plain", ay, sc, (dx * -n / 2, 0.05 - up), 0.2, alone)
        o = S.look(f, page, M, sc, at, light=(0.55 * left, 0.65, 0.62), key=key(0), fine=8)
        tint = ramp([first[3], first[2] if luminance(first[2]) > 0.02 else first[1], first[1], first[3]], n)
        e = page.cells(o["mask"])
        far = lambda F, i: _slid(F, int(round(dx * i / page.u)), int(round(dy * i / page.u)))
        for i in range(n, 0, -1):
            q = far(e, i)
            page.put(d, "Echo", q + 0.009, first[0], True)
            page.put(d, "Echo", q, tint[i - 1], True)
            page.put(d, "Echo", np.minimum(far(0.36 - np.where(o["mask"], o["shade"], 0), i), q), mix(tint[i - 1], first[0], 0.45))
        page.put(d, "Echo", e + 0.012, first[0], True)
        _draw(d, page, rng, "plain", seed, solids, names, first, name, M, sc, at, left, wild, wide, key=key(0))
    else:
        nx, ny = {"grid": (3, 3), "four": (2, 2), "row": (3, 1)}[lay]
        if lay == "row" and H > W:
            nx, ny = 1, 3
        elif lay == "grid" and max(W, H) > 1.45 * min(W, H):
            nx, ny = (2, 4) if H > W else (4, 2)
        kinds = [k for k in WILD if k not in ("dust", "letters")] + ["plain"]
        g.shuffle(kinds)
        hues = list(HUES)
        g.shuffle(hues)
        hues = [name] + [h for h in hues if h != name]
        apart = _alone(rng)
        cw, ch = 2 * ax / nx, 2 * ay / ny
        s = min(cw, ch) / 2
        for j in range(ny):
            for i in range(nx):
                a = j * nx + i
                kind, hue = kinds[a % len(kinds)], hues[a % len(hues)]
                cols = HUES[hue]
                x, y = -ax + (i + 0.5) * cw, -ay + (j + 0.5) * ch
                box = [(W / 2 + (x + p * cw / 2) * page.m, H / 2 + (y + q * ch / 2) * page.m) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                d.add("Fields", Shape(polygon(box), fill=cols[0], stroke=cols[0], width=page.m * 0.002))
                shape, grown, glasses, brows = _worn(g, kind)
                alone = apart and kind not in WHOLE
                solids, names = _head(shape, grown, glasses, brows, alone=alone)
                left = g.choice((-1, 1)) if kind != "skull" else -1
                M = pose @ S.rx(0.05) @ S.ry((0.2 if kind == "faces" else TURN[view]) * left)
                sub = Ras(int(cw * page.m), int(ch * page.m), (170 if live else 330) if lay == "grid" else (230 if live else 430))
                t = Doc(sub.W, sub.H, cols[0])
                size, at = _tall(kind, sub.ay, {"open": 0.70, "melt": 0.76, "faces": 0.82}.get(kind, 0.88), (0, {"open": 0.14, "melt": -0.12}.get(kind, 0.02) - up * 0.5), 0.12, alone)
                if sub.ay > 1.5:
                    t.add("Behind", Shape(circle(sub.W / 2, sub.H / 2 + (at[1] - 0.10) * sub.m, 0.84 * sub.m), fill=mix(cols[0], cols[3], 0.75)))
                _draw(t, sub, g, kind, seed + a, solids, names, cols, hue, M, size, at, left, wild, wide, key=key(a), n=7)
                _placed(d, t, box[0][0], box[0][1], sub.W, sub.H)
    if live:
        _moment(d)
    elif grit > 0.04:
        specks(d, page, rng, grit, 0.16)
    called = {"grid": "Pop Art Grid Of Heads", "four": "Four Heads Pop Art Grid", "row": "Three Heads In A Row", "echo": "Head With Color Echo"}[lay]
    return d, _say("head_many", called, f"{called}, Surreal 3D Male Portrait Busts In {name} And Bright Colors, Modern Sculpture Collage Poster, Underground Street Art Print", [called, "Surreal 3D Portraits", "Sculpture Pop Art"],
                   "The same modelled head, every time as something else.", ["pop art", "grid", "collage", "series", "repetition", "surreal", "head", "face", "portrait", "bust", "sculpture", "3d", "poster", "street art"], list(first[1:]), first[0])


def _slid(F, i, j):
    """F moved by whole cells; what comes in from outside is far from the shape."""
    G = np.full(F.shape, -9.0)
    h, w = F.shape
    if abs(i) < w and abs(j) < h:
        G[max(0, j):h + min(0, j), max(0, i):w + min(0, i)] = F[max(0, -j):h - max(0, j), max(0, -i):w - max(0, i)]
    return G


def _placed(d, t, x, y, w, h):
    """The drawing t in a field of the page, nothing of it over the edge."""
    into = lambda a, b: (x + min(max(a, 0), w), y + min(max(b, 0), h))
    for layer, shapes in t.layers:
        for sh in shapes:
            sh.path = sh.path.map(into)
            d.add(layer, sh)
