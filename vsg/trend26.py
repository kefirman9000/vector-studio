"""Styles from the 2026 trend picks: an AI HUD interface and glowing blockchain cubes (AI & futuristic), puffy
inflated shapes (3D icons & shapes), a retro halftone sunset and a woodblock / linocut landscape (Retro posters).
Flat colors only: glows, shading, halftone and carving are all separate solid shapes."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, arc, star, smooth_closed, smooth_open, mix, shade
from .params import S, count, blocked
from . import aiflow as AF


def _bg_info(style, subject, motifs, tags, colors, bg, focus_kw=None, short=None, noun="", tech=False, size="large_digital"):
    info = {"kind": "background", "style": style, "subject": subject, "motifs": motifs, "tags": tags, "colors": colors,
            "bg": bg, "size_class": size, "themed": True, "noun": noun}
    if tech:
        info["tech"] = True
    if focus_kw:
        info["focus_kw"] = focus_kw
    if short:
        info["short_subject"] = short
    return info


# ================================================================== AI HUD interface
def hud(rng, W, H, pal):
    bg, (c1, c2) = AF._colors(rng, pal, 2)
    doc = Doc(W, H, bg)
    m = min(W, H)
    cx, cy = AF._focus(W, H)
    R = S(m * rng.uniform(0.33, 0.39))
    lw = S(m * 0.003)
    AF._halo(doc, "Glow", cx, cy, m * 0.78, c1, bg, 0.2, 10)
    AF._dust(doc, rng, W, H, c1, bg, 60)
    # rings of segmented arcs, each with its own rhythm
    radii = sorted({round(rng.uniform(0.4, 1.0), 2) for _ in range(rng.randint(5, 7))} | {1.0, 0.44}, reverse=True)
    for r_ in radii:
        segs = rng.choice([3, 4, 6, 8, 24, 40])
        wmul = 0.8 if segs >= 24 else rng.uniform(1.6, 4)
        off = rng.uniform(0, math.tau)
        for i in range(segs):
            a0 = off + math.tau * i / segs
            a1 = a0 + math.tau / segs * rng.uniform(0.45, 0.85)
            col = c1 if rng.random() < 0.8 else mix(c1, "#FFFFFF", 0.6)
            p = arc(cx, cy, R * r_, a0, a1)
            doc.add("Rings", Shape(p, stroke=mix(bg, col, 0.25), width=lw * wmul * 3, cap="butt"))
            doc.add("Rings", Shape(p, stroke=col, width=lw * wmul, cap="butt"))
    for i in range(120):                                       # tick ring with a longer tick every ten
        a = math.tau * i / 120
        r0, r1 = R * 1.08, R * (1.15 if i % 10 == 0 else 1.11)
        doc.add("Ticks", Shape(polygon([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
                                       closed=False), stroke=mix(bg, c1, 0.8 if i % 10 == 0 else 0.45), width=lw * 0.8))
    a0 = rng.uniform(0, math.tau)                              # the scanning wedge, under the core
    pts = [(cx, cy)] + [(cx + R * 0.86 * math.cos(a0 + t * 0.05), cy + R * 0.86 * math.sin(a0 + t * 0.05)) for t in range(12)]
    doc.add("Scan", Shape(polygon(pts), fill=mix(bg, c1, 0.22)))
    AF._halo(doc, "Core", cx, cy, R * 0.34, c1, mix(bg, c1, 0.15), 0.6, 7)
    label = rng.choice(["AI", "AI", "AI", ""])
    doc.add("Core", Shape(circle(cx, cy, R * 0.16), fill=mix(c1, "#FFFFFF", 0.6)))
    if label:
        AF._text(doc, "Core", label, cx, cy, R * 0.12, bg)
    else:
        doc.add("Core", Shape(circle(cx, cy, R * 0.07), fill=bg))
    for sx in (-1, 1):                                         # readout bars and corner brackets either side
        x = cx + sx * R * 1.55
        if blocked(x, cy, W, H) or not (0 < x < W):
            continue
        for k in range(rng.randint(4, 6)):
            y = cy - R * 0.5 + k * R * 0.25
            L = R * rng.uniform(0.25, 0.6)
            doc.add("Panels", Shape(rect(x - (L if sx < 0 else 0), y, L, R * 0.05), fill=mix(bg, c1 if k % 3 else c2, 0.6 if k % 2 else 0.9)))
        bx = cx + sx * R * 1.35
        for by, dy in ((cy - R * 0.85, 1), (cy + R * 0.85, -1)):
            doc.add("Panels", Shape(polygon([(bx + sx * R * 0.25, by), (bx, by), (bx, by + dy * R * 0.25)], closed=False),
                                    stroke=c1, width=lw * 1.4, cap="butt", join="miter"))
    what = "AI" if label else "Futuristic"
    return doc, _bg_info("hud_ai", rng.choice([
        f"{what} HUD Interface with Glowing Circular Rings, Scanner and Data Readouts",
        f"Futuristic Circular HUD Display with {'AI Core, ' if label else ''}Rotating Rings and Tick Marks",
        f"Sci Fi Head Up Display Interface with Glowing Radar Rings{' and AI Core' if label else ''}"]),
        ["hud", "circular interface", "rings", "scanner", "data readouts"],
        ["head up display", "user interface", "sci fi", "hologram", "dashboard", "cyber", "radar", "technology", "digital",
         "futuristic", "artificial intelligence"], [c1, c2], bg, tech=True, noun=" Background",
        focus_kw=["hud", "ai interface", "futuristic interface"] if label else ["hud", "futuristic interface", "sci fi interface"],
        short=f"{what} HUD Interface with Glowing Rings")


# ================================================================== blockchain cubes
def _cube(doc, x, y, s, top, left, right, edge, bg, lw, circuit=True):
    h = s * 0.5
    T = [(x, y - h), (x + s * 0.87, y), (x, y + h), (x - s * 0.87, y)]
    L = [(x - s * 0.87, y), (x, y + h), (x, y + h + s), (x - s * 0.87, y + s)]
    R_ = [(x + s * 0.87, y), (x, y + h), (x, y + h + s), (x + s * 0.87, y + s)]
    for poly, col in ((L, left), (R_, right), (T, top)):
        doc.add("Cubes", Shape(polygon(poly), fill=col))
    for poly in (T, L, R_):
        doc.add("Cubes", Shape(polygon(poly), stroke=mix(bg, edge, 0.35), width=lw * 3))
        doc.add("Cubes", Shape(polygon(poly), stroke=edge, width=lw))
    if circuit:
        for k in range(3):
            t = (k + 1) / 4
            a = (T[3][0] + (T[0][0] - T[3][0]) * t, T[3][1] + (T[0][1] - T[3][1]) * t)
            b = (a[0] + s * 0.87 * 0.55, a[1] + h * 0.55)
            doc.add("Cubes", Shape(polygon([a, b], closed=False), stroke=mix(top, edge, 0.7), width=lw * 0.8))
            doc.add("Cubes", Shape(circle(b[0], b[1], lw * 1.6), fill=edge))


def blockchain(rng, W, H, pal):
    bg, (c1, c2) = AF._colors(rng, pal, 2)
    doc = Doc(W, H, bg)
    m = min(W, H)
    lw = S(m * 0.0025)
    AF._halo(doc, "Glow", W * 0.5, H * 0.55, m * 0.9, c1, bg, 0.18, 9)
    AF._dust(doc, rng, W, H, c1, bg, 50)
    n = count(rng.randint(4, 7), 3, 10)
    amp, freq, ph = rng.uniform(0.05, 0.14), rng.uniform(0.9, 1.6), rng.uniform(0, math.tau)
    s0 = min(m * rng.uniform(0.11, 0.14), W * 0.7 / n / 1.9)
    pts = [(W * (0.12 + 0.76 * i / (n - 1)), H * (0.52 + amp * math.sin(i * freq + ph))) for i in range(n)]
    for a, b in zip(pts, pts[1:]):                             # chain links between the blocks
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + s0 * 0.6)
        AF._glow_line(doc, "Links", [(a[0], a[1] + s0 * 0.6), mid, (b[0], b[1] + s0 * 0.6)], c1, lw, bg)
        doc.add("Links", Shape(ellipse(mid[0], mid[1], s0 * 0.22, s0 * 0.12), stroke=mix(c1, "#FFFFFF", 0.4), width=lw * 1.6))
    accent = rng.randrange(n) if rng.random() < 0.5 else -1    # sometimes one block lit up in the accent color
    for i, (x, y) in enumerate(pts):
        s = s0 * (0.85 if i % 2 else 1.0)
        col = c2 if i == accent else c1
        _cube(doc, x, y - s * 0.4, s, mix(bg, col, 0.45), mix(bg, col, 0.25), mix(bg, col, 0.12), mix(col, "#FFFFFF", 0.3), bg, lw)
    for _ in range(rng.randint(5, 10)):                        # network nodes floating above, wired down to the blocks
        x, y = rng.uniform(W * 0.08, W * 0.92), rng.uniform(H * 0.08, H * 0.3)
        p = min(pts, key=lambda q: abs(q[0] - x))
        doc.add("Nodes", Shape(polygon([(x, y), (p[0], p[1] - s0 * 0.9)], closed=False), stroke=mix(bg, c1, 0.35), width=lw * 0.6))
        AF._spark(doc, "Nodes", x, y, lw * 1.8, c1, bg, glow=2.5)
    return doc, _bg_info("blockchain_cubes", rng.choice([
        "Blockchain Concept with Glowing Isometric Blocks Linked by Chain and Network Nodes",
        "Glowing Blockchain Cubes Connected in a Chain with Circuit Lines and Data Nodes",
        "Isometric Blockchain Blocks Chain on Dark Background with Glowing Network Connections"]),
        ["blockchain", "isometric cubes", "chain links", "network nodes", "circuit lines"],
        ["crypto", "cryptocurrency", "distributed ledger", "decentralized", "web3", "fintech", "data security", "network",
         "technology", "digital"], [c1, c2], bg, tech=True, noun=" Background",
        focus_kw=["blockchain", "blockchain technology", "crypto"], short="Glowing Blockchain Cubes Linked in a Chain")


# ================================================================== puffy inflated shapes
PUFFY_SCHEMES = [
    ("pastel pink", "#FCE4EC", ["#FF6FA5", "#FFB347", "#7EC8FF", "#9B8CFF", "#62D6A6", "#FFD84D"]),
    ("lavender", "#EDE7F6", ["#9B8CFF", "#FF8FB1", "#6FD3FF", "#FFC861", "#7CE0B5"]),
    ("mint", "#E0F7F1", ["#3CCB9B", "#FF7A9A", "#FFB547", "#6EA8FF", "#B48CFF"]),
    ("sky blue", "#E3F2FD", ["#4DA3FF", "#FF7AB6", "#FFD54F", "#7CDFA0", "#A88BFF"]),
    ("cream", "#FFF6E5", ["#FF8A5C", "#FFC145", "#58C7A6", "#6C9BFF", "#E76FBF"]),
]


def _heart(cx, cy, r):
    pts = []
    for i in range(40):
        t = math.tau * i / 40
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * r / 17, cy + y * r / 17))
    return pts


def _p_heart(x, y, r):
    return smooth_closed(_heart(x, y, r), 0.7)


def _p_star(x, y, r):
    return smooth_closed([(x + r * (0.95 if i % 2 == 0 else 0.5) * math.cos(-math.pi / 2 + i * math.pi / 5),
                           y + r * (0.95 if i % 2 == 0 else 0.5) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)], 0.35)


def _p_blob(x, y, r, k=2.1):
    return smooth_closed([(x + r * (0.8 + 0.15 * math.sin(i * k)) * math.cos(i * math.tau / 9),
                           y + r * (0.8 + 0.15 * math.sin(i * k)) * math.sin(i * math.tau / 9)) for i in range(9)], 1.0)


def _p_ball(x, y, r):
    return circle(x, y, r * 0.8)


def _p_flower(x, y, r):
    pts = []
    for t in range(60):                                        # five round petals: a rounded wave, flat-topped lobes
        a = t * math.tau / 60
        k = abs(math.cos(2.5 * a)) ** 0.6
        pts.append((x + r * (0.62 + 0.3 * k) * math.cos(a - math.pi / 2), y + r * (0.62 + 0.3 * k) * math.sin(a - math.pi / 2)))
    return smooth_closed(pts, 1.0)


PUFFY_SHAPES = {"hearts": _p_heart, "stars": _p_star, "blobs": _p_blob, "bubbles": _p_ball, "flowers": _p_flower}


def _puff(doc, fn, x, y, r, col, bg):
    doc.add("Shadow", Shape(fn(x + r * 0.06, y + r * 0.12, r), fill=mix(bg, "#000000", 0.12)))
    doc.add("Puffy", Shape(fn(x, y, r), fill=shade(col, -0.18)))
    doc.add("Puffy", Shape(fn(x - r * 0.03, y - r * 0.05, r * 0.9), fill=col))
    doc.add("Puffy", Shape(fn(x - r * 0.08, y - r * 0.1, r * 0.62), fill=mix(col, "#FFFFFF", 0.22)))
    doc.add("Puffy", Shape(ellipse(x - r * 0.35, y - r * 0.38, r * 0.16, r * 0.08, -0.6), fill=mix(col, "#FFFFFF", 0.75)))
    doc.add("Puffy", Shape(circle(x - r * 0.12, y - r * 0.5, r * 0.04), fill=mix(col, "#FFFFFF", 0.75)))


def puffy(rng, W, H, pal):
    name, bg, cols = rng.choice(PUFFY_SCHEMES)
    doc = Doc(W, H, bg)
    m = min(W, H)
    kinds = rng.sample(list(PUFFY_SHAPES), rng.choice([1, 2, 3, 3, 4]))
    spots = []
    want = count(14, 5, 40)
    for _ in range(600):
        r = S(m * rng.uniform(0.07, 0.17))
        x, y = rng.uniform(r, W - r), rng.uniform(r, H - r)
        if blocked(x, y, W, H, r):
            continue
        if all(math.hypot(x - a, y - b) > (r + c) * 0.95 for a, b, c in spots):
            spots.append((x, y, r))
        if len(spots) >= want:
            break
    for x, y, r in spots:
        k = rng.choice(kinds)
        col = rng.choice(cols)
        _puff(doc, PUFFY_SHAPES[k], x, y, r, col, bg)
        if k == "flowers":                                     # a puffy center in another color
            c2 = rng.choice([c for c in cols if c != col])
            _puff(doc, _p_ball, x - r * 0.03, y - r * 0.05, r * 0.32, c2, col)
    words = {"hearts": "Hearts", "stars": "Stars", "blobs": "Blobs", "bubbles": "Bubbles", "flowers": "Flowers"}
    names = [words[k] for k in kinds]
    from .metadata import _join
    return doc, _bg_info("puffy", rng.choice([
        f"Puffy Inflated 3D {_join(names)} on {name.title()} Background",
        f"Cute Glossy Inflated {_join(names)} with Soft Shadows, Trendy Puffy 3D Style",
        f"Trendy Puffy {_join(names)}, Squishy Balloon Style Shapes on {name.title()}"]),
        ["puffy shapes", "inflated", "glossy"] + [n.lower() for n in names],
        ["3d style", "balloon", "squishy", "cute", "playful", "trendy", "kawaii", "y2k", "bubbly", "pastel", "fun"],
        cols[:3], bg, noun="", size="large_digital",
        focus_kw=["puffy", "inflated 3d", "puffy " + names[0].lower()], short=f"Puffy Inflated 3D {_join(names[:2])}")


# ================================================================== retro halftone sunset poster
RETRO_SCHEMES = [
    ("Classic Seventies", "#F4E6C8", "#2E1F1A", ["#E4572E", "#F3A712", "#29335C", "#2A9D8F"]),
    ("Desert Dusk", "#F6E3C6", "#3B2A2A", ["#D9480F", "#F2A541", "#6A3D7A", "#C1666B"]),
    ("Ocean Retro", "#EFE7D3", "#1F2A36", ["#F25C54", "#F7B267", "#1D4E89", "#00A6A6"]),
    ("Faded Pastel", "#FBEFE3", "#4A3B3B", ["#F28482", "#F6BD60", "#84A59D", "#5E6472"]),
]


def halftone_sunset(rng, W, H, pal):
    sname, cream, ink, cols = rng.choice(RETRO_SCHEMES)
    doc = Doc(W, H, cream)
    m = min(W, H)
    cx, cy = W * rng.uniform(0.35, 0.65), H * rng.uniform(0.58, 0.66)
    n = rng.choice([20, 24, 28, 32, 36])
    for i in range(0, n, 2):                                   # sunburst rays
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        Rr = W + H
        doc.add("Rays", Shape(polygon([(cx, cy), (cx + Rr * math.cos(a0), cy + Rr * math.sin(a0)),
                                       (cx + Rr * math.cos(a1), cy + Rr * math.sin(a1))]), fill=mix(cream, cols[1], 0.35)))
    R = m * rng.uniform(0.26, 0.33)
    doc.add("Sun", Shape(circle(cx, cy, R), fill=cols[0]))
    stripes = rng.randint(4, 6)
    for k in range(stripes):                                   # the striped lower half of the sun
        y = cy + R * (0.08 + 0.85 * k / stripes)
        doc.add("Sun", Shape(rect(cx - R, y, 2 * R, R * (0.03 + 0.025 * k)), fill=cream))
    layers = rng.choice([2, 2, 3])
    tops = [0.7, 0.8, 0.88][:layers] if layers == 3 else [0.72, 0.83]
    for layer, top in enumerate(tops):                         # hills that dissolve upward into halftone dots
        col = cols[2 + layer % 2] if layer < 2 else shade(cols[2], -0.25)
        f = rng.uniform(1.1, 2.0)
        ph = rng.uniform(0, math.tau)
        def hy(x):
            return H * top + H * 0.05 * math.sin(x / W * math.tau * f + ph)
        pts = [(W * i / 60, hy(W * i / 60)) for i in range(61)]
        doc.add("Hills", Shape(polygon(pts + [(W, H), (0, H)]), fill=col))
        step = m * 0.022
        y = H * top - H * 0.13
        row = 0
        while y < H * top + H * 0.06:
            x = (row % 2) * step / 2
            while x < W:
                yy = hy(x)
                if y < yy:
                    t = 1 - (yy - y) / (H * 0.12)
                    if t > 0.05:
                        doc.add("Halftone", Shape(circle(x, y, step * 0.45 * min(1, t)), fill=col))
                x += step
            y += step * 0.87
            row += 1
    for _ in range(count(2200, 300, 8000)):                    # grain specks
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        doc.add("Grain", Shape(circle(x, y, m * rng.uniform(0.0008, 0.0018)), fill=mix(cream, ink, rng.uniform(0.25, 0.6))))
    return doc, _bg_info("halftone_sunset", rng.choice([
        f"Retro Sunset Poster with Sunburst Rays, Striped Sun and Halftone Hills in {sname} Colors",
        "Vintage 70s Sunset Landscape with Halftone Dot Hills, Sunburst and Grain Texture",
        "Retro Striped Sun over Halftone Hills, Grainy Vintage Sunburst Poster"]),
        ["retro sunset", "sunburst", "striped sun", "halftone dots", "hills", "grain texture"],
        ["retro", "vintage", "70s", "seventies", "groovy", "poster", "landscape", "sunrise", "nostalgic", "risograph", "print"],
        cols[:3], cream, noun="", size="large_digital",
        focus_kw=["retro sunset", "70s retro", "halftone"], short="Retro Sunset Poster with Halftone Hills")


# ================================================================== woodblock / linocut landscape
WOOD_SCHEMES = [
    ("Indigo and Red", "#F1E9DA", "#1D2B3A", "#C8423B", "#3F6E8C"),
    ("Forest", "#EFE8D8", "#1F3A2E", "#D96C3B", "#4F7A5C"),
    ("Dusk", "#F3E6D3", "#2D2240", "#E0A23B", "#6B5B95"),
    ("Mono Ink", "#F4EFE6", "#1A1A1A", "#B23A2E", "#5A5A5A"),
]


def _gouge(doc, layer, x0, y0, x1, y1, w, col):
    """A carved sliver, thick in the middle and pointed at both ends, like a V-gouge cut."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    doc.add(layer, Shape(smooth_closed([(x0, y0), (mx + nx, my + ny), (x1, y1), (mx - nx, my - ny)], 0.6), fill=col))


