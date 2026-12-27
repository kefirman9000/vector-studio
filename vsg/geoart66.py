"""More lava (own designs), all of it alive in a video:
  lava_type   - big glass letters with wax rising in them
  lava_glass  - hearts, stars, bottles, mushrooms... filled like a lava lamp
  lava_tanks  - isometric glass tanks, the wax goes round the corner
  lava_layers - curtains of wax one behind another, each in its own colour"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import wordbank as _wb
from . import anim, params
from .core import Doc, luminance, mix
from .geoart import _out
from .geoart5 import _letter
from .geoart61 import _soft
from .geoart62 import LAVA, Grid, _float, _melt, _shadow, _sun
from .overprint import SC
from .wax import SOFT, lamp

TAU = math.tau
ROOMS = ["#14101F", "#2A1748", "#12263F", "#F7EBDC", "#FFB84A", "#E8506A", "#1F6F6A", "#F3E3FA", "#3D5BFF", "#C8F03C", "#FF9EC6", "#0F3A3A"]


def _wax_in(rng, w, h, m, L, size=1.0, pools=(True, True), busy=1.0, soft=SOFT):
    """Wax in a box of w x h cells: pools, and lumps on their way between them. m: the scale. Whole rounds in a loop, so it closes.
    -> where it is, how light (0..1)."""
    v, live = rng.uniform, anim.t() is not None
    t = anim.t() if live else v(0, 1)
    slow = anim.per_loop(9) if live else 1
    B = []
    n = max(2, round(w / (m * 0.12)))
    for i in range(-1, n + 2):
        for e, on in ((1, pools[0]), (0, pools[1])):
            x, r, p = w * (i + 0.5) / n + v(-0.02, 0.02) * m, m * v(0.10, 0.15) * size, v(0, 1)
            if on:
                B.append((x, (h + m * 0.02 if e else -m * 0.06) + m * 0.018 * math.sin(TAU * (t * slow * 2 + p)), r * (1 if e else 0.9)))
    B += lamp(rng, w, h, m, size, busy, 0.03 * m if pools[1] else -0.05 * m, h - 0.08 * m if pools[0] else h + 0.05 * m)
    M, F, lum, gl = _melt(B, w, h, m, L, m * soft * m)
    ty = np.mgrid[0:h, 0:w][0] / h
    val = np.clip(0.1 + 0.36 * ty + 0.5 * lum + 0.2 * np.clip(F[1], 0, 1) * (0.3 + ty), 0, 0.84)
    return M, np.clip(val + gl * (1 - val), 0, 1)


def _juice(top, bot, C):
    dark = luminance(top) < 0.25
    return [mix(top, "#000000", 0.3 if dark else 0.08), top, mix(top, bot, 0.5), bot, mix(bot, C[3], 0.45)]


def _mask(g, polys, x, y, k=3):
    """Rings [(x, y)...] in cells as a clean mask (the page's size), laid at (x, y): later ones that lie inside are holes."""
    im = Image.new("L", (g.cols * k, g.rows * k), 0)
    for hole, r in polys:
        ImageDraw.Draw(im).polygon([((a + x) * k, (b + y) * k) for a, b in r], fill=0 if hole else 255)
    return np.asarray(im.reduce(k)) > 127


def _room(g, rng, bg, lamp):
    """A wall in the light of the lamp in front of it."""
    yy, xx = np.mgrid[0:g.rows, 0:g.cols]
    glow = mix(bg, lamp, 0.42 if luminance(bg) < 0.3 else 0.3)
    c = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]                             # the corners: the same colour, deeper, never grey
    deep = "#%02X%02X%02X" % tuple(round(q * (0.86 if q == max(c) else 0.86 ** (1.6 if max(c) - min(c) > 60 else 1.15))) for q in c)
    ramp = [deep, bg, mix(bg, glow, 0.5), glow]
    p = 0.03 * anim.wave(anim.per_loop(6))
    V = np.clip(1.02 + p - 0.95 * np.hypot((xx / g.cols - 0.5) * 1.5, (yy / g.rows - 0.52) * 1.5), 0.0, 1)
    g.bg, g.ramps[0], g.V = bg, ramp, V
    return ramp, V.copy()


def _vessel(g, rng, P, L, juice, C, scale, rim, box=None, size=0.9, wide=0.02, busy=1.0):
    """Glass in the shape of the mask P, filled. scale: how large the wax is."""
    r, c = np.where(P.any(1))[0], np.where(P.any(0))[0]
    if not len(r):
        return
    y0, y1, x0, x1 = box or (r[0], r[-1] + 1, c[0], c[-1] + 1)
    h, w = y1 - y0, x1 - x0
    Q = P[y0:y1, x0:x1]
    M, V = _wax_in(rng, w, h, scale, L, size, busy=busy)
    ty = np.mgrid[0:h, 0:w][0] / h
    k = max(1, round(scale * wide))
    inner = ~(_soft((~np.pad(Q, k + 2)).astype(float), k) > 0.02)[k + 2:-k - 2, k + 2:-k - 2]                # the inside, without the glass itself
    g.put(Q, x0, y0, rim, np.clip(0.55 - 0.35 * ty, 0, 1))
    g.put(Q & inner, x0, y0, juice, np.clip(0.06 + 0.94 * ty ** 1.2, 0, 1))
    g.put(Q & inner & M, x0, y0, C, V)
    # light in the glass: a thick lens, bright on the side of the lamp, a thin bright line on the other
    b = max(2, round(scale * 0.045))
    H = _soft(np.pad(Q.astype(float), 2 * b), b)
    gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1))[2 * b:-2 * b, 2 * b:-2 * b], (np.roll(H, -1, 0) - np.roll(H, 1, 0))[2 * b:-2 * b, 2 * b:-2 * b]
    lit = (-(gx * -L[0] + gy * -L[1])) * b
    s = Q & inner & (lit < -0.0) & (np.abs(-lit - 0.46) < 0.075) & (H[2 * b:-2 * b, 2 * b:-2 * b] > 0.70)
    e = Q & ~inner & (lit < -0.25)
    g.put(s, x0, y0, [mix(C[4], "#FFFFFF", 0.6)] * 2)
    g.put(e, x0, y0, [mix(rim[-1], "#FFFFFF", 0.7)] * 2)


def _pick(rng):
    want = params.get().background
    pool = [q for q in LAVA if luminance(q[1]) < 0.1] if want == "dark" else LAVA
    nm, top, bot, C = rng.choice(pool)
    return nm, top, bot, C, want


def _wall(rng, want, C, top):
    far = lambda a, b: sum(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5))
    P = [c for c in ROOMS if far(c, top) > 130 and far(c, C[2]) > 130] or ROOMS[:2]
    if want == "dark":
        P = [c for c in ROOMS if luminance(c) < 0.06]
    return "#FFFFFF" if want == "white" else "#F7EBDC" if want == "light" else rng.choice(P)


def _rim(rng, bg, C):
    dark = luminance(bg) < 0.2
    c = mix(C[1], "#FFFFFF", 0.25) if dark else mix(C[0], "#000000", 0.25)
    return [mix(c, "#000000", 0.35), c, mix(c, "#FFFFFF", 0.45)]


WORDS = ["LAVA", "MELT", "GOO", "HOT", "FLOW", "OOZE", "GLOW", "SLOW", "WARM", "CHILL", "GROOVY", "RELAX", "VIBES", "MAGMA", "FUNKY", "LIQUID", "WAVY", "FEVER", "COZY", "DREAM", "FLOAT", "MOOD", "LOVE", "HEAT", "STAY WARM", "SLOW DOWN", "GO WITH IT", "GOOD MOOD"]
WORDS = _wb.plus(WORDS, _wb.SOFT)


