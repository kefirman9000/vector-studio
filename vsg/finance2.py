"""More finance and crypto artwork: generic crypto coins (no real logos), a trading app screen,
a fintech dashboard, falling money, a 3D growth arrow and a market crash chart.
"""
import math

from .core import Doc, Shape, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix, contrast, luminance
from .params import S, cells, count, var, get
from .tech import _dark_bg, circuit_shapes
from .finance import _area, _info, _colors, _grid, _walk

COIN_COLS = [("#F2B705", "#C98A00"), ("#C0C7D1", "#8A939E"), ("#4F7CFF", "#2B4FC9"), ("#8B5CF6", "#5B32C9"),
             ("#22C55E", "#15803D"), ("#F97316", "#C2410C"), ("#14B8A6", "#0F766E")]


def _emblem(doc, cx, cy, r, col, kind):
    """A made-up token mark (never a real currency logo)."""
    lw = r * 0.09
    if kind == "hex":
        pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in [math.pi / 6 + k * math.pi / 3 for k in range(6)]]
        doc.add("Emblems", Shape(polygon(pts), stroke=col, width=lw, join="round"))
        doc.add("Emblems", Shape(polygon([pts[4], (cx, cy), pts[0]], closed=False), stroke=col, width=lw, join="round"))
        doc.add("Emblems", Shape(polygon([(cx, cy), pts[2]], closed=False), stroke=col, width=lw))
    elif kind == "network":     # three linked nodes
        pts = [(cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a)) for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)]
        doc.add("Emblems", Shape(polygon(pts), stroke=col, width=lw))
        for (x, y) in pts:
            doc.add("Emblems", Shape(circle(x, y, r * 0.24), fill=col))
    elif kind == "rings":
        for k, rr in enumerate((r, r * 0.62)):
            doc.add("Emblems", Shape(circle(cx, cy, rr), stroke=col, width=lw))
        doc.add("Emblems", Shape(circle(cx, cy, r * 0.22), fill=col))
    elif kind == "bars":
        for k in range(3):
            h = r * (0.7 + 0.45 * k)
            doc.add("Emblems", Shape(rounded_rect(cx - r * 0.75 + k * r * 0.55, cy + r * 0.7 - h, r * 0.38, h, r * 0.08), fill=col))
    else:   # chain
        for k in (-1, 1):
            doc.add("Emblems", Shape(rounded_rect(cx - r * 0.55 + k * r * 0.33, cy - r * 0.32, r * 1.1, r * 0.64, r * 0.32),
                                     stroke=col, width=lw * 1.2))


def _coin(doc, cx, cy, r, face, edge, kind, tilt=1.0):
    th = r * 0.16
    doc.add("Coins", Shape(ellipse(cx, cy + th, r, r * tilt), fill=shade(edge, -0.15)))
    doc.add("Coins", Shape(rect(cx - r, cy, 2 * r, th), fill=shade(edge, -0.15)))
    doc.add("Coins", Shape(ellipse(cx, cy, r, r * tilt), fill=face))
    doc.add("Coins", Shape(ellipse(cx, cy, r * 0.84, r * 0.84 * tilt), fill=mix(face, edge, 0.35)))
    doc.add("Coins", Shape(ellipse(cx, cy, r * 0.78, r * 0.78 * tilt), fill=face))
    if tilt > 0.85:
        _emblem(doc, cx, cy, r * 0.42, shade(edge, -0.25), kind)


def crypto_coins(rng, W, H, pal):
    bg = _dark_bg(pal) if rng.random() < 0.75 else pal.bg
    dark = luminance(bg) < 0.35
    doc = Doc(W, H, bg)
    c1 = mix(rng.choice(COIN_COLS)[0], bg, 0.75)
    if rng.random() < 0.7:
        for sh in circuit_shapes(rng, W, H, mix(c1, bg, 0.5), mix(c1, bg, 0.3), bg):
            doc.add("Circuit", sh)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    n = count(rng.randint(3, 6), 1, 12)
    R = S(min(pw, ph) * rng.uniform(0.15, 0.22))
    placed = []
    kinds = ["hex", "network", "rings", "bars", "chain"]
    rng.shuffle(kinds)
    cols = COIN_COLS[:]
    rng.shuffle(cols)
    for k in range(n * 30):
        if len(placed) >= n:
            break
        r = R * (1.0 if not placed else rng.uniform(0.5, 0.85))
        x, y = rng.uniform(ax0 + r * 1.1, ax1 - r * 1.1), rng.uniform(ay0 + r * 1.2, ay1 - r * 1.3)
        if any(math.hypot(x - a, y - b) < (r + rr) * 1.05 for a, b, rr in placed):
            continue
        placed.append((x, y, r))
    placed.sort(key=lambda p: p[2])
    for i, (x, y, r) in enumerate(placed):
        face, edge = cols[i % len(cols)]
        tilt = 1.0 if rng.random() < 0.75 else rng.uniform(0.35, 0.6)
        if dark and tilt == 1.0:   # soft glow behind
            for g, t in ((1.5, 0.92), (1.25, 0.85)):
                doc.add("Glow", Shape(circle(x, y, r * g), fill=mix(face, bg, t)))
        _coin(doc, x, y, r, face, edge, kinds[i % len(kinds)], tilt)
    return doc, _info("crypto_coins", "Cryptocurrency Coins", ["crypto coins", "digital currency", "tokens", "gold coin", "blockchain"],
                      ["cryptocurrency", "fintech", "crypto", "digital money", "web3", "investment", "decentralized finance", "defi"],
                      [cols[0][0], c1], bg, tech=True)


