"""Dithered eyeballs (own designs): eyes that look about over running colours, in square pixels and a few inks.
  dot_eyes  - round a psychedelic metal lettering
  eye_swarm - a page full of them, all after the same thing
Painted small as in vsg/geoart98.py, then every pixel is set to one of two inks of the palette by an ordered dither."""
import math

import numpy as np
from PIL import Image

from . import anim, params, picks, sway, press
from .core import Doc, Shape, polygon
from .geoart61 import _out, _pixels
from .geoart76 import _gone
from .geoart92 import grind_haze
from .geoart98 import BALLS, N, Glass, _jumps, _leaps, _paint, _spots, _still
from .retro3d import BAYER

TAU = math.tau
_KEPT = {}
# name, darkest, lightest, the colours that run, red threads
INKS = [("Acid Rainbow", "#14062B", "#FFF8E1", ["#FF2E88", "#FF8A00", "#FFE600", "#2BE36A", "#16C7FF", "#7A3CFF"], "#E8203C"),
        ("Acid Rainbow", "#14062B", "#FFF8E1", ["#FF2E88", "#FF8A00", "#FFE600", "#2BE36A", "#16C7FF", "#7A3CFF"], "#E8203C"),
        ("Toxic Green", "#04140C", "#F6FFE2", ["#0A5A36", "#23C552", "#C8FF2E", "#23C552"], "#FF3D6E"),
        ("Blood Red", "#140307", "#FFEFD6", ["#4E0913", "#C2142B", "#FF6A3C", "#FFC46B", "#FF6A3C", "#C2142B"], "#C2142B"),
        ("Vapor Pink And Violet", "#150B33", "#FFF3FB", ["#3B1E8F", "#8A3BFF", "#FF5CC8", "#FFC2A8", "#5CE1FF"], "#F0356E"),
        ("Orange And Teal", "#06181F", "#FFF4DF", ["#07505C", "#16B3A6", "#FFD27A", "#FF7A2B"], "#E8362E"),
        ("Black And White", "#0B0A0C", "#F7F2E6", ["#0B0A0C", "#F7F2E6", "#0B0A0C", "#F7F2E6"], "#0B0A0C")]


def _rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def _pairs(pal):
    """For every colour (32 steps each way): the two inks that mix it best, and how much of the second."""
    key = tuple(pal)
    if key not in _KEPT:
        P = np.array([_rgb(c) for c in pal], np.float32)
        q = (np.arange(32, dtype=np.float32) + 0.5) * 8
        C = np.stack(np.meshgrid(q, q, q, indexing="ij"), -1).reshape(-1, 3)
        best, I, J, T = np.full(len(C), 1e12, np.float32), np.zeros(len(C), np.uint8), np.zeros(len(C), np.uint8), np.zeros(len(C), np.float32)
        lum = P @ np.array([0.3, 0.59, 0.11], np.float32)
        for i in range(len(P)):
            for j in range(len(P)):
                if lum[i] >= lum[j] and i != j:
                    continue
                d = P[j] - P[i]
                n = float((d * d).sum())
                t = np.clip(((C - P[i]) @ d) / max(n, 1.0), 0, 1)
                e = ((C - P[i] - t[:, None] * d) ** 2).sum(1) + 0.42 * n * t * (1 - t)      # inks that lie close are better than two far ones
                on = e < best
                best[on], I[on], J[on], T[on] = e[on], i, j, t[on]
        _KEPT[key] = I, J, T
    return _KEPT[key]


