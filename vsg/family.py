"""Family & baby: Father's Day and baby shower, two stock seasons the app had nothing for.
  fathers_day_icons   - nine flat Father's Day icons: tie, bow tie, moustache, glasses, hat, mug, tools, trophy, gift
  fathers_day_badges  - retro Father's Day badges and labels: Best Dad Ever, #1 Dad, Super Dad, Happy Father's Day
  baby_icons          - nine pastel baby shower icons: rattle, onesie, pram, pacifier, bottle, footprints, duck, mobile, bunting
  baby_pattern        - a seamless pastel repeat of the baby icons
"""
import math

from .core import Doc, Shape, circle, ellipse, polygon, rect, rounded_rect, smooth_closed, smooth_open, star, mix, shade
from .refs7 import _info, _grid
from .refs8 import _union_paths

INK = "#22252B"


# ---------------------------------------------------------------- Father's Day icons
def _tie(doc, L, cx, cy, s, col, stripe):
    knot = polygon([(cx - s * 0.14, cy - s * 0.78), (cx + s * 0.14, cy - s * 0.78), (cx + s * 0.09, cy - s * 0.56), (cx - s * 0.09, cy - s * 0.56)])
    blade = polygon([(cx - s * 0.09, cy - s * 0.56), (cx + s * 0.09, cy - s * 0.56), (cx + s * 0.25, cy + s * 0.55), (cx, cy + s * 0.82),
                     (cx - s * 0.25, cy + s * 0.55)])
    doc.add(L, Shape(blade, fill=col))
    from .clipshape import clip
    stripes = [Shape(polygon([(cx - s, cy + k * s * 0.28), (cx + s, cy + k * s * 0.28 - s * 0.5), (cx + s, cy + k * s * 0.28 - s * 0.38),
                              (cx - s, cy + k * s * 0.28 + s * 0.12)]), fill=stripe) for k in range(-2, 5)]
    for sh in clip(stripes, blade):
        doc.add(L, sh)
    doc.add(L, Shape(knot, fill=shade(col, -0.15)))
    doc.add(L, Shape(polygon([(cx - s * 0.14, cy - s * 0.78), (cx - s * 0.34, cy - s * 0.92), (cx - s * 0.3, cy - s * 0.62)]), fill="#FFFFFF"))
    doc.add(L, Shape(polygon([(cx + s * 0.14, cy - s * 0.78), (cx + s * 0.34, cy - s * 0.92), (cx + s * 0.3, cy - s * 0.62)]), fill="#FFFFFF"))


def _bowtie(doc, L, cx, cy, s, col):
    for d in (-1, 1):
        doc.add(L, Shape(smooth_closed([(cx + d * s * 0.1, cy - s * 0.12), (cx + d * s * 0.7, cy - s * 0.42), (cx + d * s * 0.78, cy),
                                        (cx + d * s * 0.7, cy + s * 0.42), (cx + d * s * 0.1, cy + s * 0.12)], 0.3), fill=col))
        doc.add(L, Shape(smooth_open([(cx + d * s * 0.25, cy - s * 0.1), (cx + d * s * 0.45, cy), (cx + d * s * 0.25, cy + s * 0.1)]),
                         stroke=shade(col, -0.3), width=s * 0.04, cap="round"))
    doc.add(L, Shape(rounded_rect(cx - s * 0.14, cy - s * 0.18, s * 0.28, s * 0.36, s * 0.08), fill=shade(col, -0.2)))
    for d in (-1, 1):
        for x, y in ((0.4, -0.12), (0.58, 0.1), (0.42, 0.2), (0.62, -0.2)):
            doc.add(L, Shape(circle(cx + d * s * x, cy + s * y, s * 0.035), fill=mix(col, "#FFFFFF", 0.6)))


def _moustache(doc, L, cx, cy, s, col):
    for d in (-1, 1):
        pts = [(cx, cy - s * 0.08), (cx + d * s * 0.2, cy - s * 0.22), (cx + d * s * 0.5, cy - s * 0.15), (cx + d * s * 0.75, cy + s * 0.05),
               (cx + d * s * 0.9, cy - s * 0.2), (cx + d * s * 0.98, cy - s * 0.12), (cx + d * s * 0.86, cy + s * 0.18),
               (cx + d * s * 0.55, cy + s * 0.22), (cx + d * s * 0.25, cy + s * 0.12), (cx, cy + s * 0.08)]
        doc.add(L, Shape(smooth_closed(pts, 0.45), fill=col))


