"""Balls that fill the empty room round bling letters: eyeballs with an iris like a cut stone, mirror balls of little tiles, balls of gold and chrome, balls
set all over with stones, and dice. They stand behind the word. Where they go and how eyes look about is what the metal logos have (geoart98.Glass); by
themselves they fill what the letters leave free. A ball is a handful of flat shapes, for pictures and for every frame of a video alike."""
import math
import random

import numpy as np

from . import things
from .core import hex_to_rgb, mix
from .geoart98 import IRIS, PUPIL, Glass, _eye_at, _veins

TAU = math.tau
KINDS = {"none": "None", "auto": "Random", "eye": "Eyeballs", "disco": "Mirror balls (disco)", "gold": "Gold balls", "chrome": "Chrome balls", "gems": "Balls set with stones", "dice": "Dice", "glass": "Glass marbles", "tint": "Colored glass", "bubble": "Soap bubbles", "mixed": "All mixed up", **things.KINDS}
MORE = {"none": "Nothing else", **{k: v for k, v in KINDS.items() if k not in ("none", "auto", "glass", "tint", "bubble")}}      # what can come along with the first
CLEAR = ("glass", "tint", "bubble")                                           # through these the page is seen: they lie on top, and never on a letter
GOLD = ["#3E1F04", "#7A4508", "#B87412", "#E8A820", "#FFD95A", "#FFF3B8", "#FFFFFF"]
STEEL = ["#14181F", "#39424F", "#6E7A8A", "#A4B0BE", "#D3DBE4", "#F3F7FA", "#FFFFFF"]


