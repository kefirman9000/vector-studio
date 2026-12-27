"""Valentine illusions, third part (own designs): nothing in them moves but the colours (the edges of vsg/geoart76.py).
  love_trance - roses that seem to turn, love letters that drift by, hearts round an endless loop, kisses and hugs (XOXO),
                heartbeat lines"""
import math

from .geoart import SUB
from .geoart78 import _grow, _line, _right, _spin
from .geoart86 import _heart, _put_in, _start, _day, HEART
from .overprint import _clip, _polys

TAU = math.tau


def _petal(x, y, a, far, r, k):
    """A petal: broad and round outside, with a soft dent in its edge, pointing out in direction a."""
    out = []
    for i in range(48):
        t = TAU * i / 48
        q = r * (1 + 0.10 * math.cos(2 * t) - 0.085 * math.exp(-((t - math.pi) / 0.34) ** 2))
        p, z = -math.cos(t) * q * 0.86, math.sin(t) * q * 1.10
        b = a + 0.16 * k
        out.append((x + far * math.cos(a) + p * math.cos(b) - z * math.sin(b), y + far * math.sin(a) + p * math.sin(b) + z * math.cos(b)))
    return _polys([_right(out)])


def _rose(S, x, y, R, k, ph, hair, off=0.0):
    """A rose from above, petal over petal; the rings of petals seem to turn round the middle, one this way and the next that way."""
    L = []
    for j, (n, far, r) in enumerate(((6, 0.60, 0.40), (5, 0.42, 0.34), (4, 0.26, 0.27), (3, 0.13, 0.19))):
        for i in range(n):
            a = TAU * (i + 0.5 * (j % 2)) / n + off + j * 0.35
            L.append((_petal(x, y, a, R * far, R * r, k), _spin(k if j % 2 else -k), ph + j * 0.15 + i / n * (2 if j < 2 else 1), hair * (1.0 - 0.10 * j), (math.cos(a), math.sin(a), R * (3.4 - 0.5 * j))))
    L.append((_polys([_right([(x + R * 0.10 * math.cos(TAU * i / 40), y + R * 0.10 * math.sin(TAU * i / 40)) for i in range(40)])]), _grow(1), ph + 0.6, hair * 0.6, (1.0, 0.0, R)))
    free, left = [], S.wide
    for G, *_q in L[::-1]:                                                    # what lies under others shows no edge there
        free.append(left)
        left = _clip(left, G, SUB)
    for (G, go, p, w, flat), f in zip(L, free[::-1]):
        S.lay(G, x, y, lambda _a, _b, p=p: p, go, w, None, flat, 0, f)


