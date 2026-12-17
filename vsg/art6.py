"""More icons for the psychedelic styles, all original drawings in the same bold-outline look: crypto, gaming,
health, food & coffee, shopping, eco and space & AI. Generic shapes only: no brands, logos or real coin marks."""
import math

from .core import Path, Shape, rect, rounded_rect, circle, ellipse, polygon, smooth_open, smooth_closed, arc, star, shade, mix
from .art5 import INK, _o, _thick, _text, heart, groovy_star
from .art3 import _sparkle4


def _rot(pts, x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]


# ------------------------------------------------------------------------------ crypto
def cube(doc, x, y, r, col, lw, layer="Icons"):
    t, rt, c, lf = (x, y - r), (x + r * 0.87, y - r * 0.5), (x, y), (x - r * 0.87, y - r * 0.5)
    _o(doc, layer, polygon([lf, c, (x, y + r), (x - r * 0.87, y + r * 0.5)]), shade(col, -0.18), lw)
    _o(doc, layer, polygon([c, rt, (x + r * 0.87, y + r * 0.5), (x, y + r)]), shade(col, -0.32), lw)
    _o(doc, layer, polygon([t, rt, c, lf]), col, lw)
    inner = [(x, y - r * 0.78), (x + r * 0.48, y - r * 0.5), (x, y - r * 0.22), (x - r * 0.48, y - r * 0.5)]   # a smaller face mark on top
    doc.add(layer, Shape(polygon(inner), stroke=INK, width=lw * 0.8))


def chain(doc, x, y, r, col, lw, layer="Icons"):
    for k, dx in enumerate((-0.32, 0.32)):
        link = rounded_rect(-r * 0.55, -r * 0.24, r * 1.1, r * 0.48, r * 0.24).rotate(-0.6, 0, 0).translate(x + dx * r, y - dx * r * 0.7)
        _thick(doc, layer, link, col if k == 0 else shade(col, -0.15), r * 0.14, lw)


def wallet(doc, x, y, r, col, lw, layer="Icons"):
    _o(doc, layer, rounded_rect(x - r * 0.6, y - r * 0.85, r * 0.9, r * 0.6, r * 0.08).rotate(-0.2, x, y - r * 0.5), "#FFFFFF", lw)
    _o(doc, layer, rounded_rect(x - r, y - r * 0.55, r * 2, r * 1.35, r * 0.2), col, lw)
    _o(doc, layer, rounded_rect(x + r * 0.35, y - r * 0.15, r * 0.75, r * 0.55, r * 0.15), shade(col, -0.2), lw)
    _o(doc, layer, circle(x + r * 0.62, y + r * 0.12, r * 0.1), "#FFD23F", lw)


def key(doc, x, y, r, col, lw, layer="Icons"):
    a = -0.6
    _o(doc, layer, polygon(_rot([(-0.15, -0.1), (1.0, -0.1), (1.0, 0.1), (-0.15, 0.1)], x - r * 0.3, y + r * 0.2, a)), col, lw)
    for tx in (0.65, 0.85):
        _o(doc, layer, polygon(_rot([(tx, 0.08), (tx + 0.12, 0.08), (tx + 0.12, 0.32), (tx, 0.32)], x - r * 0.3, y + r * 0.2, a)), col, lw)
    _o(doc, layer, circle(x - r * 0.5, y + r * 0.35, r * 0.42), col, lw)
    _o(doc, layer, circle(x - r * 0.5, y + r * 0.35, r * 0.16), "#FFFFFF", lw)


def hex_coin(doc, x, y, r, col, lw, layer="Icons"):
    _o(doc, layer, circle(x, y + r * 0.12, r), shade(col, -0.25), lw)
    _o(doc, layer, circle(x, y, r), col, lw)
    hexa = [(x + math.cos(math.pi / 6 + k * math.pi / 3) * r * 0.55, y + math.sin(math.pi / 6 + k * math.pi / 3) * r * 0.55) for k in range(6)]
    doc.add(layer, Shape(polygon(hexa), stroke=INK, width=lw * 1.6))
    doc.add(layer, Shape(polygon([(x, y - r * 0.55), (x, y), (x - r * 0.48, y + r * 0.27)], closed=False), stroke=INK, width=lw * 1.2))
    doc.add(layer, Shape(polygon([(x, y), (x + r * 0.48, y + r * 0.27)], closed=False), stroke=INK, width=lw * 1.2))


# ------------------------------------------------------------------------------ gaming
def gamepad(doc, x, y, r, col, lw, accents, layer="Icons"):
    body = [(-1.0, 0.55), (-1.05, 0.1), (-0.85, -0.42), (-0.5, -0.5), (0.5, -0.5), (0.85, -0.42), (1.05, 0.1), (1.0, 0.55),
            (0.75, 0.68), (0.45, 0.3), (-0.45, 0.3), (-0.75, 0.68)]
    _o(doc, layer, smooth_closed([(x + px * r, y + py * r) for px, py in body], 0.35), col, lw)
    cx, cy, k = x - r * 0.5, y - r * 0.08, r * 0.09                # d-pad
    _o(doc, layer, polygon([(cx - k, cy - k * 3), (cx + k, cy - k * 3), (cx + k, cy - k), (cx + k * 3, cy - k), (cx + k * 3, cy + k),
                            (cx + k, cy + k), (cx + k, cy + k * 3), (cx - k, cy + k * 3), (cx - k, cy + k), (cx - k * 3, cy + k),
                            (cx - k * 3, cy - k), (cx - k, cy - k)]), INK, lw * 0.5)
    for j, (dx, dy) in enumerate(((0.5, -0.27), (0.68, -0.08), (0.5, 0.11), (0.32, -0.08))):
        _o(doc, layer, circle(x + dx * r, y + dy * r, r * 0.09), accents[j % len(accents)], lw)


def joystick(doc, x, y, r, col, lw, accent, layer="Icons"):
    _o(doc, layer, rect(x - r * 0.08, y - r * 0.55, r * 0.16, r * 0.6), "#E8E8E8", lw)
    _o(doc, layer, circle(x, y - r * 0.7, r * 0.28), accent, lw)
    doc.add(layer, Shape(circle(x - r * 0.1, y - r * 0.8, r * 0.07), fill="#FFFFFF"))
    _o(doc, layer, polygon([(x - r * 0.85, y + r * 0.55), (x - r * 0.65, y + r * 0.05), (x + r * 0.65, y + r * 0.05), (x + r * 0.85, y + r * 0.55)]), col, lw)
    _o(doc, layer, circle(x + r * 0.45, y + r * 0.25, r * 0.11), "#FF4F79", lw)


_HEART = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]


def pixel_heart(doc, x, y, r, col, lw, layer="Icons"):
    k = r * 2 / 7
    for j, row in enumerate(_HEART):
        for i, ch in enumerate(row):
            if ch == "1":
                _o(doc, layer, rect(x - r + i * k, y - r * 0.85 + j * k, k, k), col, lw * 0.6)
    _o(doc, layer, rect(x - r + 1 * k, y - r * 0.85 + 1 * k, k, k), "#FFFFFF", lw * 0.6)


