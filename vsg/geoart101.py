"""Creatures of modelling clay (own designs): soft lumps with googly eyes, in one ordered dither over the whole page. In a video they are
squashed into a new shape a few times a second, sway, blink, and their eyes leap about."""
import math
import random

import numpy as np

from . import anim, clay, params
from .core import Doc, mix
from .geoart61 import _balls, _march, _out, _pixels, _soft
from .geoart98 import N, _jumps, _leaps, _spots, _together
from .geoart99 import _field, _ring, _set

TAU = math.tau
# name, page, the clays, the colours of a running page
SETS = [("Bubblegum", "#FFD0E8", ["#FF4FA0", "#7A5CFF", "#22C8E8", "#FFB02E", "#38C86A"], ["#FF9AD0", "#B8A0FF", "#8AE8FF", "#FFF0A0"]),
        ("Candy Shop", "#FFF0D8", ["#F0284A", "#1E88F0", "#FFB81E", "#2EB86A", "#A03CE0"], ["#FFD86A", "#FF9A7A", "#FF7AB8", "#9AD8FF"]),
        ("Midnight Toys", "#14102E", ["#FF4F8A", "#5AE0C8", "#FFD23A", "#8A6AFF", "#FF7A3A"], ["#14102E", "#3A1E7A", "#7A2EA8", "#1E3A9A"]),
        ("Acid Rave", "#0E0818", ["#C8FF2E", "#FF2E9A", "#22D8FF", "#FF8A1E", "#9A4CFF"], ["#FF2E88", "#FF8A00", "#FFE600", "#2BE36A", "#16C7FF", "#7A3CFF"]),
        ("Mint Jelly", "#A8F0D0", ["#FF6A5A", "#5A5CE8", "#FFC43A", "#1E9A8A", "#E85AB0"], ["#5AE0B0", "#C8FFB0", "#7AD0F0", "#F0FFD8"]),
        ("Tomato Soup", "#F0483A", ["#FFE0B0", "#2E3A8A", "#FFB01E", "#5AD0C0", "#FF9AC0"], ["#F0483A", "#FF8A4A", "#C02A4A", "#FFC06A"])]
_KEPT = {}


def _make(rng, W, H):
    v, ch = rng.uniform, rng.choice
    m = min(W, H)
    nm, bg, C, run = ch(SETS)
    fine = ch([200, 225, 250])
    px = m / fine
    cols, rows = math.ceil(W / px - 1e-6), math.ceil(H / px - 1e-6)
    lay = ch(["few", "few", "crowd", "crowd", "one"])
    S = []
    want, sizes = {"one": (1, (0.40, 0.42)), "few": (5, (0.17, 0.27)), "crowd": (13, (0.10, 0.19))}[lay]
    want = max(1, round(want * (max(W, H) / m / 1.78) ** 0.7)) if want > 1 else 1
    if lay == "one":
        S.append((cols / 2, rows * 0.52, sizes[1] * fine))
        want, sizes = 1 + ch([7, 9, 12]), (0.075, 0.13)
    for i in range(3000):
        r = fine * (sizes[1] + (sizes[0] - sizes[1]) * (i / 3000) ** 0.5) * v(0.88, 1.0)
        x, y = v(r * 0.95, cols - r * 0.95), v(r * 0.95, rows - r * 0.95)
        if all(math.hypot(x - a, y - b) > (r + c) * 0.93 for a, b, c in S):
            S.append((x, y, r))
            if len(S) >= want:
                break
    who, last = [], None
    for i, (x, y, r) in enumerate(S):
        while True:                                                           # a lump with room for a face: heavy in the middle
            B, k, kind = _balls(rng)
            wide = max(math.hypot(b[0], b[1]) + b[3] for b in B)
            if kind != "ring" and max(b[3] for b in B) > 0.40 * wide:
                break
        head = max(range(len(B)), key=lambda j: B[j][3] * 1.6 - math.hypot(B[j][0], B[j][1]) * 0.35)
        last = ch([c for c in C if c != last])
        n = ch([1, 2, 2, 2, 3])
        who.append((np.array([b[:3] for b in B], float), np.array([b[3] for b in B], float), k * (2.4 if i == 0 and lay == "one" else 1.5), head, last, n, ch(["#2A7AF0", "#1FA85A", "#8A4A1E", "#7A2EE0", "#E0381E", "#0E9AA8"]), rng.random() < 0.45, rng.randrange(10 ** 9),
                    ch([-1, 1]), v(0, TAU)))
    field = _field(rng, W, H) if rng.random() < 0.55 else None
    return dict(nm=nm, bg=bg, C=C, run=run, px=px, cols=cols, rows=rows, S=S, who=who, field=field, lay=lay, wob=rng.randrange(10 ** 9))


