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

# ---------------------------------------------------------------- flags (geometry in pixels of the whole canvas)
BLACK = "#4B4B4B"   # black parts show as dark grey code on the black background
RED, WHITE, BLUE, GREEN, YEL = "#E8283A", "#FFFFFF", "#2A5FD8", "#14A85A", "#FFD21F"


def _starp(cx, cy, r, rot=-math.pi / 2, k=0.382):
    return [(cx + (r if i % 2 == 0 else r * k) * math.cos(rot + i * math.pi / 5),
             cy + (r if i % 2 == 0 else r * k) * math.sin(rot + i * math.pi / 5)) for i in range(10)]


def _pip(x, y, pts):
    inside = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
            inside = not inside
        j = i
    return inside


def _hstripes(cols, weights=None):
    w = weights or [1] * len(cols)
    tot = sum(w)
    edges = [sum(w[:i + 1]) / tot for i in range(len(w))]
    return lambda x, y, W, H: cols[next(i for i, e in enumerate(edges) if y / H <= e + 1e-9) if y < H else -1]


def _vstripes(cols):
    return lambda x, y, W, H: cols[min(len(cols) - 1, max(0, int(x / W * len(cols))))]


def _flag(name, W, H):
    """(colour at a point, emblem overlays [(points, colour)]) for a flag stretched over the canvas."""
    over = []
    if name in FLAGS_H:
        cols, wts = FLAGS_H[name]
        return _hstripes(cols, wts), over
    if name in FLAGS_V:
        return _vstripes(FLAGS_V[name]), over
    if name in NORDIC:
        field, cross, inner = NORDIC[name]
        def f(x, y, W, H, field=field, cross=cross, inner=inner):
            cx_, t = W * 0.36, H * 0.17
            dx, dy = abs(x - cx_), abs(y - H / 2)
            if inner and (dx < t * 0.45 or dy < t * 0.45):
                return inner
            return cross if (dx < t or dy < t) else field
        return f, over
    if name == "Switzerland":
        def f(x, y, W, H):
            dx, dy = abs(x - W / 2), abs(y - H / 2)
            a, b = H * 0.1, H * 0.31
            return WHITE if (dx < a and dy < b) or (dy < a and dx < b) else RED
        return f, over
    if name == "United Kingdom":
        L = math.hypot(W, H)
        def f(x, y, W, H):
            dx, dy = abs(x - W / 2), abs(y - H / 2)
            if dx < H * 0.067 or dy < H * 0.067:
                return RED
            if dx < H * 0.11 or dy < H * 0.11:
                return WHITE
            d1 = abs(y * W - x * H) / L
            d2 = abs((H - y) * W - x * H) / L
            if min(d1, d2) < H * 0.035:
                return RED
            if min(d1, d2) < H * 0.09:
                return WHITE
            return "#1F3FA8"
        return f, over
    if name == "United States":
        cw, ch = W * 0.4, H * 7 / 13
        def f(x, y, W, H):
            if x < cw and y < ch:
                return "#2A47B8"
            return RED if int(y / H * 13) % 2 == 0 else WHITE
        for r in range(9):
            n = 6 if r % 2 == 0 else 5
            for c in range(n):
                sx = cw * (c * 2 + (1 if r % 2 == 0 else 2)) / 12
                sy = ch * (r + 1) / 10
                over.append((_starp(sx, sy, ch * 0.036), WHITE))
        return f, over
    if name == "Greece":
        cs = H * 5 / 9
        def f(x, y, W, H):
            if x < cs and y < cs:
                t = H / 18
                return WHITE if abs(x - cs / 2) < t or abs(y - cs / 2) < t else "#1E5FC8"
            return "#1E5FC8" if int(y / H * 9) % 2 == 0 else WHITE
        return f, over
    if name == "Czech Republic":
        def f(x, y, W, H):
            if x < W * 0.5 * (1 - abs(y - H / 2) / (H / 2)):
                return "#2A55C8"
            return WHITE if y < H / 2 else RED
        return f, over
    if name in ("China", "Vietnam"):
        if name == "China":
            big = _starp(W * 0.2, H * 0.3, H * 0.17)
            small = [_starp(W * 0.2 + H * dx, H * 0.3 + H * dy, H * 0.06, math.atan2(-dy, -dx)) for dx, dy in
                     ((0.33, -0.17), (0.4, -0.05), (0.4, 0.1), (0.33, 0.22))]
            stars = [big] + small
        else:
            stars = [_starp(W / 2, H / 2, H * 0.3)]
        def f(x, y, W, H, stars=stars):
            return YEL if any(_pip(x, y, s) for s in stars) else RED
        over += [(s, YEL) for s in stars]
        return f, over
    if name == "Turkey":
        cx_, cy_ = W * 0.36, H / 2
        st = _starp(W * 0.36 + H * 0.33, H / 2, H * 0.12, 0)
        def f(x, y, W, H):
            if math.hypot(x - cx_, y - cy_) < H * 0.25 and math.hypot(x - cx_ - H * 0.065, y - cy_) > H * 0.2:
                return WHITE
            return WHITE if _pip(x, y, st) else RED
        R1, R2, d = H * 0.25, H * 0.2, H * 0.065
        a1, a2 = math.radians(36.2), math.radians(47.2)
        cres = [(cx_ + R1 * math.cos(a1 + (math.tau - 2 * a1) * k / 40), cy_ + R1 * math.sin(a1 + (math.tau - 2 * a1) * k / 40)) for k in range(41)]
        cres += [(cx_ + d + R2 * math.cos(-a2 - (math.tau - 2 * a2) * k / 40), cy_ + R2 * math.sin(-a2 - (math.tau - 2 * a2) * k / 40)) for k in range(41)]
        over += [(st, WHITE), (cres, WHITE)]
        return f, over
    if name == "India":
        base = _hstripes(["#FF9933", WHITE, "#138808"])
        def f(x, y, W, H):
            d = math.hypot(x - W / 2, y - H / 2)
            if H * 0.11 < d < H * 0.135 or d < H * 0.025:
                return "#2050C0"
            return base(x, y, W, H)
        ring = [(W / 2 + H * 0.123 * math.cos(a * math.tau / 48), H / 2 + H * 0.123 * math.sin(a * math.tau / 48)) for a in range(48)]
        over.append((ring, "#3A70E0"))
        for k in range(24):
            a = k * math.tau / 24
            over.append(([(W / 2, H / 2), (W / 2 + H * 0.11 * math.cos(a), H / 2 + H * 0.11 * math.sin(a))], "#3A70E0"))
        return f, over
    if name == "Brazil":
        def f(x, y, W, H):
            d = math.hypot(x - W / 2, y - H / 2)
            if d < H * 0.25:
                band = math.hypot(x - W / 2 + H * 0.06, y - H / 2 + H * 0.55)
                return WHITE if H * 0.62 < band < H * 0.68 else "#2A3FA8"
            if abs(x - W / 2) / (W * 0.42) + abs(y - H / 2) / (H * 0.4) < 1:
                return YEL
            return "#12A050"
        return f, over
    if name in DISCS:
        field, disc, off = DISCS[name]
        def f(x, y, W, H, field=field, disc=disc, off=off):
            return disc if math.hypot(x - W * off, y - H / 2) < H * 0.3 else field
        return f, over
    raise KeyError(name)