def _panel(doc, x, y, w, h, fill, r):
    doc.add("Panels", Shape(rounded_rect(x, y, w, h, r), fill=fill))


def trading_app(rng, W, H, pal):
    bg = rng.choice(["#0B0F19", "#0F1522", "#111827", "#131722"])
    panel = shade(bg, 0.06)
    line = shade(bg, 0.14)
    up, down = rng.choice([("#22C55E", "#EF4444"), ("#26A69A", "#EF5350"), ("#00C087", "#F6465D")])
    txt = shade(bg, 0.35)
    doc = Doc(W, H, bg)
    m = min(W, H) * 0.025
    r = m * 0.5
    top = H * 0.07
    _panel(doc, 0, 0, W, top, panel, 0)
    for k in range(3):
        doc.add("UI", Shape(circle(m + k * m * 1.1, top / 2, m * 0.3), fill=["#EF4444", "#F59E0B", "#22C55E"][k]))
    for k in range(5):
        doc.add("UI", Shape(rounded_rect(W * 0.2 + k * W * 0.09, top * 0.38, W * 0.06, top * 0.24, top * 0.1), fill=line))
    side = W * 0.24
    cx0, cy0, cx1, cy1 = m, top + m, W - side - m, H * 0.74
    _panel(doc, cx0, cy0, cx1 - cx0, cy1 - cy0, panel, r)
    _grid(doc, cx0 + m, cy0 + m * 2.5, cx1 - m, cy1 - m, line, min(W, H) * 0.0009, 10, 6)
    n = cells(rng.randint(45, 70), 15, 160)
    closes = _walk(rng, n + 1, rng.uniform(-0.1, 0.35))
    lo, hi = min(closes) - 2, max(closes) + 2
    t, b = cy0 + m * 3, cy1 - m * 2
    Y = lambda v: b - (v - lo) / (hi - lo) * (b - t)
    step = (cx1 - cx0 - m * 2) / (n + 1)
    bw = step * 0.6
    for i in range(n):
        o, c = closes[i], closes[i + 1]
        h_, l_ = max(o, c) + abs(rng.gauss(0, 0.5)), min(o, c) - abs(rng.gauss(0, 0.5))
        x = cx0 + m + step * (i + 1)
        col = up if c >= o else down
        doc.add("Chart", Shape(polygon([(x, Y(h_)), (x, Y(l_))], closed=False), stroke=col, width=bw * 0.15, cap="butt"))
        y0, y1 = sorted((Y(o), Y(c)))
        doc.add("Chart", Shape(rect(x - bw / 2, y0, bw, max(y1 - y0, (b - t) * 0.004)), fill=col))
    ma = [(cx0 + m + step * (i + 1), Y(sum(closes[max(0, i - 7):i + 1]) / len(closes[max(0, i - 7):i + 1]))) for i in range(1, n + 1)]
    doc.add("Chart", Shape(smooth_open(ma), stroke="#F59E0B", width=min(W, H) * 0.0025))
    last = Y(closes[-1])
    doc.add("Chart", Shape(polygon([(cx0 + m, last), (cx1 - m, last)], closed=False), stroke=up if closes[-1] >= closes[-2] else down,
                           width=min(W, H) * 0.0012))
    # volume
    vy0 = cy1 + m
    _panel(doc, cx0, vy0, cx1 - cx0, H - m - vy0, panel, r)
    for i in range(n):
        x = cx0 + m + step * (i + 1)
        vh = (H - m - vy0 - m * 2) * rng.uniform(0.15, 0.95)
        col = up if closes[i + 1] >= closes[i] else down
        doc.add("Volume", Shape(rect(x - bw / 2, H - m * 2 - vh, bw, vh), fill=mix(col, panel, 0.45)))
    # order book
    ox = W - side
    _panel(doc, ox, top + m, side - m, H - top - 2 * m, panel, r)
    rows = 22
    rh = (H - top - 4 * m) / (rows + 2)
    for k in range(rows):
        y = top + m * 2 + k * rh + (rh * 2 if k >= rows // 2 else 0)
        col = down if k < rows // 2 else up
        depth = (side - 3 * m) * (rng.uniform(0.15, 0.9))
        doc.add("Book", Shape(rect(W - 2 * m - depth, y, depth, rh * 0.8), fill=mix(col, panel, 0.75)))
        doc.add("Book", Shape(rounded_rect(ox + m, y + rh * 0.25, (side - 3 * m) * 0.25, rh * 0.3, rh * 0.1), fill=col))
        doc.add("Book", Shape(rounded_rect(ox + m + (side - 3 * m) * 0.55, y + rh * 0.25, (side - 3 * m) * 0.2, rh * 0.3, rh * 0.1), fill=txt))
    my = top + m * 2 + rows // 2 * rh
    doc.add("Book", Shape(rounded_rect(ox + m, my + rh * 0.3, (side - 3 * m) * 0.45, rh * 1.2, rh * 0.2), fill=up))
    return doc, _info("trading_app", "Crypto Trading App Interface", ["trading platform", "candlestick chart", "order book", "exchange app", "dashboard"],
                      ["cryptocurrency", "stock market", "fintech", "user interface", "trading", "investment", "dark mode", "ui design"],
                      [up, down], bg, tech=True)


def fintech_dashboard(rng, W, H, pal):
    dark = rng.random() < 0.35
    bg = "#0F172A" if dark else rng.choice(["#F4F6FB", "#F7F7FA", "#EEF2F7"])
    card = shade(bg, 0.08) if dark else "#FFFFFF"
    line = shade(card, -0.08) if not dark else shade(card, 0.12)
    cols = [c for c in pal.colors if contrast(c, card) > 1.8] or ["#4F46E5", "#06B6D4", "#F59E0B"]
    while len(cols) < 3:
        cols.append(shade(cols[0], 0.3))
    a1, a2, a3 = cols[:3]
    doc = Doc(W, H, bg)
    m = min(W, H) * 0.03
    r = m * 0.6
    sb = W * 0.16
    _panel(doc, 0, 0, sb, H, card, 0)
    doc.add("UI", Shape(rounded_rect(m, m, sb - 2 * m, m * 1.4, r), fill=a1))
    for k in range(7):
        y = m * 4 + k * m * 2.2
        doc.add("UI", Shape(circle(m * 1.6, y, m * 0.35), fill=a1 if k == 0 else line))
        doc.add("UI", Shape(rounded_rect(m * 2.6, y - m * 0.22, sb * 0.45, m * 0.44, m * 0.2), fill=line))
    x0 = sb + m
    cw = (W - x0 - m * 4) / 4
    kh = H * 0.15
    for k in range(4):     # KPI cards with sparklines
        x = x0 + k * (cw + m)
        _panel(doc, x, m, cw, kh, card, r)
        doc.add("KPI", Shape(rounded_rect(x + m, m * 2, cw * 0.35, m * 0.45, m * 0.2), fill=line))
        doc.add("KPI", Shape(rounded_rect(x + m, m * 3.1, cw * 0.5, m * 0.9, m * 0.3), fill=shade(line, -0.25) if not dark else shade(line, 0.3)))
        v = _walk(rng, 12, 0.3 if k != 2 else -0.2)
        lo, hi = min(v), max(v) + 1e-6
        pts = [(x + cw * 0.55 + cw * 0.38 * i / 11, m + kh * 0.85 - (vv - lo) / (hi - lo) * kh * 0.5) for i, vv in enumerate(v)]
        doc.add("KPI", Shape(polygon(pts, closed=False), stroke=[a1, a2, "#EF4444", a3][k], width=m * 0.12, join="round", cap="round"))
    # big line chart
    y1 = m * 2 + kh
    bw_, bh_ = (W - x0 - m) * 0.64, H - y1 - m
    _panel(doc, x0, y1, bw_, bh_, card, r)
    _grid(doc, x0 + m, y1 + m * 2, x0 + bw_ - m, y1 + bh_ - m, line, min(W, H) * 0.001, 8, 5)
    for j, col in enumerate((a1, a2)):
        v = _walk(rng, 24, 0.35 - j * 0.2)
        lo, hi = min(v) - 1, max(v) + 1
        pts = [(x0 + m + (bw_ - 2 * m) * i / 23, y1 + bh_ - m - (vv - lo) / (hi - lo) * (bh_ - m * 4)) for i, vv in enumerate(v)]
        if j == 0:
            doc.add("Chart", Shape(polygon(pts + [(x0 + bw_ - m, y1 + bh_ - m), (x0 + m, y1 + bh_ - m)]), fill=mix(col, card, 0.85)))
        doc.add("Chart", Shape(smooth_open(pts), stroke=col, width=m * 0.16, cap="round"))
    # donut + bars
    dx = x0 + bw_ + m
    dw = W - dx - m
    dh = (bh_ - m) / 2
    _panel(doc, dx, y1, dw, dh, card, r)
    R = min(dw, dh) * 0.32
    ccx, ccy = dx + dw / 2, y1 + dh / 2
    vals = [rng.uniform(0.15, 0.5) for _ in range(4)]
    tot = sum(vals)
    a = -math.pi / 2
    for k, v in enumerate(vals):
        sweep = v / tot * math.tau
        pts = [(ccx + R * math.cos(a + sweep * t / 30), ccy + R * math.sin(a + sweep * t / 30)) for t in range(31)]
        doc.add("Donut", Shape(polygon(pts, closed=False), stroke=[a1, a2, a3, line][k], width=R * 0.35, cap="butt"))
        a += sweep
    _panel(doc, dx, y1 + dh + m, dw, dh, card, r)
    nb = 7
    for k in range(nb):
        h = (dh - m * 3) * rng.uniform(0.25, 1.0)
        bx = dx + m + k * (dw - 2 * m) / nb
        doc.add("Bars", Shape(rounded_rect(bx, y1 + dh + m + dh - m - h, (dw - 2 * m) / nb * 0.6, h, m * 0.2), fill=a2 if k % 2 else a1))
    return doc, _info("fintech_dashboard", "Fintech Dashboard Interface", ["dashboard", "analytics", "kpi cards", "line chart", "donut chart"],
                      ["fintech", "business analytics", "user interface", "banking app", "data visualization", "admin panel", "saas", "ui design"],
                      [a1, a2], bg, tech=True)


def _note(doc, cx, cy, w, ang, col, ink):
    h = w * 0.46
    ca, sa = math.cos(ang), math.sin(ang)
    T = lambda x, y: (cx + x * ca - y * sa, cy + x * sa + y * ca)
    def poly(pts):
        return polygon([T(x, y) for x, y in pts])
    doc.add("Money", Shape(poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]), fill=col))
    i = w * 0.05
    doc.add("Money", Shape(poly([(-w / 2 + i, -h / 2 + i), (w / 2 - i, -h / 2 + i), (w / 2 - i, h / 2 - i), (-w / 2 + i, h / 2 - i)]),
                           stroke=ink, width=w * 0.012))
    m = [T(x * h * 0.26, y * h * 0.26) for x, y in [(math.cos(t * math.tau / 24), math.sin(t * math.tau / 24)) for t in range(24)]]
    doc.add("Money", Shape(polygon(m), fill=mix(col, "#FFFFFF", 0.25), stroke=ink, width=w * 0.012))
    for sx in (-1, 1):
        cx2, cy2 = T(sx * w * 0.36, 0)
        doc.add("Money", Shape(circle(cx2, cy2, h * 0.12), stroke=ink, width=w * 0.012))


