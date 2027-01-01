"""Glow in the dark (own designs), each in a pixel dither or in smooth shades:
  glow_blobs     - soft shapes that shine like charged phosphor and light up what they lie on
  glow_stars     - stars, moons and planets for a bedroom ceiling
  glow_mushrooms - mushrooms at night
  glow_slime     - slime that runs down the page
  glow_aliens    - alien heads with large black eyes"""
import math

import numpy as np
from PIL import Image, ImageDraw

from .core import Doc, Path, Shape, mix
from .geoart import AND, _clip, _out
from .geoart57 import blend
from .geoart61 import _balls, _light, _march, _soft
from .geoart62 import Grid, _drips, _el, _fat, _inflate, _round, _smooth_balls, _sun
from .overprint import SC, _to_path

TAU = math.tau
#        name, the dark from black to lit, the shape itself from its edge to its brightest
GLOW = [("Green", ["#020705", "#05200F", "#084A24", "#0E7A3C", "#1FB357"], ["#0B6B38", "#1FBF56", "#6BF06A", "#C8FF8A", "#F6FFD2"]), ("Green", ["#030805", "#0A2409", "#1A500F", "#328516", "#57B820"], ["#2F7F12", "#6CCB1E", "#B6F53A", "#E6FF8C", "#FBFFDA"]),
        ("Green", ["#020706", "#05231C", "#094E3C", "#0E8260", "#18B884"], ["#0A7350", "#17C486", "#5CF5B0", "#BDFFDA", "#F2FFF6"]), ("Aqua Blue", ["#020610", "#061A36", "#0B3C70", "#126AB0", "#1F9BE0"], ["#0E5FA8", "#1FA5EE", "#66DBFF", "#BDF4FF", "#F4FFFF"]),
        ("Purple", ["#07030F", "#1E0A38", "#44167A", "#7326B8", "#A048EA"], ["#6A22B0", "#A845F2", "#D88AFF", "#F2C8FF", "#FFF4FF"])]


# the sides of a cell: 0 top, 1 right, 2 bottom, 3 left. Which of them a line joins, for every way its four corners can be high or low (two lines in a saddle)
_JOIN = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 0), (1, 2)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)], 9: [(2, 0)], 10: [(0, 1), (2, 3)], 11: [(2, 1)], 12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}
_FROM, _TO = (np.array([[_JOIN[c][q][w] if c in _JOIN and len(_JOIN[c]) > q else -1 for c in range(16)] for q in (0, 1)]) for w in (0, 1))


def _rounds(f, t):
    """Lines of equal height t through the picture f, closed: (x and y of all their places, the numbers of the places along every line)."""
    f = np.pad(f, 1, constant_values=min(float(f.min()), t) - 1e-3 - 0.02)
    up = (f > t).view(np.uint8)                                               # (bytes: a large picture goes by several times as fast)
    k = up[:-1, :-1] + up[:-1, 1:] * 2 + up[1:, 1:] * 4 + up[1:, :-1] * 8
    at = np.flatnonzero((k - np.uint8(1)) < 14)
    J, I = np.divmod(at, k.shape[1])
    if not len(J):
        return np.zeros(0), np.zeros(0), []
    c, wide = k[J, I], f.shape[1]
    a, b = _FROM[0][c], _TO[0][c]
    two = np.flatnonzero((c == 5) | (c == 10))
    if len(two):
        put = two + 1
        a, b, J, I = np.insert(a, put, _FROM[1][c[two]]), np.insert(b, put, _TO[1][c[two]]), np.insert(J, put, J[two]), np.insert(I, put, I[two])
    side = lambda q: ((J + (q == 2)) * wide + I + (q == 1)) * 2 + (q & 1)     # a number for a side: of its first corner, and which way it goes
    E = np.empty(2 * len(a), np.int64)
    E[::2], E[1::2] = side(a), side(b)
    by = np.argsort(E, kind="stable")                                         # every side belongs to two lines, which comes first and which then
    first, then = by[::2], by[1::2]
    no = np.empty(len(E), np.int64)
    no[first] = no[then] = np.arange(len(first))
    one, other = no[first ^ 1].tolist(), no[then ^ 1].tolist()                # where it goes on from there, either way
    e = E[first]
    d, at = e & 1, e >> 1
    j, i = np.divmod(at, wide)
    F = f.ravel()
    p, q = F[at].astype(float), F[np.where(d == 0, at + 1, at + wide)].astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(p != q, np.minimum(1.0, np.maximum(0.0, (float(t) - p) / (q - p))), 0.5)
    X, Y = np.where(d == 0, i + z, i) - 0.5, np.where(d == 1, j + z, j) - 0.5
    done, out = bytearray(len(one)), []
    for s in np.argsort(first, kind="stable").tolist():
        if done[s]:
            continue
        L, was = [], -1
        while not done[s]:
            done[s] = 1
            L.append(s)
            n = one[s] if one[s] != was else other[s]
            s, was = n, s
        if len(L) > 5:
            out.append(L)
    return X, Y, out


