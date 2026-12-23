"""More kawaii characters: animals (cat, bear, bunny, penguin, chick, ghost), food (donut, ice cream, cupcake,
onigiri, avocado, strawberry, toast, boba tea, egg, sushi) and sky things (sun, moon, planet, rainbow, mushroom,
cactus). Each body returns where its face goes. The doodle and emotion sets pick a theme, and colours can come from
the chosen palette (softened to pastels)."""
import math

from .core import Doc, Shape, Path, circle, ellipse, rect, rounded_rect, polygon, smooth_closed, smooth_open, star, shade, mix, luminance
from .params import S, count, blocked, items, get
from .layout import points

INK = "#3A2E39"


def _c(doc, L, shape, fill=None, stroke=None, w=0):
    doc.add(L, Shape(shape, fill=fill, stroke=stroke, width=w, cap="round"))


def cat(doc, L, x, y, s, col):
    for sx in (-1, 1):
        _c(doc, L, polygon([(x + sx * s * 0.42, y - s * 0.08), (x + sx * s * 0.36, y - s * 0.5), (x + sx * s * 0.1, y - s * 0.3)]), col)
        _c(doc, L, polygon([(x + sx * s * 0.36, y - s * 0.14), (x + sx * s * 0.33, y - s * 0.38), (x + sx * s * 0.18, y - s * 0.28)]), mix(col, "#FF8FAB", 0.5))
    _c(doc, L, ellipse(x, y + s * 0.05, s * 0.46, s * 0.38), col)
    for sx in (-1, 1):
        for k in (-1, 1):
            _c(doc, L, Path().M(x + sx * s * 0.3, y + s * 0.12 + k * s * 0.03).L(x + sx * s * 0.52, y + s * 0.1 + k * s * 0.07), stroke=INK, w=s * 0.015)
    return x, y + s * 0.07, s * 0.7


def bear(doc, L, x, y, s, col):
    for sx in (-1, 1):
        _c(doc, L, circle(x + sx * s * 0.32, y - s * 0.3, s * 0.15), col)
        _c(doc, L, circle(x + sx * s * 0.32, y - s * 0.3, s * 0.08), shade(col, -0.15))
    _c(doc, L, ellipse(x, y + s * 0.03, s * 0.45, s * 0.4), col)
    _c(doc, L, ellipse(x, y + s * 0.16, s * 0.17, s * 0.12), mix(col, "#FFFFFF", 0.5))
    return x, y + s * 0.03, s * 0.72


def bunny(doc, L, x, y, s, col):
    for sx in (-1, 1):
        _c(doc, L, ellipse(x + sx * s * 0.17, y - s * 0.45, s * 0.1, s * 0.3, rot=sx * 0.15), col)
        _c(doc, L, ellipse(x + sx * s * 0.17, y - s * 0.43, s * 0.05, s * 0.21, rot=sx * 0.15), mix(col, "#FF8FAB", 0.45))
    _c(doc, L, ellipse(x, y + s * 0.1, s * 0.42, s * 0.34), col)
    return x, y + s * 0.12, s * 0.68


def penguin(doc, L, x, y, s, col):
    dark = col if luminance(col) < 0.4 else "#37474F"
    _c(doc, L, ellipse(x, y + s * 0.02, s * 0.4, s * 0.48), dark)
    _c(doc, L, ellipse(x, y + s * 0.08, s * 0.3, s * 0.36), "#FFFFFF")
    for sx in (-1, 1):
        _c(doc, L, ellipse(x + sx * s * 0.4, y + s * 0.08, s * 0.08, s * 0.22, rot=-sx * 0.4), dark)
        _c(doc, L, ellipse(x + sx * s * 0.13, y + s * 0.5, s * 0.1, s * 0.05), "#FFB74D")
    return x, y - s * 0.02, s * 0.58


def chick(doc, L, x, y, s, col):
    c = "#FFE066" if luminance(col) < 0.6 else col
    _c(doc, L, circle(x, y + s * 0.04, s * 0.42), c)
    for k in (-1, 0, 1):
        _c(doc, L, ellipse(x + k * s * 0.06, y - s * 0.4, s * 0.04, s * 0.09, rot=k * 0.5), c)
    _c(doc, L, polygon([(x - s * 0.06, y + s * 0.08), (x + s * 0.06, y + s * 0.08), (x, y + s * 0.16)]), "#FF9F43")
    return x, y - s * 0.02, s * 0.64


