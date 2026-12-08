"""Seamless pattern generators.

A tile of size T is built with wrap-around copies of any motif that crosses a
tile edge, then repeated an integer number of times across the artboard, so
the whole artboard is itself a seamless repeat.
"""
import math

from .palettes import color_name
from .core import (Doc, Shape, Path, polygon, rect, circle, ellipse, star, regular_polygon,
                   smooth_open, smooth_closed, arc, shade, mix)
from .params import get, S, cells, count, spacing, var, rot

STYLES = {
    "scatter": "Scattered motifs",
    "floral": "Simple florals",
    "polka": "Polka dots",
    "chevron": "Chevron zigzag",
    "scales": "Fish scales",
    "waves": "Wave lines",
    "hexagon": "Honeycomb hexagons",
    "terrazzo": "Terrazzo",
    "triangles": "Triangle grid",
    "gingham": "Gingham check",
    "plaid": "Plaid / tartan",
    "stripes": "Stripes",
    "seigaiha": "Seigaiha waves",
    "circuit": "Circuit board (tech)",
    "memphis": "Memphis shapes",
    "boho": "Boho shapes",
    "argyle": "Argyle",
    "animals": "Cute animals",
    "d_food": "Food doodles",
    "d_sweets": "Sweets and desserts",
    "d_fruit": "Fruit slices",
    "d_coffee": "Coffee",
    "d_school": "School supplies",
    "d_sports": "Sports balls",
    "d_fitness": "Gym and fitness",
    "d_travel": "Travel doodles",
    "d_beauty": "Makeup and cosmetics",
    "d_tools": "Tools",
    "d_gaming": "Video game doodles",
    "d_music": "Music instruments",
    "d_kawaii": "Kawaii characters",
    "d_hearts": "Doodle hearts",
}


# ---------------------------------------------------------------- motifs (centered at 0,0, size ~1)

def m_star(rot):
    return [("fill", star(0, 0, 0.55, 0.24, 5, -math.pi / 2 + rot))], "stars"


def m_heart(rot):
    p = Path().M(0, 0.45)
    p.C(-0.1, 0.38, -0.55, 0.1, -0.55, -0.15).C(-0.55, -0.38, -0.38, -0.5, -0.22, -0.5)
    p.C(-0.1, -0.5, -0.02, -0.43, 0, -0.32).C(0.02, -0.43, 0.1, -0.5, 0.22, -0.5)
    p.C(0.38, -0.5, 0.55, -0.38, 0.55, -0.15).C(0.55, 0.1, 0.1, 0.38, 0, 0.45).Z()
    return [("fill", p.rotate(rot, 0, 0))], "hearts"


def m_leaf(rot):
    p = Path().M(0, -0.55).C(0.32, -0.3, 0.32, 0.25, 0, 0.55).C(-0.32, 0.25, -0.32, -0.3, 0, -0.55).Z()
    vein = polygon([(0, -0.35), (0, 0.42)], closed=False)
    return [("fill", p.rotate(rot, 0, 0)), ("vein", vein.rotate(rot, 0, 0))], "leaves"


def m_sparkle(rot):
    p = Path().M(0, -0.55)
    for k in range(4):
        a = -math.pi / 2 + k * math.pi / 2
        b = a + math.pi / 2
        p.C(0.08 * math.cos(a + 0.6), 0.08 * math.sin(a + 0.6), 0.08 * math.cos(b - 0.6), 0.08 * math.sin(b - 0.6),
            0.55 * math.cos(b), 0.55 * math.sin(b))
    return [("fill", p.Z().rotate(rot, 0, 0))], "sparkles"


def m_dot(rot):
    return [("fill", circle(0, 0, 0.3))], "dots"


def m_tri(rot):
    return [("fill", regular_polygon(0, 0, 0.45, 3, rot))], "triangles"


def m_plus(rot):
    a = 0.4
    return [("line", polygon([(-a, 0), (a, 0)], closed=False).rotate(rot, 0, 0)),
            ("line", polygon([(0, -a), (0, a)], closed=False).rotate(rot, 0, 0))], "crosses"


def m_squiggle(rot):
    pts = [(-0.5 + i * 0.2, 0.15 if i % 2 else -0.15) for i in range(6)]
    return [("line", smooth_open(pts).rotate(rot, 0, 0))], "squiggles"


def m_drop(rot):
    p = Path().M(0, -0.55).C(0.05, -0.45, 0.4, -0.05, 0.4, 0.18).C(0.4, 0.42, 0.22, 0.55, 0, 0.55)
    p.C(-0.22, 0.55, -0.4, 0.42, -0.4, 0.18).C(-0.4, -0.05, -0.05, -0.45, 0, -0.55).Z()
    return [("fill", p.rotate(rot, 0, 0))], "raindrops"


def m_flower(rot):
    out = []
    n = 5
    for k in range(n):
        a = rot + k * math.tau / n
        out.append(("fill", ellipse(0.26 * math.cos(a), 0.26 * math.sin(a), 0.22, 0.16, a)))
    out.append(("center", circle(0, 0, 0.13)))
    return out, "flowers"


