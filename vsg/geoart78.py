"""Rainbows that seem to move (own designs), all with the edges of vsg/geoart76.py: nothing leaves its place.
  phantom_swirl  - whirlpools, spiral arms and pinwheels that seem to turn
  phantom_waves  - bands, hills and rays that seem to stream
  phantom_solids - balls, rings, vases and shells of bands that seem to spin
  phantom_icons  - aliens, mushrooms, eyes, skulls, butterflies... that seem to float
  phantom_tiles  - fields of small shapes that seem to burst out or fall in"""
import math

import numpy as np

from . import params
from .core import Shape, mix, polygon
from .geoart import AND, SUB, _out
from .geoart74 import _bend
from .geoart76 import LOOPS, Stage, _hoop, _star, asked
from .overprint import _clip, _polys, _union

TAU = math.tau
MORE = [("Neon Rainbow", "#6E6E78", ["#2A0AE0", "#0A8AFF", "#0AF0E0", "#3CFF5A", "#F0FF1E", "#FF9A0A", "#FF1E5A", "#C80AE0"]), ("Pastel Rainbow", "#A89CB4", ["#6A5AD0", "#6AA8F0", "#8AE8E0", "#C0F4B0", "#FFF4B0", "#FFC898", "#F88A9A", "#B870D0"]),
        ("Vapor", "#8C6CA0", ["#1E0A5A", "#5A2AE0", "#3CC8FF", "#C8FFFF", "#FFD8F4", "#FF6AD0", "#D01FA0", "#5A0A6A"]), ("Tropical", "#6A8A70", ["#0A2A5A", "#0A8A9A", "#3CE0A0", "#E8FF8A", "#FFD03A", "#FF6A4A", "#D01F6A", "#4A1470"])]


def _set(rng, W, H):
    """Colours (a rainbow more often than not) and the page."""
    R = [q for q in LOOPS if q[0] == "Rainbow"][:1]
    nm, bg, C = asked(rng.choice(R * 6 + MORE[:1] * 5 + MORE[1:] * 2 + [q for q in LOOPS if q[0] in ("Sunset", "Candy", "Fire And Ice")]))
    want = params.get().background
    bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.35), "dark": mix(bg, "#000000", 0.45)}.get(want, bg)
    return nm, C, Stage(W, H, bg, C, min(W, H))


def _spin(k):
    return lambda a, b: (-b * k / (math.hypot(a, b) + 1e-9), a * k / (math.hypot(a, b) + 1e-9))


def _grow(k):
    return lambda a, b: (a * k / (math.hypot(a, b) + 1e-9), b * k / (math.hypot(a, b) + 1e-9))


def _line(x, y):
    return lambda _a, _b: (x, y)


def _end(S, key, nm, C, what, tell, words):
    doc = S.end()
    title = f"Motion Illusion, {what} In {nm} Colors, Still Shapes That Seem To Move, Hypnotic Optical Illusion, Psychedelic Rainbow Op Art Background"
    inf = _out(key, f"{what} Illusion {nm}", title, [f"{what} Illusion", f"{nm} Motion Illusion", "Hypnotic Rainbow Art"], tell,
               ["optical illusion", "motion illusion", "rainbow", "op art", "hypnotic", "psychedelic", "trippy", "colorful", "loop", "visual trick", nm.lower()] + words, [C[1], C[4], C[6]], doc.background)
    inf["own_page"] = True
    return doc, inf


def _right(P):
    """The same outline, always the same way round."""
    return P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]