def ghost(doc, L, x, y, s, col):
    c = mix(col, "#FFFFFF", 0.6)
    pts = [(x - s * 0.38, y + s * 0.45), (x - s * 0.42, y - s * 0.1), (x - s * 0.25, y - s * 0.45), (x, y - s * 0.52), (x + s * 0.25, y - s * 0.45),
           (x + s * 0.42, y - s * 0.1), (x + s * 0.38, y + s * 0.45), (x + s * 0.2, y + s * 0.36), (x, y + s * 0.46), (x - s * 0.2, y + s * 0.36)]
    _c(doc, L, smooth_closed(pts, tension=0.7), c)
    return x, y - s * 0.05, s * 0.66


def donut(doc, L, x, y, s, col):
    _c(doc, L, circle(x, y, s * 0.46), "#E0A96D")
    icing = [(x + s * 0.4 * math.cos(t) * (1 + 0.06 * math.sin(7 * t)), y + s * 0.4 * math.sin(t) * (1 + 0.06 * math.sin(7 * t)) - s * 0.02)
             for t in [math.tau * i / 28 for i in range(28)]]
    _c(doc, L, smooth_closed(icing, tension=0.7), col)
    _c(doc, L, circle(x, y - s * 0.02, s * 0.12), "#FFFFFF")
    import random
    r = random.Random(int(x * 7 + y * 13))
    for _ in range(12):
        a, d = r.uniform(0, 6.28), r.uniform(0.18, 0.34)
        px, py = x + s * d * math.cos(a), y - s * 0.02 + s * d * math.sin(a)
        if abs(py - (y + s * 0.12)) < s * 0.12 and abs(px - x) < s * 0.25:
            continue
        _c(doc, L, rounded_rect(px - s * 0.03, py - s * 0.01, s * 0.06, s * 0.02, s * 0.01), r.choice(["#FFFFFF", "#FF6B6B", "#4D96FF", "#FFD93D"]))
    return x, y + s * 0.15, s * 0.42


def ice_cream(doc, L, x, y, s, col):
    _c(doc, L, polygon([(x - s * 0.24, y + s * 0.05), (x + s * 0.24, y + s * 0.05), (x, y + s * 0.62)]), "#E3B778")
    for k in range(3):
        _c(doc, L, Path().M(x - s * 0.18 + k * s * 0.12, y + s * 0.05).L(x - s * 0.04 + k * s * 0.08, y + s * 0.4), stroke=shade("#E3B778", -0.2), w=s * 0.015)
    _c(doc, L, smooth_closed([(x - s * 0.34, y + s * 0.08), (x - s * 0.36, y - s * 0.2), (x - s * 0.12, y - s * 0.42), (x + s * 0.12, y - s * 0.42),
                              (x + s * 0.36, y - s * 0.2), (x + s * 0.34, y + s * 0.08), (x + s * 0.12, y + s * 0.14), (x - s * 0.12, y + s * 0.14)], tension=0.7), col)
    _c(doc, L, circle(x + s * 0.05, y - s * 0.48, s * 0.07), "#E63946")
    return x, y - s * 0.12, s * 0.5


def cupcake(doc, L, x, y, s, col):
    _c(doc, L, polygon([(x - s * 0.32, y + s * 0.02), (x + s * 0.32, y + s * 0.02), (x + s * 0.24, y + s * 0.48), (x - s * 0.24, y + s * 0.48)]), "#F4A261")
    for k in range(5):
        xx = x - s * 0.24 + k * s * 0.12
        _c(doc, L, Path().M(xx, y + s * 0.04).L(xx + s * 0.02, y + s * 0.46), stroke=shade("#F4A261", -0.18), w=s * 0.02)
    for (dx, dy, r) in ((-0.2, 0.0, 0.17), (0.2, 0.0, 0.17), (0, -0.08, 0.22), (-0.1, -0.22, 0.14), (0.1, -0.22, 0.14), (0, -0.34, 0.1)):
        _c(doc, L, circle(x + dx * s, y + dy * s, r * s), col)
    _c(doc, L, circle(x, y - s * 0.46, s * 0.06), "#E63946")
    return x, y + s * 0.26, s * 0.42


