"""Glowing abstract technology backgrounds (dark or gradient, with soft light):
- glow_circuits: bundles of parallel circuit traces bending at 45 degrees and ending in pads, on a gradient with
  big see-through circles, or glowing on a dark backdrop;
- swirl_arcs: hundreds of thin arcs swirling round an empty middle, colour changing round the swirl, bright tips;
- flow_streams: a sweeping stream of dashes, dotted rows and fine lines, fanning out like flowing data;
- dot_helix: a glowing double helix of dots with halos, and fainter helices behind it;
- hud_rings: two big interface dials in the corners (segmented rings, ticks, blocks), glowing streaks, circuit
  lines and a fine grid on a magenta-to-blue gradient;
- particle_mesh: a 3D surface of dots in perspective (rolling waves, a ridge or soft bumps), brighter on the crests;
- dot_torus: a tunnel-like torus made of rings of dots in several colours;
- glow_globe: a glowing globe with continent outlines and circuit lines reaching out to both sides;
- iso_pillars: isometric glowing pillars at different heights carrying a laptop, servers, a chip and people.
Soft light is built from many faint steps, so the files stay plain vector shapes."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, arc, shade, mix, luminance
from .tech import _info

SCHEMES = [  # backdrop, mid glow, and line colours
    ("#05061A", "#1B1F6B", ["#2563EB", "#22D3EE", "#A855F7"]),
    ("#0A0524", "#3B0A6B", ["#EC4899", "#8B5CF6", "#3B82F6"]),
    ("#020B1C", "#0B3A6B", ["#38BDF8", "#2DD4BF", "#60A5FA"]),
    ("#0B0620", "#2A1060", ["#22D3EE", "#F472B6", "#FBBF24"]),
    ("#03101A", "#0E4E5A", ["#2DD4BF", "#A3E635", "#38BDF8"]),
    ("#14051A", "#4C0A3A", ["#F43F5E", "#FB923C", "#F472B6"]),
    ("#040A24", "#14287A", ["#3B82F6", "#22C55E", "#EF4444"]),
]


def _scheme(rng, pal):
    bg0, bg1, cols = rng.choice(SCHEMES)
    if pal.colors and rng.random() < 0.3:
        cs = [c for c in pal.colors if luminance(c) > 0.12][:3]
        if len(cs) >= 2:
            cols = cs + cols[:3 - len(cs)]
            bg1 = mix(shade(cols[0], -0.6), bg0, 0.3)
    return bg0, bg1, list(cols)


def _grad(doc, W, H, c0, c1, ang=0.0, n=48, layer="Backdrop"):
    """A linear gradient from c0 to c1 in n bands, along direction ang (radians, 0 = left to right)."""
    dx, dy = math.cos(ang), math.sin(ang)
    px, py = -dy, dx
    L = abs(W * dx) + abs(H * dy)
    R = W + H
    cx, cy = W / 2, H / 2
    doc.add(layer, Shape(rect(0, 0, W, H), fill=c0))
    for k in range(n):
        t0, t1 = -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n + L / n * 0.5
        if k == n - 1:
            t1 += R
        pts = [(cx + dx * t0 + px * R, cy + dy * t0 + py * R), (cx + dx * t1 + px * R, cy + dy * t1 + py * R),
               (cx + dx * t1 - px * R, cy + dy * t1 - py * R), (cx + dx * t0 - px * R, cy + dy * t0 - py * R)]
        doc.add(layer, Shape(polygon(pts), fill=mix(c0, c1, (k + 0.5) / n)))


def _radial(doc, W, H, cx, cy, c_mid, c_edge, n=40, sq=1.0, layer="Backdrop"):
    """A radial gradient covering the whole frame: c_mid at (cx, cy) fading to c_edge, so there are no edges."""
    R = max(math.hypot(cx - x, (cy - y) / sq) for x in (0, W) for y in (0, H)) * 1.02
    doc.add(layer, Shape(rect(0, 0, W, H), fill=c_edge))
    for k in range(n, 0, -1):
        t = k / n
        doc.add(layer, Shape(ellipse(cx, cy, R * t, R * t * sq), fill=mix(c_mid, c_edge, t ** 0.9)))


def _glow(doc, x, y, rx, ry, col, bg, n=22, strength=1.0, layer="Glow"):
    for k in range(n, 0, -1):
        t = k / n
        doc.add(layer, Shape(ellipse(x, y, rx * t, ry * t), fill=mix(bg, col, strength * (1 - t) ** 1.6 * 0.9 + 0.02)))


def _gline(doc, pts, col, bg, w, layer="Lines", halo=True):
    p = Path()
    p.M(*pts[0])
    for q in pts[1:]:
        p.L(*q)
    if halo:
        doc.add(layer, Shape(p, stroke=mix(bg, col, 0.25), width=w * 5))
        doc.add(layer, Shape(p, stroke=mix(bg, col, 0.55), width=w * 2.4))
    doc.add(layer, Shape(p, stroke=col, width=w))


def _streak(doc, x0, x1, y, col, bg, h, layer="Streaks"):
    """A horizontal light streak: a long thin lens, brighter in the middle."""
    for k, (f, a) in enumerate(((1.0, 0.25), (0.7, 0.5), (0.45, 0.8), (0.2, 1.0))):
        xm, half = (x0 + x1) / 2, (x1 - x0) / 2 * f
        hh = h * (1.6 - k * 0.35)
        doc.add(layer, Shape(Path().M(xm - half, y).C(xm - half * 0.4, y - hh, xm + half * 0.4, y - hh, xm + half, y)
                             .C(xm + half * 0.4, y + hh, xm - half * 0.4, y + hh, xm - half, y).Z(), fill=mix(bg, mix(col, "#FFFFFF", 0.3 * k), a)))


def _sparkles(doc, rng, W, H, cols, bg, n=60, layer="Sparkles"):
    s = min(W, H)
    for _ in range(n):
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.0008, 0.003)
        c = rng.choice(cols)
        doc.add(layer, Shape(circle(x, y, r * 3), fill=mix(bg, c, 0.18)))
        doc.add(layer, Shape(circle(x, y, r), fill=mix(c, "#FFFFFF", 0.5)))


# ======================================================================== circuits
def _trace_bundle(rng, x0, y0, n, gap, length, dirx, diry, bend_at, bend_dir):
    """n parallel traces: start along (dirx, diry), bend 45 degrees towards bend_dir at staggered places."""
    out = []
    for i in range(n):
        ox, oy = -diry * gap * i, dirx * gap * i
        sx, sy = x0 + ox, y0 + oy
        b = bend_at + (n - 1 - i) * gap * 0.42 * bend_dir
        bx, by = sx + dirx * b, sy + diry * b
        d2x, d2y = (dirx - diry * bend_dir) / math.sqrt(2), (diry + dirx * bend_dir) / math.sqrt(2)
        l2 = length * rng.uniform(0.15, 0.4)
        cx, cy = bx + d2x * l2, by + d2y * l2
        l3 = length * rng.uniform(0.05, 0.45)
        ex, ey = cx + dirx * l3, cy + diry * l3
        out.append([(sx, sy), (bx, by), (cx, cy), (ex, ey)])
    return out


def glow_circuits(rng, W, H, pal):
    s = min(W, H)
    mode = rng.choice(["light", "dark", "dark"])
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    if mode == "light":
        c0, c1 = rng.choice([("#22D3C5", "#C084FC"), ("#5EEAD4", "#818CF8"), ("#A7F3D0", "#93C5FD"), ("#FDE68A", "#F9A8D4")])
        _grad(doc, W, H, c0, c1, -math.pi / 2 + rng.uniform(-0.4, 0.4))
        ink = rng.choice(["#0B1020", "#111827", "#1E1B4B"])
        for _ in range(rng.randint(2, 4)):                 # big see-through circles and faint stripes
            r = s * rng.uniform(0.25, 0.5)
            doc.add("Circles", Shape(circle(rng.uniform(0.15, 0.85) * W, rng.uniform(0.2, 0.8) * H, r), fill=mix(mix(c0, c1, 0.5), "#FFFFFF", 0.1)))
        lw = s * 0.004
        bgc = c0
    else:
        _radial(doc, W, H, W * rng.uniform(0.3, 0.7), H * rng.uniform(0.35, 0.65), mix(bg1, cols[0], 0.25), bg0, sq=0.7)
        ink = None
        lw = s * 0.0026
        bgc = bg0
    nb = rng.randint(3, 6)
    for b in range(nb):
        side = rng.choice(["left", "right", "bottom", "top"]) if b else "left"
        n = rng.randint(4, 12)
        gap = s * rng.uniform(0.018, 0.03)
        if side == "left":
            x0, y0, dx, dy = -s * 0.05, H * rng.uniform(0.1, 0.8), 1, 0
        elif side == "right":
            x0, y0, dx, dy = W + s * 0.05, H * rng.uniform(0.1, 0.8), -1, 0
        elif side == "bottom":
            x0, y0, dx, dy = W * rng.uniform(0.05, 0.6), H + s * 0.05, 0, -1
        else:
            x0, y0, dx, dy = W * rng.uniform(0.2, 0.9), -s * 0.05, 0, 1
        bundles = _trace_bundle(rng, x0, y0, n, gap, s * rng.uniform(0.4, 0.8), dx, dy, s * rng.uniform(0.15, 0.4), rng.choice([-1, 1]))
        col = cols[b % len(cols)]
        for pts in bundles:
            c = ink or mix(col, cols[(b + 1) % len(cols)], rng.uniform(0, 0.5))
            if ink:
                doc.add("Traces", Shape(polygon(pts, closed=False), stroke=c, width=lw, join="miter"))
            else:
                _gline(doc, pts, c, bgc, lw, "Traces")
            ex, ey = pts[-1]
            if ink:
                doc.add("Pads", Shape(circle(ex, ey, lw * 3.2), fill=c))
                doc.add("Pads", Shape(circle(ex, ey, lw * 1.6), fill=mix(c, "#FFFFFF", 0.5)))
            else:
                doc.add("Pads", Shape(circle(ex, ey, lw * 4), fill=mix(bgc, c, 0.35)))
                doc.add("Pads", Shape(circle(ex, ey, lw * 2.2), stroke=c, width=lw * 0.9))
                doc.add("Pads", Shape(circle(ex, ey, lw * 1.0), fill="#FFFFFF"))
    if ink:                                            # a couple of solid pads and a square chip pad
        x, y = W * rng.uniform(0.3, 0.6), H * rng.uniform(0.5, 0.8)
        doc.add("Pads", Shape(rect(x - s * 0.02, y - s * 0.02, s * 0.04, s * 0.04), fill=ink))
        doc.add("Pads", Shape(Path().M(x, y).L(x, y + s * 0.06), stroke=ink, width=lw))
        doc.add("Pads", Shape(circle(x, y + s * 0.06, lw * 3), stroke=ink, width=lw))
    else:
        for _ in range(rng.randint(4, 8)):
            y = H * rng.uniform(0.1, 0.9)
            x = W * rng.uniform(0.1, 0.7)
            _streak(doc, x, x + W * rng.uniform(0.15, 0.35), y, rng.choice(cols), bg0, s * 0.004)
        _sparkles(doc, rng, W, H, cols, bg0, 50)
    return doc, _info("glow_circuits", "Abstract Circuit Board Lines Technology Background", ["circuit lines", "pcb traces", "glowing lines",
                      "connection dots"], ["technology", "electronics", "digital", "network", "hardware", "engineering", "futuristic", "data"],
                      cols[:2], bg0)


# ======================================================================== swirl
def swirl_arcs(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    _grad(doc, W, H, bg0, shade(bg1, -0.3), rng.uniform(0, math.tau))
    cx, cy = W * rng.uniform(0.35, 0.6), H * rng.uniform(0.4, 0.6)
    r0 = s * rng.uniform(0.18, 0.3)
    ccw = rng.choice([1, -1])
    base = rng.uniform(0, math.tau)
    n = rng.randint(260, 380)
    for _ in range(n):
        a0 = rng.uniform(0, math.tau)
        span = rng.uniform(0.25, 1.4)
        r = r0 + abs(rng.gauss(0, 1)) * s * 0.35 + (a0 % math.tau) / math.tau * s * 0.1
        t = ((a0 - base) % math.tau) / math.tau
        k = t * len(cols)
        c = mix(cols[int(k) % len(cols)], cols[(int(k) + 1) % len(cols)], k - int(k))
        c = mix(c, bg0, rng.uniform(0, 0.45))
        w = s * rng.uniform(0.0008, 0.0026)
        a1 = a0 + span * ccw
        p = arc(cx, cy, r, min(a0, a1), max(a0, a1))
        doc.add("Arcs", Shape(p, stroke=c, width=w))
        if rng.random() < 0.6:
            tx, ty = cx + r * math.cos(a1), cy + r * math.sin(a1)
            doc.add("Tips", Shape(circle(tx, ty, w * 1.1), fill=mix(c, "#FFFFFF", 0.7)))
    _glow(doc, cx, cy, r0 * 1.2, r0 * 1.2, mix(bg0, cols[0], 0.2), bg0, n=10, strength=0.3)
    return doc, _info("swirl_arcs", "Abstract Swirling Glowing Arc Lines Background", ["swirl", "arc lines", "glowing lines", "vortex"],
                      ["abstract", "technology", "speed", "motion", "energy", "futuristic", "digital", "dynamic"], cols[:3], bg0)


# ======================================================================== flow streams
def flow_streams(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    _radial(doc, W, H, W * rng.uniform(0.55, 0.85), H * rng.uniform(0.25, 0.5), mix(bg1, cols[0], 0.2), bg0, sq=0.75)
    flip = rng.random() < 0.5
    amp = H * rng.uniform(0.15, 0.3)
    ph = rng.uniform(0, math.tau)
    freq = rng.uniform(0.8, 1.6)
    yc = H * rng.uniform(0.4, 0.6)
    spread0, spread1 = H * rng.uniform(0.04, 0.1), H * rng.uniform(0.5, 0.9)

    def F(x, f):
        t = x / W
        sp = spread0 + (spread1 - spread0) * max(0.0, min(1.0, t if not flip else 1 - t)) ** 1.4
        return yc + amp * math.sin(t * math.pi * freq + ph) + (f - 0.5) * sp + amp * 0.3 * math.sin(t * 5 + f * 3)

    nl = rng.randint(70, 110)
    for i in range(nl):
        f = rng.random()
        c = rng.choice(cols) if rng.random() < 0.8 else mix(cols[0], "#FFFFFF", 0.4)
        c = mix(c, bg0, rng.uniform(0, 0.4))
        w = s * rng.uniform(0.0012, 0.004)
        kind = rng.random()
        x = rng.uniform(-0.1, 0.3) * W
        xend = rng.uniform(0.6, 1.1) * W
        if kind < 0.2:                                       # a dotted row
            step = s * rng.uniform(0.008, 0.014)
            while x < xend:
                doc.add("Dots", Shape(circle(x, F(x, f), w * 0.8), fill=c))
                x += step
            continue
        while x < xend:                                      # dashes of different lengths
            L = s * rng.uniform(0.02, 0.18)
            pts = [(x + L * k / 8, F(x + L * k / 8, f)) for k in range(9)]
            doc.add("Streams", Shape(smooth_open(pts), stroke=c, width=w))
            if rng.random() < 0.3:
                doc.add("Streams", Shape(circle(*pts[-1], w * 0.9), fill=mix(c, "#FFFFFF", 0.6)))
            x += L + s * rng.uniform(0.004, 0.06)
    _sparkles(doc, rng, W, H, cols, bg0, 40)
    return doc, _info("flow_streams", "Abstract Digital Data Flow Lines Background", ["data flow", "light streams", "dashed lines", "dotted lines"],
                      ["big data", "technology", "digital", "network", "speed", "futuristic", "information", "science"], cols[:3], bg0)


# ======================================================================== helix
def dot_helix(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    _grad(doc, W, H, bg0, bg1, rng.uniform(0, math.tau), n=36)
    # faint grid
    g = s * 0.06
    gc = mix(bg0, cols[0], 0.08)
    for k in range(int(W / g) + 1):
        doc.add("Grid", Shape(Path().M(k * g, 0).L(k * g, H), stroke=gc, width=s * 0.0006))
    for k in range(int(H / g) + 1):
        doc.add("Grid", Shape(Path().M(0, k * g).L(W, k * g), stroke=gc, width=s * 0.0006))

    def helix(cx_fn, amp, turns, n, rdot, dim, c0, c1):
        dots = []
        for strand in (0, 1):
            for i in range(n):
                t = i / (n - 1)
                a = t * turns * math.tau + strand * math.pi
                x, y = cx_fn(t)
                depth = math.cos(a)
                dots.append((depth, x + amp * math.sin(a) * 0.15, y + amp * math.sin(a), t))
        dots.sort()
        for depth, x, y, t in dots:
            c = mix(c0, c1, t)
            k = (depth + 1) / 2
            r = rdot * (0.3 + 0.9 * k)
            cc = mix(mix(bg0, bg1, 0.4), mix(c, "#FFFFFF", 0.3 * k ** 4 * (1 - dim)), (0.3 + 0.7 * k) * (1 - dim * 0.75))
            if k > 0.6 and not dim:
                doc.add("Helix", Shape(circle(x, y, r * 2.6), fill=mix(bg0, c, 0.18)))
            doc.add("Helix", Shape(circle(x, y, r), fill=cc))

    for _ in range(rng.randint(1, 3)):              # faint helices behind
        x0, y0 = rng.uniform(-0.1, 0.5) * W, rng.uniform(0.1, 0.9) * H
        ang = rng.uniform(-0.5, 0.5)
        L = W * rng.uniform(0.5, 0.9)
        helix(lambda t, x0=x0, y0=y0, ang=ang, L=L: (x0 + math.cos(ang) * L * t, y0 + math.sin(ang) * L * t), s * 0.08, rng.uniform(2, 4), 120,
              s * 0.0028, 0.8, cols[1], cols[2])
    side = rng.random() < 0.5
    x0 = W * (0.55 if side else 0.05)
    L = W * (0.5 if side else 0.9)
    y0 = H * rng.uniform(0.3, 0.7)
    wav = H * rng.uniform(0.08, 0.2)
    vertical = side and rng.random() < 0.5
    if vertical:
        fn = lambda t: (W * 0.72 + wav * math.sin(t * math.pi * 2), -H * 0.05 + t * H * 1.1)     # noqa: E731
    else:
        fn = lambda t: (x0 + L * t, y0 + wav * math.sin(t * math.pi * 1.6))                       # noqa: E731
    helix(fn, s * rng.uniform(0.1, 0.16), rng.uniform(2.5, 4.5), 190, s * 0.006, 0.0, cols[0], cols[2 if len(cols) > 2 else 1])
    _sparkles(doc, rng, W, H, cols, bg0, 30)
    return doc, _info("dot_helix", "Abstract Glowing DNA Double Helix of Dots Background", ["dna helix", "double helix", "dots", "molecule"],
                      ["science", "biotechnology", "genetics", "medicine", "research", "nanotechnology", "microbiology", "technology"], cols[:3], bg0)


# ======================================================================== hud rings
def _dial(doc, rng, cx, cy, R, c, bg, s):
    rings = [(1.0, 0.012), (0.93, 0.004), (0.8, 0.03), (0.68, 0.006), (0.58, 0.014)]
    for f, w in rings:
        a0 = rng.uniform(0, math.tau)
        span = rng.uniform(1.5, math.tau - 0.4)
        cc = mix(c, "#FFFFFF", rng.uniform(0, 0.4))
        doc.add("Dial", Shape(arc(cx, cy, R * f, a0, a0 + span), stroke=mix(bg, cc, 0.35), width=R * w * 3))
        doc.add("Dial", Shape(arc(cx, cy, R * f, a0, a0 + span), stroke=cc, width=R * w))
    # tick ring
    rt = R * rng.choice([0.72, 0.86])
    n = 90
    a0 = rng.uniform(0, math.tau)
    for k in range(n):
        if k % 3 == 2 or rng.random() < 0.1:
            continue
        a = a0 + k / n * math.tau * 0.7
        doc.add("Dial", Shape(Path().M(cx + rt * math.cos(a), cy + rt * math.sin(a)).L(cx + (rt + R * 0.05) * math.cos(a), cy + (rt + R * 0.05) * math.sin(a)),
                              stroke=mix(c, bg, 0.2), width=R * 0.012, cap="butt"))
    # blocks
    for k in range(rng.randint(3, 6)):
        a = rng.uniform(0, math.tau)
        sp = rng.uniform(0.08, 0.3)
        r1, r2 = R * rng.uniform(1.05, 1.25), R * rng.uniform(1.3, 1.5)
        pts = [(cx + r1 * math.cos(a + sp * i / 8), cy + r1 * math.sin(a + sp * i / 8)) for i in range(9)] + \
              [(cx + r2 * math.cos(a + sp * (8 - i) / 8), cy + r2 * math.sin(a + sp * (8 - i) / 8)) for i in range(9)]
        doc.add("Dial", Shape(polygon(pts), fill=mix(bg, c, rng.uniform(0.3, 0.7))))
    for k in range(rng.randint(2, 4)):
        a = rng.uniform(0, math.tau)
        rr = R * rng.uniform(1.08, 1.4)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        doc.add("Dial", Shape(rect(x - R * 0.03, y - R * 0.02, R * 0.06, R * 0.04), stroke=mix(c, "#FFFFFF", 0.3), width=R * 0.005))
    doc.add("Dial", Shape(arc(cx, cy, R * 1.7, 0, math.tau), stroke=mix(bg, c, 0.3), width=R * 0.004))


def hud_rings(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    ca, cb = rng.choice([("#D946EF", "#22D3EE"), ("#EC4899", "#38BDF8"), ("#A855F7", "#2DD4BF"), ("#F97316", "#3B82F6")])
    if rng.random() < 0.3:
        ca, cb = cols[0], cols[1]
    left, right = shade(ca, -0.55), shade(cb, -0.5)
    doc = Doc(W, H, left)
    _grad(doc, W, H, mix(left, "#3B0764", 0.3), mix(right, "#1E3A8A", 0.3), rng.uniform(-0.5, -0.2))
    g = s * 0.05
    for k in range(int(W / g) + 1):
        doc.add("Grid", Shape(Path().M(k * g, 0).L(k * g, H), stroke=mix(right, "#FFFFFF", 0.05), width=s * 0.0008))
    for k in range(int(H / g) + 1):
        doc.add("Grid", Shape(Path().M(0, k * g).L(W, k * g), stroke=mix(right, "#FFFFFF", 0.05), width=s * 0.0008))
    _dial(doc, rng, W * rng.uniform(0.82, 0.95), H * rng.uniform(0.05, 0.25), s * rng.uniform(0.35, 0.5), cb, right, s)
    _dial(doc, rng, W * rng.uniform(0.02, 0.15), H * rng.uniform(0.8, 1.0), s * rng.uniform(0.3, 0.45), ca, left, s)
    for k in range(rng.randint(8, 13)):                  # circuit lines with streaks
        top = k % 2 == 0
        c = cb if top else ca
        y = H * (rng.uniform(0.05, 0.45) if top else rng.uniform(0.6, 0.95))
        x0 = W * rng.uniform(0.15, 0.45)
        x1 = x0 + W * rng.uniform(0.15, 0.4)
        pts = [(x0, y), (x1, y)]
        if rng.random() < 0.5:
            d = s * rng.uniform(0.05, 0.12) * rng.choice([-1, 1])
            pts += [(x1 + abs(d), y + d), (x1 + abs(d) + W * 0.15, y + d)]
        doc.add("Lines", Shape(polygon(pts, closed=False), stroke=mix(c, "#FFFFFF", 0.2), width=s * 0.0016))
        for (px, py) in (pts[0], pts[-1]):
            doc.add("Lines", Shape(circle(px, py, s * 0.005), stroke=mix(c, "#FFFFFF", 0.3), width=s * 0.0015))
        if rng.random() < 0.7:
            xm = rng.uniform(pts[0][0], pts[1][0])
            _streak(doc, xm - W * 0.08, xm + W * 0.08, y, c, mix(left, right, 0.5), s * 0.004)
    _sparkles(doc, rng, W, H, [ca, cb, "#FFFFFF"], mix(left, right, 0.5), 70)
    return doc, _info("hud_rings", "Abstract HUD Technology Background with Glowing Circles", ["hud interface", "circles", "circuit lines",
                      "light streaks", "grid"], ["technology", "futuristic", "sci-fi", "digital", "cyber", "interface", "innovation", "data"], [ca, cb], left)


# ======================================================================== particle mesh
def particle_mesh(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    _grad(doc, W, H, bg0, shade(bg1, -0.2), math.pi / 2, n=30)
    kind = rng.choice(["waves", "ridge", "bumps"])
    c0, c1 = cols[0], cols[1]
    nx, nz = (190, 64) if kind != "bumps" else (160, 72)
    ph = [rng.uniform(0, math.tau) for _ in range(4)]
    cam_h = rng.uniform(1.2, 2.0)
    horizon = H * rng.uniform(0.25, 0.45)
    f = W * 0.6
    bumps = [(rng.uniform(-2, 2), rng.uniform(2, 6), rng.uniform(0.6, 1.2)) for _ in range(6)]

    def height(x, z):
        if kind == "waves":
            return 0.45 * math.sin(x * 1.1 + ph[0] + z * 0.4) + 0.3 * math.sin(x * 0.5 - z * 0.9 + ph[1]) + 0.15 * math.sin(x * 2.3 + ph[2])
        if kind == "ridge":
            return 0.9 * math.exp(-((z - 3.5 - 0.8 * math.sin(x * 0.6 + ph[0])) ** 2) * 1.5) + 0.12 * math.sin(x * 3 + z * 2 + ph[1])
        return sum(h * math.exp(-((x - bx) ** 2 + (z - bz) ** 2) / 0.6) for bx, bz, h in bumps) - 0.3

    pts = []
    for j in range(nz):
        z = 1.2 + 6.5 * j / (nz - 1)
        for i in range(nx):
            x = -6.5 + 13 * i / (nx - 1)                  # wide enough to reach both edges far away too
            y = height(x, z)
            sx = W / 2 + x * f / z
            sy = horizon + (cam_h - y) * f / z
            if -20 < sx < W + 20 and -20 < sy < H + 20:
                pts.append((z, sx, sy, y, x))
    pts.sort(reverse=True)
    lo = min(p[3] for p in pts)
    hi = max(p[3] for p in pts)
    for z, sx, sy, y, x in pts:
        t = (y - lo) / (hi - lo + 1e-9)
        c = mix(c0, c1, (x + 6.5) / 13)
        c = mix(mix(bg0, c, 0.62 + 0.38 * t), "#FFFFFF", 0.45 * t ** 3)          # brighter, so the mesh reads
        r = s * 0.0042 * (1.8 / z) ** 0.9 * (0.7 + 0.5 * t)
        doc.add("Particles", Shape(circle(sx, sy, r), fill=mix(c, bg0, min(0.5, (z - 1.2) / 12))))
    return doc, _info("particle_mesh", "Abstract Particle Wave Mesh Background", ["particles", "dot mesh", "3d wave", "dots"],
                      ["big data", "technology", "digital", "science", "futuristic", "network", "sound wave", "abstract"], [c0, c1], bg0)


# ======================================================================== torus
def dot_torus(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    _grad(doc, W, H, bg0, bg1, rng.uniform(0, math.tau), n=30)
    R, r = 1.0, rng.uniform(0.35, 0.55)
    tilt = rng.uniform(0.9, 1.3)
    yaw = rng.uniform(-0.6, 0.6)
    cxs, cys = W * rng.uniform(0.55, 0.7), H * rng.uniform(0.45, 0.6)
    f = s * rng.uniform(0.9, 1.3)
    camd = 3.2
    pts = []
    nphi, nth = 30, 170
    for k in range(nphi):
        phi = math.tau * k / nphi
        for i in range(nth):
            th = math.tau * i / nth + k * 0.05
            x = (R + r * math.cos(phi)) * math.cos(th)
            y = (R + r * math.cos(phi)) * math.sin(th)
            z = r * math.sin(phi)
            x, y = x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw)
            y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
            d = camd + y
            pts.append((d, cxs + x * f / d, cys - z * f / d, k))
    pts.sort(reverse=True)
    for d, x, y, k in pts:
        c = cols[k % len(cols)] if rng.random() < 0.97 else "#FFFFFF"
        near = max(0.0, min(1.0, (camd + 1.6 - d) / 3.2))
        c = mix(mix(bg0, c, 0.25 + 0.75 * near), "#FFFFFF", 0.25 * near ** 3)
        doc.add("Torus", Shape(circle(x, y, s * 0.0028 * (camd / d) ** 1.5), fill=c))
    return doc, _info("dot_torus", "Abstract Glowing Particle Torus Tunnel Background", ["torus", "particles", "dot rings", "tunnel"],
                      ["digital transformation", "technology", "futuristic", "science", "data", "abstract", "innovation", "cyber"], cols[:3], bg0)


def _dot_cloud(doc, rng, W, H, pts3, cols, bg0, cxs, cys, f, camd, size=0.0028):
    """Particles (x, y, z, colour index) seen from a camera at distance camd: far ones small and faded into the
    background, near ones big and bright, drawn far to near."""
    s = min(W, H)
    pts = []
    for x, y, z, k in pts3:
        d = camd + y
        if d > 0.2:
            pts.append((d, cxs + x * f / d, cys - z * f / d, k))
    pts.sort(reverse=True)
    for d, x, y, k in pts:
        if not (-s * 0.05 < x < W + s * 0.05 and -s * 0.05 < y < H + s * 0.05):
            continue
        c = cols[k % len(cols)] if rng.random() < 0.97 else "#FFFFFF"
        near = max(0.0, min(1.0, (camd + 1.6 - d) / 3.2))
        c = mix(mix(bg0, c, 0.25 + 0.75 * near), "#FFFFFF", 0.25 * near ** 3)
        doc.add("Particles", Shape(circle(x, y, s * size * (camd / d) ** 1.5), fill=c))


def _turn(x, y, z, yaw, tilt):
    x, y = x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw)
    y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
    return x, y, z


def dot_sphere(rng, W, H, pal):
    """A sphere of particles in latitude rings, each ring its own colour, with a ring of particles orbiting it."""
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    _grad(doc, W, H, bg0, bg1, rng.uniform(0, math.tau), n=30)
    yaw, tilt = rng.uniform(0, math.tau), rng.uniform(0.3, 0.8)
    pts = []
    nlat = 34
    for k in range(1, nlat):
        lat = math.pi * k / nlat - math.pi / 2
        n = int(180 * math.cos(lat)) + 6
        for i in range(n):
            lon = math.tau * i / n + k * 0.1
            pts.append(_turn(math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat), yaw, tilt) + (k // 4,))
    if rng.random() < 0.7:                                  # an orbit ring of particles round the sphere
        ring_tilt = rng.uniform(0.25, 0.5)
        for i in range(360):
            a = math.tau * i / 360
            rr = 1.55 + rng.uniform(-0.04, 0.04)
            pts.append(_turn(rr * math.cos(a), rr * math.sin(a), rng.uniform(-0.02, 0.02), yaw * 0.3, ring_tilt) + (i % len(cols),))
    cxs, cys = W * rng.choice([0.5, 0.62, 0.38]), H * 0.5
    _dot_cloud(doc, rng, W, H, pts, cols, bg0, cxs, cys, s * 1.3, 3.6)
    return doc, _info("dot_sphere", "Abstract Glowing Particle Sphere Background", ["particle sphere", "dot globe", "particles", "orbit ring"],
                      ["digital world", "technology", "futuristic", "global network", "data", "abstract", "innovation", "big data"],
                      cols[:3], bg0)


def dot_wave(rng, W, H, pal):
    """A flowing sheet of particles, like a ribbon of data waving across the frame, near edge big and far edge faint."""
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    _grad(doc, W, H, bg0, bg1, rng.uniform(0, math.tau), n=30)
    a1, a2, p1, p2 = rng.uniform(0.6, 1.2), rng.uniform(1.2, 2.2), rng.uniform(0, 6), rng.uniform(0, 6)
    pts = []
    nu, nv = 150, 26
    for j in range(nv):
        v = -1.4 + 2.8 * j / (nv - 1)
        for i in range(nu):
            u = -3.2 + 6.4 * i / (nu - 1)
            z = 0.42 * math.sin(u * a1 + p1 + v * 0.8) + 0.22 * math.sin(u * a2 + p2 - v * 1.3)
            pts.append(_turn(u, v, z, rng.uniform(-0.002, 0.002), 0.25) + (j // 5,))
    _dot_cloud(doc, rng, W, H, pts, cols, bg0, W * 0.5, H * rng.uniform(0.5, 0.6), s * 1.05, 3.2, size=0.0024)
    return doc, _info("dot_wave", "Abstract Flowing Particle Wave Background", ["particle wave", "dot wave", "flowing particles", "data stream"],
                      ["technology", "futuristic", "big data", "digital", "abstract", "sound wave", "innovation", "network"], cols[:3], bg0)


def dot_vortex(rng, W, H, pal):
    """A spiral galaxy / vortex of particles: arms of dots winding into a bright core."""
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    _grad(doc, W, H, bg0, bg1, rng.uniform(0, math.tau), n=30)
    arms = rng.choice([2, 3, 4])
    wind = rng.uniform(2.2, 3.4)
    yaw, tilt = rng.uniform(0, math.tau), rng.uniform(0.9, 1.25)
    pts = []
    for a in range(arms):
        for i in range(1400):
            t = (i / 1400) ** 0.8
            r = 0.08 + 1.6 * t
            ang = a * math.tau / arms + wind * math.log(1 + 3 * t) * 2 + rng.gauss(0, 0.12 * (1 - t * 0.5))
            rr = r + rng.gauss(0, 0.05)
            pts.append(_turn(rr * math.cos(ang), rr * math.sin(ang), rng.gauss(0, 0.03), yaw, tilt) + (int(t * 6),))
    for i in range(500):                                    # a dense core
        r = abs(rng.gauss(0, 0.18))
        ang = rng.uniform(0, math.tau)
        pts.append(_turn(r * math.cos(ang), r * math.sin(ang), rng.gauss(0, 0.05), yaw, tilt) + (0,))
    _dot_cloud(doc, rng, W, H, pts, cols, bg0, W * rng.choice([0.5, 0.6, 0.4]), H * 0.5, s * 1.3, 3.4, size=0.0026)
    return doc, _info("dot_vortex", "Abstract Glowing Particle Vortex Background", ["particle vortex", "spiral galaxy", "dot spiral", "particles"],
                      ["technology", "futuristic", "space", "galaxy", "abstract", "energy", "data", "cosmic"], cols[:3], bg0)


# ======================================================================== globe
def glow_globe(rng, W, H, pal):
    from .worldshapes import countries
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    cx, cy, R = W * 0.5, H * rng.uniform(0.5, 0.56), s * rng.uniform(0.34, 0.4)
    gc = cols[1]
    warm = rng.choice(["#FB923C", "#F472B6", "#FBBF24", cols[2]])
    _radial(doc, W, H, cx, cy, mix(bg1, gc, 0.3), bg0, sq=0.8)
    doc.add("Globe", Shape(circle(cx, cy, R), fill=mix(bg0, gc, 0.12)))
    for k in range(10):
        doc.add("Globe", Shape(circle(cx, cy - R * 0.02 * k, R * (1 - 0.06 * k)), fill=mix(bg0, gc, 0.12 + 0.02 * k)))
    lon0 = math.radians(rng.choice([-60, -20, 10, 80, 110]))
    lat0 = math.radians(rng.uniform(5, 25))

    def proj(lon, lat):
        lon, lat = math.radians(lon) - lon0, math.radians(lat)
        x = math.cos(lat) * math.sin(lon)
        y = math.cos(lat0) * math.sin(lat) - math.sin(lat0) * math.cos(lat) * math.cos(lon)
        zz = math.sin(lat0) * math.sin(lat) + math.cos(lat0) * math.cos(lat) * math.cos(lon)
        return cx + x * R, cy - y * R, zz

    lc = mix(gc, "#FFFFFF", 0.4)
    landf = mix(bg0, gc, 0.42)
    for _iso, _c, _n, rings in countries():
        for ring in rings:
            pp = [proj(lon, lat) for lon, lat in ring]
            if pp and all(z_ > 0.02 for _x, _y, z_ in pp):     # fully on this side of the globe: filled land
                doc.add("Lands", Shape(polygon([(x_, y_) for x_, y_, _z in pp]), fill=landf))
            run = []
            for lon, lat in ring + ring[:1]:
                x, y, zz = proj(lon, lat)
                if zz > 0.02:
                    run.append((x, y))
                else:
                    if len(run) > 1:
                        doc.add("Lands", Shape(polygon(run, closed=False), stroke=lc, width=s * 0.0012))
                    run = []
            if len(run) > 1:
                doc.add("Lands", Shape(polygon(run, closed=False), stroke=lc, width=s * 0.0012))
    for k, (w, a) in enumerate(((0.03, 0.15), (0.014, 0.35), (0.006, 0.8), (0.0025, 1.0))):
        doc.add("Rim", Shape(circle(cx, cy, R), stroke=mix(bg0, mix(gc, "#FFFFFF", 0.3 * k), a), width=s * w))
    for k in range(14):                                 # warm light catching the top of the rim
        f = k / 14
        a0, a1 = -math.pi / 2 - 0.9 * (1 - f), -math.pi / 2 + 0.9 * (1 - f)
        doc.add("Rim", Shape(arc(cx, cy, R, a0, a1), stroke=mix(gc, warm, 0.3 + 0.7 * f), width=s * 0.0025 * (1 + f * 1.5)))
    for side in (-1, 1):                                # circuit lines to both sides
        for k in range(rng.randint(7, 11)):
            y = cy + R * rng.uniform(-0.9, 0.9)
            xa = cx + side * math.sqrt(max(0.0, R * R - (y - cy) ** 2)) * rng.uniform(1.05, 1.3)
            xb = xa + side * W * rng.uniform(0.05, 0.15)
            d = s * rng.uniform(-0.08, 0.08)
            xc = xb + side * abs(d)
            xe = xc + side * W * rng.uniform(0.05, 0.25)
            pts = [(xa, y), (xb, y), (xc, y + d), (xe, y + d)]
            t = (y - (cy - R)) / (2 * R)
            c = mix(cols[2] if side < 0 else warm, cols[0], t)
            doc.add("Lines", Shape(polygon(pts, closed=False), stroke=mix(bg0, c, 0.4), width=s * 0.004))
            doc.add("Lines", Shape(polygon(pts, closed=False), stroke=c, width=s * 0.0014))
            doc.add("Lines", Shape(circle(*pts[-1], s * 0.0035), fill="#FFFFFF"))
    _sparkles(doc, rng, W, H, cols, bg0, 40)
    return doc, _info("glow_globe", "Glowing Digital Globe with Global Network Connection Lines", ["globe", "world map", "circuit lines",
                      "glow"], ["global network", "technology", "connection", "internet", "worldwide", "communication", "business", "digital"],
                      [gc, warm], bg0)


# ======================================================================== isometric pillars
def _person(sc, u, v, z, shirt, skin, pants="#1F2937", sit=False):
    """A simple isometric person facing the viewer's left (+v): legs, body, arms, head."""
    if sit:
        it = sc.box(u - 0.14, v - 0.1, z, 0.28, 0.5, 0.12, pants, "People")
        sc.box(u - 0.14, v - 0.1, z + 0.12, 0.28, 0.2, 0.42, shirt, "People", it=it)
    else:
        it = sc.box(u - 0.13, v - 0.08, z, 0.1, 0.16, 0.45, pants, "People")
        sc.box(u + 0.03, v - 0.08, z, 0.1, 0.16, 0.45, pants, "People", it=it)
        sc.box(u - 0.15, v - 0.1, z + 0.45, 0.3, 0.2, 0.45, shirt, "People", it=it)
    zt = z + (0.54 if sit else 0.9)
    sc.box(u - 0.05, v - 0.05, zt, 0.1, 0.1, 0.05, skin, "People", it=it)
    sc.cyl(u, v, zt + 0.05, 0.1, 0.18, skin, "People", it=it)
    sc.cyl(u, v - 0.01, zt + 0.17, 0.105, 0.08, "#1F1A17", "People", top="#2B2420", it=it)
    return it


