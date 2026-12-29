"""Lava in new places (own designs), all of it the wax of vsg/wax.py:
  lava_poster  - a big word, and wax in front of it that bends the letters like a lens and turns their colours round
  lava_lines   - stripes that climb over the wax: it shows only in their bend and their colour
  lava_tiles   - one lamp over a grid of tiles, each in colours of its own
  lava_windows - one lamp behind many computer windows, each with another liquid
  lava_orbs    - glass balls with a lamp inside"""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import wordbank as _wb
from . import anim, params
from .core import Doc, luminance, mix
from .geoart import AND, SUB, _out, _put
from .geoart62 import LAVA, Grid, _shadow, _sun
from .geoart66 import MOLTEN, _juice, _pick, _room, _wall, _wax_in
from .geoart67 import _turn
from .geoart68 import _page
from .geoart69 import _areas, _blur, _set_words
from .geoart70 import RIM, _grid, _wax
from .overprint import SC, _clip, _polys, _union

TAU = math.tau
#         name, page, letters, wax, letters in the wax
FOUR = [("Red Alert", "#F4EBDD", "#14110F", "#FF3B1F", "#FFE3C2"), ("Acid", "#D8FF3C", "#120F1C", "#FF4FB0", "#FFF6D8"), ("Cobalt", "#1F35FF", "#F4EFE4", "#FF6A2E", "#140B3A"), ("Tangerine", "#FF7A1F", "#3A0A2E", "#FFD84A", "#D81E5A"), ("Bubblegum", "#FFB4D8", "#E0162E", "#3A2BE0", "#FFE7F2"),
        ("Midnight", "#0E0A24", "#FF5A36", "#FFC23A", "#5A1470"), ("Slime", "#0C1A12", "#F2F7E4", "#5BE03A", "#0A3A24"), ("Lilac", "#CDB8FF", "#2A0F6E", "#FF6F4A", "#FFF3C8"), ("Mint", "#A8EED2", "#0F3A4A", "#FF4A6A", "#FFF1D6"), ("Mustard", "#F2B51F", "#1C1410", "#E8432E", "#FFF0CC"),
        ("Ink", "#F6F3EC", "#0D0D10", "#C9FF2E", "#0D0D10"), ("Night Shift", "#0D0D10", "#F6F3EC", "#7A3BFF", "#FFE45A"), ("Sky", "#8FD3FF", "#0B2C7A", "#FFF04A", "#E0305A")]
WORDS = ["LAVA", "MELT", "SLOW DOWN", "GO WITH THE FLOW", "FLOW", "HOT", "GOO", "STAY WARM", "GROOVY", "MAGMA", "HEAT WAVE", "MOLTEN", "EASY NOW", "TAKE IT SLOW", "WARM UP", "DRIFT", "LIQUID", "OOZE", "GOOD VIBES", "MEGA MELT"]
WORDS = _wb.plus(WORDS, _wb.SOFT)


def _four(rng, tint=True):
    want = params.get().background
    P = [q for q in FOUR if (luminance(q[1]) < 0.06 if want == "dark" else luminance(q[1]) > 0.75 if want in ("white", "light") else True)] or FOUR
    nm, a, b, c, d = rng.choice(P)
    return nm, "#FFFFFF" if want == "white" else a, b, c, d


def _raster(G, cols, rows, step, rim):
    """Clipper polygons as a net of 0..1, soft along the edges."""
    import pyclipper as pc
    k = 3
    im = Image.new("L", (cols * k, rows * k), 0)
    d = ImageDraw.Draw(im)
    for r in sorted(G, key=lambda r: -abs(pc.Area(r))):
        d.polygon([((p / SC / step + rim + 0.5) * k, (q / SC / step + rim + 0.5) * k) for p, q in r], fill=255 if pc.Orientation(r) else 0)
    return np.asarray(im, float).reshape(rows, k, cols, k).mean((1, 3)) / 255


