"""Balls that fill the empty room round bling letters: eyeballs with an iris like a cut stone, mirror balls of little tiles, balls of gold and chrome, balls
set all over with stones, and dice. They stand behind the word. Where they go and how eyes look about is what the metal logos have (geoart98.Glass); by
themselves they fill what the letters leave free. A ball is a handful of flat shapes, for pictures and for every frame of a video alike."""
import functools
import math
import random

import numpy as np

from . import neonpop, solids, things, traced
from .core import hex_to_rgb, mix
from .geoart98 import IRIS, PUPIL, Glass, _eye_at, _veins

TAU = math.tau
KINDS = {"none": "None", "auto": "Random", "eye": "Eyeballs", "head": "Little heads", "disco": "Mirror balls (disco)", "gold": "Gold balls", "chrome": "Chrome balls", "gems": "Balls set with stones", "dice": "Dice", "glass": "Glass marbles", "tint": "Colored glass", "bubble": "Soap bubbles", "mixed": "All mixed up", **things.KINDS}
KINDS.update(heart="Hearts", love="Hearts, rings and bottles")
MORE = {"none": "Nothing else", **{k: v for k, v in KINDS.items() if k not in ("none", "auto", "glass", "tint", "bubble")}}      # what can come along with the first
CLEAR = ("glass", "tint", "bubble")                                           # through these the page is seen: they lie on top, and never on a letter
GOLD = ["#3E1F04", "#7A4508", "#B87412", "#E8A820", "#FFD95A", "#FFF3B8", "#FFFFFF"]
STEEL = ["#14181F", "#39424F", "#6E7A8A", "#A4B0BE", "#D3DBE4", "#F3F7FA", "#FFFFFF"]


class Room(Glass):
    """Balls in the room that the letters leave: the largest first. taken: outlines of the letters, [(x, y)]; hits(P): which places lie in them."""

    def __init__(o, g, W, H, taken, hits, many, size, edge=0.0, clear=False, heart=None, small=0.030, free=0.0):
        o.W, o.H, o.m, o.kind, o.tints, o.how, o.box = W, H, min(W, H), "eye", None, "Filling", None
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
            r = np.minimum(top, D * 0.97 - (0.008 * m if clear and not free else free) if clear or free else D * 1.13 + 0.004 * m)                         # (a little of it may go behind a letter)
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
    from .geoart98 import BOX, MANY
    g = random.Random(f"orbs{seed}")
    many = MANY.get(params.ball_many) or g.choice([0.7, 1.0, 1.0, 1.35])
    size = min(3.0, max(0.25, params.ball_scale))
    new = params.word_set >= 44
    if new and len(taken):
        q, m = np.array(taken, float), min(W, H)
        BOX.set(tuple(float(v) for v in ((q[:, 0].min() - W / 2) / m, (q[:, 1].min() - H / 2) / m, (q[:, 0].max() - W / 2) / m, (q[:, 1].max() - H / 2) / m)))
    try:
        return _plan(seed, W, H, kind, taken, hits, stones, params, edge, heart, g, many, size, new)
    finally:
        BOX.set(None)