def _lump(d, i):
    """One of them as it is now: (covered, its light, the places of the eyes)."""
    P, r, k, head, _col, n, _iris, _mouth, own, way, ph = d["who"][i]
    size = d["S"][i][2]
    g = max(16, round(2.8 * size))
    P, r = P.copy(), r.copy()
    lo, hi = (P - r[:, None]).min(0), (P + r[:, None]).max(0)
    P -= (lo + hi) / 2
    s = 0.90 / max(np.hypot(P[:, 0], P[:, 1]) + r + k * 0.12)
    P, r, k = P * s, r * s, k * s
    T = 0.0
    if anim.t() is not None:
        P, r = clay.squeeze(P, r)
        T = anim.t()
        q = 0.95 / max(0.95, (np.hypot(P[:, 0], P[:, 1]) + r + k * 0.12).max())
        P, r, k = P * q, r * q, k * q
    a = 0.42 * math.sin(TAU * anim.per_loop(4.0) * T + ph) if anim.t() is not None else 0.42 * math.sin(ph)      # it sways, its face to the front
    c, z = math.cos(a), math.sin(a)
    P[:, 0], P[:, 2] = P[:, 0] * c - P[:, 2] * z, P[:, 0] * z + P[:, 2] * c
    hit, pics = _march(random.Random(d["wob"] + i), P, r, k, d["light"], g, g, g / 2.8)
    h = P[head]
    R = r[head] * 1.05
    e = R * {1: 0.62, 2: 0.47, 3: 0.38}[n]
    at = {1: [(0, -0.12)], 2: [(-0.50, -0.14), (0.50, -0.14)], 3: [(-0.62, -0.02), (0.62, -0.02), (0.0, -0.52)]}[n]
    lead = 0.55 * math.sin(a) * R
    q = random.Random(own)
    eyes = [(g / 2 + (h[0] + x * R - lead) * g / 2.8, g / 2 + (h[1] + y * R) * g / 2.8, e * q.uniform(0.86, 1.12) * g / 2.8) for x, y in at]
    return hit, np.clip(pics[0] * 0.92 + pics[1] * (1 - pics[0]), 0, 1), eyes, (g / 2 + (h[0] - lead) * g / 2.8, g / 2 + (h[1] + 0.52 * R) * g / 2.8, R * 0.42 * g / 2.8), g


