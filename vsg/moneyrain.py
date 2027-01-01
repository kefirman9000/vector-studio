"""Things that fall round bling letters: bank notes (of no country), gold coins and cut stones. Each is a small solid thing that tumbles; a picture gets it
as shapes, a video draws it anew for every frame. They fall whole numbers of times in a video, so it loops."""
import functools
import math
import random

from .core import Path, Shape, hex_to_rgb, mix

TAU = math.tau
KINDS = {"none": "Nothing", "auto": "Random", "bills": "Money", "coins": "Gold coins", "stones": "Diamonds", "mix": "A mix of all", "hearts": "Hearts", "petals": "Rose petals"}
GREEN = ("#0F3D24", "#2C7A4B", "#8FC79A", "#DDF2D5")
GOLD = ("#5A3206", "#B87412", "#F0B429", "#FFE58A", "#FFFBE0")
ICE = ("#6E8AA6", "#A9C6DE", "#D6E8F5", "#F2FAFF", "#FFFFFF")


@functools.lru_cache(maxsize=2)
def _sign(n=9):
    """A dollar sign, 2 high, round the middle."""
    from . import fonts
    from .core import subpaths
    R = [[(x / 500, y / 500) for x, y in r] for s in fonts.text("arvo", "$", 0, 0, 1000, None, "#000000", True)[0] for r in subpaths(s.path, n) if len(r) > 2]
    x0, x1 = min(x for r in R for x, _ in r), max(x for r in R for x, _ in r)
    y0, y1 = min(y for r in R for _, y in r), max(y for r in R for _, y in r)
    k = 2 / (y1 - y0)
    return [[((x - (x0 + x1) / 2) * k, (y - (y0 + y1) / 2) * k) for x, y in r] for r in R]


def _even(i, base):
    """Places that are spread evenly and yet look thrown."""
    f, out = 1.0, 0.0
    while i:
        f /= base
        out += f * (i % base)
        i //= base
    return out


def items(seed, kind, many=1.0):
    """What falls: [dict], the far ones first. near < 0: behind the letters."""
    g = random.Random(f"rain{seed}{kind}")
    n = {"bills": 24, "coins": 34, "stones": 36, "mix": 32, "hearts": 30, "petals": 46}[kind]
    out, sx, sy = [], g.random(), g.random()
    for i in range(max(4, round(n * many))):
        k = kind if kind != "mix" else g.choice(["bills", "bills", "coins", "stones"])
        front = i % 6 == 5                                                    # these fall before the letters, at the sides, where they hide nothing
        z = g.uniform(0.0, 1.0)
        size = (0.55 + 0.45 * z) if not front else g.uniform(1.15, 1.7)
        x = (_even(i + 1, 2) + sx) % 1.0
        if front:
            x = g.uniform(0.0, 0.11) if i % 12 == 5 else g.uniform(0.89, 1.0)
        out.append(dict(kind=k, x=x, y=(_even(i + 1, 3) + sy) % 1.0, near=size if front else -1 / size, size=size, a=[g.uniform(0, TAU) for _ in range(3)],
                        turn=[g.choice([-1, 1]) * q for q in (g.choice([1, 2]), g.choice([1, 1, 2]), g.choice([0, 1]))], sway=g.uniform(0.01, 0.035), curl=g.uniform(0.35, 0.9), falls=1 if size < 1.1 else g.choice([1, 2]),
                        sharp=g.random()))
    who = random.Random(f"who{seed}").randrange(6)                            # one head on all the notes of a design
    from . import solids
    for q in out:
        q["who"], q["solid"] = who, solids.on()
    return sorted(out, key=lambda q: q["near"])


def _rot(ax, ay, az):
    ca, sa, cb, sb, cc, sc = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)

    def f(x, y, z):
        y, z = y * ca - z * sa, y * sa + z * ca
        x, z = x * cb + z * sb, -x * sb + z * cb
        return x * cc - y * sc, x * sc + y * cc, z
    return f


