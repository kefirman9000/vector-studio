"""Spring holidays: the stock-site seasons from February to April that had little or nothing in the app.
  mardi_gras     - a Mardi Gras poster: masquerade mask with a feather fan, bead strands, fleur-de-lis, confetti
  holi           - Happy Holi: bursts of coloured powder around the greeting
  easter_eggs    - a set of nine decorated Easter eggs (stripes, zigzags, dots, waves, flowers)
  shamrocks      - St Patrick's Day seamless pattern: shamrocks, gold coins, little rainbows and sparkles
  game_day       - a Game Day football poster: ball with laces, field lines, stars, bold lettering (no league marks)
"""
import math

from .core import Doc, Shape, polygon, circle, smooth_open, star
from . import fonts as _F
from . import people as _P
from .element_sets import _sparkle, _mix, _shade, _ellipse, _capsule

STYLES = {"mardi_gras": "Mardi Gras poster (mask, feathers, beads)", "holi": "Happy Holi colour powder bursts",
          "easter_eggs": "Decorated Easter eggs set", "shamrocks": "St Patrick's Day shamrock pattern (seamless)",
          "game_day": "Game Day football poster"}

YEAR = 2027


def _rp(rings):
    return _P._rings_path(rings)


def _info(style, subject, motifs, tags, colors, bg, size_class="large_digital", **extra):
    d = {"kind": "background", "style": style, "subject": subject, "motifs": motifs, "tags": tags + ["vector illustration", "holiday"],
         "colors": colors, "bg": bg, "size_class": size_class, "adobe_category": 8, "ss_categories": ["Holidays", "Backgrounds/Textures"],
         "themed": True, "noun": ""}
    d.update(extra)
    return d


def _text(doc, layer, font, s, cx, cy, cap, maxw, col, stroke=None, sw=0):
    shapes, w, _, _ = _F.text(font, s, cx, cy, cap, maxw, col, keep_case=True)
    for sh in shapes:
        if stroke:
            sh.stroke, sh.width = stroke, sw
        doc.add(layer, sh)
    return w


# ---------------------------------------------------------------- Mardi Gras
def _fleur(cx, cy, s):
    """A fleur-de-lis as rings: a tall centre petal, two curling side petals, a band, and three little feet."""
    centre = [(cx, cy - s)] + [(cx + s * 0.22 * math.sin(math.pi * t) * (1 - t * 0.35), cy - s + t * s * 1.05) for t in [j / 16 for j in range(1, 17)]] + \
             [(cx - s * 0.22 * math.sin(math.pi * t) * (1 - t * 0.35), cy - s + t * s * 1.05) for t in [j / 16 for j in range(16, 0, -1)]]
    rings = [centre]
    for sd in (-1, 1):
        side = [(cx + sd * s * 0.12, cy + s * 0.05), (cx + sd * s * 0.45, cy - s * 0.05), (cx + sd * s * 0.7, cy - s * 0.4),
                (cx + sd * s * 0.62, cy - s * 0.66), (cx + sd * s * 0.42, cy - s * 0.6), (cx + sd * s * 0.5, cy - s * 0.42),
                (cx + sd * s * 0.42, cy - s * 0.2), (cx + sd * s * 0.18, cy - s * 0.15)]
        rings.append([p for p in _smooth_pts(side)])
        foot = [(cx + sd * s * 0.08, cy + s * 0.22), (cx + sd * s * 0.45, cy + s * 0.3), (cx + sd * s * 0.55, cy + s * 0.5),
                (cx + sd * s * 0.38, cy + s * 0.42), (cx + sd * s * 0.1, cy + s * 0.34)]
        rings.append(_smooth_pts(foot))
    rings.append([(cx - s * 0.32, cy + s * 0.08), (cx + s * 0.32, cy + s * 0.08), (cx + s * 0.32, cy + s * 0.2), (cx - s * 0.32, cy + s * 0.2)])
    rings.append([(cx - s * 0.08, cy + s * 0.2), (cx + s * 0.08, cy + s * 0.2), (cx, cy + s * 0.55)])
    return _P._clip(rings, [], "or")


