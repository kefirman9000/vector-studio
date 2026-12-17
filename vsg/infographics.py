"""Infographic elements with no text: step/process, timeline, circular diagram
and chart sets. Text areas are shown as placeholder bars buyers replace."""
import math

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, arc, shade, mix, contrast, luminance, smooth_area, smooth_open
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


CHART_KINDS = ["bars", "hbars", "stacked", "grouped", "donut", "pie", "line", "lines", "area", "progress", "gauge", "rings",
               "bubbles", "funnel", "kpi", "heatmap", "radar"]
CHART_NAMES = {"bars": "bar chart", "hbars": "horizontal bar chart", "stacked": "stacked bar chart", "grouped": "grouped bar chart",
               "donut": "donut chart", "pie": "pie chart", "line": "line graph", "lines": "line graph", "area": "area chart",
               "progress": "progress bars", "gauge": "gauge", "rings": "progress rings", "bubbles": "bubble chart",
               "funnel": "funnel chart", "kpi": "kpi cards", "heatmap": "heatmap", "radar": "radar chart"}


def _smooth(pts):
    from .core import smooth_open
    return smooth_open(pts)


def draw_chart(doc, rng, kind, px, py, pw, phh, seq, card, ph, round_=True):
    """One chart with no text in the box (px, py, pw, phh)."""
    add = lambda shp, **kw: doc.add("Charts", Shape(shp, **kw))     # noqa: E731
    lw = min(pw, phh) * 0.018
    if kind in ("bars", "grouped", "stacked"):
        nb = rng.randint(4, 8) if kind != "grouped" else rng.randint(3, 5)
        bw = pw / nb
        for i in range(nb):
            if kind == "bars":
                h = phh * rng.uniform(0.25, 1.0)
                add(rounded_rect(px + i * bw + bw * 0.18, py + phh - h, bw * 0.64, h, bw * 0.12 if round_ else 0), fill=seq[i % 3])
            elif kind == "grouped":
                k = rng.choice([2, 3]) if i == 0 else k
                for j in range(k):
                    h = phh * rng.uniform(0.25, 1.0)
                    w = bw * 0.7 / k
                    add(rounded_rect(px + i * bw + bw * 0.15 + j * w, py + phh - h, w * 0.86, h, w * 0.2 if round_ else 0), fill=seq[j])
            else:
                tot = phh * rng.uniform(0.45, 1.0)
                y = py + phh
                parts = [rng.uniform(1, 3) for _ in range(3)]
                for j, pv in enumerate(parts):
                    h = tot * pv / sum(parts)
                    add(rect(px + i * bw + bw * 0.2, y - h, bw * 0.6, h), fill=seq[j])
                    y -= h
        add(rect(px, py + phh, pw, lw * 0.6), fill=ph)
    elif kind == "hbars":
        n = rng.randint(4, 7)
        bh = phh / n
        for i in range(n):
            w = pw * 0.75 * rng.uniform(0.25, 1.0)
            _bars(doc, px, py + i * bh + bh * 0.3, pw * 0.18, bh * 0.16, 1, ph)
            add(rounded_rect(px + pw * 0.24, py + i * bh + bh * 0.2, w, bh * 0.6, bh * 0.3 if round_ else 0), fill=seq[i % 3])
    elif kind in ("donut", "pie", "gauge"):
        cx, cy = px + pw * 0.35, py + phh / 2
        R = min(pw * 0.33, phh / 2)
        vals = [rng.uniform(1, 3) for _ in range(rng.randint(3, 5))]
        tot = sum(vals)
        if kind == "gauge":
            cy = py + phh * 0.7
            R = min(pw * 0.33, phh * 0.62)
            a0, span = math.pi, math.pi
        else:
            a0, span = -math.pi / 2, math.tau
        a = a0
        inner = 0.0 if kind == "pie" else (0.62 if kind == "gauge" else 0.58)
        gap = 0.02 if kind != "pie" else 0.0
        for i, v in enumerate(vals):
            b = a + span * v / tot
            if inner:
                add(_sector(cx, cy, R, R * inner, a, b - gap), fill=seq[i % len(seq)])
            else:
                p = Path().M(cx, cy).L(cx + R * math.cos(a), cy + R * math.sin(a))
                arc(cx, cy, R, a, b, path=p, move=False)
                add(p.Z(), fill=seq[i % len(seq)], stroke=card, width=lw * 0.6)
            a = b
        if kind == "gauge":
            t = rng.uniform(0.15, 0.85)
            na = math.pi + t * math.pi
            add(polygon([(cx + R * 0.82 * math.cos(na), cy + R * 0.82 * math.sin(na)),
                         (cx + R * 0.06 * math.cos(na + math.pi / 2), cy + R * 0.06 * math.sin(na + math.pi / 2)),
                         (cx + R * 0.06 * math.cos(na - math.pi / 2), cy + R * 0.06 * math.sin(na - math.pi / 2))]), fill=ph)
            add(circle(cx, cy, R * 0.09), fill=shade(ph, -0.3))
        for i in range(len(vals)):
            ly = py + phh * (0.15 + 0.18 * i)
            add(circle(px + pw * 0.78, ly, phh * 0.035), fill=seq[i % len(seq)])
            _bars(doc, px + pw * 0.84, ly - phh * 0.018, pw * 0.16, phh * 0.036, 1, ph)
    elif kind in ("line", "lines", "area"):
        for g in range(int(pw / (pw / 5)) + 1):     # light grid
            add(rect(px, py + phh * g / 5, pw, lw * 0.35), fill=mix(ph, card, 0.55))
        series = 1 if kind == "line" else rng.randint(2, 3)
        npnt = rng.randint(6, 12)
        smooth = rng.random() < 0.5
        if kind == "area":                          # a real stack: each band sits on the one below, fills follow the lines
            bottom = py + phh
            acc_h = [0.0] * npnt
            layers = []
            for k in range(series):
                lvl = rng.uniform(0.12, 0.28)
                th = []
                for i in range(npnt):
                    lvl = min(0.3, max(0.06, lvl + rng.uniform(-0.07, 0.07)))
                    th.append(lvl)
                top = [acc_h[i] + th[i] for i in range(npnt)]
                layers.append((list(acc_h), top))
                acc_h = top
            peak = max(acc_h) or 1
            fit = 0.92 / peak
            X = [px + pw * i / (npnt - 1) for i in range(npnt)]
            for k, (lo, hi) in enumerate(layers):
                upper = [(X[i], bottom - phh * hi[i] * fit) for i in range(npnt)]
                lower = [(X[i], bottom - phh * lo[i] * fit) for i in range(npnt)]
                if smooth:
                    fill = smooth_area(upper, (), lower[::-1]) if k else smooth_area(upper, [(px + pw, bottom), (px, bottom)])
                else:
                    fill = polygon(upper + (lower[::-1] if k else [(px + pw, bottom), (px, bottom)]))
                add(fill, fill=mix(seq[k], card, 0.35 + 0.12 * k))
            for k, (lo, hi) in enumerate(layers):
                upper = [(X[i], bottom - phh * hi[i] * fit) for i in range(npnt)]
                add(smooth_open(upper) if smooth else polygon(upper, closed=False), stroke=seq[k], width=phh * 0.014)
            series = 0
        for k in range(series):
            lvl = rng.uniform(0.2, 0.7)
            pts = []
            for i in range(npnt):
                lvl = min(0.95, max(0.05, lvl + rng.uniform(-0.2, 0.22)))
                pts.append((px + pw * i / (npnt - 1), py + phh * (1 - lvl)))
            if k == 0 and series == 1:
                add(polygon(pts + [(px + pw, py + phh), (px, py + phh)]) if not smooth else
                    smooth_area(pts, [(px + pw, py + phh), (px, py + phh)]), fill=mix(seq[0], card, 0.7))
            line = _smooth(pts) if smooth else polygon(pts, closed=False)
            add(line, stroke=seq[k], width=phh * 0.018)
            if not smooth and kind == "line":
                for (x, y) in pts:
                    add(circle(x, y, phh * 0.022), fill=card, stroke=seq[0], width=phh * 0.012)
    elif kind == "progress":
        n = rng.randint(3, 5)
        for i in range(n):
            y = py + phh * (0.08 + 0.85 * i / n)
            h = phh * 0.07
            add(rounded_rect(px, y, pw, h, h / 2 if round_ else 0), fill=mix(seq[i % 3], card, 0.75))
            add(rounded_rect(px, y, pw * rng.uniform(0.25, 0.95), h, h / 2 if round_ else 0), fill=seq[i % 3])
    elif kind == "rings":
        n = rng.randint(2, 4)
        R = min(pw / n * 0.4, phh * 0.36)
        for i in range(n):
            cx, cy = px + pw * (i + 0.5) / n, py + phh * 0.42
            t = rng.uniform(0.2, 0.95)
            add(_sector(cx, cy, R, R * 0.78, 0, math.tau - 0.001), fill=mix(seq[i % 3], card, 0.78))
            add(_sector(cx, cy, R, R * 0.78, -math.pi / 2, -math.pi / 2 + math.tau * t), fill=seq[i % 3])
            _bars(doc, cx - R * 0.45, cy - R * 0.08, R * 0.9, R * 0.16, 1, ph, align="center")
            _bars(doc, cx - R * 0.6, py + phh * 0.88, R * 1.2, phh * 0.05, 1, ph, align="center")
    elif kind == "bubbles":
        add(rect(px, py + phh, pw, lw * 0.6), fill=ph)
        add(rect(px, py, lw * 0.6, phh), fill=ph)
        for i in range(rng.randint(7, 13)):
            r = min(pw, phh) * rng.uniform(0.03, 0.11)
            x, y = px + rng.uniform(r, pw - r), py + rng.uniform(r, phh - r)
            add(circle(x, y, r), fill=mix(seq[i % 3], card, 0.25))
    elif kind == "funnel":
        n = rng.randint(4, 6)
        h = phh / n
        for i in range(n):
            w0 = pw * 0.9 * (1 - i / n * 0.75)
            w1 = pw * 0.9 * (1 - (i + 1) / n * 0.75)
            cx = px + pw * 0.45
            y = py + i * h
            add(polygon([(cx - w0 / 2, y), (cx + w0 / 2, y), (cx + w1 / 2, y + h * 0.9), (cx - w1 / 2, y + h * 0.9)]), fill=seq[i % len(seq)])
    elif kind == "kpi":
        n = 3 if pw > phh * 1.4 else 2
        for i in range(n):
            x = px + pw * i / n
            w = pw / n * 0.88
            add(rounded_rect(x, py + phh * 0.1, w, phh * 0.8, min(w, phh) * 0.08), fill=mix(seq[i % 3], card, 0.82))
            _bars(doc, x + w * 0.12, py + phh * 0.22, w * 0.5, phh * 0.06, 1, ph)
            _bars(doc, x + w * 0.12, py + phh * 0.4, w * 0.7, phh * 0.13, 1, seq[i % 3])
            sp = [(x + w * (0.12 + 0.76 * j / 7), py + phh * (0.78 - 0.16 * rng.random() - 0.02 * j)) for j in range(8)]
            add(polygon(sp, closed=False), stroke=seq[i % 3], width=phh * 0.015)
    elif kind == "heatmap":
        cols_, rows_ = rng.randint(7, 12), rng.randint(4, 6)
        cw_, ch_ = pw / cols_, phh / rows_
        for i in range(cols_):
            for j in range(rows_):
                t = rng.random()
                add(rounded_rect(px + i * cw_ + cw_ * 0.08, py + j * ch_ + ch_ * 0.08, cw_ * 0.84, ch_ * 0.84, min(cw_, ch_) * 0.15),
                    fill=mix(seq[0], card, 0.1 + 0.8 * t))
    else:   # radar
        cx, cy = px + pw / 2, py + phh / 2
        R = min(pw, phh) * 0.46
        n = rng.randint(5, 7)
        for k in (1.0, 0.66, 0.33):
            add(polygon([(cx + R * k * math.cos(-math.pi / 2 + i * math.tau / n), cy + R * k * math.sin(-math.pi / 2 + i * math.tau / n)) for i in range(n)]),
                stroke=mix(ph, card, 0.3), width=lw * 0.5)
        for j in range(rng.randint(1, 2)):
            pts = [(cx + R * rng.uniform(0.35, 1.0) * math.cos(-math.pi / 2 + i * math.tau / n),
                    cy + R * rng.uniform(0.35, 1.0) * math.sin(-math.pi / 2 + i * math.tau / n)) for i in range(n)]
            add(polygon(pts), fill=mix(seq[j], card, 0.55), stroke=seq[j], width=lw)


