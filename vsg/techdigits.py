"""Drawn digit lettering for year styles, so nothing comes from a font file: techno (chamfered strokes), seven
segment display, dot matrix, pixel blocks, neon tube (double-line outline) and rounded pill strokes. Plus a
future-year picker. All flat color: glows are stacked strokes mixed toward the background."""
import datetime
import math

from .core import Shape, polygon, rect, circle, mix

FONTS = ["techno", "segment", "dotmatrix", "pixel", "tube", "rounded"]

# ---------------------------------------------------------------- years
MILESTONES = [2030, 2035, 2040, 2050]


def future_year(rng):
    """A year that is still ahead: usually the next one, sometimes a few years on or a milestone (2030, 2050...)."""
    nxt = datetime.date.today().year + 1
    r = rng.random()
    if r < 0.55:
        return nxt
    if r < 0.85:
        return nxt + rng.randint(1, 8)
    return rng.choice([y for y in MILESTONES if y > nxt] or [nxt + 10])


# ---------------------------------------------------------------- shapes of the digits
# polylines on a box 1 wide, 1.6 tall (techno, tube, rounded)
STROKES = {
    "0": [[(0, 0), (1, 0), (1, 1.6), (0, 1.6), (0, 0)]],
    "1": [[(0.25, 0.25), (0.6, 0), (0.6, 1.6)]],
    "2": [[(0, 0), (1, 0), (1, 0.8), (0, 0.8), (0, 1.6), (1, 1.6)]],
    "3": [[(0, 0), (1, 0), (1, 1.6), (0, 1.6)], [(0.3, 0.8), (1, 0.8)]],
    "4": [[(0, 0), (0, 0.95), (1, 0.95)], [(0.78, 0.35), (0.78, 1.6)]],
    "5": [[(1, 0), (0, 0), (0, 0.75), (1, 0.75), (1, 1.6), (0, 1.6)]],
    "6": [[(1, 0), (0, 0), (0, 1.6), (1, 1.6), (1, 0.8), (0, 0.8)]],
    "7": [[(0, 0), (1, 0), (1, 1.6)]],
    "8": [[(0, 0), (1, 0), (1, 1.6), (0, 1.6), (0, 0)], [(0, 0.8), (1, 0.8)]],
    "9": [[(1, 0.8), (0, 0.8), (0, 0), (1, 0), (1, 1.6), (0, 1.6)]],
}
# seven segments: a top, b upper right, c lower right, d bottom, e lower left, f upper left, g middle
SEGS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
        "8": "abcdefg", "9": "abfgcd"}
# 5 x 7 bitmaps (dot matrix, pixel)
BITS = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
}


def _chamfer(pts, c, closed):
    """Cut every corner of a polyline by c."""
    if closed:
        pts = pts[:-1]
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        if not closed and i in (0, n - 1):
            out.append(p)
            continue
        a, b = pts[i - 1], pts[(i + 1) % n]
        la, lb = math.hypot(p[0] - a[0], p[1] - a[1]) or 1, math.hypot(b[0] - p[0], b[1] - p[1]) or 1
        k = min(c, la / 2.5, lb / 2.5)
        out.append((p[0] + (a[0] - p[0]) / la * k, p[1] + (a[1] - p[1]) / la * k))
        out.append((p[0] + (b[0] - p[0]) / lb * k, p[1] + (b[1] - p[1]) / lb * k))
    if closed:
        out.append(out[0])
    return out


def width(text, h, font):
    """How wide text comes out at height h in font."""
    adv = {"techno": 1.45, "tube": 1.5, "rounded": 1.5, "segment": 1.55, "dotmatrix": 1.2, "pixel": 1.2}[font]
    unit = {"techno": h / 1.6, "tube": h / 1.6, "rounded": h / 1.6, "segment": h / 1.6, "dotmatrix": h / 7 * 5 / 5 * 1.0,
            "pixel": h / 7}[font]
    if font in ("dotmatrix", "pixel"):
        return len(text) * 6 * unit - unit
    return len(text) * adv * unit - (adv - 1) * unit


