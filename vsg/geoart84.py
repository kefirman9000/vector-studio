"""Mushrooms that melt (own designs): bold smooth shapes with thick liquid running off them, in several looks:
  gloss - one shiny liquid poured over a plain mushroom        bands - nested stripes that follow every drip, over the whole page
  lines - striped like an engraving, the stripes climb over it dither - soft light in square dots"""
import math

import numpy as np

from . import anim, params
from .core import Doc, Shape, hex_to_rgb, luminance, polygon
from .geoart import AND, SUB, _out, _put
from .geoart68 import _page
from .geoart69 import _areas, _blur
from .overprint import SC, _clip, _to_path

TAU = math.tau
LOOKS = ["gloss", "bands", "lines", "dither"]
ONLY = None                                                                   # (for trying one look by itself)
#        name, page (top, foot), liquid (dark, middle, light), cap (dark, middle, light), stem (dark, middle, light)
GLOSS = [("Grape And Lime", ("#2A1458", "#4A1F86"), ("#3A8A0A", "#8AE81F", "#E4FF8A"), ("#7A1240", "#F0407A", "#FF9AB0"), ("#B88A6A", "#FFE8C8", "#FFFFFF")),
         ("Bubblegum", ("#8AD8F0", "#D8F4F0"), ("#C01A72", "#FF5AAE", "#FFC8E6"), ("#4A2A9A", "#8A5AF0", "#C8A8FF"), ("#C8A0B8", "#FFF0F4", "#FFFFFF")),
         ("Honey", ("#0F3A3A", "#1F5A50"), ("#B85A00", "#FFAE1F", "#FFF0A0"), ("#7A1A1A", "#E0402A", "#FF9A6A"), ("#B89A6A", "#FFF0D0", "#FFFFFF")),
         ("Blueberry Milk", ("#FFC8B0", "#FFE8D0"), ("#2A2A9A", "#4A6AF8", "#A8D0FF"), ("#C83A5A", "#FF7A7A", "#FFC0B0"), ("#D0A890", "#FFFAF0", "#FFFFFF")),
         ("Toxic Night", ("#07070F", "#141430"), ("#0A7A5A", "#1FF0A8", "#C8FFE8"), ("#4A0F8A", "#A03AF8", "#E0A0FF"), ("#4A4A7A", "#C0C0F0", "#FFFFFF")),
         ("Cherry", ("#F8E4D0", "#FFF4E8"), ("#8A0A2A", "#E81F4A", "#FF9AA8"), ("#C87A1F", "#FFC04A", "#FFE8A8"), ("#B8A088", "#FFFFFF", "#FFFFFF"))]
#        name, colours that follow one another outwards
BANDS = [("Seventies", ["#3A1220", "#C83A1F", "#F07A1F", "#F8B83A", "#FFF0C8", "#1F7A6A"]), ("Neon", ["#0A0A1F", "#FF1F8A", "#FF8A1F", "#FFF01F", "#1FE08A", "#1F8AFF", "#7A1FE0"]), ("Candy", ["#5A1F8A", "#FF4AA0", "#FFA8C8", "#FFF4E0", "#8AE0E8", "#3A7AE0"]),
         ("Black And White", ["#0C0C10", "#F8F4EA"]), ("Lagoon", ["#06203A", "#0F6A8A", "#1FC0B0", "#C8F8D0", "#FFF6D8", "#FF7A5A"]), ("Acid", ["#1A0A2A", "#8A1FD0", "#FF3AB0", "#C8FF1F", "#1FD87A"])]