class Room(Glass):
    """Balls in the room that the letters leave: the largest first. taken: outlines of the letters, [(x, y)]; hits(P): which places lie in them."""

    def __init__(o, g, W, H, taken, hits, many, size, edge=0.0, clear=False, heart=None, small=0.030):
        o.W, o.H, o.m, o.kind, o.tints, o.how = W, H, min(W, H), "eye", None, "Filling"
        m, out = o.m, []
        E = np.array(taken, float) if len(taken) else np.zeros((0, 2))
        if len(E) > 2500:
            E = E[::math.ceil(len(E) / 2500)]
        J = np.random.default_rng(g.getrandbits(32))
        n = 5000
        P = np.column_stack([J.uniform(edge - 0.02 * m, W - edge + 0.02 * m, n), J.uniform(edge - 0.02 * m, H - edge + 0.02 * m, n)])
        P = P[~hits(P)]
        D = np.concatenate([np.sqrt(((P[i:i + 500, None] - E[None]) ** 2).sum(2)).min(1) for i in range(0, len(P), 500)]) if len(E) and len(P) else np.full(len(P), 9 * m)
        most, least = 0.150 * m * size, small * m * min(1.0, size)
        want = max(3, round(15 * many * max(1.0, W * H / m / m / 1.5) ** 0.5))
        if heart:
            out.append(heart)
        goal = [most, 0.8 * most] + [most * q for q in (0.62, 0.5, 0.42, 0.36, 0.30, 0.26)]
        for i in range(want):
            top = goal[min(len(goal) - 1, i // max(1, want // 8))] * g.uniform(0.85, 1.0)
            r = np.minimum(top, D * 0.97 - 0.008 * m if clear else D * 1.13 + 0.004 * m)                         # (a little of it may go behind a letter)
            for x, y, q in out:
                r = np.minimum(r, np.hypot(P[:, 0] - x, P[:, 1] - y) - q - 0.012 * m)
            if edge:
                r = np.minimum(r, np.minimum(np.minimum(P[:, 0] - edge, W - edge - P[:, 0]), np.minimum(P[:, 1] - edge, H - edge - P[:, 1])) - 0.004 * m)
            ok = np.nonzero(r >= max(least, 0.72 * min(top, float(r.max()) if len(r) else 0)))[0]
            if not len(ok):
                break
            j = int(ok[J.integers(len(ok))])
            out.append((float(P[j, 0]), float(P[j, 1]), float(r[j])))
        o.R = [q[2] / m for q in out]
        A = [((x - W / 2) / m, (y - H / 2) / m, g.random(), g.choice([-1, 1]), g.uniform(0.006, 0.012)) for x, y, _r in out]
        from . import anim
        k = anim.per_loop(6)
        o.where = lambda t: [(x + e * math.sin(TAU * (k * t * s + c)), y + e * math.sin(TAU * (k * t * s + c + 0.25))) for x, y, c, s, e in A]
        o.kinds = ["eye"] * 64
        o.turn = [(g.random(), g.random(), g.choice([-1, 1]), g.uniform(0, TAU)) for _ in range(64)]


def plan(seed, W, H, kind, taken, hits, stones, params, edge=0.0, heart=None):
    """What there is: {balls, their kinds, ...}."""
    from .geoart98 import MANY, MOVES
    g = random.Random(f"orbs{seed}")
    many = MANY.get(params.ball_many) or g.choice([0.7, 1.0, 1.0, 1.35])
    size = min(3.0, max(0.25, params.ball_scale))
    if params.ball_move in MOVES and params.ball_move not in ("auto", "classic"):
        G = Glass(g, W, H, "mirror")
    else:
        G = Room(g, W, H, taken, hits, many, size, edge, kind in CLEAR, heart, 0.044 if kind in things.KINDS else 0.030)
    pool = ["eye", "eye", "disco", "disco", "gold", "chrome", "gems", "dice"]
    if params.word_set >= 19:
        pool += ["disco", "disco"]
    if params.word_set >= 18:
        pool += ["diamond", "s_biohazard", "s_radio", "s_skull", "record", "tape", "coin", "s_dollar"]
    sets = {"mixed": pool, "hazard": things.HAZARD, "street": things.STREET if params.word_set >= 20 else [q for q in things.STREET if q not in ("boombox", "pager", "lock", "tag")]}
    few = {k: g.sample(q, len(q)) for k, q in sets.items()}                   # each of them once, before any comes again
    more = params.bl_more if params.bl_more in MORE and params.bl_more not in ("none", kind) and kind not in CLEAR else None
    draw = lambda k, i: k if k not in sets else g.choice(pool) if k == "mixed" and params.word_set < 18 else few[k][i % len(few[k])]
    K = [draw(more, i // 2) if more and i % 2 else draw(kind, i // 2 if more else i) for i in range(64)]
    fin = [params.bl_finish if params.bl_finish in ("gold", "chrome", "stones") else g.choice(["gold", "gold", "chrome", "stones", "stones"]) for _ in range(64)] if params.word_set >= 18 else ["gold"] * 64
    G.kinds = ["eye" if q == "eye" else "bubble" if q == "bubble" else "glass" if q in CLEAR else "mirror" for q in K]
    hue = [g.choice(stones) for _ in range(64)]
    if params.word_set >= 22 and kind not in sets and not more:               # all alike: one metal, and often one colour
        fin = fin[:1] * 64
        hue = hue[:1] * 64 if kind != "eye" and g.random() < 0.6 else hue
    if kind == "tint":
        G.tints = [hex_to_rgb(c[3]) for c in hue]
    return dict(glass=G, kinds=K, stones=hue, own=[g.randrange(10 ** 6) for _ in range(64)], tint=g.choice(stones), finish=fin)


def _disc(x, y, r, n=48):
    return [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]


def _spike(to, a, q0, q1, w):
    """A point that runs over an eye from the angle q0 to q1, in the direction a."""
    return [to(q0, a - w), to((q0 + q1) / 2, a - 0.42 * w), to(q1, a), to((q0 + q1) / 2, a + 0.42 * w), to(q0, a + w)]


def _eye(P, G, no, x, y, r, t, C):
    gx, gy = G.gaze(no, x, y, t)
    gz = math.sqrt(max(0.0, 1 - gx * gx - gy * gy))
    to = lambda q, a: tuple(z + r * e for z, e in zip((x, y), _eye_at(gx, gy, q, a)))
    P.append(([_disc(x, y, r * 1.035, 64)], "#0A0610"))
    n = 15
    for i in range(n):
        f = i / (n - 1)
        P.append(([_disc(x - 0.27 * r * f, y - 0.30 * r * f, r * (1.0 - 0.74 * f), 60)], mix("#8A5A78", "#FFFDF6", f ** 0.5)))
    for L in _veins(G.turn[no % 64]):
        Q = [to(*q) for q in L if math.cos(q[0]) * gz - math.sin(q[0]) * math.sin(q[1]) * math.hypot(gx, gy) > 0.12]
        if len(Q) < 3:
            continue
        A, B = [], []
        for i, (a, b) in enumerate(Q):
            (p, q), (u, w) = Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)]
            d, wd = math.hypot(u - p, w - q) + 1e-9, 0.014 * r * (1 - 0.8 * i / len(Q))
            A.append((a - (w - q) / d * wd, b + (u - p) / d * wd))
            B.append((a + (w - q) / d * wd, b - (u - p) / d * wd))
        P.append(([A + B[::-1]], "#D8364A"))
    rim = lambda q, k=60: [to(q, TAU * i / k) for i in range(k)]
    P.append(([rim(IRIS * 1.09)], "#0A0610"))
    P.append(([rim(IRIS)], C[1]))
    k = 26
    off = TAU * G.turn[no % 64][0]
    for q0, q1, c, w, s in ((0.98, 0.62, C[0], 0.50, 0.5), (0.44, 0.90, C[2], 0.52, 0.0), (0.44, 0.76, C[3], 0.46, 0.5), (0.42, 0.62, C[4], 0.40, 0.0)):
        star = []
        for i in range(k):
            a = off + TAU * (i + s) / k
            e = q1 * (1 + (0.10 if i % 2 else -0.06))
            star += _spike(to, a, q0 * IRIS, e * IRIS, w * TAU / k)
        P.append(([star], c))
    P.append(([rim(PUPIL * 1.04)], "#050308"))
    for dx, dy, rx, ry, c in ((-0.30, -0.36, 0.20, 0.145, "#FFFFFF"), (0.26, 0.30, 0.07, 0.07, "#FFFFFF")):
        P.append(([[(x + r * (dx + rx * math.cos(b) * (1 + 0.12 * math.sin(b))), y + r * (dy + ry * math.sin(b))) for b in (TAU * i / 26 for i in range(26))]], c))


def _disco(P, x, y, r, t, own, tint, turns):
    g = random.Random(own)
    rows, tip, ph = 13, g.uniform(0.18, 0.42), g.uniform(0, TAU)
    spin = TAU * turns * t + ph
    ct, st = math.cos(tip), math.sin(tip)
    at = lambda la, lo: (lambda X, Y, Z: (x + r * X, y + r * (Y * ct - Z * st), Y * st + Z * ct))(math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo))
    P.append(([_disc(x, y, r * 1.02, 64)], "#07080C"))
    P.append(([_disc(x, y, r * 0.985, 64)], "#232A36"))
    for j in range(rows):
        a0, a1 = -math.pi / 2 + math.pi * j / rows, -math.pi / 2 + math.pi * (j + 1) / rows
        mid = (a0 + a1) / 2
        n = max(4, round(26 * math.cos(mid)))
        for i in range(n):
            lo = spin + TAU * i / n
            X, Y, Z = at(mid, lo + math.pi / n)
            if Z < 0.02:
                continue
            e, f = 0.11 * (a1 - a0), 0.10 * TAU / n
            q = [at(a0 + e, lo + f), at(a0 + e, lo + TAU / n - f), at(a1 - e, lo + TAU / n - f), at(a1 - e, lo + f)]
            h = (math.sin((j * 37 + i * 101 + own % 997) * 12.9898) * 43758.5453) % 1.0
            nx, ny = (X - x) / r, (Y - y) / r                                 # every tile mirrors another place of the room: they flash as the ball turns
            v = 0.40 + 0.26 * (-0.5 * nx - 0.8 * ny) + 0.34 * math.sin(5 * (lo % TAU) * (1 if j % 2 else -1) + 8 * h) + 0.16 * (h - 0.5)
            v = max(0.0, min(0.999, v))
            c = STEEL[int(v * 7)]
            if h > 0.72:
                c = mix(c, tint[3 if v > 0.4 else 2], 0.62)
            elif h < 0.12:
                c = mix(c, "#FFC94A", 0.5)
            P.append(([[p[:2] for p in q]], c))
    P.append(([[(x - 0.36 * r + 0.30 * r * k * math.cos(TAU * i / 8), y - 0.42 * r + 0.30 * r * k * math.sin(TAU * i / 8)) for i, k in enumerate((1, 0.14) * 4)]], "#FFFFFF"))


def _metal(P, x, y, r, t, own, ramp, turns):
    """A polished ball: it mirrors a sky and a dark horizon, bent round it."""
    g = random.Random(own)
    lean, n = g.uniform(-0.25, 0.25) + 0.10 * math.sin(TAU * turns * t), 40
    c, s = math.cos(lean), math.sin(lean)
    P.append(([_disc(x, y, r * 1.03, 64)], ramp[0]))

    def curve(v):
        w = math.sqrt(max(0.0, 1 - v * v))
        out = []
        for i in range(25):
            u = i / 12 - 1
            a, b = u * w, v + 0.30 * (1 - v * v) * (1 - u * u)
            q = math.hypot(a, b)
            if q > 1:
                a, b = a / q, b / q
            out.append((x + r * (a * c - b * s), y + r * (a * s + b * c)))
        return out
    P.append(([_disc(x, y, r, 64)], ramp[1]))
    hor = 0.16 + 0.05 * math.sin(TAU * turns * t + own)
    last = curve(-1.0)
    for i in range(1, n + 1):
        v = -1 + 2 * i / n
        now, m_ = curve(v), v - 1 / n
        if m_ < hor:
            q = (m_ + 1) / (hor + 1)
            f = 1.5 + 4.4 * q ** 1.4                                          # the sky, brightest above the horizon
        else:
            q = (m_ - hor) / (1 - hor)
            f = 0.2 + 3.9 * q ** 0.9 - 2.2 * max(0.0, q - 0.75) * 4
        f = max(0.0, min(5.999, f))
        P.append(([last + curve(min(1.0, v + 1.2 / n))[::-1]], mix(ramp[int(f)], ramp[int(f) + 1], round((f - int(f)) * 6) / 6)))
        last = now
    for i in range(6):                                                        # darker towards the rim
        q0 = 1 - 0.022 * i
        ring = [_disc(x, y, r * q0, 56), _disc(x, y, r * (q0 - 0.024), 56)[::-1]]
        P.append((ring, mix(ramp[0], ramp[2], i / 6)))
    P.append(([[(x + r * (-0.34 + 0.24 * math.cos(b)), y + r * (-0.46 + 0.13 * math.sin(b))) for b in (TAU * i / 26 for i in range(26))]], ramp[6]))
    P.append(([_disc(x + 0.42 * r, y + 0.50 * r, 0.05 * r, 14)], ramp[5]))


def _gems(P, x, y, r, t, own, C, ramp, turns):
    """A ball set all over with stones."""
    g = random.Random(own)
    n = 170
    spin, tip = TAU * turns * t + g.uniform(0, TAU), g.uniform(0.15, 0.5)
    ct, st = math.cos(tip), math.sin(tip)
    P.append(([_disc(x, y, r * 1.02, 64)], ramp[0]))
    P.append(([_disc(x, y, r * 0.99, 64)], ramp[1]))
    L = []
    for i in range(n):
        b = 1 - 2 * (i + 0.5) / n
        w = math.sqrt(1 - b * b)
        lo = i * 2.399963 + spin
        X, Y, Z = w * math.sin(lo), b * ct - w * math.cos(lo) * st, b * st + w * math.cos(lo) * ct
        if Z > 0.05:
            L.append((Z, X, Y, i))
    q = 1.72 / math.sqrt(n) * r
    for Z, X, Y, i in sorted(L):
        a = math.atan2(Y, X)
        co, si = math.cos(a), math.sin(a)
        dot = lambda k, m, e=0.0: [(x + X * r * 0.965 + (k * q * Z * math.cos(z) * co - k * q * math.sin(z) * si), y + Y * r * 0.965 + (k * q * Z * math.cos(z) * si + k * q * math.sin(z) * co)) for z in (TAU * j / m + e for j in range(m))]
        h = (math.sin(i * 91.7 + own) * 43758.5453) % 1.0
        v = 0.44 + 0.30 * (-0.5 * X - 0.8 * Y) + 0.26 * math.sin(6 * TAU * turns * t + 40 * h)
        k = max(0, min(5, int(v * 6)))
        P.append(([dot(1.0, 9)], C[max(0, k - 1)]))
        P.append(([dot(0.80, 8, 0.3)], C[k]))
        P.append(([dot(0.45, 6, 0.6)], C[min(5, k + 1)]))


def _dice(P, x, y, r, t, own, C, ramp, turns):
    g = random.Random(own)
    a, b, c = (g.uniform(0, TAU) + TAU * k * t for k in (turns, g.choice([-1, 1]) * turns, 0))
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)

    def rot(p):
        X, Y, Z = p
        Y, Z = Y * ca - Z * sa, Y * sa + Z * ca
        X, Z = X * cb + Z * sb, -X * sb + Z * cb
        return X * cc - Y * sc, X * sc + Y * cc, Z
    s = r * 0.66
    N = [((0, 0, 1), (1, 0, 0), (0, 1, 0), 1), ((0, 0, -1), (-1, 0, 0), (0, 1, 0), 6), ((1, 0, 0), (0, 0, -1), (0, 1, 0), 2), ((-1, 0, 0), (0, 0, 1), (0, 1, 0), 5), ((0, 1, 0), (1, 0, 0), (0, 0, -1), 3), ((0, -1, 0), (1, 0, 0), (0, 0, 1), 4)]
    F = []
    for n, u, v, k in N:
        n_, u_, v_ = rot(n), rot(u), rot(v)
        if n_[2] > 0.01:
            F.append((n_[2], n_, u_, v_, k))
    at = lambda n_, u_, v_, p, q: (x + s * (n_[0] + p * u_[0] + q * v_[0]), y + s * (n_[1] + p * u_[1] + q * v_[1]))
    e = 0.80                                                                  # round corners: a body below, faces that end before its edge
    body = [at(n_, u_, v_, p, q) for _z, n_, u_, v_, _k in F for p in (-e, e) for q in (-1, 1)] + [at(n_, u_, v_, p, q) for _z, n_, u_, v_, _k in F for p in (-1, 1) for q in (-e, e)]
    hull = _hull(body)
    mx, my = sum(p for p, _ in hull) / len(hull), sum(q for _, q in hull) / len(hull)
    P.append(([[(mx + (p - mx) * 1.05, my + (q - my) * 1.05) for p, q in hull]], "#0A0610"))
    P.append(([hull], C[2]))
    pips = {1: [(0, 0)], 2: [(-.45, -.45), (.45, .45)], 3: [(-.48, -.48), (0, 0), (.48, .48)], 4: [(-.45, -.45), (.45, -.45), (-.45, .45), (.45, .45)], 5: [(-.48, -.48), (.48, -.48), (0, 0), (-.48, .48), (.48, .48)], 6: [(-.45, -.52), (.45, -.52), (-.45, 0), (.45, 0), (-.45, .52), (.45, .52)]}
    for _z, n_, u_, v_, k in sorted(F, key=lambda f: f[0]):
        lit = max(0.0, min(0.999, 0.42 + 0.34 * (-0.45 * n_[0] - 0.75 * n_[1]) + 0.24 * n_[2]))
        f = lit * 5
        face = [at(n_, u_, v_, 0.93 * math.copysign(abs(math.cos(z)) ** 0.28, math.cos(z)), 0.93 * math.copysign(abs(math.sin(z)) ** 0.28, math.sin(z))) for z in (TAU * (i + 0.5) / 36 for i in range(36))]
        P.append(([face], mix(C[int(f)], C[min(5, int(f) + 1)], f - int(f))))
        for p, q in pips[k]:
            w = 0.17 if k > 1 else 0.24
            for m_, col in ((1.0, ramp[1]), (0.84, ramp[4]), (0.45, ramp[6])):
                P.append(([[at(n_, u_, v_, p + w * m_ * math.cos(z), q + w * m_ * math.sin(z)) for z in (TAU * i / 18 for i in range(18))]], col))


