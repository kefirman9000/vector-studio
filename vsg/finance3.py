"""Even more finance: a phone banking / wallet app, credit cards, a piggy bank, gold bars, a financial
report on a clipboard, and an isometric bank. All generic (no brands, no real logos).
"""
import math

from .core import Path, Doc, Shape, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix, contrast, luminance
from .params import S, cells, count, var, get
from .tech import _dark_bg
from .finance import _area, _info, _colors, _walk
from .finance2 import _coin, COIN_COLS


def _phone(doc, x, y, w, h, body, screen):
    r = w * 0.13
    doc.add("Phone", Shape(rounded_rect(x, y, w, h, r), fill=body))
    m = w * 0.035
    doc.add("Phone", Shape(rounded_rect(x + m, y + m, w - 2 * m, h - 2 * m, r * 0.8), fill=screen))
    doc.add("Phone", Shape(rounded_rect(x + w * 0.36, y + m * 1.6, w * 0.28, w * 0.06, w * 0.03), fill=body))
    return x + m, y + m, w - 2 * m, h - 2 * m


def phone_wallet(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.4)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    h = min(ph * 0.88, pw * 0.9 * 2.05)
    w = h / 2.05
    x, y = ax0 + (pw - w) / 2, ay0 + (ph - h) / 2
    dark = rng.random() < 0.5
    screen = "#0F172A" if dark else "#F8FAFC"
    ink = "#E2E8F0" if dark else "#334155"
    faint = shade(screen, 0.12) if dark else shade(screen, -0.07)
    from .finance4 import _backdrop
    _backdrop(doc, rng, x + w / 2, y + h / 2, h * 0.5, c1, c2, bg)
    doc.add("Shadow", Shape(rounded_rect(x + w * 0.06, y + w * 0.08, w, h, w * 0.13), fill=mix(bg, "#000000", 0.18)))
    sx, sy, sw, sh = _phone(doc, x, y, w, h, "#1F2937", screen)
    p = sw * 0.07
    # balance card
    cy = sy + sh * 0.1
    doc.add("UI", Shape(rounded_rect(sx + p, cy, sw - 2 * p, sh * 0.2, sw * 0.06), fill=c1))
    on = "#FFFFFF" if contrast("#FFFFFF", c1) > 2 else "#1E1E1E"
    doc.add("UI", Shape(rounded_rect(sx + p * 2, cy + sh * 0.035, sw * 0.3, sh * 0.018, sh * 0.009), fill=mix(on, c1, 0.4)))
    doc.add("UI", Shape(rounded_rect(sx + p * 2, cy + sh * 0.075, sw * 0.55, sh * 0.04, sh * 0.015), fill=on))
    for k in range(3):
        doc.add("UI", Shape(circle(sx + p * 2.3 + k * sw * 0.2, cy + sh * 0.16, sw * 0.05), fill=mix(on, c1, 0.25)))
    # chart
    gy0, gy1 = sy + sh * 0.34, sy + sh * 0.54
    v = _walk(rng, 20, 0.35)
    lo, hi = min(v), max(v) + 1e-6
    pts = [(sx + p + (sw - 2 * p) * i / 19, gy1 - (vv - lo) / (hi - lo) * (gy1 - gy0)) for i, vv in enumerate(v)]
    doc.add("UI", Shape(polygon(pts + [(sx + sw - p, gy1), (sx + p, gy1)]), fill=mix(c2, screen, 0.8)))
    doc.add("UI", Shape(smooth_open(pts), stroke=c2, width=sw * 0.012, cap="round"))
    # transactions
    for k in range(5):
        ry = sy + sh * (0.6 + k * 0.075)
        doc.add("UI", Shape(circle(sx + p * 1.6, ry + sh * 0.025, sw * 0.045), fill=[c1, c2, faint][k % 3]))
        doc.add("UI", Shape(rounded_rect(sx + p * 2.8, ry + sh * 0.01, sw * 0.35, sh * 0.014, sh * 0.007), fill=ink))
        doc.add("UI", Shape(rounded_rect(sx + p * 2.8, ry + sh * 0.033, sw * 0.22, sh * 0.01, sh * 0.005), fill=faint))
        col = "#22C55E" if rng.random() < 0.6 else "#EF4444"
        doc.add("UI", Shape(rounded_rect(sx + sw - p - sw * 0.2, ry + sh * 0.015, sw * 0.2, sh * 0.016, sh * 0.008), fill=col))
    # two notification cards sticking out of the phone: money in, money out
    for k, (dy, sign) in enumerate(((0.3, 1), (0.62, -1))):
        side = 1 if k == 0 else -1
        nw, nh = w * 0.95, h * 0.11
        nx = x + w / 2 + side * w * 0.42 - nw / 2
        ny = y + h * dy
        if not (ax0 < nx and nx + nw < ax1):
            continue
        doc.add("Notes", Shape(rounded_rect(nx + w * 0.02, ny + w * 0.03, nw, nh, nh * 0.3), fill=mix(bg, "#000000", 0.15)))
        doc.add("Notes", Shape(rounded_rect(nx, ny, nw, nh, nh * 0.3), fill="#FFFFFF"))
        col = "#22C55E" if sign > 0 else "#EF4444"
        doc.add("Notes", Shape(circle(nx + nh * 0.55, ny + nh / 2, nh * 0.3), fill=col))
        ax_, ay_ = nx + nh * 0.55, ny + nh / 2
        d_ = nh * 0.14 * sign
        doc.add("Notes", Shape(polygon([(ax_, ay_ - d_ * 1.2), (ax_ - nh * 0.13, ay_ + d_ * 0.2), (ax_ + nh * 0.13, ay_ + d_ * 0.2)]), fill="#FFFFFF"))
        doc.add("Notes", Shape(rect(ax_ - nh * 0.04, ay_ - d_ * 0.1, nh * 0.08, d_ * 1.1 if sign > 0 else d_ * 1.1), fill="#FFFFFF"))
        doc.add("Notes", Shape(rounded_rect(nx + nh * 1.05, ny + nh * 0.28, nw * 0.42, nh * 0.16, nh * 0.08), fill="#334155"))
        doc.add("Notes", Shape(rounded_rect(nx + nh * 1.05, ny + nh * 0.56, nw * 0.28, nh * 0.12, nh * 0.06), fill="#CBD5E1"))
        doc.add("Notes", Shape(rounded_rect(nx + nw - nw * 0.25, ny + nh * 0.38, nw * 0.18, nh * 0.22, nh * 0.1), fill=col))
    # coins floating around
    placed = []
    for k in range(rng.randint(3, 6) * 6):
        if len(placed) >= 6:
            break
        r = w * rng.uniform(0.1, 0.18)
        side = rng.choice([-1, 1])
        cx = x + w / 2 + side * (w * 0.5 + r * rng.uniform(1.2, 2.6))
        cyy = y + h * rng.uniform(0.15, 0.85)
        if any(math.hypot(cx - a, cyy - b) < (r + rr) * 1.08 for a, b, rr in placed):
            continue                       # coins next to each other, not piled on top
        if ax0 + r < cx < ax1 - r:
            placed.append((cx, cyy, r))
            face, edge = COIN_COLS[0]
            _coin(doc, cx, cyy, r, face, edge, "rings", rng.choice([1.0, 1.0, 0.5]))
    return doc, _info("phone_wallet", "Mobile Banking App on Smartphone", ["smartphone", "banking app", "digital wallet", "balance", "coins"],
                      ["online banking", "mobile payment", "fintech", "e-wallet", "cashless", "money transfer", "finance app", "ui design"],
                      [c1, c2], bg, tech=True)


