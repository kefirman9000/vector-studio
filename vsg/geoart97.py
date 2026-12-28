"""Glass balls in worlds that really move (own designs), in coloured dither; the still-standing ones are in vsg/geoart89.py.
Every place of the page sends a ray. Where it meets a ball of glass it is bent going in and bent again going out, and shows what it meets
then: so the picture in the glass turns, runs and swells with the world behind it.
  worlds: a wall that scrolls, a whirl that turns, a tunnel one flies through, a floor and ceiling that run towards us, a room of water
  balls:  glass, chrome, and marbles with a pattern of their own that roll"""
import math

import numpy as np
from PIL import Image

from . import anim, params
from .core import Doc, Shape, mix, polygon
from .geoart import _out
from .geoart62 import Grid
from .geoart67 import _turn
from .geoart76 import _gone, asked
from .geoart89 import SETS

TAU = math.tau
CAM = 2.2                                                                     # so far in front of the page we stand (heights of the page)
_WAYS = {}
STEP = 1 / 8                                                                  # every band is an eighth of the round further: after 8 bands all is as before
LV = [(0.0, 0.0), (0.16, 0.0), (0.30, 0.0), (0.45, 0.0), (0.66, 0.0), (0.84, 0.0), (1.0, 0.0), (1.0, 0.16), (1.0, 0.34)]      # darkness ... as it is ... lighter


# ---------------------------------------------------------------- worlds: (place, direction) of rays -> (u: where in its band, phase of the band, light)
class World:
    def __init__(o, rng, kind, look, go):
        v, ch = rng.uniform, rng.choice
        o.kind, o.look, o.go = kind, look, go                                 # go: bands the world has moved on
        o.s, o.n, o.a, o.p = ch([-1, 1]), ch([6, 7, 8]), ch([0.0, 0.5, -0.5, 0.9]), v(0, TAU)
        o.arms = ch([4, 8, 8])
        o.far = ch([1.1, 1.5])                                                # how far behind the page the wall is
        o.up, o.low = 0.62, 0.62                                              # ceiling and floor
        o.turn = 0.0

    def bands(o, x, y):
        """A flat pattern at (x, y)."""
        k = o.look
        if k == "check":
            c, s = math.cos(o.a + 0.4), math.sin(o.a + 0.4)
            a, b = (x * c + y * s) * o.n * 0.62 - o.go * o.s, (y * c - x * s) * o.n * 0.62
            i, j = np.floor(a), np.floor(b)
            u, w = a - i, b - j
            return np.minimum(np.minimum(u, 1 - u), np.minimum(w, 1 - w)) * 1.44, i * STEP + (j % 2) * 0.5
        if k == "dots":
            a, b = x * o.n * 0.72 - o.go * o.s, y * o.n * 0.72
            j = np.floor(b)
            a = a + (j % 2) * 0.5
            i = np.floor(a)
            d = np.hypot(a - i - 0.5, b - j - 0.5)
            return np.where(d < 0.40, 0.72 * (1 - d / 0.40) * 0.5, 0.9), i * STEP + j * 0.25
        if k == "zigzag":
            q = y * o.n + 0.55 * (2 * np.abs((x * o.n * 0.36) % 1.0 - 0.5) - 0.5) * 2 - o.go * o.s
        elif k == "waves":
            q = (y + 0.075 * np.sin(TAU * x * 1.2 + o.p) + 0.03 * np.sin(TAU * x * 2.3 - o.p)) * o.n - o.go * o.s
        elif k == "rings":
            q = np.hypot(x, y) * o.n - o.go * o.s
        elif k == "whirl":
            q = np.arctan2(y, x) / TAU * 8 + 2.6 * np.log(np.hypot(x, y) + 0.03) - o.go * o.s
        elif k == "rays":
            q = np.arctan2(y, x) / TAU * 16 - o.go * o.s
        else:
            q = (x * math.cos(o.a) + y * math.sin(o.a)) * o.n - o.go * o.s
        i = np.floor(q)
        return q - i, i * STEP

    def meet(o, O, D):
        """Where rays from O in the direction D end."""
        x, y, z = O
        a, b, c = D
        if o.kind == "wall":                                                  # one behind us too, for what the chrome shows
            t = np.where(c > 0, (o.far - z), (-CAM * 1.5 - z)) / np.where(np.abs(c) < 0.05, np.copysign(0.05, c + 1e-9), c)
            f = CAM / (CAM + o.far) * np.where(c > 0, 1.0, 0.30)              # (what is behind us is drawn larger: it is seen small)
            X, Y = (x + a * t) * f, (y + b * t) * f
            u, ph = o.bands(X, Y)
            return u, ph, np.clip(np.abs(c) * 2.4, 0, 1), (X, Y)              # what comes in from the side is dark: too fine to see
        if o.kind == "tunnel":
            q = np.maximum(a * a + b * b, 1e-7)
            h = x * a + y * b
            R = 1.02
            t = (-h + np.sqrt(np.maximum(h * h - q * (x * x + y * y - R * R), 0))) / q
            Z = z + c * t
            ang = np.arctan2(y + b * t, x + a * t) / TAU + 0.5
            fog = np.clip(1.12 - np.abs(Z) / 13.0, 0, 1) ** 1.6
            d = Z * 1.55 - o.go
            if o.look == "check":
                i, j = np.floor(d), np.floor(ang * 16 + 1e-6)
                u, w = d - i, ang * 16 - j
                return np.minimum(np.minimum(u, 1 - u), np.minimum(w, 1 - w)) * 1.44, i * STEP + (j % 2) * 0.5, fog, None
            if o.look == "zigzag":
                d = d + 0.8 * (2 * np.abs((ang * 10) % 1.0 - 0.5) - 0.5)
            elif o.look in ("whirl", "waves"):
                d = d + ang * 8 * o.s
            i = np.floor(d)
            return d - i, i * STEP, fog, None
        # floor and ceiling
        t = np.where(b > 0, (o.low - y), (-o.up - y)) / np.where(np.abs(b) < 1e-4, np.copysign(1e-4, b + 1e-9), b)
        X, Z = x + a * t, z + c * t
        fog = np.clip(1.12 - np.hypot(X, Z) / 14.0, 0, 1) ** 1.5
        f = 1.65
        if o.look in ("check", "dots", "rings", "whirl"):
            p, q = X * f, Z * f + o.go
            i, j = np.floor(p), np.floor(q)
            u, w = p - i, q - j
            if o.look == "dots":
                d = np.hypot(u - 0.5, w - 0.5)
                return np.where(d < 0.40, 0.36 * (1 - d / 0.40), 0.9), j * STEP + i * 0.25, fog, (X, Z, b > 0)
            return np.minimum(np.minimum(u, 1 - u), np.minimum(w, 1 - w)) * 1.44, j * STEP + (i % 2) * 0.5, fog, (X, Z, b > 0)
        q = Z * f + o.go
        if o.look == "zigzag":
            q = q + 1.1 * (2 * np.abs((X * 0.9) % 1.0 - 0.5) - 0.5)
        elif o.look == "waves":
            q = q + 0.45 * np.sin(X * 3.1)
        i = np.floor(q)
        return q - i, i * STEP, fog, (X, Z, b > 0)


