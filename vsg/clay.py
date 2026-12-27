"""Blobs and soft letters that change their shape in steps, as clay does in a stop motion film, while they glide smoothly over the page:
they bounce off its edges, hover, or run across it. Every blob is a cut-out with its own dots, so it can stand anywhere, also between two pixels."""
import contextlib
import math
import zlib

import numpy as np

from . import anim, params
from .core import Path, Shape

TAU = math.tau
MORPHS = {"auto": "Auto", "clay": "Choppy, like clay", "smooth": "Smooth"}
PATHS = {"auto": "Auto", "bounce": "Bounce off the edges", "hover": "Hover", "scroll": "Run across", "still": "Stay in place"}
A_SECOND = {"clay": 8, "smooth": 24}                                          # so many new shapes a second
STYLES = {"cmyk_blobs", "dither_blobs", "blob_type"}


def _pick(name, of):
    return of[zlib.crc32(f"{anim._SEED.get()}|{name}".encode()) % len(of)]


def morph():
    p = params.get().blob_morph
    if anim._ACT.get() == "clay":                                             # Movement: Claymation, in the Videos window
        return "clay"
    return p if p in A_SECOND else _pick("morph", ["clay", "clay", "smooth"])


def path(of):
    p = params.get().blob_path
    return p if p in PATHS and p != "auto" else _pick("path", of)


@contextlib.contextmanager
def held():
    """The moment the shapes stand at: the last step before now."""
    n = max(1, round(A_SECOND[morph()] * anim.seconds()))
    tok = anim._T.set(math.floor(anim.t() * n + 1e-6) / n)
    try:
        yield
    finally:
        anim._T.reset(tok)


_KEPT = {}


def kept(name, W, H, make):
    """What make() gives for the shapes of this moment, made once for all the pictures that show them."""
    with held():
        key = (name, anim._SEED.get(), W, H, repr(params.get()), anim.seconds(), anim._ACT.get(), anim.t())
        if key not in _KEPT:
            while len(_KEPT) > 3:
                _KEPT.pop(next(iter(_KEPT)))
            _KEPT[key] = make()
        return _KEPT[key]


def squeeze(P, r):
    """The balls of a blob pushed about: long slow waves, and as clay a thumb's worth of unevenness at every step."""
    t = anim.t()
    own = zlib.crc32(np.round(P, 5).tobytes())
    q = np.random.RandomState(own % 2 ** 31)
    p, k = q.uniform(0, TAU, (len(r), 4)), q.choice([2.6, 3.4, 4.4], (len(r), 4))
    turn = np.array([[anim.per_loop(x) for x in row] for row in k])
    w = np.sin(TAU * turn * t + p)
    size = float(np.abs(P).max() + r.max())
    P, r = P + 0.075 * size * w[:, :3], r * (1.04 + 0.13 * w[:, 3])
    if morph() == "clay":
        z = np.random.RandomState((own + int(round(t * 1e5)) * 7919) % 2 ** 31)
        P, r = P + z.uniform(-0.022, 0.022, P.shape) * size, r * (1 + z.uniform(-0.05, 0.05, len(r)))
    return P, r


# ---------------------------------------------------------------- cut-outs
class Cut:
    """A small picture in pixels: idx (0 = nothing there) and the colour of every number."""

    def __init__(s, idx, cols):
        n = np.bincount(idx.ravel(), minlength=len(cols))
        n[0] = 0
        s.shape, s.parts = idx.shape, []
        left = idx > 0
        for k in np.argsort(-n, kind="stable"):                               # every colour lies on all those that follow: no line can show between two pixels
            if not n[k]:
                break
            a = np.pad(left, ((0, 0), (1, 1))).astype(np.int8)
            d = np.diff(a, axis=1)
            y, x0 = np.nonzero(d == 1)
            x1 = np.nonzero(d == -1)[1]
            s.parts.append((cols[k], x0, x1, y))
            left = left & (idx != k)

    def put(s, doc, layer, px, x, y, swap=None):
        """Lay it down with its corner at (x, y), in pixels of the size px."""
        for c, x0, x1, row in s.parts:
            a, b, t = ((x0 + x) * px).tolist(), ((x1 + x) * px).tolist(), ((row + y) * px).tolist()
            cmds = []
            for u, w, v in zip(a, b, t):
                cmds += [("M", u, v), ("L", w, v), ("L", w, v + px), ("L", u, v + px), ("Z",)]
            doc.add(layer, Shape(Path(cmds), fill=c))


