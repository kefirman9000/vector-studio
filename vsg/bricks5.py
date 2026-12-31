"""Toy bricks meet clay animation: soft shapes built from flat bricks, taken apart and built anew for every picture of the film.
  brick_blob    - many blobs afloat in space, as the clay ones of geoart102 (a heap, a ring, a tornado, round a giant one), with loose bricks between
                  them; or one thing alone or on a plate: a lumpy blob, blobs that meet and part, a knot that winds, a lump that becomes one thing after another
  brick_lava    - a lava lamp of bricks: the wax climbs, joins and lets go
In a video the shape holds still for a few pictures and is then put into its next place a little unevenly, with its bricks laid
differently each time - the way it looks when somebody moves things by hand between two photos. The page itself stays still."""
import math
import random

import numpy as np

from . import anim, glide, iso, params
from . import bricklight as light
from .bricks import (_ANY, _BACK, _COLORS, _FINISH, _apart, _colors, _ground, _pick, _ramp_of, _say, PLATE, STUD_H, WHITE, Build, Kit)
from .core import Doc, Shape, luminance, mix, shade, smooth_closed
from .geoart102 import _places
from .geoart61 import _balls as _balls61
from .glide import ONLY

TAU = math.tau
RATES = {"hand": 8, "twos": 12, "smooth": 24}                                 # so many new pictures a second
SKINS = {"swirl": "Liquid swirls", "bands": "Rainbow bands", "dither": "Dithered shades", "spots": "Spots", "zebra": "Zebra stripes", "plain": "One color"}
BLOBS = {"roll": ("Rolling Blob", "a lumpy blob that rolls about"), "dance": ("Merging Blobs", "blobs that circle, meet and part"),
         "knot": ("Winding Knot", "a thick knot that turns"), "morph": ("Shape Shifter", "a lump that turns into one shape after another")}
PLACES = {"heap": ("Floating", "Many, all over"), "planet": ("Orbiting", "Round a giant one"), "ring": ("Circling", "In a ring"), "helix": ("Whirling", "A tornado"), "one": ("Floating", "One, afloat"), "plate": ("", "One, on a plate")}
LAMPS = {"rocket": "Rocket", "bottle": "Bottle", "globe": "Globe"}


# ------------------------------------------------------------------ time, as in a film made by hand
class Film:
    """t: the moment that is shown (held for a while), n: the number of the picture. wob(k, how much): how far the hand was off this time."""

    def __init__(o, rng):
        t = anim.t()
        o.live = t is not None
        o.rate = _pick("brk_film", "smooth" if o.live and anim._ACT.get() == "calm" else "hand" if o.live and anim._ACT.get() == "clay" else rng.choice(["hand", "hand", "twos"]))
        at = rng.random()
        o.seed = rng.randrange(1 << 30)
        o.n = 0
        o.t = at
        if o.live:
            many = max(1, round(RATES.get(o.rate, 8) * anim.seconds()))
            o.n = int(math.floor((t % 1.0) * many + 1e-6)) % many
            o.t = o.n / many
        o.now = o.free = t % 1.0 if o.live else o.t                           # where things are in space goes on without steps
        p = params.get()
        o.held = o.live and p.word_set >= 28 and o.rate != "smooth"
        if o.held:                                                            # stop motion: they stand where the hand has put them, until the next picture;
            o.now = o.t                                                       # only what falls by itself goes on (free), unless all of it was asked for
            o.free = o.t if p.brk_film != "auto" else o.free
        glide.beat(o.n if o.held else None)
        o.dice = random.Random(o.seed + 7919 * o.n)

    def off(o, much):
        return 0.0 if o.rate == "smooth" else o.dice.uniform(-much, much)

    def fall(o):
        """All of this falls: it goes on without steps."""
        o.now = o.free
        if o.now != o.t or params.get().brk_film == "auto":
            glide.beat(None)

    def flow(o, secs, way=1, ph=0.0):
        """As glide, for what falls by itself."""
        return TAU * (way * o.free * anim.per_loop(secs) + ph)

    def glide(o, secs, way=1, ph=0.0):
        """As round, but it never stands still."""
        return TAU * (way * o.now * anim.per_loop(secs) + ph)

    def round(o, secs, way=1, ph=0.0):
        """An angle that goes round every so many seconds, and whole times in the loop."""
        return TAU * (way * o.t * anim.per_loop(secs) + ph)


def _turn(a, b, c=0.0):
    """Rotation about the upright line (a), then towards the eye (b), then across (c)."""
    A = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    B = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    C = np.array([[1, 0, 0], [0, math.cos(c), -math.sin(c)], [0, math.sin(c), math.cos(c)]])
    return C @ B @ A


def _grid(n, tall, hz=PLATE):
    """The middles of all cells of a room n x n studs wide: P (.., 3), in studs from the middle of the floor."""
    k = int(math.ceil(tall / hz))
    u, v, z = np.meshgrid(np.arange(n) + 0.5 - n / 2, np.arange(n) + 0.5 - n / 2, (np.arange(k) + 0.5) * hz, indexing="ij")
    return np.stack([u, v, z], -1)


