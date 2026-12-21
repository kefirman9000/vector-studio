"""Sale banners, sticker badges, price tags and Black Friday / Cyber Monday posters,
lettered with the built-in vector alphabet. Flat colors only."""
import math

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, ellipse, star, smooth_closed, blob, shade, mix, luminance, contrast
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


SCHEMES = [("#FFD60A", "#111111", "#E5484D"), ("#E5484D", "#FFFFFF", "#FFD60A"), ("#2B2BD9", "#FFFFFF", "#FF4FA3"),
           ("#111111", "#FFD60A", "#E5484D"), ("#FF6B35", "#FFFFFF", "#1D3557"), ("#00B39A", "#FFFFFF", "#FFD166"),
           ("#FDE2E4", "#9D174D", "#F472B6"), ("#1D3557", "#FFFFFF", "#F4A261"), ("#7C3AED", "#FFFFFF", "#FACC15"),
           ("#F1F5F9", "#0F172A", "#EF4444"), ("#FFF1E6", "#C2410C", "#0F766E")]


def _extruded(doc, s, cx, cy, h, maxw, col, side, depth, ang=0.8, stroke=1.8, slant=0.0):
    """Block lettering with a solid 3D side: the word drawn many times stepping back, then the face."""
    n = 14
    for k in range(n, 0, -1):
        d = depth * k / n
        _add(doc, "Text 3D", text(s, cx + math.cos(ang) * d, cy + math.sin(ang) * d, h, maxw, side, stroke, slant)[0])
    sh, w, hh = text(s, cx, cy, h, maxw, col, stroke, slant)
    _add(doc, "Text", sh)
    return w, hh


def _ribbon(doc, cx, cy, w, h, col, tilt=0.0):
    """A banner ribbon with folded, notched ends, tilted by tilt radians."""
    dk = shade(col, -0.35)
    tail = h * 0.9
    parts = []
    for side in (-1, 1):
        x0 = cx + side * (w / 2 - h * 0.15)
        x1 = cx + side * (w / 2 + tail)
        parts.append((polygon([(x0, cy - h * 0.25), (x1, cy - h * 0.25), (x1 - side * h * 0.4, cy + h * 0.35), (x1, cy + h * 0.95),
                               (x0, cy + h * 0.95)]), shade(col, -0.2)))
        parts.append((polygon([(cx + side * w / 2, cy + h / 2), (x0, cy + h * 0.95), (x0, cy + h / 2)]), dk))
    parts.append((rect(cx - w / 2, cy - h / 2, w, h), col))
    for p_, c in parts:
        doc.add("Ribbon", Shape(p_.rotate(tilt, cx, cy), fill=c))


def _geo_deco(doc, rng, W, H, cols, avoid):
    """Bold geometric pieces round the edges: circles, rings, half discs, zigzags, dot grids and plus signs."""
    ax0, ay0, ax1, ay1 = avoid
    s = min(W, H)
    placed = 0
    for _ in range(200):
        if placed >= rng.randint(10, 16):
            break
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = s * rng.uniform(0.025, 0.07)
        if ax0 - r < x < ax1 + r and ay0 - r < y < ay1 + r:
            continue
        c = rng.choice(cols)
        k = rng.randrange(6)
        if k == 0:
            doc.add("Shapes", Shape(circle(x, y, r), fill=c))
        elif k == 1:
            doc.add("Shapes", Shape(circle(x, y, r), stroke=c, width=r * 0.25))
        elif k == 2:
            a = rng.choice([0, math.pi / 2, math.pi, -math.pi / 2])
            pts = [(x + math.cos(a + t * math.pi / 16) * r, y + math.sin(a + t * math.pi / 16) * r) for t in range(17)]
            doc.add("Shapes", Shape(polygon(pts), fill=c))
        elif k == 3:
            pts = [(x - r * 1.5 + i * r * 0.5, y + (r * 0.3 if i % 2 else -r * 0.3)) for i in range(7)]
            doc.add("Shapes", Shape(polygon(pts, closed=False), stroke=c, width=r * 0.2, join="miter", cap="butt"))
        elif k == 4:
            for i in range(4):
                for j in range(4):
                    doc.add("Shapes", Shape(circle(x + i * r * 0.45, y + j * r * 0.45, r * 0.08), fill=c))
        else:
            doc.add("Shapes", Shape(rect(x - r * 0.6, y - r * 0.15, r * 1.2, r * 0.3), fill=c))
            doc.add("Shapes", Shape(rect(x - r * 0.15, y - r * 0.6, r * 0.3, r * 1.2), fill=c))
        placed += 1


