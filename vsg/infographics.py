"""Infographic elements with no text: step/process, timeline, circular diagram
and chart sets. Text areas are shown as placeholder bars buyers replace."""
import math

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, arc, shade, mix, contrast, luminance
from .params import get, S, items
from . import icons

STYLES = {
    "steps": "Step / process",
    "timeline": "Timeline",
    "circular": "Circular diagram",
    "options": "Option list",
    "charts": "Chart set",
}

ICON_POOL = ["target", "bulb", "chart", "gear", "user", "briefcase", "globe", "chat", "trend", "shield", "clock", "calendar",
             "mail", "search", "laptop", "cloudup", "database", "nodes", "wallet", "coins", "flag", "check", "file"]


def _sector(cx, cy, R, r, a0, a1):
    p = arc(cx, cy, R, a0, a1)
    p.L(cx + r * math.cos(a1), cy + r * math.sin(a1))
    arc(cx, cy, r, a1, a0, path=p, move=False)
    return p.Z()


def _icon(doc, name, cx, cy, size, color, knob_fill):
    s = size / 24
    for role, p in icons.icon(name):
        p2 = p.scale(s).translate(cx - 12 * s, cy - 12 * s)
        if role == "knob":
            doc.add("Icons", Shape(p2, fill=knob_fill, stroke=color, width=1.7 * s))
        else:
            doc.add("Icons", Shape(p2, stroke=color, width=1.7 * s))


def _bars(doc, x, y, w, lh, n, col, align="left"):
    """Placeholder text lines."""
    for i in range(n):
        ww = w * (1.0 if i < n - 1 else 0.6)
        xx = x if align == "left" else (x + (w - ww) / 2 if align == "center" else x + w - ww)
        doc.add("Text placeholders", Shape(rounded_rect(xx, y + i * lh * 1.9, ww, lh, lh / 2), fill=col))


def _setup(rng, pal, n):
    cols = pal.colors[:]
    rng.shuffle(cols)
    seq = [cols[i % len(cols)] for i in range(n)]
    ph = mix(pal.ink(), pal.bg, 0.78)
    names = ICON_POOL[:]
    rng.shuffle(names)
    return seq, ph, names[:n]


def _light_on(col, bg):
    return "#FFFFFF" if contrast("#FFFFFF", col) >= contrast("#222222", col) else "#222222"


def _info(style, subject, motifs, n, colors, bg):
    return {"kind": "infographic", "style": style, "subject": subject, "motifs": motifs, "count": n,
            "tags": ["infographic", "template", "business", "presentation", "diagram", "data visualization"],
            "colors": colors, "bg": bg, "size_class": "large_digital"}


def steps(rng, W, H, pal):
    n = items(rng.choice([3, 4, 5, 6]))
    seq, ph, names = _setup(rng, pal, n)
    doc = Doc(W, H, pal.bg)
    m = W * 0.07 * get().margin
    variant = rng.choice(["chevron", "circles", "stairs"])
    cw = (W - 2 * m) / n
    cy = H * 0.42
    for i in range(n):
        x0 = m + i * cw
        col = seq[i]
        on = _light_on(col, pal.bg)
        if variant == "chevron":
            h = S(min(cw * 0.55, H * 0.22))
            tip = h * 0.35
            pts = [(x0, cy - h / 2), (x0 + cw - tip, cy - h / 2), (x0 + cw, cy), (x0 + cw - tip, cy + h / 2), (x0, cy + h / 2)]
            if i > 0:
                pts.insert(5, (x0 + tip, cy))
            doc.add("Steps", Shape(polygon(pts), fill=col))
            _icon(doc, names[i], x0 + cw / 2 - tip * 0.1, cy, h * 0.5, on, col)
        elif variant == "circles":
            r = S(min(cw * 0.32, H * 0.13))
            if i < n - 1:
                doc.add("Connectors", Shape(polygon([(x0 + cw / 2 + r, cy), (x0 + cw * 1.5 - r, cy)], closed=False),
                                            stroke=ph, width=r * 0.08, cap="round"))
            doc.add("Steps", Shape(circle(x0 + cw / 2, cy, r), fill=col))
            doc.add("Steps", Shape(circle(x0 + cw / 2, cy, r * 0.82), stroke=pal.bg, width=r * 0.05))
            _icon(doc, names[i], x0 + cw / 2, cy, r * 0.95, on, col)
        else:
            bh = H * (0.12 + 0.36 * (i + 1) / n) * get().scale
            by = H * 0.68 - bh
            doc.add("Steps", Shape(rounded_rect(x0 + cw * 0.12, by, cw * 0.76, bh, cw * 0.06), fill=col))
            _icon(doc, names[i], x0 + cw / 2, by + cw * 0.38, cw * 0.36, on, col)
        ty = H * (0.62 if variant != "stairs" else 0.74)
        _bars(doc, x0 + cw * 0.15, ty, cw * 0.7, H * 0.018, 3, ph, "center")
    return doc, _info("steps", f"{n} Step Process", ["steps", "process", "workflow", f"{n} steps", "stages"], n, seq, pal.bg)