#        name, page, stripes on it, body, stripes on the body
LINES = [("Black And White", "#F6F2E8", "#101014", "#101014", "#F6F2E8"), ("Hot Pink", "#FFE8F0", "#F0508A", "#D01058", "#FFD84A"), ("Night Glow", "#0A0A1C", "#2A2A6A", "#FF3A8A", "#FFF0A0"), ("Mint", "#D8F4E4", "#2A9A7A", "#0F3A3A", "#8AF0C0"), ("Tangerine", "#FFC83A", "#2A1408", "#F0401F", "#FFF0D0")]
#        name, page (dark, light), body (from dark to light)
DITHER = [("Violet Gold", ("#14082A", "#5A1F8A"), ["#2A0A4A", "#8A1FA8", "#F0408A", "#FFA04A", "#FFF0A0"]), ("Aqua Night", ("#04081F", "#143A7A"), ["#06204A", "#0F6AA8", "#1FD0C8", "#C8FFD0", "#FFFFFF"]), ("Ember", ("#1A0608", "#5A1414"), ["#3A0A14", "#B01F1F", "#FF6A1F", "#FFC83A", "#FFF8D0"]),
          ("Acid Green", ("#060F0A", "#0F3A2A"), ["#0A2A1A", "#1F7A2A", "#7AE01F", "#F0FF6A", "#FFFFFF"]), ("Rose Paper", ("#F8D8D0", "#FFF4EC"), ["#4A1030", "#B02A5A", "#FF6A7A", "#FFB0A0", "#FFF0E0"])]


def _smax(a, b, k):
    """The larger of two, with a round valley between them."""
    h = np.clip(0.5 + 0.5 * (a - b) / k, 0, 1)
    return b + (a - b) * h + k * h * (1 - h)


def _seg(X, Y, x0, y0, x1, y1, r0, r1):
    """How deep inside a round-ended bar places are (its half width goes from r0 to r1)."""
    dx, dy = x1 - x0, y1 - y0
    f = np.clip(((X - x0) * dx + (Y - y0) * dy) / max(dx * dx + dy * dy, 1e-12), 0, 1)
    return r0 + (r1 - r0) * f - np.hypot(X - x0 - dx * f, Y - y0 - dy * f)


def _dome(X, Y, x0, y0, a, b, c):
    """A cap: a high half oval above, a flat one below."""
    x, y = X - x0, Y - y0
    B = np.where(y < 0, b, c)
    r = np.sqrt((x / a) ** 2 + (y / B) ** 2)
    g = np.sqrt((x / a ** 2) ** 2 + (y / B ** 2) ** 2)
    return np.minimum(r * (1 - r) / np.maximum(g, 1e-6), 0.95 * min(b, a))


