"""More seamless patterns: line-art roses, monstera leaves, braided leaves, scribble circles and butterflies.
Tone on tone (one colour, a shade darker) or two colours, like a coordinated pattern collection."""
import math

from .core import Doc, Shape, Path, circle, ellipse, polygon, smooth_open, smooth_closed, shade, mix, luminance, contrast
from .params import S, count, spacing
from .patterns import _setup, _place, _wrap, _repeat, _info


def _two(rng, pal):
    """(background, ink): tone on tone, or the palette's background and its strongest colour."""
    if rng.random() < 0.45:
        base = rng.choice([c for c in pal.colors if 0.12 < luminance(c) < 0.8] or pal.colors)
        return base, shade(base, -0.18) if luminance(base) > 0.3 else shade(base, 0.25)
    bg = pal.bg
    ink = max(pal.colors, key=lambda c: contrast(c, bg))
    return bg, ink


def _rot(pts, x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]


def _rose(x, y, r, a, rng, ink, w):
    """A line-art rose seen from above: a tight bud, cupped petals curling round it, and a scalloped outer edge."""
    out = []
    sp = [(math.cos(a + t * 0.7) * r * 0.035 * t, math.sin(a + t * 0.7) * r * 0.035 * t) for t in range(0, 9)]
    out.append(Shape(smooth_open([(x + px, y + py) for px, py in sp]), stroke=ink, width=w))
    for i in range(5):                                          # petals: arcs that open wider and turn as they go out
        rr = r * (0.22 + 0.15 * i)
        a0 = a + i * 2.1 + rng.uniform(-0.3, 0.3)
        span = math.radians(rng.uniform(170, 230))
        ox, oy = math.cos(a0 + 1.5) * r * 0.05 * i, math.sin(a0 + 1.5) * r * 0.05 * i
        pts = [(x + ox + math.cos(a0 + span * t / 10) * rr, y + oy + math.sin(a0 + span * t / 10) * rr * 0.95) for t in range(11)]
        out.append(Shape(smooth_open(pts), stroke=ink, width=w))
    edge = []                                                   # scalloped outline of the outer petals
    lobes = 5
    for t in range(lobes * 6):
        ang = a + math.tau * t / (lobes * 6)
        bump = 1 + 0.07 * math.cos(ang * lobes - a * lobes)
        edge.append((x + math.cos(ang) * r * bump, y + math.sin(ang) * r * bump * 0.95))
    out.append(Shape(smooth_closed(edge, 0.5), stroke=ink, width=w))
    return out