def timeline(rng, W, H, pal):
    n = items(rng.choice([4, 5, 6]))
    seq, ph, names = _setup(rng, pal, n)
    doc = Doc(W, H, pal.bg)
    m = max(W * 0.08 * get().margin, 0.42 * W / (n - 0.2))
    cy = H / 2
    lw = H * 0.012
    doc.add("Line", Shape(polygon([(m * 0.6, cy), (W - m * 0.6, cy)], closed=False), stroke=ph, width=lw, cap="round"))
    step = (W - 2 * m) / (n - 1)
    r = S(min(step * 0.22, H * 0.07))
    for i in range(n):
        x = m + i * step
        col = seq[i]
        up = i % 2 == 0
        doc.add("Nodes", Shape(circle(x, cy, r * 0.55), fill=col, stroke=pal.bg, width=r * 0.12))
        stem_end = cy - H * 0.13 if up else cy + H * 0.13
        doc.add("Line", Shape(polygon([(x, cy - r * 0.6 if up else cy + r * 0.6), (x, stem_end)], closed=False), stroke=col, width=lw * 0.6))
        icy = stem_end - r if up else stem_end + r
        doc.add("Badges", Shape(circle(x, icy, r), fill=col))
        _icon(doc, names[i], x, icy, r * 1.05, _light_on(col, pal.bg), col)
        ty = icy - r * 1.4 - H * 0.08 if up else icy + r * 1.4
        _bars(doc, x - step * 0.36, ty, step * 0.72, H * 0.016, 3, ph, "center")
    return doc, _info("timeline", f"{n} Step Timeline", ["timeline", "milestones", "roadmap", "history", "progress"], n, seq, pal.bg)


def circular(rng, W, H, pal):
    n = items(rng.choice([3, 4, 5, 6, 8]))
    seq, ph, names = _setup(rng, pal, n)
    doc = Doc(W, H, pal.bg)
    cx, cy = W / 2, H / 2
    R = S(min(W, H) * 0.3)
    r = R * rng.uniform(0.45, 0.6)
    gap = 0.04
    a_off = -math.pi / 2
    for i in range(n):
        a0 = a_off + i * math.tau / n + gap / 2
        a1 = a_off + (i + 1) * math.tau / n - gap / 2
        col = seq[i]
        doc.add("Segments", Shape(_sector(cx, cy, R, r, a0, a1), fill=col))
        am = (a0 + a1) / 2
        rm = (R + r) / 2
        _icon(doc, names[i], cx + rm * math.cos(am), cy + rm * math.sin(am), (R - r) * 0.5, _light_on(col, pal.bg), col)
        lx, ly = cx + R * 1.28 * math.cos(am), cy + R * 1.15 * math.sin(am)
        bw = min(W * 0.16, (W / 2 - R) * 0.8)
        align = "left" if math.cos(am) > 0.2 else ("right" if math.cos(am) < -0.2 else "center")
        bx = lx if align == "left" else (lx - bw if align == "right" else lx - bw / 2)
        _bars(doc, bx, ly - H * 0.02, bw, H * 0.014, 2, ph, align)
    doc.add("Center", Shape(circle(cx, cy, r * 0.82), fill=mix(pal.ink(), pal.bg, 0.88)))
    _icon(doc, "target", cx, cy, r * 0.7, pal.ink(), pal.bg)
    return doc, _info("circular", f"{n} Part Circular Diagram", ["circular diagram", "cycle", "donut chart", f"{n} options", "segments"], n, seq, pal.bg)