def _glasses(doc, L, cx, cy, s, col):
    for d in (-1, 1):
        doc.add(L, Shape(rounded_rect(cx + d * s * 0.47 - s * 0.36, cy - s * 0.25, s * 0.72, s * 0.5, s * 0.16), fill=mix(col, "#FFFFFF", 0.85),
                         stroke=col, width=s * 0.08))
        doc.add(L, Shape(polygon([(cx + d * s * 0.83, cy - s * 0.1), (cx + d * s * 1.0, cy - s * 0.2)], closed=False), stroke=col, width=s * 0.07, cap="round"))
        doc.add(L, Shape(polygon([(cx + d * s * 0.35, cy - s * 0.12), (cx + d * s * 0.22, cy + s * 0.05)], closed=False), stroke="#FFFFFF",
                         width=s * 0.05, cap="round"))
    doc.add(L, Shape(smooth_open([(cx - s * 0.12, cy - s * 0.08), (cx, cy - s * 0.16), (cx + s * 0.12, cy - s * 0.08)]), stroke=col, width=s * 0.07))


def _hat(doc, L, cx, cy, s, col, band):
    doc.add(L, Shape(ellipse(cx, cy + s * 0.3, s * 0.95, s * 0.2), fill=shade(col, -0.15)))
    crown = [(cx - s * 0.55, cy + s * 0.3), (cx - s * 0.5, cy - s * 0.35), (cx - s * 0.2, cy - s * 0.45), (cx, cy - s * 0.32), (cx + s * 0.2, cy - s * 0.45),
             (cx + s * 0.5, cy - s * 0.35), (cx + s * 0.55, cy + s * 0.3)]
    doc.add(L, Shape(smooth_closed(crown, 0.3), fill=col))
    doc.add(L, Shape(polygon([(cx - s * 0.54, cy + s * 0.05), (cx + s * 0.54, cy + s * 0.05), (cx + s * 0.55, cy + s * 0.22), (cx - s * 0.55, cy + s * 0.22)]),
                     fill=band))


def _mug(doc, F, L, cx, cy, s, col):
    doc.add(L, Shape(ellipse(cx + s * 0.5, cy, s * 0.28, s * 0.3), fill=None, stroke=col, width=s * 0.12))
    doc.add(L, Shape(rounded_rect(cx - s * 0.5, cy - s * 0.55, s * 0.95, s * 1.1, s * 0.12), fill=col))
    doc.add(L, Shape(ellipse(cx - s * 0.025, cy - s * 0.55, s * 0.475, s * 0.08), fill="#5A3A1E"))
    for sh in F.text("bebas", "DAD", cx - s * 0.025, cy + s * 0.05, s * 0.42, s * 0.8, "#FFFFFF", keep_case=True)[0]:
        doc.add(L, sh)
    for k in range(3):
        x = cx - s * 0.25 + k * s * 0.22
        doc.add(L, Shape(smooth_open([(x, cy - s * 0.7), (x - s * 0.06, cy - s * 0.85), (x + s * 0.04, cy - s * 1.0)]), stroke=mix(col, "#FFFFFF", 0.5),
                         width=s * 0.05, cap="round"))


def _tools(doc, L, cx, cy, s, metal, handle):
    for d, ang in ((1, 0.75), (-1, -0.75)):
        sh = []
        if d == 1:      # a wrench, with an open jaw at the top
            from .games import _difference
            body = _union_paths([rounded_rect(cx - s * 0.08, cy - s * 0.75, s * 0.16, s * 1.5, s * 0.08), circle(cx, cy - s * 0.78, s * 0.2),
                                 circle(cx, cy + s * 0.78, s * 0.16)])
            sh.append(Shape(_difference(body, [rect(cx - s * 0.07, cy - s * 1.0, s * 0.14, s * 0.24), circle(cx, cy + s * 0.78, s * 0.07)]),
                            fill=metal, evenodd=True))
        else:           # a hammer
            sh.append(Shape(rounded_rect(cx - s * 0.08, cy - s * 0.55, s * 0.16, s * 1.35, s * 0.08), fill=handle))
            sh.append(Shape(rounded_rect(cx - s * 0.38, cy - s * 0.8, s * 0.76, s * 0.3, s * 0.06), fill=metal))
        for x in sh:
            x.path = x.path.rotate(ang, cx, cy)
            doc.add(L, x)


