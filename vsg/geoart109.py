"""Soft blobs that go round like a barrel on its side: the group of geoart102, but turning about a line that lies across the page. They all turn
together, as one thing, so none ever comes nearer to another; each also tumbles a little by itself. Their light and dots are those of geoart102."""
import math

import numpy as np

from . import anim, clay, params, press
from .core import Doc
from .geoart61 import _out, _pixels
from .geoart102 import _make, _show, parts

TAU = math.tau
KINDS = {"auto": "Random", "barrel": "A hollow barrel", "heap": "A loose heap", "planet": "Round a giant blob", "tornado": "Tornado (upright, spinning)", "screw": "Corkscrew (on its side)",
         "bingo": "Bingo tumbler (carried up, tumbling down)", "wave": "On a rolling wave", "train": "A train in a figure eight"}
_KEPT = {}
GONE = np.array([0.0, 0.0, -99.0])           # behind the camera: not drawn


class Barrel:
    """Turns everything about the line across the middle of the page."""

    def __init__(s, S, way, yaw, tilt, a0, upright=False):
        s.upright = upright                                                   # a tornado turns about a line that stands
        s.S, s.way, s.yaw, s.tilt, s.a0 = S, way, yaw, tilt, a0

    def _round(s, T, P):
        a = TAU * s.way * anim.per_loop(5.5 if s.upright else 9.0) * T        # once round, and on, as the camera of the floating blobs goes
        c, q = math.cos(a), math.sin(a)
        if s.upright:
            return np.stack([P[..., 0] * c - P[..., 2] * q, P[..., 1], P[..., 0] * q + P[..., 2] * c], -1)
        return np.stack([P[..., 0], P[..., 1] * c - P[..., 2] * q, P[..., 1] * q + P[..., 2] * c], -1)

    def view(s, T):                                                           # the camera only sways
        a = TAU * anim.per_loop(9.0) * T + s.a0
        return s.yaw + 0.05 * math.sin(a), s.tilt + 0.03 * math.sin(a + 1.3)

    def at(s, i, T):
        return s._round(T, np.array(s.S[i][:3]))

    def drop(s, q, T):                                                        # the droplets go round with the rest
        return s._round(T, np.array(q[:3]))

    def roll(s, i, T, P):
        return s._round(T, P)


class Bingo(Barrel):
    """A drum that turns: every ball is carried up its wall, lets go near the top, falls through the middle, lands and bounces a little.
    S[i] = (place along the drum, when it comes, how high it is carried, size)."""
    LAND, EVERY = -0.95, 5.2

    def __init__(s, S, R, way, yaw, tilt, a0):
        Barrel.__init__(s, S, way, yaw, tilt, a0)
        s.R = R

    def _turn(s, i, T):
        u = anim.per_loop(s.EVERY) * T + s.S[i][1]
        return math.floor(u), u - math.floor(u)

    def _path(s, i, T):
        top = s.S[i][2]
        up = top - s.LAND
        q0 = (math.cos(top), math.sin(top))                                   # where it lets go: (down, across), the wall is at 1
        v0 = (-math.sin(top), math.cos(top))
        q1 = (math.cos(s.LAND), math.sin(s.LAND))
        air = (q1[1] - q0[1]) / v0[1]                                         # how long it flies, as it flies on as fast as the wall went
        g = 2 * (q1[0] - q0[0] - v0[0] * air) / air ** 2
        _n, u = s._turn(i, T)
        t = u * (up + air)
        if t < up:
            hop = 0.15 * math.sin(math.pi * t / 0.75) if t < 0.75 else 0.05 * math.sin(math.pi * (t - 0.75) / 0.5) if t < 1.25 else 0.0
            a = s.LAND + t
            return (1 - hop) * math.cos(a), (1 - hop) * math.sin(a), u
        t -= up
        return q0[0] + v0[0] * t + g * t * t / 2, q0[1] + v0[1] * t, u

    def at(s, i, T):
        y, z, _u = s._path(i, T)
        return np.array([s.S[i][0], s.R * y, s.way * s.R * z])

    def roll(s, i, T, P):
        a = -s.way * TAU * (s._turn(i, T)[1] + s.S[i][1])
        c, q = math.cos(a), math.sin(a)
        return np.stack([P[..., 0], P[..., 1] * c - P[..., 2] * q, P[..., 1] * q + P[..., 2] * c], -1)

    def drop(s, q, T):
        if math.hypot(q[1], q[2]) < s.R * 1.1 + 0.2:
            return GONE                                                       # (it would be hit by the balls)
        a = s.way * TAU * anim.per_loop(s.EVERY) * T
        c, k = math.cos(a), math.sin(a)
        return np.array([q[0], q[1] * c + q[2] * k, -q[1] * k + q[2] * c])