def _unit(V):
    n = np.sqrt(V[0] ** 2 + V[1] ** 2 + V[2] ** 2) + 1e-9
    return V[0] / n, V[1] / n, V[2] / n


def _dot(A, B):
    return A[0] * B[0] + A[1] * B[1] + A[2] * B[2]


def _bend(D, N, eta):
    """The ray D through a surface with the normal N (against it)."""
    c = -_dot(D, N)
    k = np.maximum(1 - eta * eta * (1 - c * c), 0)
    f = eta * c - np.sqrt(k)
    return tuple(eta * d + f * n for d, n in zip(D, N))


def _way(rng, lay, w, h, floor, wide):
    """-> (radii, where(t) = [(x, y, z)]) for a time t of the round, 0..1. Nothing on its way runs into anything else."""
    v, ch, n_of = rng.uniform, rng.choice, anim.per_loop
    A, B = max(1.0, w), max(1.0, h)
    tall = h > w
    S = lambda q: math.sin(TAU * q)
    C = lambda q: math.cos(TAU * q)

    def clear(R, f, gap=1.06):
        """How much of their size they may keep."""
        P = np.array([f(q / 60) for q in range(60)])                          # time, ball, place
        k = 1.0
        for a in range(len(R)):
            for b in range(a):
                d = np.sqrt(((P[:, a] - P[:, b]) ** 2).sum(1)).min()
                k = min(k, d / (R[a] + R[b]) / gap)
        return k
    if lay == "one":
        k, R = n_of(6.5), [v(0.29, 0.34)]
        return R, lambda t: [(wide * S(k * t + 0.14), wide * 0.5 * S(2 * k * t + 0.1), wide * C(k * t + 0.14))]
    if lay == "orbit":                                                        # round a large one in the middle
        n, tip, far, k, k5, k4 = ch([5, 6, 7, 8]), v(0.22, 0.42) * ch([-1, 1]), v(0.50, 0.60), n_of(9), n_of(5), n_of(4)
        R = [v(0.19, 0.24)] + [min(0.115, 0.85 * far / n)] * n
        ax, ay = (1.25, 0.75) if not tall else (0.9, 1.5)
        return R, lambda t: [(0.0, 0.02 * S(k5 * t), 0.0)] + [(far * ax * C(i / n + k * t), far * S(i / n + k * t) * tip * ay + 0.02 * S(k4 * t + i / n), far * S(i / n + k * t)) for i in range(n)]
    if lay == "drift":                                                        # they come across, some near and some far, and come in again on the other side
        way, base, k5, L = ch([-1, 1]), n_of(9), n_of(5), []
        for _ in range(900):
            z = ch([-0.55, -0.15, 0.25, 0.65])
            q = v(0.070, 0.130) * (1.2 if z < -0.3 else 1.35 if z > 0.5 else 1)
            f = (CAM + z) / CAM
            span, side = (B if tall else A) * f + 0.42, v(-0.45, 0.45) * (A if tall else B) * f
            at = v(0, 1)
            if all(z != c or math.hypot(min(abs(at - a), 1 - abs(at - a)) * span, side - b) > (q + d) * 1.25 + 0.03 for a, b, c, d, _s in L):
                L.append((at, side, z, q, span))
            if len(L) >= 12 * (A * B) ** 0.7:
                break

        def drift(t):
            out = []
            for i, (at, side, z, _q, span) in enumerate(L):
                a = ((at + way * t * (base + (1 if z < 0 else 0))) % 1.0 - 0.5) * span
                b = side + 0.012 * S(k5 * t + i * 0.37)
                out.append((b, a, z) if tall else (a, b, z))
            return out
        return [q[3] for q in L], drift
    if lay in ("bounce", "roll"):                                             # on the floor
        hop = lay == "bounce"
        n = (5 if hop else 6) if A > 1.3 else (3 if hop else 4)
        R = [v(0.125, 0.180) for _ in range(n)]
        Z = [(-0.30, 0.45, 0.0, 0.75, -0.10, 0.35)[i % 6] for i in range(n)]
        X = [(i - (n - 1) / 2) * A * 0.92 / n * (CAM + Z[i]) / CAM for i in range(n)]
        high, k1, k7, k6 = [v(0.30, 0.55) for _ in range(n)], n_of(1.25), n_of(7), n_of(6)

        def go(t, R):
            out = []
            for i in range(n):
                if hop:
                    f = (k1 * t + i * 0.381 + 0.28) % 1.0
                    out.append((X[i], floor - R[i] - high[i] * 4 * f * (1 - f), Z[i]))
                else:
                    out.append((X[i] + 0.04 * S(k7 * t + i * 0.3), floor - R[i], Z[i] + 0.10 * S(k6 * t + i * 0.41)))
            return out
        k = min(1.0, clear(R, lambda t: go(t, R)))
        R = [q * k for q in R]
        return R, lambda t: go(t, R)
    k8, L = n_of(8), []                                                       # a swarm: each on a loop of its own, and never in the way of another

    def loop(q, t):
        a, b, c, d, u, _r = q
        z = 0.55 * S(t * a + c * 1.7)
        f = (CAM + z) / CAM
        return (A * 0.40 * S(t * a + c) * f, B * 0.37 * S(t * b + d) * f, z * u)
    for _ in range(500):
        q = (k8 + ch([0, 1]), k8 + ch([0, 1]), v(0, 1), v(0, 1), ch([-1, 1]), v(0.085, 0.165))
        if not L or clear([z[5] for z in L] + [q[5]], lambda t: [loop(z, t) for z in L + [q]], 1.05) >= 1:
            L.append(q)
        if len(L) >= 9:
            break
    return [q[5] for q in L], lambda t: [loop(q, t) for q in L]