def _card(doc, cx, cy, w, ang, col, dark_chip):
    h = w * 0.63
    ca, sa = math.cos(ang), math.sin(ang)
    T = lambda x, y: (cx + x * ca - y * sa, cy + x * sa + y * ca)
    def rr(x, y, ww, hh, r, n=6):
        pts = []
        for (ox, oy, a0) in ((x + ww - r, y + r, -math.pi / 2), (x + ww - r, y + hh - r, 0), (x + r, y + hh - r, math.pi / 2), (x + r, y + r, math.pi)):
            for t in range(n + 1):
                a = a0 + math.pi / 2 * t / n
                pts.append(T(ox + r * math.cos(a), oy + r * math.sin(a)))
        return polygon(pts)
    doc.add("Cards", Shape(rr(-w / 2 + w * 0.03, -h / 2 + w * 0.05, w, h, w * 0.06), fill=shade(col, -0.45)))
    doc.add("Cards", Shape(rr(-w / 2, -h / 2, w, h, w * 0.06), fill=col))
    doc.add("Cards", Shape(rr(-w / 2, -h / 2 + h * 0.62, w, h * 0.38, w * 0.06), fill=shade(col, -0.08)))
    doc.add("Cards", Shape(rr(-w * 0.38, -h * 0.18, w * 0.15, h * 0.22, w * 0.02), fill=dark_chip))
    for k in range(3):        # contactless symbol next to the chip
        r = w * (0.03 + 0.025 * k)
        ox, oy = -w * 0.14, -h * 0.07
        pts = [T(ox + r * math.cos(t), oy + r * math.sin(t)) for t in [-0.7 + 1.4 * i / 8 for i in range(9)]]
        doc.add("Cards", Shape(polygon(pts, closed=False), stroke=mix(col, "#FFFFFF", 0.6), width=w * 0.008, cap="round"))
    on = mix(col, "#FFFFFF", 0.75) if luminance(col) < 0.5 else mix(col, "#000000", 0.6)
    for g in range(4):
        doc.add("Cards", Shape(rr(-w * 0.38 + g * w * 0.19, h * 0.12, w * 0.15, h * 0.06, h * 0.03, 3), fill=on))
    doc.add("Cards", Shape(rr(-w * 0.38, h * 0.3, w * 0.3, h * 0.05, h * 0.025, 3), fill=mix(on, col, 0.35)))
    for k in range(2):
        cx2, cy2 = T(w * 0.3 + k * w * 0.08, h * 0.3)
        doc.add("Cards", Shape(circle(cx2, cy2, w * 0.06), fill=mix(on, col, 0.2 + 0.3 * k)))


