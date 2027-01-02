"""What bling letters can lie on, rich and dark: silk, liquid metal, tufted leather, velvet curtains, marble with veins of gold, tread plate, snake skin, a bed of money and the
blurred lights of a city. All of it is a relief that the lamps of the studio fall on (solids.py), and the word throws a soft shadow on it in place of a white glow round it."""
import contextvars
import math
import random

import numpy as np

from . import japanart, neonpop
from .core import Path, Shape, mix
from .overprint import SC

TAU, F = math.tau, np.float32
LOVE = contextvars.ContextVar("vector_studio_walls_love", default=False)      # only the colours of Valentine's Day (lovewords.py)
SINCE = 41                                                                    # params.word_set from which on they come by chance, and plain pages seldom
KINDS = {"silk": "Silk", "liquid": "Liquid metal", "leather": "Tufted leather with studs", "curtain": "Velvet curtain", "marble": "Marble with gold veins", "tread": "Steel tread plate", "snake": "Snake skin",
         "money": "A bed of money", "lights": "Blurred city lights", "riches": "A heap of riches", "petals": "Rose petals", "rosewall": "Wall of roses", "hologram": "Holographic foil", "neonfoil": "Neon foil", **japanart.WALLS, **neonpop.WALLS}
ON = {**japanart.ON, **neonpop.ON, "silk": "on Flowing Silk", "liquid": "on Liquid Metal", "leather": "on Tufted Leather With Gold Studs", "curtain": "Before a Velvet Curtain", "marble": "on Marble With Gold Veins", "tread": "on Steel Tread Plate",
      "snake": "on Snake Skin", "money": "on a Bed of Money", "lights": "Before Blurred City Lights", "riches": "Over a Heap of Money, Bottles and Jewels", "petals": "on Rose Petals", "rosewall": "Before a Wall of Roses", "hologram": "on Holographic Foil", "neonfoil": "on Neon Rainbow Foil"}
CLOTH = {"red": ["#0E0103", "#3A0410", "#7C0A20", "#C01834", "#EC4A5E", "#FFC0C4"], "purple": ["#07020F", "#230A44", "#4D1A8E", "#7E38CC", "#B47AF0", "#EBD6FF"], "blue": ["#020512", "#08184A", "#123A96", "#2468D8", "#6AA6F8", "#DCEBFF"],
         "green": ["#010A06", "#04301E", "#0A5E3C", "#149060", "#54CC98", "#D2F8E6"], "black": ["#020203", "#0B0C10", "#1A1C24", "#343844", "#747A8C", "#E4E8F2"], "pink": ["#14020C", "#4A0A30", "#96205E", "#D84A90", "#FF92C0", "#FFE2F0"],
         "gold": ["#120A02", "#4A2C08", "#8E5E14", "#CC9630", "#F2CC70", "#FFF6D8"], "teal": ["#010A0E", "#04303C", "#0A5E70", "#1696A4", "#60D0D4", "#DAFAF8"]}
# which colours go under letters of which metal, the best first
UNDER = {"gold": ["black", "red", "purple", "blue", "green", "teal"], "silver": ["purple", "blue", "red", "black", "pink", "teal"], "rose": ["black", "green", "teal", "blue", "purple"], "black": ["gold", "red", "purple", "pink"], "blue": ["black", "gold", "red", "pink"]}


def more(L, metal, back):
    """Another page instead of the one that came by chance: plain ones stay seldom."""
    g = random.Random(f"wall{metal}{L.font}{L.stone}{L.own}")
    stay = {"black": 0.13, "white": 0.11, "gold": 0.30, "night": 0.20, "gems": 0.8, "fire": 0.85, "smoke": 0.85}.get(back, 0.55)
    from . import params
    if back == "white" and params.get().word_set >= 48:                       # (hardly ever plain white)
        stay = 0.015
    if g.random() < stay:
        return back
    return g.choice(["silk"] * 5 + ["smoke"] * 3 + ["fire"] * 3 + ["liquid"] * 3 + ["leather"] * 3 + ["marble"] * 3 + ["curtain"] * 2 + ["tread"] * 2 + ["snake"] * 2 + ["money"] * 2 + ["riches"] * 3 + ["lights"])


def _relief(H, k, x, y):
    """Which way the relief leans at every place, and what a mirror there shows."""
    gy, gx = np.gradient(H)
    nx, ny = -gx * k, -gy * k
    q = 1 / np.sqrt(nx * nx + ny * ny + 1)
    nx, ny, nz = nx * q, ny * q, q
    from .solids import _studio
    rx, ry, rz = 2 * nz * nx + 0.35 * x, 2 * nz * ny + 0.35 * y, 2 * nz * nz - 1
    q = np.sqrt(rx * rx + ry * ry + rz * rz)
    return nx, ny, nz, _studio(rx / q, ry / q, rz / q)


