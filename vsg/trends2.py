"""Designs from the Adobe Stock top sellers' portfolios (December 2026):
- gems: rhinestone and crystal gem sets in Y2K rainbow colours (ugguggu)
- grunge_stars: irregular stars and starbursts with distressed ink (ugguggu)
- star_confetti: gold, silver or holographic star confetti as falling overlays, borders or scatter (Helga, ugguggu)
- topo_lines: topographic contour line backgrounds (jr graphics)
- hud_set: sci-fi HUD crosshairs, radar screens and ring gauges (Art_Stars)
- harlequin: carnival harlequin diamonds and argyle seamless patterns (Ardea-studio)"""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, star, arc, mix, shade


def _grid(n, W, H, margin=0.07):
    m = min(W, H) * margin
    IW, IH = W - 2 * m, H - 2 * m
    best = None
    for cols in range(1, n + 1):
        rows = math.ceil(n / cols)
        cw, ch = IW / cols, IH / rows
        t = min(cw, ch)
        if best is None or t > best[0]:
            best = (t, cols, rows, cw, ch)
    t, cols, rows, cw, ch = best
    out = []
    for i in range(n):
        r, c = divmod(i, cols)
        in_row = min(cols, n - r * cols)
        x0 = m + (IW - in_row * cw) / 2
        out.append((x0 + (c + 0.5) * cw, m + (r + 0.5) * ch, t))
    return out


def _info(style, subject, motifs, tags, colors, bg, title, short, desc, kind="ornament", key="object"):
    return {"kind": kind, "style": style, "subject": subject, "motifs": motifs, "tags": tags, "colors": colors, "bg": bg,
            "size_class": "design_elements", "title_parts": (title, short, desc), "must": [tags[0], tags[1]], "generic_key": key}


# ---------------------------------------------------------------- gems
GEM_COLS = ["#FF4FA3", "#8E5CFF", "#3FA7FF", "#2ED3B7", "#FFD23F", "#FF7A3D", "#E8E8F0", "#FF5A6E", "#7CE577"]


