"""Older styles made again, each with several quite different looks (own designs):
  fluid_waves, paper_cut, origami (modern); waves, landscape (abstract); ai_sparkle (tech news); flag_heart; dominoes;
  field_closeup, snow_border"""
import math

import pyclipper as pc

from . import retro3d as _r  # noqa: F401  (first: its parts import each other)
from . import wire
from .core import Doc, Shape, luminance, mix, polygon, shade
from .geoart import AND, SUB, _clip, _ell, _grad, _polys
from .geoart5 import _off
from .geoart11 import _steps
from .geoart51 import Page
from .grain import level, paint, rects
from .overprint import SC, _union

TAU = math.tau


def _curve(rng, n=3, amp=1.0):
    """A soft random line over 0..1, about -1 to 1."""
    W = [(rng.uniform(0.35, 1.5) * (1 + 0.7 * i), rng.uniform(0, TAU), amp / (1 + 0.9 * i)) for i in range(n)]
    return lambda t: sum(a * math.sin(TAU * f * t + p) for f, p, a in W) / 1.5


def _ramp(cols, t):
    t = min(0.9999, max(0.0, t)) * (len(cols) - 1)
    i = int(t)
    return mix(cols[i], cols[i + 1], t - i)


def _kit(p):
    from .geoart12 import Kit
    k = Kit(p.doc, "Art", p.ink)
    k.frame(0, 0, 1, p.page)
    return k


def _sky(p, cols, y0=0.0, y1=None, n=40):
    _grad(p.doc, "Art", p.page, (0, y0), (0, p.H if y1 is None else y1), _steps(cols, n))


def _disc(x, y, r, n=110):
    return _polys([_ell(x, y, r, r, n=n)])


# ---------------------------------------------------------------- fluid waves
def fluid_waves(rng, W, H, pal):
    from .modern import _grad as names, _info
    a, b, c, name = names(rng, pal)
    v, ch = rng.uniform, rng.choice
    dark = rng.random() < 0.45
    deep = mix(a, "#070714", 0.78)
    pale = mix(c, "#FFFFFF", 0.8)
    bg = deep if dark else pale
    p = Page(W, H, bg, "#FFFFFF" if dark else deep)
    m = p.m
    how = ch(["silk", "silk", "ribbons", "ribbons", "lines", "grain", "grain"])
    N = 61
    turn = v(-0.35, 0.35) if how != "silk" else v(-0.5, 0.5)

    def sheet(A, B, n, col):
        """From line A to line B in n steps; every step lies on the one before, so no seam can show."""
        for i in range(n):
            t = i / n
            L = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for (x0, y0), (x1, y1) in zip(A, B)]
            p.doc.add("Art", Shape(polygon(L + B[::-1]), fill=col((i + 0.5) / n)))
    X = [-0.08 * W + 1.16 * W * i / (N - 1) for i in range(N)]
    if how == "silk":                                                         # one cloth over the whole page, in folds
        k = ch([3, 4, 5])
        L = []
        for i in range(k + 1):
            f = _curve(rng, 3)
            y = -0.25 * H + 1.5 * H * i / k
            L.append([(x, y + f(x / W) * H * 0.17 + turn * (x - W / 2) * H / W) for x in X])
        cols = [a, b, c, a, b]
        ph, fold = v(0, 1), ch([1, 2])
        base = L[-1][:]
        base = [(x, H * 1.6) for x, _ in base]
        total = 46 * k
        for i in range(total):
            t = i / total * k
            q = int(t)
            f = t - q
            f = f * f * (3 - 2 * f)
            Q = [(x0, y0 + (y1 - y0) * f) for (x0, y0), (_x, y1) in zip(L[q], L[q + 1])]
            z = 0.5 + 0.5 * math.cos(TAU * (t * fold + ph))
            col = _ramp(cols, i / total)
            col = mix(col, "#FFFFFF", 0.42 * z ** 3) if z > 0.5 else mix(col, deep, 0.62 * (1 - 2 * z) ** 1.4)
            p.doc.add("Art", Shape(polygon(Q + base[::-1]), fill=mix(col, pale, 0.0 if dark else 0.12)))
    elif how == "ribbons":                                                    # bands that turn over themselves
        for r in range(ch([2, 3, 4])):
            y = H * v(0.2, 0.8)
            f, g = _curve(rng, 3), _curve(rng, 2)
            th = m * v(0.14, 0.3)
            s = v(-0.4, 0.4)
            A = [(x, y + f(x / W) * H * 0.24 + g(x / W) * th + s * (x - W / 2) * H / W) for x in X]
            B = [(x, y + f(x / W) * H * 0.24 - g(x / W) * th + s * (x - W / 2) * H / W) for x in X]
            cs = [(a, b, c), (b, c, a), (c, a, b), (b, a, c)][r % 4]
            sheet(A, B, 80, lambda t, cs=cs: mix(_ramp(cs, t), "#FFFFFF" if t < 0.5 else deep, 0.45 * abs(2 * t - 1) ** 2.2))
    elif how == "lines":
        for r in range(ch([1, 2, 2])):
            A = _curve(rng, 3)
            B = _curve(rng, 3)
            y0, y1 = H * v(0.2, 0.5), H * v(0.5, 0.8)
            n = ch([60, 80, 100])
            for i in range(n):
                t = i / (n - 1)
                L = [(x, (y0 + A(x / W) * H * 0.26) * (1 - t) + (y1 + B(x / W + 0.12 * t) * H * 0.26) * t) for x in X]
                from .core import smooth_open
                p.doc.add("Art", Shape(smooth_open(L), stroke=_ramp([a, b, c, a], t), width=m * 0.0022))
    else:                                                                     # colour flowing, printed in square grain
        f1, f2, q1, q2 = v(1.6, 3.2), v(1.0, 2.4), v(0, 6), v(0, 6)
        k = ch([1.5, 2.0, 2.6])
        cell = m / ch([120, 160, 210])

        def f(x, y):
            u, w = x / m, y / m
            z = w * k + turn * 2 * u + 0.35 * math.sin(f1 * u + q1 + 1.2 * math.sin(f2 * w + q2)) + 0.2 * math.sin(2.1 * f2 * u - w * 2 + q1)
            return 0.5 - 0.5 * math.cos(TAU * z * 0.5)
        paint(_kit(p), p.page, p.page, [deep, a, b, c, pale] if rng.random() < 0.7 else [deep, a, c, pale], f, cell)
    what = {"silk": "Silk Folds", "ribbons": "Twisting Ribbons", "lines": "Flowing Lines", "grain": "Dithered Liquid Gradient"}[how]
    full = f"Fluid {what} Background, {name} Flowing Curves, Modern Abstract Vector Wallpaper for Banners, Covers and Presentations"
    return p.doc, _info("fluid_waves", f"Fluid {what}", full, [f"Fluid {what} Background", f"{what} Wallpaper", "Fluid Waves"],
                        f"{what.capitalize()} in {name.lower()}{', on a dark ground' if dark else ''}.", [a, b, c], bg,
                        ["waves", "fluid", "flowing", "curves", "liquid", "dynamic", "smooth"] + what.lower().split(), ["fluid waves", "gradient background", "abstract"])


# ---------------------------------------------------------------- layered waves, every layer printed
def waves(rng, W, H, pal):
    from .backgrounds import _info
    v, ch = rng.uniform, rng.choice
    cols = pal.colors[:]
    rng.shuffle(cols)
    base = cols[0]
    tonal = rng.random() < 0.4
    p = Page(W, H, pal.bg, pal.ink() if hasattr(pal, "ink") else "#16202E")
    m = p.m
    n = ch([5, 6, 7, 8])
    seq = [shade(base, 0.72 - i * (1.2 / n)) for i in range(n)] if tonal else [cols[i % len(cols)] for i in range(n)]
    look = ch(["folk", "folk", "lines", "grain", "scales"])
    light = luminance(pal.bg) > 0.35
    sx, sy, sr = W * v(0.2, 0.8), H * v(0.2, 0.3), m * v(0.1, 0.16)
    sc = cols[-1] if not tonal else mix(cols[-1], pal.bg, 0.1)
    if rng.random() < 0.8:                                                    # a sun with rings or rays
        if rng.random() < 0.5:
            for q in (1.9, 1.6, 1.3):
                p.put(_disc(sx, sy, sr * q), mix(pal.bg, sc, 0.55 - 0.22 * q + 0.1))
        else:
            for i in range(28):
                t = i * TAU / 28
                p.line(sx + sr * 1.2 * math.cos(t), sy + sr * 1.2 * math.sin(t), sx + sr * (1.75 if i % 2 else 1.5) * math.cos(t), sy + sr * (1.75 if i % 2 else 1.5) * math.sin(t), m * 0.006, sc)
        p.put(_disc(sx, sy, sr), sc)
    X = [-0.04 * W + 1.08 * W * i / 90 for i in range(91)]
    top = v(0.3, 0.4)
    last = None
    for i in range(n):
        y = H * (top + (1 - top) * i / n)
        f = _curve(rng, 3)
        amp = H * v(0.035, 0.07)
        L = [(x, y + f(x / W) * amp * 1.3) for x in X]
        P = _polys([L + [(W * 1.05, H * 1.1), (-W * 0.05, H * 1.1)]])
        c = seq[i]
        d = mix(c, "#FFFFFF" if luminance(c) < 0.45 else pal.bg if light and luminance(pal.bg) - luminance(c) > 0.25 else "#10182A", 0.38)
        p.put(P, c)
        kind = {"lines": "stripes", "grain": "grain", "scales": "scales"}.get(look) or ch([k for k in ("stripes", "dots", "scales", "zig", "plain", "grain", "dash") if k != last])
        last = kind
        st = m * v(0.016, 0.024)
        shift = lambda dy: [(x, y_ + dy) for x, y_ in L]
        if kind == "stripes":                                                 # the crest, echoed downwards
            from .core import smooth_open
            for q in range(1, 12 if look != "lines" else 16):
                p.doc.add("Art", Shape(smooth_open(shift(st * 1.25 * q)[::3]), stroke=d, width=st * (0.42 if look != "lines" else 0.3)))
        elif kind in ("dots", "dash"):
            R = []
            for q in range(1, 9):
                for j in range(0, 91 * 3):
                    t = (j + 0.5 * (q % 2)) / (91 * 3)
                    u = t * 90
                    a_ = min(89, int(u))
                    xx = L[a_][0] + (L[a_ + 1][0] - L[a_][0]) * (u - a_)
                    if j % max(1, round(st * 1.5 / (W * 1.08 / 273))):
                        continue
                    yy = L[a_][1] + (L[a_ + 1][1] - L[a_][1]) * (u - a_) + st * 1.4 * q
                    R.append(_ell(xx, yy, st * 0.32 * (1.6 if kind == "dash" else 1), st * 0.32 * (0.45 if kind == "dash" else 1), n=16))
            p.put(_clip(_union(_polys(R)), P, AND), d)
        elif kind == "scales":                                                # rows of round scales
            r = st * 1.9
            for q in range(0, 7):
                for j in range(int(W * 1.08 / (2 * r)) + 2):
                    x = -0.04 * W + (2 * j + q % 2) * r
                    a_ = min(90, max(0, int((x / W + 0.04) / 1.08 * 90)))
                    yy = L[a_][1] + r * (1.0 * q + 1.1)
                    for z, cc in ((1.0, d), (0.8, c), (0.5, d), (0.26, c)):
                        p.put(_clip(_disc(x, yy, r * z, 40), P, AND), cc)
        elif kind == "zig":
            from .core import smooth_open
            for q in range(1, 7):
                Z = [(x, y_ + st * 2.1 * q + (st * 0.55 if j % 2 else -st * 0.55)) for j, (x, y_) in enumerate(L[::2])]
                p.doc.add("Art", Shape(polygon(Z, closed=False), stroke=d, width=st * 0.4))
        elif kind == "grain":
            cell = m / 170
            h = H * (1 - top) / n * 1.7
            G = []
            for gx in range(int(W / cell) + 1):
                a_ = min(90, max(0, int(((gx + 0.5) * cell / W + 0.04) / 1.08 * 90)))
                y0 = L[a_][1]
                for gy in range(int(y0 / cell), int((y0 + h) / cell) + 1):
                    if 0.9 - ((gy + 0.5) * cell - y0) / h > level(gx, gy):
                        G.append((gx, gy))
            p.put(_clip(rects(G, cell), P, AND), d)
    return p.doc, _info("waves", "Patterned Layered Waves", ["waves", "wavy", "curves", "layers", "sun", "pattern"], ["fluid", "ocean", "sea", "folk art", "dynamic", "decorative"], seq, pal.bg)


# ---------------------------------------------------------------- landscapes
#       sky from the top, far to near, sun, dots of light
AIR = [(["#2B1B5A", "#B8478A", "#FF9A6A", "#FFD9A0"], ["#C86A8A", "#8A4A86", "#5A3274", "#331E52", "#1B1036"], "#FFF0C8"), (["#BFE6F2", "#EAF6F0", "#FFF3DA"], ["#A9CFD6", "#74AEB8", "#478894", "#28606E", "#123B48"], "#FFD27A"), (["#0B1030", "#1E2A66", "#4A4A9A"], ["#3A4488", "#2A3470", "#1C2456", "#11183E", "#080C24"], "#F4F0D8"),
       (["#FFE9C8", "#FFC48A", "#F78A5A"], ["#E8764A", "#C2503E", "#8F3540", "#5A2440", "#2E1430"], "#FFF8E4"), (["#D6EEDC", "#F2F7DA"], ["#A8D0A0", "#74B07E", "#46895F", "#275F4A", "#123A34"], "#FFDC6A"), (["#F9D3DE", "#FBE9E4"], ["#E2A2BC", "#BE7AA8", "#8C5A94", "#5A3F78", "#2E2450"], "#FFFFFF"), (["#0E2A3A", "#1F6A78", "#8AD0C0"], ["#4A9A98", "#2C7A80", "#195A66", "#0E3E4C", "#062430"], "#E8FFE8")]


def _pine(x, y, h, w=0.38, n=5):
    L = [(x, y - h)]
    for i in range(n):
        a, b = (i + 1) / n, w * h * (0.28 + 0.72 * (i + 1) / n) / 2
        L += [(x + b, y - h + h * 0.94 * a), (x + b * 0.42, y - h + h * 0.94 * a - h * 0.015)]
    R = L[1:]
    return [L[0]] + R[:-1] + [(x + h * 0.03, y - h * 0.06), (x + h * 0.03, y), (x - h * 0.03, y), (x - h * 0.03, y - h * 0.06)] + [(2 * x - a, b) for a, b in R[:-1][::-1]]


def _ridge(rng, W, y, amp, jag):
    P = [(-0.06 * W, y - amp * rng.uniform(0.1, 0.6)), (1.06 * W, y - amp * rng.uniform(0.1, 0.6))]
    k = amp
    first = True
    while len(P) < 90:
        Q = [P[0]]
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            t = rng.uniform(0.38, 0.62)
            Q += [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - (abs(k) * rng.uniform(0.5, 1.0) if first else rng.uniform(-1, 1) * k * 0.62)), (x1, y1)]
        P, first = Q, False
        k *= 0.55 if jag else 0.42
    return P


