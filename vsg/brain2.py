"""A side-view brain with real anatomy: the cerebrum split into frontal, parietal, occipital and temporal lobes by the
central sulcus, the lateral fissure and the parieto-occipital line, the cerebellum tucked under the back and the
brain stem below. Folds (gyri) run the way they do in each lobe and are clipped to their lobe.

Looks: coloured lobes (with optional labels), line art, circuit lobes (tech), and a glowing node network."""
import math

import pyclipper

from .core import Doc, Shape, Path, polygon, rect, circle, ellipse, smooth_open, smooth_closed, shade, mix, luminance, contrast
from .params import S, get

SC = 1000.0
# the cerebrum, facing left (front of the head on the left), in units of R
CEREBRUM = [(-0.98, 0.05), (-0.93, -0.33), (-0.72, -0.62), (-0.38, -0.79), (0.03, -0.84), (0.44, -0.75), (0.77, -0.53),
            (0.97, -0.2), (1.0, 0.1), (0.88, 0.3), (0.64, 0.3), (0.38, 0.3), (0.16, 0.42), (-0.12, 0.5), (-0.38, 0.47),
            (-0.56, 0.32), (-0.7, 0.24), (-0.86, 0.22)]
LOBES = {
    "frontal": [(-3, -3), (0.24, -3), (0.03, -0.8), (-0.06, -0.3), (-0.14, 0.06), (-0.55, 0.14), (-3, 0.26)],
    "parietal": [(0.24, -3), (0.8, -3), (0.64, -0.62), (0.56, -0.2), (0.5, 0.04), (0.24, -0.04), (-0.14, 0.06), (-0.06, -0.3), (0.03, -0.8)],
    "occipital": [(0.8, -3), (3, -3), (3, 0.7), (0.62, 0.32), (0.5, 0.04), (0.56, -0.2), (0.64, -0.62)],
    "temporal": [(-3, 0.26), (-0.55, 0.14), (-0.14, 0.06), (0.24, -0.04), (0.5, 0.04), (0.62, 0.32), (3, 0.7), (3, 3), (-3, 3)],
}
LOBE_NAMES = {"frontal": "Frontal lobe", "parietal": "Parietal lobe", "occipital": "Occipital lobe", "temporal": "Temporal lobe",
              "cerebellum": "Cerebellum", "stem": "Brain stem"}


def _smooth_pts(pts, n=10):
    """Points along a closed Catmull-Rom curve through pts."""
    out = []
    m = len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[(i - 1) % m], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    return out


