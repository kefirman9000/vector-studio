"""Heart art: one big heart made many ways, every inside cut to the heart's edge as real geometry. A mosaic of little
hearts, rainbow stripes, a dotted world map, layered paper-cut hearts, confetti, a leaf and flower wreath, a one-line
drawing and heart balloons."""
import math

from .core import Doc, Shape, Path, rect, polygon, circle, ellipse, smooth_open, smooth_closed, shade, mix, luminance, star
from .clipshape import clip

PALETTES = [["#FF5D8F", "#FF8FAB", "#FFB3C6", "#FB6F92", "#C9184A"], ["#E53935", "#FB8C00", "#FDD835", "#43A047", "#1E88E5", "#8E24AA"],
            ["#F94144", "#F3722C", "#F9C74F", "#90BE6D", "#43AA8B", "#577590"], ["#D00000", "#E85D04", "#FFBA08", "#9D0208", "#F48C06"],
            ["#B5838D", "#E5989B", "#FFB4A2", "#FFCDB2", "#6D6875"], ["#7209B7", "#B5179E", "#F72585", "#4361EE", "#4CC9F0"]]


def heart(cx, cy, size, n=120):
    """A smooth heart about `size` wide, centred on its bounding box."""
    pts = []
    for k in range(n):
        t = math.tau * k / n
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 32, cy + (y - 2.5) * size / 32))
    return polygon(pts)


def _cut(doc, layer, shapes, outline):
    for sh in clip(shapes, outline):
        doc.add(layer, sh)


