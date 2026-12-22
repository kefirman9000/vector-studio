"""Psychedelic 70s style, finance and tech editions: bold outlined groovy icons (rising chart arrows, coins, winged
money, piggy banks, candlesticks; retro computers, cursors, chips, wifi, phones, robots, rockets, planets) on wavy
stripes, sunbursts or rippling rings. Also small groovy extras (hearts, stars, mini rainbows, smileys) for the
classic psychedelic posters. All generic: no brands, logos or real currencies' coins."""
import math

from .core import (Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, arc,
                   star, shade, mix)
from .art3 import _PSY, _sparkle4, _flower, _cloud

INK = "#1B1530"


def _psy_cols(rng):
    cols = rng.choice([_PSY, ["#F7A8C4", "#FFE29A", "#A8E6CF", "#9AD0F5", "#FFB38A", "#C3A6FF", "#FFFFFF", "#D4F0A0"],
                       ["#E07A2F", "#F2C14E", "#8A9A3B", "#C8553D", "#6B3E26", "#F4E1C1", "#FFFFFF", "#D98E73"],
                       ["#FF4F79", "#FFB0CC", "#7B2CBF", "#3A86FF", "#FFBE0B", "#FB5607", "#FFFFFF", "#06D6A0"],
                       ["#00C49A", "#F8E16C", "#FFC2B4", "#FB8F67", "#156064", "#FFFFFF", "#9B5DE5", "#F15BB5"]])[:]
    rng.shuffle(cols)
    return cols


def _o(doc, layer, path, fill, lw):
    doc.add(layer, Shape(path, fill=fill, stroke=INK, width=lw))


def _thick(doc, layer, path, col, w, lw):
    """A thick outlined stroke: an ink stroke with the colour stroke on top."""
    doc.add(layer, Shape(path, stroke=INK, width=w + lw * 2, cap="round", join="round"))
    doc.add(layer, Shape(path, stroke=col, width=w, cap="round", join="round"))


def _text(doc, layer, txt, x, y, cap, col):
    from . import fonts
    sh, w, _, _ = fonts.text("montserrat_bold", txt, x, y, cap, None, col, keep_case=True)
    for g in sh:
        doc.add(layer, g)


# ------------------------------------------------------------------------------ small groovy extras
def heart(doc, x, y, r, col, lw, layer="Extras"):
    pts = [(0.0589 * 16 * math.sin(q) ** 3, 0.03 - 0.0589 * (13 * math.cos(q) - 5 * math.cos(2 * q) - 2 * math.cos(3 * q) - math.cos(4 * q))) for q in (math.tau * i / 60 for i in range(60))]
    _o(doc, layer, smooth_closed([(x + px * r, y + py * r) for px, py in pts]), col, lw)


def mini_rainbow(doc, x, y, r, cols, lw, layer="Extras"):
    for k in range(4):
        rr = r * (1 - 0.2 * k)
        p = Path()
        p.M(x - rr, y)
        arc(x, y, rr, math.pi, 2 * math.pi, path=p, move=False)
        p.Z()
        _o(doc, layer, p, cols[k % len(cols)], lw)
    p = Path()
    p.M(x - r * 0.2, y)
    arc(x, y, r * 0.2, math.pi, 2 * math.pi, path=p, move=False)
    p.Z()
    _o(doc, layer, p, "#FFFFFF", lw)


def smiley(doc, x, y, r, col, lw, layer="Extras"):
    _o(doc, layer, circle(x, y, r), col, lw)
    for ex in (-0.3, 0.3):
        doc.add(layer, Shape(ellipse(x + ex * r, y - r * 0.22, r * 0.09, r * 0.16), fill=INK))
    p = Path()
    p.M(x - r * 0.5, y + r * 0.1)
    p.C(x - r * 0.35, y + r * 0.6, x + r * 0.35, y + r * 0.6, x + r * 0.5, y + r * 0.1)
    doc.add(layer, Shape(p, stroke=INK, width=r * 0.09, cap="round"))


def groovy_star(doc, x, y, r, col, lw, layer="Extras"):
    _o(doc, layer, star(x, y, r, r * 0.48, 5), col, lw)


