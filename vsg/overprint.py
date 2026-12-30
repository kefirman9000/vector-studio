"""Overprint: big shapes printed in a few inks that mix where they overlap (as riso and offset prints do), exact vector regions.
  overprint_flat      - flat Bauhaus / riso shapes: circles, half circles, arches, bars, rings, stripes, waves
  overprint_halftone  - the same kind of composition in halftone dots, each ink screened at its own angle, dot size fading across
  overprint_grain     - grainy riso gradients: each shape a stippled fade (noise or Bayer dither) in square pixels or dots
No opacity in the files: every overlap is its own region with the mixed colour, worked out with polygon clipping."""
import math

import numpy as np

from .core import Doc, Shape, circle
from .refs7 import _info
from .retro3d import seal
from .retro3d import BAYER, _blend, _emit

SC = 100.0

PAPERS = ["#F5EFE3", "#F4EEE2", "#FBF7EF", "#F2EDE4", "#FFFFFF"]
INKS = {
    "cmyk": ("CMYK", "multiply", ["#00AEEF", "#EC008C", "#FFE600"]),
    "riso_warm": ("Risograph", "multiply", ["#FF48B0", "#FF6C2F", "#FFE800", "#F15060"]),
    "riso_cool": ("Risograph", "multiply", ["#0078BF", "#00A95C", "#00838A", "#765BA7", "#FF48B0"]),
    "riso_mix": ("Risograph", "multiply", ["#FF48B0", "#0078BF", "#FFE800", "#00A95C", "#FF6C2F"]),
    "riso_pop": ("Risograph", "multiply", ["#FF665E", "#3255A4", "#FFE800", "#00838A"]),
    "rgb": ("RGB", "screen", ["#FF2D3A", "#25F25A", "#2F6BFF"]),
    "neon": ("Neon RGB", "screen", ["#FF2BD6", "#2BF3FF", "#FFE14D"]),
}
DARKS = ["#08080B", "#0B0A12", "#07060D"]


# ---------------------------------------------------------------- shapes as polygon rings (page units)
def _arc(cx, cy, r, a0, a1, n=None):
    n = n or max(16, int(abs(a1 - a0) * 40))
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def _rotate(ring, ang, cx, cy):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in ring]


