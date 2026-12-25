"""More lava (own designs), all of it alive in a video:
  lava_type   - big glass letters with wax rising in them
  lava_glass  - hearts, stars, bottles, mushrooms... filled like a lava lamp
  lava_tanks  - isometric glass tanks, the wax goes round the corner
  lava_layers - curtains of wax one behind another, each in its own colour"""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import anim, params
from .core import Doc, luminance, mix
from .geoart import _out
from .geoart5 import _letter
from .geoart61 import _soft
from .geoart62 import LAVA, Grid, _float, _height, _melt, _shadow, _sun
from .overprint import SC

TAU = math.tau
ROOMS = ["#14101F", "#2A1748", "#12263F", "#F7EBDC", "#FFB84A", "#E8506A", "#1F6F6A", "#F3E3FA", "#3D5BFF", "#C8F03C", "#FF9EC6", "#0F3A3A"]


def _wax_in(rng, w, h, m, L, size=1.0, pools=(True, True), busy=1.0, soft=0.0042):
    """Wax in a box of w x h cells: pools, and lumps on their way between them. m: the scale. Whole rounds in a loop, so it closes.
    -> where it is, how light (0..1)."""
    v, live = rng.uniform, anim.t() is not None
    t = anim.t() if live else v(0, 1)
    calm, quick = (anim.relay(19), anim.relay(16.5)) if live else ((1, 0), (1, 0))                   # seconds for the way up and down again
    slow = anim.per_loop(9) if live else 1
    B = []
    n = max(2, round(w / (m * 0.17)))
    for i in range(-1, n + 2):
        for e, on in ((1, pools[0]), (0, pools[1])):
            x, r, p = w * (i + 0.5) / n + v(-0.02, 0.02) * m, m * v(0.10, 0.15) * size, v(0, 1)
            if on:
                B.append((x, (h + m * 0.02 if e else -m * 0.06) + m * 0.018 * math.sin(TAU * (t * slow * 2 + p)), r * (1 if e else 0.9)))
    N = max(3, round(w * h / (m * m) * 15 * busy))
    lanes, G = max(1, round(w / (m * 0.24))), []
    N = max(3, round(N / calm[0]))
    for i in range(N):
        r = m * size * v(0.04, 0.105) * (1.0 if i % 3 else 1.2)
        x = w * ((i % lanes) + 0.5 + v(-0.38, 0.38)) / lanes
        each, on = quick if rng.choice([1, 1, 2]) > 1 and r < m * size * 0.075 else calm
        G.append((x, r, i / N + v(0, 0.12), each, on, (-1.5 * r if v(0, 1) < 0.65 else h * v(0.12, 0.26)), h + r * v(1.4, 1.8), v(0, 1)))
    for x, r, q, top, low, z0 in ((x, r, ((j + t * on) / each + a) % 1.0, top, low, z0) for x, r, a, each, on, top, low, z0 in G for j in range(each)):
        up = _height(q)
        y = low + (top - low) * up
        x += m * 0.03 * math.sin(TAU * (q + z0))
        fast, s = 0.85 * abs(math.sin(math.pi * q / 0.45 if q < 0.45 else math.pi * (q - 0.45) / 0.55)) ** 1.3, 1 if q < 0.45 else -1
        B += [(x, y, r)] + [(x, y + s * r * 0.85 * j * fast, r * (1 - (1 - z) * fast)) for j, z in ((1, 0.62), (2, 0.4))]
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


