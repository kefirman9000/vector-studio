"""A liquid visualizer (own designs): one long rainbow, poured into water that whirls. The water is worked out as it would flow: a dozen
eddies that drift and pull at one another's streams, and every place shows the colour that the current has carried there. No outlines.
For videos every picture is painted straight from the current (doc.paint), and the current runs in a loop."""
import math

import numpy as np
import pyclipper as pc
from PIL import Image

from . import anim, metalfin, ownlogo, params
from .core import Doc, Shape, polygon
from .geoart import AND, _out, _put
from .geoart69 import _areas
from .geoart76 import _colour, _gone, asked
from .geoart92 import HAZE, LOOKS, _logo, _plain, _soft
from .overprint import SC, _clip, _polys

TAU = math.tau
#          name, page, colours of the round. The dark ones here may stand: in water there is nothing for them to outline
DEEP = [("Oil Slick", "", ["#0A0A2A", "#2A1F9A", "#1F8AE0", "#1FE0C0", "#E8F05A", "#FF7A3A", "#E01F8A", "#4A0F6A"]), ("Blacklight", "", ["#05030F", "#3A0FA0", "#B01FF0", "#FF3AB0", "#FF9A5A", "#FF3A7A", "#7A1FE0", "#120A3A"]),
        ("Deep Sea", "", ["#02081F", "#06306A", "#0A7AC0", "#1FD8D0", "#C8FFE8", "#3AE0B0", "#0A8AA8", "#063A5A"]), ("Magma", "", ["#120206", "#5A0A1E", "#C81F1F", "#FF6A1F", "#FFD84A", "#FF8A2A", "#D82A2A", "#4A0A2A"])]


class Water:
    """The current: eddies that wander round, and a slow swell under them. Everything comes round again at the end of the loop."""

    def __init__(s, st, w, h, wild):
        s.w, s.h = w, h
        n = max(7, round(6.5 * w * h + 4))
        s.P = np.stack([st.uniform(-0.08, w + 0.08, n), st.uniform(-0.08, h + 0.08, n)], 1)
        s.G = np.where(np.arange(n) % 2, 1, -1) * st.uniform(0.030, 0.066, n) * wild       # every other one turns the other way
        s.c = st.uniform(0.09, 0.17, n)                                       # how wide its calm middle is
        s.o, s.q, s.ph = st.uniform(0.08, 0.22, n), np.where(st.random(n) < 0.5, 1, -1), st.uniform(0, TAU, (n, 3))
        s.per = st.choice([7.0, 9.0, 12.0], (n, 2))
        s.S = [(st.uniform(1.6, 4.4), st.uniform(0, TAU), st.uniform(0, TAU), st.uniform(0.020, 0.050) * wild, st.choice([8.0, 11.0]) * st.choice([-1, 1])) for _ in range(4)]
        k = 84
        s.k, s.gx, s.gy = k, math.ceil(w * k) + 13, math.ceil(h * k) + 13
        s.X, s.Y = np.meshgrid((np.arange(s.gx) - 6) / k, (np.arange(s.gy) - 6) / k)

    def speed(s, sec, secs, live):
        """How fast the water runs at a coarse grid of places, at that second."""
        rate = (lambda p: anim.per_loop(abs(p)) / secs * math.copysign(1, p)) if live else (lambda p: 1 / p)
        U, V = np.zeros_like(s.X), np.zeros_like(s.X)
        for i in range(len(s.P)):
            a, b = TAU * rate(s.per[i, 0]) * sec, TAU * rate(s.per[i, 1]) * sec
            x, y = s.P[i, 0] + s.o[i] * math.cos(s.q[i] * a + s.ph[i, 0]), s.P[i, 1] + s.o[i] * math.sin(s.q[i] * a + s.ph[i, 1])
            g = s.G[i] * (1 + 0.35 * math.sin(b + s.ph[i, 2]))
            dx, dy = s.X - x, s.Y - y
            r = g / (dx * dx + dy * dy + s.c[i] ** 2)
            U -= dy * r
            V += dx * r
        for f, d, p, a, per in s.S:
            z = np.cos(f * (s.X * math.cos(d) + s.Y * math.sin(d)) + p + TAU * rate(per) * sec) * a * 1.6
            U -= math.sin(d) * z
            V += math.cos(d) * z
        return U, V

    def back(s, x, y, now, long, secs, live, steps=26):
        """Where the water that is at (x, y) now was so many seconds ago."""
        dt = long / steps
        x, y = x.copy(), y.copy()

        def at(F, x, y):
            a, b = np.clip(x * s.k + 6, 0, s.gx - 1.001), np.clip(y * s.k + 6, 0, s.gy - 1.001)
            i, j = a.astype(np.int32), b.astype(np.int32)
            a, b = a - i, b - j
            F = F.astype(np.float32).ravel()
            q = j * s.gx + i
            return (F[q] * (1 - a) + F[q + 1] * a) * (1 - b) + (F[q + s.gx] * (1 - a) + F[q + s.gx + 1] * a) * b
        for k in range(steps):                                                # half a step to feel the current, then the whole one
            U, V = s.speed(now - (k + 0.5) * dt, secs, live)
            mx, my = x - at(U, x, y) * dt / 2, y - at(V, x, y) * dt / 2
            x, y = x - at(U, mx, my) * dt, y - at(V, mx, my) * dt
        return x, y


