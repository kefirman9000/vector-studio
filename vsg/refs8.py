"""More element sets from the reference pages, drawn from scratch with simple geometry:
  candy_canes      - a Christmas candy collection: striped canes (one with a bow), peppermint swirls, lollipops, wrapped sweets
  card_suits       - playing card symbols: hearts, diamonds, clubs and spades in solid, outline, badge and card styles
  soap_bubbles     - see-through soap bubbles with rainbow sheen and highlights
  ink_splatters    - ink splashes, drops and spatters
"""
import math

from .core import Doc, Shape, circle, ellipse, polygon, rect, rounded_rect, smooth_closed, smooth_open, mix, shade
from .refs7 import _info, _grid, _rot, _lens, _bow


def _taper(pts, w0, w1, wmid=None):
    """A filled stroke along pts whose width goes w0 -> (wmid) -> w1."""
    left, right = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        t = i / (n - 1)
        if wmid is None:
            w = w0 + (w1 - w0) * t
        else:
            w = (w0 + (wmid - w0) * t * 2) if t < 0.5 else (wmid + (w1 - wmid) * (t - 0.5) * 2)
        w /= 2
        left.append((x - dy / ln * w, y + dx / ln * w))
        right.append((x + dy / ln * w, y - dx / ln * w))
    return polygon(left + right[::-1])


