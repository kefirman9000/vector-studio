"""Abstract background generators (flat solid colors only)."""
import math

from . import anim as _A

from .core import (Doc, Shape, Path, polygon, rect, rounded_rect, circle, ellipse, blob, smooth_open, smooth_closed,
                   star, regular_polygon, mix, shade, arc)
from .params import S, cells, count, spacing, var, rot, blocked, get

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
    "stepped": "Stepped color bands",
    "arcs": "Retro rainbow arcs",
    "landscape": "Layered landscape",
    "stripes": "Bold stripes",
    "topo": "Topographic contour lines",
    "ripple": "Ripples / concentric rings",
    "bokeh": "Bokeh circles",
    "gridpaper": "Grid paper / blueprint",
    "confetti": "Party confetti",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags, "colors": colors, "bg": bg, "size_class": "large_digital"}


def waves(rng, W, H, pal):
    cols = pal.colors[:]
    rng.shuffle(cols)
    n = count(rng.randint(4, 6), 2, 14)
    seq = [cols[i % len(cols)] for i in range(n)]
    if rng.random() < 0.5:  # tonal ramp variant
        base = rng.choice(pal.colors)
        seq = [shade(base, 0.75 - i * (1.1 / n)) for i in range(n)]
    doc = Doc(W, H, pal.bg)
    vertical_start = rng.uniform(0.18, 0.35)
    for i in range(n):
        base_y = H * (vertical_start + (1 - vertical_start) * i / n)
        amp = var(H * rng.uniform(0.03, 0.08))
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
    nx = cells(rng.randint(9, 15), 3, 40)
    ny = max(4, int(round(nx * H / W)))
    cw, ch = W / nx, H / ny
    pts = {}
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = i * cw, j * ch
            if 0 < i < nx:
                x += min(0.45, var(rng.uniform(-0.38, 0.38))) * cw
            if 0 < j < ny:
                y += min(0.45, var(rng.uniform(-0.38, 0.38))) * ch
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
    nx = cells(rng.randint(5, 9), 2, 30)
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


def _accent_dots(doc, rng, x, y, size, col):
    k = rng.randint(4, 6)
    g = size / k
    for i in range(k):
        for j in range(k):
            doc.add("Accents", Shape(circle(x + i * g, y + j * g, g * 0.24), fill=col))


def _wavy(doc, x, y, length, amp, col, lw, rot_a=0.0, waves=4):
    pts = [(x + length * k / (waves * 4), y + (amp if k % 2 else -amp) * (k % 4 in (1, 3))) for k in range(waves * 4 + 1)]
    pts = [(x + length * k / (waves * 2), y + (amp if k % 2 else -amp)) for k in range(waves * 2 + 1)]
    doc.add("Accents", Shape(smooth_open(pts).rotate(rot_a, x, y), stroke=col, width=lw))


def _leaf_shape(cx, cy, L, ang):
    p = Path().M(0, -L / 2).C(L * 0.32, -L * 0.25, L * 0.32, L * 0.25, 0, L / 2).C(-L * 0.32, L * 0.25, -L * 0.32, -L * 0.25, 0, -L / 2).Z()
    return p.rotate(ang, 0, 0).translate(cx, cy)


