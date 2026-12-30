"""Lava on patterns: the wax of vsg/wax.py on many more grounds than stripes, near by or far off, one colour or several, and every lump of it
known by itself, so that an effect can go on just one (vsg/blobfx.py). lava_lines (geoart73) draws this for all designs made since 1.275."""
import math
import zlib

import numpy as np

from . import anim, params, press, wax
from .core import Doc, luminance, mix
from .geoart import AND, SUB, _out, _put
from .geoart67 import _turn
from .geoart68 import _page
from .geoart69 import _areas, _blur
from .geoart70 import RIM
from .geoart73 import PAIRS, _deep, _finer, _slopes
from .overprint import _clip

TAU = math.tau
BACKS = {"auto": "Random", "lines": "Stripes", "waves": "Wavy lines", "zigzag": "Zigzag", "rings": "Rings", "squares": "Squares in squares", "spiral": "Spiral", "rays": "Sun rays", "check": "Checkerboard", "dots": "Dots",
         "grid": "Grid", "diamonds": "Diamonds", "scales": "Scales", "bricks": "Bricks", "contour": "Contour lines", "bands": "Color bands", "plain": "Plain color"}
ONS = {"auto": "Random", "same": "The same pattern, bent", "lines": "Stripes", "rings": "Lines round the edge", "dots": "Dots", "plain": "Plain with a shine"}
ZOOMS = {"auto": "Random", "0.55": "Very close (a few giant blobs)", "0.8": "Close", "1.15": "Normal", "1.7": "Far (many)", "2.5": "Very far (a crowd of small ones)", "mix": "Moves in and out (video)"}
COLORS = {"auto": "Random", "one": "All one color", "many": "Several colors"}
#       name, page, pattern, wax, pattern on the wax, more colours of wax
MORE = [("Tangerine Dream", "#FFE9C9", "#FF9A3C", "#E8302A", "#FFD9A0", "#7A1FA0", "#FF5FA2"), ("Deep Sea", "#041B2D", "#0B4F6C", "#20BF9F", "#E8FFF4", "#FF7A5C", "#F4C95D"), ("Grape Soda", "#1B0B3B", "#4B1FA8", "#FF4FD8", "#FFE3FA", "#5CE1FF", "#FFC145"),
        ("Pistachio", "#F1F7DC", "#A9C77A", "#2F6B3C", "#E9F5C8", "#E4572E", "#F2B632"), ("Cherry Cola", "#24060C", "#6E1423", "#FF4D5E", "#FFE1D6", "#FFB03A", "#C04BFF"), ("Ice Pop", "#EAF6FF", "#7CC8FF", "#2A5BFF", "#FFFFFF", "#FF4F8B", "#FFC93C"),
        ("Newsprint", "#F3EFE4", "#1B1A1E", "#E5342B", "#F3EFE4", "#1F4FD8", "#F2B705"), ("Acid House", "#F7FF3C", "#131313", "#FF2E93", "#F7FF3C", "#22C1FF", "#131313"), ("Clay", "#F2E3D0", "#C98B62", "#8C3B1F", "#FFE9CF", "#2F5D62", "#E0A030"),
        ("Midnight Neon", "#06060F", "#1D2A6B", "#39FF9C", "#06060F", "#FF3DF2", "#28C8FF"), ("Peach Fuzz", "#FFDCC8", "#FF8F70", "#C2255C", "#FFE9DC", "#5F3DC4", "#F59F00"), ("Forest", "#0B1F16", "#1F5A3C", "#F2C14E", "#3A2408", "#E4572E", "#9BE37A"),
        ("Bubble Bath", "#FFF1FA", "#FFB3DC", "#7A5CFF", "#FFF1FA", "#FF5CA8", "#3CCBDA"), ("Rust", "#1A0F0A", "#5A2A14", "#F0642A", "#FFE2B8", "#2FA8A0", "#F5C04A"), ("Royal", "#10124A", "#2F36C8", "#FFC83A", "#4A1A00", "#FF5470", "#6EE7FF"), ("Black Ice", "#0B0D12", "#39414F", "#E9EEF5", "#0B0D12", "#7FD4FF", "#B39BFF")]
GLOW = {"auto": "Random", "none": "No", "any": "Any color", "green": "Green", "purple": "Purple", "orange": "Orange", "ice": "Ice blue", "pink": "Pink"}
_KEPT = {}


def glowing(rng):
    """Does this lava glow in the dark? -> (its name, the dark page as it is lit up, the wax from its rim to the brightest spot), or None. rng is only looked at."""
    import random

    from . import clay, picks
    p = params.get()
    look, r = p.lava_glow, random.Random(repr(rng.getstate()[1][:4]) + "lavaglow")
    if look == "auto" and (p.word_set < 9 or r.random() > 0.17 or p.background not in ("palette", "dark") or picks.get("back") or picks.one("page")):
        look = "none"
    col = r.choice(["green", "green", *clay.GLOWS]) if look in ("auto", "any") else look
    params.note(lava_glow=col if col in clay.GLOWS else "none")
    return r.choice(clay.GLOWS[col]) if col in clay.GLOWS else None


