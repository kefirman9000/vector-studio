"""Procedural op art: every seed builds a new layout.
  op_iso     - isometric structures (beams that turn, frames, stairs, stacked blocks) whose faces carry black and white optical
               patterns, grey steps or stepped spectrum gradients that run along the beams
  op_mosaic  - a flat panel mosaic: the page split again and again into rectangles (some cut into triangles), each panel its own
               pattern, with spectrum and grey-step panels between
Patterns come from spectrum._fill_rings; everything is clipped to exact vector faces."""
import math

from .core import Doc, Shape, shade
from .refs7 import _info
from .retro3d import seal
from .overprint import _union, _polys, _clip, _to_path, SC
from .spectrum import SPECTRA, _ramp, _fill_rings, _pixel_glow, spec_pick

INK, PAPER = "#0B0B0E", "#F7F7F5"
PATTERNS = ["stripes", "fine", "chevrons", "rings", "squares", "sunburst", "checks", "dots", "warp_checks", "moire", "grid3d", "noise"]
GREYS = ["#0B0B0E", "#2A2A2E", "#4A4A4F", "#6E6E73", "#9A9A9E", "#C4C4C6", "#E4E4E3", "#F7F7F5"]


def _scheme(rng):
    name = spec_pick(rng)
    accent = rng.random() < 0.25                              # sometimes the patterns are printed in a colour instead of black
    ink = rng.choice(["#1A2BD8", "#E0115F", "#0A7A5A", "#5A2BD8"]) if accent else INK
    return name, SPECTRA[name], ink


def _face_fill(rng, spec, kind, Lu, Lv, along_u, ink, paper):
    """-> list of (colour, uv rings): what one face of a box is painted with, in its own (u, v) units."""
    box = [(0, 0), (Lu, 0), (Lu, Lv), (0, Lv)]
    if kind in ("spectrum", "greys"):
        L = Lu if along_u else Lv
        n = max(4, int(round(L * rng.choice([1, 2, 3]))))
        cols = _ramp(spec if rng.random() < 0.5 else spec[::-1], n) if kind == "spectrum" else \
            _ramp(GREYS if rng.random() < 0.5 else GREYS[::-1], n)
        out = []
        for i in range(n):
            a, b = L * i / n, L * (i + 1) / n + L * 0.006
            out.append((cols[i], [(a, 0), (b, 0), (b, Lv), (a, Lv)] if along_u else [(0, a), (Lu, a), (Lu, b), (0, b)]))
        return out
    if kind == "glow":
        return _pixel_glow(rng, spec if rng.random() < 0.6 else spec[::-1], 0, 0, Lu, Lv, cells=rng.choice([6, 8, 10]))
    if kind == "solid":
        return [(rng.choice([ink, paper, GREYS[2], GREYS[5]]), box)]
    inv = rng.random() < 0.3
    rings = _fill_rings(rng, kind, 0, 0, Lu, Lv)
    return [(ink if inv else paper, box), (paper if inv else ink, rings)]


