"""Abstract background generators (flat solid colors only)."""
import math

from .core import (Doc, Shape, Path, polygon, rect, circle, ellipse, blob, smooth_open,
                   star, regular_polygon, mix, shade, arc)

STYLES = {
    "waves": "Layered waves",
    "lowpoly": "Low poly",
    "bauhaus": "Bauhaus geometric grid",
    "blobs": "Organic blobs",
    "halftone": "Halftone dots",
    "memphis": "Memphis confetti",
    "isometric": "Isometric cubes",
    "sunburst": "Sunburst rays",
    "festive": "Seasonal motifs + copy space",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags, "colors": colors, "bg": bg, "size_class": "large_digital"}


def waves(rng, W, H, pal):
    cols = pal.colors[:]
    rng.shuffle(cols)
    n = rng.randint(4, 6)
    seq = [cols[i % len(cols)] for i in range(n)]
    if rng.random() < 0.5:  # tonal ramp variant
        base = rng.choice(pal.colors)
        seq = [shade(base, 0.75 - i * (1.1 / n)) for i in range(n)]
    doc = Doc(W, H, pal.bg)
    vertical_start = rng.uniform(0.18, 0.35)
    for i in range(n):
        base_y = H * (vertical_start + (1 - vertical_start) * i / n)
        amp = H * rng.uniform(0.03, 0.08)
        f1, f2 = rng.uniform(0.6, 1.6), rng.uniform(1.8, 3.2)
        ph1, ph2 = rng.uniform(0, math.tau), rng.uniform(0, math.tau)
        pts = []
        steps = 14
        for k in range(steps + 1):
            x = -W * 0.05 + (W * 1.1) * k / steps
            t = x / W
            y = base_y + amp * math.sin(math.tau * f1 * t + ph1) + amp * 0.45 * math.sin(math.tau * f2 * t + ph2)
            pts.append((x, y))
        p = smooth_open(pts)
        p.L(W * 1.05, H * 1.05).L(-W * 0.05, H * 1.05).Z()
        doc.add(f"Wave {i + 1}", Shape(p, fill=seq[i]))
    return doc, _info("waves", "Layered Waves", ["waves", "wavy", "curves", "layers", "flowing lines"],
                      ["fluid", "smooth", "dynamic", "liquid"], seq, pal.bg)