FLAGS_H = {"Germany": ([BLACK, "#DD0000", "#FFCE00"], None), "Russia": ([WHITE, "#1C57D8", RED], None),
           "Netherlands": ([RED, WHITE, "#2F5FC0"], None), "Hungary": ([RED, WHITE, "#4F9A5E"], None),
           "Austria": ([RED, WHITE, RED], None), "Bulgaria": ([WHITE, "#11B07E", RED], None),
           "Estonia": (["#2A8BE8", BLACK, WHITE], None), "Lithuania": (["#FDB913", "#139A5E", RED], None),
           "Ukraine": (["#1E6FE0", "#FFD700"], None), "Poland": ([WHITE, "#E8203F"], None),
           "Indonesia": ([RED, WHITE], None), "Colombia": (["#FCD116", "#2A4FC0", RED], [2, 1, 1]),
           "Argentina": (["#74ACDF", WHITE, "#74ACDF"], None), "Thailand": ([RED, WHITE, "#2A3FA8", WHITE, RED], [1, 1, 2, 1, 1]),
           "Yemen": ([RED, WHITE, BLACK], None), "Sierra Leone": (["#2BC060", WHITE, "#2A7BE0"], None)}
FLAGS_V = {"France": ["#2A63D8", WHITE, "#EF4135"], "Italy": ["#12A850", WHITE, "#E0313E"],
           "Ireland": ["#1FB070", WHITE, "#FF8A3E"], "Belgium": [BLACK, "#FDDA24", "#EF3340"],
           "Romania": ["#2A55C8", "#FCD116", "#E0283A"], "Nigeria": ["#12A860", WHITE, "#12A860"],
           "Mali": ["#1BBF6A", "#FCD116", RED], "Peru": [RED, WHITE, RED]}
NORDIC = {"Sweden": ("#1E6FD0", "#FECC00", None), "Finland": (WHITE, "#1E4FB8", None), "Denmark": (RED, WHITE, None),
          "Norway": (RED, WHITE, "#1E3F98"), "Iceland": ("#1E4FB8", WHITE, RED)}