class Shade:
    """The page is made when the word stands: its shadow falls on it."""

    def __init__(o, doc, paint, first, ground=None):
        """ground: the colour behind it all, as paint sets it. It is painted once, when the shadow is known (cast). A video has no such shadow."""
        from .bling import SOLID
        o.paint, o.first = paint, first                                       # first: how many shapes of the wall lay there before
        o.many = None
        if ground:
            doc.background = ground
        if SOLID.get():
            o.put(doc, None)
        else:
            o.many = 0

    def ready(o, doc):
        """Paint it at once: something is to be put behind it, or nothing ever throws a shadow on it."""
        if not o.many:
            o.put(doc, None)

    def put(o, doc, dark):
        wall = doc.layer("Wall")
        tail = [] if o.many is None else wall[o.first + o.many:]              # (what came later stays on top)
        del wall[o.first:]
        o.paint(doc, dark)
        o.many = len(wall) - o.first
        wall.extend(tail)

    def cast(o, doc, L=None):
        W, H = doc.width, doc.height
        if not doc.lit:
            return o.ready(doc)
        from PIL import Image, ImageChops, ImageDraw, ImageFilter
        m = min(W, H)
        k = 300 / max(W, H)
        w, h = round(W * k), round(H * k)
        im = Image.new("L", (w, h))
        tall = max(h_ for _S, h_ in doc.lit)
        d = min(0.10 * tall, 0.05 * m)
        for S, _h in doc.lit:
            one = Image.new("1", (w, h))
            for r in S:
                p = Image.new("1", (w, h))
                ImageDraw.Draw(p).polygon([((x / SC + 0.5 * d) * k, (y / SC + d) * k) for x, y in r], fill=1)
                one = ImageChops.logical_xor(one, p)
            im = ImageChops.lighter(im, one.convert("L"))
        a, b = (np.asarray(im.filter(ImageFilter.GaussianBlur(q * m * k)), F) / 255 for q in (0.016, 0.060))
        D = np.clip(0.55 * a + 0.75 * b, 0, 0.88)

        def dark(x, y):
            x, y = np.asarray(x, float) * k - 0.5, np.asarray(y, float) * k - 0.5
            i, j = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
            i0, j0 = i.astype(int), j.astype(int)
            i, j = i - i0, j - j0
            return (D[j0, i0] * (1 - i) + D[j0, i0 + 1] * i) * (1 - j) + (D[j0 + 1, i0] * (1 - i) + D[j0 + 1, i0 + 1] * i) * j
        o.put(doc, dark)


def _grid(W, H, many):
    s = max(W, H) / many
    nx, ny = int(W / s) + 5, int(H / s) + 5
    Y, X = np.mgrid[0:ny, 0:nx].astype(F)
    back = (W / 2 - (nx - 1) / 2 * s, H / 2 - (ny - 1) / 2 * s, s)
    return X, Y, back


def of_field(doc, field, back, cols, most=130):
    """Lays a page that moves (bling.Field) on the wall, darker where the shadow is."""
    from . import bling
    from .trippy import _over, _path
    ny, nx = field.at().shape
    Y, X = np.mgrid[0:ny, 0:nx]
    px, py = back[0] + X * back[2], back[1] + Y * back[2]
    first = len(doc.layer("Wall"))
    field.cols = cols = bling._soft(cols, 3.0, most)
    doc.field, field.n = field, 0

    def paint(doc, dark):
        V = np.clip(field.at(), 0, 0.999)
        if dark is not None:
            V = V * (1 - dark(px, py))
        V = V * len(cols)
        doc.background = cols[0]
        wall = doc.layer("Wall")
        n = len(wall)
        for k in range(1, len(cols)):
            p = _path(_over(V, k), back)
            if p is not None:
                doc.add("Wall", Shape(p, evenodd=True, fill=cols[k]))
        field.n = len(wall) - n
    return Shade(doc, paint, first, cols[0])


