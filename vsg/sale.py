"""Sale banners, sticker badges, price tags and Black Friday / Cyber Monday posters,
lettered with the built-in vector alphabet. Flat colors only."""
import math

from .core import Doc, Shape, polygon, rect, rounded_rect, circle, star, smooth_closed, blob, shade, mix, luminance, contrast
from .params import S, cells, count, var, blocked, get
from .lettering import text

STYLES = {
    "banner": "Sale banner",
    "stickers": "Sale sticker badges",
    "tags": "Price tags",
    "blackfriday": "Black Friday poster",
    "cybermonday": "Cyber Monday poster",
}

HEAD = ["SALE", "BIG SALE", "MEGA SALE", "FLASH SALE", "HOT DEAL", "SUPER SALE", "SUMMER SALE", "WINTER SALE",
        "SPRING SALE", "END OF SEASON", "CLEARANCE", "SPECIAL OFFER", "LAST CHANCE", "WEEKEND SALE"]
SUB = ["UP TO {p}% OFF", "{p}% OFF", "SAVE {p}%", "GET {p}% OFF", "EVERYTHING {p}% OFF", "-{p}%"]
SHORT = ["SALE", "{p}% OFF", "-{p}%", "NEW", "HOT", "BEST PRICE", "DEAL", "TOP", "FREE", "LIMITED", "50% OFF", "BUY 1 GET 1"]
PCT = [10, 15, 20, 25, 30, 40, 50, 60, 70, 75, 80, 90]


def _info(style, subject, words, motifs, tags, colors, bg, kind="background"):
    return {"kind": kind, "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + [w.lower() for w in words][:4] + ["sale", "discount", "promotion", "shopping", "offer"],
            "colors": colors, "bg": bg, "size_class": "large_digital" if kind == "background" else "design_elements",
            "adobe_category": 3, "ss_categories": ["Business/Finance", "Signs/Symbols"]}


def _pair(rng, pal):
    """Background, main and accent colors with strong contrast for lettering."""
    cols = pal.colors + [pal.bg]
    bg = rng.choice(cols)
    main = max(cols + ["#FFFFFF", "#111111"], key=lambda c: contrast(c, bg))
    acc = max([c for c in cols if c != bg and c != main] or [main], key=lambda c: contrast(c, bg) * 0.6 + contrast(c, main) * 0.4)
    return bg, main, acc


def _add(doc, layer, shapes):
    for sh in shapes:
        doc.add(layer, sh)


def _lettering(doc, rng, s, cx, cy, h, maxw, col, shadow, stroke, slant, layer="Text"):
    if shadow:
        off = h * 0.06
        sh, w, hh = text(s, cx + off, cy + off, h, maxw, shadow, stroke, slant)
        _add(doc, layer + " shadow", sh)
    sh, w, hh = text(s, cx, cy, h, maxw, col, stroke, slant)
    _add(doc, layer, sh)
    return w, hh


def _burst(cx, cy, r, n=18, depth=0.12):
    return star(cx, cy, r, r * (1 - depth), n)