def _shape(rng, kind, cx, cy, r):
    """-> list of rings; holes listed after their outer ring with 'hole' marked by a leading None."""
    turn = rng.choice([0, 0.5, 1, 1.5]) * math.pi
    if kind == "circle":
        return [_arc(cx, cy, r, 0, 2 * math.pi, 120)[:-1]]
    if kind == "half":
        return [_rotate(_arc(cx, cy, r, math.pi, 2 * math.pi, 80), turn, cx, cy)]
    if kind == "quarter":
        return [_rotate([(cx, cy)] + _arc(cx, cy, r * 1.3, 0, math.pi / 2, 50), turn, cx, cy)]
    if kind == "arch":
        w, h = r * 0.8, r * 1.1
        ring = [(cx - w, cy + h)] + _arc(cx, cy - h * 0.2, w, math.pi, 2 * math.pi, 70) + [(cx + w, cy + h)]
        return [_rotate(ring, turn if rng.random() < 0.3 else 0, cx, cy)]
    if kind == "bar":
        long_, short = r * rng.uniform(1.6, 2.6), r * rng.uniform(0.35, 0.6)
        ring = [(cx - long_, cy - short), (cx + long_, cy - short), (cx + long_, cy + short), (cx - long_, cy + short)]
        return [_rotate(ring, rng.choice([0, math.pi / 2, math.pi / 4, -math.pi / 4, rng.uniform(-0.6, 0.6)]), cx, cy)]
    if kind == "square":
        ring = [(cx - r * 0.8, cy - r * 0.8), (cx + r * 0.8, cy - r * 0.8), (cx + r * 0.8, cy + r * 0.8), (cx - r * 0.8, cy + r * 0.8)]
        return [_rotate(ring, rng.choice([0, math.pi / 4, rng.uniform(-0.5, 0.5)]), cx, cy)]
    if kind == "triangle":
        a = rng.uniform(0, 2 * math.pi)
        return [[(cx + r * 1.15 * math.cos(a + k * 2 * math.pi / 3), cy + r * 1.15 * math.sin(a + k * 2 * math.pi / 3)) for k in range(3)]]
    if kind == "ring":
        return [_arc(cx, cy, r, 0, 2 * math.pi, 120)[:-1], None, _arc(cx, cy, r * rng.uniform(0.5, 0.65), 0, 2 * math.pi, 100)[:-1][::-1]]
    if kind == "pill":
        w, h = r * 1.5, r * 0.55
        ring = _arc(cx + w - h, cy, h, -math.pi / 2, math.pi / 2, 40) + _arc(cx - w + h, cy, h, math.pi / 2, 3 * math.pi / 2, 40)
        return [_rotate(ring, rng.choice([0, math.pi / 2, math.pi / 4, -math.pi / 4]), cx, cy)]
    if kind == "stripes":
        n = rng.choice([3, 4, 5])
        bw = r * 2 / (2 * n - 1)
        ang = rng.choice([0, math.pi / 2, math.pi / 4, -math.pi / 4])
        out = []
        for k in range(n):
            y0 = cy - r + k * 2 * bw
            out.append(_rotate([(cx - r * 1.4, y0), (cx + r * 1.4, y0), (cx + r * 1.4, y0 + bw), (cx - r * 1.4, y0 + bw)], ang, cx, cy))
        return out
    if kind == "wave":
        amp, th, n = r * 0.25, r * 0.4, 120
        ln = r * 3.2
        top = [(cx - ln / 2 + ln * k / n, cy - th / 2 + amp * math.sin(k / n * 4 * math.pi)) for k in range(n + 1)]
        bot = [(x, y + th) for x, y in top[::-1]]
        return [_rotate(top + bot, rng.choice([0, math.pi / 2, rng.uniform(-0.5, 0.5)]), cx, cy)]
    if kind == "drop":                                       # leaf / lens: two arcs
        ring = _arc(cx, cy + r * 0.7, r * 1.2, -math.pi * 0.78, -math.pi * 0.22, 40) + _arc(cx, cy - r * 0.7, r * 1.2, math.pi * 0.22, math.pi * 0.78, 40)
        return [_rotate(ring, rng.uniform(0, math.pi), cx, cy)]
    raise ValueError(kind)


KINDS = ["circle", "circle", "half", "quarter", "arch", "bar", "square", "triangle", "ring", "pill", "stripes", "wave", "drop"]
KIND_NAMES = {"circle": "Circles", "half": "Half Circles", "quarter": "Quarter Circles", "arch": "Arches", "bar": "Bars",
              "square": "Squares", "triangle": "Triangles", "ring": "Rings", "pill": "Pills", "stripes": "Stripes", "wave": "Waves",
              "drop": "Leaf Shapes"}


def _polys(rings):
    """Rings -> clipper integer polygons (outer rings counter-clockwise in clipper's sense, holes the other way)."""
    import pyclipper as pc
    out, hole = [], False
    for ring in rings:
        if ring is None:
            hole = True
            continue
        p = [(int(x * SC), int(y * SC)) for x, y in ring]
        if pc.Orientation(p) == hole:
            p = p[::-1]
        out.append(p)
        hole = False
    return out


def _add(c, polys, role):
    """Whether there was anything with an area among them (clipper stops with an error if there was not: slivers thinner than a hair)."""
    import pyclipper as pc
    try:
        c.AddPaths(polys, role, True)
        return True
    except pc.ClipperException:
        return False


def _clip(a, b, op):
    import pyclipper as pc
    if not a:
        return []
    if not b:
        return a if op != pc.CT_INTERSECTION else []
    c = pc.Pyclipper()
    if not _add(c, a, pc.PT_SUBJECT) and op in (pc.CT_INTERSECTION, pc.CT_DIFFERENCE):
        return []
    if not _add(c, b, pc.PT_CLIP) and op == pc.CT_INTERSECTION:
        return []
    return c.Execute(op, pc.PFT_NONZERO, pc.PFT_NONZERO)


def _union(polys):
    import pyclipper as pc
    if not polys:
        return []
    c = pc.Pyclipper()
    if not _add(c, polys, pc.PT_SUBJECT):
        return []
    return c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)