def lava_type(rng, W, H, pal=None):
    ch = rng.choice
    nm, top, bot, C, want = _pick(rng)
    word = "".join(q for q in params.typed() if q.isalnum() or q in "!?& ")[:24].strip() or ch(WORDS)
    key = ch(["fredoka", "fredoka", "montserrat_bold", "shrikhand", "bebas"])
    g = Grid(W, H, "#FFFFFF", 290, 165000)
    L = _sun(rng)
    A = W / H
    bg = _wall(rng, want, C, top)
    ramp, V = _room(g, rng, bg, C[2])
    lines = word.split()
    if A < 0.85:
        lines = [t[i:i + k] for t in lines for k in (len(t) if len(t) < 4 else math.ceil(len(t) / 2),) for i in range(0, len(t), k)]
    elif A > 1.5 and len(lines) == 2 and sum(map(len, lines)) < 8:
        lines = [" ".join(lines)]
    gap = 0.055
    wid = lambda t: sum((_letter(q, key)[1] / 1000 if q != " " else 0.32) for q in t) + gap * (len(t) - 1)
    n = len(lines)
    room, wide = g.rows * 0.80, g.cols * 0.88
    hs = [wide / wid(t) for t in lines]
    k = room / (sum(hs) * (1 + 0.09 * (n - 1) / n))
    sx = 1.0
    if k < 1:                                                                 # wider letters before smaller ones
        sx = min(1.35, 1 / k)
        hs = [q * k * min(1, 1.0) for q in hs]
    else:
        q = min(k, 1.9)
        hs, sx = [a * q for a in hs], 1 / q
    y = (g.rows - sum(hs) - 0.09 * sum(hs[:-1])) / 2
    P = np.zeros((g.rows, g.cols), bool)
    rows = []
    for t, h in zip(lines, hs):
        x = (g.cols - wid(t) * h * sx) / 2
        polys = []
        for q in t:
            if q == " ":
                x += (0.32 + gap) * h * sx
                continue
            R, w = _letter(q, key)
            R = [[(a / SC / 1000 * h * sx + x, b / SC / 1000 * h + y) for a, b in r] for r in R]
            area = lambda r: sum(a * d - c * b for (a, b), (c, d) in zip(r, r[1:] + r[:1]))
            R.sort(key=lambda r: -abs(area(r)))
            s0 = area(R[0]) > 0
            polys += [((area(r) > 0) != s0, r) for r in R]
            x += (w / 1000 + gap) * h * sx
        M = _mask(g, polys, 0, 0)
        rows.append((M, h))
        P |= M
        y += h * 1.09
    _shadow(g, P, L, ramp, V, 0.035, 0.012, 0.6)
    rim, juice = _rim(rng, bg, C), _juice(top, bot, C)
    for M, h in rows:
        _vessel(g, rng, M, L, juice, C, min(h * 0.95, g.m * 0.62), rim, None, 0.95, 0.022)
    doc = Doc(W, H, bg)
    g.finish(doc)
    nice = word.title()
    title = f"{nice} Lava Lamp Typography, Glass Letters Filled With Rising Wax In {nm} Colors, Dithered 3D Liquid Text, Retro 70s Lettering"
    inf = _out("lava_type", f"Lava Lamp Word {nice}", title, [f"{nice} Lava Lamp Lettering", "Liquid Wax Typography", "Retro Glass Letters"], f"The word {nice} as a lava lamp: glass letters with wax rising in them.",
               ["lava lamp", "typography", "lettering", "word", "liquid", "wax", "glass", "dither", "3d", "retro", "70s", "groovy", "glowing"] + word.lower().split(), C[1:4], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- vessels: outlines in a box 1 x 1, y down
def _smooth(P, n=10):
    """A closed curve through the points."""
    out = []
    for i in range(len(P)):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)))
    return out


def _both(R):
    """The right half, from the top down, and its mirror image."""
    return R + [(1 - x, y) for x, y in R[::-1]]


def _turned(P):
    """A profile (half width, y) of something turned on a wheel."""
    return _both([(0.5 + x, y) for x, y in P])


