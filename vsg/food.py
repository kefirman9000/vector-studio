"""Food and drink: tossed food doodles, coffee shop background and fresh fruit slices. Flat colors only."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix
from .params import S, count, spacing, blocked

STYLES = {
    "doodles": "Food doodles",
    "coffee": "Coffee shop",
    "fruits": "Fruit slices",
    "sweets": "Sweets and desserts",
    "fastfood": "Burgers, tacos and sushi",
}


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["food", "menu", "restaurant", "cafe", "delicious"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 7, "ss_categories": ["Food and drink", "Backgrounds/Textures"]}


def _toss(rng, W, H, cell, cap=400):
    from .layout import points
    pts, tilt, _ = points(rng, W, H, cell, cap)
    return [(x, y, tilt) for x, y in pts]


def _rot(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)


# --- food items, each drawn in a box about s wide, centered on x, y, rotated by a
def donut(doc, rng, x, y, s, a):
    T = _rot(x, y, a)
    icing = rng.choice(["#FF8FB1", "#8D5524", "#FFE082", "#B39DDB", "#80DEEA"])
    doc.add("Food", Shape(circle(x, y, s * 0.48), fill="#E0A458"))
    doc.add("Food", Shape(smooth_closed([T(s * 0.42 * math.cos(t) * (1 + 0.06 * math.sin(t * 7)), s * 0.42 * math.sin(t) * (1 + 0.06 * math.sin(t * 7)))
                                         for t in [k * math.tau / 24 for k in range(24)]]), fill=icing))
    doc.add("Food", Shape(circle(x, y, s * 0.15), fill="#E0A458"))
    doc.add("Food", Shape(circle(x, y, s * 0.1), fill=doc.background))
    for _ in range(9):
        t, r = rng.uniform(0, math.tau), s * rng.uniform(0.2, 0.36)
        b = rng.uniform(0, math.pi)
        px, py = x + math.cos(t) * r, y + math.sin(t) * r
        doc.add("Food", Shape(polygon([(px - math.cos(b) * s * 0.04, py - math.sin(b) * s * 0.04), (px + math.cos(b) * s * 0.04, py + math.sin(b) * s * 0.04)],
                                      closed=False), stroke=rng.choice(["#FFFFFF", "#4FC3F7", "#FFD54F", "#81C784", "#E57373"]), width=s * 0.03, cap="round"))


def pizza(doc, rng, x, y, s, a):
    T = _rot(x, y, a)
    doc.add("Food", Shape(smooth_closed([T(-s * 0.45, -s * 0.38), T(0, -s * 0.48), T(s * 0.45, -s * 0.38), T(s * 0.4, -s * 0.28), T(0, s * 0.5),
                                         T(-s * 0.4, -s * 0.28)], tension=0.3), fill="#FFCA28"))
    doc.add("Food", Shape(smooth_closed([T(-s * 0.47, -s * 0.36), T(0, -s * 0.5), T(s * 0.47, -s * 0.36), T(s * 0.42, -s * 0.24), T(0, -s * 0.34),
                                         T(-s * 0.42, -s * 0.24)], tension=0.6), fill="#D7893B"))
    for u, v in ((-0.15, -0.12), (0.14, -0.08), (0.0, 0.12), (-0.05, 0.3)):
        doc.add("Food", Shape(circle(*T(u * s, v * s), s * 0.07), fill="#E53935"))
    doc.add("Food", Shape(smooth_closed([T(0.2 * s, 0.05 * s), T(0.25 * s, 0.15 * s), T(0.12 * s, 0.14 * s)], tension=0.6), fill="#43A047"))


def watermelon(doc, rng, x, y, s, a):
    T = _rot(x, y, a)
    arc = lambda r: [T(r * math.cos(t), r * math.sin(t) - s * 0.15) for t in [k * math.pi / 16 for k in range(17)]]
    doc.add("Food", Shape(polygon(arc(s * 0.5)), fill="#43A047"))
    doc.add("Food", Shape(polygon(arc(s * 0.44)), fill="#E8F5E9"))
    doc.add("Food", Shape(polygon(arc(s * 0.4)), fill="#EF5350"))
    for k in range(5):
        t = math.pi * (0.2 + 0.15 * k)
        doc.add("Food", Shape(ellipse(*T(s * 0.22 * math.cos(t), s * 0.22 * math.sin(t) - s * 0.1), s * 0.025, s * 0.04, a + t), fill="#3E2723"))


def lemon(doc, rng, x, y, s, a):
    col, pith = rng.choice([("#FFD54F", "#FFF8E1"), ("#9CCC65", "#F1F8E9"), ("#FFA726", "#FFF3E0"), ("#F06292", "#FCE4EC")])
    doc.add("Food", Shape(circle(x, y, s * 0.45), fill=shade(col, -0.12)))
    doc.add("Food", Shape(circle(x, y, s * 0.4), fill=pith))
    for k in range(8):
        t0 = a + k * math.tau / 8
        pts = [(x, y)] + [(x + math.cos(t0 + q) * s * 0.35, y + math.sin(t0 + q) * s * 0.35) for q in (0.1, 0.39, 0.68)]
        doc.add("Food", Shape(smooth_closed(pts, tension=0.5), fill=col))


def coffee_cup(doc, rng, x, y, s, a, col=None):
    col = col or rng.choice(["#FFFFFF", "#FFCCBC", "#B3E5FC", "#C8E6C9", "#F8BBD0"])
    doc.add("Food", Shape(smooth_open([(x + s * 0.28, y - s * 0.12), (x + s * 0.48, y - s * 0.05), (x + s * 0.28, y + s * 0.15)]),
                          stroke=shade(col, -0.2), width=s * 0.06, cap="round"))
    doc.add("Food", Shape(smooth_closed([(x - s * 0.35, y - s * 0.25), (x + s * 0.35, y - s * 0.25), (x + s * 0.25, y + s * 0.3), (x - s * 0.25, y + s * 0.3)],
                                        tension=0.2), fill=col))
    doc.add("Food", Shape(ellipse(x, y - s * 0.25, s * 0.35, s * 0.08), fill="#6D4C41"))
    doc.add("Food", Shape(ellipse(x, y + s * 0.35, s * 0.45, s * 0.07), fill=shade(col, -0.12)))
    for k in (-1, 1):
        doc.add("Steam", Shape(smooth_open([(x + k * s * 0.1, y - s * 0.38), (x + k * s * 0.1 + s * 0.05, y - s * 0.5), (x + k * s * 0.1, y - s * 0.62)]),
                               stroke="#BCAAA4", width=s * 0.04, cap="round"))


def icecream(doc, rng, x, y, s, a):
    T = _rot(x, y, a)
    doc.add("Food", Shape(polygon([T(-s * 0.2, -s * 0.02), T(s * 0.2, -s * 0.02), T(0, s * 0.5)]), fill="#E0A458"))
    for k in range(3):
        doc.add("Food", Shape(polygon([T(-s * 0.16 + k * s * 0.12, -s * 0.02), T(-s * 0.04 + k * s * 0.06, s * 0.3)], closed=False),
                              stroke="#C88A44", width=s * 0.02))
    for k, (u, v, r) in enumerate(((0, -0.2, 0.22), (-0.08, -0.4, 0.17))):
        doc.add("Food", Shape(circle(*T(u * s, v * s), r * s), fill=rng.choice(["#FF8FB1", "#FFF3E0", "#A1887F", "#AED581", "#FFE082"])))
    doc.add("Food", Shape(circle(*T(0.05 * s, -0.58 * s), s * 0.06), fill="#E53935"))


def cupcake(doc, rng, x, y, s, a):
    cup = rng.choice(["#4FC3F7", "#F06292", "#FFB74D", "#9575CD"])
    doc.add("Food", Shape(polygon([(x - s * 0.3, y), (x + s * 0.3, y), (x + s * 0.22, y + s * 0.4), (x - s * 0.22, y + s * 0.4)]), fill=cup))
    for k in range(4):
        xx = x - s * 0.2 + k * s * 0.13
        doc.add("Food", Shape(polygon([(xx, y), (xx * 0.85 + x * 0.15, y + s * 0.4)], closed=False), stroke=shade(cup, -0.15), width=s * 0.025))
    frost = rng.choice(["#FFF3E0", "#F8BBD0", "#D1C4E9", "#B2EBF2"])
    for u, v, r in ((-0.18, -0.02, 0.17), (0.18, -0.02, 0.17), (0, -0.12, 0.22), (0, -0.3, 0.14)):
        doc.add("Food", Shape(circle(x + u * s, y + v * s, r * s), fill=frost))
    doc.add("Food", Shape(circle(x, y - s * 0.46, s * 0.07), fill="#E53935"))


def croissant(doc, rng, x, y, s, a):
    T = _rot(x, y, a)
    for k, w in enumerate((0.16, 0.22, 0.26, 0.22, 0.16)):
        t = math.pi * (1.15 + 0.175 * k)
        cx, cy = T(math.cos(t) * s * 0.3, math.sin(t) * s * 0.3 + s * 0.25)
        doc.add("Food", Shape(ellipse(cx, cy, w * s, w * s * 0.7, a + t + math.pi / 2), fill="#E0A458" if k % 2 else "#D18A3A"))


def burger(doc, rng, x, y, s, a):
    T = _rot(x, y, a)
    doc.add("Food", Shape(smooth_closed([T(-s * 0.44, -s * 0.05), T(-s * 0.35, -s * 0.32), T(0, -s * 0.42), T(s * 0.35, -s * 0.32),
                                         T(s * 0.44, -s * 0.05)], tension=0.8), fill="#E0A458"))
    for u in (-0.2, 0.0, 0.18, -0.08, 0.1):
        doc.add("Food", Shape(ellipse(*T(u * s, -s * 0.25 + abs(u) * s * 0.3), s * 0.025, s * 0.015, a), fill="#FFF3D6"))
    doc.add("Food", Shape(smooth_closed([T(-s * 0.48, -s * 0.02), T(-s * 0.3, s * 0.06), T(-s * 0.1, -s * 0.01), T(s * 0.1, s * 0.06),
                                         T(s * 0.3, -s * 0.01), T(s * 0.48, s * 0.05), T(s * 0.46, -s * 0.07), T(-s * 0.46, -s * 0.07)], tension=0.6),
                          fill="#66BB6A"))
    doc.add("Food", Shape(polygon([T(-s * 0.42, s * 0.02), T(s * 0.42, s * 0.02), T(s * 0.3, s * 0.12), T(-s * 0.3, s * 0.12)]), fill="#FFCA28"))
    doc.add("Food", Shape(smooth_closed([T(-s * 0.43, s * 0.06), T(s * 0.43, s * 0.06), T(s * 0.43, s * 0.2), T(-s * 0.43, s * 0.2)], tension=0.3),
                          fill="#6D4C41"))
    doc.add("Food", Shape(smooth_closed([T(-s * 0.42, s * 0.2), T(s * 0.42, s * 0.2), T(s * 0.36, s * 0.32), T(-s * 0.36, s * 0.32)], tension=0.4),
                          fill="#D18A3A"))


def taco(doc, rng, x, y, s, a):
    T = _rot(x, y, a)
    arc = lambda r, v: [T(r * math.cos(t), r * math.sin(t) * -1 + v) for t in [math.pi * k / 16 for k in range(17)]]
    for col, dv in (("#66BB6A", -0.12), ("#E53935", -0.08), ("#FFCA28", -0.03)):
        doc.add("Food", Shape(smooth_closed(arc(s * 0.4, s * (0.2 + dv)), tension=0.6), fill=col))
    doc.add("Food", Shape(polygon(arc(s * 0.46, s * 0.2)[::-1] + [T(s * 0.46, s * 0.2)]), fill="#F4B860"))
    doc.add("Food", Shape(polygon(arc(s * 0.38, s * 0.2) + [T(-s * 0.38, s * 0.2)]), fill="#FBD38D"))


def avocado(doc, rng, x, y, s, a):
    T = _rot(x, y, a)
    shape = lambda k: smooth_closed([T(0, -s * 0.48 * k), T(s * 0.24 * k, -s * 0.2 * k), T(s * 0.33 * k, s * 0.15 * k), T(0, s * 0.42 * k),
                                     T(-s * 0.33 * k, s * 0.15 * k), T(-s * 0.24 * k, -s * 0.2 * k)], tension=0.9)
    doc.add("Food", Shape(shape(1.0), fill="#33691E"))
    doc.add("Food", Shape(shape(0.86), fill="#C5E1A5"))
    doc.add("Food", Shape(circle(*T(0, s * 0.1), s * 0.15), fill="#8D6E63"))
    doc.add("Food", Shape(circle(*T(-s * 0.04, s * 0.06), s * 0.04), fill="#BCAAA4"))


def strawberry(doc, rng, x, y, s, a):
    T = _rot(x, y, a)
    doc.add("Food", Shape(smooth_closed([T(0, s * 0.42), T(s * 0.32, -s * 0.05), T(s * 0.22, -s * 0.25), T(0, -s * 0.22), T(-s * 0.22, -s * 0.25),
                                         T(-s * 0.32, -s * 0.05)], tension=0.9), fill="#E53935"))
    for u, v in ((-0.12, -0.05), (0.1, -0.08), (0.0, 0.1), (-0.12, 0.18), (0.12, 0.16), (0.0, 0.3)):
        doc.add("Food", Shape(ellipse(*T(u * s, v * s), s * 0.02, s * 0.03, a), fill="#FFE082"))
    from .eco import leaf as _leaf
    for k in range(5):
        ang = a - math.pi / 2 + (k - 2) * 0.5
        doc.add("Food", Shape(_leaf(*T(0, -s * 0.22), s * 0.18, ang, 0.4), fill="#43A047"))


def cherries(doc, rng, x, y, s, a):
    T = _rot(x, y, a)
    doc.add("Food", Shape(smooth_open([T(-s * 0.18, s * 0.15), T(-s * 0.05, -s * 0.2), T(s * 0.05, -s * 0.38)]), stroke="#5D4037", width=s * 0.04, cap="round"))
    doc.add("Food", Shape(smooth_open([T(s * 0.2, s * 0.18), T(s * 0.12, -s * 0.15), T(s * 0.05, -s * 0.38)]), stroke="#5D4037", width=s * 0.04, cap="round"))
    for u, v in ((-0.18, 0.22), (0.2, 0.25)):
        doc.add("Food", Shape(circle(*T(u * s, v * s), s * 0.16), fill="#C62828"))
        doc.add("Food", Shape(circle(*T((u - 0.05) * s, (v - 0.05) * s), s * 0.04), fill="#EF9A9A"))
    from .eco import leaf as _leaf
    doc.add("Food", Shape(_leaf(*T(s * 0.05, -s * 0.36), s * 0.25, a - 0.3, 0.4), fill="#43A047"))


def sushi(doc, rng, x, y, s, a):
    doc.add("Food", Shape(circle(x, y, s * 0.36), fill="#263238"))
    doc.add("Food", Shape(circle(x, y, s * 0.3), fill="#FAFAFA"))
    for k in range(6):
        t = a + k * math.tau / 6
        doc.add("Food", Shape(circle(x + math.cos(t) * s * 0.2, y + math.sin(t) * s * 0.2, s * 0.025), fill="#E0E0E0"))
    doc.add("Food", Shape(circle(x, y, s * 0.13), fill=rng.choice(["#FF8A65", "#FF7043", "#81C784"])))
    doc.add("Food", Shape(circle(x + s * 0.06, y - s * 0.05, s * 0.05), fill="#A5D6A7"))


ITEMS = [donut, pizza, watermelon, lemon, coffee_cup, icecream, cupcake, croissant, burger, taco, avocado, strawberry, cherries, sushi]



def doodles(rng, W, H, pal):
    bg = rng.choice(["#FFF8E7", "#FDEBD3", "#E8F4F8", "#FFF0F3", "#F3EFE6", "#2B2D42"])
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.12, 0.17))
    for (x, y, tilt) in _toss(rng, W, H, cell):
        rng.choice(ITEMS)(doc, rng, x, y, cell * 0.85, rng.uniform(-0.6, 0.6) * tilt)
    return doc, _info("doodles", "Fast Food and Dessert Doodles", ["food doodles", "pizza", "donut", "ice cream", "watermelon"],
                      ["snacks", "fast food", "cartoon food", "summer food", "kitchen", "pattern"], ["#FFCA28", "#EF5350"], bg)


def coffee(rng, W, H, pal):
    bg = rng.choice(["#F3E5D8", "#EFE3D3", "#3E2723", "#F8F1E7", "#E8F0EA", "#F6E6E1", "#2B2522", "#EAE4F2"])
    doc = Doc(W, H, bg)
    dark = bg in ("#3E2723", "#2B2522")
    cell = S(min(W, H) * rng.uniform(0.12, 0.16))
    bean = "#8D6E63" if not dark else "#A1887F"
    for (x, y, tilt) in _toss(rng, W, H, cell * 0.8, 500):
        k = rng.random()
        if k < 0.35:
            coffee_cup(doc, rng, x, y, cell * 0.8, 0, rng.choice(["#FFFFFF", "#D7CCC8", "#FFCCBC"]))
        elif k < 0.75:   # coffee bean
            a = rng.uniform(0, math.pi) * tilt + 0.6 * (1 - tilt)
            s = cell * rng.uniform(0.18, 0.25)
            doc.add("Beans", Shape(ellipse(x, y, s, s * 0.68, a), fill=bean))
            doc.add("Beans", Shape(smooth_open([(x - math.cos(a) * s * 0.8, y - math.sin(a) * s * 0.8), (x + math.sin(a) * s * 0.15, y - math.cos(a) * s * 0.15),
                                                (x + math.cos(a) * s * 0.8, y + math.sin(a) * s * 0.8)]), stroke=shade(bean, -0.35), width=s * 0.12, cap="round"))
        else:
            croissant(doc, rng, x, y, cell * 0.7, rng.uniform(-0.5, 0.5) * tilt)
    return doc, _info("coffee", "Coffee Shop Background", ["coffee cups", "coffee beans", "croissant", "cafe", "espresso"],
                      ["coffee shop", "breakfast", "morning", "latte", "bakery", "menu design"], [bean, "#D7CCC8"], bg)


def fruits(rng, W, H, pal):
    bg = rng.choice(["#FFFDE7", "#E0F7FA", "#FCE4EC", "#F1F8E9", "#FFF3E0"])
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.13, 0.18))
    for (x, y, tilt) in _toss(rng, W, H, cell):
        k = rng.random()
        if k < 0.35:
            lemon(doc, rng, x, y, cell * 0.85, rng.uniform(0, 1))
        elif k < 0.5:
            rng.choice([strawberry, cherries, avocado])(doc, rng, x, y, cell * 0.85, rng.uniform(-0.5, 0.5) * tilt)
        elif k < 0.75:
            watermelon(doc, rng, x, y, cell * 0.85, rng.uniform(-0.8, 0.8) * tilt)
        else:   # leaves in between
            from .eco import leaf
            doc.add("Leaves", Shape(leaf(x, y, cell * 0.4, rng.uniform(0, math.tau)), fill=rng.choice(["#66BB6A", "#81C784", "#43A047"])))
    return doc, _info("fruits", "Fresh Summer Fruit Slices", ["citrus slices", "watermelon", "lemon", "orange", "lime"],
                      ["summer", "fresh fruit", "healthy", "juice", "tropical", "vitamins"], ["#FFD54F", "#EF5350"], bg)


def sweets(rng, W, H, pal):
    bg = rng.choice(["#FFF0F5", "#FDF6EC", "#EAF6FF", "#F5EFFF"])
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.13, 0.17))
    for (x, y, tilt) in _toss(rng, W, H, cell):
        rng.choice([donut, icecream, cupcake, donut, icecream])(doc, rng, x, y, cell * 0.85, rng.uniform(-0.4, 0.4) * tilt)
    return doc, _info("sweets", "Sweet Desserts Doodles", ["donuts", "cupcakes", "ice cream", "desserts", "sweets"],
                      ["bakery", "candy", "birthday", "party", "pastry", "sweet treats"], ["#FF8FB1", "#E0A458"], bg)


def fastfood(rng, W, H, pal):
    bg = rng.choice(["#FFF4E0", "#FFF8E7", "#FDECEA", "#EAF7F0", "#2B2D42"])
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.13, 0.17))
    for (x, y, tilt) in _toss(rng, W, H, cell):
        rng.choice([burger, taco, pizza, sushi, coffee_cup, burger, taco])(doc, rng, x, y, cell * 0.85, rng.uniform(-0.5, 0.5) * tilt)
    return doc, _info("fastfood", "Burgers, Tacos and Sushi Doodles", ["burger", "taco", "sushi", "pizza", "fast food"],
                      ["street food", "takeaway", "food delivery", "lunch", "snack bar", "diner"], ["#E0A458", "#66BB6A"], bg)


GENERATORS = {"doodles": doodles, "coffee": coffee, "fruits": fruits, "sweets": sweets, "fastfood": fastfood}
