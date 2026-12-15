"""AI and data-flow art in the glowing-line look of current AI / fintech stock: an AI chip with circuit traces
rising into a spire, a glowing AI emblem over market charts, a money stream with coins and dashboard panels, and
data lines fanning out into binary code. Flat colors only: every glow is a stack of strokes or rings mixed toward
the background, so nothing needs transparency."""
import math

from . import fonts
from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_open, mix, luminance
from .params import S, count, var, blocked
from .tech import _dark_bg, _bright

STYLES = {
    "ai_spire": "AI chip with glowing circuit traces rising into a spire",
    "ai_emblem_chart": "Glowing AI emblem over stock charts and dollar signs",
    "money_stream": "Money stream with coins and floating dashboard panels",
    "data_fan": "Data lines fanning out into binary code",
}

NAVY = ["#0B1440", "#0A1A4F", "#081233", "#0D1B52", "#06102E"]
CYAN = ["#38E1FF", "#4FC3F7", "#29B6F6", "#5CE1E6", "#7FDBFF"]


def _info(style, subject, motifs, tags, colors, bg, focus_kw=None, short=None):
    info = {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["artificial intelligence", "ai", "futuristic", "digital", "technology"], "colors": colors,
            "bg": bg, "size_class": "large_digital", "tech": True}
    if focus_kw:
        info["focus_kw"] = focus_kw
    if short:
        info["short_subject"] = short
    return info


def _colors(rng, pal, k=2):
    """Mostly the classic deep navy with cyan light; otherwise the palette's own colors on a dark ground."""
    if rng.random() < 0.55:
        bg = rng.choice(NAVY)
        cs = [rng.choice(CYAN)] + [c for c in _bright(pal, bg, k + 1) if luminance(c) > 0.25][:k - 1]
        while len(cs) < k:
            cs.append(mix(cs[0], "#FFFFFF", 0.4))
        return bg, cs
    bg = _dark_bg(pal)
    return bg, _bright(pal, bg, k)


# ------------------------------------------------------------------ light
def _glow_line(doc, layer, pts, col, w, bg, core=0.35, glow=1.0):
    """A line of light: wide dim stroke, narrower brighter one, then a pale core."""
    if len(pts) < 2:
        return
    if glow > 0:
        doc.add(layer, Shape(polygon(pts, closed=False), stroke=mix(bg, col, 0.18 * glow), width=w * 5))
        doc.add(layer, Shape(polygon(pts, closed=False), stroke=mix(bg, col, 0.45 * glow), width=w * 2.4))
    doc.add(layer, Shape(polygon(pts, closed=False), stroke=mix(col, "#FFFFFF", core), width=w))


def _glow_curve(doc, layer, pts, col, w, bg, core=0.3, glow=1.0):
    path = smooth_open(pts)
    if glow > 0:
        doc.add(layer, Shape(path, stroke=mix(bg, col, 0.16 * glow), width=w * 5))
        doc.add(layer, Shape(path, stroke=mix(bg, col, 0.42 * glow), width=w * 2.4))
    doc.add(layer, Shape(path, stroke=mix(col, "#FFFFFF", core), width=w))


def _halo(doc, layer, cx, cy, r, col, bg, strength=0.35, steps=8, base=None):
    """A soft round glow made of flat rings, darkest outside. base: the color already under its edge (when it sits
    inside a bigger glow), so its outer ring blends in instead of showing as a dark disc. Draw halos under the art:
    they are opaque."""
    base = base or bg
    # enough rings that neighbours differ by under ~1% of the color: no visible steps (min the caller's count, max 48)
    steps = max(steps, min(48, int(strength * 110)))
    for i in range(steps):
        t = (i + 1) / steps
        e = t * t * (3 - 2 * t)                                # smoothstep: soft at both the rim and the core
        doc.add(layer, Shape(circle(cx, cy, r * (1 - 0.85 * i / steps)), fill=mix(base, col, strength * e)))


def _spark(doc, layer, x, y, r, col, bg, base=None, glow=4):
    _halo(doc, layer, x, y, r * glow, col, bg, 0.5, 4, base=base)
    doc.add(layer, Shape(circle(x, y, r), fill=mix(col, "#FFFFFF", 0.7)))


def _dust(doc, rng, W, H, col, bg, n, layer="Particles", area=None):
    x0, y0, x1, y1 = area or (0, 0, W, H)
    for _ in range(count(n, 4, 600)):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        r = S(min(W, H)) * rng.choice([0.0012, 0.0016, 0.0022, 0.003])
        doc.add(layer, Shape(circle(x, y, r), fill=mix(bg, col, rng.uniform(0.35, 0.9))))


