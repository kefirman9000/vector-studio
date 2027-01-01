"""AI and futuristic artwork: circuit brain, neural network, AI chip, robot head, hologram HUD.
Flat colors only, no text or logos."""
import math

from . import anim as _A

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, ellipse, smooth_open, smooth_closed, shade, mix, luminance
from .params import S, cells, count, spacing, var, blocked, get
from .tech import _dark_bg, _bright, circuit_shapes

STYLES = {
    "brain": "Circuit brain",
    "neural": "Neural network layers",
    "chip": "AI processor chip",
    "robot": "Friendly robot head",
    "hud": "Hologram interface",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["artificial intelligence", "ai", "machine learning", "futuristic"], "colors": colors,
            "bg": bg, "size_class": "large_digital", "tech": True}


def _focus(W, H):
    cs = get().copy_space
    return {"left": (0.72 * W, 0.5 * H), "right": (0.28 * W, 0.5 * H), "center": (0.75 * W, 0.5 * H),
            "top": (0.5 * W, 0.66 * H), "bottom": (0.5 * W, 0.34 * H)}.get(cs, (0.5 * W, 0.5 * H))


def _colors(rng, pal, dark_p=0.9):
    bg = _dark_bg(pal) if rng.random() < dark_p else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    return bg, c1, c2


def _brain_outline(cx, cy, R):
    """Side-view brain: cerebrum with gentle lobes, a flatter base and the cerebellum at the back."""
    base = [(-1.18, 0.05), (-1.22, -0.25), (-1.0, -0.58), (-0.62, -0.8), (-0.2, -0.88), (0.25, -0.84), (0.65, -0.68),
            (0.98, -0.4), (1.15, -0.05), (1.08, 0.25), (0.8, 0.42), (0.45, 0.4), (0.2, 0.5), (0.0, 0.62),
            (-0.18, 0.6), (-0.32, 0.45), (-0.62, 0.52), (-0.95, 0.42), (-1.15, 0.25)]
    return [(cx + x * R, cy + y * R) for x, y in base]


def _inside(poly, x, y):
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi:
            c = not c
        j = i
    return c


