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
    "checker": "Checkerboard",
    "wavy_checker": "Wavy checkerboard (retro)",
    "houndstooth": "Houndstooth",
    "herringbone": "Herringbone",
    "quatrefoil": "Quatrefoil trellis",
    "truchet": "Quarter circle tiles",
    "bauhaus": "Bauhaus geometric tiles",
    "retro_daisy": "Retro daisies",
    "leopard": "Leopard print",
    "cow": "Cow print",
    "zebra": "Zebra stripes",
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
    "d_money": "Money: banknotes and coins",
    "d_crypto": "Crypto coins",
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

LAYOUTS = {
    "tossed": "Tossed (random)",
    "grid": "Straight grid",
    "brick": "Brick (offset rows)",
    "halfdrop": "Half drop (offset columns)",
    "rows": "Rows (one motif per row)",
    "tilted": "Tilted, alternating",
    "ditsy": "Offset with small fillers",
}
LAYOUT_TAGS = {"tossed": ["scattered", "tossed"], "grid": ["grid", "geometric arrangement"], "brick": ["staggered", "ordered"],
               "halfdrop": ["half drop repeat", "ordered"], "rows": ["rows", "striped arrangement"],
               "tilted": ["diagonal", "ordered"], "ditsy": ["ditsy", "small print"]}


def _pick_layout(rng):
    mode = get().pattern_layout
    if mode in LAYOUTS:
        rng.random()          # keep the random stream the same whichever layout is forced
        return mode
    return rng.choice(["tossed", "tossed", "tossed", "grid", "brick", "halfdrop", "rows", "tilted", "ditsy"])


def _place(rng, T, mind, max_pts, mode):
    """Points for a motif layout on a T x T wrapping tile.

    Returns [(x, y, k, angle, filler)]: k picks the motif (None = random), angle is None
    for "rotate as the style likes", filler marks small in-between accents (ditsy only).
    """
    if mode == "tossed":
        return [(x, y, None, None, False) for (x, y) in _poisson_torus(rng, T, mind, max_pts)]
    step = mind * 1.25
    n = max(2, int(round(T / step)))
    if mode in ("brick", "halfdrop", "ditsy", "tilted") and n % 2:
        n += 1
    n = min(n, max(2, int(math.sqrt(max_pts))))
    st = T / n
    tilt = rng.uniform(0.25, 0.45)
    out = []
    for j in range(n):
        for i in range(n):
            x, y = (i + 0.5) * st, (j + 0.5) * st
            if mode in ("brick", "ditsy", "tilted") and j % 2:
                x += st / 2
            if mode == "halfdrop" and i % 2:
                y += st / 2
            k = j if mode == "rows" else (i + j)
            a = 0.0
            if mode == "tilted":
                a = tilt if (i + j) % 2 == 0 else -tilt
            out.append((x % T, y % T, k, a, False))
            if mode == "ditsy":
                out.append(((x + st / 2) % T, y % T, k, rng.uniform(0, math.tau), True))
    return out


def _info(style, subject, motifs, tags, colors, bg, reps, layout=None):
    info = {"kind": "pattern", "style": style, "subject": subject, "motifs": motifs, "tags": tags,
            "colors": colors, "bg": bg, "size_class": "design_elements", "repeats": reps}
    if layout:
        info["layout"] = layout
        info["tags"] = [t for t in tags if t not in ("scattered",)] + LAYOUT_TAGS[layout]
    return info


def fit_reps(W, H, reps, forced=False):
    """How often a tile repeats across the short side, so that the long side also holds a whole number of tiles."""
    r = max(W, H) / min(W, H)
    ok = [n for n in range(1, 9) if abs(n * r - round(n * r)) < 0.012]
    if forced or not ok or reps in ok:
        return reps
    return min(ok, key=lambda n: (abs(n - reps), n))


def _setup(rng, W, H):
    reps = rng.choice([2, 3, 3, 4])
    if get().repeats:
        reps = max(1, min(8, int(get().repeats)))
    reps = fit_reps(W, H, reps, bool(get().repeats))
    T = min(W, H) / reps
    # round up, so a page that isn't a whole number of tiles tall (a phone wallpaper) is covered to its edge
    return T, max(1, math.ceil(W / T - 0.02)), max(1, math.ceil(H / T - 0.02)), reps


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
    mode = _pick_layout(rng)
    gap = rng.uniform(1.5, 1.9) if mode == "tossed" else 1.75
    pts = _place(rng, T, spacing(size * gap), count(400, 10, 2000), mode)
    big = [m for m in motifs if m.__name__ not in ("m_dot", "mo_dot")] or motifs
    tile, kinds = [], []
    upright = style == "floral" or season
    for idx, (x, y, k, ang, filler) in enumerate(pts):
        if filler:
            fn = next((m for m in motifs if m.__name__ in ("m_dot", "mo_dot", "m_sparkle")), m_dot)
            parts, _ = fn(ang)
            col = cols[idx % len(cols)]
            tile.extend(paint(parts, size * 0.35, x, y, col, col, ctx))
            continue
        if k is None:
            fn = motifs[0] if rng.random() < 0.45 else rng.choice(motifs)
        else:
            fn = big[k % len(big)]
        small = fn.__name__ in ("m_dot", "mo_dot")
        if k is None:
            s = size * (rng.uniform(0.85, 1.2) if not small else rng.uniform(0.4, 0.7))
            a = rot(rng, -0.6, 0.6) if upright else rot(rng, 0, math.tau)
        else:
            s = size * (1.0 if not small else 0.55)
            a = ang
        parts, kind = fn(a)
        if kind not in kinds and not small:
            kinds.append(kind)
        ci = idx if k is None else k
        col = cols[ci % len(cols)]
        if col == ctx["leaf"] and len(cols) > 1:
            col = cols[(ci + 1) % len(cols)]
        accent = next((c for c in cols if c not in (col, ctx["leaf"])), cols[0])
        tile.extend(paint(parts, s, x, y, col, accent, ctx))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Motifs", _wrap(tile, T), T, rx, ry)
    subj = SEASONS[season]["label"] if season else name.title()
    return doc, _info(style, subj, kinds + ([name] if (name not in kinds and not season) else []),
                      ["cute", "scattered", "hand drawn style" if style == "floral" else "decorative", "ditsy" if style == "floral" else "playful"],
                      cols, pal.bg, reps, mode)