def blobs(rng, W, H, pal):
    """Organic shapes, several layouts: corner clusters, liquid flows, boho scatter, framed edges."""
    doc = Doc(W, H, pal.bg)
    cols = pal.colors[:]
    rng.shuffle(cols)
    M = min(W, H)
    layout = rng.choice(["corners", "corners", "liquid", "boho", "frame"])
    wob = min(0.5, var(rng.uniform(0.12, 0.28)))
    lw = M * 0.006
    acc = pal.ink()
    if layout in ("corners", "frame"):
        corners = [(0, 0), (W, 0), (W, H), (0, H)]
        if layout == "corners":
            k = rng.choice([2, 2, 3, 4])
            first = rng.randrange(4)
            picks = [corners[(first + 2 * i) % 4] if k == 2 else corners[(first + i) % 4] for i in range(k)]
        else:
            picks = corners + [(W / 2, 0), (W / 2, H), (0, H / 2), (W, H / 2)]
        for (cx, cy) in picks:
            if blocked(cx, cy, W, H):
                continue
            n = count(rng.randint(2, 4), 1, 8)
            base = S(M * rng.uniform(0.22, 0.4)) * (0.6 if layout == "frame" else 1)
            for i in range(n):
                r = base * (1 - i * 0.22)
                ox, oy = rng.uniform(-0.25, 0.25) * base, rng.uniform(-0.25, 0.25) * base
                doc.add("Blobs", Shape(blob(rng, cx + ox, cy + oy, r, n=rng.randint(7, 10), wobble=wob), fill=cols[(i + len(picks)) % len(cols)]))
            if rng.random() < 0.7:
                r = base * rng.uniform(0.8, 1.05)
                doc.add("Accents", Shape(blob(rng, cx + rng.uniform(-0.2, 0.2) * base, cy + rng.uniform(-0.2, 0.2) * base, r, n=9, wobble=wob),
                                         stroke=acc, width=lw))
            if rng.random() < 0.6:
                dx = (base * 0.9) * (1 if cx < W / 2 else -1)
                dy = (base * 0.6) * (1 if cy < H / 2 else -1)
                _accent_dots(doc, rng, cx + dx - (base * 0.35 if dx < 0 else 0), cy + dy - (base * 0.35 if dy < 0 else 0), base * 0.35, acc)
    elif layout == "liquid":
        sides = rng.sample(["top", "bottom", "left", "right"], rng.choice([1, 2, 2]))
        if get().copy_space in ("top", "bottom", "left", "right"):
            opposite = {"top": "bottom", "bottom": "top", "left": "right", "right": "left"}[get().copy_space]
            sides = [s for s in sides if s != get().copy_space] or [opposite]
        for side in sides:
            n = count(rng.randint(2, 4), 1, 8)
            for i in range(n):
                depth = S(M * (0.28 - i * 0.06)) * rng.uniform(0.8, 1.2)
                steps = 8
                pts = []
                horiz = side in ("top", "bottom")
                Lg = W if horiz else H
                for k in range(steps + 1):
                    u = -0.05 + 1.1 * k / steps
                    d = depth * (0.6 + 0.4 * math.sin(u * math.tau * rng.uniform(0.8, 1.6) + i)) * (1 + var(rng.uniform(-0.15, 0.15)))
                    if side == "top":
                        pts.append((u * Lg, d))
                    elif side == "bottom":
                        pts.append((u * Lg, H - d))
                    elif side == "left":
                        pts.append((d, u * Lg))
                    else:
                        pts.append((W - d, u * Lg))
                p = smooth_open(pts)
                if side == "top":
                    p.L(W * 1.05, -H * 0.05).L(-W * 0.05, -H * 0.05)
                elif side == "bottom":
                    p.L(W * 1.05, H * 1.05).L(-W * 0.05, H * 1.05)
                elif side == "left":
                    p.L(-W * 0.05, H * 1.05).L(-W * 0.05, -H * 0.05)
                else:
                    p.L(W * 1.05, H * 1.05).L(W * 1.05, -H * 0.05)
                doc.add("Flows", Shape(p.Z(), fill=cols[i % len(cols)]))
        for _ in range(count(rng.randint(8, 18), 0, 200)):
            doc.add("Accents", Shape(circle(rng.uniform(0.05, 0.95) * W, rng.uniform(0.05, 0.95) * H, S(M * rng.uniform(0.004, 0.012))), fill=rng.choice(cols)))
    else:  # boho scatter with copy space in the middle
        placed = []
        n = count(rng.randint(14, 24), 3, 300)
        tries = 0
        while len(placed) < n and tries < n * 60:
            tries += 1
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if blocked(x, y, W, H) if get().copy_space != "none" else ((x - W / 2) / (W * 0.28)) ** 2 + ((y - H / 2) / (H * 0.25)) ** 2 < 1:
                continue
            s = S(M * rng.uniform(0.04, 0.11))
            if any((x - px) ** 2 + (y - py) ** 2 < spacing((s + ps) * 0.8) ** 2 for px, py, ps in placed):
                continue
            placed.append((x, y, s))
            col = rng.choice(cols)
            kind = rng.choice(["blob", "arch", "leaf", "circle", "half", "dots", "wave"])
            if kind == "blob":
                doc.add("Shapes", Shape(blob(rng, x, y, s, n=8, wobble=wob), fill=col))
            elif kind == "arch":
                for i in range(3):
                    rr = s * (1 - i * 0.28)
                    doc.add("Shapes", Shape(arc(x, y + s * 0.4, rr, math.pi, math.tau).Z(), fill=cols[(cols.index(col) + i) % len(cols)]))
            elif kind == "leaf":
                ang = rng.uniform(0, math.tau)
                doc.add("Shapes", Shape(_leaf_shape(x, y, s * 1.6, ang), fill=col))
            elif kind == "circle":
                doc.add("Shapes", Shape(circle(x, y, s * 0.6), fill=col) if rng.random() < 0.6 else Shape(circle(x, y, s * 0.6), stroke=col, width=lw))
            elif kind == "half":
                a0 = rng.uniform(0, math.tau)
                doc.add("Shapes", Shape(arc(x, y, s * 0.7, a0, a0 + math.pi).Z(), fill=col))
            elif kind == "dots":
                _accent_dots(doc, rng, x - s / 2, y - s / 2, s, col)
            else:
                _wavy(doc, x - s, y, s * 2, s * 0.15, col, lw, rng.uniform(-0.6, 0.6))
    return doc, _info("blobs", {"corners": "Organic Fluid Shapes", "liquid": "Liquid Flow", "boho": "Boho Abstract Shapes",
                                "frame": "Organic Shapes Frame"}[layout],
                      ["organic shapes", "blobs", "fluid shapes", "copy space", "boho shapes" if layout == "boho" else "liquid"],
                      ["boho", "minimalist", "contemporary", "aesthetic", "hand drawn style"], cols, pal.bg)