class Shroom:
    """One mushroom: a cap, a bent stem, and liquid that runs over it and off its edge."""

    def __init__(s, rng, x, y, a, foot, pool):
        v = rng.uniform
        s.x, s.y, s.a, s.pool = x, y, a, pool
        s.b, s.c = a * v(0.78, 1.02), a * v(0.20, 0.30)
        s.foot, s.bend, s.w = foot, v(-0.22, 0.22) * a, a * v(0.17, 0.23)
        s.cut, s.p = v(-0.30, -0.12), v(0, TAU)
        n = max(5, round(v(6.0, 8.0) * min(1.25, 0.6 + a * 1.8)))
        s.drips = []
        long = [v(0.75, 1.0) if i % 3 == 1 else v(0.22, 0.55) if i % 3 == 2 else v(0.05, 0.25) for i in range(n)]
        for i in range(n):                                                    # side by side, thick and thin, long and short
            u = (i + 0.5 + v(-0.16, 0.16)) / n * 2 - 1
            u = math.sin(u * math.pi / 2 * 0.97) * 0.95
            w = a * v(0.050, 0.092) * (1.15 if long[i] > 0.6 else 1.0) * (1 - 0.25 * abs(u) ** 3)
            s.drips.append((u, w, long[i], v(0, 1), rng.random() < 0.3))
        s.turns = max(1, round(anim.per_loop(5.5))) if anim.t() is not None else 1

    def rim(s, u):
        return s.y + s.c * math.sqrt(max(0.0, 1 - u * u))

    def top(s, u):
        return s.y - s.b * math.sqrt(max(0.0, 1 - u * u)) * 0.55

    def cap(s, X, Y):
        return _dome(X, Y, s.x, s.y, s.a, s.b, s.c)

    def dome(s, X, Y, cap):
        return cap

    def ball(s, X, Y):
        """How round the whole cap is, for the light on it."""
        return np.sqrt(np.clip(_dome(X, Y, s.x, s.y - 0.10 * s.b, s.a * 1.04, s.b * 0.95, s.b * 1.25) / s.a, 0, 1))

    def stem(s, X, Y):
        f = np.clip((Y - s.y) / (s.pool - s.y), 0, 1.2)
        xc = s.x + (s.foot - s.x) * f ** 1.4 + s.bend * np.sin(math.pi * np.clip(f, 0, 1)) * (1 + 0.12 * math.sin(TAU * (anim.t() or 0.0)))
        w = s.w * (0.82 + 0.10 * f + 0.55 * np.clip((f - 0.62) / 0.38, 0, 1.3) ** 2.2 + 0.25 * np.exp(-f * 9))
        return np.minimum(w - np.abs(X - xc), Y - s.y)

    def coat(s, X, Y, cap, whole=False):
        """The liquid: the top of the cap, and every drip."""
        t = anim.t() or 0.0
        x = (X - s.x) / s.a
        F = cap if whole else -_smax(-cap, -(s.y + s.b * (s.cut + 0.10 * np.sin(5 * x + s.p) + 0.05 * np.sin(9 * x - s.p + TAU * t)) - Y), 0.02)
        for u, w, long, ph, more in s.drips:
            x0, y1 = s.x + u * s.a, s.rim(u)
            up = s.top(u)                                                     # it runs down the cap from up here ...
            run = max(0.02, min(s.a * (0.10 + 1.15 * long), (s.pool - y1) * 0.86))      # ... and hangs so far below its edge
            q = (t * (s.turns + more) + ph) % 1.0
            e = lambda z: z * z * (3 - 2 * z)
            falls = long > 0.4
            if not falls:                                                     # short ones only swell and shrink
                run *= 1 + 0.30 * math.sin(TAU * ((t * (1 + more)) + ph))
                bulb = w * 1.12
            elif q < 0.66:
                g = e(q / 0.66)
                run, bulb = run * (0.42 + 0.58 * g), w * (1.05 + 0.42 * g)
            else:                                                             # a drop lets go: a thread, that breaks, and the rest springs back
                g = (q - 0.66) / 0.34
                full = run
                sec = (anim.seconds() / (s.turns + more) if anim.t() is not None else 5.0) * (q - 0.66)
                yd = y1 + full + 0.10 * full * g + 1.15 * sec ** 2
                run = full * (0.42 + 0.58 * math.exp(-5 * g) * (0.65 + 0.35 * math.cos(9 * g)))
                bulb = w * (1.05 + 0.42 * math.exp(-13 * g))
            F = _smax(F, _seg(X, Y, x0, up, x0, y1 + run * 0.5, w * 1.05, w), 0.045 * s.a / 0.25)
            F = _smax(F, _seg(X, Y, x0, y1 + run * 0.4, x0, y1 + run, w * 0.86, bulb), 0.022 * s.a / 0.25)
            if falls and q >= 0.66:                                          # after the drip itself: joined to it softly it would swell at once
                if yd < s.pool + 0.05:
                    r = w * 1.47
                    F = np.maximum(F, np.maximum(_seg(X, Y, x0, yd - 0.4 * r, x0, yd, r * 0.62, r), _seg(X, Y, x0, yd - 1.9 * r * (1 - 0.3 * g), x0, yd, 0.0, r * 0.95)))
                    if g < 0.30:
                        F = _smax(F, _seg(X, Y, x0, y1 + run, x0, yd, w * 0.62 * (1 - g / 0.30), w * 0.62 * (1 - g / 0.30)), 0.012 * min(1.0, g / 0.05 + 0.02))
        return F


