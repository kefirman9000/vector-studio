"""More isometric op art.
  op_iso_tumble   - a page of isometric cubes (tumbling blocks); every face carries an optical pattern, spectrum or grey steps
  op_iso_columns  - groups of isometric cylinders wrapped in stripes, rings, checks or spectrum bands, bullseye tops"""
import math

from .core import Doc, Shape, polygon, shade
from .refs7 import _info
from .retro3d import seal
from .overprint import _union, _polys, _clip, _to_path
from .spectrum import SPECTRA, _ramp, spec_pick
from .opart import _face_fill, _scheme, PATTERNS, INK, PAPER, GREYS

C30 = math.cos(math.pi / 6)


def _paint_quad(doc, layer, rng, O, U, V, kind, spec, ink, paper, along_u=True):
    """Fill the parallelogram O + u U + v V (u, v in 0..1) with one of the face fills, clipped to it exactly."""
    import pyclipper as pc
    quad = [O, (O[0] + U[0], O[1] + U[1]), (O[0] + U[0] + V[0], O[1] + U[1] + V[1]), (O[0] + V[0], O[1] + V[1])]
    Q = _polys([quad])
    k = 4.0                                                   # face fills are made in 4 x 4 units, so patterns get a fair count
    for col, rings in _face_fill(rng, spec, kind, k, k, along_u, ink, paper):
        rings = rings if rings and (isinstance(rings[0], list) or rings[0] is None) else [rings]
        mapped = [None if r is None else [(O[0] + U[0] * u / k + V[0] * v / k, O[1] + U[1] * u / k + V[1] * v / k) for u, v in r]
                  for r in rings]
        R = _clip(_union(_polys(mapped)), Q, pc.CT_INTERSECTION)
        if R:
            doc.add(layer, Shape(evenodd=True, path=_to_path(R), fill=col))


