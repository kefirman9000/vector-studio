"""Psychedelic grindcore (own designs): unreadable, thorny band lettering in colours that run, so it seems to swell and whirl while nothing
in it moves (the edges of vsg/geoart76.py)."""
import dataclasses
import math

import numpy as np
import pyclipper as pc
from PIL import Image, ImageDraw

from . import anim, metalfin, ownlogo, params, press
from .core import Doc, Shape, mix, polygon
from .geoart import AND, SUB, _out, _put
from .geoart69 import _areas
from .geoart76 import LOOPS, Stage, _colour, _gone, asked
from .geoart78 import MORE, _grow, _right, _spin
from .overprint import SC, _clip, _polys, _union
from .overprint import _to_path as _put_path

TAU = math.tau
LOOKS = ["metal_slam", "metal_slam", "metal_roots", "metal_drip", "metal_drip", "metal_web", "metal_flame", "metal_cells", "metal_gore", "metal_gore", "metal_black", "metal_blade"]
ACID = [("Acid", "#4A5A3A", ["#0A2A0A", "#0F7A2A", "#5AE01F", "#D8FF3A", "#FFFFC8", "#FF8AE0", "#C81FA8", "#4A0A6A"]), ("Toxic Slime", "#1C2A10", ["#050A02", "#1F5A0A", "#5AC81F", "#C8FF2A", "#FFFFD8", "#C8FF2A", "#5AC81F", "#1F5A0A"]),
        ("Burning Red", "#3A0A08", ["#2A0200", "#8A0A04", "#E00A00", "#FF3A14", "#FF8A1F", "#FFE81F", "#FF9A14", "#E02400"]), ("Night Neon", "#14122E", ["#05041A", "#2A0F8A", "#6A1FF0", "#E01FE0", "#FF5AA8", "#FFE8A8", "#1FE8E0", "#0F5AC8"])]


def _logo(rng, W, H, look, word):
    """The black shape of a band logo, as clipper polygons; or a logo of the user's own."""
    p = params.get()
    own = ownlogo.rings(p.logo) if p.logo else None
    if own:
        return ownlogo.thorns(own, {"none": 0, "lots": 2}.get(p.logo_thorns, 1), rng.randrange(10 ** 6))
    from . import metal
    metalfin.CATCH.append([])
    tok = params.use(dataclasses.replace(params.get(), word=word))
    try:
        metal.GENERATORS[look](rng, W, H)
    finally:
        params.reset(tok)
        got = metalfin.CATCH.pop()
    return got[-1] if got else []


def _own():
    """Is there a logo of the user's own, without thorns? Its round parts are kept rounder than those of a thorny one."""
    p = params.get()
    return bool(p.logo and p.logo_thorns == "none" and ownlogo.rings(p.logo))


def _tidy(P, m, d=0.0016):
    """Without the smallest corners and crumbs, which nobody sees and which cost time."""
    P = [ownlogo._fewer(r, m * 0.0002 * SC) for r in P] if _own() else pc.CleanPolygons(P, m * d * SC)
    return _union([r for r in P if len(r) > 2 and abs(pc.Area(r)) > (0.006 * m * SC) ** 2])


def _word(rng):
    """What it says. A logo of the user's own is only called that: its name could be a brand."""
    own = params.get().logo and ownlogo.rings(params.get().logo)
    return params.typed().strip() or (rng.choice(metalfin.WORDS), "CUSTOM LOGO")[bool(own)]


def _tilted(key, make, rng, W, H):
    """The same page while its video turns it from side to side (vsg/sway.py)."""
    from .geoart98 import _marbled
    return _marbled(key, make, False)(rng, W, H)


