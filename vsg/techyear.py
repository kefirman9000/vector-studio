"""Tech year and tech banner art: the coming year loading on a HUD screen, the year in glowing digits on a circuit
board with neon corner brackets, and tech news banners (glowing tile mosaic or diagonal stripes) with copy space.
The year digits are drawn here (chamfered techno strokes), not taken from a font. Flat color only."""
import datetime
import math

from . import fonts
from .core import Doc, Shape, polygon, rect, rounded_rect, circle, mix, shade
from .params import S, count, blocked
from . import aiflow as AF

STYLES = {
    "year_loading": "The coming year loading on a futuristic HUD screen",
    "year_circuit": "The coming year in glowing digits on a circuit board",
    "tech_banner": "Tech news banner with glowing tiles or stripes and copy space",
}


def coming_year():
    """The year buyers will search for: next year from September on, this year before."""
    t = datetime.date.today()
    return t.year + 1 if t.month >= 9 else t.year


def _info(style, subject, motifs, tags, colors, bg, focus_kw, short, noun=" Background"):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs, "tags": tags, "colors": colors,
            "bg": bg, "size_class": "large_digital", "themed": True, "noun": noun, "tech": True, "focus_kw": focus_kw,
            "short_subject": short}


# ------------------------------------------------------------------ techno digits
# strokes on a box 1 wide and 1.6 tall; every inner corner gets chamfered when drawn
DIGITS = {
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


def _chamfer(pts, c, closed):
    """Cut every corner of a polyline by c: the squared-off techno look."""
    if closed:
        pts = pts[:-1]
    out = []
    n = len(pts)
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


def _digit_strokes(text, x, y, h, slashed_zero=False):
    """Polylines for text (digits only), left edge x, vertical centre y, height h. Returns (strokes, width)."""
    u = h / 1.6
    gap = u * 0.45
    strokes, cx = [], x
    for ch in text:
        for line in DIGITS.get(ch, []):
            closed = line[0] == line[-1]
            pts = [(cx + px * u, y - h / 2 + py * u) for px, py in line]
            strokes.append(_chamfer(pts, u * 0.28, closed))
        if ch == "0" and slashed_zero:
            strokes.append([(cx + u * 0.75, y - h * 0.3), (cx + u * 0.25, y + h * 0.3)])
        cx += u + gap
    return strokes, cx - gap - x


def _glow_digits(doc, layer, text, cx, cy, h, col, bg, rng, slashed=None):
    """The year in glowing techno digits, centered on (cx, cy)."""
    slashed = rng.random() < 0.3 if slashed is None else slashed
    _strokes, w = _digit_strokes(text, 0, 0, h)
    strokes, _w = _digit_strokes(text, cx - w / 2, cy, h, slashed)
    lw = h * 0.13
    for wmul, t in ((3.2, 0.12), (2.0, 0.28), (1.35, 0.55)):
        for s in strokes:
            doc.add(layer, Shape(polygon(s, closed=False), stroke=mix(bg, col, t), width=lw * wmul, cap="round", join="round"))
    for s in strokes:
        doc.add(layer, Shape(polygon(s, closed=False), stroke=col, width=lw, cap="butt", join="miter"))
        doc.add(layer, Shape(polygon(s, closed=False), stroke=mix(col, "#FFFFFF", 0.55), width=lw * 0.32, cap="butt", join="miter"))
    return w


# ------------------------------------------------------------------ HUD clutter
def _hud_clutter(doc, rng, W, H, c1, accent, bg, keep):
    """Small interface bits all over: rows of blocks, mini bar charts, waveforms, dials, dotted rows.
    keep: (x0, y0, x1, y1) left clear for the main panel."""
    m = min(W, H)
    u = m * 0.012
    kx0, ky0, kx1, ky1 = keep
    placed = []
    for _ in range(count(400, 80, 1500)):
        pw, ph = m * rng.uniform(0.06, 0.2), m * rng.uniform(0.03, 0.09)
        x, y = rng.uniform(0, W - pw), rng.uniform(0, H - ph)
        if x < kx1 and x + pw > kx0 and y < ky1 and y + ph > ky0:
            continue
        if any(x < a + aw + u and a < x + pw + u and y < b + bh + u and b < y + ph + u for a, b, aw, bh in placed):
            continue
        placed.append((x, y, pw, ph))
        dim = rng.uniform(0.35, 0.9)
        col = mix(bg, accent if rng.random() < 0.12 else c1, dim)
        kind = rng.choice(["blocks", "blocks", "bars", "wave", "dots", "frame", "lines"])
        if kind == "blocks":                                   # rows of little squares, some lit
            n = max(3, int(pw / (u * 1.6)))
            rows = max(1, int(ph / (u * 1.6)))
            for r in range(rows):
                for k in range(n):
                    if rng.random() < 0.75:
                        lit = accent if rng.random() < 0.06 else col
                        doc.add("HUD", Shape(rect(x + k * u * 1.6, y + r * u * 1.6, u * 1.1, u * 1.1), fill=lit))
        elif kind == "bars":
            n = max(4, int(pw / (u * 1.2)))
            for k in range(n):
                bh = ph * rng.uniform(0.15, 1)
                doc.add("HUD", Shape(rect(x + k * pw / n, y + ph - bh, pw / n * 0.6, bh), fill=col))
        elif kind == "wave":
            doc.add("HUD", Shape(rect(x, y, pw, ph), stroke=mix(bg, c1, 0.3), width=u * 0.2))
            pts = [(x + pw * i / 40, y + ph / 2 + ph * 0.35 * math.sin(i * rng.uniform(0.4, 0.9)) * math.sin(i / 40 * math.pi)) for i in range(41)]
            doc.add("HUD", Shape(polygon(pts, closed=False), stroke=col, width=u * 0.25))
        elif kind == "dots":
            n = max(4, int(pw / (u * 1.2)))
            for k in range(n):
                doc.add("HUD", Shape(circle(x + k * pw / n, y + ph / 2, u * rng.choice([0.25, 0.35, 0.5])), fill=col))
        elif kind == "frame":
            doc.add("HUD", Shape(rect(x, y, pw, ph), stroke=col, width=u * 0.22))
            doc.add("HUD", Shape(rect(x + u * 0.6, y + u * 0.6, pw * rng.uniform(0.2, 0.6), u * 0.6), fill=col))
        else:
            for k in range(max(2, int(ph / (u * 1.2)))):
                doc.add("HUD", Shape(rect(x, y + k * u * 1.2, pw * rng.uniform(0.3, 1), u * 0.45), fill=col))


# ------------------------------------------------------------------ 1. the year loading
def year_loading(rng, W, H, pal):
    orange = rng.random() < 0.3
    bg = rng.choice(["#040B1E", "#061229", "#050A18"])
    c1 = rng.choice(["#3FD0FF", "#38E1FF", "#4FC3F7"])
    accent = "#FF7A3D"
    digit_col = "#FFA552" if orange else mix(c1, "#FFFFFF", 0.15)
    doc = Doc(W, H, bg)
    m = min(W, H)
    year = str(coming_year())
    cx, cy = AF._focus(W, H)
    dh = S(m * rng.uniform(0.15, 0.2))
    _s, dw = _digit_strokes(year, 0, 0, dh)
    bw = max(dw * 1.25, W * 0.42)
    keep = (cx - bw * 0.62, cy - dh * 1.25, cx + bw * 0.62, cy + dh * 1.6)
    AF._halo(doc, "Glow", cx, cy, max(W, H) * 0.6, c1, bg, 0.24, 10)
    _hud_clutter(doc, rng, W, H, c1, accent, bg, keep)
    _glow_digits(doc, "Year", year, cx, cy - dh * 0.35, dh, digit_col, bg, rng)
    # the progress bar
    by, bh = cy + dh * 0.55, dh * 0.32
    done = rng.uniform(0.62, 0.95)
    lw = dh * 0.035
    for wmul, t in ((6, 0.15), (3, 0.35)):
        doc.add("Bar", Shape(rounded_rect(cx - bw / 2, by, bw, bh, bh * 0.15), stroke=mix(bg, c1, t), width=lw * wmul))
    doc.add("Bar", Shape(rounded_rect(cx - bw / 2, by, bw, bh, bh * 0.15), stroke=mix(c1, "#FFFFFF", 0.4), width=lw))
    pad = bh * 0.18
    fw = (bw - 2 * pad) * done
    doc.add("Bar", Shape(rounded_rect(cx - bw / 2 + pad, by + pad, fw, bh - 2 * pad, bh * 0.08), fill=mix(c1, "#FFFFFF", 0.35)))
    doc.add("Bar", Shape(rect(cx - bw / 2 + pad, by + pad, fw, (bh - 2 * pad) * 0.3), fill=mix(c1, "#FFFFFF", 0.7)))
    word = rng.choice(["loading...", "loading...", "loading...", "coming soon"])
    shapes, tw, _, _ = fonts.text("montserrat", word, 0, 0, dh * 0.24, None, c1, keep_case=True)
    tx = cx - bw / 2 + tw / 2
    for wmul, t in ((1.0, 1.0),):
        shapes, _w, _, _ = fonts.text("montserrat", word, tx, by + bh + dh * 0.32, dh * 0.24, None, mix(c1, "#FFFFFF", 0.3), keep_case=True)
        for sh in shapes:
            doc.add("Text", sh)
    pct = f"{int(done * 100)}%"
    shapes, _w, _, _ = fonts.text("montserrat_bold", pct, cx + bw / 2 - dh * 0.25, by + bh + dh * 0.32, dh * 0.2, None, mix(c1, "#FFFFFF", 0.3), keep_case=True)
    for sh in shapes:
        doc.add("Text", sh)
    return doc, _info("year_loading", rng.choice([
        f"{year} Loading Progress Bar on Futuristic HUD Screen, New Year Technology Concept",
        f"New Year {year} Loading Bar with Glowing Digits on Digital Interface",
        f"Futuristic {year} Loading Screen with Progress Bar and Data Panels"]),
        ["year " + year, "loading bar", "progress bar", "hud screen", "data panels"],
        ["new year", "happy new year", "countdown", "future", "upcoming year", "technology", "digital", "interface",
         "screen", "cyber", "neon", "glowing"], [c1, digit_col, accent], bg,
        focus_kw=[year, f"{year} loading", f"new year {year}"], short=f"{year} Loading Progress Bar on Futuristic Screen")


# ------------------------------------------------------------------ 2. the year on a circuit board
def _trace(doc, rng, x, y, L, col, bg, w, pads=True):
    """An orthogonal / 45-degree circuit trace from (x, y), with a round pad at each end."""
    pts = [(x, y)]
    d = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
    for _ in range(rng.randint(2, 4)):
        seg = L * rng.uniform(0.3, 1)
        x, y = x + d[0] * seg, y + d[1] * seg
        pts.append((x, y))
        if rng.random() < 0.5:                                 # a 45-degree jog
            j = L * 0.2
            s = rng.choice([-1, 1])
            x, y = x + (d[0] or s) * j, y + (d[1] or s) * j
            pts.append((x, y))
        d = (d[1], d[0]) if rng.random() < 0.5 else (-d[1], -d[0]) if d[0] == 0 else (d[1], -d[0])
    doc.add("Traces", Shape(polygon(pts, closed=False), stroke=col, width=w, join="miter"))
    if pads:
        for p in (pts[0], pts[-1]):
            doc.add("Traces", Shape(circle(p[0], p[1], w * 2.4), fill=bg))
            doc.add("Traces", Shape(circle(p[0], p[1], w * 2.4), stroke=col, width=w * 0.8))
    return pts


def _bracket(doc, x, y, s, sx, sy, col, bg, w):
    pts = [(x + sx * s, y), (x, y), (x, y + sy * s)]
    for wmul, t in ((6, 0.15), (3, 0.35)):
        doc.add("Brackets", Shape(polygon(pts, closed=False), stroke=mix(bg, col, t), width=w * wmul, cap="butt", join="miter"))
    doc.add("Brackets", Shape(polygon(pts, closed=False), stroke=col, width=w, cap="butt", join="miter"))
    doc.add("Brackets", Shape(polygon(pts, closed=False), stroke=mix(col, "#FFFFFF", 0.6), width=w * 0.35, cap="butt", join="miter"))


def year_circuit(rng, W, H, pal):
    bg = rng.choice(["#05080F", "#060B14", "#070A12"])
    c1 = rng.choice(["#9FE8FF", "#7FDBFF", "#B0F0FF"])
    trace = mix(bg, "#C9D6DF", 0.55)
    doc = Doc(W, H, bg)
    m = min(W, H)
    year = str(coming_year())
    cx, cy = AF._focus(W, H)
    dh = S(m * rng.uniform(0.2, 0.26))
    _s, dw = _digit_strokes(year, 0, 0, dh)
    AF._halo(doc, "Glow", cx, cy, max(W, H) * 0.5, c1, bg, 0.14, 10)
    # circuit traces and parts everywhere but behind the year
    w = S(m * 0.0028)
    kx0, ky0, kx1, ky1 = cx - dw * 0.7, cy - dh * 0.8, cx + dw * 0.7, cy + dh * 0.8
    for _ in range(count(70, 20, 250)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if kx0 < x < kx1 and ky0 < y < ky1 or blocked(x, y, W, H):
            continue
        col = trace if rng.random() < 0.85 else rng.choice(["#3DFF8A", "#FF3D6E", "#3FD0FF"])
        pts = _trace(doc, rng, x, y, m * rng.uniform(0.05, 0.12), col, bg, w)
        if any(kx0 < px < kx1 and ky0 < py < ky1 for px, py in pts):
            continue
        if rng.random() < 0.25:                                # a part on the trace: chip or resistor pills
            px, py = pts[len(pts) // 2]
            if rng.random() < 0.5:
                doc.add("Parts", Shape(rect(px - m * 0.02, py - m * 0.012, m * 0.04, m * 0.024), fill=bg))
                doc.add("Parts", Shape(rect(px - m * 0.02, py - m * 0.012, m * 0.04, m * 0.024), stroke=col, width=w))
            else:
                for k in range(4):
                    doc.add("Parts", Shape(rounded_rect(px - m * 0.03 + k * m * 0.016, py - m * 0.008, m * 0.012, m * 0.016, m * 0.006), stroke=col, width=w * 0.8))
    # neon corner brackets
    neon = ["#FF2FB3", "#FFE14D", "#3FD0FF", "#7A5CFF"]
    rng.shuffle(neon)
    corners = [(W * 0.08, H * 0.2, 1, -1), (W * 0.6, H * 0.08, 1, 1), (W * 0.88, H * 0.72, -1, 1), (W * 0.25, H * 0.9, 1, -1)]
    for (x, y, sx, sy), col in zip(rng.sample(corners, rng.randint(2, 4)), neon):
        if not blocked(x, y, W, H):
            _bracket(doc, x, y, m * rng.uniform(0.07, 0.12), sx, sy, col, bg, S(m * 0.007))
    _glow_digits(doc, "Year", year, cx, cy, dh, c1, bg, rng, slashed=False)
    return doc, _info("year_circuit", rng.choice([
        f"{year} Glowing Digits on Dark Circuit Board with Neon Corner Brackets",
        f"New Year {year} Technology Background, Futuristic Digits over Electronic Circuits",
        f"Futuristic {year} Number with Circuit Board Traces and Glowing Neon Accents"]),
        ["year " + year, "circuit board", "neon brackets", "glowing digits", "electronic traces"],
        ["new year", "happy new year", "technology", "future", "digital", "electronics", "cyber", "innovation",
         "upcoming year", "hardware", "neon"], [c1, trace] + neon[:1], bg,
        focus_kw=[year, f"{year} technology", f"new year {year}"], short=f"{year} Glowing Digits on Circuit Board")


# ------------------------------------------------------------------ 3. tech news banner
def tech_banner(rng, W, H, pal):
    tiles = rng.random() < 0.65
    m = min(W, H)
    if tiles:
        bg = rng.choice(["#0A0F5C", "#0B1A6B", "#120B5E"])
        c1, c2 = rng.choice([("#3D6BFF", "#7FDBFF"), ("#5B4BFF", "#FF7AD9"), ("#2E7BFF", "#5CE1E6")])
        doc = Doc(W, H, bg)
        AF._halo(doc, "Glow", W * 0.75, H * 0.55, max(W, H) * 0.6, c1, bg, 0.3, 10)
        # a mosaic of rounded tiles on the right, brighter toward a horizontal light streak
        side = m * rng.uniform(0.09, 0.13)
        gap = side * 0.12
        sy = H * rng.uniform(0.45, 0.65)
        x = W * rng.uniform(0.4, 0.48)
        while x < W:
            y = (sy % (side + gap)) - side
            while y < H:
                right = (x - W * 0.45) / (W * 0.55)
                if rng.random() < 0.15 + 0.6 * min(1, right * 1.6):     # fewer tiles toward the copy space
                    d = abs(y + side / 2 - sy) / H
                    t = max(0.05, min(1, (1 - d * 2.2) * (0.3 + 0.7 * right) * rng.uniform(0.6, 1.2)))
                    doc.add("Tiles", Shape(rounded_rect(x, y, side, side, side * 0.18), fill=mix(bg, mix(c1, c2, rng.random() * 0.4), 0.15 + 0.6 * t)))
                y += side + gap
            x += side + gap
        lw = S(m * 0.004)
        for k in range(rng.randint(2, 4)):                     # light streaks shooting across
            y = sy + rng.uniform(-0.05, 0.05) * H
            x0 = W * rng.uniform(0.3, 0.6)
            AF._glow_line(doc, "Streaks", [(x0, y), (W * 1.02, y)], c2 if k else mix(c2, "#FFFFFF", 0.4), lw * rng.uniform(0.6, 1.4), bg)
        AF._dust(doc, rng, W, H, c2, bg, 40, area=(W * 0.45, 0, W, H))
        subject = rng.choice(["Tech News Banner Background with Glowing Blue Tiles, Light Streaks and Copy Space",
                              "Technology Header Background, Glowing Square Tile Mosaic with Light Beam and Copy Space",
                              "Digital Tech Banner with Glowing Rounded Tiles on Deep Blue and Space for Text"])
        motifs = ["glowing tiles", "light streak", "mosaic", "copy space"]
        colors = [c1, c2]
    else:
        bg = rng.choice(["#0E2A57", "#13306A", "#0B2348"])
        c1 = shade(bg, 0.18)
        doc = Doc(W, H, bg)
        stripe = m * rng.uniform(0.035, 0.06)
        x = W * rng.uniform(0.35, 0.55)
        k = 0
        while x < W + H:                                       # diagonal stripes on the right, fading in from the left
            if k % 2 == 0:
                t = min(1, (x - W * 0.35) / (W * 0.3))
                doc.add("Stripes", Shape(polygon([(x, 0), (x + stripe, 0), (x + stripe - H, H), (x - H, H)]), fill=mix(bg, c1, max(0.2, t))))
            x += stripe
            k += 1
        subject = rng.choice(["Tech News Banner Background with Bold Diagonal Stripes and Copy Space",
                              "Navy Blue Diagonal Stripe Header Background for News, Podcast or Tech Show",
                              "Bold Diagonal Stripes Banner on Blue with Copy Space for Headlines"])
        motifs = ["diagonal stripes", "copy space", "banner"]
        colors = [bg, c1]
    return doc, _info("tech_banner", subject, motifs,
                      ["tech news", "news banner", "header", "podcast cover", "technology", "digital", "blue", "website header",
                       "presentation background", "headline", "media"], colors, bg,
                      focus_kw=["tech news", "news banner", "tech banner"],
                      short="Tech News Banner Background with Copy Space", noun="")


GENERATORS = {"year_loading": year_loading, "year_circuit": year_circuit, "tech_banner": tech_banner}