def _at(M, J, I):
    """The net M at places between its points."""
    h, w = M.shape
    I, J = np.clip(I, 0, w - 1.001), np.clip(J, 0, h - 1.001)
    i, j = I.astype(int), J.astype(int)
    a, b = I - i, J - j
    return (M[j, i] * (1 - a) + M[j, i + 1] * a) * (1 - b) + (M[j + 1, i] * (1 - a) + M[j + 1, i + 1] * a) * b


def _deep(F, n=5):
    """How high the wax stands (0..1), from how deep one is in it: steep at the edge, round on top."""
    return np.sqrt(np.clip(1 - (1 - np.clip(F / 0.085, 0, 1)) ** 2, 0, 1))


def lava_poster(rng, W, H, pal=None):
    ch = rng.choice
    word = "".join(q for q in params.typed() if q.isalnum() or q in "!?& ")[:24].strip() or ch(WORDS)
    nm, a, b, c, d = _four(rng)
    key = ch(["bebas", "montserrat_bold", "bebas", "fredoka", "shrikhand"])
    many = len(word) <= 7 and " " not in word and rng.random() < 0.45         # the word again and again down the page
    m, step, X, Y = _grid(W, H, 170000, RIM)
    if many:
        n = max(2, min(7, round(H / W * {1: 2, 2: 2, 3: 3}.get(len(word), 4.2) * (1.0 if key != "bebas" else 0.8))))
        L = []
        for i in range(n):
            L += [([[(x, y + int(i * H / n * SC)) for x, y in r] for r in q[0]],) for q in _set_words(word, key, W, H / n, wide=0.93, room=0.84, tall=9, narrow=0.3, broad=2.4)]
    else:
        L = _set_words(word, key, W, H, wide=0.90, room=0.78, tall=2.6, narrow=0.45, broad=1.9)
    G = [r for q in L for r in q[0]]
    F = _blur(_wax(rng, X, Y, W / m, H / m, False), 2)
    U = _blur(np.tanh(np.clip(F, 0, None) / 0.075), 14)
    gy, gx = np.gradient(U)
    z = np.sqrt(gx * gx + gy * gy) + 1e-9                                     # never further than so far, so that no letter tears
    q = np.tanh(z * m / step * 0.09) / z
    gx, gy = gx * q, gy * q
    J, I = np.mgrid[0:F.shape[0], 0:F.shape[1]].astype(float)
    k = 0.055 * m / step                                                      # the wax is a thick lens: what lies behind it is drawn to the middle
    M = _blur(_raster(G, F.shape[1], F.shape[0], step, RIM), 1)
    inside = _at(M, J + gy * k, I + gx * k)
    page = _page(W, H)
    doc = Doc(W, H, a)
    for n in ("Letters", "Lava", "Bent letters", "Shine"):
        doc.layer(n)
    o = -RIM * step
    wax = _clip(_areas(F, 0.0, step, o, o), page, AND)
    _put(doc, "Letters", _clip(_clip(G, page, AND), wax, SUB), b)
    _put(doc, "Lava", wax, c)
    _put(doc, "Bent letters", _clip(_clip([r for r in _areas(inside, 0.5, step, o, o) if len(r) > 4], wax, AND), page, AND), d)
    ey, ex = np.gradient(_blur(F, 9))                                         # light along the upper left of every lump
    e = (ex + ey) / (np.sqrt(ex * ex + ey * ey) + 1e-9) / 1.41421
    S = np.minimum((e - 0.62) * 0.05, np.minimum(F - 0.014, 0.027 - F))
    _put(doc, "Shine", _clip([r for r in _areas(S, 0.0, step, o, o) if len(r) > 14], page, AND), mix(c, "#FFFFFF", 0.75))
    nice = word.title()
    title = f"{nice} Bold Poster With Melting Lava Blobs That Bend The Letters, {nm} Colors, Flat Liquid Lens Typography, Groovy Modern Print"
    inf = _out("lava_poster", f"{nice} Lava Poster", title, [f"{nice} Liquid Typography", f"{nice} Lava Lamp Lettering", "Bent Type Poster"], f"The word {nice} in big type behind lumps of wax that bend it like a lens.",
               ["typography", "poster", "lava lamp", "liquid", "blob", "lettering", "bold", "distorted", "lens", "groovy", "flat", "melting", "word"] + word.lower().split(), [a, c, b], a)
    inf["own_page"] = True
    return doc, inf


