"""More element sets from the reference pages, drawn from scratch with simple geometry:
  candy_canes      - a Christmas candy collection: striped canes (one with a bow), peppermint swirls, lollipops, wrapped sweets
  card_suits       - playing card symbols: hearts, diamonds, clubs and spades in solid, outline, badge and card styles
  soap_bubbles     - see-through soap bubbles with rainbow sheen and highlights
  ink_splatters    - ink splashes, drops and spatters
"""
import math

from .core import Doc, Shape, circle, ellipse, polygon, rect, rounded_rect, smooth_closed, smooth_open, mix, shade
from .refs7 import _info, _grid, _rot, _bow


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


def _cane_body(pts, w):
    """The cane's outline: the centre line stroked with round ends, as one closed path."""
    from .outline import _stroke_polys, _to_path
    return _to_path(_stroke_polys(Shape(polygon(pts, closed=False), stroke="#000000", width=w, cap="round"), 1.0))


def _cane_pts(cx, cy, s, d):
    pts = [(cx, cy + s * 0.75 - s * 1.35 * t) for t in [i / 10 for i in range(10)]]
    pts += [(cx + d * (s * 0.22 - math.cos(a) * s * 0.22), cy - s * 0.6 - math.sin(a) * s * 0.22) for a in [math.pi * i / 24 for i in range(25)]]
    pts += [(pts[-1][0], pts[-1][1] + s * 0.16)]
    return pts


def _cane(doc, cx, cy, s, red, white, bow=None, flip=False, wrap=None, tilt=0.0):
    L = "Candy"
    d = -1 if flip else 1
    w = s * 0.2
    pts = _cane_pts(cx, cy, s, d)
    if tilt:
        pts = _rot(pts, tilt, cx, cy)
    body = _cane_body(pts, w)
    doc.add(L, Shape(body, fill=mix(white, red, 0.12), evenodd=True))
    doc.add(L, Shape(_cane_body(pts, w * 0.62), fill=white, evenodd=True))
    _stripes_clip(doc, L, body, cx + d * s * 0.1, cy, s * 1.2, red, 14, -0.75 * d + tilt, 0.3)
    _stripes_clip(doc, L, body, cx + d * s * 0.1 + s * 0.05, cy, s * 1.2, shade(red, 0.55), 14, -0.75 * d + tilt, 0.06)
    hl = [(x - d * w * 0.22, y) for x, y in pts[1:8]]
    if tilt:
        hl = [(x - d * w * 0.22 * math.cos(tilt), y - d * w * 0.22 * math.sin(tilt)) for x, y in pts[1:8]]
    doc.add(L, Shape(smooth_open(hl), stroke="#FFFFFF", width=w * 0.12, cap="round"))
    doc.add(L, Shape(body, fill=None, stroke=shade(red, -0.25), width=w * 0.05))
    if wrap:
        for k in range(3):
            y = cy + s * (-0.1 + k * 0.22)
            doc.add("Bows", Shape(polygon([(cx - w * 0.62, y - s * 0.05), (cx + w * 0.62, y + s * 0.02), (cx + w * 0.62, y + s * 0.09),
                                           (cx - w * 0.62, y + s * 0.02)]), fill=wrap))
    if bow:
        bx, by = _rot([(cx, cy - s * 0.15)], tilt, cx, cy)[0] if tilt else (cx, cy - s * 0.15)
        _bow(doc, "Bows", bx, by, s * 0.32, bow)


def _crossed(doc, cx, cy, s, red, white, bow):
    _cane(doc, cx - s * 0.12, cy, s * 0.9, red, white, flip=False, tilt=-0.35)
    _cane(doc, cx + s * 0.12, cy, s * 0.9, red, white, flip=True, tilt=0.35)
    _bow(doc, "Bows", cx, cy + s * 0.12, s * 0.34, bow)


def _peppermint(doc, cx, cy, r, red, white, wrapped=False):
    L = "Candy"
    if wrapped:
        film = mix(white, "#C9DDEB", 0.35)
        for d in (-1, 1):
            p = polygon([(cx + d * r * 0.8, cy - r * 0.12), (cx + d * r * 1.75, cy - r * 0.62), (cx + d * r * 1.55, cy - r * 0.2), (cx + d * r * 1.8, cy),
                         (cx + d * r * 1.55, cy + r * 0.2), (cx + d * r * 1.75, cy + r * 0.62), (cx + d * r * 0.8, cy + r * 0.12)])
            doc.add(L, Shape(p, fill=film, stroke=mix(film, "#6E8BA3", 0.45), width=r * 0.03))
            for q in (-0.3, 0.0, 0.3):
                doc.add(L, Shape(polygon([(cx + d * r * 0.95, cy + q * r * 0.2), (cx + d * r * 1.6, cy + q * r * 1.5)], closed=False),
                                 stroke=mix(film, "#6E8BA3", 0.3), width=r * 0.02))
        doc.add(L, Shape(circle(cx, cy, r * 1.06), fill=film, stroke=mix(film, "#6E8BA3", 0.45), width=r * 0.03))
    doc.add(L, Shape(circle(cx, cy, r), fill=white))
    for k in range(8):
        a = math.tau * k / 8
        pts = [(cx, cy)] + [(cx + math.cos(a + 0.4 * t + 0.35) * r * t, cy + math.sin(a + 0.4 * t + 0.35) * r * t) for t in [i / 8 for i in range(1, 9)]]
        pts += [(cx + math.cos(a + 0.4 * t) * r * t, cy + math.sin(a + 0.4 * t) * r * t) for t in [i / 8 for i in range(8, 0, -1)]]
        doc.add(L, Shape(polygon(pts), fill=red))
    doc.add(L, Shape(circle(cx, cy, r), fill=None, stroke=shade(red, -0.2), width=r * 0.04))
    doc.add(L, Shape(smooth_open([(cx - r * 0.72, cy - r * 0.3), (cx - r * 0.55, cy - r * 0.55)]), stroke="#FFFFFF", width=r * 0.08, cap="round"))