def _facets(doc, outline, table, col, cx, cy):
    """A cut gem: the outline filled, the table (top face) lighter, facet lines from table corners to the outline."""
    doc.add("Gems", Shape(polygon(outline), fill=shade(col, -0.18)))
    n, m = len(outline), len(table)
    for i in range(n):
        a, b = outline[i], outline[(i + 1) % n]
        t = table[(i * m // n) % m]
        doc.add("Gems", Shape(polygon([a, b, t]), fill=shade(col, (0.25 if i % 2 else -0.05) + (0.12 if i < n / 2 else -0.12))))
    doc.add("Gems", Shape(polygon(table), fill=shade(col, 0.35)))
    doc.add("Gems", Shape(polygon(outline), stroke=shade(col, -0.4), width=math.hypot(outline[0][0] - cx, outline[0][1] - cy) * 0.03))


def gem(doc, kind, cx, cy, r, col):
    if kind == "round":
        out = [(cx + math.cos(math.tau * i / 16) * r, cy + math.sin(math.tau * i / 16) * r) for i in range(16)]
        tab = [(cx + math.cos(math.tau * i / 8 + math.pi / 8) * r * 0.5, cy + math.sin(math.tau * i / 8 + math.pi / 8) * r * 0.5) for i in range(8)]
    elif kind == "star":
        out = [(cx + math.cos(-math.pi / 2 + math.pi / 5 * i) * (r if i % 2 == 0 else r * 0.48),
                cy + math.sin(-math.pi / 2 + math.pi / 5 * i) * (r if i % 2 == 0 else r * 0.48)) for i in range(10)]
        tab = [(cx + math.cos(-math.pi / 2 + math.pi / 5 * i) * r * 0.25, cy + math.sin(-math.pi / 2 + math.pi / 5 * i) * r * 0.25) for i in range(10)]
    elif kind == "heart":
        out = []
        for i in range(20):
            t = math.tau * i / 20
            out.append((cx + 16 * math.sin(t) ** 3 * r / 17, cy - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * r / 17 - r * 0.1))
        tab = [(cx + (x - cx) * 0.45, cy - r * 0.05 + (y - cy) * 0.45) for x, y in out[::2]]
    elif kind == "oval":
        out = [(cx + math.cos(math.tau * i / 16) * r * 0.72, cy + math.sin(math.tau * i / 16) * r) for i in range(16)]
        tab = [(cx + math.cos(math.tau * i / 8 + math.pi / 8) * r * 0.36, cy + math.sin(math.tau * i / 8 + math.pi / 8) * r * 0.5) for i in range(8)]
    elif kind == "square":
        out = [(cx - r * 0.85, cy - r * 0.55), (cx - r * 0.55, cy - r * 0.85), (cx + r * 0.55, cy - r * 0.85), (cx + r * 0.85, cy - r * 0.55),
               (cx + r * 0.85, cy + r * 0.55), (cx + r * 0.55, cy + r * 0.85), (cx - r * 0.55, cy + r * 0.85), (cx - r * 0.85, cy + r * 0.55)]
        tab = [(cx - r * 0.45, cy - r * 0.45), (cx + r * 0.45, cy - r * 0.45), (cx + r * 0.45, cy + r * 0.45), (cx - r * 0.45, cy + r * 0.45)]
    elif kind == "pear":
        out = []
        for i in range(18):
            t = math.tau * i / 18
            k = 1 - 0.45 * max(0.0, -math.sin(t))
            out.append((cx + math.cos(t) * r * 0.7 * k, cy + math.sin(t) * r))
        tab = [(cx + (x - cx) * 0.45, cy + (y - cy) * 0.45 + r * 0.05) for x, y in out[::2]]
    else:   # flower
        out = []
        for i in range(30):
            t = math.tau * i / 30
            rr = r * (0.72 + 0.28 * abs(math.cos(t * 2.5)))
            out.append((cx + math.cos(t) * rr, cy + math.sin(t) * rr))
        tab = [(cx + math.cos(math.tau * i / 5) * r * 0.3, cy + math.sin(math.tau * i / 5) * r * 0.3) for i in range(5)]
    _facets(doc, out, tab, col, cx, cy)
    # glint
    gx, gy = cx - r * 0.3, cy - r * 0.35
    doc.add("Glints", Shape(polygon([(gx, gy - r * 0.28), (gx + r * 0.05, gy - r * 0.05), (gx + r * 0.28, gy), (gx + r * 0.05, gy + r * 0.05),
                                     (gx, gy + r * 0.28), (gx - r * 0.05, gy + r * 0.05), (gx - r * 0.28, gy), (gx - r * 0.05, gy - r * 0.05)]),
                        fill="#FFFFFF"))


def gems(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#111111", "#F7F0FF"])
    doc = Doc(W, H, bg)
    kinds = ["round", "star", "heart", "oval", "square", "pear", "flower"]
    look = rng.choice(["rainbow", "rainbow", "silver", "pink", "gold"])
    cols = {"rainbow": GEM_COLS, "silver": ["#D9DEE8", "#BFC7D5", "#E8ECF3"], "pink": ["#FF4FA3", "#FF8CC6", "#E0218A", "#FFB3D9"],
            "gold": ["#F2C14E", "#E0A526", "#F7D774"]}[look]
    n = rng.choice([12, 16, 20, 24])
    cells = _grid(n, W, H)
    for i, (cx, cy, t) in enumerate(cells):
        gem(doc, kinds[i % len(kinds)] if i < len(kinds) * 2 else rng.choice(kinds), cx, cy, t * 0.36, cols[i % len(cols)])
    lw = {"rainbow": "Colorful Rainbow", "silver": "Silver Crystal", "pink": "Pink", "gold": "Golden"}[look]
    title = (f"{lw} Rhinestones and Gems Collection of {n}: Crystal Stars, Hearts, Rounds and Flower Gemstones, Shiny Y2K Jewel Cut Outs"
             + (" Isolated on White" if bg == "#FFFFFF" else ""))
    return doc, _info("gems", "Rhinestones and Gems Set", ["rhinestones", "gems", "crystals"],
                      ["rhinestones", "gems", "crystal", "jewel", "gemstone", "diamond", "y2k", "sparkle", "shiny", "star", "heart",
                       "sticker", "set", "collection", "glamour", "bling", "decoration"], cols[:3], bg, title,
                      [f"{lw} Rhinestones Set", "Rhinestones and Gems"], f"A set of {n} faceted rhinestones and gems.")


# ---------------------------------------------------------------- grunge stars
def _rough(pts, rng, amt):
    out = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        out.append(a)
        for k in range(1, 4):
            t = k / 4
            out.append((a[0] + (b[0] - a[0]) * t + rng.uniform(-amt, amt), a[1] + (b[1] - a[1]) * t + rng.uniform(-amt, amt)))
    return out


def grunge_stars(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#F3EEE3", "#FFFFFF"])
    ink = rng.choice(["#111111", "#111111", "#1F2A44", "#C0392B"])
    doc = Doc(W, H, bg)
    n = rng.choice([9, 12, 16])
    for cx, cy, t in _grid(n, W, H):
        r = t * 0.4
        kind = rng.choice(["star5", "burst", "star4", "star8", "burst"])
        if kind == "star5":
            pts = [(cx + math.cos(-math.pi / 2 + math.pi / 5 * i) * (r if i % 2 == 0 else r * rng.uniform(0.38, 0.5)),
                    cy + math.sin(-math.pi / 2 + math.pi / 5 * i) * (r if i % 2 == 0 else r * 0.45)) for i in range(10)]
        elif kind == "burst":
            k = rng.choice([14, 18, 24])
            pts = [(cx + math.cos(math.pi / k * i) * (r if i % 2 == 0 else r * rng.uniform(0.6, 0.75)),
                    cy + math.sin(math.pi / k * i) * (r if i % 2 == 0 else r * 0.68)) for i in range(2 * k)]
        elif kind == "star4":
            pts = [(cx + math.cos(math.pi / 4 * i) * (r if i % 2 == 0 else r * 0.22), cy + math.sin(math.pi / 4 * i) * (r if i % 2 == 0 else r * 0.22))
                   for i in range(8)]
        elif kind == "star8":
            pts = [(cx + math.cos(math.pi / 8 * i) * (r if i % 2 == 0 else r * 0.5), cy + math.sin(math.pi / 8 * i) * (r if i % 2 == 0 else r * 0.5))
                   for i in range(16)]
        else:
            pts = [(cx + math.cos(math.pi / 6 * i) * r * rng.uniform(0.55, 1.0), cy + math.sin(math.pi / 6 * i) * r * rng.uniform(0.55, 1.0))
                   for i in range(12)]
        pts = [(x + rng.uniform(-r, r) * 0.04, y + rng.uniform(-r, r) * 0.04) for x, y in pts]
        doc.add("Stars", Shape(polygon(_rough(pts, rng, r * 0.025)), fill=ink))
        for _ in range(rng.randint(6, 16)):                  # distressed: small specks knocked out of the ink
            a, d = rng.uniform(0, math.tau), r * rng.uniform(0, 0.55)
            doc.add("Specks", Shape(circle(cx + math.cos(a) * d, cy + math.sin(a) * d, r * rng.uniform(0.01, 0.045)), fill=bg))
        if rng.random() < 0.4:
            y = cy + rng.uniform(-r * 0.4, r * 0.4)
            doc.add("Specks", Shape(polygon([(cx - r * 0.7, y), (cx + r * 0.7, y + r * rng.uniform(-0.1, 0.1))], closed=False), stroke=bg,
                                    width=r * 0.025))
    title = (f"Set of {n} Irregular Stars and Starbursts with Distressed Ink Texture, Grunge Hand Drawn Cut Out Shapes, Rough Print "
             "Stamp Stickers for Collage")
    return doc, _info("grunge_stars", "Grunge Stars and Starbursts Set", ["grunge stars", "starbursts", "distressed"],
                      ["grunge", "stars", "starburst", "distressed", "ink", "rough", "stamp", "texture", "hand drawn", "collage", "cut out",
                       "sticker", "badge", "retro", "set", "shapes", "y2k"], [ink], bg, title,
                      [f"Set of {n} Grunge Stars", "Grunge Starbursts Set"], f"A set of {n} grunge stars and starbursts with distressed ink.")


# ---------------------------------------------------------------- star confetti overlays
def _star_shape(x, y, r, a, col):
    pts = [(x + math.cos(a - math.pi / 2 + math.pi / 5 * i) * (r if i % 2 == 0 else r * 0.45),
            y + math.sin(a - math.pi / 2 + math.pi / 5 * i) * (r if i % 2 == 0 else r * 0.45)) for i in range(10)]
    return Shape(polygon(pts), fill=col)


def star_confetti(rng, W, H, pal):
    tone = rng.choice(["gold", "gold", "silver", "holo"])
    bg = rng.choice(["#000000", "#000000", "#FFFFFF", "#0B1A33"])
    cols = {"gold": ["#E3BC64", "#F1D08A", "#C9962E", "#FFE7A8"], "silver": ["#D9DEE8", "#BFC7D5", "#F2F4F8", "#9AA3B5"],
            "holo": ["#FFB3E6", "#B3E5FF", "#C9B3FF", "#FFF3B3", "#B3FFD9"]}[tone]
    layout = rng.choice(["falling", "border", "scatter", "corners"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    n = int(rng.uniform(220, 420) * W * H / (5600 * 3150))
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if layout == "falling":
            y = H * rng.random() ** 2.2                       # thick at the top, thinning out downwards
        elif layout == "border":
            d = min(x, W - x, y, H - y)
            if d > m * 0.22 * rng.random() ** 0.5:
                continue
        elif layout == "corners":
            cxn, cyn = rng.choice([(0, 0), (W, 0), (0, H), (W, H)])
            a, d = rng.uniform(0, math.tau), m * 0.55 * rng.random() ** 1.8
            x, y = cxn + math.cos(a) * d, cyn + math.sin(a) * d
        r = m * 0.009 * (rng.random() ** 2.5 * 5 + 0.6)
        col = rng.choice(cols)
        if rng.random() < 0.55:
            doc.add("Stars", _star_shape(x, y, r, rng.uniform(-0.6, 0.6), col))
        elif rng.random() < 0.6:
            doc.add("Glitter", Shape(circle(x, y, r * 0.35), fill=col))
        else:
            doc.add("Sparkles", Shape(polygon([(x, y - r), (x + r * 0.2, y - r * 0.2), (x + r, y), (x + r * 0.2, y + r * 0.2), (x, y + r),
                                               (x - r * 0.2, y + r * 0.2), (x - r, y), (x - r * 0.2, y - r * 0.2)]), fill=col))
    word = {"gold": "Gold", "silver": "Silver", "holo": "Holographic"}[tone]
    where = {"falling": "Falling", "border": "Border Frame with Copy Space", "scatter": "Scattered", "corners": "Corner Bursts"}[layout]
    on = {"#000000": "on Black Background for Screen Overlay", "#FFFFFF": "Isolated on White", "#0B1A33": "on Dark Navy Background"}[bg]
    title = f"{word} Glitter Star Confetti {where}, Luxury Festive Celebration Sparkle Overlay {on}"
    return doc, _info("star_confetti", f"{word} Star Confetti Overlay", ["star confetti", "glitter", "sparkle"],
                      ["confetti", "stars", "glitter", "sparkle", "overlay", tone if tone != "holo" else "holographic", "festive", "celebration",
                       "party", "luxury", "new year", "christmas", "birthday", "shine", "decoration", "border" if layout == "border" else "falling"],
                      cols[:2], bg, title, [f"{word} Star Confetti", "Glitter Star Overlay"], f"{word} star confetti, {where.lower()}.",
                      kind="background", key="background")


# ---------------------------------------------------------------- topographic lines
def _field(rng, nx, ny):
    """A smooth random height field on an nx x ny grid (sum of soft bumps)."""
    import numpy as np
    xs, ys = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, ny / nx, ny))
    f = np.zeros_like(xs)
    for _ in range(rng.randint(7, 14)):
        cx, cy = rng.uniform(-0.1, 1.1), rng.uniform(-0.1, ny / nx + 0.1)
        s = rng.uniform(0.08, 0.3)
        f += rng.uniform(-1, 1.4) * np.exp(-((xs - cx) ** 2 + (ys - cy) ** 2) / (2 * s * s))
    f += 0.15 * np.sin(xs * rng.uniform(3, 7) + rng.uniform(0, 6)) * np.cos(ys * rng.uniform(3, 7))
    return f


def _contours(f, level, W, H):
    """Marching squares: polylines (joined segments) where the grid f crosses level, scaled to W x H."""
    ny, nx = f.shape
    sx, sy = W / (nx - 1), H / (ny - 1)
    segs = []

    def interp(p1, p2, v1, v2):
        t = (level - v1) / (v2 - v1) if v2 != v1 else 0.5
        return (p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t)
    for j in range(ny - 1):
        for i in range(nx - 1):
            v = (f[j, i], f[j, i + 1], f[j + 1, i + 1], f[j + 1, i])
            c = sum(1 << k for k in range(4) if v[k] > level)
            if c in (0, 15):
                continue
            P = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            E = [interp(P[0], P[1], v[0], v[1]), interp(P[1], P[2], v[1], v[2]), interp(P[2], P[3], v[2], v[3]), interp(P[3], P[0], v[3], v[0])]
            table = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 0), (1, 2)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)],
                     9: [(0, 2)], 10: [(0, 1), (2, 3)], 11: [(1, 2)], 12: [(1, 3)], 13: [(0, 1)], 14: [(0, 3)]}
            for a, b in table[c]:
                segs.append(((round(E[a][0] * sx, 3), round(E[a][1] * sy, 3)), (round(E[b][0] * sx, 3), round(E[b][1] * sy, 3))))
    # join segments that share end points into polylines
    ends = {}
    for k, (a, b) in enumerate(segs):
        ends.setdefault(a, []).append(k)
        ends.setdefault(b, []).append(k)
    used = [False] * len(segs)
    lines = []
    for k in range(len(segs)):
        if used[k]:
            continue
        used[k] = True
        line = [segs[k][0], segs[k][1]]
        for direction in (1, 0):
            while True:
                tip = line[-1] if direction else line[0]
                nxt = next((q for q in ends.get(tip, []) if not used[q]), None)
                if nxt is None:
                    break
                used[nxt] = True
                a, b = segs[nxt]
                p = b if a == tip else a
                if direction:
                    line.append(p)
                else:
                    line.insert(0, p)
        lines.append(line)
    return lines


