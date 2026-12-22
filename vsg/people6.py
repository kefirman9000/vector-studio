"""More people (attached to the Character styles category), drawn from scratch:
  arc_hair   - a face under a huge head of hair built from bands of colour
  long_limbs - a giant bendy figure with a tiny head, in two or three flat colours"""
import math

import pyclipper as pc

from . import retro3d  # noqa: F401  (loads first)
from .core import Doc, Shape, luminance, mix
from .overprint import _clip, _polys, _to_path, _union
from .profiles import AND, SKINS, SUB, _curve, _ell

STYLES = {"arc_hair": "Portraits with giant banded hair", "long_limbs": "Long-limbed bendy figures"}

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


LIMB = [("#FF5B50", "#3B212D", "#FFE3CB"), ("#F6C945", "#1F3A5F", "#FFF6E3"), ("#BFE3E0", "#E4572E", "#2B2D42"), ("#2F2A6B", "#FF8FA3", "#FFE8C8"), ("#F3E9DC", "#1E6F5C", "#F29559"), ("#FFB3C1", "#5A189A", "#FFF0D0"), ("#0F4C5C", "#FFB703", "#FB8B7A"),
        ("#E9F0F7", "#1D3557", "#E63946")]
#        shoulder, hip, two arms, two legs (joints and ends), where the ground is, which way each foot points
POSE = {"striding": ((0.5, -1.9), (-0.2, 1.0), [(2.7, -1.2), (4.0, -3.2)], [(-1.9, -0.6), (-3.3, 1.2)], [(2.5, 1.9), (3.1, 4.5)], [(-1.7, 2.9), (-4.2, 4.0)], 4.9, (1, 1)),
        "dancing": ((-0.2, -1.6), (0.1, 1.2), [(-2.4, -2.3), (-1.7, -4.5)], [(2.3, -2.0), (4.2, -3.0)], [(-0.7, 3.0), (-0.4, 4.6)], [(2.9, 1.5), (2.5, 3.7)], 5.0, (-1, 1)),
        "jumping": ((0.0, -1.2), (0.1, 1.4), [(-2.0, -2.2), (-3.2, -4.4)], [(2.0, -2.4), (3.4, -4.2)], [(-2.3, 2.3), (-4.2, 3.7)], [(2.2, 2.0), (1.9, 4.2)], 5.4, (-1, 1)),
        "sitting": ((-1.0, -1.0), (-1.3, 3.3), [(0.9, -0.5), (2.3, 0.9)], [(-2.7, 0.5), (-3.5, 3.6)], [(0.9, 0.9), (1.7, 4.2)], [(1.4, 3.2), (4.0, 4.1)], 4.75, (1, 1)),
        "stretching": ((1.9, -0.9), (-1.0, -1.4), [(3.3, 1.0), (3.6, 3.7)], [(2.4, 1.4), (2.3, 3.7)], [(-1.9, 1.5), (-1.6, 4.3)], [(-3.3, 1.2), (-3.9, 4.2)], 4.7, (1, 1)),
        "floating": ((-1.4, 0.4), (1.2, 0.9), [(-2.6, -1.6), (-1.6, -3.8)], [(-3.3, 0.9), (-4.6, 2.5)], [(3.0, -0.6), (4.3, 1.4)], [(2.9, 2.2), (4.4, 3.8)], None, (1, 1))}


def _tube(pts, ws, n=26):
    """A soft tube through three or four points, its width changing on the way: polygons to unite."""
    C = [pts[0]] + list(pts) + [pts[-1]]
    path = []
    for i in range(1, len(C) - 2):
        p0, p1, p2, p3 = C[i - 1], C[i], C[i + 1], C[i + 2]
        for q in range(n):
            t = q / n
            path.append(tuple(0.5 * (2 * p1[z] + (p2[z] - p0[z]) * t + (2 * p0[z] - 5 * p1[z] + 4 * p2[z] - p3[z]) * t * t + (3 * p1[z] - p0[z] - 3 * p2[z] + p3[z]) * t ** 3) for z in (0, 1)))
    path.append(pts[-1])
    N = len(path) - 1
    wd = lambda i: ws[0] + (ws[1] - ws[0]) * (i / N * 2) if i / N < 0.5 else ws[1] + (ws[2] - ws[1]) * (i / N * 2 - 1)
    L, R = [], []
    for i, (x, y) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(N, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        w = wd(i) / 2
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))
    quads = [[L[i], L[i + 1], R[i + 1], R[i]] for i in range(N)]
    balls = [_ell(x, y, wd(i) / 2, wd(i) / 2, n=30) for i, (x, y) in enumerate(path) if i % 3 == 0 or i == N]
    return quads + balls, math.atan2(path[-1][1] - path[-4][1], path[-1][0] - path[-4][0])