def love_trance(rng, W, H, pal=None):
    ch = rng.choice
    nm, C, S = _start(rng, W, H)
    m, hair = S.m, S.m * 0.0058
    cx, cy = W / 2, H / 2
    lay = ch(["roses", "roses", "letters", "letters", "loop", "loop", "xoxo", "xoxo", "beat", "beat"])
    if lay == "roses":
        n = ch([1.55, 2.3, 3.1])
        nx, ny = max(1, round(W / m * n)), max(1, round(H / m * n))
        cw, chh = W / nx, H / ny
        R = min(cw, chh) * 0.52
        for j in range(ny):
            for i in range(nx):
                x, y = (i + 0.5) * cw, (j + 0.5) * chh
                _rose(S, x, y, R, 1 if (i + j) % 2 == 0 else -1, (i * 0.19 + j * 0.27) % 1, hair * (0.7 + 0.5 * R / m * 2), (i + 2 * j) * 0.7)
        for j in range(-1, ny):                                               # small hearts where four of them leave room
            for i in range(-1, nx):
                _heart(S, (i + 1) * cw, (j + 1) * chh, math.hypot(cw, chh) / 2 - R * 1.02 - m * 0.016, _grow(1), 0.4 + i * 0.13, hair * 0.75, 0.0, 1, False)
        what = "Turning Roses And Hearts"
    elif lay == "letters":                                                    # rows of love letters that pass each other
        n = ch([3, 4])
        rows = max(2, round(H / m * n))
        h = H / rows
        a, b = h * 0.56, h * 0.36                                             # half the width and height
        cols = max(2, round(W / (a * 2.45)))
        dx = W / cols
        for j in range(rows):
            s = 1 if j % 2 == 0 else -1
            y = (j + 0.5) * h
            for i in range(-1, cols + 1):
                x = (i + 0.5 + 0.5 * (j % 2)) * dx
                ph = i * 0.15 + j * 0.22
                go = _line(float(s), 0.0)
                e = h * 0.018
                box = _polys([_right([(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)])])
                flap = _polys([_right([(x - a + 2.2 * e, y - b), (x + a - 2.2 * e, y - b), (x, y + b * 0.30)])])
                wide = _polys([_right([(x - a - e, y - b - 9 * e), (x + a + e, y - b - 9 * e), (x + a + e, y - b), (x, y + b * 0.30 + 2.0 * e), (x - a - e, y - b)])])
                seal = _put_in(S, HEART, x, y + b * 0.22, h * 0.125)
                room = _put_in(S, HEART, x, y + b * 0.22, h * 0.155)
                S.lay(_clip(_clip(box, wide, SUB), room, SUB), x, y, lambda _a, _b, ph=ph: ph, go, hair * 0.95)
                S.lay(_clip(flap, room, SUB), x, y, lambda _a, _b, ph=ph: ph + 0.30, go, hair * 0.8)
                S.lay(seal, x, y, lambda _a, _b, ph=ph: ph + 0.62, _grow(1), hair * 0.7, None, None, 1)
        what = "Drifting Love Letters"
    elif lay == "loop":                                                       # hearts one behind another on the sign for endless, large in front
        k = 1
        A, B = W * 0.40, H * 0.30
        tall = H > W * 1.15
        if tall:
            A, B = H * 0.40, W * 0.30
        P = []
        N = 4000
        way = [(A * math.sin(TAU * i / N), B * math.sin(2 * TAU * i / N)) for i in range(N + 1)]
        D = [0.0]
        for p, q in zip(way, way[1:]):
            D.append(D[-1] + math.dist(p, q))
        r = m * ch([0.062, 0.074])
        n = max(12, int(D[-1] / (r * 2.25)) // 2 * 2)
        at = 0
        for i in range(n):
            want = D[-1] * (i + 0.5) / n
            while D[at + 1] < want:
                at += 1
            p, q = way[at], way[at + 1]
            P.append((p[0], p[1], math.atan2(q[1] - p[1], q[0] - p[0]), i))
        for shift in range(k):
            f = 1.0 if shift == 0 else 1.24
            used = []
            for x, y, an, i in P:
                x, y = x * f, y * f
                if any(math.hypot(x - a, y - b) < r * 1.95 for a, b in used):      # where the way crosses itself only one of them stays
                    continue
                used.append((x, y))
                if tall:
                    x, y, g = y, x, math.pi / 2 - an
                else:
                    g = an
                _heart(S, cx + x, cy + y, r * 0.98, _line(math.cos(g), math.sin(g)), i / n * 5 + shift * 0.4, hair, 0.0)
        for x, y, z in ((A * 0.62, 0.0, 0.30), (-A * 0.62, 0.0, 0.30)):       # one large heart in each eye of it
            if tall:
                x, y = y, x
            for q in range(3):
                R0, R1 = B * (0.62 - 0.17 * q), B * (0.62 - 0.17 * (q + 1) + 0.045)
                G = _put_in(S, HEART, cx + x, cy + y, R0)
                G = _clip(G, _put_in(S, HEART, cx + x, cy + y, R1), SUB) if q < 2 else G
                S.lay(G, cx + x, cy + y, lambda _a, _b, q=q: -q * 0.21, _grow(1), hair * 0.9, None, None, 1)
        step = r * 1.75                                                       # small hearts fill the rest of the page, right past its edge
        taken = [((y, x) if tall else (x, y)) for x, y in used]
        for j in range(-int(H / step / 1.7) - 1, int(H / step / 1.7) + 2):
            for i in range(-int(W / step / 2) - 1, int(W / step / 2) + 2):
                x, y = (i + 0.5 * (j % 2)) * step, j * step * 0.86
                if any(math.hypot(x - a, y - b) < r * 1.75 for a, b in taken) or min(math.hypot(x - z, y - q) for z, q in (((0, A * 0.62), (0, -A * 0.62)) if tall else ((A * 0.62, 0), (-A * 0.62, 0)))) < B * 0.62 + r * 0.95:
                    continue
                _heart(S, cx + x, cy + y, r * 0.40, _grow(1), math.hypot(x, y) / m * 1.6, hair * 0.6, 0.0, 1, False)
        what = "Endless Loop Of Hearts"
    elif lay == "xoxo":                                                       # kisses that turn, hugs that swell
        n = ch([3, 4, 4])
        nx, ny = max(2, round(W / m * n)), max(2, round(H / m * n))
        cw, chh = W / nx, H / ny
        r = min(cw, chh) * 0.38
        t = 0.30
        X_ = [(t, 0), (1, 1 - t), (1 - t, 1), (0, t), (t - 1, 1), (-1, 1 - t), (-t, 0), (-1, t - 1), (t - 1, -1), (0, -t), (1 - t, -1), (1, t - 1)]
        for j in range(ny):
            for i in range(nx):
                x, y = (i + 0.5) * cw, (j + 0.5) * chh
                ph = i * 0.14 + j * 0.19
                if (i + j) % 2 == 0:
                    S.lay(_polys([_right([(x + a * r * 0.88, y + b * r * 0.88) for a, b in X_])]), x, y, lambda _a, _b, ph=ph: ph, _spin(1 if j % 2 else -1), hair, None, (0.0, 1.0, r * 2.6))
                else:
                    c = lambda z: _polys([_right([(x + z * math.cos(TAU * q / 90), y + z * math.sin(TAU * q / 90)) for q in range(90)])])
                    S.lay(_clip(c(r), c(r * 0.62), SUB), x, y, lambda _a, _b, ph=ph: ph, _grow(1), hair, None, None, 1)
                    _heart(S, x, y + r * 0.03, r * 0.36, _grow(1), ph + 0.35, hair * 0.7, 0.0, 1, False)
        what = "Hugs And Kisses"
    else:                                                       # lines of a heart monitor, the beat seems to run along them
        n = ch([4, 5, 6])
        rows = max(3, round(H / m * n))
        h = H / rows
        one = h * ch([2.9, 3.3])                                              # so long is one beat
        cols = max(1, round(W / one))
        one = W / cols
        th = h * 0.105
        shape = [(0.0, 0.0), (0.20, 0.0), (0.26, -0.13), (0.32, 0.0), (0.40, 0.0), (0.45, 0.13), (0.52, -0.40), (0.60, 0.30), (0.66, 0.0), (1.0, 0.0)]
        for j in range(rows):
            s = 1 if j % 2 == 0 else -1
            y = (j + 0.54) * h
            pts = [((i + a) * one * 1.0, y + b * h * 1.05) for i in range(-1, cols + 1) for a, b in shape[:-1]]
            pts = [(q if s > 0 else W - q, z) for q, z in pts]
            for i, (p, q) in enumerate(zip(pts, pts[1:])):                    # piece by piece, each mitred to the next
                before, after = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 2)]

                def side(a, b, c):
                    d0, d1 = math.atan2(b[1] - a[1], b[0] - a[0]) if a != b else None, math.atan2(c[1] - b[1], c[0] - b[0]) if b != c else None
                    d0 = d1 if d0 is None else d0
                    d1 = d0 if d1 is None else d1
                    half = (((d1 - d0) + math.pi) % TAU - math.pi) / 2
                    g = d0 + half + math.pi / 2
                    z = th / 2 / max(0.42, math.cos(half))
                    return z * math.cos(g), z * math.sin(g)
                u, w = side(before, p, q), side(p, q, after)
                d = math.dist(p, q) or 1.0
                go = _line((q[0] - p[0]) / d, (q[1] - p[1]) / d)
                cuts = max(1, round(d / (h * 0.42)))
                for c in range(cuts):
                    f0, f1 = c / cuts, (c + 1) / cuts
                    mixp = lambda f, sg: (p[0] + (q[0] - p[0]) * f + sg * (u[0] + (w[0] - u[0]) * f), p[1] + (q[1] - p[1]) * f + sg * (u[1] + (w[1] - u[1]) * f))
                    if abs(mixp(0.5, 0)[0] - cx) > W / 2 + one * 0.4:
                        continue
                    along = abs((p[0] + q[0]) / 2 - (0 if s > 0 else W)) / one + (f0 + f1) / 2 * abs(q[0] - p[0]) / one
                    S.lay(_polys([_right([mixp(f0, 1), mixp(f1, 1), mixp(f1, -1), mixp(f0, -1)])]), 0, 0, lambda _a, _b, along=along: along * 1.0 + j * 0.17, go, 0.01)
            for i in range(-1, cols + 1):                                     # a heart on every rest
                x = (i + 0.83) * one
                _heart(S, x if s > 0 else W - x, y - h * 0.25, h * 0.15, _line(float(s), 0.0), i * 0.3 + j * 0.17, hair * 0.75)
        what = "Running Heartbeat Lines"
    return _day(S, "love_trance", nm, C, what, "Signs of love that stand still: only their colours run, and they seem to move.", ["roses", "love letter", "xoxo", "heartbeat", "infinity"])


STYLES = {"love_trance": "Roses, love letters, XOXO, heartbeats (motion illusion)"}
GENERATORS = {"love_trance": love_trance}
