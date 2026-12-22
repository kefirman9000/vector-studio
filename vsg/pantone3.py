"""More from the Felipe Pantone references (general techniques, not copies of any work):
  peel_sheet   - a big dark gradient sheet with one corner folded back, the flap showing a pixel spectrum underside
  slice_sphere - a sphere (or dome) cut into floating plates, each plate a step of a spectrum
  chrome_bolt  - a folded zigzag ribbon in stepped metallic or spectrum bands across an op art stripe field"""
import math

from .core import Doc, Shape, polygon, rect, mix, luminance
from .refs7 import _info
from .retro3d import seal
from .overprint import _union, _polys, _clip, _to_path
from .spectrum import SPECTRA, _ramp, spec_pick

PAPERS = ["#F6F4F1", "#FFFFFF", "#EFEDEA"]
INK = "#0B0B0E"
METAL = ["#16181F", "#3A3F55", "#8A90A8", "#E9ECF5", "#FFFFFF", "#B9BED2", "#555B75", "#1E2130"]


def _vivid(rng):
    from . import params
    name = spec_pick(rng)
    if params.get().spectrum not in SPECTRA and name in ("mono",):
        name = rng.choice(["spectrum", "fire", "holo", "rainbow"])
    return name


def _rot(pts, a, cx, cy):
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def _stripes_bg(doc, W, H, rng, ink, step, ang, region=None):
    """Fine parallel stripes over the whole page (or only inside `region`, a list of points)."""
    import pyclipper as pc
    L = math.hypot(W, H)
    rings = []
    k = int(L / step) + 2
    for i in range(-k, k):
        o = i * step
        pts = [(-L, o), (L, o), (L, o + step / 2), (-L, o + step / 2)]
        rings.append(_rot([(x + W / 2, y + H / 2) for x, y in pts], ang, W / 2, H / 2))
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    R = _clip(_union(_polys(rings)), page, pc.CT_INTERSECTION)
    if region is not None:
        R = _clip(R, _polys([region]), pc.CT_INTERSECTION)
    doc.add("Background", Shape(evenodd=True, path=_to_path(R), fill=ink))


def _fill_bands(doc, layer, poly, origin, direction, length, cols):
    """Fill a polygon with straight colour bands stepping along `direction` from `origin` over `length`."""
    import pyclipper as pc
    dx, dy = direction
    nx, ny = -dy, dx
    n = len(cols)
    clipp = _polys([poly])
    big = length * 4
    for i, c in enumerate(cols):
        a = -length * 3 if i == 0 else length * i / n
        b = length * 4 if i == n - 1 else length * (i + 1) / n
        ox, oy = origin
        band = [(ox + dx * a - nx * big, oy + dy * a - ny * big), (ox + dx * b - nx * big, oy + dy * b - ny * big),
                (ox + dx * b + nx * big, oy + dy * b + ny * big), (ox + dx * a + nx * big, oy + dy * a + ny * big)]
        R = _clip(_polys([band]), clipp, pc.CT_INTERSECTION)
        if R:
            doc.add(layer, Shape(evenodd=True, path=_to_path(R), fill=c))


def _pixel_fill(doc, layer, poly, origin, direction, length, ramp, cell, rng):
    """Fill a polygon with square pixels whose colour steps along `direction`, with a little noise in the steps."""
    import pyclipper as pc
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    x0, y0 = min(xs), min(ys)
    nx_, ny_ = int((max(xs) - x0) / cell) + 1, int((max(ys) - y0) / cell) + 1
    by = {}
    for j in range(ny_):
        for i in range(nx_):
            cx, cy = x0 + (i + 0.5) * cell, y0 + (j + 0.5) * cell
            t = ((cx - origin[0]) * direction[0] + (cy - origin[1]) * direction[1]) / length
            t = min(0.999, max(0.0, t + rng.uniform(-0.06, 0.06)))
            c = ramp[int(t * len(ramp))]
            by.setdefault(c, []).append([(x0 + i * cell, y0 + j * cell), (x0 + (i + 1.03) * cell, y0 + j * cell),
                                         (x0 + (i + 1.03) * cell, y0 + (j + 1.03) * cell), (x0 + i * cell, y0 + (j + 1.03) * cell)])
    clipp = _polys([poly])
    for c, rs in by.items():
        R = _clip(_union(_polys(rs)), clipp, pc.CT_INTERSECTION)
        if R:
            doc.add(layer, Shape(evenodd=True, path=_to_path(R), fill=c))