def m_daisy(rot):
    out = []
    n = 10
    for k in range(n):
        a = rot + k * math.tau / n
        out.append(("fill", ellipse(0.3 * math.cos(a), 0.3 * math.sin(a), 0.22, 0.07, a)))
    out.append(("center", circle(0, 0, 0.12)))
    return out, "daisies"


def m_tulip(rot):
    p = Path().M(-0.25, -0.35).L(-0.12, -0.2).L(0, -0.4).L(0.12, -0.2).L(0.25, -0.35)
    p.C(0.3, -0.05, 0.18, 0.08, 0, 0.08).C(-0.18, 0.08, -0.3, -0.05, -0.25, -0.35).Z()
    stem = polygon([(0, 0.08), (0, 0.5)], closed=False)
    leaf = Path().M(0, 0.4).C(0.12, 0.2, 0.28, 0.18, 0.32, 0.22).C(0.25, 0.35, 0.12, 0.42, 0, 0.4).Z()
    return [("fill", p.rotate(rot * 0.2, 0, 0)), ("stemline", stem.rotate(rot * 0.2, 0, 0)),
            ("leaf", leaf.rotate(rot * 0.2, 0, 0))], "tulips"


SCATTER_SETS = [
    ("stars and dots", [m_star, m_dot, m_sparkle]),
    ("hearts", [m_heart, m_dot, m_sparkle]),
    ("geometric confetti", [m_tri, m_plus, m_dot, m_squiggle]),
    ("raindrops", [m_drop, m_dot]),
    ("leaves", [m_leaf, m_dot]),
    ("sparkles", [m_sparkle, m_star, m_dot]),
]
FLORAL_SETS = [
    ("ditsy flowers", [m_flower, m_leaf, m_dot]),
    ("daisies", [m_daisy, m_leaf]),
    ("tulips", [m_tulip, m_dot, m_flower]),
]


# ---------------------------------------------------------------- tiling helpers

def _wrap(shapes, T):
    """Add copies shifted by +/-T for shapes that cross tile edges."""
    out = []
    for sh in shapes:
        x0, y0, x1, y1 = sh.bbox()
        xs = [0] + ([T] if x0 < 0 else []) + ([-T] if x1 > T else [])
        ys = [0] + ([T] if y0 < 0 else []) + ([-T] if y1 > T else [])
        for dx in xs:
            for dy in ys:
                out.append(sh if dx == dy == 0 else sh.moved(dx, dy))
    return out


def _repeat(doc, layer, tile_shapes, T, reps_x, reps_y):
    for j in range(reps_y):
        for i in range(reps_x):
            for sh in tile_shapes:
                doc.add(layer, sh.moved(i * T, j * T))


def _poisson_torus(rng, T, mind, max_pts):
    """Random points on a torus (wrapping tile) at least `mind` apart, using a grid for speed."""
    cell = max(mind / 1.4142, T / 400)
    n = max(1, int(T / cell))
    cell = T / n
    grid = {}
    pts = []
    tries = 0
    reach = int(math.ceil(mind / cell))
    while len(pts) < max_pts and tries < max_pts * 60:
        tries += 1
        x, y = rng.uniform(0, T), rng.uniform(0, T)
        gx, gy = int(x / cell) % n, int(y / cell) % n
        ok = True
        for dx in range(-reach, reach + 1):
            for dy in range(-reach, reach + 1):
                for (px, py) in grid.get(((gx + dx) % n, (gy + dy) % n), ()):
                    ddx = min(abs(x - px), T - abs(x - px))
                    ddy = min(abs(y - py), T - abs(y - py))
                    if ddx * ddx + ddy * ddy < mind * mind:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            pts.append((x, y))
            grid.setdefault((gx, gy), []).append((x, y))
    return pts

def _info(style, subject, motifs, tags, colors, bg, reps):
    return {"kind": "pattern", "style": style, "subject": subject, "motifs": motifs, "tags": tags,
            "colors": colors, "bg": bg, "size_class": "design_elements", "repeats": reps}


def _setup(rng, W, H):
    reps = rng.choice([2, 3, 3, 4])
    if get().repeats:
        reps = max(1, min(8, int(get().repeats)))
    T = min(W, H) / reps
    return T, int(round(W / T)), int(round(H / T)), reps


# ---------------------------------------------------------------- generators