def onigiri(doc, L, x, y, s, col):
    _c(doc, L, smooth_closed([(x, y - s * 0.46), (x + s * 0.46, y + s * 0.36), (x - s * 0.46, y + s * 0.36)], tension=0.45), "#FFFFFF")
    _c(doc, L, rounded_rect(x - s * 0.18, y + s * 0.14, s * 0.36, s * 0.25, s * 0.03), "#2D3436")
    return x, y - s * 0.02, s * 0.5


def avocado(doc, L, x, y, s, col):
    pts = [(x, y - s * 0.5), (x + s * 0.22, y - s * 0.32), (x + s * 0.38, y + s * 0.15), (x, y + s * 0.5), (x - s * 0.38, y + s * 0.15), (x - s * 0.22, y - s * 0.32)]
    _c(doc, L, smooth_closed(pts, tension=0.8), "#4E7D3A")
    inner = [(x + (px - x) * 0.85, y + (py - y) * 0.85 + s * 0.02) for px, py in pts]
    _c(doc, L, smooth_closed(inner, tension=0.8), "#C5E17A")
    _c(doc, L, circle(x, y + s * 0.2, s * 0.15), "#8D5524")
    return x, y - s * 0.12, s * 0.42


def strawberry(doc, L, x, y, s, col):
    c = "#FF5A6E" if luminance(col) > 0.6 else col
    _c(doc, L, smooth_closed([(x - s * 0.4, y - s * 0.2), (x + s * 0.4, y - s * 0.2), (x + s * 0.3, y + s * 0.2), (x, y + s * 0.5), (x - s * 0.3, y + s * 0.2)], tension=0.8), c)
    for k in range(5):
        a = math.pi + k * math.pi / 4
        _c(doc, L, ellipse(x + s * 0.18 * math.cos(a), y - s * 0.28 + s * 0.06 * math.sin(a), s * 0.12, s * 0.05, rot=a), "#6BCB77")
    for i in range(10):
        a, d = i * 2.4, 0.15 + (i % 3) * 0.08
        _c(doc, L, ellipse(x + s * d * math.cos(a), y + s * 0.08 + s * d * 0.8 * math.sin(a), s * 0.015, s * 0.025), "#FFE066")
    return x, y + s * 0.02, s * 0.5


def toast(doc, L, x, y, s, col):
    _c(doc, L, smooth_closed([(x - s * 0.4, y + s * 0.42), (x - s * 0.42, y - s * 0.15), (x - s * 0.3, y - s * 0.42), (x, y - s * 0.46), (x + s * 0.3, y - s * 0.42),
                              (x + s * 0.42, y - s * 0.15), (x + s * 0.4, y + s * 0.42)], tension=0.6), "#C68B59")
    _c(doc, L, smooth_closed([(x - s * 0.33, y + s * 0.36), (x - s * 0.35, y - s * 0.12), (x - s * 0.25, y - s * 0.36), (x, y - s * 0.39), (x + s * 0.25, y - s * 0.36),
                              (x + s * 0.35, y - s * 0.12), (x + s * 0.33, y + s * 0.36)], tension=0.6), "#F6D7A7")
    return x, y + s * 0.05, s * 0.6