def lay(doc, rng, kind, W, H, L):
    if kind in neonpop.WALLS:
        return neonpop.lay(doc, rng, kind, W, H, L)
    if kind in japanart.WALLS:
        return japanart.lay(doc, rng, kind, W, H, L)
    from . import bling, params
    from .bling import METAL, Field, Tones, _noise, _steps
    g = np.random.default_rng(rng.getrandbits(32))
    G = random.Random(rng.getrandbits(32))
    metal = L.metal if L.metal in UNDER else "gold"
    hue = G.choice(UNDER[metal][:2] * 2 + UNDER[metal]) if not LOVE.get() else G.choice(["red", "red", "pink", "black"])
    C = L.mist or CLOTH[hue]
    if kind == "money":
        return _money(doc, G, W, H)
    if kind in ("petals", "rosewall"):
        return (_petals if kind == "petals" else _rosewall)(doc, G, W, H, L)
    if kind == "riches":
        return _riches(doc, G, W, H, L)
    if kind == "lights":
        return _lights(doc, G, W, H, C)
    foil = kind if kind in ("hologram", "neonfoil") else None
    kind = "liquid" if foil else kind
    X, Y, back = _grid(W, H, {"silk": 200, "liquid": 200, "curtain": 240, "leather": 300, "marble": 400, "tread": 360, "snake": 340}[kind])
    ny, nx = X.shape
    asp = W / H
    u, v = (X / (nx - 1) * 2 - 1), (Y / (ny - 1) * 2 - 1)                     # -1 to 1 over the page
    m = min(nx, ny)
    x, y = (X - nx / 2) / m, (Y - ny / 2) / m                                 # 1 is the short side
    edge = 1 - 0.50 * np.clip(np.hypot(u, v) - 0.35, 0, 1) ** 1.4
    low = lambda k: _noise(g, ny, nx, m / k)
    a, b = low(2.2) - 0.5, low(2.2) - 0.5
    lean = G.uniform(-0.9, 0.9)

    if kind == "silk":                                                        # folds that run across it, softly pushed about
        c, s = math.cos(lean), math.sin(lean)
        p, q = x * c + y * s, y * c - x * s
        w = [(G.uniform(0, TAU), G.uniform(0, TAU)) for _ in range(5)]

        def flame(t):
            T = TAU * t
            e = p + 0.24 * np.sin(2.6 * q + w[0][0] + 0.5 * np.sin(T)) + 0.50 * a + 0.05 * np.sin(6.1 * q + w[0][1] - T)
            f = q + 0.30 * b + 0.10 * np.sin(3.0 * p + w[1][0] + T)
            Z = 0.60 * np.sin(6.5 * e + 1.6 * f + w[2][0] + 0.45 * np.sin(T + 1)) + 0.34 * np.sin(12.5 * e - 2.8 * f + w[3][0] + 0.5 * np.sin(T + 2.5)) * (0.55 + 0.45 * np.sin(2.1 * f + w[3][1]))
            Z = Z + 0.11 * np.sin(25 * e + 5 * f + w[4][0]) * (0.5 + 0.5 * np.sin(3.3 * f + 2 * e + w[4][1]))
            n1, n2, n3, _r = _relief(Z * m / 11, 1.25, x, y)
            lit = np.clip(-0.50 * n1 - 0.52 * n2 + 0.62 * n3, 0, 1)
            sheen = np.clip(0.30 * n1 - 0.55 * n2 + 0.74 * n3, 0, 1) ** 9
            return np.clip(0.03 + 0.58 * lit ** 1.7 + 0.46 * sheen + 0.10 * Z, 0.01, 1) * edge
        field, cols = Field(None, None, flame=flame), _steps([C[0], C[1], C[2], C[3], C[4], mix(C[4], C[5], 0.6), C[5]], 40)
    elif kind == "liquid":
        pick = L.mist or (["#2A0A7A", "#A81AE8", "#FF2EA0", "#FF9A2A", "#F6F03C", "#2AE8D8", "#E4F4FF"] if foil == "neonfoil" else ["#5A2A9C", "#D070D0", "#FF9CC4", "#FFD2A8", "#C6F4D2", "#A4DAFF", "#F4ECFF"] if foil else None) or (METAL[G.choice(["black", "silver", "black", "blue"])] if metal in ("gold", "rose") else METAL[G.choice(["gold", "gold", "rose"])])
        w = [G.uniform(0, TAU) for _ in range(8)]

        def flame(t):
            T = TAU * t
            e, f = x + 0.55 * a + 0.05 * np.sin(5 * y + w[0] + T), y + 0.55 * b + 0.05 * np.sin(5 * x + w[1] - T)
            Z = 0.5 * np.sin(5.2 * e + 2.2 * f + w[2] + 0.5 * np.sin(T)) + 0.42 * np.sin(-3.1 * e + 6.0 * f + w[3] + 0.5 * np.cos(T)) + 0.24 * np.sin(8.8 * e + 6.2 * f + w[4] + np.sin(T + 2)) + 0.13 * np.sin(-13 * e + 10 * f + w[5] + np.sin(T + 1))
            _a, _b, n3, r = _relief(Z * m / 9, 0.85, x, y)
            if foil:
                from .ugkit import gauss
                r = gauss(r.astype(F), 0.9)
            return np.clip(0.02 + 0.86 * r + 0.05 * (1 - n3), 0, 1) * edge
        k = pick if len(pick) > 6 else [*pick, "#FFFFFF"]
        field, cols = Field(None, None, flame=flame), _steps([mix(k[0], "#000000", 0.45), *k[:7]], 44)
    elif kind == "curtain":
        w = [G.uniform(0, TAU) for _ in range(5)]
        C = L.mist or CLOTH["red" if G.random() < 0.55 and metal != "black" else hue]

        def flame(t):
            T = TAU * t
            e = x + 0.018 * np.sin(2.4 * y + w[0] + T) * (0.4 + y) + 0.06 * a + 0.010 * np.sin(7 * y + 5 * x + w[1])
            f = 46 * e + 1.7 * np.sin(5.3 * e + w[2]) + 0.9 * np.sin(11.7 * e + w[3])
            Z = np.abs(np.sin(f / 2)) ** 0.75
            n1 = -np.cos(f / 2) * np.sign(np.sin(f / 2))
            lit = np.clip(0.55 + 0.55 * n1, 0, 1)
            return (0.04 + 0.98 * Z ** 1.5 * (0.22 + 0.78 * lit)) * (1.06 - 0.36 * np.clip(y + 0.45, 0, 1)) * (0.92 + 0.16 * low_) * edge
        low_ = low(5)
        field, cols = Field(None, None, flame=flame), _steps([C[0], C[1], C[2], C[3], C[4]], 44)
    elif kind == "leather":
        C = L.mist or CLOTH[hue if hue != "gold" else "black"]
        s = G.uniform(0.150, 0.190)
        p, q = x / s + 0.5 * y / s / 0.62, x / s - 0.5 * y / s / 0.62
        d1, d2 = np.abs(p - np.round(p)), np.abs(q - np.round(q))             # 0 on the seams
        Z = (np.sin(math.pi * np.clip(d1, 0.0, 0.5)) * np.sin(math.pi * np.clip(d2, 0.0, 0.5))) ** 0.55
        fold = np.minimum(d1, d2)
        Z = Z - 0.05 * np.exp(-(fold / 0.035) ** 2)
        Z = Z + 0.020 * (_noise(g, ny, nx, 2.2) - 0.5) + 0.05 * (low(9) - 0.5)
        n1, n2, n3, r = _relief(Z * m * s * 0.55, 0.95, x, y)
        lit = np.clip(-0.50 * n1 - 0.62 * n2 + 0.60 * n3, 0, 1)
        deep = 0.35 + 0.65 * np.clip(Z * 1.15, 0, 1)

        def flame(t):
            lamp = 1 + 0.30 * np.sin(1.6 * (x + 0.6 * y) - TAU * t)           # light that passes over it
            return (0.05 + 0.44 * lit ** 1.4 + 0.42 * np.clip(r - 0.50, 0, 1) * lamp) * deep * edge
        field, cols = Field(None, None, flame=flame), _steps([C[0], C[1], C[2], C[3], C[4], C[5]], 40)
    elif kind == "marble":
        base = L.mist[:4] if L.mist else G.choice([["#050506", "#121317", "#24262D", "#3C3F49"]] * 2 + [["#02100B", "#06281C", "#0E4632", "#1C6A4E"], ["#140206", "#38070F", "#601420", "#8A2A34"], ["#030816", "#0A1A3E", "#163468", "#2C5596"]])
        A, B = low(3.0) - 0.5, low(3.0) - 0.5
        A, B = A + 0.45 * (low(7) - 0.5) + 0.16 * (low(18) - 0.5), B + 0.45 * (low(7) - 0.5) + 0.16 * (low(18) - 0.5)
        e, f = x * math.cos(lean) + y * math.sin(lean) + 0.62 * A, y * math.cos(lean) - x * math.sin(lean) + 0.62 * B
        line = lambda k, ph, e_: 1 - np.abs(np.sin(k * e_ + ph))
        wide = low(4)
        v1, v2, v3 = line(3.6, G.uniform(0, 3), e + 0.25 * f), line(6.3, G.uniform(0, 3), f + 0.4 * e), line(11, G.uniform(0, 3), e - 0.7 * f + 0.2 * A)
        t1, t2, t3 = 0.030 + 0.085 * wide ** 2, 0.045 + 0.050 * wide ** 3, 0.060 + 0.030 * wide
        vein = np.maximum.reduce([np.clip((v1 - 1 + t1) / t1, 0, 1), 0.9 * np.clip((v2 - 1 + t2) / t2, 0, 1), 0.6 * np.clip((v3 - 1 + t3) / (t3 + 1e-3), 0, 1)])
        cloud = 0.10 + 0.52 * low(5) * (0.35 + 0.65 * np.clip(v1, 0, 1) ** 2) + 0.16 * (low(14) - 0.4) + 0.10 * v2 ** 6
        glint = 0.5 + 0.5 * np.sin(9 * x + 6 * y + 3 * A)

        def flame(t):
            lamp = 0.5 + 0.5 * np.sin(2.6 * (x + 0.5 * y) - TAU * t)
            V = np.clip(cloud, 0, 1) * 0.50
            q = np.clip(vein * 1.5, 0, 1)
            return V * edge * (1 - q) + q * (0.56 + 0.42 * np.clip(vein * (0.45 + 0.35 * glint + 0.35 * lamp), 0, 1))
        field, cols = Field(None, None, flame=flame), _steps([*base, mix(base[3], "#3E1F04", 0.5), "#7A4508", "#C48A1E", "#F2C24A", "#FFEFB0"], 44)
    elif kind == "tread":
        s = 0.092
        p, q = (x + y) / s / 1.414, (x - y) / s / 1.414
        i, j = np.round(p), np.round(q)
        way = (i + j) % 2 == 0
        du, dv = (p - i), (q - j)
        long, thin = np.where(way, du, dv), np.where(way, dv, du)
        Z = np.clip(1 - (long / 0.54) ** 2, 0, 1) * 0.155 - np.abs(thin)
        Z = np.clip(Z / 0.085, 0, 1)
        Z = Z * Z * (3 - 2 * Z)
        worn = _noise(g, ny, nx, 3) - 0.5
        n1, n2, n3, r = _relief((Z * 0.045 + 0.0012 * worn) * m, 0.9, x, y)
        pick = L.mist or METAL["gold" if metal in ("silver", "black", "blue") and G.random() < 0.5 else G.choice(["black", "silver"])]
        lit = np.clip(-0.52 * n1 - 0.62 * n2 + 0.58 * n3, 0, 1)
        scratch = 0.045 * (np.asarray(_noise(g, ny, nx * 9, 2.4))[:, :nx] - 0.5)

        def flame(t):
            lamp = 0.42 + 0.20 * np.sin(2.2 * (x - 0.7 * y) - TAU * t + 1) + 0.10 * np.sin(5.1 * x + 3 * y + 0.4)
            return np.clip(0.16 + 0.55 * lamp + 1.5 * (lit - 0.58) * (0.7 + lamp) + 0.22 * Z * lamp + 1.5 * scratch, 0.03, 1) * edge
        k = pick if len(pick) > 6 else [*pick, "#FFFFFF"]
        field, cols = Field(None, None, flame=flame), _steps([mix(k[0], "#000000", 0.4), *k[:6]], 44)
    else:                                                                     # snake skin: scales that lie over one another, in bands of colour
        s = 0.052
        X_, Y_ = x + 0.07 * a, y + 0.07 * b
        row = np.round(Y_ / s / 0.5)
        best, own, hi = np.full(x.shape, -9999.0, F), np.zeros(x.shape, F), np.zeros(x.shape, F)
        for dr in (-2, -1, 0, 1, 2):                                          # the one above covers the one below
            r_ = row + dr
            cx = (np.round(X_ / s - 0.5 * (r_ % 2)) + 0.5 * (r_ % 2)) * s
            dx, dy = (X_ - cx) / (0.53 * s), (Y_ - r_ * 0.5 * s) / (0.80 * s)
            inside = 1 - (np.abs(dx) ** 1.6 + np.abs(dy) ** 1.6)
            on = (inside > 0) & (r_ > best)
            best = np.where(on, r_, best)
            hi = np.where(on, inside - 0.35 * dy, hi)
            P_ = 0.5 + 0.5 * np.sin(8.5 * cx + 2.2 * np.sin(7.5 * r_ * 0.5 * s + lean)) * np.sin(8.5 * r_ * 0.5 * s + 1.0)
            own = np.where(on, P_ + 0.16 * (np.modf(np.abs(np.sin(cx * 3911.7 + r_ * 77.1)) * 4375.5)[0] - 0.5), own)
        C = L.mist or CLOTH[G.choice([q for q in ("green", "gold", "black", "red", "teal") if q != metal])]
        tone = np.where(own > 0.62, 0.66, np.where(own > 0.40, 0.14, 0.40))
        body = np.clip(hi, 0, 1)

        def flame(t):
            lamp = 0.85 + 0.30 * np.sin(2.4 * (x + 0.5 * y) - TAU * t)
            return np.clip(tone * (0.25 + 0.95 * body ** 0.6) * lamp + 0.38 * np.clip(body - 0.62, 0, 1) * lamp, 0.01, 1) * edge
        field, cols = Field(None, None, flame=flame), _steps([C[0], C[1], C[2], C[3], C[4], C[5]], 40)
    glow = of_field(doc, field, back, cols, 110 if kind in ("silk", "liquid") else 70)
    if kind == "leather":                                                     # a stud of metal, or a stone, where the seams meet
        k, T = min(W, H), Tones()
        st = L.st if L.stone != "rainbow" else bling.STONE["diamond"]
        M = L.mt
        r = 0.120 * s * k
        for i in range(-30, 31):
            for j in range(-30, 31):
                px, py = W / 2 + (i + j) / 2 * s * k, H / 2 + (i - j) * 0.62 * s * k
                if not (-r < px < W + r and -r < py < H + r):
                    continue
                e = max(0.35, 1 - 0.5 * max(0.0, math.hypot(px / W * 2 - 1, py / H * 2 - 1) - 0.35) ** 1.4)
                disc = lambda q, dx=0.0, dy=0.0: [(px + dx * r + q * r * math.cos(TAU * n / 20), py + dy * r + q * r * math.sin(TAU * n / 20)) for n in range(20)]
                T.put("#050305", disc(1.22, 0.10, 0.16))
                for q, d, c in ((1.0, 0.0, M[1]), (0.90, -0.04, M[2]), (0.72, -0.12, M[3]), (0.50, -0.20, M[4]), (0.24, -0.30, M[6])):
                    T.put(mix("#050305", c, e), disc(q, d, d))
        T.lay(doc, "Wall")
    return glow