def options(rng, W, H, pal):
    n = items(rng.choice([3, 4, 5]))
    seq, ph, names = _setup(rng, pal, n)
    doc = Doc(W, H, pal.bg)
    m = H * 0.1 * get().margin
    rh = (H - 2 * m) / n
    x0, x1 = W * 0.18, W * 0.82
    for i in range(n):
        y = m + i * rh + rh * 0.12
        h = rh * 0.76
        col = seq[i]
        doc.add("Rows", Shape(rounded_rect(x0, y, x1 - x0, h, h / 2), fill=mix(col, pal.bg, 0.8)))
        doc.add("Rows", Shape(circle(x0 + h / 2, y + h / 2, h * 0.62), fill=col))
        _icon(doc, names[i], x0 + h / 2, y + h / 2, h * 0.6, _light_on(col, pal.bg), col)
        _bars(doc, x0 + h * 1.4, y + h * 0.3, (x1 - x0) - h * 2, h * 0.11, 2, mix(col, pal.bg, 0.35))
    return doc, _info("options", f"{n} Option List", ["options", "list", "menu", f"{n} options", "banner"], n, seq, pal.bg)


def charts(rng, W, H, pal):
    seq, ph, names = _setup(rng, pal, 6)
    doc = Doc(W, H, pal.bg)
    m = min(W, H) * 0.06 * get().margin
    cw, chh = (W - 3 * m) / 2, (H - 3 * m) / 2
    card = mix(pal.ink(), pal.bg, 0.93)
    for k in range(4):
        x0 = m + (k % 2) * (cw + m)
        y0 = m + (k // 2) * (chh + m)
        doc.add("Cards", Shape(rounded_rect(x0, y0, cw, chh, min(cw, chh) * 0.05), fill=card))
        px, py, pw, phh = x0 + cw * 0.1, y0 + chh * 0.15, cw * 0.8, chh * 0.7
        kind = ["bars", "donut", "line", "progress"][k]
        if kind == "bars":
            nb = rng.randint(5, 8)
            bw = pw / nb
            for i in range(nb):
                h = phh * rng.uniform(0.25, 1.0)
                doc.add("Charts", Shape(rounded_rect(px + i * bw + bw * 0.18, py + phh - h, bw * 0.64, h, bw * 0.12), fill=seq[i % 3]))
        elif kind == "donut":
            cx, cy = px + pw * 0.35, py + phh / 2
            R = min(pw * 0.35, phh / 2)
            vals = [rng.uniform(1, 3) for _ in range(rng.randint(3, 5))]
            tot = sum(vals)
            a = -math.pi / 2
            for i, v in enumerate(vals):
                b = a + math.tau * v / tot
                doc.add("Charts", Shape(_sector(cx, cy, R, R * 0.58, a, b - 0.02), fill=seq[i % len(seq)]))
                a = b
            for i in range(len(vals)):
                ly = py + phh * (0.15 + 0.2 * i)
                doc.add("Charts", Shape(circle(px + pw * 0.8, ly, phh * 0.04), fill=seq[i % len(seq)]))
                _bars(doc, px + pw * 0.86, ly - phh * 0.02, pw * 0.14, phh * 0.04, 1, ph)
        elif kind == "line":
            npnt = rng.randint(6, 9)
            pts = [(px + pw * i / (npnt - 1), py + phh * (0.85 - 0.6 * (i / (npnt - 1)) + rng.uniform(-0.15, 0.15))) for i in range(npnt)]
            area = polygon(pts + [(px + pw, py + phh), (px, py + phh)])
            doc.add("Charts", Shape(area, fill=mix(seq[0], card, 0.7)))
            doc.add("Charts", Shape(polygon(pts, closed=False), stroke=seq[0], width=phh * 0.02))
            for (x, y) in pts:
                doc.add("Charts", Shape(circle(x, y, phh * 0.025), fill=card, stroke=seq[0], width=phh * 0.012))
        else:
            for i in range(4):
                y = py + phh * (0.1 + 0.24 * i)
                h = phh * 0.07
                doc.add("Charts", Shape(rounded_rect(px, y, pw, h, h / 2), fill=mix(seq[i % 3], card, 0.75)))
                doc.add("Charts", Shape(rounded_rect(px, y, pw * rng.uniform(0.25, 0.95), h, h / 2), fill=seq[i % 3]))
    return doc, _info("charts", "Business Chart Set", ["charts", "graphs", "dashboard", "statistics", "bar chart", "donut chart", "line graph"],
                      4, seq[:3], pal.bg)


GENERATORS = {"steps": steps, "timeline": timeline, "circular": circular, "options": options, "charts": charts}