def _text(doc, layer, s, x, y, cap, col, font="montserrat_bold", maxw=None):
    shapes, w, _, _ = fonts.text(font, s, x, y, cap, maxw, col, keep_case=True)
    for sh in shapes:
        doc.add(layer, sh)
    return w


def _focus(W, H):
    from .params import get
    return {"left": (0.7 * W, 0.5 * H), "right": (0.3 * W, 0.5 * H), "top": (0.5 * W, 0.62 * H),
            "bottom": (0.5 * W, 0.4 * H)}.get(get().copy_space, (0.5 * W, 0.5 * H))


# ------------------------------------------------------------------ 1. AI chip with a circuit spire
def ai_spire(rng, W, H, pal):
    bg, (c1, c2) = _colors(rng, pal, 2)
    doc = Doc(W, H, bg)
    fx, fy = _focus(W, H)
    m = min(W, H)
    top = fy + m * 0.08                                      # chip top edge sits a little below the centre
    s = min(S(m * rng.uniform(0.19, 0.24)), (top - H * 0.07) / 2.7, (H - top) / 1.9)   # the climb fits above the chip
    cx, bot = fx, top + s
    lw = s * 0.012
    glow_base = mix(bg, c1, 0.22 * 0.75)
    _halo(doc, "Glow", cx, top + s * 0.1, m * 0.75, c1, bg, 0.22, 10)
    _halo(doc, "Glow", cx, top + s / 2, s * 1.1, c1, bg, 0.32, 6, base=glow_base)
    _dust(doc, rng, W, H, c1, bg, 70)
    tips = []
    # traces climbing from the chip's top edge: out, up, back in, up to a glowing tip
    k = rng.randint(5, 7)
    for side in (-1, 1):
        for i in range(k):
            o = (i + 0.6) / k
            x0 = cx + side * s * 0.46 * o
            y = top
            pts = [(x0, y)]
            y -= s * rng.uniform(0.08, 0.22)
            pts.append((x0, y))
            xw = cx + side * (s * 0.5 + s * 0.75 * o * var(1) ** 0.3)
            y -= abs(xw - x0)
            pts.append((xw, y))
            y -= s * rng.uniform(0.35, 0.8)
            pts.append((xw, y))
            xe = cx + side * s * (0.04 + 0.4 * o * rng.uniform(0.75, 1.0))    # tips spread across the spire
            y -= abs(xw - xe)
            pts.append((xe, y))
            y -= s * (0.15 + 0.75 * (1 - o)) * rng.uniform(0.8, 1.2)          # inner traces climb highest
            pts.append((xe, y))
            room = (top - H * 0.07) * (0.55 + 0.45 * (1 - o) ** 1.5) * rng.uniform(0.92, 1.0)   # a pointed spire
            if top - y > room:                                   # too tall: squeeze the climb to fit
                k_ = room / (top - y)
                pts = [(px, top - (top - py) * k_) for px, py in pts]
            y = pts[-1][1]
            col = c1 if rng.random() < 0.8 else c2
            _glow_line(doc, "Traces", pts, col, lw, bg)
            tips.append((xe, y, col))
    # the spire: two tall traces from the middle of the chip
    for side in (-1, 1):
        x = cx + side * s * 0.03
        y = max(H * 0.05, top - s * rng.uniform(2.2, 2.6))
        _glow_line(doc, "Traces", [(x, top), (x, top - s * 0.2), (x + side * s * 0.06, top - s * 0.3), (x + side * s * 0.06, y)], c1, lw * 1.2, bg)
        tips.append((x + side * s * 0.06, y, c1))
    # traces leaving the chip's sides and running out across the floor in perspective
    j_n = rng.randint(5, 8)
    for side in (-1, 1):
        for j in range(j_n):
            xs = cx + side * (s * 0.56 + j * s * 0.07)
            ys = top + s * 0.15 + j * s * 0.05
            yf = bot + s * 0.06 + j * s * 0.035
            ex = W / 2 + side * W * 0.62
            ey = min(H * 1.02, yf + (H - yf) * (0.25 + 0.75 * (j + 1) / j_n))
            pts = [(xs, ys), (xs, yf), (ex, ey)]
            _glow_line(doc, "Floor", pts, c1 if j % 3 else c2, lw * (0.9 + 0.08 * j), bg, glow=0.8)
            if rng.random() < 0.5:                       # a bright streak travelling along the line
                t0 = rng.uniform(0.3, 0.75)
                a = (xs + (ex - xs) * t0, yf + (ey - yf) * t0)
                b = (xs + (ex - xs) * (t0 + 0.12), yf + (ey - yf) * (t0 + 0.12))
                doc.add("Floor", Shape(polygon([a, b], closed=False), stroke=mix(c1, "#FFFFFF", 0.8), width=lw * 2.2))
    placed = []
    for x, y, col in sorted(tips, key=lambda t: t[1]):            # one glowing tip per spot: none piled on another
        r = lw * 2.2
        if any(math.hypot(x - px, y - py) < r * 5 for px, py in placed):
            doc.add("Tips", Shape(circle(x, y, lw * 1.2), fill=mix(col, "#FFFFFF", 0.5)))
            continue
        placed.append((x, y))
        _spark(doc, "Tips", x, y, r, col, bg, base=mix(bg, c1, 0.08), glow=2.6)
    # the chip: glowing frame, bright face, AI letters in the ground color
    pad = s * 0.045
    doc.add("Chip", Shape(rect(cx - s / 2 - pad, top - pad, s + 2 * pad, s + 2 * pad), stroke=mix(c1, "#FFFFFF", 0.3), width=lw * 1.4, cap="butt", join="miter"))
    doc.add("Chip", Shape(rect(cx - s / 2, top, s, s), fill=mix(c1, "#FFFFFF", 0.15)))
    doc.add("Chip", Shape(rect(cx - s / 2, top, s, s * 0.5), fill=mix(c1, "#FFFFFF", 0.3)))
    label = rng.choice(["AI", "AI", "AI", "ML"])
    _text(doc, "Chip", label, cx, top + s / 2, s * 0.42, bg, maxw=s * 0.78)
    what = "Machine Learning" if label == "ML" else "AI"
    return doc, _info("ai_spire", rng.choice([
        f"{what} Chip with Glowing Circuit Traces Rising into a Spire",
        f"Glowing {what} Processor Chip with Circuit Board Lines and Light Particles",
        f"{what} Microchip Emitting Glowing Circuit Lines on Dark Blue Background"]),
        ["ai chip", "circuit traces", "glowing lines", "processor", "light particles"],
        ["microchip", "circuit board", "semiconductor", "computer chip", "neural network", "innovation", "data",
         "electronics", "hardware", "neon"], [c1, c2], bg,
        focus_kw=["ai chip", "ai processor", "machine learning"] if label == "ML" else ["ai chip", "ai processor", "ai technology"],
        short=f"Glowing {what} Chip with Circuit Lines")