def woodblock(rng, W, H, pal):
    sname, paper, ink, red, blue = rng.choice(WOOD_SCHEMES)
    doc = Doc(W, H, paper)
    m = min(W, H)
    sea = H * rng.uniform(0.74, 0.8)
    moon = rng.random() < 0.3
    sx, sy, sr = W * rng.uniform(0.62, 0.8), H * rng.uniform(0.22, 0.34), m * rng.uniform(0.13, 0.18)
    doc.add("Sun", Shape(circle(sx, sy, sr), fill=paper if moon else red))
    if moon:
        doc.add("Sun", Shape(circle(sx, sy, sr), stroke=ink, width=m * 0.006))
        for k in range(5):                                     # carved lines across the moon, inside its edge
            dy = sr * (-0.5 + k * 0.25)
            half = math.sqrt(max(0.0, sr * sr * 0.8 - dy * dy))
            _gouge(doc, "Sun", sx - half, sy + dy, sx + half * 0.8, sy + dy, sr * 0.05, mix(paper, ink, 0.35))
    else:
        for k in range(18):
            a = k * math.tau / 18
            _gouge(doc, "Sun", sx + sr * 0.35 * math.cos(a), sy + sr * 0.35 * math.sin(a), sx + sr * 0.9 * math.cos(a),
                   sy + sr * 0.9 * math.sin(a), sr * 0.07, paper)
    peaks = rng.choice([2, 2, 3])
    specs = [(0.3, 0.25, 0.55, ink), (0.62, 0.38, 0.5, blue), (0.85, 0.5, 0.4, mix(blue, ink, 0.5))][:peaks]
    for px, top, wid, col in specs:                            # mountains with carved strata
        px += rng.uniform(-0.05, 0.05)
        peak = (W * px, H * (top + rng.uniform(-0.04, 0.04)))
        bl, br = (W * (px - wid / 2) - W * 0.1, sea + H * 0.02), (W * (px + wid / 2) + W * 0.1, sea + H * 0.02)
        doc.add("Mountains", Shape(polygon([bl, peak, br]), fill=col))
        if rng.random() < 0.6 and col != paper:                # a snow cap
            t = 0.22
            doc.add("Mountains", Shape(polygon([peak, (peak[0] + (br[0] - peak[0]) * t, peak[1] + (br[1] - peak[1]) * t),
                                                (peak[0] + (br[0] - peak[0]) * t * 0.5, peak[1] + (br[1] - peak[1]) * t * 0.8),
                                                (peak[0], peak[1] + (bl[1] - peak[1]) * t),
                                                (peak[0] + (bl[0] - peak[0]) * t * 0.6, peak[1] + (bl[1] - peak[1]) * t * 0.85),
                                                (peak[0] + (bl[0] - peak[0]) * t, peak[1] + (bl[1] - peak[1]) * t)]), fill=mix(paper, col, 0.22)))
        for k in range(count(14, 6, 30)):
            t = 0.25 + 0.7 * k / 14
            y = peak[1] + (sea - peak[1]) * t
            xl = peak[0] + (bl[0] - peak[0]) * t
            xr = peak[0] + (br[0] - peak[0]) * t
            span = xr - xl
            a = xl + span * rng.uniform(0.05, 0.3)
            b = a + span * rng.uniform(0.2, 0.45)
            _gouge(doc, "Mountains", a, y, b, y + H * rng.uniform(-0.01, 0.01), m * 0.012, paper)
    doc.add("Sea", Shape(rect(0, sea, W, H - sea), fill=blue))
    rows = int((H - sea) / (m * 0.055)) + 1
    for row in range(rows):                                    # scalloped wave crests
        y = sea + m * 0.04 + row * m * 0.055
        r = m * 0.04
        x = -W * 0.05 + (row % 2) * r * 1.15
        while x < W + r:
            pts = [(x + r * math.cos(math.pi + t * math.pi / 10), y + r * 0.8 * math.sin(math.pi + t * math.pi / 10)) for t in range(11)]
            doc.add("Waves", Shape(smooth_open(pts), stroke=paper, width=m * 0.008))
            x += r * 2.3
    for _ in range(rng.randint(6, 11)):                        # carved cloud lines in the sky
        y = H * rng.uniform(0.05, 0.2)
        x = W * rng.uniform(0.02, 0.6)
        _gouge(doc, "Sky", x, y, x + W * rng.uniform(0.1, 0.22), y, m * 0.008, mix(paper, ink, 0.25))
    what = "Moon" if moon else "Red Sun"
    return doc, _bg_info("woodblock", rng.choice([
        f"Woodblock Print Style Mountains, {what} and Ocean Waves, Linocut Landscape in {sname}",
        f"Linocut Mountain Landscape with Carved Lines, {what} and Scalloped Sea Waves",
        f"Japanese Woodblock Inspired Landscape, Mountains and Waves under a {what}"]),
        ["woodblock print", "mountains", "waves", "moon" if moon else "sun", "carved lines"],
        ["linocut", "printmaking", "landscape", "japanese style", "ukiyo e", "block print", "hand carved", "ocean", "nature",
         "vintage", "poster", "art print"], [ink, red, blue], paper, noun="", size="large_digital",
        focus_kw=["woodblock print", "linocut", "block print"], short=f"Woodblock Print Mountains and Waves with {what}")