def sprinkle(doc, rng, W, H, cols, lw, avoid, n, kinds=("heart", "star", "rainbow", "smiley")):
    """Drop n small groovy extras into free spots (not over the circles in `avoid`)."""
    s = min(W, H)
    placed = list(avoid)
    tries = 0
    while n > 0 and tries < 400:
        tries += 1
        r = s * rng.uniform(0.04, 0.065)
        x, y = rng.uniform(0.06, 0.94) * W, rng.uniform(0.06, 0.94) * H
        if any(math.hypot(x - ax, y - ay) < r + ar for ax, ay, ar in placed):
            continue
        placed.append((x, y, r * 1.3))
        k = rng.choice(kinds)
        col = rng.choice([c for c in cols if c != "#FFFFFF"])
        if k == "heart":
            heart(doc, x, y, r, col, lw)
        elif k == "star":
            groovy_star(doc, x, y, r, col, lw)
        elif k == "rainbow":
            mini_rainbow(doc, x, y + r * 0.4, r * 1.1, rng.sample(cols, 4), lw)
        else:
            smiley(doc, x, y, r, col, lw)
        n -= 1


# ------------------------------------------------------------------------------ finance icons
def chart_arrow(doc, x, y, r, col, lw, rng, layer="Hero"):
    """A zigzag rising chart line ending in a big arrowhead, as a thick outlined band."""
    pts = [(-1.0, 0.7), (-0.55, 0.15), (-0.25, 0.4), (0.15, -0.2), (0.4, 0.0), (0.8, -0.6)]
    pts = [(x + px * r, y + py * r) for px, py in pts]
    w = r * 0.18
    _thick(doc, layer, polygon(pts, closed=False), col, w, lw)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    a = math.atan2(by - ay, bx - ax)
    L, half = r * 0.42, r * 0.28
    tip = (bx + math.cos(a) * L * 0.6, by + math.sin(a) * L * 0.6)
    base = (bx - math.cos(a) * L * 0.4, by - math.sin(a) * L * 0.4)
    head = [tip, (base[0] - math.sin(a) * half, base[1] + math.cos(a) * half), (base[0] + math.sin(a) * half, base[1] - math.cos(a) * half)]
    _o(doc, layer, polygon(head), col, lw)


def coin(doc, x, y, r, col, lw, sym="$", layer="Icons"):
    _o(doc, layer, circle(x, y + r * 0.12, r), shade(col, -0.25), lw)
    _o(doc, layer, circle(x, y, r), col, lw)
    doc.add(layer, Shape(circle(x, y, r * 0.75), stroke=INK, width=lw))
    _text(doc, layer, sym, x, y, r * 0.8, INK)


def coin_stack(doc, x, y, r, col, lw, layer="Icons"):
    """A stack of coins: each one a rounded-bottom drum with its top face, so the stack ends in a curve, not a hard edge."""
    rw, rh, th = r * 0.8, r * 0.22, r * 0.22
    for k in range(5):
        yy = y + r * 0.5 - k * th                               # top face centre of this coin
        side = [(x - rw, yy)] + [(x + math.cos(t) * rw, yy + th + math.sin(t) * rh)
                                 for t in [math.pi - math.pi * i / 16 for i in range(17)]] + [(x + rw, yy)]
        _o(doc, layer, polygon(side), shade(col, -0.2), lw)
        for i in range(1, 6):                                   # ridged edge
            t = math.pi - math.pi * i / 6
            ex = x + math.cos(t) * rw
            doc.add(layer, Shape(polygon([(ex, yy + math.sin(t) * rh * 0.6 + th * 0.2), (ex, yy + th + math.sin(t) * rh * 0.85)], closed=False),
                                 stroke=shade(col, -0.35), width=lw * 0.7))
        _o(doc, layer, ellipse(x, yy, rw, rh), col, lw)
    _text(doc, layer, "$", x, y + r * 0.5 - 4 * th, r * 0.3, INK)