def landscape(rng, W, H, pal):
    from .backgrounds import _info
    v, ch = rng.uniform, rng.choice
    from . import params
    import random
    sky, L, sun = (random.Random(params.get().color_seed) if params.get().color_seed else rng).choice(AIR)
    p = Page(W, H, sky[-1], L[-1])
    m = p.m
    scene = ch(["pines", "pines", "lake", "peaks", "desert", "farm", "sea"])
    hz = H * {"lake": v(0.56, 0.64), "sea": v(0.5, 0.6)}.get(scene, 1.0)
    _sky(p, sky, 0, min(hz, H * 0.75))
    night = luminance(sky[0]) < 0.08
    if night or luminance(sky[0]) < 0.12:
        for _ in range(90):
            p.put(_disc(v(0, W), v(0, H * 0.5), m * v(0.0008, 0.0028), 10), "#FFFFFF")
    sx, sy, sr = W * v(0.22, 0.78), H * v(0.17, 0.3), m * v(0.07, 0.13)
    for q in range(12, 0, -1):                                                # light round it, fading
        t = q / 12
        _grad(p.doc, "Art", _clip(_disc(sx, sy, sr * (1 + 1.9 * t)), p.page, AND), (0, 0), (0, min(hz, H * 0.75)), _steps([mix(c, sun, 0.36 * (1 - t) ** 1.2) for c in sky], 40))      # the sky's own fade, warmed
    p.put(_disc(sx, sy, sr), sun)
    if night and rng.random() < 0.5:
        p.put(_clip(_disc(sx + sr * 0.45, sy - sr * 0.15, sr * 0.92), _disc(sx, sy, sr), AND), _ramp(sky, sy / (H * 0.75)))
    # clouds of long bars
    for _ in range(ch([0, 3, 4, 5])):
        x, y, w = v(0, W), v(0.08, 0.36) * H, m * v(0.12, 0.3)
        c = mix(_ramp(sky, y / (H * 0.75)), "#FFFFFF", 0.4)
        R = []
        for q in range(ch([2, 3, 4])):
            h = m * 0.013
            ox, ww = v(-0.4, 0.4) * w, w * v(0.5, 1.0)
            R.append([(px, py) for px, py in _ell(x + ox + ww / 2, y + q * h * 1.7, h, h, -math.pi / 2, math.pi / 2, 14) + _ell(x + ox - ww / 2, y + q * h * 1.7, h, h, math.pi / 2, 1.5 * math.pi, 14)])
        p.put(_union(_polys(R)), c)
    if rng.random() < 0.65:                                                   # birds
        x, y = v(0.2, 0.8) * W, v(0.12, 0.34) * H
        for _ in range(ch([4, 6, 8])):
            a, b, s = x + v(-0.12, 0.12) * W, y + v(-0.06, 0.06) * H, m * v(0.008, 0.017)
            p.put(_polys([[(a - 2 * s, b - s * 0.7), (a - s, b - s), (a, b), (a + s, b - s), (a + 2 * s, b - s * 0.7), (a + s, b - s * 0.62), (a, b + s * 0.4), (a - s, b - s * 0.62)]]), L[-1])

    def ground(R, c, mist=True):
        P = _polys([R + [(W * 1.08, H * 1.2), (-W * 0.08, H * 1.2)]])
        y0 = min(q[1] for q in R)
        P = _clip(P, p.page, AND)
        if P:
            _grad(p.doc, "Art", P, (0, y0), (0, y0 + H * 0.38), _steps([c, mix(c, sky[-1], 0.42 if mist else 0.0)], 22))
        return P

    def trees(R, c, hmin, hmax, gap):
        T = []
        x = -0.03 * W
        i = 0
        while x < 1.03 * W:
            while i < len(R) - 2 and R[i + 1][0] < x:
                i += 1
            (x0, y0), (x1, y1) = R[i], R[i + 1]
            y = y0 + (y1 - y0) * min(1, max(0, (x - x0) / ((x1 - x0) or 1)))
            h = v(hmin, hmax)
            T.append(_pine(x, y + h * 0.08, h, v(0.32, 0.46)))
            x += h * gap * v(0.5, 1.4)
        p.put(_union(_polys(T)), c)
    if scene == "pines":
        n = 5
        for i in range(n):
            t = i / (n - 1)
            R = _ridge(rng, W, H * (0.6 + 0.35 * t), H * (0.2 - 0.12 * t), i < 2)
            ground(R, L[i])
            if i >= 1:
                trees(R, L[i], m * (0.02 + 0.075 * t ** 1.5), m * (0.05 + 0.2 * t ** 1.4), 0.34)
    elif scene in ("peaks", "lake"):                                          # peaks with a lit and a dark side, and snow
        parts = []
        for i in range(3):
            y = (hz if scene == "lake" else H * (0.62 + 0.13 * i))
            k = ch([3, 4, 5]) + i
            c = L[i]
            for j in range(k):
                x, h, w = W * ((j + v(0.2, 0.8)) / k), H * v(0.2, 0.36) * (1 - 0.24 * i), W / k * v(0.8, 1.25)
                a, b, t = (x - w, y), (x + w, y), (x + v(-0.1, 0.1) * w, y - h)
                mid = [(t[0] + (0.1 if q % 2 else -0.08) * w * (q / 5) + 0.12 * w * q / 5, t[1] + h * q / 5) for q in range(6)]
                parts.append(([a, t, b], mix(c, "#FFFFFF", 0.14)))
                parts.append((mid + [b], shade(c, -0.2)))
                s = v(0.24, 0.36)
                l_ = (t[0] + (a[0] - t[0]) * s, t[1] + (a[1] - t[1]) * s)
                r_ = (t[0] + (b[0] - t[0]) * s, t[1] + (b[1] - t[1]) * s)
                zz = [(l_[0] + (r_[0] - l_[0]) * q / 6, l_[1] + (r_[1] - l_[1]) * q / 6 + (h * 0.055 if q % 2 else -h * 0.03)) for q in range(1, 6)]
                if i < 2:
                    parts.append(([t, l_] + zz + [r_], mix("#FFFFFF", sky[-1], 0.12 if not night else 0.35)))
            if scene == "peaks":
                R = _ridge(rng, W, y + H * 0.03, H * 0.05, False)
                parts.append((R + [(W * 1.08, H * 1.2), (-W * 0.08, H * 1.2)], mix(c, L[-1], 0.25)))
                if i >= 1:
                    parts.append(("trees", R, mix(c, L[-1], 0.25), i))
        for q in parts:
            if q[0] == "trees":
                trees(q[1], q[2], m * 0.03 * (1 + q[3] * 0.6), m * 0.06 * (1 + q[3] * 0.7), 0.4)
            else:
                p.put(_polys([q[0]]), q[1])
        if scene == "lake":                                                   # the same again, upside down and paler, crossed by light
            p.put(_polys([[(0, hz), (W, hz), (W, H), (0, H)]]), mix(L[1], sky[-1], 0.35))
            water = mix(L[1], sky[-1], 0.35)
            for q in parts:
                p.put(_clip(_polys([[(x, hz + (hz - y) * 0.86) for x, y in q[0]]]), _polys([[(0, hz), (W, hz), (W, H), (0, H)]]), AND), mix(q[1], water, 0.45))
            for _ in range(70):
                y = hz + (H - hz) * rng.random() ** 0.8
                w = m * v(0.02, 0.16) * (0.5 + (y - hz) / (H - hz))
                x = v(0, W)
                p.put(_polys([[(x - w, y), (x, y - m * 0.0022), (x + w, y), (x, y + m * 0.0022)]]), mix(water, "#FFFFFF", v(0.2, 0.55)))
            R = _ridge(rng, W, H * 1.02, H * 0.05, False)
            ground(R, L[-1], False)
            trees(R, L[-1], m * 0.12, m * 0.34, 0.5)
    elif scene == "desert":
        for i in range(3):                                                    # flat-topped rocks in layers
            y = H * (0.58 + 0.08 * i)
            c = L[i]
            for _ in range(ch([2, 3])):
                x, w, h = v(-0.05, 1.05) * W, W * v(0.08, 0.17), H * v(0.12, 0.27) * (1 - 0.2 * i)
                sh = [(x - w, y), (x - w * 0.86, y - h * 0.45), (x - w * 0.7, y - h * 0.5), (x - w * 0.62, y - h * 0.96), (x - w * 0.3, y - h), (x + w * 0.35, y - h * 0.97), (x + w * 0.62, y - h * 0.93), (x + w * 0.68, y - h * 0.48), (x + w * 0.9, y - h * 0.4), (x + w * 1.05, y)]
                S = _polys([sh])
                p.put(S, c)
                for q in range(1, 5):
                    b = [(x - w * 1.2, y - h * (0.2 * q)), (x + w * 1.2, y - h * (0.2 * q + v(-0.02, 0.02))), (x + w * 1.2, y - h * (0.2 * q + 0.06)), (x - w * 1.2, y - h * (0.2 * q + 0.06))]
                    p.put(_clip(_polys([b]), S, AND), mix(c, L[-1] if q % 2 else "#FFFFFF", 0.16))
                p.put(_clip(_polys([[(x + w * 0.15, y - h * 1.1), (x + w * 1.2, y - h * 1.1), (x + w * 1.2, y), (x + w * 0.32, y)]]), S, AND), shade(c, -0.16))
            R = _ridge(rng, W, y + H * 0.06, H * 0.05, False)
            ground(R, mix(L[i], L[i + 1], 0.5), False)
        for i, (n, s) in enumerate(((5, 0.09), (3, 0.24), (2, 0.42))):
            for _ in range(n):
                x, h = v(0, 1) * W, m * s * v(0.75, 1.15)
                y = H * (0.82 + 0.08 * i)
                w = h * 0.11
                bar = lambda x0, y0, x1, y1, r: _union(_polys([_ell(x0, y0, r, r, n=24), _ell(x1, y1, r, r, n=24), [(x0 - r * abs(y1 - y0) / (math.hypot(x1 - x0, y1 - y0) or 1), y0 - r * abs(x1 - x0) / (math.hypot(x1 - x0, y1 - y0) or 1)), (x0 + r * abs(y1 - y0) / (math.hypot(x1 - x0, y1 - y0) or 1), y0 + r * abs(x1 - x0) / (math.hypot(x1 - x0, y1 - y0) or 1)), (x1 + r * abs(y1 - y0) / (math.hypot(x1 - x0, y1 - y0) or 1), y1 + r * abs(x1 - x0) / (math.hypot(x1 - x0, y1 - y0) or 1)), (x1 - r * abs(y1 - y0) / (math.hypot(x1 - x0, y1 - y0) or 1), y1 - r * abs(x1 - x0) / (math.hypot(x1 - x0, y1 - y0) or 1))]]))
                C = bar(x, y, x, y - h, w)
                for e, z in ((-1, v(0.35, 0.5)), (1, v(0.45, 0.62))):
                    C += bar(x, y - h * z, x + e * h * 0.24, y - h * z, w * 0.72) + bar(x + e * h * 0.24, y - h * z, x + e * h * 0.24, y - h * (z + v(0.18, 0.3)), w * 0.72)
                p.put(_union(C), mix(L[3], L[4], 0.3 + 0.35 * i))
        R = _ridge(rng, W, H * 0.98, H * 0.07, False)
        ground(R, L[-1], False)
    elif scene == "farm":                                                     # striped fields over round hills
        for i in range(6):
            t = i / 5
            R = [(x, H * (0.5 + 0.47 * t) - H * 0.07 * (1 - 0.4 * t) * math.sin(TAU * (x / W) * q0 + ph)) for q0, ph in ((v(0.5, 1.1), v(0, 6)),) for x in [W * (-0.05 + 1.1 * j / 60) for j in range(61)]]
            c = L[min(4, i)] if i < 5 else L[4]
            P = ground(R, c, False)
            if i % 2 == 0 and P:                                              # rows running away over the hill
                fx, fy = v(0.1, 0.9) * W, min(q[1] for q in R) - H * 0.06
                S = []
                for j in range(-22, 23):
                    x0, x1 = fx + j * W * 0.022, fx + j * W * 0.12
                    S.append([(x0, fy), (x0 + W * 0.007, fy), (x1 + W * 0.05, fy + H * 0.55), (x1, fy + H * 0.55)])
                p.put(_clip(_union(_polys(S)), P, AND), mix(c, "#FFFFFF", 0.16))
            for _ in range(ch([2, 4, 6])):
                j = rng.randrange(4, 57)
                x, y = R[j]
                s = m * (0.012 + 0.05 * t) * v(0.8, 1.3)
                if rng.random() < 0.5:
                    p.put(_union(_polys([_pine(x, y + s * 0.3, s * 3, 0.42)])), mix(c, L[-1], 0.55))
                else:
                    p.box(x - s * 0.08, y - s, x + s * 0.08, y + s * 0.2, mix(c, L[-1], 0.7))
                    p.put(_disc(x, y - s * 1.3, s * 0.8), mix(c, L[-1], 0.5))
                    p.put(_disc(x - s * 0.22, y - s * 1.5, s * 0.45), mix(c, L[-1], 0.32))
            if i in (2, 3):
                x, y = R[rng.randrange(12, 50)]
                s = m * 0.032 * (1 + t)
                p.box(x - s, y - s, x + s, y + s * 0.3, "#FFF6E6")
                p.put(_polys([[(x - s * 1.25, y - s), (x, y - s * 1.9), (x + s * 1.25, y - s)]]), "#D8482E")
                p.box(x - s * 0.22, y - s * 0.55, x + s * 0.22, y + s * 0.3, L[-1])
                p.box(x + s * 0.45, y - s * 0.7, x + s * 0.75, y - s * 0.35, sun)
    else:                                                                     # the sea: light on the water, islands, a sail
        water = mix(L[1], sky[-1], 0.25)
        _grad(p.doc, "Art", _polys([[(0, hz), (W, hz), (W, H), (0, H)]]), (0, hz), (0, H), _steps([water, L[2], L[3]], 26))
        for i in range(30):                                                   # the sun's road, broken by waves
            t = i / 29
            y = hz + (H - hz) * (0.01 + 0.97 * t ** 1.4)
            for _ in range(2):
                w = sr * (0.5 + 1.7 * t) * v(0.3, 1.0)
                x = sx + v(-1, 1) * sr * (0.3 + 1.2 * t)
                h = m * (0.0016 + 0.006 * t)
                p.put(_polys([[(x - w, y), (x - w * 0.4, y - h), (x + w * 0.5, y - h * 0.8), (x + w, y), (x + w * 0.4, y + h), (x - w * 0.5, y + h * 0.8)]]), mix(_ramp([water, L[2], L[3]], t), sun, 0.7))
        for i in range(ch([2, 3])):
            x, w = v(0.02, 0.98) * W, W * v(0.08, 0.2)
            R = [(x - w + 2 * w * j / 14, hz - (math.sin(math.pi * j / 14) ** 0.8) * w * v(0.18, 0.36)) for j in range(15)]
            p.put(_polys([R + [(x + w, hz + m * 0.004), (x - w, hz + m * 0.004)]]), mix(L[1], L[2], v(0, 0.8)))
        for _ in range(ch([1, 2])):
            x, y, s = v(0.15, 0.85) * W, hz + (H - hz) * v(0.12, 0.3), m * v(0.035, 0.06)
            p.put(_polys([[(x - s * 0.9, y), (x + s * 0.9, y), (x + s * 0.6, y + s * 0.3), (x - s * 0.6, y + s * 0.3)]]), L[-1])
            p.put(_polys([[(x - s * 0.05, y - s * 0.1), (x - s * 0.05, y - s * 2.1), (x - s * 0.85, y - s * 0.1)]]), "#FFFFFF")
            p.put(_polys([[(x + s * 0.06, y - s * 0.1), (x + s * 0.06, y - s * 1.9), (x + s * 0.75, y - s * 0.1)]]), mix(sun, "#FFFFFF", 0.3))
        for i in range(3):
            f = _curve(rng, 3)
            R = [(x, H * (0.86 + 0.06 * i) + f(x / W) * H * 0.02) for x in [W * (-0.05 + 1.1 * j / 60) for j in range(61)]]
            p.put(_polys([[(x, y - m * 0.006) for x, y in R] + [(x, y + m * 0.004) for x, y in R[::-1]]]), mix(L[3], "#FFFFFF", 0.5))
            ground(R, mix(L[3], L[4], 0.3 + 0.3 * i), False)
    nm = {"pines": ("Misty Pine Forest", ["pine trees", "forest", "mist", "ridges"]), "lake": ("Mountain Lake Reflection", ["mountains", "lake", "reflection", "snow"]), "peaks": ("Snowy Mountain Peaks", ["mountains", "peaks", "snow", "forest"]), "desert": ("Desert Mesas With Cacti", ["desert", "cactus", "mesa", "canyon"]), "farm": ("Striped Farm Hills", ["countryside", "fields", "farmhouse", "hills"]), "sea": ("Sunset Sea With Sailboat", ["sea", "sunset", "sailboat", "islands"])}[scene]
    return p.doc, _info("landscape", f"{nm[0]} Landscape", nm[1] + ["landscape", "sun", "scenery"], ["nature", "outdoor", "travel", "adventure", "panorama"], L[1:4] + [sun], sky[-1])


