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
def line_vibration(rng, W, H, pal=None):
    import pyclipper as pc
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
    n = rng.choice([90, 120, 160])
    pitch = W / n
    lw = pitch * 0.5
    cols = _ramp(spec, n) if colour else [fg] * n

    def lines(angle, shift, clip):
        D = math.hypot(W, H)
        c, s_ = math.cos(angle), math.sin(angle)
        out = []
        k = -int(D / pitch)
        while k * pitch < D:
            t = k * pitch + shift
            q = [(-D, t), (D, t), (D, t + lw), (-D, t + lw)]
            out.append((k, [(W / 2 + u * c - v * s_, H / 2 + u * s_ + v * c) for u, v in q]))
            k += 1
        res = []
        for k, q in out:
            R = _clip(_polys([q]), clip, pc.CT_INTERSECTION)
            if R:
                res.append((k, R))
        return res
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    base_ang = rng.choice([math.pi / 2, 0.0, math.pi / 4])
    for k, R in lines(base_ang, 0.0, page):
        doc.add("Field", Shape(evenodd=True, path=_to_path(R), fill=cols[k % n] if colour else fg))
    # shapes cut in: same lines, but turned or shifted half a line
    m = min(W, H)
    shapes = []
    for _ in range(rng.choice([1, 2, 3])):
        kind = rng.choice(["circle", "square", "ring", "triangle", "band"])
        cx, cy, r = W * rng.uniform(0.25, 0.75), H * rng.uniform(0.25, 0.75), m * rng.uniform(0.18, 0.32)
        if kind == "circle":
            pts = [[(cx + r * math.cos(q * math.pi / 60), cy + r * math.sin(q * math.pi / 60)) for q in range(120)]]
        elif kind == "ring":
            pts = [[(cx + r * math.cos(q * math.pi / 60), cy + r * math.sin(q * math.pi / 60)) for q in range(120)], None,
                   [(cx + r * 0.6 * math.cos(q * math.pi / 60), cy + r * 0.6 * math.sin(q * math.pi / 60)) for q in range(120)][::-1]]
        elif kind == "square":
            ang = rng.choice([0, math.pi / 4])
            pts = [[(cx + r * math.cos(ang + q * math.pi / 2), cy + r * math.sin(ang + q * math.pi / 2)) for q in range(4)]]
        elif kind == "triangle":
            pts = [[(cx + r * math.cos(-math.pi / 2 + q * 2 * math.pi / 3), cy + r * math.sin(-math.pi / 2 + q * 2 * math.pi / 3)) for q in range(3)]]
        else:
            pts = [[(-W, cy - r * 0.4), (2 * W, cy - r * 0.4 + W * 0.3), (2 * W, cy + r * 0.4 + W * 0.3), (-W, cy + r * 0.4)]]
        shapes.append((kind, pts))
        S = _clip(_union(_polys(pts)), page, pc.CT_INTERSECTION)
        if not S:
            continue
        doc.add("Shapes", Shape(evenodd=True, path=_to_path(S), fill=bg))
        how = rng.choice(["turn", "turn", "shift"])
        ang = base_ang + (math.pi / 2 if how == "turn" else 0.0)
        for k, R in lines(ang, lw if how == "shift" else 0.0, S):
            doc.add("Shapes", Shape(evenodd=True, path=_to_path(R), fill=cols[(k + n // 3) % n] if colour else fg))
    seal(doc, W, H)
    what = " and ".join(sorted({k.title() for k, _p in shapes}))
    title = (f"Op Art Line Vibration, {what} Hidden in a Field of Fine {spec_name.title() + ' ' if colour else 'Black and White '}Lines, "
             f"Optical Illusion Interference Pattern, Abstract Background")
    return doc, _info("line_vibration", "Op Art Line Vibration", title, ["Op Art Line Vibration", "Hidden Shape Line Illusion",
                                                                         "Line Interference Art"],
                      "A field of fine lines with shapes that appear only because their lines run another way.",
                      ["op art", "optical illusion", "lines", "stripes", "vibration", "interference", "hidden shapes", "geometric",
                       "abstract", "background", "minimal", "modern", "kinetic"] + (["spectrum", "gradient"] if colour else ["black and white"]),
                      [fg, bg], bg, element=False, extra={"themed": True, "noun": ""})


STYLES = {"chroma_lines": "Chromatic line field", "op_bulge_grid": "Bulging op art grid", "line_vibration": "Op art line vibration"}
GENERATORS = {k: globals()[k] for k in STYLES}
_keep = (rect,)