def topo_lines(rng, W, H, pal):
    look = rng.choice([("#F4F1EA", "#3E4A3D"), ("#0F1A2A", "#5ED3C6"), ("#FFFFFF", "#9AA5B1"), ("#1C1C1C", "#C9A04A"), ("#E9F1EC", "#2E6B4F"),
                       ("#F6E7D8", "#B5673F")])
    bg, ink = look
    doc = Doc(W, H, bg)
    nx = 160
    ny = max(40, int(nx * H / W))
    f = _field(rng, nx, ny)
    lo, hi = float(f.min()), float(f.max())
    nlev = rng.randint(18, 30)
    m = min(W, H)
    for k in range(1, nlev):
        lv = lo + (hi - lo) * k / nlev
        major = k % 5 == 0
        for line in _contours(f, lv, W, H):
            if len(line) < 3:
                continue
            doc.add("Contours", Shape(polygon(line, closed=False), stroke=ink, width=m * (0.0022 if major else 0.0012), cap="round", join="round"))
    title = "Topographic Map Contour Lines Background, Abstract Terrain Elevation Relief Pattern, Geographic Mountain Grid Texture"
    return doc, _info("topo_lines", "Topographic Contour Lines Background", ["topographic map", "contour lines", "terrain"],
                      ["topographic", "contour lines", "topography", "map", "terrain", "elevation", "relief", "geography", "mountain",
                       "abstract", "lines", "pattern", "hiking", "outdoor", "cartography", "wave", "texture"],
                      [bg, ink], bg, title, ["Topographic Contour Lines", "Topographic Map Background"], "Topographic contour lines background.",
                      kind="background", key="background")


