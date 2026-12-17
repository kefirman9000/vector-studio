"""Oil price crisis concepts (flat, no people, no brands, no real prices): pump jacks on the horizon with barrels and
a rising price arrow, a fuel pump beside a price board that shoots up, a stack of barrels with a candlestick chart,
and a supply-chain disruption scene (tanker, pipeline cut, warning). Ideas from GraphicRiver's best sellers."""
import math

from .core import Doc, Shape, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, mix, shade

LOOKS = {
    "sunset": dict(sky=["#FFB677", "#FF8E5E", "#E85D75", "#7A3E6F"], ground="#2B1B2F", ink="#1A1020", accent="#E63946",
                   barrel="#2B2D42", barrel2="#E63946", light="#FFF1E0"),
    "dark": dict(sky=["#1B263B", "#22314C", "#2B3D5C", "#344A6E"], ground="#0D1B2A", ink="#0B1520", accent="#FF4D4D",
                 barrel="#E0A526", barrel2="#3A86FF", light="#E0E1DD"),
    "light": dict(sky=["#F4F1EA", "#EFEAE0", "#E9E2D4", "#E2D9C6"], ground="#2F3E46", ink="#1E2A30", accent="#D62828",
                  barrel="#264653", barrel2="#E76F51", light="#FFFFFF"),
    "teal": dict(sky=["#E8F1F2", "#CFE3E6", "#B6D5DA", "#9DC7CE"], ground="#1D3557", ink="#14213D", accent="#E63946",
                 barrel="#1D3557", barrel2="#F4A261", light="#FFFFFF"),
}


def _sky(doc, W, H, L, horizon):
    n = len(L["sky"])
    for i, c in enumerate(L["sky"]):
        doc.add("Sky", Shape(rect(0, horizon * i / n, W, horizon / n + 2), fill=c))
    doc.add("Ground", Shape(rect(0, horizon, W, H - horizon), fill=L["ground"]))


def pumpjack(x, base, s, col, phase=0.0):
    """A nodding-donkey pump jack standing on (x, base), s tall."""
    out = []
    w = s * 0.08
    # A-frame
    out.append(Shape(polygon([(x - s * 0.28, base), (x - s * 0.02, base - s * 0.62), (x + s * 0.02, base - s * 0.62),
                              (x + s * 0.12, base), (x + s * 0.06, base), (x, base - s * 0.5), (x - s * 0.18, base)]), fill=col))
    out.append(Shape(rect(x - s * 0.55, base - s * 0.04, s * 1.15, s * 0.04), fill=col))
    # beam, tilted by phase
    a = math.sin(phase) * 0.18
    px, py = x, base - s * 0.64
    def R(dx, dy):
        return (px + dx * math.cos(a) - dy * math.sin(a), py + dx * math.sin(a) + dy * math.cos(a))
    out.append(Shape(polygon([R(-s * 0.45, -w / 2), R(s * 0.42, -w / 2), R(s * 0.42, w / 2), R(-s * 0.45, w / 2)]), fill=col))
    # horse head at the front (left), counterweight at the back
    hx, hy = R(-s * 0.45, 0)
    out.append(Shape(polygon([R(-s * 0.45, -w * 1.2), R(-s * 0.58, -w * 0.4), R(-s * 0.6, w * 1.6), R(-s * 0.45, w * 0.8)]), fill=col))
    out.append(Shape(polygon([(R(-s * 0.58, w)[0], R(-s * 0.58, w)[1]), (R(-s * 0.58, w)[0] + s * 0.008, base - s * 0.08),
                              (R(-s * 0.58, w)[0] - s * 0.008, base - s * 0.08)]), fill=col))
    out.append(Shape(rect(R(-s * 0.58, w)[0] - s * 0.04, base - s * 0.1, s * 0.08, s * 0.08), fill=col))
    cx, cy = R(s * 0.36, w * 2.2)
    out.append(Shape(circle(cx, cy, s * 0.11), fill=col))
    out.append(Shape(polygon([R(s * 0.36, w / 2), (x + s * 0.36, base - s * 0.2), (x + s * 0.3, base - s * 0.2)]), fill=col))
    out.append(Shape(rect(x + s * 0.24, base - s * 0.22, s * 0.2, s * 0.18), fill=col))
    return out


