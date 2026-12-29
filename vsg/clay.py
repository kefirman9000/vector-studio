"""Blobs and soft letters that change their shape in steps, as clay does in a stop motion film, while they glide smoothly over the page:
they bounce off its edges, hover, or run across it. Every blob is a cut-out with its own dots, so it can stand anywhere, also between two pixels."""
import contextlib
import math
import zlib

import numpy as np

from . import anim, params
from .core import Path, Shape

TAU = math.tau
MORPHS = {"auto": "Auto", "clay": "Claymation (choppy shapes, smooth turning)", "smooth": "Smooth"}
DEPTHS = {"auto": "Auto", "wobble": "3D wobble", "flat": "Flat"}
PATHS = {"auto": "Auto", "bounce": "Bounce off the edges", "hover": "Hover", "scroll": "Run across", "still": "Stay in place"}
LOOKS = {"auto": "Random", "clay": "As designed", "glow": "Glow in the dark green", "glow_purple": "Glow in the dark purple", "glow_orange": "Glow in the dark orange", "glow_ice": "Glow in the dark ice blue", "glow_pink": "Glow in the dark pink", "glow_any": "Glow in the dark, any color"}
A_SECOND = {"clay": 8, "smooth": 24}                                          # so many new shapes a second; how a blob turns and where it is stay smooth
STYLES = {"cmyk_blobs", "dither_blobs", "blob_type", "clay_eyes", "blob_orbit", "blob_tumble"}


def _pick(name, of):
    return of[zlib.crc32(f"{anim._SEED.get()}|{name}".encode()) % len(of)]


def morph():
    p = params.get().blob_morph
    if anim._ACT.get() == "clay":                                             # Movement: Claymation, in the Videos window
        return "clay"
    return p if p in A_SECOND else _pick("morph", ["clay", "clay", "smooth"])


def glows(rng):
    """Is this one made of green stuff that glows in the dark? Asked for, or now and then by chance (never in designs from before there was any).
    -> (its name, the dark page as it is lit up, the blobs from their rim to the brightest spot), or None. rng is only looked at."""
    import random

    from . import picks
    p = params.get()
    look, r = p.blob_look, random.Random(repr(rng.getstate()[1][:4]) + "glow")
    if look == "auto" and (p.word_set < 5 or r.random() > 0.14 or p.background not in ("palette", "dark") or picks.get("back") or picks.one("page")):
        look = "clay"
    elif look == "auto":
        look = "glow" if p.word_set < 9 else "glow_any"
    if not look.startswith("glow"):
        params.note(blob_look="clay")
        return None
    col = look[5:] or "green"
    col = r.choice(["green", "green", *GLOWS]) if col == "any" else col
    params.note(blob_look="glow" if col == "green" else "glow_" + col)
    return r.choice(GLOWS[col])


GREEN = [("Glow In The Dark Green", ["#020705", "#05200F", "#084A24", "#0E7A3C", "#1FB357"], ["#0B6B38", "#1FBF56", "#6BF06A", "#C8FF8A", "#F6FFD2"]),
         ("Radioactive Green", ["#030805", "#0A2409", "#1A500F", "#328516", "#57B820"], ["#2F7F12", "#6CCB1E", "#B6F53A", "#E6FF8C", "#FBFFDA"]),
         ("Phosphor Green", ["#01060A", "#03211F", "#064B3E", "#0B7F62", "#17B98A"], ["#0A6B55", "#14C08A", "#4DF5AE", "#B4FFD0", "#F2FFF4"])]

