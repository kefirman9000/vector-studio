"""The things that hover round the bling letters as true solids: every one is a body in space, lit by the lamps of a studio that its metal mirrors, with folds, bevels and shadows
where it has them. It is worked out once for each step of its to and fro and cut into flat shapes, so that pictures stay vectors and videos stay quick."""
import functools
import math

import numpy as np

from . import anim, params

TAU, F = math.tau, np.float32
SINCE = 41                                                                    # params.word_set from which on they look like this


def on():
    return params.get().word_set >= SINCE


# ---------------------------------------------------------------- bodies: how far a place is from them (y down, z towards us)
hyp = lambda a, b: np.sqrt(a * a + b * b)


def _rbox(x, y, z, a, b, c, r):
    qx, qy, qz = np.abs(x) - (a - r), np.abs(y) - (b - r), np.abs(z) - (c - r)
    return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0) - r


def _blend(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def _torus(x, y, z, R, r, squash=1.0):
    """A ring that lies round the upright axis."""
    return hyp(hyp(x, z) - R, y / squash) - r


def _lathe(x, y, z, prof):
    """Turned on a lathe: prof [(y, radius)] from the top down; roughly how far it is."""
    P = np.array(prof, F)
    q = hyp(x, z)
    best, inside = np.full(x.shape, 9.0, F), np.interp(y, P[:, 0], P[:, 1]) - q
    for (y0, r0), (y1, r1) in zip(P[:-1], P[1:]):
        dy, dr = y1 - y0, r1 - r0
        h = np.clip(((y - y0) * dy + (q - r0) * dr) / (dy * dy + dr * dr + 1e-9), 0, 1)
        best = np.minimum(best, (y - y0 - h * dy) ** 2 + (q - r0 - h * dr) ** 2)
    best = np.sqrt(best)
    for yy, rr in (P[0], P[-1]):                                              # its flat ends
        best = np.minimum(best, hyp(np.maximum(q - rr, 0), y - yy))
    return np.where((inside > 0) & (y > P[0, 0]) & (y < P[-1, 0]), -best, best).astype(F)


N2, EDGE = 260, 1.2


@functools.lru_cache(maxsize=40)
def _flat(what):
    """How far every place of a plane is from the outline of a sign or a word (less than 0 within it)."""
    from PIL import Image, ImageDraw
    if what.startswith("say:"):
        from . import fonts
        from .core import subpaths
        rings, lines = [], what[4:].split("|")
        for i, s in enumerate(lines):
            R = [list(q) for p in fonts.text("arvo", s, 0, 0, 1000, None, "#000000", True)[0] for q in subpaths(p.path, 4) if len(q) > 2]
            X, Y = [a for q in R for a, _b in q], [b for q in R for _a, b in q]
            k = min(1.9 / (max(X) - min(X)), 0.50 / (max(Y) - min(Y)))
            rings += [[((a - (max(X) + min(X)) / 2) * k, (b - (max(Y) + min(Y)) / 2) * k + 0.62 * (i - (len(lines) - 1) / 2)) for a, b in q] for q in R]
    elif what == "heart":
        rings = [[(0.0605 * 16 * math.sin(a) ** 3, -0.0605 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) - 0.16) for a in (TAU * i / 120 for i in range(120))]]
    else:
        from . import things
        rings = things._sign(what)[1]
    up = 4
    im = Image.new("L", (N2 * up, N2 * up))
    px = np.zeros((N2 * up, N2 * up), bool)
    for q in rings:
        one = Image.new("1", im.size)
        ImageDraw.Draw(one).polygon([((a / EDGE + 1) / 2 * N2 * up, (b / EDGE + 1) / 2 * N2 * up) for a, b in q], fill=1)
        px ^= np.asarray(one)
    cover = px.reshape(N2, up, N2, up).mean((1, 3)).astype(F)
    g = ((np.arange(N2) + 0.5) / N2 * 2 - 1) * EDGE
    X, Y = (q.ravel().astype(F) for q in np.meshgrid(g, g))
    A = np.concatenate([np.array(q, F) for q in rings])
    B = np.concatenate([np.roll(np.array(q, F), -1, 0) for q in rings])
    D = np.full(len(X), 99.0, F)
    for k in range(0, len(A), 48):                                            # to every side of every outline
        a, b = A[k:k + 48], B[k:k + 48] - A[k:k + 48]
        px_, py_ = X[:, None] - a[:, 0], Y[:, None] - a[:, 1]
        h = np.clip((px_ * b[:, 0] + py_ * b[:, 1]) / ((b * b).sum(1) + 1e-12), 0, 1)
        D = np.minimum(D, ((px_ - b[:, 0] * h) ** 2 + (py_ - b[:, 1] * h) ** 2).min(1))
    D = np.sqrt(D).reshape(N2, N2)
    return np.where(cover > 0.5, -D, D).astype(F)


def _look(what, x, y, size=1.0):
    """The same at any place."""
    G = _flat(what)
    a, b = np.clip((x / size / EDGE + 1) / 2 * N2 - 0.5, 0, N2 - 1.001), np.clip((y / size / EDGE + 1) / 2 * N2 - 0.5, 0, N2 - 1.001)
    i, j = a.astype(int), b.astype(int)
    a, b = a - i, b - j
    return ((G[j, i] * (1 - a) + G[j, i + 1] * a) * (1 - b) + (G[j + 1, i] * (1 - a) + G[j + 1, i + 1] * a) * b).astype(F) * size


def _cells(u, v, s):
    """Round stones set as close as they go: (how far from the middle of the nearest, 0..1, where on it: two numbers, its own number 0..1)."""
    h = s * 0.8660254
    best = None
    for k in (0, 1):
        j = np.round((v / h - k) / 2) * 2 + k
        du = u - (np.round(u / s - 0.5 * k) + 0.5 * k) * s
        dv = v - j * h
        d = du * du + dv * dv
        i = np.round(u / s - 0.5 * k)
        own = np.modf(np.abs(np.sin(i * 127.1 + j * 311.7) * 43758.5453))[0]
        if best is None:
            best = [d, du, dv, own]
        else:
            w = d < best[0]
            best = [np.where(w, a, b) for a, b in zip((d, du, dv, own), best)]
    q = 2 / s
    return np.sqrt(best[0]) * q, best[1] * q, best[2] * q, best[3]


# ---------------------------------------------------------------- what they are made of: a tone, 0 to 1
step = lambda a, b, v: (lambda q: q * q * (3 - 2 * q))(np.clip((v - a) / (b - a), 0, 1))