def _to_path(polys):
    from .outline import _to_path as tp
    return tp(polys)


def _regions(W, H, plates):
    """plates: one polygon set per ink. -> {mask: polygons} for every combination of inks that shows."""
    import pyclipper as pc
    page = [[(0, 0), (int(W * SC), 0), (int(W * SC), int(H * SC)), (0, int(H * SC))]]
    cur = {0: page}
    for i, P in enumerate(plates):
        nxt = {}
        for m, R in cur.items():
            inside = _clip(R, P, pc.CT_INTERSECTION)
            outside = _clip(R, P, pc.CT_DIFFERENCE)
            if inside:
                nxt[m | 1 << i] = inside
            if outside:
                nxt[m] = outside
        cur = nxt
    return cur


def _compose(rng, W, H, n_ink):
    """Big overlapping shapes, each given an ink; every ink used at least once. -> [(kind, rings, ink, (cx, cy, r))]"""
    m = min(W, H)
    n = n_ink + rng.choice([0, 1, 1, 2])
    pool = rng.sample(KINDS, len(KINDS))
    kinds = [pool[k % len(pool)] for k in range(n)]
    if rng.random() < 0.3:                                   # a family: all circles or all arches etc.
        kinds = [rng.choice(["circle", "half", "arch", "pill", "drop"])] * n
    out, placed = [], []
    for k, kind in enumerate(kinds):
        for _ in range(60):
            r = m * rng.uniform(0.2, 0.36) * (1.15 if n <= 3 else 1.0)
            cx, cy = W / 2 + rng.uniform(-0.36, 0.36) * W, H / 2 + rng.uniform(-0.34, 0.34) * H
            if not placed:
                break
            d = min(math.hypot(cx - a, cy - b) / (r + c) for a, b, c in placed)
            near = {out[j][2] for j, (a, b, c) in enumerate(placed) if math.hypot(cx - a, cy - b) < (r + c) * 1.1}
            if 0.45 < d < 1.0 and len(near) < n_ink:          # overlaps something (not stacked), and an ink is left for it
                break
        # an ink none of the shapes it touches uses (so every overlap mixes), unused inks first
        touching = {out[j][2] for j, (a, b, c) in enumerate(placed) if math.hypot(cx - a, cy - b) < (r + c) * 1.1}
        used = [o[2] for o in out]
        free = [i for i in range(n_ink) if i not in touching] or list(range(n_ink))
        ink = min(free, key=lambda i: (used.count(i), rng.random()))
        placed.append((cx, cy, r))
        out.append((kind, _shape(rng, kind, cx, cy, r), ink, (cx, cy, r)))
    rng.shuffle(out)
    return out


def _inkset(rng):
    key = rng.choice(["cmyk", "riso_warm", "riso_cool", "riso_mix", "riso_mix", "riso_pop", "rgb", "neon"])
    name, mode, inks = INKS[key]
    n = rng.choice([2, 3, 3]) if len(inks) >= 3 else 2
    inks = inks[:n] if key in ("cmyk", "rgb", "neon") else rng.sample(inks, n)
    bg = rng.choice(DARKS) if mode == "screen" else rng.choice(PAPERS)
    return key, name, mode, inks, bg


def _what(parts):
    kinds = list(dict.fromkeys(KIND_NAMES[p[0]] for p in parts))
    if len(kinds) == 1:
        return kinds[0]
    if len(kinds) > 3:
        return ", ".join(kinds[:3]) + " and More Shapes"
    return ", ".join(kinds[:-1]) + " and " + kinds[-1]


def _tags(key, mode, extra):
    t = ["overprint", "overlap", "overlapping", "geometric", "abstract", "shapes", "bauhaus", "mid century", "modern", "print", "colorful",
         "background", "art", "poster", "minimal"]
    t += ["cmyk", "process color"] if key == "cmyk" else ["rgb", "additive", "light", "neon"] if mode == "screen" else ["risograph", "riso"]
    return t + extra


def _draw_regions(doc, W, H, plates, inks, bg, mode, layer="Ink"):
    doc.layer(layer)
    for m, R in sorted(_regions(W, H, plates).items()):
        if m:
            doc.add(layer, Shape(evenodd=True, path=_to_path(R), fill=_blend(bg, inks, m, mode)))