def _lollipop(doc, cx, cy, r, cols, bow=None):
    L = "Candy"
    doc.add(L, Shape(rounded_rect(cx - r * 0.07, cy + r * 0.8, r * 0.14, r * 1.5, r * 0.07), fill="#F2EDE4", stroke="#B9AC98", width=r * 0.03))
    doc.add(L, Shape(circle(cx, cy, r), fill=cols[1], stroke=shade(cols[0], -0.2), width=r * 0.035))
    pts = []
    for i in range(160):
        t = i / 159
        a = t * 3.2 * math.tau
        pts.append((cx + math.cos(a) * r * 0.92 * t, cy + math.sin(a) * r * 0.92 * t))
    doc.add(L, Shape(smooth_open(pts), stroke=cols[0], width=r * 0.16, cap="round"))
    doc.add(L, Shape(smooth_open([(cx - r * 0.6, cy - r * 0.45), (cx - r * 0.3, cy - r * 0.72)]), stroke="#FFFFFF", width=r * 0.1, cap="round"))
    if bow:
        _bow(doc, "Bows", cx, cy + r * 1.05, r * 0.45, bow)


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


def _gumdrop(doc, cx, cy, r, col):
    L = "Candy"
    pts = [(cx - r, cy + r * 0.55), (cx - r * 0.85, cy - r * 0.2), (cx - r * 0.4, cy - r * 0.75), (cx + r * 0.4, cy - r * 0.75),
           (cx + r * 0.85, cy - r * 0.2), (cx + r, cy + r * 0.55)]
    doc.add(L, Shape(smooth_closed(pts, 0.5), fill=col))
    doc.add(L, Shape(ellipse(cx, cy + r * 0.55, r * 0.98, r * 0.16), fill=shade(col, -0.2)))
    for k in range(14):
        a = k * 2.4
        x, y = cx + math.cos(a) * r * 0.65 * ((k % 5) / 5 + 0.2), cy - r * 0.1 + math.sin(a) * r * 0.45 * ((k % 4) / 4 + 0.2)
        doc.add(L, Shape(circle(x, y, r * 0.045), fill=shade(col, 0.55)))
    doc.add(L, Shape(smooth_open([(cx - r * 0.55, cy - r * 0.1), (cx - r * 0.35, cy - r * 0.5)]), stroke="#FFFFFF", width=r * 0.1, cap="round"))


def _candy_item(doc, it, cx, cy, s, red, white, acc, bow, rng):
    """Draw one candy centred on (cx, cy) at size s; returns the y of its foot (for a shadow)."""
    if it == "crossed":
        _crossed(doc, cx, cy, s, red, white, bow)
        return cy + s * 0.8
    if it.startswith("cane"):
        _cane(doc, cx, cy, s, red, white, bow=bow if it == "cane_bow" else None, flip=it == "cane_flip",
              wrap=bow if it == "cane_wrap" else None)
        return cy + s * 0.86
    if it.startswith("mint"):
        r = s * (0.42 if it == "mint_wrapped" else 0.55)
        _peppermint(doc, cx, cy, r, red, white, it == "mint_wrapped")
        return cy + r * 1.08
    if it.startswith("lolly"):
        _lollipop(doc, cx, cy - s * 0.3, s * 0.48, (red, white), bow if it == "lolly_bow" else None)
        return cy - s * 0.3 + s * 0.48 * 2.32
    if it == "gumdrop":
        for k, c in enumerate([red, acc if acc != red else "#2E7D4F", "#F2C14E"]):
            _gumdrop(doc, cx + (k - 1) * s * 0.42, cy + (0 if k == 1 else s * 0.12) - (s * 0.12 if k == 1 else 0), s * 0.24, c)
        return cy + s * 0.28
    _wrapped(doc, cx, cy, s * 0.42, rng.choice([red, acc, "#D4A537"]))
    return cy + s * 0.32