def halftone(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    c1, c2 = pal.pick(rng, 2)
    step = S(min(W, H) / rng.randint(28, 44))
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
            if r > step * 0.04 and not blocked(x, y, W, H):
                col = c1 if v > 0.5 else c2
                doc.add("Dots", Shape(circle(x, y, r), fill=col))
            x += step
        y += step * 0.866
        j += 1
    return doc, _info("halftone", "Halftone Dot", ["halftone", "dots", "dotted", "pop art", "circles"],
                      ["comic", "retro", "texture", "gradient effect"], [c1, c2], pal.bg)


def _memphis_item(rng, x, y, s, col, ink, bg, shadow, outline):
    """One Memphis-style element. Returns (shapes, kind)."""
    k = rng.choice(["tri", "circle", "ring", "squiggle", "plus", "dots", "half", "zigzag", "stripecircle", "pill", "square", "wave"])
    rot_a = rng.uniform(0, math.tau)
    lw = s * 0.16
    out = []

    def solid(path, kind):
        if shadow:
            out.append(Shape(path.translate(s * 0.12, s * 0.12), fill=ink))
        out.append(Shape(path, fill=col, stroke=ink if outline else None, width=s * 0.06 if outline else 0))
        return kind
    if k == "tri":
        kind = solid(regular_polygon(x, y, s * 0.75, 3, rot_a), "triangles")
    elif k == "circle":
        kind = solid(circle(x, y, s * 0.55), "circles")
    elif k == "ring":
        out.append(Shape(circle(x, y, s * 0.55), stroke=col, width=lw))
        kind = "rings"
    elif k == "squiggle":
        pts = [(x - s * 1.2 + i * s * 0.4, y + (s * 0.3 if i % 2 else -s * 0.3)) for i in range(7)]
        out.append(Shape(smooth_open(pts).rotate(rot_a, x, y), stroke=col, width=lw))
        kind = "squiggles"
    elif k == "plus":
        a = s * 0.5
        for p in (polygon([(x - a, y), (x + a, y)], closed=False), polygon([(x, y - a), (x, y + a)], closed=False)):
            out.append(Shape(p.rotate(rot_a, x, y), stroke=col, width=s * 0.22, cap="butt"))
        kind = "crosses"
    elif k == "dots":
        g = s * 0.32
        for a in range(4):
            for b in range(4):
                out.append(Shape(circle(x + (a - 1.5) * g, y + (b - 1.5) * g, s * 0.06), fill=ink if rng.random() < 0.5 else col))
        kind = "dot grid"
    elif k == "half":
        kind = solid(arc(x, y, s * 0.65, rot_a, rot_a + math.pi).Z(), "semicircles")
    elif k == "zigzag":
        pts = [(x - s * 1.2 + i * s * 0.3, y + (s * 0.22 if i % 2 else -s * 0.22)) for i in range(9)]
        out.append(Shape(polygon(pts, closed=False).rotate(rot_a, x, y), stroke=col, width=s * 0.13, join="miter", cap="butt"))
        kind = "zigzag"
    elif k == "stripecircle":
        r = s * 0.6
        if shadow:
            out.append(Shape(circle(x + s * 0.12, y + s * 0.12, r), fill=ink))
        out.append(Shape(circle(x, y, r), fill=bg, stroke=ink if outline else col, width=s * 0.06))
        n = 5
        for i in range(1, n):
            yy = -r + 2 * r * i / n
            half = math.sqrt(max(0, r * r - yy * yy)) * 0.98
            out.append(Shape(polygon([(x - half, y + yy), (x + half, y + yy)], closed=False).rotate(rot_a, x, y), stroke=col, width=r * 0.14, cap="butt"))
        kind = "striped circles"
    elif k == "pill":
        kind = solid(rounded_rect(x - s * 0.8, y - s * 0.28, s * 1.6, s * 0.56, s * 0.28).rotate(rot_a, x, y), "pills")
    elif k == "square":
        kind = solid(rect(x - s * 0.45, y - s * 0.45, s * 0.9, s * 0.9).rotate(rot_a, x, y), "squares")
    else:
        pts = [(x - s * 1.5 + i * s * 0.5, y + (s * 0.2 if i % 2 else -s * 0.2)) for i in range(7)]
        out.append(Shape(smooth_open(pts).rotate(rot_a, x, y), stroke=col, width=s * 0.1))
        out.append(Shape(smooth_open(pts).translate(0, s * 0.3).rotate(rot_a, x, y), stroke=col, width=s * 0.1))
        kind = "wavy lines"
    return out, kind


def memphis(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    cols = pal.colors[:]
    ink = pal.ink()
    s0 = S(min(W, H) * rng.uniform(0.05, 0.08))
    shadow = rng.random() < 0.4
    outline = rng.random() < 0.35
    layout = rng.choice(["scatter", "scatter", "frame", "diagonal"])
    placed, kinds = [], set()
    tries = 0
    target = count(int(W * H / (s0 * s0 * rng.uniform(16, 26))), 3, 2500)
    while len(placed) < target and tries < target * 40:
        tries += 1
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if blocked(x, y, W, H):
            continue
        if layout == "frame" and ((x - W / 2) / (W * 0.3)) ** 2 + ((y - H / 2) / (H * 0.28)) ** 2 < 1:
            continue
        if layout == "diagonal" and abs((x / W) - (y / H)) < 0.18 and rng.random() < 0.9:
            continue
        s = s0 * rng.uniform(0.6, 1.0 + var(0.9))
        if any((x - px) ** 2 + (y - py) ** 2 < spacing((s + ps) * 1.25) ** 2 for px, py, ps in placed):
            continue
        placed.append((x, y, s))
        shapes, kind = _memphis_item(rng, x, y, s, rng.choice(cols), ink, pal.bg, shadow, outline)
        kinds.add(kind)
        for sh in shapes:
            doc.add("Confetti", sh)
    return doc, _info("memphis", "Memphis Style Geometric", ["memphis", "geometric shapes"] + sorted(kinds)[:5],
                      ["80s", "90s", "retro", "playful", "fun", "trendy"], cols, pal.bg)


def isometric(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    cols = pal.colors[:]
    s = S(min(W, H) / rng.randint(9, 14))  # cube edge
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
    n = count(rng.choice([16, 20, 24, 28, 32]), 4, 90)
    R = math.hypot(W, H)
    rot = rng.uniform(0, math.tau / n)
    if _A.t() is not None:                            # videos: the rays turn slowly (one ray pair repeats the pattern)
        rot += math.tau / n * _A.per_loop(3.5) * _A.t()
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
    s = S(min(W, H) * rng.uniform(0.07, 0.1))
    layout = rng.choice(["frame", "sides", "top_bottom"])
    cx, cy = W / 2, H / 2
    ax, ay = W * 0.3, H * 0.26          # clear copy-space ellipse
    placed, kinds = [], []
    tries = 0
    while tries < 6000 and len(placed) < count(140, 5, 600):
        tries += 1
        x, y = rng.uniform(-0.02, 1.02) * W, rng.uniform(-0.02, 1.02) * H
        if blocked(x, y, W, H) if get().copy_space != "none" else ((x - cx) / ax) ** 2 + ((y - cy) / ay) ** 2 < 1.0:
            continue
        if layout == "sides" and abs(x - cx) < W * 0.28:
            continue
        if layout == "top_bottom" and abs(y - cy) < H * 0.26:
            continue
        sz = s * rng.uniform(0.6, 1.25)
        if any((x - px) ** 2 + (y - py) ** 2 < spacing((sz + ps) * 0.62) ** 2 for px, py, ps in placed):
            continue
        placed.append((x, y, sz))
        fn = rng.choice(motifs)
        parts, kind = fn(rot(rng, -0.5, 0.5))
        if kind not in kinds and fn.__name__ != "mo_dot":
            kinds.append(kind)
        col = rng.choice([c for c in cols if c != ctx["leaf"]] or cols)
        accent = rng.choice([c for c in cols if c not in (col, ctx["leaf"])] or cols)
        for sh in paint(parts, sz, x, y, col, accent, ctx):
            doc.add("Motifs", sh)
    return doc, _info("festive", f"{SEASONS[season]['label']} Motifs", kinds[:5] + ["copy space", "frame" if layout == "frame" else "border"],
                      ["festive", "greeting card", "banner", "invitation"], cols, pal.bg)


def stepped(rng, W, H, pal):
    from .core import contrast
    c1 = rng.choice(pal.colors)
    c2 = max([c for c in pal.colors + [pal.bg] if c != c1], key=lambda c: contrast(c, c1))
    n = count(rng.randint(6, 10), 3, 30)
    doc = Doc(W, H, pal.bg)
    mode = rng.choice(["linear", "radial", "corner"])
    cols = [mix(c1, c2, i / (n - 1)) for i in range(n)]
    if mode == "linear":
        ang = rng.choice([0, math.pi / 2, math.pi / 4, -math.pi / 4, rng.uniform(0, math.pi)])
        D = math.hypot(W, H)
        for i in range(n):
            a, b = -D / 2 + D * i / n, -D / 2 + D * (i + 1) / n + 2
            p = rect(-D, a, 2 * D, b - a).translate(W / 2, H / 2)
            doc.add("Bands", Shape(p.rotate(ang, W / 2, H / 2), fill=cols[i]))
    else:
        cx, cy = (W / 2, H / 2) if mode == "radial" else rng.choice([(0, 0), (W, 0), (0, H), (W, H)])
        R = math.hypot(max(cx, W - cx), max(cy, H - cy)) * 1.02
        for i in range(n):
            doc.add("Bands", Shape(circle(cx, cy, R * (1 - i / n)), fill=cols[i]))
    return doc, _info("stepped", "Stepped Color Band", ["color bands", "stepped gradient", "duotone", "layers", "posterized"],
                      ["minimal", "modern", "smooth transition", "flat gradient"], [c1, c2], pal.bg)


def arcs(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    cols = pal.colors[:]
    groups = rng.choice([1, 1, 2, 3])
    for g in range(groups):
        if groups == 1:
            cx, cy, R = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.9, 1.05), S(min(W, H) * rng.uniform(0.55, 0.8))
        else:
            cx, cy, R = W * rng.uniform(0.1, 0.9), H * rng.choice([1.0, 0.0]) , S(min(W, H) * rng.uniform(0.25, 0.45))
        n = count(rng.randint(4, 7), 2, 20)
        rng.shuffle(cols)
        for i in range(n):
            doc.add("Arcs", Shape(circle(cx, cy, R * (1 - i / (n + 1))), fill=cols[i % len(cols)]))
        doc.add("Arcs", Shape(circle(cx, cy, R * (1 - n / (n + 1))), fill=pal.bg))
    return doc, _info("arcs", "Retro Rainbow Arcs", ["rainbow", "arcs", "semicircles", "boho rainbow", "concentric"],
                      ["retro", "70s", "groovy", "boho", "mid century"], cols, pal.bg)


def landscape(rng, W, H, pal):
    base = rng.choice(pal.colors)
    doc = Doc(W, H, pal.bg)
    sun = rng.choice([c for c in pal.colors if c != base] or pal.colors)
    doc.add("Sun", Shape(circle(W * rng.uniform(0.2, 0.8), H * rng.uniform(0.18, 0.4), S(min(W, H) * rng.uniform(0.07, 0.13))), fill=sun))
    n = count(rng.randint(4, 6), 2, 12)
    jag = rng.random() < 0.4
    for i in range(n):
        t = i / max(1, n - 1)
        col = shade(base, 0.6 - 0.9 * t)
        y0 = H * (0.38 + 0.5 * t)
        amp = var(H * (0.12 - 0.06 * t))
        pts = []
        steps = 7 if jag else 10
        for k in range(steps + 1):
            x = -W * 0.05 + W * 1.1 * k / steps
            y = y0 - amp * (rng.uniform(0.3, 1.0) if (not jag or k % 2) else rng.uniform(-0.2, 0.2))
            pts.append((x, y))
        p = polygon(pts, closed=False) if jag else smooth_open(pts)
        p.L(W * 1.05, H * 1.05).L(-W * 0.05, H * 1.05).Z()
        doc.add(f"Layer {i + 1}", Shape(p, fill=col))
    return doc, _info("landscape", "Layered Mountain Landscape" if jag else "Layered Hills Landscape",
                      ["mountains" if jag else "hills", "landscape", "sun", "layers", "scenery"],
                      ["nature", "outdoor", "travel", "paper cut style", "minimal"], [base, sun], pal.bg)


def stripes(rng, W, H, pal):
    cols = pal.pick(rng, rng.choice([2, 3]))
    doc = Doc(W, H, pal.bg)
    ang = rng.choice([math.pi / 4, -math.pi / 4, 0, math.pi / 2, math.pi / 6])
    D = math.hypot(W, H)
    w = S(D / rng.randint(14, 30))
    gap = w * rng.uniform(0.6, 1.6)
    x = -D
    i = 0
    while x < D:
        p = rect(x, -D, w, 2 * D).translate(W / 2, H / 2).rotate(ang, W / 2, H / 2)
        doc.add("Stripes", Shape(p, fill=cols[i % len(cols)]))
        x += w + gap
        i += 1
    return doc, _info("stripes", "Bold Stripes", ["stripes", "striped", "lines", "diagonal stripes" if ang not in (0, math.pi / 2) else "straight stripes"],
                      ["bold", "graphic", "simple", "modern"], cols, pal.bg)


def topo(rng, W, H, pal):
    from .core import contrast
    doc = Doc(W, H, pal.bg)
    ink = rng.choice([c for c in pal.colors if contrast(c, pal.bg) > 2.2] or [pal.ink()])
    nx = cells(rng.randint(70, 100), 20, 220)
    ny = max(10, int(nx * H / W))
    bumps = [(rng.uniform(-0.2, 1.2) * W, rng.uniform(-0.2, 1.2) * H, rng.uniform(0.12, 0.4) * min(W, H), rng.uniform(-1, 1))
             for _ in range(rng.randint(5, 9))]

    def f(x, y):
        return sum(a * math.exp(-((x - bx) ** 2 + (y - by) ** 2) / (2 * r * r)) for bx, by, r, a in bumps)
    gx = [[f(W * i / nx, H * j / ny) for i in range(nx + 1)] for j in range(ny + 1)]
    lo = min(min(r) for r in gx)
    hi = max(max(r) for r in gx)
    levels = count(rng.randint(12, 18), 3, 60)
    lw = min(W, H) * 0.0025
    for li in range(1, levels):
        v = lo + (hi - lo) * li / levels
        segs = {}

        def pt(e):
            (i0, j0), (i1, j1) = e
            a, b = gx[j0][i0], gx[j1][i1]
            t = (v - a) / ((b - a) or 1e-12)
            return (W * (i0 + (i1 - i0) * t) / nx, H * (j0 + (j1 - j0) * t) / ny)
        adj = {}
        for j in range(ny):
            for i in range(nx):
                c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                inside = [gx[y][x] > v for x, y in c]
                edges = [(c[k], c[(k + 1) % 4]) for k in range(4) if inside[k] != inside[(k + 1) % 4]]
                keys = [tuple(sorted(e)) for e in edges]
                for a, b in ((0, 1), (2, 3)) if len(keys) == 4 else ((0, 1),) if len(keys) == 2 else ():
                    adj.setdefault(keys[a], []).append(keys[b])
                    adj.setdefault(keys[b], []).append(keys[a])
        remaining = set(adj)

        def walk(start):
            line, cur = [start], start
            remaining.discard(start)
            while True:
                nxt = [n for n in adj[cur] if n in remaining]
                if not nxt:
                    return line
                cur = nxt[0]
                remaining.discard(cur)
                line.append(cur)
        runs = [(walk(e), False) for e in [e for e in adj if len(adj[e]) == 1] if e in remaining]
        while remaining:
            runs.append((walk(next(iter(remaining))), True))
        for line, closed in runs:
            if len(line) >= 4:
                pts = [pt(e) for e in line]
                if len(pts) > 24:
                    pts = pts[::2] + ([] if closed else [pts[-1]])
                path = smooth_closed(pts) if closed and len(pts) > 4 else smooth_open(pts)
                doc.add("Contours", Shape(path, stroke=ink if li % 5 else shade(ink, -0.25), width=lw * (1.8 if li % 5 == 0 else 1)))
    return doc, _info("topo", "Topographic Contour Line", ["topographic", "contour lines", "topography", "map", "terrain"],
                      ["geography", "abstract lines", "hiking", "cartography", "wavy lines"], [ink], pal.bg)


def ripple(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    cols = pal.colors[:]
    outline = rng.random() < 0.4
    M = min(W, H)
    for g in range(count(rng.randint(1, 3), 1, 12)):
        cx, cy = rng.uniform(-0.1, 1.1) * W, rng.uniform(-0.1, 1.1) * H
        R = S(M * rng.uniform(0.35, 0.8))
        n = count(rng.randint(5, 10), 2, 40)
        rng.shuffle(cols)
        if _A.t() is not None:                        # videos: the rings spread outward, a new one born at the centre
            per = 2 * len(cols)                       # passes per loop must keep the colour order lined up
            P = max(per, int(round(_A.per_loop(1.6) / per)) * per)
            u = P * _A.t()
            ph, c = u % 1.0, int(u)
            for i in range(n + 1):
                q = i - ph
                r = R * (1 - q / n)
                if r <= 0:
                    continue
                fade = min(1.0, max(0.0, (R * (1 + 1 / n) - r) / (R / n)))     # the outermost ring fades out
                m = i + c
                if outline:
                    doc.add("Rings", Shape(circle(cx, cy, r), stroke=mix(pal.bg, cols[g % len(cols)], fade), width=M * 0.006))
                else:
                    col = cols[m % len(cols)] if m % 2 == 0 else pal.bg
                    doc.add("Rings", Shape(circle(cx, cy, r), fill=mix(pal.bg, col, fade)))
            continue
        for i in range(n):
            r = R * (1 - i / n)
            if outline:
                doc.add("Rings", Shape(circle(cx, cy, r), stroke=cols[g % len(cols)], width=M * 0.006))
            else:
                doc.add("Rings", Shape(circle(cx, cy, r), fill=cols[i % len(cols)] if i % 2 == 0 else pal.bg))
    return doc, _info("ripple", "Concentric Ripple Rings", ["ripples", "concentric circles", "rings", "circles", "radial"],
                      ["retro", "optical", "geometric", "minimal"], cols, pal.bg)


def bokeh(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    c1, c2 = pal.pick(rng, 2)
    M = min(W, H)
    items_ = []
    for _ in range(count(rng.randint(40, 80), 5, 600)):
        r = S(M * rng.uniform(0.01, 0.09)) * (rng.random() ** 1.5 * 2 + 0.3)
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        t = rng.uniform(0.15, 0.8)
        if blocked(x, y, W, H, r):
            continue
        items_.append((r, x, y, mix(rng.choice([c1, c2]), pal.bg, t)))
    for r, x, y, col in sorted(items_, reverse=True):
        doc.add("Circles", Shape(circle(x, y, r), fill=col))
    return doc, _info("bokeh", "Soft Bokeh Circles", ["bokeh", "circles", "lights", "glitter", "sparkle"],
                      ["festive", "dreamy", "elegant", "glowing"], [c1, c2], pal.bg)


def gridpaper(rng, W, H, pal):
    from .core import contrast
    dark = rng.random() < 0.5
    bg = shade(rng.choice(pal.colors), -0.55) if dark else pal.bg
    doc = Doc(W, H, bg)
    ink = max(pal.colors + ["#FFFFFF"], key=lambda c: contrast(c, bg))
    minor = mix(ink, bg, 0.82)
    major = mix(ink, bg, 0.6)
    g = S(min(W, H) / rng.randint(40, 60))
    lw = min(W, H) * 0.0012
    i = 0
    x = 0.0
    while x <= W:
        doc.add("Grid", Shape(polygon([(x, 0), (x, H)], closed=False), stroke=major if i % 5 == 0 else minor, width=lw * (2 if i % 5 == 0 else 1), cap="butt"))
        x += g
        i += 1
    i = 0
    y = 0.0
    while y <= H:
        doc.add("Grid", Shape(polygon([(0, y), (W, y)], closed=False), stroke=major if i % 5 == 0 else minor, width=lw * (2 if i % 5 == 0 else 1), cap="butt"))
        y += g
        i += 1
    if rng.random() < 0.7:   # drafting marks snapped to the grid: a part drawing, dimension lines and a title block
        snap = lambda v: round(v / g) * g                   # noqa: E731
        lwd = lw * 2.2

        def arrow_line(x0, y0, x1, y1):
            doc.add("Marks", Shape(polygon([(x0, y0), (x1, y1)], closed=False), stroke=ink, width=lw * 1.4))
            a = math.atan2(y1 - y0, x1 - x0)
            for (px, py, aa) in ((x0, y0, a), (x1, y1, a + math.pi)):
                doc.add("Marks", Shape(polygon([(px, py), (px + math.cos(aa + 0.3) * g * 0.6, py + math.sin(aa + 0.3) * g * 0.6),
                                                (px + math.cos(aa - 0.3) * g * 0.6, py + math.sin(aa - 0.3) * g * 0.6)]), fill=ink))
        cx, cy = snap(W * rng.uniform(0.28, 0.45)), snap(H * rng.uniform(0.35, 0.6))
        r = g * rng.randint(5, 8)
        doc.add("Marks", Shape(circle(cx, cy, r), stroke=ink, width=lwd))
        doc.add("Marks", Shape(circle(cx, cy, r * 0.45), stroke=ink, width=lwd))
        for k in range(12):                                 # bolt holes round the part
            a = k * math.tau / 12
            doc.add("Marks", Shape(circle(cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75, g * 0.35), stroke=ink, width=lw * 1.4))
        for d in range(-int(r * 1.3 / g), int(r * 1.3 / g) + 1, 2):     # dashed centre lines
            doc.add("Marks", Shape(polygon([(cx + d * g, cy), (cx + (d + 1) * g, cy)], closed=False), stroke=ink, width=lw))
            doc.add("Marks", Shape(polygon([(cx, cy + d * g), (cx, cy + (d + 1) * g)], closed=False), stroke=ink, width=lw))
        arrow_line(cx - r, cy + r + g * 2, cx + r, cy + r + g * 2)
        for x_ in (cx - r, cx + r):
            doc.add("Marks", Shape(polygon([(x_, cy), (x_, cy + r + g * 2.6)], closed=False), stroke=ink, width=lw))
        bx, by = snap(W * rng.uniform(0.58, 0.68)), snap(H * rng.uniform(0.25, 0.35))   # a rectangular part with a dimension
        bw_, bh_ = g * rng.randint(8, 12), g * rng.randint(4, 7)
        doc.add("Marks", Shape(rect(bx, by, bw_, bh_), stroke=ink, width=lwd))
        doc.add("Marks", Shape(circle(bx + bw_ * 0.25, by + bh_ / 2, g), stroke=ink, width=lw * 1.4))
        doc.add("Marks", Shape(circle(bx + bw_ * 0.75, by + bh_ / 2, g), stroke=ink, width=lw * 1.4))
        arrow_line(bx, by - g * 2, bx + bw_, by - g * 2)
        tx, ty = snap(W - g * 22), snap(H - g * 8)          # title block in the corner (no text)
        doc.add("Marks", Shape(rect(tx, ty, g * 20, g * 6), stroke=ink, width=lwd))
        for k in (2, 4):
            doc.add("Marks", Shape(polygon([(tx, ty + g * k), (tx + g * 20, ty + g * k)], closed=False), stroke=ink, width=lw * 1.4))
        doc.add("Marks", Shape(polygon([(tx + g * 8, ty), (tx + g * 8, ty + g * 6)], closed=False), stroke=ink, width=lw * 1.4))
    return doc, _info("gridpaper", "Blueprint Grid Paper" if dark else "Grid Paper", ["grid", "graph paper", "blueprint" if dark else "notebook paper", "squares", "lines"],
                      ["technical", "engineering", "school", "minimal", "texture"], [ink], bg)


def confetti(rng, W, H, pal):
    doc = Doc(W, H, pal.bg)
    cols = pal.colors[:]
    M = min(W, H)
    for _ in range(count(rng.randint(160, 280), 10, 3000)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        s = S(M * rng.uniform(0.01, 0.024))
        if blocked(x, y, W, H):
            continue
        col = rng.choice(cols)
        a = rng.uniform(0, math.tau)
        k = rng.random()
        if k < 0.45:
            doc.add("Confetti", Shape(rect(x - s, y - s * 0.4, s * 2, s * 0.8).rotate(a, x, y), fill=col))
        elif k < 0.75:
            doc.add("Confetti", Shape(circle(x, y, s * 0.6), fill=col))
        elif k < 0.9:
            doc.add("Confetti", Shape(regular_polygon(x, y, s, 3, a), fill=col))
        else:
            pts = [(x + i * s * 0.8, y + (s * 0.5 if i % 2 else -s * 0.5)) for i in range(5)]
            doc.add("Confetti", Shape(smooth_open(pts).rotate(a, x, y), stroke=col, width=s * 0.35))
    for _ in range(count(rng.randint(3, 7), 0, 40)):   # curly streamers
        x0, y0 = rng.uniform(0, W), rng.uniform(0, H)
        if blocked(x0, y0, W, H, M * 0.2):
            continue
        pts = [(x0 + i * M * 0.03, y0 + M * 0.025 * math.sin(i * 1.3)) for i in range(rng.randint(6, 12))]
        doc.add("Streamers", Shape(smooth_open(pts).rotate(rng.uniform(0, math.tau), x0, y0), stroke=rng.choice(cols), width=M * 0.004))
    return doc, _info("confetti", "Party Confetti", ["confetti", "party", "celebration", "streamers", "festive"],
                      ["birthday", "carnival", "fun", "anniversary"], cols, pal.bg)


GENERATORS = {"ripple": ripple, "bokeh": bokeh, "gridpaper": gridpaper, "confetti": confetti, "stepped": stepped, "arcs": arcs, "landscape": landscape, "stripes": stripes, "topo": topo, "festive": festive, "waves": waves, "lowpoly": lowpoly, "bauhaus": bauhaus, "blobs": blobs, "halftone": halftone,
              "memphis": memphis, "isometric": isometric, "sunburst": sunburst}


def _again(name):
    """Made again in redo1: looked up when it is first drawn, as that module needs this one."""
    def gen(rng, W, H, pal=None):
        from . import redo1
        return getattr(redo1, name)(rng, W, H, pal)
    return gen


STYLES.pop('memphis', None), GENERATORS.pop('memphis', None)
STYLES['waves'], GENERATORS['waves'] = 'Patterned layered waves', _again('waves')
STYLES['landscape'], GENERATORS['landscape'] = 'Landscapes (forest, lake, desert, sea, farm)', _again('landscape')
