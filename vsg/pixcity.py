"""City posters (own designs): a block of a real city in isometric pixels, afloat on the page, with its name in big type.
Only landmarks that are free to draw: old monuments and general kinds of buildings. Left out on purpose, as stock sites turn them away:
Empire State, Chrysler, Sydney Opera House, Space Needle, Burj Khalifa, Atomium, the Eiffel Tower's night lights and the like."""
import math

import numpy as np

from . import pixiso as I
from . import pixkit as K
from . import pixplaces as Q_
from .pix import Pix, shade

TAU = math.tau
A_, R_ = 84, 40                                                               # a quarter, the street between
N_ = 2 * A_ + R_                                                              # the whole block
F0 = A_ + R_                                                                  # where the far quarters begin


# ---------------------------------------------------------------- solids
def pyramid(p, x, y, z, w, h, c, tex=None, d=None, top=0.0, faces=None):
    """Four slopes on a w x d foot; top: how much of it is flat above (0: a point)."""
    d = d or w
    H = h / (1 - top)
    a, b = H / (w / 2), H / (d / 2)
    p.solid([(a, 0, 1, a * (x + w) + z), (-a, 0, 1, -a * x + z), (0, b, 1, b * (y + d) + z), (0, -b, 1, -b * y + z), (0, 0, 1, z + h), (0, 0, -1, -z)], (x, y, z, x + w, y + d, z + h), c, tex, faces=faces or [2, 0, 1, 0, 0, 0])


def ribs(c, n=4, k=-0.18, rows=0, z=0):
    def tex(f, u, v, col, s):
        m = (f > 0) & ((u % n == 0) | ((rows > 0) & ((v - int(z)) % max(1, rows) == 0)))
        return np.where(m, np.where(f == 1, s.col(shade(c, k)), s.col(shade(c, k - 0.2))), col)
    return tex


def lattice(c, n=6):
    """Iron: crossed bars with air between them."""
    def tex(f, u, v, col, s):
        m = ((u + v) % n == 0) | ((u - v) % n == 0) | (v % (n * 2) < 2)
        return np.where((f > 0) & ~m, np.where(f == 1, s.col(shade(c, -0.42)), s.col(shade(c, -0.55))), col)
    return tex


# ---------------------------------------------------------------- the ground
def _t(k=1.0):
    from . import anim
    return anim.t(), anim.per_loop(k)


def bobs(x, y, k=2.6, much=1):
    """What floats goes up and down, in a video."""
    from . import anim
    return round(much * anim.wave(anim.per_loop(k), (x * 0.013 + y * 0.029) % 1))


def drives(q, way, n=60):
    """Where along the street something is by now: it leaves at one end of the block and comes in again at the other."""
    t, k = _t(10)
    if t is None:
        return q
    far = N_ + 2 * n
    return (q + n + way * far * t * k) % far - n


