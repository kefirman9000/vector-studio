"""Ways to draw one waving flag on a poster (own work), so that not every one is dithered:
silk (smooth cloth), comic (flat folds, an outline), halftone (print dots for the shade), engraved (one ink, lines that swell),
pixel (large plain squares) and dither (vsg/flagart)."""
import math

import numpy as np

from . import flagcam
from .core import Shape, luminance, mix, polygon
from .flagart import HOLY, Raster, _shades
from .flagcam import U
from .flags import flag_shapes, ratio

WORDS = {"silk": ("Realistic Silk", ["silk", "satin", "fabric", "realistic", "folds"], "smooth cloth"), "comic": ("Flat Cartoon", ["cartoon", "flat design", "cel shading", "outline", "comic"], "flat folds"),
         "halftone": ("Halftone Dot", ["halftone", "print dots", "pop art", "retro print", "comic"], "print dots"), "engraved": ("Engraved Line Art", ["engraving", "line art", "etching", "one color", "vintage print", "linocut"], "swelling lines"),
         "pixel": ("8 Bit Pixel Art", ["pixel art", "8 bit", "retro game", "pixel"], "large pixels"), "dither": ("Dithered", ["dither", "dithered", "bitmap", "pixel"], "square grain")}


def pick(rng, *codes):
    from . import params
    want = params.get().flag_look
    whole = any(c in HOLY for c in codes)                                     # holy words stay whole
    busy = any(len(flag_shapes(c, 0, 0, U)) > 90 or c.startswith("US-") for c in codes if c != "BR")       # seals and coats of arms: too fine for large pixels, dots and lines
    if want in WORDS:
        return "silk" if whole and want not in ("silk", "comic") else "comic" if busy and want in ("pixel", "engraved", "halftone") else want
    L = ["silk"] * 3 + ["comic"] * 3 + ["dither"] * 3 + ["halftone"] * 2 + ["engraved"] * 2 + ["pixel"] * 2
    if whole or busy:
        L = [q for q in L if q in (("silk", "comic") if whole else ("silk", "comic", "dither"))]
    return rng.choice(L)


def _cloth(rng, r, box):
    """Cloth that fills the box (page units): the cloth, its scale and its place."""
    v, d = rng.uniform, math.radians
    C = flagcam.Cloth(rng, r, d(rng.choice([-1, 1]) * v(8, 30)), d(rng.choice([-1, 1]) * v(6, 24)), d(rng.choice([-1, 1]) * v(3, 15)), v(1.8, 3.2), False, 1.3)
    P = [C.see(i / 30, r * j / 16) for i in range(31) for j in range(17)]
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    k = min((box[2] - box[0]) / (x1 - x0), (box[3] - box[1]) / (y1 - y0))
    C.wind()
    return C, k, (box[0] + box[2]) / 2 - (x0 + x1) / 2 * k, (box[1] + box[3]) / 2 - (y0 + y1) / 2 * k


def _rim(C, k, dx, dy, n=90):
    r = C.r
    E = [(i / n, 0) for i in range(n)] + [(1, r * i / n) for i in range(n)] + [(1 - i / n, r) for i in range(n)] + [(0, r - r * i / n) for i in range(n)]
    return polygon([(a * k + dx, b * k + dy) for a, b in (C.see(x, y) for x, y in E)])


def _field(rng, code, W, H, box, cells):
    """The flag cell by cell (vsg/flagart.Raster) on a fine grid, to look light and colour up in."""
    q = max(W, H) / cells
    a, b = math.ceil(W / q), math.ceil(H / q)
    return Raster(rng, code, a, b, tuple(e / q for e in box)), q


def _soft(A, n=1):
    for _ in range(n):
        P = np.pad(A, 1, mode="edge")
        A = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:] + 2 * P[1:-1, 1:-1]) / 6
    return A