def draw(doc, layer, text, cx, cy, h, col, bg, font="techno", rng=None, slashed=False, glow=1.0):
    """Draw text (digits) centered on (cx, cy), h tall, in one of FONTS. Returns its width."""
    w = width(text, h, font)
    x0 = cx - w / 2
    hi = mix(col, "#FFFFFF", 0.55)
    if font in ("techno", "tube", "rounded"):
        u = h / 1.6
        lw = h * {"techno": 0.13, "tube": 0.15, "rounded": 0.16}[font]
        strokes = []
        x = x0
        for ch in text:
            for line in STROKES.get(ch, []):
                closed = line[0] == line[-1]
                pts = [(x + px * u, cy - h / 2 + py * u) for px, py in line]
                strokes.append((_chamfer(pts, u * 0.28, closed) if font == "techno" else _chamfer(pts, u * 0.45, closed)
                                if font == "rounded" else pts, closed))
            if ch == "0" and slashed:
                strokes.append(([(x + u * 0.75, cy - h * 0.3), (x + u * 0.25, cy + h * 0.3)], False))
            x += u * {"techno": 1.45, "tube": 1.5, "rounded": 1.5}[font]
        join = "miter" if font == "techno" else "round"
        cap = "butt" if font == "techno" else "round"
        for wmul, t in ((3.2, 0.12), (2.0, 0.28), (1.35, 0.55)):
            if glow <= 0:
                break
            for s, _c in strokes:
                doc.add(layer, Shape(polygon(s, closed=False), stroke=mix(bg, col, t * glow), width=lw * wmul, cap="round", join="round"))
        for s, _c in strokes:
            doc.add(layer, Shape(polygon(s, closed=False), stroke=col, width=lw, cap=cap, join=join))
        for s, _c in strokes:
            if font == "tube":                                 # hollow tube: a dark core leaves two bright edges
                doc.add(layer, Shape(polygon(s, closed=False), stroke=mix(bg, col, 0.25), width=lw * 0.5, cap=cap, join=join))
                doc.add(layer, Shape(polygon(s, closed=False), stroke=hi, width=lw * 0.12, cap=cap, join=join))
            else:
                doc.add(layer, Shape(polygon(s, closed=False), stroke=hi, width=lw * 0.32, cap=cap, join=join))
        return w
    if font == "segment":
        u = h / 1.6
        t = h * 0.11
        slant = 0.08
        ghost = mix(bg, col, 0.12)
        cells = []
        x = x0
        for ch in text:
            on = SEGS.get(ch, "")
            for seg in "abcdefg":
                pts = [(px - (py - cy) * slant, py) for px, py in _segment(seg, x, cy - h / 2, u, h, t)]
                cells.append((pts, seg in on))
            x += u * 1.55
        for pts, lit in cells:                                 # unlit segments, then a narrow rim of glow, then lit ones
            if not lit:
                doc.add(layer, Shape(polygon(pts), fill=ghost))
        if glow > 0:
            for pts, lit in cells:
                if lit:
                    doc.add(layer, Shape(polygon(pts), stroke=mix(bg, col, 0.3 * glow), width=t * 0.45, join="round"))
        for pts, lit in cells:
            if lit:
                doc.add(layer, Shape(polygon(pts), fill=col))
                mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
                doc.add(layer, Shape(polygon([(mx * 0.5 + px * 0.5, my * 0.5 + py * 0.5) for px, py in pts]), fill=hi))
        return w
    # dotmatrix / pixel: 5 x 7 cells
    c = h / 7
    ghost = mix(bg, col, 0.1)
    x = x0
    for ch in text:
        rows = BITS.get(ch, ["00000"] * 7)
        for r, row in enumerate(rows):
            for k, bit in enumerate(row):
                px, py = x + k * c, cy - h / 2 + r * c
                lit = bit == "1"
                if font == "dotmatrix":
                    if lit and glow > 0:
                        doc.add(layer, Shape(circle(px + c / 2, py + c / 2, c * 0.62), fill=mix(bg, col, 0.25 * glow)))
                    doc.add(layer, Shape(circle(px + c / 2, py + c / 2, c * 0.38), fill=col if lit else ghost))
                    if lit:
                        doc.add(layer, Shape(circle(px + c * 0.42, py + c * 0.42, c * 0.13), fill=hi))
                elif lit:
                    if glow > 0:
                        doc.add(layer, Shape(rect(px - c * 0.12, py - c * 0.12, c * 1.24, c * 1.24), fill=mix(bg, col, 0.3 * glow)))
                    doc.add(layer, Shape(rect(px + c * 0.05, py + c * 0.05, c * 0.9, c * 0.9), fill=col))
                    doc.add(layer, Shape(rect(px + c * 0.05, py + c * 0.05, c * 0.9, c * 0.25), fill=hi))
        x += 6 * c
    return w


def _segment(seg, x, top, u, h, t):
    """The hexagon of one display segment."""
    w = u
    half = t / 2
    if seg in "adg":
        y = {"a": top + half, "g": top + h / 2, "d": top + h - half}[seg]
        x0, x1 = x + half * 1.3, x + w - half * 1.3
        return [(x0, y), (x0 + half, y - half), (x1 - half, y - half), (x1, y), (x1 - half, y + half), (x0 + half, y + half)]
    xx = x + (w - half if seg in "bc" else half)
    y0, y1 = (top + half * 1.3, top + h / 2 - half * 0.3) if seg in "bf" else (top + h / 2 + half * 0.3, top + h - half * 1.3)
    return [(xx, y0), (xx + half, y0 + half), (xx + half, y1 - half), (xx, y1), (xx - half, y1 - half), (xx - half, y0 + half)]
