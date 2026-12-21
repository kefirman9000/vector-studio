"""Pipe lattices: tubes shaded in bands of colour across their width (like a striped rainbow cylinder), laid out as a fractal
truss: each cell has a motif (frame, fan, cross, star...) and splits into four smaller cells that repeat it at a smaller size.
  pipe_lattice  - the lattice tiled over the whole page
  pipe_slabs    - the lattice on the faces of stacked isometric slabs
Every tube is a few flat stripes, so the file stays plain vector."""
import math

from .core import Doc, Shape, polygon
from .refs7 import _info
from .retro3d import seal

# colour across a tube, edge to edge
TUBES = {
    "rainbow": ["#1D3BFF", "#4F7BFF", "#A9C8FF", "#FFFFFF", "#2FB37A", "#BFE36A", "#FFE14D", "#FFB12E", "#FF6A1E", "#FF2E1F"],
    "spectrum": ["#1A1AD8", "#0090FF", "#2EE6FF", "#FFFFFF", "#FFE84A", "#FF9A1A", "#FF2E2E", "#7A0A2E"],
    "classic": ["#1D3BFF", "#FFFFFF", "#1D3BFF", "#FFE14D", "#FF2E1F"],
    "candy": ["#6A2BFF", "#FF5AC8", "#FFFFFF", "#7AF0FF", "#2A8AFF"],
    "fire": ["#7A0A2E", "#FF2E2E", "#FF9A1A", "#FFF2A6", "#FF9A1A", "#C2123C"],
    "ice": ["#14205E", "#1C5BFF", "#7FD8FF", "#FFFFFF", "#7FD8FF", "#1C5BFF"],
    "mint": ["#0A5C4A", "#1FBF8F", "#C9FFE8", "#FFFFFF", "#FFC94D", "#FF6B6B"],
    "mono": ["#0B0B0E", "#6E6E73", "#FFFFFF", "#9A9A9E", "#2A2A2E"],
}
BGS = ["#F5F5F8", "#FFFFFF", "#F4F1EA", "#0B0B12", "#101830"]

MOTIFS = ["frame", "fan", "fan", "cross", "star", "box"]


