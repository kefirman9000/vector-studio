"""Metal logos made of lightning: every stroke of a letter is a bolt. In a video they crackle, a surge runs through the word, and the sky behind it flickers.
The bolts are drawn by bolts.py, so they come in all its looks: light, dithered, comic ink, glitch, datamoshed ..."""
import functools
import math
import random
import types
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import anim, bolts, params, press
from .core import Doc, Shape, polygon

TAU = math.tau
INSIDE = 0.66                                                                 # how much of its colour the inside of an outlined letter has
TYPES = {"auto": "Random", "strokes": "One bolt for every stroke", "outline": "Bolts round thorny letters"}
SKIES = {"auto": "Random", "clouds": "Storm clouds", "night": "Dark glow", "black": "Plain black", "haze": "Colored haze"}
COLORS = {**bolts.COLORS, "two": "Two colors"}
#        strokes on a grid 4 wide and 6 high: two digits are a place, | starts a new stroke
FONT = {"A": "06 20 46|14 34", "B": "03 33 42 41 30 00 06 36 45 44 33", "C": "41 30 10 01 05 16 36 45", "D": "00 06 26 44 42 20 00", "E": "40 00 06 46|03 33", "F": "40 00 06|03 33", "G": "41 30 10 01 05 16 36 45 43 23",
        "H": "00 06|40 46|03 43", "I": "00 06", "J": "30 35 26 16 05", "K": "00 06|40 03 46", "L": "00 06 36", "M": "06 00 24 40 46", "N": "06 00 46 40", "O": "10 01 05 16 36 45 41 30 10", "P": "06 00 30 41 42 33 03",
        "Q": "10 01 05 16 36 45 41 30 10|24 46", "R": "06 00 30 41 42 33 03|23 46", "S": "41 30 10 01 02 13 33 44 45 36 16 05", "T": "00 40|20 26", "U": "00 05 16 36 45 40", "V": "00 26 40", "W": "00 16 22 36 40",
        "X": "00 46|40 06", "Y": "00 23 40|23 26", "Z": "00 40 06 46", "0": "10 01 05 16 36 45 41 30 10|31 15", "1": "02 20 26", "2": "01 10 30 41 42 06 46", "3": "00 40 23 33 44 45 36 16 05", "4": "36 30 04 44",
        "5": "40 00 02 32 43 45 36 06", "6": "41 30 10 01 05 16 36 45 44 33 03", "7": "00 40 16", "8": "10 01 02 13 33 44 45 36 16 05 04 13|33 42 41 30 10", "9": "43 13 02 01 10 30 41 45 36 16",
        "&": "46 11 10 20 31 04 05 16 26 44", "!": "00 04|05 06", "?": "01 10 30 41 42 23 24|25 26", "-": "03 23", "'": "00 01", ".": "05 06", ",": "15 06"}


def _strokes(word, w):
    """The word in polylines, in heights of the page that is w wide: ([[points], ...], [which letter each belongs to], how high a letter is), or None if there is no such letter."""
    word = "".join(c for c in unicodedata.normalize("NFKD", word.upper()) if not unicodedata.combining(c)).replace("’", "'")
    if any(c != " " and c not in FONT for c in word) or not word.strip():
        return None
    parts = word.split()
    best = None
    for n in range(1, min(len(parts), 4) + 1):                                # in as many lines as make it largest
        lines, i = [], 0
        goal = sum(len(p) for p in parts) / n
        cur = []
        for p in parts:
            if cur and len(lines) < n - 1 and sum(map(len, cur)) + len(p) / 2 > goal:
                lines.append(" ".join(cur))
                cur = []
            cur.append(p)
        lines.append(" ".join(cur))
        wide = max(sum(1.9 if c == " " else max(int(q[0]) for s in FONT[c].split("|") for q in s.split()) + 1.35 for c in L) - 1.35 for L in lines)
        k = min(0.69 * w / max(wide, 1), 0.66 / (len(lines) * 6 + (len(lines) - 1) * 1.7), 0.46 / 6)
        if best is None or k > best[0] * 1.02:
            best = k, lines
    k, lines = best
    P, own, no = [], [], 0
    y = 0.5 - k * (len(lines) * 6 + (len(lines) - 1) * 1.7) / 2
    for L in lines:
        W_ = [1.9 if c == " " else max(int(q[0]) for s in FONT[c].split("|") for q in s.split()) + 1.35 for c in L]
        x = w / 2 - k * (sum(W_) - 1.35) / 2
        for c, a in zip(L, W_):
            if c != " ":
                for s in FONT[c].split("|"):
                    P.append([(x + int(q[0]) * k, y + int(q[1]) * k) for q in s.split()])
                    own.append(no)
                no += 1
            x += a * k
        y += 7.7 * k
    return P, own, 6 * k


