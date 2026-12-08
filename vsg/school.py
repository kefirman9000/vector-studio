"""Back to school: tossed school supplies, a chalkboard of doodles and ABC blocks. Flat colors only."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, ellipse, smooth_closed, smooth_open, shade, mix
from .params import S, count, spacing, blocked
from .lettering import text

STYLES = {
    "supplies": "School supplies",
    "chalkboard": "Chalkboard doodles",
    "blocks": "ABC blocks and crayons",
}

BRIGHT = ["#EF5350", "#FFA726", "#FFEE58", "#66BB6A", "#42A5F5", "#AB47BC", "#26C6DA", "#EC407A"]


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["back to school", "education", "school", "learning", "classroom"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 8, "ss_categories": ["Education", "Backgrounds/Textures"]}


def _toss(rng, W, H, cell, cap=400):
    from .layout import points
    pts, tilt, _ = points(rng, W, H, cell, cap)
    return [(x, y, tilt) for x, y in pts]


def _R(x, y, a):
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)


def pencil(doc, rng, x, y, s, a, col):
    T = _R(x, y, a)
    w = s * 0.09
    doc.add("Items", Shape(polygon([T(-s * 0.5, -w), T(s * 0.25, -w), T(s * 0.25, w), T(-s * 0.5, w)]), fill=col))
    doc.add("Items", Shape(polygon([T(-s * 0.5, -w * 0.33), T(s * 0.25, -w * 0.33), T(s * 0.25, w * 0.33), T(-s * 0.5, w * 0.33)]), fill=shade(col, 0.15)))
    doc.add("Items", Shape(polygon([T(s * 0.25, -w), T(s * 0.46, 0), T(s * 0.25, w)]), fill="#F5D6A8"))
    doc.add("Items", Shape(polygon([T(s * 0.4, -w * 0.28), T(s * 0.46, 0), T(s * 0.4, w * 0.28)]), fill="#37474F"))
    doc.add("Items", Shape(polygon([T(-s * 0.58, -w), T(-s * 0.5, -w), T(-s * 0.5, w), T(-s * 0.58, w)]), fill="#B0BEC5"))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.58, -w), T(-s * 0.66, -w * 0.8), T(-s * 0.68, 0), T(-s * 0.66, w * 0.8), T(-s * 0.58, w)], tension=0.6),
                           fill="#F48FB1"))


def ruler(doc, rng, x, y, s, a, col):
    T = _R(x, y, a)
    h = s * 0.14
    doc.add("Items", Shape(polygon([T(-s * 0.5, -h), T(s * 0.5, -h), T(s * 0.5, h), T(-s * 0.5, h)]), fill=col))
    for k in range(1, 20):
        u = -s * 0.5 + k * s / 20
        L = h * (0.9 if k % 5 == 0 else 0.5)
        doc.add("Items", Shape(polygon([T(u, -h), T(u, -h + L)], closed=False), stroke=shade(col, -0.35), width=s * 0.008, cap="butt"))


def book(doc, rng, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(polygon([T(-s * 0.35, -s * 0.42), T(s * 0.35, -s * 0.42), T(s * 0.35, s * 0.42), T(-s * 0.35, s * 0.42)]), fill=col))
    doc.add("Items", Shape(polygon([T(-s * 0.35, -s * 0.42), T(-s * 0.25, -s * 0.42), T(-s * 0.25, s * 0.42), T(-s * 0.35, s * 0.42)]), fill=shade(col, -0.2)))
    doc.add("Items", Shape(polygon([T(-s * 0.1, -s * 0.2), T(s * 0.25, -s * 0.2), T(s * 0.25, -s * 0.05), T(-s * 0.1, -s * 0.05)]), fill=mix(col, "#FFFFFF", 0.7)))
    doc.add("Items", Shape(polygon([T(s * 0.35, s * 0.35), T(s * 0.31, s * 0.35), T(s * 0.31, -s * 0.38), T(s * 0.35, -s * 0.38)]), fill="#FFFFFF"))


def apple(doc, rng, x, y, s, a, col):
    col = rng.choice(["#E53935", "#7CB342", "#FFCA28"])
    doc.add("Items", Shape(smooth_closed([(x, y - s * 0.25), (x + s * 0.2, y - s * 0.34), (x + s * 0.4, y - s * 0.1), (x + s * 0.3, y + s * 0.3),
                                          (x + s * 0.1, y + s * 0.4), (x, y + s * 0.35), (x - s * 0.1, y + s * 0.4), (x - s * 0.3, y + s * 0.3),
                                          (x - s * 0.4, y - s * 0.1), (x - s * 0.2, y - s * 0.34)], tension=0.8), fill=col))
    doc.add("Items", Shape(polygon([(x, y - s * 0.25), (x + s * 0.03, y - s * 0.45)], closed=False), stroke="#6D4C41", width=s * 0.05, cap="round"))
    from .eco import leaf
    doc.add("Items", Shape(leaf(x + s * 0.02, y - s * 0.38, s * 0.25, -0.4, 0.4), fill="#43A047"))
    doc.add("Items", Shape(ellipse(x - s * 0.18, y - s * 0.08, s * 0.06, s * 0.1, 0.3), fill=mix(col, "#FFFFFF", 0.45)))


def paperplane(doc, rng, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(polygon([T(-s * 0.45, -s * 0.05), T(s * 0.45, -s * 0.3), T(-s * 0.1, s * 0.12)]), fill="#FFFFFF"))
    doc.add("Items", Shape(polygon([T(-s * 0.1, s * 0.12), T(s * 0.45, -s * 0.3), T(-s * 0.05, s * 0.35)]), fill="#CFD8DC"))
    doc.add("Items", Shape(polygon([T(-s * 0.1, s * 0.12), T(-s * 0.05, s * 0.35), T(-s * 0.15, s * 0.2)]), fill="#90A4AE"))


def scissors(doc, rng, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(polygon([T(-s * 0.05, -s * 0.02), T(s * 0.45, -s * 0.12), T(s * 0.45, -s * 0.06), T(0, s * 0.03)]), fill="#B0BEC5"))
    doc.add("Items", Shape(polygon([T(-s * 0.05, s * 0.02), T(s * 0.45, s * 0.12), T(s * 0.45, s * 0.06), T(0, -s * 0.03)]), fill="#CFD8DC"))
    for v in (-1, 1):
        doc.add("Items", Shape(ellipse(*T(-s * 0.25, v * s * 0.14), s * 0.16, s * 0.1, a), stroke=col, width=s * 0.06))
    doc.add("Items", Shape(circle(*T(0, 0), s * 0.03), fill="#37474F"))


def backpack(doc, rng, x, y, s, a, col):
    T = _R(x, y, a * 0.3)
    doc.add("Items", Shape(smooth_open([T(-s * 0.15, -s * 0.38), T(0, -s * 0.5), T(s * 0.15, -s * 0.38)]), stroke=shade(col, -0.3), width=s * 0.05, cap="round"))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.32, s * 0.42), T(-s * 0.34, -s * 0.15), T(-s * 0.2, -s * 0.38), T(s * 0.2, -s * 0.38), T(s * 0.34, -s * 0.15),
                                          T(s * 0.32, s * 0.42)], tension=0.5), fill=col))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.22, s * 0.38), T(-s * 0.22, s * 0.08), T(s * 0.22, s * 0.08), T(s * 0.22, s * 0.38)], tension=0.3), fill=shade(col, -0.15)))
    doc.add("Items", Shape(polygon([T(-s * 0.22, s * 0.16), T(s * 0.22, s * 0.16)], closed=False), stroke=shade(col, 0.3), width=s * 0.025))
    doc.add("Items", Shape(smooth_closed([T(-s * 0.3, -s * 0.12), T(0, -s * 0.24), T(s * 0.3, -s * 0.12), T(s * 0.3, -s * 0.05), T(-s * 0.3, -s * 0.05)], tension=0.4),
                           fill=shade(col, 0.2)))


def globe(doc, rng, x, y, s, a, col):
    doc.add("Items", Shape(polygon([(x - s * 0.22, y + s * 0.45), (x + s * 0.22, y + s * 0.45)], closed=False), stroke="#6D4C41", width=s * 0.06, cap="round"))
    doc.add("Items", Shape(polygon([(x, y + s * 0.45), (x, y + s * 0.32)], closed=False), stroke="#6D4C41", width=s * 0.05))
    doc.add("Items", Shape(smooth_open([(x - s * 0.36, y - s * 0.25), (x - s * 0.38, y + s * 0.05), (x - s * 0.15, y + s * 0.3), (x + s * 0.1, y + s * 0.34)]),
                           stroke="#B0BEC5", width=s * 0.04, cap="round"))
    doc.add("Items", Shape(circle(x, y - s * 0.02, s * 0.3), fill="#4FC3F7"))
    for u, v, r in ((-0.1, -0.1, 0.12), (0.12, 0.05, 0.09), (0.05, -0.18, 0.06)):
        doc.add("Items", Shape(ellipse(x + u * s, y + v * s, r * s, r * s * 0.7), fill="#66BB6A"))


def notebook(doc, rng, x, y, s, a, col):
    T = _R(x, y, a)
    doc.add("Items", Shape(polygon([T(-s * 0.3, -s * 0.4), T(s * 0.32, -s * 0.4), T(s * 0.32, s * 0.4), T(-s * 0.3, s * 0.4)]), fill="#FFFFFF"))
    for k in range(6):
        v = -s * 0.25 + k * s * 0.11
        doc.add("Items", Shape(polygon([T(-s * 0.22, v), T(s * 0.26, v)], closed=False), stroke="#90CAF9", width=s * 0.012))
    doc.add("Items", Shape(polygon([T(-s * 0.3, -s * 0.4), T(-s * 0.2, -s * 0.4), T(-s * 0.2, s * 0.4), T(-s * 0.3, s * 0.4)]), fill=col))
    for k in range(6):
        doc.add("Items", Shape(circle(*T(-s * 0.3, -s * 0.32 + k * s * 0.13), s * 0.035), fill="#90A4AE"))


def calculator(doc, rng, x, y, s, a, col):
    T = _R(x, y, a * 0.3)
    doc.add("Items", Shape(polygon([T(-s * 0.26, -s * 0.4), T(s * 0.26, -s * 0.4), T(s * 0.26, s * 0.4), T(-s * 0.26, s * 0.4)]), fill=col))
    doc.add("Items", Shape(polygon([T(-s * 0.19, -s * 0.32), T(s * 0.19, -s * 0.32), T(s * 0.19, -s * 0.14), T(-s * 0.19, -s * 0.14)]), fill="#E0F2F1"))
    for j in range(4):
        for i in range(3):
            u, v = -s * 0.13 + i * s * 0.13, -s * 0.02 + j * s * 0.11
            doc.add("Items", Shape(circle(*T(u, v), s * 0.04), fill="#FFFFFF" if (i, j) != (2, 3) else "#FFCA28"))


ITEMS = [pencil, ruler, book, apple, paperplane, scissors, pencil, book, backpack, globe, notebook, calculator]


def supplies(rng, W, H, pal):
    bg = rng.choice(["#FFF8E1", "#E3F2FD", "#FCE4EC", "#F1F8E9", "#FFFFFF"])
    doc = Doc(W, H, bg)
    if rng.random() < 0.5:   # notebook paper lines
        step = min(W, H) * 0.045
        for k in range(int(H / step) + 1):
            doc.add("Paper", Shape(polygon([(0, k * step), (W, k * step)], closed=False), stroke=mix("#90CAF9", bg, 0.4), width=step * 0.04, cap="butt"))
        doc.add("Paper", Shape(polygon([(W * 0.08, 0), (W * 0.08, H)], closed=False), stroke=mix("#EF9A9A", bg, 0.3), width=step * 0.06, cap="butt"))
    cell = S(min(W, H) * rng.uniform(0.15, 0.2))
    for (x, y, tilt) in _toss(rng, W, H, cell):
        ang = rng.uniform(-math.pi, math.pi) * tilt + (rng.choice([0, math.pi / 4]) if tilt == 0 else 0)
        rng.choice(ITEMS)(doc, rng, x, y, cell * 0.85, ang, rng.choice(BRIGHT))
    return doc, _info("supplies", "Back to School Supplies", ["school supplies", "pencils", "books", "ruler", "apple"],
                      ["stationery", "student", "kids", "notebook", "study", "september"], BRIGHT[:3], bg)


def chalkboard(rng, W, H, pal):
    bg = rng.choice(["#2F4F3E", "#263238", "#2E3B33", "#33403A"])
    doc = Doc(W, H, bg)
    chalk = "#ECEFF1"
    lw = min(W, H) * 0.004
    cell = S(min(W, H) * rng.uniform(0.14, 0.18))
    for (x, y, tilt) in _toss(rng, W, H, cell, 300):
        k = rng.random()
        col = rng.choice([chalk, chalk, "#FFF59D", "#F8BBD0", "#B3E5FC"])
        s = cell * 0.4
        if k < 0.25:
            word = rng.choice(["ABC", "123", "A+", "2+2", "XYZ", "HI", "1+1=2", "E=MC2"])
            for sh in text(word, x, y, s * 0.6, cell * 0.85, col, 1.0, slant=0.08)[0]:
                doc.add("Chalk", sh)
        elif k < 0.4:   # star
            pts = [(x + math.cos(-math.pi / 2 + i * math.pi / 5) * s * (1 if i % 2 == 0 else 0.45),
                    y + math.sin(-math.pi / 2 + i * math.pi / 5) * s * (1 if i % 2 == 0 else 0.45)) for i in range(10)]
            doc.add("Chalk", Shape(polygon(pts), stroke=col, width=lw, join="round"))
        elif k < 0.55:  # atom
            doc.add("Chalk", Shape(circle(x, y, s * 0.12), fill=col))
            for i in range(3):
                doc.add("Chalk", Shape(ellipse(x, y, s, s * 0.35, i * math.pi / 3), stroke=col, width=lw))
        elif k < 0.7:   # triangle with ruler marks
            doc.add("Chalk", Shape(polygon([(x - s, y + s * 0.7), (x + s, y + s * 0.7), (x - s, y - s * 0.7)]), stroke=col, width=lw, join="round"))
        elif k < 0.85:  # globe
            doc.add("Chalk", Shape(circle(x, y, s * 0.8), stroke=col, width=lw))
            doc.add("Chalk", Shape(ellipse(x, y, s * 0.35, s * 0.8), stroke=col, width=lw))
            doc.add("Chalk", Shape(polygon([(x - s * 0.8, y), (x + s * 0.8, y)], closed=False), stroke=col, width=lw))
        else:           # light bulb
            doc.add("Chalk", Shape(smooth_closed([(x, y - s * 0.8), (x + s * 0.55, y - s * 0.3), (x + s * 0.25, y + s * 0.3), (x - s * 0.25, y + s * 0.3),
                                                  (x - s * 0.55, y - s * 0.3)], tension=0.8), stroke=col, width=lw))
            for j in range(2):
                doc.add("Chalk", Shape(polygon([(x - s * 0.22, y + s * (0.42 + 0.14 * j)), (x + s * 0.22, y + s * (0.42 + 0.14 * j))], closed=False),
                                       stroke=col, width=lw, cap="round"))
    return doc, _info("chalkboard", "School Chalkboard Doodles", ["chalkboard", "blackboard", "chalk doodles", "math", "science"],
                      ["teacher", "classroom", "hand drawn", "lesson", "knowledge", "formula"], [chalk], bg)


def blocks(rng, W, H, pal):
    bg = rng.choice(["#FFFDF5", "#F3F8FF", "#FFF5F7", "#F5FFF5"])
    doc = Doc(W, H, bg)
    cell = S(min(W, H) * rng.uniform(0.15, 0.2))
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ123"
    for i, (x, y, tilt) in enumerate(_toss(rng, W, H, cell)):
        col = rng.choice(BRIGHT)
        if rng.random() < 0.6:   # isometric-ish block with a letter
            s = cell * 0.36
            a = rng.uniform(-0.25, 0.25) * tilt
            T = _R(x, y, a)
            doc.add("Blocks", Shape(polygon([T(-s, -s), T(s, -s), T(s * 1.25, -s * 1.25), T(-s * 0.75, -s * 1.25)]), fill=shade(col, 0.25)))
            doc.add("Blocks", Shape(polygon([T(s, -s), T(s * 1.25, -s * 1.25), T(s * 1.25, s * 0.75), T(s, s)]), fill=shade(col, -0.2)))
            doc.add("Blocks", Shape(polygon([T(-s, -s), T(s, -s), T(s, s), T(-s, s)]), fill=col))
            doc.add("Blocks", Shape(polygon([T(-s * 0.8, -s * 0.8), T(s * 0.8, -s * 0.8), T(s * 0.8, s * 0.8), T(-s * 0.8, s * 0.8)]),
                                    stroke="#FFFFFF", width=s * 0.06))
            for sh in text(rng.choice(letters), x, y, s * 1.0, s * 1.3, "#FFFFFF", 1.8)[0]:
                doc.add("Letters", sh)
        else:                    # crayon
            T = _R(x, y, rng.uniform(-math.pi, math.pi) * tilt + (math.pi / 4 if tilt == 0 else 0))
            s = cell * 0.8
            w = s * 0.09
            doc.add("Blocks", Shape(polygon([T(-s * 0.42, -w), T(s * 0.25, -w), T(s * 0.25, w), T(-s * 0.42, w)]), fill=col))
            doc.add("Blocks", Shape(polygon([T(s * 0.25, -w * 0.8), T(s * 0.42, -w * 0.3), T(s * 0.42, w * 0.3), T(s * 0.25, w * 0.8)]), fill=shade(col, -0.1)))
            for u in (-0.3, 0.12):
                doc.add("Blocks", Shape(polygon([T(s * u, -w), T(s * (u + 0.05), -w), T(s * (u + 0.05), w), T(s * u, w)]), fill=shade(col, -0.25)))
    return doc, _info("blocks", "ABC Blocks and Crayons", ["abc blocks", "alphabet", "crayons", "toy blocks", "letters"],
                      ["kindergarten", "preschool", "kids", "learning letters", "colorful", "toys"], BRIGHT[:3], bg)


GENERATORS = {"supplies": supplies, "chalkboard": chalkboard, "blocks": blocks}
