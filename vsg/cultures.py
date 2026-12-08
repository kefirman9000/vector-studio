"""World cultures: Islamic geometric star pattern, Mexican papel picado bunting, Indian rangoli and
Japanese asanoha with cherry blossoms. Flat colors only, traditional public-domain motifs."""
import math

from .core import Doc, Shape, Path, polygon, rect, circle, ellipse, star, smooth_closed, smooth_open, shade, mix, regular_polygon
from .params import S, cells, count, blocked, get

STYLES = {
    "islamic": "Islamic geometric stars",
    "papel": "Papel picado bunting",
    "rangoli": "Rangoli mandala",
    "asanoha": "Asanoha and sakura",
}


def _info(style, subject, motifs, tags, colors, bg, cat=15):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["traditional", "culture", "ornament", "decorative", "ethnic"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": cat, "ss_categories": ["Religion" if style == "islamic" else "Holidays", "Backgrounds/Textures"]}


def islamic(rng, W, H, pal):
    bg, line, fill1, fill2 = rng.choice([("#0B3C49", "#E0B354", "#14596B", "#0F4A59"), ("#1B1F3B", "#D4AF37", "#2A3060", "#22274D"),
                                          ("#F5EFE0", "#0E5E6F", "#E3D5B8", "#EADFCB"), ("#3B0A2A", "#F2C14E", "#561340", "#4A1037")])
    doc = Doc(W, H, bg)
    a = S(min(W, H) / cells(7, 3, 30))
    lw = a * 0.035
    nx, ny = int(W / a) + 2, int(H / a) + 2
    for j in range(-1, ny):
        for i in range(-1, nx):
            cx, cy = (i + 0.5) * a, (j + 0.5) * a
            r = a * 0.5
            pts = []
            for k in range(16):   # 8-point star: two overlapping squares
                t = k * math.pi / 8 - math.pi / 2
                rr = r if k % 2 == 0 else r * 0.62
                pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
            doc.add("Stars", Shape(polygon(pts), fill=fill1, stroke=line, width=lw, join="miter"))
            doc.add("Stars", Shape(regular_polygon(cx, cy, r * 0.38, 8, rot=math.pi / 8), fill=fill2, stroke=line, width=lw * 0.8, join="miter"))
            doc.add("Stars", Shape(circle(cx, cy, r * 0.08), fill=line))
    return doc, _info("islamic", "Islamic Geometric Star Pattern", ["islamic pattern", "geometric stars", "arabesque", "moroccan tile", "eight point star"],
                      ["ramadan", "eid mubarak", "arabic ornament", "mosque", "oriental", "mosaic"], [line, fill1], bg)


def _flag(doc, x, y, w, h, col, bg, kind):
    """One papel picado flag with cut-out holes (even-odd compound path)."""
    p = Path()
    outline = [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h * 0.82)]
    n = 6
    for k in range(n + 1):   # scalloped bottom edge
        t = k / n
        px = x + w / 2 - w * t
        py = y + h * (0.82 + (0.12 if k % 2 else 0.0))
        outline.append((px, py))
    p.cmds.extend(polygon(outline).cmds)
    cx, cy = x, y + h * 0.42
    if kind == "flower":
        for k in range(6):
            t = k * math.tau / 6
            p.cmds.extend(ellipse(cx + math.cos(t) * w * 0.14, cy + math.sin(t) * w * 0.14, w * 0.08, w * 0.05, t).cmds)
        p.cmds.extend(circle(cx, cy, w * 0.06).cmds)
    elif kind == "diamonds":
        for u in (-0.22, 0, 0.22):
            for v in (-0.15, 0.15):
                p.cmds.extend(regular_polygon(cx + u * w, cy + v * w, w * 0.07, 4).cmds)
    else:   # heart-ish / sun
        p.cmds.extend(star(cx, cy, w * 0.2, w * 0.1, 10).cmds)
    for u in (-0.36, 0.36):
        p.cmds.extend(circle(x + u * w, y + h * 0.12, w * 0.03).cmds)
    doc.add("Flags", Shape(p, fill=col, evenodd=True))


