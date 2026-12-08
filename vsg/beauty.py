"""Beauty and cosmetics: makeup doodles and a calm spa/skincare background. Flat colors only."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix
from .params import S, count, blocked
from .layout import points

STYLES = {
    "makeup": "Makeup and cosmetics",
    "spa": "Spa and skincare",
}

ROSE = ["#E91E63", "#F06292", "#C2185B", "#FF8A80", "#D81B60", "#AD1457", "#FFAB91", "#CE93D8"]
NUDE = ["#F8BBD0", "#FFCDD2", "#FFE0B2", "#D7CCC8", "#F5E1DA", "#EAD7D1"]


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["beauty", "cosmetics", "makeup", "skincare", "fashion"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 12, "ss_categories": ["Beauty/Fashion", "Backgrounds/Textures"]}


def _R(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)


def lipstick(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(polygon([T(-s * 0.13, s * 0.05), T(s * 0.13, s * 0.05), T(s * 0.13, s * 0.45), T(-s * 0.13, s * 0.45)]), fill="#212121"))
    doc.add("Items", Shape(polygon([T(-s * 0.12, -s * 0.08), T(s * 0.12, -s * 0.08), T(s * 0.12, s * 0.05), T(-s * 0.12, s * 0.05)]), fill="#FFD54F"))
    doc.add("Items", Shape(polygon([T(-s * 0.09, -s * 0.08), T(s * 0.09, -s * 0.08), T(s * 0.09, -s * 0.3), T(-s * 0.09, -s * 0.42)]), fill=col))


def polish(doc, x, y, s, a, col):
    T = _R(x, y, a * 0.5)
    doc.add("Items", Shape(polygon([T(-s * 0.06, -s * 0.12), T(s * 0.06, -s * 0.12), T(s * 0.06, -s * 0.45), T(-s * 0.06, -s * 0.45)]), fill="#212121"))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.2, -s * 0.12), T(s * 0.2, -s * 0.12), T(s * 0.24, s * 0.4), T(-s * 0.24, s * 0.4)], tension=0.25), fill=col))
    doc.add("Items", Shape(polygon([T(-s * 0.15, -s * 0.05), T(-s * 0.1, -s * 0.05), T(-s * 0.12, s * 0.3), T(-s * 0.17, s * 0.3)]), fill=mix(col, "#FFFFFF", 0.4)))


def perfume(doc, x, y, s, a, col):
    T = _R(x, y, a * 0.4)
    doc.add("Items", Shape(polygon([T(-s * 0.07, -s * 0.2), T(s * 0.07, -s * 0.2), T(s * 0.07, -s * 0.3), T(-s * 0.07, -s * 0.3)]), fill="#BDBDBD"))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.1, -s * 0.42), T(s * 0.1, -s * 0.42), T(s * 0.12, -s * 0.3), T(-s * 0.12, -s * 0.3)], tension=0.4), fill="#FFD54F"))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.3, -s * 0.2), T(s * 0.3, -s * 0.2), T(s * 0.34, s * 0.42), T(-s * 0.34, s * 0.42)], tension=0.3),
                           fill=mix(col, "#FFFFFF", 0.35)))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.24, s * 0.02), T(s * 0.24, s * 0.02), T(s * 0.27, s * 0.36), T(-s * 0.27, s * 0.36)], tension=0.3), fill=col))
    doc.add("Items", Shape(polygon([T(-s * 0.22, -s * 0.12), T(-s * 0.15, -s * 0.12), T(-s * 0.18, s * 0.3), T(-s * 0.25, s * 0.3)]), fill=mix(col, "#FFFFFF", 0.7)))


def mascara(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(smooth_closed([T(-s * 0.08, -s * 0.05), T(s * 0.08, -s * 0.05), T(s * 0.08, s * 0.45), T(-s * 0.08, s * 0.45)], tension=0.2), fill=col))
    doc.add("Items", Shape(polygon([T(-s * 0.02, -s * 0.05), T(s * 0.02, -s * 0.05), T(s * 0.02, -s * 0.25), T(-s * 0.02, -s * 0.25)]), fill="#9E9E9E"))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.06, -s * 0.25), T(s * 0.06, -s * 0.25), T(s * 0.05, -s * 0.45), T(-s * 0.05, -s * 0.45)], tension=0.6), fill="#212121"))


def compact(doc, x, y, s, a, col):
    doc.add("Items", Shape(ellipse(x, y - s * 0.12, s * 0.32, s * 0.28), fill="#B0BEC5"))
    doc.add("Items", Shape(ellipse(x, y - s * 0.12, s * 0.25, s * 0.21), fill="#E1F5FE"))
    doc.add("Items", Shape(ellipse(x, y + s * 0.18, s * 0.32, s * 0.2), fill=col))
    doc.add("Items", Shape(ellipse(x, y + s * 0.18, s * 0.24, s * 0.13), fill=mix(col, "#FFFFFF", 0.35)))


def brush(doc, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(smooth_closed([T(-s * 0.04, s * 0.0), T(s * 0.04, s * 0.0), T(s * 0.03, s * 0.48), T(-s * 0.03, s * 0.48)], tension=0.3), fill="#795548"))
    doc.add("Items", Shape(polygon([T(-s * 0.06, -s * 0.12), T(s * 0.06, -s * 0.12), T(s * 0.04, s * 0.02), T(-s * 0.04, s * 0.02)]), fill="#BDBDBD"))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.06, -s * 0.12), T(-s * 0.12, -s * 0.3), T(0, -s * 0.46), T(s * 0.12, -s * 0.3), T(s * 0.06, -s * 0.12)], tension=0.8),
                           fill=col))


def jar(doc, x, y, s, a, col):
    doc.add("Items", Shape(rounded_rect(x - s * 0.3, y - s * 0.22, s * 0.6, s * 0.12, s * 0.04), fill=shade(col, -0.2)))
    doc.add("Items", Shape(rounded_rect(x - s * 0.28, y - s * 0.1, s * 0.56, s * 0.38, s * 0.08), fill=col))
    doc.add("Items", Shape(rect(x - s * 0.2, y + s * 0.0, s * 0.4, s * 0.12), fill=mix(col, "#FFFFFF", 0.6)))


ITEMS = [lipstick, polish, perfume, mascara, compact, brush, jar]


def makeup(rng, W, H, pal):
    bg = rng.choice(["#FFF0F3", "#FDF6F0", "#F8E8EE", "#FFFFFF", "#F3E5F5", "#2B1B24"])
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.13, 0.17))
    pts, tilt, _ = points(rng, W, H, cell, 300)
    for (x, y) in pts:
        rng.choice(ITEMS)(doc, x, y, cell * 0.9, rng.uniform(-0.8, 0.8) * tilt, rng.choice(ROSE + NUDE[:2]))
    return doc, _info("makeup", "Makeup and Cosmetics Doodles", ["lipstick", "nail polish", "perfume", "mascara", "makeup brush"],
                      ["beauty salon", "cosmetic products", "glamour", "feminine", "beauty shop", "pink"], ROSE[:3], bg)


def spa(rng, W, H, pal):
    bg = rng.choice(["#F4EFEA", "#EEF2EC", "#F6F1EB", "#E8EFEA"])
    doc = Doc(W, H, bg)
    sage, sand, stone = rng.choice(["#9CAF88", "#8FA98B", "#A3B18A"]), "#E7D8C9", "#8D8D8D"
    from .eco import leaf
    cx = W * rng.choice([0.25, 0.75])
    base = H * 0.82
    for k, (w, h) in enumerate(((0.2, 0.08), (0.16, 0.07), (0.12, 0.06), (0.08, 0.05))):   # stacked stones
        y = base - sum(hh for _, hh in ((0.2, 0.08), (0.16, 0.07), (0.12, 0.06), (0.08, 0.05))[:k]) * H - h * H / 2
        doc.add("Stones", Shape(ellipse(cx, y, w * H, h * H / 2 + H * 0.01), fill=mix(stone, bg, 0.15 * k)))
    for k in range(count(9, 2, 40)):
        x = cx + rng.uniform(-0.25, 0.25) * W
        a = -math.pi / 2 + rng.uniform(-0.9, 0.9)
        doc.add("Leaves", Shape(leaf(x, base + H * 0.04, H * rng.uniform(0.25, 0.4), a, 0.3), fill=mix(sage, bg, rng.uniform(0, 0.4))))
    for _ in range(count(14, 0, 120)):   # droplets
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.75)
        if blocked(x, y, W, H):
            continue
        r = H * rng.uniform(0.012, 0.025)
        doc.add("Drops", Shape(smooth_closed([(x, y - r * 1.6), (x + r, y), (x, y + r), (x - r, y)], tension=0.9), fill=mix(sage, "#FFFFFF", 0.5)))
    ox = W - cx
    tcols = [sand, "#FFFFFF", mix(sage, "#FFFFFF", 0.4)]
    for k in range(3):   # folded towel stack
        y = base - k * H * 0.075
        w = H * (0.42 - 0.03 * k)
        doc.add("Towels", Shape(rounded_rect(ox - w / 2, y - H * 0.07, w, H * 0.07, H * 0.02), fill=tcols[k]))
        doc.add("Towels", Shape(rounded_rect(ox - w / 2, y - H * 0.07, w * 0.18, H * 0.07, H * 0.02), fill=shade(tcols[k], -0.08)))
    jar_x = ox + H * 0.32
    doc.add("Towels", Shape(rounded_rect(jar_x - H * 0.06, base - H * 0.13, H * 0.12, H * 0.13, H * 0.02), fill=mix(sage, "#FFFFFF", 0.6)))
    doc.add("Towels", Shape(rounded_rect(jar_x - H * 0.065, base - H * 0.16, H * 0.13, H * 0.035, H * 0.01), fill=sage))
    doc.add("Floor", Shape(rect(0, base + H * 0.02, W, H * 0.2), fill=mix(sand, bg, 0.5)))
    return doc, _info("spa", "Spa and Skincare Background", ["spa stones", "green leaves", "towels", "water drops", "relaxation"],
                      ["wellness", "massage", "zen", "natural skincare", "organic", "calm"], [sage, sand], bg)


GENERATORS = {"makeup": makeup, "spa": spa}