def _plan(seed, W, H, kind, taken, hits, stones, params, edge, heart, g, many, size, new):
    from .geoart98 import MOVES
    if params.ball_move in MOVES and params.ball_move not in ("auto", "classic"):
        G = Glass(g, W, H, "mirror")
    elif new and kind not in CLEAR and not heart and not edge and random.Random(f"rings{seed}").random() < 0.40:      # they fly round the word now and then, by themselves
        from . import params as P_
        import dataclasses
        turn = random.Random(f"ring{seed}")
        q = dataclasses.replace(params, ball_move=turn.choice(["orbit", "orbit", "orbit_up", "orbit_cross", "orbit_belts"]))
        old = P_.get()
        P_.use(q)
        try:
            G = Glass(g, W, H, "mirror")
        finally:
            P_.use(old)
    else:
        G = Room(g, W, H, taken, hits, many, size, edge, kind in CLEAR, heart, 0.044 if kind in things.KINDS and not new else 0.030, 0.040 * min(W, H) if new else 0.0)   # (the word turns: room for that)
    pool = ["eye", "eye", "disco", "disco", "gold", "chrome", "gems", "dice"]
    if params.word_set >= 19:
        pool += ["disco", "disco"]
    if params.word_set >= 18:
        pool += ["diamond", "s_biohazard", "s_radio", "s_skull", "record", "tape", "coin", "s_dollar"]
    if new:                                                                   # diamonds before all else
        pool = [q for q in pool if q not in ("eye", "diamond", "dice")] + ["eye"] + ["diamond"] * 5 + ["dice"] * 3 + ["iced"] * 3
    sets = {"mixed": pool, "hazard": things.HAZARD, "street": things.STREET if params.word_set >= 20 else [q for q in things.STREET if q not in ("boombox", "pager", "lock", "tag")]}
    if params.word_set >= 27:
        sets["street"] = things.STREET + [q for q in things.riches.KINDS if q != "gob"]
    if new:
        sets["street"] = [*sets["street"], "iced"]
    if "love" in (kind, params.bl_more):                                      # (only then: it would shift what comes by chance)
        sets["love"] = ["heart", "heart", "ring", "heart", "diamond", "heart", "bottle", "lock"]
    few = {k: g.sample(q, len(q)) for k, q in sets.items()}                   # each of them once, before any comes again
    sets["japan"] = things.japanart.OBJECTS                                   # dice of its own, so that other designs stay as they were
    few["japan"] = random.Random(f"japan{seed}").sample(sets["japan"], len(sets["japan"]))
    more = params.bl_more if params.bl_more in MORE and params.bl_more not in ("none", kind) and kind not in CLEAR else None
    draw = lambda k, i: k if k not in sets else g.choice(pool) if k == "mixed" and params.word_set < 18 else few[k][i % len(few[k])]
    K = [draw(more, i // 2) if more and i % 2 else draw(kind, i // 2 if more else i) for i in range(64)]
    fin = [params.bl_finish if params.bl_finish in ("gold", "chrome", "stones", "holo") else g.choice(["gold", "gold", "chrome", "stones", "stones"]) for _ in range(64)] if params.word_set >= 18 else ["gold"] * 64
    G.kinds = ["eye" if q == "eye" else "bubble" if q == "bubble" else "glass" if q in CLEAR else "mirror" for q in K]
    from . import walls
    if walls.LOVE.get():                                                      # Valentine's Day: reds and pinks alone
        from .bling import STONE
        stones = [STONE[q] for q in ("ruby", "ruby", "pink")]
    hue = [g.choice(stones) for _ in range(64)]
    if params.word_set >= 22 and kind not in sets and not more:               # all alike: one metal, and often one colour
        fin = fin[:1] * 64
        hue = hue[:1] * 64 if kind != "eye" and g.random() < 0.6 else hue
    if params.bl_finish not in ("gold", "chrome", "stones", "holo") and "iced" in K:   # bills: green ones first of all, and gold ones
        turn = random.Random(f"bills{seed}")
        fin = [turn.choice(["stones", "stones", "gold"]) if k == "iced" else q for k, q in zip(K, fin)]
    if neonpop.on():                                                          # foil, and stones of every colour
        if params.bl_finish in ("auto", ""):
            fin = ["holo" if i % 3 else "stones" for i in range(64)]
        hue = [stones[(i * 5) % len(stones)] for i in range(64)]
    if kind == "tint":
        G.tints = [hex_to_rgb(c[3]) for c in hue]
    return dict(round=new, glass=G, kinds=K, stones=hue, soft=params.word_set >= 27, solid=params.word_set >= solids.SINCE, own=[g.randrange(10 ** 6) for _ in range(64)], tint=g.choice(stones), finish=fin)


def _disc(x, y, r, n=48):
    return [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]


def _spike(to, a, q0, q1, w):
    """A point that runs over an eye from the angle q0 to q1, in the direction a."""
    return [to(q0, a - w), to((q0 + q1) / 2, a - 0.42 * w), to(q1, a), to((q0 + q1) / 2, a + 0.42 * w), to(q0, a + w)]


def _eye(P, G, no, x, y, r, t, C):
    gx, gy = G.gaze(no, x, y, t)
    gz = math.sqrt(max(0.0, 1 - gx * gx - gy * gy))
    to = lambda q, a: tuple(z + r * e for z, e in zip((x, y), _eye_at(gx, gy, q, a)))
    P.append(([_disc(x, y, r * (1.010 if things.SOFT.get() else 1.035), 64)], "#0A0610"))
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


def _disco(P, x, y, r, t, own, tint, turns, page=None):
    """A mirror ball. The tiles turn, what they mirror stays where it is: the room comes from a photograph (traced.py), and
    page, (rows of its colours, how many of them for a unit, a colour that stands out), is what hangs about it: the letters and the wall show in it, more so near its edge."""
    g = random.Random(own)
    rows, tip, ph = 18, g.uniform(0.18, 0.42) * g.choice((1, 1, -1)), g.uniform(0, TAU)
    spin = TAU * turns * t + ph
    ct, st = math.cos(tip), math.sin(tip)
    at = lambda la, lo, q=1.0: (lambda X, Y, Z: (x + q * r * X, y + q * r * (Y * ct - Z * st), Y * st + Z * ct))(math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo))
    near = None
    if page:
        near, per, loud = page
        pw, ph_ = len(near[0]), len(near)
        tint = [loud] * 6
    seen, flip = traced.mirrored(), g.choice((-1, 1))
    n0 = len(seen)
    lamps = [(math.cos(w) * d, math.sin(w) * d, mix(tint[3], "#FFFFFF", 0.25) if k else "#FFFFFF", s) for k, (w, d, s) in enumerate(((g.uniform(3.5, 4.4), g.uniform(0.50, 0.66), 0.34), (g.uniform(0.2, 1.4), g.uniform(0.62, 0.82), 0.27), (g.uniform(1.8, 2.9), g.uniform(0.66, 0.84), 0.22)))]
    lamps = [(a, b, _rgb1(c), s) for a, b, c, s in lamps]
    top = y - r * ct                                                          # what it hangs from
    for q, c in ((1.16, "#07080C"), (1.0, "#8A93A3")):
        P.append(([_disc(x, top - 0.085 * r, 0.085 * r * q, 24), _disc(x, top - 0.085 * r, 0.055 * r / q, 24)[::-1]], c))
    for w, h, c in ((0.155, 0.085, "#07080C"), (0.13, 0.065, "#5B6474"), (0.05, 0.065, "#DCE4EC")):
        P.append(([[(x - w * r, top - h * r * 0.4), (x + w * r, top - h * r * 0.4), (x + w * r, top + 0.2 * r), (x - w * r, top + 0.2 * r)]], c))
    P.append(([_disc(x, y, r * 1.025, 72)], "#07080C"))
    for k in range(6):                                                        # the edges of the glass, that catch the light
        q = 1 - 0.13 * k
        P.append(([_disc(x - 0.16 * r * k / 5, y - 0.20 * r * k / 5, r * q, 60)], mix("#2E3540", "#D6E0E8", k / 5)))
    for j in range(rows):
        a0, a1 = -math.pi / 2 + math.pi * j / rows, -math.pi / 2 + math.pi * (j + 1) / rows
        mid = (a0 + a1) / 2
        n = max(4, round(2 * rows * math.cos(mid)))
        off = TAU * ((j * 0.381966) % 1.0) / n
        for i in range(n):
            lo = spin + off + TAU * i / n
            X, Y, Z = at(mid, lo + math.pi / n)
            if Z < 0.015:
                continue
            h = [(math.sin((j * 37 + i * 101 + own % 997) * k) * 43758.5453) % 1.0 for k in (12.9898, 7.233, 3.117)]
            e, f = 0.055 * (a1 - a0), 0.055 * TAU / n
            w = 0.05 * (h[0] - 0.5) * (a1 - a0)                               # none is glued quite straight
            q = [at(a0 + e + w, lo + f), at(a0 + e - w, lo + TAU / n - f), at(a1 - e - w, lo + TAU / n - f), at(a1 - e + w, lo + f)]
            nx, ny = (X - x) / r + 0.13 * (h[1] - 0.5), (Y - y) / r + 0.13 * (h[2] - 0.5)
            c = seen[max(0, min(n0 - 1, int((ny + 1) / 2 * n0)))][max(0, min(n0 - 1, int((flip * nx + 1) / 2 * n0)))]
            v = sum(c) / 3
            c = [(v + (u - v) * 0.55 + e) for u, e in zip(c, (0.0, -0.012, 0.02))]        # silver, not the green of old glass
            k = 0.62 + 0.75 * h[0] + (0.55 if h[0] > 0.86 else 0)
            c = [min(1.0, max(0.02, (u - 0.15) * 1.9 * k)) for u in c]
            if near:                                                          # a mirror at the edge looks far to the side, one in the middle back at us
                d2 = min(1.0, nx * nx + ny * ny)
                far = r * (0.55 + 2.7 * d2)
                q_ = near[min(ph_ - 1, max(0, int((y + ny * far) * per)))][min(pw - 1, max(0, int((x + nx * far) * per)))]
                g_ = sum(q_) / 3
                q_ = [min(1.0, max(0.0, g_ + (e - g_) * 1.45)) for e in q_]     # (glass so small shows colours purer than they are)
                k = min(0.95, (0.60 + 0.42 * d2 ** 0.5) * (0.45 + 0.65 * max(q_)))
                v = sum(c) / 3
                c = [u * (1 - k) + k * min(1.0, e * (0.42 + 1.0 * h[0]) + 0.34 * v * v) for u, e in zip(c, q_)]
            for lx, ly, lc, wide in lamps:
                k = math.exp(-(((nx - lx) ** 2 + (ny - ly) ** 2) / wide ** 2) * 1.6)
                k = 0.95 * k if h[1] > 0.22 else 0.25 * k
                c = [v + (u - v) * k for u, v in zip(lc, c)]
            if h[2] > 0.955:                                                  # one that looks at something else
                c = [0.5 * v + 0.5 * u for u, v in zip(_rgb1(mix(tint[3], "#FFFFFF", 0.3)), c)]
            P.append(([[p[:2] for p in q]], "#%02X%02X%02X" % tuple(max(0, min(255, int(16 * round(u * 255 / 16)))) for u in c)))
    for k0, (X, Y, L) in enumerate(((-0.02 * flip, -0.01, 0.27), (lamps[0][0], lamps[0][1], 0.17), (lamps[1][0], lamps[1][1], 0.12))):     # where the lamps stand in it, it glints
        L *= r * (0.80 + 0.20 * math.sin(TAU * turns * t + 2.1 * k0 + own % 7))
        P.append(([[(x + r * X + L * k * math.cos(TAU * i / 8 + 0.2), y + r * Y + L * k * math.sin(TAU * i / 8 + 0.2)) for i, k in enumerate((1, 0.09) * 4)]], "#FFFFFF"))


@functools.lru_cache(maxsize=256)
def _rgb1(c):
    return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))