def _hull(Q):
    Q = sorted(set((round(a, 3), round(b, 3)) for a, b in Q))
    half = lambda L: [p for p in _chain(L)][:-1]
    return half(Q) + half(Q[::-1])


def _chain(L):
    out = []
    for p in L:
        while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
            out.pop()
        out.append(p)
    return out


def pieces(d, t, secs=10.0, grow=1.0, kicks=()):
    """[([rings], colour)] of all the balls at the time t (None: a still picture)."""
    P, T = [], t or 0.0
    turns = max(1, round((secs or 10.0) / 7.0))
    for x, y, r, i in d["glass"].now(T):
        if d["kinds"][i % 64] in CLEAR:
            continue
        k, C, own = d["kinds"][i % 64], d["stones"][i % 64], d["own"][i % 64]
        r *= grow
        for cx, cy, far in kicks:                                             # something has hit the page there: it is thrown back
            q = math.hypot(x - cx, y - cy) + 1e-6
            x, y = x + (x - cx) / q * far, y + (y - cy) / q * far
        if k == "eye":
            _eye(P, d["glass"], i, x, y, r, T, C)
        elif k == "disco":
            _disco(P, x, y, r, T, own, d["tint"], turns)
        elif k in things.MAKE:
            things.MAKE[k](P, x, y, r, T, own, C, turns, d["finish"][i % 64])
        elif k == "gems":
            _gems(P, x, y, r, T, own, C, GOLD if own % 3 else STEEL, turns)
        elif k == "dice":
            _dice(P, x, y, r, T, own, C, GOLD, turns)
        else:
            _metal(P, x, y, r, T, own, GOLD if k == "gold" else STEEL, turns)
    return P