def _money(doc, G, W, H):
    """Notes strewn over one another, darker towards the edges of the page and under the word."""
    from . import things
    m = min(W, H)
    w = 0.185 * m
    step = 0.80 * w
    spots = [(x, y) for j in range(-1, int(H / step) + 3) for i in range(-1, int(W / step / 1.35) + 3) for x, y in [((i + 0.5 * (j % 2) + G.uniform(-0.3, 0.3)) * step * 1.35, (j + G.uniform(-0.3, 0.3)) * step)]]
    G.shuffle(spots)
    who = things.HEADS[G.randrange(4)]
    notes = [(x, y, G.uniform(0, TAU), G.uniform(-1, 1), G.uniform(0, TAU), G.random() < 0.28) for x, y in spots]
    face = things.loose(True, who)
    doc.field = None
    first = len(doc.layer("Wall"))

    def paint(doc, dark):
        from .core import Path
        doc.background = "#050806"
        for x, y, a, bend, ph, back in notes:
            c, s = math.cos(a), math.sin(a)
            lit = (1 - 0.62 * min(1.0, max(0.0, math.hypot(x / W * 2 - 1, y / H * 2 - 1) - 0.25)) ** 1.2) * (1 - 0.92 * (float(dark(x, y)) if dark is not None else 0))
            lit = min(1.0, 1.10 * lit * (0.84 + 0.16 * math.cos(ph)))

            def at(u, v, d=0.0):                                              # a little bent
                p, q = u * w, v * w / 2.35 + bend * 0.055 * w * math.sin(2.6 * u + ph)
                return x + p * c - q * s + d, y + p * s + q * c + 1.3 * d

            def put(R, col):
                P = Path()
                for r in R:
                    P.M(*r[0])
                    for z in r[1:]:
                        P.L(*z)
                    P.Z()
                doc.add("Wall", Shape(P, fill=col, evenodd=len(R) > 1))
            line = [(-1 + 0.2 * i, -1) for i in range(11)] + [(1 - 0.2 * i, 1) for i in range(11)]
            put([[at(1.01 * u, 1.02 * v, 0.030 * w) for u, v in line]], mix("#030504", "#16201A", 0.5 * lit))
            put([[at(u, v) for u, v in line]], mix("#04100A", "#CFE3C4", 0.10 + 0.90 * lit))
            for R, col in face:
                if back and col not in (things.PRINT[0], things.PRINT[1], things.PRINT[2]):
                    col = mix(col, "#3E8A52", 0.50)
                else:
                    col = mix(col, "#2E7A48", 0.30)
                put([[at(u, v) for u, v in q] for q in R], mix("#04100A", col, 0.06 + 0.92 * lit))
    return Shade(doc, paint, first, "#050806")