class City:
    """The block of ground and what the quarters may hold. back: 0..A_ both ways; right: x beyond the street; left: y beyond it; front: both."""

    def __init__(s, p, rng, pave="#D8D2C4", grass="#6CC24A", road="#6E7488", night=False, theme="day"):
        s.p, s.rng, s.pave, s.grass, s.road, s.night = p, rng, pave, grass, road, night
        s.t = I.Town(p, rng, "night" if night else theme)
        s.wet = "#3FA8E0"
        s.roofs = []

    def ground(s, water=(), streets=True):
        """water: rectangles x0, y0, x1, y1 that are sunk and wet."""
        p, soil = s.p, "#8A5A3C"
        k1, k2, k3, line = p.col(shade(soil, 0.0)), p.col(shade(soil, -0.24)), p.col(shade(s.pave, -0.12)), p.col("#F6F2E0")
        rd, rk = p.col(s.road), p.col(shade(s.road, -0.1))
        blue = [p.col(s.wet), p.col(shade(s.wet, -0.14)), p.col(shade(s.wet, 0.35))]
        spot = p.col(shade(soil, 0.18))
        inwet = lambda u, v: np.any([(u >= a) & (u < c) & (v >= b) & (v < d) for a, b, c, d in water], axis=0) if water else np.zeros(np.shape(u), bool)
        p.obj()
        # the earth below
        EARTH = lambda: p.box(0, 0, -22, N_, N_, 16, soil, lambda f, u, v, col, q: np.where((f > 0) & ((u * 7 + v * 5 + (u // 5) * v) % 31 == 0), spot, np.where(f == 1, k1, k2)))
        # the water, a little lower than the streets
        if water:
            from . import anim
            wind = TAU * (anim.t() or 0) * anim.per_loop(2.5)

            def wet(f, u, v, col, q):
                w = (np.floor(v + 2.4 * np.sin(u / 9.0 + wind)) % 11 == 0) & ((u + 5 * (v // 11)) % 23 < 9)
                return np.where(f == 0, np.where(w, blue[2], np.where((u * 3 + v * 7) % 37 == 0, blue[1], blue[0])), col)
            for a, b, c, d in water:
                p.box(a, b, -16, c - a, d - b, 12, s.wet, wet)
        EARTH()
        p.bright.add(p.pid)

        def top(f, u, v, col, q):
            rx, ry = (v >= A_) & (v < F0) & streets, (u >= A_) & (u < F0) & streets
            c = np.where((f == 0) & ((u % 8 == 0) | (v % 8 == 0)), k3, col)
            r = rx | ry
            c = np.where((f == 0) & r, np.where((u * 7 + v * 13 + (u * v) % 11) % 41 == 0, rk, rd), c)
            mid = (rx & ~ry & (abs(v - A_ - R_ / 2 + 0.5) < 1) & (u % 14 < 8)) | (ry & ~rx & (abs(u - A_ - R_ / 2 + 0.5) < 1) & (v % 14 < 8))
            zebra = (rx & ~ry & (((u > A_ - 12) & (u < A_ - 2)) | ((u > F0 + 1) & (u < F0 + 11))) & (v % 8 < 4)) | (ry & ~rx & (((v > A_ - 12) & (v < A_ - 2)) | ((v > F0 + 1) & (v < F0 + 11))) & (u % 8 < 4))
            return np.where((f == 0) & (zebra | (mid & ~zebra & (np.minimum(abs(u - A_ - R_ / 2), abs(v - A_ - R_ / 2)) < 9) & (np.maximum(abs(u - A_ - R_ / 2), abs(v - A_ - R_ / 2)) > R_ / 2 + 14))), line, c)
        p.obj()
        # the land, cut up round the water
        xs = sorted({0, N_, *[q for w in water for q in (w[0], w[2])]})
        ys = sorted({0, N_, *[q for w in water for q in (w[1], w[3])]})
        for x0, x1 in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                if not bool(inwet(np.array((x0 + x1) / 2), np.array((y0 + y1) / 2))):
                    p.box(x0, y0, -7, x1 - x0, y1 - y0, 7, s.pave, top)
                    p.plain.add(p.pid)

    def lawn(s, x, y, w=A_ - 8, d=A_ - 8, c=None):
        c = c or s.grass
        a, b = shade(c, 0.2), shade(c, -0.12)
        s.p.obj(False)
        s.p.box(x, y, 0, w, d, 1.6, c, lambda f, u, v, col, q: np.where((f == 0) & ((u * 7 + v * 13 + (u * v) % 5) % 23 == 0), q.col(a), np.where((f == 0) & ((u * 5 + v * 3 + (u * v) % 7) % 29 == 0), q.col(b), col)))

    def house(s, x, y, w, d, floors, c=None, look=0, shop=None, roof="flat", fh=34, wall=None, trim=None, rc=None):
        c = c or s.rng.choice(s.walls)
        if shop and floors > 1:                                               # room for the sign under the first ledge
            fh = 44
        top = K.building(s.p, s.rng, x, y, w, d, floors, c, look, shop, wall, trim, roof, rc, s.night, False, 0, fh)
        s.roofs.append((roof == "flat", x < A_ and y >= A_, top, x, y, w, d))
        return top

    def folk(s, *spots):
        for x, y in spots:
            if s.rng.random() < 0.7:
                K.person(s.p, s.rng, x, y, s.rng.randrange(4), s.rng.choice(["walk", "walk", "stand", "wave"]), 1.0, K.outfit(s.rng), s.rng.choice([None, None, "bag", "phone", "drink"]))

    def lamps(s, *spots):
        for x, y in spots:
            K.lamp(s.p, x, y, 0)
            s.p.lamps.append((x, y, 6, 40))

    def corners(s):
        s.lamps((F0 + 4, A_ - 4), (A_ - 4, F0 + 4))

    def cars(s, kinds=("car", "taxi", "van", "mini")):
        ch = s.rng.choice
        for q, look in ((8, 1), (F0 + 14, 1)):                                # the street along x
            if s.rng.random() < 0.85:
                K.car(s.p, s.rng, drives(q + s.rng.uniform(0, 26), 1), A_ + 21, look, ch(kinds))
        if s.rng.random() < 0.8:
            K.car(s.p, s.rng, drives(F0 + 16 + s.rng.uniform(0, 26), -1), A_ + 2, 3, ch(kinds))
        for q, off, look in ((8, 2, 0), (F0 + 14, 21, 2)):                    # along y
            if s.rng.random() < 0.85:
                K.car(s.p, s.rng, A_ + off, q + s.rng.uniform(0, 26), look, ch(kinds))

    def trees(s, *spots, kind=None, k=1.0):
        for x, y in spots:
            K.tree(s.p, s.rng, x, y, 1.4, s.rng.choice(kind) if isinstance(kind, (list, tuple)) else kind or "round", False, k * s.rng.uniform(0.9, 1.1))

    def green(s, x, y, kind=None, pond=True):
        """A small park."""
        s.lawn(x + 3, y + 3, A_ - 6, A_ - 6)
        if pond:
            K.fountain(s.p, x + 42, y + 42, 1.6, 19)
        s.trees((x + 13, y + 14), (x + 70, y + 13), (x + 13, y + 68), (x + 40, y + 11), (x + 11, y + 41), kind=kind, k=0.85)
        s.trees((x + 72, y + 70), kind=kind, k=0.7)
        K.bench(s.p, x + 40, y + 70, 0, z=1.6)
        s.folk((x + 66, y + 42), (x + 26, y + 74))

    def terrace(s, x, y, c=("#E8433A", "#FFFFFF")):
        """Cafe tables under parasols."""
        for i, (a, b) in enumerate(((20, 22), (58, 20), (22, 60), (60, 58))):
            K.cafe_table(s.p, s.rng, x + a, y + b, 0.4, True, None, c if i != 3 else (c[1], c[0]))
        s.folk((x + 40, y + 40), (x + 76, y + 40))


# ---------------------------------------------------------------- landmarks
def liberty(p, x, y, z=0.0, k=1.5):
    st, cu = "#D8CDB4", "#6CC0A4"
    p.obj()
    p.box(x - 30, y - 30, z, 60, 60, 5, st, ribs(st, 10))
    p.box(x - 23, y - 23, z + 5, 46, 46, 5, shade(st, 0.1), ribs(st, 8))
    p.obj()
    pyramid(p, x - 17, y - 17, z + 10, 34, 26, st, top=0.76, tex=ribs(st, 7, rows=9))
    p.box(x - 15, y - 15, z + 35, 30, 30, 4, shade(st, 0.15))
    p.obj()
    Z = z + 39

    def folds(f, u, v, col, s):
        X, Y, _z = s.at
        a = np.floor(np.arctan2(Y - y, X - x) * 9) % 3 == 0
        return np.where(a & (f > 0), s.col(shade(cu, -0.34)), np.where(a, s.col(cu), col))
    p.tube(x, y, Z, 8.6 * k, 34 * k, cu, folds, r2=5.4 * k)
    p.tube(x, y, Z + 34 * k, 5.8 * k, 12 * k, cu, folds, r2=4.8 * k)
    p.ball(x, y, Z + 46 * k, 5.6 * k, 5.6 * k, 3.4 * k, cu)
    for i in range(9):                                                        # a fold of the robe from one shoulder down to the other side
        t = i / 8
        p.ball(x + (5 - 9 * t) * k * 0.7 + 3.4 * k, y - (5 - 9 * t) * k * 0.7 + 3.4 * k, Z + (45 - 17 * t) * k, 1.8 * k, 1.8 * k, 1.8 * k, shade(cu, 0.14))
        p.plain.add(p.pid)
    p.tube(x, y, Z + 47 * k, 2.2 * k, 5 * k, cu)
    p.ball(x, y, Z + 55 * k, 3.7 * k, 3.7 * k, 4.6 * k, shade(cu, 0.14))
    dk = shade(cu, -0.6)
    for e in (-1.4, 1.4):                                                     # eyes and a mouth
        p.box(x + 2.5 * k + e * 0.75, y + 2.5 * k - e * 0.75, Z + 55.4 * k, 1, 1, 1.4, dk)
    p.box(x + 2.5 * k, y + 2.5 * k, Z + 52.2 * k, 1, 1, 0.9, dk)
    p.tube(x, y, Z + 57.4 * k, 4.4 * k, 2.2 * k, cu)
    for i in range(7):                                                        # the seven rays
        a = math.radians(-81 + 27 * i)
        d, h = math.sin(a) * 0.7, math.cos(a)
        Q_.beam(p, (x + 4 * d * k, y - 4 * d * k, Z + (59 + 2 * h) * k), (x + 10 * d * k, y - 10 * d * k, Z + (59 + 9 * h) * k), 1.0, shade(cu, 0.2))
    Q_.beam(p, (x - 3.6 * k, y + 3.6 * k, Z + 44 * k), (x - 7 * k, y + 7 * k, Z + 66 * k), 2.1 * k, cu)       # the raised arm and the torch
    p.tube(x - 7.2 * k, y + 7.2 * k, Z + 66 * k, 1.3 * k, 6 * k, shade(cu, -0.2))
    p.tube(x - 7.2 * k, y + 7.2 * k, Z + 72 * k, 2 * k, 3 * k, "#E8B83A", r2=3.6 * k)
    p.ball(x - 7.2 * k, y + 7.2 * k, Z + 79 * k, 2.5 * k, 2.5 * k, 4.6 * k, "#FFC82E", shine=True)
    Q_.beam(p, (x + 4.4 * k, y - 4.4 * k, Z + 44 * k), (x + 7 * k, y - 3 * k, Z + 34 * k), 2.1 * k, cu)
    p.box(x + 6 * k, y - 5.4 * k, Z + 31 * k, 2.4 * k, 8 * k, 13 * k, shade(cu, 0.1))


def eiffel(p, x, y, z=0.0, H=166, c="#A8764A"):
    """An iron tower on four legs that lean together."""
    half = lambda t: 4 + 31 * (1 - t) ** 2.5 + 2 * (1 - t)
    p.obj()
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        p.box(x + a * 33 - 9, y + b * 33 - 9, z, 18, 18, 4, "#D8CDB4")
    n = H // 2
    tx = lattice(c, 6)
    for i in range(n):
        t = i / n
        w, zz = half(t), z + 4 + i * 2
        if t < 0.3:                                                           # the legs stand apart
            g = 13 - 14 * t
            for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                X, Y = x + (a * w if a < 0 else w - g), y + (b * w if b < 0 else w - g)
                p.box(X, Y, zz, g, g, 2, c, tx)
                p.plain.add(p.pid)
        else:
            p.box(x - w, y - w, zz, 2 * w, 2 * w, 2, c, tx)
            p.plain.add(p.pid)
    for t, e, h in ((0.19, 3, 6), (0.42, 3, 5), (0.93, 3, 4)):                 # decks
        w = half(t) + e
        zz = z + 4 + t * H
        p.box(x - w, y - w, zz, 2 * w, 2 * w, h, shade(c, 0.12), ribs(shade(c, 0.12), 3))
    w = half(0.12)                                                            # the great arches under the first deck
    for i in range(33):
        a = math.pi * i / 32
        r = w * 0.78
        for f in (0, 1):
            q = (x + r * math.cos(a), y + w - 1) if f == 0 else (x + w - 1, y + r * math.cos(a))
            p.ball(*q, z + 10 + (0.19 * H - 9) * math.sin(a), 1.3, 1.3, 1.3, shade(c, 0.15))
            p.plain.add(p.pid)
    p.tube(x, y, z + 4 + H, 2.6, 5, c)
    p.box(x - 0.7, y - 0.7, z + 9 + H, 1.4, 1.4, 14, shade(c, -0.2))


def clock_tower(p, x, y, z=0.0, H=112, c="#DDB878"):
    """A tall clock tower in golden stone, a long hall beside it."""
    p.obj()
    w = 25
    p.box(x - 2, y - 2, z, w + 4, w + 4, 9, shade(c, -0.1))
    p.box(x, y, z + 9, w, w, H - 9, c, ribs(c, 5, -0.22, 26, z))
    Z = z + H
    p.box(x - 2, y - 2, Z, w + 4, w + 4, 29, shade(c, 0.05), ribs(shade(c, 0.05), 28, -0.3))
    fc, ink, gold = "#FFFDF2", "#1E2A4A", "#E8B030"

    def face(f, u, v, col, s):
        a = np.where(f == 1, u - int(x + w / 2), u - int(y + w / 2)) + 0.0
        b = v - int(Z + 14)
        a = np.where(f == 2, -a, a)
        r = np.hypot(a, b)
        t = np.round((np.arctan2(a, b) / TAU * 12) % 12, 0) * TAU / 12
        tick = (r > 7.4) & (r < 9.6) & (np.abs(np.arctan2(np.sin(np.arctan2(a, b) - t), np.cos(np.arctan2(a, b) - t))) * r < 0.7)
        hand = ((np.abs(a) < 0.9) & (b >= 0) & (b < 8)) | ((np.abs(b + a * 0.0) < 0.9) & (a >= 0) & (a < 6))
        q = np.where(r < 10, np.where(hand | tick, s.col(ink), s.col(fc, True)), np.where(r < 12, s.col(gold), col))
        return np.where(f > 0, q, col)
    p.box(x - 3, y - 3, Z + 1.5, w + 6, w + 6, 26, c, face)
    p.box(x - 4, y - 4, Z + 27, w + 8, w + 8, 3, gold)
    Z += 30
    p.box(x, y, Z, w, w, 10, c, lambda f, u, v, col, s: np.where((f > 0) & (u % 5 > 1) & (v - int(Z) < 8) & (v - int(Z) > 1), s.col("#3A3240"), col))
    r = "#4A5A78"
    pyramid(p, x - 2, y - 2, Z + 10, w + 4, 20, r, top=0.45, tex=ribs(r, 3))
    pyramid(p, x + w / 2 - 7, y + w / 2 - 7, Z + 30, 14, 24, r)
    p.ball(x + w / 2, y + w / 2, Z + 54, 1.6, 1.6, 3, gold)


def hall(p, x, y, w, d, h, c, z=0.0, spikes=True):
    p.obj()
    p.box(x, y, z, w, d, h, c, lambda f, u, v, col, s: np.where((f > 0) & (u % 8 > 2) & (u % 8 < 7) & ((v % 20) > 5) & ((v % 20) < 17), s.col("#5A86A8"), np.where((f > 0) & ((u % 8 == 0) | (v % 20 == 0)), np.where(f == 1, s.col(shade(c, -0.2)), s.col(shade(c, -0.4))), col)))
    p.gable(x + 3, y + 3, z + h, w - 6, d - 6, 10, "#5A6A80", "x" if w > d else "y", wall=c, over=0)
    if spikes:
        for q in range(0, int(w) + 1, 16):
            p.box(min(x + q, x + w - 3), y + d - 3, z + h, 3, 3, 9, c)
        for q in range(0, int(d) + 1, 16):
            p.box(x + w - 3, min(y + q, y + d - 3), z + h, 3, 3, 9, c)


def pagoda(p, x, y, z=0.0, n=5, W=46, red="#D8402E", roof="#3E4A5E"):
    p.obj()
    p.box(x - W / 2 - 6, y - W / 2 - 6, z, W + 12, W + 12, 6, "#C8C2B4", ribs("#C8C2B4", 9))
    z += 6
    for i in range(n):
        w = W - 6 * i
        p.obj()
        h = 17 if i else 22

        def wall(f, u, v, col, s, w=w, z=z, h=h):
            b = v - int(z)
            e = u % 8
            m = np.where((e < 2) | (b < 2) | (b > h - 4), s.col(red), np.where((b > 4) & (b < h - 6), s.col("#FFE9B0", True), s.col("#FFF6E6")))
            dk = np.where((e < 2) | (b < 2) | (b > h - 4), s.col(shade(red, -0.24)), np.where((b > 4) & (b < h - 6), s.col("#F0CE88", True), s.col("#DCCFC0")))
            return np.where(f == 1, m, np.where(f == 2, dk, col))
        p.box(x - w / 2, y - w / 2, z, w, w, h, "#FFF6E6", wall)
        o = 9
        p.box(x - w / 2 - 3, y - w / 2 - 3, z + h - 3, w + 6, w + 6, 3, red)
        p.box(x - w / 2 - o, y - w / 2 - o, z + h, w + 2 * o, w + 2 * o, 2.4, shade(roof, -0.15))
        pyramid(p, x - w / 2 - o, y - w / 2 - o, z + h + 2.4, w + 2 * o, 10, roof, top=0.42, tex=ribs(roof, 3, -0.2))
        for a, b in ((-1, 1), (1, 1), (1, -1)):                               # corners that turn up
            p.ball(x + a * (w / 2 + o - 1), y + b * (w / 2 + o - 1), z + h + 4, 2.2, 2.2, 2.6, "#E8B030")
        z += h + 11
    pyramid(p, x - 11, y - 11, z - 3, 22, 9, roof)
    p.tube(x, y, z + 4, 1.4, 24, "#E8B030")
    for q in range(4):
        p.tube(x, y, z + 9 + 4 * q, 3.4 - 0.5 * q, 1.6, "#E8B030")


def torii(p, x, y, z=0.0, w=44, h=40, c="#E0452E"):
    """A gate, its opening to the left side of the page."""
    p.obj()
    for a in (0, w):
        p.tube(x + a, y, z, 4, 3, "#2A2A38")
        p.tube(x + a, y, z + 3, 2.7, h - 3, c)
    p.box(x - 4, y - 1.6, z + h - 13, w + 8, 3.2, 4, c)
    p.box(x + w / 2 - 2, y - 1.2, z + h - 9, 4, 2.4, 9, c)
    p.box(x - 8, y - 2.8, z + h, w + 16, 5.6, 4, c)
    p.box(x - 10, y - 3.6, z + h + 4, w + 20, 7.2, 3, "#2A2A38")


def arena(p, x, y, z=0.0, R=40, c="#E4C490"):
    """A great round theatre, half of its outer wall gone."""
    p.obj()
    p.tube(x, y, z, R + 2, 3, shade(c, -0.1))
    p.tube(x, y, z + 3, 20, 1.5, "#F2DCA8")
    n = 153

    def ring(r, i0, i1, tiers, t=4.0, H=17, col=c):
        for i in range(i0, i1):
            a = TAU * i / n
            q = i % 9
            for k in range(tiers):
                zz = z + 3 + k * H
                if q < 4:
                    p.box(x + r * math.cos(a) - t / 2, y + r * math.sin(a) - t / 2, zz, t, t, H, col)
                else:                                                         # an arch: dark, set back, closed above
                    p.box(x + (r - 1.2) * math.cos(a) - 1.4, y + (r - 1.2) * math.sin(a) - 1.4, zz, 2.8, 2.8, H, "#6A4636")
                    e = 6 if q in (4, 8) else 4
                    p.box(x + r * math.cos(a) - t / 2, y + r * math.sin(a) - t / 2, zz + H - e, t, t, e, col)
                p.plain.add(p.pid)
                p.box(x + (r + 0.8) * math.cos(a) - t / 2, y + (r + 0.8) * math.sin(a) - t / 2, zz + H - 1.6, t, t, 1.6, shade(col, 0.18))
                p.plain.add(p.pid)
    for j, h in ((25, 7), (30, 14), (34, 21)):                                # the rows of seats
        for i in range(n):
            a = TAU * i / n
            p.box(x + j * math.cos(a) - 3, y + j * math.sin(a) - 3, z, 6, 6, h, shade(c, -0.06 if j != 30 else 0.06))
            p.plain.add(p.pid)
    ring(R, 0, n, 2)
    k0, k1 = int(n * 0.235), int(n * 0.72)                                    # the high part stands to the left, broken off in steps
    ring(R, k0, k1, 4)
    ring(R, k0 - 9, k0, 3)
    ring(R, k1, k1 + 9, 3)


def bridge(p, y, z=0.0, c="#E2512E", t0=44, t1=164, H=138, deck=46):
    """A long red bridge on two towers that crosses the whole block along x."""
    d = 20
    p.obj()
    for t in (t0, t1):
        p.box(t - 9, y - 5, z - 4, 18, d + 10, 9, "#D8CDB4")
    p.obj()
    k = p.col("#F6F2E0")
    p.box(0, y, z + deck, N_, d, 3, "#5E6478", lambda f, u, v, col, s: np.where((f == 0) & (abs(v - int(y) - d // 2) < 1) & (u % 12 < 7), k, col))
    truss = lambda f, u, v, col, s: np.where((f > 0) & (((u + v) % 8 == 0) | ((u - v) % 8 == 0) | (v - int(z + deck - 8) > 6) | (v - int(z + deck - 8) < 1)), col, np.where(f > 0, s.col(shade(c, -0.4)), col))
    p.box(0, y - 1, z + deck - 8, N_, d + 2, 8, c, truss)
    for t in (t0, t1):
        p.obj()
        for b in (y - 4, y + d - 1):
            for q, (w, zz) in enumerate(((9, 0), (8, deck + 6), (7, deck + 38), (6, deck + 66))):
                top = (deck + 6, deck + 38, deck + 66, H)[q]
                p.box(t - w / 2, b, z + zz + (5 if q == 0 else 0), w, 5, top - zz - (5 if q == 0 else 0), c, ribs(c, 3, -0.14))
        for zz in (deck + 30, deck + 58, H - 8):
            p.box(t - 3, y, z + zz, 6, d, 7, shade(c, 0.08))
        p.box(t - 4, y - 5, z + H, 8, d + 10, 2.4, shade(c, 0.2))
    p.obj()
    for b in (y - 1.4, y + d + 1):                                            # the cables
        low, up = z + deck + 7, z + H
        for i in range(0, N_ + 1):
            if i < t0:
                h = z + deck + 4 + (up - z - deck - 4) * (i / t0) ** 1.35
            elif i > t1:
                h = z + deck + 4 + (up - z - deck - 4) * ((N_ - i) / (N_ - t1)) ** 1.35
            else:
                m = (i - (t0 + t1) / 2) / ((t1 - t0) / 2)
                h = low + (up - low) * m * m
            p.box(i, b, h - 1.2, 1.4, 1.4, 2.6, c)
            p.plain.add(p.pid)
            if i % 9 == 0 and abs(i - t0) > 5 and abs(i - t1) > 5:
                p.box(i, b + 0.3, z + deck + 2, 0.8, 0.8, h - z - deck - 2, shade(c, 0.1))
                p.plain.add(p.pid)


def stone_pyramid(p, x, y, w, h, c="#EBC27A", z=0.0):
    k, k2, k3 = shade(c, -0.12), shade(c, -0.34), shade(c, 0.24)

    def tex(f, u, v, col, s):
        r = v // 4
        m = (v % 4 == 0) | ((u + 3 * (r % 2)) % 7 == 0)
        e = (u * 13 + r * 29) % 17 == 0
        return np.where(m, np.where(f == 1, s.col(k), s.col(k2)), np.where(e & (f == 1), s.col(k3), col))
    p.obj()
    pyramid(p, x, y, z, w, h, c, tex)


def temple(p, x, y, w, d, z=0.0, c="#F2EAD8", nx=8, ny=5, h=30, roof=None):
    """Columns all round on three steps, a low gable above."""
    p.obj()
    for q in range(3):
        p.box(x - 6 + 2 * q, y - 6 + 2 * q, z + 2.4 * q, w + 12 - 4 * q, d + 12 - 4 * q, 2.4, c)
    z += 7.2
    p.box(x + 8, y + 8, z, w - 16, d - 16, h, shade(c, -0.3))
    p.obj()
    S = [(x + 3 + (w - 6) * i / (nx - 1), b) for i in range(nx) for b in (y + 3, y + d - 3)] + [(a, y + 3 + (d - 6) * i / (ny - 1)) for i in range(1, ny - 1) for a in (x + 3, x + w - 3)]
    for a, b in sorted(S, key=sum):
        p.tube(a, b, z, 2.7, h, c, lambda f, u, v, col, s: np.where((f > 0) & (u % 2 == 0), s.col(shade(c, -0.14)), col), r2=2.3)
        p.box(a - 3, b - 3, z + h - 2, 6, 6, 2, c)
    p.obj()
    z += h
    p.box(x - 1, y - 1, z, w + 2, d + 2, 7, c, lambda f, u, v, col, s: np.where((f > 0) & (v - int(z) > 2) & (v - int(z) < 6) & (u % 6 < 2), s.col(shade(c, -0.25)), col))
    p.gable(x, y, z + 7, w, d, 13, roof or shade(c, -0.05), "x" if w >= d else "y", wall=c, over=2)


def gate(p, x, y, z=0.0, c="#E6D2A4", w=80, d=24, h=48):
    """A city gate of twelve columns with horses and a chariot on top."""
    p.obj()
    p.box(x - 3, y - 3, z, w + 6, d + 6, 2, shade(c, -0.08))
    n = 6
    for i in range(n):
        a = x + 4 + (w - 8) * i / (n - 1)
        p.box(a - 2, y + 5, z + 2, 4, d - 10, h, shade(c, -0.1))
        for b in (y + 3, y + d - 3):
            p.tube(a, b, z + 2, 3.2, h, c, r2=2.7)
            p.box(a - 3.6, b - 3.6, z + h, 7.2, 7.2, 2, c)
    p.obj()
    p.box(x - 1, y - 1, z + h + 2, w + 2, d + 2, 9, c, lambda f, u, v, col, s: np.where((f > 0) & (v - int(z) > h + 5) & (v - int(z) < h + 9) & (u % 7 < 3), s.col(shade(c, -0.22)), col))
    p.box(x - 3, y - 3, z + h + 11, w + 6, d + 6, 2.4, shade(c, 0.12))
    p.box(x + 14, y + 2, z + h + 13, w - 28, d - 4, 9, c)
    p.box(x + 24, y + 4, z + h + 22, w - 48, d - 8, 4, c)
    g = "#5AA88A"
    p.obj()
    X, Y, Z = x + w / 2, y + d / 2, z + h + 26
    for i in range(4):                                                        # four horses abreast
        a = X - 10 + 6.6 * i
        for b in (Y + 1, Y + 8):
            p.box(a - 1, b, Z, 2, 1.6, 6, g)
        p.box(a - 1.8, Y, Z + 5, 3.6, 10, 5, g)
        p.box(a - 1.4, Y + 8, Z + 8, 2.8, 3.4, 7, g)
        p.box(a - 1.2, Y + 10, Z + 12, 2.4, 4, 3, shade(g, 0.12))
    p.box(X - 6, Y - 9, Z, 12, 6, 7, shade(g, -0.12))
    p.tube(X, Y - 6, Z + 6, 3, 12, g, r2=1.8)
    p.ball(X, Y - 6, Z + 20, 2, 2, 2.2, g)
    p.box(X + 3, Y - 6, Z + 6, 1, 1, 22, "#3E7A64")
    p.ball(X + 3.5, Y - 5.5, Z + 29, 2.4, 2.4, 2.4, "#E8B030")


def obelisk(p, x, y, z=0.0, H=150, w=17, c="#F4F0E6"):
    p.obj()
    p.box(x - w, y - w, z, 2 * w, 2 * w, 2, shade(c, -0.12))
    k = shade(c, -0.08)
    pyramid(p, x - w / 2, y - w / 2, z + 2, w, H, c, top=0.7, tex=lambda f, u, v, col, s: np.where((f > 0) & ((v % 6 == 0) | ((u + 4 * ((v // 6) % 2)) % 8 == 0)), np.where(f == 1, s.col(k), s.col(shade(k, -0.24))), col))
    e = w * 0.7
    pyramid(p, x - e / 2, y - e / 2, z + H + 2, e, 11, shade(c, 0.1))


def capitol(p, x, y, z=0.0, c="#F6F2EA"):
    """A white hall with a high dome; its long front looks to the left of the page."""
    g = lambda f, u, v, col, s: np.where((f > 0) & (u % 7 > 2) & (u % 7 < 6) & (v % 15 > 4) & (v % 15 < 12), s.col("#6A8AA8"), col)
    p.obj()
    p.box(x, y + 6, z, 78, 44, 4, shade(c, -0.08))
    p.box(x + 2, y + 8, z + 4, 74, 36, 28, c, g)
    p.box(x + 1, y + 7, z + 32, 76, 38, 3, c)
    p.box(x + 24, y + 6, z + 4, 30, 44, 30, c, g)
    for i in range(6):
        p.tube(x + 27 + 4.8 * i, y + 52, z + 4, 1.8, 26, c)
    p.box(x + 24, y + 48, z, 30, 7, 4, c)
    p.box(x + 23, y + 48, z + 30, 32, 7, 4, c)
    p.gable(x + 23, y + 5, z + 34, 32, 50, 9, shade(c, -0.05), "y", wall=c, over=0)
    X, Y = x + 39, y + 26
    p.obj()
    p.tube(X, Y, z + 34, 17, 10, c)
    p.tube(X, Y, z + 44, 14, 16, c, lambda f, u, v, col, s: np.where((np.floor(np.arctan2(s.at[1] - Y, s.at[0] - X) * 14 / TAU * 2) % 2 == 0) & (v - int(z) > 46) & (v - int(z) < 58), s.col(shade(c, -0.35)), col))
    p.tube(X, Y, z + 60, 15.5, 2.4, c)
    p.ball(X, Y, z + 62, 14, 14, 19, c, lambda f, u, v, col, s: np.where(np.floor(np.arctan2(s.at[1] - Y, s.at[0] - X) * 20 / TAU * 2) % 4 == 0, s.col(shade(c, -0.18)), col), cut=lambda a, b, h: h > z + 62)
    p.tube(X, Y, z + 80, 4, 8, c)
    p.tube(X, Y, z + 88, 3.6, 5, c, r2=0.6)
    p.tube(X, Y, z + 92, 1, 7, "#8A9AA8")


def windmill(p, x, y, z=0.0, c="#8A4A3A", cap="#3E5A4A"):
    p.obj()
    p.tube(x, y, z, 21, 10, "#C8643E", K.wall_tex("brick", "#C8643E", 0, 0, z))
    p.tube(x, y, z + 10, 19, 48, c, lambda f, u, v, col, s: np.where((v % 4 == 0) & (f > 0), s.col(shade(c, -0.22)), col), r2=11)
    p.tube(x, y, z + 25, 23, 2.4, "#F6E8D0")
    for i in range(20):
        a = TAU * i / 20
        p.box(x + 22 * math.cos(a) - 0.6, y + 22 * math.sin(a) - 0.6, z + 27, 1.2, 1.2, 6, "#FFFFFF")
    p.obj()
    p.ball(x, y, z + 58, 13, 13, 12, cap, cut=lambda a, b, h: h > z + 57)
    p.obj()                                                                   # the sails turn in the plane of the left side
    Y, Z = y + 18, z + 62
    Q_.beam(p, (x, y + 8, Z), (x, Y + 1, Z), 2.4, "#5A3A2A")
    for q in range(4):
        a = math.radians(24 + 90 * q)
        ca, sa = math.cos(a), math.sin(a)
        for r in range(5, 53):
            p.box(x + r * ca - 0.8, Y, Z + r * sa - 0.8, 1.8, 1.8, 1.8, "#7A4A2E")
            p.plain.add(p.pid)
            if r > 11:
                for e in range(2, 12):
                    if r % 5 == 1 or e in (6, 11):
                        p.box(x + r * ca - e * sa - 0.7, Y + 0.3, Z + r * sa + e * ca - 0.7, 1.4, 0.9, 1.4, "#FFF6E0")
                    else:
                        p.box(x + r * ca - e * sa - 0.8, Y, Z + r * sa + e * ca - 0.8, 1.6, 0.6, 1.6, "#E8433A" if e > 6 else "#F2DCC0")
                    p.plain.add(p.pid)


def campanile(p, x, y, z=0.0, H=98, c="#C8603E"):
    w = 24
    p.obj()
    p.box(x - 2, y - 2, z, w + 4, w + 4, 6, "#F0E6D2")
    p.box(x, y, z + 6, w, w, H, c, ribs(c, 6, -0.16))
    z += H + 6
    p.box(x - 2, y - 2, z, w + 4, w + 4, 3, "#F0E6D2")
    p.box(x, y, z + 3, w, w, 17, "#F6EEDC", lambda f, u, v, col, s: np.where((f > 0) & (np.where(f == 1, u - int(x), u - int(y)) % 6 > 1) & (v - int(z) > 4) & (v - int(z) < 17), s.col("#4A3A40"), col))
    p.box(x - 2, y - 2, z + 20, w + 4, w + 4, 3, "#F0E6D2")
    p.box(x + 1, y + 1, z + 23, w - 2, w - 2, 9, c)
    pyramid(p, x, y, z + 32, w, 30, "#5AA88A", tex=ribs("#5AA88A", 4))
    p.ball(x + w / 2, y + w / 2, z + 64, 2, 2, 3, "#E8B030")


def gondola(p, rng, x, y, along="x", z=-4.0):
    """A long black boat with raised ends and somebody at the oar."""
    z += bobs(x, y)
    p.obj()
    L = 46
    for i in range(L):
        t = i / (L - 1) * 2 - 1
        w = 8.5 * (1 - abs(t) ** 3.2) + 1.2
        h = 5 + 9 * max(0.0, abs(t) - 0.68) / 0.32
        zz = z + 6 * max(0.0, abs(t) - 0.75) / 0.25
        b = (x + i, y + 5 - w / 2, zz, 1.4, w, h - (zz - z)) if along == "x" else (x + 5 - w / 2, y + i, zz, w, 1.4, h - (zz - z))
        p.box(*b, "#26232E", None)
        p.plain.add(p.pid)
        if abs(t) < 0.6:
            b = (x + i, y + 5 - w / 2 + 1.4, z + 4.6, 1.4, max(1, w - 2.8), 0.8) if along == "x" else (x + 5 - w / 2 + 1.4, y + i, z + 4.6, max(1, w - 2.8), 1.4, 0.8)
            p.box(*b, "#C8323A" if abs(t) < 0.25 else "#8A5A34")
            p.plain.add(p.pid)
    a, b = (x + 37, y + 5) if along == "x" else (x + 5, y + 9)
    o = K.outfit(rng)
    o.update(top="#FFFFFF", stripe="#2A3A8A") if "stripe" in o else None
    K.person(p, rng, a, b, 1 if along == "x" else 0, "stand", z + 5, o)
    Q_.beam(p, (a + 3, b + 3, z + 22), (a + (8 if along == "x" else 6), b + (6 if along == "x" else 8), z - 1), 0.7, "#C88A4A")


def humpback(p, x, y, w, d, rise=15, c="#F0E6D2", along="x", z=0.0):
    """A stone bridge over a canal: w long, d wide; along: the way one walks."""
    p.obj()
    n = int(w)
    for i in range(n):
        t = (i + 0.5) / n * 2 - 1
        h = rise * (1 - t * t) + 1
        g = max(0.0, 1 - (t / 0.74) ** 2)
        lo = -6 + (rise + 1) * math.sqrt(g) if g > 0 else -7                  # the opening below
        lo = min(lo, h - 3)
        for b, e, up in ((0, d, 0), (0, 2, 6), (d - 2, 2, 6)):
            q = (x + i, y + b, z + (lo if not up else h), 1.05, e, h - lo if not up else up) if along == "x" else (x + b, y + i, z + (lo if not up else h), e, 1.05, h - lo if not up else up)
            p.box(*q, c if (i // 2) % 3 or up else shade(c, -0.08))
            p.plain.add(p.pid)


def setback(p, rng, x, y, c, floors, z=0.0, w=62, night=False, sp=True):
    """A tall tower of the old kind that steps back as it climbs (nobody's in particular)."""
    lit = "#FFE27A"
    p.obj()
    for i, (k, f) in enumerate(((1, 0.42), (0.78, 0.26), (0.56, 0.2), (0.34, 0.12))):
        q, h = w * k, max(1, round(floors * f)) * 9
        a, b = x + (w - q) / 2, y + (w - q) / 2

        def tex(f_, u, v, col, s, z=z):
            g = (f_ > 0) & (u % 6 > 1) & (u % 6 < 5) & ((v - int(z)) % 9 > 2) & ((v - int(z)) % 9 < 8)
            on = night & ((u // 6 * 7 + (v - int(z)) // 9 * 5 + (u // 6) * ((v - int(z)) // 9)) % 5 < 2)
            gl = np.where(on, s.col(lit, True), np.where(f_ == 1, s.col("#7CB4D8" if not night else "#3A4A7A"), s.col("#5A8AB4" if not night else "#2A3862")))
            return np.where(g, gl, np.where((f_ > 0) & (u % 6 == 0), np.where(f_ == 1, s.col(shade(c, 0.14)), s.col(shade(c, -0.14))), col))
        p.box(a, b, z, q, q, h, c, tex)
        p.box(a - 1, b - 1, z + h, q + 2, q + 2, 3, shade(c, 0.2))
        z += h + 3
    if sp:
        pyramid(p, x + w * 0.38, y + w * 0.38, z, w * 0.24, 22, "#5AA88A")
        p.box(x + w / 2 - 0.7, y + w / 2 - 0.7, z + 18, 1.4, 1.4, 20, "#8A90A0")


# ---------------------------------------------------------------- pieces of a kind of town
def mansard(s, x, y, w, d, floors, c=None, shop=None, look=0):
    """Pale stone, iron balconies, a steep roof of slate with little windows."""
    p, rng = s.p, s.rng
    top = s.house(x, y, w, d, floors, c or rng.choice(["#F2E2C0", "#F6EAD2", "#EAD8B8"]), look, shop, "flat", wall="plain", trim="#FFFFFF")
    p.obj()
    r = "#5A6884"
    p.box(x - 2, y - 2, top - 1, w + 4, d + 4, 4, "#FFF8EA")
    pyramid(p, x, y, top + 3, w, 20, r, d=d, top=0.7, tex=ribs(r, 4, -0.12))
    for face, L in ((1, w), (2, d)):
        n = max(1, int(L // 18))
        for i in range(n):
            m = (i + 0.5) * L / n
            a, b = (x + m - 4, y + d - 6) if face == 1 else (x + w - 6, y + m - 4)
            q = (8, 6) if face == 1 else (6, 8)
            p.box(a, b, top + 4, *q, 11, "#FFF8EA", lambda f, u, v, col, t, face=face, a=a, b=b: np.where((f == face) & (u - int(a if face == 1 else b) > 1) & (u - int(a if face == 1 else b) < 7) & (v - int(top) > 5) & (v - int(top) < 13), t.col("#FFE27A" if s.night else "#7CB4D8", s.night), col))
            p.box(a - 1, b - 1, top + 15, q[0] + 2, q[1] + 2, 2, r)
    for a, b in ((0.25, 0.3), (0.7, 0.35)):
        p.box(x + w * a, y + d * b, top + 20, 6, 10, 9, "#C8704E")


def canal_house(s, x, y, w, d, c, floors=3, face=1, fh=32):
    """Narrow and tall, its stepped gable to the canal."""
    p, rng = s.p, s.rng
    top = s.house(x, y, w, d, floors, c, 0 if face == 1 else 1, None, "flat", fh, "brick", "#FFFFFF")
    p.obj()
    p.gable(x + 1, y + 1, top, w - 2, d - 4, 17, "#C8583A", "y" if face == 1 else "x", wall=c, over=0, tex=K.roof_tex("#C8583A"))
    L = w if face == 1 else d
    for i in range(5):
        q = L - 6 * i * L / 30
        if q < 5:
            break
        a = (L - q) / 2
        if face == 1:
            p.box(x + a, y + d - 4, top + 5 * i, q, 5, 5, c)
            p.box(x + a - 0.6, y + d - 4.4, top + 5 * i + 4, q + 1.2, 6, 1.4, "#FFFFFF")
        else:
            p.box(x + w - 4, y + a, top + 5 * i, 5, q, 5, c)
            p.box(x + w - 4.4, y + a - 0.6, top + 5 * i + 4, 6, q + 1.2, 1.4, "#FFFFFF")


def tulips(p, x, y, w, d, z=1.6):
    C = ["#FF4A5A", "#FFC82E", "#FF8AC0", "#FF8A2E", "#B86AE8", "#FFFFFF"]
    p.obj(False)
    p.box(x, y, 0, w, d, z + 0.5, "#6A4A34")
    for j in range(int(d // 6)):
        for i in range(int(w // 5)):
            a, b = x + 3 + 5 * i, y + 3 + 6 * j
            p.box(a, b, z, 1, 1, 5, "#3FA04A")
            p.ball(a + 0.5, b + 0.5, z + 7, 1.9, 1.9, 2.4, C[j % len(C)])


def deco(s, x, y, w, d, floors, c, word=None):
    """A seaside hotel: pastel, rounded eyebrows over the windows, a fin with its name."""
    p = s.p
    top = s.house(x, y, w, d, floors, c, 0, None, "flat", 34, "plain", "#FFFFFF")
    p.obj()
    for f in range(1, floors + 1):
        z = f * 34 - 2
        p.box(x - 2, y + d, z, w + 5, 4, 2.4, "#FFFFFF")
        p.box(x + w, y - 2, z, 4, d + 5, 2.4, "#FFFFFF")
    a = x + w - 7
    p.box(a, y + d - 2, 18, 8, 8, floors * 34 + 16, shade(c, -0.22))
    if word:
        from .pix import text_cells
        k = p.col("#FFFFFF", True)
        cells = set()
        for i, ch in enumerate(word):
            cells |= {(u, v - 7 * i) for u, v in text_cells(ch)}
        zz = floors * 34 + 24

        def tex(f, u, v, col, q):
            m = np.zeros(u.shape, bool)
            for i, j in cells:
                m |= (f == 1) & (u == int(a) + 2 + i) & (v == int(zz) - 6 + j)
            return np.where(m, k, col)
        p.box(a, y + d + 5.2, 20, 8, 1, floors * 34 + 12, shade(c, -0.22), tex)
    return top


def pole(s, code, x, y, Z=0.0, H=52):
    """The flag of the place on a pole."""
    p = s.p
    rows, pal = _cells(code, 34)
    p.obj()
    p.tube(x, y, Z, 3, 3, "#C8C2B4")
    p.tube(x, y, Z + 3, 1, H, "#E8ECF4")
    p.ball(x, y, Z + H + 4, 1.8, 1.8, 1.8, "#E8B030")
    h, w = len(rows), len(rows[0])
    p.obj()
    keys = {k: p.col(c) for k, c in pal.items()}
    dark = {k: p.col(shade(c, -0.16)) for k, c in pal.items()}
    A = np.array([[keys[q] for q in r] for r in rows[::-1]])
    B = np.array([[dark[q] for q in r] for r in rows[::-1]])
    z0 = int(Z) + H - h + 1
    from . import anim
    wind = TAU * (anim.t() or 0) * anim.per_loop(1.2)
    for i in range(w):                                                        # it waves: every column a little higher and further out
        t = i / w
        up = round(1.7 * math.sin(t * 7.5 - wind) - 2 * t)
        sh = math.cos(t * 7.5 - wind) < -0.1

        def tex(f, u, v, col, q, i=i, up=up, sh=sh):
            j = np.clip(v - int(z0) - up, 0, h - 1)
            return (B if sh else A)[j, i]
        p.box(x + 1 + i, y - 0.8, z0 + up, 1.02, 1.6, h, "#FFFFFF", tex)
        p.plain.add(p.pid)


def _cells(code, w):
    """The flag as rows of letters, w wide."""
    from PIL import Image
    from .core import Doc
    from .export import render
    from .flagart import _main
    from .flags import flag_shapes, ratio
    U = 1000
    r = ratio(code)
    S = flag_shapes(code, 0, 0, U)
    h = max(12, round(w * r))
    doc = Doc(U, round(U * r), next((q.fill for q in S if q.fill), "#FFFFFF"))
    for q in S:
        doc.add("Flag", q)
    im = np.asarray(render(doc, max(w, h) * 6).convert("RGB").resize((w * 4, h * 4), Image.NEAREST), float)
    cs = _main(S)
    pal = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cs], float)
    D = np.stack([((im - q) ** 2).sum(-1) for q in pal]).argmin(0)
    V = np.stack([(D == i).reshape(h, 4, w, 4).sum((1, 3)) for i in range(len(cs))]).argmax(0)
    L = "abcdefghijklmnop"
    return ["".join(L[q] for q in row) for row in V], {L[i]: c for i, c in enumerate(cs)}


# ---------------------------------------------------------------- the cities
BRICKS = ["#B8583A", "#C87850", "#A8483A", "#D89A6A", "#8A5A4A"]


def new_york(s):
    p, rng = s.p, s.rng
    s.walls = BRICKS + ["#D8C8A8"]
    s.ground([(0, 0, A_ - 6, A_ - 6)])
    p.obj()
    p.box(8, 8, -6, 62, 62, 5, "#7AB85A")
    liberty(p, 39, 39, -1)
    s.house(F0 + 4, 4, 38, 40, 4, look=1, fh=34)
    s.house(F0 + 44, 6, 38, 38, 3, look=1)
    s.house(F0 + 4, 48, 38, 34, 2, shop=rng.choice(["PIZZA", "BAGELS", "DELI"]), look=0)
    s.house(F0 + 46, 48, 36, 34, 1, shop="JAZZ", look=1)
    setback(p, rng, 4, F0 + 4, rng.choice(["#D8B890", "#C8A080", "#B8A8A0"]), 14, w=44, night=s.night, sp=False)
    s.house(4, F0 + 50, 40, 32, 2, shop="BOOKS", look=0)
    s.house(50, F0 + 6, 32, 38, 2, look=0, shop="CAFE")
    s.trees((64, F0 + 66), k=0.8)
    s.green(F0, F0)
    s.cars(("taxi", "taxi", "car", "taxi", "van"))
    s.corners()
    s.folk((F0 + 8, A_ - 2), (66, F0 + 50))


def paris(s):
    p, rng = s.p, s.rng
    s.walls = ["#F2E2C0"]
    s.ground()
    s.lawn(3, 3)
    eiffel(p, 42, 42, 1)
    mansard(s, F0 + 4, 4, 38, 38, 3)
    mansard(s, F0 + 45, 4, 36, 38, 2)
    mansard(s, F0 + 4, 46, 76, 34, 2, shop="CAFE", look=0)
    mansard(s, 4, F0 + 4, 38, 38, 3)
    mansard(s, 46, F0 + 6, 34, 34, 2)
    mansard(s, 4, F0 + 46, 76, 34, 1, shop="BOULANGERIE", look=0)
    s.trees((F0 + 10, F0 + 10), (F0 + 74, F0 + 10), (F0 + 10, F0 + 74), k=0.8)
    s.terrace(F0, F0, ("#C8323A", "#FFFFFF"))
    s.cars(("car", "mini", "mini", "van"))
    s.corners()


def london(s):
    p, rng = s.p, s.rng
    s.walls = BRICKS
    s.ground([(F0 + 6, F0 + 6, N_, N_)])
    clock_tower(p, 48, 46)
    hall(p, 6, 8, 38, 70, 38, "#DDB878")
    hall(p, 46, 8, 34, 32, 38, "#DDB878")
    for i in range(3):
        s.house(F0 + 4 + 27 * i, 6, 25, 40, 3 - (i == 2), rng.choice(BRICKS), 0, None, "gable", 32, "brick", "#FFFFFF")
    s.house(F0 + 4, 50, 38, 32, 1, "#2E5A4A", 0, "PUB", "flat", wall="plank", trim="#FFE6A0")
    s.house(F0 + 46, 50, 36, 32, 1, "#A83A3A", 1, "TEA", "flat", wall="plank", trim="#FFFFFF")
    s.house(4, F0 + 4, 40, 38, 3, "#F2E8D8", 0, None, "gable", 32, "plain", "#33364A")
    s.house(47, F0 + 6, 34, 34, 2, None, 0, "BOOKS")
    s.house(4, F0 + 46, 40, 36, 2, None, 0, "FISH")
    s.trees((64, F0 + 62), k=0.85)
    Q_.boat(p, rng, F0 + 22, F0 + 50, -4 + bobs(F0 + 22, F0 + 50), "row")
    Q_.boat(p, rng, F0 + 40, F0 + 22, -4 + bobs(F0 + 40, F0 + 22), "sail")
    for q in (30, F0 + 30):                                                   # red buses with a deck on top
        bus(p, rng, drives(q, 1), A_ + 20)
    s.cars(("taxi", "mini", "car")) if False else None
    K.car(p, rng, A_ + 2, 20, 0, "car", "#26232E")
    K.car(p, rng, A_ + 21, F0 + 40, 2, "car", "#26232E")
    phone_box(p, F0 + 5, F0 + 1)
    s.corners()
    s.folk((66, F0 + 74), (A_ - 3, 40))


def bus(p, rng, x, y, c="#E0322E"):
    """A red bus with two decks, along x."""
    p.obj()
    n, w = 48, 17
    for a in (9, n - 10):
        p.box(x + a - 4, y + w - 1, 0, 8, 2, 8, "#26232E")
        p.box(x + a - 2, y + w + 0.6, 2, 4, 1, 4, "#C8D0DC")
    g, l = p.col("#8AD0F0"), p.col("#FFFFFF")
    g2 = p.col("#5AA0C8")

    def tex(f, u, v, col, s):
        a = np.where(f == 1, u - int(x), u - int(y))
        win = ((v > 13) & (v < 21)) | ((v > 27) & (v < 36))
        bar = np.where(f == 1, a % 8 < 1, (a < 2) | (a > w - 3))
        e = np.where(f == 1, (a > 1) & (a < n - 2), True)
        return np.where((f > 0) & win & ~bar & e, np.where(f == 1, g, g2), np.where((f > 0) & (v == 24), l, col))
    p.box(x, y, 3, n, w, 37, c, tex)
    p.box(x + 1, y + 1, 40, n - 2, w - 2, 2, shade(c, 0.1))
    for b in (2, w - 5):
        p.box(x + n, y + b, 6, 1, 3, 3, "#FFF2A0", shine=True)


def phone_box(p, x, y, c="#E0322E"):
    p.obj()
    g = p.col("#CDEEFF")

    def tex(f, u, v, col, s):
        a = np.where(f == 1, u - int(x), u - int(y))
        return np.where((f > 0) & (a % 4 > 0) & (a > 0) & (a < 11) & (v % 6 > 0) & (v > 5) & (v < 28), g, col)
    p.box(x, y, 0, 12, 12, 33, c, tex)
    p.box(x - 1, y - 1, 30, 14, 14, 3, c)
    p.box(x + 1, y + 1, 33, 10, 10, 3, shade(c, 0.1))


def tokyo(s):
    p, rng = s.p, s.rng
    s.walls = ["#F6F2EA", "#8AB8D8", "#E8D8C8", "#C8D0DC", "#F6A08A"]
    s.ground()
    s.lawn(3, 3)
    pagoda(p, 40, 40, 1)
    s.trees((13, 72), (72, 13), (74, 70), kind="blossom", k=0.95)
    s.house(F0 + 4, 4, 38, 38, 5, look=1, wall="panel", fh=34)
    s.house(F0 + 45, 5, 36, 38, 3, look=1, wall="panel", shop="MANGA")
    s.house(F0 + 4, 47, 38, 34, 2, look=0, shop="RAMEN")
    s.house(F0 + 46, 47, 36, 34, 1, look=1, shop="SUSHI")
    s.house(4, F0 + 4, 38, 38, 4, look=0, wall="panel")
    s.house(46, F0 + 5, 36, 36, 3, look=0, shop="KARAOKE", wall="panel")
    s.house(4, F0 + 46, 38, 34, 2, look=0, shop="ARCADE")
    s.trees((64, F0 + 62), kind="blossom", k=0.9)
    x, y = F0, F0
    s.lawn(x + 3, y + 3, A_ - 6, A_ - 6)
    p.obj(False)
    p.box(x + 30, y + 3, 0, 24, A_ - 6, 2.2, "#E8DCC4")
    torii(p, x + 21, y + 44, 1.8)
    s.trees((x + 12, y + 14), (x + 72, y + 14), (x + 12, y + 72), kind="blossom", k=0.9)
    s.trees((x + 73, y + 68), kind="pine", k=0.6)
    s.folk((x + 42, y + 66), (x + 42, y + 20))
    s.cars(("taxi", "mini", "car", "van"))
    s.corners()


def rome(s):
    p, rng = s.p, s.rng
    s.walls = ["#F0B878", "#E89A5E", "#F6CE94", "#D8805A", "#F2C8A0"]
    s.ground()
    arena(p, 43, 43)
    for x, y, w, d, f, sh in ((F0 + 4, 4, 38, 38, 3, None), (F0 + 45, 5, 36, 36, 2, None), (F0 + 4, 47, 38, 34, 1, "GELATO"), (F0 + 46, 47, 36, 34, 2, "PIZZA"), (4, F0 + 4, 38, 38, 3, None), (46, F0 + 5, 36, 36, 2, None), (4, F0 + 46, 38, 34, 1, "PASTA")):
        s.house(x, y, w, d, f, None, 0, sh, "gable" if not sh else "flat", 32, "plain", "#FFF2D8", "#D8694A")
    s.trees((64, F0 + 62), kind="pine", k=0.8)
    x, y = F0, F0
    K.fountain(p, x + 42, y + 42, 0, 24)
    s.trees((x + 12, y + 12), (x + 72, y + 12), (x + 12, y + 72), kind=["pine", "round"], k=0.75)
    s.folk((x + 72, y + 46), (x + 44, y + 74), (x + 72, y + 72))
    s.cars(("mini", "mini", "car", "taxi"))
    s.corners()


def san_francisco(s):
    p, rng = s.p, s.rng
    V = ["#F6A0B8", "#8AC8E8", "#FFE08A", "#A8E0C0", "#C8A8F0", "#FFB88A", "#F6F2EA"]
    s.walls = V
    s.ground([(0, 0, N_, A_ - 4)])
    bridge(p, 26, -4)
    Q_.boat(p, rng, 84, 58, -4 + bobs(84, 58), "sail")
    Q_.boat(p, rng, 150, 60, -4 + bobs(150, 60), "sail")
    C = rng.sample(V, 6)
    for i in range(3):
        s.house(5 + 26 * i, F0 + 4, 24, 36, 2, C[i], 0, None, "gable", 32, "plank", "#FFFFFF", "#7A6A8A")
        s.house(5 + 26 * i, F0 + 45, 24, 34, 1, C[(i + 3) % 6], 0, None, "gable", 34, "plank", "#FFFFFF", "#5A6478")
    s.green(F0, F0, kind=["round", "pine"])
    cable_car(p, rng, drives(F0 + 22, 1), A_ + 20)
    K.car(p, rng, drives(18, -1), A_ + 2, 3, "car")
    K.car(p, rng, A_ + 21, F0 + 34, 2, "mini")
    s.lamps((A_ - 4, F0 + 4), (F0 + 4, F0 + 4))


def cable_car(p, rng, x, y):
    p.obj()
    n, w = 46, 16
    p.box(x + 4, y + 1, 1, n - 8, w - 2, 4, "#26232E")
    c = "#A8323A"
    p.box(x, y, 5, n, w, 9, c, lambda f, u, v, col, s: np.where((f > 0) & (v == 12), s.col("#FFE08A"), col))
    p.box(x + 14, y + 1, 14, n - 28, w - 2, 15, "#FFF2D8", lambda f, u, v, col, s: np.where((f > 0) & (u % 6 > 0) & (v > 17) & (v < 26), s.col("#7CB4D8"), col))
    for a in (1, 12, n - 13, n - 2.6):
        for b in (1, w - 2.6):
            p.box(x + a, y + b, 14, 1.6, 1.6, 15, "#C88A4A")
    for a in (7, n - 9):
        K.person(p, rng, x + a, y + w / 2, 0, "stand", 8, K.outfit(rng))
    p.box(x - 1, y - 1, 29, n + 2, w + 2, 2.6, c)
    p.box(x + 8, y + 3, 31.6, n - 16, w - 6, 4, "#FFF2D8", lambda f, u, v, col, s: np.where((f > 0) & (u % 5 > 1) & (v > 32) & (v < 35), s.col("#7CB4D8"), col))
    p.box(x + 7, y + 2, 35.6, n - 14, w - 4, 2, c)


def cairo(s):
    p, rng = s.p, s.rng
    s.walls = ["#F2D29A", "#E8BE82", "#F6E0B4", "#D8A46A"]
    s.pave = "#F0D49A"
    s.road = "#D8B47A"
    s.ground([(F0 + 8, F0 + 8, N_, N_)])
    stone_pyramid(p, 2, 2, 82, 74)
    stone_pyramid(p, F0 - 14, 0, 60, 54)
    stone_pyramid(p, F0 + 46, 14, 36, 32)
    for x, y, w, d, f, sh in ((4, F0 + 4, 38, 38, 2, None), (46, F0 + 6, 34, 34, 1, None), (4, F0 + 46, 40, 34, 1, "SPICE"), (F0 + 40, 54, 38, 28, 1, "TEA")):
        s.house(x, y, w, d, f, None, 0, sh, "flat", 32, "plain", "#FFF2D8")
    s.trees((F0 + 14, F0 + 12), (F0 + 70, F0 + 6), (F0 + 6, F0 + 60), (62, F0 + 60), (F0 + 26, 72), kind="palm", k=0.95)
    Q_.boat(p, rng, F0 + 30, F0 + 40, -4 + bobs(F0 + 30, F0 + 40), "sail")
    camel(p, 26, A_ + 14)
    camel(p, F0 + 26, A_ + 20)
    s.folk((60, A_ + 12), (F0 - 10, F0 + 30), (F0 + 72, A_ + 30))


def camel(p, x, y, c="#D89A58"):
    p.obj()
    for a in (0, 16):
        for b in (0, 5):
            p.box(x + a, y + b, 0, 3, 3, 12, shade(c, -0.08))
    p.box(x - 1, y - 0.5, 11, 22, 9, 9, c)
    p.ball(x + 9, y + 4, 21, 6, 4, 6, shade(c, 0.06))
    p.box(x + 4, y - 1, 13, 10, 10, 8, "#D8403A", lambda f, u, v, col, s: np.where((f > 0) & (v % 4 == 0), s.col("#FFD23A"), col))
    p.box(x + 20, y + 2, 16, 5, 5, 6, c)
    p.box(x + 23, y + 2, 18, 4, 5, 15, c)
    p.box(x + 23, y + 1.6, 31, 10, 5.6, 5, shade(c, 0.08))
    p.box(x + 29, y + 7, 34, 1.6, 0.6, 1.6, "#26232E")
    p.box(x + 23, y + 2, 36, 2, 1.4, 2.6, c)
    p.box(x + 23, y + 5, 36, 2, 1.4, 2.6, c)


def miami(s):
    p, rng = s.p, s.rng
    P = ["#FFB0C8", "#A0E4E0", "#FFE6A0", "#C8B8F6", "#FFC8A0", "#B8F0D0"]
    rng.shuffle(P)
    s.walls = P
    s.wet = "#2EC0D8"
    s.ground([(F0 + 34, F0 - 2, N_, N_)])
    deco(s, 4, 4, 74, 40, 4, P[0], "HOTEL")
    deco(s, 6, 50, 34, 30, 2, P[1])
    deco(s, 46, 50, 34, 30, 1, P[2])
    deco(s, F0 + 4, 6, 36, 40, 3, P[3], "BAR")
    deco(s, F0 + 45, 8, 36, 38, 2, P[4])
    deco(s, 4, F0 + 6, 38, 38, 3, P[4], "SUN")
    deco(s, 47, F0 + 8, 34, 34, 2, P[5])
    s.house(4, F0 + 48, 40, 32, 1, P[1], 0, "CUBANO", "flat", 34, "plain", "#FFFFFF")
    p.obj(False)
    sand = "#F6DCA4"
    p.box(F0 - 2, F0 + 2, 0, 37, A_ - 2, 1.2, sand, lambda f, u, v, col, q: np.where((f == 0) & ((u * 7 + v * 13 + (u * v) % 5) % 23 == 0), q.col(shade(sand, -0.12)), col))
    for i, (a, b) in enumerate(((10, 22), (22, 46), (9, 68))):
        K.parasol(p, F0 + a, F0 + b, 1, ["#F0483A", "#FFC82E", "#2E9BE8"][i])
        K.lounger(p, rng, F0 + a - 2, F0 + b + 6, 1)
    s.trees((F0 + 8, A_ - 8), (F0 + 40, 64), (F0 + 66, 60), (72, F0 + 60), (52, F0 + 74), (A_ - 6, 46), (F0 + 26, F0 + 10), kind="palm", k=0.95)
    Q_.boat(p, rng, F0 + 42, F0 + 44, -4 + bobs(F0 + 42, F0 + 44), "sail")
    Q_.bust(p, rng, F0 + 60, F0 + 20, -5) if False else None
    s.cars(("car", "mini", "taxi", "ice"))
    s.folk((F0 + 6, F0 + 4), (60, A_ - 2))


def amsterdam(s):
    p, rng = s.p, s.rng
    s.walls = BRICKS
    s.ground([(0, A_ + 4, N_, F0 - 4)], streets=False)
    s.lawn(3, 3, A_ - 6, A_ - 6)
    windmill(p, 34, 34, 1)
    tulips(p, 4, 62, 72, 18)
    C = ["#A8483A", "#5A6A5A", "#C87850", "#7A4A5A", "#D8A060", "#4A5A7A", "#B8583A", "#8A6A4A"]
    rng.shuffle(C)
    for i in range(4):
        canal_house(s, A_ + 8 + 29 * i, 34, 27, 42, C[i], rng.choice([3, 3, 4]) if i else 3)
    for i in range(3):
        canal_house(s, 6 + 28 * i, F0 + 12, 26, 38, C[4 + i], 2 + (i == 0))
    humpback(p, A_ + 14, A_ + 0, R_, 20, 12, "#D8A07A", "y")
    Q_.boat(p, rng, 22, A_ + 14, -4 + bobs(22, A_ + 14), "row")
    Q_.boat(p, rng, F0 + 30, A_ + 12, -4 + bobs(F0 + 30, A_ + 12), "row")
    x, y = F0, F0
    s.lawn(x, y + 14, A_ - 4, A_ - 18)
    tulips(p, x + 4, y + 52, 70, 24)
    s.trees((x + 10, y + 26), (x + 40, y + 24), (x + 70, y + 26), k=0.8)
    for a, b in ((A_ - 4, F0 + 4), (F0 + 44, F0 + 6), (F0 + 30, A_ - 2), (20, F0 + 4)):
        bike(p, rng, a, b, z=0)
    s.folk((A_ + 24, A_ - 4), (F0 + 20, F0 + 46), (A_ + 22, F0 + 26), (70, A_ - 3))
    s.trees((14, F0 + 66), (44, F0 + 68), (72, F0 + 66), k=0.8)
    s.lamps((F0 + 4, F0 + 6), (A_ + 6, F0 + 6))


def bike(p, rng, x, y, z=0.0):
    c = rng.choice(["#E8433A", "#2E9BE8", "#22A884", "#FFC82E", "#26232E"])
    p.obj()
    for a in (0, 14):
        for i in range(18):
            t = TAU * i / 18
            p.box(x + a + 5 * math.cos(t), y, z + 5.6 + 5 * math.sin(t), 1.2, 1, 1.2, "#26232E")
            p.plain.add(p.pid)
    for q, r in (((0, 5.6), (4, 12)), ((4, 12), (12, 12)), ((4, 12), (7, 5.6)), ((7, 5.6), (12, 12)), ((7, 5.6), (0, 5.6)), ((14, 5.6), (11.6, 15))):
        Q_.beam(p, (x + q[0] + 0.6, y + 0.5, z + q[1]), (x + r[0] + 0.6, y + 0.5, z + r[1]), 0.8, c)
    p.box(x + 1, y - 1, z + 13, 6, 3, 1.6, "#5A3A2A")
    p.box(x + 11, y - 3, z + 15, 1.4, 7, 1.4, "#5A5E70")


def athens(s):
    p, rng = s.p, s.rng
    s.walls = ["#FFFFFF", "#FBF6EC", "#FFF8E8"]
    s.ground([(F0 + 14, F0 + 14, N_, N_)])
    k = "#C8B08A"
    p.obj()                                                                   # the rock
    rock = lambda f, u, v, col, q: np.where((f > 0) & ((u * 5 + v * 3 + (u // 7) * (v // 5)) % 13 < 2), np.where(f == 1, q.col(shade(k, -0.18)), q.col(shade(k, -0.42))), col)
    pyramid(p, -6 + 6, 0, 0, A_ + 26, 26, k, rock, d=A_, top=0.8)
    p.obj(False)
    p.box(12, 9, 26, A_ + 2, A_ - 18, 1.2, "#D8C8A0")
    temple(p, 21, 17, 74, 46, 27, h=32)
    s.trees((14, 66), (100, 20), (101, 60), kind="pine", k=0.55)
    bl = "#3A7AC8"
    for x, y, w, d, f, sh in ((F0 + 12, 6, 34, 36, 2, None), (F0 + 49, 8, 32, 34, 1, None), (F0 + 10, 48, 34, 32, 1, None), (F0 + 48, 48, 34, 32, 2, "GYROS"), (4, F0 + 4, 38, 38, 2, None), (46, F0 + 6, 34, 34, 1, None), (4, F0 + 46, 38, 34, 1, "OLIVES")):
        top = s.house(x, y, w, d, f, None, 0, sh, "flat", 32, "plain", bl)
        if rng.random() < 0.0:
            p.ball(x + w / 2, y + d / 2, top, 12, 12, 12, bl)
    s.trees((64, F0 + 62), (F0 + 7, F0 + 7), (F0 + 74, F0 + 7), k=0.75)
    Q_.boat(p, rng, F0 + 26, F0 + 44, -4 + bobs(F0 + 26, F0 + 44), "sail")
    s.cars(("mini", "taxi", "car"))
    s.folk((F0 + 40, F0 + 6), (60, F0 + 78))


def washington(s):
    p, rng = s.p, s.rng
    s.walls = ["#C8705A", "#D8B890", "#B8583A", "#F2E8D8"]
    s.ground()
    s.lawn(3, 3)
    obelisk(p, 40, 40, 1, 142)
    for i in range(10):                                                       # a ring of flags
        a = TAU * i / 10 + 0.3
        q = (40 + 28 * math.cos(a), 40 + 28 * math.sin(a))
        p.obj()
        p.box(*q, 1, 1.2, 1.2, 22, "#E8ECF4")
        p.box(q[0] + 1, q[1], 15, 9, 1, 7, "#FFFFFF", lambda f, u, v, col, t, q=q: np.where((u - int(q[0]) < 5) & (v > 18), t.col("#2A3A8A"), np.where(v % 2 == 0, t.col("#D8323A"), col)))
    s.lawn(F0 + 3, 3, A_ - 6, A_ - 6)
    capitol(p, F0 + 3, 12, 1.4)
    s.trees((F0 + 10, 74), (F0 + 70, 74), kind="blossom", k=0.75)
    for i in range(3):
        s.house(5 + 26 * i, F0 + 4, 24, 36, 3 - (i == 2), None, 0, None, "flat", 32, "brick", "#FFFFFF")
    s.house(5, F0 + 46, 38, 34, 2, "#F2E8D8", 0, "MUSEUM", wall="panel")
    s.trees((62, F0 + 58), (62, F0 + 76), kind="blossom", k=0.75)
    x, y = F0, F0
    s.lawn(x + 3, y + 3, A_ - 6, A_ - 6)
    p.obj(False)
    p.box(x + 26, y + 8, 0, 32, A_ - 16, 2.4, "#E8E0D0")
    p.box(x + 29, y + 11, 0, 26, A_ - 22, 2.8, "#5AB4E8", lambda f, u, v, col, q: np.where((f == 0) & ((u + 3 * v) % 29 < 4) & (v % 6 == 0), q.col("#CDEEFF"), col))
    s.trees((x + 13, y + 14), (x + 13, y + 42), (x + 13, y + 70), (x + 71, y + 14), (x + 71, y + 42), kind="blossom", k=0.8)
    s.folk((x + 71, y + 66), (x + 64, y + 74))
    s.cars(("car", "taxi", "van", "car"))
    s.corners()


def venice(s):
    p, rng = s.p, s.rng
    s.walls = ["#F0B078", "#E88A6A", "#F6D09A", "#D86A52", "#F2C0A8", "#E8D0A8"]
    s.wet = "#3AB0B8"
    s.ground([(0, A_ + 2, N_, F0 - 2), (A_ + 6, F0 - 2, N_, N_)], streets=False)
    campanile(p, 14, 14)
    T = "#D8694A"
    s.house(46, 6, 36, 34, 2, None, 0, None, "gable", 32, "plain", "#FFFFFF", T)
    s.house(46, 44, 36, 34, 1, None, 0, "GELATO", "flat", 32, "plain", "#FFFFFF")
    K.cafe_table(p, rng, 22, 62, 0.4, True, None, ("#22A884", "#FFFFFF"))
    for i, (w, f) in enumerate(((38, 3), (38, 2), (40, 3))):
        s.house(A_ + 6 + 40 * i, 8, w - 1, 66, f, s.walls[(i * 2 + 1) % 6], 0, None, "gable" if i != 1 else "flat", 32, "plain", "#FFFFFF", T)
    s.house(4, F0 + 6, 40, 36, 2, None, 0, None, "gable", 32, "plain", "#FFFFFF", T)
    s.house(47, F0 + 6, 36, 36, 1, None, 0, "MASKS", "flat", 32, "plain", "#FFFFFF")
    s.house(4, F0 + 46, 40, 34, 1, None, 0, None, "gable", 32, "plain", "#FFFFFF", T)
    s.trees((64, F0 + 64), k=0.8)
    humpback(p, A_ - 14, A_ - 2, R_ + 4, 20, 15, "#F6EEDC", "y")
    gondola(p, rng, 6, A_ + 14)
    gondola(p, rng, F0 + 8, A_ + 14)
    gondola(p, rng, F0 - 6, F0 + 34)
    gondola(p, rng, A_ + 14, F0 + 16, "y") if rng.random() < 0.5 else gondola(p, rng, F0 + 30, F0 + 62)
    for a, b in ((A_ + 1, F0 + 40), (A_ + 1, F0 + 52), (50, A_ - 1), (F0 + 70, A_ - 1), (F0 + 30, A_ - 1)):       # striped mooring poles
        p.obj()
        p.tube(a, b, -5, 1.6, 26, "#FFFFFF", lambda f, u, v, col, t: np.where(v % 6 < 3, t.col("#D8323A"), col))
        p.ball(a, b, 22, 2, 2, 2, "#E8B030")
    s.folk((26, 78), (72, F0 + 56), (F0 + 44, A_ - 5))


def berlin(s):
    p, rng = s.p, s.rng
    s.walls = ["#F0C890", "#D8D0C0", "#E8A088", "#A8C0D0", "#F2E2B8"]
    s.ground()
    gate(p, 2, 46)
    s.trees((12, 12), (34, 12), (56, 12), (76, 12), k=0.95)
    s.house(F0 + 4, 4, 38, 38, 4, wall="plain", look=1, trim="#FFFFFF", fh=32)
    s.house(F0 + 45, 5, 36, 38, 3, wall="plain", look=1, trim="#FFFFFF", fh=32)
    s.house(F0 + 4, 47, 38, 34, 1, shop="DONER", look=0)
    s.house(F0 + 46, 47, 36, 34, 2, shop="TECHNO", look=1)
    s.house(4, F0 + 4, 38, 38, 2, wall="plain", trim="#FFFFFF", fh=32, roof="gable", rc="#C8583A")
    s.house(46, F0 + 5, 36, 36, 1, shop="KIOSK", trim="#FFFFFF", fh=32)
    s.house(4, F0 + 46, 38, 34, 1, shop="CURRY", look=0)
    s.trees((64, F0 + 62), k=0.85)
    s.green(F0, F0)
    s.cars(("mini", "car", "taxi", "van"))
    s.corners()
    s.folk((20, 74), (60, 76))


#        name on the poster: (draw, country line, where, country code, flag, landmarks, the colours that go with it, can be night)
CITIES = {
    "New York": (new_york, "UNITED STATES", "41 N / 74 W", "US", "Statue Of Liberty", ["#2E6AB0", "#E8B030"], True),
    "Paris": (paris, "FRANCE", "49 N / 2 E", "FR", "Eiffel Tower", ["#D8404A", "#2A3A8A"], False),
    "London": (london, "UNITED KINGDOM", "52 N / 0 E", "GB", "Big Ben And Red Buses", ["#D8322E", "#22386A"], True),
    "Tokyo": (tokyo, "JAPAN", "36 N / 140 E", "JP", "Pagoda And Cherry Blossom", ["#E0452E", "#FF9AC0"], True),
    "Rome": (rome, "ITALY", "42 N / 12 E", "IT", "Colosseum", ["#C8583A", "#2E8C5A"], True),
    "San Francisco": (san_francisco, "UNITED STATES", "38 N / 122 W", "US", "Golden Gate Bridge", ["#E2512E", "#2E7AB8"], False),
    "Cairo": (cairo, "EGYPT", "30 N / 31 E", "EG", "Pyramids", ["#D8903A", "#2E8CA8"], False),
    "Miami": (miami, "UNITED STATES", "26 N / 80 W", "US", "Art Deco Hotels And Palm Trees", ["#FF5A9A", "#1EB0C0"], True),
    "Amsterdam": (amsterdam, "NETHERLANDS", "52 N / 5 E", "NL", "Canal Houses And Windmill", ["#FF7A2E", "#2E7A5A"], False),
    "Athens": (athens, "GREECE", "38 N / 24 E", "GR", "Parthenon", ["#2A6AC8", "#D8A85A"], False),
    "Washington DC": (washington, "UNITED STATES", "39 N / 77 W", "US", "Washington Monument And Capitol", ["#C8323A", "#2A3A8A"], False),
    "Venice": (venice, "ITALY", "45 N / 12 E", "IT", "Canals And Gondolas", ["#D8543E", "#1E8C94"], False),
    "Berlin": (berlin, "GERMANY", "53 N / 13 E", "DE", "Brandenburg Gate", ["#E8B030", "#C8323A"], True),
}


def block(rng, name, w, h, ox, oy, night=False, flag=True):
    """The block of a city on a w x h grid of pixels, (ox, oy) its far corner."""
    draw, _c, _w, code, _l, _cols, _n = CITIES[name]
    p = Pix(w, h, ox, oy, I.THEMES["night"][4] if night else None)
    p.clip = None if _t()[0] is None else (-0.01, -0.01, N_ + 0.01, N_ + 0.01)
    s = City(p, rng, night=night)
    draw(s)
    if flag:
        flat = [q for q in s.roofs if q[0] and q[1]] or [q for q in s.roofs if q[0]]
        if flat:                                                              # on the highest flat roof to the left, clear of the street
            _f, _l, top, x, y, w_, d = max(flat, key=lambda q: q[2])
            pole(s, code, x + 5, y + d - 6, top)
        else:
            pole(s, code, F0 + 6, N_ - 6, 0, 60)
    p.finish()
    return p


HOME = {"US-NY": ["New York"], "US-CA": ["San Francisco"], "US-FL": ["Miami"], "US-DC": ["Washington DC"], "JP-13": ["Tokyo"], "DE-BE": ["Berlin"], "GB-ENG": ["London"], "IT-62": ["Rome"], "IT-34": ["Venice"], "NL-NH": ["Amsterdam"]}


def cities_of(codes):
    """The cities there is a poster of in some countries and states."""
    return [n for n, q in CITIES.items() if q[3] in codes or any(n in HOME.get(c, ()) for c in codes)]


def city_poster(rng, W, H, pal=None, city=None):
    from . import geoart51 as b
    from .core import luminance
    from .flags import _name
    from .geoart import _out
    ch = rng.choice
    if not city:                                                              # countries picked under Customize or in a search: theirs
        from .flags import chosen
        from .params import subject
        city = subject(getattr(rng, "seed_no", None) or rng.randrange(10 ** 7), cities_of(chosen()) or CITIES)
    _d, country, where, code, mark, tint, dark = CITIES[city]
    night = dark and rng.random() < 0.22
    tall, wide = H > W * 1.1, W > H * 1.1
    if night:
        paper, ink = ch([("#14122A", "#F6F0E0"), ("#0F0E13", "#F1EFE6"), ("#1A1A3E", "#FFE08A")])
    else:
        paper, ink = ch([("#E9E6DC", "#141316"), ("#F0E9DA", "#141316"), ("#D8DAD6", "#141316"), ("#F0E9DA", ch([c for c in tint if luminance(c) < 0.3] or ["#141316"])), (ch(tint), "#FFF8EA"), (ch(tint), "#17131F")])
        if max(luminance(paper), luminance(ink)) + 0.05 < 2.6 * (min(luminance(paper), luminance(ink)) + 0.05):
            paper, ink = "#F0E9DA", "#141316"
    q = b.Page(W, H, paper, ink)
    m = q.m
    M, hh = m * 0.05, m * 0.0165
    top, bot = M + hh * 2.5, H - M - hh * 2.5
    word = city.upper().replace(" DC", "")
    L = [word] if len(word) < 11 or wide else word.split()
    lay = ch(["top", "top", "echo", "low"])
    # how large a pixel: the block is 2 N wide and about N + 170 high
    tw = 2 * N_ + 8
    high = N_ + 170
    if tall:
        cell = (W - M * 1.1) / tw
        k = (bot - top) * (0.2 if len(L) == 1 else 0.27)
    else:
        k = (bot - top) * (0.3 if len(L) == 1 else 0.36)
        cell = min((W - 2 * M) / tw, (bot - top) * (0.94 if lay != "low" else 0.86) / high)
    cell = min(cell, (bot - top - (k * 0.55 if tall else 0)) / high)
    gap = m * 0.014

    def name(y0, y1, hol=False):
        r = (y1 - y0 - gap * (len(L) - 1)) / len(L)
        for i, t in enumerate(L):
            P = q.word(t, M, y0 + i * (r + gap), W - M, y0 + i * (r + gap) + r)
            q.hollow(P, m * 0.003) if hol else q.put(P)
    bw = cell * tw
    if lay == "echo":
        n = (5 if tall else 4) if len(L) == 1 else 4 if tall else 3
        r = (bot - top) / n
        for i in range(n):
            name(top + i * r + r * 0.04, top + (i + 1) * r - r * 0.04, i % 2 == 1)
        y1 = (top + bot) / 2 + cell * high / 2
    elif lay == "top":
        name(top, top + k)
        y1 = bot - ((bot - top - k * 0.6 - cell * high) * 0.35 if tall else 0)
    else:
        name(bot - k, bot)
        y1 = bot - k * (0.62 if tall else 0.5)
        y1 = max(y1, top + cell * high)
    q.doc.layer("City")
    w, h = tw, high + 26
    p = block(rng, city, w, h, w // 2, h - N_ - 24, night)
    x0, y0 = W / 2 - bw / 2, y1 - h * cell
    from . import anim
    y0 -= cell * round(3 * anim.wave(anim.per_loop(5)))                       # the block floats, in a video
    p.draw(q.doc, "City", cell, x0, y0)
    q.doc.layer("Type")
    for y, T in ((M, [word, country, where]), (H - M - hh, [mark.upper(), "ISOMETRIC CITY", "NO %02d" % (list(CITIES).index(city) + 1)])):
        c = (W - 2 * M) / 3
        for i, t in enumerate(T):
            q.text(t, M + c * i, y, q.fits(t, c * 0.94, hh))
    nt = " At Night" if night else ""
    tags = [city.lower(), f"{city.lower()} poster", _name(code).lower(), mark.lower(), "city poster", "travel poster", "isometric", "pixel art", "8 bit", "landmark", "skyline", "travel", "tourism", "vacation", "typography", "brutalist", "retro game", "city", "map", "print"]
    title = ch([f"{city}{nt} Travel Poster, Isometric Pixel Art City With {mark}, Bold Typography, Retro 8 Bit Print", f"Isometric Pixel Art {city}{nt} With {mark}, Tiny Streets And Cars, Modern Typography City Poster"])
    inf = _out("city_poster", f"{city} isometric pixel city poster", title, [f"{city} Pixel Art City Poster", f"Isometric {city} Travel Print"], f"A block of {city} in isometric pixels with its name in big type.", tags, [paper, ink] + tint, paper)
    inf["tags"] = [t for t in inf["tags"] if t not in ("abstract", "geometric", "background", "modern art")]
    inf["own_page"] = True
    return q.doc, inf


def peek():
    """What each one shows, for the search."""
    return {n: f"{n} {q[1]} {q[4]}" for n, q in CITIES.items()}


STYLES = {"city_poster": "City posters (isometric pixel landmarks)"}
GENERATORS = {"city_poster": city_poster}
