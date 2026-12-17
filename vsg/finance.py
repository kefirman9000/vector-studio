"""Finance and business artwork: stock charts, growth bars, coin stacks, blockchain,
finance doodles and a world-trade map grid. Flat colors only, no text or logos."""
import math

from . import anim as _A

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_open, shade, mix, luminance, contrast
from .params import S, cells, count, spacing, var, blocked, get
from .tech import _dark_bg, _bright, circuit_shapes

STYLES = {
    "candles": "Stock market candlesticks",
    "linechart": "Stock line chart",
    "growth": "Business growth bars",
    "coins": "Coin stacks and savings",
    "blockchain": "Blockchain cubes",
    "doodles": "Finance icon doodles",
}


def _area(W, H):
    """Where the main subject goes, leaving the copy space clear."""
    cs = get().copy_space
    return {"left": (0.5 * W, 0, W, H), "right": (0, 0, 0.5 * W, H), "center": (0.52 * W, 0, W, H),
            "top": (0, 0.45 * H, W, H), "bottom": (0, 0, W, 0.55 * H)}.get(cs, (0, 0, W, H))


def _info(style, subject, motifs, tags, colors, bg, tech=False):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs, "tags": tags, "colors": colors,
            "bg": bg, "size_class": "large_digital", "tech": tech, "adobe_category": 3,
            "ss_categories": ["Business/Finance", "Technology" if tech else "Backgrounds/Textures"]}


def _colors(rng, pal, dark_p=0.6):
    bg = _dark_bg(pal) if rng.random() < dark_p else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    return bg, c1, c2


def _grid(doc, x0, y0, x1, y1, col, lw, nx, ny):
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        doc.add("Grid", Shape(polygon([(x, y0), (x, y1)], closed=False), stroke=col, width=lw, cap="butt"))
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        doc.add("Grid", Shape(polygon([(x0, y), (x1, y)], closed=False), stroke=col, width=lw, cap="butt"))


def _walk(rng, n, drift):
    v, out = 0.0, []
    for _ in range(n):
        v += rng.gauss(drift, 1.0) * var(1.0)
        out.append(v)
    return out