def shine_out(R, glow, F=None):
    """The light round glowing wax: broad steps, from the dark page up to the brightest at its edge. -> [(colour, where)], the largest first."""
    _nm, D, _G = glow
    F, out, n = R.F if F is None else F, [], 13
    for i in range(1, n):
        u = i / n
        v = 3.7 * u ** 1.35
        k = min(3, int(v))
        out.append((mix(D[k], D[k + 1], v - k), R.area(F + 0.19 * (1 - u) ** 1.5)))
    return out


def core(R, glow, F=None):
    """The light inside it: [(colour, where)] on top of the wax."""
    G, F = glow[2], R.F if F is None else F
    return [(mix(G[k], G[k + 1], t), R.area(F - lv, 1, R.wax)) for lv, k, t in ((0.004, 0, 0.5), (0.009, 1, 0.0), (0.015, 1, 0.5), (0.022, 2, 0.0), (0.031, 2, 0.5), (0.042, 3, 0.0))]


def _ask(name, of, rng, pool):
    """What was picked, or one by chance (the chance is always used up: what is picked for one thing leaves the rest as it was)."""
    got, p = rng.choice(pool), getattr(params.get(), name)
    got = p if p in of and p != "auto" else got
    params.note(**{name: got})
    return got


class Wax:
    """The lumps of wax at this moment, seen from so far off (zoom: 1 = as ever, 2 = half as large and more of them)."""

    def __init__(s, rng, W, H, zoom, pools):
        s.W, s.H, s.m = W, H, min(W, H)
        fine = (190000 if anim.t() is None else 62000) * min(2.0, max(1.0, zoom / 1.15))
        s.step = max(s.m / (270 if zoom < 1.5 else 360), math.sqrt(W * H / fine))
        cols, rows = math.ceil(W / s.step) + 2 + 2 * RIM, math.ceil(H / s.step) + 2 + 2 * RIM
        Y, X = np.mgrid[0:rows, 0:cols].astype(float) - RIM
        s.X, s.Y = (X * s.step - W / 2) / s.m, (Y * s.step - H / 2) / s.m
        s.o, s.z, s.page = -RIM * s.step, zoom, _page(W, H)
        s._lumps(rng, pools)

    def _lumps(s, rng, pools):
        w, h, seed = s.W / s.m * s.z, s.H / s.m * s.z, rng.getrandbits(31)
        a = 0.055 * 1.15 * rng.uniform(0.92, 1.12)
        bw, bh = w, h + 0.10 - (0.10 if pools else 0.0)
        n = 0.162 * bw * bh / (a * a) * (1.0 if pools else 1.12)
        most = 420
        if n > most:
            a, n = a * math.sqrt(n / most), most
        n, pace = max(9, round(n)), round(max(0.8, min(1.7, s.z ** 0.55)), 3)
        t = anim.t()
        secs = None if t is None else round(anim._SECS.get(), 2)
        key = (seed, round(bw, 3), round(bh, 3), round(a, 4), n, secs, pace, 64)
        S, _k = wax._film(*key)
        if t is None:
            P = S[0]
        else:
            f = t * (len(S) - 3)
            i = min(len(S) - 4, int(f))
            f -= i
            A, B, C, D = S[i:i + 4]
            P = B + 0.5 * f * (C - A + f * (2 * A - 5 * B + 4 * C - D + f * (3 * (B - C) + D - A)))
        who = _trips(key, S)
        names = who(0.5 if t is None else t)[0]
        # ---- how deep one is in every lump
        j, X, Y = 0.020, s.X * s.z + w / 2, s.Y * s.z + h / 2 - (0.045 if pools else 0.0) + (0.03 if pools else 0.0)
        x0, y0, d = X[0, 0], Y[0, 0], X[0, 1] - X[0, 0]
        s.own = {}
        E = {}
        for (x, y), name in zip(P.tolist(), names):
            far = a + 0.24
            c0, c1, r0, r1 = max(0, int((x - far - x0) / d)), min(X.shape[1], int((x + far - x0) / d) + 2), max(0, int((y - far - y0) / d)), min(X.shape[0], int((y + far - y0) / d) + 2)
            if c0 >= c1 or r0 >= r1:
                continue
            q = (slice(r0, r1), slice(c0, c1))
            e = np.hypot(X[q] - x, Y[q] - y)
            if name not in E:
                E[name] = np.zeros(X.shape, np.float32)
            E[name][q] += np.exp(-np.where(e < a, (e * e - a * a) / (2 * a), e - a) / j)
        if pools:
            now = t or 0.0
            wob = lambda k, p: 0.016 * np.sin(X * 6.1 + p + TAU * now) + 0.012 * np.sin(X * 10.3 - p + TAU * now * k)
            y = s.Y * s.z
            E[0] = np.exp(-np.clip((h / 2 - 0.055 - y + wob(1, pools[0])) / j, -40, 40)) + np.exp(-np.clip((y + h / 2 - 0.045 + wob(-1, pools[1])) / j, -40, 40))
        s.E = E
        s.F = _blur(j * np.log(np.sum(list(E.values()), 0) + 1e-9) if E else np.full(X.shape, -1.0), 3 if s.z < 1.5 else 2)
        s.wax = s.area(s.F)
        s.lumps = who.all

    def area(s, F, z=1, clip=None):
        A = _clip([r for r in _areas(F, 0.0, s.step / z, s.o, s.o) if len(r) > 5], s.page, AND)
        return _clip(A, clip, AND) if clip else A

    def of(s, names):
        """Where the lumps of these names are."""
        mine = [E for k, E in s.E.items() if k in names]
        rest = [E for k, E in s.E.items() if k not in names]
        if not mine or not s.wax:
            return []
        if not rest:
            return s.wax
        return s.area(_blur(np.log(np.maximum.reduce(mine) + 1e-9) - np.log(np.maximum.reduce(rest) + 1e-9), 1), 1, s.wax)


