"""A flight into a fractal without end (own design): a cube with holes, made of smaller cubes with the same holes, and so on. We look at its front corner,
and come closer and closer: the small cube at the corner grows until it is the large one. Or a flat pattern that holds itself: spirals, triangles, squares,
snowflakes, stars. Dithered with square grain, or in smooth colours; light and rainbows run through all of them."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image

from . import anim, params, picks, press
from .core import Doc, Shape, mix, polygon
from .geoart import _page
from .geoart50 import SHADE, Kit, _area, _grow, _union, paint
from .geoart61 import _out, _pixels
from .overprint import SC
from .retro3d import BAYER, seal

C30 = math.cos(math.pi / 6)
SHAPES = {"auto": "Random", "sponge": "Hollow cube", "windows": "Cube of windows", "lace": "Lace cube", "checker": "Checkered cube", "towers": "Triangle of towers", "random": "A new cube every time",
          "bolt": "Lightning spirals", "swirl": "Curling spirals", "fern": "Frost ferns", "tri": "Triangles in triangles", "tiles": "Squares in squares", "snow": "Snowflakes in snowflakes", "star": "Stars in stars", "doyle": "Spirals of circles"}
LOOKS = {"auto": "Random", "dither": "Dithered", "smooth": "Smooth colors", "bands": "Flat colors"}
SPEEDS = {"auto": "Normal", "slow": "Slow", "fast": "Fast"}
COLORS = {"auto": "Random", "own": "Stay as they are", "pulse": "Pulses of light", "rainbow": "Running rainbow", "trip": "Bright rainbow pulses", "inside": "Rainbow glow from inside", "turn": "Colors slowly turn"}
PULSES = {"auto": "Normal", "soft": "Soft", "strong": "Strong"}
WAYS = {"auto": "Into it", "out": "Out of it"}
TURNS = {"auto": "None", "left": "To the left", "right": "To the right"}
NAMES = {"sponge": "Hollow Cube", "windows": "Cube Of Windows", "lace": "Lace Cube", "random": "Carved Cube", "checker": "Checkered Cube", "towers": "Cube Tower Triangle",
         "bolt": "Lightning Spiral", "swirl": "Curling Spiral", "fern": "Frost Fern", "tri": "Nested Triangle", "tiles": "Nested Square", "snow": "Snowflake", "star": "Nested Star", "doyle": "Circle Spiral"}


def _gone(rng, shape):
    """(b, cells that are missing): the cube is b x b x b smaller ones."""
    if shape == "sponge":
        return 3, frozenset((x, y, z) for x in range(3) for y in range(3) for z in range(3) if (x == 1) + (y == 1) + (z == 1) >= 2)
    if shape == "windows":                                                    # four by four, a cross of beams between the holes
        return 4, frozenset((x, y, z) for x in range(4) for y in range(4) for z in range(4) if sum(q in (1, 2) for q in (x, y, z)) >= 2)
    if shape == "lace":                                                       # holes on the slant
        return 4, frozenset((x, y, z) for x in range(4) for y in range(4) for z in range(4) if sorted((x, y, z))[1:] in ([1, 3], [2, 2], [0, 3], [1, 1], [0, 0]) and (x, y, z) != (3, 3, 3))
    if shape == "checker":
        return 3, frozenset((x, y, z) for x in range(3) for y in range(3) for z in range(3) if (x + y + z) % 2)
    if shape == "towers":                                                     # a pyramid of pyramids, all of cubes
        return 2, frozenset((x, y, z) for x in range(2) for y in range(2) for z in range(2) if (x + y + z) % 2 == 0)
    b = rng.choice([3, 3, 4, 4])                                              # the same seen from all three sides
    kin = {}
    for x in range(b):
        for y in range(b):
            for z in range(b):
                kin.setdefault(min((x, y, z), (y, z, x), (z, x, y)), set()).update(((x, y, z), (y, z, x), (z, x, y)))
    edge = lambda k: sum(q == b - 1 for q in k)
    face, deep = [k for k in kin if edge(k) == 1], [k for k in kin if edge(k) == 0]      # the edges stay whole: with nicks in them it would be a heap of crumbs
    out = set()
    for k in rng.sample(face, rng.choice([1, 2, 2, 3] if b == 3 else [2, 3, 4, 5])) + [k for k in deep if rng.random() < 0.7]:
        out |= kin[k]
    return b, frozenset(out)


LEVELS = {2: 8, 3: 5, 4: 4}                                                    # so many sizes of holes, one within the other


@lru_cache(maxsize=16)
def _seen(b, gone, levels):
    """What is seen at every little triangle of the three outer faces: (way it faces, how deep it lies in cells; -1: nothing there). The cube goes on
    behind the page without end, so nothing changes at its rim when the next cube takes its place."""
    one = np.ones((b, b, b), bool)
    for q in gone:
        one[tuple(b - 1 - v for v in q)] = False                              # counted from the corner that we look at
    n = b ** levels
    half_ = (levels + 2) // 2                                                 # looked up in two steps: where in the small blocks, and which of them
    low = one
    for _ in range(half_ - 1):
        low = np.kron(low, one)
    high = one
    while len(high) * len(low) < 2 * n + 2:
        high = np.kron(high, one)
    small, q = len(low), np.arange(2 * n + 2)
    lo, hi = q % small, q // small
    low, high = low.ravel(), high.ravel()
    blocks = round(len(high) ** (1 / 3))
    stop = int(0.66 * n) + 1                                                  # (deeper in it is dark anyway)
    way, deep = np.full((3, n, n, 2), 3, np.int8), np.full((3, n, n, 2), -1, np.int16)
    I, J = np.mgrid[0:n, 0:n]
    ax, o1, o2 = 0, 1, 2
    for half in (0, 1):
        first, second = (o1, o2) if half == 0 else (o2, o1)
        p = np.zeros((3, n * n), np.int32)
        p[o1], p[o2] = n - 1 - I.ravel(), n - 1 - J.ravel()
        left, side = np.arange(n * n), ax
        Wy, D = way[ax, :, :, half].ravel(), deep[ax, :, :, half].ravel()
        for k in range(3 * stop):
            hit = low[(lo[p[0]] * small + lo[p[1]]) * small + lo[p[2]]] & high[(hi[p[0]] * blocks + hi[p[1]]) * blocks + hi[p[2]]]
            Wy[left[hit]], D[left[hit]] = side, p[side][hit]
            left, p = left[~hit], p[:, ~hit]
            side = (second, first, ax)[k % 3]
            p[side] += 1
            ok = p[side] < 2 * n
            if k % 12 == 0:
                ok &= p.min(0) < stop
            left, p = left[ok], p[:, ok]
            if not len(left):
                break
        way[ax, :, :, half], deep[ax, :, :, half] = Wy.reshape(n, n), D.reshape(n, n)
    other = np.array([1, 2, 0, 3], np.int8)                                   # the three sides of the cube are alike
    way[1], deep[1] = other[way[0].transpose(1, 0, 2)[..., ::-1]], deep[0].transpose(1, 0, 2)[..., ::-1]
    way[2], deep[2] = other[other[way[0]]], deep[0]
    return way, deep


def _make(rng, W, H):
    v, ch = rng.uniform, rng.choice
    P = params.get()
    shape = ch(["sponge", "sponge", "windows", "lace", "random", "random", "random"])
    shape = P.dive_shape if P.dive_shape in NAMES else shape
    look = ch(["dither", "dither", "dither", "smooth", "bands"])
    look = P.dive_look if P.dive_look in ("dither", "smooth", "bands") else look
    more = random.Random(rng.getrandbits(48)) if P.dive_set > 1 else random.Random(1)          # (what came later has a chance of its own: older designs stay as they were)
    color = "own"
    if P.dive_set > 1:
        if P.dive_shape not in NAMES and more.random() < 0.6:
            shape = more.choice(["checker", "towers"] + (FIELDS if P.dive_set > 2 else FIELDS[:-1]))
        color = more.choice(["own", "own", "pulse", "pulse", "rainbow", "rainbow", "trip", "trip", "trip", "inside", "turn"])
    color = P.dive_color if P.dive_color in COLORS and P.dive_color != "auto" else color
    params.note(dive_shape=shape, dive_look=look, dive_color=color)
    b, gone = _gone(rng, shape) if shape not in FIELDS else (3, None)
    ramp = ch(SHADE)[1]
    if P.color_seed:
        ramp = random.Random(P.color_seed).choice(SHADE)[1]
    own = picks.get("back")
    if own:
        C = picks.spread(own, 3)
        ramp = [mix(C[0], "#FFFFFF", 0.80), *C, mix(C[-1], "#05030F", 0.80)]
    if picks.one("page"):                                                     # deep inside
        ramp = ramp[:-1] + [picks.one("page")]
    side = [v(0.36, 0.44), v(0.60, 0.70)]
    if rng.random() < 0.5:
        side.reverse()
    d = dict(W=W, H=H, shape=shape, look=look, b=b, gone=gone, ramp=ramp, base=[side[0], side[1], v(0.02, 0.10)], cell=min(W, H) / ch([120, 150, 180]), x=W / 2, y=H * v(0.46, 0.54), near=v(0, 1))
    if color == "turn" and ramp in ([r for _g, r in SHADE if r[2] == "#7A7A86"]):      # greys have nothing to turn
        d["ramp"] = SHADE[0][1]
    d.update(color=color, wheel=picks.loop(own) if own else None, power={"soft": 0.5, "strong": 1.0}.get(P.dive_pulse, 0.78), hue=more.random())
    if gone is None:
        d["field"] = _field(shape, more)
        d["b"] = d["field"]["b"]
        d["y"] = H / 2
    d["no"] = repr(d)
    return d


def _tone(d, ax, far, x, y):
    """How dark (0 .. 1): by the way it faces, how far in it lies, and where on the page it is."""
    m = min(d["W"], d["H"])
    base = np.array(d["base"] + [1.0])[ax]
    t = np.clip(base + 0.30 * (1 - np.exp(-far / (0.16 * m))) + 0.26 * (y - d["y"]) / d["H"] + 0.10 * (x - d["x"]) / d["W"], 0, 0.999)
    q = np.where(np.asarray(ax) == 3, 1.0, np.clip((far / _side(d, 0) - 0.30) / 0.35, 0, 1))      # far inside it is dark
    return t + (0.985 - t) * q * q * (3 - 2 * q)


def _side(d, z):
    """How long the side of the whole cube is: always more than the page."""
    return 1.24 * math.hypot(max(d["x"], d["W"] - d["x"]), max(d["y"], d["H"] - d["y"])) * d["b"] ** z


FIELDS = ["bolt", "swirl", "fern", "tri", "tiles", "snow", "star", "doyle"]             # patterns that lie flat; all others are cubes
SPIRALS = {"bolt": [1j, -0.2282 + 1.1151j], "swirl": [-0.7766 + 0.1367j, -0.8 + 0.175j], "fern": [-0.10109 + 0.95629j, 0.42 + 0.35j, -0.5622 + 0.6428j]}
DOYLE = [(0.8641299358253864 - 0.805377531518803j, 2.058247465056336 - 0.49149385581361j, 0.3744447899285484), (0.9565955849057177 - 0.887560846095891j, 2.1972822386515487 - 0.33107284468549936j, 0.38553099217645054),
         (1.1000552148954417 - 0.6708433084134683j, 1.8342382408127047 - 0.10583582569990123j, 0.2963832249788421), (1.0313562134587546 - 0.6480384137082777j, 1.795800718697715 - 0.2023167320079238j, 0.2925074464704622)]
TAU = math.tau
FADE = 2.1                                                                    # small holes come little by little, while they grow to e ** FADE times their size


def _field(kind, g):
    """A flat pattern that is the same when it is b times as large (and turned by rot)."""
    if kind in SPIRALS:                                                       # a Julia set round the point that its map leaves alone
        c = g.choice(SPIRALS[kind])
        c = c if g.random() < 0.5 else c.conjugate()
        rho = 1 - np.sqrt(1 - 4 * c + 0j)
        k = max(1, round(math.log(9 if kind == "swirl" else 3) / math.log(abs(rho))))
        k += k % 2 if kind == "swirl" else 0                                  # (it has two arms)
        rot = (float(np.angle(rho)) * k + math.pi) % TAU - math.pi
        if kind == "swirl":                                                   # its arms are to come towards us, not to slide along themselves: once round in every round
            still = (abs(float(np.angle(rho))) - math.pi) * k * np.sign(np.angle(rho))
            rot = still + TAU if abs(still + TAU) < abs(still - TAU) else still - TAU
        return dict(kind=kind, c=c, rho=complex(rho), k=k, b=float(abs(rho) ** k), rot=float(rot))
    if kind == "doyle":                                                       # circles that all touch six others, on spirals (Doyle's): circle (i, j) lies at A ** i * B ** j
        A, B, r = g.choice(DOYLE)
        if g.random() < 0.5:
            A, B = A.conjugate(), B.conjugate()
        k = max(1, round(math.log(3) / math.log(abs(A))))
        return dict(kind=kind, A=A, B=B, r=r, rho=A, k=k, b=float(abs(A) ** k), rot=(float(np.angle(A)) * k + math.pi) % TAU - math.pi, lines=g.choice([1, 2, 3]))
    if kind == "star":
        n = g.choice([5, 5, 6, 8])
        return dict(kind=kind, n=n, b=(math.cos(math.pi / n) / math.cos(TAU / n)) ** 2, rot=0.0, lines=g.choice([2, 3]), spin=0.0)
    return dict(kind=kind, b={"tri": 2.0, "tiles": 3.0, "snow": 3.0}[kind], rot=0.0, lines=g.choice([2, 3, 4]), spin=g.choice([0.0, 0.25]) if kind == "tri" else 0.0)


def _julia(f, L, A):
    """L: log of the distance, A: the way. How dark, 0 .. 1."""
    c, rho = f["c"], f["rho"]
    m = math.ceil(math.log(60) / math.log(abs(rho)))                          # so near the point the map nearly only turns and stretches; the rest is a short series
    w = np.exp(L + 1j * A).ravel()
    a2 = 1 / (rho * rho - rho)
    a3 = 2 * a2 / (rho ** 3 - rho)
    a4 = (2 * a3 + a2 * a2) / (rho ** 4 - rho)
    w = w * rho ** -m
    z = rho / 2 + w * (1 + w * (a2 + w * (a3 + w * a4)))
    dz = rho ** -m * (1 + w * (2 * a2 + w * (3 * a3 + w * 4 * a4)))
    dist, left = np.zeros(z.shape), np.arange(z.size)
    for i in range(m + 200):
        dz = 2 * z * dz
        z = z * z + c
        if i % 4 == 3:
            a = np.abs(z)
            go = a > 1e3
            if go.any():
                dist[left[go]] = a[go] * np.log(a[go]) / np.abs(dz[go])
                on = ~go
                z, dz, left = z[on], dz[on], left[on]
                if not len(left):
                    break
    e = dist.reshape(L.shape) / np.exp(L)                                     # how far from the lines, for its place: bright there, dark between
    return np.clip(0.96 * (np.clip(e, 0, 0.5) * 2) ** 0.36, 0, 0.96)


def _bevel(q, lines):
    """From the rim of a hole (0) to its middle (1): steps that lead down into it."""
    q = np.clip(q, 0, 1)
    return 0.34 + 0.60 * q + 0.13 * np.cos(TAU * lines * q)


def _wedge(f, L, A):
    """Triangles or squares taken out again and again, the same in every wedge round the middle."""
    r = np.exp(L)
    if f["kind"] == "tri":
        a = np.abs((A + TAU * f["spin"] / 3) % (TAU / 3) - TAU / 6)
        y = r * np.sin(a) / math.sin(math.pi / 3)
        x = r * np.cos(a) - y / 2
        b, lo, hi = 2, -10, 3
    else:
        x, y, b, lo, hi = r * np.abs(np.cos(A)), r * np.abs(np.sin(A)), 3, -7, 2
    t, left = np.full(L.shape, 0.10), np.ones(L.shape, bool)
    for k in range(hi, lo, -1):
        s = float(b) ** k
        u, v = (x / s) % b, (y / s) % b
        if b == 2:                                                            # the middle quarter of a triangle
            u, v = (x / s) % 1, (y / s) % 1
            hole = (u < 0.5) & (v < 0.5) & (u + v > 0.5)
            deep = 6 * np.minimum(np.minimum(0.5 - u, 0.5 - v), u + v - 0.5)
        else:
            hole = (u >= 1) & (u < 2) & (v >= 1) & (v < 2)
            deep = 1 - 2 * np.maximum(np.abs(u - 1.5), np.abs(v - 1.5))
        new = hole & left
        much = np.clip((k * math.log(b) - L[new] + math.log(190)) / math.log(4), 0, 1)       # the smallest come little by little
        t[new] += (_bevel(deep[new], f["lines"]) - 0.10) * much * much * (3 - 2 * much)
        left &= ~hole
    return t


def _coast(x, y, rounds=7):
    """How far inside a Koch snowflake (corners at the distance 1); below 0: outside."""
    a = np.arctan2(x, y)
    r = np.hypot(x, y)
    a = np.abs((a + math.pi / 3) % (TAU / 3) - math.pi / 3)                   # one third, mirrored: the side is at right angles to a = pi / 3
    X, Y = r * np.sin(math.pi / 3 - a), r * np.cos(math.pi / 3 - a) - 0.5     # X along the side (its half is sqrt(3) / 2), Y out of it
    k = math.sqrt(3) / 2
    X, Y = np.abs(X) / k * 1.5, Y / k * 1.5                                   # the side is 3 long
    s = 1.0
    for _ in range(rounds):
        X = np.abs(X) - 0.5
        dot = X * k - Y * 0.5                                                # fold along the flank of the spike
        over = np.minimum(dot, 0)
        X, Y = X - 2 * over * k, Y + over
        X, Y = (X - 0.5) * 3, Y * 3
        s *= 3
    far = np.hypot(np.maximum(np.abs(X) - 1.5, 0), Y) / s
    return np.where(Y < 0, far, -far) * k / 1.5


def _flakes(f, L, A):
    """A snowflake is one smaller snowflake, turned, and six small ones round it; and so are they."""
    r3 = math.sqrt(3)
    x, y = np.exp(L) * np.sin(A), np.exp(L) * np.cos(A)
    # the smallest of the nested flakes that holds the place
    t, left = np.zeros(L.shape), np.ones(L.shape, bool)
    for k in range(-5, 7):
        s = r3 ** k
        c, q = math.cos(k * math.pi / 6), math.sin(k * math.pi / 6)
        X, Y = (x * c - y * q) / s, (x * q + y * c) / s
        near = left & (np.hypot(X, Y) < 1.0)
        if not near.any():
            continue
        X, Y = X[near], Y[near]
        on = _coast(X, Y) >= 0
        X, Y = X[on], Y[on]
        a = np.arctan2(X, Y)
        a0 = np.round(a / (math.pi / 3)) * (math.pi / 3)                      # the small one in the spike
        u, v = X - np.sin(a0) * 2 / 3, Y - np.cos(a0) * 2 / 3
        d1 = _coast(u * 3, v * 3)
        inner = np.clip(d1 / 0.52, 0, 1)
        tone = np.where(d1 >= 0, 0.10 + 0.72 * (0.5 - 0.5 * np.cos(math.pi * 2 * f["lines"] * inner / 2)) * (0.55 + 0.45 * inner), 0.92)
        at = np.flatnonzero(near.ravel())[on]
        t.ravel()[at] = tone if k % 2 else 0.12 + 0.80 * (1 - tone)
        left.ravel()[at] = False
    return t


def _stars(f, L, A):
    """A star within the polygon that the star outside it leaves free, and so on."""
    n = f["n"]
    g = math.cos(math.pi / n) / math.cos(TAU / n)                             # from one polygon to the next
    step = math.log(g)
    a = (A + math.pi / n) % (TAU / n) - math.pi / n
    r = np.exp(L)
    t = np.zeros(L.shape)
    left = np.ones(L.shape, bool)
    lo, hi = math.floor(float(L.min()) / step) - 2, math.ceil(float(L.max()) / step) + 3
    for k in range(lo, hi):
        R = g ** k
        odd = k % 2
        b = np.abs(a) if odd else math.pi / n - np.abs(a)                     # 0: at a corner
        x, y = r * np.cos(b) / R, r * np.sin(b) / R                           # corners at 1; the side runs from (1, 0) to the next
        side = math.cos(math.pi / n) - (x * math.cos(math.pi / n) + y * math.sin(math.pi / n))
        on = left & (side >= 0)
        one, two = math.cos(TAU / n) - x, math.cos(TAU / n) - (x * math.cos(TAU / n) + y * math.sin(TAU / n))        # the lines from corner to corner but one
        tip = two > 0
        q = np.where(tip, np.minimum(-one, two), np.minimum(side, -two))
        big = 0.5 * (math.cos(math.pi / n) - math.cos(TAU / n)) + 1e-9
        tone = np.where(tip, 0.10 + 0.55 * _bevel(q / big * 1.2, f["lines"]), 0.55 + 0.4 * np.clip(q / big, 0, 1))
        t[on] = (tone if odd else 1.02 - tone)[on]
        left &= ~on
    return t


def _spheres(f, L, A):
    """Circles on spirals, and in each of them seven smaller ones, and so on."""
    a, b, r = np.log(f["A"]), np.log(f["B"]), f["r"]
    q = a.real * b.imag - a.imag * b.real
    i, j = np.round((L * b.imag - A * b.real) / q), np.round((A * a.real - L * a.imag) / q)
    w = np.exp(L + 1j * A)
    t = np.full(L.shape, 0.93)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            c = np.exp((i + di) * a + (j + dj) * b)
            u = (w - c) / (r * c)                                             # in the circle: 1 is its rim; it always looks away from the middle
            on = np.abs(u) < 1
            if not on.any():
                continue
            u, s = u[on], 1.0
            tone, left = np.zeros(u.shape), np.ones(u.shape, bool)
            for lv in range(3):
                e = np.abs(u)
                own = [0.16, 0.62, 0.22][lv] + 0.10 * np.cos(TAU * f["lines"] * e) + 0.16 * e
                tone[left] = own[left]
                k = np.round(np.angle(u) / (TAU / 6)) * (TAU / 6)
                mid = np.where(e < 1 / 3, 0, np.exp(1j * k) * 2 / 3)
                u = (u - mid) * 3 / 0.94
                left &= np.abs(u) < 1
            t[on] = tone
    return np.clip(t, 0, 0.96)


_SHEETS = {}


def _shift(q, by):
    """Every row moved on by so many places, also by parts of one."""
    n, fr = int(math.floor(by)), by - math.floor(by)
    return np.roll(q, -n, 1) * (1 - fr) + np.roll(q, -n - 1, 1) * fr


def _sheet(d, reach):
    """The pattern once, unrolled round the middle from one size to the next, and the same smaller and smaller (far in the middle it is read from those,
    so that what is tiny there is soft and doesn't glitter)."""
    f = d["field"]
    wide = 480                                                                # (goes into halves, thirds and fifths)
    while wide < min(5760, TAU * reach):
        wide += 480
    key = (repr(f), wide)
    if key not in _SHEETS:
        while len(_SHEETS) > 2:
            _SHEETS.pop(next(iter(_SHEETS)))
        k = f.get("k", 1)
        unit = 32 // math.gcd(32, k)
        part = max(1, round(math.log(f["b"]) * wide / TAU / k / unit)) * unit                # so many rows are worked out ...
        tall = part * k
        turns = {"snow": 6, "star": f.get("n"), "tri": 3, "tiles": 4}.get(f["kind"], 0)
        cols = wide // (2 * turns) if turns else wide                         # ... and so many columns; all others are the same again, turned or mirrored
        how = _julia if f["kind"] in SPIRALS else {"snow": _flakes, "star": _stars, "doyle": _spheres}.get(f["kind"], _wedge)
        still = dict(f, spin=0.0)
        P = np.empty((part, cols), np.float32)
        spots = ((0.125, 0.625), (0.375, 0.125), (0.625, 0.875), (0.875, 0.375))
        for y0 in range(0, part, 64):
            y1 = min(part, y0 + 64)
            got = 0
            for u, v in spots:
                V, X = np.meshgrid((np.arange(y0, y1) + u) / tall, (np.arange(cols) + v) / wide, indexing="ij")
                got = got + how(still, V * math.log(f["b"]), X * TAU)
            P[y0:y1] = got / len(spots)
        if turns:
            S = np.tile(np.concatenate([P, P[:, ::-1]], 1), (1, turns))
            if f["spin"]:
                S = np.roll(S, -round(f["spin"] / 3 * wide), 1)
        else:
            by = -float(np.angle(f["rho"])) / TAU * wide        # one step of the map farther out: the same, turned
            S = np.concatenate([_shift(P, by * i) for i in range(k)]).astype(np.float32)
        out = [S]
        while min(out[-1].shape) >= 16 and len(out) < 6:
            q = out[-1]
            q = q[:q.shape[0] // 2 * 2]
            out.append((q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4)
        _SHEETS[key] = [np.pad(np.concatenate([q, _shift(q[:1], -f["rot"] / TAU * q.shape[1])]), ((0, 0), (0, 1)), mode="wrap").astype(np.float32) for q in out]
    return _SHEETS[key]


def _read(S, y, x):
    """S at places between its points; y and x are 0 .. 1 and the last row and column are the first ones again."""
    a, b = S.shape[0] - 1, S.shape[1] - 1
    y, x = (y * a).astype(np.float32), (x * b).astype(np.float32)
    try:
        import cv2
        return cv2.remap(S, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    except ImportError:
        pass
    i, j = np.minimum(y.astype(np.int32), a - 1), np.minimum(x.astype(np.int32), b - 1)
    y, x = y - i, x - j
    return (S[i, j] * (1 - x) + S[i, j + 1] * x) * (1 - y) + (S[i + 1, j] * (1 - x) + S[i + 1, j + 1] * x) * y


_POLAR = {}


def _flat(d, w, h, view):
    """How dark a flat pattern is all over the page."""
    key = (w, h, d["x"] / d["W"], d["y"] / d["H"])
    if _POLAR.get("of") != key:
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32) + 0.5 - w * key[2], np.arange(h, dtype=np.float32) + 0.5 - h * key[3])
        r = np.maximum(np.hypot(X, Y), 0.35)
        _POLAR.clear()
        _POLAR.update(of=key, got=(np.log(r), (np.arctan2(X, -Y) / TAU).astype(np.float32), r))
    L, A, r = _POLAR["got"]
    f = d["field"]
    reach = math.hypot(w, h) / 2
    S = _sheet(d, reach)
    lb = math.log(f["b"])
    out = None
    first = (S[0].shape[1] - 1) / TAU                                         # as fine as the page at this distance
    cx, cy = w * key[2], h * key[3]
    for i, q in enumerate(S):
        far = first / 2 ** (i - 1) if i else 1e9                              # each is used from here inwards
        x0, x1, y0, y1 = (max(0, int(cx - far)), min(w, int(cx + far) + 1), max(0, int(cy - far)), min(h, int(cy + far) + 1)) if i else (0, w, 0, h)
        if x1 - x0 < 1 or y1 - y0 < 1:
            break
        z = np.s_[y0:y1, x0:x1]
        v = (L[z] - math.log(reach)) / lb
        y = (v - np.float32(view["z"])) % 1.0
        a = (A[z] - np.float32(view["turn"]) - np.float32(f["rot"] / TAU) * (v - y)) % 1.0
        got = _read(q, y, a)
        if out is None:
            out = got
        else:
            k = np.clip(np.log2(far / r[z]), 0, 1)
            out[z] = out[z] * (1 - k) + got * k
    return out


_KEEP = {}


def _place(d, ww, hh, turn=0.0):
    """What stays the same however near we are: which of the three faces of the cube a place belongs to and where on it (in parts of the page), how the
    light falls over the page, and the grain."""
    key = (d["no"], ww, hh, turn)
    if _KEEP.get("of") != key:
        _KEEP.clear()
        k = d["W"] / ww
        x, y = (np.arange(ww, dtype=np.float32) + 0.5) * k - d["x"], ((np.arange(hh, dtype=np.float32) + 0.5) * k)[:, None] - d["y"]
        light = (0.26 * y / d["H"] + 0.10 * x / d["W"]).astype(np.float32)
        th = t2 = None
        if d["look"] == "dither":
            c = d["cell"] / k
            i, j = (np.arange(hh) / c).astype(int)[:, None], (np.arange(ww) / c).astype(int)
            B = np.asarray(BAYER, np.float32) * 0.96 + 0.02
            th, t2 = B[i % 8, j % 8], B[(i + 3) % 8, (j + 5) % 8]
        if d["gone"] is None:
            r = np.hypot(x, y).astype(np.float32)
            _KEEP.update(of=key, got=(None, None, None, light * 0.5, th, t2, r))
            return _KEEP["got"]
        x = x + ((np.arange(hh) % 2 - 0.5) * 0.5 * k).astype(np.float32)[:, None]           # upright edges move evenly, not from one row of points to the next
        y = y + ((np.arange(ww) % 2 - 0.5) * 0.5 * k).astype(np.float32)
        if turn:
            c, s = np.float32(math.cos(TAU * turn)), np.float32(math.sin(TAU * turn))
            x, y = x * c + y * s, y * c - x * s
        u, Y = np.broadcast_to(x / np.float32(C30), (hh, ww)), np.broadcast_to(y, (hh, ww))
        a, b = Y + u / 2, Y - u / 2                                           # on the top
        top = (a <= 0) & (b <= 0)
        side = -np.abs(u)                                                     # right: the face x = n (y, z); left: y = n (x, z)
        p, q = np.where(top, a, side).astype(np.float32), np.where(top, b, side / 2 - Y).astype(np.float32)
        _KEEP.update(of=key, got=(np.where(top, 2, np.where(u >= 0, 0, 1)).astype(np.int32), p, q, light, th, t2, -np.minimum(p, q)))
    return _KEEP["got"]


def _at(place, n, cell):
    """The number of the little triangle at every place."""
    ax, p, q = place[:3]
    p, q = p * np.float32(1 / cell) + n, q * np.float32(1 / cell) + n
    i, j = np.clip(p.astype(np.int32), 0, n - 1), np.clip(q.astype(np.int32), 0, n - 1)
    return ((ax * n + i) * n + j) * 2 + ((p - i) < (q - j))


def _come(x, b):
    """How much is seen of the holes that began to grow x rounds ago."""
    x = min(1.0, max(0.0, x * math.log(b) / FADE))
    return x * x * (3 - 2 * x)


def _cube(d, place, z, where=False):
    """How dark the cube is at every place."""
    b, m, lv = d["b"], min(d["W"], d["H"]), LEVELS[d["b"]]
    n, base = b ** lv, np.array(d["base"] + [1.0], np.float32)
    light, s0 = place[3], _side(d, 0)
    if d["look"] == "bands":
        light = np.round(light * 14) / 14
    coarse = math.ceil(FADE / math.log(b))                                    # the smallest holes that are all there
    out = None
    for j in range(coarse, -1, -1):                                           # from the large holes to the small ones, each laid on by as much as it is seen
        much = 1.0 if out is None else _come(z + j, b)
        if much <= 0 or (j and _come(z + j - 1, b) >= 1):
            continue
        k = n // b ** j
        size = _side(d, z) / k
        way, deep = (q.ravel() for q in _seen(b, d["gone"], lv - j))
        i = _at(place, k, size)
        if where:
            got = ((deep == 0) & (way < 3)).astype(np.float32)[i]
        else:
            far = np.maximum(deep, 0) * size
            q = np.where(way == 3, 1.0, np.clip((far / s0 - 0.30) / 0.35, 0, 1))              # far inside it is dark
            q = (q * q * (3 - 2 * q)).astype(np.float32)
            own = (base[way] + 0.30 * (1 - np.exp(-far / (0.16 * m)))).astype(np.float32)
            got = (own * (1 - q) + np.float32(0.985) * q)[i] + light * (1 - q)[i]
        out = got if out is None else out + (got - out) * np.float32(much)
    return out if where else np.clip(out, 0, 0.999)


# ------------------------------------------------------------------ colours
WHEEL = ["#FF1E6E", "#FF6A14", "#FFD60A", "#3CF03C", "#12E6E0", "#2A7BFF", "#8A2CFF", "#FF28E0"]
_rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
HUES, TONES = 240, 256


def _lut(ramp):
    R = np.array([_rgb(c) for c in ramp], np.float32)
    q = np.linspace(0, len(R) - 1.001, 2048)
    i = q.astype(int)
    return (R[i] + (R[i + 1] - R[i]) * (q - i)[:, None]).astype(np.float32)


@lru_cache(maxsize=4)
def _rainbow(wheel):
    """HUES x TONES colours: round the wheel, and from nearly white over the full colour to nearly black."""
    C = np.array([_rgb(c) for c in wheel], np.float32)
    x = np.arange(HUES) / HUES * len(C)
    i = x.astype(int)
    f = (x - i)[:, None]
    pure = C[i % len(C)] * (1 - f) + C[(i + 1) % len(C)] * f
    late = np.roll(pure, -HUES // 9, 0)                                       # the shadows lean to the next colour
    t = np.linspace(0, 1, TONES)[None, :, None]
    at = [0.0, 0.30, 0.62, 1.0]
    knots = [pure * 0.28 + 255 * 0.72, pure, late * 0.50, late * 0.05 + 3]
    out = np.zeros((HUES, TONES, 3), np.float32)
    for k in range(3):
        g = np.clip((t - at[k]) / (at[k + 1] - at[k]), 0, 1)
        on = (t >= at[k]) & (t <= at[k + 1])
        out = np.where(on, knots[k][:, None] * (1 - g) + knots[k + 1][:, None] * g, out)
    return out.reshape(-1, 3)


def _turned(ramp, by):
    import colorsys
    out = []
    for c in ramp:
        h, s, v = colorsys.rgb_to_hsv(*(q / 255 for q in _rgb(c)))
        out.append("#%02X%02X%02X" % tuple(round(255 * q) for q in colorsys.hsv_to_rgb((h + by) % 1.0, s, v)))
    return out


def _run(d, r, wide, on):
    """How far something has run at every place: whole numbers are the fronts of its waves. In the middle, where all is tiny, it is drawn out."""
    m = min(d["W"], d["H"])
    return (np.log(r / np.float32(m) + np.float32(0.07)) * np.float32(wide) - np.float32(on % 1.0) + np.float32(d["hue"])).astype(np.float32)


def _colour(d, t, place, view, grain):
    """Tones to colours. grain: brought down to a few steps by the dither."""
    mode, power = d["color"], np.float32(d["power"])
    steps = len(d["ramp"]) - 1
    th, t2 = place[4], place[5]
    ramp = _turned(d["ramp"], view["slow"]) if mode == "turn" else d["ramp"]
    L = _lut(ramp)

    def tone(t, n=steps):
        return np.floor(np.clip(t, 0, 0.9999) * n + th) / n if grain else np.clip(t, 0, 1)
    own = lambda t: L[(tone(t) * 2047).astype(np.int32)]
    if mode in ("own", "turn"):
        return own(t)
    run = _run(d, place[6], 0.80, view["run"])
    wave = np.square(np.float32(0.5) + np.float32(0.5) * np.cos(np.float32(TAU) * run))                       # comes and goes softly
    if mode == "pulse":
        t = t * (1 - np.float32(0.72) * power * wave)
        return own(1 - (1 - t) * (1 - np.float32(0.42) * power * (1 - wave)))
    hue = (_run(d, place[6], 0.62, 2 * view["slow"]) if mode == "trip" else run) % 1.0      # trip: every wave has other colours
    if grain:
        h = (np.floor(hue * 16 + t2) % 16 * (HUES // 16)).astype(np.int32)
    elif d["look"] == "bands":
        h = (np.floor(hue * 12) * (HUES // 12)).astype(np.int32) % HUES
    else:
        h = (hue * HUES).astype(np.int32) % HUES
    R = _rainbow(tuple(d["wheel"] or WHEEL))
    pick = lambda t, n=6: R[h * TONES + (tone(t, n) * (TONES - 1)).astype(np.int32)]
    if mode == "rainbow":
        return pick(t)
    if mode == "inside":
        return pick(0.06 + 0.92 * np.square(1 - t) + 0.10 * (1 - power))
    dim = 1 - (1 - t) * (1 - np.float32(0.66) * power)                        # trip: deep colours between, and the brightest in the waves
    return pick(dim + (t * (1 - np.float32(0.45) * power) - dim) * wave)


def _paint(d, w, h, view, where=False):
    """The picture at one moment. view: z (0 .. 1, until the next one has grown as large as this one), turn, run (the light)."""
    if not isinstance(view, dict):
        view = dict(z=view, turn=0.0, run=0.0, slow=0.0)
    flat = d["gone"] is None
    up = 1 if flat else 2 if min(w, h) <= 800 else 1.5
    ww, hh = round(w * up), round(h * up)
    place = _place(d, ww, hh, 0.0 if flat else view["turn"])
    if where:
        t = np.clip((0.5 - _flat(d, ww, hh, view)) * 6 + 0.5, 0, 1) if flat else _cube(d, place, view["z"], True)
        return np.asarray(Image.fromarray((t * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32) / 255
    t = _flat(d, ww, hh, view) if flat else _cube(d, place, view["z"])
    if flat:
        t = np.clip(t + place[3], 0, 0.999)
    out = _colour(d, t, place, view, d["look"] == "dither")
    if d["look"] != "dither":                                                 # no steps in soft colours
        out = out + _noise(out.shape[0], out.shape[1])
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    return im if up == 1 else im.resize((w, h), Image.BOX if up == 2 else Image.BILINEAR)


@lru_cache(maxsize=2)
def _noise(h, w):
    return np.random.default_rng(5).random((h, w, 1), dtype=np.float32)


def _grain(d, cols, rows, view):
    """The still picture in dithered pixels: (numbers, colours), the most used colour first."""
    px = d["cell"]
    full = dict(d, W=cols * px, H=rows * px, no=d["no"] + "still")
    k = 3
    place = _place(full, cols * k, rows * k, 0.0)
    t = _flat(full, cols * k, rows * k, view) if d["gone"] is None else _cube(d, place, view["z"])
    t = t.reshape(rows, k, cols, k).mean((1, 3))
    if d["gone"] is None:
        t = np.clip(t + place[3].reshape(rows, k, cols, k).mean((1, 3)), 0, 0.999)
    small = [None if q is None else q[1::k, 1::k] for q in place]
    out = np.clip(_colour(d, t.astype(np.float32), small, view, True), 0, 255).astype(np.uint8)
    flat, I = np.unique(out.reshape(-1, 3), axis=0, return_inverse=True)
    I = I.reshape(rows, cols)
    order = np.argsort(-np.bincount(I.ravel(), minlength=len(flat)), kind="stable")
    rank = np.empty(len(order), int)
    rank[order] = range(len(order))
    return rank[I], ["#%02X%02X%02X" % tuple(int(v) for v in flat[q]) for q in order]


def _faces(d, z):
    """The same as shapes: {(way, how deep): triangles}."""
    W, H, b = d["W"], d["H"], d["b"]
    lv = {2: 6, 3: 4, 4: 3}[b]
    n = b ** lv
    s = _side(d, z)
    c = s / n
    way, deep = _seen(b, d["gone"], lv)
    I, J = np.mgrid[0:n, 0:n] - n
    out = {}
    for ax in range(3):
        to = {2: lambda p, q: ((p - q) * C30, (p + q) / 2), 0: lambda p, q: (-p * C30, p / 2 - q), 1: lambda p, q: (p * C30, p / 2 - q)}[ax]
        for half in (0, 1):
            A = [to(I, J), to(I + (half == 0), J + (half == 1)), to(I + 1, J + 1)]
            T = np.stack([np.stack([d["x"] + a * c, d["y"] + b_ * c], -1) for a, b_ in A], 2)
            on = (T[..., 0].max(2) > 0) & (T[..., 0].min(2) < W) & (T[..., 1].max(2) > 0) & (T[..., 1].min(2) < H) & (way[ax, :, :, half] < 3)
            for w_, e, t in zip(way[ax, :, :, half][on].tolist(), deep[ax, :, :, half][on].tolist(), T[on].tolist()):
                out.setdefault((w_, e), []).append([(int(x * SC), int(y * SC)) for x, y in t])
    return c, out


def fractal_dive(rng, W, H, pal=None):
    d = _make(rng, W, H)
    m, t = min(W, H), anim.t()
    doc = Doc(W, H, mix(d["ramp"][-1], d["ramp"][-2], 0.06))
    doc.layer("Art")
    P = params.get()
    rounds = 0 if t is None else max(1, anim.per_loop({"slow": 5.4, "fast": 2.2}.get(P.dive_speed, 3.6) * math.log(d["b"]) / math.log(3)))
    out = P.dive_way == "out"
    at = ((t or 0.0) * rounds * (-1 if out else 1) + d["near"]) % 1.0
    turn = {"left": -1, "right": 1}.get(P.dive_turn, 0) * (t or 0.0)
    now = (t or 0.0) * (-1 if out else 1)
    beats = 1 if t is None else anim.per_loop({"slow": 3.4, "fast": 1.6}.get(P.dive_speed, 2.4))       # never quicker than this: light that runs, not light that flashes
    view = dict(z=at, turn=turn, run=now * beats, slow=now)
    if t is not None or anim.QUICK.get():
        z = m * 1e-4 * (1 + (t or 0.0))
        doc.add("Art", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=d["ramp"][0]))

        def look(w, h):
            k = min(1.0, 1440 / min(w, h))
            im = _paint(d, round(w * k), round(h * k), view)
            return im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)
        doc.paint = look
    elif d["look"] == "dither" and (d["gone"] is None or d["color"] != "own"):
        px = d["cell"]
        I, cl = _grain(d, math.ceil(W / px - 1e-6), math.ceil(H / px - 1e-6), view)
        doc.background = cl[0]
        _pixels(doc, "Art", I, px, cl, W, H)
    elif d["gone"] is None or d["color"] != "own":
        from .geoart103 import _shapes
        k = 700 / m
        doc.background = _shapes(doc, np.asarray(_paint(d, round(W * k), round(H * k), view)), W, H, 26)
    else:
        page = _page(W, H)
        k = Kit(doc, "Art", "#000000")
        k.frame(0, 0, 1, page)
        c, F = _faces(d, d["near"])
        for (ax, deep), P_ in sorted(F.items()):
            U = _grow(_union([q if _area(q) > 0 else q[::-1] for q in P_]), 0.3)
            far = deep * c
            g = lambda x, y, ax=ax, far=far: float(_tone(d, ax, far, x, y))
            if d["look"] == "dither":
                paint(k, page, U, d["ramp"], g, d["cell"])
            else:
                X = [q[0] / SC for r in U for q in r]
                Y = [q[1] / SC for r in U for q in r]
                q = g(sum(X) / len(X), sum(Y) / len(Y)) * (len(d["ramp"]) - 1)
                i = min(len(d["ramp"]) - 2, int(q))
                k.put(U, mix(d["ramp"][i], d["ramp"][i + 1], q - i))
        seal(doc, W, H)
    if press.wanted():

        def faces(w, h):
            k = min(1.0, 1080 / min(w, h))
            return _paint(d, round(w * k), round(h * k), view, True)
        doc.parts = {"logo": faces}
    nm = NAMES[d["shape"]]
    how = {"dither": "Dithered Retro Bitmap Shading", "smooth": "Smooth Gradient Colors", "bands": "Flat Graphic Colors"}[d["look"]]
    cube = d["gone"] is not None
    glow = {"own": "", "pulse": "Pulsing Light, ", "rainbow": "Running Rainbow Colors, ", "trip": "Trippy Rainbow Pulse, ", "inside": "Rainbow Glow, ", "turn": "Shifting Colors, "}[d["color"]]
    title = (f"Endless Zoom Into A {nm} Fractal, Cubes Within Cubes In Isometric View, {glow}{how}, Hypnotic Recursive 3D Geometry Background" if cube else
             f"Endless Zoom Into A {nm} Fractal, {glow}{how}, Hypnotic Psychedelic Geometry Background")
    tags = ["fractal", "zoom", "infinite"] + (["cube", "isometric", "recursive", "3d"] if cube else [nm.split()[-1].lower(), "recursive", "kaleidoscope", "self similar"]) + ["geometric", "hypnotic", "mathematics", "optical illusion", "abstract", "dither" if d["look"] == "dither" else "gradient"]
    tags += ["retro"] if d["color"] == "own" else ["psychedelic", "trippy"] + (["rainbow"] if d["color"] in ("rainbow", "trip", "inside") else [])
    inf = _out("fractal_dive", f"Endless {nm} Fractal", title, ["Infinite Cube Zoom", "Recursive Isometric Fractal", "Hypnotic Cube Tunnel"] if cube else ["Infinite Fractal Zoom", f"{nm} Pattern", "Hypnotic Fractal Tunnel"],
               "A cube made of cubes, and we fall into it for ever." if cube else "A pattern that holds itself, smaller and smaller, and we fall into it for ever.", tags, d["ramp"][:4], d["ramp"][-1])
    inf["own_page"] = True
    return doc, inf


STYLES = {"fractal_dive": "Endless zoom into a fractal"}
GENERATORS = {"fractal_dive": fractal_dive}
