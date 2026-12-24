"""Japanese New Year 2027 (Year of the Sheep) greeting cards and traditional Japanese seamless patterns (wagara),
the biggest theme in the Japanese top sellers' portfolios on Adobe Stock (maruha, nyaramero, Lily, neg).

Cards: a cute sheep of my own design, gold clouds, plum blossoms, Mt Fuji with the first sunrise, red-and-gold or
soft modern looks, with "HAPPY NEW YEAR 2027" in Latin letters (the app's fonts have no Japanese).
Patterns: asanoha (hemp leaf), shippo (seven treasures), kikko (tortoiseshell), yagasuri (arrow feathers),
ichimatsu (checkerboard), uroko (scales), kanoko (tie-dye dots), all exact seamless tiles."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, mix, shade

LOOKS = {
    "red_gold": dict(bg="#B7282E", paper="#FBF3E4", gold="#E2B25B", ink="#FBF3E4", accent="#FFFFFF", plum="#FFFFFF", text="#FBF3E4"),
    "cream": dict(bg="#FBF3E4", paper="#FFFFFF", gold="#C9A04A", ink="#B7282E", accent="#B7282E", plum="#D94F5C", text="#B7282E"),
    "white": dict(bg="#FFFFFF", paper="#FFFFFF", gold="#D1A954", ink="#2E3A59", accent="#D94F5C", plum="#E8798A", text="#2E3A59"),
    "navy": dict(bg="#1E2A4A", paper="#FBF3E4", gold="#E2B25B", ink="#FBF3E4", accent="#E8798A", plum="#F6C1CC", text="#FBF3E4"),
    "pastel": dict(bg="#F7EDE6", paper="#FFFFFF", gold="#D8B26E", ink="#7A5C58", accent="#E8A0A8", plum="#F0A6B3", text="#7A5C58"),
}


def _text(doc, layer, s, cx, cy, cap, maxw, col, font):
    from . import fonts
    shapes, w, cap_used, _t = fonts.text(font, s, cx, cy, cap, maxw, col, keep_case=True)
    for g in shapes:
        doc.add(layer, g)
    return w, cap_used


def gold_cloud(doc, x, y, w, h, col, line=None):
    """A Japanese-style cloud band (kasumi): a long rounded bar with rounded bumps on top."""
    pts = []
    n = max(2, int(w / h))
    for i in range(n + 1):
        t = i / n
        pts.append((x + w * t, y - h * (0.35 + 0.25 * math.sin(i * 2.1))))
    top = smooth_open(pts)
    p = Path()
    p.M(x, y)
    for i in range(n):
        cx0 = x + w * (i + 0.5) / n
        r = w / n / 2
        for k in range(9):
            a = math.pi + math.pi * k / 8
            p.L(cx0 + math.cos(a) * r, y - h * 0.2 + math.sin(a) * h * 0.8)
    p.L(x + w, y + h * 0.4)
    p.L(x, y + h * 0.4)
    p.Z()
    doc.add("Clouds", Shape(p, fill=col))
    if line:
        doc.add("Clouds", Shape(polygon([(x + h * 0.4, y + h * 0.1), (x + w - h * 0.4, y + h * 0.1)], closed=False), stroke=line, width=h * 0.08,
                                cap="round"))


def plum(doc, x, y, r, col, center, rot=0.0):
    """A five-petal plum blossom (ume)."""
    for k in range(5):
        a = rot + math.tau * k / 5 - math.pi / 2
        doc.add("Plum", Shape(circle(x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, r * 0.48), fill=col))
    doc.add("Plum", Shape(circle(x, y, r * 0.28), fill=center))
    for k in range(5):
        a = rot + math.tau * k / 5 - math.pi / 2 + math.pi / 5
        doc.add("Plum", Shape(circle(x + math.cos(a) * r * 0.36, y + math.sin(a) * r * 0.36, r * 0.06), fill=center))


def sheep(doc, x, y, s, wool, face, line, blush):
    """A cute round sheep facing front, about 2s wide and 2s tall, centred on (x, y)."""
    L = "Sheep"
    for dx in (-0.45, -0.15, 0.15, 0.45):                         # legs
        doc.add(L, Shape(rounded_rect(x + dx * s - s * 0.1, y + s * 0.55, s * 0.2, s * 0.42, s * 0.08), fill=face))
    bumps = [(math.cos(a) * 0.82, math.sin(a) * 0.62 + 0.1) for a in [math.tau * i / 11 for i in range(11)]]
    for bx, by in bumps:                                            # fluffy body: a ring of circles over an oval
        doc.add(L, Shape(circle(x + bx * s, y + by * s, s * 0.32), fill=wool, stroke=line, width=s * 0.03))
    doc.add(L, Shape(ellipse(x, y + s * 0.1, s * 0.86, s * 0.66), fill=wool))
    hx, hy = x, y - s * 0.12
    for sx in (-1, 1):                                              # ears
        doc.add(L, Shape(ellipse(hx + sx * s * 0.5, hy - s * 0.02, s * 0.22, s * 0.1).rotate(sx * 0.4, hx + sx * s * 0.5, hy - s * 0.02), fill=face))
    doc.add(L, Shape(ellipse(hx, hy + s * 0.05, s * 0.36, s * 0.42), fill=face))
    for k, (cx, cy) in enumerate(((-0.16, -0.38), (0.0, -0.44), (0.16, -0.38))):   # wool tuft on the head
        doc.add(L, Shape(circle(hx + cx * s, hy + cy * s, s * 0.15), fill=wool, stroke=line, width=s * 0.025))
    for sx in (-1, 1):
        doc.add(L, Shape(circle(hx + sx * s * 0.14, hy + s * 0.02, s * 0.045), fill=line))
        doc.add(L, Shape(circle(hx + sx * s * 0.14 + s * 0.015, hy, s * 0.014), fill="#FFFFFF"))
        doc.add(L, Shape(ellipse(hx + sx * s * 0.22, hy + s * 0.16, s * 0.07, s * 0.045), fill=blush))
    doc.add(L, Shape(smooth_open([(hx - s * 0.06, hy + s * 0.2), (hx, hy + s * 0.25), (hx + s * 0.06, hy + s * 0.2)]), stroke=line,
                     width=s * 0.025, cap="round"))


def fuji(doc, cx, base, w, h, col, snow, sun=None, sun_r=0):
    if sun:
        doc.add("Fuji", Shape(circle(cx, base - h * 0.95, sun_r), fill=sun))
    pts = [(cx - w / 2, base), (cx - w * 0.1, base - h * 0.95), (cx - w * 0.06, base - h), (cx + w * 0.06, base - h),
           (cx + w * 0.1, base - h * 0.95), (cx + w / 2, base)]
    doc.add("Fuji", Shape(polygon(pts), fill=col))
    cap = [(cx - w * 0.1, base - h * 0.95), (cx - w * 0.06, base - h), (cx + w * 0.06, base - h), (cx + w * 0.1, base - h * 0.95),
           (cx + w * 0.17, base - h * 0.78), (cx + w * 0.1, base - h * 0.82), (cx + w * 0.05, base - h * 0.74), (cx - w * 0.02, base - h * 0.82),
           (cx - w * 0.08, base - h * 0.75), (cx - w * 0.17, base - h * 0.78)]
    doc.add("Fuji", Shape(polygon(cap), fill=snow))


def nengajo(rng, W, H, pal):
    key = rng.choice(list(LOOKS))
    Lk = LOOKS[key]
    doc = Doc(W, H, Lk["bg"])
    m = min(W, H)
    portrait = H > W
    layout = rng.choice(["sheep", "sheep", "fuji"])
    gold = Lk["gold"]
    # gold clouds at top and bottom corners
    for (fx, fy, fw) in ((0.02, 0.07, 0.4), (0.62, 0.1, 0.36), (0.0, 0.95, 0.5), (0.55, 0.92, 0.45)):
        gold_cloud(doc, W * fx, H * fy, W * fw, m * 0.05, mix(gold, Lk["bg"], 0.25 if key in ("red_gold", "navy") else 0.0))
    # year and greeting
    font = rng.choice(["abril", "montserrat_bold", "fredoka"])
    if portrait:
        yy, gy = H * 0.24, H * 0.32
    else:
        yy, gy = H * 0.32, H * 0.42
    tx = W * 0.5 if portrait else W * 0.3
    _w, cap = _text(doc, "Words", "2027", tx, yy, m * 0.16, W * (0.7 if portrait else 0.42), Lk["text"], font)
    _text(doc, "Words", "HAPPY NEW YEAR", tx, yy + cap * 0.9, m * 0.05, W * (0.7 if portrait else 0.42), Lk["text"], "montserrat_bold")
    _text(doc, "Words", "YEAR OF THE SHEEP", tx, yy + cap * 0.9 + m * 0.08, m * 0.028, W * (0.6 if portrait else 0.36),
          mix(Lk["text"], Lk["bg"], 0.25), "montserrat_bold")
    # picture
    px = W * 0.5 if portrait else W * 0.7
    py = H * 0.64 if portrait else H * 0.56
    face = rng.choice(["#3A2F2B", "#F3D9C1", "#5A4A42"])
    line = shade(face, -0.3) if face != "#3A2F2B" else "#2A211E"
    if layout == "fuji":
        fuji(doc, px, py + m * 0.25, m * 0.75, m * 0.42, mix("#2E5E8C", Lk["bg"], 0.1), "#FFFFFF", sun="#E94B3C", sun_r=m * 0.12)
        sheep(doc, px + m * 0.24, py + m * 0.22, m * 0.13, "#FFFFFF", face, line, "#F4A6B0")
    else:
        doc.add("Sun", Shape(circle(px, py - m * 0.05, m * 0.24), fill=mix(Lk["accent"], Lk["bg"], 0.55 if key not in ("red_gold",) else 0.7)))
        sheep(doc, px, py, m * 0.2, "#FFFFFF" if key != "white" else "#FFF8EC", face, line, "#F4A6B0")
    # plum blossoms around the picture, clear of the words
    for k in range(rng.randint(5, 8)):
        a = rng.uniform(0, math.tau)
        rr = m * rng.uniform(0.3, 0.38)
        x, y = px + math.cos(a) * rr * (1.2 if not portrait else 1.0), py + math.sin(a) * rr * 0.8
        if abs(y - yy) < cap and abs(x - tx) < W * 0.25:
            continue
        plum(doc, x, y, m * rng.uniform(0.025, 0.045), Lk["plum"], gold, rng.uniform(0, 1))
    title = ("Japanese New Year Card 2027 for the Year of the Sheep with a Cute Sheep, Gold Clouds and Plum Blossoms, "
             f"{'Vertical' if portrait else 'Horizontal'} Nengajo Postcard Template" + (" with Mount Fuji and the First Sunrise" if layout == "fuji" else ""))
    return doc, {"kind": "calendar", "style": "nengajo", "subject": "Japanese New Year Card 2027 Year of the Sheep",
                 "motifs": ["year of the sheep", "japanese new year", "sheep"],
                 "tags": ["japanese new year", "nengajo", "new year card", "2027", "year of the sheep", "sheep", "ram", "zodiac", "cute",
                          "plum blossom", "gold clouds", "japan", "japanese", "postcard", "greeting card", "happy new year", "traditional",
                          "oshogatsu", "eto"] + (["mount fuji", "first sunrise"] if layout == "fuji" else []),
                 "colors": [Lk["bg"], gold, Lk["accent"]], "bg": Lk["bg"], "size_class": "large_digital",
                 "title_parts": (title, ["Japanese New Year Card 2027", "Year of the Sheep 2027"],
                                 "Japanese New Year 2027 card for the Year of the Sheep."),
                 "must": ["japanese new year", "2027"], "generic_key": "card"}


# ---------------------------------------------------------------- traditional patterns
PATTERN_COLORS = [("#1F3A60", "#F4EFE6"), ("#B7282E", "#FBF3E4"), ("#C9A04A", "#1C1C1C"), ("#2E5D3A", "#EEF0E2"), ("#FFFFFF", "#1F3A60"),
                  ("#E8798A", "#FFF5F2"), ("#5B3A63", "#F3EDF5"), ("#FFFFFF", "#B7282E")]

KIND_NAMES = {"asanoha": ("Asanoha", "hemp leaf"), "shippo": ("Shippo", "seven treasures circles"), "kikko": ("Kikko", "tortoiseshell hexagon"),
              "yagasuri": ("Yagasuri", "arrow feather"), "ichimatsu": ("Ichimatsu", "checkerboard"), "uroko": ("Uroko", "fish scale triangle"),
              "kanoko": ("Kanoko", "tie dye dots")}


def wagara(rng, W, H, pal):
    from .patterns import _setup, _repeat, _info as _pinfo
    T, rx, ry, reps = _setup(rng, W, H)
    kind = rng.choice(list(KIND_NAMES))
    fg, bg = rng.choice(PATTERN_COLORS)
    doc = Doc(W, H, bg)
    n = rng.choice([3, 4, 5, 6])
    if kind in ("uroko", "ichimatsu", "yagasuri") and n % 2:                # every other row or column differs: an even count, or the tile would not join up
        n += 1
    d = T / n
    lw = d * rng.uniform(0.035, 0.06)
    tile = []

    def ln(pts, w=lw):
        tile.append(Shape(polygon(pts, closed=False), stroke=fg, width=w, cap="round", join="round"))

    if kind == "ichimatsu":
        for i in range(n):
            for j in range(n):
                if (i + j) % 2 == 0:
                    tile.append(Shape(rect(i * d, j * d, d, d), fill=fg))
    elif kind == "uroko":
        for j in range(n):                       # rows staggered by half a triangle, as the traditional scales are
            off = d / 2 if j % 2 else 0
            for i in range(-1, n + 1):
                x = i * d + off
                tile.append(Shape(polygon([(x, (j + 1) * d), (x + d / 2, j * d), (x + d, (j + 1) * d)]), fill=fg))
    elif kind == "kanoko":
        for j in range(2 * n + 1):               # the row on the top edge is drawn on the bottom edge as well
            for i in range(n):
                x = (i + (0.5 if j % 2 else 0)) * d
                y = j * d / 2
                for ox in (0, T) if x < d * 0.5 else (0,):
                    tile.append(Shape(polygon([(x + ox, y - d * 0.3), (x + ox + d * 0.3, y), (x + ox, y + d * 0.3), (x + ox - d * 0.3, y)]), fill=fg))
                    tile.append(Shape(circle(x + ox, y, d * 0.09), fill=bg))
    elif kind == "shippo":
        r = d / 2
        for j in range(-1, n + 1):
            for i in range(-1, n + 1):
                for cx, cy in ((i * d, j * d), (i * d + d / 2, j * d + d / 2)):
                    tile.append(Shape(circle(cx, cy, r), stroke=fg, width=lw))
    elif kind == "yagasuri":
        h = d * 1.0
        rows = n
        for i in range(n):
            col_dark = i % 2 == 0
            off = h / 2 if i % 2 else 0
            for j in range(-1, rows + 1):
                y = j * h + off
                x0, x1 = i * d, (i + 1) * d
                pts = [(x0, y), ((x0 + x1) / 2, y + h * 0.35), (x1, y), (x1, y + h * 0.65), ((x0 + x1) / 2, y + h), (x0, y + h * 0.65)]
                tile.append(Shape(polygon(pts), fill=fg if col_dark else mix(fg, bg, 0.55)))
    elif kind == "asanoha":
        # a triangle lattice stretched a little to tile in a square: n columns, m rows
        m = max(1, round(n / 0.866 / 2)) * 2
        w, hh = T / n, T / m
        verts = {}
        for j in range(-2, m + 3):
            for i in range(-2, n + 3):
                verts[(i, j)] = (i * w + (w / 2 if j % 2 else 0), j * hh)
        tris = []
        for j in range(-1, m + 1):
            for i in range(-1, n + 1):
                a, b = verts[(i, j)], verts[(i + 1, j)]
                if j % 2 == 0:
                    c, dd = verts[(i, j + 1)], verts[(i - 1, j + 1)]
                else:
                    c, dd = verts[(i + 1, j + 1)], verts[(i, j + 1)]
                tris.append((a, b, c))
                tris.append((a, c, dd))
        if True:
            for (a, b, c) in tris:
                g = ((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3)
                ln([a, b, c, a])
                for v in (a, b, c):
                    ln([v, g], lw * 0.8)
    if kind == "kikko":
        # flat-topped hexagons: an even number of columns 1.5R apart, rows sqrt(3)R apart, stretched a touch to tile exactly
        cols = max(2, n // 2 * 2)
        R = T / (cols * 1.5)
        rows = max(1, round(T / (math.sqrt(3) * R)))
        sy = T / (rows * math.sqrt(3) * R)
        for ci in range(-1, cols + 2):
            for rj in range(-1, rows + 2):
                cx = ci * 1.5 * R
                cy = (rj + (0.5 if ci % 2 else 0)) * math.sqrt(3) * R * sy
                hx = [(cx + math.cos(math.pi / 3 * k) * R, cy + math.sin(math.pi / 3 * k) * R * sy) for k in range(6)]
                ln(hx + [hx[0]], lw)
                hi = [(cx + (px - cx) * 0.68, cy + (py - cy) * 0.68) for px, py in hx]
                ln(hi + [hi[0]], lw * 0.7)
    _repeat(doc, "Pattern", tile, T, rx, ry)
    jp, en = KIND_NAMES[kind]
    info = _pinfo("wagara", f"Japanese {jp} Pattern", [f"{jp.lower()} pattern", en, "japanese pattern"],
                  ["japanese", "wagara", "traditional", "japan", "asian", "kimono", "textile", "oriental", "geometric", jp.lower(), en,
                   "seamless", "pattern", "background", "wallpaper"], [fg, bg], bg, reps)
    info["title_parts"] = (f"Traditional Japanese {jp} Seamless Pattern, {en.title()} Wagara Background for Kimono Textile, Wrapping and New Year Design",
                           [f"Japanese {jp} Seamless Pattern", "Traditional Japanese Pattern"],
                           f"Traditional Japanese {jp} ({en}) seamless pattern.")
    return doc, info


def oni(doc, x, y, s, skin, hair, line):
    """A cute oni (Japanese ogre) face for Setsubun: round face, two horns, curly hair, little fangs."""
    L = "Oni"
    for sx in (-1, 1):
        doc.add(L, Shape(polygon([(x + sx * s * 0.42, y - s * 0.62), (x + sx * s * 0.62, y - s * 1.08), (x + sx * s * 0.2, y - s * 0.75)]),
                         fill="#F2D16B", stroke=line, width=s * 0.03, join="round"))
    doc.add(L, Shape(circle(x, y, s * 0.8), fill=skin, stroke=line, width=s * 0.035))
    for k in range(7):                                              # curly hair along the top
        a = math.pi + 0.35 + (math.pi - 0.7) * k / 6
        doc.add(L, Shape(circle(x + math.cos(a) * s * 0.7, y + math.sin(a) * s * 0.7, s * 0.17), fill=hair))
    for sx in (-1, 1):
        doc.add(L, Shape(polygon([(x + sx * s * 0.42, y - s * 0.12), (x + sx * s * 0.14, y - s * 0.02)], closed=False), stroke=line,
                         width=s * 0.06, cap="round"))
        doc.add(L, Shape(circle(x + sx * s * 0.28, y + s * 0.1, s * 0.09), fill=line))
        doc.add(L, Shape(circle(x + sx * s * 0.26, y + s * 0.07, s * 0.03), fill="#FFFFFF"))
    doc.add(L, Shape(smooth_open([(x - s * 0.28, y + s * 0.38), (x, y + s * 0.5), (x + s * 0.28, y + s * 0.38)]), stroke=line, width=s * 0.05,
                     cap="round"))
    for sx in (-1, 1):
        doc.add(L, Shape(polygon([(x + sx * s * 0.14, y + s * 0.42), (x + sx * s * 0.2, y + s * 0.3), (x + sx * s * 0.26, y + s * 0.4)]),
                         fill="#FFFFFF"))


def masu(doc, x, y, s, wood, line, bean):
    """A square wooden measuring box (masu) heaped with roasted soybeans."""
    L = "Masu"
    for k in range(9):
        a = math.pi + math.pi * (k + 0.5) / 9
        doc.add(L, Shape(circle(x + math.cos(a) * s * 0.55, y - s * 0.32 + math.sin(a) * s * 0.18, s * 0.13), fill=bean, stroke=shade(bean, -0.25),
                         width=s * 0.02))
    doc.add(L, Shape(polygon([(x - s * 0.7, y - s * 0.35), (x + s * 0.7, y - s * 0.35), (x + s * 0.58, y + s * 0.55), (x - s * 0.58, y + s * 0.55)]),
                     fill=wood, stroke=line, width=s * 0.03, join="round"))
    doc.add(L, Shape(polygon([(x - s * 0.7, y - s * 0.35), (x + s * 0.7, y - s * 0.35)], closed=False), stroke=shade(wood, -0.25), width=s * 0.06))


def setsubun(rng, W, H, pal):
    bg = rng.choice(["#FBF3E4", "#FFF6E0", "#F4E9DA", "#E8F1EA"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    ink = "#7A2E1F"
    portrait = H > W
    skin = rng.choice(["#E5533D", "#4A7DC4", "#E5533D"])
    ox, oy = (W * 0.5, H * 0.56) if portrait else (W * 0.66, H * 0.52)
    oni(doc, ox, oy, m * 0.2, skin, "#3A2A22", "#3A2A22")
    masu(doc, ox + m * 0.26, oy + m * 0.3, m * 0.12, "#D9B27C", "#7A5A3A", "#E8C27A")
    tx = W * 0.5 if portrait else W * 0.3
    ty = H * 0.18 if portrait else H * 0.42
    for _ in range(rng.randint(14, 24)):                         # thrown beans, kept off the oni and the words
        x, y = rng.uniform(m * 0.05, W - m * 0.05), rng.uniform(m * 0.05, H - m * 0.05)
        if abs(x - ox) < m * 0.32 and abs(y - oy) < m * 0.42:
            continue
        if abs(x - tx) < W * (0.4 if portrait else 0.24) and ty - m * 0.1 < y < ty + m * 0.22:
            continue
        doc.add("Beans", Shape(ellipse(x, y, m * 0.012, m * 0.01).rotate(rng.uniform(0, 3), x, y), fill="#E8C27A"))
    for k in range(rng.randint(4, 6)):
        a = rng.uniform(0, math.tau)
        plum(doc, ox + math.cos(a) * m * 0.38, oy + math.sin(a) * m * 0.36, m * 0.03, "#E8798A", "#C9A04A", rng.uniform(0, 1))
    _w, cap = _text(doc, "Words", "SETSUBUN", tx, ty, m * 0.1, W * (0.75 if portrait else 0.44), ink, rng.choice(["abril", "fredoka", "montserrat_bold"]))
    _text(doc, "Words", "FEBRUARY 3", tx, ty + cap * 1.1, m * 0.04, W * 0.4, mix(ink, bg, 0.3), "montserrat_bold")
    _text(doc, "Words", "DEMONS OUT, LUCK IN!", tx, ty + cap * 1.1 + m * 0.07, m * 0.03, W * 0.4, mix(ink, bg, 0.3), "montserrat_bold")
    title = ("Setsubun Japanese Bean Throwing Festival Card with a Cute Red Oni Demon, a Wooden Masu Box of Roasted Soybeans and "
             f"Plum Blossoms, February 3 {'Vertical' if portrait else 'Horizontal'} Banner")
    return doc, {"kind": "calendar", "style": "setsubun", "subject": "Setsubun Bean Throwing Festival", "motifs": ["setsubun", "oni", "soybeans"],
                 "tags": ["setsubun", "oni", "demon", "ogre", "bean throwing", "mamemaki", "soybeans", "masu", "japanese festival", "february",
                          "japan", "japanese", "spring", "cute", "plum blossom", "lucky", "tradition", "card", "banner"],
                 "colors": [bg, skin, ink], "bg": bg, "size_class": "large_digital",
                 "title_parts": (title, ["Setsubun Festival Card", "Setsubun Oni and Beans"], "Setsubun card with a cute oni, beans in a masu box and plum blossoms."),
                 "must": ["setsubun", "oni"], "generic_key": "card"}


STYLES = {"nengajo": "Japanese New Year card 2027 (Year of the Sheep)", "setsubun": "Setsubun (oni, beans, February 3)",
          "jp_sale": "Japanese New Year sale banner (lucky bag)"}
GENERATORS = {"nengajo": nengajo, "setsubun": setsubun}


def _jp_sale(rng, W, H, pal):
    from .trends3 import jp_sale
    return jp_sale(rng, W, H, pal)


GENERATORS["jp_sale"] = _jp_sale
