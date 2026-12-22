"""A face under a huge head of hair built from bands of colour (attached to the Character styles category), drawn from scratch."""
import math

import pyclipper as pc

from . import retro3d  # noqa: F401  (loads first)
from .core import Doc, Shape, luminance, mix
from .overprint import _clip, _polys, _to_path, _union
from .profiles import AND, SKINS, SUB, _curve, _ell

STYLES = {"arc_hair": "Portraits with giant banded hair"}

BANDS = [("#F7C6B0", ["#7A2E8E", "#E8574A", "#F6D8A8", "#1F7A8C"]), ("#FFF1D6", ["#2D3A8C", "#E4572E", "#F3A712", "#17BEBB"]), ("#BEE3DB", ["#D1495B", "#EDAE49", "#00798C", "#30323D"]), ("#FFD166", ["#EF476F", "#118AB2", "#FFFFFF", "#073B4C"]),
         ("#2B2D5B", ["#FF8FA3", "#FFD6A5", "#CAFFBF", "#9BF6FF"]), ("#F4845F", ["#FFF3D6", "#2A6F6B", "#F7B267", "#5A2A4A"]), ("#CDB4F0", ["#3D1E6D", "#FF5D8F", "#FFC93C", "#2EC4B6"])]


def _doc(W, H, bg):
    d = Doc(W, H, bg)
    for n in ("Background", "Figure", "Details"):
        d.layer(n)
    return d


def _meta(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs, "tags": tags, "colors": colors, "bg": bg, "size_class": "large_digital",
            "adobe_category": 3, "ss_categories": ["People", "Beauty/Fashion"]}