# ---------------------------------------------------------------- whirlpools
def phantom_swirl(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, C, S = _set(rng, W, H)
    m, hair = S.m, S.m * 0.0060
    lay = ch(["arms", "arms", "whirl", "whirl", "rings", "pins", "pins"])

    def arm(x, y, r0, r1, n, k, turn, way, full, beads):
        """The k-th of n arms, from r0 out to r1, turning by `turn` on the way; in one piece or in beads."""
        N = 60
        lo, hi = math.log(r0), math.log(r1)
        a0 = TAU * k / n
        half = TAU / n * full / 2
        at = lambda f, e: (math.exp(lo + (hi - lo) * f), a0 + way * turn * f + e)
        cuts = [(0.0, 1.0)] if beads <= 1 else [(q / beads, (q + 0.80) / beads) for q in range(beads)]
        for q, (f0, f1) in enumerate(cuts):
            M = max(5, math.ceil(N * (f1 - f0)))
            E = [half * (2 * i / 10 - 1) for i in range(1, 10)]                # its ends are round, as the circle is
            A = [at(f0 + (f1 - f0) * i / M, -half) for i in range(M + 1)] + [at(f1, e) for e in E] + [at(f0 + (f1 - f0) * i / M, half) for i in range(M, -1, -1)] + [at(f0, e) for e in E[::-1]]
            P = _right([(r * math.cos(a), r * math.sin(a)) for r, a in A])
            yield q, P
    if lay in ("arms", "whirl"):
        n, turn, way = ch([8, 10, 12]) if lay == "arms" else ch([10, 12, 16]), v(1.6, 3.6), ch([-1, 1])
        beads = 1 if lay == "arms" else ch([7, 9, 11])
        r1 = math.hypot(W, H) * 0.53
        rounds = ch([1, 2]) if n % 2 == 0 else 1
        for k in range(n):
            for q, P in arm(W / 2, H / 2, m * 0.035, r1, n, k, turn, way, ch([0.5]) if lay == "arms" else 0.72, beads):
                s = way if lay == "arms" or q % 2 == 0 else -way
                S.add([P], W / 2, H / 2, lambda a, b, q=q, k=k: rounds * k / n + q * 0.10, _spin(s), hair * 1.1)
        what = "Turning Spiral" if lay == "arms" else "Rainbow Whirlpool"
    elif lay == "rings":                                                      # rings of drops, every ring against the next
        n = ch([5, 6, 7])
        big = math.hypot(W, H) * 0.5
        q0 = (big / (m * 0.09)) ** (1 / n)
        kind = ch(["drop", "disc", "star"])
        for j in range(n):
            r = m * 0.09 * q0 ** (j + 0.5)
            cnt = ch([12, 14, 16]) if j else 12
            s = 1 if j % 2 == 0 else -1
            z = min(r * math.pi / cnt * 0.80, r * (1 - 1 / q0) * 0.52)
            for i in range(cnt):
                a = TAU * i / cnt
                x, y = r * math.cos(a), r * math.sin(a)
                if kind == "disc":
                    P = _hoop(z, 40)
                elif kind == "star":
                    P = _star(5, z * 1.12, 0.5, a)
                else:                                                         # a drop with its point behind it
                    b = a + s * math.pi / 2
                    P = [(z * (1.15 * math.cos(u)), z * 0.80 * math.sin(u) * abs(math.sin(u / 2)) ** 0.0 * (0.5 + 0.5 * math.cos(u)) ** 0.45) for u in (TAU * h / 40 for h in range(40))]
                    P = [(p * math.cos(b) - q * math.sin(b), p * math.sin(b) + q * math.cos(b)) for p, q in P]
                S.add([_right([(x + p, y + q) for p, q in P])], W / 2, H / 2, lambda a_, b_, i=i, j=j: i / cnt + j * 0.13, _spin(s), hair * (0.6 + 0.6 * j / n))
        what = "Counter Rotating Rings"
    else:                                                                     # a grid of small pinwheels
        n = ch([2, 3, 3, 4])
        nx, ny = max(1, round(W / m * n)), max(1, round(H / m * n))
        cw, chh = W / nx, H / ny
        r, arms, turn = min(cw, chh) * 0.47, ch([5, 6, 7, 8]), v(0.7, 1.7)
        for j in range(ny):
            for i in range(nx):
                s = 1 if (i + j) % 2 == 0 else -1
                for k in range(arms):
                    for q, P in arm(0, 0, r * 0.10, r, arms, k, turn, s, 0.56, 1):
                        S.add([P], (i + 0.5) * cw, (j + 0.5) * chh, lambda a, b, i=i, j=j, k=k: k / arms + 0.13 * (i + j), _spin(s), hair * 0.9)
        what = "Spinning Pinwheels"
    return _end(S, "phantom_swirl", nm, C, what, "Whirls that stand still and seem to turn.", ["spiral", "swirl", "vortex", "whirlpool", "spinning"])


# ---------------------------------------------------------------- streams
def phantom_waves(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, C, S = _set(rng, W, H)
    m, hair = S.m, S.m * 0.0062
    lay = ch(["waves", "waves", "waves", "zigzag", "hills", "hills", "rays", "ribbons", "ribbons"])
    X = np.linspace(-0.04 * W, 1.04 * W, 150)
    if lay in ("waves", "zigzag", "hills"):
        n = ch([7, 9, 12])
        p = H / n if H <= W else H / max(n, round(n * H / W * 0.8))
        amp, wl, ph = p * v(0.8, 2.2), m * v(0.55, 1.1), v(0, TAU)
        if lay == "zigzag":
            wl, amp = W / ch([3, 4, 5]) if W >= H else W / 3, p * v(0.9, 1.5)
            f = lambda x: amp * (2 * np.abs(((x / wl + 0.25) % 1.0) * 2 - 1) - 1)
            k = np.arange(-2, 14) * wl / 2 - wl * 0.25                        # its corners
            X = np.unique(np.concatenate([X, k[(k > X[0]) & (k < X[-1])]]))
        else:
            f = lambda x: amp * (np.sin(TAU * x / wl + ph) + 0.35 * np.sin(TAU * x / wl * 0.53 + ph * 2))
        rule = ch(["one", "pairs", "one", "halves"])
        swell = lay == "hills"
        cnt = math.ceil((H + 4 * amp) / p) + 1
        run = ch([0, 0, m * 2.2, -m * 2.2])                                   # one colour a band, or a rainbow along it
        for j in range(cnt):
            y = -2 * amp + j * p
            s = {"one": 1, "pairs": 1 if j // 2 % 2 else -1, "halves": 1 if j < cnt / 2 else -1}[rule]
            z = p * 0.29 * (1 + 0.65 * np.sin(TAU * X / wl * 0.75 + j * 1.9 + ph) * swell)          # hills: bands that grow thick and thin
            up, dn = [(a, y + b - c) for a, b, c in zip(X, f(X), z)], [(a, y + b + c) for a, b, c in zip(X, f(X), z)][::-1]
            G = _polys([_right([(float(a), float(b)) for a, b in up + dn])])
            S.lay(G, W / 2, H / 2, lambda a, b, j=j, s=s: -s * j * 0.115, _line(0.0, float(s)), hair, None, (1.0, 0.0, abs(run)) if run > 0 else (-1.0, 0.0, abs(run)) if run else None)
        what = {"waves": "Streaming Waves", "zigzag": "Running Zigzags", "hills": "Rolling Liquid Bands"}[lay]
    elif lay == "rays":                                                       # rays from one corner or the middle, they seem to sweep round
        x, y = ch([(W / 2, H * 1.04), (W / 2, H / 2), (0.0, H)])
        n, far = ch([14, 18, 24]), math.hypot(W, H) * 1.1
        bow = ch([0.0, 0.35, 0.6]) * ch([-1, 1])
        s = ch([-1, 1])
        for k in range(n):
            a0, a1 = TAU * k / n, TAU * (k + 0.54) / n
            r = [m * 0.05 + (far - m * 0.05) * i / 40 for i in range(41)]
            P = [(q * math.cos(a0 + bow * q / m), q * math.sin(a0 + bow * q / m)) for q in r] + [(q * math.cos(a1 + bow * q / m), q * math.sin(a1 + bow * q / m)) for q in r[::-1]]
            S.add([_right(P)], x, y, lambda a, b, k=k: k / n * 2, _spin(s), hair * 1.15)
        what = "Sweeping Rainbow Rays"
    else:                                                                     # a few broad ribbons one above another, each with its own bend
        n = ch([3, 4, 5]) if W >= H * 0.8 else ch([5, 6])
        p = H / n
        done = []
        for j in range(n):
            q0, wl, am = v(0, TAU), m * v(0.6, 1.0), p * v(0.10, 0.16)
            g = lambda x, e: (j + 0.5) * p + am * np.sin(TAU * x / wl + q0) + e * p * (0.30 + 0.06 * np.sin(TAU * x / wl * 0.6 + q0 * 3))
            P = [(float(a), float(b)) for a, b in zip(X, g(X, -1))] + [(float(a), float(b)) for a, b in zip(X[::-1], g(X[::-1], 1))]
            G = _polys([_right(P)])
            hole = []                                                         # with a row of holes that go along
            k, r = max(4, round(W / (p * 0.72))), p * 0.135
            for i in range(k):
                hx = (i + 0.5) * W / k
                hole.append([(hx + a, float(g(np.array([hx]), 0)[0]) + b) for a, b in _hoop(r, 50)])
            G = _clip(G, _polys(hole), SUB)
            if done:
                G = _clip(G, done, SUB)
            s = 1 if j % 2 == 0 else -1
            S.lay(G, W / 2, H / 2, lambda a, b, j=j: j * 0.2, _line(float(s), 0.0), hair * 1.1, None, (float(s), 0.0, m * 1.25))
        what = "Running Rainbow Ribbons"
    return _end(S, "phantom_waves", nm, C, what, "Bands that stand still and seem to stream.", ["waves", "stripes", "flow", "groovy", "liquid"])


# ---------------------------------------------------------------- bodies of bands
def _bands(Sf, n, nu, nv, full, twist, tilt, turn, v0=0.0, v1=1.0):
    """The visible part of n bands on a surface Sf(u, v) -> x, y, z (y up), seen from a height; from near to far:
    [(number, [outline...] of the band, whole outline, way it goes on the page)]."""
    ct, st, ca, sa = math.cos(tilt), math.sin(tilt), math.cos(turn), math.sin(turn)

    def eye(u, w):
        x, y, z = Sf(u + twist * w, w)
        y, z = y * ct - z * st, y * st + z * ct
        return np.stack([x * ca + y * sa, x * sa - y * ca, z], -1)            # z towards us
    out = []
    V = np.linspace(v0, v1, nv + 1)
    for k in range(n):
        res = []
        for f in (full, 1.0):
            us = np.linspace((k + 0.5 - f / 2) / n, (k + 0.5 + f / 2) / n, (nu if f < 1 else 6) + 1)
            U, W_ = np.meshgrid(us, V)
            P = eye(U, W_)
            h = 1e-4                                                          # how far each point is turned towards us: the surface ends just where that is nothing
            pu, pv = eye(U + h, W_) - eye(U - h, W_), eye(U, W_ + h) - eye(U, W_ - h)
            Z = pu[..., 0] * pv[..., 1] - pu[..., 1] * pv[..., 0]
            Z = Z / (np.abs(Z).max() + 1e-12)
            q = []
            for j in range(nv):
                for i in range(P.shape[1] - 1):
                    at = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
                    zs = [Z[c] for c in at]
                    if max(zs) <= 0:
                        continue
                    o = []
                    for c, d, a, b in zip(at, at[1:] + at[:1], zs, zs[1:] + zs[:1]):
                        if a > 0:
                            o.append((P[c][0], P[c][1]))
                        if (a > 0) != (b > 0):
                            t = a / (a - b)
                            o.append((P[c][0] + (P[d][0] - P[c][0]) * t, P[c][1] + (P[d][1] - P[c][1]) * t))
                    if len(o) > 2:
                        q.append((o, (P[at[0]][2] + P[at[2]][2]) / 2))
            res.append(q)
        if not res[0]:
            continue
        mid = eye(np.array([(k + 0.5) / n]), np.array([(v0 + v1) / 2]))[0]
        nxt = eye(np.array([(k + 0.6) / n]), np.array([(v0 + v1) / 2]))[0]
        z = sum(p[1] for p in res[0]) / len(res[0])
        out.append((z, k, [p[0] for p in res[0]], [p[0] for p in res[1]], (nxt[0] - mid[0], nxt[1] - mid[1])))
    out.sort(key=lambda p: -p[0])
    return out


def _tidy(G, d):
    """Without splinters, corners a little rounded."""
    import pyclipper as pc

    from .overprint import SC
    for k in (-d, 2 * d, -d):
        o = pc.PyclipperOffset(2.0, 0.02 * SC)
        o.AddPaths(G, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        G = o.Execute(k * SC)
        if not G:
            return []
    out = []
    for z in G:                                                               # points at even steps, the line drawn smooth through them
        A = np.array(z, float)
        ln = np.concatenate([[0], np.cumsum(np.hypot(*(np.roll(A, -1, 0) - A).T))])
        k = max(8, min(1200, round(ln[-1] / (d * 2.2 * SC))))
        B = np.vstack([A, A[:1]])
        t = np.arange(k) * ln[-1] / k
        A = np.stack([np.interp(t, ln, B[:, 0]), np.interp(t, ln, B[:, 1])], 1)
        for _ in range(2):
            A = (np.roll(A, 1, 0) + 2 * A + np.roll(A, -1, 0)) / 4
        out.append([(int(a), int(b)) for a, b in A])
    return out


def phantom_solids(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, C, S = _set(rng, W, H)
    m = S.m
    ball = lambda u, w: (np.cos(TAU * u) * np.sin(math.pi * w), np.cos(math.pi * w), -np.sin(TAU * u) * np.sin(math.pi * w))
    ring = lambda u, w: ((0.66 + 0.33 * np.cos(TAU * w)) * np.cos(TAU * u), 0.33 * np.sin(-TAU * w), -(0.66 + 0.33 * np.cos(TAU * w)) * np.sin(TAU * u))

    def turned(prof):
        """A body turned on a lathe: its half breadth, from the top down."""
        P = np.array(_bend(prof, 12))
        ln = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        ln /= ln[-1]
        return lambda u, w: (np.interp(w, ln, P[:, 0]) * np.cos(TAU * u), -np.interp(w, ln, P[:, 1]), -np.interp(w, ln, P[:, 0]) * np.sin(TAU * u))
    vase = turned([(0.30, -0.98, 1), (0.22, -0.72), (0.62, -0.10), (0.50, 0.55), (0.28, 0.98, 1)])
    top_ = turned([(0.02, -0.98, 1), (0.10, -0.62), (0.86, -0.14), (0.60, 0.30), (0.03, 0.98, 1)])
    column = turned([(0.40, -0.98, 1), (0.40, -0.3), (0.40, 0.3), (0.40, 0.98, 1)])
    glass = turned([(0.62, -0.98, 1), (0.50, -0.50), (0.12, 0.0), (0.50, 0.50), (0.62, 0.98, 1)])
    onion = turned([(0.02, -0.98, 1), (0.12, -0.70), (0.80, 0.10), (0.62, 0.62), (0.10, 0.90, 1)])
    BODY = {"ball": (ball, 0.0, "Spinning Balls"), "donut": (ring, 0.0, "Spinning Donuts"), "vase": (vase, 0.35, "Spinning Vases"), "top": (top_, 0.30, "Spinning Tops"), "column": (column, 0.5, "Twisted Columns"), "glass": (glass, 0.4, "Turning Hourglasses"), "onion": (onion, 0.35, "Spinning Drops")}
    lay = ch(["one", "pair", "grid", "grid", "mixed", "mixed"])
    names = list(BODY)
    kind = ch(["ball", "donut", "donut"] + names)
    if lay == "one":
        spots = [(W / 2, H / 2, m * 0.45)]
    elif lay == "pair":
        spots = [(W * f if W >= H else W / 2, H / 2 if W >= H else H * f, min(m * 0.43, max(W, H) * 0.225)) for f in (0.26, 0.74)]
    else:
        n = ch([2, 2, 3])
        nx, ny = max(1, round(W / m * n)), max(1, round(H / m * n))
        spots = [((i + 0.5) * W / nx, (j + 0.5) * H / ny, min(W / nx, H / ny) * 0.445) for j in range(ny) for i in range(nx)]
    rng.shuffle(names)
    n = ch([12, 14, 16, 18]) if lay in ("one", "pair") else ch([10, 12])
    seed = v(-0.22, 0.22)
    for q, (x, y, r) in enumerate(spots):
        kd = kind if lay != "mixed" else names[(q + q // max(1, len(names) - 2)) % len(names)]
        f, tw, _say = BODY[kd]
        s = 1 if (q + (q // max(1, round(W / m * 2)) if lay in ("grid", "mixed") else 0)) % 2 == 0 else -1
        tilt = v(0.75, 1.05) if kd == "donut" else v(0.30, 0.5) if kd == "ball" else 0.16
        tw = tw * s if kd != "ball" else ch([0.0, 0.25]) * s
        cnt = n + (n // 2 if kd == "donut" else 0)
        near = []
        L = _bands(f, cnt, *((20, 60) if len(spots) < 3 else (12, 40)), 0.60, tw, tilt, seed * (1 if q % 2 else -1) if kd in ("ball", "donut", "top") else 0.0)
        put = lambda L: _union(_polys([_right([(x + a * r, y + b * r) for a, b in p]) for p in L]))
        whole_ = _tidy(_union([z for b in L for z in put(b[3])]), r * 0.003)
        rounds = 2 if cnt >= 14 else 1
        for _z, k, some, whole, way in L:
            G = put(some)
            if near:
                G = _clip(G, near, SUB)
            G = _clip(_tidy(G, r * 0.004), whole_, AND)
            room = _clip(whole_, near, SUB) if near else whole_
            near = _union(near + put(whole)) if kd == "donut" else []
            g = math.hypot(*way) + 1e-9
            if G:
                S.lay(G, x, y, lambda a, b, k=k, q=q: rounds * k / cnt + q * 0.17, _line(s * way[0] / g, s * way[1] / g), m * (0.0062 if len(spots) < 3 else 0.0046), None, None, 0, room)
        if kd in ("vase", "column", "glass"):                                 # one looks into it from above
            b = {"vase": 0.30, "column": 0.40, "glass": 0.62}[kd]
            cy = y - 0.98 * math.cos(tilt) * r
            S.doc.layer("Openings")
            S.doc.add("Openings", Shape(polygon([(x + b * r * math.cos(TAU * i / 80), cy + b * r * math.sin(tilt) * math.sin(TAU * i / 80)) for i in range(80)]), fill=mix(S.doc.background, "#000000", 0.55)))
    what = BODY[kind][2] if lay != "mixed" else "Spinning 3D Shapes"
    if lay == "one":
        what = what.rstrip("s") if kind != "glass" else "Turning Hourglass"
        what = "Giant " + what
    return _end(S, "phantom_solids", nm, C, what, "Bodies of coloured bands that stand still and seem to spin.", ["3d", "sphere", "torus", "stripes", "spinning", "geometric"])


# ---------------------------------------------------------------- things
def _mirror(P):
    """A closed soft outline from its right half, from the top to the bottom."""
    L = P + [(-q[0], *q[1:]) for q in P[-2:0:-1]]
    return _right(_bend(L[-2:] + L + L[:3])[18:18 + 9 * len(L)])


def _icon(kind):
    """[(outline, holes...), shift of the colour, way: None = as the rest, 1 / -1 = outwards]..., dark parts, light parts."""
    D, L = [], []
    oval = lambda x, y, a, b, t=0.0, n=60: [(x + a * math.cos(u) * math.cos(t) - b * math.sin(u) * math.sin(t), y + a * math.cos(u) * math.sin(t) + b * math.sin(u) * math.cos(t)) for u in (TAU * i / n for i in range(n))]
    if kind == "alien":
        head = _mirror([(0, -0.98), (0.44, -0.86), (0.72, -0.42), (0.62, 0.10), (0.34, 0.62), (0.12, 0.90), (0, 0.95)])
        for s in (-1, 1):
            D.append([(s * a, b) for a, b in oval(0.31, 0.02, 0.30, 0.165, -0.62)])
            L.append(oval(0.385 if s > 0 else -0.33, -0.095 if s > 0 else -0.045, 0.045, 0.030, -0.6 * s))
        D.append(oval(0, 0.66, 0.10, 0.016))
        return [([head], 0.0, None)], D, L
    if kind == "mushroom":
        cap = _mirror([(0, -0.92), (0.52, -0.74), (0.90, -0.20), (0.92, 0.06), (0.70, 0.14), (0, 0.17)])
        stem = _mirror([(0, 0.24), (0.24, 0.24, 1), (0.20, 0.55), (0.34, 0.88), (0.18, 0.95), (0, 0.96)])
        return [([cap, oval(0, -0.52, 0.20, 0.17), oval(0.52, -0.22, 0.14, 0.13, 0.4), oval(-0.52, -0.22, 0.14, 0.13, -0.4), oval(0.03, -0.05, 0.10, 0.07)], 0.0, None), ([stem], 0.35, None)], D, L
    if kind == "eye":
        lid = [(0.98 * math.cos(u) * 1.0, 0.60 * math.sin(u) * (1 - 0.0) * abs(math.sin(u)) ** 0.35) for u in (TAU * i / 90 for i in range(90))]
        D.append(oval(0, 0, 0.17, 0.17))
        L.append(oval(0.075, -0.085, 0.055, 0.055))
        return [([lid, _hoop(0.50, 80)], 0.0, 2), ([_hoop(0.42, 80), _hoop(0.17, 60)], 0.4, 2)], D, L
    if kind == "skull":
        sk = _mirror([(0, -0.95), (0.52, -0.84), (0.80, -0.36), (0.70, 0.16), (0.46, 0.36), (0.44, 0.78), (0.30, 0.90), (0, 0.92)])
        hol = [oval(s * 0.33, -0.10, 0.21, 0.23, s * 0.2) for s in (-1, 1)] + [[(0, 0.18), (0.11, 0.40), (0.0, 0.36), (-0.11, 0.40)]] + [[(a - 0.022, 0.58), (a + 0.022, 0.58), (a + 0.022, 0.98), (a - 0.022, 0.98)] for a in (-0.22, 0.0, 0.22)]
        return [([sk] + hol, 0.0, None)], D, L
    if kind == "butterfly":
        up, low = _bend([(0.05, -0.12, 1), (0.30, -0.62), (0.78, -0.88), (0.97, -0.60), (0.80, -0.14), (0.42, 0.04), (0.05, 0.04, 1)]), _bend([(0.05, 0.10, 1), (0.40, 0.12), (0.72, 0.30), (0.70, 0.66), (0.44, 0.88), (0.20, 0.56), (0.05, 0.22, 1)])
        out = []
        for s in (-1, 1):
            f = lambda P, s=s: _right([(s * a, b) for a, b in P])
            out += [([f(up), f(oval(0.66, -0.52, 0.17, 0.15))], 0.0, s), ([f(low), f(oval(0.48, 0.50, 0.11, 0.12))], 0.3, s)]
        D.append(oval(0, 0.02, 0.045, 0.42))
        D.append(oval(0, -0.44, 0.065, 0.07))
        return out, D, L
    if kind == "ghost":
        g = _bend([(-0.62, 0.92, 1), (-0.66, 0.0), (-0.52, -0.66), (0, -0.95), (0.52, -0.66), (0.66, 0.0), (0.62, 0.92, 1), (0.42, 0.72), (0.21, 0.92, 1), (0.0, 0.72), (-0.21, 0.92, 1), (-0.42, 0.72), (-0.62, 0.92, 1)])[:-1]
        for s in (-1, 1):
            D.append(oval(s * 0.22, -0.32, 0.105, 0.16))
            L.append(oval(s * 0.22 + 0.03, -0.39, 0.035, 0.045))
        D.append(oval(0, 0.06, 0.09, 0.12))
        return [([_right(g)], 0.0, None)], D, L
    if kind == "ufo":
        dome = _mirror([(0, -0.62), (0.26, -0.54), (0.42, -0.26), (0.42, -0.16, 1), (0.2, -0.12), (0, -0.11)])
        dish = oval(0, 0.12, 0.98, 0.25)
        return [([dish] + [oval(a, 0.14 + 0.05 * (1 - (a / 0.7) ** 2), 0.075, 0.065) for a in (-0.66, -0.33, 0.0, 0.33, 0.66)], 0.0, None), ([dome], 0.3, None), ([[(-0.26, 0.44), (0.26, 0.44), (0.52, 0.94), (-0.52, 0.94)]], 0.55, None)], D, L
    if kind == "planet":
        a, big, small = -0.32, oval(0, 0, 1.0, 0.30, -0.32), oval(0, 0, 0.74, 0.185, -0.32)
        ball = _hoop(0.56, 90)
        half = lambda s: [(s_ * math.cos(a) - q * math.sin(a), s_ * math.sin(a) + q * math.cos(a)) for s_, q in ((-2, 0), (2, 0), (2, 2 * s), (-2, 2 * s))]
        return [("planet", ball, big, small, half), ], D, L
    f = _bend([(0.96, 0.0), (0.62, -0.36), (0.10, -0.46), (-0.34, -0.16), (-0.92, -0.52, 1), (-0.72, 0.0), (-0.92, 0.52, 1), (-0.34, 0.16), (0.10, 0.46), (0.62, 0.36), (0.96, 0.0)])[:-1]                  # a fish
    D.append(oval(0.58, -0.10, 0.07, 0.07))
    L.append(oval(0.60, -0.12, 0.024, 0.024))
    return [([_right(f), _right([(0.14, -0.22), (0.22, 0.0), (0.14, 0.22), (0.05, 0.0)])], 0.0, None)], D, L


SAYI = {"alien": "Alien Heads", "mushroom": "Mushrooms", "eye": "Eyes", "skull": "Skulls", "butterfly": "Butterflies", "ghost": "Ghosts", "ufo": "Flying Saucers", "planet": "Planets", "fish": "Fish"}
ONEI = {"alien": "Alien Head", "mushroom": "Mushroom", "eye": "Eye", "skull": "Skull", "butterfly": "Butterfly", "ghost": "Ghost", "ufo": "Flying Saucer", "planet": "Planet", "fish": "Fish"}


def phantom_icons(rng, W, H, pal=None):
    ch = rng.choice
    nm, C, S = _set(rng, W, H)
    m = S.m
    kinds = list(SAYI)
    kind = ch(kinds)
    lay = ch(["one", "pair", "grid", "grid", "grid", "mixed"])
    if lay == "one":
        spots, n = [(W / 2, H / 2, m * 0.43, 0, 0)], 1
    elif lay == "pair":
        spots, n = [(W * f if W >= H else W / 2, H / 2 if W >= H else H * f, min(m * 0.40, max(W, H) * 0.215), i, i) for i, f in enumerate((0.26, 0.74))], 1
    else:
        n = ch([2, 3, 3])
        nx, ny = max(1, round(W / m * n)), max(1, round(H / m * n))
        spots = [((i + 0.5) * W / nx, (j + 0.5) * H / ny, min(W / nx, H / ny) * 0.42, i, j) for j in range(ny) for i in range(nx)]
    rng.shuffle(kinds)
    rule = ch(["side", "side", "up", "swell"]) if kind not in ("fish",) else "side"
    rainbow = n < 2 or rng.random() < 0.8                                              # a rainbow down every one, or one colour each
    doc = S.doc
    doc.layer("Details")
    hair = m * (0.0066 if n == 1 else 0.0052)
    if lay == "one":                                                          # rings of its own outline, out to the edge of the page
        import pyclipper as pc

        from .overprint import SC
        x, y, r = W / 2, H / 2, m * 0.33
        spots = [(x, y, r, 0, 0)]
        parts, D, L = _icon(kind)
        R0 = [parts[0][1], parts[0][2]] if parts[0][0] == "planet" else [p[0][0] for p in parts]
        T = _union(_polys([_right([(x + a * r, y + b * r) for a, b in z]) for z in R0] + [_right([(x + a * r, y + b * r) for a, b in z]) for z in D]))
        gap = m * ch([0.040, 0.052, 0.066])
        rings, d = [], gap * 0.75
        while d < math.hypot(W, H) * 0.62:
            rings.append(d)
            d += gap
        way_ = ch([1, 1, -1])

        def wider(d):
            o = pc.PyclipperOffset(2.0, 0.02 * SC)
            o.AddPaths(T, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
            G = o.Execute(d * SC)
            return [z for z in G if pc.Orientation(z)] if d > gap else G
        for k, d in enumerate(rings):
            G = _clip(wider(d + gap * 0.56), wider(d), SUB)
            S.lay(G, x, y, lambda a, b, k=k: -way_ * k * 0.115, None, hair * 0.85, None, None, way_)
    for q, (x, y, r, i, j) in enumerate(spots):
        kd = kind if lay != "mixed" else kinds[(i + j * 2) % len(kinds)]
        s = 1 if (j if lay != "pair" else i) % 2 == 0 else -1
        rl = rule if lay != "mixed" else ch(["side", "up", "swell"])
        gx, gy = {"side": (s, 0.0), "up": (0.0, -s), "swell": (0.0, -1.0)}[rl]
        fl = -1 if kd == "fish" and gx < 0 else 1                             # fish look where they swim
        parts, D, L = _icon(kd)
        p0 = i * 0.14 + j * 0.23
        at = lambda P: [(x + a * r * fl, y + b * r) for a, b in P]
        flat = (gx, gy, r * 2.6) if rainbow and rl != "swell" else (0.0, 1.0, r * 2.6) if rainbow else None
        if parts[0][0] == "planet":
            _t, ball, big, small, half = parts[0]
            B = _polys([_right(at(ball))])
            G = _clip(_polys([_right(at(big))]), _polys([_right(at(small))]), SUB)
            front = _clip(G, _polys([_right(at(half(1)))]), AND)
            gap = _clip(_polys([_right(at([(a * 1.045, b * 1.10) for a, b in big]))]), _polys([_right(at(half(1)))]), AND)
            near = _clip(gap, _polys([_right(at([(a * 0.95, b * 0.86) for a, b in small]))]), SUB)
            S.lay(_clip(B, near, SUB), x, y, lambda a, b: p0, _line(gx, gy), hair, None, flat, 1 if rl == "swell" else 0)
            back = _clip(_clip(G, _polys([_right(at(half(-1)))]), AND), _polys([_right(at([(a * 1.07, b * 1.07) for a, b in ball]))]), SUB)
            S.lay(_union(front + back), x, y, lambda a, b: p0 + 0.35, _spin(s), hair, s)
            continue
        for rings, shift, way in parts:
            G = _polys([_right(at(rings[0]))])
            if len(rings) > 1:
                G = _clip(G, _polys([_right(at(z)) for z in rings[1:]]), SUB)
            if way == 2:                                                      # the eye: the lid opens, the iris turns
                iris = shift > 0
                S.lay(G, x, y, lambda a, b, shift=shift: p0 + shift, _spin(s), hair, s if iris else None, None, 0 if iris else 1)
            elif way:
                S.lay(G, x, y, lambda a, b, shift=shift: p0 + shift, _line(float(way), 0.0), hair, None, (float(way), 0.0, r * 2.2) if rainbow else None)
            else:
                S.lay(G, x, y, lambda a, b, shift=shift: p0 + shift, _line(float(gx), float(gy)), hair, None, flat, 1 if rl == "swell" else 0)
        for P in D:
            doc.add("Details", Shape(polygon(at(P)), fill="#0A0A12"))
        for P in L:
            doc.add("Details", Shape(polygon(at(P)), fill="#FFFFFF"))
    what = "Floating Pop Icons" if lay == "mixed" else f"Giant {ONEI[kind]}" if lay == "one" else f"{'Flapping' if kind == 'butterfly' else 'Hypnotic' if kind == 'eye' else 'Swimming' if kind == 'fish' else 'Floating'} {SAYI[kind]}"
    return _end(S, "phantom_icons", nm, C, what, "Figures that stand still and seem to float.", ["pop art", "sticker", "y2k", SAYI[kind].lower() if lay != "mixed" else "icons", "floating"])


# ---------------------------------------------------------------- fields of small shapes
def phantom_tiles(rng, W, H, pal=None):
    ch = rng.choice
    nm, C, S = _set(rng, W, H)
    m = S.m
    kind = ch(["discs", "scales", "triangles", "diamonds", "crosses", "hexagons", "chevrons"])
    way = ch(["out", "out", "in", "turn", "rows", "wave"])
    if kind == "chevrons":
        way = "rows"
    u = m / ch([7, 8, 10])
    bulge = way in ("out", "in", "turn") and rng.random() < 0.55              # larger in the middle, as on a ball
    dy = {"triangles": 0.866, "hexagons": 0.866, "scales": 0.5, "discs": 0.866, "diamonds": 0.5}.get(kind, 1.0)
    more = 1.12 if bulge else 1.0
    nx, ny = math.ceil(W / u * more) + 5, math.ceil(H / u / dy * more) + 6
    x0, y0 = W / 2, H / 2
    hair = m * 0.0044

    for j in range(ny):
        for i in range(nx):
            jj = j - ny // 2                                                  # the middle one stands in the middle
            if kind == "triangles":
                x, y = x0 + (i - nx // 2 - (0 if jj % 2 else 0.5)) * u, y0 + jj * u * 0.866
                P0 = [[(a * 0.83, b * 0.83) for a, b in ((0, -0.577), (0.5, 0.289), (-0.5, 0.289))], [(0.5 + a * 0.83, -0.289 + b * 0.83) for a, b in ((-0.5, -0.289), (0.5, -0.289), (0, 0.577))]]
            else:
                odd = 0.5 if kind in ("hexagons", "scales", "discs", "diamonds") and jj % 2 else 0.0
                x, y = x0 + (i - nx // 2 + odd) * u, y0 + jj * u * dy
                P0 = {"discs": [_hoop(0.42, 40)], "scales": [[(0.88 * a, 0.88 * b) for a, b in [(0.5 * math.cos(z), 0.5 * math.sin(z)) for z in (math.pi * k / 24 for k in range(25))] + [(-0.5 + 0.5 * math.cos(z), -0.5 + 0.5 * math.sin(z)) for z in (math.pi / 2 - math.pi / 2 * k / 12 for k in range(1, 13))] + [(0.5 + 0.5 * math.cos(z), -0.5 + 0.5 * math.sin(z)) for z in (math.pi - math.pi / 2 * k / 12 for k in range(1, 12))]]],
                      "diamonds": [[(0, -0.42), (0.42, 0), (0, 0.42), (-0.42, 0)]], "crosses": [[(-0.14, -0.42), (0.14, -0.42), (0.14, -0.14), (0.42, -0.14), (0.42, 0.14), (0.14, 0.14), (0.14, 0.42), (-0.14, 0.42), (-0.14, 0.14), (-0.42, 0.14), (-0.42, -0.14), (-0.14, -0.14)]],
                      "hexagons": [[(0.49 * math.cos(TAU * k / 6 + math.pi / 6), 0.49 * math.sin(TAU * k / 6 + math.pi / 6)) for k in range(6)]],
                      "chevrons": [[(-0.46, -0.42), (0.04, -0.42), (0.46, 0.0), (0.04, 0.42), (-0.46, 0.42), (-0.04, 0.0)]]}[kind]
            for P in P0:
                k = 1 if jj % 2 == 0 else -1
                if kind == "chevrons" and k < 0:
                    P = [(-a, b) for a, b in P]
                Q = [(x + a * u, y + b * u) for a, b in P]
                if kind not in ("discs", "scales") and bulge:                                 # long sides bend with the ball
                    Q = [(a[0] + (b[0] - a[0]) * t / 4, a[1] + (b[1] - a[1]) * t / 4) for a, b in zip(Q, Q[1:] + Q[:1]) for t in range(4)]
                if bulge:
                    R = m * 0.62
                    f = lambda a, b: 1 + 0.75 * math.exp(-((a - x0) ** 2 + (b - y0) ** 2) / (R * R))
                    Q = [(x0 + (a - x0) * f(a, b) * 0.95, y0 + (b - y0) * f(a, b) * 0.95) for a, b in Q]
                cx, cy = sum(a for a, _b in Q) / len(Q), sum(b for _a, b in Q) / len(Q)
                if not (-u < cx < W + u and -u < cy < H + u):
                    continue
                d, a = math.hypot(cx - x0, cy - y0), math.atan2(cy - y0, cx - x0)
                if way in ("out", "in"):
                    s = 1 if way == "out" else -1
                    go, ph = _line(s * math.cos(a), s * math.sin(a)), s * d / m * 1.5
                elif way == "turn":
                    s = 1 if int(d / (m * 0.26)) % 2 == 0 else -1
                    go, ph = _line(-s * math.sin(a), s * math.cos(a)), s * a / TAU * 2 + int(d / (m * 0.26)) * 0.2
                elif way == "rows":
                    go, ph = _line(float(k), 0.0), k * cx / m * 1.1 + jj * 0.09
                else:
                    p, q, e = cx / m * 3.6, cy / m * 3.6, 0.3                  # hills: from every height down into the hollows
                    fx, fy = math.cos(p + e * q), -math.sin(q - e * p)
                    g = math.hypot(fx, fy) + 1e-6
                    go, ph = _line(fx / g, fy / g), 0.42 * (math.sin(p + e * q) + math.cos(q - e * p))
                S.add([_right([(p - cx, q - cy) for p, q in Q])], cx, cy, lambda _a, _b, ph=ph: ph, go, hair)

    say = {"discs": "Dots", "scales": "Fish Scales", "triangles": "Triangles", "diamonds": "Diamonds", "crosses": "Crosses", "hexagons": "Hexagons", "chevrons": "Arrows"}[kind]
    what = {"out": f"Exploding {say}", "in": f"Imploding {say}", "turn": f"Swirling {say}", "rows": f"Marching {say}", "wave": f"Drifting {say}"}[way]
    return _end(S, "phantom_tiles", nm, C, what, "A field of small shapes that stand still and seem to move.", ["pattern", "geometric", "tiles", "mosaic", say.lower()])


STYLES = {"phantom_swirl": "Rainbow whirlpools and spirals (motion illusion)", "phantom_waves": "Rainbow waves that seem to stream (motion illusion)", "phantom_solids": "Rainbow 3D shapes that seem to spin (motion illusion)", "phantom_icons": "Aliens, mushrooms, eyes that seem to float (motion illusion)", "phantom_tiles": "Rainbow patterns that seem to explode (motion illusion)"}
GENERATORS = {"phantom_swirl": phantom_swirl, "phantom_waves": phantom_waves, "phantom_solids": phantom_solids, "phantom_icons": phantom_icons, "phantom_tiles": phantom_tiles}
