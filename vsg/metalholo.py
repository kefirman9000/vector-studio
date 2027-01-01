"""Band logos of holographic foil: the thorny letterings of the other metal styles, blown up like balloons that mirror a rainbow."""
import math
import random

import numpy as np

from . import iris, params
from .core import Shape, luminance, mix
from .geoart import AND
from .overprint import SC, _clip, _polys, _to_path, _union

PAGES = {"auto": "Random", "pink": "Soft pink", "sky": "Pink to blue", "mint": "Mint to lilac", "night": "Dark violet glow", "black": "Black", "white": "White", "crumple": "Crumpled dark foil"}
CUTS = {"auto": "Random", "metal_slam": "Brutal and thorny", "metal_drip": "Dripping", "metal_web": "Scythes and cobwebs", "metal_flame": "Flowing flames", "metal_gore": "Horned, with blood", "metal_black": "Blackletter with swashes", "metal_blade": "Blades", "metal_roots": "Roots and branches"}
FOIL = {"holo": "Holographic (light)", "oil": "Oil slick (dark)"}
OPTIONS = ((("metal_holo",), [("mh_foil", "Foil", FOIL), ("mh_page", "Behind", PAGES), ("mh_cut", "Lettering", CUTS)]),)
PAGE = {"pink": ("#FFB4CF", "#FFD3E2", "#F99ABF"), "sky": ("#FFC4DA", "#E0CDF2", "#AEDBF6"), "mint": ("#C4F4E0", "#D4E4FA", "#D9C4F8"), "night": ("#150A30", "#2C1258", "#0A0618"), "black": ("#050406", "#0E0A16", "#050406"), "white": ("#FFFFFF", "#F4F2FA", "#FFFFFF"), "crumple": ("#07050F", "#120A24", "#07050F")}


def _pick(k, q):
    v = getattr(params.get(), k, "auto")
    return q if v in (None, "", "auto") else v