def long_limbs(rng, W, H, pal=None):
    bg, dark, light = rng.choice(LIMB)
    if rng.random() < 0.35:
        dark, light = light, dark
    pants, shirt = dark, light
    name = rng.choice(list(POSE))
    S, Hp, a1, a2, l1, l2, ground, ft = POSE[name]
    j = lambda p, d=0.35: (p[0] + rng.uniform(-d, d), p[1] + rng.uniform(-d, d))
    fl = rng.choice((1, -1))
    fat = rng.uniform(0.9, 1.15)
    skin = rng.choice([mix(shirt, pants, 0.0), None]) or shirt
    doc = _doc(W, H, bg)
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    k = min(W / 12.6, H / 12.4)
    T = lambda pts: [(W / 2 + fl * x * k, H / 2 + (y - 0.1) * k) for x, y in pts]
    P = lambda q: _union(_polys([T(p) for p in q]))

    def put(S_, c, layer="Figure", inside=None):
        S_ = _clip(S_, page, AND)
        if inside is not None:
            S_ = _clip(S_, inside, AND)
        if S_:
            doc.add(layer, Shape(evenodd=True, path=_to_path(S_), fill=c))
        return S_
    soft = mix(bg, light if abs(luminance(light) - luminance(bg)) > abs(luminance(dark) - luminance(bg)) * 0.3 else dark, 0.16)
    back = rng.choice(["disc", "disc", "arch", "hills", "none"])
    if back == "disc":
        put(P([_ell(rng.uniform(-1.5, 1.5), rng.uniform(-1, 0.5), 4.4, 4.4, n=120)]), soft, "Background")
    elif back == "arch":
        put(P([[(-3.9, 5.4)] + _ell(0, -1.2, 3.9, 3.9, math.pi, 2 * math.pi, n=80) + [(3.9, 5.4)]]), soft, "Background")
    elif back == "hills":
        put(P([_ell(-4, 7.6, 7, 4.2, n=90), _ell(6, 7.9, 6.5, 5.2, n=90)]), soft, "Background")
    if ground is not None and (back != "none" or rng.random() < 0.5):
        q = _polys([T([(-60, ground), (60, ground), (60, 40), (-60, 40)])])
        put(q, mix(bg, dark, 0.22), "Background")
    l1, l2 = [j(l1[0]), l1[1]], [j(l2[0]), l2[1]]
    a1, a2 = [j(a1[0]), j(a1[1], 0.3)], [j(a2[0]), j(a2[1], 0.3)]
    if name in ("sitting", "stretching"):
        a1, a2 = [a1[0], POSE[name][2][1]], [a2[0], POSE[name][3][1]]
    lw, aw = (1.95 * fat, 1.6 * fat, 1.2 * fat), (1.5 * fat, 1.15 * fat, 0.92 * fat)
    far = mix(pants, bg, 0.2)
    farS = mix(shirt, bg, 0.2)

    def foot(e, d):
        """A long shoe with a heel, pointing the way the figure looks."""
        x, y = e
        put(P([_curve((x - 0.52 * d, y - 0.25), ((x - 0.62 * d, y + 0.3), (x - 0.6 * d, y + 0.4), (x - 0.55 * d, y + 0.62)), (x + 1.45 * d, y + 0.62), ((x + 1.6 * d, y + 0.2), (x + 0.9 * d, y + 0.12), (x + 0.5 * d, y - 0.25)))]), shoe)

    def hand(e, a, c):
        """Four long fingers and a thumb."""
        x, y = e
        ca, sa = math.cos(a), math.sin(a)
        q = [_ell(x + ca * 0.32, y + sa * 0.32, 0.46, 0.4, tilt=a, n=36)]
        for z, off in enumerate((-0.42, -0.14, 0.14, 0.42)):
            b = a + off * 0.55
            x0, y0 = x + ca * 0.45 - sa * off * 0.72, y + sa * 0.45 + ca * off * 0.72
            ln = (0.72, 0.9, 0.86, 0.66)[z]
            t, _ = _tube([(x0, y0), (x0 + math.cos(b) * ln / 2, y0 + math.sin(b) * ln / 2), (x0 + math.cos(b) * ln, y0 + math.sin(b) * ln)], (0.2, 0.19, 0.17), 5)
            q += t
        b = a - 1.15
        t, _ = _tube([(x + ca * 0.12, y + sa * 0.12), (x + math.cos(b) * 0.5, y + math.sin(b) * 0.5), (x + math.cos(b + 0.4) * 0.82, y + math.sin(b + 0.4) * 0.82)], (0.24, 0.21, 0.18), 5)
        put(P(q + t), c)
    third = rng.choice([mix(dark, "#000000", 0.25) if luminance(dark) > 0.05 else mix(dark, "#FFFFFF", 0.3), light])
    shoe = pants if rng.random() < 0.4 else mix(pants, "#000000", 0.35) if luminance(pants) > 0.12 else mix(light, bg, 0.3)
    hc = pants
    # far arm and leg first, then the near ones over the body
    ta, ang = _tube([S, a2[0], a2[1]], aw)
    hand(a2[1], ang, hc)
    put(P(ta), farS)
    tl, _ = _tube([Hp, l2[0], l2[1]], lw)
    foot(l2[1], ft[1])
    put(P(tl), far)
    tl, _ = _tube([Hp, l1[0], l1[1]], lw)
    foot(l1[1], ft[0])
    # tiny head on a short neck, hair but no face
    dx, dy = S[0] - Hp[0], S[1] - Hp[1]
    d = math.hypot(dx, dy)
    ux, uy = dx / d, dy / d
    if name == "stretching":
        ux, uy = ux * 0.75, uy - 0.55
    elif name == "floating":                                    # between the two arms
        ux, uy = -1.42, -0.42
    hx, hy = S[0] + ux * 1.42 * fat, S[1] + uy * 1.42 * fat
    nk, _ = _tube([S, ((S[0] + hx) / 2, (S[1] + hy) / 2), (hx, hy)], (0.5, 0.36, 0.34), 5)
    sk = light if light != shirt else mix(light, dark, 0.32)
    if abs(luminance(sk) - luminance(bg)) < 0.03:
        sk = mix(sk, dark, 0.3)
    put(P(nk), sk)
    put(P([_ell(hx, hy, 0.42, 0.52, n=50)]), sk)
    hs = rng.choice(["bun", "bob", "cap", "curl", "tail"])
    hcol = dark if abs(luminance(dark) - luminance(bg)) > 0.03 else mix(dark, "#000000", 0.5)
    cap = [_ell(hx - 0.06, hy - 0.12, 0.52, 0.52, math.pi * 0.9, math.pi * 2.05, n=40)]
    if hs == "bun":
        cap.append(_ell(hx - 0.34, hy - 0.72, 0.25, 0.25, n=30))
    elif hs == "bob":
        cap.append(_curve((hx - 0.6, hy - 0.25), (hx + 0.05, hy - 0.4), ((hx - 0.1, hy + 0.2), (hx - 0.2, hy + 0.5), (hx - 0.12, hy + 0.62)), (hx - 0.66, hy + 0.62)))
    elif hs == "curl":
        cap += [_ell(hx - 0.06 + 0.5 * math.cos(t), hy - 0.15 + 0.5 * math.sin(t), 0.21, 0.21, n=24) for t in (math.pi * 0.85 + q * 0.5 for q in range(8))]
    elif hs == "tail":
        t, _ = _tube([(hx - 0.45, hy - 0.3), (hx - 1.0, hy - 0.2), (hx - 1.2, hy + 0.5)], (0.26, 0.34, 0.1), 8)
        cap += t
    elif hs == "cap":
        cap.append([(hx, hy - 0.32), (hx + 0.85, hy - 0.26), (hx + 0.85, hy - 0.14), (hx, hy - 0.14)])
    put(P(cap), hcol)
    mid = ((S[0] + Hp[0]) / 2 + (Hp[1] - S[1]) * 0.05, (S[1] + Hp[1]) / 2)
    tb, _ = _tube([S, mid, Hp], (1.75 * fat, 1.7 * fat, 1.95 * fat))
    put(P(tl), pants)
    B = put(P(tb), shirt)
    # the waistband hides under the trousers' own round top
    put(P([_ell(Hp[0], Hp[1], 0.99 * fat, 0.99 * fat, n=60)]), pants)
    pat = rng.choice(["plain", "plain", "stripes", "dots"])
    ta, ang = _tube([S, a1[0], a1[1]], aw)
    hand(a1[1], ang, hc)
    A = put(P(ta), shirt)
    if pat != "plain":
        near = _union(_clip(B, P([_ell(Hp[0], Hp[1], 0.99 * fat, 0.99 * fat, n=60)]), SUB) + A)
        pcol = mix(shirt, pants, 0.75)
        if pat == "stripes":
            put(P([[(-9, y * 0.62), (9, y * 0.62), (9, y * 0.62 + 0.24), (-9, y * 0.62 + 0.24)] for y in range(-12, 12)]), pcol, inside=near)
        else:
            put(P([_ell(x * 0.7 + (y % 2) * 0.35, y * 0.5, 0.1, 0.1, n=18) for x in range(-9, 10) for y in range(-12, 12)]), pcol, inside=near)
    # something to hold
    hold = rng.choice(["flower", "balloon", "ball", "none", "none"]) if name in ("striding", "dancing", "jumping", "floating") else rng.choice(["plant", "none"])
    x, y = a1[1][0] + math.cos(ang) * 0.75, a1[1][1] + math.sin(ang) * 0.75
    pop = mix(bg, "#FFFFFF", 0.55) if luminance(bg) < 0.45 else mix(dark, bg, 0.12) if luminance(dark) < 0.4 else mix(light, "#000000", 0.2)
    if y < -3.7:
        hold = "none"
    if hold == "flower":
        st, _ = _tube([(x, y + 0.35), (x + 0.1, y - 0.5), (x + 0.25, y - 1.1)], (0.09, 0.09, 0.09), 8)
        put(P(st), hcol, "Details")
        put(P([_ell(x + 0.25 + 0.3 * math.cos(q * 1.0472), y - 1.2 + 0.3 * math.sin(q * 1.0472), 0.2, 0.2, n=24) for q in range(6)]), pop, "Details")
        put(P([_ell(x + 0.25, y - 1.2, 0.17, 0.17, n=24)]), hcol, "Details")
    elif hold == "ball":
        b = P([_ell(x + math.cos(ang) * 0.9, y + math.sin(ang) * 0.9, 0.85, 0.85, n=60)])
        put(b, pop, "Details")
        put(P([_ell(x + math.cos(ang) * 0.9 + 0.55, y + math.sin(ang) * 0.9, 0.85, 0.85, n=60)]), mix(pop, dark, 0.18), "Details", inside=b)
    elif hold == "balloon" and a1[1][1] > -4:
        st, _ = _tube([(x, y), (x + 0.12, y - 0.5), (x, y - 0.9)], (0.04, 0.04, 0.04), 6)
        put(P(st), hcol, "Details")
        put(P([_ell(x, y - 1.55, 0.6, 0.72, n=50)]), pop, "Details")
    elif hold == "plant":
        px = -4.9 if a2[1][0] > -2 else 5.0
        g = ground if ground is not None else 4.7
        put(P([[(px - 0.55, g - 0.95), (px + 0.55, g - 0.95), (px + 0.4, g), (px - 0.4, g)]]), shirt if shirt != bg else dark, "Details")
        for q in range(5):
            t = -math.pi / 2 + (q - 2) * 0.42
            lf, _ = _tube([(px, g - 0.95), (px + math.cos(t) * 0.8, g - 0.95 + math.sin(t) * 0.9), (px + math.cos(t) * 1.4, g - 0.95 + math.sin(t) * 1.7)], (0.08, 0.42, 0.04), 8)
            put(P(lf), mix(dark, bg, 0.1 * (q % 2)), "Details")
    d = _meta("long_limbs", f"Giant Long Limbed Figure {name.title()} With A Tiny Head Minimal Flat Character Poster", ["person", "abstract figure", "long limbs", name, "minimal"],
              ["person", "abstract figure", "long limbs", name, "minimal", "flat character", "movement", "poster", "modern illustration", "body", "freedom", "bold", "editorial illustration", "vector illustration"], [dark, light], bg)
    return doc, d


GENERATORS = {"arc_hair": arc_hair, "long_limbs": long_limbs}
