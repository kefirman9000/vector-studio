"""Calendars: yearly and monthly calendar templates (plain and themed) and countdown calendars
(Advent, Ramadan, Hanukkah, Lent). All text is drawn with the built-in vector lettering.
"""
import calendar as _cal
import datetime
import math

from .core import Doc, Shape, rect, rounded_rect, circle, polygon, shade, mix, contrast, luminance
from .params import get
from . import lettering as L
from . import seasons as SE

MONTHS = ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER",
          "NOVEMBER", "DECEMBER"]
MONTH_MOTIF = ["snowflake", "heart", "shamrock", "tulip", "blossom", "sun", "icecream", "watermelon", "apple",
               "pumpkin", "maple", "tree"]
SEASON_COL = ["#4A90C2", "#E0577A", "#3FA34D", "#9B6AD1", "#E86FA0", "#F2B517", "#F28C28", "#2CB5A0",
              "#C9643B", "#E8772E", "#A65E2E", "#2E8B57"]

STYLES = {
    "year_minimal": "Year calendar, minimal",
    "year_bold": "Year calendar, colored month bars",
    "year_seasonal": "Year calendar, seasonal motifs",
    "year_floral": "Year calendar, floral",
    "year_kids": "Year calendar, kids",
    "year_dark": "Year calendar, dark",
    "month": "Monthly planner page",
    "advent": "Advent calendar (24 days)",
    "ramadan": "Ramadan calendar (30 days)",
    "hanukkah": "Hanukkah calendar (8 nights)",
    "lent": "Lent calendar (40 days)",
}


def cal_year():
    y = getattr(get(), "cal_year", 0) or 0
    if y:
        return int(y)
    now = datetime.date.today()
    return now.year + 1 if now.month >= 6 else now.year


def _week_start(rng):
    ws = getattr(get(), "week_start", "auto")
    if ws in ("sunday", "monday"):
        return ws
    return rng.choice(["sunday", "sunday", "monday"])


def _text(doc, layer, s, cx, cy, h, col, max_w=None, stroke=1.0):
    shapes, w, hh = L.text(s, cx, cy, h, max_w, col, stroke)
    for sh in shapes:
        doc.add(layer, sh)
    return w


def _motif(doc, layer, name, x, y, s, col, accent, ctx, rot=0.0):
    fn = getattr(SE, "mo_" + name, None)
    if fn is None:
        return
    parts, _ = fn(rot)
    for sh in SE.paint(parts, s, x, y, col, accent, ctx):
        doc.add(layer, sh)


def _motif_word(name):
    fn = getattr(SE, "mo_" + name, None)
    return fn(0)[1] if fn else name


def _ctx(bg, ink, leaf="#4C8C4A"):
    light = "#FFFFFF" if luminance(bg) < 0.5 else shade(bg, -0.06)
    return {"leaf": leaf, "ink": ink, "light": light, "dark": "#1E1E1E", "bg": bg}


def month_block(doc, x, y, w, h, year, m, ws, ink, wkend, head_col, head_txt, style, layer="Months", grid_col=None):
    """One month: header, weekday letters, day numbers. head_txt None = plain name in head_col."""
    first = 6 if ws == "sunday" else 0
    weeks = _cal.Calendar(first).monthdayscalendar(year, m + 1)
    while len(weeks) < 6:
        weeks.append([0] * 7)
    cw = w / 7
    rh = h / 8.6
    hy = y + rh * 0.75
    if style == "bar":
        doc.add(layer, Shape(rounded_rect(x, y, w, rh * 1.45, rh * 0.35), fill=head_col))
        _text(doc, layer, MONTHS[m], x + w / 2, hy, rh * 0.62, head_txt, w * 0.8, 1.25)
    else:
        _text(doc, layer, MONTHS[m], x + w / 2, hy, rh * 0.62, head_col, w * 0.8, 1.25)
    days = ("SMTWTFS" if ws == "sunday" else "MTWTFSS")
    wk_idx = (0, 6) if ws == "sunday" else (5, 6)
    ry = y + rh * 2.1
    for i, d in enumerate(days):
        _text(doc, layer, d, x + cw * (i + 0.5), ry, rh * 0.36, wkend if i in wk_idx else ink, None, 1.1)
    if grid_col:
        doc.add(layer, Shape(polygon([(x + cw * 0.15, ry + rh * 0.5), (x + w - cw * 0.15, ry + rh * 0.5)], closed=False), stroke=grid_col, width=rh * 0.04))
    for r, wk in enumerate(weeks):
        for i, d in enumerate(wk):
            if d:
                _text(doc, layer, str(d), x + cw * (i + 0.5), ry + rh * (1.15 + r * 1.08), rh * 0.4,
                      wkend if i in wk_idx else ink, cw * 0.8, 1.0)