_SEEN = {}


def liquid_mind(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    w, h = W / m, H / m
    nm, _bg, C = asked(ch(HAZE[:2] * 2 + HAZE[2:5] + DEEP))
    typed = params.typed().strip()
    logo = rng.random() < 0.3
    word = ch(metalfin.WORDS)
    if typed or params.get().logo and ownlogo.rings(params.get().logo):       # a word or a logo of the user's own
        logo, word = True, typed or "CUSTOM LOGO"
    if logo and nm in ("Pastel Rainbow", "Cotton Candy") and asked(None) is None:      # letters need colours that stand apart
        nm, _bg, C = ch(HAZE[:2] + DEEP)
    look, how = ch([q for q in LOOKS if q != "metal_web"]), ch(["ribbons", "ribbons", "rings", "tides"])
    lr = rng.getrandbits(32)
    st = np.random.default_rng(rng.getrandbits(32))
    wild, long = v(0.85, 1.2), v(3.6, 5.0)
    water = Water(st, w, h, wild)
    d0, f0, p0 = v(0, TAU), v(1.5, 2.3), st.uniform(0, TAU, 4)
    cx, cy = w * v(0.3, 0.7), h * v(0.3, 0.7)
    live = anim.t() is not None
    secs = anim.seconds()
    # ---- the current
    e = 4
    quick = live or anim.QUICK.get()                                          # painted, not drawn: see export.render
    px = 1 / (190 if quick else 210)
    cols, rows = math.ceil(w / px) + 2 * e, math.ceil(h / px) + 2 * e
    X, Y = np.meshgrid(((np.arange(cols) - e + 0.5) * px).astype(np.float32), ((np.arange(rows) - e + 0.5) * px).astype(np.float32))
    a, b = water.back(X, Y, (anim.t() or 0.0) * secs, long, secs, live)
    if how == "rings":                                                        # what was poured in: rings, stripes, or slow tides
        F = f0 * 1.5 * np.sqrt((a - cx) ** 2 + (b - cy) ** 2 + 0.01)
    elif how == "ribbons":
        F = f0 * (a * math.cos(d0) + b * math.sin(d0)) + 0.16 * np.sin(5 * (b * math.cos(d0) - a * math.sin(d0)) + p0[0])
    else:
        F = 0.62 * np.sin(3.1 * a + p0[0]) + 0.62 * np.sin(3.4 * b + p0[1]) + 0.5 * np.sin(2.6 * (a + b) + p0[2]) + 0.4 * f0 * a
    F = _soft(F, 1)
    if logo:                                                                  # the letters bend the colours, like a drop of clear glass
        import random
        key = (lr, look, word, W, H, cols, params.get().logo, params.get().logo_thorns)
        if key not in _SEEN:
            _SEEN.clear()
            _SEEN[key] = _glow(_logo(random.Random(lr), W, H, look, word) if params.get().logo else _plain(random.Random(lr), word), W, H, cols, rows, px * m, e)
        glow = _SEEN[key]
        near = np.clip(_soft(glow, 10) * 2.6, 0, 1)
        F = F + (_soft(F, 60) - F) * 0.93 * near - 0.48 * glow                # round them the water is calmer: they can be read
    F = F[2:-2, 2:-2]
    n = 480
    ring = _colour(C, n)
    runs = _gone(anim.t(), secs) / n / 3 if live else 0.0                     # the round of colours itself turns slowly too
    runs = round(runs / max(1e-9, anim.t()) + 1e-6) * anim.t() if live and anim.t() > 0 else 0.0
    doc = Doc(W, H, C[0])
    doc.layer("Liquid")
    if quick:
        z = m * 1e-5 * (1 + (anim.t() or 0.0))
        doc.add("Liquid", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=ring[0]))
        doc.paint = (F - runs, (e - 2 - 0.5) * 1.0, px * m)
    else:
        step = 4
        page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
        lo, hi = math.floor(F.min() * n / step), math.ceil(F.max() * n / step)
        _put(doc, "Liquid", page, ring[(lo * step) % n])
        q = (2 - e + 0.5) * px * m
        for i in range(lo + 1, hi):
            G = _areas(F - i * step / n, 0.0, px * m, q, q)
            G = pc.CleanPolygons(G, m * 0.0003 * SC) if G else []
            G = [r for r in G if len(r) > 2 and abs(pc.Area(r)) > (0.0018 * m * SC) ** 2]
            if G:
                G = _clip(G, page, AND)
                _put(doc, "Liquid", G, ring[(i * step) % n])
    nice = word.title()
    say = {"ribbons": "Marbled Ribbons Of Color", "rings": "Whirling Rings Of Color", "tides": "Swirling Tides Of Color"}[how]
    if logo:
        title = f"{nice} In Trippy Liquid Lettering, {say}, {nm} Fluid Gradient, Psychedelic Extreme Metal Typography, Hypnotic Swirling Background"
    else:
        title = f"Liquid Rainbow Visualizer, {say}, {nm} Fluid Gradient, Psychedelic Swirling Paint, Trippy Hypnotic Abstract Background"
    inf = _out("liquid_mind", f"{nice + ' ' if logo else ''}{nm} Liquid Visualizer", title, [f"{nm} Fluid Gradient", "Psychedelic Liquid Swirls", "Trippy Marbled Colors"], "A rainbow poured into whirling water: every place shows the colour that the current has carried there.",
               ["liquid", "fluid", "visualizer", "psychedelic", "trippy", "gradient", "swirl", "marbled", "rainbow", "hypnotic", "flow", "waves", "abstract", "background", "smooth", "music", nm.lower()] + (["lettering", "metal", "typography"] + word.lower().split() if logo else []), [C[1], C[3], C[5]], C[0])
    inf["own_page"] = True
    return doc, inf


