"""3D style: puffy, glossy 3D-look icons and objects (finance, tech, business, social), hero banner compositions with a big
object and floating small ones, and abstract 3D geometric shapes (spheres, tori, cubes, cylinders, cones).

Everything is flat vector: depth comes from stacked darker copies, the puffy shading from copies shrinking toward the
light, plus a highlight and a soft shadow."""
import math

from .core import Doc, Path, rect, rounded_rect, circle, ellipse, polygon, star, smooth_closed, shade, mix, luminance, extrude, extrude_stroke
from .brand import Pen, _cols_txt, _join, _shield_path

LIGHT = (-0.32, -0.42)       # light comes from the upper left


class R3:
    """Renders puffy 3D parts with one pen."""

    def __init__(self, pen, bg, depth=0.08, steps=26):
        self.pen, self.bg, self.depth, self.steps = pen, bg, depth, steps

    def shadow(self, cx, cy, rx, ry):
        n = 12
        dark = mix(self.bg, "#000000", 0.18)
        for i in range(n):
            t = i / n
            self.pen(ellipse(cx, cy, rx * (1.25 - 0.45 * t), ry * (1.25 - 0.45 * t)), fill=mix(self.bg, dark, 0.15 + 0.85 * t ** 1.5))

    def part(self, path, base, size, depth=None, flat=False, gloss=True, steps=None):
        """A puffy 3D part: extruded down-right, shaded from the light, with a shine."""
        x0, y0, x1, y1 = path.bbox()
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        d = (self.depth if depth is None else depth) * size
        side = shade(base, -0.32)
        if d > 0:                                          # solid sides, smooth at any zoom
            for sh in extrude(path, d * 0.25, d, lambda t: mix(side, shade(base, -0.5), t * 0.6), bands=6):
                self.pen.add(sh)
        self.pen(path, fill=base)
        if flat:
            return
        steps = steps or self.steps
        lx, ly = cx + LIGHT[0] * (x1 - x0) * 0.5, cy + LIGHT[1] * (y1 - y0) * 0.5
        hi = mix(base, "#FFFFFF", 0.55 if luminance(base) < 0.6 else 0.35)
        for i in range(1, steps + 1):                      # shading toward the light
            t = i / steps
            sc = 1 - 0.62 * t
            q = path.map(lambda x, y, sc=sc: (lx + (x - lx) * sc, ly + (y - ly) * sc))
            self.pen(q, fill=mix(base, hi, t ** 1.6))
        if gloss:
            w, h = x1 - x0, y1 - y0
            self.pen(ellipse(x0 + w * 0.3, y0 + h * 0.24, w * 0.12, h * 0.07, -0.6), fill=mix("#FFFFFF", base, 0.12))

    def tube(self, pts, width, base, size):
        """A thick rounded stroke with depth and shading (handles, shackles, arrows)."""
        p = Path().M(*pts[0])
        for q in pts[1:]:
            p.L(*q)
        d = self.depth * size
        for sh in extrude_stroke(pts, width, d * 0.25, d, shade(base, -0.4)):
            self.pen.add(sh)
        for i in range(8):
            t = i / 8
            self.pen(p.translate(-width * 0.12 * t, -width * 0.12 * t), stroke=mix(base, "#FFFFFF", 0.5 * t ** 1.4), width=width * (1 - 0.6 * t))


def _cloud(cx, cy, s):
    circles = [(-0.28, 0.05, 0.25), (0.0, -0.12, 0.33), (0.3, 0.02, 0.26), (0.05, 0.12, 0.25)]
    pts = []
    for k in range(72):
        a = k * 2 * math.pi / 72
        dx, dy = math.cos(a), math.sin(a)
        best = 0.0
        for ox, oy, r in circles:                          # ray from the centre to the far side of each circle
            b = dx * ox + dy * oy
            c = ox * ox + oy * oy - r * r
            disc = b * b - c
            if disc >= 0:
                best = max(best, b + math.sqrt(disc))
        best = min(best, 0.24 / max(0.05, dy)) if dy > 0.2 else best   # flat bottom
        pts.append((cx + dx * best * s, cy + dy * best * s))
    return smooth_closed(pts)


def _heart(cx, cy, s):
    p = Path().M(cx, cy + 0.42 * s)
    p.C(cx - 0.6 * s, cy, cx - 0.42 * s, cy - 0.5 * s, cx, cy - 0.2 * s)
    p.C(cx + 0.42 * s, cy - 0.5 * s, cx + 0.6 * s, cy, cx, cy + 0.42 * s)
    return p.Z()


def _sym(pen, s, x, y, h, col):
    from . import fonts
    for sh in fonts.text("montserrat_bold", s, x, y, h, None, col)[0]:
        pen.add(sh)


# ------------------------------------------------------------------ objects (draw at centre cx, cy with size s)
def o_coin(r3, cx, cy, s, c, rng):
    gold = c.get("gold", "#F4B400")
    r3.part(ellipse(cx, cy, 0.42 * s, 0.42 * s), gold, s)
    r3.part(ellipse(cx, cy, 0.31 * s, 0.31 * s), shade(gold, -0.08), s, depth=0.0, gloss=False, steps=6)
    _sym(r3.pen, rng.choice(["$", "$", "€"]), cx, cy, 0.3 * s, shade(gold, -0.35))
    return "coin"