def winged_bill(doc, x, y, r, col, lw, rng, layer="Icons"):
    tilt = rng.uniform(-0.3, 0.3)
    for side in (-1, 1):                                        # feathered wings: three rounded feathers fanning up and out
        for k in range(3):
            ang = -math.pi / 2 + side * (0.55 + 0.35 * k)
            L = r * (1.05 - 0.17 * k)
            bx, by = x + side * r * 0.8, y - r * 0.15
            cx_, cy_ = bx + math.cos(ang) * L * 0.55, by + math.sin(ang) * L * 0.55
            f = ellipse(0, 0, L * 0.55, L * 0.17).rotate(ang, 0, 0).translate(cx_, cy_).rotate(tilt, x, y)
            _o(doc, layer, f, "#FFFFFF", lw)
    body = rounded_rect(x - r * 0.95, y - r * 0.5, r * 1.9, r, r * 0.1).rotate(tilt, x, y)
    _o(doc, layer, body, col, lw)
    _o(doc, layer, ellipse(0, 0, r * 0.32, r * 0.32).translate(x, y), mix(col, "#FFFFFF", 0.45), lw)
    _text(doc, layer, "$", x, y, r * 0.38, INK)


def piggy(doc, x, y, r, col, lw, layer="Hero"):
    for lx in (-0.45, -0.15, 0.2, 0.5):                         # legs
        _o(doc, layer, rounded_rect(x + lx * r - r * 0.1, y + r * 0.35, r * 0.2, r * 0.35, r * 0.06), shade(col, -0.1), lw)
    p = Path()                                                   # curly tail
    p.M(x - r * 0.95, y)
    p.C(x - r * 1.25, y - r * 0.15, x - r * 1.15, y - r * 0.4, x - r * 1.0, y - r * 0.3)
    doc.add(layer, Shape(p, stroke=INK, width=lw * 2.2, cap="round"))
    _o(doc, layer, ellipse(x, y, r, r * 0.72), col, lw)
    _o(doc, layer, polygon([(x + r * 0.3, y - r * 0.55), (x + r * 0.45, y - r * 0.95), (x + r * 0.62, y - r * 0.5)]), shade(col, -0.1), lw)
    _o(doc, layer, ellipse(x + r * 0.98, y + r * 0.05, r * 0.2, r * 0.25), shade(col, -0.12), lw)
    for ny in (-0.06, 0.12):
        doc.add(layer, Shape(circle(x + r * 1.0, y + ny * r, r * 0.04), fill=INK))
    doc.add(layer, Shape(circle(x + r * 0.55, y - r * 0.2, r * 0.07), fill=INK))
    doc.add(layer, Shape(rounded_rect(x - r * 0.2, y - r * 0.66, r * 0.4, r * 0.08, r * 0.04), fill=INK))


def candles(doc, x, y, r, cols, lw, rng, layer="Icons"):
    n = 5
    for k in range(n):
        cx = x - r + (k + 0.5) * 2 * r / n
        h = r * rng.uniform(0.5, 1.1)
        cy = y - k * r * 0.12 + rng.uniform(-0.1, 0.1) * r
        doc.add(layer, Shape(polygon([(cx, cy - h * 0.75), (cx, cy + h * 0.75)], closed=False), stroke=INK, width=lw * 1.4))
        _o(doc, layer, rect(cx - r * 0.13, cy - h / 2, r * 0.26, h), cols[k % 2], lw)


def percent(doc, x, y, r, col, lw, layer="Icons"):
    _thick(doc, layer, polygon([(x - r * 0.55, y + r * 0.7), (x + r * 0.55, y - r * 0.7)], closed=False), col, r * 0.22, lw)
    for (dx, dy) in ((-0.5, -0.45), (0.5, 0.45)):
        _o(doc, layer, circle(x + dx * r, y + dy * r, r * 0.28), col, lw)
        doc.add(layer, Shape(circle(x + dx * r, y + dy * r, r * 0.11), fill=INK))


