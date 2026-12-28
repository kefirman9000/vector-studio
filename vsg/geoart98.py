"""Glass marbles before the psychedelic letterings of vsg/geoart92.py (own designs): what lies behind a marble is seen in it upside down,
bent and small, and it runs there as it does outside.
  grind_marbles - over thorny lettering, rings, whirls and rays whose colours run
  haze_marbles  - over the soft rainbow without a line
The still picture bends the outlines themselves; for a video the page is kept as a map of the round of colours, read anew through the glass."""
import contextvars
import math

import numpy as np
import pyclipper as pc
from PIL import Image

from . import anim, params
from .core import Doc, Shape, mix, polygon, subpaths
from .geoart import AND, SUB
from .geoart69 import _areas
from .geoart76 import _gone
from .geoart92 import grind_haze, phantom_grind
from .overprint import SC, _polys, _to_path, _union
from .overprint import _clip as _cut

TAU = math.tau
N = 480                                                                       # colours in the round
_KEPT = {}
DARK = "#07040F"


def _still(make, rng, W, H):
    """The design under the marbles as it stands before any time has passed."""
    def go():
        anim._T.set(None)
        anim.QUICK.set(make is grind_haze)
        return make(rng, W, H)
    return contextvars.copy_context().run(go)


class Glass:
    """The marbles: where they are, and what of the page is seen in them."""

    def __init__(o, rng, W, H):
        o.W, o.H, o.m = W, H, min(W, H)
        w, h, v, ch, S = W / o.m, H / o.m, rng.uniform, rng.choice, lambda q: math.sin(TAU * q)
        if rng.random() < 0.45:                                               # they go round the page in a row, as a frame of the word
            o.how = "Circling"
            a, b = w / 2 - 0.070, h / 2 - 0.065
            P = [(math.copysign(abs(math.cos(q)) ** 0.5, math.cos(q)) * a, math.copysign(abs(math.sin(q)) ** 0.5, math.sin(q)) * b) for q in (TAU * i / 2000 for i in range(2001))]
            L = [0.0]
            for p, q in zip(P, P[1:]):
                L.append(L[-1] + math.dist(p, q))
            four = ch([[0.092, 0.050, 0.068], [0.098, 0.044, 0.044], [0.080, 0.056], [0.105, 0.040, 0.066, 0.040]])      # four times the same row: after a quarter of the way all looks as before
            free = L[-1] / 4 - 2 * sum(four)
            while free > len(four) * 0.13:
                four = four + [ch([0.044, 0.054, 0.066])]
                free = L[-1] / 4 - 2 * sum(four)
            f = min(1.0, (L[-1] / 4) / (2 * sum(four) + 0.014 * len(four)))
            four = [q * f for q in four]
            gap = (L[-1] / 4 - 2 * sum(four)) / len(four)
            at, x = [], 0.0
            for g in range(4):
                for q in four:
                    x += q + gap / 2
                    at.append((x, q))
                    x += q + gap / 2
            o.R, way, k = [q for _x, q in at], ch([-1, 1]), anim.per_loop(9)
            X, Y = [p[0] for p in P], [p[1] for p in P]

            def where(t):
                Q = [(x + way * t * k * L[-1] / 4) % L[-1] for x, _q in at]
                return list(zip(np.interp(Q, L, X).tolist(), np.interp(Q, L, Y).tolist()))
            o.where = where
            return
        o.how, A = "Floating", []                                             # they float at the sides and in the corners; the middle stays free for the word
        k = anim.per_loop(6)
        for i in range(5000):
            big = 0.150 if i < 60 else 0.105 if i < 700 else 0.066
            r = v(0.60, 1.0) * big
            x, y = v(-w / 2 - 0.4 * r, w / 2 + 0.4 * r), v(-h / 2 - 0.4 * r, h / 2 + 0.4 * r)
            inner = (max(0.0, abs(x) - 0.55 * r) / (0.40 * w)) ** 4 + (max(0.0, abs(y) - 0.55 * r) / (0.355 * h)) ** 4
            if inner < 1 or any(math.hypot(x - a, y - b) < r + q + 0.050 for a, b, q, *_z in A):
                continue
            A.append((x, y, r, v(0, 1), ch([-1, 1]), v(0.010, 0.020)))
            if len(A) >= 17 * (w * h) ** 0.6:
                break
        o.R = [q[2] for q in A]
        o.where = lambda t: [(x + e * S(k * t * g + c), y + e * S(k * t * g + c + 0.25)) for x, y, _r, c, g, e in A]

    def now(o, t):
        """[(x, y, radius)] on the page."""
        out = [(o.W / 2 + x * o.m, o.H / 2 + y * o.m, r * o.m) for (x, y), r in zip(o.where(t), o.R)]
        return [q for q in out if -q[2] < q[0] < o.W + q[2] and -q[2] < q[1] < o.H + q[2]]

    def pull(o, r):
        """How wide the glass sees: a place at the angle a in it shows what is a * pull away from its middle."""
        return 0.95 * r + 0.13 * o.m


