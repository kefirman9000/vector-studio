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
    "diwali": "Diwali countdown (10 days)",
    "lunar_new_year": "Lunar New Year (15 days)",
    "academic": "Academic year calendar (Aug - Jul)",
    "moon": "Moon phase calendar",
    "undated": "Undated monthly planner",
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
    # floral and kids years: one colour set per design, every month uses it (other variants draw nothing extra)
    floral_set = rng.choice(FLORAL_SETS) if variant == "year_floral" else None
    kids_set = rng.choice(KIDS_SETS) if variant == "year_kids" else None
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
            col = floral_set[m % 4]
            month_block(doc, x, y, w, h, year, m, ws, ink, col, col, None, "plain")
        elif variant == "year_kids":
            col = kids_set[m % 6]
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
        "diwali": dict(n=10, title="DIWALI COUNTDOWN", bgs=["#3A0C3A", "#5B1A18", "#FFF6E5", "#1B1035"],
                       cols=["#F4A300", "#E4572E", "#C2185B", "#FFD166", "#7B2CBF"], motifs=["diya", "rangoli", "marigold", "star"]),
        "lunar_new_year": dict(n=15, title="LUNAR NEW YEAR", bgs=["#8B0000", "#B71C1C", "#FFF5E6", "#2B0A0A"],
                               cols=["#D4A017", "#C62828", "#F5D06F", "#FFFFFF"], motifs=["lantern", "firecracker", "coin", "blossom"]),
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
             "lent": (f"Lent {year} Calendar", ["lent calendar", "40 days", "easter", "christian", "prayer", "fasting"]),
             "diwali": (f"Diwali {year} Countdown Calendar", ["diwali calendar", "festival of lights", "deepavali", "diya", "rangoli", "hindu festival"]),
             "lunar_new_year": (f"Lunar New Year {year} Calendar", ["lunar new year calendar", "chinese new year", "spring festival", "lantern festival", "15 days", "red lanterns"])}[kind]
    return doc, _info(kind, names[0], year, None, kind, [m.replace("_", " ") for m in spec["motifs"][:2]], [acc], bg,
                      names[1] + ["countdown calendar", "printable"], countdown=n)


def academic(rng, W, H, pal):
    """August to July on one page, for schools and teachers."""
    start = cal_year() - 1
    ws = _week_start(rng)
    bg = rng.choice(["#FFFFFF", "#FBFAF7"])
    ink = "#2B2D42"
    cols = [c for c in pal.colors if contrast(c, bg) > 2.2] or ["#2E86AB", "#E4572E"]
    acc = cols[0]
    doc = Doc(W, H, bg)
    pad = min(W, H) * 0.06
    top = H * 0.17
    title = f"{start}-{start + 1}"
    _text(doc, "Title", "ACADEMIC CALENDAR", W / 2, top * 0.3, top * 0.17, ink, W * 0.7, 1.4)
    tw = _text(doc, "Title", title, W / 2, top * 0.64, top * 0.26, acc, W * 0.6, 1.5)
    ctx = _ctx(bg, ink)
    for side, mo in ((-1, "apple"), (1, "pencil")):
        _motif(doc, "Motifs", mo if rng.random() < 0.7 else "book", W / 2 + side * (tw / 2 + top * 0.25), top * 0.64, top * 0.2, acc, "#FFD166", ctx, side * 0.15)
    cols_n, rows_n = _grid(W, H, pad, top)
    cw, chh = (W - 2 * pad) / cols_n, (H - top - pad) / rows_n
    bar = rng.random() < 0.5
    for i in range(12):
        m, y = (7 + i) % 12, start + (7 + i) // 12
        c, r = i % cols_n, i // cols_n
        x, yy = pad + c * cw + cw * 0.04, top + r * chh + chh * 0.03
        col = cols[i % len(cols)] if bar else acc
        month_block(doc, x, yy, cw * 0.92, chh * 0.94, y, m, ws, ink, col, col,
                    ("#FFFFFF" if contrast("#FFFFFF", col) > 2 else ink) if bar else None, "bar" if bar else "plain", grid_col=mix(ink, bg, 0.8))
    info = _info("academic", f"{title} Academic Calendar", start, ws, "Academic", ["apple", "pencil"], [acc], bg,
                 ["academic calendar", "school year", "school calendar", "teacher", "students", "august to july", "back to school"])
    look = "Colorful" if bar else rng.choice(["Minimal", "Simple", "Clean"])
    info["title_parts"] = (f"{title} Academic Calendar Template, {look} School Year Planner from August to July, Week Starts on {ws.title()}, Printable Vector Calendar for Teachers and Students",
                           [f"{title} Academic Calendar School Year August to July", f"{title} Academic Calendar Template", f"{title} School Calendar"],
                           f"Academic calendar for the {title} school year, August to July on one page, week starting on {ws}. Printable vector template for teachers, students and parents.")
    info["must"] = [f"{title} calendar", "academic calendar", "school calendar"]
    return doc, info