def brain(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal)
    doc = Doc(W, H, bg)
    cx, cy = _focus(W, H)
    R = S(min(W, H) * rng.uniform(0.25, 0.3))
    outline = _brain_outline(cx, cy, R)
    lw = R * 0.012
    doc.add("Glow", Shape(circle(cx, cy, R * 1.6), fill=mix(bg, c1, 0.07)))
    doc.add("Brain", Shape(rounded_rect(cx - R * 0.05, cy + R * 0.4, R * 0.24, R * 0.5, R * 0.1), fill=mix(bg, c1, 0.12), stroke=c1, width=lw * 2.2))
    doc.add("Brain", Shape(smooth_closed(outline, tension=0.9), fill=mix(bg, c1, 0.12), stroke=c1, width=lw * 2.2))
    # left half: gyri curves, right half: circuit traces
    for k in range(count(26, 6, 90)):
        x0 = cx - R * rng.uniform(0.1, 1.1)
        y0 = cy + R * rng.uniform(-0.75, 0.35)
        pts = [(x0, y0)]
        a = rng.uniform(0, math.tau)
        for _ in range(rng.randint(3, 6)):
            a += rng.uniform(-1.4, 1.4)
            x, y = pts[-1][0] + R * 0.14 * math.cos(a), pts[-1][1] + R * 0.14 * math.sin(a)
            if x > cx - R * 0.02 or not _inside(outline, x, y):
                break
            pts.append((x, y))
        if len(pts) > 2:
            doc.add("Folds", Shape(smooth_open(pts), stroke=mix(c1, bg, 0.25), width=lw * 1.4, cap="round"))
    g = R * 0.09
    for _ in range(count(40, 8, 200)):
        x, y = cx + R * rng.uniform(0.05, 1.1), cy + R * rng.uniform(-0.7, 0.5)
        x, y = round((x - cx) / g) * g + cx, round((y - cy) / g) * g + cy
        if not _inside(outline, x, y):
            continue
        pts = [(x, y)]
        d = rng.choice([(1, 0), (0, 1), (0, -1), (1, 1), (1, -1)])
        for _ in range(rng.randint(2, 5)):
            if rng.random() < 0.4:
                d = rng.choice([(1, 0), (0, 1), (0, -1), (1, 1), (1, -1)])
            nx, ny = pts[-1][0] + d[0] * g, pts[-1][1] + d[1] * g
            if not _inside(outline, nx, ny):
                break
            pts.append((nx, ny))
        if len(pts) > 1:
            col = c2 if rng.random() < 0.3 else c1
            doc.add("Circuit", Shape(polygon(pts, closed=False), stroke=col, width=lw, cap="round", join="round"))
            doc.add("Circuit", Shape(circle(*pts[-1], lw * 2.4), fill=col))
    doc.add("Divide", Shape(smooth_open([(cx + R * 0.02, cy - R * 0.86), (cx - R * 0.05, cy - R * 0.3), (cx + R * 0.02, cy + R * 0.25)]),
                            stroke=c1, width=lw * 1.6, cap="round"))
    doc.add("Divide", Shape(smooth_open([(cx - R * 0.95, cy + R * 0.3), (cx - R * 0.6, cy + R * 0.35), (cx - R * 0.32, cy + R * 0.45)]),
                            stroke=c1, width=lw * 1.4, cap="round"))
    # traces leaving the brain
    for _ in range(count(14, 2, 80)):
        a = rng.uniform(0, math.tau)
        x, y = cx + math.cos(a) * R * 1.3, cy + math.sin(a) * R * 0.85
        x2, y2 = x + math.cos(a) * R * rng.uniform(0.3, 0.9), y + math.sin(a) * R * rng.uniform(0.2, 0.6)
        if blocked(x2, y2, W, H):
            continue
        mid = (x2, y) if rng.random() < 0.5 else (x, y2)
        doc.add("Traces", Shape(polygon([(x, y), mid, (x2, y2)], closed=False), stroke=mix(c1, bg, 0.35), width=lw, cap="round", join="round"))
        doc.add("Traces", Shape(circle(x2, y2, lw * 3), fill=bg, stroke=c2, width=lw))
    return doc, _info("brain", "Artificial Intelligence Circuit Brain", ["ai brain", "circuit brain", "digital mind", "neural", "cyber brain"],
                      ["deep learning", "technology", "innovation", "smart", "thinking", "neuroscience", "computer"], [c1, c2], bg)