def _scatter(rng, W, H, pal, sets, style):
    from .seasons import SEASONS, context, paint
    T, rx, ry, reps = _setup(rng, W, H)
    season = getattr(pal, "season", None)
    if season:
        name, motifs = SEASONS[season]["label"].lower(), SEASONS[season]["motifs"]
    else:
        name, motifs = rng.choice(sets)
    cols = pal.colors[:]
    rng.shuffle(cols)
    ctx = context(pal, rng)
    size = S(T * rng.uniform(0.08, 0.12) if season else T * rng.uniform(0.07, 0.11))
    pts = _poisson_torus(rng, T, spacing(size * rng.uniform(1.5, 1.9)), count(400, 10, 2000))
    tile, kinds = [], []
    for k, (x, y) in enumerate(pts):
        fn = motifs[0] if rng.random() < 0.45 else rng.choice(motifs)
        small = fn.__name__ in ("m_dot", "mo_dot")
        s = size * (rng.uniform(0.85, 1.2) if not small else rng.uniform(0.4, 0.7))
        upright = style == "floral" or season
        parts, kind = fn(rot(rng, -0.6, 0.6) if upright else rot(rng, 0, math.tau))
        if kind not in kinds and not small:
            kinds.append(kind)
        col = cols[k % len(cols)]
        if col == ctx["leaf"] and len(cols) > 1:
            col = cols[(k + 1) % len(cols)]
        accent = next((c for c in cols if c not in (col, ctx["leaf"])), cols[0])
        tile.extend(paint(parts, s, x, y, col, accent, ctx))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Motifs", _wrap(tile, T), T, rx, ry)
    subj = SEASONS[season]["label"] if season else name.title()
    return doc, _info(style, subj, kinds + ([name] if (name not in kinds and not season) else []),
                      ["cute", "scattered", "hand drawn style" if style == "floral" else "decorative", "ditsy" if style == "floral" else "playful"],
                      cols, pal.bg, reps)


def scatter(rng, W, H, pal):
    return _scatter(rng, W, H, pal, SCATTER_SETS, "scatter")


def floral(rng, W, H, pal):
    return _scatter(rng, W, H, pal, FLORAL_SETS, "floral")


def polka(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([4, 5, 6, 8]), 1, 40)
    step = T / n
    c1, c2 = pal.pick(rng, 2)
    r1 = step * rng.uniform(0.16, 0.26)
    two = rng.random() < 0.5
    tile = []
    for j in range(n):
        for i in range(n):
            tile.append(Shape(circle(i * step + step / 2, j * step + step / 2, r1), fill=c1))
            if two:
                tile.append(Shape(circle(i * step, j * step, r1 * 0.5), fill=c2))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Dots", _wrap(tile, T), T, rx, ry)
    return doc, _info("polka", "Polka Dot", ["polka dots", "dots", "spots", "circles", "dotted"],
                      ["classic", "retro", "simple", "minimal"], [c1, c2] if two else [c1], pal.bg, reps)