# ------------------------------------------------------------------ 2. AI emblem over market charts
def _candles(doc, rng, x0, x1, ytop, ybot, n, up, down, bg, w, trend):
    """Candlesticks along a rising walk, scaled to fill ytop..ybot; returns their closes."""
    step = (x1 - x0) / n
    v, raw = 0.0, []
    for i in range(n):
        o = v
        v += trend * 0.06 + rng.gauss(0, 0.05)
        raw.append((o, v, max(o, v) + abs(rng.gauss(0, 0.025)), min(o, v) - abs(rng.gauss(0, 0.025))))
    lo_all, hi_all = min(r[3] for r in raw), max(r[2] for r in raw)
    amp = ybot - ytop
    k = amp / max(1e-6, hi_all - lo_all)
    ybase = ybot
    out = []
    for i, (o, c, hi, lo) in enumerate(raw):
        o, c, hi, lo = ((q - lo_all) * k for q in (o, c, hi, lo))
        x = x0 + (i + 0.5) * step
        col = up if c >= o else down
        doc.add("Candles", Shape(polygon([(x, ybase - hi), (x, ybase - lo)], closed=False), stroke=mix(bg, col, 0.8), width=w * 0.15))
        bh = max(abs(c - o), amp * 0.01)
        doc.add("Candles", Shape(rect(x - step * 0.28, ybase - max(o, c), step * 0.56, bh), fill=mix(bg, col, 0.85)))
        out.append((x, ybase - c))
    return out


