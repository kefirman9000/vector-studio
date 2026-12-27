"""More from the op art / spectrum references (general techniques):
  metal_conic   - stepped conic gradients: brushed metal or iridescent, full page or on a square / octagon plate with
                  coloured offset plates peeking out behind
  pixel_flames  - columns of big pixels stepping through a spectrum, each column shifted so the colours climb in jagged flames
  line_strata   - rows of thin vertical colour lines; each row a gradient whose bright spot drifts from row to row
  tri_grid      - a grid of right triangles whose size changes across the page (black and white or spectrum rows)"""
import math

from .core import Doc, Shape, polygon
from .refs7 import _info
from .retro3d import seal
from .overprint import _union, _polys, _clip, _to_path
from .spectrum import SPECTRA, _ramp, spec_pick

INK, PAPER = "#0B0B0E", "#F7F7F5"
METAL = ["#2A2F4F", "#5C6390", "#B8BCD6", "#FFFFFF", "#C9C2CF", "#6B6890", "#2A2F4F"]
IRIS = ["#2B3A8C", "#3F6BE0", "#36C2C9", "#7DE07A", "#F2E35A", "#F59A3A", "#E8455A", "#9B4FD8", "#2B3A8C"]


def _vivid(rng):
    from . import params
    name = spec_pick(rng)
    if params.get().spectrum not in SPECTRA and name in ("ice", "mono", "candy"):
        name = rng.choice(["spectrum", "fire", "holo", "rainbow"])
    return name


