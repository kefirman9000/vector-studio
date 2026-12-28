"""Fractal tunnels that never end (own designs): flowers within flowers, crystals, spirals and lace. The tunnel itself glides slowly and
evenly; what pulses is the light, which runs outwards through it in waves. Drawn as smooth neon, flat pop colours, cut paper lit from
behind, or an ordered dither.

The whole pattern is one small sheet, wrapped round the middle by the logarithm of the distance: it is worked out once, at rest and fully
lit, and every picture of a video only reads it off and mixes the two."""
import math

import numpy as np
import pyclipper

from . import anim, clay, params
from .core import Doc, Shape, luminance, mix, polygon
from .geoart61 import _out, _pixels

TAU = math.tau
def _hsv(h, s, v):
    import colorsys
    return "#%02X%02X%02X" % tuple(round(255 * q) for q in colorsys.hsv_to_rgb(h % 1.0, min(1, max(0, s)), min(1, max(0, v))))


HUES = ["Red", "Orange", "Golden", "Lime", "Green", "Emerald", "Aqua", "Blue", "Indigo", "Violet", "Magenta", "Pink"]


def _colours(rng):
    """Six colours that go together, the dark and the light, all made up for this one design: (name, dark, colours, light)."""
    v, h0 = rng.uniform, rng.random()
    how = rng.choice(["wheel", "wheel", "wheel", "two", "three", "three", "near", "split", "split", "free", "free"])
    if how == "wheel":
        H = [h0 + i / 6 + v(-0.05, 0.05) for i in range(6)]
    elif how == "two":
        a = v(0.38, 0.62)
        H = [h0 + (a if i % 2 else 0) + v(-0.055, 0.055) for i in range(6)]
    elif how == "three":
        H = [h0 + (i % 3) / 3 + v(-0.05, 0.05) for i in range(6)]
    elif how == "near":
        w = v(0.26, 0.46)
        H = [h0 + w * i / 5 + v(-0.02, 0.02) for i in range(6)]
    elif how == "split":
        a, c = v(0.36, 0.46), v(0.54, 0.64)
        H = [h0 + (0, a, c)[i % 3] + v(-0.06, 0.06) for i in range(6)]
    else:
        H = [rng.random() for _ in range(6)]
    rich, pale = v(0.86, 1.0), v(0.1, 0.4)
    C = []
    for i, h in enumerate(H):
        blue = 0.5 + 0.5 * math.cos(TAU * (h - 0.68))                         # (blues and violets are dark by nature: a little less of them)
        C.append(_hsv(h, rich * v(0.88, 1.0) - 0.12 * blue - (pale if rng.random() < 0.12 else 0), v(0.86, 1.0)))
    rng.shuffle(C)
    hd = rng.choice(H) + v(-0.1, 0.1)
    dark = _hsv(hd, v(0.6, 0.95), v(0.03, 0.11))
    hot = _hsv(rng.choice(H), v(0.0, 0.12), 1.0)
    a, c = HUES[round((H[0] % 1.0) * 12) % 12], HUES[round((H[1 if how != "near" else 5] % 1.0) * 12) % 12]
    return (f"{a} And {c}" if a != c else a), dark, C, hot


ORN = ["echo", "eye", "heart", "feather", "scales", "gem", "orb", "door", "rays", "weave", "weave", "burst"]
SAY = {"echo": "Echoing Petals", "eye": "Eyes", "heart": "Hearts", "feather": "Feathers", "scales": "Dragon Scales", "gem": "Gems", "orb": "Pearls", "door": "Archways", "rays": "Sunrays", "sierp": "Triangles Within Triangles", "weave": "Woven Waves", "burst": "Star Bursts"}
_KEPT = {}


def _outline(rng, crystal=False):
    """An outline for a petal nobody has drawn yet: how round, how pointed, how it waves."""
    v = rng.uniform
    if crystal:
        return dict(jag=(v(0.10, 0.24), rng.choice([2, 3, 3, 4]), v(0.03, 0.10)), slim=v(0.6, 1.5), tip=v(0.0, 0.34), sharp=v(3.5, 8))
    q = dict(round=v(1.3, 3.2), belly=v(0.45, 0.9), tip=v(0.0, 0.55), sharp=v(1.6, 5.0))
    if rng.random() < 0.40:
        q["wave"] = (v(0.02, 0.09), rng.choice([2, 3, 4, 5, 7]), rng.random() < 0.5)
    if rng.random() < 0.18:
        q["dent"] = v(0.06, 0.20)                                             # a notch where the tip would be
        q["tip"] = 0
    return q


def _form(o, a):
    """How far out a petal reaches at a (0 its middle, 1 its side): about 1 at the tip, 0 at the side."""
    a = np.clip(a, 0, 1)
    if "jag" in o:
        big, n, small = o["jag"]
        z = lambda q: np.abs((q % 1.0) - 0.5) * 2
        e = (1 - a) ** o["slim"] * (1 - big - o["tip"]) + big * (1 - z(a * n)) * (1 - a) ** 0.6 + small * (1 - z(a * n * 3)) * (1 - a * 0.5) + o["tip"] * np.maximum(0, 1 - a * o["sharp"])
        return np.clip(e, 0, 1)
    e = (1 - o["tip"]) * np.maximum(1 - a ** o["round"], 0) ** o["belly"] + o["tip"] * (1 - a) ** o["sharp"]
    if "wave" in o:
        big, n, sharp = o["wave"]
        c = np.cos(a * n * math.pi)
        e = e * (1 - big + big * (np.abs(c) if sharp else c))
    if "dent" in o:
        e = e - o["dent"] * np.exp(-(a / 0.16) ** 2)
    return np.clip(e, 0, 1)


def _heart(x, y):
    """How far from the edge of a heart of about the size 1, below 0 inside (y down, its point down)."""
    x, y = np.abs(x) * 0.62, 0.56 - y * 0.62
    up = np.hypot(x - 0.25, y - 0.75) - math.sqrt(2) / 4
    c = 0.5 * np.maximum(x + y, 0)
    low = np.sqrt(np.minimum(x ** 2 + (y - 1) ** 2, (x - c) ** 2 + (y - c) ** 2)) * np.sign(x - y)
    return np.where(x + y > 1, up, low) / 0.62