def metal_holo(rng, W, H, pal=None):
    from . import anim
    from .bling import _noise, _soft, _steps
    from .core import Doc
    from .flames import area
    from .geoart92 import _logo, _out, _tidy, _word
    from .metalfin import bounds, fit, move, off
    p, m = params.get(), min(W, H)
    word = _word(rng)
    g = random.Random(rng.getrandbits(40))
    cut = _pick("mh_cut", g.choice(["metal_slam", "metal_slam", "metal_gore", "metal_gore", "metal_black", "metal_black", "metal_drip", "metal_blade", "metal_flame", "metal_web"]))
    where = _pick("mh_page", {"dark": "night", "white": "white", "light": "pink"}.get(p.background) or g.choice(["pink", "pink", "sky", "sky", "mint", "night", "night", "black", "crumple", "crumple", "white"]))
    where = where if where in PAGE else "sky"
    kind = p.mh_foil if p.mh_foil in iris.RAMP else "holo"
    U = _logo(random.Random(g.random()), W, H, cut if cut in CUTS and cut != "auto" else "metal_slam", word)
    [(U,)], _f = fit([(U,)], W, H, 0.84, 0.76)
    U = _tidy(U, m, 0.0009)
    U = off(off(U, 0.0042 * m), -0.0012 * m)                                  # a little fuller: thorns too are balloons
    C = PAGE[where]
    doc = Doc(W, H, C[1])
    for n in ("Behind", "Logo"):
        doc.layer(n)
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    put = lambda n, P, c: P and doc.add(n, Shape(_to_path(P), fill=c, evenodd=True))
    light = luminance(C[1]) > 0.5
    n = 110                                                                   # the page: soft clouds of colour
    s = m / n
    a = np.random.default_rng(g.getrandbits(31))
    Y, X = np.mgrid[0:int(H / s) + 5, 0:int(W / s) + 5].astype(np.float32)
    T = 0.5 + 0.42 * ((X / X.max() - 0.5) * g.choice([-1, 1]) + (Y / Y.max() - 0.5)) + 0.34 * (_noise(a, *X.shape, 40)[:X.shape[0], :X.shape[1]] - 0.5)
    if not light:
        T = np.clip(1 - np.hypot((X / X.max() - 0.5) * 1.35, (Y / Y.max() - 0.5) * 1.5) * 1.35, 0, 1) * 0.5
    cols = _soft(_steps(list(C), 30), 1.5, 48)
    doc.background = cols[0]
    for i in range(1, len(cols)):
        put("Behind", _clip(move(area(T, i / len(cols), s, 1), -1.5 * s, -1.5 * s), page, AND), cols[i])
    if where == "crumple":
        k = 190
        z = m / k
        F = iris.crumpled(int(H / z) + 3, int(W / z) + 3, g.getrandbits(30))
        q = [mix(C[0], c, 0.42) for c in iris.table("oil", 34)]
        for i in range(1, len(q)):
            put("Behind", _clip(move(iris._rings(F, i / len(q), z), -z, -z), page, AND), q[i])
    # the border of a sticker, its shadow, and the thickness of the letters
    dark = mix(C[0], "#2A1040", 0.55) if light else "#020106"
    d = 0.010 * m
    edge = off(off(off(U, 0.030 * m), -0.012 * m), 0.0) if light else off(U, 0.010 * m)
    for i in range(10 if where != "crumple" else 0):                         # (opaque steps of shade would cover the foil there)
        t = i / 9
        put("Logo" if light else "Behind", _clip(off(move(edge, 0.3 * d, 1.1 * d), 0.016 * m * (1 - t)), page, AND), mix(C[1] if light else C[0], dark, (0.03 + 0.20 * t) if light else 0.5 * t))
    if light:
        put("Logo", _clip(edge, page, AND), mix(C[1], "#FFFFFF", 0.72))
    elif where != "crumple":
        for i in range(30):                                                   # a breath of violet light round them
            t = i / 29
            put("Behind", _clip(off(U, 0.060 * m * (1 - t) ** 1.3 + 0.003 * m), page, AND), mix(mix(C[0], C[1], 0.12), "#8A4AE8", 0.42 * t ** 2.2))
    doc.back = [q for _n, L in doc.layers for q in L]
    for i in range(6, 0, -1):
        put("Logo", _clip(off(move(U, 0, 0.9 * d * i / 6), 0.0016 * m), page, AND), mix("#1A0830", "#6A3A9E", 0.55 * (1 - i / 6)))
    put("Logo", _clip(off(U, 0.0022 * m), page, AND), "#23103E" if light else "#0A0418")
    if p.mh_foil == "bare":                                                   # for a video: the foil goes on every frame (mosh.py)
        put("Logo", U, iris.KEY)
    else:
        from .press import _cover
        side = round(max(W, H) / m * 900)
        flat = np.full((round(H / max(W, H) * side), round(W / max(W, H) * side), 3), 190, np.uint8)
        K = _cover(W, H, U, side)
        flat = np.full((*K.shape, 3), 190, np.uint8)
        iris.shapes(doc, "Logo", flat, U, kind, anim._SEED.get() or g.getrandbits(20), False, 1.0, K)
        for _ in range(g.choice([3, 4, 5])):                                  # lights on it
            from .bling import _flare
            x0, y0, x1, y1 = [q / SC for q in bounds(U)]
            r = g.choice([q for q in U if len(q) > 3])
            x, y = min(r, key=lambda q: q[1] * g.uniform(0.85, 1.15))
            doc.add("Logo", Shape(_flare(x / SC, y / SC + 0.008 * m, m * g.uniform(0.018, 0.045)), fill="#FFFFFF"))
    nice = word.title()
    what = "Holographic Foil" if kind == "holo" else "Oil Slick Chrome"
    title = f"{nice} {what} Metal Lettering, Inflated Iridescent Chrome Band Typography With Thorns, Y2K Extreme Metal Aesthetic"
    ramp = iris.RAMP[kind]
    inf = _out("metal_holo", f"{nice} {what} Metal Lettering", title, [f"{nice} Holographic Metal Lettering", "Iridescent Chrome Typography", "Inflated Band Lettering"], f"The word {nice} in thorny band lettering, blown up in {what.lower()}.",
               ["holographic", "iridescent", "chrome", "metal", "death metal", "band lettering", "y2k", "foil", "inflated", "3d", "thorns", "gothic", "rainbow", "typography", "lettering"] + word.lower().split(), [ramp[3], ramp[7], ramp[9]], doc.background)
    return doc, inf


STYLES = {"metal_holo": "Holographic foil (inflated, rainbow chrome)"}
GENERATORS = {"metal_holo": metal_holo}