def _heart_pts(cx, cy, s, n=80):
    return [(cx + s * 16 * math.sin(t) ** 3 / 17, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
            for t in [math.tau * j / n for j in range(n)]]


# ---------------------------------------------------------------- candy canes and sweets
CANDY = [("#D7263D", "#FFFFFF", "#2E7D4F"), ("#C8102E", "#FFFFFF", "#C8102E"), ("#E85D9E", "#FFFFFF", "#7E4AB8"),
         ("#2E8B57", "#FFFFFF", "#D7263D")]


def _stripes_clip(doc, L, outline_path, cx, cy, size, col, n=14, ang=-0.7, width=0.35):
    from .clipshape import clip
    shapes = []
    step = size * 2 / n
    for k in range(-n, n + 1):
        x = cx + k * step
        pts = [(x - step * width, cy - size * 2), (x + step * width, cy - size * 2), (x + step * width, cy + size * 2), (x - step * width, cy + size * 2)]
        shapes.append(Shape(polygon(_rot(pts, ang, cx, cy)), fill=col))
    for sh in clip(shapes, outline_path):
        doc.add(L, sh)


def _cane(doc, cx, cy, s, red, white, bow=None, flip=False):
    L = "Candy"
    d = -1 if flip else 1
    w = s * 0.23
    pts = [(cx, cy + s * 0.75)] + [(cx, cy + s * 0.75 - s * 1.35 * t) for t in [i / 10 for i in range(1, 11)]]
    pts = pts[:-1] + [(cx + d * (s * 0.22 - math.cos(a) * s * 0.22), cy - s * 0.6 - math.sin(a) * s * 0.22) for a in [math.pi * i / 24 for i in range(25)]]
    pts += [(pts[-1][0], pts[-1][1] + s * 0.18)]
    body = _union_paths([_taper(pts, w, w, w), circle(pts[0][0], pts[0][1], w / 2), circle(pts[-1][0], pts[-1][1], w / 2)])
    doc.add(L, Shape(body, fill=white, stroke=shade(red, -0.15), width=w * 0.08, evenodd=True))
    _stripes_clip(doc, L, body, cx + d * s * 0.1, cy, s, red, 12, -0.75 * d, 0.3)
    _stripes_clip(doc, L, body, cx + d * s * 0.1 + s * 0.06, cy, s, shade(red, 0.55), 12, -0.75 * d, 0.07)
    doc.add(L, Shape(smooth_open([(x - d * w * 0.25, y) for x, y in pts[2:9]]), stroke=mix(white, "#FFFFFF", 1.0), width=w * 0.12, cap="round"))
    if bow:
        _bow(doc, "Bows", cx, cy - s * 0.15, s * 0.3, bow)


def _peppermint(doc, cx, cy, r, red, white, wrapped=False):
    L = "Candy"
    if wrapped:
        for d in (-1, 1):
            doc.add(L, Shape(polygon([(cx + d * r * 0.8, cy), (cx + d * r * 1.7, cy - r * 0.6), (cx + d * r * 1.55, cy - r * 0.2), (cx + d * r * 1.75, cy),
                                      (cx + d * r * 1.55, cy + r * 0.2), (cx + d * r * 1.7, cy + r * 0.6)]), fill=mix(white, "#DDE6EE", 0.5)))
    doc.add(L, Shape(circle(cx, cy, r), fill=white))
    for k in range(8):
        a = math.tau * k / 8
        pts = [(cx, cy)] + [(cx + math.cos(a + 0.4 * t + 0.35) * r * t, cy + math.sin(a + 0.4 * t + 0.35) * r * t) for t in [i / 8 for i in range(1, 9)]]
        pts += [(cx + math.cos(a + 0.4 * t) * r * t, cy + math.sin(a + 0.4 * t) * r * t) for t in [i / 8 for i in range(8, 0, -1)]]
        doc.add(L, Shape(polygon(pts), fill=red))
    doc.add(L, Shape(circle(cx, cy, r), fill=None, stroke=shade(red, -0.2), width=r * 0.04))
    doc.add(L, Shape(smooth_open([(cx - r * 0.72, cy - r * 0.3), (cx - r * 0.55, cy - r * 0.55)]), stroke="#FFFFFF", width=r * 0.08, cap="round"))


def _lollipop(doc, cx, cy, r, cols):
    L = "Candy"
    doc.add(L, Shape(rounded_rect(cx - r * 0.07, cy + r * 0.8, r * 0.14, r * 1.5, r * 0.07), fill="#F2EDE4"))
    doc.add(L, Shape(circle(cx, cy, r), fill=cols[1]))
    pts = []
    for i in range(160):
        t = i / 159
        a = t * 3.2 * math.tau
        pts.append((cx + math.cos(a) * r * 0.92 * t, cy + math.sin(a) * r * 0.92 * t))
    doc.add(L, Shape(smooth_open(pts), stroke=cols[0], width=r * 0.16, cap="round"))
    doc.add(L, Shape(smooth_open([(cx - r * 0.6, cy - r * 0.45), (cx - r * 0.3, cy - r * 0.72)]), stroke="#FFFFFF", width=r * 0.1, cap="round"))


def _wrapped(doc, cx, cy, r, col):
    L = "Candy"
    for d in (-1, 1):
        doc.add(L, Shape(polygon([(cx + d * r * 0.9, cy - r * 0.15), (cx + d * r * 1.75, cy - r * 0.6), (cx + d * r * 1.6, cy), (cx + d * r * 1.75, cy + r * 0.6),
                                  (cx + d * r * 0.9, cy + r * 0.15)]), fill=shade(col, -0.15)))
    doc.add(L, Shape(ellipse(cx, cy, r, r * 0.68), fill=col))
    for k in (-0.45, 0.0, 0.45):
        doc.add(L, Shape(polygon([(cx + (k - 0.12) * r, cy - r * 0.62), (cx + (k + 0.12) * r, cy - r * 0.62), (cx + (k - 0.05) * r, cy + r * 0.62),
                                  (cx + (k - 0.29) * r, cy + r * 0.62)]), fill=shade(col, 0.5)))
    doc.add(L, Shape(smooth_open([(cx - r * 0.6, cy - r * 0.28), (cx - r * 0.25, cy - r * 0.5)]), stroke="#FFFFFF", width=r * 0.1, cap="round"))


def candy_canes(rng, W, H, pal=None):
    red, white, acc = rng.choice(CANDY)
    bg = rng.choice(["#FFFFFF", "#FBF7EF", "#EAF4EF", "#FDF0F2"])
    doc = Doc(W, H, bg)
    for name in ("Candy", "Bows"):
        doc.layer(name)
    items = ["cane", "cane_bow", "mint", "mint_wrapped", "lolly", "wrapped", "cane_flip", "mint", "lolly"]
    rng.shuffle(items)
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.04)):
        s = min(cw, ch) * 0.5
        it = items[i]
        if it.startswith("cane"):
            _cane(doc, cx, cy, s, red, white, bow=acc if it == "cane_bow" and acc != red else ("#D4A537" if it == "cane_bow" else None),
                  flip=it == "cane_flip")
        elif it.startswith("mint"):
            _peppermint(doc, cx, cy, s * (0.42 if it == "mint_wrapped" else 0.55), red, white, it == "mint_wrapped")
        elif it == "lolly":
            _lollipop(doc, cx, cy - s * 0.3, s * 0.48, (red, white))
        else:
            _wrapped(doc, cx, cy, s * 0.42, rng.choice([red, acc, "#D4A537"]))
    title = ("Set of Christmas Candy Canes, Peppermint Swirl Candies, Lollipops and Wrapped Sweets, Striped Holiday Candy Collection, "
             "Isolated Vector Clipart")
    return doc, _info("candy_canes", "Christmas Candy Cane Collection", title,
                      ["Christmas Candy Cane Collection", "Set of Candy Canes and Peppermints", "Holiday Candy Set"],
                      "Candy canes (one with a bow), peppermint swirls, lollipops and wrapped sweets.",
                      ["candy cane", "peppermint", "lollipop", "candy", "sweets", "christmas", "holiday", "striped", "xmas", "dessert",
                       "winter", "festive", "set", "isolated", "clipart"], [red, white, acc], bg)