# ------------------------------------------------------------------------------ tech icons
def computer(doc, x, y, r, col, screen, lw, layer="Hero"):
    _o(doc, layer, polygon([(x - r * 0.3, y + r * 0.85), (x + r * 0.3, y + r * 0.85), (x + r * 0.18, y + r * 0.6), (x - r * 0.18, y + r * 0.6)]),
       shade(col, -0.15), lw)
    _o(doc, layer, rounded_rect(x - r, y - r * 0.8, r * 2, r * 1.45, r * 0.18), col, lw)
    _o(doc, layer, rounded_rect(x - r * 0.8, y - r * 0.62, r * 1.6, r * 1.05, r * 0.12), screen[0], lw)
    for k in range(4):                                          # groovy wavy stripes on the screen
        yy = y - r * 0.4 + k * r * 0.22
        pts = [(x - r * 0.7 + r * 1.4 * i / 12, yy + math.sin(i / 12 * math.tau) * r * 0.05) for i in range(13)]
        doc.add(layer, Shape(smooth_open(pts), stroke=screen[1 + k % (len(screen) - 1)], width=r * 0.08, cap="round"))
    doc.add(layer, Shape(circle(x + r * 0.75, y + r * 0.52, r * 0.05), fill=INK))
    _o(doc, layer, rounded_rect(x - r * 0.85, y + r * 0.88, r * 1.7, r * 0.22, r * 0.06), shade(col, -0.05), lw)
    for k in range(7):
        doc.add(layer, Shape(rect(x - r * 0.75 + k * r * 0.22, y + r * 0.93, r * 0.16, r * 0.05), fill=INK))


def cursor(doc, x, y, r, col, lw, rng, layer="Icons"):
    a = rng.uniform(-0.3, 0.1)
    pts = [(0, -1), (0, 0.45), (0.28, 0.2), (0.48, 0.65), (0.66, 0.57), (0.46, 0.13), (0.82, 0.13)]
    _o(doc, layer, polygon([(x + (px * math.cos(a) - py * math.sin(a)) * r, y + (px * math.sin(a) + py * math.cos(a)) * r) for px, py in pts]), col, lw)


def chip(doc, x, y, r, col, lw, layer="Icons"):
    for k in range(4):
        t = -0.6 + 0.4 * k
        for (dx, dy, w, h) in ((t, -1.0, 0.12, 0.3), (t, 0.7, 0.12, 0.3), (-1.0, t, 0.3, 0.12), (0.7, t, 0.3, 0.12)):
            _o(doc, layer, rect(x + dx * r - (w * r / 2 if dy in (-1.0, 0.7) else 0), y + dy * r - (h * r / 2 if dx in (-1.0, 0.7) else 0),
                                w * r, h * r), "#E8E8E8", lw * 0.8)
    _o(doc, layer, rounded_rect(x - r * 0.75, y - r * 0.75, r * 1.5, r * 1.5, r * 0.15), col, lw)
    _o(doc, layer, rounded_rect(x - r * 0.38, y - r * 0.38, r * 0.76, r * 0.76, r * 0.08), shade(col, -0.25), lw)
    doc.add(layer, Shape(circle(x - r * 0.55, y - r * 0.55, r * 0.06), fill=INK))


def wifi(doc, x, y, r, cols, lw, layer="Icons"):
    for k in range(3):
        rr = r * (0.35 + 0.32 * k)
        p = arc(x, y, rr, -math.pi * 0.78, -math.pi * 0.22)
        _thick(doc, layer, p, cols[k % len(cols)], r * 0.15, lw)
    _o(doc, layer, circle(x, y, r * 0.13), cols[0], lw)


def phone(doc, x, y, r, col, screen, lw, layer="Icons"):
    _o(doc, layer, rounded_rect(x - r * 0.5, y - r * 0.95, r, r * 1.9, r * 0.16), col, lw)
    _o(doc, layer, rounded_rect(x - r * 0.4, y - r * 0.8, r * 0.8, r * 1.5, r * 0.08), screen, lw)
    heart(doc, x, y - r * 0.15, r * 0.25, "#FF4F79", lw, layer=layer)
    _o(doc, layer, rounded_rect(x - r * 0.25, y + r * 0.3, r * 0.5, r * 0.1, r * 0.05), "#FFFFFF", lw * 0.8)


