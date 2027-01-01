"""Zodiac: the 12 sign symbols as sets, constellation posters (one sign with its dates, or all twelve) and zodiac wheels,
in gold-on-navy, colorful or minimal looks. Constellation figures are simplified stick figures of the main stars."""
import math

from .core import Doc, Path, rect, circle, polygon, star, smooth_open, shade, mix, luminance
from .brand import Pen, _join

SIGNS = [("ARIES", "MARCH 21 - APRIL 19"), ("TAURUS", "APRIL 20 - MAY 20"), ("GEMINI", "MAY 21 - JUNE 20"),
         ("CANCER", "JUNE 21 - JULY 22"), ("LEO", "JULY 23 - AUGUST 22"), ("VIRGO", "AUGUST 23 - SEPTEMBER 22"),
         ("LIBRA", "SEPTEMBER 23 - OCTOBER 22"), ("SCORPIO", "OCTOBER 23 - NOVEMBER 21"), ("SAGITTARIUS", "NOVEMBER 22 - DECEMBER 21"),
         ("CAPRICORN", "DECEMBER 22 - JANUARY 19"), ("AQUARIUS", "JANUARY 20 - FEBRUARY 18"), ("PISCES", "FEBRUARY 19 - MARCH 20")]
ELEMENT = {"ARIES": "fire", "LEO": "fire", "SAGITTARIUS": "fire", "TAURUS": "earth", "VIRGO": "earth", "CAPRICORN": "earth",
           "GEMINI": "air", "LIBRA": "air", "AQUARIUS": "air", "CANCER": "water", "SCORPIO": "water", "PISCES": "water"}
ECOL = {"fire": "#E76F51", "earth": "#8AA35C", "air": "#E9C46A", "water": "#4A90C2"}

# simplified constellation stick figures: points in a unit box and the lines between them
CONST = {
    "ARIES": ([(0.1, 0.55), (0.45, 0.4), (0.7, 0.42), (0.85, 0.5)], [(0, 1), (1, 2), (2, 3)]),
    "TAURUS": ([(0.1, 0.2), (0.35, 0.45), (0.5, 0.55), (0.62, 0.5), (0.9, 0.3), (0.55, 0.7), (0.4, 0.62)], [(0, 1), (1, 2), (2, 3), (3, 4), (2, 6), (6, 5)]),
    "GEMINI": ([(0.25, 0.1), (0.2, 0.4), (0.15, 0.7), (0.1, 0.9), (0.55, 0.12), (0.55, 0.45), (0.6, 0.75), (0.7, 0.92)], [(0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7), (1, 5)]),
    "CANCER": ([(0.5, 0.15), (0.5, 0.48), (0.25, 0.85), (0.78, 0.8)], [(0, 1), (1, 2), (1, 3)]),
    "LEO": ([(0.15, 0.6), (0.3, 0.45), (0.35, 0.25), (0.25, 0.1), (0.45, 0.15), (0.55, 0.55), (0.85, 0.65), (0.75, 0.4)], [(0, 1), (1, 2), (2, 3), (2, 4), (1, 5), (5, 6), (6, 7), (7, 5)]),
    "VIRGO": ([(0.1, 0.3), (0.3, 0.35), (0.45, 0.45), (0.6, 0.4), (0.85, 0.3), (0.5, 0.7), (0.65, 0.9), (0.35, 0.85)], [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (5, 7)]),
    "LIBRA": ([(0.5, 0.15), (0.2, 0.45), (0.8, 0.4), (0.3, 0.8), (0.75, 0.75)], [(0, 1), (0, 2), (1, 2), (1, 3), (2, 4)]),
    "SCORPIO": ([(0.1, 0.2), (0.2, 0.3), (0.3, 0.38), (0.42, 0.5), (0.5, 0.65), (0.55, 0.8), (0.7, 0.88), (0.85, 0.8), (0.88, 0.65), (0.15, 0.1)], [(9, 1), (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8)]),
    "SAGITTARIUS": ([(0.2, 0.6), (0.35, 0.45), (0.5, 0.5), (0.6, 0.35), (0.8, 0.3), (0.55, 0.7), (0.35, 0.75), (0.7, 0.55)], [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (6, 0), (2, 7)]),
    "CAPRICORN": ([(0.1, 0.3), (0.35, 0.4), (0.6, 0.35), (0.9, 0.25), (0.7, 0.65), (0.4, 0.75)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]),
    "AQUARIUS": ([(0.1, 0.3), (0.3, 0.25), (0.45, 0.35), (0.6, 0.3), (0.8, 0.4), (0.55, 0.6), (0.45, 0.85), (0.7, 0.8)], [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (5, 7)]),
    "PISCES": ([(0.1, 0.2), (0.2, 0.35), (0.3, 0.55), (0.45, 0.8), (0.6, 0.7), (0.75, 0.55), (0.9, 0.45), (0.85, 0.3), (0.95, 0.25)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 6)]),
}