def charts(rng, W, H, pal):
    """A set of text-free charts on cards, in one of several grid layouts."""
    seq, ph, names = _setup(rng, pal, 6)
    doc = Doc(W, H, pal.bg)
    m = min(W, H) * 0.06 * get().margin
    g = m * rng.uniform(0.6, 1.0)
    layout = rng.choice(["2x2", "2x2", "3x2", "big_left", "big_top", "row3", "dash"])
    if layout == "3x2" and W < H:
        layout = "2x2"
    def cells_(cols, rows, x0=m, y0=m, x1=None, y1=None):
        x1 = W - m if x1 is None else x1
        y1 = H - m if y1 is None else y1
        cw, chh = (x1 - x0 - (cols - 1) * g) / cols, (y1 - y0 - (rows - 1) * g) / rows
        return [(x0 + c * (cw + g), y0 + r * (chh + g), cw, chh) for r in range(rows) for c in range(cols)]
    if layout == "2x2":
        boxes = cells_(2, 2)
    elif layout == "3x2":
        boxes = cells_(3, 2)
    elif layout == "row3":
        boxes = cells_(3, 1, y0=H * 0.25, y1=H * 0.75)
    elif layout == "big_left":
        split = W * rng.uniform(0.52, 0.62)
        boxes = [(m, m, split - m - g / 2, H - 2 * m)] + cells_(1, 2, x0=split + g / 2)
    elif layout == "big_top":
        split = H * rng.uniform(0.55, 0.62)
        boxes = [(m, m, W - 2 * m, split - m - g / 2)] + cells_(3, 1, y0=split + g / 2)
    else:    # dashboard: a row of small KPI cards over two charts
        top = H * 0.3
        boxes = cells_(3, 1, y1=top) + cells_(2, 1, y0=top + g)
    card_style = rng.choice(["fill", "fill", "outline", "none"])
    card = mix(pal.ink(), pal.bg, 0.93)
    pool = CHART_KINDS[:]
    rng.shuffle(pool)
    used = []
    round_ = rng.random() < 0.7
    for k, (x0, y0, cw, chh) in enumerate(boxes):
        r = min(cw, chh) * 0.05 if round_ else min(cw, chh) * 0.012
        if card_style == "fill":
            doc.add("Cards", Shape(rounded_rect(x0, y0, cw, chh, r), fill=card))
        elif card_style == "outline":
            doc.add("Cards", Shape(rounded_rect(x0, y0, cw, chh, r), stroke=mix(pal.ink(), pal.bg, 0.8), width=min(W, H) * 0.0025))
        surface = card if card_style == "fill" else pal.bg
        if layout == "dash" and k < 3:
            kind = "kpi"
            px, py, pw, phh = x0 + cw * 0.06, y0 + chh * 0.08, cw * 0.88, chh * 0.84
            # one KPI per card: draw only the first of draw_chart's tiles by giving it a narrow box
            _bars(doc, px, py + phh * 0.12, pw * 0.35, phh * 0.08, 1, ph)
            _bars(doc, px, py + phh * 0.35, pw * 0.5, phh * 0.17, 1, seq[k % 3])
            sp = [(px + pw * (0.6 + 0.38 * j / 7), py + phh * (0.75 - 0.4 * rng.random())) for j in range(8)]
            doc.add("Charts", Shape(polygon(sp, closed=False), stroke=seq[k % 3], width=chh * 0.02))
            continue
        kind = pool.pop() if pool else rng.choice(CHART_KINDS)
        if kind == "kpi" and cw < chh:
            kind = "bars"
        used.append(kind)
        if rng.random() < 0.6 and kind not in ("kpi",):          # a title placeholder over the chart
            _bars(doc, x0 + cw * 0.08, y0 + chh * 0.08, cw * 0.3, chh * 0.035, 1, ph)
            top = 0.2
        else:
            top = 0.12
        draw_chart(doc, rng, kind, x0 + cw * 0.08, y0 + chh * top, cw * 0.84, chh * (0.88 - top - 0.02), seq, surface, ph, round_)
    motifs = ["charts", "graphs", "dashboard", "statistics"] + [CHART_NAMES[k] for k in dict.fromkeys(used)][:5]
    return doc, _info("charts", "Business Chart Set", motifs, len(boxes), seq[:3], pal.bg)


GENERATORS = {"steps": steps, "timeline": timeline, "circular": circular, "options": options, "charts": charts}

from . import art7 as _a7i      # noqa: E402  roadmap with milestones
STYLES["roadmap"] = "Roadmap with milestones"
GENERATORS["roadmap"] = _a7i.roadmap

from . import wordcloud as _wc  # noqa: E402  themed word clouds in shapes
STYLES.update(_wc.STYLES)
GENERATORS.update(_wc.GENERATORS)

from . import mktinfo as _mk    # noqa: E402  marketing funnel, 4P mix, jigsaw puzzle, arrow timeline
STYLES.update(_mk.STYLES)
GENERATORS.update(_mk.GENERATORS)