def banner(rng, W, H, pal):
    if rng.random() < 0.3 and pal.colors:
        bg, main, acc = _pair(rng, pal)
    else:
        bg, main, acc = rng.choice(SCHEMES)
    doc = Doc(W, H, bg)
    cs = get().copy_space
    cx, cy = {"left": (0.7, 0.5), "right": (0.3, 0.5), "top": (0.5, 0.64), "bottom": (0.5, 0.36)}.get(cs, (0.5, 0.5))
    cx, cy = cx * W, cy * H
    s = min(W, H)
    head = rng.choice(HEAD)
    p = rng.choice(PCT)
    sub = rng.choice(SUB).format(p=p)
    word = "SALE" if head.endswith("SALE") else head
    first = head[:-5] if head.endswith(" SALE") else ""
    layout = rng.choice(["block3d", "ribbon", "panel", "burst"])
    side = shade(acc, -0.25) if contrast(acc, bg) > 1.5 else shade(bg, -0.45)
    maxw = (W if cs in ("none", "top", "bottom", "center") else W * 0.55) * 0.82
    slant = rng.choice([0, 0, 0.1])
    if layout == "block3d":
        hh = s * 0.3
        if first:
            _lettering(doc, rng, first, cx, cy - hh * 0.95, hh * 0.3, maxw, main, None, 1.5, slant)
        _extruded(doc, word, cx, cy - hh * 0.05, hh if word == "SALE" else hh * 0.6, maxw, main, side, hh * 0.09, slant=slant)
        _ribbon(doc, cx, cy + hh * 0.9, min(maxw * 0.7, s * 0.9), hh * 0.32, acc, rng.uniform(-0.05, 0.05))
        ink = max(["#FFFFFF", "#111111", main], key=lambda c: contrast(c, acc))
        _lettering(doc, rng, sub, cx, cy + hh * 0.9, hh * 0.17, min(maxw * 0.65, s * 0.82), ink, None, 1.4, 0, layer="Ribbon text")
        box = (cx - maxw / 2, cy - hh * 1.3, cx + maxw / 2, cy + hh * 1.3)
    elif layout == "ribbon":
        tilt = rng.uniform(-0.12, 0.12)
        rw, rh = min(maxw * 0.9, s * 1.4), s * 0.26
        _ribbon(doc, cx, cy, rw, rh, acc, tilt)
        ink = max(["#FFFFFF", "#111111", main], key=lambda c: contrast(c, acc))
        sh, w_, h_ = text(head, cx, cy, rh * 0.55, rw * 0.85, ink, 1.8, slant)
        _add(doc, "Text", [Shape(x.path.rotate(tilt, cx, cy), x.fill, x.stroke, x.width, x.cap, x.join, x.evenodd) for x in sh])
        _lettering(doc, rng, sub, cx, cy + rh * 1.35, rh * 0.32, rw * 0.8, main, None, 1.5, 0)
        _lettering(doc, rng, rng.choice(["LIMITED TIME ONLY", "SHOP NOW", "THIS WEEK ONLY", "WHILE STOCKS LAST"]), cx, cy - rh * 1.1,
                   rh * 0.2, rw * 0.7, main, None, 1.3, 0)
        box = (cx - rw / 2 - rh, cy - rh * 1.5, cx + rw / 2 + rh, cy + rh * 1.8)
    elif layout == "panel":
        pw, ph = min(maxw, s * 1.25), s * 0.66
        off = s * 0.02
        doc.add("Panel", Shape(rounded_rect(cx - pw / 2 + off, cy - ph / 2 + off, pw, ph, s * 0.03), fill=side))
        doc.add("Panel", Shape(rounded_rect(cx - pw / 2, cy - ph / 2, pw, ph, s * 0.03), fill=acc))
        doc.add("Panel", Shape(rounded_rect(cx - pw / 2 + s * 0.02, cy - ph / 2 + s * 0.02, pw - s * 0.04, ph - s * 0.04, s * 0.02),
                               stroke=max(["#FFFFFF", "#111111"], key=lambda c: contrast(c, acc)), width=s * 0.004))
        ink = max(["#FFFFFF", "#111111", main], key=lambda c: contrast(c, acc))
        _lettering(doc, rng, head, cx, cy - ph * 0.16, ph * 0.26, pw * 0.82, ink, shade(acc, -0.3), 1.8, slant)
        _lettering(doc, rng, sub, cx, cy + ph * 0.2, ph * 0.12, pw * 0.75, ink, None, 1.4, 0)
        box = (cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2)
    else:                                                         # headline beside a big percent burst
        R = s * 0.22
        bx = cx + min(maxw * 0.32, s * 0.55)
        tx = cx - min(maxw * 0.18, s * 0.3)
        doc.add("Badge", Shape(_burst(bx + R * 0.06, cy + R * 0.08, R, 22, 0.12), fill=side))
        doc.add("Badge", Shape(_burst(bx, cy, R, 22, 0.12), fill=acc))
        ink = max(["#FFFFFF", "#111111", main], key=lambda c: contrast(c, acc))
        _lettering(doc, rng, f"{p}%", bx, cy - R * 0.12, R * 0.5, R * 1.4, ink, None, 1.8, 0)
        _lettering(doc, rng, "OFF", bx, cy + R * 0.42, R * 0.24, R * 1.0, ink, None, 1.5, 0)
        if first:
            _lettering(doc, rng, first, tx, cy - s * 0.17, s * 0.07, maxw * 0.5, main, None, 1.5, slant)
        _extruded(doc, word, tx, cy + s * 0.02, s * 0.2 if word == "SALE" else s * 0.11, maxw * 0.55, main, side, s * 0.018, slant=slant)
        box = (tx - maxw * 0.3, cy - s * 0.3, bx + R * 1.1, cy + s * 0.3)
    cols = [c for c in [acc, main, side] + pal.colors if contrast(c, bg) > 1.3][:4] or [main, acc]
    _geo_deco(doc, rng, W, H, cols, box)
    return doc, _info("banner", f"{head.title()} Banner", [head, sub], ["sale banner", "discount banner", "promo", "badge"],
                      ["retail", "store", "marketing", "advertising", "black friday", "price off", "special offer"], [main, acc], bg)