def _loops(f, t):
    """Lines of equal height t through the picture f, closed, between the grid points (so they come out smooth)."""
    X, Y, R = _rounds(f, t)
    P = list(zip(X.tolist(), Y.tolist()))
    return [[P[s] for s in r] for r in R]


def _ints(L, px):
    return [[(int(x * px * SC), int(y * px * SC)) for x, y in r] for r in L]


class Dark:
    """A dark page with shining shapes. Every shape is a mask with a picture of how bright it is; the page takes their light."""

    def __init__(o, rng, W, H, soft, name, dark, glow):
        o.rng, o.W, o.H, o.soft, o.name, o.dark, o.glow = rng, W, H, soft, name, dark, glow
        o.g = Grid(W, H, dark[0], rng.choice([200, 240]) if not soft else 250, 110000)
        o.m, o.cols, o.rows = o.g.m, o.g.cols, o.g.rows
        o.L, o.things = _sun(rng), []

    def add(o, M, x0, y0, val, ramp=None, shine=1.0):
        """M: where it is; val: 0..1; shine: how much light it gives off."""
        o.things.append((M, int(x0), int(y0), np.clip(val, 0, 1) ** (1.0 if ramp else 1.4), ramp or o.glow, shine))

    def puff(o, M, x0, y0, size, top=0.95, base=0.3):
        """A flat shape blown up and lit from inside: its thick parts are the brightest."""
        h, N = _inflate(M)
        yy, xx = np.mgrid[0:M.shape[0], 0:M.shape[1]] / size * 2.0
        lum, gl, _l = _light(N, o.L, xx, yy)
        z = np.clip(-N[2], 0, 1)
        o.add(M, x0, y0, base + (top - base) * (0.62 * z ** 1.2 + 0.3 * lum) + 0.25 * gl)

    def flat(o, ring, col, x0=0, y0=0):
        """Something that doesn't shine, such as an eye. ring in cells."""
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        a, b = math.floor(min(xs)) - 1, math.floor(min(ys)) - 1
        w, h = math.ceil(max(xs)) + 2 - a, math.ceil(max(ys)) + 2 - b
        im = Image.new("L", (w * 4, h * 4), 0)
        ImageDraw.Draw(im).polygon([((x - a) * 4, (y - b) * 4) for x, y in ring], fill=255)
        o.add(np.asarray(im.reduce(4)) > 127, a, b, np.ones((h, w)), [col, col], 0.0)
        o.things[-1] = o.things[-1] + (ring,)

    def done(o, near=0.95, wide=1.25):
        g, m = o.g, o.m
        E = np.zeros((o.rows, o.cols))
        for q in o.things:
            c = g.cut(q[0], q[1], q[2])
            if c:
                E[c[0]] = np.maximum(E[c[0]], q[0][c[1]] * q[5] * (0.35 + 0.65 * q[3][c[1]]))
        a, b = max(1, round(m * 0.018)), max(2, round(m * 0.075))
        P = 5 * b + 2
        F = np.pad(E, P)
        lit = (near * _soft(F, a) + wide * _soft(F, b) + 0.75 * _soft(F, b * 2))[P:-P, P:-P]
        lit = 0.86 * (1 - np.exp(-1.25 * np.clip(lit, 0, None) ** 0.95))        # never quite as bright as the shapes, also between them
        doc = Doc(o.W, o.H, o.dark[0])
        if not o.soft:
            g.put(np.ones_like(lit, bool), 0, 0, o.dark, lit)
            for q in o.things:
                g.put(q[0], q[1], q[2], q[4], q[3])
            g.finish(doc)
            return doc
        px, n = g.px, 44                                                      # smooth: many outlines of equal light, one over the other
        for i in range(1, n):
            t = i / n
            R = _loops(lit, t)
            if R:
                doc.add("Light", Shape(evenodd=True, path=_to_path(_ints(R, px)), fill=blend(o.dark, t)))
        for q in o.things:
            M, x0, y0, val, ramp = q[:5]
            if len(q) > 6:
                doc.add("Shapes", Shape(evenodd=True, path=_to_path(_ints([q[6]], px)), fill=ramp[0]))
                continue
            pad = 4
            S = _soft(np.pad(M.astype(float), pad), 1)
            off = lambda L: [[(x + x0 - pad, y + y0 - pad) for x, y in r] for r in L]
            edge = _ints(off(_loops(S, 0.5)), px)
            if not edge:
                continue
            V, K = np.pad(val * M, pad), np.pad(M, pad).astype(float)
            for _ in range(5):                                                # the light runs on a little past the edge, where it is cut off
                k1 = _soft(K, 1)
                V = np.where(K > 0, V, _soft(V, 1) / np.maximum(k1, 1e-6))
                K = np.where((K > 0) | (k1 > 1e-3), 1.0, 0.0)
                V *= K
            V = _soft(V, 1)
            lo = float(np.quantile(val[M], 0.004))
            doc.add("Shapes", Shape(evenodd=True, path=_to_path(edge), fill=blend(ramp, lo)))
            for i in range(1, 40):
                t = i / 40
                if t <= lo:
                    continue
                R = _loops(V, t)
                if not R:
                    break
                Q = _clip(_ints(off(R), px), edge, AND)
                if Q:
                    doc.add("Shapes", Shape(evenodd=True, path=_to_path(Q), fill=blend(ramp, t)))
        return doc


