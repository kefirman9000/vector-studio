"""Seamless pattern generators.

A tile of size T is built with wrap-around copies of any motif that crosses a
tile edge, then repeated an integer number of times across the artboard, so
the whole artboard is itself a seamless repeat.
"""
import math

from .palettes import color_name
from .core import (Doc, Shape, Path, polygon, rect, circle, ellipse, star, regular_polygon,
                   smooth_open, smooth_closed, arc, shade, mix)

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
    pts = []
    tries = 0
    while len(pts) < max_pts and tries < max_pts * 60:
        tries += 1
        x, y = rng.uniform(0, T), rng.uniform(0, T)
        ok = True
        for px, py in pts:
            dx = min(abs(x - px), T - abs(x - px))
            dy = min(abs(y - py), T - abs(y - py))
            if dx * dx + dy * dy < mind * mind:
                ok = False
                break
        if ok:
            pts.append((x, y))
    return pts


def _info(style, subject, motifs, tags, colors, bg, reps):
    return {"kind": "pattern", "style": style, "subject": subject, "motifs": motifs, "tags": tags,
            "colors": colors, "bg": bg, "size_class": "design_elements", "repeats": reps}


def _setup(rng, W, H):
    reps = rng.choice([2, 3, 3, 4])
    T = min(W, H) / reps
    return T, int(round(W / T)), int(round(H / T)), reps


# ---------------------------------------------------------------- generators

def _scatter(rng, W, H, pal, sets, style):
    T, rx, ry, reps = _setup(rng, W, H)
    name, motifs = rng.choice(sets)
    cols = pal.colors[:]
    rng.shuffle(cols)
    leaf_col = next((c for c in pal.colors if color_name(c) in ("green", "sage", "olive", "forest green", "emerald", "mint", "teal")), cols[-1])
    size = T * rng.uniform(0.07, 0.11)
    pts = _poisson_torus(rng, T, size * rng.uniform(1.5, 1.9), 400)
    tile, kinds = [], []
    for k, (x, y) in enumerate(pts):
        fn = motifs[0] if rng.random() < 0.55 else rng.choice(motifs)
        s = size * (rng.uniform(0.85, 1.2) if fn is not m_dot else rng.uniform(0.4, 0.7))
        parts, kind = fn(rng.uniform(-0.6, 0.6) if style == "floral" else rng.uniform(0, math.tau))
        if kind not in kinds:
            kinds.append(kind)
        col = cols[k % len(cols)]
        for role, p in parts:
            p = p.scale(s).translate(x, y)
            if role == "fill":
                tile.append(Shape(p, fill=col))
            elif role == "center":
                tile.append(Shape(p, fill=pal.bg if pal.dark_bg else rng.choice([c for c in cols if c != col] or cols)))
            elif role == "vein":
                tile.append(Shape(p, stroke=pal.bg, width=s * 0.05))
            elif role == "leaf":
                tile.append(Shape(p, fill=leaf_col))
            elif role == "stemline":
                tile.append(Shape(p, stroke=leaf_col, width=s * 0.06))
            else:
                tile.append(Shape(p, stroke=col, width=s * 0.12))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Motifs", _wrap(tile, T), T, rx, ry)
    subj = name.title()
    return doc, _info(style, subj, kinds + ([name] if name not in kinds else []),
                      ["cute", "scattered", "hand drawn style" if style == "floral" else "decorative", "ditsy" if style == "floral" else "playful"],
                      cols, pal.bg, reps)


def scatter(rng, W, H, pal):
    return _scatter(rng, W, H, pal, SCATTER_SETS, "scatter")


def floral(rng, W, H, pal):
    return _scatter(rng, W, H, pal, FLORAL_SETS, "floral")


def polka(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = rng.choice([4, 5, 6, 8])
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
    nz = rng.choice([3, 4, 5])          # zigzag periods across tile
    nb = rng.choice([4, 6, 8])          # bands down tile (even)
    pw = T / nz
    bh = T / nb
    amp = bh * rng.uniform(0.5, 0.9)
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
    n = rng.choice([4, 5, 6])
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
    nrows = rng.choice([6, 8, 10])
    nper = rng.choice([2, 3, 4])
    gap = T / nrows
    amp = gap * rng.uniform(0.2, 0.4)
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
    n = rng.choice([3, 4, 5])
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
    size = T * rng.uniform(0.035, 0.06)
    pts = _poisson_torus(rng, T, size * 1.2, 900)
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
    n = rng.choice([4, 6, 8])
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


GENERATORS = {"scatter": scatter, "floral": floral, "polka": polka, "chevron": chevron, "scales": scales,
              "waves": wave_lines, "hexagon": hexagon, "terrazzo": terrazzo, "triangles": triangles}