def rose_lines(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    bg, ink = _two(rng, pal)
    size = S(T * rng.uniform(0.14, 0.18))
    pts = _place(rng, T, spacing(size * 1.55), count(160, 4, 700), "tossed")
    w = size * 0.03
    tile = []
    for (x, y, k, a, filler) in pts:
        r = size * (rng.uniform(0.8, 1.15) if not filler else 0.6)
        tile.append(Shape(circle(x, y, r * 1.02), fill=bg))       # each rose covers the ones behind it
        tile += _rose(x, y, r, rng.uniform(0, math.tau), rng, ink, w)
    doc = Doc(W, H, bg)
    _repeat(doc, "Roses", _wrap(tile, T), T, rx, ry)
    return doc, _info("rose_lines", "Line Art Roses", ["roses", "rose line art", "flowers", "floral outline"],
                      ["floral", "romantic", "line art", "tone on tone", "elegant", "wedding", "valentine"], [ink], bg, reps)


def _monstera(x, y, L, a, rng):
    """A monstera leaf: a long heart shape with a pointed tip, deep narrow slits cut in from the edge and a midrib."""
    # heart shaped: two rounded lobes either side of the stem notch, widest low down, narrowing to a pointed tip
    half = [(0, -0.06), (0.1, 0.06), (0.3, 0.1), (0.48, -0.05), (0.55, -0.3), (0.5, -0.6), (0.36, -0.85), (0.17, -1.02), (0, -1.12)]

    def width_at(yy):                                           # half width of the leaf at height yy (negative up)
        for (x0, y0), (x1, y1) in zip(half, half[1:]):
            if y1 <= yy <= y0:
                return x0 + (x1 - x0) * (yy - y0) / ((y1 - y0) or 1)
        return 0.0
    outline = [(px * L, py * L) for px, py in half] + [(-px * L, py * L) for px, py in reversed(half[1:-1])]
    leaf = smooth_closed(_rot(outline, x, y, a), 0.5)
    slits = []
    for side in (-1, 1):
        for k in range(rng.randint(4, 5)):
            t = 0.12 + 0.17 * k
            if t > 0.92:
                break
            sy = -t * L + 0.05 * L                              # from just past this leaf's own edge in to the midrib
            sx = side * (width_at(sy / L) * 0.97) * L
            ix, iy = side * 0.1 * L, -(t + 0.1) * L
            wd = 0.028 * L
            slits.append(_rot([(sx, sy - wd * 1.3), (ix, iy - wd * 0.25), (ix, iy + wd * 0.25), (sx, sy + wd * 1.3)], x, y, a))
    vein = _rot([(0, 0.25 * L), (0, -1.0 * L)], x, y, a)        # the midrib runs on down as the stalk
    return leaf, slits, vein


def monstera_leaves(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    bg, ink = _two(rng, pal)
    size = S(T * rng.uniform(0.3, 0.38))
    pts = _place(rng, T, spacing(size * 0.55), count(120, 3, 400), "tossed")
    tile = []
    for (x, y, k, a, filler) in pts:
        L = size * rng.uniform(0.8, 1.15)
        leaf, slits, vein = _monstera(x, y, L, rng.uniform(0, math.tau), rng)
        group = [Shape(leaf, fill=ink, stroke=bg, width=size * 0.012)]
        group += [Shape(polygon(sl), fill=bg) for sl in slits]
        group.append(Shape(polygon(vein, closed=False), stroke=bg, width=size * 0.02))
        x0, y0, x1, y1 = group[0].bbox()
        for dx in [0.0] + ([T] if x0 < 0 else []) + ([-T] if x1 > T else []):     # a leaf over the edge is copied whole
            for dy in [0.0] + ([T] if y0 < 0 else []) + ([-T] if y1 > T else []):
                tile += [g.moved(dx, dy) if (dx or dy) else g for g in group]
    doc = Doc(W, H, bg)
    _repeat(doc, "Leaves", tile, T, rx, ry)
    return doc, _info("monstera_leaves", "Monstera Leaves", ["monstera", "tropical leaves", "palm leaves", "jungle"],
                      ["tropical", "botanical", "summer", "jungle", "modern", "nature", "bold"], [ink], bg, reps)


def leaf_braid(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    bg, ink = _two(rng, pal)
    ncol = rng.choice([3, 4, 5])
    nrow = ncol * 2
    cw, rh = T / ncol, T / nrow
    tile = []
    for c in range(ncol):
        x0 = (c + 0.5) * cw
        for r in range(-1, nrow + 1):
            for side in (-1, 1):
                y = (r + (0.5 if side > 0 else 0)) * rh
                L, wd = cw * 0.62, rh * 0.42
                a = -math.pi / 2 + side * 0.75
                shape = [(0, 0), (L * 0.35, -wd), (L, -wd * 0.15), (L * 1.05, 0), (L, wd * 0.15), (L * 0.35, wd * 0.5)]
                tile.append(Shape(smooth_closed(_rot(shape, x0, y + rh * 0.4, a), 0.5), fill=ink))
    doc = Doc(W, H, bg)
    _repeat(doc, "Leaves", _wrap(tile, T), T, rx, ry)
    return doc, _info("leaf_braid", "Braided Leaves", ["leaves", "fern", "braid", "leaf stripes"],
                      ["botanical", "organic", "nature", "flowing", "modern", "textile"], [ink], bg, reps)


def scribble_circles(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    bg, ink = _two(rng, pal)
    if luminance(bg) < 0.5 and rng.random() < 0.6:
        bg, ink = "#FFFFFF", bg
    size = S(T * rng.uniform(0.07, 0.1))
    pts = _place(rng, T, spacing(size * 2.6), count(150, 4, 600), "tossed")
    tile = []
    for (x, y, k, a, filler) in pts:
        r = size * (rng.uniform(0.5, 1.4) if not filler else 0.4)
        for loop in range(rng.randint(3, 6)):                  # loops drawn round and round, never quite the same
            ox, oy = rng.uniform(-0.12, 0.12) * r, rng.uniform(-0.12, 0.12) * r
            rr = r * rng.uniform(0.85, 1.05)
            sq = rng.uniform(0.82, 1.0)
            a0 = rng.uniform(0, math.tau)
            pts_ = [(x + ox + math.cos(a0 + t * math.tau / 14) * rr * (1 + rng.uniform(-0.05, 0.05)),
                     y + oy + math.sin(a0 + t * math.tau / 14) * rr * sq) for t in range(15)]
            tile.append(Shape(smooth_open(pts_), stroke=ink, width=size * rng.uniform(0.05, 0.1)))
    doc = Doc(W, H, bg)
    _repeat(doc, "Scribbles", _wrap(tile, T), T, rx, ry)
    return doc, _info("scribble_circles", "Scribble Circles", ["scribbles", "hand drawn circles", "doodle rings", "brush loops"],
                      ["hand drawn", "abstract", "sketchy", "playful", "doodle", "modern", "brush"], [ink], bg, reps)


def _butterfly(x, y, s, a):
    up = [(0.02, -0.05), (0.2, -0.55), (0.62, -0.98), (1.05, -0.88), (1.0, -0.4), (0.6, -0.05)]
    lo = [(0.02, 0.05), (0.45, 0.05), (0.78, 0.35), (0.65, 0.78), (0.32, 0.72), (0.12, 0.4)]
    out = []
    for side in (-1, 1):
        for wing in (up, lo):
            out.append(smooth_closed(_rot([(side * px * s, py * s) for px, py in wing], x, y, a), 0.45))
    out.append(smooth_closed(_rot([(0, -0.45 * s), (0.07 * s, 0), (0, 0.6 * s), (-0.07 * s, 0)], x, y, a), 0.4))
    return out


def _antennae(x, y, s, a):
    return [smooth_open(_rot([(0, -0.4 * s), (side * 0.12 * s, -0.75 * s), (side * 0.3 * s, -0.9 * s)], x, y, a)) for side in (-1, 1)]


def butterflies(rng, W, H, pal):
    T, rx, ry, reps = _setup(rng, W, H)
    bg, ink = _two(rng, pal)
    size = S(T * rng.uniform(0.06, 0.09))
    pts = _place(rng, T, spacing(size * 2.2), count(200, 4, 900), "tossed")
    tile = []
    for (x, y, k, a, filler) in pts:
        s = size * (rng.uniform(0.6, 1.4) if not filler else 0.45)
        ang = rng.uniform(-0.7, 0.7)
        for part in _butterfly(x, y, s, ang):
            tile.append(Shape(part, fill=ink))
        for part in _antennae(x, y, s, ang):
            tile.append(Shape(part, stroke=ink, width=s * 0.05))
    doc = Doc(W, H, bg)
    _repeat(doc, "Butterflies", _wrap(tile, T), T, rx, ry)
    return doc, _info("butterflies", "Butterflies", ["butterflies", "butterfly silhouettes", "flying butterflies"],
                      ["spring", "nature", "feminine", "garden", "tone on tone", "whimsical", "summer"], [ink], bg, reps)


STYLES = {"rose_lines": "Line art roses", "monstera_leaves": "Monstera leaves", "leaf_braid": "Braided leaves",
          "scribble_circles": "Scribble circles", "butterflies": "Butterflies"}
GENERATORS = {"rose_lines": rose_lines, "monstera_leaves": monstera_leaves, "leaf_braid": leaf_braid,
              "scribble_circles": scribble_circles, "butterflies": butterflies}