def _lights(doc, G, W, H, C):
    """Lamps far behind, out of focus."""
    from .bling import Field, _noise, _steps
    X, Y, back = _grid(W, H, 120)
    ny, nx = X.shape
    u, v = X / (nx - 1) * 2 - 1, Y / (ny - 1) * 2 - 1
    g = np.random.default_rng(G.getrandbits(32))
    N = _noise(g, ny, nx, 30)
    w = G.uniform(0, TAU)
    field = Field(None, None, flame=lambda t: 0.05 + 0.80 * np.exp(-((v - 0.25) / 0.60) ** 2) * (0.45 + 0.75 * N) * (1 + 0.15 * np.sin(3 * u + w + TAU * t)))
    cols = _steps([mix(C[0], "#000000", 0.3), C[0], C[1], C[2], mix(C[2], C[3], 0.5)], 40)
    base = of_field(doc, field, back, cols, 60)
    m = min(W, H)
    warm = ["#FFB347", "#FFD27A", "#FF8A3C", "#FFE7B0", "#FF5A4A"]
    hues = warm * 2 + ["#FFF6E0", C[4], "#FF4A8A", "#4AB4FF"]
    L = []
    for i in range(round(120 * max(1.0, W * H / m / m / 1.5))):
        q = G.random()
        y = H * (0.5 + G.gauss(0.10, 0.27))
        L.append((G.uniform(-0.03, 1.03) * W, y, m * (0.012 + 0.058 * q * q * (1.2 if i % 3 else 0.7)), G.choice(hues), G.uniform(0.40, 1.0) ** 1.2))
    L.sort(key=lambda q: q[4])
    first = len(doc.layer("Wall"))

    def paint(doc, dark):
        from .core import circle
        for x, y, r, c, k in L:
            d = 1 - 0.95 * float(dark(min(max(x, 0), W), min(max(y, 0), H))) if dark is not None else 1.0
            f = cols[int(len(cols) * 0.35)]
            for q, b in ((1.0, 0.72), (0.95, 0.95), (0.88, 0.74), (0.66, 0.68), (0.40, 0.63)):
                doc.add("Wall", Shape(circle(x, y, r * q), fill=mix(f, c, k * b * d)))
    top = Shade(doc, paint, first)

    class Both:
        def cast(o, doc, L=None):
            n = len(doc.layer("Wall"))
            base.cast(doc)
            top.first += len(doc.layer("Wall")) - n
            top.cast(doc)

        def ready(o, doc):
            n = len(doc.layer("Wall"))
            base.ready(doc)
            top.first += len(doc.layer("Wall")) - n
            top.ready(doc)
    return Both()