#          name, page, stripes, wax, stripes on the wax
PAIRS = [("Black And White", "#F7F4EC", "#0E0D12", "#0E0D12", "#F7F4EC"), ("Hot Pink", "#FFE6F0", "#E0125E", "#E0125E", "#FFD23A"), ("Ember", "#16060A", "#8A1420", "#FF5A1F", "#FFE08A"), ("Lagoon", "#04182E", "#0F5A8A", "#1FD0C0", "#F0FFD8"), ("Lime", "#0E1A10", "#2F6A2A", "#C8F03C", "#12240E"),
         ("Sherbet", "#FFF0D8", "#FF8A5A", "#FF3F7A", "#FFF0D8"), ("Violet", "#150A32", "#5A34C8", "#FF8AE0", "#3A0F6A"), ("Cobalt", "#EEF0FF", "#2B3BFF", "#FF5A2E", "#FFE8C8"), ("Mustard", "#FFC93A", "#2A160A", "#E8402A", "#FFF0C8"), ("Mint", "#D8F8E8", "#0F8A6A", "#0F3A4A", "#8AF0C0")]


def _slopes(U, most):
    """The heights U, nowhere rising by more than most from one place to the next (their steep edges become slopes)."""
    for _ in range(int(float(U.max()) / most) + 2):
        for ax in (0, 1):
            for z in (1, -1):
                V = np.roll(U, z, ax)
                if ax == 0:
                    V[0 if z == 1 else -1] = U[0 if z == 1 else -1]
                else:
                    V[:, 0 if z == 1 else -1] = U[:, 0 if z == 1 else -1]
                U = np.minimum(U, V + most)
    return U


def _finer(A, k):
    """A on a net k times as fine; place (j, i) of the old one is (j k, i k) of the new one."""
    r, c = A.shape
    for ax, n in ((0, r), (1, c)):
        q = np.arange((n - 1) * k + 1) / k
        i = np.minimum(q.astype(int), n - 2)
        t = (q - i)[:, None] if ax == 0 else (q - i)[None, :]
        A = np.take(A, i, ax) * (1 - t) + np.take(A, i + 1, ax) * t
    return _blur(A, k)


def lava_lines(rng, W, H, pal=None):
    if params.get().word_set >= 5:                                            # (designs from before stay as they were)
        from . import geoart110
        return geoart110.draw(rng, W, H)
    ch, v = rng.choice, rng.uniform
    want = params.get().background
    P = [q for q in PAIRS if (luminance(q[1]) < 0.06 if want == "dark" else luminance(q[1]) > 0.7 if want in ("white", "light") else True)] or PAIRS
    nm, a, b, c, d = ch(P)
    a = "#FFFFFF" if want == "white" else a
    m, step, X, Y = _grid(W, H, 190000, RIM)
    F = _blur(_wax(rng, X, Y, W / m, H / m, False), 3)
    U = _blur(_deep(F), 4)
    way = ch(["across", "across", "up", "slant", "rings"])
    n = ch([26, 32, 40]) if way != "rings" else ch([24, 30])
    if way == "rings":
        px, py = v(-0.3, 0.3) * W / m, v(-0.3, 0.3) * H / m
        s = np.hypot(X - px, Y - py)
    else:
        an = {"across": 0.0, "up": math.pi / 2, "slant": ch([-1, 1]) * v(0.5, 0.9)}[way]
        s = X * math.sin(an) + Y * math.cos(an)
    lift = ch([0.045, 0.060, 0.075])
    flow = _turn(5)
    U = _blur(_slopes(np.maximum(U, 0.0), 0.62 * step / m / lift), 9)         # never as steep as the stripes themselves: else they fold back, and break into cells that flash
    z = 3 if anim.t() is not None else 2                                      # the stripes are finer than the wax: they get a finer net
    s, U = _finer(s, z), _finer(U, z)
    G = np.cos(TAU * ((s + lift * U) * n - flow))
    page, o = _page(W, H), -RIM * step
    doc = Doc(W, H, a)
    for q in ("Stripes", "Lava", "Stripes on the lava"):
        doc.layer(q)
    wax = _clip(_areas(F, 0.0, step, o, o), page, AND)
    thin = v(0.15, 0.55)
    flat = np.cos(TAU * (s * n - flow))                                       # behind the wax the stripes stay as they are: only those on it bend
    S = _clip([r for r in _areas(flat - thin, 0.0, step / z, o, o) if len(r) > 5], page, AND)
    T = _clip([r for r in _areas(G + 0.25 - 0.55 * U, 0.0, step / z, o, o) if len(r) > 5], page, AND)
    _put(doc, "Stripes", _clip(S, wax, SUB), b)
    _put(doc, "Lava", wax, c)
    _put(doc, "Stripes on the lava", _clip(T, wax, AND), d)
    title = f"Lava Lamp Blobs In Op Art Stripes, {nm} Line Relief, 3D Illusion Of Rising Wax, Bold Two Tone Hypnotic Background, Groovy Poster"
    inf = _out("lava_lines", f"{nm} Striped Lava", title, [f"{nm} Lava Lines", "Op Art Lava Lamp", "Striped Blob Illusion"], "Stripes that climb over lumps of rising wax.",
               ["op art", "stripes", "lines", "lava lamp", "blobs", "optical illusion", "relief", "3d", "hypnotic", "groovy", "poster", "wavy", nm.lower()], [c, d, b], a)
    inf["own_page"] = True
    return doc, inf