def credit_cards(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.4)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    n = count(rng.randint(2, 4), 1, 8)
    w = S(min(pw * 0.55, ph * 0.75) * rng.uniform(0.85, 1.05))
    cols = [c for c in pal.colors if contrast(c, bg) > 1.4] or [c1, c2]
    cols += ["#111827", "#D4AF37", "#1E3A8A", "#7C3AED"]
    for k in range(n):
        cx = ax0 + pw * (0.35 + 0.3 * k / max(1, n - 1)) + rng.uniform(-pw, pw) * 0.03
        cy = ay0 + ph * (0.62 - 0.24 * k / max(1, n - 1))
        _card(doc, cx, cy, w * (1 - 0.06 * k), rng.uniform(-0.35, -0.1), cols[k % len(cols)], "#E8C66A")
    if rng.random() < 0.7:   # contactless waves
        x, y = ax0 + pw * 0.86, ay0 + ph * 0.2
        for k in range(3):
            r = w * (0.08 + 0.06 * k)
            pts = [(x + r * math.cos(a), y + r * math.sin(a)) for a in [-0.7 + 1.4 * t / 12 for t in range(13)]]
            doc.add("Waves", Shape(polygon(pts, closed=False), stroke=c2, width=w * 0.02, cap="round"))
    return doc, _info("credit_cards", "Credit Cards", ["credit cards", "bank cards", "chip", "contactless payment", "plastic cards"],
                      ["payment", "shopping", "banking", "cashless", "debit card", "finance", "ecommerce", "money"], [c1, c2], bg)


