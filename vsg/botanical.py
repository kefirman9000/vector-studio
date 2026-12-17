"""Botanical art: line-art branches, boho arch frames, tropical monstera leaves and a wildflower border.
Flat colors and single-weight strokes."""
import math

from .core import Doc, Shape, Path, polygon, circle, ellipse, smooth_closed, smooth_open, shade, mix, contrast, luminance
from .params import S, count, blocked, get
from .eco import leaf
from . import botan as B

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


def _line_sprig(doc, rng, x, y, L, a, ink, lw, kind, layer="Branches"):
    """Line-art sprig: a curving stem with outlined leaves, each with a midrib (and side veins on big leaves)."""
    curve = rng.uniform(0.25, 0.6) * rng.choice([-1, 1])
    pts = B._curve(x, y, L, a, curve, n=16)
    doc.add(layer, Shape(smooth_open(pts), stroke=ink, width=lw, cap="round"))
    pen = lambda p_, fill=None, stroke=None, width=0: doc.add(layer, Shape(p_, fill=fill, stroke=stroke, width=width))    # noqa: E731
    n = len(pts) - 1
    nl = {"olive": 11, "willow": 13, "round": 9, "fern": 15}[kind]
    for k in range(nl):
        t = 0.12 + 0.82 * k / (nl - 1)
        i = min(n - 1, int(t * n))
        px, py = pts[i]
        ta = B._tangent(pts, i)
        side = 1 if k % 2 else -1
        if kind == "round":
            r = L * 0.075 * (1 - 0.4 * t)
            for sd in (-1, 1):
                la = ta + sd * 1.2
                cx, cy = px + math.cos(la) * r, py + math.sin(la) * r
                pen(ellipse(cx, cy, r, r * 0.82, la), stroke=ink, width=lw)
                pen(Path().M(px, py).L(cx + math.cos(la) * r * 0.5, cy + math.sin(la) * r * 0.5), stroke=ink, width=lw * 0.6)
            continue
        ln = L * {"olive": 0.2, "willow": 0.26, "fern": 0.12}[kind] * (1 - 0.45 * t)
        wd = ln * {"olive": 0.3, "willow": 0.18, "fern": 0.28}[kind]
        for sd in ((side,) if kind != "fern" else (-1, 1)):
            la = ta + sd * (0.7 if kind != "fern" else 1.05)
            p_, T = B.leaf_path(px, py, ln, wd, la, bend=sd * 0.4)
            pen(p_, stroke=ink, width=lw)
            pen(smooth_open([T(ln * 0.05, 0), T(ln * 0.5, 0), T(ln * 0.85, 0)]), stroke=ink, width=lw * 0.6)
            if kind == "olive" and ln > L * 0.12:
                for v in (0.35, 0.6):
                    pen(Path().M(*T(ln * v, 0)).L(*T(ln * (v + 0.12), wd * 0.32 * sd)), stroke=ink, width=lw * 0.45)
    tx, ty = pts[-1]
    if kind != "round":
        p_, T = B.leaf_path(tx, ty, L * 0.1, L * 0.03, B._tangent(pts, n))
        pen(p_, stroke=ink, width=lw)