def _studio(rx, ry, rz):
    """What a mirror sees that way: a dark room with a wide lamp above, two upright ones at the sides and a floor that gives some of it back."""
    up = -ry
    v = 0.25 + 0.20 * up + 0.10 * rz + 0.10 * np.sin(5.5 * rx + 3.0 * up + 0.6)
    v = v - 0.20 * np.exp(-((up + 0.06) / 0.12) ** 2)                          # the dark line of the horizon
    v = v + 0.24 * np.exp(-((up + 0.36) / 0.16) ** 2)                          # the floor
    v = v + 0.62 * step(0.34, 0.52, up) * (1 - step(0.80, 0.97, up)) * step(-0.95, -0.55, rx) * (1 - step(0.30, 0.62, rx))
    v = v + 0.55 * step(0.62, 0.74, rx) * (1 - step(0.86, 0.95, rx)) * step(-0.55, -0.3, up)
    v = v + 0.42 * step(0.66, 0.76, -rx) * (1 - step(0.84, 0.93, -rx)) * step(-0.65, -0.35, up) * (1 - step(0.45, 0.65, up))
    return v


def _tones(mat, n, ao, sh, extra, at):
    nx, ny, nz = n
    rx, ry, rz = 2 * nz * nx + 0.50 * at[0] * nz, 2 * nz * ny + 0.55 * at[1] * nz, 2 * nz * nz - 1      # (the room is near: flat sides see different parts of it)
    k = np.sqrt(rx * rx + ry * ry + rz * rz) + 1e-6
    rx, ry, rz = rx / k, ry / k, rz / k
    lit = np.clip(-0.48 * nx - 0.66 * ny + 0.58 * nz, 0, 1)
    edge = (1 - np.clip(nz, 0, 1)) ** 3
    if mat in "ms":                                                           # polished metal
        v = -0.03 + 1.16 * _studio(rx, ry, rz) + 0.22 * lit
        return v * (0.30 + 0.70 * ao) * (0.68 + 0.32 * sh) + 0.10 * edge
    spark = np.clip(-0.42 * rx - 0.62 * ry + 0.66 * rz, 0, 1)
    if mat in "lb":                                                           # lacquer: its own colour, and the lamps on top
        return (0.16 + 0.44 * lit * (0.4 + 0.6 * sh)) * ao + 0.52 * np.clip(_studio(rx, ry, rz) - 0.40, 0, 1) * (0.35 + 0.65 * edge + 0.2) + 0.55 * spark ** 40
    if mat in "gw":                                                           # many small stones: extra (how far from the middle, across, down, a number of its own)
        d, a, b, own = extra
        turn = np.arctan2(b, a) + 6 * own
        star = np.cos(8 * turn + 2.4 * d)
        v = 0.50 + 0.30 * np.sign(star) * (0.35 + 0.65 * step(0.30, 0.42, d)) * np.where(own > 0.5, 1, -1)
        v = np.where(d < 0.36, 0.60 + 0.62 * (own - 0.42) - 0.30 * (a + b), v) + 0.26 * (own - 0.5) + 0.30 * (lit - 0.55)
        return np.where(d > 0.90, 0.08, v) * (0.45 + 0.55 * ao)
    if mat in "kcv":                                                          # cloth
        v = (0.10 + 0.84 * lit * (0.30 + 0.70 * sh)) * (0.25 + 0.75 * ao)
        return v + (0.20 * edge if mat == "v" else 0.05 * edge) + (0.12 * spark ** 8 if mat == "c" else 0)
    return (0.30 + 0.66 * lit * (0.45 + 0.55 * sh)) * (0.35 + 0.65 * ao) + 0.10 * spark ** 20       # paper, paint


# ---------------------------------------------------------------- the things: [(how far, what it is made of)], and what its stones are like
RIM = 0.055


def _sign3(what, size=1.0, deep=0.13, edge=0.075):
    def go(x, y, z, stones):
        d = _look(what, x, y, size) - 0.012
        top = deep - np.clip(edge + d, 0, edge) * 0.95
        body = np.maximum(np.abs(z) - top, d) * 0.80
        if not stones:
            return [(body, "m")], None
        c = _cells(x, y, 0.088)
        pit = np.maximum(np.maximum(np.abs(z) - (deep + 0.016 * (1 - c[0] ** 2)), d + RIM), -0.5) * 0.80
        return [(body, "m"), (pit, "g")], c
    return go


def _sack(x, y, z, stones, say="dollar"):
    a, q = np.arctan2(x, z), hyp(x, z)
    prof = np.array([(-0.47, 0.155), (-0.38, 0.22), (-0.25, 0.40), (-0.08, 0.575), (0.15, 0.715), (0.42, 0.775), (0.64, 0.745), (0.80, 0.63), (0.90, 0.42), (0.93, 0.0)], F)
    yy = np.linspace(-0.47, 0.93, 90)
    from .riches import _smooth                                               # noqa: F401
    k = np.arange(len(prof))
    fine = np.interp(np.linspace(0, len(prof) - 1, 90), k, prof[:, 1])
    fine_y = np.interp(np.linspace(0, len(prof) - 1, 90), k, prof[:, 0])
    w = np.hanning(13)
    pad = lambda v: np.convolve(np.pad(v, 6, mode="edge"), w / w.sum(), "valid")
    R = np.interp(yy, pad(fine_y), pad(fine))
    r = np.interp(y, yy, R).astype(F)
    near = np.exp(-np.clip(y + 0.47, 0, 2) / 0.30)                            # folds that run out of the neck
    r = r * (1 + 0.15 * near * np.sin(9 * a + 1.5 * np.sin(2 * a + 1)) + 0.05 * np.exp(-np.clip(y + 0.47, 0, 2) / 0.62) * np.sin(5 * a + 2.2 * y + 1))
    r = r * (1 + 0.022 * np.sin(3 * a + 5 * y) * np.sin(4.2 * y + 1.0) + 0.016 * np.sin(6 * a - 7 * y + 2) * step(0.1, 0.6, y))
    low = y - (0.905 + 0.02 * np.sin(4 * a))
    body = np.maximum((q - r) * 0.62, np.maximum(low, -0.47 - y) * 0.9)
    u = np.clip((-0.43 - y) / 0.45, 0, 1)                                     # the ruffle above the rope
    mouth = 0.145 + 0.33 * u ** 1.15 + 0.085 * u * np.sin(7 * a + 0.8 * np.sin(3 * a)) + 0.03 * u * np.sin(4 * a + 1)
    top = -0.90 + 0.055 * np.sin(5 * a + 0.5) + 0.03 * np.sin(8 * a)
    ruff = np.maximum(np.abs(q - mouth) - 0.020, np.maximum(top - y, y + 0.43)) * 0.55
    cloth = np.minimum(body, ruff)
    d = _look(say, x, y - 0.33, 0.43)
    print_ = np.where((z > 0) & (d < 0.0), np.minimum(cloth, body) - 0.012, 9.0)
    rope = np.minimum(_torus(x, y + 0.455 - 0.03 * x, z, 0.178, 0.040 + 0.010 * np.sin(13 * a + 34 * y)), _torus(x, y + 0.385 + 0.02 * x, z, 0.190, 0.040 + 0.010 * np.sin(13 * a + 34 * y + 2)))
    ends = []
    for s in (-1, 1):                                                         # two ends of it hang down
        t_ = np.clip((y + 0.40) / 0.40, 0, 1)
        ends.append(hyp(hyp(x - s * (0.05 + 0.13 * t_ + 0.03 * np.sin(5 * t_)), z - (0.20 + 0.26 * t_ ** 0.8)), np.maximum(np.abs(y + 0.20) - 0.20, 0)) - 0.026 - 0.018 * step(0.86, 0.95, t_))
    rope = np.minimum(rope, np.minimum(*ends))
    notes, inks = [], []
    for px, tilt, yaw, rise in ((-0.15, -0.34, 0.3, 0.05), (0.02, 0.05, -0.25, 0.13), (0.17, 0.40, 0.2, 0.02)):
        c, s = math.cos(tilt), math.sin(tilt)
        X, Y = (x - px) * c + (y + 0.80) * s, -(x - px) * s + (y + 0.80) * c
        cy, sy = math.cos(yaw), math.sin(yaw)
        X, Z = X * cy - z * sy, X * sy + z * cy
        for k_ in range(2):
            notes.append(_rbox(X - 0.03 * k_, Y + rise + 0.06 * k_, Z + 0.03 * np.sin(5 * Y) - 0.05 * k_, 0.13, 0.30, 0.012, 0.005) * 0.9)
            line = np.minimum(np.abs(np.maximum(np.abs(X - 0.03 * k_) - 0.105, np.abs(Y + rise + 0.06 * k_) - 0.272)) - 0.008, np.abs(hyp(X - 0.03 * k_, (Y + rise + 0.06 * k_ + 0.06) * 0.72) - 0.060) - 0.016)
            line = np.minimum(line, np.maximum(np.abs(X - 0.03 * k_) - 0.07, np.abs(Y + rise + 0.06 * k_ + 0.215) - 0.018))
            inks.append(np.where(line < 0, notes[-1] - 0.005, 9.0))
    n = np.minimum.reduce(notes)
    return [(cloth * 1.0, "k"), (print_, "m" if stones else "x"), (rope * 0.75, "m"), (n, "p"), (np.minimum.reduce(inks), "y")], None