def _start(rng, W, H):
    nm, dark, glow = rng.choice(GLOW + GLOW[:3])
    return Dark(rng, W, H, rng.random() < 0.5, nm, dark, glow)


def _end(D, key, subj, title, shorts, desc, tags, **k):
    doc = D.done(**k)
    how = "Pixel Dither" if not D.soft else "Smooth Neon Light"
    info = _out(key, subj, f"{title}, {D.name} Phosphorescent Light On Black, {how}, Glow In The Dark Background", shorts, desc,
                ["glow in the dark", "glowing", "neon", "luminous", "phosphorescent", "night", "dark", "3d"] + tags + (["dither", "pixel"] if not D.soft else ["gradient", "smooth"]), D.glow[1:4], D.dark[0])
    info["own_page"] = True
    return doc, info


def _scatter(rng, D, n, r0, tight=1.02, low=0.45, inside=0.95):
    S, v = [], rng.uniform
    for i in range(3000):
        r = r0 * (1.1 - (1.1 - low) * i / 3000) * v(0.85, 1.08)
        x, y = v(r * inside, D.cols - r * inside), v(r * inside, D.rows - r * inside)
        if all(math.hypot(x - a, y - b) > (r + c) * tight for a, b, c in S):
            S.append((x, y, r))
            if len(S) >= n:
                break
    return S