# ---------------------------------------------------------------- styles
def overprint_flat(rng, W, H, pal=None):
    key, name, mode, inks, bg = _inkset(rng)
    parts = _compose(rng, W, H, len(inks))
    plates = [_union([p for kind, rings, ink, _ in parts if ink == i for p in _polys(rings)]) for i in range(len(inks))]
    doc = Doc(W, H, bg)
    _draw_regions(doc, W, H, plates, inks, bg, mode)
    what = _what(parts)
    title = (f"Overprinted Geometric {what} in {name} {'Light' if mode == 'screen' else 'Inks'}, Overlapping Flat Shapes with Mixed Colors, "
             f"Bauhaus Mid Century Abstract Art Background")
    seal(doc, W, H)
    return doc, _info("overprint_flat", "Overprinted Geometric Shapes", title,
                      [f"{name} Overprint Shapes", "Overlapping Geometric Shapes", "Bauhaus Overprint Art"],
                      f"Big flat shapes in {len(inks)} {name} {'lights' if mode == 'screen' else 'inks'} that mix where they overlap.",
                      _tags(key, mode, ["flat", "vector"]), inks, bg, element=False, extra={"themed": True, "noun": ""})


def _dot_ring(cx, cy, r, n=14):
    return [(int((cx + r * math.cos(2 * math.pi * k / n)) * SC), int((cy + r * math.sin(2 * math.pi * k / n)) * SC)) for k in range(n)]


def overprint_halftone(rng, W, H, pal=None):
    import pyclipper as pc
    key, name, mode, inks, bg = _inkset(rng)
    parts = _compose(rng, W, H, len(inks))
    sp = min(W, H) / rng.choice([38, 46, 56])
    angles = [math.radians(a) for a in (15, 75, 0, 45)]
    rng.shuffle(angles)
    plates = []
    for i in range(len(inks)):
        ang = angles[i]
        ca, sa = math.cos(ang), math.sin(ang)
        mine = []
        for kind, rings, ink, (cx, cy, r) in parts:
            if ink == i:
                g = rng.uniform(0, 2 * math.pi)
                mine.append((_union(_polys(rings)), cx, cy, r * 1.8, math.cos(g), math.sin(g), rng.uniform(0.05, 0.2), rng.uniform(0.62, 0.8)))
        if not mine:
            plates.append([])
            continue
        shape = _union([q for m in mine for q in m[0]])
        n = int(math.hypot(W, H) / sp / 2) + 3
        dots = []
        for a in range(-n, n + 1):
            for b in range(-n, n + 1):
                x = W / 2 + (a * ca - b * sa) * sp
                y = H / 2 + (a * sa + b * ca) * sp
                if not (-sp < x < W + sp and -sp < y < H + sp):
                    continue
                dens = 0.0
                pt = (int(x * SC), int(y * SC))
                for polys, cx, cy, reach, gx, gy, lo, hi in mine:
                    if abs(x - cx) > reach + sp or abs(y - cy) > reach + sp:
                        continue
                    if any(pc.PointInPolygon(pt, q) != 0 for q in polys) or \
                            any(pc.PointInPolygon((pt[0] + dx, pt[1] + dy), q) != 0 for q in polys
                                for dx, dy in ((sp * SC / 2, 0), (-sp * SC / 2, 0), (0, sp * SC / 2), (0, -sp * SC / 2))):
                        t = ((x - cx) * gx + (y - cy) * gy) / reach * 0.5 + 0.5
                        dens = max(dens, lo + (hi - lo) * min(1, max(0, t)))
                rad = sp * 0.5 * math.sqrt(dens) * 1.12
                if rad > sp * 0.06:
                    dots.append(_dot_ring(x, y, rad, 12 if rad < sp * 0.3 else 18))
        plates.append(_clip(_union(dots), shape, pc.CT_INTERSECTION))
    doc = Doc(W, H, bg)
    _draw_regions(doc, W, H, plates, inks, bg, mode)
    what = _what(parts)
    title = (f"Halftone Overprint {what} in {name} {'Light' if mode == 'screen' else 'Inks'}, Overlapping Dot Screens at Different Angles "
             f"with Mixed Colors, Retro Print Abstract Background")
    seal(doc, W, H)
    return doc, _info("overprint_halftone", "Halftone Overprint Shapes", title,
                      [f"{name} Halftone Overprint", "Halftone Overlapping Shapes", "Halftone Print Art"],
                      "Big shapes in halftone dots, each ink screened at its own angle, mixing where they overlap.",
                      _tags(key, mode, ["halftone", "dots", "screen print", "pop art", "retro"]), inks, bg, element=False,
                      extra={"themed": True, "noun": ""})