def ai_emblem_chart(rng, W, H, pal):
    green = rng.random() < 0.4                                  # the green-market variant with a rising arrow
    bg, (c1, c2) = _colors(rng, pal, 2)
    if green:
        bg = rng.choice(["#06231F", "#05201C", "#0A1F2A"])
        c2 = rng.choice(["#22E07A", "#39FF88", "#2EE59D"])
        c1 = rng.choice(CYAN)
    up, down = (c2, "#FF4D5E") if green else (c1, mix(c1, bg, 0.5))
    doc = Doc(W, H, bg)
    m = min(W, H)
    fx, fy = _focus(W, H)
    lw = S(m * 0.0028)
    R = S(m * rng.uniform(0.25, 0.3))
    _halo(doc, "Glow", fx, fy, m * 0.9, c1, bg, 0.16, 9)
    _halo(doc, "Glow", fx, fy, R * 1.6, c1, bg, 0.3, 8, base=mix(bg, c1, 0.16 * 0.7))
    # faint grid
    g = m * rng.choice([0.06, 0.08, 0.1])
    gc = mix(bg, c1, 0.1)
    x = g / 2
    while x < W:
        doc.add("Grid", Shape(polygon([(x, 0), (x, H)], closed=False), stroke=gc, width=lw * 0.5))
        x += g
    y = g / 2
    while y < H:
        doc.add("Grid", Shape(polygon([(0, y), (W, y)], closed=False), stroke=gc, width=lw * 0.5))
        y += g
    _dust(doc, rng, W, H, c1, bg, 50)
    # bars along the bottom, candles rising on the right, a line chart with dots on the left
    nb = count(int(W / (m * 0.045)), 8, 120)
    bw = W / nb
    for i in range(nb):
        h = H * (0.03 + 0.16 * (i / nb) ** 1.4 * rng.uniform(0.5, 1.1))
        doc.add("Bars", Shape(rect(i * bw + bw * 0.2, H - h, bw * 0.6, h), fill=mix(bg, c1, 0.28)))
    closes = _candles(doc, rng, W * 0.52, W * 0.98, H * 0.12, H * 0.72, count(26, 10, 60), up, down, bg, W / 40, 1.0)
    trend_pts = [(W * 0.0, H * 0.85)]
    yv = H * 0.85
    for i in range(1, 10):
        yv -= H * rng.uniform(-0.02, 0.06)
        trend_pts.append((W * 0.5 * i / 9, max(H * 0.45, yv)))
    _glow_line(doc, "Line", trend_pts, c1, lw * 1.2, bg, glow=0.7)
    for p in trend_pts[1:-1]:
        doc.add("Line", Shape(circle(p[0], p[1], lw * 2.6), fill=mix(c1, "#FFFFFF", 0.4)))
    if green:                                                   # the big zigzag arrow up and to the right
        ap = [(W * 0.3, H * 0.95), (W * 0.48, H * 0.72), (W * 0.56, H * 0.8), (W * 0.82, H * 0.38)]
        aw = m * 0.03
        doc.add("Arrow", Shape(polygon(ap, closed=False), stroke=mix(bg, c2, 0.35), width=aw * 1.8, cap="butt", join="miter"))
        doc.add("Arrow", Shape(polygon(ap, closed=False), stroke=c2, width=aw, cap="butt", join="miter"))
        ang = math.atan2(ap[-1][1] - ap[-2][1], ap[-1][0] - ap[-2][0])
        hx, hy = ap[-1]
        L = aw * 2.6
        doc.add("Arrow", Shape(polygon([(hx + L * math.cos(ang), hy + L * math.sin(ang)),
                                        (hx + L * 0.9 * math.cos(ang + 2.3), hy + L * 0.9 * math.sin(ang + 2.3)),
                                        (hx + L * 0.9 * math.cos(ang - 2.3), hy + L * 0.9 * math.sin(ang - 2.3))]), fill=c2))
    else:                                                       # a dashed trend line through the candles
        pts = closes[::3]
        for a, b in zip(pts, pts[1:]):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            doc.add("Line", Shape(polygon([a, (mx, my)], closed=False), stroke=mix(c1, "#FFFFFF", 0.6), width=lw))
    # dollar signs floating around
    for _ in range(rng.randint(3, 6)):
        x, y = rng.uniform(W * 0.05, W * 0.95), rng.uniform(H * 0.08, H * 0.6)
        if math.hypot(x - fx, y - fy) < m * 0.42:
            continue
        cap = m * rng.uniform(0.04, 0.08)
        _text(doc, "Dollars", "$", x, y, cap, mix(bg, c1, rng.uniform(0.45, 0.8)), font="montserrat_bold")
    # the emblem: glowing ring, circuit rays inside, AI letters
    doc.add("Emblem", Shape(circle(fx, fy, R), fill=mix(bg, "#000000", 0.25)))
    for k, wmul, t in ((0, 6, 0.2), (1, 2.6, 0.5), (2, 1, 0.9)):
        doc.add("Emblem", Shape(circle(fx, fy, R), stroke=mix(bg, mix(c1, "#FFFFFF", 0.3), t), width=lw * wmul))
    doc.add("Emblem", Shape(circle(fx, fy, R * 0.9), stroke=mix(bg, c1, 0.45), width=lw * 0.6))
    for i in range(rng.choice([4, 6, 8])):                    # sparkles riding the ring
        a = rng.uniform(0, math.tau)
        _spark(doc, "Emblem", fx + R * math.cos(a), fy + R * math.sin(a), lw * 1.4, c1, bg)
    nr = count(36, 16, 80)
    for i in range(nr):                                        # circuit rays between the letters and the ring
        a = math.tau * i / nr + rng.uniform(-0.03, 0.03)
        r0, r1 = R * 0.5, R * rng.uniform(0.66, 0.84)
        bend = R * rng.choice([0, 0, 0.06, -0.06])
        p0 = (fx + r0 * math.cos(a), fy + r0 * math.sin(a))
        pm = (fx + (r0 + r1) / 2 * math.cos(a), fy + (r0 + r1) / 2 * math.sin(a))
        a2 = a + bend / R
        p1 = (fx + r1 * math.cos(a2), fy + r1 * math.sin(a2))
        col = mix(bg, c1, 0.75)
        doc.add("Emblem", Shape(polygon([p0, pm, p1], closed=False), stroke=col, width=lw * 0.7))
        doc.add("Emblem", Shape(circle(p1[0], p1[1], lw * 1.3), fill=mix(c1, "#FFFFFF", 0.3)))
    _halo(doc, "Emblem", fx, fy, R * 0.5, c1, bg, 0.25, 5)
    _text(doc, "Emblem", "AI", fx, fy, R * 0.42, mix(c1, "#FFFFFF", 0.75), maxw=R * 0.9)
    subject = rng.choice([
        "Glowing AI Emblem over Rising Stock Market Charts with Dollar Signs",
        "AI Investing Concept, Glowing AI Circle over Candlestick Chart and Dollar Signs",
        "Artificial Intelligence in Finance, Glowing AI Symbol over Stock Charts"]) if not green else rng.choice([
        "AI Stocks Rally Concept, Glowing AI Coin with Green Rising Arrow and Candlestick Chart",
        "Glowing AI Coin over Green Stock Market Chart with Rising Arrow",
        "AI Stock Market Boom, AI Emblem with Upward Arrow on Green Candlestick Chart"])
    return doc, _info("ai_emblem_chart", subject,
                      ["ai emblem", "candlestick chart", "dollar signs", "line chart", "bar chart"] + (["rising arrow"] if green else []),
                      ["stock market", "investing", "trading", "finance", "fintech", "market growth", "ai stocks", "economy",
                       "business", "money", "profit"], [c1, c2], bg,
                      focus_kw=["ai stocks", "ai investing", "ai in finance"],
                      short="AI Stocks Concept with Glowing AI Coin and Rising Chart" if green else "Glowing AI Emblem over Stock Market Charts")