def _trophy(doc, F, L, cx, cy, s, gold):
    for d in (-1, 1):
        doc.add(L, Shape(ellipse(cx + d * s * 0.45, cy - s * 0.35, s * 0.2, s * 0.22), fill=None, stroke=gold, width=s * 0.08))
    doc.add(L, Shape(smooth_closed([(cx - s * 0.5, cy - s * 0.7), (cx + s * 0.5, cy - s * 0.7), (cx + s * 0.42, cy - s * 0.15), (cx + s * 0.12, cy + s * 0.15),
                                    (cx - s * 0.12, cy + s * 0.15), (cx - s * 0.42, cy - s * 0.15)], 0.3), fill=gold))
    doc.add(L, Shape(rect(cx - s * 0.08, cy + s * 0.1, s * 0.16, s * 0.3), fill=shade(gold, -0.2)))
    doc.add(L, Shape(rounded_rect(cx - s * 0.38, cy + s * 0.38, s * 0.76, s * 0.28, s * 0.05), fill="#5A3A1E"))
    for sh in F.text("montserrat_bold", "#1", cx, cy - s * 0.38, s * 0.3, s * 0.6, "#FFFFFF", keep_case=True)[0]:
        doc.add(L, sh)
    for sh in F.text("montserrat_bold", "DAD", cx, cy + s * 0.52, s * 0.14, s * 0.6, gold, keep_case=True)[0]:
        doc.add(L, sh)


def _gift(doc, L, cx, cy, s, box, ribbon):
    doc.add(L, Shape(rect(cx - s * 0.55, cy - s * 0.25, s * 1.1, s * 0.85), fill=box))
    doc.add(L, Shape(rect(cx - s * 0.62, cy - s * 0.45, s * 1.24, s * 0.25), fill=shade(box, 0.12)))
    doc.add(L, Shape(rect(cx - s * 0.1, cy - s * 0.45, s * 0.2, s * 1.05), fill=ribbon))
    for d in (-1, 1):
        doc.add(L, Shape(smooth_closed([(cx, cy - s * 0.45), (cx + d * s * 0.35, cy - s * 0.85), (cx + d * s * 0.45, cy - s * 0.55)], 0.4), fill=ribbon))


DAD_COLS = [("#1F3A5F", "#C9A227", "#E2E8F0"), ("#2B4C7E", "#D9822B", "#F1F5F9"), ("#24453A", "#C9A227", "#EEF2EC"), ("#3A2E2A", "#B5651D", "#F3EDE6")]