def branches(rng, W, H, pal):
    bg, ink = _soft(rng)
    doc = Doc(W, H, bg)
    M = min(W, H)
    lw = M * 0.0024
    filled = rng.random() < 0.4
    greens = [mix(ink, bg, t) for t in (0.0, 0.2, 0.38)]
    mode = rng.choice(["corners", "corners", "scatter", "sides"])
    spots = []
    if mode == "corners":
        corners = [(0, 0, 0.75), (W, H, math.pi + 0.75), (W, 0, math.pi - 0.75), (0, H, -0.75)]
        use = corners[:2] if rng.random() < 0.5 else corners[2:]
        if rng.random() < 0.35:
            use = corners
        for cx, cy, a in use:
            for k in range(rng.randint(3, 5)):
                spots.append((cx, cy, a + (k - 2) * 0.32 + rng.uniform(-0.1, 0.1), M * rng.uniform(0.45, 0.7)))
    elif mode == "sides":
        for k in range(count(14, 3, 40)):
            side = rng.choice([0, 1])
            spots.append((0 if side == 0 else W, rng.uniform(0, H), (0 if side == 0 else math.pi) + rng.uniform(-0.7, 0.7), M * rng.uniform(0.35, 0.55)))
    else:
        for k in range(count(12, 3, 60)):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if blocked(x, y, W, H, M * 0.1):
                continue
            spots.append((x, y, rng.uniform(0, math.tau), M * rng.uniform(0.25, 0.4)))
    kinds = rng.sample(["olive", "willow", "round", "fern"] if filled else ["olive", "willow", "fern"], 2)
    for i, (x, y, a, L) in enumerate(spots):
        kind = kinds[i % 2]
        if filled:
            pen = lambda p_, fill=None, stroke=None, width=0, **kw: doc.add("Branches", Shape(p_, fill=fill, stroke=stroke, width=width))   # noqa: E731
            if kind == "round":
                B.eucalyptus(pen, x, y, L, a, greens, rng)
            elif kind == "fern":
                B.fern(pen, x, y, L, a, greens[0], rng)
            else:
                B.sprig(pen, x, y, L, a, greens, rng, leaves=11 if kind == "olive" else 13, size=0.2 if kind == "olive" else 0.25,
                        spread=0.6, curve=0.5)
        else:
            _line_sprig(doc, rng, x, y, L, a, ink, lw, kind)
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
    s_ = min(W, H)
    sun_side = rng.choice([-1, 1])                                 # a boho sun or half rainbow peeking out behind the arch
    sx_, sy_ = cx + sun_side * aw * 0.62, cy - ah * 0.34
    if rng.random() < 0.6:
        doc.add("Sun", Shape(circle(sx_, sy_, s_ * 0.11), fill=cols[3]))
        for k in range(12):
            a = math.tau * k / 12
            doc.add("Sun", Shape(polygon([(sx_ + math.cos(a) * s_ * 0.14, sy_ + math.sin(a) * s_ * 0.14),
                                          (sx_ + math.cos(a) * s_ * 0.18, sy_ + math.sin(a) * s_ * 0.18)], closed=False),
                                 stroke=cols[3], width=s_ * 0.008, cap="round"))
    else:
        for k, col in enumerate([cols[0], cols[1], cols[3]]):
            r = s_ * (0.2 - 0.045 * k)
            doc.add("Sun", Shape(smooth_open([(sx_ + math.cos(t) * r, sy_ + s_ * 0.06 - math.sin(t) * r) for t in [math.pi * i / 24 for i in range(25)]]),
                                 stroke=col, width=s_ * 0.035, cap="round"))
    for k, col in enumerate(cols[:3]):     # nested rainbow arches
        doc.add("Arches", Shape(arch_path(aw * (1.25 - 0.12 * k), ah * (1.08 - 0.06 * k)), fill=col))
    doc.add("Arches", Shape(arch_path(aw * 0.88, ah * 0.9), fill=mix(bg, "#FFFFFF", 0.4)))
    lw = min(W, H) * 0.003
    ink = shade(cols[2], -0.3)
    for k, col in enumerate((mix(cols[1], bg, 0.35), mix(cols[0], bg, 0.25))):   # rolling ground in front
        pts = [(x, H * (0.9 + 0.04 * k) - math.sin(x / W * math.pi * (1.3 + k * 0.6) + k) * H * 0.05) for x in [W * i / 40 for i in range(41)]]
        doc.add("Ground", Shape(polygon(pts + [(W, H), (0, H)]), fill=col))
    for side in (-1, 1):   # full leafy branches over the base corners
        bx = cx + side * aw * 0.62
        by = cy + ah * 0.46
        for k in range(5):
            branch(doc, rng, bx + side * k * s_ * 0.02, by, s_ * rng.uniform(0.3, 0.46), -math.pi / 2 + side * (0.1 + 0.22 * k + rng.uniform(-0.08, 0.08)),
                   ink, lw, rng.choice([cols[2], shade(cols[2], 0.15), shade(cols[2], -0.1), None]), "Sprigs")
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
    sets = [["#E57373", "#FFB74D", "#BA68C8", "#F8F1E7"], ["#E76F51", "#F4A261", "#E9C46A", "#FFFFFF"], ["#9B5DE5", "#F15BB5", "#FEE440", "#FFFFFF"],
            ["#D62828", "#F77F00", "#FCBF49", "#EAE2B7"], ["#B5838D", "#E5989B", "#FFB4A2", "#6D6875"], ["#3A86FF", "#FFBE0B", "#FB5607", "#FFFFFF"]]
    cols = rng.choice(sets)
    if pal.colors and rng.random() < 0.3:
        cols = [c for c in pal.colors if contrast(c, bg) > 1.3][:4] or cols
    cols = (list(cols) * 4)[:max(4, len(cols))]       # a palette with fewer colors repeats them (cols[3] is used)
    doc = Doc(W, H, bg)
    M = min(W, H)
    base = H * (1.02 if get().copy_space != "bottom" else 0.62)
    greens = [mix(ink, "#6A8F4E", 0.5), mix(ink, "#88A76B", 0.4), mix(ink, bg, 0.25)]
    pen_for = lambda layer: (lambda p_, fill=None, stroke=None, width=0, **kw: doc.add(layer, Shape(p_, fill=fill, stroke=stroke, width=width)))  # noqa: E731
    for depth in (0, 1):                                     # a paler back row, then the front row
        pen = pen_for(f"Meadow {depth}")
        fade = 0.45 if depth == 0 else 0.0
        n = count(int(W / (M * (0.035 if depth == 0 else 0.045))), 6, 400)
        for i in range(n):
            x = W * (i + rng.uniform(0, 1)) / n
            h = H * rng.uniform(0.25, 0.5) * (0.85 if depth == 0 else 1.0)
            lean = rng.uniform(-0.12, 0.12) * h
            top = (x + lean, base - h)
            stem = mix(greens[0], bg, fade)
            pen(smooth_open([(x, base), (x + lean * 0.3, base - h * 0.5), top]), stroke=stem, width=M * 0.0028)
            for _ in range(rng.randint(0, 2)):
                ty = base - h * rng.uniform(0.15, 0.6)
                B.leaf(pen, x + lean * (base - ty) / h * 0.4, ty, h * rng.uniform(0.14, 0.22), h * 0.05, -math.pi / 2 + rng.choice([-0.9, 0.9]),
                       mix(rng.choice(greens), bg, fade), rib=False)
            kind = rng.random()
            col = mix(rng.choice(cols[:3]), bg, fade)
            r = M * rng.uniform(0.02, 0.034)
            if kind < 0.28:
                B.daisy(pen, *top, r * 1.3, mix(cols[3], bg, fade), mix("#F4C542", bg, fade), rng)
            elif kind < 0.46:                                # poppy / cosmos: wide rounded petals
                a0 = rng.uniform(0, math.tau)
                for k in range(5):
                    a = a0 + k * math.tau / 5
                    pen(circle(top[0] + math.cos(a) * r * 0.6, top[1] + math.sin(a) * r * 0.6, r * 0.62), fill=col)
                pen(circle(*top, r * 0.3), fill=mix(shade(col, -0.5), bg, fade))
            elif kind < 0.62:                                # tulip
                pen(smooth_closed([(top[0] - r, top[1] - r * 1.3), (top[0] - r * 0.3, top[1] - r * 0.6), (top[0], top[1] - r * 1.4),
                                   (top[0] + r * 0.3, top[1] - r * 0.6), (top[0] + r, top[1] - r * 1.3), (top[0] + r * 0.8, top[1]),
                                   (top[0], top[1] + r * 0.3), (top[0] - r * 0.8, top[1])], tension=0.6), fill=col)
            elif kind < 0.78:                                # lavender spike
                for k in range(7):
                    for sgn in (-1, 1):
                        pen(ellipse(top[0] + sgn * r * 0.26, top[1] + k * r * 0.4, r * 0.3, r * 0.4, sgn * 0.5), fill=shade(col, -0.08 * sgn))
            elif kind < 0.9:                                 # grass seed head
                for k in range(6):
                    pen(ellipse(top[0] + (r * 0.12 if k % 2 else -r * 0.12), top[1] + k * r * 0.35, r * 0.14, r * 0.28, 0.4 * (1 if k % 2 else -1)),
                        fill=mix("#D4B26A", bg, fade))
            else:                                            # baby's breath
                B.filler(pen, x + lean * 0.6, base - h * 0.75, h * 0.3, -math.pi / 2, mix("#FFFFFF", bg, fade * 0.5), stem, rng, n=5)
        for _ in range(count(int(W / (M * 0.012)), 10, 800)):  # grass blades along the base
            x = rng.uniform(0, W)
            gh = H * rng.uniform(0.05, 0.14)
            lean = rng.uniform(-0.3, 0.3) * gh
            pen(Path().M(x - M * 0.004, base).C(x, base - gh * 0.5, x + lean * 0.5, base - gh * 0.8, x + lean, base - gh)
                .C(x + lean * 0.4, base - gh * 0.7, x + M * 0.002, base - gh * 0.4, x + M * 0.004, base).Z(),
                fill=mix(rng.choice(greens), bg, fade))
    return doc, _info("wildflowers", "Wildflower Meadow Border", ["wildflowers", "flower border", "meadow", "daisies", "tulips"],
                      ["spring", "summer", "garden", "floral banner", "copy space", "hand drawn"], cols[:3], bg)


GENERATORS = {"branches": branches, "arch": arch, "monstera": monstera, "wildflowers": wildflowers}

from . import art7 as _a7b      # noqa: E402  vintage botanical engraving
STYLES["botanical_engraving"] = "Vintage botanical engraving"
GENERATORS["botanical_engraving"] = _a7b.botanical_engraving
