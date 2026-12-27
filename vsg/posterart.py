"""Poster-style op art (general techniques from screen-print and riso posters, no particular works):
  grain_burst     - rays from a centre cut into blocks of poster colours, each block grained into its neighbour; line marks
  grain_chevrons  - stacked zigzag rows of diagonal colour stripes meeting as chevrons, sprayed grain, starbursts in the gaps
  gradient_mosaic - the page split into many cells and thin strips, each a soft stepped gradient between two colours
  nested_bands    - two sets of nested rounded bands (teardrop squares) overlapping, the overlaps printed darker
  veil_bars       - tall overlapping bars of see-through ink, mixing where they cross, fading to paper at the foot
  folded_ribbons  - ribbons folding back and forth down the page, each fold a stepped rainbow gradient"""
import math

from . import anim
from .core import Doc, Shape, Path, polygon, mix
from .refs7 import _info
from .retro3d import seal, _blend
from .overprint import _union, _polys, _clip, _to_path, _regions, SC
from .spectrum import _ramp

CREAM = "#FBF6EC"
POSTER_SETS = [["#FF4A1C", "#FFD60A", "#0A5CFF", "#F7A1D4", "#9BD7F2", "#111111"],
               ["#E63946", "#F1C453", "#2A9D8F", "#264653", "#F4A3A8", "#A8DADC"],
               ["#FF5D8F", "#FFB703", "#3A86FF", "#8338EC", "#06D6A0", "#1B1B1E"],
               ["#D7263D", "#F46036", "#2E294E", "#1B998B", "#C5D86D", "#F2E3BC"]]


def _poly_int(pts):
    return _polys([pts])


def _inside(pt, polys):
    import pyclipper as pc
    p = (int(pt[0] * SC), int(pt[1] * SC))
    return any(pc.PointInPolygon(p, q) != 0 for q in polys)


def _dots(points, s):
    p = Path()
    for x, y in points:
        p.M(x - s, y - s)
        p.L(x + s, y - s)
        p.L(x + s, y + s)
        p.L(x - s, y + s)
        p.Z()
    return p


def _grain(rng, polys, bbox, density, n):
    """Up to n points inside polys, kept with probability density(x, y)."""
    x0, y0, x1, y1 = bbox
    out = []
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if rng.random() < density(x, y) and _inside((x, y), polys):
            out.append((x, y))
    return out


def _bbox(polys):
    xs = [p[0] / SC for q in polys for p in q]
    ys = [p[1] / SC for q in polys for p in q]
    return min(xs), min(ys), max(xs), max(ys)