def _clip_poly(a, b):
    pc = pyclipper.Pyclipper()
    pc.AddPath([(int(x * SC), int(y * SC)) for x, y in a], pyclipper.PT_SUBJECT, True)
    pc.AddPath([(int(x * SC), int(y * SC)) for x, y in b], pyclipper.PT_CLIP, True)
    res = pc.Execute(pyclipper.CT_INTERSECTION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
    return [[(x / SC, y / SC) for x, y in r] for r in res]


def _shrink(poly, d):
    po = pyclipper.PyclipperOffset()
    po.AddPath([(int(x * SC), int(y * SC)) for x, y in poly], pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
    res = po.Execute(-d * SC)
    return [[(x / SC, y / SC) for x, y in r] for r in res]


def _clip_lines(lines, polys):
    pc = pyclipper.Pyclipper()
    n = 0
    for ln in lines:
        if len(ln) > 1:
            try:
                pc.AddPath([(int(x * SC), int(y * SC)) for x, y in ln], pyclipper.PT_SUBJECT, False)
                n += 1
            except pyclipper.ClipperException:
                pass
    if not n:
        return []
    for p in polys:
        pc.AddPath([(int(x * SC), int(y * SC)) for x, y in p], pyclipper.PT_CLIP, True)
    tree = pc.Execute2(pyclipper.CT_INTERSECTION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
    return [[(x / SC, y / SC) for x, y in q] for q in pyclipper.OpenPathsFromPolyTree(tree) if len(q) > 2]


def _gyri(rng, direction, spacing=0.12, wig=0.05):
    """Wavy fold lines over the whole brain box, running at `direction` (radians), with random breaks."""
    out = []
    ca, sa = math.cos(direction), math.sin(direction)
    k = -1.6
    while k < 1.6:
        pts = []
        ph, f = rng.uniform(0, 6.28), rng.uniform(6, 10)
        t = -1.6
        while t < 1.6:
            off = wig * math.sin(t * f + ph) + wig * 0.6 * math.sin(t * f * 2.3 + ph * 1.7)
            x, y = t * ca - (k + off) * sa, t * sa + (k + off) * ca
            pts.append((x, y))
            t += 0.02
            if rng.random() < 0.018 and len(pts) > 6:     # a break in the fold
                out.append(pts)
                pts = []
                t += rng.uniform(0.04, 0.1)
        if len(pts) > 2:
            out.append(pts)
        k += spacing * rng.uniform(0.85, 1.15)
    return out


def _circuit_lines(rng, g=0.075):
    out, dots = [], []
    for _ in range(140):
        x, y = round(rng.uniform(-1.1, 1.1) / g) * g, round(rng.uniform(-0.9, 0.6) / g) * g
        pts = [(x, y)]
        d = rng.choice([(1, 0), (0, 1), (0, -1), (-1, 0), (1, 1), (1, -1)])
        for _ in range(rng.randint(2, 5)):
            if rng.random() < 0.4:
                d = rng.choice([(1, 0), (0, 1), (0, -1), (-1, 0), (1, 1), (1, -1)])
            pts.append((pts[-1][0] + d[0] * g, pts[-1][1] + d[1] * g))
        out.append(pts)
        dots.append(pts[-1])
    return out, dots


def anatomy(R):
    """Lobe polygons, cerebellum and stem outlines in units of R (centred on 0,0)."""
    cer = _smooth_pts(CEREBRUM, 8)
    lobes = {}
    for name, region in LOBES.items():
        parts = _clip_poly(cer, region)
        if parts:
            lobes[name] = max(parts, key=len)
    cbl = [(0.6 + 0.38 * math.cos(t), 0.42 + 0.21 * math.sin(t)) for t in [2 * math.pi * i / 60 for i in range(60)]]
    stem = [(0.2, 0.34), (0.42, 0.34), (0.44, 0.62), (0.4, 0.98), (0.26, 0.98), (0.22, 0.62)]
    return cer, lobes, cbl, stem


def draw_brain(doc, rng, cx, cy, R, look, fills, line, bg, lw, layer="Brain", flip=False, labels=False, ink=None):
    """Draw the brain into doc. fills: colours for frontal, parietal, occipital, temporal, cerebellum, stem."""
    sx = -1 if flip else 1
    T = lambda p: (cx + sx * p[0] * R, cy + p[1] * R)                 # noqa: E731
    tp = lambda pts: [T(p) for p in pts]                                # noqa: E731
    cer, lobes, cbl, stem = anatomy(R)
    names = ["frontal", "parietal", "occipital", "temporal"]
    solid = look in ("lobes", "circuit")
    fill_of = dict(zip(names + ["cerebellum", "stem"], fills))
    # brain stem and cerebellum sit behind the cerebrum
    doc.add(layer, Shape(smooth_closed(tp(stem), tension=0.5), fill=fill_of["stem"] if solid else mix(line, bg, 0.88), stroke=line, width=lw))
    doc.add(layer, Shape(polygon(tp(cbl)), fill=fill_of["cerebellum"] if solid else mix(line, bg, 0.88), stroke=line, width=lw))
    for k in range(1, 7):                      # cerebellum folia: curved horizontal lines
        yy = 0.42 - 0.17 + k * 0.05
        pts = [(0.6 + 0.36 * math.cos(t), yy + 0.03 * math.sin(t * 3)) for t in [math.pi * i / 20 - math.pi for i in range(21)]]
        pts = [p for p in pts if ((p[0] - 0.6) / 0.38) ** 2 + ((p[1] - 0.42) / 0.21) ** 2 < 0.92]
        if len(pts) > 2:
            doc.add(layer, Shape(smooth_open(tp(pts)), stroke=mix(line, fill_of["cerebellum"] if solid else bg, 0.35), width=lw * 0.6, cap="round"))
    # cerebrum body
    doc.add(layer, Shape(polygon(tp(cer)), fill=mix(line, bg, 0.88) if not solid else fills[0], stroke=None))
    dirs = {"frontal": -1.35, "parietal": 1.45, "occipital": 1.9, "temporal": 0.12}
    circuit_in = set()
    if look == "circuit":
        circuit_in = set(rng.sample(names, 2)) if rng.random() < 0.5 else {"parietal", "occipital"}
    for name in names:
        poly = lobes.get(name)
        if not poly:
            continue
        col = fill_of[name]
        if solid:
            doc.add(layer, Shape(polygon(tp(poly)), fill=col))
        inner = _shrink(poly, 0.035)
        if name in circuit_in:
            lines, dots = _circuit_lines(rng)
            cl = _clip_lines(lines, inner)
            c = mix("#FFFFFF", col, 0.15) if luminance(col) < 0.55 else shade(col, -0.55)
            for q in cl:
                doc.add(layer, Shape(polygon(tp(q), closed=False), stroke=c, width=lw * 0.7, cap="round", join="round"))
                doc.add(layer, Shape(circle(*T(q[-1]), lw * 1.6), fill=c))
        else:
            g = _clip_lines(_gyri(rng, dirs[name]), inner)
            c = (shade(col, -0.3) if luminance(col) > 0.35 else mix(col, "#FFFFFF", 0.35)) if solid else mix(line, bg, 0.3)
            for q in g:
                if len(q) > 4:
                    doc.add(layer, Shape(smooth_open(tp(q[::2] + [q[-1]])), stroke=c, width=lw * 0.75, cap="round"))
    # the dividing sulci and the outline on top
    for name in names:
        if name in lobes:
            doc.add(layer, Shape(polygon(tp(lobes[name])), stroke=line, width=lw * 0.9))
    doc.add(layer, Shape(polygon(tp(cer)), stroke=line, width=lw * 1.3))
    if labels:
        ink = ink or line
        spots = {"frontal": (-0.55, -0.35), "parietal": (0.35, -0.5), "occipital": (0.82, -0.12), "temporal": (0.1, 0.25),
                 "cerebellum": (0.72, 0.45), "stem": (0.33, 0.8)}
        out = {"frontal": (-1.35, -0.75), "parietal": (0.6, -1.05), "occipital": (1.4, -0.45), "temporal": (-0.55, 0.85),
               "cerebellum": (1.35, 0.55), "stem": (0.85, 1.0)}
        from .brand import Pen
        pen = Pen(doc)
        for k, a in spots.items():
            ax, ay = T(a)
            bx, by = T(out[k])
            doc.add("Labels", Shape(Path().M(ax, ay).L(bx, by), stroke=ink, width=lw * 0.6))
            doc.add("Labels", Shape(circle(ax, ay, lw * 2.2), fill=ink))
            side = 1 if bx >= ax else -1
            pen.text(LOBE_NAMES[k].upper(), bx + side * R * 0.3, by, R * 0.06, ink, R * 0.55, 1.3, role="body")
    return cer


def brain(rng, W, H, pal):
    from .ai import _focus, _colors, _info
    look = rng.choice(["lobes", "lobes", "line", "circuit", "glow"])
    dark = look in ("glow", "circuit") or rng.random() < 0.5
    bg, c1, c2 = _colors(rng, pal, 1.0 if dark else 0.0)
    doc = Doc(W, H, bg)
    cx, cy = _focus(W, H)
    labels = look == "lobes" and rng.random() < 0.4 and get().copy_space in ("none", None, "")
    R = S(min(W, H) * (0.26 if labels else rng.uniform(0.3, 0.36)))
    cy -= R * 0.08
    lw = R * 0.012
    cols = sorted(set(pal.colors + [c1, c2]), key=lambda c: -contrast(c, bg))
    while len(cols) < 6:
        cols.append(shade(cols[len(cols) % max(1, len(cols))], 0.25 if len(cols) % 2 else -0.2))
    if look == "lobes":
        scheme = rng.choice(["palette", "pastel", "classic"])
        if scheme == "classic":
            fills = ["#F28B82", "#FBBC04", "#81C995", "#78A9FF", "#C58AF9", "#B0A8A0"]
        elif scheme == "pastel":
            fills = [mix(c, "#FFFFFF", 0.45) for c in cols[:4]] + [mix(cols[4], "#FFFFFF", 0.4), mix(cols[5], "#FFFFFF", 0.5)]
        else:
            fills = cols[:6]
        line = shade(min(fills, key=luminance), -0.55) if not dark else mix("#FFFFFF", bg, 0.1)
    elif look == "circuit":
        fills = [mix(c1, bg, 0.7), mix(c2, bg, 0.7), mix(c1, bg, 0.55), mix(c2, bg, 0.6), mix(c1, bg, 0.75), mix(c2, bg, 0.8)]
        line = c1
    else:
        fills = [bg] * 6
        line = c1
    if look == "glow":
        for k in range(6, 0, -1):
            doc.add("Glow", Shape(circle(cx, cy, R * (0.9 + k * 0.12)), fill=mix(c1, bg, 0.97 - k * 0.012)))
    draw_brain(doc, rng, cx, cy, R, "line" if look == "glow" else look, fills, line, bg, lw, flip=rng.random() < 0.3, labels=labels,
               ink=mix("#FFFFFF", bg, 0.15) if dark else "#263238")
    if look == "glow":                         # a network of glowing nodes over the brain
        nodes = []
        cer = [(cx + x * R, cy + y * R) for x, y in _smooth_pts(CEREBRUM, 4)]
        from .ai import _inside
        for _ in range(500):
            x, y = cx + rng.uniform(-1, 1) * R, cy + rng.uniform(-0.85, 0.5) * R
            if _inside(cer, x, y) and all(math.hypot(x - a, y - b) > R * 0.13 for a, b in nodes):
                nodes.append((x, y))
            if len(nodes) > 26:
                break
        for i, (x, y) in enumerate(nodes):
            near = sorted(nodes, key=lambda q: math.hypot(q[0] - x, q[1] - y))[1:3]
            for (a, b) in near:
                doc.add("Network", Shape(Path().M(x, y).L(a, b), stroke=mix(c2, bg, 0.3), width=lw * 0.7))
        for (x, y) in nodes:
            doc.add("Network", Shape(circle(x, y, lw * 4), fill=mix(c2, bg, 0.6)))
            doc.add("Network", Shape(circle(x, y, lw * 2), fill=c2))
    word = {"lobes": "Human Brain Lobes", "line": "Human Brain Line Art", "circuit": "Circuit Brain with Lobes", "glow": "Glowing Neural Network Brain"}[look]
    d = _info("brain", word + (" Anatomy Diagram with Labels" if labels else ""),
              ["human brain", "brain lobes", "cerebellum", "neural network" if look == "glow" else "anatomy", "neuroscience"],
              ["medicine", "anatomy", "psychology", "mind", "thinking", "neurology", "education", "science", "intelligence"],
              fills[:3] if look == "lobes" else [c1, c2], bg)
    return doc, d