# ------------------------------------------------------------------ 3. money stream with coins and panels
def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])


def _coin(doc, x, y, r, face, rim, bg, mark):
    th = r * 0.18                                             # the coin lies tilted: an ellipse with a thick edge
    doc.add("Coins", Shape(ellipse(x, y + th, r, r * 0.55), fill=mix(rim, "#000000", 0.35)))
    doc.add("Coins", Shape(rect(x - r, y, 2 * r, th), fill=mix(rim, "#000000", 0.35)))
    doc.add("Coins", Shape(ellipse(x, y, r, r * 0.55), fill=rim))
    doc.add("Coins", Shape(ellipse(x, y, r * 0.84, r * 0.46), fill=face))
    doc.add("Coins", Shape(ellipse(x, y, r * 0.84, r * 0.46), stroke=mix(face, "#FFFFFF", 0.5), width=r * 0.04))
    shapes, _w, _, _ = fonts.text("montserrat_bold", mark, 0, 0, r * 0.55, None, mix(rim, "#000000", 0.25), keep_case=True)
    for sh in shapes:                                          # squash the $ onto the tilted face
        doc.add("Coins", Shape(sh.path.scale(1, sy=0.62).translate(x, y), fill=sh.fill, evenodd=sh.evenodd))


def _panel(doc, rng, x, y, w, h, col, bg, kind, lw):
    doc.add("Panels", Shape(rounded_rect(x, y, w, h, h * 0.06), fill=mix(bg, col, 0.16)))
    doc.add("Panels", Shape(rounded_rect(x, y, w, h, h * 0.06), stroke=mix(bg, col, 0.5), width=lw))
    hi = mix(col, "#FFFFFF", 0.55)
    doc.add("Panels", Shape(rounded_rect(x + w * 0.08, y + h * 0.1, w * 0.4, h * 0.07, h * 0.03), fill=hi))
    ix0, iy0, iw, ih = x + w * 0.1, y + h * 0.3, w * 0.8, h * 0.6
    if kind == "bars":
        n = rng.randint(4, 7)
        for i in range(n):
            bh = ih * rng.uniform(0.3, 1)
            doc.add("Panels", Shape(rect(ix0 + iw * i / n + iw * 0.12 / n, iy0 + ih - bh, iw * 0.76 / n, bh), fill=hi))
    elif kind == "line":
        pts = [(ix0 + iw * i / 7, iy0 + ih * (0.85 - 0.6 * i / 7 + rng.uniform(-0.12, 0.12))) for i in range(8)]
        for i in range(8):
            bh = ih * rng.uniform(0.15, 0.5)
            doc.add("Panels", Shape(rect(ix0 + iw * i / 8 + iw * 0.02, iy0 + ih - bh, iw * 0.08, bh), fill=mix(bg, col, 0.45)))
        doc.add("Panels", Shape(smooth_open(pts), stroke=hi, width=lw * 1.4))
    elif kind == "pie":
        cx, cy, r = ix0 + iw * 0.28, iy0 + ih * 0.5, min(iw, ih) * 0.42
        doc.add("Panels", Shape(circle(cx, cy, r), fill=mix(bg, col, 0.45)))
        a0, a1 = -math.pi / 2, -math.pi / 2 + math.tau * rng.uniform(0.2, 0.35)
        pts = [(cx, cy)] + [(cx + r * math.cos(a0 + (a1 - a0) * t / 12), cy + r * math.sin(a0 + (a1 - a0) * t / 12)) for t in range(13)]
        doc.add("Panels", Shape(polygon(pts), fill=hi))
        for k in range(3):
            doc.add("Panels", Shape(rect(ix0 + iw * 0.62, iy0 + ih * (0.15 + 0.28 * k), iw * rng.uniform(0.2, 0.36), ih * 0.1), fill=mix(bg, col, 0.55)))
    else:                                                      # text lines
        for k in range(4):
            doc.add("Panels", Shape(rect(ix0, iy0 + ih * 0.22 * k, iw * rng.uniform(0.5, 0.95), ih * 0.08), fill=mix(bg, col, 0.55)))


