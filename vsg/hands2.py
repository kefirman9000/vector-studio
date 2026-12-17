"""Unity / diversity hands: bright rainbow hand silhouettes in shapes (a crowd of raised hands, hands filling a heart
or a cross, hands around a heart, hands holding up the globe, a tree of handprints, a ring of handprints, raised hands
with hearts on the palms). Hands only; no people. Built on the public-domain raised hand in people2."""
import math

from .core import Doc, Shape, Path, rect, polygon, circle, ellipse, smooth_open, smooth_closed, rounded_rect, shade, mix, luminance
from .people2 import hand_path, _heart

RAINBOWS = [["#E53935", "#FB8C00", "#FDD835", "#7CB342", "#00ACC1", "#1E88E5", "#5E35B1", "#D81B60"],
            ["#FF4E50", "#FC913A", "#F9D423", "#A8E063", "#1FDDFF", "#4568DC", "#B06AB3", "#FF6FB5"],
            ["#E76F51", "#F4A261", "#E9C46A", "#2A9D8F", "#3D8BB8", "#6D597A", "#B56576", "#8AB17D"],     # muted
            ["#F94144", "#F3722C", "#F8961E", "#F9C74F", "#90BE6D", "#43AA8B", "#577590", "#9B5DE5"]]


def _pip(pt, poly):
    x, y = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


def _hand(doc, layer, rng, x, y, hw, a, col, arm=0.6, heart=None):
    """One hand with its wrist at x, y; a = 0 points the fingers up. Returns the transform."""
    hp = hand_path(rng, arm=arm, mirror=rng.random() < 0.5)
    ca, sa = math.cos(a), math.sin(a)
    T = lambda p: (x + (p[0] * ca - p[1] * sa) * hw, y + (p[0] * sa + p[1] * ca) * hw)     # noqa: E731
    doc.add(layer, Shape(hp.map(lambda u, v: T((u, v))), fill=col))
    if heart:
        px, py = T((0.02, -0.55))
        doc.add(layer, Shape(_heart(px, py, hw * 0.55).rotate(a, px, py), fill=heart))
    return T


def _probe(x, y, hw, a, arm):
    """Points round a hand's outline (fingertips, thumb, palm sides, wrist end) for fit tests."""
    ca, sa = math.cos(a), math.sin(a)
    pts = [(0, -1.95), (-0.45, -1.7), (0.45, -1.6), (-0.6, -0.7), (0.75, -0.7), (-0.5, 0.0), (0.5, 0.0), (-0.35, arm), (0.35, arm)]
    return [(x + (u * ca - v * sa) * hw, y + (u * sa + v * ca) * hw) for u, v in pts]