# ---------------------------------------------------------------- playing card suits
def _suit(kind, cx, cy, s):
    """A filled path for one suit, about 2 s tall."""
    if kind == "heart":
        return polygon(_heart_pts(cx, cy - s * 0.05, s * 1.05))
    if kind == "diamond":
        pts = []
        for i in range(4):
            a, b = [(cx, cy - s), (cx + s * 0.72, cy), (cx, cy + s), (cx - s * 0.72, cy)][i], [(cx + s * 0.72, cy), (cx, cy + s), (cx - s * 0.72, cy), (cx, cy - s)][i]
            for t in [j / 8 for j in range(8)]:
                mx, my = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                k = math.sin(math.pi * t) * s * 0.06
                pts.append((mx + (cx - mx) * k / s, my + (cy - my) * k / s))
        return polygon(pts)
    if kind == "spade":
        hp = _heart_pts(cx, cy + s * 0.05, s * 0.95)
        hp = [(x, 2 * cy - y) for x, y in hp]
        return polygon(hp)
    return None


def _add_suit(doc, L, kind, cx, cy, s, fill, stroke=None, lw=0.0):
    """Clubs and spades have stems; clubs are three circles."""
    if kind == "club":
        parts = [circle(cx, cy - s * 0.42, s * 0.36), circle(cx - s * 0.42, cy + s * 0.12, s * 0.36), circle(cx + s * 0.42, cy + s * 0.12, s * 0.36),
                 circle(cx, cy, s * 0.2)]
    else:
        parts = [_suit(kind, cx, cy, s)]
    if kind in ("club", "spade"):
        parts.append(smooth_closed([(cx - s * 0.06, cy + s * 0.2), (cx + s * 0.06, cy + s * 0.2), (cx + s * 0.18, cy + s * 0.88),
                                    (cx + s * 0.32, cy + s * 0.98), (cx - s * 0.32, cy + s * 0.98), (cx - s * 0.18, cy + s * 0.88)], 0.4))
    if stroke:
        try:
            doc.add(L, Shape(_union_paths(parts), fill=fill, stroke=stroke, width=lw, evenodd=True))
            return
        except Exception:
            pass
    for p in parts:
        doc.add(L, Shape(p, fill=fill, stroke=stroke, width=lw))


def _union_paths(paths):
    from .outline import _fill_polys, _union, _to_path
    polys = []
    for p in paths:
        polys += _fill_polys(p, 1.0)
    return _to_path(_union(polys))


SUIT_RED, SUIT_BLACK = "#D62839", "#1B1B1F"


