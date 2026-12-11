"""Sale banners, sticker badges, price tags and Black Friday / Cyber Monday posters,
lettered with the built-in vector alphabet. Flat colors only."""
import math

from .core import Doc, Shape, Path, polygon, rect, rounded_rect, circle, star, smooth_closed, blob, shade, mix, luminance, contrast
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