def piggy_bank(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.25)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    pink = rng.choice(["#F6A5B8", "#F48FB1", "#FFB4C2", "#F7B7C5", "#F6A5B8", "#F2C14E", "#8FD3C1", "#A0C4FF", "#C8B6E2"])   # pink mostly
    dk = shade(pink, -0.22)
    face, edge = COIN_COLS[0]
    R = min(pw, ph) * 0.235
    flip = rng.choice([1, -1])                                  # the pig faces the coin stacks and the chart
    cx, cy = ax0 + pw * (0.3 if flip > 0 else 0.7), ay0 + ph * 0.64
    floor = cy + R * 0.95
    # a faint rising bar chart and arrow behind the coin stacks: savings growing
    gx0 = ax0 + pw * (0.55 if flip > 0 else 0.05)
    for i in range(5):
        bh = ph * (0.12 + 0.11 * i)
        doc.add("Chart", Shape(rounded_rect(gx0 + i * pw * 0.085, floor - bh, pw * 0.06, bh, pw * 0.01), fill=mix(c1, bg, 0.82)))
    doc.add("Chart", Shape(Path().M(gx0, floor - ph * 0.12).L(gx0 + pw * 0.15, floor - ph * 0.25).L(gx0 + pw * 0.24, floor - ph * 0.2)
                           .L(gx0 + pw * 0.4, floor - ph * 0.62), stroke=mix(c2, bg, 0.45), width=R * 0.05, cap="round", join="round"))
    ax, ay = gx0 + pw * 0.4, floor - ph * 0.62
    doc.add("Chart", Shape(polygon([(ax + R * 0.12, ay - R * 0.1), (ax - R * 0.13, ay - R * 0.06), (ax + R * 0.03, ay + R * 0.15)]),
                           fill=mix(c2, bg, 0.45)))
    doc.add("Floor", Shape(rect(ax0 - pw, floor, pw * 3, R * 0.03), fill=mix(bg, "#000000", 0.1)))
    doc.add("Shadow", Shape(ellipse(cx, floor, R * 1.1, R * 0.12), fill=mix(bg, "#000000", 0.15)))
    for lx in (-0.55, -0.15, 0.25, 0.6):
        doc.add("Pig", Shape(rounded_rect(cx + flip * lx * R - R * 0.13, cy + R * 0.45, R * 0.26, R * 0.5, R * 0.08), fill=dk))
    for ex in (0.3, 0.62):                                      # two ears
        doc.add("Pig", Shape(polygon([(cx + flip * R * (ex - 0.12), cy - R * 0.7), (cx + flip * R * (ex + 0.02), cy - R * 1.08),
                                      (cx + flip * R * (ex + 0.18), cy - R * 0.62)]), fill=dk if ex > 0.5 else shade(dk, -0.12)))
    doc.add("Pig", Shape(ellipse(cx, cy, R * 1.15, R * 0.88), fill=pink))
    doc.add("Pig", Shape(ellipse(cx + flip * R * 0.55, cy + R * 0.05, R * 0.16, R * 0.1), fill=mix(pink, "#E91E63", 0.18)))   # cheek
    doc.add("Pig", Shape(ellipse(cx + flip * R * 1.1, cy - R * 0.05, R * 0.25, R * 0.3), fill=dk))
    for d in (-1, 1):
        doc.add("Pig", Shape(ellipse(cx + flip * R * 1.12, cy - R * 0.05 + d * R * 0.1, R * 0.05, R * 0.07), fill=shade(dk, -0.3)))
    doc.add("Pig", Shape(circle(cx + flip * R * 0.62, cy - R * 0.3, R * 0.08), fill="#2B2D42"))
    doc.add("Pig", Shape(smooth_open([(cx - flip * R * 1.12, cy - R * 0.1), (cx - flip * R * 1.35, cy - R * 0.3), (cx - flip * R * 1.3, cy - R * 0.05),
                                      (cx - flip * R * 1.45, cy + R * 0.05)]), stroke=dk, width=R * 0.07, cap="round"))
    doc.add("Pig", Shape(rounded_rect(cx - R * 0.3, cy - R * 0.84, R * 0.6, R * 0.08, R * 0.04), fill=shade(dk, -0.25)))
    _coin(doc, cx, cy - R * 1.28, R * 0.24, face, edge, "rings", 1.0)
    for k in range(2):                                          # more coins on the way down
        _coin(doc, cx + flip * R * (0.35 + k * 0.4), cy - R * (1.75 + k * 0.35), R * 0.17, face, edge, "rings", 1.0)
    r = R * 0.24                                                # coin stacks growing beside the pig
    for k, n in enumerate(rng.choice([(3, 5, 8), (2, 4, 7), (4, 6, 9)])):
        sx = cx + flip * R * (1.75 + k * 0.62)
        for j in range(n):
            yy = floor - r * 0.2 - j * r * 0.3
            doc.add("Coins", Shape(ellipse(sx, yy, r, r * 0.32), fill=edge))
            doc.add("Coins", Shape(ellipse(sx, yy - r * 0.08, r, r * 0.32), fill=face))
    return doc, _info("piggy_bank", "Piggy Bank Savings with Growing Coin Stacks", ["piggy bank", "gold coin", "coin stack", "savings", "money box",
                                                                                    "growth chart"],
                      ["saving money", "finance", "investment", "budget", "banking", "economy", "deposit", "wealth", "growth"], [pink, face], bg)