def phantom_grind(rng, W, H, pal=None):
    if anim.t() is not None and anim.TILT.get() or press.wanted() and not anim.INSIDE.get():
        return _tilted("phantom_grind", phantom_grind, rng, W, H)
    ch = rng.choice
    m = min(W, H)
    room, W0, H0 = anim.ROOM.get(), W, H
    W, H = round(W * room), round(H * room)
    nm, bg, C = asked(ch([q for q in LOOPS if q[0] == "Rainbow"][:1] * 3 + MORE[:1] * 3 + ACID * 2 + MORE[2:3]))
    want = params.get().background
    bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.75)}.get(want, "#07050A")                       # black round the letters: they stand out
    lay = ch(["echo", "echo", "echo", "vortex", "vortex", "rays", "rays"])
    word = _word(rng)
    look = ch(LOOKS)
    look = "metal_slam" if look == "metal_cells" and params.typed().strip() else look           # (a name full of holes can't be read in running colours)
    U = _logo(rng, W0, H0, look, word)
    x0, y0, x1, y1 = metalfin.bounds(U)
    f = min((0.80 if _own() else 0.90) * W0 * SC / (x1 - x0), 0.70 * H0 * SC / (y1 - y0)) * metalfin.size()
    cx, cy = W / 2, H / 2
    at = lambda x, y: [[(int(x * SC + (a - (x0 + x1) / 2) * f), int(y * SC + (b - (y0 + y1) / 2) * f)) for a, b in r] for r in U]
    S = Stage(W, H, bg, C, m)
    hair = m * 0.0050
    G = _tidy(at(cx, cy), m)
    n, step = ch([(3, 0.026), (4, 0.022), (5, 0.018)]), 0
    n, step = (n[0], n[1] * m) if lay != "echo" else (max(5, math.ceil(0.55 * max(W, H) / (0.062 * m))), 0.040 * m)
    rings, d = [metalfin.off(G, m * 0.0085)], m * 0.0085
    for i in range(n):                                                    # outlines round the outline, each wider than the one before
        d += step * (1 + 0.16 * i if lay == "echo" else 1)
        o = pc.PyclipperOffset(2, m * 0.00012 * SC)
        o.AddPaths(pc.CleanPolygons(G, m * 0.0016 * SC) if i and not _own() else G, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        R = [r for r in o.Execute(d * SC) if abs(pc.Area(r)) > (0.03 * m * SC) ** 2 or not i]
        rings.append(_union(R))
    whole = rings[-1]
    gone = params.get().fx_bare == "logo"                                     # what there would be without the letters: the page goes on where they stood
    cut = (lambda P: P) if gone else (lambda P: _clip(P, whole, SUB))
    if lay == "vortex":                                                   # blocks on rings that whirl, every other ring the other way
        r, j = m * 0.10, 0
        while gone and r > m * 0.02:                                          # (and to its very middle)
            r, j = r / 1.24, j - 1
        while r < math.hypot(W, H) / 2 * 1.08:
            r2 = r * 1.24
            k = 26
            for i in range(k):
                a, b = TAU * (i + 0.5 * (j % 2)) / k, TAU * (i + 0.5 * (j % 2) + 0.80) / k
                q = [(cx + z * math.cos(t), cy + z * math.sin(t)) for z, t in [(r * 1.04, a + (b - a) * e / 5) for e in range(6)] + [(r2, b - (b - a) * e / 5) for e in range(6)]]
                T = cut(_polys([_right(q)]))
                if T:
                    S.lay(T, cx, cy, lambda _a, _b, i=i, j=j: i / k * 3 * (1 if j % 2 else -1) + j * 0.12, _spin(1 if j % 2 else -1), hair)
            r, j = r2, j + 1
    elif lay == "rays":                                                   # rays that seem to shoot out
        k, far = 2 * ch([12, 15, 18]), math.hypot(W0, H0) * 0.56
        for i in range(k):
            a, b = TAU * i / k, TAU * (i + 0.62) / k
            nr = 6
            for z in range(-3 if gone else 0, nr + (room > 1)):
                p, q = (0.10 + 0.95 * (z / nr) ** 1.3, 0.10 + 0.95 * ((z + 0.90) / nr) ** 1.3) if z >= 0 else (0.10 * 0.45 ** -z, 0.10 * 0.45 ** (-z - 0.88))      # (z < 0: on to the middle)
                T = cut(_polys([_right([(cx + far * p * math.cos(a), cy + far * p * math.sin(a)), (cx + far * q * math.cos(a), cy + far * q * math.sin(a)), (cx + far * q * math.cos(b), cy + far * q * math.sin(b)), (cx + far * p * math.cos(b), cy + far * p * math.sin(b))])]))
                if T:
                    S.lay(T, cx, cy, lambda _a, _b, i=i, z=z: -z * 0.21 + (i % 2) * 0.5, _grow(1), hair)
    page = _clip(S.wide, S.wide, AND)
    R0 = rings[0]
    if gone:                                                                  # the bands go on inwards
        inner = [rings[1]]
        while lay == "echo" and inner[0] and len(inner) < 60:
            inner.insert(0, metalfin.off(inner[0], -step))
        rings = [[]] + [r for r in inner if r] + rings[2:] if lay == "echo" else [[]]
    first = len([r for r in inner if r]) - 1 if gone and lay == "echo" else 0
    for i in range(len(rings) - 1, 0, -1):                                # the bands between two outlines seem to grow outwards
        B = _clip(_clip(rings[i], rings[i - 1], SUB) if rings[i - 1] else rings[i], page, AND)
        B = _clip(B, metalfin.off(rings[i], -hair * 1.3), AND) if lay == "echo" else B
        S.lay(B, cx, cy, lambda _a, _b, i=i - first: -i * 0.19 + 0.5, None, hair * 0.75, None, None, 1)
    run = ch([(0.0, 1.0, m * 0.62), (1.0, 0.0, m * 0.9), (0.0, -1.0, m * 0.5)])
    if not gone:
        S.lay(G, cx, cy, lambda _a, _b: 0.1, _grow(1), hair * 0.9, None, run)
    what = {"echo": "Pulsing Death Metal Logo", "vortex": "Death Metal Logo In A Whirlpool", "rays": "Death Metal Logo With Shooting Rays"}[lay]
    doc = S.end()
    doc.letters = _put_path(_clip(R0, page, AND))                       # what stands out when the page is turned
    nice = word.title()
    title = f"{nice} In Psychedelic Grindcore Lettering, {what}, {nm} Colors, Motion Illusion That Seems To Move But Stands Still, Trippy Extreme Metal Art"
    inf = _out("phantom_grind", f"{nice} Psychedelic Metal Lettering", title, [f"{nice} Trippy Metal Lettering", "Psychedelic Grindcore Art", "Hypnotic Band Lettering"], f"The word {nice} in thorny band lettering. Only the colours run, and it seems to move.",
               ["metal", "death metal", "grindcore", "band lettering", "psychedelic", "trippy", "optical illusion", "motion illusion", "hypnotic", "rainbow", "op art", "typography", "lettering", "poster", "merch", nm.lower()] + word.lower().split(), [C[1], C[3], C[5]], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- without a single line
def _far(M):
    """How far every point is from the nearest one that is set (exact, one axis after the other)."""
    h, w = M.shape
    big = float(h * h + w * w)
    y, x = np.arange(h, dtype=np.float32), np.arange(w, dtype=np.float32)
    G = np.where(M, 0.0, big).astype(np.float32)
    V = (y[:, None] - y[None]) ** 2
    A = np.stack([(V[j][:, None] + G).min(0) for j in range(h)])
    V = (x[:, None] - x[None]) ** 2
    return np.sqrt(np.stack([(V[i][None] + A).min(1) for i in range(w)], 1))


def _soft(F, r):
    """Blurred, the page going on at its edges."""
    r = max(1, int(round(r)))
    for ax in (0, 1, 0, 1, 0, 1):
        q = np.pad(F, [(r + 1, r) if a == ax else (0, 0) for a in (0, 1)], mode="edge")
        q = np.cumsum(q, axis=ax, dtype=np.float64)
        n = F.shape[ax]
        F = (np.take(q, np.arange(n) + 2 * r + 1, ax) - np.take(q, np.arange(n), ax)) / (2 * r + 1)
    return F


# no dark colours in these: one of them between two bright ones would look like a line
HAZE = [("Rainbow", "#FFFFFF", ["#FF2E4A", "#FF7A1E", "#FFD21E", "#6EE83A", "#1FE0B0", "#1FB4FF", "#6A6AFF", "#E04AF0"]), ("Neon Rainbow", "#FFFFFF", ["#FF1E7A", "#FF5A1E", "#FFE61E", "#3CFF5A", "#0AF0E0", "#2A9AFF", "#9A4AFF", "#FF3AE0"]),
        ("Pastel Rainbow", "#FFFFFF", ["#FF9AB0", "#FFC08A", "#FFF0A0", "#B8F4B0", "#90F0E4", "#90C8FF", "#B8A8FF", "#F4A0F0"]), ("Tropical", "#FFFFFF", ["#FF4A6A", "#FF9A3A", "#FFE04A", "#8AF05A", "#1FE0A8", "#1FC8E8", "#FF7AC8", "#FF5A9A"]),
        ("Cotton Candy", "#FFFFFF", ["#FF6AC0", "#FFA8D8", "#FFE0F0", "#B8E8FF", "#5AC8FF", "#7A9AFF", "#B88AFF", "#F07AF0"]),
        ("Fire", "#FFFFFF", ["#FF2A1E", "#FF5A1E", "#FF8A1E", "#FFC02A", "#FFF05A", "#FFC02A", "#FF8A1E", "#FF4A3A"])]


def _onwards(F, out, px):
    """The colours of the haze where no letters stand: they go on from around the word to its middle. out: how far from the letters, 1 = the short side."""
    lump = _far(out < 0.10) * px < 1e-6
    lump = _far(~lump) * px > 0.06                                            # one lump about the whole word, not every letter's own
    k = max(1, round(0.006 / px))                                             # (it is smooth all over, so it is worked out on a coarser net)
    f, b = F[::k, ::k].astype(np.float64), lump[::k, ::k]
    px = px * k
    free, z, got = (~b).astype(np.float64), np.where(b, 0, f), ~b
    for r in (0.02, 0.05, 0.12, 0.3):                                         # what is near comes in from the edge
        c = _soft(free, r / px)
        z, got = np.where(~got & (c > 0.02), _soft(f * free, r / px) / np.maximum(c, 1e-6), z), got | (c > 0.02)
    for r in [0.05] * 6 + [0.025] * 10 + [0.012] * 20:
        z = np.where(b, _soft(z, r / px), f)
    z = z - 1.9 * _soft(np.where(b, _far(~b) * px, 0), 0.02 / px)             # and the colours climb there
    y, x = (np.minimum(np.arange(n) / k, q - 1) for n, q in zip(F.shape, z.shape))
    i, j = np.minimum(y.astype(int), z.shape[0] - 2), np.minimum(x.astype(int), z.shape[1] - 2)
    u, v = (y - i)[:, None], (x - j)[None]
    z = (z[i][:, j] * (1 - v) + z[i][:, j + 1] * v) * (1 - u) + (z[i + 1][:, j] * (1 - v) + z[i + 1][:, j + 1] * v) * u
    return np.where(lump, z, F).astype(np.float32)


def grind_haze(rng, W, H, pal=None):
    if anim.t() is not None and anim.TILT.get() or press.wanted() and not anim.INSIDE.get():
        return _tilted("grind_haze", grind_haze, rng, W, H)
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    room, W0, H0 = anim.ROOM.get(), W, H
    W, H = round(W * room), round(H * room)
    nm, bg, C = asked(ch(HAZE[:1] * 3 + HAZE[1:2] * 3 + HAZE[2:]))
    lay = ch(["pulse", "pulse", "liquid", "liquid", "liquid", "bloom", "bloom"])
    word = _word(rng)
    U = _logo(rng, W0, H0, ch([q for q in LOOKS if q != "metal_web"]), word)
    x0, y0, x1, y1 = metalfin.bounds(U)
    f = min(0.86 * W0 * SC / (x1 - x0), 0.66 * H0 * SC / (y1 - y0)) * metalfin.size()
    st = np.random.default_rng(rng.getrandbits(32))
    # ---- the logo on a grid, a little wider than the page
    px = m / 250
    e = 6
    cols, rows = math.ceil(W / px) + 2 * e, math.ceil(H / px) + 2 * e
    k = 3
    im = Image.new("1", (cols * k, rows * k), 0)
    a = np.zeros((rows * k, cols * k), int)
    for r in U:                                                               # holes run the other way round
        t = Image.new("1", im.size, 0)
        ImageDraw.Draw(t).polygon([((W / 2 + (x - (x0 + x1) / 2) * f / SC) / px * k + e * k, (H / 2 + (y - (y0 + y1) / 2) * f / SC) / px * k + e * k) for x, y in r], fill=1)
        a += np.asarray(t).astype(int) * (1 if pc.Orientation(r) else -1)
    ink = (a != 0).reshape(rows, k, cols, k).mean((1, 3))
    M = ink > 0.45
    out = _far(M) * px / m
    # ---- one height for every place: it climbs away from the logo, and turns over softly at its rim. A colour stands at every height
    near, wide = _soft(out, 1.5), _soft(out, 11)
    g = np.clip(out / 0.09, 0, 1)
    d = near * (1 - g) + wide * g
    Y, X = (np.arange(rows) - rows / 2)[:, None] * px / m, (np.arange(cols) - cols / 2)[None] * px / m
    warp = 0.0
    if lay == "liquid":                                                       # as if it lay in moving water
        for _ in range(5):
            w, z, q = st.uniform(2.5, 7.0), st.uniform(0, TAU), st.uniform(0, TAU)
            warp = warp + st.uniform(0.6, 1.0) / w * 1.5 * np.sin(w * (X * math.cos(z) + Y * math.sin(z)) + q + 1.3 * np.sin(w * 0.6 * (Y * math.cos(z) - X * math.sin(z)) + q * 2))
    elif lay == "bloom":                                                      # petals all round
        n = ch([5, 6, 8])
        r = np.hypot(X, Y)
        warp = v(0.20, 0.32) * np.cos(n * np.arctan2(Y, X) + 2.2 * np.sin(r * 4.5)) * np.clip(r / 0.45, 0, 1) ** 2
    free = np.clip(d / 0.20, 0, 1)
    F = 2.3 * (d + 0.05) ** 0.72 + warp * free * free * (3 - 2 * free) * 0.75
    glow = 0.5 * _soft(ink, 1) + 0.3 * _soft(ink, 3) + 0.2 * _soft(ink, 6)     # the letters shine into what is round them: nowhere a rim
    F = F - 0.40 * glow
    if params.get().fx_bare == "logo":                                        # without the letters the colours climb on towards the middle of where they stood
        F = _onwards(F, out, px / m)
    F = F[2:-2, 2:-2]
    def told():
        nice = word.title()
        what = {"pulse": "Glowing Out Of The Letters", "liquid": "Liquid Waves", "bloom": "Blooming Petals"}[lay]
        title = f"{nice} In Psychedelic Grindcore Lettering, Smooth {nm} Gradient, {what}, Trippy Extreme Metal Typography, Hypnotic Aura Background"
        inf = _out("grind_haze", f"{nice} Rainbow Haze Metal Lettering", title, [f"{nice} Trippy Metal Lettering", "Psychedelic Aura Lettering", "Hypnotic Rainbow Gradient"], f"The word {nice} in thorny band lettering, melted into one smooth gradient.",
                   ["metal", "death metal", "grindcore", "band lettering", "psychedelic", "trippy", "gradient", "aura", "smooth", "hypnotic", "rainbow", "liquid", "typography", "lettering", "poster", nm.lower()] + word.lower().split(), [C[1], C[3], C[5]], bg)
        inf["own_page"] = True
        return inf
    n, step = 480, 3                                                          # a hundred and sixty steps to one round of the colours
    ring = _colour(C, n)
    if anim.QUICK.get() and anim.t() is None:                                 # only looked at: painted at once
        doc = Doc(W, H, C[0])
        doc.add("Haze", Shape(polygon([(0, 0), (m * 1e-5, 0), (0, m * 1e-5)]), fill=ring[0]))
        doc.paint = (F, e - 2 - 0.5, px)
        doc.letters = _put_path(_areas(_soft(ink, 1) - 0.0, 0.22, px, (0.5 - e) * px, (0.5 - e) * px))      # (for effects on the letters alone)
        return doc, told()
    t = 0.0 if anim.t() is None else _gone(anim.t(), anim.seconds()) / n
    doc = Doc(W, H, C[0])
    doc.layer("Haze")
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    lo, hi = math.floor(F.min() * n / step), math.ceil(F.max() * n / step)
    _put(doc, "Haze", page, ring[int(round(lo * step - t * n)) % n])
    for i in range(lo + 1, hi):                                               # each lies on all those before it: nothing can show between two
        G = _areas(F - i * step / n, 0.0, px, (2 - e + 0.5) * px, (2 - e + 0.5) * px)
        G = [r for r in _tidy_haze(G, m) if len(r) > 2 and abs(pc.Area(r)) > 16]
        if not G:
            continue
        G = [r for r in _clip(G, page, AND) if abs(pc.Area(r)) > (0.0016 * m * SC) ** 2]
        _put(doc, "Haze", G, ring[int(round(i * step - t * n)) % n])
    return doc, told()


def _tidy_haze(G, m):
    return pc.CleanPolygons(G, m * 0.00022 * SC) if G else G


def _plain(rng, word):
    """The word in heavy plain letters, one line for each part of it, all as wide."""
    from .geoart5 import _letter
    key = rng.choice(["montserrat_bold", "bebas", "shrikhand", "fredoka"])
    U, y = [], 0
    lines = word.split()
    if len(lines) == 1 and len(word) > 5:                                     # a long line: tall letters, or it comes out small
        key = "bebas"
    wide = [sum(_letter(q, key)[1] + 40 for q in t) - 40 for t in lines]
    for t, w in zip(lines, wide):
        f = min(1.6, max(wide) / w)
        x = (max(wide) - w * f) / 2
        for q in t:
            P, a = _letter(q, key)
            U += [[(int(u * f + x * SC), int(z * f + y * SC)) for u, z in r] for r in P]
            x += (a + 40) * f
        y += 1000 * f + 60
    return _union([r if pc.Orientation(r) else r for r in U])


def metal_own(rng, W, H, pal=None):
    """Heavy plain letters, or a logo of the user's own, that thorns have grown out of; inked like the other metal logos."""
    from .geoart12 import Kit
    from .metal import METAL
    m = min(W, H)
    bg, tone = metalfin.colours(rng, METAL)
    own = params.get().logo and ownlogo.rings(params.get().logo)
    word = _word(rng)
    if own:
        U = own
    else:
        U = _plain(rng, word)
    U = ownlogo.thorns(U, {"none": 0, "lots": 2}.get(params.get().logo_thorns, 1 if own else rng.choice([1, 2])), rng.randrange(10 ** 6))
    doc = Doc(W, H, bg)
    doc.layer("Logo")
    k = Kit(doc, "Logo", "#000000")
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    k.frame(0, 0, m, None)
    [(U,)], _f = metalfin.fit([(U,)], W, H, 0.90, 0.84)
    import random
    metalfin.ink(random.Random(rng.random()), doc, k, U, tone, bg, page, W, H)
    nice = word.title()
    title = f"{nice} Overgrown With Thorns, Death Metal And Grindcore Style Lettering, Spiky Branching Extreme Metal Typography, Dark Merch Design"
    inf = _out("metal_own", f"{nice} Thorny Metal Lettering", title, [f"{nice} Thorny Lettering", "Branching Metal Typography", "Spiky Band Lettering"], f"{nice}, with thorns growing out of every edge.",
               ["metal", "death metal", "grindcore", "band lettering", "thorns", "spikes", "branches", "gothic", "tattoo", "horror", "dark", "merch", "typography"] + word.lower().split(), tone, bg)
    return doc, inf


STYLES = {"metal_own": "Letters or your own logo, grown over with thorns", "phantom_grind": "Psychedelic grindcore (motion illusion)", "grind_haze": "Psychedelic grindcore, soft rainbow without lines"}
GENERATORS = {"metal_own": metal_own, "phantom_grind": phantom_grind, "grind_haze": grind_haze}
