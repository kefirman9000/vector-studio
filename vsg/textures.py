"""Natural textures as flat vectors: marble veins, wood grain and speckled stone."""
import math

from .core import Doc, Shape, polygon, rect, circle, ellipse, smooth_closed, smooth_open, shade, mix
from .params import S, cells, count, var

STYLES = {
    "marble": "Marble",
    "wood": "Wood grain",
    "speckle": "Speckled stone",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["texture", "natural", "surface", "material", "backdrop"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 8, "ss_categories": ["Backgrounds/Textures", "Abstract"]}


def marble(rng, W, H, pal):
    bg, vein, accent = rng.choice([("#F7F5F2", "#B9B6B1", "#C9A45C"), ("#FFFFFF", "#A7A9AC", "#D4AF37"), ("#1E1E20", "#6B6B70", "#D4AF37"),
                                   ("#F3ECE7", "#C7A99B", "#B08D57"), ("#E9F1EF", "#8FB5AA", "#C9A45C"), ("#2B2236", "#7D6B91", "#E0C07A")])
    doc = Doc(W, H, bg)
    M = max(W, H)
    for k in range(count(rng.randint(5, 9), 2, 40)):   # soft cloudy patches
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Clouds", Shape(ellipse(x, y, M * rng.uniform(0.15, 0.35), M * rng.uniform(0.06, 0.15), rng.uniform(0, math.pi)),
                                fill=mix(bg, vein, rng.uniform(0.04, 0.1))))
    def vein_line(x, y, a, L, width, col, depth=0):
        pts = [(x, y)]
        for i in range(24):
            a += rng.gauss(0, 0.22) * var(1.0)
            x, y = x + math.cos(a) * L / 24, y + math.sin(a) * L / 24
            pts.append((x, y))
        for j in range(len(pts) - 1):   # taper by drawing segments with shrinking width
            w = width * (1 - j / len(pts)) ** 0.6
            doc.add("Veins", Shape(polygon([pts[j], pts[j + 1]], closed=False), stroke=col, width=max(w, width * 0.15), cap="round"))
        if depth < 2:
            for _ in range(rng.randint(1, 3)):
                k = rng.randrange(4, 20)
                bx, by = pts[k]
                vein_line(bx, by, a + rng.choice([-1, 1]) * rng.uniform(0.4, 1.0), L * rng.uniform(0.25, 0.45), width * 0.55, col, depth + 1)
    main_a = rng.uniform(-0.6, 0.6) + (math.pi / 4 if rng.random() < 0.5 else 0)
    for k in range(count(rng.randint(4, 7), 1, 30)):
        x, y = rng.uniform(-0.1, 0.4) * W, rng.uniform(-0.1, 1.1) * H
        vein_line(x, y, main_a + rng.uniform(-0.3, 0.3), M * rng.uniform(0.6, 1.2), M * rng.uniform(0.002, 0.005), mix(vein, bg, rng.uniform(0, 0.4)))
    if rng.random() < 0.7:   # one or two gold veins
        for k in range(rng.randint(1, 2)):
            x, y = rng.uniform(-0.1, 0.3) * W, rng.uniform(0, 1) * H
            vein_line(x, y, main_a + rng.uniform(-0.2, 0.2), M * rng.uniform(0.8, 1.3), M * 0.004, accent)
    return doc, _info("marble", "Luxury Marble Texture", ["marble", "marble texture", "stone veins", "gold veins", "luxury"],
                      ["elegant", "interior", "granite", "wedding", "premium", "backdrop"], [vein, accent], bg)


def wood(rng, W, H, pal):
    base = rng.choice(["#C69C6D", "#A9744F", "#D9B48F", "#8B5A3C", "#E2C29F", "#6F4A33"])
    doc = Doc(W, H, base)
    dark, light = shade(base, -0.22), shade(base, 0.12)
    planks = rng.choice([1, 4, 6, 8])
    vertical = rng.random() < 0.4
    L, Wd = (H, W) if vertical else (W, H)
    pw = Wd / planks
    for p in range(planks):
        y0 = p * pw
        tone = mix(base, rng.choice([dark, light]), rng.uniform(0, 0.25))
        doc.add("Planks", Shape(rect(0, y0, L, pw) if not vertical else rect(y0, 0, pw, L), fill=tone))
        n = cells(int(pw / (Wd * 0.012)), 6, 200)
        for k in range(n):
            yy = y0 + pw * (k + rng.uniform(0.2, 0.8)) / n
            amp = pw * rng.uniform(0.005, 0.02) * var(1.0)
            ph, f = rng.uniform(0, 6), rng.uniform(1.5, 4)
            pts = [(x, yy + amp * math.sin(x / L * math.tau * f + ph)) for x in [L * i / 40 for i in range(41)]]
            if vertical:
                pts = [(y, x) for x, y in pts]
            doc.add("Grain", Shape(smooth_open(pts), stroke=mix(tone, dark, rng.uniform(0.3, 0.8)), width=Wd * rng.uniform(0.0008, 0.0022), cap="butt"))
        for _ in range(rng.randint(0, 2)):   # knots
            kx, ky = rng.uniform(0.1, 0.9) * L, y0 + pw * rng.uniform(0.3, 0.7)
            for r in range(4, 0, -1):
                rx, ry = pw * 0.05 * r, pw * 0.02 * r
                e = ellipse(kx, ky, rx, ry) if not vertical else ellipse(ky, kx, ry, rx)
                doc.add("Knots", Shape(e, stroke=mix(tone, dark, 0.6 + 0.1 * r), width=Wd * 0.0015))
        if planks > 1 and p:
            doc.add("Seams", Shape(polygon([(0, y0), (L, y0)] if not vertical else [(y0, 0), (y0, L)], closed=False), stroke=shade(base, -0.4), width=Wd * 0.004))
    return doc, _info("wood", "Natural Wood Grain Texture", ["wood texture", "wood grain", "wooden planks", "timber", "oak"],
                      ["rustic", "floor", "table top", "natural material", "brown", "board"], [base, dark], base)


def speckle(rng, W, H, pal):
    bg, cols = rng.choice([("#F4F1EC", ["#3C3C3C", "#8C8C8C", "#C8A27A"]), ("#2E2E30", ["#E8E6E1", "#9A9A9A", "#D1A054"]),
                           ("#EDE6DA", ["#6E5B4B", "#B49A7E", "#3D3229"]), ("#E9EEF0", ["#46535A", "#9AAAB2", "#C5CED2"])])
    doc = Doc(W, H, bg)
    M = min(W, H)
    for _ in range(count(int(W * H / (M * M) * 900), 50, 20000)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = M * rng.choice([0.0012, 0.0018, 0.0025, 0.004, 0.006]) * S(1)
        col = rng.choice(cols)
        if rng.random() < 0.8:
            doc.add("Speckles", Shape(circle(x, y, r), fill=col))
        else:
            pts = [(x + math.cos(a) * r * rng.uniform(0.6, 1.4), y + math.sin(a) * r * rng.uniform(0.6, 1.4)) for a in [k * math.tau / 6 for k in range(6)]]
            doc.add("Speckles", Shape(polygon(pts), fill=col))
    return doc, _info("speckle", "Speckled Stone Texture", ["speckled texture", "granite", "stone", "dots texture", "concrete"],
                      ["countertop", "minimal", "neutral", "surface", "speckles", "terrazzo"], cols[:2], bg)


GENERATORS = {"marble": marble, "wood": wood, "speckle": speckle}