SYNODIC = 29.530588853
NEW_MOON = datetime.datetime(2000, 1, 6, 18, 14)


def moon_phase(d):
    """0 = new moon, 0.5 = full moon (noon of that date)."""
    t = datetime.datetime(d.year, d.month, d.day, 12) - NEW_MOON
    return (t.total_seconds() / 86400.0 / SYNODIC) % 1.0


def _moon(doc, x, y, r, p, lit, dark_col, layer="Moons"):
    doc.add(layer, Shape(circle(x, y, r), fill=dark_col))
    if 0.02 < p < 0.98:
        s = 1 if p < 0.5 else -1
        k = math.cos(2 * math.pi * p)
        n = 18
        limb = [(x + s * r * math.sin(math.pi * i / n), y - r * math.cos(math.pi * i / n)) for i in range(n + 1)]
        term = [(x + s * k * r * math.sin(math.pi * i / n), y - r * math.cos(math.pi * i / n)) for i in range(n, -1, -1)]
        doc.add(layer, Shape(polygon(limb + term), fill=lit))
    elif abs(p - 0.5) < 0.48 and not (p <= 0.02 or p >= 0.98):
        pass


def moon(rng, W, H, pal):
    """A year of moon phases: one row per month, one moon per day."""
    year = cal_year()
    bg = rng.choice(["#0F1B2D", "#14112B", "#101418", "#1B2238"])
    lit = rng.choice(["#F5E6B8", "#FFFFFF", "#E8D7A0", "#F1E9D2"])
    dark_col = mix(bg, "#FFFFFF", 0.12)
    ink = mix(lit, bg, 0.15)
    doc = Doc(W, H, bg)
    pad = min(W, H) * 0.06
    top = H * 0.16
    _text(doc, "Title", "MOON CALENDAR", W / 2, top * 0.38, top * 0.24, lit, W * 0.7, 1.4)
    _text(doc, "Title", str(year), W / 2, top * 0.74, top * 0.15, ink, W * 0.3, 1.2)
    for _ in range(int(60 * W * H / 16e6)):       # a few stars in the margins
        x, y = rng.uniform(0, W), rng.uniform(0, top * 0.95)
        doc.add("Stars", Shape(circle(x, y, min(W, H) * rng.uniform(0.0008, 0.002)), fill=lit))
    sideways = H > W * 1.05          # portrait: months across, days down, so the moons stay big
    if not sideways:
        lab_w = (W - 2 * pad) * 0.1
        cw = (W - 2 * pad - lab_w) / 31
        rh = (H - top - pad) / 12.6
        r = min(cw, rh) * 0.36
        for d in range(31):
            _text(doc, "Numbers", str(d + 1), pad + lab_w + cw * (d + 0.5), top + rh * 0.25, min(cw * 0.35, rh * 0.18), ink, cw * 0.9, 1.1)
        for m in range(12):
            cy = top + rh * (m + 1.1)
            _text(doc, "Months", MONTHS[m][:3], pad + lab_w * 0.4, cy, min(rh * 0.28, lab_w * 0.25), lit, lab_w * 0.75, 1.3)
            for d in range(_cal.monthrange(year, m + 1)[1]):
                _moon(doc, pad + lab_w + cw * (d + 0.5), cy, r, moon_phase(datetime.date(year, m + 1, d + 1)), lit, dark_col)
    else:
        lab_w = (W - 2 * pad) * 0.07
        cw = (W - 2 * pad - lab_w) / 12
        hh = (H - top - pad) * 0.04
        rh = (H - top - pad - hh) / 31
        r = min(cw, rh) * 0.4
        for m in range(12):
            cx = pad + lab_w + cw * (m + 0.5)
            _text(doc, "Months", MONTHS[m][:3], cx, top + hh * 0.5, min(hh * 0.45, cw * 0.22), lit, cw * 0.8, 1.3)
            for d in range(_cal.monthrange(year, m + 1)[1]):
                _moon(doc, cx, top + hh + rh * (d + 0.5), r, moon_phase(datetime.date(year, m + 1, d + 1)), lit, dark_col)
        for d in range(31):
            _text(doc, "Numbers", str(d + 1), pad + lab_w * 0.45, top + hh + rh * (d + 0.5), min(rh * 0.36, lab_w * 0.3), ink, lab_w * 0.8, 1.1)
    info = _info("moon", f"{year} Moon Phase Calendar", year, None, "Moon", ["moon phases", "full moon", "new moon", "stars"], [lit], bg,
                 ["moon calendar", "lunar calendar", "moon phases", "astronomy", "night sky", "full moon", "astrology", "celestial"])
    end = rng.choice(["Night Sky Poster", "Astronomy Wall Art", "Celestial Wall Calendar", "Astrology Planner", "Moon Chart Wall Decor"])
    info["title_parts"] = (f"{year} Moon Phase Calendar, Lunar Calendar with Every Full Moon and New Moon of the Year, Printable Vector {end}",
                           [f"{year} Moon Phase Calendar with Full and New Moons", f"{year} Moon Phase Calendar", f"{year} Lunar Calendar"],
                           f"{year} moon phase calendar showing the moon for every day of the year, month by month, on a night sky background. Printable vector poster.")
    info["must"] = [f"{year} calendar", "moon calendar", "moon phases"]
    return doc, info