def _iso_laptop(sc, u, v, z, w, d, body, screen, lines, rng):
    from .iso import P
    it = sc.box(u, v, z, w, d, 0.06, body, "Objects", top=shade(body, 0.15))
    for i in range(4):
        for j in range(8):
            a0 = u + 0.08 + j * (w - 0.16) / 8
            b0 = v + 0.08 + i * (d * 0.6) / 4
            sc.on_top(it, z + 0.061, a0, b0, a0 + (w - 0.16) / 8 * 0.75, b0 + d * 0.6 / 4 * 0.7, shade(body, -0.25), "Objects")
    h = w * 0.62
    pts = [P(u, v, z + 0.06), P(u + w, v, z + 0.06), P(u + w, v - h * 0.25, z + 0.06 + h), P(u, v - h * 0.25, z + 0.06 + h)]
    it.add("Objects", Shape(polygon(pts), fill=shade(body, -0.2)))
    q = [P(u + 0.06, v - 0.01, z + 0.12), P(u + w - 0.06, v - 0.01, z + 0.12), P(u + w - 0.06, v - h * 0.24, z + h), P(u + 0.06, v - h * 0.24, z + h)]
    it.add("Objects", Shape(polygon(q), fill=screen))
    for k in range(6):
        f = 0.18 + k * 0.12
        x0 = q[0][0] + (q[3][0] - q[0][0]) * f
        y0 = q[0][1] + (q[3][1] - q[0][1]) * f
        L = rng.uniform(0.25, 0.75)
        x1 = x0 + (q[1][0] - q[0][0]) * L
        y1 = y0 + (q[1][1] - q[0][1]) * L
        it.add("Objects", Shape(Path().M(x0, y0).L(x1, y1), stroke=lines, width=0.035))
    return it


