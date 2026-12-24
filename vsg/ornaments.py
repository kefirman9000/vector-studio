"""Blank badges, decorative frames and divider sets (no text - Adobe asks for no
unoutlined text, and blank templates are what buyers customise)."""
import math

from .core import (Doc, Shape, Path, polygon, rect, circle, ellipse, star, regular_polygon, mix,
                   rounded_rect, smooth_closed, smooth_open, arc, shade, contrast)
from .params import get, S, items

STYLES = {
    "badges": "Blank badge set",
    "badge": "Single large badge",
    "frame": "Decorative frame",
    "dividers": "Divider set",
    "labels": "Blank labels, tags and banners",
    "mandala": "Mandala",
    "floralframe": "Floral wedding frame",
}


def _cols(pal):
    ink = pal.ink()
    others = [c for c in pal.colors if c != ink and contrast(c, pal.bg) > 1.4] or [shade(ink, 0.3)]
    return ink, others


# ---------------------------------------------------------------- badge parts

def badge_seal(doc, rng, cx, cy, R, a, b, bg):
    n = rng.choice([20, 24, 30, 36])
    doc.add("Badges", Shape(star(cx, cy, R, R * rng.uniform(0.86, 0.92), n), fill=a))
    doc.add("Badges", Shape(circle(cx, cy, R * 0.78), fill=b))
    doc.add("Badges", Shape(circle(cx, cy, R * 0.7), stroke=bg, width=R * 0.025))
    return "seal"


def badge_scallop(doc, rng, cx, cy, R, a, b, bg):
    n = rng.choice([12, 14, 16, 18])
    pts = []
    for i in range(n * 2):
        ang = i * math.pi / n
        rr = R if i % 2 == 0 else R * 0.9
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    doc.add("Badges", Shape(smooth_closed(pts, tension=0.9), fill=a))
    doc.add("Badges", Shape(circle(cx, cy, R * 0.74), fill=bg))
    doc.add("Badges", Shape(circle(cx, cy, R * 0.66), fill=b))
    return "scalloped badge"


def badge_dots_ring(doc, rng, cx, cy, R, a, b, bg):
    doc.add("Badges", Shape(circle(cx, cy, R), fill=a))
    doc.add("Badges", Shape(circle(cx, cy, R * 0.9), stroke=bg, width=R * 0.03))
    n = rng.choice([24, 32, 40])
    for i in range(n):
        ang = i * math.tau / n
        doc.add("Badges", Shape(circle(cx + R * 0.8 * math.cos(ang), cy + R * 0.8 * math.sin(ang), R * 0.025), fill=bg))
    doc.add("Badges", Shape(circle(cx, cy, R * 0.68), fill=b))
    return "round emblem"


def _ribbon_tails(doc, cx, cy, R, col, dark, layer="Badges"):
    """Two ribbon tails hanging from behind the rosette, each with a notched end and a darker fold."""
    base = [(-0.17, 0.3), (0.17, 0.3), (0.36, 1.55), (0.2, 1.38), (0.03, 1.5)]     # the right tail; the left one mirrors it
    for sgn in (-1, 1):
        pts = [(cx + sgn * (R * 0.2 + x * R), cy + y * R) for x, y in base]
        doc.add(layer, Shape(polygon(pts), fill=col if sgn < 0 else dark))
        doc.add(layer, Shape(polygon([pts[0], pts[1], (pts[1][0] + sgn * R * 0.03, cy + R * 0.62), (pts[0][0] + sgn * R * 0.03, cy + R * 0.62)]),
                             fill=shade(dark, -0.2)))