def _sticker(doc, rng, cx, cy, r, plate, ink, words):
    kind = rng.choice(["burst", "circle", "ribbon", "roundrect", "scallop"])
    outline = {"burst": _burst(cx, cy, r * 1.1, 20, 0.08), "scallop": _burst(cx, cy, r * 1.08, 36, 0.05), "circle": circle(cx, cy, r * 1.08),
               "roundrect": rounded_rect(cx - r * 1.08, cy - r * 0.68, 2.16 * r, 1.36 * r, r * 0.3),
               "ribbon": rounded_rect(cx - r * 1.35, cy - r * 0.5, 2.7 * r, r * 1.15, r * 0.2)}[kind]
    doc.add("Sticker shadow", Shape(outline.translate(r * 0.05, r * 0.07), fill=shade(plate, -0.6)))
    doc.add("Sticker border", Shape(outline, fill="#FFFFFF"))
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


def _tag(doc, x, y, w, h, col, hole, ink, label, string_col, tilt=0.0):
    n = h * 0.38
    rr = h * 0.12
    body = Path().M(x - w / 2 + n, y - h / 2).L(x + w / 2 - rr, y - h / 2).C(x + w / 2, y - h / 2, x + w / 2, y - h / 2, x + w / 2, y - h / 2 + rr)
    body.L(x + w / 2, y + h / 2 - rr).C(x + w / 2, y + h / 2, x + w / 2, y + h / 2, x + w / 2 - rr, y + h / 2).L(x - w / 2 + n, y + h / 2)
    body.L(x - w / 2 + h * 0.04, y + h * 0.08).C(x - w / 2 - h * 0.02, y, x - w / 2 - h * 0.02, y, x - w / 2 + h * 0.04, y - h * 0.08).Z()
    hx = x - w / 2 + n * 0.85
    out = []
    out.append(("String", Shape(Path().M(hx, y).C(hx - h * 0.4, y - h * 0.9, hx - h * 1.2, y - h * 0.4, hx - h * 1.5, y - h * 1.0),
                                stroke=string_col, width=h * 0.03)))
    out.append(("Tag shadow", Shape(body.translate(h * 0.04, h * 0.06), fill=shade(hole, -0.18))))
    out.append(("Tags", Shape(body, fill=col)))
    inner = Path().M(x - w / 2 + n * 1.05, y - h / 2 + h * 0.1).L(x + w / 2 - h * 0.1, y - h / 2 + h * 0.1).L(x + w / 2 - h * 0.1, y + h / 2 - h * 0.1)
    inner.L(x - w / 2 + n * 1.05, y + h / 2 - h * 0.1).L(x - w / 2 + n * 0.4, y).Z()
    out.append(("Tags", Shape(inner, stroke=mix(col, ink, 0.45), width=h * 0.018)))
    out.append(("Tags", Shape(circle(hx, y, h * 0.11), fill=mix(col, "#FFFFFF", 0.55))))
    out.append(("Tags", Shape(circle(hx, y, h * 0.065), fill=hole)))
    for sh in text(label, x + n * 0.45, y, h * 0.4, w - n * 2.4, ink, 1.6)[0]:
        out.append(("Text", sh))
    out.append(("String", Shape(Path().M(hx, y).C(hx - h * 0.1, y - h * 0.05, hx - h * 0.2, y + h * 0.05, hx - h * 0.28, y), stroke=string_col, width=h * 0.03)))
    for layer, sh in out:
        doc.add(layer, Shape(sh.path.rotate(tilt, x, y), sh.fill, sh.stroke, sh.width, sh.cap, sh.join, sh.evenodd))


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
        _tag(doc, m + (i % cols + 0.58) * cw, m + (i // cols + 0.55) * ch, w, h, plate, bg, ink, lab, shade(bg, -0.35),
             rng.uniform(-0.12, 0.12))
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


def _ftext(key, s_, cx, cy, cap, maxw, col):
    from . import fonts as _F
    return _F.text(key, s_, cx, cy, cap, maxw, col, keep_case=True)[:2]


def _bag(doc, x, base, w, h, col, handle, layer="Bags"):
    """A shopping bag standing on base: front, darker side panel, rope handles."""
    sd = w * 0.22
    doc.add(layer, Shape(polygon([(x + w / 2, base), (x + w / 2 + sd, base - sd * 0.5), (x + w / 2 + sd, base - h - sd * 0.5), (x + w / 2, base - h)]),
                         fill=shade(col, -0.3)))
    doc.add(layer, Shape(polygon([(x - w / 2, base - h), (x + w / 2, base - h), (x + w / 2 + sd, base - h - sd * 0.5), (x - w / 2 + sd, base - h - sd * 0.5)]),
                         fill=shade(col, -0.45)))
    doc.add(layer, Shape(rect(x - w / 2, base - h, w, h), fill=col))
    for hx in (x - w * 0.18, x + w * 0.18):
        doc.add(layer, Shape(circle(hx, base - h * 0.88, w * 0.025), fill=shade(col, -0.5)))
    doc.add(layer, Shape(Path().M(x - w * 0.18, base - h * 0.88).C(x - w * 0.18, base - h * 1.35, x + w * 0.18, base - h * 1.35, x + w * 0.18, base - h * 0.88),
                         stroke=handle, width=w * 0.035))


def _gift(doc, x, base, sz, col, rib, layer="Gifts"):
    sd = sz * 0.25
    doc.add(layer, Shape(polygon([(x + sz / 2, base), (x + sz / 2 + sd, base - sd * 0.5), (x + sz / 2 + sd, base - sz - sd * 0.5), (x + sz / 2, base - sz)]),
                         fill=shade(col, -0.3)))
    doc.add(layer, Shape(polygon([(x - sz / 2, base - sz), (x + sz / 2, base - sz), (x + sz / 2 + sd, base - sz - sd * 0.5), (x - sz / 2 + sd, base - sz - sd * 0.5)]),
                         fill=shade(col, 0.12)))
    doc.add(layer, Shape(rect(x - sz / 2, base - sz, sz, sz), fill=col))
    doc.add(layer, Shape(rect(x - sz * 0.07, base - sz, sz * 0.14, sz), fill=rib))
    doc.add(layer, Shape(polygon([(x - sz * 0.07 + sd * 0.5, base - sz - sd * 0.25), (x + sz * 0.07 + sd * 0.5, base - sz - sd * 0.25),
                                  (x + sz * 0.07, base - sz), (x - sz * 0.07, base - sz)]), fill=shade(rib, 0.15)))
    bx, by = x + sd * 0.4, base - sz - sd * 0.25
    for sx in (-1, 1):
        doc.add(layer, Shape(ellipse(bx + sx * sz * 0.16, by - sz * 0.08, sz * 0.18, sz * 0.09, sx * 0.5), fill=rib))
    doc.add(layer, Shape(circle(bx, by - sz * 0.04, sz * 0.05), fill=shade(rib, -0.2)))


def _serpentine(doc, rng, W, H, cols, avoid, n=30):
    s = min(W, H)
    ax0, ay0, ax1, ay1 = avoid
    for _ in range(n):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if ax0 < x < ax1 and ay0 < y < ay1:
            continue
        L, a = s * rng.uniform(0.04, 0.09), rng.uniform(0, math.tau)
        pts = [(x + math.cos(a) * L * t + math.sin(t * 9) * s * 0.008 * math.cos(a + 1.57), y + math.sin(a) * L * t + math.sin(t * 9) * s * 0.008 * math.sin(a + 1.57))
               for t in [i / 12 for i in range(13)]]
        from .core import smooth_open
        doc.add("Confetti", Shape(smooth_open(pts), stroke=rng.choice(cols), width=s * 0.004))


def blackfriday(rng, W, H, pal):
    s = min(W, H)
    layout = rng.choice(["bags", "stacked", "tag"])
    gold = rng.choice(["#E8B931", "#D4AF37", "#F2C14E"])
    acc = rng.choice(["#E5484D", "#FFD60A", "#FF4FA3", gold, "#FFFFFF"])
    bottom = rng.choice(["SALE", "MEGA SALE", "BIG SALE", "SUPER SALE", "DEALS"])
    p = rng.choice(PCT[4:])
    if layout == "tag":
        bg = rng.choice(["#FFD60A", "#E5484D", "#F2C14E", "#FF4FA3"])
        doc = Doc(W, H, bg)
        cx, cy = W * 0.5, H * 0.53
        tw, th = min(W * 0.62, s * 1.15), s * 0.6
        body = Path().M(cx - tw / 2 + th * 0.35, cy - th / 2).L(cx + tw / 2, cy - th / 2).L(cx + tw / 2, cy + th / 2).L(cx - tw / 2 + th * 0.35, cy + th / 2)
        body.L(cx - tw / 2, cy).Z()
        tilt = rng.uniform(-0.12, -0.04)
        hx, hy = cx - tw / 2 + th * 0.3, cy
        items = [("Tag shadow", Shape(body.translate(s * 0.02, s * 0.03), fill=shade(bg, -0.3))), ("Tag", Shape(body, fill="#111111")),
                 ("Tag", Shape(body.scale(0.94, cx, cy), stroke=gold, width=s * 0.005)), ("Tag", Shape(circle(hx, hy, s * 0.03), fill=bg))]
        for sh in _ftext("montserrat_bold", "BLACK FRIDAY", cx + th * 0.15, cy - th * 0.12, th * 0.2, tw * 0.75, "#FFFFFF")[0]:
            items.append(("Tag text", sh))
        for sh in _ftext("montserrat_bold", f"{bottom}  UP TO {p}% OFF", cx + th * 0.15, cy + th * 0.17, th * 0.08, tw * 0.7, gold)[0]:
            items.append(("Tag text", sh))
        doc.add("String", Shape(Path().M(hx, hy).C(hx - s * 0.1, hy - s * 0.25, hx - s * 0.05, hy - s * 0.4, hx - s * 0.15, -s * 0.02), stroke="#111111",
                                width=s * 0.005))
        for layer, sh in items:
            doc.add(layer, Shape(sh.path.rotate(tilt, hx, hy), sh.fill, sh.stroke, sh.width, sh.cap, sh.join, sh.evenodd))
        _serpentine(doc, rng, W, H, ["#111111", "#FFFFFF", gold], (cx - tw * 0.6, cy - th * 0.7, cx + tw * 0.6, cy + th * 0.7))
        a1, a2 = "#111111", gold
    else:
        bg = rng.choice(["#0B0B0D", "#111114", "#141016"])
        doc = Doc(W, H, bg)
        for k in range(30, 0, -1):                          # a soft spotlight
            doc.add("Light", Shape(ellipse(W / 2, H * 0.45, W * 0.022 * k, H * 0.03 * k), fill=mix(bg, "#2A2A30", 1 - k / 30)))
        if layout == "bags":
            cx, cy = W / 2, H * 0.36
            shapes, w1 = _ftext("montserrat_bold", "BLACK FRIDAY", cx, cy, s * 0.17, W * 0.82, "#FFFFFF")
            for sh in shapes:
                doc.add("Title shadow", Shape(sh.path.translate(s * 0.008, s * 0.008), fill=gold, evenodd=sh.evenodd))
            for sh in shapes:
                doc.add("Title", sh)
            base = H * 0.92
            items = [("bag", W * 0.2, s * 0.22, s * 0.3, gold), ("gift", W * 0.33, s * 0.18, 0, "#E5484D"), ("bag", W * 0.67, s * 0.2, s * 0.28, "#1F1F24"),
                     ("gift", W * 0.8, s * 0.16, 0, gold), ("bag", W * 0.5, s * 0.25, s * 0.32, acc if acc != "#FFFFFF" else "#E5484D")]
            for kind, x, w_, h_, col in sorted(items, key=lambda t: t[2]):
                if kind == "bag":
                    _bag(doc, x, base, w_, h_, col, gold if col != gold else "#111111")
                else:
                    _gift(doc, x, base, w_, col, gold if col != gold else "#111111")
            plate_w, plate_h = s * 0.62, s * 0.11
            doc.add("Plate", Shape(rounded_rect(cx - plate_w / 2, cy + s * 0.14, plate_w, plate_h, plate_h / 2), fill=gold))
            for sh in _ftext("montserrat_bold", f"{bottom} UP TO {p}% OFF", cx, cy + s * 0.14 + plate_h / 2, plate_h * 0.42, plate_w * 0.85, "#111111")[0]:
                doc.add("Plate text", sh)
            box = (cx - w1 / 2, cy - s * 0.15, cx + w1 / 2, cy + s * 0.27)
        else:                                               # stacked: huge words, one outlined, a burst and hazard tape
            cx = W * 0.42
            shapes, w1 = _ftext("montserrat_bold", "BLACK", cx, H * 0.36, s * 0.28, W * 0.62, "#FFFFFF")
            for sh in shapes:
                doc.add("Title", sh)
            shapes2, w2 = _ftext("montserrat_bold", "FRIDAY", cx, H * 0.66, s * 0.28, W * 0.62, gold)
            for sh in shapes2:
                doc.add("Title", Shape(sh.path, stroke=gold, width=s * 0.006, evenodd=sh.evenodd))
            R = s * 0.17
            bx, by = min(W - R * 1.1, cx + max(w1, w2) / 2 + R * 1.15), H * 0.2
            doc.add("Burst", Shape(_burst(bx, by, R, 24, 0.12), fill=acc if acc != "#FFFFFF" else "#E5484D"))
            ink = max(["#FFFFFF", "#111111"], key=lambda c: contrast(c, acc if acc != "#FFFFFF" else "#E5484D"))
            for sh in _ftext("montserrat_bold", f"{p}%", bx, by - R * 0.1, R * 0.45, R * 1.4, ink)[0]:
                doc.add("Burst text", sh)
            for sh in _ftext("montserrat_bold", "OFF", bx, by + R * 0.4, R * 0.22, R, ink)[0]:
                doc.add("Burst text", sh)
            tape_y = H * 0.88
            tape = polygon([(-W * 0.05, tape_y + s * 0.02), (W * 1.05, tape_y - s * 0.06), (W * 1.05, tape_y + s * 0.04), (-W * 0.05, tape_y + s * 0.12)])
            doc.add("Tape", Shape(tape, fill=gold))
            nrep = max(4, int(W / (s * 0.06 * (len(bottom) + 2) * 0.75)))
            for k in range(nrep + 1):
                x = W * (k / nrep)
                for sh in _ftext("montserrat_bold", bottom, x, tape_y + s * 0.03 - x / W * s * 0.08, s * 0.05, W / nrep * 0.8, "#111111")[0]:
                    doc.add("Tape text", Shape(sh.path.rotate(-math.atan(s * 0.08 / W), x, tape_y), sh.fill, evenodd=sh.evenodd))
            box = (cx - w1 / 2, H * 0.15, bx + R, H * 0.8)
        _serpentine(doc, rng, W, H, [gold, "#FFFFFF", acc], box, 24)
        a1, a2 = gold, acc
    return doc, _info("blackfriday", "Black Friday Sale Banner", ["BLACK FRIDAY", bottom],
                      ["black friday", "sale poster", "discount banner", "november sale", "shopping bags", "gift boxes"],
                      ["holiday shopping", "promotion", "retail", "advertising", "big sale", "flyer"], [a1, a2], bg)


def _neon_text(doc, key, s_, cx, cy, cap, maxw, col, bg, layer="Neon"):
    shapes, w = _ftext(key, s_, cx, cy, cap, maxw, col)
    for k, (wd, a) in enumerate(((cap * 0.16, 0.12), (cap * 0.09, 0.25), (cap * 0.045, 0.5))):
        for sh in shapes:
            doc.add(f"{layer} glow {k}", Shape(sh.path, stroke=mix(bg, col, a), width=wd, evenodd=sh.evenodd))
    for sh in shapes:
        doc.add(layer, Shape(sh.path, fill=mix(col, "#FFFFFF", 0.55), stroke=col, width=cap * 0.02, evenodd=sh.evenodd))
    return w


def cybermonday(rng, W, H, pal):
    s = min(W, H)
    c1, c2 = rng.choice([("#FF2E93", "#00E5FF"), ("#B14CFF", "#00F0A8"), ("#00C2FF", "#FFD60A"), ("#FF4D4D", "#4DA6FF"), ("#7C4DFF", "#FF9100")])
    bg = rng.choice(["#0B0820", "#070B1E", "#100620", "#06131F"])
    doc = Doc(W, H, bg)
    for k in range(30, 0, -1):
        doc.add("Glow", Shape(ellipse(W / 2, H * 0.4, W * 0.025 * k, H * 0.028 * k), fill=mix(bg, mix(c1, c2, 0.5), 0.18 * (1 - k / 30) ** 2)))
    hz = H * 0.78                                            # neon grid floor
    for i in range(-14, 15):
        doc.add("Grid", Shape(polygon([(W / 2 + i * W * 0.01, hz), (W / 2 + i * W * 0.14, H * 1.02)], closed=False), stroke=mix(c2, bg, 0.6),
                              width=s * 0.0025))
    for j in range(1, 10):
        y = hz + (H - hz) * (j / 9) ** 2
        doc.add("Grid", Shape(polygon([(0, y), (W, y)], closed=False), stroke=mix(c2, bg, 0.6), width=s * 0.0025))
    layout = rng.choice(["laptop", "neon", "phone"])
    bottom = rng.choice(["SALE", "DEALS", "MEGA SALE", "ONLINE SALE"])
    p = rng.choice(PCT[4:])
    key = rng.choice(["montserrat_bold", "bebas", "shrikhand"])
    if layout == "neon":
        _neon_text(doc, key, "CYBER", W / 2, H * 0.27, s * 0.18, W * 0.7, c1, bg)
        _neon_text(doc, key, "MONDAY", W / 2, H * 0.52, s * 0.18, W * 0.75, c2, bg, layer="Neon 2")
        for sh in _ftext("montserrat_bold", f"{bottom}  UP TO {p}% OFF", W / 2, H * 0.73, s * 0.045, W * 0.6, "#FFFFFF")[0]:
            doc.add("Sub", sh)
        box = (W * 0.1, H * 0.12, W * 0.9, H * 0.72)
    else:
        dx = W * 0.27
        _neon_text(doc, key, "CYBER", W / 2 + dx, H * 0.3, s * 0.15, W * 0.4, c1, bg)
        _neon_text(doc, key, "MONDAY", W / 2 + dx, H * 0.48, s * 0.15, W * 0.42, c2, bg, layer="Neon 2")
        for sh in _ftext("montserrat_bold", f"{bottom}  UP TO {p}% OFF", W / 2 + dx, H * 0.63, s * 0.04, W * 0.38, "#FFFFFF")[0]:
            doc.add("Sub", sh)
        gx = W / 2 - W * 0.22
        if layout == "laptop":
            lw_, lh = s * 0.72, s * 0.45
            sx0, sy0 = gx - lw_ / 2, H * 0.72 - lh
            doc.add("Device", Shape(rounded_rect(sx0, sy0, lw_, lh, s * 0.02), fill="#1C1E2A", stroke=c2, width=s * 0.005))
            doc.add("Device", Shape(rect(sx0 + s * 0.025, sy0 + s * 0.025, lw_ - s * 0.05, lh - s * 0.05), fill=mix(bg, c1, 0.15)))
            doc.add("Device", Shape(polygon([(sx0 - s * 0.06, H * 0.72), (sx0 + lw_ + s * 0.06, H * 0.72), (sx0 + lw_ + s * 0.1, H * 0.76), (sx0 - s * 0.1, H * 0.76)]),
                                    fill="#2A2D3D", stroke=c2, width=s * 0.004))
            scx, scy, ss = gx, sy0 + lh * 0.5, lh * 0.5
        else:
            pw, ph = s * 0.34, s * 0.64
            sx0, sy0 = gx - pw / 2, H * 0.74 - ph
            doc.add("Device", Shape(rounded_rect(sx0, sy0, pw, ph, s * 0.04), fill="#1C1E2A", stroke=c2, width=s * 0.005))
            doc.add("Device", Shape(rounded_rect(sx0 + s * 0.02, sy0 + s * 0.04, pw - s * 0.04, ph - s * 0.08, s * 0.025), fill=mix(bg, c1, 0.15)))
            scx, scy, ss = gx, sy0 + ph * 0.48, pw * 0.7
        # shopping cart icon on the screen
        cc = mix(c1, "#FFFFFF", 0.3)
        doc.add("Screen", Shape(polygon([(scx - ss * 0.5, scy - ss * 0.35), (scx - ss * 0.35, scy - ss * 0.35), (scx - ss * 0.2, scy + ss * 0.15),
                                         (scx + ss * 0.4, scy + ss * 0.15), (scx + ss * 0.5, scy - ss * 0.2), (scx - ss * 0.28, scy - ss * 0.2)], closed=False),
                                stroke=cc, width=ss * 0.06, join="round"))
        for wx in (scx - ss * 0.12, scx + ss * 0.32):
            doc.add("Screen", Shape(circle(wx, scy + ss * 0.32, ss * 0.07), fill=cc))
        doc.add("Screen", Shape(_burst(scx + ss * 0.45, scy - ss * 0.45, ss * 0.22, 16, 0.15), fill=c2))
        for sh in _ftext("montserrat_bold", f"-{p}%", scx + ss * 0.45, scy - ss * 0.45, ss * 0.1, ss * 0.3, bg)[0]:
            doc.add("Screen text", sh)
        box = (W * 0.02, H * 0.05, W * 0.98, H * 0.78)
    for _ in range(40):                                      # tiny lights
        x, y = rng.uniform(0, W), rng.uniform(0, hz)
        if box[0] < x < box[2] and box[1] < y < box[3] and rng.random() < 0.8:
            continue
        doc.add("Sparks", Shape(circle(x, y, s * rng.uniform(0.001, 0.003)), fill=rng.choice([c1, c2, "#FFFFFF"])))
    return doc, _info("cybermonday", "Cyber Monday Sale Banner", ["CYBER MONDAY", bottom],
                      ["cyber monday", "online sale", "neon", "discount banner", "shopping cart"],
                      ["online shopping", "ecommerce", "technology", "promotion", "retail", "web banner"], [c1, c2], bg)


GENERATORS = {"banner": banner, "stickers": stickers, "tags": tags, "blackfriday": blackfriday, "cybermonday": cybermonday}

from . import announce as _an   # noqa: E402  megaphones and speech bubbles
STYLES.update(_an.STYLES)
GENERATORS.update(_an.GENERATORS)


from . import trends4 as _t4  # noqa: E402
STYLES["speed_lines"] = "Manga speed lines (sale burst)"
GENERATORS["speed_lines"] = _t4.speed_lines

from . import refs7 as _r7   # noqa: E402
_r7.register(STYLES, GENERATORS, ('grand_opening',))