def _grove(rng, W, H, pool):
    """Where they stand: one large, the others round it, caps clear of one another."""
    m = min(W, H)
    X, Y = W / m / 2, H / m / 2
    v = rng.uniform
    n = rng.choice([1, 3, 3, 4]) if max(X, Y) < 0.65 else rng.choice([3, 4, 5]) if X > Y else rng.choice([2, 3, 3, 4])
    out = []
    a = v(0.25, 0.31) * (1.18 if n == 1 else 1.0)
    out.append((v(-0.10, 0.10) * X, -Y + a * 1.0 + v(0.05, 0.13) + (0.10 * Y if Y > 0.7 else 0), a))
    for _ in range(3000):
        if len(out) >= n:
            break
        a = v(0.10, 0.19)
        x, y = v(-X + 0.8 * a, X - 0.8 * a), v(-Y + 1.2 * a, pool - 2.4 * a)
        if all(abs(x - p) > 1.12 * (a + r) or y - 1.1 * a > q + 1.75 * r or q - 1.1 * r > y + 1.75 * a for p, q, r in out) and all(abs(x - p) > 0.6 * (a + r) for p, q, r in out):
            out.append((x, y, a))
    feet = []
    for x, y, a in out:
        feet.append(x * 0.92 + v(-0.03, 0.03))
    return [(x, y, a, f) for (x, y, a), f in sorted(zip(out, feet), key=lambda q: q[0][2])]


def _hex(c):
    return "#%02X%02X%02X" % tuple(int(round(min(255, max(0, z)))) for z in c)


def _tone(cols, f):
    """Between the colours of a row, f from 0 to 1."""
    C = [np.array(hex_to_rgb(c), float) for c in cols]
    f = min(1.0, max(0.0, f)) * (len(C) - 1)
    i = min(int(f), len(C) - 2)
    return C[i] + (C[i + 1] - C[i]) * (f - i)


def _light(F, soft, wide, extra=None, much=0.0):
    """Light on a round body whose places lie F deep: soft = how far in its edge is round. -> brightness 0..1, how much it glints"""
    h = soft * np.sqrt(np.clip(1 - (1 - np.clip(F / soft, 0, 1)) ** 2, 0, 1))
    if extra is not None:
        h = h + extra * much
    h = _blur(h, 3)
    gy, gx = np.gradient(h, wide)
    n = np.sqrt(gx ** 2 + gy ** 2 + 1)
    L = np.array([-0.50, -0.62, 0.60])
    d = (-gx * L[0] - gy * L[1] + L[2]) / n
    H_ = L + np.array([0, 0, 1.0])
    H_ /= np.linalg.norm(H_)
    s = (-gx * H_[0] - gy * H_[1] + H_[2]) / n
    return _blur(np.clip(d, 0, 1), 2), _blur(np.clip(s, 0, 1), 2)


def melt_shrooms(rng, W, H, pal=None):
    return melt(rng, W, H)