MESH = 8


def _mic(x, y, z, stones):
    ly = y + 0.56
    ball = np.sqrt(x * x + ly * ly * 0.94 + z * z) - 0.385
    a, h = np.arctan2(x, z), np.arcsin(np.clip(ly / (np.sqrt(x * x + ly * ly + z * z) + 1e-6), -1, 1))
    mesh = np.maximum(np.abs(np.sin(MESH * a + 11 * h)), np.abs(np.sin(MESH * a - 11 * h)))
    ball = (ball - 0.020 * (mesh - 0.7)) * 0.66
    band = np.maximum(hyp(x, z) - 0.418, np.abs(ly) - 0.050) * 0.95
    body = _lathe(x, y, z, [(-0.235, 0.265), (-0.13, 0.262), (0.05, 0.215), (0.94, 0.118), (0.965, 0.10)])
    rings = np.minimum.reduce([_torus(x, y + 0.225, z, 0.262, 0.045), _torus(x, y + 0.115, z, 0.250, 0.020), _torus(x, y - 0.90, z, 0.118, 0.026), np.maximum(hyp(x, z) - 0.108, np.abs(y - 0.965) - 0.035)])
    knob = _rbox(x, y - 0.20, z - 0.19, 0.040, 0.085, 0.045, 0.030)
    out = [(ball, "q"), (np.minimum(band, rings), "m"), (knob, "m")]
    if not stones:
        return [*out, (body, "l")], None
    c = _cells(a * 0.20, y, 0.074)
    return [*out, (body - 0.014 * (1 - c[0] ** 2), "g")], c


def _bar(x, y, z, stones):
    t = (y + 0.25) / 0.50                                                     # narrower at its top
    w, d = 0.80 + 0.13 * t, 0.30 + 0.11 * t
    slope = np.maximum(np.abs(x) - w, np.abs(z) - d) * 0.96
    q = np.maximum(np.abs(x) - w, 0) ** 2 + np.maximum(np.abs(z) - d, 0) ** 2
    body = _blend(np.maximum(slope, np.sqrt(q)), np.abs(y) - 0.25, -0.055)
    dent = np.maximum(np.maximum(np.abs(x) - 0.70, np.abs(z) - 0.205) * 0.9, -(y + 0.222)) if False else None
    s = _look("say:999.9", x, z * 1.0, 0.54) if dent is None else dent
    cut = np.where(y < -0.2, step(-0.008, 0.008, -s) * 0.016, 0)
    frame = np.abs(_rbox(x, 0 * x, z, 0.715, 0.3, 0.222, 0.05))
    cut = cut + np.where(y < -0.2, step(0.0, 0.010, 0.014 - frame) * 0.014, 0)
    return [(((body + cut) * 0.80).astype(F), "m")], None


def _coin(x, y, z, stones):
    q, a = hyp(x, y), np.arctan2(y, x)
    d = _look("dollar", np.where(z < 0, -x, x), y, 0.56)
    h = 0.085 + 0.030 * step(0.835, 0.862, q) + 0.034 * (1 - step(-0.035, 0.005, d))
    h = h + 0.022 * np.clip(1 - ((hyp((np.modf(a / TAU * 40 + 40)[0] - 0.5) * TAU / 40 * 0.785, q - 0.785)) / 0.034) ** 2, 0, 1)
    edge = q - 0.95 + 0.007 * (np.cos(110 * a) > 0)
    body = np.maximum(np.abs(z) - h, edge) * 0.72
    if not stones:
        return [(body, "m")], None
    c = _cells(x, y, 0.078)
    return [(body, "m"), (np.maximum(np.abs(z) - 0.100 - 0.014 * (1 - c[0] ** 2), np.maximum(q - 0.72, -d + 0.02)) * 0.75, "g")], c


def _tag(x, y, z, stones, say="skull"):
    shape = _rbox(x, y, 0 * z, 0.60, 0.95, 9, 0.38)
    hole = hyp(x, y + 0.74) - 0.085
    d = _look(say, x, y - 0.10, 0.44)
    flat = np.maximum(shape, -hole)
    rim = np.maximum(0, 1 - ((flat + 0.055) / 0.050) ** 2)
    h = 0.050 + 0.042 * np.sqrt(rim) + 0.040 * (1 - step(-0.05, 0.005, d))
    body = np.maximum(np.abs(z) - h, flat) * 0.70
    rings = []
    for i in range(9):                                                        # a few balls of its chain
        w = -0.5 * math.pi + (i - 4) * 0.52
        rings.append(np.sqrt((x - 0.19 * math.cos(w) * 1.0) ** 2 + (y + 0.88 - 0.20 * math.sin(w) * 1.0 + 0.0) ** 2 + (z - 0.14 * math.cos(w * 2 + math.pi)) ** 2) - 0.050)
    out = [(body, "m"), (np.minimum.reduce(rings), "s")]
    if not stones:
        return out, None
    c = _cells(x, y, 0.082)
    return [*out, (np.maximum(np.abs(z) - 0.066 - 0.014 * (1 - c[0] ** 2), np.maximum(flat + 0.115, -d + 0.02)) * 0.75, "g")], c


