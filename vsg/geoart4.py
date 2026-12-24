"""Bold colour geometry (own designs, general techniques):
  morph_tunnel   - rings that turn from circles into spinning rounded polygons
  strip_discs    - two sets of glowing discs interleaved in vertical strips
  color_plaid    - colour bars woven over nested circles
  band_tiles     - big curved bands and discs that change colour at every level
  blob_panels    - a wall of panels with wheels, waves and liquid blobs
  pastel_stage   - nested gradient circles on a stage, with their reflections
  minimal_city   - a clean gradient skyline with a big sun behind glass towers
  iso_castle     - an impossible-looking isometric castle of stairs, arches and towers
  dissolve_tower - a corner tower of blocks crumbling into the sky, with patterned boards
"""
import math

import pyclipper as pc

from . import anim
from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot, _stripes
from .geoart3 import _area, _rect
from .overprint import SC, _union
from .retro3d import seal
from .spectrum import _ramp


def _pick(rng, cols, *not_):
    return rng.choice([c for c in cols if c not in not_] or cols)


# ---------------------------------------------------------------- morphing tunnel
GLOW = [("Yellow, Pink and Blue", ["#F2EC14", "#F6C84A", "#F45EA6", "#A052A2", "#6A6AB4", "#14B8EA"]), ("Mint and Violet", ["#F4FFC8", "#6AF0B0", "#14C0D0", "#3A6AF0", "#7A2AE0", "#E03AC8"]),
        ("Fire", ["#FFF8C0", "#FFD02A", "#FF7A1E", "#F0244A", "#8A1478", "#2A1A7A"]), ("Peach and Teal", ["#FFF0D8", "#FFB88A", "#FF6A7A", "#A84AA8", "#2A6AB8", "#14B8A8"])]


def morph_tunnel(rng, W, H, pal=None):
    name, cols = rng.choice(GLOW)
    dark = rng.random() < 0.8
    base = "#0C0B0E" if dark else "#FBF7EE"
    if not dark:
        cols = [mix(c, "#2A0A3A", 0.1) if luminance(c) < 0.8 else mix(c, "#F0A020", 0.6) for c in cols]
    doc = Doc(W, H, base)
    doc.layer("Rings")
    m = min(W, H)
    sides = rng.choice([4, 4, 3, 5, 6])
    cx, cy = W * rng.uniform(0.42, 0.58), H * rng.uniform(0.42, 0.58)
    n = 2 * rng.choice([13, 16, 20, 24])
    R = math.hypot(W, H) * (0.8 if sides > 3 else 1.1)
    spin = rng.uniform(0.9, 1.8) * rng.choice((1, -1))
    dx, dy = rng.uniform(-0.07, 0.07) * m, rng.uniform(-0.07, 0.07) * m
    a0 = rng.uniform(0, 6.3)

    def ring(i):
        t = i / n
        r = R * (0.75 * t + 0.25 * t * t)
        sharp = min(1, t * 2.0) ** 0.8                              # circle in the middle, polygon outside
        rot = a0 + spin * t
        apo = math.cos(math.pi / sides)
        out = []
        for j in range(260):
            a = j / 260 * 2 * math.pi
            b = (a + math.pi / sides) % (2 * math.pi / sides) - math.pi / sides
            k = 1 / max(0.05, math.cos(b)) * apo                     # distance to a polygon with the same reach
            soft = (k ** 9 + 0.0) ** (1 / 9)
            lim = 0.93
            soft = soft if soft < lim - 0.06 else lim - 0.06 * math.exp(-(soft - lim + 0.06) / 0.06)
            q = r * (1 - sharp + sharp * soft)
            out.append((cx + dx * math.sin(t * 5) + q * math.cos(a + rot), cy + dy * math.sin(t * 4) + q * math.sin(a + rot)))
        return out
    lit = []
    page = _page(W, H)
    run = 0.0 if anim.t() is None else (anim.t() * 2 * anim.per_loop(1.4)) % 2                 # in a video the rings come towards us
    for i in range(n, 0 if not run else -2, -2):
        if i + run > 0.02:
            lit += _clip(_clip(_polys([ring(i + run)]), _polys([ring(i + run - 1)]), SUB) if i + run > 1.02 else _polys([ring(i + run)]), page, AND)
    Z = 60
    ramp = _ramp(cols, Z)
    far = max(math.hypot(x - cx, y - cy) for x, y in ((0, 0), (W, 0), (0, H), (W, H)))
    for k in range(Z - 1, -1, -1):
        r = far * (k + 1) / Z
        part = _clip(lit, _polys([_ell(cx, cy, r, r, n=150)]), AND) if k < Z - 1 else lit
        if k > 1:                                                 # each ring of colour reaches a little under the next one
            part = _clip(part, _polys([_ell(cx, cy, r * (k - 0.9) / (k + 1), r * (k - 0.9) / (k + 1), n=150)]), SUB)
        _put(doc, "Rings", part, ramp[k])
    seal(doc, W, H)
    what = {3: "Triangle", 4: "Square", 5: "Pentagon", 6: "Hexagon"}[sides]
    title = f"Hypnotic Circle to {what} Tunnel in {name} Gradient, Twisting Op Art Rings {'on Black' if dark else 'on White'}, Psychedelic Abstract Background"
    return doc, _out("morph_tunnel", "Morphing Ring Tunnel", title, [f"Twisted {what} Tunnel", "Hypnotic Gradient Rings", "Op Art Spiral Tunnel"],
                     "Rings that start as a circle and turn into a spinning polygon, lit from the middle.",
                     ["tunnel", "op art", "optical illusion", "hypnotic", "rings", "spiral", "gradient", "psychedelic", what.lower()], cols[::2], base)


# ---------------------------------------------------------------- interleaved discs
DISC = [("Spectrum", ["#4AE04A", "#1EA050", "#0A6A50", "#1A1A8C", "#4A1A5A", "#8A143A", "#C8142E", "#F0241E", "#FF5A1E", "#FF8A1E", "#FFB41E", "#FFE81E"], "#4A4A4C"),
        ("Ocean", ["#F4FFE0", "#A8F0D8", "#4AD0D8", "#1EA0E0", "#2A6AE0", "#3A3AC0", "#4A1A90", "#8A1A90", "#D02A90", "#FF5A90"], "#101A34"),
        ("Autumn", ["#2A1A4A", "#5A1A4A", "#9A1E3A", "#D83A2A", "#F06A2A", "#F89A3A", "#FAC85A", "#FCE8A0"], "#1E3A3A"),
        ("Candy", ["#FFFFFF", "#FFE0F0", "#FFA8D8", "#FF6AB8", "#D84AD8", "#8A4AF0", "#4A6AFF", "#4AB8FF"], "#FFF1DC")]


