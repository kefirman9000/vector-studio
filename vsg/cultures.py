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


def _flag(doc, x, y, w, h, col, bg, kind, tilt=0.0):
    """One papel picado flag: a scalloped sheet with a folded hem and cut-out holes (even-odd compound path):
    a row of triangles under the hem, dots round the edges, corner diamonds and a central motif."""
    p = Path()
    outline = [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h * 0.84)]
    n = 8
    for k in range(n + 1):
        t = k / n
        outline.append((x + w / 2 - w * t, y + h * (0.84 + (0.1 if k % 2 else 0.0))))
    p.cmds.extend(polygon(outline).cmds)
    hem = h * 0.07
    for k in range(7):                                       # triangles under the hem
        tx = x - w * 0.42 + k * w * 0.14
        p.cmds.extend(polygon([(tx - w * 0.05, y + hem * 1.4), (tx + w * 0.05, y + hem * 1.4), (tx, y + hem * 1.4 + w * 0.07)]).cmds)
    for k in range(7):                                       # dots down both sides and along the bottom
        yy = y + h * (0.22 + 0.085 * k)
        for sx in (-1, 1):
            p.cmds.extend(circle(x + sx * w * 0.4, yy, w * 0.022).cmds)
    for k in range(9):
        p.cmds.extend(circle(x - w * 0.36 + k * w * 0.09, y + h * 0.79, w * 0.02).cmds)
    for sx in (-1, 1):                                       # corner diamonds
        dx, dy = x + sx * w * 0.28, y + h * 0.26
        p.cmds.extend(polygon([(dx, dy - w * 0.06), (dx + w * 0.04, dy), (dx, dy + w * 0.06), (dx - w * 0.04, dy)]).cmds)
        dy2 = y + h * 0.66
        p.cmds.extend(polygon([(dx, dy2 - w * 0.06), (dx + w * 0.04, dy2), (dx, dy2 + w * 0.06), (dx - w * 0.04, dy2)]).cmds)
    cx, cy = x, y + h * 0.47
    R = w * 0.22
    if kind == "flower":
        for k in range(8):
            t = k * math.tau / 8
            p.cmds.extend(ellipse(cx + math.cos(t) * R * 0.62, cy + math.sin(t) * R * 0.62, R * 0.36, R * 0.16, t).cmds)
        p.cmds.extend(circle(cx, cy, R * 0.18).cmds)
        for k in range(16):
            t = k * math.tau / 16
            p.cmds.extend(circle(cx + math.cos(t) * R * 1.12, cy + math.sin(t) * R * 1.12, w * 0.016).cmds)
    elif kind == "skull":                                    # the skull is cut out; eyes, nose and teeth stay paper
        sk = Path().M(cx - R * 0.8, cy).C(cx - R * 0.8, cy - R * 1.05, cx + R * 0.8, cy - R * 1.05, cx + R * 0.8, cy)
        sk.C(cx + R * 0.8, cy + R * 0.35, cx + R * 0.5, cy + R * 0.4, cx + R * 0.45, cy + R * 0.75).L(cx - R * 0.45, cy + R * 0.75)
        sk.C(cx - R * 0.5, cy + R * 0.4, cx - R * 0.8, cy + R * 0.35, cx - R * 0.8, cy).Z()
        p.cmds.extend(sk.cmds)
        for sx in (-1, 1):
            p.cmds.extend(ellipse(cx + sx * R * 0.33, cy - R * 0.05, R * 0.22, R * 0.25).cmds)
        p.cmds.extend(polygon([(cx, cy + R * 0.15), (cx + R * 0.1, cy + R * 0.35), (cx - R * 0.1, cy + R * 0.35)]).cmds)
        for k in range(4):
            p.cmds.extend(rect(cx - R * 0.33 + k * R * 0.18, cy + R * 0.48, R * 0.12, R * 0.2).cmds)
    elif kind == "heart":
        hp = Path().M(cx, cy + R * 0.85).C(cx - R * 1.3, cy, cx - R * 0.8, cy - R * 1.0, cx, cy - R * 0.4)
        hp.C(cx + R * 0.8, cy - R * 1.0, cx + R * 1.3, cy, cx, cy + R * 0.85).Z()
        p.cmds.extend(hp.cmds)
        p.cmds.extend(circle(cx, cy - R * 0.05, R * 0.22).cmds)     # a paper dot left inside the heart
    elif kind == "bird":
        bp = Path().M(cx - R, cy).C(cx - R * 0.4, cy - R * 0.9, cx + R * 0.5, cy - R * 0.6, cx + R * 0.6, cy - R * 0.2)
        bp.L(cx + R * 1.0, cy - R * 0.25).L(cx + R * 0.7, cy + R * 0.05).C(cx + R * 0.3, cy + R * 0.7, cx - R * 0.4, cy + R * 0.5, cx - R, cy).Z()
        p.cmds.extend(bp.cmds)
        p.cmds.extend(circle(cx + R * 0.45, cy - R * 0.25, R * 0.07).cmds)
    else:                                                    # sun
        p.cmds.extend(star(cx, cy, R * 1.05, R * 0.6, 12).cmds)
        p.cmds.extend(circle(cx, cy, R * 0.38).cmds)
    sh = Shape(p, fill=col, evenodd=True)
    hemsh = Shape(rect(x - w / 2, y - hem * 0.2, w, hem), fill=shade(col, -0.18))
    for g in (sh, hemsh):
        doc.add("Flags", Shape(g.path.rotate(tilt, x, y), g.fill, g.stroke, g.width, g.cap, g.join, g.evenodd))