def op_iso_tumble(rng, W, H, pal=None):
    spec_name, spec, ink = _scheme(rng)
    nx = rng.choice([3, 4, 5, 6])
    a = W / (2 * nx)                                         # half a cube's width
    s = a / C30                                              # cube edge on screen
    dark = rng.random() < 0.35
    doc = Doc(W, H, INK if dark else PAPER)
    doc.layer("Cubes")
    mode = rng.choice(["by_face", "by_face", "random"])       # one fill per face direction (a strong illusion), or all mixed
    pool = PATTERNS + ["spectrum", "spectrum", "greys", "glow"]
    face_kind = {f: rng.choice(pool) for f in ("top", "left", "right")}
    tone = {"top": 0.0, "left": -0.12, "right": -0.25}
    gaps = rng.random() < 0.25
    rows = int(H / (1.5 * s)) + 3
    for j in range(-1, rows):
        for i in range(-1, nx + 2):
            if gaps and rng.random() < 0.15:
                continue
            cx = i * 2 * a + (a if j % 2 else 0)
            cy = j * 1.5 * s
            faces = {"top": ((cx, cy - s), (a, s / 2), (-a, s / 2)),
                     "left": ((cx - a, cy - s / 2), (a, s / 2), (0, s)),
                     "right": ((cx, cy), (a, -s / 2), (0, s))}
            for f in ("top", "left", "right"):
                O, U, V = faces[f]
                kind = face_kind[f] if mode == "by_face" else rng.choice(pool)
                paper = shade(PAPER, tone[f])
                _paint_quad(doc, "Cubes", rng, O, U, V, kind, spec, ink, paper, along_u=rng.random() < 0.5)
    seal(doc, W, H)
    title = (f"Isometric Op Art Cubes Pattern, Tumbling Blocks with Black and White Optical Patterns and Pixelated {spec_name.title()} "
             f"Gradient Faces, 3D Geometric Background")
    return doc, _info("op_iso_tumble", "Isometric Op Art Cubes", title, ["Isometric Op Art Cubes", "Op Art Tumbling Blocks",
                                                                         "Isometric Cube Pattern"],
                      "A page of isometric cubes, each face with its own optical pattern or stepped gradient.",
                      ["isometric", "cubes", "tumbling blocks", "3d", "op art", "optical illusion", "geometric", "pattern", "background",
                       "black and white", "gradient", "spectrum", "abstract", "modern"], [INK, PAPER] + _ramp(spec, 5)[2:3],
                      doc.background, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- columns
def _cyl(doc, layer, rng, P, r, h, wrap, spec, ink, paper, top_kind, unit):
    """An isometric cylinder standing on page point P (its base centre), radius r and height h in page units."""
    def pt(t, z):                                            # a point on the rim at angle t, height z
        X, Y = r * math.cos(t), r * math.sin(t)
        return (P[0] + (X - Y) * C30, P[1] + (X + Y) * 0.5 - z)
    t0, t1 = -math.pi / 4, 3 * math.pi / 4                    # the half that faces us
    n = 48
    ts = [t0 + (t1 - t0) * i / n for i in range(n + 1)]
    side = [pt(t, 0) for t in ts] + [pt(t, h) for t in ts[::-1]]
    doc.add(layer, Shape(polygon(side), fill=paper))
    kind = wrap["kind"]
    if kind in ("stripes", "spectrum", "checks"):
        nb = wrap["n"]
        cols = _ramp(spec if wrap["flip"] else spec[::-1], nb) if kind == "spectrum" else None
        nr = wrap["rings"] if kind == "checks" else 1
        for b in range(nb):
            ta, tb = t0 + (t1 - t0) * b / nb, t0 + (t1 - t0) * (b + 1) / nb
            light = 0.5 + 0.5 * math.cos((ta + tb) / 2 - math.pi / 4 + 0.6)    # lit from the left
            for rr in range(nr):
                if kind != "spectrum" and (b + rr) % 2:
                    continue
                za, zb = h * rr / nr, h * (rr + 1) / nr
                m = 6
                sub = [ta + (tb - ta) * i / m for i in range(m + 1)]
                ring = [pt(t, za) for t in sub] + [pt(t, zb) for t in sub[::-1]]
                col = cols[b] if kind == "spectrum" else ink
                doc.add(layer, Shape(polygon(ring), fill=shade(col, -0.25 * (1 - light)) if kind == "spectrum" else col))
    elif kind == "rings":                                    # horizontal bands up the column
        nr = wrap["n"]
        for rr in range(0, nr, 2):
            za, zb = h * rr / nr, h * (rr + 1) / nr
            ring = [pt(t, za) for t in ts] + [pt(t, zb) for t in ts[::-1]]
            doc.add(layer, Shape(polygon(ring), fill=ink))
    elif kind == "spiral":                                   # a candy-stripe twist: cut to the visible half in (angle, height) first
        import pyclipper as pc
        nb, turns = wrap["n"], wrap["turns"]
        SCq = 1000.0
        win = [[(int(t0 * SCq), 0), (int(t1 * SCq), 0), (int(t1 * SCq), int(h / unit * SCq)), (int(t0 * SCq), int(h / unit * SCq))]]
        hz = h / unit
        for b in range(0, nb, 2):
            for wrapk in range(-3, 4):                       # the twist passes the front several times
                band = []
                for i in range(21):
                    z = hz * i / 20
                    band.append((t0 + (t1 - t0) * b / nb + 2 * math.pi * turns * i / 20 + wrapk * (t1 - t0) * 2, z))
                for i in range(20, -1, -1):
                    z = hz * i / 20
                    band.append((t0 + (t1 - t0) * (b + 1) / nb + 2 * math.pi * turns * i / 20 + wrapk * (t1 - t0) * 2, z))
                c = pc.Pyclipper()
                c.AddPath([(int(t * SCq), int(z * SCq)) for t, z in band], pc.PT_SUBJECT, True)
                c.AddPaths(win, pc.PT_CLIP, True)
                for poly in c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO):
                    pts = []
                    for k in range(len(poly)):                # map edge by edge, finely, onto the cylinder
                        (ta, za), (tb, zb) = poly[k], poly[(k + 1) % len(poly)]
                        for m in range(8):
                            f = m / 8
                            pts.append(pt((ta + (tb - ta) * f) / SCq, (za + (zb - za) * f) / SCq * unit))
                    doc.add(layer, Shape(polygon(pts), fill=ink))
    # the top: an ellipse, plain or a bullseye
    top = [pt(2 * math.pi * i / 72, h) for i in range(72)]
    lid = "#D9D9DC" if paper == PAPER else "#2E2E3A"           # the lid reads against both the side and the page
    doc.add(layer, Shape(polygon(top), fill=lid))
    if top_kind == "bullseye":
        k = 6
        for i in range(1, k, 2):
            rr = r * (1 - i / k)
            ring = [(P[0] + (rr * math.cos(2 * math.pi * j / 72) - rr * math.sin(2 * math.pi * j / 72)) * C30,
                     P[1] + (rr * math.cos(2 * math.pi * j / 72) + rr * math.sin(2 * math.pi * j / 72)) * 0.5 - h) for j in range(72)]
            doc.add(layer, Shape(polygon(ring), fill=ink))
            rr2 = r * (1 - (i + 1) / k)
            if rr2 > 0:
                ring2 = [(P[0] + (rr2 * math.cos(2 * math.pi * j / 72) - rr2 * math.sin(2 * math.pi * j / 72)) * C30,
                          P[1] + (rr2 * math.cos(2 * math.pi * j / 72) + rr2 * math.sin(2 * math.pi * j / 72)) * 0.5 - h) for j in range(72)]
                doc.add(layer, Shape(polygon(ring2), fill=lid))
    elif top_kind == "spectrum":
        k = 8
        cols = _ramp(spec, k)
        for i in range(k):
            rr = r * (1 - i / k)
            ring = [(P[0] + (rr * math.cos(2 * math.pi * j / 72) - rr * math.sin(2 * math.pi * j / 72)) * C30,
                     P[1] + (rr * math.cos(2 * math.pi * j / 72) + rr * math.sin(2 * math.pi * j / 72)) * 0.5 - h) for j in range(72)]
            doc.add(layer, Shape(polygon(ring), fill=cols[i]))