def candles(rng, W, H, pal):
    """A candlestick chart: rising, falling, sideways or V-shaped; filled or hollow candles; optional volume bars,
    moving averages, Bollinger bands, an RSI panel underneath and a price tag on the last close."""
    bg, up, down = _colors(rng, pal, 0.7)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    lw = min(W, H) * 0.0012
    _grid(doc, ax0, ay0, ax1, ay1, mix(up, bg, 0.88), lw, cells(16, 4, 60), cells(9, 3, 40))
    n = cells(rng.randint(40, 80), 12, 220)
    trend = rng.choice(["up", "up", "down", "side", "v"])
    if trend == "v":
        half = n // 2
        closes = _walk(rng, half, -0.45)
        closes += [closes[-1] + v for v in _walk(rng, n + 1 - half, 0.5)]
    else:
        closes = _walk(rng, n + 1, {"up": rng.uniform(0.15, 0.45), "down": -rng.uniform(0.2, 0.45), "side": 0.0}[trend])
    lo, hi = min(closes) - 2, max(closes) + 2
    rsi = rng.random() < 0.3
    vol = rng.random() < 0.6 and not rsi
    top = ay0 + ph * 0.1
    bot = ay0 + ph * (0.62 if rsi else (0.72 if vol else rng.choice([0.72, 0.88])))
    Y = lambda v: bot - (v - lo) / (hi - lo) * (bot - top)      # noqa: E731
    step = pw / (n + 1)
    bw = step * rng.uniform(0.45, 0.65)
    hollow = rng.random() < 0.25
    neutral = "#FFFFFF" if luminance(bg) < 0.3 else "#000000"
    def X(i):
        return ax0 + step * (i + 1)
    k = rng.choice([5, 8, 12])
    ma = [sum(closes[max(0, i - k):i + 1]) / len(closes[max(0, i - k):i + 1]) for i in range(n + 1)]
    if rng.random() < 0.3:     # Bollinger bands behind the candles
        sd = [(sum((c - ma[i]) ** 2 for c in closes[max(0, i - k):i + 1]) / len(closes[max(0, i - k):i + 1])) ** 0.5 * 2 + 0.5 for i in range(n + 1)]
        upper = [(X(i - 1), Y(ma[i] + sd[i])) for i in range(1, n + 1)]
        lower = [(X(i - 1), Y(ma[i] - sd[i])) for i in range(1, n + 1)]
        doc.add("Bands", Shape(polygon(upper + lower[::-1]), fill=mix(up, bg, 0.88)))
        for line in (upper, lower):
            doc.add("Bands", Shape(smooth_open(line), stroke=mix(up, bg, 0.5), width=lw * 1.5))
    for i in range(n):
        o, c = closes[i], closes[i + 1]
        h, l = max(o, c) + abs(rng.gauss(0, 0.6)), min(o, c) - abs(rng.gauss(0, 0.6))
        x = X(i)
        col = up if c >= o else down
        doc.add("Wicks", Shape(polygon([(x, Y(h)), (x, Y(l))], closed=False), stroke=col, width=bw * 0.14, cap="butt"))
        y0, y1 = sorted((Y(o), Y(c)))
        if hollow and c >= o:
            doc.add("Candles", Shape(rect(x - bw / 2, y0, bw, max(y1 - y0, ph * 0.004)), fill=bg, stroke=col, width=bw * 0.14))
        else:
            doc.add("Candles", Shape(rect(x - bw / 2, y0, bw, max(y1 - y0, ph * 0.004)), fill=col))
        if vol:
            vh = ph * 0.14 * rng.uniform(0.2, 1.0)
            doc.add("Volume", Shape(rect(x - bw / 2, ay1 - vh - ph * 0.02, bw, vh), fill=mix(col, bg, 0.55)))
    if rng.random() < 0.75:   # moving averages
        doc.add("Trend", Shape(smooth_open([(X(i - 1), Y(ma[i])) for i in range(1, n + 1)]), stroke=mix(up, neutral, 0.35),
                               width=lw * 3, cap="round"))
        if rng.random() < 0.4:
            k2 = k * 3
            ma2 = [(X(i - 1), Y(sum(closes[max(0, i - k2):i + 1]) / len(closes[max(0, i - k2):i + 1]))) for i in range(1, n + 1)]
            doc.add("Trend", Shape(smooth_open(ma2), stroke=mix(down, neutral, 0.3), width=lw * 3, cap="round"))
    if rsi:                   # an oscillator panel under the chart
        p0, p1 = ay0 + ph * 0.7, ay1 - ph * 0.04
        doc.add("RSI", Shape(rect(ax0 + pw * 0.01, p0, pw * 0.98, p1 - p0), fill=mix(up, bg, 0.94)))
        for f in (0.3, 0.7):
            yy = p1 - (p1 - p0) * f
            doc.add("RSI", Shape(polygon([(ax0, yy), (ax1, yy)], closed=False), stroke=mix(neutral, bg, 0.6), width=lw))
        pts = []
        for i in range(n):                     # follows the last few candles' momentum, swinging around the middle
            mom = closes[i + 1] - closes[max(0, i - 6)]
            v = 0.5 + 0.4 * math.tanh(mom / 3.0) + rng.uniform(-0.03, 0.03)
            pts.append((X(i), p1 - (p1 - p0) * min(0.95, max(0.05, v))))
        doc.add("RSI", Shape(smooth_open(pts), stroke=mix(up, neutral, 0.2), width=lw * 2.4))
    if rng.random() < 0.5:    # price tag on the last close with a dashed line across
        yc = Y(closes[-1])
        col = up if closes[-1] >= closes[-2] else down
        x = ax0
        while x < ax1 - pw * 0.06:
            doc.add("Price", Shape(polygon([(x, yc), (min(x + pw * 0.008, ax1), yc)], closed=False), stroke=col, width=lw * 1.2))
            x += pw * 0.016
        doc.add("Price", Shape(rounded_rect(ax1 - pw * 0.055, yc - ph * 0.018, pw * 0.05, ph * 0.036, ph * 0.008), fill=col))
        doc.add("Price", Shape(rounded_rect(ax1 - pw * 0.045, yc - ph * 0.004, pw * 0.03, ph * 0.008, ph * 0.004), fill=bg))
    word = {"up": "Rising", "down": "Falling", "side": "Sideways", "v": "Recovering"}[trend]
    motifs = ["candlestick chart", "stock market", "trading chart", "stock exchange", "forex"]
    tags = ["finance", "investment", "trading", "stocks", "economy", "business", "crypto trading"]
    tags.append({"up": "market growth", "down": "bear market", "side": "consolidation", "v": "market recovery"}[trend])
    if rsi:
        motifs.append("indicator")
    return doc, _info("candles", f"{word} Stock Market Candlestick Chart", motifs, tags, [up, down], bg)