def veil(doc, field, back, cols):
    """The older pages that move, with the shadow of the word in place of the glow."""
    return of_field(doc, field, back, cols)


def _riches(doc, G, W, H, L):
    """A heap of bundled money with bottles, bags, goblets and jewels in it, before a dark curtain."""
    from . import bling, solids, things
    from .bling import Field, _noise, _steps
    m = min(W, H)
    C = L.mist or CLOTH[G.choice(["red", "purple", "black", "blue", "gold"] if not LOVE.get() else ["red", "red", "black"])]
    X, Y, back = _grid(W, H, 200)
    ny, nx = X.shape
    x, y = X / m * back[2], (Y / (ny - 1) - 0.5)
    g = np.random.default_rng(G.getrandbits(32))
    N = _noise(g, ny, nx, 40)
    w = [G.uniform(0, TAU) for _ in range(3)]
    edge = 1 - 0.5 * np.clip(np.hypot(X / (nx - 1) * 2 - 1, Y / (ny - 1) * 2 - 1) - 0.4, 0, 1)

    def flame(t):
        f = 30 * (x + 0.02 * np.sin(3 * y + w[0] + TAU * t)) + 1.8 * np.sin(5 * x + w[1]) + 1.4 * N
        Z = np.abs(np.sin(f / 2)) ** 0.8
        return (0.04 + 0.60 * Z ** 1.5 * (0.35 + 0.65 * np.clip(0.55 - 0.55 * np.cos(f / 2) * np.sign(np.sin(f / 2)), 0, 1))) * edge * (0.9 - 0.5 * y)
    base = of_field(doc, Field(None, None, flame=flame), back, _steps([C[0], C[1], C[2], C[3]], 40), 60)
    first = len(doc.layer("Wall"))
    a, b = G.uniform(0, TAU), G.uniform(0, TAU)
    top = lambda u: H - m * (0.215 + 0.115 * (2 * u / W - 1) ** 2 + 0.030 * math.sin(7 * u / W + a) + 0.018 * math.sin(17 * u / W + b))
    face, who = things.loose(True, things.HEADS[G.randrange(4)]), things.HEADS[G.randrange(4)]
    items = []
    step = 0.092 * m
    for j in range(5):                                                        # bundles, from the back to the front
        u = -0.5 * step + 0.5 * step * (j % 2)
        while u < W + step:
            yy = top(u) + (j + 0.25) * 0.072 * m + G.uniform(-0.012, 0.012) * m
            if yy < H + 0.08 * m:
                items.append((yy, "cash" if G.random() < 0.58 else "note", u + G.uniform(-0.2, 0.2) * step, yy, 0.082 * m * G.uniform(0.92, 1.12), G.getrandbits(20)))
            u += step * 1.12
    big = ["bottle", "sack", "bottle", "goblet", "crown3", "sack", "bottle"]
    G.shuffle(big)
    n = max(4, round(5.2 * W / m / 1.3))
    for i in range(n):                                                        # the large things stand in it, the largest at the sides
        u = W * (i + 0.5 + G.uniform(-0.22, 0.22)) / n
        far = abs(2 * u / W - 1)
        r = m * (0.095 + 0.055 * far) * G.uniform(0.9, 1.1)
        k = big[i % len(big)]
        yy = top(u) + (0.055 + 0.05 * G.random()) * m
        items.append((yy + 0.045 * m, k, u, yy - 0.42 * r, r * (1.25 if k == "bottle" else 1.0), G.getrandbits(20)))
    small = ["ring", "coin", "diamond", "bar", "coin", "ring", "diamond", "watch"]
    for i in range(round(13 * W / m / 1.3)):
        u = G.uniform(0.01, 0.99) * W
        yy = top(u) + G.uniform(0.07, 0.24) * m
        items.append((yy + 0.02 * m, small[i % len(small)], u, yy, m * G.uniform(0.030, 0.050), G.getrandbits(20)))
    items.sort(key=lambda q: q[0])
    st = [bling.STONE[q] for q in ("ruby", "emerald", "sapphire", "purple", "pink", "diamond")]

    def paint(doc, dark):
        for z, k, u, v, r, own in items:
            P = []
            things.LIVE.set(0)
            things.SOFT.set(True)
            S = st[own % len(st)]
            if k == "note":
                t = own * 0.37
                c, s, q = math.cos(t), math.sin(t) * 0.55, 1.35 * r
                at = lambda a_, b_: (u + q * (a_ * c - b_ / 2.35 * math.sin(t)), v + q * (a_ * s + b_ / 2.35 * math.cos(t) * 0.62) + 0.06 * q * math.sin(2.4 * a_ + own))
                line = [(-1 + 0.25 * i, -1) for i in range(9)] + [(1 - 0.25 * i, 1) for i in range(9)]
                P.append(([[(a_ + 0.03 * q, b_ + 0.06 * q) for a_, b_ in (at(*e) for e in line)]], "#0A100C"))
                P.append(([[at(*e) for e in line]], "#D6E2CC"))
                P += [([[at(*e) for e in ring] for ring in R], mix(col, "#2E7A48", 0.25)) for R, col in face]
            elif k == "cash":
                things.cash(P, u, v, r, 0.0, own, S, 1)
            elif solids.has(k):
                solids.MAKE[k](P, u, v, r, 0.0, own, S, 1, "stones" if k in ("goblet", "ring") and own % 2 else "gold")
            else:
                things.MAKE[k](P, u, v, r, 0.0, own, S, 1, "gold")
            d = 0.72 * float(dark(min(max(u, 0), W - 1), min(max(v, 0), H - 1))) if dark is not None else 0.0
            by = {}
            for R, c in P:
                p = Path()
                for ring in R:
                    if len(ring) > 2:
                        p.cmds.append(("M", *ring[0]))
                        p.cmds += [("L", *e) for e in ring[1:]]
                        p.cmds.append(("Z",))
                if p.cmds:
                    doc.add("Wall", Shape(p, fill=mix(c, "#06040A", d), evenodd=len(R) > 1))
    heap = Shade(doc, paint, first)

    class Both:
        def cast(o, doc, L=None):
            n_ = len(doc.layer("Wall"))
            base.cast(doc)
            heap.first += len(doc.layer("Wall")) - n_
            heap.cast(doc)

        def ready(o, doc):
            n_ = len(doc.layer("Wall"))
            base.ready(doc)
            heap.first += len(doc.layer("Wall")) - n_
            heap.ready(doc)
    return Both()