def robot(doc, x, y, r, col, lw, layer="Hero"):
    doc.add(layer, Shape(polygon([(x, y - r * 0.75), (x, y - r * 1.05)], closed=False), stroke=INK, width=lw * 2))
    _o(doc, layer, circle(x, y - r * 1.1, r * 0.1), "#FF4F79", lw)
    for side in (-1, 1):
        _o(doc, layer, rounded_rect(x + side * r * 0.85 - r * 0.1, y - r * 0.25, r * 0.2, r * 0.4, r * 0.08), shade(col, -0.15), lw)
    _o(doc, layer, rounded_rect(x - r * 0.8, y - r * 0.75, r * 1.6, r * 1.3, r * 0.3), col, lw)
    _o(doc, layer, rounded_rect(x - r * 0.62, y - r * 0.55, r * 1.24, r * 0.6, r * 0.2), "#1B1530", lw)
    for ex in (-0.3, 0.3):
        doc.add(layer, Shape(circle(x + ex * r, y - r * 0.25, r * 0.12), fill="#7CF7D4"))
    for k in range(5):
        _o(doc, layer, rect(x - r * 0.4 + k * r * 0.16, y + r * 0.2, r * 0.12, r * 0.18), "#FFFFFF", lw * 0.7)


def rocket(doc, x, y, r, col, lw, rng, layer="Icons"):
    a = rng.uniform(0.3, 0.7)

    def R(px, py):
        return (x + (px * math.cos(a) - py * math.sin(a)) * r, y + (px * math.sin(a) + py * math.cos(a)) * r)
    _o(doc, layer, smooth_closed([R(0, 0.75), R(-0.25, 1.25), R(0, 1.1), R(0.25, 1.25)], 0.3), "#FFB000", lw)     # flame
    for side in (-1, 1):
        _o(doc, layer, polygon([R(side * 0.25, 0.25), R(side * 0.55, 0.85), R(side * 0.25, 0.7)]), "#FF4F79", lw)
    _o(doc, layer, smooth_closed([R(0, -1.0), R(0.32, -0.4), R(0.3, 0.75), R(-0.3, 0.75), R(-0.32, -0.4)], 0.4), col, lw)
    _o(doc, layer, circle(*R(0, -0.2), r * 0.15), "#9AD0F5", lw)


def planet(doc, x, y, r, col, ring, lw, layer="Icons"):
    doc.add(layer, Shape(ellipse(0, 0, r * 1.6, r * 0.42).rotate(-0.35, 0, 0).translate(x, y), stroke=INK, width=r * 0.18 + lw * 2))
    doc.add(layer, Shape(ellipse(0, 0, r * 1.6, r * 0.42).rotate(-0.35, 0, 0).translate(x, y), stroke=ring, width=r * 0.18))
    _o(doc, layer, circle(x, y, r), col, lw)
    p = arc(x, y, r * 0.75, math.pi * 1.05, math.pi * 1.45)
    doc.add(layer, Shape(p, stroke="#FFFFFF", width=r * 0.1, cap="round"))
    front = Path()                                              # the ring passing in front of the planet
    pts = [(math.cos(t) * r * 1.6, math.sin(t) * r * 0.42) for t in [math.pi * (0.05 + 0.9 * k / 16) for k in range(17)]]
    ca, sa = math.cos(-0.35), math.sin(-0.35)
    pts = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]
    doc.add(layer, Shape(smooth_open(pts), stroke=INK, width=r * 0.18 + lw * 2))
    doc.add(layer, Shape(smooth_open(pts), stroke=ring, width=r * 0.18))