def _ornament(kind, x, y, d, w, q):
    """The light (0..1) inside a petal, and where the second colour is. x across, y out along it (0 its foot, 1 its tip); d: how far
    from its edge; w: half its width, all in lengths of the petal; q: ten numbers 0..1 of its own, which make it one of a kind."""
    two = np.zeros(x.shape, bool)
    pick = lambda i, a, b: a + q[i] * (b - a)
    whole = lambda i, a, b: a + min(int(q[i] * (b - a + 1)), b - a)
    if kind == "echo":
        n = pick(0, 2.4, 7.5)
        u = np.clip(d / (w * 0.95), 0, None) ** pick(1, 0.7, 1.3) * n + pick(2, 0, 0.16) * np.sin(y * pick(3, 6, 26)) * (q[4] > 0.5)
        f = u - np.floor(u)
        two = np.floor(u).astype(int) % whole(5, 2, 3) == 1
        f = f if q[6] < 0.5 else 1 - np.abs(2 * f - 1)
        return pick(7, 0.10, 0.28) + pick(8, 0.40, 0.65) * f, two
    if kind == "weave":                                                       # waves across waves, the same left and right
        X, a, b = np.abs(x) / w, pick(0, 2.0, 9.0), pick(1, 3.0, 16.0)
        p = pick(2, 0, 2.2) * np.sin(b * pick(3, 0.3, 0.8) * y + pick(4, 0, TAU))
        g = np.sin(a * X * math.pi + p) + pick(5, 0.3, 1.0) * np.sin(b * y + pick(6, -3, 3) * X + pick(7, 0, TAU))
        g = g + pick(8, 0, 0.8) * np.sin(pick(9, 4, 14) * np.hypot(X, y - 0.5))
        f = 0.5 + 0.5 * np.sin(g * pick(3, 1.4, 3.4))
        return 0.08 + 0.72 * f, g > pick(5, -0.2, 0.7)
    if kind == "burst":                                                       # a star, its rays broken into rings
        cy = pick(0, 0.36, 0.56)
        r, a = np.hypot(x / w, (y - cy) / pick(1, 0.40, 0.60)), np.arctan2(x / w, (y - cy) / 0.5)
        n = whole(2, 4, 11)
        c = 0.5 + 0.5 * np.cos(a * n + pick(3, 0, 5) * r)
        e = r - pick(4, 0.22, 0.45) - pick(5, 0.15, 0.50) * c ** pick(6, 0.6, 3.0)
        f = (np.abs(e) * pick(7, 3, 9)) % 1.0
        return np.where(e < 0, 0.88 - 0.55 * f, 0.10 + 0.42 * f * np.clip(1.3 - e, 0, 1)), e < 0
    if kind == "sierp":                                                       # triangles within triangles
        N = (8, 16, 16, 32)[whole(0, 0, 3)]
        v = np.clip(1 - y * 0.98, 0.001, 0.999) * N
        r = np.floor(v).astype(int)
        c = (x / (w * pick(1, 1.6, 2.4)) + 0.5 * v / N) * N
        i = np.floor(c).astype(int)
        f = c - i
        m = whole(2, 2, 4)
        if m == 2:
            in_ = (i >= 0) & (i <= r) & ((i & (r - i)) == 0)
        else:                                                                 # (the same with threes and fours: other fractals)
            A, B, ok = np.maximum(i, 0), np.maximum(r - i, 0), np.ones(x.shape, bool)
            for _ in range(4):
                ok &= A % m + B % m < m
                A, B = A // m, B // m
            in_ = (i >= 0) & (i <= r) & ok
        t = 0.30 + 0.55 * np.clip(1 - np.abs(f - 0.5) * 1.2, 0, 1) * (0.5 + 0.5 * (v - r))
        return np.where(in_, t, 0.07), in_ & ((r // whole(3, 2, 6)) % 2 == 0)
    if kind == "rays":
        a = np.arctan2(x, y + pick(0, 0.05, 0.5)) + pick(1, 0, 0.12) * np.sin(y * pick(2, 5, 20)) * (q[3] > 0.4) * np.sign(x)
        n = whole(4, 4, 13)
        f = np.abs(((np.abs(a) / math.atan2(w, 0.6) * n / 2) % 1.0) - 0.5) * 2
        return pick(5, 0.06, 0.18) + 0.62 * f ** pick(6, 0.6, 1.8) * np.clip(y * 1.6, 0.25, 1), f > pick(7, 0.55, 0.88)
    if kind == "feather":
        f = ((y - pick(0, 0.15, 0.62) * (np.abs(x) / w) ** pick(1, 0.8, 1.5)) * pick(2, 5.5, 13)) % 1.0
        leaf = np.abs(x) < w * 0.80 * np.sqrt(np.clip(1 - ((y - 0.52) / 0.44) ** 2, 0, 1)) ** pick(3, 0.7, 1.5)
        rib = np.abs(x) < 0.035 * w + 0.012
        f = f if q[4] < 0.6 else (f > pick(5, 0.3, 0.6)).astype(float)
        return np.where(leaf, np.where(rib, 0.92, 0.25 + 0.6 * f), 0.07 + 0.10 * np.clip(d / w, 0, 1)), leaf
    if kind == "scales":
        s, high, eye = w * pick(0, 0.24, 0.56), pick(1, 0.50, 0.74), pick(2, 0.0, 0.34)
        best, done = np.zeros(x.shape), np.zeros(x.shape, bool)
        j0 = np.floor(y / (s * high))
        for k in (0, 1, 2):                                                   # each lies on the ones further out
            j = j0 - 1 + k
            c = (np.round(x / s - 0.5 * (j % 2)) + 0.5 * (j % 2)) * s
            r = np.hypot(x - c, y - j * s * high) / (s * 0.98)
            on = (r < 0.72) & ~done & (y >= j * s * high - s * 0.2)
            f = 0.80 - 0.72 * (r / 0.72) ** 1.5 if q[3] < 0.6 else 0.25 + 0.5 * ((r * pick(4, 3, 6)) % 1.0)
            best = np.where(on, f, best)
            two |= on & (r < eye)
            done |= on
        return np.clip(np.where(done, best, 0.06), 0.05, 0.85), two
    if kind == "gem":
        cy, n = pick(0, 0.40, 0.56), whole(1, 5, 12)
        a, r = np.arctan2(x / w, (y - cy) / 0.5), np.hypot(x / w, (y - cy) / 0.5)
        f = np.floor((a / TAU + 0.5) * n + 0.5 * (q[2] < 0.5)).astype(int) % n
        t = 0.18 + 0.64 * ((f * whole(3, 2, 4) * 0.618 + q[4]) % 1.0)
        k = math.pi / n
        poly = r * np.cos((a + (0 if q[2] < 0.5 else k)) % (2 * k) - k) if q[5] < 0.6 else r * (1 + 0.25 * np.cos(n * a))
        table = poly < pick(6, 0.26, 0.52)
        rim = (poly < pick(6, 0.26, 0.52) + 0.16) & ~table & (q[7] < 0.5)
        return np.where(table, 0.60 + 0.35 * np.clip((cy - y) * 1.6 - x / w * 0.5, -0.6, 0.8), np.where(rim, np.clip(1.05 - t, 0.1, 0.9), t * (0.75 + 0.3 * np.clip(r, 0, 1)))), table
    # those with one thing in the middle of the petal
    cy, R = pick(9, 0.40, 0.48), min(w * 0.72, 0.36) * pick(8, 0.78, 1.10)
    X, Y = x / R, -(y - cy) / R                                               # (Y down, as on the page when the petal points up)
    back = 0.08 + 0.16 * np.clip(1 - d / (w * 0.5), 0, 1)
    if kind == "heart":
        e = _heart(X * pick(0, 0.88, 1.14), Y)
        f = (-e * pick(1, 1.6, 5.2)) % 1.0
        f = f if q[2] < 0.6 else 1 - np.abs(2 * f - 1)
        g = ((e - 0.16) * pick(3, 1.5, 5)) % 1.0
        return np.where(e < 0, 0.35 + 0.5 * f, np.where(e < 0.16, 0.02, back + pick(4, 0.08, 0.40) * g * np.clip(1 - (e - 0.16) * 1.2, 0, 1))), e < 0
    if kind == "orb":
        r = np.hypot(X, Y)
        z = np.sqrt(np.clip(1 - r * r, 0, 1))
        lit = 0.10 + 0.62 * (z * 0.72 - X * 0.40 - Y * 0.56)
        if q[0] > 0.45:                                                       # a marble with stripes round it
            u = (X * math.cos(q[1] * TAU) + Y * math.sin(q[1] * TAU)) / (0.35 + z) * pick(2, 1.5, 4)
            lit = lit * (0.55 + 0.45 * np.where((u % 1.0) > 0.5, 1, 0.25))
        lit = np.clip(lit + 0.5 * np.clip((z * 0.80 - X * 0.42 - Y * 0.52 - 0.93) / 0.07, 0, 1), 0.03, 1)
        halo = (r * pick(3, 2, 6)) % 1.0
        return np.where(r < 1, lit, np.where(r < 1.12, 0.02, back + 0.30 * np.clip(halo, 0, 1) * np.clip(1.9 - r, 0, 1))), r < 1
    if kind == "door":
        k, top = np.abs(x) / (w * 0.82), pick(0, 0.62, 0.84)
        r = np.where(y < top - w * 0.8, k, np.hypot(x / (w * 0.82), (y - top + w * 0.8) / (w * pick(1, 0.7, 1.3))))
        u = (1 - r) * pick(2, 3.0, 6.0)
        last = pick(3, 1.9, 2.9)
        return np.where(r < 1, np.where(u > last, 0.02 + 0.80 * np.clip(1 - y * pick(4, 1.1, 2.2), 0, 1), 0.18 + 0.52 * (u % 1.0)), back), (r < 1) & (np.floor(u).astype(int) % 2 == 1)
    # an eye, looking straight at you
    wide, big = pick(0, 1.12, 1.42), pick(1, 0.44, 0.62)
    lid = pick(2, 0.56, 0.84) * np.clip(1 - np.abs(X / wide) ** pick(3, 1.5, 2.4), 0, 1)
    in_, r, a = np.abs(Y) < lid, np.hypot(X, Y), np.arctan2(Y, X)
    pupil = np.hypot(X / pick(4, 0.35, 1.0), Y) if q[5] < 0.4 else r          # (some have a slit)
    n = whole(6, 7, 18)
    t = np.where(pupil < big * 0.44, 0.0, np.where(r < big, 0.34 + 0.34 * (0.5 + 0.5 * np.sin(a * n + pick(7, 0, 6) * r)) + 0.3 * (r - 0.24), 0.97))
    t = np.where(np.hypot(X + 0.17, Y + 0.19) < 0.12, 1.0, np.where((r >= big - 0.04) & (r < big + 0.04), 0.05, t))
    e = np.abs(Y) - lid
    return np.where(in_, t, np.where(e < 0.13, 0.03, back + 0.4 * (((e - 0.13) * pick(8, 2, 5)) % 1.0) * np.clip(1.2 - e * 1.6, 0, 1))), in_ & (r < big)


LOOKS = {"neon": "Neon Glow", "pop": "Bold Flat Colors", "paper": "Glowing Paper Cut", "dither": "Dithered Pixel Art"}


def _make(rng, W, H, mode):
    """Everything about one design. Nothing here is taken from a list of ready ones but the kinds of ornament: numbers out of the seed make the rest."""
    v, ch = rng.uniform, rng.choice
    nm, dark, C, hot = _colours(rng)
    look = ch(["neon", "neon", "neon", "pop", "pop", "paper", "paper", "dither"] if mode != "lace" else ["neon", "neon", "neon", "pop", "pop", "dither"])
    cr = mode == "crystal"
    n = {"flower": lambda: rng.randint(5, 14), "crystal": lambda: rng.randint(5, 12), "lace": lambda: rng.randint(6, 14), "spiral": lambda: 0}[mode]()
    of = {"flower": ORN, "crystal": ["sierp", "sierp", "gem", "echo", "rays", "burst", "weave"], "spiral": ["eye", "orb", "gem", "heart", "echo", "scales", "burst", "weave", "sierp"], "lace": ["echo"]}[mode]
    of = rng.sample(sorted(set(of)), min(len(set(of)), rng.randint(3, 8)))
    R, last, lh = [], None, -1
    for i in range(24):
        o = ch([x for x in of if x != last] or of)
        last = o
        a = ch([k for k in range(6) if k != lh])
        b = ch([k for k in range(6) if k not in (a, lh)])
        lh = a
        R.append(dict(front=o, back=ch(["echo", "scales", "rays", "feather", "weave"] if not cr else ["sierp", "gem", "rays", "weave"]), form=_outline(rng, cr), form2=_outline(rng, cr and rng.random() < 0.6), a=a, b=b,
                      c=ch([k for k in range(6) if k not in (a, b)]), low=v(0.46, 0.64), reach=v(0.80, 0.99), wide=v(0.30, 0.48), rows=rng.random() < 0.82, q=[rng.random() for _ in range(10)], q2=[rng.random() for _ in range(10)]))
    while True:                                                               # so many arms one way round and so many the other
        A, B = rng.randint(3, 11), rng.randint(3, 11)
        if 8 <= math.hypot(A, B) <= 13:
            break
    grow = math.exp(TAU / max(n, 5) * v(0.42, 0.66)) if n else 1.5            # how much larger every ring is than the one before
    return dict(mode=mode, nm=nm, dark=dark, C=C, hot=hot, look=look, n=n, zoom=min(1.95, max(1.26, grow)), rings=R, twist=ch([0.5, 0.5, 0.5, 0.0, 1.0]) if mode != "crystal" else ch([0.5, 0.5, 0.0]), skew=v(-0.5, 0.5) if mode == "flower" and rng.random() < 0.5 else 0,
                wave=v(1.2, 2.0), every=v(1.9, 2.8), A=A, B=B, bead=v(0.40, 0.482), stone=v(0.06, 0.17), fold=dict(k=v(0.92, 1.42), sway=v(0.05, 0.20), ph=v(0, TAU), lean=v(0, TAU) if rng.random() < 0.5 else ch([0, math.pi / 4]),
                off=(v(0, 1), v(0, 1)) if rng.random() < 0.45 else (0, 0), deep=rng.randint(4, 7), thick=v(0.018, 0.042), trap=v(1.8, 3.6), hum=v(4, 15), lines=rng.randrange(3), shift=rng.randrange(6), blend=v(0, 0.6)))


# ---------------------------------------------------------------- the patterns: (light at rest, how far from a line, its colour, colour of the line)
def _rings(d, M, S, V):
    """Flowers and crystals: rings of petals, the inner ones over the outer. S counts the rings, V the petals."""
    n = d["n"]
    step, q = TAU / n, d["zoom"]
    b0, near, body, line = np.zeros(S.shape, np.float32), np.full(S.shape, 9.0, np.float32), np.zeros(S.shape, np.int16), np.zeros(S.shape, np.int16)
    todo, base = np.ones(S.shape, bool), np.floor(S).astype(int)
    for up in range(0, 5):
        for back in (False, True):
            J, I = np.nonzero(todo)
            if not len(J):
                break
            k = base[J, I] + 1 + up
            rr = np.exp((S[J, I] - k) * math.log(q))
            a = V[J, I] - k * d["twist"] + (0.5 if back else 0)
            lean = d["skew"] * (rr - 0.8)
            a = (a - lean + 0.5) % 1.0 - 0.5
            kk = k % M
            out = np.zeros(len(J), bool)
            for i in np.unique(kk):
                R = d["rings"][i]
                on = np.nonzero(kk == i)[0]
                if back and not R["rows"]:                                    # (some rings are of one row only)
                    continue
                form, tip = (R["form2"], R["reach"]) if back else (R["form"], 1.0)
                wide = R["wide"] if back else 0.5
                lo = R["low"] * (0.92 if back else 1.0)
                aa = np.abs(a[on]) / wide
                edge = np.where(aa < 1, lo + (tip - lo) * _form(form, aa), lo if not back else 0.0)
                e2, e1 = lo + (tip - lo) * _form(form, np.minimum(aa + 0.02, 1)), lo + (tip - lo) * _form(form, np.maximum(aa - 0.02, 0))
                slope = (e2 - e1) / (0.04 * wide * step) / np.maximum(rr[on], 0.2)
                dist = (edge - rr[on]) / np.sqrt(1 + np.minimum(slope * slope, 60))
                hit = dist > 0
                if not hit.any():
                    continue
                g = on[hit]
                kind, D = R["back"] if back else R["front"], dist[hit]
                A = (a[g] + (lean[g] if kind in ("eye", "orb", "heart") else 0)) * step
                x, y = rr[g] * np.sin(A), rr[g] * np.cos(A)
                foot = lo * 0.80
                L = tip - foot
                w = math.sin(wide * step) * (foot + 0.32 * L) / L
                b, two = _ornament(kind, x / L, (y - foot) / L, D / L, w, R["q2"] if back else R["q"])
                b = b * (0.66 if back else 1.0) * np.clip(0.35 + (y - foot) / L * 1.6, 0.2, 1)       # deeper in it is darker: each ring lies under the one before
                b0[J[g], I[g]], near[J[g], I[g]] = b, D / (0.030 if n <= 8 else 0.024)
                body[J[g], I[g]], line[J[g], I[g]] = np.where(two, R["b"], R["a"]), R["c"]
                out[g] = True
            todo[J[out], I[out]] = False
    return b0, near, body, line


def _lace(d, M, S, V):
    """Circles within circles: every cell is turned inside out over and over (circle inversion), and the lines are what its middle line has become.
    How strongly, how askew and how often differs from design to design, and changes along the way."""
    f = d["fold"]
    x, y = np.abs(2 * ((S + 0.5) % 1.0 - 0.5)), np.abs(2 * ((V + 0.5) % 1.0 - 0.5))      # (a mirror at every side of a cell: it always meets its neighbours)
    k0 = f["k"] + f["sway"] * np.sin(TAU * S / M + f["ph"])
    c, s = math.cos(f["lean"]), math.sin(f["lean"])
    ox, oy = f["off"]
    z, trap, who = np.ones(S.shape, np.float32), np.full(S.shape, 9.0, np.float32), np.zeros(S.shape, np.int16)
    best, mine = np.full(S.shape, 9.0, np.float32), np.zeros(S.shape, np.int16)
    for i in range(f["deep"]):
        if i == 1:
            x, y = x * c - y * s + ox, x * s + y * c + oy
        x, y = 2 * ((x * 0.5 + 0.5) % 1.0) - 1, 2 * ((y * 0.5 + 0.5) % 1.0) - 1
        q = x * x + y * y + 1e-3
        t = q * (1 - f["blend"]) + f["blend"] * np.maximum(np.abs(x), np.abs(y)) ** 2       # round or square, or between
        on = t < trap
        trap, who = np.where(on, t, trap), np.where(on, i, who)
        k = k0 / q
        x, y, z = x * k, y * k, z * k
        if i > 0:
            e = {0: np.abs(y), 1: np.minimum(np.abs(x), np.abs(y)), 2: np.abs(x) if i % 2 else np.abs(y)}[f["lines"]] / z / (f["thick"] * 0.80 ** i)
            on = e < best
            best, mine = np.where(on, e, best), np.where(on, i, mine)
    r = np.sqrt(trap)
    b = np.clip(0.14 + 0.80 * np.exp(-f["trap"] * r) + 0.13 * np.sin(f["hum"] * r), 0.04, 0.92)
    return b.astype(np.float32), best.astype(np.float32), ((who + f["shift"]) % 6).astype(np.int16), ((mine + 3 + f["shift"]) % 6).astype(np.int16)


def _arms(d, C_, U, V):
    """Beads on two sets of spiral arms. U, V: places on the sheet, a bead at every whole number; C_: (x, y, how many) says which is which."""
    i, j = np.floor(U).astype(int), np.floor(V).astype(int)
    u, v = U - i - 0.5, V - j - 0.5
    h = math.hypot(d["A"], d["B"])
    x, y = -(u * d["B"] + v * d["A"]) / h, (u * d["A"] - v * d["B"]) / h      # y points away from the middle of the page
    r = np.hypot(u, v)
    which = (i * C_[0] + j * C_[1]) % C_[2]
    b0, near, body, line = np.zeros(U.shape, np.float32), np.zeros(U.shape, np.float32), np.zeros(U.shape, np.int16), np.zeros(U.shape, np.int16)
    R0, st = d["bead"], d["stone"]
    for k in range(C_[2]):
        R, on = d["rings"][k], which == k
        rr = r[on]
        b, two = _ornament(R["front"], x[on] * 1.06, y[on] * 1.06 + 0.44, np.maximum(R0 - rr, 0), R0 * 1.08, R["q"])
        gap = rr > R0
        # between the beads: a small bright stone in every gap
        cu, cv = np.abs(u[on]) - 0.5, np.abs(v[on]) - 0.5
        g = np.hypot(cu, cv)
        b0[on] = np.where(gap, np.where(g < st, 0.75 - 0.42 * g / st, 0.05), b * (1.0 - 0.35 * np.clip(rr / R0, 0, 1) ** 3))
        near[on] = np.where(gap, np.minimum(rr - R0, np.abs(g - st)), R0 - rr) / 0.030
        body[on], line[on] = np.where(gap, R["c"] * 0 + (k % 2), np.where(two, R["b"], R["a"])), R["c"] if C_[2] < 4 else k % len(d["C"])
    return b0, near, body, line


# ---------------------------------------------------------------- the sheet
class Sheet:
    def __init__(s, d, fine, secs):
        """fine: how many pixels the farthest corner of the page lies from the middle, times how finely it is to be drawn."""
        s.d = d
        s.sets = 1 if anim.t() is None else min(5, _beats(d))                  # so many sets of colours take turns
        mode = d["mode"]
        if mode == "spiral":
            s.size = TAU / math.hypot(d["A"], d["B"])                         # one bead, in lengths of the logarithm
            for z in (4, 3, 5, 6):                                            # a colouring that meets itself once round
                ok = [(x, y) for x in range(1, z) for y in range(1, z) if (x * d["B"] + y * d["A"]) % z == 0 and math.gcd(math.gcd(x, y), z) == 1]
                if ok:
                    s.C = ok[0] + (z,)
                    break
            else:
                s.C = (1, 1, 1)
            far = max(1, round(secs / d["every"] * 0.42 / s.size))
            q = [(abs(p - far * d["A"] / math.hypot(d["A"], d["B"])) + abs(r + far * d["B"] / math.hypot(d["A"], d["B"])), p, r) for p in range(-1, far + 8) for r in range(-far - 8, 2)
                 if (p * s.C[0] + r * s.C[1]) % s.C[2] == 0 and (p, r) != (0, 0)]
            s.go = min(q)[1:]                                                 # one round of the video moves it by so many beads
            s.M = s.N = s.C[2]
            hu = hv = s.C[2] * s.size
        else:
            s.M = max(4, 2 * round(secs / d["every"] / 2)) if mode != "lace" else max(3, round(secs / d["every"] / 1.4))
            s.step = TAU / d["n"]
            s.ln = math.log(d["zoom"]) if mode != "lace" else s.step
            hu, hv = s.M * s.ln, s.step
        s.levels, s.fine = [], fine
        k = 1.0
        while True:
            a, b = max(8, round(hu * fine * k)), max(8, round(hv * fine * k))
            s.levels.append(s._draw(a, b, k))
            k /= 2
            if fine * k < 10 or len(s.levels) > 7:
                break

    def _draw(s, a, b, k):
        """The sheet a x b. For smooth looks, for every set of colours two pictures (at rest, lit); else (rest, lit, the ramp at rest, the ramp lit)."""
        d, sub = s.d, 2 if s.d["look"] != "dither" else 1
        if sub == 2 and k < 1:                                                # from the finer one
            return [tuple(_half(x, a, b) for x in q) for q in s.levels[-1]]
        out, K = [], len(d["C"])
        if sub == 2:                                                          # all there can be: light 0..95, distance 0..127, the two colours
            B, F, Q, L = np.meshgrid(np.arange(96) / 95, (np.arange(128) / 127) ** 2 * 16, np.arange(K), np.arange(K), indexing="ij")
            table = [[(q * 255).round().astype(np.uint8).reshape(-1, 3) for q in _light(d, B, F, (Q + w) % K, (L + 2 * w) % K)] for w in range(s.sets)]
        for part in range(0, a * sub, 512):                                   # a strip at a time
            U = (np.arange(part, min(a * sub, part + 512)) + 0.5) / (a * sub)
            U, V = np.broadcast_arrays((U[:, None] * s.M).astype(np.float32), (((np.arange(b * sub) + 0.5) / (b * sub))[None] * (s.M if d["mode"] == "spiral" else 1.0)).astype(np.float32))
            P = _arms(d, s.C, U, V) if d["mode"] == "spiral" else (_lace if d["mode"] == "lace" else _rings)(d, s.M, U, V)
            if sub == 1:
                out.append(_light(d, *P))
                continue
            I = ((np.clip(P[0], 0, 1) * 95).round().astype(np.int32) * 128 + (np.sqrt(np.clip(P[1], 0, 16) / 16) * 127).round().astype(np.int32)) * (K * K) + P[2] * K + P[3]
            four = [I[0::2, 0::2], I[1::2, 0::2], I[0::2, 1::2], I[1::2, 1::2]]
            row = []
            for pair in table:
                for t in pair:
                    q = t[four[0]].astype(np.uint16)
                    for z in four[1:]:
                        q += t[z]
                    row.append((q // 4).astype(np.uint8))
            out.append(row)
        out = [np.concatenate(q) for q in zip(*out)]
        return out if sub == 1 else [tuple(out[i:i + 2]) for i in range(0, len(out), 2)]

    def shift(s, T):
        return (T * s.go[0] / s.M, T * s.go[1] / s.M) if s.d["mode"] == "spiral" else (T, 0.0)

    def places(s, r, ang, T):
        """Where on the sheet (0..1 both ways) each place of the page lies just now."""
        L = np.log(r)
        if s.d["mode"] == "spiral":
            A, B, c = s.d["A"], s.d["B"], 1 / TAU
            u, v = (L * A - ang * B) * c, (-L * B - ang * A) * c              # (the sheet turned so that once round is a whole number of beads)
            return (u - T * s.go[0]) / s.M, (v - T * s.go[1]) / s.M
        return (L / s.ln - T * s.M) / s.M, ang / s.step


def _half(x, a, b):
    try:
        import cv2
        return cv2.resize(x, (b, a), interpolation=cv2.INTER_AREA)
    except ImportError:
        from PIL import Image
        return np.asarray(Image.fromarray(x).resize((b, a), Image.BOX))


def _rgb(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def _tones(d):
    """For each colour what it is in the dark and in the light: (colours, 5 steps, rgb)."""
    k, h = d["dark"], d["hot"]
    return np.array([[_rgb(q) for q in (k, mix(c, k, 0.62), c, mix(c, h, 0.45), h)] for c in d["C"]])


def _tint(T, i, v):
    v = np.clip(v, 0, 1) * 4
    j = np.minimum(v.astype(int), 3)
    f = (v - j)[..., None]
    return T[i, j] * (1 - f) + T[i, j + 1] * f


def _light(d, b, near, body, line):
    """The pattern at rest and with the wave of light on it, in the look of this design."""
    look, T = d["look"], _tones(d)
    if look == "dither":
        g0, g1 = np.exp(-near / 1.1) * 0.55, np.exp(-near / 3.0) * 1.0
        v0, v1 = b * 0.58, b * 1.25
        z0, z1 = np.where(near < 0.55, 0.60, g0), np.where(near < 0.8, 1.0, g1)
        return np.maximum(v0, z0).astype(np.float32), np.maximum(v1, z1).astype(np.float32), np.where(z0 > v0, line, body), np.where(z1 > v1, line, body)
    if look == "pop":                                                         # flat steps of colour between black lines, which light up
        q = np.array([0.17, 0.30, 0.42, 0.54])[np.clip((b * 4.4).astype(int), 0, 3)]
        w = np.array([0.48, 0.62, 0.80, 1.0])[np.clip((b * 4.4).astype(int), 0, 3)]
        p0, p1 = _tint(T, body, q), _tint(T, body, w)
        rim = near < 1.0
        rest = np.where(rim[..., None], T[0, 0], np.where((near < 2.3)[..., None], _tint(T, line, np.full(b.shape, 0.36)), p0))
        lit = np.where(rim[..., None], _tint(T, line, np.full(b.shape, 0.62)), np.where((near < 2.3)[..., None], _tint(T, line, np.full(b.shape, 0.88)), p1))
        return rest, lit
    if look == "paper":                                                       # sheets of paper, the light behind them
        hole = b > 0.42
        sheet = _tint(T, line, 0.36 - 0.22 * np.exp(-near / 7.0) + 0.16 * (near < 0.8))
        fall = np.clip(0.55 + near / 14, 0, 1)
        rest = np.where(hole[..., None], _tint(T, body, 0.08 + 0.24 * b), sheet * fall[..., None])
        halo = np.clip((b - 0.12) / 0.30, 0, 1) ** 2 * 0.5
        lit = np.where(hole[..., None], _tint(T, body, 0.62 + 0.42 * b), sheet * fall[..., None] * 1.18 + T[body, 2] * halo[..., None] + T[line, 3] * (np.exp(-near / 1.6) * 0.75)[..., None])
        return rest, np.clip(lit, 0, 1)
    p0, p1 = _tint(T, body, b * 0.42), _tint(T, body, b * 1.15)
    c = T[line, 2]
    rest = p0 + c * (np.exp(-near / 0.75) * 0.62 + np.exp(-near / 3.6) * 0.12)[..., None]
    core = np.exp(-(near / 1.0) ** 2)
    lit = p1 + c * (np.exp(-near / 3.4) * 1.0 + 0.10)[..., None] + (0.9 * core)[..., None]
    return np.clip(rest, 0, 1), np.clip(lit, 0, 1)


# ---------------------------------------------------------------- the page
def _sheet(d, fine):
    key = (id(d), round(fine), anim.seconds() if anim.t() is not None else 0)
    if _KEPT.get("sheet", (None,))[0] != key:
        _KEPT["sheet"] = key, Sheet(d, fine, anim.seconds() if anim.t() is not None else 9.0)
    return _KEPT["sheet"][1]


def _page(d, w, h):
    """What does not change from picture to picture, for a page of w x h pixels: how far each place lies from the middle, and which way."""
    key = (id(d), w, h)
    if _KEPT.get("page", (None,))[0] != key:
        m = min(w, h) / 2
        X, Y = np.meshgrid((np.arange(w, dtype=np.float32) + 0.5 - w / 2) / m, (np.arange(h, dtype=np.float32) + 0.5 - h / 2) / m)
        r = np.maximum(np.hypot(X, Y), 0.004).astype(np.float32)
        _KEPT["page"] = key, (r, np.arctan2(X, -Y).astype(np.float32))
    return _KEPT["page"][1]


def _beats(d):
    return max(2, anim.per_loop(2.2))


def _wave(d, r, T):
    """The light: (how much of it there is at each place, the number of the wave that came by last, how far its colours have come through, the
    spark at the middle). The waves have a quick front, run outwards and die away behind it; every one leaves other colours."""
    beats = _beats(d)
    ph = np.log(r / 0.04) / d["wave"] / 1.25 - beats * T - 0.42
    k = np.floor(ph)
    behind = 1 - (ph - k)                                                     # 0 at a front, 1 just ahead of the next
    p = np.exp(-behind / 0.17) * np.clip(behind / 0.10, 0, 1) ** 1.5 * 1.35
    return np.clip(p * 1.06, 0, 1), (-k).astype(int) % beats, np.clip(behind / 0.09, 0, 1), math.exp(-((beats * T + 0.42) % 1.0) / 0.22)


def _deep(r):
    return 0.10 + 0.90 * np.clip((r - 0.028) / 0.20, 0, 1) ** 0.85


FINE = 8192


class View:
    """The page as it is read off a sheet: everything that stays the same all through a video is worked out here."""

    def __init__(v, d, s, w, h):
        v.d, v.s, v.w, v.h = d, s, w, h
        r, ang = _page(d, w, h)
        m = min(w, h) / 2
        v.far = float(r.max()) * 1.001
        v.scale = np.exp(np.linspace(math.log(0.004), math.log(v.far), FINE))                  # all that hangs on the distance alone is looked up
        v.bin = np.clip((np.log(r) - math.log(0.004)) / (math.log(v.far) - math.log(0.004)) * (FINE - 1) + 0.5, 0, FINE - 1).astype(np.uint16)
        a, b = s.places(r, ang, 0.0)
        lev = np.clip(np.ceil(np.log2(np.maximum(s.fine / (r * m), 1)) - 0.35), 0, len(s.levels) - 1).astype(np.uint8)
        v.parts = []
        for k in np.unique(lev):
            on = lev == k
            J, I = np.nonzero(on.any(1))[0], np.nonzero(on.any(0))[0]
            sl = np.s_[J[0]:J[-1] + 1, I[0]:I[-1] + 1]
            v.parts.append((int(k), sl, on[sl], (a[sl] % 1.0).astype(np.float32), (b[sl] % 1.0).astype(np.float32), v.bin[sl]))
        v.deep = np.take(_deep(v.scale).astype(np.float32), v.bin)
        v.atlas = {}

    def pictures(v, k):
        """The sheets of one fineness, all their colours side by side, with a rim so that they join: (at rest, lit)."""
        if k not in v.atlas:
            v.atlas[k] = [np.ascontiguousarray(np.concatenate([np.pad(q[j], ((1, 2), (1, 2), (0, 0)), mode="wrap") for q in v.s.levels[k]], 1)) for j in (0, 1)]
        return v.atlas[k]

    def read(v, T, p, which, need=None):
        """The page in the colours which (a number for every distance), between rest and light by p. need: where it is wanted at all."""
        import cv2
        out = np.zeros((v.h, v.w, 3), np.uint8)
        du, dv = v.s.shift(T)
        P = p.astype(np.float32)
        for k, sl, on, a, b, bins in v.parts:
            if need is not None:
                rows = np.nonzero(np.take(need, bins).any(1))[0]
                if not len(rows):
                    continue
                z = np.s_[rows[0]:rows[-1] + 1]
                sl = np.s_[sl[0].start + rows[0]:sl[0].start + rows[-1] + 1, sl[1]]
                on, a, b, bins = on[z], a[z], b[z], bins[z]
            q = v.s.levels[k][0][0].shape
            y, x = a - np.float32(du % 1.0), b - np.float32(dv % 1.0)
            y += y < 0
            x += x < 0
            y *= q[0]
            y += np.float32(0.5)
            x *= q[1]
            x += np.take((which * (q[1] + 3) + 0.5).astype(np.float32), bins)
            rest, lit = (cv2.remap(A, x, y, cv2.INTER_LINEAR) for A in v.pictures(k))
            t = np.take(P, bins)
            got = cv2.blendLinear(rest, lit, 1 - t, t)
            if on.all():
                out[sl] = got
            else:
                here = np.ascontiguousarray(out[sl])
                cv2.copyTo(got, on.astype(np.uint8), here)
                out[sl] = here
        return out

    def plain(v, T, p, which):
        """The same without OpenCV (on the phone)."""
        out = np.zeros((v.h, v.w, 3), np.uint8)
        du, dv = v.s.shift(T)
        for k, sl, on, a, b, bins in v.parts:
            n = v.s.levels[k][0][0].shape
            bins = bins[on]
            y, x, t, w = ((a[on] - du) % 1.0) * n[0] - 0.5, ((b[on] - dv) % 1.0) * n[1] - 0.5, p[bins][:, None], which[bins]
            i, j = np.floor(x).astype(int), np.floor(y).astype(int)
            f, g = (x - i)[:, None], (y - j)[:, None]
            i0, i1, j0, j1 = i % n[1], (i + 1) % n[1], j % n[0], (j + 1) % n[0]
            got = np.zeros((len(i), 3), np.float32)
            for q in np.unique(w):
                z = w == q
                for A, c in zip(v.s.levels[k][q], (1 - t[z], t[z])):
                    got[z] += c * ((A[j0[z], i0[z]] * (1 - f[z]) + A[j0[z], i1[z]] * f[z]) * (1 - g[z]) + (A[j1[z], i0[z]] * (1 - f[z]) + A[j1[z], i1[z]] * f[z]) * g[z])
            out[sl][on] = got.astype(np.uint8)
        return out


def _smooth(d, w, h):
    """The page in its smooth colours, w x h."""
    T = anim.t() or 0.0
    s = _sheet(d, min(1500, math.hypot(w, h) / 2))
    if _KEPT.get("view", (None,))[0] != (id(s), w, h):
        _KEPT["view"] = (id(s), w, h), View(d, s, w, h)
    v = _KEPT["view"][1]
    p, now, come, u = _wave(d, v.scale, T)
    old = (now - 1) % _beats(d) % s.sets
    now = now % s.sets
    try:
        import cv2
    except ImportError:
        out = v.plain(T, p, np.where(come > 0.5, now, old))
        a = out * v.deep[..., None] + _rgb(d["dark"]) * 255 * (1 - v.deep[..., None])
        cv2 = None
    else:
        out = v.read(T, p, now)
        if s.sets > 1:                                                        # at the front of a wave the colours that were there go over into the new
            before = v.read(T, p, old, come < 1)
            t = np.take(come.astype(np.float32), v.bin)
            out = cv2.blendLinear(before, out, 1 - t, t)
        a = cv2.blendLinear(out, np.full_like(out, 1) * (_rgb(d["dark"]) * 255).round().astype(np.uint8), v.deep, 1 - v.deep)
    spark = np.exp(-(v.scale / (0.045 + 0.10 * u)) ** 2) * (0.75 + 0.25 * u) + 0.55 * u * np.exp(-v.scale / 0.16)
    n = int(min(w, h) * 0.45)                                                 # (the spark reaches no farther than this)
    y0, x0 = max(0, h // 2 - n), max(0, w // 2 - n)
    z = np.s_[y0:h - y0, x0:w - x0]
    t = np.take(np.clip(spark * np.clip((0.88 - v.scale) / 0.3, 0, 1), 0, 1).astype(np.float32), v.bin[z])[..., None]
    a = a.copy()
    a[z] = (a[z] * (1 - t) + _rgb(d["hot"]) * 255 * t).astype(np.uint8)
    if anim.t() is None:                                                      # a picture that stands still is not left in the dark
        q = a.astype(np.float32) / 255
        q = 1 - (1 - q) ** 1.30
        g = q.mean(2, keepdims=True)
        a = (np.clip(g + (q - g) * 1.22, 0, 1) * 255).astype(np.uint8)
    return a


def _dots(d, cols, rows):
    """The page in dithered pixels: (numbers, colours)."""
    T = anim.t() or 0.0
    r, ang = _page(d, cols, rows)
    s = _sheet(d, math.hypot(cols, rows) / 2 * 1.5)
    V0, V1, I0, I1 = s.levels[0]
    u, v = s.places(r, ang, T)
    a, b = V0.shape
    y, x = ((u % 1.0) * a).astype(int) % a, ((v % 1.0) * b).astype(int) % b
    p, now, come, uu = _wave(d, r, T)
    val = V0[y, x] * (1 - p) + V1[y, x] * p
    ramp = np.where(p > 0.4, I1[y, x], I0[y, x])
    if anim.t() is not None:                                                  # every wave leaves other colours
        turn = np.where(come > 0.5, now, (now - 1) % _beats(d)) % min(5, _beats(d))
        ramp = (ramp + turn) % len(d["C"])
    else:
        val = val * 1.25
    val = val * _deep(r)
    val = np.maximum(val, np.exp(-(r / (0.045 + 0.08 * uu)) ** 2) + 0.5 * uu * np.exp(-r / 0.14))
    cl, C = [d["dark"], d["hot"]], d["C"]
    table = np.zeros((len(C), 5), int)
    for i, c in enumerate(C):
        table[i] = [0, len(cl), len(cl) + 1, len(cl) + 2, 1]
        cl += [mix(c, d["dark"], 0.62), c, mix(c, d["hot"], 0.5 if luminance(c) < 0.6 else 0.62)]
    z = np.clip(np.floor(np.clip(val, 0, 1) * 4 + clay.screen(rows, cols) * 0.998), 0, 4).astype(int)
    return table[ramp, z], cl


def _shapes(doc, img, W, H, many):
    """A smooth picture as flat shapes: its colours brought down to so many, and every colour cut out along smooth lines, over those before."""
    from PIL import Image

    from .geoart63 import _loops
    from .overprint import SC, _to_path
    h, w = img.shape[:2]
    q = Image.fromarray(img.astype(np.uint8)).quantize(many, Image.Quantize.MEDIANCUT, kmeans=1, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:many * 3]).reshape(-1, 3)
    I = np.asarray(q)
    lum = pal @ np.array([0.3, 0.59, 0.11])
    order = [k for k in np.argsort(lum) if (I == k).any()]
    rank = np.zeros(len(pal), int)
    rank[order] = range(len(order))
    I = rank[I].astype(np.float32)
    k = W / w
    out = []
    for i, c in enumerate(order[1:], 1):                                      # everything at least this bright, over what is darker: no gaps
        f = (I >= i).astype(np.float32)
        f = (f + np.roll(f, 1, 0) + np.roll(f, -1, 0) + np.roll(f, 1, 1) + np.roll(f, -1, 1)) / 5
        L = [[(int(x * k * SC), int(y * k * SC)) for x, y in ring] for ring in _loops(f, 0.5)]
        L = [q for q in pyclipper.CleanPolygons(L, 0.30 * k * SC) if len(q) > 2 and abs(pyclipper.Area(q)) > 2.5 * (k * SC) ** 2]
        if L:
            out.append((c, L))
    for c, L in out:
        doc.add("Tunnel", Shape(_to_path(L), fill="#%02X%02X%02X" % tuple(int(v) for v in pal[c]), evenodd=True))
    return "#%02X%02X%02X" % tuple(int(v) for v in pal[order[0]])


def _tunnel(mode, key):
    def make(rng, W, H, pal=None):
        state = (key, rng.getstate(), W, H, repr(params.get()))
        if _KEPT.get("key") != state:
            _KEPT.clear()
            _KEPT.update(d=_make(rng, W, H, rng.choice(mode)), after=rng.getstate(), key=state)
        d = _KEPT["d"]
        rng.setstate(_KEPT["after"])
        live = anim.t() is not None or anim.QUICK.get()
        doc = Doc(W, H, d["dark"])
        m = min(W, H)
        if d["look"] == "dither":
            px = m / 270
            I, cl = _dots(d, math.ceil(W / px - 1e-6), math.ceil(H / px - 1e-6))
            if live:
                clay.show(doc, I, cl, px)
            else:
                _pixels(doc, "Pixels", I, px, [None] + cl[1:], W, H)
        elif live:
            z = m * 1e-4 * (1 + (anim.t() or 0.0))
            doc.add("Tunnel", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=d["dark"]))
            t = anim.t()

            def paint(w, h):
                from PIL import Image
                k = min(1.0, 1440 / min(w, h))
                tok = anim._T.set(t)
                try:
                    im = Image.fromarray(_smooth(d, round(w * k), round(h * k)))
                finally:
                    anim._T.reset(tok)
                return im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)
            doc.paint = paint
        else:
            k = 620 / m
            doc.background = _shapes(doc, _smooth(d, round(W * k), round(H * k)), W, H, 26 if d["look"] == "neon" else 20)
        R = [SAY[o] for o in dict.fromkeys(q["front"] for q in d["rings"][:4])]
        R = R if len(R) > 1 else R + ["Glowing Rings"]
        what = {"flower": f"Fractal Mandala Tunnel With {R[0]} And {R[-1]}", "crystal": "Fractal Crystal Star Tunnel With Triangles Within Triangles", "spiral": f"Hypnotic Spiral Tunnel Of {R[0]} And {R[-1]}", "lace": "Kaleidoscope Fractal Lace Tunnel"}[d["mode"]]
        title = f"Pulsing {what}, {d['nm']} Colors, {LOOKS[d['look']]}, Trippy Psychedelic Background"
        short = {"flower": "Fractal Flower Tunnel", "crystal": "Fractal Crystal Tunnel", "spiral": "Spiral Bead Tunnel", "lace": "Fractal Lace Tunnel"}[d["mode"]]
        inf = _out(key, short, title, ["Endless Fractal Tunnel", "Trippy Light Pulse", "Psychedelic Fractal"], "A fractal pattern that runs into the depth without end, with a wave of light going through it.",
                   ["fractal", {"flower": "mandala", "crystal": "crystal", "spiral": "spiral", "lace": "kaleidoscope"}[d["mode"]], "tunnel", "psychedelic", "trippy", "infinite", "zoom", "symmetry", "rave", "hypnotic", "light", "pulse",
                    {"neon": "neon", "pop": "flat", "paper": "paper cut", "dither": "dither"}[d["look"]], "sacred geometry", d["nm"].lower()], d["C"][:3], d["dark"])
        inf["own_page"] = True
        return doc, inf
    return make


STYLES = {"fractal_tunnel": "Fractal flower & crystal tunnel (light pulse)", "fractal_spiral": "Fractal spiral tunnel (light pulse)", "fractal_lace": "Fractal lace tunnel (light pulse)"}
GENERATORS = {"fractal_tunnel": _tunnel(["flower", "flower", "crystal"], "fractal_tunnel"), "fractal_spiral": _tunnel(["spiral"], "fractal_spiral"), "fractal_lace": _tunnel(["lace"], "fractal_lace")}