def papel(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#FFF8E7", "#FFF1F6", "#1D1A39", "#FDF2E4"])
    sets = [["#E91E63", "#FF9800", "#FFEB3B", "#4CAF50", "#03A9F4", "#9C27B0", "#F44336", "#00BCD4"],
            ["#FF4F79", "#FFB22C", "#2EC4B6", "#7B2CBF", "#FF6B35", "#3A86FF"], ["#D7263D", "#F46036", "#2E294E", "#1B998B", "#C5D86D"]]
    from .core import contrast
    cols = [c for c in rng.choice(sets) if contrast(c, bg) > 1.4]
    doc = Doc(W, H, bg)
    rows = rng.choice([2, 3, 3]) if get().copy_space == "none" else 1
    motif = rng.choice(["flower", "skull", "heart", "bird", "sun", None])
    for r in range(rows):
        y0 = H * (0.03 + 0.27 * r)
        sag = H * rng.uniform(0.04, 0.08)
        n = rng.randint(7, 10)
        w = W / n * 0.88
        h = w * 1.25
        rope = lambda x, y0=y0, sag=sag: y0 + sag * math.sin(math.pi * x / W)        # noqa: E731
        for k in range(n):
            x = W * (k + 0.5) / n
            slope = math.atan(sag * math.pi / W * math.cos(math.pi * x / W))
            _flag(doc, x, rope(x), w, h, cols[(k + r * 3) % len(cols)], bg, motif or rng.choice(["flower", "skull", "heart", "bird", "sun"]),
                  tilt=slope + rng.uniform(-0.05, 0.05))
        doc.add("Rope", Shape(smooth_open([(x, rope(x)) for x in [W * i / 20 for i in range(21)]]), stroke="#8D6E63", width=H * 0.004))
    return doc, _info("papel", "Mexican Papel Picado Bunting", ["papel picado", "bunting flags", "fiesta", "garland", "mexican decoration"],
                      ["cinco de mayo", "day of the dead", "party", "celebration", "latin", "festival"], cols[:3], bg)


def rangoli(rng, W, H, pal):
    bg = rng.choice(["#3E1A47", "#1A2B4C", "#FFF4E0", "#5B1A18"])
    cols = ["#FF6F00", "#FFC107", "#E91E63", "#00BCD4", "#8BC34A", "#9C27B0", "#FFFFFF"]
    doc = Doc(W, H, bg)
    cs = get().copy_space
    cx = {"left": 0.72, "right": 0.28, "center": 0.78}.get(cs, 0.5) * W
    cy = H / 2
    R = S(min(W, H) * 0.38)
    rings = rng.randint(6, 8)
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
    for k in range(1, rings + 1):                         # white dotted outlines between the rings, like chalk dots
        r = R * (k - 0.5) / rings
        nd = int(r / R * 90) + 12
        for i in range(nd):
            t = i * math.tau / nd
            doc.add("Dots", Shape(circle(cx + math.cos(t) * r, cy + math.sin(t) * r, R * 0.006), fill="#FFFFFF"))
    if rng.random() < 0.6:                                # little oil lamps (diyas) around the design
        nl = rng.choice([8, 10, 12])
        for i in range(nl):
            t = i * math.tau / nl + math.pi / nl
            lx, ly = cx + math.cos(t) * R * 1.18, cy + math.sin(t) * R * 1.18
            ls = R * 0.07
            doc.add("Lamps", Shape(Path().M(lx - ls, ly).C(lx - ls, ly + ls * 0.9, lx + ls, ly + ls * 0.9, lx + ls, ly).Z(), fill="#C1440E"))
            doc.add("Lamps", Shape(ellipse(lx, ly, ls, ls * 0.25), fill="#8A2E06"))
            for g in range(4, 0, -1):
                doc.add("Lamps", Shape(circle(lx, ly - ls * 0.6, ls * 0.3 * g), fill=mix(bg, "#FFC107", 0.12 * (5 - g))))
            doc.add("Lamps", Shape(Path().M(lx, ly - ls * 1.3).C(lx + ls * 0.35, ly - ls * 0.6, lx + ls * 0.2, ly - ls * 0.1, lx, ly - ls * 0.1)
                                   .C(lx - ls * 0.2, ly - ls * 0.1, lx - ls * 0.35, ly - ls * 0.6, lx, ly - ls * 1.3).Z(), fill="#FFB300"))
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