#        name, colours: page and wax are drawn from them, tile by tile
SETS = [("Pop", ["#FF3B6B", "#FFD23A", "#2B5BFF", "#FFF3E0", "#1A1030", "#19C6A8"]), ("Seventies", ["#E8542A", "#F5B32A", "#7A2E1C", "#FBE9C6", "#2F6F62", "#F08A5A"]), ("Candy", ["#FF7AB8", "#8A5BFF", "#FFE07A", "#FFF1F7", "#FF5A4A", "#7AD8FF"]), ("Night", ["#0F0B2E", "#FF4FA0", "#5B3BFF", "#22D8D0", "#FFE66A", "#2A1A66"]),
        ("Fire", ["#1C0508", "#C81E1E", "#FF6A1F", "#FFC23A", "#FFF0C8", "#7A0F2A"]), ("Garden", ["#0F4A3A", "#8AD04A", "#FFF6D8", "#FF7A5A", "#F2C83A", "#1F8A7A"]), ("Ink", ["#0F0F14", "#F5F1E8", "#FF4A2A", "#F5F1E8", "#0F0F14", "#C9C2B4"]), ("Sorbet", ["#FFD8C0", "#FF8A7A", "#C84AA8", "#FFF6EC", "#6A3AC8", "#FFC24A"])]