def fathers_day_icons(rng, W, H, pal=None):
    from . import fonts as F
    navy, accent, light = rng.choice(DAD_COLS)
    bg = rng.choice(["#FFFFFF", light, "#F4F1EA"])
    doc = Doc(W, H, bg)
    doc.layer("Icons")
    items = ["tie", "bowtie", "moustache", "glasses", "hat", "mug", "tools", "trophy", "gift"]
    rng.shuffle(items)
    badge = rng.random() < 0.5
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.05)):
        s = min(cw, ch) * 0.34
        if badge:
            doc.add("Icons", Shape(circle(cx, cy, s * 1.35), fill=mix(navy, bg, 0.88)))
        it = items[i]
        if it == "tie":
            _tie(doc, "Icons", cx, cy, s, navy, accent)
        elif it == "bowtie":
            _bowtie(doc, "Icons", cx, cy, s, accent)
        elif it == "moustache":
            _moustache(doc, "Icons", cx, cy, s, "#3A2A20")
        elif it == "glasses":
            _glasses(doc, "Icons", cx, cy, s * 0.85, INK)
        elif it == "hat":
            _hat(doc, "Icons", cx, cy, s, navy, accent)
        elif it == "mug":
            _mug(doc, F, "Icons", cx - s * 0.1, cy + s * 0.15, s * 0.85, accent if accent != "#C9A227" else navy)
        elif it == "tools":
            _tools(doc, "Icons", cx, cy, s * 0.8, "#9AA3AE", "#8A5A2B")
        elif it == "trophy":
            _trophy(doc, F, "Icons", cx, cy, s, "#D4A537")
        else:
            _gift(doc, "Icons", cx, cy + s * 0.1, s * 0.8, navy, accent)
    title = ("Set of Father's Day Icons, Necktie, Bow Tie, Moustache, Glasses, Hat, Dad Mug, Tools, #1 Dad Trophy and Gift, Flat Vector "
             "Elements for Father's Day Cards")
    return doc, _info("fathers_day_icons", "Father's Day Icons Set", title, ["Set of Father's Day Icons", "Father's Day Elements",
                                                                            "Dad Icons Set"],
                      "Nine Father's Day icons: a tie, a bow tie, a moustache, glasses, a hat, a mug, tools, a trophy and a gift.",
                      ["father's day", "dad", "father", "tie", "moustache", "bow tie", "glasses", "hat", "mug", "tools", "trophy",
                       "gift", "icons", "set", "flat"], [navy, accent], bg)


def fathers_day_badges(rng, W, H, pal=None):
    from . import fonts as F
    navy, accent, light = rng.choice(DAD_COLS)
    bg = rng.choice(["#FFFFFF", light, "#F4F1EA"])
    doc = Doc(W, H, bg)
    for name in ("Badges", "Text"):
        doc.layer(name)
    labels = [("BEST DAD", "EVER"), ("#1", "DAD"), ("SUPER", "DAD"), ("WORLD'S BEST", "DAD"), ("HAPPY", "FATHER'S DAY"), ("LOVE YOU", "DAD")]
    rng.shuffle(labels)
    shapes = ["circle", "shield", "ribbon", "star", "circle", "ribbon"]
    rng.shuffle(shapes)
    for i, (cx, cy, cw, ch) in enumerate(_grid(6, W, H, 0.05)):
        s = min(cw, ch) * 0.4
        top, big = labels[i]
        kind = shapes[i]
        if kind == "circle":
            doc.add("Badges", Shape(circle(cx, cy, s), fill=navy))
            doc.add("Badges", Shape(circle(cx, cy, s * 0.88), fill=None, stroke=accent, width=s * 0.03))
            for k in range(2):
                for d in (-1, 1):
                    doc.add("Badges", Shape(star(cx + d * s * (0.25 + 0.22 * k), cy + s * 0.55, s * 0.06, s * 0.025, 5, -math.pi / 2), fill=accent))
        elif kind == "shield":
            pts = [(cx - s * 0.8, cy - s * 0.85), (cx + s * 0.8, cy - s * 0.85), (cx + s * 0.8, cy + s * 0.1), (cx, cy + s * 0.95), (cx - s * 0.8, cy + s * 0.1)]
            doc.add("Badges", Shape(smooth_closed(pts, 0.15), fill=navy))
            doc.add("Badges", Shape(smooth_closed([(x + (cx - x) * 0.1, y + (cy - y) * 0.1) for x, y in pts], 0.15), fill=None, stroke=accent, width=s * 0.03))
        elif kind == "star":
            doc.add("Badges", Shape(star(cx, cy, s * 1.05, s * 0.85, 24, 0), fill=navy))
            doc.add("Badges", Shape(circle(cx, cy, s * 0.72), fill=None, stroke=accent, width=s * 0.03))
        else:
            doc.add("Badges", Shape(circle(cx, cy - s * 0.2, s * 0.85), fill=navy))
            for d in (-1, 1):
                doc.add("Badges", Shape(polygon([(cx + d * s * 0.5, cy + s * 0.05), (cx + d * s * 1.05, cy + s * 0.05), (cx + d * s * 0.92, cy + s * 0.25),
                                                 (cx + d * s * 1.05, cy + s * 0.45), (cx + d * s * 0.5, cy + s * 0.45)]), fill=shade(accent, -0.25)))
            doc.add("Badges", Shape(rect(cx - s * 0.85, cy + s * 0.0, s * 1.7, s * 0.4), fill=accent))
        big_font = rng.choice(["abril", "shrikhand", "bebas", "lobster"])
        ty = cy - s * (0.18 if kind != "ribbon" else 0.42)
        inner = s * (1.0 if kind in ("circle", "star") else 1.15)
        for sh in F.text("montserrat_bold", top, cx, ty - s * 0.28, s * 0.13, inner * 0.85, accent, keep_case=True)[0]:
            doc.add("Text", sh)
        for sh in F.text(big_font, big, cx, ty + s * 0.05, s * (0.32 if len(big) < 6 else 0.2), inner * 1.1, "#FFFFFF", keep_case=True)[0]:
            doc.add("Text", sh)
        if kind == "ribbon":
            for sh in F.text("montserrat_bold", "FATHER'S DAY" if "FATHER" not in big else "WITH LOVE", cx, cy + s * 0.2, s * 0.12, s * 1.4, navy,
                             keep_case=True)[0]:
                doc.add("Text", sh)
    title = ("Set of Father's Day Badges and Labels, Best Dad Ever, #1 Dad, Super Dad and Happy Father's Day Emblems, Retro Typography "
             "Vector Stickers")
    return doc, _info("fathers_day_badges", "Father's Day Badges Set", title, ["Set of Father's Day Badges", "Best Dad Ever Badges",
                                                                              "Father's Day Labels"],
                      "Six Father's Day badges and labels with retro lettering.",
                      ["father's day", "dad", "best dad ever", "badge", "label", "emblem", "sticker", "typography", "retro", "#1 dad",
                       "super dad", "greeting", "set", "vector", "celebration"], [navy, accent], bg)