def _balls(P, C, R, k=1.0):
    """Soft balls that run together: above 1 is inside. k: the higher, the closer they come before they do."""
    f = np.zeros(P.shape[:-1])
    for c, r in zip(C, R):
        f += (r * r / (((P - c) ** 2).sum(-1) + 0.05)) ** k
    return f


def _skin(kind, Q, size, n, ph):
    """Which of n shades (dark to light) a place on the thing has. Q: places on the thing itself, so that the colours turn with it."""
    x, y, z = (Q[..., i] / size for i in range(3))
    if kind == "bands":
        q = (z * 0.85 + 0.35 * x + 0.12 * np.sin(5 * y + ph)) * 1.25 + ph
    elif kind == "spots":
        a = np.sin(5.2 * x + ph) * np.sin(5.2 * y + 2 * ph) * np.sin(5.2 * z + 1.3)
        return np.where(np.abs(a) > 0.36, n - 1, np.where(np.abs(a) > 0.22, n // 2, 0))
    elif kind == "zebra":
        return np.where(np.sin(7.5 * z + 2.0 * np.sin(2.6 * x + ph) + 1.5 * np.sin(3.1 * y)) > 0, n - 1, 0)
    elif kind == "plain":
        return np.full(x.shape, n // 2)
    elif kind == "dither":
        s = np.clip((z * 0.8 + 0.35 * x - 0.25 * y + 1) / 2, 0, 0.999) * (n - 1)
        i, j, k = np.indices(x.shape)
        M = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
        return np.clip(np.floor(s + M[(i + k) % 4, (j + 2 * (k // 2)) % 4]), 0, n - 1).astype(int)
    else:
        q = 0.5 + 0.8 * np.sin(2.3 * x + 1.7 * np.sin(2.0 * y + ph) + 1.2 * np.sin(1.9 * z + 2 * ph)) * 0.9 + 0.25 * z + ph
    q = q - np.floor(q)
    return np.minimum((np.abs(2 * q - 1) * n).astype(int), n - 1)             # there and back, so there is no hard jump


def _cells(inside, shades, cols):
    return {(int(a), int(b), int(c)): cols[int(shades[a, b, c])] for a, b, c in np.argwhere(inside)}


def _stage(doc, W, H, base, n, wide, tall, room=0.88):
    """The camera: it is set up once for the whole film, for a thing at most `wide` across and `tall` high on a plate of n studs."""
    a, b, m, r = base[0], base[2], n / 2, wide / 2
    pts = [iso.P(x, y, z) for x in (a, b) for y in (a, b) for z in (0, -PLATE * 2)]
    pts += [iso.P(m + r * math.cos(q) * 0.75, m + r * math.sin(q) * 0.75, z) for q in np.linspace(0, TAU, 16) for z in (tall, tall * 0.5)]
    if light.real():
        d = light.D
        pts += [iso.P(m + r * 0.7 * math.cos(q) + d[0] * h, m + r * 0.7 * math.sin(q) + d[1] * h, -PLATE) for q in np.linspace(0, TAU, 12) for h in (tall * 0.55, tall * 0.9)]
    x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    y0, y1 = min(y0, y1), max(y0, y1) + STUD_H
    s = min(W * room / (x1 - x0), H * room / (y1 - y0))
    return Kit(doc, s, W / 2 - (x0 + x1) / 2 * s, H / 2 - (y0 + y1) / 2 * s)


def _plate(rng, cols, bg, thing):
    """The colour of the baseplate: apart from the page and from what stands on it."""
    L = [c for c in _apart(cols + ["#A7ACB5", WHITE, mix(bg, "#1B1E2B", 0.45), mix(bg, "#FFFFFF", 0.6)], bg, 0.12) if all(sum(abs(int(c[i:i + 2], 16) - int(q[i:i + 2], 16)) for i in (1, 3, 5)) > 80 for q in thing)]
    return rng.choice(L or ["#A7ACB5"])


def _show(doc, W, H, film, vox, n, wide, tall, plate, bg, foot):
    glide.tell(doc, film.n)
    if ONLY.get():
        return False
    k = n // 2 - int(round(foot))                                             # foot: half the width of the plate
    base = (k, k, n - k, n - k)
    b = Build(vox, film.dice, hz=PLATE, base=base, base_col=plate)
    kit = _stage(doc, W, H, base, n, wide, tall)
    if film.live and film.rate != "smooth":                                   # the thing was nudged: never more than a hair
        kit.ox += film.off(0.05) * kit.s
        kit.oy += film.off(0.03) * kit.s
    real, t = kit.real, anim._T.set(None)                                     # every picture of the film is a still
    try:
        _ground(doc, kit, b.base, bg, b)
        b.draw(kit, None)
    finally:
        anim._T.reset(t)
    return real


def _shades(rng, cols, bg):
    """Dark to light, all of them to be told from the page."""
    ramp = _ramp_of(rng, _apart(cols, bg, 0.14))
    if luminance(ramp[-1]) - luminance(ramp[0]) < 0.12:
        ramp = [shade(ramp[0], -0.35), *ramp, shade(ramp[-1], 0.4)]
    return ramp


# ------------------------------------------------------------------ blobs
def _solid(kind, Q):
    """How deep a place lies in a shape about 1 large (below 0: inside)."""
    x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    r = np.sqrt(x * x + y * y + z * z)
    if kind == "ball":
        return r - 0.92
    if kind == "cube":
        return np.maximum(np.maximum(abs(x), abs(y)), abs(z)) - 0.70
    if kind == "ring":
        return np.sqrt((np.sqrt(x * x + z * z) - 0.66) ** 2 + y * y) - 0.30
    if kind == "heart":
        a, b = x * 1.15, z * 1.12 + 0.10
        return np.maximum(np.cbrt((a * a + b * b - 0.55) ** 3 - 1.9 * a * a * b ** 3) * 0.7, 0) + np.where((a * a + b * b - 0.55) ** 3 - 1.9 * a * a * b ** 3 < 0, -0.12, 0) + np.maximum(abs(y) - 0.36, 0)
    if kind == "star":
        a = np.arctan2(x, z)
        q = 0.50 + 0.42 * (abs(((a / TAU * 5) % 1) * 2 - 1)) ** 1.25
        return np.maximum(np.sqrt(x * x + z * z) - q, abs(y) - 0.30)
    if kind == "pyramid":
        return np.maximum(np.maximum(abs(x), abs(y)) - 0.46 * (0.85 - z), -z - 0.75)
    return r - 0.9


def _blob_field(kind, rng, film, P, R):
    """(how deep, places on the thing itself, its size) for one picture. R: how large, in studs."""
    way, two = rng.choice([-1, 1]), rng.choice([-1, 1])
    ph = [rng.random() for _ in range(12)]
    mid = np.array([0, 0, R * 1.06])
    a = film.round(7, way, ph[0]) + film.off(0.045)
    b = film.round(9, two, ph[1]) + film.off(0.04)
    if kind == "roll":
        T = _turn(a, b, 0.35 * math.sin(film.round(6, 1, ph[2])))
        k = rng.randint(5, 8)
        C, S = [], []
        for i in range(k):
            q, h = TAU * i / k + rng.uniform(-0.3, 0.3), rng.uniform(-0.75, 0.75)
            far, big = rng.uniform(0.44, 0.62), rng.uniform(0.21, 0.31)
            swell, p = rng.uniform(4, 7), rng.random()
            far *= 1 + 0.20 * math.sin(film.round(swell, 1, p))
            big *= 1 + 0.14 * math.sin(film.round(swell, 1, p + 0.3)) + film.off(0.045)
            C.append(np.array([far * math.cos(q) * math.sqrt(1 - h * h), far * math.sin(q) * math.sqrt(1 - h * h), far * h]) * R)
            S.append(big * R)
        C.append(np.zeros(3))
        S.append(0.30 * R)
        Q = (P - mid) @ T
        return 1 - _balls(Q, C, S), Q, R
    if kind == "dance":
        k = rng.randint(4, 6)
        C, S = [], []
        for i in range(k):
            q = film.round(8, way, i / k + ph[3]) + film.off(0.03)
            far = R * (0.50 + 0.20 * math.sin(film.round(5, 1, i * 0.37 + ph[4])))
            up = R * (1.02 + 0.52 * math.sin(film.round(6, 1, i * 0.29 + ph[5])))
            big = R * rng.uniform(0.25, 0.36)
            C.append(np.array([far * math.cos(q), far * math.sin(q), up]))
            S.append(big * (1 + film.off(0.05)))
        T = _turn(film.round(8, way, ph[3]), 0.0)
        return 1 - _balls(P, C, S), (P - mid) @ T, R
    if kind == "knot":
        T = _turn(a, 0.55 * math.sin(film.round(8, 1, ph[2])) + film.off(0.03), 0.25)
        Q = (P - mid) @ T
        p, q = rng.choice([(2, 3), (2, 3), (3, 2), (1, 3)])
        w = np.linspace(0, TAU, 90, endpoint=False)
        far = 0.52 + 0.24 * np.cos(q * w)
        line = np.stack([far * np.cos(p * w), far * np.sin(p * w), 0.36 * np.sin(q * w) * (1.0 if p > 1 else 0.8)], -1) * R
        thick = R * 0.165 * (1 + 0.22 * np.sin(w * 3 + film.round(4, 1, ph[6])) + np.array([film.off(0.05) for _ in w]))
        d = np.full(P.shape[:-1], 1e9)
        for c, r in zip(line, thick):
            d = np.minimum(d, np.sqrt(((Q - c) ** 2).sum(-1)) - r)
        return d, Q, R
    L = rng.sample(["ball", "cube", "ring", "heart", "star", "pyramid"], 4)
    k = film.t * len(L)
    i, f = int(k) % len(L), k - int(k)
    f = min(1.0, max(0.0, (f - 0.45) / 0.55))                                 # it keeps its shape for a while
    f = f * f * (3 - 2 * f)
    face = film.round(10, way, 0.0) + math.pi / 4                             # seen from the front when the film begins
    T = _turn(face + film.off(0.03), 0.0)
    Q = (P - mid) @ T
    lump = 0.05 + 0.16 * math.sin(math.pi * f)
    bump = lump * np.sin(3.1 * Q[..., 0] / R * 1.6 + film.off(0.6)) * np.sin(3.3 * Q[..., 1] / R * 1.6 + 1) * np.sin(2.9 * Q[..., 2] / R * 1.6 + 2)
    return (1 - f) * _solid(L[i], Q / R) + f * _solid(L[(i + 1) % len(L)], Q / R) + bump, Q, R


def _lump(balls, squash, film, P, R, turn, ph):
    """A soft blob of a few balls (geoart61), turned about the upright line. -> (how deep, places on the blob itself)"""
    C, S = balls
    p = np.array([[math.sin(film.round(5 + (i + j) % 3, 1, ph + 0.37 * i + 0.21 * j)) for j in range(4)] for i in range(len(S))])
    C = C + 0.085 * p[:, :3] + np.array([[film.off(0.022) for _ in range(3)] for _ in S])
    S = S * (1 + 0.10 * p[:, 3] + np.array([film.off(0.045) for _ in S]))
    Q = P @ _turn(turn, 0.22 * math.sin(film.round(7, 1, ph))) / R
    a = 9.0
    f = np.zeros(P.shape[:-1])
    for c, q in zip(C, S):
        f += np.exp(-a * (np.sqrt(((Q - c) ** 2).sum(-1)) - q))
    return -np.log(f + 1e-30) / a, Q * R


def _soft(rng):
    """The balls of one blob, in the middle of a room of 1 to all sides."""
    b = _balls61(rng)[0]
    C, S = np.array([q[:3] for q in b], float), np.array([q[3] for q in b], float)
    C = C - ((C - S[:, None]).min(0) + (C + S[:, None]).max(0)) / 2
    k = 0.84 / float((np.sqrt((C ** 2).sum(-1)) + S).max())
    C, S = C[:, [0, 2, 1]] * k, S * k
    a, c = rng.uniform(0, TAU), rng.uniform(-0.8, 0.8)
    return C @ _turn(a, c).T, S


def _one_ramp(skin, c, use, bg, rng):
    """The shades of one blob among many: its own colour first of all."""
    other = rng.choice([q for q in use if q != c] or [shade(c, 0.5)])
    if skin in ("zebra", "spots"):
        return [c, mix(c, other, 0.5), other]
    if skin == "swirl":
        return [shade(c, -0.30), shade(c, -0.12), c, shade(c, 0.26), other]
    if skin == "bands":
        return _ramp_of(rng, use)
    return [shade(c, -0.34), shade(c, -0.17), c, shade(c, 0.18), shade(c, 0.38)]


def _afloat(doc, rng, film, where, kind, skin, use, bg, W, H, lamp=None, make=None, loose=None):
    """Many of them in space, seen by a camera that goes round the group."""
    m = min(W, H)
    wide = min(1.12, 0.62 * W / m)
    tall = min(1.7, max(1.0, 0.9 * H / m))
    S = [(0.0, 0.0, 0.0, 0.62)] if where == "one" else _places(rng, where, wide)
    if where == "heap":                                                       # room between them
        S = S[:rng.choice([9, 10, 11]) if kind != "lamp" else 8]
    S = [(x * 1.06, y * tall * 1.08, z * 1.06, q * (1 if where == "one" else 0.72 if where == "heap" else 0.86)) for x, y, z, q in S]
    a0, way, high = rng.uniform(0, TAU), rng.choice([-1, 1]), rng.uniform(0.16, 0.34)
    things, last = [], None
    for x, y, z, q in S:
        c = last = rng.choice([c for c in use if c != last] or use)
        what = rng.choice(["soft", "soft", "soft", "knot"]) if kind == "mixed" else kind
        if kind == "lamp":
            which = lamp if params.get().brk_lamp != "auto" else rng.choice(["rocket", "rocket", "bottle", "globe"])
            things.append((np.array([x, y, z]), 0.50 if where == "one" else min(0.36, max(0.22, q * 0.98)), "lamp", which, _lamp_paint(rng, use, bg), rng.choice([-1, 1]), rng.random(), rng.randrange(1 << 30)))
            continue
        if kind == "made":                                                    # things of bricks6.py: make(rng, how large, which) tells how one looks
            form, big = make(rng, q, len(things))
            things.append((np.array([x, y, z]), big, "made", form, None, rng.choice([-1, 1]), rng.random(), rng.randrange(1 << 30)))
            continue
        things.append((np.array([x, y, z]), q, what, _soft(rng), _one_ramp(skin, c, use, bg, rng), rng.choice([-1, 1]), rng.random(), rng.randrange(1 << 30)))
    n = rng.choice([22, 30, 38]) if kind not in ("lamp", "made") else rng.choice([12, 16, 22])
    use = loose or use
    for _ in range(n * 9):                                                    # loose bricks between them
        if n == 0:
            break
        a, d = rng.uniform(0, TAU), rng.uniform(0.35, 1.25) * wide
        at = np.array([d * math.cos(a), rng.uniform(-0.66, 0.66) * tall, d * math.sin(a)])
        if all(math.dist(at, p[0]) > p[1] * 1.05 + 0.07 for p in things):
            things.append((at, 0, "brick", rng.choice([(1, 1), (2, 1), (1, 2), (2, 2), (2, 2), (4, 2), (2, 4)]), [rng.choice(use)], 1, rng.random(), 0))
            n -= 1
    yaw, pitch = film.glide(14, way) + a0, high + 0.08 * math.sin(film.glide(9, 1, 0.2))
    seen = film.round(14, way) + a0                                           # how the shapes are turned: in steps, as clay is
    far = 1.5 + 1.3 * wide + (1.3 if kind in ("lamp", "made") else 0)            # farther off: the near ones do not get so large
    zoom = 0.77 * m * far
    c, s = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    now = []
    for no, (at, q, what, form, ramp, spin, ph, own) in enumerate(things):
        film.dice = random.Random(film.seed + 7919 * film.n + 104729 * no)   # its own dice, whoever stands before it
        x, y, z = at
        x += film.off(0.003) + 0.022 * math.sin(film.glide(5, 1, ph * 2))
        y += film.off(0.003) + 0.045 * math.sin(film.glide(5, 1, ph))          # it hovers
        x, z = x * c - z * s, x * s + z * c
        y, z = y * cp + z * sp, -y * sp + z * cp
        if z > -far + 0.3:
            now.append((z, no, x, y, q, what, form, ramp, spin, ph, own))
    for z, no, x, y, q, what, form, ramp, spin, ph, own in sorted(now, key=lambda e: -e[0]):
        film.dice = random.Random(film.seed + 7919 * film.n + 104729 * no + 1)
        f = zoom / (far + z)
        X, Y, size = W / 2 + x * f, H / 2 + y * f, q * f
        stud = f / STUDS
        if ONLY.get():                                                         # only where they are is asked (glide.py)
            glide.tell(doc, film.n, f"Thing {no}", X, Y, stud)
            continue
        if not (-1.6 * size - 3 * stud < X < W + 1.6 * size + 3 * stud and -1.6 * size - 3 * stud < Y < H + 1.6 * size + 3 * stud):
            continue
        if what == "brick":
            vox = {(i, j, k): ramp[0] for i in range(form[0]) for j in range(form[1]) for k in range(3)}
            mid = (form[0] / 2, form[1] / 2, 1.5 * PLATE)
        elif what == "made":
            vox, mid = form(film, q * STUDS, -seen - math.pi / 4, spin, ph)
        elif what == "lamp":
            R, half = q * STUDS, LAMP[form][0] / 2
            n = int(math.ceil(R * 2.1 / 2)) * 2
            P = _grid(n, R * 2.1)
            up = P.shape[2] * PLATE / 2
            T = _turn(-seen + film.round(12, spin, ph) + film.off(0.04), 0.30 * math.sin(film.round(9, 1, ph)) + film.off(0.03), 0.34 * math.sin(film.round(11, 1, ph + 0.3)))
            Q = (P - [0, 0, up]) @ T * (half * 1.03 / R) + [0, 0, half]
            vox = _cells(*_lamp(form, random.Random(own), film, Q), ramp)
            mid = (n / 2, n / 2, up)
        else:
            R = q * STUDS
            n = int(math.ceil(R * 2.16 / 2)) * 2
            P = _grid(n, R * 2.16)
            up = P.shape[2] * PLATE / 2
            turn = -seen - math.pi / 4 + film.round(13, spin, ph) + film.off(0.05)
            if what == "soft":
                deep, Q = _lump(form, None, film, P - [0, 0, up], R, turn, ph)
            else:
                deep, Q, _r = _blob_field(what, random.Random(own), film, P - [0, 0, up - R * 1.06], R * 0.98)
            ramp = [ramp[0] if skin in ("zebra", "spots") else ramp[2]] if R < 6 and skin in ("swirl", "zebra", "spots") else ramp      # too small for a pattern
            shades = _skin(skin, Q if skin not in ("dither",) else (P - [0, 0, up]), R, len(ramp), ph * (1 if skin == "bands" else TAU))
            vox = _cells(deep < 0, shades, ramp)
            mid = (n / 2, n / 2, up)
        if not vox:
            continue
        _set(doc, film, vox, mid, X, Y, stud, no)


def _set(doc, film, vox, mid, X, Y, stud, no=0, part=None):
    """A thing afloat, with its middle at (X, Y) of the page."""
    b = Build(vox, film.dice, hz=PLATE)
    b.on_table = False
    b.thin = getattr(film, "thin", False)
    px, py = iso.P(*mid)
    if film.live:                                                             # on a layer of its own
        doc.fine = True                                                       # (studs are round enough as they are: smoothing.py)
        glide.tell(doc, film.n, f"Thing {no}", X, Y, stud, part)
    b.draw(Kit(doc, stud, X - px * stud, Y - py * stud, f"Thing {no}" if film.live else part or "Bricks"), None)


STUDS = 42.0                                                                  # so many studs to a unit of the space they float in


def _stars(doc, rng, bg, W, H):
    """A few far stars, on a dark page."""
    m = min(W, H)
    doc.layer("Stars")
    for _ in range(int(70 * W * H / m / m)):
        x, y, q = rng.uniform(0, W), rng.uniform(0, H), m * rng.choice([0.0011, 0.0015, 0.0015, 0.0024])
        ring = [(x + q * math.cos(TAU * i / 8), y + q * math.sin(TAU * i / 8)) for i in range(8)]
        doc.add("Stars", Shape(smooth_closed(ring), fill=mix(bg, "#FFFFFF", rng.uniform(0.35, 0.85))))


def _space(rng, W, H, pal, where, lamp=None):
    name, cols, bg = _colors(rng, pal, ("classic", "candy", "neon", "pastel", "ocean", "retro"))
    kind = _pick("brk_blob", rng.choice(["roll", "roll", "roll", "roll", "mixed", "morph"]))
    kind = "soft" if kind == "roll" else kind if kind in ("mixed", *BLOBS) else "soft"
    skin = _pick("brk_skin", rng.choice(["plain", "dither", "dither", "swirl", "swirl", "bands", "spots", "zebra"]))
    use = _apart(cols, bg, 0.16)
    if len(use) < 3:
        use = use + [shade(use[0], 0.35), shade(use[-1], -0.3)]
    film = Film(rng)
    doc = Doc(W, H, bg)
    if luminance(bg) < 0.08:
        _stars(doc, random.Random(rng.random()), bg, W, H)
    still = anim._T.set(None)                                                 # every picture of the film is a still
    try:
        _afloat(doc, rng, film, where, "lamp" if lamp else kind, skin, cols if lamp else use, bg, W, H, lamp)
    finally:
        anim._T.reset(still)
    how = PLACES[where][0]
    if lamp:
        title = f"{how} Lava Lamps Built From {name} Toy Bricks, Glowing Wax Blobs, Claymation Style Retro Seventies Space, Isometric 3D Illustration"
        return doc, _say("brick_lava", f"{how} Toy Brick Lava Lamps", title, [f"{how} {name} Brick Lava Lamps", f"{how} Brick Lava Lamps", "Brick Lava Lamps"], "Lava lamps built from flat toy bricks, tumbling through space among loose bricks.",
                         ["lava lamp", "retro", "seventies", "groovy", "psychedelic", "floating", "space", "stop motion", "isometric"], use[:6], bg)
    label = {"knot": "Knots", "morph": "Shapes"}.get(kind, "Blobs")
    label = label[:-1] if where == "one" else label
    look = {"swirl": "Liquid Swirls", "bands": "Color Bands", "dither": "Dithered Shades", "spots": "Spots", "zebra": "Zebra Stripes"}.get(skin, "Bright Colors")
    title = f"{how} {label} Built From {name} Toy Bricks With {look}, Claymation Style Abstract 3D Shapes in Space, Playful Isometric Illustration"
    return doc, _say("brick_blob", f"{how} Toy Brick {label}", title, [f"{how} {name} Brick {label}", f"{how} Toy Brick {label}", f"Toy Brick {label}"], f"Soft {label.lower()} built from flat toy bricks, afloat in space among loose bricks.",
                     ["blobs", "abstract", "floating", "space", "claymation", "stop motion", "organic shapes", "isometric", look.lower(), "3d shapes"], use[:6], bg)


def brick_blob(rng, W, H, pal=None):
    if params.get().word_set >= 13 or params.get().brk_place != "auto":       # (the first ones stood on a plate)
        where = _pick("brk_place", rng.choice(["heap", "heap", "heap", "planet", "ring", "helix"]))
        if where != "plate":
            return _space(rng, W, H, pal, where if where in PLACES else "heap")
    name, cols, bg = _colors(rng, pal)
    kind = _pick("brk_blob", rng.choice(["roll", "roll", "dance", "knot", "morph"]))
    kind = kind if kind in BLOBS else "roll"
    skin = _pick("brk_skin", rng.choice(["swirl", "swirl", "bands", "dither", "spots", "zebra"]))
    ramp = _shades(rng, cols, bg)
    R = {"roll": 9.5, "dance": 10.5, "knot": 11.0, "morph": 9.0}[kind] * min(1.35, max(0.7, params.get().density ** 0.5))
    n = int(math.ceil(R * 2.2 / 2)) * 2
    ph, own = rng.random(), random.Random(rng.random())
    plate = _plate(rng, cols, bg, ramp)
    film = Film(rng)
    P = _grid(n, R * 2.35)
    deep, Q, size = _blob_field(kind, own, film, P, R)
    on = deep < 0
    low = np.argwhere(on)[:, 2].min() if on.any() else 0
    if kind in ("roll", "knot", "morph") and low:                             # it lies on its plate
        on, Q = np.roll(on, -low, 2), np.roll(Q, -low, 2)
    vox = _cells(on, _skin(skin, Q, size, len(ramp), ph * TAU if skin != "bands" else ph), ramp)
    doc = Doc(W, H, bg)
    _show(doc, W, H, film, vox, n, R * 2, R * 1.95, plate, bg, R * 0.98)
    label, what = BLOBS[kind]
    look = {"swirl": "Liquid Swirls", "bands": "Color Bands", "dither": "Dithered Shades", "spots": "Spots", "zebra": "Zebra Stripes", "plain": "One Color"}.get(skin, "Liquid Swirls")
    title = f"{label} Built From {name} Toy Bricks With {look}, Claymation Style Abstract 3D Sculpture, Playful Isometric Illustration"
    return doc, _say("brick_blob", f"Toy Brick {label}", title, [f"{name} Brick {label}", "Toy Brick Blob Sculpture", "Abstract Brick Blob"], f"{what[0].upper() + what[1:]}, built from flat toy bricks like a clay film set.",
                     ["blob", "abstract", "claymation", "stop motion", "sculpture", "organic shape", "isometric", look.lower(), "3d shape"], ramp[::-1][:6], bg)


# ------------------------------------------------------------------ a lava lamp
LAMP = {"rocket": (40.0, 8.6), "bottle": (38.0, 8.0), "globe": (33.0, 11.4)}      # how tall, how thick


def _lamp(kind, own, film, P):
    """A lamp that stands at the middle of the floor. -> (where it is, which of its 7 colours: water, 4 of wax, metal, a band)"""
    tall, r0 = LAMP[kind]
    z = P[..., 2]
    foot, cap = {"rocket": 9.4, "bottle": 5.6, "globe": 6.6}[kind], tall - {"rocket": 5.4, "bottle": 5.0, "globe": 2.0}[kind]
    u = np.clip((z - foot) / (cap - foot), 0, 1)
    if kind == "rocket":
        body = r0 * (1 - 0.46 * u)
        base = np.where(z < foot * 0.45, r0 * (0.62 + 0.55 * (1 - z / (foot * 0.45))), r0 * (0.62 + 0.40 * (z / foot - 0.45) / 0.55))
        top = r0 * 0.54 * (1 - 0.35 * (z - cap) / (tall - cap))
    elif kind == "bottle":
        body = r0 * (0.80 + 0.26 * np.sin(np.pi * np.clip(u * 0.95 + 0.06, 0, 1)) - 0.24 * u ** 3)
        base = r0 * (1.06 - 0.16 * z / foot)
        top = r0 * 0.60 * (1 - 0.3 * (z - cap) / (tall - cap))
    else:
        body = r0 * np.sqrt(np.clip(1 - ((u - 0.5) * 1.72) ** 2, 0.05, 1))
        base = r0 * (0.80 - 0.32 * np.sin(np.pi * np.clip(z / foot, 0, 1)))
        top = r0 * 0.36 + 0 * z
    C, S, k = [], [], own.randint(13, 16)
    for i in range(k):                                                        # up through the middle, down at the side, and slower the larger it is
        size, p = own.uniform(0.32, 0.52) * r0, (i * 0.618 + own.uniform(-0.08, 0.08)) % 1
        a = film.round(own.choice([8, 10, 12]), 1, p)
        h = 0.5 - 0.62 * math.cos(a + 0.35 * math.sin(a))
        q = TAU * (i * 0.382) + 0.5 * math.sin(film.round(9, 1, p + 0.4))
        w = r0 * (0.80 + 0.10 * math.sin(a)) * (1 if kind == "globe" else 1 - 0.36 * min(1, max(0, h)))
        C.append(np.array([w * math.cos(q), w * math.sin(q), foot + (cap - foot) * h]))
        S.append(size * (1 + film.off(0.06)))
    f = _balls(P * [1, 1, 0.86], [c * [1, 1, 0.86] for c in C], S, 2.6)
    pool = 1.0 * np.exp(-((z - foot) / 2.0) ** 2) + 0.75 * np.exp(-((z - cap) / 1.0) ** 2)      # some always lies at the bottom, and gathers at the top
    f = f + pool * (1 + 0.25 * np.sin(np.arctan2(P[..., 1], P[..., 0]) * 3 + film.round(6)))
    far_out = np.sqrt(P[..., 0] ** 2 + P[..., 1] ** 2)
    glass = (z >= foot) & (z < cap) & (far_out < body + 0.75 * (f > 1.02))
    stand = (z >= 0) & (z < foot) & (far_out < base) | (z >= cap) & (z < tall) & (far_out < top)
    idx = np.where(f > 14, 4, np.where(f > 4.0, 3, np.where(f > 1.12, 2, np.where(f > 1.02, 1, 0))))
    idx = np.where(stand, np.where((np.abs(z - foot) < 0.7) | (np.abs(z - cap) < 0.7), 6, 5), idx)
    return glass | stand, idx


def _lamp_paint(rng, cols, bg):
    """[water, 4 of wax, metal, a band]"""
    use = sorted(_apart(cols, bg, 0.12), key=luminance)
    hot = rng.choice([c for c in use if 0.22 < luminance(c) < 0.8] or [shade(use[-1], -0.1)])
    far = lambda a, b: sum(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5))  # noqa: E731
    deep = ("#1C2A6B", "#4A1C7A", "#0B4A5E", "#6B1244", "#2B1450", "#0E3B2E", "#5A1420") if luminance(bg) > 0.08 else ("#2C46B8", "#7A2FB8", "#0F7F96", "#A01F68", "#5B35C9")
    wet = max(deep, key=lambda c: far(c, hot) + 0.6 * min(200, far(c, bg)) + rng.random() * 260)      # dark water: the wax glows in it
    wax = [shade(hot, -0.28), hot, shade(hot, 0.24), shade(hot, 0.5)]
    metal = rng.choice(["#C9CDD4", "#3A3D46", "#D4A62A", "#E9E6DC"])
    if far(metal, bg) < 110 or far(metal, wet) < 110:
        metal = "#3A3D46" if luminance(bg) > 0.35 else "#D9DCE2"
    return [wet, *wax, metal, shade(metal, -0.18 if luminance(metal) > 0.2 else 0.25)]


def brick_lava(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("neon", "candy", "retro", "classic", "ocean"))
    kind = _pick("brk_lamp", rng.choice(list(LAMPS)))
    kind = kind if kind in LAMPS else "rocket"
    if params.get().word_set >= 14 or params.get().brk_float != "auto":        # (the first ones all stood on a plate)
        where = _pick("brk_float", rng.choice(["heap", "heap", "planet", "ring", "plate"]))
        if where != "plate":
            return _space(rng, W, H, pal, where if where in PLACES else "heap", kind)
    own = random.Random(rng.random())
    paint = _lamp_paint(rng, cols, bg)
    hot, wet, metal = paint[2], paint[0], paint[5]
    film = Film(rng)
    tall, r0 = LAMP[kind]
    n = 26
    on, idx = _lamp(kind, own, film, _grid(n, tall + 1))
    vox = _cells(on, idx, paint)
    plate = _plate(rng, cols, bg, [metal, wet])
    doc = Doc(W, H, bg)
    _show(doc, W, H, film, vox, n, r0 * 2.3, tall, plate, bg, r0 * 1.45)
    title = f"{LAMPS[kind]} Lava Lamp Built From {name} Toy Bricks, Glowing Wax Blobs Rising, Retro Seventies Isometric 3D Building Block Illustration"
    return doc, _say("brick_lava", "Toy Brick Lava Lamp", title, [f"{name} Brick Lava Lamp", "Retro Toy Brick Lava Lamp", "Brick Lava Lamp"], "A lava lamp built from flat toy bricks, with wax that climbs and sinks.",
                     ["lava lamp", "retro", "seventies", "groovy", "psychedelic", "liquid", "stop motion", "isometric", "lamp"], [hot, wet, metal, plate], bg)


STYLES = {"brick_blob": "Toy brick blobs (clay animation)", "brick_lava": "Toy brick lava lamp"}
GENERATORS = {k: globals()[k] for k in STYLES}
_FILM = ("brk_film", "Movement (video)", {**_ANY, "hand": "Stop motion, moved by hand", "twos": "Stop motion, finer steps", "smooth": "Smooth"})
_SKIN = ("brk_skin", "Pattern", {**_ANY, **SKINS})
OPTIONS = (
    (("brick_blob",), [("brk_place", "Where they are", {**_ANY, **{k: v[1] for k, v in PLACES.items()}}), ("brk_blob", "Shape", {**_ANY, "roll": "Lumpy blobs", "dance": "Merging blobs", "knot": "Winding knots", "morph": "Shape shifters"}), _SKIN, _FILM, _COLORS, _BACK, _FINISH]),
    (("brick_lava",), [("brk_float", "Where they are", {**_ANY, **{k: v[1] for k, v in PLACES.items() if k != "helix"}}), ("brk_lamp", "Lamp", {**_ANY, **LAMPS}), _FILM, _COLORS, _BACK, _FINISH]),
)