def _even(P, step):
    """A polyline with a point every step, and all its corners."""
    out = [P[0]]
    for a, b in zip(P, P[1:]):
        n = max(1, round(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


class Volt:
    """What there is to draw: the ways of the bolts, and how they crackle."""

    def __init__(o, rng, W, H, kind=None):
        from .geoart92 import _logo, _word
        from .overprint import SC
        p = params.get()
        o.W, o.H, o.w = W, H, W / H
        o.inside = INSIDE
        o.word = _word(rng)
        o.seed = rng.getrandbits(30)
        g = random.Random(o.seed)
        kind = kind or p.volt_type
        o.type = kind if kind in ("strokes", "outline") else g.choice(["strokes", "strokes", "strokes", "outline"])
        own = o.word == "CUSTOM LOGO"
        got = _strokes(o.word, o.w) if o.type == "strokes" and not own else None
        o.closed = got is None
        if got:
            o.P, o.own, o.high = got
        else:
            o.type = "outline"
            R = _logo(random.Random(o.seed), W, H, g.choice(["metal_blade", "metal_slam", "metal_blade", "metal_black"]), o.word)
            R = sorted((r for r in R if len(r) > 2), key=lambda r: -len(r))
            R = [[(x / SC / H, y / SC / H) for x, y in r] for r in R]
            size = lambda r: max(max(q[i] for q in r) - min(q[i] for q in r) for i in (0, 1))
            R = [r + r[:1] for r in R if size(r) > 0.035][:60]
            m = (max((q[0] for r in R for q in r), default=o.w) - min((q[0] for r in R for q in r), default=0)) / o.w      # (room at the sides)
            f = min(1.0, 0.78 / max(m, 0.1))
            R = [[(o.w / 2 + (x - o.w / 2) * f, 0.5 + (y - 0.5) * f) for x, y in r] for r in R]
            o.P, o.own, o.high = R, [int(sum(q[0] for q in r) / len(r) * 14) for r in R], 0.20
        look, col = p.volt_look, p.volt_color
        o.look = look if look in bolts.LOOKS and look != "auto" else g.choice(["glow"] * 7 + ["dither", "dither", "ink", "glitch", "pixel"])
        o.col = col if col in bolts.LIGHT else g.choice(["ice", "ice", "ice", "purple", "purple", *bolts.LIGHT])
        two = col == "two" or col == "auto" and g.random() < 0.22
        o.col2 = {"ice": "purple", "purple": "ice", "green": "purple", "pink": "ice", "red": "orange", "orange": "red", "white": "ice"}[o.col] if two else o.col
        o.sky = p.volt_sky if p.volt_sky in SKIES and p.volt_sky != "auto" else g.choice(["clouds", "clouds", "clouds", "night", "black", "haze"])
        o.base = "#05060B" if o.sky != "haze" else "#0A0716"
        x = [q[0] for r in o.P for q in r] or [o.w / 2]
        y = [q[1] for r in o.P for q in r] or [0.5]
        o.box = min(x), min(y), max(x), max(y)
        k = o.high
        o.wide = min(0.0150, max(0.0062, 0.054 * k)) if not o.closed else 0.0062
        o.ways = [_even(r, k * 0.155 if not o.closed else 0.026) for r in o.P]
        if o.closed:                                                          # a point at the tip of every thorn, but not hundreds
            o.ways = [_thin(r, 0.011) for r in o.P]

    def turned(o, tilt):
        """This word as it stands in a video in which it is turned: the sky stays where it is."""
        if not tilt:
            return o
        import copy

        from . import sway
        q, W, H = copy.copy(o), o.W, o.H
        at = lambda p: (lambda z: (z[0] / H, z[1] / H))(sway.spot(tilt, p[0] * H, p[1] * H, W, H))
        q.P = [[at(p) for p in r] for r in o.P]
        q.ways = [[at(p) for p in r] for r in o.ways]
        if hasattr(o, "bits"):
            q.bits = [([at(p) for p in r], *z) for r, *z in o.bits]
        X, Y = [p[0] for r in q.P for p in r] or [o.w / 2], [p[1] for r in q.P for p in r] or [0.5]
        q.box = min(X), min(Y), max(X), max(Y)
        return q

    def bolts(o, t, secs):
        """The bolts as they are now, as bolts.py has them."""
        secs = secs or 10.0
        step = 0 if t is None else int(t * max(1, round(secs * 13)))
        beat = 0 if t is None else t
        out = []
        amp = 0.030 * o.high if not o.closed else 0.0030
        x0, y0, x1, y1 = o.box
        n = max(1, round(secs / 2.6))
        for i, (P, own) in enumerate(zip(o.ways, o.own)):
            g = random.Random(f"{o.seed}.{i}.{step}")
            mx = (P[len(P) // 2][0] - x0) / max(1e-6, x1 - x0)
            surge = 0.0 if t is None else math.exp(-((((beat * n) % 1.0) * 1.7 - 0.35 - mx) / 0.13) ** 2)      # a surge runs through the word
            low = random.Random(f"{o.seed}{own}{step // 3}").random()
            bright = 1.0 if t is None else min(1.0, (0.62 if low < 0.06 else 0.86) + 0.40 * surge)
            wide = o.wide * (1 + 0.45 * surge)
            shake = lambda q, a: (q[0] + g.gauss(0, a), q[1] + g.gauss(0, a))
            for z in range(1 if o.closed else 3 if o.high > 0.12 else 2):
                a = amp * (1, 2.3, 3.2)[z]
                Q = [shake(q, a) for q in P]
                if o.closed or P[0] == P[-1]:
                    Q[-1] = Q[0]
                way = [Q[0]]
                for a_, b_ in zip(Q, Q[1:]):
                    way += bolts._line(g, a_, b_, 0.30 if z == 0 else 0.5, 0.014 if o.high > 0.12 else 0.009)[1:]
                w_ = wide * (1, 0.34, 0.24)[z]
                out.append((way, w_, w_, bright * (1, 0.9, 0.75)[z], f"s{own}"))
            for e in (0, -1) if not o.closed else ():                         # little ones leap off its ends
                if P[0] != P[-1] and g.random() < 0.55:
                    out += [(*q, bright, f"s{own}") for q in bolts._sparks(g, P[e], wide * 0.62, 2)]
            if g.random() < (0.30 if not o.closed else 0.10) + 0.4 * surge:
                q, th, d = g.choice(P), g.uniform(0, TAU), o.high * g.uniform(0.25, 0.6) if not o.closed else g.uniform(0.04, 0.12)
                out += [(*b, bright * 0.9, f"s{own}") for b in bolts._bolt(g, q, (q[0] + d * math.cos(th), q[1] + d * math.sin(th)), wide * 0.42, 2)]
        for s in (-1, 1):                                                     # and great ones run off to its sides
            for j in range(3):
                g0 = random.Random(f"{o.seed}side{s}{j}{step // 4 if t is not None else 0}")
                g = random.Random(f"{o.seed}side{s}{j}{step}")
                if t is not None and g0.random() < 0.45:
                    continue
                a = (x0 if s < 0 else x1), y0 + (y1 - y0) * g0.uniform(0.0, 1.0)
                L_ = min((q for r in o.P for q in r), key=lambda q: math.dist(q, a))
                d, th = g0.uniform(0.16, 0.34), g0.uniform(-0.75, 0.75)
                out += [(*b, 0.95, f"b{s}{j}") for b in bolts._bolt(g, L_, (L_[0] + s * d * math.cos(th), L_[1] + d * math.sin(th)), o.wide * 0.62 if not o.closed else 0.0075, 5)]
        k = max(1, round(secs / 2.3))                                         # now and then one comes down from the sky
        u = 0.1 if t is None else (t * k) % 1.0
        no = 0 if t is None else int(t * k) % k
        into = u * secs / k
        if into < 0.45:
            g0, g = random.Random(f"{o.seed}sky{no}"), random.Random(f"{o.seed}sky{no}{into > 0.18}")
            b = min((q for r in o.P for q in r), key=lambda q: abs(q[0] - (x0 + (x1 - x0) * g0.uniform(0.05, 0.95))) + 0.3 * q[1])
            br = 1.0 if t is None else float(np.interp(into, (0, 0.05, 0.16, 0.19, 0.30, 0.45), (1.0, 0.8, 0.25, 0.75, 0.4, 0.0)))
            out += [(*q, br, "sky") for q in bolts._bolt(g, (b[0] + g0.uniform(-0.4, 0.4), -0.03), b, 0.0085, 6)]
        return out

    def cover(o, w, h):
        """Where the letters are."""
        im = Image.new("L", (w, h))
        D = ImageDraw.Draw(im)
        if o.closed:
            return o.fill(w, h)
        for P in o.ways:
            D.line([(x * h, y * h) for x, y in P], fill=255, width=max(2, round(o.wide * 1.9 * h)), joint="curve")
        return np.asarray(im, np.float32) / 255

    def fill(o, w, h):
        """The insides of outlined letters."""
        got = np.zeros((h, w), bool)
        for P in o.P:                                                         # (what lies in a hole of a letter is outside again)
            im = Image.new("1", (w, h))
            ImageDraw.Draw(im).polygon([(x * h, y * h) for x, y in P], fill=1)
            got ^= np.asarray(im)
        return got.astype(np.float32)

    def back(o, w, h, t, secs):
        """The sky, w x h: colours 0..255."""
        far = bolts._rgb(bolts.LIGHT[o.col][0])
        far2 = bolts._rgb(bolts.LIGHT[o.col2][0])
        y, x = (np.mgrid[0:h, 0:w].astype(np.float32) + 0.5) / h
        base = np.broadcast_to(bolts._rgb(o.base), (h, w, 3)).astype(np.float32).copy()
        if o.sky == "black":
            return base
        d = np.hypot((x - o.w / 2) / (0.62 * o.w), (y - 0.5) / 0.62)
        glow = np.exp(-(d * 1.35) ** 2)[..., None]
        if o.sky == "night":
            return base + glow * far * 0.20
        secs = secs or 10.0
        T = 0.0 if t is None else t
        N = _clouds(o.seed)
        rows, cols = N.shape
        across = lambda k, z, up: N[((y * z + up) * 512).astype(np.int32) % rows, ((x / 3.2 * z * k + T * k) * cols).astype(np.int32) % cols]
        c = 0.62 * across(1, 1.0, 0.1) + 0.38 * across(-1 if o.sky == "haze" else 1, 1.0, 0.55)
        c = np.clip((c - 0.34) * 2.1, 0, 1)
        if o.sky == "haze":
            z = np.clip(c * 1.1, 0, 1)[..., None]
            return base + z * (far * (1 - x / o.w)[..., None] + far2 * (x / o.w)[..., None]) * 0.42
        lit = 0.24 + 0.55 * np.exp(-((y - 0.12) / 0.33) ** 2) + 0.5 * glow[..., 0]
        if t is not None:                                                     # light within the clouds, here and there, never all of it at once
            for j in range(3):
                n = max(1, round(secs / (2.9 + 0.8 * j)))
                u = (T * n + j / 3) % 1.0
                g = random.Random(f"{o.seed}in{j}{int(T * n + j / 3) % n}")
                f = math.exp(-((u * secs / n - 0.35) / 0.20) ** 2) * 0.8
                if f > 0.01:
                    lit = lit + f * np.exp(-(((x - g.uniform(0, o.w)) / 0.30) ** 2 + ((y - g.uniform(0.05, 0.5)) / 0.17) ** 2))
        c = c[..., None] ** 1.5
        return base + c * lit[..., None] * (0.62 * far + 42) * 0.95


def _thin(r, step):
    """A closed line without the points that lie closer than step, but with its sharp corners."""
    out = [r[0]]
    for a, b, c in zip(r, r[1:], r[2:]):
        u, v = math.atan2(b[1] - a[1], b[0] - a[0]), math.atan2(c[1] - b[1], c[0] - b[0])
        turn = abs((v - u + math.pi) % TAU - math.pi)
        if math.dist(out[-1], b) > step * (0.45 if turn > 1.1 else 1.0):
            out.append(b)
    return out + [r[0]]


@functools.lru_cache(maxsize=4)
def _clouds(seed):
    """Lumps on lumps, 512 x 1024, that go on at every side."""
    g = np.random.default_rng(seed)
    y, x = np.mgrid[0:512, 0:1024].astype(np.float32)
    out = np.zeros((512, 1024), np.float32)
    for k in range(6):
        n, m = 3 * 2 ** k, 6 * 2 ** k
        q = g.random((n, m)).astype(np.float32)
        a, b = y / 512 * n, x / 1024 * m
        i, j = a.astype(int), b.astype(int)
        a, b = a - i, b - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        at = lambda di, dj: q[(i + di) % n, (j + dj) % m]
        out += 0.5 ** k * ((at(0, 0) * (1 - b) + at(0, 1) * b) * (1 - a) + (at(1, 0) * (1 - b) + at(1, 1) * b) * a)
    return out / 1.97


class Beams(Volt):
    """Letters drawn by lasers: straight beams, over which bright points run; they are thrown from below."""

    def __init__(o, rng, W, H):
        super().__init__(rng, W, H)
        p, g = params.get(), random.Random(f"beams{o.seed}")
        if p.volt_look not in bolts.LOOKS or p.volt_look == "auto":
            o.look = g.choice(["glow"] * 7 + ["dither", "pixel", "ink"])
        if p.volt_color == "auto":
            o.col = g.choice(["green", "green", "red", "red", "pink", "ice", "purple", "orange", "white"])
            o.col2 = {"green": "purple", "red": "ice", "pink": "ice", "ice": "pink", "purple": "green"}.get(o.col, o.col) if g.random() < 0.4 else o.col
        if p.volt_sky not in SKIES or p.volt_sky == "auto":
            o.sky = g.choice(["haze", "haze", "black", "night"])
        o.base = "#05060B" if o.sky != "haze" else "#0A0716"
        o.wide = min(0.0120, max(0.0055, 0.046 * o.high)) if not o.closed else 0.0050
        o.inside = 0.20
        o.bits, z = [], 0.0                                                   # (a short piece, how far along the whole way it is, whose)
        for r, own in zip(o.P, o.own):
            Q = _even(r, 0.012) if not o.closed else _thin(r, 0.004)
            for i in range(0, len(Q) - 1, 4):
                q = Q[i:i + 5]
                n = sum(math.dist(a, b) for a, b in zip(q, q[1:]))
                o.bits.append((q, z, own))
                z += n
        o.long = max(z, 1e-6)
        n = g.choice([3, 4, 5])
        o.from_ = [(o.w * (0.5 + 0.42 * (2 * (i + 0.5) / n - 1)), 1.04) for i in range(n)]

    def at(o, u):
        """The place u (0..1) along the way."""
        u = (u % 1.0) * o.long
        lo, hi = 0, len(o.bits) - 1
        while lo < hi:
            m = (lo + hi + 1) // 2
            lo, hi = (m, hi) if o.bits[m][1] <= u else (lo, m - 1)
        q, z, _own = o.bits[lo]
        for a, b in zip(q, q[1:]):
            d = math.dist(a, b)
            if u - z <= d:
                f = (u - z) / max(d, 1e-9)
                return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            z += d
        return q[-1]

    def bolts(o, t, secs):
        secs = secs or 10.0
        n = len(o.from_)
        k = max(1, round(secs / 6.0))                                         # how often a point runs through its part of the word
        out = []
        pens = [((i + 0.35 + (0.0 if t is None else (t * k) % 1.0) * 1.0) / n) % 1.0 for i in range(n)]
        if t is not None:
            pens = [(i + (t * k + 0.13 * i) % 1.0) / n for i in range(n)]
        for q, z, own in o.bits:
            v = z / o.long
            i = min(n - 1, int(v * n))
            ago = ((pens[i] - v) * n) % 1.0                                   # since the point came by
            glow = math.exp(-4.5 * ago)
            br = 1.0 if t is None else min(1.0, 0.66 + 0.40 * glow)
            wd = o.wide * (1 + 0.55 * glow)
            out.append((q, wd, wd, br, f"s{own}"))
        for i, u in enumerate(pens):
            a, b = o.from_[i], o.at(u)
            m = 18
            out.append(([(a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m) for j in range(m + 1)], o.wide * 0.30, o.wide * 0.42, 0.55, f"b{i}"))
            r = o.wide * 0.75
            out.append(([(b[0] + r * 0.5 * math.cos(TAU * j / 10), b[1] + r * 0.5 * math.sin(TAU * j / 10)) for j in range(12)], r, r, 1.0, f"b{i}"))
            step = 0 if t is None else int(t * max(1, round(secs * 13)))
            out += [(*q, 0.9, f"b{i}") for q in bolts._sparks(random.Random(f"{o.seed}{i}{step}"), b, o.wide * 0.4, 4)]
        return out


_KEPT = {}


def metal_laser(rng, W, H, pal=None):
    return metal_volt(rng, W, H, pal, Beams)


def metal_volt(rng, W, H, pal=None, what=Volt):
    state = (what.__name__, rng.getstate(), W, H, repr(params.get()))
    if _KEPT.get("key") != state:
        _KEPT.update(key=state, made=what(rng, W, H), after=rng.getstate())
    rng.setstate(_KEPT["after"])
    o = _KEPT["made"].turned(anim.TILT.get())
    t, secs = anim.t(), anim.seconds()
    doc = Doc(W, H, o.base)
    L = types.SimpleNamespace(w=o.w, H=H, light=False, calm=True, page=bolts._rgb(o.base), M=np.zeros((8, 8), np.float32), k=1 / 8, balls=[], eyes={})
    if o.sky != "black":
        far = bolts._rgb(bolts.LIGHT[o.col][0])
        L.page = bolts._rgb(o.base) + far * 0.10
    B = [] if params.get().fx_bare == "logo" else o.bolts(t, secs)
    mid = (o.box[0] + o.box[2]) / 2
    halves = [(o.col, B)] if o.col2 == o.col else [(o.col2, [q for q in B if q[0][0][0] > mid]), (o.col, [q for q in B if q[0][0][0] <= mid])]
    if t is not None or anim.QUICK.get() and anim.opencv() is not None:
        z = min(W, H) * 1e-5 * (1 + (t or 0.0))
        doc.layer("Lightning")
        doc.add("Lightning", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill="#FFFFFF"))

        def paint(w, h):
            r = 240
            sky = np.clip(o.back(max(2, round(r * w / h)), r, t, secs), 0, 255).astype(np.uint8)
            a = np.asarray(Image.fromarray(sky).resize((w, h), Image.BICUBIC))
            if o.closed and params.get().fx_bare != "logo":
                k = np.asarray(Image.fromarray((o.fill(w, h) * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(max(1, h / 700)))).astype(np.float32)[..., None] / 255
                a = (a + (bolts._rgb(bolts.LIGHT[o.col][0]) * o.inside + 6 - a) * k).astype(np.uint8)
            for c, Q in halves:
                if Q:
                    a = bolts.lay_frame(a, L, Q, o.look, c, o.seed, t, secs)
            return Image.fromarray(np.ascontiguousarray(a))
        doc.paint = paint
    else:
        if o.sky != "black":
            from .geoart103 import _shapes
            r = 300
            doc.background = _shapes(doc, np.clip(o.back(round(r * W / H), r, None, secs), 0, 255), W, H, 28)
        if o.closed and o.P:
            from .core import mix
            from .overprint import SC, _to_path
            doc.layer("Letters").append(Shape(_to_path([[(int(x * H * SC), int(y * H * SC)) for x, y in P[:-1]] for P in o.P]), fill=mix("#060606", bolts.LIGHT[o.col][0], o.inside), evenodd=True))
        look = np.broadcast_to(L.page, (220, round(220 * o.w), 3)).astype(np.uint8)
        for c, Q in halves:
            if Q:
                bolts.lay(doc, L, Q, o.look, c, o.seed, look, "Lightning letters")
    bolts.tell(W, H, None, o.cover)
    if press.wanted():
        press.over(doc, press.plan(state[1], True), o.cover, [])
    from .geoart import _out
    word = o.word.title()
    tone = bolts.COLORS[o.col] + ("" if o.col == o.col2 else f" And {bolts.COLORS[o.col2]}")
    made = {"glow": "Glowing", "dither": "Dithered", "pixel": "Pixel Art", "ink": "Comic Book", "glitch": "Glitch", "dots": "Halftone", "lines": "Engraved"}.get(o.look, "Electric")
    where = {"clouds": "Storm Clouds", "night": "Dark Night Glow", "black": "Black Background", "haze": "Electric Haze"}[o.sky]
    title = f"{word} Lettering Made Of Lightning Bolts, {tone.title()} {made} Electricity, Heavy Metal Typography, {where}"
    if what is Beams:
        inf = _out("metal_laser", f"{word} Laser Lettering", f"{word} Lettering Drawn By Laser Beams, {tone.title()} {made} Light Show, Neon Typography, {where}", [f"{word} Laser Light Lettering", "Laser Show Typography", "Laser Beam Logo"],
                   f"The word {word}, drawn by laser beams.", ["laser", "laser beam", "light show", "neon", "lettering", "typography", "glow", "beam", "rave", "club", "party", "concert", "electronic", "synthwave", "80s", "light", made.lower()],
                   [bolts.LIGHT[o.col][0], bolts.LIGHT[o.col][1], bolts.LIGHT[o.col2][1]], o.base)
        inf["own_page"] = True
        return doc, inf
    inf = _out("metal_volt", f"{word} Lightning Lettering", title, [f"{word} Electric Lettering", "Lightning Bolt Typography", "Electric Metal Logo"], f"The word {word} in letters that are bolts of lightning.",
               ["lightning", "electric", "electricity", "metal", "lettering", "typography", "bolt", "thunder", "storm", "energy", "power", "voltage", "glow", "neon", "heavy metal", "rock", "spark", "plasma", made.lower()], [bolts.LIGHT[o.col][0], bolts.LIGHT[o.col][1], bolts.LIGHT[o.col2][1]], o.base)
    inf["own_page"] = True
    return doc, inf


METAL = {"metal_volt": "Letters made of lightning", "metal_laser": "Letters drawn by lasers"}
METALS = {"metal_volt": metal_volt, "metal_laser": metal_laser}