def lava_tiles(rng, W, H, pal=None):
    ch = rng.choice
    want = params.get().background
    nm, C = ch([q for q in SETS if q[0] in ("Night", "Fire", "Ink")] if want == "dark" else SETS)
    m, step, X, Y = _grid(W, H, 170000, RIM)
    F = _blur(_wax(rng, X, Y, W / m, H / m, False), 2)
    page, o = _page(W, H), -RIM * step
    k = ch([2, 3, 3, 4])
    nx, ny = max(1, round(W / m * k)), max(1, round(H / m * k))
    how = ch(["squares", "squares", "rounds", "bars", "bars", "mixed", "rings"])
    if how == "bars":
        nx, ny = (ch([5, 7, 9]), 1) if W >= H * 0.9 else (1, ch([5, 7, 9]))
    tw, th = W / nx, H / ny
    far = lambda p, q: sum(abs(int(p[i:i + 2], 16) - int(q[i:i + 2], 16)) for i in (1, 3, 5))
    doc = Doc(W, H, C[0])
    for q in ("Tiles", "Lava"):
        doc.layer(q)
    disc = lambda x, y, r: _polys([[(x + r * math.cos(TAU * i / 96), y + r * math.sin(TAU * i / 96)) for i in range(96)]])
    wax = _clip(_areas(F, 0.0, step, o, o), page, AND)
    core = _clip([r for r in _areas(F, 0.034, step, o, o) if len(r) > 5], page, AND)
    ground, lava, heart, last = {}, {}, {}, {}

    def lay(area, seen=()):
        """An area with a ground, wax and the heart of the wax in three colours that go together."""
        for _ in range(60):
            g, w_, z = rng.sample(C, 3)
            if far(g, w_) > 190 and far(w_, z) > 110 and far(g, z) > 60 and g not in seen:
                break
        ground.setdefault(g, []).extend(area)
        lava.setdefault(w_, []).extend(_clip(wax, area, AND))
        heart.setdefault(z, []).extend(_clip(core, area, AND))
        return g
    E = 0.35                                                                  # neighbours overlap by a hair: no line of light between them
    for j in range(ny):
        for i in range(nx):
            x, y = i * tw, j * th
            Q = _clip(_polys([[(x - E, y - E), (x + tw + E, y - E), (x + tw + E, y + th + E), (x - E, y + th + E)]]), page, AND)
            by = [last.get((i - 1, j)), last.get((i, j - 1))]
            kind = how if how != "mixed" else ch(["squares", "rounds", "rings", "squares"])
            if kind == "rounds":
                R = disc(x + tw / 2, y + th / 2, min(tw, th) * 0.44)
                g = lay(_clip(Q, R, SUB), by)
                lay(R, [g])
            elif kind == "rings":
                g = None
                for q in range(3):
                    r = min(tw, th) * (0.46 - 0.155 * q)
                    R0, R1 = disc(x + tw / 2, y + th / 2, r), disc(x + tw / 2, y + th / 2, r - min(tw, th) * 0.155)
                    if q == 0:
                        g = first = lay(_clip(Q, R0, SUB), by)
                    g = lay(_clip(R0, R1, SUB) if q < 2 else R0, [g])
                g = first
            else:
                g = lay(Q, by)
            last[(i, j)] = g
    for c, R in ground.items():
        _put(doc, "Tiles", _union(R), c)
    for S in (lava, heart):
        for c, R in S.items():
            _put(doc, "Lava", _union(R), c)
    say = {"squares": "Color Block Grid", "rounds": "Grid Of Circles", "bars": "Color Bars", "mixed": "Geometric Tiles", "rings": "Grid Of Rings"}[how]
    title = f"Lava Lamp Blobs Across A {say}, {nm} Colors, Bold Flat Pop Art Pattern, Changing Color In Every Tile, Groovy Seventies Poster"
    inf = _out("lava_tiles", f"{nm} Lava Tiles", title, [f"{nm} Lava {say}", "Pop Art Lava Lamp", "Color Block Blobs"], "One lava lamp over a grid of tiles, with other colours in each.",
               ["lava lamp", "blobs", "grid", "tiles", "color block", "pop art", "geometric", "bauhaus", "flat", "groovy", "seventies", "retro", "pattern", nm.lower()], C[:3], C[0])
    inf["own_page"] = True
    return doc, inf


NAMES_ = ["LAVA.EXE", "GOO.EXE", "MELT.BMP", "WAX.DLL", "BLOB.EXE", "WARM.TXT", "LAMP.EXE", "SLOW.EXE", "MAGMA.SYS", "RELAX.EXE", "OOZE.BMP", "FLOAT.EXE", "HOT.TMP", "MOOD.EXE", "DRIP.SCR"]


