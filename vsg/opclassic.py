"""Classic op art and colour-line techniques (general methods of the 1960s optical and kinetic art movement, no particular works):
  chroma_lines    - thin vertical colour lines alternating with a key colour; zones with different gradients meet along stepped
                    or diagonal edges, so the colour seems to shift where they meet
  op_bulge_grid   - a grid of squares, each holding a circle or diamond, swelling into a 3D bulge, colours changing toward the swell
  line_vibration  - a field of fine lines; shapes appear only because their lines run another way or sit half a line over"""
import math

from . import anim
from .core import Doc, Shape, rect, polygon, mix
from .refs7 import _info
from .retro3d import seal
from .overprint import _union, _polys, _clip, _to_path
from .spectrum import SPECTRA, _ramp, spec_pick

INK, PAPER = "#0B0B0E", "#F7F7F5"
PAIRS = [("#0A2A8C", "#33D1FF"), ("#C2123C", "#FFC21E"), ("#0B6B4F", "#B9F26A"), ("#4B1A8C", "#FF6AD5"), ("#111111", "#EDEDED"),
         ("#B3261E", "#2BB3C0"), ("#13315C", "#F28C28")]


# ---------------------------------------------------------------- chromatic line fields
def chroma_lines(rng, W, H, pal=None):
    import pyclipper as pc
    spec_name = spec_pick(rng)
    spec = SPECTRA[spec_name]
    key = rng.choice([INK, PAPER, "#FFFFFF"])
    doc = Doc(W, H, key)
    doc.layer("Lines")
    n = rng.choice([120, 160, 200])
    pitch = W / n
    lw = pitch * rng.uniform(0.45, 0.6)
    # zone edges: lines across the page (diagonal, stepped or a wave); each zone has its own gradient
    kind = rng.choice(["diagonal", "steps", "wave", "chevron"])
    nz = rng.choice([3, 4, 5])

    def edge(k, x):                                          # y of the k-th zone edge at x
        base = H * (k + 1) / (nz + 1)
        if kind == "diagonal":
            return base + (x / W - 0.5) * H * 0.6
        if kind == "steps":
            return base + (int(x / (W / 5)) - 2) * H * 0.08
        if kind == "wave":
            return base + math.sin(x / W * 2 * math.pi * 1.5 + k) * H * 0.08
        return base + abs(x / W - 0.5) * H * 0.4
    ramps = []
    for z in range(nz + 1):
        s = spec if z % 2 == 0 else spec[::-1]
        off = rng.uniform(0, 0.4)
        ramps.append(_ramp(s, n + int(n * off))[int(n * off):][:n])
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    every = rng.choice([1, 2])                               # colour on every line, or every other (the rest stay the key colour)
    for i in range(n):
        if i % every:
            continue
        x0 = i * pitch + (pitch - lw) / 2
        x1 = x0 + lw
        xm = (x0 + x1) / 2
        ys = [-1.0] + sorted(edge(k, xm) for k in range(nz)) + [H + 1.0]
        for z in range(nz + 1):
            ya, yb = ys[z], ys[z + 1]
            if yb <= ya:
                continue
            ya2, yb2 = (edge(z - 1, x0) if z > 0 else -1.0), (edge(z, x0) if z < nz else H + 1.0)
            ya3, yb3 = (edge(z - 1, x1) if z > 0 else -1.0), (edge(z, x1) if z < nz else H + 1.0)
            quad = [(x0, ya2), (x1, ya3), (x1, yb3), (x0, yb2)]
            R = _clip(_polys([quad]), page, pc.CT_INTERSECTION)
            if R:
                doc.add("Lines", Shape(evenodd=True, path=_to_path(R), fill=ramps[z][i]))
    seal(doc, W, H)
    title = (f"Chromatic Line Field, Thin Vertical {spec_name.title()} Color Lines in Shifting Zones, Kinetic Op Art Color Interference, "
             f"Abstract Background")
    return doc, _info("chroma_lines", "Chromatic Line Field", title, ["Chromatic Line Field", "Color Line Interference", "Kinetic Color Lines"],
                      "Thin vertical colour lines in zones of different gradients that meet along stepped or diagonal edges.",
                      ["lines", "stripes", "vertical", "color", "spectrum", "gradient", "kinetic", "op art", "optical", "interference",
                       "abstract", "background", "modern", "vibrant"], _ramp(spec, 5)[1:4], key, element=False,
                      extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- bulging grid
VIVID = ["#E8312F", "#F5A623", "#F7E03C", "#3FB34F", "#1E8F5C", "#2D6BE0", "#6A3FC9", "#F27BB0", "#8FD3F4", "#C9F27B"]
RAINBOW_RING = ["#F7E03C", "#F5A623", "#E8312F", "#F27BB0", "#6A3FC9", "#2D6BE0", "#8FD3F4", "#3FB34F", "#C9F27B"]


def op_bulge_grid(rng, W, H, pal=None):
    """A flat grid of cells with a sphere (or a dent) set into it. The sphere carries its own grid, mapped so the cells are
    big in the middle and squashed at the rim, cut cleanly at its edge."""
    import pyclipper as pc
    look = rng.choice(["mono", "multi", "multi", "rainbow", "twotone"])
    a, b = rng.choice(PAIRS)
    if rng.random() < 0.5:
        a, b = b, a
    inner = rng.choice(["circle", "circle", "diamond", "square"])
    n = rng.choice([12, 14, 16, 20])
    cs = W / n
    rows_n = int(math.ceil(H / cs))
    m = min(W, H)
    nsph = rng.choice([1, 1, 1, 1, 2, 3])
    if nsph > 1:                                             # smaller spheres need a finer grid to read as round
        n = rng.choice([18, 20, 24])
        cs = W / n
        rows_n = int(math.ceil(H / cs))
    spheres = []
    for _ in range(nsph):
        R = m * (rng.uniform(0.34, 0.46) if nsph == 1 else rng.uniform(0.2, 0.3))
        for _try in range(40):
            cx = W / 2 if nsph == 1 else rng.uniform(R, W - R)
            cy = H / 2 if nsph == 1 else rng.uniform(R, H - R)
            if nsph == 1:
                cx += rng.uniform(-0.12, 0.12) * W
                cy += rng.uniform(-0.1, 0.1) * H
            if all(math.hypot(cx - x, cy - y) > R + r + cs for x, y, r, _d in spheres):
                k = anim.per_loop(6)                         # in a video it rolls about under the grid, or they breathe
                if nsph == 1:
                    spheres.append((cx + W * 0.2 * anim.wave(k), cy + H * 0.16 * anim.wave(2 * k), R, rng.random() < 0.2))  # True = dent
                else:
                    spheres.append((cx, cy, R * (1 - 0.2 * (0 if anim.t() is None else 1 - math.cos(2 * math.pi * (k * anim.t())))), rng.random() < 0.2))
                break
    bg = INK if look in ("mono", "multi", "rainbow") and rng.random() < 0.3 else PAPER
    doc = Doc(W, H, bg)
    doc.layer("Grid")
    doc.layer("Spheres")
    dark = "#141414"

    def colours(i, j, t, ring):
        if look == "mono":
            return (INK, PAPER) if (i + j) % 2 else (PAPER, INK)
        if look == "multi":
            c = VIVID[(i * 7 + j * 3 + (i * j) % 5) % len(VIVID)]
            return (mix(c, "#FFFFFF", 0.25 * t) if ring >= 0 else c), dark
        if look == "rainbow":
            return (RAINBOW_RING[ring % len(RAINBOW_RING)] if ring >= 0 else VIVID[(i * 7 + j * 3) % len(VIVID)]), dark
        if ring < 0:                                         # flat grid: plain checker of the two colours
            return (a, b) if (i + j) % 2 else (b, a)
        light = mix(a if (i + j) % 2 else b, "#FFFFFF", 0.4 * t)   # the sphere catches the light toward its middle
        return light, (b if (i + j) % 2 else a)

    def cell_shapes(x0, y0, w, h, mapf, k=10):
        """Cell outline and inner shape for a cell, both mapped by mapf (densely sampled so curves stay smooth)."""
        edge = [(x0 + w * q / k, y0) for q in range(k)] + [(x0 + w, y0 + h * q / k) for q in range(k)] + \
               [(x0 + w - w * q / k, y0 + h) for q in range(k)] + [(x0, y0 + h - h * q / k) for q in range(k)]
        ccx, ccy, s = x0 + w / 2, y0 + h / 2, min(w, h) * 0.36
        if inner == "circle":
            ins = [(ccx + s * math.cos(q * math.pi / 24), ccy + s * math.sin(q * math.pi / 24)) for q in range(48)]
        else:
            c4 = [(ccx, ccy - s * 1.25), (ccx + s * 1.25, ccy), (ccx, ccy + s * 1.25), (ccx - s * 1.25, ccy)] if inner == "diamond" else \
                [(ccx - s, ccy - s), (ccx + s, ccy - s), (ccx + s, ccy + s), (ccx - s, ccy + s)]
            ins = [(p[0] + (q[0] - p[0]) * f / 6, p[1] + (q[1] - p[1]) * f / 6) for p, q in zip(c4, c4[1:] + c4[:1]) for f in range(6)]
        return [mapf(x, y) for x, y in edge], [mapf(x, y) for x, y in ins]
    def g(x, dent):
        """Screen radius for flat radius x (both 0..1 of the sphere): a sphere magnifies the middle and squeezes the rim;
        a dent shrinks the middle. Both meet the flat grid at x = 1."""
        return math.sin(x * math.pi / 2) if not dent else x * (0.45 + 0.55 * x)

    def mapf(x, y):
        for cx, cy, R, dent in spheres:
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            if 0 < d < R:
                r = R * g(d / R, dent)
                return cx + dx / d * r, cy + dy / d * r
        return x, y

    def inside(x, y):
        for cx, cy, R, _dent in spheres:
            d = math.hypot(x - cx, y - cy)
            if d < R:
                return 1 - d / R, int(d / cs)
        return 0.0, -1
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    for j in range(rows_n):                                  # one continuous grid: it swells into each sphere and out again
        for i in range(n):
            x0, y0 = i * cs, j * cs
            near = any(abs(x0 + cs / 2 - cx) < R + cs and abs(y0 + cs / 2 - cy) < R + cs for cx, cy, R, _d in spheres)
            t, ring = inside(x0 + cs / 2, y0 + cs / 2)
            c_cell, c_in = colours(i, j, t, ring)
            e, ins = cell_shapes(x0, y0, cs, cs, mapf, 14 if near else 1)
            for pts, col in ((e, c_cell), (ins, c_in)):
                R_ = _clip(_polys([pts]), page, pc.CT_INTERSECTION)
                if R_:
                    doc.add("Grid", Shape(evenodd=True, path=_to_path(R_), fill=col))
    seal(doc, W, H)
    dents = sum(1 for *_x, d in spheres if d)
    form = "Spheres" if nsph > 1 else ("Dent" if dents else "Sphere")
    lookw = {"mono": "Black and White", "multi": "Multicolor", "rainbow": "Rainbow Ring", "twotone": "Two Tone"}[look]
    title = (f"Op Art Grid with a 3D {form}, {lookw} Squares with {inner.title()}s Swelling over a Flat Grid, "
             f"Retro Optical Illusion Geometric Background")
    return doc, _info("op_bulge_grid", "Bulging Op Art Grid", title, ["Bulging Op Art Grid", "3D Sphere Grid Illusion", "Optical Illusion Grid"],
                      f"A flat grid of {inner}s with a 3D {form.lower()} set into it.",
                      ["op art", "optical illusion", "grid", "bulge", "3d", "sphere", "warped", "retro", "60s", "geometric", "pattern",
                       "background", "abstract", "circles", "squares", "colorful"], [a, b], bg, element=False,
                      extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- line vibration
def _offset(polys, d):
    import pyclipper as pc
    co = pc.PyclipperOffset(arc_tolerance=max(1.0, abs(d) * 0.01))
    co.AddPaths(polys, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    return co.Execute(d)


def line_vibration(rng, W, H, pal=None):
    """A field of lines with a few bold shapes in it. Each shape is set apart by a clean gap and filled another way:
    lines turned square to the field, contour lines that follow its outline, bold lines, or inverted colours."""
    import pyclipper as pc
    from .overprint import SC
    colour = rng.random() < 0.4
    spec_name = spec_pick(rng)
    if spec_name == "mono":
        colour = False
    spec = SPECTRA[spec_name]
    bg = PAPER if rng.random() < 0.6 else INK
    fg = INK if bg == PAPER else PAPER
    doc = Doc(W, H, bg)
    doc.layer("Field")
    doc.layer("Shapes")
    m = min(W, H)
    n = rng.choice([70, 90, 110])
    pitch = W / n
    lw = pitch * 0.5
    cols = _ramp(spec, 64) if colour else None
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])

    def colour_at(x, y, axis="xy"):
        """Colour by position across the lines, so a line cut by a shape keeps its colour on both sides."""
        if not colour:
            return fg
        if isinstance(axis, tuple):                            # rings: by distance from their centre
            _r, rcx, rcy, rmax = axis
            t = math.hypot(x - rcx, y - rcy) / rmax
        else:
            t = x / W if axis == "x" else y / H if axis == "y" else (x / W * 0.7 + y / H * 0.3)
        return cols[min(63, max(0, int(t * 64)))]
    field = rng.choice(["straight", "straight", "waves", "rings"])
    vertical = rng.random() < 0.5

    def straight(clip, turn=False, width=lw, step=pitch):
        vert = vertical != turn
        out = []
        L = W if vert else H
        k = 0
        while k * step < L + step:
            t = k * step
            q = [(t, -10), (t + width, -10), (t + width, H + 10), (t, H + 10)] if vert else \
                [(-10, t), (W + 10, t), (W + 10, t + width), (-10, t + width)]
            out.append(q)
            k += 1
        return out

    def waves(clip, width=lw, step=pitch):
        amp, lam = pitch * rng.uniform(2, 5), W / rng.choice([3, 4, 6])
        out = []
        k = -3
        while k * step < H + step * 3:
            y0 = k * step
            top = [(x, y0 + amp * math.sin(x / lam * 2 * math.pi)) for x in [W * i / 120 for i in range(121)]]
            out.append(top + [(x, y + width) for x, y in top[::-1]])
            k += 1
        return out

    def rings(cx, cy, width=lw, step=pitch, rmax=None):
        out = []
        r = step * 0.5
        rmax = rmax or math.hypot(W, H)
        while r < rmax:                                      # each ring one closed outline (out round, back in): no hole rule needed
            seg = max(90, int(r / max(1.0, width) * 2))
            seg = min(seg, 720)
            o = [(cx + (r + width) * math.cos(q * 2 * math.pi / seg), cy + (r + width) * math.sin(q * 2 * math.pi / seg)) for q in range(seg + 1)]
            i = [(cx + r * math.cos(q * 2 * math.pi / seg), cy + r * math.sin(q * 2 * math.pi / seg)) for q in range(seg + 1)][::-1]
            out.append(o + i)
            r += step
        return out

    def put(layer, rings_, clip, axis="xy"):
        c = pc.Pyclipper()
        c.AddPaths(_union(_polys(rings_)), pc.PT_SUBJECT, True)
        c.AddPaths(clip, pc.PT_CLIP, True)
        tree = c.Execute2(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO)
        stack = list(tree.Childs)
        while stack:                                           # each piece with its own holes, coloured by where it sits
            node = stack.pop()
            if node.IsHole:
                stack += node.Childs
                continue
            poly = node.Contour
            holes = [h.Contour for h in node.Childs]
            for h in node.Childs:
                stack += h.Childs
            xs = [p_[0] / SC for p_ in poly]
            ys = [p_[1] / SC for p_ in poly]
            if isinstance(axis, tuple):                        # a ring's centroid is its centre: use its outer edge instead
                far = max(poly, key=lambda p_: math.hypot(p_[0] / SC - axis[1], p_[1] / SC - axis[2]))
                px_, py_ = far[0] / SC, far[1] / SC
            else:
                px_, py_ = sum(xs) / len(xs), sum(ys) / len(ys)
            doc.add(layer, Shape(evenodd=True, path=_to_path([poly] + holes), fill=colour_at(px_, py_, axis)))
    # the shapes first (so the field can leave room for them)
    shapes = []
    for _ in range(rng.choice([1, 2, 2, 3])):
        kind = rng.choice(["circle", "square", "ring", "triangle", "diamond", "hexagon"])
        for _try in range(30):
            r = m * rng.uniform(0.16, 0.28)
            cx, cy = W * rng.uniform(0.2, 0.8), H * rng.uniform(0.22, 0.78)
            if all(math.hypot(cx - a_, cy - b_) > r + r_ + m * 0.04 for a_, b_, r_, _k in shapes):
                break
        else:
            continue
        shapes.append((cx, cy, r, kind))
    holes = []
    for cx, cy, r, kind in shapes:
        if kind in ("circle", "ring"):
            pts = [[(cx + r * math.cos(q * math.pi / 60), cy + r * math.sin(q * math.pi / 60)) for q in range(120)]]
        elif kind == "square":
            pts = [[(cx - r, cy - r), (cx + r, cy - r), (cx + r, cy + r), (cx - r, cy + r)]]
        elif kind == "diamond":
            pts = [[(cx, cy - r * 1.2), (cx + r * 1.2, cy), (cx, cy + r * 1.2), (cx - r * 1.2, cy)]]
        elif kind == "hexagon":
            pts = [[(cx + r * math.cos(q * math.pi / 3), cy + r * math.sin(q * math.pi / 3)) for q in range(6)]]
        else:
            pts = [[(cx + r * 1.15 * math.cos(-math.pi / 2 + q * 2 * math.pi / 3), cy + r * 1.15 * math.sin(-math.pi / 2 + q * 2 * math.pi / 3))
                    for q in range(3)]]
        S = _polys(pts)
        if kind == "ring":
            S = _clip(S, _offset(S, -r * 0.45 * SC), pc.CT_DIFFERENCE)
        holes.append((S, cx, cy, r, kind))
    gap = 0 if colour else pitch * 1.2 * SC                  # coloured scenes read without the gap; black and white need it
    field_clip = page
    for S, *_rest in holes:
        field_clip = _clip(field_clip, _offset(S, gap) if gap else S, pc.CT_DIFFERENCE)
    if field == "straight":
        put("Field", straight(None), field_clip, "x" if vertical else "y")
    elif field == "waves":
        put("Field", waves(None), field_clip, "y")
    else:
        rcx, rcy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.3, 0.7)
        rmax = max(math.hypot(rcx - X, rcy - Y) for X in (0, W) for Y in (0, H))
        put("Field", rings(rcx, rcy, rmax=rmax), field_clip, ("r", rcx, rcy, rmax))
    def contour(S, r, width=None, step=None):
        width, step = width or lw, step or pitch
        band, d = [], 0.0
        while d <= r * 1.3:
            outer = _offset(S, -d * SC)
            if not outer:
                break
            band += _clip(outer, _offset(S, -(d + width) * SC), pc.CT_DIFFERENCE)
            d += step
        return _union(band) if band else []
    fills_used = []
    for S, cx, cy, r, kind in holes:
        fill = rng.choice(["turned", "contour", "contour", "bold", "inverted"])
        if field != "straight" and fill == "turned":
            fill = "contour"
        fills_used.append(fill)
        if fill == "turned":
            put("Shapes", straight(None, turn=True), S, "y" if vertical else "x")
        elif fill == "bold":
            if field == "straight":
                put("Shapes", straight(None, turn=True, width=pitch * 0.75, step=pitch * 1.5), S, "y" if vertical else "x")
            else:
                R = contour(S, r, pitch * 0.75, pitch * 1.5)
                if R:
                    doc.add("Shapes", Shape(evenodd=True, path=_to_path(R), fill=colour_at(cx, cy)))
        elif fill == "inverted":
            doc.add("Shapes", Shape(evenodd=True, path=_to_path(S), fill=fg if not colour else colour_at(cx, cy)))
            R = _clip(_union(_polys(straight(None, turn=True))), S, pc.CT_INTERSECTION) if field == "straight" else contour(S, r)
            if R:
                doc.add("Shapes", Shape(evenodd=True, path=_to_path(R), fill=bg))
        else:                                                # contour lines following the outline, inward
            R = contour(S, r)
            if R:
                doc.add("Shapes", Shape(evenodd=True, path=_to_path(R), fill=colour_at(cx, cy)))
    seal(doc, W, H)
    what = " and ".join(sorted({k.title() for *_a, k in shapes})) or "Shapes"
    fieldw = {"straight": "Fine Lines", "waves": "Wavy Lines", "rings": "Concentric Rings"}[field]
    title = (f"Op Art Line Illusion, {what} Standing Out from a Field of {spec_name.title() + ' ' if colour else 'Black and White '}{fieldw}, "
             f"Optical Interference Pattern, Abstract Background")
    return doc, _info("line_vibration", "Op Art Line Illusion", title, ["Op Art Line Illusion", "Line Field Op Art", "Optical Line Shapes"],
                      "A field of lines with bold shapes set apart by a gap and filled with turned, contour, bold or inverted lines.",
                      ["op art", "optical illusion", "lines", "stripes", "vibration", "interference", "geometric", "abstract",
                       "background", "minimal", "modern", "kinetic"] + (["spectrum", "gradient"] if colour else ["black and white"]),
                      [fg, bg], bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- colour-step squares
def color_steps(rng, W, H, pal=None):
    """Tiles of concentric squares (or circles) stepping from one colour to another; neighbouring tiles step the other way,
    so the edges seem to glow."""
    a, b = rng.choice(PAIRS)
    if rng.random() < 0.4:                                   # or two ends of a spectrum
        spec = SPECTRA[spec_pick(rng)]
        a, b = spec[1], spec[-2]
    n_t = rng.choice([1, 2, 3, 4])
    cs = min(W, H) / n_t if n_t > 1 else min(W, H) * 0.86
    nx, ny = (max(1, round(W / cs)), max(1, round(H / cs))) if n_t > 1 else (1, 1)
    tw, th = (W / nx, H / ny) if n_t > 1 else (cs, cs)
    ox, oy = (0, 0) if n_t > 1 else ((W - cs) / 2, (H - cs) / 2)
    steps = rng.choice([8, 10, 12, 16])
    shape = rng.choice(["square", "square", "circle", "diamond"])
    doc = Doc(W, H, rng.choice([INK, PAPER, a]) if n_t == 1 else a)
    doc.layer("Steps")
    ramp = _ramp([a, b], steps)
    for j in range(ny):
        for i in range(nx):
            x0, y0 = ox + i * tw, oy + j * th
            cx, cy = x0 + tw / 2, y0 + th / 2
            flip = (i + j) % 2 == 1
            for k in range(steps):
                f = 1 - k / steps
                hw, hh = tw / 2 * f, th / 2 * f
                col = ramp[steps - 1 - k] if flip else ramp[k]
                if shape == "square":
                    pts = [(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)]
                elif shape == "diamond":
                    pts = [(cx, cy - hh), (cx + hw, cy), (cx, cy + hh), (cx - hw, cy)]
                else:
                    pts = [(cx + hw * math.cos(q * math.pi / 45), cy + hh * math.sin(q * math.pi / 45)) for q in range(90)]
                doc.add("Steps", Shape(polygon(pts), fill=col))
    seal(doc, W, H)
    title = (f"Color Step {shape.title()}s, Concentric {shape.title()}s Stepping Between Two Colors, Glowing Edge Op Art Vibration, "
             f"Geometric Abstract {'Pattern' if n_t > 1 else 'Art'}")
    return doc, _info("color_steps", f"Color Step {shape.title()}s", title, [f"Color Step {shape.title()}s", "Concentric Color Steps",
                                                                             "Stepped Gradient Op Art"],
                      "Concentric shapes stepping from one colour to another, neighbours stepping the other way.",
                      ["op art", "concentric", "squares", "color steps", "gradient", "vibration", "geometric", "abstract", "pattern",
                       "retro", "60s", "modern", "glow"], [a, b], doc.background, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- colour-cycle waves
def wave_cycles(rng, W, H, pal=None):
    """Curved stripes that repeat a short sequence of colours (three to five), with the curve swelling across the page."""
    spec = SPECTRA[spec_pick(rng)]
    k = rng.choice([3, 4, 5])
    base = _ramp(spec, 12)
    seq = [base[int(i * 11 / (k - 1))] for i in range(k)] if rng.random() < 0.6 else rng.sample(base, k)
    if rng.random() < 0.4:
        seq = [INK, PAPER] + seq[:k - 2]
    n = rng.choice([30, 40, 56, 72])
    vertical = rng.random() < 0.5
    L, T = (H, W) if vertical else (W, H)
    amp0 = T / n * rng.uniform(1.5, 4)
    lam = L / rng.choice([1.5, 2, 3])
    doc = Doc(W, H, seq[0])
    doc.layer("Waves")
    bw = T / n
    for i in range(-4, n + 5):
        top, bot = [], []
        for q in range(161):
            u = L * q / 160
            t = i / n
            amp = amp0 * (0.4 + 0.6 * math.sin(math.pi * t) ** 2)          # the swell grows toward the middle stripes
            off = amp * math.sin(u / lam * 2 * math.pi + t * rng.uniform(0, 0) + t * 3 - 2 * math.pi * (anim.t() or 0.0) * anim.per_loop(5))
            top.append((u, i * bw + off))
            bot.append((u, (i + 1) * bw + off + bw * 0.02))
        ring = top + bot[::-1]
        if vertical:
            ring = [(y, x) for x, y in ring]
        doc.add("Waves", Shape(polygon(ring), fill=seq[i % k]))
    seal(doc, W, H)
    title = (f"Color Cycle Wave Stripes, Curved Bands Repeating {k} Colors in Sequence, Rippling Op Art Rhythm, Abstract Background")
    return doc, _info("wave_cycles", "Color Cycle Wave Stripes", title, ["Color Cycle Wave Stripes", "Rhythmic Color Waves", "Op Art Wave Bands"],
                      f"Curved stripes repeating a sequence of {k} colours, swelling across the page.",
                      ["waves", "stripes", "curved", "op art", "rhythm", "color sequence", "ripple", "abstract", "background", "retro",
                       "60s", "groovy", "pattern", "lines"], seq[:3], seq[0], element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- moire circles
def moire_circles(rng, W, H, pal=None):
    """Two sets of fine concentric rings with centres apart: where they cross, interference fringes bloom."""
    colour = rng.random() < 0.5
    spec_name = spec_pick(rng)
    spec = SPECTRA[spec_name]
    if spec_name == "mono":
        colour = False
    bg = INK if colour else (PAPER if rng.random() < 0.6 else INK)    # coloured rings glow on black
    fg = INK if bg == PAPER else PAPER
    doc = Doc(W, H, bg)
    m = min(W, H)
    pitch = m / rng.choice([60, 80, 100])
    lw = pitch * rng.uniform(0.4, 0.55)
    d = m * rng.uniform(0.08, 0.22)
    ang = rng.uniform(0, math.pi) + 2 * math.pi * (anim.t() or 0.0)
    centres = [(W / 2 - d / 2 * math.cos(ang), H / 2 - d / 2 * math.sin(ang)), (W / 2 + d / 2 * math.cos(ang), H / 2 + d / 2 * math.sin(ang))]
    rmax = math.hypot(W, H) * 0.75
    vivid = sorted(_ramp(spec, 9)[1:8], key=lambda c: -sum(int(c[i:i + 2], 16) for i in (1, 3, 5)))   # the brightest, not near black
    def dist(c1, c2):
        return sum((int(c1[i:i + 2], 16) - int(c2[i:i + 2], 16)) ** 2 for i in (1, 3, 5))
    second = max(vivid[1:5], key=lambda c: dist(c, vivid[0]))                  # the most different of the bright ones
    cols = [vivid[0], second] if colour else [fg, fg]
    for li, (cx, cy) in enumerate(centres):
        doc.layer(f"Rings {li + 1}")
        r = pitch * 0.5
        while r < rmax:
            seg = min(720, max(90, int(r / lw * 2))) if anim.t() is None else min(220, max(60, int(r / lw)))
            o = [(cx + (r + lw) * math.cos(q * 2 * math.pi / seg), cy + (r + lw) * math.sin(q * 2 * math.pi / seg)) for q in range(seg + 1)]
            i_ = [(cx + r * math.cos(q * 2 * math.pi / seg), cy + r * math.sin(q * 2 * math.pi / seg)) for q in range(seg + 1)][::-1]
            col = cols[li]
            doc.add(f"Rings {li + 1}", Shape(polygon(o + i_), fill=col))
            r += pitch
    seal(doc, W, H)
    title = (f"Moire Circles, Two Sets of Fine Concentric Rings Interfering, {'Colorful' if colour else 'Black and White'} Optical "
             f"Interference Pattern, Hypnotic Abstract Background")
    return doc, _info("moire_circles", "Moire Circles", title, ["Moire Circles", "Concentric Ring Interference", "Moire Ring Pattern"],
                      "Two sets of fine concentric rings, centres apart, blooming into interference fringes.",
                      ["moire", "circles", "concentric", "rings", "interference", "op art", "optical illusion", "hypnotic", "abstract",
                       "background", "lines", "pattern", "modern"], cols, bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- twisting grid
def twist_grid(rng, W, H, pal=None):
    """A grid of squares, each turned a little more than the last, so the surface seems to twist and swirl."""
    a, b = rng.choice(PAIRS)
    mono = rng.random() < 0.35
    n = rng.choice([10, 12, 16, 20])
    cs = W / n
    rows = int(math.ceil(H / cs))
    doc = Doc(W, H, a if not mono else PAPER)
    doc.layer("Squares")
    mode = rng.choice(["swirl", "wave", "diagonal"])
    cx, cy = W / 2, H / 2
    maxturn = rng.uniform(0.6, 1.2)
    ramp = _ramp([b, _ramp([a, b], 3)[1]], 8)
    for j in range(rows):
        for i in range(n):
            x, y = (i + 0.5) * cs, (j + 0.5) * cs
            T = anim.t() or 0.0
            if mode == "swirl":
                t = 1 - min(1, math.hypot(x - cx, y - cy) / (min(W, H) * 0.6))
            elif mode == "wave":
                t = 0.5 + 0.5 * math.sin(i / n * 2 * math.pi + j / rows * math.pi + 2 * math.pi * T * anim.per_loop(4))
            else:
                t = (i / n + j / rows) / 2
            rot = t * maxturn * math.pi / 2 + (0 if mode == "wave" else math.pi / 2 * T * anim.per_loop(3))         # a quarter turn brings every square back
            sz = cs * (0.42 - 0.08 * t)
            pts = [(x + sz * math.cos(rot + q * math.pi / 2 + math.pi / 4) * math.sqrt(2) / math.sqrt(2),
                    y + sz * math.sin(rot + q * math.pi / 2 + math.pi / 4)) for q in range(4)]
            pts = [(x + sz * math.cos(rot + math.pi / 4 + q * math.pi / 2), y + sz * math.sin(rot + math.pi / 4 + q * math.pi / 2)) for q in range(4)]
            col = (INK if (i + j) % 2 == 0 else "#3A3A40") if mono else ramp[min(7, int(t * 8))]
            doc.add("Squares", Shape(polygon(pts), fill=col))
    seal(doc, W, H)
    what = {"swirl": "Swirling", "wave": "Waving", "diagonal": "Twisting"}[mode]
    title = (f"{what} Op Art Grid, Squares Turning Step by Step Across the Page, {'Black and White' if mono else 'Two Tone'} Kinetic Illusion, "
             f"Geometric Abstract Background")
    return doc, _info("twist_grid", f"{what} Op Art Grid", title, [f"{what} Op Art Grid", "Rotating Squares Grid", "Kinetic Square Pattern"],
                      "A grid of squares, each turned a little more than the last.",
                      ["op art", "kinetic", "grid", "squares", "rotation", "twist", "swirl", "geometric", "abstract", "pattern",
                       "background", "illusion", "modern", "retro"], [a, b], doc.background, element=False, extra={"themed": True, "noun": ""})


STYLES = {"chroma_lines": "Chromatic line field", "op_bulge_grid": "Bulging op art grid", "line_vibration": "Op art line vibration",
          "color_steps": "Colour step squares", "wave_cycles": "Colour cycle waves", "moire_circles": "Moire circles",
          "twist_grid": "Twisting op art grid"}
GENERATORS = {k: globals()[k] for k in STYLES}
_keep = (rect,)