def lowpoly(rng, W, H, pal):
    cols = pal.pick(rng, 3)
    nx = rng.randint(9, 15)
    ny = max(4, int(round(nx * H / W)))
    cw, ch = W / nx, H / ny
    pts = {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = i * cw, j * ch
            if 0 < i < nx:
                x += rng.uniform(-0.38, 0.38) * cw
            if 0 < j < ny:
                y += rng.uniform(-0.38, 0.38) * ch
            pts[(i, j)] = (x, y)
    doc = Doc(W, H, pal.bg)
    ang = rng.uniform(0, math.tau)
    dx, dy = math.cos(ang), math.sin(ang)

    def color_at(x, y):
        t = ((x / W - 0.5) * dx + (y / H - 0.5) * dy) / 1.0 + 0.5
        t = min(1, max(0, t + rng.uniform(-0.08, 0.08)))
        c = mix(cols[0], cols[1], t * 2) if t < 0.5 else mix(cols[1], cols[2], (t - 0.5) * 2)
        return shade(c, rng.uniform(-0.08, 0.08))

    for j in range(ny):
        for i in range(nx):
            a, b, c, d = pts[(i, j)], pts[(i + 1, j)], pts[(i + 1, j + 1)], pts[(i, j + 1)]
            tris = [(a, b, c), (a, c, d)] if (i + j) % 2 == 0 else [(a, b, d), (b, c, d)]
            for tri in tris:
                cx = sum(p[0] for p in tri) / 3
                cy = sum(p[1] for p in tri) / 3
                col = color_at(cx, cy)
                # same-color hairline stroke hides antialias seams between facets
                doc.add("Facets", Shape(polygon(list(tri)), fill=col, stroke=col, width=1.0, join="round"))
    return doc, _info("lowpoly", "Low Poly Triangle", ["low poly", "polygonal", "triangles", "mosaic", "facets"],
                      ["geometric", "crystal", "faceted", "gradient effect"], cols, pal.bg)


def bauhaus(rng, W, H, pal):
    cols = pal.colors[:]
    doc = Doc(W, H, pal.bg)
    nx = rng.randint(5, 9)
    cell = W / nx
    ny = int(math.ceil(H / cell))
    for j in range(ny):
        for i in range(nx):
            x, y = i * cell, j * cell
            bgc = rng.choice(cols + [pal.bg])
            fg = rng.choice([c for c in cols + [pal.bg] if c != bgc])
            doc.add("Tiles", Shape(rect(x, y, cell, cell), fill=bgc, stroke=bgc, width=1))
            kind = rng.choice(["quarter", "half", "circle", "triangle", "diag", "dot", "stripes", "quarter"])
            if kind == "quarter":
                corner = rng.randint(0, 3)
                cx, cy = [(x, y), (x + cell, y), (x + cell, y + cell), (x, y + cell)][corner]
                a0 = [0, math.pi / 2, math.pi, -math.pi / 2][corner]
                p = Path().M(cx, cy).L(cx + cell * math.cos(a0), cy + cell * math.sin(a0))
                arc(cx, cy, cell, a0, a0 + math.pi / 2, path=p, move=False)
                doc.add("Shapes", Shape(p.Z(), fill=fg))
            elif kind == "half":
                side = rng.randint(0, 3)
                mx, my, a0 = [(x + cell / 2, y, 0), (x + cell, y + cell / 2, math.pi / 2),
                              (x + cell / 2, y + cell, math.pi), (x, y + cell / 2, -math.pi / 2)][side]
                p = arc(mx, my, cell / 2, a0, a0 + math.pi).Z()
                doc.add("Shapes", Shape(p, fill=fg))
            elif kind == "circle":
                doc.add("Shapes", Shape(circle(x + cell / 2, y + cell / 2, cell * 0.38), fill=fg))
            elif kind == "triangle":
                o = rng.randint(0, 3)
                c4 = [(x, y), (x + cell, y), (x + cell, y + cell), (x, y + cell)]
                doc.add("Shapes", Shape(polygon([c4[o], c4[(o + 1) % 4], (x + cell / 2, y + cell / 2)]), fill=fg))
            elif kind == "diag":
                o = rng.randint(0, 3)
                c4 = [(x, y), (x + cell, y), (x + cell, y + cell), (x, y + cell)]
                doc.add("Shapes", Shape(polygon([c4[o], c4[(o + 1) % 4], c4[(o + 2) % 4]]), fill=fg))
            elif kind == "dot":
                r = cell * 0.12
                for a in range(3):
                    for b in range(3):
                        doc.add("Shapes", Shape(circle(x + cell * (0.25 + 0.25 * a), y + cell * (0.25 + 0.25 * b), r * 0.6), fill=fg))
            else:
                n = 4
                for k in range(n):
                    yy = y + cell * (k + 0.5) / n
                    doc.add("Shapes", Shape(rect(x + cell * 0.12, yy - cell * 0.05, cell * 0.76, cell * 0.1), fill=fg))
    return doc, _info("bauhaus", "Bauhaus Geometric", ["bauhaus", "geometric shapes", "grid", "circles", "semicircles", "tiles"],
                      ["mid century", "retro", "modernist", "mosaic"], cols, pal.bg)


def blobs(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    cols = pal.colors[:]
    n = rng.randint(5, 8)
    for i in range(n):
        side = rng.random()
        if side < 0.6:  # corners and edges, leaving copy space
            cx = rng.choice([rng.uniform(-0.1, 0.2), rng.uniform(0.8, 1.1)]) * W
            cy = rng.uniform(-0.1, 1.1) * H
        else:
            cx, cy = rng.uniform(0, 1) * W, rng.choice([rng.uniform(-0.1, 0.15), rng.uniform(0.85, 1.1)]) * H
        r = min(W, H) * rng.uniform(0.15, 0.35)
        doc.add("Blobs", Shape(blob(rng, cx, cy, r, n=rng.randint(6, 9), wobble=0.25), fill=cols[i % len(cols)]))
    acc = rng.choice(cols)
    for _ in range(rng.randint(14, 26)):
        x, y = rng.uniform(0.03, 0.97) * W, rng.uniform(0.03, 0.97) * H
        r = min(W, H) * rng.uniform(0.004, 0.012)
        doc.add("Dots", Shape(circle(x, y, r), fill=acc))
    for _ in range(rng.randint(2, 4)):
        x0, y0 = rng.uniform(0.05, 0.9) * W, rng.uniform(0.05, 0.9) * H
        pts = [(x0 + k * W * 0.025, y0 + (H * 0.012) * (1 if k % 2 else -1)) for k in range(rng.randint(5, 8))]
        doc.add("Squiggles", Shape(smooth_open(pts), stroke=rng.choice(cols), width=min(W, H) * 0.006))
    return doc, _info("blobs", "Organic Fluid Shapes", ["organic shapes", "blobs", "fluid shapes", "abstract shapes", "copy space"],
                      ["boho", "minimalist", "contemporary", "aesthetic"], cols, pal.bg)


def halftone(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    c1, c2 = pal.pick(rng, 2)
    step = min(W, H) / rng.randint(28, 44)
    mode = rng.choice(["radial", "diagonal", "wave"])
    cx, cy = rng.uniform(0.2, 0.8) * W, rng.uniform(0.2, 0.8) * H
    maxd = math.hypot(max(cx, W - cx), max(cy, H - cy))
    j = 0
    y = 0.0
    while y <= H + step:
        off = (step / 2) if j % 2 else 0
        x = off
        while x <= W + step:
            if mode == "radial":
                v = 1 - math.hypot(x - cx, y - cy) / maxd
            elif mode == "diagonal":
                v = (x / W + y / H) / 2
            else:
                v = 0.5 + 0.5 * math.sin(x / W * math.tau * 1.5 + y / H * 2)
            v = min(1.0, max(0.0, v))
            r = step * 0.48 * (v ** 1.4)
            if r > step * 0.04:
                col = c1 if v > 0.5 else c2
                doc.add("Dots", Shape(circle(x, y, r), fill=col))
            x += step
        y += step * 0.866
        j += 1
    return doc, _info("halftone", "Halftone Dot", ["halftone", "dots", "dotted", "pop art", "circles"],
                      ["comic", "retro", "texture", "gradient effect"], [c1, c2], pal.bg)


def _memphis_item(rng, x, y, s, col):
    k = rng.choice(["tri", "circle", "ring", "squiggle", "plus", "dots", "half", "zigzag"])
    rot = rng.uniform(0, math.tau)
    if k == "tri":
        return [Shape(regular_polygon(x, y, s, 3, rot), stroke=col, width=s * 0.18, join="round")], "triangles"
    if k == "circle":
        return [Shape(circle(x, y, s * 0.6), fill=col)], "circles"
    if k == "ring":
        return [Shape(circle(x, y, s * 0.6), stroke=col, width=s * 0.18)], "rings"
    if k == "squiggle":
        pts = [(x - s + i * s * 0.4, y + (s * 0.3 if i % 2 else -s * 0.3)) for i in range(6)]
        p = smooth_open(pts).rotate(rot, x, y)
        return [Shape(p, stroke=col, width=s * 0.16)], "squiggles"
    if k == "plus":
        a = s * 0.6
        return [Shape(polygon([(x - a, y), (x + a, y)], closed=False).rotate(rot, x, y), stroke=col, width=s * 0.22),
                Shape(polygon([(x, y - a), (x, y + a)], closed=False).rotate(rot, x, y), stroke=col, width=s * 0.22)], "crosses"
    if k == "dots":
        out = []
        for a in range(3):
            for b in range(3):
                out.append(Shape(circle(x + (a - 1) * s * 0.4, y + (b - 1) * s * 0.4, s * 0.08), fill=col))
        return out, "dots"
    if k == "half":
        return [Shape(arc(x, y, s * 0.6, rot, rot + math.pi).Z(), fill=col)], "semicircles"
    pts = [(x - s + i * s * 0.33, y + (s * 0.25 if i % 2 else -s * 0.25)) for i in range(7)]
    return [Shape(polygon(pts, closed=False).rotate(rot, x, y), stroke=col, width=s * 0.14, join="miter", cap="butt")], "zigzag"


def memphis(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    cols = pal.colors[:]
    s = min(W, H) * rng.uniform(0.035, 0.05)
    placed, kinds = [], set()
    tries = 0
    target = int(W * H / (s * s * rng.uniform(14, 22)))
    while len(placed) < target and tries < target * 30:
        tries += 1
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if any((x - px) ** 2 + (y - py) ** 2 < (s * 2.6) ** 2 for px, py in placed):
            continue
        placed.append((x, y))
        shapes, kind = _memphis_item(rng, x, y, s * rng.uniform(0.8, 1.25), rng.choice(cols))
        kinds.add(kind)
        for sh in shapes:
            doc.add("Confetti", sh)
    return doc, _info("memphis", "Memphis Style Confetti", ["memphis", "confetti", "geometric shapes"] + sorted(kinds)[:4],
                      ["80s", "90s", "retro", "playful", "fun", "party"], cols, pal.bg)


def isometric(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    cols = pal.colors[:]
    s = min(W, H) / rng.randint(9, 14)  # cube edge
    dx = s * math.cos(math.pi / 6)
    hstep = 2 * dx
    vstep = s * 1.5
    j = -1
    y = -s
    while y < H + s * 2:
        off = dx if j % 2 else 0
        x = -hstep + off
        while x < W + hstep:
            base = rng.choice(cols)
            top = shade(base, 0.35)
            left = base
            right = shade(base, -0.3)
            cx, cy = x, y
            T = [(cx, cy - s), (cx + dx, cy - s / 2), (cx, cy), (cx - dx, cy - s / 2)]
            Lf = [(cx - dx, cy - s / 2), (cx, cy), (cx, cy + s), (cx - dx, cy + s / 2)]
            Rf = [(cx, cy), (cx + dx, cy - s / 2), (cx + dx, cy + s / 2), (cx, cy + s)]
            for pts, c in ((T, top), (Lf, left), (Rf, right)):
                doc.add("Cubes", Shape(polygon(pts), fill=c, stroke=c, width=1.0))
            x += hstep
        y += vstep
        j += 1
    return doc, _info("isometric", "Isometric Cube", ["isometric", "cubes", "3d cubes", "blocks", "hexagon"],
                      ["geometric", "optical illusion", "dimensional", "tile"], cols, pal.bg)


def sunburst(rng, W, H, pal):
    c1 = rng.choice(pal.colors)
    c2 = shade(c1, rng.choice([0.18, -0.15]))
    doc = Doc(W, H, c2)
    cx, cy = rng.choice([(0.5, 0.5), (0.5, 0.62), (0.5, 1.0), (0.0, 1.0), (0.5, 0.0)])
    cx, cy = cx * W, cy * H
    n = rng.choice([16, 20, 24, 28, 32])
    R = math.hypot(W, H)
    rot = rng.uniform(0, math.tau / n)
    for i in range(0, n * 2, 2):
        a0 = rot + i * math.pi / n
        a1 = rot + (i + 1) * math.pi / n
        doc.add("Rays", Shape(polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)),
                                       (cx + R * math.cos(a1), cy + R * math.sin(a1))]), fill=c1))
    return doc, _info("sunburst", "Sunburst Rays", ["sunburst", "sun rays", "radial", "starburst", "beams"],
                      ["retro", "vintage", "explosion", "light rays"], [c1, c2], c2)


def festive(rng, W, H, pal):
    from .seasons import SEASONS, context, paint
    season = pal.season or "christmas"
    motifs = SEASONS[season]["motifs"]
    ctx = context(pal, rng)
    cols = pal.colors[:]
    doc = Doc(W, H, pal.bg)
    s = min(W, H) * rng.uniform(0.07, 0.1)
    layout = rng.choice(["frame", "sides", "top_bottom"])
    cx, cy = W / 2, H / 2
    ax, ay = W * 0.3, H * 0.26          # clear copy-space ellipse
    placed, kinds = [], []
    tries = 0
    while tries < 4000 and len(placed) < 140:
        tries += 1
        x, y = rng.uniform(-0.02, 1.02) * W, rng.uniform(-0.02, 1.02) * H
        if ((x - cx) / ax) ** 2 + ((y - cy) / ay) ** 2 < 1.0:
            continue
        if layout == "sides" and abs(x - cx) < W * 0.28:
            continue
        if layout == "top_bottom" and abs(y - cy) < H * 0.26:
            continue
        sz = s * rng.uniform(0.6, 1.25)
        if any((x - px) ** 2 + (y - py) ** 2 < ((sz + ps) * 0.62) ** 2 for px, py, ps in placed):
            continue
        placed.append((x, y, sz))
        fn = rng.choice(motifs)
        parts, kind = fn(rng.uniform(-0.5, 0.5))
        if kind not in kinds and fn.__name__ != "mo_dot":
            kinds.append(kind)
        col = rng.choice([c for c in cols if c != ctx["leaf"]] or cols)
        accent = rng.choice([c for c in cols if c not in (col, ctx["leaf"])] or cols)
        for sh in paint(parts, sz, x, y, col, accent, ctx):
            doc.add("Motifs", sh)
    return doc, _info("festive", f"{SEASONS[season]['label']} Motifs", kinds[:5] + ["copy space", "frame" if layout == "frame" else "border"],
                      ["festive", "greeting card", "banner", "invitation"], cols, pal.bg)


GENERATORS = {"festive": festive, "waves": waves, "lowpoly": lowpoly, "bauhaus": bauhaus, "blobs": blobs, "halftone": halftone,
              "memphis": memphis, "isometric": isometric, "sunburst": sunburst}