def o_coins(r3, cx, cy, s, c, rng):
    gold = c.get("gold", "#F4B400")
    for k in range(4):
        y = cy + 0.28 * s - k * 0.12 * s
        r3.part(ellipse(cx - 0.12 * s, y, 0.3 * s, 0.11 * s), gold if k % 2 else shade(gold, -0.05), s, depth=0.06, gloss=False, steps=6)
    r3.part(ellipse(cx + 0.18 * s, cy + 0.1 * s, 0.27 * s, 0.27 * s), gold, s)
    _sym(r3.pen, "$", cx + 0.18 * s, cy + 0.1 * s, 0.2 * s, shade(gold, -0.35))
    return "stack of coins"


def o_wallet(r3, cx, cy, s, c, rng):
    col = c["a"]
    r3.part(rounded_rect(cx - 0.42 * s, cy - 0.28 * s, 0.84 * s, 0.6 * s, 0.1 * s), col, s)
    r3.part(rounded_rect(cx + 0.08 * s, cy - 0.06 * s, 0.38 * s, 0.22 * s, 0.08 * s), shade(col, -0.12), s, depth=0.03, steps=6)
    r3.part(ellipse(cx + 0.2 * s, cy + 0.05 * s, 0.05 * s, 0.05 * s), c.get("gold", "#F4B400"), s, depth=0.02, steps=4, gloss=False)
    r3.part(rounded_rect(cx - 0.3 * s, cy - 0.42 * s, 0.4 * s, 0.22 * s, 0.04 * s), c["b"], s, depth=0.02, steps=5, gloss=False)
    return "wallet"


def o_card(r3, cx, cy, s, c, rng):
    col = c["b"]
    r3.part(rounded_rect(cx - 0.46 * s, cy - 0.3 * s, 0.92 * s, 0.6 * s, 0.07 * s), col, s, depth=0.05)
    r3.pen(rect(cx - 0.46 * s, cy - 0.16 * s, 0.92 * s, 0.1 * s), fill=shade(col, -0.35))
    r3.part(rounded_rect(cx - 0.34 * s, cy + 0.0 * s, 0.16 * s, 0.12 * s, 0.03 * s), c.get("gold", "#F4B400"), s, depth=0.01, steps=4, gloss=False)
    for k in range(3):
        r3.pen(rounded_rect(cx - 0.05 * s + k * 0.13 * s, cy + 0.17 * s, 0.1 * s, 0.03 * s, 0.015 * s), fill=mix(col, "#FFFFFF", 0.6))
    return "credit card"


def o_shield(r3, cx, cy, s, c, rng):
    col = c["a"]
    r3.part(_shield_path(cx, cy, 0.7 * s, 0.85 * s, "classic"), col, s)
    r3.tube([(cx - 0.17 * s, cy), (cx - 0.04 * s, cy + 0.13 * s), (cx + 0.2 * s, cy - 0.13 * s)], 0.08 * s, "#FFFFFF", s * 0.3)
    return "security shield"


def o_lock(r3, cx, cy, s, c, rng):
    col = c["a"]
    pts = [(cx - 0.2 * s + 0.4 * s * (0.5 - 0.5 * math.cos(t * math.pi)), cy - 0.05 * s - 0.32 * s * math.sin(t * math.pi)) for t in [i / 16 for i in range(17)]]
    r3.tube(pts, 0.1 * s, "#B8C0CC", s)
    r3.part(rounded_rect(cx - 0.32 * s, cy - 0.06 * s, 0.64 * s, 0.5 * s, 0.1 * s), col, s)
    r3.pen(circle(cx, cy + 0.14 * s, 0.06 * s), fill=shade(col, -0.45))
    r3.pen(polygon([(cx - 0.03 * s, cy + 0.15 * s), (cx + 0.03 * s, cy + 0.15 * s), (cx + 0.04 * s, cy + 0.3 * s), (cx - 0.04 * s, cy + 0.3 * s)]), fill=shade(col, -0.45))
    return "padlock"


def o_rocket(r3, cx, cy, s, c, rng):
    body = "#F1F3F7"
    p = Path().M(cx, cy - 0.5 * s).C(cx + 0.24 * s, cy - 0.3 * s, cx + 0.2 * s, cy + 0.1 * s, cx + 0.14 * s, cy + 0.3 * s)
    p.L(cx - 0.14 * s, cy + 0.3 * s).C(cx - 0.2 * s, cy + 0.1 * s, cx - 0.24 * s, cy - 0.3 * s, cx, cy - 0.5 * s).Z()
    for sx in (-1, 1):
        r3.part(polygon([(cx + sx * 0.14 * s, cy + 0.05 * s), (cx + sx * 0.32 * s, cy + 0.32 * s), (cx + sx * 0.12 * s, cy + 0.3 * s)]), c["a"], s, depth=0.04, steps=6)
    fl = Path().M(cx - 0.1 * s, cy + 0.32 * s).C(cx - 0.1 * s, cy + 0.5 * s, cx, cy + 0.58 * s, cx, cy + 0.62 * s)
    fl.C(cx, cy + 0.58 * s, cx + 0.1 * s, cy + 0.5 * s, cx + 0.1 * s, cy + 0.32 * s).Z()
    r3.part(fl, "#FF9F1C", s, depth=0.0, gloss=False, steps=8)
    r3.part(p, body, s)
    r3.part(ellipse(cx, cy - 0.12 * s, 0.09 * s, 0.09 * s), c["b"], s, depth=0.02, steps=6)
    return "rocket"


