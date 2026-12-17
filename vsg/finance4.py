"""More finance designs: receipt, card payment terminal, tax and accounting, wallet with cash, currency exchange,
savings jar with a coin plant, and a stock market ticker board."""
import math

from .core import Doc, Shape, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix, contrast, luminance
from .params import S, var, get
from . import lettering as L
from .tech import _dark_bg
from .finance import _area, _colors
from .finance import _info as _finfo


def _info(style, subject, motifs, tags, colors, bg, tech=False):
    info = _finfo(style, subject, motifs, tags, colors, bg, tech)
    if style != "ticker_board":          # pictures of things: called illustrations, not abstract backgrounds
        info.update(themed=True, noun=" Illustration")
    return info
from .finance2 import _coin, _note

GREEN, RED = "#22C55E", "#EF4444"


def _txt(doc, layer, s, cx, cy, h, col, maxw=None, stroke=1.4):
    shapes, w, _ = L.text(s, cx, cy, h, maxw, col, stroke)
    for sh in shapes:
        doc.add(layer, sh)
    return w


def _percent(doc, layer, x, y, s, col):
    """A drawn percent sign (the lettering's % reads as an X at large sizes)."""
    doc.add(layer, Shape(polygon([(x + s * 0.32, y - s * 0.5), (x - s * 0.32, y + s * 0.5)], closed=False), stroke=col, width=s * 0.13, cap="round"))
    doc.add(layer, Shape(circle(x - s * 0.24, y - s * 0.28, s * 0.15), stroke=col, width=s * 0.1))
    doc.add(layer, Shape(circle(x + s * 0.24, y + s * 0.28, s * 0.15), stroke=col, width=s * 0.1))


def _backdrop(doc, rng, cx, cy, R, c1, c2, bg, layer="Backdrop"):
    """A soft blob behind the main object, with rings, dots and plus signs around it, so it doesn't float on flat colour."""
    from .core import smooth_closed
    pts = [(cx + math.cos(a) * R * rng.uniform(0.85, 1.12), cy + math.sin(a) * R * rng.uniform(0.85, 1.12)) for a in [i * math.tau / 9 for i in range(9)]]
    doc.add(layer, Shape(smooth_closed(pts), fill=mix(bg, c1, 0.14)))
    doc.add(layer, Shape(circle(cx, cy, R * 1.35), stroke=mix(bg, c1, 0.2), width=R * 0.012))
    for _ in range(18):
        a, d = rng.uniform(0, math.tau), R * rng.uniform(1.15, 1.9)
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        col = mix(bg, rng.choice([c1, c2]), 0.45)
        if rng.random() < 0.5:
            doc.add(layer, Shape(circle(x, y, R * rng.uniform(0.012, 0.025)), fill=col))
        else:
            k = R * rng.uniform(0.025, 0.04)
            doc.add(layer, Shape(rect(x - k, y - k * 0.28, 2 * k, k * 0.56), fill=col))
            doc.add(layer, Shape(rect(x - k * 0.28, y - k, k * 0.56, 2 * k), fill=col))


def _box(W, H):
    ax0, ay0, ax1, ay1 = _area(W, H)
    u = min(ax1 - ax0, ay1 - ay0) / 100
    return ax0, ay0, ax1, ay1, u, (ax0 + ax1) / 2, (ay0 + ay1) / 2


def _scatter_coins(doc, rng, area, u, n, layer="Coins"):
    ax0, ay0, ax1, ay1 = area
    spots = []
    for _ in range(n * 40):              # never overlapping each other
        if len(spots) >= n:
            break
        r = u * rng.uniform(2.5, 5)
        if ax1 - ax0 < 3 * r or ay1 - ay0 < 3 * r:
            continue
        x, y = rng.uniform(ax0 + r * 1.3, ax1 - r * 1.3), rng.uniform(ay0 + r * 1.3, ay1 - r * 1.3)     # whole coin inside the area
        if all(math.hypot(x - a, y - b) > (r + rr) * 1.2 for a, b, rr in spots):
            spots.append((x, y, r))
    for x, y, r in sorted(spots, key=lambda p: p[1]):
        doc.add(layer, Shape(circle(x, y + r * 0.15, r), fill="#C88A00"))
        doc.add(layer, Shape(circle(x, y, r), fill="#F5B700"))
        doc.add(layer, Shape(circle(x, y, r * 0.72), fill="#FFD54F"))
        _txt(doc, layer, "$", x, y, r * 0.9, "#C88A00", None, 1.3)