def _lock(x, y, z, stones):
    body = _rbox(x, y - 0.34, z, 0.66, 0.56, 0.25, 0.10)
    plate = _rbox(x, y - 0.34, z, 0.53, 0.43, 0.285, 0.06)
    yy = np.minimum(y + 0.34, 0)
    ring = hyp(hyp(x, yy) - 0.395, z) - 0.095
    ring = np.maximum(ring, y - 0.1)
    key = np.minimum(hyp(x, y - 0.27) - 0.085, np.maximum(np.abs(x) - 0.022 - 0.10 * (y - 0.27), np.abs(y - 0.42) - 0.14))
    lip = np.maximum(key - 0.040, np.abs(z) - 0.315)
    deep = np.maximum(-key, 0 * x - 9)
    screws = np.minimum.reduce([np.sqrt((np.abs(x) - 0.595) ** 2 + (y - 0.34 - s * 0.495) ** 2 + (np.abs(z) - 0.245) ** 2) - 0.032 for s in (-1, 1)])
    hole = (key < 0)
    out = [(np.minimum(body, screws), "m"), (ring, "s"), (np.where(hole, lip + 0.06, np.maximum(lip, deep)), "b" if False else "m")]
    plate = np.where(hole, np.maximum(plate + 0.05, -9), plate)
    dark = np.where(hole, np.maximum(plate, key), 9.0)
    if stones:
        c = _cells(x, y, 0.086)
        return [*out, (np.maximum(plate - 0.014 * (1 - c[0] ** 2), -key + 0.01), "g"), (dark, "b")], c
    return [*out, (np.maximum(plate, -key), "m"), (dark, "b")], None


def _heart(x, y, z, stones):
    """A heart blown up like a cushion, in a thin setting of metal."""
    d = _look("heart", x, y) - 0.01
    u = np.clip(-d / 0.62, 0, 1)
    high = 0.50 * np.sqrt(np.clip(u * (2 - u), 0, 1))
    body = np.maximum(np.abs(z) - high, d) * 0.52
    band = np.sqrt(np.maximum(np.abs(d + 0.005) - 0.018, 0) ** 2 + np.maximum(np.abs(z) - 0.035, 0) ** 2) - 0.035
    if stones:
        c = _cells(x, y, 0.094)
        return [(body, "m"), (band * 0.8, "m"), (np.maximum(np.abs(z) - high - 0.016 * (1 - c[0] ** 2), d + 0.05) * 0.52, "g")], c
    return [(body, "l"), (band * 0.8, "m")], None


def _eight(x, y, z, stones):
    return [(np.sqrt(x * x + y * y + z * z) - 0.95, "8")], None


def _crown(x, y, z, stones):
    a, q = np.arctan2(x, z), hyp(x, z)
    n = 7
    u = np.abs(np.modf(a / TAU * n + n)[0] - 0.5) * 2                         # 1 at a point, 0 between two of them
    top = 0.20 - 0.86 * u ** 1.15
    R = 0.66 + 0.20 * np.clip((0.55 - y) / 1.2, 0, 1.2)
    shell = np.maximum(np.abs(q - R) - 0.030, np.maximum(top - y, y - 0.60)) * 0.55
    w = np.round(a / TAU * n) * TAU / n
    balls = np.sqrt((x - 0.856 * np.sin(w)) ** 2 + (y + 0.60) ** 2 + (z - 0.856 * np.cos(w)) ** 2) - 0.092
    foot = np.minimum(_torus(x, y - 0.60, z, 0.69, 0.062), _torus(x, y - 0.27, z, 0.72, 0.040))
    v = (np.round(a / TAU * 14)) * TAU / 14                                   # large stones round its band
    big = np.sqrt((x - 0.72 * np.sin(v)) ** 2 + ((y - 0.435) * 1.0) ** 2 + (z - 0.72 * np.cos(v)) ** 2) - 0.090
    drop = np.sqrt(((x - 0.77 * np.sin(w)) * 1.3) ** 2 + ((y + 0.10) * 0.75) ** 2 + ((z - 0.77 * np.cos(w)) * 1.3) ** 2) - 0.088
    puff = np.sqrt((q / 0.64) ** 2 + ((y - 0.10) / (0.36 + 0.03 * np.sin(7 * a))) ** 2) * 0.33 - 0.33
    puff = np.maximum(puff, y - 0.45)
    out = [(shell, "m"), (np.minimum(balls, foot), "m"), (puff, "v"), (np.minimum(big, drop) * 0.8, "j")]
    return out, None


def _bottle(x, y, z, stones):
    body = _lathe(x, y, z, [(-0.97, 0.088), (-0.80, 0.090), (-0.52, 0.112), (-0.36, 0.165), (-0.22, 0.262), (-0.08, 0.325), (0.08, 0.342), (0.93, 0.342), (0.965, 0.31)])
    foil = np.maximum(body - 0.010, y + 0.44 + 0.02 * np.sin(8 * np.arctan2(x, z)))
    collar = np.minimum(_torus(x, y + 0.90, z, 0.098, 0.024), _torus(x, y + 0.46, z, 0.118, 0.012))
    a = np.arctan2(x, z)
    near = np.maximum(np.abs(a) - 0.98, np.abs(y - 0.46) - 0.25)
    label = np.where(near < 0, body - 0.008, 9.0)
    d = np.minimum(_look("crown", a * 0.35, y - 0.37, 0.115), np.minimum(np.abs(near + 0.035) - 0.010, _look("say:BIG TIME|BRUT", a * 0.35, y - 0.575, 0.20)))
    gilt = np.where(d < 0, label - 0.007, 9.0)
    if stones:
        c = _cells(a * 0.30, y, 0.066)
        return [(np.minimum(foil, collar), "m"), (np.where((near < 0.02) | (y < -0.44), 9.0, body - 0.012 * (1 - c[0] ** 2)), "g"), (label, "b"), (gilt, "m")], c
    return [(body, "b"), (np.minimum(foil, collar), "m"), (label, "o"), (gilt, "m")], None