def dice(doc, x, y, r, col, lw, layer="Icons"):
    a = 0.25
    _o(doc, layer, rounded_rect(-r * 0.75, -r * 0.75, r * 1.5, r * 1.5, r * 0.25).rotate(a, 0, 0).translate(x, y), col, lw)
    for (dx, dy) in ((-0.4, -0.4), (0.4, -0.4), (0, 0), (-0.4, 0.4), (0.4, 0.4)):
        px, py = _rot([(dx * r, dy * r)], x, y, a)[0]
        doc.add(layer, Shape(circle(px, py, r * 0.12), fill=INK))


def trophy(doc, x, y, r, col, lw, layer="Icons"):
    for side in (-1, 1):
        p = arc(x + side * r * 0.55, y - r * 0.4, r * 0.28, -math.pi / 2 if side > 0 else math.pi / 2, math.pi / 2 if side > 0 else math.pi * 1.5)
        _thick(doc, layer, p, col, r * 0.1, lw)
    cup = Path()
    cup.M(x - r * 0.6, y - r * 0.75)
    cup.L(x + r * 0.6, y - r * 0.75)
    cup.C(x + r * 0.6, y - r * 0.1, x + r * 0.3, y + r * 0.1, x, y + r * 0.12)
    cup.C(x - r * 0.3, y + r * 0.1, x - r * 0.6, y - r * 0.1, x - r * 0.6, y - r * 0.75)
    cup.Z()
    _o(doc, layer, rect(x - r * 0.1, y + r * 0.05, r * 0.2, r * 0.4), col, lw)
    _o(doc, layer, cup, col, lw)
    _o(doc, layer, rounded_rect(x - r * 0.45, y + r * 0.45, r * 0.9, r * 0.25, r * 0.06), shade(col, -0.25), lw)
    _o(doc, layer, star(x, y - r * 0.38, r * 0.2, r * 0.09, 5), "#FFFFFF", lw * 0.7)


def arcade(doc, x, y, r, col, lw, screen, layer="Hero"):
    _o(doc, layer, polygon([(x - r * 0.6, y + r), (x - r * 0.6, y - r * 0.3), (x - r * 0.7, y - r * 0.55), (x - r * 0.55, y - r),
                            (x + r * 0.55, y - r), (x + r * 0.7, y - r * 0.55), (x + r * 0.6, y - r * 0.3), (x + r * 0.6, y + r)]), col, lw)
    _o(doc, layer, rounded_rect(x - r * 0.5, y - r * 0.92, r, r * 0.22, r * 0.05), screen[1], lw)
    _o(doc, layer, rounded_rect(x - r * 0.45, y - r * 0.6, r * 0.9, r * 0.6, r * 0.06), "#1B1530", lw)
    pixel_heart(doc, x, y - r * 0.28, r * 0.22, screen[0], lw * 0.5, layer=layer)
    _o(doc, layer, polygon([(x - r * 0.62, y + r * 0.05), (x + r * 0.62, y + r * 0.05), (x + r * 0.72, y + r * 0.3), (x - r * 0.72, y + r * 0.3)]),
       shade(col, -0.2), lw)
    doc.add(layer, Shape(polygon([(x - r * 0.35, y + r * 0.18), (x - r * 0.35, y + r * 0.02)], closed=False), stroke=INK, width=lw * 1.5))
    _o(doc, layer, circle(x - r * 0.35, y + r * 0.0, r * 0.06), "#FF4F79", lw * 0.8)
    for j, bx in enumerate((0.15, 0.32, 0.49)):
        _o(doc, layer, circle(x + bx * r, y + r * 0.17, r * 0.05), screen[(j + 2) % len(screen)], lw * 0.7)


# ------------------------------------------------------------------------------ health and wellness
def heart_pulse(doc, x, y, r, col, lw, layer="Hero"):
    heart(doc, x, y, r, col, lw, layer=layer)
    pts = [(-1.2, 0.0), (-0.5, 0.0), (-0.32, -0.35), (-0.1, 0.4), (0.1, -0.6), (0.3, 0.2), (0.45, 0.0), (1.2, 0.0)]
    _thick(doc, layer, polygon([(x + px * r, y + py * r) for px, py in pts], closed=False), "#FFFFFF", r * 0.1, lw)


def brain(doc, x, y, r, col, lw, layer="Icons"):
    puffs = [(-0.55, -0.35, 0.42), (-0.15, -0.55, 0.42), (0.3, -0.5, 0.42), (0.62, -0.15, 0.38), (0.5, 0.3, 0.38), (0.05, 0.35, 0.4),
             (-0.42, 0.3, 0.4), (-0.7, 0.0, 0.35)]
    for px, py, pr in puffs:
        _o(doc, layer, circle(x + px * r, y + py * r, pr * r), col, lw)
    for px, py, pr in puffs:
        doc.add(layer, Shape(circle(x + px * r, y + py * r, pr * r - lw * 0.7), fill=col))
    doc.add(layer, Shape(smooth_open([(x - r * 0.05, y - r * 0.8), (x + r * 0.05, y - r * 0.35), (x - r * 0.05, y), (x + r * 0.05, y + r * 0.55)]),
                         stroke=INK, width=lw))
    for (sx, sy, d) in ((-0.5, -0.25, 1), (0.42, -0.2, -1), (-0.35, 0.2, -1), (0.35, 0.25, 1)):
        doc.add(layer, Shape(smooth_open([(x + sx * r - r * 0.15, y + sy * r), (x + sx * r, y + sy * r - d * r * 0.1), (x + sx * r + r * 0.15, y + sy * r)]),
                             stroke=INK, width=lw * 0.8))


def lotus(doc, x, y, r, cols, lw, layer="Hero"):
    for k, (a, L, c) in enumerate(((-1.25, 0.8, cols[1]), (1.25, 0.8, cols[1]), (-0.6, 0.95, cols[0]), (0.6, 0.95, cols[0]), (0.0, 1.05, cols[2]))):
        tip = (x + math.sin(a) * r * L, y + r * 0.3 - math.cos(a) * r * L)
        nx, ny = math.cos(a), math.sin(a)
        mid = (x + math.sin(a) * r * L * 0.5, y + r * 0.3 - math.cos(a) * r * L * 0.5)
        w = r * 0.25
        _o(doc, layer, smooth_closed([(x, y + r * 0.3), (mid[0] - nx * w, mid[1] - ny * w), tip, (mid[0] + nx * w, mid[1] + ny * w)], 0.4), c, lw)
    p = Path()
    p.M(x - r, y + r * 0.35)
    p.C(x - r * 0.5, y + r * 0.6, x + r * 0.5, y + r * 0.6, x + r, y + r * 0.35)
    doc.add(layer, Shape(p, stroke=INK, width=lw * 1.5, cap="round"))


def pill(doc, x, y, r, cols, lw, layer="Icons"):
    a = -0.7
    for k, col in enumerate(cols[:2]):
        half = Path()
        if k == 0:
            pts = [(0, -0.3), (-0.65, -0.3)] + [(-0.65 + math.cos(t) * 0.3, math.sin(t) * 0.3) for t in [math.pi * 1.5 - math.pi * i / 10 for i in range(11)]] + [(0, 0.3)]
        else:
            pts = [(0, -0.3), (0.65, -0.3)] + [(0.65 + math.cos(t) * 0.3, math.sin(t) * 0.3) for t in [-math.pi / 2 + math.pi * i / 10 for i in range(11)]] + [(0, 0.3)]
        _o(doc, layer, polygon(_rot([(px * r, py * r) for px, py in pts], x, y, a)), col, lw)
    hl = _rot([(-0.75 * r, -0.12 * r), (-0.35 * r, -0.12 * r)], x, y, a)
    doc.add(layer, Shape(polygon(hl, closed=False), stroke="#FFFFFF", width=r * 0.07, cap="round"))