def scatter(rng, W, H, pal):
    return _scatter(rng, W, H, pal, SCATTER_SETS, "scatter")


def floral(rng, W, H, pal):
    return _scatter(rng, W, H, pal, FLORAL_SETS, "floral")


def polka(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    look = rng.choice(["classic", "classic", "two", "multi", "rings", "centre"])
    n = cells(rng.choice([4, 5, 6, 8]), 1, 40)
    step = T / n
    c1, c2 = pal.pick(rng, 2)
    cols = pal.pick(rng, 4) if hasattr(pal, "pick") else [c1, c2]
    r1 = step * rng.uniform(0.18, 0.28)
    tile = []
    if look == "multi":                                  # confetti dots: many sizes and colours, tossed
        pts = []
        for _ in range(n * n * 12):
            if len(pts) >= n * n * 2:
                break
            x, y, r = rng.uniform(0, T), rng.uniform(0, T), step * rng.uniform(0.08, 0.3)
            if all(min(abs(x - a), T - abs(x - a)) ** 2 + min(abs(y - b), T - abs(y - b)) ** 2 > (r + rb + step * 0.06) ** 2
                   for a, b, rb in pts):
                pts.append((x, y, r))
                tile.append(Shape(circle(x, y, r), fill=rng.choice(cols)))
    else:
        for j in range(n):
            for i in range(n):
                x, y = i * step + step / 2 + (step / 2 if (look != "classic" and j % 2) else 0), j * step + step / 2
                if look == "rings":
                    p = circle(x, y, r1)
                    p.extend(circle(x, y, r1 * 0.62))
                    tile.append(Shape(p, fill=c1, evenodd=True))
                    tile.append(Shape(circle(x, y, r1 * 0.3), fill=c2))
                elif look == "centre":
                    tile.append(Shape(circle(x, y, r1), fill=c1))
                    tile.append(Shape(circle(x, y, r1 * 0.45), fill=c2))
                else:
                    tile.append(Shape(circle(x, y, r1), fill=c1 if look == "classic" or (i + j) % 2 else c2))
        if look == "classic" and rng.random() < 0.5:
            for j in range(n):
                for i in range(n):
                    tile.append(Shape(circle(i * step, j * step, r1 * 0.5), fill=c2))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Dots", _wrap(tile, T), T, rx, ry)
    what = {"classic": "Polka Dot", "two": "Two Colour Polka Dot", "multi": "Colorful Confetti Polka Dot", "rings": "Ring Polka Dot",
            "centre": "Bullseye Polka Dot"}[look]
    return doc, _info("polka", what, ["polka dots", "dots", "spots", "circles", "dotted"],
                      ["classic", "retro", "simple", "minimal", "confetti" if look == "multi" else "geometric"], cols[:3], pal.bg, reps)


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
        steps = nper * 8 * rx
        for k in range(-3, steps + 4):                    # one line across the whole page and a little past it: no joins anywhere
            x = T * rx * k / steps
            pts.append((x, y0 + amp * math.sin(math.tau * nper * x / T)))
        tile.append(Shape(smooth_open(pts), stroke=cols[j % 2], width=lw, cap="butt"))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Waves", tile, T, 1, ry)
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
    mode = _pick_layout(rng)
    if mode == "ditsy":
        mode = "brick"
    pts = _place(rng, T, spacing(size * 1.3), count(200, 3, 1000), mode)
    tile, kinds = [], []
    for k, (x, y, kk, ang, _f) in enumerate(pts):
        fn = pick[(k if kk is None else kk) % len(pick)]
        parts, kind = fn(0)
        if kind not in kinds:
            kinds.append(kind)
        col = cols[k % len(cols)]
        accent = next((c for c in cols if c != col), col)
        from .core import mix
        a = rot(rng, -0.25, 0.25) if ang is None else ang * 0.6
        tile += paint([(r, pp.rotate(a, 0, 0)) for r, pp in parts], size, x, y, col, mix(accent, "#FF8FA3", 0.5), ctx)
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Animals", _wrap(tile, T), T, rx, ry)
    return doc, _info("animals", "Animal Faces", kinds + ["animals", "cute animals", "kawaii"],
                      ["kids", "baby", "nursery", "childish", "cartoon style"], cols, pal.bg, reps, mode)


# ---------------------------------------------------------------- geometric and animal-print patterns

def _clip_poly(poly, x0, y0, x1, y1):
    """Sutherland-Hodgman clip of a convex/concave polygon to an axis-aligned box."""
    def clip(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            ia, ib = inside(a), inside(b)
            if ib:
                if not ia:
                    out.append(inter(a, b))
                out.append(b)
            elif ia:
                out.append(inter(a, b))
        return out
    def ix(xv):
        return lambda a, b: (xv, a[1] + (b[1] - a[1]) * (xv - a[0]) / (b[0] - a[0]))
    def iy(yv):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (yv - a[1]) / (b[1] - a[1]), yv)
    pts = poly
    for inside, inter in ((lambda p: p[0] >= x0, ix(x0)), (lambda p: p[0] <= x1, ix(x1)),
                          (lambda p: p[1] >= y0, iy(y0)), (lambda p: p[1] <= y1, iy(y1))):
        if not pts:
            break
        pts = clip(pts, inside, inter)
    return pts


def _two(rng, pal):
    """A background and one clearly contrasting colour."""
    from .core import contrast
    bg = pal.bg
    c = max(pal.colors, key=lambda c: contrast(c, bg) + rng.random() * 0.8)
    return bg, c


def checker(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([4, 6, 8]), 2, 40)
    n += n % 2
    st = T / n
    bg, c = _two(rng, pal)
    diag = rng.random() < 0.3
    tile = []
    for j in range(n):
        for i in range(n):
            if diag:   # diamonds: a checkerboard turned 45 degrees (diamonds touch at their corners)
                cx, cy = (i + 0.5) * st, (j + 0.5) * st
                h = st / 2
                tile.append(Shape(polygon([(cx, cy - h), (cx + h, cy), (cx, cy + h), (cx - h, cy)]), fill=c))
            elif (i + j) % 2 == 0:
                tile.append(Shape(rect(i * st, j * st, st, st), fill=c))
    if diag:
        tile = _wrap(tile, T)
    doc = Doc(W, H, bg)
    _repeat(doc, "Checks", tile, T, rx, ry)
    return doc, _info("checker", "Diamond Checkerboard" if diag else "Checkerboard",
                      ["checkerboard", "checkered", "squares", "check"] + (["diamonds"] if diag else []),
                      ["geometric", "retro", "classic", "minimal"], [c], bg, reps)


def wavy_checker(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([4, 6, 6, 8]), 2, 30)
    n += n % 2
    st = T / n
    bg, c = _two(rng, pal)
    kx, ky = rng.choice([1, 1, 2]), rng.choice([1, 1, 2])
    amp = var(st * rng.uniform(0.22, 0.34))
    ph1, ph2 = rng.uniform(0, math.tau), rng.uniform(0, math.tau)
    def warp(x, y):   # periodic in T on both axes, so the warped grid still tiles
        return (x + amp * math.sin(math.tau * ky * y / T + ph1), y + amp * math.sin(math.tau * kx * x / T + ph2))
    m = 10
    tile = []
    for j in range(n):
        for i in range(n):
            if (i + j) % 2:
                continue
            x0, y0 = i * st, j * st
            edge = [(x0 + st * t / m, y0) for t in range(m)] + [(x0 + st, y0 + st * t / m) for t in range(m)] + \
                   [(x0 + st - st * t / m, y0 + st) for t in range(m)] + [(x0, y0 + st - st * t / m) for t in range(m)]
            tile.append(Shape(polygon([warp(x, y) for x, y in edge]), fill=c))
    doc = Doc(W, H, bg)
    _repeat(doc, "Checks", _wrap(tile, T), T, rx, ry)
    return doc, _info("wavy_checker", "Wavy Checkerboard", ["wavy checkerboard", "distorted checker", "warped grid", "groovy"],
                      ["retro", "70s", "y2k", "psychedelic", "trendy"], [c], bg, reps)


def houndstooth(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([3, 4, 5, 6]), 1, 30)   # houndstooth units per tile side
    u = T / n
    s2 = u / 2                                   # check size
    bg, c = _two(rng, pal)
    if rng.random() < 0.45:
        bg, c = "#F7F4EE", "#1E1E1E"
    tile = []
    for j in range(n):
        for i in range(n):
            ox, oy = i * u, j * u
            tile.append(Shape(rect(ox, oy, s2, s2), fill=c))
            # diagonal stripes in the two mixed checks: dark where (x+y) mod s2 is in the given half
            for (qx, qy, lo) in ((ox + s2, oy, 0.5), (ox, oy + s2, 0.0)):
                base = math.floor((qx + qy) / s2) - 1
                for k in range(base, base + 4):
                    a0 = (k + lo) * s2
                    a1 = a0 + s2 / 2
                    band = [(a0 - qy, qy), (a1 - qy, qy), (a1 - qy - s2, qy + s2), (a0 - qy - s2, qy + s2)]
                    poly = _clip_poly(band, qx, qy, qx + s2, qy + s2)
                    if len(poly) >= 3:
                        tile.append(Shape(polygon(poly), fill=c))
    doc = Doc(W, H, bg)
    _repeat(doc, "Houndstooth", tile, T, rx, ry)
    return doc, _info("houndstooth", "Houndstooth", ["houndstooth", "dogtooth", "broken check", "tweed"],
                      ["classic", "fashion", "textile", "fabric", "vintage"], [c], bg, reps)


def herringbone(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    N = cells(rng.choice([3, 4, 5]), 1, 20)        # zigzag columns per tile
    u = T / (2 * math.sqrt(2) * N)                 # brick width; bricks are 2u x u (or 3u x u)
    gap = u * rng.uniform(0.06, 0.12)
    bg = pal.bg
    from .core import contrast
    ok = [c for c in pal.colors if contrast(c, bg) >= 1.8] or [pal.ink()]
    base = rng.choice(ok)
    if rng.random() < 0.5:
        tones = [base]                                                   # one colour, background shows as grout
    else:
        tones = [base, shade(base, 0.12), shade(base, -0.1), shade(base, 0.05)]   # parquet: close tones
    c45, s45 = math.cos(math.pi / 4), math.sin(math.pi / 4)
    def tr(x, y):   # rotate the staircase herringbone by 45 degrees
        return (x * c45 - y * s45, x * s45 + y * c45)
    tile = []
    span = int(T / u) + 6
    for n in range(-2 * span, 2 * span):
        for m in range(-span, span):
            bx, by = n + 2 * m, n - 2 * m
            for (x0, y0, w, h, ti) in ((bx, by, 2, 1, 0), (bx, by + 1, 1, 2, 1)):
                cx, cy = tr((x0 + w / 2) * u, (y0 + h / 2) * u)
                if not (0 <= cx < T and 0 <= cy < T):
                    continue
                g = gap / 2
                pts = [tr(x * u, y * u) for x, y in ((x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h))]
                pts = [(px + (cx - px) * g / (u * 0.6), py + (cy - py) * g / (u * 0.6)) for px, py in pts]
                col = rng.choice(tones)
                tile.append(Shape(polygon(pts), fill=col))
    doc = Doc(W, H, bg)
    _repeat(doc, "Herringbone", _wrap(tile, T), T, rx, ry)
    return doc, _info("herringbone", "Herringbone", ["herringbone", "parquet", "zigzag", "brick pattern"],
                      ["geometric", "classic", "floor", "texture"], tones, base, reps)


def _quatrefoil(cx, cy, r):
    out = []
    for k in range(4):
        a = k * math.pi / 2
        out.append(circle(cx + r * 0.5 * math.cos(a), cy + r * 0.5 * math.sin(a), r * 0.5))
    out.append(rect(cx - r * 0.5, cy - r * 0.5, r, r))
    return out


def quatrefoil(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([3, 4, 5]), 1, 30)
    st = T / n
    bg, c = _two(rng, pal)
    c2 = next((x for x in pal.colors if x not in (c,)), c)
    r = st * rng.uniform(0.36, 0.44)
    tile = []
    for j in range(n):
        for i in range(n):
            for (cx, cy, col, rr) in (((i + 0.5) * st, (j + 0.5) * st, c, r), (i * st, j * st, c2, r * 0.42)):
                for p in _quatrefoil(cx, cy, rr):
                    tile.append(Shape(p, fill=col))
    doc = Doc(W, H, bg)
    _repeat(doc, "Quatrefoil", _wrap(tile, T), T, rx, ry)
    return doc, _info("quatrefoil", "Quatrefoil Trellis", ["quatrefoil", "moroccan", "trellis", "lattice", "clover"],
                      ["classic", "ornamental", "elegant", "tile"], [c, c2], bg, reps)


def truchet(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([4, 6, 8]), 2, 40)
    st = T / n
    bg = pal.bg
    ink = pal.ink()
    cols = pal.colors[:]
    filled = rng.random() < 0.5
    tile = []
    for j in range(n):
        for i in range(n):
            x0, y0 = i * st, j * st
            flip = rng.random() < 0.5
            corners = [(x0, y0, 0), (x0 + st, y0 + st, math.pi)] if not flip else [(x0 + st, y0, math.pi / 2), (x0, y0 + st, -math.pi / 2)]
            if filled:
                tile.append(Shape(rect(x0, y0, st, st), fill=cols[(i * 3 + j) % len(cols)]))
                for (cx, cy, a0) in corners[:1]:
                    p = arc(cx, cy, st, a0, a0 + math.pi / 2)
                    p.L(cx, cy).Z()
                    tile.append(Shape(p, fill=cols[(i + j * 2 + 1) % len(cols)]))
            else:
                for (cx, cy, a0) in corners:
                    tile.append(Shape(arc(cx, cy, st / 2, a0, a0 + math.pi / 2), stroke=ink, width=st * 0.12 * get().stroke, cap="butt"))
    doc = Doc(W, H, bg)
    _repeat(doc, "Tiles", tile, T, rx, ry)
    return doc, _info("truchet", "Quarter Circle Tiles" if filled else "Truchet Arcs",
                      ["quarter circles", "geometric tiles", "truchet", "arcs", "mid century"],
                      ["geometric", "modern", "retro", "abstract", "mosaic"], cols if filled else [ink], bg, reps)


def bauhaus(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    n = cells(rng.choice([3, 4, 5]), 1, 20)
    st = T / n
    cols = [pal.bg] + pal.colors[:]
    tile = []
    for j in range(n):
        for i in range(n):
            x0, y0 = i * st, j * st
            c0 = cols[rng.randrange(len(cols))]
            c1 = rng.choice([c for c in cols if c != c0])
            tile.append(Shape(rect(x0, y0, st, st), fill=c0))
            k = rng.choice(["quarter", "half", "circle", "tri", "ring", "quarter2", "stripes"])
            cx, cy = x0 + st / 2, y0 + st / 2
            if k == "quarter":
                cxx, cyy, a0 = rng.choice([(x0, y0, 0), (x0 + st, y0, math.pi / 2), (x0 + st, y0 + st, math.pi), (x0, y0 + st, -math.pi / 2)])
                p = arc(cxx, cyy, st, a0, a0 + math.pi / 2)
                p.L(cxx, cyy).Z()
                tile.append(Shape(p, fill=c1))
            elif k == "quarter2":
                for (cxx, cyy, a0) in ((x0, y0, 0), (x0 + st, y0 + st, math.pi)):
                    p = arc(cxx, cyy, st / 2, a0, a0 + math.pi / 2)
                    p.L(cxx, cyy).Z()
                    tile.append(Shape(p, fill=c1))
            elif k == "half":
                a0 = rng.choice([0, math.pi / 2, math.pi, -math.pi / 2])
                p = arc(cx, cy, st / 2, a0, a0 + math.pi)
                tile.append(Shape(p.Z(), fill=c1))
            elif k == "circle":
                tile.append(Shape(circle(cx, cy, st * 0.32), fill=c1))
            elif k == "ring":
                tile.append(Shape(circle(cx, cy, st * 0.34), stroke=c1, width=st * 0.1))
            elif k == "tri":
                pts = rng.choice([[(x0, y0), (x0 + st, y0), (x0, y0 + st)], [(x0, y0 + st), (x0 + st, y0 + st), (cx, y0)]])
                tile.append(Shape(polygon(pts), fill=c1))
            else:
                for q in range(3):
                    tile.append(Shape(rect(x0 + st * (0.15 + q * 0.27), y0 + st * 0.15, st * 0.14, st * 0.7), fill=c1))
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Tiles", tile, T, rx, ry)
    return doc, _info("bauhaus", "Bauhaus Geometric Tiles", ["bauhaus", "geometric shapes", "circles", "quarter circles", "tiles"],
                      ["mid century", "modern", "abstract", "retro", "minimalist"], pal.colors, pal.bg, reps)


def _daisy(cx, cy, r, petals, col, center, rot0):
    out = []
    pr = r * (0.42 if petals <= 6 else 0.34)
    for k in range(petals):
        a = rot0 + k * math.tau / petals
        out.append(Shape(circle(cx + (r - pr) * math.cos(a), cy + (r - pr) * math.sin(a), pr), fill=col))
    out.append(Shape(circle(cx, cy, r - pr * 1.25), fill=col))
    out.append(Shape(circle(cx, cy, r * 0.3), fill=center))
    return out


def retro_daisy(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    mode = _pick_layout(rng)
    if mode == "tossed":
        mode = rng.choice(["brick", "grid", "halfdrop", "tossed"])
    size = S(T * rng.uniform(0.07, 0.11))
    pts = _place(rng, T, spacing(size * 2.4), count(300, 3, 1500), mode)
    cols = pal.colors[:]
    rng.shuffle(cols)
    petals = rng.choice([5, 6, 8])
    tile = []
    for idx, (x, y, k, a, filler) in enumerate(pts):
        if filler:
            tile.append(Shape(circle(x, y, size * 0.18), fill=cols[idx % len(cols)]))
            continue
        ci = idx if k is None else k
        col = cols[ci % len(cols)]
        center = cols[(ci + 1) % len(cols)] if len(cols) > 1 else pal.bg
        r = size * (rng.uniform(0.8, 1.2) if k is None else 1.0)
        tile += _daisy(x, y, r, petals, col, center, rng.uniform(0, math.tau) if a is None else a)
    doc = Doc(W, H, pal.bg)
    _repeat(doc, "Daisies", _wrap(tile, T), T, rx, ry)
    return doc, _info("retro_daisy", "Retro Daisy", ["daisies", "retro flowers", "groovy flowers", "70s flowers", "floral"],
                      ["retro", "groovy", "hippie", "70s", "spring"], cols, pal.bg, reps, mode)


def _fur_colors(rng, pal, natural):
    from .core import luminance
    if natural:
        return natural
    bg = pal.bg
    dark = min(pal.colors, key=luminance)
    mid = mix(next((c for c in pal.colors if c != dark), bg), bg, 0.35)
    return bg, mid, dark


def _arc_blob(rng, cx, cy, r_in, r_out, a0, a1):
    pts = []
    m = 7
    for t in range(m + 1):
        a = a0 + (a1 - a0) * t / m
        rr = r_out * (1 + rng.uniform(-0.08, 0.08))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    for t in range(m, -1, -1):
        a = a0 + (a1 - a0) * t / m
        rr = r_in * (1 + rng.uniform(-0.1, 0.1))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return smooth_closed(pts)


def leopard(rng, W, H, pal):
    from .core import blob
    T, rx, ry, reps = _setup(rng, W, H)
    natural = rng.choice([("#E9C9A0", "#C98E4C", "#2A1C12"), ("#F1DCC0", "#D2A06A", "#3A2618"),
                          ("#F6E7D7", "#D8B38E", "#2B2B2B"), None, None])
    bg, mid, dark = _fur_colors(rng, pal, natural)
    r0 = S(T * rng.uniform(0.06, 0.09))
    pts = _poisson_torus(rng, T, spacing(r0 * 2.9), count(300, 5, 1500))
    tile = []
    for (x, y) in pts:
        r = r0 * rng.uniform(0.75, 1.2)
        if rng.random() < 0.18:      # small solid spots between rosettes
            tile.append(Shape(blob(rng, x, y, r * 0.35, n=6, wobble=0.3), fill=dark))
            continue
        tile.append(Shape(blob(rng, x, y, r * 0.72, n=7, wobble=0.22), fill=mid))
        pieces = rng.choice([2, 3, 3, 4])
        a = rng.uniform(0, math.tau)
        for q in range(pieces):
            span = math.tau / pieces * rng.uniform(0.55, 0.8)
            tile.append(Shape(_arc_blob(rng, x, y, r * 0.72, r * rng.uniform(1.0, 1.12), a, a + span), fill=dark))
            a += math.tau / pieces
    doc = Doc(W, H, bg)
    _repeat(doc, "Spots", _wrap(tile, T), T, rx, ry)
    return doc, _info("leopard", "Leopard Print", ["leopard print", "leopard skin", "animal print", "rosettes", "cheetah spots"],
                      ["wild", "fashion", "safari", "textile", "trendy"], [mid, dark], bg, reps)


def cow(rng, W, H, pal):
    from .core import blob
    T, rx, ry, reps = _setup(rng, W, H)
    natural = rng.choice([("#FFFFFF", None, "#151515"), ("#FBF7F0", None, "#5A3A24"), None])
    if natural:
        bg, dark = natural[0], natural[2]
    else:
        from .core import luminance
        dark = min(pal.colors, key=luminance)
        bg = mix(max(pal.colors, key=luminance), "#FFFFFF", 0.8)
    r0 = S(T * rng.uniform(0.1, 0.15))
    pts = _poisson_torus(rng, T, spacing(r0 * 2.3), count(60, 2, 400))
    tile = []
    for (x, y) in pts:
        r = r0 * rng.uniform(0.55, 1.15)
        wob = min(0.5, var(0.4))
        tile.append(Shape(blob(rng, x, y, r, n=rng.randint(8, 11), wobble=wob), fill=dark))
        for _ in range(rng.randint(1, 2)):   # lobes make the spots irregular rather than round
            ang = rng.uniform(0, math.tau)
            tile.append(Shape(blob(rng, x + r * 0.6 * math.cos(ang), y + r * 0.6 * math.sin(ang), r * rng.uniform(0.45, 0.65), n=8, wobble=wob), fill=dark))
        if rng.random() < 0.4:
            ang = rng.uniform(0, math.tau)
            tile.append(Shape(blob(rng, x + r * 1.35 * math.cos(ang), y + r * 1.35 * math.sin(ang), r * 0.25, n=6, wobble=0.3), fill=dark))
    doc = Doc(W, H, bg)
    _repeat(doc, "Spots", _wrap(tile, T), T, rx, ry)
    return doc, _info("cow", "Cow Print", ["cow print", "cow spots", "animal print", "dairy", "farm"],
                      ["western", "trendy", "fashion", "textile", "y2k"], [dark], bg, reps)


def zebra(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    natural = rng.random() < 0.6
    bg, dark = ("#FAFAF7", "#141414") if natural else _two(rng, pal)
    n = cells(rng.choice([3, 4, 4, 5]), 2, 30)
    gap = T / n
    m = 160
    tile = []
    for j in range(n):
        base = (j + rng.uniform(-0.15, 0.15)) * gap
        a1, k1, p1 = gap * rng.uniform(0.15, 0.32), rng.choice([1, 2]), rng.uniform(0, math.tau)
        a2, k2, p2 = gap * rng.uniform(0.04, 0.08), rng.choice([2, 3]), rng.uniform(0, math.tau)
        wk, wp = rng.choice([1, 2, 3]), rng.uniform(0, math.tau)
        ck, cp = rng.choice([1, 1, 2]), rng.uniform(0, math.tau)
        cut = False   # breaks looked chopped: width changes alone give the zebra look
        top, bot = [], []
        for t in range(m + 1):
            x = T * t / m
            yc = base + a1 * math.sin(math.tau * k1 * x / T + p1) + a2 * math.sin(math.tau * k2 * x / T + p2)
            f = 0.55 + 0.45 * math.sin(math.tau * wk * x / T + wp)
            c = min(1.0, max(0.0, (math.sin(math.tau * ck * x / T + cp) + 0.9) * 4.0)) ** 0.7 if cut else 1.0
            th = gap * 0.52 * f * c * get().stroke
            top.append((x, yc - th / 2))
            bot.append((x, yc + th / 2))
        # split into separate stripes where the thickness pinches to nothing
        seg_t, seg_b = [], []
        def flush():
            if len(seg_t) >= 3:
                tile.append(Shape(polygon(seg_t + seg_b[::-1]), fill=dark))
        for (pt, pb) in zip(top, bot):
            if pb[1] - pt[1] < gap * 0.01:
                flush()
                seg_t, seg_b = [], []
            else:
                seg_t.append(pt)
                seg_b.append(pb)
        flush()
    if rng.random() < 0.5:     # vertical stripes
        tile = [Shape(sh.path.map(lambda x, y: (y, x)), fill=sh.fill, evenodd=sh.evenodd) for sh in tile]
    doc = Doc(W, H, bg)
    _repeat(doc, "Stripes", _wrap(tile, T), T, rx, ry)
    return doc, _info("zebra", "Zebra Stripes", ["zebra print", "zebra stripes", "animal print", "wavy stripes"],
                      ["wild", "safari", "fashion", "textile", "trendy"], [dark], bg, reps)


# ---------------------------------------------------------------- doodle-genre patterns

def _doodle_themes():
    """name -> (draw(doc, rng, x, y, s), subject, motifs, tags, backgrounds). s = item size."""
    from . import food, school, sports, travel, beauty, tools, gaming, music, kawaii, retro
    import random as _r
    def _ch(rng, seq, k):
        return seq[k % len(seq)] if k is not None else rng.choice(seq)
    def _ang(rng, a, lo=-0.6, hi=0.6):
        return rng.uniform(lo, hi) if a is None else a
    def any_of(fns, col_list=None):
        def draw(doc, rng, x, y, s, a=None, k=None):
            f = _ch(rng, fns, k)
            ang = _ang(rng, a)
            if col_list is None:
                f(doc, rng, x, y, s, ang)
            else:
                f(doc, x, y, s, ang, _ch(rng, col_list, None if k is None else k // len(fns) + k))
        return draw
    def school_draw(doc, rng, x, y, s, a=None, k=None):
        _ch(rng, school.ITEMS, k)(doc, rng, x, y, s, _ang(rng, a, -math.pi, math.pi), _ch(rng, school.BRIGHT, k))
    def balls(doc, rng, x, y, s, a=None, k=None):
        _ch(rng, sports.BALLS, k)(doc, x, y, s * 0.42, _ang(rng, a, 0, math.tau))
    def gaming_draw(doc, rng, x, y, s, a=None, k=None):
        n = len(gaming.PADS)
        if (k is None and rng.random() < 0.35) or (k is not None and k % (n + 1) == n):
            gaming.sprite(doc, _ch(rng, list(gaming.SPRITES), None if k is None else k // (n + 1)), x, y, s * 0.07)
        else:
            _ch(rng, gaming.PADS, k)(doc, x, y, s, _ang(rng, a, -0.5, 0.5), _ch(rng, gaming.NEON, k))
    def music_draw(doc, rng, x, y, s, a=None, k=None):
        f = _ch(rng, [music._guitar, music._headphones, music._mic, music._keys, None], k)
        if f:
            f(doc, x, y, s, _ang(rng, a), _ch(rng, ["#FF7043", "#26A69A", "#FFCA28", "#7E57C2", "#EC407A"], k))
        else:
            music._note(doc, x, y, s * 0.15, _ch(rng, ["#37474F", "#7E57C2"], k), _ch(rng, [0, 1], k))
    def kawaii_draw(doc, rng, x, y, s, a=None, k=None):
        kind, col, emo = _ch(rng, kawaii.KINDS, k), _ch(rng, kawaii.PASTEL, k), _ch(rng, kawaii.EMOTIONS, k)
        def d(dd):
            fx, fy, fs = kawaii.body(dd, "Characters", kind, x, y, s * 0.8, col)
            kawaii.face(dd, "Characters", fx, fy, fs, emo, col)
        kawaii._sticker(doc, "Characters", d, s * 0.03)
    def hearts_draw(doc, rng, x, y, s, a=None, k=None):
        col = _ch(rng, ["#E63946", "#FF4D6D", "#C9184A", "#FF8FA3", "#B5179E"], k)
        retro._sketch_heart(doc, rng, x, y, s * 0.75, col, mix(col, "#FFFFFF", 0.55) if rng.random() < 0.6 else None, _ang(rng, a, -0.4, 0.4))
    def fruit_draw(doc, rng, x, y, s, a=None, k=None):
        fr = [food.lemon, food.lemon, food.watermelon, food.strawberry, food.cherries, food.avocado]
        if k is not None:
            fr = fr[1:]
        _ch(rng, fr, k)(doc, rng, x, y, s, _ang(rng, a))
    def coffee_draw(doc, rng, x, y, s, a=None, k=None):
        kk = rng.random() if k is None else (0.2, 0.5, 0.9)[k % 3]
        if kk < 0.4:
            food.coffee_cup(doc, rng, x, y, s, 0 if a is None else a)
        elif kk < 0.75:
            ang = rng.uniform(0, math.pi) if a is None else a + math.pi / 4
            r = s * 0.25
            doc.add("Beans", Shape(ellipse(x, y, r, r * 0.68, ang), fill="#8D6E63"))
            doc.add("Beans", Shape(smooth_open([(x - math.cos(ang) * r * 0.8, y - math.sin(ang) * r * 0.8), (x + math.sin(ang) * r * 0.15, y - math.cos(ang) * r * 0.15),
                                                (x + math.cos(ang) * r * 0.8, y + math.sin(ang) * r * 0.8)]), stroke="#4E342E", width=r * 0.12, cap="round"))
        else:
            food.croissant(doc, rng, x, y, s * 0.8, _ang(rng, a, -0.5, 0.5))
    light = ["#FFF8E7", "#FDEBD3", "#E8F4F8", "#FFF0F3", "#F3EFE6", "#FFFFFF", "#F1F8E9", "#F3E5F5", "#E3F2FD"]
    from . import finance2 as f2

    def money_draw(doc, rng, x, y, s, a=None, k=None):
        if (k is None and rng.random() < 0.6) or (k is not None and k % 3 != 2):
            f2._note(doc, x, y, s * 0.95, _ang(rng, a, -0.7, 0.7), "#85BB65", "#3E5F2F")
        else:
            f2._coin(doc, x, y, s * 0.2, "#F2B705", "#C98A00", "rings", 1.0)

    def crypto_draw(doc, rng, x, y, s, a=None, k=None):
        face, edge = _ch(rng, f2.COIN_COLS, k)
        f2._coin(doc, x, y, s * 0.38, face, edge, _ch(rng, ["hex", "network", "rings", "bars", "chain"], k), 1.0)
    return {
        "d_money": (money_draw, "Money", ["banknotes", "dollar bills", "gold coins", "cash"], ["money", "finance", "wealth", "savings"],
                    ["#F1F8E9", "#FFFFFF", "#FFFDE7", "#E8F5E9"]),
        "d_crypto": (crypto_draw, "Crypto Coins", ["crypto coins", "tokens", "digital currency", "blockchain"], ["cryptocurrency", "fintech", "web3", "crypto"],
                     ["#0F172A", "#111827", "#F8FAFC", "#1E1B4B"]),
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
        size = S(T * rng.uniform(0.19, 0.26))              # motifs big enough to read when the tile repeats
        mode = _pick_layout(rng)
        pts = _place(rng, T, spacing(size * 1.15), count(200, 3, 1000), mode)
        tmp = Doc(T, T, bg)
        dot = rng.choice(["#FFB3C1", "#FFD166", "#8ECAE6", "#B8E0D2", "#CDB4DB"]) if mode == "ditsy" else None
        for (x, y, k, a, filler) in pts:
            if filler:
                tmp.add("Fillers", Shape(circle(x, y, size * 0.07), fill=dot))
            else:
                draw(tmp, rng, x, y, size * (0.92 if k is not None else 1), a, k)
        tile = [sh for _, shapes in tmp.layers for sh in shapes]
        doc = Doc(W, H, bg)
        _repeat(doc, "Pattern", _wrap(tile, T), T, rx, ry)
        return doc, _info(name, subject, motifs, tags + ["doodles", "cute", "fabric", "wrapping paper"], [bg], bg, reps, mode)
    gen.__name__ = name
    return gen


GENERATORS = {"animals": animals, "memphis": memphis, "boho": boho, "argyle": argyle, "circuit": circuit, "gingham": gingham, "plaid": plaid, "stripes": stripes, "seigaiha": seigaiha, "scatter": scatter, "floral": floral, "polka": polka, "chevron": chevron, "scales": scales,
              "waves": wave_lines, "hexagon": hexagon, "terrazzo": terrazzo, "triangles": triangles}
GENERATORS.update({"checker": checker, "wavy_checker": wavy_checker, "houndstooth": houndstooth, "herringbone": herringbone,
                   "quatrefoil": quatrefoil, "truchet": truchet, "bauhaus": bauhaus, "retro_daisy": retro_daisy,
                   "leopard": leopard, "cow": cow, "zebra": zebra})
GENERATORS.update({k: _doodle_pattern(k) for k in STYLES if k.startswith("d_")})

from . import patterns3 as _p3     # noqa: E402  roses, monstera, braided leaves, scribbles, butterflies
STYLES.update(_p3.STYLES)
GENERATORS.update(_p3.GENERATORS)

from . import patterns4 as _p4     # noqa: E402  lemons, mushrooms, line faces, celestial
STYLES.update(_p4.STYLES)
GENERATORS.update(_p4.GENERATORS)

from . import art7 as _a7p      # noqa: E402  coquette bows
STYLES["coquette"] = "Coquette bows and pearls"
GENERATORS["coquette"] = _a7p.coquette

from . import heartpat as _hp   # noqa: E402  seamless heart patterns
STYLES.update(_hp.STYLES)
GENERATORS.update(_hp.GENERATORS)


def _valentine(k):
    def gen(rng, W, H, pal=None):
        from .valentines import PATTERN_GEN
        return PATTERN_GEN[k](rng, W, H, pal)
    return gen


for _k, _label in (("cherry_bows", "Cherries and ribbon bows"), ("love_mail", "Love letters and kisses"), ("berry_hearts", "Heart strawberries"), ("rose_birds", "Roses and love birds"), ("folk_print", "Block print folk hearts")):
    STYLES[_k], GENERATORS[_k] = _label, _valentine(_k)


def _late6(k):                                                                # loaded when first drawn: it leans on modules that need this one
    def gen(rng, W, H, pal=None):
        from . import retro3d, patterns6  # noqa: F401
        return patterns6.GENERATORS[k](rng, W, H, pal)
    return gen


for _k, _label in (("stem_leaves", "Mid-century stems with leaves and pods"), ("swirl_blooms", "Cut paper flowers with spirals"), ("paisley_party", "Psychedelic paisley drops"), ("seventies_overprint", "Seventies shapes in see-through inks"), ("wiggle_scraps", "Outlined paper scraps")):
    STYLES[_k], GENERATORS[_k] = _label, _late6(_k)


from . import xmas as _xmas  # noqa: E402
STYLES["xmas_pattern"] = "Christmas seamless pattern"
GENERATORS["xmas_pattern"] = _xmas.pattern

from . import japan as _japan  # noqa: E402
STYLES["wagara"] = "Traditional Japanese patterns (asanoha, shippo, kikko, yagasuri...)"
GENERATORS["wagara"] = _japan.wagara


from . import trends2 as _t2  # noqa: E402
STYLES["harlequin"] = "Harlequin and argyle diamonds"
GENERATORS["harlequin"] = _t2.harlequin


from . import trends4 as _t4  # noqa: E402
STYLES["islamic_pattern"] = "Islamic geometric star pattern"
GENERATORS["islamic_pattern"] = _t4.islamic_pattern


def _xmas_quilt(rng, W, H, pal):
    from .xmas2 import xmas_quilt
    return xmas_quilt(rng, W, H, pal)


STYLES["xmas_quilt"] = "Mid-century Christmas geometric patchwork"
GENERATORS["xmas_quilt"] = _xmas_quilt


from . import retro3d as _r3  # noqa: E402,F401  (loaded first: its parts import each other)
from . import geoart54 as _g54  # noqa: E402
STYLES.update(_g54.TILES)
GENERATORS.update(_g54.TILE_GEN)
from . import bricks2 as _bricks2  # noqa: E402
STYLES.update(_bricks2.TILES)
GENERATORS.update(_bricks2.TILE_GEN)
