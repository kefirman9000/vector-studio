"""More designs from the Adobe Stock top sellers' portfolios (December 2026):
- cny_elements: Chinese New Year 2027 elements set in a modern flat style (Liliya, Ardea-studio)
- sankranti: Makar Sankranti / Pongal kite festival banner, January 14 (Ardea-studio)
- number_2027: a set of "2027" number designs for calendars, cards and banners (Honyojima, ka_lou)
- jp_sale: Japanese New Year sale banner with a lucky bag and the sheep (Honyojima)
- halftone_collage: trendy halftone cut-out collage stickers (ugguggu)
- rhinestone_frame: oval, round, heart or rectangle frames made of rhinestones (ugguggu)
- label_kit: ribbons, flags, speech bubbles, numbered headings and point labels (maruha, nyaramero, Honyojima)
- scrapbook_kit: masking tape, sticky notes, paper clips, torn paper and doodle arrows (Corri Seizinger, creativestock)"""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, star, arc, mix, shade
from .trends2 import _grid, _info, gem, GEM_COLS


def _text(doc, layer, s, cx, cy, cap, maxw, col, font):
    from . import fonts
    shapes, w, cap_used, _t = fonts.text(font, s, cx, cy, cap, maxw, col, keep_case=True)
    for g in shapes:
        doc.add(layer, g)
    return w, cap_used


def _heart_pts(cx, cy, r, n=48):
    pts = []
    for i in range(n):
        t = math.tau * i / n
        pts.append((cx + 16 * math.sin(t) ** 3 * r / 17, cy - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * r / 17 - r * 0.1))
    return pts


# ---------------------------------------------------------------- Chinese New Year elements
RED, GOLD, DRED = "#D7263D", "#F2C14E", "#9E1B22"


def _cny_item(doc, kind, cx, cy, s, rng):
    L = "Elements"
    if kind == "lantern":
        doc.add(L, Shape(polygon([(cx, cy - s * 1.0), (cx, cy - s * 0.72)], closed=False), stroke=GOLD, width=s * 0.04))
        doc.add(L, Shape(rounded_rect(cx - s * 0.26, cy - s * 0.76, s * 0.52, s * 0.14, s * 0.04), fill=GOLD))
        doc.add(L, Shape(ellipse(cx, cy - s * 0.1, s * 0.62, s * 0.56), fill=RED))
        for f in (0.33, 0.66):
            doc.add(L, Shape(ellipse(cx, cy - s * 0.1, s * 0.62 * f, s * 0.54), stroke=DRED, width=s * 0.03))
        doc.add(L, Shape(rounded_rect(cx - s * 0.26, cy + s * 0.42, s * 0.52, s * 0.14, s * 0.04), fill=GOLD))
        for k in range(5):
            x = cx - s * 0.14 + k * s * 0.07
            doc.add(L, Shape(polygon([(x, cy + s * 0.56), (x, cy + s * 0.95)], closed=False), stroke=RED, width=s * 0.03))
    elif kind == "ingot":
        doc.add(L, Shape(smooth_closed([(cx - s * 0.85, cy - s * 0.15), (cx - s * 0.45, cy + s * 0.05), (cx + s * 0.45, cy + s * 0.05),
                                        (cx + s * 0.85, cy - s * 0.15), (cx + s * 0.55, cy + s * 0.45), (cx - s * 0.55, cy + s * 0.45)], 0.3), fill=GOLD))
        doc.add(L, Shape(ellipse(cx, cy - s * 0.02, s * 0.36, s * 0.3), fill=shade(GOLD, 0.25)))
        doc.add(L, Shape(ellipse(cx - s * 0.1, cy - s * 0.12, s * 0.08, s * 0.05), fill="#FFF3C4"))
    elif kind == "coin":
        doc.add(L, Shape(circle(cx, cy, s * 0.7), fill=GOLD))
        doc.add(L, Shape(circle(cx, cy, s * 0.56), stroke=shade(GOLD, -0.25), width=s * 0.04))
        doc.add(L, Shape(rect(cx - s * 0.17, cy - s * 0.17, s * 0.34, s * 0.34), fill="#FFFFFF"))
        for a in range(4):
            ang = math.pi / 4 + math.pi / 2 * a
            doc.add(L, Shape(circle(cx + math.cos(ang) * s * 0.38, cy + math.sin(ang) * s * 0.38, s * 0.05), fill=shade(GOLD, -0.25)))
    elif kind == "firecrackers":
        for k in range(5):
            x = cx - s * 0.5 + k * s * 0.25
            y = cy - s * 0.1 + (k % 2) * s * 0.15
            doc.add(L, Shape(rounded_rect(x - s * 0.1, y - s * 0.35, s * 0.2, s * 0.7, s * 0.04), fill=RED))
            doc.add(L, Shape(rect(x - s * 0.1, y - s * 0.08, s * 0.2, s * 0.12), fill=GOLD))
            doc.add(L, Shape(smooth_open([(x, y - s * 0.35), (x + s * 0.05, y - s * 0.5), (x - s * 0.03, y - s * 0.62)]), stroke="#3A2A22", width=s * 0.025))
        doc.add(L, Shape(polygon([(cx - s * 0.6, cy - s * 0.48), (cx + s * 0.6, cy - s * 0.48)], closed=False), stroke=GOLD, width=s * 0.05))
    elif kind == "envelope":
        doc.add(L, Shape(rounded_rect(cx - s * 0.5, cy - s * 0.75, s * 1.0, s * 1.5, s * 0.06), fill=RED))
        doc.add(L, Shape(polygon([(cx - s * 0.5, cy - s * 0.75), (cx + s * 0.5, cy - s * 0.75), (cx, cy - s * 0.25)]), fill=DRED))
        doc.add(L, Shape(circle(cx, cy - s * 0.22, s * 0.2), fill=GOLD))
        doc.add(L, Shape(rounded_rect(cx - s * 0.32, cy + s * 0.25, s * 0.64, s * 0.08, s * 0.04), fill=GOLD))
    elif kind == "cloud":
        for (dx, dy, r) in ((-0.45, 0.1, 0.32), (0.0, -0.12, 0.42), (0.45, 0.1, 0.32)):
            doc.add(L, Shape(circle(cx + dx * s, cy + dy * s, r * s), fill=GOLD))
            doc.add(L, Shape(arc(cx + dx * s, cy + dy * s, r * s * 0.55, math.pi * 0.9, math.pi * 2.4), stroke=RED, width=s * 0.05))
        doc.add(L, Shape(rounded_rect(cx - s * 0.8, cy + s * 0.1, s * 1.6, s * 0.3, s * 0.15), fill=GOLD))
    elif kind == "knot":
        doc.add(L, Shape(polygon([(cx, cy - s * 0.95), (cx, cy - s * 0.65)], closed=False), stroke=RED, width=s * 0.05))
        d = s * 0.55
        sq = polygon([(cx, cy - d - s * 0.1), (cx + d, cy - s * 0.1), (cx, cy + d - s * 0.1), (cx - d, cy - s * 0.1)])
        doc.add(L, Shape(sq, fill=RED))
        from .clipshape import clip
        weave = []
        for k in range(-2, 3):                                      # the woven grid of the knot, kept inside the diamond
            o = k * d * 0.32
            weave.append(Shape(polygon([(cx - d + o, cy - s * 0.1 - d), (cx + d + o, cy - s * 0.1 + d)], closed=False), stroke=DRED, width=s * 0.03))
            weave.append(Shape(polygon([(cx + d + o, cy - s * 0.1 - d), (cx - d + o, cy - s * 0.1 + d)], closed=False), stroke=DRED, width=s * 0.03))
        for sh in clip(weave, polygon([(cx, cy - d * 0.82 - s * 0.1), (cx + d * 0.82, cy - s * 0.1), (cx, cy + d * 0.82 - s * 0.1), (cx - d * 0.82, cy - s * 0.1)])):
            doc.add(L, sh)
        for k in range(5):
            x = cx - s * 0.12 + k * s * 0.06
            doc.add(L, Shape(polygon([(x, cy + d - s * 0.1), (x, cy + s * 0.95)], closed=False), stroke=RED, width=s * 0.03))
        doc.add(L, Shape(rect(cx - s * 0.12, cy + d - s * 0.12, s * 0.24, s * 0.08), fill=GOLD))
    elif kind == "orange":
        doc.add(L, Shape(circle(cx, cy + s * 0.1, s * 0.6), fill="#F28C28"))
        doc.add(L, Shape(ellipse(cx + s * 0.25, cy - s * 0.52, s * 0.3, s * 0.13).rotate(-0.4, cx + s * 0.25, cy - s * 0.52), fill="#3F8F4E"))
        doc.add(L, Shape(ellipse(cx - s * 0.2, cy - s * 0.15, s * 0.12, s * 0.08), fill="#FFC27A"))
    elif kind == "fan":
        p = Path()
        p.M(cx, cy + s * 0.5)
        arc(cx, cy + s * 0.5, s * 0.95, math.pi * 1.15, math.pi * 1.85, path=p, move=False)
        p.Z()
        doc.add(L, Shape(p, fill=RED))
        for k in range(7):
            a = math.pi * 1.15 + math.pi * 0.7 * k / 6
            doc.add(L, Shape(polygon([(cx, cy + s * 0.5), (cx + math.cos(a) * s * 0.95, cy + s * 0.5 + math.sin(a) * s * 0.95)], closed=False),
                             stroke=GOLD, width=s * 0.025))
        doc.add(L, Shape(circle(cx, cy + s * 0.5, s * 0.08), fill=GOLD))
    elif kind == "plum":
        doc.add(L, Shape(smooth_open([(cx - s * 0.9, cy + s * 0.6), (cx - s * 0.2, cy + s * 0.1), (cx + s * 0.6, cy - s * 0.5)]), stroke="#5A3A2A", width=s * 0.07))
        for (dx, dy) in ((-0.4, 0.2), (0.1, -0.1), (0.5, -0.45), (-0.1, 0.35)):
            for k in range(5):
                a = math.tau * k / 5
                doc.add(L, Shape(circle(cx + dx * s + math.cos(a) * s * 0.1, cy + dy * s + math.sin(a) * s * 0.1, s * 0.09), fill="#F28AA5"))
            doc.add(L, Shape(circle(cx + dx * s, cy + dy * s, s * 0.05), fill=GOLD))
    elif kind == "goat":
        from .cards import _goat
        k = s * 0.019

        def pen(path, fill=None, stroke=None, width=0.0, **kw):
            doc.add(L, Shape(path, fill=fill, stroke=stroke, width=width))
        _goat(pen, cx - 50 * k, cy - 50 * k, k, "#FFF4E0", DRED, GOLD, False, rng)
    else:   # fireworks
        for i in range(14):
            a = math.tau * i / 14
            doc.add(L, Shape(polygon([(cx + math.cos(a) * s * 0.25, cy + math.sin(a) * s * 0.25), (cx + math.cos(a) * s * 0.8, cy + math.sin(a) * s * 0.8)],
                                     closed=False), stroke=GOLD if i % 2 else RED, width=s * 0.05, cap="round"))