def op_iso_columns(rng, W, H, pal=None):
    spec_name, spec, ink = _scheme(rng)
    dark = rng.random() < 0.35
    bg = INK if dark else rng.choice([PAPER, "#FFFFFF", "#EDEDEB"])
    doc = Doc(W, H, bg)
    doc.layer("Floor")
    doc.layer("Columns")
    g = rng.choice([2, 3, 3, 4])
    cells = [(i, j) for i in range(g) for j in range(g) if rng.random() < 0.85] or [(0, 0)]
    hmax = rng.choice([2.0, 3.0, 4.0])
    cols_ = []
    for i, j in cells:
        cols_.append((i, j, rng.uniform(0.34, 0.48), rng.uniform(0.6, hmax)))
    # fit: world x, y in 0..g, heights up to hmax
    span_x = 2 * g * C30
    span_y = g + hmax
    unit = 0.78 * min(W / span_x, H / span_y)
    ox = W / 2
    oy = (H - span_y * unit) / 2 + hmax * unit

    def iso(x, y, z=0.0):
        return (ox + (x - y) * C30 * unit, oy + ((x + y) * 0.5 - z) * unit)
    if rng.random() < 0.5:                                   # a floor slab, striped or plain
        floor = [iso(0, 0), iso(g, 0), iso(g, g), iso(0, g)]
        doc.add("Floor", Shape(polygon(floor), fill=shade(bg, -0.06 if not dark else 0.08)))
    same = rng.random() < 0.4
    wrap0 = None
    for i, j, r, h in sorted(cols_, key=lambda c: c[0] + c[1]):
        kind = rng.choice(["stripes", "stripes", "spectrum", "spectrum", "checks", "rings", "spiral"])
        wrap = {"kind": kind, "n": rng.choice([6, 8, 10, 12]), "rings": rng.choice([3, 4, 6]), "flip": rng.random() < 0.5,
                "turns": rng.choice([0.5, 0.75, 1.0])}
        if same:
            wrap0 = wrap0 or wrap
            wrap = wrap0
        _cyl(doc, "Columns", rng, iso(i + 0.5, j + 0.5), r * unit, h * unit, wrap, spec, ink if not dark else PAPER,
             PAPER if not dark else "#1A1A22", rng.choice(["plain", "bullseye", "spectrum"]), unit)
    seal(doc, W, H)
    title = (f"Isometric Op Art Columns, 3D Cylinders Wrapped in Black and White Stripes, Checks and Pixelated {spec_name.title()} "
             f"Gradient Bands, Abstract Geometric Art")
    return doc, _info("op_iso_columns", "Isometric Op Art Columns", title, ["Isometric Op Art Columns", "Op Art Cylinders",
                                                                            "Striped 3D Columns"],
                      "Isometric cylinders wrapped in optical stripes, checks, twists and stepped spectrum bands.",
                      ["isometric", "3d", "cylinders", "columns", "pillars", "op art", "optical illusion", "stripes", "checkered",
                       "spiral", "gradient", "spectrum", "geometric", "abstract", "modern"], [INK, PAPER] + _ramp(spec, 5)[2:3], bg,
                      element=False, extra={"themed": True, "noun": ""})


STYLES = {"op_iso_tumble": "Isometric op art cubes (tumbling blocks)", "op_iso_columns": "Isometric op art columns"}
GENERATORS = {k: globals()[k] for k in STYLES}
_unused = (SPECTRA, spec_pick, GREYS)