def lava_type(rng, W, H, pal=None):
    ch = rng.choice
    nm, top, bot, C, want = _pick(rng)
    word = "".join(q for q in (params.get().word or "").upper() if q.isalnum() or q in "!?& ")[:24].strip() or ch(WORDS)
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
def lava_tanks(rng, W, H, pal=None):
    ch = rng.choice
    nm, top, bot, C, want = _pick(rng)
    g = Grid(W, H, "#FFFFFF", 300, 175000)
    L = _sun(rng, -1)
    bg = _wall(rng, want, C, top)
    ramp, V = _room(g, rng, bg, C[2])
    lay = ch(["stairs", "stairs", "field", "towers"])
    sets = rng.sample(LAVA, len(LAVA))
    same = rng.random() < 0.35
    # places on an isometric floor: (i, j, height in cubes)
    if lay == "field":
        n = 5                                                                 # all over the page, and on beyond its edges
        T = [(i, j, ch([0.9, 1.2, 1.2, 1.5, 1.9])) for i in range(-7, 12) for j in range(-7, 12)]
    elif lay == "towers":
        T = [(i, j, ch([1.4, 1.9, 2.4, 2.9])) for i in range(3) for j in range(3) if rng.random() < 0.85]
    else:
        n = 3
        T = [(i, j, 0.6 + 0.55 * ((n - 1 - i) + (n - 1 - j))) for i in range(n) for j in range(n)]
    gap = 1.16 if lay != "field" else 1.62
    c30, s30 = math.cos(math.radians(30)), 0.5
    iso = lambda x, y, z: ((x - y) * c30, (x + y) * s30 - z)
    pts = [iso(i * gap + a, j * gap + b, z) for i, j, h in T for a in (0, 1) for b in (0, 1) for z in (-0.16, h + 0.1)]
    x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    s = min(g.cols * 0.92 / (x1 - x0), g.rows * 0.92 / (y1 - y0))
    ox, oy = g.cols / 2 - (x0 + x1) / 2 * s, g.rows / 2 - (y0 + y1) / 2 * s
    if lay == "field":
        s = g.m / ch([3.0, 3.6, 4.2])
        ox, oy = g.cols / 2, g.rows / 2 - n * gap * s30 * s
        T = [(i, j, h) for i, j, h in T if -1.1 * s < ox + iso(i * gap, j * gap, 0)[0] * s < g.cols + 1.1 * s and -1.4 * s < oy + iso(i * gap, j * gap, 0)[1] * s < g.rows + (h + 0.2) * s]
    at = lambda x, y, z: (ox + iso(x, y, z)[0] * s, oy + iso(x, y, z)[1] * s)
    yy, xx = np.mgrid[0:g.rows, 0:g.cols] + 0.5
    T.sort(key=lambda q: q[0] + q[1])
    metal = ch([["#14131C", "#3E3F50", "#8E91A6", "#D8DAE6", "#FFFFFF"], ["#2A1408", "#7A3E10", "#C88424", "#F6CC6A", "#FFF6D8"], ["#0C0A14", "#1E1A2E", "#3A3452", "#6A628A", "#B8B0D8"]])
    ground = np.zeros((g.rows, g.cols), bool)
    for i, j, h in T:                                                         # the shadow they throw on the floor
        q = [at(i * gap + a, j * gap + b, -0.16) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        ground |= _mask(g, [(False, q)], 0, 0)
    _shadow(g, ground, (-0.5, -0.25, -0.8), ramp, V, 0.05, 0.02, 0.6)
    size = max(4, round(s))
    for n_, (i, j, h) in enumerate(T):
        q = (nm, top, bot, C) if same else sets[(i * 2 + j * 3) % len(sets)]
        C_, juice = q[3], _juice(q[1], q[2], q[3])
        X, Y = i * gap, j * gap
        hc = max(4, round(h * s))
        M, U = _wax_in(rng, 2 * size, hc, s * 1.02, L, 0.92, busy=1.1)
        ty = np.mgrid[0:hc, 0:2 * size][0] / hc

        def face(q4, light):
            g.put(_mask(g, [(False, q4)], 0, 0), 0, 0, metal, np.zeros((g.rows, g.cols)) + light)
        # base and lid: thin plates of metal; between them the glass
        o, z0, z1 = 0.03, -0.16, 0.0
        face([at(X - o, Y + 1 + o, z1), at(X + 1 + o, Y + 1 + o, z1), at(X + 1 + o, Y + 1 + o, z0), at(X - o, Y + 1 + o, z0)], 0.62)
        face([at(X + 1 + o, Y + 1 + o, z1), at(X + 1 + o, Y - o, z1), at(X + 1 + o, Y - o, z0), at(X + 1 + o, Y + 1 + o, z0)], 0.26)
        for side in (0, 1):                                                   # left side, then the right one: the wax runs on round the corner
            a, b = ((X, Y + 1), (X + 1, Y + 1)) if side == 0 else ((X + 1, Y + 1), (X + 1, Y))
            q4 = [at(*a, h), at(*b, h), at(*b, 0), at(*a, 0)]
            P = _mask(g, [(False, q4)], 0, 0)
            xa, xb = q4[0][0], q4[1][0]
            u = np.clip((xx - xa) / (xb - xa), 0, 0.9999)
            top_y = q4[0][1] + (q4[1][1] - q4[0][1]) * u
            w = np.clip((yy - top_y) / (h * s), 0, 0.9999)
            I, J = (w * hc).astype(int), ((u + side) * size).astype(int)
            dim = 0.0 if side == 0 else 0.17
            g.put(P, 0, 0, juice, np.clip(0.06 + 0.94 * ty[I, J] ** 1.2 - dim * 1.2, 0, 1))
            g.put(P & M[I, J], 0, 0, C_, np.clip(U[I, J] - dim, 0, 1))
            if side == 0:                                                     # a reflection down the glass
                g.put(P & (np.abs(u - 0.14) < 0.022) & (w > 0.06) & (w < 0.9) & ~((w > 0.68) & (w < 0.74)), 0, 0, [mix(C_[4], "#FFFFFF", 0.6)] * 2)
            e = 0.9 / s
            edge = P & ((u < e * 1.4) | (u > 1 - e * 1.4) | (w < e / h) | (w > 1 - e / h))
            g.put(edge, 0, 0, [mix(juice[1], "#FFFFFF", 0.62 - side * 0.3)] * 2)
        z0, z1 = h, h + 0.1
        face([at(X - o, Y + 1 + o, z1), at(X + 1 + o, Y + 1 + o, z1), at(X + 1 + o, Y + 1 + o, z0), at(X - o, Y + 1 + o, z0)], 0.62)
        face([at(X + 1 + o, Y + 1 + o, z1), at(X + 1 + o, Y - o, z1), at(X + 1 + o, Y - o, z0), at(X + 1 + o, Y + 1 + o, z0)], 0.26)
        face([at(X - o, Y - o, z1), at(X + 1 + o, Y - o, z1), at(X + 1 + o, Y + 1 + o, z1), at(X - o, Y + 1 + o, z1)], 0.84)
        k = 0.16                                                              # a window in the lid, lit from below
        g.put(_mask(g, [(False, [at(X + k, Y + k, z1), at(X + 1 - k, Y + k, z1), at(X + 1 - k, Y + 1 - k, z1), at(X + k, Y + 1 - k, z1)])], 0, 0), 0, 0, [C_[1], C_[2], C_[3]], np.zeros((g.rows, g.cols)) + 0.55 + 0.3 * anim.wave(anim.per_loop(4), n_ * 0.21))
    doc = Doc(W, H, bg)
    g.finish(doc)
    how = {"stairs": "Stepped", "field": "Rows Of", "towers": "Tall"}[lay]
    title = f"{how} Isometric Lava Lamp Tanks, Glass Cubes Filled With Glowing Liquid Wax, Dithered 3D Pixel Art In {nm if same else 'Rainbow'} Colors, Retro Futuristic Lab"
    inf = _out("lava_tanks", "Isometric Lava Tanks", title, ["Isometric Lava Tanks", "Glass Cubes With Glowing Wax", "Pixel Lava Lab"], "Isometric glass tanks with wax that rises, sinks and runs round the corner.",
               ["isometric", "lava lamp", "tank", "cube", "glass", "liquid", "wax", "dither", "pixel art", "3d", "retro", "laboratory", "futuristic", "glowing", "geometric"], C[1:4], bg)
    inf["own_page"] = True
    return doc, inf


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


STYLES = {"lava_type": "Lava lamp letters (type a word)", "lava_glass": "Lava lamps in many shapes", "lava_tanks": "Isometric lava tanks", "lava_layers": "Dripping layers of lava"}
GENERATORS = {"lava_type": lava_type, "lava_glass": lava_glass, "lava_tanks": lava_tanks, "lava_layers": lava_layers}
