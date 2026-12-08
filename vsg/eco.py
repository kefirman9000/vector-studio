"""Eco and green energy: wind and solar landscapes, an eco planet with leaves, green icon doodles
and a leafy eco frame. Flat colors only."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix, contrast, luminance
from .params import S, count, spacing, blocked, get
from .worldmask import land

STYLES = {
    "energy": "Wind and solar landscape",
    "planet": "Eco planet with leaves",
    "doodles": "Green icon doodles",
    "leafframe": "Eco leaf frame",
}

GREENS = ["#2E7D32", "#43A047", "#66BB6A", "#9CCC65", "#1B5E20", "#81C784"]


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["ecology", "environment", "sustainability", "green energy", "nature"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 5, "ss_categories": ["Nature", "Backgrounds/Textures"]}


def _greens(rng, pal):
    cols = [c for c in pal.colors if c.upper() not in ("#FFFFFF",)]
    import colorsys
    from .core import hex_to_rgb
    g = []
    for c in cols:
        r, gg, b = [v / 255 for v in hex_to_rgb(c)]
        h, s, v = colorsys.rgb_to_hsv(r, gg, b)
        if 0.18 < h < 0.5 and s > 0.25:
            g.append(c)
    return g + [c for c in GREENS if c not in g]


def leaf(x, y, L, a, w=0.38):
    """A pointed leaf from (x, y) at angle a, length L."""
    ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + (u * ca - v * sa) * L, y + (u * sa + v * ca) * L)
    return smooth_closed([T(0, 0), T(0.3, -w * 0.9), T(0.7, -w * 0.7), T(1, 0), T(0.7, w * 0.7), T(0.3, w * 0.9)], tension=0.8)


def _leaf_vein(x, y, L, a):
    return smooth_open([(x, y), (x + math.cos(a) * L * 0.5, y + math.sin(a) * L * 0.5), (x + math.cos(a) * L * 0.9, y + math.sin(a) * L * 0.9)])


def _turbine(doc, x, gy, h, col, rot):
    doc.add("Turbines", Shape(polygon([(x - h * 0.025, gy), (x - h * 0.012, gy - h), (x + h * 0.012, gy - h), (x + h * 0.025, gy)]), fill=col))
    hx, hy = x, gy - h
    for k in range(3):
        a = rot + k * math.tau / 3
        ca, sa = math.cos(a), math.sin(a)
        T = lambda u, v: (hx + (u * ca - v * sa) * h, hy + (u * sa + v * ca) * h)
        doc.add("Turbines", Shape(smooth_closed([T(0.03, -0.02), T(0.2, -0.045), T(0.5, -0.02), T(0.5, 0.0), T(0.03, 0.02)], tension=0.5), fill=col))
    doc.add("Turbines", Shape(circle(hx, hy, h * 0.035), fill=shade(col, -0.15)))


def _solar(doc, x, gy, w, frame, cell):
    h = w * 0.45
    tl, tr = (x - w / 2 + w * 0.12, gy - h * 1.35), (x + w / 2 + w * 0.12, gy - h * 1.35)
    bl, br = (x - w / 2, gy - h * 0.55), (x + w / 2, gy - h * 0.55)
    doc.add("Solar", Shape(polygon([(x - w * 0.02, gy), (x - w * 0.02, gy - h * 0.8), (x + w * 0.02, gy - h * 0.8), (x + w * 0.02, gy)]), fill=frame))
    doc.add("Solar", Shape(polygon([bl, br, tr, tl]), fill=frame))
    m = 0.04
    for i in range(4):
        for j in range(2):
            u0, u1 = i / 4 + m / 4, (i + 1) / 4 - m / 4
            v0, v1 = j / 2 + m / 2, (j + 1) / 2 - m / 2
            P = lambda u, v: (bl[0] + (br[0] - bl[0]) * u + (tl[0] - bl[0]) * v, bl[1] + (tl[1] - bl[1]) * v)
            doc.add("Solar", Shape(polygon([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]), fill=cell))


def energy(rng, W, H, pal):
    sky = rng.choice(["#DFF3FF", "#E8F6E9", "#FFF6DD", "#EAF2FF"])
    doc = Doc(W, H, sky)
    greens = _greens(rng, pal)
    cs = get().copy_space
    sun = (W * (0.15 if cs != "left" else 0.85), H * 0.2)
    if not blocked(*sun, W, H):
        doc.add("Sky", Shape(circle(*sun, H * 0.08), fill="#FFD54F"))
        for k in range(12):
            a = k * math.tau / 12
            doc.add("Sky", Shape(polygon([(sun[0] + math.cos(a) * H * 0.1, sun[1] + math.sin(a) * H * 0.1),
                                          (sun[0] + math.cos(a) * H * 0.13, sun[1] + math.sin(a) * H * 0.13)], closed=False),
                                 stroke="#FFD54F", width=H * 0.008, cap="round"))
    layers = 3
    for k in range(layers):
        gy = H * (0.6 + 0.12 * k)
        amp = H * (0.06 - 0.012 * k)
        ph = rng.uniform(0, 6)
        pts = [(x, gy - amp * math.sin(x / W * math.pi * (1.2 + k * 0.4) + ph)) for x in [W * i / 20 for i in range(21)]]
        col = mix(greens[k % len(greens)], sky, 0.45 - 0.18 * k)
        doc.add(f"Hills {k}", Shape(polygon([(-5, H + 5)] + [(-5, pts[0][1])] + pts + [(W + 5, pts[-1][1]), (W + 5, H + 5)]), fill=col))
        if k == 0:
            placed = []
            for _ in range(count(rng.randint(3, 6), 1, 20) * 6):
                if len(placed) >= count(rng.randint(3, 5), 1, 20):
                    break
                x = rng.uniform(0.05, 0.95) * W
                if blocked(x, gy - H * 0.2, W, H) or abs(x - sun[0]) < W * 0.12 or any(abs(x - q) < W * 0.12 for q in placed):
                    continue
                placed.append(x)
                yy = gy - amp * math.sin(x / W * math.pi * 1.2 + ph)
                _turbine(doc, x, yy + H * 0.01, H * rng.uniform(0.28, 0.4), "#FFFFFF", rng.uniform(0, math.tau))
        if k == 1:
            for _ in range(count(rng.randint(2, 5), 0, 20)):
                x = rng.uniform(0.05, 0.95) * W
                if blocked(x, gy, W, H):
                    continue
                yy = gy - amp * math.sin(x / W * math.pi * 1.6 + ph)
                _solar(doc, x, yy + H * 0.02, W * 0.11, "#B0BEC5", "#1E88E5")
    return doc, _info("energy", "Renewable Energy Landscape", ["wind turbines", "solar panels", "renewable energy", "green hills", "clean power"],
                      ["electricity", "alternative energy", "eco friendly", "climate", "landscape", "power plant"], greens[:2], sky)


def planet(rng, W, H, pal):
    bg = rng.choice(["#F1F8E9", "#E8F5E9", "#FFFDE7", "#E0F2F1", "#10261A"])
    doc = Doc(W, H, bg)
    greens = _greens(rng, pal)
    cs = get().copy_space
    cx, cy = {"left": (0.7, 0.5), "right": (0.3, 0.5), "center": (0.75, 0.5), "top": (0.5, 0.64), "bottom": (0.5, 0.36)}.get(cs, (0.5, 0.5))
    cx, cy = cx * W, cy * H
    R = S(min(W, H) * 0.27)
    ocean, landc = rng.choice(["#4FC3F7", "#29B6F6", "#4DD0E1"]), greens[1]
    doc.add("Planet", Shape(circle(cx, cy, R), fill=ocean))
    lon0, lat0 = rng.uniform(-150, 150), rng.uniform(0, 30)
    n = 70
    sl, cl = math.sin(math.radians(lat0)), math.cos(math.radians(lat0))
    for j in range(n):
        for i in range(n):
            x, y = (i + 0.5) / n * 2 - 1, (j + 0.5) / n * 2 - 1
            rho = math.hypot(x, y)
            if rho >= 0.99 or rho == 0:
                continue
            c = math.asin(rho)
            lat = math.degrees(math.asin(math.cos(c) * sl - y * math.sin(c) * cl / rho))
            lon = (lon0 + math.degrees(math.atan2(x * math.sin(c), rho * math.cos(c) * cl + y * math.sin(c) * sl)) + 180) % 360 - 180
            if land(lon, lat):
                doc.add("Land", Shape(rect(cx + x * R - R / n, cy + y * R - R / n, 2 * R / n + 1, 2 * R / n + 1), fill=landc))
    doc.add("Shine", Shape(ellipse(cx - R * 0.35, cy - R * 0.45, R * 0.25, R * 0.12, -0.6), fill=mix(ocean, "#FFFFFF", 0.5)))
    # leafy branches around the planet
    for side in (-1, 1):
        a0 = math.pi * (0.5 + side * 0.15)
        stem = [(cx + math.cos(a0 + side * t * 0.9) * R * 1.18, cy + math.sin(a0 + side * t * 0.9) * R * 1.18) for t in [k / 10 for k in range(11)]]
        doc.add("Branches", Shape(smooth_open(stem), stroke=greens[0], width=R * 0.03, cap="round"))
        for k, (px, py) in enumerate(stem[1:]):
            out = math.atan2(py - cy, px - cx)
            for sgn in (-1, 1):
                a = out + sgn * 0.7 + side * 0.4
                doc.add("Leaves", Shape(leaf(px, py, R * 0.22 * (1 - k * 0.04), a), fill=greens[(k + (sgn > 0)) % 3]))
    if rng.random() < 0.6:
        for _ in range(count(20, 0, 200)):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if blocked(x, y, W, H) or math.hypot(x - cx, y - cy) < R * 1.5:
                continue
            doc.add("Petals", Shape(leaf(x, y, R * rng.uniform(0.08, 0.14), rng.uniform(0, math.tau)), fill=mix(rng.choice(greens[:4]), bg, 0.3)))
    return doc, _info("planet", "Eco Planet Earth With Green Leaves", ["planet earth", "globe", "green leaves", "earth day", "save the planet"],
                      ["environment protection", "climate change", "ecology", "world environment day", "green"], [landc, ocean], bg)


def _eco_icon(doc, kind, x, y, s, col, bg):
    lw = s * 0.08
    L = "Icons"
    if kind == "recycle":
        for k in range(3):
            a = -math.pi / 2 + k * math.tau / 3
            pts = [(x + math.cos(a + t) * s * 0.42, y + math.sin(a + t) * s * 0.42) for t in [0.25 + 1.3 * q / 8 for q in range(9)]]
            doc.add(L, Shape(smooth_open(pts), stroke=col, width=lw, cap="round"))
            ex, ey = pts[-1]
            b = a + 1.55 + math.pi / 2
            doc.add(L, Shape(polygon([(ex + math.cos(b) * s * 0.14, ey + math.sin(b) * s * 0.14),
                                      (ex + math.cos(b + 2.3) * s * 0.11, ey + math.sin(b + 2.3) * s * 0.11),
                                      (ex + math.cos(b - 2.3) * s * 0.11, ey + math.sin(b - 2.3) * s * 0.11)]), fill=col))
    elif kind == "leaf":
        doc.add(L, Shape(leaf(x - s * 0.4, y + s * 0.4, s * 1.0, -math.pi / 4, 0.45), fill=col))
        doc.add(L, Shape(_leaf_vein(x - s * 0.4, y + s * 0.4, s * 1.0, -math.pi / 4), stroke=bg, width=lw * 0.6, cap="round"))
    elif kind == "bulb":
        doc.add(L, Shape(smooth_closed([(x, y - s * 0.5), (x + s * 0.35, y - s * 0.2), (x + s * 0.18, y + s * 0.18), (x - s * 0.18, y + s * 0.18),
                                        (x - s * 0.35, y - s * 0.2)], tension=0.8), stroke=col, width=lw))
        doc.add(L, Shape(rounded_rect(x - s * 0.15, y + s * 0.22, s * 0.3, s * 0.16, s * 0.04), fill=col))
        doc.add(L, Shape(leaf(x, y + s * 0.05, s * 0.35, -math.pi / 2 - 0.5, 0.45), fill=col))
    elif kind == "drop":
        doc.add(L, Shape(smooth_closed([(x, y - s * 0.5), (x + s * 0.32, y + s * 0.05), (x, y + s * 0.42), (x - s * 0.32, y + s * 0.05)],
                                       tension=0.9), fill=col))
        doc.add(L, Shape(smooth_open([(x + s * 0.15, y + s * 0.05), (x + s * 0.1, y + s * 0.22)]), stroke=bg, width=lw * 0.7, cap="round"))
    elif kind == "plug":
        doc.add(L, Shape(rounded_rect(x - s * 0.25, y - s * 0.2, s * 0.5, s * 0.35, s * 0.08), fill=col))
        for sx in (-1, 1):
            doc.add(L, Shape(polygon([(x + sx * s * 0.12, y - s * 0.2), (x + sx * s * 0.12, y - s * 0.45)], closed=False), stroke=col, width=lw, cap="round"))
        doc.add(L, Shape(smooth_open([(x, y + s * 0.15), (x, y + s * 0.3), (x + s * 0.25, y + s * 0.45)]), stroke=col, width=lw, cap="round"))
    elif kind == "battery":
        doc.add(L, Shape(rounded_rect(x - s * 0.4, y - s * 0.22, s * 0.75, s * 0.44, s * 0.08), stroke=col, width=lw))
        doc.add(L, Shape(rect(x + s * 0.36, y - s * 0.09, s * 0.08, s * 0.18), fill=col))
        doc.add(L, Shape(leaf(x - s * 0.22, y + s * 0.1, s * 0.4, -0.5, 0.45), fill=col))
    elif kind == "sun":
        doc.add(L, Shape(circle(x, y, s * 0.2), fill=col))
        for k in range(8):
            a = k * math.pi / 4
            doc.add(L, Shape(polygon([(x + math.cos(a) * s * 0.3, y + math.sin(a) * s * 0.3), (x + math.cos(a) * s * 0.42, y + math.sin(a) * s * 0.42)],
                                     closed=False), stroke=col, width=lw, cap="round"))
    else:   # sprout
        doc.add(L, Shape(smooth_open([(x, y + s * 0.4), (x, y - s * 0.05)]), stroke=col, width=lw, cap="round"))
        doc.add(L, Shape(leaf(x, y - s * 0.02, s * 0.42, -math.pi / 2 + 0.9, 0.45), fill=col))
        doc.add(L, Shape(leaf(x, y - s * 0.02, s * 0.42, -math.pi / 2 - 0.9, 0.45), fill=col))
        doc.add(L, Shape(ellipse(x, y + s * 0.42, s * 0.3, s * 0.07), fill=col))


def doodles(rng, W, H, pal):
    bg = rng.choice(["#F1F8E9", "#FFFFFF", "#E8F5E9", "#1B3A2B", "#FAF7EE"])
    doc = Doc(W, H, bg)
    greens = [g for g in _greens(rng, pal) if contrast(g, bg) > 1.8] or (["#A5D6A7", "#C5E1A5"] if luminance(bg) < 0.3 else GREENS)
    cell = S(min(W, H) * rng.uniform(0.11, 0.15))
    pts, tries = [], 0
    while tries < 8000 and len(pts) < count(400, 4, 3000):
        tries += 1
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if blocked(x, y, W, H, cell * 0.5) or any((x - a) ** 2 + (y - b) ** 2 < spacing(cell) ** 2 for a, b in pts):
            continue
        pts.append((x, y))
    kinds = ["recycle", "leaf", "bulb", "drop", "plug", "battery", "sun", "sprout"]
    for (x, y) in pts:
        _eco_icon(doc, rng.choice(kinds), x, y, cell * rng.uniform(0.55, 0.7), rng.choice(greens[:4]), bg)
    return doc, _info("doodles", "Eco Friendly Icons Pattern", ["eco icons", "recycle", "green energy", "leaf", "light bulb"],
                      ["zero waste", "renewable", "environment", "save energy", "organic", "go green"], greens[:2], bg)


def leafframe(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#F6FBF2", "#FFFDF5", "#F0F7F4"])
    doc = Doc(W, H, bg)
    greens = _greens(rng, pal)
    M = min(W, H)
    for (cx, cy, base) in ((0, 0, 0.0), (W, 0, math.pi / 2), (W, H, math.pi), (0, H, -math.pi / 2)):
        if rng.random() < 0.15:
            continue
        for k in range(count(14, 4, 60)):
            a = base + rng.uniform(0.05, math.pi / 2 - 0.05)
            d = M * rng.uniform(0.0, 0.22)
            x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
            L = M * rng.uniform(0.12, 0.24)
            col = rng.choice(greens[:5])
            la = a + rng.uniform(-0.5, 0.5)
            doc.add("Leaves", Shape(leaf(x, y, L, la, rng.uniform(0.3, 0.45)), fill=col))
            doc.add("Leaves", Shape(_leaf_vein(x, y, L * 0.95, la), stroke=mix(col, "#FFFFFF", 0.3), width=L * 0.018, cap="round"))
    return doc, _info("leafframe", "Green Leaves Frame With Copy Space", ["leaves frame", "green leaves", "border", "copy space", "foliage"],
                      ["eco", "organic", "natural", "spring", "fresh", "banner"], greens[:2], bg)


GENERATORS = {"energy": energy, "planet": planet, "doodles": doodles, "leafframe": leafframe}
