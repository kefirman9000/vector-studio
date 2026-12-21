"""More from the op art / print references (general techniques, no one artist's compositions):
  op_strata        - horizontal strata of optical patterns, spectrum steps and grey ramps, some bands cut and shifted (glitch)
  rod_field        - a curtain of thin rods whose ends trace a shape, each rod a stepped gradient along its length
  spectrum_burst   - a stepped spectrum colour wheel: wedges, rings or big pixels, in a circle, hexagon, square or full page
  type_overprint   - rows of big letters in CMYK or RGB inks overlapping, the inks mixing where letters cross"""
import math

from .core import Doc, Shape, rect, polygon
from .refs7 import _info
from .retro3d import seal, _blend
from .overprint import _union, _polys, _clip, _to_path, _regions
from .spectrum import SPECTRA, _ramp, spec_pick
from .opart import _face_fill, PATTERNS, INK, PAPER


def _paint_box(doc, layer, rng, x0, y0, x1, y1, kind, spec, ink, unit, along_u=True, clip_to=None):
    import pyclipper as pc
    Lu, Lv = (x1 - x0) / unit, (y1 - y0) / unit
    box = clip_to or _polys([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])
    for col, rings in _face_fill(rng, spec, kind, Lu, Lv, along_u, ink, PAPER):
        rings = rings if rings and (isinstance(rings[0], list) or rings[0] is None) else [rings]
        mapped = [None if r is None else [(x0 + u * unit, y0 + v * unit) for u, v in r] for r in rings]
        R = _clip(_union(_polys(mapped)), box, pc.CT_INTERSECTION)
        if R:
            doc.add(layer, Shape(evenodd=True, path=_to_path(R), fill=col))