# ---------------------------------------------------------------- HUD set
def hud_set(rng, W, H, pal):
    bg = rng.choice(["#06121F", "#0A0F1C", "#000000"])
    ink = rng.choice(["#3DE6FF", "#58F5C4", "#FF8A3D", "#B56CFF"])
    dim = mix(ink, bg, 0.6)
    doc = Doc(W, H, bg)
    n = rng.choice([6, 8, 9, 12])
    kinds = ["crosshair", "radar", "segments", "gauge", "brackets", "rings", "target", "loading"]
    for i, (cx, cy, t) in enumerate(_grid(n, W, H)):
        r = t * 0.42
        w = r * 0.025
        kind = kinds[i % len(kinds)]

        def ring(rr, col=ink, ww=w, a0=0.0, a1=math.tau):
            doc.add("HUD", Shape(arc(cx, cy, rr, a0, a1), stroke=col, width=ww, cap="butt"))
        if kind == "crosshair":
            ring(r * 0.95)
            ring(r * 0.55, dim)
            for a in range(4):
                ang = math.pi / 2 * a
                doc.add("HUD", Shape(polygon([(cx + math.cos(ang) * r * 0.2, cy + math.sin(ang) * r * 0.2),
                                              (cx + math.cos(ang) * r * 1.05, cy + math.sin(ang) * r * 1.05)], closed=False), stroke=ink, width=w))
            doc.add("HUD", Shape(circle(cx, cy, r * 0.05), fill=ink))
        elif kind == "radar":
            for f in (1.0, 0.7, 0.4):
                ring(r * f, dim if f < 1 else ink)
            doc.add("HUD", Shape(polygon([(cx - r, cy), (cx + r, cy)], closed=False), stroke=dim, width=w * 0.7))
            doc.add("HUD", Shape(polygon([(cx, cy - r), (cx, cy + r)], closed=False), stroke=dim, width=w * 0.7))
            a0 = rng.uniform(0, math.tau)
            sweep = Path()
            sweep.M(cx, cy)
            arc(cx, cy, r, a0, a0 + 0.8, path=sweep, move=False)
            sweep.Z()
            doc.add("HUD", Shape(sweep, fill=mix(ink, bg, 0.7)))
            for _ in range(4):
                a, d = rng.uniform(0, math.tau), r * rng.uniform(0.2, 0.9)
                doc.add("HUD", Shape(circle(cx + math.cos(a) * d, cy + math.sin(a) * d, r * 0.035), fill=ink))
        elif kind == "segments":
            k = rng.choice([12, 16, 24])
            for s in range(k):
                a0 = math.tau * s / k
                ring(r * 0.85, ink if s % 3 else dim, r * 0.12, a0 + 0.04, a0 + math.tau / k - 0.04)
            ring(r * 0.6, dim)
        elif kind == "gauge":
            ring(r * 0.9, dim, r * 0.08, math.pi * 0.75, math.pi * 2.25)
            ring(r * 0.9, ink, r * 0.08, math.pi * 0.75, math.pi * (0.75 + 1.5 * rng.uniform(0.3, 0.9)))
            for s in range(13):
                a = math.pi * 0.75 + math.pi * 1.5 * s / 12
                doc.add("HUD", Shape(polygon([(cx + math.cos(a) * r * 0.66, cy + math.sin(a) * r * 0.66),
                                              (cx + math.cos(a) * r * 0.74, cy + math.sin(a) * r * 0.74)], closed=False), stroke=ink, width=w))
        elif kind == "brackets":
            s = r * 0.9
            for sx in (-1, 1):
                for sy in (-1, 1):
                    doc.add("HUD", Shape(polygon([(cx + sx * s, cy + sy * s * 0.55), (cx + sx * s, cy + sy * s), (cx + sx * s * 0.55, cy + sy * s)],
                                                 closed=False), stroke=ink, width=w * 1.6))
            doc.add("HUD", Shape(rect(cx - s * 0.5, cy - s * 0.04, s, s * 0.08), fill=dim))
        elif kind == "rings":
            for k, f in enumerate((1.0, 0.82, 0.64, 0.46)):
                a0 = rng.uniform(0, math.tau)
                ring(r * f, ink if k % 2 == 0 else dim, w * (2 if k % 2 else 1), a0, a0 + rng.uniform(2.5, 5.5))
        elif kind == "target":
            for f in (1.0, 0.66, 0.33):
                ring(r * f)
            for a in range(8):
                ang = math.pi / 4 * a
                doc.add("HUD", Shape(polygon([(cx + math.cos(ang) * r * 1.0, cy + math.sin(ang) * r * 1.0),
                                              (cx + math.cos(ang) * r * 1.12, cy + math.sin(ang) * r * 1.12)], closed=False), stroke=ink, width=w * 1.5))
        else:
            ring(r * 0.8, dim, r * 0.1)
            ring(r * 0.8, ink, r * 0.1, -math.pi / 2, -math.pi / 2 + math.tau * rng.uniform(0.3, 0.85))
    title = (f"Set of {n} Futuristic HUD Elements: Crosshair Targets, Radar Screens, Circle Gauges and Loading Rings, Sci-Fi Interface "
             "Vector Collection on Dark Background")
    return doc, _info("hud_set", "Futuristic HUD Elements Set", ["hud elements", "crosshair", "radar"],
                      ["hud", "futuristic", "sci-fi", "interface", "crosshair", "target", "radar", "gauge", "circle", "ui", "technology",
                       "digital", "game", "cyber", "aim", "scope", "set"], [ink, bg], bg, title, [f"Set of {n} HUD Elements", "Sci-Fi HUD Set"],
                      f"A set of {n} futuristic HUD interface elements.", kind="background", key="object")


