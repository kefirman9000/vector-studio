"""Black and white op art with pixel spectrum (general techniques):
  pixel_stairs   - big-pixel diagonal bands, each stepping through a spectrum across its width, climbing like stairs over black
  zigzag_lines   - fine parallel lines bent into sharp zigzags; bands where the zigzag shifts make the field shimmer
  split_canvas   - the page cut on diagonals into areas of fine stripes, zigzag lines, a white grid, pixel stairs and a
                   stepped grey cylinder"""
import math

from .core import Doc, Shape, polygon
from .refs7 import _info
from .retro3d import seal
from .overprint import _union, _polys, _clip, _to_path
from .spectrum import SPECTRA, _ramp, spec_pick

INK, PAPER = "#0B0B0E", "#F7F7F5"


def _put(doc, layer, rings, clip, col):
    import pyclipper as pc
    if clip is not None and not clip:                        # an empty area (e.g. a band off the page): nothing to draw
        return
    R = _clip(_union(_polys(rings)), clip, pc.CT_INTERSECTION) if clip is not None else _union(_polys(rings))
    if R:
        doc.add(layer, Shape(evenodd=True, path=_to_path(R), fill=col))


def _stairs(rng, x0, y0, x1, y1, spec, cell):
    """Diagonal staircase bands in big pixels: -> {colour: [squares]}."""
    out = {}
    nb = rng.choice([3, 4, 4])                               # of every 4 band slots, how many are drawn
    width = rng.choice([8, 10, 12, 14])                      # cells across a band
    gap = rng.choice([2, 3, 5])
    cols = _ramp(spec, width)
    nx, ny = int((x1 - x0) / cell) + 2, int((y1 - y0) / cell) + 2
    slope = rng.choice([1, 1, 2])
    flip = rng.random() < 0.5
    for j in range(ny):
        for i in range(nx):
            d = (i - j // slope) if not flip else (i + j // slope)
            k = d % (width + gap)
            if k < width and (d // (width + gap)) % 4 < nb:
                x, y = x0 + i * cell, y0 + j * cell
                e = cell * 0.03
                out.setdefault(cols[k], []).append([(x - e, y - e), (x + cell + e, y - e), (x + cell + e, y + cell + e), (x - e, y + cell + e)])
    return out


def _zigzag(x0, y0, x1, y1, pitch, amp, period, lw, shift=0.0):
    out = []
    y = y0 - amp * 2
    while y < y1 + amp * 2:
        top = []
        x = x0 - period
        k = 0
        while x <= x1 + period:
            top.append((x, y + (amp if k % 2 else 0) + shift))
            x += period / 2
            k += 1
        out.append(top + [(px, py + lw) for px, py in top[::-1]])
        y += pitch
    return out


def _vivid_spec(rng):
    from . import params
    name = spec_pick(rng)
    if params.get().spectrum not in SPECTRA and name in ("ice", "mono", "candy"):
        name = rng.choice(["spectrum", "fire", "holo", "rainbow", name])
    return name


def pixel_stairs(rng, W, H, pal=None):
    name = _vivid_spec(rng)
    spec = SPECTRA[name]
    doc = Doc(W, H, INK)
    doc.layer("Pixels")
    cell = min(W, H) / rng.choice([24, 32, 40])
    for col, sq in _stairs(rng, 0, 0, W, H, spec, cell).items():
        _put(doc, "Pixels", sq, None, col)
    seal(doc, W, H)
    title = (f"Pixel Spectrum Staircase Bands, Big Square Pixels Stepping Through {name.title()} Colors in Diagonal Stairs on Black, "
             f"Retro Digital Abstract Background")
    return doc, _info("pixel_stairs", "Pixel Spectrum Stairs", title, ["Pixel Spectrum Stairs", "Diagonal Pixel Gradient Bands", "8 Bit Spectrum Steps"],
                      "Big-pixel diagonal bands stepping through a spectrum across their width, over black.",
                      ["pixel", "pixelated", "spectrum", "gradient", "stairs", "diagonal", "bands", "8 bit", "retro", "digital",
                       "abstract", "background", "black", "glitch"], _ramp(spec, 5)[1:4], INK, element=False, extra={"themed": True, "noun": ""})


def zigzag_lines(rng, W, H, pal=None):
    dark = rng.random() < 0.5
    bg, fg = (INK, PAPER) if dark else (PAPER, INK)
    colour = rng.random() < 0.3
    spec = SPECTRA[spec_pick(rng)]
    doc = Doc(W, H, bg)
    doc.layer("Lines")
    m = min(W, H)
    pitch = m / rng.choice([32, 42, 54])
    lw = pitch * 0.5
    period = m / rng.choice([3, 4, 6])
    amp = pitch * rng.uniform(1.5, 3)
    nb = rng.choice([3, 4, 5])                               # bands across the page, each with the zigzag shifted
    ang = rng.choice([0.0, 0.0, -0.45, 0.45])
    c, s = math.cos(ang), math.sin(ang)
    D = math.hypot(W, H)
    edges = sorted(rng.uniform(-H * 0.45, H * 0.45) if abs(s) < 0.1 else rng.uniform(-D * 0.35, D * 0.35) for _ in range(nb - 1))
    edges = [-D] + edges + [D]
    import pyclipper as pc
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    for b in range(nb):
        band = [(-D, edges[b]), (D, edges[b]), (D, edges[b + 1]), (-D, edges[b + 1])]
        band = [(W / 2 + u * c - v * s, H / 2 + u * s + v * c) for u, v in band]
        clip = _clip(_polys([band]), page, pc.CT_INTERSECTION)
        shift = (b % 2) * pitch / 2 + rng.uniform(0, pitch)
        per = period * (1 if b % 2 == 0 else rng.choice([0.75, 1, 1.5]))
        a_ = min(amp, per * 0.3)                             # keep the slopes gentle so lines stay thick
        rings = _zigzag(-D, -D, D, D, pitch, a_, per, lw, shift)
        rings = [[(W / 2 + u * c - v * s, H / 2 + u * s + v * c) for u, v in r] for r in rings]
        _put(doc, "Lines", rings, clip, _ramp(spec, nb + 2)[b + 1] if colour else fg)
    seal(doc, W, H)
    title = ("Zigzag Line Field Op Art, Fine Parallel Lines Bent into Sharp Zigzags in Shifted Bands, Shimmering Optical Illusion, "
             f"{'Spectrum' if colour else 'Black and White'} Abstract Background")
    return doc, _info("zigzag_lines", "Zigzag Line Field", title, ["Zigzag Line Field", "Op Art Zigzag Lines", "Shimmering Line Bands"],
                      "Fine parallel lines bent into sharp zigzags, in bands where the zigzag shifts.",
                      ["zigzag", "lines", "op art", "optical illusion", "chevron", "stripes", "shimmer", "moire", "black and white",
                       "geometric", "abstract", "background", "pattern", "modern"], [fg, bg], bg, element=False, extra={"themed": True, "noun": ""})


def split_canvas(rng, W, H, pal=None):
    import pyclipper as pc
    name = _vivid_spec(rng)
    spec = SPECTRA[name]
    doc = Doc(W, H, INK)
    for ln in ("Areas", "Cylinder"):
        doc.layer(ln)
    m = min(W, H)
    # cut the page with a few straight lines into convex areas
    areas = [[(0, 0), (W, 0), (W, H), (0, H)]]
    for _ in range(rng.choice([3, 4, 5])):
        ang = rng.uniform(0, math.pi)
        px, py = rng.uniform(0.2, 0.8) * W, rng.uniform(0.2, 0.8) * H
        nx, ny = math.cos(ang), math.sin(ang)
        new = []
        for a in areas:
            side = lambda p: (p[0] - px) * nx + (p[1] - py) * ny       # noqa: E731
            A = _cut(a, side, 1)
            B = _cut(a, side, -1)
            new += [q for q in (A, B) if len(q) >= 3]
        areas = new
    kinds = ["stripes", "stripes", "zigzag", "grid", "stairs", "stairs", "fine", "solid"]
    pitch = m / rng.choice([50, 70])
    for a in areas:
        clip = _polys([a])
        kind = rng.choice(kinds)
        xs, ys = [p[0] for p in a], [p[1] for p in a]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        if kind in ("stripes", "fine"):
            ang = rng.choice([0.0, math.pi / 4, -math.pi / 4, math.pi / 2, rng.uniform(-1, 1)])
            p_ = pitch * (1 if kind == "stripes" else 0.5)
            c, s = math.cos(ang), math.sin(ang)
            D = math.hypot(x1 - x0, y1 - y0)
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            rings, t = [], -D
            while t < D:
                rings.append([(mx + u * c - v * s, my + u * s + v * c) for u, v in ((-D, t), (D, t), (D, t + p_ * 0.5), (-D, t + p_ * 0.5))])
                t += p_
            doc.add("Areas", Shape(evenodd=True, path=_to_path(clip), fill=INK))
            _put(doc, "Areas", rings, clip, PAPER)
        elif kind == "zigzag":
            doc.add("Areas", Shape(evenodd=True, path=_to_path(clip), fill=INK))
            _put(doc, "Areas", _zigzag(x0, y0, x1, y1, pitch, pitch * 2.5, m / 6, pitch * 0.45), clip, PAPER)
        elif kind == "grid":
            doc.add("Areas", Shape(evenodd=True, path=_to_path(clip), fill=INK))
            g, lw, rings = m / rng.choice([14, 20]), m * 0.003, []
            x = x0
            while x < x1:
                rings.append([(x, y0), (x + lw, y0), (x + lw, y1), (x, y1)])
                x += g
            y = y0
            while y < y1:
                rings.append([(x0, y), (x1, y), (x1, y + lw), (x0, y + lw)])
                y += g
            _put(doc, "Areas", rings, clip, PAPER)
        elif kind == "stairs":
            doc.add("Areas", Shape(evenodd=True, path=_to_path(clip), fill=INK))
            for col, sq in _stairs(rng, x0, y0, x1, y1, spec, m / rng.choice([24, 32])).items():
                _put(doc, "Areas", sq, clip, col)
        else:
            doc.add("Areas", Shape(evenodd=True, path=_to_path(clip), fill=rng.choice([INK, PAPER])))
    if rng.random() < 0.6:                                   # a stepped grey cylinder standing in front
        cw, ch = m * rng.uniform(0.22, 0.32), m * rng.uniform(0.25, 0.4)
        cx, cy = W * rng.uniform(0.35, 0.65), H * rng.uniform(0.3, 0.6)
        n = 18
        greys = _ramp(["#0B0B0E", "#6E6E73", "#F7F7F5", "#9A9A9E", "#2A2A2E", "#0B0B0E"], n)
        for k in range(n):
            xa, xb = cx - cw / 2 + cw * k / n, cx - cw / 2 + cw * (k + 1) / n + cw * 0.004
            doc.add("Cylinder", Shape(polygon([(xa, cy - ch / 2), (xb, cy - ch / 2), (xb, cy + ch / 2), (xa, cy + ch / 2)]), fill=greys[k]))
    seal(doc, W, H)
    _ = pc
    title = (f"Op Art Split Canvas, Diagonal Areas of Black and White Stripes, Zigzag Lines and Grids with Pixel {name.title()} "
             f"Spectrum Stairs, Contemporary Geometric Abstract Art")
    return doc, _info("split_canvas", "Op Art Split Canvas", title, ["Op Art Split Canvas", "Stripes and Pixel Spectrum", "Black White Spectrum Composition"],
                      "The page cut on diagonals into areas of stripes, zigzag lines, grids and pixel spectrum stairs.",
                      ["op art", "black and white", "stripes", "zigzag", "grid", "pixel", "spectrum", "gradient", "geometric",
                       "abstract", "contemporary", "modern", "composition", "art"], [INK, PAPER] + _ramp(spec, 5)[2:3], INK,
                      element=False, extra={"themed": True, "noun": ""})


def _cut(poly, side, sign):
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = side(p) * sign, side(q) * sign
        if fp >= 0:
            out.append(p)
        if (fp < 0) != (fq < 0) and fp != fq:
            t = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


STYLES = {"pixel_stairs": "Pixel spectrum stairs", "zigzag_lines": "Zigzag line field", "split_canvas": "Op art split canvas"}
GENERATORS = {k: globals()[k] for k in STYLES}