def _scatter(doc, things_, W, H, draw, rim=0.50):
    """Many small things that cover the page; each is darker at the edges of it and under the word. draw(thing, put): put(rings, colour)."""
    first = len(doc.layer("Wall"))

    def paint(doc, dark):
        for q in things_:
            x, y = q[0], q[1]
            lit = (1 - rim * min(1.0, max(0.0, math.hypot(x / W * 2 - 1, y / H * 2 - 1) - 0.35)) ** 1.3) * (1 - 0.80 * (float(dark(min(max(x, 0), W - 1), min(max(y, 0), H - 1))) if dark is not None else 0))

            def put(R, c, lit=lit):
                p = Path()
                for r in R:
                    p.cmds.append(("M", round(r[0][0], 1), round(r[0][1], 1)))
                    p.cmds += [("L", round(a, 1), round(b, 1)) for a, b in r[1:]]
                    p.cmds.append(("Z",))
                doc.add("Wall", Shape(p, fill=mix("#070103", c, max(0.05, min(1.0, lit))), evenodd=len(R) > 1))
            draw(q, put)
    return Shade(doc, paint, first)


ROSE = {"red": ("#2A0008", "#7A0418", "#C80F2E", "#F0405A", "#FFA0AC"), "pink": ("#4A0A26", "#A82A60", "#EC6A9C", "#FFA4C4", "#FFE4EE"), "white": ("#7E3238", "#DC9A98", "#FBE0D8", "#FFF4EE", "#FFFFFF"), "blush": ("#7E1E28", "#DA6470", "#FFA6A2", "#FFD0C8", "#FFF2EC")}


def _petal(x, y, r, a, bend, n=30):
    """A petal: wide at its lip, with a shallow notch, narrow at its foot."""
    P = []
    for i in range(n):
        t = TAU * i / n
        u, v = math.sin(t), -math.cos(t)
        w = 0.80 * (1 - 0.34 * v) * (1 if v < 0.2 else 1 - 0.42 * (v - 0.2))
        q = v * 1.05 + (0.15 * math.exp(-(u / 0.34) ** 2) if v < 0 else 0)
        P.append((u * w + bend * 0.22 * q * q, q))
    c, s = math.cos(a), math.sin(a)
    return lambda k=1.0, dx=0.0, dy=0.0: [(x + r * ((p * k + dx) * c - (q * k + dy) * s), y + r * ((p * k + dx) * s + (q * k + dy) * c)) for p, q in P]