def linechart(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.65)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    lw = min(W, H) * 0.0012
    _grid(doc, ax0, ay0, ax1, ay1, mix(c1, bg, 0.88), lw, cells(12, 4, 50), cells(8, 3, 40))
    nl = rng.choice([1, 1, 2, 3])
    for j in range(nl):
        n = cells(rng.randint(18, 34), 6, 120)
        vals = _walk(rng, n, rng.uniform(0.1, 0.5))
        lo, hi = min(vals) - 1, max(vals) + 1
        top, bot = ay0 + ph * (0.15 + 0.08 * j), ay0 + ph * (0.85 - 0.05 * j)
        pts = [(ax0 + pw * i / (n - 1), bot - (v - lo) / (hi - lo) * (bot - top)) for i, v in enumerate(vals)]
        col = [c1, c2, mix(c1, c2, 0.5)][j]
        if _A.t() is not None:                           # videos: the line draws itself left to right, holds, then fades
            tt = _A.t()
            prog = min(1.0, tt / 0.7) if tt < 0.7 else 1.0
            prog = prog * prog * (3 - 2 * prog)
            vis = 1.0 if tt < 0.86 else max(0.0, 1 - (tt - 0.86) / 0.12)
            xe = ax0 + pw * min(1.0, prog * (1 + 0.12 * j) - 0.12 * j) if prog > 0 else ax0
            from .science import _clip_x, _y_at
            seg = _clip_x(pts, ax0 - 1, xe)
            cl = mix(bg, col, vis)
            if len(seg) > 1:
                if j == 0:
                    for k, tk in enumerate((0.85, 0.75, 0.62)):
                        yoff = ph * 0.06 * k
                        doc.add("Area", Shape(polygon([(x, min(ay1, y + yoff)) for x, y in seg] + [(seg[-1][0], ay1), (ax0, ay1)]),
                                              fill=mix(bg, mix(col, bg, tk), vis)))
                doc.add("Lines", Shape(polygon(seg, closed=False), stroke=cl, width=lw * 4, cap="round", join="round"))
                if j == 0:
                    for (x, y) in pts[:: max(1, n // 8)] + [pts[-1]]:
                        if x <= xe:
                            doc.add("Points", Shape(circle(x, y, lw * 7), fill=bg, stroke=cl, width=lw * 3))
                ye = _y_at(pts, min(xe, pts[-1][0] - 1e-6)) or seg[-1][1]
                for rk, a_ in ((9, 0.25), (5, 0.5), (2.5, 1.0)):            # the glowing tip
                    doc.add("Points", Shape(circle(seg[-1][0], ye, lw * rk), fill=mix(bg, mix(col, "#FFFFFF", 0.5), a_ * vis)))
            continue
        if j == 0:
            area = list(pts) + [(ax1, ay1), (ax0, ay1)]
            for k, t in enumerate((0.85, 0.75, 0.62)):   # stepped "gradient" under the line
                yoff = ph * 0.06 * k
                doc.add("Area", Shape(polygon([(x, min(ay1, y + yoff)) for x, y in pts] + [(ax1, ay1), (ax0, ay1)]),
                                      fill=mix(col, bg, t)))
        doc.add("Lines", Shape(polygon(pts, closed=False), stroke=col, width=lw * 4, cap="round", join="round"))
        if j == 0:
            for (x, y) in pts[:: max(1, n // 8)] + [pts[-1]]:
                doc.add("Points", Shape(circle(x, y, lw * 7), fill=bg, stroke=col, width=lw * 3))
    return doc, _info("linechart", "Stock Market Line Graph",
                      ["line chart", "stock graph", "financial chart", "market data", "line graph"],
                      ["finance", "investment", "growth", "economy", "business analytics", "statistics", "trading"],
                      [c1, c2], bg)


def _arrow(doc, pts, col, w, layer="Arrow"):
    doc.add(layer, Shape(polygon(pts, closed=False), stroke=col, width=w, cap="round", join="round"))
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    a = math.atan2(yb - ya, xb - xa)
    L = w * 3.2
    head = [(xb + math.cos(a) * w * 0.8, yb + math.sin(a) * w * 0.8),
            (xb - math.cos(a - 0.5) * L, yb - math.sin(a - 0.5) * L),
            (xb - math.cos(a + 0.5) * L, yb - math.sin(a + 0.5) * L)]
    doc.add(layer, Shape(polygon(head), fill=col))


def growth(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.4)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    n = cells(rng.randint(5, 9), 3, 30)
    gap = pw * 0.8 / n
    bw = gap * rng.uniform(0.5, 0.72)
    base = ay0 + ph * 0.86
    cols = pal.colors if len(pal.colors) > 2 else [c1, c2]
    cols = [c for c in cols if contrast(c, bg) > 1.4] or [c1, c2]
    two = rng.random() < 0.5
    tops = []
    for i in range(n):
        h = ph * (0.12 + 0.6 * (i + 1) / n) * rng.uniform(0.85, 1.05)
        x = ax0 + pw * 0.1 + gap * i + (gap - bw) / 2
        col = cols[i % len(cols)] if two else c1
        doc.add("Bars", Shape(rounded_rect(x, base - h, bw, h, bw * 0.12), fill=col))
        doc.add("Bars", Shape(rect(x + bw * 0.62, base - h + bw * 0.12, bw * 0.38, h - bw * 0.12), fill=shade(col, -0.15)))
        tops.append((x + bw / 2, base - h))
    doc.add("Base", Shape(rect(ax0 + pw * 0.06, base, pw * 0.88, ph * 0.012), fill=mix(c2, bg, 0.3)))
    pts = [(ax0 + pw * 0.08, base - ph * 0.08)]
    for i, (x, y) in enumerate(tops):
        pts.append((x, y - ph * (0.1 if i % 2 == 0 else 0.03)))
    pts.append((ax0 + pw * 0.95, tops[-1][1] - ph * 0.12))
    _arrow(doc, pts, c2, min(W, H) * 0.012)
    return doc, _info("growth", "Business Growth Bar Chart",
                      ["bar chart", "growth chart", "rising arrow", "graph", "progress"],
                      ["business", "success", "finance", "profit", "development", "sales growth", "economy", "increase"],
                      [c1, c2], bg)


def coins(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.35)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    n = cells(rng.randint(4, 7), 3, 16)
    gap = pw * 0.84 / n
    r = gap * 0.36
    ch = r * 0.28
    base = ay0 + ph * 0.84
    gold = c1
    for i in range(n):
        x = ax0 + pw * 0.08 + gap * (i + 0.5)
        k = max(1, int((i + 1) / n * (ph * 0.55 / ch)))
        for j in range(k):
            y = base - j * ch
            jit = var(r * 0.04) * rng.uniform(-1, 1)
            doc.add("Coins", Shape(rect(x - r + jit, y - ch * 0.5, 2 * r, ch), fill=shade(gold, -0.18)))
            doc.add("Coins", Shape(ellipse(x + jit, y + ch * 0.5, r, r * 0.32), fill=shade(gold, -0.18)))
            doc.add("Coins", Shape(ellipse(x + jit, y - ch * 0.5, r, r * 0.32), fill=gold))
        ty = base - (k - 1) * ch - ch * 0.5
        doc.add("Coins", Shape(ellipse(x, ty, r * 0.7, r * 0.22), stroke=shade(gold, -0.25), width=r * 0.05))
    if rng.random() < 0.75:
        pts = [(ax0 + pw * 0.06, base - ph * 0.15), (ax0 + pw * 0.4, base - ph * 0.35), (ax0 + pw * 0.55, base - ph * 0.3),
               (ax0 + pw * 0.92, base - ph * 0.72)]
        _arrow(doc, pts, c2, min(W, H) * 0.011)
    doc.add("Ground", Shape(rect(ax0 + pw * 0.04, base + r * 0.32, pw * 0.92, ph * 0.01), fill=mix(c2, bg, 0.4)))
    return doc, _info("coins", "Growing Coin Stacks",
                      ["coin stacks", "gold coins", "money", "savings", "rising arrow"],
                      ["finance", "investment", "banking", "wealth", "budget", "profit", "economy", "pension"],
                      [c1, c2], bg)


def _cube(cx, cy, s):
    h = s * 0.5
    top = [(cx, cy - s), (cx + s * 0.87, cy - h), (cx, cy), (cx - s * 0.87, cy - h)]
    left = [(cx - s * 0.87, cy - h), (cx, cy), (cx, cy + s), (cx - s * 0.87, cy + h)]
    right = [(cx + s * 0.87, cy - h), (cx + s * 0.87, cy + h), (cx, cy + s), (cx, cy)]
    return top, left, right


def blockchain(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.75)
    doc = Doc(W, H, bg)
    lw = min(W, H) * 0.002
    if rng.random() < 0.6:
        for sh in circuit_shapes(rng, W, H, mix(c1, bg, 0.82), mix(c2, bg, 0.75), bg):
            doc.add("Circuit", sh)
    s = S(min(W, H) * rng.uniform(0.05, 0.075))
    pts = []
    tries = 0
    target = count(rng.randint(9, 16), 3, 80)
    while len(pts) < target and tries < 4000:
        tries += 1
        x, y = rng.uniform(0.08, 0.92) * W, rng.uniform(0.12, 0.88) * H
        if blocked(x, y, W, H, s) or any((x - a) ** 2 + (y - b) ** 2 < spacing(s * 3.2) ** 2 for a, b in pts):
            continue
        pts.append((x, y))
    pts.sort()
    for i, (x, y) in enumerate(pts):
        near = sorted(pts[:i], key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[:2]
        for (a, b) in near:
            doc.add("Links", Shape(polygon([(x, y), (a, b)], closed=False), stroke=mix(c1, bg, 0.4), width=lw * 2.2, cap="round"))
            for t in (0.33, 0.66):
                doc.add("Links", Shape(circle(x + (a - x) * t, y + (b - y) * t, lw * 3), fill=c2))
    for (x, y) in pts:
        k = s * rng.uniform(0.75, 1.1)
        top, left, right = _cube(x, y, k)
        hi = rng.random() < 0.25
        base = c2 if hi else c1
        doc.add("Blocks", Shape(polygon(top), fill=shade(base, 0.2)))
        doc.add("Blocks", Shape(polygon(left), fill=base))
        doc.add("Blocks", Shape(polygon(right), fill=shade(base, -0.3)))
    return doc, _info("blockchain", "Blockchain Technology Network",
                      ["blockchain", "connected blocks", "isometric cubes", "crypto network", "distributed ledger"],
                      ["cryptocurrency", "fintech", "technology", "digital money", "decentralized", "web3", "finance"],
                      [c1, c2], bg, tech=True)


FIN_ICONS = ["wallet", "coins", "card", "bank", "percent", "trend", "chart", "dollar", "piggy", "briefcase", "target", "calculator"]


def doodles(rng, W, H, pal):
    from .icons import _draw_icon
    bg, c1, c2 = _colors(rng, pal, 0.45)
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.11, 0.16))
    from .layout import points
    pts, tilt, _ = points(rng, W, H, cell * 0.95, 400)
    style = rng.choice(["line", "line", "duotone", "circle"])
    ink = c1 if style != "circle" else bg
    for i, (x, y) in enumerate(pts):
        name = rng.choice(FIN_ICONS)
        size = cell * (rng.uniform(0.42, 0.5) if style == "circle" else rng.uniform(0.62, 0.8))
        _draw_icon(doc, name, style, i, x, y, cell * 0.85, size, c1, [c2, mix(c1, c2, 0.5)], bg, luminance(bg) < 0.3)
    return doc, _info("doodles", "Finance and Money Icons Pattern",
                      ["finance icons", "money doodles", "wallet", "coins", "bank"],
                      ["finance", "banking", "business", "investment", "economy", "payment", "savings", "budget"],
                      [c1, c2], bg)


GENERATORS = {"candles": candles, "linechart": linechart, "growth": growth, "coins": coins,
              "blockchain": blockchain, "doodles": doodles}

from . import finance2 as _f2      # noqa: E402  crypto coins, trading app, dashboard, money, arrows
STYLES.update(_f2.STYLES)
GENERATORS.update(_f2.GENERATORS)
from . import finance3 as _f3      # noqa: E402  phone app, cards, piggy bank, gold, report, bank
STYLES.update(_f3.STYLES)
GENERATORS.update(_f3.GENERATORS)
from . import finance4 as _f4      # noqa: E402  receipt, payment terminal, tax, wallet, exchange, savings jar, tickers
STYLES.update(_f4.STYLES)
GENERATORS.update(_f4.GENERATORS)
from . import finance5 as _f5      # noqa: E402  tax and accounting scenes
STYLES.update(_f5.STYLES)
GENERATORS.update(_f5.GENERATORS)
from . import finance6 as _f6      # noqa: E402  pattern cheat sheets, heatmap, depth chart, trader desk, bull vs bear
STYLES.update(_f6.STYLES)
GENERATORS.update(_f6.GENERATORS)
from . import finance7 as _f7      # noqa: E402  stock charts on angled screens, 3D bar charts on a grid floor
STYLES.update(_f7.STYLES)
GENERATORS.update(_f7.GENERATORS)
from . import finance8 as _f8      # noqa: E402  portfolio dashboard, contactless payment
STYLES.update(_f8.STYLES)
GENERATORS.update(_f8.GENERATORS)
from . import finance9 as _f9      # noqa: E402  isometric growth and money, 3D crypto coins
STYLES.update(_f9.STYLES)
GENERATORS.update(_f9.GENERATORS)
from . import people2 as _pp      # noqa: E402  raised hands with finance icons
STYLES["hands_finance"] = "Raised hands with finance icons"
GENERATORS["hands_finance"] = _pp.THEMED["finance"]
from . import finance10 as _f10      # noqa: E402  AI trading balance, blockchain cubes, outline illustration
STYLES.update(_f10.STYLES)
GENERATORS.update(_f10.GENERATORS)
from . import outline2 as _o2      # noqa: E402  outline illustrations built from separate objects (replaces the first version)
GENERATORS["outline_finance"] = _o2.GENERATORS["outline_finance"]
from . import neon_iso as _ni      # noqa: E402  neon isometric: holographic trading platform, glass bank
STYLES.update(_ni.STYLES)
GENERATORS.update(_ni.GENERATORS)

from . import cyber3 as _c3      # noqa: E402  digital chain links, gold crypto coin on a trading screen
STYLES.update(_c3.FINANCE_STYLES)
GENERATORS.update(_c3.FINANCE)

from . import news as _news_f  # noqa: E402  angled market screens and the fintech dashboard scene
for _k in ("market_board", "sector_screen", "index_screen", "fintech_scene"):
    STYLES[_k] = _news_f._n3.STYLES[_k]
    GENERATORS[_k] = _news_f._n3.GENERATORS[_k]
for _k in ("hex_globe", "iso_bank", "iso_phone"):
    STYLES[_k] = _news_f._n4.STYLES[_k]
    GENERATORS[_k] = _news_f._n4.GENERATORS[_k]


from . import oil as _oil  # noqa: E402
STYLES.update(_oil.STYLES)
GENERATORS.update(_oil.GENERATORS)