def neural(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.85)
    doc = Doc(W, H, bg)
    cs = get().copy_space
    x0, x1 = {"left": (0.5, 0.95), "right": (0.05, 0.5), "center": (0.55, 0.95)}.get(cs, (0.08, 0.92))
    layers = [rng.randint(3, 6)] + [rng.randint(5, 9) for _ in range(cells(rng.randint(2, 4), 1, 8))] + [rng.randint(2, 4)]
    ys = (0.12, 0.88) if cs not in ("top", "bottom") else ((0.5, 0.92) if cs == "top" else (0.08, 0.5))
    nodes = []
    for li, n in enumerate(layers):
        x = W * (x0 + (x1 - x0) * li / (len(layers) - 1))
        col = []
        for k in range(n):
            y = H * (ys[0] + (ys[1] - ys[0]) * (k + 0.5) / n)
            col.append((x, y))
        nodes.append(col)
    lw = min(W, H) * 0.0016
    r = min(W, H) * S(0.022)
    live = _A.t() is not None
    if not live:                                       # stills: the glowing look
        return _neural_glow(rng, W, H, doc, nodes, bg, c1, c2, lw, r)
    nl = len(nodes)
    front = (_A.frac(_A.per_loop(3.0)) * (nl + 1.2) - 0.6) if live else None   # videos: a wave of signals runs through the layers

    def lit(pos):                                     # how lit something at layer position pos is (0..1)
        d = front - pos
        return math.exp(-(d * 2.2) ** 2) if live else 0.0
    for li, (a, b) in enumerate(zip(nodes, nodes[1:])):
        for p in a:
            for q in b:
                hot = rng.random() < 0.12
                base = c2 if hot else mix(c1, bg, 0.6)
                if live:
                    base = mix(base, mix(c2, "#FFFFFF", 0.3), 0.85 * lit(li + 0.5))
                doc.add("Weights", Shape(polygon([p, q], closed=False), stroke=base,
                                         width=lw * (1.8 if hot else 1), cap="round"))
                if live and lit(li + 0.5) > 0.05 and (hash((round(p[1]), round(q[1]))) % 5 == 0 or hot):
                    f_ = min(1.0, max(0.0, front - li))      # a bright pulse travelling along the link
                    x_, y_ = p[0] + (q[0] - p[0]) * f_, p[1] + (q[1] - p[1]) * f_
                    doc.add("Pulses", Shape(circle(x_, y_, lw * 3.5), fill=mix(bg, mix(c2, "#FFFFFF", 0.5), lit(li + 0.5))))
    for li, col in enumerate(nodes):
        for (x, y) in col:
            on = rng.random() < 0.35
            if live:
                g_ = lit(li)
                fill = mix(c2 if on else bg, mix(c2, "#FFFFFF", 0.35), g_)
                doc.add("Glow", Shape(circle(x, y, r * (1.7 + 0.6 * g_)), fill=mix(bg, c2 if (on or g_ > 0.3) else c1, 0.15 + 0.25 * g_)))
                doc.add("Neurons", Shape(circle(x, y, r), fill=fill, stroke=c1, width=lw * 2.2))
                continue
            doc.add("Glow", Shape(circle(x, y, r * 1.7), fill=mix(bg, c2 if on else c1, 0.15)))
            doc.add("Neurons", Shape(circle(x, y, r), fill=c2 if on else bg, stroke=c1, width=lw * 2.2))
    return doc, _info("neural", "Neural Network Diagram", ["neural network", "nodes", "layers", "deep learning", "connections"],
                      ["data science", "algorithm", "big data", "computing", "technology", "model"], [c1, c2], bg)