def badge_rosette(doc, rng, cx, cy, R, a, b, bg):
    cy2 = cy - R * 0.25
    R2 = R * 0.8
    _ribbon_tails(doc, cx, cy2, R2, a, shade(a, -0.2))       # drawn first, in the same layer, so they hang behind
    n = 24
    for i in range(n):                                         # pleated ring: alternating light and dark folds
        a0, a1 = i * math.tau / n, (i + 1) * math.tau / n
        pts = [(cx, cy2)] + [(cx + R2 * math.cos(a0 + (a1 - a0) * t / 4) * (0.94 if t in (0, 4) else 1.0),
                              cy2 + R2 * math.sin(a0 + (a1 - a0) * t / 4) * (0.94 if t in (0, 4) else 1.0)) for t in range(5)]
        doc.add("Badges", Shape(polygon(pts), fill=b if i % 2 else shade(b, -0.12)))
    doc.add("Badges", Shape(circle(cx, cy2, R2 * 0.74), fill=shade(a, -0.25)))
    doc.add("Badges", Shape(circle(cx, cy2, R2 * 0.69), fill=a))
    doc.add("Badges", Shape(circle(cx, cy2, R2 * 0.6), stroke=mix(a, "#FFFFFF", 0.45), width=R * 0.018))
    from .core import star as _star
    doc.add("Badges", Shape(_star(cx, cy2, R2 * 0.28, R2 * 0.12, 5), fill=mix(a, "#FFFFFF", 0.35)))
    return "award rosette"


def badge_laurel(doc, rng, cx, cy, R, a, b, bg):
    doc.add("Badges", Shape(circle(cx, cy, R * 0.6), fill=b))
    doc.add("Badges", Shape(circle(cx, cy, R * 0.52), stroke=bg, width=R * 0.02))
    for sgn in (-1, 1):
        n = 9
        for i in range(n):
            t = i / (n - 1)
            ang = math.pi / 2 + sgn * (0.35 + t * 2.1)
            px, py = cx + R * 0.8 * math.cos(ang), cy + R * 0.8 * math.sin(ang)
            tangent = ang - sgn * math.pi / 2
            for side in (-1, 1):
                la = tangent + side * 0.55
                lx, ly = px + R * 0.1 * math.cos(la), py + R * 0.1 * math.sin(la)
                doc.add("Laurel", Shape(ellipse(lx, ly, R * 0.11, R * 0.045, la), fill=a))
        doc.add("Laurel", Shape(arc(cx, cy, R * 0.8, math.pi / 2 + sgn * 0.3, math.pi / 2 + sgn * 2.5),
                                stroke=a, width=R * 0.02))
    return "laurel wreath"


def badge_shield(doc, rng, cx, cy, R, a, b, bg):
    def shield(s):
        p = Path().M(cx, cy - R * s).L(cx + R * 0.8 * s, cy - R * 0.72 * s).L(cx + R * 0.8 * s, cy + R * 0.05 * s)
        p.C(cx + R * 0.8 * s, cy + R * 0.55 * s, cx + R * 0.4 * s, cy + R * 0.85 * s, cx, cy + R * s)
        p.C(cx - R * 0.4 * s, cy + R * 0.85 * s, cx - R * 0.8 * s, cy + R * 0.55 * s, cx - R * 0.8 * s, cy + R * 0.05 * s)
        return p.L(cx - R * 0.8 * s, cy - R * 0.72 * s).Z()
    doc.add("Badges", Shape(shield(1.0), fill=a))
    doc.add("Badges", Shape(shield(0.86), fill=b))
    doc.add("Badges", Shape(shield(0.76), stroke=bg, width=R * 0.025))
    doc.add("Badges", Shape(star(cx, cy - R * 0.25, R * 0.14, R * 0.06, 5), fill=bg))
    return "shield badge"


def badge_hex(doc, rng, cx, cy, R, a, b, bg):
    doc.add("Badges", Shape(regular_polygon(cx, cy, R, 6), fill=a, stroke=a, width=R * 0.08, join="round"))
    doc.add("Badges", Shape(regular_polygon(cx, cy, R * 0.82, 6), fill=b))
    doc.add("Badges", Shape(regular_polygon(cx, cy, R * 0.72, 6), stroke=bg, width=R * 0.025))
    return "hexagon badge"