def drop(doc, x, y, r, col, lw, layer="Icons"):
    _o(doc, layer, smooth_closed([(x, y - r), (x + r * 0.45, y - r * 0.15), (x + r * 0.6, y + r * 0.35), (x, y + r * 0.8),
                                  (x - r * 0.6, y + r * 0.35), (x - r * 0.45, y - r * 0.15)], 0.4), col, lw)
    doc.add(layer, Shape(smooth_open([(x - r * 0.3, y + r * 0.1), (x - r * 0.32, y + r * 0.35), (x - r * 0.15, y + r * 0.55)]),
                         stroke="#FFFFFF", width=r * 0.1, cap="round"))


def leaf(doc, x, y, r, col, lw, layer="Icons", a=-0.6):
    pts = _rot([(0, r), (r * 0.55, r * 0.1), (r * 0.35, -r * 0.6), (0, -r), (-r * 0.35, -r * 0.6), (-r * 0.55, r * 0.1)], x, y, a)
    _o(doc, layer, smooth_closed(pts, 0.4), col, lw)
    doc.add(layer, Shape(polygon(_rot([(0, r * 1.15), (0, -r * 0.7)], x, y, a), closed=False), stroke=INK, width=lw))
    for t in (-0.3, 0.1, 0.45):
        for side in (-1, 1):
            doc.add(layer, Shape(polygon(_rot([(0, t * r), (side * r * 0.3, t * r - r * 0.25)], x, y, a), closed=False), stroke=INK, width=lw * 0.7))


def apple(doc, x, y, r, col, lw, layer="Icons"):
    doc.add(layer, Shape(polygon([(x, y - r * 0.55), (x + r * 0.1, y - r * 0.95)], closed=False), stroke=INK, width=lw * 2, cap="round"))
    leaf(doc, x + r * 0.35, y - r * 0.85, r * 0.25, "#6FBF4B", lw, layer=layer, a=1.0)
    _o(doc, layer, smooth_closed([(x, y - r * 0.55), (x + r * 0.55, y - r * 0.75), (x + r * 0.9, y - r * 0.2), (x + r * 0.6, y + r * 0.7),
                                  (x, y + r * 0.6), (x - r * 0.6, y + r * 0.7), (x - r * 0.9, y - r * 0.2), (x - r * 0.55, y - r * 0.75)], 0.35), col, lw)
    doc.add(layer, Shape(smooth_open([(x - r * 0.55, y - r * 0.3), (x - r * 0.6, y), (x - r * 0.45, y + r * 0.3)]), stroke="#FFFFFF", width=r * 0.1, cap="round"))


def dumbbell(doc, x, y, r, col, lw, layer="Icons"):
    a = -0.5
    _o(doc, layer, polygon(_rot([(-0.7 * r, -0.07 * r), (0.7 * r, -0.07 * r), (0.7 * r, 0.07 * r), (-0.7 * r, 0.07 * r)], x, y, a)), "#C9C9C9", lw)
    for side in (-1, 1):
        for k, (dx, h, w) in enumerate(((0.45, 0.45, 0.14), (0.62, 0.32, 0.14))):
            cx = side * dx * r
            _o(doc, layer, polygon(_rot([(cx - w * r / 2, -h * r), (cx + w * r / 2, -h * r), (cx + w * r / 2, h * r), (cx - w * r / 2, h * r)], x, y, a)),
               col if k == 0 else shade(col, -0.2), lw)


def sun_icon(doc, x, y, r, col, lw, layer="Icons"):
    for k in range(10):
        a = math.tau * k / 10
        da = 0.18
        _o(doc, layer, polygon([(x + math.cos(a - da) * r * 0.6, y + math.sin(a - da) * r * 0.6), (x + math.cos(a) * r, y + math.sin(a) * r),
                                (x + math.cos(a + da) * r * 0.6, y + math.sin(a + da) * r * 0.6)]), col, lw)
    _o(doc, layer, circle(x, y, r * 0.55), col, lw)
    for ex in (-0.18, 0.18):
        doc.add(layer, Shape(circle(x + ex * r, y - r * 0.08, r * 0.06), fill=INK))
    p = Path()
    p.M(x - r * 0.22, y + r * 0.1)
    p.C(x - r * 0.12, y + r * 0.28, x + r * 0.12, y + r * 0.28, x + r * 0.22, y + r * 0.1)
    doc.add(layer, Shape(p, stroke=INK, width=lw * 1.2, cap="round"))


# ------------------------------------------------------------------------------ food and coffee
def coffee(doc, x, y, r, col, lw, layer="Hero"):
    for k, dx in enumerate((-0.3, 0.0, 0.3)):                    # steam
        pts = [(x + dx * r + math.sin(t * 2.5 + k) * r * 0.1, y - r * 0.55 - t * r * 0.22) for t in range(5)]
        _thick(doc, layer, smooth_open(pts), "#FFFFFF", r * 0.08, lw)
    _o(doc, layer, ellipse(x, y + r * 0.72, r * 0.95, r * 0.2), "#FFFFFF", lw)
    _thick(doc, layer, arc(x + r * 0.62, y + r * 0.05, r * 0.25, -math.pi / 2, math.pi / 2), col, r * 0.12, lw)
    cup = Path()
    cup.M(x - r * 0.7, y - r * 0.35)
    cup.L(x + r * 0.7, y - r * 0.35)
    cup.C(x + r * 0.7, y + r * 0.3, x + r * 0.45, y + r * 0.7, x, y + r * 0.7)
    cup.C(x - r * 0.45, y + r * 0.7, x - r * 0.7, y + r * 0.3, x - r * 0.7, y - r * 0.35)
    cup.Z()
    _o(doc, layer, cup, col, lw)
    _o(doc, layer, ellipse(x, y - r * 0.35, r * 0.7, r * 0.14), "#6B3E26", lw)
    heart(doc, x, y + r * 0.15, r * 0.18, "#FFFFFF", lw * 0.7, layer=layer)


def donut(doc, x, y, r, dough, icing, sprinkles, lw, rng, layer="Icons"):
    _o(doc, layer, circle(x, y, r), dough, lw)
    pts = [(x + math.cos(t) * r * (0.82 + 0.06 * math.sin(t * 7)), y + math.sin(t) * r * (0.82 + 0.06 * math.sin(t * 7))) for t in [math.tau * i / 28 for i in range(28)]]
    _o(doc, layer, smooth_closed(pts, 0.4), icing, lw)
    _o(doc, layer, circle(x, y, r * 0.28), shade(dough, -0.35), lw)
    for k in range(12):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.42, 0.72) * r
        sx, sy = x + math.cos(a) * d, y + math.sin(a) * d
        b = rng.uniform(0, math.pi)
        doc.add(layer, Shape(polygon([(sx - math.cos(b) * r * 0.07, sy - math.sin(b) * r * 0.07), (sx + math.cos(b) * r * 0.07, sy + math.sin(b) * r * 0.07)],
                                     closed=False), stroke=sprinkles[k % len(sprinkles)], width=r * 0.06, cap="round"))