def _trips(key, S):
    """Every lump goes up, out of sight, and comes down elsewhere. One such way over the page is one blob: it has a name of its own, and at the
    end of a video the names are where they were at the beginning. -> who(t): (the name of each drop, {name: size}, those now on the page)."""
    if _KEPT.get("key") == key:
        return _KEPT["who"]
    seed, bw, bh, a, n, secs, pace, _k = key
    R = np.random.default_rng(seed)
    K = wax._rounds(R, bw, bh, a, n, 10.0 if secs is None else secs, pace)
    off = [R.uniform(0, 1) for _ in K]
    size = [k for k, m, _s, _w in K for _ in range(m)]
    G = np.repeat(np.arange(len(size)), size)
    U = np.arange(0, 1, 1 / 4000)
    turns = []                                                                # where in its round a lump is out of sight: below, above
    for _k, _m, _s, way in K:
        warp = way.__defaults__[2]
        v = U + sum(b / TAU * np.sin(TAU * q * U + p) for b, q, p in warp)
        turns.append(sorted(float(U[np.argmin(np.abs((v - z + 0.5) % 1.0 - 0.5))]) for z in (0.0, 0.5)))

    def goals(t):
        return np.concatenate([np.stack(w((np.arange(m) + s * t) / m + o), 1) for (k, m, s, w), o in zip(K, off)])
    late = 0
    if secs is not None:                                                      # the film may begin a loop later
        mid = np.stack([np.bincount(G, S[1][:, q]) / np.array(size) for q in (0, 1)], 1)
        late = int(np.argmin([np.median(np.abs(goals(q) - mid)) for q in (0.0, 1.0)]))

    def who(t):
        names, sizes, T = [], {}, t + late
        for c, ((k, m, s, _w), o, (t0, t1)) in enumerate(zip(K, off, turns)):
            for i in range(m):
                u = (i + s * T) / m + o
                f = u % 1.0
                half = 0 if t0 <= f < t1 else 1
                begun = round(u - f) - (1 if f < t0 else 0)                   # in which of its rounds; what follows on it takes over its name with its place
                name = zlib.crc32(f"{seed}|{c}|{half}|{(m * begun - i) % s}".encode()) | 1
                names += [name] * k
                sizes[name] = max(sizes.get(name, 0), k)
        y = goals(T)[:, 1]
        firsts = np.cumsum([0] + size[:-1])
        return names, sizes, {names[q] for q, v in zip(firsts, y) if 0.05 * bh < v < 0.95 * bh}
    every = {}
    for t in np.arange(0, 1, 1 / 60):                                         # all that ever pass, and those there half way through
        every.update(who(t)[1])
    who.all = [(k, every[k], k in who(0.5)[2]) for k in sorted(every)]
    _KEPT.update(key=key, who=who)
    return who