def overprint_grain(rng, W, H, pal=None):
    from PIL import Image, ImageDraw
    key, name, mode, inks, bg = _inkset(rng)
    parts = _compose(rng, W, H, len(inks))
    noise = rng.random() < 0.55
    cols = rng.choice([130, 150, 170]) if noise else rng.choice([150, 190, 230])
    px = W / cols
    rows = int(math.ceil(H / px))
    nrs = np.random.default_rng(rng.randrange(1 << 30))
    idx = np.zeros((rows, cols), int)
    yy, xx = np.mgrid[0:rows, 0:cols]
    X, Y = (xx + 0.5) * px, (yy + 0.5) * px
    th_b = np.tile(BAYER, (rows // 8 + 2, cols // 8 + 2))
    for i in range(len(inks)):
        plate = np.zeros((rows, cols), bool)
        for kind, rings, ink, (cx, cy, r) in parts:
            if ink != i:
                continue
            img = Image.new("1", (cols, rows), 0)
            dr = ImageDraw.Draw(img)
            for poly in _union(_polys(rings)):
                import pyclipper as pc
                dr.polygon([(x / SC / px, y / SC / px) for x, y in poly], fill=1 if pc.Orientation(poly) else 0)
            mask = np.array(img, bool)
            g = rng.uniform(0, 2 * math.pi)
            t = ((X - cx) * math.cos(g) + (Y - cy) * math.sin(g)) / (r * 1.6) * 0.5 + 0.5
            dens = np.clip(rng.uniform(0.0, 0.15) + np.clip(t, 0, 1) * rng.uniform(0.8, 1.0), 0, 1)
            if noise:
                th = nrs.random((rows, cols))
            else:
                oy, ox = (i * 3) % 8, (i * 5) % 8
                th = th_b[oy:oy + rows, ox:ox + cols]
            plate |= mask & (dens > th)
        idx |= plate.astype(int) << i
    colours = [_blend(bg, inks, c, mode) for c in range(1 << len(inks))]
    dots = rng.random() < 0.3
    doc = Doc(W, H, bg)
    doc.layer("Pixels")
    if dots:
        for y, x in zip(*np.nonzero(idx)):
            doc.add("Pixels", Shape(circle((x + 0.5) * px, (y + 0.5) * px, px * 0.5), fill=colours[idx[y, x]]))
    else:
        _emit(doc, "Pixels", idx, px, colours, skip=0)
    what = _what(parts)
    grain = "Grainy Stipple" if noise else "Ordered Dither"
    title = (f"Grainy {name} Overprint {what}, {grain} Gradients in {'Light' if mode == 'screen' else 'Inks'} with Mixed Colors Where They Overlap, "
             f"Retro Textured Abstract Background")
    seal(doc, W, H)
    return doc, _info("overprint_grain", "Grainy Overprint Shapes", title,
                      [f"Grainy {name} Shapes", "Grainy Gradient Overprint", "Stipple Overprint Art"],
                      "Big shapes filled with grainy fading ink, mixing where they overlap.",
                      _tags(key, mode, ["grain", "grainy", "noise", "texture", "gradient", "stipple", "dither", "pixel"]
                            + (["dots"] if dots else [])), inks, bg, element=False, extra={"themed": True, "noun": ""})


STYLES = {"overprint_flat": "Overprint shapes (flat)", "overprint_halftone": "Overprint shapes (halftone)",
          "overprint_grain": "Overprint shapes (grainy dither)"}
GENERATORS = {k: globals()[k] for k in STYLES}