class Wave(Barrel):
    """A swell that rolls along under rows of balls: each goes round in its own small circle, as water does, and rocks with the slope."""

    def __init__(s, S, high, long, slant, way, yaw, tilt, a0):
        Barrel.__init__(s, S, way, yaw, tilt, a0)
        s.high, s.long, s.slant = high, long, slant

    def _ph(s, x, z, T):
        return TAU * ((x + s.slant * z) / s.long - s.way * anim.per_loop(3.6) * T) + s.a0

    def _ride(s, x, y, z, T):
        a = s._ph(x, z, T)
        b = TAU * (x * 0.35 - z * 0.8 + s.way * anim.per_loop(6.5) * T) + 2 * s.a0
        return np.array([x - 0.25 * s.high * math.sin(a), y - s.high * math.cos(a) - 0.14 * s.high * math.cos(b), z])

    def at(s, i, T):
        return s._ride(*s.S[i][:3], T)

    def drop(s, q, T):
        return s._ride(q[0], q[1] * 0.25 - 0.60, q[2], T)                     # spray above it

    def roll(s, i, T, P):
        a = 0.75 * math.sin(s._ph(s.S[i][0], s.S[i][2], T)) - s.way * TAU * anim.per_loop(7.2) * T
        c, q = math.cos(a), math.sin(a)
        return np.stack([P[..., 0] * c - P[..., 1] * q, P[..., 0] * q + P[..., 1] * c, P[..., 2]], -1)


class Train(Barrel):
    """One behind the other along a figure eight that bends up and down; where it crosses itself one passes behind the other."""

    def __init__(s, S, size, way, yaw, tilt, a0):
        Barrel.__init__(s, S, way, yaw, tilt, a0)
        s.size = size
        a = np.linspace(0, TAU, 2001)
        Q = s._line(a)
        far = np.r_[0, np.cumsum(np.sqrt((np.diff(Q, axis=0) ** 2).sum(1)))]
        s.a, s.far = a, far / far[-1]

    def _line(s, a):
        x, y, z = s.size
        return np.stack([x * np.sin(a), y * np.sin(2 * a) + 0.05 * np.sin(5 * a), z * np.cos(a)], -1)

    def at(s, i, T):
        return s._line(np.interp((s.S[i][0] + s.way * anim.per_loop(11.0) * T) % 1.0, s.far, s.a))

    def roll(s, i, T, P):
        a = -s.way * TAU * anim.per_loop(4.0) * T
        c, q = math.cos(a), math.sin(a)
        return np.stack([P[..., 0] * c - P[..., 1] * q, P[..., 0] * q + P[..., 1] * c, P[..., 2]], -1)

    def drop(s, q, T):
        if np.sqrt(((s._line(s.a[::20]) - np.array(q[:3])) ** 2).sum(1)).min() < 0.29:
            return GONE
        return np.array([q[0], q[1] + 0.03 * math.sin(TAU * anim.per_loop(5.0) * T + 9 * q[0]), q[2]])


def _no_touch(S, size, run):
    """How large each may be so that no two ever touch, whatever they do in one loop. -> the sizes"""
    n = len(S)
    A = np.array([[run.at(i, k / 160) for i in range(n)] for k in range(160)])
    near = np.sqrt(((A[:, :, None] - A[:, None]) ** 2).sum(-1)).min(0)
    size = list(size)
    for _ in range(8):
        for i in range(n):
            for j in range(i):
                over = size[i] + size[j] + 0.012 - near[i, j]
                if over > 0:                                                  # the larger one gives way more
                    s = size[i] + size[j]
                    size[i], size[j] = size[i] - over * size[i] / s, size[j] - over * size[j] / s
    return size