def money_rain(rng, W, H, pal):
    bg = pal.bg if rng.random() < 0.6 else _dark_bg(pal)
    doc = Doc(W, H, bg)
    note = rng.choice(["#85BB65", "#7FB77E", "#9CC5A1", "#A3C4BC"])
    ink = shade(note, -0.45)
    gold, edge = rng.choice(COIN_COLS[:2])
    n = count(rng.randint(14, 24), 4, 80)
    w = S(min(W, H) * rng.uniform(0.16, 0.24))
    pts = []
    for k in range(n * 40):
        if len(pts) >= n:
            break
        x, y = rng.uniform(-0.05, 1.05) * W, rng.uniform(-0.05, 1.05) * H
        if any(math.hypot(x - a, y - b) < w * 0.55 for a, b, _ in pts):
            continue
        pts.append((x, y, rng.random() < 0.65))
    for x, y, is_note in pts:
        if is_note:
            _note(doc, x, y, w * rng.uniform(0.85, 1.1), rng.uniform(-0.9, 0.9), note, ink)
        else:
            r = w * rng.uniform(0.13, 0.2)
            _coin(doc, x, y, r, gold, edge, "rings", rng.choice([1.0, 0.45, 0.7]))
    return doc, _info("money_rain", "Falling Money Background", ["banknotes", "money", "coins", "cash", "falling money"],
                      ["finance", "wealth", "jackpot", "lottery", "rich", "salary", "bonus", "income"], [note, gold], bg)