def gold_bars(rng, W, H, pal):
    bg = _dark_bg(pal) if rng.random() < 0.6 else pal.bg
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    gold, dk = "#E8B931", "#B8860B"
    bw = min(pw, ph) * rng.uniform(0.16, 0.2)
    rows = rng.choice([[4, 3, 2, 1], [3, 2, 1], [5, 4, 3, 2, 1]])
    base_y = ay0 + ph * 0.78
    cx0 = ax0 + pw * 0.5
    d = bw * 0.35
    for ri, nb in enumerate(rows):
        for k in range(nb):
            x = cx0 + (k - nb / 2) * bw * 1.02
            y = base_y - ri * bw * 0.36
            top = [(x + bw * 0.1, y - bw * 0.3), (x + bw * 0.9, y - bw * 0.3), (x + bw * 0.9 + d * 0.3, y - bw * 0.3 - d * 0.35),
                   (x + bw * 0.1 + d * 0.3, y - bw * 0.3 - d * 0.35)]
            front = [(x, y), (x + bw, y), (x + bw * 0.9, y - bw * 0.3), (x + bw * 0.1, y - bw * 0.3)]
            side = [(x + bw, y), (x + bw + d * 0.3, y - d * 0.35), (x + bw * 0.9 + d * 0.3, y - bw * 0.3 - d * 0.35), (x + bw * 0.9, y - bw * 0.3)]
            doc.add("Gold", Shape(polygon(side), fill=dk))
            doc.add("Gold", Shape(polygon(front), fill=gold))
            doc.add("Gold", Shape(polygon(top), fill=mix(gold, "#FFFFFF", 0.35)))
            doc.add("Gold", Shape(rounded_rect(x + bw * 0.3, y - bw * 0.2, bw * 0.4, bw * 0.1, bw * 0.03), fill=shade(gold, -0.12)))
    face, edge = COIN_COLS[0]
    placed = []
    for k in range(200):                 # 3-6 coins, never touching each other
        if len(placed) >= 6 or (len(placed) >= 3 and k > 60):
            break
        r = bw * rng.uniform(0.22, 0.32)
        x = ax0 + pw * rng.choice([rng.uniform(0.08, 0.25), rng.uniform(0.75, 0.92)])
        y = base_y - rng.uniform(0, ph * 0.5)
        if all(math.hypot(x - a, y - b) > (r + rr) * 1.15 for a, b, rr, _ in placed):
            placed.append((x, y, r, rng.choice([1.0, 0.5])))
    for x, y, r, tilt in sorted(placed, key=lambda p: p[1]):
        _coin(doc, x, y, r, face, edge, "rings", tilt)
    doc.add("Ground", Shape(ellipse(cx0, base_y + bw * 0.05, pw * 0.4, bw * 0.12), fill=mix(bg, "#000000", 0.2)))
    doc.layers.sort(key=lambda l: 0 if l[0] == "Ground" else 1)
    return doc, _info("gold_bars", "Gold Bars and Coins", ["gold bars", "gold bullion", "gold coins", "ingots", "treasure"],
                      ["investment", "wealth", "finance", "precious metal", "savings", "reserve", "economy", "rich"], [gold, edge], bg)


