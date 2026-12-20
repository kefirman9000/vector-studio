"""More Christmas, from the top sellers (Liliya, Ardea-studio, bokmok, ugguggu, Neo, ink drop, PureSolution) and Adobe Stock's
newest pages: a mid-century geometric quilt pattern, card sets of four, a paper-art snowy village (with an optional
product podium), a candy cane border, "Nice List" rubber stamps, luxury gold-on-navy and retro lace cards, and vintage
halftone paper cut-out ornaments."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, star, arc, mix, shade
from .xmas import SCHEMES, bauble, tree, fir_branch, holly, star5, sparkle, snowflake, gift, candy_cane, _info as _xinfo, _text, SCRIPT_FONTS, _font


def _info(style, subject, motifs, tags, colors, bg, title, short, desc, kind="background"):
    key = {"background": "background", "ornament": "object"}.get(kind, "background")
    if style in ("xmas_card_set", "xmas_lux_card"):
        key = "card"
    return _xinfo(style, subject, motifs, tags, colors, bg, key, title, short, desc, kind=kind)

MID = [("#C8102E", "#1F6B3A", "#F2E8D5", "#D4A84B", "#0F3D24"), ("#B23A48", "#2F6F73", "#F6EFE3", "#E0B157", "#1D3B53"),
       ("#D1495B", "#00798C", "#F4EBDC", "#EDAE49", "#30638E"),
    ("#A4161A", "#2D6A4F", "#F8F1E5", "#C9A227", "#081C15"),
    ("#C1121F", "#386641", "#FDF0D5", "#E9B949", "#14213D"),
    ("#9D0208", "#40916C", "#F5EBE0", "#D4A373", "#1B4332"),
    ("#BC4749", "#6A994E", "#F2E8CF", "#E5B25D", "#283618")
]


# ---------------------------------------------------------------- mid-century geometric quilt (seamless)
def _cell(tile, kind, x, y, d, cols, bgc):
    red, green, cream, gold, dark = cols
    if kind == "stripes":
        for k in range(4):
            tile.append(Shape(rect(x, y + d * k / 4, d, d / 8), fill=red))
    elif kind == "star":
        tile.append(Shape(star(x + d / 2, y + d / 2, d * 0.38, d * 0.17, 5), fill=gold))
    elif kind == "tree":
        tile.append(Shape(polygon([(x + d / 2, y + d * 0.12), (x + d * 0.8, y + d * 0.78), (x + d * 0.2, y + d * 0.78)]), fill=green))
        tile.append(Shape(rect(x + d * 0.46, y + d * 0.78, d * 0.08, d * 0.1), fill=dark))
    elif kind == "sparkle":
        for (fx, fy, r) in ((0.5, 0.5, 0.3), (0.2, 0.22, 0.1), (0.8, 0.8, 0.1)):
            tile += sparkle(x + d * fx, y + d * fy, d * r, gold if r > 0.2 else red)
    elif kind == "diamond":
        tile.append(Shape(polygon([(x + d / 2, y), (x + d, y + d / 2), (x + d / 2, y + d), (x, y + d / 2)]), fill=green))
        tile.append(Shape(polygon([(x + d / 2, y + d * 0.25), (x + d * 0.75, y + d / 2), (x + d / 2, y + d * 0.75), (x + d * 0.25, y + d / 2)]), fill=cream))
    elif kind == "bauble":
        tile.append(Shape(circle(x + d / 2, y + d * 0.56, d * 0.28), fill=red))
        tile.append(Shape(rect(x + d * 0.43, y + d * 0.2, d * 0.14, d * 0.1), fill=gold))
        tile.append(Shape(rect(x + d * 0.22, y + d * 0.52, d * 0.56, d * 0.07), fill=cream))
    elif kind == "half":
        p = Path()
        p.M(x, y + d)
        arc(x + d / 2, y + d, d / 2, math.pi, math.tau, path=p, move=False)
        p.Z()
        tile.append(Shape(p, fill=red))
        tile.append(Shape(circle(x + d / 2, y + d * 0.35, d * 0.1), fill=gold))
    elif kind == "checks":
        for i in range(4):
            for j in range(4):
                if (i + j) % 2 == 0:
                    tile.append(Shape(rect(x + d * i / 4, y + d * j / 4, d / 4, d / 4), fill=green))
    else:   # snowflake
        tile += snowflake(x + d / 2, y + d / 2, d * 0.34, dark, w=d * 0.04)


def xmas_quilt(rng, W, H, pal):
    from .patterns import _setup, _repeat, _info as _pinfo
    T, rx, ry, reps = _setup(rng, W, H)
    cols = rng.choice(MID)
    red, green, cream, gold, dark = cols
    doc = Doc(W, H, cream)
    n = rng.choice([3, 4])
    d = T / n
    kinds = ["stripes", "star", "tree", "sparkle", "diamond", "bauble", "half", "checks", "snowflake"]
    tile = []
    for j in range(n):
        for i in range(n):
            bgc = [cream, mix(cream, gold, 0.25), mix(cream, green, 0.15)][(i + 2 * j) % 3]
            tile.append(Shape(rect(i * d, j * d, d, d), fill=bgc))
            _cell(tile, kinds[(i * 3 + j * 5 + rng.randint(0, 2)) % len(kinds)], i * d, j * d, d, cols, bgc)
    _repeat(doc, "Pattern", tile, T, rx, ry)
    info = _pinfo("xmas_quilt", "Mid-Century Christmas Geometric Pattern", ["christmas", "geometric", "mid century"],
                  ["christmas", "seamless", "pattern", "geometric", "mid century", "retro", "squares", "stripes", "stars", "sparkles",
                   "trees", "baubles", "patchwork", "quilt", "holiday", "wrapping paper", "new year"], [red, green, gold], cream, reps)
    info["title_parts"] = ("Mid-Century Christmas Seamless Geometric Pattern with Squares, Stripes, Stars, Sparkles, Trees and Baubles, Retro "
                           "Holiday Patchwork Background for Wrapping Paper",
                           ["Mid-Century Christmas Geometric Pattern", "Christmas Patchwork Pattern"], "Mid-century geometric Christmas patchwork pattern.")
    info["season"] = "christmas"
    return doc, info


# ---------------------------------------------------------------- card set of four
def xmas_card_set(rng, W, H, pal):
    cols = rng.choice(MID)
    red, green, cream, gold, dark = cols
    bg = rng.choice(["#FFFFFF", "#EFEAE2"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    gap = m * 0.04
    ncol, nrow = (4, 1) if W / H > 2.2 else (2, 2) if W / H < 1.2 else (4, 1)
    cw = min((W - gap * (ncol + 1)) / ncol, ((H - gap * (nrow + 1)) / nrow) / 1.4)
    ch = cw * 1.4
    X0 = (W - ncol * cw - (ncol - 1) * gap) / 2
    Y0 = (H - nrow * ch - (nrow - 1) * gap) / 2
    P = dict(SCHEMES["classic"], red=red, green=green, gold=gold, dark=dark, white="#FFFFFF", extra=[red, gold, green, cream])
    greet = ["Merry Christmas", "Happy Holidays", "Season's Greetings", "Happy New Year"]
    designs = ["tree", "bauble", "quilt", "star"]
    rng.shuffle(designs)
    font = _font(rng, SCRIPT_FONTS)
    for i in range(4):
        x = X0 + (i % ncol) * (cw + gap)
        y = Y0 + (i // ncol) * (ch + gap)
        cbg = [cream, red, green, dark][i % 4]
        ink = dark if cbg == cream else "#FFFFFF"
        doc.add("Cards", Shape(rect(x + cw * 0.02, y + cw * 0.03, cw, ch), fill=shade(bg, -0.12)))
        doc.add("Cards", Shape(rect(x, y, cw, ch), fill=cbg))
        kind = designs[i]
        cx, cy = x + cw / 2, y + ch * 0.42
        if kind == "tree":
            for s in tree(rng, cx, y + ch * 0.66, ch * 0.5, dict(P, green=green if cbg != green else mix(green, "#FFFFFF", 0.3)), rng.choice(["layered", "scallop", "lowpoly", "stars"])):
                doc.add("Art", s)
        elif kind == "bauble":
            for s in bauble(rng, cx, cy + ch * 0.04, cw * 0.26, gold if cbg != cream else red, P, hang=ch * 0.16):
                doc.add("Art", s)
        elif kind == "quilt":
            d = cw * 0.2
            tile = []
            kinds = ["stripes", "star", "tree", "sparkle", "diamond", "bauble", "checks", "half", "snowflake"]
            for j in range(3):
                for k in range(3):
                    bx, by = cx - d * 1.5 + k * d, cy - d * 1.5 + j * d
                    tile.append(Shape(rect(bx, by, d, d), fill=[cream, mix(cream, gold, 0.25), mix(cream, green, 0.15)][(j + k) % 3]))
                    _cell(tile, kinds[(j * 3 + k) % 9], bx, by, d, cols, cream)
            for s in tile:
                doc.add("Art", s)
        else:
            for s in star5(cx, cy, cw * 0.28, gold):
                doc.add("Art", s)
            for k in range(10):
                a = rng.uniform(0, math.tau)
                for s in sparkle(cx + math.cos(a) * cw * 0.38, cy + math.sin(a) * cw * 0.38, cw * 0.03, gold):
                    doc.add("Art", s)
        _text(doc, "Words", greet[i], cx, y + ch * 0.8, cw * 0.1, cw * 0.84, ink, font)
        _text(doc, "Words", "AND HAPPY NEW YEAR" if i == 0 else "2027", cx, y + ch * 0.9, cw * 0.04, cw * 0.7, gold, "montserrat_bold")
    title = ("Set of Four Christmas and New Year 2027 Greeting Card Templates in Mid-Century Modern Style with Trees, Baubles, Stars and "
             "Geometric Patterns")
    return doc, _info("xmas_card_set", "Christmas Card Templates Set", ["christmas cards", "greeting card templates", "mid century"],
                      ["greeting card", "card", "template", "set", "mid century", "modern", "retro", "tree", "bauble", "star", "geometric",
                       "invitation", "postcard", "2027"], [red, green, gold], bg, title, ["Christmas Card Templates Set", "Set of Four Christmas Cards"],
                      "Four Christmas greeting card templates.")


# ---------------------------------------------------------------- paper-art snowy village
def _house(doc, layer, x, base, w, h, wall, roof, light, snow):
    doc.add(layer, Shape(rect(x - w / 2, base - h, w, h), fill=wall))
    doc.add(layer, Shape(polygon([(x - w * 0.62, base - h), (x, base - h - w * 0.55), (x + w * 0.62, base - h)]), fill=roof))
    doc.add(layer, Shape(polygon([(x - w * 0.62, base - h), (x, base - h - w * 0.55), (x + w * 0.62, base - h), (x + w * 0.5, base - h - w * 0.05),
                                  (x, base - h - w * 0.45), (x - w * 0.5, base - h - w * 0.05)]), fill=snow))
    for (fx, fy) in ((-0.22, 0.55), (0.22, 0.55)):
        doc.add(layer, Shape(rect(x + fx * w - w * 0.1, base - h * fy - w * 0.1, w * 0.2, w * 0.2), fill=light))
    doc.add(layer, Shape(rect(x - w * 0.09, base - h * 0.32, w * 0.18, h * 0.32), fill=shade(wall, -0.3)))


def xmas_village(rng, W, H, pal):
    look = rng.choice(["green", "red", "navy", "blue"])
    bgc = {"green": "#1F5E3B", "red": "#A4161A", "navy": "#14213D", "blue": "#2B5C9E"}[look]
    P = dict(SCHEMES["classic"])
    doc = Doc(W, H, bgc)
    m = min(W, H)
    d = m * 0.008
    podium = rng.random() < 0.35
    # hanging ornaments from the top
    for k in range(rng.randint(4, 7)):
        x = W * (0.06 + 0.88 * k / 6 + rng.uniform(-0.03, 0.03))
        if W * 0.28 < x < W * 0.72 and not podium:
            continue
        hang = H * rng.uniform(0.06, 0.22)
        for s in bauble(rng, x, hang + m * 0.06, m * rng.uniform(0.035, 0.055), rng.choice(["#C8102E", "#D4A84B", "#FFFFFF"]), P, hang=hang):
            doc.add("Baubles", s)
    # layered snowy hills with houses and trees, back to front
    layers = 3
    for L in range(layers):
        t = L / (layers - 1)
        base = H * (0.7 + 0.1 * L)
        hill = [(0, H)] + [(W * k / 40, base - H * 0.04 * math.sin(k / 40 * math.pi * (2 + L) + L * 1.3)) for k in range(41)] + [(W, H)]
        col = mix("#FFFFFF", bgc, 0.35 - 0.3 * t)
        doc.add(f"Layer {L + 1}", Shape(polygon(hill).translate(d * 0.5, d), fill=shade(bgc, -0.35)))
        for k in range(rng.randint(3, 6)):
            x = W * rng.uniform(0.02, 0.98)
            if podium and abs(x - W / 2) < m * 0.32 and L == layers - 1:
                continue
            yb = base - H * 0.04 * math.sin(x / W * math.pi * (2 + L) + L * 1.3) + H * 0.01
            if rng.random() < 0.5:
                _house(doc, f"Layer {L + 1}", x, yb, m * (0.1 + 0.06 * t), m * (0.085 + 0.045 * t), mix("#F4E3C7", bgc, 0.3 - 0.3 * t),
                       mix("#8B2E2E", bgc, 0.3 - 0.3 * t), "#FFD166", "#FFFFFF")
            else:
                h = m * (0.15 + 0.12 * t) * rng.uniform(0.8, 1.2)
                for s in tree(rng, x, yb, h, dict(P, green=mix("#2E7D5B", bgc, 0.3 - 0.3 * t)), "layered", deco=False):
                    doc.add(f"Layer {L + 1}", s)
        doc.add(f"Layer {L + 1}", Shape(polygon(hill), fill=col))
    # falling snow
    for _ in range(int(120 * W * H / (5600 * 3150))):
        doc.add("Snow", Shape(circle(rng.uniform(0, W), rng.uniform(0, H * 0.75), m * rng.uniform(0.002, 0.006)), fill="#FFFFFF"))
    if podium:
        px, py = W / 2, H * 0.78
        for k, (pw, ph, col) in enumerate(((m * 0.6, m * 0.08, "#F4E3C7"), (m * 0.44, m * 0.07, "#FFFFFF"))):
            yy = py - k * m * 0.07
            doc.add("Podium", Shape(rect(px - pw / 2, yy - ph, pw, ph), fill=shade(col, -0.08)))
            doc.add("Podium", Shape(ellipse(px, yy - ph, pw / 2, m * 0.03), fill=col))
        words_y = H * 0.18
    else:
        words_y = H * 0.36
    _w, cap = _text(doc, "Words", "Merry Christmas", W / 2, words_y, m * 0.12, W * 0.55, "#FFFFFF", _font(rng, SCRIPT_FONTS))
    _text(doc, "Words", "AND HAPPY NEW YEAR", W / 2, words_y + cap * 0.8 + m * 0.04, m * 0.035, W * 0.45, "#FFD166", "montserrat_bold")
    tone = {"green": "Green", "red": "Red", "navy": "Navy Blue", "blue": "Blue"}[look]
    title = (f"{tone} Merry Christmas and Happy New Year Banner in Paper Art Style with a Snowy Winter Village, Houses, Pine Trees and Hanging Ornaments"
             + (", Product Display Podium" if podium else ""))
    return doc, _info("xmas_village", "Christmas Paper Art Village Banner", ["christmas village", "paper art", "winter landscape"],
                      ["paper art", "paper cut", "village", "houses", "winter landscape", "snowy", "pine trees", "ornaments", "banner",
                       "greeting card", "merry christmas"] + (["podium", "product display", "stage", "mockup"] if podium else []),
                      [bgc, "#FFFFFF", "#FFD166"], bgc, title, ["Christmas Paper Art Village", "Christmas Winter Village Banner"],
                      "Paper art Christmas banner with a snowy village, pine trees and hanging ornaments.")


# ---------------------------------------------------------------- candy cane border
def candy_border(rng, W, H, pal):
    P = dict(SCHEMES["white"])
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    rows = rng.choice([1, 2, 3])
    red = rng.choice(["#C8102E", "#D62828", "#2E7D32"])
    for r in range(rows):
        y = H * (r + 1) / (rows + 1)
        h = m * rng.uniform(0.045, 0.07)
        doc.add("Border", Shape(rounded_rect(-h, y - h / 2, W + 2 * h, h, h / 2), fill="#FFFFFF", stroke=shade(red, -0.3), width=h * 0.06))
        from .clipshape import clip
        stripes = []
        step = h * 1.1
        k = -2
        while k * step < W + h * 2:
            x = k * step
            stripes.append(Shape(polygon([(x, y + h), (x + step * 0.45, y + h), (x + step * 0.45 + h * 1.4, y - h), (x + h * 1.4, y - h)]), fill=red))
            k += 1
        for s in clip(stripes, rounded_rect(-h, y - h / 2, W + 2 * h, h, h / 2)):
            doc.add("Border", s)
        if r == 0 and rows < 3:
            for k in range(rng.randint(3, 5)):                    # a few canes and holly along the top
                x = W * (0.15 + 0.7 * k / 4)
                for s in candy_cane(rng, x, H * 0.12 if rows == 1 else H * 0.1, m * 0.12, rng.uniform(-0.3, 0.3), dict(P, red=red)):
                    doc.add("Canes", s)
    title = "Christmas Candy Cane Seamless Straight Line Border with Red and White Stripes, Xmas Divider Set Isolated on White"
    return doc, _info("candy_border", "Candy Cane Border", ["candy cane border", "striped line", "divider"],
                      ["candy cane", "border", "line", "stripes", "striped", "red and white", "seamless", "divider", "frame", "candy",
                       "sweet", "peppermint", "decoration", "isolated"], [red, "#FFFFFF"], "#FFFFFF", title,
                      ["Candy Cane Line Border", "Candy Cane Stripe Divider"], "Seamless candy cane striped line borders.", kind="ornament")


# ---------------------------------------------------------------- rubber stamps
STAMP_WORDS = [("NICE LIST", "APPROVED"), ("SANTA'S", "WORKSHOP"), ("NORTH POLE", "SPECIAL DELIVERY"), ("DO NOT OPEN", "UNTIL DEC 25"),
               ("HO HO HO", "MERRY XMAS"), ("NICE", "CERTIFIED"), ("ELF", "INSPECTED"), ("FRAGILE", "HANDLE WITH CARE"), ("PRIORITY", "SLEIGH MAIL")]


def xmas_stamps(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#F6EFE3"])
    doc = Doc(W, H, bg)
    ink = rng.choice(["#C8102E", "#B3202A", "#1F6B3A", "#1D3557"])
    n = rng.choice([6, 9])
    words = rng.sample(STAMP_WORDS, n)
    from .trends2 import _grid
    for i, ((cx, cy, t), (w1, w2)) in enumerate(zip(_grid(n, W, H), words)):
        a = rng.uniform(-0.25, 0.25)
        kind = ["circle", "rect", "oval"][i % 3]
        s = t * 0.42
        layer = f"Stamp {i + 1}"
        if kind == "circle":
            doc.add(layer, Shape(circle(cx, cy, s), stroke=ink, width=s * 0.06))
            doc.add(layer, Shape(circle(cx, cy, s * 0.82), stroke=ink, width=s * 0.025))
            for k in range(2):
                for sh in star5(cx + (k * 2 - 1) * s * 0.62, cy, s * 0.08, ink):
                    doc.add(layer, sh)
            _text(doc, layer, w1, cx, cy - s * 0.15, s * 0.22, s * 1.05, ink, "bebas")
            _text(doc, layer, w2, cx, cy + s * 0.22, s * 0.13, s * 1.0, ink, "montserrat_bold")
        else:
            w, h = (s * 2, s * 1.05) if kind == "rect" else (s * 2, s * 1.2)
            if kind == "rect":
                doc.add(layer, Shape(rounded_rect(cx - w / 2, cy - h / 2, w, h, s * 0.08), stroke=ink, width=s * 0.07))
                doc.add(layer, Shape(rounded_rect(cx - w / 2 + s * 0.1, cy - h / 2 + s * 0.1, w - s * 0.2, h - s * 0.2, s * 0.05), stroke=ink, width=s * 0.025))
            else:
                doc.add(layer, Shape(ellipse(cx, cy, w / 2, h / 2), stroke=ink, width=s * 0.07))
            _text(doc, layer, w1, cx, cy - h * 0.12, s * 0.28, w * 0.8, ink, "bebas")
            _text(doc, layer, w2, cx, cy + h * 0.22, s * 0.12, w * 0.75, ink, "montserrat_bold")
        # distressed: knock specks out of the ink, then turn the whole stamp a little
        for _ in range(rng.randint(25, 45)):
            ang, dd = rng.uniform(0, math.tau), s * rng.uniform(0, 1.05)
            doc.add(layer, Shape(circle(cx + math.cos(ang) * dd, cy + math.sin(ang) * dd, s * rng.uniform(0.008, 0.03)), fill=bg))
        for L in doc.layers:
            if L[0] == layer:
                for sh in L[1]:
                    sh.path = sh.path.rotate(a, cx, cy)
    named = ", ".join(f"{w1.title()} {w2.title()}" for w1, w2 in words[:3])
    title = f"Set of {n} Vintage Christmas Rubber Stamps: {named} and More, Grunge Holiday Labels for Gift Tags and Packaging"
    return doc, _info("xmas_stamps", "Christmas Rubber Stamps Set", ["rubber stamps", "nice list", "north pole"],
                      ["stamp", "rubber stamp", "grunge", "vintage", "retro", "nice list", "approved", "santa", "north pole", "workshop",
                       "label", "badge", "seal", "gift tag", "packaging", "set"], [ink], bg, title,
                      [f"Set of {n} Christmas Rubber Stamps", "Nice List Stamps"], f"A set of {n} vintage Christmas rubber stamps.", kind="ornament")


# ---------------------------------------------------------------- luxury gold / retro lace card
def xmas_lux_card(rng, W, H, pal):
    look = rng.choice(["navy", "navy", "green", "lace", "burgundy", "plum", "forest"])
    bgc = {"navy": "#0E2240", "green": "#12372A", "lace": "#B3202A", "burgundy": "#4A0E1C", "plum": "#2E1A3A", "forest": "#0F2E22"}[look]
    gold = "#D9B25F" if rng.random() < 0.75 else "#C9CED6"            # now and then silver instead of gold
    doc = Doc(W, H, bgc)
    m = min(W, H)
    cx, cy = W / 2, H / 2
    if look == "lace":
        # a round paper doily: scalloped edge, a ring of holes and a plain middle
        R = m * 0.42
        pts = [(cx + math.cos(t) * R * (1 + 0.05 * abs(math.sin(t * 18))), cy + math.sin(t) * R * (1 + 0.05 * abs(math.sin(t * 18))))
               for t in [math.tau * i / 720 for i in range(720)]]
        doc.add("Lace", Shape(polygon(pts), fill="#FFFFFF"))
        for ring, (rr, nh, hr) in enumerate(((0.92, 48, 0.011), (0.83, 36, 0.015), (0.74, 24, 0.009))):
            for k in range(nh):
                a = math.tau * (k + 0.5 * ring) / nh
                doc.add("Lace", Shape(circle(cx + math.cos(a) * R * rr, cy + math.sin(a) * R * rr, m * hr), fill=bgc))
        doc.add("Lace", Shape(circle(cx, cy, R * 0.64), stroke=gold, width=m * 0.004))
        ink, inner = "#B3202A", R * 0.62
    else:
        # gold foil line art: a star-topped tree of zigzag garland lines, with dots and sparkles
        ink, inner = gold, m * 0.4
        for k in range(rng.randint(30, 60)):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            if abs(x - cx) < m * 0.45 and abs(y - cy) < m * 0.48:
                continue
            for s in (sparkle(x, y, m * rng.uniform(0.006, 0.016), gold) if rng.random() < 0.5 else [Shape(circle(x, y, m * 0.003), fill=gold)]):
                doc.add("Sparkles", s)
        doc.add("Frame", Shape(rect(W * 0.04, H * 0.05, W * 0.92, H * 0.9), stroke=gold, width=m * 0.003))
    th, tw = inner * (0.9 if look == "lace" else 1.25), inner * (0.55 if look == "lace" else 0.75)
    ty = cy - inner * 0.28
    pts = []
    for k in range(9):
        t = k / 8
        y = ty - th * 0.45 + th * 0.8 * t
        hw = tw * (0.1 + 0.9 * t) / 2
        pts += [(cx - hw, y), (cx + hw, y + th * 0.05)] if k % 2 == 0 else [(cx + hw, y), (cx - hw, y + th * 0.05)]
    doc.add("Tree", Shape(polygon(pts, closed=False), stroke=ink, width=m * 0.004, join="round"))
    for s in star5(cx, ty - th * 0.5, m * 0.03, ink):
        doc.add("Tree", s)
    for k in range(9):
        t = rng.uniform(0.15, 0.9)
        y = ty - th * 0.45 + th * 0.8 * t
        doc.add("Tree", Shape(circle(cx + rng.uniform(-0.4, 0.4) * tw * t, y, m * 0.008), fill=ink))
    _w, cap = _text(doc, "Words", "Merry Christmas", cx, cy + inner * 0.42, inner * 0.2, inner * 1.3, ink, _font(rng, SCRIPT_FONTS))
    _text(doc, "Words", "AND A HAPPY NEW YEAR", cx, cy + inner * 0.42 + cap * 0.7 + m * 0.02, m * 0.022, inner * 1.1, ink if look != "lace" else gold, "montserrat_bold")
    title = ("Retro Christmas Card with a White Paper Lace Doily Frame and a Minimal Line Art Tree on Red Background" if look == "lace" else
             f"Luxury Christmas Greeting Card with Gold Foil Line Art Tree, Stars and Sparkles on {'Dark Blue' if look == 'navy' else 'Dark Green'} Background")
    return doc, _info("xmas_lux_card", "Luxury Gold Christmas Card" if look != "lace" else "Retro Lace Christmas Card",
                      ["christmas card", "gold foil" if look != "lace" else "paper lace", "line art tree"],
                      ["greeting card", "luxury", "elegant", "gold", "foil", "line art", "minimal", "tree", "sparkles", "invitation"] +
                      (["lace", "doily", "retro", "vintage"] if look == "lace" else ["dark blue", "navy"]), [bgc, gold], bgc, title,
                      ["Luxury Gold Christmas Card" if look != "lace" else "Retro Lace Christmas Card", "Elegant Christmas Card"],
                      "An elegant Christmas card with a line-art tree.")


# ---------------------------------------------------------------- halftone paper cut-out ornaments
def xmas_cutouts(rng, W, H, pal):
    from .trends3 import _halftone_fill
    from .trends2 import _grid
    bg = rng.choice(["#EDE6DA", "#F3EEE3", "#FFFFFF", "#F6EFE8", "#EEF3F6", "#FBF1EE"])
    doc = Doc(W, H, bg)
    P = dict(SCHEMES["classic"])
    cols = list(rng.choice([["#C8102E", "#1F6B3A", "#D4A84B", "#2E5E8C", "#E07A5F"],
                            ["#B3202A", "#4F6F5A", "#BFA06A", "#2B2B2B", "#C8CED3"],
                            ["#D98E8E", "#8DAA91", "#C9A227", "#A7C4D9", "#E8B4B0"],
                            ["#4A0E1C", "#2F6F4F", "#E2B857", "#7FA88A", "#D98E8E"],
                            ["#1B3A6B", "#6C9BD2", "#C9A66B", "#C8102E", "#8FB8C9"]]))
    kinds = ["bauble", "star", "tree", "bell", "stocking", "gift", "bauble", "mitten", "heart"]
    n = rng.choice([6, 9])
    for i, ((cx, cy, t), k) in enumerate(zip(_grid(n, W, H), rng.sample(kinds, n))):
        s = t * 0.36
        col = cols[i % len(cols)]
        if k == "bauble":
            path = circle(cx, cy + s * 0.1, s * 0.82)
        elif k == "star":
            path = star(cx, cy, s, s * 0.45, 5)
        elif k == "tree":
            path = polygon([(cx, cy - s), (cx + s * 0.75, cy + s * 0.8), (cx - s * 0.75, cy + s * 0.8)])
        elif k == "bell":
            path = smooth_closed([(cx, cy - s * 0.9), (cx + s * 0.35, cy - s * 0.6), (cx + s * 0.45, cy + s * 0.1), (cx + s * 0.8, cy + s * 0.65),
                                  (cx - s * 0.8, cy + s * 0.65), (cx - s * 0.45, cy + s * 0.1), (cx - s * 0.35, cy - s * 0.6)], 0.4)
        elif k == "stocking":
            path = smooth_closed([(cx - s * 0.4, cy - s * 0.85), (cx + s * 0.25, cy - s * 0.85), (cx + s * 0.25, cy + s * 0.2), (cx + s * 0.7, cy + s * 0.45),
                                  (cx + s * 0.55, cy + s * 0.85), (cx - s * 0.1, cy + s * 0.75), (cx - s * 0.4, cy + s * 0.4)], 0.3)
        elif k == "gift":
            path = rect(cx - s * 0.7, cy - s * 0.55, s * 1.4, s * 1.35)
        elif k == "mitten":
            path = smooth_closed([(cx - s * 0.45, cy + s * 0.85), (cx - s * 0.5, cy - s * 0.2), (cx - s * 0.25, cy - s * 0.85), (cx + s * 0.3, cy - s * 0.85),
                                  (cx + s * 0.5, cy - s * 0.3), (cx + s * 0.5, cy + s * 0.85)], 0.4)
            thumb = smooth_closed([(cx - s * 0.45, cy + s * 0.1), (cx - s * 0.85, cy - s * 0.1), (cx - s * 0.75, cy - s * 0.4), (cx - s * 0.45, cy - s * 0.3)], 0.5)
            doc.add("Paper", Shape(thumb, fill="#FFFFFF", stroke="#FFFFFF", width=s * 0.22, join="round"))
            doc.add("Fill", Shape(thumb, fill=col))
        else:
            from .trends3 import _heart_pts
            path = smooth_closed(_heart_pts(cx, cy, s), 0.3)
        doc.add("Paper", Shape(path.translate(s * 0.04, s * 0.05), stroke=shade(bg, -0.15), width=s * 0.24, join="round"))
        doc.add("Paper", Shape(path, fill="#FFFFFF", stroke="#FFFFFF", width=s * 0.22, join="round"))
        doc.add("Fill", Shape(path, fill=col))
        x0, y0, x1, y1 = path.bbox()
        _halftone_fill(doc, path, x0, y0, x1, y1, shade(col, -0.3), s * 0.1, rng)
        if k == "bauble":
            doc.add("Fill", Shape(rect(cx - s * 0.2, cy - s * 0.85, s * 0.4, s * 0.18), fill="#D4A84B"))
        elif k == "gift":
            doc.add("Fill", Shape(rect(cx - s * 0.1, cy - s * 0.55, s * 0.2, s * 1.35), fill="#D4A84B"))
            doc.add("Fill", Shape(rect(cx - s * 0.7, cy - s * 0.05, s * 1.4, s * 0.2), fill="#D4A84B"))
    title = (f"Set of {n} Vintage Christmas Ornaments Cut Out of Paper with Halftone Texture, Retro Collage Stickers: Baubles, Stars, Trees, "
             "Bells and Stockings")
    return doc, _info("xmas_cutouts", "Vintage Christmas Paper Cut-Outs", ["christmas cut outs", "halftone", "collage stickers"],
                      ["cut out", "collage", "halftone", "vintage", "retro", "paper", "sticker", "ornament", "bauble", "star", "tree", "bell",
                       "stocking", "scrapbook", "mixed media", "set"], cols[:3], bg, title, [f"Set of {n} Christmas Paper Cut-Outs", "Christmas Halftone Stickers"],
                      f"A set of {n} vintage Christmas paper cut-outs with halftone texture.", kind="ornament")