def _deco(doc, rng, W, H, cols, avoid):
    """Confetti, dots and squiggles away from the lettering block."""
    ax0, ay0, ax1, ay1 = avoid
    for _ in range(count(rng.randint(30, 60), 0, 400)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if ax0 < x < ax1 and ay0 < y < ay1:
            continue
        s = min(W, H) * rng.uniform(0.008, 0.02)
        col = rng.choice(cols)
        k = rng.random()
        if k < 0.4:
            doc.add("Confetti", Shape(circle(x, y, s * 0.6), fill=col))
        elif k < 0.75:
            a = rng.uniform(0, math.pi)
            doc.add("Confetti", Shape(polygon([(x - s * math.cos(a), y - s * math.sin(a)), (x + s * math.cos(a), y + s * math.sin(a))],
                                              closed=False), stroke=col, width=s * 0.5, cap="round"))
        else:
            doc.add("Confetti", Shape(star(x, y, s, s * 0.45, 5, rng.uniform(0, 1)), fill=col))


def banner(rng, W, H, pal):
    bg, main, acc = _pair(rng, pal)
    doc = Doc(W, H, bg)
    cs = get().copy_space
    cx, cy = {"left": (0.7, 0.5), "right": (0.3, 0.5), "top": (0.5, 0.64), "bottom": (0.5, 0.36)}.get(cs, (0.5, 0.5))
    cx, cy = cx * W, cy * H
    head = rng.choice(HEAD)
    p = rng.choice(PCT)
    sub = rng.choice(SUB).format(p=p)
    R = S(min(W, H) * rng.uniform(0.34, 0.42))
    shape = rng.choice(["burst", "blob", "circle", "none"])
    plate = acc
    tcol = max([main, bg, "#FFFFFF", "#111111"], key=lambda c: contrast(c, plate)) if shape != "none" else main
    if shape == "burst":
        doc.add("Badge", Shape(_burst(cx, cy, R * 1.1, rng.choice([16, 20, 24]), 0.1), fill=plate))
    elif shape == "blob":
        doc.add("Badge", Shape(blob(rng, cx, cy, R * 1.05, n=9, wobble=var(0.16)), fill=plate))
    elif shape == "circle":
        doc.add("Badge", Shape(circle(cx, cy, R * 1.05), fill=plate))
        doc.add("Badge", Shape(circle(cx, cy, R * 0.95), stroke=tcol, width=R * 0.012))
    maxw = R * (1.6 if shape != "none" else 2.6)
    slant = rng.choice([0, 0, 0.12])
    hh = R * 0.42
    shadow = shade(plate, -0.3) if shape != "none" else acc
    if head.endswith(" SALE") and rng.random() < 0.7:   # small first line, big SALE
        _lettering(doc, rng, head[:-5], cx, cy - hh * 1.2, hh * 0.5, maxw, tcol, None, 1.5, slant)
        _lettering(doc, rng, "SALE", cx, cy - hh * 0.15, hh * 1.1, maxw, tcol, shadow, 1.8, slant)
        sub_y = cy + hh * 0.95
    else:
        _lettering(doc, rng, head, cx, cy - hh * 0.35, hh, maxw, tcol, shadow, 1.8, slant)
        sub_y = cy + hh * 0.75
    _lettering(doc, rng, sub, cx, sub_y, hh * 0.38, maxw * 0.95, tcol, None, 1.3, slant)
    cols = [c for c in pal.colors if contrast(c, bg) > 1.3] or [main, acc]
    _deco(doc, rng, W, H, cols, (cx - R * 1.2, cy - R * 1.2, cx + R * 1.2, cy + R * 1.2))
    return doc, _info("banner", f"{head.title()} Banner", [head, sub], ["sale banner", "discount banner", "promo", "badge"],
                      ["retail", "store", "marketing", "advertising", "black friday", "price off", "special offer"], [main, acc], bg)


def _sticker(doc, rng, cx, cy, r, plate, ink, words):
    kind = rng.choice(["burst", "circle", "ribbon", "roundrect", "scallop"])
    if kind == "burst":
        doc.add("Stickers", Shape(_burst(cx, cy, r, rng.choice([14, 18, 24]), 0.14), fill=plate))
    elif kind == "scallop":
        doc.add("Stickers", Shape(_burst(cx, cy, r, 36, 0.05), fill=plate))
        doc.add("Stickers", Shape(circle(cx, cy, r * 0.84), stroke=ink, width=r * 0.025))
    elif kind == "circle":
        doc.add("Stickers", Shape(circle(cx, cy, r), fill=plate))
        doc.add("Stickers", Shape(circle(cx, cy, r * 0.86), stroke=ink, width=r * 0.025))
    elif kind == "roundrect":
        doc.add("Stickers", Shape(rounded_rect(cx - r, cy - r * 0.6, 2 * r, 1.2 * r, r * 0.25), fill=plate))
    else:
        w, h = r * 1.9, r * 0.75
        tail = r * 0.35
        doc.add("Stickers", Shape(polygon([(cx - w / 2 - tail, cy - h / 2 + h * 0.25), (cx - w / 2 + tail * 0.2, cy - h / 2 + h * 0.25),
                                           (cx - w / 2 + tail * 0.2, cy + h / 2 + h * 0.25), (cx - w / 2 - tail, cy + h / 2 + h * 0.25),
                                           (cx - w / 2 - tail * 0.55, cy + h * 0.25)]), fill=shade(plate, -0.3)))
        doc.add("Stickers", Shape(polygon([(cx + w / 2 + tail, cy - h / 2 + h * 0.25), (cx + w / 2 - tail * 0.2, cy - h / 2 + h * 0.25),
                                           (cx + w / 2 - tail * 0.2, cy + h / 2 + h * 0.25), (cx + w / 2 + tail, cy + h / 2 + h * 0.25),
                                           (cx + w / 2 + tail * 0.55, cy + h * 0.25)]), fill=shade(plate, -0.3)))
        doc.add("Stickers", Shape(rect(cx - w / 2, cy - h / 2, w, h), fill=plate))
    lines = words.split(" ", 1) if len(words) > 6 and " " in words else [words]
    if len(lines) == 1:
        _add(doc, "Text", text(lines[0], cx, cy, r * 0.42, r * 1.35, ink, 1.6)[0])
    else:
        _add(doc, "Text", text(lines[0], cx, cy - r * 0.2, r * 0.3, r * 1.3, ink, 1.5)[0])
        _add(doc, "Text", text(lines[1], cx, cy + r * 0.22, r * 0.3, r * 1.3, ink, 1.5)[0])


def stickers(rng, W, H, pal):
    if max(W, H) > 4800:     # design-element sets: Adobe allows at most 4800 px a side (4800 x 3600 = 17.3 MP)
        W, H = (4800, 3600) if W >= H else (3600, 4800)
    bg = pal.bg
    doc = Doc(W, H, bg)
    plates = [c for c in pal.colors if contrast(c, bg) > 1.4] or [shade(bg, -0.4)]
    n = rng.choice([4, 6, 9])
    cols = {4: 2, 6: 3, 9: 3}[n]
    rows = math.ceil(n / cols)
    m = min(W, H) * 0.06 * get().margin
    cw, ch = (W - 2 * m) / cols, (H - 2 * m) / rows
    r = min(cw, ch) * 0.4
    words = []
    for i in range(n):
        w = rng.choice(SHORT).format(p=rng.choice(PCT))
        words.append(w)
        plate = plates[i % len(plates)]
        ink = max(["#FFFFFF", "#111111", bg], key=lambda c: contrast(c, plate))
        _sticker(doc, rng, m + (i % cols + 0.5) * cw, m + (i // cols + 0.5) * ch, r, plate, ink, w)
    return doc, _info("stickers", "Sale Sticker Badges Set", words, ["sale stickers", "discount badges", "price labels", "promo tags"],
                      ["retail", "label set", "starburst", "shopping", "marketing", "best price"], plates[:3], bg, kind="ornament")


def _tag(doc, x, y, w, h, col, hole, ink, label, string_col):
    n = h * 0.35
    pts = [(x - w / 2 + n, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2 + n, y + h / 2), (x - w / 2, y)]
    doc.add("String", Shape(smooth_closed([(x - w / 2 + n * 0.9, y), (x - w / 2 - h * 0.3, y - h * 0.55),
                                           (x - w / 2 - h * 0.55, y - h * 0.35), (x - w / 2 - h * 0.25, y + h * 0.05)]),
                            stroke=string_col, width=h * 0.025))
    doc.add("Tags", Shape(polygon(pts), fill=col))
    doc.add("Tags", Shape(circle(x - w / 2 + n * 0.9, y, h * 0.08), fill=hole))
    _add(doc, "Text", text(label, x + n * 0.45, y, h * 0.42, w - n * 2.2, ink, 1.6)[0])


def tags(rng, W, H, pal):
    if max(W, H) > 4800:     # design-element sets: Adobe allows at most 4800 px a side (4800 x 3600 = 17.3 MP)
        W, H = (4800, 3600) if W >= H else (3600, 4800)
    bg = pal.bg
    doc = Doc(W, H, bg)
    plates = [c for c in pal.colors if contrast(c, bg) > 1.4] or [shade(bg, -0.4)]
    n = rng.choice([4, 6, 8])
    cols = 2
    rows = math.ceil(n / cols)
    m = min(W, H) * 0.07 * get().margin
    cw, ch = (W - 2 * m) / cols, (H - 2 * m) / rows
    w, h = cw * 0.72, min(ch * 0.62, cw * 0.32)
    labels = []
    for i in range(n):
        lab = rng.choice(["-{p}%", "{p}% OFF", "SALE", "SALE -{p}%", "NEW", "HOT"]).format(p=rng.choice(PCT))
        labels.append(lab)
        plate = plates[i % len(plates)]
        ink = max(["#FFFFFF", "#111111", bg], key=lambda c: contrast(c, plate))
        _tag(doc, m + (i % cols + 0.55) * cw, m + (i // cols + 0.5) * ch, w, h, plate, bg, ink, lab, shade(bg, -0.35))
    return doc, _info("tags", "Price Tags Set", labels, ["price tags", "sale labels", "discount tags", "shopping tags"],
                      ["retail", "store", "label", "coupon", "price", "shopping"], plates[:3], bg, kind="ornament")


def _poster(rng, W, H, pal, top, bottom, cyber):
    bg = "#0E0E10" if not cyber else shade(min(pal.colors + [pal.bg], key=luminance), -0.7)
    import colorsys
    from .core import hex_to_rgb

    def sat(c):
        r, g, b = hex_to_rgb(c)
        return colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[1]
    cols = [c for c in pal.colors + [pal.bg] if contrast(c, bg) > 3] or ["#F5A524", "#E5484D"]
    cols.sort(key=lambda c: -sat(c))
    if sat(cols[0]) < 0.35:      # a gray palette: bring in a classic sale color
        cols.insert(0, rng.choice(["#F5A524", "#E5484D", "#FFD60A", "#2FBF71", "#00C2FF", "#FF4FA3"]))
    acc, acc2 = cols[0], cols[1] if len(cols) > 1 else shade(cols[0], 0.3)
    doc = Doc(W, H, bg)
    cs = get().copy_space
    cx, cy = {"left": (0.7, 0.5), "right": (0.3, 0.5), "top": (0.5, 0.64), "bottom": (0.5, 0.36)}.get(cs, (0.5, 0.5))
    cx, cy = cx * W, cy * H
    blockw = (W if cs in ("none", "top", "bottom", "center") else W * 0.55) * 0.8
    lw = min(W, H) * 0.003
    if cyber:   # neon grid floor and circuit dots
        hz = H * 0.72
        for i in range(-12, 13):
            doc.add("Grid", Shape(polygon([(W / 2 + i * W * 0.012, hz), (W / 2 + i * W * 0.14, H * 1.02)], closed=False),
                                  stroke=mix(acc2, bg, 0.55), width=lw, cap="butt"))
        for j in range(1, 9):
            y = hz + (H - hz) * (j / 8) ** 2
            doc.add("Grid", Shape(polygon([(0, y), (W, y)], closed=False), stroke=mix(acc2, bg, 0.55), width=lw, cap="butt"))
    else:       # bold diagonal stripes and shapes
        for k in range(rng.randint(2, 4)):
            y = rng.uniform(0.1, 0.9) * H
            doc.add("Stripes", Shape(polygon([(-W * 0.1, y), (W * 1.1, y - H * 0.3), (W * 1.1, y - H * 0.3 + H * 0.05),
                                              (-W * 0.1, y + H * 0.05)]), fill=mix(acc if k % 2 else acc2, bg, 0.75)))
    hh = min(H * 0.17, blockw / max(4, len(top)) * 1.25)
    w1, _ = _lettering(doc, rng, top, cx, cy - hh * 0.75, hh, blockw, "#FFFFFF", acc if not cyber else acc2, 1.8, 0.0)
    plate_h = hh * 0.95
    pw = min(blockw * 0.75, w1 * 0.8)
    doc.add("Plate", Shape(rounded_rect(cx - pw / 2, cy + hh * 0.45, pw, plate_h, plate_h * (0.5 if cyber else 0.12)), fill=acc))
    ink = max(["#FFFFFF", "#111111"], key=lambda c: contrast(c, acc))
    _add(doc, "Plate text", text(bottom, cx, cy + hh * 0.45 + plate_h / 2, plate_h * 0.55, pw * 0.86, ink, 1.6)[0])
    p = rng.choice(PCT)
    _add(doc, "Plate text", text(f"UP TO {p}% OFF", cx, cy + hh * 0.45 + plate_h + hh * 0.5, hh * 0.28, blockw * 0.6, mix("#FFFFFF", acc2, 0.3), 1.2)[0])
    _deco(doc, rng, W, H, [acc, acc2, "#FFFFFF"], (cx - blockw * 0.55, cy - hh * 1.6, cx + blockw * 0.55, cy + hh * 2.2))
    return doc, acc, acc2, bg


def blackfriday(rng, W, H, pal):
    bottom = rng.choice(["SALE", "MEGA SALE", "BIG SALE", "SUPER SALE", "DEALS"])
    doc, a1, a2, bg = _poster(rng, W, H, pal, "BLACK FRIDAY", bottom, False)
    return doc, _info("blackfriday", "Black Friday Sale Banner", ["BLACK FRIDAY", bottom],
                      ["black friday", "sale poster", "discount banner", "november sale"],
                      ["holiday shopping", "promotion", "retail", "advertising", "big sale", "flyer"], [a1, a2], bg)


def cybermonday(rng, W, H, pal):
    bottom = rng.choice(["SALE", "DEALS", "MEGA SALE", "ONLINE SALE"])
    doc, a1, a2, bg = _poster(rng, W, H, pal, "CYBER MONDAY", bottom, True)
    return doc, _info("cybermonday", "Cyber Monday Sale Banner", ["CYBER MONDAY", bottom],
                      ["cyber monday", "online sale", "neon", "discount banner"],
                      ["online shopping", "ecommerce", "technology", "promotion", "retail", "web banner"], [a1, a2], bg)


GENERATORS = {"banner": banner, "stickers": stickers, "tags": tags, "blackfriday": blackfriday, "cybermonday": cybermonday}