def money_stream(rng, W, H, pal):
    bg, (c1, c2) = _colors(rng, pal, 2)
    if luminance(bg) > 0.08:
        bg = mix(bg, "#000000", 0.4)
    doc = Doc(W, H, bg)
    m = min(W, H)
    lw = S(m * 0.0022)
    # a dark planet horizon at the bottom
    doc.add("Planet", Shape(circle(W * 0.5, H * 1.9, H * 1.25), fill=mix(bg, c1, 0.2)))
    doc.add("Planet", Shape(circle(W * 0.5, H * 1.9, H * 1.23), fill=mix(bg, "#000000", 0.15)))
    _dust(doc, rng, W, H, c1, bg, 40)
    # the stream: a bundle of curves sweeping from the bottom left up to the top right
    flip = rng.random() < 0.5
    def X(x):
        return W - x if flip else x
    # the ends sit well past the edges, so every line of the bundle runs off the canvas instead of stopping short
    p0, p1, p2, p3 = (X(-W * 0.25), H * 1.02), (X(W * 0.55), H * 0.95), (X(W * 0.3), H * 0.25), (X(W * 1.25), H * 0.06)
    n_lines = count(22, 10, 50)
    width = m * rng.uniform(0.14, 0.2)
    for i in range(n_lines):
        off = (i / (n_lines - 1) - 0.5) * width
        pts = []
        for k in range(25):
            t = k / 24
            x, y = _bez(p0, p1, p2, p3, t)
            xa, ya = _bez(p0, p1, p2, p3, min(1, t + 0.01))
            dx, dy = xa - x, ya - y
            L = math.hypot(dx, dy) or 1
            spread = off * (0.6 + 0.7 * math.sin(math.pi * t))
            pts.append((x - dy / L * spread, y + dx / L * spread))
        mid = 1 - abs(i / (n_lines - 1) - 0.5) * 2
        col = mix(c1, c2, rng.random() * 0.4)
        _glow_curve(doc, "Stream", pts, col, lw * (0.6 + 0.9 * mid), bg, core=0.2 + 0.5 * mid, glow=0.35 + 0.4 * mid)
    # connector lines with nodes, and the panels they lead to
    kinds = rng.sample(["line", "bars", "pie", "text"], 4)
    stream = [_bez(p0, p1, p2, p3, t / 60) for t in range(61)]
    clear = width * 0.55 + m * 0.035                             # room for the stream's spread and its coins
    placed = []
    spots = [(rng.uniform(0.03, 0.75), rng.uniform(0.04, 0.62)) for _ in range(160)]
    for kind in kinds:
        for sx, sy in spots:
            pw, ph = W * rng.uniform(0.17, 0.21), H * rng.uniform(0.2, 0.25)
            px, py = W * sx, H * sy
            if px + pw > W * 0.97 or py + ph > H * 0.8:
                continue
            near = any(px - clear < qx < px + pw + clear and py - clear < qy < py + ph + clear for qx, qy in stream)
            hit = any(px < a + aw + m * 0.04 and a < px + pw + m * 0.04 and py < b + bh + m * 0.04 and b < py + ph + m * 0.04
                      for a, b, aw, bh in placed)
            if not near and not hit and not blocked(px + pw / 2, py + ph / 2, W, H):
                placed.append((px, py, pw, ph))
                break
        else:
            continue
        px, py, pw, ph = placed[-1]
        t = rng.uniform(0.25, 0.75)
        sxp, syp = _bez(p0, p1, p2, p3, t)
        tx, ty = px + pw / 2, py + ph / 2
        path = [(sxp, syp), ((sxp + tx) / 2, syp), ((sxp + tx) / 2, ty), (tx, ty)]
        doc.add("Links", Shape(smooth_open(path), stroke=mix(bg, c1, 0.5), width=lw * 0.9))
        for q in path[:3]:
            doc.add("Links", Shape(circle(q[0], q[1], lw * 3.2), fill=mix(bg, c1, 0.75)))
            doc.add("Links", Shape(circle(q[0], q[1], lw * 1.6), fill=mix(c1, "#FFFFFF", 0.6)))
        _panel(doc, rng, px, py, pw, ph, c1, bg, kind, lw)
    # coins riding the stream, growing as they come forward
    face, rim = "#DDE6F3", "#AEB9CC"
    if rng.random() < 0.35:
        face, rim = "#F7D774", "#D9A93A"
    nc = rng.randint(3, 5)
    for i in range(nc):
        t = 0.27 + 0.48 * i / (nc - 1)                          # all coins well inside the frame
        x, y = _bez(p0, p1, p2, p3, t)
        r = m * (0.07 - 0.035 * t) * var(1) ** 0.2
        for wmul, t in ((0.5, 0.25), (0.25, 0.5)):
            doc.add("Coins", Shape(ellipse(x, y + r * 0.09, r * 1.12, r * 0.66), stroke=mix(bg, c1, t), width=r * wmul))
        _coin(doc, x, y, r, face, rim, bg, "$")
    return doc, _info("money_stream", rng.choice([
        "Digital Money Flow with Coins on a Glowing Data Stream and Financial Dashboard Panels",
        "Fintech Cash Flow Concept, Coins Moving Along a Light Stream to Analytics Panels",
        "Glowing Money Stream with Dollar Coins, Connected Charts and Data Nodes"]),
        ["coins", "light stream", "dashboard panels", "charts", "data nodes", "dollar"],
        ["fintech", "cash flow", "digital payments", "online banking", "money transfer", "finance", "investment",
         "revenue", "analytics", "business"], [c1, c2], bg,
        focus_kw=["cash flow", "digital payments", "fintech"], short="Digital Money Flow with Coins and Dashboard Panels")