def finance_report(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.2)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    h = ph * 0.82
    w = h * 0.74
    x, y = ax0 + pw * 0.42 - w / 2, ay0 + ph * 0.1
    doc.add("Shadow", Shape(rounded_rect(x + w * 0.04, y + w * 0.05, w, h, w * 0.04), fill=mix(bg, "#000000", 0.15)))
    doc.add("Board", Shape(rounded_rect(x, y, w, h, w * 0.04), fill=rng.choice(["#8D6E63", "#5D6D7E", "#455A64"])))
    m = w * 0.06
    doc.add("Paper", Shape(rect(x + m, y + m * 1.6, w - 2 * m, h - m * 2.4), fill="#FFFFFF"))
    doc.add("Board", Shape(rounded_rect(x + w * 0.3, y - m * 0.3, w * 0.4, m * 1.6, m * 0.4), fill="#B0BEC5"))
    px, py, pww = x + m * 2, y + m * 3, w - 4 * m
    doc.add("Paper", Shape(rounded_rect(px, py, pww * 0.55, m * 0.45, m * 0.2), fill="#37474F"))
    for k in range(2):
        doc.add("Paper", Shape(rounded_rect(px, py + m * (1.0 + k * 0.6), pww * (0.9 - 0.2 * k), m * 0.25, m * 0.12), fill="#CFD8DC"))
    # bar chart
    by = py + m * 7
    nb = 6
    for k in range(nb):
        bh = m * rng.uniform(1.2, 4.5) * (0.6 + 0.4 * k / nb)
        doc.add("Paper", Shape(rect(px + k * pww / nb, by - bh, pww / nb * 0.6, bh), fill=[c1, c2][k % 2]))
    doc.add("Paper", Shape(polygon([(px, by), (px + pww, by)], closed=False), stroke="#90A4AE", width=m * 0.06))
    # donut
    dcx, dcy, R = px + pww * 0.25, by + m * 3.4, m * 1.9
    a = -math.pi / 2
    for k, f in enumerate((0.45, 0.3, 0.25)):
        pts = [(dcx + R * math.cos(a + f * math.tau * t / 20), dcy + R * math.sin(a + f * math.tau * t / 20)) for t in range(21)]
        doc.add("Paper", Shape(polygon(pts, closed=False), stroke=[c1, c2, "#B0BEC5"][k], width=R * 0.42, cap="butt"))
        a += f * math.tau
    for k in range(4):
        doc.add("Paper", Shape(rounded_rect(px + pww * 0.55, by + m * (1.8 + k * 0.8), pww * 0.4, m * 0.25, m * 0.12), fill="#CFD8DC"))
    # calculator and magnifier
    cw, chh = w * 0.42, w * 0.6
    kx, ky = x + w * 0.82, y + h - chh * 0.85
    doc.add("Calc", Shape(rounded_rect(kx, ky, cw, chh, cw * 0.08), fill="#37474F"))
    doc.add("Calc", Shape(rounded_rect(kx + cw * 0.1, ky + cw * 0.1, cw * 0.8, chh * 0.2, cw * 0.04), fill="#A5D6A7"))
    for r_ in range(4):
        for c_ in range(4):
            col = c2 if (c_ == 3) else "#ECEFF1"
            doc.add("Calc", Shape(rounded_rect(kx + cw * (0.1 + c_ * 0.2), ky + chh * (0.36 + r_ * 0.15), cw * 0.16, chh * 0.11, cw * 0.03), fill=col))
    gx, gy, gr = x - w * 0.05, y + h * 0.7, w * 0.2
    doc.add("Lens", Shape(polygon([(gx + gr * 0.7, gy + gr * 0.7), (gx + gr * 1.6, gy + gr * 1.6)], closed=False), stroke="#37474F", width=gr * 0.28))
    doc.add("Lens", Shape(circle(gx, gy, gr), fill=mix("#B3E5FC", "#FFFFFF", 0.4), stroke="#37474F", width=gr * 0.16))
    return doc, _info("finance_report", "Financial Report with Charts", ["financial report", "clipboard", "bar chart", "pie chart", "calculator", "magnifying glass"],
                      ["accounting", "audit", "business analysis", "tax", "budget", "statistics", "finance", "planning"], [c1, c2], bg)