AI_STYLES = {"hud_ai": "AI HUD interface with glowing rings", "blockchain_cubes": "Glowing blockchain cubes in a chain"}
AI = {"hud_ai": hud, "blockchain_cubes": blockchain}
THREE_D_STYLES = {"puffy": "Puffy inflated shapes (hearts, stars, bubbles)"}
THREE_D = {"puffy": puffy}
POSTER_STYLES = {"halftone_sunset": "Retro halftone sunset", "woodblock": "Woodblock / linocut landscape"}
POSTERS = {"halftone_sunset": halftone_sunset, "woodblock": woodblock}


# ================================================================== hand-drawn doodles
DOODLE_SCHEMES = [
    ("cream", "#FFF8EE", "#2B2B2B", ["#FF8A65", "#FFD54F", "#81C784", "#64B5F6", "#BA68C8"]),
    ("white", "#FFFFFF", "#222222", ["#FF7A90", "#FFC94D", "#6FD3A0", "#62A8FF", "#B28DFF"]),
    ("blush", "#FDEDEE", "#3A2C2C", ["#F48FB1", "#FFCC80", "#A5D6A7", "#90CAF9", "#CE93D8"]),
    ("chalkboard", "#263238", "#F5F5F5", ["#FF8A80", "#FFE57F", "#B9F6CA", "#80D8FF", "#EA80FC"]),
]