# ---------------------------------------------------------------- baby shower
BABY = [("#F7C6D9", "#BDE0FE", "#FFE5A3", "#CDEAC0", "#E4C1F9"), ("#FFD6E0", "#C1E1FF", "#FFF1B8", "#D8F3DC", "#E9D5FF"),
        ("#F2D7C9", "#D7E3E8", "#F5E6C4", "#DDE5D3", "#E8DDE7")]


def _baby_item(doc, L, it, cx, cy, s, cols):
    pink, blue, yellow, green, lilac = cols
    line = mix(INK, "#FFFFFF", 0.25)
    lw = s * 0.05
    if it == "rattle":
        doc.add(L, Shape(rounded_rect(cx - s * 0.08, cy - s * 0.05, s * 0.16, s * 0.8, s * 0.08), fill=yellow, stroke=line, width=lw))
        doc.add(L, Shape(circle(cx, cy + s * 0.82, s * 0.16), fill=pink, stroke=line, width=lw))
        doc.add(L, Shape(circle(cx, cy - s * 0.35, s * 0.42), fill=blue, stroke=line, width=lw))
        for k in range(5):
            a = math.tau * k / 5 - math.pi / 2
            doc.add(L, Shape(circle(cx + math.cos(a) * s * 0.22, cy - s * 0.35 + math.sin(a) * s * 0.22, s * 0.06), fill="#FFFFFF"))
    elif it == "onesie":
        pts = [(cx - s * 0.3, cy - s * 0.7), (cx - s * 0.12, cy - s * 0.62), (cx + s * 0.12, cy - s * 0.62), (cx + s * 0.3, cy - s * 0.7),
               (cx + s * 0.75, cy - s * 0.45), (cx + s * 0.62, cy - s * 0.15), (cx + s * 0.38, cy - s * 0.25), (cx + s * 0.38, cy + s * 0.45),
               (cx + s * 0.15, cy + s * 0.75), (cx - s * 0.15, cy + s * 0.75), (cx - s * 0.38, cy + s * 0.45), (cx - s * 0.38, cy - s * 0.25),
               (cx - s * 0.62, cy - s * 0.15), (cx - s * 0.75, cy - s * 0.45)]
        doc.add(L, Shape(smooth_closed(pts, 0.2), fill=lilac, stroke=line, width=lw))
        doc.add(L, Shape(smooth_open([(cx - s * 0.12, cy - s * 0.62), (cx, cy - s * 0.5), (cx + s * 0.12, cy - s * 0.62)]), stroke=line, width=lw))
        hp = [(cx + s * 0.18 * 16 * math.sin(t) ** 3 / 17, cy - s * 0.18 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
              for t in [math.tau * q / 40 for q in range(40)]]
        doc.add(L, Shape(polygon(hp), fill=pink))
    elif it == "pram":
        doc.add(L, Shape(polygon(_arcpts(cx, cy - s * 0.1, s * 0.7, s * 0.6, math.pi, math.tau) + [(cx, cy - s * 0.1)]), fill=blue, stroke=line, width=lw))
        doc.add(L, Shape(polygon(_arcpts(cx, cy - s * 0.1, s * 0.7, s * 0.5, 0, math.pi)), fill=pink, stroke=line, width=lw))
        doc.add(L, Shape(smooth_open([(cx + s * 0.7, cy - s * 0.1), (cx + s * 0.9, cy - s * 0.4), (cx + s * 1.0, cy - s * 0.42)]), stroke=line, width=lw * 1.2,
                         cap="round"))
        for d in (-1, 1):
            doc.add(L, Shape(circle(cx + d * s * 0.42, cy + s * 0.62, s * 0.17), fill="#FFFFFF", stroke=line, width=lw))
            doc.add(L, Shape(circle(cx + d * s * 0.42, cy + s * 0.62, s * 0.05), fill=line))
    elif it == "pacifier":
        doc.add(L, Shape(ellipse(cx, cy + s * 0.3, s * 0.22, s * 0.3), fill=yellow, stroke=line, width=lw))
        doc.add(L, Shape(rounded_rect(cx - s * 0.62, cy - s * 0.12, s * 1.24, s * 0.34, s * 0.17), fill=pink, stroke=line, width=lw))
        doc.add(L, Shape(circle(cx, cy - s * 0.45, s * 0.3), fill=None, stroke=line, width=lw * 1.6))
        doc.add(L, Shape(circle(cx, cy + s * 0.05, s * 0.12), fill="#FFFFFF", stroke=line, width=lw))
    elif it == "bottle":
        doc.add(L, Shape(smooth_closed([(cx - s * 0.12, cy - s * 0.55), (cx, cy - s * 0.85), (cx + s * 0.12, cy - s * 0.55)], 0.4), fill=yellow, stroke=line, width=lw))
        doc.add(L, Shape(rounded_rect(cx - s * 0.28, cy - s * 0.6, s * 0.56, s * 0.18, s * 0.05), fill=blue, stroke=line, width=lw))
        doc.add(L, Shape(rounded_rect(cx - s * 0.3, cy - s * 0.42, s * 0.6, s * 1.2, s * 0.18), fill="#FFFFFF", stroke=line, width=lw))
        doc.add(L, Shape(rounded_rect(cx - s * 0.3, cy + s * 0.15, s * 0.6, s * 0.63, s * 0.18), fill=mix(blue, "#FFFFFF", 0.4)))
        for k in range(3):
            y = cy - s * 0.25 + k * s * 0.2
            doc.add(L, Shape(polygon([(cx - s * 0.3, y), (cx - s * 0.12, y)], closed=False), stroke=line, width=lw * 0.7))
        doc.add(L, Shape(rounded_rect(cx - s * 0.3, cy - s * 0.42, s * 0.6, s * 1.2, s * 0.18), fill=None, stroke=line, width=lw))
    elif it == "feet":
        for d in (-1, 1):
            x, y = cx + d * s * 0.28, cy + d * s * 0.12
            doc.add(L, Shape(ellipse(x, y + s * 0.15, s * 0.2, s * 0.34), fill=pink))
            for k in range(5):
                doc.add(L, Shape(circle(x - d * s * 0.16 + d * k * s * 0.08, y - s * 0.3 - (0.06 - abs(k - 1.5) * 0.02) * s, s * (0.075 - k * 0.008)), fill=pink))
    elif it == "duck":
        doc.add(L, Shape(smooth_closed([(cx - s * 0.75, cy), (cx - s * 0.6, cy + s * 0.45), (cx + s * 0.45, cy + s * 0.5), (cx + s * 0.75, cy + s * 0.05),
                                        (cx + s * 0.4, cy - s * 0.05), (cx - s * 0.3, cy - s * 0.05)], 0.4), fill=yellow, stroke=line, width=lw))
        doc.add(L, Shape(circle(cx + s * 0.28, cy - s * 0.35, s * 0.33), fill=yellow, stroke=line, width=lw))
        doc.add(L, Shape(smooth_closed([(cx + s * 0.55, cy - s * 0.38), (cx + s * 0.85, cy - s * 0.32), (cx + s * 0.55, cy - s * 0.22)], 0.3), fill="#F28C28",
                         stroke=line, width=lw))
        doc.add(L, Shape(circle(cx + s * 0.36, cy - s * 0.42, s * 0.05), fill=INK))
        doc.add(L, Shape(smooth_open([(cx - s * 0.35, cy + s * 0.1), (cx - s * 0.05, cy + s * 0.25), (cx + s * 0.2, cy + s * 0.1)]), stroke=line, width=lw))
    elif it == "mobile":
        doc.add(L, Shape(polygon([(cx - s * 0.7, cy - s * 0.55), (cx + s * 0.7, cy - s * 0.55)], closed=False), stroke=line, width=lw))
        doc.add(L, Shape(polygon([(cx, cy - s * 0.55), (cx, cy - s * 0.85)], closed=False), stroke=line, width=lw))
        for k, (dx, ln, kind) in enumerate(((-0.6, 0.6, "star"), (-0.2, 0.9, "moon"), (0.2, 0.55, "cloud"), (0.6, 0.85, "star"))):
            x, y = cx + dx * s, cy - s * 0.55 + ln * s
            doc.add(L, Shape(polygon([(x, cy - s * 0.55), (x, y - s * 0.12)], closed=False), stroke=line, width=lw * 0.6))
            if kind == "star":
                doc.add(L, Shape(star(x, y, s * 0.17, s * 0.08, 5, -math.pi / 2), fill=yellow, stroke=line, width=lw * 0.7))
            elif kind == "moon":
                from .games import _difference
                doc.add(L, Shape(_difference(circle(x, y, s * 0.17), [circle(x + s * 0.09, y - s * 0.06, s * 0.15)]), fill=lilac, stroke=line, width=lw * 0.7,
                                 evenodd=True))
            else:
                doc.add(L, Shape(_union_paths([circle(x - s * 0.1, y + s * 0.02, s * 0.1), circle(x + s * 0.02, y - s * 0.05, s * 0.13),
                                               circle(x + s * 0.13, y + s * 0.03, s * 0.09)]), fill=blue, stroke=line, width=lw * 0.7, evenodd=True))
    else:  # bunting
        pts = [(cx - s * 0.9 + s * 1.8 * t, cy - s * 0.4 + math.sin(math.pi * t) * s * 0.25) for t in [i / 20 for i in range(21)]]
        doc.add(L, Shape(smooth_open(pts), stroke=line, width=lw))
        for k in range(5):
            t = (k + 0.5) / 5
            x, y = cx - s * 0.9 + s * 1.8 * t, cy - s * 0.4 + math.sin(math.pi * t) * s * 0.25
            doc.add(L, Shape(polygon([(x - s * 0.16, y), (x + s * 0.16, y), (x, y + s * 0.42)]), fill=cols[k % 5], stroke=line, width=lw * 0.7))


def _arcpts(cx, cy, rx, ry, a0, a1, n=30):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx, cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]