def candy_canes(rng, W, H, pal=None):
    red, white, acc = rng.choice(CANDY)
    layout = rng.choice(["set", "set", "pattern"])
    dark = rng.random() < (0.5 if layout == "pattern" else 0.25)
    bg = rng.choice(["#14452F", "#7A1626", "#1C2A44"] if dark else ["#FFFFFF", "#FBF7EF", "#EAF4EF", "#FDF0F2"])
    if dark and red == "#2E8B57" and bg == "#14452F":
        bg = "#7A1626"
    doc = Doc(W, H, bg)
    for name in ("Shadows", "Candy", "Bows"):
        doc.layer(name)
    bow = acc if acc != red else "#D4A537"
    items = ["cane", "cane_bow", "crossed", "cane_wrap", "mint", "mint_wrapped", "lolly", "wrapped", "gumdrop"]
    if rng.random() < 0.5:
        items[rng.choice([4, 6, 7, 8])] = rng.choice(["cane_flip", "lolly_bow"])
    rng.shuffle(items)
    shadow = mix(bg, "#000000", 0.1 if not dark else 0.3)
    if layout == "set":
        for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.04)):
            s = min(cw, ch) * 0.5
            foot = _candy_item(doc, items[i], cx, cy, s, red, white, acc, bow, rng)
            doc.add("Shadows", Shape(ellipse(cx, foot + s * 0.03, s * (0.5 if items[i] in ("gumdrop", "crossed") else 0.32), s * 0.05), fill=shadow))
    else:
        cols = rng.choice([5, 6])
        rows = max(2, round(cols * H / W))
        rows += rows % 2
        dx, dy = W / cols, H / rows
        s = min(dx, dy) * 0.42
        pool = [it for it in items if it not in ("gumdrop", "crossed")] + ["mint", "cane_flip", "lolly"]
        k = 0
        for j in range(rows):
            for i in range(cols):
                cx = (i + 0.5 * (j % 2) + 0.25) * dx
                cy = (j + 0.5) * dy
                it = rng.choice(pool)
                k += 1
                tmp = Doc(10, 10, None)               # draw once, turned at a jaunty angle, then repeat across the edges
                for name in ("Candy", "Bows"):
                    tmp.layer(name)
                _candy_item(tmp, it, cx, cy, s * rng.uniform(0.85, 1.05), red, white, acc, bow, rng)
                ang = rng.uniform(-0.6, 0.6)
                for ox in (-W, 0, W):
                    for oy in (-H, 0, H):
                        x, y = cx + ox, cy + oy
                        if -s * 1.2 < x < W + s * 1.2 and -s * 1.2 < y < H + s * 1.2:
                            for name in ("Candy", "Bows"):
                                for sh in tmp.layer(name):
                                    sh2 = sh.moved(ox, oy)
                                    sh2.path = sh2.path.rotate(ang, x, y)
                                    doc.add(name, sh2)
        title = ("Christmas Candy Seamless Pattern, Candy Canes, Peppermint Swirls, Lollipops and Wrapped Sweets, Festive Holiday "
                 "Wrapping Paper Vector Background")
        return doc, _info("candy_canes", "Christmas Candy Seamless Pattern", title,
                          ["Christmas Candy Seamless Pattern", "Candy Cane Seamless Pattern", "Holiday Candy Pattern"],
                          "A seamless repeat of candy canes, peppermints, lollipops and wrapped sweets.",
                          ["candy cane", "peppermint", "lollipop", "candy", "seamless", "pattern", "christmas", "holiday", "xmas",
                           "wrapping paper", "repeat", "textile", "winter", "festive", "background"], [red, white, acc], bg,
                          element=False, extra={"repeats": (1, 1)})
    title = ("Set of Christmas Candy Canes, Peppermint Swirl Candies, Lollipops, Gumdrops and Wrapped Sweets, Striped Holiday Candy "
             "Collection with Bows, Isolated Vector Clipart")
    return doc, _info("candy_canes", "Christmas Candy Cane Collection", title,
                      ["Christmas Candy Cane Collection", "Set of Candy Canes and Peppermints", "Holiday Candy Set"],
                      "Candy canes (crossed, with a bow, ribbon-wrapped), peppermint swirls, lollipops, gumdrops and wrapped sweets.",
                      ["candy cane", "peppermint", "lollipop", "candy", "sweets", "christmas", "holiday", "striped", "xmas", "dessert",
                       "gumdrop", "winter", "festive", "set", "isolated", "clipart"], [red, white, acc], bg)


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
        # three round leaves with a filled heart between them; the outline is smoothed where they meet
        parts = [circle(cx, cy - s * 0.42, s * 0.42), circle(cx - s * 0.46, cy + s * 0.2, s * 0.42), circle(cx + s * 0.46, cy + s * 0.2, s * 0.42),
                 circle(cx, cy + s * 0.05, s * 0.3)]
    else:
        parts = [_suit(kind, cx, cy, s)]
    if kind in ("club", "spade"):
        # a slim stem that flares out in a smooth curve to a flat foot
        club = kind == "club"
        top, foot = (cy + s * 0.1, cy + s * 1.0) if club else (cy + s * 0.25, cy + s * 0.98)
        hw, hf, pw = (0.045, 0.3, 3.0) if club else (0.05, 0.35, 2.2)     # the club's slim stem with a curved flare
        stem = [(cx - s * hw, top), (cx + s * hw, top)]
        stem += [(cx + s * (hw + (hf - hw) * t ** pw), top + (foot - top) * t) for t in [i / 12 for i in range(1, 13)]]
        stem += [(cx - s * (hw + (hf - hw) * t ** pw), top + (foot - top) * t) for t in [i / 12 for i in range(12, 0, -1)]]
        parts.append(polygon(stem))
        try:
            path = _union_paths(parts, round_in=s * (0.02 if club else 0.07))
            if stroke:
                doc.add(L, Shape(path, fill=fill, stroke=stroke, width=lw, evenodd=True))
            else:
                doc.add(L, Shape(path, fill=fill, evenodd=True))
            return
        except Exception:
            pass
    if stroke:
        try:
            doc.add(L, Shape(_union_paths(parts), fill=fill, stroke=stroke, width=lw, evenodd=True))
            return
        except Exception:
            pass
    for p in parts:
        doc.add(L, Shape(p, fill=fill, stroke=stroke, width=lw))