def _catmull(pts, n=10, closed=False):
    """Points along a smooth curve through pts."""
    if closed:
        pts = pts + pts[:3]
    out = []
    for i in range(len(pts) - 3 if closed else len(pts) - 1):
        if closed:
            p0, p1, p2, p3 = pts[i], pts[i + 1], pts[i + 2], pts[i + 3]
        else:
            p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def _drift(rng, pts, amp):
    """A slow, smooth wander along the line (a hand drifting), not per-point jitter."""
    n = len(pts)
    ph = [rng.uniform(0, math.tau) for _ in range(4)]
    f = [rng.uniform(1.2, 2.2), rng.uniform(2.5, 4.0)]
    out = []
    for i, (x, y) in enumerate(pts):
        t = i / max(1, n - 1)
        out.append((x + amp * (math.sin(f[0] * math.tau * t + ph[0]) * 0.7 + math.sin(f[1] * math.tau * t + ph[1]) * 0.3),
                    y + amp * (math.sin(f[0] * math.tau * t + ph[2]) * 0.7 + math.sin(f[1] * math.tau * t + ph[3]) * 0.3)))
    return out


def _brush(rng, pts, w):
    """A filled pen stroke along pts: thin at both ends, swelling with a little pen pressure in between."""
    n = len(pts)
    ph = rng.uniform(0, math.tau)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        t = i / max(1, n - 1)
        ww = w * (0.25 + 0.75 * math.sin(math.pi * t) ** 0.4) * (1 + 0.14 * math.sin(5 * math.pi * t + ph))
        nx, ny = -dy / L * ww / 2, dx / L * ww / 2
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    return polygon(left + right[::-1])


