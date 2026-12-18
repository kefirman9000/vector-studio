"""Paper-cut holiday banners for the coming season (the best sellers on Adobe Stock right now): Chinese New Year 2027
(Year of the Goat), Valentine's Day (layered hearts, greeting or sale), International Women's Day (a layered number 8
with paper tulips) and Ramadan Kareem (crescent, lanterns, domes). Every piece is a flat shape with a soft offset
shadow under it, which gives the layered paper look without blur. Text never touches the decoration."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, star, mix, shade


def _pc(doc, layer, path, col, d, shadow=None):
    """One paper piece: a darker copy offset down-right, then the piece."""
    sh = shadow or shade(col, -0.38)
    doc.add(layer, Shape(path.translate(d * 0.5, d), fill=sh))
    doc.add(layer, Shape(path, fill=col))


def _heart_path(cx, cy, s, n=72):
    pts = []
    for i in range(n):
        t = math.tau * i / n
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 17, cy + y * s / 17 - s * 0.1))
    return polygon(pts)


def _text(doc, layer, s, cx, cy, cap, maxw, col, font):
    from . import fonts
    shapes, w, cap_used, _t = fonts.text(font, s, cx, cy, cap, maxw, col, keep_case=True)
    for g in shapes:
        doc.add(layer, g)
    return w, cap_used


def _cloud_band(x0, x1, y, h, bump, rng):
    """A scalloped band (round bumps on top) from x0 to x1, top near y, down to y + h."""
    pts = [(x0, y + h)]
    x = x0
    while x < x1:
        r = bump * rng.uniform(0.7, 1.2)
        for i in range(9):
            a = math.pi + math.pi * i / 8
            pts.append((x + r + math.cos(a) * r, y + math.sin(a) * r * 0.9))
        x += 2 * r
    pts.append((x1, y + h))
    return polygon(pts)


def _lantern(doc, x, top, length, s, body, gold, d):
    """A round Chinese lantern hanging from a string."""
    doc.add("Lanterns", Shape(polygon([(x, top), (x, top + length)], closed=False), stroke=gold, width=s * 0.03))
    cy = top + length + s * 0.6
    _pc(doc, "Lanterns", rounded_rect(x - s * 0.28, cy - s * 0.72, s * 0.56, s * 0.16, s * 0.04), gold, d)
    _pc(doc, "Lanterns", ellipse(x, cy, s * 0.72, s * 0.6), body, d)
    for f in (-0.5, 0, 0.5):
        doc.add("Lanterns", Shape(ellipse(x, cy, s * 0.72 * abs(f) if f else s * 0.02, s * 0.58), stroke=shade(body, -0.2), width=s * 0.025))
    _pc(doc, "Lanterns", rounded_rect(x - s * 0.28, cy + s * 0.56, s * 0.56, s * 0.16, s * 0.04), gold, d)
    for k in range(5):
        tx = x - s * 0.16 + k * s * 0.08
        doc.add("Lanterns", Shape(polygon([(tx, cy + s * 0.72), (tx, cy + s * 1.15)], closed=False), stroke=gold, width=s * 0.03))


def _firework(doc, x, y, r, col):
    for i in range(16):
        a = math.tau * i / 16
        doc.add("Fireworks", Shape(polygon([(x + math.cos(a) * r * 0.35, y + math.sin(a) * r * 0.35),
                                            (x + math.cos(a) * r, y + math.sin(a) * r)], closed=False), stroke=col, width=r * 0.05))
        doc.add("Fireworks", Shape(circle(x + math.cos(a) * r * 1.12, y + math.sin(a) * r * 1.12, r * 0.04), fill=col))


def lunar(rng, W, H, pal):
    year = 2027
    bg = rng.choice(["#9E1B22", "#8B0F1A", "#B3202A"])
    gold = rng.choice(["#F2C14E", "#E8B547", "#FFD166"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    d = m * 0.008
    # layered cloud bands rising from the bottom
    for k, f in enumerate((0.7, 0.78, 0.86, 0.93)):
        col = [shade(bg, 0.12), shade(bg, 0.22), gold, shade(bg, -0.1)][k]
        _pc(doc, "Clouds", _cloud_band(-m * 0.1, W + m * 0.1, H * f, H, m * rng.uniform(0.05, 0.08), rng), col, d)
    goat = rng.random() < 0.6
    tx = W * (0.36 if goat else 0.5)
    words = rng.choice(["Happy Chinese New Year", "Happy Lunar New Year", "Year of the Goat"])
    font = rng.choice(["abril", "montserrat_bold", "bebas"])
    tw, cap = _text(doc, "Words", str(year), tx, H * 0.4, m * 0.22, W * (0.42 if goat else 0.6), gold, font)
    w2, cap2 = _text(doc, "Words", words, tx, H * 0.4 + cap * 0.95, m * 0.06, W * (0.42 if goat else 0.6), "#FFF4E0",
                     rng.choice(["great_vibes", "dancing_script", "lobster"]))
    text_box = (tx - max(tw, w2) / 2 - m * 0.04, H * 0.4 - cap * 0.6, tx + max(tw, w2) / 2 + m * 0.04, H * 0.4 + cap * 0.95 + cap2)
    if goat:
        from .cards import _goat
        s = min(m * 0.006, (W - text_box[2] - m * 0.12) / 100)
        gx, gy = (text_box[2] + W) / 2 - 50 * s, H * 0.72 - 86 * s

        def pen(path, fill=None, stroke=None, width=0.0, **kw):
            if fill:
                doc.add("Goat", Shape(path.translate(d * 0.5, d), fill=shade(bg, -0.4)))
            doc.add("Goat", Shape(path, fill=fill, stroke=stroke, width=width))
        _goat(pen, gx, gy, s, "#FFF4E0", shade(bg, -0.3), gold, False, rng)
    # lanterns hang at the sides, clear of the words
    n = rng.choice([2, 3])
    for side in ((0,) if goat else (0, 1)):          # with the goat on the right, lanterns hang on the left only
        for i in range(n):
            x = W * (0.06 + 0.08 * i) if side == 0 else W * (0.94 - 0.08 * i)
            if text_box[0] - m * 0.1 < x < text_box[2] + m * 0.1:
                continue
            _lantern(doc, x, 0, H * rng.uniform(0.04, 0.2), m * rng.uniform(0.07, 0.1), "#E63946", gold, d)
    for _ in range(rng.randint(2, 4)):
        fx, fy = W * rng.uniform(0.3, 0.55 if goat else 0.72), H * rng.uniform(0.08, 0.18)
        if text_box[0] - m * 0.1 < fx < text_box[2] + m * 0.1 and fy + m * 0.08 > text_box[1]:
            continue
        _firework(doc, fx, fy, m * rng.uniform(0.04, 0.07), gold)
    title = (f"Chinese New Year {year} Paper Cut Banner for the Lunar Year of the Goat with Hanging Red Lanterns, Layered Clouds and Gold "
             "Numbers on Crimson Background")
    return doc, _info("pc_lunar", f"Chinese New Year {year} Paper Cut Banner", ["chinese new year", "year of the goat", "lanterns"],
                      ["chinese new year", "lunar new year", str(year), "year of the goat", "fire goat", "year of the fire goat", "goat", "ram", "sheep", "zodiac", "lantern",
                       "paper cut", "papercut", "red", "gold", "asian", "festival", "spring festival", "fireworks", "clouds", "greeting",
                       "banner", "card", "traditional", "holiday"], [bg, gold], bg, title,
                      [f"Chinese New Year {year} Banner", f"Year of the Goat {year}"],
                      f"Chinese New Year {year} paper cut banner with lanterns, layered clouds and gold typography.")


def valentine(rng, W, H, pal):
    sale = rng.random() < 0.4
    bg = rng.choice(["#F7C6D0", "#FADADD", "#C9184A", "#A4133C", "#FFE5EC"])
    dark_bg = bg in ("#C9184A", "#A4133C")
    doc = Doc(W, H, bg)
    m = min(W, H)
    d = m * 0.01
    cols = ["#FF4D6D", "#FF758F", "#FF8FA3", "#FFB3C1", "#FFCCD5", "#FFF0F3"] if not dark_bg else ["#FF8FA3", "#FF4D6D", "#C9184A", "#A4133C", "#800F2F", "#590D22"]
    hx = W * (0.68 if sale else 0.5)
    hy = H * 0.5
    size = m * (0.44 if sale else 0.46)
    for k in range(5):
        _pc(doc, "Hearts", _heart_path(hx, hy, size * (1 - 0.15 * k)), cols[k], d)
    ink = "#FFFFFF" if dark_bg else "#590D22"
    if sale:
        _text(doc, "Words", "Valentine's Day", W * 0.27, H * 0.3, m * 0.07, W * 0.4, ink, rng.choice(["great_vibes", "dancing_script"]))
        _text(doc, "Words", "SALE", W * 0.27, H * 0.47, m * 0.15, W * 0.4, ink, "bebas")
        pct = rng.choice([30, 40, 50, 70])
        _text(doc, "Words", f"UP TO {pct}% OFF", W * 0.27, H * 0.62, m * 0.06, W * 0.4, ink, "montserrat_bold")
        bx, by, bw, bh = W * 0.27 - m * 0.16, H * 0.72, m * 0.32, m * 0.08
        _pc(doc, "Words", rounded_rect(bx, by, bw, bh, bh / 2), ink, d * 0.6)
        _text(doc, "Words", "SHOP NOW", W * 0.27, by + bh / 2, bh * 0.38, bw * 0.8, bg if not dark_bg else "#A4133C", "montserrat_bold")
        avoid = (W * 0.27 - W * 0.2, H * 0.2, W * 0.27 + W * 0.2, H * 0.82)
    else:
        inner = size * (1 - 0.15 * 4)
        vf = rng.choice(["great_vibes", "dancing_script", "lobster"])
        _text(doc, "Words", "Happy", hx, hy - size * 0.2, size * 0.17, size * 0.8, ink, vf)
        _text(doc, "Words", "Valentine's Day", hx, hy + size * 0.05, size * 0.14, size * 1.05, ink, vf)
        avoid = (hx - size * 1.05, hy - size * 1.05, hx + size * 1.05, hy + size * 0.95)
    # floating small paper hearts
    tries = 0
    placed = 0
    while placed < rng.randint(8, 14) and tries < 200:
        tries += 1
        x, y = rng.uniform(m * 0.08, W - m * 0.08), rng.uniform(m * 0.08, H - m * 0.08)
        r = m * rng.uniform(0.025, 0.06)
        if avoid[0] - r < x < avoid[2] + r and avoid[1] - r < y < avoid[3] + r:
            continue
        if sale and hx - size * 1.05 - r < x < hx + size * 1.05 + r and hy - size * 1.05 - r < y < hy + size * 0.95 + r:
            continue
        hp = _heart_path(x, y, r)
        hp = hp.rotate(rng.uniform(-0.5, 0.5), x, y)
        _pc(doc, "Floating", hp, rng.choice(cols[:4]), d * 0.5)
        placed += 1
    if sale:
        title = (f"Valentine's Day Sale Horizontal Banner with {pct} Percent Discount Text, Shop Now Button and Layered Paper Cut Hearts")
    else:
        title = "Happy Valentine's Day Greeting Card with Layered Paper Cut Pink and Red Hearts, 14 February Love Background"
    return doc, _info("pc_valentine", "Valentine's Day Paper Cut " + ("Sale Banner" if sale else "Greeting"), ["valentine's day", "paper cut hearts", "love"],
                      ["valentine", "valentine's day", "14 february", "love", "heart", "hearts", "paper cut", "papercut", "layered", "romantic",
                       "pink", "red", "greeting card", "banner"] + (["sale", "discount", "shopping", "offer", "promo"] if sale else ["romance", "couple"]),
                      [bg] + cols[:2], bg, title, ["Valentine's Day Paper Cut " + ("Sale" if sale else "Card"), "Paper Cut Hearts"],
                      "Layered paper cut hearts for Valentine's Day" + (" with sale text and a shop now button." if sale else " with a greeting."))


def _tulip(doc, x, base, h, col, leaf, d):
    """A paper tulip: stem, a leaf and a three-petal cup."""
    doc.add("Flowers", Shape(polygon([(x, base), (x, base - h * 0.62)], closed=False), stroke=leaf, width=h * 0.035))
    _pc(doc, "Flowers", smooth_closed([(x, base - h * 0.05), (x - h * 0.22, base - h * 0.3), (x - h * 0.16, base - h * 0.55),
                                       (x - h * 0.03, base - h * 0.25)], 0.5), leaf, d * 0.6)
    cy = base - h * 0.75
    for dx, col_ in ((-0.1, shade(col, -0.1)), (0.1, shade(col, -0.1)), (0, col)):
        _pc(doc, "Flowers", smooth_closed([(x + dx * h - h * 0.1, cy + h * 0.14), (x + dx * h - h * 0.12, cy - h * 0.05),
                                           (x + dx * h, cy - h * 0.2), (x + dx * h + h * 0.12, cy - h * 0.05),
                                           (x + dx * h + h * 0.1, cy + h * 0.14)], 0.5), col_, d * 0.6)


def womens_day(rng, W, H, pal):
    bg = rng.choice(["#FDE2E4", "#FFE5EC", "#F8EDEB", "#FAD2E1"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    d = m * 0.01
    pinks = ["#FF4D6D", "#F08080", "#FF8FAB", "#E5989B", "#FB6F92"]
    main = rng.choice(pinks)
    # soft round petals in the background, kept pale
    for _ in range(rng.randint(10, 18)):
        doc.add("Petals", Shape(circle(rng.uniform(0, W), rng.uniform(0, H), m * rng.uniform(0.04, 0.12)), fill=mix(rng.choice(pinks), bg, 0.82)))
    from . import fonts
    ex = W * 0.24
    glyphs = fonts.text(rng.choice(["abril", "montserrat_bold", "fredoka"]), "8", ex, H * 0.48, m * 0.62, None, main, keep_case=True)[0]
    p8 = Path()
    for g in glyphs:
        p8.cmds += g.path.cmds
    for k, f in enumerate((0, 1)):
        doc.add("Eight", Shape(p8.translate(d * 0.6 * (3 - k), d * (3 - k)), fill=shade(main, -0.25 - 0.1 * k), evenodd=False))
    doc.add("Eight", Shape(p8, fill=main))
    x0, y0, x1, y1 = p8.bbox()
    leaf = rng.choice(["#6A994E", "#52796F", "#84A98C"])
    nt = rng.randint(3, 5)
    for i in range(nt):
        tx = x0 + (x1 - x0) * (i + 0.5) / nt
        _tulip(doc, tx, y1 + m * 0.03, m * rng.uniform(0.22, 0.32), rng.choice(pinks), leaf, d)
    ink = "#7A1F3D"
    left = x1 + m * 0.12                              # the words start clear of the 8 and its flowers
    tx = (left + W - m * 0.08) / 2
    tw_ = W - m * 0.08 - left
    w1, c1 = _text(doc, "Words", "March", tx, H * 0.34, m * 0.07, tw_, ink, "montserrat_bold")
    w2, c2 = _text(doc, "Words", rng.choice(["Happy Women's Day", "International Women's Day"]), tx, H * 0.5, m * 0.1, tw_, ink,
                   rng.choice(["great_vibes", "dancing_script", "lobster"]))
    _text(doc, "Words", rng.choice(["CELEBRATE EVERY WOMAN", "STRONG  BRAVE  BEAUTIFUL", "WITH LOVE AND RESPECT"]), tx, H * 0.64, m * 0.035,
          tw_ * 0.9, ink, "montserrat_bold")
    title = ("8 March Happy Women's Day Greeting Banner with a Layered Paper Cut Pink Number Eight and Paper Tulips on a Soft Pink "
             "Background, International Women's Day Card")
    return doc, _info("pc_womens_day", "8 March Women's Day Paper Cut Banner", ["women's day", "number eight", "tulips"],
                      ["8 march", "march 8", "women's day", "international women's day", "number eight", "tulip", "flowers", "spring", "pink",
                       "paper cut", "papercut", "feminine", "greeting", "card", "banner", "holiday", "celebration", "woman"],
                      [bg, main, leaf], bg, title, ["8 March Women's Day Banner", "Happy Women's Day"],
                      "International Women's Day banner with a layered paper cut number eight, paper tulips and greeting text.")


def _dome_skyline(rng, x0, x1, base, h):
    pts = [(x0, base + h)]
    x = x0
    while x < x1:
        kind = rng.random()
        if kind < 0.3:                       # minaret
            w = h * 0.08
            pts += [(x, base), (x, base - h * 0.8), (x + w * 0.5, base - h * 1.0), (x + w, base - h * 0.8), (x + w, base)]
            x += w
        elif kind < 0.7:                     # dome on a block
            w = h * rng.uniform(0.35, 0.5)
            pts += [(x, base), (x, base - h * 0.3)]
            for i in range(13):
                a = math.pi + math.pi * i / 12
                pts.append((x + w / 2 + math.cos(a) * w / 2, base - h * 0.3 + math.sin(a) * w * 0.6))
            pts += [(x + w / 2 + 0.001, base - h * 0.3 - w * 0.6 - h * 0.08), (x + w, base - h * 0.3), (x + w, base)]
            x += w
        else:                                # low block
            w = h * rng.uniform(0.2, 0.4)
            pts += [(x, base), (x, base - h * 0.22), (x + w, base - h * 0.22), (x + w, base)]
            x += w
    pts.append((x1, base + h))
    return polygon(pts)


def _fanous(doc, x, top, length, s, gold, glass, d):
    doc.add("Lanterns", Shape(polygon([(x, top), (x, top + length)], closed=False), stroke=gold, width=s * 0.03))
    y = top + length
    _pc(doc, "Lanterns", polygon([(x, y), (x + s * 0.3, y + s * 0.3), (x - s * 0.3, y + s * 0.3)]), gold, d)
    _pc(doc, "Lanterns", polygon([(x - s * 0.35, y + s * 0.3), (x + s * 0.35, y + s * 0.3), (x + s * 0.28, y + s * 1.1), (x - s * 0.28, y + s * 1.1)]), gold, d)
    doc.add("Lanterns", Shape(polygon([(x - s * 0.22, y + s * 0.42), (x + s * 0.22, y + s * 0.42), (x + s * 0.18, y + s * 1.0), (x - s * 0.18, y + s * 1.0)]), fill=glass))
    doc.add("Lanterns", Shape(polygon([(x, y + s * 0.42), (x, y + s * 1.0)], closed=False), stroke=gold, width=s * 0.04))
    _pc(doc, "Lanterns", polygon([(x - s * 0.3, y + s * 1.1), (x + s * 0.3, y + s * 1.1), (x, y + s * 1.4)]), gold, d)


def ramadan(rng, W, H, pal):
    bg = rng.choice(["#0B3C49", "#123C69", "#1B4332", "#2D1E4A"])
    gold = rng.choice(["#E9C46A", "#F2CC8F", "#D4A373"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    d = m * 0.008
    for _ in range(60):
        r = m * rng.uniform(0.002, 0.006)
        doc.add("Stars", Shape(circle(rng.uniform(0, W), rng.uniform(0, H * 0.6), r), fill=mix(gold, "#FFFFFF", 0.5)))
    for k, f in enumerate((0.8, 0.86, 0.92)):
        col = [shade(bg, 0.12), shade(bg, 0.25), shade(bg, -0.2)][k]
        _pc(doc, "Skyline", _dome_skyline(rng, -m * 0.05, W + m * 0.05, H * f, m * (0.2 - 0.04 * k)), col, d)
    # crescent: a disc minus an offset disc, as one even-odd paper piece
    cx, cy, r = W * 0.78, H * 0.28, m * 0.13
    cres = circle(cx, cy, r)
    cut = circle(cx + r * 0.42, cy - r * 0.18, r * 0.88)
    from .clipshape import clip
    import pyclipper as pc
    from .outline import _fill_polys, _to_path
    p = pc.Pyclipper()
    p.AddPaths(_fill_polys(cres, 1.0), pc.PT_SUBJECT, True)
    p.AddPaths(_fill_polys(cut, 1.0), pc.PT_CLIP, True)
    moon = _to_path(p.Execute(pc.CT_DIFFERENCE, pc.PFT_NONZERO, pc.PFT_NONZERO))
    _pc(doc, "Moon", moon, gold, d)
    doc.add("Moon", Shape(star(cx + r * 0.25, cy + r * 0.05, r * 0.22, r * 0.09, 5), fill=gold))
    for i, x in enumerate((W * 0.08, W * 0.16, W * 0.24)):
        _fanous(doc, x, 0, H * (0.06 + 0.08 * (i % 2)), m * 0.09, gold, mix(gold, bg, 0.55), d)
    words = rng.choice(["Ramadan Kareem", "Ramadan Mubarak", "Eid Mubarak"])
    w, cap = _text(doc, "Words", words, W * 0.5, H * 0.42, m * 0.13, W * 0.48, gold, rng.choice(["great_vibes", "dancing_script", "lobster"]))
    _text(doc, "Words", "WISHING YOU PEACE AND BLESSINGS", W * 0.5, H * 0.42 + cap * 0.95, m * 0.03, W * 0.45, mix(gold, "#FFFFFF", 0.4), "montserrat_bold")
    title = (f"{words} Greeting Banner in Paper Cut Style with Gold Crescent Moon, Hanging Lanterns and Layered Mosque Silhouette "
             "on a Starry Night Background")
    return doc, _info("pc_ramadan", f"{words} Paper Cut Banner", ["ramadan", "crescent moon", "lanterns"],
                      ["ramadan", "ramadan kareem", "eid", "eid mubarak", "islamic", "muslim", "crescent", "moon", "lantern", "mosque",
                       "paper cut", "papercut", "gold", "night", "stars", "greeting", "card", "banner", "holy month", "religious"],
                      [bg, gold], bg, title, [f"{words} Banner", "Ramadan Paper Cut"],
                      f"{words} paper cut banner with a gold crescent moon, lanterns and layered domes.")


def _info(style, subject, motifs, tags, colors, bg, title, short, desc):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs, "tags": tags + ["vector", "illustration", "holiday"],
            "colors": colors, "bg": bg, "size_class": "large_digital", "title_parts": (title, short, desc),
            "must": [tags[0], "paper cut"], "generic_key": "background"}


STYLES = {"pc_lunar": "Chinese New Year 2027 (paper cut)", "pc_valentine": "Valentine's Day hearts (paper cut)",
          "pc_womens_day": "8 March Women's Day (paper cut)", "pc_ramadan": "Ramadan Kareem (paper cut)"}
GENERATORS = {"pc_lunar": lunar, "pc_valentine": valentine, "pc_womens_day": womens_day, "pc_ramadan": ramadan}