def _fill_shape(doc, rng, poly, size, cols, upright=False, n_max=26, order_y=False):
    """Hands packed inside a polygon, none poking out."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    placed = []
    hw = size
    for _ in range(4000):
        if len(placed) >= n_max:
            break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        a = rng.uniform(-0.5, 0.5) if upright else rng.uniform(-math.pi, math.pi)
        arm = rng.uniform(0.25, 0.55)                          # short wrists: long arms tangled across the shape
        h = hw * rng.uniform(0.85, 1.15)
        if not all(_pip(p, poly) for p in _probe(x, y, h, a, arm)):
            continue
        cxh, cyh = x - math.sin(a) * h * 0.8, y - math.cos(a) * h * 0.8
        if any(math.hypot(cxh - px, cyh - py) < h * 1.45 for px, py, _ in placed):
            continue
        placed.append((cxh, cyh, (x, y, h, a, arm)))
    if order_y:
        placed.sort(key=lambda p: p[1])
    for i, (_, _, (x, y, h, a, arm)) in enumerate(placed):
        col = cols[int(i * len(cols) / max(1, len(placed)))] if order_y else rng.choice(cols)
        _hand(doc, "Hands", rng, x, y, h, a, col, arm=arm)
    return len(placed)



def _fill_cut(doc, rng, outline, hw, cols, W, H, upright=False, order_y=False):
    """Big hands packed edge to edge over the outline and past it, then cut to it: the outline is the hard edge."""
    from .clipshape import clip, points
    poly = points(outline)
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    x0, x1, y0, y1 = min(xs) - hw, max(xs) + hw, min(ys) - hw, max(ys) + hw
    step = hw * 1.35
    spots = []
    j = 0
    y = y0
    while y < y1 + step:
        x = x0 + (step / 2 if j % 2 else 0)
        while x < x1 + step:
            px, py = x + rng.uniform(-0.25, 0.25) * step, y + rng.uniform(-0.25, 0.25) * step
            near = _pip((px, py), poly) or any(_pip((px + dx * hw, py + dy * hw), poly) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if near:
                spots.append((px, py))
            x += step
        y += step * 0.85
        j += 1
    rng.shuffle(spots)
    if order_y:
        spots.sort(key=lambda p: p[1])
    tmp = Doc(W, H, None)
    for i, (px, py) in enumerate(spots):
        a = rng.uniform(-0.45, 0.45) if upright else rng.uniform(-math.pi, math.pi)
        h = hw * rng.uniform(0.9, 1.15)
        wx, wy = px - math.sin(a) * h * 0.9, py + math.cos(a) * h * 0.9      # wrist below the palm centre
        col = cols[min(len(cols) - 1, int((py - y0) / (y1 - y0) * len(cols)))] if order_y else rng.choice(cols)
        _hand(tmp, "Hands", rng, wx, wy, h, a, col, arm=1.0)
    for sh in clip([sh for _, ss in tmp.layers for sh in ss], outline):
        doc.add("Hands", sh)

def _globe(doc, cx, cy, R, ocean, landc, rng):
    from .worldmask import land
    doc.add("Globe", Shape(circle(cx, cy, R), fill=ocean))
    lon0, lat0 = rng.uniform(-40, 40), rng.uniform(5, 25)
    sl, cl = math.sin(math.radians(lat0)), math.cos(math.radians(lat0))
    n = 140
    cell = 2 * R / n
    for j in range(n):
        run = None
        for i in range(n + 1):
            on = False
            if i < n:
                x, y = (i + 0.5) / n * 2 - 1, (j + 0.5) / n * 2 - 1
                rho = math.hypot(x, y)
                if 0 < rho < 0.985:
                    c = math.asin(rho)
                    lat = math.degrees(math.asin(math.cos(c) * sl - y * math.sin(c) * cl / rho))
                    lon = (lon0 + math.degrees(math.atan2(x * math.sin(c), rho * math.cos(c) * cl + y * math.sin(c) * sl)) + 180) % 360 - 180
                    on = land(lon, lat)
            if on and run is None:
                run = i
            elif not on and run is not None:
                doc.add("Globe", Shape(rounded_rect(cx - R + run * cell - cell * 0.1, cy - R + j * cell - cell * 0.25, (i - run) * cell + cell * 0.2,
                                                    cell * 1.5, cell * 0.6), fill=landc))
                run = None
    doc.add("Globe", Shape(ellipse(cx - R * 0.38, cy - R * 0.45, R * 0.22, R * 0.1, -0.6), fill=mix(ocean, "#FFFFFF", 0.45)))


def hands_unity(rng, W, H, pal):
    s = min(W, H)
    cols = list(rng.choice(RAINBOWS))
    layout = rng.choice(["crowd", "heart", "around", "globe", "tree", "ring", "cross", "palms"])
    dark = layout in ("heart", "cross") or rng.random() < 0.12
    bg = rng.choice(["#FFFFFF", "#FFFDF8", "#FBF6EC", "#F4F7FB"]) if not dark or layout in ("heart", "cross") else rng.choice(["#14141C", "#1B1F2E"])
    doc = Doc(W, H, bg)
    cx, cy = W / 2, H / 2
    if layout == "crowd":                                      # raised hands edge to edge, rising from the bottom
        n = max(9, round(W / s * 7))
        xs = [W * (i + 0.5 + rng.uniform(-0.25, 0.25)) / n for i in range(n)]
        order = list(range(n))
        rng.shuffle(order)
        for k, i in enumerate(order):
            hw = s * rng.uniform(0.11, 0.15)
            wy = H * rng.uniform(0.3, 0.62)
            _hand(doc, "Hands", rng, xs[i], wy, hw, rng.uniform(-0.2, 0.2), cols[i % len(cols)], arm=(H - wy) / hw + 0.5)
        what, motifs = "Colorful Raised Hands", ["raised hands", "rainbow hands", "crowd of hands"]
    elif layout == "palms":                                    # hands of different sizes with heart cut-outs on the palms
        n = max(6, round(W / s * 4))
        for i in range(n):
            hw = s * rng.uniform(0.1, 0.17)
            x = W * (i + 0.5) / n + rng.uniform(-0.04, 0.04) * W / n
            wy = H * 0.98 - hw * rng.uniform(0.6, 1.6)
            _hand(doc, "Hands", rng, x, wy, hw, rng.uniform(-0.08, 0.08), cols[i % len(cols)], arm=(H - wy) / hw + 0.5, heart=bg)
        what, motifs = "Raised Hands with Hearts on the Palms", ["raised hands", "heart palms", "charity hands"]
    elif layout == "heart":                                    # a dark heart full of rainbow hands
        size = min(W * 0.6, H * 0.92)
        hp = _heart(cx, cy + size * 0.03, size)
        poly = [(c[1], c[2]) for c in hp.cmds if len(c) >= 3]
        inner = [(cx + (x - cx) * 0.94, cy + size * 0.03 + (y - cy - size * 0.03) * 0.94) for x, y in poly]
        doc.add("Shape", Shape(hp, fill=rng.choice(["#111111", "#1B1B26", "#2A1B3D"])))
        _fill_cut(doc, rng, hp, size * 0.13, cols, W, H)
        what, motifs = "Heart Filled with Colorful Hands", ["heart", "rainbow hands", "diversity heart"]
    elif layout == "cross":                                    # a cross full of hands rising, coloured top to bottom
        arm_w = s * 0.3
        hgt, wid = H * 0.86, s * 0.84
        top = cy - hgt / 2
        bar_y = top + hgt * 0.28
        poly = [(cx - arm_w / 2, top), (cx + arm_w / 2, top), (cx + arm_w / 2, bar_y - arm_w / 2), (cx + wid / 2, bar_y - arm_w / 2),
                (cx + wid / 2, bar_y + arm_w / 2), (cx + arm_w / 2, bar_y + arm_w / 2), (cx + arm_w / 2, top + hgt), (cx - arm_w / 2, top + hgt),
                (cx - arm_w / 2, bar_y + arm_w / 2), (cx - wid / 2, bar_y + arm_w / 2), (cx - wid / 2, bar_y - arm_w / 2), (cx - arm_w / 2, bar_y - arm_w / 2)]
        for k, g in enumerate((0.05, 0.03, 0.015)):            # a soft shadow glow
            doc.add("Shape", Shape(polygon([(x + s * g * 0.6, y + s * g * 0.6) for x, y in poly]), fill=mix(bg, "#000000", 0.06 + 0.06 * k)))
        doc.add("Shape", Shape(polygon(poly), fill="#111111"))
        _fill_cut(doc, rng, polygon(poly), arm_w * 0.36, cols, W, H, upright=True, order_y=True)
        what, motifs = "Cross Filled with Colorful Raised Hands", ["cross", "raised hands", "church", "faith community"]
    elif layout == "around":                                   # hands reaching in round a red heart
        R = s * 0.4
        n = 8
        a0 = math.pi / 8 if rng.random() < 0.5 else 0.0
        for i in range(n):
            t = a0 + math.tau * i / n
            x, y = cx + math.cos(t) * R * 1.55, cy + math.sin(t) * R * 1.0
            _hand(doc, "Hands", rng, x, y, s * 0.13, t + math.pi + math.pi / 2, cols[i % len(cols)], arm=0.55)
        doc.add("Center", Shape(_heart(cx, cy + s * 0.01, s * 0.3), fill=rng.choice(["#E53935", "#D81B60", "#F44336"])))
        what, motifs = "Colorful Hands Around a Red Heart", ["hands", "red heart", "caring", "charity"]
    elif layout == "globe":                                    # hands holding up the Earth
        R = s * 0.3
        gy = H * 0.42
        n = 7
        for i in range(n):
            u = (i - (n - 1) / 2) / ((n - 1) / 2)
            x = cx + u * R * 1.15
            ytop = gy + math.sqrt(max(0.0, R * R - (x - cx) ** 2))
            hw = s * rng.uniform(0.13, 0.15)
            wy = max(ytop, gy + R * 0.55) + hw * 1.3
            _hand(doc, "Hands", rng, x, wy, hw, u * 0.25, cols[i % len(cols)], arm=(H - wy) / hw + 0.5)
        _globe(doc, cx, gy, R, rng.choice(["#1E88E5", "#1976D2", "#29B6F6"]), rng.choice(["#7CB342", "#43A047", "#8BC34A"]), rng)
        what, motifs = "Colorful Hands Holding Up the Earth", ["hands", "globe", "earth", "world", "together"]
    elif layout == "tree":                                     # a trunk and branches with a canopy of handprints
        bark = rng.choice(["#6D4C41", "#5D4037", "#4E342E"])
        base_y = H * 1.02
        doc.add("Tree", Shape(polygon([(cx - s * 0.09, base_y), (cx + s * 0.09, base_y), (cx + s * 0.035, H * 0.55), (cx - s * 0.035, H * 0.55)]), fill=bark))
        for side in (-1, 1):
            for k, (ty, L, ang) in enumerate(((0.62, 0.3, 0.75), (0.55, 0.26, 0.45), (0.5, 0.2, 0.15))):
                a = -math.pi / 2 + side * ang
                x0, y0 = cx + side * s * 0.01, H * ty
                pts = [(x0 + math.cos(a) * s * L * q + math.sin(q * 3) * s * 0.01, y0 + math.sin(a) * s * L * q) for q in (0, 0.33, 0.66, 1.0)]
                doc.add("Tree", Shape(smooth_open(pts), stroke=bark, width=s * (0.035 - 0.008 * k), cap="round"))
        placed = []
        rx, ry = s * 0.62, s * 0.31
        ccy = H * 0.4
        for _ in range(5000):
            if len(placed) >= 90:
                break
            x, y = cx + rng.uniform(-1, 1) * rx, ccy + rng.uniform(-1, 1) * ry
            if ((x - cx) / rx) ** 2 + ((y - ccy) / ry) ** 2 > 1:
                continue
            hw = s * rng.uniform(0.036, 0.055)
            if any(math.hypot(x - px, y - py) < (hw + ph) * 0.9 for px, py, ph in placed):
                continue
            placed.append((x, y, hw))
        for x, y, hw in placed:
            _hand(doc, "Hands", rng, x, y + hw * 0.9, hw, rng.uniform(-0.7, 0.7), rng.choice(cols), arm=0.25)
        what, motifs = "Tree with Colorful Handprint Leaves", ["tree", "handprints", "community tree", "diversity"]
    else:                                                      # ring of handprints round a clear centre
        R = s * 0.27
        n = rng.choice([8, 9, 10])
        for i in range(n):
            t = -math.pi / 2 + math.tau * i / n
            x, y = cx + math.cos(t) * R, cy + math.sin(t) * R
            col = cols[i % len(cols)]
            _hand(doc, "Hands", rng, x - math.cos(t) * s * 0.04, y - math.sin(t) * s * 0.04, s * 0.13, t + math.pi / 2, col, arm=0.25)
            for _ in range(6):                                 # paint spatters
                d, b = s * rng.uniform(0.11, 0.17), t + rng.uniform(-0.5, 0.5)
                doc.add("Spatter", Shape(circle(cx + math.cos(b) * (R + d * 0.3) + rng.uniform(-1, 1) * s * 0.03,
                                                cy + math.sin(b) * (R + d * 0.3) + rng.uniform(-1, 1) * s * 0.03, s * rng.uniform(0.003, 0.008)), fill=col))
        what, motifs = "Ring of Colorful Handprints", ["handprints", "circle frame", "kids hands", "copy space"]
    return doc, {"kind": "background", "style": "hands_unity", "subject": what, "motifs": motifs,
                 "tags": ["hands", "diversity", "unity", "community", "together", "charity", "volunteer", "teamwork", "rainbow", "colorful",
                          "support", "inclusion", "help", "solidarity"], "colors": cols[:4], "bg": bg, "size_class": "large_digital"}


STYLES = {"hands_unity": "Unity hands (heart, globe, tree, ring, crowd...)"}
GENERATORS = {"hands_unity": hands_unity}