def _ink(doc, rng, ctrl, w, ink, closed=False, amp=None):
    amp = w * 1.2 if amp is None else amp
    if closed:                                                 # start anywhere, go round, overshoot past the start
        k = rng.randrange(len(ctrl))
        ctrl = ctrl[k:] + ctrl[:k]
        ctrl = ctrl + ctrl[:2]
        line = _catmull(ctrl, 10)
        line = line[: int(len(line) * (len(ctrl) - 1.6) / (len(ctrl) - 1))]
    else:
        line = _catmull(ctrl, 10)
    doc.add("Ink", Shape(_brush(rng, _drift(rng, line, amp), w), fill=ink))


def doodles(rng, W, H, pal):
    sname, bg, ink, accents = rng.choice(DOODLE_SCHEMES)
    doc = Doc(W, H, bg)
    m = min(W, H)
    w = S(m * 0.0075)

    def colour(pts, col):
        off = w * rng.uniform(1.5, 3)
        doc.add("Color", Shape(smooth_closed([(x + off, y + off) for x, y in pts], 1.0), fill=col))

    def heart(x, y, r):
        pts = _heart(x, y, r)[::3]
        colour(pts, rng.choice(accents))
        _ink(doc, rng, pts, w, ink, True)

    def starf(x, y, r):
        pts = [(x + r * (1 if i % 2 == 0 else 0.45) * math.cos(-math.pi / 2 + i * math.pi / 5),
                y + r * (1 if i % 2 == 0 else 0.45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        dense = []                                             # straight runs between the points keep them sharp
        for a, b in zip(pts, pts[1:] + pts[:1]):
            dense += [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)]
        colour(pts, rng.choice(accents))
        _ink(doc, rng, dense, w, ink, True)

    def sun(x, y, r):
        pts = [(x + r * 0.5 * math.cos(t * math.tau / 10), y + r * 0.5 * math.sin(t * math.tau / 10)) for t in range(10)]
        colour(pts, accents[1])
        _ink(doc, rng, pts, w, ink, True)
        for k in range(9):
            a = k * math.tau / 9 + rng.uniform(-0.1, 0.1)
            r0, r1 = r * rng.uniform(0.64, 0.7), r * rng.uniform(0.98, 1.1)
            mid = (r0 + r1) / 2
            _ink(doc, rng, [(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + mid * math.cos(a + 0.03), y + mid * math.sin(a + 0.03)),
                            (x + r1 * math.cos(a), y + r1 * math.sin(a))], w * 1.1, ink, amp=w * 0.15)

    def cloud(x, y, r):
        bumps = [(-0.55, 0.3), (-0.15, 0.44), (0.28, 0.38), (0.62, 0.27)]
        top = []
        for i in range(41):                                    # the outline is the top edge of the overlapping bumps
            px = -0.85 + 1.7 * i / 40
            ys = [-(rr * rr - (px - bx) ** 2) ** 0.5 for bx, rr in bumps if abs(px - bx) < rr]
            top.append((x + px * r, y + (min(ys) if ys else 0) * r))
        pts = top + [(x + 0.7 * r, y + 0.08 * r), (x, y + 0.1 * r), (x - 0.7 * r, y + 0.08 * r)]
        colour(pts, accents[3])
        _ink(doc, rng, pts, w, ink, True, amp=w * 0.6)

    def swirl(x, y, r):
        _ink(doc, rng, [(x + r * (t / 14) * math.cos(t * 0.9), y + r * (t / 14) * math.sin(t * 0.9)) for t in range(15)], w, ink)

    def leaf(x, y, r):
        a = rng.uniform(0, math.tau)
        ca, sa = math.cos(a), math.sin(a)
        local = [(0.38 * math.sin(t / 6 * math.pi), -1 + t / 3) for t in range(7)] + [(-0.38 * math.sin(t / 6 * math.pi), 1 - t / 3) for t in range(1, 6)]
        pts = [(x + r * (px * ca - py * sa), y + r * (px * sa + py * ca)) for px, py in local]
        colour(pts, accents[2])
        _ink(doc, rng, pts, w, ink, True)
        _ink(doc, rng, [(x + r * 1.25 * sa, y - r * 1.25 * ca), (x, y), (x - r * 0.7 * sa, y + r * 0.7 * ca)], w * 0.8, ink, amp=w * 0.4)

    def flower(x, y, r):
        for k in range(5):                                     # five loopy petals around a dot
            a = k * math.tau / 5 + rng.uniform(-0.1, 0.1)
            px, py = x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a)
            pts = [(px + r * 0.38 * math.cos(a) * math.cos(t) - r * 0.24 * math.sin(a) * math.sin(t),
                    py + r * 0.38 * math.sin(a) * math.cos(t) + r * 0.24 * math.cos(a) * math.sin(t)) for t in [i * math.tau / 8 for i in range(8)]]
            if k == 0:
                colour(pts, accents[0])
            _ink(doc, rng, pts, w * 0.9, ink, True, amp=w * 0.6)
        colour([(x + r * 0.2 * math.cos(t * math.tau / 8), y + r * 0.2 * math.sin(t * math.tau / 8)) for t in range(8)], accents[1])
        _ink(doc, rng, [(x + r * 0.18 * math.cos(t * math.tau / 8), y + r * 0.18 * math.sin(t * math.tau / 8)) for t in range(8)], w, ink, True, amp=w * 0.3)

    themes = {"sky": [sun, cloud, starf, swirl], "love": [heart, starf, swirl, flower], "nature": [leaf, flower, sun, swirl],
              "mix": [heart, starf, sun, cloud, swirl, leaf, flower]}
    theme = rng.choice(list(themes))
    makers = themes[theme]
    spots = []
    for _ in range(800):
        r = S(m * rng.uniform(0.07, 0.11))
        x, y = rng.uniform(r * 1.3, W - r * 1.3), rng.uniform(r * 1.3, H - r * 1.3)
        if blocked(x, y, W, H, r):
            continue
        if all(math.hypot(x - a, y - b) > (r + c) * 1.25 for a, b, c in spots):
            spots.append((x, y, r))
    spots = spots[:count(24, 6, 80)]
    used = []
    for i, (x, y, r) in enumerate(spots):
        f = makers[i % len(makers)]
        f(x, y, r)
        used.append(f.__name__)
    for _ in range(count(40, 0, 200)):                         # dots between the doodles
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if all(math.hypot(x - a, y - b) > c * 1.3 for a, b, c in spots):
            doc.add("Ink", Shape(circle(x, y, w * 0.8), fill=ink))
    words = {"heart": "Hearts", "starf": "Stars", "sun": "Suns", "cloud": "Clouds", "swirl": "Swirls", "leaf": "Leaves", "flower": "Flowers"}
    names = [words[n] for n in dict.fromkeys(used)]
    from .metadata import _join
    where = "on Chalkboard" if sname == "chalkboard" else f"on {sname.title()} Background"
    return doc, _bg_info("ink_doodles", rng.choice([
        f"Hand Drawn Doodle {_join(names[:4])} {where}, Cute Ink Sketch Style",
        f"Cute Hand Drawn Doodles of {_join(names[:4])} with Offset Color Fills",
        f"Playful Ink Doodle Set, Sketchy {_join(names[:4])} {where}"]),
        ["doodles", "hand drawn", "ink sketch"] + [n.lower() for n in names],
        ["doodle", "sketch", "cute", "playful", "kids", "childish", "line art", "scribble", "whimsical", "fun", "marker"],
        accents[:3], bg, noun="", size="large_digital",
        focus_kw=["hand drawn doodles", "doodle", "doodle " + names[0].lower()], short=f"Hand Drawn Doodle {_join(names[:3])}")


KIDS_STYLES = {"ink_doodles": "Hand-drawn ink doodles"}
KIDS = {"ink_doodles": doodles}


# ================================================================== neurotech: glowing head, brain, wearables
NEURO_SCHEMES = [
    # name, bg, head, head glow, waves, sparkles, brain hot, brain cool, gadget, gadget accent
    ("Neon Purple", "#2A0845", "#3A0E7A", "#7B5CFF", "#FF3DD6", "#3FE0E0", "#FF9A5A", "#3B35E8", "#2B2FA8", "#F2A65A"),
    ("Midnight Blue", "#071233", "#11245E", "#4F8BFF", "#38E1FF", "#FFD166", "#FF8A5B", "#2440C8", "#1F3A8A", "#FFB86B"),
    ("Magenta Teal", "#1C0B2E", "#2D1356", "#B65CFF", "#00E5C3", "#FF5FD2", "#FFB347", "#5B3BF0", "#33237A", "#00D1B2"),
]


BRAIN_OUTLINE = [(0.42, 0.05), (0.5, -0.07), (0.48, -0.21), (0.39, -0.32), (0.25, -0.40), (0.07, -0.44), (-0.11, -0.42),
                 (-0.27, -0.36), (-0.40, -0.25), (-0.48, -0.11), (-0.49, 0.03), (-0.44, 0.13), (-0.31, 0.12), (-0.19, 0.16),
                 (-0.07, 0.23), (0.09, 0.25), (0.22, 0.21), (0.30, 0.13), (0.36, 0.07)]


def _brain(doc, rng, cx, cy, size, hot, cool, bg, flip=False):
    """A stylized glowing brain in side view, facing right (left when flip): cerebrum with the lateral and central
    fissures and grooves curling in from the edge, cerebellum and brainstem below. size: its width."""
    sx = -1 if flip else 1

    def P(x, y):
        return (cx + sx * x * size, cy + y * size)
    w = size * 0.02
    AF._halo(doc, "Brain", cx, cy - size * 0.05, size * 0.75, hot, bg, 0.3, 7)
    # brainstem and cerebellum behind the cerebrum
    doc.add("Brain", Shape(smooth_closed([P(-0.17, 0.15), P(-0.07, 0.16), P(-0.09, 0.42), P(-0.16, 0.42)], 0.6), fill=shade(cool, 0.1)))
    cb = [P(-0.33 + 0.17 * math.cos(t * math.tau / 16), 0.2 + 0.1 * math.sin(t * math.tau / 16) * (0.6 if math.sin(t * math.tau / 16) < 0 else 1))
          for t in range(16)]
    doc.add("Brain", Shape(smooth_closed(cb, 1.0), fill=mix(hot, cool, 0.45)))
    for k in range(4):                                         # cerebellum folds
        y = 0.17 + 0.045 * k
        doc.add("Brain", Shape(smooth_open([P(-0.46 + 0.02 * k, y), P(-0.33, y + 0.025), P(-0.2 - 0.02 * k, y)]), stroke=cool, width=w * 0.8))
    # the cerebrum: a bumpy outline (the gyri show at the edge), then soft lighter layers toward the top
    dense = _catmull(BRAIN_OUTLINE, 8, closed=True)
    bumps = 24
    bumpy = []
    for k, (x, y) in enumerate(dense):                         # rounded lobes all round, not a saw edge
        L = math.hypot(x, y + 0.08) or 1
        r = 0.013 * abs(math.sin(math.pi * bumps * k / len(dense))) - 0.006
        bumpy.append((x + x / L * r, y + (y + 0.08) / L * r))
    out = [P(x, y) for x, y in bumpy]
    doc.add("Brain", Shape(smooth_closed(out, 0.5), fill=hot))
    doc.add("Brain", Shape(smooth_closed([P(x * 0.86 + 0.01, y * 0.78 - 0.07) for x, y in BRAIN_OUTLINE], 0.9), fill=mix(hot, "#FFFFFF", 0.15)))
    doc.add("Brain", Shape(smooth_closed([P(x * 0.6 + 0.03, y * 0.5 - 0.17) for x, y in BRAIN_OUTLINE], 0.9), fill=mix(hot, "#FFFFFF", 0.28)))

    def inside(x, y, k=0.9):
        """Is (x, y) inside the outline shrunk by k? (ray casting on the plain outline)"""
        x, y = x / k, (y + 0.08) / k - 0.08
        c = False
        for (ax, ay), (bx, by) in zip(BRAIN_OUTLINE, BRAIN_OUTLINE[1:] + BRAIN_OUTLINE[:1]):
            if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay):
                c = not c
        return c
    taken = []                                                 # every groove point so far: grooves never touch

    def free(x, y, gap):
        return all((x - a) ** 2 + (y - b) ** 2 > gap * gap for a, b in taken)

    def draw(pts, width):
        shown = [P(x, y) for x, y in pts]
        doc.add("Folds", Shape(smooth_open(shown), stroke=cool, width=width))
        if len(shown) >= 4:                                    # a pale glint along the ridge beside it
            doc.add("Folds", Shape(smooth_open([(x + sx * width * 0.9, y - width) for x, y in shown[1:-1]]),
                                   stroke=mix(hot, "#FFFFFF", 0.55), width=width * 0.35))
    # the two main fissures first
    for pts, wid in (([(0.31, 0.08), (0.18, 0.04), (0.04, 0.03), (-0.1, 0.0), (-0.2, -0.06)], 1.5),
                     ([(0.02, -0.42), (-0.03, -0.31), (0.03, -0.2), (-0.02, -0.09), (0.02, -0.01)], 1.4)):
        dense_f = _catmull(pts, 4)
        draw(pts, w * wid)
        taken.extend(dense_f)
    # then winding grooves grown one step at a time, curling and switching direction like real folds
    step, gap = 0.017, 0.037
    for _ in range(2500):
        x, y = rng.uniform(-0.46, 0.48), rng.uniform(-0.42, 0.22)
        if not inside(x, y, 0.93) or not free(x, y, gap * 1.15):
            continue
        a = rng.uniform(0, math.tau)
        turn = rng.choice([-1, 1]) * rng.uniform(0.3, 0.6)
        flip_at = rng.randint(3, 6)
        pts = [(x, y)]
        for k in range(rng.randint(8, 24)):
            if k and k % flip_at == 0:
                turn = -turn                                   # switch the curl: winding, maze-like folds
            a += turn
            nx, ny = pts[-1][0] + step * math.cos(a), pts[-1][1] + step * math.sin(a)
            if not inside(nx, ny, 0.9) or not free(nx, ny, gap):
                break
            pts.append((nx, ny))
        if len(pts) >= 4:
            draw(pts, w * rng.uniform(1.0, 1.3))
            taken.extend(pts)
    doc.add("Folds", Shape(smooth_closed(out, 0.5), stroke=shade(hot, -0.25), width=w * 0.8))