def arc_hair(rng, W, H, pal=None):
    bg, cols = rng.choice(BANDS)
    cols = cols[:]
    rng.shuffle(cols)
    skin = rng.choice([s for s in SKINS if abs(luminance(s) - luminance(bg)) > 0.05] or SKINS)
    ink = "#17131C"
    doc = _doc(W, H, bg)
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    form = rng.choice(["dome", "halo", "cloud", "cloud", "tower", "heart"])
    k = min(H / 13.6, W / 11.4)
    oy = H - 13.0 * k
    T = lambda pts: [(W / 2 + x * k, oy + y * k) for x, y in pts]
    P = lambda *q: _polys([T(p) for p in q])
    sym = lambda pts: pts + [(-x, y) for x, y in pts[::-1]]

    def put(S, c, layer="Figure", inside=None):
        S = _clip(S, page, AND)
        if inside is not None:
            S = _clip(S, inside, AND)
        if S:
            doc.add(layer, Shape(evenodd=True, path=_to_path(S), fill=c))
        return S
    shadow = mix(skin, "#4A1030", 0.2)
    lips = max(cols + ["#D7263D"], key=lambda c: int(c[1:3], 16) - int(c[3:5], 16) * 0.8 - int(c[5:7], 16) * 0.4)
    # the hair: one outline shrunk again and again, a new colour each time; the innermost is the fringe
    n = rng.choice([4, 5, 6])
    hc = [cols[i % 4] for i in range(n)]
    if hc[0] == bg or abs(luminance(hc[0]) - luminance(bg)) < 0.02:
        hc = hc[1:] + hc[:1]
    y0 = 5.7
    for i, c in enumerate(hc):
        f = 1 - i / n * 0.66
        if form == "dome":
            e, y1 = 5.2 * f, y0 + 1.5                                # a round bob down to the jaw, each layer with its own soft ends
            S = P(_ell(0, y1 - 2.2 * f, e, 5.0 * f, math.pi, 2 * math.pi, n=90) + _ell(e - 0.8 * f, y1 - 0.4 * f, 0.8 * f, 0.8 * f, 0, math.pi / 2, n=16) + _ell(-e + 0.8 * f, y1 - 0.4 * f, 0.8 * f, 0.8 * f, math.pi / 2, math.pi, n=16))
        elif form == "halo":
            S = P(_ell(0, 4.3, 5.0 * f, 5.0 * f, n=120))
        elif form == "tower":
            S = P(_ell(0, y0 - 3.2 * f, 3.4 * f + 0.4, 2.6 * f, math.pi, 2 * math.pi, n=80) + [(3.4 * f + 0.4, y0 + 1.6 * f), (-3.4 * f - 0.4, y0 + 1.6 * f)])
        elif form == "heart":
            S = P([(5.3 * f * math.sin(t) ** 3, 4.6 - 0.4 * f * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 0.92) for t in (q / 120 * 2 * math.pi for q in range(120))])
        else:                                                          # curls: a ring of big round puffs
            S = _union(P(_ell(0, 4.3, 3.9 * f, 3.7 * f, n=90), *[_ell(3.9 * f * math.cos(a), 4.3 + 3.7 * f * math.sin(a), 1.25 * f, 1.25 * f, n=50) for a in (math.pi * 0.86 + q / 9 * math.pi * 1.28 for q in range(10))]))
        put(S, c)
    # puffed sleeves and a patterned top
    a, b = rng.sample([c for c in cols if abs(luminance(c) - luminance(skin)) > 0.03 and c != bg] or cols, 2) if len([c for c in cols if abs(luminance(c) - luminance(skin)) > 0.03 and c != bg]) > 1 else (cols[0], cols[1])
    puff = rng.random() < 0.6
    if puff:
        body = _union(P(sym(_curve((0, 10.3), (1.3, 10.1), ((2.0, 10.3), (2.6, 10.8), (2.9, 14)), (0, 14))), *[_ell(s * 3.6, 11.9, 1.9, 1.9, n=80) for s in (1, -1)], *[_ell(s * 3.4, 13.6, 1.5, 2.0, n=60) for s in (1, -1)]))
    else:
        body = P(sym(_curve((0, 10.3), (1.3, 10.1), ((2.8, 10.5), (4.7, 10.7), (5.1, 14)), (0, 14))))
    B = put(body, a)
    pat = rng.choice(["checks", "checks", "stripes", "dots", "bands", "waves"])
    if pat == "checks":
        q = 0.62
        cells = [[(i * q, 9.6 + j * q), ((i + 1) * q, 9.6 + j * q), ((i + 1) * q, 9.6 + (j + 1) * q), (i * q, 9.6 + (j + 1) * q)] for i in range(-10, 10) for j in range(8) if (i + j) % 2]
        put(P(*cells), b, inside=B)
    elif pat == "stripes":
        put(P(*[[(i * 0.7, 9), (i * 0.7 + 0.35, 9), (i * 0.7 + 0.35, 15), (i * 0.7, 15)] for i in range(-10, 10)]), b, inside=B)
    elif pat == "dots":
        put(P(*[_ell(i * 0.8 + (j % 2) * 0.4, 10 + j * 0.62, 0.19, 0.19, n=24) for i in range(-8, 9) for j in range(6)]), b, inside=B)
    elif pat == "bands":
        put(P(*[[(-8, 9.9 + i * 0.8), (8, 9.9 + i * 0.8), (8, 10.3 + i * 0.8), (-8, 10.3 + i * 0.8)] for i in range(5)]), b, inside=B)
    else:
        put(P(*[[(x / 4, 10 + i * 0.75 + 0.2 * math.sin(x * 0.9)) for x in range(-32, 33)] + [(x / 4, 10.36 + i * 0.75 + 0.2 * math.sin(x * 0.9)) for x in range(32, -33, -1)] for i in range(6)]), b, inside=B)
    neck = put(P([(-0.95, 7.5), (0.95, 7.5), (1.0, 10.0), (1.5, 10.35), (0, 11.2), (-1.5, 10.35), (-1.0, 10.0)]), skin)
    put(P(_ell(0, 7.2, 1.7, 2.0, 0.2, math.pi - 0.2, n=40)), shadow, inside=neck)
    for s in (1, -1):
        put(P(_ell(s * 2.2, 5.55, 0.36, 0.62, tilt=s * 0.12)), skin)
    face = put(P(sym(_curve((0, 2.4), ((1.6, 2.4), (2.15, 3.4), (2.12, 4.9)), ((2.1, 6.5), (1.5, 7.6), (0.8, 8.25)), ((0.45, 8.52), (0.2, 8.56), (0, 8.56))))), skin)
    hair = hc[-1]
    if abs(luminance(hair) - luminance(skin)) < 0.04:
        hair = ink
    fr = rng.choice(["straight", "arch", "part", "zig"])
    top = [(-2.45, 5.3), (-2.45, 2.0), (2.45, 2.0), (2.45, 5.3)]
    if fr == "straight":
        F = P(sym(_curve((0, 1.9), ((2.0, 1.9), (2.55, 3.2), (2.4, 5.2)), (1.85, 5.2), (1.75, 4.15), (0, 4.15))))
    elif fr == "arch":
        F = _clip(P(sym(_curve((0, 1.9), ((2.0, 1.9), (2.55, 3.2), (2.4, 5.4)), (0, 5.4)))), P(_ell(0, 5.6, 1.9, 2.0)), SUB)
    elif fr == "part":
        F = _union(P(_curve((-0.6, 1.9), ((1.8, 1.7), (2.6, 3.2), (2.4, 5.4)), ((1.9, 4.0), (0.6, 3.6), (-0.6, 2.6))), _curve((-0.4, 1.9), ((-1.9, 1.9), (-2.6, 3.2), (-2.4, 5.4)), ((-2.0, 4.2), (-1.4, 3.3), (-0.4, 2.8)))))
    else:
        z = [(2.4, 5.2), (1.9, 5.2)] + [(1.9 - 3.8 * q / 10, 4.45 if q % 2 == 0 else 3.6) for q in range(11)] + [(-1.9, 5.2), (-2.4, 5.2)]
        F = P(_curve((-2.4, 5.2), ((-2.55, 3.2), (-2.0, 1.9), (0, 1.9)), ((2.0, 1.9), (2.55, 3.2), (2.4, 5.2))) + z)
    put(F, hair)
    D = "Details"
    # eyes: ringed glasses, sleepy lids or wide open
    e = rng.choice(["rings", "rings", "lids", "wide"])
    ec = rng.choice([c for c in cols if abs(luminance(c) - luminance(skin)) > 0.08] or [ink])
    for s in (1, -1):
        x, y = s * 0.98, 5.3
        if e == "rings":
            put(_clip(P(_ell(x, y, 0.92, 0.92, n=70)), P(_ell(x, y, 0.55, 0.55, n=60)), SUB), ec, D)
            put(P([(s * 1.8, y - 0.14), (s * 2.3, y - 0.2), (s * 2.3, y + 0.05), (s * 1.8, y + 0.14)]), ec, D)
            if rng.random() < 0.5 or luminance(skin) < 0.2:
                put(P(_ell(x, y, 0.2, 0.2, n=30)), ink, D)
        elif e == "lids":                                              # closed, with lashes and a stripe of shadow
            put(P(_ell(x, y - 0.1, 0.62, 0.5, 0, math.pi, n=40)), ec, D)
            put(_clip(P(_ell(x, y - 0.12, 0.72, 0.6, 0.05, math.pi - 0.05, n=40)), P(_ell(x, y - 0.22, 0.7, 0.58, n=60)), SUB), ink, D)
            for q in (0.6, 1.0, 1.4, 1.8, 2.2, 2.55):
                cx, cy = x + 0.68 * math.cos(q), y - 0.12 + 0.56 * math.sin(q)
                dx, dy = math.cos(q), math.sin(q)
                put(P([(cx - dy * 0.045, cy + dx * 0.045), (cx + dx * 0.24, cy + dy * 0.24), (cx + dy * 0.045, cy - dx * 0.045)]), ink, D)
        else:
            put(P(_curve((x - 0.72, y), ((x - 0.3, y - 0.62), (x + 0.3, y - 0.62), (x + 0.72, y)), ((x + 0.3, y + 0.5), (x - 0.3, y + 0.5), (x - 0.72, y)))), "#FFFFFF", D)
            put(P(_ell(x, y - 0.04, 0.33, 0.33, n=40)), ec, D)
            put(P(_ell(x, y - 0.04, 0.17, 0.17, n=30)), ink, D)
            put(_clip(P(_curve((x - 0.8, y + 0.02), ((x - 0.3, y - 0.8), (x + 0.3, y - 0.8), (x + 0.8, y + 0.02)), ((x + 0.3, y - 0.55), (x - 0.3, y - 0.55), (x - 0.8, y + 0.02)))), page, AND), ink, D)
    if e == "rings":
        put(P([(-0.2, 5.12), (0.2, 5.12), (0.2, 5.36), (-0.2, 5.36)]), ec, D)
    for s in (1, -1):
        put(P(_ell(s * 1.4, 6.55, 0.4, 0.3, n=30)), mix(skin, lips, 0.3), D, inside=face)
    put(P(_curve((0.05, 5.9), ((0.35, 6.3), (0.3, 6.5), (-0.12, 6.48)), ((0.12, 6.38), (0.12, 6.2), (0.05, 5.9)))), mix(skin, "#4A1030", 0.38), D)
    up = sym(_curve((0, 7.02), ((0.12, 6.9), (0.28, 6.86), (0.4, 6.94)), ((0.55, 7.04), (0.66, 7.14), (0.76, 7.24))))
    put(P(up + [(-0.76, 7.24), (0.76, 7.24)]), mix(lips, "#000000", 0.16), D)
    put(P(_curve((-0.78, 7.22), ((-0.5, 7.76), (0.5, 7.76), (0.78, 7.22)))), lips, D)
    er = rng.choice(["ball", "ring", "drop", "bars"])
    c1, c2 = rng.sample(cols, 2)
    for s in (1, -1):
        x = s * 2.34
        if er == "ball":
            put(P(_ell(x, 6.75, 0.45, 0.45, n=40)), c1, D)
        elif er == "ring":
            put(_clip(P(_ell(x, 7.0, 0.7, 0.7, n=60)), P(_ell(x, 7.0, 0.42, 0.42, n=50)), SUB), c1, D)
        elif er == "drop":
            put(P(_ell(x, 6.4, 0.2, 0.2, n=30)), c2, D)
            put(P(_ell(x, 7.3, 0.55, 0.75, math.pi, 2 * math.pi, n=40)), c1, D)
        else:
            for q in range(3):
                put(P([(x - 0.3, 6.25 + q * 0.42), (x + 0.3, 6.25 + q * 0.42), (x + 0.3, 6.55 + q * 0.42), (x - 0.3, 6.55 + q * 0.42)]), (c1, c2, c1)[q], D)
    nm = {"dome": "Round Layered", "halo": "Round Halo", "cloud": "Curly Cloud", "tower": "Tall Beehive", "heart": "Heart Shaped"}[form]
    d = _meta("arc_hair", f"Woman With Giant {nm} Hair In Bold Color Bands Flat Fashion Poster", ["woman", "hairstyle", "portrait", "fashion", "color bands"],
              ["woman", "hairstyle", "portrait", "fashion", "rainbow", "pop art", "poster", "flat illustration", "hair salon", "beauty", "retro", "bold colors", "minimal", "vector illustration"], cols, bg)
    return doc, d


GENERATORS = {"arc_hair": arc_hair}