def _petals(doc, G, W, H, L):
    """Rose petals strewn thick."""
    m = min(W, H)
    C = ROSE["red" if L.metal in ("gold", "silver", "black") and G.random() < 0.8 else "pink"]
    doc.field = None
    doc.background = mix(C[0], "#000000", 0.4)
    r = 0.072 * m
    step = 0.95 * r
    P = [(i * step * 1.05 + G.uniform(-0.45, 0.45) * step, j * step + G.uniform(-0.45, 0.45) * step, r * G.uniform(0.72, 1.2), G.uniform(0, TAU), G.uniform(-1, 1), G.uniform(-0.18, 0.18)) for j in range(-1, int(H / step) + 3) for i in range(-1, int(W / step / 1.05) + 3)]
    G.shuffle(P)

    def draw(q, put):
        x, y, r, a, bend, tone = q
        f = _petal(x, y, r, a, bend)
        hue = lambda k: _pick5(C, k + tone)
        put([[(p + 0.09 * r, q_ + 0.15 * r) for p, q_ in f(1.02)]], mix(C[0], "#000000", 0.55))
        put([f(1.0)], hue(0.86))                                               # its thin lip, turned up to the light
        lx, ly = -0.5 * math.cos(-a) + 0.62 * math.sin(-a), -0.5 * math.sin(-a) - 0.62 * math.cos(-a)
        face = 0.10 * ly                                                      # a petal whose lip is turned away is darker
        for i in range(9):                                                    # a hollow that deepens toward its foot
            k = 0.955 - 0.098 * i
            put([f(k, 0.0, 0.055 + 0.78 * (1 - k))], hue(0.66 - face - 0.055 * i))
        for s_ in (-1, 1):                                                    # the light on the swell to the side that faces it
            if s_ * lx > 0.1:
                for k, t in ((1.0, 0.66), (0.72, 0.72), (0.42, 0.80)):
                    c0, w0, h0 = s_ * 0.46, 0.115 * k, 0.36 * k
                    u = [(c0 + w0 * math.cos(TAU * j_ / 18) - s_ * 0.16 * math.sin(TAU * j_ / 18) ** 2, -0.30 + h0 * math.sin(TAU * j_ / 18)) for j_ in range(18)]
                    co, si = math.cos(a), math.sin(a)
                    put([[(x + r * ((p + bend * 0.22 * q_ * q_) * co - q_ * si), y + r * ((p + bend * 0.22 * q_ * q_) * si + q_ * co)) for p, q_ in u]], hue(t - face))
    return _scatter(doc, P, W, H, draw)


def _pick5(C, v):
    v = max(0.0, min(0.999, v)) * (len(C) - 1)
    return mix(C[int(v)], C[int(v) + 1], v - int(v))


def _rosewall(doc, G, W, H, L):
    """A wall of roses, as at a wedding."""
    m = min(W, H)
    kinds = G.choice([["red"], ["red"], ["pink", "pink", "blush", "white"], ["red", "pink", "blush"], ["white", "blush"] if not LOVE.get() else ["red"], ["pink"]])
    doc.field = None
    doc.background = "#0A0304"
    r = G.uniform(0.085, 0.105) * m
    P, step = [], 1.50 * r
    for j in range(-1, int(H / (0.86 * step)) + 3):
        for i in range(-1, int(W / step) + 3):
            P.append(((i + 0.5 * (j % 2) + G.uniform(-0.12, 0.12)) * step, (0.86 * j + G.uniform(-0.12, 0.12)) * step, r * G.uniform(0.86, 1.16), G.uniform(0, TAU), G.choice(kinds), G.getrandbits(30)))
    G.shuffle(P)

    def draw(q, put):
        x, y, r, turn, kind, seed = q
        C, g = ROSE[kind], random.Random(seed)
        ring_ = lambda R, n=26: [(x + 0.05 * r + R * r * math.cos(TAU * i / n), y + 0.10 * r + R * r * math.sin(TAU * i / n)) for i in range(n)]
        put([ring_(1.10)], "#050102")
        for ring, (n, R, w) in enumerate(((6, 1.0, 0.64), (6, 0.80, 0.54), (5, 0.60, 0.44), (4, 0.42, 0.34), (3, 0.25, 0.24))):
            for i in range(n):
                a = turn + TAU * (i + 0.5 * ring) / n + g.uniform(-0.10, 0.10)
                ox, oy = math.cos(a), math.sin(a)
                face = 0.5 + 0.5 * (-0.55 * ox - 0.83 * oy)                   # does it face the light
                d = (R - 0.52 * w) * 0.92

                def lobe(k, out):
                    Q = []
                    for b in range(22):
                        t = TAU * b / 22
                        u, v = 1.18 * math.cos(t), 0.84 * math.sin(t) * (1 + 0.14 * math.cos(3 * t))
                        u, v = u * k, v * k + out
                        Q.append((x + r * (d * ox + w * (v * ox - u * oy)), y + r * (d * oy + w * (v * oy + u * ox))))
                    return Q
                put([lobe(1.06, 0.0)], mix(C[0], "#000000", 0.45))
                put([lobe(1.0, 0.0)], _pick5(C, 0.66 + 0.30 * face))
                for k, out, t in ((0.93, -0.10, 0.52), (0.86, -0.19, 0.42), (0.78, -0.29, 0.32), (0.68, -0.40, 0.21), (0.56, -0.52, 0.10)):
                    put([lobe(k, out)], _pick5(C, t + 0.22 * face * (1 - 0.1 * ring)))
        spiral = [(x + r * 0.13 * t * math.cos(turn + 8 * t), y + r * 0.13 * t * math.sin(turn + 8 * t)) for t in (i / 16 for i in range(2, 17))]
        put([[(a - 0.012 * r, b - 0.012 * r) for a, b in spiral] + [(a + 0.016 * r, b + 0.016 * r) for a, b in spiral[::-1]]], C[0])
    return _scatter(doc, P, W, H, draw)
