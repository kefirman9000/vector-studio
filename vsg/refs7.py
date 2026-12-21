"""More formats from the reference pages (VectorStock, Vecteezy and Shutterstock portfolios): steady sellers the app had
no take on yet. All drawn from scratch with simple geometry, not copies of anyone's work:
  xmas_wreaths    - a set of six fir wreaths: bows and berries, baubles, string lights, pine cones, gold stars;
                    in colour or as a one-colour line sketch
  icicle_borders  - a set of snowy icicle borders: snow caps with drips and hanging icicles, stacked rows
  gift_bows       - a set of satin gift bows: classic, double, rosette (top view) and bow on a ribbon band
  rainbow_doodles - a set of nine doodle rainbows: banded, outlined, dotted, with clouds, sun, sparkles or hearts
  llama_faces     - a set of cute llama / alpaca faces with flower crowns, party hats, sunglasses, scarves and bows
  grand_opening   - a grand opening banner: ribbon across with a big bow, gold scissors, confetti and streamers
  light_trails    - a night background of long-exposure light trails: a highway into the distance or free streaks
  metal_plates    - a seamless metal texture: riveted steel plates or diamond tread plate
"""
import math

from .core import Doc, Shape, circle, ellipse, polygon, rect, rounded_rect, smooth_closed, smooth_open, star, mix, shade


def _info(style, subject, title, shorts, desc, tags, colors, bg, size_class="design_elements", element=True, extra=None):
    d = {"kind": "background", "style": style, "subject": subject, "motifs": tags[:5],
         "tags": tags + ["vector illustration", "flat design", "graphic design", "trendy"],
         "colors": colors, "bg": bg, "size_class": size_class, "adobe_category": 8,
         "ss_categories": ["Backgrounds/Textures", "Objects"], "title_parts": (title, shorts, desc)}
    if element:
        d.update(themed=True, noun="")       # a set of elements, not a background: no "Background" on the title
    if extra:
        d.update(extra)
    return d


def _rot(pts, a, cx, cy):
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def _lens(x, y, ang, L, w, n=6):
    """A needle or leaf: pointed at both ends, from (x, y) out along ang."""
    ca, sa = math.cos(ang), math.sin(ang)
    top = [(x + ca * L * t - sa * w * math.sin(math.pi * t), y + sa * L * t + ca * w * math.sin(math.pi * t)) for t in [i / n for i in range(n + 1)]]
    bot = [(x + ca * L * t + sa * w * math.sin(math.pi * t), y + sa * L * t - ca * w * math.sin(math.pi * t)) for t in [i / n for i in range(n - 1, 0, -1)]]
    return polygon(top + bot)


def _arcpts(cx, cy, rx, ry, a0, a1, n=48):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx, cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]


