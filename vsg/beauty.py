"""Beauty and cosmetics: makeup doodles and a calm spa/skincare background. Flat colors only."""
import math

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix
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


SPA = [("#F3E9E2", "#E7CFC2", "#C98F7A", "#9CAF88"), ("#EEF2EC", "#D8E2D3", "#7E9C7A", "#B9A38B"), ("#F6EFE8", "#EAD9CB", "#B88A72", "#8FA98B"),
       ("#EDE7F2", "#DCD0E8", "#9C86B8", "#8FA98B"), ("#E9F0F2", "#D2E1E5", "#6E9AA6", "#A3B18A"), ("#F7F1E6", "#EADFC8", "#C8A265", "#7E9C7A")]


def _cyl(doc, cx, top, w, h, col, layer="Podium"):
    ry = w * 0.12
    doc.add(layer, Shape(rect(cx - w / 2, top, w, h), fill=shade(col, -0.06)))
    doc.add(layer, Shape(rect(cx - w / 2, top, w * 0.25, h), fill=shade(col, -0.1)))
    doc.add(layer, Shape(ellipse(cx, top + h, w / 2, ry), fill=shade(col, -0.06)))
    doc.add(layer, Shape(ellipse(cx, top, w / 2, ry), fill=mix(col, "#FFFFFF", 0.25)))


def _bottle(doc, kind, cx, base, s, col, accent, layer="Products"):
    hl = mix(col, "#FFFFFF", 0.45)
    if kind == "pump":
        w, h = s * 0.55, s * 1.25
        doc.add(layer, Shape(rounded_rect(cx - w / 2, base - h, w, h, w * 0.18), fill=col))
        doc.add(layer, Shape(rect(cx - w * 0.2, base - h - s * 0.12, w * 0.4, s * 0.12), fill=accent))
        doc.add(layer, Shape(rect(cx - w * 0.06, base - h - s * 0.32, w * 0.12, s * 0.2), fill=accent))
        doc.add(layer, Shape(rounded_rect(cx - w * 0.06, base - h - s * 0.36, w * 0.5, s * 0.07, s * 0.03), fill=accent))
        lab = (cx - w * 0.36, base - h * 0.62, w * 0.72, h * 0.3)
    elif kind == "dropper":
        w, h = s * 0.48, s * 0.8
        doc.add(layer, Shape(rounded_rect(cx - w / 2, base - h, w, h, w * 0.22), fill=col))
        doc.add(layer, Shape(rect(cx - w * 0.22, base - h - s * 0.12, w * 0.44, s * 0.13), fill=accent))
        doc.add(layer, Shape(rounded_rect(cx - w * 0.16, base - h - s * 0.42, w * 0.32, s * 0.32, w * 0.16), fill=shade(accent, -0.15)))
        lab = (cx - w * 0.36, base - h * 0.62, w * 0.72, h * 0.32)
    elif kind == "jar":
        w, h = s * 0.85, s * 0.5
        doc.add(layer, Shape(rounded_rect(cx - w / 2, base - h, w, h, s * 0.08), fill=col))
        doc.add(layer, Shape(rounded_rect(cx - w * 0.53, base - h - s * 0.2, w * 1.06, s * 0.22, s * 0.05), fill=accent))
        lab = (cx - w * 0.36, base - h * 0.72, w * 0.72, h * 0.42)
    else:                                                       # tube standing on its cap
        w, h = s * 0.5, s * 1.1
        doc.add(layer, Shape(rounded_rect(cx - w * 0.3, base - s * 0.18, w * 0.6, s * 0.18, s * 0.04), fill=accent))
        doc.add(layer, Shape(polygon([(cx - w * 0.38, base - s * 0.18), (cx + w * 0.38, base - s * 0.18), (cx + w / 2, base - h), (cx - w / 2, base - h)]),
                             fill=col))
        doc.add(layer, Shape(rect(cx - w / 2, base - h - s * 0.05, w, s * 0.06), fill=shade(col, -0.12)))
        lab = (cx - w * 0.3, base - h * 0.7, w * 0.6, h * 0.3)
    x, y, lw, lh = lab
    doc.add(layer, Shape(rounded_rect(x, y, lw, lh, lw * 0.06), fill=mix(col, "#FFFFFF", 0.7)))
    doc.add(layer, Shape(rect(x + lw * 0.2, y + lh * 0.3, lw * 0.6, lh * 0.12), fill=accent))
    doc.add(layer, Shape(rect(x + lw * 0.28, y + lh * 0.55, lw * 0.44, lh * 0.07), fill=mix(accent, "#FFFFFF", 0.3)))
    doc.add(layer, Shape(rect(cx + s * 0.12 * (1 if kind != "jar" else 2.5), base - s * (1.0 if kind == "pump" else 0.6 if kind != "jar" else 0.42),
                              s * 0.05, s * (0.6 if kind == "pump" else 0.35 if kind != "jar" else 0.25)), fill=hl))