# ---------------------------------------------------------------- isometric structures
def _split(rng, x0, y0, x1, y1, n):
    """Cut a grid rectangle into about n smaller rectangles at whole-cell lines."""
    rects = [(x0, y0, x1, y1)]
    for _ in range(n * 3):
        if len(rects) >= n:
            break
        rects.sort(key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
        a0, b0, a1, b1 = rects.pop()
        if a1 - a0 >= b1 - b0 and a1 - a0 >= 2:
            m = rng.randint(a0 + 1, a1 - 1)
            rects += [(a0, b0, m, b1), (m, b0, a1, b1)]
        elif b1 - b0 >= 2:
            m = rng.randint(b0 + 1, b1 - 1)
            rects += [(a0, b0, a1, m), (a0, m, a1, b1)]
        else:
            rects.append((a0, b0, a1, b1))
            break
    return rects


def _boxes(rng, mode=None):
    """Axis-aligned boxes (x, y, z, sx, sy, sz) in cell units, by one of several builders."""
    mode = mode or rng.choice(["beams", "beams", "frames", "stairs", "stack", "pillars", "arches", "cross", "ziggurat"])
    t = rng.choice([2, 2, 3])
    out = []
    if mode == "beams":                                       # one beam that turns in 3D
        x = y = z = 0
        last = None
        for _ in range(rng.randint(4, 7)):
            ax = rng.choice([a for a in "xyz" if a != last])
            last = ax
            ln = rng.randint(2, 5) * t * rng.choice([1, -1])
            if ax == "x":
                out.append((min(x, x + ln), y, z, abs(ln) + t, t, t))
                x += ln
            elif ax == "y":
                out.append((x, min(y, y + ln), z, t, abs(ln) + t, t))
                y += ln
            else:
                out.append((x, y, min(z, z + ln), t, t, abs(ln) + t))
                z += ln
    elif mode == "frames":                                    # rectangular frames standing in different planes
        for _ in range(rng.randint(2, 3)):
            a, b = rng.randint(3, 5) * t, rng.randint(3, 5) * t
            ox, oy, oz = rng.randint(-3, 3), rng.randint(-3, 3), rng.randint(-2, 2)
            plane = rng.choice(["xz", "yz", "xy"])
            def put(u, v, su, sv):                            # noqa: E306
                if plane == "xz":
                    out.append((ox + u, oy, oz + v, su, t, sv))
                elif plane == "yz":
                    out.append((ox, oy + u, oz + v, t, su, sv))
                else:
                    out.append((ox + u, oy + v, oz, su, sv, t))
            put(0, 0, a, t)
            put(0, b - t, a, t)
            put(0, t, t, b - 2 * t)
            put(a - t, t, t, b - 2 * t)
    elif mode == "stairs":
        n = rng.randint(5, 9)
        w = rng.randint(2, 5)
        d = rng.choice(["x", "y"])
        for i in range(n):
            out.append((i, 0, 0, 1, w, i + 1) if d == "x" else (0, i, 0, w, 1, i + 1))
        if rng.random() < 0.5:
            out.append((-1, -1, 0, n + 2, 1, 1) if d == "x" else (-1, -1, 0, 1, n + 2, 1))
    elif mode == "stack":
        for _ in range(rng.randint(5, 9)):
            sx, sy, sz = rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4)
            out.append((rng.randint(-3, 3), rng.randint(-3, 3), rng.randint(0, 4), sx, sy, sz))
    elif mode == "arches":                                    # a row of gates: two posts and a lintel each
        n = rng.randint(2, 4)
        hgt, span = rng.randint(4, 7), rng.randint(2, 4)
        d = rng.choice(["x", "y"])
        for i in range(n):
            o = i * (span + 2 * t + rng.randint(1, 2))
            for b in ((o, 0, 0, t, t, hgt), (o + span + t, 0, 0, t, t, hgt), (o, 0, hgt, span + 2 * t, t, t)):
                out.append(b if d == "x" else (b[1], b[0], b[2], b[4], b[3], b[5]))
    elif mode == "cross":                                     # three beams through one centre
        a = rng.randint(3, 5) * t
        out += [(-a, 0, 0, 2 * a + t, t, t), (0, -a, 0, t, 2 * a + t, t), (0, 0, -a, t, t, 2 * a + t)]
    elif mode == "ziggurat":                                  # stepped tower
        n = rng.randint(3, 5)
        base = n * 2 + rng.randint(0, 2)
        for i in range(n):
            out.append((i, i, i * 2, base - 2 * i, base - 2 * i, 2))
    elif mode == "room":                                      # a corner room: floor and two walls cut into panels, blocks inside
        N, h = rng.randint(8, 12), rng.randint(6, 9)
        for x0, y0, x1, y1 in _split(rng, 0, 0, N, N, rng.randint(4, 8)):
            out.append((x0, y0, 0, x1 - x0, y1 - y0, 1))
        for u0, v0, u1, v1 in _split(rng, 0, 1, N, h + 1, rng.randint(3, 7)):
            out.append((u0, -1, v0, u1 - u0, 1, v1 - v0))
        for u0, v0, u1, v1 in _split(rng, 0, 1, N, h + 1, rng.randint(3, 7)):
            out.append((-1, u0, v0, 1, u1 - u0, v1 - v0))
        for _ in range(rng.randint(1, 3)):
            sx, sy, sz = rng.randint(1, 3), rng.randint(1, 3), rng.randint(1, 4)
            out.append((rng.randint(2, N - sx - 1), rng.randint(2, N - sy - 1), 1, sx, sy, sz))
    elif mode == "field":                                     # a city-like field of blocks filling the page
        G = rng.randint(12, 18)
        cs = rng.choice([1, 2])
        f1, f2, ph = rng.uniform(0.2, 0.5), rng.uniform(0.2, 0.5), rng.uniform(0, 6)
        for i in range(0, G, cs):
            for j in range(0, G, cs):
                hgt = 1 + int(max(0, 3.5 + 3 * math.sin(i * f1 + ph) * math.cos(j * f2) + rng.uniform(-1.5, 1.5)))
                out.append((i, j, 0, cs, cs, hgt))
    else:                                                     # pillars of different heights on a slab
        g = rng.randint(3, 5)
        out.append((0, 0, 0, g * 2, g * 2, 1))
        for i in range(g):
            for j in range(g):
                if rng.random() < 0.55:
                    out.append((i * 2, j * 2, 1, 1, 1, rng.randint(1, 7)))
    return mode, out