def _grid(n, W, H, margin=0.06):
    cols = {4: 2, 6: 3, 8: 4, 9: 3, 12: 4}[n]
    rows = math.ceil(n / cols)
    mx, my = W * margin, H * margin
    cw, ch = (W - 2 * mx) / cols, (H - 2 * my) / rows
    return [(mx + (i % cols + 0.5) * cw, my + (i // cols + 0.5) * ch, cw, ch) for i in range(n)]


# ---------------------------------------------------------------- bows (used by gift_bows, wreaths, grand_opening)
_LOOP = [(0.05, -0.02), (0.22, -0.34), (0.58, -0.52), (0.9, -0.4), (0.97, -0.06), (0.78, 0.18), (0.42, 0.17), (0.13, 0.08)]
_HOLE = [(0.14, -0.03), (0.36, -0.24), (0.63, -0.3), (0.8, -0.19), (0.72, -0.03), (0.42, 0.03)]


def _bow(doc, layer, cx, cy, s, col, kind="classic", line=None):
    """A satin bow centred on its knot. s = half its width. line: (ink, paper) draws it as a line sketch instead."""
    dark, light = shade(col, -0.28), shade(col, 0.38)

    def put(path, fill, lw=1.0):
        if line:
            doc.add(layer, Shape(path, fill=line[1], stroke=line[0], width=s * 0.035 * lw))
        else:
            doc.add(layer, Shape(path, fill=fill))

    if kind == "rosette":
        for ring, (rad, n, rx, ry, c) in enumerate([(0.5, 12, 0.42, 0.17, col), (0.3, 9, 0.32, 0.14, light), (0.12, 6, 0.2, 0.11, col)]):
            for j in range(n):
                a = math.tau * j / n + ring * 0.3
                put(ellipse(cx + math.cos(a) * s * rad, cy + math.sin(a) * s * rad, s * rx, s * ry, a), c)
                if not line:
                    doc.add(layer, Shape(ellipse(cx + math.cos(a) * s * (rad + 0.08), cy + math.sin(a) * s * (rad + 0.08), s * rx * 0.45,
                                                 s * ry * 0.35, a), fill=dark))
        put(circle(cx, cy, s * 0.1), dark)
        return
    tail_len = 1.15 if kind == "long" else 0.85
    for d in (-1, 1):                                       # the tails, behind
        ex, ey = cx + d * s * 0.42, cy + s * tail_len
        ux, uy = ex - cx, ey - cy
        ln = math.hypot(ux, uy)
        ux, uy = ux / ln, uy / ln
        px, py = -uy, ux
        w0, w1 = s * 0.09, s * 0.13
        if kind == "long":
            mid = (cx + d * s * 0.05, cy + s * 0.55)
            pts = [(cx + px * w0, cy + py * w0), (mid[0] + px * w1 + d * s * 0.12, mid[1]), (ex + px * w1, ey + py * w1),
                   (ex - ux * w1 * 0.9, ey - uy * w1 * 0.9), (ex - px * w1, ey - py * w1), (mid[0] - px * w1 + d * s * 0.12, mid[1]),
                   (cx - px * w0, cy - py * w0)]
            put(smooth_closed(pts, 0.6), col)
        else:
            put(polygon([(cx + px * w0, cy + py * w0), (ex + px * w1, ey + py * w1), (ex - ux * w1 * 0.9, ey - uy * w1 * 0.9),
                         (ex - px * w1, ey - py * w1), (cx - px * w0, cy - py * w0)]), col)
            if not line:
                doc.add(layer, Shape(polygon([(cx, cy), (ex - ux * w1 * 0.9, ey - uy * w1 * 0.9), (ex - px * w1 * d, ey - py * w1 * d),
                                              (cx - px * w0 * d, cy - py * w0 * d)]), fill=dark))
    pairs = [(0.0, 1.0)]
    if kind == "double":
        pairs = [(-0.5, 0.78), (0.0, 1.0)]
    for tilt, k in pairs:
        for d in (-1, 1):
            loop = [(cx + d * x * s * k, cy + y * s * k) for x, y in _LOOP]
            hole = [(cx + d * x * s * k, cy + y * s * k) for x, y in _HOLE]
            if tilt:
                loop, hole = _rot(loop, d * tilt, cx, cy), _rot(hole, d * tilt, cx, cy)
            put(smooth_closed(loop), col if tilt == 0 else dark)
            if line:
                doc.add(layer, Shape(smooth_open(hole[:4]), stroke=line[0], width=s * 0.03))
            else:
                doc.add(layer, Shape(smooth_closed(hole), fill=dark if tilt == 0 else shade(col, -0.45)))
                hl = [(cx + d * x * s * k, cy + y * s * k) for x, y in [(0.3, -0.4), (0.6, -0.47), (0.84, -0.36)]]
                if tilt:
                    hl = _rot(hl, d * tilt, cx, cy)
                doc.add(layer, Shape(smooth_open(hl), stroke=light, width=s * 0.04, cap="round"))
    put(rounded_rect(cx - s * 0.14, cy - s * 0.16, s * 0.28, s * 0.3, s * 0.09), col)
    if not line:
        doc.add(layer, Shape(smooth_open([(cx - s * 0.06, cy - s * 0.12), (cx - s * 0.02, cy), (cx - s * 0.06, cy + s * 0.11)]),
                             stroke=dark, width=s * 0.03, cap="round"))


# ---------------------------------------------------------------- wreaths
GREENS = [("#1E4D2B", "#2E7D4F", "#5DAE73"), ("#183A2C", "#2D6A4F", "#74A57F"), ("#22462F", "#3B7A57", "#8DBF8B"),
          ("#16423C", "#2A7563", "#6FB8A2")]
BAUBLES = ["#C8102E", "#D4A537", "#E85D75", "#F2F2F2", "#2F5D9E", "#B5838D"]


def _holly(doc, layer, x, y, s, ang, col, line):
    pts = []
    for i in range(11):
        t = i / 10
        bump = 0.36 if i % 2 else 0.24
        pts.append((s * t, -s * bump * math.sin(math.pi * t) - (0.05 * s if i % 2 else 0)))
    pts += [(s * t, s * (0.36 if i % 2 else 0.24) * math.sin(math.pi * t) + (0.05 * s if i % 2 else 0))
            for i, t in [(i, i / 10) for i in range(9, 0, -1)]]
    pts = _rot([(x + px, y + py) for px, py in pts], ang, x, y)
    if line:
        doc.add(layer, Shape(polygon(pts), fill=line[1], stroke=line[0], width=s * 0.05))
    else:
        doc.add(layer, Shape(polygon(pts), fill=col))
        doc.add(layer, Shape(polygon([(x, y), (x + math.cos(ang) * s * 0.92, y + math.sin(ang) * s * 0.92)], closed=False),
                             stroke=shade(col, -0.35), width=s * 0.04))


def _wreath(doc, rng, cx, cy, R, kind, greens, line):
    B = R * 0.42
    layer = "Wreaths"
    ink, paper = line if line else (None, None)
    n_sprig = 46
    for pas, (col, spread, scale) in enumerate([(greens[0], 1.0, 1.0), (greens[1], 0.8, 0.9), (greens[2], 0.55, 0.7)]):
        if line and pas == 2:
            break
        for i in range(n_sprig if pas < 2 else n_sprig // 2):
            th = math.tau * (i + rng.random() * 0.8) / (n_sprig if pas < 2 else n_sprig // 2)
            rr = R + rng.uniform(-0.42, 0.42) * B * spread
            x, y = cx + math.cos(th) * rr, cy + math.sin(th) * rr
            d = th + math.pi / 2 + rng.uniform(-0.45, 0.45)
            L = B * 0.95 * scale
            if line:
                doc.add(layer, Shape(polygon([(x, y), (x + math.cos(d) * L, y + math.sin(d) * L)], closed=False), stroke=ink, width=R * 0.012))
            for k in range(1, 7):
                bx, by = x + math.cos(d) * L * k / 7, y + math.sin(d) * L * k / 7
                for side in (-1, 1):
                    a = d + side * rng.uniform(0.55, 0.85)
                    nl = B * 0.4 * scale * (1 - k / 12)
                    if line:
                        doc.add(layer, Shape(polygon([(bx, by), (bx + math.cos(a) * nl, by + math.sin(a) * nl)], closed=False),
                                             stroke=ink, width=R * 0.009))
                    else:
                        doc.add(layer, Shape(_lens(bx, by, a, nl, nl * 0.16, 4), fill=col))
    deco = "Decor"
    if kind in ("berries", "classic", "pinecones"):
        for i in range(8 if kind != "pinecones" else 5):
            th = math.tau * (i + 0.3) / (8 if kind != "pinecones" else 5) + rng.uniform(-0.1, 0.1)
            x, y = cx + math.cos(th) * R * 1.02, cy + math.sin(th) * R * 1.02
            if kind == "classic" and abs(th % math.tau - math.pi / 2) < 0.5:
                continue
            for d in (-1, 1):
                _holly(doc, deco, x, y, B * 0.62, th + d * 1.1, greens[1], line)
            for j in range(3):
                a = th + j * math.tau / 3
                bx, by = x + math.cos(a) * B * 0.11, y + math.sin(a) * B * 0.11
                if line:
                    doc.add(deco, Shape(circle(bx, by, B * 0.11), fill=paper, stroke=ink, width=R * 0.012))
                else:
                    doc.add(deco, Shape(circle(bx, by, B * 0.11), fill="#C8102E"))
                    doc.add(deco, Shape(circle(bx - B * 0.035, by - B * 0.035, B * 0.03), fill="#FFFFFF"))
    if kind == "pinecones":
        for i in range(5):
            th = math.tau * (i + 0.8) / 5
            x, y = cx + math.cos(th) * R * 0.96, cy + math.sin(th) * R * 0.96
            a = th + math.pi / 2
            h, w = B * 0.62, B * 0.36
            body = ellipse(x, y, w, h, a + math.pi / 2)
            if line:
                doc.add(deco, Shape(body, fill=paper, stroke=ink, width=R * 0.012))
            else:
                doc.add(deco, Shape(body, fill="#7A4A2A"))
            for r_ in range(4):
                for c_ in (-1, 0, 1):
                    px, py = c_ * w * 0.45, -h * 0.6 + r_ * h * 0.38 + abs(c_) * h * 0.15
                    px, py = _rot([(x + px, y + py)], a, x, y)[0]
                    doc.add(deco, Shape(smooth_open(_rot([(px - w * 0.22, py - h * 0.05), (px, py + h * 0.12), (px + w * 0.22, py - h * 0.05)], 0, px, py)),
                                        stroke=ink if line else "#4A2A16", width=R * 0.012))
    if kind == "baubles":
        for i in range(7):
            th = math.tau * (i + 0.5) / 7
            x, y = cx + math.cos(th) * R * 1.0, cy + math.sin(th) * R * 1.0
            r = B * rng.uniform(0.26, 0.36)
            col = BAUBLES[i % len(BAUBLES)]
            if line:
                doc.add(deco, Shape(circle(x, y, r), fill=paper, stroke=ink, width=R * 0.012))
                doc.add(deco, Shape(smooth_open([(x - r * 0.9, y), (x, y + r * 0.25), (x + r * 0.9, y)]), stroke=ink, width=R * 0.009))
            else:
                doc.add(deco, Shape(circle(x, y, r), fill=col))
                doc.add(deco, Shape(circle(x - r * 0.35, y - r * 0.35, r * 0.18), fill=shade(col, 0.6)))
            doc.add(deco, Shape(rect(x - r * 0.22, y - r * 1.18, r * 0.44, r * 0.26), fill=paper if line else "#C9A227",
                                stroke=ink if line else None, width=R * 0.009))
    if kind == "lights":
        pts = [(cx + math.cos(t) * R * (1 + 0.12 * math.sin(t * 9)), cy + math.sin(t) * R * (1 + 0.12 * math.sin(t * 9)))
               for t in [math.tau * i / 180 for i in range(181)]]
        doc.add(deco, Shape(smooth_open(pts), stroke=ink if line else "#2A2A2A", width=R * 0.012))
        cols = ["#FFD23F", "#EE4266", "#3BCEAC", "#540D6E", "#0EAD69", "#F28C28"]
        for i in range(18):
            t = math.tau * (i + 0.5) / 18
            j = int(t / math.tau * 180)
            x, y = pts[j]
            a = t + (0.6 if i % 2 else -0.6)
            r = B * 0.13
            bx, by = x + math.cos(a) * r * 1.4, y + math.sin(a) * r * 1.4
            if line:
                doc.add(deco, Shape(ellipse(bx, by, r * 1.25, r * 0.75, a), fill=paper, stroke=ink, width=R * 0.01))
            else:
                c = cols[i % len(cols)]
                doc.add(deco, Shape(circle(bx, by, r * 2.0), fill=mix(c, "#FFFFFF", 0.75)))
                doc.add(deco, Shape(ellipse(bx, by, r * 1.25, r * 0.75, a), fill=c))
    if kind == "stars":
        for i in range(6):
            th = math.tau * (i + 0.2) / 6
            x, y = cx + math.cos(th) * R, cy + math.sin(th) * R
            r = B * rng.uniform(0.32, 0.42)
            p = star(x, y, r, r * 0.45, 5, rng.uniform(-0.4, 0.4))
            doc.add(deco, Shape(p, fill=paper if line else "#E1B84A", stroke=ink if line else "#A9832A", width=R * 0.012))
    if kind in ("classic", "stars", "baubles", "lights") or kind == "pinecones" and rng.random() < 0.5:
        bow_col = {"stars": "#C8102E", "baubles": "#C9A227"}.get(kind, rng.choice(["#C8102E", "#B3122E", "#D4A537"]))
        top = kind == "lights" and rng.random() < 0.5
        _bow(doc, "Bow", cx, cy + (-R if top else R) * 1.02, B * 1.05, bow_col, rng.choice(["classic", "long"]), line=line)


def xmas_wreaths(rng, W, H, pal=None):
    look = rng.choice(["color", "color", "color", "sketch"])
    if look == "sketch":
        bg = rng.choice(["#FFFFFF", "#FBF7EF"])
        ink = rng.choice(["#1E1E1E", "#1E3D2F", "#7A1F2B"])
        line = (ink, bg)
    else:
        bg = rng.choice(["#FFFFFF", "#FBF7EF", "#F4EFE6", "#0F2A24", "#7A1F2B"])
        line = None
    greens = rng.choice(GREENS)
    doc = Doc(W, H, bg)
    for name in ("Wreaths", "Decor", "Bow"):
        doc.layer(name)
    kinds = ["classic", "baubles", "lights", "pinecones", "stars", "berries"]
    rng.shuffle(kinds)
    n = 6 if W >= H else 6
    for i, (cx, cy, cw, ch) in enumerate(_grid(n, W, H, 0.04)):
        R = min(cw, ch) * 0.3
        _wreath(doc, rng, cx, cy - R * 0.08, R, kinds[i], greens, line)
    if line:
        title = ("Set of 6 Hand Drawn Christmas Wreaths, Line Art Sketch Fir Wreaths with Bows, Holly Berries, Baubles, Lights, Pine "
                 "Cones and Stars")
        shorts = ["Set of Hand Drawn Christmas Wreaths", "Christmas Wreath Line Art Set"]
    else:
        title = ("Set of 6 Christmas Wreaths with Red Bows, Holly Berries, Baubles, String Lights, Pine Cones and Gold Stars, Festive "
                 "Fir Wreath Collection")
        shorts = ["Set of Christmas Fir Wreaths", "Christmas Wreath Collection"]
    tags = ["christmas wreath", "wreath", "fir", "holly", "bow", "christmas", "xmas", "winter", "holiday", "decoration", "pine cone",
            "baubles", "garland", "evergreen", "festive", "set", "collection", "isolated"] + (["line art", "sketch", "hand drawn"] if line else [])
    return doc, _info("xmas_wreaths", "Christmas Wreaths Set", title, shorts, "A set of six fir wreaths, each with its own decorations.",
                      tags, [greens[1], "#C8102E", "#D4A537"], bg)


# ---------------------------------------------------------------- icicle borders
ICE = [  # bg, snow, snow shadow, ice, ice shade, highlight
    ("#0E2A47", "#FFFFFF", "#C9DCEB", "#BFE6FA", "#7FC4E8", "#FFFFFF"),
    ("#123B4A", "#FFFFFF", "#CFE3EA", "#C6F0F5", "#86CFDB", "#FFFFFF"),
    ("#1C1F3B", "#F7F9FF", "#C7CCE6", "#CFE0FF", "#93AEE6", "#FFFFFF"),
    ("#EAF3FA", "#FFFFFF", "#B9D3E8", "#A9DBF5", "#5AA9D6", "#FFFFFF"),
    ("#FFFFFF", "#FFFFFF", "#B3CDE3", "#9AD0F0", "#4C9ACB", "#FFFFFF"),
]


def _icicle_row(doc, rng, x0, x1, y, hcap, maxlen, pal, kind):
    bg, snow, shad, ice, ice2, hi = pal
    L = "Borders"
    w = x1 - x0
    if kind != "bare":
        top = [(x0 + w * i / 40, y - hcap * 0.35 - hcap * 0.25 * abs(math.sin(i * 1.7 + y))) for i in range(41)]
        bottom = []
        k = 0
        x = x1
        while x > x0:
            seg = hcap * rng.uniform(0.9, 2.2)
            nx = max(x0, x - seg)
            depth = hcap * (rng.uniform(0.25, 0.75) if kind == "drips" else rng.uniform(0.1, 0.35))
            bottom += [(x - (x - nx) * t, y + depth * math.sin(math.pi * t) ** 0.8) for t in (0.0, 0.25, 0.5, 0.75)]
            x = nx
            k += 1
        bottom.append((x0, y))
        doc.add(L, Shape(smooth_closed([(x0, y)] + top + [(x1, y)] + bottom, 0.5), fill=shad))
        doc.add(L, Shape(smooth_closed([(x0, y - hcap * 0.1)] + top + [(x1, y - hcap * 0.1)] +
                                       [(px, py - hcap * 0.2) for px, py in bottom], 0.5), fill=snow))
    else:
        doc.add(L, Shape(rounded_rect(x0, y - hcap * 0.3, w, hcap * 0.45, hcap * 0.2), fill=ice2))
    x = x0 + hcap * 0.4
    while x < x1 - hcap * 0.4:
        iw = hcap * rng.uniform(0.35, 0.75)
        il = maxlen * rng.choice([0.25, 0.35, 0.5, 0.7, 1.0]) * rng.uniform(0.75, 1.0)
        top_y = y + hcap * 0.05
        bend = iw * rng.uniform(-0.25, 0.25)
        body = [(x - iw / 2, top_y), (x - iw * 0.32, top_y + il * 0.35), (x - iw * 0.12 + bend * 0.5, top_y + il * 0.75),
                (x + bend, top_y + il), (x + iw * 0.1 + bend * 0.5, top_y + il * 0.75), (x + iw * 0.3, top_y + il * 0.35), (x + iw / 2, top_y)]
        doc.add("Ice", Shape(smooth_closed(body, 0.45), fill=ice))
        doc.add("Ice", Shape(smooth_closed([(x + iw * 0.05, top_y), (x + iw * 0.2, top_y + il * 0.35), (x + iw * 0.06 + bend * 0.5, top_y + il * 0.72),
                                            (x + bend, top_y + il * 0.98), (x + iw * 0.3, top_y + il * 0.35), (x + iw / 2, top_y)], 0.45), fill=ice2))
        doc.add("Ice", Shape(smooth_open([(x - iw * 0.26, top_y + il * 0.08), (x - iw * 0.2, top_y + il * 0.3), (x - iw * 0.08, top_y + il * 0.52)]),
                             stroke=hi, width=iw * 0.1, cap="round"))
        if rng.random() < 0.25:
            doc.add("Ice", Shape(ellipse(x + bend, top_y + il + iw * 0.35, iw * 0.12, iw * 0.18), fill=ice))
        x += iw * rng.uniform(0.75, 1.3)


def icicle_borders(rng, W, H, pal=None):
    p = rng.choice(ICE)
    doc = Doc(W, H, p[0])
    doc.layer("Snow")
    doc.layer("Ice")
    doc.layer("Borders")
    n = 4 if H <= W else 6
    mx = W * 0.05
    rowh = (H * 0.92) / n
    kinds = ["drips", "cap", "drips", "bare", "cap", "drips"]
    rng.shuffle(kinds)
    for i in range(n):
        y = H * 0.06 + rowh * i + rowh * 0.18
        _icicle_row(doc, rng, mx, W - mx, y, rowh * 0.2, rowh * 0.62, p, kinds[i])
    if p[0] in ("#0E2A47", "#123B4A", "#1C1F3B"):
        for _ in range(26):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            r = min(W, H) * rng.uniform(0.003, 0.007)
            doc.add("Snow", Shape(circle(x, y, r), fill=mix(p[1], p[0], 0.3)))
    title = ("Set of Snowy Icicle Borders, Winter Snow Caps with Hanging Icicles and Melting Drips, Frozen Christmas Border Elements")
    return doc, _info("icicle_borders", "Snowy Icicle Borders Set", title,
                      ["Set of Snowy Icicle Borders", "Icicle Borders With Snow Caps", "Winter Icicle Borders"],
                      "Horizontal winter borders: snow caps with drips and hanging icicles.",
                      ["icicle", "icicles", "snow", "border", "winter", "frozen", "ice", "snow cap", "christmas", "frost", "cold",
                       "seasonal", "decoration", "design elements", "set"], [p[3], p[4], p[1]], p[0])


# ---------------------------------------------------------------- gift bows
BOW_COLS = [("Red", ["#C8102E", "#D7263D", "#B3122E"]), ("Gold", ["#D4A537", "#C9A227", "#E1B84A"]),
            ("Silver", ["#B8BEC6", "#A7AEB8", "#C9CED6"]), ("Pink", ["#E85D9E", "#F28AB2", "#D94F8A"]),
            ("Blue", ["#2F6DB5", "#3C8DDB", "#1F4E8C"]), ("Green", ["#2E8B57", "#1F6B44", "#4CAF6A"]),
            ("Purple", ["#7E4AB8", "#9561D1", "#5F3592"])]


def gift_bows(rng, W, H, pal=None):
    theme = rng.choice(["mixed", "mixed", "metal", "red"])
    bg = rng.choice(["#FFFFFF", "#FAF7F2", "#F3F4F6"])
    doc = Doc(W, H, bg)
    doc.layer("Ribbons")
    doc.layer("Bows")
    if theme == "metal":
        cols = [c for _ in range(3) for c in ("#D4A537", "#B8BEC6")]
    elif theme == "red":
        cols = ["#C8102E", "#B3122E", "#D7263D", "#E03A3E", "#A4161A", "#C1121F"]
    else:
        picks = rng.sample(BOW_COLS, 6)
        cols = [rng.choice(c) for _, c in picks]
    kinds = ["classic", "double", "rosette", "band", "long", "classic"]
    rng.shuffle(kinds)
    for i, (cx, cy, cw, ch) in enumerate(_grid(6, W, H, 0.04)):
        s = min(cw, ch) * 0.34
        col = cols[i]
        kind = kinds[i]
        y = cy - s * 0.2
        if kind == "band":
            doc.add("Ribbons", Shape(rect(cx - cw * 0.46, y - s * 0.12, cw * 0.92, s * 0.24), fill=col))
            doc.add("Ribbons", Shape(rect(cx - cw * 0.46, y - s * 0.12, cw * 0.92, s * 0.04), fill=shade(col, 0.35)))
            doc.add("Ribbons", Shape(rect(cx - cw * 0.46, y + s * 0.08, cw * 0.92, s * 0.04), fill=shade(col, -0.25)))
            kind = "classic"
        if kind == "rosette":
            y = cy
        _bow(doc, "Bows", cx, y, s, col, kind)
    names = {"metal": "Gold and Silver", "red": "Red"}.get(theme, "Colorful")
    title = (f"Set of 6 {names} Satin Gift Bows, Classic, Double, Rosette and Ribbon Bows for Christmas, Birthday and Holiday Presents, "
             f"Isolated Vector Elements")
    return doc, _info("gift_bows", f"{names} Gift Bows Set", title, [f"Set of {names} Gift Bows", "Satin Gift Bows Set", "Gift Bow Collection"],
                      "A set of six satin gift bows: classic, double, rosette and on a ribbon band.",
                      ["bow", "gift bow", "ribbon", "present", "gift", "satin", "decoration", "christmas", "birthday", "holiday",
                       "package", "wrapping", "set", "isolated", "design elements"], cols[:4], bg)


# ---------------------------------------------------------------- rainbow doodles
RAINBOWS = {"bright": ["#E63946", "#F4A261", "#E9C46A", "#2A9D8F", "#457B9D", "#8E44AD"],
            "pastel": ["#FFADAD", "#FFD6A5", "#FDFFB6", "#CAFFBF", "#9BF6FF", "#BDB2FF"],
            "boho": ["#B5543C", "#D08C60", "#E3B58C", "#A3A88E", "#7C8A6E", "#3D2B1F"]}


def _cloud_shape(cx, cy, s):
    pts = []
    for dx, dy, r in ((-0.55, 0.12, 0.32), (-0.22, -0.12, 0.42), (0.22, -0.18, 0.46), (0.58, 0.08, 0.32)):
        pts.append(circle(cx + dx * s, cy + dy * s, r * s))
    return pts


def _rainbow(doc, rng, cx, cy, R, kind, cols, look, ink, paper):
    L = "Rainbows"
    nb = {"filled": 5, "outline": 4, "dotted": 4, "clouds": 5, "sun": 4, "sparkle": 5, "hearts": 3, "thin": 6, "boho": 4}[kind]
    if look == "boho":
        nb = min(nb, 4)
    band = R * (0.55 / nb)
    gap = band * (0.18 if kind in ("boho", "thin") else 0.0)
    lw = R * 0.03
    for k in range(nb):
        r = R - band * (k + 0.5)
        col = cols[k % len(cols)]
        arc = _arcpts(cx, cy, r, r, math.pi, math.tau, 40)
        if kind == "outline" or (look == "ink" and kind in ("filled", "clouds", "sun", "sparkle", "boho") and k % 2):
            ro, ri = r + band / 2, r - band / 2
            pts = _arcpts(cx, cy, ro, ro, math.pi, math.tau, 40) + _arcpts(cx, cy, ri, ri, math.tau, math.pi, 40)
            doc.add(L, Shape(polygon(pts), fill=paper if look == "ink" else mix(col, "#FFFFFF", 0.55), stroke=ink, width=lw))
        elif kind == "dotted":
            n = int(math.pi * r / (band * 0.9))
            for j in range(n + 1):
                a = math.pi + math.pi * j / n
                doc.add(L, Shape(circle(cx + math.cos(a) * r, cy + math.sin(a) * r, band * 0.34), fill=ink if look == "ink" else col))
        elif kind == "thin":
            doc.add(L, Shape(smooth_open(arc), stroke=ink if look == "ink" else col, width=band * 0.35, cap="round"))
        else:
            c = ink if look == "ink" else col
            doc.add(L, Shape(smooth_open(arc), stroke=c, width=band - gap, cap="round" if kind == "boho" else "butt"))
            if kind == "hearts":
                for j in range(5):
                    a = math.pi + math.pi * (j + 0.5) / 5
                    hx, hy = cx + math.cos(a) * r, cy + math.sin(a) * r
                    hs = band * 0.3
                    hp = [(hx + hs * 16 * math.sin(t) ** 3 / 17, hy - hs * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
                          for t in [math.tau * q / 40 for q in range(40)]]
                    doc.add(L, Shape(polygon(hp), fill=paper if look == "ink" else "#FFFFFF"))
    inner = R - band * nb
    if kind == "sun":
        sc = cols[2 % len(cols)] if look != "ink" else ink
        doc.add(L, Shape(polygon(_arcpts(cx, cy, inner * 0.7, inner * 0.7, math.pi, math.tau, 30)), fill=sc))
        for j in range(7):
            a = math.pi + math.pi * (j + 0.5) / 7
            doc.add(L, Shape(polygon([(cx + math.cos(a) * inner * 0.78, cy + math.sin(a) * inner * 0.78),
                                      (cx + math.cos(a) * inner * 0.93, cy + math.sin(a) * inner * 0.93)], closed=False), stroke=sc, width=lw, cap="round"))
    if kind == "clouds":
        for d in (-1, 1):
            for c in _cloud_shape(cx + d * (R - band * nb / 2), cy + R * 0.02, band * nb * 0.75):
                doc.add("Clouds", Shape(c, fill=paper if look == "ink" else "#FFFFFF", stroke=ink, width=lw))
            for c in _cloud_shape(cx + d * (R - band * nb / 2), cy + R * 0.02, band * nb * 0.75):
                doc.add("Clouds", Shape(c, fill=paper if look == "ink" else "#FFFFFF"))
    if kind == "sparkle":
        for j in range(4):
            a = math.pi + rng.uniform(0.1, 0.9) * math.pi
            rr = R * rng.uniform(1.08, 1.25)
            x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
            s = R * rng.uniform(0.06, 0.1)
            doc.add(L, Shape(star(x, y, s, s * 0.28, 4, 0), fill=ink if look == "ink" else cols[(j + 1) % len(cols)]))


def rainbow_doodles(rng, W, H, pal=None):
    look = rng.choice(["ink", "bright", "pastel", "boho"])
    bg = {"ink": rng.choice(["#FFFFFF", "#FBF8F2"]), "bright": "#FFFFFF", "pastel": rng.choice(["#FFFFFF", "#FFF9F4"]),
          "boho": rng.choice(["#F4EBDD", "#F6EDE3"])}[look]
    ink = "#1E1E1E" if look != "boho" else "#3D2B1F"
    cols = RAINBOWS.get(look, RAINBOWS["bright"])
    doc = Doc(W, H, bg)
    doc.layer("Rainbows")
    doc.layer("Clouds")
    kinds = ["filled", "outline", "dotted", "clouds", "sun", "sparkle", "hearts", "thin", "boho"]
    rng.shuffle(kinds)
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.04)):
        R = min(cw * 0.42, ch * 0.62)
        _rainbow(doc, rng, cx, cy + R * 0.35, R, kinds[i], cols, look, ink, bg)
    word = {"ink": "Black and White Doodle", "bright": "Colorful", "pastel": "Pastel", "boho": "Boho"}[look]
    title = f"Set of 9 {word} Rainbows, Hand Drawn Rainbow Doodles with Clouds, Sun, Sparkles and Hearts, Cute Rainbow Clipart Elements"
    return doc, _info("rainbow_doodles", f"{word} Rainbows Set", title, [f"Set of {word} Rainbows", "Rainbow Doodles Set", "Cute Rainbows Collection"],
                      "A set of nine rainbows: banded, outlined, dotted, with clouds, a sun, sparkles or hearts.",
                      ["rainbow", "doodle", "hand drawn", "cute", "clouds", "sun", "sparkle", "kids", "baby", "nursery", "sticker",
                       "clipart", "set", "collection", "isolated"] + (["boho", "neutral"] if look == "boho" else []), cols[:4], bg)


# ---------------------------------------------------------------- llama faces
LLAMA = [("#F5E6D3", "#FFFFFF"), ("#FFFFFF", "#F7EFE6"), ("#D9B38C", "#F2DFC8"), ("#A9785A", "#E3C6A6"), ("#F7D3DC", "#FFFFFF"),
         ("#D8D6DE", "#FFFFFF"), ("#EAD7B7", "#FFFFFF")]
TILE_BG = ["#FDE2E4", "#E2ECE9", "#FFF1E6", "#DFE7FD", "#F0EFEB", "#FAEDCB", "#E8DFF5", "#D7F0E5", "#FCE1D4"]
LINK = "#3B2A2A"


def _llama(doc, rng, cx, cy, s, body, fluff, extra, face):
    from .kids import _sticker
    muzzle = mix(body, "#FFFFFF", 0.55) if body != "#FFFFFF" else "#F3E9DE"
    pink = "#F49CB3"
    lw = s * 0.028

    def draw(d):
        d.add("A", Shape(rounded_rect(cx - s * 0.2, cy + s * 0.15, s * 0.4, s * 0.48, s * 0.16), fill=body))
        for side in (-1, 1):
            d.add("A", Shape(ellipse(cx + side * s * 0.25, cy - s * 0.5, s * 0.085, s * 0.24, side * 0.35), fill=body))
            d.add("A", Shape(ellipse(cx + side * s * 0.25, cy - s * 0.47, s * 0.04, s * 0.15, side * 0.35), fill=pink))
        d.add("A", Shape(ellipse(cx, cy - s * 0.06, s * 0.31, s * 0.36), fill=body))
        for j in range(6):
            a = math.pi + math.pi * (j + 0.5) / 6
            d.add("A", Shape(circle(cx + math.cos(a) * s * 0.2, cy - s * 0.3 + math.sin(a) * s * 0.12, s * 0.1), fill=fluff))
        d.add("A", Shape(circle(cx, cy - s * 0.4, s * 0.12), fill=fluff))
        if extra == "scarf":
            col = rng.choice(["#E63946", "#2A9D8F", "#F4A261", "#457B9D"])
            d.add("A", Shape(rounded_rect(cx - s * 0.24, cy + s * 0.38, s * 0.48, s * 0.14, s * 0.06), fill=col))
            d.add("A", Shape(rounded_rect(cx + s * 0.05, cy + s * 0.44, s * 0.13, s * 0.3, s * 0.05), fill=col))
            for k in range(3):
                d.add("A", Shape(rect(cx - s * 0.2 + k * s * 0.15, cy + s * 0.4, s * 0.05, s * 0.1), fill=shade(col, 0.3)))
        if extra == "hat":
            col = rng.choice(["#9B5DE5", "#F15BB5", "#00BBF9", "#FEE440"])
            pts = [(cx - s * 0.17, cy - s * 0.42), (cx + s * 0.05, cy - s * 0.92), (cx + s * 0.2, cy - s * 0.38)]
            d.add("A", Shape(polygon(pts), fill=col))
            for k in (0.35, 0.65):
                d.add("A", Shape(polygon([(cx - s * 0.17 + (0.22 * s) * k, cy - s * 0.42 - (0.5 * s) * k),
                                          (cx + s * 0.2 - (0.15 * s) * k, cy - s * 0.38 - (0.54 * s) * k)], closed=False),
                                 stroke="#FFFFFF", width=s * 0.035))
            d.add("A", Shape(circle(cx + s * 0.05, cy - s * 0.94, s * 0.06), fill="#FFFFFF"))
        if extra == "flowers":
            fc = ["#F28AB2", "#FFD166", "#F4A261", "#C77DFF"]
            for j in range(5):
                a = math.pi + math.pi * (j + 0.5) / 5
                fx, fy = cx + math.cos(a) * s * 0.26, cy - s * 0.3 + math.sin(a) * s * 0.17
                c = fc[j % len(fc)]
                for q in range(5):
                    b = math.tau * q / 5
                    d.add("A", Shape(circle(fx + math.cos(b) * s * 0.045, fy + math.sin(b) * s * 0.045, s * 0.04), fill=c))
                d.add("A", Shape(circle(fx, fy, s * 0.03), fill="#FFE8A3"))
            for side in (-1, 1):
                d.add("A", Shape(_lens(cx + side * s * 0.12, cy - s * 0.45, -math.pi / 2 + side * 0.9, s * 0.12, s * 0.03), fill="#7BAE7F"))

    _sticker(doc, "Llamas", draw, lw * 1.6, LINK)
    L = "Faces"
    doc.add(L, Shape(ellipse(cx, cy + s * 0.12, s * 0.19, s * 0.13), fill=muzzle))
    ey = cy - s * 0.08
    for side in (-1, 1):
        ex = cx + side * s * 0.14
        if face == "happy":
            doc.add(L, Shape(smooth_open([(ex - s * 0.05, ey + s * 0.01), (ex, ey - s * 0.04), (ex + s * 0.05, ey + s * 0.01)]), stroke=LINK, width=lw, cap="round"))
        elif face == "sleepy":
            doc.add(L, Shape(smooth_open([(ex - s * 0.05, ey - s * 0.01), (ex, ey + s * 0.03), (ex + s * 0.05, ey - s * 0.01)]), stroke=LINK, width=lw, cap="round"))
            for q in (-1, 0, 1):
                doc.add(L, Shape(polygon([(ex + q * s * 0.03, ey + s * 0.025), (ex + q * s * 0.04, ey + s * 0.05)], closed=False), stroke=LINK, width=lw * 0.6))
        elif face == "wink" and side == 1:
            doc.add(L, Shape(polygon([(ex - s * 0.05, ey), (ex + s * 0.05, ey - s * 0.02)], closed=False), stroke=LINK, width=lw, cap="round"))
        elif face == "hearts":
            hs = s * 0.05
            hp = [(ex + hs * 16 * math.sin(t) ** 3 / 17, ey - hs * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
                  for t in [math.tau * q / 40 for q in range(40)]]
            doc.add(L, Shape(polygon(hp), fill="#E63946"))
        else:
            doc.add(L, Shape(ellipse(ex, ey, s * 0.04, s * 0.05), fill=LINK))
            doc.add(L, Shape(circle(ex + s * 0.013, ey - s * 0.018, s * 0.014), fill="#FFFFFF"))
        doc.add(L, Shape(ellipse(cx + side * s * 0.21, cy + s * 0.03, s * 0.05, s * 0.03), fill="#F7A1B5"))
        doc.add(L, Shape(ellipse(cx + side * s * 0.05, cy + s * 0.08, s * 0.018, s * 0.012), fill=LINK))
    doc.add(L, Shape(smooth_open([(cx - s * 0.07, cy + s * 0.15), (cx - s * 0.035, cy + s * 0.18), (cx, cy + s * 0.15),
                                  (cx + s * 0.035, cy + s * 0.18), (cx + s * 0.07, cy + s * 0.15)]), stroke=LINK, width=lw * 0.8, cap="round"))
    if face == "tongue":
        doc.add(L, Shape(ellipse(cx + s * 0.02, cy + s * 0.2, s * 0.03, s * 0.035), fill="#F06C8B"))
    if extra == "glasses":
        for side in (-1, 1):
            doc.add(L, Shape(rounded_rect(cx + side * s * 0.14 - s * 0.085, ey - s * 0.055, s * 0.17, s * 0.11, s * 0.04), fill="#1E1E1E"))
            doc.add(L, Shape(polygon([(cx + side * s * 0.13 - s * 0.05, ey - s * 0.035), (cx + side * s * 0.13 - s * 0.01, ey - s * 0.035)], closed=False),
                             stroke="#FFFFFF", width=lw * 0.6))
        doc.add(L, Shape(polygon([(cx - s * 0.055, ey - s * 0.02), (cx + s * 0.055, ey - s * 0.02)], closed=False), stroke="#1E1E1E", width=lw))
    if extra == "bow":
        _bow(doc, L, cx + s * 0.24, cy - s * 0.32, s * 0.11, rng.choice(["#F15BB5", "#E63946", "#9B5DE5"]))


def llama_faces(rng, W, H, pal=None):
    tiles = rng.random() < 0.55
    bg = "#FFFFFF" if tiles else rng.choice(["#FFFFFF", "#FFF8F0", "#FDF1F4", "#F2F7F5"])
    doc = Doc(W, H, bg)
    for name in ("Tiles", "Llamas", "Faces"):
        doc.layer(name)
    extras = ["flowers", "hat", "glasses", "scarf", "bow", "flowers", "none", "hat", "scarf"]
    faces = ["dots", "happy", "wink", "hearts", "sleepy", "tongue", "dots", "happy", "dots"]
    rng.shuffle(extras)
    rng.shuffle(faces)
    bodies = list(LLAMA)
    rng.shuffle(bodies)
    tb = list(TILE_BG)
    rng.shuffle(tb)
    for i, (cx, cy, cw, ch) in enumerate(_grid(9, W, H, 0.03)):
        s = min(cw, ch) * 0.62
        if tiles:
            doc.add("Tiles", Shape(rounded_rect(cx - cw * 0.46, cy - ch * 0.46, cw * 0.92, ch * 0.92, min(cw, ch) * 0.08), fill=tb[i]))
        body, fluff = bodies[i % len(bodies)]
        if body == "#FFFFFF" and not tiles:
            body = "#F5E6D3"
        _llama(doc, rng, cx, cy + s * 0.02, s * 0.85, body, fluff, extras[i], faces[i])
    title = ("Set of 9 Cute Llama and Alpaca Faces, Kawaii Cartoon Llamas with Flower Crowns, Party Hats, Sunglasses, Scarves and Bows, "
             "Stickers for Kids")
    return doc, _info("llama_faces", "Cute Llama Faces Set", title, ["Set of Cute Llama Faces", "Kawaii Llama Faces", "Cute Alpaca Faces Set"],
                      "Nine cute llama and alpaca faces, each with its own expression and accessory.",
                      ["llama", "alpaca", "cute", "kawaii", "cartoon", "animal", "face", "sticker", "kids", "baby", "nursery",
                       "flower crown", "party hat", "character", "set"], [b for b, _ in bodies[:3]], bg)


# ---------------------------------------------------------------- grand opening banner
OPEN = [  # bg, ribbon, text, accent (gold), confetti colours
    ("#FFFFFF", "#D7263D", "#1B1B3A", "#D4A537", ["#D7263D", "#D4A537", "#2E86DE", "#1B1B3A"]),
    ("#B3001B", "#E1B84A", "#FFFFFF", "#E1B84A", ["#E1B84A", "#FFFFFF", "#F6D98B"]),
    ("#0F1B3D", "#D7263D", "#F2C14E", "#E1B84A", ["#E1B84A", "#D7263D", "#FFFFFF"]),
    ("#FFF6E9", "#2E86DE", "#16324F", "#F4B942", ["#2E86DE", "#F4B942", "#EE6C4D", "#16324F"]),
    ("#121212", "#D4A537", "#F5E6C8", "#D4A537", ["#D4A537", "#F5E6C8", "#8C6A1E"]),
]


def _scissors(doc, x, y, s, ang, gold, dark):
    L = "Scissors"
    for d in (-1, 1):
        blade = [(0, 0), (s * 0.9, d * s * 0.05), (s * 1.0, d * s * 0.01), (s * 0.5, -d * s * 0.08), (0, -d * s * 0.06)]
        blade = _rot([(x + px, y + py) for px, py in blade], ang + d * 0.18, x, y)
        doc.add(L, Shape(polygon(blade), fill="#D9DDE2", stroke="#8C939C", width=s * 0.02))
    for d in (-1, 1):
        hx, hy = _rot([(x - s * 0.42, y + d * s * 0.2)], ang, x, y)[0]
        doc.add(L, Shape(ellipse(hx, hy, s * 0.2, s * 0.13, ang + d * 0.4), fill=None, stroke=gold, width=s * 0.08))
        hx2, hy2 = _rot([(x - s * 0.15, y + d * s * 0.07)], ang, x, y)[0]
        doc.add(L, Shape(polygon([(x, y), (hx2, hy2), (hx, hy)], closed=False), stroke=gold, width=s * 0.08, cap="round"))
    doc.add(L, Shape(circle(x, y, s * 0.05), fill=dark))


def grand_opening(rng, W, H, pal=None):
    from . import fonts as _F
    bg, rib, tc, gold, conf = rng.choice(OPEN)
    doc = Doc(W, H, bg)
    for name in ("Confetti", "Frame", "Text", "Ribbon", "Scissors"):
        doc.layer(name)
    s = min(W, H)
    # streamers and confetti, kept mostly off the words
    for _ in range(int(70 * W * H / (s * s) ** 1)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if abs(x - W / 2) < W * 0.45 and H * 0.12 < y < H * 0.6 or abs(x - W / 2) < W * 0.3 and y > H * 0.86:
            continue
        c = rng.choice(conf)
        k = rng.random()
        r = s * rng.uniform(0.006, 0.014)
        if k < 0.4:
            doc.add("Confetti", Shape(polygon(_rot([(x - r, y - r * 0.5), (x + r, y - r * 0.5), (x + r, y + r * 0.5), (x - r, y + r * 0.5)],
                                                   rng.uniform(0, math.pi), x, y)), fill=c))
        elif k < 0.7:
            doc.add("Confetti", Shape(circle(x, y, r * 0.7), fill=c))
        elif k < 0.85:
            doc.add("Confetti", Shape(star(x, y, r * 1.2, r * 0.5, 5, rng.uniform(0, 1)), fill=c))
        else:
            a = rng.uniform(0, math.tau)
            pts = [(x + math.cos(a) * t * r * 6 + math.sin(t * 2.2) * r * 1.6 * -math.sin(a), y + math.sin(a) * t * r * 6 + math.sin(t * 2.2) * r * 1.6 * math.cos(a))
                   for t in [q / 4 for q in range(17)]]
            doc.add("Confetti", Shape(smooth_open(pts), stroke=c, width=r * 0.5, cap="round"))
    if rng.random() < 0.6:
        m = s * 0.035
        doc.add("Frame", Shape(rect(m, m, W - 2 * m, H - 2 * m), stroke=gold, width=s * 0.006))
        doc.add("Frame", Shape(rect(m * 1.5, m * 1.5, W - 3 * m, H - 3 * m), stroke=gold, width=s * 0.002))
    main, top, bottom = rng.choice([("GRAND OPENING", "JOIN US FOR OUR", "COME AND CELEBRATE WITH US"),
                                    ("GRAND OPENING", "WELCOME TO OUR", "SPECIAL OFFERS  •  GIFTS  •  SURPRISES"),
                                    ("NOW OPEN", "WE ARE", "COME AND CELEBRATE WITH US"),
                                    ("GRAND OPENING", "", "THE DOORS ARE OPEN")])
    font = rng.choice(["abril", "shrikhand", "bebas", "montserrat_bold", "playfair", "oswald"])
    words = main.split(" ")
    lines = [main] if (font in ("bebas", "oswald") or len(words) == 1) else words
    cap = H * (0.15 if len(lines) == 1 else 0.12)
    cy0 = H * (0.37 if len(lines) == 1 else 0.3)
    shadow = shade(bg, -0.35) if bg not in ("#FFFFFF", "#FFF6E9") else mix(tc, bg, 0.75)
    for j, ln in enumerate(lines):
        y = cy0 + j * cap * 1.3
        for off, col in ((s * 0.008, shadow), (0, tc)):
            shapes, _w, _c, _ = _F.text(font, ln, W / 2 + off, y + off, cap, W * 0.8, col, keep_case=True)
            for sh in shapes:
                doc.add("Text", sh)
    if top:
        shapes, *_ = _F.text("montserrat", top, W / 2, cy0 - cap * 0.95, cap * 0.24, W * 0.6, gold, keep_case=True)
        for sh in shapes:
            doc.add("Text", sh)
    ry = H * 0.68
    th = H * 0.07
    lead = rng.choice([-1, 1])
    for side in (-1, 1):
        x0 = 0 if side < 0 else W / 2
        x1 = W / 2 if side < 0 else W
        cut = side == lead
        gapx = W * 0.82 if lead > 0 else W * 0.18
        if cut:
            seg = [(x0, ry - th / 2), (x1, ry - th / 2), (x1, ry + th / 2), (x0, ry + th / 2)]
            if lead > 0:
                seg = [(W / 2, ry - th / 2), (gapx - W * 0.012, ry - th / 2), (gapx + W * 0.004, ry + th * 0.05), (gapx - W * 0.012, ry + th / 2), (W / 2, ry + th / 2)]
                seg2 = [(gapx + W * 0.025, ry - th / 2 + th * 0.12), (W, ry - th / 2 + th * 0.25), (W, ry + th / 2 + th * 0.25), (gapx + W * 0.025, ry + th / 2 + th * 0.12),
                        (gapx + W * 0.04, ry + th * 0.1)]
            else:
                seg = [(gapx + W * 0.012, ry - th / 2), (W / 2, ry - th / 2), (W / 2, ry + th / 2), (gapx + W * 0.012, ry + th / 2), (gapx - W * 0.004, ry + th * 0.05)]
                seg2 = [(0, ry - th / 2 + th * 0.25), (gapx - W * 0.025, ry - th / 2 + th * 0.12), (gapx - W * 0.04, ry + th * 0.1), (gapx - W * 0.025, ry + th / 2 + th * 0.12),
                        (0, ry + th / 2 + th * 0.25)]
            for p in (seg, seg2):
                doc.add("Ribbon", Shape(polygon(p), fill=rib))
            doc.add("Ribbon", Shape(polygon([(p[0], p[1] + th * 0.33) for p in seg[:2]], closed=False), stroke=shade(rib, 0.35), width=th * 0.08))
        else:
            doc.add("Ribbon", Shape(rect(x0, ry - th / 2, x1 - x0, th), fill=rib))
            doc.add("Ribbon", Shape(rect(x0, ry - th * 0.2, x1 - x0, th * 0.08), fill=shade(rib, 0.35)))
    _bow(doc, "Ribbon", W / 2, ry, th * 2.6, rib, rng.choice(["classic", "long", "double"]))
    _scissors(doc, gapx + (-1 if lead > 0 else 1) * W * 0.0, ry + th * 0.05, s * 0.14, math.pi if lead > 0 else 0.0,
              gold, shade(gold, -0.4))
    if bottom:
        shapes, *_ = _F.text("montserrat", bottom, W / 2, H * 0.925, H * 0.028, W * 0.7, tc, keep_case=True)
        for sh in shapes:
            doc.add("Text", sh)
    word = main.title()
    title = (f"{word} Banner with Red Ribbon, Big Bow, Golden Scissors and Confetti, Festive Ribbon Cutting Ceremony Template for "
             f"Store, Shop and Business Opening") if rib in ("#D7263D",) else \
            (f"{word} Banner with Ribbon, Bow, Golden Scissors and Confetti, Ribbon Cutting Ceremony Poster for Shop and Business Opening")
    return doc, _info("grand_opening", f"{word} Banner", title, [f"{word} Banner With Ribbon And Scissors", f"{word} Ribbon Cutting Banner"],
                      "A grand opening banner: a ribbon with a big bow, scissors cutting it, confetti and streamers.",
                      ["grand opening", "opening", "ribbon cutting", "ceremony", "scissors", "ribbon", "bow", "confetti", "celebration",
                       "store", "shop", "business", "event", "invitation", "announcement", "banner", "poster"], [rib, gold, tc], bg,
                      size_class="large_digital")


# ---------------------------------------------------------------- light trails
TRAILS = [("#04050D", "#1B1035", ["#FF3B30", "#FF7A00", "#FFB000"], ["#FFFFFF", "#FFF2B3", "#9AD7FF"]),
          ("#020814", "#0B2545", ["#FF2E63", "#FF6B35"], ["#E0FBFC", "#FFFFFF", "#98C1D9"]),
          ("#070312", "#2B0F45", ["#FF00A8", "#FF5E5B"], ["#00F0FF", "#B8F3FF", "#FFFFFF"]),
          ("#060606", "#1F1A12", ["#FF4500", "#FF8C00"], ["#FFE9B0", "#FFFFFF"])]


def _taper(pts, w0, w1):
    left, right = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        left.append((x - dy / ln * w, y + dx / ln * w))
        right.append((x + dy / ln * w, y - dx / ln * w))
    return polygon(left + right[::-1])


def light_trails(rng, W, H, pal=None):
    b0, b1, warm, cool = rng.choice(TRAILS)
    look = rng.choice(["highway", "highway", "streaks"])
    doc = Doc(W, H, b0)
    for k in range(36):
        doc.add("Sky", Shape(rect(0, H * k / 36, W, H - H * k / 36 + 1), fill=mix(b0, b1, (k / 35) ** 1.4)))
    s = min(W, H)
    if look == "highway":
        vx, vy = W * rng.uniform(0.38, 0.62), H * rng.uniform(0.38, 0.46)
        # a far skyline of dim towers with a few lit windows
        x = 0.0
        while x < W:
            bw = W * rng.uniform(0.02, 0.05)
            bh = H * rng.uniform(0.05, 0.2) * (1.3 if abs(x - vx) < W * 0.2 else 1.0)
            tc = mix(b1, "#000000", 0.35)
            doc.add("City", Shape(rect(x, vy - bh, bw, bh + H * 0.02), fill=tc))
            for _ in range(int(bw * bh / (s * s) * 900)):
                wx, wy = x + rng.uniform(0.1, 0.85) * bw, vy - rng.uniform(0.1, 0.95) * bh
                doc.add("City", Shape(rect(wx, wy, bw * 0.08, bh * 0.025), fill=mix(rng.choice(warm + cool), tc, 0.5)))
            x += bw + W * rng.uniform(0.0, 0.01)
        for _ in range(40):
            x, y = vx + rng.gauss(0, W * 0.18), vy + rng.uniform(-0.02, 0.03) * H
            c = rng.choice(warm + cool)
            r = s * rng.uniform(0.004, 0.018)
            doc.add("Bokeh", Shape(circle(x, y, r * 1.8), fill=mix(c, b1, 0.85)))
            doc.add("Bokeh", Shape(circle(x, y, r), fill=mix(c, b1, 0.55)))
        bend = rng.uniform(-0.25, 0.25) * W
        for lane in range(rng.randint(26, 36)):
            side = -1 if lane % 2 else 1
            cols = warm if side < 0 else cool
            off = rng.uniform(0.02, 0.6) * W
            xb = vx + side * off * 1.6
            pts = []
            for i in range(41):
                t = i / 40
                e = 1 - (1 - t) ** 2.2
                x = xb + (vx + side * W * 0.01 - xb) * e + bend * math.sin(math.pi * t) * (1 - t)
                y = H * 1.05 + (vy + H * 0.005 - H * 1.05) * (t ** 0.75)
                pts.append((x, y))
            c = rng.choice(cols)
            w0 = s * rng.uniform(0.004, 0.012)
            for wm, mt in ((5.0, 0.86), (2.4, 0.6), (1.0, 0.0)):
                col = mix(c, b1, mt) if mt else mix(c, "#FFFFFF", 0.3)
                doc.add("Trails", Shape(_taper(pts, w0 * wm, w0 * wm * 0.05), fill=col))
        sub = "Highway Light Trails at Night"
        title = ("Light Trails at Night, Long Exposure Car Lights on a Highway into the City, Red and White Speed Streaks with Bokeh, "
                 "Abstract Night Traffic Background")
        tags = ["highway", "traffic", "city", "night", "car lights", "road", "urban"]
    else:
        for k in range(rng.randint(14, 22)):
            c = rng.choice(warm + cool)
            y0 = H * rng.uniform(0.1, 0.9)
            amp = H * rng.uniform(0.05, 0.25)
            fr = rng.uniform(0.6, 1.6)
            ph = rng.uniform(0, math.tau)
            tilt = H * rng.uniform(-0.2, 0.2)
            pts = [(W * (-0.05 + 1.1 * t), y0 + amp * math.sin(fr * math.tau * t + ph) + (t - 0.5) * tilt)
                   for t in [i / 60 for i in range(61)]]
            w0 = s * rng.uniform(0.003, 0.01)
            w1 = w0 * rng.uniform(0.2, 1.5)
            for wm, mt in ((6.0, 0.88), (2.6, 0.62), (1.0, 0.0)):
                col = mix(c, b0, mt) if mt else mix(c, "#FFFFFF", 0.35)
                doc.add("Trails", Shape(_taper(pts, w0 * wm, w1 * wm), fill=col))
        sub = "Abstract Light Trails"
        title = ("Abstract Light Trails Background, Glowing Long Exposure Speed Streaks and Neon Light Painting Waves on Dark, Motion "
                 "Blur Vector Wallpaper")
        tags = ["light painting", "neon", "glow", "waves", "motion"]
    from .modern import _info as _minfo
    info = _minfo("light_trails", sub, title, [f"{sub} Background", "Light Trails Background", "Long Exposure Light Trails"],
                  "Glowing long-exposure light trails on a dark night background.", [b1] + warm[:2] + cool[:1], b0,
                  ["light trails", "long exposure", "speed", "motion", "night", "glow", "streaks", "bokeh", "dark", "lights"] + tags,
                  ["light trails", "night"])
    return doc, info


# ---------------------------------------------------------------- metal plates (seamless)
METALS = [("Steel", "#A7AEB6", "#E3E7EB", "#5E656D"), ("Dark Gunmetal", "#4A5058", "#7D858F", "#24282D"),
          ("Brushed Aluminum", "#C4CACF", "#F1F3F5", "#868D95"), ("Brass", "#B8923A", "#E8CB82", "#6E5320"),
          ("Blue Steel", "#6F8499", "#B4C3D1", "#38475A"), ("Copper", "#B87346", "#E7AB82", "#6B3B1F")]


def metal_plates(rng, W, H, pal=None):
    name, base, light, dark = rng.choice(METALS)
    look = rng.choice(["riveted", "riveted", "tread"])
    doc = Doc(W, H, dark)
    if look == "riveted":
        cols = rng.choice([2, 3, 4])
        rows = max(1, round(cols * H / W))
        pw, ph = W / cols, H / rows
        g = min(pw, ph) * 0.012
        for i in range(cols):
            for j in range(rows):
                x, y = i * pw + g, j * ph + g
                w, h = pw - 2 * g, ph - 2 * g
                for k in range(14):                                # brushed shading, the same on every plate
                    t = k / 13
                    doc.add("Plates", Shape(rect(x, y + h * k / 14, w, h / 14 + 1), fill=mix(mix(light, base, 0.35), shade(base, -0.12), t)))
                b = min(w, h) * 0.02
                doc.add("Plates", Shape(polygon([(x, y), (x + w, y), (x + w - b, y + b), (x + b, y + b), (x + b, y + h - b), (x, y + h)]), fill=light))
                doc.add("Plates", Shape(polygon([(x + w, y), (x + w, y + h), (x, y + h), (x + b, y + h - b), (x + w - b, y + h - b), (x + w - b, y + b)]),
                                        fill=shade(base, -0.3)))
                for k in range(16):
                    yy = y + h * (k + 0.5) / 16
                    doc.add("Plates", Shape(polygon([(x + b * 2, yy), (x + w - b * 2, yy + h * 0.003)], closed=False),
                                            stroke=mix(base, light, 0.5), width=h * 0.002))
                r = min(w, h) * 0.022
                m = r * 2.4
                nx_, ny_ = max(3, int(w / (r * 7))), max(3, int(h / (r * 7)))
                spots = [(x + m + (w - 2 * m) * q / (nx_ - 1), y + m) for q in range(nx_)] + \
                        [(x + m + (w - 2 * m) * q / (nx_ - 1), y + h - m) for q in range(nx_)] + \
                        [(x + m, y + m + (h - 2 * m) * q / (ny_ - 1)) for q in range(1, ny_ - 1)] + \
                        [(x + w - m, y + m + (h - 2 * m) * q / (ny_ - 1)) for q in range(1, ny_ - 1)]
                for rx_, ry_ in spots:
                    doc.add("Rivets", Shape(circle(rx_ + r * 0.25, ry_ + r * 0.3, r * 1.05), fill=shade(base, -0.35)))
                    doc.add("Rivets", Shape(circle(rx_, ry_, r), fill=base))
                    doc.add("Rivets", Shape(circle(rx_ - r * 0.15, ry_ - r * 0.15, r * 0.7), fill=mix(base, light, 0.55)))
                    doc.add("Rivets", Shape(circle(rx_ - r * 0.35, ry_ - r * 0.35, r * 0.22), fill="#FFFFFF"))
        sub = f"Riveted {name} Plates"
        title = (f"Seamless Riveted {name} Plate Texture, Industrial Metal Sheets with Rivets and Seams, Brushed Metal Vector Background "
                 f"Pattern")
        tags = ["rivets", "riveted", "sheet metal", "plates", "seams", "brushed metal"]
    else:
        doc.background = base
        for k in range(10):
            doc.add("Plates", Shape(rect(0, H * k / 10, W, H / 10 + 1), fill=mix(mix(base, light, 0.25), base, k / 9)))
        n = rng.choice([8, 10, 12])
        dx = W / n
        ny = max(2, round(H / dx))
        if ny % 2:
            ny += 1
        dy = H / ny
        L = dx * 0.36
        for i in range(-1, n + 1):
            for j in range(-1, ny + 1):
                x, y = (i + 0.5) * dx, (j + 0.5) * dy
                a = math.pi / 4 if (i + j) % 2 else -math.pi / 4
                doc.add("Tread", Shape(ellipse(x + L * 0.06, y + L * 0.08, L, L * 0.2, a), fill=shade(base, -0.35)))
                doc.add("Tread", Shape(ellipse(x, y, L, L * 0.2, a), fill=mix(base, light, 0.45)))
                doc.add("Tread", Shape(ellipse(x - L * 0.05, y - L * 0.06, L * 0.75, L * 0.07, a), fill=light))
        sub = f"{name} Diamond Plate"
        title = (f"Seamless {name} Diamond Plate Texture, Industrial Tread Plate Pattern with Raised Non Slip Bumps, Metal Floor Vector "
                 f"Background")
        tags = ["diamond plate", "tread plate", "checker plate", "non slip", "floor", "raised"]
    from .textures import _info as _tinfo
    info = _tinfo("metal_plates", f"{sub} Texture", [sub.lower(), "metal texture"],
                  ["metal", "metallic", "industrial", "steel", "iron", "seamless", "pattern", "repeat", "tile", "hard", "construction",
                   "factory", "grunge", "wallpaper"] + tags, [base, light, dark], doc.background)
    info.update(title_parts=(title, [f"Seamless {sub} Texture", f"{sub} Texture", "Seamless Metal Texture"],
                             f"A seamless {name.lower()} texture: {'riveted plates' if look == 'riveted' else 'diamond tread plate'}."),
                repeats=(1, 1))
    return doc, info


STYLES = {"xmas_wreaths": "Christmas wreaths set (colour or line sketch)", "icicle_borders": "Snowy icicle borders set",
          "gift_bows": "Satin gift bows set", "rainbow_doodles": "Doodle rainbows set (nine)",
          "llama_faces": "Cute llama faces set (nine)", "grand_opening": "Grand opening ribbon-cutting banner",
          "light_trails": "Light trails at night (highway or streaks)", "metal_plates": "Seamless metal plate texture (riveted or tread)"}
GENERATORS = {k: globals()[k] for k in STYLES}


def register(styles, generators, names):
    """Add some of these styles to another category's module (lazily: this module loads when one is drawn)."""
    for k in names:
        styles[k] = STYLES[k]
        generators[k] = GENERATORS[k]