def badge_banner(doc, rng, cx, cy, R, a, b, bg):
    doc.add("Badges", Shape(circle(cx, cy, R * 0.85), fill=a))
    doc.add("Badges", Shape(circle(cx, cy, R * 0.75), fill=b))
    bw, bh = R * 1.5, R * 0.36
    dark = shade(a, -0.25)
    for sgn in (-1, 1):
        x_in = cx + sgn * bw / 2
        x_out = x_in + sgn * R * 0.32
        tail = [(x_in - sgn * R * 0.1, cy + bh * 0.1), (x_out, cy + bh * 0.1), (x_out - sgn * R * 0.1, cy + bh * 0.6),
                (x_out, cy + bh * 1.1), (x_in - sgn * R * 0.1, cy + bh * 1.1)]
        doc.add("Ribbons", Shape(polygon(tail), fill=dark))
    doc.add("Ribbons", Shape(rect(cx - bw / 2, cy - bh / 2, bw, bh), fill=a))
    doc.add("Ribbons", Shape(rect(cx - bw / 2 + R * 0.06, cy - bh / 2 + R * 0.05, bw - R * 0.12, bh - R * 0.1),
                             stroke=bg, width=R * 0.015))
    return "ribbon banner"


BADGES = [badge_seal, badge_scallop, badge_dots_ring, badge_rosette, badge_laurel, badge_shield, badge_hex, badge_banner]


def _info(style, subject, motifs, tags, colors, bg, size_class="design_elements"):
    return {"kind": "ornament", "style": style, "subject": subject, "motifs": motifs, "tags": tags,
            "colors": colors, "bg": bg, "size_class": size_class}


