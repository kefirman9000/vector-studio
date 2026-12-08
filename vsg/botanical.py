"""Botanical art: line-art branches, boho arch frames, tropical monstera leaves and a wildflower border.
Flat colors and single-weight strokes."""
import math

from .core import Doc, Shape, Path, polygon, circle, ellipse, smooth_closed, smooth_open, shade, mix, contrast, luminance
from .params import S, count, blocked, get
from .eco import leaf

STYLES = {
    "branches": "Line art leafy branches",
    "arch": "Boho arch frame",
    "monstera": "Tropical monstera leaves",
    "wildflowers": "Wildflower border",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["botanical", "leaves", "floral", "nature", "elegant"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 14, "ss_categories": ["Nature", "Backgrounds/Textures"]}


def _soft(rng):
    return rng.choice([("#FBF7F0", "#3F4A3C"), ("#F6F1E9", "#5B6B4F"), ("#FFFFFF", "#2F3E36"), ("#F4EFE6", "#7A5C45"),
                       ("#EEF3EC", "#33503D"), ("#1F2A24", "#D9C9A3")])


def branch(doc, rng, x, y, L, a, col, lw, filled=None, layer="Branches", style=None):
    """A curved stem with paired leaves, drawn as outlines (or filled)."""
    bend = rng.uniform(-0.35, 0.35)
    pts = [(x + math.cos(a + bend * t) * L * t, y + math.sin(a + bend * t) * L * t) for t in [k / 12 for k in range(13)]]
    doc.add(layer, Shape(smooth_open(pts), stroke=col, width=lw, cap="round"))
    style = style or rng.choice(["pointed", "round", "eucalyptus"])
    n = len(pts) - 2
    for k, (px, py) in enumerate(pts[2:-1]):
        t = (k + 2) / 12
        da = a + bend * t
        size = L * (0.22 - 0.1 * t) * (0.8 if style == "eucalyptus" else 1)
        for sgn in (-1, 1):
            if style == "eucalyptus" and (k + (sgn > 0)) % 2:
                continue
            la = da + sgn * (0.75 if style != "round" else 1.0)
            if style == "round":
                cx, cy = px + math.cos(la) * size * 0.45, py + math.sin(la) * size * 0.45
                shp = ellipse(cx, cy, size * 0.45, size * 0.3, la)
            else:
                shp = leaf(px, py, size, la, 0.38 if style == "pointed" else 0.5)
            doc.add(layer, Shape(shp, fill=filled, stroke=None if filled else col, width=0 if filled else lw))
            if not filled and style == "pointed":
                doc.add(layer, Shape(smooth_open([(px, py), (px + math.cos(la) * size * 0.75, py + math.sin(la) * size * 0.75)]),
                                     stroke=col, width=lw * 0.7, cap="round"))
    tip = pts[-1]
    doc.add(layer, Shape(leaf(*tip, L * 0.12, a + bend, 0.4), fill=filled, stroke=None if filled else col, width=0 if filled else lw))


def branches(rng, W, H, pal):
    bg, ink = _soft(rng)
    doc = Doc(W, H, bg)
    M = min(W, H)
    lw = M * 0.0028
    filled = rng.random() < 0.35
    fills = [mix(ink, bg, t) for t in (0.0, 0.25, 0.45)]
    mode = rng.choice(["corners", "scatter", "sides"])
    spots = []
    if mode == "corners":
        for cx, cy, a in ((0, 0, 0.6), (W, H, math.pi + 0.6), (W, 0, math.pi - 0.6), (0, H, -0.6)):
            if rng.random() < 0.75:
                for k in range(rng.randint(1, 2)):
                    spots.append((cx, cy, a + (k - 0.5) * 0.7 + rng.uniform(-0.15, 0.15), M * rng.uniform(0.38, 0.55)))
    elif mode == "sides":
        for k in range(count(10, 3, 40)):
            side = rng.choice([0, 1])
            spots.append((0 if side == 0 else W, rng.uniform(0, H), (0 if side == 0 else math.pi) + rng.uniform(-0.6, 0.6), M * rng.uniform(0.3, 0.5)))
    else:
        for k in range(count(9, 3, 60)):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if blocked(x, y, W, H, M * 0.1):
                continue
            spots.append((x, y, rng.uniform(0, math.tau), M * rng.uniform(0.2, 0.32)))
    for (x, y, a, L) in spots:
        branch(doc, rng, x, y, L, a, ink, lw, rng.choice(fills) if filled else None)
    return doc, _info("branches", "Botanical Line Art Branches", ["line art", "leafy branches", "eucalyptus", "olive branch", "hand drawn leaves"],
                      ["minimalist", "wedding", "greenery", "boho", "invitation", "organic"], [ink], bg)


def arch(rng, W, H, pal):
    bg = rng.choice(["#F6EEE3", "#F3E6DA", "#EFE7DD", "#F7F0EA"])
    cols = rng.choice([["#C97C5D", "#E8B49A", "#7D8F69", "#D9A441"], ["#B5838D", "#E5989B", "#6D6875", "#FFCDB2"],
                       ["#A3B18A", "#588157", "#DDA15E", "#BC6C25"], ["#D4A373", "#CCD5AE", "#E9EDC9", "#FAEDCD"]])
    doc = Doc(W, H, bg)
    cx, cy = W / 2, H * 0.55
    aw, ah = min(W * 0.36, H * 0.52), H * 0.72
    def arch_path(w, h):
        top = cy - h / 2 + w / 2
        pts = [(cx - w / 2, cy + h / 2), (cx - w / 2, top)] + [(cx - math.cos(t) * w / 2, top - math.sin(t) * w / 2) for t in [k * math.pi / 16 for k in range(17)]] + \
              [(cx + w / 2, cy + h / 2)]
        return polygon(pts)
    for k, col in enumerate(cols[:3]):     # nested rainbow arches
        doc.add("Arches", Shape(arch_path(aw * (1.25 - 0.12 * k), ah * (1.08 - 0.06 * k)), fill=col))
    doc.add("Arches", Shape(arch_path(aw * 0.88, ah * 0.9), fill=mix(bg, "#FFFFFF", 0.4)))
    lw = min(W, H) * 0.003
    ink = shade(cols[2], -0.3)
    for side in (-1, 1):   # botanical sprigs over the base corners
        bx = cx + side * aw * 0.6
        by = cy + ah * 0.48
        for k in range(3):
            branch(doc, rng, bx, by, min(W, H) * rng.uniform(0.25, 0.35), -math.pi / 2 + side * rng.uniform(0.2, 0.9), ink, lw,
                   rng.choice([cols[2], shade(cols[2], 0.15), None]), "Sprigs")
    for _ in range(count(18, 0, 200)):    # little boho dots and suns
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if abs(x - cx) < aw * 0.7:
            continue
        doc.add("Dots", Shape(circle(x, y, min(W, H) * rng.uniform(0.004, 0.009)), fill=rng.choice(cols)))
    return doc, _info("arch", "Boho Arch Frame With Botanical Leaves", ["boho arch", "arch frame", "rainbow arch", "botanical", "copy space"],
                      ["wedding invitation", "boho style", "terracotta", "mid century", "social media", "minimal"], cols[:3], bg)


def _monstera(cx, cy, L, a):
    """Monstera leaf: heart-shaped outline with elongated holes, as one even-odd path."""
    ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (cx + (u * ca - v * sa) * L, cy + (u * sa + v * ca) * L)
    half = [(0.0, -0.22), (0.08, -0.42), (0.33, -0.5), (0.66, -0.41), (0.9, -0.17), (1.0, 0.0)]
    outline = [(0.12, 0.0)] + half + [(u, -v) for u, v in reversed(half[:-1])]
    p = Path()
    p.cmds.extend(smooth_closed([T(u, v) for u, v in outline], tension=0.8).cmds)
    edge = lambda u: 0.5 * math.sin(math.pi * min(0.98, max(0.05, u * 0.95 + 0.04))) ** 0.8
    for side in (-1, 1):
        for k in range(4):
            u = 0.22 + k * 0.17
            v0, v1 = 0.12, 0.78 * edge(u + 0.04)
            w = 0.03
            p.cmds.extend(smooth_closed([T(u - w, side * v0), T(u + w, side * v0), T(u + 0.05 + w, side * v1), T(u + 0.05 - w, side * v1)],
                                        tension=0.4).cmds)
    return p, T


def monstera(rng, W, H, pal):
    dark = rng.random() < 0.4
    bg = rng.choice(["#0F2A1E", "#14281D", "#10241B"]) if dark else rng.choice(["#FDF8EF", "#F4EFE6", "#FFF5EC", "#EAF4EE"])
    doc = Doc(W, H, bg)
    greens = ["#1B5E20", "#2E7D32", "#388E3C", "#43A047", "#2F6B45", "#4C8C5A"]
    M = min(W, H)
    spots = []
    for cx, cy, base in ((0, 0, 0.75), (W, 0, math.pi - 0.75), (W, H, math.pi + 0.75), (0, H, -0.75)):
        if rng.random() < 0.8:
            for k in range(rng.randint(2, 4)):
                spots.append((cx + rng.uniform(-0.05, 0.05) * W, cy + rng.uniform(-0.05, 0.05) * H, base + rng.uniform(-0.6, 0.6)))
    rng.shuffle(spots)
    for (x, y, a) in spots:
        kind = rng.random()
        L = M * rng.uniform(0.32, 0.48)
        col = rng.choice(greens)
        if kind < 0.55:
            p, T = _monstera(x, y, L, a)
            doc.add("Leaves", Shape(polygon([(x, y), T(0.02, 0)], closed=False), stroke=shade(col, -0.2), width=L * 0.02, cap="round"))
            doc.add("Leaves", Shape(p, fill=col, evenodd=True))
            doc.add("Leaves", Shape(smooth_open([T(0.02, 0), T(0.5, 0.01), T(0.95, 0)]), stroke=shade(col, 0.2), width=L * 0.012, cap="round"))
        else:   # palm frond: stem with many narrow leaflets
            ca, sa = math.cos(a), math.sin(a)
            doc.add("Leaves", Shape(smooth_open([(x, y), (x + ca * L, y + sa * L)]), stroke=col, width=L * 0.015, cap="round"))
            for k in range(14):
                t = 0.15 + k / 16
                px, py = x + ca * L * t, y + sa * L * t
                for sgn in (-1, 1):
                    doc.add("Leaves", Shape(leaf(px, py, L * 0.35 * (1 - t * 0.6), a + sgn * 0.9, 0.14), fill=col))
    if rng.random() < 0.5:   # a few accent flowers
        for _ in range(count(3, 0, 20)):
            x, y = rng.uniform(0.1, 0.9) * W, rng.uniform(0.1, 0.9) * H
            if blocked(x, y, W, H) or (W * 0.3 < x < W * 0.7 and H * 0.3 < y < H * 0.7):
                continue
            col = rng.choice(["#FF7043", "#F06292", "#FFB74D"])
            for k in range(5):
                doc.add("Flowers", Shape(leaf(x, y, M * 0.06, k * math.tau / 5, 0.5), fill=col))
            doc.add("Flowers", Shape(circle(x, y, M * 0.012), fill="#FFD54F"))
    return doc, _info("monstera", "Tropical Monstera and Palm Leaves", ["monstera", "palm leaves", "tropical leaves", "jungle", "exotic plants"],
                      ["summer", "tropical background", "frame", "rainforest", "hawaii", "paradise"], greens[:3], bg)


def wildflowers(rng, W, H, pal):
    bg, ink = _soft(rng)
    cols = [c for c in pal.colors if contrast(c, bg) > 1.4] or ["#E57373", "#FFB74D", "#BA68C8"]
    doc = Doc(W, H, bg)
    base = H * (0.98 if get().copy_space != "bottom" else 0.6)
    lw = min(W, H) * 0.0028
    n = count(int(W / (min(W, H) * 0.05)), 6, 300)
    for i in range(n):
        x = W * (i + rng.uniform(0, 1)) / n
        h = H * rng.uniform(0.18, 0.42)
        lean = rng.uniform(-0.1, 0.1) * h
        top = (x + lean, base - h)
        doc.add("Stems", Shape(smooth_open([(x, base), (x + lean * 0.3, base - h * 0.5), top]), stroke=ink, width=lw, cap="round"))
        if rng.random() < 0.5:
            doc.add("Stems", Shape(leaf(x + lean * 0.2, base - h * 0.35, h * 0.2, -math.pi / 2 + rng.choice([-0.8, 0.8]), 0.35), fill=mix(ink, bg, 0.2)))
        kind = rng.random()
        col = rng.choice(cols)
        r = min(W, H) * rng.uniform(0.018, 0.03)
        if kind < 0.4:     # daisy
            for k in range(8):
                doc.add("Flowers", Shape(leaf(*top, r * 1.6, k * math.pi / 4, 0.35), fill=col))
            doc.add("Flowers", Shape(circle(*top, r * 0.45), fill="#FFD54F"))
        elif kind < 0.65:  # tulip
            doc.add("Flowers", Shape(smooth_closed([(top[0] - r, top[1] - r * 1.3), (top[0] - r * 0.3, top[1] - r * 0.6), (top[0], top[1] - r * 1.4),
                                                    (top[0] + r * 0.3, top[1] - r * 0.6), (top[0] + r, top[1] - r * 1.3), (top[0] + r * 0.8, top[1]),
                                                    (top[0], top[1] + r * 0.3), (top[0] - r * 0.8, top[1])], tension=0.6), fill=col))
        elif kind < 0.85:  # lavender
            for k in range(6):
                for sgn in (-1, 1):
                    doc.add("Flowers", Shape(ellipse(top[0] + sgn * r * 0.25, top[1] + k * r * 0.45, r * 0.25, r * 0.35), fill=col))
        else:              # berry sprig
            for k in range(4):
                doc.add("Flowers", Shape(circle(top[0] + rng.uniform(-1, 1) * r, top[1] + rng.uniform(-1, 1) * r, r * 0.35), fill=col))
    return doc, _info("wildflowers", "Wildflower Meadow Border", ["wildflowers", "flower border", "meadow", "daisies", "tulips"],
                      ["spring", "summer", "garden", "floral banner", "copy space", "hand drawn"], cols[:3], bg)


GENERATORS = {"branches": branches, "arch": arch, "monstera": monstera, "wildflowers": wildflowers}