def glow_blobs(rng, W, H, pal=None):
    D = _start(rng, W, H)
    v, A = rng.uniform, max(D.cols, D.rows) / D.m
    n = round(rng.choice([1, 4, 6, 9, 14]) * min(2.2, max(1, A / 1.4)))
    for x, y, r in _scatter(rng, D, n, D.m * min(0.4, 0.6 / math.sqrt(n / max(1, A / 1.2)))):
        B, k = _smooth_balls(rng, ["lump", "lump", "bean", "drop", "ring", "worm", "arms"]) if rng.random() < 0.7 else _balls(rng)[:2]
        P, q = np.array([a[:3] for a in B], float), np.array([a[3] for a in B], float)
        t = v(0, TAU)
        c, s = math.cos(t), math.sin(t)
        P[:, 0], P[:, 1] = P[:, 0] * c - P[:, 1] * s, P[:, 0] * s + P[:, 1] * c
        P -= ((P - q[:, None]).min(0) + (P + q[:, None]).max(0)) / 2
        f = 0.93 / max(np.hypot(P[:, 0], P[:, 1]) + q)
        w = round(2.1 * r)
        hit, (lum, gl, _l, N) = _march(rng, P * f, q * f, k * f, D.L, w, w, w / 2.1, 0.006)
        z = np.clip(-N[2], 0, 1)
        D.add(hit, round(x - w / 2), round(y - w / 2), 0.14 + 0.56 * z ** 1.25 + 0.26 * lum + 0.35 * gl)
    return _end(D, "glow_blobs", "Glow In The Dark Blobs", "Glowing 3D Blobs, Radioactive Slime Shapes", ["Glow In The Dark Blobs", "Radioactive Green Blobs", "Glowing 3D Shapes"], "Soft shapes that shine in the dark and light up what they lie on.",
                ["blob", "radioactive", "slime", "toxic", "abstract", "organic", "goo"])


def _mask(rings, w, h, k=3):
    im = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(im)
    for r, on in rings:
        d.polygon([(x * k, y * k) for x, y in r], fill=255 if on else 0)
    return np.asarray(im.reduce(k)) > 127


def glow_stars(rng, W, H, pal=None):
    D = _start(rng, W, H)
    v, ch, A = rng.uniform, rng.choice, max(D.cols, D.rows) / D.m
    n = round(ch([9, 14, 20]) * min(2.2, max(1, A / 1.3)))
    k0 = ["star"] * 5 + ["moon", "planet", "comet", "star4"]
    done = []
    for i, (x, y, r) in enumerate(_scatter(rng, D, n, D.m * 0.62 / math.sqrt(n / max(1, A / 1.2)), 1.04, 0.36)):
        k = ch([q for q in k0 if q not in done[-2:] or q == "star"]) if i > 1 else ["moon", "planet"][i]
        done.append(k)
        w = round(2.3 * r)
        c, t = w / 2, v(-0.45, 0.45)
        if k in ("star", "star4"):
            m_, q = (5, v(0.48, 0.56)) if k == "star" else (4, 0.42)
            P = [(c + r * 0.98 * (1 if j % 2 == 0 else q) * math.sin(t + math.pi * j / m_), c - r * 0.98 * (1 if j % 2 == 0 else q) * math.cos(t + math.pi * j / m_)) for j in range(2 * m_)]
            M = _round(_mask([(P, 1)], w, w), max(1, round(r * 0.07)))
            D.puff(M, round(x - c), round(y - c), r)
        elif k == "moon":
            a = t - 0.3
            M = _mask([(_el(c, c, r * 0.95, None, 0, 80), 1), (_el(c + r * 0.5 * math.cos(a), c + r * 0.5 * math.sin(a), r * 0.78, None, 0, 80), 0)], w, w)
            D.puff(_round(M, max(1, round(r * 0.05))), round(x - c), round(y - c), r)
        elif k == "planet":
            D.puff(_mask([(_el(c, c, r * 0.6, None, 0, 80), 1)], w, w), round(x - c), round(y - c), r)
            R = _mask([(_el(c, c, r * 1.08, r * 0.3, t, 90), 1), (_el(c, c, r * 0.84, r * 0.17, t, 90), 0)], w, w)
            yy, xx = np.mgrid[0:w, 0:w] + 0.5 - c                             # the ring goes behind the ball at the top
            back = ((-xx * math.sin(t) + yy * math.cos(t)) < 0) & (xx * xx + yy * yy < (r * 0.61) ** 2)
            R &= ~back
            E = _fat(R, max(1, round(r * 0.05))) & ~back & (xx * xx + yy * yy < (r * 0.61) ** 2) & ~R
            D.add(E, round(x - c), round(y - c), np.zeros((w, w)) + 0.05, None, 0.0)
            D.puff(R, round(x - c), round(y - c), r, 1.0, 0.55)
        else:                                                                 # a shooting star with three tails
            a = math.pi * 0.75 + t * 0.5
            sx, sy = c + r * 0.42 * -math.cos(a), c + r * 0.42 * math.sin(a) * 1.0
            u, p_ = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))
            T = []
            for q, L_, w_ in ((-0.3, 0.95, 0.085), (0.0, 1.25, 0.1), (0.3, 0.8, 0.085)):
                b = (sx + p_[0] * q * r, sy + p_[1] * q * r)
                T.append(([(b[0] + p_[0] * w_ * r, b[1] + p_[1] * w_ * r), (b[0] + u[0] * L_ * r, b[1] + u[1] * L_ * r), (b[0] - p_[0] * w_ * r, b[1] - p_[1] * w_ * r)], 1))
            D.puff(_mask(T, w, w), round(x - c), round(y - c), r, 0.8, 0.3)
            P = [(sx + r * 0.56 * (1 if j % 2 == 0 else 0.52) * math.sin(t + math.pi * j / 5), sy - r * 0.56 * (1 if j % 2 == 0 else 0.52) * math.cos(t + math.pi * j / 5)) for j in range(10)]
            D.puff(_round(_mask([(P, 1)], w, w), max(1, round(r * 0.045))), round(x - c), round(y - c), r * 0.6)
    take = np.zeros((D.rows, D.cols), bool)
    for q in D.things:
        c = D.g.cut(q[0], q[1], q[2])
        take[c[0]] |= q[0][c[1]]
    take = _fat(take, max(2, round(D.m * 0.022)))
    for _ in range(round(46 * A)):                                            # and dots between them
        r = D.m * ch([0.005, 0.007, 0.01, 0.014])
        x, y = v(0, D.cols), v(0, D.rows)
        if take[min(D.rows - 1, int(y)), min(D.cols - 1, int(x))]:
            continue
        w = max(5, round(r * 2) + 4)
        yy, xx = np.mgrid[0:w, 0:w] + 0.5 - w / 2
        M = xx * xx + yy * yy < max(1.2, r) ** 2
        D.add(M, round(x - w / 2), round(y - w / 2), np.zeros((w, w)) + v(0.45, 0.85))
    return _end(D, "glow_stars", "Glow In The Dark Stars", "Bedroom Ceiling Stars, Moon, Planets And Shooting Stars", ["Glow In The Dark Stars", "Ceiling Star Stickers", "Glowing Moon And Planets"], "Stars, moons and planets that shine from the ceiling.",
                ["stars", "moon", "planet", "space", "ceiling", "bedroom", "kids", "nursery", "shooting star", "sticker"], near=0.9, wide=1.0)


