"""Mandalas & geometric: layered mandalas (in color, or as black line art for coloring pages), sacred geometry
(flower of life, seed of life, Metatron's cube, Sri Yantra style triangles, merkaba) and Islamic-style star patterns
(8-fold star and cross, 6-fold stars and hexagons) that repeat seamlessly on square canvases."""
import math

from .core import Doc, Shape, Path, circle, ellipse, polygon, star, regular_polygon, smooth_closed, shade, mix, contrast
from .brand import Pen, _cols_txt, _join

LINE = "#1A1A1A"


def _pp(cx, cy, a, pts):
    """Polar helper: local (x along the ray at angle a, y across it) -> canvas points."""
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def _petal(cx, cy, a, r0, r1, w, round_tip=False):
    (b0, b1, c0, c1, t, d0, d1) = _pp(cx, cy, a, [(r0, -w * 0.15), (r0, w * 0.15), (r0 + (r1 - r0) * 0.45, -w),
                                                 (r0 + (r1 - r0) * 0.45, w), (r1, 0),
                                                 (r1 - (r1 - r0) * (0.08 if not round_tip else 0.0), -w * (0.55 if round_tip else 0.25)),
                                                 (r1 - (r1 - r0) * (0.08 if not round_tip else 0.0), w * (0.55 if round_tip else 0.25))])
    p = Path().M(*b0)
    p.C(c0[0], c0[1], d0[0], d0[1], t[0], t[1])
    p.C(d1[0], d1[1], c1[0], c1[1], b1[0], b1[1])
    return p.Z()