def op_iso(rng, W, H, pal=None):
    return _iso(rng, W, H)


def op_iso_room(rng, W, H, pal=None):
    return _iso(rng, W, H, mode="room", style="op_iso_room")


def op_iso_stripes(rng, W, H, pal=None):
    """Isometric blocks with every face striped, the stripes turning from face to face, like a black and white mural."""
    doc, info = _iso(rng, W, H, mode=rng.choice(["stack", "beams", "frames", "stairs", "cross"]), style="op_iso_stripes",
                     pool=["stripes", "stripes", "stripes", "fine", "chevrons"])
    info["title_parts"] = ["Isometric Striped Blocks, 3D Geometric Structure with Bold Stripes Turning from Face to Face, "
                           "Op Art Mural Style Abstract Graphic"] + list(info["title_parts"][1:])
    return doc, info


def op_iso_field(rng, W, H, pal=None):
    return _iso(rng, W, H, mode="field", style="op_iso_field")


def _iso(rng, W, H, mode=None, style="op_iso", pool=None):
    import pyclipper as pc
    spec_name, spec, ink = _scheme(rng)
    mode, boxes = _boxes(rng, mode)
    cells = {}
    for bi, (x0, y0, z0, sx, sy, sz) in enumerate(boxes):
        for i in range(x0, x0 + sx):
            for j in range(y0, y0 + sy):
                for k in range(z0, z0 + sz):
                    cells.setdefault((i, j, k), bi)
    c30 = math.cos(math.pi / 6)

    def iso(x, y, z):
        return ((x - y) * c30, (x + y) * 0.5 - z)
    pts = [iso(i + a, j + b, k + c) for (i, j, k) in cells for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    crop = rng.random() < (1.0 if mode == "field" else 0.0 if mode == "room" else 0.3)   # zoomed in, running off the page
    fit = (1.25 if crop else 0.8) * min(W / (maxx - minx), H / (maxy - miny))
    if mode == "field":
        fit = max(W / (maxx - minx), H / (maxy - miny)) * 1.85
    ox, oy = W / 2 - (minx + maxx) / 2 * fit, H / 2 - (miny + maxy) / 2 * fit

    def scr(x, y, z):
        a, b = iso(x, y, z)
        return (ox + a * fit, oy + b * fit)
    # what each box face is painted with: (kind, along_u); a beam's long faces often share one spectrum running along it
    pool = pool or PATTERNS + ["spectrum", "spectrum", "greys", "solid", "glow"]
    face_kind = {}
    for bi, (x0, y0, z0, sx, sy, sz) in enumerate(boxes):
        long_ax = max((sx, "x"), (sy, "y"), (sz, "z"))[1]
        run = rng.random() < 0.45
        shared = rng.choice(["spectrum", "greys"]) if "spectrum" in pool else rng.choice(pool)
        for f in "xyz":
            kind = shared if run and f != long_ax else rng.choice(pool)
            face_kind[(bi, f)] = kind
    papers = {"z": PAPER, "x": shade(PAPER, -0.1), "y": shade(PAPER, -0.22)}
    tone = {"z": 0.0, "x": -0.08, "y": -0.2}
    cache = {}
    seam = min(W, H) * 0.0012 * SC

    def face_paint(bi, f):
        """Paint of one box face in screen space: [(colour, clipper polys)]."""
        if (bi, f) in cache:
            return cache[(bi, f)]
        x0, y0, z0, sx, sy, sz = boxes[bi]
        if f == "z":
            Lu, Lv, origin, U, V = sx, sy, (x0, y0, z0 + sz), (1, 0, 0), (0, 1, 0)
        elif f == "x":
            Lu, Lv, origin, U, V = sy, sz, (x0 + sx, y0, z0 + sz), (0, 1, 0), (0, 0, -1)
        else:
            Lu, Lv, origin, U, V = sx, sz, (x0, y0 + sy, z0 + sz), (1, 0, 0), (0, 0, -1)
        along_u = Lu >= Lv
        out = []
        for col, rings in _face_fill(rng, spec, face_kind[(bi, f)], Lu, Lv, along_u, ink, papers[f]):
            rings = rings if rings and isinstance(rings[0], list) or (rings and rings[0] is None) else [rings]
            mapped = []
            for r in rings:
                if r is None:
                    mapped.append(None)
                    continue
                mapped.append([scr(origin[0] + U[0] * u + V[0] * v, origin[1] + U[1] * u + V[1] * v, origin[2] + U[2] * u + V[2] * v)
                               for u, v in r])
            if col not in (papers[f], ink) and f != "z":
                col = shade(col, tone[f])
            out.append((col, _union(_polys(mapped))))
        cache[(bi, f)] = out
        return out
    bg = rng.choice(["#F4F4F2", "#FFFFFF", "#EDEDEB", "#0A0A0C"])
    doc = Doc(W, H, bg)
    doc.layer("Shadow")
    doc.layer("Faces")
    if bg != "#0A0A0C":                                       # a soft floor shadow under the piece
        sh = []
        for (i, j, k) in cells:
            if (i, j, k - 1) not in cells:
                q = [scr(i + 0.6, j + 0.6, -0.05), scr(i + 1.6, j + 0.6, -0.05), scr(i + 1.6, j + 1.6, -0.05), scr(i + 0.6, j + 1.6, -0.05)]
                sh.append(q)
        R = _union(_polys(sh)) if sh else []
        if R:
            doc.add("Shadow", Shape(evenodd=True, path=_to_path(R), fill=shade(bg, -0.12)))
    for (i, j, k) in sorted(cells, key=lambda c: (c[0] + c[1] + c[2], c[2])):
        bi = cells[(i, j, k)]
        faces = []
        if (i, j, k + 1) not in cells:
            faces.append(("z", [scr(i, j, k + 1), scr(i + 1, j, k + 1), scr(i + 1, j + 1, k + 1), scr(i, j + 1, k + 1)]))
        if (i + 1, j, k) not in cells:
            faces.append(("x", [scr(i + 1, j, k), scr(i + 1, j + 1, k), scr(i + 1, j + 1, k + 1), scr(i + 1, j, k + 1)]))
        if (i, j + 1, k) not in cells:
            faces.append(("y", [scr(i, j + 1, k), scr(i + 1, j + 1, k), scr(i + 1, j + 1, k + 1), scr(i, j + 1, k + 1)]))
        for f, quad in faces:
            co = pc.PyclipperOffset()
            co.AddPaths(_polys([quad]), pc.JT_MITER, pc.ET_CLOSEDPOLYGON)
            Q = co.Execute(seam)                              # a hair larger, so neighbouring cube faces meet without a seam
            for col, P in face_paint(bi, f):
                R = _clip(P, Q, pc.CT_INTERSECTION)
                if R:
                    doc.add("Faces", Shape(evenodd=True, path=_to_path(R), fill=col))
    what = {"beams": "Turning Beam", "frames": "Frames", "stairs": "Staircase", "stack": "Stacked Blocks", "pillars": "Pillars",
            "arches": "Arches", "cross": "Cross", "ziggurat": "Stepped Tower", "room": "Room", "field": "Block City"}[mode]
    title = (f"Isometric Op Art {what}, 3D Geometric Structure with Black and White Optical Patterns and Pixelated {spec_name.title()} "
             f"Gradient Faces, Abstract Modern Art")
    if mode == "room":
        title = (f"Isometric Op Art Room, Floor and Walls Tiled with Black and White Optical Pattern Panels and Pixelated {spec_name.title()} "
                 f"Gradient Blocks, 3D Abstract Geometric Interior")
    if mode == "field":
        title = (f"Isometric Op Art Block City Background, Field of 3D Blocks with Optical Patterns and Pixelated {spec_name.title()} "
                 f"Gradient Faces, Full Frame Abstract Geometric Pattern")
    seal(doc, W, H)
    return doc, _info(style, f"Isometric Op Art {what}", title, [f"Isometric Op Art {what}", "Isometric Op Art", "3D Op Art Structure"],
                      "An isometric structure whose faces carry optical patterns, grey steps and stepped spectrum gradients.",
                      ["isometric", "3d", "op art", "optical illusion", "geometric", "black and white", "stripes", "checkered", "gradient",
                       "spectrum", "pixel", "abstract", "modern", "structure", "architecture", "contemporary"],
                      [INK, PAPER] + _ramp(spec, 5)[2:3], bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- 2D mosaic
def op_mosaic(rng, W, H, pal=None):
    import pyclipper as pc
    spec_name, spec, ink = _scheme(rng)
    gap = min(W, H) * rng.choice([0, 0, 0.006, 0.012])
    rects = [(0.0, 0.0, float(W), float(H))]
    target = rng.randint(7, 16)
    while len(rects) < target:                                # split the biggest panels, at off-centre places
        rects.sort(key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
        x0, y0, x1, y1 = rects.pop()
        f = rng.choice([0.5, 1 / 3, 2 / 3, 0.25, 0.75, 0.38, 0.62])
        if (x1 - x0) > (y1 - y0) * rng.uniform(0.7, 1.3):
            xm = x0 + (x1 - x0) * f
            rects += [(x0, y0, xm, y1), (xm, y0, x1, y1)]
        else:
            ym = y0 + (y1 - y0) * f
            rects += [(x0, y0, x1, ym), (x0, ym, x1, y1)]
    bg = rng.choice([INK, PAPER])
    doc = Doc(W, H, bg)
    doc.layer("Panels")
    pool = PATTERNS + ["spectrum", "spectrum", "greys", "glow"]
    n_spec = 0
    for x0, y0, x1, y1 in rects:
        x0, y0, x1, y1 = x0 + gap / 2, y0 + gap / 2, x1 - gap / 2, y1 - gap / 2
        cell = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        parts = [cell]
        if rng.random() < 0.25:                               # cut into two triangles
            parts = [[cell[0], cell[1], cell[2]], [cell[0], cell[2], cell[3]]] if rng.random() < 0.5 else \
                [[cell[0], cell[1], cell[3]], [cell[1], cell[2], cell[3]]]
        for part in parts:
            kind = rng.choice(pool)
            if kind == "spectrum":
                n_spec += 1
            P = _polys([part])
            xs, ys = [p[0] for p in part], [p[1] for p in part]
            bx0, by0, bx1, by1 = min(xs), min(ys), max(xs), max(ys)
            Lu, Lv = bx1 - bx0, by1 - by0
            unit = min(W, H) / 10
            for col, rings in _face_fill(rng, spec, kind, Lu / unit, Lv / unit, Lu >= Lv if rng.random() < 0.7 else Lu < Lv, ink, PAPER):
                rings = rings if rings and (isinstance(rings[0], list) or rings[0] is None) else [rings]
                mapped = [None if r is None else [(bx0 + u * unit, by0 + v * unit) for u, v in r] for r in rings]
                R = _clip(_union(_polys(mapped)), P, pc.CT_INTERSECTION)
                if R:
                    doc.add("Panels", Shape(evenodd=True, path=_to_path(R), fill=col))
    title = (f"Op Art Mosaic of Geometric Panels, Black and White Optical Illusion Patterns with Pixelated {spec_name.title()} Gradient Blocks, "
             f"Stripes, Circles, Chevrons and Checks, Abstract Modern Background")
    seal(doc, W, H)
    return doc, _info("op_mosaic", "Op Art Panel Mosaic", title, ["Op Art Mosaic", "Geometric Op Art Panels", "Optical Pattern Mosaic"],
                      "The page split into panels and triangles, each with its own optical pattern, spectrum or grey steps.",
                      ["op art", "optical illusion", "mosaic", "geometric", "black and white", "stripes", "chevron", "concentric", "checkered",
                       "gradient", "spectrum", "pixel", "abstract", "modern", "pattern", "background"],
                      [INK, PAPER] + _ramp(spec, 5)[2:3], bg, element=False, extra={"themed": True, "noun": ""})


STYLES = {"op_iso": "Isometric op art structures", "op_iso_room": "Isometric op art room (mosaic walls)",
          "op_iso_field": "Isometric op art block city", "op_iso_stripes": "Isometric striped blocks", "op_mosaic": "Op art panel mosaic"}
GENERATORS = {k: globals()[k] for k in STYLES}