def strip_discs(rng, W, H, pal=None):
    name, cols, base = rng.choice(DISC)
    if rng.random() < 0.3:
        base = rng.choice(["#111114", "#F3EFE6"])
    doc = Doc(W, H, base)
    doc.layer("Strips")
    m = min(W, H)
    D = m * rng.uniform(0.62, 0.8)                                  # distance between two discs of one set
    k = max(2, math.ceil(W / D / 2) + 1)
    per = rng.choice([12, 14, 16])
    w = D / per
    a_w = rng.choice([0.5, 0.5, 0.62])
    ry = H * rng.uniform(0.42, 0.47)
    squeeze = rng.uniform(0.5, 0.95)
    band = rng.random() < 0.4                                        # the second set can run in the opposite colour order
    n = len(cols)
    for s in (0, 1):
        cs = cols if s == 0 or band else cols[::-1]
        for i in range(-k, k + 1):
            cx = W / 2 + (i + 0.5 * s) * D
            lo, hi = cx - D / 2, cx + D / 2
            strips = []
            j0 = int((lo - W / 2) / w) - 2
            for j in range(j0, j0 + per + 5):
                x0 = W / 2 + (j - a_w / 2 + (0 if s == 0 else 0.5 + (a_w - 0.5) / 2)) * w
                x1 = x0 + w * (a_w if s == 0 else 1 - a_w)
                x0, x1 = max(x0, lo), min(x1, hi)
                if x1 - x0 > w * 0.02 and x1 > 0 and x0 < W:
                    strips.append(_rect(x0, 0, x1, H))
            if not strips:
                continue
            P = _polys(strips)
            for q in range(n - 1, -1, -1):
                f = (q + 1) / n
                ex, ey = D * (0.5 * squeeze + 0.32) * f ** (0.8 if s else 1), ry * f
                _put(doc, "Strips", _clip(P, _polys([_ell(cx, H / 2, ex, ey, n=130)]), AND), cs[q])
    seal(doc, W, H)
    title = f"Glowing Discs in {name} Colors Interleaved in Vertical Strips, Kinetic Op Art Rhythm, Geometric Abstract Background"
    return doc, _out("strip_discs", "Interleaved Color Discs", title, ["Kinetic Color Discs", "Op Art Vertical Strips", "Interlaced Color Circles"],
                     "Two rows of colour discs sliced into strips and slid between each other.",
                     ["kinetic art", "op art", "circles", "stripes", "spectrum", "vibrant", "optical illusion", "rhythm", "retro"], cols[::max(1, n // 5)], base)


# ---------------------------------------------------------------- plaid
PLAID = [("Rainbow", ["#FFF8C8", "#FFF02A", "#C0D06A", "#5AA0B0", "#1E70B0", "#0A3AA0", "#2A1A2A", "#8A0A1A", "#C83A2A", "#E89A1E", "#FFD400"], ["#5AD0A8", "#FFA01E", "#D8B0D8", "#F0B03A", "#80D8D8", "#F8B0B0", "#B8D0F0", "#FFD400"]),
         ("Sunset", ["#FFF4D8", "#FFD27A", "#FF9A4A", "#F0503A", "#B01E5A", "#5A1A6A", "#1E1A4A", "#1E5A8A", "#5AB0B8"], ["#FF8AA0", "#5A2A7A", "#FFC85A", "#F0605A", "#7AD0C8", "#FFE8B8"]),
         ("Spring", ["#FFFFFF", "#F8F0A0", "#B8E07A", "#4AC08A", "#1E9AA8", "#2A5AC0", "#7A3AB0", "#E04A9A", "#FFA0B8"], ["#FFD0E0", "#A8E8D0", "#FFF0A0", "#C8B8F0", "#FFB08A", "#A8D8F8"]),
         ("Night", ["#F0F8FF", "#7AE0FF", "#2A9AF0", "#2A3AD0", "#6A1AC0", "#C01AA0", "#FF3A6A", "#FF9A3A"], ["#1A1A4A", "#3A1A6A", "#0A3A5A", "#5A1A5A", "#0A1A2A"])]


def color_plaid(rng, W, H, pal=None):
    name, bars, rings = rng.choice(PLAID)
    doc = Doc(W, H, rings[-1])
    for l in ("Circles", "Rows", "Columns"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    form = rng.choice(["circle", "circle", "mixed", "diamond"])
    cx, cy = W / 2, H / 2
    if rng.random() < 0.3:
        cx, cy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.35, 0.65)
    n = len(rings)
    far = math.hypot(max(cx, W - cx), max(cy, H - cy))
    for i in range(n - 2, -1, -1):
        r = far * (i + 1) / (n - 0.6)
        q = _ell(cx, cy, r, r, n=150)
        if form == "diamond" or (form == "mixed" and i % 2):
            q = [(cx, cy - r * 1.15), (cx + r * 1.15, cy), (cx, cy + r * 1.15), (cx - r * 1.15, cy)] if form == "diamond" else _rect(cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86)
        _put(doc, "Circles", _clip(_polys([q]), page, AND), rings[i])
    g = m / rng.choice([26, 32, 40])
    th = g * rng.uniform(0.42, 0.55)
    ramp = _ramp(bars + bars[::-1][1:-1], 90)
    fr = rng.uniform(0.8, 1.6) / m
    pv, ph = 0, rng.choice([0, 0, 0.25])
    weave = rng.random() < 0.55
    col = lambda d, p: ramp[int((abs(d) * fr * 0.75 + p) * 90) % 90]
    xs = [cx + i * g for i in range(-int(cx / g) - 1, int((W - cx) / g) + 2)]
    ys = [cy + i * g for i in range(-int(cy / g) - 1, int((H - cy) / g) + 2)]
    for y in ys:
        doc.add("Rows", Shape(polygon(_rect(0, y - th / 2, W, y + th / 2)), fill=col(y - cy, ph)))
    for i, x in enumerate(xs):
        doc.add("Columns", Shape(polygon(_rect(x - th / 2, 0, x + th / 2, H)), fill=col(x - cx, pv)))
        if weave:                                                 # rows dive over every other column
            for j, y in enumerate(ys):
                if (i + j) % 2:
                    doc.add("Columns", Shape(polygon(_rect(x - th / 2, y - th / 2, x + th / 2, y + th / 2)), fill=col(y - cy, ph)))
    seal(doc, W, H)
    title = f"{'Woven' if weave else 'Crossed'} Color Bars in {name} Tones over Nested {'Diamonds' if form == 'diamond' else 'Circles'}, Modern Plaid Op Art, Geometric Abstract Background"
    return doc, _out("color_plaid", "Woven Color Plaid", title, ["Rainbow Plaid Pattern", "Color Bar Weave", "Op Art Plaid"],
                     "Bars that slide through a whole colour scale, woven over big nested shapes.",
                     ["plaid", "weave", "stripes", "grid", "op art", "color theory", "spectrum", "vibrant", "tartan"], bars[::2], rings[-1])


# ---------------------------------------------------------------- curved bands, colour by level
BAND = [("#FFFFFF", ["#7A4FA8", "#4E9A2A", "#1A80B4", "#FF3A00", "#FFAA28", "#F4E2BE"]), ("#FBF3E2", ["#E4572E", "#17BEBB", "#FFC914", "#2E282A", "#76B041", "#F49FBC"]),
        ("#14213D", ["#FCA311", "#E5E5E5", "#E63946", "#2A9D8F", "#8ECAE6", "#F28482"]), ("#FFE8D6", ["#CB4B2A", "#2B6A6C", "#F29724", "#B80D48", "#6B705C", "#264653"]),
        ("#F4F1FF", ["#3A0CA3", "#F72585", "#4CC9F0", "#FFB703", "#7209B7", "#80ED99"])]


def band_tiles(rng, W, H, pal=None):
    base, cols = rng.choice(BAND)
    cols = cols[:]
    rng.shuffle(cols)
    doc = Doc(W, H, base)
    doc.layer("Bands")
    ny = rng.choice([3, 3, 4]) if H <= W * 1.2 else rng.choice([4, 5])
    s = H / ny
    nx = max(2, round(W / s))
    sx = W / nx
    q = 4
    last = None
    for i in range(nx):
        for j in range(ny):
            x, y = i * sx, j * s

            def U(pts):
                return [(x + a * sx, y + b * s) for a, b in pts]

            def quarter(c, r0, r1):                               # a quarter ring around one corner
                a0 = {(0, 0): 0, (1, 0): 90, (1, 1): 180, (0, 1): 270}[c]
                a0 = math.radians(a0)
                o = _ell(c[0], c[1], r1, r1, a0, a0 + math.pi / 2, 40)
                return U(o + (_ell(c[0], c[1], r0, r0, a0, a0 + math.pi / 2, 40)[::-1] if r0 else [c]))
            kind = rng.choice([k for k in ("arch", "quarter", "bend", "half", "leaf", "slant", "bowl", "pill", "bend", "quarter") if k != last])
            last = kind
            disc = None
            if kind == "arch":
                P = [U(_ell(0.5, 0.5, 0.5, 0.5, math.pi, 2 * math.pi, 60) + [(1, 1), (0.75, 1)] + _ell(0.5, 0.5, 0.25, 0.25, 0, -math.pi, 60) + [(0.25, 1), (0, 1)])]
                disc = (0.5, 0.78, 0.13)
                if rng.random() < 0.4:
                    P = [[(px, 2 * y + s - py) for px, py in P[0]]]
                    disc = (0.5, 0.22, 0.13)
            elif kind == "quarter":
                c = rng.choice([(0, 0), (1, 0), (0, 1), (1, 1)])
                P = [quarter(c, 0.5, 1.0)]
                if rng.random() < 0.6:
                    P.append(quarter(c, 0, 0.25))
                disc = (1 - c[0] + (0.14 if c[0] else -0.14), 1 - c[1] + (0.14 if c[1] else -0.14), 0.1)
            elif kind == "bend":                                 # an S made of two quarter rings
                f = rng.random() < 0.5
                a, b = [_ell(0, 0.5, 0.5, 0.5, -math.pi / 2, 0, 30), _ell(1, 0.5, 0.5, 0.5, math.pi, math.pi / 2, 30)], 0.25
                up = _ell(0, 0.5, 0.625, 0.5, -math.pi / 2, 0, 40) + _ell(1, 0.5, 0.375, 0.25, math.pi, math.pi / 2, 40)
                dn = _ell(0, 0.5, 0.375, 0.25, -math.pi / 2, 0, 40) + _ell(1, 0.5, 0.625, 0.5, math.pi, math.pi / 2, 40)
                P = [up + dn[::-1]]
                P = [U([(1 - px, py) if f else (px, py) for px, py in P[0]])]
                disc = (0.8, 0.2, 0.13) if not f else (0.2, 0.2, 0.13)
            elif kind == "half":
                P = [U(_ell(0.5, 0, 0.5, 1.0, 0, math.pi, 70))] if rng.random() < 0.5 else [U(_ell(0.5, 1, 0.5, 1.0, math.pi, 2 * math.pi, 70))]
            elif kind == "leaf":
                f = rng.random() < 0.5
                o = _ell(1, 0, 1, 1, math.pi / 2, math.pi, 50) + _ell(0, 1, 1, 1, -math.pi / 2, 0, 50)
                P = [U([(1 - a, b) if f else (a, b) for a, b in o])]
                disc = (0.5, 0.5, 0.12, True)
            elif kind == "slant":
                f = rng.random() < 0.5
                P = [U([(1 - a, b) if f else (a, b) for a, b in ((0, 0), (0.5, 0), (1, 0.5), (1, 1), (0.5, 1), (0, 0.5))])]
                disc = (0.82, 0.16, 0.12) if not f else (0.18, 0.16, 0.12)
            elif kind == "bowl":
                P = [U([(0, 0.25), (1, 0.25)] + _ell(0.5, 0.5, 0.5, 0.5, 0, math.pi, 60))]
                disc = (0.5, 0.12, 0.11)
            else:
                P = [U(_ell(0.75, 0.25, 0.25, 0.25, -math.pi / 2, math.pi / 2, 30) + _ell(0.25, 0.25, 0.25, 0.25, math.pi / 2, math.pi * 1.5, 30)),
                     U(_ell(0.75, 0.75, 0.25, 0.25, -math.pi / 2, math.pi / 2, 30) + _ell(0.25, 0.75, 0.25, 0.25, math.pi / 2, math.pi * 1.5, 30))]
            shape = _union(_polys(P))
            run = rng.randrange(6)
            for k in range(q):                                   # the colour changes at every quarter of the height, whatever the shape
                strip = _clip(shape, _polys([_rect(x - 1, y + s * k / q, x + sx + 1, y + s * (k + 1) / q)]), AND)
                for z, part in enumerate(strip):
                    side = 1 if sum(p[0] for p in part) / len(part) / SC > x + sx / 2 else 0
                    _put(doc, "Bands", [part], cols[(j * q + k + run + side * 2 * (len(strip) > 1)) % 6])
            if disc:
                hole = len(disc) > 3
                r = disc[2] * min(s, sx)
                if hole or rng.random() < 0.8:
                    cxy = (x + disc[0] * sx, y + disc[1] * s)
                    _put(doc, "Bands", _polys([_ell(*cxy, r, r)]), base if hole else rng.choice(cols))
                    if not hole and rng.random() < 0.3:
                        _put(doc, "Bands", _polys([_ell(*cxy, r * 0.5, r * 0.5)]), "#141216")
    seal(doc, W, H)
    title = "Bold Curved Bands and Circles Changing Color at Every Level, Playful Modern Geometry, Mid Century Style Abstract Background"
    return doc, _out("band_tiles", "Curved Color Band Tiles", title, ["Bold Curved Shapes", "Modern Color Band Tiles", "Playful Geometric Mural"],
                     "Arches, bends and leaves in one flat palette whose colours switch on shared horizontal lines.",
                     ["shapes", "curves", "arches", "mid century", "bauhaus", "playful", "mural", "tiles", "colorful"], cols, base)


# ---------------------------------------------------------------- panels with blobs and wheels
BLOB = [["#D64229", "#00822B", "#A1E974", "#003DC8", "#FFBE00", "#FFD606", "#23263B", "#6FC8FF", "#9849E9", "#71EED2", "#FF9CB4", "#004B82"],
        ["#FF5A3C", "#1B1F4A", "#FFD23F", "#3BCEAC", "#0EAD69", "#EE4266", "#FFF1D6", "#5F4BB6", "#86A5D9", "#F7A072"],
        ["#0B3954", "#087E8B", "#BFD7EA", "#FF5A5F", "#C81D25", "#FFC857", "#F4F1DE", "#6A4C93", "#8AC926"],
        ["#2D1E2F", "#E3655B", "#F9A03F", "#F7D488", "#7DBBC3", "#33658A", "#86BBD8", "#F26419", "#758E4F", "#FCE8DE"]]


def _blob(rng, cx, cy, r, k=3, amp=0.28, n=120):
    ph = [rng.uniform(0, 6.3) for _ in range(k)]
    am = [rng.uniform(0.4, 1) * amp / (i + 1) ** 0.7 for i in range(k)]
    e, t = rng.uniform(0.75, 1.3), rng.uniform(0, 3.14)
    pts = [(cx + r * (1 + sum(am[i] * math.sin((i + 2) * a + ph[i]) for i in range(k))) * math.cos(a) * e,
            cy + r * (1 + sum(am[i] * math.sin((i + 2) * a + ph[i]) for i in range(k))) * math.sin(a) / e) for a in (j / n * 2 * math.pi for j in range(n))]
    return _rot(pts, t, cx, cy)


def blob_panels(rng, W, H, pal=None):
    cols = rng.choice(BLOB)[:]
    rng.shuffle(cols)
    doc = Doc(W, H, cols[0])
    doc.layer("Panels")
    cells = []

    def split(x, y, w, h, d):
        a = w * h / (W * H)
        if d > 0 and (a > 0.13 or (a > 0.07 and rng.random() < 0.5)):
            t = rng.choice([0.35, 0.42, 0.5, 0.58, 0.65])
            if w > h * rng.uniform(0.9, 1.25):
                split(x, y, w * t, h, d - 1)
                split(x + w * t, y, w * (1 - t), h, d - 1)
            else:
                split(x, y, w, h * t, d - 1)
                split(x, y + h * t, w, h * (1 - t), d - 1)
        else:
            cells.append((x, y, w, h))
    split(0, 0, W, H, 6)
    lastbg = cols[0]
    bag = []
    for x, y, w, h in cells:
        cell = _polys([_rect(x, y, x + w, y + h)])
        bg = _pick(rng, cols, lastbg)
        lastbg = bg
        used = [bg]

        def col():
            c = _pick(rng, cols, *used[-3:])
            used.append(c)
            return c

        def add(pts, c):
            _put(doc, "Panels", _clip(_polys([pts]), cell, AND), c)
        _put(doc, "Panels", cell, bg)
        r = min(w, h)
        if not bag:
            bag = ["wheel", "waves", "blobs", "bars", "halves", "drop", "swoosh", "valley", "wheel", "blobs"]
            rng.shuffle(bag)
        kind = bag.pop()
        if kind == "bars" and max(w, h) / r > 2.2:
            kind = "waves"
        cx, cy = x + w / 2, y + h / 2
        if kind == "wheel":
            add(_blob(rng, cx + rng.uniform(-0.3, 0.3) * w, cy + rng.uniform(-0.3, 0.3) * h, r * 0.75, amp=0.2), col())
            rr = r * rng.uniform(0.4, 0.47)
            add(_ell(cx, cy, rr, rr, n=130), col())
            split_ring = rng.random() < 0.5
            if split_ring:
                add(_ell(cx, cy, rr, rr, -math.pi / 2, math.pi / 2, 70), col())
                add(_ell(cx, cy, rr * 0.86, rr * 0.86, math.pi / 2, math.pi * 1.5, 70), col())
            for z in range(4):
                add([(cx, cy)] + _ell(cx, cy, rr * 0.68, rr * 0.68, z * math.pi / 2, (z + 1) * math.pi / 2, 40), col())
        elif kind in ("waves", "swoosh"):                        # liquid layers with one shared rhythm
            up = h > w
            L, B = (h, w) if up else (w, h)
            k = rng.choice([3, 4, 5])
            ph, f, A = rng.uniform(0, 6.3), rng.uniform(0.8, 1.3), min(B * rng.uniform(0.08, 0.15), L * 0.1)
            for z in range(k):
                p = B * (z + 0.8) / (k + 0.6)
                ed = [(L * j / 60, p + A * (1 + 0.25 * z) * (math.sin(2 * math.pi * f * j / 60 + ph + z * 0.35) + 0.18 * math.sin(4.3 * math.pi * f * j / 60 + ph * 2))) for j in range(61)]
                pts = ed + [(L, B * 1.2), (0, B * 1.2)]
                add([(x + b, y + a) if up else (x + a, y + b) for a, b in pts], col())
        elif kind == "blobs":
            q = r * 0.62
            bx, by = cx + rng.uniform(-0.12, 0.12) * w, cy + rng.uniform(-0.12, 0.12) * h
            st = rng.randrange(1 << 30)
            import random as _r
            for z, f in enumerate((1.0, 0.68, 0.38)[:rng.choice([2, 3, 3])]):
                add(_blob(_r.Random(st), bx + z * r * 0.05, by + z * r * 0.04, q * f, amp=0.3), col())
        elif kind == "drop":                                     # a leaning drop inside a drop
            t = rng.uniform(0, 6.3)
            for f in (0.95, 0.5):
                q = r * f * 0.62
                pts = [(q * 1.5 * (math.cos(a) * (1 if math.cos(a) < 0 else 1.0)) * 0.9, q * math.sin(a) * math.sin(a / 2) ** 1.3 * 1.25) for a in (j / 100 * 2 * math.pi for j in range(100))]
                add(_rot([(cx + a, cy + b) for a, b in pts], t, cx, cy), col())
        elif kind == "bars":
            k = rng.choice([2, 3])
            pos = 0
            hs = [rng.uniform(0.6, 1.4) for _ in range(k)]
            for z in range(k):
                y0, y1 = y + h * pos / sum(hs), y + h * (pos + hs[z]) / sum(hs)
                pos += hs[z]
                t = rng.uniform(0.3, 0.7)
                add(_rect(x, y0, x + w * t, y1), col())
                add(_rect(x + w * t, y0, x + w, y1), col())
        elif kind == "halves":                                   # a half disc in two colours against one side
            sd = rng.random() < 0.5
            ex = x if sd else x + w
            a0 = -math.pi / 2 if sd else math.pi / 2
            rx, ry = min(w * 0.9, h * 0.5), h / 2
            add([(ex, cy)] + _ell(ex, cy, rx, ry, a0, a0 + math.pi / 2, 50), col())
            add([(ex, cy)] + _ell(ex, cy, rx, ry, a0 + math.pi / 2, a0 + math.pi, 50), col())
        else:                                                    # valley: bowls inside bowls
            for f in (0.92, 0.66, 0.4):
                add(_ell(cx, y, w * 0.62 * f, h * f, 0, math.pi, 80), col())
            if rng.random() < 0.5:
                add(_ell(cx, y + h * 0.2, r * 0.11, r * 0.11), col())
    seal(doc, W, H)
    title = "Vibrant Color Panels with Wheels, Waves and Liquid Blobs, Bold Modern Collage of Shapes, Playful Abstract Background"
    return doc, _out("blob_panels", "Bold Blob Panels", title, ["Colorful Shape Collage", "Liquid Blob Panels", "Bold Modern Mural"],
                     "Panels of strong flat colour, each with its own wheel, wave or blob.",
                     ["collage", "blobs", "organic", "circles", "waves", "vibrant", "playful", "mural", "colorful"], cols[:5], cols[0])


# ---------------------------------------------------------------- pastel stage
STAGE = [("#4D585E", "#FFF2EC", [["#9ADF35", "#A4F4B8"], ["#EE9B7C", "#EE9B7C", "#CCCC00"], ["#E8F2DE", "#84F0D6", "#84BCEE"], ["#8E8CD6", "#FFB0CC", "#FFD6C4"], ["#6CB0EE", "#96D200", "#A4F4B8"]]),
         ("#2B2350", "#FFEFE6", [["#FFB08A", "#FF6F91"], ["#7A5CFF", "#C8A8FF"], ["#FFE07A", "#FF9A6A", "#FF5F8A"], ["#5AE0D0", "#4A8AFF"], ["#FFFFFF", "#FFB8E0"]]),
         ("#17404A", "#FDF3DC", [["#F7C873", "#F2905A"], ["#8AD0C0", "#2A8C94"], ["#FBE4B8", "#F29A8A", "#D85A7A"], ["#3A5AA8", "#8AC0F0"], ["#FFE27A", "#FF9A3A"]]),
         ("#3A2230", "#F6F0FF", [["#C8F0A0", "#5AC8A0"], ["#FF9AC0", "#F05A7A"], ["#D8E8FF", "#7AA0FF", "#8A5AE8"], ["#FFD86A", "#FF9A5A"], ["#A0F0E0", "#3AB0D0"]])]


def pastel_stage(rng, W, H, pal=None):
    ink, pale, G = rng.choice(STAGE)
    G = [g[::rng.choice([1, -1])] for g in G]
    rng.shuffle(G)
    doc = Doc(W, H, ink)
    for l in ("Walls", "Circles", "Floor"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    S = m * rng.uniform(0.56, 0.66)
    x0, x1 = W / 2 - S / 2, W / 2 + S / 2
    y0 = H * 0.5 - S * 0.56
    y1 = y0 + S                                                  # where the back wall meets the floor
    gr = lambda g, n=22: _ramp(g, n)

    def fill(layer, P, g, a, b, clip=page):
        _grad(doc, layer, _clip(P, clip, AND), a, b, gr(g))
    # side walls: mirrored panels in steep perspective, each with stripes, discs or a gradient
    vx, vy = W / 2, y0 + S * 0.62
    def out(px, py, k):                                          # push a point away from the vanishing point
        return vx + (px - vx) * k, vy + (py - vy) * k
    steps = [1.0]
    while x0 * 0 + vx + (x0 - vx) * steps[-1] > 0 or vy + (y0 - vy) * steps[-1] > 0:
        steps.append(steps[-1] * rng.choice([1.3, 1.42, 1.6]))
        if len(steps) > 9:
            break
    for i in range(len(steps) - 1):
        a, b = steps[i], steps[i + 1]
        g, g2, g3 = (rng.choice(G) for _ in range(3))
        kind = rng.choice(["plain", "bars", "disc", "grad", "disc", "bars"])
        for s in (-1, 1):
            ex = x0 if s < 0 else x1
            q = [out(ex, y0, a), out(ex, y0, b), out(ex, y1, b), out(ex, y1, a)]
            P = _polys([q])
            if kind == "plain":
                _put(doc, "Walls", _clip(P, page, AND), rng.choice([pale]) if i % 2 else ink)
            elif kind == "grad":
                fill("Walls", P, g, (0, q[0][1]), (0, q[3][1]))
            elif kind == "bars":
                _put(doc, "Walls", _clip(P, page, AND), ink)
                bars = [[out(ex, y0 + S * z / 11, a), out(ex, y0 + S * z / 11, b), out(ex, y0 + S * (z + 0.5) / 11, b), out(ex, y0 + S * (z + 0.5) / 11, a)] for z in range(11)]
                fill("Walls", _polys(bars), g, (q[0][0], 0), (q[1][0], 0))
            else:
                _put(doc, "Walls", _clip(P, page, AND), pale if i % 2 == 0 else ink)
                cx, cy = (q[0][0] + q[1][0]) / 2, out(ex, y0 + S * 0.46, (a + b) / 2)[1]
                r = abs(q[1][0] - q[0][0]) * 0.94
                D = _clip(_polys([_ell(cx, cy, r, r, n=120)]), P, AND)
                fill("Walls", D, g2, (0, cy - r), (0, cy + r))
            # ceiling
        top = [out(x0, y0, a), out(x1, y0, a), out(x1, y0, b), out(x0, y0, b)]
        if i % 2 == 0:
            fill("Walls", _polys([top]), g3, (top[3][0], 0), (top[2][0], 0))
        fl = [out(x0, y1, a), out(x1, y1, a), out(x1, y1, b), out(x0, y1, b)]
        _put(doc, "Floor", _clip(_polys([fl]), page, AND), pale)
    # the back wall and its circles, all standing on the floor line
    wall = _polys([_rect(x0, y0, x1, y1)])
    fill("Circles", wall, G[0], (0, y0), (0, y1))
    k = rng.choice([4, 5])
    r = S * 0.6
    floor = _clip(_polys([_rect(0, y1, W, H)]), page, AND)
    dep = (H - y1)
    rings = []
    for i in range(k):
        rings.append((r, None if i == rng.choice([1, 2]) else G[(i + 1) % 5]))
        r *= rng.uniform(0.62, 0.76)
    lift = rng.uniform(0.55, 0.75)
    for r, g in rings:                                            # reflections first: flat ellipses of the same colours
        half = r * math.sqrt(max(0, 1 - lift ** 2)) * 1.0
        P = _clip(_polys([_ell(W / 2, y1 + dep * 0.02, r * 0.98, dep * 0.75 * r / rings[0][0], n=130)]), floor, AND)
        if g:
            fill("Floor", P, g[::-1], (0, y1), (0, y1 + dep * 0.75 * r / rings[0][0]))
        else:
            _put(doc, "Floor", P, ink)
    for r, g in rings:
        P = _clip(_polys([_ell(W / 2, y1 - r * lift, r, r, n=170)]), wall, AND)
        if g:
            fill("Circles", P, g, (0, y1 - r * lift - r), (0, y1))
        else:
            _put(doc, "Circles", P, ink)
    seal(doc, W, H)
    title = "Pastel Gradient Circles on a Dreamy Stage with Reflections, Surreal Geometric Room in Perspective, Modern Abstract Background"
    return doc, _out("pastel_stage", "Pastel Gradient Stage", title, ["Dreamy Gradient Circles", "Surreal Geometric Room", "Pastel Circle Portal"],
                     "Circles inside circles stand on a shiny floor between mirrored, patterned walls.",
                     ["pastel", "gradient", "circles", "stage", "portal", "surreal", "perspective", "symmetry", "dreamy"], [g[0] for g in G], ink)


# ---------------------------------------------------------------- minimal city
CITY = [("Blue Sky", ["#3EC0E2", "#A8E0EE"], ["#F6E27A", "#FBA99A", "#FF86B4"], ["#F6E27A", "#FCB08E", "#FF8FA8"], ["#FFFFFF", "#FFB93C", "#C81C74", "#2A3A9A", "#8AE8F0", "#FF6A72"]),
        ("Sunset", ["#5A2A8C", "#F0608A", "#FFC08A"], ["#FFF0B0", "#FFB04A"], ["#3A1A6A", "#8A2A8C"], ["#FFE8D8", "#FF8A4A", "#2A1A5A", "#E0386A", "#FFC85A", "#6A3AB0"]),
        ("Mint Morning", ["#BDEBDD", "#F4F8DC"], ["#FF9A7A", "#FFD48A"], ["#FFE6A8", "#FFC2A0"], ["#FFFFFF", "#0E7C7B", "#F25C54", "#17405A", "#8AD4C0", "#F7B267"]),
        ("Night", ["#0E1440", "#3A2A8C", "#7A4AC0"], ["#F8F8FF", "#A8C0FF"], ["#1A2060", "#2A3AA0"], ["#E8ECFF", "#FFC85A", "#141A4A", "#FF5A8A", "#4AC8E8", "#5A5AE0"])]


def minimal_city(rng, W, H, pal=None):
    name, sky, sun, sweep, C = rng.choice(CITY)
    doc = Doc(W, H, sky[-1])
    for l in ("Sky", "City", "Water"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    base = H * rng.uniform(0.84, 0.88)
    _grad(doc, "Sky", page, (0, 0), (0, base), _ramp(sky, 40))
    fl = rng.choice((0, 1))
    X = (lambda x: x) if not fl else (lambda x: W - x)
    # two huge soft arcs sweeping in from one side
    for f, t in ((0.62, 0.45), (0.5, 0.0)):
        P = _clip(_polys([_ell(X(-W * 0.22), H * 0.3, W * f + m * 0.05, H * (f + 0.35), n=160)]), page, AND)
        _grad(doc, "Sky", P, (0, 0), (0, base), [mix(c, mix(sky[0], sky[-1], i / 29), t) for i, c in enumerate(_ramp(sweep, 30))])
    sr = m * rng.uniform(0.15, 0.2)
    sx, sy = X(W * rng.uniform(0.5, 0.6)), H * rng.uniform(0.27, 0.36)
    SUN = _polys([_ell(sx, sy, sr, sr, n=150)])
    _grad(doc, "Sky", SUN, (0, sy - sr), (0, sy + sr), _ramp(sun, 26))
    ground = _polys([_rect(0, 0, W, base)])

    def tower(P, c0, c1, glass=0.0, a=None, b=None, n=20):
        """A flat gradient shape; a glass one shows the sun through it."""
        P = _clip(P, ground, AND)
        if not P:
            return
        ys = [y / SC for p in P for _, y in p]
        a, b = a or (0, min(ys)), b or (0, max(ys))
        _grad(doc, "City", P, a, b, _ramp([c0, c1], n))
        if glass:
            _grad(doc, "City", _clip(P, SUN, AND), a, b, [mix(c, sun[len(sun) // 2], glass) for c in _ramp([c0, c1], n)])
    u = m * 0.1
    span = min(W * 0.98, m * 1.9)
    x = W / 2 - span / 2 + rng.uniform(0, u)
    kinds = ["taper", "spire", "steps", "slab", "round", "notch", "twin"]
    rng.shuffle(kinds)
    far = []
    fx = -u
    while fx < W + u:                                             # a pale far row in the colour of the air
        w = u * rng.uniform(0.7, 1.8)
        far.append(_rect(fx, base - u * rng.uniform(0.5, 2.6), fx + w, base))
        fx += w * rng.uniform(0.9, 1.3)
    tower(_union(_polys(far)), mix(sky[-1], C[4], 0.35), mix(sky[-1], C[0], 0.3))
    i = 0
    white, warm, deep, dark, cool, accent = C
    while x < W / 2 + span / 2 - u * 0.6:
        k = kinds[i % len(kinds)]
        i += 1
        w = u * rng.uniform(1.3, 2.0)
        mid = 1 - min(1, abs(x + w / 2 - W / 2) / (span / 2))
        h = (base) * (0.22 + 0.42 * mid ** 0.8) * rng.uniform(0.85, 1.15)
        t = base - h
        c = rng.choice([white, cool, accent, warm])
        if k == "taper":
            t = base - h * 1.12
            q = [(x + w * 0.24, t), (x + w * 0.76, t), (x + w, base), (x, base)]
            tower(_polys([q]), mix(cool, dark, 0.15), mix(cool, white, 0.3), 0.35)
            tower(_polys([[(x + w * 0.24, t), (x + w * 0.4, base), (x, base)]]), dark, mix(dark, cool, 0.4), 0.15)
            tower(_polys([[(x + w * 0.76, t), (x + w, base), (x + w * 0.72, base)]]), mix(cool, white, 0.45), mix(cool, white, 0.15), 0.25)
            tower(_polys([[(x + w * 0.2, t - u * 0.16), (x + w * 0.8, t - u * 0.16), (x + w * 0.74, t - u * 0.02), (x + w * 0.26, t - u * 0.02)]]), white, white)
        elif k == "spire":
            tower(_polys([_rect(x + w * 0.12, t + h * 0.2, x + w * 0.88, base)]), white, mix(white, warm, 0.18))
            tower(_polys([_rect(x + w * 0.2, t + h * 0.12, x + w * 0.8, t + h * 0.2)]), mix(white, warm, 0.35), mix(white, warm, 0.35))
            tower(_polys([[(x + w * 0.36, t + h * 0.3 + u * 0.4), (x + w * 0.64, t + h * 0.3), (x + w * 0.64, base), (x + w * 0.36, base)]]), warm, mix(warm, white, 0.5))
            tower(_polys([[(x + w * 0.47, t - h * 0.03), (x + w * 0.53, t - h * 0.03), (x + w * 0.57, t + h * 0.07), (x + w * 0.66, t + h * 0.11), (x + w * 0.34, t + h * 0.11), (x + w * 0.43, t + h * 0.07)]]), white, white)
        elif k == "steps":                                       # terraces growing wider upwards, each with a soft shade under it
            hh = h * 0.42
            n = 5
            ww = w * 1.25
            for z in range(n):
                e = ww * (0.72 + 0.28 * (n - z) / n)
                y0, y1 = base - hh * (n - z) / n, base - hh * (n - z - 1) / n
                tower(_polys([[(x, y0), (x + e, y0), (x + e - u * 0.08, y1), (x, y1)]]), mix(white, dark, 0.3 if z else 0), white)
        elif k == "slab":
            tower(_polys([_rect(x, t, x + w * 0.62, base)]), mix(cool, white, 0.55), cool, 0.2)
            tower(_polys([_rect(x + w * 0.62, t + h * 0.22, x + w, base)]), deep, mix(deep, accent, 0.5))
        elif k == "round":
            rr = w * 0.4
            q = [(x, base), (x, t + h * 0.4)] + _ell(x + rr, t + h * 0.4 + 0, rr, rr, math.pi, 1.5 * math.pi, 24) + _ell(x + w - rr, t + h * 0.4, rr, rr, 1.5 * math.pi, 2 * math.pi, 24) + [(x + w, base)]
            tower(_polys([q]), cool, mix(cool, dark, 0.35), 0.3)
            for z in range(1, 4):
                tower(_polys([_rect(x + w * (0.25 * z - 0.02), t + h * 0.52, x + w * (0.25 * z + 0.02), base)]), white, mix(cool, white, 0.4))
        elif k == "notch":
            tower(_polys([[(x, t + h * 0.18), (x + w * 0.55, t), (x + w * 0.55, base), (x, base)]]), accent, mix(accent, warm, 0.6), 0.2)
            tower(_polys([[(x + w * 0.55, t), (x + w, t + h * 0.3), (x + w, base), (x + w * 0.55, base)]]), mix(accent, dark, 0.45), mix(accent, dark, 0.2))
        else:
            for z in (0, 1):
                xx = x + z * w * 0.55
                tt = t + h * (0.1 + 0.18 * z)
                tower(_polys([_rect(xx, tt, xx + w * 0.42, base)]), white if z else warm, mix(warm, accent, 0.5 * (1 - z)))
                tower(_stripes(_polys([_rect(xx + w * 0.06, tt + u * 0.12, xx + w * 0.36, base)]), 0, u * 0.2, 0.42), mix(dark, cool, 0.25), mix(dark, cool, 0.55))
        x += w * rng.uniform(0.72, 1.02)
    # low hills and calm water
    for z, c in enumerate((mix(cool, "#2A9A5A", 0.5), accent)):
        hx = X(W * (0.02 if z == 0 else 0.98))
        tower(_polys([_ell(hx, base + u * 0.5, W * 0.3, u * 1.25, n=90)]), c, mix(c, white, 0.35))
    _grad(doc, "Water", _polys([_rect(0, base, W, H)]), (0, base), (0, H), _ramp([mix(sky[0], white, 0.5), mix(sky[0], dark, 0.12)], 16))
    wv = [_rect(sx - sr * f, base + (H - base) * p, sx + sr * f, base + (H - base) * (p + 0.07)) for p, f in ((0.12, 0.9), (0.3, 0.65), (0.5, 0.8), (0.72, 0.4))]
    _put(doc, "Water", _clip(_polys(wv), page, AND), mix(sun[len(sun) // 2], white, 0.25))
    seal(doc, W, H)
    title = f"Minimal Gradient City Skyline with Big {'Moon' if name == 'Night' else 'Sun'}, {name} Colors, Clean Geometric Towers by the Water, Modern Architecture Background"
    return doc, _out("minimal_city", "Minimal Gradient City", title, ["Minimal City Skyline", "Geometric City Sunset", "Gradient Architecture Poster"],
                     "Clean gradient towers, a huge sun showing through the glass, and calm water.",
                     ["city", "skyline", "architecture", "minimal", "buildings", "sun", "gradient", "urban", "travel poster"], C[:5], sky[-1])


# ---------------------------------------------------------------- isometric castle
CASTLE = [(("#1FB07A", "#D8E02A"), ("#7A3A9A", "#F4405E"), ("#F4405E", "#FFC824"), ("#2A56A4", "#0AACAE"), ("#061833", "#1E355E")),
          (("#FF8AB4", "#FFD8A8"), ("#5A3AC8", "#B45AE8"), ("#FF6A5A", "#FFB45A"), ("#3A9AE8", "#7AE8E0"), ("#1E1450", "#3A2A7A")),
          (("#F7D070", "#FFF0B8"), ("#C8463A", "#F28A4A"), ("#2A9D8F", "#8AD8B0"), ("#3A6A8A", "#6AB8C8"), ("#1E2F3A", "#33505A")),
          (("#8AF0C0", "#E8FFB0"), ("#E0309A", "#FF8AB0"), ("#FFA82A", "#FFF07A"), ("#5A4AF0", "#4AC0FF"), ("#0E0E3A", "#2A2A6A"))]


def iso_castle(rng, W, H, pal=None):
    A, B, Cc, D, N = rng.choice(CASTLE)
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#F6F1E6", "#EAF2FB", N[0], "#FFE9DC"])
    doc = Doc(W, H, bg)
    doc.layer("Castle")
    n = rng.choice([3, 4, 4])
    U = 6                                                       # units along one cell
    shapes = []                                                 # (polys points, gradient) in iso units, drawn later to fit

    def P(x, y, z):
        return (x - y) * 0.8660254, (x + y) * 0.5 - z

    def face(pts, g, holes=None):
        shapes.append(([P(*p) for p in pts], g))

    def box(x0, y0, z0, x1, y1, z1, top, left, right):
        face([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], left)
        face([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], right)
        face([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top)

    def arch(side, x, y, a, w, z, h, g):                         # on the left (y = const) or the right face (x = const)
        pts = [(a, z), (a, z + h - w / 2)] + [(a + w / 2 - w / 2 * math.cos(t), z + h - w / 2 + w / 2 * math.sin(t)) for t in (j / 16 * math.pi for j in range(1, 16))] + [(a + w, z + h - w / 2), (a + w, z)]
        face([(p, y, q) if side == "L" else (x, p, q) for p, q in pts], g)

    def cyl(x, y, z, r, h, g, cap):
        cx, cy = P(x, y, z)
        ex, ey = r * 1.2247, r * 0.7071
        body = _ell(cx, cy, ex, ey, 0, math.pi, 40) + _ell(cx, cy - h, ex, ey, math.pi, 0, 40)
        shapes.append((body, g))
        shapes.append((_ell(cx, cy - h, ex, ey, n=70), cap))
    # heights: high at the back, falling towards the viewer, never the same twice
    ht = {}
    for i in range(n):
        for j in range(n):
            ht[i, j] = max(1, (2 * n - 2 - i - j) * 3 + rng.choice([-2, 0, 0, 2, 3]) + 2)
    for c in [(n - 1, n - 1)] + rng.sample([(n - 1, 0), (0, n - 1), (n - 1, 1), (1, n - 1)], rng.choice([1, 2])):
        if rng.random() < 0.8:
            ht.pop(c, None)
    ht[0, 0] += rng.choice([2, 4])
    lights = [A, Cc, B, D]
    for i, j in sorted(ht, key=lambda c: (c[0] + c[1], c[0])):
        z = ht[i, j]
        x, y = i * U, j * U
        fL, fR = ht.get((i, j + 1)), ht.get((i + 1, j))
        bottom = -rng.choice([2, 3, 5, 7])
        top = rng.choice([D, A, D])
        left = rng.choice([c for c in (B, A, Cc, D) if c is not top])
        right = N if rng.random() < 0.75 else rng.choice([c for c in (B, D, A, Cc) if c not in (top, left)])
        zl, zr = (bottom if fL is None else min(z, fL)), (bottom if fR is None else min(z, fR))
        lo = min(zl, zr)
        box(x, y, lo, x + U, y + U, z, top, left, right)
        door = rng.choice([c for c in (Cc, A) if c is not left])
        if z - max(zl, 0) >= 4 and rng.random() < 0.7:
            k = rng.choice([1, 2, 3])
            w = {1: 2.4, 2: 1.5, 3: 1.1}[k]
            for q in range(k):
                arch("L", 0, y + U, x + U * (q + 0.5) / k - w / 2, w, max(zl, 0), min(z - max(zl, 0) - 0.8, {1: 4, 2: 3.2, 3: 2.8}[k]), N if left is not N else door)
        if z - max(zr, 0) >= 4 and rng.random() < 0.8:
            k = rng.choice([1, 2, 3])
            w = {1: 2.4, 2: 1.5, 3: 1.1}[k]
            for q in range(k):
                arch("R", x + U, 0, y + U * (q + 0.5) / k - w / 2, w, max(zr, 0), min(z - max(zr, 0) - 0.8, {1: 4, 2: 3.2, 3: 2.8}[k]), Cc if right is N else N)
        # a pipe out of a tall free wall
        # on the roof: stairs up to the cell behind, a tower, or small blocks
        up = [(d, ht[c]) for d, c in (("x", (i - 1, j)), ("y", (i, j - 1))) if c in ht and 2 <= ht[c] - z <= 6]
        if up and rng.random() < 0.85:
            d, zz = rng.choice(up)
            k = zz - z
            run = min(U, k * 1.1) / k
            w0, w1 = rng.choice([(0, 3.5), (1.2, 4.8), (2.5, 6)])
            st, sd = rng.choice([(A, B), (Cc, N), (A, N)]), None
            for q in range(k, 0, -1):                             # the highest step stands at the back
                a0, a1 = (k - q) * run, (k - q + 1) * run
                hh = q
                if d == "x":
                    box(x + a0, y + w0, z, x + a1, y + w1, z + hh, st[0], N if st[1] is not N else D, st[1])
                else:
                    box(x + w0, y + a0, z, x + w1, y + a1, z + hh, st[0], st[1] if st[1] is not N else B, N)
        elif (i, j) == (0, 0) or rng.random() < 0.2:
            cyl(x + U / 2, y + U / 2, z, rng.uniform(1.1, 1.7), rng.uniform(5, 9) if (i, j) == (0, 0) else rng.uniform(2, 4), D if top is not D else B, N)
        elif rng.random() < 0.5:
            s = rng.choice([1.5, 2, 2.6])
            a, b = rng.uniform(0.3, U - s - 0.3), rng.uniform(0.3, U - s - 0.3)
            box(x + a, y + b, z, x + a + s, y + b + s, z + s * rng.choice([0.7, 1, 1.6]), rng.choice([c for c in (A, Cc) if c is not top]), B, N)
    xs = [p[0] for q, _ in shapes for p in q]
    ys = [p[1] for q, _ in shapes for p in q]
    k = min(W * 0.84 / (max(xs) - min(xs)), H * 0.86 / (max(ys) - min(ys)))
    ox, oy = W / 2 - k * (max(xs) + min(xs)) / 2, H / 2 - k * (max(ys) + min(ys)) / 2
    for q, g in shapes:
        q = [(ox + k * a, oy + k * b) for a, b in q]
        if abs(pc.Area([(a, b) for a, b in q])) < 1:
            continue
        X = [a for a, _ in q]
        _grad(doc, "Castle", _polys([q]), (min(X), 0), (max(X), 0), _ramp(list(g), 18))
    seal(doc, W, H)
    title = "Isometric Gradient Castle with Stairs, Arches and a Tower, Colorful Geometric 3D Architecture, Puzzle Game Style Illustration"
    return doc, _out("iso_castle", "Isometric Gradient Castle", title, ["Isometric Stairs and Arches", "Colorful Geometric Castle", "Impossible Architecture Tower"],
                     "Blocks, stairs and arches stacked into one bright isometric castle.",
                     ["isometric", "castle", "stairs", "arches", "architecture", "3d", "building", "gradient", "maze"], [A[0], B[1], Cc[1], D[0], N[0]], bg)


# ---------------------------------------------------------------- crumbling tower
TOWER = [("#021E60", "#E2E5E4", ["#B8A0E8", "#F0A0D0", "#FFB09A", "#F4E290", "#FFFFFF", "#F4E290", "#FFB08A", "#F0A0C8", "#B8A8E8"], "#5068FF", ("#FF5A44", "#6CF07A"), ("#FF5A4A", "#6A74FF")),
         ("#2A0E3A", "#F6E9DA", ["#FF8A5A", "#FFC46A", "#FFF0B0", "#FFFFFF", "#FFD0E0", "#FF8AB8", "#C86AE8"], "#FF4F8A", ("#FFC93C", "#7A2AE0"), ("#2EC4B6", "#FF6B35")),
         ("#0A2E36", "#FFE3D0", ["#5AE0C8", "#A8F0D0", "#FFFFFF", "#FFF0A8", "#FFC06A", "#FF7A5A"], "#14A8B8", ("#FF6A5A", "#FFE08A"), ("#F4F1DE", "#E0245E")),
         ("#0E0E14", "#CFE6FF", ["#4AC8FF", "#8AE8FF", "#FFFFFF", "#D8C8FF", "#A08AFF", "#6A5AFF"], "#FF4A4A", ("#FFFFFF", "#2A5AFF"), ("#FFD21E", "#FF4A8A"))]


def dissolve_tower(rng, W, H, pal=None):
    navy, bg, glow, flat, duo1, duo2 = rng.choice(TOWER)
    doc = Doc(W, H, bg)
    for l in ("Boards", "Tower", "Front"):
        doc.layer(l)
    m = min(W, H)
    flip = rng.random() < 0.5
    ramp = _ramp(glow, 60)
    ccx = W / 2

    def F(p):
        return (2 * ccx - p[0], p[1]) if flip else p

    def quad(Q, u, v):                                           # a point on a tilted board, with a touch of perspective
        a, b, c, d = Q
        return ((a[0] * (1 - u) + b[0] * u) * (1 - v) + (d[0] * (1 - u) + c[0] * u) * v, (a[1] * (1 - u) + b[1] * u) * (1 - v) + (d[1] * (1 - u) + c[1] * u) * v)

    def board(Q, duo, nx, ny, kind, edge, layer="Front"):
        Q = [F(p) for p in Q]
        e = m * 0.016
        sh = [(x - e * (1 if flip else -1) * -1, y + e) for x, y in Q]
        from .geoart2 import _hull
        _put(doc, layer, _polys([_hull([(x + m * 0.02, y + m * 0.03) for x, y in Q + sh])]), mix(bg, navy, 0.18))
        _put(doc, layer, _polys([_hull(Q + sh)]), edge)
        i0 = 0.035
        ph = rng.uniform(0, 6)
        f1, f2 = rng.uniform(0.35, 0.6), rng.uniform(0.2, 0.5)
        cc = (rng.uniform(-0.5, 1.5) * nx, rng.uniform(-0.3, 1.3) * ny)
        if kind == "mesh":
            _put(doc, layer, _polys([[quad(Q, i0, i0), quad(Q, 1 - i0, i0), quad(Q, 1 - i0, 1 - i0), quad(Q, i0, 1 - i0)]]), duo[0])
        cells = []
        for j in range(ny):
            run = None
            for i in range(nx + 1):
                if i == nx:
                    on = False
                elif kind == "mesh":                              # stepped rings, like a coarse moire
                    d = math.hypot((i - cc[0]) * 1.0, (j - cc[1]) * 0.8)
                    on = math.sin(d * f1 * (1 + 0.5 * i / nx) + ph + 0.6 * math.sin(j * f2)) > 0
                else:                                             # a circuit of thick right-angled lines
                    a, b = min(i, nx - 1 - i), j
                    k = int(min(i + int(j / 5) % 3, (ny - 1 - j) * 0.8 + 2))
                    on = k % 3 == 0 and not (j % 9 == 0 and i % 5 > 2)
                if on and run is None:
                    run = i
                if not on and run is not None:
                    lim = lambda t: i0 + (1 - 2 * i0) * t
                    a, b, c, d = lim(run / nx), lim(i / nx), lim(j / ny), lim((j + 1) / ny)
                    cells.append([quad(Q, a, c), quad(Q, b, c), quad(Q, b, d), quad(Q, a, d)])
                    run = None
        _put(doc, layer, _union(_polys(cells)), duo[1] if kind == "mesh" else duo[0])
    cx = ccx + m * 0.2                                          # the tower's corner
    top, bot = H * 0.1, H * 0.92
    hz = H * rng.uniform(0.66, 0.74)                              # eye level
    aL, aR = m * 0.62, m * 0.36                                   # how far the two walls run

    def T(side, u, y):                                           # wall coordinates -> page, lines meeting at eye level
        k = 1 / (1 + u * (0.42 if side < 0 else 0.55))
        x = cx + side * (aL if side < 0 else aR) * u * (1.42 if side < 0 else 1.55) * k
        return F((x, hz + (y - hz) * k))
    # boards behind and beside
    board([(cx + m * 0.02, H * 0.2), (cx + m * 0.47, H * 0.12), (cx + m * 0.43, H * 0.88), (cx + m * 0.02, H * 0.84)], (mix(navy, flat, 0.18), mix(navy, flat, 0.18)), 12, 26, "circuit", navy, "Boards")
    body = [T(-1, 1, top), T(-1, 0, top), T(1, 0.0, top), T(1, 1, top), T(1, 1, bot), T(1, 0, bot), T(-1, 0, bot), T(-1, 1, bot)]
    lowt = top + (bot - top) * 0.34
    solid = [T(-1, 1, lowt), T(-1, 0, lowt), T(1, 1, lowt), T(1, 1, bot), T(1, 0, bot), T(-1, 1, bot)]
    _put(doc, "Tower", _polys([[T(-1, 1, bot), T(-1, 1, lowt), T(-1, 0, top * 1.35), T(1, 1, lowt), T(1, 1, bot), T(1, 0, bot)]]), navy)
    rows = rng.choice([13, 15, 17])
    for r in range(rows):
        f = r / (rows - 1)
        y0 = top + (bot - top) * r / rows
        rh = (bot - top) / rows
        loose = max(0, 1 - f / 0.62)                              # how far the wall has fallen apart at this height
        for side, cn in ((-1, 16), (1, 13)):
            for c in range(cn - 1, -1, -1):
                u0, u1 = c / cn, (c + 1) / cn
                far = (c + 0.5) / cn
                lo = max(0, loose * (0.35 + 1.05 * far))
                if rng.random() < lo * 0.5 * (1 if c else 0):
                    continue
                sz = max(0.2, 1 - lo * rng.uniform(0.35, 0.85)) if c else 1
                gx, gy = 0.08, 0.3 * (1 - lo * 0.4)
                w, h = (u1 - u0) * (1 - gx) * sz, rh * (1 - gy) * sz
                uc, yc = (u0 + u1) / 2 + rng.uniform(-1, 1) * lo * 0.03, y0 + rh * 0.45 + rng.uniform(-1, 1) * lo * rh * 0.5
                q = [T(side, uc - w / 2, yc - h / 2), T(side, uc + w / 2, yc - h / 2), T(side, uc + w / 2, yc + h / 2), T(side, uc - w / 2, yc + h / 2)]
                col = ramp[min(59, max(0, int((f + 0.1 * math.sin(far * 7 + side)) * 59)))]
                d = rh * 0.16 * (1 if yc < hz else -1)             # seen from eye level: undersides above, tops below
                col = col if side < 0 else mix(col, navy, 0.1)
                e = 2 if d > 0 else 0
                p0, p1 = (q[3], q[2]) if d > 0 else (q[0], q[1])
                inw = -side * rh * 0.12 * (-1 if flip else 1)
                _put(doc, "Tower", _polys([[p0, p1, (p1[0] + inw, p1[1] + d), (p0[0] + inw, p0[1] + d)]]), mix(col, navy, 0.62))
                _put(doc, "Tower", _polys([q]), col)
    # boards leaning in front
    big = [(ccx - m * 0.4, H * 0.17), (ccx - m * rng.uniform(0.0, 0.08), H * 0.05), (ccx - m * rng.uniform(0.06, 0.14), H * 0.9), (ccx - m * 0.52, H * 0.9)]
    board(big, (flat, flat), rng.choice([12, 15]), rng.choice([24, 30]), "circuit", navy)
    u0 = rng.uniform(0.2, 0.42)
    board([quad(big, u0, 0.03), quad(big, u0 + 0.32, 0.03), quad(big, u0 + 0.32, 0.9), quad(big, u0, 0.9)], duo1, 14, 58, "mesh", navy)
    dx, dy = rng.uniform(-0.05, 0.04) * m, rng.choice([0, 0, 0.42]) * H
    board([(ccx - m * 0.53 + dx, H * 0.08 + dy), (ccx - m * 0.26 + dx, H * 0.12 + dy), (ccx - m * 0.31 + dx, H * 0.38 + dy), (ccx - m * 0.57 + dx, H * 0.42 + dy)], duo2, 14, 14, "mesh", navy)
    seal(doc, W, H)
    title = "Corner Tower of Blocks Dissolving into the Sky with Tilted Pixel Pattern Boards, Digital Architecture, Futuristic Geometric Abstract Background"
    return doc, _out("dissolve_tower", "Dissolving Block Tower", title, ["Crumbling Digital Tower", "Exploding Block Building", "Pixel Pattern Architecture"],
                     "A tower of glowing blocks comes apart towards the top, behind boards of pixel patterns.",
                     ["architecture", "blocks", "3d", "pixel", "digital", "tower", "futuristic", "perspective", "collage"], glow[:3] + [flat, navy], bg)


STYLES = {"morph_tunnel": "Morphing ring tunnel", "strip_discs": "Interleaved color discs", "color_plaid": "Woven color plaid", "band_tiles": "Curved color band tiles",
          "blob_panels": "Bold blob panels", "pastel_stage": "Pastel gradient stage", "minimal_city": "Minimal gradient city", "iso_castle": "Isometric gradient castle",
          "dissolve_tower": "Dissolving block tower"}
GENERATORS = {k: globals()[k] for k in STYLES}