def barrel(x, base, s, col, label_col, drip=None):
    """An upright oil drum, s tall, standing on (x, base)."""
    w = s * 0.68
    out = [Shape(rounded_rect(x - w / 2, base - s, w, s, s * 0.05), fill=col)]
    for f in (0.22, 0.78):
        out.append(Shape(rect(x - w / 2, base - s * f - s * 0.025, w, s * 0.05), fill=shade(col, -0.25)))
    out.append(Shape(rect(x - w / 2 + w * 0.12, base - s + s * 0.02, w * 0.1, s * 0.96), fill=shade(col, 0.18)))
    # a drop symbol on the side
    dx, dy = x + w * 0.06, base - s * 0.5
    out.append(Shape(smooth_closed([(dx, dy - s * 0.15), (dx + s * 0.09, dy + s * 0.02), (dx + s * 0.07, dy + s * 0.1),
                                    (dx, dy + s * 0.13), (dx - s * 0.07, dy + s * 0.1), (dx - s * 0.09, dy + s * 0.02)], 0.45), fill=label_col))
    if drip:
        out.append(Shape(smooth_closed([(x - w * 0.2, base - s), (x - w * 0.05, base - s), (x - w * 0.08, base - s * 0.7),
                                        (x - w * 0.13, base - s * 0.62), (x - w * 0.18, base - s * 0.7)], 0.4), fill=drip))
    return out


def up_arrow(pts, col, w):
    """A zig-zag trend line ending in an arrow head."""
    out = [Shape(polygon(pts[:-1] + [pts[-1]], closed=False), stroke=col, width=w, cap="round", join="round")]
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    h = w * 2.6
    out.append(Shape(polygon([(x1 + math.cos(a) * h * 0.9, y1 + math.sin(a) * h * 0.9),
                              (x1 + math.cos(a + 2.4) * h, y1 + math.sin(a + 2.4) * h),
                              (x1 + math.cos(a - 2.4) * h, y1 + math.sin(a - 2.4) * h)]), fill=col))
    return out


def _zig(rng, x0, y0, x1, y1, n):
    pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t ** 1.6 + (rng.uniform(-1, 1) * abs(y1 - y0) * 0.12)))
    pts.append((x1, y1))
    return pts


def fuel_pump(x, base, s, col, screen, ink):
    w = s * 0.46
    out = [Shape(rounded_rect(x - w / 2, base - s, w, s, s * 0.06), fill=col)]
    out.append(Shape(rounded_rect(x - w * 0.38, base - s * 0.9, w * 0.76, s * 0.26, s * 0.03), fill=screen))
    for k in range(3):
        out.append(Shape(rect(x - w * 0.3, base - s * 0.84 + k * s * 0.07, w * (0.6 - 0.1 * k), s * 0.035), fill=ink))
    out.append(Shape(rect(x - w * 0.5 - s * 0.02, base - s * 0.06, w + s * 0.04, s * 0.06), fill=shade(col, -0.3)))
    # hose and nozzle on the right
    hx = x + w / 2
    out.append(Shape(smooth_open([(hx, base - s * 0.55), (hx + s * 0.16, base - s * 0.5), (hx + s * 0.18, base - s * 0.2),
                                  (hx + s * 0.1, base - s * 0.62)]), stroke=shade(col, -0.45), width=s * 0.035))
    out.append(Shape(polygon([(hx + s * 0.06, base - s * 0.72), (hx + s * 0.16, base - s * 0.66), (hx + s * 0.13, base - s * 0.58),
                              (hx + s * 0.04, base - s * 0.62)]), fill=shade(col, -0.45)))
    return out


def price_board(x, y, w, h, ink, panel, digit, accent, rng):
    """A tall price sign with three rows of made-up prices, each with a red up arrow."""
    from . import fonts
    out = [Shape(rect(x - w * 0.04, y + h, w * 0.08, h * 0.6), fill=ink),
           Shape(rounded_rect(x - w / 2, y, w, h, w * 0.06), fill=ink)]
    rows = 3
    for r in range(rows):
        ry = y + h * (0.1 + 0.29 * r)
        out.append(Shape(rounded_rect(x - w * 0.42, ry, w * 0.84, h * 0.22, w * 0.03), fill=panel))
        price = f"{rng.randint(4, 9)}.{rng.randint(10, 99)}"
        for g in fonts.text("bebas", price, x - w * 0.05, ry + h * 0.11, h * 0.15, w * 0.55, digit, keep_case=True)[0]:
            out.append(g)
        ax, ay = x + w * 0.3, ry + h * 0.11
        out.append(Shape(polygon([(ax, ay - h * 0.08), (ax + w * 0.07, ay + h * 0.02), (ax + w * 0.025, ay + h * 0.02),
                                  (ax + w * 0.025, ay + h * 0.08), (ax - w * 0.025, ay + h * 0.08), (ax - w * 0.025, ay + h * 0.02),
                                  (ax - w * 0.07, ay + h * 0.02)]), fill=accent))
    return out