def _glyph(pen, name, cx, cy, s, col, lw):
    """The sign's symbol as strokes in a box of size s around (cx, cy)."""
    def P(x, y):
        return (cx + (x - 0.5) * s, cy + (y - 0.5) * s)

    def line(*pts):
        p = Path().M(*P(*pts[0]))
        for q in pts[1:]:
            p.L(*P(*q))
        pen(p, stroke=col, width=lw)

    def curve(*pts):
        pen(smooth_open([P(*q) for q in pts]), stroke=col, width=lw)

    def arc(x, y, r, a0, a1, n=24):
        curve(*[(x + r * math.cos(a0 + (a1 - a0) * i / n), y + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)])
    if name == "ARIES":
        arc(0.3, 0.35, 0.2, math.pi * 1.0, math.pi * 2.05)
        arc(0.7, 0.35, 0.2, math.pi * 0.95, math.pi * 2.0)
        line((0.5, 0.36), (0.5, 0.95))
    elif name == "TAURUS":
        pen(circle(*P(0.5, 0.65), s * 0.25), stroke=col, width=lw)
        arc(0.5, 0.15, 0.3, math.pi * 0.15, math.pi * 0.85)
    elif name == "GEMINI":
        curve((0.15, 0.08), (0.5, 0.16), (0.85, 0.08))
        curve((0.15, 0.92), (0.5, 0.84), (0.85, 0.92))
        line((0.35, 0.14), (0.35, 0.86))
        line((0.65, 0.14), (0.65, 0.86))
    elif name == "CANCER":
        pen(circle(*P(0.3, 0.35), s * 0.12), stroke=col, width=lw)
        pen(circle(*P(0.7, 0.65), s * 0.12), stroke=col, width=lw)
        curve((0.3, 0.23), (0.6, 0.18), (0.9, 0.35))
        curve((0.7, 0.77), (0.4, 0.82), (0.1, 0.65))
    elif name == "LEO":
        pen(circle(*P(0.3, 0.6), s * 0.14), stroke=col, width=lw)
        curve((0.42, 0.55), (0.42, 0.25), (0.6, 0.12), (0.78, 0.25), (0.65, 0.6), (0.72, 0.85), (0.9, 0.82))
    elif name == "VIRGO":
        line((0.1, 0.2), (0.15, 0.25), (0.15, 0.85))
        curve((0.15, 0.35), (0.27, 0.2), (0.38, 0.35))
        line((0.38, 0.35), (0.38, 0.85))
        curve((0.38, 0.35), (0.5, 0.2), (0.62, 0.35))
        curve((0.62, 0.35), (0.62, 0.8), (0.8, 0.65), (0.85, 0.45), (0.7, 0.55), (0.6, 0.95))
    elif name == "LIBRA":
        line((0.1, 0.82), (0.9, 0.82))
        curve((0.1, 0.62), (0.32, 0.62), (0.35, 0.45), (0.5, 0.3), (0.65, 0.45), (0.68, 0.62), (0.9, 0.62))
    elif name == "SCORPIO":
        line((0.1, 0.2), (0.15, 0.25), (0.15, 0.85))
        curve((0.15, 0.35), (0.27, 0.2), (0.38, 0.35))
        line((0.38, 0.35), (0.38, 0.85))
        curve((0.38, 0.35), (0.5, 0.2), (0.62, 0.35))
        curve((0.62, 0.35), (0.62, 0.8), (0.75, 0.88), (0.9, 0.82))
        line((0.8, 0.74), (0.9, 0.82), (0.82, 0.92))
    elif name == "SAGITTARIUS":
        line((0.15, 0.85), (0.85, 0.15))
        line((0.5, 0.15), (0.85, 0.15), (0.85, 0.5))
        line((0.3, 0.45), (0.55, 0.7))
    elif name == "CAPRICORN":
        line((0.1, 0.25), (0.25, 0.75), (0.4, 0.25))
        curve((0.4, 0.25), (0.45, 0.85), (0.55, 0.9))
        pen(circle(*P(0.68, 0.72), s * 0.13), stroke=col, width=lw)
        curve((0.78, 0.8), (0.75, 0.95), (0.6, 0.98))
    elif name == "AQUARIUS":
        for y in (0.38, 0.65):
            line((0.1, y), (0.25, y - 0.12), (0.4, y), (0.55, y - 0.12), (0.7, y), (0.9, y - 0.12))
    else:                                                  # PISCES
        arc(0.05, 0.5, 0.35, -math.pi / 2.6, math.pi / 2.6)
        arc(0.95, 0.5, 0.35, math.pi - math.pi / 2.6, math.pi + math.pi / 2.6)
        line((0.25, 0.5), (0.75, 0.5))