def ice_cream(doc, x, y, r, cols, lw, layer="Icons"):
    cone = [(x - r * 0.45, y - r * 0.05), (x + r * 0.45, y - r * 0.05), (x, y + r)]
    _o(doc, layer, polygon(cone), "#E9B872", lw)
    for k in range(1, 4):
        t = k / 4
        doc.add(layer, Shape(polygon([(x - r * 0.45 + r * 0.9 * t, y - r * 0.05), (x - r * 0.45 * (1 - t) + r * 0.45 * t * 0, y - r * 0.05 + r * t)], closed=False),
                             stroke=shade("#E9B872", -0.3), width=lw * 0.6))
    _o(doc, layer, circle(x - r * 0.2, y - r * 0.3, r * 0.33), cols[0], lw)
    _o(doc, layer, circle(x + r * 0.22, y - r * 0.3, r * 0.33), cols[1], lw)
    _o(doc, layer, circle(x, y - r * 0.62, r * 0.33), cols[2], lw)
    _o(doc, layer, circle(x + r * 0.05, y - r * 0.98, r * 0.11), "#E63946", lw)


def pizza(doc, x, y, r, lw, layer="Icons"):
    tip, l, rt = (x, y + r), (x - r * 0.75, y - r * 0.55), (x + r * 0.75, y - r * 0.55)
    _o(doc, layer, polygon([tip, l, rt]), "#FFC93C", lw)
    _o(doc, layer, rounded_rect(x - r * 0.85, y - r * 0.8, r * 1.7, r * 0.3, r * 0.15), "#E9A86B", lw)
    for (dx, dy) in ((-0.25, -0.25), (0.25, -0.2), (0.0, 0.2), (0.05, 0.55)):
        _o(doc, layer, circle(x + dx * r, y + dy * r, r * 0.12), "#E63946", lw * 0.8)
    p = Path()                                                   # a cheese drip
    p.M(x + r * 0.35, y - r * 0.05)
    p.L(x + r * 0.35, y + r * 0.25)
    doc.add(layer, Shape(p, stroke=INK, width=r * 0.12 + lw * 2, cap="round"))
    doc.add(layer, Shape(p, stroke="#FFC93C", width=r * 0.12, cap="round"))


def cherries(doc, x, y, r, lw, layer="Icons"):
    for dx in (-0.35, 0.35):
        doc.add(layer, Shape(smooth_open([(x + dx * r, y + r * 0.3), (x + dx * r * 0.5, y - r * 0.3), (x + r * 0.05, y - r * 0.8)]), stroke=INK, width=lw * 1.6, cap="round"))
    leaf(doc, x + r * 0.35, y - r * 0.8, r * 0.28, "#6FBF4B", lw, layer=layer, a=1.2)
    for dx in (-0.35, 0.35):
        _o(doc, layer, circle(x + dx * r, y + r * 0.5, r * 0.36), "#E63946", lw)
        doc.add(layer, Shape(circle(x + dx * r - r * 0.12, y + r * 0.38, r * 0.08), fill="#FFFFFF"))


# ------------------------------------------------------------------------------ shopping
def bag(doc, x, y, r, col, lw, layer="Icons"):
    _thick(doc, layer, arc(x, y - r * 0.35, r * 0.32, math.pi, math.tau), "#FFFFFF", r * 0.08, lw)
    _o(doc, layer, polygon([(x - r * 0.7, y - r * 0.35), (x + r * 0.7, y - r * 0.35), (x + r * 0.8, y + r * 0.85), (x - r * 0.8, y + r * 0.85)]), col, lw)
    heart(doc, x, y + r * 0.25, r * 0.25, "#FFFFFF", lw * 0.8, layer=layer)


def cart(doc, x, y, r, col, lw, layer="Icons"):
    doc.add(layer, Shape(polygon([(x - r, y - r * 0.6), (x - r * 0.7, y - r * 0.6), (x - r * 0.4, y + r * 0.35), (x + r * 0.7, y + r * 0.35)], closed=False),
                         stroke=INK, width=lw * 2.4, cap="round", join="round"))
    _o(doc, layer, polygon([(x - r * 0.6, y - r * 0.4), (x + r * 0.95, y - r * 0.4), (x + r * 0.75, y + r * 0.2), (x - r * 0.42, y + r * 0.2)]), col, lw)
    for k in range(1, 4):
        tx = -0.55 + 0.38 * k
        doc.add(layer, Shape(polygon([(x + tx * r, y - r * 0.4), (x + (tx - 0.05) * r, y + r * 0.2)], closed=False), stroke=INK, width=lw * 0.7))
    for wx in (-0.3, 0.55):
        _o(doc, layer, circle(x + wx * r, y + r * 0.6, r * 0.14), "#FFFFFF", lw)


def price_tag(doc, x, y, r, col, lw, layer="Icons"):
    a = -0.5
    _o(doc, layer, polygon(_rot([(-0.45 * r, -0.95 * r), (0.45 * r, -0.95 * r), (0.45 * r, 0.6 * r), (0, 0.95 * r), (-0.45 * r, 0.6 * r)], x, y, a)), col, lw)
    hx, hy = _rot([(0, -0.65 * r)], x, y, a)[0]
    _o(doc, layer, circle(hx, hy, r * 0.12), "#FFFFFF", lw)
    tx, ty = _rot([(0, 0.05 * r)], x, y, a)[0]
    _text(doc, layer, "%", tx, ty, r * 0.4, INK)


def gift(doc, x, y, r, col, ribbon, lw, layer="Icons"):
    for side in (-1, 1):                                        # bow loops
        _o(doc, layer, ellipse(0, 0, r * 0.3, r * 0.16).rotate(side * -0.5, 0, 0).translate(x + side * r * 0.25, y - r * 0.6), ribbon, lw)
    _o(doc, layer, rect(x - r * 0.7, y - r * 0.15, r * 1.4, r * 0.95), col, lw)
    _o(doc, layer, rect(x - r * 0.82, y - r * 0.45, r * 1.64, r * 0.32), shade(col, 0.1), lw)
    _o(doc, layer, rect(x - r * 0.12, y - r * 0.45, r * 0.24, r * 1.25), ribbon, lw)
    _o(doc, layer, circle(x, y - r * 0.55, r * 0.1), ribbon, lw)


def card(doc, x, y, r, col, lw, layer="Icons"):
    a = -0.25
    _o(doc, layer, rounded_rect(-r, -r * 0.62, r * 2, r * 1.24, r * 0.15).rotate(a, 0, 0).translate(x, y), col, lw)
    doc.add(layer, Shape(polygon(_rot([(-r, -r * 0.3), (r, -r * 0.3), (r, -r * 0.08), (-r, -r * 0.08)], x, y, a)), fill=INK))
    _o(doc, layer, polygon(_rot([(-r * 0.75, r * 0.1), (-r * 0.4, r * 0.1), (-r * 0.4, r * 0.35), (-r * 0.75, r * 0.35)], x, y, a)), "#FFD23F", lw * 0.7)
    for k in range(3):
        doc.add(layer, Shape(polygon(_rot([(r * (0.0 + 0.3 * k), r * 0.3), (r * (0.2 + 0.3 * k), r * 0.3)], x, y, a), closed=False), stroke=INK, width=lw * 1.4, cap="round"))