#          name, the dark page as it is lit up, what glows from its rim to its brightest spot
GLOWS = {"green": GREEN,
         "purple": [("Ultraviolet Glow", ["#07030F", "#170A33", "#33156B", "#5A24B0", "#8240E0"], ["#5420B8", "#8A3FF5", "#B67BFF", "#DDBBFF", "#F8EEFF"]), ("Blacklight Purple", ["#08020E", "#22082F", "#4C1066", "#7D1BA0", "#A836CC"], ["#7415A0", "#B02BE0", "#DB66FF", "#F2B0FF", "#FFEBFF"])],
         "orange": [("Glowing Ember Orange", ["#0C0402", "#2E0D04", "#651F06", "#A83A08", "#E0600F"], ["#A8320A", "#F0600F", "#FF9430", "#FFCB70", "#FFF4D6"]), ("Lava Glow", ["#0D0203", "#330608", "#74100C", "#B82510", "#E8481A"], ["#B01C10", "#F5401A", "#FF7A2E", "#FFB85C", "#FFF0C8"])],
         "ice": [("Ice Blue Glow", ["#02060F", "#061A38", "#0B3A70", "#1263AD", "#2590DC"], ["#0F5AAE", "#2196F0", "#62C6FF", "#B0E8FF", "#F0FBFF"]), ("Electric Cyan Glow", ["#010A0D", "#042A35", "#07566B", "#0A88A3", "#1ABAD6"], ["#0A7A98", "#14B8DC", "#52E6FA", "#B2F8FF", "#F0FFFF"])],
         "pink": [("Neon Pink Glow", ["#0E020A", "#330824", "#6E114C", "#AE1C76", "#E0379C"], ["#A8146C", "#F02E98", "#FF6FBC", "#FFB3DA", "#FFEFF7"])]}


def halo(rows, cols, L):
    """The light round things that glow: 0..1 for every pixel. L: [(x, y, half size)]."""
    if anim.t() is not None and min(rows, cols) > 90:                         # a video: soft light needs no fine reckoning
        from PIL import Image
        k = 5
        a = _halo(math.ceil(rows / k), math.ceil(cols / k), [(x / k, y / k, r / k) for x, y, r in L])
        return np.asarray(Image.fromarray(a, "F").resize((cols, rows), Image.BICUBIC, (0, 0, cols / k, rows / k)))
    return _halo(rows, cols, L)


def _halo(rows, cols, L):
    y, x = np.mgrid[0:rows, 0:cols].astype(np.float32) + 0.5
    m, out = min(rows, cols), np.zeros((rows, cols), np.float32)
    for a, b, r in L:
        d = np.maximum(np.hypot(x - a, y - b) - r * 0.75, 0) / (0.035 * m + 0.75 * r)
        out += (0.62 * np.exp(-1.5 * d) + 0.10 * np.exp(-0.45 * d)) * min(1.0, r / (0.05 * m))
    return np.clip(1 - np.exp(-1.15 * out), 0, 1)


def path(of):
    p = params.get().blob_path
    return p if p in PATHS and p != "auto" else _pick("path", of)


def depth(S, w, h):
    """The view sways a little, as if the page were held in two hands: [(across, down, height 0..1)] for each blob. What is large lies nearer,
    moves more, and throws its shadow further."""
    p = params.get().blob_depth
    if p == "flat" or p != "wobble" and _pick("depth", [True, True, False]) is False:
        return [(0.0, 0.0, 0.5)] * len(S)
    t, m = anim.t() or 0.0, min(w, h)
    big, small = max(q[2] for q in S), min(q[2] for q in S)
    a, b = math.sin(TAU * anim.per_loop(4.4) * t), math.sin(TAU * anim.per_loop(4.4) * t + 1.7)
    out = []
    for x, y, r in S:
        z = 0.25 + 0.75 * (r - small) / max(1e-6, big - small)
        turn = 1 + 0.35 * ((x / w - 0.5) * a + (y / h - 0.5) * b)             # the side that comes nearer moves more
        out.append((0.075 * m * a * z * turn, 0.042 * m * b * z * turn, z))
    return out


@contextlib.contextmanager
def held():
    """The moment the pictures of the blobs are made for: smooth enough for their turning."""
    n = max(1, round(30 * anim.seconds()))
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