def _motif(kind, x0, y0, x1, y1, rng_val):
    """Tube segments (pairs of points) for one cell."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = x1 - x0, y1 - y0
    if kind == "frame":
        return [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    if kind == "fan":                                        # every corner to the centre
        return [((x0, y0), (cx, cy)), ((x1, y0), (cx, cy)), ((x1, y1), (cx, cy)), ((x0, y1), (cx, cy))]
    if kind == "cross":
        return [((x0, y0), (x1, y1)), ((x1, y0), (x0, y1))]
    if kind == "star":                                       # edge middles to the centre, plus a diamond
        mids = [(cx, y0), (x1, cy), (cx, y1), (x0, cy)]
        return [(m, (cx, cy)) for m in mids] + [(mids[i], mids[(i + 1) % 4]) for i in range(4)]
    if kind == "box":                                        # a small rectangle in the middle, tied to all four corners
        bx0, by0, bx1, by1 = cx - w * 0.22, cy - h * 0.12, cx + w * 0.22, cy + h * 0.12
        return [((bx0, by0), (bx1, by0)), ((bx1, by0), (bx1, by1)), ((bx1, by1), (bx0, by1)), ((bx0, by1), (bx0, by0)),
                ((x0, y0), (bx0, by0)), ((x1, y0), (bx1, by0)), ((x1, y1), (bx1, by1)), ((x0, y1), (bx0, by1))]
    # zig: a zigzag truss across the cell
    n = 3
    pts = [(x0 + w * i / n, y1 if i % 2 else y0) for i in range(n + 1)] if rng_val < 0.5 else \
        [(x1 if i % 2 else x0, y0 + h * i / n) for i in range(n + 1)]
    return [(pts[i], pts[i + 1]) for i in range(n)]


def _lattice(rng, x0, y0, x1, y1, depth, plan, out, level=0, vary=0.0):
    """Collect (level, segment) for a cell and its subcells. plan[level] is the motif for that level."""
    kind = plan[level] if rng.random() >= vary else rng.choice(MOTIFS)
    for seg in _motif(kind, x0, y0, x1, y1, rng.random()):
        out.append((level, seg))
    if level + 1 < depth:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for a, b, c, d in ((x0, y0, cx, cy), (cx, y0, x1, cy), (x0, cy, cx, y1), (cx, cy, x1, y1)):
            _lattice(rng, a, b, c, d, depth, plan, out, level + 1, vary)


def _tube(doc, layer, p, q, width, ramp, T):
    """A tube from p to q (in pattern space) mapped by T to the page: one stripe per colour across its width."""
    (x1, y1), (x2, y2) = p, q
    L = math.hypot(x2 - x1, y2 - y1)
    if L < 1e-9:
        return
    nx, ny = -(y2 - y1) / L, (x2 - x1) / L
    ex, ey = (x2 - x1) / L * width * 0.5, (y2 - y1) / L * width * 0.5    # run a little past the ends so joints close
    k = len(ramp)
    for j, col in enumerate(ramp):
        a, b = -width / 2 + width * j / k, -width / 2 + width * (j + 1) / k
        quad = [(x1 - ex + nx * a, y1 - ey + ny * a), (x2 + ex + nx * a, y2 + ey + ny * a),
                (x2 + ex + nx * b, y2 + ey + ny * b), (x1 - ex + nx * b, y1 - ey + ny * b)]
        doc.add(layer, Shape(polygon([T(x, y) for x, y in quad]), fill=col))


def _draw_cells(rng, doc, layer, cells, depth, plan, ramps, base_w, T, vary, inset=0.0):
    segs = []
    for x0, y0, x1, y1 in cells:
        m = inset                                            # tubes share the cell corners (inset keeps them on a face)
        _lattice(rng, x0 + m, y0 + m, x1 - m, y1 - m, depth, plan, segs, vary=vary)
    rng.shuffle(segs)                                        # tubes cross over and under at random, like a woven truss
    for level, (p, q) in segs:
        _tube(doc, layer, p, q, base_w * (0.6 ** level), ramps[level % len(ramps)], T)


def _setup(rng):
    names = rng.sample(list(TUBES), 2)
    ramps = [TUBES[names[0]], TUBES[names[0]][::-1]] if rng.random() < 0.6 else [TUBES[names[0]], TUBES[names[1]]]
    depth = rng.choice([2, 2, 3])
    plan = [rng.choice(MOTIFS) for _ in range(depth)]
    if "frame" not in plan and rng.random() < 0.5:
        plan[rng.randrange(depth)] = "frame"
    return names[0], ramps, depth, plan


def pipe_lattice(rng, W, H, pal=None):
    name, ramps, depth, plan = _setup(rng)
    n = rng.choice([2, 3, 4]) if depth == 3 else rng.choice([3, 4, 5])
    nx = max(1, round(W / (min(W, H) / n)))
    ny = max(1, round(H / (min(W, H) / n)))
    cw, ch = W / nx, H / ny
    bg = rng.choice(BGS)
    doc = Doc(W, H, bg)
    doc.layer("Tubes")
    off = (cw / 2, ch / 2) if rng.random() < 0.4 else (0, 0)     # a half-cell shift: the joints sit in the middles instead
    cells = [(i * cw - off[0], j * ch - off[1], (i + 1) * cw - off[0], (j + 1) * ch - off[1])
             for j in range(ny + (1 if off[1] else 0)) for i in range(nx + (1 if off[0] else 0))]
    _draw_cells(rng, doc, "Tubes", cells, depth, plan, ramps, min(cw, ch) * rng.uniform(0.1, 0.16), lambda x, y: (x, y),
                vary=rng.choice([0.0, 0.0, 0.15]))
    seal(doc, W, H)
    title = (f"Fractal Pipe Lattice Pattern, Colorful {name.title()} Striped Tubes in a Repeating Truss of Frames and Diagonals, "
             f"Retro Psychedelic Geometric Background")
    return doc, _info("pipe_lattice", "Fractal Pipe Lattice", title, ["Fractal Pipe Lattice", "Striped Tube Truss Pattern", "Rainbow Pipe Pattern"],
                      "Striped rainbow tubes laid out as a truss that repeats inside itself at smaller sizes.",
                      ["pipes", "tubes", "fractal", "lattice", "truss", "rainbow", "striped", "geometric", "pattern", "psychedelic",
                       "retro", "abstract", "colorful", "structure", "background"], ramps[0][:3], bg, element=False,
                      extra={"repeats": (nx, ny)} if not off[0] and not off[1] else {"themed": True, "noun": ""})


def pipe_slabs(rng, W, H, pal=None):
    name, ramps, depth, plan = _setup(rng)
    bg = rng.choice(["#F5F5F8", "#FFFFFF", "#F4F1EA", "#0B0B12"])
    doc = Doc(W, H, bg)
    n_slab = rng.choice([1, 2, 3, 3])
    G = rng.choice([3, 4, 5])                                # cells along each side of a slab
    th = rng.uniform(0.35, 0.6)                              # slab thickness, in cells
    gap = rng.uniform(0.5, 1.0)
    c30 = math.cos(math.pi / 6)
    zmax = (n_slab - 1) * (th + gap) + th
    total_h = G * 1.0 + zmax                                 # height of the drawing in cell units (the top face is G tall)
    unit = min(W / (2 * G * c30) * 0.82, H / total_h * 0.82)
    ox = W / 2
    oy = (H - total_h * unit) / 2 + zmax * unit

    def iso(x, y, z):                                        # x, y on the slab, z up; cell units
        return (ox + (x - y) * c30 * unit, oy + ((x + y) * 0.5 - z) * unit)
    base_w = rng.uniform(0.1, 0.15)
    face_bg = {"top": "#FFFFFF" if bg != "#0B0B12" else "#14141C", "left": "#E9E9F0" if bg != "#0B0B12" else "#101018",
               "right": "#D8D8E2" if bg != "#0B0B12" else "#0C0C12"}
    for s in range(n_slab):
        z = s * (th + gap) + th                              # top of this slab; the bottom slab is drawn first
        layer = f"Slab {s + 1}"
        doc.layer(layer)
        # sides first, then the top (which overlaps their top edges)
        for face in ("left", "right", "top"):
            if face == "top":
                corners = [iso(0, 0, z), iso(G, 0, z), iso(G, G, z), iso(0, G, z)]
                T = (lambda zz: (lambda u, v: iso(u, v, zz)))(z)
                cells = [(i, j, i + 1, j + 1) for i in range(G) for j in range(G)]
            elif face == "right":                             # the x = G face: u along y, v down from the top
                corners = [iso(G, 0, z), iso(G, G, z), iso(G, G, z - th), iso(G, 0, z - th)]
                T = (lambda zz: (lambda u, v: iso(G, u, zz - v)))(z)
                cells = [(i * th, 0, (i + 1) * th, th) for i in range(int(G / th))]
            else:                                             # the y = G face
                corners = [iso(0, G, z), iso(G, G, z), iso(G, G, z - th), iso(0, G, z - th)]
                T = (lambda zz: (lambda u, v: iso(u, G, zz - v)))(z)
                cells = [(i * th, 0, (i + 1) * th, th) for i in range(int(G / th))]
            doc.add(layer, Shape(polygon(corners), fill=face_bg[face]))
            _draw_cells(rng, doc, layer, cells, depth if face == "top" else max(1, depth - 1), plan, ramps,
                        base_w if face == "top" else base_w * th, T, vary=0.0,
                        inset=(base_w if face == "top" else base_w * th) * 0.55)
    seal(doc, W, H)
    title = (f"Isometric Stacked Slabs with a Fractal Pipe Lattice, Colorful {name.title()} Striped Tubes in a Repeating Truss, "
             f"3D Abstract Geometric Art")
    return doc, _info("pipe_slabs", "Isometric Pipe Lattice Slabs", title, ["Isometric Pipe Lattice", "Stacked Lattice Slabs", "3D Truss Slabs"],
                      "Stacked isometric slabs covered in a fractal lattice of striped rainbow tubes.",
                      ["isometric", "3d", "pipes", "tubes", "fractal", "lattice", "truss", "rainbow", "striped", "geometric", "abstract",
                       "structure", "architecture", "modern", "colorful"], ramps[0][:3], bg, element=False,
                      extra={"themed": True, "noun": ""})


STYLES = {"pipe_lattice": "Fractal pipe lattice", "pipe_slabs": "Isometric pipe lattice slabs"}
GENERATORS = {k: globals()[k] for k in STYLES}