def melt(rng, W, H, other=None):
    """other: (colours for each look, things) to melt something else than mushrooms."""
    gloss, bands_, lines_, dither = other[0] if other else (GLOSS, BANDS, LINES, DITHER)
    ch, v = rng.choice, rng.uniform
    look = ONLY or ch(LOOKS)
    m = min(W, H)
    t = anim.t() or 0.0
    want = params.get().background
    dark = lambda c: luminance(c) < 0.25
    pick = lambda L, page: ch([q for q in L if (dark(page(q)) if want in ("dark", "black") else not dark(page(q)) if want in ("white", "light") else True)] or L)
    count = 150000 if look != "dither" else 60000
    step = math.sqrt(W * H / count)
    rim = 3
    cols, rows = math.ceil(W / step) + 1 + 2 * rim, math.ceil(H / step) + 1 + 2 * rim
    X, Y = np.meshgrid(((np.arange(cols) - rim) * step - W / 2) / m, ((np.arange(rows) - rim) * step - H / 2) / m)
    o, u = -rim * step, step / m
    page = _page(W, H)
    pool = H / m / 2 - v(0.09, 0.13)
    S = other[1](rng, W, H, pool) if other else [Shroom(rng, x, y, a, f, pool) for x, y, a, f in _grove(rng, W, H, pool)]
    area = lambda F, lv=0.0: _clip([r for r in _areas(F, lv, step, o, o) if len(r) > 3], page, AND)
    wave = pool + 0.012 * np.sin(7 * X + TAU * t) + 0.007 * np.sin(13 * X - TAU * t + 2)
    mound = lambda x: sum(s.w * 0.55 * np.exp(-np.abs((x - s.foot) / (s.w * 2.0)) ** 2.4) for s in S)      # the pool climbs up the stems a little
    ground = Y - wave + mound(X)
    title_look = {"gloss": "Glossy Liquid", "bands": "Psychedelic Stripes", "lines": "Op Art Lines", "dither": "Retro Dither"}[look]
    if look == "gloss":
        nm, bgs, liq, cap_, stem_ = pick(gloss, lambda q: q[1][1])
        bg = bgs[1]
        doc = Doc(W, H, bg)
        doc.layer("Page")
        cx, cy = W / 2 + S[-1].x * m, H / 2 + S[-1].y * m
        n = 70
        for i in range(n):                                                    # a soft light behind the largest one
            f = i / (n - 1)
            r = (1 - f) * math.hypot(W, H) * 0.80 + 1
            doc.add("Page", Shape(polygon([(cx + r * math.cos(TAU * z / 90), cy + r * math.sin(TAU * z / 90)) for z in range(90)]), fill=_hex(_tone(bgs, 0.15 + 0.85 * f))))
        doc.layer("Mushrooms")

        def paint(F, L, G, row, glint, lo=0.18, hi=0.92, levels=34):
            body = area(F)
            if not body:
                return
            _put(doc, "Mushrooms", body, _hex(_tone(row, 0.0)))
            for i in range(1, levels):
                f = i / levels
                lv = lo + (hi - lo) * f
                _put(doc, "Mushrooms", _clip(area(np.minimum(L - lv, F / u * 0.02 + 0.01)), body, AND), _hex(_tone(row, f)))
            if glint:
                _put(doc, "Mushrooms", _clip(area(np.minimum(G - glint, F / u * 0.02)), body, AND), "#FFFFFF")
        for s in S:
            cap, stem = s.cap(X, Y), s.stem(X, Y)
            L, G = _light(stem, s.w * 1.1, u)
            shade = np.clip((Y - s.y - s.c) / (0.55 * s.a), 0, 1)             # the cap throws a shadow on it
            paint(np.minimum(stem, wave + 0.03 - Y), L * (0.35 + 0.65 * shade), G, stem_, 0)
            L, G = _light(s.dome(X, Y, cap), s.a * 0.75, u)
            paint(cap, L, G, cap_, 0)
            coat = s.coat(X, Y, cap)
            bump = s.ball(X, Y)
            # under the liquid's edge a thin shadow on the cap
            _put(doc, "Mushrooms", _clip(_clip(area(_roll(coat, 0.012, u)), area(cap), AND), area(coat), SUB), _hex(_tone(cap_, 0.0) * 0.85))
            L, G = _light(coat, 0.052 * s.a / 0.25, u, bump, s.a * 0.42)
            paint(coat, L, G, liq, 0.986)
        base = ground
        L, G = _light(base, 0.05, u)
        paint(base, L, G, liq, 0.988)
        colours = [liq[1], cap_[1], stem_[1]]
    elif look == "bands":
        nm, C = pick(bands_, lambda q: q[1][0])
        bg = C[0]
        doc = Doc(W, H, bg)
        doc.layer("Bands")
        d = ch([0.020, 0.024, 0.028]) * (1.25 if len(C) == 2 else 1.0)
        caps = [(s, s.cap(X, Y)) for s in S]
        full = [(s, s.coat(X, Y, c, True)) for s, c in caps]
        stems = [s.stem(X, Y) for s in S]
        All = ground
        for (s, F), st in zip(full, stems):
            All = _smax(All, _smax(F, st, 0.04), 0.07)
        go = t * len(C) * max(1, round(anim.per_loop(9.0))) if anim.t() is not None else 0.0

        thin = d * (0.42 if len(C) > 2 else 0.52)

        def nest(F, clip, first, way, d=thin):
            """Stripes that follow the edge of F, inwards, in moving colours."""
            top = float(F.max()) / d
            k0 = math.floor(go) if way > 0 else -math.ceil(go)
            fr = go % 1.0 if way > 0 else (-go) % 1.0
            body = area(F)
            _put(doc, "Bands", _clip(body, clip, AND) if clip else body, C[(first - k0 - 1) % len(C)])
            for i in range(0, math.ceil(top) + 1):
                P = area(F, (i + fr) * d)
                P = _clip(P, clip, AND) if clip else P
                if P:
                    _put(doc, "Bands", P, C[(first + i - k0) % len(C)])
        # the page: the same stripes run outwards from everything
        out = _blur(All, 6)
        n = math.ceil(-float(out.min()) / (d * 1.5)) + 1
        k0, fr = math.floor(go), go % 1.0
        for i in range(n, -1, -1):
            _put(doc, "Bands", area(out, -(i + fr) * d * 1.5), C[(i - k0) % len(C)])
        for (s, F), st in zip(full, stems):
            edge = 0.007
            st_ = np.minimum(st, wave + 0.02 - Y)
            _put(doc, "Bands", area(st_, -edge), C[0])
            nest(st_, None, 2, 1)
            _put(doc, "Bands", area(F, -edge), C[0])
            nest(F, None, 1, 1)
        base = ground
        _put(doc, "Bands", area(base, -0.007), C[0])
        nest(base, None, 1, 1)
        colours = C[1:4] if len(C) > 3 else C
    elif look == "lines":
        nm, bg, l1, body, l2 = pick(lines_, lambda q: q[1])
        doc = Doc(W, H, "#FFFFFF" if want == "white" else bg)
        doc.layer("Lines")
        n = ch([34, 42, 50])
        flow = t * max(1, round(anim.per_loop(2.5))) if anim.t() is not None else 0.0
        flat = np.cos(TAU * (Y * n - flow))
        _put(doc, "Lines", area(flat, 0.35), l1)                              # behind them the stripes are straight

        def striped(F, soft, lift, share):
            h = np.sqrt(np.clip(1 - (1 - np.clip(F / soft, 0, 1)) ** 2, 0, 1))
            most = 0.62 * u / lift                                            # never so steep that a stripe folds back
            for _ in range(int(1 / most) + 2):
                for ax in (0, 1):
                    for z in (1, -1):
                        V = np.roll(h, z, ax)
                        h = np.minimum(h, V + most)
            h = _blur(h, 8)
            A = area(F)
            _put(doc, "Lines", area(F, -0.010), bg)
            _put(doc, "Lines", A, body)
            _put(doc, "Lines", _clip(area(np.cos(TAU * ((Y + lift * h) * n - flow)), share), A, AND), l2)
        for s in S:
            cap = s.cap(X, Y)
            striped(np.minimum(s.stem(X, Y), wave + 0.02 - Y), s.w, 0.030, 0.30)
            striped(s.coat(X, Y, cap, True), s.a * 0.62, 0.11 * s.a / 0.25, 0.0)
        base = ground
        striped(base, 0.09, 0.04, 0.0)
        colours = [body, l2, l1]
    else:
        nm, bgs, C = pick(dither, lambda q: q[1][1])
        bg = bgs[0]
        doc = Doc(W, H, bg)
        doc.layer("Dots")
        px = m / ch([170, 200, 230])
        nx, ny = math.ceil(W / px), math.ceil(H / px)
        ox, oy = (W - nx * px) / 2, (H - ny * px) / 2
        PX, PY = np.meshgrid((ox + (np.arange(nx) + 0.5) * px - W / 2) / m, (oy + (np.arange(ny) + 0.5) * px - H / 2) / m)
        e = px / m
        B = np.array([[0]])
        for _ in range(3):
            B = np.block([[4 * B, 4 * B + 2], [4 * B + 3, 4 * B + 1]])
        B = np.tile((B + 0.5) / 64, (ny // 8 + 1, nx // 8 + 1))[:ny, :nx]
        k = np.full(PX.shape, -1)
        s0 = S[-1]
        glow = np.exp(-((PX - s0.x) ** 2 + (PY - s0.y) ** 2) / (0.62 * max(W, H) / m) ** 2 * 1.6)
        halo = (glow * 1.0 > B)
        Wv = pool + 0.012 * np.sin(7 * PX + TAU * t) + 0.007 * np.sin(13 * PX - TAU * t + 2)

        def dots(F, L, lo, hi):
            f = np.clip((L - lo) / (hi - lo), 0, 1) * (len(C) - 1)
            i = np.floor(f).astype(int)
            i = np.clip(i + ((f - i) > B), 0, len(C) - 1)
            k[F > 0] = i[F > 0]
        base = PY - Wv + mound(PX)
        for s in S:
            cap, stem = s.cap(PX, PY), s.stem(PX, PY)
            L, _g = _light(stem, s.w * 1.1, e)
            shade = np.clip((PY - s.y - s.c) / (0.55 * s.a), 0, 1)
            dots(np.minimum(stem, Wv + 0.03 - PY), L * (0.30 + 0.70 * shade), 0.10, 1.05)
            coat = s.coat(PX, PY, cap, True)
            L, G = _light(coat, 0.055 * s.a / 0.25, e, s.ball(PX, PY), s.a * 0.55)
            k[(coat > -1.6 * e) & (coat <= 0)] = 0                            # a dark line sets it off
            dots(coat, L + 0.6 * np.clip((G - 0.965) / 0.03, 0, 1), 0.10, 1.0)
        L, G = _light(base, 0.05, e)
        k[(base > -1.6 * e) & (base <= 0)] = 0
        dots(base, L + 0.6 * np.clip((G - 0.965) / 0.03, 0, 1), 0.10, 1.0)

        def cells(M, c):
            """Squares that touch, as runs along the rows: no lines between them."""
            R = []
            for j in np.nonzero(M.any(1))[0].tolist():
                z = np.flatnonzero(np.diff(np.concatenate([[0], M[j].astype(int), [0]])))
                for a, b in zip(z[::2].tolist(), z[1::2].tolist()):
                    x0, x1, y0, y1 = (int(q * SC) for q in (ox + a * px, ox + b * px, oy + j * px, oy + (j + 1) * px))
                    R.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
            if R:
                doc.add("Dots", Shape(_to_path(R), fill=c))
        cells((k < 0) & halo, bgs[1])
        for i, c in enumerate(C):
            cells(k == i, c)
        colours = [C[2], C[3], bgs[1]]
    if other:
        return doc, nm, title_look, colours, bg
    many = len(S) > 1
    a = "Mushrooms" if many else "Mushroom"
    inf = _out("melt_shrooms", f"Melting {a}, {nm}", f"Melting {a} Dripping With Liquid, {title_look}, {nm} Colors, Trippy Psychedelic Poster Art", [f"Dripping {a}, {nm}", f"Trippy Melting {a}", f"{title_look} {a}"], "Mushrooms with thick liquid that runs off their caps and drips into a pool.",
               ["mushroom", "melting", "dripping", "liquid", "trippy", "psychedelic", "drip", "slime", "fungi", "poster", "surreal", "retro"] + title_look.lower().split() + nm.lower().split(), colours, bg)
    inf["own_page"] = True
    return doc, inf


def _roll(F, d, u):
    """F moved down by d."""
    k = max(1, round(d / u))
    V = np.roll(F, k, 0)
    V[:k] = F[:k]
    return V


STYLES = {"melt_shrooms": "Melting mushrooms (glossy, striped, op art, dithered)"}
GENERATORS = {"melt_shrooms": melt_shrooms}