def metal_conic(rng, W, H, pal=None):
    import pyclipper as pc
    look = rng.choice(["metal", "metal", "iris", "spectrum"])
    stops = METAL if look == "metal" else IRIS if look == "iris" else SPECTRA[_vivid(rng)] + SPECTRA[_vivid(rng)][:1]
    plate = rng.choice(["page", "square", "octagon", "circle"])
    bg = PAPER if plate != "page" else INK
    doc = Doc(W, H, bg)
    doc.layer("Behind")
    doc.layer("Plate")
    m = min(W, H)
    cx, cy = W / 2, H / 2
    R = m * 0.4
    reps = 2 if look == "metal" else 1
    n = rng.choice([72, 96, 120]) * 4
    ring = (stops + stops[1:]) if reps == 2 else stops
    cols = _ramp(ring, n + 1)[:n]
    a0 = rng.uniform(0, 2 * math.pi)
    if plate == "page":
        outline = [(0, 0), (W, 0), (W, H), (0, H)]
        ccx, ccy = W * rng.uniform(0.35, 0.65), H * rng.uniform(0.35, 0.65)
    else:
        ccx, ccy = cx, cy
        rot = rng.uniform(-0.15, 0.15)
        if plate == "circle":
            outline = [(cx + R * math.cos(q * math.pi / 90), cy + R * math.sin(q * math.pi / 90)) for q in range(180)]
        else:
            k = 4 if plate == "square" else 8
            r_ = R * (1.12 if k == 4 else 1.04)
            outline = [(cx + r_ * math.cos(rot + math.pi / k + q * 2 * math.pi / k), cy + r_ * math.sin(rot + math.pi / k + q * 2 * math.pi / k))
                       for q in range(k)]
        # coloured plates behind, turned and offset so their edges show
        for c in rng.sample(["#F27BB0", "#3FA9F5", "#F7E03C", "#7DE07A", "#B794E0"], rng.choice([2, 3])):
            t = rng.uniform(-0.12, 0.12)
            dx, dy = rng.uniform(-0.03, 0.03) * m, rng.uniform(-0.03, 0.03) * m
            ps = [(cx + dx + (x - cx) * math.cos(t) - (y - cy) * math.sin(t), cy + dy + (x - cx) * math.sin(t) + (y - cy) * math.cos(t))
                  for x, y in outline]
            doc.add("Behind", Shape(polygon(ps), fill=c))
    O = _polys([outline])
    D = math.hypot(W, H) * 1.5
    for i in range(n):
        a, b = a0 + 2 * math.pi * i / n, a0 + 2 * math.pi * (i + 1) / n + 0.003
        wedge = [(ccx, ccy), (ccx + D * math.cos(a), ccy + D * math.sin(a)), (ccx + D * math.cos((a + b) / 2), ccy + D * math.sin((a + b) / 2)),
                 (ccx + D * math.cos(b), ccy + D * math.sin(b))]
        Rg = _clip(_polys([wedge]), O, pc.CT_INTERSECTION)
        if Rg:
            doc.add("Plate", Shape(evenodd=True, path=_to_path(Rg), fill=cols[i]))
    seal(doc, W, H)
    what = {"metal": "Brushed Metal", "iris": "Iridescent", "spectrum": "Spectrum"}[look]
    where = "Background" if plate == "page" else f"{plate.title()} Plate"
    title = f"{what} Conic Gradient {where}, Stepped Radial Sweep of Color Like Anodized Metal, Modern Abstract Art"
    return doc, _info("metal_conic", f"{what} Conic Gradient", title, [f"{what} Conic Gradient", "Anodized Conic Sweep", "Radial Metal Gradient"],
                      f"A stepped conic gradient in {what.lower()} tones" + ("" if plate == "page" else f" on a {plate} plate") + ".",
                      ["conic gradient", "metallic", "iridescent", "holographic", "radial", "gradient", "chrome", "anodized", "abstract",
                       "modern", "minimal", "background", "art", "spectrum"], cols[::n // 3][:3], bg, element=False, extra={"themed": True, "noun": ""})


def pixel_flames(rng, W, H, pal=None):
    name = _vivid(rng)
    spec = SPECTRA[name]
    doc = Doc(W, H, INK)
    doc.layer("Pixels")
    nx = rng.choice([16, 20, 24, 30])
    cell = W / nx
    ny = int(math.ceil(H / cell))
    band = rng.choice([8, 10, 12])                           # pixels in one flame, rest of the period is black
    period = band + rng.choice([3, 5, 8])
    cols = _ramp(spec, band + 2)[1:-1]
    mode = rng.choice(["saw", "walk", "wave"])
    off, o = [], 0
    for i in range(nx):
        if mode == "saw":
            o = (i % rng.choice([3, 4])) * 2 + i
        elif mode == "walk":
            o += rng.choice([1, 2, 2, 3, -1])
        else:
            o = int(4 * math.sin(i / nx * 2 * math.pi * 1.5) + i * 0.8)
        off.append(o)
    by = {}
    for i in range(nx):
        for j in range(ny):
            k = (j + off[i]) % period
            if k < band:
                x, y, e = i * cell, j * cell, cell * 0.02
                by.setdefault(cols[k], []).append([(x - e, y - e), (x + cell + e, y - e), (x + cell + e, y + cell + e), (x - e, y + cell + e)])
    for c, sq in by.items():
        doc.add("Pixels", Shape(evenodd=True, path=_to_path(_union(_polys(sq))), fill=c))
    seal(doc, W, H)
    title = (f"Pixel Spectrum Flames, Columns of Big Pixels Stepping Through {name.title()} Colors in Jagged Climbing Bands on Black, "
             f"Retro Digital Abstract Background")
    return doc, _info("pixel_flames", "Pixel Spectrum Flames", title, ["Pixel Spectrum Flames", "Jagged Pixel Gradient Columns", "8 Bit Flame Bands"],
                      "Columns of big pixels stepping through a spectrum, shifted so the colours climb in jagged flames.",
                      ["pixel", "pixelated", "spectrum", "gradient", "flames", "zigzag", "jagged", "8 bit", "retro", "digital",
                       "abstract", "background", "black", "glitch"], cols[2:5], INK, element=False, extra={"themed": True, "noun": ""})


def line_strata(rng, W, H, pal=None):
    name = _vivid(rng)
    spec = SPECTRA[name]
    dark = rng.random() < 0.6
    bg = INK if dark else PAPER
    doc = Doc(W, H, bg)
    doc.layer("Lines")
    rows = rng.choice([10, 14, 18, 24])
    rh = H / rows
    gap = rh * rng.choice([0.0, 0.08, 0.15])
    n = rng.choice([90, 120, 160])
    lw = W / n * rng.uniform(0.55, 0.8)
    cols = _ramp(spec, 32)
    ph, amp, f = rng.uniform(0, 6), rng.uniform(0.15, 0.35), rng.uniform(0.6, 1.6)
    width = rng.uniform(0.7, 1.2)
    by = {}
    for r in range(rows):
        centre = 0.5 + amp * math.sin(r / rows * 2 * math.pi * f + ph)
        y0, y1 = r * rh + gap / 2, (r + 1) * rh - gap / 2
        for i in range(n):
            t = (i + 0.5) / n
            u = (t - centre) / width + 0.5                  # where this line sits along the gradient
            k = min(31, max(0, int(u * 32)))
            x = t * W - lw / 2
            by.setdefault(cols[k], []).append([(x, y0), (x + lw, y0), (x + lw, y1), (x, y1)])
    for c, rs in by.items():
        doc.add("Lines", Shape(evenodd=True, path=_to_path(_union(_polys(rs))), fill=c))
    seal(doc, W, H)
    title = (f"Spectrum Line Strata, Rows of Thin Vertical {name.title()} Color Lines Whose Gradient Drifts Row by Row, "
             f"Kinetic Chromatic Abstract Background")
    return doc, _info("line_strata", "Spectrum Line Strata", title, ["Spectrum Line Strata", "Chromatic Line Rows", "Drifting Gradient Lines"],
                      "Rows of thin vertical colour lines, each a gradient whose bright spot drifts from row to row.",
                      ["lines", "vertical", "rows", "spectrum", "gradient", "chromatic", "kinetic", "op art", "stripes", "abstract",
                       "background", "colorful", "modern", "texture"], cols[8:24:8], bg, element=False, extra={"themed": True, "noun": ""})


def tri_grid(rng, W, H, pal=None):
    colour = rng.random() < 0.4
    name = _vivid(rng)
    spec = SPECTRA[name]
    bg, fg = (PAPER, INK) if rng.random() < 0.6 else (INK, PAPER)
    doc = Doc(W, H, bg)
    doc.layer("Triangles")
    nx = rng.choice([12, 16, 20])
    cw = W / nx
    ny = int(math.ceil(H / cw))
    ch = H / ny
    mode = rng.choice(["rows", "cols", "radial", "wave"])
    cols = _ramp(spec, ny + 2)[1:-1]
    flip = rng.random() < 0.5
    by = {}
    for j in range(ny):
        for i in range(nx):
            if mode == "rows":
                t = j / max(1, ny - 1)
            elif mode == "cols":
                t = i / max(1, nx - 1)
            elif mode == "radial":
                t = min(1.0, math.hypot(i / nx - 0.5, j / ny - 0.5) * 1.7)
            else:
                t = 0.5 + 0.5 * math.sin(i / nx * 2 * math.pi + j / ny * math.pi)
            t = 0.12 + 0.88 * t
            x0, y0 = i * cw, j * ch
            if flip:
                tri = [(x0, y0 + ch), (x0 + cw, y0 + ch), (x0 + cw, y0 + ch - ch * t)]
            else:
                tri = [(x0, y0 + ch), (x0 + cw * t, y0 + ch), (x0, y0)]
            c = cols[j] if colour else fg
            by.setdefault(c, []).append(tri)
    for c, rs in by.items():
        doc.add("Triangles", Shape(evenodd=True, path=_to_path(_union(_polys(rs))), fill=c))
    seal(doc, W, H)
    title = (f"Op Art Triangle Grid, Right Triangles Changing Size Across the Page, {name.title() + ' Spectrum' if colour else 'Black and White'} "
             f"Optical Illusion Geometric Pattern")
    return doc, _info("tri_grid", "Op Art Triangle Grid", title, ["Op Art Triangle Grid", "Shifting Triangle Pattern", "Geometric Triangle Illusion"],
                      "A grid of right triangles whose size changes across the page.",
                      ["triangles", "grid", "op art", "optical illusion", "geometric", "pattern", "black and white", "gradient",
                       "abstract", "background", "modern", "retro"] + (["spectrum", "colorful"] if colour else []), [fg, bg], bg,
                      element=False, extra={"themed": True, "noun": ""})


STYLES = {"metal_conic": "Metallic conic gradient", "pixel_flames": "Pixel spectrum flames", "line_strata": "Spectrum line strata",
          "tri_grid": "Op art triangle grid"}
GENERATORS = {k: globals()[k] for k in STYLES}