def spa(rng, W, H, pal):
    """Cosmetic products on pastel podiums in front of an arch, with leaves behind, stones and drops."""
    from . import botan as B
    bg, arch_c, prod, green = rng.choice(SPA)
    doc = Doc(W, H, bg)
    s = min(W, H)
    pen = lambda p_, fill=None, stroke=None, width=0, **kw: doc.add("Leaves", Shape(p_, fill=fill, stroke=stroke, width=width))   # noqa: E731
    cx = W * rng.choice([0.5, 0.5, 0.62, 0.38])
    floor_y = H * 0.84
    aw, ah = s * 0.75, s * 0.86                                # backdrop arch
    arch = Path().M(cx - aw / 2, floor_y).L(cx - aw / 2, floor_y - ah + aw / 2)
    arch.C(cx - aw / 2, floor_y - ah - aw * 0.05, cx + aw / 2, floor_y - ah - aw * 0.05, cx + aw / 2, floor_y - ah + aw / 2).L(cx + aw / 2, floor_y).Z()
    doc.add("Arch", Shape(arch, fill=arch_c))
    if rng.random() < 0.5:
        doc.add("Arch", Shape(circle(cx + aw * 0.55, floor_y - ah * 0.85, s * 0.09), fill=mix(prod, bg, 0.55)))
    greens = [green, shade(green, -0.15), mix(green, "#FFFFFF", 0.2)]
    for side in (-1, 1):                                       # foliage peeking from behind the podiums
        for k in range(3):
            a = -math.pi / 2 + side * (0.35 + 0.3 * k) + rng.uniform(-0.1, 0.1)
            B.sprig(pen, cx + side * aw * 0.35, floor_y - s * 0.08, s * rng.uniform(0.45, 0.62), a, greens, rng, leaves=9, size=0.26, curve=0.3)
        if rng.random() < 0.6:
            B.eucalyptus(pen, cx + side * aw * 0.42, floor_y - s * 0.05, s * 0.45, -math.pi / 2 + side * 0.25, [mix(g, "#B9CBC6", 0.4) for g in greens], rng)
    doc.add("Floor", Shape(rect(0, floor_y, W, H - floor_y), fill=mix(arch_c, bg, 0.4)))
    doc.add("Floor", Shape(rect(0, floor_y, W, s * 0.006), fill=shade(arch_c, -0.08)))
    pods = [(cx - s * 0.18, s * 0.34, s * 0.26), (cx + s * 0.13, s * 0.38, s * 0.15)]
    if rng.random() < 0.5:
        pods.append((cx + s * 0.36, s * 0.22, s * 0.09))
    pcols = [mix(arch_c, "#FFFFFF", 0.3), shade(arch_c, -0.06), mix(prod, "#FFFFFF", 0.55)]
    tops = []
    for i, (px, pw, ph) in enumerate(pods):
        top = floor_y - ph
        _cyl(doc, px, top, pw, ph, pcols[i % 3], layer=f"Podium {i}")
        tops.append((px, top, pw))
    kinds = rng.sample(["pump", "dropper", "jar", "tube"], len(tops))
    accent = rng.choice(["#D4AF37", "#E8E1D8", shade(prod, -0.35), "#FFFFFF"])
    for i, ((px, top, pw), kind) in enumerate(zip(tops, kinds)):
        _bottle(doc, kind, px, top + pw * 0.05, s * (0.32 if i == 0 else 0.27 if i == 1 else 0.17),
                rng.choice([prod, mix(prod, "#FFFFFF", 0.3), shade(prod, -0.1)]), accent, layer=f"Products {i}")
    for k, (w, h) in enumerate(((0.16, 0.05), (0.12, 0.045), (0.08, 0.04))):   # stacked stones on the floor
        sx = cx - s * 0.48
        y = floor_y + s * 0.06 - sum(hh for _, hh in ((0.16, 0.05), (0.12, 0.045), (0.08, 0.04))[:k]) * s
        doc.add("Stones", Shape(ellipse(sx, y - h * s / 2, w * s / 2, h * s / 2 + s * 0.006), fill=mix("#8D8D8D", bg, 0.2 + 0.15 * k)))
    for _ in range(count(10, 0, 80)):                          # drops
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.6)
        if blocked(x, y, W, H) or abs(x - cx) < aw * 0.6:
            continue
        r = s * rng.uniform(0.008, 0.016)
        doc.add("Drops", Shape(smooth_closed([(x, y - r * 1.6), (x + r, y), (x, y + r), (x - r, y)], tension=0.9), fill=mix(green, "#FFFFFF", 0.55)))
    return doc, _info("spa", "Spa and Skincare Products on Podiums", ["skincare bottles", "podium", "cosmetic products", "green leaves", "spa stones"],
                      ["wellness", "natural skincare", "organic cosmetics", "product display", "beauty", "calm"], [prod, green], bg)


GENERATORS = {"makeup": makeup, "spa": spa}
from . import handart as _hand3d  # noqa: E402  the reference hand
STYLES["hand_spa"] = _hand3d.STYLES["hand_spa"]
GENERATORS["hand_spa"] = _hand3d.hand_spa