def step():
    """The moment of the shape itself: as clay it is put into a new one a few times a second, and holds still between."""
    n = max(1, round(A_SECOND[morph()] * anim.seconds()))
    return math.floor(anim.t() * n + 1e-6) / n


def squeeze(P, r):
    """The balls of a blob pushed about: long slow waves, and as clay a thumb's worth of unevenness at every step."""
    t = step()
    own = zlib.crc32(np.round(P, 5).tobytes())
    q = np.random.RandomState(own % 2 ** 31)
    p, k = q.uniform(0, TAU, (len(r), 4)), q.choice([2.6, 3.4, 4.4], (len(r), 4))
    turn = np.array([[anim.per_loop(x) for x in row] for row in k])
    w = np.sin(TAU * turn * t + p)
    size = float(np.abs(P).max() + r.max())
    P, r = P + 0.075 * size * w[:, :3], r * (1.04 + 0.13 * w[:, 3])
    if morph() == "clay":
        z = np.random.RandomState((own + int(round(t * 1e5)) * 7919) % 2 ** 31)
        P, r = P + z.uniform(-0.034, 0.034, P.shape) * size, r * (1 + z.uniform(-0.075, 0.075, len(r)))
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


# ---------------------------------------------------------------- one screen for the whole page
class Tones:
    """The page in tones. Things are laid on it wherever they stand just now, also between two pixels; the dots come at the very end, and
    are the same for everything: nothing carries a pattern of its own about."""

    def __init__(s, rows, cols, n):
        s.rows, s.cols = rows, cols
        s.D = np.zeros((n, rows, cols), np.float32)                           # tones
        s.R = np.zeros((rows, cols), np.int32)                                # whose they are (0 = the page itself)

    def at(s, A, x, y):
        """A (h x w, or n x h x w) as it falls on the pixels of the page with its corner at (x, y): (where, what)."""
        i, j = math.floor(x), math.floor(y)
        p, q = x - i, y - j
        A = np.pad(A.astype(np.float32), [(0, 0)] * (A.ndim - 2) + [(1, 1), (1, 1)])
        B = (A[..., 1:, 1:] * (1 - p) + A[..., 1:, :-1] * p) * (1 - q) + (A[..., :-1, 1:] * (1 - p) + A[..., :-1, :-1] * p) * q
        h, w = B.shape[-2:]
        u0, u1, w0, w1 = max(0, i), min(s.cols, i + w), max(0, j), min(s.rows, j + h)
        if u0 >= u1 or w0 >= w1:
            return None
        return (slice(w0, w1), slice(u0, u1)), B[..., w0 - j:w1 - j, u0 - i:u1 - i]


def cast(on, down, right):
    """What lies in the shadow of on. Beyond the page it all goes on as at its edge, so no shadow ends before the edge does."""
    h, w = on.shape
    a = np.pad(on, ((max(down, 0), max(-down, 0)), (max(right, 0), max(-right, 0))), mode="edge")
    return a[max(-down, 0):max(-down, 0) + h, max(-right, 0):max(-right, 0) + w]


def screen(rows, cols):
    """The ordered dither over the page."""
    from .retro3d import BAYER
    return np.tile(BAYER, (rows // 8 + 1, cols // 8 + 1))[:rows, :cols]


def show(doc, idx, cols, px):
    """Pixels as they are, for a video: idx numbers the colours."""
    from PIL import Image

    from .core import polygon
    rgb = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in cols], np.uint8)[idx]
    z = px * 1e-4 * (1 + (anim.t() or 0.0))
    doc.add("Pixels", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=cols[0]))
    W = doc.width

    def paint(w, h):
        q = px * w / W
        n = max(1, math.ceil(q - 1e-6))
        im = Image.fromarray(np.repeat(np.repeat(rgb, n, 0), n, 1))
        if abs(q - n) > 1e-6:
            im = im.resize((max(w, round(rgb.shape[1] * q)), max(h, round(rgb.shape[0] * q))), Image.BOX)
        return im.crop((0, 0, w, h))
    doc.paint = paint
    return doc
