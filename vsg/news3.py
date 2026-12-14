"""Market screens and minimal tint backgrounds after popular headline images, all generic:
- sector_screen: an angled close-up of glowing market tiles (sector name, price, change, sparkline)
- index_screen: an angled index panel with an area chart, weekday axis and week / change / year rows
- fintech_scene: a dark fintech dashboard scene: floating chart panels, binary rain, rising arrows, circuit traces
- tint_shapes: minimal tonal shapes on a solid colour (circles, corner waves, diagonal bands, dot fade, arcs, blocks)
Sector names are ordinary words and every number is made up: no tickers, exchanges or brands."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, arc, shade, mix
from .tech5 import _radial
from .news import _info, _poly

SECTORS = ["Technology", "Retail", "Energy", "Healthcare", "Banking", "Telecom", "Industrials", "Utilities", "Materials",
           "Insurance", "Transport", "Media", "Real Estate", "Consumer", "Semiconductors", "Software"]
# what buyers search for each sector (the first goes near the front of the keywords)
SECTOR_KW = {"Technology": ["tech stocks", "technology sector", "big tech"], "Retail": ["retail stocks", "retail sector", "consumer spending"],
             "Energy": ["energy stocks", "energy sector", "oil and gas"], "Healthcare": ["healthcare stocks", "healthcare sector", "pharma"],
             "Banking": ["bank stocks", "banking sector", "financial sector"], "Telecom": ["telecom stocks", "telecommunications", "telecom sector"],
             "Industrials": ["industrial stocks", "industrial sector", "manufacturing"], "Utilities": ["utility stocks", "utilities sector", "power companies"],
             "Materials": ["materials stocks", "materials sector", "commodities"], "Insurance": ["insurance stocks", "insurance sector", "insurers"],
             "Transport": ["transport stocks", "transportation sector", "logistics"], "Media": ["media stocks", "media sector", "entertainment"],
             "Real Estate": ["real estate stocks", "property market", "reits"], "Consumer": ["consumer stocks", "consumer sector", "consumer goods"],
             "Semiconductors": ["chip stocks", "semiconductor sector", "semiconductors"], "Software": ["software stocks", "software sector", "saas"]}


def _sector_kw(names):
    """Keywords for the sectors on screen: the main one's three, then the first of each of the others."""
    out = list(SECTOR_KW.get(names[0], [names[0].lower() + " sector"]))
    out += [SECTOR_KW.get(n, [n.lower() + " sector"])[0] for n in names[1:]]
    return out


def _txt(doc, layer, s_, x, y, cap, col, font="oswald", anchor="c", maxw=None, occupied=None):
    from . import fonts
    sh, w, _, _ = fonts.text(font, s_, 0, 0, cap, None, col, keep_case=True)
    if maxw and w > maxw:                                          # too wide for its column: set it smaller
        sh, w, _, _ = fonts.text(font, s_, 0, 0, cap * maxw / w, None, col, keep_case=True)
    dx = {"c": 0, "l": w / 2, "r": -w / 2}[anchor]
    moved = [g.moved(x + dx, y) for g in sh]
    if occupied is not None:                                       # never on top of anything already placed
        bbs = [g.bbox() for g in moved]
        box = (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))
        pad = cap * 0.25
        if any(box[0] - pad < o[2] and o[0] < box[2] + pad and box[1] - pad < o[3] and o[1] < box[3] + pad for o in occupied):
            return None
        occupied.append(box)
    for g in moved:
        doc.add(layer, g)
    return w


def _persp(doc, W, H, yaw, pitch, zoom, skip=("Backdrop",), ox=0.0, oy=0.0):
    """Tilt everything drawn on the flat plane (centred on the frame) in 3D and project it back: an angled screen."""
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    D = max(W, H) * 1.25

    def f(x, y):
        u, v = x - W / 2 + ox, y - H / 2 + oy
        X, Z = u * cy_, u * sy_                                 # rotate round the vertical axis
        Y, Z = v * cp - Z * sp, v * sp + Z * cp                 # then round the horizontal axis
        k = D / (D + Z) * zoom
        return (W / 2 + X * k, H / 2 + Y * k)
    for name, shapes in doc.layers:
        if name in skip:
            continue
        for sh in shapes:
            sh.path = sh.path.map(f)