def _grid(W, H, pad, top):
    """Rows x cols of month cells that suit the artboard shape."""
    aw, ah = W - 2 * pad, H - top - pad
    best = None
    for cols, rows in ((4, 3), (3, 4), (6, 2), (2, 6)):
        cw, ch = aw / cols, ah / rows
        score = abs(math.log((cw / ch) / 0.95))
        if best is None or score < best[0]:
            best = (score, cols, rows)
    return best[1], best[2]


def _year(rng, W, H, pal, variant):
    year = cal_year()
    ws = _week_start(rng)
    dark = variant == "year_dark"
    bg = (rng.choice(["#111827", "#16161D", "#0F1B2D", "#1B1530"]) if dark else
          rng.choice(["#FFFFFF", "#FFFFFF", "#FBFAF7", pal.bg if luminance(pal.bg) > 0.85 else "#FFFFFF"]))
    ink = "#EDEDED" if dark else rng.choice(["#1E1E1E", "#2B2D42", "#333333"])
    cols = [c for c in pal.colors if contrast(c, bg) > 2.2] or ["#E4572E", "#2E86AB"]
    acc = cols[0]
    doc = Doc(W, H, bg)
    pad = min(W, H) * 0.06
    top = H * 0.16
    ctx = _ctx(bg, ink)
    motifs = []
    if variant == "year_floral":
        top = H * 0.17
        fl = ["#F4A6B7", "#F7C59F", "#B8E0D2", "#CDB4DB", "#FFD6A5"]
        from . import patterns as P
        for (cx, cy, k) in ((0, 0, 0), (W, 0, 1), (0, H, 2), (W, H, 3)):
            for j in range(9):
                a = (k * math.pi / 2) + j * 0.17
                r = min(W, H) * (0.05 + 0.012 * (j % 3))
                fx = cx + (1 if cx == 0 else -1) * abs(math.cos(a)) * min(W, H) * (0.02 + 0.025 * j)
                fy = cy + (1 if cy == 0 else -1) * abs(math.sin(a + 0.6)) * min(W, H) * (0.02 + 0.02 * (8 - j))
                fn = [P.m_flower, P.m_leaf, P.m_daisy, P.m_leaf][j % 4]
                parts, _ = fn(a)
                col = "#7FB77E" if fn is P.m_leaf else fl[j % len(fl)]
                for sh in SE.paint(parts, r, fx, fy, col, "#FFE08A", ctx):
                    doc.add("Flowers", sh)
        motifs = ["flowers", "leaves"]
    _text(doc, "Title", str(year), W / 2, top * 0.48, top * 0.42, acc if variant != "year_minimal" else ink, W * 0.6, 1.5)
    if variant == "year_minimal" and rng.random() < 0.6:
        doc.add("Title", Shape(rect(W / 2 - W * 0.04, top * 0.82, W * 0.08, top * 0.025), fill=acc))
    cols_n, rows_n = _grid(W, H, pad, top)
    cw, chh = (W - 2 * pad) / cols_n, (H - top - pad) / rows_n
    gx, gy = cw * 0.08, chh * 0.06
    for m in range(12):
        c, r = m % cols_n, m // cols_n
        x, y = pad + c * cw + gx / 2, top + r * chh + gy / 2
        w, h = cw - gx, chh - gy
        if variant == "year_minimal":
            month_block(doc, x, y, w, h, year, m, ws, ink, acc, acc, None, "plain", grid_col=mix(ink, bg, 0.8))
        elif variant == "year_bold":
            col = cols[m % len(cols)]
            month_block(doc, x, y, w, h, year, m, ws, ink, col, col, "#FFFFFF" if contrast("#FFFFFF", col) > contrast(ink, col) else ink, "bar")
        elif variant == "year_seasonal":
            col = SEASON_COL[m]
            month_block(doc, x, y + h * 0.04, w, h * 0.96, year, m, ws, ink, col, col, None, "plain")
            _motif(doc, "Motifs", MONTH_MOTIF[m], x + w * 0.08, y + h * 0.1, h * 0.11, col, mix(col, "#FFD166", 0.5), _ctx(bg, ink))
            motifs.append(_motif_word(MONTH_MOTIF[m]))
        elif variant == "year_floral":
            col = ["#D9798B", "#7FB77E", "#E0A458", "#8E7DBE"][m % 4]
            month_block(doc, x, y, w, h, year, m, ws, ink, col, col, None, "plain")
        elif variant == "year_kids":
            col = ["#FFB3C1", "#A0E7E5", "#FFD166", "#B4F8C8", "#CDB4DB", "#FFCBA4"][m % 6]
            doc.add("Cards", Shape(rounded_rect(x, y, w, h, min(w, h) * 0.1), fill=col))
            month_block(doc, x + w * 0.05, y + h * 0.03, w * 0.9, h * 0.95, year, m, ws, "#3D3D3D", "#E63946", shade(col, -0.45), None, "plain")
            _motif(doc, "Motifs", rng.choice(["star", "heart", "sun", "rainbow"]), x + w * 0.1, y + h * 0.09, h * 0.07, shade(col, -0.3), "#FFD166", _ctx(col, ink))
        else:   # dark
            col = cols[m % len(cols)]
            month_block(doc, x, y, w, h, year, m, ws, ink, col, col, None, "plain", grid_col=mix(ink, bg, 0.75))
    label = {"year_minimal": "Minimal", "year_bold": "Colorful", "year_seasonal": "Seasonal", "year_floral": "Floral",
             "year_kids": "Kids", "year_dark": "Dark"}[variant]
    if variant == "year_kids":
        motifs = ["stars", "hearts"]
    return doc, _info(variant, f"{year} {label} Yearly Calendar", year, ws, label,
                      motifs or ["12 months", "days", "weeks"], [acc], bg,
                      ["yearly calendar", "12 months", "year planner", "wall calendar", "printable calendar"] +
                      {"year_seasonal": ["seasons", "monthly icons"], "year_floral": ["floral", "flowers"], "year_kids": ["kids", "school"],
                       "year_dark": ["dark", "night mode"], "year_bold": ["colorful", "modern"], "year_minimal": ["minimal", "simple", "clean"]}[variant])