def o_chat(r3, cx, cy, s, c, rng):
    col = c["b"]
    p = rounded_rect(cx - 0.42 * s, cy - 0.32 * s, 0.84 * s, 0.56 * s, 0.2 * s)
    r3.part(polygon([(cx - 0.2 * s, cy + 0.15 * s), (cx - 0.3 * s, cy + 0.42 * s), (cx + 0.02 * s, cy + 0.2 * s)]), col, s, steps=4, gloss=False)
    r3.part(p, col, s)
    for k in (-1, 0, 1):
        r3.part(ellipse(cx + k * 0.2 * s, cy - 0.04 * s, 0.06 * s, 0.06 * s), "#FFFFFF", s, depth=0.02, steps=4, gloss=False)
    return "chat bubble"


def o_chart(r3, cx, cy, s, c, rng):
    cols = [c["a"], c["b"], c.get("c", c["a"])]
    for k, h in enumerate((0.35, 0.55, 0.8)):
        r3.part(rounded_rect(cx - 0.38 * s + k * 0.27 * s, cy + 0.4 * s - h * s, 0.2 * s, h * s, 0.05 * s), cols[k % 3], s, depth=0.05, steps=8)
    r3.tube([(cx - 0.42 * s, cy + 0.0 * s), (cx - 0.12 * s, cy - 0.15 * s), (cx + 0.05 * s, cy - 0.05 * s), (cx + 0.35 * s, cy - 0.38 * s)],
            0.06 * s, c.get("gold", "#F4B400"), s * 0.5)
    r3.part(polygon([(cx + 0.44 * s, cy - 0.48 * s), (cx + 0.24 * s, cy - 0.45 * s), (cx + 0.41 * s, cy - 0.28 * s)]), c.get("gold", "#F4B400"), s, depth=0.03, steps=4, gloss=False)
    return "growth chart"


def o_cloud(r3, cx, cy, s, c, rng):
    r3.part(_cloud(cx, cy, s), "#F4F7FB" if luminance(r3.bg) < 0.85 else "#DDE7F5", s)
    if rng.random() < 0.6:
        r3.tube([(cx, cy + 0.12 * s), (cx, cy - 0.12 * s)], 0.07 * s, c["a"], s * 0.4)
        r3.part(polygon([(cx - 0.11 * s, cy - 0.06 * s), (cx + 0.11 * s, cy - 0.06 * s), (cx, cy - 0.2 * s)]), c["a"], s, depth=0.02, steps=4, gloss=False)
    return "cloud"


def o_heart(r3, cx, cy, s, c, rng):
    r3.part(_heart(cx, cy, s * 1.1), c.get("red", "#FF4D6D"), s)
    return "heart"


def o_star(r3, cx, cy, s, c, rng):
    r3.part(star(cx, cy, 0.46 * s, 0.22 * s, 5), c.get("gold", "#FFC300"), s)
    return "star"


def o_bulb(r3, cx, cy, s, c, rng):
    r3.part(rounded_rect(cx - 0.12 * s, cy + 0.18 * s, 0.24 * s, 0.18 * s, 0.05 * s), "#AEB6C2", s, depth=0.03, steps=5, gloss=False)
    r3.part(ellipse(cx, cy - 0.08 * s, 0.3 * s, 0.32 * s), c.get("gold", "#FFD166"), s)
    return "light bulb"


def o_mail(r3, cx, cy, s, c, rng):
    col = c["b"]
    r3.part(rounded_rect(cx - 0.42 * s, cy - 0.28 * s, 0.84 * s, 0.56 * s, 0.08 * s), col, s)
    r3.pen(Path().M(cx - 0.38 * s, cy - 0.22 * s).L(cx, cy + 0.05 * s).L(cx + 0.38 * s, cy - 0.22 * s), stroke=shade(col, -0.25), width=0.04 * s)
    r3.part(ellipse(cx + 0.36 * s, cy - 0.28 * s, 0.11 * s, 0.11 * s), c.get("red", "#FF4D6D"), s, depth=0.02, steps=5, gloss=False)
    return "envelope"