def _sparkle(doc, x, y, r, col, core):
    doc.add("Sparkles", Shape(star(x, y, r, r * 0.22, 8), fill=col))
    doc.add("Sparkles", Shape(circle(x, y, r * 0.16), fill=core))


def _gadget(doc, kind, x, y, s, ang, body, accent, screen, bg):
    """One floating wearable, drawn around (x, y), size s, turned by ang."""
    out = []
    lw = s * 0.05

    def add(path, **kw):
        out.append(Shape(path.rotate(ang, x, y), **kw))
    edge = mix(body, "#FFFFFF", 0.35)
    if kind == "watch":
        add(rounded_rect(x - s * 0.22, y - s * 0.75, s * 0.44, s * 1.5, s * 0.16), fill=shade(body, -0.15))
        for k in range(4):                                     # band holes
            add(rounded_rect(x - s * 0.06, y + s * (0.42 + 0.08 * k), s * 0.12, s * 0.035, s * 0.015), fill=mix(body, bg, 0.5))
        add(rounded_rect(x - s * 0.38, y - s * 0.45, s * 0.76, s * 0.9, s * 0.18), fill=body)
        add(rounded_rect(x - s * 0.38, y - s * 0.45, s * 0.76, s * 0.9, s * 0.18), stroke=edge, width=lw)
        add(rounded_rect(x - s * 0.3, y - s * 0.37, s * 0.6, s * 0.74, s * 0.12), fill=screen)
        add(circle(x, y - s * 0.06, s * 0.17), stroke=mix(screen, accent, 0.3), width=lw * 1.3)      # a fitness ring
        add(arc(x, y - s * 0.06, s * 0.17, -math.pi / 2, math.pi * 0.9), stroke=accent, width=lw * 1.3, cap="round")
        add(circle(x, y - s * 0.06, s * 0.05), fill=mix(accent, "#FFFFFF", 0.4))
        add(rounded_rect(x - s * 0.18, y + s * 0.18, s * 0.36, s * 0.05, s * 0.025), fill=mix(screen, accent, 0.55))
        add(rounded_rect(x - s * 0.18, y + s * 0.26, s * 0.22, s * 0.05, s * 0.025), fill=mix(screen, accent, 0.35))
        add(rounded_rect(x + s * 0.36, y - s * 0.12, s * 0.07, s * 0.16, s * 0.03), fill=accent)
    elif kind == "ring":
        add(ellipse(x, y + s * 0.08, s * 0.42, s * 0.3), stroke=shade(accent, -0.3), width=s * 0.16)
        add(ellipse(x, y, s * 0.42, s * 0.3), stroke=accent, width=s * 0.14)
        add(arc(x, y, s * 0.42, math.pi * 1.1, math.pi * 1.7).scale(1, x, y, sy=0.3 / 0.42), stroke=mix(accent, "#FFFFFF", 0.6), width=s * 0.04)
        for k in range(3):
            a = math.pi * (0.25 + 0.2 * k)
            add(rounded_rect(x + s * 0.42 * math.cos(a) - s * 0.03, y + s * 0.3 * math.sin(a) - s * 0.04, s * 0.06, s * 0.08, s * 0.02), fill=body)
    elif kind == "glasses":
        for dx in (-0.36, 0.36):
            add(rounded_rect(x + s * dx - s * 0.3, y - s * 0.2, s * 0.6, s * 0.42, s * 0.1), fill=body)
            add(rounded_rect(x + s * dx - s * 0.24, y - s * 0.15, s * 0.48, s * 0.32, s * 0.07), fill=mix(accent, "#FFFFFF", 0.1))
            add(polygon([(x + s * dx - s * 0.24, y - s * 0.15), (x + s * dx + s * 0.05, y - s * 0.15), (x + s * dx - s * 0.24, y + s * 0.12)]), fill=mix(body, accent, 0.4))
        add(rect(x - s * 0.08, y - s * 0.14, s * 0.16, s * 0.06), fill=body)
        add(polygon([(x - s * 0.66, y - s * 0.12), (x - s * 0.98, y - s * 0.32), (x - s * 0.96, y - s * 0.26), (x - s * 0.66, y - s * 0.04)]), fill=shade(body, -0.15))
    elif kind == "headband":
        p = arc(x, y + s * 0.5, s * 0.85, math.pi * 1.08, math.pi * 1.92)
        add(p, stroke=shade(body, -0.2), width=s * 0.2, cap="round")
        add(p, stroke=body, width=s * 0.14, cap="round")
        add(arc(x, y + s * 0.5, s * 0.85, math.pi * 1.2, math.pi * 1.8), stroke=edge, width=s * 0.025)
        for k in range(4):                                     # sensor pads along the band
            a = math.pi * (1.3 + 0.12 * k)
            px, py = x + s * 0.85 * math.cos(a), y + s * 0.5 + s * 0.85 * math.sin(a)
            add(circle(px, py, s * 0.05), fill=accent)
    else:                                                      # earbud
        add(smooth_closed([(x - s * 0.2, y - s * 0.4), (x + s * 0.18, y - s * 0.32), (x + s * 0.1, y + s * 0.02), (x + s * 0.24, y + s * 0.2),
                           (x - s * 0.02, y + s * 0.36), (x - s * 0.24, y + s * 0.05)], 1.0), fill=body)
        add(circle(x - s * 0.14, y + s * 0.18, s * 0.17), fill=shade(accent, -0.15))
        add(circle(x - s * 0.16, y + s * 0.16, s * 0.14), fill=accent)
    for sh in out:
        doc.add("Gadgets", sh)