DISCS = {"Japan": (WHITE, "#E8243A", 0.5), "Bangladesh": ("#12A060", "#F0384A", 0.45), "Palau": ("#2AA8F0", "#FFDE00", 0.45)}
FLAG_NAMES = (list(FLAGS_H) + list(FLAGS_V) + list(NORDIC) + ["Switzerland", "United Kingdom", "United States", "Greece",
              "Czech Republic", "China", "Vietnam", "Turkey", "India", "Brazil"] + list(DISCS))
POPULAR = ["United States", "United Kingdom", "China", "Germany", "France", "Russia", "Ukraine", "India", "Japan", "Brazil",
           "Italy", "Turkey"]


def flag_code(rng, W, H, pal):
    name = rng.choice(POPULAR) if rng.random() < 0.45 else rng.choice(FLAG_NAMES)
    colf, over = _flag(name, W, H)
    bg = rng.choice(["#000000", "#03040A", "#050505"])
    doc = Doc(W, H, bg)
    s = min(W, H)
    look = rng.choice(["rows", "rows", "wave", "wave", "dissolve", "rain"])
    amp = s * rng.uniform(0.035, 0.06) if look == "wave" else 0.0
    lam = W * rng.uniform(0.55, 0.9)
    ph = rng.uniform(0, math.tau)
    fade_side = rng.choice([-1, 1])

    def wave(x, y):
        """Where flag point (x, y) lands, the slope there and how lit it is."""
        if not amp:
            return x, y, 0.0, 1.0
        k = 0.35 + 0.65 * x / W                                  # the free end waves more
        a = math.tau * x / lam + ph
        return x, y + amp * k * math.sin(a), math.atan(amp * k * math.tau / lam * math.cos(a)), 0.72 + 0.28 * math.sin(a + 0.9)

    def lit(x, y):
        """Overall brightness: a soft vignette, and for 'dissolve' a fade to one side."""
        v = 1.0 - 0.35 * (math.hypot((x - W / 2) / W, (y - H / 2) / H) * 1.6) ** 2
        if look == "dissolve":
            t = x / W if fade_side > 0 else 1 - x / W
            v *= max(0.0, min(1.0, 1.25 - t * 1.1))
        return max(0.0, v)

    def edge(x, y, d):
        """True near a border between two colours: left dark, so stripes and emblems read clearly."""
        c = colf(x, y, W, H)
        return any(colf(min(W - 1, max(0, x + ax)), min(H - 1, max(0, y + ay)), W, H) != c
                   for ax, ay in ((0, -d), (0, d), (-d, 0), (d, 0)))

    def glyph(layer, ch, x, y, size, col, soft, ang):
        X, Y, slope, light = wave(x, y)
        col = mix(bg, col, light)
        if soft:
            k = size / 100
            ca, sa = math.cos(ang + slope), math.sin(ang + slope)
            for g in _glyph(ch):
                p = g.path.map(lambda px, py: (X + (px * 0.9 * ca - py * sa) * k, Y + (px * 0.9 * sa + py * ca) * k))
                doc.add(layer, Shape(p, fill=col, stroke=col, width=size * soft, evenodd=g.evenodd))
        else:
            _put(doc, layer, ch, X, Y, size, ang + slope, col, sx=0.9)

    # a faint flag behind the code (and dim emblem fills) so thin crosses and small emblems still read
    st = s * 0.012
    for j in range(int(H / st) + 1):
        y0_, y1_ = j * st, min(H, (j + 1) * st + 0.5)
        x = 0.0
        while x < W:
            c = colf(x, (y0_ + y1_) / 2, W, H)
            x1 = x
            while x1 < W and x1 - x < W / 30 and colf(min(W - 1, x1), (y0_ + y1_) / 2, W, H) == c:
                x1 += st
            x1 = min(W, x1)
            q = [wave(x, y0_)[:2], wave((x + x1) / 2, y0_)[:2], wave(x1, y0_)[:2], wave(x1, y1_)[:2], wave((x + x1) / 2, y1_)[:2], wave(x, y1_)[:2]]
            doc.add("Flag", Shape(polygon(q), fill=mix(bg, c, 0.09 * lit((x + x1) / 2, y0_) * wave(x, y0_)[3])))
            x = x1
    for pts, c in over:
        if len(pts) > 2 and not (c == WHITE and name == "United States"):
            doc.add("Emblem fill", Shape(polygon([wave(x, y)[:2] for x, y in pts]), fill=mix(bg, c, 0.4 * lit(*pts[0]))))
    if look != "rain":
        base = s * rng.uniform(0.02, 0.026)
        # back: big soft blurred digits in long runs
        for _ in range(int(18 * H / s) + 10):
            y = rng.uniform(0, H)
            size = base * rng.uniform(2.6, 4.2)
            x = rng.uniform(-0.2, 0.8) * W
            x1 = x + rng.uniform(0.2, 0.7) * W
            while x < x1:
                if 0 <= x < W and rng.random() < 0.9:
                    c = colf(x, y, W, H)
                    glyph("Back", "1" if rng.random() < 0.55 else "0", x, y, size, mix(bg, c, 0.34 * lit(x, y)), 0.16, 0)
                x += size * 0.66
        # front: a tidy grid of rows, broken into runs, sizes varying a little per row; gaps at colour edges
        y = base * 0.7
        row = 0
        while y < H + base:
            size = base * rng.choice([0.8, 1.0, 1.0, 1.0, 1.35, 1.7])
            x = rng.uniform(-size, size)
            on = rng.random() < 0.85
            run = rng.randint(4, 40)
            bright_row = rng.uniform(0.75, 1.0)
            while x < W + size:
                run -= 1
                if run <= 0:
                    on = rng.random() < (0.85 if on else 0.7)
                    run = rng.randint(3, 40) if on else rng.randint(1, 8)
                if on and 0 <= x < W and 0 <= y < H and not edge(x, y, size * 0.42):
                    lv = lit(x, y)
                    if look == "dissolve" and rng.random() > lv * 1.3:
                        x += size * 0.68
                        continue
                    c = colf(x, y, W, H)
                    hot = rng.random() < 0.03
                    col = mix(bg, mix(c, "#FFFFFF", 0.55 if hot else 0.0), lv * bright_row * rng.uniform(0.85, 1.0))
                    glyph("Front" if size < base * 1.5 else "Middle", "1" if rng.random() < 0.55 else "0", x, y, size, col, 0, 0)
                x += size * 0.68
            y += size * 1.18
            row += 1
        if look == "dissolve":                                   # loose digits drifting off the fading side
            for _ in range(120):
                t = rng.random() ** 0.6
                x = W * (t if fade_side > 0 else 1 - t)
                y = rng.uniform(0, H)
                c = colf(min(W - 1, x), y, W, H)
                glyph("Drift", "1" if rng.random() < 0.5 else "0", x, y, base * rng.uniform(0.6, 1.3), mix(bg, c, rng.uniform(0.3, 0.9)), 0, 0)
    else:
        base = s * rng.uniform(0.018, 0.024)
        cols_ = int(W / (base * 0.8))
        for i in range(cols_):
            x = (i + 0.5) * W / cols_
            for _ in range(rng.randint(2, 4)):
                size = base * rng.choice([1, 1, 1, 1.4, 2.6])
                soft = 0.16 if size > base * 2 else 0
                y0 = rng.uniform(-0.3, 1.0) * H
                L = rng.randint(6, 30)
                for k in range(L):
                    yy = y0 + k * size * 1.12
                    if 0 <= yy < H and not edge(x, yy, size * 0.4):
                        f_ = (k + 1) / L
                        c = colf(x, yy, W, H)
                        col = mix(bg, mix(c, "#FFFFFF", 0.6 if k == L - 1 else 0), (0.35 if soft else 1.0) * (0.3 + 0.7 * f_) * lit(x, yy))
                        glyph("Back" if soft else "Front", "1" if rng.random() < 0.55 else "0", x, yy, size, col, soft, 0)
    for pts, c in over:                                          # emblems drawn crisp on top, following the wave
        q = [wave(x, y)[:2] for x, y in pts]
        closed = len(pts) > 2
        lv = lit(*pts[0])
        p = polygon(q, closed=closed)
        doc.add("Emblem glow", Shape(p, stroke=mix(bg, c, 0.3 * lv), width=s * 0.012))
        if closed and c == WHITE and name == "United States":     # small stars: solid
            doc.add("Emblem", Shape(p, fill=mix(bg, c, 0.9)))
        else:                                                    # bigger emblems: a bright outline, the code shows inside
            doc.add("Emblem", Shape(p, stroke=mix(c, "#FFFFFF", 0.25), width=s * 0.0035))
    cols_used = sorted({colf(x * W / 6 + 1, y * H / 6 + 1, W, H) for x in range(6) for y in range(6)} - {BLACK})
    motif = {"wave": "waving flag", "rain": "digital rain", "dissolve": "dissolving code"}.get(look, "code rows")
    return doc, {"kind": "background", "style": "flag_code", "subject": f"{name} Flag Made of Binary Code",
                 "motifs": [f"{name.lower()} flag", "binary code", motif],
                 "tags": ["cyber security", "cyber attack", "hacking", "binary code", "flag", name.lower(), "cyber warfare",
                          "national security", "data", "technology"],
                 "colors": cols_used[:4], "bg": bg, "size_class": "large_digital", "tech": True}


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