class Mandala:
    """Draws rings from the outside in; every element is filled (color, or white for line art) and stroked, so inner
    rings cover anything that would otherwise cross them."""

    def __init__(self, pen, cx, cy, line_art, lw, cols, rng):
        self.pen, self.cx, self.cy, self.line, self.lw, self.cols, self.rng = pen, cx, cy, line_art, lw, cols, rng
        self.k = 0

    def col(self, i=None):
        if self.line:
            return "#FFFFFF"
        c = self.cols[(self.k if i is None else i) % len(self.cols)]
        return c

    def draw(self, p, fill=None, stroke=True, w=1.0):
        if self.line:
            self.pen(p, fill="#FFFFFF" if fill is not False else None, stroke=LINE if stroke else None, width=self.lw * w)
        else:
            self.pen(p, fill=fill if fill else None, stroke=None)

    def disc(self, r, c):
        self.draw(circle(self.cx, self.cy, r), fill=c)

    def ring(self, kind, r0, r1, n, off=0.0):
        cx, cy = self.cx, self.cy
        c_band, c_mot, c_acc = self.col(self.k), self.col(self.k + 1), self.col(self.k + 2)
        self.disc(r1, c_band)
        da = 2 * math.pi / n
        if kind == "petals":
            w = min(r1 * math.sin(da / 2) * 0.95, (r1 - r0) * 0.6)
            for i in range(n):
                self.draw(_petal(cx, cy, off + i * da, r0, r1, w), fill=c_mot)
            if not self.line or self.rng.random() < 0.6:
                for i in range(n):
                    self.draw(_petal(cx, cy, off + i * da, r0 + (r1 - r0) * 0.12, r0 + (r1 - r0) * 0.7, w * 0.45), fill=c_acc, w=0.7)
        elif kind == "lotus":
            w = min(r1 * math.sin(da / 2) * 1.25, (r1 - r0) * 0.75)
            for i in range(n):                                    # back row between the front petals
                self.draw(_petal(cx, cy, off + (i + 0.5) * da, r0, r1, w * 0.9, True), fill=c_acc)
            for i in range(n):
                self.draw(_petal(cx, cy, off + i * da, r0, r1 * 0.97, w, True), fill=c_mot)
                self.draw(_petal(cx, cy, off + i * da, r0 + (r1 - r0) * 0.15, r0 + (r1 - r0) * 0.65, w * 0.42, True), fill=c_band, w=0.7)
        elif kind == "scallops":
            rm = (r0 + r1) / 2
            rr = min((r1 - r0) / 2, rm * math.sin(da / 2)) * 0.98
            for i in range(n):
                a = off + i * da
                self.draw(circle(cx + rm * math.cos(a), cy + rm * math.sin(a), rr), fill=c_mot)
                self.draw(circle(cx + rm * math.cos(a), cy + rm * math.sin(a), rr * 0.45), fill=c_acc, w=0.7)
        elif kind == "spikes":
            pts = []
            for i in range(n):
                a = off + i * da
                pts += [(cx + r0 * math.cos(a - da / 2), cy + r0 * math.sin(a - da / 2)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))]
            self.draw(polygon(pts), fill=c_mot)
            for i in range(n):
                a = off + i * da
                rm = r0 + (r1 - r0) * 0.38
                self.draw(circle(cx + rm * math.cos(a), cy + rm * math.sin(a), (r1 - r0) * 0.1), fill=c_acc, w=0.7)
        elif kind == "dots":
            rm = (r0 + r1) / 2
            rr = min((r1 - r0) * 0.32, rm * math.sin(da / 2) * 0.7)
            self.draw(circle(cx, cy, r0 + (r1 - r0) * 0.12), fill=c_band, w=0.6)
            for i in range(n):
                a = off + i * da
                self.draw(circle(cx + rm * math.cos(a), cy + rm * math.sin(a), rr), fill=c_mot)
        elif kind == "arches":
            for i in range(n):
                a = off + i * da
                pts = _pp(cx, cy, a, [(r0, -r0 * math.tan(da / 2)), (r0, r0 * math.tan(da / 2))])
                p = Path().M(*pts[0])
                top = _pp(cx, cy, a, [(r1, 0)])[0]
                q0 = _pp(cx, cy, a, [(r1, -r0 * math.tan(da / 2))])[0]
                q1 = _pp(cx, cy, a, [(r1, r0 * math.tan(da / 2))])[0]
                p.C(q0[0], q0[1], q0[0], q0[1], top[0], top[1]).C(q1[0], q1[1], q1[0], q1[1], pts[1][0], pts[1][1]).Z()
                self.draw(p, fill=c_mot)
                self.draw(_petal(cx, cy, a, r0, r0 + (r1 - r0) * 0.7, r0 * math.tan(da / 2) * 0.4, True), fill=c_acc, w=0.7)
        elif kind == "zigzag":
            for rr, cc in ((r1 * 0.98, c_mot), (r0 + (r1 - r0) * 0.55, c_acc)):
                pts = []
                for i in range(n * 2):
                    a = off + i * da / 2
                    r = rr if i % 2 else r0 + (rr - r0) * 0.25
                    pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
                self.draw(polygon(pts), fill=cc)
        elif kind == "leaves":
            w = min(r1 * math.sin(da / 2) * 0.7, (r1 - r0) * 0.35)
            for i in range(n):
                a = off + i * da
                for s in (-1, 1):
                    aa = a + s * da * 0.22
                    self.draw(_petal(cx, cy, aa, r0 + (r1 - r0) * 0.1, r1, w), fill=c_mot if s < 0 else c_acc)
        self.draw(circle(cx, cy, r0), fill=False, w=0.8)
        self.k += 1

    def center(self, r):
        cx, cy = self.cx, self.cy
        self.disc(r, self.col(self.k))
        n = self.rng.choice([6, 8, 12])
        self.draw(star(cx, cy, r * 0.85, r * 0.45, n), fill=self.col(self.k + 1))
        self.draw(circle(cx, cy, r * 0.32), fill=self.col(self.k + 2))
        self.draw(circle(cx, cy, r * 0.12), fill=self.col(self.k))


RING_KINDS = ["petals", "lotus", "scallops", "spikes", "dots", "arches", "zigzag", "leaves"]