def _metal(P, x, y, r, t, own, ramp, turns):
    """A polished ball: it mirrors a sky and a dark horizon, bent round it."""
    g = random.Random(own)
    lean, n = g.uniform(-0.25, 0.25) + 0.10 * math.sin(TAU * turns * t), 40
    c, s = math.cos(lean), math.sin(lean)
    P.append(([_disc(x, y, r * (1.008 if things.SOFT.get() else 1.03), 64)], ramp[0]))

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
    P.append(([[(mx + (p - mx) * (1.014 if things.SOFT.get() else 1.05), my + (q - my) * (1.014 if things.SOFT.get() else 1.05)) for p, q in hull]], "#0A0610"))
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


def about(a, per, word=None, there=1.0):
    """What the mirror balls see of the page: a: a small picture of it, per: its points for a unit of the page. word: the letters that stand before it (their colours and
    where they are), there: how much they are there."""
    a = a.astype(np.float32) / 255
    if word is not None and there > 0.01:
        a = a + (word[0] - a) * (word[1] * there)[..., None]
    q = a.reshape(-1, 3)
    hi, lo = q.max(1), q.min(1)
    w = (hi - lo) ** 2 * hi
    c = (q * w[:, None]).sum(0) / max(1e-6, w.sum()) if w.sum() > 1e-3 * len(q) else np.array([0.8, 0.87, 1.0])
    c = c / max(1e-3, c.max())
    return a.tolist(), per, "#%02X%02X%02X" % tuple(int(255 * v) for v in c)