def _glow(U, W, H, cols, rows, px, e):
    """The logo as soft light on a grid: 1 in the letters, 0 far from them."""
    from PIL import ImageDraw
    x0, y0, x1, y1 = metalfin.bounds(U)
    f = min(0.86 * W * SC / (x1 - x0), 0.66 * H * SC / (y1 - y0))
    k = 3
    a = np.zeros((rows * k, cols * k), int)
    for r in U:
        t = Image.new("1", (cols * k, rows * k), 0)
        ImageDraw.Draw(t).polygon([((W / 2 + (x - (x0 + x1) / 2) * f / SC) / px * k + e * k, (H / 2 + (y - (y0 + y1) / 2) * f / SC) / px * k + e * k) for x, y in r], fill=1)
        a += np.asarray(t).astype(int) * (1 if pc.Orientation(r) else -1)
    ink = (a != 0).reshape(rows, k, cols, k).mean((1, 3))
    return 0.6 * _soft(ink, 1) + 0.25 * _soft(ink, 2) + 0.15 * _soft(ink, 5)


def painted(doc, w, h):
    """The picture of doc.paint, w x h pixels: a field in rounds of colour, read off a smooth scale."""
    F, off, cell = doc.paint
    ring = next(sh.fill.ring for _n, L in doc.layers for sh in L if hasattr(sh.fill, "ring"))
    lut = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in ring], np.float32)
    k = 8
    t = np.arange(len(ring) * k) / k
    i = t.astype(int)
    lut = lut[i] + (np.roll(lut, -1, 0)[i] - lut[i]) * (t - i)[:, None]
    x0, x1 = off + 0.5, off + 0.5 + doc.width / cell
    y1 = off + 0.5 + doc.height / cell
    im = Image.fromarray(F.astype(np.float32), "F").resize((w, h), Image.BICUBIC, (x0, x0, x1, y1))
    q = np.asarray(im) * len(lut)
    # what stands between two levels is spread evenly over the pixels, in a pattern that lies still
    y, x = np.mgrid[0:h, 0:w]
    grain = ((x * 0.7548776662 + y * 0.5698402910) % 1.0).astype(np.float32)
    P = lut[np.floor(q).astype(np.int64) % len(lut)] + grain[..., None]
    return Image.fromarray(np.clip(P, 0, 255).astype(np.uint8))


STYLES = {"liquid_mind": "Liquid rainbow visualizer (type a word)"}
GENERATORS = {"liquid_mind": liquid_mind}