# ---------------------------------------------------------------- strata
def op_strata(rng, W, H, pal=None):
    spec_name = spec_pick(rng)
    spec = SPECTRA[spec_name]
    ink = INK
    doc = Doc(W, H, INK if rng.random() < 0.3 else PAPER)
    doc.layer("Strata")
    unit = min(W, H) / 8
    pool = PATTERNS + ["spectrum", "spectrum", "spectrum", "greys", "glow"]
    y = 0.0
    while y < H - 1:
        h = H * rng.choice([0.03, 0.05, 0.08, 0.1, 0.14, 0.18])
        h = min(h, H - y)
        if H - y - h < H * 0.03:
            h = H - y
        # a band: one fill across, or two or three pieces side by side, one of them shifted sideways (a glitch)
        cuts = sorted(rng.sample([W * f for f in (0.2, 0.33, 0.45, 0.55, 0.67, 0.8)], rng.choice([0, 0, 1, 2])))
        xs = [0.0] + cuts + [float(W)]
        for i in range(len(xs) - 1):
            kind = rng.choice(pool)
            shift = rng.choice([0, 0, 0, rng.uniform(-0.15, 0.15) * W])
            _paint_box(doc, "Strata", rng, xs[i] + shift - W * 0.2, y, xs[i + 1] + shift + W * 0.2, y + h, kind, spec, ink, unit,
                       along_u=True, clip_to=_polys([[(xs[i], y), (xs[i + 1], y), (xs[i + 1], y + h), (xs[i], y + h)]]))
        y += h
    seal(doc, W, H)
    title = (f"Glitch Op Art Strata, Horizontal Bands of Black and White Optical Patterns and Pixelated {spec_name.title()} Gradient Bars, "
             f"Shifted Stripes, Checks and Sunbursts, Abstract Background")
    return doc, _info("op_strata", "Glitch Op Art Strata", title, ["Glitch Op Art Strata", "Op Art Glitch Bands", "Optical Pattern Strata"],
                      "Horizontal bands of optical patterns and stepped spectrum bars, some cut and shifted sideways.",
                      ["op art", "glitch", "bands", "stripes", "optical illusion", "black and white", "spectrum", "gradient", "pixel",
                       "checkered", "sunburst", "abstract", "background", "digital", "modern"], [INK, PAPER] + _ramp(spec, 5)[2:3],
                      doc.background, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- rod field
def rod_field(rng, W, H, pal=None):
    spec_name = spec_pick(rng)
    spec = SPECTRA[spec_name]
    dark = rng.random() < 0.4
    bg = INK if dark else rng.choice([PAPER, "#FFFFFF", "#EDEDEB"])
    doc = Doc(W, H, bg)
    doc.layer("Rods")
    n = rng.choice([60, 80, 110, 140])
    x0, x1 = W * 0.1, W * 0.9
    pitch = (x1 - x0) / n
    rw = pitch * rng.uniform(0.45, 0.7)
    shape = rng.choice(["bowl", "dome", "wave", "diamond", "twin", "slope"])
    top, bot = H * 0.1, H * 0.9
    mid = (top + bot) / 2

    def ends(t):                                             # t in 0..1 across: (y where the rod starts, y where it ends)
        if shape == "bowl":                                  # hanging from a line, ends tracing a half circle
            return top, top + (bot - top) * (0.35 + 0.65 * math.sqrt(max(0.0, 1 - (2 * t - 1) ** 2)))
        if shape == "dome":
            return bot - (bot - top) * (0.35 + 0.65 * math.sqrt(max(0.0, 1 - (2 * t - 1) ** 2))), bot
        if shape == "wave":
            c = mid + (bot - top) * 0.22 * math.sin(t * 2 * math.pi * 1.5)
            half = (bot - top) * (0.18 + 0.12 * math.cos(t * 2 * math.pi))
            return c - half, c + half
        if shape == "diamond":
            half = (bot - top) * 0.5 * (1 - abs(2 * t - 1))
            return mid - half - (bot - top) * 0.04, mid + half + (bot - top) * 0.04
        if shape == "twin":
            v = max(math.exp(-((t - 0.3) / 0.14) ** 2), math.exp(-((t - 0.7) / 0.14) ** 2))
            return top, top + (bot - top) * (0.25 + 0.75 * v)
        return top + (bot - top) * 0.6 * t, bot - (bot - top) * 0.1 * (1 - t)
    colour_by = rng.choice(["length", "length", "across"])
    steps = rng.choice([8, 12, 16])
    lead = rng.random() < 0.5                                # a grey "metal" start before the colour, like hanging rods
    for i in range(n):
        t = (i + 0.5) / n
        a, b = ends(t)
        x = x0 + i * pitch + (pitch - rw) / 2
        if colour_by == "across":
            cols = [_ramp(spec, n)[i]] * steps
        else:
            cols = _ramp(spec if i % 1 == 0 else spec[::-1], steps)
        seg_start = a
        if lead:
            g = (b - a) * 0.35
            greys = _ramp(["#5A5A60", "#D8D8DC"] if not dark else ["#2A2A30", "#9A9AA0"], 4)
            for k, c in enumerate(greys):
                ya, yb = a + g * k / 4, a + g * (k + 1) / 4
                doc.add("Rods", Shape(rect(x, ya, rw, yb - ya + 0.5), fill=c))
            seg_start = a + g
        L = b - seg_start
        for k in range(steps):
            ya, yb = seg_start + L * k / steps, seg_start + L * (k + 1) / steps
            doc.add("Rods", Shape(rect(x, ya, rw, yb - ya + 0.5), fill=cols[k]))
    seal(doc, W, H)
    what = {"bowl": "Half Circle", "dome": "Dome", "wave": "Wave", "diamond": "Diamond", "twin": "Twin Curve", "slope": "Slope"}[shape]
    title = (f"Kinetic Rod Curtain in a {what} Shape, Thin Vertical Bars with Stepped {spec_name.title()} Gradients, "
             f"Abstract Geometric Line Art")
    return doc, _info("rod_field", "Kinetic Rod Curtain", title, ["Kinetic Rod Curtain", "Gradient Rod Field", "Vertical Bar Gradient Art"],
                      f"A curtain of thin rods whose ends trace a {what.lower()}, each a stepped gradient.",
                      ["rods", "bars", "lines", "vertical", "kinetic", "gradient", "spectrum", "geometric", "abstract", "minimal", "modern",
                       "art", "installation", "curtain"], _ramp(spec, 5)[1:4], bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- spectrum burst
def spectrum_burst(rng, W, H, pal=None):
    import pyclipper as pc
    spec_name = spec_pick(rng)
    spec = SPECTRA[spec_name]
    dark = rng.random() < 0.5
    bg = INK if dark else rng.choice([PAPER, "#FFFFFF"])
    doc = Doc(W, H, bg)
    doc.layer("Burst")
    frame = rng.choice(["circle", "circle", "hexagon", "square", "page"])
    cx, cy = W / 2, H / 2
    R = min(W, H) * 0.42
    if frame == "page":
        R = math.hypot(W, H)
        cx, cy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.3, 0.7)
    if frame == "circle":
        outline = [(cx + R * math.cos(2 * math.pi * k / 180), cy + R * math.sin(2 * math.pi * k / 180)) for k in range(180)]
    elif frame == "hexagon":
        outline = [(cx + R * math.cos(math.pi / 6 + k * math.pi / 3), cy + R * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
    elif frame == "square":
        r2 = R * 0.9
        outline = [(cx - r2, cy - r2), (cx + r2, cy - r2), (cx + r2, cy + r2), (cx - r2, cy + r2)]
    else:
        outline = [(0, 0), (W, 0), (W, H), (0, H)]
    O = _polys([outline])
    mode = rng.choice(["wedges", "wedges", "rings", "pixels"])
    cyc = spec + spec[::-1][1:] if spec[0] != spec[-1] else spec   # wrap round the circle without a seam
    if mode in ("wedges", "rings"):
        n = rng.choice([24, 36, 48, 72])
        cols = _ramp(cyc, n + 1)[:n]
        nr = rng.choice([4, 6, 8]) if mode == "rings" else 1
        a0 = rng.uniform(0, 2 * math.pi)
        for i in range(n):
            a, b = a0 + 2 * math.pi * i / n, a0 + 2 * math.pi * (i + 1) / n + 0.002
            for j in range(nr):
                r_in, r_out = R * 1.5 * j / nr, R * 1.5 * (j + 1) / nr
                m = 6
                wedge = [(cx + r_in * math.cos(a + (b - a) * k / m), cy + r_in * math.sin(a + (b - a) * k / m)) for k in range(m + 1)] + \
                        [(cx + r_out * math.cos(b - (b - a) * k / m), cy + r_out * math.sin(b - (b - a) * k / m)) for k in range(m + 1)]
                if r_in == 0:
                    wedge = [(cx, cy)] + wedge[m + 1:]
                col = cols[i]
                if nr > 1:                                   # darker toward the middle (or the edge), in steps
                    t = j / (nr - 1)
                    col = _ramp([INK if dark else "#FFFFFF", col], nr + 1)[min(nr, int(1 + t * (nr - 1)))]
                Rg = _clip(_polys([wedge]), O, pc.CT_INTERSECTION)
                if Rg:
                    doc.add("Burst", Shape(evenodd=True, path=_to_path(Rg), fill=col))
    else:                                                    # the wheel seen through big pixels
        cells = rng.choice([16, 24, 32])
        cs = 2 * R / cells if frame != "page" else min(W, H) / cells
        nx, ny = (int(W / cs) + 1, int(H / cs) + 1) if frame == "page" else (cells, cells)
        gx0, gy0 = (0, 0) if frame == "page" else (cx - R, cy - R)
        cols = _ramp(cyc, 49)[:48]
        by = {}
        for j in range(ny):
            for i in range(nx):
                x, y = gx0 + (i + 0.5) * cs, gy0 + (j + 0.5) * cs
                ang = (math.atan2(y - cy, x - cx) + math.pi) / (2 * math.pi)
                col = cols[int(ang * 48) % 48]
                e = cs * 0.03
                by.setdefault(col, []).append([(gx0 + i * cs - e, gy0 + j * cs - e), (gx0 + (i + 1) * cs + e, gy0 + j * cs - e),
                                               (gx0 + (i + 1) * cs + e, gy0 + (j + 1) * cs + e), (gx0 + i * cs - e, gy0 + (j + 1) * cs + e)])
        for col, rings in by.items():
            Rg = _clip(_union(_polys(rings)), O, pc.CT_INTERSECTION)
            if Rg:
                doc.add("Burst", Shape(evenodd=True, path=_to_path(Rg), fill=col))
    seal(doc, W, H)
    what = {"wedges": "Color Wheel", "rings": "Stepped Color Wheel", "pixels": "Pixelated Color Wheel"}[mode]
    title = (f"{what}, {spec_name.title()} Spectrum Burst {'Background' if frame == 'page' else 'in a ' + frame.title()}, Stepped Conic "
             f"Gradient, Abstract Geometric Art")
    return doc, _info("spectrum_burst", f"Spectrum {what}", title, [f"Spectrum {what}", "Spectrum Burst", "Stepped Conic Gradient"],
                      "A colour wheel of stepped spectrum wedges, rings or big pixels.",
                      ["color wheel", "spectrum", "rainbow", "conic gradient", "burst", "radial", "gradient", "geometric", "abstract",
                       "colorful", "pixel", "modern", "art", "circle"], _ramp(spec, 5)[1:4], bg, element=False,
                      extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- overprint letters
INKS_T = {"CMYK": ("multiply", ["#FFFFFF", "#FBF8F2"], ["#00AEEF", "#EC008C", "#FFE600", "#231F20"], "CMYK"),
          "CMY": ("multiply", ["#FFFFFF", "#FBF8F2"], ["#00AEEF", "#EC008C", "#FFE600"], "CMY"),
          "RGB": ("screen", ["#000000", "#07070A"], ["#FF1E1E", "#1EFF3C", "#1E50FF"], "RGB"),
          "RISO": ("multiply", ["#F5EFE3"], ["#FF48B0", "#0078BF", "#FFE800"], "PBY")}


def _glyph_polys(path):
    import pyclipper as pc
    from .outline import _fill_polys
    raw = _fill_polys(path, 1.0)                             # already in clipper units
    if not raw:
        return []
    c = pc.Pyclipper()
    c.AddPaths(raw, pc.PT_SUBJECT, True)
    return c.Execute(pc.CT_UNION, pc.PFT_EVENODD, pc.PFT_EVENODD)


def type_overprint(rng, W, H, pal=None):
    from . import fonts
    key = rng.choice(list(INKS_T))
    mode, bgs, inks, letters = INKS_T[key]
    bg = rng.choice(bgs)
    if rng.random() < 0.4:
        letters = "".join(rng.sample("ABCDEFGHJKLMNOPRSTUVWXYZ", 6))
    font = rng.choice(["bebas", "montserrat_bold", "abril", "oswald", "shrikhand", "josefin"])
    rows = rng.choice([3, 4, 5])
    rh = H / rows
    cap = rh * rng.uniform(1.0, 1.25)                        # letters taller than a row: rows overlap a little
    plates = [[] for _ in inks]
    k = 0
    for r in range(rows + 1):
        s = (letters * 8)[(r * 2) % len(letters):][:30]
        x = -rh * 0.4 * (r % 2)
        cy = r * rh + rh * 0.45
        i = 0
        while x < W + rh and i < len(s):
            ch = s[i]
            shapes, w, _c, _t = fonts.text(font, ch, 0, 0, cap, 0, "#000000", keep_case=True)
            if not shapes:
                i += 1
                continue
            for g in shapes:
                g = g.moved(x + w / 2, cy)
                plates[k % len(inks)] += _glyph_polys(g.path)
            x += w * rng.uniform(0.72, 0.9)                  # tight: neighbours overlap
            i += 1
            k += 1
    plates = [_union(p) for p in plates]
    doc = Doc(W, H, bg)
    doc.layer("Letters")
    for m, R in sorted(_regions(W, H, plates).items()):
        if m:
            doc.add("Letters", Shape(evenodd=True, path=_to_path(R), fill=_blend(bg, inks, m, mode)))
    seal(doc, W, H)
    title = (f"{key} Overprint Letters Pattern, Big Bold Overlapping Type in {'Cyan Magenta Yellow' if mode == 'multiply' else 'Red Green Blue'} "
             f"with Mixed Colors, Typographic Print Background")
    return doc, _info("type_overprint", f"{key} Overprint Letters", title, [f"{key} Overprint Letters", "Overlapping Letters Pattern",
                                                                            "Typographic Overprint"],
                      "Rows of big letters printed in overlapping inks, mixing where they cross.",
                      ["typography", "letters", "alphabet", "overprint", "cmyk", "rgb", "print", "colorful", "pattern", "background",
                       "type", "bold", "graphic design", "pop"], inks[:3], bg, element=False, extra={"themed": True, "noun": ""})


STYLES = {"op_strata": "Glitch op art strata", "rod_field": "Kinetic rod curtain", "spectrum_burst": "Spectrum colour wheel",
          "type_overprint": "Overprint letters (CMYK / RGB)"}
GENERATORS = {k: globals()[k] for k in STYLES}
_keep = (polygon,)