def peel_sheet(rng, W, H, pal=None):
    stripes = rng.random() < 0.55
    bg = rng.choice(PAPERS)
    doc = Doc(W, H, bg)
    for n in ("Background", "Shadow", "Sheet", "Flap"):
        doc.layer(n)
    m = min(W, H)
    if stripes:
        _stripes_bg(doc, W, H, rng, INK, m / rng.choice([40, 55, 70]), math.radians(rng.choice([45, -45, 30, -60, 0, 90])))
    spec_name = _vivid(rng)
    ramp = _ramp(SPECTRA[spec_name], 18)
    dark = [mix(INK, "#D2D5E0", t ** 1.1) for t in [i / 15 for i in range(16)]]   # a stepped graphite-to-silver gradient
    if rng.random() < 0.5:
        dark = dark[::-1]
    nsheets = rng.choice([1, 1, 2])
    for s_ in range(nsheets):
        w, h = W * rng.uniform(0.5, 0.66), H * rng.uniform(0.58, 0.74)
        cx = W * 0.5 + (rng.uniform(-0.12, 0.12) * W if nsheets == 1 else (-1 if s_ == 0 else 1) * W * 0.12)
        cy = H * 0.5 + rng.uniform(-0.06, 0.06) * H
        ang = math.radians(rng.uniform(-12, 12))
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
        a, b = w * rng.uniform(0.35, 0.6), h * rng.uniform(0.35, 0.6)       # how far the fold reaches along each edge
        corner = rng.choice(["br", "tr", "bl"])
        if corner == "br":
            C, P, Q = (x1, y1), (x1 - a, y1), (x1, y1 - b)
            sheet = [(x0, y0), (x1, y0), Q, P, (x0, y1)]
        elif corner == "tr":
            C, P, Q = (x1, y0), (x1 - a, y0), (x1, y0 + b)
            sheet = [(x0, y0), P, Q, (x1, y1), (x0, y1)]
        else:
            C, P, Q = (x0, y1), (x0 + a, y1), (x0, y1 - b)
            sheet = [(x0, y0), (x1, y0), (x1, y1), P, Q]
        # the corner reflected across the fold line
        fx, fy = Q[0] - P[0], Q[1] - P[1]
        L2 = fx * fx + fy * fy
        t = ((C[0] - P[0]) * fx + (C[1] - P[1]) * fy) / L2
        foot = (P[0] + fx * t, P[1] + fy * t)
        C2 = (2 * foot[0] - C[0], 2 * foot[1] - C[1])
        flap = [P, C2, Q]
        sheet = _rot(sheet, ang, cx, cy)
        flap = _rot(flap, ang, cx, cy)
        foot, C2 = _rot([foot, C2], ang, cx, cy)
        sh = [(x + m * 0.012, y + m * 0.016) for x, y in sheet]
        doc.add("Shadow", Shape(polygon(sh), fill=mix(bg, "#000000", 0.18)))
        gdir = (math.cos(ang + 0.4), math.sin(ang + 0.4))
        _fill_bands(doc, "Sheet", sheet, (cx - w * 0.6, cy - h * 0.6), gdir, math.hypot(w, h) * 1.1, dark)
        if rng.random() < 0.4:                         # fine stripes printed over half the sheet
            import pyclipper as pc
            st = []
            step = m / 90
            sa = ang + math.radians(rng.choice([0, 90, 45]))
            for i in range(-200, 200):
                o = i * step
                st.append(_rot([(cx - 2 * m, cy + o), (cx + 2 * m, cy + o), (cx + 2 * m, cy + o + step * 0.45), (cx - 2 * m, cy + o + step * 0.45)],
                               sa, cx, cy))
            half = _rot([(cx - w, cy - h), (cx + w * 0.1, cy - h), (cx - w * 0.2, cy + h), (cx - w, cy + h)], ang, cx, cy)
            R = _clip(_clip(_union(_polys(st)), _polys([sheet]), pc.CT_INTERSECTION), _polys([half]), pc.CT_INTERSECTION)
            if R:
                doc.add("Sheet", Shape(evenodd=True, path=_to_path(R), fill=mix(INK, "#FFFFFF", 0.08)))
        doc.add("Flap", Shape(polygon([(x + m * 0.008, y + m * 0.012) for x, y in flap]), fill=mix(INK, bg, 0.35)))
        L = math.hypot(C2[0] - foot[0], C2[1] - foot[1]) or 1.0
        d = ((C2[0] - foot[0]) / L, (C2[1] - foot[1]) / L)
        cell = m / rng.choice([45, 60, 75])
        _pixel_fill(doc, "Flap", flap, foot, d, L, ramp, cell, rng)
        # a bright edge along the fold
        Pp, Qq = flap[0], flap[2]
        doc.add("Flap", Shape(polygon([Pp, Qq, (Qq[0] + d[0] * m * 0.008, Qq[1] + d[1] * m * 0.008), (Pp[0] + d[0] * m * 0.008, Pp[1] + d[1] * m * 0.008)]),
                              fill="#FFFFFF"))
        if rng.random() < 0.6:                         # a few pixels trailing off the tip
            for k in range(rng.randint(5, 10)):
                dist = L * (1.05 + 0.08 * k) + rng.uniform(-1, 1) * cell
                side = rng.uniform(-1, 1) * cell * (1 + k * 0.4)
                px_, py_ = foot[0] + d[0] * dist - d[1] * side, foot[1] + d[1] * dist + d[0] * side
                doc.add("Flap", Shape(rect(px_, py_, cell, cell), fill=ramp[min(len(ramp) - 1, int(len(ramp) * (0.85 + rng.uniform(-0.1, 0.14))))]))
    seal(doc, W, H)
    title = (f"Folded Dark Gradient Sheet with a Peeled Corner Revealing a Pixelated {'' if spec_name == 'spectrum' else spec_name.title() + ' '}Spectrum, "
             f"{'Op Art Stripes, ' if stripes else ''}Contemporary Abstract Art Background")
    return doc, _info("peel_sheet", "Peeled Gradient Sheet", title, ["Peeled Corner Spectrum Sheet", "Folded Gradient Panel", "Pixel Spectrum Fold"],
                      "A dark stepped gradient sheet with a corner folded back to show a pixel spectrum underside.",
                      ["folded", "peel", "corner", "gradient", "pixel", "spectrum", "op art", "stripes", "abstract", "modern art",
                       "contemporary", "glitch"], ramp[::4], bg, element=False, extra={"themed": True, "noun": ""})