def _petal(it, way, cx, cy, r):
    """A rose petal that tumbles: a shallow cup."""
    from .core import mix
    R, out = _rot(*way), []
    P = []
    for i in range(26):
        a = TAU * i / 26
        u, v = math.sin(a), -math.cos(a)
        P.append((u * 0.80 * (1 - 0.34 * v), v * 1.05 + (0.15 * math.exp(-(u / 0.34) ** 2) if v < 0 else 0)))

    def ring(k, dy=0.0):
        Q = []
        for u, v in P:
            a, b, _c = R(r * u * k, r * (v * k + dy), r * 0.42 * ((u * k) ** 2 + 0.6 * (v * k) ** 2))
            Q.append((cx + a, cy + b))
        return Q
    nx, ny, nz = R(0, 0, 1)
    lit = abs(-0.45 * nx - 0.62 * ny + 0.62 * nz)
    deep, pale = ("#6A0416", "#FF5A72") if it["sharp"] < 0.7 else ("#A8285A", "#FFB4D0")
    tone = lambda q: mix(deep, pale, max(0.0, min(1.0, q)))
    out.append(([ring(1.0)], tone(0.30 + 0.62 * lit)))
    for k, d in ((0.86, 0.10), (0.68, 0.20), (0.48, 0.32)):
        out.append(([ring(k, d * 0.9)], tone(0.30 + 0.62 * lit - d)))
    return out


