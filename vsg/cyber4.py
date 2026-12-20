"""More dark cyber backgrounds:
- flag_code: a country flag written in rows of binary code (simple striped flags and disc flags, no emblems), with big
  soft out-of-focus digits behind sharp small ones;
- neon_sign: a glowing neon tube sign (XXX, OPEN, BAR, MOTEL...) in a rounded neon frame on a dark wall;
- cyber_globe: the Earth at night from space with city lights and a red network of nodes and padlock alerts;
- key_grid: glossy keycaps in perspective with dotted 0 / 1 / padlock glyphs and a shallow depth of field."""
import math
import zlib

from . import anim as _A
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
              "Czech Republic", "China", "Vietnam", "Turkey"] + list(DISCS))
POPULAR = ["United States", "United Kingdom", "China", "Germany", "France", "Russia", "Ukraine", "Japan",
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
    ph = rng.uniform(0, math.tau) + math.tau * (_A.t() or 0.0)      # videos: the wave travels once round per loop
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
        if _A.t() is not None and not amp:                       # videos of flat flags: a band of light sweeps across
            light *= 0.82 + 0.18 * _A.wave(1, -x / W - y / H * 0.3)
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
    elif _A.t() is not None:                                     # videos: real digital rain in the flag's colours
        from . import rain
        base = s * rng.uniform(0.018, 0.024)
        rain.draw(doc, _A.t(), W, H, base * 1.3, int(rng.random() * 1e9), lambda x, y: colf(min(W - 1, x), min(H - 1, y), W, H), bg,
                  chars="01", put=lambda d, layer, ch, x, y, size, col: _put(d, layer, ch, x - size * 0.3, y + size * 0.45, size, 0, col, sx=0.9),
                  layer="Front", skip=lambda x, y: edge(min(W - 1, x), min(H - 1, y), base * 0.5))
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
                live = _A.t() is not None
                period = H + L * size * 1.12 + size * 2               # videos: each strand falls one period per loop
                for k in range(L):
                    yy = y0 + k * size * 1.12
                    if live:
                        bit = rng.random() < 0.55                      # same choices on every frame
                        yy = (yy + _A.t() * period + L * size * 1.12 + size) % period - L * size * 1.12 - size
                    if 0 <= yy < H and not edge(x, yy, size * 0.4):
                        f_ = (k + 1) / L
                        c = colf(x, yy, W, H)
                        col = mix(bg, mix(c, "#FFFFFF", 0.6 if k == L - 1 else 0), (0.35 if soft else 1.0) * (0.3 + 0.7 * f_) * lit(x, yy))
                        glyph("Back" if soft else "Front", ("1" if bit else "0") if live else ("1" if rng.random() < 0.55 else "0"),
                              x, yy, size, col, soft, 0)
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


def _neon_on(key, faulty=False, order=0.0):
    """How lit a neon tube is at the current video time (1 = fully on; always 1 for still pictures). Each tube has its
    own fixed pattern of quick flickers per loop; a faulty one stutters more. In "power on" videos the sign starts dark,
    the tubes stutter to life one after another (order 0..1), stay lit, and go dark again just before the loop ends."""
    tt = _A.t()
    if tt is None:
        return 1.0
    import random
    r = random.Random(zlib.crc32(key.encode()))
    if _A.variant(["flicker", "power_on"]) == "power_on":
        on_at = 0.06 + 0.32 * order
        if tt < on_at:
            return 0.06
        if tt < on_at + 0.05:                                # the stutter as a tube strikes
            return 0.9 if int((tt - on_at) * 260 + r.random() * 3) % 3 else 0.15
        if tt > 0.9:                                         # everything powers down for the loop to start again
            return max(0.06, 1 - (tt - 0.9) / 0.06)
        return 0.96 + 0.04 * math.sin(math.tau * (3 * tt + r.random()))
    level = 0.94 + 0.06 * math.sin(math.tau * (3 * tt + r.random()))          # a soft hum
    for _ in range(r.randint(2, 4) + (4 if faulty else 0)):          # a few clear flickers per loop, more on a faulty tube
        t0, d = r.random(), r.uniform(0.01, 0.035 if faulty else 0.022)
        for rep in range(r.choice([1, 2, 2, 3])):
            a = t0 + rep * d * 1.8
            if a <= tt % 1.0 < a + d or a <= tt % 1.0 + 1 < a + d:
                level = min(level, r.uniform(0.08, 0.45))
    return level


def _tube(doc, layer, path, w, tube, core, bg, glow=1.0, on=1.0):
    """A neon tube: wide dim glow, tube colour, then a hot thin core; on < 1 dims it (flickering videos)."""
    if _A.t() is None:                                       # still pictures: the glow is drawn as soft rings
        for k, (ww, a) in enumerate(((7.0, 0.12), (4.2, 0.22), (2.4, 0.42))):
            doc.add(layer + " glow", Shape(path, stroke=mix(bg, tube, a * glow * on), width=w * ww))
    else:                                                    # videos: one soft halo; the video's bloom makes the real glow
        doc.add(layer + " glow", Shape(path, stroke=mix(bg, tube, 0.16 * glow * on), width=w * 5.0))
    off = mix(bg, tube, 0.3)
    doc.add(layer, Shape(path, stroke=mix(off, tube, on), width=w * 1.15))
    doc.add(layer, Shape(path, stroke=mix(off, core, on), width=w * 0.45))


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
    _tube(doc, "Frame", _frame_path(fx, fy, fw, fh, r, w * 2.2), w, ftube, fcore, bg, on=_neon_on(word + "frame" + ftube))
    if rng.random() < 0.5:                                  # a second, inner frame line
        i = w * 4.5
        doc.add("Frame", Shape(rounded_rect(fx + i, fy + i, fw - 2 * i, fh - 2 * i, max(1, r - i)), stroke=mix(bg, ftube, 0.55), width=w * 0.5))
    cap = fh * (0.5 if len(word) <= 5 else 0.36)
    shapes = _F.text(font, word, cx, cy + cap * 0.02, cap, fw * 0.8, "#FFFFFF", keep_case=True)[0]
    on_all = _neon_on(word + tube)
    bad = zlib.crc32((word + core).encode()) % max(1, len(shapes))          # one letter's tube is a bit faulty in videos
    if _A.t() is not None and _A.variant(["flicker", "power_on"]) == "power_on":
        ons = [_neon_on(word + str(i), order=i / max(1, len(shapes) - 1)) for i in range(len(shapes))]
    else:
        ons = [min(on_all, _neon_on(word + str(i), faulty=True)) if i == bad else on_all for i in range(len(shapes))]
    for sh, on in zip(shapes, ons):                          # letter faces lit by the tubes
        doc.add("Letter faces", Shape(sh.path, fill=mix(bg, tube, 0.5 * (0.55 + 0.45 * on)), evenodd=True))
    for sh, on in zip(shapes, ons):
        _tube(doc, "Letters", sh.path, w * (0.85 if font in ("pacifico", "lobster") else 1.0), tube, core, bg, on=on)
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
    for k in range(30):                                     # red light spilling onto the desk
        doc.add("Desk", Shape(ellipse(cx, desk_y + sw * 0.06, sw * (0.8 - 0.02 * k), sw * (0.12 - 0.003 * k)), fill=mix(bg, tube, 0.06 + 0.0083 * k)))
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
    lit = _neon_on(word + "lw" + tube, order=1.0)                     # videos: the screen's glow dips with the sign's flicker
    doc.add("Screen", Shape(rect(sx, sy, sw, sh_), fill=scr))
    for k in range(18):
        doc.add("Screen", Shape(ellipse(cx, sy + sh_ / 2, sw * 0.5 * (1 - k / 19), sh_ * 0.5 * (1 - k / 19)), fill=mix(scr, tube, (0.02 + 0.013 * k) * (0.4 + 0.6 * lit))))
    w = sw * 0.008
    look = rng.choice(["frame", "frame", "plain", "warning"])
    if look == "frame":
        fw, fh = sw * 0.78, sh_ * 0.72
        r = fh * 0.2
        _tube(doc, "Sign", _frame_path(cx - fw / 2, sy + (sh_ - fh) / 2, fw, fh, r, w * 2), w, tube, core, scr, on=_neon_on(word + "lf", order=0.0))
        cap = fh * (0.52 if len(word) <= 3 else 0.42)
        tx, ty, tw = cx, sy + sh_ / 2, fw * 0.8
    else:
        cap, tx, ty, tw = sh_ * 0.4, cx, sy + sh_ * (0.44 if look == "warning" else 0.5), sw * 0.8
    shapes = _F.text(font, word, tx, ty, cap, tw, "#FFFFFF", keep_case=True)[0]
    for sh in shapes:
        doc.add("Sign faces", Shape(sh.path, fill=mix(scr, tube, 0.5), evenodd=True))
    for sh in shapes:
        _tube(doc, "Sign", sh.path, w, tube, core, scr, on=_neon_on(word + "lw" + tube, order=1.0))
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
# (lon, lat, size) of big cities and dense regions, for the lights of the Earth at night
CITIES = [
    (-74, 40.7, 5), (-71, 42.3, 3), (-75.2, 40, 3), (-77, 38.9, 3), (-76.6, 39.3, 2), (-79.4, 43.7, 3), (-73.6, 45.5, 2),
    (-87.6, 41.9, 4), (-83, 42.3, 3), (-81.7, 41.5, 2), (-80, 40.4, 2), (-84.5, 39.1, 2), (-86.2, 39.8, 2), (-90.2, 38.6, 2),
    (-93.3, 45, 2), (-84.4, 33.7, 3), (-80.8, 35.2, 2), (-80.2, 25.8, 3), (-82.5, 28, 2), (-81.4, 28.5, 2), (-90.1, 30, 2),
    (-95.4, 29.8, 3), (-96.8, 32.8, 3), (-97.7, 30.3, 2), (-98.5, 29.4, 2), (-104.9, 39.7, 2), (-112, 33.5, 3), (-115.1, 36.2, 2),
    (-118.2, 34, 5), (-117.2, 32.7, 2), (-122.4, 37.8, 3), (-122.3, 47.6, 2), (-122.7, 45.5, 2), (-111.9, 40.8, 1),
    (-99.1, 19.4, 5), (-103.3, 20.7, 2), (-100.3, 25.7, 2), (-89.6, 21, 1), (-90.5, 14.6, 1), (-79.5, 9, 1), (-82.4, 23.1, 1),
    (-66.9, 10.5, 2), (-74.1, 4.6, 3), (-75.6, 6.2, 2), (-78.5, -0.2, 1), (-77, -12, 3), (-70.6, -33.4, 3), (-58.4, -34.6, 4),
    (-56.2, -34.9, 1), (-46.6, -23.5, 5), (-43.2, -22.9, 4), (-43.9, -19.9, 2), (-47.9, -15.8, 2), (-49.3, -25.4, 2),
    (-51.2, -30, 2), (-38.5, -12.9, 2), (-34.9, -8, 2), (-38.5, -3.7, 2), (-48.5, -1.4, 1), (-60, -3.1, 1),
    (-0.1, 51.5, 5), (-2.2, 53.5, 3), (-1.9, 52.5, 2), (-4.3, 55.9, 1), (-6.3, 53.3, 1), (2.35, 48.9, 5), (4.8, 45.8, 2),
    (5.4, 43.3, 2), (4.4, 50.8, 3), (4.9, 52.4, 3), (6.8, 51.2, 4), (7, 51.5, 4), (8.7, 50.1, 3), (11.6, 48.1, 3), (9.2, 48.8, 2),
    (13.4, 52.5, 3), (10, 53.6, 2), (14.4, 50.1, 2), (16.4, 48.2, 2), (19, 47.5, 2), (21, 52.2, 2), (19.9, 50.1, 1),
    (12.5, 41.9, 3), (9.2, 45.5, 4), (14.3, 40.9, 2), (-3.7, 40.4, 3), (2.2, 41.4, 3), (-9.1, 38.7, 2), (-5.98, 37.4, 1),
    (23.7, 38, 2), (26.1, 44.4, 2), (20.5, 44.8, 1), (28.9, 41, 4), (32.9, 39.9, 2), (30.5, 50.5, 2), (37.6, 55.8, 5),
    (30.3, 59.9, 3), (24.9, 60.2, 1), (18.1, 59.3, 1), (10.7, 59.9, 1), (12.6, 55.7, 1), (27.6, 53.9, 1), (49.1, 55.8, 1),
    (31.2, 30, 5), (29.9, 31.2, 2), (3.4, 6.5, 4), (7.5, 9.1, 1), (8.5, 12, 1), (-0.2, 5.6, 2), (-4, 5.3, 1), (-17.4, 14.7, 1),
    (36.8, -1.3, 2), (39.3, -6.8, 1), (38.7, 9, 1), (28, -26.2, 3), (18.4, -33.9, 2), (31, -29.9, 1), (15.3, -4.3, 2),
    (13.2, -8.8, 1), (-7.6, 33.6, 2), (3, 36.7, 2), (10.2, 36.8, 1), (13.2, 32.9, 1),
    (51.4, 35.7, 4), (44.4, 33.3, 2), (46.7, 24.7, 3), (39.2, 21.5, 2), (55.3, 25.3, 3), (54.4, 24.5, 2), (51.5, 25.3, 1),
    (47.9, 29.4, 1), (35.5, 33.9, 1), (34.8, 32.1, 2), (36.3, 33.5, 1), (44.5, 40.2, 1), (69.2, 41.3, 1), (59.6, 36.3, 1),
    (67, 24.9, 4), (74.3, 31.5, 4), (73, 33.7, 2), (77.2, 28.6, 5), (72.9, 19.1, 5), (88.4, 22.6, 4), (80.3, 13.1, 3),
    (77.6, 13, 3), (78.5, 17.4, 3), (72.6, 23, 2), (75.8, 26.9, 2), (80.9, 26.8, 2), (85.1, 25.6, 2), (73.9, 18.5, 2),
    (76.9, 8.5, 2), (79.9, 6.9, 1), (90.4, 23.8, 4), (85.3, 27.7, 1),
    (116.4, 39.9, 5), (117.2, 39.1, 3), (121.5, 31.2, 5), (120.2, 30.3, 3), (118.8, 32.1, 3), (113.3, 23.1, 5), (114.1, 22.5, 4),
    (114.3, 30.6, 3), (104.1, 30.7, 3), (106.5, 29.6, 3), (108.9, 34.3, 2), (113.6, 34.8, 3), (117, 36.7, 2), (120.4, 36.1, 2),
    (123.4, 41.8, 2), (126.6, 45.8, 2), (125.3, 43.9, 1), (112.9, 28.2, 2), (119.3, 26.1, 2), (102.7, 25, 1), (87.6, 43.8, 1),
    (127, 37.6, 5), (129, 35.2, 2), (139.7, 35.7, 6), (135.5, 34.7, 4), (136.9, 35.2, 3), (130.4, 33.6, 2), (141.4, 43.1, 1),
    (121.5, 25, 3), (120.3, 22.6, 2), (121, 14.6, 4), (106.7, 10.8, 3), (105.8, 21, 3), (100.5, 13.8, 4), (101.7, 3.1, 3),
    (103.8, 1.35, 3), (106.8, -6.2, 5), (112.7, -7.3, 3), (110.4, -7, 2), (107.6, -6.9, 2), (98.7, 3.6, 2), (96.2, 16.8, 2),
    (151.2, -33.9, 3), (145, -37.8, 3), (153, -27.5, 2), (115.9, -32, 1), (138.6, -34.9, 1), (174.8, -36.8, 1),
]


_CITY_CELLS = {}


def _near_cities(lon, lat):
    """Cities within about 30 degrees (farther ones add nothing visible to the glow), looked up in 10-degree cells."""
    if not _CITY_CELLS:
        for c in CITIES:
            _CITY_CELLS.setdefault((int(c[0] // 10), int(c[1] // 10)), []).append(c)
    i, j = int(lon // 10), int(lat // 10)
    out = []
    for di in range(-3, 4):
        for dj in range(-3, 4):
            out += _CITY_CELLS.get((i + di, j + dj), ())
    return out


def _crescent(cx, cy, R, ang, off, n=48):
    """The part of the disc (cx, cy, R) on the side `ang` that a same-size disc pushed `off` the other way doesn't cover."""
    off = max(1e-6, min(2 * R - 1e-6, off))
    phi = math.acos(off / (2 * R))
    pts = [(cx + R * math.cos(ang - phi + 2 * phi * k / n), cy + R * math.sin(ang - phi + 2 * phi * k / n)) for k in range(n + 1)]
    ox, oy = cx - math.cos(ang) * off, cy - math.sin(ang) * off
    pts += [(ox + R * math.cos(ang + phi - 2 * phi * k / n), oy + R * math.sin(ang + phi - 2 * phi * k / n)) for k in range(n + 1)]
    return pts


def _lock_icon(doc, layer, x, y, r, col, bg, kind):
    for k, a in ((1.75, 0.12), (1.45, 0.2), (1.22, 0.32)):
        doc.add(layer, Shape(circle(x, y, r * k), stroke=mix(bg, col, a), width=r * 0.3))
    doc.add(layer, Shape(circle(x, y, r), fill=mix(bg, col, 0.22), stroke=col, width=r * 0.13))
    if kind == "warn":
        doc.add(layer, Shape(polygon([(x, y - r * 0.55), (x + r * 0.52, y + r * 0.38), (x - r * 0.52, y + r * 0.38)]), fill=col))
        doc.add(layer, Shape(rect(x - r * 0.05, y - r * 0.2, r * 0.1, r * 0.32), fill=bg))
        doc.add(layer, Shape(circle(x, y + r * 0.22, r * 0.06), fill=bg))
        return
    if kind == "bug":
        doc.add(layer, Shape(ellipse(x, y + r * 0.08, r * 0.24, r * 0.32), fill=col))
        doc.add(layer, Shape(circle(x, y - r * 0.3, r * 0.14), fill=col))
        for k in (-1, 0, 1):
            for sd in (-1, 1):
                doc.add(layer, Shape(Path().M(x + sd * r * 0.2, y + k * r * 0.18).L(x + sd * r * 0.48, y + k * r * 0.24 - r * 0.06),
                                     stroke=col, width=r * 0.07))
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
    sky0, sky1, neb = rng.choice([("#04051A", "#241452", "#5B2A9A"), ("#02060F", "#0E2450", "#2A4FA0"),
                                  ("#060310", "#2E0E3E", "#8A2A7A"), ("#01070C", "#08303E", "#1F6F8A"),
                                 ("#0A0A0A", "#1E1E2E", "#4A4A6A"), ("#03120C", "#0B3B2A", "#1F8A5C"), ("#120404", "#3E0E14", "#9A2A3A")])
    doc = Doc(W, H, sky0)
    theme = rng.choice(["breach", "breach", "secure", "mixed", "warn", "bug", "network"])
    net = {"breach": "#FF2E4A", "secure": "#3AE6FF", "mixed": "#FF2E4A", "warn": "#FFB020", "bug": "#FF3A6A",
           "network": rng.choice(["#3AE6FF", "#FF5AC8", "#FFC24A"])}[theme]
    frame = rng.choice(["corner", "corner", "corner", "center", "rise"])
    side = rng.choice([-1, 1])
    if frame == "center":
        R, cx, cy = s * rng.uniform(0.36, 0.42), W / 2, H / 2
    elif frame == "rise":
        R = W * rng.uniform(0.55, 0.7)
        cx, cy = W / 2, H + R * rng.uniform(0.35, 0.55)
    else:
        R = s * rng.uniform(0.62, 0.8)
        cx, cy = W * (0.5 - side * rng.uniform(0.08, 0.2)), H * rng.uniform(0.62, 0.78)
    sun = math.atan2(-1, side * 1.0) if frame != "rise" else -math.pi / 2 + side * 0.4   # light comes from up and to one side
    # ---- space: a smooth glow, a band of faint stars, bright stars
    gx, gy = W * (0.5 + side * 0.32), H * 0.12
    _radial(doc, W, H, gx, gy, sky1, sky0, n=72, sq=0.9, layer="Space")
    Rg = max(math.hypot(gx - x, (gy - y) / 0.9) for x in (0, W) for y in (0, H)) * 1.02

    def sky_at(x, y):
        """The sky colour the backdrop gradient has at (x, y), so glows can fade into it without an edge."""
        return mix(sky1, sky0, min(1.0, math.hypot(x - gx, (y - gy) / 0.9) / Rg) ** 0.85)
    bx0, by0 = rng.uniform(0, W), 0
    bx1, by1 = rng.uniform(0, W), H
    nstar = int(1400 * (W * H) / 2e6) + 300
    twinkle = []
    for k in range(nstar):
        if k < nstar * 0.55:                                   # concentrated in the band
            t = rng.random()
            x = bx0 + (bx1 - bx0) * t + rng.gauss(0, s * 0.12)
            y = by0 + (by1 - by0) * t
        else:
            x, y = rng.uniform(0, W), rng.uniform(0, H)
        if math.hypot(x - cx, y - cy) < R * 1.04 or not (0 <= x <= W and 0 <= y <= H):
            continue
        big = rng.random() < 0.06
        rr = s * (rng.uniform(0.0016, 0.0026) if big else rng.uniform(0.0005, 0.0011))
        c = mix(sky0, rng.choice(["#FFFFFF", "#FFFFFF", "#CFE0FF", "#FFE6C8"]), rng.uniform(0.4, 1.0) if not big else 1.0)
        if big or rr > s * 0.0009:
            twinkle.append((x, y, rr, c))
        if big:
            doc.add("Stars", Shape(circle(x, y, rr * 3), fill=mix(sky0, c, 0.15)))
        doc.add("Stars", Shape(circle(x, y, rr), fill=c))
    # ---- the globe
    lon0 = rng.choice([10, 20, 35, 75, 105, 120, -80, -95, -50])
    lat0 = math.radians(rng.uniform(18, 35))
    l0 = math.radians(lon0)

    def proj(lon, lat):
        lo, la = math.radians(lon) - l0, math.radians(lat)
        x = math.cos(la) * math.sin(lo)
        y = math.cos(lat0) * math.sin(la) - math.sin(lat0) * math.cos(la) * math.cos(lo)
        z = math.sin(lat0) * math.sin(la) + math.cos(lat0) * math.cos(la) * math.cos(lo)
        return cx + x * R, cy - y * R, z
    halo = "#7FB2FF"
    base = sky_at(cx + math.cos(sun) * R * 1.04, cy + math.sin(sun) * R * 1.04)   # the sky just outside the sunlit edge
    for k in range(28, 0, -1):                                  # atmosphere glow, only on the sunlit side, fading into the sky
        t = k / 28
        e = R * 0.045 * t                                       # each glow touches the globe on the night side
        hx, hy = cx + math.cos(sun) * e, cy + math.sin(sun) * e
        doc.add("Atmosphere", Shape(circle(hx, hy, R + e), fill=mix(base, halo, 0.36 * (1 - t) ** 2.2)))
    ocean = mix(sky0, "#08122E", 0.85)
    doc.add("Globe", Shape(circle(cx, cy, R), fill=ocean))
    for k in range(24):                                          # day side: blue light along the sunlit limb, under the land
        t = k / 23
        doc.add("Globe", Shape(polygon(_crescent(cx, cy, R, sun, R * (0.015 + 0.5 * (1 - t) ** 1.8))),
                               fill=mix(ocean, "#3F78E0", 0.04 + 0.027 * k)))
    landc = mix(ocean, "#4A5E96", 0.42)
    coast = mix(ocean, "#7A92D4", 0.5)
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
                doc.add("Land", Shape(polygon(pts), fill=landc, stroke=coast, width=s * 0.0006))
    # city lights: clusters around big cities, plus faint scattered towns
    glow_pts, dots = [], []
    for lon, lat, w in CITIES:
        x, y, z = proj(lon, lat)
        if z < 0.08:
            continue
        glow_pts.append((x, y, z, w))
        for _ in range(int(w * w * 10 + 12)):
            jl, ja = lon + rng.gauss(0, 0.35 + 0.22 * w), lat + rng.gauss(0, 0.3 + 0.18 * w)
            if land(jl, ja):
                px, py, pz = proj(jl, ja)
                if pz > 0.05:
                    dots.append((px, py, pz, rng.random() < 0.12 * w))
    st = 0.8
    la = -50.0
    while la < 70:
        lo = -180.0
        while lo < 180:
            jl, ja = lo + rng.uniform(-0.4, 0.4), la + rng.uniform(-0.4, 0.4)
            if rng.random() < 0.05 and land(jl, ja):
                near = max((w * math.exp(-((jl - cl) ** 2 + (ja - ca) ** 2) / 90)
                            for cl, ca, w in _near_cities(jl, ja)), default=0)
                if rng.random() < 0.08 + 0.3 * near:
                    px, py, pz = proj(jl, ja)
                    if pz > 0.05:
                        dots.append((px, py, pz, False))
            lo += st
        la += st
    for x, y, z, w in glow_pts:                                  # warm haze over the big cities
        for k, (rk, a) in enumerate(((3.0, 0.04), (2.0, 0.07), (1.3, 0.12))):
            rr = s * 0.0045 * w ** 0.6 * rk * (0.5 + 0.5 * z)
            doc.add("City glow", Shape(ellipse(x, y, rr, rr * (0.55 + 0.45 * z)), fill=mix(landc, "#FFA94A", a)))
    for x, y, z, hot in dots:
        rr = s * 0.0011 * (0.55 + 0.45 * z) * rng.uniform(0.7, 1.3)
        doc.add("City lights", Shape(circle(x, y, rr * 2.2), fill=mix(landc, "#FFC27A", 0.3)))
    for x, y, z, hot in dots:
        rr = s * 0.0011 * (0.55 + 0.45 * z) * rng.uniform(0.7, 1.3)
        doc.add("City lights", Shape(circle(x, y, rr), fill="#FFF4D8" if hot else rng.choice(["#FFD38A", "#FFC266", "#FFE0A8"])))
    # thin bright atmosphere line on the sunlit rim
    for k in range(10):
        t = k / 9
        doc.add("Rim", Shape(polygon(_crescent(cx, cy, R, sun, R * (0.004 + 0.03 * (1 - t)))), fill=mix(ocean, "#BFE0FF", 0.15 + 0.08 * t)))
    doc.add("Rim", Shape(circle(cx, cy, R), stroke=mix(sky0, "#9CC4FF", 0.35), width=s * 0.0015))
    # ---- network: nodes on bright cities and out in space, joined to their nearest neighbours
    nodes = []
    big = sorted(glow_pts, key=lambda t: -t[3] * t[2])
    for x, y, z, w in big:
        if len(nodes) >= rng.randint(9, 14):
            break
        if 0 < x < W and 0 < y < H and all(math.hypot(x - a, y - b) > s * 0.09 for a, b, _ in nodes):
            nodes.append((x, y, True))
    tries = 0
    while len(nodes) < 28 and tries < 600:
        tries += 1
        x, y = rng.uniform(-0.05, 1.05) * W, rng.uniform(-0.05, 1.0) * H
        on = math.hypot(x - cx, y - cy) < R
        if all(math.hypot(x - a, y - b) > s * 0.12 for a, b, _ in nodes):
            nodes.append((x, y, on))
    edges = set()
    for i, (x, y, _) in enumerate(nodes):
        near = sorted(range(len(nodes)), key=lambda j: math.hypot(nodes[j][0] - x, nodes[j][1] - y))[1:4]
        for j in near:
            edges.add((min(i, j), max(i, j)))
    lw = s * 0.0013
    for i, j in edges:
        (x0, y0, _), (x1, y1, _) = nodes[i], nodes[j]
        br = (0.5 + 0.5 * _A.wave(1, ((i * 13 + j * 7) % 31) / 31)) if _A.t() is not None else 0.0   # videos: links swell softly
        doc.add("Network glow", Shape(Path().M(x0, y0).L(x1, y1), stroke=mix(sky0, net, 0.22 + 0.25 * br), width=lw * 4))
        doc.add("Network", Shape(Path().M(x0, y0).L(x1, y1), stroke=mix(net, "#FFFFFF", 0.15), width=lw))
    if _A.t() is not None:                                       # videos: pulses of data run along the links
        for i, j in sorted(edges):
            (x0, y0, _), (x1, y1, _) = nodes[i], nodes[j]
            if (i * 7 + j * 3) % 3 == 0:
                continue
            if (i + j) % 2:
                x0, y0, x1, y1 = x1, y1, x0, y0
            f_ = _A.frac(1 + (i * j) % 2, ((i * 31 + j * 17) % 97) / 97)
            px_, py_ = x0 + (x1 - x0) * f_, y0 + (y1 - y0) * f_
            fade = math.sin(math.pi * f_)
            for rk, a in ((5, 0.18), (2.6, 0.4), (1.2, 1.0)):
                doc.add("Pulses", Shape(circle(px_, py_, lw * rk * 1.4), fill=mix(sky0, mix(net, "#FFFFFF", 0.5), a * fade)))
    for k_, (x, y, _) in enumerate(nodes):
        if _A.t() is not None:                                   # and every node blinks softly
            b_ = 0.5 + 0.5 * _A.wave(2, k_ * 0.137)
            doc.add("Network", Shape(circle(x, y, s * 0.014 * (0.6 + 0.4 * b_)), fill=mix(sky0, net, 0.12 * b_)))
        doc.add("Network", Shape(circle(x, y, s * 0.008), fill=mix(sky0, net, 0.25)))
        doc.add("Network", Shape(circle(x, y, s * 0.0028), fill=mix(net, "#FFFFFF", 0.6)))
    scan_r = None
    if _A.t() is not None and _A.variant(["pulses", "scan"]) == "scan":   # videos: a scan wave spreads from the Earth
        reach = math.hypot(W, H)
        scan_r = R * 0.2 + _A.frac(1) * reach
        for k_, (ww, a_) in enumerate(((0.02, 0.12), (0.008, 0.3), (0.0025, 0.8))):
            doc.add("Scan", Shape(circle(cx, cy, scan_r), stroke=mix(sky0, mix(net, "#FFFFFF", 0.3), a_ * (1 - _A.frac(1)) ** 0.5), width=s * ww))
    if theme != "network":
        icons = rng.sample(nodes, int(len(nodes) * rng.uniform(0.55, 0.8)))
        for x, y, _ in icons:
            if theme == "breach":
                kind, col = "open", net
            elif theme == "secure":
                kind, col = "closed", net
            elif theme in ("warn", "bug"):
                kind, col = theme, net
            else:
                kind, col = ("open", "#FF2E4A") if rng.random() < 0.3 else ("closed", "#3AE6FF")
            under = ocean if math.hypot(x - cx, y - cy) < R else sky0
            ir = s * rng.uniform(0.02, 0.03)
            if scan_r is not None:                               # the alert pings as the scan wave reaches it
                d_ = (scan_r - math.hypot(x - cx, y - cy)) / (s * 0.4)
                if 0 <= d_ < 1:
                    doc.add("Alerts", Shape(circle(x, y, ir * (1.1 + 1.6 * d_)), stroke=mix(under, col, 0.8 * (1 - d_)), width=ir * 0.14))
            elif _A.t() is not None:                             # videos: an alert ring pings outward
                f_ = _A.frac(1, ((x * 0.031 + y * 0.017) % 1.0))
                doc.add("Alerts", Shape(circle(x, y, ir * (1.1 + 1.6 * f_)), stroke=mix(under, col, 0.7 * (1 - f_)), width=ir * 0.12))
            _lock_icon(doc, "Alerts", x, y, ir, col, under, kind)
    if _A.t() is not None:                                       # videos: stars twinkle (drawn last, so the rest is reused)
        for x, y, rr, c in twinkle:
            h_ = (x * 0.0137 + y * 0.0071) % 1.0
            b_ = max(0.0, _A.wave(1 + int(h_ * 3), h_)) ** 2
            if b_ > 0.05:
                doc.add("Twinkle", Shape(circle(x, y, rr * (1.6 + 2.0 * b_)), fill=mix(sky0, c, 0.25 * b_)))
                doc.add("Twinkle", Shape(circle(x, y, rr * 1.15), fill=mix(c, "#FFFFFF", b_)))
    subj = {"breach": "Global Cyber Attack: Earth at Night with Unlocked Padlocks on a Network",
            "secure": "Secure Global Network: Earth at Night with Padlocks",
            "mixed": "Earth at Night with Locked and Breached Network Nodes",
            "warn": "Earth at Night with Network Security Warnings",
            "bug": "Earth at Night with Malware Bugs Spreading on a Network",
            "network": "Earth at Night from Space with a Glowing Global Network"}[theme]
    return doc, {"kind": "background", "style": "cyber_globe", "subject": subj,
                 "motifs": ["planet earth", "city lights", "network", "space"] + (["padlock"] if theme in ("breach", "secure", "mixed") else []),
                 "tags": ["cyber security", "global network", "earth at night", "internet", "connectivity", "technology", "space",
                          "planet", "city lights"] + (["cyber attack", "data breach", "hacking"] if theme != "network" else ["communication"]),
                 "colors": [net, "#FFC266"], "bg": sky0, "size_class": "large_digital", "tech": True}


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
        if _A.t() is not None:
            if _A.variant(["wave", "typing"]) == "typing":       # videos: keys light up as if someone were typing
                kh_ = zlib.crc32(f"{u:.2f},{v:.2f}".encode())
                fl = 0.0
                if kh_ % 3 == 0:
                    ph_ = (_A.t() * (2 + kh_ % 5 // 2) + (kh_ >> 4) % 97 / 97) % 1.0
                    fl = max(0.0, 1.0 - ph_ * 7)
                gl = mix(top, mix(gl, "#FFFFFF", 0.35 * fl), 0.5 + 0.5 * fl)
            else:                                                # videos: a wave of light rolls across the keys
                gl = mix(top, gl, 0.55 + 0.45 * (0.5 + 0.5 * _A.wave(1, -(u + v) / 14.0)))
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