# ------------------------------------------------------------------------------ eco and nature
def earth(doc, x, y, r, lw, layer="Hero"):
    _o(doc, layer, circle(x, y, r), "#3A86FF", lw)
    for blob in ([(-0.6, -0.5), (-0.2, -0.65), (0.0, -0.35), (-0.25, -0.05), (-0.6, 0.0), (-0.8, -0.2)],
                 [(0.25, -0.1), (0.6, -0.35), (0.8, 0.05), (0.55, 0.45), (0.25, 0.35)], [(-0.45, 0.35), (-0.1, 0.45), (-0.25, 0.75), (-0.55, 0.62)]):
        _o(doc, layer, smooth_closed([(x + px * r, y + py * r) for px, py in blob], 0.4), "#6FCF5B", lw)
    for ex in (-0.28, 0.28):
        doc.add(layer, Shape(ellipse(x + ex * r, y - r * 0.05, r * 0.07, r * 0.12), fill=INK))
    p = Path()
    p.M(x - r * 0.3, y + r * 0.2)
    p.C(x - r * 0.15, y + r * 0.42, x + r * 0.15, y + r * 0.42, x + r * 0.3, y + r * 0.2)
    doc.add(layer, Shape(p, stroke=INK, width=lw * 1.6, cap="round"))
    leaf(doc, x + r * 0.1, y - r * 1.1, r * 0.28, "#6FCF5B", lw, layer=layer, a=0.5)


def recycle(doc, x, y, r, col, lw, layer="Icons"):
    for k in range(3):
        a0 = -math.pi / 2 + k * math.tau / 3 + 0.25
        a1 = a0 + math.tau / 3 - 0.75
        _thick(doc, layer, arc(x, y, r * 0.7, a0, a1), col, r * 0.2, lw)
        hx, hy = x + math.cos(a1) * r * 0.7, y + math.sin(a1) * r * 0.7
        tx, ty = -math.sin(a1), math.cos(a1)
        nx, ny = math.cos(a1), math.sin(a1)
        _o(doc, layer, polygon([(hx + tx * r * 0.32, hy + ty * r * 0.32), (hx + nx * r * 0.26, hy + ny * r * 0.26), (hx - nx * r * 0.26, hy - ny * r * 0.26)]), col, lw)


def turbine(doc, x, y, r, lw, layer="Icons"):
    _o(doc, layer, polygon([(x - r * 0.06, y - r * 0.3), (x + r * 0.06, y - r * 0.3), (x + r * 0.12, y + r), (x - r * 0.12, y + r)]), "#FFFFFF", lw)
    hy = y - r * 0.35
    for k in range(3):
        a = -math.pi / 2 + k * math.tau / 3 + 0.3
        bx, by = x + math.cos(a) * r * 0.38, hy + math.sin(a) * r * 0.38
        _o(doc, layer, ellipse(0, 0, r * 0.4, r * 0.09).rotate(a, 0, 0).translate(bx, by), "#FFFFFF", lw)
    _o(doc, layer, circle(x, hy, r * 0.1), "#FFD23F", lw)


def bee(doc, x, y, r, lw, layer="Icons"):
    for side in (-1, 1):
        _o(doc, layer, ellipse(0, 0, r * 0.3, r * 0.45).rotate(side * 0.5, 0, 0).translate(x + side * r * 0.22, y - r * 0.45), "#DFF6FF", lw)
    _o(doc, layer, polygon([(x + r * 0.75, y), (x + r * 1.0, y + r * 0.05), (x + r * 0.75, y + r * 0.12)]), INK, lw * 0.5)
    _o(doc, layer, ellipse(x, y, r * 0.8, r * 0.52), "#FFC93C", lw)
    for sx in (-0.15, 0.25):
        _o(doc, layer, polygon([(x + sx * r - r * 0.1, y - r * 0.5), (x + sx * r + r * 0.1, y - r * 0.5), (x + sx * r + r * 0.1, y + r * 0.5),
                                (x + sx * r - r * 0.1, y + r * 0.5)]), INK, 0)
    doc.add(layer, Shape(ellipse(x, y, r * 0.8, r * 0.52), stroke=INK, width=lw))
    doc.add(layer, Shape(circle(x - r * 0.5, y - r * 0.1, r * 0.07), fill=INK))
    for side in (-1, 1):
        doc.add(layer, Shape(smooth_open([(x - r * 0.6, y - r * 0.4), (x - r * 0.75 - side * r * 0.1, y - r * 0.75)]), stroke=INK, width=lw, cap="round"))


def plant(doc, x, y, r, col, lw, layer="Icons"):
    for (a, s_) in ((-0.8, 0.55), (0.0, 0.7), (0.8, 0.55)):
        leaf(doc, x + math.sin(a) * r * 0.35, y - r * 0.35 - math.cos(a) * r * 0.3, r * s_ * 0.7, "#6FCF5B", lw, layer=layer, a=a)
    _o(doc, layer, polygon([(x - r * 0.5, y), (x + r * 0.5, y), (x + r * 0.38, y + r * 0.85), (x - r * 0.38, y + r * 0.85)]), col, lw)
    _o(doc, layer, rect(x - r * 0.58, y - r * 0.12, r * 1.16, r * 0.24), shade(col, -0.15), lw)


# ------------------------------------------------------------------------------ space and AI
def ufo(doc, x, y, r, col, lw, accents, layer="Icons"):
    doc.add(layer, Shape(polygon([(x - r * 0.3, y + r * 0.2), (x + r * 0.3, y + r * 0.2), (x + r * 0.75, y + r * 1.0), (x - r * 0.75, y + r * 1.0)]),
                         fill=mix("#FFF59D", "#FFFFFF", 0.4), stroke=INK, width=lw))
    _o(doc, layer, ellipse(x, y - r * 0.15, r * 0.45, r * 0.4), "#9AD0F5", lw)
    _o(doc, layer, ellipse(x, y + r * 0.1, r, r * 0.3), col, lw)
    for k, dx in enumerate((-0.6, -0.2, 0.2, 0.6)):
        _o(doc, layer, circle(x + dx * r, y + r * 0.12, r * 0.07), accents[k % len(accents)], lw * 0.7)


def moon(doc, x, y, r, col, lw, layer="Icons"):
    outer = [(x + math.cos(t) * r, y + math.sin(t) * r) for t in [math.pi * 0.35 + math.pi * 1.3 * i / 20 for i in range(21)]]
    cx2 = x - r * 0.45
    inner = []
    for i in range(21):
        t = math.pi * 0.35 + math.pi * 1.3 * (20 - i) / 20
        inner.append((x + r * 0.35 + math.cos(t) * r * 0.8, y + math.sin(t) * r * 0.8))
    _o(doc, layer, smooth_closed(outer + inner, 0.2), col, lw)
    for (dx, dy, cr) in ((-0.55, -0.2, 0.1), (-0.45, 0.35, 0.07)):
        doc.add(layer, Shape(circle(x + dx * r, y + dy * r, cr * r), fill=shade(col, -0.15)))


def ai_spark(doc, x, y, r, cols, lw, layer="Icons"):
    for (dx, dy, k, c) in ((0.0, 0.1, 1.0, cols[0]), (0.65, -0.6, 0.42, cols[1]), (-0.6, -0.55, 0.3, cols[2])):
        doc.add(layer, Shape(_sparkle4(x + dx * r, y + dy * r, r * 0.75 * k), fill=c, stroke=INK, width=lw))