LOOKS = {
    "gold": {"bg": "#0B1026", "ink": "#E0B84F", "sub": "#9DA8C7", "card": None},
    "midnight": {"bg": "#111827", "ink": "#E5E7EB", "sub": "#9CA3AF", "card": None},
    "colorful": {"bg": "#FBF8F1", "ink": "#1F2937", "sub": "#6B7280", "card": "element"},
    "minimal": {"bg": "#FFFFFF", "ink": "#111111", "sub": "#666666", "card": None},
    "boho": {"bg": "#F2E8DC", "ink": "#7A4E3A", "sub": "#A47E68", "card": None},
    "blush": {"bg": "#F7E7E3", "ink": "#8C4A52", "sub": "#B98A8E", "card": None, "name": "Blush Pink"},
    "sage": {"bg": "#E8ECE3", "ink": "#4E5E48", "sub": "#7F8F78", "card": None, "name": "Sage Green"},
    "lavender": {"bg": "#EEEAF7", "ink": "#4B3F72", "sub": "#8679B0", "card": None, "name": "Lavender"},
    "emerald": {"bg": "#0F3D2E", "ink": "#E3C566", "sub": "#9DBFAE", "card": None, "name": "Gold on Emerald"},
    "plum": {"bg": "#2A1433", "ink": "#F0C7A0", "sub": "#B08AA6", "card": None, "name": "Peach on Plum"},
    "teal": {"bg": "#0E3B43", "ink": "#F2E3C6", "sub": "#8FB9B8", "card": None, "name": "Cream on Teal"},
}
DARK_LOOKS = [k for k, v in LOOKS.items() if luminance(v["bg"]) < 0.3]