def growth_arrow(rng, W, H, pal, down=False):
    bg, c1, c2 = _colors(rng, pal, 0.45)
    if down:
        c1 = "#E53935"
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    nb = cells(rng.randint(5, 8), 3, 16)
    bw = pw * 0.8 / nb
    base = ay0 + ph * 0.9
    hs = []
    for k in range(nb):
        t = (k + 1) / nb
        h = ph * (0.12 + 0.55 * (t if not down else 1 - t + 1 / nb)) * rng.uniform(0.85, 1.1)
        hs.append(h)
        x = ax0 + pw * 0.1 + k * bw
        col = mix(c2, bg, 0.35)
        d = bw * 0.18
        doc.add("Bars", Shape(polygon([(x + bw * 0.7, base - h), (x + bw * 0.7 + d, base - h - d * 0.6), (x + bw * 0.7 + d, base - d * 0.6), (x + bw * 0.7, base)]), fill=shade(col, -0.25)))
        doc.add("Bars", Shape(polygon([(x, base - h), (x + d, base - h - d * 0.6), (x + bw * 0.7 + d, base - h - d * 0.6), (x + bw * 0.7, base - h)]), fill=shade(col, 0.2)))
        doc.add("Bars", Shape(rect(x, base - h, bw * 0.7, h), fill=col))
    # zigzag arrow with a 3D underside
    pts = [(ax0 + pw * 0.06, (base - ph * 0.12) if not down else (ay0 + ph * 0.15))]
    steps = 5
    for k in range(1, steps + 1):
        t = k / steps
        y = (base - ph * (0.12 + 0.68 * t)) if not down else (ay0 + ph * (0.15 + 0.62 * t))
        y += (ph * 0.08 if k % 2 else -ph * 0.04) * (1 if not down else -1) * (k < steps)
        pts.append((ax0 + pw * (0.06 + 0.84 * t), y))
    w = min(W, H) * 0.035
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    a = math.atan2(yb - ya, xb - xa)
    L = w * 2.6
    tip = (xb + math.cos(a) * L * 0.9, yb + math.sin(a) * L * 0.9)
    head = [tip, (xb + math.cos(a + math.pi / 2) * w * 1.6, yb + math.sin(a + math.pi / 2) * w * 1.6),
            (xb + math.cos(a - math.pi / 2) * w * 1.6, yb + math.sin(a - math.pi / 2) * w * 1.6)]
    dz = w * 0.45
    doc.add("Arrow", Shape(polygon([(x, y + dz) for x, y in pts], closed=False), stroke=shade(c1, -0.35), width=w, join="miter", cap="butt"))
    doc.add("Arrow", Shape(polygon([(x, y + dz) for x, y in head]), fill=shade(c1, -0.35)))
    doc.add("Arrow", Shape(polygon(pts, closed=False), stroke=c1, width=w, join="miter", cap="butt"))
    doc.add("Arrow", Shape(polygon(head), fill=c1))
    if down:
        return doc, _info("market_crash", "Stock Market Crash Chart", ["falling arrow", "market crash", "declining bars", "downtrend", "loss"],
                          ["recession", "economic crisis", "bear market", "inflation", "bankruptcy", "finance", "stock market", "decline"],
                          [c1, c2], bg)
    return doc, _info("growth_arrow", "3D Business Growth Arrow", ["rising arrow", "growth chart", "3d bars", "uptrend", "profit"],
                      ["business success", "finance", "investment", "sales growth", "progress", "bull market", "economy", "increase"],
                      [c1, c2], bg)


def market_crash(rng, W, H, pal):
    return growth_arrow(rng, W, H, pal, down=True)


STYLES = {
    "crypto_coins": "Crypto coins (generic tokens)",
    "trading_app": "Trading app screen",
    "fintech_dashboard": "Fintech dashboard",
    "money_rain": "Falling money",
    "growth_arrow": "3D growth arrow",
    "market_crash": "Market crash chart",
}
GENERATORS = {"crypto_coins": crypto_coins, "trading_app": trading_app, "fintech_dashboard": fintech_dashboard,
              "money_rain": money_rain, "growth_arrow": growth_arrow, "market_crash": market_crash}