def draw(o, look, code, box):
    """o: the poster (vsg/flagposter.Board). box: x0, y0, x1, y1 on the page."""
    rng, doc, W, H, m = o.rng, o.p.doc, o.W, o.H, o.m
    S, r = flag_shapes(code, 0, 0, U), ratio(code)
    doc.light = "day"
    if look == "silk":
        C, k, dx, dy = _cloth(rng, r, box)
        C.gain *= 1.12
        flagcam._draw(doc, W, H, S, C, k, dx, dy, rough=1.15 if len(S) < 250 else 2.4)
    elif look == "comic":
        C, k, dx, dy = _cloth(rng, r, box)
        C.c3, C.c2 = 0.0, C.c2 * 0.4                                          # plain folds: no slivers of tone
        q = [C._dot(math.tau * i / 72) for i in range(72)]
        C.mid, C.dev = sum(q) / 72, max(max(q) - sum(q) / 72, sum(q) / 72 - min(q), 0.05)
        dot = C._dot
        lo, hi = C.mid - 0.34 * C.dev, C.mid + 0.5 * C.dev

        def step(h, e=1.0):                                                   # three tones and nothing between them
            q = dot(h, e)
            return C.mid + C.dev * (-0.62 if q < lo else 0.42 if q > hi else 0.0)
        C._dot = step
        C.gain = 0.46
        doc.add("Flag", Shape(_rim(C, k, dx, dy), fill="#141316", stroke="#141316", width=m * 0.016, join="round"))
        flagcam._draw(doc, W, H, S, C, k, dx, dy, rough=8)
    elif look == "halftone":
        st = rng.getstate()
        C, k, dx, dy = _cloth(rng, r, box)
        C.gain = 0.0
        flagcam._draw(doc, W, H, S, C, k, dx, dy, rough=80)
        rng.setstate(st)                                                      # the same cloth again, to look its light up
        R, q = _field(rng, code, W, H, box, 520)
        lit = _soft(R.lit, 2)
        sp = m / rng.choice([88, 104, 120])
        t = math.radians(45)
        ca, sa = math.cos(t), math.sin(t)
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        N = int(math.hypot(box[2] - box[0], box[3] - box[1]) / sp / 2) + 2
        from .overprint import _dot_ring, _to_path, _union
        hh, ww = R.on.shape
        D = {}

        def on(x, y):
            i, j = int(x / q), int(y / q)
            return 0 <= i < ww and 0 <= j < hh and R.on[j, i]
        for a in range(-N, N + 1):
            for b in range(-N, N + 1):
                x, y = cx + (a * ca - b * sa) * sp, cy + (a * sa + b * ca) * sp
                if not on(x, y):
                    continue
                i, j = int(x / q), int(y / q)
                e = lit[j, i]
                w = R.colors[R.which[j, i]]
                dark = min(1.0, max(0.0, (0.60 - e) / 0.42))
                bright = min(1.0, max(0.0, (e - 0.64) / 0.36))
                z = max(dark, bright * 0.8)
                if z < 0.05:
                    continue
                rad = sp * 0.62 * math.sqrt(z)
                dim = luminance(w) <= 0.8
                near = [(int((x + sp * 0.5 * u) / q), int((y + sp * 0.5 * n) / q)) for u, n in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                if any(not (0 <= g < ww and 0 <= f < hh) or (R.which[f, g] != R.which[j, i] and (not dim or luminance(R.colors[R.which[f, g]]) > 0.8)) for g, f in near):
                    continue                                                  # stars and thin lines keep their shape
                if not all(on(x + rad * u, y + rad * n) for u, n in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    continue
                L = luminance(w)
                if dark > 0:
                    c = "#9AA0C0" if L > 0.8 else mix(w, "#0B0824", 0.58)
                else:
                    c = mix(w, "#FFFFFF", 0.55) if L < 0.8 else None
                if c:
                    D.setdefault(c, []).append(_dot_ring(x, y, rad, 14))
        for c, L in D.items():
            doc.add("Flag", Shape(_to_path(_union(L)), fill=c, evenodd=True))
    elif look == "engraved":                                                  # every colour cut in lines of its own that swell in the shade
        st = rng.getstate()
        C, k, dx, dy = _cloth(rng, r, box)
        base = "#FBF7EC"
        doc.add("Flag", Shape(_rim(C, k, dx, dy), fill=base, stroke="#141316" if luminance(o.paper) > 0.05 else base, width=m * 0.005, join="round"))
        rng.setstate(st)
        R, q = _field(rng, code, W, H, box, 640)
        lit = _soft(R.lit, 2)
        sp = m / rng.choice([118, 134, 150])
        t = math.radians(rng.choice([-1, 1]) * rng.uniform(24, 44))
        ca, sa = math.cos(t), math.sin(t)
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        far = math.hypot(box[2] - box[0], box[3] - box[1]) / 2 + sp
        hh, ww = R.on.shape
        n = int(far / sp) + 1
        st = q * 0.7
        cols = [("#8C93B4" if luminance(c) > 0.8 else mix(c, "#0B0824", 0.08)) for c in R.colors]
        pale = [luminance(c) > 0.8 for c in R.colors]
        for b in range(-n, n + 1):
            run, was = [], None
            for a in range(int(-far / st), int(far / st) + 2):
                u = a * st
                bow = sp * 2.2 * math.sin(u / m * 5)                          # the lines bend a little, as if cut by hand
                x, y = cx + u * ca - (b * sp + bow) * sa, cy + u * sa + (b * sp + bow) * ca
                i, j = int(x / q), int(y / q)
                w = int(R.which[j, i]) if 0 <= i < ww and 0 <= j < hh and R.on[j, i] else None
                if w != was and run:
                    _line(doc, run, -sa, ca, cols[was])
                    run = []
                was = w
                if w is not None:
                    e = min(1.0, max(0.0, 1.08 - lit[j, i]))                  # how deep in the shade
                    run.append((x, y, sp * ((0.03 + 0.34 * max(0.0, e - 0.42) ** 0.8) if pale[w] else (0.2 + 0.36 * e ** 1.1))))
            if run:
                _line(doc, run, -sa, ca, cols[was])
    elif look == "pixel":
        from .geoart62 import Grid
        g = Grid(W, H, o.paper, rng.choice([74, 88, 100]), 40000)
        R = Raster(rng, code, g.cols, g.rows, tuple(e / g.px for e in box))
        for i, c in enumerate(R.colors):
            M = R.on & (R.which == i)
            Q = _shades(c)
            for A, k in ((M & (R.lit < 0.36), mix(Q[1], c, 0.35)), (M & (R.lit >= 0.36) & (R.lit <= 0.7), c), (M & (R.lit > 0.7), Q[4])):
                if A.any():
                    g.put(A, 0, 0, [k] * 2)
        N = np.pad(R.on, 1)
        E = (N[:-2, 1:-1] | N[2:, 1:-1] | N[1:-1, :-2] | N[1:-1, 2:]) & ~R.on
        g.put(E, 0, 0, ["#141316" if luminance(o.paper) > 0.05 else "#3A3844"] * 2)
        g.finish(doc, "Flag")


def _line(doc, run, nx, ny, c):
    if len(run) < 3:
        return
    w = [z for _x, _y, z in run]
    for _ in range(3):                                                        # the width changes softly
        w = [w[0]] + [(w[i - 1] + 2 * w[i] + w[i + 1]) / 4 for i in range(1, len(w) - 1)] + [w[-1]]
    keep = [0] + [i for i in range(1, len(run) - 1) if i % 2 == 0] + [len(run) - 1]
    A = [(run[i][0] + nx * w[i], run[i][1] + ny * w[i]) for i in keep]
    B = [(run[i][0] - nx * w[i], run[i][1] - ny * w[i]) for i in keep]
    doc.add("Flag", Shape(polygon(A + B[::-1]), fill=c))