def badges(rng, W, H, pal):
    ink, others = _cols(pal)
    doc = Doc(W, H, pal.bg)
    n = items(rng.choice([4, 6, 6, 9]))
    cols = 2 if n == 4 else 3
    rows = math.ceil(n / cols)
    cell = min(W / cols, H / rows) * 0.92
    ox, oy = (W - cell * cols) / 2, (H - cell * rows) / 2
    kinds = []
    fns = BADGES[:]
    rng.shuffle(fns)
    for i in range(n):
        cx = ox + (i % cols + 0.5) * cell
        cy = oy + (i // cols + 0.5) * cell
        a = ink if i % 2 == 0 else rng.choice(others)
        b = rng.choice([c for c in others + [ink] if c != a] or [shade(a, 0.3)])
        kinds.append(fns[i % len(fns)](doc, rng, cx, cy, min(cell * 0.45, S(cell * 0.36)) / max(0.3, get().margin) ** 0.3, a, b, pal.bg))
    return doc, _info("badges", "Blank Badges and Labels", list(dict.fromkeys(kinds)),
                      ["blank", "empty", "template", "set", "collection", "retro", "vintage"], [ink] + others[:2], pal.bg)


def badge(rng, W, H, pal):
    ink, others = _cols(pal)
    doc = Doc(W, H, pal.bg)
    fn = rng.choice(BADGES)
    kind = fn(doc, rng, W / 2, H / 2, min(min(W, H) * 0.42, S(min(W, H) * 0.36)), ink, rng.choice(others), pal.bg)
    return doc, _info("badge", f"Blank {kind.title()}", [kind, "badge", "emblem"],
                      ["blank", "empty", "template", "award", "quality", "premium"], [ink] + others[:1], pal.bg)


# ---------------------------------------------------------------- frames

def _corner(doc, rng, kind, x, y, sx, sy, s, col, bg, lw):
    """Corner ornament at (x, y); sx/sy = +1/-1 direction into the frame."""
    if kind == "circles":
        doc.add("Ornaments", Shape(circle(x, y, s * 0.35), fill=col))
        doc.add("Ornaments", Shape(circle(x, y, s * 0.2), fill=bg))
        doc.add("Ornaments", Shape(circle(x, y, s * 0.1), fill=col))
    elif kind == "diamond":
        doc.add("Ornaments", Shape(polygon([(x, y - s * 0.45), (x + s * 0.45, y), (x, y + s * 0.45), (x - s * 0.45, y)]), fill=col))
        doc.add("Ornaments", Shape(polygon([(x, y - s * 0.22), (x + s * 0.22, y), (x, y + s * 0.22), (x - s * 0.22, y)]), fill=bg))
    elif kind == "deco":
        for k in range(3):
            o = s * (0.15 + 0.22 * k)
            doc.add("Ornaments", Shape(polygon([(x + sx * o, y + sy * s * 1.1), (x + sx * o, y + sy * o), (x + sx * s * 1.1, y + sy * o)], closed=False),
                                       stroke=col, width=lw, cap="butt", join="miter"))
    else:  # flourish
        for k in (0, 1):
            r = s * (0.5 + 0.3 * k)
            a0 = math.atan2(sy, 0)
            p = arc(x + sx * r, y + sy * r, r, math.atan2(-sy, -sx) - 0.9, math.atan2(-sy, -sx) + 0.9)
            doc.add("Ornaments", Shape(p, stroke=col, width=lw))
        doc.add("Ornaments", Shape(circle(x + sx * s * 0.55, y + sy * s * 0.55, s * 0.09), fill=col))


def frame(rng, W, H, pal):
    ink, others = _cols(pal)
    acc = rng.choice(others)
    doc = Doc(W, H, pal.bg)
    m = min(W, H) * rng.uniform(0.06, 0.09) * get().margin
    lw1 = min(W, H) * 0.008
    lw2 = lw1 * 0.45
    gap = min(W, H) * 0.025
    kind = rng.choice(["circles", "diamond", "deco", "flourish"])
    notch = rng.random() < 0.45 and kind != "deco"
    x0, y0, x1, y1 = m, m, W - m, H - m
    if notch:
        r = min(W, H) * 0.06
        p = Path().M(x0 + r, y0).L(x1 - r, y0)
        arc(x1, y0, r, math.pi, math.pi / 2, path=p, move=False)
        p.L(x1, y1 - r)
        arc(x1, y1, r, -math.pi / 2, -math.pi, path=p, move=False)
        p.L(x0 + r, y1)
        arc(x0, y1, r, 0, -math.pi / 2, path=p, move=False)
        p.L(x0, y0 + r)
        arc(x0, y0, r, math.pi / 2, 0, path=p, move=False)
        doc.add("Frame", Shape(p.Z(), stroke=ink, width=lw1, join="miter", cap="butt"))
    else:
        doc.add("Frame", Shape(rect(x0, y0, x1 - x0, y1 - y0), stroke=ink, width=lw1, join="miter", cap="butt"))
    doc.add("Frame", Shape(rect(x0 + gap, y0 + gap, x1 - x0 - 2 * gap, y1 - y0 - 2 * gap), stroke=acc, width=lw2, join="miter", cap="butt"))
    s = min(W, H) * 0.06
    for (x, y, sx, sy) in ((x0 + gap, y0 + gap, 1, 1), (x1 - gap, y0 + gap, -1, 1), (x1 - gap, y1 - gap, -1, -1), (x0 + gap, y1 - gap, 1, -1)):
        _corner(doc, rng, kind, x, y, sx, sy, s, ink, pal.bg, lw2 * 1.4)
    if rng.random() < 0.7:  # side midpoint accents
        for (x, y) in ((W / 2, y0), (W / 2, y1), (x0, H / 2), (x1, H / 2)):
            d = s * 0.28
            doc.add("Ornaments", Shape(polygon([(x, y - d), (x + d, y), (x, y + d), (x - d, y)]), fill=acc, stroke=pal.bg, width=lw2))
    return doc, _info("frame", "Decorative Border Frame", ["frame", "border", "corner ornaments", "copy space"],
                      ["elegant", "classic", "vintage", "certificate", "invitation", "art deco" if kind == "deco" else "ornamental"],
                      [ink, acc], pal.bg, "large_print")


# ---------------------------------------------------------------- dividers

def _divider(doc, rng, cx, cy, L, col, acc, bg, lw):
    kind = rng.choice(["diamond", "dots", "circle", "leaves", "wave", "star", "tapered"])
    g = L * 0.06
    ends = rng.choice(["dot", "none", "diamond"])
    if kind == "wave":
        pts = [(cx - L / 2 + L * k / 24, cy + (lw * 2.2 if k % 2 else -lw * 2.2)) for k in range(25)]
        doc.add("Dividers", Shape(smooth_open(pts), stroke=col, width=lw))
        return "wave divider"
    if kind == "tapered":
        for sgn in (-1, 1):
            doc.add("Dividers", Shape(polygon([(cx + sgn * g, cy - lw * 1.5), (cx + sgn * L / 2, cy), (cx + sgn * g, cy + lw * 1.5)]), fill=col))
    else:
        for sgn in (-1, 1):
            doc.add("Dividers", Shape(polygon([(cx + sgn * g, cy), (cx + sgn * L / 2, cy)], closed=False), stroke=col, width=lw, cap="butt"))
        if ends == "dot":
            for sgn in (-1, 1):
                doc.add("Dividers", Shape(circle(cx + sgn * L / 2, cy, lw * 1.6), fill=col))
        elif ends == "diamond":
            for sgn in (-1, 1):
                x = cx + sgn * L / 2
                d = lw * 2.4
                doc.add("Dividers", Shape(polygon([(x, cy - d), (x + d, cy), (x, cy + d), (x - d, cy)]), fill=col))
    d = g * 0.7
    if kind in ("diamond", "tapered"):
        doc.add("Dividers", Shape(polygon([(cx, cy - d), (cx + d, cy), (cx, cy + d), (cx - d, cy)]), fill=acc))
    elif kind == "dots":
        for k in (-1, 0, 1):
            doc.add("Dividers", Shape(circle(cx + k * d * 0.9, cy, d * (0.32 if k == 0 else 0.22)), fill=acc))
    elif kind == "circle":
        doc.add("Dividers", Shape(circle(cx, cy, d * 0.6), stroke=acc, width=lw))
        doc.add("Dividers", Shape(circle(cx, cy, d * 0.25), fill=acc))
    elif kind == "leaves":
        for sgn in (-1, 1):
            doc.add("Dividers", Shape(ellipse(cx + sgn * d * 0.45, cy - d * 0.15, d * 0.5, d * 0.2, sgn * -0.5), fill=acc))
        doc.add("Dividers", Shape(circle(cx, cy + d * 0.15, d * 0.15), fill=col))
    elif kind == "star":
        doc.add("Dividers", Shape(star(cx, cy, d * 0.7, d * 0.3, 5), fill=acc))
    return f"{kind} divider" if kind not in ("tapered",) else "tapered line divider"


def dividers(rng, W, H, pal):
    ink, others = _cols(pal)
    acc = rng.choice(others)
    doc = Doc(W, H, pal.bg)
    n = items(rng.choice([6, 8, 10]))
    L = min(W * 0.92, S(W * 0.7))
    lw = min(W, H) * 0.004
    kinds = []
    for i in range(n):
        cy = H * (i + 1) / (n + 1)
        kinds.append(_divider(doc, rng, W / 2, cy, L, ink, acc, pal.bg, lw))
    return doc, _info("dividers", "Decorative Dividers", ["dividers", "separators", "line dividers"] + list(dict.fromkeys(kinds))[:3],
                      ["text dividers", "ornamental", "elegant", "set", "collection"], [ink, acc], pal.bg)


def _ticket(x, y, w, h, r):
    p = Path().M(x, y).L(x + w, y).L(x + w, y + h / 2 - r)
    arc(x + w, y + h / 2, r, -math.pi / 2, -math.pi * 1.5, path=p, move=False)
    p.L(x + w, y + h).L(x, y + h).L(x, y + h / 2 + r)
    arc(x, y + h / 2, r, math.pi / 2, -math.pi / 2, path=p, move=False)
    return p.Z()


def labels(rng, W, H, pal):
    ink, others = _cols(pal)
    doc = Doc(W, H, pal.bg)
    n = items(rng.choice([4, 6, 6, 8, 9]))
    cols = 2 if n <= 4 else (3 if n <= 9 else 4)
    rows = math.ceil(n / cols)
    m = min(W, H) * 0.06 * get().margin
    cw, ch = (W - 2 * m) / cols, (H - 2 * m) / rows
    kinds = ["rounded", "ticket", "tag", "bubble", "ribbon", "oval", "stamp", "flag"]
    rng.shuffle(kinds)
    used = []
    lw = min(cw, ch) * 0.02
    for i in range(n):
        cx = m + (i % cols + 0.5) * cw
        cy = m + (i // cols + 0.5) * ch
        w, h = min(cw * 0.8, S(cw * 0.72)), min(ch * 0.6, S(ch * 0.42))
        x, y = cx - w / 2, cy - h / 2
        a = ink if i % 2 == 0 else rng.choice(others)
        k = kinds[i % len(kinds)]
        used.append(k)
        if k == "rounded":
            doc.add("Labels", Shape(rounded_rect(x, y, w, h, h * 0.25), fill=a))
            doc.add("Labels", Shape(rounded_rect(x + h * 0.08, y + h * 0.08, w - h * 0.16, h * 0.84, h * 0.18), stroke=pal.bg, width=lw))
        elif k == "ticket":
            doc.add("Labels", Shape(_ticket(x, y, w, h, h * 0.18), fill=a))
            for j in range(6):
                yy = y + h * (0.12 + 0.15 * j)
                doc.add("Labels", Shape(polygon([(x + w * 0.75, yy), (x + w * 0.75, yy + h * 0.07)], closed=False), stroke=pal.bg, width=lw, cap="butt"))
        elif k == "tag":
            p = polygon([(x + h * 0.4, y), (x + w, y), (x + w, y + h), (x + h * 0.4, y + h), (x, y + h / 2)])
            doc.add("Labels", Shape(p, fill=a, stroke=a, width=lw * 2, join="round"))
            doc.add("Labels", Shape(circle(x + h * 0.38, y + h / 2, h * 0.09), fill=pal.bg))
        elif k == "bubble":
            doc.add("Labels", Shape(rounded_rect(x, y, w, h * 0.82, h * 0.3), fill=a))
            doc.add("Labels", Shape(polygon([(x + w * 0.2, y + h * 0.78), (x + w * 0.38, y + h * 0.78), (x + w * 0.16, y + h * 1.05)]), fill=a))
        elif k == "ribbon":
            dark = shade(a, -0.25)
            for sgn in (-1, 1):
                ex = cx + sgn * w / 2
                doc.add("Labels", Shape(polygon([(ex - sgn * w * 0.12, y + h * 0.25), (ex + sgn * w * 0.08, y + h * 0.25),
                                                 (ex + sgn * w * 0.02, y + h * 0.62), (ex + sgn * w * 0.08, y + h), (ex - sgn * w * 0.12, y + h)]), fill=dark))
            doc.add("Labels", Shape(rect(x + w * 0.06, y, w * 0.88, h * 0.75), fill=a))
        elif k == "oval":
            doc.add("Labels", Shape(ellipse(cx, cy, w / 2, h / 2), fill=a))
            for j in range(28):
                t = j * math.tau / 28
                doc.add("Labels", Shape(circle(cx + w * 0.43 * math.cos(t), cy + h * 0.38 * math.sin(t), lw * 0.9), fill=pal.bg))
        elif k == "stamp":
            doc.add("Labels", Shape(rect(x, y, w, h), fill=a))
            r = h * 0.05
            for j in range(int(w / (r * 3))):
                for yy in (y, y + h):
                    doc.add("Labels", Shape(circle(x + r * 1.5 + j * r * 3, yy, r), fill=pal.bg))
            for j in range(int(h / (r * 3))):
                for xx in (x, x + w):
                    doc.add("Labels", Shape(circle(xx, y + r * 1.5 + j * r * 3, r), fill=pal.bg))
            doc.add("Labels", Shape(rect(x + h * 0.15, y + h * 0.15, w - h * 0.3, h * 0.7), stroke=pal.bg, width=lw))
        else:
            doc.add("Labels", Shape(polygon([(x, y), (x + w, y), (x + w * 0.88, y + h / 2), (x + w, y + h), (x, y + h)]), fill=a))
    return doc, _info("labels", "Blank Labels, Tags and Banners", ["labels", "tags", "banners", "stickers", "ribbons", "speech bubbles"],
                      ["blank", "empty", "template", "set", "collection", "price tag"], [ink] + others[:2], pal.bg)


def mandala(rng, W, H, pal):
    ink, others = _cols(pal)
    doc = Doc(W, H, pal.bg)
    cx, cy = W / 2, H / 2
    R = min(min(W, H) * 0.46, S(min(W, H) * 0.42))
    n = rng.choice([8, 10, 12, 16])
    cols = [ink] + others
    rings = rng.randint(5, 8)
    lw = R * 0.006
    for k in range(rings, 0, -1):
        r = R * k / rings
        col = cols[k % len(cols)]
        kind = rng.choice(["petals", "teardrops", "dots", "scallop", "ring", "petals"])
        m = n * (2 if k > rings * 0.6 and kind == "dots" else 1)
        if kind == "petals":
            for j in range(n):
                a = j * math.tau / n + (math.pi / n if k % 2 else 0)
                doc.add("Mandala", Shape(ellipse(cx + r * 0.82 * math.cos(a), cy + r * 0.82 * math.sin(a), r * 0.2, r * 0.085, a), fill=col))
        elif kind == "teardrops":
            for j in range(n):
                a = j * math.tau / n
                tip = (cx + r * math.cos(a), cy + r * math.sin(a))
                bx, by = cx + r * 0.68 * math.cos(a), cy + r * 0.68 * math.sin(a)
                w = r * 0.1
                p = Path().M(*tip).C(bx + w * math.cos(a + 1.6) * 2, by + w * math.sin(a + 1.6) * 2, bx + w * math.cos(a + 1.6), by + w * math.sin(a + 1.6), bx, by)
                p.C(bx - w * math.cos(a + 1.6), by - w * math.sin(a + 1.6), bx - w * math.cos(a + 1.6) * 2, by - w * math.sin(a + 1.6) * 2, *tip)
                doc.add("Mandala", Shape(p.Z(), fill=col))
        elif kind == "dots":
            for j in range(m):
                a = j * math.tau / m
                doc.add("Mandala", Shape(circle(cx + r * 0.9 * math.cos(a), cy + r * 0.9 * math.sin(a), r * 0.035), fill=col))
        elif kind == "scallop":
            pts = []
            for j in range(n * 2):
                a = j * math.pi / n
                rr = r if j % 2 == 0 else r * 0.9
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            doc.add("Mandala", Shape(smooth_closed(pts, tension=0.9), stroke=col, width=lw * 2))
        else:
            doc.add("Mandala", Shape(circle(cx, cy, r * 0.95), stroke=col, width=lw * 2.5))
    doc.add("Mandala", Shape(circle(cx, cy, R * 0.08), fill=others[0] if others else ink))
    return doc, _info("mandala", "Mandala", ["mandala", "ornament", "round pattern", "boho", "lace"],
                      ["ethnic", "meditation", "yoga", "decorative", "symmetry", "henna style"], cols[:3], pal.bg, "large_print")


def _floral_spray(doc, x, y, sx, sy, s, leaf, flower, center, lw):
    """A corner spray: two leafy stems running along the frame edges, with flowers at the corner."""
    for (dx, dy) in ((sx, 0), (0, sy)):
        n = 6
        for k in range(1, n + 1):
            t = k / n
            px, py = x + dx * s * 1.5 * t, y + dy * s * 1.5 * t
            base = math.atan2(dy, dx)
            for side in (-1, 1):
                la = base + side * 0.75
                L = s * 0.2 * (1.1 - t * 0.5)
                doc.add("Florals", Shape(ellipse(px + math.cos(la) * L * 0.8, py + math.sin(la) * L * 0.8, L, L * 0.38, la), fill=leaf))
        doc.add("Florals", Shape(polygon([(x, y), (x + dx * s * 1.5, y + dy * s * 1.5)], closed=False), stroke=leaf, width=lw * 1.2))
    for (fx, fy, fr) in ((x + sx * s * 0.12, y + sy * s * 0.12, s * 0.2), (x + sx * s * 0.5, y + sy * s * 0.02, s * 0.12),
                         (x + sx * s * 0.02, y + sy * s * 0.5, s * 0.12)):
        for j in range(6):
            a = j * math.tau / 6
            doc.add("Florals", Shape(circle(fx + fr * 0.55 * math.cos(a), fy + fr * 0.55 * math.sin(a), fr * 0.5), fill=flower))
        doc.add("Florals", Shape(circle(fx, fy, fr * 0.35), fill=center))


def floralframe(rng, W, H, pal):
    from .core import contrast
    ink, others = _cols(pal)
    doc = Doc(W, H, pal.bg)
    leaf = next((c for c in pal.colors if contrast(c, pal.bg) > 1.3 and "green" in __import__("vsg.palettes", fromlist=["x"]).color_name(c)), None) or "#7FA88A"
    flower = rng.choice(others) if others else ink
    center = ink
    m = min(W, H) * 0.08 * get().margin
    lw = min(W, H) * 0.004
    doc.add("Frame", Shape(rounded_rect(m, m, W - 2 * m, H - 2 * m, min(W, H) * 0.02), stroke=ink, width=lw))
    s = S(min(W, H) * 0.24)
    corners = [(m, m, 1, 1), (W - m, m, -1, 1), (W - m, H - m, -1, -1), (m, H - m, 1, -1)]
    pick = corners if rng.random() < 0.5 else [corners[0], corners[2]]
    for (x, y, sx, sy) in pick:
        _floral_spray(doc, x, y, sx, sy, s, leaf, flower, center, lw)
    return doc, _info("floralframe", "Floral Wedding Frame", ["floral frame", "flowers", "leaves", "wedding", "invitation", "copy space"],
                      ["elegant", "botanical", "romantic", "greeting card", "save the date"], [ink, flower, leaf], pal.bg, "large_print")


GENERATORS = {"mandala": mandala, "floralframe": floralframe, "labels": labels, "badges": badges, "badge": badge, "frame": frame, "dividers": dividers}


from . import trends3 as _t3  # noqa: E402
STYLES["number_2027"] = "2027 number designs set"
GENERATORS["number_2027"] = _t3.number_2027
STYLES["label_kit"] = "Heading labels and text frames kit"
GENERATORS["label_kit"] = _t3.label_kit


from . import trends4 as _t4  # noqa: E402
STYLES["scallop_frames"] = "Retro scalloped frames"
GENERATORS["scallop_frames"] = _t4.scallop_frames


from . import trends5 as _t5  # noqa: E402
STYLES["gothic_frames"] = "Gothic arch window frames"
GENERATORS["gothic_frames"] = _t5.gothic_frames
STYLES["lace_hearts"] = "Lace heart frames"
GENERATORS["lace_hearts"] = _t5.lace_hearts

from . import retro3d as _r3  # noqa: E402,F401  (loaded first: its parts import each other)
from . import geoart60 as _g60  # noqa: E402
GENERATORS["gothic_frames"] = _g60.gothic_windows
GENERATORS["lace_hearts"] = _g60.lace_set
STYLES["nouveau_frames"] = "Art nouveau frames"
GENERATORS["nouveau_frames"] = _g60.nouveau_frames