LAY = {"one": "Crystal Ball", "orbit": "Orbiting Glass Balls", "drift": "Drifting Glass Orbs", "bounce": "Bouncing Glass Balls", "roll": "Rolling Marbles", "swarm": "Floating Glass Orbs"}
LOOK = {"check": "Checkerboard", "dots": "Polka Dot", "zigzag": "Zigzag", "waves": "Wavy", "rings": "Ring", "whirl": "Spiral", "rays": "Sunburst", "stripes": "Striped"}
WORLD = {"wall": "Scrolling {} Pattern", "tunnel": "Endless {} Tunnel", "floor": "Endless {} Floor"}


def orb_motion(rng, W, H, pal=None):
    ch = rng.choice
    nm, bg, C = asked(ch(SETS))
    want = params.get().background
    bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.45), "dark": mix(bg, "#000000", 0.5)}.get(want, bg)
    kind = ch(["wall", "wall", "wall", "tunnel", "tunnel", "floor", "floor", "floor"])
    look = ch({"wall": ["check", "check", "dots", "zigzag", "waves", "rings", "whirl", "whirl", "rays", "stripes"], "tunnel": ["check", "check", "whirl", "whirl", "zigzag", "stripes"], "floor": ["check", "check", "check", "check", "dots", "waves"]}[kind])
    lay = ch({"wall": ["one", "one", "orbit", "orbit", "drift", "drift", "swarm"], "tunnel": ["one", "orbit", "orbit", "swarm", "swarm"], "floor": ["one", "bounce", "bounce", "roll", "roll", "orbit"]}[kind])
    stuff = ch(["glass", "glass", "glass", "mixed", "mixed", "chrome"]) if lay != "roll" else ch(["glass", "marble", "marble", "mixed"])
    g = Grid(W, H, bg, 380, 235000)
    m = g.m
    yy, xx = np.mgrid[0:g.rows, 0:g.cols] + 0.5
    X, Y = (xx - g.cols / 2) / m, (yy - g.rows / 2) / m
    w, h = g.cols / m, g.rows / m
    bold = {"tunnel": 2.9, "floor": 3.4, "wall": 5.2}[kind]
    go = 8 * _turn(bold)                                                      # so many bands: always whole rounds, so the end meets the beginning
    world = World(rng, kind, look, go)
    now = 0.0 if anim.t() is None else _gone(anim.t(), anim.seconds()) / 480
    fine = 8                                                                  # the round in small steps, so that only light and shadow are dithered
    ring = [mix(C[i // fine % len(C)], C[(i // fine + 1) % len(C)], i % fine / fine) for i in range(len(C) * fine + 1)]
    plain = [mix(bg, "#000000", 0.10), bg]
    deep = mix(C[0], "#04030C", 0.72)
    seat = world.low if kind == "floor" else 0.0
    key = (rng.getstate(), lay, w, h, kind, anim.seconds())
    if key not in _WAYS:                                                      # the pictures of a video share it
        got = _way(rng, lay, w, h, seat, 0.10 if kind != "tunnel" else 0.20)
        _WAYS.clear()
        _WAYS[key] = got, rng.getstate()
    (R, where), after = _WAYS[key]
    rng.setstate(after)
    B = [(*q, z) for q, z in zip(where(anim.t() or 0.0), R)]
    lift = 0.24 if kind == "floor" else 0.0                                   # we look down on the floor
    if lift and lay in ("one", "orbit"):
        B = [(x, y + 0.20, z, q) for x, y, z, q in B]
    D0 = _unit((X, Y + lift, np.full_like(X, CAM)))
    O0 = (np.zeros_like(X), np.zeros_like(X), np.full_like(X, -CAM))
    # which ball is met first
    near, who = np.full(X.shape, 1e9), np.full(X.shape, -1)
    for i, (x, y, z, r) in enumerate(B):
        L = (x, y, z + CAM)
        b = D0[0] * L[0] + D0[1] * L[1] + D0[2] * L[2]
        q = b * b - (L[0] ** 2 + L[1] ** 2 + L[2] ** 2 - r * r)
        t = b - np.sqrt(np.maximum(q, 0))
        on = (q > 0) & (t > 0.2) & (t < near)
        near[on], who[on] = t[on], i
    u, ph, light = np.empty_like(X), np.empty_like(X), np.empty_like(X)
    edge = np.zeros(X.shape, bool)
    shine = np.zeros(X.shape, int)
    solid = np.zeros(X.shape, bool)
    kinds = [stuff if stuff != "mixed" else ch(["glass", "glass", "chrome", "marble"]) for _ in B]
    if kind == "wall" and look == "dots":                                     # (small dots in chrome are only noise)
        kinds = ["glass" if q == "chrome" else q for q in kinds]
    looks = [ch(["whirl", "stripes", "check", "waves"]) for _ in B]

    def shade(at, side=None):
        """The shadows of the balls on wall and floor, and the light they gather there."""
        dark = np.zeros_like(at[0])
        for x, y, z, r in B:
            if kind == "wall":
                f = CAM / (CAM + z)
                a, b, q = (at[0] - x * f - 0.12 * r) / r / f, (at[1] - y * f - 0.26 * r) / r / f, 1.0
            else:
                q = np.clip(1 - max(0.0, seat - r - y) / 0.95, 0.18, 1)
                a, b = (at[0] - x) / r, (at[1] - z) / r
            d = np.hypot(a, b)
            s = np.clip((1.28 - d) / 0.62, 0, 1) * q
            dark = np.maximum(dark, s) - 0.45 * q * np.clip(1 - d / 0.42, 0, 1)
        return dark if side is None else np.where(side, dark, 0.0)
    M = who < 0
    uu, pp, li, at = world.meet(tuple(q[M] for q in O0), tuple(q[M] for q in D0))
    dk = shade(at) if kind == "wall" else shade(at[:2], at[2]) if kind == "floor" else 0.0
    u[M], ph[M], light[M] = uu, pp, li * (0.76 - 0.46 * dk)
    for i, (x, y, z, r) in enumerate(B):
        M = who == i
        if not M.any():
            continue
        D = tuple(q[M] for q in D0)
        t = near[M]
        P = tuple(o[M] + d * t for o, d in zip(O0, D))
        N = ((P[0] - x) / r, (P[1] - y) / r, (P[2] - z) / r)
        face = np.clip(-_dot(D, N), 0, 1)
        rim = np.sqrt(np.clip(1 - face * face, 0, 1))
        if kinds[i] == "marble":                                              # its own pattern, wound round it, and it rolls
            a = -TAU * ((go / 1.65) / (TAU * r) if kind == "floor" else _turn(5 + i % 3) * (1 if i % 2 else -1))
            if kind == "floor":                                               # whole turns, as near as can be to rolling without slipping
                k = max(1, round(8 * anim.per_loop(bold) / 1.65 / (TAU * r)))
                a = -TAU * k * (anim.t() or 0.0)
            a += i
            ca, sa = math.cos(a), math.sin(a)
            n1, n2 = N[1] * ca - N[2] * sa, N[1] * sa + N[2] * ca
            c, s = math.cos(i * 1.3 + 0.5), math.sin(i * 1.3 + 0.5)
            n0, n1 = N[0] * c - n1 * s, N[0] * s + n1 * c
            lon, lat = np.arctan2(n2, n0) / TAU, np.arcsin(np.clip(n1, -1, 1)) / math.pi
            if looks[i] == "check":
                p, q = lon * 8, lat * 6
                e, f = np.floor(p), np.floor(q)
                uu, pp = np.minimum(np.minimum(p - e, 1 - p + e), np.minimum(q - f, 1 - q + f)) * 1.44, e * 2 * STEP + (f % 2) * 0.5
            else:
                q = lat * 8 + {"whirl": lon * 4, "waves": 0.5 * np.sin(TAU * 3 * lon), "stripes": 0.0}[looks[i]]
                e = np.floor(q)
                uu, pp = q - e, e * 2 * STEP
            li = 0.82 - 0.55 * rim ** 3 + 0.18 * np.clip(-(N[0] * 0.5 + N[1] * 0.8), 0, 1)
        elif kinds[i] == "chrome":
            q = -2 * _dot(D, N)
            uu, pp, li, at = world.meet(P, _unit(tuple(d + q * n for d, n in zip(D, N))))
            li = li * (0.88 - 0.50 * rim ** 7) + 0.10 * np.clip(-(N[0] * 0.5 + N[1] * 0.8), 0, 1)
        else:
            E = _unit(_bend(D, N, 1 / 1.45))
            t2 = -2 * _dot(E, N)
            N2 = tuple(-(n + e * t2) for n, e in zip(N, E))
            Q = tuple(p + e * t2 * r for p, e in zip(P, E))
            F = _unit(_bend(E, N2, 1.45))
            uu, pp, li, at = world.meet(Q, F)
            dk = shade(at) * 0.8 if kind == "wall" else shade(at[:2], at[2]) * 0.8 if kind == "floor" else 0.0
            li = li * (0.80 - 0.46 * np.clip((rim - 0.70) / 0.30, 0, 1) ** 1.6 - 0.4 * dk) + 0.30 * np.clip((N[0] * 0.45 + N[1] * 0.75) * rim - 0.36, 0, 1) * 2 + 0.05
        solid[M] = kinds[i] == "marble"
        u[M], ph[M], light[M] = uu, pp, li
        px = CAM / (CAM + z) * r * m                                          # its radius in cells
        an = np.arctan2(N[1], N[0])
        edge[M] = rim > 1 - 0.9 / px if px > 6 else False
        sh = np.zeros(len(uu), int)
        sh[(rim > 0.68) & (rim < 0.85) & ((an > -2.62) & (an < -2.02) | (an > -1.94) & (an < -1.72))] = 1
        if kinds[i] != "marble":
            sh[np.hypot(N[0] - 0.50, N[1] - 0.56) < 0.075] = 2
        shine[M] = sh
    ph = np.where(u < 0.12, ph + 0.25, np.where((u > 0.60) & (u < 0.72), ph - 0.25, ph))
    ph = (ph - now) % 1.0
    th = (np.indices(X.shape).sum(0) % 2) * 0.5 + 0.25                        # the steps of light are dithered into one another
    lv = np.clip(np.floor(np.clip(light, 0, 1) * (len(LV) - 1) + th), 0, len(LV) - 1).astype(int)
    for n in np.unique(lv):
        on = lv == n
        f = lambda c: mix(mix(deep, c, LV[n][0]), "#FFFFFF", LV[n][1])
        g.put(on & (u < 0.72), 0, 0, [f(c) for c in ring], ph)
        g.put(on & (u >= 0.72) & ~solid, 0, 0, [f(c) for c in plain])
        g.put(on & (u >= 0.72) & solid, 0, 0, [f(C[0])] * 2)
    g.put(edge, 0, 0, [mix(C[0], C[1], 0.30)] * 2)
    jj, ii = np.indices(shine.shape)
    g.put((shine == 1) & ((ii + jj) % 2 == 0), 0, 0, ["#FFFFFF"] * 2)         # every other pixel: the glass shows through its sheen
    g.put(shine == 2, 0, 0, [mix(C[4], "#FFFFFF", 0.65)] * 2)
    doc = Doc(W, H, g.bg)
    if anim.t() is not None or anim.QUICK.get():                              # for a video or a first look the cells are painted
        idx, cols = g.numbers()
        rgb = np.array([[int((c or g.bg)[i:i + 2], 16) for i in (1, 3, 5)] for c in cols], np.uint8)[idx]

        def paint(pw, ph_):
            a = np.minimum(((np.arange(pw) + 0.5) * W / pw / g.px).astype(int), g.cols - 1)
            b = np.minimum(((np.arange(ph_) + 0.5) * H / ph_ / g.px).astype(int), g.rows - 1)
            return Image.fromarray(rgb[b][:, a])
        z = min(W, H) * 1e-5 * (1 + (anim.t() or 0.0))
        doc.layer("Pixels")
        doc.add("Pixels", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=g.bg))
        doc.paint = paint
    else:
        g.finish(doc)
    how = LAY[lay]
    if "marble" in kinds and lay != "roll":
        how = how.replace("Glass Balls", "Marbles").replace("Glass Orbs", "Marbles").replace("Crystal Ball", "Giant Marble")
    if stuff == "chrome":
        how = how.replace("Glass", "Chrome").replace("Crystal", "Chrome")
    what = WORLD[kind].format(LOOK[look])
    title = f"{how} Over {what}, {nm} Colors, Real Glass Refraction, Dithered 3D Psychedelic Optical Art Background"
    inf = _out("orb_motion", f"{how} {nm}", title, [f"{how}, {what}", f"{nm} Glass Orbs", "Refracted Optical Art"], "Balls of glass before a world that moves, and bends in them.",
               ["glass", "orb", "sphere", "crystal ball", "refraction", "marble", "reflection", "op art", "optical illusion", "dither", "psychedelic", "trippy", "3d", "hypnotic", kind, LOOK[look].lower()] + nm.lower().split(), [C[1], C[4], C[6]], bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"orb_motion": "Glass balls and marbles in worlds that move"}
GENERATORS = {"orb_motion": orb_motion}