def _neural_glow(rng, W, H, doc, nodes, bg, c1, c2, lw, r):
    """The network with curved, colour-graded connections, a few strong paths lit up, glowing neurons, a soft glow
    and drifting particles behind. Columns sometimes bow into arcs."""
    m = min(W, H)
    nl = len(nodes)
    if luminance(bg) < 0.3 and rng.random() < 0.6:     # vivid signal colours on dark backgrounds
        c1, c2 = rng.choice([("#00E5FF", "#D500F9"), ("#00B0FF", "#00E676"), ("#7C4DFF", "#FF4081"), ("#18FFFF", "#FFD740"),
                             ("#40C4FF", "#7C4DFF")])
    bow = rng.choice([0.0, 0.0, 0.06, -0.06])
    if bow:                                            # bow the columns: middle nodes pushed sideways
        nodes = [[(x + bow * W * math.sin(math.pi * (k + 0.5) / len(col)) * (1 - abs(li / (nl - 1) * 2 - 1)), y)
                  for k, (x, y) in enumerate(col)] for li, col in enumerate(nodes)]
    cx, cy = W / 2, H / 2
    for k in range(9, 0, -1):
        doc.add("Glow", Shape(ellipse(cx, cy, W * 0.06 * k, H * 0.07 * k), fill=mix(bg, c1, 0.012 * (10 - k))))
    for _ in range(160):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Particles", Shape(circle(x, y, m * rng.uniform(0.0007, 0.0028)), fill=mix(rng.choice([c1, c2]), bg, rng.uniform(0.3, 0.75))))
    # a few strong paths from input to output
    paths = []
    for _ in range(rng.randint(2, 4)):
        paths.append([rng.randrange(len(col)) for col in nodes])
    strong = set()
    for pth in paths:
        for li in range(nl - 1):
            strong.add((li, pth[li], pth[li + 1]))
    lit_nodes = {(li, pth[li]) for pth in paths for li in range(nl)}

    def link(p, q, col, w):
        dx = (q[0] - p[0]) * 0.5
        return Shape(Path().M(*p).C(p[0] + dx, p[1], q[0] - dx, q[1], *q), stroke=col, width=w, cap="round")
    faint, bright = [], []
    for li, (a, b) in enumerate(zip(nodes, nodes[1:])):
        cl = mix(c1, c2, li / max(1, nl - 2))
        for i, p in enumerate(a):
            for j, q in enumerate(b):
                if (li, i, j) in strong:
                    bright.append((p, q, cl))
                elif rng.random() < 0.85:
                    faint.append(link(p, q, mix(cl, bg, rng.uniform(0.62, 0.85)), lw * rng.uniform(0.7, 1.3)))
    for sh in faint:
        doc.add("Weights", sh)
    for p, q, cl in bright:                            # lit paths glow
        doc.add("Signal", link(p, q, mix(cl, bg, 0.7), lw * 7))
        doc.add("Signal", link(p, q, mix(cl, bg, 0.35), lw * 3.5))
        doc.add("Signal", link(p, q, mix(cl, "#FFFFFF", 0.35), lw * 1.6))
        t = rng.uniform(0.25, 0.75)                    # a pulse on the way
        x_ = (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * (p[0] + (q[0] - p[0]) * 0.5) + 3 * (1 - t) * t * t * (q[0] - (q[0] - p[0]) * 0.5) + t ** 3 * q[0]
        y_ = (1 - t) ** 3 * p[1] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t * t * q[1] + t ** 3 * q[1]
        doc.add("Signal", Shape(circle(x_, y_, lw * 5), fill=mix(cl, bg, 0.5)))
        doc.add("Signal", Shape(circle(x_, y_, lw * 2.6), fill="#FFFFFF"))
    for li, col in enumerate(nodes):
        cl = mix(c1, c2, li / max(1, nl - 1))
        for k, (x, y) in enumerate(col):
            on = (li, k) in lit_nodes
            for g in range(3, 0, -1):
                doc.add("Glow", Shape(circle(x, y, r * (1 + 0.35 * g) * (1.25 if on else 1)), fill=mix(bg, cl, (0.14 if on else 0.07) * (4 - g))))
            doc.add("Neurons", Shape(circle(x, y, r), fill=mix(bg, cl, 0.25) if not on else mix(cl, "#FFFFFF", 0.15),
                                     stroke=mix(cl, "#FFFFFF", 0.2), width=lw * 2.2))
            if on:
                doc.add("Neurons", Shape(circle(x, y, r * 0.42), fill="#FFFFFF"))
            else:
                doc.add("Neurons", Shape(circle(x, y, r * 0.3), fill=mix(cl, bg, 0.3)))
    return doc, _info("neural", "Glowing Neural Network", ["neural network", "nodes", "layers", "deep learning", "connections"],
                      ["data science", "algorithm", "big data", "computing", "technology", "model", "machine learning", "ai"],
                      [c1, c2], bg)


def chip(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal)
    doc = Doc(W, H, bg)
    cx, cy = _focus(W, H)
    s = S(min(W, H) * rng.uniform(0.13, 0.17))
    for sh in circuit_shapes(rng, W, H, mix(c1, bg, 0.75), mix(c2, bg, 0.6), bg):
        doc.add("Circuit", sh)
    lw = s * 0.035
    doc.add("Clear", Shape(rounded_rect(cx - s * 1.9, cy - s * 1.9, s * 3.8, s * 3.8, s * 0.3), fill=bg))
    pins = 8
    for side in range(4):
        for k in range(pins):
            t = -0.8 + 1.6 * k / (pins - 1)
            for dist, L in ((1.15, 0.45),):
                if side == 0:
                    a, b = (cx + t * s, cy - s * dist), (cx + t * s, cy - s * (dist + L))
                elif side == 1:
                    a, b = (cx + t * s, cy + s * dist), (cx + t * s, cy + s * (dist + L))
                elif side == 2:
                    a, b = (cx - s * dist, cy + t * s), (cx - s * (dist + L), cy + t * s)
                else:
                    a, b = (cx + s * dist, cy + t * s), (cx + s * (dist + L), cy + t * s)
                doc.add("Pins", Shape(polygon([a, b], closed=False), stroke=c1, width=lw * 1.6, cap="round"))
                doc.add("Pins", Shape(circle(*b, lw * 2.2), fill=c2))
    doc.add("Chip", Shape(rounded_rect(cx - s, cy - s, 2 * s, 2 * s, s * 0.14), fill=shade(bg, 0.12), stroke=c1, width=lw * 2))
    doc.add("Chip", Shape(rounded_rect(cx - s * 0.7, cy - s * 0.7, s * 1.4, s * 1.4, s * 0.1), stroke=c2, width=lw))
    # glyph in the middle: a small neuron network (no letters)
    pts = [(cx, cy - s * 0.38), (cx - s * 0.36, cy + s * 0.25), (cx + s * 0.36, cy + s * 0.25), (cx, cy + s * 0.05)]
    for p in pts[:3]:
        doc.add("Glyph", Shape(polygon([p, pts[3]], closed=False), stroke=c2, width=lw * 1.4, cap="round"))
    for p in pts:
        doc.add("Glyph", Shape(circle(*p, s * 0.09), fill=c2))
    return doc, _info("chip", "AI Processor Microchip", ["ai chip", "processor", "cpu", "microchip", "semiconductor"],
                      ["hardware", "computing", "electronics", "circuit board", "quantum computing", "innovation"], [c1, c2], bg)


def robot(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.55)
    doc = Doc(W, H, bg)
    cx, cy = _focus(W, H)
    s = S(min(W, H) * rng.uniform(0.2, 0.24))
    cy -= s * 0.25
    body, face = c1, mix(bg, "#000000", 0.35) if luminance(bg) > 0.4 else shade(bg, 0.12)
    eye = c2
    m = min(W, H)
    for _ in range(90):                                      # a faint dot field behind
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Dots", Shape(circle(x, y, m * rng.uniform(0.002, 0.005)), fill=mix(c1, bg, rng.uniform(0.75, 0.9))))
    # chat bubbles round the robot: one with typing dots, others with message lines
    spots = [(-2.6, -1.0, 1), (2.5, -0.6, -1), (-2.3, 1.2, 1), (2.6, 1.4, -1)]
    rng.shuffle(spots)
    for k, (dx, dy, side) in enumerate(spots[:rng.randint(2, 4)]):
        bx, by = cx + dx * s, cy + dy * s
        bw, bh = s * rng.uniform(1.3, 1.7), s * 0.7
        if bx - bw / 2 < m * 0.02 or bx + bw / 2 > W - m * 0.02:
            continue
        bcol = mix(c2, bg, 0.15) if k % 2 == 0 else mix(c1, bg, 0.3)
        tail = polygon([(bx + side * bw * 0.25, by + bh * 0.4), (bx + side * bw * 0.48, by + bh * 0.85), (bx + side * bw * 0.05, by + bh * 0.4)])
        doc.add("Bubbles", Shape(tail, fill=bcol))
        doc.add("Bubbles", Shape(rounded_rect(bx - bw / 2, by - bh / 2, bw, bh, bh * 0.4), fill=bcol))
        ink = bg if luminance(bcol) > 0.45 else "#FFFFFF"
        if k == 0:
            for i in range(3):
                doc.add("Bubbles", Shape(circle(bx + (i - 1) * bw * 0.22, by, bh * 0.11), fill=ink))
        else:
            for i in range(2):
                doc.add("Bubbles", Shape(rounded_rect(bx - bw * 0.36, by - bh * 0.18 + i * bh * 0.3, bw * (0.72 if i == 0 else 0.45), bh * 0.12,
                                                      bh * 0.06), fill=ink))
    if rng.random() < 0.6:   # soft rings behind
        for k in range(3):
            doc.add("Rings", Shape(circle(cx, cy, s * (1.6 + 0.35 * k)), stroke=mix(c1, bg, 0.7 + 0.08 * k), width=s * 0.02))
    doc.add("Antenna", Shape(polygon([(cx, cy - s * 0.95), (cx, cy - s * 1.3)], closed=False), stroke=body, width=s * 0.06, cap="round"))
    doc.add("Antenna", Shape(circle(cx, cy - s * 1.35, s * 0.1), fill=eye))
    for sx in (-1, 1):
        doc.add("Ears", Shape(rounded_rect(cx + sx * s * 1.05 - s * 0.12, cy - s * 0.3, s * 0.24, s * 0.6, s * 0.1), fill=shade(body, -0.2)))
    doc.add("Head", Shape(rounded_rect(cx - s, cy - s * 0.95, 2 * s, s * 1.7, s * 0.45), fill=body))
    doc.add("Face", Shape(rounded_rect(cx - s * 0.78, cy - s * 0.68, s * 1.56, s * 1.0, s * 0.32), fill=face))
    style = rng.choice(["round", "bars", "happy"])
    for sx in (-1, 1):
        ex, ey = cx + sx * s * 0.38, cy - s * 0.2
        if style == "round":
            doc.add("Eyes", Shape(circle(ex, ey, s * 0.15), fill=eye))
            doc.add("Eyes", Shape(circle(ex - s * 0.05, ey - s * 0.05, s * 0.045), fill=mix(eye, "#FFFFFF", 0.6)))
        elif style == "bars":
            doc.add("Eyes", Shape(rounded_rect(ex - s * 0.18, ey - s * 0.06, s * 0.36, s * 0.12, s * 0.06), fill=eye))
        else:
            doc.add("Eyes", Shape(smooth_open([(ex - s * 0.15, ey + s * 0.04), (ex, ey - s * 0.1), (ex + s * 0.15, ey + s * 0.04)]),
                                  stroke=eye, width=s * 0.07, cap="round"))
    doc.add("Mouth", Shape(smooth_open([(cx - s * 0.22, cy + s * 0.08), (cx, cy + s * 0.17), (cx + s * 0.22, cy + s * 0.08)]),
                           stroke=eye, width=s * 0.05, cap="round"))
    doc.add("Neck", Shape(rect(cx - s * 0.25, cy + s * 0.75, s * 0.5, s * 0.2), fill=shade(body, -0.25)))
    wave = rng.choice([-1, 1])
    for sx in (-1, 1):                                       # arms: one waving hello
        x0, y0 = cx + sx * s * 0.85, cy + s * 1.15
        if sx == wave:
            pts = [(x0, y0), (x0 + sx * s * 0.45, y0 - s * 0.2), (x0 + sx * s * 0.55, y0 - s * 0.75)]
        else:
            pts = [(x0, y0), (x0 + sx * s * 0.3, y0 + s * 0.35), (x0 + sx * s * 0.2, y0 + s * 0.75)]
        doc.add("Arms", Shape(smooth_open(pts), stroke=shade(body, -0.2), width=s * 0.18, cap="round"))
        doc.add("Arms", Shape(circle(*pts[-1], s * 0.16), fill=body))
    doc.add("Body", Shape(rounded_rect(cx - s * 0.9, cy + s * 0.95, s * 1.8, s * 1.15, s * 0.35), fill=body))
    doc.add("Body", Shape(rounded_rect(cx - s * 0.55, cy + s * 1.15, s * 1.1, s * 0.6, s * 0.15), fill=face))
    for i in range(3):                                       # a little chest panel
        doc.add("Body", Shape(circle(cx - s * 0.28 + i * s * 0.28, cy + s * 1.32, s * 0.08), fill=[eye, mix(eye, "#FFFFFF", 0.4), c1][i]))
    doc.add("Body", Shape(rounded_rect(cx - s * 0.38, cy + s * 1.52, s * 0.76, s * 0.08, s * 0.04), fill=mix(eye, face, 0.4)))
    return doc, _info("robot", "Friendly Robot Character", ["robot", "chatbot", "android", "robot head", "virtual assistant"],
                      ["chat bot", "automation", "cute robot", "technology", "customer support", "mascot"], [c1, c2], bg)


def hud(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.95)
    doc = Doc(W, H, bg)
    cx, cy = _focus(W, H)
    R = S(min(W, H) * rng.uniform(0.28, 0.36))
    lw = min(W, H) * 0.0022
    for k in range(cells(6, 3, 14)):
        r = R * (0.25 + 0.15 * k)
        segs = rng.randint(1, 5)
        a = rng.uniform(0, math.tau)
        if _A.t() is not None:                        # videos: the rings turn, neighbours in opposite directions
            a += math.tau * _A.t() * (1 if k % 2 == 0 else -1) * max(1, _A.per_loop(14.0 + 4 * k) // (1 + k % 2))
        width = lw * rng.choice([1, 1, 2, 5])
        col = c2 if rng.random() < 0.25 else mix(c1, bg, rng.uniform(0, 0.4))
        for _ in range(segs):
            span = math.tau / segs * rng.uniform(0.3, 0.9)
            pts = [(cx + r * math.cos(a + span * t / 24), cy + r * math.sin(a + span * t / 24)) for t in range(25)]
            doc.add("Rings", Shape(smooth_open(pts), stroke=col, width=width, cap="butt"))
            a += math.tau / segs
        if rng.random() < 0.4:
            for i in range(60):
                b = math.tau * i / 60
                doc.add("Ticks", Shape(polygon([(cx + r * math.cos(b), cy + r * math.sin(b)),
                                                (cx + r * 1.04 * math.cos(b), cy + r * 1.04 * math.sin(b))], closed=False),
                                       stroke=mix(c1, bg, 0.4), width=lw * 0.7, cap="butt"))
    doc.add("Core", Shape(circle(cx, cy, R * 0.16), fill=c2))
    doc.add("Core", Shape(circle(cx, cy, R * 0.1), fill=mix(c2, "#FFFFFF", 0.5)))
    # side panels: bar meters and line graph
    for side in (-1, 1):
        px = cx + side * R * 1.45
        if blocked(px, cy, W, H) or not (0 < px < W):
            continue
        for k in range(6):
            y = cy - R * 0.5 + k * R * 0.2
            L = R * 0.5 * rng.uniform(0.2, 1)
            if _A.t() is not None:                    # the meters rise and fall
                L = R * 0.5 * (0.25 + 0.75 * (0.5 + 0.5 * _A.wave(_A.per_loop(2.5 + k * 0.4), (k * 0.31 + side * 0.17) % 1)))
            x0 = px - R * 0.25
            doc.add("Panels", Shape(rect(x0, y, R * 0.5, R * 0.06), fill=mix(c1, bg, 0.85)))
            doc.add("Panels", Shape(rect(x0, y, L, R * 0.06), fill=c1 if k % 3 else c2))
    return doc, _info("hud", "Futuristic Hologram Interface", ["hud", "hologram", "interface", "sci fi", "user interface"],
                      ["virtual reality", "dashboard", "cyberpunk", "digital", "technology", "screen"], [c1, c2], bg)


GENERATORS = {"brain": brain, "neural": neural, "chip": chip, "robot": robot, "hud": hud}


# The brain style was removed at the user's request (it did not look good).
STYLES.pop("brain", None)
GENERATORS.pop("brain", None)


STYLES["chip_ai"] = "AI processor chip on circuit board (isometric)"


def _chip_ai(rng, W, H, pal):
    from . import neon_iso as _ni           # imported on use, to keep the import order simple
    return _ni.chip_ai(rng, W, H, pal)


GENERATORS["chip_ai"] = _chip_ai

from . import cyber3 as _c3      # noqa: E402  hand-inked concept art with network nodes
STYLES.update(_c3.AI_STYLES)
GENERATORS.update(_c3.AI)

from . import aiflow as _af      # noqa: E402  glowing AI chip spire, AI emblem over charts, money stream, data fan
STYLES.update(_af.STYLES)
GENERATORS.update(_af.GENERATORS)

from . import trend26 as _t26      # noqa: E402  2026 trend picks
STYLES.update(_t26.AI_STYLES)
GENERATORS.update(_t26.AI)

from . import techyear as _ty      # noqa: E402  the coming year loading / on a circuit board, tech news banners
STYLES.update(_ty.STYLES)
GENERATORS.update(_ty.GENERATORS)
STYLES.pop("ink_concept", None), GENERATORS.pop("ink_concept", None)
from . import handart as _hand3d  # noqa: E402  the reference hand
STYLES["hand_ai"] = _hand3d.STYLES["hand_ai"]
GENERATORS["hand_ai"] = _hand3d.hand_ai