def iso_pillars(rng, W, H, pal):
    from .iso import Scene, _frame
    bg0 = rng.choice(["#041B33", "#05203A", "#071A3D", "#0A1640"])
    c = rng.choice(["#1BA3D6", "#1E88E5", "#26C6DA", "#5C6BC0", "#14B8A6", "#0EA5E9"])
    if pal.colors and rng.random() < 0.15:
        c = max(pal.colors, key=lambda q: -abs(luminance(q) - 0.4))
    doc, box = _frame(W, H, bg0)
    _radial(doc, W, H, W * 0.35, H * 0.35, mix(bg0, c, 0.35), shade(bg0, -0.25), sq=0.8)
    sc = Scene()
    grid = [(i, j) for i in range(5) for j in range(4)]
    rng.shuffle(grid)
    cells = grid[:rng.randint(10, 13)]
    tops = []
    for (i, j) in cells:
        h = rng.choice([0.0, 0.8, 1.6, 2.4, 3.2])
        u, v = i * 2.6, j * 2.6
        w = rng.choice([1.8, 2.0, 2.2])
        it = sc.box(u, v, -3.0, w, w, 3.0 + h, c, "Pillars", top=mix(c, "#FFFFFF", 0.3), left=shade(c, -0.12), right=shade(c, -0.38))
        for k in range(8):                                 # light falling off down the faces
            z0, z1 = h - 0.12 * (k + 1), h - 0.12 * k
            sc.on_left(it, v + w, u, z0, u + w, z1, mix(shade(c, -0.12), "#FFFFFF", 0.22 * (1 - k / 8)), "Pillars")
            sc.on_right(it, u + w, v, z0, v + w, z1, mix(shade(c, -0.38), "#FFFFFF", 0.18 * (1 - k / 8)), "Pillars")
        tops.append((u, v, w, h, it))
    tops.sort(key=lambda t: -t[3])
    dark = shade(c, -0.7)
    skins = ["#F1C27D", "#C68642", "#8D5524", "#FFDBAC", "#E0AC69"]
    shirts = ["#0F172A", "#1E293B", "#334155", "#E2E8F0", shade(c, -0.5)]
    kinds = ["laptop", "servers", "worker", "person", "chip", "worker"]
    rng.shuffle(kinds)
    for n, (u, v, w, h, it) in enumerate(tops):
        kind = kinds[n] if n < len(kinds) and n < len(tops) - 3 else "glow"
        m = w * 0.18
        if kind == "glow":
            sc.on_top(it, h + 0.001, u + m, v + m, u + w - m, v + w - m, mix(c, "#FFFFFF", 0.7), "Pillars")
            sc.on_top(it, h + 0.002, u + m * 1.7, v + m * 1.7, u + w - m * 1.7, v + w - m * 1.7, "#FFFFFF", "Pillars")
        elif kind == "laptop":
            _iso_laptop(sc, u + w * 0.15, v + w * 0.45, h, w * 0.7, w * 0.45, dark, mix(c, "#000000", 0.45), mix(c, "#FFFFFF", 0.4), rng)
        elif kind == "servers":
            for k in range(2):
                r_ = sc.box(u + 0.25 + k * 0.8, v + 0.4, h, 0.6, 0.7, 1.6, dark, "Objects", top=shade(c, -0.35))
                for q in range(7):
                    sc.on_left(r_, v + 1.1, u + 0.31 + k * 0.8, h + 0.15 + q * 0.2, u + 0.79 + k * 0.8, h + 0.24 + q * 0.2, mix(c, "#FFFFFF", 0.25 if q % 2 else 0.0))
        elif kind == "chip":
            for q in range(3):
                z = h + 0.5 + q * 0.18
                sc.box(u + w * 0.28, v + w * 0.28, z, w * 0.44, w * 0.44, 0.08, mix(c, "#FFFFFF", 0.2 + 0.15 * q), "Objects",
                       top=mix(c, "#FFFFFF", 0.4 + 0.15 * q))
        elif kind == "worker":
            _iso_laptop(sc, u + w * 0.45, v + w * 0.2, h, w * 0.45, w * 0.32, dark, mix(c, "#000000", 0.45), mix(c, "#FFFFFF", 0.4), rng)
            _person(sc, u + w * 0.6, v + w * 0.72, h, rng.choice(shirts), rng.choice(skins), sit=True)
        else:
            _person(sc, u + w / 2, v + w / 2, h, rng.choice(shirts), rng.choice(skins))
    sc.render(doc, box, fill=1.18)
    return doc, _info("iso_pillars", "Isometric Technology Concept with Glowing Pillars and Devices", ["isometric pillars", "laptop", "servers",
                      "people working", "glow"], ["technology", "data center", "teamwork", "digital", "cloud computing", "network", "business",
                      "futuristic"], [c], bg0)