def _goblet(x, y, z, stones):
    out = _lathe(x, y, z, [(-0.92, 0.545), (-0.86, 0.560), (-0.55, 0.570), (-0.30, 0.510), (-0.12, 0.365), (0.0, 0.19), (0.07, 0.105), (0.12, 0.105), (0.17, 0.185), (0.23, 0.195), (0.29, 0.12), (0.36, 0.085), (0.56, 0.085), (0.70, 0.13), (0.79, 0.30), (0.84, 0.47), (0.92, 0.50)])
    a = np.arctan2(x, z)
    out = out + 0.012 * np.cos(16 * a) * step(-0.34, -0.20, y) * (1 - step(-0.06, 0.0, y))
    hollow = _lathe(x, y, z, [(-1.2, 0.505), (-0.55, 0.520), (-0.30, 0.45), (-0.2, 0.3)])
    cup = np.maximum(out, -hollow) * 0.85
    rims = np.minimum.reduce([_torus(x, y + 0.915, z, 0.535, 0.026), _torus(x, y + 0.72, z, 0.575, 0.022), _torus(x, y + 0.43, z, 0.560, 0.022), _torus(x, y - 0.91, z, 0.50, 0.030)])
    wine = np.maximum(hyp(x, z) - 0.515, np.abs(y + 0.79) - 0.02)
    v = np.round(a / TAU * 16) * TAU / 16
    big = np.sqrt((x - 0.565 * np.sin(v)) ** 2 + (y + 0.575) ** 2 + (z - 0.565 * np.cos(v)) ** 2) - 0.085
    if stones:
        c = _cells(a * 0.5, y, 0.070)
        band = np.where((y < -0.1) & (y > -0.43) | (y > 0.66), cup - 0.013 * (1 - c[0] ** 2), 9.0)
        return [(np.minimum(cup, rims), "m"), (wine, "l"), (big, "j"), (band, "w")], c
    return [(np.minimum(cup, rims), "m"), (wine, "l"), (big, "j")], None


def _grill(x, y, z, stones):
    """Gold teeth: eight of them along a bow."""
    Z = z + 0.62 * x * x
    teeth = []
    for c, w, h in ((0.150, 0.146, 0.33), (0.420, 0.124, 0.28), (0.655, 0.116, 0.34), (0.865, 0.098, 0.26)):
        for s in (-1, 1):
            yy = y + 0.28 - 0.10 * c * c
            wide = w * (1 - 0.14 * step(0.2, 1.0, yy / (2 * h)))
            teeth.append(_rbox(x - s * c, yy - h * 0.92, Z - 0.05 * np.cos(np.clip((x - s * c) / w, -1, 1) * 1.3), wide, h * 0.92, 0.12, 0.060))
    d = np.minimum.reduce(teeth) * 0.72
    back = _rbox(x, y + 0.02, Z + 0.06, 0.90, 0.26, 0.05, 0.04) * 0.7
    if not stones:
        return [(np.minimum(d, back), "m")], None
    c = _cells(x * (1 + 0.3 * x * x), y, 0.082)
    return [(np.minimum(d + 0.02, back), "m"), (np.maximum(d - 0.010 * (1 - c[0] ** 2), -(z + 0.62 * x * x) + 0.02), "g")], c


def _pager(x, y, z, stones):
    body = _rbox(x, y, z, 0.96, 0.62, 0.22, 0.13)
    bump = _rbox(x, y, z - 0.05, 0.88, 0.54, 0.205, 0.08)
    window = _rbox(x, y + 0.14, 0 * z, 0.72, 0.26, 9, 0.05)
    shell = np.maximum(np.minimum(body, bump), -np.maximum(window, 0.19 - z))
    glass = np.maximum(window, np.abs(z - 0.17) - 0.03)
    say = _look("say:143 911", x - 0.02, y + 0.14, 0.60)
    ink = np.where((say < 0) & (z > 0), glass - 0.004, 9.0)
    frame = np.maximum(np.abs(window) - 0.030, np.abs(z - 0.225) - 0.045)
    keys = np.minimum(_rbox(x + 0.56, y - 0.34, z - 0.25, 0.13, 0.072, 0.05, 0.035), _rbox(x + 0.22, y - 0.34, z - 0.25, 0.13, 0.072, 0.05, 0.035))
    call = _rbox(x - 0.48, y - 0.34, z - 0.25, 0.20, 0.072, 0.05, 0.035)
    out = [(shell, "b"), (glass, "n"), (ink, "i"), (np.minimum(frame, keys), "m"), (call, "l")]
    if not stones:
        return out, None
    c = _cells(x, y, 0.080)
    return [*out, (np.maximum(np.maximum(shell - 0.014 * (1 - c[0] ** 2), 0.20 - z), 0.045 - window), "g")], c


def _ring(x, y, z, stones):
    q, a = hyp(x, y - 0.22), np.arctan2(y - 0.22, x)
    up = np.exp(-((a + math.pi / 2) / 0.42) ** 2)                             # it grows wider towards its stone
    band = np.maximum(hyp(q - 0.60, z / (1.5 + 0.9 * up)) - 0.085 - 0.03 * up, -9) * 0.55
    seat = np.maximum(hyp(x, z) - 0.10 - 0.55 * np.clip(-0.42 - y, 0, 0.3), np.maximum(-0.70 - y, y + 0.34)) * 0.7
    claws = []
    for i in range(4):
        w = TAU * (i + 0.5) / 4
        t_ = np.clip((-0.40 - y) / 0.36, 0, 1)
        r_ = 0.10 + 0.34 * t_ ** 0.8
        claws.append(np.maximum(hyp(x - r_ * math.sin(w), z - r_ * math.cos(w)) - 0.040, np.maximum(-0.80 - y, y + 0.40)) * 0.7)
    metal = np.minimum(np.minimum(band, seat), np.minimum.reduce(claws))
    if not stones:
        return [(metal, "m")], None
    c = _cells(a * 0.60, z, 0.082)
    return [(metal, "m"), (np.where((y < 0.35) & (np.abs(z) < 0.105), band - 0.012 * (1 - c[0] ** 2), 9.0), "w")], c


BODY = {"heart": _heart, "ring": _ring, "sack": _sack, "mic": _mic, "bar": _bar, "coin": _coin, "tag": _tag, "lock": _lock, "eight": _eight, "crown3": _crown, "bottle": _bottle, "goblet": _goblet, "s_grill": _grill, "pager": _pager,
        **{"s_" + k: _sign3(k) for k in ("biohazard", "radio", "volt", "fire", "poison", "aim", "crown", "dollar", "star", "skull")}}
#                how far it turns to and fro, how far it nods, from how high we see it, how it leans
POSE = {"heart": (0.60, 0.12, 0.10, 0.22), "ring": (0.60, 0.10, 0.20, 0.24), "sack": (0.45, 0.05, 0.20, 0.10), "mic": (0.9, 0.10, 0.28, 0.55), "bar": (0.55, 0.10, 0.62, 0.16), "coin": (0.72, 0.16, 0.14, 0.2), "lock": (0.50, 0.10, 0.12, 0.16), "tag": (0.55, 0.12, 0.10, 0.25), "eight": (0.45, 0.25, 0.12, 0.2),
        "crown3": (0.45, 0.06, 0.34, 0.16), "bottle": (0.45, 0.05, 0.16, 0.30), "goblet": (0.20, 0.06, 0.34, 0.18), "s_grill": (0.45, 0.14, 0.10, 0.14), "pager": (0.50, 0.14, 0.18, 0.22)}