def _show(d, W, H):
    """The pixels of this moment: (numbers, colours)."""
    t, rows, cols, S = anim.t(), d["rows"], d["cols"], d["S"]
    P = clay.Tones(rows, cols, 2)
    ramps = []
    dark = "#160A24"

    def cover(on, val, ramp, x, y):
        q = P.at(np.stack([on, val * on]).astype(np.float32), x, y)
        if not q:
            return
        if ramp not in ramps:
            ramps.append(ramp)
        k = q[1][0] > 0.5
        P.D[0][q[0]] = np.where(k, q[1][1] / np.maximum(q[1][0], 1e-3), P.D[0][q[0]])
        P.D[1][q[0]] = np.where(k, 0.0, P.D[1][q[0]])
        P.R[q[0]] = np.where(k, ramps.index(ramp) + 1, P.R[q[0]])
    L = d["light"]
    deep = clay.depth(S, cols, rows) if t is not None else [(0.0, 0.0, 0.5)] * len(S)
    spots = clay.places(S, cols, rows, clay.path(["hover", "hover", "still", "bounce"] if d["lay"] != "one" else ["hover", "still"])) if t is not None else [[(x, y)] for x, y, _r in S]
    lumps = clay.kept("clay_eyes", W, H, lambda: [_lump(d, i) for i in range(len(S))]) if t is not None else [_lump(d, i) for i in range(len(S))]
    for i in sorted(range(len(S)), key=lambda i: deep[i][2]):
        hit, val, eyes, mouth, g = lumps[i]
        _p, _r, _k, _h, col, n, iris, grin, own, _w, _ph = d["who"][i]
        ax, ay, z = deep[i]
        r = S[i][2]
        ramp = [mix(mix(col, "#2A0F5C", 0.62), "#000000", 0.12), mix(col, "#4A1470", 0.26), col, mix(col, "#FFFFFF", 0.42), mix(col, "#FFFFFF", 0.9)]
        b = max(1, round(r * 0.07))
        o = 3 * b + 2
        sh = np.clip((_soft(np.pad(hit.astype(float), o), b) - 0.14) / 0.86, 0, 1) * 0.62
        for x, y in spots[i]:
            X, Y = x + ax - g / 2, y + ay - g / 2
            q = P.at(sh, x + ax * 0.25 - g / 2 - o - L[0] * r * 0.28 * (0.5 + z), y + ay * 0.25 - g / 2 - o - L[1] * r * 0.28 * (0.5 + z))
            if q:
                on = P.R[q[0]] == 0
                P.D[1][q[0]] = np.where(on, np.maximum(P.D[1][q[0]], q[1]), P.D[1][q[0]])
                P.D[0][q[0]] = np.where(on, P.D[0][q[0]], P.D[0][q[0]] * (1 - 0.7 * q[1]))
            cover(hit, val, ramp, X, Y)
            yy, xx = np.mgrid[0:g, 0:g] + 0.5
            if grin:
                a, b_, c = mouth
                D = np.hypot(xx - a, (yy - b_) * 1.15)
                gap = 1.0 if t is None else 0.75 + 0.25 * math.sin(TAU * anim.per_loop(2.2) * t + own % 7)
                on = (D < c) & (yy > b_ - c * 0.1) & (yy < b_ + c * gap)
                cover(on & hit, np.zeros((g, g)), [dark], X, Y)
                cover(on & hit & (np.hypot(xx - a, yy - b_ - c * 0.95 * gap) < c * 0.55), np.full((g, g), 0.7), ["#A81E4A", "#FF6A8A"], X, Y)
            gz = _look(d, i, own, x / cols, y / rows, t)
            shut = _blink(own, t)
            for a, b_, e in eyes:
                D = np.hypot(xx - a, yy - b_) / e
                cover(D < 1.16, np.zeros((g, g)), [ramp[0]], X, Y)
                cover(D < 1.0, np.clip(1.25 - 0.55 * ((xx - a) * 0.5 + (yy - b_) * 0.8) / e * 1.0 - 0.35 * D ** 3, 0, 1), ["#8E7AA8", "#FFFFFF"], X, Y)
                ix, iy = a + gz[0] * e * 0.95, b_ + gz[1] * e * 0.95
                Q = np.hypot(xx - ix, yy - iy) / e
                cover((D < 1.0) & (Q < 0.60), np.zeros((g, g)), [dark], X, Y)
                cover((D < 1.0) & (Q < 0.52), np.clip(0.55 + 0.6 * ((yy - iy) + (xx - ix) * 0.4) / e, 0, 1), [mix(iris, "#000000", 0.35), iris, mix(iris, "#FFFFFF", 0.55)], X, Y)
                cover((D < 1.0) & (Q < 0.29), np.zeros((g, g)), [dark], X, Y)
                cover(np.hypot(xx - ix + 0.22 * e, yy - iy + 0.24 * e) / e < 0.15, np.ones((g, g)), ["#FFFFFF"], X, Y)
                if shut > 0.02:                                               # the lid comes down
                    cover((D < 1.08) & (yy < b_ - e * 1.08 + 2.16 * e * shut), np.clip(0.50 - 0.22 * (yy - b_) / e, 0, 1), ramp, X, Y)
    # ---- the page
    th = clay.screen(rows, cols)
    if d["field"]:
        from .geoart76 import _gone
        from .geoart98 import _paint
        F = d["field"][0]

        class Bare:
            pass
        Bare.W, Bare.H, Bare.m, Bare.kind, Bare.kinds = cols * d["px"], rows * d["px"], min(W, H), "glass", ["glass"] * 64
        im = _paint(("clay", d["wob"]), F, _ring(d["run"]), d["run"][0], [], Bare, 0.0 if t is None else _gone(t, anim.seconds()) / N, cols, rows)
        cl = list(dict.fromkeys(d["run"]))
        I = _set(np.asarray(im), cl).astype(int)
    else:
        cl, I = [d["bg"]], np.zeros((rows, cols), int)
    n0 = len(cl)
    cl = cl + [mix(c, "#1A0A3A", 0.55) for c in cl]
    I = np.where(P.D[1] > th * 0.98 + 0.01, I + n0, I)
    for k, ramp in enumerate(ramps):
        on = P.R == k + 1
        I[on] = (np.clip(np.floor(P.D[0] * (len(ramp) - 1) + th * 0.998), 0, len(ramp) - 1).astype(int) + len(cl))[on]
        cl += ramp
    return I, cl