def receipt(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.3)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    w, h = u * 46, u * 78
    x0, y0 = cx - w / 2, cy - h / 2
    tilt = rng.uniform(-0.06, 0.06)

    def T(x, y):          # a slight tilt for the paper
        dx, dy = x - cx, y - cy
        return cx + dx * math.cos(tilt) - dy * math.sin(tilt), cy + dx * math.sin(tilt) + dy * math.cos(tilt)
    zig = []
    n = 12
    for k in range(n + 1):
        zig.append((x0 + w * k / n, y0 + h + (u * 2.2 if k % 2 else 0)))
    paper = [(x0, y0)] + [(x0 + w, y0)] + zig[::-1]
    doc.add("Receipt", Shape(polygon([T(x + u * 1.2, y + u * 1.6) for x, y in paper]), fill=mix(bg, "#000000", 0.22)))
    doc.add("Receipt", Shape(polygon([T(x, y) for x, y in paper]), fill="#FFFFFF"))
    ink = "#37474F"
    head = rng.choice(["RECEIPT", "INVOICE", "BILL", "THANK YOU"])
    hx, hy = T(cx, y0 + u * 8)
    _txt(doc, "Receipt", head, hx, hy, u * 5, c1 if contrast(c1, "#FFFFFF") > 2 else ink, w * 0.8, 1.6)
    y = y0 + u * 16
    for k in range(rng.randint(6, 9)):
        lw_ = w * rng.uniform(0.3, 0.55)
        doc.add("Receipt", Shape(polygon([T(x0 + u * 5, y), T(x0 + u * 5 + lw_, y), T(x0 + u * 5 + lw_, y + u * 1.6), T(x0 + u * 5, y + u * 1.6)]),
                                 fill=mix(ink, "#FFFFFF", 0.55)))
        num = f"{rng.randint(1, 99)}.{rng.randint(0, 99):02d}"
        nx, ny = T(x0 + w - u * 5 - len(num) * u * 1.0, y + u * 0.8)
        _txt(doc, "Receipt", num, nx, ny, u * 2.2, ink, None, 1.2)
        y += u * 5
    for k in range(int(w / (u * 2))):           # dashed rule
        a = x0 + u * 3 + k * u * 2
        if a + u > x0 + w - u * 3:
            break
        doc.add("Receipt", Shape(polygon([T(a, y), T(a + u, y)], closed=False), stroke=mix(ink, "#FFFFFF", 0.5), width=u * 0.4))
    y += u * 5
    tx, ty = T(x0 + u * 11, y)
    _txt(doc, "Receipt", "TOTAL", tx, ty, u * 3, ink, None, 1.5)
    tot = f"${rng.randint(20, 999)}.{rng.randint(0, 99):02d}"
    tx, ty = T(x0 + w - u * 5 - len(tot) * u * 1.4, y)
    _txt(doc, "Receipt", tot, tx, ty, u * 3.2, c1 if contrast(c1, "#FFFFFF") > 2 else ink, None, 1.6)
    y += u * 6
    for k in range(28):                         # barcode
        bw = u * rng.choice([0.4, 0.7, 1.0])
        bx = x0 + u * 8 + k * u * 1.1
        if bx > x0 + w - u * 8:
            break
        doc.add("Receipt", Shape(polygon([T(bx, y), T(bx + bw, y), T(bx + bw, y + u * 6), T(bx, y + u * 6)]), fill=ink))
    _scatter_coins(doc, rng, (ax0, ay0 + (ay1 - ay0) * 0.6, ax0 + (ax1 - ax0) * 0.3, ay1), u, rng.randint(2, 4))
    what = {"RECEIPT": "Shopping Receipt", "INVOICE": "Invoice Receipt", "BILL": "Bill Receipt", "THANK YOU": "Thank You Shopping Receipt"}[head]
    return doc, dict(_info("receipt", f"{what} with Total and Barcode", ["receipt", "invoice", "barcode", "gold coins"],
                      ["payment", "bill", "purchase", "shopping", "expenses", "accounting", "transaction", "cashier"], [c1, "#FFFFFF"], bg), focus_kw=["invoice", "billing"] if head == "INVOICE" else (["bill", "billing"] if head == "BILL" else ["receipt"]))