def _stars_bg(pen, rng, W, H, col, n=180):
    s = min(W, H)
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = s * rng.uniform(0.0007, 0.0025)
        pen(circle(x, y, r), fill=mix(col, "#000000", rng.uniform(0.0, 0.5)))
    for _ in range(n // 20):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        pen(star(x, y, s * 0.008, s * 0.0018, 4), fill=col)


def _info(style, subj, full, shorts, desc, look, extra, must):
    return {"kind": "ornament", "style": style, "subject": subj, "motifs": ["zodiac", "astrology"],
            "tags": ["zodiac", "astrology", "horoscope", "zodiac signs", "celestial", "astrological", "constellation", "stars",
                     "mystic", "esoteric", "birth sign"] + extra, "colors": [look["bg"], look["ink"]], "bg": look["bg"],
            "size_class": "design_elements", "title_parts": (full, shorts, desc), "must": must, "generic_key": "geometric"}


def zodiac_set(rng, W, H, pal):
    lk = rng.choice(list(LOOKS))
    look = LOOKS[lk]
    doc = Doc(W, H, look["bg"])
    pen = Pen(doc)
    s = min(W, H)
    if lk in DARK_LOOKS:
        _stars_bg(pen, rng, W, H, look["ink"], 120)
    cols, rows = (4, 3) if W >= H else (3, 4)
    m = s * 0.05
    gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
    framed = rng.choice(["circle", "none", "square"])
    for i, (name, dates) in enumerate(SIGNS):
        cx, cy = m + gw * (i % cols + 0.5), m + gh * (i // cols + 0.5) - gh * 0.08
        r = min(gw, gh) * 0.3
        col = look["ink"]
        if look["card"] == "element":
            ec = ECOL[ELEMENT[name]]
            pen(circle(cx, cy, r), fill=ec)
            col = "#FFFFFF"
        elif framed == "circle":
            pen(circle(cx, cy, r), stroke=look["ink"], width=s * 0.002)
            pen(circle(cx, cy, r * 0.92), stroke=look["ink"], width=s * 0.001)
        elif framed == "square":
            pen(rect(cx - r, cy - r, 2 * r, 2 * r), stroke=look["ink"], width=s * 0.0018)
        _glyph(pen, name, cx, cy, r * 1.05, col, s * 0.006)
        pen.text(name, cx, cy + r + gh * 0.1, gh * 0.065, look["ink"], gw * 0.9, 1.5)
        pen.text(dates, cx, cy + r + gh * 0.19, gh * 0.032, look["sub"], gw * 0.9, 1.2)
    lw = {"gold": "Gold on Navy", "midnight": "White on Dark", "colorful": "Colorful Element", "minimal": "Black and White Minimal",
          "boho": "Boho Terracotta"}.get(lk) or look["name"]
    full = (f"Zodiac Signs Symbol Set, {lw} Astrology Icons for All 12 Signs with Names and Dates, "
            f"Vector Horoscope Collection for Prints, Stickers and Apps")
    shorts = ["Zodiac Signs Symbol Set with Names and Dates", "Zodiac Signs Symbol Set", "Zodiac Signs"]
    desc = f"All 12 zodiac sign symbols in a {lw.lower()} style, each with its name and dates."
    return doc, _info("zodiac_set", "Zodiac Signs Set", full, shorts, desc, look,
                      ["symbols", "icons", "set", "collection"] + [n.lower() for n, _ in SIGNS[:6]], ["zodiac signs", "astrology", "symbol"])


def _constellation(pen, name, x, y, w, h, col, line_col, s, rng):
    pts, lines = CONST[name]
    P = [(x + px * w, y + py * h) for px, py in pts]
    for a, b in lines:
        pen(Path().M(*P[a]).L(*P[b]), stroke=line_col, width=s * 0.0016)
    for i, (px, py) in enumerate(P):
        big = i in (0, len(P) // 2)
        pen(circle(px, py, s * (0.008 if big else 0.0055)), fill=mix(col, "#FFFFFF", 0.3))
        pen(star(px, py, s * (0.016 if big else 0.011), s * 0.002, 4), fill=col)


def constellation_poster(rng, W, H, pal):
    lk = rng.choice(["gold", "midnight", "boho", "emerald", "plum", "teal", "blush", "lavender"])
    look = LOOKS[lk]
    doc = Doc(W, H, look["bg"])
    pen = Pen(doc)
    s = min(W, H)
    dk = lk in DARK_LOOKS
    _stars_bg(pen, rng, W, H, look["ink"] if dk else look["sub"], 220 if dk else 60)
    if rng.random() < 0.6:
        name, dates = rng.choice(SIGNS)
        bw, bh = W * 0.7, H * 0.5
        _constellation(pen, name, (W - bw) / 2, H * 0.12, bw, bh, look["ink"], mix(look["ink"], look["bg"], 0.45), s, rng)
        _glyph(pen, name, W / 2, H * 0.7, s * 0.09, look["ink"], s * 0.005)
        pen.text(name, W / 2, H * 0.81, s * 0.075, look["ink"], W * 0.8, 1.6)
        pen.text(dates, W / 2, H * 0.875, s * 0.026, look["sub"], W * 0.7, 1.3)
        pen.text(ELEMENT[name].upper() + " SIGN", W / 2, H * 0.92, s * 0.02, look["sub"], W * 0.6, 1.2)
        full = (f"{name.title()} Constellation Poster, {name.title()} Zodiac Sign with Stars, Symbol and Dates, "
                f"{'Gold' if lk == 'gold' else 'Night Sky' if lk == 'midnight' else 'Boho' if lk == 'boho' else look['name']} Celestial Vector Wall Art")
        shorts = [f"{name.title()} Constellation Zodiac Poster", f"{name.title()} Constellation", f"{name.title()} Zodiac"]
        desc = f"{name.title()} constellation poster with its star figure, zodiac symbol, dates ({dates.lower()}) and element."
        extra = [name.lower(), f"{name.lower()} constellation", "poster", "wall art", ELEMENT[name] + " sign"]
        subj = f"{name.title()} Constellation"
    else:
        cols, rows = (4, 3) if W >= H else (3, 4)
        m = s * 0.05
        gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
        for i, (name, _d) in enumerate(SIGNS):
            x0, y0 = m + gw * (i % cols), m + gh * (i // cols)
            _constellation(pen, name, x0 + gw * 0.15, y0 + gh * 0.08, gw * 0.7, gh * 0.62, look["ink"], mix(look["ink"], look["bg"], 0.5), s, rng)
            pen.text(name, x0 + gw / 2, y0 + gh * 0.84, gh * 0.06, look["ink"], gw * 0.85, 1.4)
        full = (f"Zodiac Constellations Set, All 12 Star Signs with Lines and Names on "
                f"{'Navy' if lk == 'gold' else 'Dark' if lk == 'midnight' else 'Beige' if lk == 'boho' else look['name']} Night Sky, Celestial Astrology Vector Collection")
        shorts = ["Zodiac Constellations Set of 12", "Zodiac Constellations Set", "Zodiac Constellations"]
        desc = "All 12 zodiac constellations as star figures with connecting lines and their names, on a starry sky."
        extra = ["constellations", "set", "star map", "night sky", "astronomy"]
        subj = "Zodiac Constellations"
    return doc, _info("constellation_poster", subj, full, shorts, desc, look, extra, ["constellation", "zodiac", "stars"])


def _crescent(cx, cy, r, ang=0.0, k=0.62):
    """A crescent moon: a disc with an equal disc, shifted toward `ang`, cut away."""
    o = r * (1 - k) * 2.2
    phi = math.acos(min(1.0, o / (2 * r)))
    ox, oy = cx + o * math.cos(ang), cy + o * math.sin(ang)
    pts = []
    for t in range(49):                     # the outer edge, round the far side
        a = ang + phi + (2 * math.pi - 2 * phi) * t / 48
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    for t in range(1, 48):                  # the inner edge: the cutting disc, back again
        a = ang + math.pi + phi - 2 * phi * t / 48
        pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return polygon(pts)


def _centre(pen, rng, kind, cx, cy, R, ink, bg, lw):
    """The motif in the middle of a wheel."""
    if kind == "sun":
        pen(circle(cx, cy, R * 0.16), stroke=ink, width=lw * 1.5)
        n = rng.choice([12, 16, 24])
        for k in range(n):
            a = k * 2 * math.pi / n
            r0, r1 = R * 0.2, R * (0.33 if k % 2 == 0 else 0.27)
            pen(polygon([(cx + r0 * math.cos(a - 0.08), cy + r0 * math.sin(a - 0.08)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                         (cx + r0 * math.cos(a + 0.08), cy + r0 * math.sin(a + 0.08))]), fill=ink)
        pen(circle(cx, cy, R * 0.05), fill=ink)
        return "sun"
    if kind == "moon":
        pen(_crescent(cx, cy, R * 0.22, rng.choice([0.0, math.pi])), fill=ink)
        for _ in range(7):
            a, d = rng.uniform(0, 2 * math.pi), R * rng.uniform(0.3, 0.42)
            pen(star(cx + d * math.cos(a), cy + d * math.sin(a), R * rng.uniform(0.02, 0.04), R * 0.008, 4), fill=ink)
        return "crescent moon"
    if kind == "phases":
        pen(circle(cx, cy, R * 0.12), fill=ink)
        for k in range(8):
            a = -math.pi / 2 + k * math.pi / 4
            x, y = cx + R * 0.3 * math.cos(a), cy + R * 0.3 * math.sin(a)
            r = R * 0.055
            pen(circle(x, y, r), stroke=ink, width=lw)
            t = k / 8
            if k == 4:
                pen(circle(x, y, r), fill=ink)
            elif k:
                lit = math.cos(t * 2 * math.pi)         # 1 new .. -1 full
                pts = [(x + r * math.cos(b), y + r * math.sin(b)) for b in [math.pi / 2 + i / 30 * math.pi for i in range(31)]]
                side = -1 if t < 0.5 else 1
                pts = [(x - side * (px - x), py) for px, py in pts]
                pts += [(x + side * lit * r * math.cos(b), y + r * math.sin(b)) for b in [-math.pi / 2 + i / 30 * math.pi for i in range(31)]]
                pen(polygon(pts), fill=ink)
        return "moon phases"
    if kind == "eye":
        w, h = R * 0.3, R * 0.15
        top = [(cx - w + 2 * w * i / 30, cy - h * math.sin(math.pi * i / 30)) for i in range(31)]
        bot = [(cx + w - 2 * w * i / 30, cy + h * math.sin(math.pi * i / 30)) for i in range(31)]
        pen(polygon(top + bot), stroke=ink, width=lw * 1.4)
        pen(circle(cx, cy, h * 0.75), stroke=ink, width=lw * 1.2)
        pen(circle(cx, cy, h * 0.35), fill=ink)
        for k in range(13):
            a = math.pi + k * math.pi / 12
            pen(Path().M(cx + R * 0.36 * math.cos(a), cy + R * 0.36 * math.sin(a) - h * 0.3).L(cx + R * 0.44 * math.cos(a), cy + R * 0.44 * math.sin(a) - h * 0.3),
                stroke=ink, width=lw)
        return "all seeing eye"
    if kind == "compass":
        for k, (rl, rs) in enumerate([(0.42, 0.06), (0.28, 0.05)]):
            n = 4
            off = k * math.pi / 4
            for i in range(n):
                a = off + i * math.pi / 2 - math.pi / 2
                tip = (cx + R * rl * math.cos(a), cy + R * rl * math.sin(a))
                l = (cx + R * rs * math.cos(a - math.pi / 2), cy + R * rs * math.sin(a - math.pi / 2))
                r = (cx + R * rs * math.cos(a + math.pi / 2), cy + R * rs * math.sin(a + math.pi / 2))
                pen(polygon([(cx, cy), l, tip]), fill=ink)
                pen(polygon([(cx, cy), tip, r]), stroke=ink, width=lw, fill=bg)
        pen(circle(cx, cy, R * 0.035), fill=ink)
        pen(circle(cx, cy, R * 0.47), stroke=ink, width=lw * 0.7)
        return "compass star"
    if kind == "orbits":
        pen(circle(cx, cy, R * 0.07), fill=ink)
        for k, rr in enumerate((0.16, 0.25, 0.34, 0.43)):
            pen(circle(cx, cy, R * rr), stroke=ink, width=lw * 0.7)
            a = rng.uniform(0, 2 * math.pi)
            pen(circle(cx + R * rr * math.cos(a), cy + R * rr * math.sin(a), R * (0.02 + 0.008 * k)), fill=ink)
        return "planet orbits"
    # elements: four triangles of the classical elements
    for i in range(4):
        a = -math.pi / 2 + i * math.pi / 2
        x, y = cx + R * 0.26 * math.cos(a), cy + R * 0.26 * math.sin(a)
        r = R * 0.1
        up = i in (0, 2)
        tri = [(x, y - r if up else y + r), (x - r * 0.9, y + r * 0.6 if up else y - r * 0.6), (x + r * 0.9, y + r * 0.6 if up else y - r * 0.6)]
        pen(polygon(tri), stroke=ink, width=lw * 1.3)
        if i >= 2:
            yy = y + (r * 0.1 if up else -r * 0.1)
            pen(Path().M(x - r * 0.6, yy).L(x + r * 0.6, yy), stroke=ink, width=lw * 1.3)
    pen(circle(cx, cy, R * 0.06), fill=ink)
    return "four elements"


def zodiac_wheel(rng, W, H, pal):
    """Zodiac wheels in many layouts: names outside or inside, symbols only, a ring of constellations, element colors,
    different motifs in the middle, and the wheel centered, off to one side or rising from the bottom edge."""
    lk = rng.choice(["gold", "midnight", "minimal", "boho", "emerald", "plum", "teal", "sage", "blush", "lavender"])
    look = LOOKS[lk]
    doc = Doc(W, H, look["bg"])
    pen = Pen(doc)
    s = min(W, H)
    if lk in DARK_LOOKS:
        _stars_bg(pen, rng, W, H, look["ink"], 160)
    frame = rng.choice(["center", "center", "center", "side", "rise"])
    R = s * 0.45
    cx, cy = W / 2, H / 2
    if frame == "side" and W > H * 1.15:
        R = s * 0.48
        cx = W - R * 1.05 if rng.random() < 0.5 else R * 1.05
    elif frame == "rise":
        R = min(W * 0.46, H * 0.7)
        cy = H - R * 0.42
    else:
        frame = "center"
    ink = look["ink"]
    bg = look["bg"]
    lw = s * 0.0022 * rng.uniform(0.8, 1.3)
    layout = rng.choice(["names_out", "names_out", "names_in", "symbols", "constellations", "dates"])
    ticks = rng.random() < 0.65
    rot = rng.choice([-math.pi / 2, -math.pi / 2, math.pi])          # Aries at the top or on the left (chart style)
    colored = lk in ("minimal", "boho", "sage", "blush", "lavender") and rng.random() < 0.35
    def gcol(name):
        return mix(ECOL[ELEMENT[name]], ink, 0.25) if colored else ink
    def A(k):
        return rot + k * math.pi / 6
    # ring radii by layout: (outer band of text or symbols, inner band)
    if layout == "names_out":
        rings, sym_r, txt_r = (1.0, 0.97, 0.78, 0.62, 0.6), 0.69, 0.86
    elif layout == "names_in":
        rings, sym_r, txt_r = (1.0, 0.97, 0.8, 0.64, 0.62), 0.885, 0.72
    elif layout == "dates":
        rings, sym_r, txt_r = (1.0, 0.97, 0.84, 0.73, 0.6, 0.58), 0.905, 0.785
    elif layout == "constellations":
        rings, sym_r, txt_r = (1.0, 0.97, 0.86, 0.6, 0.58), 0.915, None
    else:
        rings, sym_r, txt_r = (1.0, 0.97, 0.74, 0.72), 0.855, None
    for rr in rings:
        pen(circle(cx, cy, R * rr), stroke=ink, width=lw * (1.4 if rr in (1.0, rings[-1]) else 0.8))
    if rng.random() < 0.35:                       # a ring of dots outside
        for k in range(72):
            a = k * math.pi / 36
            pen(circle(cx + R * 1.035 * math.cos(a), cy + R * 1.035 * math.sin(a), lw * (1.4 if k % 6 == 0 else 0.8)), fill=ink)
    inner = rings[-1]
    for k in range(12):
        a = A(k)
        pen(Path().M(cx + R * inner * math.cos(a), cy + R * inner * math.sin(a)).L(cx + R * 0.97 * math.cos(a), cy + R * 0.97 * math.sin(a)),
            stroke=ink, width=lw)
        if ticks:
            for t in range(1, 30):                    # degree ticks
                b = a + t * (math.pi / 6) / 30
                r0 = R * (0.955 if t % 5 else 0.94)
                pen(Path().M(cx + r0 * math.cos(b), cy + r0 * math.sin(b)).L(cx + R * 0.97 * math.cos(b), cy + R * 0.97 * math.sin(b)),
                    stroke=ink, width=lw * 0.5)
    tick_cut = 0.94 if ticks else 0.97
    for k, (name, dates) in enumerate(SIGNS):
        a = A(k + 0.5)
        bottom = 0 < math.sin(a)
        gs = R * (0.1 if layout != "symbols" else 0.12)
        if layout == "constellations":
            pts, links = CONST[name]
            mx, my = cx + R * 0.73 * math.cos(a), cy + R * 0.73 * math.sin(a)
            box = R * 0.2
            P = [(mx + (x - 0.5) * box, my + (y - 0.5) * box) for x, y in pts]
            for i, j in links:
                pen(Path().M(*P[i]).L(*P[j]), stroke=gcol(name), width=lw * 0.7)
            for x, y in P:
                pen(circle(x, y, lw * 1.8), fill=gcol(name))
            gs = R * 0.065
            sym_r = (0.97 + 0.86) / 2 * (tick_cut / 0.97 if ticks else 1) - 0.01
        gx, gy = cx + R * sym_r * math.cos(a), cy + R * sym_r * math.sin(a)
        _glyph(pen, name, gx, gy, gs, gcol(name), s * 0.004 * (gs / (R * 0.1)) ** 0.5)
        if txt_r:
            pen.arc_text(name, cx, cy, R * txt_r, R * 0.045, ink, 1.4, mid=a, bottom=bottom, max_span=math.pi / 6 * 0.85)
        if layout == "dates":
            pen.arc_text(dates.replace(" - ", "-").replace("SEPTEMBER", "SEPT").replace("NOVEMBER", "NOV").replace("DECEMBER", "DEC")
                         .replace("FEBRUARY", "FEB").replace("JANUARY", "JAN").replace("OCTOBER", "OCT").replace("AUGUST", "AUG"),
                         cx, cy, R * 0.665, R * 0.022, look.get("sub") or ink, 1.2, mid=a, bottom=bottom, max_span=math.pi / 6 * 0.85)
    kind = rng.choice(["sun", "sun", "moon", "phases", "eye", "compass", "orbits", "elements"])
    cname = _centre(pen, rng, kind, cx, cy, R * inner / 0.6, ink, bg, lw)
    lw_ = {"gold": "Gold on Navy", "midnight": "White on Dark", "minimal": "Black and White", "boho": "Boho"}.get(lk) or look["name"]
    what = {"names_out": "Symbols, Names", "names_in": "Symbols, Names", "symbols": "Symbols", "constellations": "Constellations, Symbols",
            "dates": "Symbols, Names, Dates"}[layout]
    cap = cname.title()
    full = (f"Zodiac Wheel with 12 Astrology Signs, {lw_} Horoscope Circle with {what} and {cap}, "
            f"Celestial Vector Chart for Astrology Prints and Apps")
    shorts = ["Zodiac Wheel with 12 Astrology Signs", "Zodiac Wheel", "Astrology Wheel"]
    desc = (f"{lw_} zodiac wheel with the 12 sign {what.lower()} around a {cname}" + (", with degree ticks" if ticks else "") +
            (", in element colors" if colored else "") + ".")
    extra = ["zodiac wheel", "horoscope wheel", "astrology chart", "natal chart", "circle", cname]
    if layout == "constellations":
        extra.append("constellations")
    if frame != "center":
        extra.append("copy space")
    return doc, _info("zodiac_wheel", "Zodiac Wheel", full, shorts, desc, look, extra, ["zodiac wheel", "astrology", "horoscope"])


STYLES = {"zodiac_set": "Zodiac sign symbols (all 12)", "constellation_poster": "Constellation posters", "zodiac_wheel": "Zodiac wheel"}
GENERATORS = {"zodiac_set": zodiac_set, "constellation_poster": constellation_poster, "zodiac_wheel": zodiac_wheel}

from . import art7 as _a7z      # noqa: E402  mystic tarot-style card frames
STYLES["tarot_frames"] = "Mystic tarot card frames"
GENERATORS["tarot_frames"] = _a7z.tarot_frames
from . import handart as _hand3d  # noqa: E402  the reference hand
STYLES["hand_palm"] = _hand3d.STYLES["hand_palm"]
GENERATORS["hand_palm"] = _hand3d.hand_palm