def astronaut(doc, x, y, r, lw, accent, layer="Hero"):
    """A friendly astronaut helmet with a reflective visor (no body, no agency marks)."""
    _o(doc, layer, rounded_rect(x - r * 0.75, y + r * 0.55, r * 1.5, r * 0.45, r * 0.15), "#E8E8E8", lw)
    _o(doc, layer, circle(x, y, r * 0.85), "#FFFFFF", lw)
    _o(doc, layer, rounded_rect(x - r * 0.6, y - r * 0.4, r * 1.2, r * 0.8, r * 0.38), "#1B1530", lw)
    doc.add(layer, Shape(smooth_open([(x - r * 0.4, y - r * 0.15), (x - r * 0.3, y - r * 0.3), (x - r * 0.1, y - r * 0.33)]), stroke="#FFFFFF", width=r * 0.08, cap="round"))
    for k in range(3):
        doc.add(layer, Shape(circle(x + r * (0.1 + 0.15 * k), y + r * 0.12, r * 0.04), fill=accent))
    _o(doc, layer, circle(x + r * 0.85, y, r * 0.12), accent, lw)
    _o(doc, layer, circle(x - r * 0.85, y, r * 0.12), accent, lw)


# ------------------------------------------------------------------------------ one entry point for every icon
def draw(kind, doc, x, y, r, rng, bright, lw, layer="Icons"):
    """Draw icon `kind` centred at (x, y) about r in radius. `bright` is the palette to take colours from."""
    from . import art5 as a5
    c = rng.choice(bright)
    pair = rng.sample(bright, 2)
    gold = rng.choice(["#FFD23F", "#F2C14E"])
    if kind == "cube":
        cube(doc, x, y, r * 0.9, c, lw, layer)
    elif kind == "chain":
        chain(doc, x, y, r, c, lw, layer)
    elif kind == "wallet":
        wallet(doc, x, y, r * 0.85, c, lw, layer)
    elif kind == "key":
        key(doc, x, y, r, gold, lw, layer)
    elif kind == "hex_coin":
        hex_coin(doc, x, y, r * 0.85, gold, lw, layer)
    elif kind == "gamepad":
        gamepad(doc, x, y, r, c, lw, rng.sample(bright, 4), layer)
    elif kind == "joystick":
        joystick(doc, x, y, r, c, lw, rng.choice(bright), layer)
    elif kind == "pixel_heart":
        pixel_heart(doc, x, y, r * 0.85, rng.choice(["#FF4F79", "#E63946"]), lw, layer)
    elif kind == "dice":
        dice(doc, x, y, r * 0.85, "#FFFFFF", lw, layer)
    elif kind == "trophy":
        trophy(doc, x, y, r, gold, lw, layer)
    elif kind == "arcade":
        arcade(doc, x, y, r, c, lw, rng.sample(bright, 4), layer)
    elif kind == "star_coin":
        a5.coin(doc, x, y, r * 0.8, gold, lw, sym="", layer=layer)
        groovy_star(doc, x, y, r * 0.4, "#FFFFFF", lw * 0.8, layer)
    elif kind == "heart_pulse":
        heart_pulse(doc, x, y, r, rng.choice(["#FF4F79", "#E63946", "#F25C2A"]), lw, layer)
    elif kind == "brain":
        brain(doc, x, y, r, rng.choice(["#FF9EC4", "#F7A8C4", "#C3A6FF"]), lw, layer)
    elif kind == "lotus":
        lotus(doc, x, y, r, rng.sample(bright, 3), lw, layer)
    elif kind == "pill":
        pill(doc, x, y, r, pair, lw, layer)
    elif kind == "drop":
        drop(doc, x, y, r, rng.choice(["#3A86FF", "#2DB7E6", "#72DDF7"]), lw, layer)
    elif kind == "leaf":
        leaf(doc, x, y, r * 0.85, rng.choice(["#6FCF5B", "#33C24D", "#8A9A3B"]), lw, layer, a=rng.uniform(-0.8, 0.8))
    elif kind == "apple":
        apple(doc, x, y, r * 0.85, rng.choice(["#E63946", "#7ED957"]), lw, layer)
    elif kind == "dumbbell":
        dumbbell(doc, x, y, r, c, lw, layer)
    elif kind == "sun":
        sun_icon(doc, x, y, r, rng.choice(["#FFD23F", "#F2E52B", "#FFBE0B"]), lw, layer)
    elif kind == "coffee":
        coffee(doc, x, y, r, c, lw, layer)
    elif kind == "donut":
        donut(doc, x, y, r * 0.85, "#E9B872", rng.choice(["#FF9EC4", "#C3A6FF", "#6B3E26", "#9AD0F5"]), rng.sample(bright, 4), lw, rng, layer)
    elif kind == "ice_cream":
        ice_cream(doc, x, y, r, rng.sample(["#FF9EC4", "#FFF1D6", "#A8E6CF", "#C3A6FF", "#6B3E26"], 3), lw, layer)
    elif kind == "pizza":
        pizza(doc, x, y, r, lw, layer)
    elif kind == "cherries":
        cherries(doc, x, y, r * 0.85, lw, layer)
    elif kind == "bag":
        bag(doc, x, y, r, c, lw, layer)
    elif kind == "cart":
        cart(doc, x, y, r, c, lw, layer)
    elif kind == "tag":
        price_tag(doc, x, y, r, c, lw, layer)
    elif kind == "gift":
        gift(doc, x, y, r * 0.9, pair[0], pair[1], lw, layer)
    elif kind == "card":
        card(doc, x, y, r * 0.85, c, lw, layer)
    elif kind == "earth":
        earth(doc, x, y, r, lw, layer)
    elif kind == "recycle":
        recycle(doc, x, y, r, rng.choice(["#33C24D", "#6FCF5B", "#00C49A"]), lw, layer)
    elif kind == "turbine":
        turbine(doc, x, y, r, lw, layer)
    elif kind == "bee":
        bee(doc, x, y, r * 0.85, lw, layer)
    elif kind == "plant":
        plant(doc, x, y, r, c, lw, layer)
    elif kind == "ufo":
        ufo(doc, x, y, r, c, lw, rng.sample(bright, 4), layer)
    elif kind == "moon":
        moon(doc, x, y, r * 0.85, rng.choice(["#FFE29A", "#F2E52B", "#FFFFFF"]), lw, layer)
    elif kind == "ai_spark":
        ai_spark(doc, x, y, r, rng.sample(bright, 3), lw, layer)
    elif kind == "astronaut":
        astronaut(doc, x, y, r, lw, c, layer)
    elif kind == "planet":
        a5.planet(doc, x, y, r * 0.6, c, rng.choice(bright), lw, layer)
    elif kind == "rocket":
        a5.rocket(doc, x, y, r * 0.9, "#FFFFFF", lw, rng, layer)
    elif kind == "heart":
        heart(doc, x, y, r * 0.75, rng.choice(["#FF4F79", "#E63946", c]), lw, layer)
    elif kind == "star":
        groovy_star(doc, x, y, r * 0.8, c, lw, layer)
    elif kind == "candles":
        a5.candles(doc, x, y, r, pair, lw, rng, layer)
    elif kind == "arrow_small":
        a5.chart_arrow(doc, x, y, r * 0.9, c, lw, rng, layer=layer)
    elif kind == "percent":
        a5.percent(doc, x, y, r * 0.8, c, lw, layer)
    elif kind == "coin":
        a5.coin(doc, x, y, r * 0.8, gold, lw, sym=rng.choice(["$", "%"]), layer=layer)
    elif kind == "vinyl":
        vinyl(doc, x, y, r, c, lw, layer)
    elif kind == "cassette":
        cassette(doc, x, y, r * 0.85, c, lw, layer)
    elif kind == "headphones":
        headphones(doc, x, y, r, c, lw, layer)
    elif kind == "note":
        note(doc, x, y, r * 0.85, c, lw, layer)
    elif kind == "mic":
        mic(doc, x, y, r * 0.85, c, lw, layer)
    elif kind == "suitcase":
        suitcase(doc, x, y, r, c, lw, layer)
    elif kind == "plane":
        plane(doc, x, y, r * 0.9, rng.choice(["#FFFFFF", c]), lw, layer, a=rng.uniform(-0.6, -0.2))
    elif kind == "palm":
        palm(doc, x, y, r, lw, layer)
    elif kind == "camera":
        camera(doc, x, y, r * 0.85, c, lw, layer)
    elif kind == "envelope":
        envelope(doc, x, y, r * 0.85, rng.choice(["#FFFFFF", "#FFF1D6", c]), lw, layer)
    elif kind == "rose":
        rose(doc, x, y, r * 0.9, rng.choice(["#FF4F79", "#E63946"]), lw, layer)
    elif kind == "love_heart":
        love_heart(doc, x, y, r, rng.choice(["#FF4F79", "#E63946", "#FF9EC4"]), lw, layer)
    else:
        raise KeyError(kind)