BABY_ITEMS = ["rattle", "onesie", "pram", "pacifier", "bottle", "feet", "duck", "mobile", "bunting"]


def baby_icons(rng, W, H, pal=None):
    cols = rng.choice(BABY)
    bg = rng.choice(["#FFFFFF", "#FFFBF5", "#FDF6F9", "#F5FAFF"])
    doc = Doc(W, H, bg)
    for name in ("Tiles", "Icons"):
        doc.layer(name)
    items = list(BABY_ITEMS)
    rng.shuffle(items)
    tiles = rng.random() < 0.5
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.05)):
        s = min(cw, ch) * 0.32
        if tiles:
            doc.add("Tiles", Shape(circle(cx, cy, s * 1.4), fill=mix(cols[i % 5], "#FFFFFF", 0.55)))
        _baby_item(doc, "Icons", items[i], cx, cy, s, cols)
    title = ("Set of Baby Shower Icons, Rattle, Onesie, Pram, Pacifier, Bottle, Footprints, Rubber Duck, Crib Mobile and Bunting, Cute "
             "Pastel Vector Elements for Newborn Cards")
    return doc, _info("baby_icons", "Baby Shower Icons Set", title, ["Set of Baby Shower Icons", "Baby Shower Elements", "Newborn Icons Set"],
                      "Nine pastel baby shower icons.",
                      ["baby shower", "baby", "newborn", "rattle", "onesie", "pram", "pacifier", "bottle", "footprints", "rubber duck",
                       "nursery", "pastel", "cute", "icons", "set"], list(cols[:3]), bg)