def bank_building(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.3)
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    pw, ph = ax1 - ax0, ay1 - ay0
    s = min(pw, ph) * 0.07
    stone, dk = rng.choice([("#ECEFF1", "#B0BEC5"), ("#F3EBDD", "#C8B79A"), ("#E9E4DA", "#A89F91"), ("#DDE6EE", "#8FA3B8"),
                            ("#F1E3D3", "#C9A27E")])
    raw = lambda u, v, z: ((u - v) * 0.87, (u + v) * 0.5 - z)
    pts = [raw(u, v, z) for u in (-2, 8) for v in (-2, 6) for z in (0, 7.6)]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    s = min(pw / (max(xs) - min(xs)), ph / (max(ys) - min(ys))) * 0.8      # leave a margin all round
    cx = ax0 + pw * 0.5 - (max(xs) + min(xs)) * 0.5 * s
    cy = ay0 + ph * 0.5 - (max(ys) + min(ys)) * 0.5 * s
    iso = lambda u, v, z: (cx + (u - v) * s * 0.87, cy + (u + v) * s * 0.5 - z * s)

    def box(u0, v0, z0, du, dv, dz, top, left, right):
        P = lambda u, v, z: iso(u0 + u, v0 + v, z0 + z)
        doc.add("Bank", Shape(polygon([P(0, dv, 0), P(du, dv, 0), P(du, dv, dz), P(0, dv, dz)]), fill=left))
        doc.add("Bank", Shape(polygon([P(du, 0, 0), P(du, dv, 0), P(du, dv, dz), P(du, 0, dz)]), fill=right))
        doc.add("Bank", Shape(polygon([P(0, 0, dz), P(du, 0, dz), P(du, dv, dz), P(0, dv, dz)]), fill=top))
    doc.add("Ground", Shape(polygon([iso(-2, -2, 0), iso(8, -2, 0), iso(8, 6, 0), iso(-2, 6, 0)]), fill=mix(c1, bg, 0.75)))
    box(-1, -1, 0, 8, 6, 0.4, stone, dk, shade(dk, -0.1))
    box(-0.5, -0.5, 0.4, 7, 5, 0.4, stone, dk, shade(dk, -0.1))
    box(0, 0, 0.8, 6.5, 3.4, 4.2, mix(stone, dk, 0.2), mix(stone, dk, 0.5), dk)       # hall behind the columns
    for k in range(6):          # columns in front of the hall
        box(0.3 + k * 1.1, 3.7, 0.8, 0.5, 0.5, 4.2, stone, mix(stone, dk, 0.4), dk)
    box(-0.5, -0.5, 5.0, 7.5, 5, 0.6, stone, dk, shade(dk, -0.1))
    P = lambda u, v, z: iso(u, v, z)
    # gable roof: both slopes (ridge runs front to back), then the pediment on the column side
    doc.add("Bank", Shape(polygon([P(-0.5, 4.5, 5.6), P(-0.5, -0.5, 5.6), P(3.25, -0.5, 7.6), P(3.25, 4.5, 7.6)]), fill=c1))
    doc.add("Bank", Shape(polygon([P(7.0, 4.5, 5.6), P(7.0, -0.5, 5.6), P(3.25, -0.5, 7.6), P(3.25, 4.5, 7.6)]), fill=shade(c1, -0.3)))
    doc.add("Bank", Shape(polygon([P(-0.5, 4.5, 5.6), P(7.0, 4.5, 5.6), P(3.25, 4.5, 7.6)]), fill=mix(stone, dk, 0.35)))
    doc.add("Bank", Shape(polygon([P(0.4, 4.5, 5.85), P(6.1, 4.5, 5.85), P(3.25, 4.5, 7.15)]), fill=mix(stone, dk, 0.7)))
    face, edge = COIN_COLS[0]
    fx, fy = P(3.25, 4.5, 6.3)  # coin emblem in the pediment
    doc.add("Bank", Shape(circle(fx, fy, s * 0.45), fill=face, stroke=edge, width=s * 0.08))
    for k in range(rng.randint(3, 5)):
        x, y = iso(*(rng.choice([(rng.uniform(-1.4, 7.4), 5.5), (7.6, rng.uniform(-1.4, 5.4))])), 0)   # only in front of the building
        for j in range(rng.randint(2, 6)):
            doc.add("Coins", Shape(ellipse(x, y - j * s * 0.18, s * 0.55, s * 0.2), fill=edge))
            doc.add("Coins", Shape(ellipse(x, y - j * s * 0.18 - s * 0.06, s * 0.55, s * 0.2), fill=face))
    return doc, _info("bank_building", "Isometric Bank Building", ["bank building", "isometric bank", "columns", "gold coins", "finance institution"],
                      ["banking", "finance", "investment", "deposit", "loan", "economy", "credit", "savings"], [c1, face], bg)


STYLES = {
    "phone_wallet": "Phone banking / wallet app",
    "credit_cards": "Credit cards",
    "piggy_bank": "Piggy bank and coins",
    "gold_bars": "Gold bars",
    "finance_report": "Financial report on a clipboard",
    "bank_building": "Isometric bank building",
}
GENERATORS = {"phone_wallet": phone_wallet, "credit_cards": credit_cards, "piggy_bank": piggy_bank, "gold_bars": gold_bars,
              "finance_report": finance_report, "bank_building": bank_building}
