"""More science: a periodic table of the elements coloured by group, an atom model with electron shells, the solar
system with orbits, and a chalkboard or blueprint of physics and chemistry formulas."""
import math

from . import anim as _A

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix, luminance, contrast
from .brand import Pen
from .tech import _dark_bg, _bright
from . import fonts as _F


def _txt(doc, layer, s, cx, cy, h, col, maxw=None, key="montserrat_bold"):
    """Text exactly as written (Co is cobalt, CO is carbon monoxide). Returns the width."""
    shapes, w, _cap, _d = _F.text(key, s, cx, cy, h, maxw, col, keep_case=True)
    for sh in shapes:
        doc.add(layer, sh)
    return w


def _formula(doc, layer, f, cx, cy, h, col, key):
    """A formula where ^x raises x as a superscript and _x lowers it as a subscript."""
    parts, i = [], 0
    while i < len(f):
        if f[i] in "^_" and i + 1 < len(f):
            parts.append((f[i + 1], f[i]))
            i += 2
        else:
            j = i
            while j < len(f) and f[j] not in "^_":
                j += 1
            parts.append((f[i:j], ""))
            i = j
    widths = [_F.measure(key, t, h * (0.6 if m else 1.0), keep_case=True) for t, m in parts]
    x = cx - sum(widths) / 2
    for (t, m), w in zip(parts, widths):
        dy = -h * 0.45 if m == "^" else (h * 0.3 if m == "_" else 0)
        _txt(doc, layer, t, x + w / 2, cy + dy, h * (0.6 if m else 1.0), col, None, key)
        x += w
    return sum(widths)

# symbol, period (row), group (column), category
ELEMENTS = """H 1 1 nonmetal|He 1 18 noble|Li 2 1 alkali|Be 2 2 alkaline|B 2 13 metalloid|C 2 14 nonmetal|N 2 15 nonmetal|O 2 16 nonmetal|F 2 17 halogen|Ne 2 18 noble|
Na 3 1 alkali|Mg 3 2 alkaline|Al 3 13 post|Si 3 14 metalloid|P 3 15 nonmetal|S 3 16 nonmetal|Cl 3 17 halogen|Ar 3 18 noble|
K 4 1 alkali|Ca 4 2 alkaline|Sc 4 3 transition|Ti 4 4 transition|V 4 5 transition|Cr 4 6 transition|Mn 4 7 transition|Fe 4 8 transition|Co 4 9 transition|Ni 4 10 transition|Cu 4 11 transition|Zn 4 12 transition|Ga 4 13 post|Ge 4 14 metalloid|As 4 15 metalloid|Se 4 16 nonmetal|Br 4 17 halogen|Kr 4 18 noble|
Rb 5 1 alkali|Sr 5 2 alkaline|Y 5 3 transition|Zr 5 4 transition|Nb 5 5 transition|Mo 5 6 transition|Tc 5 7 transition|Ru 5 8 transition|Rh 5 9 transition|Pd 5 10 transition|Ag 5 11 transition|Cd 5 12 transition|In 5 13 post|Sn 5 14 post|Sb 5 15 metalloid|Te 5 16 metalloid|I 5 17 halogen|Xe 5 18 noble|
Cs 6 1 alkali|Ba 6 2 alkaline|La 6 3 lanthanide|Hf 6 4 transition|Ta 6 5 transition|W 6 6 transition|Re 6 7 transition|Os 6 8 transition|Ir 6 9 transition|Pt 6 10 transition|Au 6 11 transition|Hg 6 12 transition|Tl 6 13 post|Pb 6 14 post|Bi 6 15 post|Po 6 16 post|At 6 17 halogen|Rn 6 18 noble|
Fr 7 1 alkali|Ra 7 2 alkaline|Ac 7 3 actinide|Rf 7 4 transition|Db 7 5 transition|Sg 7 6 transition|Bh 7 7 transition|Hs 7 8 transition|Mt 7 9 transition|Ds 7 10 transition|Rg 7 11 transition|Cn 7 12 transition|Nh 7 13 post|Fl 7 14 post|Mc 7 15 post|Lv 7 16 post|Ts 7 17 halogen|Og 7 18 noble"""
LANTH = "La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu".split()
ACTIN = "Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr".split()
CATS = ["alkali", "alkaline", "transition", "post", "metalloid", "nonmetal", "halogen", "noble", "lanthanide", "actinide"]