# ------------------------------------------------------------------------------ backgrounds
def _bg(doc, rng, W, H, cols, lw, mode, hx, hy):
    s = min(W, H)
    if mode == "waves":
        n = rng.randint(10, 14)
        amp, fr, ph = H * rng.uniform(0.03, 0.05), rng.uniform(0.8, 1.5), rng.uniform(0, 6)
        for i in range(n + 1):
            y0 = -H * 0.1 + i * H * 1.2 / n
            top = [(x, y0 + amp * math.sin(fr * x / W * math.tau + ph + i * 0.25)) for x in [W * k / 60 for k in range(-1, 62)]]
            bot = [(x, y0 + H * 1.2 / n + 2 + amp * math.sin(fr * x / W * math.tau + ph + (i + 1) * 0.25)) for x in [W * k / 60 for k in range(-1, 62)]]
            doc.add("Bands", Shape(polygon(top + bot[::-1]), fill=cols[i % len(cols)], stroke=INK, width=lw))
    elif mode == "rays":
        n = 22
        R = max(W, H) * 1.6
        for k in range(n):
            a0, a1 = math.tau * k / n, math.tau * (k + 1) / n
            doc.add("Bands", Shape(polygon([(hx, hy), (hx + math.cos(a0) * R, hy + math.sin(a0) * R), (hx + math.cos(a1) * R, hy + math.sin(a1) * R)]),
                                   fill=[cols[1], cols[3]][k % 2], stroke=INK, width=lw))
    else:                                                        # rings rippling out from the hero
        for k in range(14, 0, -1):
            rr = s * 0.14 * k
            doc.add("Bands", Shape(ellipse(hx, hy, rr * (W / H) ** 0.3, rr), fill=cols[k % len(cols)], stroke=INK, width=lw))


def _slots(W, H):
    if W > H:
        return [(0.13, 0.28), (0.13, 0.74), (0.87, 0.27), (0.87, 0.74), (0.31, 0.17), (0.69, 0.85), (0.31, 0.84), (0.69, 0.16)]
    return [(0.2, 0.15), (0.8, 0.17), (0.15, 0.5), (0.85, 0.52), (0.22, 0.85), (0.78, 0.86), (0.5, 0.1), (0.5, 0.91)]