def undated(rng, W, H, pal):
    """A monthly page without dates: write in the month and the numbers, use it any year."""
    ws = _week_start(rng)
    bg = rng.choice(["#FFFFFF", "#FBFAF7", "#FFFDF8"])
    ink = "#2B2D42"
    col = next((c for c in pal.colors if contrast(c, bg) > 2.2), "#E4572E")
    doc = Doc(W, H, bg)
    pad = min(W, H) * 0.06
    top = H * 0.17
    _text(doc, "Title", rng.choice(["MONTHLY PLANNER", "MONTH AT A GLANCE", "MONTHLY CALENDAR"]), W / 2, top * 0.35, top * 0.22, col, W * 0.75, 1.5)
    lw = W * 0.18
    _text(doc, "Title", "MONTH", W / 2 - lw * 0.75, top * 0.75, top * 0.09, ink, None, 1.2)
    doc.add("Title", Shape(polygon([(W / 2 - lw * 0.4, top * 0.8), (W / 2 + lw, top * 0.8)], closed=False), stroke=mix(ink, bg, 0.5), width=min(W, H) * 0.002))
    days = (["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"] if ws == "sunday" else ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"])
    notes = rng.random() < 0.5
    gw = (W - 2 * pad) * (0.76 if notes else 1.0)
    gh = H - top - pad
    cw, hh = gw / 7, gh * 0.06
    rh = (gh - hh) / 6
    for i, d in enumerate(days):
        doc.add("Grid", Shape(rect(pad + i * cw, top, cw, hh), fill=col))
        _text(doc, "Grid", d, pad + cw * (i + 0.5), top + hh / 2, hh * 0.4, "#FFFFFF" if contrast("#FFFFFF", col) > 2 else ink, cw * 0.7, 1.2)
    line = mix(ink, bg, 0.75)
    circ = rng.random() < 0.5
    for r in range(6):
        for i in range(7):
            x, y = pad + i * cw, top + hh + r * rh
            doc.add("Grid", Shape(rect(x, y, cw, rh), stroke=line, width=min(W, H) * 0.0015))
            if circ:     # a little circle to write the date in
                doc.add("Grid", Shape(circle(x + cw * 0.17, y + rh * 0.17, min(cw, rh) * 0.1), stroke=mix(col, bg, 0.3), width=min(W, H) * 0.0012))
    if notes:
        nx = pad + gw + (W - 2 * pad) * 0.03
        nw = W - pad - nx
        doc.add("Notes", Shape(rounded_rect(nx, top, nw, gh, min(W, H) * 0.01), stroke=col, width=min(W, H) * 0.0018))
        _text(doc, "Notes", "NOTES", nx + nw / 2, top + hh / 2, hh * 0.4, col, nw * 0.8, 1.3)
        for k in range(1, int(gh / (rh * 0.33))):
            yy = top + hh + k * rh * 0.33
            if yy > top + gh - rh * 0.1:
                break
            doc.add("Notes", Shape(polygon([(nx + nw * 0.1, yy), (nx + nw * 0.9, yy)], closed=False), stroke=line, width=min(W, H) * 0.0012))
    info = _info("undated", "Undated Monthly Calendar", None, ws, "Undated", ["blank month grid"] + (["notes"] if notes else []), [col], bg,
                 ["undated calendar", "blank calendar", "monthly planner", "perpetual calendar", "month at a glance", "reusable"])
    info["title_parts"] = (f"Undated Monthly Calendar Template, Blank Month at a Glance Planner{' with Notes' if notes else ''}, Week Starts on {ws.title()}, Printable Vector Page for Any Year",
                           ["Undated Monthly Calendar Blank Planner Template", "Undated Monthly Calendar Template", "Blank Monthly Calendar"],
                           f"Undated monthly calendar: a blank month grid{' with a notes column' if notes else ''}, week starting on {ws}. Write in the month and dates and reuse it every year. Printable vector template.")
    info["must"] = ["undated calendar", "blank calendar", "monthly planner"]
    return doc, info


def _info(style, subject, year, ws, label, motifs, colors, bg, tags, month=None, countdown=None):
    return {"kind": "calendar", "style": style, "subject": subject, "year": year, "week_start": ws,
            "label": label, "month": month, "countdown": countdown, "motifs": motifs, "tags": tags,
            "colors": colors, "bg": bg, "size_class": "design_elements", "themed": True}


# year calendars: each design picks one of these colour sets (once, then every month uses it)
FLORAL_SETS = [["#D9798B", "#7FB77E", "#E0A458", "#8E7DBE"], ["#C96C8E", "#6E9F7A", "#D9A05B", "#6F8FC9"],
               ["#E07A5F", "#81B29A", "#F2CC8F", "#3D405B"], ["#B5838D", "#8DAA91", "#E5989B", "#6D6875"],
               ["#E76F51", "#2A9D8F", "#E9C46A", "#264653"]]
KIDS_SETS = [["#FFB3C1", "#A0E7E5", "#FFD166", "#B4F8C8", "#CDB4DB", "#FFCBA4"],
             ["#FF8FA3", "#7BDFF2", "#FFE66D", "#95E1A4", "#B39DDB", "#FFB570"],
             ["#F7A1C4", "#9AD1F5", "#FDE68A", "#A7F3D0", "#C4B5FD", "#FDBA74"],
             ["#FF9AA2", "#B5EAD7", "#FFDAC1", "#C7CEEA", "#E2F0CB", "#FFB7B2"],
             ["#EF476F", "#06D6A0", "#FFD166", "#118AB2", "#F78C6B", "#9B5DE5"]]
def _mk(v):
    return lambda rng, W, H, pal: _year(rng, W, H, pal, v)


GENERATORS = {v: _mk(v) for v in STYLES if v.startswith("year_")}
GENERATORS.update({"month": month_page,
                   "advent": lambda rng, W, H, pal: _countdown(rng, W, H, pal, "advent"),
                   "ramadan": lambda rng, W, H, pal: _countdown(rng, W, H, pal, "ramadan"),
                   "hanukkah": lambda rng, W, H, pal: _countdown(rng, W, H, pal, "hanukkah"),
                   "lent": lambda rng, W, H, pal: _countdown(rng, W, H, pal, "lent"),
                   "diwali": lambda rng, W, H, pal: _countdown(rng, W, H, pal, "diwali"),
                   "lunar_new_year": lambda rng, W, H, pal: _countdown(rng, W, H, pal, "lunar_new_year"),
                   "academic": academic, "moon": moon, "undated": undated})