def chevron(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    nz = cells(rng.choice([3, 4, 5]), 1, 30)          # zigzag periods across tile
    nb = 2 * cells(rng.choice([2, 3, 4]), 1, 20)          # bands down tile (even)
    pw = T / nz
    bh = T / nb
    amp = bh * min(1.6, var(rng.uniform(0.5, 0.9)))
    cols = pal.pick(rng, 2) + [pal.bg]
    tile = []
    for b in range(nb):
        if b % 2:
            continue
        y = b * bh
        top = []
        for k in range(nz * 2 + 1):
            top.append((k * pw / 2, y + (0 if k % 2 == 0 else amp)))
        bot = [(x, yy + bh) for x, yy in reversed(top)]
        p = polygon(top + bot)
        tile.append(Shape(p, fill=cols[(b // 2) % 2]))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Chevrons", _wrap(tile, T), T, rx, ry)
    return doc, _info("chevron", "Chevron Zigzag", ["chevron", "zigzag", "stripes", "herringbone"],
                      ["geometric", "classic", "lines", "nordic"], cols[:2], pal.bg, reps)


def scales(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([4, 5, 6]), 1, 30)
    d = T / n
    r = d / 2
    cols = pal.colors[:]
    rng.shuffle(cols)
    inner = rng.random() < 0.6
    rows = n * 2
    grid = [[rng.choice(cols) for _ in range(rows)] for _ in range(n)]
    doc = Doc(W, H, pal.bg)
    # scales overlap in draw order, so build the whole artboard row by row instead of wrapping
    big = []
    for j in range(-1, int(H / r) + 2):
        y = j * r
        off = r if j % 2 else 0
        for i in range(-1, int(W / d) + 2):
            cx = i * d + off
            k = (i % n, j % rows)
            col = grid[k[0]][k[1]]
            big.append(Shape(arc(cx, y, r, 0, math.pi).Z(), fill=col, stroke=pal.bg, width=d * 0.03))
            if inner:
                big.append(Shape(arc(cx, y, r * 0.55, 0, math.pi).Z(), fill=shade(col, 0.25)))
    for s in big:
        doc.add("Scales", s)
    return doc, _info("scales", "Fish Scale", ["fish scales", "mermaid scales", "scallop", "semicircles", "japanese wave"],
                      ["geometric", "asian style", "seigaiha", "ornamental"], cols, pal.bg, reps)


def wave_lines(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    nrows = cells(rng.choice([6, 8, 10]), 2, 60)
    nper = rng.choice([2, 3, 4])
    gap = T / nrows
    amp = gap * min(0.8, var(rng.uniform(0.2, 0.4)))
    cols = pal.pick(rng, 2)
    lw = gap * rng.uniform(0.12, 0.25)
    tile = []
    for j in range(nrows):
        y0 = j * gap + gap / 2
        pts = []
        steps = nper * 8
        for k in range(steps + 1):
            x = T * k / steps
            pts.append((x, y0 + amp * math.sin(math.tau * nper * x / T)))
        tile.append(Shape(smooth_open(pts), stroke=cols[j % 2], width=lw, cap="butt"))
    doc = Doc(W, H, pal.bg)
    # lines end exactly at the tile edge, so repeat without wrap copies
    _repeat(doc, "Waves", tile, T, rx, ry)
    return doc, _info("waves", "Wavy Lines", ["wavy lines", "waves", "stripes", "curves", "ripples"],
                      ["minimal", "sea", "water", "linear"], cols, pal.bg, reps)


def hexagon(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([3, 4, 5]), 1, 30)
    w = T / n                      # hex width (flat-to-flat horizontally, pointy top)
    R = w / math.sqrt(3)
    vstep = 1.5 * R
    # vertical period must fit: use 2 rows per period; choose rows so 2*vstep*m ~ T -> adjust by scaling y
    m = max(1, int(round(T / (2 * vstep))))
    sy = T / (2 * vstep * m)
    cols = pal.colors[:]
    fill = rng.random() < 0.5
    line_col = rng.choice(cols)
    lw = w * 0.06
    tile = []
    for j in range(2 * m):
        for i in range(n):
            cx = i * w + (w / 2 if j % 2 else 0)
            cy = j * vstep * sy
            p = regular_polygon(cx, cy, R * (0.9 if fill else 1.0), 6).scale(1, cx, cy, sy)
            if fill:
                tile.append(Shape(p, fill=rng.choice(cols)))
            else:
                tile.append(Shape(p, stroke=line_col, width=lw))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Hexagons", _wrap(tile, T), T, rx, ry)
    return doc, _info("hexagon", "Honeycomb Hexagon", ["hexagons", "honeycomb", "hexagonal grid", "cells", "bee"],
                      ["geometric", "modern", "structure", "mosaic"], cols, pal.bg, reps)


def terrazzo(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    cols = pal.colors[:]
    size = S(T * rng.uniform(0.035, 0.06))
    pts = _poisson_torus(rng, T, spacing(size * 1.2), count(900, 10, 4000))
    tile = []
    for (x, y) in pts:
        s = size * rng.uniform(0.25, 1.0)
        k = rng.randint(4, 7)
        poly = []
        off = rng.uniform(0, math.tau)
        for i in range(k):
            a = off + math.tau * i / k + rng.uniform(-0.3, 0.3)
            rr = s * rng.uniform(0.5, 1.0)
            poly.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        tile.append(Shape(polygon(poly), fill=rng.choice(cols)))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Chips", _wrap(tile, T), T, rx, ry)
    return doc, _info("terrazzo", "Terrazzo", ["terrazzo", "stone chips", "marble chips", "speckles", "mosaic"],
                      ["italian", "floor", "texture", "interior"], cols, pal.bg, reps)


def triangles(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([4, 6, 8]), 1, 40)
    w = T / n
    h = T / n
    cols = pal.colors[:]
    tile = []
    for j in range(n):
        for i in range(n):
            x, y = i * w, j * h
            if rng.random() < 0.5:
                a = [(x, y), (x + w, y), (x, y + h)]
                b = [(x + w, y), (x + w, y + h), (x, y + h)]
            else:
                a = [(x, y), (x + w, y), (x + w, y + h)]
                b = [(x, y), (x + w, y + h), (x, y + h)]
            for tri in (a, b):
                c = rng.choice(cols + [pal.bg])
                tile.append(Shape(polygon(tri), fill=c, stroke=c, width=1.0))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Triangles", tile, T, rx, ry)
    return doc, _info("triangles", "Triangle Mosaic", ["triangles", "triangle grid", "mosaic", "tiles", "quilt"],
                      ["geometric", "scandinavian", "modern", "harlequin"], cols, pal.bg, reps)


def gingham(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    k = cells(rng.choice([4, 5, 6, 8]), 1, 40)
    m = 2 * k
    c = T / m
    base = rng.choice(pal.colors)
    mid = mix(base, pal.bg, 0.5)
    tile = []
    for j in range(m):
        for i in range(m):
            oi, oj = i % 2, j % 2
            if oi and oj:
                col = base
            elif oi or oj:
                col = mid
            else:
                continue
            tile.append(Shape(rect(i * c, j * c, c, c), fill=col, stroke=col, width=1.0))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Checks", tile, T, rx, ry)
    return doc, _info("gingham", "Gingham Check", ["gingham", "checkered", "check", "picnic", "tablecloth"],
                      ["plaid", "classic", "country", "vichy"], [base, mid], pal.bg, reps)


def plaid(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    cols = pal.colors[:] + [pal.bg]
    units = []
    for _ in range(rng.randint(5, 9)):
        units.append((rng.choice([1, 1, 2, 3, 4, 6]), rng.choice(cols)))
    total = sum(u for u, _ in units)
    seq, x = [], 0.0
    for u, col in units:
        w = T * u / total
        seq.append((x, w, col))
        x += w
    tile = []
    for (y0, h, ch) in seq:
        for (x0, w, cv) in seq:
            col = mix(cv, ch, 0.5)
            tile.append(Shape(rect(x0, y0, w, h), fill=col, stroke=col, width=1.0))
    if rng.random() < 0.7:   # thin over-check lines
        lc = rng.choice(pal.colors)
        pos = rng.uniform(0.1, 0.9) * T
        lw = T * 0.008
        tile.append(Shape(rect(pos, 0, lw, T), fill=lc))
        tile.append(Shape(rect(0, pos, T, lw), fill=lc))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Plaid", tile, T, rx, ry)
    return doc, _info("plaid", "Plaid Tartan", ["plaid", "tartan", "check", "flannel", "scottish"],
                      ["checkered", "autumn", "classic", "textile"], pal.colors, pal.bg, reps)


def stripes(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    k = cells(rng.choice([4, 6, 8, 10]), 1, 60)
    period = T / k
    cols = pal.pick(rng, rng.choice([1, 2, 3]))
    w = period * rng.uniform(0.3, 0.6)
    diag = rng.random() < 0.5
    doc = Doc(W, H, pal.bg)
    i = 0
    if diag:
        c = -H
        while c < W + period:
            doc.add("Stripes", Shape(polygon([(c, 0), (c + w, 0), (c + w + H, H), (c + H, H)]), fill=cols[i % len(cols)]))
            c += period
            i += 1
    else:
        x = 0.0
        while x < W - 1e-6:
            doc.add("Stripes", Shape(rect(x, 0, w, H), fill=cols[i % len(cols)]))
            x += period
            i += 1
    return doc, _info("stripes", "Diagonal Stripe" if diag else "Vertical Stripe", ["stripes", "striped", "lines", "pinstripe" if w < period * 0.4 else "awning stripes"],
                      ["simple", "classic", "minimal", "geometric"], cols, pal.bg, reps)


def seigaiha(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([2, 2, 3]), 1, 30)
    d = T / n
    r = d / 2
    c1, c2 = pal.pick(rng, 2)
    rings = rng.choice([3, 4, 5])
    doc = Doc(W, H, pal.bg)
    step = r / 2                       # 4n rows per tile keeps the repeat exact
    for j in range(-2, int(H / step) + 4):
        y = j * step
        off = r if j % 2 else 0
        for i in range(-1, int(W / d) + 2):
            cx = i * d + off
            for k in range(rings):
                rr = r * (1 - k / rings)
                doc.add("Waves", Shape(circle(cx, y, rr), fill=c1 if k % 2 == 0 else c2, stroke=pal.bg, width=d * 0.02))
    return doc, _info("seigaiha", "Seigaiha Wave", ["seigaiha", "japanese waves", "wave pattern", "scales", "concentric circles"],
                      ["asian style", "traditional", "oriental", "geometric"], [c1, c2], pal.bg, reps)


def circuit(rng, W, H, pal):
    from .tech import circuit_shapes, _dark_bg, _bright
    T, rx, ry, reps = _setup(rng, W, H)
    bg = _dark_bg(pal) if rng.random() < 0.7 else pal.bg
    ink, accent = _bright(pal, bg, 2)
    g = T / cells(rng.choice([18, 22, 26]), 6, 80)
    tile = circuit_shapes(rng, T, T, ink, accent, bg, g=g, traces=count(int((T / g) ** 2 / 16), 3, 800))
    doc = Doc(W, H, bg)
    _repeat(doc, "Circuit", tile, T, rx, ry)
    return doc, _info("circuit", "Circuit Board", ["circuit board", "electronic circuit", "pcb", "microchip", "traces"],
                      ["technology", "digital", "electronics", "hi tech"], [ink, accent], bg, reps)


def memphis(rng, W, H, pal):
    from .backgrounds import _memphis_item
    T, rx, ry, reps = _setup(rng, W, H)
    ink = pal.ink()
    s0 = S(T * rng.uniform(0.05, 0.08))
    shadow, outline = rng.random() < 0.35, rng.random() < 0.3
    pts = _poisson_torus(rng, T, spacing(s0 * 2.6), count(300, 5, 1500))
    tile, kinds = [], set()
    for (x, y) in pts:
        shapes, kind = _memphis_item(rng, x, y, s0 * rng.uniform(0.7, 1.2), rng.choice(pal.colors), ink, pal.bg, shadow, outline)
        kinds.add(kind)
        tile += shapes
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Shapes", _wrap(tile, T), T, rx, ry)
    return doc, _info("memphis", "Memphis Geometric", ["memphis", "geometric shapes"] + sorted(kinds)[:4],
                      ["80s", "90s", "retro", "playful"], pal.colors, pal.bg, reps)


def boho(rng, W, H, pal):
    from .backgrounds import _leaf_shape
    T, rx, ry, reps = _setup(rng, W, H)
    s0 = S(T * rng.uniform(0.06, 0.09))
    pts = _poisson_torus(rng, T, spacing(s0 * 2.2), count(300, 5, 1500))
    tile = []
    cols = pal.colors[:]
    for (x, y) in pts:
        col = rng.choice(cols)
        k = rng.choice(["arch", "leaf", "dot", "half", "blob", "sun"])
        s = s0 * rng.uniform(0.7, 1.2)
        if k == "arch":
            for i in range(3):
                tile.append(Shape(arc(x, y + s * 0.4, s * (1 - i * 0.28), math.pi, math.tau).Z(), fill=cols[(cols.index(col) + i) % len(cols)]))
        elif k == "leaf":
            tile.append(Shape(_leaf_shape(x, y, s * 1.6, rot(rng, -0.8, 0.8)), fill=col))
        elif k == "dot":
            tile.append(Shape(circle(x, y, s * 0.3), fill=col))
        elif k == "half":
            a0 = rot(rng, 0, math.tau)
            tile.append(Shape(arc(x, y, s * 0.7, a0, a0 + math.pi).Z(), fill=col))
        elif k == "blob":
            from .core import blob
            tile.append(Shape(blob(rng, x, y, s * 0.6, n=7, wobble=min(0.5, var(0.25))), fill=col))
        else:
            tile.append(Shape(circle(x, y, s * 0.35), fill=col))
            for j in range(8):
                a = j * math.tau / 8
                tile.append(Shape(polygon([(x + s * 0.5 * math.cos(a), y + s * 0.5 * math.sin(a)),
                                           (x + s * 0.75 * math.cos(a), y + s * 0.75 * math.sin(a))], closed=False), stroke=col, width=s * 0.08))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Shapes", _wrap(tile, T), T, rx, ry)
    return doc, _info("boho", "Boho Abstract Shapes", ["boho", "abstract shapes", "arches", "leaves", "suns"],
                      ["mid century", "earthy", "minimalist", "aesthetic"], cols, pal.bg, reps)


def argyle(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([2, 3, 4]), 1, 20)
    w = T / n
    h = w * 1.0
    c1, c2, c3 = pal.pick(rng, 3)
    tile = []
    for j in range(n):
        for i in range(n):
            cx, cy = (i + 0.5) * w, (j + 0.5) * h
            col = c1 if (i + j) % 2 == 0 else c2
            tile.append(Shape(polygon([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]), fill=col))
    lw = w * 0.025
    dash = w * 0.08
    for k in range(-n, n + 1):          # dashed diagonals through the diamond corners
        for sgn in (1, -1):
            x0 = k * w
            L = math.hypot(T, T)
            steps = int(L / dash / 2)
            for d in range(steps):
                t0, t1 = (2 * d) * dash / L, (2 * d + 1) * dash / L
                xa, ya = x0 + sgn * t0 * T, t0 * T
                xb, yb = x0 + sgn * t1 * T, t1 * T
                if -w < xa < T + w:
                    tile.append(Shape(polygon([(xa, ya), (xb, yb)], closed=False), stroke=c3, width=lw, cap="butt"))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Argyle", _wrap(tile, T), T, rx, ry)
    return doc, _info("argyle", "Argyle Diamond", ["argyle", "diamonds", "rhombus", "knit", "sweater"],
                      ["classic", "preppy", "plaid", "textile"], [c1, c2, c3], pal.bg, reps)


def animals(rng, W, H, pal):
    from .animals import ANIMALS
    from .seasons import context, paint
    T, rx, ry, reps = _setup(rng, W, H)
    pick = rng.sample(ANIMALS, rng.randint(3, 5))
    ctx = context(pal, rng)
    cols = pal.colors[:]
    size = S(T * rng.uniform(0.16, 0.22))
    pts = _poisson_torus(rng, T, spacing(size * 1.3), count(200, 3, 1000))
    tile, kinds = [], []
    for k, (x, y) in enumerate(pts):
        fn = pick[k % len(pick)]
        parts, kind = fn(0)
        if kind not in kinds:
            kinds.append(kind)
        col = cols[k % len(cols)]
        accent = next((c for c in cols if c != col), col)
        from .core import mix
        tile += paint([(r, pp.rotate(rot(rng, -0.25, 0.25), 0, 0)) for r, pp in parts], size, x, y, col, mix(accent, "#FF8FA3", 0.5), ctx)
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Animals", _wrap(tile, T), T, rx, ry)
    return doc, _info("animals", "Animal Faces", kinds + ["animals", "cute animals", "kawaii"],
                      ["kids", "baby", "nursery", "childish", "cartoon style"], cols, pal.bg, reps)


# ---------------------------------------------------------------- doodle-genre patterns

def _doodle_themes():
    """name -> (draw(doc, rng, x, y, s), subject, motifs, tags, backgrounds). s = item size."""
    from . import food, school, sports, travel, beauty, tools, gaming, music, kawaii, retro
    import random as _r
    def any_of(fns, col_list=None):
        def draw(doc, rng, x, y, s):
            f = rng.choice(fns)
            a = rng.uniform(-0.6, 0.6)
            if col_list is None:
                f(doc, rng, x, y, s, a)
            else:
                f(doc, x, y, s, a, rng.choice(col_list))
        return draw
    def school_draw(doc, rng, x, y, s):
        rng.choice(school.ITEMS)(doc, rng, x, y, s, rng.uniform(-math.pi, math.pi), rng.choice(school.BRIGHT))
    def balls(doc, rng, x, y, s):
        rng.choice(sports.BALLS)(doc, x, y, s * 0.42, rng.uniform(0, math.tau))
    def gaming_draw(doc, rng, x, y, s):
        if rng.random() < 0.35:
            gaming.sprite(doc, rng.choice(list(gaming.SPRITES)), x, y, s * 0.07)
        else:
            rng.choice(gaming.PADS)(doc, x, y, s, rng.uniform(-0.5, 0.5), rng.choice(gaming.NEON))
    def music_draw(doc, rng, x, y, s):
        f = rng.choice([music._guitar, music._headphones, music._mic, music._keys, None])
        if f:
            f(doc, x, y, s, rng.uniform(-0.6, 0.6), rng.choice(["#FF7043", "#26A69A", "#FFCA28", "#7E57C2", "#EC407A"]))
        else:
            music._note(doc, x, y, s * 0.15, rng.choice(["#37474F", "#7E57C2"]), rng.choice([0, 1]))
    def kawaii_draw(doc, rng, x, y, s):
        kind, col, emo = rng.choice(kawaii.KINDS), rng.choice(kawaii.PASTEL), rng.choice(kawaii.EMOTIONS)
        def d(dd):
            fx, fy, fs = kawaii.body(dd, "Characters", kind, x, y, s * 0.8, col)
            kawaii.face(dd, "Characters", fx, fy, fs, emo, col)
        kawaii._sticker(doc, "Characters", d, s * 0.03)
    def hearts_draw(doc, rng, x, y, s):
        col = rng.choice(["#E63946", "#FF4D6D", "#C9184A", "#FF8FA3", "#B5179E"])
        retro._sketch_heart(doc, rng, x, y, s * 0.75, col, mix(col, "#FFFFFF", 0.55) if rng.random() < 0.6 else None, rng.uniform(-0.4, 0.4))
    def fruit_draw(doc, rng, x, y, s):
        rng.choice([food.lemon, food.lemon, food.watermelon, food.strawberry, food.cherries, food.avocado])(doc, rng, x, y, s, rng.uniform(-0.6, 0.6))
    def coffee_draw(doc, rng, x, y, s):
        k = rng.random()
        if k < 0.4:
            food.coffee_cup(doc, rng, x, y, s, 0)
        elif k < 0.75:
            a = rng.uniform(0, math.pi)
            r = s * 0.25
            doc.add("Beans", Shape(ellipse(x, y, r, r * 0.68, a), fill="#8D6E63"))
            doc.add("Beans", Shape(smooth_open([(x - math.cos(a) * r * 0.8, y - math.sin(a) * r * 0.8), (x + math.sin(a) * r * 0.15, y - math.cos(a) * r * 0.15),
                                                (x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8)]), stroke="#4E342E", width=r * 0.12, cap="round"))
        else:
            food.croissant(doc, rng, x, y, s * 0.8, rng.uniform(-0.5, 0.5))
    light = ["#FFF8E7", "#FDEBD3", "#E8F4F8", "#FFF0F3", "#F3EFE6", "#FFFFFF", "#F1F8E9", "#F3E5F5", "#E3F2FD"]
    return {
        "d_food": (any_of(food.ITEMS), "Food Doodles", ["pizza", "donut", "burger", "ice cream", "watermelon"], ["food", "fast food", "snacks", "kitchen"], light),
        "d_sweets": (any_of([food.donut, food.icecream, food.cupcake]), "Sweet Desserts", ["donuts", "cupcakes", "ice cream", "desserts"],
                     ["bakery", "sweets", "candy", "party"], ["#FFF0F5", "#FDF6EC", "#EAF6FF", "#F5EFFF"]),
        "d_fruit": (fruit_draw, "Fresh Fruit", ["citrus slices", "watermelon", "strawberry", "cherries", "avocado"], ["summer", "healthy", "fruit", "juice"],
                    ["#FFFDE7", "#E0F7FA", "#FCE4EC", "#F1F8E9"]),
        "d_coffee": (coffee_draw, "Coffee Cups and Beans", ["coffee cups", "coffee beans", "croissant", "espresso"], ["cafe", "coffee shop", "breakfast", "menu"],
                     ["#F3E5D8", "#EFE3D3", "#F8F1E7"]),
        "d_school": (school_draw, "School Supplies", ["pencils", "books", "rulers", "apples", "backpack"], ["back to school", "education", "stationery", "kids"],
                     ["#FFF8E1", "#E3F2FD", "#FCE4EC", "#F1F8E9", "#FFFFFF"]),
        "d_sports": (balls, "Sports Balls", ["soccer ball", "basketball", "tennis ball", "baseball", "football"], ["sports", "games", "team sports", "boys"],
                     ["#FFFFFF", "#F5F5F5", "#E8F5E9", "#E3F2FD", "#263238"]),
        "d_fitness": (any_of(sports.GYM, ["#FF5252", "#40C4FF", "#FFD740", "#69F0AE", "#7C4DFF"]), "Gym and Fitness", ["dumbbell", "kettlebell", "sneakers", "water bottle"],
                      ["workout", "gym", "fitness", "training"], ["#F5F5F5", "#E3F2FD", "#FFF3E0", "#ECEFF1"]),
        "d_travel": (any_of(travel.ITEMS, travel.SUNNY), "Travel Doodles", ["suitcase", "airplane", "camera", "palm tree", "sunglasses"],
                     ["travel", "vacation", "summer", "tourism"], ["#E0F7FA", "#FFF8E1", "#FCE4EC", "#FFFFFF"]),
        "d_beauty": (any_of(beauty.ITEMS, beauty.ROSE + beauty.NUDE[:2]), "Makeup and Cosmetics", ["lipstick", "nail polish", "perfume", "makeup brush"],
                     ["beauty", "cosmetics", "makeup", "fashion"], ["#FFF0F3", "#FDF6F0", "#F8E8EE", "#FFFFFF"]),
        "d_tools": (any_of(tools.ITEMS, tools.TOOLCOLS), "Hand Tools", ["hammer", "wrench", "screwdriver", "saw", "gear"], ["tools", "diy", "repair", "workshop"],
                    ["#ECEFF1", "#FFF8E1", "#E3F2FD", "#FAFAFA"]),
        "d_gaming": (gaming_draw, "Video Game Doodles", ["game controller", "joystick", "headset", "pixel heart", "coins"], ["gaming", "gamer", "video games", "retro games"],
                     ["#1A1033", "#0F172A", "#F3F0FF", "#EDF7FF"]),
        "d_music": (music_draw, "Music Instruments", ["guitar", "headphones", "microphone", "piano keys", "music notes"], ["music", "band", "song", "audio"],
                    ["#FFF8E7", "#F3EFE6", "#E8F4F8", "#FFFFFF"]),
        "d_kawaii": (kawaii_draw, "Kawaii Characters", ["kawaii", "cute faces", "emoji", "clouds", "hearts"], ["kawaii", "cute", "kids", "pastel"],
                     ["#FFF7FB", "#F7FBFF", "#FFFDF4", "#FFFFFF"]),
        "d_hearts": (hearts_draw, "Doodle Hearts", ["doodle hearts", "hand drawn hearts", "love", "valentine"], ["valentines day", "romantic", "wedding", "love"],
                     ["#FFF5F7", "#FFFFFF", "#FDEFF4", "#FFF8F0"]),
    }


def _doodle_pattern(name):
    def gen(rng, W, H, pal):
        draw, subject, motifs, tags, bgs = _doodle_themes()[name]
        T, rx, ry, reps = _setup(rng, W, H)
        bg = rng.choice(bgs)
        size = S(T * rng.uniform(0.15, 0.22))
        pts = _poisson_torus(rng, T, spacing(size * 1.15), count(200, 3, 1000))
        tmp = Doc(T, T, bg)
        for (x, y) in pts:
            draw(tmp, rng, x, y, size)
        tile = [sh for _, shapes in tmp.layers for sh in shapes]
        doc = Doc(W, H, bg)
        _repeat(doc, "Pattern", _wrap(tile, T), T, rx, ry)
        return doc, _info(name, subject, motifs, tags + ["doodles", "cute", "fabric", "wrapping paper"], [bg], bg, reps)
    gen.__name__ = name
    return gen


GENERATORS = {"animals": animals, "memphis": memphis, "boho": boho, "argyle": argyle, "circuit": circuit, "gingham": gingham, "plaid": plaid, "stripes": stripes, "seigaiha": seigaiha, "scatter": scatter, "floral": floral, "polka": polka, "chevron": chevron, "scales": scales,
              "waves": wave_lines, "hexagon": hexagon, "terrazzo": terrazzo, "triangles": triangles}
GENERATORS.update({k: _doodle_pattern(k) for k in STYLES if k.startswith("d_")})