# ---------------------------------------------------------------- the patterns: above 0 is ink. x, y in heights of the page, n: how many
def _pattern(kind, rng, w, h):
    """-> f(x, y, n, flow), the way the pattern is lifted by the wax."""
    v, ch = rng.uniform, rng.choice
    an = ch([0.0, 0.0, math.pi / 2, v(0.5, 0.9), -v(0.5, 0.9)])
    cx, cy, k, th = v(-0.3, 0.3) * w, v(-0.3, 0.3) * h, ch([-1, 1]), v(0.10, 0.5)
    arms, tall, rayn, p = ch([2, 3, 4]), v(0.6, 1.1), 2 * ch([9, 12, 16]), [v(0, TAU) for _ in range(6)]
    cos, sin = np.cos, np.sin
    turn = lambda x, y, q: (x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q))
    tri = lambda q: 2 * np.abs(2 * (q - np.floor(q + 0.5))) - 1
    if kind == "lines":
        return lambda x, y, n, f: cos(TAU * (turn(x, y, an)[1] * n - f)) - th
    if kind == "waves":
        def g(x, y, n, f):
            x, y = turn(x, y, an)
            return cos(TAU * (y * n * 0.8 + 0.9 * tall * sin(TAU * x * 1.7 + p[0]) + 0.35 * sin(TAU * x * 3.4 + p[1]) - f)) - th * 0.7
        return g
    if kind == "zigzag":
        def g(x, y, n, f):
            x, y = turn(x, y, an)
            return cos(TAU * (y * n * 0.7 + tall * 0.8 * tri(x * n * 0.16) - f)) - th * 0.7
        return g
    if kind == "rings":
        return lambda x, y, n, f: cos(TAU * (np.hypot(x - cx, y - cy) * n * 0.9 - f)) - th
    if kind == "squares":
        def g(x, y, n, f):
            x, y = turn(x - cx, y - cy, an)
            return cos(TAU * (np.maximum(np.abs(x), np.abs(y)) * n * 0.8 - f)) - th * 0.6
        return g
    if kind == "spiral":
        return lambda x, y, n, f: cos(TAU * (np.hypot(x - cx, y - cy) * n * 0.6 + k * arms * np.arctan2(y - cy, x - cx) / TAU - f)) - th * 0.6
    if kind == "rays":
        return lambda x, y, n, f: (cos(np.arctan2(y - cy, x - cx) * rayn + k * TAU * f)) * np.minimum(1, np.hypot(x - cx, y - cy) * 12) - 0.02
    if kind == "check":
        def g(x, y, n, f):
            x, y = turn(x, y, an)
            return sin(math.pi * (x * n * 0.45 - f * 2)) * sin(math.pi * y * n * 0.45)
        return g
    if kind == "dots":
        def g(x, y, n, f):
            x, y = turn(x, y, math.pi / 4)
            return cos(TAU * (x * n * 0.62 - f)) + cos(TAU * y * n * 0.62) - 0.55 - th
        return g
    if kind == "grid":
        def g(x, y, n, f):
            x, y = turn(x, y, an)
            return np.maximum(cos(TAU * (x * n * 0.42 - f)), cos(TAU * y * n * 0.42)) - 0.90
        return g
    if kind == "diamonds":
        def g(x, y, n, f):
            q, e = tri(x * n * 0.22), tri(y * n * 0.15 - f)
            return cos(TAU * (np.abs(q) + np.abs(e)) * 1.5)
        return g
    if kind == "scales":
        def g(x, y, n, f):
            s = n * 0.32
            u, w_ = x * s, y * s * 1.6 + 2 * f
            r = np.floor(w_)
            best = np.full(np.shape(x), -1.0)
            for q in (1, 0):                                                  # the row in front lies over the one behind
                j = r - q
                e = np.hypot((u + 0.5 * (j % 2)) % 1.0 - 0.5, (w_ - j) * 0.5)
                best = np.where(e < 0.56, cos(TAU * e * 3.6 / 1.12) , best)
            return best
        return g
    if kind == "bricks":
        def g(x, y, n, f):
            s = n * 0.34
            r = y * s + 2 * f
            j = np.floor(r)
            a, b = (x * s * 0.5 + 0.5 * (j % 2)) % 1.0, r - j
            return np.minimum(np.minimum(a, 1 - a) * 2, np.minimum(b, 1 - b)) - 0.075
        return g
    if kind == "contour":
        return lambda x, y, n, f: cos(TAU * (n * 0.30 * (sin(2.1 * x + p[0]) * cos(2.7 * y + p[1]) + 0.55 * sin(3.9 * x + 2.3 * y + p[2]) + 0.4 * cos(4.6 * y - 1.9 * x + p[3])) - f)) - 0.35
    return None


NAMES = {"lines": "Op Art Stripes", "waves": "Wavy Lines", "zigzag": "Zigzag Lines", "rings": "Hypnotic Rings", "squares": "Concentric Squares", "spiral": "A Hypnotic Spiral", "rays": "A Retro Sunburst", "check": "A Checkerboard", "dots": "Polka Dots",
         "grid": "A Retro Grid", "diamonds": "Op Art Diamonds", "scales": "Retro Scales", "bricks": "A Brick Pattern", "contour": "Contour Lines", "bands": "Retro Color Bands", "plain": "A Plain Background"}