def pos_terminal(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.4)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    body = rng.choice(["#263238", "#37474F", "#1F2937"])
    tw, th = u * 34, u * 62
    tx, ty = cx - tw / 2 - u * 8, cy - th / 2 + u * 10
    _backdrop(doc, rng, cx + u * 6, cy, u * 52, c1, c2, bg)
    # a receipt coming out of the top of the terminal
    rw, rh = tw * 0.7, u * 22
    rx, ry = tx + (tw - rw) / 2, ty - rh + u * 2
    zig = [(rx + rw * i / 10, ry - (u * 1.2 if i % 2 else 0)) for i in range(11)]
    doc.add("Receipt", Shape(polygon(zig + [(rx + rw, ty + u * 2), (rx, ty + u * 2)]), fill="#FFFFFF", stroke=mix(body, "#FFFFFF", 0.7),
                             width=u * 0.3))
    for k in range(4):
        doc.add("Receipt", Shape(rect(rx + u * 2.5, ry + u * (3.5 + k * 3.6), rw * (0.55 if k % 2 else 0.7), u * 1.1), fill="#B0BEC5"))
        doc.add("Receipt", Shape(rect(rx + rw - u * 7, ry + u * (3.5 + k * 3.6), u * 4.5, u * 1.1), fill="#90A4AE"))
    doc.add("Terminal", Shape(rounded_rect(tx + u * 1.5, ty + u * 2, tw, th, u * 4), fill=mix(bg, "#000000", 0.25)))
    doc.add("Terminal", Shape(rounded_rect(tx, ty, tw, th, u * 4), fill=body))
    sx, sy, sw, sh = tx + u * 3, ty + u * 4, tw - u * 6, th * 0.36
    doc.add("Terminal", Shape(rounded_rect(sx, sy, sw, sh, u * 1.5), fill=mix(c1, "#FFFFFF", 0.82)))
    word = rng.choice(["PAID", "APPROVED", "TAP"])
    _txt(doc, "Terminal", word, sx + sw / 2, sy + sh * 0.35, u * 3.4, shade(c1, -0.3), sw * 0.8, 1.6)
    doc.add("Terminal", Shape(circle(sx + sw / 2, sy + sh * 0.72, u * 3.4), fill=GREEN))
    doc.add("Terminal", Shape(polygon([(sx + sw / 2 - u * 1.6, sy + sh * 0.72), (sx + sw / 2 - u * 0.4, sy + sh * 0.72 + u * 1.3),
                                       (sx + sw / 2 + u * 1.8, sy + sh * 0.72 - u * 1.3)], closed=False), stroke="#FFFFFF", width=u * 0.8, join="round", cap="round"))
    ky = sy + sh + u * 4
    kw = (tw - u * 10) / 3
    for k in range(12):
        x, y = tx + u * 3 + (k % 3) * (kw + u * 2), ky + (k // 3) * (kw * 0.62 + u * 1.6)
        col = [None, None, None][0]
        fill = {9: RED, 11: GREEN}.get(k, mix(body, "#FFFFFF", 0.2))
        doc.add("Terminal", Shape(rounded_rect(x, y, kw, kw * 0.62, u * 0.8), fill=fill))
    # card tapping with contactless waves
    cw_, ch_ = u * 40, u * 25
    cxx, cyy = tx + tw + u * 2, ty + u * 2
    doc.add("Card", Shape(rounded_rect(cxx + u * 1.2, cyy + u * 1.6, cw_, ch_, u * 2.5), fill=mix(bg, "#000000", 0.25)))
    doc.add("Card", Shape(rounded_rect(cxx, cyy, cw_, ch_, u * 2.5), fill=c1))
    doc.add("Card", Shape(rounded_rect(cxx + u * 4, cyy + u * 7, u * 7, u * 5.4, u * 1), fill="#F5C451"))
    doc.add("Card", Shape(polygon([(cxx + cw_ * 0.45, cyy), (cxx + cw_ * 0.75, cyy), (cxx + cw_ * 0.4, cyy + ch_), (cxx + cw_ * 0.1, cyy + ch_)]),
                          fill=mix(c1, "#FFFFFF", 0.12)))           # a diagonal sheen band across the card
    ink = "#FFFFFF" if luminance(c1) < 0.55 else "#263238"
    for k in range(4):                                             # card number as four groups of dots
        for j in range(4):
            doc.add("Card", Shape(circle(cxx + u * 4.5 + k * u * 8.6 + j * u * 1.8, cyy + ch_ * 0.72, u * 0.6), fill=mix(ink, c1, 0.25)))
    doc.add("Card", Shape(rect(cxx + u * 4, cyy + ch_ * 0.84, u * 12, u * 1.2), fill=mix(ink, c1, 0.45)))
    hx, hy = cxx + cw_ - u * 10, cyy + ch_ * 0.74                    # a plain silver hologram square (no card brand)
    doc.add("Card", Shape(rounded_rect(hx, hy, u * 6.5, u * 4.5, u * 0.8), fill="#C9CED6"))
    doc.add("Card", Shape(polygon([(hx + u * 1.5, hy), (hx + u * 3.5, hy), (hx + u * 1.8, hy + u * 4.5), (hx, hy + u * 4.5), (hx, hy + u * 3)]),
                          fill="#E6E9EE"))
    for k in range(3):                                             # contactless mark next to the chip
        r = u * (1.6 + k * 1.3)
        pts = [(cxx + u * 14 + r * math.cos(math.radians(a)), cyy + u * 9.7 + r * math.sin(math.radians(a))) for a in range(-45, 46, 9)]
        doc.add("Card", Shape(polygon(pts, closed=False), stroke=mix(ink, c1, 0.3), width=u * 0.5, cap="round"))
    wc = c2 if contrast(c2, bg) > 1.6 else mix(c1, "#FFFFFF", 0.5)
    for k in range(3):          # contactless waves on the far side of the card
        r = u * (5 + k * 4)
        pts = [(cxx + cw_ + u * 2 + r * math.cos(math.radians(a)), cyy + ch_ / 2 + r * math.sin(math.radians(a))) for a in range(-40, 41, 5)]
        doc.add("Waves", Shape(polygon(pts, closed=False), stroke=wc, width=u * 1.2, cap="round"))
    what = {"PAID": "Contactless Card Payment Terminal Showing Paid", "APPROVED": "Card Payment Terminal with Payment Approved",
            "TAP": "Tap to Pay Contactless Card Payment Terminal"}[word]
    return doc, _info("pos_terminal", what, ["payment terminal", "credit card", "contactless waves", {"TAP": "tap to pay"}.get(word, word.lower())],
                      ["contactless payment", "card payment", "pos", "nfc", "cashless", "shopping", "checkout", "transaction"], [c1, body], bg, tech=True)


def tax(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.25)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    ink = "#37474F"
    # document stack
    for k in range(3):
        dx = -k * u * 2.2
        x, y = cx - u * 36 + dx, cy - u * 34 + k * u * 1.5
        doc.add("Papers", Shape(rounded_rect(x, y, u * 40, u * 54, u * 1.5), fill=mix("#FFFFFF", bg, 0.12 * k)))
    x, y = cx - u * 36, cy - u * 34
    head = rng.choice(["TAX", "TAX 2027", "INCOME TAX", "TAXES"])
    _txt(doc, "Papers", head, x + u * 20, y + u * 7, u * 4.5, c1 if contrast(c1, "#FFFFFF") > 2 else ink, u * 34, 1.7)
    for k in range(7):
        doc.add("Papers", Shape(rect(x + u * 5, y + u * 14 + k * u * 4.6, u * rng.uniform(16, 30), u * 1.3), fill=mix(ink, "#FFFFFF", 0.6)))
        doc.add("Papers", Shape(rect(x + u * 33, y + u * 14 + k * u * 4.6, u * 3, u * 1.3), fill=mix(ink, "#FFFFFF", 0.6)))
    # calculator
    kx, ky, kw, kh = cx + u * 2, cy - u * 18, u * 30, u * 46
    doc.add("Calc", Shape(rounded_rect(kx + u, ky + u * 1.5, kw, kh, u * 3), fill=mix(bg, "#000000", 0.22)))
    doc.add("Calc", Shape(rounded_rect(kx, ky, kw, kh, u * 3), fill="#37474F"))
    doc.add("Calc", Shape(rounded_rect(kx + u * 3, ky + u * 3, kw - u * 6, u * 9, u * 1), fill="#C8E6C9"))
    _txt(doc, "Calc", str(rng.randint(1000, 9999)), kx + kw - u * 4 - u * 7, ky + u * 7.5, u * 3.6, "#2E7D32", kw - u * 8, 1.4)
    for k in range(16):
        bx, by = kx + u * 3 + (k % 4) * u * 6.2, ky + u * 15 + (k // 4) * u * 7.2
        doc.add("Calc", Shape(rounded_rect(bx, by, u * 5, u * 5.6, u * 1), fill=c2 if k % 4 == 3 else "#ECEFF1"))
    # percent badge
    bx, by = kx + kw - u * 2, ky - u * 4
    doc.add("Badge", Shape(circle(bx, by, u * 9), fill=c1))
    _percent(doc, "Badge", bx, by, u * 9, "#FFFFFF" if contrast("#FFFFFF", c1) > 2 else ink)
    # pen
    px, py = cx - u * 4, cy + u * 26
    doc.add("Pen", Shape(polygon([(px, py), (px + u * 34, py - u * 16), (px + u * 35.5, py - u * 13), (px + u * 1.5, py + u * 3)]), fill=c2))
    doc.add("Pen", Shape(polygon([(px, py), (px + u * 1.5, py + u * 3), (px - u * 3, py + u * 3.2)]), fill="#37474F"))
    return doc, _info("tax", "Tax Return Documents with Calculator and Percent Sign", ["tax form", "calculator", "documents", "percent sign", "pen"],
                      ["tax", "taxes", "accounting", "bookkeeping", "tax season", "finance", "income tax", "audit"], [c1, c2], bg)


def wallet(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.3)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    leather = rng.choice(["#6D4C41", "#4E342E", "#37474F", shade(c1, -0.2), "#8D6E63"])
    ww, wh = u * 62, u * 40
    x0, y0 = cx - ww / 2, cy - wh / 2 + u * 6
    note = "#7CB87A"
    for k in range(3):        # banknotes sticking out
        nx = x0 + u * 6 + k * u * 5
        ny = y0 - u * 12 + k * u * 2
        doc.add("Cash", Shape(polygon([(nx, ny + u * 4), (nx + u * 44, ny - u * 2), (nx + u * 46, ny + u * 18), (nx + u * 2, ny + u * 24)]),
                              fill=shade(note, -0.08 * k)))
        doc.add("Cash", Shape(circle(nx + u * 23, ny + u * 10.5, u * 4.5), fill=shade(note, 0.18)))
        _txt(doc, "Cash", "$", nx + u * 23, ny + u * 10.5, u * 5, shade(note, -0.4), None, 1.6)
    doc.add("Wallet", Shape(rounded_rect(x0 + u, y0 + u * 2, ww, wh, u * 5), fill=mix(bg, "#000000", 0.25)))
    doc.add("Wallet", Shape(rounded_rect(x0, y0, ww, wh, u * 5), fill=leather))
    doc.add("Wallet", Shape(rounded_rect(x0 + u * 2, y0 + u * 2, ww - u * 4, wh - u * 4, u * 4), stroke=mix(leather, "#FFFFFF", 0.25),
                            width=u * 0.5))
    doc.add("Wallet", Shape(rounded_rect(x0 + ww * 0.55, y0 + wh * 0.3, ww * 0.5, wh * 0.4, u * 4), fill=shade(leather, 0.12)))
    doc.add("Wallet", Shape(circle(x0 + ww * 0.68, y0 + wh * 0.5, u * 3), fill="#F5C451"))
    _scatter_coins(doc, rng, (x0 - u * 6, y0 + wh, x0 + ww + u * 6, y0 + wh + u * 12), u, rng.randint(3, 6))
    return doc, _info("wallet", "Leather Wallet with Cash and Coins", ["wallet", "banknotes", "cash", "gold coins", "dollar"],
                      ["money", "savings", "payment", "personal finance", "budget", "cash", "spending", "income"], [leather, note], bg)


def exchange(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.5)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    R = u * 30
    lw = u * 5
    for k, col in enumerate((c1, c2)):          # two arrows chasing each other round a circle
        a0 = math.radians(200 + k * 180)
        pts = [(cx + R * math.cos(a0 + t * math.radians(130)), cy + R * math.sin(a0 + t * math.radians(130))) for t in [i / 30 for i in range(31)]]
        doc.add("Arrows", Shape(polygon(pts, closed=False), stroke=col, width=lw, cap="round"))
        a1 = a0 + math.radians(130)
        tx, ty = cx + R * math.cos(a1), cy + R * math.sin(a1)
        dx, dy = -math.sin(a1), math.cos(a1)
        nx, ny = math.cos(a1), math.sin(a1)
        doc.add("Arrows", Shape(polygon([(tx + dx * u * 8, ty + dy * u * 8), (tx + nx * u * 6, ty + ny * u * 6), (tx - nx * u * 6, ty - ny * u * 6)]), fill=col))
    for k, (dx, dy) in enumerate(((-1, -1), (1, 1))):
        x, y = cx + dx * R * 0.5, cy + dy * R * 0.42
        col = (c1, c2)[k]
        doc.add("Coins", Shape(circle(x, y + u * 1.2, u * 12), fill=shade(col, -0.25)))
        doc.add("Coins", Shape(circle(x, y, u * 12), fill=col))
        doc.add("Coins", Shape(circle(x, y, u * 9.5), stroke=mix(col, "#FFFFFF", 0.4), width=u * 0.8))
        sym = "$" if k == 0 else rng.choice(["$", "%"])
        sc = "#FFFFFF" if contrast("#FFFFFF", col) > 1.8 else "#263238"
        if sym == "%":
            _percent(doc, "Coins", x, y, u * 11, sc)
        else:
            _txt(doc, "Coins", sym, x, y, u * 11, sc, None, 2.0)
    # rate chart below
    pts = []
    v = 0
    for i in range(24):
        v += rng.uniform(-1, 1.2)
        pts.append((ax0 + (ax1 - ax0) * (0.15 + 0.7 * i / 23), cy + R * 1.45 - v * u * 1.2))
    doc.add("Chart", Shape(smooth_open(pts), stroke=mix(c1, bg, 0.3), width=u * 0.9, cap="round"))
    return doc, _info("exchange", "Currency Exchange with Circular Arrows and Coins", ["exchange arrows", "coins", "dollar sign", "rate chart"],
                      ["currency exchange", "foreign exchange", "forex", "money transfer", "conversion", "finance", "banking", "trading"], [c1, c2], bg)


def savings_jar(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.2)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1, u, cx, cy = _box(W, H)
    jw, jh = u * 40, u * 46
    x0, y0 = cx - jw / 2 - u * 10, cy - jh / 2 + u * 12
    glass = mix("#E0F2FE", bg, 0.25)
    doc.add("Jar", Shape(rounded_rect(x0, y0, jw, jh, u * 6), fill=glass))
    cr = u * 4.2                               # coins piled inside, kept within the glass
    inner0, inner1 = x0 + u * 3 + cr, x0 + jw - u * 3 - cr
    per = max(2, int((inner1 - inner0) / (cr * 1.9)) + 1)
    step = (inner1 - inner0) / (per - 1)
    for row in range(7):
        n_row = per - (row % 2)
        for k in range(n_row):
            x = inner0 + k * step + (row % 2) * step / 2
            y = y0 + jh - u * 5 - row * u * 3.2
            if row > 4 and k > n_row // 2:
                continue
            doc.add("Jar", Shape(ellipse(x, y, cr, u * 1.9), fill="#C88A00"))
            doc.add("Jar", Shape(ellipse(x, y - u * 0.6, cr, u * 1.9), fill="#F5B700"))
    doc.add("Jar", Shape(rounded_rect(x0 + u * 4, y0 + u * 4, u * 3, jh - u * 12, u * 1.5), fill=mix("#FFFFFF", glass, 0.3)))
    doc.add("Jar", Shape(rounded_rect(x0 - u * 2, y0 - u * 6, jw + u * 4, u * 7, u * 2), fill=c1))
    lbl = rng.choice(["SAVINGS", "SAVE", "FUND", "GOALS"])
    doc.add("Jar", Shape(rounded_rect(x0 + u * 6, y0 + jh * 0.3, jw - u * 12, u * 10, u * 2), fill="#FFFFFF"))
    _txt(doc, "Jar", lbl, x0 + jw / 2, y0 + jh * 0.3 + u * 5, u * 4, c1 if contrast(c1, "#FFFFFF") > 2 else "#37474F", jw - u * 16, 1.6)
    # coin stacks growing to the right, with a sprout on the tallest
    sx = x0 + jw + u * 8
    for k in range(3):
        n = 3 + k * 3
        for j in range(n):
            y = y0 + jh - j * u * 3
            doc.add("Stacks", Shape(ellipse(sx + k * u * 13, y, u * 5.5, u * 2.2), fill="#C88A00"))
            doc.add("Stacks", Shape(ellipse(sx + k * u * 13, y - u * 0.8, u * 5.5, u * 2.2), fill="#F5B700"))
    topx, topy = sx + 2 * u * 13, y0 + jh - 9 * u * 3
    doc.add("Plant", Shape(polygon([(topx, topy), (topx, topy - u * 12)], closed=False), stroke="#43A047", width=u * 1.2, cap="round"))
    for side in (-1, 1):
        doc.add("Plant", Shape(ellipse(topx + side * u * 4, topy - u * 10 + (side + 1) * u * 1.5, u * 4.5, u * 2.4), fill="#66BB6A" if side < 0 else "#43A047"))
    what = {"SAVINGS": "Savings Jar", "SAVE": "Save Money Jar", "FUND": "Savings Fund Jar", "GOALS": "Savings Goals Jar"}[lbl]
    return doc, _info("savings_jar", f"{what} Full of Coins with Growing Coin Stacks", ["savings jar", "gold coins", "coin stacks", "sprout"],
                      ["savings", "saving money", "investment growth", "personal finance", "budget", "retirement", "piggy bank", "financial goals"],
                      [c1, "#F5B700"], bg)


def ticker_board(rng, W, H, pal):
    bg = rng.choice(["#0B1220", "#0F172A", "#111827", _dark_bg(pal)])
    doc = Doc(W, H, bg)
    _, c1, c2 = _colors(rng, pal, 1.0)
    cols_n = rng.choice([4, 5, 6]) if W >= H else rng.choice([3, 4])
    rows_n = max(4, int(cols_n * H / W * 1.6))
    m = min(W, H) * 0.05
    cw, ch = (W - 2 * m) / cols_n, (H - 2 * m) / rows_n
    tile = shade(bg, 0.08)
    letters = "ABCDEFGHIKLMNOPRSTUVWXZ"
    for i in range(cols_n):
        for j in range(rows_n):
            x, y = m + i * cw + cw * 0.05, m + j * ch + ch * 0.08
            w, h = cw * 0.9, ch * 0.84
            up = rng.random() < 0.6
            col = GREEN if up else RED
            doc.add("Tiles", Shape(rounded_rect(x, y, w, h, h * 0.08), fill=tile))
            sym = "".join(rng.choice(letters) for _ in range(rng.choice([3, 4])))
            _txt(doc, "Tiles", sym, x + w * 0.24, y + h * 0.28, h * 0.17, "#E5E7EB", w * 0.4, 1.4)
            val = f"{rng.randint(1, 999)}.{rng.randint(0, 99):02d}"
            _txt(doc, "Tiles", val, x + w * 0.74, y + h * 0.28, h * 0.15, "#E5E7EB", w * 0.44, 1.2)
            pct = f"{'+' if up else '-'}{rng.uniform(0.1, 9.9):.1f}%"
            _txt(doc, "Tiles", pct, x + w * 0.74, y + h * 0.55, h * 0.13, col, w * 0.44, 1.3)
            tri = [(x + w * 0.1, y + h * (0.62 if up else 0.48)), (x + w * 0.18, y + h * (0.48 if up else 0.62)), (x + w * 0.26, y + h * (0.62 if up else 0.48))]
            doc.add("Tiles", Shape(polygon(tri), fill=col))
            pts = []
            v = 0
            for k in range(14):
                v += rng.uniform(-1, 1) + (0.25 if up else -0.25)
                pts.append((x + w * (0.08 + 0.84 * k / 13), y + h * 0.83 - v * h * 0.025))
            doc.add("Tiles", Shape(polygon(pts, closed=False), stroke=col, width=h * 0.018, join="round", cap="round"))
    return doc, _info("ticker_board", "Stock Market Ticker Board with Prices and Percent Changes", ["stock tickers", "price tiles", "up and down arrows", "sparklines"],
                      ["stock market", "stock exchange", "trading", "investing", "stocks", "market data", "finance", "portfolio"], [GREEN, RED], bg, tech=True)


STYLES = {"receipt": "Receipt / invoice", "pos_terminal": "Card payment terminal", "tax": "Tax documents and calculator",
          "wallet": "Wallet with cash", "exchange": "Currency exchange", "savings_jar": "Savings jar and coin stacks",
          "ticker_board": "Stock ticker board"}
GENERATORS = {"receipt": receipt, "pos_terminal": pos_terminal, "tax": tax, "wallet": wallet, "exchange": exchange,
              "savings_jar": savings_jar, "ticker_board": ticker_board}