def baby_pattern(rng, W, H, pal=None):
    cols = rng.choice(BABY)
    bg = rng.choice(["#FFFFFF", "#FFFBF5", mix(cols[0], "#FFFFFF", 0.6), mix(cols[1], "#FFFFFF", 0.6)])
    doc = Doc(W, H, bg)
    doc.layer("Pattern")
    ncol = rng.choice([4, 5, 6])
    rows = max(2, round(ncol * H / W))
    rows += rows % 2
    dx, dy = W / ncol, H / rows
    s = min(dx, dy) * 0.42
    for j in range(rows):
        for i in range(ncol):
            it = BABY_ITEMS[(i * 2 + j * 5) % len(BABY_ITEMS)]
            cx, cy = (i + 0.5 * (j % 2) + 0.25) * dx, (j + 0.5) * dy
            ang = rng.uniform(-0.3, 0.3)
            tmp = Doc(10, 10, None)
            tmp.layer("P")
            _baby_item(tmp, "P", it, cx, cy, s, cols)
            for ox in (-W, 0, W):
                for oy in (-H, 0, H):
                    x, y = cx + ox, cy + oy
                    if -s * 1.5 < x < W + s * 1.5 and -s * 1.5 < y < H + s * 1.5:
                        for sh in tmp.layer("P"):
                            sh2 = sh.moved(ox, oy)
                            sh2.path = sh2.path.rotate(ang, x, y)
                            doc.add("Pattern", sh2)
            for ox in (-W, 0, W):
                for oy in (-H, 0, H):
                    x, y = cx + dx * 0.5 + ox, cy + dy * 0.5 + oy
                    if -s < x < W + s and -s < y < H + s:
                        doc.add("Pattern", Shape(star(x, y, s * 0.13, s * 0.06, 5, -math.pi / 2), fill=mix(cols[2], INK, 0.1)))
    title = "Baby Shower Seamless Pattern, Cute Pastel Rattles, Onesies, Prams, Bottles, Rubber Ducks and Stars, Newborn Nursery Vector Background"
    return doc, _info("baby_pattern", "Baby Shower Seamless Pattern", title, ["Baby Shower Seamless Pattern", "Baby Seamless Pattern",
                                                                             "Nursery Pattern"],
                      "A seamless pastel repeat of baby shower icons.",
                      ["baby shower", "baby", "seamless", "pattern", "newborn", "nursery", "pastel", "cute", "rattle", "onesie",
                       "wrapping paper", "textile", "repeat", "kids", "background"], list(cols[:3]), bg,
                      element=False, extra={"repeats": (1, 1)})


STYLES = {"fathers_day_icons": "Father's Day icons", "fathers_day_badges": "Father's Day badges", "baby_icons": "Baby shower icons",
          "baby_pattern": "Baby shower seamless pattern"}
GENERATORS = {k: globals()[k] for k in STYLES}
