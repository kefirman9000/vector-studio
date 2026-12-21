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
    "holo": ["#6A5AFF", "#3FD6FF", "#FFFFFF", "#7DFFC8", "#FFF07A", "#FF8AD8"],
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
    ex, ey = 0.0, 0.0                                         # ends stop at the joint; a round hub covers it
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
    segs.sort(key=lambda s_: -s_[0])                         # fine tubes first, the big ones over them
    hubs = {}
    for level, (p, q) in segs:
        w = base_w * (0.6 ** level)
        _tube(doc, layer, p, q, w, ramps[level % len(ramps)], T)
        for pt in (p, q):
            key = (round(pt[0], 4), round(pt[1], 4))
            if key not in hubs or hubs[key][0] < w:
                hubs[key] = (w, ramps[level % len(ramps)])
    for (x, y), (w, ramp) in sorted(hubs.items(), key=lambda kv: kv[1][0]):   # joints: banded discs, like the tube seen end on
        k = len(ramp)
        for j, col in enumerate(ramp[: (k + 1) // 2 + 1]):
            r = w * 0.62 * (1 - j / (k / 2 + 1))
            if r <= 0:
                break
            ring = [T(x + r * math.cos(a * math.pi / 18), y + r * math.sin(a * math.pi / 18)) for a in range(36)]
            doc.add(layer, Shape(polygon(ring), fill=col))


def _setup(rng):
    from . import params
    names = rng.sample(list(TUBES), 2)
    if params.get().spectrum in TUBES:                        # the colours chosen under Customize
        names[0] = params.get().spectrum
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
                vary=rng.choice([0.0, 0.0, 0.0, 0.1]))
    seal(doc, W, H)
    title = (f"Fractal Pipe Lattice Pattern, {"Black and White" if name == "mono" else "Colorful " + name.title()} Striped Tubes in a Repeating Truss of Frames and Diagonals, "
             f"Retro Psychedelic Geometric Background")
    return doc, _info("pipe_lattice", "Fractal Pipe Lattice", title, ["Fractal Pipe Lattice", "Striped Tube Truss Pattern", "Rainbow Pipe Pattern"],
                      "Striped rainbow tubes laid out as a truss that repeats inside itself at smaller sizes.",
                      ["pipes", "tubes", "fractal", "lattice", "truss", "rainbow", "striped", "geometric", "pattern", "psychedelic",
                       "retro", "abstract", "colorful", "structure", "background"], ramps[0][:3], bg, element=False,
                      extra={"repeats": (nx, ny)} if not off[0] and not off[1] else {"themed": True, "noun": ""})


def _pipe_blocks(rng):
    """Boxes (x, y, z, sx, sy, sz) in cell units for one of several shapes."""
    shape = rng.choice(["stack", "stack", "pyramid", "towers", "cross", "cube", "steps", "ell"])
    out = []
    if shape == "stack":                                     # slabs with gaps between
        G, n = rng.choice([3, 4]), rng.choice([2, 3])
        th, gap = rng.uniform(0.4, 0.6), rng.uniform(0.5, 0.9)
        out = [(0, 0, s * (th + gap), G, G, th) for s in range(n)]
    elif shape == "pyramid":                                 # stepped, each level smaller
        n = rng.choice([3, 4])
        h = rng.choice([0.5, 1.0])
        out = [(i, i, i * h, 2 * n - 2 * i, 2 * n - 2 * i, h) for i in range(n)]
    elif shape == "towers":                                  # a small city of lattice towers
        g = rng.choice([3, 4])
        for i in range(g):
            for j in range(g):
                if rng.random() < 0.8:
                    out.append((i, j, 0, 1, 1, rng.choice([1, 1, 2, 2, 3, 4])))
    elif shape == "cross":                                   # a plus-shaped slab
        a, th = rng.choice([1, 2]), rng.uniform(0.5, 1.0)
        out = [(a, 0, 0, a, a, th), (0, a, 0, a, a, th), (a, a, 0, a, a, th), (2 * a, a, 0, a, a, th), (a, 2 * a, 0, a, a, th)]
    elif shape == "cube":
        G = rng.choice([2, 3])
        out = [(0, 0, 0, G, G, G)]
    elif shape == "steps":                                   # a staircase
        n, w = rng.choice([4, 5]), rng.choice([2, 3])
        out = [(i, 0, 0, 1, w, i + 1) for i in range(n)]
    else:                                                    # an L of two slabs, one raised
        th = rng.uniform(0.5, 1.0)
        out = [(0, 0, 0, 4, 2, th), (0, 2, 0, 2, 2, th), (0, 2, th, 2, 2, th)]
    return shape, out


def pipe_slabs(rng, W, H, pal=None):
    """A 3D truss of pipes: tubes along the edges and grid lines of blocks, braced with diagonals, seen in isometric."""
    from .opart import _boxes
    name, ramps, _depth, _plan = _setup(rng)
    bg = rng.choice(["#F5F5F8", "#FFFFFF", "#F4F1EA", "#0B0B12", "#101830"])
    doc = Doc(W, H, bg)
    doc.layer("Pipes")
    if rng.random() < 0.5:
        shape, boxes = _pipe_blocks(rng)
    else:
        shape, boxes = _boxes(rng, rng.choice(["beams", "frames", "arches", "cross", "ziggurat", "stairs", "pillars"]))
    boxes = [(int(round(x)), int(round(y)), int(round(z)), max(1, int(round(sx))), max(1, int(round(sy))), max(1, int(round(sz))))
             for x, y, z, sx, sy, sz in boxes]
    lo = [min(b[i] for b in boxes) for i in range(3)]
    hi = [max(b[i] + b[i + 3] for b in boxes) for i in range(3)]
    f = max(1, math.ceil(max(h_ - l_ for h_, l_ in zip(hi, lo)) / 6))     # big structures on a coarser grid: fewer, fatter pipes
    if f > 1:
        boxes = [(round(x / f), round(y / f), round(z / f), max(1, round(sx / f)), max(1, round(sy / f)), max(1, round(sz / f)))
                 for x, y, z, sx, sy, sz in boxes]
    brace = rng.choice(["x", "warren", "warren", "none", "corner"])
    segs = set()

    def add(p, q):
        segs.add((min(p, q), max(p, q)))
    for x0, y0, z0, sx, sy, sz in boxes:
        x1, y1, z1 = x0 + sx, y0 + sy, z0 + sz
        # the grid lines on all six faces
        for z in (z0, z1):
            for i in range(sx + 1):
                for j in range(sy):
                    add((x0 + i, y0 + j, z), (x0 + i, y0 + j + 1, z))
            for j in range(sy + 1):
                for i in range(sx):
                    add((x0 + i, y0 + j, z), (x0 + i + 1, y0 + j, z))
        for x in (x0, x1):
            for j in range(sy + 1):
                for k in range(sz):
                    add((x, y0 + j, z0 + k), (x, y0 + j, z0 + k + 1))
            for k in range(sz + 1):
                for j in range(sy):
                    add((x, y0 + j, z0 + k), (x, y0 + j + 1, z0 + k))
        for y in (y0, y1):
            for i in range(sx + 1):
                for k in range(sz):
                    add((x0 + i, y, z0 + k), (x0 + i, y, z0 + k + 1))
            for k in range(sz + 1):
                for i in range(sx):
                    add((x0 + i, y, z0 + k), (x0 + i + 1, y, z0 + k))
        # bracing across the side faces
        if brace != "none":
            for x in (x0, x1):
                for j in range(sy):
                    for k in range(sz):
                        a_, b_ = (x, y0 + j, z0 + k), (x, y0 + j + 1, z0 + k + 1)
                        c_, d_ = (x, y0 + j + 1, z0 + k), (x, y0 + j, z0 + k + 1)
                        if brace == "x" or (brace == "corner" and (j + k) % 2 == 0):
                            add(a_, b_), add(c_, d_)
                        elif brace == "warren":
                            add(a_, b_) if (j + k) % 2 else add(c_, d_)
            for y in (y0, y1):
                for i in range(sx):
                    for k in range(sz):
                        a_, b_ = (x0 + i, y, z0 + k), (x0 + i + 1, y, z0 + k + 1)
                        c_, d_ = (x0 + i + 1, y, z0 + k), (x0 + i, y, z0 + k + 1)
                        if brace == "x" or (brace == "corner" and (i + k) % 2 == 0):
                            add(a_, b_), add(c_, d_)
                        elif brace == "warren":
                            add(a_, b_) if (i + k) % 2 else add(c_, d_)
    c30 = math.cos(math.pi / 6)

    def iso0(x, y, z):
        return ((x - y) * c30, (x + y) * 0.5 - z)
    nodes = {p for s_ in segs for p in s_}
    pts = [iso0(*p) for p in nodes]
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    unit = 0.8 * min(W / max(1e-6, maxx - minx), H / max(1e-6, maxy - miny))
    ox, oy = W / 2 - (minx + maxx) / 2 * unit, H / 2 - (miny + maxy) / 2 * unit

    def iso(p):
        a_, b_ = iso0(*p)
        return (ox + a_ * unit, oy + b_ * unit)
    w = unit * rng.uniform(0.12, 0.17)
    main, accent = ramps[0], ramps[1]
    items = []                                               # (depth, kind, data): far things first
    for p, q in segs:
        diag = sum(1 for a_, b_ in zip(p, q) if a_ != b_) > 1
        mid = sum((a_ + b_) / 2 for a_, b_ in zip(p, q))
        items.append((mid, 0, (p, q, accent if diag else main, w * (0.75 if diag else 1.0))))
    for p in nodes:
        items.append((sum(p) + 0.01, 1, p))
    for _d, kind, data in sorted(items, key=lambda it: (it[0], it[1])):
        if kind == 0:
            p, q, ramp, ww = data
            _tube(doc, "Pipes", iso(p), iso(q), ww, ramp, lambda x, y: (x, y))
        else:
            x, y = iso(data)
            k = len(main)
            for j, col in enumerate(main[: (k + 1) // 2 + 1]):
                r = w * 0.7 * (1 - j / (k / 2 + 1))
                if r <= 0:
                    break
                doc.add("Pipes", Shape(polygon([(x + r * math.cos(t * math.pi / 18), y + r * math.sin(t * math.pi / 18)) for t in range(36)]),
                                       fill=col))
    seal(doc, W, H)
    what = {"stack": "Stacked Slabs", "pyramid": "Stepped Pyramid", "towers": "Towers", "cross": "Cross", "cube": "Cube",
            "steps": "Staircase", "ell": "Stepped L Shape", "beams": "Turning Beam", "frames": "Frames", "arches": "Arches",
            "ziggurat": "Stepped Tower", "stairs": "Staircase", "pillars": "Pillars"}.get(shape, "Structure")
    look = "Black and White" if name == "mono" else "Colorful " + name.title()
    title = (f"Isometric Pipe Truss {what}, 3D Frame of {look} Striped Tubes with Round Joints and Diagonal Bracing, "
             f"Abstract Geometric Structure")
    return doc, _info("pipe_slabs", f"Isometric Pipe Truss {what}", title, [f"Isometric Pipe Truss {what}", "Isometric Pipe Frame",
                                                                             "3D Tube Truss"],
                      "An isometric 3D frame built of striped tubes with round joints and diagonal braces.",
                      ["isometric", "3d", "pipes", "tubes", "truss", "frame", "scaffold", "lattice", "structure", "rainbow", "striped",
                       "geometric", "abstract", "architecture", "engineering"], main[:3], bg, element=False, extra={"themed": True, "noun": ""})


STYLES = {"pipe_lattice": "Fractal pipe lattice", "pipe_slabs": "Isometric pipe truss structures"}
GENERATORS = {k: globals()[k] for k in STYLES}