# ------------------------------------------------------------------------------ music, travel, love
def vinyl(doc, x, y, r, col, lw, layer="Hero"):
    _o(doc, layer, circle(x, y, r), "#1E1E24", lw)
    for k in (0.82, 0.68, 0.54):                                 # grooves
        doc.add(layer, Shape(circle(x, y, r * k), stroke="#3A3A44", width=lw * 0.6))
    _o(doc, layer, circle(x, y, r * 0.34), col, lw)
    _o(doc, layer, circle(x, y, r * 0.06), "#FFFFFF", lw * 0.6)


def cassette(doc, x, y, r, col, lw, layer="Icons"):
    _o(doc, layer, rounded_rect(x - r, y - r * 0.62, r * 2, r * 1.24, r * 0.12), col, lw)
    _o(doc, layer, rounded_rect(x - r * 0.72, y - r * 0.42, r * 1.44, r * 0.52, r * 0.08), "#FFFFFF", lw * 0.8)
    for sx in (-1, 1):
        _o(doc, layer, circle(x + sx * r * 0.36, y - r * 0.16, r * 0.15), "#1E1E24", lw * 0.7)
    _o(doc, layer, polygon([(x - r * 0.55, y + r * 0.62), (x - r * 0.42, y + r * 0.3), (x + r * 0.42, y + r * 0.3), (x + r * 0.55, y + r * 0.62)]),
       shade(col, -0.15), lw * 0.8)


def headphones(doc, x, y, r, col, lw, layer="Icons"):
    _thick(doc, layer, arc(x, y + r * 0.1, r * 0.78, math.pi * 1.08, math.pi * 1.92), col, r * 0.16, lw)
    for sx in (-1, 1):
        _o(doc, layer, rounded_rect(x + sx * r * 0.78 - r * 0.2, y - r * 0.05, r * 0.4, r * 0.7, r * 0.16), col, lw)
        _o(doc, layer, rounded_rect(x + sx * r * 0.78 - r * 0.1 - (r * 0.1 if sx < 0 else -r * 0.1), y + r * 0.05, r * 0.2, r * 0.5, r * 0.08),
           "#1E1E24", lw * 0.6)


def note(doc, x, y, r, col, lw, layer="Icons"):
    for sx in (-0.45, 0.45):
        _o(doc, layer, ellipse(x + sx * r - r * 0.12, y + r * 0.55, r * 0.26, r * 0.19, -0.4), col, lw)
    _thick(doc, layer, Path().M(x - r * 0.33, y + r * 0.5).L(x - r * 0.33, y - r * 0.55).L(x + r * 0.57, y - r * 0.75).L(x + r * 0.57, y + r * 0.5),
           col, r * 0.1, lw)
    _thick(doc, layer, Path().M(x - r * 0.33, y - r * 0.32).L(x + r * 0.57, y - r * 0.52), col, r * 0.1, lw)


def mic(doc, x, y, r, col, lw, layer="Icons"):
    _thick(doc, layer, Path().M(x, y + r * 0.2).L(x, y + r * 0.85), "#9E9E9E", r * 0.12, lw)
    _o(doc, layer, rounded_rect(x - r * 0.3, y + r * 0.8, r * 0.6, r * 0.14, r * 0.06), "#9E9E9E", lw * 0.8)
    _o(doc, layer, rounded_rect(x - r * 0.32, y - r * 0.85, r * 0.64, r * 1.1, r * 0.32), col, lw)
    for k in range(3):
        doc.add(layer, Shape(Path().M(x - r * 0.2, y - r * (0.6 - k * 0.2)).L(x + r * 0.2, y - r * (0.6 - k * 0.2)), stroke=INK, width=lw * 0.6))


def suitcase(doc, x, y, r, col, lw, layer="Hero"):
    _thick(doc, layer, Path().M(x - r * 0.3, y - r * 0.55).L(x - r * 0.3, y - r * 0.8).L(x + r * 0.3, y - r * 0.8).L(x + r * 0.3, y - r * 0.55),
           "#6B3E26", r * 0.1, lw)
    _o(doc, layer, rounded_rect(x - r * 0.9, y - r * 0.55, r * 1.8, r * 1.3, r * 0.16), col, lw)
    for sx in (-0.5, 0.5):
        doc.add(layer, Shape(rect(x + sx * r - r * 0.07, y - r * 0.55, r * 0.14, r * 1.3), fill=shade(col, -0.2)))
    _o(doc, layer, circle(x - r * 0.15, y + r * 0.05, r * 0.2), "#FFD23F", lw * 0.7)          # travel stickers
    _o(doc, layer, rounded_rect(x + r * 0.1, y - r * 0.3, r * 0.4, r * 0.28, r * 0.06), "#FF9EC4", lw * 0.7)
    for sx in (-0.6, 0.6):
        _o(doc, layer, circle(x + sx * r, y + r * 0.82, r * 0.09), "#1E1E24", lw * 0.6)


def plane(doc, x, y, r, col, lw, layer="Icons", a=-0.35):
    body = [(-1.0, 0.0), (-0.75, -0.12), (0.75, -0.12), (1.0, 0.0), (0.75, 0.12), (-0.75, 0.12)]
    wing = [(-0.15, -0.1), (0.25, -0.1), (-0.25, -0.85), (-0.45, -0.85)]
    wing2 = [(-0.15, 0.1), (0.25, 0.1), (-0.25, 0.85), (-0.45, 0.85)]
    tail = [(-0.8, -0.08), (-0.6, -0.08), (-0.85, -0.45), (-0.98, -0.45)]
    for pts, c in ((wing, shade(col, -0.15)), (tail, shade(col, -0.15)), (body, col), (wing2, col)):
        _o(doc, layer, polygon(_rot([(px * r, py * r) for px, py in pts], x, y, a)), c, lw)