def heart_art(rng, W, H, pal):
    s = min(W, H)
    cols = list(rng.choice(PALETTES))
    kind = rng.choice(["mosaic", "stripes", "world", "papercut", "confetti", "wreath", "oneline", "balloons"])
    light = rng.random() < 0.75
    bg = rng.choice(["#FFFFFF", "#FFF5F7", "#FDF6EE", "#F4F1FA"]) if light else rng.choice(["#1A1423", "#14213D", "#2B0F1E"])
    ink = "#2B2B2B" if light else "#F5F5F5"
    doc = Doc(W, H, bg)
    side = rng.choice([-1, 0, 1]) if kind not in ("balloons", "oneline") else 0
    cx = W / 2 + side * W * 0.2
    cy = H * 0.5
    size = min(W * 0.55, H * 0.9) * (0.85 if side else 1.0)
    hp = heart(cx, cy, size)
    x0, y0, x1, y1 = cx - size / 2, cy - size * 0.47, cx + size / 2, cy + size * 0.47
    if kind == "mosaic":                                      # a grid of small hearts in a gradient, cut at the edge
        k = size / rng.choice([11, 14, 17])
        tmp = []
        j = 0
        y = y0 - k
        while y < y1 + k:
            x = x0 - k + (k / 2 if j % 2 else 0)
            while x < x1 + k:
                t = ((x - x0) / size + (y - y0) / size) / 2
                ci = max(0, min(len(cols) - 2, int(t * (len(cols) - 1))))
                col = mix(cols[ci], cols[ci + 1], t * (len(cols) - 1) - ci)
                tmp.append(Shape(heart(x, y, k * 0.82, 40), fill=col))
                x += k
            y += k * 0.92
            j += 1
        _cut(doc, "Heart", tmp, hp)
        what = "Heart Made of Little Hearts"
    elif kind == "stripes":                                   # rainbow bands, straight or diagonal
        n = rng.choice([6, 7, 9, 12])
        ang = rng.choice([0.0, 0.0, -0.5, 0.5, math.pi / 2])
        tmp = []
        L = size * 1.6
        for i in range(n):
            a0 = -L / 2 + L * i / n
            band = polygon([(-L, a0), (L, a0), (L, a0 + L / n * 1.6), (-L, a0 + L / n * 1.6)]).rotate(ang, 0, 0).translate(cx, cy)
            tmp.append(Shape(band, fill=cols[i % len(cols)]))
        _cut(doc, "Heart", tmp, hp)
        what = "Rainbow Striped Heart"
    elif kind == "world":                                     # a dotted world map inside the heart
        from .worldmask import land
        doc.add("Heart", Shape(hp, fill=mix(bg, cols[0], 0.12) if light else mix(bg, cols[0], 0.2)))
        step = size / 70
        tmp = []
        for j in range(int((y1 - y0) / step) + 2):
            for i in range(int((x1 - x0) / step) + 2):
                x, y = x0 + i * step, y0 + j * step
                lon = (x - x0) / size * 360 - 180
                lat = 85 - (y - y0) / (y1 - y0) * 145
                if land(lon, lat):
                    t = (x - x0) / size
                    tmp.append(Shape(circle(x, y, step * 0.36), fill=cols[min(len(cols) - 1, int(t * len(cols)))]))
        _cut(doc, "Heart", tmp, hp)
        what = "Heart with a Dotted World Map"
    elif kind == "papercut":                                  # nested paper hearts, each with a soft shadow
        n = rng.choice([5, 6, 7])
        base = rng.choice(cols)
        for i in range(n):
            f = 1 - i * 0.8 / n
            h_ = heart(cx, cy + size * 0.02 * i, size * f)
            doc.add("Heart", Shape(h_.translate(s * 0.006, s * 0.01), fill=mix(shade(base, -0.45), bg, 0.55)))
            doc.add("Heart", Shape(h_, fill=mix(base, "#FFFFFF", 0.62 - 0.62 * i / (n - 1)) if light else mix(base, bg, 0.6 - 0.6 * i / (n - 1))))
        what = "Layered Paper Cut Heart"
    elif kind == "confetti":                                  # dots, stars and tiny hearts tossed into the heart
        tmp = [Shape(hp, fill=mix(bg, cols[0], 0.08))]
        for _ in range(900):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            r = size * rng.uniform(0.008, 0.026)
            c = rng.choice(cols)
            kk = rng.random()
            if kk < 0.55:
                tmp.append(Shape(circle(x, y, r), fill=c))
            elif kk < 0.75:
                tmp.append(Shape(star(x, y, r * 1.3, r * 0.55, 5), fill=c))
            elif kk < 0.9:
                tmp.append(Shape(heart(x, y, r * 2.2, 30), fill=c))
            else:
                a = rng.uniform(0, math.pi)
                tmp.append(Shape(polygon([(x - r * 1.6, y - r * 0.4), (x + r * 1.6, y - r * 0.4), (x + r * 1.6, y + r * 0.4), (x - r * 1.6, y + r * 0.4)]).rotate(a, x, y), fill=c))
        _cut(doc, "Heart", tmp, hp)
        what = "Confetti Heart"
    elif kind == "wreath":                                    # leaves and little flowers along the heart's outline
        greens = ["#5B8C5A", "#77A86B", "#3E6B48", "#9CC5A1"]
        outline = [(c[1], c[2]) for c in hp.cmds if len(c) >= 3]
        for i in range(0, len(outline), 2):
            x, y = outline[i]
            nx_, ny_ = outline[(i + 1) % len(outline)]
            tang = math.atan2(ny_ - y, nx_ - x)
            for sgn in (-1, 1):
                a = tang + sgn * 0.9
                L = size * rng.uniform(0.06, 0.09)
                doc.add("Leaves", Shape(ellipse(x + math.cos(a) * L * 0.5, y + math.sin(a) * L * 0.5, L * 0.5, L * 0.2, a), fill=rng.choice(greens)))
        doc.add("Leaves", Shape(hp, stroke=greens[2], width=s * 0.004))
        for i in rng.sample(range(len(outline)), 14):
            x, y = outline[i]
            r = size * rng.uniform(0.025, 0.04)
            c = rng.choice(cols)
            for p in range(5):
                a = math.tau * p / 5
                doc.add("Flowers", Shape(circle(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8, r * 0.6), fill=c))
            doc.add("Flowers", Shape(circle(x, y, r * 0.45), fill="#FFD166"))
        what = "Heart Wreath of Leaves and Flowers"
    elif kind == "oneline":                                   # one continuous line coming in, drawing the heart, going out
        outline = [(c[1], c[2]) for c in hp.cmds if len(c) >= 3]
        k0 = len(outline) // 2                                # start and end at the bottom tip
        ring = outline[k0:] + outline[:k0 + 1]
        tip = ring[0]
        lead_in = [(0, tip[1] - size * 0.05), (W * 0.2, tip[1] - size * 0.02), (cx - size * 0.15, tip[1] + size * 0.03)]
        lead_out = [(cx + size * 0.15, tip[1] + size * 0.03), (W * 0.8, tip[1] - size * 0.02), (W, tip[1] - size * 0.05)]
        pts = lead_in + ring + lead_out
        doc.add("Line", Shape(smooth_open(pts), stroke=rng.choice([ink, cols[0]]), width=s * 0.006, cap="round", join="round"))
        if rng.random() < 0.6:
            doc.add("Line", Shape(heart(cx + size * 0.28, cy - size * 0.33, size * 0.12), fill=cols[0]))
        what = "One Line Drawing Heart"
    else:                                                     # heart balloons on strings
        n = rng.randint(3, 7)
        knots = []
        for i in range(n):
            bx = W * (0.15 + 0.7 * (i + rng.uniform(0.2, 0.8)) / n)
            by = H * rng.uniform(0.25, 0.45)
            r = s * rng.uniform(0.2, 0.3)
            col = cols[i % len(cols)]
            tail = H * 0.98
            doc.add("Strings", Shape(smooth_open([(bx, by + r * 0.5), (bx + rng.uniform(-1, 1) * s * 0.03, (by + tail) / 2), (W / 2 + rng.uniform(-1, 1) * s * 0.03, tail)]),
                                     stroke=mix(ink, bg, 0.45), width=s * 0.002))
            knots.append((bx, by, r, col))
        for bx, by, r, col in knots:
            doc.add("Balloons", Shape(heart(bx, by, r), fill=col))
            doc.add("Balloons", Shape(polygon([(bx - r * 0.05, by + r * 0.52), (bx + r * 0.05, by + r * 0.52), (bx + r * 0.07, by + r * 0.58), (bx - r * 0.07, by + r * 0.58)]),
                                      fill=shade(col, -0.2)))
            doc.add("Balloons", Shape(ellipse(bx - r * 0.22, by - r * 0.2, r * 0.08, r * 0.13, 0.5), fill=mix(col, "#FFFFFF", 0.6)))
        what = "Heart Balloons"
    return doc, {"kind": "background", "style": "heart_art", "subject": what, "motifs": ["heart", what.lower()],
                 "tags": ["heart", "love", "valentine", "romantic", "valentines day", "wedding", "charity", "care", "colorful", "card",
                          "symbol", "affection"] + (["copy space"] if side or kind in ("balloons", "oneline") else []),
                 "colors": cols[:4], "bg": bg, "size_class": "large_digital"}


STYLES = {"heart_art": "Heart art (mosaic, stripes, world map, paper cut, wreath, balloons...)"}
GENERATORS = {"heart_art": heart_art}