def _scene(rng, W, H, pal, theme):
    s = min(W, H)
    lw = s * 0.004
    cols = _psy_cols(rng)
    bright = [c for c in cols if c != "#FFFFFF"]
    doc = Doc(W, H, cols[0])
    hx, hy = W * 0.5, H * 0.5
    mode = rng.choice(["waves", "rays", "rings"])
    _bg(doc, rng, W, H, cols, lw, mode, hx, hy)
    hr = s * rng.uniform(0.2, 0.24)
    if mode != "waves":                                          # a white halo disc behind the hero so it reads
        doc.add("Halo", Shape(circle(hx, hy, hr * 1.45), fill=mix(cols[2], "#FFFFFF", 0.5), stroke=INK, width=lw))
    if theme not in ("finance", "tech"):
        from . import art6
        label, heroes, icon_set, motifs_t, tags_t = art6.THEMES[theme]
        hero = rng.choice(heroes)
        art6.draw(hero, doc, hx, hy, hr * 1.3, rng, bright, lw * 1.3, layer="Hero")
        icons = icon_set[:]
    elif theme == "finance":
        hero = rng.choice(["arrow", "piggy", "bill", "coins"])
        if hero == "arrow":
            chart_arrow(doc, hx, hy, hr * 1.05, rng.choice(bright), lw * 1.3, rng)
        elif hero == "piggy":
            piggy(doc, hx - hr * 0.1, hy, hr * 0.9, rng.choice(["#FF9EC4", "#F7A8C4", "#FFB38A"]), lw * 1.3)
        elif hero == "bill":
            winged_bill(doc, hx, hy, hr * 0.9, "#7ED957", lw * 1.3, rng, layer="Hero")
        else:
            coin_stack(doc, hx, hy + hr * 0.1, hr * 0.85, "#FFD23F", lw * 1.3, layer="Hero")
            coin(doc, hx + hr * 0.75, hy - hr * 0.55, hr * 0.38, "#FFD23F", lw, layer="Hero")
        icons = ["coin", "coin", "bill", "candles", "percent", "arrow_small", "stack", "piggy_small"]
    else:
        hero = rng.choice(["computer", "robot", "computer"])
        if hero == "computer":
            computer(doc, hx, hy, hr, rng.choice(["#F4E1C1", "#E8E8E8", "#FFE29A"]), rng.sample(bright, 4), lw * 1.3)
        else:
            robot(doc, hx, hy + hr * 0.1, hr, rng.choice(["#9AD0F5", "#C3A6FF", "#A8E6CF"]), lw * 1.3)
        icons = ["cursor", "chip", "wifi", "phone", "rocket", "planet", "cursor", "chip"]
    rng.shuffle(icons)
    slots = _slots(W, H)
    rng.shuffle(slots)
    n = rng.randint(5, 7)
    used = []
    for kind, (sx, sy) in zip(icons[:n], slots):
        x, y = W * sx + rng.uniform(-0.03, 0.03) * W, H * sy + rng.uniform(-0.03, 0.03) * H
        r = s * rng.uniform(0.095, 0.12)
        col = rng.choice(bright)
        used.append((x, y, r * 1.6))
        if theme not in ("finance", "tech"):
            art6.draw(kind, doc, x, y, r, rng, bright, lw)
        elif kind == "coin":
            coin(doc, x, y, r * 0.8, rng.choice(["#FFD23F", "#F2C14E"]), lw, sym=rng.choice(["$", "$", "%"]))
        elif kind == "bill":
            winged_bill(doc, x, y, r * 0.8, "#7ED957", lw, rng)
        elif kind == "candles":
            candles(doc, x, y, r, rng.sample(bright, 2), lw, rng)
        elif kind == "percent":
            percent(doc, x, y, r * 0.8, col, lw)
        elif kind == "arrow_small":
            chart_arrow(doc, x, y, r * 0.9, col, lw, rng, layer="Icons")
        elif kind == "stack":
            coin_stack(doc, x, y, r * 0.75, "#FFD23F", lw)
        elif kind == "piggy_small":
            piggy(doc, x, y, r * 0.7, "#FF9EC4", lw, layer="Icons")
        elif kind == "cursor":
            cursor(doc, x, y, r * 0.9, col, lw, rng)
        elif kind == "chip":
            chip(doc, x, y, r * 0.8, col, lw)
        elif kind == "wifi":
            wifi(doc, x, y + r * 0.35, r, rng.sample(bright, 3), lw)
        elif kind == "phone":
            phone(doc, x, y, r, col, "#FFFFFF", lw)
        elif kind == "rocket":
            rocket(doc, x, y, r * 0.9, "#FFFFFF", lw, rng)
        else:
            planet(doc, x, y, r * 0.6, col, rng.choice(bright), lw)
    for (fx, fy) in rng.sample([(0.08, 0.92), (0.92, 0.08), (0.92, 0.94), (0.06, 0.08)], 2):
        _flower(doc, W * fx, H * fy, s * rng.uniform(0.06, 0.08), rng.choice(bright), rng.choice(bright), INK, lw,
                kind=rng.choice(["round", "daisy"]))
        used.append((W * fx, H * fy, s * 0.1))
    free = slots[n:]                                             # the cloud goes in a slot no icon took
    if free:
        cx_, cy_ = free[0]
        _cloud(doc, W * cx_, H * cy_, s * 0.05, INK, lw)
        used.append((W * cx_, H * cy_, s * 0.12))
    sprinkle(doc, rng, W, H, cols, lw, used + [(hx, hy, hr * 1.5)], rng.randint(2, 4))
    for _ in range(rng.randint(8, 12)):
        x, y = rng.uniform(0.04, 0.96) * W, rng.uniform(0.04, 0.96) * H
        doc.add("Sparkles", Shape(_sparkle4(x, y, s * rng.uniform(0.015, 0.03)), fill="#FFFFFF", stroke=INK, width=lw * 0.8))
    if theme not in ("finance", "tech"):
        topic = (label, motifs_t, tags_t)
        hero_name = hero.replace("_", " ").title().replace("Ai ", "AI ")
        title = (f"Psychedelic 70s {label} Illustration with Groovy {hero_name} and {label} Icons on "
                 + {"waves": "Wavy Rainbow Stripes", "rays": "Sunburst Rays", "rings": "Rippling Rainbow Rings"}[mode])
        tags = ["psychedelic", "groovy", "70s", "retro", "trippy", "colorful", "bold outlines", "y2k"] + topic[2]
        motifs = topic[1] + ["flowers", "sparkles", "clouds"]
        return doc, _psy_info(theme, topic[0], title, tags, motifs, bright, cols, W, H)
    topic = {"finance": ("Finance", ["rising chart arrow", "coins", "winged money", "piggy bank", "candlestick chart"],
                         ["finance", "money", "investing", "stock market", "savings", "profit", "growth", "economy", "wealth"]),
             "tech": ("Technology", ["retro computer", "robot", "cursor", "microchip", "wifi", "smartphone", "rocket", "planet"],
                      ["technology", "computer", "internet", "digital", "ai", "startup", "innovation", "gadgets", "online"])}[theme]
    hero_name = {"arrow": "Rising Chart Arrow", "piggy": "Piggy Bank", "bill": "Winged Money", "coins": "Coin Stack",
                 "computer": "Retro Computer", "robot": "Robot"}[hero]
    title = (f"Psychedelic 70s {topic[0]} Illustration with Groovy {hero_name}, "
             + ("Coins and Money Icons" if theme == "finance" else "Tech Icons") + " on "
             + {"waves": "Wavy Rainbow Stripes", "rays": "Sunburst Rays", "rings": "Rippling Rainbow Rings"}[mode])
    tags = ["psychedelic", "groovy", "70s", "retro", "trippy", "colorful", "bold outlines", "y2k"] + topic[2]
    motifs = topic[1] + ["flowers", "sparkles", "clouds"]
    info = _psy_info(theme, topic[0], title, tags, motifs, bright, cols, W, H)
    return doc, info