def draw(rng, W, H):
    v, ch = rng.uniform, rng.choice
    want = params.get().background
    fits = lambda q: luminance(q[1]) < 0.06 if want == "dark" else luminance(q[1]) > 0.7 if want in ("white", "light") else True
    L = [tuple(q) for q in PAIRS] + MORE + MORE
    nm, a, b, c, d, *more = ch([q for q in L if fits(q)] or L)
    more = more or list(ch([q for q in MORE if (luminance(q[1]) < 0.2) == (luminance(a) < 0.2)])[5:7])
    a = "#FFFFFF" if want == "white" else a
    from . import picks
    if picks.get("back") or picks.one("page"):
        nm, a, (b, c, d, *more) = picks.dress((nm, a, [b, c, d, *more]))
    glow = glowing(rng)
    if glow:
        nm, a, b, c, d, more = glow[0], glow[1][0], glow[1][2], glow[2][1], glow[2][4], [glow[2][0], glow[2][2]]
    back = _ask("lava_back", BACKS, rng, ["lines", "lines", "waves", "waves", "zigzag", "rings", "rings", "squares", "spiral", "spiral", "rays", "rays", "check", "check", "dots", "dots", "grid", "diamonds", "scales", "bricks", "contour", "contour", "bands", "plain"])
    on = _ask("lava_on", ONS, rng, ["same", "same", "same", "same", "lines", "rings", "dots", "plain", "plain"])
    far = _ask("lava_zoom", ZOOMS, rng, ["0.55", "0.8", "1.15", "1.15", "1.7", "1.7", "2.5", "2.5"])
    many = _ask("lava_colors", COLORS, rng, ["one", "one", "many"]) == "many"
    zoom = 2.0 if far == "mix" else float(far)
    pools = rng.random() < (0.75 if zoom < 1.5 else 0.35)
    pools = (v(0, TAU), v(0, TAU)) if pools and far != "mix" else (v(0, TAU), v(0, TAU)) and None
    look = 1.0
    if far == "mix" and anim.t() is not None:                                 # the view glides in and out again
        look = math.exp(0.40 * (math.sin(TAU * anim.t()) - 1))               # never further out than the wax reaches
    R = Wax(rng, W, H, zoom, pools)
    m, w, h = R.m, W / R.m, H / R.m
    if look != 1.0:
        from PIL import Image
        r, q = R.F.shape
        k = lambda M: np.asarray(Image.fromarray(M.astype(np.float32), "F").transform((q, r), Image.AFFINE, (look, 0, q / 2 * (1 - look), 0, look, r / 2 * (1 - look)), Image.BICUBIC))
        R.F, R.E = k(R.F), {n: np.maximum(k(E), 0) for n, E in R.E.items()}
        R.wax = R.area(R.F)
    n = ch([22, 26, 32, 40])
    lift = ch([0.045, 0.060, 0.075]) / max(1.0, zoom) ** 0.55
    flow = _turn(5)
    P0 = _pattern(back, rng, w, h)
    U = _blur(_slopes(np.maximum(_blur(_deep(R.F), 4 if zoom < 1.5 else 2), 0.0), 0.62 * R.step / m / lift), 9 if zoom < 1.5 else 5)
    z = 3 if anim.t() is not None and zoom < 1.5 else 2
    doc = Doc(W, H, a)
    for q in (*(["Glow"] if glow else []), "Pattern", "Lava", "Pattern on the lava", "Shine"):
        doc.layer(q)
    if glow:
        for col, G in shine_out(R, glow):
            _put(doc, "Glow", G, col)
    x, y, Uf = _finer(R.X, z), _finer(R.Y, z), _finer(U, z)
    if back == "bands":                                                       # broad waves of colour, one behind another
        C = [b, mix(b, a, 0.45), mix(b, d, 0.35), mix(a, more[0], 0.35), mix(b, more[1], 0.4)]
        amp, wl, p = v(0.03, 0.09), v(0.9, 1.7), v(0, TAU)
        N = ch([5, 6, 7])
        yy = R.Y + amp * np.sin(TAU * R.X / wl + p + TAU * anim.per_loop(8) * (anim.t() or 0.0)) + 0.4 * amp * np.sin(TAU * 2.3 * R.X / wl - p)
        for i in range(1, N):
            _put(doc, "Pattern", R.area(yy - (-h / 2 + h * i / N)), C[i % len(C)])
    elif P0:
        ink0 = _clip(R.area(P0(x, y, n, flow), z), R.wax, SUB)
        _put(doc, "Pattern", ink0, b)
        if glow:                                                              # the pattern is lit up near the wax
            for lv, k, t in ((0.12, 2, 0.6), (0.07, 3, 0.4), (0.03, 4, 0.0)):
                col = mix(glow[1][k], glow[1][min(4, k + 1)], t)
                _put(doc, "Pattern", R.area(R.F + lv, 1, ink0), mix(col, glow[2][2], 0.22))
    if many:
        names = [k for k, _r, _s in R.lumps]
        put = {}
        for k in names:
            put.setdefault((zlib.crc32(f"c{k}".encode()) >> 3) % 3, []).append(k)
        _put(doc, "Lava", R.wax, c)
        for q, col in ((1, more[0]), (2, more[1])):
            if put.get(q):
                _put(doc, "Lava", R.of(set(put[q])), col)
    else:
        _put(doc, "Lava", R.wax, c)
    if glow:
        for col, G in core(R, glow):
            _put(doc, "Lava", G, col)
    if on == "rings":
        T = np.cos(TAU * (_finer(np.clip(R.F, 0, None), z) * 75 - flow)) - 0.15
    elif on == "plain" or on == "same" and not P0:
        T = None
    else:
        P1 = P0 if on == "same" else _pattern(on, rng, w, h)
        k = lift * (1.0 if on != "same" or back in ("lines", "waves", "zigzag", "contour") else 0.75)
        if on == "same" and back in ("rings", "squares", "spiral", "rays", "check", "dots", "diamonds", "scales", "bricks", "grid"):      # like glass: larger towards the middle of a lump
            gy, gx = np.gradient(_blur(U, 3), R.step / m)
            e = 0.0017 / max(1.0, zoom) ** 1.6
            T = P1(x + e * _finer(gx, z), y + e * _finer(gy, z) + 0.6 * k * Uf, n, flow)
        else:
            T = P1(x, y + k * Uf, n, flow) + 0.2 * Uf
    ink = d if not glow else mix(glow[2][0], glow[1][1], 0.35)               # (dark lines on wax that is bright itself)
    if T is not None:
        _put(doc, "Pattern on the lava", R.area(T, z, R.wax), ink)
    if glow and T is None:
        ey, ex = np.gradient(_blur(R.F, 7 if zoom < 1.5 else 4))
        e = (ex + ey) / (np.sqrt(ex * ex + ey * ey) + 1e-9) / 1.41421
        _put(doc, "Shine", R.area(np.minimum((e - 0.75) * 0.05, np.minimum(R.F - 0.024, 0.034 - R.F)), 1, R.wax), "#FFFFFF")
    elif on == "plain" or T is None:                                            # light along the upper left of every lump, and a darker lower edge
        ey, ex = np.gradient(_blur(R.F, 7 if zoom < 1.5 else 4))
        e = (ex + ey) / (np.sqrt(ex * ex + ey * ey) + 1e-9) / 1.41421
        q = 1.0
        S = np.minimum((e - 0.62) * 0.05, np.minimum(R.F - 0.020 * q, 0.036 * q - R.F))
        D = np.minimum((-e - 0.10) * 0.05, 0.026 * q - R.F)
        _put(doc, "Shine", R.area(D, 1, R.wax), mix(c, "#000000", 0.28)) if not many else None
        _put(doc, "Shine", R.area(S, 1, R.wax), mix(c, "#FFFFFF", 0.78) if not many else "#FFFFFF")
    if press.wanted():
        doc.parts = {"blobs": R.lumps, "areas": R.of, "there": lambda t: _KEPT["who"](t)[2], "wax": R.wax, "seed": _KEPT["key"][0]}
    size = {"0.55": "Giant ", "0.8": "Big ", "1.7": "Many Small ", "2.5": "Crowd Of Little "}.get(far, "")
    title = f"{size}Lava Lamp Blobs Over {NAMES[back]}, {nm} Colors, {'Glow In The Dark' if glow else 'Multicolor' if many else 'Bold Flat'} Liquid Wax, Hypnotic Groovy Op Art Background, Retro Poster"
    inf = _out("lava_lines", f"{nm} Lava On {NAMES[back].replace('A ', '', 1)}", title, [f"{nm} Lava Pattern", "Op Art Lava Lamp", f"Blobs Over {NAMES[back]}"], f"Lumps of rising wax over {NAMES[back].lower()}.",
               ["lava lamp", "blobs", "op art", "liquid", "groovy", "retro", "hypnotic", "poster", "pattern", "abstract", "flat"] + {"lines": ["stripes", "lines"], "rays": ["sunburst", "rays"], "check": ["checkerboard"], "dots": ["polka dots"], "plain": ["minimal"], "bands": ["color bands", "waves"]}.get(back, [back]) + (["glow in the dark", "neon", "glowing"] if glow else ["colorful"] if many else []) + [nm.lower()], [c, d, b], a)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- lumps of wax over a finished design: the metal logos