def shapes(d):
    from .core import Path, Shape
    out = []
    for R, c in pieces(d, None):
        p = Path()
        for r in R:
            p.M(*r[0])
            for q in r[1:]:
                p.L(*q)
            p.Z()
        out.append(Shape(p, fill=c, evenodd=len(R) > 1))
    return out


def draw(img, d, t, k, secs, cv, grow=1.0, kicks=()):
    """Them on a frame that shows k points for every unit of the page."""
    for R, c in pieces(d, t, secs, grow, [tuple(q / k for q in e) for e in kicks]):
        cv.fillPoly(img, [np.round(np.array(r) * k * 16).astype(np.int32) for r in R], hex_to_rgb(c), cv.LINE_AA, 4)
    return img


def clear(d):
    """Is the page seen through these?"""
    return d["kinds"][0] in CLEAR


def lens(img, d, t, k, cv):
    """The glass ones on a frame, with the word and the page bent in them."""
    from .geoart98 import lay_balls
    page = img.copy()

    def fetch(x, y):
        if len(x) < 32000:
            return cv.remap(page, x[None].astype(np.float32), y[None].astype(np.float32), cv.INTER_LINEAR)[0].astype(np.float32)
        return page[y.astype(int), x.astype(int)].astype(np.float32)
    out, B = img.astype(np.float32), d["glass"].now(t)
    lay_balls(out, [], B, d["glass"], k, fetch, t)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def lens_flat(doc, d):
    """The same as flat shapes, for a picture."""
    from .core import subpaths
    from .geoart98 import _flat
    from .geoart import AND
    from .geoart98 import _clip
    from .overprint import SC, _polys
    W, H = doc.width, doc.height
    page = _polys([[(-1, -1), (W + 1, -1), (W + 1, H + 1), (-1, H + 1)]])
    m, parts = min(doc.width, doc.height), []
    least = (0.0045 * m) ** 2
    for _name, shapes_ in doc.layers:
        for q in shapes_:
            if not q.fill or q.fill == "none":
                continue
            x0, y0, x1, y1 = q.path.bbox()
            if (x1 - x0) * (y1 - y0) < least:                                 # (what is too small to be seen in a marble)
                continue
            G = [[(int(x * SC), int(y * SC)) for x, y in p] for p in subpaths(q.path, 3) if len(p) > 2]
            if G and (x0 < 0 or y0 < 0 or x1 > W or y1 > H):                  # (past its edge the page goes on as in a mirror)
                G = _clip(G, page, AND)
            if G:
                parts.append((G, q.fill))
    d["glass"].shadows = False                                               # (the wall is far behind them)
    size = []
    for G, _c in parts:
        X, Y = [p[0] for q in G for p in q], [p[1] for q in G for p in q]
        size.append((min(X) / SC, min(Y) / SC, max(X) / SC, max(Y) / SC))
    A = d["glass"]
    for x, y, r, no in A.now(0.0):                                            # every ball gets what can be seen in it, and nothing finer than it shows
        (lx, ly), _way, far, _at = A.lens(x, y, r, A.kinds[no % 64])
        far = float(far[-1])
        near = lambda a, b, at, n: any(p < at + far and q > at - far for p, q in ((a, b), (-b, -a), (2 * n - b, 2 * n - a)))
        fine = 0.0040 * m * far / r
        some = [q for q, (a, b, c, e) in zip(parts, size) if max(c - a, e - b) > fine and near(a, c, lx, W) and near(b, e, ly, H)]
        _flat(doc, some, [(x, y, r, no)], A, doc.background or "#000000", False)