def _clip(a, b, how):
    """As in vsg/overprint.py, but crumbs of nothing are no reason to stop."""
    a = [q for q in a if len(q) > 2 and abs(pc.Area(q)) > 2]
    return _cut(a, b, how) if a and b else a if how == SUB else []


# ---------------------------------------------------------------- the still picture: flat shapes
def _disc(x, y, r, n=140):
    return _polys([[(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]])


def _dense(r, step):
    out = []
    for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
        n = max(1, math.ceil(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out


def _through(G, x, y, r, pull, step):
    """The polygons G as the marble at (x, y) shows them."""
    far = pull * math.pi / 2 * 0.985
    G = _clip(G, _disc(x, y, far, 90), AND) if G else []
    if not G:
        return []
    out = []
    for q in G:
        P = np.array(_dense(list(map(tuple, q)), step * SC), float) / SC - (x, y)
        d = np.hypot(P[:, 0], P[:, 1]) + 1e-9
        k = -r * np.sin(np.minimum(d / pull, math.pi / 2)) / d
        out.append([(int((x + a * f) * SC), int((y + b * f) * SC)) for (a, b), f in zip(P, k)])
    return pc.CleanPolygons(out, 0.0006 * r * SC + 2)


def _mark(doc, G, col):
    G = [q for q in G if len(q) > 2 and abs(pc.Area(q)) > 30] if G else []
    if G:
        doc.add("Glass", Shape(_to_path(G), fill=col, evenodd=True))


def _shines(x, y, r):
    """The window mirrored in a marble, and the small light opposite: [(outline, how white)]."""
    arc = lambda lo, hi, a0, a1: [(x + r * lo * math.cos(a0 + (a1 - a0) * i / 14), y + r * lo * math.sin(a0 + (a1 - a0) * i / 14)) for i in range(15)] + [(x + r * hi * math.cos(a1 - (a1 - a0) * i / 14), y + r * hi * math.sin(a1 - (a1 - a0) * i / 14)) for i in range(15)]
    return [(arc(0.70, 0.86, -2.62, -2.02), 1.0), (arc(0.70, 0.86, -1.94, -1.72), 1.0), ([(x + r * (0.50 + 0.07 * math.cos(TAU * i / 30)), y + r * (0.56 + 0.07 * math.sin(TAU * i / 30))) for i in range(30)], 0.75)]


def _flat(doc, parts, B, glass, bare, soft, seen_soft=None):
    """doc: the page. parts: [(polygons, colour)] as they lie on it, the lowest first; bare: the page under them; soft: a page of one smooth gradient."""
    m, W, H = glass.m, glass.W, glass.H
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    doc.layer("Glass")
    shade = lambda c, k: mix(DARK, c, k)
    zones, dark = (5, 6) if soft else (4, 4)
    low = parts[::3] if soft else parts                                       # (in a shadow every other step is enough)
    for i in range(dark):                                                     # the shadows they throw, darker towards the middle: discs inside one another, with the page in them
        D = _clip(_union([q for x, y, r in B for q in _disc(x + 0.14 * r, y + 0.30 * r, r * (1.28 - 0.32 * i / dark))]), page, AND)
        k = 1 - 0.40 * (i + 1) / dark
        _mark(doc, D, shade(bare, k))
        for G, c in low:
            _mark(doc, _clip(G, D, AND), shade(c, k))
    for x, y, r in B:
        pull = glass.pull(r)
        if soft:
            under, seen = seen_soft(x, y, r, pull)
        else:
            far, under, seen = pull * math.pi / 2, bare, []
            for G, c in parts:                                                # past the edge of the page it goes on as in a mirror
                G = list(G)
                for on, at in ((x - far < 0, (0, 0.0)), (x + far > W, (0, W)), (y - far < 0, (1, 0.0)), (y + far > H, (1, H))):
                    if on:
                        ax, e = at[0], int(2 * at[1] * SC)
                        G = G + [[(e - a, b) if ax == 0 else (a, e - b) for a, b in q][::-1] for q in _clip(G, _disc(*((2 * at[1] - x, y) if ax == 0 else (x, 2 * at[1] - y)), far * 1.02, 40), AND)]
                seen.append((_through(G, x, y, r, pull, 0.012 * m), c))
        for i in range(zones):                                                # the glass: dark at its rim, clear in the middle
            f = 1 - 0.44 * (i / zones) ** 1.3
            k = 0.52 + 0.48 * ((i + 1) / zones) ** 0.8
            D = _clip(_disc(x, y, r * f), page, AND)
            _mark(doc, D, shade(under, k))
            for G, c in seen:
                _mark(doc, _clip(G, D, AND), shade(c, k))
        _mark(doc, _clip(_clip(_disc(x, y, r * 1.004), _disc(x, y, r - 0.0035 * m), SUB), page, AND), DARK)
        for P, white in _shines(x, y, r):
            _mark(doc, _clip(_polys([P]), page, AND), mix("#808080", "#FFFFFF", white))


# ---------------------------------------------------------------- moving pictures
def _map(doc, w, h):
    """Every pixel's place in the round of colours (N: none, the bare page)."""
    from . import raster_cairo
    from .export import render
    code = lambda n: "#%02X%02X%02X" % (n >> 8, n & 255, 0)
    flat = Doc(doc.width, doc.height, code(N))
    for name, L in doc.layers:
        flat.layer(name).extend(Shape(q.path, code(int(round(q.fill.at)) % N) if hasattr(q.fill, "at") else code(N), None, 0, evenodd=q.evenodd) for q in L)
    if raster_cairo.cairo is None:
        a = np.asarray(render(flat, max(w, h), supersample=1).convert("RGB").resize((w, h), Image.NEAREST))
    else:
        cairo = raster_cairo.cairo
        S = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
        ctx = cairo.Context(S)
        ctx.set_antialias(cairo.ANTIALIAS_NONE)
        ctx.set_source_rgb(*raster_cairo._rgb(flat.background))
        ctx.paint()
        ctx.scale(w / doc.width, h / doc.height)
        ctx.set_tolerance(0.2)
        for _n, L in flat.layers:
            for q in L:
                ctx.set_source_rgb(*raster_cairo._rgb(q.fill))
                ctx.new_path()
                raster_cairo._trace(ctx, q.path.cmds)
                ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD if q.evenodd else cairo.FILL_RULE_WINDING)
                ctx.fill()
        S.flush()
        a = np.ndarray((h, w, 4), np.uint8, bytes(S.get_data()), 0, (S.get_stride(), 4, 1))[..., 2::-1]
    return np.minimum(a[..., 0].astype(np.int32) * 256 + a[..., 1], N).astype(np.uint16)


def _paint(key, F, ring, bare, B, glass, gone, w, h):
    """The page with its marbles, w x h pixels. F: the design (hard edges: a Doc; soft: a field of rounds, its offset and its cell)."""
    soft = isinstance(F, tuple)
    cv = anim.opencv()
    z = 1.0 if soft else max(1.0, min(2.0, 3000 / max(w, h)))                 # hard edges are drawn larger and shrunk
    fw, fh = round(w * z), round(h * z)
    lut = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in ring], np.float32)
    s = fw / glass.W
    kk = (key, fw, fh)
    if _KEPT.get("map", (None,))[0] != kk:
        if soft:
            A, off, cell = F
            x0 = off + 0.5
            _KEPT["map"] = kk, np.asarray(Image.fromarray(A.astype(np.float32), "F").resize((fw, fh), Image.BICUBIC, (x0, x0, x0 + glass.W / cell, x0 + glass.H / cell)))
        else:
            _KEPT["map"] = kk, _map(F, fw, fh)
    P = _KEPT["map"][1]
    if soft:
        k = 8
        t = np.arange(N * k) / k
        i = t.astype(int)
        fine = lut[i] + (np.roll(lut, -1, 0)[i] - lut[i]) * (t - i)[:, None]
        look = lambda q: fine[np.floor((q - gone) * len(fine)).astype(np.int64) % len(fine)]
    else:
        fine = np.concatenate([np.roll(lut, int(round(gone * N)) % N, 0), [[int(bare[i:i + 2], 16) for i in (1, 3, 5)]]]).astype(np.float32)
        look = lambda q: fine[q]
    out = look(P)
    ink = np.array([int(DARK[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    for part, (x, y, r) in [(0, q) for q in B] + [(1, q) for q in B]:         # first all shadows, then the glass
        x, y, r = x * s, y * s, r * s
        x0, x1, y0, y1 = max(0, int(x - 1.5 * r)), min(fw, int(x + 1.7 * r) + 1), max(0, int(y - 1.4 * r)), min(fh, int(y + 1.9 * r) + 1)
        if x0 >= x1 or y0 >= y1:
            continue
        a, b = np.meshgrid((np.arange(x0, x1, dtype=np.float32) + 0.5 - x) / r, (np.arange(y0, y1, dtype=np.float32) + 0.5 - y) / r)
        sub = out[y0:y1, x0:x1]
        if part == 0:
            d = np.hypot(a - 0.14, b - 0.30)                                      # its shadow, and the light it gathers in it
            q = np.clip((1.34 - d) / 0.62, 0, 1)
            q = 0.46 * q * q * (3 - 2 * q)
            sub += (ink - sub) * q[..., None]
            g = np.clip(1 - np.hypot(a - 0.20, b - 0.86) / 0.60, 0, 1) ** 2 * 0.30
            sub += (255 - sub) * g[..., None]
            continue
        d = np.hypot(a, b)
        cover = np.clip((1 - d) * r + 0.5, 0, 1)
        on = cover > 0
        A, B_, D = a[on], b[on], np.minimum(d[on], 0.9995)
        pull = glass.pull(r / s) * s
        k = np.arcsin(D) / np.maximum(D, 1e-5) * pull
        gx, gy = x - A * k, y - B_ * k
        # past the edge of the page it goes on as in a mirror
        fold = lambda q, n: np.abs((q + n) % (2 * n) - n)
        gx, gy = fold(gx, fw - 1.0), fold(gy, fh - 1.0)
        if soft:
            got = cv.remap(P, gx[None].astype(np.float32), gy[None].astype(np.float32), cv.INTER_LINEAR)[0] if cv is not None and len(gx) < 32000 else _read(P, gx, gy)
        else:
            got = P[gy.astype(np.int32), gx.astype(np.int32)]
        C = look(got)
        lit = 1 - 0.52 * np.clip((D - 0.62) / 0.38, 0, 1) ** 1.8 - 0.12 * np.clip(-(A * 0.5 + B_ * 0.8), 0, 1)
        C = ink + (C - ink) * lit[..., None]
        white = 0.42 * np.clip((A * 0.45 + B_ * 0.75) * D - 0.42, 0, 1) * 1.6 + 0.10 * np.clip(-(A * 0.55 + B_ * 0.8) - 0.2, 0, 1)
        an = np.arctan2(B_, A)
        e = 1.6 / r
        for lo, hi, a0, a1, w_ in ((0.70, 0.86, -2.62, -2.02, 0.96), (0.70, 0.86, -1.94, -1.72, 0.96)):
            white = np.maximum(white, w_ * np.clip(np.minimum(D - lo, hi - D) / e, 0, 1) * np.clip(np.minimum(an - a0, a1 - an) * D / e, 0, 1))
        white = np.maximum(white, 0.8 * np.clip((0.07 - np.hypot(A - 0.50, B_ - 0.56)) / e, 0, 1))
        C = C + (255 - C) * np.clip(white, 0, 1)[..., None]
        edge = np.clip((D - 1) * r / (0.0032 * min(fw, fh)) + 1, 0, 1)
        C = C + (ink - C) * (0.8 * edge)[..., None]
        c = cover[on][..., None]
        sub[on] = sub[on] * (1 - c) + C * c
    if soft:                                                                  # what stands between two levels is spread evenly
        yy, xx = np.mgrid[0:fh, 0:fw]
        out = out + ((xx * 0.7548776662 + yy * 0.5698402910) % 1.0).astype(np.float32)[..., None] - 0.5
    img = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    if (fw, fh) == (w, h):
        return Image.fromarray(img)
    if cv is not None:
        return Image.fromarray(cv.resize(img, (w, h), interpolation=cv.INTER_AREA))
    return Image.fromarray(img).resize((w, h), Image.BOX)


def _read(P, x, y):
    """P between its pixels."""
    h, w = P.shape
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = x.astype(np.int64), y.astype(np.int64)
    p, q = x - i, y - j
    F, n = P.ravel(), j * w + i
    return (F[n] * (1 - p) + F[n + 1] * p) * (1 - q) + (F[n + w] * (1 - p) + F[n + w + 1] * p) * q


def _marbled(key, make):
    def design(rng, W, H, pal=None):
        state = (key, rng.getstate(), W, H, anim.seconds(), repr(params.get()))
        if _KEPT.get("design", (None,))[0] != state:
            doc, inf = _still(make, rng, W, H)
            _KEPT["design"] = state, doc, inf, Glass(rng, W, H), rng.getstate()
        _s, under, inf, glass, after = _KEPT["design"]
        rng.setstate(after)
        inf = dict(inf)
        soft = make is grind_haze
        t = anim.t()
        ring = next(q.fill.ring for _n, L in under.layers for q in L if hasattr(q.fill, "ring"))
        bare = under.background or "#FFFFFF"
        gone = 0.0 if t is None else _gone(t, anim.seconds()) / N
        B = glass.now(t or 0.0)
        F = under.paint if soft else under
        doc = Doc(W, H, bare)
        if t is not None or anim.QUICK.get():
            z = glass.m * 1e-5 * (1 + (t or 0.0))
            doc.layer("Page")
            doc.add("Page", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=ring[0]))
            doc.paint = lambda w, h: _paint(state, F, ring, bare, B, glass, gone, w, h)
        else:
            parts = []
            page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
            if soft:                                                          # as in vsg/geoart92.py: every level lies on all those before it
                A, off, cell = F
                x0 = -off * cell
                step = 4
                lo, hi = math.floor(A.min() * N / step), math.ceil(A.max() * N / step)
                bare = str(ring[(lo * step) % N])
                doc.layer("Page")
                doc.add("Page", Shape(_to_path(page), fill=bare))
                for i in range(lo + 1, hi):
                    G = [q for q in pc.CleanPolygons(_areas(A - i * step / N, 0.0, cell, x0, x0), glass.m * 0.00022 * SC) if len(q) > 2 and abs(pc.Area(q)) > (0.0016 * glass.m * SC) ** 2]
                    if G:
                        G = _clip(G, page, AND)
                        parts.append((G, str(ring[(i * step) % N])))
                        doc.add("Page", Shape(_to_path(G), fill=parts[-1][1], evenodd=True))
            else:
                for name, L in under.layers:
                    doc.layer(name).extend(L)
                    for q in L:
                        G = [[(int(a * SC), int(b * SC)) for a, b in r] for r in subpaths(q.path) if len(r) > 2]
                        parts.append((pc.SimplifyPolygons(G, pc.PFT_EVENODD if q.evenodd else pc.PFT_NONZERO), str(q.fill)))

            def through(x, y, r, pull):
                """The gradient as a marble shows it: read anew, and cut into levels."""
                n = max(44, min(130, int(r / glass.m * 460)))
                a, b = np.meshgrid(np.linspace(-1.02, 1.02, n), np.linspace(-1.02, 1.02, n))
                d = np.minimum(np.hypot(a, b), 0.9995)
                k = np.arcsin(d) / np.maximum(d, 1e-5) * pull
                fold = lambda q, e: np.abs((q + e) % (2 * e) - e)
                V = _read(A, fold(x - a * k, W) / cell + off, fold(y - b * k, H) / cell + off)
                g, st = 2.04 * r / (n - 1), 6 if r > 0.12 * glass.m else 8 if r > 0.07 * glass.m else 12
                lo, hi = math.floor(V.min() * N / st), math.ceil(V.max() * N / st)
                out = [(pc.CleanPolygons(_areas(V - i * st / N, 0.0, g, x - 1.02 * r, y - 1.02 * r), 0.0016 * glass.m * SC), str(ring[(i * st) % N])) for i in range(lo + 1, hi)]
                return str(ring[(lo * st) % N]), out
            _flat(doc, parts, B, glass, bare, soft, through if soft else None)
        for q in ("title", "adobe_title", "seo"):
            if isinstance(inf.get(q), str):
                inf[q] = inf[q].replace(" Lettering,", f" Lettering With {glass.how} Glass Marbles,", 1)
        inf["style"] = key
        if isinstance(inf.get("tags"), list):
            inf["tags"] = ["glass marbles", "glass", "refraction", "orbs"] + inf["tags"]
        inf["own_page"] = True
        return doc, inf
    design.__name__ = key
    return design


STYLES = {"grind_marbles": "Psychedelic grindcore behind glass marbles", "haze_marbles": "Soft rainbow grindcore behind glass marbles"}
GENERATORS = {"grind_marbles": _marbled("grind_marbles", phantom_grind), "haze_marbles": _marbled("haze_marbles", grind_haze)}