def _elements():
    out = []
    for e in ELEMENTS.replace("\n", "").split("|"):
        sym, p, g, cat = e.split()
        out.append((sym, int(p), int(g), cat))
    return out


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["science", "education", "research", "school"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 16, "ss_categories": ["Science", "Education"]}


def periodic_table(rng, W, H, pal):
    dark = rng.random() < 0.5
    bg = _dark_bg(pal) if dark else rng.choice(["#FFFFFF", "#F7F9FC", "#FBF8F1"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    scheme = rng.choice(["rainbow", "palette", "mono"])
    if scheme == "rainbow":
        cols = ["#FF6B6B", "#FFA94D", "#FFD43B", "#A9E34B", "#69DB7C", "#38D9A9", "#4DABF7", "#9775FA", "#F783AC", "#E599F7"]
    elif scheme == "palette":
        base = sorted(pal.colors, key=lambda c: -contrast(c, bg)) or ["#4DABF7"]
        cols = [mix(base[i % len(base)], "#FFFFFF" if not dark else "#000000", 0.1 + 0.12 * (i // len(base))) for i in range(10)]
    else:
        c = _bright(pal, bg, 1)[0]
        cols = [mix(c, bg, 0.15 + 0.07 * i) for i in range(10)]
    colour = dict(zip(CATS, cols))
    n_rows = 9.6
    cell = min(W * 0.92 / 18, H * 0.9 / n_rows)
    x0 = W / 2 - 9 * cell
    y0 = H / 2 - n_rows / 2 * cell
    gap = cell * 0.06
    ink = lambda c: "#1A1A1A" if luminance(c) > 0.45 else "#FFFFFF"      # noqa: E731
    num = 0
    order = {}
    flat = _elements()
    z = 0
    for sym, p, g, cat in flat:                  # atomic numbers follow the table order, with the f-block inserted
        pass
    seq = []
    for p in range(1, 8):
        row = sorted([e for e in flat if e[1] == p], key=lambda e: e[2])
        for e in row:
            seq.append(e)
            if e[0] == "La":
                seq.extend([(s, 0, 0, "lanthanide") for s in LANTH[1:]])
            if e[0] == "Ac":
                seq.extend([(s, 0, 0, "actinide") for s in ACTIN[1:]])
    for i, e in enumerate(seq):
        order[e[0]] = i + 1
    del num, z
    def tile(x, y, sym, cat):
        c = colour[cat]
        doc.add("Table", Shape(rounded_rect(x + gap, y + gap, cell - 2 * gap, cell - 2 * gap, cell * 0.1), fill=c))
        _txt(doc, "Table", sym, x + cell / 2, y + cell * 0.58, cell * 0.3, ink(c), cell * 0.8)
        _txt(doc, "Table", str(order.get(sym, "")), x + cell * 0.26, y + cell * 0.22, cell * 0.12, ink(c), cell * 0.4, "montserrat")
    for sym, p, g, cat in flat:
        tile(x0 + (g - 1) * cell, y0 + (p - 1) * cell, sym, cat)
    for k, (row, cat) in enumerate(((LANTH, "lanthanide"), (ACTIN, "actinide"))):
        for i, sym in enumerate(row):
            tile(x0 + (i + 2) * cell, y0 + (7.5 + k) * cell, sym, cat)
    # legend
    ly = y0 + cell * 0.35
    for i, cat in enumerate(CATS):
        lx = x0 + (2.6 + (i % 5) * 1.95) * cell
        yy = ly + (i // 5) * cell * 0.45
        doc.add("Legend", Shape(rounded_rect(lx, yy, cell * 0.3, cell * 0.3, cell * 0.06), fill=colour[cat]))
        nm = {"post": "post-transition", "alkaline": "alkaline earth", "noble": "noble gas"}.get(cat, cat)
        _txt(doc, "Legend", nm.title(), lx + cell * 0.4 + _F.measure("montserrat", nm.title(), cell * 0.13, keep_case=True) / 2, yy + cell * 0.15,
             cell * 0.13, mix("#FFFFFF" if dark else "#333333", bg, 0.2), None, "montserrat")
    _txt(doc, "Title", "PERIODIC TABLE OF THE ELEMENTS", W / 2, y0 - cell * 0.25 if y0 > cell * 0.5 else y0 + cell * 2.2, cell * 0.26,
         "#FFFFFF" if dark else "#222222", cell * 9)
    return doc, _info("periodic_table", "Periodic Table of the Elements", ["periodic table", "chemical elements", "chemistry", "element symbols"],
                      ["chemistry", "school poster", "classroom", "atoms", "lab", "periodic", "elements chart"], cols[:3], bg)


def atom(rng, W, H, pal):
    dark = rng.random() < 0.75
    bg = _dark_bg(pal) if dark else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    doc = Doc(W, H, bg)
    s = min(W, H)
    look = rng.choice(["classic", "classic", "shells", "pattern", "neon"])

    def glow_stroke(path, col, w):
        """An orbit line that glows: a wide faint stroke, a middle one and a thin bright core."""
        doc.add("Atom", Shape(path, stroke=mix(col, bg, 0.82), width=w * 5))
        doc.add("Atom", Shape(path, stroke=mix(col, bg, 0.55), width=w * 2.4))
        doc.add("Atom", Shape(path, stroke=mix(col, "#FFFFFF", 0.25 if dark else 0.0), width=w))

    def electron(x, y, r, col):
        for g in range(3, 0, -1):
            doc.add("Atom", Shape(circle(x, y, r * (1 + g * 0.22)), fill=mix(col, bg, 0.25 + g * 0.18)))
        doc.add("Atom", Shape(circle(x, y, r), fill=col))
        doc.add("Atom", Shape(circle(x - r * 0.3, y - r * 0.3, r * 0.35), fill=mix(col, "#FFFFFF", 0.6)))

    def one(cx, cy, R, k=3, tilt=0.0, fancy=True):
        lw = R * (0.012 if fancy else 0.02)
        if look == "shells":
            for i in range(1, 4):
                p = circle(cx, cy, R * i / 3)
                if fancy:
                    glow_stroke(p, c1, lw)
                else:
                    doc.add("Atom", Shape(p, stroke=mix(c1, bg, 0.35), width=lw))
                for j in range(i * 2 + 1):
                    a = j / (i * 2 + 1) * math.tau + tilt + (math.tau * _A.per_loop(3.0 * i) * _A.t() / (i * 2 + 1) if _A.t() is not None else 0.0)
                    electron(cx + R * i / 3 * math.cos(a), cy + R * i / 3 * math.sin(a), R * 0.035, c2)
        else:
            for i in range(k):
                rot = tilt + math.pi * i / k
                p = ellipse(cx, cy, R, R * 0.36, rot=rot)
                if fancy:
                    glow_stroke(p, c1, lw)
                else:
                    doc.add("Atom", Shape(p, stroke=mix(c1, bg, 0.2), width=lw))
                a = rng.uniform(0, math.tau)
                if _A.t() is not None:                # videos: each electron goes round its orbit
                    a += math.tau * _A.per_loop(2.2 + i * 0.9) * _A.t()

                def at(a_, rot=rot):
                    ex, ey = R * math.cos(a_), R * 0.36 * math.sin(a_)
                    return cx + ex * math.cos(rot) - ey * math.sin(rot), cy + ex * math.sin(rot) + ey * math.cos(rot)
                if fancy:                             # a fading trail behind each electron
                    for j in range(12):
                        a0, a1 = a - 0.06 * (j + 1), a - 0.06 * j
                        doc.add("Atom", Shape(Path().M(*at(a0)).L(*at(a1)), stroke=mix(c2, bg, 0.3 + j * 0.055), width=R * 0.03 * (1 - j / 14)))
                electron(*at(a), R * (0.055 if fancy else 0.045), c2)
        nr = R * (0.27 if fancy else 0.2)
        n = 19 if fancy else 9
        for j in range(n):                        # nucleus of protons and neutrons
            a, d = j * 2.4, nr * 0.62 * math.sqrt(j / n)
            col = c1 if j % 2 else shade(c2, -0.1)
            doc.add("Atom", Shape(circle(cx + d * math.cos(a), cy + d * math.sin(a), nr * 0.34), fill=shade(col, -0.15)))
            doc.add("Atom", Shape(circle(cx + d * math.cos(a) - nr * 0.03, cy + d * math.sin(a) - nr * 0.03, nr * 0.3), fill=col))
            doc.add("Atom", Shape(circle(cx + d * math.cos(a) - nr * 0.1, cy + d * math.sin(a) - nr * 0.1, nr * 0.1), fill=mix(col, "#FFFFFF", 0.55)))
    if look == "pattern":
        step = s * 0.2
        y = step * 0.5
        r = 0
        while y < H + step:
            x = step * (0.5 if r % 2 == 0 else 1.0)
            while x < W + step:
                one(x, y, step * 0.36, rng.choice([2, 3]), rng.uniform(0, 3), fancy=False)
                x += step
            y += step * 0.86
            r += 1
        subject = "Atom Pattern"
    else:
        if W > H * 1.3 and rng.random() < 0.5:
            cx = W * rng.choice([0.66, 0.34])
        else:
            cx = W / 2
        cy, R = H / 2, s * 0.4
        if rng.random() < 0.6:                    # a faint hexagon grid behind
            hs = s * 0.06
            from .core import regular_polygon
            for j in range(int(H / (hs * 1.5)) + 2):
                for i in range(int(W / (hs * 1.732)) + 2):
                    x = i * hs * 1.732 + (hs * 0.866 if j % 2 else 0)
                    y = j * hs * 1.5
                    d = math.hypot(x - cx, y - cy) / (s * 0.9)
                    if d < 1.3:
                        doc.add("Grid", Shape(regular_polygon(x, y, hs * 0.95, 6, rot=math.pi / 6),
                                              stroke=mix(c1, bg, 0.82 + 0.15 * min(1, d)), width=s * 0.0012))
        for k in range(10, 0, -1):                # a wide soft glow
            doc.add("Glow", Shape(circle(cx, cy, s * 0.06 * k), fill=mix(c1, bg, 0.9 + k * 0.009)))
        for _ in range(140):                      # drifting particles
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            doc.add("Particles", Shape(circle(x, y, s * rng.uniform(0.0008, 0.0035)), fill=mix(rng.choice([c1, c2, "#FFFFFF"]), bg,
                                                                                               rng.uniform(0.2, 0.7))))
        if look == "neon":
            c1, c2 = rng.choice([("#00E5FF", "#FF4081"), ("#76FF03", "#00E5FF"), ("#E040FB", "#FFEA00")])
            k = 4
        else:
            k = rng.choice([3, 3, 4])
        one(cx, cy, R, k, rng.uniform(0, 1))
        subject = {"classic": "Glowing Atom Model", "shells": "Bohr Atom Model with Electron Shells",
                   "neon": "Neon Atom Model"}[look]
    return doc, _info("atom", subject, ["atom", "electrons", "nucleus", "orbits", "atomic model"],
                      ["physics", "chemistry", "nuclear", "quantum", "molecule", "energy", "technology", "science", "particles"], [c1, c2], bg)


PLANETS = [("Mercury", "#B0A89B", 0.25), ("Venus", "#E6C07B", 0.42), ("Earth", "#4D96FF", 0.45), ("Mars", "#E0663F", 0.32),
           ("Jupiter", "#D9A066", 1.0), ("Saturn", "#E8CF8E", 0.85), ("Uranus", "#8FD3E8", 0.6), ("Neptune", "#4A6FE3", 0.58)]


def solar_system(rng, W, H, pal):
    bg = rng.choice(["#060B1A", "#0B0F2A", "#05070F", _dark_bg(pal)])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    for k_ in range(220):
        sx_, sy_, sr_, sb_ = rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.0006, 0.002), rng.uniform(0, 0.6)
        if _A.t() is not None:                        # videos: the stars twinkle
            sb_ = min(1.0, sb_ + 0.45 * max(0.0, _A.wave(1 + k_ % 3, (k_ * 0.137) % 1)) ** 2)
        doc.add("Stars", Shape(circle(sx_, sy_, sr_), fill=mix("#FFFFFF", bg, sb_)))
    look = rng.choice(["orbits", "orbits", "row"])
    labels = rng.random() < 0.6
    ink = mix("#FFFFFF", bg, 0.2)
    if look == "orbits":
        cx, cy = W * rng.uniform(0.08, 0.2), H * 0.5
        tilt = rng.uniform(0.25, 0.45)
        for k in range(6, 0, -1):
            doc.add("Sun", Shape(circle(cx, cy, s * 0.06 * (1 + k * 0.25)), fill=mix("#FFB703", bg, 0.7 + k * 0.04)))
        doc.add("Sun", Shape(circle(cx, cy, s * 0.08), fill="#FFB703"))
        doc.add("Sun", Shape(circle(cx - s * 0.015, cy - s * 0.015, s * 0.06), fill="#FFD166"))
        maxr = W * 0.88 - cx + W * 0.05
        for i, (nm, col, size) in enumerate(PLANETS):
            r = s * 0.14 + (maxr - s * 0.14) * (i / 7) ** 0.85
            doc.add("Orbits", Shape(ellipse(cx, cy, r, r * tilt), stroke=mix("#FFFFFF", bg, 0.8), width=s * 0.0015))
            a = rng.uniform(-0.6, 0.6) + (math.pi if False else 0)
            if _A.t() is not None:                    # videos: the planets move along their orbits, inner ones faster
                a += math.tau * _A.per_loop(7.0 * (1.35 ** i)) * _A.t()
            x, y = cx + r * math.cos(a), cy + r * tilt * math.sin(a)
            pr = s * 0.028 * size + s * 0.008
            _planet(doc, x, y, pr, col, nm == "Saturn")
            if labels:
                _txt(doc, "Labels", nm.upper(), x, y + pr + s * 0.03, s * 0.014, ink, s * 0.2, "montserrat")
    else:
        n = len(PLANETS)
        doc.add("Sun", Shape(circle(-s * 0.25, H / 2, s * 0.5), fill="#FFB703"))
        doc.add("Sun", Shape(circle(-s * 0.28, H / 2, s * 0.44), fill="#FFD166"))
        x = s * 0.33
        span = W - x - s * 0.06
        sizes = [s * 0.035 * p[2] + s * 0.012 for p in PLANETS]
        gap = (span - sum(2 * r for r in sizes)) / (n - 1)
        for (nm, col, _), pr in zip(PLANETS, sizes):
            x += pr
            _planet(doc, x, H / 2, pr, col, nm == "Saturn")
            if labels:
                _txt(doc, "Labels", nm.upper(), x, H / 2 + s * 0.13, s * 0.014, ink, s * 0.2, "montserrat")
            x += pr + gap
    return doc, _info("solar_system", "Solar System with Planets and Orbits", ["solar system", "planets", "sun", "orbits", "space"],
                      ["astronomy", "universe", "galaxy", "cosmos", "education", "earth", "mars", "jupiter", "saturn"], ["#FFB703", "#4D96FF"], bg)


def _planet(doc, x, y, r, col, rings=False):
    if rings:
        doc.add("Planets", Shape(ellipse(x, y, r * 2.1, r * 0.55, rot=-0.3), stroke=mix(col, "#FFFFFF", 0.3), width=r * 0.18))
    doc.add("Planets", Shape(circle(x, y, r), fill=shade(col, -0.25)))
    doc.add("Planets", Shape(circle(x - r * 0.12, y - r * 0.12, r * 0.86), fill=col))
    for k in (-0.35, 0.1, 0.45):
        if r > 0:
            doc.add("Planets", Shape(ellipse(x - r * 0.1, y + k * r, r * 0.75 * math.sqrt(max(0.05, 1 - k * k)), r * 0.06), fill=shade(col, -0.08)))
    doc.add("Planets", Shape(circle(x - r * 0.4, y - r * 0.4, r * 0.22), fill=mix(col, "#FFFFFF", 0.4)))
    if rings:
        p = Path()
        pts = [(x + r * 2.1 * math.cos(t) * math.cos(-0.3) - r * 0.55 * math.sin(t) * math.sin(-0.3),
                y + r * 2.1 * math.cos(t) * math.sin(-0.3) + r * 0.55 * math.sin(t) * math.cos(-0.3)) for t in [math.pi * i / 24 for i in range(25)]]
        doc.add("Planets", Shape(smooth_open(pts), stroke=mix(col, "#FFFFFF", 0.3), width=r * 0.18))
        del p


FORMULAS = ["E = mc^2", "F = ma", "PV = nRT", "a^2 + b^2 = c^2", "V = IR", "E = hf", "p = mv", "H_2O", "CO_2",
            "C_6H_1_2O_6", "NaCl", "KE = mv^2 / 2", "W = Fd", "P = W / t", "pH = -log[H^+]", "sin^2x + cos^2x = 1",
            "a = dv / dt", "2H_2 + O_2 = 2H_2O", "Q = mcT", "R = V / I", "e = 2.71828", "NH_3", "CH_4", "F = kx",
            "y = mx + b", "v = d / t"]


def formulas(rng, W, H, pal):
    look = rng.choice(["chalk", "blueprint", "notebook"])
    bg = {"chalk": rng.choice(["#2F3E35", "#263238", "#1F2A24"]), "blueprint": rng.choice(["#0D3B66", "#103C6B", "#123A5A"]),
          "notebook": "#FBFAF5"}[look]
    ink = {"chalk": "#F1F1EC", "blueprint": "#DCEBFA", "notebook": "#1F3A5F"}[look]
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    if look == "blueprint":
        for k in range(int(W / (s * 0.04)) + 1):
            doc.add("Grid", Shape(rect(k * s * 0.04, 0, s * 0.0012, H), fill=mix(ink, bg, 0.85)))
        for k in range(int(H / (s * 0.04)) + 1):
            doc.add("Grid", Shape(rect(0, k * s * 0.04, W, s * 0.0012), fill=mix(ink, bg, 0.85)))
    elif look == "notebook":
        for k in range(int(H / (s * 0.05))):
            doc.add("Lines", Shape(rect(0, k * s * 0.05 + s * 0.04, W, s * 0.0015), fill="#BFD7EA"))
        doc.add("Lines", Shape(rect(s * 0.1, 0, s * 0.003, H), fill="#F28B82"))
    else:
        for _ in range(22):                        # faint chalk dust wipes
            x, y, L_ = rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.1, 0.3)
            doc.add("Dust", Shape(Path().M(x - L_ / 2, y).C(x - L_ / 4, y - L_ * 0.06, x + L_ / 4, y + L_ * 0.06, x + L_ / 2, y),
                                  stroke=mix(ink, bg, 0.975), width=s * rng.uniform(0.02, 0.05), cap="round"))
    placed = []
    fkey = {"chalk": "caveat", "blueprint": "montserrat", "notebook": "special_elite"}[look]
    picks = rng.sample(FORMULAS, len(FORMULAS))
    for fi, f in enumerate(picks):
        for _ in range(40):
            h = s * (rng.uniform(0.055, 0.07) if fi < 4 else rng.uniform(0.03, 0.038))     # a few big ones, the rest one size
            x, y = rng.uniform(0.12, 0.88) * W, rng.uniform(0.08, 0.92) * H
            w = _F.measure(fkey, f.replace("^", "").replace("_", ""), h, keep_case=True) * 1.05
            x = min(max(x, W * 0.04 + w / 2 + (s * 0.1 if look == "notebook" else 0)), W * 0.96 - w / 2)
            if all(abs(x - a) > (w + b) / 2 + s * 0.03 or abs(y - c) > (h + d) / 2 + s * 0.04 for a, c, b, d in placed):
                placed.append((x, y, w, h))
                _formula(doc, "Formulas", f, x, y, h, mix(ink, bg, rng.uniform(0, 0.25)), fkey)
                break
    for _ in range(rng.randint(3, 6)):            # little diagrams: a triangle, a wave, a circle with radius
        x, y, r = rng.uniform(0.1, 0.9) * W, rng.uniform(0.1, 0.9) * H, s * rng.uniform(0.04, 0.07)
        if any(abs(x - a) < (b / 2 + r) and abs(y - c) < (d / 2 + r) for a, c, b, d in placed):
            continue
        kind = rng.choice(["tri", "wave", "circ", "axes"])
        lw = s * 0.003
        if kind == "tri":
            doc.add("Sketch", Shape(polygon([(x - r, y + r * 0.6), (x + r, y + r * 0.6), (x - r, y - r * 0.8)]), stroke=ink, width=lw))
        elif kind == "wave":
            doc.add("Sketch", Shape(smooth_open([(x - r * 1.5 + r * 3 * i / 20, y + r * 0.5 * math.sin(i / 20 * math.tau * 1.5)) for i in range(21)]), stroke=ink, width=lw))
        elif kind == "circ":
            doc.add("Sketch", Shape(circle(x, y, r), stroke=ink, width=lw))
            doc.add("Sketch", Shape(Path().M(x, y).L(x + r * 0.7, y - r * 0.7), stroke=ink, width=lw))
        else:
            doc.add("Sketch", Shape(Path().M(x - r, y + r).L(x - r, y - r).M(x - r, y + r).L(x + r * 1.3, y + r), stroke=ink, width=lw))
            doc.add("Sketch", Shape(smooth_open([(x - r, y + r), (x, y + r * 0.2), (x + r, y - r * 0.6)]), stroke=ink, width=lw))
        placed.append((x, y, r * 2, r * 2))
    if look == "chalk" and rng.random() < 0.6:     # a wooden frame and a chalk tray
        fw = s * 0.035
        wood = rng.choice(["#8D6E63", "#A1887F", "#795548"])
        for r_ in (rect(0, 0, W, fw), rect(0, H - fw, W, fw), rect(0, 0, fw, H), rect(W - fw, 0, fw, H)):
            doc.add("Frame", Shape(r_, fill=wood))
        doc.add("Frame", Shape(rect(fw, fw, W - 2 * fw, fw * 0.2), fill=shade(wood, -0.25)))
        doc.add("Frame", Shape(rect(W * 0.15, H - fw * 1.6, W * 0.7, fw * 0.6), fill=shade(wood, -0.15)))
        for k, col in enumerate(["#FFFFFF", "#FFF59D", "#F48FB1"]):
            doc.add("Frame", Shape(rounded_rect(W * (0.22 + k * 0.06), H - fw * 1.95, s * 0.05, fw * 0.38, fw * 0.12), fill=col))
    nm = {"chalk": "Chalkboard", "blueprint": "Blueprint", "notebook": "Notebook Page"}[look]
    return doc, _info("formulas", f"Science Formulas on {nm}", ["formulas", "equations", "physics", "chemistry", look],
                      ["math", "school", "education", "science", "study", "back to school", "classroom", "university"], [ink], bg)


STYLES = {"periodic_table": "Periodic table of the elements", "atom": "Atom model", "solar_system": "Solar system and planets",
          "formulas": "Science formulas (chalkboard, blueprint)"}
GENERATORS = {"periodic_table": periodic_table, "atom": atom, "solar_system": solar_system, "formulas": formulas}
