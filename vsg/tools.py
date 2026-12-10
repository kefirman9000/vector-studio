"""Tools and construction: tool doodles, an under-construction scene and a blueprint background. Flat colors only."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix, regular_polygon
from .params import S, cells, count, blocked, get
from .layout import points

STYLES = {
    "tools": "Tool doodles",
    "construction": "Under construction",
    "blueprint": "Engineering blueprint",
}

TOOLCOLS = ["#FFC107", "#FF7043", "#42A5F5", "#66BB6A", "#EF5350", "#FFA000"]


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["tools", "construction", "repair", "engineering", "industry"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 10, "ss_categories": ["Industrial", "Backgrounds/Textures"]}


def _R(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)


def hammer(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Tools", Shape(smooth_closed([T(-s * 0.05, -s * 0.2), T(s * 0.05, -s * 0.2), T(s * 0.06, s * 0.45), T(-s * 0.06, s * 0.45)], tension=0.2), fill=col))
    doc.add("Tools", Shape(smooth_closed([T(-s * 0.32, -s * 0.36), T(s * 0.2, -s * 0.36), T(s * 0.32, -s * 0.3), T(s * 0.2, -s * 0.2), T(-s * 0.32, -s * 0.2)],
                                         tension=0.2), fill="#78909C"))


def wrench(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Tools", Shape(polygon([T(-s * 0.05, -s * 0.25), T(s * 0.05, -s * 0.25), T(s * 0.06, s * 0.32), T(-s * 0.06, s * 0.32)]), fill="#90A4AE"))
    for v, sign in ((-0.32, -1), (0.38, 1)):
        cx, cy = T(0, v * s)
        doc.add("Tools", Shape(circle(cx, cy, s * 0.13), fill="#90A4AE"))
        mx, my = T(0, (v + sign * 0.08) * s)
        doc.add("Tools", Shape(polygon([T(-s * 0.05, (v + sign * 0.02) * s), T(s * 0.05, (v + sign * 0.02) * s), T(s * 0.05, (v + sign * 0.2) * s),
                                        T(-s * 0.05, (v + sign * 0.2) * s)]), fill=doc.background or "#FFFFFF"))
    doc.add("Tools", Shape(polygon([T(-s * 0.04, -s * 0.1), T(s * 0.04, -s * 0.1), T(s * 0.04, s * 0.15), T(-s * 0.04, s * 0.15)]), fill=col))


def screwdriver(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Tools", Shape(smooth_closed([T(-s * 0.08, -s * 0.45), T(s * 0.08, -s * 0.45), T(s * 0.09, -s * 0.05), T(-s * 0.09, -s * 0.05)], tension=0.3), fill=col))
    for k in (-0.03, 0.03):
        doc.add("Tools", Shape(polygon([T(k * s, -s * 0.4), T(k * s, -s * 0.1)], closed=False), stroke=shade(col, -0.25), width=s * 0.015))
    doc.add("Tools", Shape(polygon([T(-s * 0.025, -s * 0.05), T(s * 0.025, -s * 0.05), T(s * 0.025, s * 0.38), T(-s * 0.025, s * 0.38)]), fill="#B0BEC5"))
    doc.add("Tools", Shape(polygon([T(-s * 0.04, s * 0.38), T(s * 0.04, s * 0.38), T(0, s * 0.46)]), fill="#90A4AE"))


def saw(doc, x, y, s, a, col):
    T = _R(x, y, a)
    blade = [T(-s * 0.2, -s * 0.15), T(s * 0.45, -s * 0.05), T(s * 0.45, s * 0.05)]
    teeth = []
    for k in range(10):
        u = s * 0.45 - k * s * 0.065
        teeth += [T(u, s * 0.05), T(u - s * 0.03, s * 0.1)]
    doc.add("Tools", Shape(polygon(blade + teeth + [T(-s * 0.2, s * 0.15)]), fill="#CFD8DC"))
    doc.add("Tools", Shape(smooth_closed([T(-s * 0.45, -s * 0.2), T(-s * 0.15, -s * 0.2), T(-s * 0.15, s * 0.2), T(-s * 0.45, s * 0.2)], tension=0.4), fill=col))
    doc.add("Tools", Shape(ellipse(*T(-s * 0.3, 0), s * 0.07, s * 0.1, a), fill=doc.background or "#FFFFFF"))


def tape(doc, x, y, s, a, col):
    doc.add("Tools", Shape(rounded_rect(x - s * 0.3, y - s * 0.3, s * 0.6, s * 0.6, s * 0.15), fill=col))
    doc.add("Tools", Shape(circle(x, y, s * 0.13), fill=shade(col, -0.25)))
    doc.add("Tools", Shape(polygon([(x + s * 0.3, y + s * 0.18), (x + s * 0.5, y + s * 0.18), (x + s * 0.5, y + s * 0.28), (x + s * 0.3, y + s * 0.28)]), fill="#FFF59D"))


def gear(doc, x, y, s, a, col):
    pts = []
    n = 10
    for k in range(n * 2):
        t = a + k * math.pi / n
        r = s * (0.38 if k % 2 == 0 else 0.3)
        pts += [(x + r * math.cos(t - 0.1), y + r * math.sin(t - 0.1)), (x + r * math.cos(t + 0.1), y + r * math.sin(t + 0.1))]
    doc.add("Tools", Shape(polygon(pts), fill=col))
    doc.add("Tools", Shape(circle(x, y, s * 0.12), fill=doc.background or "#FFFFFF"))


def hardhat(doc, x, y, s, a, col):
    doc.add("Tools", Shape(smooth_closed([(x - s * 0.32, y + s * 0.1), (x - s * 0.3, y - s * 0.15), (x, y - s * 0.35), (x + s * 0.3, y - s * 0.15),
                                          (x + s * 0.32, y + s * 0.1)], tension=0.8), fill="#FFC107"))
    doc.add("Tools", Shape(rounded_rect(x - s * 0.45, y + s * 0.08, s * 0.9, s * 0.1, s * 0.05), fill="#FFB300"))
    doc.add("Tools", Shape(rounded_rect(x - s * 0.05, y - s * 0.35, s * 0.1, s * 0.43, s * 0.04), fill="#FFD54F"))


ITEMS = [hammer, wrench, screwdriver, saw, tape, gear, hardhat]


def tools(rng, W, H, pal):
    bg = rng.choice(["#ECEFF1", "#FFF8E1", "#263238", "#E3F2FD", "#FAFAFA"])
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.14, 0.19))
    pts, tilt, _ = points(rng, W, H, cell, 300)
    for (x, y) in pts:
        rng.choice(ITEMS)(doc, x, y, cell * 0.9, rng.uniform(-math.pi, math.pi) * tilt + (0.6 if tilt == 0 else 0), rng.choice(TOOLCOLS))
    return doc, _info("tools", "Hand Tools Doodles", ["hammer", "wrench", "screwdriver", "saw", "tape measure"],
                      ["diy", "workshop", "handyman", "maintenance", "hardware", "home improvement"], TOOLCOLS[:3], bg)


def construction(rng, W, H, pal):
    sky = rng.choice(["#E3F2FD", "#FFF8E1", "#ECEFF1"])
    doc = Doc(W, H, sky)
    gy = H * 0.8
    dark = "#37474F"
    for k in range(rng.randint(3, 5)):   # building frames in the back
        bx = W * rng.uniform(0.05, 0.9)
        if blocked(bx, gy - H * 0.3, W, H):
            continue
        bw, bh = W * rng.uniform(0.1, 0.18), H * rng.uniform(0.3, 0.55)
        col = mix(rng.choice(["#90A4AE", "#B0BEC5", "#78909C"]), sky, 0.3)
        floors = rng.randint(4, 8)
        for f in range(floors + 1):
            y = gy - bh * f / floors
            doc.add("Frames", Shape(polygon([(bx, y), (bx + bw, y)], closed=False), stroke=col, width=H * 0.008))
        for c in range(4):
            x = bx + bw * c / 3
            doc.add("Frames", Shape(polygon([(x, gy), (x, gy - bh)], closed=False), stroke=col, width=H * 0.008))
    cx = W * rng.uniform(0.25, 0.75)
    if not blocked(cx, gy - H * 0.4, W, H):   # tower crane
        mh = H * 0.68
        doc.add("Crane", Shape(polygon([(cx - W * 0.012, gy), (cx - W * 0.012, gy - mh), (cx + W * 0.012, gy - mh), (cx + W * 0.012, gy)]), fill="#FFB300"))
        for k in range(12):
            y0, y1 = gy - mh * k / 12, gy - mh * (k + 1) / 12
            doc.add("Crane", Shape(polygon([(cx - W * 0.012, y0), (cx + W * 0.012, y1)], closed=False), stroke="#F57F17", width=H * 0.004))
        jl, jr = W * 0.12, W * 0.32
        top = gy - mh
        doc.add("Crane", Shape(polygon([(cx - jl, top), (cx + jr, top), (cx + jr, top + H * 0.025), (cx - jl, top + H * 0.025)]), fill="#FFB300"))
        doc.add("Crane", Shape(polygon([(cx, top - H * 0.08), (cx - jl, top), (cx + jr, top)], closed=False), stroke="#F57F17", width=H * 0.004))
        doc.add("Crane", Shape(rect(cx - jl, top + H * 0.02, W * 0.04, H * 0.05), fill="#607D8B"))
        hx = cx + jr * 0.75
        doc.add("Crane", Shape(polygon([(hx, top + H * 0.025), (hx, top + H * 0.3)], closed=False), stroke=dark, width=H * 0.003))
        doc.add("Crane", Shape(rect(hx - W * 0.03, top + H * 0.3, W * 0.06, H * 0.03), fill="#EF6C00"))
    doc.add("Ground", Shape(rect(0, gy, W, H - gy), fill="#A1887F"))
    sw = H * 0.06   # caution tape band
    y0 = H * 0.9
    doc.add("Tape", Shape(rect(0, y0, W, sw), fill="#FFD600"))
    k = 0
    x = -sw
    while x < W + sw:
        doc.add("Tape", Shape(polygon([(x, y0 + sw), (x + sw * 0.6, y0 + sw), (x + sw * 1.2, y0), (x + sw * 0.6, y0)]), fill="#212121"))
        x += sw * 1.2
    for _ in range(rng.randint(2, 4)):   # traffic cones
        x = W * rng.uniform(0.05, 0.95)
        if blocked(x, gy, W, H):
            continue
        h = H * 0.1
        doc.add("Cones", Shape(polygon([(x - h * 0.1, gy - h), (x + h * 0.1, gy - h), (x + h * 0.32, gy + h * 0.02), (x - h * 0.32, gy + h * 0.02)]), fill="#FF6D00"))
        doc.add("Cones", Shape(polygon([(x - h * 0.17, gy - h * 0.6), (x + h * 0.17, gy - h * 0.6), (x + h * 0.22, gy - h * 0.4), (x - h * 0.22, gy - h * 0.4)]),
                               fill="#FFFFFF"))
        doc.add("Cones", Shape(rect(x - h * 0.4, gy, h * 0.8, h * 0.06), fill="#E65100"))
    return doc, _info("construction", "Under Construction Site", ["under construction", "tower crane", "caution tape", "traffic cones", "building site"],
                      ["work in progress", "maintenance", "website under construction", "development", "real estate", "builder"], ["#FFB300", "#37474F"], sky)


def blueprint(rng, W, H, pal):
    bg = rng.choice(["#0D47A1", "#1565C0", "#0B3D91", "#123A6B"])
    doc = Doc(W, H, bg)
    line = "#E3F2FD"
    fine = mix(line, bg, 0.82)
    step = min(W, H) / cells(24, 8, 80)
    lw = min(W, H) * 0.0012
    for i in range(int(W / step) + 1):
        doc.add("Grid", Shape(polygon([(i * step, 0), (i * step, H)], closed=False), stroke=mix(line, bg, 0.9 if i % 5 else 0.75), width=lw, cap="butt"))
    for j in range(int(H / step) + 1):
        doc.add("Grid", Shape(polygon([(0, j * step), (W, j * step)], closed=False), stroke=mix(line, bg, 0.9 if j % 5 else 0.75), width=lw, cap="butt"))
    pts, tilt, _ = points(rng, W, H, min(W, H) * 0.36, 30, "scatter")
    for (x, y) in pts[:count(9, 2, 30)]:
        k = rng.random()
        r = min(W, H) * rng.uniform(0.11, 0.16)
        if k < 0.4:   # gear outline with center marks
            n = rng.randint(8, 14)
            g = []
            for i in range(n * 2):
                t = i * math.pi / n
                rr = r if i % 2 == 0 else r * 0.82
                g += [(x + rr * math.cos(t - 0.12), y + rr * math.sin(t - 0.12)), (x + rr * math.cos(t + 0.12), y + rr * math.sin(t + 0.12))]
            doc.add("Drawings", Shape(polygon(g), stroke=line, width=lw * 2))
            doc.add("Drawings", Shape(circle(x, y, r * 0.3), stroke=line, width=lw * 2))
        elif k < 0.7:   # bracket / plate with holes and a dimension line
            doc.add("Drawings", Shape(rounded_rect(x - r * 1.2, y - r * 0.6, r * 2.4, r * 1.2, r * 0.15), stroke=line, width=lw * 2))
            for sx in (-1, 1):
                doc.add("Drawings", Shape(circle(x + sx * r * 0.8, y, r * 0.18), stroke=line, width=lw * 2))
            doc.add("Drawings", Shape(polygon([(x - r * 1.2, y + r * 0.85), (x + r * 1.2, y + r * 0.85)], closed=False), stroke=line, width=lw))
            for sx in (-1, 1):
                doc.add("Drawings", Shape(polygon([(x + sx * r * 1.2, y + r * 0.7), (x + sx * r * 1.2, y + r * 1.0)], closed=False), stroke=line, width=lw))
        else:           # house elevation
            doc.add("Drawings", Shape(polygon([(x - r, y + r * 0.8), (x - r, y - r * 0.1), (x, y - r * 0.9), (x + r, y - r * 0.1), (x + r, y + r * 0.8)]),
                                      stroke=line, width=lw * 2))
            doc.add("Drawings", Shape(rect(x - r * 0.2, y + r * 0.25, r * 0.4, r * 0.55), stroke=line, width=lw * 2))
            for sx in (-1, 1):
                doc.add("Drawings", Shape(rect(x + sx * r * 0.6 - r * 0.15, y + r * 0.05, r * 0.3, r * 0.3), stroke=line, width=lw * 1.5))
        doc.add("Drawings", Shape(circle(x, y, r * 1.45), stroke=fine, width=lw))
    return doc, _info("blueprint", "Engineering Blueprint Drawings", ["blueprint", "technical drawing", "engineering", "gears", "architecture plan"],
                      ["mechanical", "design", "drafting", "architect", "project", "schematic"], [line], bg)


GENERATORS = {"tools": tools, "construction": construction, "blueprint": blueprint}


from . import iso as _iso      # noqa: E402  (loads iso2 through iso, avoiding a circular import)
_i2 = _iso._i2
GENERATORS["construction"] = lambda rng, W, H, pal: _i2.construction(rng, W, H, pal, "construction")
