"""Classic op art and colour-line techniques (general methods of the 1960s optical and kinetic art movement, no particular works):
  chroma_lines    - thin vertical colour lines alternating with a key colour; zones with different gradients meet along stepped
                    or diagonal edges, so the colour seems to shift where they meet
  op_bulge_grid   - a grid of squares, each holding a circle or diamond, swelling into a 3D bulge, colours changing toward the swell
  line_vibration  - a field of fine lines; shapes appear only because their lines run another way or sit half a line over"""
import math

from .core import Doc, Shape, rect, polygon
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
def op_bulge_grid(rng, W, H, pal=None):
    a, b = rng.choice(PAIRS)
    if rng.random() < 0.5:
        a, b = b, a
    mono = rng.random() < 0.25
    cols_n = rng.choice([12, 14, 16, 20])
    cs = W / cols_n
    rows_n = int(math.ceil(H / cs))
    doc = Doc(W, H, a)
    doc.layer("Grid")
    cx, cy = W * rng.uniform(0.35, 0.65), H * rng.uniform(0.35, 0.65)
    R = min(W, H) * rng.uniform(0.32, 0.45)
    power = rng.uniform(0.55, 0.75)
    pinch = False

    def warp(x, y):
        dx, dy = x - cx, y - cy
        r = math.hypot(dx, dy)
        if r >= R or r == 0:
            return x, y
        rr = R * (r / R) ** (1 / power if pinch else power)
        return cx + dx / r * rr, cy + dy / r * rr

    def closeness(x, y):
        return max(0.0, 1 - math.hypot(x - cx, y - cy) / R)
    ramp_cell = _ramp([a, b], 9)
    ramp_in = _ramp([b, a], 9)
    inner = rng.choice(["circle", "circle", "diamond", "square"])
    for j in range(rows_n):
        for i in range(cols_n):
            x0, y0 = i * cs, j * cs
            t = closeness(x0 + cs / 2, y0 + cs / 2)
            k = min(8, int(t * 9))
            m = 4
            edge = [(x0 + cs * q / m, y0) for q in range(m)] + [(x0 + cs, y0 + cs * q / m) for q in range(m)] + \
                   [(x0 + cs - cs * q / m, y0 + cs) for q in range(m)] + [(x0, y0 + cs - cs * q / m) for q in range(m)]
            cell_col = (INK if (i + j) % 2 else PAPER) if mono else ramp_cell[k]
            in_col = (PAPER if (i + j) % 2 else INK) if mono else ramp_in[k]
            doc.add("Grid", Shape(polygon([warp(x, y) for x, y in edge]), fill=cell_col))
            s = cs * (0.32 + 0.12 * t if not mono else 0.36)
            ccx, ccy = x0 + cs / 2, y0 + cs / 2
            if inner == "circle":
                pts = [(ccx + s * math.cos(q * math.pi / 12), ccy + s * math.sin(q * math.pi / 12)) for q in range(24)]
            elif inner == "diamond":
                pts = [(ccx, ccy - s * 1.2), (ccx + s * 1.2, ccy), (ccx, ccy + s * 1.2), (ccx - s * 1.2, ccy)]
                pts = [(p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f) for p, q in zip(pts, pts[1:] + pts[:1]) for f in (0, 0.5)]
            else:
                pts = [(ccx - s, ccy - s), (ccx + s, ccy - s), (ccx + s, ccy + s), (ccx - s, ccy + s)]
                pts = [(p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f) for p, q in zip(pts, pts[1:] + pts[:1]) for f in (0, 0.5)]
            doc.add("Grid", Shape(polygon([warp(x, y) for x, y in pts]), fill=in_col))
    seal(doc, W, H)
    title = (f"Bulging Op Art Grid, Squares with {inner.title()}s Swelling into a 3D {'Dent' if pinch else 'Sphere'}, "
             f"{'Black and White' if mono else 'Two Tone Gradient'} Optical Illusion, Retro Geometric Background")
    return doc, _info("op_bulge_grid", "Bulging Op Art Grid", title, ["Bulging Op Art Grid", "3D Swelling Grid", "Optical Illusion Grid"],
                      f"A grid of squares holding {inner}s that swells into a 3D bulge.",
                      ["op art", "optical illusion", "grid", "bulge", "3d", "sphere", "warped", "retro", "60s", "geometric", "pattern",
                       "background", "abstract", "circles", "squares"], [a, b], a, element=False, extra={"themed": True, "noun": ""})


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


STYLES = {"chroma_lines": "Chromatic line field", "op_bulge_grid": "Bulging op art grid", "line_vibration": "Op art line vibration"}
GENERATORS = {k: globals()[k] for k in STYLES}
_keep = (rect,)
