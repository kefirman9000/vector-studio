"""More dark cyber backgrounds:
- flag_code: a country flag written in rows of binary code (simple striped flags and disc flags, no emblems), with big
  soft out-of-focus digits behind sharp small ones;
- neon_sign: a glowing neon tube sign (XXX, OPEN, BAR, MOTEL...) in a rounded neon frame on a dark wall;
- cyber_globe: the Earth at night from space with city lights and a red network of nodes and padlock alerts;
- key_grid: glossy keycaps in perspective with dotted 0 / 1 / padlock glyphs and a shallow depth of field."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, mix, shade, subpaths
from . import fonts as _F
from .cyber3 import _put, _glyph, _radial

# --------------------------------------------------------------------- flags (only plain striped / disc designs)
BLACK = "#4B4B4B"   # black stripes show as dark grey code on the black background
FLAGS = [
    ("Germany", "h", [BLACK, "#DD0000", "#FFCE00"]), ("Russia", "h", ["#FFFFFF", "#1C57D8", "#E0322A"]),
    ("Netherlands", "h", ["#E0283A", "#FFFFFF", "#2F5FC0"]), ("Hungary", "h", ["#E0384A", "#FFFFFF", "#4F9A5E"]),
    ("Austria", "h", ["#E8303F", "#FFFFFF", "#E8303F"]), ("Bulgaria", "h", ["#FFFFFF", "#11B07E", "#E8382A"]),
    ("Estonia", "h", ["#2A8BE8", BLACK, "#FFFFFF"]), ("Lithuania", "h", ["#FDB913", "#139A5E", "#E0383E"]),
    ("Ukraine", "h", ["#1E6FE0", "#FFD700"]), ("Poland", "h", ["#FFFFFF", "#E8203F"]),
    ("Indonesia", "h", ["#E8303A", "#FFFFFF"]), ("Yemen", "h", ["#E8303A", "#FFFFFF", BLACK]),
    ("Sierra Leone", "h", ["#2BC060", "#FFFFFF", "#2A7BE0"]), ("Gabon", "h", ["#1FB060", "#FCD116", "#2A6FE0"]),
    ("France", "v", ["#2A63D8", "#FFFFFF", "#EF4135"]), ("Italy", "v", ["#12A850", "#FFFFFF", "#E0313E"]),
    ("Ireland", "v", ["#1FB070", "#FFFFFF", "#FF8A3E"]), ("Belgium", "v", [BLACK, "#FDDA24", "#EF3340"]),
    ("Romania", "v", ["#2A55C8", "#FCD116", "#E0283A"]), ("Nigeria", "v", ["#12A860", "#FFFFFF", "#12A860"]),
    ("Mali", "v", ["#1BBF6A", "#FCD116", "#E8283A"]), ("Peru", "v", ["#E8283A", "#FFFFFF", "#E8283A"]),
    ("Japan", "disc", ["#FFFFFF", "#E8243A"]), ("Bangladesh", "disc", ["#12A060", "#F0384A"]),
    ("Palau", "disc", ["#2AA8F0", "#FFDE00"]), ("Laos", "laos", ["#E8283A", "#2A50C8", "#FFFFFF"]),
]


def _flag_color(kind, cols, x, y):
    """Colour of the flag at (x, y) in 0..1 (3:2 proportions stretched over the canvas)."""
    if kind == "h":
        return cols[min(len(cols) - 1, int(y * len(cols)))]
    if kind == "v":
        return cols[min(len(cols) - 1, int(x * len(cols)))]
    if kind == "laos":
        if y < 0.25 or y >= 0.75:
            return cols[0]
        return cols[2] if math.hypot((x - 0.5) * 1.6, y - 0.5) < 0.2 else cols[1]
    dx = (x - (0.45 if cols[0] == "#12A060" else 0.5)) * 1.6
    return cols[1] if math.hypot(dx, y - 0.5) < 0.27 else cols[0]


def flag_code(rng, W, H, pal):
    name, kind, cols = rng.choice(FLAGS)
    bg = rng.choice(["#000000", "#03040A", "#050505"])
    doc = Doc(W, H, bg)
    s = min(W, H)
    tilt = rng.choice([0, 0, 0, -0.06, 0.06])
    look = rng.choice(["rows", "rows", "rain"])
    # faint flag behind the code so it still reads as the flag where the code is sparse
    step = s * 0.02
    for j in range(int(H / step) + 1):
        for i in range(int(W / step) + 1):
            x, y = i * step, j * step
            c = _flag_color(kind, cols, x / W, y / H)
            if i == 0 or c != prev:
                if i:
                    doc.add("Flag", Shape(rect(x0, y, x - x0, step + 0.5), fill=mix(bg, prev, 0.07)))
                x0, prev = x, c
        doc.add("Flag", Shape(rect(x0, j * step, W - x0 + step, step + 0.5), fill=mix(bg, prev, 0.07)))

    def put_row(layer, y, size, bright, soft, x_from, x_to, ang=0.0):
        x = x_from
        adv = size * 0.68
        while x < x_to:
            fx, fy = x / W, (y + (x - W / 2) * math.tan(ang)) / H
            if 0 <= fy <= 1 and -0.05 <= fx <= 1.05:
                c = _flag_color(kind, cols, min(0.999, max(0, fx)), min(0.999, fy))
                col = mix(bg, c, bright * rng.uniform(0.8, 1.0))
                ch = "1" if rng.random() < 0.55 else "0"
                yy = y + (x - W / 2) * math.tan(ang)
                if soft:                                    # out of focus: a fat, dim, rounded digit
                    for g in _glyph(ch, "montserrat_bold"):
                        k = size / 100
                        p = g.path.map(lambda px, py: (x + px * k * 0.9, yy + py * k))
                        doc.add(layer, Shape(p, fill=col, stroke=col, width=size * soft, evenodd=g.evenodd))
                else:
                    _put(doc, layer, ch, x, yy, size, ang, col, key=rng.choice(["montserrat_bold"]), sx=0.9)
            x += adv
    if look == "rows":
        # back: big blurred digits; middle: medium rows; front: small crisp rows, some full width, some partial
        for layer, n, (lo, hi), bright, soft in (("Back", 16, (0.07, 0.11), 0.38, 0.16), ("Middle", 26, (0.03, 0.05), 0.6, 0.05),
                                                  ("Front", 30, (0.018, 0.03), 1.0, 0)):
            for _ in range(n):
                y = rng.uniform(-0.02, 1.02) * H
                size = s * rng.uniform(lo, hi)
                a = rng.uniform(-0.1, 0.7) * W
                b = a + rng.uniform(0.25, 1.0) * W
                put_row(layer, y, size, bright, soft, a, b, tilt)
    else:
        # digital rain: vertical columns of digits, heads brighter
        for layer, n, (lo, hi), bright, soft in (("Back", 30, (0.06, 0.09), 0.35, 0.16), ("Front", 95, (0.018, 0.03), 1.0, 0)):
            for _ in range(n):
                x = rng.uniform(0, 1) * W
                size = s * rng.uniform(lo, hi)
                y = rng.uniform(-0.3, 0.6) * H
                L = rng.randint(6, 26)
                for k in range(L):
                    yy = y + k * size * 1.15
                    if 0 <= yy <= H:
                        f = (k + 1) / L
                        c = _flag_color(kind, cols, min(0.999, x / W), min(0.999, yy / H))
                        col = mix(bg, mix(c, "#FFFFFF", 0.35 if k == L - 1 else 0), bright * (0.35 + 0.65 * f))
                        ch = "1" if rng.random() < 0.55 else "0"
                        if soft:
                            for g in _glyph(ch):
                                kk = size / 100
                                doc.add(layer, Shape(g.path.map(lambda px, py: (x + px * kk * 0.9, yy + py * kk)), fill=col,
                                                     stroke=col, width=size * soft, evenodd=g.evenodd))
                        else:
                            _put(doc, layer, ch, x, yy, size, 0, col, sx=0.9)
    return doc, {"kind": "background", "style": "flag_code", "subject": f"{name} Flag Made of Binary Code",
                 "motifs": [f"{name.lower()} flag", "binary code", "digital rain" if look == "rain" else "code rows"],
                 "tags": ["cyber security", "cyber attack", "hacking", "binary code", "flag", name.lower(), "cyber warfare",
                          "national security", "data", "technology"],
                 "colors": [c for c in cols if c != BLACK], "bg": bg, "size_class": "large_digital", "tech": True}


# --------------------------------------------------------------------- neon sign
NEON = [("#FF2A1A", "#FFE38A"), ("#FF2FA0", "#FFD6F2"), ("#22B8FF", "#E2FBFF"), ("#2DFF7A", "#E6FFE9"),
        ("#B04DFF", "#F2E0FF"), ("#FF8A1A", "#FFF0C8")]
WORDS = [("XXX", "Adult XXX", "bebas"), ("XXX", "Adult XXX", "montserrat_bold"), ("PORN", "Porn", "bebas"),
         ("18+", "18+ Adults Only", "montserrat_bold"), ("OPEN", "Open", "montserrat_bold"), ("OPEN", "Open", "pacifico"),
         ("BAR", "Bar", "bebas"), ("MOTEL", "Motel", "bebas"), ("HOTEL", "Hotel", "oswald"), ("CASINO", "Casino", "bebas"),
         ("24/7", "24/7 Open", "montserrat_bold"), ("LIVE", "Live Music", "bebas"), ("VACANCY", "Vacancy", "oswald"),
         ("Cocktails", "Cocktails", "lobster"), ("Diner", "Diner", "pacifico"), ("PIZZA", "Pizza", "bebas"),
         ("Love", "Love", "pacifico"), ("GAME ON", "Game On", "bebas"), ("SALE", "Sale", "montserrat_bold")]


ADULT = ("XXX", "PORN", "18+")
ADULT_WORDS = [("XXX", "bebas"), ("XXX", "montserrat_bold"), ("PORN", "bebas"), ("18+", "montserrat_bold"), ("PORN", "montserrat_bold")]


def _tube(doc, layer, path, w, tube, core, bg, glow=1.0):
    """A neon tube: wide dim glow, tube colour, then a hot thin core."""
    for k, (ww, a) in enumerate(((7.0, 0.12), (4.2, 0.22), (2.4, 0.42))):
        doc.add(layer + " glow", Shape(path, stroke=mix(bg, tube, a * glow), width=w * ww))
    doc.add(layer, Shape(path, stroke=tube, width=w * 1.15))
    doc.add(layer, Shape(path, stroke=core, width=w * 0.45))


def _frame_path(x, y, w, h, r, gap):
    """A rounded rectangle tube that starts and ends at a small gap in the top edge, both ends turned down."""
    cx = x + w / 2
    k = 0.5523 * r
    p = Path().M(cx - gap, y + r * 0.45).L(cx - gap, y + r * 0.12).C(cx - gap, y, cx - gap, y, cx - gap - r * 0.15, y)
    p.L(x + r, y).C(x + r - k, y, x, y + r - k, x, y + r).L(x, y + h - r).C(x, y + h - r + k, x + r - k, y + h, x + r, y + h)
    p.L(x + w - r, y + h).C(x + w - r + k, y + h, x + w, y + h - r + k, x + w, y + h - r).L(x + w, y + r)
    p.C(x + w, y + r - k, x + w - r + k, y, x + w - r, y).L(cx + gap + r * 0.15, y).C(cx + gap, y, cx + gap, y, cx + gap, y + r * 0.12)
    p.L(cx + gap, y + r * 0.45)
    return p


def neon_sign(rng, W, H, pal):
    word, label, font = rng.choice(WORDS)
    tube, core = rng.choice(NEON)
    ftube, fcore = (tube, core) if rng.random() < 0.6 else rng.choice(NEON)
    bg = mix("#000000", tube, 0.07)
    doc = Doc(W, H, bg)
    s = min(W, H)
    cx, cy = W / 2, H / 2
    _radial(doc, W, H, cx, cy, mix(bg, tube, 0.28), shade(bg, -0.4), sq=0.7)
    if rng.random() < 0.5:                                  # a dark brick wall behind the sign
        bh = s * 0.05
        mortar = mix(bg, "#000000", 0.5)
        for j in range(int(H / bh) + 1):
            doc.add("Wall", Shape(Path().M(0, j * bh).L(W, j * bh), stroke=mortar, width=s * 0.003))
            off = (j % 2) * bh
            for i in range(-1, int(W / (bh * 2)) + 2):
                x = i * bh * 2 + off
                doc.add("Wall", Shape(Path().M(x, j * bh).L(x, j * bh + bh), stroke=mortar, width=s * 0.003))
    fw, fh = W * rng.uniform(0.72, 0.84), H * rng.uniform(0.66, 0.78)
    if len(word) <= 3:
        fw = min(fw, fh * 1.9)
    fx, fy = cx - fw / 2, cy - fh / 2
    r = min(fw, fh) * rng.uniform(0.14, 0.24)
    w = s * 0.009
    doc.add("Backing", Shape(rounded_rect(fx - w * 4, fy - w * 4, fw + w * 8, fh + w * 8, r + w * 4), fill=mix(bg, ftube, 0.1),
                             stroke=mix(bg, ftube, 0.22), width=w * 0.6))
    for k in range(3):                                      # wires to the transformer above
        x = cx + (k - 1) * fw * 0.3
        doc.add("Backing", Shape(Path().M(x, 0).L(x, fy - w * 4), stroke=shade(bg, -0.5), width=w * 0.5))
    _tube(doc, "Frame", _frame_path(fx, fy, fw, fh, r, w * 2.2), w, ftube, fcore, bg)
    if rng.random() < 0.5:                                  # a second, inner frame line
        i = w * 4.5
        doc.add("Frame", Shape(rounded_rect(fx + i, fy + i, fw - 2 * i, fh - 2 * i, max(1, r - i)), stroke=mix(bg, ftube, 0.55), width=w * 0.5))
    cap = fh * (0.5 if len(word) <= 5 else 0.36)
    shapes = _F.text(font, word, cx, cy + cap * 0.02, cap, fw * 0.8, "#FFFFFF", keep_case=True)[0]
    for sh in shapes:                                        # letter faces lit by the tubes
        doc.add("Letter faces", Shape(sh.path, fill=mix(bg, tube, 0.5), evenodd=True))
    for sh in shapes:
        _tube(doc, "Letters", sh.path, w * (0.85 if font in ("pacifico", "lobster") else 1.0), tube, core, bg)
    title = f"{label} Neon Sign" if label != "Adult XXX" else "XXX Neon Sign"
    if word in ADULT:
        title = f"{word} Neon Sign, Adult Content Concept"
    return doc, {"kind": "background", "style": "neon_sign", "subject": title,
                 "motifs": ["neon sign", word.lower(), "glowing tubes", "neon frame"],
                 "tags": ["neon", "sign", "glowing", "night", "nightlife", "retro", "light", "signboard"]
                 + (["adult", "adult entertainment", "adult content", word.lower()] if word in ADULT else [label.lower()]),
                 "colors": [tube, core], "bg": bg, "size_class": "large_digital"}


def adult_laptop(rng, W, H, pal):
    """A laptop in the dark whose screen glows with a red neon XXX / PORN / 18+ sign: adult content, parental controls."""
    word, font = rng.choice(ADULT_WORDS)
    tube, core = rng.choice([NEON[0], NEON[0], NEON[1], NEON[5]])
    bg = mix("#000000", tube, 0.05)
    doc = Doc(W, H, bg)
    s = min(W, H)
    cx = W * rng.choice([0.5, 0.5, 0.42, 0.58])
    sw = min(W * 0.7, H * 1.12)
    sh_ = sw * 0.62
    sy = H * 0.12 + (H * 0.68 - sh_) * 0.5
    sx = cx - sw / 2
    _radial(doc, W, H, cx, sy + sh_ * 0.5, mix(bg, tube, 0.3), shade(bg, -0.3), sq=0.75)
    desk_y = sy + sh_ + sw * 0.035
    doc.add("Desk", Shape(rect(0, desk_y, W, H - desk_y), fill=mix(bg, tube, 0.06)))
    for k in range(10):                                     # red light spilling onto the desk
        doc.add("Desk", Shape(ellipse(cx, desk_y + sw * 0.06, sw * (0.8 - 0.06 * k), sw * (0.12 - 0.009 * k)), fill=mix(bg, tube, 0.06 + 0.025 * k)))
    # base (keyboard deck seen from the front, slightly above)
    bw0, bw1, bh = sw * 1.18, sw * 1.02, sw * 0.07
    base = [(cx - bw1 / 2, desk_y - bh * 0.25), (cx + bw1 / 2, desk_y - bh * 0.25), (cx + bw0 / 2, desk_y + bh * 0.55), (cx - bw0 / 2, desk_y + bh * 0.55)]
    doc.add("Laptop", Shape(polygon(base), fill=mix("#16181E", tube, 0.18)))
    doc.add("Laptop", Shape(Path().M(cx - bw1 / 2, desk_y - bh * 0.25).L(cx + bw1 / 2, desk_y - bh * 0.25), stroke=mix("#2A2D36", tube, 0.5), width=s * 0.003))
    doc.add("Laptop", Shape(rounded_rect(cx - bw0 / 2, desk_y + bh * 0.55, bw0, bh * 0.35, bh * 0.15), fill="#0C0D11"))
    doc.add("Laptop", Shape(rounded_rect(cx - sw * 0.1, desk_y + bh * 0.55, sw * 0.2, bh * 0.14, bh * 0.07), fill="#060608"))
    # lid and screen
    lid = sw * 0.035
    doc.add("Laptop", Shape(rounded_rect(sx - lid, sy - lid, sw + 2 * lid, sh_ + lid * 1.6, lid * 0.8), fill="#101217",
                            stroke=mix("#2A2D36", tube, 0.4), width=s * 0.0015))
    scr = mix("#000000", tube, 0.12)
    doc.add("Screen", Shape(rect(sx, sy, sw, sh_), fill=scr))
    for k in range(18):
        doc.add("Screen", Shape(ellipse(cx, sy + sh_ / 2, sw * 0.5 * (1 - k / 19), sh_ * 0.5 * (1 - k / 19)), fill=mix(scr, tube, 0.02 + 0.013 * k)))
    w = sw * 0.008
    look = rng.choice(["frame", "frame", "plain", "warning"])
    if look == "frame":
        fw, fh = sw * 0.78, sh_ * 0.72
        r = fh * 0.2
        _tube(doc, "Sign", _frame_path(cx - fw / 2, sy + (sh_ - fh) / 2, fw, fh, r, w * 2), w, tube, core, scr)
        cap = fh * (0.52 if len(word) <= 3 else 0.42)
        tx, ty, tw = cx, sy + sh_ / 2, fw * 0.8
    else:
        cap, tx, ty, tw = sh_ * 0.4, cx, sy + sh_ * (0.44 if look == "warning" else 0.5), sw * 0.8
    shapes = _F.text(font, word, tx, ty, cap, tw, "#FFFFFF", keep_case=True)[0]
    for sh in shapes:
        doc.add("Sign faces", Shape(sh.path, fill=mix(scr, tube, 0.5), evenodd=True))
    for sh in shapes:
        _tube(doc, "Sign", sh.path, w, tube, core, scr)
    if look == "warning":                                   # a blocked-site bar under the sign
        by = sy + sh_ * 0.76
        doc.add("Sign", Shape(rounded_rect(cx - sw * 0.3, by, sw * 0.6, sh_ * 0.1, sh_ * 0.05), fill=mix(scr, tube, 0.35)))
        t = _F.text("montserrat_bold", "ADULT CONTENT BLOCKED" if rng.random() < 0.5 else "ADULTS ONLY",
                    cx, by + sh_ * 0.05, sh_ * 0.04, sw * 0.5, mix(core, "#FFFFFF", 0.5))[0]
        for sh in t:
            doc.add("Sign", sh)
    if rng.random() < 0.5:                                  # webcam dot
        doc.add("Laptop", Shape(circle(cx, sy - lid * 0.5, lid * 0.18), fill="#24262E"))
    return doc, {"kind": "background", "style": "adult_laptop", "subject": f"Laptop Screen with Glowing {word} Neon Sign, Adult Content Concept",
                 "motifs": ["laptop", "neon sign", word.lower(), "glowing screen"],
                 "tags": ["adult content", "adult", word.lower(), "internet", "parental control", "online safety", "neon", "laptop",
                          "website", "censorship"],
                 "colors": [tube, core], "bg": bg, "size_class": "large_digital", "tech": True}


# --------------------------------------------------------------------- globe at night with a network of alerts
HOTSPOTS = [(10, 50, 14), (-0, 52, 6), (77, 23, 10), (-82, 38, 12), (-118, 35, 5), (114, 31, 12), (137, 36, 5), (127, 37, 3),
            (-46, -23, 6), (7, 7, 6), (31, 29, 4), (37, 56, 5), (28, -26, 4), (-99, 20, 5), (51, 32, 5), (46, 25, 4)]


def _lock_icon(doc, layer, x, y, r, col, bg, kind):
    for k, a in ((2.2, 0.12), (1.6, 0.22)):
        doc.add(layer, Shape(circle(x, y, r * k * 0.6), fill=mix(bg, col, a)))
    doc.add(layer, Shape(circle(x, y, r), stroke=col, width=r * 0.14))
    if kind == "warn":
        doc.add(layer, Shape(polygon([(x, y - r * 0.55), (x + r * 0.52, y + r * 0.38), (x - r * 0.52, y + r * 0.38)]), fill=col))
        doc.add(layer, Shape(rect(x - r * 0.05, y - r * 0.2, r * 0.1, r * 0.32), fill=bg))
        doc.add(layer, Shape(circle(x, y + r * 0.22, r * 0.06), fill=bg))
        return
    bw, bh = r * 0.78, r * 0.55
    by = y - r * 0.08
    sh = Path()
    lift = r * 0.16 if kind == "open" else 0
    sx = x - bw * 0.28
    sh.M(sx, by).L(sx, by - r * 0.15 - lift).C(sx, by - r * 0.52 - lift, x + bw * 0.28, by - r * 0.52 - lift, x + bw * 0.28, by - r * 0.15 - lift)
    if kind != "open":
        sh.L(x + bw * 0.28, by)
    doc.add(layer, Shape(sh, stroke=col, width=r * 0.13, cap="butt"))
    doc.add(layer, Shape(rounded_rect(x - bw / 2, by, bw, bh, r * 0.08), fill=col))
    doc.add(layer, Shape(circle(x, by + bh * 0.42, r * 0.08), fill=bg))


def cyber_globe(rng, W, H, pal):
    from .worldshapes import countries
    from .worldmask import land
    s = min(W, H)
    sky0, sky1 = rng.choice([("#05061A", "#2A1550"), ("#03081C", "#14285A"), ("#07040F", "#3A1240"), ("#020A12", "#0B3348")])
    doc = Doc(W, H, sky0)
    theme = rng.choice(["breach", "breach", "secure", "mixed", "warn"])
    net = {"breach": "#FF3048", "secure": "#38E8FF", "mixed": "#FF3048", "warn": "#FFB020"}[theme]
    side = rng.choice([-1, 1])
    R = s * rng.uniform(0.5, 0.64)
    cx = W * (0.5 + side * rng.uniform(-0.18, -0.02)) if W > H else W * 0.5
    cy = H * rng.uniform(0.58, 0.72)
    _radial(doc, W, H, W * (0.5 - side * 0.3), H * 0.1, sky1, sky0, sq=0.9, layer="Space")
    for _ in range(int(380 * (W * H) / 2e6) + 120):           # stars
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if math.hypot(x - cx, y - cy) < R * 1.03:
            continue
        rr = s * rng.choice([0.0007, 0.0009, 0.0012, 0.002])
        doc.add("Stars", Shape(circle(x, y, rr), fill=mix(sky0, "#FFFFFF", rng.uniform(0.35, 1.0))))
    lon0 = rng.choice([15, 30, 60, 100, 120, -80, -95, -55])
    lat0 = math.radians(rng.uniform(15, 32))
    l0 = math.radians(lon0)

    def proj(lon, lat):
        lo, la = math.radians(lon) - l0, math.radians(lat)
        x = math.cos(la) * math.sin(lo)
        y = math.cos(lat0) * math.sin(la) - math.sin(lat0) * math.cos(la) * math.cos(lo)
        z = math.sin(lat0) * math.sin(la) + math.cos(lat0) * math.cos(la) * math.cos(lo)
        return cx + x * R, cy - y * R, z
    ocean = mix(sky0, "#1B3A8A", 0.55)
    for k in range(8, 0, -1):                                  # atmosphere halo
        doc.add("Atmosphere", Shape(circle(cx, cy, R * (1 + 0.012 * k)), fill=mix(sky0, "#9CC8FF", 0.06 + 0.05 * (8 - k))))
    doc.add("Globe", Shape(circle(cx, cy, R), fill=ocean))
    lx, ly = cx - side * R * 0.25, cy - R * 0.45                # lit from the upper side
    dx_, dy_ = (lx - cx) / R, (ly - cy) / R
    dn = math.hypot(dx_, dy_) or 1
    for k in range(1, 11):                                     # light gathers towards the lit side, always inside the globe
        t = k / 11
        doc.add("Globe", Shape(circle(cx + dx_ / dn * R * 0.42 * t, cy + dy_ / dn * R * 0.42 * t, R * (1 - 0.88 * t)),
                               fill=mix(ocean, "#5E7BD6", 0.04 + 0.035 * k)))
    landc = mix(ocean, "#A9BCEB", 0.36)
    for _iso, _c, _n, rings in countries():
        for ring in rings:
            pts, vis = [], 0
            for lon, lat in ring:
                x, y, z = proj(lon, lat)
                if z > 0:
                    vis += 1
                    pts.append((x, y))
                else:                                          # pull hidden points onto the horizon
                    d = math.hypot(x - cx, y - cy) or 1
                    pts.append((cx + (x - cx) / d * R, cy + (y - cy) / d * R))
            if vis >= 2 and len(pts) > 2:
                doc.add("Land", Shape(polygon(pts), fill=landc))
    lights = []
    st = 0.9 if s < 1800 else 0.7
    lat = -55.0
    while lat < 72:
        lon = -180.0
        while lon < 180:
            jl, ja = lon + rng.uniform(-0.4, 0.4), lat + rng.uniform(-0.4, 0.4)
            if land(jl, ja):
                x, y, z = proj(jl, ja)
                if z > 0.05:
                    heat = sum(w * math.exp(-((jl - hl) ** 2 + (ja - ha) ** 2) / 60) for hl, ha, w in HOTSPOTS)
                    if rng.random() < 0.012 + min(0.7, 0.07 * heat):
                        lights.append((x, y, z, heat))
            lon += st
        lat += st
    for x, y, z, heat in lights:
        rr = s * 0.0016 * (0.6 + 0.4 * z) * rng.uniform(0.6, 1.4)
        doc.add("City lights", Shape(circle(x, y, rr * 2.4), fill=mix(landc, "#FFE2A8", 0.25)))
    for x, y, z, heat in lights:
        rr = s * 0.0016 * (0.6 + 0.4 * z) * rng.uniform(0.6, 1.4)
        doc.add("City lights", Shape(circle(x, y, rr), fill=mix("#FFD48A", "#FFFFFF", min(1, heat / 10))))
    for k, (ww, a) in enumerate(((0.016, 0.16), (0.007, 0.4), (0.0022, 0.85))):  # bright rim
        doc.add("Rim", Shape(circle(cx, cy, R), stroke=mix(ocean, "#DDEBFF", a), width=s * ww))
    # network: nodes on bright land and out in space, each joined to its nearest neighbours
    nodes = []
    hot = sorted(lights, key=lambda t: -t[3])[:400]
    for _ in range(rng.randint(10, 15)):
        if hot:
            x, y, z, _h = rng.choice(hot)
            if all(math.hypot(x - a, y - b) > s * 0.1 for a, b in nodes):
                nodes.append((x, y))
    tries = 0
    while len(nodes) < 26 and tries < 400:
        tries += 1
        x, y = rng.uniform(-0.05, 1.05) * W, rng.uniform(-0.05, 1.0) * H
        if all(math.hypot(x - a, y - b) > s * 0.13 for a, b in nodes):
            nodes.append((x, y))
    edges = set()
    for i, (x, y) in enumerate(nodes):
        near = sorted(range(len(nodes)), key=lambda j: math.hypot(nodes[j][0] - x, nodes[j][1] - y))[1:4]
        for j in near:
            edges.add((min(i, j), max(i, j)))
    for i, j in edges:
        (x0, y0), (x1, y1) = nodes[i], nodes[j]
        doc.add("Network", Shape(Path().M(x0, y0).L(x1, y1), stroke=mix(sky0, net, 0.75), width=s * 0.0017))
    for x, y in nodes:
        doc.add("Network", Shape(circle(x, y, s * 0.006), fill=mix(sky0, net, 0.3)))
        doc.add("Network", Shape(circle(x, y, s * 0.0025), fill=mix(net, "#FFFFFF", 0.5)))
    icons = rng.sample(nodes, int(len(nodes) * rng.uniform(0.55, 0.8)))
    for x, y in icons:
        if theme == "breach":
            kind, col = "open", net
        elif theme == "secure":
            kind, col = "closed", net
        elif theme == "warn":
            kind, col = "warn", net
        else:
            kind, col = ("open", "#FF3048") if rng.random() < 0.3 else ("closed", "#38E8FF")
        _lock_icon(doc, "Alerts", x, y, s * rng.uniform(0.022, 0.034), col, sky0, kind)
    subj = {"breach": "Global Cyber Attack: Earth at Night with Unlocked Padlocks on a Network",
            "secure": "Secure Global Network: Earth at Night with Padlocks",
            "mixed": "Earth at Night with Locked and Breached Network Nodes",
            "warn": "Earth at Night with Network Security Warnings"}[theme]
    return doc, {"kind": "background", "style": "cyber_globe", "subject": subj,
                 "motifs": ["planet earth", "city lights", "network", "padlock", "space"],
                 "tags": ["cyber attack", "cyber security", "global network", "data breach", "hacking", "earth", "internet",
                          "connectivity", "security", "technology"],
                 "colors": [net, landc], "bg": sky0, "size_class": "large_digital", "tech": True}


# --------------------------------------------------------------------- keycaps with dotted glyphs, shallow focus
KEYS = [("#2A1F8E", "#5B2BC8", "#3FE6FF", "#FF9A3C"), ("#141A5A", "#2B48C8", "#5CF2FF", "#FFB02E"),
        ("#0B2238", "#13507A", "#4DFFC9", "#FF5A7A"), ("#26103A", "#6A1F8A", "#FF6AD5", "#FFD166"),
        ("#101418", "#2A3440", "#58FF8A", "#FF4D4D")]


def _dot_glyph(kind):
    """Dots along the outline of a 0 / 1 / 8 digit or a padlock, in a unit box (-0.5..0.5)."""
    if kind in "0158":
        pts = []
        for g in _glyph(kind):
            for sp in subpaths(g.path, 8):
                # resample to equal spacing
                L = [0.0]
                for a, b in zip(sp, sp[1:]):
                    L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
                n = max(3, int(L[-1] / 11))
                j = 0
                for k in range(n):
                    t = L[-1] * k / n
                    while j < len(L) - 2 and L[j + 1] < t:
                        j += 1
                    seg = (L[j + 1] - L[j]) or 1
                    f = (t - L[j]) / seg
                    a, b = sp[j], sp[j + 1]
                    pts.append(((a[0] + (b[0] - a[0]) * f) / 150, (a[1] + (b[1] - a[1]) * f) / 150))
        return pts, None
    return None, kind


def key_grid(rng, W, H, pal):
    kb, kt, glow, warm = rng.choice(KEYS)
    bg = shade(kb, -0.55)
    doc = Doc(W, H, bg)
    s = min(W, H)
    rot = math.radians(rng.choice([-24, -16, -8, 8, 16]))
    pit = math.radians(rng.uniform(42, 58))
    dist = rng.uniform(6.0, 7.5)
    f = W * rng.uniform(0.75, 0.95)
    sz, gap, hk = 1.0, 0.12, 0.2

    def P(u, v, h):
        x = u * math.cos(rot) - v * math.sin(rot)
        y = u * math.sin(rot) + v * math.cos(rot)
        depth = dist - y * math.sin(pit) + h * 0.0
        Y = y * math.cos(pit) - h
        return W / 2 + x * f / depth, H * 0.5 + Y * f / depth, depth
    focus = dist + rng.uniform(-0.6, 0.6)
    dof = rng.uniform(0.5, 0.8)
    keys = []
    for j in range(-9, 10):
        for i in range(-11, 12):
            u, v = i * (sz + gap), j * (sz + gap)
            x, y, d = P(u, v, 0)
            if not (-s * 0.25 < x < W + s * 0.25 and -s * 0.25 < y < H + s * 0.25) or d < 2.0:
                continue
            keys.append((d, u, v))
    keys.sort(key=lambda t: -t[0])
    glyphs = ["0", "1", "1", "0", "lock", "8", "5"]
    for d, u, v in keys:
        blur = min(1.0, abs(d - focus) * dof)
        near = max(0.0, min(1.0, (dist + 2 - d) / 4))
        top = mix(mix(kb, kt, 0.35 + 0.55 * near), mix(kb, kt, 0.6), blur * 0.6)
        side = shade(top, -0.45)
        h0, h1, ins = 0.0, hk, 0.09
        base = [(u, v), (u + sz, v), (u + sz, v + sz), (u, v + sz)]
        topq = [(u + ins, v + ins), (u + sz - ins, v + ins), (u + sz - ins, v + sz - ins), (u + ins, v + sz - ins)]
        B = [P(a, b, h0)[:2] for a, b in base]
        T = [P(a, b, h1)[:2] for a, b in topq]
        lay = "Keys far" if d > focus else "Keys near"
        if blur > 0.25:                                     # soft edge for out-of-focus keys
            doc.add(lay, Shape(polygon(B), fill=mix(bg, side, 0.6), stroke=mix(bg, side, 0.45), width=s * 0.012 * blur))
        for a in range(4):                                  # side walls, back ones first (they are hidden anyway)
            q = [B[a], B[(a + 1) % 4], T[(a + 1) % 4], T[a]]
            doc.add(lay, Shape(polygon(q), fill=shade(side, -0.1 * (a % 2))))
        doc.add(lay, Shape(polygon(T), fill=top))
        if blur < 0.3:
            doc.add(lay, Shape(polygon(T + T[:1], closed=False), stroke=mix(top, glow, 0.35), width=s * 0.0015))
        g = rng.choice(glyphs)
        col = warm if (g == "lock" and rng.random() < 0.35) else glow
        cu, cv = u + sz / 2, v + sz / 2
        gl = mix(top, col, 1.0 - 0.45 * blur)
        dots, icon = _dot_glyph(g)
        scale = 0.55
        px = lambda a, b: P(cu + a * scale, cv + b * scale, h1)[:2]
        dpx = f / d
        if blur > 0.3:                                      # a soft blob of light under a blurred glyph
            gx, gy = P(cu, cv, h1)[:2]
            for k in range(4):
                doc.add(lay, Shape(ellipse(gx, gy, dpx * 0.3 * (1 - 0.18 * k), dpx * 0.3 * math.cos(pit) * (1 - 0.18 * k)),
                                   fill=mix(top, col, 0.12 + 0.1 * k * blur)))
        if dots:
            rr = dpx * (0.022 + 0.03 * blur)
            for a, b in dots:
                x, y = px(a, b)
                doc.add(lay, Shape(ellipse(x, y, rr, rr * (0.55 + 0.45 * math.cos(pit))), fill=gl))
        else:                                               # padlock, a solid glyph
            body = [px(-0.32, -0.02), px(0.32, -0.02), px(0.32, 0.42), px(-0.32, 0.42)]
            doc.add(lay, Shape(polygon(body), fill=gl))
            arcp = [px(0.2 * math.cos(t), -0.02 - 0.3 * math.sin(t) - (0.05 if t else 0)) for t in [math.pi * k / 12 for k in range(13)]]
            doc.add(lay, Shape(polygon(arcp, closed=False), stroke=gl, width=dpx * 0.07, cap="butt"))
            hx, hy = px(0, 0.17)
            doc.add(lay, Shape(circle(hx, hy, dpx * 0.04), fill=top))
    return doc, {"kind": "background", "style": "key_grid", "subject": "Keyboard Keys with Binary Code and Padlock Icons",
                 "motifs": ["keycaps", "binary digits", "padlock", "depth of field"],
                 "tags": ["cyber security", "encryption", "password", "keyboard", "binary code", "data protection", "privacy",
                          "technology", "digital"],
                 "colors": [kt, glow, warm], "bg": bg, "size_class": "large_digital", "tech": True}


CYBER = {"flag_code": flag_code, "cyber_globe": cyber_globe, "key_grid": key_grid, "adult_laptop": adult_laptop}
CYBER_STYLES = {"flag_code": "Country flag made of binary code", "cyber_globe": "Earth at night with network and padlock alerts",
                "key_grid": "Keyboard keys with dotted binary and padlocks", "adult_laptop": "Laptop with red neon XXX / 18+ sign"}
NEON_STYLES = {"neon_sign": "Neon tube sign (XXX, OPEN, BAR...)"}
NEON_GEN = {"neon_sign": neon_sign}
