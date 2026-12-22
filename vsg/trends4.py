"""From Adobe Stock's newest and featured pages (December 2026):
- ramadan_cards: a set of four Ramadan Kareem / Eid Mubarak cards with Islamic geometric patterns, crescents and lanterns
- islamic_pattern: an eight-point star (Islamic geometric) seamless pattern
- cny_modern: Chinese New Year 2027 cards in a modern geometric style with a line-art goat head
- pop_frame: Japanese-style pop wave frame backgrounds in 16:9 with space in the middle
- speed_lines: manga speed lines (concentration lines) sale backgrounds
- scallop_frames: retro scalloped frames with geometric pattern fills"""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, star, arc, mix, shade, luminance
from .trends2 import _grid, _info


def _text(doc, layer, s, cx, cy, cap, maxw, col, font):
    from . import fonts
    shapes, w, cap_used, _t = fonts.text(font, s, cx, cy, cap, maxw, col, keep_case=True)
    for g in shapes:
        doc.add(layer, g)
    return w, cap_used


def _star8(cx, cy, r, inner=0.72):
    return [(cx + math.cos(math.pi / 8 * i) * (r if i % 2 == 0 else r * inner), cy + math.sin(math.pi / 8 * i) * (r if i % 2 == 0 else r * inner)) for i in range(16)]


def _islamic_tile(x0, y0, d, fg, bg, lw):
    """One cell of an eight-point star lattice: a star, and lines joining it to the neighbouring stars."""
    cx, cy = x0 + d / 2, y0 + d / 2
    out = [Shape(polygon(_star8(cx, cy, d * 0.42, 0.74)), stroke=fg, width=lw, join="miter")]
    out.append(Shape(polygon(_star8(cx, cy, d * 0.22, 0.6)), fill=fg))
    for k in range(4):
        a = math.pi / 2 * k
        out.append(Shape(polygon([(cx + math.cos(a) * d * 0.42, cy + math.sin(a) * d * 0.42), (cx + math.cos(a) * d * 0.5, cy + math.sin(a) * d * 0.5)],
                                 closed=False), stroke=fg, width=lw))
    for (ox, oy) in ((0, 0), (d, 0), (0, d), (d, d)):            # small diamonds at the corners
        x, y = x0 + ox, y0 + oy
        out.append(Shape(polygon([(x, y - d * 0.08), (x + d * 0.08, y), (x, y + d * 0.08), (x - d * 0.08, y)]), fill=fg))
    return out


def islamic_pattern(rng, W, H, pal):
    from .patterns import _setup, _repeat, _info as _pinfo
    T, rx, ry, reps = _setup(rng, W, H)
    fg, bg = rng.choice([("#D4AF37", "#0B3C49"), ("#E9C46A", "#123C69"), ("#FFFFFF", "#1B4332"), ("#C9A04A", "#F6EFE6"), ("#2E6B8C", "#F4EFE6"),
                         ("#F2C14E", "#2D1E4A")])
    doc = Doc(W, H, bg)
    n = rng.choice([3, 4, 5])
    d = T / n
    tile = []
    for j in range(n):
        for i in range(n):
            tile += _islamic_tile(i * d, j * d, d, fg, bg, d * 0.025)
    _repeat(doc, "Pattern", tile, T, rx, ry)
    info = _pinfo("islamic_pattern", "Islamic Geometric Star Pattern", ["islamic pattern", "eight point star", "arabesque"],
                  ["islamic", "arabic", "geometric", "star", "ramadan", "eid", "mosaic", "moroccan", "oriental", "ornament", "seamless",
                   "pattern", "gold", "luxury", "background", "tile"], [fg, bg], bg, reps)
    info["title_parts"] = ("Islamic Geometric Seamless Pattern with Eight Point Stars, Arabic Ornament Background for Ramadan Kareem and Eid Mubarak",
                           ["Islamic Geometric Seamless Pattern", "Eight Point Star Pattern"], "Islamic eight-point star seamless pattern.")
    return doc, info