def pieces(it, t, W, H, secs=10.0, k=None):
    """[([rings], colour)] of one thing at the time t (None: a still picture)."""
    m = min(W, H)
    T = 0.0 if t is None else t
    k = max(1, round(secs / 7.0))
    way = [a + TAU * q * k * T for a, q in zip(it["a"], it["turn"])]
    y = ((it["y"] + it["falls"] * k * T) % 1.0) * 1.36 - 0.18
    cx, cy = (it["x"] * 1.1 - 0.05 + it["sway"] * math.sin(way[0] + 1)) * W, y * H
    if it.get("solid") and it["kind"] in ("coins", "stones"):
        from . import solids
        coin = it["kind"] == "coins"
        r = (0.036 if coin else 0.030) * m * it["size"]
        return solids.fall("coin" if coin else "stone", cx, cy, r, way[1] / TAU, it["a"][2] + 0.45 * math.sin(way[0]), t is not None)
    if it["kind"] == "hearts":
        from . import solids
        return solids.fall("heart", cx, cy, 0.036 * m * it["size"], way[1] / TAU, 0.5 * math.sin(it["a"][2]) + 0.3 * math.sin(way[0]), t is not None)
    if it["kind"] == "petals":
        return _petal(it, way, cx, cy, 0.034 * m * it["size"])
    R = _rot(*way)
    out = []
    if it["kind"] == "bills":
        from .things import HEADS, INK, loose
        L = 0.088 * m * it["size"]
        h, n = 0.425 * L, 14
        bend = lambda u: 0.34 * L * it["curl"] * math.sin(2.2 * u + it["a"][1])
        s0 = bend(0.05) - bend(-0.05)
        back = 1 if R(-s0 / (0.1 * L), 0, 1)[2] > 0 else -1                                 # from behind it is a note too, not one in a mirror

        def at(u, v):
            x_, y_, _z = R(u * L, v * h, bend(u))
            return cx + x_, cy + y_

        def light(u):
            s = (bend(u + 0.05) - bend(u - 0.05)) / (0.1 * L)
            q = 1 / math.hypot(1, s)
            nx, ny, nz = R(-s * q, 0, q)
            if nz < 0:
                nx, ny = -nx, -ny
            return max(0.0, min(1.0, 0.42 + 0.50 * abs(nz) - 0.30 * ny - 0.16 * nx))
        rim = lambda e: [at((-1 + 2 * i / n) * (1 + e), -1 - 2 * e) for i in range(n + 1)] + [at((1 - 2 * i / n) * (1 + e), 1 + 2 * e) for i in range(n + 1)]
        out.append(([rim(0.012)], mix("#59685A", "#C9D2BF", light(0.0))))
        for i in range(n):
            u0, u1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
            e = 0.965                                                         # (its outline is drawn once: edges upon edges would make it hard)
            u0, u1 = max(-0.984, u0 - 0.004), min(0.984, u1 + 0.004)
            out.append(([[at(u0, -e), at(u1, -e), at(u1, e), at(u0, e)]], mix("#6F7C6C", "#F6F8EE", round(light((u0 + u1) / 2) * 16) / 16)))
        far = sum(light(-0.8 + 0.4 * i) for i in range(5)) / 5
        paper = mix("#6F7C6C", "#F6F8EE", round(far * 16) / 16)
        for q, c in loose(k is not None and L * k < 64, HEADS[it.get("who", 0)]):                      # (a small one in a video: what is finer than its points would only flicker)
            v = max(hex_to_rgb(c))                                            # paper goes with the light on the note, ink hardly
            out.append(([[at(back * a, b) for a, b in r] for r in q], mix(paper, c, 0.25) if v > 0.80 * (255 if v > 1 else 1) else mix(INK, c, 0.55 + 0.45 * far)))
    elif it["kind"] == "coins":
        r = 0.036 * m * it["size"]
        th = 0.13 * r
        nz = R(0, 0, 1)
        side = 1 if nz[2] >= 0 else -1
        ring = lambda q, z, n=40: [(cx + p[0], cy + p[1]) for p in (R(q * r * math.cos(TAU * i / n), q * r * math.sin(TAU * i / n), z * side) for i in range(n))]
        for j in range(6):
            out.append(([ring(1.0, th * (-1 + 2 * j / 5))], mix(GOLD[0], GOLD[1], j / 5)))
        lit = 0.35 + 0.65 * abs(nz[2]) * (0.75 + 0.25 * math.sin(3 * way[1]))
        out += [([ring(1.0, th)], mix(GOLD[1], GOLD[3], lit)), ([ring(0.86, th)], mix(GOLD[0], GOLD[1], lit)), ([ring(0.81, th)], mix(GOLD[1], GOLD[2], lit))]
        out.append(([[(cx + p[0], cy + p[1]) for p in (R(x_ * 0.52 * r * side, y_ * 0.56 * r, th * side) for x_, y_ in q)] for q in _sign()], mix(GOLD[2], GOLD[4], lit)))
    else:
        r = 0.030 * m * it["size"]
        sq = 0.72 + 0.28 * abs(math.cos(way[1]))
        a = way[2] + 0.5 * math.sin(way[0])
        co, si = math.cos(a), math.sin(a)
        P = lambda x_, y_: (cx + r * (x_ * sq * co - y_ * si), cy + r * (x_ * sq * si + y_ * co))
        top, gird, tip = -0.56, -0.16, 0.92
        X = [-1.0, -0.42, 0.42, 1.0]
        U = [-0.60, 0.0, 0.60]
        f = lambda i: ICE[int(2.5 + 2.49 * math.sin(3 * way[1] + i * 2.1 + it["sharp"] * 6))]
        out.append(([[P(-0.60, top), P(0.60, top), P(1, gird), P(0, tip), P(-1, gird)]], ICE[1]))
        for i, (q, c) in enumerate((([(X[0], gird), (U[0], top), (X[1], gird)], 0), ([(U[0], top), (U[1], top), (X[1], gird)], 1), ([(X[1], gird), (U[1], top), (X[2], gird)], 2), ([(U[1], top), (U[2], top), (X[2], gird)], 3), ([(X[2], gird), (U[2], top), (X[3], gird)], 4),
                                    ([(X[0], gird), (X[1], gird), (0, tip)], 5), ([(X[1], gird), (X[2], gird), (0, tip)], 6), ([(X[2], gird), (X[3], gird), (0, tip)], 7))):
            out.append(([[P(*p) for p in q]], f(c)))
    return out


def shapes(L, t, W, H, secs=10.0):
    """These things as shapes."""
    out = []
    for it in L:
        for R, c in pieces(it, t, W, H, secs):
            p = Path()
            for r in R:
                p.M(*r[0])
                for q in r[1:]:
                    p.L(*q)
                p.Z()
            out.append(Shape(p, fill=c, evenodd=True))
    return out


def draw(img, L, t, k, W, H, secs, cv):
    """These things on a frame that shows k points for every unit of the page."""
    import numpy as np
    h, w = img.shape[:2]
    for it in L:
        P = pieces(it, t, W, H, secs, k)
        xs, ys = [x * k for x, _ in P[0][0][0]], [y * k for _, y in P[0][0][0]]
        if max(xs) < -40 or min(xs) > w + 40 or max(ys) < -40 or min(ys) > h + 40:
            continue
        for R, c in P:
            cv.fillPoly(img, [np.round(np.array(r) * k * 16).astype(np.int32) for r in R], hex_to_rgb(c), cv.LINE_AA, 4)
    return img