def _mandala(pen, cx, cy, R, line_art, lw, cols, rng):
    m = Mandala(pen, cx, cy, line_art, lw, cols, rng)
    if line_art:
        m.rng = rng
    base = rng.choice([8, 10, 12, 16])
    nrings = rng.randint(6, 8) if line_art else rng.randint(5, 7)
    # radii from the outside in, bands narrowing toward the centre
    edges = [R]
    for i in range(nrings):
        edges.append(edges[-1] * rng.uniform(0.72, 0.82))
    kinds, used = [], []
    for i in range(nrings):
        choices = [k for k in RING_KINDS if not kinds or k != kinds[-1]]
        kinds.append(rng.choice(choices))
    for i in range(nrings):
        r1, r0 = edges[i], edges[i + 1]
        mult = 4 if i == 0 else (2 if i < nrings // 2 else 1)
        n = base * mult if kinds[i] in ("dots", "scallops", "zigzag") else base * (2 if i < 2 else 1)
        m.ring(kinds[i], r0, r1, n, off=(math.pi / n) if i % 2 else 0.0)
        used.append(kinds[i])
    m.center(edges[-1])
    return used, base


def mandala(rng, W, H, pal, line_art=None):
    line_art = rng.random() < 0.4 if line_art is None else line_art
    if line_art:
        bg, cols = "#FFFFFF", ["#FFFFFF"]
    else:
        cols = pal.pick(rng, 4)
        bg = pal.bg
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    R = s * 0.46
    lw = s * 0.0032
    if not line_art and rng.random() < 0.5:                  # faint quarter mandalas in the corners
        for (x, y) in ((0, 0), (W, 0), (0, H), (W, H)):
            for k in range(4):
                pen(circle(x, y, s * (0.32 - 0.07 * k)), stroke=mix(cols[k % len(cols)], bg, 0.6), width=s * 0.004)
    used, base = _mandala(pen, W / 2, H / 2, R, line_art, lw, cols, rng)
    cn = _cols_txt(cols[:2] + [bg]) if not line_art else ""
    if line_art:
        full = (f"Mandala Coloring Page, Detailed Black and White Line Art with {base}-Fold Symmetry, "
                f"Ornamental Circle Design with Lotus and Floral Patterns for Adult Coloring Book")
        shorts = ["Mandala Coloring Page Line Art", "Mandala Coloring Page", "Mandala Line Art"]
        desc = f"Black and white mandala line art with {base}-fold symmetry and rings of {', '.join(dict.fromkeys(used))}, ready to color."
        tags = ["coloring page", "coloring book", "line art", "black and white", "outline", "adult coloring", "relaxation", "mindfulness"]
        must = ["mandala", "coloring page", "line art"]
    else:
        full = (f"Colorful Mandala Ornament, {cn} Round Pattern with {base}-Fold Symmetry and Lotus Petals, "
                f"Boho Vector Design for Yoga, Meditation and Decoration")
        shorts = ["Colorful Round Mandala Ornament", "Mandala Ornament", "Mandala"]
        desc = f"Colorful mandala in {cn.lower()} with {base}-fold symmetry and rings of {', '.join(dict.fromkeys(used))}."
        tags = ["colorful", "boho", "yoga", "meditation", "decoration", "oriental", "henna", "spiritual", "zen"]
        must = ["mandala", "ornament", "pattern"]
    return doc, {"kind": "ornament", "style": "mandala", "subject": "Mandala", "motifs": ["mandala", "lotus", "petals", "symmetry"],
                 "tags": ["mandala", "ornament", "round", "circle", "symmetry", "geometric", "floral", "lotus", "pattern",
                          "ethnic", "decorative", "indian"] + tags, "colors": [bg] + cols, "bg": bg, "size_class": "design_elements",
                 "title_parts": (full, shorts, desc), "must": must, "generic_key": "geometric"}


# ------------------------------------------------------------------ sacred geometry
def _hex_centres(d, rings):
    pts = [(0.0, 0.0)]
    for r in range(1, rings + 1):
        for side in range(6):
            a0 = side * math.pi / 3
            a1 = (side + 1) * math.pi / 3
            x0, y0 = r * d * math.cos(a0), r * d * math.sin(a0)
            x1, y1 = r * d * math.cos(a1), r * d * math.sin(a1)
            for k in range(r):
                t = k / r
                pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return pts


def sacred_geometry(rng, W, H, pal):
    dark = rng.random() < 0.7
    bg = rng.choice(["#0B1026", "#111827", "#1B1035", "#0F2027"]) if dark else rng.choice(["#FBF8F1", "#FFFFFF"])
    col = rng.choice(["#D4AF37", "#E0B84F", "#F4ECD8", "#9AD1FF"]) if dark else rng.choice(["#14213D", "#3D2B1F", "#B8902F"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    cx, cy = W / 2, H / 2
    lw = s * 0.0022
    if dark and rng.random() < 0.8:
        for _ in range(140):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            pen(circle(x, y, s * rng.uniform(0.0008, 0.0025)), fill=mix(col, bg, rng.uniform(0.3, 0.7)))
    kind = rng.choice(["flower", "seed", "metatron", "tree", "merkaba"])
    R = s * 0.4
    if kind in ("flower", "seed"):
        rings = 2 if kind == "flower" else 1
        d = R / (rings + 1)
        for x, y in _hex_centres(d, rings):
            pen(circle(cx + x, cy + y, d), stroke=col, width=lw)
        pen(circle(cx, cy, d * (rings + 1)), stroke=col, width=lw * 1.6)
        pen(circle(cx, cy, d * (rings + 1) * 1.04), stroke=col, width=lw * 0.8)
        name = "Flower of Life" if kind == "flower" else "Seed of Life"
    elif kind == "metatron":
        d = R / 2.2
        pts = [(cx, cy)] + [(cx + d * math.cos(a), cy + d * math.sin(a)) for a in (math.pi / 6 + k * math.pi / 3 for k in range(6))] + \
              [(cx + 2 * d * math.cos(a), cy + 2 * d * math.sin(a)) for a in (math.pi / 6 + k * math.pi / 3 for k in range(6))]
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                pen(Path().M(*pts[i]).L(*pts[j]), stroke=col, width=lw * 0.7)
        for x, y in pts:
            pen(circle(x, y, d * 0.5), stroke=col, width=lw)
        pen(circle(cx, cy, 2 * d + d * 0.5), stroke=col, width=lw * 1.4)
        name = "Metatron's Cube"
    elif kind == "tree":
        u = R / 3.6
        P = {"K": (0, 0), "C": (1, 0.577), "B": (-1, 0.577), "Ch": (1, 2.31), "G": (-1, 2.31), "T": (0, 2.887),
             "N": (1, 4.04), "H": (-1, 4.04), "Y": (0, 4.62), "M": (0, 6.35)}
        top = cy - 3.175 * u
        pts = {k: (cx + x * u * 1.15, top + y * u) for k, (x, y) in P.items()}
        paths = ["K-C", "K-B", "K-T", "C-B", "C-T", "B-T", "C-Ch", "B-G", "Ch-G", "Ch-T", "G-T", "Ch-N", "G-H", "T-N", "T-H",
                 "T-Y", "N-H", "N-Y", "H-Y", "N-M", "H-M", "Y-M"]
        for pth in paths:
            a_, b_ = pth.split("-")
            pen(Path().M(*pts[a_]).L(*pts[b_]), stroke=col, width=lw * 1.4)
        pen(circle(cx, cy, R * 1.0), stroke=col, width=lw * 1.2)
        pen(circle(cx, cy, R * 1.04), stroke=col, width=lw * 0.6)
        for x, y in pts.values():
            pen(circle(x, y, u * 0.36), fill=bg)
            pen(circle(x, y, u * 0.36), stroke=col, width=lw * 1.4)
            pen(circle(x, y, u * 0.12), fill=col)
        name = "Tree of Life"
    else:
        r = R * 0.95
        up = [(cx + r * math.cos(-math.pi / 2 + k * 2 * math.pi / 3), cy + r * math.sin(-math.pi / 2 + k * 2 * math.pi / 3)) for k in range(3)]
        dn = [(cx + r * math.cos(math.pi / 2 + k * 2 * math.pi / 3), cy + r * math.sin(math.pi / 2 + k * 2 * math.pi / 3)) for k in range(3)]
        for tri in (up, dn):
            pen(polygon(tri), stroke=col, width=lw * 1.5)
        hexp = [(cx + r * 0.5774 * math.cos(k * math.pi / 3), cy + r * 0.5774 * math.sin(k * math.pi / 3)) for k in range(6)]
        for p in up + dn:
            pen(Path().M(cx, cy).L(*p), stroke=col, width=lw * 0.6)
        pen(polygon(hexp), stroke=col, width=lw)
        pen(circle(cx, cy, r), stroke=col, width=lw)
        pen(circle(cx, cy, r * 1.06), stroke=col, width=lw * 0.6)
        name = "Merkaba Star Tetrahedron"
    cn = _cols_txt([col, bg])
    full = (f"{name} Sacred Geometry Symbol, {cn} Thin Line Mystical Design, "
            f"Spiritual Vector Illustration for Meditation, Esoteric and Alchemy Prints")
    shorts = [f"{name} Sacred Geometry Symbol", f"{name} Sacred Geometry", "Sacred Geometry"]
    desc = f"{name} drawn in thin {cn.split(' and ')[0].lower()} lines on {cn.split(' and ')[-1].lower()}, a sacred geometry symbol."
    return doc, {"kind": "ornament", "style": "sacred_geometry", "subject": name, "motifs": ["sacred geometry", name.lower()],
                 "tags": ["sacred geometry", "geometry", "spiritual", "mystical", "esoteric", "alchemy", "meditation", "symbol",
                          "line art", "occult", "cosmic", "harmony", name.lower()], "colors": [bg, col], "bg": bg,
                 "size_class": "design_elements", "title_parts": (full, shorts, desc), "must": ["sacred geometry", "symbol", "geometry"],
                 "generic_key": "geometric"}


# ------------------------------------------------------------------ Islamic-style star patterns
def islamic_pattern(rng, W, H, pal):
    cols = pal.pick(rng, 3)
    bg = pal.bg
    gold = rng.choice(["#D4AF37", "#E0B84F", "#F4ECD8", "#FFFFFF"]) if pal.dark_bg else rng.choice(["#B8902F", "#14213D", "#1F2937"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    fold = rng.choice([8, 8, 6])
    n = rng.choice([4, 5, 6, 8])                         # stars across
    a = W / n
    seamless = abs(W - H) < 1
    rows = int(round(H / a)) if seamless else int(math.ceil(H / a)) + 1
    lw = a * 0.035
    strap = mix(gold, bg, 0.0)
    if fold == 8:
        R = a / 2
        ri = R * math.cos(math.pi / 4) / math.cos(math.pi / 8)
        centres = [(i * a, j * a) for j in range(rows + 1) for i in range(n + 1)]
        for x, y in centres:                             # crosses show through from the background
            pen(star(x, y, R, ri, 8, rot=0), fill=cols[0])
        for x, y in centres:
            pen(star(x, y, R * 0.55, R * 0.55 * ri / R, 8, rot=math.pi / 8), fill=cols[1])
            pen(circle(x, y, R * 0.16), fill=cols[2 % len(cols)])
        for x, y in [((i + 0.5) * a, (j + 0.5) * a) for j in range(rows) for i in range(n)]:
            pen(regular_polygon(x, y, a * 0.12, 4, math.pi / 4), fill=cols[2 % len(cols)])
        for x, y in centres:
            pen(star(x, y, R, ri, 8, rot=0), stroke=strap, width=lw, join="miter")
        name, word = "Eight Pointed Star", "8-point stars and crosses"
    else:
        dx, dy = a, a * math.sqrt(3) / 2
        R = a / 2
        rws = int(math.ceil(H / dy)) + 1
        centres = [(i * dx + (dx / 2 if j % 2 else 0), j * dy) for j in range(rws + 1) for i in range(-1, n + 2)]
        for x, y in centres:
            pen(regular_polygon(x, y, a / math.sqrt(3) + 1, 6, math.pi / 6), fill=cols[1])
        for x, y in centres:
            pen(star(x, y, R * 1.0, R * 0.58, 6, rot=0), fill=cols[0])
            pen(regular_polygon(x, y, R * 0.3, 6, 0), fill=cols[2 % len(cols)])
        for x, y in centres:
            pen(star(x, y, R * 1.0, R * 0.58, 6, rot=0), stroke=strap, width=lw, join="miter")
        name, word = "Six Pointed Star", "6-point stars and hexagons"
        seamless = False
    cn = _cols_txt(cols[:2])
    full = (f"{'Seamless ' if seamless else ''}Islamic Geometric Pattern with {name}s, {cn} Arabic Mosaic Background, "
            f"Vector Ornament for Ramadan, Eid and Moroccan Tile Designs")
    shorts = [f"{'Seamless ' if seamless else ''}Islamic Geometric Pattern", "Islamic Geometric Pattern", "Arabic Pattern"]
    desc = f"{'Seamless ' if seamless else ''}Islamic-style geometric pattern of {word} with interlaced lines, in {cn.lower()}."
    return doc, {"kind": "ornament", "style": "islamic_pattern", "subject": "Islamic Geometric Pattern",
                 "motifs": ["islamic pattern", "star", "geometric", "mosaic"],
                 "tags": ["islamic", "arabic", "geometric", "pattern", "mosaic", "moroccan", "tile", "ramadan", "eid", "oriental",
                          "star", "ornament", "arabesque", "background"] + (["seamless", "repeat"] if seamless else []),
                 "colors": [bg] + cols, "bg": bg, "size_class": "design_elements", "title_parts": (full, shorts, desc),
                 "must": ["islamic pattern", "geometric", "arabic"], "generic_key": "geometric", "seamless": seamless}


STYLES = {"mandala": "Mandala (color or coloring page)", "sacred_geometry": "Sacred geometry symbols",
          "islamic_pattern": "Islamic star patterns"}
GENERATORS = {"mandala": mandala, "sacred_geometry": sacred_geometry, "islamic_pattern": islamic_pattern}
