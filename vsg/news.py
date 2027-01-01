"""Tech news illustrations: the subjects this year's tech headlines need pictures for, drawn as generic vectors
(no logos, no real products): AI power grid, humanoid robot, quantum computer, AI sparkle, memory chips and wafer,
data breach, smart glasses, flat editorial people, HUD particle sphere."""
import math

from .core import (Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, arc,
                   shade, mix, luminance)
from .tech5 import _scheme, _grad, _radial, _glow, _gline, _sparkles

STYLES = {
    "ai_power": "AI power grid and data center",
    "humanoid": "Humanoid robot",
    "quantum": "Quantum computer",
    "ai_sparkle": "AI sparkle",
    "memory_chips": "Memory chips and wafer",
    "data_breach": "Data breach",
    "smart_glasses": "Smart glasses",
    "hud_sphere": "HUD particle sphere",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["technology", "tech news", "innovation", "digital", "concept"], "colors": colors,
            "bg": bg, "size_class": "large_digital", "tech": True}


def _qp(a, q, b, p=None, move=True):
    """A quadratic curve from a to b bending towards q, as a cubic (Path has only cubic curves)."""
    p = p or Path()
    if move:
        p.M(*a)
    p.C(a[0] + 2 / 3 * (q[0] - a[0]), a[1] + 2 / 3 * (q[1] - a[1]), b[0] + 2 / 3 * (q[0] - b[0]), b[1] + 2 / 3 * (q[1] - b[1]), *b)
    return p


def _poly(doc, layer, pts, fill=None, stroke=None, width=0.0, closed=True):
    doc.add(layer, Shape(polygon(pts, closed=closed), fill=fill, stroke=stroke, width=width))


# ============================================================================== AI power grid
def _pylon(doc, x, base, h, col, w):
    """A lattice transmission tower: two tapering legs, cross bracing and arms. Returns the arm tips."""
    top = base - h
    lx0, lx1 = x - h * 0.16, x + h * 0.16
    tx0, tx1 = x - h * 0.035, x + h * 0.035
    for a, b in (((lx0, base), (tx0, top)), ((lx1, base), (tx1, top))):
        _poly(doc, "Towers", [a, b], stroke=col, width=w, closed=False)
    n = 6
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n
        y0, y1 = base - h * f0, base - h * f1
        xa0, xb0 = lx0 + (tx0 - lx0) * f0, lx1 + (tx1 - lx1) * f0
        xa1, xb1 = lx0 + (tx0 - lx0) * f1, lx1 + (tx1 - lx1) * f1
        _poly(doc, "Towers", [(xa0, y0), (xb1, y1)], stroke=col, width=w * 0.6, closed=False)
        _poly(doc, "Towers", [(xb0, y0), (xa1, y1)], stroke=col, width=w * 0.6, closed=False)
        _poly(doc, "Towers", [(xa1, y1), (xb1, y1)], stroke=col, width=w * 0.6, closed=False)
    tips = []
    for k, (ay, span) in enumerate(((0.78, 0.36), (0.9, 0.28))):
        yy = base - h * ay
        _poly(doc, "Towers", [(x - h * span, yy), (x + h * span, yy)], stroke=col, width=w, closed=False)
        _poly(doc, "Towers", [(x - h * span, yy), (x, yy - h * 0.06)], stroke=col, width=w * 0.6, closed=False)
        _poly(doc, "Towers", [(x + h * span, yy), (x, yy - h * 0.06)], stroke=col, width=w * 0.6, closed=False)
        tips += [(x - h * span, yy + h * 0.03), (x + h * span, yy + h * 0.03)]
    _poly(doc, "Towers", [(tx0, top), (x, top - h * 0.05), (tx1, top)], stroke=col, width=w, closed=False)
    return tips