def _crescent(doc, layer, cx, cy, r, col, bg):
    doc.add(layer, Shape(circle(cx, cy, r), fill=col))
    doc.add(layer, Shape(circle(cx + r * 0.38, cy - r * 0.18, r * 0.84), fill=bg))


def _lantern(doc, layer, x, top, length, s, gold, glass):
    doc.add(layer, Shape(polygon([(x, top), (x, top + length)], closed=False), stroke=gold, width=s * 0.04))
    y = top + length
    doc.add(layer, Shape(polygon([(x, y), (x + s * 0.32, y + s * 0.32), (x - s * 0.32, y + s * 0.32)]), fill=gold))
    doc.add(layer, Shape(polygon([(x - s * 0.36, y + s * 0.32), (x + s * 0.36, y + s * 0.32), (x + s * 0.28, y + s * 1.12), (x - s * 0.28, y + s * 1.12)]), fill=gold))
    doc.add(layer, Shape(polygon([(x - s * 0.24, y + s * 0.42), (x + s * 0.24, y + s * 0.42), (x + s * 0.19, y + s * 1.02), (x - s * 0.19, y + s * 1.02)]), fill=glass))
    doc.add(layer, Shape(polygon([(x - s * 0.3, y + s * 1.12), (x + s * 0.3, y + s * 1.12), (x, y + s * 1.42)]), fill=gold))