def o_pin(r3, cx, cy, s, c, rng):
    col = c.get("red", "#FF4D6D")
    p = Path().M(cx, cy + 0.48 * s)
    p.C(cx - 0.12 * s, cy + 0.28 * s, cx - 0.34 * s, cy + 0.08 * s, cx - 0.34 * s, cy - 0.14 * s)
    p.C(cx - 0.34 * s, cy - 0.36 * s, cx - 0.18 * s, cy - 0.5 * s, cx, cy - 0.5 * s)
    p.C(cx + 0.18 * s, cy - 0.5 * s, cx + 0.34 * s, cy - 0.36 * s, cx + 0.34 * s, cy - 0.14 * s)
    p.C(cx + 0.34 * s, cy + 0.08 * s, cx + 0.12 * s, cy + 0.28 * s, cx, cy + 0.48 * s).Z()
    r3.part(p, col, s)
    r3.part(ellipse(cx, cy - 0.15 * s, 0.12 * s, 0.12 * s), "#FFFFFF", s, depth=0.0, steps=3, gloss=False)
    return "location pin"


def o_gift(r3, cx, cy, s, c, rng):
    col = c["a"]
    r3.part(rounded_rect(cx - 0.36 * s, cy - 0.08 * s, 0.72 * s, 0.48 * s, 0.05 * s), col, s)
    r3.part(rounded_rect(cx - 0.42 * s, cy - 0.24 * s, 0.84 * s, 0.18 * s, 0.05 * s), shade(col, 0.08), s, depth=0.03, steps=6)
    rib = c.get("gold", "#FFD166")
    r3.pen(rect(cx - 0.05 * s, cy - 0.24 * s, 0.1 * s, 0.64 * s), fill=rib)
    for sx in (-1, 1):
        r3.part(ellipse(cx + sx * 0.13 * s, cy - 0.31 * s, 0.13 * s, 0.08 * s, sx * 0.4), rib, s, depth=0.02, steps=5, gloss=False)
    return "gift box"


def o_trophy(r3, cx, cy, s, c, rng):
    gold = c.get("gold", "#F4B400")
    for sx in (-1, 1):
        r3.tube([(cx + sx * 0.2 * s, cy - 0.3 * s), (cx + sx * 0.36 * s, cy - 0.28 * s), (cx + sx * 0.32 * s, cy - 0.1 * s), (cx + sx * 0.18 * s, cy - 0.02 * s)], 0.05 * s, gold, s * 0.3)
    cup = Path().M(cx - 0.26 * s, cy - 0.38 * s).L(cx + 0.26 * s, cy - 0.38 * s).C(cx + 0.26 * s, cy - 0.05 * s, cx + 0.12 * s, cy + 0.08 * s, cx, cy + 0.08 * s)
    cup.C(cx - 0.12 * s, cy + 0.08 * s, cx - 0.26 * s, cy - 0.05 * s, cx - 0.26 * s, cy - 0.38 * s).Z()
    r3.part(rect(cx - 0.05 * s, cy + 0.05 * s, 0.1 * s, 0.18 * s), shade(gold, -0.1), s, depth=0.02, steps=4, gloss=False)
    r3.part(rounded_rect(cx - 0.2 * s, cy + 0.22 * s, 0.4 * s, 0.14 * s, 0.03 * s), c["a"], s, depth=0.04, steps=5)
    r3.part(cup, gold, s)
    return "trophy"


def o_play(r3, cx, cy, s, c, rng):
    r3.part(rounded_rect(cx - 0.44 * s, cy - 0.32 * s, 0.88 * s, 0.64 * s, 0.18 * s), c.get("red", "#FF4D6D"), s)
    r3.part(polygon([(cx - 0.1 * s, cy - 0.15 * s), (cx + 0.17 * s, cy), (cx - 0.1 * s, cy + 0.15 * s)]), "#FFFFFF", s, depth=0.02, steps=4, gloss=False)
    return "play button"


def o_bell(r3, cx, cy, s, c, rng):
    col = c.get("gold", "#FFC300")
    p = Path().M(cx - 0.34 * s, cy + 0.2 * s).C(cx - 0.26 * s, cy + 0.1 * s, cx - 0.28 * s, cy - 0.38 * s, cx, cy - 0.38 * s)
    p.C(cx + 0.28 * s, cy - 0.38 * s, cx + 0.26 * s, cy + 0.1 * s, cx + 0.34 * s, cy + 0.2 * s).Z()
    r3.part(ellipse(cx, cy + 0.27 * s, 0.08 * s, 0.08 * s), shade(col, -0.15), s, depth=0.02, steps=4, gloss=False)
    r3.part(p, col, s)
    r3.part(ellipse(cx + 0.3 * s, cy - 0.3 * s, 0.1 * s, 0.1 * s), c.get("red", "#FF4D6D"), s, depth=0.02, steps=4, gloss=False)
    return "notification bell"