def boba(doc, L, x, y, s, col):
    _c(doc, L, polygon([(x - s * 0.3, y - s * 0.25), (x + s * 0.3, y - s * 0.25), (x + s * 0.24, y + s * 0.5), (x - s * 0.24, y + s * 0.5)]), mix(col, "#FFFFFF", 0.3))
    _c(doc, L, ellipse(x, y - s * 0.27, s * 0.34, s * 0.08), mix(col, "#FFFFFF", 0.6))
    _c(doc, L, Path().M(x + s * 0.08, y - s * 0.27).L(x + s * 0.18, y - s * 0.6), stroke="#E63946", w=s * 0.06)
    for k in range(7):
        _c(doc, L, circle(x - s * 0.17 + (k % 4) * s * 0.11, y + s * 0.4 - (k // 4) * s * 0.08, s * 0.045), "#3E2723")
    return x, y + s * 0.06, s * 0.5


def egg(doc, L, x, y, s, col):
    _c(doc, L, smooth_closed([(x - s * 0.46, y), (x - s * 0.3, y - s * 0.34), (x + s * 0.05, y - s * 0.28), (x + s * 0.4, y - s * 0.36), (x + s * 0.46, y + s * 0.05),
                              (x + s * 0.3, y + s * 0.38), (x - s * 0.1, y + s * 0.4), (x - s * 0.4, y + s * 0.3)], tension=0.8), "#FFFFFF")
    _c(doc, L, circle(x, y + s * 0.02, s * 0.22), "#FFC93C")
    return x, y + s * 0.02, s * 0.36


def sushi(doc, L, x, y, s, col):
    _c(doc, L, rounded_rect(x - s * 0.42, y - s * 0.02, s * 0.84, s * 0.34, s * 0.14), "#FFFFFF")
    _c(doc, L, smooth_closed([(x - s * 0.46, y + s * 0.05), (x - s * 0.4, y - s * 0.22), (x + s * 0.4, y - s * 0.25), (x + s * 0.48, y + s * 0.02)], tension=0.6), "#FF8C61")
    for k in range(3):
        _c(doc, L, Path().M(x - s * 0.25 + k * s * 0.22, y - s * 0.2).L(x - s * 0.15 + k * s * 0.22, y + s * 0.02), stroke="#FFFFFF", w=s * 0.03)
    _c(doc, L, rect(x - s * 0.08, y - s * 0.25, s * 0.16, s * 0.57), "#2D3436")
    return x, y + s * 0.18, s * 0.38


def sun(doc, L, x, y, s, col):
    c = "#FFD166"
    for k in range(10):
        a = k / 10 * math.tau
        _c(doc, L, ellipse(x + s * 0.43 * math.cos(a), y + s * 0.43 * math.sin(a), s * 0.1, s * 0.05, rot=a), "#FFB703")
    _c(doc, L, circle(x, y, s * 0.34), c)
    return x, y, s * 0.55


def moon(doc, L, x, y, s, col):
    c = "#FFE8A3"
    p = Path().M(x + s * 0.1, y - s * 0.45)
    for t in [i / 24 for i in range(25)]:
        a = -math.pi / 2 - t * math.pi * 1.6
        p.L(x + s * 0.45 * math.cos(a) * 0.95, y + s * 0.45 * math.sin(a))
    for t in [i / 24 for i in range(25)]:
        a = math.pi * 0.9 + t * math.pi * 1.2
        p.L(x + s * 0.18 + s * 0.32 * math.cos(-a), y - s * 0.05 + s * 0.32 * math.sin(-a))
    _c(doc, L, smooth_closed([(x + s * 0.1, y - s * 0.46), (x - s * 0.3, y - s * 0.3), (x - s * 0.44, y + s * 0.05), (x - s * 0.25, y + s * 0.38),
                              (x + s * 0.15, y + s * 0.45), (x + s * 0.4, y + s * 0.25), (x + s * 0.05, y + s * 0.2), (x - s * 0.08, y - s * 0.1)], tension=0.7), c)
    return x - s * 0.18, y + s * 0.05, s * 0.42


def planet(doc, L, x, y, s, col):
    _c(doc, L, ellipse(x, y + s * 0.02, s * 0.56, s * 0.14, rot=-0.3), stroke=shade(col, -0.25), w=s * 0.07)
    _c(doc, L, circle(x, y, s * 0.36), col)
    p = Path().M(x - s * 0.52, y + s * 0.18)
    _c(doc, L, smooth_open([(x - s * 0.36, y + s * 0.1), (x, y + s * 0.02), (x + s * 0.36, y - s * 0.14)]), stroke=shade(col, -0.25), w=s * 0.07)
    del p
    return x, y - s * 0.02, s * 0.5


def rainbow(doc, L, x, y, s, col):
    for k, c in enumerate(["#FF6B6B", "#FFD93D", "#6BCB77", "#4D96FF"]):
        r = s * (0.48 - k * 0.08)
        _c(doc, L, smooth_open([(x + r * math.cos(t), y + s * 0.15 - r * math.sin(t)) for t in [math.pi * i / 20 for i in range(21)]]), stroke=c, w=s * 0.085)
    ri = s * 0.2                                               # a pale face under the arch so the expression reads
    _c(doc, L, smooth_closed([(x + ri * math.cos(t), y + s * 0.17 - ri * math.sin(t)) for t in [math.pi * i / 20 for i in range(21)]]), "#FFF6D6")
    for sx in (-1, 1):
        for dx, dy, r in ((-0.08, 0, 0.1), (0.05, -0.04, 0.12), (0.15, 0.02, 0.09)):
            _c(doc, L, circle(x + sx * s * 0.36 + dx * s, y + s * 0.2 + dy * s, r * s), "#FFFFFF")
    return x, y + s * 0.07, s * 0.2


def mushroom(doc, L, x, y, s, col):
    _c(doc, L, rounded_rect(x - s * 0.17, y - s * 0.02, s * 0.34, s * 0.46, s * 0.12), "#FFF3E0")
    _c(doc, L, smooth_closed([(x - s * 0.48, y + s * 0.02), (x - s * 0.4, y - s * 0.3), (x, y - s * 0.48), (x + s * 0.4, y - s * 0.3), (x + s * 0.48, y + s * 0.02)], tension=0.7), col)
    for dx, dy, r in ((-0.22, -0.18, 0.07), (0.05, -0.32, 0.06), (0.26, -0.12, 0.08)):
        _c(doc, L, circle(x + dx * s, y + dy * s, r * s), "#FFFFFF")
    return x, y + s * 0.2, s * 0.32


def cactus(doc, L, x, y, s, col):
    g = "#6BCB77"
    _c(doc, L, polygon([(x - s * 0.3, y + s * 0.25), (x + s * 0.3, y + s * 0.25), (x + s * 0.24, y + s * 0.55), (x - s * 0.24, y + s * 0.55)]), col)
    _c(doc, L, rounded_rect(x - s * 0.2, y - s * 0.45, s * 0.4, s * 0.72, s * 0.2), g)
    for sx in (-1, 1):
        _c(doc, L, rounded_rect(x + sx * s * 0.2 + (s * 0.0 if sx > 0 else -s * 0.14), y - s * 0.12, s * 0.14, s * 0.12, s * 0.05), g)
        _c(doc, L, rounded_rect(x + sx * s * 0.27 - s * 0.07, y - s * 0.32, s * 0.14, s * 0.3, s * 0.07), g)
    _c(doc, L, circle(x, y - s * 0.47, s * 0.07), "#FF8FAB")
    return x, y - s * 0.1, s * 0.36


THEMES = {
    "animals": [cat, bear, bunny, penguin, chick, ghost],
    "food": [donut, ice_cream, cupcake, onigiri, avocado, strawberry, toast, boba, egg, sushi],
    "sky": [sun, moon, planet, rainbow],
    "garden": [mushroom, cactus, strawberry, chick, bunny],
}
THEME_WORDS = {"animals": ("Animals", ["cute animals", "cat", "bear", "bunny", "penguin"]),
               "food": ("Food", ["cute food", "donut", "ice cream", "cupcake", "sushi"]),
               "sky": ("Sun, Moon and Planets", ["sun", "moon", "planet", "rainbow", "sky"]),
               "garden": ("Garden Friends", ["mushroom", "cactus", "strawberry", "bunny", "chick"]),
               "mixed": ("Characters", ["kawaii characters", "cute faces", "stickers"])}


def _colours(rng, pal):
    from .kawaii import PASTEL
    if rng.random() < 0.5 and pal.colors:
        return [mix(c, "#FFFFFF", rng.uniform(0.25, 0.45)) for c in pal.colors]
    return list(PASTEL)


def themed_tossed(rng, W, H, pal):
    from .kawaii import face, _sticker, _round_star, EMOTIONS, _info
    theme = rng.choice(list(THEMES) + ["mixed"])
    bodies = THEMES[theme] if theme != "mixed" else [f for fs in THEMES.values() for f in fs]
    cols = _colours(rng, pal)
    bgc = rng.choice(cols + ["#FFFFFF", "#FFF7FB", "#2B2D42", "#1D3557"]) if rng.random() < 0.85 else "#FFFFFF"
    bg = mix(bgc, "#FFFFFF", 0.55) if luminance(bgc) > 0.3 else bgc
    doc = Doc(W, H, bg)
    layout = rng.choice(["scatter", "crowd", "crowd", "grid", "big"])
    s0 = min(W, H)
    ground = rng.choice(["plain", "dots", "gingham", "rays", "clouds"])
    soft = mix(bg, "#FFFFFF" if luminance(bg) < 0.75 else rng.choice(cols), 0.22 if luminance(bg) > 0.3 else 0.07)
    if ground == "dots":
        st = s0 * 0.07
        for j in range(int(H / st) + 2):
            for i in range(int(W / st) + 2):
                doc.add("Ground", Shape(circle((i + 0.5 * (j % 2)) * st, j * st, st * 0.17), fill=soft))
    elif ground == "gingham":
        st = s0 * 0.1
        for i in range(0, int(W / st) + 1, 2):
            doc.add("Ground", Shape(rect(i * st, 0, st, H), fill=mix(bg, soft, 0.6)))
        for j in range(0, int(H / st) + 1, 2):
            doc.add("Ground", Shape(rect(0, j * st, W, st), fill=mix(bg, soft, 0.6)))
            for i in range(0, int(W / st) + 1, 2):
                doc.add("Ground", Shape(rect(i * st, j * st, st, st), fill=soft))
    elif ground == "rays":
        far = math.hypot(W, H)
        for i in range(16):
            a, b = i * math.tau / 16, (i + 0.5) * math.tau / 16
            doc.add("Ground", Shape(polygon([(W / 2, H / 2), (W / 2 + far * math.cos(a), H / 2 + far * math.sin(a)), (W / 2 + far * math.cos(b), H / 2 + far * math.sin(b))]), fill=soft))
    elif ground == "clouds":
        for _ in range(9):
            x, y, r = rng.uniform(0, W), rng.uniform(0, H), s0 * rng.uniform(0.05, 0.1)
            for dx, dy, k in ((-1.1, 0.15, 0.7), (0, -0.2, 1.0), (1.05, 0.1, 0.75), (0.1, 0.3, 0.9)):
                doc.add("Ground", Shape(circle(x + dx * r, y + dy * r, r * k), fill=soft))
    if layout == "big":                         # a few large characters
        n = max(1, round(W / (H * rng.choice([0.55, 0.75]))))
        rows = max(1, round(H / (W / n)))
        spots = [(W * (i + 0.5) / n, H * (j + 0.5) / rows + (H / rows * 0.05 * ((-1) ** (i + j)))) for j in range(rows) for i in range(n)]
        sizes = [min(W / n, H / rows) * 0.8] * len(spots)
    elif layout == "crowd":                     # packed close, large and small
        spots, sizes = [], []
        for r, tries in ((0.2, 60), (0.13, 300), (0.09, 700), (0.06, 1200)):
            for _ in range(tries):
                x, y, s = rng.uniform(0, W), rng.uniform(0, H), s0 * r * rng.uniform(0.9, 1.1)
                if all(math.hypot(x - a, y - b) > (s + z) * 0.6 for (a, b), z in zip(spots, sizes)):
                    spots.append((x, y))
                    sizes.append(s)
    elif layout == "grid":
        cols_n = rng.choice([4, 5, 6])
        cw = W / cols_n
        rows = max(1, int(H / cw))
        ch = H / rows
        spots = [(cw * (i + 0.5), ch * (j + 0.5)) for j in range(rows) for i in range(cols_n)]
        sizes = [min(cw, ch) * 0.66] * len(spots)
    else:
        cell = S(s0 * rng.uniform(0.15, 0.2))
        spots, _, _ = points(rng, W, H, cell, 200)
        sizes = [cell * rng.uniform(0.6, 0.78) for _ in spots]
    seq = bodies[:]
    rng.shuffle(seq)
    for i, ((x, y), s) in enumerate(zip(spots, sizes)):
        fn = seq[i % len(seq)] if layout == "grid" else rng.choice(bodies)
        col = rng.choice(cols)
        emo = rng.choice(EMOTIONS)
        def draw(d, x=x, y=y, fn=fn, col=col, emo=emo, s=s):
            fx, fy, fs = fn(d, "Characters", x, y, s, col)
            face(d, "Characters", fx, fy, fs, emo, col)
        _sticker(doc, "Characters", draw, s * 0.035)
    if layout != "grid":
        for _ in range(count(40, 0, 300)):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if blocked(x, y, W, H) or any(math.hypot(x - a, y - b) < sz * 0.7 for (a, b), sz in zip(spots, sizes)):
                continue
            doc.add("Sparkles", Shape(_round_star(x, y, s0 * rng.uniform(0.006, 0.012), rng.uniform(0, 1)), fill=rng.choice(cols)))
    name, motifs = THEME_WORDS[theme]
    return doc, _info("kawaii_themes", f"Kawaii {name} Doodles", ["kawaii"] + motifs, ["happy", "pastel", "kids", "stickers", "funny faces", "smile"],
                      cols[:3], bg)


STYLES = {"kawaii_themes": "Kawaii animals, food and sky doodles"}
GENERATORS = {"kawaii_themes": themed_tossed}
ALL_BODIES = [f for fs in THEMES.values() for f in fs]
