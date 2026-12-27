"""Glass balls and motion illusions together (own designs), in coloured dither.
  orb_illusion - balls of glass before a page that seems to move: in each of them one sees it upside down, small and bent;
                 or the balls themselves are filled with it"""
import math

import numpy as np

from . import anim, params
from .core import Doc, mix
from .geoart import _out
from .geoart62 import Grid
from .geoart67 import _turn
from .geoart76 import _gone, asked

TAU = math.tau
#        name, page, the round of colours
SETS = [("Rainbow", "#7C7C7C", ["#3A0CA8", "#1F55FF", "#1FC8F0", "#8AF078", "#F0D83A", "#FF7A14", "#E01E4A", "#A00A78"]), ("Burning Red", "#5A140C", ["#2A0200", "#8A0A04", "#E00A00", "#FF3A14", "#FF8A1F", "#FFE81F", "#FF9A14", "#E02400"]),
        ("Ocean", "#3A6A84", ["#04143A", "#0A3A8A", "#0F7AD0", "#2AC8E8", "#A8FFF0", "#F4FFFF", "#5AE0D8", "#0F5AA8"]), ("Bubblegum", "#C888B0", ["#5A0F6A", "#C01A9A", "#FF4AB0", "#FF9AC8", "#FFE8F4", "#A8F0F8", "#5AB8F8", "#7A4AE8"]),
        ("Acid", "#4A5A3A", ["#0A2A0A", "#0F7A2A", "#5AE01F", "#D8FF3A", "#FFFFC8", "#FF8AE0", "#C81FA8", "#4A0A6A"]), ("Sunset", "#7A4A5A", ["#1A0A3A", "#5A1470", "#C01F6A", "#FF4A4A", "#FF9A3A", "#FFE08A", "#FF8A5A", "#A01F7A"]),
        ("Black And White", "#8A8A8A", ["#000000", "#2A2A2A", "#6A6A6A", "#B8B8B8", "#FFFFFF", "#D0D0D0", "#8A8A8A", "#3A3A3A"]), ("Gold And Violet", "#6A5470", ["#1A0A3A", "#4A1F9A", "#8A4AE8", "#D8A8FF", "#FFF4D8", "#FFD04A", "#D88A0F", "#5A2A1A"]),
        ("Mint And Coral", "#6A8A84", ["#04302E", "#0F7A6A", "#3AD0A8", "#C8FFE8", "#FFF4E8", "#FFA890", "#F0503A", "#6A1A2A"]), ("Night Neon", "#14122E", ["#05041A", "#2A0F8A", "#6A1FF0", "#E01FE0", "#FF5AA8", "#FFE8A8", "#1FE8E0", "#0F5AC8"])]


def _pattern(rng, kind):
    """-> f(x, y) = (how many bands from the start, colour of the band, which way it seems to go). In heights of the page, from the middle."""
    ch, v = rng.choice, rng.uniform
    s = ch([-1, 1])
    if kind == "rings":
        n = ch([7, 8.5])
        return lambda x, y: (np.hypot(x, y) * n * s, 0.13)
    if kind == "waves":
        n, a, p = ch([7, 9]), v(0.05, 0.085), v(0, TAU)
        return lambda x, y: ((y + a * np.sin(TAU * x * 1.25 + p)) * n * s, 0.12)
    if kind == "whirl":
        n, t = ch([8, 10, 12]), ch([2.0, 3.0])
        return lambda x, y: ((np.arctan2(y, x) / TAU * n + t * np.log(np.hypot(x, y) + 0.02)) * s, 1.0 / n * 2)
    if kind == "rays":
        n = ch([14, 18])
        return lambda x, y: (np.arctan2(y, x) / TAU * n * s, 3.0 / n)
    an, n = ch([0.5, -0.5, 0.9, 0.0]), ch([7, 9])
    return lambda x, y: ((x * math.cos(an) + y * math.sin(an)) * n * s, 0.12)


SAY = {"rings": "Pulsing Rings", "waves": "Rolling Waves", "whirl": "Hypnotic Whirl", "rays": "Turning Rays", "stripes": "Sliding Stripes"}