def _psy_info(theme, label, title, tags, motifs, bright, cols, W, H):
    if H > W:                                                    # poster
        return {"kind": "calendar", "style": "psy_" + theme, "subject": f"Psychedelic {label} Poster", "bg": cols[0],
                "colors": bright[:5], "size_class": "design_elements", "motifs": motifs, "tags": tags,
                "title_parts": (title + ", Groovy Retro Poster",
                                [f"Psychedelic {label} Poster", f"Groovy {label} Art", f"Trippy Retro {label}"],
                                f"Groovy psychedelic 70s style {label.lower()} poster with bold outlined icons."),
                "must": ["psychedelic", label.split()[0].lower(), "groovy"], "generic_key": "poster"}
    from .art3 import _bg_info
    return _bg_info("psy_" + theme, title, motifs, tags, bright[:5], cols[0])


def psy_finance(rng, W, H, pal):
    return _scene(rng, W, H, pal, "finance")


def psy_tech(rng, W, H, pal):
    return _scene(rng, W, H, pal, "tech")


def _make(theme):
    def gen(rng, W, H, pal):
        return _scene(rng, W, H, pal, theme)
    gen.__name__ = "psy_" + theme
    return gen


psy_crypto, psy_gaming, psy_health, psy_food = _make("crypto"), _make("gaming"), _make("health"), _make("food")
psy_shopping, psy_eco, psy_space = _make("shopping"), _make("eco"), _make("space")
psy_music, psy_travel, psy_love = _make("music"), _make("travel"), _make("love")

POSTERS = {"psy_finance": ("Psychedelic finance", psy_finance), "psy_tech": ("Psychedelic tech", psy_tech),
           "psy_crypto": ("Psychedelic crypto", psy_crypto), "psy_gaming": ("Psychedelic gaming", psy_gaming),
           "psy_health": ("Psychedelic health & wellness", psy_health), "psy_food": ("Psychedelic food & coffee", psy_food),
           "psy_shopping": ("Psychedelic shopping & sales", psy_shopping), "psy_eco": ("Psychedelic eco & nature", psy_eco),
           "psy_space": ("Psychedelic space & AI", psy_space), "psy_music": ("Psychedelic music & vinyl", psy_music),
           "psy_travel": ("Psychedelic travel", psy_travel), "psy_love": ("Psychedelic love", psy_love)}
WIDE_TECH = {k: POSTERS[k] for k in ("psy_finance", "psy_tech", "psy_crypto", "psy_space")}
WIDE_RETRO = {k: POSTERS[k] for k in ("psy_gaming", "psy_health", "psy_food", "psy_shopping", "psy_eco", "psy_music", "psy_travel",
                                       "psy_love")}