def _shapes():
    circ = lambda x, y, r, a=0, b=TAU, n=40: [(x + r * math.cos(a + (b - a) * i / n), y + r * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]
    heart = [(0.5 + 0.5 * math.sin(a) ** 3 * 0.98, 0.45 - (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 32) for a in (TAU * i / 90 for i in range(90))]
    star = _smooth([(0.5 + r * math.sin(TAU * i / 10), 0.53 - r * math.cos(TAU * i / 10)) for i in range(10) for r in (0.5 if i % 2 == 0 else 0.27,)], 8)
    flower = [(0.5 + (0.31 + 0.19 * abs(math.cos(3 * a)) ** 0.6) * math.cos(a), 0.5 + (0.31 + 0.19 * abs(math.cos(3 * a)) ** 0.6) * math.sin(a)) for a in (TAU * i / 180 for i in range(180))]
    drop = _smooth([(0.5, 0.0), (0.60, 0.22), (0.78, 0.48), (0.84, 0.70), (0.72, 0.92), (0.5, 1.0), (0.28, 0.92), (0.16, 0.70), (0.22, 0.48), (0.40, 0.22)])
    cloud = _smooth([(0.10, 0.60), (0.12, 0.42), (0.27, 0.38), (0.36, 0.22), (0.55, 0.20), (0.66, 0.34), (0.82, 0.34), (0.93, 0.48), (0.90, 0.66), (0.76, 0.76), (0.5, 0.78), (0.24, 0.76)])
    ghost = _smooth([(0.5, 0.0), (0.74, 0.08), (0.84, 0.32), (0.85, 0.7), (0.87, 0.95), (0.76, 1.0), (0.68, 0.90), (0.59, 1.0), (0.5, 0.90), (0.41, 1.0), (0.32, 0.90), (0.24, 1.0), (0.13, 0.95), (0.15, 0.7), (0.16, 0.32), (0.26, 0.08)])
    alien = _smooth([(0.5, 0.0), (0.76, 0.07), (0.92, 0.28), (0.87, 0.54), (0.70, 0.82), (0.58, 0.97), (0.5, 1.0), (0.42, 0.97), (0.30, 0.82), (0.13, 0.54), (0.08, 0.28), (0.24, 0.07)])
    peace = circ(0.5, 0.5, 0.5)
    bolt = [(0.62, 0.0), (0.18, 0.56), (0.44, 0.56), (0.34, 1.0), (0.82, 0.40), (0.55, 0.40), (0.74, 0.0)]
    cactus = _smooth([(0.5, 0.0), (0.61, 0.05), (0.63, 0.2), (0.63, 0.44), (0.70, 0.46), (0.74, 0.40), (0.74, 0.27), (0.80, 0.22), (0.87, 0.27), (0.87, 0.44), (0.82, 0.57), (0.70, 0.62), (0.63, 0.64), (0.63, 0.98), (0.5, 1.0), (0.37, 0.98), (0.37, 0.54), (0.30, 0.52), (0.18, 0.47), (0.13, 0.34), (0.13, 0.2), (0.20, 0.15), (0.26, 0.2), (0.26, 0.31), (0.30, 0.37), (0.37, 0.36), (0.37, 0.2), (0.39, 0.05)])
    # name: outline, what is not glass (outline, part of the metal), eyes
    return {"Heart": (heart, []), "Star": (star, []), "Flower": (flower, []), "Drop": (drop, []), "Cloud": (cloud, []), "Ghost": (ghost, []), "Alien Head": (alien, []), "Lightning Bolt": (bolt, []), "Cactus": (cactus, []), "Ball": (peace, []),
            "Bottle": (_turned([(0.0, 0.12), (0.085, 0.12), (0.085, 0.30), (0.10, 0.36), (0.19, 0.46), (0.23, 0.56), (0.23, 0.94), (0.20, 0.99), (0.0, 0.99)]), [(_turned([(0.0, 0.0), (0.10, 0.0), (0.105, 0.03), (0.105, 0.12), (0.0, 0.12)]), 0)]),
            "Flask": (_turned([(0.0, 0.08), (0.095, 0.08), (0.095, 0.38), (0.16, 0.50), (0.36, 0.86), (0.37, 0.95), (0.32, 1.0), (0.0, 1.0)]), [(_turned([(0.0, 0.0), (0.075, 0.0), (0.085, 0.08), (0.0, 0.08)]), 0), (_turned([(0.0, 0.065), (0.125, 0.065), (0.125, 0.095), (0.0, 0.095)]), 1)]),
            "Mushroom": (_smooth([(0.5, 0.02), (0.74, 0.07), (0.92, 0.26), (0.98, 0.46), (0.90, 0.56), (0.66, 0.56), (0.62, 0.62), (0.63, 0.80), (0.68, 0.95), (0.60, 1.0), (0.40, 1.0), (0.32, 0.95), (0.37, 0.80), (0.38, 0.62), (0.34, 0.56), (0.10, 0.56), (0.02, 0.46), (0.08, 0.26), (0.26, 0.07)]), []),
            "Light Bulb": (_smooth([(0.5, 0.0), (0.70, 0.05), (0.84, 0.20), (0.86, 0.38), (0.76, 0.56), (0.66, 0.70), (0.63, 0.78), (0.37, 0.78), (0.34, 0.70), (0.24, 0.56), (0.14, 0.38), (0.16, 0.20), (0.30, 0.05)]), [(_turned([(0.0, 0.77), (0.14, 0.77), (0.14, 0.92), (0.07, 1.0), (0.0, 1.0)]), 0), (_turned([(0.0, 0.82), (0.155, 0.82), (0.155, 0.85), (0.0, 0.85)]), 1), (_turned([(0.0, 0.88), (0.15, 0.88), (0.15, 0.91), (0.0, 0.91)]), 1)])}


def lava_glass(rng, W, H, pal=None):
    ch = rng.choice
    nm, top, bot, C, want = _pick(rng)
    S = _shapes()
    A = W / H
    one = rng.random() < 0.35
    n, rows = (1, 1) if one else ch([(3, 1), (4, 2), (5, 2)]) if A > 1.5 else ch([(3, 2), (2, 1)]) if A > 1.15 else (ch([(2, 2), (3, 3)]) if A > 0.7 else ch([(2, 3), (1, 2)]))
    same = one or rng.random() < 0.3
    g = Grid(W, H, "#FFFFFF", 290 if not one else 250, 165000 if not one else 130000)
    L = _sun(rng)
    bg = _wall(rng, want, C, top)
    ramp, V = _room(g, rng, bg, C[2])
    names = rng.sample(list(S), n * rows)
    cw, rh = g.cols / n, g.rows / rows
    s = min(cw * 0.88, rh * 0.84)
    sets = [q for q in rng.sample(LAVA, len(LAVA)) if want != "dark" or True]
    metal = ch([["#14131C", "#4A4B5C", "#A3A6B8", "#E6E8F0", "#FFFFFF"], ["#3A1A06", "#8A4A12", "#D8952A", "#FFDA78", "#FFFBE0"]])
    todo = []
    for i, name in enumerate(names):
        x, y = cw * (i % n + 0.5) - s / 2, rh * (i // n + 0.5) - s / 2
        P, extra = S[name]
        put = lambda q: [(a * s, b * s) for a, b in q]
        M = _mask(g, [(False, put(P))], x, y)
        E = [(_mask(g, [(False, put(q))], x, y), z) for q, z in extra]
        todo.append((name, M, E, x))
    every = np.zeros((g.rows, g.cols), bool)
    for _n, M, E, _x in todo:
        every |= M
        for e, _z in E:
            every |= e
    _shadow(g, every, L, ramp, V, 0.035, 0.013, 0.6)
    xx = np.mgrid[0:g.rows, 0:g.cols][1]
    for i, (name, M, E, x) in enumerate(todo):
        q = (nm, top, bot, C) if same else sets[i % len(sets)]
        _vessel(g, rng, M, L, _juice(q[1], q[2], q[3]), q[3], s * (0.62 if not one else 0.55), _rim(rng, bg, q[3]), None, 0.95, 0.02)
        for e, z in E:                                                        # corks, collars, screws
            c = np.where(e.any(0))[0]
            u = (xx - c[0]) / max(1, c[-1] - c[0]) * 2 - 1
            g.put(e, 0, 0, metal, np.clip(0.34 + 0.12 * z + 0.6 * np.exp(-((u * (-1 if L[0] > 0 else 1) + 0.4) / 0.22) ** 2) - 0.25 * np.clip(np.abs(u) - 0.6, 0, 1), 0, 1))
        if name in ("Ghost", "Alien Head"):                                   # large dark eyes that look out of the glass
            for sg in (-1, 1):
                ex, ey, a, b, t = (0.5 + sg * 0.115, 0.27, 0.05, 0.075, 0) if name == "Ghost" else (0.5 + sg * 0.20, 0.46, 0.10, 0.165, sg * 0.5)
                R = [((ex + a * math.cos(z) * math.cos(t) - b * math.sin(z) * math.sin(t)) * s, (ey + a * math.cos(z) * math.sin(t) + b * math.sin(z) * math.cos(t)) * s) for z in (TAU * j / 40 for j in range(40))]
                y = rh * (i // n + 0.5) - s / 2
                g.put(_mask(g, [(False, R)], x, y), 0, 0, ["#0B0914"] * 2)
                k = [((ex - 0.02 * (1 if L[0] < 0 else -1) - a * 0.25 + a * 0.22 * math.cos(z)) * s, (ey - b * 0.45 + a * 0.22 * math.sin(z)) * s) for z in (TAU * j / 20 for j in range(20))]
                g.put(_mask(g, [(False, k)], x, y), 0, 0, ["#FFFFFF"] * 2)
    doc = Doc(W, H, bg)
    g.finish(doc)
    what = names[0] if one else f"{names[0]}, {names[1]} And {names[-1]}"
    title = f"{what} Shaped Lava Lamp{'' if one else 's'}, Glowing Wax Rising In Glass, Dithered 3D Pixel Shading In {nm if same else 'Bright'} Colors, Retro 70s Decor Illustration"
    inf = _out("lava_glass", f"{names[0]} Lava Lamp" if one else "Lava Lamps In Many Shapes", title, [f"{names[0]} Lava Lamp", "Glass Shapes Filled With Wax", "Groovy Lava Lamp Set"], "Glass in all shapes, filled with rising wax.",
               ["lava lamp", "glass", "wax", "liquid", "dither", "3d", "retro", "70s", "groovy", "glowing", "decor", "lamp"] + [q.lower() for q in names[:5]], C[1:4], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- isometric tanks
METALS = [["#14131C", "#3E3F50", "#8E91A6", "#D8DAE6", "#FFFFFF"], ["#2A1408", "#7A3E10", "#C88424", "#F6CC6A", "#FFF6D8"], ["#0C0A14", "#1E1A2E", "#3A3452", "#6A628A", "#B8B0D8"]]
# wax of molten metal and of ink
MOLTEN = [("Molten Gold", "#1A0E08", "#5A2A0C", ["#3A1804", "#8A4A0A", "#D8962A", "#FFD870", "#FFF4C8", "#FFFFFF"]), ("Mercury", "#10121C", "#3A4258", ["#1C2030", "#565E74", "#9AA2B4", "#D4DAE4", "#F6F8FC", "#FFFFFF"]), ("Rose Metal", "#1E0A14", "#6A2A48", ["#4A1428", "#A84A6A", "#EE8CA6", "#FFC8D4", "#FFF0F2", "#FFFFFF"]),
          ("Cyan Ink", "#F4F0E8", "#B8E8F6", ["#04506E", "#0A88B4", "#12B4E6", "#7ADCF6", "#D0F6FF", "#FFFFFF"]), ("Magenta Ink", "#F8EEF0", "#FFC0DC", ["#6A0440", "#B80A70", "#EC128E", "#FF7ABE", "#FFD0E6", "#FFFFFF"]), ("Yellow Ink", "#1C1830", "#4A4070", ["#8A5A04", "#D8A00A", "#FFDC1E", "#FFEE7A", "#FFFAD0", "#FFFFFF"])]


# what lies on top of a tank: a lit window; the wax itself, seen through glass; an open bath; slats; small lamps; portholes; fans; a heart;
# wax that boils over; a landscape
TOPS = ["window", "window", "wax", "wax", "bath", "slats", "lamps", "ports", "fans", "heart", "spill", "garden"]
TOP = None                                                                    # (for trying one by itself)


class Tanks:
    """Isometric glass tanks on one floor, drawn from the back to the front."""
    c30, s30 = math.cos(math.radians(30)), 0.5

    def __init__(self, g, rng, L, pts, metal, fill=0.92):
        self.g, self.rng, self.L, self.metal = g, rng, L, metal
        x, y = [p[0] for p in map(self.iso, pts)], [p[1] for p in map(self.iso, pts)]
        self.s = min(g.cols * fill / (max(x) - min(x)), g.rows * fill / (max(y) - min(y)))
        self.o = g.cols / 2 - (min(x) + max(x)) / 2 * self.s, g.rows / 2 - (min(y) + max(y)) / 2 * self.s
        self.yy, self.xx = np.mgrid[0:g.rows, 0:g.cols] + 0.5
        self.n = 0
        q = rng.getstate()[1]
        dice = random.Random(q[0] ^ q[5] ^ q[11])                             # (the page's own dice are left alone)
        self.tops = [TOP] if TOP else [dice.choice(TOPS)] if dice.random() < 0.5 else [dice.choice(TOPS) for _ in range(40)]

    def iso(self, p):
        return (p[0] - p[1]) * self.c30, (p[0] + p[1]) * self.s30 - p[2]

    def at(self, x, y, z):
        a, b = self.iso((x, y, z))
        return self.o[0] + a * self.s, self.o[1] + b * self.s

    def seen(self, x, y, sx, sy, h):
        a, b, c = self.at(x, y + sy, 0)[0], self.at(x + sx, y, 0)[0], self.at(x, y, h)[1]
        return b > -4 and a < self.g.cols + 4 and c < self.g.rows + 4 and self.at(x + sx, y + sy, -0.2)[1] > -4

    def face(self, q, light, ramp=None):
        self.g.put(_mask(self.g, [(False, q)], 0, 0), 0, 0, ramp or self.metal, np.zeros((self.g.rows, self.g.cols)) + light)

    def disc(self, x, y, r, z):
        return [self.at(x + r * math.cos(TAU * i / 72), y + r * math.sin(TAU * i / 72), z) for i in range(72)]

    def foot(self, T):
        """What a tank covers of the floor."""
        x, y, sx, sy = T[:4]
        return self.disc(x + sx / 2, y + sy / 2, sx / 2, T[7] - 0.16) if T[6] else [self.at(x + a * sx, y + b * sy, T[7] - 0.16) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]

    def slab(self, x, y, sx, sy, z0, z1, o):
        at = self.at
        self.face([at(x - o, y + sy + o, z1), at(x + sx + o, y + sy + o, z1), at(x + sx + o, y + sy + o, z0), at(x - o, y + sy + o, z0)], 0.62)
        self.face([at(x + sx + o, y + sy + o, z1), at(x + sx + o, y - o, z1), at(x + sx + o, y - o, z0), at(x + sx + o, y + sy + o, z0)], 0.26)
        self.face([at(x - o, y - o, z1), at(x + sx + o, y - o, z1), at(x + sx + o, y + sy + o, z1), at(x - o, y + sy + o, z1)], 0.84)

    def drum(self, x, y, r, z0, z1):
        """A round plate: its side goes from light on the left to dark on the right."""
        up, down = _mask(self.g, [(False, self.disc(x, y, r, z1))], 0, 0), _mask(self.g, [(False, self.disc(x, y, r, z0))], 0, 0)
        cx, cy = self.at(x, y, z0)
        rx = r * 1.2247 * self.s
        a, b = self.at(x, y, z1)
        side = (down | up | ((np.abs(self.xx - cx) < rx) & (self.yy > b) & (self.yy < cy)))
        self.g.put(side, 0, 0, self.metal, np.clip(0.60 - 0.42 * (self.xx - cx + rx) / (2 * rx), 0.12, 0.8))
        self.g.put(up, 0, 0, self.metal, np.zeros((self.g.rows, self.g.cols)) + 0.84)

    def _glass(self, P, u, w, dim, liquid, wide, h, edge):
        """The wax and what it swims in, on a part P of the page: u, w = 0..1 along the glass and down it."""
        g, (top, bot, C) = self.g, liquid[1:]
        juice, (M, U) = _juice(top, bot, C), self.wax
        hc, wc = M.shape
        I, J = (np.clip(w, 0, 0.9999) * hc).astype(int), (np.clip(u, 0, 0.9999) * wc).astype(int)
        g.put(P, 0, 0, juice, np.clip(0.06 + 0.94 * np.clip(w, 0, 1) ** 1.2 - dim * 1.2, 0, 1))
        g.put(P & M[I, J], 0, 0, C, np.clip(U[I, J] - dim, 0, 1))
        g.put(P & edge, 0, 0, [mix(juice[1], "#FFFFFF", 0.62)] * 2)

    def tank(self, T):
        """T = x, y, breadth, depth, height, liquid, round, z of the floor, lamp in the lid."""
        g, at, s = self.g, self.at, self.s
        X, Y, sx, sy, h, liquid, round_, z, lamp_ = T
        C, hc = liquid[3], max(4, round(h * s))
        self.n += 1
        shine = [mix(C[4], "#FFFFFF", 0.6)] * 2
        e = 0.9 / s
        if round_:
            r = sx / 2
            cx, cy = X + r, Y + r
            wc = max(6, round(math.pi * r * s))
            self.wax = _wax_in(self.rng, wc, hc, s * 1.02 * max(1.0, min(sx, h)) ** 0.7, self.L, 1.12, busy=1.25)
            self.drum(cx, cy, r + 0.05, z - 0.16, z)
            px, pt = at(cx, cy, z + h)
            pb = at(cx, cy, z)[1]
            rx, ry = r * 1.2247 * s, r * 0.7071 * s
            f = np.clip((self.xx - px) / rx, -0.9999, 0.9999)
            low = ry * np.sqrt(1 - f * f)
            P = (np.abs(self.xx - px) < rx) & (self.yy > pt - low * 0) & (self.yy < pb + low)
            u, w = np.arcsin(f) / math.pi + 0.5, (self.yy - pt - low) / (h * s)
            edge = (np.abs(self.xx - px) > rx - 1.3) | (w > 1 - e * 1.2 / h)
            self._glass(P, u, w, 0.02 + 0.22 * np.clip(f * 0.5 + 0.5, 0, 1) ** 2, liquid, wc, h, edge)
            for a, b in ((-0.70, 0.045), (-0.52, 0.016)):
                g.put(P & (np.abs(f - a) < b) & (w > 0.08) & (w < 0.88) & ~((w > 0.66) & (w < 0.72)), 0, 0, shine)
            self.drum(cx, cy, r + 0.05, z + h, z + h + 0.1)
            if lamp_:
                g.put(_mask(g, [(False, self.disc(cx, cy, r * 0.68, z + h + 0.1))], 0, 0), 0, 0, [C[1], C[2], C[3]], np.zeros((g.rows, g.cols)) + 0.55 + 0.3 * anim.wave(anim.per_loop(4), self.n * 0.21))
            return
        a_, b_ = round(sx * s), round(sy * s)
        self.wax = _wax_in(self.rng, a_ + b_, hc, s * 1.02 * max(1.0, min(sx, sy, h)) ** 0.7, self.L, 1.12, busy=1.25)
        o = 0.03
        self.slab(X, Y, sx, sy, z - 0.16, z, o)
        for side in (0, 1):                                                   # left side, then the right one: the wax runs on round the corner
            a, b = ((X, Y + sy), (X + sx, Y + sy)) if side == 0 else ((X + sx, Y + sy), (X + sx, Y))
            q = [at(*a, z + h), at(*b, z + h), at(*b, z), at(*a, z)]
            P = _mask(g, [(False, q)], 0, 0)
            u = np.clip((self.xx - q[0][0]) / (q[1][0] - q[0][0]), 0, 0.9999)
            w = np.clip((self.yy - q[0][1] - (q[1][1] - q[0][1]) * u) / (h * s), 0, 0.9999)
            ln = sx if side == 0 else sy
            edge = (u < e * 1.4 / ln) | (u > 1 - e * 1.4 / ln) | (w < e / h) | (w > 1 - e / h)
            self._glass(P, (u * a_ if side == 0 else a_ + u * b_) / (a_ + b_), w, 0.0 if side == 0 else 0.13, liquid, a_ + b_, h, edge)
            c, d = (0.14, 0.022) if side == 0 else (0.86, 0.014)               # a reflection down the glass, a fainter one round the corner
            g.put(P & (np.abs(u - c / ln) < d / ln if side == 0 else np.abs(1 - u - (1 - c) / ln) < d / ln) & (w > 0.06) & (w < (0.9 if side == 0 else 0.5)) & ~((w > 0.68) & (w < 0.74)), 0, 0, shine if side == 0 else [mix(C[3], "#FFFFFF", 0.3)] * 2)
        self.slab(X, Y, sx, sy, z + h, z + h + 0.1, o)
        if lamp_:
            self._lid(T, self.tops[(self.n - 1) % len(self.tops)])

    def _lid(self, T, kind):
        """What there is to see on the lid."""
        g, at, s, n = self.g, self.at, self.s, self.n
        X, Y, sx, sy, h, liquid, round_, z = T[:8]
        C, top = liquid[3], z + h + 0.1
        t, turn = anim.t() or 0.0, anim.per_loop
        rng = random.Random(round(X * 97 + Y * 1009 + h * 31) + n)           # its own dice: the wax in the glass stays as it was
        k = min(0.16, 0.2 * min(sx, sy))
        a, b = (self.xx - self.o[0]) / s / self.c30, 2 * ((self.yy - self.o[1]) / s + top)
        x, y = (a + b) / 2 - X, (b - a) / 2 - Y                               # where on the lid a cell of the page lies
        w, d = sx - 2 * k, sy - 2 * k
        P = _mask(g, [(False, [at(X + k, Y + k, top), at(X + sx - k, Y + k, top), at(X + sx - k, Y + sy - k, top), at(X + k, Y + sy - k, top)])], 0, 0)
        if not P.any():
            return
        x, y = x - k, y - k
        glow = 0.55 + 0.3 * anim.wave(turn(4), n * 0.21)
        full = np.zeros((g.rows, g.cols))
        lit, juice = [C[1], C[2], C[3]], _juice(liquid[1], liquid[2], C)
        dark = [mix(self.metal[0], C[0], 0.35), self.metal[1]]
        c = 1.0 / s                                                           # a cell
        deep = np.clip(1 - np.minimum(x, y) / (4.5 * c), 0, 1) * 0.35         # the rim throws a little shadow inwards

        def disc(cx, cy, q):
            return (x - cx) ** 2 + (y - cy) ** 2 < q * q
        if kind == "window":
            g.put(P, 0, 0, lit, full + glow)
        elif kind == "wax":                                                   # glass: the wax passes below it
            A, B = max(6, round(w * s)), max(6, round(d * s))
            M, U = _wax_in(rng, A, B, s * 0.80, self.L, 1.0, pools=(False, False), busy=1.5)
            I, J = np.clip(y / d * B, 0, B - 1).astype(int), np.clip(x / w * A, 0, A - 1).astype(int)
            g.put(P, 0, 0, juice, np.clip(0.30 + 0.45 * (x / w + y / d) / 2 - deep, 0, 1))
            g.put(P & M[I, J], 0, 0, C, np.clip(U[I, J] - deep * 0.6, 0, 1))
            q = (x + y) / (w + d)
            for m0, wide in ((0.30, 0.020), (0.37, 0.008)):                   # light on the glass
                g.put(P & (np.abs(q - m0) < wide * 2 / (w + d) + c * 0.4), 0, 0, [mix(juice[3], "#FFFFFF", 0.42)] * 2)
        elif kind == "bath":                                                  # no lid at all: rings run over the liquid, lumps look out of it
            V = full + 0.42
            for i in range(max(2, round(w * d * 1.6))):
                cx, cy, p = rng.uniform(0.1, 0.9) * w, rng.uniform(0.1, 0.9) * d, rng.random()
                f = (t * turn(3.4) + p) % 1.0
                q = np.hypot(x - cx, y - cy)
                V = V + 0.42 * (1 - f) * np.exp(-((q - 0.55 * f) / 0.045) ** 2) - 0.24 * (1 - f) * np.exp(-((q - 0.55 * f + 0.085) / 0.05) ** 2)
            V = V + 0.07 * np.sin(9 * x + 5 * y + TAU * t * turn(4)) - deep
            g.put(P, 0, 0, C[:5], np.clip(V, 0.02, 0.98))
        elif kind == "slats":                                                 # bars over the light
            u = (x if sx >= sy else y)
            f = (u / 0.145) % 1.0
            g.put(P, 0, 0, lit, np.clip(full + glow + 0.2 - 0.35 * np.abs(f - 0.72) * 2, 0, 1))
            g.put(P & (f < 0.46), 0, 0, self.metal, 0.86 - 0.75 * np.clip(f / 0.46, 0, 1) ** 2)
        elif kind == "lamps":                                                 # small square lamps, a wave of light goes over them
            nx, ny = max(2, round(w / 0.17)), max(2, round(d / 0.17))
            i, j = np.floor(x / w * nx), np.floor(y / d * ny)
            fx, fy = np.minimum(x / w * nx - i, i + 1 - x / w * nx), np.minimum(y / d * ny - j, j + 1 - y / d * ny)
            g.put(P, 0, 0, dark, full + 0.2)
            wave = 0.5 + 0.5 * np.sin(TAU * (t * turn(3) - (i + j) * 0.11 + n * 0.3))
            g.put(P & (fx > 0.14) & (fy > 0.14), 0, 0, C[:5], 0.12 + 0.80 * wave)
        elif kind == "ports":                                                 # round windows
            nx, ny = max(1, round(w / 0.50)), max(1, round(d / 0.50))
            g.put(P, 0, 0, self.metal, full + 0.60)
            r = min(w / nx, d / ny) * 0.43
            for i in range(nx):
                for j in range(ny):
                    cx, cy = (i + 0.5) * w / nx, (j + 0.5) * d / ny
                    g.put(P & disc(cx, cy, r), 0, 0, dark, full)
                    q = np.hypot(x - cx + 0.25 * r, y - cy + 0.25 * r) / r
                    g.put(P & disc(cx, cy, r - 1.3 * c), 0, 0, C[1:5], np.clip(0.95 - 0.62 * q + 0.24 * math.sin(TAU * (t * turn(3) + (i + j) * 0.21 + n * 0.13)), 0, 1))
        elif kind == "fans":
            nx, ny = max(1, round(w / 0.68)), max(1, round(d / 0.68))
            g.put(P, 0, 0, self.metal, full + 0.36)
            r = min(w / nx, d / ny) * 0.46
            for i in range(nx):
                for j in range(ny):
                    cx, cy = (i + 0.5) * w / nx, (j + 0.5) * d / ny
                    q, an = np.hypot(x - cx, y - cy) / r, np.arctan2(y - cy, x - cx)
                    g.put(P & (q < 1), 0, 0, lit, np.clip(glow + 0.25 - 0.45 * q, 0, 1))
                    f = ((an + 0.9 * q) / TAU * 4 - (1 if (i + j) % 2 else -1) * t * 4 * turn(3.2)) % 1.0
                    g.put(P & (q < 0.90) & (f < 0.52), 0, 0, self.metal, np.clip(0.82 - 0.9 * f, 0, 1))
                    g.put(P & (q < 0.26), 0, 0, self.metal, np.clip(0.95 - 2.2 * q, 0, 1))
        elif kind == "heart":
            from .geoart70 import _shape
            g.put(P, 0, 0, self.metal, full + 0.60)
            e = math.sqrt(0.5)                                                # upright for whoever looks at it
            H = [((p + q) * e, (q - p) * e) for p, q in _shape("heart", 1.0)]
            a0, a1, b0, b1 = min(p for p, _q in H), max(p for p, _q in H), min(q for _p, q in H), max(q for _p, q in H)
            H = [(p - (a0 + a1) / 2, q - (b0 + b1) / 2) for p, q in H]        # its middle in the middle
            half = max(a1 - a0, b1 - b0) / 2
            many = max(1, round(max(w, d) / min(w, d) * 0.9))
            r = min(min(w, d) * 0.5, max(w, d) / many * 0.5) * 0.80 / (half * 1.06)      # all round it stays a clear margin, also when it beats
            beat = 1 + 0.06 * math.sin(TAU * t * turn(1.6))
            for i in range(many):
                cx, cy = ((i + 0.5) * w / many, d / 2) if w >= d else (w / 2, (i + 0.5) * d / many)
                Q = [at(X + k + cx + p * r * beat, Y + k + cy + q * r * beat, top) for p, q in H]
                g.put(P & _mask(g, [(False, Q)], 0, 0), 0, 0, C[1:5], np.clip(1.0 - 0.75 * np.hypot(x - cx + 0.1 * r, y - cy + 0.1 * r) / r + 0.2 * (glow - 0.55), 0, 1))
        elif kind == "garden":                                                # hills of wax with light on them
            hill = sum(q * np.sin(f * (x * math.cos(an) + y * math.sin(an)) + p + TAU * t * e) for q, f, an, p, e in ((rng.uniform(0.6, 1), rng.uniform(4, 10), rng.uniform(0, TAU), rng.uniform(0, TAU), rng.choice([-1, 1]) * turn(rng.uniform(7, 12))) for _ in range(5))) / 3.2
            bands = np.floor((hill * 0.5 + 0.5) * 7)
            edge = (bands != np.roll(bands, 1, 0)) | (bands != np.roll(bands, 1, 1))
            g.put(P, 0, 0, C[:5], np.clip(0.06 + bands / 7 * 0.92, 0, 1))
            g.put(P & edge, 0, 0, [C[0]] * 2)
        elif kind == "spill":                                                 # it boils over, runs down the glass and hangs there in drips
            o = 0.03
            up = _mask(g, [(False, [at(X - o, Y - o, top), at(X + sx + o, Y - o, top), at(X + sx + o, Y + sy + o, top), at(X - o, Y + sy + o, top)])], 0, 0)
            x, y = x + k, y + k
            body = full - 9.0
            for i in range(max(5, round(sx * sy * 7))):                       # lumps on it
                cx, cy, r, p = rng.uniform(0.12, 0.88) * sx, rng.uniform(0.12, 0.88) * sy, rng.uniform(0.16, 0.30), rng.random()
                q = np.hypot(x - cx, y - cy) / (r * (1 + 0.16 * math.sin(TAU * (t * turn(5) + p))))
                body = np.maximum(body, 1 - q)
            V = 0.40 + 0.42 * np.clip(body, 0, 1) + 0.10 * np.sin(6 * x + TAU * t * turn(8)) * np.sin(5 * y)
            sides = []
            for side in (0, 1):
                ln = sx if side == 0 else sy
                p0, p1 = (at(X - o, Y + sy + o, top), at(X + sx + o, Y + sy + o, top)) if side == 0 else (at(X + sx + o, Y + sy + o, top), at(X + sx + o, Y - o, top))
                u = (self.xx - p0[0]) / (p1[0] - p0[0]) * ln
                v = (self.yy - p0[1] - (p1[1] - p0[1]) * u / ln) / s
                M, S = np.zeros_like(up), full.copy()
                m_ = max(3, round(ln / 0.17))
                for i in range(m_):
                    cx = (i + 0.5 + rng.uniform(-0.15, 0.15)) * ln / m_
                    r, p = ln / m_ * rng.uniform(0.34, 0.46), rng.random()
                    long = min(h * 0.72, rng.choice([0.16, 0.24, 0.34, 0.5, 0.62]) * h + 0.06) * (1 + 0.20 * math.sin(TAU * (t * turn(5.5) + p)))
                    f = np.abs(u - cx) / r
                    bulb = np.where(v < long - r, f < 0.86, np.hypot(u - cx, v - long + r) < r)
                    M |= (v > -c) & (v < long) & bulb & (u >= 0) & (u <= ln)
                    S = np.where((v > -c) & (v < long + c) & (f < 1), 0.80 - 0.45 * np.clip((u - cx) / r * 0.5 + 0.5, 0, 1) + 0.16 * np.exp(-(((u - cx) / r + 0.35) / 0.2) ** 2), S)
                M |= (v > -c) & (v < 0.10 + 0.02 * np.sin(20 * u)) & (u >= 0) & (u <= ln)
                S = np.where(v < 0.10, np.maximum(S, 0.46), S)
                sides.append((M, np.clip(S - (0.0 if side == 0 else 0.16), 0, 1)))
            for M, S in sides:
                g.put(M & ~up, 0, 0, C[:6], S)
            g.put(up, 0, 0, C[:6], np.clip(V, 0, 0.95))


def _order(T):
    """From the back to the front: one stands behind another if it ends before the other begins."""
    T, out = list(T), []
    behind = lambda a, b: (a[0] + a[2] <= b[0] + 1e-6 or a[1] + a[3] <= b[1] + 1e-6 or a[7] + a[4] <= b[7] + 1e-6) and not (b[0] + b[2] <= a[0] + 1e-6 or b[1] + b[3] <= a[1] + 1e-6 or b[7] + b[4] <= a[7] + 1e-6)
    T.sort(key=lambda q: q[0] + q[2] / 2 + q[1] + q[3] / 2 + q[7])
    while T:
        n = next((i for i, a in enumerate(T) if not any(behind(b, a) for b in T if b is not a)), 0)
        out.append(T.pop(n))
    return out


def _tank_page(rng, W, H, key, lays, name, say):
    ch, v = rng.choice, rng.uniform
    nm, top, bot, C, want = _pick(rng)
    g = Grid(W, H, "#FFFFFF", 300, 175000)
    L = _sun(rng, -1)
    bg = _wall(rng, want, C, top)
    ramp, V = _room(g, rng, bg, C[2])
    lay = ch(lays)
    pool = MOLTEN if rng.random() < 0.28 else LAVA
    if want == "dark":
        pool = [q for q in pool if luminance(q[1]) < 0.1]
    sets, same = rng.sample(pool, len(pool)), rng.random() < 0.35
    juice = lambda i: sets[0] if same else sets[i % len(sets)]
    full = False
    T = []                                                                    # x, y, breadth, depth, height, liquid, round, floor, lamp
    if lay == "stairs":
        T = [(i * 1.16, j * 1.16, 1, 1, 0.6 + 0.55 * (4 - i - j), juice(i * 2 + j * 3), False, 0, True) for i in range(3) for j in range(3)]
    elif lay == "towers":
        T = [(i * 1.16, j * 1.16, 1, 1, ch([1.4, 1.9, 2.4, 2.9]), juice(i * 2 + j * 3), False, 0, True) for i in range(3) for j in range(3) if (i, j) in ((0, 0), (2, 2)) or rng.random() < 0.85]
    elif lay == "field":
        full = True
        T = [(i * 1.62, j * 1.62, 1, 1, ch([0.9, 1.2, 1.2, 1.5, 1.9]), juice(i * 2 + j * 3), False, 0, True) for i in range(-9, 14) for j in range(-8, 13)]
    elif lay == "jars":
        n = 3
        T = [(i * 1.22, j * 1.22, 1, 1, 0.7 + 0.5 * (4 - i - j) if n == 3 and lay else 1.2, juice(i * 2 + j * 3), True, 0, True) for i in range(n) for j in range(n)]
    elif lay == "jar_field":
        full = True
        T = [(i * 1.55, j * 1.55, 1, 1, ch([0.8, 1.1, 1.4, 1.8]), juice(i * 2 + j * 3), rng.random() < 0.7, 0, True) for i in range(-9, 14) for j in range(-8, 13)]
    elif lay in ("blocks", "city"):                                           # broad ones, long ones, tall ones, fitted together like a town
        n, step = (4, 1.14) if lay == "blocks" else (16, 1.72)               # (a town has streets, so that one sees the glass)
        full = lay == "city"
        off = 0 if lay == "blocks" else -6
        free = {(i, j) for i in range(n) for j in range(n)}
        k = 0
        for i in range(n):
            for j in range(n):
                if (i, j) not in free:
                    continue
                for sx, sy in (rng.sample([(2, 2), (2, 1), (1, 2), (3, 1), (1, 3)], 5) if lay == "blocks" else rng.sample([(2, 1), (1, 2)], 2)) + [(1, 1)]:
                    need = {(i + a, j + b) for a in range(sx) for b in range(sy)}
                    if need <= free and (sx * sy > 1 and rng.random() < (0.6 if lay == "blocks" else 0.25) or sx * sy == 1):
                        free -= need
                        break
                h = ch([0.8, 1.1, 1.5, 2.0, 2.6]) if sx * sy == 1 else ch([0.7, 1.0, 1.4])
                if lay == "blocks":
                    h = h * 0.75 + 0.26 * (2 * n - 2 - i - j - (sx + sy) / 2) * 0.8
                T.append(((i + off) * step, (j + off) * step, sx * step - step + 1, sy * step - step + 1, h, juice(k), sx == sy and rng.random() < 0.3, 0, True))
                k += 1
    elif lay in ("cake", "cakes"):                                            # tanks upon tanks, each smaller than the one below
        many = 1 if lay == "cake" else 3
        for q in range(many):
            z, w, r = 0.0, 3.0 if many == 1 else 2.0, rng.random() < 0.5
            x0, y0 = (0, 0) if many == 1 else ((0, 4.6), (2.3, 2.3), (4.6, 0))[q]
            for k in range(3 if many == 1 else ch([2, 3])):
                h = w * v(0.34, 0.50)
                T.append((x0 + (3.0 if many == 1 else 2.0) / 2 - w / 2, y0 + (3.0 if many == 1 else 2.0) / 2 - w / 2, w, w, h, juice(k + q * 2), r, z, True))
                z += h + 0.26
                w *= 0.62
    elif lay == "giant":
        T = [(0, 0, 2.2, 2.2, 2.3, juice(0), rng.random() < 0.4, 0, True)]
    elif lay == "row":                                                        # long flat ones, one behind another, like slices
        n = 5
        T = [(i * 0.74, 0, 0.5, 3.0, 0.8 + 0.42 * (n - 1 - i), juice(i), False, 0, True) for i in range(n)] if rng.random() < 0.5 else [(0, i * 0.74, 3.0, 0.5, 0.8 + 0.42 * (n - 1 - i), juice(i), False, 0, True) for i in range(n)]
    pts = [(x + a * sx, y + b * sy, z + c) for x, y, sx, sy, h, _q, _r, z, _l in T for a in (0, 1) for b in (0, 1) for c in (-0.16, h + 0.1)]
    if full:
        pts = [(0, 0, 0), (3.4, 0, 0), (0, 3.4, 0), (3.4, 3.4, 0)]
    G = Tanks(g, rng, L, pts, ch(METALS), 0.92 if not full else 1.0)
    if full:
        G.s = g.m / ch([3.0, 3.6, 4.2])
        G.o = g.cols / 2, g.rows / 2 - 2.6 * G.s
    T = [q for q in T if G.seen(q[0], q[1], q[2], q[3], q[7] + q[4])]
    ground = np.zeros((g.rows, g.cols), bool)
    for q in T:                                                               # the shadow they throw on the floor
        if q[7] == 0:
            ground |= _mask(g, [(False, G.foot(q))], 0, 0)
    _shadow(g, ground, (-0.5, -0.25, -0.8), ramp, V, 0.05, 0.02, 0.6)
    top_of = {(round(q[0] + q[2] / 2, 3), round(q[1] + q[3] / 2, 3), round(q[7] - 0.26, 3)) for q in T}
    for q in _order(T):
        if (round(q[0] + q[2] / 2, 3), round(q[1] + q[3] / 2, 3), round(q[7] + q[4], 3)) in top_of:
            q = q[:8] + (False,)                                              # one stands on it: no lamp in this lid
        G.tank(q)
    doc = Doc(W, H, bg)
    g.finish(doc)
    how, tags = say[lay]
    kind = nm if same and pool is LAVA else sets[0][0] if same else "Molten Metal And Ink" if pool is MOLTEN else "Rainbow"
    title = f"{how}, Glass Filled With Glowing Liquid Wax, Dithered Isometric 3D Pixel Art In {kind} Colors, Retro Futuristic Lava Lamp Lab"
    inf = _out(key, name, title, [name, how, "Pixel Lava Lab"], "Isometric glass tanks with wax that rises, melts together, comes apart and runs round the corner.",
               ["isometric", "lava lamp", "tank", "glass", "liquid", "wax", "dither", "pixel art", "3d", "retro", "laboratory", "futuristic", "glowing", "geometric"] + tags, sets[0][3][1:4] if same else C[1:4], bg)
    inf["own_page"] = True
    return doc, inf


def lava_tanks(rng, W, H, pal=None):
    return _tank_page(rng, W, H, "lava_tanks", ["stairs", "stairs", "field", "towers"], "Isometric Lava Tanks",
                      {"stairs": ("Stepped Isometric Lava Tanks", ["cube", "stairs"]), "field": ("Rows Of Isometric Lava Tanks", ["cube", "pattern"]), "towers": ("Tall Isometric Lava Tanks", ["cube", "tower"])})


def lava_lab(rng, W, H, pal=None):
    return _tank_page(rng, W, H, "lava_lab", ["jars", "jar_field", "blocks", "blocks", "city", "city", "cake", "cakes", "giant", "row"], "Isometric Lava Lab",
                      {"jars": ("Round Lava Jars", ["cylinder", "jar"]), "jar_field": ("Field Of Lava Jars", ["cylinder", "jar", "pattern"]), "blocks": ("Lava Tank Blocks", ["cube", "block"]), "city": ("Lava Tank City", ["city", "block", "pattern"]), "cake": ("Lava Tower", ["tower", "stack"]),
                       "cakes": ("Stacked Lava Towers", ["tower", "stack"]), "giant": ("Giant Lava Tank", ["cube", "aquarium"]), "row": ("Lava Slices", ["slices", "stairs"])})


# ---------------------------------------------------------------- curtains of wax
DEEP = [("Sunset", ["#1A0B3A", "#4A1470", "#A01F7A", "#E8405A", "#FF8A3C", "#FFD25A"]), ("Ocean", ["#05122E", "#0B2F6A", "#0F62A8", "#1FA0C8", "#5FE0CC", "#E0FFD8"]), ("Candy", ["#FFE4F0", "#FFB0D0", "#FF7AB8", "#C86AF0", "#7A6AFF", "#5AC8FF"]),
        ("Forest", ["#06180F", "#0F3A24", "#1F6A34", "#5AA82E", "#B8DC3A", "#FFF59A"]), ("Magma", ["#0E0508", "#3A0A14", "#7E101C", "#D42A1C", "#FF7A1E", "#FFE07A"]), ("Rainbow", ["#1B1040", "#3A3AD8", "#1FA8D8", "#2FC878", "#FFD23A", "#FF5A5A"]),
        ("Peach", ["#FFF1DC", "#FFD0A8", "#FF9A7A", "#F0607A", "#B03A8A", "#5A2A8A"]), ("Night", ["#04040C", "#14143A", "#2A2A78", "#5A3AC8", "#B05AF0", "#FFA8E8"])]


def lava_layers(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    want = params.get().background
    nm, C = ch([q for q in DEEP if want != "dark" or luminance(q[1][0]) < 0.05])
    if want not in ("dark", "white", "light") and rng.random() < 0.3:
        C = C[::-1]
    g = Grid(W, H, C[0], 250, 125000)
    L = _sun(rng)
    m = g.m
    n = ch([4, 5, 5])
    way = ch(["drip", "drip", "both", "both", "rise"])
    yy = np.mgrid[0:g.rows, 0:g.cols][0] / g.rows
    g.bg = C[0]
    ramp = [mix(C[0], "#000000", 0.35), C[0], mix(C[0], C[1], 0.45)]
    g.ramps[0], g.V = ramp, np.clip(0.45 + 0.55 * yy, 0, 1)
    live = anim.t() is not None
    t = anim.t() if live else 0.0
    for k in range(n):                                                        # from the back to the front: larger, nearer to the edge, quicker
        f = k / (n - 1)
        c = C[k + 1] if n == 5 else C[1 + round(f * 4)]
        B = []
        size = 0.55 + 0.6 * f
        turns = anim.per_loop(18 - 7 * f) if live else 1
        for e in {"drip": (0,), "rise": (1,), "both": (0, 1)}[way]:
            reach = (0.62 if way != "both" else 0.40) * (1 - 0.72 * f) + 0.05
            s = 1 if e else -1
            cols = max(4, round(g.cols / (m * 0.115 * size)))
            for i in range(-1, cols + 1):
                x = g.cols * (i + 0.5 + v(-0.2, 0.2)) / cols
                r = m * 0.075 * size * v(0.75, 1.2)
                deep = reach * g.rows * (v(0.35, 1.0) if rng.random() < 0.6 else v(0.1, 0.4))
                p, a = v(0, 1), v(0.10, 0.22)
                d = deep * (1 + a * math.sin(TAU * (t * turns + p)))          # the drip grows and shrinks
                base = g.rows * (1.0 if e else 0.0) - s * (reach * g.rows * 0.25)
                q, y = 0.0, 0.0
                while y < d:                                                  # wide at the root, thin, a round drop at the end
                    q = y / max(1, d)
                    B.append((x + m * 0.012 * math.sin(3 * q + p * 9 + TAU * t * turns), base - s * y, r * (1.25 - 1.3 * q + 0.75 * q * q)))
                    y += r * 0.42
                B.append((x + m * 0.012 * math.sin(3 + p * 9 + TAU * t * turns), base - s * d, r * (1.0 + 0.12 * math.sin(TAU * (t * turns + p + 0.2)))))
                if rng.random() < 0.15:                                       # one that came off, and falls or climbs on over the page
                    w0, (each, on) = v(0, 1), anim.relay(17 - 4 * f) if live else (1, 0)
                    y0 = base - s * d
                    y1 = g.rows * (-0.12 if e else 1.12)
                    for o in range(each):                                     # it drifts, it does not drop
                        w = ((o + t * on) / each + w0) % 1.0
                        z, grow = _float(w, 0.35, 0.02), min(1.0, w / 0.12)
                        B.append((x + m * 0.012 * math.sin(3 + p * 9), y0 + (y1 - y0) * z, r * 0.62 * grow))
                        B.append((x + m * 0.012 * math.sin(3 + p * 9), y0 + (y1 - y0) * _float(max(0.0, w - 0.05), 0.35, 0.02), r * 0.3 * grow))
            for i in range(round(g.cols / (m * 0.09)) + 2):                   # the edge they hang from
                B.append(((i + v(-0.4, 0.4)) * m * 0.09, g.rows * (1.0 if e else 0.0) - s * (reach * g.rows * 0.16 + m * v(-0.03, 0.02)), m * 0.085 * size * v(0.8, 1.15) + reach * g.rows * 0.10))
        M, F, lum, gl = _melt(B, g.cols, g.rows, m, L, m * 0.0016 * m)
        if way != "both":                                                     # nothing shows through between the edge and the page's own
            M[: round(g.rows * reach * 0.16)] |= way == "drip"
            if way == "rise":
                M[g.rows - round(g.rows * reach * 0.16):] = True
        _shadow_all(g, M, L, m, 0.35 + 0.15 * f)
        R = [mix(c, "#0A0428", 0.55), mix(c, "#1A0838", 0.25), c, mix(c, "#FFFFFF", 0.35), mix(c, "#FFFFFF", 0.85)]
        val = np.clip(0.16 + 0.62 * lum, 0, 0.86)
        g.put(M, 0, 0, R, np.clip(val + gl * (1 - val) * (0.5 + 0.5 * f), 0, 1))
    doc = Doc(W, H, g.bg)
    g.finish(doc)
    how = {"drip": "Dripping", "rise": "Rising", "both": "Dripping And Rising"}[way]
    title = f"Layers Of {how} Lava In {nm} Colors, Colorful 3D Liquid Wax One Behind Another, Dithered Pixel Gradient, Retro Melting Background"
    inf = _out("lava_layers", f"{how} Lava Layers", title, [f"{how} Lava Layers", "Colorful Melting Background", "Dithered Liquid Curtains"], "Curtains of wax one behind another, each in its own colour.",
               ["lava", "layers", "melting", "dripping", "liquid", "wax", "paint", "dither", "3d", "gradient", "colorful", "retro", "y2k", "abstract", "slime", nm.lower()], C[2:5], g.bg)
    inf["own_page"] = True
    return doc, inf


def _shadow_all(g, M, L, m, k):
    """A soft shadow over whatever lies below, in its own colours."""
    b = max(1, round(m * 0.018))
    pad = 3 * b + 2
    dx, dy = round(-L[0] * m * 0.045), round(-L[1] * m * 0.045)
    s = np.clip((_soft(np.pad(M.astype(float), pad, mode="edge"), b) - 0.1) / 0.9, 0, 1)
    s = np.pad(s, ((abs(dy), abs(dy)), (abs(dx), abs(dx))), mode="edge")[pad + abs(dy) - dy:, pad + abs(dx) - dx:][:g.rows, :g.cols]
    g.V = g.V * (1 - k * s)


STYLES = {"lava_type": "Lava lamp letters (type a word)", "lava_glass": "Lava lamps in many shapes", "lava_tanks": "Isometric lava tanks", "lava_lab": "Lava jars, towers and tank cities", "lava_layers": "Dripping layers of lava"}
GENERATORS = {"lava_type": lava_type, "lava_glass": lava_glass, "lava_tanks": lava_tanks, "lava_lab": lava_lab, "lava_layers": lava_layers}