# ---------------------------------------------------------------- ways over the page
def _round_trip(period):
    """How far along a way of so many seconds: whole rounds in the loop; a short preview shows just the start of one."""
    s = anim.seconds()
    return anim.t() * (max(1, round(s / period)) if s >= 6 else s / period)


def _tri(p):
    p = p % 1.0
    return 2 * p if p < 0.5 else 2 - 2 * p


_WAYS = {}


def _trips(S, w, h, name):
    """For each blob how it goes from wall to wall: [(from, to, where it starts, trips)] across and down. Of a few ways it could take, the one
    on which it is least in the way of the others."""
    key = (anim._SEED.get(), name, w, h, tuple(S))
    if key in _WAYS:
        return _WAYS[key]
    ks = [(1, 1), (1, 2)] if w > h * 1.2 else [(1, 1), (2, 1)] if h > w * 1.2 else [(1, 1), (1, 2), (2, 1)]
    U = np.linspace(0, 1, 90, endpoint=False)
    tri = lambda p: 1 - np.abs(2 * (p % 1.0) - 1)
    out, went = {}, []
    for i in sorted(range(len(S)), key=lambda i: -S[i][2]):                   # the largest choose first
        x, y, r = S[i]
        q = np.random.RandomState((zlib.crc32(f"{key[0]}|{name}|{i}".encode())) % 2 ** 31)
        best = None
        for kx, ky in ks:
            for sx in (0, 1):
                for sy in (0, 1):
                    way, at = [], []
                    for z, size, k, s in ((x, w, kx, sx), (y, h, ky, sy)):
                        e = r * (0.92 if r < 0.22 * min(w, h) else 0.45)       # the giants dip past the edge
                        lo, hi = min(e, z, size * 0.5), max(size - e, z, size * 0.5)
                        f = (z - lo) / max(1e-6, hi - lo) / 2
                        way.append((lo, hi, 1 - f if s else f, k))
                        at.append(lo + (hi - lo) * tri(way[-1][2] + k * U))
                    P = np.stack(at)
                    bad = sum(np.clip(1 - np.hypot(*(P - Q)) / (0.95 * (r + r2)), 0, 1).sum() for Q, r2 in went) + 0.6 * q.rand()
                    if best is None or bad < best[0]:
                        best = (bad, way, P)
        out[i] = best[1]
        went.append((best[2], r))
    _WAYS.clear()
    _WAYS[key] = out
    return out


def places(S, w, h, how, name="way"):
    """S: [(x, y, half size)]. Where each of them stands now: [[(x, y), ...]] (more than once while it runs over an edge)."""
    m, out = min(w, h), []
    trips = _trips(S, w, h, name) if how == "bounce" else None
    side = zlib.crc32(f"{anim._SEED.get()}|side".encode())
    for i, (x, y, r) in enumerate(S):
        q = np.random.RandomState(zlib.crc32(f"{anim._SEED.get()}|{name}|{i}".encode()) % 2 ** 31)
        if how == "bounce":
            u = _round_trip(11)
            out.append([tuple(lo + (hi - lo) * _tri(f + k * u) for lo, hi, f, k in trips[i])])
        elif how == "hover":
            a, b = q.uniform(0, TAU, 2)
            k1, k2 = anim.per_loop(q.choice([2.6, 3.2, 4.0])), anim.per_loop(q.choice([4.0, 5.0, 6.5]))
            g = 0.045 * m + 0.10 * min(r, 0.3 * m)
            t = anim.t()
            out.append([(x + 0.55 * g * (math.sin(TAU * k2 * t + a) - math.sin(a)), y + g * (math.sin(TAU * k1 * t + b) - math.sin(b)))])
        elif how == "scroll":
            big = r * 1.12
            fast = 2 if max(s[2] for s in S) < 0.24 * m and r < 0.7 * max(s[2] for s in S) and i % 2 else 1        # some of the small ones run in front
            across = side % 3 != 0 if w >= h * 0.8 else side % 3 == 0
            z, size = (x, w) if across else (y, h)
            span = size + 2 * big
            go = _round_trip(13 if across else 10) * fast * (1 if side % 2 else -1)
            p = (z + big + go * span) % span - big
            out.append([(p, y) if across else (x, p)])
        else:
            out.append([(x, y)])
    return out