def glow_mushrooms(rng, W, H, pal=None):
    D = _start(rng, W, H)
    v, ch, A = rng.uniform, rng.choice, D.cols / D.rows
    n = ch([5, 7, 9]) if A > 1.2 else ch([3, 4, 5])
    ground = D.rows * v(0.9, 0.95)
    X = [(i + 0.5 + v(-0.22, 0.22)) / n * D.cols for i in range(n)]
    big = rng.randrange(n)
    Hs = [D.rows * (v(0.62, 0.78) if i == big else v(0.24, 0.56)) for i in range(n)]
    for i in sorted(range(n), key=lambda i: -Hs[i]):
        h, x = Hs[i], X[i]
        r = min(h * v(0.34, 0.46), D.cols * 0.24)
        kind = ch(["dome", "dome", "flat", "bell"])
        rise = {"dome": 0.82, "flat": 0.5, "bell": 1.35}[kind] * r
        lean, w = v(-0.2, 0.2) * h * 0.5, math.ceil(r * 2.6 + abs(h * 0.25))
        T = math.ceil(h + r)
        cx, base = w / 2, T - 3
        cap = base - h + rise                                                  # the rim of the cap
        # the stem: bent, wider at the foot, dimmer than the cap
        S = []
        for j in range(31):
            t = j / 30
            S.append((cx + lean * (1 - t) ** 2 * 0 + lean * math.sin(t * math.pi) * 0.5, cap - r * 0.1 + (base - cap + r * 0.1) * t, r * (0.15 + 0.11 * t ** 3)))
        M = _mask([([(a - q, b) for a, b, q in S] + [(a + q, b) for a, b, q in S[::-1]], 1)], w, T)
        D.puff(_round(M, max(1, round(r * 0.05))), round(x - w / 2), round(ground - T + 3), r * 0.4, 0.6, 0.12)
        # under the cap: gills, the darkest part
        U = _mask([(_el(cx, cap, r * 0.94, r * 0.2, 0, 80), 1)], w, T)
        yy, xx = np.mgrid[0:T, 0:w] + 0.5
        D.add(U, round(x - w / 2), round(ground - T + 3), 0.3 + 0.13 * np.cos(np.arctan2((yy - cap + r * 0.3) * 3, xx - cx) * 46) + 0.12 * (yy - cap) / (r * 0.2), None, 0.6)
        P = [(cx + r * math.cos(a), cap - rise * math.sin(a) ** (0.8 if kind != "bell" else 1.25)) for a in (math.pi * j / 60 for j in range(61))] + [(cx - r * math.cos(a), cap + r * 0.13 * math.sin(a)) for a in (math.pi * j / 40 for j in range(41))]
        C = _round(_mask([(P, 1)], w, T), max(1, round(r * 0.05)))
        D.puff(C, round(x - w / 2), round(ground - T + 3), r)
        val = D.things[-1][3]
        for _ in range(ch([4, 6, 8])):                                        # spots brighter than the cap, squeezed towards its edge
            a, q = v(0.15, math.pi - 0.15), v(0.25, 0.88)
            sx, sy, sr = cx + r * q * math.cos(a), cap - rise * q * math.sin(a), r * v(0.09, 0.19) * (1.15 - 0.6 * q)
            e = ((xx - sx) / (sr * (1 - 0.45 * abs(math.cos(a)) * q))) ** 2 + ((yy - sy) / (sr * (1 - 0.3 * q))) ** 2 < 1
            val[e & C] = np.clip(val[e & C] * 0.35 + 0.72, 0, 1)
    # the ground, and grass that catches the light
    G = np.zeros((D.rows, D.cols), bool)
    for _ in range(round(D.cols / D.m * 70)):
        x, h, w_, l_ = v(0, D.cols), D.m * v(0.03, 0.13), D.m * v(0.005, 0.009), v(-0.4, 0.4)
        P = [(x - w_, ground + D.m * 0.03), (x + l_ * h, ground + D.m * 0.02 - h), (x + w_, ground + D.m * 0.03)]
        x0, y0 = int(min(p[0] for p in P)) - 1, int(min(p[1] for p in P)) - 1
        w = int(max(p[0] for p in P)) - x0 + 3
        M = _mask([([(a - x0, b - y0) for a, b in P], 1)], w, int(D.m * 0.2))
        c = D.g.cut(M, x0, y0)
        if c:
            G[c[0]] |= M[c[1]]
    G[min(D.rows - 1, round(ground + D.m * 0.012)):] = True
    yy = np.mgrid[0:D.rows, 0:D.cols][0]
    y0 = int(max(0, ground - D.m * 0.16))
    lit = np.zeros(D.cols)
    for x, h in zip(X, Hs):
        lit = np.maximum(lit, np.exp(-((np.arange(D.cols) - x) / (h * 0.5)) ** 2))
    D.add(G[y0:], 0, y0, (0.16 + 0.78 * lit[None, :] * np.clip(1.1 - (yy[y0:] - y0) / (D.rows - y0) * 0.8, 0, 1)), [D.dark[0], D.dark[1], D.dark[2], D.dark[3], D.dark[4]], 0.0)
    for _ in range(round(26 * max(1, A))):                                    # spores in the air
        w, r = 7, D.m * ch([0.004, 0.006, 0.009])
        q, xx = np.mgrid[0:w, 0:w] + 0.5 - w / 2
        D.add(xx * xx + q * q < max(1.0, r) ** 2, round(v(0, D.cols)), round(v(0, ground - D.m * 0.1)), np.zeros((w, w)) + v(0.35, 0.8))
    return _end(D, "glow_mushrooms", "Glow In The Dark Mushrooms", "Bioluminescent Mushrooms At Night With Glowing Caps And Spores", ["Glow In The Dark Mushrooms", "Bioluminescent Mushroom Forest", "Magic Glowing Fungi"], "Mushrooms that light up the night.",
                ["mushroom", "bioluminescent", "fungi", "forest", "magic", "fantasy", "nature", "trippy", "spores"])