# ---------------------------------------------------------------- paper cut
PAPER = {"sea": (["#0B2B5A", "#134A86", "#1F6FB0", "#3A9BC8", "#7CC8DA", "#C2E8E6", "#F6FBF6"], "#0A2148"), "forest": (["#F2E6B8", "#BFD8A0", "#86B67C", "#4F8F62", "#2B6A50", "#174A3E", "#0B2E2A"], "#FBF3D2"), "night": (["#F7E7B4", "#7C86C8", "#5662AC", "#3B478F", "#28316E", "#19204F", "#0D1232"], "#5A66B4"),
         "sunset": (["#FFE2A6", "#FFBE78", "#FF9066", "#E8606A", "#B63E70", "#7A2A68", "#451C52"], "#FFF0C8"), "space": (["#1A1140", "#2E1C66", "#4C2C92", "#7443B8", "#A264D2", "#CF95E6", "#F0D4F6"], "#0E0A2A"), "blush": (["#7A1F3C", "#A83456", "#CF5674", "#E98698", "#F5B4BA", "#FBDADA", "#FFF4F0"], "#5A142E"), "teal": (["#FFF4DC", "#F7D6A0", "#F0A868", "#D86E4E", "#2F8F8C", "#1C6670", "#0E3F4C"], "#FFFBEF")}