def _set(img, pal):
    """The number of the ink of every pixel."""
    I, J, T = _pairs(pal)
    q = np.asarray(img).astype(np.int32) >> 3
    k = q[..., 0] * 1024 + q[..., 1] * 32 + q[..., 2]
    r, c = k.shape
    th = np.tile(BAYER, (r // 8 + 1, c // 8 + 1))[:r, :c] * 0.97 + 0.015
    return np.where(T[k] > th, J[k], I[k])


def _ring(C):
    """The running colours as a round of N."""
    P = np.array([_rgb(c) for c in C], float)
    x = np.arange(N) * len(P) / N
    i = x.astype(int)
    f = x - i
    f = (f * f * (3 - 2 * f))[:, None]
    q = P[i] + (P[(i + 1) % len(P)] - P[i]) * f
    return ["#%02X%02X%02X" % tuple(int(round(a)) for a in c) for c in q]


class Swarm(Glass):
    """Eyes all over the page, one or a few of them huge."""

    def __init__(o, rng, W, H):
        o.W, o.H, o.m, o.kind, o.how = W, H, min(W, H), "eye", "Swarm"
        o.kinds = ["eye"] * 64
        w, h, v, ch = W / o.m, H / o.m, rng.uniform, rng.choice
        o.turn = [(rng.random(), rng.random(), ch([-1, 1]), v(0, TAU)) for _ in range(64)]
        A, k = [], anim.per_loop(6)
        lead = ch([1, 1, 2, 3])
        if lead == 1:
            r = v(0.30, 0.37)
            A.append((v(-0.12, 0.12) * w, v(-0.06, 0.06) * h, r))
        for i in range(9000):
            big = {1: 0.0, 2: 0.27, 3: 0.21}[lead] if i < 200 and lead > 1 and len(A) < lead else 0.170 if i < 700 else 0.115 if i < 2200 else 0.070 if i < 5000 else 0.042
            r = v(0.70, 1.0) * big
            x, y = v(-w / 2 - 0.3 * r, w / 2 + 0.3 * r), v(-h / 2 - 0.3 * r, h / 2 + 0.3 * r)
            if r > 0.01 and all(math.hypot(x - a, y - b) > r + q + 0.026 for a, b, q in A):
                A.append((x, y, r))
            if len(A) >= 60 * w * h / 1.78:
                break
        o.R = [q[2] for q in A]
        o.home = [(W / 2 + q[0] * o.m, H / 2 + q[1] * o.m) for q in A]
        S = [(v(0, 1), ch([-1, 1])) for _ in A]
        o.where = lambda t: [(x + 0.010 * math.sin(TAU * (k * t * g + c)), y + 0.010 * math.cos(TAU * (k * t * g + c))) for (x, y, _r), (c, g) in zip(A, S)]
        o.fly = v(0, 1), ch([(1, 2), (2, 1), (2, 3), (1, 1)]), anim.per_loop(9)

    def gaze(o, i, x, y, t):
        a, (p, q), k = o.fly                                                  # something flies about over the page: they all watch it
        if _jumps(int(a * 1e6)):                                              # it leaps about, and they all leap after it, each a moment later
            own, n = int(a * 1e9), anim.per_loop(1.05)
            m_, n_, f = _leaps(own, 1.05, 0.13 * o.turn[i % 64][0])
            at = [(o.W * (0.5 + 0.48 * u), o.H * (0.5 + 0.46 * v)) for u, v in (_spots(own, n)[j] for j in (m_, n_))]
            x, y = o.home[i]                                                  # (seen from where the eye is at home: it sways a little, its look does not)
            ends = []
            for fx, fy in at:
                dx, dy = (fx - x) / o.m, (fy - y) / o.m
                d = math.hypot(dx, dy) + 1e-9
                w = 0.60 * d / (d + 0.28)
                ends.append((w * dx / d, w * dy / d))
            return ends[0][0] + (ends[1][0] - ends[0][0]) * f, ends[0][1] + (ends[1][1] - ends[0][1]) * f
        fx, fy = o.W / 2 + 0.44 * o.W * math.sin(TAU * (k * p * t + a)), o.H / 2 + 0.42 * o.H * math.sin(TAU * (k * q * t + a * 1.7))
        b, c, g, _e = o.turn[i % 64]
        dx, dy = (fx - x) / o.m + 0.05 * math.sin(TAU * (2 * k * t + b)), (fy - y) / o.m + 0.05 * math.sin(TAU * (2 * k * g * t + c))
        d = math.hypot(dx, dy) + 1e-9
        w = 0.60 * d / (d + 0.28)
        return w * dx / d, w * dy / d


def _field(rng, W, H):
    """Running colours without a word: (rounds of colour, offset, cell) as grind_haze gives them, and what it is."""
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    px, e = m / 150, 4
    cols, rows = math.ceil(W / px) + 2 * e, math.ceil(H / px) + 2 * e
    Y, X = (np.arange(rows) - e + 0.5)[:, None] * px / m - H / m / 2, (np.arange(cols) - e + 0.5)[None] * px / m - W / m / 2
    how = ch(["rings", "whirl", "liquid", "rays"])
    r, a = np.hypot(X, Y) + 1e-6, np.arctan2(Y, X)
    soft = np.sqrt(r * r + 0.02)
    if how == "rings":
        F = 1.5 * soft + 0.10 * np.sin(ch([5, 6, 8]) * a) * np.clip(r / 0.5, 0, 1)
    elif how == "whirl":
        F = 0.9 * soft + 0.42 * np.sin(ch([2, 3]) * a + ch([-1, 1]) * 7.0 * soft) * np.clip(r / 0.25, 0, 1)
    elif how == "rays":
        F = 0.50 * np.sin(ch([4, 5, 7]) * a + ch([-1, 1]) * 2.4 * soft) * np.clip(r / 0.30, 0, 1) + 0.25 * soft
    else:
        F = 0.7 * soft
        for _ in range(5):
            w, z, q = v(2.5, 6.0), v(0, TAU), v(0, TAU)
            F = F + 0.8 / w * np.sin(w * (X * math.cos(z) + Y * math.sin(z)) + q + 1.3 * np.sin(w * 0.6 * (Y * math.cos(z) - X * math.sin(z)) + 2 * q))
    return (np.broadcast_to(F, (rows, cols)).astype(np.float64).copy(), e, px), how


def _page(rng, W, H, key, make):
    """The design in pixels. make(rng, tilt) -> (F, bare, the balls, under, info)."""
    tilt = anim.TILT.get() if anim.t() is not None else None
    state = (key, rng.getstate(), W, H, anim.seconds(), repr(params.get()), bool(tilt))
    if _KEPT.get("design", (None,))[0] != state:
        want = params.get().background
        nm, dark, light, C, red = rng.choice(INKS)
        if picks.get("back") or picks.one("page"):
            C = picks.loop(picks.get("back")) if picks.get("back") else C
            nm, dark = picks.name(picks.get("back")) if picks.get("back") else nm, picks.one("page") or dark
        fine = rng.choice([180, 216, 216, 270] if key == "eye_swarm" else [216, 270, 270])      # (letters need the finer ones)
        got = make(rng, tilt, (nm, dark, light, C, red))
        _KEPT["design"] = state, (nm, dark, light, C, red, fine, want), got, rng.getstate()
    _s, (nm, dark, light, C, red, fine, _w), (F, bare, glass, under, inf), after = _KEPT["design"]
    rng.setstate(after)
    t = anim.t()
    px = glass.m / fine
    cols, rows = math.ceil(W / px - 1e-6), math.ceil(H / px - 1e-6)
    pal = list(dict.fromkeys([dark, light, red] + C + ([] if nm == "Black And White" else ["#8E7490"])))
    ring = _ring(C if key != "eye_swarm" or nm != "Black And White" else [dark, "#93908C", dark, "#625E5C"])      # (white eyes need a page that is darker)

    def cells():
        k = 3
        im = _paint(state, F, ring, dark if bare else ring[0], glass.now(t or 0.0), glass, 0.0 if t is None else _gone(t, anim.seconds()) / N, cols * k, rows * k, under, tilt, t or 0.0)
        return _set(im.resize((cols, rows), Image.BOX), pal)

    doc = Doc(W, H, dark)
    if t is not None or anim.QUICK.get():
        z = glass.m * 1e-5 * (1 + (t or 0.0))
        doc.add("Pixels", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=light))
        rgb = np.array([_rgb(c) for c in pal], np.uint8)

        def paint(w, h):
            q = min(w, h) / fine                                              # the pixels of the picture: whole ones where it can be
            n = max(1, math.ceil(q - 1e-6))
            a = np.repeat(np.repeat(rgb[cells()], n, 0), n, 1)
            im = Image.fromarray(a)
            if abs(q - n) > 1e-6:
                im = im.resize((round(cols * q), round(rows * q)), Image.BOX)
            return im.crop((0, 0, w, h))
        doc.paint = paint
    else:
        _pixels(doc, "Pixels", cells(), px, pal, W, H)
    if key == "dot_eyes" and press.wanted():
        from .geoart98 import _cover_of
        B = glass.now(t or 0.0)
        if tilt:
            from . import sway
            B = [(a, b, r * k, i) for x, y, r, i in B for a, b, k in [sway.lift(x, y, 0.03 * glass.m + r, *tilt, W, H)]]
        press.over(doc, press.plan(state[1], True), lambda w, h: _cover_of(under, w, h, W, tilt), B)
    return doc, dict(inf)


def dot_eyes(rng, W, H, pal=None):
    def make(rng, tilt, ink):
        under, inf = _still(grind_haze, rng, W, H, sway.ROOM if tilt else 1.0)
        word = inf["title_parts"][0].split(" In Psychedelic")[0]
        glass = Glass(rng, W, H, "eye")
        what = {"eye": "Bloodshot Eyeballs"}.get(glass.kind, BALLS[glass.kind][0])
        title = f"{word} In Dithered Grindcore Lettering With {what}, {ink[0]} Pixels, Trippy Extreme Metal Typography, Retro Bitmap Background"
        inf = _out("dot_eyes", f"{word} Dithered Eyeball Metal Lettering", title, [f"{word} Eyeball Metal Lettering", "Dithered Eyeballs", "Trippy Pixel Metal Lettering"],
                   f"The word {word} in grindcore lettering among eyeballs, all in an ordered dither.",
                   ["eyeballs", "eyes", "dither", "pixel", "bitmap", "metal", "grindcore", "psychedelic", "trippy", "retro", "weird", "bloodshot", "lettering", ink[0].lower()], ink[3][:3], ink[1])
        inf["own_page"] = True
        return under.paint, False, glass, under, inf
    return _page(rng, W, H, "dot_eyes", make)


def eye_swarm(rng, W, H, pal=None):
    def make(rng, tilt, ink):
        F, how = _field(rng, W, H)
        what = {"rings": "Rippling Rings", "whirl": "A Hypnotic Whirl", "rays": "Twisting Rays", "liquid": "Liquid Waves"}[how]
        title = f"Dithered Eyeballs Over {what} In {ink[0]}, Bloodshot Eyes Staring Everywhere, Trippy Retro Pixel Art, Weird Bitmap Background"
        inf = _out("eye_swarm", "Dithered Eyeballs", title, ["Dithered Eyeballs", "Staring Eyes Pixel Art", "Trippy Bloodshot Eyes"], "A page full of eyeballs over running colours, all in an ordered dither.",
                   ["eyeballs", "eyes", "staring", "dither", "pixel", "bitmap", "psychedelic", "trippy", "retro", "weird", "bloodshot", "surreal", "hypnotic", ink[0].lower()], ink[3][:3], ink[1])
        inf["own_page"] = True
        return F, False, Swarm(rng, W, H), None, inf
    return _page(rng, W, H, "eye_swarm", make)


STYLES = {"dot_eyes": "Dithered eyeballs round trippy grindcore"}
GENERATORS = {"dot_eyes": dot_eyes}
SWARM = {"eye_swarm": "Dithered eyeballs all over"}
SWARMS = {"eye_swarm": eye_swarm}