def _spark(rng, x0, y0, w, h, n=40, up=True):
    pts, v = [], 0.5
    for i in range(n):
        v += rng.uniform(-0.12, 0.12) + (0.015 if up else -0.015)
        v = min(0.95, max(0.05, v))
        pts.append((x0 + w * i / (n - 1), y0 + h * (1 - v)))
    return pts


# ============================================================================== angled sector tiles
def sector_screen(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#06101F", "#071526", "#0A0F1E"])
    frame = rng.choice(["#3FE0E0", "#4FC3FF", "#5CE1E6"])
    name_c = mix(frame, "#FFFFFF", 0.35)
    price_c = rng.choice(["#FF9A1F", "#FFB13D", "#FF8A00"])
    up_c, down_c = "#3BE38B", "#FF4D5E"
    doc = Doc(W, H, bg0)
    _radial(doc, W, H, W * 0.5, H * 0.45, mix(bg0, frame, 0.16), bg0, sq=0.8)
    tw, th, gap = W * 0.5, H * 0.95, W * 0.04
    n = 5
    names = rng.sample(SECTORS, n)
    x_start = W / 2 - tw * 2.5 - gap * 2
    for i in range(n):
        x0, y0 = x_start + i * (tw + gap), H * 0.05
        far = abs(i - 2)
        dim = 0.0 if far == 0 else 0.25 * far
        fc = mix(frame, bg0, dim)
        doc.add("Tiles", Shape(rounded_rect(x0, y0, tw, th, s * 0.04), fill=mix(bg0, frame, 0.07), stroke=mix(fc, bg0, 0.55), width=s * 0.03))
        doc.add("Tiles", Shape(rounded_rect(x0, y0, tw, th, s * 0.04), stroke=fc, width=s * 0.009))
        doc.add("Tiles", Shape(rect(x0 + tw * 0.04, y0 + th * 0.3, tw * 0.92, s * 0.004), fill=mix(fc, bg0, 0.5)))
        _txt(doc, "Names", names[i], x0 + tw * 0.08, y0 + th * 0.17, th * 0.1, mix(name_c, bg0, dim), anchor="l")
        up = rng.random() < 0.65
        price = f"{rng.randint(80, 4999):,}.{rng.randint(0, 99):02d}"
        _txt(doc, "Prices", price, x0 + tw * 0.08, y0 + th * 0.45, th * 0.11, mix(price_c, bg0, dim), anchor="l")
        chg = f"{'+' if up else '-'} {rng.uniform(0.1, 6.5):.2f} %"
        _txt(doc, "Changes", chg, x0 + tw * 0.08, y0 + th * 0.63, th * 0.09, mix(name_c, bg0, dim), anchor="l")
        tx, ty, tk = x0 + tw * 0.82, y0 + th * 0.45, th * 0.05
        tri = [(tx, ty - tk), (tx + tk, ty + tk * 0.8), (tx - tk, ty + tk * 0.8)] if up else [(tx, ty + tk), (tx + tk, ty - tk * 0.8), (tx - tk, ty - tk * 0.8)]
        doc.add("Arrows", Shape(polygon(tri), fill=mix(up_c if up else down_c, bg0, dim)))
        sp = _spark(rng, x0 + tw * 0.45, y0 + th * 0.7, tw * 0.48, th * 0.2, up=up)
        col = mix(up_c if up else down_c, bg0, dim)
        doc.add("Sparks", Shape(smooth_open(sp), stroke=mix(col, bg0, 0.6), width=s * 0.012, cap="round"))
        doc.add("Sparks", Shape(smooth_open(sp), stroke=col, width=s * 0.004, cap="round"))
    _persp(doc, W, H, math.radians(rng.choice([-1, 1]) * rng.uniform(24, 34)), math.radians(rng.uniform(-10, -4)), rng.uniform(1.05, 1.25))
    main, side = names[2], [names[1], names[3]]          # the middle tile is the bright one; its neighbours show too
    subject = rng.choice([f"{main} Sector Stock Market Screen Close Up with {side[0]} and {side[1]} Prices, Percent Changes and Sparklines",
                          f"{main} Stocks on a Market Screen Close Up, {side[0]} and {side[1]} Sector Tiles with Prices and Sparklines",
                          f"Stock Market Screen Close Up Showing {main}, {side[0]} and {side[1]} Sector Prices with Percent Changes"])
    info = _info("sector_screen", subject,
                 ["market screen", "sector tiles", "prices", "percent changes", "arrows", "sparklines"],
                 ["stock market", "stock exchange", "trading", "finance", "investing", "market data", "economy", "sectors",
                  "ticker", "business news"], [frame, price_c], bg0)
    info["focus_kw"] = _sector_kw([main] + side)
    info["short_subject"] = f"{main} Sector Stock Market Screen Close Up"
    return doc, info


# ============================================================================== angled index panel with an area chart
def index_screen(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#06101F", "#0A1422", "#0D0F17"])
    line = rng.choice(["#5CA8FF", "#3FE0E0", "#7C8CFF"])
    area = rng.choice(["#F59E0B", "#FF9A1F", "#F97316", "#22C55E"])
    up_c = "#3BE38B"
    white = "#E8EEF7"
    doc = Doc(W, H, bg0)
    _radial(doc, W, H, W * 0.45, H * 0.4, mix(bg0, line, 0.12), bg0, sq=0.8)
    pw, ph = W * 0.62, H * 0.92
    px0, py0 = W / 2 - pw / 2, H * 0.06
    for side in (-1, 1):                                          # neighbouring panels, dimmer
        nx = px0 + side * (pw + W * 0.03)
        doc.add("Panels", Shape(rect(nx, py0, pw, ph), fill=mix(bg0, line, 0.05), stroke=mix(line, bg0, 0.6), width=s * 0.004))
        sp = _spark(rng, nx + pw * 0.05, py0 + ph * 0.3, pw * 0.9, ph * 0.35, n=60)
        doc.add("Charts", Shape(polygon(sp + [(nx + pw * 0.95, py0 + ph * 0.65), (nx + pw * 0.05, py0 + ph * 0.65)]), fill=mix(area, bg0, 0.5)))
        _txt(doc, "Numbers", f"{rng.randint(10, 99)}{rng.choice(['', '.5', '.8'])}", nx + pw * 0.5, py0 + ph * 0.82, ph * 0.12, mix(white, bg0, 0.5))
    doc.add("Panels", Shape(rect(px0, py0, pw, ph), fill=mix(bg0, line, 0.07), stroke=mix(line, bg0, 0.3), width=s * 0.005))
    sector = rng.choice([n for n in SECTORS if len(n) <= 11])
    _txt(doc, "Titles", sector, px0 + pw * 0.06, py0 + ph * 0.1, ph * 0.065, white, font="montserrat_bold", anchor="l")
    _txt(doc, "Titles", rng.choice(["IDX", "SECT", "INDEX"]) + str(rng.randint(10, 99)), px0 + pw * 0.94, py0 + ph * 0.1, ph * 0.035,
         mix(white, bg0, 0.2), font="montserrat", anchor="r")
    cx0, cy0, cw, ch = px0 + pw * 0.12, py0 + ph * 0.2, pw * 0.82, ph * 0.38
    lo = rng.randint(1200, 1600)
    for k in range(5):                                            # y axis labels and faint grid
        y = cy0 + ch * k / 4
        doc.add("Grid", Shape(rect(cx0, y, cw, s * 0.0015), fill=mix(bg0, white, 0.1)))
        _txt(doc, "Grid", f"{lo + (4 - k) * 50:,}", px0 + pw * 0.08, y, ph * 0.02, mix(white, bg0, 0.4), font="montserrat", anchor="r")
    pts, v = [], 0.35
    peak = rng.uniform(0.55, 0.8)
    for i in range(90):
        t = i / 89
        v += rng.uniform(-0.035, 0.035) + (0.012 if t < peak else -0.015)
        v = min(0.95, max(0.05, v))
        pts.append((cx0 + cw * t, cy0 + ch * (1 - v)))
    doc.add("Charts", Shape(polygon(pts + [(cx0 + cw, cy0 + ch), (cx0, cy0 + ch)]), fill=area))
    doc.add("Charts", Shape(polygon(pts, closed=False), stroke=mix(area, "#FFFFFF", 0.4), width=s * 0.003))
    for k, d in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri"]):
        _txt(doc, "Grid", d, cx0 + cw * (k + 0.5) / 5, cy0 + ch + ph * 0.03, ph * 0.02, mix(white, bg0, 0.3), font="montserrat")
    price = f"{rng.randint(1100, 9999):,}.{rng.randint(10, 99)}".replace(",", ".")
    _txt(doc, "Numbers", price, px0 + pw * 0.06, py0 + ph * 0.8, ph * 0.12, white, anchor="l")
    tx, ty, tk = px0 + pw * 0.56, py0 + ph * 0.8, ph * 0.03
    doc.add("Arrows", Shape(polygon([(tx, ty - tk), (tx + tk, ty + tk * 0.8), (tx - tk, ty + tk * 0.8)]), fill=up_c))
    for k, lab in enumerate(["Week", "Chg", "YTD"]):
        y = py0 + ph * (0.71 + 0.08 * k)
        _txt(doc, "Rows", lab, px0 + pw * 0.64, y, ph * 0.035, white, font="montserrat_bold", anchor="l")
        val = f"+{rng.uniform(1, 150):.2f}" if k == 0 else f"+{rng.uniform(0.5, 25):.2f}%"
        _txt(doc, "Rows", val, px0 + pw * 0.95, y, ph * 0.035, up_c, font="montserrat_bold", anchor="r")
    _persp(doc, W, H, math.radians(rng.choice([-1, 1]) * rng.uniform(18, 28)), math.radians(rng.uniform(-12, -5)), rng.uniform(1.0, 1.15))
    subject = rng.choice([f"{sector} Sector Index Screen with Area Chart, Weekly Price and Percent Change",
                          f"{sector} Stocks Index Chart on a Market Screen with Weekly Gain and Percent Change",
                          f"Stock Market Screen with {sector} Sector Index Area Chart and Weekly Performance"])
    info = _info("index_screen", subject,
                 ["market screen", "area chart", "index price", "weekday axis", "change rows"],
                 ["stock market", "index", "trading", "finance", "investing", "market data", "economy", "chart",
                  "weekly performance", "business news"], [area, line], bg0)
    info["focus_kw"] = _sector_kw([sector])
    info["short_subject"] = f"{sector} Sector Index Chart on Market Screen"
    return doc, info


# ============================================================================== fintech dashboard scene
def fintech_scene(rng, W, H, pal):
    s = min(W, H)
    bg0 = rng.choice(["#061417", "#07121C", "#0A1016"])
    c1 = rng.choice(["#2DD4CF", "#38BDF8", "#3FE0C5"])
    c2 = rng.choice(["#D9F99D", "#A3E635", "#FDE68A"])
    up_c, dn_c = "#22C55E", "#EF4444"
    doc = Doc(W, H, bg0)
    _radial(doc, W, H, W * 0.5, H * 0.65, mix(bg0, c1, 0.12), bg0, sq=0.7)
    lw = s * 0.0016
    for _ in range(rng.randint(14, 20)):                          # faint circuit traces
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        pts = [(x, y)]
        for _ in range(rng.randint(2, 4)):
            if rng.random() < 0.5:
                x += rng.choice([-1, 1]) * rng.uniform(0.05, 0.15) * W
            else:
                y += rng.choice([-1, 1]) * rng.uniform(0.05, 0.15) * H
            pts.append((x, y))
        _poly(doc, "Circuits", pts, stroke=mix(bg0, c1, 0.14), width=lw, closed=False)
        doc.add("Circuits", Shape(circle(*pts[-1], s * 0.004), fill=mix(bg0, c1, 0.25)))
    for _ in range(90):
        doc.add("Dust", Shape(circle(rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.001, 0.003)), fill=mix(bg0, c1, rng.uniform(0.2, 0.6))))
    gy = H * 0.3                                                  # a glowing line under the copy space
    doc.add("Glow", Shape(ellipse(W / 2, gy, W * 0.08, s * 0.003), fill=mix(c1, "#FFFFFF", 0.3)))
    doc.add("Glow", Shape(ellipse(W / 2, gy, W * 0.03, s * 0.006), fill="#FFFFFF"))

    def panel(x0, y0, w, h):
        doc.add("Panels", Shape(rounded_rect(x0, y0, w, h, s * 0.02), fill=mix(bg0, c1, 0.12), stroke=mix(bg0, c1, 0.4), width=lw * 1.3))

    def candles(x0, y0, w, h, n, trend):
        v = 0.3
        for i in range(n):
            o = v
            v = min(0.92, max(0.08, v + rng.uniform(-0.08, 0.08) + trend))
            c = v
            hi, lo = max(o, c) + rng.uniform(0, 0.06), min(o, c) - rng.uniform(0, 0.06)
            x = x0 + w * (i + 0.5) / n
            col = up_c if c >= o else dn_c
            doc.add("Candles", Shape(polygon([(x, y0 + h * (1 - hi)), (x, y0 + h * (1 - lo))], closed=False), stroke=col, width=lw))
            bw = w / n * 0.55
            doc.add("Candles", Shape(rect(x - bw / 2, y0 + h * (1 - max(o, c)), bw, max(h * abs(c - o), lw * 2)), fill=col))

    # left panel: candles, a smooth line and an area
    lx, ly, lwid, lh = W * 0.05, H * 0.42, W * 0.3, H * 0.33
    panel(lx, ly, lwid, lh)
    sp = _spark(rng, lx + lwid * 0.05, ly + lh * 0.35, lwid * 0.9, lh * 0.55, n=24)
    doc.add("Areas", Shape(smooth_closed(sp + [(lx + lwid * 0.95, ly + lh * 0.95), (lx + lwid * 0.05, ly + lh * 0.95)], 0.2), fill=mix(bg0, c1, 0.25)))
    candles(lx + lwid * 0.05, ly + lh * 0.1, lwid * 0.9, lh * 0.8, 30, 0.02)
    doc.add("Lines", Shape(smooth_open(_spark(rng, lx + lwid * 0.05, ly + lh * 0.15, lwid * 0.9, lh * 0.7, n=10)), stroke=c2, width=lw * 1.5))
    # right panels: a dotted wave field and a bar field with a line
    rx, ry, rw, rh = W * 0.52, H * 0.4, W * 0.24, H * 0.2
    panel(rx, ry, rw, rh)
    for j in range(6):
        for i in range(60):
            t = i / 59
            y = ry + rh * (0.5 + 0.3 * math.sin(t * math.tau * 1.2 + j * 0.4) * (0.4 + 0.12 * j))
            doc.add("Dots", Shape(circle(rx + rw * (0.04 + 0.92 * t), y, s * 0.0016), fill=mix(bg0, c1, 0.4 + 0.08 * j)))
    candles(rx + rw * 0.3, ry + rh * 0.1, rw * 0.65, rh * 0.8, 18, 0.02)
    bx, by, bw_, bh = W * 0.66, H * 0.52, W * 0.3, H * 0.3
    panel(bx, by, bw_, bh)
    for i in range(70):
        x = bx + bw_ * (0.03 + 0.94 * i / 69)
        hgt = bh * rng.uniform(0.1, 0.7) * (0.6 + 0.4 * math.sin(i / 10))
        doc.add("Bars", Shape(rect(x, by + bh * 0.95 - hgt, bw_ * 0.006, hgt), fill=mix(bg0, c1, rng.uniform(0.35, 0.8))))
    doc.add("Lines", Shape(smooth_open([(bx + bw_ * (0.03 + 0.94 * i / 14), by + bh * (0.45 + 0.15 * math.sin(i * 0.9))) for i in range(15)]),
                           stroke=c2, width=lw * 1.5))
    # binary rain in the middle
    for col_i in range(rng.randint(10, 14)):
        x = W * (0.4 + 0.1 * col_i / 13)
        y = H * rng.uniform(0.42, 0.55)
        while y < H * 0.88:
            k = s * 0.009
            c = mix(bg0, c1, rng.uniform(0.3, 0.85))
            if rng.random() < 0.5:
                doc.add("Binary", Shape(ellipse(x, y, k * 0.45, k * 0.7), stroke=c, width=lw * 1.1))
            else:
                doc.add("Binary", Shape(rect(x - lw * 0.6, y - k * 0.7, lw * 1.2, k * 1.4), fill=c))
            y += k * 2.2
    # a signal wave rising into upward arrows
    wave = []
    for i in range(80):
        t = i / 79
        x = W * (0.32 + 0.28 * t)
        y = H * (0.86 - 0.12 * t) + math.sin(t * 16) * H * 0.03 * (1 - t)
        wave.append((x, y))
    doc.add("Signal", Shape(smooth_open(wave), stroke=mix(c1, bg0, 0.5), width=s * 0.009, cap="round"))
    doc.add("Signal", Shape(smooth_open(wave), stroke=c1, width=s * 0.003, cap="round"))
    for k, (ax, h_) in enumerate(((0.5, 0.12), (0.54, 0.18), (0.59, 0.28))):
        x, base = W * ax, H * 0.82 - k * H * 0.03
        top = base - H * h_
        doc.add("Arrows", Shape(rect(x - s * 0.006, top + s * 0.02, s * 0.012, base - top - s * 0.02), fill=mix(c1, bg0, 0.2)))
        doc.add("Arrows", Shape(polygon([(x, top - s * 0.015), (x + s * 0.025, top + s * 0.025), (x - s * 0.025, top + s * 0.025)]), fill=c1))
    if rng.random() < 0.5:                                        # mirror the layout half the time
        for name, shapes in doc.layers:
            if name != "Backdrop":
                for sh in shapes:
                    sh.path = sh.path.map(lambda x, y: (W - x, y))
    return doc, _info("fintech_scene", "Fintech Dashboard Scene with Candlestick Panels, Binary Code and Rising Arrows",
                      ["chart panels", "candlesticks", "binary code", "rising arrows", "signal wave", "circuit traces"],
                      ["fintech", "financial technology", "trading", "stock market", "analytics", "big data", "growth",
                       "investment", "digital finance", "dashboard"], [c1, c2], bg0)


# ============================================================================== minimal tint shapes
_TINT_BASES = ["#1E5BE6", "#5B2EE6", "#0F9D8A", "#E5322D", "#F2701D", "#1B1F3B", "#0B7BD6", "#111827", "#C2185B", "#2E7D32",
               "#0E3B5C", "#6D28D9", "#F5B700", "#334155"]


def tint_shapes(rng, W, H, pal):
    s = min(W, H)
    base = rng.choice(_TINT_BASES)
    lightness = 0.85 if base in ("#F5B700",) else 1.0
    t1 = mix(base, "#FFFFFF", 0.08 * lightness)
    t2 = mix(base, "#FFFFFF", 0.16 * lightness)
    t3 = mix(base, "#FFFFFF", 0.26 * lightness)
    dk = shade(base, -0.18)
    doc = Doc(W, H, base)
    mode = rng.choice(["circles", "corner_waves", "diagonal", "dot_fade", "quarter_arcs", "tilted_blocks"])
    side = rng.choice([1, -1])                                     # which side the shapes sit on (copy space on the other)
    X = (lambda f: W * f) if side > 0 else (lambda f: W * (1 - f))
    if mode == "circles":
        for (fx, fy, fr, c) in ((0.86, 0.15, 0.55, t1), (0.98, 0.85, 0.42, t2), (0.7, 0.75, 0.22, t3), (0.62, 0.2, 0.08, t3)):
            doc.add("Shapes", Shape(circle(X(fx), H * fy, s * fr), fill=c))
    elif mode == "corner_waves":                                   # layered waves rising towards one corner
        ph = rng.uniform(0, 6)
        for k, c in enumerate((t1, t2, t3)):
            x_start = -0.02
            pts = []
            for i in range(41):
                t = i / 40
                fx = x_start + (1.02 - x_start) * t
                y = H * (0.78 + 0.08 * k) - H * (0.42 - 0.1 * k) * t ** 1.8 + math.sin(t * math.pi * 2.2 + ph + k * 0.7) * H * 0.035
                pts.append((X(fx), y))
            pts += [(X(1.05), H * 1.05), (X(x_start), H * 1.05)]
            doc.add("Shapes", Shape(polygon(pts), fill=c))
    elif mode == "diagonal":
        n = rng.randint(4, 6)
        w = W * 0.07
        for k in range(n):
            x = W * (0.55 + 0.1 * k)
            c = mix(base, "#FFFFFF", (0.06 + 0.05 * k) * lightness)
            q = [(x, H * 1.05), (x + w, H * 1.05), (x + w + H * 0.6, -H * 0.05), (x + H * 0.6, -H * 0.05)]
            if side < 0:
                q = [(W - px, py) for px, py in q]
            doc.add("Shapes", Shape(polygon(q), fill=c))
    elif mode == "dot_fade":
        step = s * 0.045
        for j in range(int(H / step) + 2):
            for i in range(int(W / step) + 2):
                x, y = i * step, j * step
                t = (x / W if side > 0 else 1 - x / W) * 0.7 + (y / H) * 0.3
                r = step * 0.42 * max(0.0, (t - 0.35) / 0.65) ** 1.3
                if r > step * 0.03:
                    doc.add("Shapes", Shape(circle(x, y, r), fill=t2))
    elif mode == "quarter_arcs":                                   # concentric rings centred on corners: quarter circles
        for (fx, fy, R, c) in ((1.0, 1.0, s * 0.62, t1), (1.0, 0.0, s * 0.36, t2), (0.72, 1.0, s * 0.22, t3)):
            cx, cy = X(fx), H * fy
            n = 4
            for j in range(n):
                rr = R * (1 - j / n)
                doc.add("Shapes", Shape(circle(cx, cy, rr), fill=c if j % 2 == 0 else mix(c, base, 0.6)))
    else:                                                          # tilted rounded blocks overlapping
        for k, c in enumerate((t1, t2, t3, dk)):
            w, h = W * rng.uniform(0.18, 0.3), H * rng.uniform(0.35, 0.6)
            cx, cy = X(rng.uniform(0.62, 0.95)), H * rng.uniform(0.15, 0.85)
            blk = rounded_rect(-w / 2, -h / 2, w, h, s * 0.05).rotate(rng.uniform(-0.6, 0.6), 0, 0).translate(cx, cy)
            doc.add("Shapes", Shape(blk, fill=c))
    if rng.random() < 0.45:                                       # one small accent mark
        acc = mix(base, "#FFFFFF", 0.4 * lightness)
        x, y = X(rng.uniform(0.08, 0.3)), H * rng.uniform(0.12, 0.3)
        kind = rng.choice(["ring", "dots", "line"])
        if kind == "ring":
            doc.add("Accents", Shape(circle(x, y, s * 0.025), stroke=acc, width=s * 0.005))
        elif kind == "dots":
            for i in range(4):
                for j in range(3):
                    doc.add("Accents", Shape(circle(x + i * s * 0.02, y + j * s * 0.02, s * 0.0035), fill=acc))
        else:
            doc.add("Accents", Shape(rounded_rect(x - s * 0.06, y, s * 0.12, s * 0.008, s * 0.004), fill=acc))
    name = {"circles": "Overlapping Circles", "corner_waves": "Layered Corner Waves", "diagonal": "Diagonal Stripes",
            "dot_fade": "Halftone Dot Fade", "quarter_arcs": "Quarter Circle Arcs", "tilted_blocks": "Tilted Rounded Blocks"}[mode]
    return doc, _info("tint_shapes", f"Minimal {name} in Tonal Shades on Solid Color Background with Copy Space",
                      [name.lower(), "tonal shades", "solid color", "copy space"],
                      ["minimal", "corporate", "banner", "business", "presentation", "simple", "header", "modern",
                       "abstract", "background"], [base, t2], base)


# ============================================================================== LED market board close-up
_BOARD_LABELS = ["INDEX", "TECH", "BANKS", "GOLD", "OIL", "BONDS", "SMALL CAP", "MID CAP", "VOLUME", "ADV", "DECL", "TRAN",
                 "UTIL", "ENERGY", "RETAIL", "HEALTH", "VALUE", "GROWTH", "DIV", "FX"]


def market_board(rng, W, H, pal):
    """An angled close-up of a trading-floor LED board: columns of green and red figures with plain labels, a green
    area-chart panel with axis figures and hour marks, sometimes a motion-blur smear across one side."""
    s = min(W, H)
    bg0 = rng.choice(["#030507", "#05070C", "#020403"])
    green, red = rng.choice([("#38E07B", "#FF3B4E"), ("#4CFF8A", "#FF4458"), ("#2FD872", "#F23D4F")])
    white, blue = "#E8EEF4", "#3FA9FF"
    doc = Doc(W, H, bg0)
    doc.add("Backdrop", Shape(rect(0, 0, W, H), fill=bg0))
    pw, ph = W * 2.8, H * 2.6                                      # the flat board runs well past every edge once tilted
    x0, y0 = W / 2 - pw / 2, H / 2 - ph / 2
    cap = H * 1.4 * 0.055
    step = W * 0.24
    cols = [x0 + step * k for k in range(int(pw / step) + 1)]
    colw = step * 0.88
    mid = min(range(len(cols)), key=lambda k: abs(cols[k] - W * 0.36))
    chart_col = mid + rng.choice([-1, 0])
    cx0, cy0, cw, ch = cols[chart_col] + W * 0.11, H * 0.5 - H * 1.4 * 0.34, W * 0.32, H * 1.4 * 0.3   # axis figures fit inside its own column
    occ = [(cx0 - W * 0.1, cy0 - cap * 2.0, cx0 + cw + cap * 0.6, cy0 + ch + cap * 2.0)]   # chart, axis figures, clock, hours
    for ci, cx in enumerate(cols):
        y = y0 + cap
        while y < y0 + ph - cap:
            kind = rng.random()
            up = rng.random() < 0.62
            col = green if up else red
            if kind < 0.3:                                         # a label in green or red
                k = cap * 1.25
                _txt(doc, "Labels", rng.choice(_BOARD_LABELS), cx, y, k, col, font="oswald", anchor="l", maxw=colw, occupied=occ)
            elif kind < 0.75:                                      # a price
                v = rng.choice([f"{rng.randint(1, 99)}.{rng.randint(0, 99):02d}", f"{rng.randint(100, 999)}.{rng.randint(0, 99):02d}",
                                f"{rng.randint(1, 29)},{rng.randint(100, 999)}.{rng.randint(10, 99)}"])
                k = cap * rng.choice([1.0, 1.0, 1.5])
                _txt(doc, "Figures", v, cx, y, k, col, font="oswald", anchor="l", maxw=colw, occupied=occ)
            else:                                                  # a change
                k = cap
                v = f"{'' if up else '-'}{rng.uniform(0.01, 3.5):.2f}{'%' if rng.random() < 0.5 else ''}"
                _txt(doc, "Figures", v, cx, y, k, col, font="oswald", anchor="l", maxw=colw, occupied=occ)
            y += max(k * 1.7, cap * 2.0) * rng.uniform(1.0, 1.25)
    # the chart panel: a green area with axis figures, hour marks and a clock
    doc.add("Panel", Shape(rect(cx0, cy0, cw, ch), fill=mix(bg0, blue, 0.08), stroke=mix(white, bg0, 0.55), width=s * 0.003))
    pts, v = [], rng.uniform(0.5, 0.75)
    for i in range(70):
        v = min(0.9, max(0.1, v + rng.uniform(-0.05, 0.045) - 0.004))
        pts.append((cx0 + cw * i / 69, cy0 + ch * (1 - v)))
    doc.add("Chart", Shape(polygon(pts + [(cx0 + cw, cy0 + ch), (cx0, cy0 + ch)]), fill=mix(green, bg0, 0.25)))
    doc.add("Chart", Shape(polygon(pts, closed=False), stroke=mix(green, "#FFFFFF", 0.3), width=s * 0.003))
    base = rng.randint(30, 90) * 100
    for k in range(5):
        _txt(doc, "Axis", f"{base + (4 - k) * 10:,}", cx0 - cw * 0.04, cy0 + ch * (0.1 + 0.2 * k), cap * 0.8, mix(white, bg0, 0.15), font="oswald", anchor="r")
    for k, hr in enumerate(["10", "11", "12", "1", "2", "3", "4"]):
        _txt(doc, "Axis", hr, cx0 + cw * k / 6, cy0 + ch + cap * 1.1, cap * 0.8, mix(white, bg0, 0.15), font="oswald")
    _txt(doc, "Axis", f"{rng.randint(9, 15):02d}:{rng.randint(0, 59):02d}:{rng.randint(0, 59):02d}", cx0 + cw * 0.95, cy0 - cap * 1.0,
         cap * 0.9, white, font="oswald", anchor="r")
    _persp(doc, W, H, math.radians(rng.choice([-1, 1]) * rng.uniform(26, 38)), math.radians(rng.uniform(-14, -6)),
           rng.uniform(0.95, 1.1), skip=("Backdrop",))
    return doc, _info("market_board", "Stock Exchange LED Board Close Up with Green and Red Prices and Area Chart",
                      ["led board", "green and red prices", "percent changes", "area chart", "market data"],
                      ["stock market", "stock exchange", "wall street", "trading floor", "finance", "investing", "market rally",
                       "market data", "economy", "business news"], [green, red], bg0)


STYLES = {"market_board": "LED market board close-up", "sector_screen": "Angled market sector screen", "index_screen": "Angled index chart screen",
          "fintech_scene": "Fintech dashboard scene", "tint_shapes": "Minimal tint shapes"}
GENERATORS = {k: globals()[k] for k in STYLES}