def paper_cut(rng, W, H, pal):
    from .modern import _info
    v, ch = rng.uniform, rng.choice
    from . import params
    import random
    scene = ch(["sea", "forest", "mountain", "city", "space", "balloons", "plain", "heart"])
    look = {"sea": ["sea"], "forest": ["forest", "night"], "mountain": ["sunset", "night", "teal"], "city": ["night", "sunset"], "space": ["space"], "balloons": ["teal", "sunset", "blush"], "plain": list(PAPER), "heart": ["blush"]}[scene]
    key = (random.Random(params.get().color_seed) if params.get().color_seed else rng).choice(look)
    C, deep = PAPER[key]
    p = Page(W, H, deep, C[-1])
    m = p.m
    n = ch([5, 6, 7])
    cols = C[-n:]
    hole = "heart" if scene == "heart" else ch(["blob", "blob", "round", "wave"]) if scene != "city" else ch(["blob", "round"])
    cx, cy = W * v(0.46, 0.54), H * v(0.47, 0.53)
    L_ = (-0.6 * m * 0.03, -m * 0.03)                                          # the light comes from above
    holes = []
    ph = [v(0, TAU) for _ in range(6)]
    for i in range(n):                                                        # 0 = the deepest, the smallest opening
        t = (i + 1) / n
        if hole == "wave":
            f, g = _curve(rng, 3), _curve(rng, 3)
            a, b = H * (0.40 - 0.37 * t), H * (0.62 + 0.35 * t)
            xs = [W * (-0.05 + 1.1 * j / 70) for j in range(71)]
            Q = [(x, a + f(x / W) * H * 0.045) for x in xs] + [(x, b + g(x / W) * H * 0.05) for x in xs[::-1]]
        else:
            rx, ry = W * (0.17 + 0.36 * t), H * (0.2 + 0.33 * t)
            if hole == "round":
                rx, ry = (m * (0.24 + 0.52 * t),) * 2
            Q = []
            for j in range(140):
                a = j * TAU / 140
                if hole == "heart":
                    s = 0.34 + 0.66 * t
                    hx, hy = 16 * math.sin(a) ** 3 / 17, -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17
                    Q.append((cx + hx * s * W * 0.52, cy + (hy + 0.05) * s * H * 0.5 * 1.05))
                    continue
                k = 1 if hole == "round" else 1 + 0.10 * math.sin(3 * a + ph[0] + i * 0.5) + 0.07 * math.sin(5 * a + ph[1] - i * 0.7) + 0.035 * math.sin(8 * a + ph[2] + i)
                Q.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
        holes.append(_union(_polys([Q])))

    def leaf(x, y, L, a, w):
        up = [(L * t, w * math.sin(math.pi * t) ** 0.8) for t in [q / 12 for q in range(13)]]
        P = up + [(q, -r) for q, r in up[::-1]]
        return [(x + q * math.cos(a) - r * math.sin(a), y + q * math.sin(a) + r * math.cos(a)) for q, r in P]

    def sprig(x, y, L, a, k=6):
        R = [leaf(x, y, L, a, L * 0.018)]
        for q in range(k):
            t = 0.22 + 0.7 * q / k
            for e in (-1, 1):
                R.append(leaf(x + L * t * math.cos(a), y + L * t * math.sin(a), L * 0.34 * (1.15 - 0.6 * t), a + e * 0.75, L * 0.06))
        R.append(leaf(x + L * 0.9 * math.cos(a), y + L * 0.9 * math.sin(a), L * 0.26, a, L * 0.05))
        return R
    layers = []
    for i in range(n):
        A = _clip(p.page, holes[i], SUB)
        R = []
        t = (i + 1) / n
        if hole != "wave" or scene != "plain":
            low = lambda x: max([q[1] / SC for r in _clip(holes[i], _polys([[(x - 1, 0), (x + 1, 0), (x + 1, H), (x - 1, H)]]), AND) for q in r] or [H])
            for _ in range(ch([3, 4, 5]) if scene in ("forest", "sea", "mountain", "balloons") else 0):
                x = W * v(0.06, 0.94)
                y = min(H * 1.02, low(x) + m * 0.02)
                s = m * v(0.1, 0.2) * (0.6 + 0.6 * t)
                if scene == "sea":                                            # weed that sways, and coral
                    if rng.random() < 0.55:
                        q0 = v(0, 6)
                        S = [(x + s * 0.1 * math.sin(3.4 * j / 12 * 1.7 + q0) * (j / 12), y - s * 1.35 * j / 12) for j in range(13)]
                        R.append([(a - s * 0.07 * (1 - j / 13), b) for j, (a, b) in enumerate(S)] + [(a + s * 0.07 * (1 - j / 13), b) for j, (a, b) in list(enumerate(S))[::-1]])
                    else:
                        for q in range(5):
                            a = -math.pi / 2 + (q - 2) * 0.42
                            R.append(leaf(x, y, s * v(0.7, 1.0), a, s * 0.06))
                            R.append(_ell(x + s * 0.85 * math.cos(a), y + s * 0.85 * math.sin(a), s * 0.075, s * 0.075, n=20))
                elif scene in ("mountain",) or (scene == "forest" and rng.random() < 0.5):
                    R.append(_pine(x, y, s * 1.5, v(0.36, 0.5)))
                else:
                    R += sprig(x, y, s * 1.2, -math.pi / 2 + v(-0.5, 0.5))
            if scene == "forest" and i >= n - 2:                              # branches hang in from the corners
                for x, a in ((0, v(0.2, 0.7)), (W, math.pi - v(0.2, 0.7))):
                    R += sprig(x, H * v(0.0, 0.2), m * v(0.25, 0.4), a, 7)
        if R:
            R = [r if pc.Orientation(r) else r[::-1] for r in _polys(R)]
            A = _clip(A, _clip(_union(R), p.page, AND), pc.CT_UNION)
        layers.append(A)
    # the deepest picture
    base = deep
    _sky(p, [deep, mix(deep, C[0], 0.6)])
    put = lambda P, c: p.put(_clip(P, holes[-1], AND), c)
    r0 = min(W, H) * 0.2
    if scene == "sea":
        for q in range(5):
            x = cx + (q - 2) * r0 * 0.55
            put(_polys([[(x - r0 * 0.05, 0), (x + r0 * 0.12, 0), (x + r0 * 0.5, H), (x - r0 * 0.1, H)]]), mix(deep, C[2], 0.4))
        for q in range(ch([3, 4, 5])):
            x, y, s, e = cx + v(-1.0, 1.0) * r0 * 1.1, cy + v(-0.6, 0.6) * r0, r0 * v(0.16, 0.34), ch([-1, 1])
            c = ch(["#FF8A4A", "#FFC83A", "#FF6A7A", "#7FE0E8"])
            B = [(s * 1.0 * math.cos(a), s * 0.52 * math.sin(a)) for a in [j * TAU / 40 for j in range(40)]]
            put(_union([r if pc.Orientation(r) else r[::-1] for r in _polys([[(x + e * a, y + b) for a, b in B], [(x - e * s * 0.8, y), (x - e * s * 1.55, y - s * 0.5), (x - e * s * 1.35, y), (x - e * s * 1.55, y + s * 0.5)], [(x - s * 0.3, y - s * 0.4), (x + e * s * -0.2, y - s * 0.85), (x + s * 0.35, y - s * 0.42)]])]), c)
            put(_polys([[(x + e * s * 0.1, y - s * 0.5), (x + e * s * 0.28, y - s * 0.48), (x + e * s * 0.28, y + s * 0.48), (x + e * s * 0.1, y + s * 0.5)]]), "#FFF6E6")
            put(_disc(x + e * s * 0.6, y - s * 0.1, s * 0.09), "#141432")
        for q in range(9):
            put(_disc(cx + v(-1, 1) * r0, cy + v(-1, 0.8) * r0, r0 * v(0.02, 0.05)), C[4])
    elif scene in ("forest", "mountain", "balloons", "heart", "city"):
        s = r0 * v(0.42, 0.6)
        x, y = cx + v(-0.4, 0.4) * r0, cy - r0 * v(0.2, 0.5)
        sun_ = C[0] if luminance(C[0]) > 0.6 else "#FFE9B0"
        for q in range(8, 0, -1):
            put(_disc(x, y, s * (1 + 0.16 * q)), mix(mix(deep, C[0], 0.3), sun_, 0.32 * (1 - q / 9)))
        if scene != "heart":
            put(_disc(x, y, s), sun_ if luminance(deep) < 0.6 else "#FFB04A")
        if scene == "mountain":
            for j, (dx, h, w) in enumerate(((-0.9, 0.9, 1.0), (0.75, 1.15, 1.1), (-0.1, 1.35, 1.2))):
                X_, Y_, h, w = cx + dx * r0, cy + r0 * 2.6, h * 1.65, w * 1.75
                put(_polys([[(X_ - w * r0, Y_), (X_, Y_ - h * r0 * 1.35), (X_ + w * r0, Y_)]]), C[2 + j])
                put(_polys([[(X_, Y_ - h * r0 * 1.35), (X_ + w * r0, Y_), (X_ + w * r0 * 0.2, Y_)]]), mix(C[2 + j], C[-1], 0.25))
                put(_polys([[(X_, Y_ - h * r0 * 1.35), (X_ - w * r0 * 0.24, Y_ - h * r0 * 1.35 * 0.76), (X_ - w * r0 * 0.08, Y_ - h * r0 * 1.35 * 0.82), (X_ + w * r0 * 0.04, Y_ - h * r0 * 1.35 * 0.74), (X_ + w * r0 * 0.24, Y_ - h * r0 * 1.35 * 0.76)]]), "#FFFFFF")
        elif scene == "forest":
            for j in range(9):
                X_ = cx + (j - 4) * r0 * 0.36 + v(-0.1, 0.1) * r0
                put(_polys([_pine(X_, cy + r0 * 1.25, r0 * v(0.8, 1.5), 0.42)]), C[2 + j % 2])
        elif scene == "city":
            x = cx - r0 * 1.9
            while x < cx + r0 * 1.9:
                w, h = r0 * v(0.2, 0.36), r0 * v(0.6, 1.9)
                c = C[ch([3, 4, 5])]
                b = cy + r0 * 1.7
                put(_polys([[(x, b - h), (x + w, b - h), (x + w, b), (x, b)]]), c)
                if rng.random() < 0.3:
                    put(_polys([[(x + w * 0.46, b - h - r0 * 0.25), (x + w * 0.54, b - h - r0 * 0.25), (x + w * 0.56, b - h), (x + w * 0.44, b - h)]]), c)
                for a in range(3):
                    for q in range(int(h / (r0 * 0.12))):
                        if rng.random() < 0.6:
                            put(_polys([[(x + w * (0.14 + 0.28 * a), b - h + r0 * (0.06 + 0.12 * q)), (x + w * (0.3 + 0.28 * a), b - h + r0 * (0.06 + 0.12 * q)), (x + w * (0.3 + 0.28 * a), b - h + r0 * (0.12 + 0.12 * q)), (x + w * (0.14 + 0.28 * a), b - h + r0 * (0.12 + 0.12 * q))]]), "#FFE29A")
                x += w * v(0.95, 1.2)
        elif scene == "balloons":
            for q in range(3):
                X_, Y_, s = cx + (q - 1) * r0 * 0.95, cy + v(-0.5, 0.3) * r0, r0 * v(0.34, 0.55)
                c1, c2 = rng.sample(["#E8503A", "#FFC23A", "#2F8F8C", "#F78AA0", "#FFF4DC", "#5A4FA8"], 2)
                B = [(math.cos(a) * s * (1 if math.sin(a) < 0 else 1 - 0.55 * math.sin(a) ** 2), math.sin(a) * s * (1 if math.sin(a) < 0 else 1.25)) for a in [j * TAU / 60 for j in range(60)]]
                O = _polys([[(X_ + a, Y_ + b) for a, b in B]])
                put(O, c1)
                for j in (-1, 0, 1):
                    put(_clip(_polys([[(X_ + j * s * 0.68 + math.cos(a) * s * 0.17, Y_ + math.sin(a) * s * 1.3) for a in [z * TAU / 40 for z in range(40)]]]), O, AND), c2)
                put(_polys([[(X_ - s * 0.17, Y_ + s * 1.45), (X_ + s * 0.17, Y_ + s * 1.45), (X_ + s * 0.13, Y_ + s * 1.72), (X_ - s * 0.13, Y_ + s * 1.72)]]), "#8A4A2A")
                for e in (-1, 1):
                    put(_polys([[(X_ + e * s * 0.3, Y_ + s * 1.08), (X_ + e * s * 0.33, Y_ + s * 1.08), (X_ + e * s * 0.15, Y_ + s * 1.46), (X_ + e * s * 0.12, Y_ + s * 1.46)]]), "#8A4A2A")
        else:
            for q in range(7):
                x, y, s = cx + v(-1.1, 1.1) * r0, cy + v(-0.9, 0.7) * r0, r0 * v(0.12, 0.3)
                put(_polys([[(x + 16 * math.sin(a) ** 3 / 17 * s, y - (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17 * s) for a in [j * TAU / 60 for j in range(60)]]]), ch(["#F5B4BA", "#FFFFFF", "#E98698", "#FFD27A"]))
    elif scene == "space":
        for _ in range(60):
            put(_disc(cx + v(-1.6, 1.6) * r0, cy + v(-1.2, 1.2) * r0, r0 * v(0.008, 0.022), 10), "#FFFFFF")
        s = r0 * v(0.5, 0.65)
        c = ch(["#FF9A5A", "#5FD8D0", "#FFD25A"])
        P = _disc(cx, cy, s)
        put(P, c)
        for q in (-0.55, -0.1, 0.35):
            put(_clip(_polys([[(cx - s, cy + s * q), (cx + s, cy + s * (q - 0.2)), (cx + s, cy + s * (q + 0.02)), (cx - s, cy + s * (q + 0.24))]]), P, AND), mix(c, "#FFFFFF", 0.35))
        put(_clip(_clip(P, _disc(cx - s * 0.35, cy - s * 0.35, s * 1.1), SUB), P, AND), shade(c, -0.3))
        ringA = [(cx + s * 1.9 * math.cos(a) * math.cos(-0.35) - s * 0.42 * math.sin(a) * math.sin(-0.35), cy + s * 1.9 * math.cos(a) * math.sin(-0.35) + s * 0.42 * math.sin(a) * math.cos(-0.35)) for a in [j * TAU / 90 for j in range(90)]]
        ringB = [(cx + (x - cx) * 0.76, cy + (y - cy) * 0.76) for x, y in ringA]
        G = _clip(_polys([ringA]), _polys([ringB]), SUB)
        back = _clip(P, _polys([[(cx - 3 * s, cy - 3 * s), (cx + 3 * s, cy - 3 * s), (cx + 3 * s, cy - 1.0 * s), (cx - 3 * s, cy + 1.05 * s)]]), AND)
        put(_clip(G, back, SUB), "#F0D4F6")
    # the sheets, from the deepest to the nearest, each with its shadow on the one below
    for i in range(n):
        c = cols[i]
        under = base if i == 0 else cols[i - 1]
        S = 7
        area = holes[i] if i == 0 else layers[i - 1]
        for q in range(S, 0, -1):
            sh = _off([[(x + int(-L_[0] * SC * q / S), y + int(-L_[1] * SC * q / S)) for x, y in r] for r in layers[i]], m * 0.004 * q / S, pc.JT_ROUND)
            g = _clip(sh, area, AND) if i else None
            if g:
                p.put(g, mix(under, "#000000", 0.05 + 0.2 * (1 - q / S)))
        p.put(layers[i], c)
        e = _clip(layers[i], [[(x, y + int(m * 0.0028 * SC)) for x, y in r] for r in layers[i]], SUB)      # the cut edge catches the light
        p.put(_clip(e, p.page, AND), mix(c, "#FFFFFF", 0.35))
    nm = {"sea": ("Underwater Sea", ["ocean", "fish", "coral", "underwater"]), "forest": ("Forest", ["forest", "pine trees", "leaves", "moon"]), "mountain": ("Mountain", ["mountains", "sun", "pine trees", "nature"]), "city": ("Night City", ["city", "skyline", "buildings", "windows"]), "space": ("Space", ["planet", "stars", "galaxy", "space"]), "balloons": ("Hot Air Balloon", ["hot air balloon", "sky", "travel", "leaves"]), "plain": ("Abstract", ["curves", "waves", "topographic", "abstract"]), "heart": ("Heart", ["heart", "love", "valentine", "romantic"])}[scene]
    full = f"Paper Cut {nm[0]} Scene With Deep Layers And Soft Shadows, 3D Papercraft Style Vector Illustration for Banners, Covers and Cards"
    return p.doc, _info("paper_cut", f"Paper Cut {nm[0]} Layers", full, [f"Paper Cut {nm[0]} Background", f"Layered Paper {nm[0]}", "Papercraft Layers"], f"A {nm[0].lower()} scene seen through layers of cut paper with soft shadows.", cols[:3], deep,
                        ["paper cut", "papercraft", "layers", "layered", "3d", "depth", "craft"] + nm[1], ["paper cut", "layered background"])


# ---------------------------------------------------------------- the sparkle of the thinking machines
def _spark4(x, y, r, pinch=0.1, ry=None, n=12):
    ry = ry or r
    P = []
    for q in range(4):
        a, b = q * math.pi / 2, (q + 1) * math.pi / 2
        A, B = (math.cos(a) * r, math.sin(a) * ry), (math.cos(b) * r, math.sin(b) * ry)
        P += [(x + (1 - t) ** 2 * A[0] + t * t * B[0] + 2 * t * (1 - t) * pinch * (A[0] + B[0]), y + (1 - t) ** 2 * A[1] + t * t * B[1] + 2 * t * (1 - t) * pinch * (A[1] + B[1])) for t in [i / n for i in range(n)]]
    return P


def ai_sparkle(rng, W, H, pal):
    from .news import _info
    v, ch = rng.uniform, rng.choice
    from . import params
    import random
    SETS = [("#0B0A1E", ["#7C3AED", "#EC4899", "#FFB86A"], "#3B82F6"), ("#07131F", ["#2563EB", "#22D3EE", "#C8FFE8"], "#A855F7"), ("#F6F3FF", ["#6D28D9", "#EC4899", "#FDBA74"], "#22B8E8"), ("#FFF6EC", ["#E8432E", "#FF8A3A", "#FFD25A"], "#7C3AED"), ("#101014", ["#FF4F8A", "#FFB03A", "#FFF3A8"], "#3FD8FF"), ("#EAF6FF", ["#1D4ED8", "#38BDF8", "#A7F3D0"], "#F472B6"), ("#3A1FD8", ["#FF6AC8", "#FFC46A", "#FFFFFF"], "#7AF0FF")]
    bg, C, c2 = (random.Random(params.get().color_seed) if params.get().color_seed else rng).choice(SETS)
    dark = luminance(bg) < 0.25
    ink = "#FFFFFF" if dark else mix(C[0], "#0B0A1E", 0.6)
    p = Page(W, H, bg, ink)
    m = p.m
    how = ch(["facet", "grain", "grain", "echo", "dots", "prompt", "prompt", "burst"])
    cx, cy = W * (0.5 if how in ("prompt", "echo") or W < H * 1.2 else ch([0.5, 0.5, 0.36, 0.64])), H * 0.5
    R = m * v(0.32, 0.4)

    def dust(n, far):
        for _ in range(n):
            x, y = v(0, W), v(0, H)
            if math.hypot(x - cx, y - cy) > far:
                p.put(_polys([_spark4(x, y, m * v(0.006, 0.026))]), ch(C[1:] + [c2]))

    def facets(x, y, r, cols, turned=0.0):
        """Four arms, each folded down the middle: the light falls on one side of every fold."""
        S = _spark4(0, 0, r, 0.1, None, 16)
        T = lambda a, b: (x + a * math.cos(turned) - b * math.sin(turned), y + a * math.sin(turned) + b * math.cos(turned))
        for q in range(8):
            i = q * 8
            Q = [(0, 0)] + [S[(i + j) % 64] for j in range(9)]
            t = (0.95, 0.35, 0.62, 0.12, 0.3, 0.75, 0.5, 1.0)[q]
            P = _polys([[T(a, b) for a, b in Q]])
            _grad(p.doc, "Art", _clip(P, p.page, AND), (x, y), T(*S[(i + 4) % 64]), _steps([mix(_ramp(cols, t), "#FFFFFF", 0.35), _ramp(cols, t * 0.8)], 14))
        p.put(_polys([[T(a * 0.985, b * 0.985) for a, b in _spark4(0, 0, r * 0.13, 0.1)]]), "#FFFFFF")
    if how == "facet":
        for q in range(26, 0, -1):
            p.put(_disc(cx, cy, R * (0.3 + 0.085 * q)), mix(bg, C[1], 0.36 * (1 - q / 27) ** 1.3))
        for q, (a, b, t) in enumerate(((1.35, 0.42, -0.35), (1.6, 0.5, -0.35), (1.35, 0.42, 0.6))[:ch([1, 2, 3])]):
            E = lambda k: [(cx + R * a * k * math.cos(z) * math.cos(t) - R * b * k * math.sin(z) * math.sin(t), cy + R * a * k * math.cos(z) * math.sin(t) + R * b * k * math.sin(z) * math.cos(t)) for z in [j * TAU / 120 for j in range(120)]]
            p.put(_clip(_polys([E(1.0)]), _polys([E(0.985)]), SUB), mix(bg, c2, 0.75))
            z = v(0, TAU)
            x, y = E(0.993)[int(z / TAU * 119)]
            p.put(_disc(x, y, m * 0.012), c2)
        facets(cx, cy, R, C)
        facets(cx + R * 0.95, cy - R * 0.72, R * 0.36, [c2, mix(c2, "#FFFFFF", 0.5), "#FFFFFF"])
        facets(cx - R * 0.9, cy + R * 0.7, R * 0.24, C[::-1])
        dust(26, R * 1.5)
    elif how in ("grain", "echo"):
        cell = m / ch([140, 180, 220])
        puff = wire._puff(lambda t: (abs(math.cos(t)) ** 0.46 + abs(math.sin(t)) ** 0.46) ** (-1 / 0.46), 0.26, 60, 320, 0.7)
        dk = mix(C[0], "#08061A", 0.72)
        if how == "grain":
            G = [(i, j) for j in range(int(H / cell) + 1) for i in range(int(W / cell) + 1) if 0.85 - math.hypot((i + 0.5) * cell - cx, (j + 0.5) * cell - cy) / (R * 2.1) > level(i, j)]
            p.put(rects(G, cell), mix(bg, C[1], 0.55))
        else:
            for q in range(16, 0, -1):
                k = 1.06 + 0.34 * q
                p.put(_off(_polys([_spark4(cx, cy, R * (0.9 + 0.16 * q), 0.1 + 0.012 * q)]), m * 0.012 * q, pc.JT_ROUND), (C + [c2, bg])[q % 5] if k else bg)
        spots = [(cx, cy, R * 1.25, 0.0)] + ([(cx + R * 1.12, cy - R * 0.72, R * 0.5, 0.3), (cx - R * 1.1, cy + R * 0.68, R * 0.36, -0.2)] if how == "grain" else [])
        for i, (x, y, r, a) in enumerate(spots):
            S = wire.scan(wire.Soft(puff, 0.0), wire.turn(a + v(-0.3, 0.3), v(0.05, 0.3), v(-0.15, 0.15)), (x - r, y - r, x + r, y + r), cell, 0.94)
            p.put(rects(list({(q + dx, w + dy) for q, w in S for dx in (-1, 0, 1) for dy in (-1, 0, 1)}), cell), dk)
            wire.grain(p.put, wire.lit(S), cell, [dk] + (C if i != 1 else [mix(c2, dk, 0.4), c2, "#FFFFFF"]), 1.1, 0.05)
        if how == "grain":
            dust(18, R * 1.6)
    elif how == "dots":                                                       # the star out of points of light
        n = ch([2600, 3600])
        S = _polys([_spark4(cx, cy, R * 1.15, 0.12)])
        inside = S[0]
        R1, R2 = [], []
        for i in range(n):
            q = math.sqrt((i + 0.5) / n) * R * 1.75
            a = i * 2.399963
            x, y = cx + q * math.cos(a), cy + q * math.sin(a)
            hit = pc.PointInPolygon((int(x * SC), int(y * SC)), inside)
            r = m * (0.0062 if hit else 0.0026 * max(0, 1.15 - q / (R * 1.75)))
            if r > m * 0.0004:
                (R1 if hit else R2).append((x, y, r))
        for x, y, r in R2:
            p.put(_disc(x, y, r, 12), mix(bg, C[1], 0.6))
        for x, y, r in R1:
            p.put(_disc(x, y, r, 14), _ramp(C, 0.5 + 0.5 * ((x - cx) + (y - cy)) / (R * 1.6)))
        facets(cx + R * 1.05, cy - R * 0.85, R * 0.26, [c2, mix(c2, "#FFFFFF", 0.5), "#FFFFFF"])
    elif how == "burst":                                                      # beams of colour out of it
        k = ch([24, 32, 40])
        for i in range(k):
            a0, a1 = i * TAU / k, (i + 0.55) * TAU / k
            far = R * (3.4 if i % 2 else 2.3) * v(0.75, 1.0)
            c = _ramp(C + [c2, C[0]], i / k)
            P = _polys([[(cx, cy), (cx + far * math.cos(a0), cy + far * math.sin(a0)), (cx + far * math.cos(a1), cy + far * math.sin(a1))]])
            am = (a0 + a1) / 2
            _grad(p.doc, "Art", _clip(P, p.page, AND), (cx + R * 0.5 * math.cos(am), cy + R * 0.5 * math.sin(am)), (cx + far * math.cos(am), cy + far * math.sin(am)), _steps([c, bg], 18))
        p.put(_polys([_spark4(cx, cy, R * 1.12, 0.1)]), bg)
        facets(cx, cy, R, C)
    else:                                                                     # a box to ask in
        for q in range(22, 0, -1):
            p.put(_polys([_ell(cx, cy, W * (0.12 + 0.022 * q), H * (0.1 + 0.022 * q), n=90)]), mix(bg, C[1], 0.3 * (1 - q / 23) ** 1.2))
        w, h = min(W * 0.78, m * 1.25), m * 0.2
        x0, y0 = cx - w / 2, cy - h / 2
        rr = lambda d, r: _polys([_ell(x0 + w + d - r, y0 - d + r, r, r, -math.pi / 2, 0, 24) + _ell(x0 + w + d - r, y0 + h + d - r, r, r, 0, math.pi / 2, 24) + _ell(x0 - d + r, y0 + h + d - r, r, r, math.pi / 2, math.pi, 24) + _ell(x0 - d + r, y0 - d + r, r, r, math.pi, 1.5 * math.pi, 24)])
        d = m * 0.009
        _grad(p.doc, "Art", rr(d, h / 2 + d), (x0, y0), (x0 + w, y0 + h), _steps(C + [c2], 40))
        p.put(rr(0, h / 2), "#FFFFFF" if not dark else mix(bg, "#FFFFFF", 0.07))
        facets(x0 + h * 0.52, cy, h * 0.3, C)
        t = ch(["ASK ANYTHING", "MAKE SOMETHING NEW", "WHAT IF", "DREAM IT UP", "START WITH AN IDEA"])
        th = p.fits(t, w - h * 2.0, h * 0.2)
        tw = p.text(t, x0 + h * 0.98, cy - th / 2, th, mix(ink, "#FFFFFF" if not dark else bg, 0.25))
        p.box(x0 + h * 0.98 + tw + th * 0.35, cy - th * 0.85, x0 + h * 0.98 + tw + th * 0.52, cy + th * 0.85, C[1])
        bx = x0 + w - h * 0.5
        _grad(p.doc, "Art", _disc(bx, cy, h * 0.34), (bx, cy - h * 0.34), (bx, cy + h * 0.34), _steps([C[1], C[0]], 16))
        s = h * 0.15
        p.put(_polys([[(bx, cy - s), (bx + s * 0.95, cy), (bx + s * 0.35, cy), (bx + s * 0.35, cy + s), (bx - s * 0.35, cy + s), (bx - s * 0.35, cy), (bx - s * 0.95, cy)]]), "#FFFFFF")
        for i in range(ch([5, 6, 7])):                                        # what comes out of it
            a = -math.pi / 2 + (i - 3) * 0.42
            q = m * v(0.27, 0.42)
            if abs(q * math.cos(a + math.pi / 2) * 0.95) < h * 0.9:
                q = h * 1.1 / max(0.3, abs(math.cos(a + math.pi / 2)) * 0.95)
            facets(cx + q * 1.7 * math.sin(a + math.pi / 2), cy - q * math.cos(a + math.pi / 2) * 0.95, m * v(0.035, 0.085), C if i % 2 else [c2, mix(c2, "#FFFFFF", 0.5), "#FFFFFF"])
        dust(24, m * 0.42)
    nm = {"facet": "Faceted Star With Orbits", "grain": "Dithered 3D Sparkle", "echo": "Dithered Sparkle With Echo Outlines", "dots": "Sparkle Made Of Dots", "prompt": "Prompt Box With Sparkles", "burst": "Sparkle With Color Beams"}[how]
    return p.doc, _info("ai_sparkle", f"AI {nm}, Generative AI Concept", ["sparkle", "four pointed star", "ai icon"] + (["prompt box", "search bar"] if how == "prompt" else ["glow"]),
                        ["generative ai", "ai assistant", "magic", "artificial intelligence", "sparkle icon", "chatbot", "smart features", "innovation", "modern"], C[:2] + [c2], bg)


# ---------------------------------------------------------------- flag hearts
def flag_heart(rng, W, H, pal, code=None):
    from .flags import _colours, _country_tags, _cover, _heart_path, _info, _light_edge, _pick, clip, info
    v, ch = rng.uniform, rng.choice
    code = code or _pick(rng)
    name = info(code)[0]
    nm = name.split(" (")[0]
    m = min(W, H)
    s = m * 0.8
    cx, cy = W / 2, H / 2
    hp = _heart_path(cx, cy, s)
    x0, y0, x1, y1 = hp.bbox()
    F = _cover(code, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
    cols = _colours(code)
    how = ch(["puffy", "puffy", "wave", "mosaic", "echo", "stitch"])
    if len(F) > 40 and how in ("puffy", "wave") or len(F) > 5 and how == "mosaic":
        how = ch(["echo", "stitch"])
    doc = Doc(W, H, "#FFFFFF")
    doc.layer("Flag")
    add = lambda P, c, **k: doc.add("Flag", Shape(P, fill=c, **k))
    lay = lambda region, f=None: [doc.add("Flag", Shape(sh.path, fill=f(sh.fill) if f and sh.fill else sh.fill, stroke=f(sh.stroke) if f and sh.stroke else sh.stroke, width=sh.width, evenodd=sh.evenodd)) for sh in clip([q.moved(0, 0) for q in F], region)]
    if how == "echo":
        n = 9
        ring_ = [c for c in cols if c.upper() not in ("#FFFFFF",)] or cols
        for i in range(n, 0, -1):
            add(_heart_path(cx, cy, s * (0.72 + 0.115 * i)), "#FFFFFF" if i % 2 else ring_[(i // 2) % len(ring_)])
        s *= 0.72
        hp = _heart_path(cx, cy, s)
        x0, y0, x1, y1 = hp.bbox()
        F = _cover(code, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
        add(_heart_path(cx, cy, s * 1.05), "#FFFFFF")
        lay(hp)
    elif how == "puffy":                                                      # blown up: darker towards the edge, a shine at the top
        for q in range(8, 0, -1):
            doc.add("Flag", Shape(_heart_path(cx + s * 0.014, cy + s * 0.035, s * (0.98 + 0.012 * q)), fill=mix("#FFFFFF", "#8A90A0", 0.05 * (9 - q))))
        n = 34
        for i in range(n):
            t = i / (n - 1)
            k = 1 - 0.5 * t ** 1.2
            d = 0.34 * (1 - t) ** 1.7
            lay(_heart_path(cx - s * 0.045 * t, cy - s * 0.04 * t, s * k), lambda c, d=d, t=t: mix(c, "#0A0A1E", d) if d > 0.004 else c)
        for e, (px, py, rx, ry, a) in enumerate(((-0.27, -0.2, 0.085, 0.036, -0.62), (-0.375, -0.09, 0.02, 0.02, 0), (0.22, -0.235, 0.05, 0.018, 0.2))):
            add(polygon([(cx + px * s + rx * s * math.cos(z) * math.cos(a) - ry * s * math.sin(z) * math.sin(a), cy + py * s + rx * s * math.cos(z) * math.sin(a) + ry * s * math.sin(z) * math.cos(a)) for z in [j * TAU / 50 for j in range(50)]]), "#FFFFFF")
    elif how == "wave":                                                       # cloth: folds run through it
        add(_heart_path(cx + s * 0.02, cy + s * 0.035, s), "#D9DCE3")
        n, ph = 44, v(0, TAU)
        for i in range(n):
            x = x0 + (x1 - x0) * i / n
            z = math.sin(TAU * 1.6 * i / n + ph)
            reg = [q for q in clip([Shape(hp, fill="#000000")], polygon([(x, y0 - 9), (x1 + 9, y0 - 9), (x1 + 9, y1 + 9), (x, y1 + 9)]))]
            for r in reg:
                lay(r.path, lambda c, z=z: mix(c, "#FFFFFF", 0.32 * z) if z > 0 else mix(c, "#0A0A1E", -0.34 * z))
    elif how == "mosaic":                                                     # of many small hearts
        small = s * ch([0.075, 0.095, 0.12])
        nrow = int((y1 - y0) / (small * 0.95)) + 2
        for j in range(nrow):
            for i in range(int((x1 - x0) / (small * 1.05)) + 2):
                x, y = x0 + (i + 0.5 * (j % 2)) * small * 1.05, y0 + (j + 0.4) * small * 0.95
                if all(pc.PointInPolygon((int((x + dx) * 100), int((y + dy) * 100)), [(int(a * 100), int(b * 100)) for a, b in _heart_pts(cx, cy, s)]) for dx, dy in ((0, 0), (small * 0.33, 0), (-small * 0.33, 0), (0, small * 0.33))):
                    h = _heart_path(x, y, small * 0.94)
                    lay(h)
                    if _light_edge(code):
                        doc.add("Flag", Shape(h, stroke="#CBD0D8", width=small * 0.03))
    else:                                                                     # a cloth patch sewn on
        base = _polys([_heart_pts(cx, cy, s * 0.96, 300)])
        ring_ = lambda d: [[(x / SC, y / SC) for x, y in r] for r in _off(base, s * d, pc.JT_ROUND)]
        put = lambda R, c, dx=0.0, dy=0.0: [add(polygon([(x + dx, y + dy) for x, y in r]), c) for r in R]
        put(ring_(0.062), "#D5D9E0", s * 0.012, s * 0.025)
        main = max(cols, key=lambda c: 1 - luminance(c))
        put(ring_(0.062), main)
        put(ring_(0.008), "#FFFFFF")
        lay(_heart_path(cx, cy, s * 0.96))
        P = ring_(0.035)[0]
        L = [0.0]
        for a, b in zip(P, P[1:] + P[:1]):
            L.append(L[-1] + math.dist(a, b))
        k = int(L[-1] / (s * 0.034))
        j = 0
        for q in range(k):
            E = []
            for t in (q / k * L[-1], (q + 0.55) / k * L[-1]):
                while L[j + 1] < t:
                    j += 1
                f = (t - L[j]) / (L[j + 1] - L[j] or 1)
                a, b = P[j], P[(j + 1) % len(P)]
                E.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            doc.add("Flag", Shape(polygon(E, closed=False), stroke="#FFFFFF" if luminance(main) < 0.6 else "#20242E", width=s * 0.009, cap="round"))
    if _light_edge(code) and how in ("puffy", "wave", "echo"):
        doc.add("Flag", Shape(hp, stroke="#C9CDD2", width=s * 0.004))
    word = {"puffy": "Glossy 3D Heart", "wave": "Waving Cloth Heart", "mosaic": "Heart Made Of Small Hearts", "echo": "Heart With Echo Outlines", "stitch": "Stitched Heart Patch"}[how]
    title = ch([f"{word} With the Flag of {name}, Love {nm} Patriotic Vector Icon", f"I Love {nm}, {word} in {nm} Flag Colors Vector Illustration", f"{nm} Flag {word}, Patriotic Love Symbol Isolated on White"])
    return doc, _info("flag_heart", f"{nm} flag heart", ["heart", "flag"], _country_tags(code) + ["heart", "love", "pride", "support", "fan"] + word.lower().split()[:2], cols, title, [f"{nm} Flag Heart", f"Love {nm}"], f"{word} with the flag of {name}.")


def _heart_pts(cx, cy, s, n=120):
    return [(cx + 16 * math.sin(t) ** 3 * s / 34, cy + (-(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + 1.5) * s / 34) for t in [math.tau * i / n for i in range(n)]]


# ---------------------------------------------------------------- folded paper: every facet has its own light
FOLD = {
    "crane": [([(-0.1, 0.12), (0.3, 0.1), (-0.5, -0.92)], -0.22), ([(0.1, 0.32), (0.86, -0.52), (0.28, 0.42)], 0.1), ([(0.86, -0.52), (1.12, -0.26), (0.78, -0.4)], -0.12), ([(-0.12, 0.3), (-1.05, -0.42), (-0.28, 0.42)], 0.16), ([(-0.12, 0.3), (-1.05, -0.42), (-0.2, 0.36)], -0.1), ([(-0.32, 0.2), (0.0, 0.2), (0.0, 0.62)], 0.05), ([(0.34, 0.2), (0.0, 0.2), (0.0, 0.62)], -0.16), ([(-0.32, 0.2), (0.02, 0.22), (0.12, -1.0)], 0.3), ([(0.34, 0.2), (0.02, 0.22), (0.12, -1.0)], 0.06)],
    "fox": [([(0.3, 0.96), (1.08, 0.3), (0.98, 0.96)], -0.05), ([(1.08, 0.3), (0.98, 0.96), (0.86, 0.72), (0.9, 0.46)], "w"), ([(-0.36, 0.0), (0.34, 0.0), (0.0, 0.52)], 0.12), ([(-0.36, 0.0), (0.0, 0.52), (-0.3, 0.96)], -0.12), ([(0.34, 0.0), (0.0, 0.52), (0.46, 0.96)], -0.24), ([(0.0, 0.52), (-0.3, 0.96), (0.46, 0.96)], 0.04), ([(-0.6, -1.0), (-0.12, -0.6), (-0.56, -0.46)], 0.14), ([(-0.52, -0.84), (-0.24, -0.6), (-0.5, -0.52)], "k"), ([(0.6, -1.0), (0.12, -0.6), (0.56, -0.46)], -0.1), ([(0.52, -0.84), (0.24, -0.6), (0.5, -0.52)], "k"), ([(-0.12, -0.6), (0.12, -0.6), (0.0, 0.08)], 0.2), ([(-0.12, -0.6), (-0.56, -0.46), (0.0, 0.08)], 0.06), ([(0.12, -0.6), (0.56, -0.46), (0.0, 0.08)], -0.08), ([(-0.56, -0.46), (-0.34, -0.12), (0.0, 0.08)], "w"), ([(0.56, -0.46), (0.34, -0.12), (0.0, 0.08)], "g"), ([(-0.07, 0.0), (0.07, 0.0), (0.0, 0.1)], "k"), ([(-0.3, -0.38), (-0.16, -0.32), (-0.24, -0.28)], "k"), ([(0.3, -0.38), (0.16, -0.32), (0.24, -0.28)], "k")],
    "boat": [([(-0.5, 0.18), (0.0, -0.82), (0.0, 0.18)], 0.25), ([(0.5, 0.18), (0.0, -0.82), (0.0, 0.18)], -0.02), ([(-1.05, 0.02), (1.05, 0.02), (0.0, 0.3)], -0.26), ([(-1.05, 0.02), (0.0, 0.3), (-0.58, 0.72)], 0.14), ([(1.05, 0.02), (0.0, 0.3), (0.58, 0.72)], -0.1), ([(0.0, 0.3), (-0.58, 0.72), (0.58, 0.72)], 0.04)],
    "butterfly": [q for s in (-1, 1) for q in (([(0.0, -0.1), (s * 0.3, -0.92), (s * 1.05, -0.72)], 0.22 - 0.1 * (s > 0)), ([(0.0, -0.1), (s * 1.05, -0.72), (s * 0.92, 0.04)], -0.04 - 0.1 * (s > 0)), ([(0.0, -0.1), (s * 0.92, 0.04), (s * 0.4, 0.14)], -0.24), ([(0.0, 0.0), (s * 0.4, 0.14), (s * 0.8, 0.5)], 0.14 - 0.1 * (s > 0)), ([(0.0, 0.0), (s * 0.8, 0.5), (s * 0.42, 0.88)], -0.1), ([(0.0, 0.0), (s * 0.42, 0.88), (s * 0.06, 0.5)], 0.05))] + [([(-0.06, -0.3), (0.06, -0.3), (0.0, 0.66)], "k")],
    "heart": [([(0.0, -0.42), (-0.32, -0.8), (-0.74, -0.8)], 0.16), ([(0.0, -0.42), (-0.74, -0.8), (-1.0, -0.5)], 0.3), ([(0.0, -0.42), (-1.0, -0.5), (-0.98, -0.12)], 0.1), ([(0.0, -0.42), (-0.98, -0.12), (0.0, 0.9)], -0.02), ([(0.0, -0.42), (0.32, -0.8), (0.74, -0.8)], -0.04), ([(0.0, -0.42), (0.74, -0.8), (1.0, -0.5)], 0.08), ([(0.0, -0.42), (1.0, -0.5), (0.98, -0.12)], -0.14), ([(0.0, -0.42), (0.98, -0.12), (0.0, 0.9)], -0.24)],
    "swan": [([(-0.95, 0.0), (-0.2, 0.18), (-0.55, 0.62)], -0.12), ([(-0.95, 0.0), (-0.62, -0.36), (-0.2, 0.18)], 0.2), ([(-0.62, -0.36), (0.1, -0.12), (-0.2, 0.18)], 0.08), ([(-0.2, 0.18), (0.1, -0.12), (0.55, 0.3)], -0.05), ([(-0.55, 0.62), (-0.2, 0.18), (0.55, 0.3), (0.32, 0.64)], -0.2), ([(0.55, 0.3), (0.32, 0.64), (0.3, 0.24)], 0.02), ([(0.3, 0.3), (0.55, 0.3), (0.72, -0.62)], 0.24), ([(0.3, 0.3), (0.72, -0.62), (0.5, -0.5)], 0.06), ([(0.72, -0.62), (0.5, -0.5), (0.56, -0.86)], 0.28), ([(0.56, -0.86), (0.72, -0.62), (0.86, -0.74)], 0.08), ([(0.78, -0.76), (0.72, -0.62), (1.06, -0.6)], "o"), ([(0.63, -0.75), (0.69, -0.73), (0.65, -0.69)], "k")],
    "fish": [([(-0.95, 0.0), (-0.2, -0.5), (-0.1, 0.0)], 0.22), ([(-0.95, 0.0), (-0.2, 0.5), (-0.1, 0.0)], -0.05), ([(-0.2, -0.5), (0.5, 0.0), (-0.1, 0.0)], 0.08), ([(-0.2, 0.5), (0.5, 0.0), (-0.1, 0.0)], -0.2), ([(-0.2, -0.5), (0.3, -0.85), (0.16, -0.24)], -0.08), ([(-0.12, 0.44), (0.24, 0.74), (0.16, 0.24)], -0.26), ([(0.5, 0.0), (1.05, -0.5), (0.8, 0.0)], 0.16), ([(0.5, 0.0), (1.05, 0.5), (0.8, 0.0)], -0.12), ([(-0.66, -0.1), (-0.56, -0.17), (-0.56, -0.05)], "k")],
    "cat": [([(-0.78, -0.95), (-0.24, -0.5), (-0.72, -0.24)], 0.16), ([(0.78, -0.95), (0.24, -0.5), (0.72, -0.24)], -0.08), ([(-0.66, -0.72), (-0.38, -0.5), (-0.63, -0.36)], "p"), ([(0.66, -0.72), (0.38, -0.5), (0.63, -0.36)], "p"), ([(-0.24, -0.5), (0.24, -0.5), (0.0, 0.1)], 0.22), ([(-0.24, -0.5), (-0.72, -0.24), (0.0, 0.1)], 0.08), ([(0.24, -0.5), (0.72, -0.24), (0.0, 0.1)], -0.06), ([(-0.72, -0.24), (-0.66, 0.36), (0.0, 0.1)], -0.04), ([(0.72, -0.24), (0.66, 0.36), (0.0, 0.1)], -0.2), ([(-0.66, 0.36), (0.0, 0.1), (0.0, 0.72)], 0.12), ([(0.66, 0.36), (0.0, 0.1), (0.0, 0.72)], -0.1), ([(-0.1, 0.12), (0.1, 0.12), (0.0, 0.24)], "p"), ([(-0.44, -0.1), (-0.22, 0.0), (-0.38, 0.06)], "k"), ([(0.44, -0.1), (0.22, 0.0), (0.38, 0.06)], "k")],
    "plane": [([(1.05, -0.62), (-0.95, -0.2), (-0.22, 0.12)], 0.26), ([(1.05, -0.62), (-0.22, 0.12), (-0.12, 0.62)], -0.24), ([(1.05, -0.62), (-0.12, 0.62), (0.08, 0.28)], -0.06), ([(1.05, -0.62), (0.08, 0.28), (0.6, 0.56)], 0.1)],
    "penguin": [([(0.0, -0.98), (-0.38, -0.66), (-0.12, -0.42)], 0.1), ([(0.0, -0.98), (0.38, -0.66), (0.12, -0.42)], -0.08), ([(-0.38, -0.66), (-0.56, 0.3), (-0.3, 0.86)], 0.04), ([(0.38, -0.66), (0.56, 0.3), (0.3, 0.86)], -0.18), ([(-0.38, -0.66), (-0.12, -0.42), (-0.3, 0.86)], 0.16), ([(0.38, -0.66), (0.12, -0.42), (0.3, 0.86)], -0.04), ([(-0.12, -0.42), (0.12, -0.42), (0.0, 0.1)], "w"), ([(-0.12, -0.42), (0.0, 0.1), (-0.3, 0.86)], "w"), ([(0.12, -0.42), (0.0, 0.1), (0.3, 0.86)], "g"), ([(0.0, 0.1), (-0.3, 0.86), (0.3, 0.86)], "w"), ([(-0.44, -0.3), (-0.86, 0.3), (-0.54, 0.24)], -0.1), ([(0.44, -0.3), (0.86, 0.3), (0.54, 0.24)], -0.26), ([(-0.1, -0.6), (0.1, -0.6), (0.0, -0.4)], "o"), ([(-0.3, 0.86), (-0.44, 0.98), (-0.04, 0.9)], "o"), ([(0.3, 0.86), (0.44, 0.98), (0.04, 0.9)], "o"), ([(-0.17, -0.72), (-0.09, -0.72), (-0.13, -0.66)], "l"), ([(0.17, -0.72), (0.09, -0.72), (0.13, -0.66)], "l")]}


def origami(rng, W, H, pal):
    from .modern import _info
    v, ch = rng.uniform, rng.choice
    from . import params
    import random
    G = [("#F3E9DC", ["#E4572E", "#F2A541", "#2E86AB", "#76B041", "#8F4FA8"]), ("#1D2A44", ["#FF8A5B", "#FFD166", "#4ECDC4", "#EF6F9A", "#9AA8FF"]), ("#DDEFF0", ["#F26A4B", "#2A7F9E", "#F2C14E", "#D9508A", "#3FA07A"]), ("#FBDDD3", ["#C8375A", "#F28C38", "#1F6F78", "#7A4EA8", "#3B7DD8"]), ("#24463F", ["#F6BD60", "#F28482", "#84D8C0", "#F7EDE2", "#F5A35C"]), ("#ECE6F7", ["#6C4AB6", "#E85D75", "#2FA8A0", "#F2A93B", "#3E7CB1"])]
    bg, C = (random.Random(params.get().color_seed) if params.get().color_seed else rng).choice(G)
    dark = luminance(bg) < 0.25
    p = Page(W, H, bg, "#1C1C28")
    m = p.m
    SP = {"w": "#FFFFFF", "g": "#DDE0E8", "k": "#1F1F2B", "o": "#F28C28", "p": "#F7A6B4", "l": "#FFFFFF"}

    def model(k, x, y, s, c, flip=1, a=0.0):
        T = lambda q: (x + s * (flip * q[0] * math.cos(a) - q[1] * math.sin(a)), y + s * (flip * q[0] * math.sin(a) + q[1] * math.cos(a)))
        allp = [T(q) for F, _t in FOLD[k] for q in F]
        yb = max(q[1] for q in allp)
        if k not in ("crane", "butterfly", "plane", "heart", "fish"):
            p.put(_polys([_ell(x + s * 0.1, yb - s * 0.01, s * 0.85, s * 0.075, n=60)]), mix(bg, "#000000", 0.14 if not dark else 0.3))
        else:                                                                 # hanging in the air: its shadow on the wall
            S = _union([r if pc.Orientation(r) else r[::-1] for r in _polys([[(a_ + s * 0.07, b_ + s * 0.1) for a_, b_ in [T(q) for q in F]] for F, _t in FOLD[k]])])
            p.put(S, mix(bg, "#000000", 0.1 if not dark else 0.25))
        for F, t in FOLD[k]:
            Q = [T(q) for q in F]
            col = SP[t] if isinstance(t, str) else mix(c, "#FFFFFF", t * 1.5) if t > 0 else mix(c, "#14142A", -t * 1.35)
            P = _off(_polys([Q]), m * 0.0006)
            i = max(range(len(Q)), key=lambda j: math.dist(Q[j], Q[0]))
            _grad(p.doc, "Art", _clip([r if pc.Orientation(r) else r[::-1] for r in P], p.page, AND), Q[0], Q[i], _steps([mix(col, "#FFFFFF", 0.07), mix(col, "#14142A", 0.07)], 8)) if not isinstance(t, str) or t in "wg" else p.put(P, col)

    def creases(step, c):
        """The folds of an opened sheet, over the whole page."""
        w = m * 0.0016
        nx, ny = int(W / step) + 2, int(H / step) + 2
        for j in range(ny):
            for i in range(nx):
                x, y = i * step, j * step
                k = (i + j) % 2
                p.line(x, y, x + step, y, w, c)
                p.line(x, y, x, y + step, w, c)
                p.line(x + (0 if k else step), y, x + (step if k else 0), y + step, w, c)
                p.line(x + step / 2, y + step / 2, x + (step if k else 0), y, w, c)
                p.line(x + step / 2, y + step / 2, x + (0 if k else step), y + step, w, c)
    soft = mix(bg, "#FFFFFF" if dark else "#000000", 0.07)
    how = ch(["one", "one", "grid", "grid", "flock", "mobile"])
    ground = ch(["creases", "disc", "facets", "plain"]) if how != "grid" else "plain"
    if ground == "creases":
        creases(m * v(0.16, 0.24), soft)
    elif ground == "facets":                                                  # a wall of large folds
        st = m * 0.22
        for j in range(-1, int(H / st) + 2):
            for i in range(-1, int(W / st) + 2):
                q = [(i * st + (j % 2) * st / 2, j * st), ((i + 1) * st + (j % 2) * st / 2, j * st), ((i + 0.5) * st + (j % 2) * st / 2, (j + 1) * st)]
                p.put(_polys([q]), mix(bg, "#FFFFFF" if rng.random() < 0.5 else "#000000", v(0.01, 0.06)))
    elif ground == "disc":
        p.put(_disc(W / 2, H * 0.48, m * 0.42), mix(bg, C[1], 0.3))
    names = list(FOLD)
    if how == "one":
        k = ch(names)
        model(k, W / 2, H * 0.52, m * v(0.36, 0.42), C[0], ch([-1, 1]), v(-0.06, 0.06))
        if k in ("crane", "plane", "butterfly", "fish"):
            for i in range(4):
                a = v(0, TAU)
                model(k, W / 2 + math.cos(a) * W * 0.4, H / 2 + math.sin(a) * H * 0.38, m * v(0.06, 0.1), C[1 + i], ch([-1, 1]), v(-0.4, 0.4))
        what = [k]
    elif how == "grid":
        nx, ny = ch([(3, 2), (4, 3), (5, 3)]) if W > H * 1.2 else ch([(2, 3), (3, 4)]) if H > W * 1.2 else ch([(3, 3), (2, 2)])
        what = []
        bag = []
        cw, chh = W / nx, H / ny
        for j in range(ny):
            for i in range(nx):
                bag = bag or rng.sample(names, len(names))
                k = bag.pop()
                what.append(k)
                q = (i + j * 2) % 5
                tile = mix(bg, C[q], 0.32)
                p.box(i * cw, j * chh, (i + 1) * cw + 0.5, (j + 1) * chh + 0.5, tile)
                keep = bg
                bg = tile
                model(k, (i + 0.5) * cw, (j + 0.5) * chh, min(cw, chh) * 0.36, C[(q + ch([1, 2, 3])) % 5], ch([-1, 1]))
                bg = keep
    elif how == "flock":
        k = ch(["crane", "crane", "plane", "butterfly", "boat", "fish"])
        what = [k]
        D = []
        for _ in range(500):
            s = m * v(0.07, 0.17)
            x, y = v(0, W), v(0, H)
            if all(math.hypot(x - a, y - b) > (s + t) * 1.12 for a, b, t in D):
                D.append((x, y, s))
        f = ch([-1, 1])
        for i, (x, y, s) in enumerate(sorted(D, key=lambda q: q[2])):
            model(k, x, y, s, C[i % 5], f, v(-0.25, 0.25))
    else:                                                                     # hung on threads
        k0 = ch(["crane", "heart", "butterfly", "mix"])
        what = [k0 if k0 != "mix" else "crane"]
        n = ch([5, 6, 7]) if W > H else 4
        for i in range(n):
            x = W * (i + 0.5) / n
            ys = [H * v(0.2, 0.34), H * v(0.5, 0.62), H * v(0.78, 0.88)][:ch([2, 3])]
            p.line(x, 0, x, ys[-1], m * 0.002, mix(bg, "#FFFFFF" if dark else "#000000", 0.35))
            for j, y in enumerate(ys):
                model(k0 if k0 != "mix" else ch(["crane", "heart", "butterfly", "fish"]), x, y, min(W / n * 0.42, H * 0.12), C[(i + j) % 5], ch([-1, 1]))
    nm = {"crane": "Crane", "plane": "Paper Plane"}.get(what[0], what[0].title())
    many = len(set(what)) > 1
    subj = "Origami Animals Collection" if many else f"Origami {nm}"
    full = f"{subj}, Folded Paper {'Figures' if many else nm} With Light And Shadow On Every Fold, Japanese Paper Craft Vector Illustration"
    return p.doc, _info("origami", subj, full, [subj, f"Folded Paper {nm}", "Japanese Paper Craft"], "Folded paper figures, every fold with its own light.", C[:3], bg, ["origami", "paper craft", "folded paper", "geometric", "low poly", "japanese", "polygon"] + sorted(set(what)), ["origami", "paper"])


# ---------------------------------------------------------------- falling dominoes in space
def domino_run(rng, W, H):
    v, ch = rng.uniform, rng.choice
    G = [("#F4EFE4", ["#FFFFFF"], "#1B1B22"), ("#1F2A44", ["#FFFFFF"], "#C8203A"), ("#FFD23A", ["#17171C"], "#FFFFFF"), ("#F6F2FF", ["#E8433A", "#F28A2E", "#F2C82E", "#4FAE5A", "#2F86D8", "#7A4FC8"], "#FFFFFF"), ("#15151C", ["#FF4F8A", "#FF8A3A", "#FFD83A", "#4FE0A0", "#3FA8FF", "#A86AF0"], "#FFFFFF"), ("#0F5A48", ["#FFF6E4"], "#0F3A30"), ("#FFC9D2", ["#C8203A", "#E8506A", "#F58A9A"], "#FFF4F0")]
    bg, C, pip = ch(G)
    p = Page(W, H, bg, "#101018")
    m = p.m
    path = ch(["s", "spiral", "spiral", "ring", "heart", "rows", "arc"])
    w, h, d, gap = 1.0, 2.0, 0.4, 1.12
    HT = lambda t: TAU * (0.03 + 0.94 * t) + math.pi
    raw = {"s": lambda t: (13 * t - 6.5, 4.2 * math.sin(TAU * 1.05 * t + 0.2)), "arc": lambda t: (6.4 * math.cos(math.pi * (1.15 - 1.3 * t)), 5.2 * math.sin(math.pi * (1.15 - 1.3 * t))), "spiral": lambda t: ((1.9 + 4.4 * t) * math.cos(TAU * 1.55 * t + 0.6), (1.9 + 4.4 * t) * math.sin(TAU * 1.55 * t + 0.6)), "ring": lambda t: (4.2 * math.cos(TAU * 0.95 * t), 4.2 * math.sin(TAU * 0.95 * t)),
           "heart": lambda t: (16 * math.sin(HT(t)) ** 3 * 0.37, -(13 * math.cos(HT(t)) - 5 * math.cos(2 * HT(t)) - 2 * math.cos(3 * HT(t)) - math.cos(4 * HT(t))) * 0.37), "rows": lambda t: (13 * t - 6.5, 0.0)}[path]
    lines = [0.0] if path != "rows" else [-4.8, -2.4, 0.0, 2.4, 4.8]
    lean = [math.asin((gap - d) / h)]                                          # how far each has tipped, from the first that touches a standing one back:
    while len(lean) < 80:                                                      # h sin(next - this) = gap cos(this) - d
        lean.append(lean[-1] + math.asin(max(0.0, min(0.9, (gap * math.cos(lean[-1]) - d) / h))))
    boxes = []
    TW = -math.pi / 4 + v(-0.2, 0.2)                                           # the line runs across the page
    for r, off in enumerate(lines):
        P = [raw(i / 2000) for i in range(2001)]
        c_, s_ = math.cos(TW), math.sin(TW)
        P = [(x * c_ - (y + off) * s_, x * s_ + (y + off) * c_) for x, y in P]
        S = [0.0]
        for a, b in zip(P, P[1:]):
            S.append(S[-1] + math.dist(a, b))
        n = int(S[-1] / gap)
        fall = int(n * (v(0.35, 0.6) if path != "rows" else (0.2 + 0.15 * r)))
        j = 0
        for i in range(n):
            while S[j + 1] < i * gap:
                j += 1
            a, b = P[max(0, j - 12)], P[min(2000, j + 12)]
            boxes.append((P[j][0], P[j][1], math.atan2(b[1] - a[1], b[0] - a[0]), 0.0 if i >= fall else lean[fall - 1 - i], i, r, n))
    el = v(0.40, 0.52)                                                         # the height we look from
    R2 = math.sqrt(0.5)
    iso = lambda q: ((q[0] - q[1]) * R2, (q[0] + q[1]) * R2 * math.sin(el) - q[2] * math.cos(el))
    sols = []
    for x, y, an, tilt, i, r, n in boxes:
        ca, sa, ct, st = math.cos(an), math.sin(an), math.cos(tilt), math.sin(tilt)

        def T(u, s, z, x=x, y=y, ca=ca, sa=sa, ct=ct, st=st):                 # u along the way, s across, z up; it tips over its front foot
            u -= d
            U, Z = u * ct + z * st, -u * st + z * ct
            return x + (U + d) * ca - s * sa, y + (U + d) * sa + s * ca, Z
        sols.append((x, y, tilt, i, r, n, T))
    pts = [iso(T(u, s, z)) for *_a, T in sols for u in (0, d) for s in (-w / 2, w / 2) for z in (0, h)]
    x0, x1, y0, y1 = min(q[0] for q in pts), max(q[0] for q in pts), min(q[1] for q in pts), max(q[1] for q in pts)
    k = 0.88 * min(W / (x1 - x0), H / (y1 - y0))
    ox, oy = W / 2 - (x0 + x1) / 2 * k, H / 2 - (y0 + y1) / 2 * k
    at = lambda q: (ox + iso(q)[0] * k, oy + iso(q)[1] * k)
    sh = []
    for *_a, T in sols:                                                       # shadows on the table first
        Q = [T(u, s, z) for u in (0, d) for s in (-w / 2, w / 2) for z in (0, h)]
        Q = sorted(at((a + c * 0.42, b - c * 0.18, 0)) for a, b, c in Q)
        hull = []
        for seq in (Q, Q[::-1]):
            part = []
            for q in seq:
                while len(part) > 1 and (part[-1][0] - part[-2][0]) * (q[1] - part[-2][1]) - (part[-1][1] - part[-2][1]) * (q[0] - part[-2][0]) <= 0:
                    part.pop()
                part.append(q)
            hull += part[:-1]
        sh.append(hull)
    p.put(_union([r if pc.Orientation(r) else r[::-1] for r in _polys(sh)]), mix(bg, "#000000", 0.16 if luminance(bg) > 0.2 else 0.38))
    PIP = {0: [], 1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)], 5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}
    dep = lambda q: (q[0] + q[1]) * R2 * math.cos(el) + q[2] * math.sin(el)
    # which lies in front of which: two boxes always have a plane between them; the one on our side of it is drawn later
    COR = [[T(u, s, z) for u in (0, d) for s in (-w / 2, w / 2) for z in (0, h)] for *_a, T in sols]
    SCR = [[at(q) for q in c] for c in COR]
    BB = [(min(q[0] for q in c), min(q[1] for q in c), max(q[0] for q in c), max(q[1] for q in c)) for c in SCR]
    AX = []
    for c in COR:
        e = [[c[k_][z] - c[0][z] for z in range(3)] for k_ in (4, 2, 1)]
        AX.append([[q / (math.hypot(*u) or 1) for q in u] for u in e])
    N_ = len(sols)
    below = [[] for _ in range(N_)]                                            # what has to be drawn before it
    for a in range(N_):
        for b in range(a):
            A, B = BB[a], BB[b]
            if A[2] < B[0] or B[2] < A[0] or A[3] < B[1] or B[3] < A[1]:
                continue
            best = None
            for u in AX[a] + AX[b]:
                pa, pb = [sum(x_ * y_ for x_, y_ in zip(u, q)) for q in COR[a]], [sum(x_ * y_ for x_, y_ in zip(u, q)) for q in COR[b]]
                g1, g2 = min(pb) - max(pa), min(pa) - max(pb)
                near = dep(u)
                if abs(near) < 0.02:
                    continue
                for g, up in ((g1, b), (g2, a)):                              # `up` is on the far end of u
                    if best is None or g > best[0]:
                        best = (g, up if near > 0 else (a if up == b else b))
            if best and best[0] > -0.12:
                top = best[1]
                below[top].append(b if top == a else a)
    order, state = [], [0] * N_

    def visit(q):
        state[q] = 1
        for z in below[q]:
            if not state[z]:
                visit(z)
        order.append(q)
    for q in sorted(range(N_), key=lambda q: sum(dep(z) for z in COR[q])):
        if not state[q]:
            visit(q)
    sols = [sols[q] for q in order]
    for x, y, tilt, i, r, n, T in sols:
        c = C[0] if len(C) == 1 else _ramp(C, (i / max(1, n - 1)) if path != "rows" else r / 4)
        a, b = w / 2, h
        faces = [([(d, -a, 0), (d, a, 0), (d, a, b), (d, -a, b)], "f"), ([(0, a, 0), (0, -a, 0), (0, -a, b), (0, a, b)], "b"), ([(d, a, 0), (0, a, 0), (0, a, b), (d, a, b)], "s"), ([(0, -a, 0), (d, -a, 0), (d, -a, b), (0, -a, b)], "s"), ([(0, -a, b), (d, -a, b), (d, a, b), (0, a, b)], "t"), ([(0, a, 0), (d, a, 0), (d, -a, 0), (0, -a, 0)], "u")]
        for F, kind in faces:
            Q3 = [T(*q) for q in F]
            e1 = [q - z for q, z in zip(Q3[1], Q3[0])]
            e2 = [q - z for q, z in zip(Q3[3], Q3[0])]
            nn = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
            if dep(nn) <= 1e-6:
                continue
            L = math.hypot(*nn) or 1
            t = (nn[0] * 0.15 - nn[1] * 0.12 + nn[2] * 0.95) / L
            col = mix(c, "#FFFFFF", 0.35 * t) if t > 0.25 else mix(c, "#141428", 0.05 + 0.26 * (0.25 - t))
            Q = [at(q) for q in Q3]
            p.put(_off(_polys([Q]), m * 0.0004), col)
            p.doc.add("Art", Shape(polygon(Q), stroke=mix(col, "#FFFFFF" if luminance(c) < 0.75 else "#141428", 0.22), width=k * 0.022, join="round"))
            if kind in ("f", "b"):                                            # the face with the pips
                g = lambda s, z: at(tuple(Q3[0][o] + e1[o] * s + e2[o] * z for o in range(3)))
                p.doc.add("Art", Shape(polygon([g(0.12, 0.5), g(0.88, 0.5)], closed=False), stroke=mix(pip, col, 0.2), width=k * 0.05))
                num = ((i * 5 + r * 2) % 7, (i * 3 + 4) % 7)
                for hh, nu in enumerate(num):
                    for px, py in PIP[nu]:
                        ox_, oz = 0.5 + px * 0.27, 0.25 + 0.5 * hh + py * 0.135
                        p.put(_polys([[g(ox_ + 0.092 * math.cos(z), oz + 0.046 * math.sin(z)) for z in [q * TAU / 20 for q in range(20)]]]), pip)
    return p.doc, bg, C, pip, {"s": "Curved Line", "spiral": "Spiral", "ring": "Circle", "heart": "Heart Shaped Line", "arc": "Wide Arc", "rows": "Five Rows"}[path]


# ---------------------------------------------------------------- on the pitch, seen from the grass
def field_closeup(rng, W, H, pal):
    from . import sports as SP
    from .sports3 import _info
    v, ch = rng.uniform, rng.choice
    kind = ch(["football", "football", "soccer", "soccer", "baseball", "tennis"])
    when = ch(["day", "dusk", "night", "night"])
    sky = {"day": ["#3E8FD8", "#A8DCF5"], "dusk": ["#3A1F5C", "#C8506A", "#FFB46A"], "night": ["#0B1430", "#152850", "#223E70"]}[when]
    p = Page(W, H, sky[-1], "#0A1020")
    m = p.m
    hz = H * v(0.36, 0.44)
    _sky(p, sky, 0, hz)
    # the stands: rows of people as specks, and lamps
    st = hz - H * 0.17
    stand = mix("#1A2238", sky[-1], 0.18 if when != "day" else 0.4)
    p.put(_polys([[(0, st + H * 0.03), (W * 0.5, st - H * 0.01), (W, st + H * 0.03), (W, hz), (0, hz)]]), stand)
    for r in range(9):
        y0 = st + H * 0.025 + (hz - st - H * 0.03) * r / 9
        for i in range(int(W / (m * 0.0115))):
            x = (i + 0.5 * (r % 2)) * m * 0.0115 + v(-1, 1) * m * 0.002
            y = y0 + abs(x / W - 0.5) * H * 0.012
            if rng.random() < 0.82:
                p.put(_disc(x, y, m * v(0.0028, 0.0042), 8), ch(["#E8E8F0", "#D8482E", "#F2C23A", "#3F7FD8", "#8A93A8", "#F4B89A", "#FFFFFF", "#5A6478"]))
    for x in ([0.12, 0.88] if W > H else [0.2, 0.8]):
        X, y = W * x, max(m * 0.06, st - H * 0.17)
        p.put(_polys([[(X - m * 0.004, y), (X + m * 0.004, y), (X + m * 0.007, st + H * 0.05), (X - m * 0.007, st + H * 0.05)]]), "#2A3348")
        if when != "day":
            for q in range(12):                                               # beams instead of a halo
                a = math.pi * (0.06 + 0.88 * q / 11)
                P = _polys([[(X, y), (X + m * 0.3 * math.cos(a - 0.035), y + m * 0.3 * math.sin(a - 0.035)), (X + m * 0.3 * math.cos(a + 0.035), y + m * 0.3 * math.sin(a + 0.035))]])
                p.put(_clip(P, _polys([[(0, 0), (W, 0), (W, st + H * 0.012), (0, st + H * 0.012)]]), AND), mix(_ramp(sky, (y + m * 0.1) / hz), "#FFF6D0", 0.16))
        p.box(X - m * 0.05, y - m * 0.028, X + m * 0.05, y + m * 0.028, "#2A3348")
        for a in range(5):
            for b in range(3):
                p.put(_disc(X + (a - 2) * m * 0.019, y + (b - 1) * m * 0.017, m * 0.0068), "#FFFBE6" if when != "day" else "#C8D2E0")
    turf = {"day": "#3F9A44", "dusk": "#2F7A44", "night": "#23703C"}[when]
    if kind == "tennis":
        turf = ch(["#2F6FB8", "#C2643A", "#3F9A58"])
    # the ground: X to the side, Z away from us
    f = H * v(0.55, 0.7)
    vx = W * v(0.38, 0.62)
    T = lambda X, Z: (vx + X * f / Z, hz + f * 1.15 / Z)
    far = 26.0
    clipG = _polys([[(0, hz), (W, hz), (W, H), (0, H)]])
    _grad(p.doc, "Art", clipG, (0, hz), (0, H), _steps([mix(turf, "#0A2018", 0.3), turf, mix(turf, "#FFFFFF", 0.06)], 20))
    quad = lambda X0, X1, Z0, Z1, c: p.put(_clip(_polys([[T(X0, Z0), T(X1, Z0), T(X1, Z1), T(X0, Z1)]]), clipG, AND), c)
    Zs = [1.1]
    while Zs[-1] < far:
        Zs.append(Zs[-1] + (2.2 if kind != "tennis" else 40))
    if kind != "tennis":
        for i, (a, b) in enumerate(zip(Zs, Zs[1:])):
            if i % 2:
                quad(-60, 60, a, b, mix(turf, "#FFFFFF", 0.07 if when == "day" else 0.045))
    white = "#FFFFFF"
    if kind == "football":
        for i, z in enumerate([1.6, 3.8, 6.0, 8.2, 10.4, 12.6, 14.8]):
            quad(-60, 60, z, z + 0.09 + 0.012 * z, white)
            for q in range(1, 5):
                zz = z + 0.44 * q
                for x in (-1.6, 1.6):
                    quad(x - 0.2, x + 0.2, zz, zz + 0.05, white)
            n = (10, 20, 30, 40, 50, 40, 30)[i]
            if i in (0, 1, 2):
                from .geoart7 import _bend, _dense
                D = _dense(p.word(str(n), 0, 0, 1000, 1000, 60), 30)
                for x0 in (-5.2, 3.6):
                    p.put(_clip(_bend(D, lambda a, b, x0=x0, z=z: T(x0 + a / 1000 * 1.6, z + 0.35 + (1 - b / 1000) * 1.3)), clipG, AND), white)
        gx, gz = T(0, 20)
        s = f / 20 * 1.9                                                      # the posts
        c = "#FFD21E"
        w = max(m * 0.004, s * 0.05)
        for x0, y0, x1, y1 in ((gx, gz, gx, gz - s * 1.1), (gx - s, gz - s * 1.1, gx + s, gz - s * 1.1), (gx - s, gz - s * 1.1, gx - s, gz - s * 3.6), (gx + s, gz - s * 1.1, gx + s, gz - s * 3.6)):
            p.line(x0, y0, x1, y1, w, c)
    elif kind == "soccer":
        z1 = 11.0
        for x0, x1, a, b in ((-60, 60, z1, z1 + 0.16), (-7.5, 7.5, 5.2, 5.28), (-7.5, -7.35, 5.2, z1), (7.35, 7.5, 5.2, z1), (-3.4, 3.4, 8.2, 8.3), (-3.4, -3.25, 8.2, z1), (3.25, 3.4, 8.2, z1)):
            quad(x0, x1, a, b, white)
        A = [T(2.6 * math.cos(a), 5.24 - 1.35 * math.sin(a)) for a in [math.pi * i / 40 for i in range(41)]]
        B = [T(2.5 * math.cos(a), 5.24 - 1.27 * math.sin(a)) for a in [math.pi * i / 40 for i in range(41)]]
        p.put(_clip(_polys([A + B[::-1]]), clipG, AND), white)
        p.put(_polys([[T(0.13 * math.cos(a), 7.0 + 0.13 * math.sin(a)) for a in [q * TAU / 20 for q in range(20)]]]), white)
        (lx, ly), rx = T(-2.4, z1), T(2.4, z1)[0]                             # the goal with its net
        gh = (rx - lx) * 0.36
        dx, dy = (rx - lx) * 0.07, gh * 0.2
        for i in range(17):
            t = i / 16
            p.line(lx + (rx - lx) * t, ly - gh, lx + dx + (rx - lx - 2 * dx) * t, ly - dy, m * 0.0012, "#DDE4F0")
        for i in range(9):
            t = i / 8
            p.line(lx + dx * t, ly - gh + (gh - dy) * t, rx - dx * t, ly - gh + (gh - dy) * t, m * 0.0012, "#DDE4F0")
        for q in ((lx, ly, lx, ly - gh), (rx, ly, rx, ly - gh), (lx - m * 0.003, ly - gh, rx + m * 0.003, ly - gh)):
            p.line(*q, m * 0.008, white)
    elif kind == "baseball":
        dirt = "#C98A54"
        R = 7.0
        E = [T(R * 1.12 * math.cos(a), 8.6 + R * 0.86 * math.sin(a)) for a in [q * TAU / 120 for q in range(120)]]
        p.put(_clip(_polys([[q for q in E]]), clipG, AND), dirt)
        D = [T(*q) for q in ((0, 3.6), (4.6, 8.4), (0, 13.2), (-4.6, 8.4))]
        p.put(_clip(_polys([D]), clipG, AND), turf)
        p.put(_polys([[T(1.0 * math.cos(a), 8.2 + 0.8 * math.sin(a)) for a in [q * TAU / 60 for q in range(60)]]]), dirt)
        for (x, z) in ((4.75, 8.4), (0, 13.4), (-4.75, 8.4)):
            p.put(_polys([[T(x - 0.3, z), T(x, z - 0.3), T(x + 0.3, z), T(x, z + 0.3)]]), white)
        p.put(_clip(_polys([[T(1.5 * math.cos(a), 2.6 + 0.75 * math.sin(a)) for a in [q * TAU / 60 for q in range(60)]]]), clipG, AND), dirt)
        for e in (-1, 1):
            p.put(_clip(_polys([[T(e * 0.25, 2.8), T(e * 0.35, 2.8), T(e * 22.3, 25), T(e * 22, 25)]]), clipG, AND), white)
        p.put(_polys([[T(-0.28, 2.75), T(0.28, 2.75), T(0.28, 2.55), T(0, 2.4), T(-0.28, 2.55)]]), white)
    else:
        quad(-4.2, 4.2, 1.2, 12.0, mix(turf, "#FFFFFF", 0.14))
        for x in (-4.2, -3.1, 3.1, 4.2):
            quad(x - 0.05, x + 0.05, 1.2, 12.0, white)
        for z in (1.9, 4.2, 9.6, 12.0):
            quad(-4.2 if z in (1.9, 12.0) else -3.1, 4.2 if z in (1.9, 12.0) else 3.1, z, z + 0.05 + 0.012 * z, white)
        quad(-0.05, 0.05, 4.2, 9.6, white)
        (lx, ly), rx = T(-4.7, 6.4), T(4.7, 6.4)[0]
        nh = (rx - lx) * 0.105
        for i in range(61):
            x = lx + (rx - lx) * i / 60
            p.line(x, ly - nh, x, ly, m * 0.001, "#1A2030")
        for i in range(7):
            p.line(lx, ly - nh * i / 6, rx, ly - nh * i / 6, m * 0.001, "#1A2030")
        p.box(lx, ly - nh * 1.06, rx, ly - nh * 0.9, white)
        for x in (lx, rx):
            p.box(x - m * 0.005, ly - nh * 1.15, x + m * 0.005, ly + m * 0.006, "#2A3348")
    # the ball near us, and blades of grass in front
    bx, by = W * ch([v(0.18, 0.34), v(0.66, 0.82)]), H * v(0.72, 0.78)
    r = m * (v(0.14, 0.19) if kind in ("football", "soccer") else v(0.1, 0.13))
    p.put(_polys([_ell(bx + r * 0.25, by + r * (0.92 if kind != "football" else 0.66), r * 1.25, r * 0.2, n=60)]), mix(turf, "#04140C", 0.45))
    {"football": lambda: SP.football(p.doc, bx, by, r, v(-0.4, 0.4)), "soccer": lambda: SP.soccer(p.doc, bx, by, r, v(0, 1)), "baseball": lambda: SP.baseball(p.doc, bx, by, r, v(0, 1)), "tennis": lambda: SP.tennis(p.doc, bx, by, r, v(0, 1))}[kind]()
    if kind != "tennis":
        p.doc.layer("Grass")
        from .geoart import _put
        for c, y0, hh, n in ((mix(turf, "#04140C", 0.35), H * 1.01, 0.1, 230), (mix(turf, "#FFFFFF", 0.1), H * 1.015, 0.075, 260), (mix(turf, "#04140C", 0.15), H * 1.02, 0.055, 260)):
            B = []
            for _ in range(int(n * W / m / 1.5)):
                x, h, l_ = v(-0.02, 1.02) * W, m * hh * v(0.5, 1.2), v(-0.35, 0.35)
                w = m * 0.0042
                B.append([(x - w, y0), (x - w * 0.5 + h * l_ * 0.4, y0 - h * 0.55), (x + h * l_, y0 - h), (x + w * 0.6 + h * l_ * 0.4, y0 - h * 0.55), (x + w, y0)])
            G = _clip(_union([q if pc.Orientation(q) else q[::-1] for q in _polys(B)]), p.page, AND)
            _put(p.doc, "Grass", G, c)
        for a in range(2):                                                    # a tuft at the foot of the ball
            B = []
            for _ in range(46):
                x, h, l_ = bx + v(-1.1, 1.1) * r, m * 0.05 * v(0.4, 1.1), v(-0.4, 0.4)
                y0, w = by + r * (0.98 if kind != "football" else 0.74), m * 0.0032
                B.append([(x - w, y0), (x + h * l_, y0 - h), (x + w, y0)])
            _put(p.doc, "Grass", _clip(_union([q if pc.Orientation(q) else q[::-1] for q in _polys(B)]), p.page, AND), mix(turf, "#FFFFFF" if a else "#04140C", 0.08 if a else 0.2))
    nm = {"football": ("American Football Field", ["yard line", "goal post", "yard numbers"]), "soccer": ("Soccer Pitch", ["penalty box", "goal", "net"]), "baseball": ("Baseball Diamond", ["home plate", "infield", "bases"]), "tennis": ("Tennis Court", ["net", "baseline", "court lines"])}[kind]
    subj = f"{nm[0]} Seen From Ground Level with Ball in Front and {'Night Floodlights' if when == 'night' else 'Sunset Stadium' if when == 'dusk' else 'Full Stadium'}"
    return p.doc, _info("field_closeup", subj, nm[1] + ["close up"], ["field", "turf", "grass", "lines", "close up", "background", "stadium", "game", "crowd", "floodlights", "ball", "perspective"] + nm[1], [turf, sky[0]], sky[0], kind="background", focus=[nm[1][0], "field background", "sports background"], short=f"{nm[0]} Close Up")


# ---------------------------------------------------------------- snowflakes round the page
def _flake(x, y, r, a, k, n=6):
    """A flake of bars and lozenges: (shapes). k picks the pattern."""
    R = []

    def bar(p0, p1, w0, w1):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        R.append([(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1), (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)])

    def gem(c, l, w, b):
        R.append([(c[0] + l * math.cos(b), c[1] + l * math.sin(b)), (c[0] - w * math.sin(b), c[1] + w * math.cos(b)), (c[0] - l * math.cos(b), c[1] - l * math.sin(b)), (c[0] + w * math.sin(b), c[1] - w * math.cos(b))])
    w = r * 0.03
    for i in range(n):
        b = a + i * TAU / n
        at = lambda t: (x + r * t * math.cos(b), y + r * t * math.sin(b))
        bar((x, y), at(0.94), w * 1.1, w * 0.7)
        for t, l in ((0.38, 0.2), (0.58, 0.27), (0.78, 0.17)) if k % 3 != 1 else ((0.34, 0.16), (0.5, 0.3), (0.66, 0.22), (0.82, 0.12)):
            for e in (-1, 1):
                q = at(t)
                z = (q[0] + r * l * math.cos(b + e * 1.05), q[1] + r * l * math.sin(b + e * 1.05))
                bar(q, z, w * 0.75, w * 0.6)
                if k % 2:
                    R.append(_ell(z[0], z[1], w * 1.25, w * 1.25, n=12))
        gem(at(0.96), r * 0.075, r * 0.036, b)
        if k % 3 == 2:
            gem((x + r * 0.26 * math.cos(b + math.pi / n), y + r * 0.26 * math.sin(b + math.pi / n)), r * 0.13, r * 0.045, b + math.pi / n)
    P = _union([q if pc.Orientation(q) else q[::-1] for q in _polys(R)])
    H1 = [(x + r * 0.2 * math.cos(a + i * TAU / n), y + r * 0.2 * math.sin(a + i * TAU / n)) for i in range(n)]
    H2 = [(x + r * 0.145 * math.cos(a + i * TAU / n), y + r * 0.145 * math.sin(a + i * TAU / n)) for i in range(n)]
    return _clip(P, _clip(_polys([H1]), _polys([H2]), SUB), pc.CT_UNION)


def snow_border(rng, W, H, pal):
    from .xmas import _info
    v, ch = rng.uniform, rng.choice
    G = [("#B3122B", "#7E0A1E", "#FFFFFF", "#F7C9CF"), ("#0F2A56", "#081838", "#FFFFFF", "#9CC4F0"), ("#0F4A3A", "#072C22", "#FFFFFF", "#F0CF7A"), ("#CFE6F5", "#A9CFE8", "#FFFFFF", "#3F7FB8"), ("#F6F2EA", "#E8E0D0", "#B3122B", "#D8A848"), ("#2A1748", "#170B2C", "#FFFFFF", "#F0C878"), ("#1E7F8C", "#0F5560", "#FFFFFF", "#BFF0EC"), ("#F2C4CC", "#E5A5B2", "#FFFFFF", "#B3304A")]
    from . import params
    import random
    bg, dk, c1, c2 = (random.Random(params.get().color_seed) if params.get().color_seed else rng).choice(G)
    p = Page(W, H, bg, c1)
    m = p.m
    for q in range(30, 0, -1):                                                # lighter in the middle
        p.put(_polys([_ell(W / 2, H / 2, W * 0.03 * q, H * 0.03 * q, n=80)]), mix(mix(bg, dk, 0.55), mix(bg, "#FFFFFF", 0.06), 1 - q / 31))
    how = ch(["frame", "frame", "frame", "sides", "drift", "drift"])
    D = []
    lo = H * 0.7
    if how == "drift":
        for _ in range(140):
            p.put(_disc(v(0, W), v(0, H * 0.85), m * v(0.002, 0.006), 12), mix(bg, c1, v(0.5, 1)))
    want = {"frame": lambda x, y: min(x, W - x, y, H - y) < m * 0.17, "sides": lambda x, y: min(x, W - x) < W * 0.2, "drift": lambda x, y: y < H * 0.2 or (min(x, W - x) < m * 0.14 and y < lo)}[how]
    for big, tries in ((0.15, 300), (0.1, 900), (0.062, 2200), (0.035, 4000)):
        for _ in range(tries):
            r = m * big * v(0.8, 1.1)
            x, y = v(-0.02, 1.02) * W, v(-0.02, 1.02) * H
            if want(x, y) and all(math.hypot(x - a, y - b) > (r + c) * (0.96 if big > 0.08 else 0.8) for a, b, c in D):
                D.append((x, y, r))
    for i, (x, y, r) in enumerate(D):
        c = c1 if r > m * 0.09 or i % 3 else c2
        if r < m * 0.045 and i % 2:
            p.put(_disc(x, y, r * 0.24, 20), c)
        else:
            p.put(_flake(x, y, r, v(0, 1), rng.randrange(6)), c)
    for _ in range(500):                                                      # powder in the gaps
        x, y = v(0, W), v(0, H)
        if want(x, y) and all(math.hypot(x - a, y - b) > c * 1.0 for a, b, c in D):
            p.put(_disc(x, y, m * v(0.0016, 0.0042), 10), c1)
    if how == "drift":                                                        # snow on the ground, firs and a small house
        cols = [mix(c1, bg, 0.34), mix(c1, bg, 0.18), c1] if luminance(c1) > 0.8 else [mix("#FFFFFF", bg, 0.4), mix("#FFFFFF", bg, 0.2), "#FFFFFF"]
        for i in range(3):
            f = _curve(rng, 2)
            Y = lambda x: H * (0.77 + 0.075 * i) + f(x / W) * H * 0.035
            for _ in range(ch([6, 8, 10])):
                x, h = v(0, 1) * W, m * v(0.1, 0.2) * (0.7 + 0.35 * i)
                P = _pine(x, Y(x) + h * 0.06, h, v(0.42, 0.55))
                p.put(_polys([P]), mix("#1F5A46", bg, 0.4 - 0.16 * i))
                for q in range(1, 5):                                         # snow lying on the boughs
                    t = q / 5
                    b = h * 0.48 * (0.28 + 0.72 * t) / 2
                    yy = Y(x) + h * 0.06 - h + h * 0.94 * t
                    p.put(_polys([[(x - b, yy), (x - b * 0.35, yy - h * 0.05), (x + b * 0.1, yy - h * 0.035), (x + b * 0.3, yy - h * 0.012), (x - b * 0.2, yy - h * 0.004)]]), "#FFFFFF")
            if i == 1:
                x, s = W * v(0.25, 0.75), m * 0.07
                y = Y(x) + s * 0.3
                p.box(x - s, y - s, x + s, y, "#8A3A2A")
                p.put(_polys([[(x - s * 1.35, y - s * 0.95), (x, y - s * 2.0), (x + s * 1.35, y - s * 0.95)]]), "#FFFFFF")
                p.box(x + s * 0.45, y - s * 2.1, x + s * 0.72, y - s * 1.35, "#6A2A20")
                for wx in (-0.6, 0.15):
                    p.box(x + s * wx, y - s * 0.72, x + s * (wx + 0.42), y - s * 0.3, "#FFD87A")
            p.put(_polys([[(x, Y(x)) for x in [W * (-0.05 + 1.1 * j / 60) for j in range(61)]] + [(W * 1.05, H * 1.1), (-W * 0.05, H * 1.1)]]), cols[i])
    title = {"frame": "Christmas Snowflake Frame Background, Ornate Snowflakes All Around With Copy Space, Elegant Winter Holiday Card Template", "sides": "Snowflake Side Borders Christmas Background, Ornate Winter Flakes With Copy Space, Holiday Banner Template", "drift": "Snowy Christmas Village Background With Snowflake Border, Fir Trees And Cozy House, Winter Holiday Card With Copy Space"}[how]
    return p.doc, _info("snow_border_bg", "Christmas Snowflake Border Background", ["snowflakes", "snowflake border", "snowfall"], ["snowflakes", "snow", "border", "frame", "winter background", "copy space", "seasonal", "cold"] + (["fir trees", "house"] if how == "drift" else []), [bg, c1, c2], bg, "background", title, ["Christmas Snowflake Border", "Snowflake Background"], "Ornate snowflakes round the page with room for words.")