TOPS = {"none": "None", "auto": "Random", "wax": "Shiny wax", "glow": "Glowing wax", "stripes": "Striped wax", "spots": "Dotted wax", "one": "Shiny wax, one blob at 5% quality", "mosh": "Shiny wax, datamoshed (melts in videos)", "mix": "See-through, each with an effect of its own", "jpeg": "See-through, 5% quality",
        "pixel": "See-through, dithered", "mosaic": "See-through, big pixels", "cmyk": "See-through, CMYK dots", "lines": "See-through, engraved lines"}
TOP_ZOOMS = {k: v for k, v in ZOOMS.items() if k != "mix"}
NOT_TOPPED = ("flags", "icons", "patterns")


def can_top(module, style=None):
    """Can wax go on top of the designs of this module? On logos, posters and whole pages: not on tiles, flags, or sheets of single things."""
    from . import batch
    name = str(module).rsplit(".", 1)[-1]
    kind, mod = next(((k, m) for k, m in batch.CATEGORIES.values() if m.__name__.endswith("." + name)), ("", None))
    if mod is None or name in NOT_TOPPED or kind != "background" and name not in ("metal", "posters"):
        return False
    return not style or "seamless" not in mod.STYLES.get(style, "").lower() and "flag" not in style and style not in press.SINGLE