def mirrors(d):
    from . import params
    return any(k == "disco" or k in ("diamond", "ring", "dice") and params.get().word_set >= 44 for k in d["kinds"])


def look(doc, d):
    """The balls of a picture that is ready are drawn once more, now that there is something to see in them."""
    if not mirrors(d):
        return
    from .export import render
    n = 108
    for name, part in (("Balls", 0), ("Balls before", 1)):
        L = [q for q in doc.layers if q[0] == name]
        if not L:
            continue
        kept = list(L[0][1])
        L[0][1][:] = []
        a = np.asarray(render(doc, n).convert("RGB"))
        L[0][1][:] = shapes(d, about(a, n / max(doc.width, doc.height)), part) or kept


def before(d):
    """Do some of them pass before the word?"""
    return bool(getattr(d["glass"], "deep", None)) and d.get("round", False)


def pieces(d, t, secs=10.0, grow=1.0, kicks=(), page=None, part=None):
    """[([rings], colour)] of all the balls at the time t (None: a still picture)."""
    things.SOFT.set(bool(d.get("soft")))
    P, T = [], t or 0.0
    turns = max(1, round((secs or 10.0) / 7.0))
    far = d["glass"].behind(T) if part is not None and before(d) else None
    for x, y, r, i in d["glass"].now(T):
        if far is not None and (i in far) != (part == 0):
            continue
        if d["kinds"][i % 64] in CLEAR:
            continue
        k, C, own = d["kinds"][i % 64], d["stones"][i % 64], d["own"][i % 64]
        r *= grow
        for cx, cy, push in kicks:                                             # something has hit the page there: it is thrown back
            q = math.hypot(x - cx, y - cy) + 1e-6
            x, y = x + (x - cx) / q * push, y + (y - cy) / q * push
        if k == "eye":
            _eye(P, d["glass"], i, x, y, r, T, C)
        elif k == "head":                                                     # of gold, of chrome, or of the colour of a stone
            from . import headball
            fin = d["finish"][i % 64]
            P += headball.pieces(x, y, r, d["glass"].gaze(i, x, y, T), headball.ramp("gold" if fin == "gold" else "chrome") if fin != "stones" else (mix(C[0], "#000000", 0.5), *C), own % 10 < 6, t is not None, i, T)
        elif k == "disco":
            _disco(P, x, y, r, T, own, d["tint"], turns, page)
        elif d.get("solid") and k in solids.MAKE:                             # true solids (solids.py)
            things.LIVE.set(d["glass"].m if t is not None else 0)
            things.PAGE.set(page)                                             # (seen through what is clear)
            solids.MAKE[k](P, x, y, r, T, own, C, turns, d["finish"][i % 64])
        elif k in things.MAKE:
            things.MAKE[k](P, x, y, r, T, own, C, turns, d["finish"][i % 64])
        elif k == "gems":
            _gems(P, x, y, r, T, own, C, GOLD if own % 3 else STEEL, turns)
        elif k == "dice":
            from . import cleargem, params
            if params.get().word_set >= 44:
                cleargem.die(P, x, y, r, T, own, C, turns, page, d["glass"].m if t is not None else 0)
            else:
                _dice(P, x, y, r, T, own, C, GOLD, turns)
        else:
            _metal(P, x, y, r, T, own, GOLD if k == "gold" else STEEL, turns)
    return P