# ------------------------------------------------------------------ 4. data lines fanning into binary code
def _digit(doc, layer, d, x, y, h, col, w=None):
    """A 0 as a narrow ring, a 1 as a bar: the look of glowing binary code without a font."""
    w = w or h * 0.13
    if d == "0":
        doc.add(layer, Shape(ellipse(x, y, h * 0.26, h * 0.45), stroke=col, width=w))
    else:
        doc.add(layer, Shape(rounded_rect(x - w / 2, y - h * 0.45, w, h * 0.9, w / 2), fill=col))


def data_fan(rng, W, H, pal):
    bg, cols = _colors(rng, pal, 3)
    warm = ["#FFB347", "#FF5FA2", "#3FD0FF", "#2F7BFF"]
    if rng.random() < 0.6:                                     # the orange / pink / blue mix of the classic look
        cols = warm
        bg = rng.choice(NAVY)
    doc = Doc(W, H, bg)
    m = min(W, H)
    binary = rng.random() < 0.65
    lw = S(m * 0.0018)
    flip = rng.random() < 0.25
    def X(x):
        return W - x if flip else x
    n_in = rng.randint(4, 6)
    xin, xmid, xend = W * 0.17, W * 0.5, W * 0.66
    y0, y1 = H * 0.42, H * 0.58
    ins = [y0 + (y1 - y0) * i / (n_in - 1) for i in range(n_in)]
    n_out = count(int(H / (m * 0.028)), 14, 70)
    outs = [H * 0.16 + H * 0.68 * j / (n_out - 1) for j in range(n_out)]
    ih = (y1 - y0) / n_in * 0.6
    gap = ih * 0.75
    for i, y in enumerate(ins):                                 # the input codes on the left
        col = cols[i % len(cols)]
        for k in range(5):
            x = xin - W * 0.1 + k * gap
            if binary:
                _digit(doc, "Input", rng.choice("01"), X(x), y, ih, col)
            else:
                doc.add("Input", Shape(circle(X(x), y, ih * 0.22), fill=col))
        doc.add("Input", Shape(polygon([(X(xin - W * 0.1 + 5 * gap), y), (X(xin + W * 0.02), y)], closed=False), stroke=mix(col, "#FFFFFF", 0.3), width=lw * 2))
    for j, yo in enumerate(outs):                               # the fan: each output row is fed by one input
        i = min(n_in - 1, int(j * n_in / n_out + rng.uniform(-0.6, 0.6)) % n_in)
        col = cols[i % len(cols)]
        a = (xin + W * 0.02, ins[i])
        pts = []
        for k in range(16):
            t = k / 15
            s_ = t * t * (3 - 2 * t)
            pts.append((X(a[0] + (xmid - a[0]) * t), a[1] + (yo - a[1]) * s_))
        pts.append((X(xmid + W * rng.uniform(0.0, 0.08)), yo))
        _glow_curve(doc, "Fan", pts, col, lw, bg, core=0.25, glow=0.55)
        # the row after the fan: code or dots running to the divider
        x = pts[-1][0]
        step = gap * 0.9
        xs = X(xend) if not flip else X(xend)
        k = 0
        while (x < xs) if not flip else (x > xs):
            if binary:
                _digit(doc, "Rows", rng.choice("0011"), x, yo, ih * 0.75, mix(bg, col, rng.uniform(0.6, 1.0)))
            else:
                doc.add("Rows", Shape(circle(x, yo, ih * 0.18), stroke=mix(bg, col, 0.8), width=lw * 1.2))
            x += step if not flip else -step
            k += 1
    # the divider: a column of bright dots
    xd = X(xend + gap)
    for j in range(count(60, 20, 160)):
        y = H * 0.12 + H * 0.76 * j / 59
        if rng.random() < 0.6:
            doc.add("Divider", Shape(circle(xd, y, lw * rng.uniform(1, 2.6)), fill=mix(rng.choice(cols), "#FFFFFF", 0.4)))
    for _ in range(3):
        _spark(doc, "Divider", xd, rng.uniform(H * 0.2, H * 0.8), lw * 2, rng.choice(cols), bg)
    # beyond it: code scattering into the dark
    x0, x1 = (xend + gap * 3, W * 0.96)
    for _ in range(count(int(170 * W / max(W, H)), 40, 600)):
        x = X(rng.uniform(x0, x1))
        y = rng.uniform(H * 0.12, H * 0.88)
        if blocked(x, y, W, H):
            continue
        h = ih * rng.uniform(0.5, 1.3)
        col = mix(bg, rng.choice(cols), rng.uniform(0.35, 1))
        if binary:
            _digit(doc, "Scatter", rng.choice("01"), x, y, h, col)
        else:
            doc.add("Scatter", Shape(circle(x, y, h * 0.2), fill=col))
    word = "Binary Code" if binary else "Data Points"
    return doc, _info("data_fan", rng.choice([
        f"Big Data Flow, Glowing Lines Fanning Out into {word}",
        f"Data Processing Concept with Colorful Light Lines Spreading into {word}",
        f"Digital Data Stream Branching from Inputs into Rows of {word}"]),
        ["data lines", "binary code" if binary else "data points", "light lines", "data stream", "neon"],
        ["big data", "data processing", "data science", "machine learning", "information flow", "algorithm",
         "computing", "analytics", "network", "coding"], cols[:3], bg,
        focus_kw=["big data", "data flow", "binary code" if binary else "data visualization"],
        short=f"Big Data Lines Fanning Out into {word}")


GENERATORS = {"ai_spire": ai_spire, "ai_emblem_chart": ai_emblem_chart, "money_stream": money_stream, "data_fan": data_fan}
