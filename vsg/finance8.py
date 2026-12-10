"""More finance: an investment portfolio overview (allocation donut, holdings list, performance line and KPI tiles)
and contactless payment (a card tapped on a payment terminal, or a phone, with signal arcs and coins)."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, polygon, smooth_open, smooth_area, arc, shade, mix, luminance, contrast
from .finance import _info, _walk, _bright, _dark_bg


def _theme(rng, pal):
    dark = rng.random() < 0.5
    bg = _dark_bg(pal) if dark else mix(pal.bg, "#FFFFFF", 0.7) if luminance(pal.bg) > 0.5 else "#F4F6FA"
    card = shade(bg, 0.07) if dark else "#FFFFFF"
    ink = "#E8ECF3" if dark else "#1F2937"
    faint = mix(ink, card, 0.82)
    cols = sorted(pal.colors, key=lambda c: -contrast(c, card))
    while len(cols) < 5:
        cols.append(shade(cols[len(cols) % max(1, len(cols))] if cols else "#4F86F7", 0.25 if len(cols) % 2 else -0.2))
    return dark, bg, card, ink, faint, cols


def portfolio(rng, W, H, pal):
    dark, bg, card, ink, faint, cols = _theme(rng, pal)
    doc = Doc(W, H, bg)
    s = min(W, H)
    m = s * 0.05
    g = s * 0.025
    add = lambda sh, layer="Dashboard": doc.add(layer, sh)      # noqa: E731
    r = s * 0.02
    # KPI tiles along the top
    kh = H * 0.16
    nk = 4 if W > H else 2
    kw = (W - 2 * m - (nk - 1) * g) / nk
    for i in range(nk):
        x = m + i * (kw + g)
        add(Shape(rounded_rect(x, m, kw, kh, r), fill=card))
        add(Shape(rounded_rect(x + kw * 0.08, m + kh * 0.22, kw * 0.35, kh * 0.1, kh * 0.05), fill=faint))
        add(Shape(rounded_rect(x + kw * 0.08, m + kh * 0.48, kw * 0.5, kh * 0.2, kh * 0.08), fill=ink))
        up = rng.random() < 0.75
        c = "#22C55E" if up else "#EF4444"
        add(Shape(rounded_rect(x + kw * 0.66, m + kh * 0.5, kw * 0.24, kh * 0.18, kh * 0.09), fill=mix(c, card, 0.75)))
        tx, ty = x + kw * 0.71, m + kh * 0.59
        add(Shape(polygon([(tx, ty + kh * 0.04 * (1 if up else -1)), (tx + kh * 0.06, ty - kh * 0.04 * (1 if up else -1)), (tx + kh * 0.12, ty + kh * 0.04 * (1 if up else -1))]), fill=c))
    top = m + kh + g
    bh = H - m - top
    # allocation donut card
    dw = (W - 2 * m - g) * 0.36
    add(Shape(rounded_rect(m, top, dw, bh, r), fill=card))
    cx, cy = m + dw / 2, top + bh * 0.4
    R = min(dw, bh) * 0.3
    shares = [rng.uniform(0.6, 1.6) for _ in range(5)]
    tot = sum(shares)
    a = -math.pi / 2
    for i, sh in enumerate(shares):
        b = a + sh / tot * math.tau
        p = arc(cx, cy, R, a + 0.02, b - 0.02)
        add(Shape(p, stroke=cols[i], width=R * 0.34, cap="butt"))
        a = b
    add(Shape(rounded_rect(cx - R * 0.45, cy - R * 0.12, R * 0.9, R * 0.24, R * 0.1), fill=ink))
    for i in range(5):                                # legend with share bars
        y = top + bh * (0.72 + i * 0.05)
        add(Shape(circle(m + dw * 0.12, y, s * 0.006), fill=cols[i]))
        add(Shape(rounded_rect(m + dw * 0.18, y - s * 0.004, dw * 0.3, s * 0.008, s * 0.004), fill=faint))
        add(Shape(rounded_rect(m + dw * 0.62, y - s * 0.004, dw * 0.25 * shares[i] / max(shares), s * 0.008, s * 0.004), fill=cols[i]))
    # performance chart card
    px = m + dw + g
    pw = W - m - px
    ph = bh * 0.58
    add(Shape(rounded_rect(px, top, pw, ph, r), fill=card))
    v = _walk(rng, 40, 0.3)
    lo, hi = min(v), max(v)
    x0, x1, y0, y1 = px + pw * 0.06, px + pw * 0.95, top + ph * 0.22, top + ph * 0.88
    for k in range(4):
        yy = y0 + (y1 - y0) * k / 3
        add(Shape(rect(x0, yy, x1 - x0, s * 0.0015), fill=faint))
    pts = [(x0 + (x1 - x0) * i / 39, y1 - (q - lo) / (hi - lo + 1e-9) * (y1 - y0)) for i, q in enumerate(v)]
    add(Shape(smooth_area(pts, [(x1, y1), (x0, y1)]), fill=mix(cols[0], card, 0.8)))
    add(Shape(smooth_open(pts), stroke=cols[0], width=s * 0.004))
    add(Shape(circle(*pts[-1], s * 0.008), fill=cols[0]))
    for k in range(4):                                # period tabs
        add(Shape(rounded_rect(px + pw * (0.6 + k * 0.09), top + ph * 0.08, pw * 0.07, ph * 0.08, ph * 0.04),
                  fill=cols[0] if k == 2 else faint))
    add(Shape(rounded_rect(px + pw * 0.06, top + ph * 0.08, pw * 0.22, ph * 0.08, ph * 0.04), fill=ink))
    # holdings list
    hy = top + ph + g
    hh = bh - ph - g
    add(Shape(rounded_rect(px, hy, pw, hh, r), fill=card))
    rows = 4
    for i in range(rows):
        y = hy + hh * (0.18 + i * 0.2)
        add(Shape(circle(px + pw * 0.05, y, hh * 0.06), fill=cols[i % 5]))
        add(Shape(rounded_rect(px + pw * 0.09, y - hh * 0.03, pw * 0.15, hh * 0.06, hh * 0.03), fill=ink))
        vv = _walk(rng, 12, rng.choice([0.3, -0.2]))
        l2, h2 = min(vv), max(vv)
        c = "#22C55E" if vv[-1] > vv[0] else "#EF4444"
        add(Shape(polygon([(px + pw * (0.4 + 0.2 * k / 11), y + hh * 0.05 - (q - l2) / (h2 - l2 + 1e-9) * hh * 0.1) for k, q in enumerate(vv)], closed=False),
                  stroke=c, width=s * 0.0025))
        add(Shape(rounded_rect(px + pw * 0.7, y - hh * 0.03, pw * 0.1, hh * 0.06, hh * 0.03), fill=faint))
        add(Shape(rounded_rect(px + pw * 0.84, y - hh * 0.04, pw * 0.1, hh * 0.08, hh * 0.04), fill=mix(c, card, 0.75)))
    return doc, _info("portfolio", "Investment Portfolio Dashboard", ["investment portfolio", "asset allocation", "donut chart", "performance chart",
                      "holdings"], ["investing", "wealth management", "stocks", "finance app", "fintech", "dashboard", "ui design", "savings"],
                      cols[:2], bg, tech=True)


def payment(rng, W, H, pal):
    dark, bg, card, ink, faint, cols = _theme(rng, pal)
    doc = Doc(W, H, bg)
    s = min(W, H)
    add = lambda sh: doc.add("Payment", sh)                     # noqa: E731
    cx, cy = W * 0.5, H * 0.55
    # payment terminal
    tw, th = s * 0.34, s * 0.6
    tx, ty = cx - tw * 0.1, cy - th * 0.4
    body = rng.choice(["#2B2F3A", "#1F2937", "#E5E7EB", "#374151"])
    add(Shape(rounded_rect(tx + s * 0.015, ty + s * 0.02, tw, th, s * 0.05), fill=mix(bg, "#000000", 0.25)))
    add(Shape(rounded_rect(tx, ty, tw, th, s * 0.05), fill=body))
    sx, sy, sw, sh_ = tx + tw * 0.1, ty + th * 0.07, tw * 0.8, th * 0.33
    add(Shape(rounded_rect(sx, sy, sw, sh_, s * 0.015), fill=mix(cols[0], "#FFFFFF", 0.75)))
    add(Shape(circle(sx + sw / 2, sy + sh_ * 0.42, sh_ * 0.2), fill="#22C55E"))
    add(Shape(polygon([(sx + sw / 2 - sh_ * 0.09, sy + sh_ * 0.42), (sx + sw / 2 - sh_ * 0.02, sy + sh_ * 0.5), (sx + sw / 2 + sh_ * 0.1, sy + sh_ * 0.33)], closed=False),
              stroke="#FFFFFF", width=sh_ * 0.05))
    add(Shape(rounded_rect(sx + sw * 0.25, sy + sh_ * 0.75, sw * 0.5, sh_ * 0.08, sh_ * 0.04), fill=shade(cols[0], -0.2)))
    keyc = shade(body, 0.25) if luminance(body) < 0.4 else shade(body, -0.15)
    for j in range(4):
        for i in range(3):
            kx, ky = tx + tw * (0.16 + i * 0.26), ty + th * (0.48 + j * 0.11)
            add(Shape(rounded_rect(kx, ky, tw * 0.2, th * 0.08, th * 0.02), fill=keyc if not (j == 3 and i != 1) else (["#EF4444", "", "#22C55E"][i])))
    # card or phone tapping
    use_phone = rng.random() < 0.4
    ang = -0.35
    ca, sa = math.cos(ang), math.sin(ang)
    hx, hy = tx - s * 0.12, ty + th * 0.15
    T = lambda u, v: (hx + u * ca - v * sa, hy + u * sa + v * ca)      # noqa: E731
    if use_phone:
        pw, ph = s * 0.2, s * 0.4
        add(Shape(polygon([T(-pw / 2, -ph / 2), T(pw / 2, -ph / 2), T(pw / 2, ph / 2), T(-pw / 2, ph / 2)]), fill="#111827"))
        add(Shape(polygon([T(-pw * 0.42, -ph * 0.44), T(pw * 0.42, -ph * 0.44), T(pw * 0.42, ph * 0.44), T(-pw * 0.42, ph * 0.44)]), fill=cols[0]))
        add(Shape(polygon([T(-pw * 0.32, -ph * 0.1), T(pw * 0.32, -ph * 0.1), T(pw * 0.32, ph * 0.1), T(-pw * 0.32, ph * 0.1)]), fill=mix(cols[1], "#FFFFFF", 0.2)))
        what = "Smartphone"
    else:
        cw, chh = s * 0.36, s * 0.23
        add(Shape(polygon([T(-cw / 2 + s * 0.01, -chh / 2 + s * 0.015), T(cw / 2 + s * 0.01, -chh / 2 + s * 0.015), T(cw / 2 + s * 0.01, chh / 2 + s * 0.015),
                           T(-cw / 2 + s * 0.01, chh / 2 + s * 0.015)]), fill=mix(bg, "#000000", 0.25)))
        add(Shape(polygon([T(-cw / 2, -chh / 2), T(cw / 2, -chh / 2), T(cw / 2, chh / 2), T(-cw / 2, chh / 2)]), fill=cols[0]))
        add(Shape(polygon([T(-cw / 2, -chh * 0.2), T(cw / 2, chh * 0.25), T(cw / 2, chh / 2), T(-cw / 2, chh / 2)]), fill=shade(cols[0], -0.15)))
        add(Shape(polygon([T(-cw * 0.38, -chh * 0.18), T(-cw * 0.2, -chh * 0.18), T(-cw * 0.2, chh * 0.05), T(-cw * 0.38, chh * 0.05)]), fill="#E8C766"))
        for k in range(4):
            add(Shape(polygon([T(-cw * 0.38 + k * cw * 0.17, chh * 0.25), T(-cw * 0.26 + k * cw * 0.17, chh * 0.25), T(-cw * 0.26 + k * cw * 0.17, chh * 0.31),
                               T(-cw * 0.38 + k * cw * 0.17, chh * 0.31)]), fill=mix("#FFFFFF", cols[0], 0.3)))
        what = "Credit Card"
    # contactless arcs between them
    ax, ay = tx + tw * 0.02, ty + th * 0.22
    for k in range(3):
        r = s * (0.04 + k * 0.035)
        add(Shape(arc(ax - s * 0.02, ay, r, -0.7, 0.7), stroke=mix(cols[1], bg, 0.2 + k * 0.2), width=s * 0.012, cap="round"))
    for _ in range(rng.randint(3, 6)):              # coins around
        x, y, r = rng.uniform(0.08, 0.92) * W, rng.uniform(0.15, 0.9) * H, s * rng.uniform(0.025, 0.04)
        if tx - s * 0.35 < x < tx + tw + s * 0.05 and ty - s * 0.05 < y < ty + th + s * 0.05:
            continue
        add(Shape(circle(x, y, r), fill="#D4A017"))
        add(Shape(circle(x - r * 0.08, y - r * 0.08, r * 0.82), fill="#F2C94C"))
        add(Shape(circle(x - r * 0.08, y - r * 0.08, r * 0.6), stroke="#D4A017", width=r * 0.08))
    return doc, _info("payment", f"Contactless Payment with {what} and Terminal", ["contactless payment", what.lower(), "payment terminal", "nfc", "pos terminal"],
                      ["payment", "shopping", "fintech", "banking", "cashless", "transaction", "retail", "technology"], cols[:2], bg, tech=True)


STYLES = {"portfolio": "Investment portfolio dashboard", "payment": "Contactless payment (card or phone)"}
GENERATORS = {"portfolio": portfolio, "payment": payment}