def ramadan_cards(rng, W, H, pal):
    looks = [("#0B3C49", "#2A9D8F", "#D4AF37"), ("#F7D6E0", "#E8A0B4", "#C9A04A"), ("#123C69", "#3E6FA3", "#E9C46A"), ("#1B4332", "#2D6A4F", "#E9C46A"),
             ("#F6EFE6", "#E3D5C1", "#B08D57")]
    base, pat, gold = rng.choice(looks)
    light = base in ("#F7D6E0", "#F6EFE6")
    bg = rng.choice(["#FFFFFF", "#F2F2F2"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    two_rows = W / H < 2.4                              # four big cards in a 2 x 2 block unless the canvas is very wide
    ncol, nrow = (2, 2) if two_rows else (4, 1)
    gap = m * 0.04
    ch = min((H - gap * (nrow + 1)) / nrow, ((W - gap * (ncol + 1)) / ncol) * (0.72 if two_rows else 1.45))
    cw = ch / 0.72 if two_rows else ch / 1.45
    if two_rows:                                        # landscape cards side by side, two rows
        cw = min(cw, (W - gap * (ncol + 1)) / ncol)
        ch = cw * 0.72
    X0 = (W - ncol * cw - (ncol - 1) * gap) / 2
    Y0 = (H - nrow * ch - (nrow - 1) * gap) / 2
    cols = 4
    words = ["Ramadan Kareem", "Eid Mubarak", "Ramadan Mubarak", "Eid al-Fitr"]
    rng.shuffle(words)
    from .clipshape import clip
    for i in range(cols):
        x = X0 + (i % ncol) * (cw + gap)
        y0 = Y0 + (i // ncol) * (ch + gap)
        card = rect(x, y0, cw, ch)
        doc.add("Cards", Shape(card, fill=base))
        d = cw / rng.choice([3, 4])
        tiles = []
        rows = int(ch / d) + 2
        for j in range(rows):
            for k in range(int(cw / d) + 2):
                tiles += _islamic_tile(x + k * d, y0 + j * d - d * 0.5, d, pat, base, d * 0.025)
        band = rect(x, y0, cw, ch * 0.42) if i % 2 == 0 else rect(x, y0 + ch * 0.6, cw, ch * 0.4)
        for sh in clip(tiles, band):
            doc.add("Pattern", sh)
        # an arch window in the middle of the card
        u = min(cw, ch / 1.45)                          # sizes follow the card's short side, so landscape cards keep their proportions
        ax, ay, aw = x + cw / 2, y0 + ch * 0.55, u * 0.62
        arch = Path()
        arch.M(ax - aw / 2, ay + ch * 0.2)
        arch.L(ax - aw / 2, ay - ch * 0.12)
        arc(ax, ay - ch * 0.12, aw / 2, math.pi, math.tau, path=arch, move=False)
        arch.L(ax + aw / 2, ay + ch * 0.2)
        arch.Z()
        doc.add("Cards", Shape(arch, fill=mix(base, "#FFFFFF", 0.85) if not light else "#FFFFFF", stroke=gold, width=cw * 0.012))
        _crescent(doc, "Moon", ax + aw * 0.18, ay - ch * 0.2, aw * 0.16, gold, mix(base, "#FFFFFF", 0.85) if not light else "#FFFFFF")
        doc.add("Moon", Shape(star(ax - aw * 0.12, ay - ch * 0.24, aw * 0.05, aw * 0.02, 5), fill=gold))
        _lantern(doc, "Lanterns", x + cw * (0.12 if i % 2 else 0.88), y0, ch * 0.06, u * 0.09, gold, mix(gold, "#FFFFFF", 0.5))
        ink = base if not light else shade(base, -0.55)
        _text(doc, "Words", words[i], ax, ay + ch * 0.02, u * 0.09, aw * 0.9, ink, rng.choice(["great_vibes", "dancing_script", "lobster"]))
        _text(doc, "Words", "BLESSED HOLY MONTH" if "Ramadan" in words[i] else "HAPPY HOLIDAY", ax, ay + ch * 0.12, u * 0.03, aw * 0.85, gold, "montserrat_bold")
    tone = {"#0B3C49": "Teal and Gold", "#F7D6E0": "Pastel Pink and Gold", "#123C69": "Blue and Gold", "#1B4332": "Green and Gold",
            "#F6EFE6": "Beige and Gold"}[base]
    title = (f"Set of Four Ramadan Kareem and Eid Mubarak Greeting Card Templates in {tone} with Islamic Geometric Patterns, "
             "Crescent Moon, Lanterns and Arch Windows")
    return doc, _info("ramadan_cards", "Ramadan and Eid Greeting Cards Set", ["ramadan kareem", "eid mubarak", "islamic pattern"],
                      ["ramadan", "ramadan kareem", "eid mubarak", "eid al fitr", "islamic", "muslim", "crescent", "lantern", "arch",
                       "geometric pattern", "greeting card", "template", "set", "gold", "mosque", "holy month", "celebration"],
                      [base, gold], bg, title, ["Ramadan and Eid Cards Set", "Ramadan Kareem Card Templates"],
                      "Four Ramadan Kareem and Eid Mubarak card templates with Islamic patterns.", kind="background", key="card")


# ---------------------------------------------------------------- modern Chinese New Year cards
def goat_head(doc, layer, cx, cy, s, col, w):
    """A line-art goat (ram) head facing front: curled horns, long face, ears and a little beard."""
    L = lambda pts, closed=False: doc.add(layer, Shape(smooth_open(pts) if not closed else smooth_closed(pts, 0.4), stroke=col, width=w, cap="round",
                                                        join="round"))
    L([(cx - s * 0.28, cy - s * 0.35), (cx - s * 0.3, cy + s * 0.15), (cx - s * 0.16, cy + s * 0.55), (cx, cy + s * 0.65),
       (cx + s * 0.16, cy + s * 0.55), (cx + s * 0.3, cy + s * 0.15), (cx + s * 0.28, cy - s * 0.35)])
    for sx in (-1, 1):                                  # ram horns: spirals curling up, out and down round a point beside the head
        hx, hy = cx + sx * s * 0.5, cy - s * 0.35
        pts = []
        for k in range(40):
            t = k / 39
            a = math.pi + 0.3 + t * math.pi * 1.7
            r = s * (0.335 - 0.23 * t)
            pts.append((hx + sx * -math.cos(a) * r * -1 if False else hx - sx * (-math.cos(a)) * r, hy + math.sin(a) * r))
        L(pts)
        L([(cx + sx * s * 0.3, cy - s * 0.25), (cx + sx * s * 0.62, cy - s * 0.12), (cx + sx * s * 0.34, cy - s * 0.05)])
        doc.add(layer, Shape(circle(cx + sx * s * 0.13, cy - s * 0.05, s * 0.03), fill=col))
    L([(cx - s * 0.06, cy + s * 0.65), (cx, cy + s * 0.9), (cx + s * 0.06, cy + s * 0.65)])


def cny_modern(rng, W, H, pal):
    looks = [("#B3202A", "#E85D3F", "#F2C14E", "#FFF1D6"), ("#1D3557", "#E63946", "#F2C14E", "#F1FAEE"), ("#2B2D42", "#D7263D", "#E9C46A", "#F8EFE0"),
             ("#7A1F3D", "#E07A5F", "#F2CC8F", "#FFF4E0"),
             ("#5C0A12", "#C8102E", "#E2B25B", "#FCE8D0"), ("#0F3D3E", "#E63946", "#F2C14E", "#F6F1E7"), ("#3A0D5E", "#E85D75", "#F6C343", "#FFF0E0"),
             ("#C8102E", "#F28C28", "#FFE7A3", "#FFF8EC")]
    dark, mid, gold, cream = rng.choice(looks)
    ground = rng.choice([dark, mid, cream, dark, gold])
    light = ground in (cream, gold)
    doc = Doc(W, H, ground)
    m = min(W, H)
    portrait = H > W
    cx, cy = W / 2, H * (0.4 if portrait else 0.43)
    R = m * (0.33 if portrait else 0.29)
    soft = mix(ground, gold if ground != gold else cream, 0.16 if not light else 0.35)
    t = rng.choice(["rays", "rings", "lattice"])                              # behind the disc
    far = math.hypot(W, H)
    if t == "rays":
        n = rng.choice([16, 20, 24])
        for k in range(n):
            a0, a1 = math.tau * k / n, math.tau * (k + 0.5) / n
            doc.add("Back", Shape(polygon([(cx, cy), (cx + far * math.cos(a0), cy + far * math.sin(a0)), (cx + far * math.cos(a1), cy + far * math.sin(a1))]), fill=soft))
    elif t == "rings":
        k = int(far / (m * 0.09))
        for q in range(k, 3, -1):
            doc.add("Back", Shape(circle(cx, cy, m * 0.09 * q), fill=soft if q % 2 else ground))
    else:                                                                     # a window lattice of squares in squares
        c = m / 7
        for a in range(int(W / c) + 2):
            for b in range(int(H / c) + 2):
                for e, w in ((0.42, 0.05), (0.2, 0.05)):
                    x, y = cx + (a - int(W / c / 2) - 1) * c, cy + (b - int(H / c / 2) - 1) * c
                    doc.add("Back", Shape(polygon([(x, y - c * e), (x + c * e, y), (x, y + c * e), (x - c * e, y)]), stroke=soft, width=c * w, join="miter"))
    # rows of scallops along the bottom, like waves
    cols = [c for c in (dark, mid, gold, cream) if c != ground]
    r = W / (2 * rng.choice([4, 5, 6] if not portrait else [3, 4]))
    top = H * (0.8 if portrait else 0.76)
    row = 0
    y = top
    while y < H + r:
        k0 = -1 if row % 2 else 0
        for k in range(k0, int(W / (2 * r)) + 2):
            x = (2 * k + (1 if row % 2 == 0 else 2)) * r
            for q, e in enumerate((1.0, 0.76, 0.52, 0.28)):
                doc.add("Waves", Shape(circle(x, y + r * 0.35, r * e), fill=[cols[row % len(cols)], cream if cols[row % len(cols)] != cream else gold][q % 2]))
        y += r * 0.55
        row += 1
    # lanterns that hang in from above on both sides
    spots = [(0.09, 0.3, 1.0), (0.2, 0.14, 0.72), (0.91, 0.3, 1.0), (0.8, 0.14, 0.72)] if not portrait else [(0.12, 0.13, 0.8), (0.88, 0.13, 0.8)]
    lamp, trim = (mid, gold) if ground != mid else (dark, gold)
    if ground == gold:
        trim = cream
    for fx, fy, z in spots:
        x, y, s = W * fx, H * fy, m * 0.085 * z
        doc.add("Lanterns", Shape(polygon([(x, 0), (x, y - s)], closed=False), stroke=trim, width=m * 0.004))
        doc.add("Lanterns", Shape(ellipse(x, y, s * 1.2, s * 0.9), fill=lamp))
        for e in (0.78, 0.32):
            doc.add("Lanterns", Shape(ellipse(x, y, s * 1.2 * e, s * 0.9), stroke=trim, width=m * 0.0035))
        for q in (-1, 1):
            doc.add("Lanterns", Shape(rounded_rect(x - s * 0.5, y + q * s * 0.88 - s * 0.1, s, s * 0.2, s * 0.08), fill=trim))
        for q in range(-2, 3):
            doc.add("Lanterns", Shape(polygon([(x + q * s * 0.13, y + s * 0.95), (x + q * s * 0.15, y + s * 1.75)], closed=False), stroke=trim, width=s * 0.06))
    # the goat in a clear disc
    doc.add("Disc", Shape(circle(cx, cy, R * 1.06), fill=gold if ground != gold else dark))
    doc.add("Disc", Shape(circle(cx, cy, R), fill=cream))
    doc.add("Disc", Shape(circle(cx, cy, R * 0.93), stroke=mid, width=m * 0.005))
    goat_head(doc, "Goat", cx, cy - R * 0.02, R * 0.6, dark, m * 0.011)
    bx, by = W / 2, H * (0.76 if portrait else 0.86)
    bw, bh = W * (0.8 if portrait else 0.46), m * 0.17
    ban = dark if ground != dark else mid
    doc.add("Words", Shape(rounded_rect(bx - bw / 2 - m * 0.012, by - bh / 2 - m * 0.012, bw + m * 0.024, bh + m * 0.024, bh * 0.5 + m * 0.012), fill=gold if ground != gold else cream))
    doc.add("Words", Shape(rounded_rect(bx - bw / 2, by - bh / 2, bw, bh, bh * 0.5), fill=ban))
    _text(doc, "Words", "HAPPY NEW YEAR 2027", bx, by - bh * 0.13, m * 0.05, bw * 0.82, cream, rng.choice(["abril", "montserrat_bold", "bebas"]))
    _text(doc, "Words", "YEAR OF THE GOAT", bx, by + bh * 0.25, m * 0.026, bw * 0.7, gold if luminance(gold) - luminance(ban) > 0.2 else cream, "montserrat_bold")
    title = (f"Chinese New Year 2027 {'Vertical' if portrait else 'Horizontal'} Card with a Line Art Zodiac Goat Head in Modern Geometric "
             "Style with Lanterns And Waves, Lunar Festival Greeting Design")
    return doc, _info("cny_modern", "Chinese New Year 2027 Modern Geometric Card", ["chinese new year", "year of the goat", "geometric"],
                      ["chinese new year", "lunar new year", "2027", "year of the goat", "fire goat", "goat", "ram", "zodiac", "geometric",
                       "modern", "abstract", "line art", "greeting card", "poster", "banner", "red", "gold", "festival"],
                      [dark, mid, gold], cream, title, ["Chinese New Year 2027 Modern Card", "Year of the Goat Geometric Card"],
                      "Chinese New Year 2027 card with geometric shapes and a line-art goat.", kind="background", key="card")


# ---------------------------------------------------------------- Japanese pop frames and speed lines
POP = [("#FFE45C", "#3FA7FF", "#FFFFFF"), ("#FF8FC7", "#7FD8F7", "#FFFFFF"), ("#7CE577", "#FFD23F", "#FFFFFF"), ("#B38CFF", "#FF7AC6", "#FFFFFF"),
       ("#FFB347", "#FF6B6B", "#FFFFFF"), ("#5EE6EB", "#FFF07A", "#FFFFFF")]


def _wave_band(cx, cy, rx, ry, amp, waves, phase=0.0, n=360):
    return [(cx + math.cos(t) * (rx + amp * math.sin(waves * t + phase)), cy + math.sin(t) * (ry + amp * math.sin(waves * t + phase)))
            for t in [math.tau * i / n for i in range(n)]]


def pop_frame(rng, W, H, pal):
    c1, c2, c3 = rng.choice(POP)
    doc = Doc(W, H, c1)
    m = min(W, H)
    kind = rng.choice(["wave", "wave", "dots", "heart"])
    waves = rng.choice([14, 18, 22])
    doc.add("Bands", Shape(polygon(_wave_band(W / 2, H / 2, W * 0.46, H * 0.44, m * 0.025, waves, 0.3)), fill=c2))
    doc.add("Bands", Shape(polygon(_wave_band(W / 2, H / 2, W * 0.42, H * 0.38, m * 0.02, waves, 1.0)), fill=c3))
    # sparkles and dots in the frame band
    for _ in range(rng.randint(14, 26)):
        a = rng.uniform(0, math.tau)
        x = W / 2 + math.cos(a) * W * rng.uniform(0.44, 0.5)
        y = H / 2 + math.sin(a) * H * rng.uniform(0.42, 0.5)
        r = m * rng.uniform(0.008, 0.02)
        if kind == "heart" and rng.random() < 0.6:
            pts = [(x + 16 * math.sin(t) ** 3 * r / 17, y - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * r / 17)
                   for t in [math.tau * i / 24 for i in range(24)]]
            doc.add("Sparkles", Shape(polygon(pts), fill=c3))
        elif rng.random() < 0.5:
            doc.add("Sparkles", Shape(polygon([(x, y - r), (x + r * 0.2, y - r * 0.2), (x + r, y), (x + r * 0.2, y + r * 0.2), (x, y + r),
                                               (x - r * 0.2, y + r * 0.2), (x - r, y), (x - r * 0.2, y - r * 0.2)]), fill=c3))
        else:
            doc.add("Sparkles", Shape(circle(x, y, r * 0.5), fill=c3))
    if kind == "dots":
        for j in range(int(H / (m * 0.06)) + 1):
            for i in range(int(W / (m * 0.06)) + 1):
                x, y = i * m * 0.06 + (m * 0.03 if j % 2 else 0), j * m * 0.06
                if ((x - W / 2) / (W * 0.46)) ** 2 + ((y - H / 2) / (H * 0.44)) ** 2 > 1.05:
                    doc.add("Dots", Shape(circle(x, y, m * 0.006), fill=shade(c1, -0.12)))
    tone = {"#FFE45C": "Yellow and Blue", "#FF8FC7": "Pink and Light Blue", "#7CE577": "Green and Yellow", "#B38CFF": "Purple and Pink",
            "#FFB347": "Orange and Red", "#5EE6EB": "Turquoise and Yellow"}[c1]
    title = (f"Pop Wavy Frame Background in {tone}, Cute Colorful Banner Template with Sparkles and White Copy Space, 16:9 Presentation and "
             "Sale Campaign Backdrop")
    return doc, _info("pop_frame", "Pop Wavy Frame Background", ["pop frame", "wavy frame", "copy space"],
                      ["pop", "frame", "wavy", "wave", "border", "cute", "colorful", "banner", "background", "copy space", "template",
                       "presentation", "sale", "campaign", "kawaii", "sparkle", "16:9", "bright"], [c1, c2], c1, title,
                      ["Pop Wavy Frame Background", "Colorful Pop Frame"], "Pop wavy frame background with space in the middle.",
                      kind="background", key="background")


def speed_lines(rng, W, H, pal):
    look = rng.choice([("#FFE45C", "#FF3B3B", "#111111"), ("#FFFFFF", "#111111", "#FF3B3B"), ("#3FA7FF", "#FFFFFF", "#FFE45C"),
                       ("#7CE577", "#1E6B3A", "#FFFFFF"), ("#FF6FB5", "#FFFFFF", "#FFE45C")])
    bg, line, accent = look
    doc = Doc(W, H, bg)
    m = min(W, H)
    cx, cy = W / 2, H / 2
    n = rng.randint(90, 160)
    R = math.hypot(W, H) * 0.6
    inner = m * rng.uniform(0.28, 0.36)
    for i in range(n):
        a = math.tau * i / n + rng.uniform(-0.01, 0.01)
        r0 = inner * rng.uniform(0.95, 1.5)
        wdt = rng.uniform(0.004, 0.014)
        p0 = (cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 0.75)
        p1 = (cx + math.cos(a - wdt) * R, cy + math.sin(a - wdt) * R)
        p2 = (cx + math.cos(a + wdt) * R, cy + math.sin(a + wdt) * R)
        doc.add("Lines", Shape(polygon([p0, p1, p2]), fill=line))
    words = rng.random() < 0.6
    if words:
        doc.add("Burst", Shape(star(cx, cy, inner * 0.95, inner * 0.78, 24), fill=accent))
        _w, cap = _text(doc, "Words", rng.choice(["SALE", "SUPER SALE", "BIG SALE", "NEW"]), cx, cy - inner * 0.08, inner * 0.36, inner * 1.5,
                        "#FFFFFF" if accent != "#FFFFFF" else "#111111", "bebas")
        _text(doc, "Words", rng.choice(["UP TO 50% OFF", "LIMITED TIME", "TODAY ONLY"]), cx, cy + inner * 0.3, inner * 0.11, inner * 1.3,
              "#FFFFFF" if accent != "#FFFFFF" else "#111111", "montserrat_bold")
    title = ("Manga Speed Lines Background with a Sale Starburst, Comic Concentration Lines Banner for Promotion and Campaign"
             if words else "Manga Speed Lines Background, Comic Radial Concentration Lines with Empty Center for Text")
    return doc, _info("speed_lines", "Manga Speed Lines Background", ["speed lines", "concentration lines", "manga"],
                      ["speed lines", "concentration lines", "manga", "comic", "radial", "burst", "action", "focus", "anime", "pop art",
                       "sale", "promotion", "banner", "background", "explosion", "zoom"], [bg, line, accent], bg, title,
                      ["Manga Speed Lines Background", "Comic Speed Lines"], "Manga speed lines radiating from the middle.",
                      kind="background", key="background")


# ---------------------------------------------------------------- scallop frames
def scallop_frames(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#FFF5F7", "#F7F2EA"])
    doc = Doc(W, H, bg)
    cols = rng.choice([["#F48FB1", "#F8BBD0", "#EC407A"], ["#90CAF9", "#BBDEFB", "#1E88E5"], ["#A5D6A7", "#C8E6C9", "#43A047"],
                       ["#FFCC80", "#FFE0B2", "#FB8C00"]])
    from .clipshape import clip
    n = rng.choice([4, 6])
    shapes = ["rect", "oval", "arch", "circle", "rect", "arch"]
    for i, (cx, cy, t) in enumerate(_grid(n, W, H)):
        kind = shapes[i % len(shapes)]
        w, h = t * 0.8, t * 0.8 * (1.25 if kind in ("rect", "arch", "oval") else 1.0)
        if h > t * 0.9:
            w, h = w * 0.9 / (h / t), t * 0.9
        # the scalloped outline: bumps all the way round the base shape
        if kind == "circle":
            base = [(cx + math.cos(a) * w / 2, cy + math.sin(a) * w / 2) for a in [math.tau * k / 400 for k in range(400)]]
        elif kind == "oval":
            base = [(cx + math.cos(a) * w / 2, cy + math.sin(a) * h / 2) for a in [math.tau * k / 400 for k in range(400)]]
        elif kind == "arch":
            base = []
            for k in range(200):
                a = math.pi + math.pi * k / 199
                base.append((cx + math.cos(a) * w / 2, cy - h / 2 + w / 2 + math.sin(a) * w / 2))
            base += [(cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
            dense = []
            for k in range(len(base)):
                a_, b_ = base[k], base[(k + 1) % len(base)]
                steps = max(1, int(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) / (w * 0.01)))
                for j in range(steps):
                    dense.append((a_[0] + (b_[0] - a_[0]) * j / steps, a_[1] + (b_[1] - a_[1]) * j / steps))
            base = dense
        else:
            base = []
            corners = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
            for k in range(4):
                a_, b_ = corners[k], corners[(k + 1) % 4]
                for j in range(100):
                    base.append((a_[0] + (b_[0] - a_[0]) * j / 100, a_[1] + (b_[1] - a_[1]) * j / 100))
        cxm = sum(p[0] for p in base) / len(base)
        cym = sum(p[1] for p in base) / len(base)
        bumps = 36
        out = []
        N = len(base)
        for k in range(N):
            x, y = base[k]
            dx, dy = x - cxm, y - cym
            L = math.hypot(dx, dy) or 1
            amp = w * 0.05 * abs(math.sin(math.pi * bumps * k / N))
            out.append((x + dx / L * amp, y + dy / L * amp))
        outer = polygon(out)
        doc.add("Frames", Shape(outer, fill=cols[0]))
        pat = []
        step = w * 0.08
        style = i % 3
        for j in range(-2, int(h / step) + 4):
            for k in range(-2, int(w / step) + 4):
                x, y = cx - w / 2 + k * step, cy - h / 2 + j * step
                if style == 0:
                    pat.append(Shape(circle(x, y, step * 0.15), fill=cols[2]))
                elif style == 1:
                    pat.append(Shape(polygon([(x, y - step * 0.3), (x + step * 0.3, y), (x, y + step * 0.3), (x - step * 0.3, y)]), fill=cols[1]))
                elif k % 2 == 0:
                    pat.append(Shape(rect(x, cy - h, step * 0.4, h * 2), fill=cols[1]))
        for sh in clip(pat, outer):
            doc.add("Pattern", sh)
        inner = [(cxm + (x - cxm) * 0.8, cym + (y - cym) * 0.8) for x, y in base[::4]]
        doc.add("Inner", Shape(polygon(inner), fill="#FFFFFF", stroke=cols[2], width=w * 0.012))
    title = (f"Set of {n} Retro Scalloped Frames with Geometric Patterns, Pink Vintage Borders with Dots, Rhombs and Stripes, Copy Space Labels"
             if cols[0] == "#F48FB1" else f"Set of {n} Retro Scalloped Frames with Geometric Patterns, Vintage Borders with Dots, Rhombs and Stripes, Copy Space Labels")
    return doc, _info("scallop_frames", "Retro Scalloped Frames Set", ["scalloped frames", "retro frames", "geometric pattern"],
                      ["frame", "scalloped", "scallop", "border", "retro", "vintage", "geometric", "dots", "rhombus", "stripes", "label",
                       "copy space", "cute", "set", "template", "decoration"], cols[:2], bg, title,
                      [f"Set of {n} Scalloped Frames", "Retro Scalloped Frames"], f"A set of {n} retro scalloped frames.")