def neuro_wearables(rng, W, H, pal):
    name, bg, head, glow, wave, spark, hot, cool, gadget, accent = rng.choice(NEURO_SCHEMES)
    doc = Doc(W, H, bg)
    m = min(W, H)
    lw = S(m * 0.003)
    hs = min(H * 0.9, W * 1.05)                                # the head fills the height and runs off the bottom
    hx, hy = W * 0.5, H * 0.1 + 0.47 * hs
    flip = rng.random() < 0.5
    AF._halo(doc, "Glow", hx, H * 0.45, max(W, H) * 0.6, glow, bg, 0.22, 10)
    AF._dust(doc, rng, W, H, spark, bg, 70)
    # neon waves crossing behind the head
    for k in range(3):
        amp, f, ph = H * rng.uniform(0.06, 0.11), rng.uniform(2.5, 3.6), rng.uniform(0, math.tau)
        y0 = H * rng.uniform(0.32, 0.46)
        pts = [(W * i / 120, y0 + amp * (0.6 + 0.4 * abs(i / 60 - 1)) * math.sin(f * math.tau * i / 120 + ph)) for i in range(121)]
        AF._glow_curve(doc, "Waves", pts, wave, lw * 1.2, bg, core=0.35, glow=0.8)
    # the head in profile
    prof = [(-0.2, 0.9), (-0.22, 0.52), (-0.34, 0.3), (-0.4, 0.05), (-0.39, -0.2), (-0.27, -0.39), (-0.04, -0.47), (0.18, -0.42),
            (0.31, -0.27), (0.35, -0.1), (0.36, -0.02), (0.44, 0.09), (0.44, 0.12), (0.37, 0.15), (0.39, 0.2), (0.36, 0.23),
            (0.38, 0.27), (0.33, 0.35), (0.2, 0.4), (0.13, 0.48), (0.14, 0.9)]
    pts = [(hx + (-px if flip else px) * hs, hy + py * hs) for px, py in prof]
    path = smooth_closed(pts, 0.5)
    for wmul, t in ((14, 0.12), (7, 0.25), (3, 0.5)):
        doc.add("Head", Shape(path, stroke=mix(bg, glow, t), width=lw * wmul))
    doc.add("Head", Shape(path, fill=head))
    _brain(doc, rng, hx, hy - 0.2 * hs, 0.47 * hs, hot, cool, head, flip)
    doc.add("Outline", Shape(path, stroke=mix(glow, "#FFFFFF", 0.2), width=lw * 1.2))     # last, so the brain glow never hides it
    # floating wearables around the head, never over the face
    kinds = rng.sample(["watch", "ring", "glasses", "headband", "earbud"], rng.randint(3, 5))
    taken = [(hx, hy - 0.2 * hs, 0.3 * hs)]                    # the brain: no sparkle lands on it
    side = 0.5 - min(0.42, hs * 0.55 / W)                       # the gadgets sit just outside the head on each side
    spots = {"headband": (side, 0.28), "glasses": (1 - side, 0.3), "watch": (side + 0.02, 0.74), "ring": (1 - side, 0.72), "earbud": (0.42, 0.62)}
    for k in kinds:
        sx, sy = spots[k]
        if flip:
            sx = 1 - sx
        size = m * {"headband": 0.3, "glasses": 0.2, "watch": 0.24, "ring": 0.18, "earbud": 0.14}[k] * rng.uniform(0.9, 1.1)
        x, y = W * sx + rng.uniform(-0.03, 0.03) * W, H * sy + rng.uniform(-0.04, 0.04) * H
        bx, by, br = taken[0]                                  # keep clear of the brain: slide out sideways
        while math.hypot(x - bx, y - by) < br + size * 0.7 and 0 < x < W:
            x += size * 0.1 * (1 if x >= bx else -1)
        x = min(max(x, size * 0.75), W - size * 0.75)          # whole gadget inside the frame
        y = min(max(y, size * 0.8), H - size * 0.8)
        if blocked(x, y, W, H):
            continue
        _gadget(doc, k, x, y, size, rng.uniform(-0.5, 0.5), gadget, accent, mix(bg, "#000000", 0.4), bg)
        taken.append((x, y, size))
    for _ in range(rng.randint(6, 10)):                        # star sparkles
        x, y = rng.uniform(0.05, 0.95) * W, rng.uniform(0.08, 0.9) * H
        if any(math.hypot(x - a, y - b) < c * 0.9 for a, b, c in taken):     # never on a gadget
            continue
        _sparkle(doc, x, y, m * rng.uniform(0.02, 0.045), spark, mix(wave, "#FFFFFF", 0.2))
    names = {"watch": "Smartwatch", "ring": "Smart Ring", "glasses": "Smart Glasses", "headband": "Headband", "earbud": "Earbud"}
    from .metadata import _join
    gear = _join([names[k] for k in kinds][:3])
    return doc, _bg_info("neuro_wearables", rng.choice([
        f"Wearable Tech Concept, Glowing Head with Brain and Floating {gear}",
        f"Neurotech and Wearables, Human Head Silhouette with Glowing Brain, Neon Waves and {gear}",
        "Brain Health Tracking Concept with Glowing Brain, Brain Waves and Wearable Devices"]),
        ["head silhouette", "glowing brain", "brain waves", "wearables"] + [names[k].lower() for k in kinds],
        ["wearable tech", "neurotechnology", "brain computer interface", "health tracking", "smart devices", "biometrics",
         "neuroscience", "mind", "sleep tracking", "gadgets", "futuristic", "neon"], [glow, wave, hot], bg, tech=True,
        noun=" Background", focus_kw=["wearable tech", "neurotech", "brain waves"], short="Glowing Head with Brain and Wearable Tech")


AI_STYLES["neuro_wearables"] = "Glowing head with brain, neon waves and floating wearables"
AI["neuro_wearables"] = neuro_wearables