def card_suits(rng, W, H, pal=None):
    from . import fonts as _F
    bg = rng.choice(["#FFFFFF", "#F6F2EA", "#0F5132", "#14213D"])
    dark_bg = bg in ("#0F5132", "#14213D")
    doc = Doc(W, H, bg)
    for name in ("Cards", "Suits", "Text"):
        doc.layer(name)
    kinds = ["heart", "diamond", "club", "spade"]
    styles = ["solid", "outline", "badge", "card"]
    rng.shuffle(styles)
    cells = _grid(16, W, H, 0.04)
    for i, (cx, cy, cw, ch) in enumerate(cells):
        st = styles[i // 4]
        kind = kinds[i % 4]
        col = SUIT_RED if kind in ("heart", "diamond") else (SUIT_BLACK if not dark_bg else "#F5F1E8")
        s = min(cw, ch) * 0.3
        if st == "solid":
            _add_suit(doc, "Suits", kind, cx, cy, s, col)
        elif st == "outline":
            _add_suit(doc, "Suits", kind, cx, cy, s, None, col, s * 0.08)
        elif st == "badge":
            doc.add("Cards", Shape(circle(cx, cy, s * 1.45), fill=col))
            doc.add("Cards", Shape(circle(cx, cy, s * 1.3), fill=None, stroke="#FFFFFF", width=s * 0.05))
            _add_suit(doc, "Suits", kind, cx, cy - s * 0.02, s * 0.72, "#FFFFFF")
        else:
            cwid, chei = min(cw * 0.7, ch * 0.9 * 0.7), min(ch * 0.9, cw * 0.7 / 0.7)
            x0, y0 = cx - cwid / 2, cy - chei / 2
            doc.add("Cards", Shape(rounded_rect(x0 + cwid * 0.03, y0 + cwid * 0.04, cwid, chei, cwid * 0.08), fill=mix(bg, "#000000", 0.18)))
            doc.add("Cards", Shape(rounded_rect(x0, y0, cwid, chei, cwid * 0.08), fill="#FFFFFF", stroke="#D9D9D9", width=cwid * 0.01))
            col = SUIT_RED if kind in ("heart", "diamond") else SUIT_BLACK      # always dark ink on the white card
            _add_suit(doc, "Suits", kind, cx, cy, cwid * 0.2, col)
            for flip in (False, True):
                tx, ty = (x0 + cwid * 0.13, y0 + chei * 0.11) if not flip else (x0 + cwid * 0.87, y0 + chei * 0.89)
                shapes, *_ = _F.text("playfair", "A", tx, ty, chei * 0.09, cwid * 0.2, col, keep_case=True)
                for sh in shapes:
                    if flip:
                        sh.path = sh.path.rotate(math.pi, tx, ty)
                    doc.add("Text", sh)
                _add_suit(doc, "Suits", kind, tx, ty + (chei * 0.09 if not flip else -chei * 0.09), cwid * 0.05, col)
    title = ("Playing Card Symbols Set, Hearts, Diamonds, Clubs and Spades Suits in Solid, Outline, Round Badge and Ace Card Styles, "
             "Casino and Poker Icons")
    return doc, _info("card_suits", "Playing Card Symbols Set", title, ["Playing Card Symbols Set", "Card Suits Icons Set", "Poker Suits Set"],
                      "The four card suits in four styles: solid, outline, round badges and ace cards.",
                      ["playing cards", "card suits", "hearts", "diamonds", "clubs", "spades", "poker", "casino", "ace", "gambling",
                       "game", "icon", "symbol", "set", "isolated"], [SUIT_RED, SUIT_BLACK], bg)


# ---------------------------------------------------------------- soap bubbles
SHEEN = ["#FF8FB1", "#FFD36E", "#8FF0C8", "#7FC8FF", "#B79CFF", "#FF9F7A"]


def _bubble(doc, cx, cy, r, bg, rot):
    L = "Bubbles"
    doc.add(L, Shape(circle(cx, cy, r), fill=mix(bg, "#FFFFFF", 0.08)))
    rings = 26
    for k in range(rings):
        t = k / (rings - 1)
        rr = r * (1 - 0.13 * t)
        a0 = rot + t * 1.3
        for j in range(3):
            c = SHEEN[(k // 4 + j * 2) % len(SHEEN)]
            a = a0 + j * math.tau / 3
            pts = [(cx + math.cos(a + q * 1.6 / 12) * rr, cy + math.sin(a + q * 1.6 / 12) * rr) for q in range(13)]
            doc.add(L, Shape(smooth_open(pts), stroke=mix(c, bg, 0.35 + 0.55 * t), width=r * 0.012, cap="round"))
    doc.add(L, Shape(circle(cx, cy, r), fill=None, stroke=mix("#FFFFFF", bg, 0.35), width=r * 0.015))
    hl = [(cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78) for a in [math.pi * 1.1 + i * 0.07 for i in range(9)]]
    doc.add(L, Shape(_taper(hl, r * 0.02, r * 0.02, r * 0.09), fill="#FFFFFF"))
    doc.add(L, Shape(ellipse(cx + r * 0.5, cy + r * 0.48, r * 0.07, r * 0.04, -0.8), fill=mix("#FFFFFF", bg, 0.25)))
    doc.add(L, Shape(circle(cx - r * 0.38, cy - r * 0.62, r * 0.05), fill="#FFFFFF"))


def soap_bubbles(rng, W, H, pal=None):
    bg = rng.choice(["#0E2A47", "#1B1F3B", "#11463F", "#2A1B3D", "#7FB7E6", "#9AD1D4"])
    doc = Doc(W, H, bg)
    doc.layer("Bubbles")
    look = rng.choice(["set", "set", "float"])
    if look == "set":
        for i, (cx, cy, cw, ch) in enumerate(_grid(6, W, H, 0.05)):
            r = min(cw, ch) * rng.uniform(0.3, 0.4)
            _bubble(doc, cx, cy, r, bg, rng.uniform(0, math.tau))
        title = ("Set of Realistic Soap Bubbles with Rainbow Reflection and Highlights, Transparent Iridescent Bubbles, Isolated Vector "
                 "Elements")
        sub = "Realistic Soap Bubbles Set"
    else:
        placed = []
        s = min(W, H)
        for _ in range(400):
            if len(placed) >= 26:
                break
            r = s * rng.choice([0.03, 0.05, 0.07, 0.1, 0.14, 0.18])
            x, y = rng.uniform(r, W - r), rng.uniform(r, H - r)
            if all(math.hypot(x - a, y - b) > r + c + s * 0.01 for a, b, c in placed):
                placed.append((x, y, r))
        for x, y, r in sorted(placed, key=lambda p: p[2]):
            _bubble(doc, x, y, r, bg, rng.uniform(0, math.tau))
        title = ("Floating Soap Bubbles Background, Realistic Transparent Iridescent Bubbles with Rainbow Reflections, Vector "
                 "Illustration")
        sub = "Floating Soap Bubbles"
    return doc, _info("soap_bubbles", sub, title, [sub, "Realistic Soap Bubbles", "Iridescent Soap Bubbles"],
                      "See-through soap bubbles with a rainbow sheen and white highlights.",
                      ["soap bubbles", "bubbles", "iridescent", "rainbow", "transparent", "realistic", "foam", "shampoo", "bath",
                       "clean", "reflection", "glossy", "set", "kids", "fun"], SHEEN[:3], bg)


# ---------------------------------------------------------------- ink splatters
def _splat(doc, rng, cx, cy, r, col, kind):
    L = "Ink"
    if kind in ("splash", "burst"):
        n = rng.randint(9, 15) if kind == "splash" else rng.randint(16, 24)
        pts = []
        for k in range(n * 2):
            a = math.tau * k / (n * 2) + rng.uniform(-0.08, 0.08)
            rr = r * (rng.uniform(0.55, 0.75) if k % 2 else rng.uniform(0.8, 1.05 if kind == "splash" else 1.3))
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        doc.add(L, Shape(smooth_closed(pts, 0.8), fill=col))
        for k in range(rng.randint(5, 9)):
            a = rng.uniform(0, math.tau)
            d = r * rng.uniform(1.1, 1.7)
            rr = r * rng.uniform(0.03, 0.09)
            x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
            doc.add(L, Shape(circle(x, y, rr), fill=col))
            if rng.random() < 0.5:
                doc.add(L, Shape(_lens(cx + math.cos(a) * r * 0.7, cy + math.sin(a) * r * 0.7, a, d - r * 0.7, rr * 0.7), fill=col))
    elif kind == "drop":
        pts = [(cx, cy - r * 1.1)] + [(cx + math.sin(a) * r * 0.62, cy + r * 0.25 - math.cos(a) * r * 0.62) for a in [math.pi * 0.25 + math.pi * 1.5 * i / 16 for i in range(17)]]
        doc.add(L, Shape(smooth_closed(pts, 0.6), fill=col))
        doc.add(L, Shape(ellipse(cx - r * 0.22, cy + r * 0.1, r * 0.09, r * 0.2, 0.3), fill=mix(col, "#FFFFFF", 0.35)))
    elif kind == "drip":
        w = r * 1.8
        doc.add(L, Shape(rect(cx - w / 2, cy - r * 0.9, w, r * 0.35), fill=col))
        x = cx - w / 2
        while x < cx + w / 2 - r * 0.1:
            dw = r * rng.uniform(0.12, 0.28)
            dl = r * rng.uniform(0.2, 1.5)
            top = cy - r * 0.6
            doc.add(L, Shape(smooth_closed([(x, top - r * 0.05), (x + dw, top - r * 0.05), (x + dw * 0.9, top + dl), (x + dw * 0.5, top + dl + dw * 0.55),
                                            (x + dw * 0.1, top + dl)], 0.5), fill=col))
            x += dw * rng.uniform(0.9, 1.6)
    else:  # spatter: a spray of dots
        for _ in range(rng.randint(60, 110)):
            a = rng.uniform(0, math.tau)
            d = r * abs(rng.gauss(0, 0.55))
            rr = r * rng.uniform(0.01, 0.07) * (1.4 - min(1.0, d / r))
            doc.add(L, Shape(circle(cx + math.cos(a) * d, cy + math.sin(a) * d, rr), fill=col))


def ink_splatters(rng, W, H, pal=None):
    col = rng.choice(["#111111", "#111111", "#111111", "#1D3557", "#8B0000", "#C9A227"])
    bg = "#FFFFFF" if col != "#C9A227" else "#111111"
    doc = Doc(W, H, bg)
    doc.layer("Ink")
    kinds = ["splash", "burst", "drop", "drip", "spatter", "splash", "burst", "spatter", "drop"]
    rng.shuffle(kinds)
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.04)):
        r = min(cw, ch) * 0.28
        _splat(doc, rng, cx, cy, r, col, kinds[i])
    word = {"#111111": "Black", "#1D3557": "Blue", "#8B0000": "Red", "#C9A227": "Gold"}[col]
    title = (f"Set of {word} Ink Splashes, Drops, Drips and Spatters, Grunge Paint Splatter Blots and Stains, Hand Drawn Vector Elements")
    return doc, _info("ink_splatters", f"{word} Ink Splatters Set", title, [f"Set of {word} Ink Splatters", "Ink Splashes and Drops",
                                                                         "Paint Splatter Set"],
                      "Nine ink splashes, bursts, drops, drips and spatters.",
                      ["ink", "splash", "splatter", "drop", "drip", "blot", "stain", "paint", "grunge", "spray", "messy", "artistic",
                       "design elements", "set", "isolated"], [col], bg)


STYLES = {"candy_canes": "Christmas candy cane collection",
          "card_suits": "Playing card symbols set", "soap_bubbles": "Realistic soap bubbles (set or floating)",
          "ink_splatters": "Ink splashes, drops and spatters set"}
GENERATORS = {k: globals()[k] for k in STYLES}


def register(styles, generators, names):
    for k in names:
        styles[k] = STYLES[k]
        generators[k] = GENERATORS[k]