def _turn(yaw, pitch):
    a, b, c, d = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    return np.array([[1, 0, 0], [0, c, d], [0, -d, c]], F) @ np.array([[a, 0, b], [0, 1, 0], [-b, 0, a]], F)


def _seen(kind, stones, M, n):
    """It as we see it: what it is made of at every place (a letter, "" beside it), and how bright."""
    u = 2.5 / n
    g = ((np.arange(n) - (n - 1) / 2) * u).astype(F)
    X, Y = (q.ravel() for q in np.meshgrid(g, g))
    near = X * X + Y * Y < 1.56
    at = np.nonzero(near)[0]
    X, Y = X[at], Y[at]
    Z = np.sqrt(np.maximum(1.57 - X * X - Y * Y, 0)).astype(F)
    body = BODY[kind]
    into = lambda x, y, z: (M[0, 0] * x + M[1, 0] * y + M[2, 0] * z, M[0, 1] * x + M[1, 1] * y + M[2, 1] * z, M[0, 2] * x + M[1, 2] * y + M[2, 2] * z)
    far = lambda x, y, z: functools.reduce(np.minimum, [q for q, _m in body(*into(x, y, z), stones)[0]])
    live, hit = np.arange(len(X)), np.zeros(len(X), bool)
    for i in range(90):
        d = far(X[live], Y[live], Z[live])
        Z[live] -= np.clip(d, -0.04, 0.5)
        done = np.abs(d) < 0.0022
        hit[live[done]] = True
        live = live[~done & (Z[live] > -1.3)]
        if not len(live):
            break
    hit[live[np.abs(far(X[live], Y[live], Z[live])) < 0.012] if len(live) else []] = True
    X, Y, Z, at = X[hit], Y[hit], Z[hit], at[hit]
    e, N = 0.006, [0, 0, 0]
    for s in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)):
        d = far(X + s[0] * e, Y + s[1] * e, Z + s[2] * e)
        N = [q + k * d for q, k in zip(N, s)]
    k = np.sqrt(sum(q * q for q in N)) + 1e-9
    N = [q / k for q in N]
    ao = 1.0
    for i in range(1, 5):
        h = 0.05 * i * i ** 0.3
        ao = ao - np.clip(h - far(X + N[0] * h, Y + N[1] * h, Z + N[2] * h), 0, 1) * 2.1 / 2 ** i / 0.32 * 0.9
    ao, sh = np.clip(ao, 0, 1), 1.0
    for i in range(1, 9):                                                     # its own shadow
        h = 0.07 * i
        sh = np.minimum(sh, 0.5 + 4.0 * far(X - 0.48 * h + N[0] * 0.02, Y - 0.66 * h + N[1] * 0.02, Z + 0.58 * h + N[2] * 0.02) / (0.3 + h))
    sh = np.clip(sh, 0, 1)
    D, extra = body(*into(X, Y, Z), stones)
    who = np.argmin(np.stack([q for q, _m in D]), 0)
    names = np.array([m for _q, m in D])[who]
    v = np.zeros(len(X), F)
    P = into(X, Y, Z)
    for m in np.unique(names):
        w = names == m
        v[w] = _tones("m" if m == "q" else m, [q[w] for q in N], ao[w], sh[w], None if extra is None else [q[w] for q in extra], (X[w], Y[w]))
        if m == "k":                                                          # coarse cloth: threads
            a, h = np.arctan2(P[0][w], P[2][w]), P[1][w]
            v[w] += 0.022 * np.sign(np.sin(70 * a)) * np.sign(np.sin(62 * h)) + 0.03 * np.sin(5 * a + 3) * np.sin(7 * h)
        if m == "q":                                                          # wire cloth: dark between its wires
            a, h = np.arctan2(P[0][w], P[2][w]), np.arcsin(np.clip((P[1][w] + 0.56) / 0.40, -1, 1))
            v[w] = v[w] * (0.10 + 1.05 * step(0.74, 0.92, np.maximum(np.abs(np.sin(MESH * a + 11 * h)), np.abs(np.sin(MESH * a - 11 * h)))))
        if m == "j":                                                          # large stones, each with a table and facets round it
            nx, ny, nz = (q[w] for q in N)
            t = np.arctan2(ny, nx)
            v[w] = np.where(nz > 0.90, 0.62 - 0.5 * (nx + ny), 0.46 + 0.26 * np.sign(np.sin(6 * t + 1)) + 0.25 * (-0.5 * nx - 0.7 * ny)) * (0.5 + 0.5 * ao[w])
        if m == "8":
            x, y, z = (q[w] for q in P)
            c, s = math.cos(-0.15), math.sin(-0.15)
            y, z = y * c - z * s, y * s + z * c
            q = np.sqrt(x * x + y * y)
            a = np.minimum(np.abs(hyp(x / 0.90, y + 0.125) - 0.098), np.abs(hyp(x / 0.95, y - 0.095) - 0.120)) - 0.036
            white = (q < 0.47) & (z > 0)
            names[np.nonzero(w)[0][white & (a > 0)]] = "e"
            base = v[w]
            lit = np.clip(-0.48 * N[0][w] - 0.66 * N[1][w] + 0.58 * N[2][w], 0, 1)
            r_ = (2 * N[2][w] * N[0][w], 2 * N[2][w] * N[1][w], 2 * N[2][w] ** 2 - 1)
            shine = np.clip(_studio(*r_) - 0.42, 0, 1)
            v[w] = np.where(white & (a > 0), 0.34 + 0.60 * lit + 0.5 * shine, 0.03 + 0.22 * lit ** 2 + 1.1 * shine) + 0 * base
    full, tone = np.full(n * n, "", dtype="<U1"), np.zeros(n * n, F)
    full[at], tone[at] = names, v
    return full.reshape(n, n), tone.reshape(n, n)


STEPS = {"m": 18, "q": 12, "s": 14, "l": 12, "b": 12, "g": 7, "w": 7, "j": 7, "k": 15, "v": 10, "p": 6, "8": 14, "e": 7}