def glow_slime(rng, W, H, pal=None):
    D = _start(rng, W, H)
    v, ch = rng.uniform, rng.choice
    m, w, h = D.m, D.cols, D.rows
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    M = np.zeros((h, w), bool)
    both = rng.random() < 0.35
    for flip in ([0, 1] if both else [0]):
        T = np.zeros((h, w), bool)
        lvl = h * (v(0.1, 0.18) if both else v(0.14, 0.26))
        q = [(v(0.02, 0.05) * m, v(1.2, 3.5), v(0, TAU)) for _ in range(3)]
        T |= yy < lvl + sum(a * np.sin(xx / m * f * TAU + p) for a, f, p in q)
        x = v(0.02, 0.08) * m
        while x < w:
            r = m * v(0.022, 0.052)
            L = h * (v(0.12, 0.62) if not both else v(0.05, 0.28)) * (0.6 + 0.4 * v(0, 1))
            t = np.clip((yy - lvl * 0.8) / L, 0, 1)
            half = r * (0.72 + 1.7 * np.exp(-5 * t) + 0.3 * t ** 4)
            T |= (yy < lvl * 0.8 + L) & (np.abs(xx - x) < half)
            T |= ((xx - x) / (r * 1.12)) ** 2 + ((yy - lvl * 0.8 - L) / (r * np.where(yy < lvl * 0.8 + L, 2.4, 1.2))) ** 2 < 1
            x += m * v(0.1, 0.2)
        M |= T[::-1] if flip else T
    M = _round(M, max(1, round(m * 0.012)))
    D.puff(M, 0, 0, m * 0.35, 0.98, 0.24)
    take = _fat(M, max(2, round(m * 0.03)))
    for _ in range(300):                                                      # drops on their way down
        r = m * v(0.012, 0.034)
        x, y = v(r, w - r), v(h * 0.2, h - r * 2)
        k = round(r * 2.6)
        box = take[max(0, int(y) - k):int(y) + k, max(0, int(x) - k):int(x) + k]
        if box.any() or len(D.things) > 12:
            continue
        a, b = np.mgrid[0:2 * k, 0:2 * k] + 0.5 - k
        s = np.where(a < 0, np.clip(1 + a / (r * 2.1), 0, 1) ** 0.75, 1.0)
        Q = (np.abs(b) < r * s * np.sqrt(np.clip(1 - np.where(a > 0, (a / r) ** 2, 0), 0, 1))) & (a < r) & (a > -r * 2.1)
        c = D.g.cut(Q, round(x) - k, round(y) - k)
        take[c[0]] |= _fat(Q, 3)[c[1]]
        D.puff(Q, round(x) - k, round(y) - k, r)
    return _end(D, "glow_slime", "Glow In The Dark Slime", "Dripping Radioactive Slime Border", ["Glow In The Dark Slime", "Toxic Dripping Slime", "Radioactive Goo Drip"], "Shining slime runs down a black page.",
                ["slime", "drip", "dripping", "toxic", "radioactive", "goo", "halloween", "ooze", "border"])