def papel(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#FFF8E7", "#FFF1F6", "#1D1A39"])
    cols = ["#E91E63", "#FF9800", "#FFEB3B", "#4CAF50", "#03A9F4", "#9C27B0", "#F44336", "#00BCD4"]
    doc = Doc(W, H, bg)
    rows = rng.choice([1, 2, 3]) if get().copy_space == "none" else 1
    for r in range(rows):
        y0 = H * (0.05 + 0.3 * r)
        sag = H * 0.06
        n = rng.randint(7, 11)
        w = W / n * 0.86
        h = w * 1.25
        rope = lambda x: y0 + sag * math.sin(math.pi * x / W)
        doc.add("Rope", Shape(smooth_open([(x, rope(x)) for x in [W * i / 20 for i in range(21)]]), stroke="#8D6E63", width=H * 0.004))
        for k in range(n):
            x = W * (k + 0.5) / n
            _flag(doc, x, rope(x), w, h, cols[(k + r * 3) % len(cols)], bg, rng.choice(["flower", "diamonds", "sun"]))
    return doc, _info("papel", "Mexican Papel Picado Bunting", ["papel picado", "bunting flags", "fiesta", "garland", "mexican decoration"],
                      ["cinco de mayo", "day of the dead", "party", "celebration", "latin", "festival"], cols[:3], bg)


def rangoli(rng, W, H, pal):
    bg = rng.choice(["#3E1A47", "#1A2B4C", "#FFF4E0", "#5B1A18"])
    cols = ["#FF6F00", "#FFC107", "#E91E63", "#00BCD4", "#8BC34A", "#9C27B0", "#FFFFFF"]
    doc = Doc(W, H, bg)
    cs = get().copy_space
    cx = {"left": 0.72, "right": 0.28, "center": 0.78}.get(cs, 0.5) * W
    cy = H / 2
    R = S(min(W, H) * 0.42)
    rings = rng.randint(5, 7)
    from .eco import leaf
    for k in range(rings, 0, -1):
        r = R * k / rings
        n = 8 * (1 + (k > 2)) * (1 + (k > 4))
        col = cols[(k * 3) % len(cols)]
        style = k % 3
        for i in range(n):
            t = i * math.tau / n
            if style == 0:
                doc.add("Rangoli", Shape(leaf(cx + math.cos(t) * r * 0.6, cy + math.sin(t) * r * 0.6, r * 0.42, t, 0.45), fill=col))
            elif style == 1:
                doc.add("Rangoli", Shape(circle(cx + math.cos(t) * r * 0.85, cy + math.sin(t) * r * 0.85, R / rings * 0.32), fill=col))
            else:
                doc.add("Rangoli", Shape(regular_polygon(cx + math.cos(t) * r * 0.82, cy + math.sin(t) * r * 0.82, R / rings * 0.35, 4, rot=t),
                                         fill=col))
        doc.add("Rangoli", Shape(circle(cx, cy, r * 0.97), stroke=mix(col, bg, 0.3), width=R * 0.006))
    for i in range(8):   # center lotus
        t = i * math.tau / 8
        doc.add("Rangoli", Shape(leaf(cx, cy, R * 0.16, t, 0.5), fill=cols[i % 2 * 2]))
    doc.add("Rangoli", Shape(circle(cx, cy, R * 0.04), fill="#FFFFFF"))
    for _ in range(count(40, 0, 300)):   # scattered dots
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if math.hypot(x - cx, y - cy) < R * 1.08 or blocked(x, y, W, H):
            continue
        doc.add("Dots", Shape(circle(x, y, R * rng.uniform(0.006, 0.014)), fill=rng.choice(cols)))
    return doc, _info("rangoli", "Colorful Rangoli Mandala", ["rangoli", "mandala", "diwali decoration", "indian ornament", "floral circle"],
                      ["diwali", "festival of lights", "india", "hindu", "celebration", "kolam"], cols[:3], bg)


def asanoha(rng, W, H, pal):
    bg, line = rng.choice([("#1F2A44", "#C9A96E"), ("#F6EFE6", "#C0392B"), ("#FCEFF3", "#B56576"), ("#263238", "#B0BEC5")])
    doc = Doc(W, H, bg)
    s = S(min(W, H) / cells(10, 4, 40))
    lw = s * 0.025
    hgt = s * math.sqrt(3) / 2
    ny = int(H / hgt) + 2
    nx = int(W / s) + 2
    for j in range(-1, ny):
        for i in range(-1, nx):
            x0 = i * s + (s / 2 if j % 2 else 0)
            y0 = j * hgt
            for (a, b, c) in (((x0, y0), (x0 + s, y0), (x0 + s / 2, y0 + hgt)), ((x0 + s / 2, y0 + hgt), (x0 + s * 1.5, y0 + hgt), (x0 + s, y0))):
                cxx, cyy = (a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3
                doc.add("Pattern", Shape(polygon([a, b, c]), stroke=mix(line, bg, 0.35), width=lw, join="miter"))
                for p in (a, b, c):
                    doc.add("Pattern", Shape(polygon([p, (cxx, cyy)], closed=False), stroke=mix(line, bg, 0.35), width=lw, cap="butt"))
    pink = rng.choice(["#F8BBD0", "#F48FB1", "#FFCDD2", "#FFFFFF"])
    from .eco import leaf
    for _ in range(count(rng.randint(10, 18), 0, 120)):   # sakura blossoms
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if blocked(x, y, W, H):
            continue
        r = s * rng.uniform(0.35, 0.6)
        rot = rng.uniform(0, math.tau)
        for k in range(5):
            t = rot + k * math.tau / 5
            px, py = x + math.cos(t) * r * 0.5, y + math.sin(t) * r * 0.5
            doc.add("Sakura", Shape(smooth_closed([(x, y), (px + math.cos(t + 1.2) * r * 0.35, py + math.sin(t + 1.2) * r * 0.35),
                                                   (x + math.cos(t - 0.12) * r, y + math.sin(t - 0.12) * r), (x + math.cos(t) * r * 0.85, y + math.sin(t) * r * 0.85),
                                                   (x + math.cos(t + 0.12) * r, y + math.sin(t + 0.12) * r),
                                                   (px + math.cos(t - 1.2) * r * 0.35, py + math.sin(t - 1.2) * r * 0.35)], tension=0.7), fill=pink))
        doc.add("Sakura", Shape(circle(x, y, r * 0.14), fill="#F06292"))
    return doc, _info("asanoha", "Japanese Asanoha Pattern With Sakura", ["asanoha", "japanese pattern", "sakura", "cherry blossom", "hemp leaf"],
                      ["japan", "oriental", "spring", "kimono", "asian", "zen"], [line, pink], bg)


GENERATORS = {"islamic": islamic, "papel": papel, "rangoli": rangoli, "asanoha": asanoha}