def slice_sphere(rng, W, H, pal=None):
    dark = rng.random() < 0.5
    bg = INK if dark else rng.choice(PAPERS)
    doc = Doc(W, H, bg)
    doc.layer("Floor")
    doc.layer("Plates")
    m = min(W, H)
    spec_name = _vivid(rng)
    form = rng.choice(["sphere", "sphere", "vertical"])
    spread = rng.uniform(1.15, 1.4)                     # plates pulled apart so they float
    k = rng.choice([9, 11, 13, 15])
    R = m * 0.3
    cx, cy = W / 2, H / 2 + (R * 0.35 if form == "dome" else 0)
    tilt = rng.uniform(0.16, 0.24)
    gap = rng.uniform(0.5, 0.62)                        # share of each slice left as a gap
    ramp = _ramp(SPECTRA[spec_name], k)
    if rng.random() < 0.5:
        ramp = ramp[::-1]
    lo = 0 if form != "dome" else k // 2
    if form != "vertical":
        if rng.random() < 0.5:                          # a thin ring behind
            rr = R * spread * 1.25
            ring = [(cx + math.cos(a) * rr, cy + math.sin(a) * rr) for a in [i / 90 * 2 * math.pi for i in range(90)]]
            inner = [(cx + math.cos(a) * rr * 0.97, cy + math.sin(a) * rr * 0.97) for a in [i / 90 * 2 * math.pi for i in range(90)]][::-1]
            doc.add("Floor", Shape(evenodd=True, path=_to_path(_polys([ring, None, inner])), fill=mix(bg, ramp[len(ramp) // 2], 0.6)))
        doc.add("Floor", Shape(polygon([(cx + math.cos(a) * R * 0.9, cy + R * spread * 1.12 + math.sin(a) * R * 0.12)
                                        for a in [i / 40 * 2 * math.pi for i in range(40)]]),
                               fill=mix(bg, "#000000" if not dark else "#FFFFFF", 0.08)))
    order = range(lo, k)
    for i in order:                                     # bottom plates first, so the upper ones sit over them
        idx = (k - 1 - i) if form != "vertical" else i
        u = -1 + (idx + 0.5) * 2 / k                    # -1 top .. 1 bottom of the sphere
        if form == "dome" and u > 0.02:
            continue
        r = R * math.sqrt(max(0.0, 1 - u * u))
        th = R * 2 / k * (1 - gap)                      # plate thickness
        col = ramp[idx]
        top_c, side_c = mix(col, "#FFFFFF", 0.18), mix(col, "#000000", 0.3)
        if form != "vertical":
            y = cy + u * R * spread
            # side: the lower half of the rim, then the top face
            side = [(cx + math.cos(a) * r, y + math.sin(a) * r * tilt) for a in [math.pi * j / 30 for j in range(31)]]
            side += [(cx + math.cos(a) * r, y + th + math.sin(a) * r * tilt) for a in [math.pi * (30 - j) / 30 for j in range(31)]]
            doc.add("Plates", Shape(polygon(side), fill=side_c))
            face = [(cx + math.cos(a) * r, y + math.sin(a) * r * tilt) for a in [2 * math.pi * j / 60 for j in range(60)]]
            doc.add("Plates", Shape(polygon(face), fill=top_c))
            inner = [(cx + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62 * tilt) for a in [2 * math.pi * j / 60 for j in range(60)]]
            doc.add("Plates", Shape(polygon(inner), fill=mix(top_c, col, 0.5)))
        else:
            x = cx + u * R * spread
            side = [(x + math.sin(a) * r * tilt, cy - math.cos(a) * r) for a in [math.pi * j / 30 for j in range(31)]]
            side += [(x + th + math.sin(a) * r * tilt, cy - math.cos(a) * r) for a in [math.pi * (30 - j) / 30 for j in range(31)]]
            doc.add("Plates", Shape(polygon(side), fill=side_c))
            face = [(x + math.sin(a) * r * tilt, cy - math.cos(a) * r) for a in [2 * math.pi * j / 60 for j in range(60)]]
            doc.add("Plates", Shape(polygon(face), fill=top_c))
    seal(doc, W, H)
    what = {"sphere": "Sphere", "dome": "Dome", "vertical": "Sphere in Vertical Slices"}[form]
    title = (f"Sliced {what} of Floating {'' if spec_name == 'spectrum' else spec_name.title() + ' '}Spectrum Plates, 3D Geometric Sculpture "
             f"{'on Black ' if dark else ''}Abstract Background")
    return doc, _info("slice_sphere", "Sliced Spectrum Sphere", title, ["Sliced Spectrum Sphere", "Floating Plate Sphere", "3D Sliced Globe"],
                      "A sphere cut into floating plates, each plate one step of a spectrum.",
                      ["sphere", "slices", "3d", "plates", "spectrum", "gradient", "sculpture", "geometric", "abstract",
                       "modern art", "rainbow", "minimal"], ramp[::3], bg, element=False, extra={"themed": True, "noun": ""})


def _offset_poly(pts, d):
    """The polyline pts offset sideways by d, with mitred joints."""
    out = []
    n = len(pts)
    for i in range(n):
        if i == 0 or i == n - 1:
            a, b = (pts[0], pts[1]) if i == 0 else (pts[-2], pts[-1])
            tx, ty = b[0] - a[0], b[1] - a[1]
            L = math.hypot(tx, ty)
            nx, ny = -ty / L, tx / L
            out.append((pts[i][0] + nx * d, pts[i][1] + ny * d))
            continue
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        t1 = ((b[0] - a[0]), (b[1] - a[1]))
        t2 = ((c[0] - b[0]), (c[1] - b[1]))
        l1, l2 = math.hypot(*t1), math.hypot(*t2)
        n1 = (-t1[1] / l1, t1[0] / l1)
        n2 = (-t2[1] / l2, t2[0] / l2)
        mx, my = n1[0] + n2[0], n1[1] + n2[1]
        ml = math.hypot(mx, my) or 1.0
        mx, my = mx / ml, my / ml
        cosh = mx * n1[0] + my * n1[1]
        out.append((b[0] + mx * d / max(cosh, 0.25), b[1] + my * d / max(cosh, 0.25)))
    return out


def _rings_from(sh):
    from .core import subpaths
    return [list(r) for r in subpaths(sh.path)]


def chrome_bolt(rng, W, H, pal=None):
    bg = rng.choice(PAPERS)
    doc = Doc(W, H, bg)
    doc.layer("Background")
    doc.layer("Ribbon")
    m = min(W, H)
    stripe_step = m / rng.choice([30, 42, 56])
    angs = rng.sample([0, 90, 45, -45], 2)
    split = rng.random() < 0.65                       # the stripes turn where the ribbon crosses
    look = rng.choice(["metal", "metal", "spectrum"])
    spec_name = _vivid(rng)
    cols = _ramp(METAL, 14) if look == "metal" else _ramp(SPECTRA[spec_name], 14)
    nb = len(cols)
    nrib = rng.choice([1, 1, 2])
    for r_ in range(nrib):
        nz = rng.randint(4, 7)
        horiz = W >= H
        pts = []
        for i in range(nz + 1):
            t = i / nz
            amp = (H if horiz else W) * rng.uniform(0.18, 0.3)
            off = amp * (1 if i % 2 else -1)
            base = (H if horiz else W) * (0.5 + (r_ - (nrib - 1) / 2) * 0.28)
            if horiz:
                pts.append((-W * 0.05 + t * W * 1.1, base + off))
            else:
                pts.append((base + off, -H * 0.05 + t * H * 1.1))
        width = m * rng.uniform(0.16, 0.24)
        if r_ == 0:
            if split:
                import pyclipper as pc
                horiz_ = W >= H
                above = pts + ([(W * 1.2, -H), (-W * 0.2, -H)] if horiz_ else [(W * 2, H * 1.2), (W * 2, -H * 0.2)])
                below = pts + ([(W * 1.2, H * 2), (-W * 0.2, H * 2)] if horiz_ else [(-W, H * 1.2), (-W, -H * 0.2)])
                for region, a_ in ((above, angs[0]), (below, angs[1])):
                    _stripes_bg(doc, W, H, rng, INK, stripe_step, math.radians(a_), region=region)
            else:
                _stripes_bg(doc, W, H, rng, INK, stripe_step, math.radians(angs[0]))
        edges = [_offset_poly(pts, -width / 2 + width * j / nb) for j in range(nb + 1)]
        # shadow
        outer = edges[0] + edges[-1][::-1]
        doc.add("Ribbon", Shape(polygon([(x + m * 0.015, y + m * 0.02) for x, y in outer]), fill=mix(bg, "#000000", 0.35)))
        for s in range(len(pts) - 1):                   # each leg of the zigzag lit a little differently: a folded ribbon
            lit = 0.16 if s % 2 else -0.16
            for j in range(nb):
                q = [edges[j][s], edges[j][s + 1], edges[j + 1][s + 1], edges[j + 1][s]]
                c = cols[j]
                c = mix(c, "#FFFFFF", lit) if lit > 0 else mix(c, "#000000", -lit)
                doc.add("Ribbon", Shape(polygon(q), fill=c))
    seal(doc, W, H)
    title = (f"{'Chrome Metallic' if look == 'metal' else ('Spectrum' if spec_name == 'spectrum' else spec_name.title() + ' Spectrum')} Zigzag Ribbon Folding Across Black and White Op Art Stripes, "
             f"Lightning Bolt Abstract Art Background")
    return doc, _info("chrome_bolt", "Zigzag Ribbon on Op Art Stripes", title, ["Chrome Zigzag Ribbon", "Folded Lightning Ribbon", "Metallic Zigzag Op Art"],
                      "A folded zigzag ribbon in stepped metallic or spectrum bands over black and white stripes.",
                      ["zigzag", "ribbon", "lightning", "chrome", "metallic", "gradient", "op art", "stripes", "black and white",
                       "abstract", "modern art", "geometric"], cols[::3], bg, element=False, extra={"themed": True, "noun": ""})


STYLES = {"peel_sheet": "Peeled gradient sheet (pixel spectrum fold)", "slice_sphere": "Sliced spectrum sphere",
          "chrome_bolt": "Zigzag ribbon on op art stripes"}
GENERATORS = {k: globals()[k] for k in STYLES}