def asked(p, module, style=None):
    """What to lay on top of a design with these settings ("wax~1.7~many"), or None."""
    get = (lambda k, z: p.get(k, z)) if isinstance(p, dict) else (lambda k, z: getattr(p, k, z))
    top = get("lava_top", "none") if p is not None else "none"
    if top in (None, "none") or top not in TOPS or not can_top(module, style):
        return None
    return f"{top}~{get('lava_zoom', 'auto')}~{get('lava_colors', 'auto')}"


def split(p, module, style=None):
    """(the settings without it, what is to be laid on top): a video puts it on the finished frames, so it also goes on logos that turn."""
    spec = asked(p, module, style)
    if not spec:
        return p, None
    return press._with(p, {"lava_top": "none"}), "lava:" + spec


def _top(spec, seed, W, H):
    """-> ([(colour, where)] to lay down, {effect: where the design shows through with it}, all of the wax)."""
    import random
    top, far, many = spec.split("~")
    g = random.Random(f"top{seed}")
    look, zoom, cols = g.choice(["wax", "wax", "stripes", "spots", "one", "mix", "mix", "jpeg", "cmyk"]), g.choice(["1.15", "1.7", "1.7", "2.5"]), g.choice(["one", "many"])
    top, zoom, many = look if top == "auto" else top, float(far if far in TOP_ZOOMS and far != "auto" else zoom), (cols if many == "auto" else many) == "many"
    if top == "glow":
        from . import clay
        lit = g.choice(clay.GLOWS[g.choice(["green", "green", *clay.GLOWS])])
    _nm, _a, _b, c, d, e, f = g.choice([q for q in MORE if max(_rgb(q[3])) - min(_rgb(q[3])) > 90])
    e, f = (q if max(_rgb(q)) > 110 and max(_rgb(q)) - min(_rgb(q)) > 70 else mix(c, "#FFFFFF", k) for q, k in ((e, 0.45), (f, 0.7)))      # no black or gray wax
    pools = (g.uniform(0, TAU), g.uniform(0, TAU)) if g.random() < 0.6 else None
    R = Wax(g, W, H, zoom, pools)
    if not R.wax:
        return [], {}, []
    out, seen = [], {}
    see = top in press.CELLS and top != "mosh" or top in press.DOTS or top == "mix"
    names = [k for k, _r, _s in R.lumps]
    if top == "mix":
        kinds = ["jpeg", "pixel", "mosaic", "cmyk", "lines", "bit"]
        g.shuffle(kinds)
        sets = {}
        for i, k in enumerate(sorted(names, key=lambda k: zlib.crc32(f"m{k}".encode()))):
            sets.setdefault(kinds[i % len(kinds)], set()).add(k)
        sets[kinds[0]].add(0)
        seen = {k: G for k, own in sets.items() for G in [R.of(own)] if G}
    elif see:
        seen = {top: R.wax}
    else:
        solid = R.wax
        if top == "one" and names:                                            # that one is spoilt last of all, wax and shine
            mine = R.of({max(R.lumps, key=lambda q: (q[2], q[1]))[0]})
            seen = {"jpeg": mine} if mine else {}
        if top == "mosh":
            seen = {"mosh": solid}
        if top == "glow":
            c, many = lit[2][0], False
        out.append((c, solid))
        if top == "glow":
            out += core(R, lit)
        if many:
            for q, col in ((1, e), (2, f)):
                G = R.of({k for k in names if (zlib.crc32(f"c{k}".encode()) >> 3) % 3 == q})
                if G:
                    out.append((col, _clip(G, solid, AND)))
        if top in ("stripes", "spots"):
            U = _finer(_blur(_slopes(np.maximum(_blur(_deep(R.F), 3), 0.0), 0.62 * R.step / R.m / 0.04), 6), 2)
            P1 = _pattern({"stripes": "lines", "spots": "dots"}[top], g, W / R.m, H / R.m)
            out.append((d, R.area(P1(_finer(R.X, 2), _finer(R.Y, 2) + 0.04 * U, 28, _turn(5)), 2, solid)))
    ey, ex = np.gradient(_blur(R.F, 7 if zoom < 1.5 else 4))
    q = (ex + ey) / (np.sqrt(ex * ex + ey * ey) + 1e-9) / 1.41421
    line = 0.0035 * R.z
    if top in ("wax", "one", "glow"):
        out.append(("#FFFFFF", R.area(np.minimum((q - 0.62) * 0.05, np.minimum(R.F - 0.020, 0.036 - R.F)), 1, R.wax)))
    if see:                                                                   # like glass: a light rim and a glint, or they are lost on a dark page
        out.append(("#E9F2FF", R.area(np.minimum(R.F - 0.2 * line, 1.9 * line - R.F), 1, R.wax)))
        out.append(("#FFFFFF", R.area(np.minimum((q - 0.80) * 0.05, np.minimum(R.F - 0.022, 0.030 - R.F)), 1, R.wax)))
    line = 0.0035 * R.z                                                       # a dark rim, so that they stand out from any logo
    out.append(("#0B0910" if top != "glow" else lit[1][1], R.area(np.minimum(R.F + 0.4 * line, 1.1 * line - R.F))))
    return out, seen, R.wax