def palm(doc, x, y, r, lw, layer="Icons"):
    _thick(doc, layer, smooth_open([(x - r * 0.1, y + r * 0.9), (x + r * 0.05, y + r * 0.2), (x + r * 0.05, y - r * 0.35)]), "#A0522D", r * 0.14, lw)
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.62
        tip = (x + math.cos(a) * r * 0.85, y - r * 0.35 + math.sin(a) * r * 0.6 + r * 0.25)
        mid = (x + math.cos(a) * r * 0.45, y - r * 0.35 + math.sin(a) * r * 0.45 - r * 0.08)
        _o(doc, layer, smooth_closed([(x, y - r * 0.35), mid, tip, (mid[0] + math.cos(a + 1.57) * r * 0.08, mid[1] + r * 0.15)], 0.5),
           "#33C24D" if k % 2 else "#6FCF5B", lw * 0.8)


def camera(doc, x, y, r, col, lw, layer="Icons"):
    _o(doc, layer, rounded_rect(x - r * 0.35, y - r * 0.62, r * 0.4, r * 0.2, r * 0.05), "#1E1E24", lw * 0.7)
    _o(doc, layer, rounded_rect(x - r * 0.85, y - r * 0.48, r * 1.7, r * 1.08, r * 0.16), col, lw)
    _o(doc, layer, circle(x + r * 0.05, y + r * 0.05, r * 0.38), "#1E1E24", lw)
    _o(doc, layer, circle(x + r * 0.05, y + r * 0.05, r * 0.2), "#72DDF7", lw * 0.6)
    _o(doc, layer, circle(x + r * 0.6, y - r * 0.28, r * 0.07), "#FFD23F", lw * 0.5)


def envelope(doc, x, y, r, col, lw, layer="Icons"):
    _o(doc, layer, rounded_rect(x - r * 0.9, y - r * 0.6, r * 1.8, r * 1.2, r * 0.08), col, lw)
    doc.add(layer, Shape(Path().M(x - r * 0.9, y - r * 0.55).L(x, y + r * 0.1).L(x + r * 0.9, y - r * 0.55), stroke=INK, width=lw, join="round"))
    heart(doc, x, y + r * 0.05, r * 0.25, "#FF4F79", lw * 0.7, layer=layer)


def rose(doc, x, y, r, col, lw, layer="Icons"):
    _thick(doc, layer, smooth_open([(x, y + r * 0.95), (x - r * 0.05, y + r * 0.4), (x, y - r * 0.1)]), "#33C24D", r * 0.08, lw)
    leaf(doc, x - r * 0.25, y + r * 0.45, r * 0.35, "#6FCF5B", lw * 0.8, layer, a=2.4)
    _o(doc, layer, smooth_closed([(x - r * 0.45, y - r * 0.45), (x, y - r * 0.85), (x + r * 0.45, y - r * 0.45), (x + r * 0.3, y),
                                  (x, y + r * 0.08), (x - r * 0.3, y)], 0.5), col, lw)
    doc.add(layer, Shape(smooth_open([(x - r * 0.2, y - r * 0.4), (x, y - r * 0.2), (x + r * 0.22, y - r * 0.45), (x, y - r * 0.6)]),
                         stroke=INK, width=lw * 0.7, cap="round"))


def love_heart(doc, x, y, r, col, lw, layer="Hero"):
    """A big heart pierced by an arrow."""
    _thick(doc, layer, Path().M(x - r * 1.05, y + r * 0.55).L(x + r * 1.05, y - r * 0.55), "#F2C14E", r * 0.08, lw)
    heart(doc, x, y, r * 0.85, col, lw, layer=layer)
    _o(doc, layer, polygon(_rot([(0, 0), (-0.22, -0.12), (-0.22, 0.12)], x + r * 1.1, y - r * 0.58, -0.48)), "#F2C14E", lw)


# theme: (label, heroes, side icons, motifs, tags)
THEMES = {
    "crypto": ("Crypto", ["cube", "hex_coin", "wallet"], ["cube", "chain", "wallet", "key", "hex_coin", "candles", "arrow_small", "rocket"],
               ["blockchain cubes", "chain links", "digital wallet", "crypto coins", "keys", "rocket"],
               ["crypto", "cryptocurrency", "blockchain", "web3", "digital currency", "defi", "nft", "fintech", "trading"]),
    "gaming": ("Gaming", ["gamepad", "arcade"], ["joystick", "pixel_heart", "dice", "trophy", "star_coin", "pixel_heart", "dice", "star"],
               ["game controller", "arcade cabinet", "joystick", "pixel heart", "dice", "trophy"],
               ["gaming", "video games", "gamer", "arcade", "retro games", "esports", "play", "console", "8 bit"]),
    "health": ("Health and Wellness", ["heart_pulse", "lotus", "brain"], ["pill", "drop", "leaf", "apple", "dumbbell", "heart", "sun", "brain"],
               ["heart with pulse", "lotus", "brain", "pills", "water drop", "apple", "dumbbell"],
               ["health", "wellness", "self care", "mental health", "fitness", "yoga", "healthy living", "mindfulness", "medicine"]),
    "food": ("Food and Coffee", ["coffee", "donut"], ["donut", "ice_cream", "pizza", "cherries", "coffee", "heart", "apple"],
             ["coffee cup", "donuts", "ice cream", "pizza slice", "cherries"],
             ["food", "coffee", "cafe", "dessert", "snacks", "sweet treats", "restaurant", "menu", "foodie"]),
    "shopping": ("Shopping and Sales", ["bag", "cart", "gift"], ["tag", "gift", "card", "percent", "bag", "coin", "heart", "star"],
                 ["shopping bag", "shopping cart", "price tags", "gift box", "credit card", "discount"],
                 ["shopping", "sale", "discount", "black friday", "ecommerce", "retail", "gift", "online shopping", "deals"]),
    "eco": ("Eco and Nature", ["earth", "plant"], ["recycle", "leaf", "turbine", "bee", "plant", "sun", "drop", "leaf"],
            ["earth", "recycling", "leaves", "wind turbine", "bee", "potted plant", "sun"],
            ["eco", "environment", "sustainability", "earth day", "green energy", "recycling", "nature", "climate", "save the planet"]),
    "music": ("Music", ["vinyl", "headphones"], ["cassette", "note", "mic", "headphones", "star", "heart", "note", "vinyl"],
              ["vinyl record", "headphones", "cassette tape", "music notes", "microphone"],
              ["music", "vinyl", "retro music", "playlist", "dj", "party", "concert", "festival", "sound", "70s music"]),
    "travel": ("Travel", ["suitcase", "plane"], ["plane", "palm", "camera", "sun", "suitcase", "heart", "planet", "star"],
               ["suitcase", "airplane", "palm tree", "camera", "sun"],
               ["travel", "vacation", "holiday", "adventure", "summer", "trip", "tourism", "wanderlust", "road trip"]),
    "love": ("Love", ["love_heart", "envelope"], ["rose", "envelope", "heart", "star", "heart", "love_heart", "rose"],
             ["heart with arrow", "love letter", "roses", "hearts"],
             ["love", "valentines day", "romance", "heart", "valentine", "dating", "couple", "romantic", "groovy love"]),
    "space": ("Space and AI", ["ufo", "astronaut", "ai_spark"], ["planet", "rocket", "ufo", "moon", "ai_spark", "star", "brain"],
              ["ufo", "astronaut helmet", "planets", "rocket", "moon", "ai sparkles", "brain"],
              ["space", "ai", "artificial intelligence", "astronaut", "cosmic", "galaxy", "future", "sci fi", "outer space"]),
}