@functools.lru_cache(maxsize=640)
def _cut(kind, stones, step_, many, n):
    """The thing at one step of its to and fro, cut into flat shapes: [(what it is made of, tone or None for its outline, rings)], in units of its radius."""
    if kind == "diamond":
        full, tone = _brilliant(step_ / many, n)
    elif kind in ("coin:", "heart:"):                                       # all the way round
        full, tone = _seen(kind[:-1], False, _turn(TAU * step_ / many, 0.22), n)
    else:
        swing, nod, high, _lean = POSE.get(kind, (0.55, 0.16, 0.10, 0.2))
        w = TAU * step_ / many
        full, tone = _seen(kind, stones, _turn(swing * math.sin(w), high + nod * math.sin(w + 1.1)), n)
    from .trippy import _over
    from .ugkit import gauss
    on_ = full != ""
    if not on_.any():
        return ()
    u = 2.5 / n
    soft = lambda q, k=0.7: gauss(np.asarray(q, float), k)

    def put(G, x0, y0):
        return [(np.array(r, F) + (x0 - (n - 1) / 2, y0 - (n - 1) / 2)) * F(u) for r in _over(G, 0.0) if len(r) > 3]
    out = [("", None, put(soft(on_, 1.15) - 0.22, 0, 0))]
    whole = soft(on_, 1.15) - 0.47
    for m in sorted(set(full[on_].tolist()), key="bkvlpyoxnmqsgwj8ei".index):
        w = full == m
        J, I = np.nonzero(w.any(1))[0], np.nonzero(w.any(0))[0]
        y0, y1, x0, x1 = max(0, J[0] - 4), J[-1] + 5, max(0, I[0] - 4), I[-1] + 5
        w = w[y0:y1, x0:x1]
        c = soft(w, 0.6)
        part = np.minimum(c - 0.42, whole[y0:y1, x0:x1])
        fine = 0.45 if m in "gwji" else 0.8 if m in "kvb" else 0.62
        g = soft(np.where(w, tone[y0:y1, x0:x1], 0), fine) / np.maximum(soft(w, fine), 0.08)
        many_ = STEPS.get(m, 8)
        for i in range(many_):
            r = put(part if i == 0 else np.minimum((g - i / many_) * 5, part), x0, y0)
            if r:
                out.append((m, (i + 0.5) / many_, r))
    return tuple(out)


# ---------------------------------------------------------------- a cut diamond: light goes in, from side to side, and comes out again
@functools.lru_cache(maxsize=2)
def _facets():
    """The sides of a brilliant: (their directions, how far off they lie)."""
    N = [(0, -1, 0, 0.36)]
    D = math.radians
    for i in range(8):
        a = TAU * i / 8
        for off_, lean, at in ((0.0, 34.5, 0.0), (0.5, 22.0, 1.0), (0.25, 41.0, 2.0), (0.75, 41.0, 2.0)):
            b, t = a + off_ * TAU / 8, D(lean)
            n = (math.sin(t) * math.cos(b), -math.cos(t), math.sin(t) * math.sin(b))
            # crown: through the girdle at r = 0.97 (main), a little within for the star, a little without for the halves
            far = {0.0: 0.975 * math.sin(t), 1.0: 0.560 * math.sin(t) + 0.345 * math.cos(t), 2.0: 0.990 * math.sin(t)}[at]
            N.append((*n, far))
        for off_, lean, r in ((0.0, 41.0, 0.965), (0.25, 42.3, 0.985), (0.75, 42.3, 0.985)):
            b, t = a + off_ * TAU / 8, D(lean)
            N.append((math.sin(t) * math.cos(b), math.cos(t), math.sin(t) * math.sin(b), r * math.sin(t) + 0.05 * math.cos(t)))
    for i in range(32):
        a = TAU * i / 32
        N.append((math.cos(a), 0, math.sin(a), 1.0))
    N = np.array(N, F)
    return N[:, :3], N[:, 3]


def _brilliant(t, n):
    """It seen half from above; t: an eighth of a turn."""
    N, off_ = _facets()
    M = _turn(t * TAU / 8, 0.36)
    N = (M @ N.T).T.astype(F)
    N0 = N @ np.array([0, 0.18, 0], F) * 0
    u = 2.5 / n
    g = ((np.arange(n) - (n - 1) / 2) * u).astype(F)
    X, Y = np.meshgrid(g, g)
    O = np.stack([X.ravel(), Y.ravel() + 0.20, np.full(n * n, 3, F)], 1).astype(F)
    V = np.zeros_like(O)
    V[:, 2] = -1
    dn, on_ = V @ N.T, O @ N.T
    with np.errstate(divide="ignore", invalid="ignore"):
        q = (off_ - on_) / dn
    enter = np.where(dn < 0, q, -9).max(1)
    leave = np.where(dn > 0, q, 99).min(1)
    hit = enter < leave
    who = np.where(dn < 0, q, -9).argmax(1)[hit]
    P, V = O[hit] + V[hit] * enter[hit][:, None], V[hit]
    nn = N[who]
    look = lambda R: _studio(R[:, 0], R[:, 1], R[:, 2])
    R = V - 2 * (V * nn).sum(1)[:, None] * nn
    c = -(V * nn).sum(1)
    fres = 0.17 + 0.83 * (1 - c) ** 5
    v = fres * 1.3 * look(R)
    eta = 1 / 2.42
    k = 1 - eta * eta * (1 - c * c)
    V = eta * V + (eta * c - np.sqrt(k))[:, None] * nn
    power = 1 - fres
    for _b in range(7):
        dn = V @ N.T
        with np.errstate(divide="ignore", invalid="ignore"):
            q = np.where(dn > 1e-4, (off_ - P @ N.T) / dn, 99)
        i = q.argmin(1)
        P = P + V * np.maximum(q[np.arange(len(q)), i], 0)[:, None]
        nn = N[i]
        c = (V * nn).sum(1)
        s2 = 2.42 ** 2 * (1 - c * c)
        out = s2 < 1
        T_ = 2.42 * V - (2.42 * c - np.sqrt(np.maximum(1 - s2, 0)))[:, None] * nn
        b = T_[:, 2] > 0.35                                                   # (what comes straight back to us meets our own dark shape)
        v = v + np.where(out, power * (0.15 + 1.9 * np.clip(look(T_), 0, 1) ** 1.4) * np.where(b & (T_[:, 2] > 0.95), 0.3, 1.0), 0)
        power = np.where(out, power * 0.12, power * 0.97)
        V = V - 2 * c[:, None] * nn
        P = P - nn * 1e-4
    full, tone = np.full(n * n, "", dtype="<U1"), np.zeros(n * n, F)
    at = np.nonzero(hit)[0]
    full[at], tone[at] = "j", np.clip(0.02 + 0.98 * v, 0, 1)
    return full.reshape(n, n), tone.reshape(n, n)


# ---------------------------------------------------------------- on the page
CLOTH = (("#1E1408", "#4A3418", "#86643A", "#BC9662", "#E2C697", "#F8EBD0"), ("#03150A", "#0A3A1E", "#14663A", "#279A5C", "#6AD096", "#DDFBE8"), ("#040406", "#101116", "#22242C", "#3E414E", "#7B8090", "#D8DCE6"))
PAPER = ("#35423A", "#6B7C6E", "#9CAB98", "#C6D0BC", "#E6ECDB", "#FBFDF4")
INKS = {"b": ("#020203", "#0A0B0F", "#181A21", "#343843", "#7C8394", "#FFFFFF"), "p": PAPER, "y": ("#14241A", "#22392B", "#38553F", "#5A7A62", "#86A18A", "#B4C6B4"), "o": ("#4A3A1E", "#8E7A50", "#C9B98E", "#E9DEC0", "#F8F2E0", "#FFFFFF"), "n": ("#2A4A12", "#5C8A24", "#8CC23C", "#B4E858", "#D6FF8E", "#F4FFD8"),
        "i": ("#0A1404", "#0F1C06", "#142408", "#1A2C0C", "#22380F", "#2C4614"), "8": ("#020203", "#08090D", "#15171E", "#343843", "#8D94A6", "#FFFFFF"), "e": ("#6A6252", "#A79F8C", "#D9D2C2", "#F3EEE2", "#FFFFFF", "#FFFFFF"),
        "w": ("#1B252D", "#5A6C76", "#9CB0B8", "#D2E0E4", "#F4FAFA", "#FFFFFF"), "x": ("#050302", "#0C0907", "#16110C", "#221B13", "#3A2F22", "#5C4C38")}