def cny_elements(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#FFF6EC", "#FFFFFF"])
    doc = Doc(W, H, bg)
    kinds = ["lantern", "goat", "ingot", "coin", "firecrackers", "envelope", "cloud", "knot", "orange", "fan", "plum", "fireworks"]
    n = rng.choice([9, 12])
    ks = kinds[:2] + rng.sample(kinds[2:], n - 2)
    for (cx, cy, t), k in zip(_grid(n, W, H), ks):
        _cny_item(doc, k, cx, cy, t * 0.42, rng)
    names = {"lantern": "Red Lanterns", "goat": "Goat", "ingot": "Gold Ingots", "coin": "Coins", "firecrackers": "Firecrackers",
             "envelope": "Red Envelopes", "cloud": "Clouds", "knot": "Chinese Knot", "orange": "Mandarin Orange", "fan": "Fan",
             "plum": "Plum Blossom", "fireworks": "Fireworks"}
    lst = [names[k] for k in ks[:7]]
    title = (f"Set of {n} Chinese New Year 2027 Elements in Modern Flat Style: {', '.join(lst)}, Year of the Goat Vector Collection"
             + (" Isolated on White" if bg == "#FFFFFF" else ""))
    return doc, _info("cny_elements", "Chinese New Year 2027 Elements Set", ["chinese new year", "year of the goat", "lanterns"],
                      ["chinese new year", "lunar new year", "2027", "year of the goat", "fire goat", "lantern", "gold ingot", "coin",
                       "firecracker", "red envelope", "hongbao", "chinese knot", "clouds", "mandarin orange", "asian", "festival", "set",
                       "elements", "flat", "red", "gold"], [RED, GOLD], bg, title, [f"Set of {n} Chinese New Year Elements", "Chinese New Year 2027 Set"],
                      f"A set of {n} Chinese New Year 2027 elements in a flat style.")


# ---------------------------------------------------------------- Makar Sankranti / Pongal
def _kite(doc, x, y, s, a, c1, c2, rng):
    pts = [(0, -1), (0.62, -0.15), (0, 1), (-0.62, -0.15)]
    rot = [(x + (px * math.cos(a) - py * math.sin(a)) * s, y + (px * math.sin(a) + py * math.cos(a)) * s) for px, py in pts]
    doc.add("Kites", Shape(polygon(rot), fill=c1))
    doc.add("Kites", Shape(polygon([rot[0], rot[1], (x, y), rot[3]]), fill=c2))
    doc.add("Kites", Shape(polygon([rot[0], rot[2]], closed=False), stroke=shade(c1, -0.35), width=s * 0.03))
    doc.add("Kites", Shape(polygon([rot[1], rot[3]], closed=False), stroke=shade(c1, -0.35), width=s * 0.03))
    tail = [rot[2]]
    for k in range(1, 6):
        tx, ty = tail[-1]
        tail.append((tx + math.sin(k * 1.3) * s * 0.18, ty + s * 0.28))
    doc.add("Kites", Shape(smooth_open(tail), stroke=c2, width=s * 0.035))
    for (tx, ty) in tail[1::2]:
        doc.add("Kites", Shape(polygon([(tx - s * 0.08, ty - s * 0.05), (tx + s * 0.08, ty - s * 0.05), (tx, ty + s * 0.06)]), fill=c1))
    return rot[2]


def sankranti(rng, W, H, pal):
    bg = rng.choice(["#8FD3F4", "#BDE6F7", "#FFE9B8", "#FFD6A5"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    cols = ["#E63946", "#F4A261", "#2A9D8F", "#8E44AD", "#FFD23F", "#3A86FF", "#FF6FB5"]
    sun = rng.random() < 0.6
    if sun:
        doc.add("Sun", Shape(circle(W * 0.82, H * 0.2, m * 0.1), fill="#FFD23F"))
    for i in range(rng.randint(5, 8)):
        x, y = W * rng.uniform(0.6, 0.94), H * rng.uniform(0.14, 0.6)
        s = m * rng.uniform(0.06, 0.11)
        c1, c2 = rng.sample(cols, 2)
        bx, by = _kite(doc, x, y, s, rng.uniform(-0.5, 0.5), c1, c2, rng)
        doc.add("Strings", Shape(smooth_open([(bx, by), (bx - W * 0.1, by + H * 0.2), (W * 0.45, H * 1.02)]), stroke=mix("#333333", bg, 0.5),
                                 width=m * 0.002))
    # pongal pot with rice and sugarcane at the bottom left
    px, py = W * 0.2, H * 0.78
    for k, dx in enumerate((-0.16, 0.18)):
        doc.add("Pot", Shape(polygon([(px + dx * m, py + m * 0.16), (px + dx * m + m * 0.03 * (1 if k else -1), py - m * 0.24)], closed=False),
                             stroke="#3E8E41", width=m * 0.02))
    doc.add("Pot", Shape(ellipse(px, py - m * 0.08, m * 0.12, m * 0.05), fill="#FFFFFF"))
    for k in range(6):
        doc.add("Pot", Shape(circle(px - m * 0.08 + k * m * 0.032, py - m * 0.1 - (k % 2) * m * 0.02, m * 0.025), fill="#FFFFFF"))
    doc.add("Pot", Shape(smooth_closed([(px - m * 0.11, py - m * 0.07), (px + m * 0.11, py - m * 0.07), (px + m * 0.16, py + m * 0.06),
                                        (px + m * 0.1, py + m * 0.16), (px - m * 0.1, py + m * 0.16), (px - m * 0.16, py + m * 0.06)], 0.4), fill="#C8553D"))
    doc.add("Pot", Shape(rect(px - m * 0.15, py + m * 0.02, m * 0.3, m * 0.03), fill="#FFD23F"))
    words = rng.choice(["Happy Makar Sankranti", "Happy Pongal", "Happy Lohri"])
    ink = "#2B2D42"
    w, cap = _text(doc, "Words", words, W * 0.3, H * 0.22, m * 0.09, W * 0.42, ink, rng.choice(["lobster", "dancing_script", "pacifico"]))
    _text(doc, "Words", "HARVEST FESTIVAL  ·  14 JANUARY", W * 0.3, H * 0.22 + cap * 0.75 + m * 0.06, m * 0.03, W * 0.4, mix(ink, bg, 0.3), "montserrat_bold")
    title = (f"{words} Festival Banner with Colorful Flying Kites, Pongal Pot with Rice and Sugarcane, Indian Harvest Festival January Greeting Background")
    return doc, _info("sankranti", f"{words} Kite Festival Banner", ["makar sankranti", "kites", "harvest festival"],
                      ["makar sankranti", "pongal", "lohri", "kite festival", "kites", "harvest festival", "india", "indian", "january",
                       "sugarcane", "pot", "sun", "festival", "celebration", "greeting", "banner", "uttarayan", "hindu", "tradition"],
                      cols[:3], bg, title, [f"{words} Banner", "Kite Festival Banner"], f"{words} banner with flying kites and a pongal pot.",
                      kind="background", key="background")


# ---------------------------------------------------------------- 2027 number designs
def number_2027(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#F7F2EA"])
    doc = Doc(W, H, bg)
    pals = [("#D7263D", "#F2C14E"), ("#1F3A60", "#C9A04A"), ("#111111", "#E3BC64"), ("#E8798A", "#7A5C58"), ("#2E6B4F", "#C9A04A"),
            ("#6C63FF", "#FF5DA2")]
    n = rng.choice([6, 9])
    looks = ["plain", "badge", "ribbon", "stars", "outline", "split", "underline", "circle", "box"]
    rng.shuffle(looks)
    for i, (cx, cy, t) in enumerate(_grid(n, W, H)):
        c1, c2 = pals[i % len(pals)]
        look = looks[i % len(looks)]
        font = rng.choice(["abril", "montserrat_bold", "bebas", "fredoka", "shrikhand"])
        cap = t * 0.28
        if look == "badge":
            doc.add("Numbers", Shape(circle(cx, cy, t * 0.42), fill=c1))
            _text(doc, "Numbers", "2027", cx, cy, cap * 0.9, t * 0.62, "#FFFFFF", font)
            _text(doc, "Numbers", "HAPPY NEW YEAR", cx, cy - t * 0.22, t * 0.045, t * 0.5, c2, "montserrat_bold")
        elif look == "ribbon":
            _text(doc, "Numbers", "2027", cx, cy - t * 0.08, cap, t * 0.8, c1, font)
            rw, rh = t * 0.78, t * 0.12
            doc.add("Numbers", Shape(polygon([(cx - rw / 2 - rh * 0.6, cy + t * 0.2), (cx - rw / 2, cy + t * 0.2 - rh / 2), (cx + rw / 2, cy + t * 0.2 - rh / 2),
                                             (cx + rw / 2 + rh * 0.6, cy + t * 0.2), (cx + rw / 2, cy + t * 0.2 + rh / 2), (cx - rw / 2, cy + t * 0.2 + rh / 2)]), fill=c2))
            _text(doc, "Numbers", "HAPPY NEW YEAR", cx, cy + t * 0.2, rh * 0.42, rw * 0.85, "#FFFFFF", "montserrat_bold")
        elif look == "stars":
            _text(doc, "Numbers", "2027", cx, cy, cap, t * 0.8, c1, font)
            for (dx, dy, r) in ((-0.42, -0.25, 0.07), (0.44, -0.22, 0.05), (0.4, 0.26, 0.06), (-0.38, 0.27, 0.04)):
                x, y, rr = cx + dx * t, cy + dy * t, r * t
                doc.add("Numbers", Shape(polygon([(x, y - rr), (x + rr * 0.2, y - rr * 0.2), (x + rr, y), (x + rr * 0.2, y + rr * 0.2), (x, y + rr),
                                                 (x - rr * 0.2, y + rr * 0.2), (x - rr, y), (x - rr * 0.2, y - rr * 0.2)]), fill=c2))
        elif look == "outline":
            from . import fonts
            for g in fonts.text(font, "2027", cx, cy, cap, t * 0.8, c1, keep_case=True)[0]:
                doc.add("Numbers", Shape(g.path, stroke=c1, width=cap * 0.04, evenodd=True))
            _text(doc, "Numbers", "NEW YEAR", cx, cy + cap * 0.75, t * 0.05, t * 0.6, c2, "montserrat_bold")
        elif look == "split":
            from . import fonts
            w = fonts.measure(font, "2027", cap, keep_case=True)
            _text(doc, "Numbers", "20", cx - w * 0.25, cy, cap, t * 0.4, c1, font)
            _text(doc, "Numbers", "27", cx + w * 0.25, cy, cap, t * 0.4, c2, font)
        elif look == "underline":
            _text(doc, "Numbers", "2027", cx, cy - t * 0.05, cap, t * 0.8, c1, font)
            doc.add("Numbers", Shape(smooth_open([(cx - t * 0.32, cy + t * 0.18), (cx, cy + t * 0.14), (cx + t * 0.34, cy + t * 0.17)]), stroke=c2,
                                    width=t * 0.035, cap="round"))
        elif look == "circle":
            doc.add("Numbers", Shape(circle(cx, cy, t * 0.42), stroke=c1, width=t * 0.02))
            doc.add("Numbers", Shape(circle(cx, cy, t * 0.37), stroke=c2, width=t * 0.008))
            _text(doc, "Numbers", "2027", cx, cy, cap * 0.85, t * 0.6, c1, font)
        elif look == "box":
            doc.add("Numbers", Shape(rounded_rect(cx - t * 0.42, cy - t * 0.24, t * 0.84, t * 0.48, t * 0.05), fill=c1))
            _text(doc, "Numbers", "2027", cx, cy, cap * 0.85, t * 0.7, "#FFFFFF", font)
        else:
            _text(doc, "Numbers", "2027", cx, cy, cap, t * 0.8, c1, font)
            _text(doc, "Numbers", "HAPPY NEW YEAR", cx, cy + cap * 0.75, t * 0.045, t * 0.6, c2, "montserrat_bold")
    title = (f"Set of {n} Happy New Year 2027 Number Designs, Typography Logos with Stars, Ribbons and Badges for Calendar Cover, Banner, "
             "Card and Social Media")
    return doc, _info("number_2027", "2027 Number Designs Set", ["2027", "new year numbers", "typography"],
                      ["2027", "new year", "happy new year", "numbers", "typography", "logo", "lettering", "text", "calendar", "badge",
                       "ribbon", "label", "title", "header", "set", "design", "holiday", "celebration"], [c1, c2], bg, title,
                      [f"Set of {n} 2027 Number Designs", "2027 Typography Set"], f"A set of {n} 2027 number designs.")


# ---------------------------------------------------------------- Japanese New Year sale banner
def jp_sale(rng, W, H, pal):
    from .japan import gold_cloud, sheep, plum
    bg = rng.choice(["#C8102E", "#B7282E", "#FBF3E4"])
    red_bg = bg != "#FBF3E4"
    gold = "#E2B25B"
    ink = "#FFF4E0" if red_bg else "#B7282E"
    doc = Doc(W, H, bg)
    m = min(W, H)
    for (fx, fy, fw) in ((0.02, 0.08, 0.35), (0.66, 0.1, 0.32), (0.0, 0.95, 0.42), (0.6, 0.93, 0.4)):
        gold_cloud(doc, W * fx, H * fy, W * fw, m * 0.045, gold)
    # a lucky bag: a round cloth bag tied at the top
    portrait = H > W
    bx, by = (W * 0.58, H * 0.74) if portrait else (W * 0.72, H * 0.58)
    s = m * (0.28 if portrait else 0.24)
    doc.add("Bag", Shape(smooth_closed([(bx - s * 0.3, by - s * 0.55), (bx + s * 0.3, by - s * 0.55), (bx + s * 0.85, by - s * 0.05),
                                        (bx + s * 0.8, by + s * 0.6), (bx, by + s * 0.78), (bx - s * 0.8, by + s * 0.6), (bx - s * 0.85, by - s * 0.05)], 0.45),
                         fill=gold if red_bg else "#C8102E"))
    doc.add("Bag", Shape(smooth_closed([(bx - s * 0.32, by - s * 0.55), (bx - s * 0.2, by - s * 0.9), (bx, by - s * 0.7), (bx + s * 0.2, by - s * 0.92),
                                        (bx + s * 0.32, by - s * 0.55)], 0.4), fill=shade(gold if red_bg else "#C8102E", -0.15)))
    doc.add("Bag", Shape(rounded_rect(bx - s * 0.4, by - s * 0.62, s * 0.8, s * 0.14, s * 0.07), fill="#FFFFFF" if red_bg else gold))
    doc.add("Bag", Shape(circle(bx, by + s * 0.12, s * 0.3), fill="#FFFFFF"))
    _text(doc, "Bag", "LUCKY", bx, by + s * 0.06, s * 0.09, s * 0.48, "#C8102E", "montserrat_bold")
    _text(doc, "Bag", "BAG", bx, by + s * 0.2, s * 0.09, s * 0.48, "#C8102E", "montserrat_bold")
    sheep(doc, bx - s * 1.05, by + s * 0.45, s * 0.32, "#FFFFFF", "#3A2F2B", "#2A211E", "#F4A6B0")
    for k in range(5):
        a = rng.uniform(-0.5, 1.3)                                # right of and below the bag: clear of the words and the sheep
        plum(doc, bx + math.cos(a) * s * 1.2, by + math.sin(a) * s * 0.9, m * 0.025, "#FFFFFF" if red_bg else "#E8798A", gold, rng.uniform(0, 1))
    tx = W * 0.5 if portrait else W * 0.3
    y1 = H * (0.2 if portrait else 0.26)
    tw = W * (0.8 if portrait else 0.46)
    _w, cap = _text(doc, "Words", "NEW YEAR", tx, y1, m * 0.1, tw, ink, "abril")
    y2 = y1 + cap * 0.6 + m * 0.11
    _w, cap2 = _text(doc, "Words", "SALE", tx, y2, m * 0.17, tw, gold, "bebas")
    pct = rng.choice([20, 30, 50])
    bw, bh = m * 0.42, m * 0.09
    yb = y2 + cap2 * 0.6 + m * 0.04
    doc.add("Words", Shape(rounded_rect(tx - bw / 2, yb, bw, bh, bh / 2), fill=gold))
    _text(doc, "Words", f"UP TO {pct}% OFF", tx, yb + bh / 2, bh * 0.4, bw * 0.85, "#B7282E", "montserrat_bold")
    _text(doc, "Words", "2027  ·  YEAR OF THE SHEEP", tx, yb + bh + m * 0.06, m * 0.028, W * 0.4, ink, "montserrat_bold")
    title = (f"Japanese New Year Sale Banner 2027 with a Lucky Bag, Cute Sheep, Gold Clouds and Plum Blossoms, Up to {pct} Percent Off "
             "First Sale of the Year Campaign Template")
    return doc, {"kind": "calendar", "style": "jp_sale", "subject": "Japanese New Year Sale Banner 2027", "motifs": ["new year sale", "lucky bag", "sheep"],
                 "tags": ["new year sale", "japanese new year", "lucky bag", "fukubukuro", "hatsuuri", "2027", "year of the sheep", "sheep",
                          "sale", "discount", "banner", "japan", "red", "gold", "campaign", "shopping", "promotion", "clouds", "plum blossom"],
                 "colors": [bg, gold], "bg": bg, "size_class": "large_digital",
                 "title_parts": (title, ["Japanese New Year Sale Banner", "New Year Lucky Bag Sale"], "Japanese New Year 2027 sale banner with a lucky bag."),
                 "must": ["new year sale", "2027"], "generic_key": "background"}


# ---------------------------------------------------------------- halftone collage stickers
def _halftone_fill(doc, outline_path, x0, y0, x1, y1, col, step, rng):
    from .clipshape import clip
    dots = []
    j = 0
    y = y0
    while y < y1:
        x = x0 + (step / 2 if j % 2 else 0)
        while x < x1:
            r = step * 0.42 * (0.25 + 0.75 * (y - y0) / max(1e-6, y1 - y0))
            dots.append(Shape(circle(x, y, r), fill=col))
            x += step
        y += step * 0.866
        j += 1
    for d in clip(dots, outline_path):
        doc.add("Halftone", d)


def halftone_collage(rng, W, H, pal):
    bg = rng.choice(["#F3EEE3", "#FFFFFF", "#EDE6DA"])
    doc = Doc(W, H, bg)
    cols = rng.choice([["#E63946", "#F4A261", "#2A9D8F", "#3A86FF", "#FFD23F", "#FF6FB5"], ["#D7263D", "#1F3A60", "#F2C14E", "#2E6B4F"],
                       ["#FF5DA2", "#6C63FF", "#00C2A8", "#FFD23F"]])
    kinds = ["heart", "star", "flower", "sun", "bolt", "cherry", "mug", "moon", "lips", "smile"]
    n = rng.choice([9, 12])
    ks = rng.sample(kinds, min(n, len(kinds)))
    while len(ks) < n:
        ks.append(rng.choice(kinds))
    for i, ((cx, cy, t), k) in enumerate(zip(_grid(n, W, H), ks)):
        s = t * 0.36
        col = cols[i % len(cols)]
        if k == "heart":
            pts = _heart_pts(cx, cy, s)
        elif k == "star":
            pts = [(cx + math.cos(-math.pi / 2 + math.pi / 5 * j) * (s if j % 2 == 0 else s * 0.45), cy + math.sin(-math.pi / 2 + math.pi / 5 * j) * (s if j % 2 == 0 else s * 0.45))
                   for j in range(10)]
        elif k == "flower":
            pts = [(cx + math.cos(math.tau * j / 60) * s * (0.6 + 0.4 * abs(math.cos(math.tau * j / 60 * 3))),
                    cy + math.sin(math.tau * j / 60) * s * (0.6 + 0.4 * abs(math.cos(math.tau * j / 60 * 3)))) for j in range(60)]
        elif k == "sun":
            pts = [(cx + math.cos(math.pi / 12 * j) * (s if j % 2 == 0 else s * 0.75), cy + math.sin(math.pi / 12 * j) * (s if j % 2 == 0 else s * 0.75)) for j in range(24)]
        elif k == "bolt":
            pts = [(cx + px * s, cy + py * s) for px, py in [(0.1, -1), (-0.55, 0.15), (-0.05, 0.15), (-0.2, 1), (0.55, -0.2), (0.05, -0.2), (0.35, -1)]]
        elif k == "moon":
            pts = [(cx + math.cos(a) * s, cy + math.sin(a) * s) for a in [math.pi * 0.35 + math.pi * 1.3 * j / 30 for j in range(31)]]
            pts += [(cx + s * 0.35 + math.cos(a) * s * 0.75, cy - s * 0.1 + math.sin(a) * s * 0.75) for a in [math.pi * 1.55 - math.pi * 1.1 * j / 30 for j in range(31)]]
        elif k == "lips":
            pts = [(cx - s, cy), (cx - s * 0.5, cy - s * 0.45), (cx - s * 0.12, cy - s * 0.38), (cx, cy - s * 0.25), (cx + s * 0.12, cy - s * 0.38),
                   (cx + s * 0.5, cy - s * 0.45), (cx + s, cy), (cx + s * 0.4, cy + s * 0.45), (cx - s * 0.4, cy + s * 0.45)]
        elif k == "cherry":
            pts = [(cx - s * 0.35 + math.cos(math.tau * j / 30) * s * 0.42, cy + s * 0.35 + math.sin(math.tau * j / 30) * s * 0.42) for j in range(30)]
        elif k == "mug":
            pts = [(cx - s * 0.6, cy - s * 0.6), (cx + s * 0.45, cy - s * 0.6), (cx + s * 0.4, cy + s * 0.7), (cx - s * 0.55, cy + s * 0.7)]
        else:   # smile
            pts = [(cx + math.cos(math.tau * j / 40) * s, cy + math.sin(math.tau * j / 40) * s) for j in range(40)]
        path = smooth_closed(pts, 0.4) if k in ("heart", "flower", "lips", "cherry", "smile") else polygon(pts)
        # white paper cut-out border, then the colour, then halftone dots in a darker shade
        doc.add("Paper", Shape(path, fill="#FFFFFF", stroke="#FFFFFF", width=s * 0.22, join="round"))
        doc.add("Paper", Shape(path.translate(s * 0.03, s * 0.04), stroke=shade(bg, -0.12), width=s * 0.22, join="round"))
        doc.add("Paper", Shape(path, fill="#FFFFFF", stroke="#FFFFFF", width=s * 0.2, join="round"))
        doc.add("Fill", Shape(path, fill=col))
        x0, y0, x1, y1 = path.bbox()
        _halftone_fill(doc, path, x0, y0, x1, y1, shade(col, -0.3), s * 0.11, rng)
        if k == "cherry":
            doc.add("Fill", Shape(circle(cx + s * 0.4, cy + s * 0.45, s * 0.36), fill=col))
            doc.add("Fill", Shape(smooth_open([(cx - s * 0.35, cy), (cx, cy - s * 0.7), (cx + s * 0.4, cy + s * 0.1)]), stroke="#3F8F4E", width=s * 0.06))
        elif k == "mug":
            doc.add("Fill", Shape(arc(cx + s * 0.45, cy, s * 0.28, -math.pi / 2, math.pi / 2), stroke=col, width=s * 0.1))
        elif k == "smile":
            for sx in (-1, 1):
                doc.add("Fill", Shape(ellipse(cx + sx * s * 0.32, cy - s * 0.2, s * 0.08, s * 0.14), fill="#1E1E1E"))
            doc.add("Fill", Shape(arc(cx, cy + s * 0.05, s * 0.5, math.pi * 0.15, math.pi * 0.85), stroke="#1E1E1E", width=s * 0.08, cap="round"))
        # doodle sparkles around
        for _ in range(2):
            a = rng.uniform(0, math.tau)
            x, y, rr = cx + math.cos(a) * s * 1.25, cy + math.sin(a) * s * 1.2, s * 0.13
            doc.add("Doodles", Shape(polygon([(x, y - rr), (x + rr * 0.2, y - rr * 0.2), (x + rr, y), (x + rr * 0.2, y + rr * 0.2), (x, y + rr),
                                              (x - rr * 0.2, y + rr * 0.2), (x - rr, y), (x - rr * 0.2, y - rr * 0.2)]), fill="#1E1E1E"))
    title = (f"Trendy Halftone Collage Elements Set of {n}, Funky Cut Out Paper Stickers with Vintage Dot Texture and Doodles for Scrapbook and Mixed Media Design")
    return doc, _info("halftone_collage", "Halftone Collage Stickers Set", ["halftone collage", "cut out stickers", "vintage dots"],
                      ["halftone", "collage", "cut out", "sticker", "paper", "retro", "vintage", "dot texture", "y2k", "mixed media", "scrapbook",
                       "funky", "trendy", "doodle", "heart", "star", "set", "elements"], cols[:3], bg, title,
                      [f"Set of {n} Halftone Collage Stickers", "Halftone Collage Elements"], f"A set of {n} halftone collage cut-out stickers.")


# ---------------------------------------------------------------- rhinestone frames
def rhinestone_frame(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#000000", "#F7F0FF", "#111111"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    shape = rng.choice(["oval", "circle", "heart", "rect"])
    look = rng.choice(["rainbow", "pink", "silver", "gold"])
    cols = {"rainbow": GEM_COLS, "silver": ["#D9DEE8", "#BFC7D5", "#E8ECF3"], "pink": ["#FF4FA3", "#FF8CC6", "#E0218A", "#FFB3D9"],
            "gold": ["#F2C14E", "#E0A526", "#F7D774"]}[look]
    cx, cy = W / 2, H / 2
    if shape == "oval":
        pts = [(cx + math.cos(t) * W * 0.36, cy + math.sin(t) * H * 0.38) for t in [math.tau * i / 400 for i in range(400)]]
    elif shape == "circle":
        pts = [(cx + math.cos(t) * m * 0.4, cy + math.sin(t) * m * 0.4) for t in [math.tau * i / 400 for i in range(400)]]
    elif shape == "heart":
        pts = _heart_pts(cx, cy + m * 0.04, m * 0.44, 400)
    else:
        x0, y0, x1, y1 = W * 0.1, H * 0.12, W * 0.9, H * 0.88
        pts = []
        for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            for k in range(100):
                t = k / 100
                pts.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    # walk the outline, placing gems a fixed distance apart
    per = sum(math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]) for i in range(1, len(pts)))
    big = m * 0.04
    n = int(per / (big * 2.6))
    step = per / n
    acc, nxt, k = 0.0, 0.0, 0
    kinds = ["star", "round", "round", "heart"] if shape == "heart" else ["star", "round", "round"]
    for i in range(1, len(pts) + 1):
        a, b = pts[i - 1], pts[i % len(pts)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        while acc + d >= nxt and k < n:
            t = (nxt - acc) / d if d else 0
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            kind = kinds[k % len(kinds)]
            gem(doc, kind, x, y, big * (1.15 if kind == "star" else 0.8), cols[k % len(cols)])
            k += 1
            nxt += step
        acc += d
    word = {"rainbow": "Colorful Rainbow", "pink": "Pink", "silver": "Silver", "gold": "Gold"}[look]
    title = (f"{word} Rhinestone {shape.title() if shape != 'rect' else 'Rectangle'} Frame with Crystal Stars and Round Gems, Shiny Y2K Border with Copy Space"
             + (" Isolated on White" if bg == "#FFFFFF" else " on Black Background" if bg in ("#000000", "#111111") else ""))
    return doc, _info("rhinestone_frame", f"{word} Rhinestone Frame", ["rhinestone frame", "gems", "y2k border"],
                      ["rhinestone", "frame", "border", "gems", "crystal", "y2k", "sparkle", "jewel", "glamour", "copy space", "shiny", "star",
                       "decoration", "bling", shape if shape != "rect" else "rectangle"], cols[:3], bg, title,
                      [f"{word} Rhinestone Frame", "Rhinestone Frame"], f"A {shape} frame of rhinestones with space inside.")


# ---------------------------------------------------------------- label / heading kit
def label_kit(rng, W, H, pal):
    bg = "#FFFFFF"
    doc = Doc(W, H, bg)
    cols = rng.choice([["#F28C8C", "#7FB7BE", "#F6C56B", "#9BC59D", "#B39DDB"], ["#E63946", "#1D3557", "#F4A261", "#2A9D8F"],
                       ["#FF8FAB", "#6C63FF", "#00C2A8", "#FFD23F"]])
    ink = "#2B2D42"
    words = ["POINT", "CHECK", "NEW", "INFO", "TIPS", "Q&A", "NOTE", "HOT", "SALE", "MEMO", "STEP"]
    items = ["ribbon", "flag", "bubble", "cloud", "bloom", "zigzag", "number", "arrow", "underline", "tab", "badge", "heading"]
    n = rng.choice([9, 12])
    ks = rng.sample(items, n)
    for i, ((cx, cy, t), k) in enumerate(zip(_grid(n, W, H), ks)):
        col = cols[i % len(cols)]
        s = t * 0.4
        word = words[i % len(words)]
        if k == "ribbon":
            doc.add("Labels", Shape(polygon([(cx - s, cy - s * 0.18), (cx + s, cy - s * 0.18), (cx + s * 0.85, cy), (cx + s, cy + s * 0.18),
                                             (cx - s, cy + s * 0.18), (cx - s * 0.85, cy)]), fill=col))
            _text(doc, "Words", word, cx, cy, s * 0.16, s * 1.4, "#FFFFFF", "montserrat_bold")
        elif k == "flag":
            doc.add("Labels", Shape(polygon([(cx - s * 0.8, cy - s * 0.6), (cx - s * 0.8, cy + s * 0.8)], closed=False), stroke=ink, width=s * 0.05))
            doc.add("Labels", Shape(polygon([(cx - s * 0.78, cy - s * 0.6), (cx + s * 0.8, cy - s * 0.35), (cx - s * 0.78, cy - s * 0.05)]), fill=col))
            _text(doc, "Words", word, cx - s * 0.25, cy - s * 0.33, s * 0.13, s * 0.75, "#FFFFFF", "montserrat_bold")
        elif k == "bubble":
            doc.add("Labels", Shape(rounded_rect(cx - s, cy - s * 0.5, 2 * s, s * 0.85, s * 0.18), fill=col))
            doc.add("Labels", Shape(polygon([(cx - s * 0.4, cy + s * 0.33), (cx - s * 0.55, cy + s * 0.7), (cx - s * 0.1, cy + s * 0.33)]), fill=col))
            _text(doc, "Words", word, cx, cy - s * 0.08, s * 0.22, s * 1.5, "#FFFFFF", "montserrat_bold")
        elif k == "cloud":
            for (dx, dy, r) in ((-0.55, 0.1, 0.38), (-0.1, -0.2, 0.5), (0.45, -0.05, 0.42), (0.1, 0.25, 0.4), (-0.4, 0.3, 0.3), (0.6, 0.3, 0.28)):
                doc.add("Labels", Shape(circle(cx + dx * s, cy + dy * s, r * s), fill=col))
            _text(doc, "Words", word, cx, cy + s * 0.05, s * 0.2, s * 1.2, "#FFFFFF", "montserrat_bold")
        elif k == "bloom":
            pts = [(cx + math.cos(math.tau * j / 96) * s * (0.88 + 0.12 * math.cos(math.tau * j / 96 * 12)),
                    cy + math.sin(math.tau * j / 96) * s * (0.88 + 0.12 * math.cos(math.tau * j / 96 * 12))) for j in range(96)]
            doc.add("Labels", Shape(polygon(pts), fill=col))
            _text(doc, "Words", word, cx, cy, s * 0.24, s * 1.3, "#FFFFFF", "montserrat_bold")
        elif k == "zigzag":
            doc.add("Labels", Shape(star(cx, cy, s, s * 0.84, 20), fill=col))
            _text(doc, "Words", word, cx, cy, s * 0.24, s * 1.25, "#FFFFFF", "montserrat_bold")
        elif k == "number":
            doc.add("Labels", Shape(circle(cx - s * 0.65, cy, s * 0.32), fill=col))
            _text(doc, "Words", f"{(i % 9) + 1:02d}", cx - s * 0.65, cy, s * 0.22, s * 0.5, "#FFFFFF", "montserrat_bold")
            for k2, f in enumerate((0.0, 0.22)):
                doc.add("Labels", Shape(rounded_rect(cx - s * 0.2, cy - s * 0.18 + f * s, s * (1.1 if k2 == 0 else 0.8), s * 0.09, s * 0.045), fill=mix(col, bg, 0.55)))
        elif k == "arrow":
            doc.add("Labels", Shape(polygon([(cx - s, cy - s * 0.25), (cx + s * 0.55, cy - s * 0.25), (cx + s, cy), (cx + s * 0.55, cy + s * 0.25),
                                             (cx - s, cy + s * 0.25)]), fill=col))
            _text(doc, "Words", word, cx - s * 0.1, cy, s * 0.2, s * 1.2, "#FFFFFF", "montserrat_bold")
        elif k == "underline":
            _text(doc, "Words", word, cx, cy - s * 0.15, s * 0.3, s * 1.6, ink, "montserrat_bold")
            doc.add("Labels", Shape(smooth_open([(cx - s * 0.9, cy + s * 0.22), (cx - s * 0.2, cy + s * 0.14), (cx + s * 0.4, cy + s * 0.2), (cx + s * 0.9, cy + s * 0.12)]),
                                    stroke=col, width=s * 0.14, cap="round"))
        elif k == "tab":
            doc.add("Labels", Shape(rounded_rect(cx - s, cy - s * 0.45, s * 0.75, s * 0.28, s * 0.08), fill=col))
            doc.add("Labels", Shape(rounded_rect(cx - s, cy - s * 0.25, 2 * s, s * 0.75, s * 0.06), stroke=col, width=s * 0.05))
            _text(doc, "Words", word, cx - s * 0.62, cy - s * 0.31, s * 0.12, s * 0.65, "#FFFFFF", "montserrat_bold")
        elif k == "badge":
            doc.add("Labels", Shape(circle(cx, cy, s * 0.8), fill=col))
            doc.add("Labels", Shape(circle(cx, cy, s * 0.68), stroke="#FFFFFF", width=s * 0.03))
            _text(doc, "Words", word, cx, cy, s * 0.24, s * 1.1, "#FFFFFF", "montserrat_bold")
        else:   # heading bar
            doc.add("Labels", Shape(rect(cx - s, cy - s * 0.25, s * 0.08, s * 0.5), fill=col))
            doc.add("Labels", Shape(rect(cx - s * 0.92, cy - s * 0.25, s * 1.9, s * 0.5), fill=mix(col, bg, 0.75)))
            _text(doc, "Words", word, cx - s * 0.1, cy, s * 0.2, s * 1.3, ink, "montserrat_bold")
    title = (f"Set of {n} Heading Labels and Decorative Text Frames: Ribbons, Flags, Speech Bubbles, Wavy and Zigzag Badges, Numbered "
             "Headings and Brush Underlines for Presentations, Documents and Social Media")
    return doc, _info("label_kit", "Heading Labels and Text Frames Set", ["heading labels", "ribbons", "speech bubbles"],
                      ["label", "heading", "ribbon", "flag", "speech bubble", "badge", "banner", "text frame", "callout", "point", "tag",
                       "sticker", "presentation", "document", "infographic", "set", "flat", "decoration"], cols[:3], bg, title,
                      [f"Set of {n} Heading Labels", "Heading Labels Set"], f"A set of {n} heading labels and text frames.")


# ---------------------------------------------------------------- scrapbook kit
def scrapbook_kit(rng, W, H, pal):
    bg = rng.choice(["#F3EEE3", "#FFFFFF", "#EFE7DA"])
    doc = Doc(W, H, bg)
    cols = rng.choice([["#F28C8C", "#7FB7BE", "#F6C56B", "#9BC59D", "#B39DDB"], ["#E9C46A", "#E76F51", "#2A9D8F", "#264653"],
                       ["#FFB3C6", "#BDE0FE", "#FFF3B0", "#CDEAC0"]])
    ink = "#2B2D42"
    from .clipshape import clip
    items = ["tape", "tape", "note", "note", "clip", "torn", "arrow", "polaroid", "star", "heart", "tape", "note"]
    n = rng.choice([9, 12])
    ks = rng.sample(items, n)
    for i, ((cx, cy, t), k) in enumerate(zip(_grid(n, W, H), ks)):
        col = cols[i % len(cols)]
        s = t * 0.4
        a = rng.uniform(-0.35, 0.35)
        if k == "tape":
            w, h = s * 1.8, s * 0.45
            pts = [(-w / 2, -h / 2)]
            for j in range(7):
                pts.append((w / 2 + (s * 0.04 if j % 2 else 0), -h / 2 + h * j / 6))
            pts.append((-w / 2, h / 2))
            for j in range(6, -1, -1):
                pts[-1:] = pts[-1:]
                pts.append((-w / 2 - (s * 0.04 if j % 2 else 0), -h / 2 + h * j / 6))
            rp = polygon([(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in pts])
            doc.add("Tape", Shape(rp, fill=col))
            stripes = [Shape(polygon([(cx - w + j * s * 0.3, cy - w), (cx - w + j * s * 0.3 + s * 0.12, cy - w), (cx - w + j * s * 0.3 + s * 0.12 + w * 2, cy + w),
                                      (cx - w + j * s * 0.3 + w * 2, cy + w)]), fill=mix(col, "#FFFFFF", 0.45)) for j in range(0, 16)]
            if rng.random() < 0.6:
                for sh in clip(stripes, rp):
                    doc.add("Tape", sh)
        elif k == "note":
            doc.add("Notes", Shape(rect(cx - s * 0.7, cy - s * 0.68, s * 1.5, s * 1.5).rotate(a, cx + s * 0.05, cy + s * 0.08), fill=shade(bg, -0.1)))
            note = polygon([(cx - s * 0.75, cy - s * 0.75), (cx + s * 0.75, cy - s * 0.75), (cx + s * 0.75, cy + s * 0.45), (cx + s * 0.45, cy + s * 0.75),
                            (cx - s * 0.75, cy + s * 0.75)]).rotate(a, cx, cy)
            doc.add("Notes", Shape(note, fill=col))
            doc.add("Notes", Shape(polygon([(cx + s * 0.75, cy + s * 0.45), (cx + s * 0.45, cy + s * 0.45), (cx + s * 0.45, cy + s * 0.75)]).rotate(a, cx, cy),
                                   fill=shade(col, -0.15)))
            for j in range(3):
                doc.add("Notes", Shape(polygon([(cx - s * 0.5, cy - s * 0.25 + j * s * 0.28), (cx + s * 0.5, cy - s * 0.25 + j * s * 0.28)], closed=False).rotate(a, cx, cy),
                                       stroke=shade(col, -0.2), width=s * 0.03))
            doc.add("Notes", Shape(circle(cx, cy - s * 0.62, s * 0.09).rotate(a, cx, cy), fill="#E63946"))
        elif k == "clip":
            p = Path()
            p.M(cx - s * 0.15, cy + s * 0.5)
            p.L(cx - s * 0.15, cy - s * 0.6)
            arc(cx, cy - s * 0.6, s * 0.15, math.pi, math.tau, path=p, move=False)
            p.L(cx + s * 0.15, cy + s * 0.75)
            arc(cx, cy + s * 0.75, s * 0.25, 0, math.pi, path=p, move=False)
            p.L(cx - s * 0.25, cy - s * 0.75)
            arc(cx, cy - s * 0.75, s * 0.25, math.pi, math.tau, path=p, move=False)
            p.L(cx + s * 0.25, cy + s * 0.4)
            doc.add("Clips", Shape(p.rotate(a, cx, cy), stroke="#8D99AE", width=s * 0.07, cap="round", join="round"))
        elif k == "torn":
            pts = []
            for j in range(13):
                pts.append((cx - s * 0.8 + s * 1.6 * j / 12, cy - s * 0.6 + rng.uniform(-1, 1) * s * 0.05))
            for j in range(13):
                pts.append((cx + s * 0.8 - s * 1.6 * j / 12, cy + s * 0.6 + rng.uniform(-1, 1) * s * 0.07))
            tp = polygon(pts).rotate(a, cx, cy)
            doc.add("Paper", Shape(tp, fill="#FFFFFF"))
            lines = [Shape(polygon([(cx - s, cy - s * 0.45 + j * s * 0.2), (cx + s, cy - s * 0.45 + j * s * 0.2)], closed=False).rotate(a, cx, cy),
                           stroke="#BDE0FE", width=s * 0.02) for j in range(6)]
            for sh in clip(lines, tp):
                doc.add("Paper", sh)
        elif k == "arrow":
            pts = [(cx - s * 0.9, cy + s * 0.4), (cx - s * 0.3, cy - s * 0.2), (cx + s * 0.2, cy + s * 0.1), (cx + s * 0.8, cy - s * 0.45)]
            doc.add("Doodles", Shape(smooth_open(pts), stroke=ink, width=s * 0.06, cap="round"))
            doc.add("Doodles", Shape(polygon([(cx + s * 0.5, cy - s * 0.5), (cx + s * 0.8, cy - s * 0.45), (cx + s * 0.7, cy - s * 0.15)], closed=False),
                                     stroke=ink, width=s * 0.06, cap="round", join="round"))
        elif k == "polaroid":
            pr = rect(cx - s * 0.7, cy - s * 0.8, s * 1.4, s * 1.6).rotate(a, cx, cy)
            doc.add("Photos", Shape(rect(cx - s * 0.66, cy - s * 0.74, s * 1.4, s * 1.6).rotate(a, cx + s * 0.04, cy + s * 0.06), fill=shade(bg, -0.1)))
            doc.add("Photos", Shape(pr, fill="#FFFFFF"))
            doc.add("Photos", Shape(rect(cx - s * 0.58, cy - s * 0.68, s * 1.16, s * 1.1).rotate(a, cx, cy), fill=mix(col, "#FFFFFF", 0.3)))
        elif k == "star":
            pts = [(cx + math.cos(-math.pi / 2 + math.pi / 5 * j) * (s * 0.8 if j % 2 == 0 else s * 0.36) + rng.uniform(-1, 1) * s * 0.03,
                    cy + math.sin(-math.pi / 2 + math.pi / 5 * j) * (s * 0.8 if j % 2 == 0 else s * 0.36)) for j in range(10)]
            doc.add("Doodles", Shape(polygon(pts), stroke=ink, width=s * 0.05, join="round"))
        else:
            doc.add("Doodles", Shape(smooth_closed(_heart_pts(cx, cy, s * 0.75, 24), 0.3), stroke=ink, width=s * 0.05))
    title = (f"Scrapbook Elements Set of {n}: Washi Masking Tape Strips, Sticky Notes, Paper Clips, Torn Notebook Paper, Photo Frame and "
             "Doodle Arrows for Journal, Planner and Collage")
    return doc, _info("scrapbook_kit", "Scrapbook Elements Set", ["scrapbook", "washi tape", "sticky notes"],
                      ["scrapbook", "washi tape", "masking tape", "sticky note", "paper clip", "torn paper", "notebook", "doodle", "arrow",
                       "polaroid", "photo frame", "journal", "planner", "collage", "stationery", "set", "elements", "memo"], cols[:3], bg, title,
                      [f"Set of {n} Scrapbook Elements", "Scrapbook Elements Set"], f"A set of {n} scrapbook elements.")