# ---------------------------------------------------------------- harlequin / argyle patterns
def harlequin(rng, W, H, pal):
    from .patterns import _setup, _repeat, _info as _pinfo
    T, rx, ry, reps = _setup(rng, W, H)
    look = rng.choice([("#C8102E", "#111111", "#F2C14E"), ("#2E1A47", "#E7C9A9", "#C9A04A"), ("#1F3A60", "#F4EFE6", "#B7282E"),
                       ("#F7B2C4", "#FFFFFF", "#2E1A47"), ("#2E6B4F", "#F4EFE6", "#C9A04A"), ("#111111", "#FFFFFF", "#E63946")])
    a, b, line = look
    kind = rng.choice(["harlequin", "argyle"])
    n = rng.choice([2, 3, 4])
    doc = Doc(W, H, b)
    tile = []
    w = T / n
    h = w * (1.4 if kind == "harlequin" else 1.0)
    rows = max(1, round(T / h))
    h = T / rows
    three = rng.random() < 0.5
    for j in range(rows):                                        # a checkerboard turned 45 degrees: diamonds on the background
        for i in range(n):
            cx, cy = i * w + w / 2, j * h + h / 2
            col = a if not three or (i + j) % 2 == 0 else mix(a, line, 0.5)
            tile.append(Shape(polygon([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]), fill=col))
    if kind == "argyle":                                         # dashed diagonal lines over the diamonds
        for i in range(-n, 2 * n + 1):
            for sgn in (1, -1):
                x0 = i * w
                pts = [(x0, 0), (x0 + sgn * T, T)]
                tile.append(Shape(polygon(pts, closed=False), stroke=line, width=w * 0.02))
    _repeat(doc, "Pattern", tile, T, rx, ry)
    word = "Harlequin Diamond" if kind == "harlequin" else "Argyle"
    info = _pinfo("harlequin", f"{word} Seamless Pattern", [f"{word.lower()} pattern", "diamonds", "rhombus"],
                  [kind, "diamond", "rhombus", "check", "carnival", "circus", "vintage", "classic", "geometric", "seamless", "pattern",
                   "textile", "fabric", "wrapping paper", "background"], [a, b, line], b, reps)
    info["title_parts"] = (f"{word} Seamless Pattern, Vintage Carnival and Circus Diamond Check Background for Fabric, Wrapping Paper and Textile",
                           [f"{word} Seamless Pattern", "Diamond Check Pattern"], f"{word} seamless pattern of diamonds.")
    return doc, info