def _dither_layer(doc, layer, W, H, items, rng, cols_n):
    """Dithered gradients: items are (cell polygons, colour, t(X, Y)) with t 1 where the colour is solid and 0 where it is gone.
    Each cell is laid on a fine pixel grid; a pixel takes the colour where t beats a threshold (grain noise or ordered Bayer),
    so the colour fades across the cell as a real dithered gradient. Pixels in a row are merged into runs."""
    import numpy as np
    import pyclipper as pc
    from PIL import Image, ImageDraw
    from .retro3d import BAYER
    px = W / cols_n
    rows = int(math.ceil(H / px))
    yy, xx = np.mgrid[0:rows, 0:cols_n]
    X, Y = (xx + 0.5) * px, (yy + 0.5) * px
    if rng.random() < 0.3:
        th = np.tile(BAYER, (rows // 8 + 1, cols_n // 8 + 1))[:rows, :cols_n]
    else:
        th = np.random.default_rng(rng.randrange(1 << 30)).random((rows, cols_n))
    out = np.full((rows, cols_n), -1, int)
    colours = []
    for polys, col, tf in items:
        img = Image.new("L", (cols_n, rows), 0)
        d = ImageDraw.Draw(img)
        for q in sorted(polys, key=lambda q: not pc.Orientation(q)):
            d.polygon([(x / SC / px, y / SC / px) for x, y in q], fill=255 if pc.Orientation(q) else 0)
        t = np.clip(tf(X, Y), 0, 1)
        hit = (np.array(img) > 0) & (t > th)
        if col not in colours:
            colours.append(col)
        out[hit] = colours.index(col)
    for ci, col in enumerate(colours):
        p = Path()
        n = 0
        for r in range(rows):
            row = (out[r] == ci).astype(np.int8)
            if not row.any():
                continue
            idx = np.flatnonzero(np.diff(np.concatenate(([0], row, [0]))))
            for a, b in zip(idx[::2], idx[1::2]):
                x0, x1, y0 = a * px, b * px, r * px
                p.M(x0, y0)
                p.L(x1, y0)
                p.L(x1, y0 + px)
                p.L(x0, y0 + px)
                p.Z()
                n += 1
        if n:
            doc.add(layer, Shape(p, fill=col, evenodd=True))


def _star(doc, layer, cx, cy, r, n, col, lw):
    for k in range(n):
        a = math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        doc.add(layer, Shape(polygon([(cx - c * r - s * lw, cy - s * r + c * lw), (cx + c * r - s * lw, cy + s * r + c * lw),
                                      (cx + c * r + s * lw, cy + s * r - c * lw), (cx - c * r + s * lw, cy - s * r - c * lw)]), fill=col))


def _rings(doc, layer, cx, cy, r, n, col, lw):
    for k in range(n):
        rr = r * (1 - k / n)
        o = [(cx + rr * math.cos(q * math.pi / 60), cy + rr * math.sin(q * math.pi / 60)) for q in range(121)]
        i = [(cx + (rr - lw) * math.cos(q * math.pi / 60), cy + (rr - lw) * math.sin(q * math.pi / 60)) for q in range(121)][::-1]
        doc.add(layer, Shape(polygon(o + i), fill=col))


MARKS = ["rings", "sparkle", "dots", "target", "plus", "moon", "squiggle", "spiral", "star", "flower", "burst"]


def _mark(doc, layer, kind, cx, cy, r, col, lw):
    """A small ornament for empty space."""
    circ = lambda R, n=72: [(cx + R * math.cos(q * 2 * math.pi / n), cy + R * math.sin(q * 2 * math.pi / n)) for q in range(n + 1)]  # noqa: E731
    ring = lambda R: circ(R) + circ(R - lw * 1.6)[::-1]                                                                                  # noqa: E731
    if kind == "burst":
        _star(doc, layer, cx, cy, r, 14, col, lw)
    elif kind == "rings":
        _rings(doc, layer, cx, cy, r, 4, col, lw * 2)
    elif kind == "sparkle":                                  # a four point sparkle with curved sides
        pts = []
        for k in range(4):
            a = k * math.pi / 2
            for q in range(13):
                t = q / 12
                ang = a + t * math.pi / 2
                rr = r * (1 - math.sin(t * math.pi) * 0.82)
                pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        doc.add(layer, Shape(polygon(pts), fill=col))
    elif kind == "dots":                                     # a small grid of dots
        for i in range(-2, 3):
            for j in range(-2, 3):
                if i * i + j * j <= 5:
                    d = r * 0.12
                    doc.add(layer, Shape(polygon([(cx + i * r * 0.42 + d * math.cos(q * math.pi / 9), cy + j * r * 0.42 + d * math.sin(q * math.pi / 9))
                                                  for q in range(18)]), fill=col))
    elif kind == "target":
        doc.add(layer, Shape(polygon(ring(r)), fill=col))
        doc.add(layer, Shape(polygon(circ(r * 0.32, 36)), fill=col))
    elif kind == "plus":
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if (i + j) % 2 == 0:
                    x, y, a = cx + i * r * 0.62, cy + j * r * 0.62, r * 0.24
                    for qx, qy in ((a, lw * 1.3), (lw * 1.3, a)):
                        doc.add(layer, Shape(polygon([(x - qx, y - qy), (x + qx, y - qy), (x + qx, y + qy), (x - qx, y + qy)]), fill=col))
    elif kind == "moon":
        import pyclipper as pc
        R = _clip(_poly_int(circ(r)), _poly_int([(x + r * 0.45, y - r * 0.25) for x, y in circ(r * 0.85)]), pc.CT_DIFFERENCE)
        if R:
            doc.add(layer, Shape(evenodd=True, path=_to_path(R), fill=col))
    elif kind == "squiggle":
        top = [(cx - r + 2 * r * q / 60, cy + r * 0.35 * math.sin(q / 60 * 3 * 2 * math.pi)) for q in range(61)]
        doc.add(layer, Shape(polygon(top + [(x, y + lw * 2.4) for x, y in top[::-1]]), fill=col))
    elif kind == "spiral":
        pts_o, pts_i = [], []
        for q in range(200):
            t = q / 199
            a = t * 3 * 2 * math.pi
            rr = r * t
            pts_o.append((cx + (rr + lw) * math.cos(a), cy + (rr + lw) * math.sin(a)))
            pts_i.append((cx + max(0, rr - lw) * math.cos(a), cy + max(0, rr - lw) * math.sin(a)))
        doc.add(layer, Shape(polygon(pts_o + pts_i[::-1]), fill=col))
    elif kind == "star":                                     # a solid five point star
        doc.add(layer, Shape(polygon([(cx + (r if k % 2 == 0 else r * 0.42) * math.cos(-math.pi / 2 + k * math.pi / 5),
                                       cy + (r if k % 2 == 0 else r * 0.42) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]),
                             fill=col))
    else:                                                    # flower: petals round a centre
        for k in range(8):
            a = k * math.pi / 4
            px, py = cx + r * 0.55 * math.cos(a), cy + r * 0.55 * math.sin(a)
            doc.add(layer, Shape(polygon([(px + r * 0.32 * math.cos(q * math.pi / 9), py + r * 0.32 * math.sin(q * math.pi / 9))
                                          for q in range(18)]), fill=col))
        doc.add(layer, Shape(polygon(circ(r * 0.22, 36)), fill=col))


def _pick_marks(rng, cols):
    kinds = rng.sample(MARKS, rng.choice([1, 1, 2]))
    col = "#111111" if rng.random() < 0.5 else rng.choice(cols)
    return kinds, col


# ---------------------------------------------------------------- grainy ray burst
def grain_burst(rng, W, H, pal=None):
    import pyclipper as pc
    cols = rng.choice(POSTER_SETS)
    doc = Doc(W, H, CREAM)
    for ln in ("Rays", "Grain", "Marks"):
        doc.layer(ln)
    m = min(W, H)
    cx, cy = W / 2, H / 2
    D = math.hypot(W, H)
    n = rng.choice([20, 24, 28, 32])
    a0 = rng.uniform(0, 2 * math.pi / n)
    bowtie = rng.random() < 0.6
    gap = math.radians(rng.uniform(14, 22))
    zoning = rng.choice(["columns", "columns", "columns", "rings"])
    nz = rng.choice([3, 4])
    if zoning == "columns":                                  # cuts spaced like receding walls: the blocks read as a 3D tunnel
        g = rng.uniform(1.2, 1.5)
        first = W / 2 * (g - 1) / (g ** nz - 1)
        bounds = [0.0]
        for k in range(nz):
            bounds.append(bounds[-1] + first * g ** k)
        bounds[-1] = W
        zones = []
        for z in range(nz):
            a_, b_ = bounds[z], bounds[z + 1]
            fw = (b_ - a_) * rng.uniform(0.9, 1.25)
            zones.append((z, _poly_int([(cx + a_, -10), (cx + b_, -10), (cx + b_, H + 10), (cx + a_, H + 10)]) +
                          _poly_int([(cx - b_, -10), (cx - a_, -10), (cx - a_, H + 10), (cx - b_, H + 10)]),
                          (lambda a2, f2: (lambda X, Y: 1 - (abs(X - cx) - a2) / f2))(a_, fw)))
    else:
        g = rng.uniform(1.4, 1.7)
        first = D / 2 * (g - 1) / (g ** nz - 1)
        radii = [0.0]
        for k in range(nz):
            radii.append(radii[-1] + first * g ** k)
        radii[-1] = D
        zones = []
        for z in range(nz):
            r0, r1 = radii[z], radii[z + 1]
            S = _poly_int([(cx + r1 * math.cos(q * math.pi / 90), cy + r1 * math.sin(q * math.pi / 90)) for q in range(180)])
            if r0 > 0:
                S = _clip(S, _poly_int([(cx + r0 * math.cos(q * math.pi / 90), cy + r0 * math.sin(q * math.pi / 90)) for q in range(180)]),
                          pc.CT_DIFFERENCE)
            fw = (min(r1, m) - r0) * rng.uniform(0.9, 1.25) + 1
            zones.append((z, S, (lambda r2, f2: (lambda X, Y: 1 - (((X - cx) ** 2 + (Y - cy) ** 2) ** 0.5 - r2) / f2))(r0, fw)))
    page = _poly_int([(0, 0), (W, 0), (W, H), (0, H)])
    colour = {}
    items = []
    for i in range(n):
        a, b = a0 + 2 * math.pi * i / n, a0 + 2 * math.pi * (i + 1) / n
        mid = (a + b) / 2
        if bowtie and abs(math.cos(mid)) < math.sin(gap):
            continue                                         # the empty wedges above and below the centre
        wedge = _poly_int([(cx, cy), (cx + D * math.cos(a), cy + D * math.sin(a)), (cx + D * math.cos(b), cy + D * math.sin(b))])
        for z, Z, tf in zones:
            cell = _clip(_clip(wedge, Z, pc.CT_INTERSECTION), page, pc.CT_INTERSECTION)
            if not cell:
                continue
            avoid = {colour.get((i, z - 1)), colour.get((i - 1, z))}
            c = rng.choice([q for q in cols if q not in avoid] or cols)
            colour[(i, z)] = c
            doc.add("Rays", Shape(evenodd=True, path=_to_path(cell), fill=c))
            if z > 0 and rng.random() < 0.8:                  # the inner neighbour's colour fades out across this block
                items.append((cell, colour.get((i, z - 1)) or rng.choice(cols), tf))
    _dither_layer(doc, "Grain", W, H, items, rng, rng.choice([260, 320, 380]))
    if bowtie:
        kinds, col = _pick_marks(rng, cols)
        k2 = rng.choice(MARKS)
        _mark(doc, "Marks", kinds[0], cx, cy - m * 0.32, m * 0.06, col, m * 0.0018)
        _mark(doc, "Marks", k2, cx, cy + m * 0.32, m * 0.06, col, m * 0.0018)
    seal(doc, W, H)
    title = ("Grainy Retro Ray Burst Poster, Radiating Wedges Receding Like a 3D Tunnel, Bold Poster Colors with Dithered Grain Gradients, "
             "Mid Century Geometric Abstract Background")
    return doc, _info("grain_burst", "Grainy Ray Burst", title, ["Grainy Ray Burst", "Retro Sunburst Poster", "Grain Texture Rays"],
                      "Rays from a centre cut into blocks of poster colours, each block grained into its neighbour.",
                      ["sunburst", "rays", "radial", "grain", "grainy", "texture", "retro", "poster", "mid century", "geometric",
                       "abstract", "colorful", "screen print", "risograph", "background"], cols[:3], CREAM, element=False,
                      extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- grainy chevrons
def grain_chevrons(rng, W, H, pal=None):
    import pyclipper as pc
    cols = rng.choice(POSTER_SETS)
    seq = cols[:]
    rng.shuffle(seq)
    doc = Doc(W, H, CREAM)
    for ln in ("Stripes", "Grain", "Marks"):
        doc.layer(ln)
    m = min(W, H)
    rows = rng.choice([4, 5, 6])
    x0, x1 = W * 0.05, W * 0.95
    y0, y1 = H * 0.04, H * 0.96
    rh = (y1 - y0) / rows
    inset = (x1 - x0) * rng.uniform(0.2, 0.3)
    w = (x1 - x0) / rng.choice([14, 18, 22])
    shift = rh * rng.uniform(0.7, 1.3)
    left = [x0 + inset * (j % 2) for j in range(rows + 1)]
    right = [x1 - inset * ((j + 1) % 2) for j in range(rows + 1)]
    base = -shift - w * 4
    grains = []
    fade_p = rng.uniform(0.55, 0.8)
    for r in range(rows):
        ya, yb = y0 + r * rh, y0 + (r + 1) * rh
        row = _poly_int([(left[r], ya), (right[r], ya), (right[r + 1], yb), (left[r + 1], yb)])
        s = 1 if r % 2 == 0 else -1
        k = 0
        while base + k * w < W + shift + w * 4:
            xt = base + k * w
            xb = xt + s * shift
            st = _clip(_poly_int([(xt, ya), (xt + w, ya), (xb + w, yb), (xb, yb)]), row, pc.CT_INTERSECTION)
            if st:
                c = seq[k % len(seq)]
                doc.add("Stripes", Shape(evenodd=True, path=_to_path(st), fill=c))
                if rng.random() < fade_p:                    # a long dithered fade into a neighbouring colour along the stripe
                    other = seq[(k + rng.choice([-1, 1, 2])) % len(seq)]
                    span = rh * rng.uniform(0.75, 1.1)
                    if rng.random() < 0.5:
                        grains.append((st, other, lambda X, Y, ya=ya, span=span: 1 - (Y - ya) / span))
                    else:
                        grains.append((st, other, lambda X, Y, yb=yb, span=span: 1 - (yb - Y) / span))
            k += 1
        base += s * shift
    _dither_layer(doc, "Grain", W, H, grains, rng, rng.choice([380, 460]))
    kinds, ink = _pick_marks(rng, cols)
    for j in range(rows + 1):                                 # starbursts in the gaps the zigzag leaves
        if rng.random() < 0.25:
            continue
        r_ = inset * rng.uniform(0.18, 0.28)
        y = y0 + j * rh
        y = min(max(y, y0 + r_ * 1.2), y1 - r_ * 1.2)
        kind = kinds[j % len(kinds)]
        _mark(doc, "Marks", kind, x0 + inset * 0.45 if j % 2 == 1 else x1 - inset * 0.45, y, r_, ink, m * 0.0018)
    seal(doc, W, H)
    title = ("Grainy Zigzag Chevron Stripes Poster, Bold Retro Colors with Dithered Grain Gradients and Little Retro Symbols, "
             "Screen Print Style Geometric Abstract Art")
    return doc, _info("grain_chevrons", "Grainy Chevron Stripes", title, ["Grainy Chevron Stripes", "Zigzag Stripe Poster", "Retro Chevron Grain"],
                      "Zigzag rows of diagonal colour stripes meeting as chevrons, with sprayed grain and starbursts.",
                      ["chevron", "zigzag", "stripes", "grain", "grainy", "texture", "retro", "poster", "geometric", "abstract",
                       "colorful", "screen print", "starburst", "70s", "art"], cols[:3], CREAM, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- gradient mosaic
GRAD_COLS = ["#FF3D7F", "#FF9E1B", "#FFE14D", "#C6F24E", "#36D6E7", "#3B5BFF", "#8E5CFF", "#F4F4FF", "#FF6B4A", "#B8E1FF",
             "#E9D5FF", "#FFFFFF", "#D61F6A", "#1E2BD8"]


def gradient_mosaic(rng, W, H, pal=None):
    doc = Doc(W, H, "#FFFFFF")
    doc.layer("Cells")
    cells = [(0.0, 0.0, float(W), float(H))]
    target = rng.randint(28, 60)
    minside = min(W, H) * 0.05
    while len(cells) < target:
        cells.sort(key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
        x0, y0, x1, y1 = cells.pop()
        f = rng.choice([0.5, 1 / 3, 2 / 3, 0.25, 0.75, 0.4, 0.6])
        if (x1 - x0) > (y1 - y0) * rng.uniform(0.7, 1.4) and (x1 - x0) * min(f, 1 - f) > minside:
            xm = x0 + (x1 - x0) * f
            cells += [(x0, y0, xm, y1), (xm, y0, x1, y1)]
        elif (y1 - y0) * min(f, 1 - f) > minside:
            ym = y0 + (y1 - y0) * f
            cells += [(x0, y0, x1, ym), (x0, ym, x1, y1)]
        else:
            cells.insert(0, (x0, y0, x1, y1))
            break
    steps = rng.choice([14, 18, 24]) * 6

    def grad(x0, y0, x1, y1, vertical):
        stops = rng.sample(GRAD_COLS, rng.choice([2, 2, 3]))
        ramp = _ramp(stops, steps)
        L = (y1 - y0) if vertical else (x1 - x0)
        e = L / steps * 0.04
        for k in range(steps):
            a, b = L * k / steps, L * (k + 1) / steps + e
            pts = [(x0, y0 + a), (x1, y0 + a), (x1, y0 + b), (x0, y0 + b)] if vertical else \
                [(x0 + a, y0), (x0 + b, y0), (x0 + b, y1), (x0 + a, y1)]
            doc.add("Cells", Shape(polygon(pts), fill=ramp[k]))
    for x0, y0, x1, y1 in cells:
        if rng.random() < 0.25 and (x1 - x0) > minside * 1.5:   # thin strips, each its own gradient
            ns = rng.randint(3, 7)
            cuts = sorted(rng.uniform(x0, x1) for _ in range(ns - 1))
            xs = [x0] + cuts + [x1]
            for a, b in zip(xs, xs[1:]):
                grad(a, y0, b, y1, True)
        else:
            grad(x0, y0, x1, y1, rng.random() < 0.65)
    seal(doc, W, H)
    title = ("Gradient Mosaic of Soft Color Blocks, Rectangles and Thin Strips in Iridescent Stepped Gradients, "
             "Modern Abstract Geometric Background")
    return doc, _info("gradient_mosaic", "Gradient Block Mosaic", title, ["Gradient Block Mosaic", "Iridescent Gradient Grid", "Color Block Gradients"],
                      "The page split into many cells and strips, each a soft stepped gradient.",
                      ["gradient", "mosaic", "color blocks", "rectangles", "iridescent", "holographic", "abstract", "geometric",
                       "modern", "colorful", "background", "pastel", "vibrant", "grid"], GRAD_COLS[:3], "#FFFFFF", element=False,
                      extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- nested bands
RETRO = ["#E85D8A", "#EDB3A0", "#F24C1B", "#6B7F78", "#5A2148", "#8ECBC8", "#ECC94B", "#EFDCA0", "#9AACB5", "#1D5D86", "#B8A04F",
         "#2E6F57", "#F7A440"]


def _offset(polys, d):
    import pyclipper as pc
    co = pc.PyclipperOffset(arc_tolerance=max(1.0, abs(d) * 0.005))
    co.AddPaths(polys, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    return co.Execute(d)


def _rounded(cx, cy, s, sharp, r):
    """A square of side s with three corners rounded (radius r) and one left sharp: a teardrop square."""
    h = s / 2
    corners = [(cx - h, cy - h, math.pi), (cx + h, cy - h, 1.5 * math.pi), (cx + h, cy + h, 0.0), (cx - h, cy + h, 0.5 * math.pi)]
    pts = []
    for k, (x, y, a0) in enumerate(corners):
        if k == sharp:
            pts.append((x, y))
            continue
        ox = x + (r if k in (0, 3) else -r)
        oy = y + (r if k in (0, 1) else -r)
        for q in range(19):
            a = a0 + (math.pi / 2) * q / 18
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return pts


def nested_bands(rng, W, H, pal=None):
    import pyclipper as pc
    doc = Doc(W, H, rng.choice(["#FFFFFF", CREAM, "#F2EEE6"]))
    doc.layer("Bands")
    m = min(W, H)
    pal_ = RETRO[:]
    rng.shuffle(pal_)
    sA = m * rng.uniform(0.78, 0.88)
    cxA, cyA = W / 2 - m * 0.06, H / 2 + m * 0.04
    sharpA = rng.randrange(4)
    A = _poly_int(_rounded(cxA, cyA, sA, sharpA, sA * rng.uniform(0.4, 0.5)))
    nA = rng.choice([5, 6, 7])
    wA = sA * 0.5 / (nA + 1.6)
    ringsA = []
    for k in range(nA):
        R = _clip(_offset(A, -k * wA * SC), _offset(A, -(k + 1) * wA * SC), pc.CT_DIFFERENCE)
        ringsA.append((R, pal_[k % len(pal_)]))
        doc.add("Bands", Shape(evenodd=True, path=_to_path(R), fill=pal_[k % len(pal_)]))
    unionA = _union([q for R, _c in ringsA for q in R])
    sB = sA * rng.uniform(0.5, 0.65)
    ang = rng.uniform(0, 2 * math.pi)
    cxB, cyB = cxA + math.cos(ang) * sA * 0.25, cyA + math.sin(ang) * sA * 0.25
    B = _poly_int(_rounded(cxB, cyB, sB, rng.randrange(4), sB * rng.uniform(0.4, 0.5)))
    nB = rng.choice([3, 4, 5])
    wB = sB * 0.5 / (nB + 1.3)
    for k in range(nB):
        cB = pal_[(nA + k) % len(pal_)]
        R = _clip(_offset(B, -k * wB * SC), _offset(B, -(k + 1) * wB * SC), pc.CT_DIFFERENCE)
        out = _clip(R, unionA, pc.CT_DIFFERENCE)
        if out:
            doc.add("Bands", Shape(evenodd=True, path=_to_path(out), fill=cB))
        for RA, cA in ringsA:
            both = _clip(R, RA, pc.CT_INTERSECTION)
            if both:
                mult = _blend("#FFFFFF", [cA, cB], 3, "multiply")
                doc.add("Bands", Shape(evenodd=True, path=_to_path(both), fill=mix(mult, mix(cA, cB, 0.5), 0.45)))
    seal(doc, W, H)
    title = ("Nested Retro Color Bands, Two Overlapping Sets of Rounded Teardrop Square Rings with Darker Overprint Where They Cross, "
             "Mid Century Modern Geometric Art")
    return doc, _info("nested_bands", "Nested Retro Color Bands", title, ["Nested Retro Color Bands", "Overlapping Rounded Rings",
                                                                          "Mid Century Band Art"],
                      "Two sets of nested rounded bands overlapping, the overlaps printed darker.",
                      ["retro", "bands", "rings", "nested", "concentric", "rounded", "overlap", "mid century", "70s", "geometric",
                       "abstract", "modern", "colorful", "wall art"], pal_[:3], doc.background, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- see-through bars
BAR_INKS = ["#FF48B0", "#FF6C2F", "#FFE800", "#00A95C", "#00B7E6", "#3255A4", "#F15060", "#765BA7"]


def veil_bars(rng, W, H, pal=None):
    import pyclipper as pc
    paper = rng.choice(["#FFFFFF", "#F7F3EC"])
    doc = Doc(W, H, paper)
    doc.layer("Ink")
    n = rng.choice([3, 4, 5])
    inks = rng.sample(BAR_INKS, n)
    vertical = rng.random() < 0.75
    L, T = (W, H) if vertical else (H, W)                     # L across the bars, T along them
    plates = []
    for i in range(n):
        wdt = L * rng.uniform(0.15, 0.32)
        a = L * 0.05 + (L * 0.9 - wdt) * (i + rng.uniform(-0.3, 0.3)) / max(1, n - 1)
        a = min(max(a, L * 0.04), L * 0.96 - wdt)
        top = T * rng.uniform(0.02, 0.3)
        rect_ = [(a, top), (a + wdt, top), (a + wdt, T * 0.98), (a, T * 0.98)]
        if not vertical:
            rect_ = [(y, x) for x, y in rect_]
        plates.append(_poly_int(rect_))
    fade0 = rng.uniform(0.5, 0.72)
    K = 110
    for msk, R in sorted(_regions(W, H, plates).items()):
        if not msk:
            continue
        c = _blend(paper, inks, msk, "multiply")
        for k in range(K + 1):                                # solid above the fade, then stepping toward the paper
            if k == 0:
                a, b = 0.0, fade0
                col = c
            else:
                a = fade0 + (1 - fade0) * (k - 1) / K
                b = fade0 + (1 - fade0) * k / K + 0.002
                col = mix(c, paper, 0.92 * k / K)
            band = [(0, a * H), (W, a * H), (W, b * H), (0, b * H)] if vertical else [(a * W, 0), (b * W, 0), (b * W, H), (a * W, H)]
            P = _clip(R, _poly_int(band), pc.CT_INTERSECTION)
            if P:
                doc.add("Ink", Shape(evenodd=True, path=_to_path(P), fill=col))
    seal(doc, W, H)
    title = ("See Through Color Bars, Overlapping Translucent Ink Panels Mixing Where They Cross and Fading to Paper, "
             "Risograph Style Minimal Abstract Art")
    return doc, _info("veil_bars", "Translucent Color Bars", title, ["Translucent Color Bars", "Overlapping Ink Panels", "Riso Fade Bars"],
                      "Tall overlapping bars of see-through ink that mix where they cross and fade to paper.",
                      ["translucent", "overlap", "bars", "panels", "risograph", "ink", "gradient", "fade", "minimal", "abstract",
                       "modern", "colorful", "print", "wall art"], inks[:3], paper, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- folded ribbons
RAINBOW = ["#FFFFFF", "#F7A8D0", "#FFD23F", "#2FB34A", "#1E5BFF", "#E5262A", "#FF8A1E", "#8A4FD8"]


def folded_ribbons(rng, W, H, pal=None):
    bgs = rng.choice([("#CDBBE6", "#A9B8EC"), ("#F6EFE6", "#EADFD2"), ("#1B1530", "#0E1830"), ("#E4F1EC", "#C9DCEB")])
    doc = Doc(W, H, bgs[0])
    doc.layer("Background")
    doc.layer("Ribbons")
    nb = 60
    for k, c in enumerate(_ramp(list(bgs), nb)):
        doc.add("Background", Shape(polygon([(0, H * k / nb), (W, H * k / nb), (W, H * (k + 1) / nb + 1), (0, H * (k + 1) / nb + 1)]), fill=c))
    rows = rng.choice([3, 4, 4, 5])
    x0, x1 = W * 0.06, W * 0.94
    y0, y1 = H * 0.05, H * 0.95
    rh = (y1 - y0) / rows
    nr = rng.choice([2, 3, 3])
    steps = 96
    ribbons = []
    for i in range(nr):
        w = (x1 - x0) * rng.uniform(0.24, 0.34)
        L, R = x0 + w / 2, x1 - w / 2
        stops_x = [L, R] if rng.random() < 0.7 else [L, (L + R) / 2, R]
        phase = rng.randrange(2)
        xs = []
        for j in range(rows + 1):
            if len(stops_x) == 2:
                xs.append(stops_x[(j + phase) % 2])
            else:
                xs.append(stops_x[[0, 1, 2, 1][(j + phase) % 4]])
        ribbons.append((w, xs))
    for j in range(rows):
        order = list(range(nr)) if j % 2 == 0 else list(range(nr))[::-1]
        for i in order:
            w, xs = ribbons[i]
            ya = y0 + j * rh
            xa, xb = xs[j], xs[j + 1]
            st = rng.randrange(len(RAINBOW) - 1)
            seg = RAINBOW[st:st + rng.choice([2, 3, 4])]
            if len(seg) < 2:
                seg = RAINBOW[-2:]
            ramp = _ramp(seg if rng.random() < 0.5 else seg[::-1], steps)
            for k in range(steps):
                ta, tb = k / steps, min(1.0, (k + 1) / steps + 0.002)
                ca, cb = xa + (xb - xa) * ta, xa + (xb - xa) * tb
                pa, pb = ya + rh * ta, ya + rh * tb
                doc.add("Ribbons", Shape(polygon([(ca - w / 2, pa), (ca + w / 2, pa), (cb + w / 2, pb), (cb - w / 2, pb)]), fill=ramp[k]))
    seal(doc, W, H)
    title = ("Folded Rainbow Ribbons, Paper Bands Zigzagging Down the Page in Stepped Spectrum Gradients, "
             "Colorful Geometric Abstract Poster Art")
    return doc, _info("folded_ribbons", "Folded Rainbow Ribbons", title, ["Folded Rainbow Ribbons", "Zigzag Gradient Ribbons", "Rainbow Fold Art"],
                      "Ribbons folding back and forth down the page, each fold a stepped rainbow gradient.",
                      ["ribbons", "folded", "zigzag", "rainbow", "gradient", "spectrum", "geometric", "abstract", "poster", "colorful",
                       "modern", "paper", "art", "vibrant"], RAINBOW[2:5], bgs[0], element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- looping band over line fields
def band_loop(rng, W, H, pal=None):
    """Quadrants of fine stripes and grids in stepped tones, with a wide band of parallel lines running in and looping round."""
    looks = [("#3C3A36", ["#2E2C29", "#6B5A3A", "#B08A4F", "#E4C383"], ["#2A3A7A", "#5B72C8", "#B9C6F2", "#FFFFFF"]),
             ("#0B0B12", ["#1A1A26", "#3A3A55", "#8A8AB0", "#E0E0F0"], ["#7A0A2E", "#FF2E2E", "#FF9A1A", "#FFE84A"]),
             ("#F4F1EA", ["#E6DFD0", "#B8A98A", "#6E6250", "#2E2A24"], ["#0B5C4A", "#1FBF8F", "#C9FFE8", "#FFFFFF"]),
             ("#101830", ["#16213F", "#2E4A8A", "#5BA0E0", "#CDEBFF"], ["#3A0A5A", "#C2185B", "#FF6F91", "#FFE3EE"])]
    bg, field, band_cols = rng.choice(looks)
    doc = Doc(W, H, bg)
    doc.layer("Fields")
    doc.layer("Band")
    m = min(W, H)
    qx, qy = W * rng.uniform(0.4, 0.6), H * rng.uniform(0.4, 0.6)
    quads = [(0, 0, qx, qy), (qx, 0, W, qy), (0, qy, qx, H), (qx, qy, W, H)]
    pitch = m / rng.choice([60, 80, 100])
    for qi, (x0, y0, x1, y1) in enumerate(quads):
        kind = ["v", "h", "h", "v"][qi] if rng.random() < 0.7 else rng.choice(["v", "h", "grid"])
        ramp = _ramp(field if rng.random() < 0.5 else field[::-1], 12)
        if kind == "grid":
            n = int((x1 - x0) / (pitch * 2)) + 1
            for i in range(n):
                for j in range(int((y1 - y0) / (pitch * 2)) + 1):
                    c = ramp[min(11, int((i / max(1, n - 1)) * 11))]
                    xa, ya = x0 + i * pitch * 2, y0 + j * pitch * 2
                    doc.add("Fields", Shape(polygon([(xa, ya), (min(x1, xa + pitch * 1.3), ya), (min(x1, xa + pitch * 1.3), min(y1, ya + pitch * 1.3)),
                                                     (xa, min(y1, ya + pitch * 1.3))]), fill=c))
            continue
        L = (x1 - x0) if kind == "v" else (y1 - y0)
        n = int(L / pitch)
        for i in range(n):
            c = ramp[min(11, int(i / max(1, n - 1) * 11))]
            a = i * pitch
            pts = [(x0 + a, y0), (x0 + a + pitch * 0.5, y0), (x0 + a + pitch * 0.5, y1), (x0 + a, y1)] if kind == "v" else \
                [(x0, y0 + a), (x1, y0 + a), (x1, y0 + a + pitch * 0.5), (x0, y0 + a + pitch * 0.5)]
            doc.add("Fields", Shape(polygon(pts), fill=c))
    # the band: a centreline that runs in and loops, bends in an S, or loops twice
    side = rng.choice([-1, 1])
    path = rng.choice(["loop", "loop", "s_bend", "double", "u_turn"])
    R = m * (rng.uniform(0.2, 0.28) if path in ("loop", "u_turn") else rng.uniform(0.14, 0.2))
    y0 = qy + R * rng.uniform(0.6, 1.0)
    cx = qx
    start_x = -10 if side < 0 else W + 10

    def arc(cx_, cy_, r_, a0_, a1_, k=160):
        return [(cx_ + r_ * math.cos(a0_ + (a1_ - a0_) * q / k), cy_ + r_ * math.sin(a0_ + (a1_ - a0_) * q / k)) for q in range(1, k + 1)]
    if path == "loop":
        line = [(start_x, y0), (cx, y0)] + arc(cx, y0 - R, R, math.pi / 2, math.pi / 2 + side * 2 * math.pi * rng.uniform(1.05, 1.3))
    elif path == "double":
        line = [(start_x, y0), (cx - side * R * 1.2, y0)] + arc(cx - side * R * 1.2, y0 - R, R, math.pi / 2, math.pi / 2 + side * 2 * math.pi)
        line += [(cx + side * R * 1.2, y0)] + arc(cx + side * R * 1.2, y0 - R, R, math.pi / 2, math.pi / 2 + side * 2 * math.pi * 1.15)
    elif path == "u_turn":                                   # in, round a half circle, and back out the way it came
        line = [(start_x, y0), (cx, y0)] + arc(cx, y0 - R, R, math.pi / 2, math.pi / 2 + side * math.pi) + [(start_x, y0 - 2 * R)]
    else:                                                    # s_bend: across, down round a curve, and on across
        y0 = H * rng.uniform(0.3, 0.4)
        line = [(start_x, y0), (cx, y0)] + arc(cx, y0 + R, R, -math.pi / 2, -math.pi / 2 - side * math.pi)
        line += [(cx - side * 0.0, y0 + 2 * R)] + arc(cx, y0 + 3 * R, R, -math.pi / 2, -math.pi / 2 + side * math.pi)[::1]
        line += [(W + 10 if side < 0 else -10, y0 + 4 * R)]
    nl = rng.choice([9, 11, 13])
    bw = R * rng.uniform(0.55, 0.75)
    lw = bw / nl * 0.6
    ramp = _ramp(band_cols + band_cols[-2::-1], nl)
    # densify the straight part so the offsets stay smooth
    dense = []
    for p, q in zip(line, line[1:]):
        k = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / (R * 0.05)))
        dense += [(p[0] + (q[0] - p[0]) * t / k, p[1] + (q[1] - p[1]) * t / k) for t in range(k)]
    dense.append(line[-1])
    norms = []
    for i in range(len(dense)):
        p, q = dense[max(0, i - 1)], dense[min(len(dense) - 1, i + 1)]
        L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        norms.append((-(q[1] - p[1]) / L, (q[0] - p[0]) / L))
    # draw in pieces along the path so the loop crosses over its own start
    seg = 40
    for a0 in range(0, len(dense) - 1, seg):
        a1 = min(len(dense), a0 + seg + 1)
        back = [(dense[i][0] + norms[i][0] * bw / 2, dense[i][1] + norms[i][1] * bw / 2) for i in range(a0, a1)]
        front = [(dense[i][0] - norms[i][0] * bw / 2, dense[i][1] - norms[i][1] * bw / 2) for i in range(a0, a1)]
        doc.add("Band", Shape(polygon(back + front[::-1]), fill=bg))
        for j in range(nl):
            o0 = -bw / 2 + bw * j / nl + (bw / nl - lw) / 2
            o1 = o0 + lw
            A = [(dense[i][0] + norms[i][0] * o0, dense[i][1] + norms[i][1] * o0) for i in range(a0, a1)]
            B = [(dense[i][0] + norms[i][0] * o1, dense[i][1] + norms[i][1] * o1) for i in range(a0, a1)]
            doc.add("Band", Shape(polygon(A + B[::-1]), fill=ramp[j]))
    seal(doc, W, H)
    title = ("Curving Line Band Op Art, Wide Band of Parallel Lines Looping and Bending over Quadrants of Fine Stripes, "
             "Retro Geometric Abstract Art")
    return doc, _info("band_loop", "Looping Line Band", title, ["Looping Line Band", "Op Art Line Loop", "Striped Loop Over Stripes"],
                      "A wide band of parallel lines looping over quadrants of fine stripes and grids.",
                      ["op art", "lines", "stripes", "loop", "band", "curve", "retro", "70s", "geometric", "abstract", "optical",
                       "pattern", "modern", "art"], band_cols[1:3], bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- overlapping frames
FRAME_INKS = ["#F05A8C", "#F26A2E", "#F4E24A", "#7CC24E", "#4FB3E0", "#B794E0", "#E8433A", "#2F6FD6"]


def frame_overlap(rng, W, H, pal=None):
    paper = rng.choice(["#FFFFFF", "#F4F4F2"])
    doc = Doc(W, H, paper)
    doc.layer("Frames")
    m = min(W, H)
    n = rng.choice([3, 4, 5])
    inks = rng.sample(FRAME_INKS, n)
    cx, cy = W / 2, H / 2
    plates = []
    shape = rng.choice(["square", "square", "circle", "diamond"])
    for i in range(n):
        s = m * rng.uniform(0.5, 0.78) * (0.85 if shape == "diamond" else 1.0)
        th = s * rng.uniform(0.1, 0.2)
        ang = math.radians(rng.uniform(-14, 14))
        ox, oy = cx + rng.uniform(-0.06, 0.06) * m, cy + rng.uniform(-0.06, 0.06) * m
        def sq(h):                                           # noqa: E306
            if shape == "circle":
                return [(ox + h * math.cos(k * math.pi / 60), oy + h * math.sin(k * math.pi / 60)) for k in range(120)]
            off = math.pi / 4 if shape == "square" else 0.0
            return [(ox + h * math.cos(ang + off + k * math.pi / 2) * (math.sqrt(2) if shape == "square" else 1.3),
                     oy + h * math.sin(ang + off + k * math.pi / 2) * (math.sqrt(2) if shape == "square" else 1.3)) for k in range(4)]
        import pyclipper as pc
        P = _clip(_poly_int(sq(s / 2)), _poly_int(sq(s / 2 - th)), pc.CT_DIFFERENCE)
        if rng.random() < 0.3:                               # a solid panel now and then
            P = _poly_int(sq(s / 2 * rng.uniform(0.5, 0.8)))
        plates.append(P)
    for msk, R in sorted(_regions(W, H, plates).items()):
        if msk:
            used = [inks[i] for i in range(n) if msk >> i & 1]
            c = _blend(paper, inks, msk, "multiply")
            if len(used) > 1:                                # deep stacks stay coloured: pulled toward the lightest ink's tone
                avg = used[0]
                for u in used[1:]:
                    avg = mix(avg, u, 0.5)
                c = mix(c, avg, 0.45 if len(used) == 2 else 0.6)
            doc.add("Frames", Shape(evenodd=True, path=_to_path(R), fill=c))
    seal(doc, W, H)
    title = (f"Overlapping Color Frames, Turned {shape.title()} Frames and Panels in Translucent Inks Mixing Where They Cross, "
             "Minimal Modern Geometric Art")
    return doc, _info("frame_overlap", "Overlapping Color Frames", title, ["Overlapping Color Frames", "Translucent Square Frames",
                                                                         "Layered Frame Art"],
                      "Square frames turned a little, in see-through inks that mix where they overlap.",
                      ["frames", "squares", "overlap", "translucent", "layered", "minimal", "modern", "geometric", "abstract",
                       "colorful", "wall art", "contemporary", "transparent", "shapes"], inks[:3], paper, element=False,
                      extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- twisting stripe waves
TWIST_SETS = [["#2E8B57", "#E8665A", "#6F8FD8", "#F4F1EA", "#B9C4E8"], ["#111111", "#F4F1EA", "#E63946", "#F4F1EA"],
              ["#0A5CFF", "#FF4A1C", "#FFD60A", "#F7F3EC"], ["#7A3B8F", "#F2B134", "#2BB3A3", "#F6EFE6", "#EC6F66"]]


def twist_stripes(rng, W, H, pal=None):
    """Thin vertical stripes that wave; the wave's phase shifts a little from stripe to stripe, so the field seems to twist."""
    seq = rng.choice(TWIST_SETS)
    doc = Doc(W, H, seq[-1])
    doc.layer("Stripes")
    n = rng.choice([48, 64, 80])
    w = W / n
    amp = w * rng.uniform(1.0, 2.4)
    lam = H / rng.choice([4, 5, 6, 8])
    drift = rng.uniform(0.03, 0.12) * rng.choice([1, -1])
    for i in range(-3, n + 4):
        ph = i * drift * 2 * math.pi
        left, right = [], []
        for q in range(161):
            y = -H * 0.02 + H * 1.04 * q / 160
            off = amp * math.sin(y / lam * 2 * math.pi + ph)
            sw = w * (0.75 + 0.25 * math.cos(y / lam * 2 * math.pi + ph))    # width swells with the turn
            left.append((i * w + off, y))
            right.append((i * w + off + sw, y))
        doc.add("Stripes", Shape(polygon(left + right[::-1]), fill=seq[i % len(seq)]))
    seal(doc, W, H)
    title = ("Twisting Wavy Stripes Op Art, Thin Colored Lines Rippling in Shifting Waves, Kinetic Optical Illusion Pattern, "
             "Retro Abstract Background")
    return doc, _info("twist_stripes", "Twisting Wavy Stripes", title, ["Twisting Wavy Stripes", "Rippling Line Op Art", "Kinetic Wave Lines"],
                      "Thin wavy stripes whose waves shift from line to line so the field seems to twist.",
                      ["op art", "waves", "stripes", "lines", "wavy", "kinetic", "optical illusion", "twist", "ripple", "pattern",
                       "background", "retro", "60s", "abstract"], seq[:3], seq[-1], element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- melting rainbow waves
MELT = ["#5A2BD8", "#2D6BE0", "#18B7C9", "#3FB34F", "#C9E83F", "#FFE14D", "#FFB12E", "#FF6A1E", "#E5262A", "#FF3D9A"]


def melt_waves(rng, W, H, pal=None):
    """Stacked wavy rainbow bands flowing across the page, each band fading into the next with dithered grain."""
    doc = Doc(W, H, "#FBF6EC")
    doc.layer("Bands")
    doc.layer("Grain")
    n = rng.choice([8, 10, 12, 14])
    cols = MELT[rng.randrange(len(MELT)):] + MELT
    cols = cols[:n] if rng.random() < 0.5 else (cols[:n])[::-1]
    vertical = False
    L, T = W, H
    lam = L / rng.uniform(1.2, 2.5)
    amp = T / n * rng.uniform(0.6, 1.6)
    grow = rng.uniform(0.0, 0.7)
    bh = T / n
    items = []
    for k in range(-4, n + 4):
        def edge(j):
            pts = []
            for q in range(401):
                u = -L * 0.02 + L * 1.04 * q / 400
                a = amp * (1 + grow * j / n)
                w = 2 * math.pi * (anim.t() or 0.0) * anim.per_loop(6)
                v = j * bh + a * math.sin(u / lam * 2 * math.pi + j * 0.08 + w) + a * 0.3 * math.sin(u / lam * 5 * math.pi + j * 0.15 + 2 * w)
                pts.append((u, v))
            return pts
        top, bot = edge(k), edge(k + 1)
        ring = top + bot[::-1]
        if vertical:
            ring = [(y, x) for x, y in ring]
        c = cols[k % len(cols)]
        P = _poly_int(ring)
        doc.add("Bands", Shape(evenodd=True, path=_to_path(P), fill=c))
        nxt = cols[(k - 1) % len(cols)]
        # the band above fades down into this one: dithered, strongest at the top edge
        if vertical:
            items.append((P, nxt, lambda X, Y, k=k: 1 - (X - (k * bh - amp * 1.2)) / (bh * 1.6)))
        else:
            items.append((P, nxt, lambda X, Y, k=k: 1 - (Y - (k * bh - amp * 1.2)) / (bh * 1.6)))
    _dither_layer(doc, "Grain", W, H, items, rng, rng.choice([320, 400]))
    seal(doc, W, H)
    title = ("Melting Rainbow Waves, Flowing Wavy Bands of Spectrum Color with Dithered Grain Gradients, "
             "Psychedelic Retro Groovy Abstract Background")
    return doc, _info("melt_waves", "Melting Rainbow Waves", title, ["Melting Rainbow Waves", "Grainy Rainbow Wave Bands", "Groovy Spectrum Waves"],
                      "Wavy rainbow bands flowing across the page, each fading into the next with dithered grain.",
                      ["rainbow", "waves", "wavy", "groovy", "psychedelic", "retro", "70s", "grain", "dither", "gradient", "spectrum",
                       "abstract", "background", "colorful", "flow"], cols[:3], "#FBF6EC", element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- prism shards
def prism_shards(rng, W, H, pal=None):
    """Overlapping triangular shards in rows, each a stepped gradient from a spectrum colour to white."""
    bgs = rng.choice([("#D6C8EC", "#B4C2EE"), ("#F6EFE6", "#EADFD2"), ("#14132A", "#0D1A33"), ("#E8F3EE", "#D3E3F2")])
    doc = Doc(W, H, bgs[0])
    doc.layer("Background")
    doc.layer("Shards")
    nb = 60
    for k, c in enumerate(_ramp(list(bgs), nb)):
        doc.add("Background", Shape(polygon([(0, H * k / nb), (W, H * k / nb), (W, H * (k + 1) / nb + 1), (0, H * (k + 1) / nb + 1)]), fill=c))
    rows = rng.choice([3, 4, 5])
    x0, x1, y0, y1 = W * 0.06, W * 0.94, H * 0.05, H * 0.95
    rh = (y1 - y0) / rows
    steps = 80

    def lerp(p, q, t):
        return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

    def shard(tri, ramp):
        (bx0, by0), (bx1, by1), apex = tri
        for k in range(steps):                               # bands from the base to the tip
            t0, t1 = k / steps, min(1.0, (k + 1) / steps + 0.002)
            doc.add("Shards", Shape(polygon([lerp((bx0, by0), apex, t0), lerp((bx1, by1), apex, t0), lerp((bx1, by1), apex, t1),
                                             lerp((bx0, by0), apex, t1)]), fill=ramp[k]))
    for r in range(rows):
        ya, yb = y0 + r * rh, y0 + (r + 1) * rh
        for layer_ in range(rng.choice([1, 2, 2])):          # a strip of triangles pointing up and down, sometimes two offset
            nt = rng.choice([3, 4, 5])
            w = (x1 - x0) / nt
            off = 0.0 if layer_ == 0 else w * rng.uniform(0.3, 0.7)
            for k in range(-1, nt * 2 + 1):
                xa = x0 + off + k * w / 2
                up = (k + r + layer_) % 2 == 0
                tri = [(xa - w / 2, yb), (xa + w / 2, yb), (xa, ya)] if up else [(xa - w / 2, ya), (xa + w / 2, ya), (xa, yb)]
                if max(p[0] for p in tri) < x0 or min(p[0] for p in tri) > x1 or (layer_ and rng.random() < 0.35):
                    continue
                tri = [(min(max(x, x0), x1), y) for x, y in tri]
                st = rng.randrange(len(RAINBOW) - 2)
                seg = RAINBOW[st:st + 3]
                shard(tri, _ramp(seg + ["#FFFFFF"] if rng.random() < 0.6 else ["#FFFFFF"] + seg, steps))
    seal(doc, W, H)
    title = ("Rainbow Prism Shards, Overlapping Triangles in Stepped Spectrum Gradients Fading to White, "
             "Colorful Geometric Abstract Poster Art")
    return doc, _info("prism_shards", "Rainbow Prism Shards", title, ["Rainbow Prism Shards", "Gradient Triangle Shards", "Spectrum Prism Art"],
                      "Rows of overlapping triangular shards, each a stepped gradient fading to white.",
                      ["prism", "triangles", "shards", "rainbow", "gradient", "spectrum", "geometric", "abstract", "poster", "colorful",
                       "modern", "crystal", "art", "vibrant"], RAINBOW[2:5], bgs[0], element=False, extra={"themed": True, "noun": ""})


STYLES = {"grain_burst": "Grainy ray burst poster", "grain_chevrons": "Grainy chevron stripes", "gradient_mosaic": "Gradient block mosaic",
          "nested_bands": "Nested retro colour bands", "veil_bars": "Translucent colour bars", "folded_ribbons": "Folded rainbow ribbons",
          "band_loop": "Looping line band", "frame_overlap": "Overlapping colour frames",
          "twist_stripes": "Twisting wavy stripes", "melt_waves": "Melting rainbow waves", "prism_shards": "Rainbow prism shards"}
GENERATORS = {k: globals()[k] for k in STYLES}