def _look(d, i, own, x, y, t):
    """Where one of them looks: all after the same thing, or each about for itself."""
    q = random.Random(own)
    if t is None:
        a = q.uniform(0, TAU)
        return 0.30 * math.cos(a), 0.24 * math.sin(a)
    if _jumps(d["wob"]):
        who = d["wob"] if _together() else own
        p, n, f = _leaps(who, 1.0)
        z = [(0.36 * u, 0.30 * v) for u, v in (_spots(who, anim.per_loop(1.0))[j] for j in (p, n))]
        return z[0][0] + (z[1][0] - z[0][0]) * f, z[0][1] + (z[1][1] - z[0][1]) * f
    a = TAU * anim.per_loop(5.0) * t
    if not _together():
        a = a * (1 if own % 2 else -1) + own % 97 / 97 * TAU
        return 0.34 * math.cos(a), 0.28 * math.sin(a + own % 13 / 13)
    fx, fy = 0.5 + 0.42 * math.sin(a), 0.5 + 0.40 * math.sin(2 * a + 0.8)
    dx, dy = (fx - x) * 1.7, fy - y
    r = math.hypot(dx, dy) + 1e-6
    return 0.38 * dx / (r + 0.12), 0.34 * dy / (r + 0.12)


def _blink(own, t):
    if t is None:
        return 0.0
    n = anim.per_loop(3.1)
    u = (t * n + (own % 997) / 997) % 1.0 * anim.seconds() / n                # seconds since the last one began
    return max(0.0, 1 - abs(u - 0.12) / 0.12) ** 0.5


def clay_eyes(rng, W, H, pal=None):
    state = (rng.getstate(), W, H, repr(params.get()))
    if _KEPT.get("key") != state:
        d = _make(rng, W, H)
        s = 1 if d["wob"] % 2 else -1
        q = math.sqrt(0.5 ** 2 + 0.62 ** 2 + 0.75 ** 2)
        d["light"] = (-0.5 * s / q, -0.62 / q, -0.75 / q)
        _KEPT.update(key=state, d=d, after=rng.getstate())
    d = _KEPT["d"]
    rng.setstate(_KEPT["after"])
    I, cl = _show(d, W, H)
    doc = Doc(W, H, d["bg"])
    if anim.t() is not None or anim.QUICK.get():
        clay.show(doc, I, cl, d["px"])
    else:
        _pixels(doc, "Pixels", I + 1, d["px"], [None] + cl, W, H)
    what = {"one": "Big Clay Creature With Googly Eyes", "few": "Clay Creatures With Googly Eyes", "crowd": "Crowd Of Little Clay Creatures"}[d["lay"]]
    back = {"rings": "Rippling Rings", "whirl": "A Hypnotic Whirl", "rays": "Twisting Rays", "liquid": "Liquid Waves"}[d["field"][1]] if d["field"] else "A Plain Background"
    title = f"{what} Over {back}, {d['nm']} Colors, Dithered 3D Blobs, Funny Weird Characters In Retro Pixel Shading"
    inf = _out("clay_eyes", "Clay Creatures", title, ["Funny Clay Creatures", "Googly Eyed Blobs", "Weird Pixel Monsters"], "Soft lumps of clay with googly eyes, shaded with an ordered dither.",
               ["clay", "claymation", "blob", "creature", "googly eyes", "funny", "weird", "monster", "character", "dither", "pixel", "3d", "retro", "cute", d["nm"].lower()], d["C"][:3], d["bg"])
    inf["own_page"] = True
    return doc, inf


STYLES = {"clay_eyes": "Clay creatures with googly eyes"}
GENERATORS = {"clay_eyes": clay_eyes}