def orb_illusion(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, bg, C = asked(ch(SETS))
    want = params.get().background
    bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.45), "dark": mix(bg, "#000000", 0.5)}.get(want, bg)
    g = Grid(W, H, bg, 330, 190000)
    m = g.m
    yy, xx = np.mgrid[0:g.rows, 0:g.cols] + 0.5
    X, Y = (xx - g.cols / 2) / m, (yy - g.rows / 2) / m
    w, h = g.cols / m, g.rows / m
    kind = ch(["rings", "waves", "waves", "whirl", "whirl", "rays", "stripes"])
    lay = ch(["one", "one", "grid", "grid", "float", "float", "line", "marbles"])
    ribs = ch(["", "ribs", "across", "tiles"]) if lay == "one" else ""
    pane = 0.0
    if ribs:                                                                  # all of it behind a pane of ribbed glass
        e, pull = 1 / ch([7, 9, 11]), v(1.3, 2.2)
        rib = lambda q: q / e - np.floor(q / e) - 0.5
        an = {"ribs": 0.0, "across": math.pi / 2}.get(ribs)
        if an is None:
            a, b = rib(X), rib(Y)
            X, Y, u = X + a * e * pull, Y + b * e * pull, np.where(np.abs(a) > np.abs(b), a, b)
        else:
            u = rib(X * math.cos(an) + Y * math.sin(an))
            X, Y = X + u * e * pull * math.cos(an), Y + u * e * pull * math.sin(an)
        pane = 0.12 - 0.42 * np.clip(u + 0.16, 0, 1) ** 1.5 - 0.10 * (u < -0.47)
    P = _pattern(rng, kind)
    now = 0.0 if anim.t() is None else _gone(anim.t(), anim.seconds()) / 480
    t = 0.0 if anim.t() is None else anim.t()
    ring = C + [C[0]]
    plain = [mix(bg, "#000000", 0.10), bg]

    def show(M, x, y, light, f=None, gap=None):
        """The pattern at the places (x, y), in the light `light` (1 = as it is), on the cells M."""
        q, step = (f or P)(x, y)
        k = np.floor(q)
        u = q - k
        ph = k * step - now
        ph = np.where(u < 0.12, ph + 0.25, np.where((u > 0.60) & (u < 0.72), ph - 0.25, ph)) % 1.0
        th = (np.indices(M.shape).sum(0) % 2) * 0.5 + 0.25                    # the steps of light are dithered into one another
        lv = [(0.45, 0.0), (0.66, 0.0), (0.84, 0.0), (1.0, 0.0), (1.0, 0.16), (1.0, 0.34)]                # darker ... as it is ... lighter
        i = np.clip(np.floor(np.clip(light + pane, 0, 1) * 5 + th), 0, 5).astype(int)
        for n in np.unique(i[M]):
            on = M & (i == n)
            f_ = lambda c: mix(mix("#0A0418", c, lv[n][0]), "#FFFFFF", lv[n][1])
            g.put(on & (u < 0.72), 0, 0, [f_(c) for c in ring], ph)
            g.put(on & (u >= 0.72), 0, 0, [f_(c) for c in (gap or plain)], np.ones_like(ph))
    # the balls: x, y, radius
    B = []
    if lay == "one":
        B = [(0.0, 0.012 * math.sin(TAU * t), v(0.30, 0.36))]
    elif lay == "grid":
        n = ch([2, 3])
        nx, ny = max(1, round(w * n)), max(1, round(h * n))
        if nx * ny < 3:
            nx, ny = (3, 1) if w > h else (1, 3)
        r = min(w / nx, h / ny) * 0.40
        B = [((i + 0.5) * w / nx - w / 2, (j + 0.5) * h / ny - h / 2, r) for i in range(nx) for j in range(ny)]
    elif lay == "line":                                                       # along the page, small to large to small, rolling on
        n = 7
        for i in range(n):
            f = (i + _turn(4) % 1.0) / n
            r = 0.055 + 0.17 * math.sin(math.pi * f) ** 1.6
            a = max(w, h) * (f - 0.5) * 1.18
            B.append((a, 0.05 * math.sin(TAU * f), r) if w >= h else (0.05 * math.sin(TAU * f), a, r))
        B.sort(key=lambda q: q[2])
    else:
        for _ in range(3000):
            r = v(0.06, 0.22) if lay == "float" else v(0.10, 0.17)
            x, y = v(-w / 2, w / 2), v(-h / 2, h / 2)
            if all(math.hypot(x - a, y - b) > (r + q) * (1.16 if lay == "float" else 1.05) for a, b, q in B):
                B.append((x, y, r))
            if len(B) >= (9 if lay == "float" else 26) * max(1.0, w * h) ** 0.8:
                break
        B = [(x + 0.016 * math.sin(TAU * (t + i * 0.37)), y + 0.022 * math.sin(TAU * (t + i * 0.23)), r) for i, (x, y, r) in enumerate(B)]
    # the page, with the balls' shadows on it
    dark = np.zeros_like(X)
    for x, y, r in B:
        d = np.hypot((X - x - 0.10 * r) / 1.02, (Y - y - 0.24 * r) / 1.0) / r
        dark = np.maximum(dark, np.clip((1.22 - d) / 0.40, 0, 1))
        d = np.hypot(X - x - 0.16 * r, Y - y - 0.52 * r) / r                  # and the light they gather in it
        dark = dark - 0.55 * np.clip(1 - d / 0.62, 0, 1) * (np.hypot(X - x, Y - y) > r)
    base = np.clip(0.62 - 0.42 * dark, 0, 1)
    solid = lay == "marbles"
    if solid:                                                                 # a calm page: the balls hold the pattern
        ground = [mix(bg, C[0], 0.55), mix(bg, C[0], 0.25), bg, mix(bg, "#FFFFFF", 0.18)]
        g.bg, g.ramps[0], g.V = bg, ground, np.clip(0.86 + pane - 0.62 * dark - 0.5 * np.hypot(X / w, Y / h) ** 2, 0, 1)
        kinds = [_pattern(rng, q) for q in ("rings", "waves", "whirl", "rays", "stripes")]
    else:
        show(np.ones_like(X, bool), X, Y, base)
    for i, (x, y, r) in enumerate(B):
        a, b = (X - x) / r, (Y - y) / r
        d = np.hypot(a, b)
        M = d < 1
        if not M.any():
            continue
        z = np.sqrt(np.clip(1 - d * d, 0, 1))
        bend = np.arcsin(np.clip(d, 0, 0.9999)) / np.maximum(d, 1e-6)
        lit = 0.62 - 0.30 * np.clip((d - 0.72) / 0.28, 0, 1) ** 1.5 + 0.34 * np.clip((a * 0.45 + b * 0.75) * d - 0.38, 0, 1) * 2 - 0.16 * np.clip(-(a * 0.5 + b * 0.8), 0, 1)
        if solid:
            f = kinds[i % len(kinds)]
            show(M, a * bend * 0.36, b * bend * 0.36, np.clip(lit + 0.12 * z, 0, 1), f, [mix(C[0], "#000000", 0.3), C[0]])
        else:                                                                 # one looks through it: upside down, and all of the page in it
            k = 1.05 * r + 0.16
            show(M, x - a * bend * k, y - b * bend * k, np.clip(lit, 0, 1))
        e = 1.0 / (r * m)
        g.put(M & (d > 1 - 1.1 * e), 0, 0, [mix(C[0], "#05020F", 0.4)] * 2)
        g.put(M & (d < 1 - 1.4 * e) & (d > 1 - 2.6 * e) & (b > 0.35), 0, 0, [mix(C[4], "#FFFFFF", 0.5)] * 2)
        an = np.arctan2(b, a)                                                 # a window mirrored in it, and a small light below
        for lo, hi, a0, a1 in ((0.70, 0.86, -2.62, -2.02), (0.70, 0.86, -1.94, -1.72)):
            g.put(M & (d > lo) & (d < hi) & (an > a0) & (an < a1), 0, 0, ["#FFFFFF"] * 2)
        q = np.hypot(a - 0.50, b - 0.56)
        g.put(M & (q < 0.075), 0, 0, [mix(C[4], "#FFFFFF", 0.65)] * 2)
    doc = Doc(W, H, g.bg)
    g.finish(doc)
    how = {"one": "Crystal Ball", "grid": "Grid Of Glass Balls", "float": "Floating Glass Orbs", "line": "Rolling Glass Orbs", "marbles": "Glass Marbles"}[lay]
    how += {"": "", "tiles": " Behind Glass Blocks"}.get(ribs, " Behind Ribbed Glass")
    what = "Swirling Motion Patterns" if solid else SAY[kind]
    title = f"{how} {'Filled With' if solid else 'Over'} {what}, {nm} Colors, Motion Illusion With Glass Refraction, Dithered Hypnotic Optical Art Background"
    inf = _out("orb_illusion", f"{how} Illusion {nm}", title, [f"{how}, {what}", f"{nm} Glass Orbs", "Refracted Optical Illusion"], "Balls of glass before a pattern that stands still and seems to move.",
               ["glass", "orb", "sphere", "crystal ball", "refraction", "lens", "optical illusion", "motion illusion", "hypnotic", "op art", "dither", "psychedelic", "marble", "3d"] + nm.lower().split(), [C[1], C[4], C[6]], bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"orb_illusion": "Glass balls over patterns that seem to move"}
GENERATORS = {"orb_illusion": orb_illusion}