def month_page(rng, W, H, pal):
    year = cal_year()
    ws = _week_start(rng)
    m = rng.randrange(12)
    bg = rng.choice(["#FFFFFF", "#FBFAF7"])
    ink = "#2B2D42"
    col = SEASON_COL[m] if rng.random() < 0.6 else next((c for c in pal.colors if contrast(c, bg) > 2.2), "#E4572E")
    doc = Doc(W, H, bg)
    pad = min(W, H) * 0.06
    top = H * 0.2
    ms = top * 0.22
    tw = _text(doc, "Title", MONTHS[m], W / 2, top * 0.4, top * 0.3, col, W * 0.6, 1.5)
    _text(doc, "Title", str(year), W / 2, top * 0.75, top * 0.15, ink, W * 0.3, 1.2)
    ctx = _ctx(bg, ink)
    for side in (-1, 1):
        _motif(doc, "Motifs", MONTH_MOTIF[m], W / 2 + side * (tw / 2 + ms * 0.9), top * 0.42, ms, col, mix(col, "#FFD166", 0.5), ctx, side * 0.2)
    first = 6 if ws == "sunday" else 0
    weeks = _cal.Calendar(first).monthdayscalendar(year, m + 1)
    days = (["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"] if ws == "sunday" else ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"])
    gw, gh = W - 2 * pad, H - top - pad
    cw = gw / 7
    hh = gh * 0.07
    rh = (gh - hh) / len(weeks)
    for i, d in enumerate(days):
        doc.add("Grid", Shape(rect(pad + i * cw, top, cw, hh), fill=col))
        _text(doc, "Grid", d, pad + cw * (i + 0.5), top + hh / 2, hh * 0.42, "#FFFFFF" if contrast("#FFFFFF", col) > 2 else ink, cw * 0.7, 1.2)
    line = mix(ink, bg, 0.75)
    for r, wk in enumerate(weeks):
        for i, d in enumerate(wk):
            x, y = pad + i * cw, top + hh + r * rh
            doc.add("Grid", Shape(rect(x, y, cw, rh), stroke=line, width=min(W, H) * 0.0015))
            if d:
                _text(doc, "Numbers", str(d), x + cw * 0.16, y + rh * 0.16, rh * 0.13, ink, cw * 0.3, 1.1)
    name = MONTHS[m].title()
    return doc, _info("month", f"{name} {year} Monthly Calendar", year, ws, name, [_motif_word(MONTH_MOTIF[m])],
                      [col], bg, ["monthly calendar", "planner", "month page", "schedule", "organizer", name.lower(), "printable calendar"],
                      month=name)


def _countdown(rng, W, H, pal, kind):
    year = cal_year()
    spec = {
        "advent": dict(n=24, title="ADVENT CALENDAR", bgs=["#7A1E1E", "#123524", "#FBF6EE", "#0F2A44"],
                       cols=["#C8102E", "#1E6B3A", "#D4A017", "#2E5E8C", "#F2E8DA"], motifs=["tree", "star", "gift", "ornament", "candy", "snowflake"]),
        "ramadan": dict(n=30, title="RAMADAN", bgs=["#0F2A44", "#0E3B2E", "#1C1340", "#FBF6EE"],
                        cols=["#D4A017", "#E9C46A", "#2A9D8F", "#F4F1DE"], motifs=["crescent_star", "fanous", "lantern", "star"]),
        "hanukkah": dict(n=8, title="HANUKKAH", bgs=["#0B2A5B", "#F5F8FF", "#102A43"],
                         cols=["#1E56A0", "#D4AF37", "#9DB4D8", "#F2F2F2"], motifs=["menorah", "dreidel", "david_star", "star"]),
        "lent": dict(n=40, title="40 DAYS OF LENT", bgs=["#3B2350", "#F7F3EE", "#2D2A4A"],
                     cols=["#7B4F9D", "#B89BD9", "#D4A017", "#9C7A54"], motifs=["candle", "heart", "star"]),
    }[kind]
    bg = rng.choice(spec["bgs"])
    dark = luminance(bg) < 0.4
    ink = "#FFFFFF" if dark else "#2B2D42"
    doc = Doc(W, H, bg)
    pad = min(W, H) * 0.06
    top = H * 0.22
    cols = spec["cols"]
    acc = next((c for c in cols if contrast(c, bg) > 2.5), ink)
    ms = top * 0.26
    tw = _text(doc, "Title", spec["title"], W / 2, top * 0.38, top * 0.24, acc, W - 2 * pad - 2.6 * ms, 1.5)
    if kind != "advent":
        _text(doc, "Title", str(year), W / 2, top * 0.72, top * 0.13, ink, W * 0.3, 1.2)
    ctx = _ctx(bg, ink)
    for side in (-1, 1):
        _motif(doc, "Motifs", spec["motifs"][0], W / 2 + side * (tw / 2 + ms * 0.85), top * 0.4, ms, acc, mix(acc, "#FFFFFF", 0.4), ctx, side * 0.15)
    n = spec["n"]
    best = None
    for c in range(2, 11):
        r = math.ceil(n / c)
        cw, ch = (W - 2 * pad) / c, (H - top - pad) / r
        sc = abs(math.log(cw / ch))
        if best is None or sc < best[0]:
            best = (sc, c, r)
    _, C, R = best
    cw, ch = (W - 2 * pad) / C, (H - top - pad) / R
    order = list(range(1, n + 1))
    if kind == "advent":
        rng.shuffle(order)
    gap = min(cw, ch) * 0.1
    for k in range(n):
        c, r = k % C, k // C
        x, y = pad + c * cw + gap / 2, top + r * ch + gap / 2
        w, h = cw - gap, ch - gap
        f = cols[(c + r) % len(cols)] if kind == "advent" else (mix(acc, bg, 0.8) if dark else mix(acc, bg, 0.85))
        if contrast(f, bg) < 1.1:
            f = shade(bg, 0.12 if dark else -0.06)
        doc.add("Days", Shape(rounded_rect(x, y, w, h, min(w, h) * 0.12), fill=f, stroke=acc if kind != "advent" else None, width=min(w, h) * 0.02))
        tcol = "#FFFFFF" if contrast("#FFFFFF", f) > contrast("#2B2D42", f) else "#2B2D42"
        num = order[k]
        if kind == "advent":
            _text(doc, "Numbers", str(num), x + w / 2, y + h * 0.42, h * 0.32, tcol, w * 0.7, 1.4)
            if rng.random() < 0.5:
                _motif(doc, "Motifs", rng.choice(spec["motifs"]), x + w * 0.78, y + h * 0.78, h * 0.13, tcol, acc, _ctx(f, tcol))
        elif kind == "hanukkah":
            _text(doc, "Numbers", str(num), x + w / 2, y + h * 0.16, h * 0.1, tcol, w * 0.5, 1.3)
            cw2 = w / 10
            for j in range(9):     # menorah row: shamash in the middle, lit candles from the right
                cx = x + w * 0.1 + cw2 * (j + 0.5)
                tall = j == 4
                lit = tall or (j > 4 and j - 4 <= num) or (j < 4 and 4 - j + 4 <= num)
                ch_ = h * (0.36 if tall else 0.28)
                doc.add("Candles", Shape(rect(cx - cw2 * 0.22, y + h * 0.88 - ch_, cw2 * 0.44, ch_), fill="#9DB4D8" if not tall else "#D4AF37"))
                if lit:
                    fy = y + h * 0.88 - ch_ - cw2 * 0.45
                    doc.add("Candles", Shape(polygon([(cx, fy - cw2 * 0.45), (cx + cw2 * 0.28, fy + cw2 * 0.15), (cx, fy + cw2 * 0.35), (cx - cw2 * 0.28, fy + cw2 * 0.15)]), fill="#F4A261"))
            doc.add("Candles", Shape(rect(x + w * 0.1, y + h * 0.88, w * 0.8, h * 0.03), fill="#D4AF37"))
        else:
            _text(doc, "Numbers", str(num), x + w * 0.2, y + h * 0.18, h * 0.14, tcol, w * 0.35, 1.3)
            for j in range(2):          # blank lines for notes / times
                ly = y + h * (0.58 + j * 0.2)
                doc.add("Lines", Shape(polygon([(x + w * 0.12, ly), (x + w * 0.88, ly)], closed=False), stroke=mix(tcol, f, 0.55), width=h * 0.018))
            if kind == "ramadan" and num in (1, 27, 30):
                _motif(doc, "Motifs", "crescent_star", x + w * 0.78, y + h * 0.2, h * 0.12, acc, acc, ctx)
    names = {"advent": ("Advent Calendar", ["advent calendar", "christmas countdown", "24 days", "december", "christmas"]),
             "ramadan": (f"Ramadan {year} Calendar", ["ramadan calendar", "ramadan kareem", "30 days", "fasting", "islamic", "iftar", "suhoor"]),
             "hanukkah": (f"Hanukkah {year} Calendar", ["hanukkah calendar", "8 nights", "menorah", "jewish holiday", "festival of lights", "candles"]),
             "lent": (f"Lent {year} Calendar", ["lent calendar", "40 days", "easter", "christian", "prayer", "fasting"])}[kind]
    return doc, _info(kind, names[0], year, None, kind, [m.replace("_", " ") for m in spec["motifs"][:2]], [acc], bg,
                      names[1] + ["countdown calendar", "printable"], countdown=n)


def _info(style, subject, year, ws, label, motifs, colors, bg, tags, month=None, countdown=None):
    return {"kind": "calendar", "style": style, "subject": subject, "year": year, "week_start": ws,
            "label": label, "month": month, "countdown": countdown, "motifs": motifs, "tags": tags,
            "colors": colors, "bg": bg, "size_class": "design_elements", "themed": True}


def _mk(v):
    return lambda rng, W, H, pal: _year(rng, W, H, pal, v)


GENERATORS = {v: _mk(v) for v in STYLES if v.startswith("year_")}
GENERATORS.update({"month": month_page,
                   "advent": lambda rng, W, H, pal: _countdown(rng, W, H, pal, "advent"),
                   "ramadan": lambda rng, W, H, pal: _countdown(rng, W, H, pal, "ramadan"),
                   "hanukkah": lambda rng, W, H, pal: _countdown(rng, W, H, pal, "hanukkah"),
                   "lent": lambda rng, W, H, pal: _countdown(rng, W, H, pal, "lent")})