def _smooth_pts(pts, n=8):
    """A closed Catmull-Rom curve through pts, as a point list."""
    out = []
    m = len(pts)
    for i in range(m):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                     (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out


def _mask(cx, cy, s):
    """A masquerade mask: a wide shape with pointed outer corners and a dip over the nose, minus two almond eye holes."""
    half = [(0, -0.22), (0.25, -0.32), (0.6, -0.36), (0.95, -0.5), (1.05, -0.22), (0.9, 0.12), (0.62, 0.3), (0.3, 0.26), (0.12, 0.12), (0, 0.18)]
    pts = [(cx + x * s, cy + y * s) for x, y in half] + [(cx - x * s, cy + y * s) for x, y in reversed(half[1:-1])]
    outer = _smooth_pts(pts, 6)
    eyes = []
    for sd in (-1, 1):
        eye = [(cx + sd * s * (0.48 + 0.28 * math.cos(t)), cy - s * 0.03 + s * 0.12 * math.sin(t) * (1.0 if math.sin(t) > 0 else 0.8)) for t in [math.tau * j / 40 for j in range(40)]]
        eyes.append(eye)
    return _P._clip([outer], eyes, "minus"), eyes


def mardi_gras(rng, W, H, pal=None):
    purple, green, gold = rng.choice([("#5B2A86", "#2E8B57", "#E5B33B"), ("#4B1D6B", "#1F8A4C", "#F2C14E"), ("#6A2C91", "#3AA655", "#D4AF37")])
    bg = rng.choice(["#1A0B2E", "#24113D", "#FFF7E6"])
    dark = bg.startswith("#1") or bg.startswith("#2")
    doc = Doc(W, H, bg)
    # a quiet harlequin diamond pattern behind
    d = min(W, H) / 9
    for j in range(-1, int(H / d) + 2):
        for i in range(-1, int(W / (d * 0.7)) + 2):
            if (i + j) % 2:
                continue
            x, y = i * d * 0.7, j * d
            doc.add("Back", Shape(polygon([(x, y - d / 2), (x + d * 0.35, y), (x, y + d / 2), (x - d * 0.35, y)]),
                                  fill=_mix(bg, purple, 0.22) if dark else _mix(bg, purple, 0.08)))
    s = min(W, H) * 0.3
    cx, cy = W / 2, H * 0.52
    # feathers fanning out sideways and up behind the mask, on one side, clear of the title
    side = rng.choice([-1, 1])
    for k in range(7):
        a = -math.pi / 2 + side * (0.55 + k * 0.16)
        col = [purple, green, gold][k % 3]
        L = s * (1.05 - abs(k - 3) * 0.06)
        bx, by = cx + side * s * 0.8, cy - s * 0.3
        tip = (bx + math.cos(a) * L, by + math.sin(a) * L)
        nx, ny = -math.sin(a), math.cos(a)
        pts = [(bx, by)] + [(bx + math.cos(a) * L * t + nx * math.sin(math.pi * t) * s * 0.13, by + math.sin(a) * L * t + ny * math.sin(math.pi * t) * s * 0.13) for t in [q / 12 for q in range(1, 12)]] + \
              [tip] + [(bx + math.cos(a) * L * t - nx * math.sin(math.pi * t) * s * 0.13, by + math.sin(a) * L * t - ny * math.sin(math.pi * t) * s * 0.13) for t in [q / 12 for q in range(11, 0, -1)]]
        doc.add("Feathers", Shape(polygon(pts), fill=col))
        doc.add("Feathers", Shape(polygon([(bx, by), tip], closed=False), stroke=_mix(col, "#FFFFFF", 0.4), width=s * 0.015, cap="round"))
    mask, eyes = _mask(cx, cy, s)
    doc.add("Mask", Shape(_rp([[(p[0] + s * 0.03, p[1] + s * 0.05) for p in r] for r in mask]), fill=_shade(bg, 0.6) if dark else _shade(bg, 0.82)))
    doc.add("Mask", Shape(_rp(mask), fill=purple, stroke=gold, width=s * 0.04, join="round"))
    for e in eyes:
        doc.add("Mask", Shape(polygon(e), stroke=gold, width=s * 0.03, join="round"))
    # gold swirls and gems on the mask
    for sd in (-1, 1):
        sw = [(cx + sd * s * (0.18 + 0.12 * t), cy - s * 0.22 + math.sin(t * 5) * s * 0.03) for t in [q / 10 for q in range(11)]]
        doc.add("Mask", Shape(smooth_open(sw), stroke=gold, width=s * 0.025, cap="round"))
        doc.add("Mask", Shape(circle(cx + sd * s * 0.86, cy - s * 0.3, s * 0.05), fill=green, stroke=gold, width=s * 0.015))
    doc.add("Mask", Shape(polygon([(cx, cy - s * 0.34), (cx + s * 0.06, cy - s * 0.26), (cx, cy - s * 0.18), (cx - s * 0.06, cy - s * 0.26)]), fill=gold))
    # strands of beads draped across the bottom
    for k, col in enumerate([purple, green, gold]):
        x0, x1 = W * (0.04 + k * 0.07), W * (0.96 - k * 0.05)
        sag = H * (0.07 + k * 0.025)
        y0 = H * (0.7 + k * 0.025)
        n = int((x1 - x0) / (s * 0.085))
        for q in range(n + 1):
            t = q / n
            x = x0 + (x1 - x0) * t
            y = y0 + sag * 4 * t * (1 - t)
            doc.add("Beads", Shape(circle(x, y, s * 0.04), fill=col))
            doc.add("Beads", Shape(circle(x - s * 0.012, y - s * 0.014, s * 0.012), fill=_mix(col, "#FFFFFF", 0.6)))
    # fleur-de-lis at the corners
    for (fx, fy) in [(W * 0.1, H * 0.16), (W * 0.9, H * 0.16)]:
        doc.add("Fleur", Shape(_rp(_fleur(fx, fy, s * 0.32)), fill=gold))
    _text(doc, "Text", "great_vibes", "Mardi Gras", W / 2, H * 0.11, H * 0.1, W * 0.6, gold)
    _text(doc, "Text", "montserrat_bold", "CARNIVAL  " + str(YEAR) if rng.random() < 0.5 else "FAT TUESDAY", W / 2, H * 0.95, H * 0.035, W * 0.5,
          "#FFFFFF" if dark else purple)
    for _ in range(50):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = min(W, H) * rng.uniform(0.004, 0.009)
        doc.add("Confetti", Shape(circle(x, y, r), fill=rng.choice([purple, green, gold])))
    return doc, _info("mardi_gras", f"Mardi Gras {YEAR} Poster With Masquerade Mask, Feathers And Beads", ["masquerade mask", "feathers", "beads"],
                      ["mardi gras", "carnival", "fat tuesday", "masquerade", "mask", "new orleans", "fleur de lis", "beads", "feathers",
                       "party", "purple green gold", "festival", str(YEAR)], [purple, green, gold], bg)


# ---------------------------------------------------------------- Holi
def _puff(cx, cy, r, rng, n=64):
    ph = [rng.uniform(0, 6) for _ in range(4)]
    return [(cx + math.cos(t) * r * (1 + 0.14 * math.sin(3 * t + ph[0]) + 0.08 * math.sin(7 * t + ph[1]) + 0.05 * math.sin(13 * t + ph[2])),
             cy + math.sin(t) * r * (1 + 0.14 * math.sin(3 * t + ph[0]) + 0.08 * math.sin(7 * t + ph[1]) + 0.05 * math.sin(13 * t + ph[2])))
            for t in [math.tau * j / n for j in range(n)]]


def holi(rng, W, H, pal=None):
    cols = rng.sample(["#FF1F8E", "#FFB400", "#00B4D8", "#8AC926", "#7B2CBF", "#FF5400", "#06D6A0", "#F72585"], 5)
    bg = rng.choice(["#FFFFFF", "#FFF8F0"])
    doc = Doc(W, H, bg)
    m = min(W, H)
    # bursts of powder around the middle, each a soft core, a ragged edge, and flecks flung outwards
    spots = []
    for k, col in enumerate(cols):
        a = math.tau * k / len(cols) + rng.uniform(-0.3, 0.3)
        d = m * rng.uniform(0.26, 0.34)
        spots.append((W / 2 + math.cos(a) * d * (W / H) ** 0.5, H / 2 + math.sin(a) * d, col, a))
    for x, y, col, a in spots:
        r = m * rng.uniform(0.17, 0.24)
        for q in range(70):                           # flecks, flung away from the centre
            ang = a + rng.gauss(0, 0.8)
            dist = r * rng.uniform(1.0, 1.9)
            doc.add("Powder", Shape(circle(x + math.cos(ang) * dist, y + math.sin(ang) * dist, m * rng.uniform(0.002, 0.008)), fill=col))
        doc.add("Powder", Shape(polygon(_puff(x, y, r * 1.12, rng)), fill=_mix(col, bg, 0.6)))
        doc.add("Powder", Shape(polygon(_puff(x, y, r * 0.95, rng)), fill=_mix(col, bg, 0.25)))
        doc.add("Powder", Shape(polygon(_puff(x, y, r * 0.72, rng)), fill=col))
    # the greeting in the clear middle
    doc.add("Text", Shape(circle(W / 2, H / 2, m * 0.2), fill=bg))
    _text(doc, "Text", "great_vibes", "Happy", W / 2, H / 2 - m * 0.07, m * 0.08, m * 0.34, "#3A0CA3")
    _text(doc, "Text", "montserrat_bold", "HOLI", W / 2, H / 2 + m * 0.06, m * 0.12, m * 0.34, cols[0])
    _text(doc, "Text", "montserrat", "FESTIVAL OF COLOURS", W / 2, H / 2 + m * 0.135, m * 0.02, m * 0.27, "#3A0CA3")
    return doc, _info("holi", "Happy Holi Festival Of Colours", ["colour powder", "gulal", "paint splash"],
                      ["holi", "happy holi", "festival of colors", "indian festival", "hindu", "colorful", "powder", "gulal", "spring",
                       "celebration", "paint splash", "vibrant"], cols, bg)


# ---------------------------------------------------------------- Easter eggs
def _egg(cx, cy, w, h, n=72):
    """An egg outline: narrower at the top."""
    return [(cx + math.cos(t) * w * (1 - 0.12 * math.sin(t) * -1 if math.sin(t) < 0 else 1) * (0.92 if math.sin(t) < 0 else 1.0),
             cy + math.sin(t) * h) for t in [math.tau * j / n for j in range(n)]]


def easter_eggs(rng, W, H, pal=None):
    cols = rng.choice([["#F7A1C4", "#FFD166", "#A0E7E5", "#B4F8C8", "#CDB4DB", "#FFAEBC"],
                       ["#FF8FAB", "#FB6F92", "#FFE5A3", "#9BF6FF", "#BDB2FF", "#CAFFBF"],
                       ["#E07A5F", "#F2CC8F", "#81B29A", "#3D405B", "#F4F1DE", "#E9C46A"]])
    bg = rng.choice(["#FFFFFF", "#FFF8F0", "#F3FBF7"])
    doc = Doc(W, H, bg)
    nx, ny = 3, 3
    if W / H > 1.4:
        nx, ny = 5, 2
    cw, ch = W / nx, H / ny
    deco = ["stripes", "zigzag", "dots", "waves", "flowers", "half", "diamonds", "stripes2", "dots2", "zigzag2"]
    rng.shuffle(deco)
    for i in range(nx * ny):
        cx, cy = (i % nx + 0.5) * cw, (i // nx + 0.52) * ch
        h = min(cw * 0.36 / 0.74, ch * 0.38)
        w = h * 0.74
        base = cols[i % len(cols)]
        acc1, acc2 = cols[(i + 2) % len(cols)], "#FFFFFF"
        egg = _egg(cx, cy, w, h)
        doc.add("Eggs", Shape(polygon(_ellipse(cx + h * 0.05, cy + h * 0.98, w * 0.7, h * 0.08)), fill=_shade(bg, 0.9)))
        doc.add("Eggs", Shape(polygon(egg), fill=base))
        k = deco[i % len(deco)]
        bands = []
        if k.startswith("stripes"):
            for j, yy in enumerate((-0.35, 0.0, 0.35)):
                bands.append(([(cx - w * 1.2, cy + yy * h - h * 0.07), (cx + w * 1.2, cy + yy * h - h * 0.07), (cx + w * 1.2, cy + yy * h + h * 0.07),
                               (cx - w * 1.2, cy + yy * h + h * 0.07)], acc1 if j % 2 == 0 or k == "stripes" else acc2))
        elif k.startswith("zigzag"):
            for j, yy in enumerate((-0.25, 0.25)):
                top = [(cx - w * 1.2 + q * w * 0.2, cy + yy * h - (h * 0.1 if q % 2 else 0)) for q in range(13)]
                bands.append((top + [(x, y + h * 0.12) for x, y in reversed(top)], acc1 if j == 0 else acc2))
        elif k.startswith("dots"):
            for j in range(16):
                dx, dy = ((j % 4) - 1.5) * w * 0.48 + ((j // 4) % 2) * w * 0.24, ((j // 4) - 1.5) * h * 0.45
                bands.append((_ellipse(cx + dx, cy + dy, h * 0.08, h * 0.08, 0, 16), acc2 if k == "dots" else acc1))
        elif k == "waves":
            for j, yy in enumerate((-0.3, 0.05, 0.4)):
                wv = [(cx - w * 1.2 + q * w * 0.1, cy + yy * h + math.sin(q * 0.9) * h * 0.06) for q in range(25)]
                bands.append((wv + [(x, y + h * 0.1) for x, y in reversed(wv)], [acc1, acc2, acc1][j]))
        elif k == "flowers":
            for (dx, dy) in [(-0.35, -0.3), (0.3, 0.0), (-0.25, 0.4), (0.35, -0.55)]:
                fx, fy = cx + dx * w, cy + dy * h
                for p in range(5):
                    a = math.tau * p / 5
                    bands.append((_ellipse(fx + math.cos(a) * h * 0.07, fy + math.sin(a) * h * 0.07, h * 0.06, h * 0.06, 0, 16), acc2))
                bands.append((_ellipse(fx, fy, h * 0.045, h * 0.045, 0, 16), acc1))
        elif k == "half":
            bands.append(([(cx - w * 1.2, cy), (cx + w * 1.2, cy), (cx + w * 1.2, cy + h * 1.2), (cx - w * 1.2, cy + h * 1.2)], acc1))
            top = [(cx - w * 1.2 + q * w * 0.2, cy - (h * 0.08 if q % 2 else 0)) for q in range(13)]
            bands.append((top + [(x, y + h * 0.1) for x, y in reversed(top)], acc2))
        else:  # diamonds
            for j in range(-3, 4):
                x = cx + j * w * 0.36
                bands.append(([(x, cy - h * 0.12), (x + w * 0.16, cy), (x, cy + h * 0.12), (x - w * 0.16, cy)], acc1))
            bands.append(([(cx - w * 1.2, cy - h * 0.2), (cx + w * 1.2, cy - h * 0.2), (cx + w * 1.2, cy - h * 0.16), (cx - w * 1.2, cy - h * 0.16)], acc2))
            bands.append(([(cx - w * 1.2, cy + h * 0.16), (cx + w * 1.2, cy + h * 0.16), (cx + w * 1.2, cy + h * 0.2), (cx - w * 1.2, cy + h * 0.2)], acc2))
        for ring, col in bands:
            cut = _P._clip([egg], [ring], "and")
            if cut:
                doc.add("Eggs", Shape(_rp(cut), fill=col))
        hl = _P._clip([egg], [_ellipse(cx - w * 0.38, cy - h * 0.4, w * 0.16, h * 0.28, -0.4)], "and")
        if hl:
            doc.add("Eggs", Shape(_rp(hl), fill=_mix(base, "#FFFFFF", 0.55)))
    return doc, _info("easter_eggs", "Set Of Decorated Easter Eggs", ["easter eggs", "patterns", "pastel colors"],
                      ["easter", "easter eggs", "egg", "spring", "pastel", "decorated", "holiday", "set", "april", "egg hunt",
                       "colorful", "cute"], cols[:4], bg, "design_elements")


# ---------------------------------------------------------------- St Patrick's Day shamrocks (seamless)
def _shamrock(cx, cy, s, ang=0.0):
    rings = []
    for k in range(3):
        a = ang - math.pi / 2 + k * math.tau / 3
        hx, hy = cx + math.cos(a) * s * 0.45, cy + math.sin(a) * s * 0.45
        heart = []
        for j in range(60):
            t = math.tau * j / 60
            x = 16 * math.sin(t) ** 3 / 17
            y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17
            # heart points its tip at the centre
            r_ = a + math.pi / 2
            px, py = x * s * 0.5, y * s * 0.5
            heart.append((hx + px * math.cos(r_) - py * math.sin(r_), hy + px * math.sin(r_) + py * math.cos(r_)))
        rings.append(heart)
    stem = [(cx + math.cos(ang + math.pi / 2 + 0.3) * s * 0.0, cy), (cx + s * 0.25, cy + s * 0.85)]
    rings.append(_capsule(stem[0], (cx + math.cos(ang + math.pi * 0.42) * s * 0.9, cy + math.sin(ang + math.pi * 0.42) * s * 0.9), s * 0.06))
    return _P._clip(rings, [], "or")


def shamrocks(rng, W, H, pal=None):
    bg, g1, g2, gold = rng.choice([("#F3F9F1", "#2E8B57", "#5DBB63", "#E5B33B"), ("#1B4332", "#52B788", "#95D5B2", "#F2C14E"),
                                   ("#FFFFFF", "#1E7B3F", "#7BC47F", "#D4AF37"), ("#0B6E4F", "#FFFFFF", "#A7E8BD", "#F6C343")])
    doc = Doc(W, H, bg)
    n = rng.choice([5, 6, 7])
    cw = W / n
    rows = max(2, round(H / cw))
    rows += rows % 2
    ch = H / rows
    s = min(cw, ch) * 0.47
    items = []
    for r in range(rows):
        for c in range(n):
            x = (c + 0.5 + (0.5 if r % 2 else 0)) * cw
            y = (r + 0.5) * ch
            k = (r * 3 + c) % 7
            items.append((x, y, k, ((r * 5 + c * 3) % 7 - 3) * 0.15))
    for (x, y, k, ang) in items:
        for ox in (0, -W, W):
            X = x + ox
            if X < -cw or X > W + cw:
                continue
            if k in (0, 2, 3, 5):
                doc.add("Shamrocks", Shape(_rp(_shamrock(X, y, s, ang)), fill=g1 if k % 2 == 0 else g2))
            elif k == 1:                              # a gold coin
                doc.add("Coins", Shape(circle(X, y, s * 0.55), fill=gold))
                doc.add("Coins", Shape(circle(X, y, s * 0.43), stroke=_shade(gold, 0.8), width=s * 0.04))
                doc.add("Coins", Shape(star(X, y, s * 0.26, s * 0.12, 5), fill=_shade(gold, 0.85)))
            elif k == 4:                              # a little rainbow
                for q, col in enumerate(["#E63946", "#F4A261", "#E9C46A", "#2A9D8F", "#457B9D"]):
                    rr = s * (0.82 - q * 0.115)
                    pts = [(X + math.cos(t) * rr, y + s * 0.4 + math.sin(t) * rr) for t in [math.pi + math.pi * j / 20 for j in range(21)]]
                    doc.add("Rainbows", Shape(polygon(pts, closed=False), stroke=col, width=s * 0.119, cap="butt"))
            else:
                doc.add("Sparkles", Shape(_sparkle(X, y, s * 0.42, 0.16), fill=gold))
    info = _info("shamrocks", "St Patricks Day Shamrocks And Gold Coins", ["shamrocks", "gold coins", "rainbows"],
                 ["st patricks day", "shamrock", "clover", "seamless pattern", "irish", "lucky", "gold coins", "rainbow", "green", "march",
                  "luck", "wrapping paper"], [g1, g2, gold], bg, "design_elements", repeats=(1, 1))
    info["kind"] = "pattern"
    return doc, info


# ---------------------------------------------------------------- Game Day
def _football(cx, cy, s, ang, brown, white):
    c, sn = math.cos(ang), math.sin(ang)
    T = lambda pts: [(cx + x * c - y * sn, cy + x * sn + y * c) for x, y in pts]
    ball = [(math.cos(t) * s, math.sin(t) * s * 0.58 * (abs(math.cos(t)) ** 0.0) * (1 - 0.0)) for t in [math.tau * j / 64 for j in range(64)]]
    ball = [(x, y * (1 - 0.35 * (abs(x) / s) ** 2)) for x, y in ball]
    shapes = [Shape(polygon(T(ball)), fill=brown)]
    for sd in (-1, 1):                                # the white stripes near each end
        band = [(sd * s * 0.62, -s * 0.36), (sd * s * 0.7, -s * 0.33), (sd * s * 0.7, s * 0.33), (sd * s * 0.62, s * 0.36)]
        shapes.append(Shape(_rp(_P._clip([T(ball)], [T(band)], "and")), fill=white))
    shapes.append(Shape(polygon(T([(-s * 0.34, -s * 0.05), (s * 0.34, -s * 0.05)]), closed=False), stroke=white, width=s * 0.05, cap="round"))
    for q in range(7):
        x = -s * 0.27 + q * s * 0.09
        shapes.append(Shape(polygon(T([(x, -s * 0.13), (x, s * 0.03)]), closed=False), stroke=white, width=s * 0.04, cap="round"))
    return shapes


def game_day(rng, W, H, pal=None):
    bg, field, accent, white = rng.choice([("#0B2545", "#13315C", "#EF233C", "#FFFFFF"), ("#1B1B1B", "#2B2B2B", "#F6AA1C", "#FFFFFF"),
                                           ("#2D6A4F", "#40916C", "#FFD60A", "#FFFFFF"), ("#3C096C", "#5A189A", "#FF9E00", "#FFFFFF")])
    brown = "#8B4513"
    doc = Doc(W, H, bg)
    # yard lines running in perspective towards the horizon
    hz = H * 0.42
    for q in range(-8, 9):
        x0 = W / 2 + q * W * 0.16
        doc.add("Field", Shape(polygon([(W / 2 + q * W * 0.02, hz), (x0, H)], closed=False), stroke=field, width=H * 0.006))
    for q in range(6):
        y = hz + (H - hz) * (q / 6) ** 1.6
        doc.add("Field", Shape(polygon([(0, y), (W, y)], closed=False), stroke=field, width=H * 0.004))
    m = min(W, H)
    for sh in _football(W / 2, H * 0.5, m * 0.26, -0.45, brown, white):
        doc.add("Ball", sh)
    for q in range(6):                                # stars either side of the ball
        x = W * (0.14 + 0.07 * (q % 3)) if q < 3 else W * (0.72 + 0.07 * (q % 3))
        doc.add("Stars", Shape(star(x, H * (0.45 + 0.07 * (q % 2)), m * 0.025, m * 0.011, 5), fill=accent if q % 2 else white))
    for dx, col in ((m * 0.008, accent), (0, white)):
        _text(doc, "Text", "bebas", "GAME DAY", W / 2 + dx, H * 0.17 + dx, m * 0.2, W * 0.8, col)
    _text(doc, "Text", "montserrat_bold", rng.choice(["FOOTBALL PARTY", "BIG GAME WATCH PARTY", "KICK OFF " + str(YEAR)]), W / 2, H * 0.86, m * 0.045, W * 0.7, accent)
    return doc, _info("game_day", "Game Day Football Party Poster", ["american football", "yard lines", "stars"],
                      ["game day", "football", "american football", "sports", "party", "big game", "super", "watch party", "touchdown",
                       "poster", "kick off", "sport"], [accent, brown], bg)


GENERATORS = {"mardi_gras": mardi_gras, "holi": holi, "easter_eggs": easter_eggs, "shamrocks": shamrocks, "game_day": game_day}
from . import moods as _md  # noqa: E402
STYLES["mood_easter"], GENERATORS["mood_easter"] = _md.STYLES["mood_easter"], _md.GENERATORS["mood_easter"]
from . import geoart79 as _g79  # noqa: E402
STYLES.update(_g79.EGG_S)
GENERATORS.update(_g79.EGG_G)
from . import geoart95 as _g95  # noqa: E402
STYLES["egg_trance"], GENERATORS["egg_trance"] = _g95.STYLES["egg_trance"], _g95.GENERATORS["egg_trance"]
from . import geoart103 as _g103  # noqa: E402  fractal tunnels
_s, _g = _g103.feast("egg")
STYLES.update(_s)
GENERATORS.update(_g)
