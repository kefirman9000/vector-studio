"""Neon fintech scenes after popular headline images, generic and text-free:
- hex_globe: a dotted globe beside a honeycomb of hexagons, each holding a thin line icon, with network lines
- iso_bank: an isometric scene: a columned bank building built of dots, a phone with a fingerprint ring, a floating
  card, glowing pin rings, chart panels lying on the ground and dotted circuit paths with icon nodes
- iso_phone: an isometric phone with a chip and fingerprint, holographic rings rising above it and icon nodes
  along dotted paths around it
Glows are drawn as stacked flat rings (no transparency), icons are original line drawings."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, arc, shade, mix
from .tech5 import _radial
from .news import _info, _poly, _sphere_proj, _land_dots


# ------------------------------------------------------------------------------ thin line icons (stroke only)
def line_icon(doc, layer, kind, x, y, r, col, w):
    """A simple outline icon about r in radius, drawn with strokes of width w."""
    def L(pts, closed=False):
        doc.add(layer, Shape(polygon([(x + px * r, y + py * r) for px, py in pts], closed=closed), stroke=col, width=w, cap="round", join="round"))

    def C(cx, cy, rr):
        doc.add(layer, Shape(circle(x + cx * r, y + cy * r, rr * r), stroke=col, width=w))
    if kind == "shield":
        doc.add(layer, Shape(smooth_closed([(x, y - r * 0.8), (x + r * 0.65, y - r * 0.55), (x + r * 0.55, y + r * 0.2), (x, y + r * 0.8),
                                            (x - r * 0.55, y + r * 0.2), (x - r * 0.65, y - r * 0.55)], 0.2), stroke=col, width=w))
        L([(-0.28, 0.0), (-0.05, 0.22), (0.32, -0.22)])
    elif kind == "lock":
        L([(-0.5, -0.05), (0.5, -0.05), (0.5, 0.7), (-0.5, 0.7)], True)
        doc.add(layer, Shape(arc(x, y - r * 0.05, r * 0.32, math.pi, math.tau), stroke=col, width=w))
        C(0, 0.3, 0.08)
    elif kind == "key":
        C(-0.4, 0.2, 0.25)
        L([(-0.2, 0.05), (0.6, -0.55)])
        L([(0.35, -0.36), (0.52, -0.18)])
    elif kind == "mail":
        L([(-0.65, -0.4), (0.65, -0.4), (0.65, 0.45), (-0.65, 0.45)], True)
        L([(-0.65, -0.4), (0, 0.1), (0.65, -0.4)])
    elif kind == "card":
        L([(-0.7, -0.45), (0.7, -0.45), (0.7, 0.45), (-0.7, 0.45)], True)
        L([(-0.7, -0.15), (0.7, -0.15)])
        L([(-0.45, 0.22), (-0.1, 0.22)])
    elif kind == "chart":
        for i, h in enumerate((0.3, 0.6, 0.45, 0.85)):
            L([(-0.55 + i * 0.35, 0.6), (-0.55 + i * 0.35, 0.6 - h)])
        L([(-0.7, 0.6), (0.7, 0.6)])
    elif kind == "trend":
        L([(-0.65, 0.4), (-0.2, -0.05), (0.1, 0.2), (0.6, -0.4)])
        L([(0.3, -0.42), (0.6, -0.4), (0.58, -0.1)])
    elif kind == "up":
        L([(0, 0.6), (0, -0.55)])
        L([(-0.4, -0.15), (0, -0.6), (0.4, -0.15)])
    elif kind == "dollar":
        doc.add(layer, Shape(smooth_open([(x + r * 0.35, y - r * 0.4), (x, y - r * 0.5), (x - r * 0.35, y - r * 0.3), (x, y),
                                          (x + r * 0.35, y + r * 0.3), (x, y + r * 0.5), (x - r * 0.35, y + r * 0.4)]), stroke=col, width=w, cap="round"))
        L([(0, -0.7), (0, 0.7)])
    elif kind == "power":
        doc.add(layer, Shape(arc(x, y + r * 0.05, r * 0.55, -math.pi * 0.35, math.pi * 1.35), stroke=col, width=w, cap="round"))
        L([(0, -0.65), (0, -0.05)])
    elif kind == "cart":
        L([(-0.7, -0.5), (-0.45, -0.5), (-0.25, 0.25), (0.5, 0.25), (0.65, -0.3), (-0.38, -0.3)])
        C(-0.2, 0.5, 0.1)
        C(0.42, 0.5, 0.1)
    elif kind == "wifi":
        for k in range(3):
            doc.add(layer, Shape(arc(x, y + r * 0.45, r * (0.25 + 0.3 * k), -math.pi * 0.78, -math.pi * 0.22), stroke=col, width=w, cap="round"))
    elif kind == "user":
        C(0, -0.3, 0.28)
        doc.add(layer, Shape(arc(x, y + r * 0.6, r * 0.55, math.pi, math.tau), stroke=col, width=w))
    elif kind == "target":
        C(0, 0, 0.65)
        C(0, 0, 0.38)
        C(0, 0, 0.1)
    elif kind == "coins":
        for k in range(3):
            doc.add(layer, Shape(ellipse(x, y + r * (0.4 - 0.3 * k), r * 0.5, r * 0.18), stroke=col, width=w))
    elif kind == "search":
        C(-0.15, -0.15, 0.42)
        L([(0.15, 0.15), (0.6, 0.6)])
    elif kind == "cloud":
        doc.add(layer, Shape(smooth_closed([(x - r * 0.65, y + r * 0.2), (x - r * 0.55, y - r * 0.15), (x - r * 0.2, y - r * 0.25), (x, y - r * 0.55),
                                            (x + r * 0.4, y - r * 0.4), (x + r * 0.5, y - r * 0.05), (x + r * 0.7, y + r * 0.2)], 0.35), stroke=col, width=w))
        L([(0, 0.0), (0, 0.65)])
        L([(-0.18, 0.45), (0, 0.65), (0.18, 0.45)])
    elif kind == "hourglass":
        L([(-0.45, -0.65), (0.45, -0.65), (-0.45, 0.65), (0.45, 0.65)], True)
    elif kind == "doc":
        L([(-0.45, -0.65), (0.2, -0.65), (0.45, -0.4), (0.45, 0.65), (-0.45, 0.65)], True)
        for k in range(3):
            L([(-0.25, -0.2 + 0.25 * k), (0.25, -0.2 + 0.25 * k)])
    elif kind == "bulb":
        C(0, -0.2, 0.42)
        L([(-0.18, 0.3), (0.18, 0.3)])
        L([(-0.14, 0.5), (0.14, 0.5)])
    elif kind == "monitor":
        L([(-0.65, -0.5), (0.65, -0.5), (0.65, 0.3), (-0.65, 0.3)], True)
        L([(-0.25, 0.6), (0.25, 0.6)])
        L([(0, 0.3), (0, 0.6)])
    elif kind == "fingerprint":
        for k in range(4):
            doc.add(layer, Shape(arc(x, y + r * 0.1, r * (0.18 + 0.16 * k), math.pi * (1.05 + 0.04 * k), math.pi * (1.95 - 0.04 * k) + math.pi * 0.55),
                                 stroke=col, width=w, cap="round"))
    else:
        raise KeyError(kind)


ICONS = ["shield", "lock", "key", "mail", "card", "chart", "trend", "up", "dollar", "power", "cart", "wifi", "user", "target",
         "coins", "search", "cloud", "hourglass", "doc", "bulb", "monitor"]


def glow_ring(doc, layer, x, y, rx, ry, col, bg, w):
    """A neon ring: wide dim strokes under a bright thin core (flat colours, no transparency)."""
    for k, (m, ww) in enumerate(((0.12, 7), (0.25, 4.2), (0.5, 2.4), (1.0, 1.0))):
        doc.add(layer, Shape(ellipse(x, y, rx, ry), stroke=mix(bg, col, m) if k < 3 else mix(col, "#FFFFFF", 0.35), width=w * ww))


# ============================================================================== hexagon icon grid beside a dotted globe
def hex_globe(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#050B2A", "#070A24", "#041530"])
    c1 = rng.choice(["#38D9FF", "#3FA9FF", "#4FE3F0"])
    c2 = rng.choice(["#FF4FA3", "#C850FF", "#FF5A7A"])
    doc = Doc(W, H, bg0)
    _radial(doc, W, H, W * 0.6, H * 0.5, mix(bg0, "#2A2FB8", 0.55), bg0, sq=0.9)
    right = rng.random() < 0.7
    gx, gy, R = (W * 0.68 if right else W * 0.32), H * 0.52, s * rng.uniform(0.42, 0.5)
    proj = _sphere_proj(gx, gy, R, rng.uniform(-110, 40), rng.uniform(10, 30))
    for lon in range(0, 360, 30):                                  # faint pink meridians and a few parallels behind
        seg = [proj(lon, -80 + 160 * i / 40) for i in range(41)]
        seg = [(x, y) for x, y, z in seg if z > 0]
        if len(seg) > 1:
            doc.add("Grid", Shape(smooth_open(seg), stroke=mix(bg0, c2, 0.35), width=s * 0.0014))
    for lat in (-30, 0, 30):
        seg = [(x, y) for x, y, z in [proj(360 * i / 60, lat) for i in range(61)] if z > 0]
        if len(seg) > 1:
            doc.add("Grid", Shape(polygon(seg, closed=False), stroke=mix(bg0, c2, 0.3), width=s * 0.0014))
    for k in range(60):                                            # the dotted rim (latitude rings of dots seen edge on)
        a = math.tau * k / 60
        for j in range(3):
            rr = R * (1 - 0.012 * j)
            doc.add("Rim", Shape(circle(gx + math.cos(a) * rr, gy + math.sin(a) * rr, s * 0.0022), fill=mix(bg0, c1, 0.5 - 0.12 * j)))
    _land_dots(doc, proj, W, H, R, 1.5, lambda lon, lat, z: (mix(mix(c1, c2, max(0.0, min(1.0, (lat + 10) / 70))), bg0, 0.6 - 0.5 * z),
                                                            s * 0.0026))
    # honeycomb of hexagons on the other side, fading towards the edge
    hr = s * rng.uniform(0.085, 0.1)
    hw, hh = hr * math.sqrt(3), hr * 1.5
    side_x0 = 0 if right else W * 0.52
    side_x1 = W * 0.5 if right else W
    icons = ICONS[:]
    rng.shuffle(icons)
    k = 0
    lw = s * 0.0022
    centres = []
    for row in range(-1, int(H / hh) + 2):
        for col in range(-1, int(W / hw) + 2):
            x = col * hw + (hw / 2 if row % 2 else 0)
            y = row * hh
            if not (side_x0 - hw < x < side_x1 + hw * 0.3):
                continue
            edge = abs(x - (side_x1 if right else side_x0)) / (W * 0.5)   # 0 near the globe, 1 at the far edge
            if rng.random() < 0.25 + 0.15 * (1 - edge):
                continue                                           # gaps in the honeycomb
            br = 0.85 - 0.45 * abs(edge - 0.45)
            pts = [(x + math.cos(math.pi / 6 + i * math.pi / 3) * hr, y + math.sin(math.pi / 6 + i * math.pi / 3) * hr) for i in range(6)]
            doc.add("Hexes", Shape(polygon(pts), fill=mix(bg0, c1, 0.06), stroke=mix(bg0, c1, br), width=lw))
            centres.append((x, y))
            if rng.random() < 0.7:
                line_icon(doc, "Icons", icons[k % len(icons)], x, y, hr * 0.42, mix(bg0, mix(c1, "#FFFFFF", 0.3), br), lw * 1.2)
                k += 1
            for i in (0, 2, 4):                                    # dots on some corners
                if rng.random() < 0.3:
                    doc.add("Nodes", Shape(circle(*pts[i], s * 0.004), fill=mix(bg0, "#FFFFFF", br)))
    for _ in range(rng.randint(6, 9)):                             # network lines from the honeycomb across the globe
        a = rng.choice(centres)
        b = (gx + rng.uniform(-0.8, 0.8) * R, gy + rng.uniform(-0.8, 0.8) * R)
        _poly(doc, "Links", [a, b], stroke=mix(bg0, rng.choice([c1, c2]), 0.55), width=s * 0.0016, closed=False)
        doc.add("Links", Shape(circle(*b, s * 0.005), fill=mix(c2, "#FFFFFF", 0.3)))
    for _ in range(rng.randint(5, 8)):                             # light streaks low across the frame
        y = H * rng.uniform(0.7, 0.98)
        x0 = rng.uniform(0, W * 0.6)
        doc.add("Streaks", Shape(rect(x0, y, W * rng.uniform(0.15, 0.4), s * rng.uniform(0.002, 0.005)), fill=mix(bg0, c1, rng.uniform(0.35, 0.8))))
    return doc, _info("hex_globe", "Fintech Concept: Dotted Globe with Hexagon Grid of Finance and Technology Icons",
                      ["dotted globe", "hexagon grid", "line icons", "network lines", "light streaks"],
                      ["fintech", "financial technology", "global business", "digital banking", "network", "innovation",
                       "technology", "big data", "online payment", "world economy"], [c1, c2], bg0)


def _fit(doc, W, H, box, skip=("Backdrop", "Bokeh"), mirror=False, core=None):
    """Scale and move the drawn scene so its main objects (`core` layers) fill `box` (x0, y0, x1, y1); the rest (paths,
    nodes) moves with them and may run off the edges. Optionally mirrored left to right."""
    bbs = [sh.bbox() for n, ss in doc.layers if n not in skip and (core is None or n in core) for sh in ss if n != "Streaks"]
    bbs = [b for b in bbs if b and b[2] - b[0] < W * 0.9]
    x0, y0 = min(b[0] for b in bbs), min(b[1] for b in bbs)
    x1, y1 = max(b[2] for b in bbs), max(b[3] for b in bbs)
    k = min((box[2] - box[0]) / (x1 - x0), (box[3] - box[1]) / (y1 - y0))
    ox = (box[0] + box[2]) / 2 - (x0 + x1) / 2 * k
    oy = (box[1] + box[3]) / 2 - (y0 + y1) / 2 * k

    def f(x, y):
        x, y = x * k + ox, y * k + oy
        return (W - x if mirror else x, y)
    for n, ss in doc.layers:
        if n in skip:
            continue
        for sh in ss:
            sh.path = sh.path.map(f)
            if getattr(sh, "width", None):
                sh.width = sh.width * k
    return k


# ============================================================================== isometric helpers
def _iso(ox, oy, k):
    c30, s30 = math.cos(math.radians(30)), math.sin(math.radians(30))

    def P(u, v, z=0.0):
        return (ox + (u - v) * c30 * k, oy + (u + v) * s30 * k - z * k)
    return P


def _iso_box(doc, layer, P, u, v, du, dv, z0, dz, top, left, right, edge=None, w=1.0):
    """An upright box on the ground grid: the visible top, left (v side) and right (u side) faces."""
    a, b, c, d = (u, v), (u + du, v), (u + du, v + dv), (u, v + dv)
    doc.add(layer, Shape(polygon([P(*d, z0), P(*c, z0), P(*c, z0 + dz), P(*d, z0 + dz)]), fill=left, stroke=edge, width=w if edge else 0))
    doc.add(layer, Shape(polygon([P(*b, z0), P(*c, z0), P(*c, z0 + dz), P(*b, z0 + dz)]), fill=right, stroke=edge, width=w if edge else 0))
    doc.add(layer, Shape(polygon([P(*a, z0 + dz), P(*b, z0 + dz), P(*c, z0 + dz), P(*d, z0 + dz)]), fill=top, stroke=edge, width=w if edge else 0))


def _iso_circle(P, u, v, z, r, n=40):
    return polygon([P(u + math.cos(t) * r, v + math.sin(t) * r, z) for t in [math.tau * i / n for i in range(n)]])


def _iso_chart(doc, P, rng, u, v, du, dv, fill, bg, w):
    """A chart panel lying flat on the ground: a frame and a filled wave rising off the near edge."""
    doc.add("Charts", Shape(polygon([P(u, v), P(u + du, v), P(u + du, v + dv), P(u, v + dv)]), fill=mix(bg, fill, 0.12), stroke=mix(bg, fill, 0.6), width=w))
    pts, val = [], 0.4
    for i in range(30):
        val = min(0.9, max(0.1, val + rng.uniform(-0.15, 0.15)))
        pts.append(P(u + du * i / 29, v + dv * 0.95, val * dv * 0.6))
    doc.add("Charts", Shape(polygon(pts + [P(u + du, v + dv * 0.95), P(u, v + dv * 0.95)]), fill=fill))


def _iso_phone(doc, P, u, v, L, Wd, bg, edge, screen):
    """A phone lying flat: a thin dark slab with a rounded screen."""
    t = 0.35
    _iso_box(doc, "Phone", P, u, v, L, Wd, 0, t, "#0B1220", "#1A2333", "#2A3446")
    pts = []
    for (cu, cv, a0) in ((u + L - 1, v + 1, -90), (u + L - 1, v + Wd - 1, 0), (u + 1, v + Wd - 1, 90), (u + 1, v + 1, 180)):
        for i in range(7):
            a = math.radians(a0 + 15 * i)
            pts.append(P(cu + math.cos(a) * 0.8, cv + math.sin(a) * 0.8, t))
    doc.add("Phone", Shape(polygon(pts), fill="#0B1220", stroke=edge, width=2))
    inset = [P(u + 0.5, v + 0.5, t), P(u + L - 0.5, v + 0.5, t), P(u + L - 0.5, v + Wd - 0.5, t), P(u + 0.5, v + Wd - 0.5, t)]
    doc.add("Phone", Shape(polygon(inset), fill=screen))
    return t


# ============================================================================== isometric bank scene
def iso_bank(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#0A2A6B", "#08306E", "#0B2560"])
    bg1 = rng.choice(["#1BC8E8", "#22B5F0"])
    cyan, pink, green, orange = "#4FE3FF", "#FF3F7F", "#3BFF9A", "#FFB13D"
    doc = Doc(W, H, bg0)
    _radial(doc, W, H, W * 1.0, 0, bg1, bg0, sq=1.4)
    for _ in range(rng.randint(5, 8)):                              # flat bokeh discs
        doc.add("Bokeh", Shape(circle(rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.03, 0.07)),
                               fill=mix(bg0, rng.choice([pink, "#FFFFFF", cyan]), rng.uniform(0.12, 0.25))))
    k = s * 0.032
    P = _iso(W * 0.4, H * 0.3, k)
    lw = s * 0.0022
    # dotted circuit paths on the ground with icon nodes
    paths = [((-6, 9), (14, 9)), ((4, -2), (4, 18)), ((-4, 14), (16, 14)), ((10, 2), (10, 20)), ((0, 4), (18, 4))]
    nodes = []
    for (a, b) in paths:
        n = 40
        for i in range(n + 1):
            u = a[0] + (b[0] - a[0]) * i / n
            v = a[1] + (b[1] - a[1]) * i / n
            doc.add("Paths", Shape(circle(*P(u, v), s * 0.0022), fill=mix(bg0, cyan, 0.55)))
        for i in range(1, 4):
            t = i / 4 + rng.uniform(-0.05, 0.05)
            nodes.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    for (u, v) in nodes:                                            # icon nodes: little discs with a line icon
        x, y = P(u, v)
        doc.add("Nodes", Shape(ellipse(x, y, k * 0.75, k * 0.43), fill=mix(bg0, cyan, 0.15), stroke=mix(bg0, cyan, 0.8), width=lw))
        line_icon(doc, "Nodes", rng.choice(ICONS), x, y, k * 0.32, mix(cyan, "#FFFFFF", 0.3), lw * 0.9)
        if rng.random() < 0.35:
            doc.add("Sparks", Shape(rect(x - k * 0.8, y - lw, k * 1.6, lw * 2), fill=rng.choice([pink, orange])))
    # chart panels lying on the ground
    _iso_chart(doc, P, rng, -4, 15, 5, 3, cyan, bg0, lw)
    _iso_chart(doc, P, rng, 9, 1, 5, 2.5, pink, bg0, lw)
    _iso_chart(doc, P, rng, 6, 15, 5, 2.5, green, bg0, lw)
    # the bank: a stepped base, columns and a roof, built of dots
    bu, bv = -6, -4
    dots = mix(bg0, cyan, 0.75)
    face = mix(bg0, "#000000", 0.25)
    _iso_box(doc, "Bank", P, bu - 1, bv - 1, 10, 7, 0, 0.6, mix(bg0, cyan, 0.18), face, shade(face, 0.1), edge=dots, w=lw)
    for i in range(4):                                              # columns: cylinders of dots
        cu, cv = bu + 1 + i * 2.4, bv + 4.5
        for z in [0.6 + j * 0.35 for j in range(22)]:
            for a in range(10):
                t = math.pi * 0.1 + math.pi * a / 9
                x, y = P(cu + math.cos(t) * 0.6, cv + math.sin(t) * 0.6, z)
                doc.add("Bank", Shape(circle(x, y, s * 0.0024), fill=mix(dots, bg0, 0.3 * math.sin(t) ** 2)))
    _iso_box(doc, "Bank", P, bu - 1, bv - 1, 10, 7, 8.3, 0.6, mix(bg0, cyan, 0.25), face, shade(face, 0.1), edge=dots, w=lw)
    ridge = [P(bu - 1, bv + 2.5, 11.5), P(bu + 9, bv + 2.5, 11.5)]
    doc.add("Bank", Shape(polygon([P(bu - 1, bv + 6, 8.9), P(bu + 9, bv + 6, 8.9), ridge[1], ridge[0]]), fill=shade(face, 0.05), stroke=dots, width=lw))
    doc.add("Bank", Shape(polygon([P(bu + 9, bv - 1, 8.9), P(bu + 9, bv + 6, 8.9), ridge[1]]), fill=shade(face, 0.15), stroke=dots, width=lw))
    for i in range(30):                                             # dots along the roof slope
        for j in range(5):
            t = (j + 0.5) / 5
            x, y = P(bu - 1 + 10 * (i + 0.5) / 30, bv + 6 - 3.5 * t, 8.9 + 2.6 * t)
            doc.add("Bank", Shape(circle(x, y, s * 0.002), fill=dots))
    for _ in range(rng.randint(14, 20)):                            # data streaks flying into the bank
        y0 = rng.uniform(-0.05, 0.45) * H
        x1, y1 = P(bu - 1, bv + rng.uniform(0, 6), rng.uniform(1, 9))
        doc.add("Streaks", Shape(polygon([(-W * 0.05, y0 - (x1 + W * 0.05) * 0.5), (x1, y1)], closed=False),
                                 stroke=mix(bg0, rng.choice([pink, pink, cyan]), rng.uniform(0.4, 0.9)), width=s * rng.uniform(0.002, 0.005)))
    # pin rings standing on the ground
    for (u, v, col) in ((-8, 17, pink), (12, 11, green), (8, -1, cyan)):
        x, y = P(u, v)
        glow_ring(doc, "Pins", x, y, k * 1.6, k * 0.92, col, bg0, lw)
        doc.add("Pins", Shape(polygon([(x, y), (x, y - k * 2.2)], closed=False), stroke=mix(col, "#FFFFFF", 0.5), width=lw * 1.6))
    # phone with a fingerprint ring, and a card floating above
    t = _iso_phone(doc, P, 5, 6.5, 9, 4.5, bg0, mix(bg0, cyan, 0.6), mix(bg0, cyan, 0.18))
    fx, fy = P(9.5, 8.75, t)
    glow_ring(doc, "Glow", fx, fy, k * 1.2, k * 0.69, cyan, bg0, lw)
    line_icon(doc, "Glow", "fingerprint", fx, fy, k * 0.5, mix(cyan, "#FFFFFF", 0.4), lw)
    cz = 3.2
    card = [P(2, 3, cz), P(7, 3, cz), P(7, 6.2, cz), P(2, 6.2, cz)]
    doc.add("Card", Shape(polygon(card), fill=mix(bg0, cyan, 0.3), stroke=mix(orange, "#FFFFFF", 0.2), width=lw * 2))
    cx_, cy_ = P(3, 4, cz)
    doc.add("Card", Shape(polygon([P(2.6, 3.6, cz), P(3.6, 3.6, cz), P(3.6, 4.4, cz), P(2.6, 4.4, cz)]), fill=orange))
    for i in range(4):
        doc.add("Card", Shape(polygon([P(3 + i * 0.9, 5.4, cz), P(3.6 + i * 0.9, 5.4, cz)], closed=False), stroke=mix(bg0, "#FFFFFF", 0.6), width=lw * 1.5))
    gx, gy = P(5.5, 2, cz + 1.5)                                    # wifi waves over the card
    line_icon(doc, "Card", "wifi", gx, gy, k * 0.8, cyan, lw * 1.5)
    mirror = rng.random() < 0.5
    _fit(doc, W, H, (W * 0.04, H * 0.05, W * 0.68, H * 0.95), mirror=mirror,   # copy space on the far side
         core=("Bank", "Phone", "Glow", "Card", "Charts", "Pins"))
    return doc, _info("iso_bank", "Isometric Digital Banking Concept: Bank Building of Dots, Smartphone, Card and Fintech Icons",
                      ["isometric bank building", "smartphone", "credit card", "fingerprint", "glowing rings", "chart panels", "icon nodes"],
                      ["digital banking", "online banking", "fintech", "mobile banking", "contactless payment", "isometric",
                       "financial technology", "cybersecurity", "e-commerce", "banking app"], [cyan, pink, green], bg0)


# ============================================================================== isometric phone with holographic rings
def iso_phone(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#0B3354", "#0A2E4D", "#0C2A55"])
    cyan, pink, red, green, yellow = "#3FE6FF", "#FF5AA0", "#FF3B3B", "#4DFF7A", "#FFE14D"
    doc = Doc(W, H, bg0)
    _radial(doc, W, H, 0, 0, mix(bg0, "#1FB5C8", 0.6), bg0, sq=1.2)
    k = s * 0.03
    P = _iso(W * 0.5, H * 0.42, k)
    lw = s * 0.0022
    paths = [((-14, 2), (14, 2)), ((-14, 10), (14, 10)), ((-2, -10), (-2, 16)), ((9, -10), (9, 16)), ((-10, -6), (-10, 16))]
    nodes = []
    for (a, b) in paths:
        for i in range(61):
            u = a[0] + (b[0] - a[0]) * i / 60
            v = a[1] + (b[1] - a[1]) * i / 60
            doc.add("Paths", Shape(circle(*P(u, v), s * 0.0021), fill=mix(bg0, cyan, 0.5)))
        for i in range(1, 5):
            t = i / 5 + rng.uniform(-0.04, 0.04)
            nodes.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        for i in range(4):                                         # a few red/pink dots along the paths
            t = rng.random()
            doc.add("Sparks", Shape(circle(*P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), s * 0.004), fill=rng.choice([pink, red])))
    for (u, v) in nodes:
        if -3 < u < 9 and -1 < v < 9:
            continue                                               # not under the phone
        x, y = P(u, v)
        doc.add("Nodes", Shape(ellipse(x, y, k * 0.8, k * 0.46), fill=mix(bg0, cyan, 0.12), stroke=mix(bg0, cyan, 0.75), width=lw))
        line_icon(doc, "Nodes", rng.choice(ICONS), x, y, k * 0.32, mix(cyan, "#FFFFFF", 0.3), lw * 0.9)
    _iso_chart(doc, P, rng, -12, 11, 6, 3, green, bg0, lw)
    _iso_chart(doc, P, rng, 10, 4, 6, 3, cyan, bg0, lw)
    _iso_chart(doc, P, rng, 6, -9, 5, 2.5, pink, bg0, lw)
    for (u, v, col, r) in ((-12, 13.5, red, 2.4), (6, 16, cyan, 2.2), (13, 7, red, 1.6)):   # big glowing rings with icons
        x, y = P(u, v)
        glow_ring(doc, "Rings", x, y, k * r, k * r * 0.58, col, bg0, lw)
        line_icon(doc, "Rings", rng.choice(["shield", "power", "lock"]), x, y, k * r * 0.35, mix(col, "#FFFFFF", 0.3), lw * 1.6)
    t = _iso_phone(doc, P, -2, -1, 11, 6, bg0, mix(bg0, cyan, 0.6), mix(bg0, cyan, 0.22))
    sx, sy = P(1.5, 2, t)                                           # the chip on the screen
    for i in range(4):
        for j in range(4):
            doc.add("Phone", Shape(polygon([P(0.6 + i * 0.5, 0.8 + j * 0.5, t), P(1.0 + i * 0.5, 0.8 + j * 0.5, t),
                                            P(1.0 + i * 0.5, 1.2 + j * 0.5, t), P(0.6 + i * 0.5, 1.2 + j * 0.5, t)]), fill=green))
    fx, fy = P(6.5, 2, t)
    glow_ring(doc, "Glow", fx, fy, k * 1.4, k * 0.8, cyan, bg0, lw)
    line_icon(doc, "Glow", "fingerprint", fx, fy, k * 0.6, mix(cyan, "#FFFFFF", 0.4), lw)
    # holographic rings rising above the phone: a user ring and a dial ring, joined by a dotted beam
    for (u, v, z, r, col, icon) in ((-4, -6, 12, 3.2, pink, "user"), (3, 0, 8, 2.6, yellow, "lock"), (8, 1, 5, 1.4, cyan, "chart")):
        x, y = P(u, v, z)
        for j in range(3):
            glow_ring(doc, "Holo", x, y, k * r * (1 - 0.22 * j), k * r * (1 - 0.22 * j), [col, red, cyan][j], bg0, lw)
        line_icon(doc, "Holo", icon, x, y, k * r * 0.4, mix(col, "#FFFFFF", 0.5), lw * 1.6)
    beam = [P(-4, -6, 12), P(3, 0, 8), P(8, 1, 5), P(6.5, 2, t)]
    for i in range(len(beam) - 1):
        (x0, y0), (x1, y1) = beam[i], beam[i + 1]
        for j in range(16):
            q = j / 15
            doc.add("Holo", Shape(circle(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, s * 0.0025), fill=mix(cyan, "#FFFFFF", 0.4)))
    for i in range(3):                                              # a little bar block hovering
        for j in range(3):
            x, y = P(9 + i * 0.6, -4 + j * 0.6, 9)
            doc.add("Holo", Shape(rect(x, y, k * 0.4, k * 0.4), fill=yellow if (i + j) % 2 else mix(yellow, bg0, 0.3)))
    _fit(doc, W, H, (W * 0.08, H * 0.04, W * 0.76, H * 0.96), mirror=rng.random() < 0.5, core=("Phone", "Glow", "Holo", "Rings", "Charts"))
    return doc, _info("iso_phone", "Isometric Mobile Payment Concept: Smartphone with Chip, Fingerprint and Holographic Rings",
                      ["isometric smartphone", "chip", "fingerprint", "holographic rings", "icon nodes", "chart panels"],
                      ["mobile payment", "fintech", "digital wallet", "online banking", "cybersecurity", "biometric",
                       "isometric", "smartphone app", "contactless", "financial technology"], [cyan, pink, yellow], bg0)


STYLES = {"hex_globe": "Hexagon icons and dotted globe", "iso_bank": "Isometric digital bank", "iso_phone": "Isometric phone holograms"}
GENERATORS = {k: globals()[k] for k in STYLES}