def _moving(rng, kind, W, H):
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    half, tall, way, a0 = 0.625 * W / m, H / m, ch([-1, 1]), v(0, TAU)
    if kind == "bingo":
        R, yaw = min(0.72, 0.43 * tall), ch([-1, 1]) * v(0.55, 0.80)
        end = (half * 1.02 + 0.1) / math.cos(yaw)
        rows = max(3, round(2 * end / 0.31))
        each = max(5, round(5 * R / 0.43))
        S, size = [], []
        for k in range(rows):
            first = k * 0.382 + v(-0.03, 0.03)                                # so neighbours never come at the same time
            for q in range(each):
                S.append((end * (2 * (k + 0.5) / rows - 1) + v(-0.03, 0.03), (first + q / each) % 1.0, v(2.28, 2.72), 0.0))
                size.append(v(0.125, 0.20))
        make = lambda S: Bingo(S, R, way, yaw, v_tilt, a0)
        v_tilt = v(0.05, 0.16)
    elif kind == "wave":
        yaw, tilt = ch([-1, 1]) * v(0.12, 0.42), v(0.40, 0.55)
        high, long, slant = v(0.21, 0.27), v(1.25, 1.65), ch([-1, 1]) * v(0.15, 0.55)
        step = 0.335
        nx, deep = math.ceil((half + 0.55) * 2 / step), max(5, round(5.4 * tall))
        S, size = [], []
        for k in range(deep):
            for q in range(nx):
                S.append(((q - (nx - 1) / 2 + 0.382 * k % 1.0) * step + v(-0.02, 0.02), 0.08, (k - (deep - 1) / 2) * step * 0.93 + v(-0.02, 0.02), 0.0))
                size.append(v(0.155, 0.20))
        make = lambda S: Wave(S, high, long, slant, way, yaw, tilt, a0)
    else:
        size3 = (half * 0.98, min(0.72, 0.40 * tall), 0.42)
        yaw, tilt = ch([-1, 1]) * v(0.05, 0.25), v(0.10, 0.28)
        n = round(20 * max(0.8, min(1.3, (half + tall * 0.5) / 1.6)))
        S = [((q + v(-0.06, 0.06)) / n, 0.0, 0.0, 0.0) for q in range(n)]
        size = [v(0.14, 0.23) for _ in S]
        make = lambda S: Train(S, size3, way, yaw, tilt, a0)
    size = _no_touch(S, size, make(S))
    S = [(*p[:3], r) for p, r in zip(S, size)]
    return S, make(S)


def _coil(rng, kind, half, tall):
    """Two or three strands that wind round a line. It turns as one stiff thing, and every blob is only as large as its place allows."""
    v, k, turns = rng.uniform, rng.choice([2, 2, 3]), rng.uniform(1.1, 1.5)
    n = round({2: 11, 3: 8}[k] * (min(1.5, max(0.8, half)) if kind == "screw" else min(1.4, max(1.0, tall * 0.8))))
    P, big = [], []
    for q in range(k):
        for i in range(n):
            u = (i + 0.5 * (q % 2) + 0.25) / n                                # 0 at the foot of the tornado, or at the left
            a = TAU * (turns * u + q / k)
            if kind == "tornado":
                R = 0.07 + min(0.80, half * 0.78) * u ** 1.25
                P.append((R * math.cos(a), 0.56 * tall - 1.10 * tall * u, R * math.sin(a)))
                big.append(0.055 + 0.15 * u)
            else:
                R = 0.36
                P.append(((2 * u - 1) * half * 0.96, R * math.cos(a), R * math.sin(a)))
                big.append(0.165)
    big = [r * v(0.82, 1.12) for r in big]
    for _ in range(6):
        for i in range(len(P)):
            for j in range(i):
                over = big[i] + big[j] + 0.012 - math.dist(P[i], P[j])
                if over > 0:                                                  # both give way, the larger one more
                    s = big[i] + big[j]
                    big[i], big[j] = big[i] - over * big[i] / s, big[j] - over * big[j] / s
    return [(*p, r) for p, r in zip(P, big) if r > 0.025]