def o_gear(r3, cx, cy, s, c, rng):
    pts = []
    for k in range(48):
        a = k * 2 * math.pi / 48
        r = 0.42 if (k // 3) % 2 == 0 else 0.32
        pts.append((cx + r * s * math.cos(a), cy + r * s * math.sin(a)))
    r3.part(polygon(pts), "#9AA5B4" if rng.random() < 0.5 else c["a"], s)
    r3.part(ellipse(cx, cy, 0.13 * s, 0.13 * s), r3.bg, s, depth=0.0, steps=3, gloss=False, flat=True)
    return "gear"


def o_pig(r3, cx, cy, s, c, rng):
    pink = "#FF9EBB"
    for sx in (-1, 1):
        r3.part(rounded_rect(cx + sx * 0.18 * s - 0.05 * s, cy + 0.18 * s, 0.1 * s, 0.16 * s, 0.04 * s), shade(pink, -0.1), s, depth=0.02, steps=4, gloss=False)
    r3.part(polygon([(cx - 0.2 * s, cy - 0.22 * s), (cx - 0.1 * s, cy - 0.42 * s), (cx - 0.02 * s, cy - 0.26 * s)]), shade(pink, -0.05), s, depth=0.02, steps=4, gloss=False)
    r3.part(ellipse(cx, cy, 0.42 * s, 0.32 * s), pink, s)
    r3.part(ellipse(cx + 0.36 * s, cy + 0.02 * s, 0.1 * s, 0.08 * s), shade(pink, -0.08), s, depth=0.02, steps=4, gloss=False)
    r3.pen(circle(cx + 0.18 * s, cy - 0.08 * s, 0.03 * s), fill="#3A2A33")
    r3.pen(rounded_rect(cx - 0.1 * s, cy - 0.3 * s, 0.2 * s, 0.04 * s, 0.02 * s), fill=shade(pink, -0.4))
    r3.part(ellipse(cx - 0.02 * s, cy - 0.44 * s, 0.1 * s, 0.1 * s), c.get("gold", "#F4B400"), s, depth=0.02, steps=5)
    return "piggy bank"


def o_search(r3, cx, cy, s, c, rng):
    r3.tube([(cx + 0.12 * s, cy + 0.12 * s), (cx + 0.38 * s, cy + 0.38 * s)], 0.12 * s, c["a"], s)
    pts = [(cx - 0.08 * s + 0.26 * s * math.cos(k * math.pi / 18), cy - 0.08 * s + 0.26 * s * math.sin(k * math.pi / 18)) for k in range(37)]
    r3.tube(pts, 0.09 * s, "#B8C0CC", s)
    r3.pen(circle(cx - 0.08 * s, cy - 0.08 * s, 0.21 * s), fill=mix("#BDE0FE", r3.bg, 0.3))
    r3.pen(ellipse(cx - 0.15 * s, cy - 0.15 * s, 0.06 * s, 0.03 * s, -0.7), fill="#FFFFFF")
    return "magnifying glass"


OBJECTS = {"coin": o_coin, "coins": o_coins, "wallet": o_wallet, "card": o_card, "shield": o_shield, "lock": o_lock, "rocket": o_rocket,
           "chat": o_chat, "chart": o_chart, "cloud": o_cloud, "heart": o_heart, "star": o_star, "bulb": o_bulb, "mail": o_mail,
           "pin": o_pin, "gift": o_gift, "trophy": o_trophy, "play": o_play, "bell": o_bell, "gear": o_gear, "pig": o_pig,
           "search": o_search}
THEMES = {"finance": ["coin", "coins", "wallet", "card", "chart", "pig", "shield", "lock", "trophy", "gift", "bell", "search"],
          "tech": ["cloud", "rocket", "shield", "lock", "gear", "chat", "mail", "bulb", "search", "play", "bell", "chart"],
          "social": ["heart", "chat", "star", "play", "bell", "mail", "pin", "gift", "search", "bulb", "trophy", "cloud"],
          "business": ["chart", "rocket", "bulb", "trophy", "card", "chat", "mail", "gear", "pin", "star", "coin", "shield"]}
SCHEMES = [{"bg": "#EEF2FF", "a": "#6C63FF", "b": "#4CC9F0", "c": "#F72585", "gold": "#FFC300", "red": "#FF4D6D", "name": "Purple and Blue"},
           {"bg": "#FFF4EC", "a": "#FF7A59", "b": "#2EC4B6", "c": "#5E60CE", "gold": "#FFB703", "red": "#EF476F", "name": "Coral and Teal"},
           {"bg": "#EAF8F1", "a": "#06D6A0", "b": "#118AB2", "c": "#FFD166", "gold": "#FFC300", "red": "#EF476F", "name": "Green and Blue"},
           {"bg": "#F3F0FF", "a": "#9B5DE5", "b": "#00BBF9", "c": "#F15BB5", "gold": "#FEE440", "red": "#F15BB5", "name": "Violet and Cyan"},
           {"bg": "#101828", "a": "#7C5CFF", "b": "#22D3EE", "c": "#F472B6", "gold": "#FBBF24", "red": "#FB7185", "name": "Dark Neon"},
           {"bg": "#FDF6E3", "a": "#2A9D8F", "b": "#264653", "c": "#E76F51", "gold": "#E9C46A", "red": "#E76F51", "name": "Teal and Sand"},
           {"bg": "#FFF0F3", "a": "#FF5D8F", "b": "#FFB3C6", "c": "#7B2CBF", "gold": "#FFD60A", "red": "#FF4D6D", "name": "Pink and Purple"},
           {"bg": "#E8F1FF", "a": "#3A86FF", "b": "#8338EC", "c": "#06D6A0", "gold": "#FFBE0B", "red": "#FF006E", "name": "Bright Blue"},
           {"bg": "#F1F7EE", "a": "#52B788", "b": "#2D6A4F", "c": "#F4A261", "gold": "#E9C46A", "red": "#E76F51", "name": "Fresh Green"},
           {"bg": "#FFF7E6", "a": "#FF8800", "b": "#FFB703", "c": "#219EBC", "gold": "#FFC300", "red": "#E63946", "name": "Orange and Yellow"},
           {"bg": "#0B132B", "a": "#5BC0BE", "b": "#3A506B", "c": "#F25F5C", "gold": "#FFE066", "red": "#F25F5C", "name": "Navy and Aqua"},
           {"bg": "#F4F4F6", "a": "#2B2D42", "b": "#8D99AE", "c": "#EF233C", "gold": "#FFC300", "red": "#EF233C", "name": "Monochrome Gray"},
           {"bg": "#1A1423", "a": "#E0AAFF", "b": "#9D4EDD", "c": "#FF9E00", "gold": "#FFD60A", "red": "#FF4D6D", "name": "Purple Night"},
           {"bg": "#EFF7F6", "a": "#00A6A6", "b": "#0B7A75", "c": "#FF7F51", "gold": "#F7B538", "red": "#E63946", "name": "Teal and Orange"}]


def _scheme(rng, pal):
    """A built-in scheme, or now and then one taken from the design's palette."""
    if pal is not None and rng.random() < 0.35 and len(pal.colors) >= 3:
        from .palettes import color_name
        from .core import contrast
        cols = sorted(pal.colors, key=lambda c: -contrast(c, pal.bg))[:3]
        rng.shuffle(cols)
        bg = pal.bg
        nm = " and ".join(dict.fromkeys(color_name(c).title() for c in cols[:2]))
        return {"bg": bg, "a": cols[0], "b": cols[1], "c": cols[2], "gold": "#FFC300", "red": "#FF4D6D", "name": nm}
    return dict(rng.choice(SCHEMES))


def _bg(pen, W, H, sch, rng):
    bg = sch["bg"]
    top = mix(bg, "#FFFFFF", 0.4) if luminance(bg) > 0.4 else mix(bg, sch["a"], 0.25)
    n = 30
    for k in range(n):
        pen(rect(0, H * k / n, W, H - H * k / n), fill=mix(top, bg, k / n))


def icons_3d(rng, W, H, pal):
    theme = rng.choice(list(THEMES))
    sch = _scheme(rng, pal)
    doc = Doc(W, H, sch["bg"])
    pen = Pen(doc)
    _bg(pen, W, H, sch, rng)
    r3 = R3(pen, sch["bg"])
    s = min(W, H)
    if W == H:
        cols, rows = rng.choice([(2, 2), (3, 3), (3, 3), (4, 4)])
    elif W > H:
        cols, rows = rng.choice([(3, 2), (4, 3), (4, 3), (5, 3)])
    else:
        cols, rows = rng.choice([(2, 3), (3, 4), (3, 4), (3, 5)])
    n = cols * rows
    m = s * 0.05
    gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
    keys = THEMES[theme][:]
    rng.shuffle(keys)
    while len(keys) < n:                                    # bigger sheets borrow objects from the other themes
        k = rng.choice(list(OBJECTS))
        if k not in keys:
            keys.append(k)
    names = []
    tile = rng.choice([None, None, "square", "circle"])
    for i, k in enumerate(keys[:n]):
        cx, cy = m + gw * (i % cols + 0.5), m + gh * (i // cols + 0.5)
        sz = min(gw, gh) * 0.62
        if tile:
            tc = "#FFFFFF" if luminance(sch["bg"]) > 0.4 else mix(sch["bg"], "#FFFFFF", 0.08)
            r3.shadow(cx, cy + sz * 0.62, sz * 0.5, sz * 0.08)
            shape = (rounded_rect(cx - sz * 0.62, cy - sz * 0.62, sz * 1.24, sz * 1.24, sz * 0.28) if tile == "square"
                     else ellipse(cx, cy, sz * 0.64, sz * 0.64))
            r3.part(shape, tc, sz, depth=0.05, gloss=False, steps=16)
            sz *= 0.78
        else:
            r3.shadow(cx, cy + sz * 0.55, sz * 0.38, sz * 0.07)
        names.append(OBJECTS[k](r3, cx, cy, sz, sch, rng))
    full = (f"3D {theme.title()} Icons Set, {len(names)} Glossy Cartoon Objects with {_join([x.title() for x in names[:3]])}, "
            f"{sch['name']} Render Style Vector Illustrations for Apps, Web and Presentations")
    shorts = [f"3D {theme.title()} Icons Set with Glossy Objects", f"3D {theme.title()} Icons Set", "3D Icons Set"]
    desc = f"Set of {len(names)} glossy 3D style {theme} icons in {sch['name'].lower()}: {', '.join(names)}."
    return doc, {"kind": "ornament", "style": "icons_3d", "subject": f"3D {theme.title()} Icons", "motifs": names[:6],
                 "tags": ["3d icon", "3d render", "3d illustration", "glossy", "cartoon", "icon set", "ui", "app icons", "plastic",
                          "inflated", theme, "minimal 3d", "trendy"] + names[:6], "colors": [sch["bg"], sch["a"], sch["b"], sch["gold"]],
                 "bg": sch["bg"], "size_class": "design_elements", "title_parts": (full, shorts, desc),
                 "must": ["3d icons", "3d render", theme], "generic_key": "logo"}


def hero_3d(rng, W, H, pal):
    theme = rng.choice(list(THEMES))
    sch = _scheme(rng, pal)
    doc = Doc(W, H, sch["bg"])
    pen = Pen(doc)
    _bg(pen, W, H, sch, rng)
    r3 = R3(pen, sch["bg"])
    s = min(W, H)
    for _ in range(rng.randint(3, 5)):                 # soft blobs behind
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.2, 0.4)
        col = rng.choice([sch["a"], sch["b"], sch["c"]])
        for k in range(18):
            pen(circle(x, y, r * (1 - k / 18)), fill=mix(sch["bg"], col, 0.04 + 0.16 * (k / 18) ** 1.2))
    keys = THEMES[theme][:]
    rng.shuffle(keys)
    side = W > H * 1.2
    cx, cy = (W * 0.62, H * 0.52) if side else (W / 2, H * 0.5)
    big = s * 0.42
    r3.shadow(cx, cy + big * 0.6, big * 0.45, big * 0.08)
    main = OBJECTS[keys[0]](r3, cx, cy, big, sch, rng)
    around = []
    spots = [(-0.55, -0.45), (0.55, -0.5), (-0.62, 0.35), (0.6, 0.38), (0.0, -0.75)]
    rng.shuffle(spots)
    for (dx, dy), k in zip(spots[:rng.randint(3, 5)], keys[1:]):
        sz = big * rng.uniform(0.28, 0.4)
        x, y = cx + dx * big * 1.25, cy + dy * big * 1.05
        if 0 < x - sz / 2 and x + sz / 2 < W and 0 < y - sz / 2 and y + sz / 2 < H:
            around.append(OBJECTS[k](r3, x, y, sz, sch, rng))
    full = (f"3D {main.title()} Illustration with Floating {_join([a.title() for a in around[:3]]) if around else 'Objects'}, "
            f"{sch['name']} {theme.title()} Concept {'Banner with Copy Space' if side else 'Composition'}, Glossy Render Style Vector")
    shorts = [f"3D {main.title()} {theme.title()} Concept Illustration", f"3D {main.title()} Illustration", "3D Illustration"]
    desc = f"Glossy 3D style {main} with floating {', '.join(around)} on a {sch['name'].lower()} background{', with copy space' if side else ''}."
    return doc, {"kind": "background" if side else "ornament", "style": "hero_3d", "subject": f"3D {main.title()} Illustration",
                 "motifs": [main] + around[:4], "tags": ["3d", "3d render", "3d illustration", "concept", "floating", "glossy", theme,
                                                         "banner", "hero image", "landing page", "cartoon", "minimal 3d"] + ([main] + around)[:5],
                 "colors": [sch["bg"], sch["a"], sch["b"], sch["gold"]], "bg": sch["bg"], "size_class": "design_elements",
                 "title_parts": (full, shorts, desc), "must": ["3d illustration", "3d render", theme], "generic_key": "logo"}


# ------------------------------------------------------------------ 3D geometric shapes
def _sphere(pen, cx, cy, r, col, bg, n=26):
    lx, ly = cx - r * 0.35, cy - r * 0.4
    dark = shade(col, -0.35)
    for k in range(n):
        t = k / n
        rr = r * (1 - t * 0.85)
        x = cx + (lx - cx) * t
        y = cy + (ly - cy) * t
        pen(circle(x, y, rr), fill=mix(dark, mix(col, "#FFFFFF", 0.55), t ** 0.9))


def _cube(pen, cx, cy, r, col):
    h = r * 0.58
    top = [(cx, cy - r), (cx + r * 0.87, cy - r * 0.5), (cx, cy), (cx - r * 0.87, cy - r * 0.5)]
    left = [(cx - r * 0.87, cy - r * 0.5), (cx, cy), (cx, cy + r), (cx - r * 0.87, cy + r * 0.5)]
    right = [(cx, cy), (cx + r * 0.87, cy - r * 0.5), (cx + r * 0.87, cy + r * 0.5), (cx, cy + r)]
    for face, f0, f1 in ((left, -0.05, -0.2), (right, -0.25, -0.4), (top, 0.25, 0.08)):
        n = 10
        for k in range(n):                                  # banded gradient across each face
            t0, t1 = k / n, (k + 1) / n
            a, b, c2, d = face
            q = [(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1),
                 (d[0] + (c2[0] - d[0]) * t1, d[1] + (c2[1] - d[1]) * t1), (d[0] + (c2[0] - d[0]) * t0, d[1] + (c2[1] - d[1]) * t0)]
            pen(polygon(q), fill=shade(col, f0 + (f1 - f0) * (k + 0.5) / n))


def _torus(pen, cx, cy, R, r, col, bg):
    n = 120
    order = sorted(range(n), key=lambda k: math.sin(k * 2 * math.pi / n))   # far side first
    for k in order:
        a = k * 2 * math.pi / n
        x, y = cx + R * math.cos(a), cy + R * 0.45 * math.sin(a)
        _sphere(pen, x, y, r, col, bg, n=9)


def _cylinder(pen, cx, cy, r, h, col):
    n = 16
    for k in range(n):                                       # body as vertical bands, darker at the edges
        x0 = cx - r + 2 * r * k / n
        t = (k + 0.5) / n
        light = 0.25 - abs(t - 0.35) * 0.9
        pen(rect(x0, cy - h / 2, 2 * r / n + 1, h), fill=shade(col, light))
    pen(ellipse(cx, cy + h / 2, r, r * 0.3), fill=shade(col, -0.25))
    for k in range(n):
        t = k / n
        pen(rect(cx - r + 2 * r * t, cy + h / 2 - 1, 2 * r / n + 1, 2), fill=shade(col, -0.2))
    pen(ellipse(cx, cy - h / 2, r, r * 0.3), fill=mix(col, "#FFFFFF", 0.35))


def _cone(pen, cx, cy, r, h, col):
    n = 16
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        t = (t0 + t1) / 2
        light = 0.25 - abs(t - 0.35) * 0.9
        pen(polygon([(cx, cy - h / 2), (cx - r + 2 * r * t0, cy + h / 2), (cx - r + 2 * r * t1, cy + h / 2)]), fill=shade(col, light))
    pen(ellipse(cx, cy + h / 2, r, r * 0.25), fill=shade(col, -0.2))


def shapes_3d(rng, W, H, pal):
    sch = _scheme(rng, pal)
    doc = Doc(W, H, sch["bg"])
    pen = Pen(doc)
    _bg(pen, W, H, sch, rng)
    s = min(W, H)
    cols = [sch["a"], sch["b"], sch["c"], sch["gold"]]
    placed = []
    kinds_used = []
    for _ in range(rng.randint(7, 11)):
        for _t in range(40):
            r = s * rng.uniform(0.06, 0.16)
            x, y = rng.uniform(r, W - r), rng.uniform(r, H - r)
            if all(math.hypot(x - a, y - b) > (r + c) * 1.05 for a, b, c in placed):
                placed.append((x, y, r))
                break
    placed.sort(key=lambda p: p[1])
    for x, y, r in placed:
        k = rng.choice(["sphere", "sphere", "cube", "torus", "cylinder", "cone"])
        col = rng.choice(cols)
        R3(pen, sch["bg"]).shadow(x, y + r * 1.15, r * 0.7, r * 0.12)
        if k == "sphere":
            _sphere(pen, x, y, r, col, sch["bg"])
        elif k == "cube":
            _cube(pen, x, y, r, col)
        elif k == "torus":
            _torus(pen, x, y, r * 0.75, r * 0.28, col, sch["bg"])
        elif k == "cylinder":
            _cylinder(pen, x, y, r * 0.6, r * 1.2, col)
        else:
            _cone(pen, x, y, r * 0.7, r * 1.4, col)
        kinds_used.append(k)
    kinds = list(dict.fromkeys(kinds_used))
    words = {"sphere": "Spheres", "cube": "Cubes", "torus": "Torus Rings", "cylinder": "Cylinders", "cone": "Cones"}
    full = (f"Abstract 3D Geometric Shapes Background, Floating {_join([words[k] for k in kinds[:4]])} in {sch['name']}, "
            f"Modern Render Style Vector Composition for Banners and Presentations")
    shorts = ["Abstract 3D Geometric Shapes Background", "3D Geometric Shapes Background", "3D Shapes"]
    desc = f"Floating 3D style geometric shapes ({', '.join(words[k].lower() for k in kinds)}) in {sch['name'].lower()}, with soft shadows."
    return doc, {"kind": "background", "style": "shapes_3d", "subject": "3D Geometric Shapes", "motifs": [words[k].lower() for k in kinds],
                 "tags": ["3d shapes", "geometric", "abstract", "3d render", "spheres", "floating", "modern", "minimal", "primitive shapes",
                          "composition", "background", "colorful"], "colors": [sch["bg"]] + cols, "bg": sch["bg"],
                 "size_class": "large_digital", "title_parts": (full, shorts, desc), "must": ["3d shapes", "abstract background", "geometric"],
                 "generic_key": "geometric"}


STYLES = {"icons_3d": "3D icon sets (finance, tech, social, business)", "hero_3d": "3D hero illustration / banner",
          "shapes_3d": "3D geometric shapes"}
GENERATORS = {"icons_3d": icons_3d, "hero_3d": hero_3d, "shapes_3d": shapes_3d}

from . import trend26 as _t26      # noqa: E402  2026 trend picks
STYLES.update(_t26.THREE_D_STYLES)
GENERATORS.update(_t26.THREE_D)