def _shade(C, v):
    from .core import mix
    v = max(0.0, min(0.999, v)) * (len(C) - 1)
    return mix(C[int(v)], C[int(v) + 1], v - int(v))


def draw(kind):
    """In the way of things.MAKE."""
    def go(P, x, y, r, t, own, C, turns, finish="gold"):
        from . import bling, things
        live = things.LIVE.get()
        cv = anim.opencv() is not None
        stones = finish == "stones" and kind not in ("sack", "bar", "eight", "crown3", "diamond")
        n = (150 if r > 0.055 * live else 96) if live and cv else (190 if stones else 230) if cv else 110
        many = (120 if kind == "diamond" else 160) if live else 12
        ph = (own % 997) / 997
        w = (turns * (2 if kind == "diamond" else 1) * (t or 0.0) + ph) % 1.0
        k = int(w * many + 0.5) % many
        gold, steel = bling.REAL["gold"], bling.REAL["silver"]
        metal = steel if finish == "chrome" or finish == "stones" and own % 3 == 0 else gold
        pal = {"m": metal, "q": metal, "s": gold if metal is steel and kind == "tag" else steel, "g": C, "j": C, "l": (mixed(C[0], 0.5), *C[:4], "#FFFFFF") if kind != "heart" or own % 9 else metal, "v": (mixed(C[0], 0.6), *C[:4]), "k": CLOTH[(0, 0, 1, 2, 0)[own % 5]], "c": C, **{a: b for a, b in INKS.items()}}
        if kind == "sack" and own % 5 == 3 or kind == "sack" and finish == "stones":
            pal["x"] = metal
        lean = POSE.get(kind, (0, 0, 0, 0.3))[3]
        side = -1 if own // 7 % 2 else 1
        roll = lean * side * (0.55 + 0.45 * ((own // 11) % 97) / 97) + 0.07 * math.sin(TAU * (w + 0.2))
        if kind == "mic":
            roll = 0.62 * side + 0.10 * math.sin(TAU * (w + 0.2))
        def put(cut, x, y, r, roll):
            co, si = r * math.cos(roll), r * math.sin(roll)
            A = np.array([[co, si], [-si, co]], F)
            for m, v, rings in cut:
                c = "#08060A" if v is None else _shade(pal.get(m, metal), v)
                R = [q @ A + (F(x), F(y)) for q in rings]
                P.append((R if live else [q.tolist() for q in R], c))
        glass = params.get().word_set >= 44
        if kind == "diamond" and glass:
            from . import cleargem
            if params.get().bl_stone == "auto" and own % 10 < 7:              # most have no colour of their own
                C = bling.STONE["diamond"]
            cleargem.lay(P, x, y, r, int(w * 90 + 0.5) % 90 if live else k, 90 if live else many, C, (190 if r > 0.055 * live else 130) if live and cv else 360 if cv else 130, roll, things.PAGE.get(), bool(live))
        else:
            put(_cut(kind, stones, k, many, n), x, y, r, roll)
        if kind == "ring":                                                    # its stone, in its claws
            a = TAU * k / many
            X, Y, Z = _turn(0.60 * math.sin(a), 0.20 + 0.10 * math.sin(a + 1.1)) @ np.array([0, -0.70, 0], F)
            pal["j"] = bling.STONE["diamond"] if own % 3 else C
            at_ = (x + r * (X * math.cos(roll) - Y * math.sin(roll)), y + r * (X * math.sin(roll) + Y * math.cos(roll)), 0.50 * r)
            if glass:
                from . import cleargem
                cleargem.lay(P, *at_, (k * 90 // many) % 90 if live else k, 90 if live else many, pal["j"], 130 if live or not cv else 230, roll, things.PAGE.get(), bool(live))
            else:
                put(_cut("diamond", False, k % many, many, max(84, n // 2)), *at_, roll)
        if kind in ("ring", "diamond", "crown3", "goblet", "coin", "mic", "tag"):       # a flash of light
            q = (0.5 + 0.5 * math.sin(TAU * (3 * w + 0.3))) ** 2
            a, b = {"ring": (0.16, -0.86), "diamond": (-0.34, -0.40), "mic": (-0.18, -0.80), "crown3": (-0.52, 0.40), "goblet": (-0.48, -0.86)}.get(kind, (-0.40, -0.52))
            things._flare(P, x + r * (a * math.cos(roll) - b * math.sin(roll)), y + r * (a * math.sin(roll) + b * math.cos(roll)), r * (0.16 + 0.26 * q))
    return go


def fall(kind, x, y, r, turn, roll, live):
    """A coin or a stone that tumbles down (moneyrain.py); turn: how far it has gone round, in turns."""
    from . import bling
    many = 96 if live else 24
    if kind != "coin" and params.get().word_set >= 44:
        from . import cleargem
        P = []
        cleargem.lay(P, x, y, r, int((turn * 4 % 1.0) * 90) % 90 if live else int((turn * 4 % 1.0) * 24), 90 if live else 24, bling.STONE["diamond"], 130 if live else 190, roll, None, bool(live))
        return P
    k = int((turn % 1.0) * many + 0.5) % many
    n = (84 if r < 60 else 120) if live else 130
    if kind == "coin":
        cut, pal = _cut("coin:", False, k, many, n), bling.REAL["gold"]
    elif kind == "heart":
        cut, pal = _cut("heart:", False, k, many, n), bling.STONE["ruby"]
        pal = (mixed(pal[0], 0.5), *pal[:4], "#FFFFFF")
    else:
        cut, pal = _cut("diamond", False, k, many, n), bling.STONE["diamond"]
        pal = (mixed(pal[0], 0.55), *pal)
    co, si = r * math.cos(roll), r * math.sin(roll)
    A, out = np.array([[co, si], [-si, co]], F), []
    for m_, v, rings in cut:
        R = [q @ A + (F(x), F(y)) for q in rings]
        out.append((R if live else [q.tolist() for q in R], "#08060A" if v is None else _shade(pal if kind != "heart" or m_ == "l" else bling.REAL["gold"], v)))
    return out


def mixed(c, k):
    from .core import mix
    return mix(c, "#000000", k)


KINDS = [*BODY, "diamond"]
MAKE = {k: draw(k) for k in KINDS}