def _lay(rng, W, H):
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    kind = ch(["barrel", "barrel", "barrel", "heap", "planet"] + (["tornado", "tornado", "screw"] if params.get().word_set >= 5 else []))
    if params.get().word_set >= 38 and rng.random() < 0.45:
        kind = ch(["bingo", "bingo", "wave", "wave", "train"])
    kind = params.get().blob_roll if params.get().blob_roll in KINDS and params.get().blob_roll != "auto" else kind
    params.note(blob_roll=kind)
    half, wide = 0.625 * W / m, min(1.12, 0.62 * W / m)
    if kind in ("bingo", "wave", "train"):
        S, run = _moving(rng, kind, W, H)
        return kind, S, wide, run
    R = min(0.80, 0.43 * H / m)                                               # half as thick as the barrel is
    end = min(half * 0.86, 1.9)
    if kind in ("tornado", "screw"):
        S = _coil(rng, kind, half, H / m)
        return kind, S, wide, Barrel(S, ch([-1, 1]), 0.0 if kind == "tornado" else ch([-1, 1]) * v(0.08, 0.2), v(0.10, 0.22) if kind == "tornado" else v(0.04, 0.14), v(0, TAU), kind == "tornado")
    S = [(0.0, 0.0, 0.0, 0.30)] if kind == "planet" else []
    if kind == "planet":
        R = max(R, 0.52)
    many = round((9 if kind == "planet" else 15) * max(0.75, min(1.6, end * R / 0.41)))
    for i in range(many):                                                     # the big ones first, each where there is most room
        r = (0.205 - 0.095 * i / many) * v(0.92, 1.05) * (0.85 if kind == "planet" else 1)
        best = None
        for _ in range(160):
            a, d = v(0, TAU), R * (math.sqrt(v(0.02, 1)) if kind == "heap" else v(0.94, 1.04))
            q = (v(-end, end), d * math.cos(a), d * math.sin(a), r)
            room = min([math.dist(q[:3], p[:3]) - (r + p[3]) for p in S] + [9.0])
            if best is None or room > best[0]:
                best = (room, q)
        if best[0] > 0.02:
            S.append(best[1])
    return kind, S, wide, Barrel(S, ch([-1, 1]), ch([-1, 1]) * v(0.10, 0.26), v(0.04, 0.16), v(0, TAU))


SAY = {"barrel": "Barrel Of Floating Blobs Rolling Round", "heap": "Tumbling Cluster Of Soft Blobs", "planet": "Blobs Rolling Round A Giant Blob", "tornado": "Tornado Of Spinning Blobs", "screw": "Spinning Corkscrew Of Blobs", "bingo": "Blobs Tumbling In A Bingo Drum", "wave": "Blobs Riding A Rolling Wave", "train": "Train Of Blobs In A Figure Eight"}


def blob_tumble(rng, W, H, pal=None):
    state = (rng.getstate(), W, H, repr(params.get()))
    if _KEPT.get("key") != state:
        d = _make(rng, W, H, _lay)
        _KEPT.update(key=state, d=d, after=rng.getstate())
    d = _KEPT["d"]
    rng.setstate(_KEPT["after"])
    I, cl, whose = _show(d, W, H)
    doc = Doc(W, H, d["bg"] if d["look"] == "cmyk" else cl[0])
    if anim.t() is not None or anim.QUICK.get():
        clay.show(doc, I, cl, d["px"])
    else:
        _pixels(doc, "Pixels", I, d["px"], cl, W, H)
    if press.wanted():
        parts(doc, d, W, H, whose)
    dots = d["net"] == "dot"
    back = {"rings": " Over Rippling Rainbow Rings", "whirl": " Over A Hypnotic Whirl", "rays": " Over Twisting Rays", "liquid": " Over Liquid Waves"}[d["field"][1]] if d["field"] else " Glowing In The Dark" if d["look"] == "glow" else ""
    title = f"3D {SAY[d['how']]}{back}, {d['nm']} Colors, {'Halftone Print' if dots else 'Pixel Dither'}, Retro Abstract Organic Shapes"
    inf = _out("blob_tumble", "Rolling Blob Barrel", title, ["Rolling Blob Barrel", "Tumbling Soft Shapes", "Blobs In Sideways Orbit"], "Soft 3D blobs that go round together like a barrel on its side.",
               ["blob", "barrel", "tumbling", "orbit", "3d", "dither", "clay", "rolling", "motion", "organic", "abstract", "retro", "halftone" if dots else "pixel", "rotation", "fluid", d["nm"].lower()] + {"tornado": ["tornado", "twister", "vortex", "spiral"], "screw": ["corkscrew", "spiral", "helix"],
                                                                         "bingo": ["bingo", "lottery", "drum"], "wave": ["wave", "waves", "ocean"], "train": ["train", "loop", "figure eight"]}.get(d["how"], []) + (["glow in the dark", "neon green"] if d["look"] == "glow" else []), (d["C"] + d["C"])[:3], d["bg"])
    inf["own_page"] = True
    return doc, inf


STYLES = {"blob_tumble": "Tumbling blobs: barrel, tornado, bingo drum, wave (3D)"}
GENERATORS = {"blob_tumble": blob_tumble}