def shapes(d, page=None, part=None):
    from .core import Path, Shape
    out = []
    for R, c in pieces(d, None, page=page, part=part):
        p = Path()
        for r in R:
            p.M(*r[0])
            for q in r[1:]:
                p.L(*q)
            p.Z()
        out.append(Shape(p, fill=c, evenodd=len(R) > 1))
    return out


def draw(img, d, t, k, secs, cv, grow=1.0, kicks=(), word=None, there=1.0, part=None):
    """Them on a frame that shows k points for every unit of the page."""
    page = None
    if mirrors(d):
        h, w = img.shape[:2]
        z = 72 / min(w, h)
        a = cv.resize(img, (max(1, round(w * z)), max(1, round(h * z))), interpolation=cv.INTER_AREA)
        page = about(a, z * k, word, there)
    for R, c in pieces(d, t, secs, grow, [tuple(q / k for q in e) for e in kicks], page, part):
        cv.fillPoly(img, [np.round(np.array(r) * k * 16).astype(np.int32) for r in R], hex_to_rgb(c), cv.LINE_AA, 4)
    return img


def clear(d):
    """Is the page seen through these?"""
    return d["kinds"][0] in CLEAR


def lens(img, d, t, k, cv, part=None):
    """The glass ones on a frame, with the word and the page bent in them."""
    from .geoart98 import lay_balls
    page = img.copy()

    def fetch(x, y):
        if len(x) < 32000:
            return cv.remap(page, x[None].astype(np.float32), y[None].astype(np.float32), cv.INTER_LINEAR)[0].astype(np.float32)
        return page[y.astype(int), x.astype(int)].astype(np.float32)
    out, B = img.astype(np.float32), d["glass"].now(t)
    if part is not None and before(d):
        far = d["glass"].behind(t)
        B = [q for q in B if (q[3] in far) == (part == 0)]
    elif part == 0:
        return img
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
    far = A.behind(0.0) if before(d) else ()                                  # (in a picture those behind the word are left out: nothing of them may lie on a letter)
    for x, y, r, no in [q for q in A.now(0.0) if q[3] not in far]:                                            # every ball gets what can be seen in it, and nothing finer than it shows
        (lx, ly), _way, far, _at = A.lens(x, y, r, A.kinds[no % 64])
        far = float(far[-1])
        near = lambda a, b, at, n: any(p < at + far and q > at - far for p, q in ((a, b), (-b, -a), (2 * n - b, 2 * n - a)))
        fine = 0.0040 * m * far / r
        some = [q for q, (a, b, c, e) in zip(parts, size) if max(c - a, e - b) > fine and near(a, c, lx, W) and near(b, e, ly, H)]
        _flat(doc, some, [(x, y, r, no)], A, doc.background or "#000000", False)
