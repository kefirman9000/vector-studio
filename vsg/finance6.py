"""Trading and markets: candlestick pattern and chart pattern cheat sheets, a stock market heatmap (treemap), a crypto
depth chart with an order book, a trader's desk with monitors, and a bull versus bear market split.
All tickers and numbers are made up."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, polygon, smooth_open, shade, mix, luminance, contrast
from .brand import Pen
from .finance import _info, _walk, _grid

UP_DOWN = [("#22C55E", "#EF4444"), ("#26A69A", "#EF5350"), ("#00C087", "#F6465D"), ("#16A34A", "#DC2626"), ("#10B981", "#F43F5E")]
DARKS = ["#0B0F19", "#0F1522", "#111827", "#131722", "#0D1117"]
LIGHTS = ["#FFFFFF", "#F8FAFC", "#F7F5F0", "#F4F6FB"]


def _one_layer(doc):
    """Every shape goes into one layer in the order it is drawn (cards first, then what sits on them, then the
    words), however the helpers name their layers."""
    def add(layer, sh, _doc=doc):
        Doc.add(_doc, "Design", sh)
    doc.add = add
    return doc


def _theme(rng, dark_p=0.5):
    dark = rng.random() < dark_p
    bg = rng.choice(DARKS) if dark else rng.choice(LIGHTS)
    card = shade(bg, 0.07) if dark else ("#FFFFFF" if bg != "#FFFFFF" else "#F3F4F6")
    ink = "#E5E7EB" if dark else "#1F2937"
    sub = mix(ink, bg, 0.45)
    up, down = rng.choice(UP_DOWN)
    return dark, bg, card, ink, sub, up, down


def _dash(doc, layer, p0, p1, col, w, on, off):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L == 0:
        return
    t = 0.0
    while t < L:
        a, b = t / L, min(L, t + on) / L
        doc.add(layer, Shape(Path().M(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a).L(x0 + (x1 - x0) * b, y0 + (y1 - y0) * b),
                             stroke=col, width=w, cap="round"))
        t += on + off


# ------------------------------------------------------------------ candlestick patterns
D, U = (0.78, 0.55, 0.82, 0.5), (0.45, 0.68, 0.72, 0.42)       # a falling and a rising lead-in candle (o, c, h, l)
CANDLE_PATTERNS = [   # name, bias, candles as (open, close, high, low) with 1 = top
    ("Hammer", "bull", [(0.85, 0.65, 0.88, 0.6), (0.66, 0.46, 0.7, 0.42), (0.36, 0.4, 0.42, 0.06)]),
    ("Inverted Hammer", "bull", [(0.85, 0.65, 0.88, 0.6), (0.66, 0.46, 0.7, 0.42), (0.3, 0.34, 0.66, 0.28)]),
    ("Bullish Engulfing", "bull", [(0.75, 0.6, 0.8, 0.55), (0.62, 0.42, 0.66, 0.38), (0.38, 0.72, 0.76, 0.34)]),
    ("Morning Star", "bull", [(0.85, 0.45, 0.88, 0.42), (0.36, 0.34, 0.4, 0.28), (0.4, 0.75, 0.78, 0.37)]),
    ("Piercing Line", "bull", [(0.8, 0.4, 0.83, 0.37), (0.3, 0.64, 0.68, 0.26)]),
    ("Three White Soldiers", "bull", [(0.2, 0.42, 0.45, 0.17), (0.38, 0.62, 0.65, 0.35), (0.58, 0.84, 0.87, 0.55)]),
    ("Shooting Star", "bear", [(0.2, 0.4, 0.44, 0.16), (0.38, 0.58, 0.62, 0.34), (0.66, 0.62, 0.95, 0.6)]),
    ("Hanging Man", "bear", [(0.2, 0.4, 0.44, 0.16), (0.38, 0.58, 0.62, 0.34), (0.66, 0.62, 0.68, 0.32)]),
    ("Bearish Engulfing", "bear", [(0.3, 0.45, 0.48, 0.26), (0.43, 0.6, 0.63, 0.4), (0.64, 0.3, 0.68, 0.26)]),
    ("Evening Star", "bear", [(0.2, 0.6, 0.63, 0.17), (0.66, 0.68, 0.73, 0.63), (0.62, 0.26, 0.65, 0.22)]),
    ("Dark Cloud Cover", "bear", [(0.25, 0.65, 0.68, 0.22), (0.72, 0.38, 0.76, 0.34)]),
    ("Three Black Crows", "bear", [(0.82, 0.6, 0.85, 0.57), (0.64, 0.4, 0.67, 0.37), (0.44, 0.18, 0.47, 0.15)]),
    ("Doji", "neutral", [(0.5, 0.5, 0.78, 0.22)]),
    ("Spinning Top", "neutral", [(0.46, 0.54, 0.8, 0.2)]),
    ("Dragonfly Doji", "neutral", [(0.78, 0.78, 0.8, 0.18)]),
    ("Gravestone Doji", "neutral", [(0.22, 0.22, 0.82, 0.2)]),
]


def _candle(doc, x, w, top, bot, o, c, h, l, up, down, hollow, bg):
    Y = lambda v: bot - (bot - top) * v           # noqa: E731
    col = up if c > o else (down if c < o else "#9CA3AF")
    doc.add("Candles", Shape(Path().M(x, Y(h)).L(x, Y(l)), stroke=col, width=w * 0.14, cap="butt"))
    y0, y1 = sorted((Y(o), Y(c)))
    hh = max(y1 - y0, (bot - top) * 0.012)
    if hollow and c > o:
        doc.add("Candles", Shape(rect(x - w / 2, y0, w, hh), fill=bg, stroke=col, width=w * 0.14))
    else:
        doc.add("Candles", Shape(rect(x - w / 2, y0, w, hh), fill=col))


def candle_patterns(rng, W, H, pal):
    """A cheat sheet of candlestick patterns: each pattern drawn on its own card, named, and marked bullish,
    bearish or neutral, under a title."""
    dark, bg, card, ink, sub, up, down = _theme(rng, 0.55)
    doc = _one_layer(Doc(W, H, bg))
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.05
    pats = CANDLE_PATTERNS[:]
    if rng.random() < 0.5:                        # 12 patterns: the bullish and bearish ones
        pats = [p for p in pats if p[1] != "neutral"]
    cols = 4 if W >= H else 3
    rows = math.ceil(len(pats) / cols)
    head = s * 0.12
    pen.text(rng.choice(["CANDLESTICK PATTERNS", "CANDLESTICK CHEAT SHEET", "JAPANESE CANDLESTICK PATTERNS"]), W / 2, m + head * 0.35,
             s * 0.045, ink, W - 2 * m, 2.0, role="heading")
    pen.text(rng.choice(["TRADING GUIDE", "TECHNICAL ANALYSIS", "STOCK AND CRYPTO TRADING"]), W / 2, m + head * 0.78, s * 0.018, sub,
             W * 0.6, 1.4, role="body")
    g = s * 0.018
    cw = (W - 2 * m - (cols - 1) * g) / cols
    ch = (H - 2 * m - head - (rows - 1) * g) / rows
    hollow = rng.random() < 0.25
    rr = min(cw, ch) * rng.choice([0.03, 0.06, 0.1])
    bias_col = {"bull": up, "bear": down, "neutral": mix(ink, bg, 0.4)}
    for k, (name, bias, cands) in enumerate(pats):
        x0 = m + (k % cols) * (cw + g)
        y0 = m + head + (k // cols) * (ch + g)
        doc.add("Cards", Shape(rounded_rect(x0, y0, cw, ch, rr), fill=card))
        doc.add("Cards", Shape(rounded_rect(x0, y0, cw * 0.012 + rr, ch, rr), fill=bias_col[bias]))
        doc.add("Cards", Shape(rect(x0 + cw * 0.012, y0, rr, ch), fill=card))
        n = len(cands)
        bw = min(cw * 0.12, cw * 0.55 / n)
        top, bot = y0 + ch * 0.1, y0 + ch * 0.64
        for i, cnd in enumerate(cands):
            x = x0 + cw / 2 + (i - (n - 1) / 2) * bw * 1.8
            _candle(doc, x, bw, top, bot, *cnd, up, down, hollow, card)
        pen.text(name.upper(), x0 + cw / 2, y0 + ch * 0.78, min(ch * 0.075, s * 0.02), ink, cw * 0.9, 1.6, role="body")
        lab = {"bull": "BULLISH", "bear": "BEARISH", "neutral": "NEUTRAL"}[bias]
        pw_ = cw * 0.34
        doc.add("Tags", Shape(rounded_rect(x0 + cw / 2 - pw_ / 2, y0 + ch * 0.86, pw_, ch * 0.08, ch * 0.04), fill=mix(bias_col[bias], card, 0.8)))
        pen.text(lab, x0 + cw / 2, y0 + ch * 0.9, ch * 0.035, bias_col[bias] if not dark else mix(bias_col[bias], "#FFFFFF", 0.2), pw_ * 0.8, 1.4,
                 role="body")
    full = (f"Candlestick Patterns Cheat Sheet, {len(pats)} Bullish and Bearish Candlestick Chart Patterns with Names, "
            f"Trading Infographic Vector for Stock, Crypto and Forex Traders")
    shorts = ["Candlestick Patterns Cheat Sheet", "Candlestick Patterns Infographic", "Candlestick Patterns"]
    desc = f"Cheat sheet of {len(pats)} candlestick patterns, each named and marked bullish, bearish or neutral."
    return doc, dict(_info("candle_patterns", "Candlestick Patterns Cheat Sheet",
                           ["candlestick patterns", "cheat sheet", "hammer", "engulfing", "doji", "morning star", "candlestick chart"],
                           ["trading", "technical analysis", "stock market", "crypto trading", "forex", "investing", "education", "infographic"],
                           [up, down], bg), title_parts=(full, shorts, desc), must=["candlestick", "patterns", "trading"])


# ------------------------------------------------------------------ chart patterns
CHART_PATTERNS = [   # name, bias, price path (x 0..1, y 0..1 with 1 = top), guide lines, breakout direction
    ("Head and Shoulders", "bear", [(0, .3), (.15, .62), (.25, .45), (.42, .85), (.58, .45), (.72, .62), (.85, .45), (1, .15)],
     [((.25, .45), (.85, .45))], -1),
    ("Inverse Head and Shoulders", "bull", [(0, .7), (.15, .38), (.25, .55), (.42, .15), (.58, .55), (.72, .38), (.85, .55), (1, .85)],
     [((.25, .55), (.85, .55))], 1),
    ("Double Top", "bear", [(0, .3), (.22, .8), (.45, .5), (.65, .8), (.85, .5), (1, .2)], [((.22, .8), (.65, .8)), ((.45, .5), (.9, .5))], -1),
    ("Double Bottom", "bull", [(0, .7), (.22, .2), (.45, .5), (.65, .2), (.85, .5), (1, .8)], [((.22, .2), (.65, .2)), ((.45, .5), (.9, .5))], 1),
    ("Ascending Triangle", "bull", [(0, .2), (.18, .75), (.32, .38), (.5, .75), (.62, .52), (.76, .75), (.84, .64), (1, .92)],
     [((.05, .75), (.85, .75)), ((0, .2), (.84, .64))], 1),
    ("Descending Triangle", "bear", [(0, .8), (.18, .25), (.32, .62), (.5, .25), (.62, .48), (.76, .25), (.84, .36), (1, .08)],
     [((.05, .25), (.85, .25)), ((0, .8), (.84, .36))], -1),
    ("Symmetrical Triangle", "neutral", [(0, .5), (.12, .85), (.28, .2), (.44, .72), (.58, .32), (.7, .6), (.8, .45), (1, .8)],
     [((.12, .85), (.85, .52)), ((.28, .2), (.85, .48))], 1),
    ("Bull Flag", "bull", [(0, .1), (.35, .75), (.45, .62), (.52, .7), (.62, .56), (.7, .64), (.78, .52), (1, .92)],
     [((.35, .76), (.78, .65)), ((.45, .62), (.82, .5))], 1),
    ("Bear Flag", "bear", [(0, .9), (.35, .25), (.45, .38), (.52, .3), (.62, .44), (.7, .36), (.78, .48), (1, .08)],
     [((.35, .24), (.78, .35)), ((.45, .38), (.82, .5))], -1),
    ("Rising Wedge", "bear", [(0, .2), (.15, .45), (.25, .32), (.4, .58), (.5, .48), (.62, .68), (.7, .62), (.78, .74), (1, .3)],
     [((0, .22), (.8, .62)), ((.15, .46), (.8, .76))], -1),
    ("Falling Wedge", "bull", [(0, .8), (.15, .55), (.25, .68), (.4, .42), (.5, .52), (.62, .32), (.7, .38), (.78, .26), (1, .7)],
     [((0, .78), (.8, .38)), ((.15, .54), (.8, .24))], 1),
    ("Cup and Handle", "bull", [(0, .75), (.1, .55), (.2, .35), (.32, .25), (.45, .3), (.55, .5), (.62, .75), (.7, .64), (.78, .7), (1, .95)],
     [((0, .76), (.82, .76))], 1),
]


def chart_patterns(rng, W, H, pal):
    """A cheat sheet of chart patterns (head and shoulders, double tops and bottoms, triangles, flags, wedges, cup and
    handle): each one a price line with its trend lines and the breakout arrow, named and marked bullish or bearish."""
    dark, bg, card, ink, sub, up, down = _theme(rng, 0.55)
    doc = _one_layer(Doc(W, H, bg))
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.05
    pats = CHART_PATTERNS[:]
    cols = 4 if W >= H else 3
    rows = math.ceil(len(pats) / cols)
    head = s * 0.12
    pen.text(rng.choice(["CHART PATTERNS", "CHART PATTERNS CHEAT SHEET", "TRADING CHART PATTERNS"]), W / 2, m + head * 0.35, s * 0.045, ink,
             W - 2 * m, 2.0, role="heading")
    pen.text(rng.choice(["TECHNICAL ANALYSIS", "BREAKOUT PATTERNS", "STOCK AND CRYPTO TRADING"]), W / 2, m + head * 0.78, s * 0.018, sub, W * 0.6,
             1.4, role="body")
    g = s * 0.018
    cw = (W - 2 * m - (cols - 1) * g) / cols
    ch = (H - 2 * m - head - (rows - 1) * g) / rows
    rr = min(cw, ch) * rng.choice([0.03, 0.06, 0.1])
    line_col = ink if rng.random() < 0.5 else rng.choice(pal.colors) if pal.colors and contrast(pal.colors[0], card) > 2 else ink
    style = rng.choice(["line", "line", "area"])
    for k, (name, bias, path, guides, brk) in enumerate(pats):
        x0 = m + (k % cols) * (cw + g)
        y0 = m + head + (k // cols) * (ch + g)
        doc.add("Cards", Shape(rounded_rect(x0, y0, cw, ch, rr), fill=card))
        px, py, pw, ph = x0 + cw * 0.1, y0 + ch * 0.1, cw * 0.8, ch * 0.56
        P = lambda u, v: (px + u * pw, py + (1 - v) * ph)        # noqa: E731
        pts = [P(u, v) for u, v in path]
        col = up if bias == "bull" else down if bias == "bear" else line_col
        if style == "area":
            doc.add("Chart", Shape(polygon(pts + [(px + pw, py + ph), (px, py + ph)]), fill=mix(col, card, 0.85)))
        lw = s * 0.0035
        for a, b in guides:
            _dash(doc, "Guides", P(*a), P(*b), mix(ink, card, 0.45), lw * 0.6, lw * 2.5, lw * 2)
        doc.add("Chart", Shape(polygon(pts[:-1], closed=False), stroke=line_col if style == "line" else shade(col, -0.1), width=lw, join="round", cap="round"))
        doc.add("Chart", Shape(polygon(pts[-2:], closed=False), stroke=col, width=lw * 1.3, cap="round"))
        tx, ty = pts[-1]
        dx, dy = tx - pts[-2][0], ty - pts[-2][1]
        dl = math.hypot(dx, dy) or 1
        ux, uy = dx / dl, dy / dl
        ah = lw * 5
        doc.add("Chart", Shape(polygon([(tx + ux * ah * 0.6, ty + uy * ah * 0.6), (tx - ux * ah + uy * ah * 0.6, ty - uy * ah - ux * ah * 0.6),
                                        (tx - ux * ah - uy * ah * 0.6, ty - uy * ah + ux * ah * 0.6)]), fill=col))
        pen.text(name.upper(), x0 + cw / 2, y0 + ch * 0.78, min(ch * 0.07, s * 0.019), ink, cw * 0.9, 1.6, role="body")
        lab = {"bull": "BULLISH", "bear": "BEARISH", "neutral": "EITHER WAY"}[bias]
        pw_ = cw * 0.36
        bc = {"bull": up, "bear": down, "neutral": mix(ink, bg, 0.4)}[bias]
        doc.add("Tags", Shape(rounded_rect(x0 + cw / 2 - pw_ / 2, y0 + ch * 0.86, pw_, ch * 0.08, ch * 0.04), fill=mix(bc, card, 0.8)))
        pen.text(lab, x0 + cw / 2, y0 + ch * 0.9, ch * 0.033, bc if not dark else mix(bc, "#FFFFFF", 0.2), pw_ * 0.8, 1.4, role="body")
    full = ("Chart Patterns Cheat Sheet, Head and Shoulders, Double Top, Triangles, Flags, Wedges and Cup and Handle with Breakouts, "
            "Trading Infographic Vector for Stock, Crypto and Forex Traders")
    shorts = ["Trading Chart Patterns Cheat Sheet", "Chart Patterns Infographic", "Chart Patterns"]
    desc = "Cheat sheet of 12 chart patterns with trend lines and breakout arrows, each named and marked bullish or bearish."
    return doc, dict(_info("chart_patterns", "Chart Patterns Cheat Sheet",
                           ["chart patterns", "cheat sheet", "head and shoulders", "double top", "triangle", "bull flag", "cup and handle"],
                           ["trading", "technical analysis", "stock market", "crypto trading", "forex", "investing", "education", "infographic"],
                           [up, down], bg), title_parts=(full, shorts, desc), must=["chart patterns", "trading"])


# ------------------------------------------------------------------ market heatmap (treemap)
def _squarify(vals, x, y, w, h):
    """Squarified treemap: rectangles for the values (sorted big to small) filling (x, y, w, h)."""
    out = []
    vals = list(vals)
    tot = sum(v for v, _ in vals)
    def worst(row, side):
        s_ = sum(v for v, _ in row)
        return max(max(side * side * v / (s_ * s_), (s_ * s_) / (side * side * v)) for v, _ in row)
    while vals:
        side = min(w, h)
        scale = w * h / tot
        row = [(vals[0][0] * scale, vals[0][1])]
        i = 1
        while i < len(vals):
            cand = row + [(vals[i][0] * scale, vals[i][1])]
            if worst(cand, side) <= worst(row, side):
                row = cand
                i += 1
            else:
                break
        rs = sum(v for v, _ in row)
        if w >= h:
            cw = rs / h
            yy = y
            for v, key in row:
                out.append((x, yy, cw, v / cw, key))
                yy += v / cw
            x, w = x + cw, w - cw
        else:
            chh = rs / w
            xx = x
            for v, key in row:
                out.append((xx, y, v / chh, chh, key))
                xx += v / chh
            y, h = y + chh, h - chh
        tot -= sum(v for v, _ in vals[:i])
        vals = vals[i:]
        if tot <= 0:
            break
    return out


def _ticker(rng, used):
    L = "ABCDEFGHJKLMNPRSTVWXZ"
    for _ in range(50):
        t = "".join(rng.choice(L) for _ in range(rng.choice([3, 4, 4])))
        if t not in used:
            used.add(t)
            return t
    return "XYZ"


def heatmap(rng, W, H, pal):
    """A stock market heatmap: sectors of tiles sized by (made-up) company size, colored by how much each moved,
    from deep red to deep green, with made-up tickers and percentages on the bigger tiles."""
    dark = rng.random() < 0.7
    bg = rng.choice(DARKS) if dark else "#F3F4F6"
    up, down = rng.choice(UP_DOWN)
    neutral = "#3A3F4B" if dark else "#D1D5DB"
    doc = _one_layer(Doc(W, H, bg))
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.03
    gap = s * 0.004
    mood = rng.choice(["green", "red", "mixed", "mixed"])
    bias = {"green": 1.2, "red": -1.2, "mixed": 0.0}[mood]
    nsec = rng.randint(6, 10)
    sectors = []
    for k in range(nsec):
        n = rng.randint(4, 14)
        sb = bias + rng.uniform(-1.2, 1.2)
        stocks = sorted(((rng.paretovariate(1.3), sb + rng.gauss(0, 1.3)) for _ in range(n)), reverse=True)
        sectors.append((sum(v for v, _ in stocks), stocks))
    sectors.sort(key=lambda t: -t[0])
    used = set()
    labels = rng.random() < 0.8
    for (sx, sy, sw, sh, k) in _squarify([(v, i) for i, (v, _) in enumerate(sectors)], m, m, W - 2 * m, H - 2 * m):
        stocks = sectors[k][1]
        hdr = min(s * 0.022, sh * 0.12) if labels and sh > s * 0.08 else 0
        if hdr:
            doc.add("Sectors", Shape(rect(sx + gap, sy + gap, sw - 2 * gap, hdr), fill=shade(bg, 0.12) if dark else "#E5E7EB"))
            doc.add("Sectors", Shape(rounded_rect(sx + gap * 3, sy + gap + hdr * 0.38, min(sw * 0.4, s * 0.12), hdr * 0.24, hdr * 0.12),
                                     fill=mix(neutral, "#FFFFFF" if dark else "#000000", 0.3)))
        tiles = _squarify([(v, i) for i, (v, _) in enumerate(stocks)], sx + gap, sy + gap + hdr, sw - 2 * gap, sh - 2 * gap - hdr)
        for (x, y, w, h, i) in tiles:
            chg = stocks[i][1]
            t = max(-1.0, min(1.0, chg / 3.0))
            col = mix(neutral, up, t) if t >= 0 else mix(neutral, down, -t)
            doc.add("Tiles", Shape(rect(x + gap / 2, y + gap / 2, max(0.0, w - gap), max(0.0, h - gap)), fill=col))
            if labels and w > s * 0.05 and h > s * 0.035:
                fh = min(w * 0.16, h * 0.22, s * 0.04)
                pen.text(_ticker(rng, used), x + w / 2, y + h / 2 - fh * 0.45, fh, "#FFFFFF", w * 0.8, 1.8, role="heading")
                pct = f"{'+' if chg >= 0 else '-'}{abs(chg):.2f}%"
                pen.text(pct, x + w / 2, y + h / 2 + fh * 0.75, fh * 0.55, mix("#FFFFFF", col, 0.15), w * 0.7, 1.4, role="body")
    word = {"green": "Bullish Green", "red": "Bearish Red", "mixed": "Red and Green"}[mood]
    return doc, _info("heatmap", f"{word} Stock Market Heatmap",
                      ["stock market heatmap", "treemap", "market map", "sectors", "stock tickers", "percent change"],
                      ["stock market", "trading", "finance", "investing", "data visualization", "economy", "stocks",
                       {"green": "bull market", "red": "bear market", "mixed": "market volatility"}[mood]], [up, down], bg)


# ------------------------------------------------------------------ depth chart and order book
def depth_chart(rng, W, H, pal):
    """A crypto exchange depth chart (stepped bid and ask walls meeting at the price), often with an order book
    beside it and a small price line chart above."""
    dark, bg, card, ink, sub, up, down = _theme(rng, 0.85)
    doc = _one_layer(Doc(W, H, bg))
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.04
    book = rng.random() < 0.65
    x1 = W - m - (W * 0.27 + m if book else 0)
    top_chart = rng.random() < 0.5
    cy0 = m + (H * 0.3 if top_chart else 0)
    doc.add("Panels", Shape(rounded_rect(m, cy0, x1 - m, H - m - cy0, s * 0.012), fill=card))
    px, py, pw, ph = m + s * 0.03, cy0 + s * 0.04, x1 - m - s * 0.06, H - m - cy0 - s * 0.08
    _grid(doc, px, py, px + pw, py + ph, mix(ink, card, 0.88), s * 0.0012, 8, 5)
    mid = px + pw * rng.uniform(0.45, 0.55)
    n = 40
    bids, asks = [], []
    cum = 0.0
    for i in range(n):
        cum += rng.paretovariate(1.6) * (1 + i / n)
        bids.append(cum)
    cum = 0.0
    for i in range(n):
        cum += rng.paretovariate(1.6) * (1 + i / n)
        asks.append(cum)
    mx = max(bids[-1], asks[-1]) * 1.1
    def steps(vals, x_from, x_to):
        pts = [(x_from, py + ph)]
        for i, v in enumerate(vals):
            x = x_from + (x_to - x_from) * i / n
            xn = x_from + (x_to - x_from) * (i + 1) / n
            y = py + ph - v / mx * ph
            pts += [(x, y), (xn, y)]
        pts.append((x_to, py + ph))
        return pts
    gap = pw * 0.01
    for vals, x_from, x_to, col in ((bids, mid - gap, px, up), (asks, mid + gap, px + pw, down)):
        pts = steps(vals, x_from, x_to)
        doc.add("Depth", Shape(polygon(pts), fill=mix(col, card, 0.72)))
        doc.add("Depth", Shape(polygon(pts[1:-1], closed=False), stroke=col, width=s * 0.003, join="miter"))
    _dash(doc, "Depth", (mid, py), (mid, py + ph), mix(ink, card, 0.5), s * 0.0015, s * 0.008, s * 0.006)
    doc.add("Depth", Shape(rounded_rect(mid - pw * 0.06, py - s * 0.015, pw * 0.12, s * 0.035, s * 0.01), fill=mix(ink, card, 0.15)))
    price = rng.uniform(1000, 70000)
    pen.text(f"{price:,.2f}", mid, py + s * 0.002, s * 0.016, card, pw * 0.11, 1.4, role="body")
    if top_chart:
        doc.add("Panels", Shape(rounded_rect(m, m, x1 - m, H * 0.3 - m * 0.6, s * 0.012), fill=card))
        v = _walk(rng, 80, rng.choice([0.2, -0.1, 0.1]))
        lo, hi = min(v), max(v)
        tx0, tx1, ty0, ty1 = m + s * 0.03, x1 - s * 0.03, m + s * 0.03, H * 0.3 - m * 0.6 - s * 0.01
        pts = [(tx0 + (tx1 - tx0) * i / 79, ty1 - (vv - lo) / (hi - lo + 1e-9) * (ty1 - ty0)) for i, vv in enumerate(v)]
        col = up if v[-1] >= v[0] else down
        doc.add("Price", Shape(polygon(pts + [(tx1, ty1), (tx0, ty1)]), fill=mix(col, card, 0.82)))
        doc.add("Price", Shape(polygon(pts, closed=False), stroke=col, width=s * 0.0028, join="round"))
    if book:
        bx0 = x1 + m
        bw = W - m - bx0
        doc.add("Panels", Shape(rounded_rect(bx0, m, bw, H - 2 * m, s * 0.012), fill=card))
        rows_ = 14
        rh = (H - 2 * m - s * 0.12) / (2 * rows_ + 1)
        y = m + s * 0.05
        for k, lab in enumerate(("PRICE", "AMOUNT", "TOTAL")):
            pen.text(lab, bx0 + bw * (0.18 + 0.32 * k), y, rh * 0.38, sub, bw * 0.28, 1.4, role="body")
        y += rh * 1.2
        p0 = price
        for side, col in (("ask", down), ("bid", up)):
            for k in range(rows_):
                kk = rows_ - 1 - k if side == "ask" else k
                pr = p0 + (kk + 1) * p0 * 0.0004 * (1 if side == "ask" else -1)
                amt = rng.uniform(0.01, 3.5)
                depth = rng.uniform(0.1, 1.0) * (0.4 + 0.6 * (kk + 1) / rows_)
                doc.add("Book", Shape(rect(bx0 + bw * (1 - depth), y - rh * 0.45, bw * depth, rh * 0.9), fill=mix(col, card, 0.82)))
                pen.text(f"{pr:,.2f}", bx0 + bw * 0.18, y, rh * 0.42, col, bw * 0.3, 1.4, role="body")
                pen.text(f"{amt:.4f}", bx0 + bw * 0.5, y, rh * 0.42, ink, bw * 0.28, 1.4, role="body")
                pen.text(f"{amt * pr / 1000:,.2f}K", bx0 + bw * 0.82, y, rh * 0.42, ink, bw * 0.28, 1.4, role="body")
                y += rh
            if side == "ask":
                pen.text(f"{p0:,.2f}", bx0 + bw * 0.3, y, rh * 0.7, up if rng.random() < 0.5 else down, bw * 0.5, 1.8, role="heading")
                y += rh
    return doc, _info("depth_chart", "Crypto Exchange Depth Chart and Order Book",
                      ["depth chart", "order book", "bid and ask", "crypto exchange", "market depth", "trading interface"],
                      ["cryptocurrency", "trading", "exchange", "fintech", "bitcoin trading", "user interface", "dark mode", "finance"],
                      [up, down], bg, tech=True)


# ------------------------------------------------------------------ trader's desk
def trading_desk(rng, W, H, pal):
    """A trader's desk seen from the front: two to four monitors full of charts on a desk, with a keyboard, a mouse,
    a coffee mug and a plant, in a calm room."""
    from .finance7 import updown
    up, down = updown(rng, pal)
    wall = rng.choice(["#E8EEF5", "#F3EDE4", "#E6F0EC", "#1E2433", "#2A2238", "#EEE7F5"])
    dark_room = luminance(wall) < 0.3
    desk = rng.choice(["#C49A6C", "#8B6B4E", "#E2D5C3", "#3B3F4A", "#F2F2F2"])
    doc = _one_layer(Doc(W, H, wall))
    pen = Pen(doc)
    s = min(W, H)
    floor_y = H * 0.82
    pen(rect(0, floor_y, W, H - floor_y), fill=shade(wall, -0.08 if not dark_room else 0.05))
    if rng.random() < 0.6:                # a window or a framed chart on the wall
        wx, wy, ww, wh = W * rng.choice([0.06, 0.74]), H * 0.06, W * 0.2, H * 0.26
        pen(rounded_rect(wx, wy, ww, wh, s * 0.01), fill=shade(wall, -0.15) if not dark_room else shade(wall, 0.12))
        pen(rect(wx + ww * 0.06, wy + wh * 0.08, ww * 0.88, wh * 0.84), fill=mix("#9AD1FF", wall, 0.4) if not dark_room else "#0B1020")
        if dark_room:
            for _ in range(12):
                pen(circle(wx + ww * rng.uniform(0.1, 0.9), wy + wh * rng.uniform(0.1, 0.6), s * 0.002), fill="#FFFFFF")
    dy = H * 0.66                         # desk top
    pen(rect(W * 0.04, dy, W * 0.92, H * 0.035), fill=desk)
    pen(rect(W * 0.04, dy + H * 0.035, W * 0.92, H * 0.012), fill=shade(desk, -0.2))
    for lx in (W * 0.08, W * 0.9):
        pen(rect(lx, dy + H * 0.047, W * 0.02, floor_y - dy - H * 0.047), fill=shade(desk, -0.3))
    n = rng.choice([2, 3, 3, 4])
    mw = W * (0.27 if n <= 3 else 0.21)
    mh = mw * 0.58
    total = n * mw + (n - 1) * W * 0.012
    x = W / 2 - total / 2
    frame = "#1F2937"
    scr = rng.choice(["#0B0F19", "#111827", "#0F172A"])
    kinds = rng.sample(["candles", "line", "depth", "bars", "heat", "candles"], n)
    for k in range(n):
        lift = (abs(k - (n - 1) / 2) < 0.6) * 0 + (0 if n < 4 else (H * 0.0 if k in (1, 2) else H * 0.02))
        top = dy - H * 0.06 - mh - lift
        pen(rect(x + mw / 2 - mw * 0.03, top + mh, mw * 0.06, dy - top - mh), fill="#374151")
        pen(rounded_rect(x + mw / 2 - mw * 0.15, dy - H * 0.012, mw * 0.3, H * 0.012, H * 0.004), fill="#374151")
        pen(rounded_rect(x, top, mw, mh, mw * 0.02), fill=frame)
        ix, iy, iw, ih = x + mw * 0.025, top + mw * 0.025, mw * 0.95, mh - mw * 0.05
        pen(rect(ix, iy, iw, ih), fill=scr)
        _grid(doc, ix + iw * 0.04, iy + ih * 0.1, ix + iw * 0.96, iy + ih * 0.9, mix("#FFFFFF", scr, 0.92), s * 0.0008, 6, 4)
        kind = kinds[k]
        if kind == "candles":
            nc = 26
            v = _walk(rng, nc + 1, rng.choice([0.3, -0.2, 0.1]))
            lo, hi = min(v) - 1, max(v) + 1
            Y = lambda q: iy + ih * 0.9 - (q - lo) / (hi - lo) * ih * 0.78        # noqa: E731
            for i in range(nc):
                o, c = v[i], v[i + 1]
                cx_ = ix + iw * (0.06 + 0.88 * (i + 0.5) / nc)
                col = up if c >= o else down
                hh, ll = max(o, c) + abs(rng.gauss(0, 0.4)), min(o, c) - abs(rng.gauss(0, 0.4))
                pen(rect(cx_ - iw * 0.002, Y(hh), iw * 0.004, Y(ll) - Y(hh)), fill=col)
                pen(rect(cx_ - iw * 0.012, Y(max(o, c)), iw * 0.024, max(ih * 0.01, Y(min(o, c)) - Y(max(o, c)))), fill=col)
        elif kind == "line":
            v = _walk(rng, 60, rng.choice([0.3, 0.1]))
            lo, hi = min(v), max(v)
            pts = [(ix + iw * (0.05 + 0.9 * i / 59), iy + ih * 0.88 - (q - lo) / (hi - lo + 1e-9) * ih * 0.72) for i, q in enumerate(v)]
            col = up if v[-1] > v[0] else down
            pen(polygon(pts + [(ix + iw * 0.95, iy + ih * 0.9), (ix + iw * 0.05, iy + ih * 0.9)]), fill=mix(col, scr, 0.75))
            pen(polygon(pts, closed=False), stroke=col, width=s * 0.0025, join="round")
        elif kind == "depth":
            midx = ix + iw / 2
            for sgn, col in ((-1, up), (1, down)):
                pts = [(midx, iy + ih * 0.9)]
                yv = iy + ih * 0.88
                for i in range(12):
                    xx = midx + sgn * iw * 0.45 * (i + 1) / 12
                    pts += [(pts[-1][0], yv)]
                    yv -= ih * rng.uniform(0.02, 0.08)
                    pts += [(xx, yv)]
                pts += [(midx + sgn * iw * 0.45, iy + ih * 0.9)]
                pen(polygon(pts), fill=mix(col, scr, 0.55))
        elif kind == "bars":
            for i in range(14):
                hh = ih * rng.uniform(0.15, 0.75)
                pen(rect(ix + iw * (0.06 + 0.88 * i / 14), iy + ih * 0.9 - hh, iw * 0.045, hh), fill=up if rng.random() < 0.6 else down)
        else:
            for i in range(8):
                for j in range(5):
                    t = rng.uniform(-1, 1)
                    pen(rect(ix + iw * (0.05 + 0.9 * i / 8), iy + ih * (0.1 + 0.8 * j / 5), iw * 0.105, ih * 0.15),
                        fill=mix("#3A3F4B", up, t) if t > 0 else mix("#3A3F4B", down, -t))
        x += mw + W * 0.012
    # keyboard, mouse, mug, plant
    kx, kw = W / 2 - W * 0.13, W * 0.26
    pen(rounded_rect(kx, dy - H * 0.018, kw, H * 0.022, H * 0.006), fill="#2B2F38" if not dark_room else "#3A3F4B")
    pen(rounded_rect(kx + kw + W * 0.03, dy - H * 0.016, W * 0.03, H * 0.018, H * 0.009), fill="#2B2F38" if not dark_room else "#3A3F4B")
    mx_ = W * rng.choice([0.2, 0.78])
    mug = rng.choice(["#FFFFFF", "#F97316", "#3B82F6", "#111827"])
    pen(rounded_rect(mx_, dy - H * 0.06, W * 0.03, H * 0.06, W * 0.004), fill=mug)
    pen(circle(mx_ + W * 0.034, dy - H * 0.035, H * 0.014), stroke=mug, width=W * 0.005)
    if rng.random() < 0.7:
        px_ = W * (0.88 if mx_ < W / 2 else 0.1)
        pen(polygon([(px_ - W * 0.022, dy - H * 0.07), (px_ + W * 0.022, dy - H * 0.07), (px_ + W * 0.016, dy), (px_ - W * 0.016, dy)]),
            fill=rng.choice(["#E8E2D6", "#C2703D", "#FFFFFF"]))
        for k in range(7):
            a = -math.pi / 2 + (k - 3) * 0.32
            L = H * rng.uniform(0.08, 0.14)
            pen(polygon([(px_, dy - H * 0.07), (px_ + math.cos(a - 0.12) * L * 0.5, dy - H * 0.07 + math.sin(a - 0.12) * L * 0.5),
                         (px_ + math.cos(a) * L, dy - H * 0.07 + math.sin(a) * L), (px_ + math.cos(a + 0.12) * L * 0.5, dy - H * 0.07 + math.sin(a + 0.12) * L * 0.5)]),
                fill=rng.choice(["#2F855A", "#38A169", "#276749"]))
    return doc, _info("trading_desk", "Stock Trader Desk with Multiple Monitors",
                      ["trading desk", "multiple monitors", "stock charts", "candlestick chart", "workspace", "trader"],
                      ["stock market", "day trading", "crypto trading", "finance", "investing", "home office", "workplace", "technology"],
                      [up, down], wall, tech=True)


# ------------------------------------------------------------------ bull versus bear
def bull_bear(rng, W, H, pal):
    """Bull versus bear market: the frame split in two, a green rising chart on one side and a red falling one on the
    other, with big up and down arrows."""
    up, down = rng.choice(UP_DOWN)
    dark = rng.random() < 0.6
    bg = rng.choice(DARKS) if dark else "#F7F7F7"
    doc = _one_layer(Doc(W, H, bg))
    pen = Pen(doc)
    s = min(W, H)
    split = rng.choice(["vertical", "diagonal"])
    lt, rt = mix(up, bg, 0.88 if not dark else 0.82), mix(down, bg, 0.88 if not dark else 0.82)
    if split == "vertical":
        pen(rect(0, 0, W / 2, H), fill=lt)
        pen(rect(W / 2, 0, W / 2, H), fill=rt)
    else:
        pen(polygon([(0, 0), (W * 0.6, 0), (W * 0.4, H), (0, H)]), fill=lt)
        pen(polygon([(W * 0.6, 0), (W, 0), (W, H), (W * 0.4, H)]), fill=rt)
    for side, col, drift in ((0, up, 0.5), (1, down, -0.5)):
        x0, x1 = (W * 0.05, W * 0.45) if side == 0 else (W * 0.55, W * 0.95)
        n = 22
        v = _walk(rng, n + 1, drift)
        lo, hi = min(v) - 1, max(v) + 1
        Y = lambda q: H * 0.85 - (q - lo) / (hi - lo) * H * 0.6         # noqa: E731
        for i in range(n):
            o, c = v[i], v[i + 1]
            cx_ = x0 + (x1 - x0) * (i + 0.5) / n
            cc = up if c >= o else down
            hh, ll = max(o, c) + abs(rng.gauss(0, 0.5)), min(o, c) - abs(rng.gauss(0, 0.5))
            bw = (x1 - x0) / n * 0.6
            pen(rect(cx_ - bw * 0.07, Y(hh), bw * 0.14, Y(ll) - Y(hh)), fill=cc)
            pen(rect(cx_ - bw / 2, Y(max(o, c)), bw, max(H * 0.004, Y(min(o, c)) - Y(max(o, c)))), fill=cc)
        ax, ay = (x0 + x1) / 2, H * 0.22
        r = s * 0.09
        sgn = -1 if side == 0 else 1
        pen(polygon([(ax, ay + sgn * r), (ax - r * 0.9, ay - sgn * r * 0.1), (ax - r * 0.35, ay - sgn * r * 0.1), (ax - r * 0.35, ay - sgn * r * 0.9),
                     (ax + r * 0.35, ay - sgn * r * 0.9), (ax + r * 0.35, ay - sgn * r * 0.1), (ax + r * 0.9, ay - sgn * r * 0.1)]), fill=col)
        pen.text("BULL MARKET" if side == 0 else "BEAR MARKET", ax, H * 0.93, s * 0.04, col if not dark else mix(col, "#FFFFFF", 0.15),
                 (x1 - x0) * 0.9, 2.0, role="heading")
    return doc, _info("bull_bear", "Bull Versus Bear Market",
                      ["bull market", "bear market", "bull vs bear", "candlestick chart", "up and down arrows", "rising and falling"],
                      ["stock market", "trading", "investing", "finance", "economy", "market trend", "crypto", "volatility"], [up, down], bg)


STYLES = {"candle_patterns": "Candlestick patterns cheat sheet", "chart_patterns": "Chart patterns cheat sheet",
          "heatmap": "Stock market heatmap", "depth_chart": "Crypto depth chart and order book", "trading_desk": "Trader desk with monitors",
          "bull_bear": "Bull versus bear market"}
GENERATORS = {"candle_patterns": candle_patterns, "chart_patterns": chart_patterns, "heatmap": heatmap, "depth_chart": depth_chart,
              "trading_desk": trading_desk, "bull_bear": bull_bear}