def candles(rng, x0, y0, x1, y1, n, up, down, wick):
    out = []
    cw = (x1 - x0) / n
    level = y0 + (y1 - y0) * 0.85
    for i in range(n):
        t = i / (n - 1)
        target = y0 + (y1 - y0) * (0.85 - 0.75 * t ** 1.5)
        o = level
        c = target + rng.uniform(-1, 1) * (y1 - y0) * 0.05
        hi, lo = min(o, c) - abs(y1 - y0) * rng.uniform(0.01, 0.05), max(o, c) + abs(y1 - y0) * rng.uniform(0.01, 0.05)
        x = x0 + (i + 0.5) * cw
        col = up if c < o else down
        out.append(Shape(rect(x - cw * 0.04, hi, cw * 0.08, lo - hi), fill=wick))
        out.append(Shape(rect(x - cw * 0.3, min(o, c), cw * 0.6, max(abs(c - o), (y1 - y0) * 0.008)), fill=col))
        level = c
    return out


def oil_crisis(rng, W, H, pal):
    lk = rng.choice(list(LOOKS))
    L = LOOKS[lk]
    kind = rng.choice(["pumpjacks", "fuel_price", "barrels_chart", "supply"])
    doc = Doc(W, H, L["sky"][0])
    m = min(W, H)
    horizon = H * rng.uniform(0.66, 0.74)
    _sky(doc, W, H, L, horizon)
    if lk in ("sunset", "dark") and kind == "pumpjacks":
        doc.add("Sun", Shape(circle(W * rng.uniform(0.6, 0.85), horizon - m * 0.12, m * 0.16), fill=mix(L["light"], L["sky"][1], 0.35)))
    if kind == "pumpjacks":
        for i in range(rng.randint(3, 5)):
            s = m * rng.uniform(0.18, 0.34)
            x = W * (0.12 + 0.2 * i + rng.uniform(-0.04, 0.04))
            for sh in pumpjack(x, horizon + m * 0.01 * i, s, mix(L["ink"], L["sky"][-1], 0.25 * (i % 2)), rng.uniform(-1, 1)):
                doc.add("Pumps", sh)
        for k in range(rng.randint(3, 5)):
            for sh in barrel(W * (0.58 + 0.08 * k), H * 0.95, m * 0.2, L["barrel2"] if k % 2 else L["barrel"], L["light"], L["ink"] if k == 1 else None):
                doc.add("Barrels", sh)
        for sh in up_arrow(_zig(rng, W * 0.06, horizon - m * 0.05, W * 0.9, H * 0.08, 7), L["accent"], m * 0.022):
            doc.add("Chart", sh)
        subj, motifs = "Oil Price Crisis with Pump Jacks and Barrels", ["pump jack", "oil barrels", "price rise"]
    elif kind == "fuel_price":
        for sh in up_arrow(_zig(rng, W * 0.05, H * 0.36, W * 0.44, H * 0.07, 4), L["accent"], m * 0.018):
            doc.add("Chart", sh)
        for sh in price_board(W * 0.66, H * 0.12, m * 0.5, m * 0.62, L["ink"], "#111111", "#FFD23F", L["accent"], rng):
            doc.add("Board", sh)
        for i, x in enumerate((W * 0.2, W * 0.36)):
            for sh in fuel_pump(x, H * 0.94, m * 0.5, L["barrel2"] if i == 0 else L["barrel"], "#BDE0FE", L["ink"]):
                doc.add("Pumps", sh)
        doc.add("Ground", Shape(rect(W * 0.05, H * 0.94, W * 0.48, H * 0.03), fill=shade(L["ground"], 0.2)))
        subj, motifs = "Fuel Price Increase at Gas Station", ["fuel prices", "gas pump", "price board"]
    elif kind == "barrels_chart":
        bx = W * 0.2
        for sh in candles(rng, W * 0.4, H * 0.1, W * 0.94, horizon - m * 0.04, rng.randint(12, 18), "#2A9D8F", L["accent"], L["ink"]):
            doc.add("Chart", sh)
        for row, n in enumerate((4, 3, 2)):
            for j in range(n):
                x = bx + (j - (n - 1) / 2) * m * 0.13
                for sh in barrel(x, H * 0.97 - row * m * 0.155, m * 0.16, L["barrel"] if (j + row) % 2 else L["barrel2"], L["light"]):
                    doc.add("Barrels", sh)
        for sh in up_arrow(_zig(rng, W * 0.06, H * 0.42, W * 0.36, H * 0.08, 4), L["accent"], m * 0.022):
            doc.add("Arrow", sh)
        subj, motifs = "Crude Oil Price Rise with Barrels and Candlestick Chart", ["oil barrels", "candlestick chart", "crude oil"]
    else:
        # tanker on the sea, a broken pipeline and a warning sign
        sea = mix(L["sky"][-1], "#1D3557", 0.5)
        doc.add("Ground", Shape(rect(0, horizon, W, H - horizon), fill=sea))
        tx, ty, tw = W * 0.32, horizon + m * 0.08, m * 1.0
        hull = [(tx - tw / 2, ty - m * 0.06), (tx + tw / 2, ty - m * 0.06), (tx + tw * 0.44, ty + m * 0.05), (tx - tw * 0.46, ty + m * 0.05)]
        doc.add("Ship", Shape(polygon(hull), fill=L["barrel"]))
        doc.add("Ship", Shape(rect(tx - tw / 2, ty - m * 0.06, tw, m * 0.025), fill=L["barrel2"]))
        doc.add("Ship", Shape(rect(tx + tw * 0.28, ty - m * 0.2, m * 0.1, m * 0.14), fill=L["light"]))
        doc.add("Ship", Shape(rect(tx + tw * 0.3, ty - m * 0.26, m * 0.03, m * 0.07), fill=L["ink"]))
        for k in range(5):
            doc.add("Ship", Shape(rect(tx - tw * 0.4 + k * tw * 0.13, ty - m * 0.1, tw * 0.1, m * 0.04), fill=shade(L["barrel"], 0.2)))
        py = H * 0.85
        for seg, (a, b) in enumerate(((W * 0.5, W * 0.7), (W * 0.74, W * 1.0))):
            doc.add("Pipe", Shape(rect(a, py - m * 0.035, b - a, m * 0.07), fill="#8D99AE"))
            doc.add("Pipe", Shape(rect(a, py - m * 0.035, b - a, m * 0.015), fill="#EDF2F4"))
        doc.add("Pipe", Shape(smooth_closed([(W * 0.7, py - m * 0.02), (W * 0.715, py + m * 0.06), (W * 0.705, py + m * 0.11),
                                             (W * 0.69, py + m * 0.06)], 0.4), fill="#111111"))
        wx, wy, ws = W * 0.8, H * 0.32, m * 0.26
        doc.add("Warning", Shape(polygon([(wx, wy - ws * 0.6), (wx + ws * 0.62, wy + ws * 0.48), (wx - ws * 0.62, wy + ws * 0.48)]), fill="#FFD23F"))
        doc.add("Warning", Shape(polygon([(wx, wy - ws * 0.6), (wx + ws * 0.62, wy + ws * 0.48), (wx - ws * 0.62, wy + ws * 0.48)]),
                                 stroke=L["ink"], width=ws * 0.05))
        doc.add("Warning", Shape(polygon([(wx - ws * 0.05, wy - ws * 0.25), (wx + ws * 0.05, wy - ws * 0.25), (wx + ws * 0.03, wy + ws * 0.15),
                                          (wx - ws * 0.03, wy + ws * 0.15)]), fill=L["ink"]))
        doc.add("Warning", Shape(circle(wx, wy + ws * 0.3, ws * 0.05), fill=L["ink"]))
        for sh in up_arrow(_zig(rng, W * 0.05, H * 0.42, W * 0.6, H * 0.1, 5), L["accent"], m * 0.02):
            doc.add("Chart", sh)
        subj, motifs = "Global Oil Supply Chain Disruption", ["oil tanker", "broken pipeline", "supply chain"]
    title = {"pumpjacks": "Global Oil Price Crisis Concept with Pump Jacks, Oil Barrels and Rising Price Arrow, Energy Market Risk",
             "fuel_price": "Fuel Price Increase Concept with Gas Station Pumps and Rising Price Board, Energy Crisis Illustration",
             "barrels_chart": "Crude Oil Price Surge with Barrels and Rising Candlestick Chart, Global Energy Market Crisis",
             "supply": "Global Oil Supply Chain Disruption Concept with Tanker Ship, Broken Pipeline and Warning Sign, Energy Crisis"}[kind]
    return doc, {"kind": "background", "style": "oil_crisis", "subject": subj, "motifs": motifs,
                 "tags": ["oil", "oil price", "crisis", "energy crisis", "fuel", "petroleum", "crude oil", "energy market", "inflation",
                          "economy", "price increase", "barrel", "gasoline", "concept", "flat illustration", "finance", "business"],
                 "colors": [L["sky"][1], L["accent"], L["barrel"]], "bg": L["sky"][0], "size_class": "large_digital",
                 "title_parts": (title, [subj, "Oil Price Crisis Concept"], f"{subj}: flat vector concept illustration."),
                 "must": ["oil", "crisis"], "generic_key": "background"}


STYLES = {"oil_crisis": "Oil price crisis concepts"}
GENERATORS = {"oil_crisis": oil_crisis}