def glow_aliens(rng, W, H, pal=None):
    D = _start(rng, W, H)
    v, ch, A = rng.uniform, rng.choice, D.cols / D.rows
    ny = ch([1, 2, 2]) if A > 0.8 else ch([2, 3])
    nx = max(1, round(ny * A * 1.28)) if ny > 1 or A > 1.3 else 1
    cw, rh = D.cols / nx, D.rows / ny
    s = min(cw / 1.72, rh / 2.35)
    for j in range(ny):
        for i in range(nx):
            x, y = cw * (i + 0.5), rh * (j + 0.5)
            u = s * v(0.92, 1.03)
            wide, jaw, crown, tilt = v(0.62, 0.78), v(0.14, 0.24), v(0.86, 1.0), v(-0.12, 0.12)
            w = round(u * 2.5)
            c = w / 2
            ct, st = math.cos(tilt), math.sin(tilt)
            at = lambda a, b: (c + (a * ct - b * st) * u, c + (a * st + b * ct) * u)
            half = [(0, -crown), (wide * 0.62, -crown * 0.9), (wide, -0.42), (wide * 0.94, 0.0), (wide * 0.62, 0.48), (jaw, 0.88), (0, 0.98)]
            from .moods import curve
            P = curve(half + [(-a, b) for a, b in half[-2:0:-1]], True, 10)
            M = _round(_mask([([at(a, b) for a, b in P], 1)], w, w), max(1, round(u * 0.04)))
            D.puff(M, round(x - c), round(y - c), u, 0.92, 0.26)
            val = D.things[-1][3]
            yy, xx = np.mgrid[0:w, 0:w] + 0.5 - c
            lx, ly = (xx * ct + yy * st) / u, (-xx * st + yy * ct) / u
            ex, ey, er, ea = wide * v(0.44, 0.5), v(-0.06, 0.04), v(0.2, 0.25), v(0.42, 0.62)
            for e in (-1, 1):                                                 # a hollow round each eye, then the eye itself
                a, b = lx - e * ex, ly - ey
                p, q = a * math.cos(ea) + e * b * -math.sin(ea) * -1 * 1, None
                p, q = a * math.cos(ea) - e * b * math.sin(ea), e * a * math.sin(ea) + b * math.cos(ea)
                d = np.sqrt((p / (er * 1.02)) ** 2 + (q / (er * 1.62)) ** 2)
                val[:] = val - 0.3 * np.clip(1.35 - d, 0, 0.35) / 0.35 * M
            np.clip(val, 0.05, 1, out=val)
            X0, Y0 = round(x - c), round(y - c)
            for e in (-1, 1):
                R = []
                for t in (TAU * k / 60 for k in range(60)):                   # almonds: pointed a little at both ends
                    p, q = er * math.cos(t) * (1 - 0.12 * math.sin(t) ** 2), er * 1.6 * math.sin(t)
                    a, b = p * math.cos(ea) + e * q * math.sin(ea), -e * p * math.sin(ea) + q * math.cos(ea)
                    a, b = at(e * ex + a, ey + b)
                    R.append((a + X0, b + Y0))
                D.flat(R, "#020504")
                a, b = at(e * ex + (-0.05 if D.L[0] < 0 else 0.05), ey - er * 0.62)
                D.flat(_el(a + X0, b + Y0, u * 0.05, u * 0.075, tilt + e * ea * 0.6, 30), D.glow[2])
            for e in (-1, 1):
                a, b = at(e * 0.045, 0.42)
                D.flat(_el(a + X0, b + Y0, u * 0.016, u * 0.03, tilt, 20), D.glow[0])
            mw, my = v(0.09, 0.15), v(0.62, 0.68)
            up = v(-0.02, 0.05)
            T = [at(-mw + 2 * mw * k / 20, my + up * math.sin(math.pi * k / 20)) for k in range(21)] + [at(mw - 2 * mw * k / 20, my + 0.03 + up * math.sin(math.pi * k / 20)) for k in range(21)]
            D.flat([(a + X0, b + Y0) for a, b in T], D.dark[2])
    return _end(D, "glow_aliens", "Glow In The Dark Aliens", "Green Alien Heads With Large Black Eyes, Glowing UFO Visitor Faces", ["Glow In The Dark Aliens", "Glowing Alien Heads", "Neon UFO Aliens"], "Alien faces that shine in the dark, each a little different.",
                ["alien", "ufo", "extraterrestrial", "space", "sci fi", "head", "face", "halloween", "area 51"])


STYLES = {"glow_blobs": "Glow in the dark blobs", "glow_stars": "Glow in the dark stars and planets", "glow_mushrooms": "Glow in the dark mushrooms", "glow_slime": "Glow in the dark slime", "glow_aliens": "Glow in the dark aliens"}
GENERATORS = {"glow_blobs": glow_blobs, "glow_stars": glow_stars, "glow_mushrooms": glow_mushrooms, "glow_slime": glow_slime, "glow_aliens": glow_aliens}