def iso_growth(rng, W, H, pal):
    """Isometric glowing pillars rising like a bar chart, coin stacks and chips on their tops, and a person with a flag
    standing on the tallest one: business growth in the glowing pillars look."""
    from .iso import Scene, _frame
    bg0 = rng.choice(["#041B33", "#05203A", "#071A3D", "#0A1640", "#0B132B"])
    c = rng.choice(["#1BA3D6", "#1E88E5", "#26C6DA", "#5C6BC0", "#14B8A6", "#0EA5E9", "#7C3AED"])
    gold = "#F5B82E"
    doc, box = _frame(W, H, bg0)
    _radial(doc, W, H, W * 0.6, H * 0.35, mix(bg0, c, 0.35), shade(bg0, -0.25), sq=0.8)
    sc = Scene()
    n = rng.choice([5, 6, 7])
    rows = rng.choice([1, 2])
    tops = []
    for r_ in range(rows):
        for i in range(n):
            h = 0.3 + (1.9 * i) * (1 - 0.3 * r_) + rng.uniform(-0.1, 0.1)    # rises faster than the view drops: reads as growth
            u, v = i * 2.15, r_ * 2.6
            w = 1.8
            it = sc.box(u, v, -3.0, w, w, 3.0 + h, c, "Pillars", top=mix(c, "#FFFFFF", 0.3), left=shade(c, -0.12), right=shade(c, -0.38))
            for k in range(8):                                 # light falling off down the faces
                z0, z1 = h - 0.12 * (k + 1), h - 0.12 * k
                sc.on_left(it, v + w, u, z0, u + w, z1, mix(shade(c, -0.12), "#FFFFFF", 0.22 * (1 - k / 8)), "Pillars")
                sc.on_right(it, u + w, v, z0, v + w, z1, mix(shade(c, -0.38), "#FFFFFF", 0.18 * (1 - k / 8)), "Pillars")
            tops.append((u, v, w, h, it, i, r_))
    skins = ["#F1C27D", "#C68642", "#8D5524", "#FFDBAC", "#E0AC69"]
    best = max(tops, key=lambda t: t[3])
    for (u, v, w, h, it, i, r_) in tops:
        m = w * 0.18
        if (u, v) == best[:2]:                                 # the winner: a person with a flag
            _person(sc, u + w * 0.45, v + w * 0.55, h, rng.choice(["#0F172A", "#E2E8F0", shade(c, -0.5)]), rng.choice(skins))
            sc.box(u + w * 0.75, v + w * 0.3, h, 0.06, 0.06, 1.6, "#CFD8DC", "Objects")
            sc.box(u + w * 0.78, v + w * 0.3, h + 1.15, 0.04, 0.7, 0.42, gold, "Objects", top=gold, left=shade(gold, -0.1),
                   right=shade(gold, -0.25))
        elif r_ == 0 and i % 2 == 0:                           # coin stacks
            for q in range(int(2 + i)):
                sc.box(u + w * 0.3, v + w * 0.3, h + q * 0.14, w * 0.4, w * 0.4, 0.12, gold, "Objects", top=mix(gold, "#FFFFFF", 0.25),
                       left=shade(gold, -0.15), right=shade(gold, -0.3))
        else:
            sc.on_top(it, h + 0.001, u + m, v + m, u + w - m, v + w - m, mix(c, "#FFFFFF", 0.7), "Pillars")
            sc.on_top(it, h + 0.002, u + m * 1.7, v + m * 1.7, u + w - m * 1.7, v + w - m * 1.7, "#FFFFFF", "Pillars")
    sc.render(doc, box, fill=1.1)
    return doc, _info("iso_growth", "Isometric Business Growth Concept with Glowing Pillars, Coins and a Leader with a Flag",
                      ["isometric pillars", "growth chart", "coins", "leader with flag", "glow"],
                      ["business growth", "success", "finance", "investment", "profit", "leadership", "goal", "technology", "futuristic"],
                      [c, gold], bg0)


STYLES = {
    "glow_circuits": "Circuit line bundles on a gradient",
    "swirl_arcs": "Swirling glowing arcs",
    "flow_streams": "Data flow streams",
    "dot_helix": "Glowing DNA helix of dots",
    "hud_rings": "HUD dials with glowing streaks",
    "particle_mesh": "Particle wave mesh",
    "dot_torus": "Particle torus tunnel",
    "dot_sphere": "Particle sphere with orbit ring",
    "dot_wave": "Flowing particle wave",
    "dot_vortex": "Particle vortex / spiral galaxy",
    "glow_globe": "Glowing globe with circuit lines",
    "iso_pillars": "Isometric glowing pillars",
    "iso_growth": "Isometric glowing growth pillars with coins and a leader",
}
GENERATORS = {k: globals()[k] for k in STYLES}