def _rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def _frame(a, spec, seed):
    """A picture (h x w x 3) with the wax on it."""
    from PIL import Image

    from .core import Shape
    from .export import render
    from .overprint import _to_path
    h, w = a.shape[:2]
    H = 3150 if w >= h else round(3150 * h / w)
    W = round(H * w / h)
    out, seen, _all = _top(spec, seed, W, H)
    size = lambda im: np.asarray(im.resize((w, h), Image.BILINEAR) if im.size != (w, h) else im)
    cover = lambda G: size(Image.fromarray((press._cover(W, H, G, max(w, h)) * 255).astype(np.uint8))).astype(np.float32) / 255
    a = np.ascontiguousarray(a)
    last = spec.startswith(("one~", "mosh~"))

    def through(a):
        return press.paint(a, {"page": "none", "logo": "none", "balls": ["none"] * 64, "grain": 1}, None, [], {k: cover(G) for k, G in seen.items()}) if seen else a
    a = a if last else through(a)
    if out:
        from .overprint import _union
        d = Doc(W, H, out[0][0])
        for c, G in out:
            if G:
                d.add("Lava", Shape(_to_path(G), fill=c, evenodd=True))
        M = cover(_union([r for _c, G in out for r in G]))[..., None]
        img = size(render(d, max(w, h)).convert("RGB")).astype(np.float32)
        a = np.clip(a * (1 - M) + img * M + 0.5, 0, 255).astype(np.uint8)
    return through(a) if last else a


def over_frame(a, spec, seed, t, secs):
    """The same on a frame of a video, at its loop time."""
    toks = [(v, v.set(q)) for v, q in ((anim._T, t), (anim._SECS, secs))]
    try:
        if spec.startswith("mosh~"):
            from . import mosh
            return mosh.layer(a, _frame(a, "wax" + spec[4:], seed), seed, t, secs)
        return _frame(a, spec, seed)
    finally:
        for v, q in toks:
            v.reset(q)


def dress(doc, info, spec, seed):
    """Lay it on a finished still design, in shapes."""
    from PIL import Image

    from .core import Shape
    from .overprint import _to_path
    if info is not None:
        tags = list(info.get("tags", []))
        info["tags"] = tags[:4] + [q for q in ("liquid", "lava lamp", "blobs") if q not in tags] + tags[4:]
    look = getattr(doc, "paint", None)
    if look is not None:                                                      # a quick look at a design that is painted
        doc.paint = lambda w, h: Image.fromarray(_frame(np.asarray(look(w, h).convert("RGB")), spec, seed))
        return doc
    out, seen, _all = _top(spec, seed, doc.width, doc.height)
    last = spec.startswith(("one~", "mosh~"))
    through = lambda: seen and press.vector(doc, {"page": "none", "logo": "none", "balls": ["none"] * 64, "grain": 1}, None, [], ("Page effect", "Blobs", "Blobs"), seen)
    if not last:
        through()
    for c, G in out:
        if G:
            doc.add("Lava on top", Shape(_to_path(G), fill=c, evenodd=True))
    if last:
        through()
    return doc