def _union_paths(paths, round_in=0.0):
    """One outline for several overlapping shapes. round_in rounds the inner corners where they meet by that radius."""
    from .outline import _fill_polys, _union, _to_path, SC
    import pyclipper as pc
    polys = []
    for p in paths:
        for q in _fill_polys(p, 1.0):
            polys.append(q if pc.Orientation(q) else q[::-1])   # same winding, so overlaps merge instead of cancelling
    res = _union(polys)
    if round_in > 0:
        d = round_in * SC
        co = pc.PyclipperOffset(arc_tolerance=max(1.0, d * 0.01))
        co.AddPaths(res, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        grown = co.Execute(d)
        co = pc.PyclipperOffset(arc_tolerance=max(1.0, d * 0.01))
        co.AddPaths(grown, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        res = co.Execute(-d)
    return _to_path(res)


SUIT_RED, SUIT_BLACK = "#D62839", "#1B1B1F"


def _ace(doc, F, kind, x0, y0, cwid, chei, col, face="#FFFFFF", edge="#D9D9D9", shadow=None, ang=0.0, pivot=None, own_layer=None):
    """An ace card with its top-left corner at (x0, y0), turned ang radians about pivot."""
    pv = pivot or (x0 + cwid / 2, y0 + chei / 2)

    def put(layer, sh):
        layer = own_layer or layer          # fanned cards each keep their marks on their own layer, so they overlap properly
        if ang:
            sh.path = sh.path.rotate(ang, pv[0], pv[1])
        doc.add(layer, sh)

    if shadow:
        put("Cards", Shape(rounded_rect(x0 + cwid * 0.03, y0 + cwid * 0.04, cwid, chei, cwid * 0.08), fill=shadow))
    put("Cards", Shape(rounded_rect(x0, y0, cwid, chei, cwid * 0.08), fill=face, stroke=edge, width=cwid * 0.01))
    put("Cards", Shape(rounded_rect(x0 + cwid * 0.06, y0 + cwid * 0.06, cwid * 0.88, chei - cwid * 0.12, cwid * 0.05), fill=None,
                       stroke=mix(face, col, 0.25), width=cwid * 0.006))
    tmp = Doc(10, 10, None)
    tmp.layer("S")
    _add_suit(tmp, "S", kind, x0 + cwid / 2, y0 + chei / 2, cwid * 0.2, col)
    for flip in (False, True):
        tx, ty = (x0 + cwid * 0.14, y0 + chei * 0.11) if not flip else (x0 + cwid * 0.86, y0 + chei * 0.89)
        shapes, *_ = F.text("playfair", "A", tx, ty, chei * 0.09, cwid * 0.2, col, keep_case=True)
        for sh in shapes:
            if flip:
                sh.path = sh.path.rotate(math.pi, tx, ty)
            tmp.add("S", sh)
        _add_suit(tmp, "S", kind, tx, ty + (chei * 0.09 if not flip else -chei * 0.09), cwid * 0.05, col)
    for sh in tmp.layer("S"):
        put("Suits", sh)


def _chip(doc, kind, cx, cy, r, col, ink="#FFFFFF"):
    doc.add("Cards", Shape(circle(cx + r * 0.05, cy + r * 0.08, r), fill=mix(col, "#000000", 0.45)))
    doc.add("Cards", Shape(circle(cx, cy, r), fill=col))
    for k in range(8):
        a = math.tau * k / 8
        pts = [(cx + math.cos(a + q) * rr, cy + math.sin(a + q) * rr) for q, rr in ((-0.13, r * 0.99), (0.13, r * 0.99), (0.13, r * 0.78), (-0.13, r * 0.78))]
        doc.add("Cards", Shape(polygon(pts), fill=ink))
    doc.add("Cards", Shape(circle(cx, cy, r * 0.7), fill=shade(col, -0.12)))
    for k in range(24):
        a = math.tau * k / 24
        doc.add("Cards", Shape(polygon([(cx + math.cos(a) * r * 0.66, cy + math.sin(a) * r * 0.66),
                                        (cx + math.cos(a + 0.12) * r * 0.66, cy + math.sin(a + 0.12) * r * 0.66)], closed=False),
                               stroke=ink, width=r * 0.03, cap="round"))
    doc.add("Cards", Shape(circle(cx, cy, r * 0.56), fill=ink))
    _add_suit(doc, "Suits", kind, cx, cy - r * 0.02, r * 0.3, col)


def card_suits(rng, W, H, pal=None):
    from . import fonts as _F
    look = rng.choice(["classic", "classic", "luxury"])
    if look == "luxury":
        bg = rng.choice(["#0B0B0D", "#101820", "#0F2A1D"])
        red, black, gold = "#C9A227", "#C9A227", "#E6C766"
        face = "#151515"
    else:
        bg = rng.choice(["#FFFFFF", "#F6F2EA", "#0F5132", "#14213D"])
        red, black, gold, face = SUIT_RED, SUIT_BLACK, "#D4A537", "#FFFFFF"
    dark_bg = bg not in ("#FFFFFF", "#F6F2EA")
    doc = Doc(W, H, bg)
    for name in ("Cards", "Suits", "Text"):
        doc.layer(name)
    kinds = ["heart", "diamond", "club", "spade"]
    chips = ["#D62839", "#1B1B1F", "#2E86DE", "#2E8B57"] if look == "classic" else ["#C9A227", "#2A2A2A", "#8C6A1E", "#3A3A3A"]
    layout = rng.choice(["grid", "grid", "fan", "pattern"])
    edge = "#D9D9D9" if look == "classic" else gold

    def ink(kind, on_card=False):
        if look == "luxury":
            return gold
        if kind in ("heart", "diamond"):
            return red
        return black if (on_card or not dark_bg) else "#F5F1E8"

    if layout == "pattern":
        cols = rng.choice([6, 8])
        rows = max(2, round(cols * H / W))
        rows += rows % 2
        dx, dy = W / cols, H / rows
        sz = min(dx, dy) * rng.uniform(0.22, 0.3)
        outline = rng.random() < 0.35
        for j in range(rows):
            for i in range(cols):
                kind = kinds[(i + j * 3 + (j // 2)) % 4]
                cx, cy = (i + 0.5 * (j % 2) + 0.25) * dx, (j + 0.5) * dy
                ang = rng.choice([0.0, 0.0, rng.uniform(-0.5, 0.5)])
                tmp = Doc(10, 10, None)
                tmp.layer("Suits")
                if outline and (i + j) % 3 == 0:
                    _add_suit(tmp, "Suits", kind, cx, cy, sz, None, ink(kind), sz * 0.1)
                else:
                    _add_suit(tmp, "Suits", kind, cx, cy, sz, ink(kind))
                for ox in (-W, 0, W):
                    for oy in (-H, 0, H):
                        x, y = cx + ox, cy + oy
                        if -sz * 2 < x < W + sz * 2 and -sz * 2 < y < H + sz * 2:
                            for sh in tmp.layer("Suits"):
                                sh2 = sh.moved(ox, oy)
                                if ang:
                                    sh2.path = sh2.path.rotate(ang, x, y)
                                doc.add("Suits", sh2)
                for ox in (-W, 0, W):                         # a small dot between the suits
                    for oy in (-H, 0, H):
                        x, y = cx + dx * 0.5 + ox, cy + dy * 0.5 + oy
                        if -sz < x < W + sz and -sz < y < H + sz:
                            doc.add("Cards", Shape(circle(x, y, sz * 0.1), fill=mix(gold, bg, 0.3)))
        lux = "Gold " if look == "luxury" else ""
        title = (f"{lux}Playing Card Suits Seamless Pattern, Hearts, Diamonds, Clubs and Spades, Casino and Poker Background, Vector "
                 f"Repeat Wallpaper")
        return doc, _info("card_suits", f"{lux}Card Suits Seamless Pattern", title,
                          [f"{lux}Card Suits Seamless Pattern", "Poker Seamless Pattern", "Casino Card Suits Pattern"],
                          "A seamless repeat of hearts, diamonds, clubs and spades.",
                          ["playing cards", "card suits", "hearts", "diamonds", "clubs", "spades", "poker", "casino", "seamless",
                           "pattern", "repeat", "wallpaper", "gambling", "game", "background"], [red, black, gold], bg,
                          element=False, extra={"repeats": (1, 1)})
    if layout == "fan":
        cw_, ch_ = min(W * 0.2, H * 0.5 * 0.7), min(H * 0.5, W * 0.2 / 0.7)
        px, py = W / 2, H * 0.6
        for j, kind in enumerate(kinds):
            a = (j - 1.5) * 0.3
            doc.layer(f"Card {j + 1}")
            _ace(doc, _F, kind, px - cw_ / 2, py - ch_ * 1.0, cw_, ch_, ink(kind, True), face, edge, mix(bg, "#000000", 0.25), a,
                 (px, py + ch_ * 0.25), own_layer=f"Card {j + 1}")
        row = [(W * (0.165 + 0.23 * k), H * 0.83) for k in range(4)]
        for (x, y), kind in zip(row, kinds):
            _chip(doc, kind, x - W * 0.05, y, H * 0.085, chips[kinds.index(kind)], "#FFFFFF" if look == "classic" else gold)
            _add_suit(doc, "Suits", kind, x + W * 0.055, y, H * 0.06, ink(kind))
        sub = "Four Aces"
    else:
        styles = rng.sample(["solid", "outline", "badge", "card", "chip"], 4)
        cells = _grid(16, W, H, 0.04)
        for i, (cx, cy, cw, ch) in enumerate(cells):
            st = styles[i // 4]
            kind = kinds[i % 4]
            col = ink(kind)
            s = min(cw, ch) * 0.3
            if st == "solid":
                _add_suit(doc, "Suits", kind, cx, cy, s, col)
            elif st == "outline":
                _add_suit(doc, "Suits", kind, cx, cy, s, None, col, s * 0.08)
            elif st == "badge":
                fill = col if look == "classic" else face
                doc.add("Cards", Shape(circle(cx, cy, s * 1.45), fill=fill, stroke=gold if look == "luxury" else None, width=s * 0.06))
                doc.add("Cards", Shape(circle(cx, cy, s * 1.3), fill=None, stroke="#FFFFFF" if look == "classic" else gold, width=s * 0.04))
                _add_suit(doc, "Suits", kind, cx, cy - s * 0.02, s * 0.72, "#FFFFFF" if look == "classic" else gold)
            elif st == "chip":
                _chip(doc, kind, cx, cy, s * 1.45, chips[i % 4], "#FFFFFF" if look == "classic" else gold)
            else:
                cwid, chei = min(cw * 0.7, ch * 0.9 * 0.7), min(ch * 0.9, cw * 0.7 / 0.7)
                _ace(doc, _F, kind, cx - cwid / 2, cy - chei / 2, cwid, chei, ink(kind, True), face, edge, mix(bg, "#000000", 0.18))
        sub = "Suits"
    lux = "Gold " if look == "luxury" else ""
    if layout == "fan":
        title = (f"{lux}Playing Card Symbols Set, Four Aces Fan with Poker Chips, Hearts, Diamonds, Clubs and Spades Suits, Casino and "
                 f"Poker Vector Elements")
    else:
        title = (f"{lux}Playing Card Symbols Set, Hearts, Diamonds, Clubs and Spades Suits as Icons, Badges, Poker Chips and Ace Cards, "
                 f"Casino and Poker Elements")
    return doc, _info("card_suits", f"{lux}Playing Card Symbols Set", title,
                      [f"{lux}Playing Card Symbols Set", "Card Suits Icons Set", "Poker Suits Set"],
                      f"The four card suits: {'a fan of four aces with poker chips' if sub == 'Four Aces' else 'icons, badges, poker chips and ace cards'}.",
                      ["playing cards", "card suits", "hearts", "diamonds", "clubs", "spades", "poker", "casino", "ace", "gambling",
                       "poker chips", "game", "icon", "symbol", "set"] + (["gold", "luxury"] if lux else []), [red, black, gold], bg)


# ---------------------------------------------------------------- soap bubbles
SHEEN = ["#FF8FB1", "#FFD36E", "#8FF0C8", "#7FC8FF", "#B79CFF", "#FF9F7A"]


def _band(cx, cy, r0, r1, a0, a1, n=24):
    """A ring segment between radii r0 < r1, from angle a0 to a1."""
    outer = [(cx + math.cos(a0 + (a1 - a0) * i / n) * r1, cy + math.sin(a0 + (a1 - a0) * i / n) * r1) for i in range(n + 1)]
    inner = [(cx + math.cos(a1 - (a1 - a0) * i / n) * r0, cy + math.sin(a1 - (a1 - a0) * i / n) * r0) for i in range(n + 1)]
    return polygon(outer + inner)


def _bubble(doc, cx, cy, r, bg, rot, rng=None):
    L = "Bubbles"
    film = mix(bg, "#FFFFFF", 0.05)
    doc.add(L, Shape(circle(cx, cy, r), fill=film))
    # soft iridescent film: wide pale colour bands sweeping round the inside of the rim
    # each band fades in and out along its arc and towards the middle, in many small steps, so it reads as a soft gradient
    slices = 14 if r > 60 else 7
    for j in range(4):
        c = SHEEN[(j * 2 + int(rot * 3)) % len(SHEEN)]
        a0 = rot + j * math.tau / 4
        span = 1.5
        for q in range(slices):
            t0, t1 = q / slices, (q + 1) / slices
            fade = math.sin(math.pi * (t0 + t1) / 2)
            for depth, mt in ((0.34, 0.93), (0.26, 0.88), (0.19, 0.82), (0.13, 0.75), (0.08, 0.68)):
                m = 1 - (1 - mt) * fade
                if m < 0.97:
                    doc.add(L, Shape(_band(cx, cy, r * (1 - depth), r * 0.985, a0 + span * t0, a0 + span * t1 + 0.01, 3), fill=mix(c, film, m)))
    # a thin bright rainbow edge, strongest on two sides
    for side, a_start, span in ((0, rot + 2.3, 1.6), (1, rot - 0.5, 1.2)):
        for q in range(slices * 2):
            t = (q + 0.5) / (slices * 2)
            c = SHEEN[(q // 3 + side * 2) % len(SHEEN)]
            fade = math.sin(math.pi * t)
            a = a_start + span * q / (slices * 2)
            doc.add(L, Shape(_band(cx, cy, r * 0.95, r * 0.99, a, a + span / (slices * 2) + 0.01, 3), fill=mix(c, film, 1 - 0.65 * fade)))
    doc.add(L, Shape(circle(cx, cy, r), fill=None, stroke=mix("#FFFFFF", bg, 0.3), width=r * 0.014))
    # window reflection: a curved four-pane window top left, and its dim twin bottom right
    for sx, sy, k, mt in ((-1, -1, 1.0, 0.15), (1, 1, 0.55, 0.55)):
        a_mid = math.atan2(sy, sx)
        for pa, pr in ((-0.18, 0), (0.0, 0), (-0.18, 1), (0.0, 1)):
            a0 = a_mid + pa * k - 0.17 * k
            r0 = r * (0.62 + pr * 0.13 * k) if k == 1.0 else r * (0.7 + pr * 0.09)
            doc.add(L, Shape(_band(cx, cy, r0, r0 + r * 0.11 * k, a0, a0 + 0.16 * k, 8), fill=mix("#FFFFFF", film, mt)))
    doc.add(L, Shape(circle(cx - r * 0.18, cy - r * 0.78, r * 0.035), fill="#FFFFFF"))


def _foam(doc, rng, cx, cy, R, bg):
    placed = []
    for _ in range(300):
        if len(placed) >= 14:
            break
        r = R * rng.uniform(0.14, 0.42)
        a, d = rng.uniform(0, math.tau), R * rng.uniform(0, 0.7) ** 0.7
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * 0.75
        if all(math.hypot(x - p, y - q) > (r + s_) * 0.92 for p, q, s_ in placed):
            placed.append((x, y, r))
    for x, y, r in sorted(placed, key=lambda p: -p[1]):
        _bubble(doc, x, y, r, bg, rng.uniform(0, math.tau))


def soap_bubbles(rng, W, H, pal=None):
    bg = rng.choice(["#0E2A47", "#1B1F3B", "#11463F", "#2A1B3D", "#3E7CB1", "#5AA7A7", "#101418"])
    doc = Doc(W, H, bg)
    if rng.random() < 0.6:                                       # a soft vertical glow behind the bubbles
        top = mix(bg, "#FFFFFF", 0.18)
        for k in range(30):
            t = k / 29
            doc.add("Backdrop", Shape(rect(0, H * k / 30, W, H / 30 + 1), fill=mix(top, bg, t ** 0.8)))
        bg = mix(top, bg, 0.5)
    doc.layer("Bubbles")
    look = rng.choice(["set", "set", "float"])
    if look == "set":
        kinds = ["big", "big", "pair", "trio", "foam", "big"]
        rng.shuffle(kinds)
        for i, (cx, cy, cw, ch) in enumerate(_grid(6, W, H, 0.05)):
            R = min(cw, ch) * 0.4
            k = kinds[i]
            if k == "big":
                _bubble(doc, cx, cy, R * rng.uniform(0.85, 1.0), bg, rng.uniform(0, math.tau))
            elif k == "pair":
                _bubble(doc, cx - R * 0.3, cy + R * 0.15, R * 0.65, bg, rng.uniform(0, math.tau))
                _bubble(doc, cx + R * 0.55, cy - R * 0.45, R * 0.38, bg, rng.uniform(0, math.tau))
            elif k == "trio":
                for dx, dy, rr in ((-0.45, 0.3, 0.45), (0.35, 0.25, 0.55), (0.0, -0.55, 0.32)):
                    _bubble(doc, cx + dx * R, cy + dy * R, rr * R, bg, rng.uniform(0, math.tau))
            else:
                _foam(doc, rng, cx, cy, R, bg)
        title = ("Set of Realistic Soap Bubbles with Rainbow Reflection and Window Highlights, Single Bubbles, Pairs and Foam, "
                 "Transparent Iridescent Vector Elements")
        sub = "Realistic Soap Bubbles Set"
    else:
        placed = []
        s = min(W, H)
        for _ in range(600):
            if len(placed) >= 30:
                break
            r = s * rng.choice([0.025, 0.04, 0.06, 0.08, 0.11, 0.15, 0.2])
            x, y = rng.uniform(-r * 0.3, W + r * 0.3), rng.uniform(-r * 0.3, H + r * 0.3)
            if all(math.hypot(x - a, y - b) > r + c + s * 0.008 for a, b, c in placed):
                placed.append((x, y, r))
        for x, y, r in sorted(placed, key=lambda p: p[2]):
            _bubble(doc, x, y, r, bg, rng.uniform(0, math.tau))
        title = ("Floating Soap Bubbles Background, Realistic Transparent Iridescent Bubbles with Rainbow Reflections, Vector "
                 "Illustration")
        sub = "Floating Soap Bubbles"
    return doc, _info("soap_bubbles", sub, title, [sub, "Realistic Soap Bubbles", "Iridescent Soap Bubbles"],
                      "See-through soap bubbles with a rainbow film, window reflections and white highlights.",
                      ["soap bubbles", "bubbles", "iridescent", "rainbow", "transparent", "realistic", "foam", "shampoo", "bath",
                       "clean", "reflection", "glossy", "set", "kids", "fun"], SHEEN[:3], bg)


# ---------------------------------------------------------------- ink splatters
def _blob(rng, cx, cy, r, rough=0.14, n=120, harmonics=14):
    """An organic blot: a circle whose radius wobbles by a few random harmonics."""
    harm = [(k, rng.uniform(0.3, 1.0) * rough / k ** 0.7, rng.uniform(0, math.tau)) for k in range(2, harmonics)]
    pts = []
    for i in range(n):
        a = math.tau * i / n
        rr = r * (1 + sum(A * math.sin(k * a + p) for k, A, p in harm))
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return pts


def _arm(doc, L, rng, cx, cy, a, r0, r1, w, col, drop=True):
    """A tapering finger of ink from radius r0 out to r1, ending in a round drop."""
    bend = rng.uniform(-0.12, 0.12)
    pts = []
    for i in range(13):
        t = i / 12
        rr = r0 + (r1 - r0) * t
        aa = a + bend * t * t
        pts.append((cx + math.cos(aa) * rr, cy + math.sin(aa) * rr))
    doc.add(L, Shape(_taper(pts, w, w * 0.12, w * 0.45), fill=col))
    if drop:
        ex, ey = pts[-1]
        doc.add(L, Shape(ellipse(ex + math.cos(a) * w * 0.25, ey + math.sin(a) * w * 0.25, w * 0.55, w * 0.42, a), fill=col))


def _splat(doc, rng, cx, cy, r, col, kind):
    L = "Ink"
    if kind in ("splash", "burst"):
        core = r * (0.62 if kind == "splash" else 0.45)
        doc.add(L, Shape(smooth_closed(_blob(rng, cx, cy, core, 0.16 if kind == "splash" else 0.1), 0.5), fill=col))
        n = rng.randint(7, 11) if kind == "splash" else rng.randint(16, 24)
        for k in range(n):
            a = math.tau * k / n + rng.uniform(-0.2, 0.2)
            reach = r * (rng.uniform(0.85, 1.35) if kind == "splash" else rng.uniform(0.75, 1.15))
            w = r * (rng.uniform(0.1, 0.2) if kind == "splash" else rng.uniform(0.05, 0.1))
            _arm(doc, L, rng, cx, cy, a, core * 0.7, reach, w, col, rng.random() < 0.75)
        for _ in range(rng.randint(10, 18)):                       # flung satellite drops, stretched along their flight
            a = rng.uniform(0, math.tau)
            d = r * rng.uniform(1.0, 1.65)
            rr = r * rng.uniform(0.02, 0.07)
            doc.add(L, Shape(ellipse(cx + math.cos(a) * d, cy + math.sin(a) * d, rr * rng.uniform(1.0, 1.8), rr, a), fill=col))
    elif kind == "drop":
        pts = [(cx, cy - r * 1.05)] + [(cx + math.sin(a) * r * 0.6, cy + r * 0.28 - math.cos(a) * r * 0.6)
                                        for a in [math.pi * 0.22 + math.pi * 1.56 * i / 20 for i in range(21)]]
        doc.add(L, Shape(smooth_closed(pts, 0.6), fill=col))
        doc.add(L, Shape(ellipse(cx - r * 0.24, cy + r * 0.12, r * 0.08, r * 0.2, 0.3), fill=mix(col, "#FFFFFF", 0.35)))
        for dx in (-1, 1):                                          # two small drops beside it
            x, y = cx + dx * r * rng.uniform(0.75, 0.95), cy + r * rng.uniform(0.35, 0.7)
            q = r * rng.uniform(0.12, 0.2)
            doc.add(L, Shape(smooth_closed([(x, y - q * 1.7)] + [(x + math.sin(a) * q, y - math.cos(a) * q) for a in [math.pi * 0.25 + math.pi * 1.5 * i / 10 for i in range(11)]], 0.6), fill=col))
    elif kind == "drip":
        top = cy - r * 0.75
        x0, x1 = cx - r * 1.05, cx + r * 1.05
        ph = rng.uniform(0, 6)
        edge = [(x0 + (x1 - x0) * i / 40, top - r * 0.05 * math.sin(i * 0.22 + ph) - r * 0.03 * math.sin(i * 0.5 + 2 * ph) - r * 0.1) for i in range(41)]
        bottom = []
        x = x1
        while x > x0 + r * 0.35:
            dw = r * rng.uniform(0.1, 0.22)
            gap = r * rng.uniform(0.08, 0.3)
            dl = r * rng.choice([0.25, 0.4, 0.6, 0.9, 1.3]) * rng.uniform(0.8, 1.1)
            xa, xb = max(x0, x - gap - dw), x - gap
            bottom += [(x, top + r * 0.12), (xb, top + r * 0.16), (xb - dw * 0.05, top + dl), (xb - dw * 0.15, top + dl + dw * 0.55),
                       ((xa + xb) / 2, top + dl + dw * 0.72), (xa + dw * 0.15, top + dl + dw * 0.55), (xa + dw * 0.05, top + dl), (xa, top + r * 0.16)]
            x = xa
        bottom.append((x0, top + r * 0.12))
        doc.add(L, Shape(smooth_closed(edge + bottom, 0.35), fill=col))
    elif kind == "brush":
        n = 22
        length = r * 2.5
        bow = r * rng.uniform(-0.2, 0.2)
        width = r * 0.8
        for k in range(n):
            off = (k / (n - 1) - 0.5) * width
            t0 = rng.uniform(0.0, 0.06) + (0.04 if abs(off) > width * 0.4 else 0)
            t1 = rng.uniform(0.62, 1.0) if abs(off) > width * 0.2 else rng.uniform(0.85, 1.0)
            pts = [(cx - length / 2 + length * t, cy + off + bow * math.sin(math.pi * t) + off * 0.2 * t) for t in
                   [t0 + (t1 - t0) * i / 24 for i in range(25)]]
            sw = width / n * rng.uniform(2.0, 3.2)
            doc.add(L, Shape(_taper(pts, sw * 0.9, sw * 0.15, sw), fill=col))
    else:  # spatter: a spray of dots, densest in the middle
        for _ in range(rng.randint(90, 150)):
            a = rng.uniform(0, math.tau)
            d = r * abs(rng.gauss(0, 0.55))
            rr = r * rng.uniform(0.008, 0.06) * (1.4 - min(1.0, d / r))
            doc.add(L, Shape(ellipse(cx + math.cos(a) * d, cy + math.sin(a) * d, rr * rng.uniform(1.0, 1.5), rr, a), fill=col))
        doc.add(L, Shape(smooth_closed(_blob(rng, cx, cy, r * 0.12, 0.25), 0.5), fill=col))


def ink_splatters(rng, W, H, pal=None):
    col = rng.choice(["#111111", "#111111", "#111111", "#1D3557", "#8B0000", "#C9A227"])
    bg = "#FFFFFF" if col != "#C9A227" else "#111111"
    doc = Doc(W, H, bg)
    doc.layer("Ink")
    kinds = ["splash", "burst", "drop", "drip", "spatter", "brush", "splash", "brush", "burst"]
    rng.shuffle(kinds)
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.04)):
        r = min(cw, ch) * 0.3
        _splat(doc, rng, cx, cy, r, col, kinds[i])
    word = {"#111111": "Black", "#1D3557": "Blue", "#8B0000": "Red", "#C9A227": "Gold"}[col]
    title = (f"Set of {word} Ink Splashes, Drops, Drips, Dry Brush Strokes and Spatters, Grunge Paint Splatter Blots and Stains, Hand "
             f"Drawn Vector Elements")
    return doc, _info("ink_splatters", f"{word} Ink Splatters Set", title, [f"Set of {word} Ink Splatters", "Ink Splashes and Drops",
                                                                         "Paint Splatter Set"],
                      "Nine ink splashes, bursts, drops, drips, dry brush strokes and spatters.",
                      ["ink", "splash", "splatter", "drop", "drip", "blot", "stain", "paint", "grunge", "spray", "brush stroke",
                       "messy", "artistic", "design elements", "set"], [col], bg)


STYLES = {"candy_canes": "Christmas candy cane collection",
          "card_suits": "Playing card symbols set", "soap_bubbles": "Realistic soap bubbles (set or floating)",
          "ink_splatters": "Ink splashes, drops and spatters set"}
GENERATORS = {k: globals()[k] for k in STYLES}


def register(styles, generators, names):
    for k in names:
        styles[k] = STYLES[k]
        generators[k] = GENERATORS[k]