def lava_windows(rng, W, H, pal=None):
    from .geoart62 import BAYER
    from .retro_os2 import blit, pointer
    from .retro_os3 import _desk, _finish
    ch, v = rng.choice, rng.uniform
    o, skin = _desk(rng, W, H, ["classic", "classic", "classic", "bubblegum", "night", "mint", "sky", "butter"])
    m = o.m
    px = max(m / 300, math.sqrt(W * H / 170000))
    cols, rows = math.ceil(W / px), math.ceil(H / px)
    L = _sun(rng)
    cell = min(cols, rows)
    M, V = _wax_in(rng, cols, rows, cell * 0.80, L, 0.95, busy=1.12)
    ty = np.mgrid[0:rows, 0:cols][0] / rows
    dith = np.tile(BAYER, (rows // 8 + 2, cols // 8 + 2))[:rows, :cols]
    pool = LAVA + MOLTEN[:3]
    baths = rng.sample(pool, len(pool))
    how = ch(["scatter", "scatter", "stairs", "tiles", "tiles"])
    A = W / H
    R = []
    if how == "tiles":                                                        # edge to edge, wide ones and tall ones
        S = [(0.03 * m, 0.03 * m, W - 0.06 * m, H - 0.06 * m)]
        for _ in range(40):
            S.sort(key=lambda q: -q[2] * q[3])
            x, y, w, h = S[0]
            if len(S) >= round(5 + 3 * abs(math.log(A)) + 2 * (len(S) % 2)) + 1:
                break
            f, g = v(0.36, 0.64), 0.018 * m
            S = S[1:] + ([(x, y, w * f - g / 2, h), (x + w * f + g / 2, y, w * (1 - f) - g / 2, h)] if w > h * 1.05 else [(x, y, w, h * f - g / 2), (x, y + h * f + g / 2, w, h * (1 - f) - g / 2)])
        R = S
    elif how == "stairs":
        n = ch([5, 6, 7])
        w, h = min(W * 0.52, m * 0.85), min(H * 0.50, m * 0.62)
        R = [(0.05 * W + (0.90 * W - w) * i / (n - 1), 0.05 * H + (0.90 * H - h) * i / (n - 1), w, h) for i in range(n)]
        if rng.random() < 0.5:
            R = [(W - x - w, y, w, h) for x, y, w, h in R]
    else:
        n, best = ch([6, 7, 8]), []
        for i in range(n):
            w, h = m * v(0.36, 0.66), m * v(0.30, 0.50)
            w, h = min(w * max(1, A * 0.75), W * 0.62), min(h * max(1, 0.75 / A), H * 0.55)
            q = max(((v(0.03, 0.97) * (W - w), v(0.03, 0.97) * (H - h)) for _ in range(30)), key=lambda p: min([math.hypot(p[0] + w / 2 - a, p[1] + h / 2 - b) for a, b in best] or [1]))
            best.append((q[0] + w / 2, q[1] + h / 2))
            R.append((*q, w, h))
    names = rng.sample(NAMES_, len(NAMES_))
    for i, (x, y, w, h) in enumerate(R):
        s = lambda q: round(q / px) * px
        x, y, w, h = s(x), s(y), s(w), s(h)
        o.bar = ch([o.bar, o.bar, (baths[i % len(baths)][3][1], baths[i % len(baths)][3][3])]) if skin == "classic" else o.bar
        a, b, c, d = o.win(x, y, w, h, names[i % len(names)], 0.010 * m)
        t = o.t
        o.r(a, b, c, d, o.ink if skin != "night" else "#0A0718")
        i0, j0, i1, j1 = math.ceil((a + t) / px), math.ceil((b + t) / px), math.floor((a + c - t) / px), math.floor((b + d - t) / px)
        i0, j0, i1, j1 = max(0, i0), max(0, j0), min(cols, i1), min(rows, j1)
        if i1 - i0 < 6 or j1 - j0 < 6:
            continue
        nm, top, bot, C = baths[i % len(baths)]
        juice = _juice(top, bot, C)
        q = (slice(j0, j1), slice(i0, i1))
        n1, n2 = len(juice), len(C)
        J = np.clip(np.floor(np.clip(0.06 + 0.94 * ty[q] ** 1.2, 0, 1) * (n1 - 1) + dith[q] * 0.998), 0, n1 - 1).astype(int)
        K = np.clip(np.floor(V[q] * (n2 - 1) + dith[q] * 0.998), 0, n2 - 1).astype(int) + n1
        blit(o.doc, o.L, np.where(M[q], K, J), i0 * px, j0 * px, px, juice + list(C))
    x, y, w, h = R[-1]
    pointer(o, x + w * 0.72, y + h * 0.70)
    say = {"scatter": "Scattered", "stairs": "Cascading", "tiles": "Tiled"}[how]
    title = f"{say} Retro Computer Windows Filled With A Lava Lamp, Dithered Liquid Wax Flowing From Window To Window, Vaporwave Y2K Pixel Art Desktop"
    return _finish(o, "lava_windows", "Lava Lamp Windows", title, ["Lava Lamp Computer Windows", "Dithered Lava Desktop", "Retro Pop Up Lava"], "One lava lamp seen through many old computer windows, each with other colours.",
                   ["lava lamp", "liquid", "dither", "blobs", "pixel art"], skin)


def lava_orbs(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, top, bot, C, want = _pick(rng)
    g = Grid(W, H, "#FFFFFF", 300, 175000)
    L = _sun(rng)
    bg = _wall(rng, want, C, top)
    ramp, V0 = _room(g, rng, bg, C[2])
    lay = ch(["one", "trio", "grid", "grid", "pile", "pile", "planet"])
    w, h, m = g.cols, g.rows, g.m
    pool = [q for q in LAVA if want != "dark" or luminance(q[1]) < 0.1] + (MOLTEN[:3] if rng.random() < 0.4 else [])
    sets = rng.sample(pool, len(pool))
    B = []
    if lay in ("one", "planet"):
        B = [(w / 2, h / 2, m * (0.40 if lay == "one" else 0.30))]
    elif lay == "trio":
        r = min(m * 0.36, max(w, h) * 0.150)
        q = 2.12 * r
        B = [(w / 2 + (i - 1) * q, h / 2, r) for i in range(3)] if w >= h else [(w / 2, h / 2 + (i - 1) * q, r) for i in range(3)]
    elif lay == "grid":
        k = ch([2, 3])
        q = m / k
        nx, ny = max(1, round(w / q)), max(1, round(h / q))
        B = [(w * (i + 0.5) / nx, h * (j + 0.5) / ny, min(w / nx, h / ny) * 0.435) for j in range(ny) for i in range(nx)]
    else:
        for _ in range(900):
            r = m * ch([v(0.20, 0.27), v(0.11, 0.17), v(0.06, 0.10)]) * (1 if len(B) else 1.15)
            x, y = v(0.02, 0.98) * w, v(0.02, 0.98) * h
            if all(math.hypot(x - a, y - b) > (r + s) * 1.03 for a, b, s in B):
                B.append((x, y, r))
                if len(B) > 13 * max(1, w * h / (m * m)) ** 0.7:
                    break
        B.sort(key=lambda q: q[1])
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    hit = np.zeros((h, w), bool)
    for x, y, r in B:
        hit |= np.hypot(xx - x, yy - y) < r
    ring = None
    if lay == "planet":                                                       # a ring round it: behind first, before it later
        x, y, r = B[0]
        a = v(-0.45, 0.45)
        X, Y = (xx - x) * math.cos(a) + (yy - y) * math.sin(a), (-(xx - x) * math.sin(a) + (yy - y) * math.cos(a)) / 0.30
        d = np.hypot(X, Y) / r
        band = (d > 1.32) & (d < 1.95) & ~((d > 1.60) & (d < 1.655))
        q = sets[1][3]
        ring = band, [mix(q[0], "#000000", 0.2)] + q[1:5], np.clip(0.42 + 0.40 * np.sin(np.clip((d - 1.32) / 0.63, 0, 1) * 9) * 0.6 + 0.22 * X / r / 1.9, 0.05, 0.95), Y
        g.put(band & (Y < 0), 0, 0, ring[1], ring[2])
    else:
        _shadow(g, hit, L, ramp, V0, 0.06, 0.03, 0.55)
    for i, (x, y, r) in enumerate(B):
        nm_, top_, bot_, K = sets[(i * 3 + i // 3) % len(sets)] if len(B) > 1 else (nm, top, bot, C)
        x0, y0, n = math.floor(x - r) - 1, math.floor(y - r) - 1, 2 * math.ceil(r) + 3
        gy, gx = np.mgrid[0:n, 0:n] + 0.5
        nx, ny = (gx + x0 - x) / r, (gy + y0 - y) / r
        q = np.hypot(nx, ny)
        P = q < 1
        N = max(12, round(2 * r * 1.12))
        M, U = _wax_in(rng, N, N, N * 0.92, L, 1.0)
        s = 1 - 0.30 * np.clip(q, 0, 1) ** 2.4                                # glass as thick as this makes what is inside look nearer the middle
        s = 0.5 * np.where(q > 1e-6, 1.06 / s * 0.72, 1)
        I, J = (np.clip(0.5 + ny * s, 0, 0.9999) * N).astype(int), (np.clip(0.5 + nx * s, 0, 0.9999) * N).astype(int)
        z = np.sqrt(np.clip(1 - q * q, 0, 1))
        lit = np.clip(-(nx * L[0] + ny * L[1]) * 0.75 + z * 0.55, 0, 1)
        rim = np.clip((q - 0.80) / 0.20, 0, 1)
        juice = _juice(top_, bot_, K)
        body = np.clip(0.06 + 0.94 * np.clip((ny + 1) / 2, 0, 1) ** 1.2 + 0.25 * (rim ** 2) * (ny > 0) - 0.12 * rim, 0, 1)
        g.put(P, x0, y0, juice, body)
        g.put(P & M[I, J], x0, y0, K, np.clip(U[I, J] * (1 - 0.35 * rim ** 2) + 0.05 * lit, 0, 1))
        light = [mix(K[4], "#FFFFFF", 0.65)] * 2
        ux, uy = -L[0] / math.hypot(L[0], L[1]), -L[1] / math.hypot(L[0], L[1])
        ux, uy = (ux, uy) if uy < 0 else (-ux, -uy)
        along, off = nx * ux + ny * uy, nx * -uy + ny * ux
        e = 1.6 / r
        g.put(P & (q > 1 - e), x0, y0, [mix(juice[1], "#FFFFFF", 0.35), mix(juice[1], "#FFFFFF", 0.75)], np.clip(0.5 + 0.7 * along, 0, 1))
        # the lamp of the room in the glass: a bent window above, a thin line of light below
        an = np.arctan2(off, along)
        g.put(P & (q > 0.76) & (q < 0.885) & (np.abs(an) < 0.42) & ~(np.abs(an - 0.16) < 0.045), x0, y0, light)
        g.put(P & (q > 0.86) & (q < 0.86 + max(0.03, 1.3 / r)) & (np.abs(np.abs(an) - math.pi) < 0.55), x0, y0, [mix(K[3], "#FFFFFF", 0.35)] * 2)
    if ring:
        g.put(ring[0] & (ring[3] >= 0), 0, 0, ring[1], ring[2])
    doc = Doc(W, H, bg)
    g.finish(doc)
    say = {"one": "Giant Glass Lava Ball", "trio": "Three Glass Lava Balls", "grid": "Rows Of Glass Lava Balls", "pile": "Glass Lava Marbles", "planet": "Lava Lamp Planet With Rings"}[lay]
    cn = nm if len(B) == 1 else "Rainbow"
    title = f"{say} In {cn} Colors, Dithered 3D Glass Spheres Filled With Liquid Wax, Retro Lava Lamp Pixel Art, Glossy Orbs, Y2K Groovy Poster"
    inf = _out("lava_orbs", say, title, [say, "Dithered Lava Orbs", "Glass Sphere Lava Lamp"], "Glass balls with rising wax inside.",
               ["lava lamp", "glass", "sphere", "ball", "orb", "marble", "dither", "pixel art", "3d", "liquid", "wax", "retro", "groovy", "y2k"] + (["planet", "space"] if lay == "planet" else []), C[1:4], bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"lava_poster": "Poster type bent by lava (type a word)", "lava_lines": "Lava on stripes, rings, dots and other patterns", "lava_tiles": "Lava across color tiles", "lava_windows": "Lava lamp in computer windows", "lava_orbs": "Lava in glass balls and planets"}
GENERATORS = {"lava_poster": lava_poster, "lava_lines": lava_lines, "lava_tiles": lava_tiles, "lava_windows": lava_windows, "lava_orbs": lava_orbs}