def ai_power(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    glow_c, hot = cols[0], cols[1]
    horizon = H * rng.uniform(0.7, 0.78)
    doc.add("Ground", Shape(rect(0, horizon, W, H - horizon), fill=shade(bg0, -0.25)))
    # the data center on the right: a long hall with rows of server lights and a chip on the roof
    dx0, dx1 = W * rng.uniform(0.58, 0.64), W * 0.95
    dtop = horizon - s * rng.uniform(0.22, 0.28)
    _radial(doc, W, H, (dx0 + dx1) / 2, dtop - s * 0.08, mix(bg0, glow_c, 0.3), bg0, sq=0.7)   # the hall lights the sky
    doc.add("Datacenter", Shape(rect(dx0, dtop, dx1 - dx0, horizon - dtop), fill=mix(bg0, glow_c, 0.14),
                                stroke=mix(bg0, glow_c, 0.55), width=s * 0.003))
    for k in range(1, 4):                                      # bays
        xx = dx0 + (dx1 - dx0) * k / 4
        doc.add("Datacenter", Shape(rect(xx - s * 0.001, dtop, s * 0.002, horizon - dtop), fill=mix(bg0, glow_c, 0.35)))
    doc.add("Datacenter", Shape(rect(dx0, dtop, dx1 - dx0, s * 0.012), fill=mix(bg0, glow_c, 0.35)))
    rows, colsn = 4, int((dx1 - dx0) / (s * 0.035))
    for r_ in range(rows):
        for c_ in range(colsn):
            if rng.random() < 0.85:
                x = dx0 + (c_ + 0.5) * (dx1 - dx0) / colsn
                y = dtop + (horizon - dtop) * (0.22 + 0.18 * r_)
                doc.add("Lights", Shape(rect(x - s * 0.008, y, s * 0.016, s * 0.006),
                                        fill=mix(glow_c, "#FFFFFF", 0.3) if rng.random() < 0.8 else hot))
    # a chip with a bolt above the hall
    bx, by, br = (dx0 + dx1) / 2, dtop - s * 0.13, s * 0.07
    doc.add("Bolt", Shape(rounded_rect(bx - br, by - br, 2 * br, 2 * br, br * 0.2), fill=mix(bg0, glow_c, 0.25), stroke=glow_c, width=s * 0.004))
    for i in range(5):
        for side in (-1, 1):
            p = -br * 0.7 + i * br * 0.35
            _poly(doc, "Bolt", [(bx + side * br, by + p), (bx + side * br * 1.3, by + p)], stroke=glow_c, width=s * 0.003, closed=False)
            _poly(doc, "Bolt", [(bx + p, by + side * br), (bx + p, by + side * br * 1.3)], stroke=glow_c, width=s * 0.003, closed=False)
    bolt = [(0.15, -0.75), (-0.4, 0.08), (-0.02, 0.08), (-0.18, 0.75), (0.42, -0.12), (0.04, -0.12)]
    _poly(doc, "Bolt", [(bx + px * br, by + py * br) for px, py in bolt], fill=hot)
    # pylons marching in from the left, getting nearer and taller
    n = rng.randint(3, 4)
    tips_prev = None
    lc = mix(bg0, glow_c, 0.55)
    for i in range(n):
        f = i / max(1, n - 1)
        x = W * (0.07 + 0.42 * f)
        h = s * (0.2 + 0.22 * (1 - abs(f - 0.6)))
        tips = _pylon(doc, x, horizon + s * 0.01, h, mix(bg0, glow_c, 0.45), s * 0.0035)
        if tips_prev:
            for a, b in zip(tips_prev, tips):
                mx, my = (a[0] + b[0]) / 2, max(a[1], b[1]) + s * 0.04
                p = _qp(a, (mx, my), b)
                doc.add("Lines", Shape(p, stroke=mix(bg0, hot, 0.3), width=s * 0.008))
                doc.add("Lines", Shape(p, stroke=hot, width=s * 0.0022))
        tips_prev = tips
    # the last pylon feeds the data center
    for a in tips_prev[1::2]:
        b = (dx0, dtop + s * 0.03)
        p = _qp(a, ((a[0] + b[0]) / 2, max(a[1], b[1]) + s * 0.05), b)
        doc.add("Lines", Shape(p, stroke=mix(bg0, hot, 0.3), width=s * 0.008))
        doc.add("Lines", Shape(p, stroke=hot, width=s * 0.0022))
    if rng.random() < 0.6:                                     # cooling towers of a power plant far back
        for k in range(2):
            cx, base, tw = W * (0.04 + 0.09 * k), horizon, s * 0.06
            th = s * 0.15
            pts = [(cx - tw, base), (cx - tw * 0.62, base - th * 0.6), (cx - tw * 0.7, base - th), (cx + tw * 0.7, base - th),
                   (cx + tw * 0.62, base - th * 0.6), (cx + tw, base)]
            doc.add("Plant", Shape(smooth_closed(pts, 0.4), fill=mix(bg0, glow_c, 0.18)))
            for j in range(5):
                doc.add("Plant", Shape(circle(cx + (j - 2) * tw * 0.25, base - th - tw * (0.3 + 0.25 * (j % 2)), tw * 0.45),
                                       fill=mix(bg0, "#FFFFFF", 0.06)))
    _sparkles(doc, rng, W, H * 0.6, cols, bg0, 40)
    return doc, _info("ai_power", "AI Data Center Powered by the Electric Grid, Energy Demand Concept",
                      ["power lines", "transmission towers", "data center", "lightning bolt", "ai chip"],
                      ["ai power", "electricity", "energy demand", "power grid", "data center", "artificial intelligence",
                       "infrastructure", "utilities", "server", "energy"], [glow_c, hot], bg0)


# ============================================================================== humanoid robot
def humanoid(rng, W, H, pal):
    s = min(W, H)
    dark = rng.random() < 0.55
    if dark:
        bg0, bg1, cols = _scheme(rng, pal)
        body, joint, visor = "#E8ECF2", "#3A4252", "#0B1020"
        eye = cols[0]
    else:
        bg0, bg1 = rng.choice([("#EEF3FA", "#DCE6F5"), ("#F6F1EA", "#EADFCF"), ("#EEF7F3", "#D7EDE3")])
        cols = [rng.choice(["#2F80ED", "#00B3A4", "#FF6B3D", "#7B61FF"])]
        body, joint, visor = "#FFFFFF", "#2A3140", "#121826"
        eye = cols[0]
    doc = Doc(W, H, bg0)
    _radial(doc, W, H, W * 0.5, H * 0.45, bg1, bg0, sq=0.9)
    u = H * rng.uniform(0.0086, 0.0092)                     # about 100 units tall: fits the frame with room
    cx = W * 0.5
    feet = H * 0.92
    acc = eye
    shadow = mix(bg0, "#000000", 0.25)
    doc.add("Shadow", Shape(ellipse(cx, feet + u * 1.5, u * 13, u * 2.2), fill=shadow))
    if dark:
        for k in range(3):
            doc.add("Rings", Shape(circle(cx, H * 0.42, s * (0.22 + 0.07 * k)), stroke=mix(bg0, acc, 0.35 - 0.08 * k), width=s * 0.002))

    def seg(x0, y0, x1, y1, wd, col=body):
        ang = math.atan2(y1 - y0, x1 - x0)
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -math.sin(ang) * wd / 2, math.cos(ang) * wd / 2
        pts = [(x0 + nx, y0 + ny), (x1 + nx * 0.85, y1 + ny * 0.85), (x1 - nx * 0.85, y1 - ny * 0.85), (x0 - nx, y0 - ny)]
        doc.add("Body", Shape(smooth_closed(pts, 0.25), fill=col))
        doc.add("Body", Shape(circle(x1, y1, wd * 0.42), fill=joint))
        return L

    hip_y = feet - u * 40
    pose = rng.choice(["stand", "wave", "walk"])
    # legs
    for side in (-1, 1):
        hx = cx + side * u * 4.5
        stride = (u * 5 * side) if pose == "walk" else 0
        kx, ky = hx + stride * 0.5, hip_y + u * 19
        fx, fy = hx + stride, feet - u * 2
        seg(hx, hip_y, kx, ky, u * 6.4)
        seg(kx, ky, fx, fy, u * 5.6)
        doc.add("Body", Shape(rounded_rect(fx - u * 3.6, fy - u * 1.2, u * 8.4, u * 3.4, u * 1.4), fill=joint))
    # pelvis and torso
    doc.add("Body", Shape(rounded_rect(cx - u * 7.5, hip_y - u * 5, u * 15, u * 8, u * 3), fill=joint))
    ty0, ty1 = hip_y - u * 31, hip_y - u * 4
    torso = [(cx - u * 11, ty0), (cx + u * 11, ty0), (cx + u * 8, ty1), (cx - u * 8, ty1)]
    doc.add("Body", Shape(smooth_closed(torso, 0.3), fill=body))
    doc.add("Body", Shape(rounded_rect(cx - u * 6.5, ty0 + u * 5, u * 13, u * 9, u * 3), fill=mix(body, joint, 0.12)))
    doc.add("Glow", Shape(circle(cx, ty0 + u * 9.5, u * 3.4), fill=mix(acc, bg0 if dark else "#FFFFFF", 0.45)))
    doc.add("Glow", Shape(circle(cx, ty0 + u * 9.5, u * 2.1), fill=acc))
    for k in range(3):
        doc.add("Body", Shape(rect(cx - u * 5, ty0 + u * (17 + 2.6 * k), u * 10, u * 1.1), fill=mix(body, joint, 0.2)))
    # arms
    for side in (-1, 1):
        sx, sy = cx + side * u * 12.5, ty0 + u * 3
        doc.add("Body", Shape(circle(sx, sy, u * 4.4), fill=joint))
        if pose == "wave" and side == 1:
            ex, ey = sx + u * 9, sy - u * 9
            hx_, hy_ = ex + u * 3, ey - u * 14
        else:
            swing = (u * 4 * -side) if pose == "walk" else 0
            ex, ey = sx + side * u * 3 + swing * 0.4, sy + u * 15
            hx_, hy_ = sx + side * u * 4 + swing, sy + u * 29
        seg(sx, sy, ex, ey, u * 5.4)
        seg(ex, ey, hx_, hy_, u * 4.8)
        doc.add("Body", Shape(rounded_rect(hx_ - u * 2.6, hy_ - u * 1, u * 5.2, u * 6, u * 2.2), fill=joint))
    # neck and head with a visor
    doc.add("Body", Shape(rect(cx - u * 2.5, ty0 - u * 4, u * 5, u * 5), fill=joint))
    hy0 = ty0 - u * 19
    doc.add("Head", Shape(rounded_rect(cx - u * 8, hy0, u * 16, u * 15.5, u * 6.5), fill=body))
    doc.add("Head", Shape(rounded_rect(cx - u * 6.6, hy0 + u * 3.6, u * 13.2, u * 6.6, u * 3.3), fill=visor))
    style = rng.choice(["bar", "dots"])
    if style == "bar":
        doc.add("Eyes", Shape(rounded_rect(cx - u * 4.6, hy0 + u * 6, u * 9.2, u * 1.6, u * 0.8), fill=acc))
    else:
        for side in (-1, 1):
            doc.add("Eyes", Shape(circle(cx + side * u * 2.8, hy0 + u * 6.9, u * 1.3), fill=acc))
    for side in (-1, 1):
        doc.add("Head", Shape(rounded_rect(cx + side * u * 8 - u * 1.2, hy0 + u * 5, u * 2.4, u * 5.5, u * 1), fill=joint))
    return doc, _info("humanoid", "Humanoid Robot Standing, Robotics and Automation Concept",
                      ["humanoid robot", "android", "robot", "visor", "mechanical joints"],
                      ["robotics", "automation", "humanoid", "ai robot", "future of work", "artificial intelligence",
                       "machine", "android", "engineering", "industry"], [acc, body], bg0)


# ============================================================================== quantum computer
def quantum(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    gold = rng.choice(["#D9A441", "#E0B252", "#C98F3A", "#D6B46A"])
    copper = rng.choice(["#C8743B", "#B86A3A", "#D08A4B"])
    glow_c = cols[0]
    cx = W * 0.5
    top = H * 0.08
    plates = rng.randint(4, 5)
    widths = [s * w for w in (0.36, 0.31, 0.26, 0.2, 0.15)][:plates]
    gap = H * 0.78 / plates
    _radial(doc, W, H, cx, H * 0.84, mix(bg0, glow_c, 0.38), bg0, sq=0.8)       # the chip lights the room from below
    # the hanging rods and cables between plates, drawn first so plates sit on them
    for i in range(plates - 1):
        y0 = top + gap * i + s * 0.03
        y1 = top + gap * (i + 1)
        w0, w1 = widths[i], widths[i + 1]
        for k in range(-3, 4):
            x0 = cx + k * w0 * 0.13
            x1 = cx + k * w1 * 0.13
            doc.add("Cables", Shape(polygon([(x0, y0), (x1, y1)], closed=False), stroke=shade(gold, -0.25), width=s * 0.004))
        for k in range(rng.randint(4, 7)):                     # coiled coax loops
            side = rng.choice((-1, 1))
            xa = cx + side * w0 * rng.uniform(0.15, 0.45)
            xb = cx + side * w1 * rng.uniform(0.1, 0.4)
            bulge = side * s * rng.uniform(0.02, 0.06)
            p = Path()
            p.M(xa, y0).C(xa + bulge, y0 + (y1 - y0) * 0.35, xb + bulge, y0 + (y1 - y0) * 0.7, xb, y1)
            doc.add("Cables", Shape(p, stroke=copper, width=s * 0.0035))
            doc.add("Cables", Shape(p, stroke=mix(copper, "#FFFFFF", 0.35), width=s * 0.001))
    # the plates: gold discs seen slightly from above, with a lit rim
    for i, w in enumerate(widths):
        y = top + gap * i
        hgt = s * 0.03
        ry = w * 0.16
        doc.add("Plates", Shape(rect(cx - w, y, 2 * w, hgt), fill=shade(gold, -0.2)))
        doc.add("Plates", Shape(ellipse(cx, y + hgt, w, ry), fill=shade(gold, -0.2)))
        for k in range(6):
            f = k / 6
            doc.add("Plates", Shape(rect(cx - w + 2 * w * f, y, 2 * w / 6 + 1, hgt), fill=mix(shade(gold, -0.25), mix(gold, "#FFFFFF", 0.3),
                                                                                      math.sin(math.pi * (f + 0.08)) ** 2)))
        doc.add("Plates", Shape(ellipse(cx, y, w, ry), fill=mix(gold, "#FFFFFF", 0.15)))
        doc.add("Plates", Shape(ellipse(cx, y, w * 0.82, ry * 0.82), fill=gold))
    # the quantum chip at the bottom
    cy_ = top + gap * (plates - 1) + s * 0.12
    cw = widths[-1] * 0.55
    doc.add("Chip", Shape(rect(cx - s * 0.006, cy_ - s * 0.09, s * 0.012, s * 0.09), fill=shade(gold, -0.2)))
    doc.add("Chip", Shape(rounded_rect(cx - cw, cy_, 2 * cw, cw * 0.6, cw * 0.1), fill=mix(bg0, glow_c, 0.3), stroke=glow_c, width=s * 0.003))
    for k in range(5):
        doc.add("Chip", Shape(circle(cx - cw * 0.6 + k * cw * 0.3, cy_ + cw * 0.3, cw * 0.07), fill=mix(glow_c, "#FFFFFF", 0.5)))
    # qubit orbits on the side
    for side in (-1, 1):
        ox, oy, orr = cx + side * s * 0.36, H * rng.uniform(0.3, 0.6), s * 0.06
        if 0 < ox < W:
            doc.add("Qubits", Shape(ellipse(ox, oy, orr, orr * 0.35), stroke=mix(bg0, glow_c, 0.6), width=s * 0.002))
            doc.add("Qubits", Shape(ellipse(ox, oy, orr * 0.35, orr), stroke=mix(bg0, glow_c, 0.6), width=s * 0.002))
            doc.add("Qubits", Shape(circle(ox, oy, orr * 0.14), fill=glow_c))
    _sparkles(doc, rng, W, H, cols, bg0, 50)
    return doc, _info("quantum", "Quantum Computer with Golden Cooling Chandelier and Quantum Chip",
                      ["quantum computer", "dilution refrigerator", "gold plates", "coaxial cables", "qubit"],
                      ["quantum computing", "qubit", "physics", "supercomputer", "science", "research", "future technology",
                       "computation", "cryogenic", "breakthrough"], [gold, glow_c], bg0)


# ============================================================================== AI sparkle
def _sparkle(cx, cy, r, pinch=0.18):
    """The four-pointed 'AI' sparkle: concave sides curving into sharp tips."""
    p = Path()
    tips = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    p.M(*tips[0])
    for i in range(4):
        a, b = tips[i], tips[(i + 1) % 4]
        q = (cx + (a[0] + b[0] - 2 * cx) * pinch, cy + (a[1] + b[1] - 2 * cy) * pinch)
        _qp(a, q, b, p, move=False)
    p.Z()
    return p


def ai_sparkle(rng, W, H, pal):
    s = min(W, H)
    dark = rng.random() < 0.6
    sets = [["#7C3AED", "#EC4899", "#3B82F6"], ["#6366F1", "#22D3EE", "#A855F7"], ["#F97316", "#EC4899", "#8B5CF6"],
            ["#2563EB", "#06B6D4", "#10B981"], ["#9333EA", "#F43F5E", "#FB923C"]]
    c0, c1, c2 = rng.choice(sets)
    bg0 = "#0B0A1A" if dark else "#F7F5FF"
    doc = Doc(W, H, bg0)
    # a soft colour wash from one side to the other, and one glow behind the sparkle (blended into the wash there)
    cx, cy = W * rng.choice([0.5, 0.5, 0.68]), H * 0.5
    k = 0.5 if dark else 0.3
    _radial(doc, W, H, cx, cy, mix(bg0, c1, k), mix(bg0, c0, k * 0.45), n=44, sq=0.85)   # one glow filling the frame
    R = s * rng.uniform(0.2, 0.26)
    ink = "#FFFFFF" if dark else mix(c0, "#1E1B4B", 0.3)
    # the big sparkle: layered so its colour runs from one corner to the other
    for k in range(9, 0, -1):
        f = k / 9
        col = mix(mix(c0, c1, 1 - f), "#FFFFFF", 0.0 if k > 2 else 0.35)
        doc.add("Sparkle", Shape(_sparkle(cx + R * 0.04 * (f - 0.5), cy - R * 0.04 * (f - 0.5), R * (0.55 + 0.45 * f)), fill=col))
    doc.add("Sparkle", Shape(_sparkle(cx, cy, R * 0.32), fill=mix(c1, "#FFFFFF", 0.7)))
    for (dx, dy, f) in ((0.95, -0.7, 0.38), (1.15, 0.35, 0.22), (-0.9, 0.75, 0.2)):
        x, y = cx + R * dx, cy + R * dy
        if 0 < x < W:
            doc.add("Small", Shape(_sparkle(x, y, R * f), fill=mix(c2, "#FFFFFF", 0.15)))
    for _ in range(rng.randint(14, 24)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if math.hypot(x - cx, y - cy) > R * 1.4:
            doc.add("Dust", Shape(_sparkle(x, y, s * rng.uniform(0.006, 0.016)), fill=mix(ink, bg0, rng.uniform(0.2, 0.6))))
    return doc, _info("ai_sparkle", "AI Sparkle Icon on Soft Gradient Glow, Generative AI Concept",
                      ["sparkle", "four pointed star", "gradient glow", "ai icon"],
                      ["generative ai", "ai assistant", "magic", "artificial intelligence", "sparkle icon", "chatbot",
                       "smart features", "innovation", "gradient", "modern"], [c0, c1, c2], bg0)


# ============================================================================== memory chips and wafer
def memory_chips(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    glow_c = cols[0]
    # a silicon wafer: a disc of chip dies, lit across the middle
    wx, wy, wr = W * rng.uniform(0.62, 0.7), H * 0.45, s * rng.uniform(0.3, 0.36)
    _glow(doc, wx, wy, wr * 1.5, wr * 1.5, glow_c, bg0, strength=0.45)
    doc.add("Wafer", Shape(circle(wx, wy, wr), fill=mix("#9AA6B8", bg0, 0.55)))
    die = wr / rng.choice([7, 8, 9])
    n = int(wr / die) + 1
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = wx + i * die, wy + j * die
            if math.hypot(max(abs(x - wx), abs(x + die - wx)), max(abs(y - wy), abs(y + die - wy))) < wr * 0.98:
                d = math.hypot(x + die / 2 - (wx - wr * 0.3), y + die / 2 - (wy - wr * 0.3)) / (2 * wr)
                c = mix(mix(glow_c, "#FFFFFF", 0.35), mix("#5B6B85", bg0, 0.3), min(1.0, d * 1.2))
                doc.add("Dies", Shape(rect(x + die * 0.06, y + die * 0.06, die * 0.88, die * 0.88), fill=c))
    doc.add("Wafer", Shape(circle(wx, wy, wr), stroke=mix("#DDE3EE", bg0, 0.2), width=s * 0.004))
    # memory sticks in front, slightly fanned
    pcb = rng.choice(["#0F5C3A", "#123A6B", "#1D1D24"])
    gold = "#D9A441"
    for k in range(rng.randint(2, 3)):
        mw, mh = s * 0.62, s * 0.16
        x0, y0 = W * 0.08 + k * s * 0.05, H * 0.56 + k * s * 0.09
        doc.add("Sticks", Shape(rounded_rect(x0 + s * 0.01, y0 + s * 0.012, mw, mh, s * 0.008), fill=shade(bg0, -0.3)))
        doc.add("Sticks", Shape(rounded_rect(x0, y0, mw, mh, s * 0.008), fill=pcb))
        for c_ in range(8):
            doc.add("Sticks", Shape(rect(x0 + mw * (0.04 + 0.12 * c_), y0 + mh * 0.14, mw * 0.1, mh * 0.5), fill="#15161B"))
            doc.add("Sticks", Shape(rect(x0 + mw * (0.04 + 0.12 * c_), y0 + mh * 0.14, mw * 0.1, mh * 0.06), fill="#2A2C35"))
        for p_ in range(40):
            doc.add("Sticks", Shape(rect(x0 + mw * (0.03 + 0.0235 * p_), y0 + mh * 0.78, mw * 0.014, mh * 0.18), fill=gold))
        doc.add("Sticks", Shape(rect(x0 + mw * 0.47, y0 + mh * 0.76, mw * 0.02, mh * 0.24), fill=bg0))
    if rng.random() < 0.65:                                    # rising price arrow: the memory squeeze
        hot = rng.choice(["#FF4D5E", "#FFB020", cols[1]])
        pts = [(W * 0.08, H * 0.42), (W * 0.2, H * 0.34), (W * 0.27, H * 0.38), (W * 0.42, H * 0.18)]
        _gline(doc, pts, hot, bg0, s * 0.008, layer="Arrow")
        ax, ay = pts[-1]
        _poly(doc, "Arrow", [(ax + s * 0.02, ay - s * 0.025), (ax - s * 0.045, ay - s * 0.005), (ax - s * 0.01, ay + s * 0.05)], fill=hot)
    _sparkles(doc, rng, W, H, cols, bg0, 30)
    return doc, _info("memory_chips", "Computer Memory Modules and Silicon Wafer, Semiconductor Industry Concept",
                      ["ram stick", "memory module", "silicon wafer", "chip dies", "price arrow"],
                      ["memory", "ram", "semiconductor", "chips", "dram", "chip shortage", "hardware", "manufacturing",
                       "computer parts", "supply chain"], [glow_c, pcb], bg0)


# ============================================================================== data breach
def data_breach(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#0B0F1A", "#120A12", "#0A1418"])
    red = rng.choice(["#FF3B4E", "#FF5A3C", "#F43F5E"])
    cyan = rng.choice(["#38BDF8", "#22D3EE", "#A78BFA"])
    doc = Doc(W, H, bg0)
    cx, cy, L = W * 0.36, H * 0.6, s * 0.17
    _glow(doc, cx, cy, L * 3.2, L * 3.0, red, bg0, n=30, strength=0.55)
    # an open padlock: the shackle lifted and turned out
    p = Path()
    sw = L * 0.22
    p.M(cx - L * 0.55, cy - L * 0.3)
    p.L(cx - L * 0.55, cy - L * 1.05)
    arc(cx, cy - L * 1.05, L * 0.55, math.pi, 2 * math.pi, path=p, move=False)
    p.L(cx + L * 0.55, cy - L * 1.35)
    doc.add("Lock", Shape(p, stroke="#C9D2E3", width=sw, cap="butt"))
    doc.add("Lock", Shape(rounded_rect(cx - L * 0.95, cy - L * 0.35, L * 1.9, L * 1.45, L * 0.22), fill=red))
    doc.add("Lock", Shape(rounded_rect(cx - L * 0.95, cy - L * 0.35, L * 1.9, L * 0.25, L * 0.12), fill=mix(red, "#FFFFFF", 0.25)))
    doc.add("Lock", Shape(circle(cx, cy + L * 0.25, L * 0.17), fill=shade(red, -0.55)))
    doc.add("Lock", Shape(rect(cx - L * 0.06, cy + L * 0.25, L * 0.12, L * 0.38), fill=shade(red, -0.55)))
    # records escaping: cards, envelopes and user icons flying out to the right, smaller as they go
    for k in range(rng.randint(16, 24)):
        f = rng.random()
        x = cx + L * 0.9 + f * (W * 0.95 - cx - L * 0.9)
        y = cy - L * 0.4 - f * H * rng.uniform(0.05, 0.45) + rng.uniform(-1, 1) * L * 0.6
        sz = L * (0.42 - 0.24 * f)
        col = mix(cyan, bg0, 0.15 + 0.5 * f)
        kind = rng.choice(["card", "card", "mail", "user"])
        if kind == "card":
            doc.add("Records", Shape(rounded_rect(x - sz, y - sz * 0.6, sz * 2, sz * 1.2, sz * 0.15), stroke=col, width=s * 0.003))
            doc.add("Records", Shape(circle(x - sz * 0.55, y - sz * 0.05, sz * 0.22), fill=col))
            for j in range(3):
                doc.add("Records", Shape(rect(x - sz * 0.15, y - sz * 0.3 + j * sz * 0.25, sz * (0.9 - 0.25 * j), sz * 0.08), fill=col))
        elif kind == "mail":
            doc.add("Records", Shape(rounded_rect(x - sz, y - sz * 0.65, sz * 2, sz * 1.3, sz * 0.1), stroke=col, width=s * 0.003))
            _poly(doc, "Records", [(x - sz, y - sz * 0.6), (x, y + sz * 0.1), (x + sz, y - sz * 0.6)], stroke=col, width=s * 0.003, closed=False)
        else:
            doc.add("Records", Shape(circle(x, y - sz * 0.35, sz * 0.35), fill=col))
            doc.add("Records", Shape(ellipse(x, y + sz * 0.55, sz * 0.7, sz * 0.5), fill=col))
        if rng.random() < 0.5:
            _poly(doc, "Trails", [(x - sz * 1.3, y), (x - sz * 4, y + sz * 0.8)], stroke=mix(bg0, cyan, 0.25), width=s * 0.002, closed=False)
    # binary streaming out of the lock
    for k in range(40):
        x = cx + L * rng.uniform(0.8, 3.5)
        y = cy + L * rng.uniform(-1.6, 1.0)
        doc.add("Bits", Shape(rect(x, y, s * 0.006, s * 0.006 * rng.choice([1, 2.2])), fill=mix(bg0, cyan, rng.uniform(0.3, 0.7))))
    # warning triangle
    tx, ty, tr = W * 0.12, H * 0.2, s * 0.06
    _poly(doc, "Warning", [(tx, ty - tr), (tx + tr * 1.1, ty + tr * 0.8), (tx - tr * 1.1, ty + tr * 0.8)], fill=mix(bg0, "#FFC02E", 0.9))
    doc.add("Warning", Shape(rect(tx - tr * 0.08, ty - tr * 0.45, tr * 0.16, tr * 0.75), fill=bg0))
    doc.add("Warning", Shape(circle(tx, ty + tr * 0.5, tr * 0.1), fill=bg0))
    return doc, _info("data_breach", "Data Breach with Open Padlock and Leaking Personal Records, Cybersecurity Concept",
                      ["open padlock", "user records", "envelopes", "binary data", "warning sign"],
                      ["data breach", "data leak", "hacked", "privacy", "personal data", "cybersecurity", "cyber attack",
                       "identity theft", "security breach", "stolen data"], [red, cyan], bg0)


# ============================================================================== smart glasses
def smart_glasses(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    doc = Doc(W, H, bg0)
    hud = cols[0]
    frame_c = rng.choice(["#0E0F14", "#2B2D35", "#D9DDE5"])
    cx, cy = W * 0.5, H * 0.5
    lw, lh = s * 0.25, s * 0.18
    gap = s * 0.05
    _glow(doc, cx, cy, lw * 2.6, lh * 2.8, hud, bg0, n=30, strength=0.4)
    for side in (-1, 1):
        lx = cx + side * (gap / 2 + lw / 2)
        doc.add("Lenses", Shape(rounded_rect(lx - lw / 2, cy - lh / 2, lw, lh, lh * 0.32), fill=mix(bg0, hud, 0.14)))
        # HUD inside the lens
        if side == 1:
            for k, rr in enumerate((0.32, 0.22)):
                doc.add("HUD", Shape(arc(lx, cy, lh * rr, -2.4 + k, 1.2 + k), stroke=hud, width=s * 0.003))
            doc.add("HUD", Shape(circle(lx, cy, lh * 0.06), fill=hud))
            for j in range(3):
                doc.add("HUD", Shape(rect(lx + lw * 0.18, cy - lh * 0.22 + j * lh * 0.14, lw * (0.18 - 0.04 * j), lh * 0.05), fill=mix(hud, bg0, 0.2)))
        else:
            for j in range(4):
                bh = lh * rng.uniform(0.12, 0.38)
                doc.add("HUD", Shape(rect(lx - lw * 0.28 + j * lw * 0.12, cy + lh * 0.25 - bh, lw * 0.07, bh), fill=hud))
            doc.add("HUD", Shape(rounded_rect(lx - lw * 0.3, cy - lh * 0.3, lw * 0.42, lh * 0.16, lh * 0.05), stroke=hud, width=s * 0.0025))
        doc.add("Frame", Shape(rounded_rect(lx - lw / 2, cy - lh / 2, lw, lh, lh * 0.32), stroke=frame_c, width=s * 0.022))
        doc.add("Frame", Shape(rect(lx - lw * 0.38, cy - lh * 0.42, lw * 0.16, lh * 0.04), fill=mix(bg0, "#FFFFFF", 0.35)))
    br = _qp((cx - gap / 2 - s * 0.005, cy - lh * 0.2), (cx, cy - lh * 0.38), (cx + gap / 2 + s * 0.005, cy - lh * 0.2))
    doc.add("Frame", Shape(br, stroke=frame_c, width=s * 0.018))
    for side in (-1, 1):                                       # temples: going back from the hinges, a little down
        x0 = cx + side * (gap / 2 + lw)
        doc.add("Frame", Shape(rounded_rect(x0 - s * 0.012 if side > 0 else x0 - s * 0.006, cy - lh * 0.36, s * 0.018, lh * 0.18, s * 0.005),
                               fill=frame_c))
        _poly(doc, "Frame", [(x0 + side * s * 0.004, cy - lh * 0.3), (x0 + side * s * 0.08, cy - lh * 0.27),
                             (x0 + side * s * 0.11, cy - lh * 0.12)], stroke=frame_c, width=s * 0.014, closed=False)
    doc.add("Frame", Shape(circle(cx + gap / 2 + lw - s * 0.02, cy - lh * 0.38, s * 0.008), fill=cols[1]))   # camera dot
    for side in (-1, 1):                                       # notification cards floating beside
        px, py = cx + side * s * 0.62, cy - s * 0.14 * side
        if 0 < px < W:
            doc.add("Cards", Shape(rounded_rect(px - s * 0.09, py - s * 0.045, s * 0.18, s * 0.09, s * 0.02), fill=mix(bg0, hud, 0.18),
                                   stroke=mix(bg0, hud, 0.6), width=s * 0.002))
            doc.add("Cards", Shape(circle(px - s * 0.055, py, s * 0.017), fill=hud))
            doc.add("Cards", Shape(rect(px - s * 0.025, py - s * 0.016, s * 0.09, s * 0.01), fill=mix(hud, "#FFFFFF", 0.4)))
            doc.add("Cards", Shape(rect(px - s * 0.025, py + s * 0.006, s * 0.06, s * 0.008), fill=mix(hud, bg0, 0.4)))
    _sparkles(doc, rng, W, H, cols, bg0, 40)
    return doc, _info("smart_glasses", "Smart Glasses with Augmented Reality Display, AI Wearable Concept",
                      ["smart glasses", "ar display", "hud", "wearable", "notifications"],
                      ["augmented reality", "ar glasses", "wearable tech", "ai wearable", "mixed reality", "gadget",
                       "future", "display", "eyewear", "innovation"], [hud, frame_c], bg0)


# ============================================================================== flat editorial people
# poses: joint positions in units of 1/100 of the person's height, x towards the way they face (d), y up (negative)
_POSES = {
    "stand":   dict(arms=[((-11, -62), (-12, -47)), ((11, -62), (12, -47))], legs=[((-4.5, -24), (-5, -3)), ((4.5, -24), (5, -3))]),
    "point":   dict(arms=[((-13, -62), (-8, -51)), ((19, -83), (32, -92))], legs=[((-4.5, -24), (-6, -3)), ((5, -24), (7, -3))]),
    "wave":    dict(arms=[((-11, -62), (-12, -47)), ((15, -83), (18, -101))], legs=[((-4.5, -24), (-5, -3)), ((4.5, -24), (5, -3))]),
    "walk":    dict(arms=[((5, -63), (11, -50)), ((-6, -63), (-4, -49))], legs=[((-3, -25), (-10, -5)), ((7, -26), (11, -3))]),
    "phone":   dict(arms=[((-11, -62), (-12, -47)), ((8, -60), (6, -71))], legs=[((-4.5, -24), (-5, -3)), ((4.5, -24), (6, -3))],
                    prop="phone"),
    "present": dict(arms=[((-11, -62), (-12, -47)), ((17, -70), (29, -69))], legs=[((-4.5, -24), (-6, -3)), ((5, -24), (6, -3))],
                    prop="tablet"),
    "sit":     dict(arms=[((5, -50), (16, -47)), ((8, -50), (19, -47))], legs=[((15, -38), (15, -3)), ((18, -38), (18, -3))],
                    sit=True),
}
_HAIR = ["short", "short", "long", "bun", "curly", "ponytail", "bald", "side"]


def person(doc, rng, x, foot, h, look=None, pose="stand", d=1, layer="People", style="flat", ink="#1E1E24", bg="#FFFFFF"):
    """A faceless flat-style person with a real skeleton: elbows, knees, hands and shoes, clothes in flat colours.
    look: dict(skin, hair, hair_style, top, top2, bottom, shoes, skirt, sleeves). d: 1 faces right, -1 left."""
    u = h / 100
    L = look or {}
    acc = []

    def add(sh):
        acc.append(sh)
    big = style == "memphis"                                   # tiny head, long chunky limbs, big hands and feet
    hk, lk, hand = (0.5, 2.15, 2.1) if big else (1.0, 1.0, 1.0)
    skin, hair, hstyle = L.get("skin", "#E0AC69"), L.get("hair", "#2C2C34"), L.get("hair_style", "short")
    top, top2, bottom = L.get("top", "#4A90E2"), L.get("top2"), L.get("bottom", "#22223B")
    shoes, skirt, sleeves = L.get("shoes", "#1E1E24"), L.get("skirt", False), L.get("sleeves", True)
    P = _POSES[pose]
    sit = P.get("sit", False)
    dy = 10 if sit else 0                                      # a seated body sits lower
    hip, sh, neck, head = (0, -48 + dy), (0, -78 + dy), (0, -82 + dy), (0, -89.5 + dy)

    def at(px, py, use_d=True):
        return x + (d if use_d else 1) * px * u, foot + py * u

    def limb(a, b, c, w0, w1, col):
        if big:                                               # one smooth, bendy limb
            add(Shape(smooth_open([at(*a), at(*b), at(*c)]), stroke=col, width=w0 * u * lk, cap="round"))
            return
        add(Shape(polygon([at(*a), at(*b)], closed=False), stroke=col, width=w0 * u, cap="round"))
        add(Shape(polygon([at(*b), at(*c)], closed=False), stroke=col, width=w1 * u, cap="round"))

    (bk_e, bk_w), (fr_e, fr_w) = P["arms"]
    (bk_k, bk_a), (fr_k, fr_a) = P["legs"]
    hx = 4.2
    # long hair falls behind the shoulders
    if hstyle in ("long", "ponytail"):
        hx0, hy0 = at(*head)
        if hstyle == "long":
            add(Shape(rounded_rect(hx0 - 7.2 * u, hy0 - 3 * u, 14.4 * u, 16 * u, 6 * u), fill=hair))
        else:
            add(Shape(ellipse(hx0 - d * 7 * u, hy0 + 3 * u, 3 * u, 7 * u), fill=hair))
    # back limbs
    limb((-hx * 0.6 if not sit else 0, hip[1]), bk_k, bk_a, 8, 6.6, bottom)
    ax, ay = at(*bk_a)
    add(Shape(ellipse(ax + d * 2.2 * u, ay + 0.8 * u, 4.4 * u * hand, 2.2 * u * hand), fill=shoes))
    limb((-9, sh[1] + 2), bk_e, bk_w, 6, 5.2, mix(top, "#000000", 0.12) if sleeves else top)
    if not sleeves:
        add(Shape(polygon([at(*bk_e), at(*bk_w)], closed=False), stroke=skin, width=4.4 * u, cap="round"))
    add(Shape(circle(*at(*bk_w), 2.6 * u * hand), fill=skin))
    # torso: shoulders down to the hips, with an open jacket over a shirt sometimes
    tp = [at(-10.5, sh[1] + 1.5), at(10.5, sh[1] + 1.5), at(8.5, hip[1] + 2), at(-8.5, hip[1] + 2)]
    add(Shape(smooth_closed(tp, 0.25), fill=top))
    if top2:
        add(Shape(polygon([at(-3.2, sh[1] + 1.2), at(3.2, sh[1] + 1.2), at(2.2, hip[1]), at(-2.2, hip[1])]), fill=top2))
    if skirt and not sit:
        add(Shape(polygon([at(-8.5, hip[1]), at(8.5, hip[1]), at(12, -22), at(-12, -22)]), fill=bottom))
    elif not sit:
        add(Shape(rounded_rect(x - 8.7 * u, foot + (hip[1] - 1) * u, 17.4 * u, 8 * u, 2 * u), fill=bottom))
    else:
        add(Shape(polygon([at(-8.5, hip[1] - 1), at(8.5, hip[1] - 1), at(fr_k[0], fr_k[1] - 3.8), at(fr_k[0], fr_k[1] + 3.8),
                                      at(-8.5, hip[1] + 6)]), fill=bottom))
    # front limbs
    limb((hx * 0.6 if not sit else 0, hip[1]), fr_k, fr_a, 8, 6.6, bottom)
    ax, ay = at(*fr_a)
    add(Shape(ellipse(ax + d * 2.2 * u, ay + 0.8 * u, 4.4 * u * hand, 2.2 * u * hand), fill=shoes))
    # neck and head
    nx, ny = at(*neck)
    add(Shape(rect(nx - 2.4 * u, ny - 2 * u, 4.8 * u, 6 * u), fill=skin))
    hx0, hy0 = at(*head)
    hy0 += (1 - hk) * 7 * u                                  # a smaller head sits down on the neck
    uh = u * hk
    add(Shape(ellipse(hx0, hy0, 6.0 * uh, 7.0 * uh), fill=skin))
    if not big:
        add(Shape(ellipse(hx0 + d * 5.6 * u, hy0 + 0.8 * u, 1.3 * u, 2 * u), fill=mix(skin, "#000000", 0.08)))  # nose side
    if hstyle != "bald":
        cap = [(-6.6, 1.5), (-6.4, -4), (-3, -7.8), (2.5, -8), (6.2, -4.5), (6.4, -1)]
        if hstyle == "side":
            cap = [(-6.6, 2.5), (-6.4, -4), (-3, -8.4), (3.5, -8), (7.2, -3.5), (5.8, -2.2), (0, -4.8)]
        pts = [(hx0 - d * px * uh, hy0 + py * uh) for px, py in cap]
        add(Shape(smooth_closed(pts, 0.5), fill=hair))
        if hstyle == "bun":
            add(Shape(circle(hx0 - d * 1.5 * uh, hy0 - 9 * uh, 3.3 * uh), fill=hair))
        if hstyle == "curly":
            for k in range(7):
                a = math.pi * (1.05 + 0.9 * k / 6)
                add(Shape(circle(hx0 + math.cos(a) * 6.3 * uh, hy0 + math.sin(a) * 6.8 * uh, 2.6 * uh), fill=hair))
    # front arm last, with the prop in the hand
    limb((9, sh[1] + 2), fr_e, fr_w, 6, 5.2, top)
    if not sleeves:
        add(Shape(polygon([at(*fr_e), at(*fr_w)], closed=False), stroke=skin, width=4.4 * u, cap="round"))
    wx, wy = at(*fr_w)
    prop = P.get("prop")
    if prop == "phone":
        add(Shape(rounded_rect(wx - 2.4 * u, wy - 7 * u, 4.8 * u, 8.4 * u, 1 * u), fill="#22252E"))
        add(Shape(rounded_rect(wx - 1.9 * u, wy - 6.4 * u, 3.8 * u, 7 * u, 0.8 * u), fill=L.get("accent", "#7FD1FF")))
    elif prop == "tablet":
        add(Shape(rounded_rect(wx - 1 * u, wy - 9 * u, 14 * u, 10 * u, 1.2 * u), fill="#22252E"))
        add(Shape(rounded_rect(wx, wy - 8 * u, 12 * u, 8 * u, 0.8 * u), fill=L.get("accent", "#7FD1FF")))
    add(Shape(circle(wx, wy, 2.6 * u * hand), fill=skin))
    _finish_person(doc, acc, layer, style, ink, bg, L, u)


def _finish_person(doc, acc, layer, style, ink, bg, L, u):
    """Apply the drawing style to a finished person."""
    if style == "silhouette":
        col = L.get("solid", ink)
        for sh in acc:
            sh.fill = col if sh.fill else None
            sh.stroke = col if sh.stroke else None
            doc.add(layer, sh)
        return
    if style == "outline":                                    # colour with an ink outline round every part
        t = 1.0 * u
        for sh in acc:
            if sh.fill:
                doc.add(layer, Shape(sh.path, fill=sh.fill, stroke=ink, width=t, evenodd=sh.evenodd))
            elif sh.stroke:
                doc.add(layer, Shape(sh.path, stroke=ink, width=sh.width + 2 * t, cap="round"))
                doc.add(layer, Shape(sh.path, stroke=sh.stroke, width=sh.width, cap="round"))
        return
    for sh in acc:
        doc.add(layer, sh)


def geo_person(doc, rng, x, foot, h, look=None, pose="stand", d=1, layer="People"):
    """An abstract geometric person: a circle head, a triangle, half-circle or block body and thin stick limbs."""
    u = h / 100
    L = look or {}
    P = _POSES[pose]
    sit = P.get("sit", False)
    dy = 10 if sit else 0
    c1, c2, ink = L.get("top", "#4A90E2"), L.get("accent", "#F25F5C"), L.get("bottom", "#22223B")

    def at(px, py):
        return x + d * px * u, foot + py * u
    (bk_e, bk_w), (fr_e, fr_w) = P["arms"]
    (bk_k, bk_a), (fr_k, fr_a) = P["legs"]
    lw = 2.2 * u
    for (k_, a_), hx in (((bk_k, bk_a), -3), ((fr_k, fr_a), 3)):
        doc.add(layer, Shape(polygon([at(hx if not sit else 0, -48 + dy), at(*k_), at(*a_)], closed=False), stroke=ink, width=lw))
    body = L.get("geo", "tri")
    t0, t1 = -80 + dy, -46 + dy
    if body == "tri":
        doc.add(layer, Shape(polygon([at(0, t0 - 2), at(13, t1), at(-13, t1)]), fill=c1))
    elif body == "semi":
        p = Path()
        cx_, cy_ = at(0, t1)
        p.M(cx_ - 13 * u, cy_)
        arc(cx_, cy_, 13 * u, math.pi, 2 * math.pi, path=p, move=False)
        p.Z()
        doc.add(layer, Shape(p, fill=c1))
        doc.add(layer, Shape(rect(cx_ - 13 * u, cy_ - 22 * u, 26 * u, 9 * u), fill=c1))
    else:
        doc.add(layer, Shape(rounded_rect(x - 10 * u, foot + t0 * u, 20 * u, (t1 - t0) * u, 4 * u), fill=c1))
    for e_, w_ in ((bk_e, bk_w), (fr_e, fr_w)):
        doc.add(layer, Shape(polygon([at(0, -74 + dy), at(*e_), at(*w_)], closed=False), stroke=ink, width=lw))
    hx_, hy_ = at(0, -89 + dy)
    doc.add(layer, Shape(circle(hx_, hy_, 7.5 * u), fill=c2))
    if rng.random() < 0.5:
        doc.add(layer, Shape(arc(hx_, hy_, 7.5 * u, math.pi * 1.05, math.pi * 1.95), stroke=ink, width=3 * u, cap="butt"))



_SKINS = ["#F1C6A6", "#E0AC69", "#C68B59", "#8D5524", "#FFDBAC", "#A86B3C", "#5C3A21"]
_HAIRS = ["#1E1E24", "#3B2A20", "#6B4226", "#B5651D", "#2C2C34", "#E8C07D", "#9AA0A6", "#4A2C2A"]


def _look(rng, cols, ink):
    top = rng.choice(cols)
    return dict(skin=rng.choice(_SKINS), hair=rng.choice(_HAIRS), hair_style=rng.choice(_HAIR), top=top,
                top2=rng.choice([None, None, "#FFFFFF", mix(top, "#FFFFFF", 0.6)]), bottom=rng.choice([ink, mix(ink, "#FFFFFF", 0.25), "#3E4A61"]),
                shoes=rng.choice(["#1E1E24", "#FFFFFF", ink]), skirt=rng.random() < 0.2, sleeves=rng.random() < 0.75,
                accent=rng.choice(cols))


def _screen(doc, rng, x0, y0, w, h, ink, c1, c2, s, stand=True):
    doc.add("Screen", Shape(rounded_rect(x0, y0, w, h, s * 0.015), fill="#FFFFFF", stroke=ink, width=s * 0.004))
    doc.add("Screen", Shape(rect(x0, y0, w, h * 0.1), fill=ink))
    for k in range(3):
        doc.add("Screen", Shape(circle(x0 + w * (0.04 + 0.03 * k), y0 + h * 0.05, h * 0.015), fill=[c2, c1, "#FFFFFF"][k]))
    bars = rng.randint(5, 7)
    for k in range(bars):
        bh = h * rng.uniform(0.15, 0.5) * (0.6 + 0.4 * k / bars)
        doc.add("Screen", Shape(rect(x0 + w * (0.08 + 0.075 * k), y0 + h * 0.88 - bh, w * 0.05, bh), fill=c1 if k % 3 else c2))
    px, py, pr = x0 + w * 0.8, y0 + h * 0.45, h * 0.17
    doc.add("Screen", Shape(circle(px, py, pr), fill=mix(c1, "#FFFFFF", 0.6)))
    p = Path()
    p.M(px, py)
    p.L(px, py - pr)
    arc(px, py, pr, -math.pi / 2, -math.pi / 2 + 2.2, path=p, move=False)
    p.Z()
    doc.add("Screen", Shape(p, fill=c2))
    pts = [(x0 + w * (0.08 + 0.08 * k), y0 + h * (0.35 - 0.04 * k + rng.uniform(-0.03, 0.03))) for k in range(7)]
    doc.add("Screen", Shape(smooth_open(pts), stroke=ink, width=s * 0.004))


def _plant(doc, x, ground, s, pot, leaf):
    doc.add("Plant", Shape(polygon([(x - s * 0.03, ground), (x + s * 0.03, ground), (x + s * 0.04, ground - s * 0.07),
                                    (x - s * 0.04, ground - s * 0.07)]), fill=pot))
    for k in range(6):
        a = -math.pi / 2 + (k - 2.5) * 0.38
        L = s * (0.15 - 0.02 * abs(k - 2.5))
        base = (x, ground - s * 0.07)
        tip = (x + math.cos(a) * L, ground - s * 0.07 + math.sin(a) * L)
        mid = ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2)
        nx, ny = -math.sin(a) * s * 0.025, math.cos(a) * s * 0.025
        doc.add("Plant", Shape(smooth_closed([base, (mid[0] + nx, mid[1] + ny), tip, (mid[0] - nx, mid[1] - ny)], 0.6), fill=leaf))


def editorial_people(rng, W, H, pal):
    s = min(W, H)
    schemes = [("#F4EFE6", "#1F3A5F", "#F2A541", "#E4572E"), ("#EAF2F8", "#22223B", "#4A90E2", "#F25F5C"),
               ("#F6F4FB", "#2D1E5F", "#7B61FF", "#FFB800"), ("#EEF6F1", "#163A30", "#2BB673", "#FF7A59"),
               ("#FFF4EC", "#3A1C32", "#FF6B6B", "#4ECDC4"), ("#F2F5FF", "#1B2A4A", "#5B8DEF", "#F7B32B")]
    bg0, ink, c1, c2 = rng.choice(schemes)
    cols = [c1, c2, mix(c1, ink, 0.35), mix(c2, "#FFFFFF", 0.25), mix(c1, c2, 0.5)]
    doc = Doc(W, H, bg0)
    from .core import blob
    for _ in range(rng.randint(2, 4)):                         # soft organic shapes behind, editorial style
        doc.add("Blobs", Shape(blob(rng, rng.uniform(0, W), rng.uniform(0.1, 0.8) * H, s * rng.uniform(0.15, 0.3)),
                               fill=mix(bg0, rng.choice([c1, c2]), 0.12)))
    ground = H * 0.88
    doc.add("Ground", Shape(rect(0, ground, W, H - ground), fill=mix(bg0, ink, 0.06)))
    h = H * rng.uniform(0.52, 0.58)
    scene = rng.choice(["dashboard", "desk", "growth", "team", "meeting"])
    pstyle = rng.choice(["flat", "flat", "memphis", "memphis", "outline", "geometric", "silhouette"])
    fantasy = ["#7B61FF", "#3D5AFE", "#FF8A65", "#26A69A", "#8E7CC3", "#5C6BC0", "#F06292"]
    solid = rng.choice([ink, c1])

    def P(x, foot, hh, pose, d):
        lk = _look(rng, cols, ink)
        if pstyle == "memphis":
            lk.update(skin=rng.choice(fantasy + _SKINS[:3]), hair=rng.choice([ink, "#1E1E24", c2]),
                      hair_style=rng.choice(["short", "bald", "bun", "curly"]), sleeves=rng.random() < 0.5)
        if pstyle == "silhouette":
            lk["solid"] = solid
        if pstyle == "geometric":
            lk.update(top=rng.choice(cols[:3]), accent=rng.choice([c2, c1, mix(c1, "#FFFFFF", 0.4)]), bottom=ink,
                      geo=rng.choice(["tri", "semi", "block"]))
            return geo_person(doc, rng, x, foot, hh, lk, pose, d)
        return person(doc, rng, x, foot, hh, lk, pose, d, style=pstyle, ink=ink, bg=bg0)
    if scene == "dashboard":
        sx0, sy0, sw, sh_ = W * 0.31, H * 0.14, W * 0.38, H * 0.44
        doc.add("Screen", Shape(rect(sx0 + sw * 0.46, sy0 + sh_, sw * 0.08, ground - sy0 - sh_), fill=ink))
        _screen(doc, rng, sx0, sy0, sw, sh_, ink, c1, c2, s)
        P(W * 0.2, ground, h, "point", 1)
        stool_x = W * 0.82
        doc.add("Props", Shape(rect(stool_x - s * 0.006, ground - h * 0.38, s * 0.012, h * 0.38), fill=ink))
        doc.add("Props", Shape(rounded_rect(stool_x - s * 0.06, ground - h * 0.39, s * 0.12, h * 0.03, s * 0.01), fill=ink))
        P(stool_x, ground, h, "sit", -1)
        lx, ly = stool_x - h * 0.2, ground - h * 0.47
        _poly(doc, "Props", [(lx - h * 0.1, ly), (lx + h * 0.02, ly), (lx - h * 0.0, ly - h * 0.09), (lx - h * 0.12, ly - h * 0.09)], fill="#C9D2E3")
        _plant(doc, W * 0.06, ground, s, c2, mix(c1, ink, 0.3))
    elif scene == "desk":
        dx0, dx1, dtop = W * 0.36, W * 0.8, ground - h * 0.42
        doc.add("Desk", Shape(rect(dx0, dtop, dx1 - dx0, h * 0.03), fill=ink))
        for xx in (dx0 + s * 0.02, dx1 - s * 0.03):
            doc.add("Desk", Shape(rect(xx, dtop, s * 0.012, ground - dtop), fill=ink))
        mw, mh = (dx1 - dx0) * 0.5, h * 0.3
        mx0 = dx0 + (dx1 - dx0) * 0.42
        doc.add("Desk", Shape(rect(mx0 + mw * 0.45, dtop - h * 0.05, mw * 0.1, h * 0.05), fill=ink))
        _screen(doc, rng, mx0, dtop - h * 0.05 - mh, mw, mh, ink, c1, c2, s)
        doc.add("Desk", Shape(rounded_rect(dx0 + (dx1 - dx0) * 0.12, dtop - h * 0.06, h * 0.05, h * 0.06, h * 0.01), fill=c2))   # mug
        lx = dx0 + (dx1 - dx0) * 0.06                          # lamp
        _poly(doc, "Desk", [(lx, dtop), (lx + s * 0.02, dtop - h * 0.2), (lx + s * 0.07, dtop - h * 0.24)], stroke=ink, width=s * 0.006, closed=False)
        _poly(doc, "Desk", [(lx + s * 0.05, dtop - h * 0.27), (lx + s * 0.11, dtop - h * 0.22), (lx + s * 0.06, dtop - h * 0.19)], fill=c1)
        cx_ = mx0 - h * 0.12                                    # chair
        doc.add("Props", Shape(rounded_rect(cx_ - h * 0.12, ground - h * 0.4, h * 0.2, h * 0.03, h * 0.01), fill=mix(ink, "#FFFFFF", 0.2)))
        doc.add("Props", Shape(rounded_rect(cx_ - h * 0.13, ground - h * 0.72, h * 0.04, h * 0.34, h * 0.02), fill=mix(ink, "#FFFFFF", 0.2)))
        doc.add("Props", Shape(rect(cx_ - s * 0.005, ground - h * 0.37, s * 0.01, h * 0.33), fill=ink))
        doc.add("Props", Shape(rect(cx_ - h * 0.1, ground - h * 0.04, h * 0.2, h * 0.02), fill=ink))
        P(cx_, ground, h, "sit", 1)
        _plant(doc, W * 0.88, ground, s, c2, mix(c1, ink, 0.3))
        _plant(doc, W * 0.14, ground, s * 0.8, ink, mix(c2, ink, 0.2))
    elif scene == "growth":
        n = 5
        bw = W * 0.09
        x0 = W * 0.3
        for k in range(n):
            bh = h * (0.12 + 0.17 * k)
            doc.add("Chart", Shape(rect(x0 + k * bw * 1.1, ground - bh, bw, bh), fill=[c1, c2][k % 2] if k < n - 1 else c2))
        tx, ty = x0 + (n - 1) * bw * 1.1 + bw / 2, ground - h * (0.12 + 0.17 * (n - 1))
        P(tx - bw * 0.1, ty, h * 0.6, "wave", 1)
        doc.add("Chart", Shape(rect(tx + bw * 0.28, ty - h * 0.42, s * 0.006, h * 0.42), fill=ink))
        _poly(doc, "Chart", [(tx + bw * 0.28, ty - h * 0.42), (tx + bw * 0.28 + h * 0.13, ty - h * 0.37), (tx + bw * 0.28, ty - h * 0.32)], fill=c2)
        P(x0 + 1.1 * bw * 1 + bw / 2, ground - h * (0.12 + 0.17), h * 0.6, "walk", 1)
        P(W * 0.16, ground, h, "point", 1)
        pts = [(x0 - bw * 0.5, ground - h * 0.3), (x0 + bw * 2, ground - h * 0.55), (x0 + bw * 3.2, ground - h * 0.5), (x0 + bw * 5.4, ground - h * 1.05)]
        _gline(doc, pts, ink, bg0, s * 0.006, layer="Arrow", halo=False)
        ax, ay = pts[-1]
        _poly(doc, "Arrow", [(ax + s * 0.03, ay - s * 0.03), (ax - s * 0.045, ay - s * 0.012), (ax - s * 0.005, ay + s * 0.055)], fill=ink)
    elif scene == "team":
        big = (W * 0.5 - h * 0.17, ground - h * 1.0, h * 0.34, h * 0.62)
        x, y, w_, hh = big
        doc.add("Phone", Shape(rounded_rect(x, y, w_, hh, h * 0.04), fill=ink))
        doc.add("Phone", Shape(rounded_rect(x + h * 0.015, y + h * 0.03, w_ - h * 0.03, hh - h * 0.06, h * 0.025), fill="#FFFFFF"))
        for k in range(4):
            yy = y + h * (0.08 + 0.12 * k)
            side = k % 2
            bw_ = w_ * rng.uniform(0.45, 0.65)
            bx = x + h * 0.03 if side == 0 else x + w_ - h * 0.03 - bw_
            doc.add("Phone", Shape(rounded_rect(bx, yy, bw_, h * 0.07, h * 0.03), fill=[mix(c1, "#FFFFFF", 0.55), c2][side]))
        for k, (ix, iy, col) in enumerate(((0.28, 0.2, c2), (0.72, 0.16, c1), (0.82, 0.42, c2))):
            cx, cy, r = W * ix, H * iy, s * 0.045
            doc.add("Icons", Shape(circle(cx, cy, r), fill=col))
            doc.add("Icons", Shape(polygon([(cx - r * 0.5, cy + r * 0.05), (cx, cy + r * 0.5), (cx + r * 0.5, cy + r * 0.05),
                                            (cx + r * 0.25, cy - r * 0.35), (cx, cy - r * 0.1), (cx - r * 0.25, cy - r * 0.35)]), fill="#FFFFFF"))
        P(W * 0.22, ground, h, "phone", 1)
        P(W * 0.75, ground, h, "wave", -1)
        _plant(doc, W * 0.92, ground, s, c2, mix(c1, ink, 0.3))
    else:                                                       # meeting: three around a board with sticky notes
        bx0, by0, bw, bh = W * 0.33, ground - h * 1.02, W * 0.34, h * 0.6
        doc.add("Board", Shape(rect(bx0 + bw * 0.1, by0 + bh, s * 0.01, ground - by0 - bh), fill=ink))
        doc.add("Board", Shape(rect(bx0 + bw * 0.9, by0 + bh, s * 0.01, ground - by0 - bh), fill=ink))
        doc.add("Board", Shape(rounded_rect(bx0, by0, bw, bh, s * 0.01), fill="#FFFFFF", stroke=ink, width=s * 0.004))
        notes = [c1, c2, mix(c2, "#FFFFFF", 0.4), mix(c1, "#FFFFFF", 0.45), "#FFD166"]
        for r_ in range(3):
            for c_ in range(4):
                if rng.random() < 0.8:
                    nx, ny = bx0 + bw * (0.07 + 0.23 * c_), by0 + bh * (0.1 + 0.29 * r_)
                    doc.add("Board", Shape(rect(nx, ny, bw * 0.17, bh * 0.22), fill=rng.choice(notes)))
                    doc.add("Board", Shape(rect(nx + bw * 0.03, ny + bh * 0.07, bw * 0.11, bh * 0.025), fill=mix(ink, "#FFFFFF", 0.5)))
        P(W * 0.22, ground, h, "present", 1)
        P(W * 0.79, ground, h, "point", -1)
        P(W * 0.9, ground, h * 0.97, "stand", -1)
    words = {"flat": "Flat Vector Illustration", "memphis": "Corporate Memphis Style Flat Illustration",
             "outline": "Outlined Flat Illustration", "geometric": "Abstract Geometric People Illustration",
             "silhouette": "Silhouette People Illustration"}[pstyle]
    return doc, _info("editorial_people", f"Business People Working Together, {words}",
                      ["people", "team", "office", "charts", "laptop"],
                      ["teamwork", "business people", "office", "flat illustration", "collaboration", "data analysis",
                       "presentation", "workplace", "strategy", "meeting", "diverse team"] + ({"memphis": ["corporate memphis", "abstract people"],
                      "outline": ["outline", "line art", "cartoon"], "geometric": ["geometric", "abstract people", "minimal"],
                      "silhouette": ["silhouette"]}.get(pstyle, [])), [c1, c2, ink], bg0)


# ============================================================================== HUD particle sphere
def hud_sphere(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#06101F", "#040B18", "#071426", "#0A0F1E"])
    cyan = rng.choice(["#2EE6F6", "#35D1FF", "#4FF0D2", "#5AB8FF"])
    hot = rng.choice(["#FFB000", "#FF8A00", "#FF4D8D", "#FFD23F"])
    doc = Doc(W, H, bg0)
    _radial(doc, W, H, W * 0.6, H * 0.5, mix(bg0, cyan, 0.08), bg0)
    for k in range(1, 8):                                      # faint grid
        doc.add("Grid", Shape(rect(W * k / 8, 0, s * 0.0008, H), fill=mix(bg0, cyan, 0.1)))
        doc.add("Grid", Shape(rect(0, H * k / 8, W, s * 0.0008), fill=mix(bg0, cyan, 0.1)))
    cx, cy = W * rng.choice([0.5, 0.62, 0.7]), H * 0.5
    R = s * rng.uniform(0.3, 0.38)
    tilt = rng.uniform(0.15, 0.4)
    # wireframe globe a little larger than the particle sphere
    Rw = R * 1.18
    lc = mix(bg0, cyan, 0.45)
    for k in range(1, 6):
        lat = -math.pi / 2 + math.pi * k / 6
        doc.add("Wire", Shape(ellipse(cx, cy - Rw * math.sin(lat) * math.cos(tilt), Rw * math.cos(lat), Rw * math.cos(lat) * math.sin(tilt)),
                              stroke=lc, width=s * 0.0016))
    for k in range(6):
        a = math.pi * k / 6
        doc.add("Wire", Shape(ellipse(cx, cy, Rw * abs(math.cos(a)) + 1, Rw), stroke=lc, width=s * 0.0016))
    # the particle sphere: points spread evenly, bigger and brighter on the near side
    n = rng.randint(1400, 2200)
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - y * y)
        th = ga * i
        x, z = math.cos(th) * r, math.sin(th) * r
        yy = y * math.cos(tilt) - z * math.sin(tilt)
        zz = y * math.sin(tilt) + z * math.cos(tilt)
        f = (zz + 1) / 2
        doc.add("Particles", Shape(circle(cx + x * R, cy - yy * R, s * (0.0008 + 0.0022 * f)), fill=mix(bg0, cyan, 0.25 + 0.75 * f)))
    # orbit rings and a thick segmented ring with one accent segment
    for k in range(rng.randint(2, 3)):
        rr = R * rng.uniform(1.25, 1.5)
        doc.add("Orbits", Shape(ellipse(cx, cy + R * 0.1 * k, rr, rr * rng.uniform(0.18, 0.32)), stroke=mix(bg0, cyan, 0.4), width=s * 0.0016))
    rr, ry = R * 1.05, R * 0.38
    segs = rng.randint(4, 6)
    a0 = math.radians(rng.uniform(70, 110))
    span = math.radians(rng.uniform(150, 220))
    hot_i = rng.randrange(segs)
    for k in range(segs):
        s0 = a0 + span * k / segs
        s1 = a0 + span * (k + 0.94) / segs
        outer = [(cx + math.cos(a) * rr, cy + R * 0.25 + math.sin(a) * ry) for a in [s0 + (s1 - s0) * j / 12 for j in range(13)]]
        inner = [(cx + math.cos(a) * rr * 0.9, cy + R * 0.25 + math.sin(a) * ry * 0.8) for a in [s1 - (s1 - s0) * j / 12 for j in range(13)]]
        col = hot if k == hot_i else mix(bg0, cyan, 0.55 + 0.35 * (k % 2))
        doc.add("Ring", Shape(polygon(outer + inner), fill=col))
    dash = []
    for k in range(60):
        a = a0 - 0.5 + 0.11 * k
        if k % 2 == 0:
            doc.add("Ring", Shape(polygon([(cx + math.cos(a) * rr * 0.83, cy + R * 0.25 + math.sin(a) * ry * 0.72),
                                           (cx + math.cos(a + 0.06) * rr * 0.83, cy + R * 0.25 + math.sin(a + 0.06) * ry * 0.72)], closed=False),
                                  stroke=cyan, width=s * 0.004))
    # callout lines with a ring at the end, pointing into the sphere
    for k in range(rng.randint(3, 4)):
        y = H * rng.uniform(0.12, 0.88)
        x_end = cx - R * rng.uniform(0.3, 0.9)
        x_start = rng.uniform(0, max(1.0, x_end - W * 0.15))
        bend = rng.choice([-1, 1]) * s * rng.uniform(0.04, 0.1)
        pts = [(x_start, y + bend), (x_start + abs(bend), y), (x_end, y)]
        _poly(doc, "Callouts", pts, stroke=cyan, width=s * 0.0022, closed=False)
        doc.add("Callouts", Shape(circle(x_end, y, s * 0.007), stroke=cyan, width=s * 0.002))
        doc.add("Callouts", Shape(circle(x_end, y, s * 0.003), fill=cyan))
    for _ in range(rng.randint(60, 110)):                      # scattered specks and tiny squares
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        sz = s * rng.uniform(0.001, 0.003)
        doc.add("Specks", Shape(rect(x, y, sz, sz) if rng.random() < 0.3 else circle(x, y, sz), fill=mix(bg0, cyan, rng.uniform(0.2, 0.6))))
    return doc, _info("hud_sphere", "Futuristic HUD Particle Sphere with Wireframe Globe and Interface Rings",
                      ["particle sphere", "wireframe globe", "hud rings", "callout lines", "data points"],
                      ["hud", "futuristic interface", "global data", "big data", "sci fi", "hologram", "network",
                       "digital world", "cyber", "visualization"], [cyan, hot], bg0)


# ============================================================================== global futuristic scenes
def _sphere_proj(cx, cy, R, lon0, lat0):
    lon0, lat0 = math.radians(lon0), math.radians(lat0)

    def proj(lon, lat):
        lo, la = math.radians(lon) - lon0, math.radians(lat)
        x = math.cos(la) * math.sin(lo)
        y = math.cos(lat0) * math.sin(la) - math.sin(lat0) * math.cos(la) * math.cos(lo)
        z = math.sin(lat0) * math.sin(la) + math.cos(lat0) * math.cos(la) * math.cos(lo)
        return cx + x * R, cy - y * R, z
    return proj


def _land_dots(doc, proj, W, H, R, step, col_fn, layer="Land"):
    """Dots on the land, evenly spread on the sphere, only where they face us and fall in the frame."""
    from .worldmask import land
    lat = -84.0
    while lat < 84:
        n = max(1, int(360 * math.cos(math.radians(lat)) / step))
        for i in range(n):
            lon = -180 + 360 * i / n
            x, y, z = proj(lon, lat)
            if z > 0.05 and -R * 0.02 < x < W * 1.02 and -H * 0.02 < y < H * 1.02 and land(lon, lat):
                c, r = col_fn(lon, lat, z)
                doc.add(layer, Shape(circle(x, y, r), fill=c))
        lat += step


def earth_horizon(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#02040C", "#03060F", "#050814"])
    atm = rng.choice(["#3FA9FF", "#38E1FF", "#5C7CFF"])
    warm = rng.choice(["#FFB347", "#FFD27A", "#FF9E4F"])
    doc = Doc(W, H, bg0)
    for _ in range(160):
        doc.add("Stars", Shape(circle(rng.uniform(0, W), rng.uniform(0, H * 0.6), s * rng.uniform(0.0006, 0.0022)),
                               fill=mix(bg0, "#FFFFFF", rng.uniform(0.3, 0.9))))
    R = W * rng.uniform(0.85, 1.1)
    cx, cy = W * 0.5, H * rng.uniform(0.62, 0.72) + R
    sx = W * rng.uniform(0.25, 0.75)                            # sunrise on the rim: its glow goes behind everything
    sy = cy - math.sqrt(max(0.0, R * R - (sx - cx) ** 2))
    _glow(doc, sx, sy, s * 0.7, s * 0.16, warm, bg0, n=30, strength=0.8, layer="Sun glow")
    for k in range(18, 0, -1):                                  # atmosphere: rings of soft light above the rim
        doc.add("Atmosphere", Shape(circle(cx, cy, R * (1 + 0.004 * (k - 0.5))), stroke=mix(bg0, atm, 0.06 + 0.5 * (1 - k / 18) ** 2),
                                    width=R * 0.0042))
    doc.add("Earth", Shape(circle(cx, cy, R), fill=mix(bg0, "#0A1A3A", 0.9)))
    proj = _sphere_proj(cx, cy, R, rng.uniform(-30, 120), rng.uniform(55, 70))
    land_c = mix(bg0, atm, 0.6)

    def col(lon, lat, z):
        h = (int((lon + 400) * 7.3) * 31 + int((lat + 100) * 3.1) * 17) % 100
        if h < 14:
            return mix(warm, "#FFFFFF", 0.3), s * 0.0028
        return mix(land_c, bg0, max(0.0, 0.4 - z)), s * 0.0021
    _land_dots(doc, proj, W, H, R, 1.4, col)
    for k in range(6):                                          # the bright rim
        doc.add("Rim", Shape(circle(cx, cy, R), stroke=mix(atm, "#FFFFFF", 0.15 * k), width=s * (0.016 - 0.0024 * k)))
    for k in range(12):                                         # the sun's flare along the rim, on top
        f = k / 12
        doc.add("Sun", Shape(arc(cx, cy, R, -math.pi / 2 + math.asin(max(-1.0, min(1.0, (sx - cx) / R))) - 0.25 * (1 - f),
                                 -math.pi / 2 + math.asin(max(-1.0, min(1.0, (sx - cx) / R))) + 0.25 * (1 - f)),
                             stroke=mix(warm, "#FFFFFF", f), width=s * (0.004 + 0.008 * f)))
    doc.add("Sun", Shape(ellipse(sx, sy, s * 0.03, s * 0.012), fill="#FFFFFF"))
    hubs = []                                                   # a few hub cities on the surface, arcs between them
    for _ in range(rng.randint(6, 8)):
        x = rng.uniform(0.08, 0.92) * W
        hubs.append((x, cy - math.sqrt(max(0.0, R * R - (x - cx) ** 2)) + s * rng.uniform(0.05, 0.22)))
    pairs = set()
    for i in range(len(hubs)):
        for j in sorted(range(len(hubs)), key=lambda j: abs(hubs[j][0] - hubs[i][0]))[1:3]:
            pairs.add((min(i, j), max(i, j)))
    for (i, j) in pairs:
        (x0, y0), (x1, y1) = hubs[i], hubs[j]
        lift = abs(x1 - x0) * 0.35 + s * 0.03
        p = _qp((x0, y0), ((x0 + x1) / 2, min(y0, y1) - lift), (x1, y1))
        c = rng.choice([atm, warm])
        doc.add("Arcs", Shape(p, stroke=mix(bg0, c, 0.35), width=s * 0.005))
        doc.add("Arcs", Shape(p, stroke=c, width=s * 0.0016))
    for (px, py) in hubs:
        doc.add("Hubs", Shape(circle(px, py, s * 0.012), fill=mix(bg0, atm, 0.35)))
        doc.add("Hubs", Shape(circle(px, py, s * 0.005), fill=mix(atm, "#FFFFFF", 0.6)))
    for _ in range(rng.randint(2, 3)):                          # satellites in orbit above
        x, y = rng.uniform(0.1, 0.9) * W, rng.uniform(0.12, 0.4) * H
        k = s * 0.022
        doc.add("Satellites", Shape(rect(x - k * 0.5, y - k * 0.5, k, k), fill="#C9D2E3"))
        for side in (-1, 1):
            doc.add("Satellites", Shape(rect(x + side * k * 0.7 - (k * 1.6 if side < 0 else 0), y - k * 0.3, k * 1.6, k * 0.6), fill=mix(atm, bg0, 0.3)))
    return doc, _info("earth_horizon", "Earth Horizon from Space with Global Network Connections and Sunrise",
                      ["planet earth", "horizon", "city lights", "network arcs", "sunrise", "atmosphere"],
                      ["global network", "connectivity", "worldwide", "space", "internet", "communication", "business",
                       "futuristic", "satellite", "global economy"], [atm, warm], bg0)


def _shield_path(cx, cy, r):
    p = Path()
    p.M(cx, cy - r)
    p.C(cx + r * 0.45, cy - r * 0.78, cx + r * 0.8, cy - r * 0.8, cx + r * 0.85, cy - r * 0.75)
    p.C(cx + r * 0.85, cy + r * 0.1, cx + r * 0.5, cy + r * 0.7, cx, cy + r)
    p.C(cx - r * 0.5, cy + r * 0.7, cx - r * 0.85, cy + r * 0.1, cx - r * 0.85, cy - r * 0.75)
    p.C(cx - r * 0.8, cy - r * 0.8, cx - r * 0.45, cy - r * 0.78, cx, cy - r)
    p.Z()
    return p


def cyber_city(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    neon, hot = cols[0], cols[1]
    doc = Doc(W, H, bg0)
    horizon = H * rng.uniform(0.62, 0.68)
    shield_y = horizon - s * rng.uniform(0.42, 0.48)
    _radial(doc, W, H, W * 0.5, shield_y + s * 0.1, mix(bg0, neon, 0.3), bg0, sq=0.75)
    vx = W * 0.5                                                # neon floor grid running to the horizon
    for k in range(-14, 15):
        doc.add("Floor", Shape(polygon([(vx, horizon), (vx + k * W * 0.12, H)], closed=False), stroke=mix(bg0, neon, 0.35), width=s * 0.0016))
    for k in range(1, 12):
        y = horizon + (H - horizon) * (k / 11) ** 2
        doc.add("Floor", Shape(polygon([(0, y), (W, y)], closed=False), stroke=mix(bg0, neon, 0.3), width=s * 0.0016))
    x = -W * 0.02
    tops = []
    while x < W:                                                # the skyline
        bw = s * rng.uniform(0.05, 0.11)
        bh = s * rng.uniform(0.1, 0.42) * (0.65 if abs(x + bw / 2 - W / 2) < W * 0.12 else 1)
        bx, by = x, horizon - bh
        doc.add("City", Shape(rect(bx, by, bw, bh), fill=mix(bg0, "#000000", 0.25), stroke=mix(bg0, neon, 0.55), width=s * 0.002))
        for wy in range(int(bh / (s * 0.018))):
            for wx in range(int(bw / (s * 0.016))):
                if rng.random() < 0.35:
                    doc.add("Windows", Shape(rect(bx + s * 0.006 + wx * s * 0.016, by + s * 0.01 + wy * s * 0.018, s * 0.007, s * 0.006),
                                             fill=mix(neon, "#FFFFFF", 0.3) if rng.random() < 0.8 else hot))
        if rng.random() < 0.3:
            doc.add("City", Shape(rect(bx + bw / 2 - s * 0.002, by - s * 0.04, s * 0.004, s * 0.04), fill=mix(bg0, neon, 0.6)))
            doc.add("Windows", Shape(circle(bx + bw / 2, by - s * 0.042, s * 0.004), fill=hot))
        tops.append((bx + bw / 2, by))
        x += bw + s * rng.uniform(0.004, 0.015)
    cx, cy, r = W * 0.5, shield_y, s * 0.17                    # holographic shield with a lock
    for k in range(3):
        doc.add("Rings", Shape(ellipse(cx, cy, r * (1.45 + 0.22 * k), r * (0.42 + 0.07 * k)), stroke=mix(bg0, neon, 0.5 - 0.12 * k), width=s * 0.002))
    doc.add("Shield", Shape(_shield_path(cx, cy, r), fill=mix(bg0, neon, 0.18), stroke=neon, width=s * 0.006))
    doc.add("Shield", Shape(_shield_path(cx, cy, r * 0.82), stroke=mix(neon, "#FFFFFF", 0.3), width=s * 0.002))
    lp = Path()
    lp.M(cx - r * 0.22, cy)
    lp.L(cx - r * 0.22, cy - r * 0.18)
    arc(cx, cy - r * 0.18, r * 0.22, math.pi, 2 * math.pi, path=lp, move=False)
    lp.L(cx + r * 0.22, cy)
    doc.add("Lock", Shape(lp, stroke=mix(neon, "#FFFFFF", 0.5), width=s * 0.012, cap="butt"))
    doc.add("Lock", Shape(rounded_rect(cx - r * 0.34, cy - r * 0.02, r * 0.68, r * 0.5, r * 0.08), fill=mix(neon, "#FFFFFF", 0.5)))
    doc.add("Lock", Shape(circle(cx, cy + r * 0.2, r * 0.07), fill=mix(bg0, neon, 0.4)))
    for (tx, ty) in rng.sample(tops, min(len(tops), 7)):        # beams from rooftops up into the shield
        p = _qp((tx, ty), (tx, cy + r * 1.2), (cx + (tx - cx) * 0.15, cy + r * 0.9))
        doc.add("Beams", Shape(p, stroke=mix(bg0, neon, 0.35), width=s * 0.006))
        doc.add("Beams", Shape(p, stroke=neon, width=s * 0.0018))
    _sparkles(doc, rng, W, horizon, cols, bg0, 40)
    return doc, _info("cyber_city", "Futuristic Smart City Protected by a Holographic Cyber Security Shield",
                      ["city skyline", "holographic shield", "padlock", "neon grid", "data beams"],
                      ["cybersecurity", "smart city", "data protection", "network security", "futuristic", "digital city",
                       "infrastructure", "privacy", "cyber defense", "technology"], [neon, hot], bg0)


def ai_hologram(rng, W, H, pal):
    from .ai import _brain_outline, _inside
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    c1, c2 = cols[0], cols[1]
    doc = Doc(W, H, bg0)
    cx, base = W * 0.5, H * 0.84
    _radial(doc, W, H, cx, H * 0.5, mix(bg0, c1, 0.22), bg0, sq=0.9)
    R = s * 0.26
    by = H * 0.42
    beam = [(cx - s * 0.12, base), (cx + s * 0.12, base), (cx + R * 1.3, by + R * 0.3), (cx - R * 1.3, by + R * 0.3)]
    doc.add("Beam", Shape(polygon(beam), fill=mix(bg0, c1, 0.14)))
    doc.add("Beam", Shape(polygon([(cx - s * 0.06, base), (cx + s * 0.06, base), (cx + R * 0.8, by + R * 0.3), (cx - R * 0.8, by + R * 0.3)]),
                          fill=mix(bg0, c1, 0.22)))
    for k in range(5):                                          # platform rings
        doc.add("Platform", Shape(ellipse(cx, base + k * s * 0.012, s * (0.16 + 0.05 * k), s * (0.035 + 0.011 * k)),
                                  stroke=mix(bg0, c1, 0.9 - 0.15 * k), width=s * (0.004 - 0.0005 * k)))
    doc.add("Platform", Shape(ellipse(cx, base, s * 0.14, s * 0.03), fill=mix(c1, "#FFFFFF", 0.4)))
    outline = _brain_outline(cx, by, R)
    doc.add("Brain", Shape(smooth_closed(outline, 0.5), fill=mix(bg0, c1, 0.12), stroke=c1, width=s * 0.004))
    nodes = []
    while len(nodes) < 42:
        x, y = rng.uniform(cx - R * 1.2, cx + R * 1.2), rng.uniform(by - R * 0.9, by + R * 0.6)
        if _inside(outline, x, y):
            nodes.append((x, y))
    for i, (x, y) in enumerate(nodes):                          # a wireframe of links between near nodes
        near = sorted(nodes, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)[1:4]
        for q in near:
            doc.add("Links", Shape(polygon([(x, y), q], closed=False), stroke=mix(bg0, c1, 0.6), width=s * 0.0016))
    for (x, y) in nodes:
        doc.add("Nodes", Shape(circle(x, y, s * 0.0045), fill=mix(c1, "#FFFFFF", 0.5) if rng.random() < 0.8 else c2))
    for side in (-1, 1):                                        # HUD panels either side
        px, py = cx + side * s * 0.62, by
        if 0 < px - s * 0.12 and px + s * 0.12 < W:
            doc.add("Panels", Shape(rounded_rect(px - s * 0.12, py - s * 0.16, s * 0.24, s * 0.32, s * 0.015),
                                    fill=mix(bg0, c1, 0.08), stroke=mix(bg0, c1, 0.6), width=s * 0.002))
            for j in range(5):
                bw = s * 0.18 * rng.uniform(0.3, 1.0)
                doc.add("Panels", Shape(rect(px - s * 0.09, py - s * 0.11 + j * s * 0.045, bw, s * 0.014), fill=mix(c1, bg0, 0.2 + 0.1 * j)))
            _poly(doc, "Panels", [(px - side * s * 0.12, py), (cx + side * R * 1.15, by - R * 0.1)], stroke=mix(bg0, c1, 0.5), width=s * 0.0016, closed=False)
    _sparkles(doc, rng, W, H, cols, bg0, 50)
    return doc, _info("ai_hologram", "Artificial Intelligence Brain Hologram Projected from a Glowing Platform",
                      ["hologram brain", "neural network", "projector platform", "hud panels", "light beam"],
                      ["artificial intelligence", "ai", "machine learning", "deep learning", "neural network", "futuristic",
                       "data science", "innovation", "cognitive computing", "technology"], [c1, c2], bg0)


def finance_globe(rng, W, H, pal):
    from . import fonts
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    c1 = cols[0]
    up, down = "#2BD67B", "#FF4D5E"
    doc = Doc(W, H, bg0)
    gx, gy, R = W * rng.choice([0.3, 0.5, 0.7]), H * 0.4, s * 0.3
    _radial(doc, W, H, gx, gy, mix(bg0, c1, 0.2), bg0, sq=0.9)
    doc.add("Globe", Shape(circle(gx, gy, R), fill=mix(bg0, c1, 0.08), stroke=mix(bg0, c1, 0.5), width=s * 0.003))
    proj = _sphere_proj(gx, gy, R, rng.uniform(-100, 140), rng.uniform(5, 30))
    _land_dots(doc, proj, W, H, R, 2.6, lambda lon, lat, z: (mix(bg0, c1, 0.3 + 0.6 * z), s * 0.0032))
    for k in range(3):                                          # orbits
        doc.add("Orbits", Shape(ellipse(gx, gy, R * (1.25 + 0.15 * k), R * (0.3 + 0.05 * k)), stroke=mix(bg0, c1, 0.45 - 0.1 * k), width=s * 0.002))
    # candlesticks along the bottom and a rising line over everything
    n = rng.randint(22, 30)
    x0, x1 = W * 0.05, W * 0.95
    level = H * 0.86
    pts = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        level -= H * rng.uniform(-0.03, 0.045) * (0.6 + 0.6 * i / n)
        level = min(H * 0.93, max(H * 0.62, level))
        o, c_ = level + H * rng.uniform(-0.03, 0.03), level
        col = up if c_ < o else down
        hi, lo = min(o, c_) - H * rng.uniform(0.005, 0.03), max(o, c_) + H * rng.uniform(0.005, 0.03)
        doc.add("Candles", Shape(rect(x - s * 0.0012, hi, s * 0.0024, lo - hi), fill=mix(bg0, col, 0.7)))
        doc.add("Candles", Shape(rect(x - s * 0.006, min(o, c_), s * 0.012, max(s * 0.004, abs(o - c_))), fill=col))
        pts.append((x, level - H * 0.06))
    _gline(doc, pts, c1, bg0, s * 0.004, layer="Trend")
    for (x, y) in pts[::4]:
        doc.add("Trend", Shape(circle(x, y, s * 0.006), fill=mix(c1, "#FFFFFF", 0.5)))
    for k in range(rng.randint(4, 6)):                          # coins circling the globe
        a = math.tau * k / 5 + rng.uniform(-0.3, 0.3)
        ox, oy = gx + math.cos(a) * R * 1.35, gy + math.sin(a) * R * 0.33
        cr = s * 0.042
        doc.add("Coins", Shape(circle(ox, oy, cr), fill="#E8B13A", stroke="#FFE08A", width=s * 0.003))
        sh, w, _, _ = fonts.text("montserrat_bold", rng.choice(["$", "%", "$"]), ox, oy, cr * 0.9, None, "#7A4E00", keep_case=True)
        for g in sh:
            doc.add("Coins", g)
    _sparkles(doc, rng, W, H, cols, bg0, 40)
    return doc, _info("finance_globe", "Global Finance: Dotted World Globe with Stock Market Candlestick Chart and Coins",
                      ["dotted globe", "candlestick chart", "trend line", "coins", "orbits"],
                      ["global economy", "stock market", "finance", "investment", "trading", "world economy", "fintech",
                       "business growth", "market data", "international business"], [c1, up], bg0)


# ============================================================================== face scan (biometrics, deepfakes)
def _face_width(t):
    """Half width of a generic head at height t (0 = chin, 1 = top of the head), as a fraction of its height."""
    if t < 0.12:
        return 0.08 + 0.9 * t
    if t < 0.55:
        return 0.19 + 0.17 * (t - 0.12) / 0.43
    return 0.36 * math.sqrt(max(0.0, 1 - ((t - 0.55) / 0.47) ** 2))


def _scanned(doc, rng, cx, cy, fh, s, bg0, c1, c2):
    """The reference head as a net of lines, turned a little, brighter where it faces us, with the points a scanner looks for."""
    from . import headnet, wire
    nu, nv = 62, 52
    R = headnet.rows(nu, nv)
    v = rng.uniform
    side = rng.choice([-1, 1])
    view = wire.turn(math.pi / 2 + side * v(0.12, 0.62), v(0.02, 0.14))
    r, u, f = view
    dot = lambda a, p: a[0] * p[0] + a[1] * p[1] + a[2] * p[2]
    low = next(i for i, row in enumerate(R) if row[0][2] > -0.78)             # down to the middle of the neck
    k = fh * 1.02 / 1.73
    at = lambda p: (cx + dot(r, p) * k, cy + fh * 0.5 - (dot(u, p) + 0.78) * k, dot(f, p))
    G = [[at(p) for p in row] for row in R[low:]]
    L = (-0.45 * side, 0.55, 0.70)
    Q = []
    for i in range(len(G) - 1):
        for j in range(nv):
            a, b, c, d = G[i][j], G[i][(j + 1) % nv], G[i + 1][(j + 1) % nv], G[i + 1][j]
            e1, e2 = [c[q] - a[q] for q in range(2)] + [(c[2] - a[2]) * k], [d[q] - b[q] for q in range(2)] + [(d[2] - b[2]) * k]
            n = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
            z = math.hypot(*n) or 1.0
            n = [q / z for q in n]
            if n[2] < 0:                                                      # (which way round a plate is depends on the net: all that show face us)
                n = [-q for q in n]
            Q.append((a[2] + b[2] + c[2] + d[2], (a, b, c, d), n, e1[0] * e2[1] - e1[1] * e2[0]))
    near = sorted(Q, key=lambda q: -q[0])[:60]
    way, net = 1 if sum(q[3] for q in near) > 0 else -1, []
    for _z, P, n, area in sorted(Q, key=lambda q: q[0]):
        if area * way <= 0:
            continue
        t = max(0.0, n[0] * L[0] - n[1] * L[1] + n[2] * L[2])
        body, line = mix(bg0, c1, 0.05 + 0.20 * t ** 2), mix(bg0, c1, 0.16 + 0.74 * t ** 1.3)
        doc.add("Head", Shape(polygon([p[:2] for p in P]), fill=body, stroke=body, width=s * 0.0008, join="round"))
        net.append(Shape(polygon([p[:2] for p in P]), stroke=line, width=s * 0.0013, join="round"))      # (the light of the scan runs over the lines only)
    doc.layer("Mesh").extend(net)
    M = lambda x, y, z: at((z, x, y + 0.15))[:2]                              # (to the side, up, forward), as the solid has it
    marks = [(0.0, -0.17, 0.70), (0.0, 0.10, 0.60), (0.0, -0.345, 0.60), (0.0, -0.62, 0.55), (0.0, 0.42, 0.50)]
    for e in (-1, 1):
        if e * side < 0 or abs(view[2][0]) > 0:
            marks += [(e * 0.10, 0.04, 0.50), (e * 0.25, 0.05, 0.44), (e * 0.17, 0.17, 0.53), (e * 0.13, -0.37, 0.53), (e * 0.075, -0.20, 0.57), (e * 0.32, -0.12, 0.38)]
    P = [M(*q) for q in marks]
    lit = mix(c2, "#FFFFFF", 0.25)
    for a, b in ((0, 1), (0, 2), (2, 3), (1, 4), (1, 5), (1, 11), (5, 6), (11, 12), (0, 8), (0, 14), (2, 8), (2, 14), (6, 10), (12, 16), (10, 8), (16, 14), (6, 7), (12, 13), (7, 4), (13, 4), (8, 3), (14, 3)):
        _poly(doc, "Features", [P[a], P[b]], stroke=mix(bg0, c2, 0.62), width=s * 0.0016, closed=False)
    for x, y in P:
        doc.add("Points", Shape(circle(x, y, s * 0.0075), fill=mix(bg0, c2, 0.45)))
        doc.add("Points", Shape(circle(x, y, s * 0.0042), fill=lit))


def face_scan(rng, W, H, pal):
    from . import fonts
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    c1, c2 = cols[0], cols[1]
    doc = Doc(W, H, bg0)
    cx = W * rng.choice([0.5, 0.4, 0.6])
    cy = H * 0.5
    _radial(doc, W, H, cx, cy, mix(bg0, c1, 0.2), bg0, sq=0.9)
    fh = s * 0.74
    chin = cy + fh * 0.5
    turn = rng.uniform(-0.25, 0.25)                             # a slight turn: the mesh's middle shifts
    from . import headnet
    if headnet.on():
        _scanned(doc, rng, cx, cy, fh, s, bg0, c1, c2)
    else:
        rows, colsn = 18, 13
        grid = []
        for i in range(rows + 1):
            t = i / rows
            y = chin - t * fh
            hw = _face_width(t) * fh
            row = []
            for j in range(colsn + 1):
                u = -1 + 2 * j / colsn
                u2 = math.sin(math.asin(u * 0.999) + turn) if abs(u) < 1 else u
                z = math.sqrt(max(0.0, 1 - u * u))
                x = cx + u2 * hw
                # features: push the nose ridge forward, sink the eyes, lift the cheeks
                if 0.38 < t < 0.6 and abs(u) < 0.2:
                    x += turn * fh * 0.05 * (1 - abs(u) / 0.2)
                if 0.56 < t < 0.68 and 0.25 < abs(u) < 0.62:
                    y += fh * 0.012
                row.append((x, y, z))
            grid.append(row)
        lw = s * 0.0014
        for i in range(rows + 1):
            for j in range(colsn + 1):
                x, y, z = grid[i][j]
                col = mix(bg0, c1, 0.25 + 0.6 * z)
                if j < colsn:
                    _poly(doc, "Mesh", [(x, y), grid[i][j + 1][:2]], stroke=col, width=lw, closed=False)
                if i < rows:
                    _poly(doc, "Mesh", [(x, y), grid[i + 1][j][:2]], stroke=col, width=lw, closed=False)
                    if j < colsn and (i + j) % 2 == 0:
                        _poly(doc, "Mesh", [(x, y), grid[i + 1][j + 1][:2]], stroke=mix(bg0, c1, 0.2 + 0.4 * z), width=lw * 0.7, closed=False)
        # feature outlines: eyes, brows, nose and mouth, as bright lines
        def P(u, t):
            hw = _face_width(t) * fh
            return (cx + math.sin(math.asin(max(-0.999, min(0.999, u))) + turn) * hw, chin - t * fh)
        feat = mix(c1, "#FFFFFF", 0.4)
        for side in (-1, 1):
            eye = [P(side * u, 0.6 + 0.035 * math.sin((u - 0.18) / 0.34 * math.pi)) for u in [0.18 + 0.34 * k / 8 for k in range(9)]]
            eye += [P(side * u, 0.6 - 0.02 * math.sin((u - 0.18) / 0.34 * math.pi)) for u in [0.52 - 0.34 * k / 8 for k in range(9)]]
            doc.add("Features", Shape(smooth_closed(eye, 0.4), stroke=feat, width=s * 0.0028))
            doc.add("Features", Shape(circle(*P(side * 0.35, 0.6), s * 0.008), fill=c2))
            doc.add("Features", Shape(smooth_open([P(side * u, 0.68 + 0.025 * math.sin((u - 0.12) / 0.5 * math.pi)) for u in [0.12 + 0.5 * k / 6 for k in range(7)]]),
                                      stroke=feat, width=s * 0.0028))
        doc.add("Features", Shape(smooth_open([P(0.02, 0.6), P(0.05, 0.47), P(0.12, 0.4), P(0.0, 0.38), P(-0.12, 0.4)]), stroke=feat, width=s * 0.0028))
        doc.add("Features", Shape(smooth_open([P(u, 0.27 + 0.02 * math.cos(u * 4)) for u in [-0.32 + 0.64 * k / 8 for k in range(9)]]), stroke=feat, width=s * 0.0028))
        for i in range(0, rows + 1, 2):                             # landmark dots on the mesh
            for j in range(0, colsn + 1, 3):
                x, y, z = grid[i][j]
                if z > 0.3:
                    doc.add("Points", Shape(circle(x, y, s * 0.0032), fill=mix(c1, "#FFFFFF", 0.5)))
    # scan line, corner brackets and readouts
    sy = chin - fh * rng.uniform(0.3, 0.7)
    doc.add("Scan", Shape(rect(cx - fh * 0.55, sy - s * 0.02, fh * 1.1, s * 0.04), fill=mix(bg0, c2, 0.18)))
    doc.add("Scan", Shape(rect(cx - fh * 0.55, sy - s * 0.0015, fh * 1.1, s * 0.003), fill=mix(c2, "#FFFFFF", 0.3)))
    bx0, by0, bx1, by1 = cx - fh * 0.5, cy - fh * 0.58, cx + fh * 0.5, cy + fh * 0.58
    L = fh * 0.1
    for (x, y, dx, dy) in ((bx0, by0, 1, 1), (bx1, by0, -1, 1), (bx0, by1, 1, -1), (bx1, by1, -1, -1)):
        _poly(doc, "Brackets", [(x, y + dy * L), (x, y), (x + dx * L, y)], stroke=c2, width=s * 0.005, closed=False)
    side = 1 if cx <= W * 0.5 else -1
    px = cx + side * fh * 0.78
    if s * 0.02 < px < W - s * 0.3 or side < 0:
        x0 = px if side > 0 else px - s * 0.34
        doc.add("Panels", Shape(rounded_rect(x0, cy - s * 0.18, s * 0.34, s * 0.36, s * 0.012), fill=mix(bg0, c1, 0.07),
                                stroke=mix(bg0, c1, 0.55), width=s * 0.002))
        lines = ["FACE ID", "MATCH " + str(rng.randint(91, 99)) + "." + str(rng.randint(0, 9)) + "%", "POINTS " + str(rng.randint(64, 128)),
                 "STATUS VERIFIED" if rng.random() < 0.6 else "LIVENESS CHECK"]
        for k, line in enumerate(lines):
            sh, w, _, _ = fonts.text("montserrat_bold", line, 0, 0, s * (0.022 if k == 0 else 0.016), None,
                                     c2 if k == 0 else mix(c1, "#FFFFFF", 0.4), keep_case=True)
            for g in sh:
                g.path = g.path.translate(x0 + s * 0.03 + w / 2, cy - s * 0.12 + k * s * 0.06)
                doc.add("Panels", g)
        for k in range(3):
            bw = s * 0.28 * rng.uniform(0.3, 1.0)
            doc.add("Panels", Shape(rect(x0 + s * 0.03, cy + s * 0.1 + k * s * 0.02, bw, s * 0.008), fill=mix(c1, bg0, 0.3 + 0.15 * k)))
        _poly(doc, "Panels", [(px, cy), (cx + side * fh * 0.42, cy - fh * 0.05)], stroke=mix(bg0, c1, 0.5), width=s * 0.0016, closed=False)
    _sparkles(doc, rng, W, H, cols, bg0, 40)
    return doc, _info("face_scan", "Facial Recognition: Wireframe Face Mesh Scan with Landmarks and ID Panel",
                      ["face mesh", "wireframe head", "landmark points", "scan line", "id panel"],
                      ["facial recognition", "biometrics", "face id", "identity verification", "deepfake", "ai", "security",
                       "surveillance", "computer vision", "authentication"], [c1, c2], bg0)


# ============================================================================== satellite link
def satellite_link(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#02040C", "#03060F", "#050814"])
    c1 = rng.choice(["#3FA9FF", "#38E1FF", "#5C7CFF", "#2BD6C8"])
    c2 = rng.choice(["#FFB347", "#FF6BD6", "#FFFFFF"])
    doc = Doc(W, H, bg0)
    for _ in range(180):
        doc.add("Stars", Shape(circle(rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.0006, 0.002)),
                               fill=mix(bg0, "#FFFFFF", rng.uniform(0.3, 0.9))))
    # the earth fills a lower corner
    left = rng.random() < 0.5
    R = s * rng.uniform(0.95, 1.15)
    ex, ey = (W * 0.18 if left else W * 0.82), H + R * 0.35
    for k in range(14, 0, -1):
        doc.add("Atmosphere", Shape(circle(ex, ey, R * (1 + 0.005 * k)), stroke=mix(bg0, c1, 0.05 + 0.45 * (1 - k / 14) ** 2), width=R * 0.005))
    doc.add("Earth", Shape(circle(ex, ey, R), fill=mix(bg0, "#0A1A3A", 0.9)))
    proj = _sphere_proj(ex, ey, R, rng.uniform(-60, 120), rng.uniform(25, 50))
    _land_dots(doc, proj, W, H, R, 1.6, lambda lon, lat, z: (mix(bg0, c1, 0.25 + 0.55 * z), s * 0.0026))
    doc.add("Rim", Shape(circle(ex, ey, R), stroke=mix(c1, "#FFFFFF", 0.3), width=s * 0.004))
    # the satellite, up in the other corner
    sx, sy = (W * 0.72 if left else W * 0.28), H * rng.uniform(0.22, 0.3)
    k = s * 0.07
    ang = rng.uniform(-0.35, 0.35)

    def T(px, py):
        return (sx + (px * math.cos(ang) - py * math.sin(ang)) * k, sy + (px * math.sin(ang) + py * math.cos(ang)) * k)
    for side in (-1, 1):                                        # solar panel wings with cell grids
        x0, x1 = side * 0.75, side * 3.2
        doc.add("Satellite", Shape(polygon([T(side * 0.5, -0.06), T(x0, -0.06), T(x0, 0.06), T(side * 0.5, 0.06)]), fill="#9AA6B8"))
        doc.add("Satellite", Shape(polygon([T(x0, -0.55), T(x1, -0.55), T(x1, 0.55), T(x0, 0.55)]), fill=mix(c1, bg0, 0.45),
                                   stroke=mix(c1, "#FFFFFF", 0.2), width=s * 0.002))
        for g in range(1, 5):
            gx = x0 + (x1 - x0) * g / 5
            _poly(doc, "Satellite", [T(gx, -0.55), T(gx, 0.55)], stroke=mix(c1, bg0, 0.2), width=s * 0.0012, closed=False)
        _poly(doc, "Satellite", [T(x0, 0), T(x1, 0)], stroke=mix(c1, bg0, 0.2), width=s * 0.0012, closed=False)
    doc.add("Satellite", Shape(polygon([T(-0.55, -0.7), T(0.55, -0.7), T(0.55, 0.7), T(-0.55, 0.7)]), fill="#D9DEE7", stroke="#8C96A8", width=s * 0.002))
    doc.add("Satellite", Shape(polygon([T(-0.55, -0.1), T(0.55, -0.1), T(0.55, 0.1), T(-0.55, 0.1)]), fill="#C9A24A"))
    dish = T(0, 0.95)
    doc.add("Satellite", Shape(ellipse(dish[0], dish[1], k * 0.42, k * 0.16), fill="#E8ECF2", stroke="#8C96A8", width=s * 0.002))
    # signal beams from the dish down to a few ground stations, with rings travelling along them
    stations = []
    for _ in range(rng.randint(3, 4)):
        a = rng.uniform(-0.55, 0.55) + (0.35 if left else -0.35)
        px, py = ex + math.sin(a) * R * 0.98, ey - math.cos(a) * R * 0.98
        if 0 < px < W and py < H:
            stations.append((px, py))
    for (px, py) in stations:
        doc.add("Beams", Shape(polygon([dish, (px - s * 0.015, py), (px + s * 0.015, py)]), fill=mix(bg0, c1, 0.12)))
        _poly(doc, "Beams", [dish, (px, py)], stroke=mix(c1, "#FFFFFF", 0.2), width=s * 0.0022, closed=False)
        for j in range(1, 4):
            t = j / 4
            qx, qy = dish[0] + (px - dish[0]) * t, dish[1] + (py - dish[1]) * t
            doc.add("Pulses", Shape(circle(qx, qy, s * 0.006), fill=mix(c2, "#FFFFFF", 0.3)))
        doc.add("Stations", Shape(circle(px, py, s * 0.012), fill=mix(bg0, c2, 0.35)))
        doc.add("Stations", Shape(circle(px, py, s * 0.005), fill=c2))
    for j in range(4):                                          # broadcast rings round the satellite
        doc.add("Rings", Shape(arc(dish[0], dish[1], k * (1.6 + 0.8 * j), math.pi * 0.15, math.pi * 0.85),
                               stroke=mix(bg0, c1, 0.6 - 0.12 * j), width=s * 0.003))
    return doc, _info("satellite_link", "Communication Satellite Beaming Signals to Earth from Orbit",
                      ["satellite", "solar panels", "dotted earth", "signal beams", "ground stations"],
                      ["satellite", "space", "satellite internet", "telecommunications", "global network", "connectivity",
                       "orbit", "broadband", "gps", "space technology"], [c1, c2], bg0)


# ============================================================================== self-driving car
def self_driving(rng, W, H, pal):
    s = min(W, H)
    bg0, bg1, cols = _scheme(rng, pal)
    c1, c2 = cols[0], cols[1]
    doc = Doc(W, H, bg0)
    cx, ground = W * 0.5, H * 0.7
    _radial(doc, W, H, cx, ground - s * 0.15, mix(bg0, c1, 0.2), bg0, sq=0.7)
    # perspective road grid
    vy = H * 0.42
    for i in range(-14, 15):
        x = cx + i * W * 0.09
        _poly(doc, "Road", [(cx + (x - cx) * 0.08, vy + (ground - vy) * 0.3), (x, H)], stroke=mix(bg0, c1, 0.14), width=s * 0.0015, closed=False)
    for j in range(10):
        t = (j / 9) ** 1.8
        y = vy + (ground - vy) * 0.3 + (H - vy - (ground - vy) * 0.3) * t
        doc.add("Road", Shape(rect(0, y, W, s * 0.0015), fill=mix(bg0, c1, 0.14)))
    # sensor sweeps: arcs spreading ahead of and behind the car
    L = s * rng.uniform(0.85, 1.0)
    front = cx + L * 0.5
    for j in range(6):
        r = L * (0.15 + 0.14 * j)
        doc.add("Sensors", Shape(arc(front, ground - L * 0.1, r, -0.5, 0.5), stroke=mix(bg0, c2, 0.75 - 0.1 * j), width=s * 0.004))
        doc.add("Sensors", Shape(arc(cx - L * 0.5, ground - L * 0.1, r * 0.8, math.pi - 0.4, math.pi + 0.4), stroke=mix(bg0, c1, 0.6 - 0.09 * j),
                                 width=s * 0.003))
    for j in range(5):                                          # lidar rings on the ground
        doc.add("Lidar", Shape(ellipse(cx, ground + s * 0.01, L * (0.65 + 0.18 * j), s * (0.05 + 0.025 * j)),
                               stroke=mix(bg0, c1, 0.55 - 0.08 * j), width=s * 0.0025))
    for _ in range(220):                                        # point cloud scattered on the ground
        a = rng.uniform(0, math.tau)
        rr = rng.uniform(0.7, 1.6)
        x, y = cx + math.cos(a) * L * rr, ground + s * 0.01 + math.sin(a) * s * 0.11 * rr
        if 0 < x < W and y < H:
            doc.add("Points", Shape(circle(x, y, s * 0.002), fill=mix(bg0, c1, rng.uniform(0.4, 0.9))))
    # the car: a generic sleek side profile, glowing outline
    def C(px, py):
        return (cx + px * L, ground - py * L)
    body = Path()
    body.M(*C(-0.5, 0.06))
    body.L(*C(-0.5, 0.15))
    body.C(*C(-0.48, 0.2), *C(-0.42, 0.21), *C(-0.33, 0.215))
    body.C(*C(-0.22, 0.33), *C(-0.05, 0.36), *C(0.08, 0.34))
    body.C(*C(0.18, 0.3), *C(0.26, 0.22), *C(0.38, 0.2))
    body.C(*C(0.47, 0.19), *C(0.5, 0.14), *C(0.5, 0.08))
    body.L(*C(0.5, 0.06))
    body.Z()
    doc.add("Car", Shape(body, fill=mix(bg0, c1, 0.16), stroke=mix(c1, "#FFFFFF", 0.3), width=s * 0.004))
    win = Path()
    win.M(*C(-0.27, 0.22))
    win.C(*C(-0.18, 0.31), *C(-0.05, 0.33), *C(0.06, 0.315))
    win.C(*C(0.13, 0.29), *C(0.18, 0.25), *C(0.21, 0.22))
    win.Z()
    doc.add("Car", Shape(win, fill=mix(bg0, c1, 0.4), stroke=mix(c1, "#FFFFFF", 0.3), width=s * 0.0025))
    _poly(doc, "Car", [C(-0.04, 0.22), C(-0.03, 0.325)], stroke=mix(c1, "#FFFFFF", 0.3), width=s * 0.0025, closed=False)
    _poly(doc, "Car", [C(-0.42, 0.15), C(0.44, 0.15)], stroke=mix(bg0, c1, 0.55), width=s * 0.002, closed=False)
    doc.add("Car", Shape(ellipse(*C(0.47, 0.155), L * 0.03, L * 0.012), fill="#FFFFFF"))     # headlight
    doc.add("Car", Shape(ellipse(*C(-0.48, 0.17), L * 0.018, L * 0.01), fill="#FF4D5E"))     # tail light
    doc.add("Car", Shape(rounded_rect(*C(-0.06, 0.368), L * 0.06, L * 0.018, L * 0.009), fill=c2))   # roof sensor
    for wx in (-0.32, 0.3):
        x, y = C(wx, 0.06)
        doc.add("Wheels", Shape(circle(x, y, L * 0.075), fill=shade(bg0, -0.2), stroke=mix(c1, "#FFFFFF", 0.3), width=s * 0.004))
        doc.add("Wheels", Shape(circle(x, y, L * 0.04), stroke=mix(bg0, c1, 0.7), width=s * 0.003))
    # detection boxes on things ahead
    for k_ in range(rng.randint(2, 3)):
        bx = cx + L * rng.uniform(0.7, 1.0) * (1 if k_ % 2 == 0 else -1)
        bw, bh = s * rng.uniform(0.07, 0.11), s * rng.uniform(0.09, 0.16)
        if bx - bw > 0 and bx + bw < W:
            y1 = ground - s * 0.01
            for (x, y, dx, dy) in ((bx - bw / 2, y1 - bh, 1, 1), (bx + bw / 2, y1 - bh, -1, 1), (bx - bw / 2, y1, 1, -1), (bx + bw / 2, y1, -1, -1)):
                _poly(doc, "Boxes", [(x, y + dy * bh * 0.25), (x, y), (x + dx * bw * 0.25, y)], stroke=c2, width=s * 0.003, closed=False)
    _sparkles(doc, rng, W, H, cols, bg0, 40)
    return doc, _info("self_driving", "Self Driving Car with Lidar and Sensor Waves on a Digital Road Grid",
                      ["autonomous car", "lidar rings", "sensor waves", "point cloud", "detection boxes", "road grid"],
                      ["self driving car", "autonomous vehicle", "lidar", "robotaxi", "electric vehicle", "transportation",
                       "smart mobility", "sensors", "ai", "automotive"], [c1, c2], bg0)


STYLES.update({"earth_horizon": "Earth horizon network", "cyber_city": "Cyber city shield", "ai_hologram": "AI brain hologram",
               "finance_globe": "Global finance globe", "face_scan": "Face scan mesh", "satellite_link": "Satellite link",
               "self_driving": "Self-driving car sensors"})
GENERATORS = {k: globals()[k] for k in STYLES}
# editorial_people (flat / Corporate Memphis / outlined / geometric / silhouette people in five scenes) is kept here
# but not offered yet: add it to STYLES to turn it on.

from . import art5 as _a5     # noqa: E402  psychedelic finance, tech, crypto and space, wide versions
for _k, (_label, _fn) in _a5.WIDE_TECH.items():
    STYLES[_k] = _label
    GENERATORS[_k] = _fn

from . import news2 as _n2    # noqa: E402  headline-image looks: wire globe, light burst, data map, chevrons, flat network
STYLES.update(_n2.STYLES)
GENERATORS.update(_n2.GENERATORS)

from . import news3 as _n3    # noqa: E402  angled market screens, fintech scene, minimal tint shapes
STYLES.update(_n3.STYLES)
GENERATORS.update(_n3.GENERATORS)

from . import news4 as _n4    # noqa: E402  neon fintech scenes: hexagon globe, isometric bank, isometric phone
STYLES.update(_n4.STYLES)
GENERATORS.update(_n4.GENERATORS)


def _again(name):
    """Made again in redo1: looked up when it is first drawn, as that module needs this one."""
    def gen(rng, W, H, pal=None):
        from . import redo1
        return getattr(redo1, name)(rng, W, H, pal)
    return gen


STYLES['ai_sparkle'], GENERATORS['ai_sparkle'] = 'AI sparkle (3D, dots, prompt box)', _again('ai_sparkle')
