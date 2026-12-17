"""Design elements: decorative page borders, corner decorations, wreath frames, hanging garlands and divider sets.

Every style takes its motifs from a theme. With a holiday chosen (the Holiday setting) the theme is that holiday,
so "Design elements" + "Christmas" makes Christmas borders, wreaths and garlands. Without one, an evergreen theme
is used: floral, botanical, hearts, stars, fruit or celebration."""
import math

from . import botan as B

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix, luminance, contrast
from .brand import Pen, _join
from . import seasons as S

EVERGREEN = {
    "floral": ("Floral", [S.mo_flower, S.mo_daisy, S.mo_tulip, S.mo_leaf], ["floral", "flowers", "spring", "botanical", "blossom", "garden"]),
    "botanical": ("Botanical", [S.mo_leaf, S.mo_leaf, S.mo_flower, S.mo_blossom], ["botanical", "leaves", "greenery", "nature", "foliage", "plant"]),
    "hearts": ("Hearts", [S.mo_heart, S.mo_heart, S.mo_dot], ["hearts", "love", "romantic", "cute", "wedding", "valentine"]),
    "stars": ("Stars", [S.mo_star, S.mo_sparkle_s, S.mo_dot], ["stars", "sparkle", "twinkle", "night", "magic", "celestial"]),
    "fruit": ("Fruit", [S.mo_apple, S.mo_watermelon, S.mo_leaf], ["fruit", "summer", "fresh", "healthy", "kitchen", "food"]),
    "celebration": ("Celebration", [S.mo_confetti, S.mo_star, S.mo_firework, S.mo_sparkle_s], ["celebration", "party", "birthday", "confetti", "fun", "festive"]),
}


def _theme(rng, pal):
    if pal.season and pal.season in S.SEASONS:
        se = S.SEASONS[pal.season]
        motifs = [m for m in se["motifs"] if m is not S.mo_dot] or se["motifs"]
        return se["label"], motifs, se["keywords"][:6], True
    k = rng.choice(list(EVERGREEN))
    label, motifs, kw = EVERGREEN[k]
    return label, motifs, kw, False


class _Painter:
    """Draws theme motifs in the palette's colors and remembers which kinds were used (for the title)."""

    def __init__(self, doc, pal, rng, motifs):
        self.doc, self.pal, self.rng, self.motifs = doc, pal, rng, motifs
        self.ctx = S.context(pal, rng)
        self.cols = [c for c in pal.colors if contrast(c, pal.bg) > 1.25] or pal.colors[:]
        self.kinds = []

    def __call__(self, x, y, size, fn=None, rot=0.0, col=None, layer="Motifs"):
        fn = fn or self.rng.choice(self.motifs)
        parts, kind = fn(rot)
        if fn is not S.mo_dot and kind not in self.kinds:
            self.kinds.append(kind)
        col = col or self.rng.choice([c for c in self.cols if c != self.ctx["leaf"]] or self.cols)
        accent = self.rng.choice([c for c in self.cols if c not in (col, self.ctx["leaf"])] or self.cols)
        for sh in S.paint(parts, size, x, y, col, accent, self.ctx):
            self.doc.add(layer, sh)
        return kind


def _info(style, subj, full, shorts, desc, tags, pal, must, kinds):
    return {"kind": "ornament", "style": style, "subject": subj, "motifs": kinds[:6],
            "tags": ["design elements", "decoration", "decorative", "vector", "clipart", "isolated", "template", "print", "card",
                     "invitation", "scrapbook"] + tags + kinds[:5],
            "colors": [pal.bg] + pal.colors[:4], "bg": pal.bg, "size_class": "design_elements",
            "title_parts": (full, shorts, desc), "must": must, "generic_key": "logo"}


def _cols_words(pal):
    from .palettes import color_name
    names = list(dict.fromkeys(color_name(c).title() for c in pal.colors[:3]))
    return " and ".join(names[:2])


# ------------------------------------------------------------------ page border made of motifs
def motif_border(rng, W, H, pal):
    label, motifs, kw, seasonal = _theme(rng, pal)
    doc = Doc(W, H, pal.bg)
    pen = Pen(doc)
    p = _Painter(doc, pal, rng, motifs)
    s = min(W, H)
    sz = s * rng.uniform(0.055, 0.085)
    m = s * rng.uniform(0.04, 0.07) + sz / 2
    layout = rng.choice(["full", "full", "full", "top_bottom"])
    gap = sz * rng.uniform(1.15, 1.6)
    seq = rng.random() < 0.6                         # a repeating order looks tidier than random
    order = motifs[:]
    rng.shuffle(order)
    k = [0]

    def nxt():
        k[0] += 1
        return order[k[0] % len(order)] if seq else None

    line_col = rng.choice(p.cols)
    corners = [(m, m), (W - m, m), (W - m, H - m), (m, H - m)]
    for cx, cy in corners:                           # corners a little bigger
        p(cx, cy, sz * 1.35, nxt(), rng.uniform(-0.2, 0.2))
    edges = [((m, m), (W - m, m)), ((m, H - m), (W - m, H - m))]
    if layout == "full":
        edges += [((m, m), (m, H - m)), ((W - m, m), (W - m, H - m))]
    for (x0, y0), (x1, y1) in edges:
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int((L - 2 * sz * 1.35) / gap))
        for i in range(n):
            t = (sz * 1.35 + (L - 2 * sz * 1.35) * (i + 0.5) / n) / L
            p(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, sz * rng.uniform(0.85, 1.05), nxt(), rng.uniform(-0.25, 0.25))
    if rng.random() < 0.7:                           # thin frame line inside the motifs
        inset = m + sz * 1.05
        if layout == "full":
            pen(rect(inset, inset, W - 2 * inset, H - 2 * inset), stroke=line_col, width=s * 0.003)
            if rng.random() < 0.5:
                d = s * 0.012
                pen(rect(inset + d, inset + d, W - 2 * inset - 2 * d, H - 2 * inset - 2 * d), stroke=line_col, width=s * 0.0015)
        else:
            for y in (inset, H - inset):
                pen(Path().M(inset, y).L(W - inset, y), stroke=line_col, width=s * 0.003)
    kinds = p.kinds
    what = "Page Border Frame" if layout == "full" else "Top and Bottom Border"
    full = (f"{label} {what} with {_join([x.title() for x in kinds[:3]])}, Decorative {_cols_words(pal)} Vector Border "
            f"with Blank Copy Space for Cards, Invitations and Flyers")
    shorts = [f"{label} {what} with Copy Space", f"{label} {what}", f"{label} Border"]
    desc = f"Decorative {label.lower()} border made of {', '.join(kinds[:4])}, with a blank space in the middle for text."
    return doc, _info("motif_border", f"{label} Border", full, shorts, desc,
                      ["border", "frame", "page border", "copy space", "blank", "stationery"] + kw, pal,
                      ["border", "frame", label.lower()], kinds)


# ------------------------------------------------------------------ corner decorations
def _flourish(pen, x, y, sx, sy, L, col, w):
    """A curly line running along two edges out of a corner (sx, sy = which way the edges go)."""
    for horiz in (True, False):
        pts = []
        for i in range(31):
            t = i / 30
            a = t * L
            b = math.sin(t * math.pi * 2.0) * L * 0.035 * (1 - t)
            pts.append((x + sx * a, y + sy * b) if horiz else (x + sx * b, y + sy * a))
        pen(smooth_open(pts), stroke=col, width=w * (1.0 if horiz else 1.0), cap="round")
        ex, ey = pts[-1]
        r = L * 0.05
        curl = [(ex + (sx if horiz else 0) * r * math.sin(a2) - (0 if horiz else sx) * r * (1 - math.cos(a2)),
                 ey - (sy if horiz else 0) * r * (1 - math.cos(a2)) + (0 if horiz else sy) * r * math.sin(a2))
                for a2 in [k * 0.3 for k in range(16)]]
        pen(smooth_open(curl), stroke=col, width=w * 0.8, cap="round")


def corner_set(rng, W, H, pal):
    label, motifs, kw, seasonal = _theme(rng, pal)
    doc = Doc(W, H, pal.bg)
    pen = Pen(doc)
    p = _Painter(doc, pal, rng, motifs)
    s = min(W, H)
    m = s * 0.06
    which = rng.choice(["all", "all", "all", "diagonal"])
    corners = {"all": [0, 1, 2, 3], "diagonal": [0, 2], "top": [0, 1]}[which]
    col = rng.choice(p.cols)
    sz = s * rng.uniform(0.11, 0.14)
    if rng.random() < 0.6:                                   # a thin frame line linking the corners
        fm = m + sz * 0.15
        pen(rect(fm, fm, W - 2 * fm, H - 2 * fm), stroke=mix(col, pal.bg, 0.45), width=s * 0.003)
    flour = rng.random() < 0.75
    for ci in corners:
        x, y = [(m, m), (W - m, m), (W - m, H - m), (m, H - m)][ci]
        sx, sy = [(1, 1), (-1, 1), (-1, -1), (1, -1)][ci]
        if flour:
            _flourish(pen, x, y, sx, sy, s * rng.uniform(0.4, 0.5), col, s * 0.005)
        p(x + sx * sz * 0.45, y + sy * sz * 0.45, sz * 1.3, None, rng.uniform(-0.3, 0.3))
        for k, f in enumerate((1.3, 2.25, 3.1, 3.85)):    # smaller motifs running out along both edges
            r = sz * (0.85 - 0.15 * k)
            p(x + sx * sz * f * 1.05, y + sy * sz * 0.15, r, None, rng.uniform(-0.4, 0.4))
            p(x + sx * sz * 0.15, y + sy * sz * f * 1.05, r, None, rng.uniform(-0.4, 0.4))
    kinds = p.kinds
    full = (f"{label} Corner Decorations{' with Flourishes' if flour else ''}, {_join([x.title() for x in kinds[:3]])} Corner Border "
            f"Elements in {_cols_words(pal)}, Vector Frame Corners for Cards and Invitations")
    shorts = [f"{label} Corner Decorations", f"{label} Corner Border", f"{label} Corners"]
    desc = f"Decorative {label.lower()} corners with {', '.join(kinds[:4])}{' and curly flourish lines' if flour else ''}."
    return doc, _info("corner_set", f"{label} Corners", full, shorts, desc,
                      ["corner", "corners", "corner border", "frame", "flourish", "ornamental", "copy space"] + kw, pal,
                      ["corner", "border", label.lower()], kinds)


# ------------------------------------------------------------------ wreath
def _leaf(pen, x, y, L, ang, col):
    pen(ellipse(x + math.cos(ang) * L * 0.5, y + math.sin(ang) * L * 0.5, L * 0.5, L * 0.2, ang), fill=col)
    pen(Path().M(x, y).L(x + math.cos(ang) * L * 0.9, y + math.sin(ang) * L * 0.9), stroke=shade(col, -0.25), width=L * 0.04)


def wreath_frame(rng, W, H, pal):
    label, motifs, kw, seasonal = _theme(rng, pal)
    doc = Doc(W, H, pal.bg)
    pen = Pen(doc)
    p = _Painter(doc, pal, rng, motifs)
    s = min(W, H)
    cx, cy = W / 2, H / 2
    R = s * rng.uniform(0.3, 0.37)
    leaf = p.ctx["leaf"]
    if pal.season in ("halloween", "autumn", "thanksgiving", "dia_muertos", "oktoberfest"):
        leaf = rng.choice(["#C8642B", "#B5541F", "#A0522D", "#D98E32"])       # autumn leaves
    elif pal.season in ("winter", "hanukkah"):
        leaf = rng.choice(["#4F6D7A", "#6C8EA4", "#3E5C50"])                   # frosty greens and blues
    greens = [leaf, shade(leaf, -0.2), shade(leaf, 0.15), mix(leaf, "#6B8F71", 0.35)]
    shape = rng.choice(["full", "full", "full", "half"])
    a0, a1 = (0, 2 * math.pi) if shape == "full" else (math.pi * 0.05, math.pi * 0.95)
    if shape == "half":
        cy = H * 0.42
    euc = [mix(g, "#A9BFB8", 0.4) for g in greens[:3]]
    nseg = 14 if shape == "full" else 8
    direction = rng.choice([1, -1])
    for layer_k, off in enumerate((0.05, -0.05, 0.0)):  # overlapping sprigs laid round the ring, all leaning the same way
        for i in range(nseg):
            t = (i + 0.5 * layer_k) / nseg
            a = a0 + (a1 - a0) * t
            rr = R * (1 + off)
            x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
            tang = a + direction * math.pi / 2
            L = (a1 - a0) * R / nseg * 1.45
            kind = (i + layer_k) % 3
            if kind == 0:
                B.eucalyptus(pen, x, y, L * 0.8, tang, euc, rng, curve=direction * L * 0.8 / R, n=6)
            elif kind == 1:
                B.sprig(pen, x, y, L, tang, greens, rng, curve=direction * L / R * 0.8, leaves=7, size=0.3)
            else:
                B.sprig(pen, x, y, L * 0.9, tang + direction * 0.15, greens[1:], rng, curve=direction * L / R, leaves=9, size=0.22, spread=0.55)
    m_n = rng.randint(9, 15) if shape == "full" else rng.randint(6, 9)
    for i in range(m_n):
        t = (i + 0.5) / m_n
        a = a0 + (a1 - a0) * t + rng.uniform(-0.08, 0.08)
        rr = R * (1 + rng.uniform(-0.05, 0.05))
        p(cx + rr * math.cos(a), cy + rr * math.sin(a), s * rng.uniform(0.045, 0.065), None, rng.uniform(-0.3, 0.3))
    if rng.random() < 0.6:                              # a bow
        bc = rng.choice(p.cols)
        bx, by = (cx, cy + R) if shape == "full" else (cx, cy + R)
        bs = s * 0.05
        for sx in (-1, 1):
            pen(ellipse(bx + sx * bs * 0.9, by - bs * 0.1, bs, bs * 0.5, sx * 0.35), fill=bc)
            pen(polygon([(bx, by), (bx + sx * bs * 0.9, by + bs * 2.0), (bx + sx * bs * 0.3, by + bs * 1.9)]), fill=shade(bc, -0.12))
        pen(circle(bx, by, bs * 0.32), fill=shade(bc, -0.2))
    kinds = p.kinds
    what = "Wreath Frame" if shape == "full" else "Half Wreath Frame"
    full = (f"{label} {what} with Leaves and {_join([x.title() for x in kinds[:3]])}, Round {_cols_words(pal)} Vector Wreath "
            f"with Copy Space for Greeting Cards, Invitations and Labels")
    shorts = [f"{label} {what} with Copy Space", f"{label} {what}", f"{label} Wreath"]
    desc = f"A round {label.lower()} wreath of leaves with {', '.join(kinds[:4])}, leaving the middle free for text."
    return doc, _info("wreath_frame", f"{label} Wreath", full, shorts, desc,
                      ["wreath", "frame", "round frame", "circle frame", "leaves", "copy space", "greeting card"] + kw, pal,
                      ["wreath", "frame", label.lower()], kinds)


# ------------------------------------------------------------------ hanging garland
def garland(rng, W, H, pal):
    label, motifs, kw, seasonal = _theme(rng, pal)
    doc = Doc(W, H, pal.bg)
    pen = Pen(doc)
    p = _Painter(doc, pal, rng, motifs)
    s = min(W, H)
    lights = pal.season in ("christmas", "new_year", "winter", "diwali", "hanukkah") and rng.random() < 0.6
    flags = not lights and rng.random() < 0.35
    strands = rng.choice([1, 2, 2, 3]) if (lights or flags) else rng.choice([1, 1, 2])
    wire = shade(p.ctx["leaf"], -0.4) if lights else rng.choice([mix(p.ctx["ink"], pal.bg, 0.3), p.ctx["ink"]])
    kind_word = "String Lights" if lights else "Bunting Flags" if flags else "Hanging Garland"
    for k in range(strands):
        x0, x1 = -W * 0.02, W * 1.02                   # every strand runs edge to edge, the lower ones sag more
        if k == 0:
            sag0 = H * rng.uniform(0.1, 0.16)
        y0 = H * (0.03 + (0.15 if (lights or flags) else 0.1) * k)   # strands hang one under another, never crossing
        sag = sag0 * (1 + 0.15 * k)
        pts = [(x0 + (x1 - x0) * i / 40, y0 + sag * math.sin(math.pi * i / 40)) for i in range(41)]
        pen(smooth_open(pts), stroke=wire, width=s * 0.004)
        if not lights and not flags:                    # a leafy vine wound along the cord
            vg = [p.ctx["leaf"], shade(p.ctx["leaf"], -0.2), shade(p.ctx["leaf"], 0.15)]
            for i in range(0, 40, 2):
                ax, ay = pts[i]
                bx_, by_ = pts[i + 1]
                ang0 = math.atan2(by_ - ay, bx_ - ax)
                B.sprig(pen, ax, ay, s * 0.12, ang0 + rng.uniform(-0.3, 0.3), vg, rng, curve=0.3, leaves=5, size=0.32)
        n = max(5, int((x1 - x0) / (s * rng.uniform(0.09, 0.12))))
        for i in range(n):
            t = (i + 0.5) / n
            x = x0 + (x1 - x0) * t
            y = y0 + sag * math.sin(math.pi * t)
            slope = sag * math.pi * math.cos(math.pi * t) / (x1 - x0)
            ang = math.atan(slope)
            if lights:
                c = p.cols[i % len(p.cols)]
                bw = s * 0.024
                pen(rect(x - bw * 0.35, y, bw * 0.7, bw * 0.6), fill="#4A4A4A")
                bx, by = x - math.sin(ang) * bw * 1.6, y + math.cos(ang) * bw * 1.6
                for g in range(5):                     # glow
                    pen(circle(bx, by, bw * (2.4 - g * 0.3)), fill=mix(pal.bg, c, 0.04 + 0.05 * g))
                pen(ellipse(bx, by, bw * 0.55, bw * 0.95, ang), fill=c)
            elif flags:
                c = p.cols[i % len(p.cols)]
                fw = (x1 - x0) / n * 0.46
                ca, sa = math.cos(ang), math.sin(ang)
                A, Bp, C = (x - fw * ca, y - fw * sa), (x + fw * ca, y + fw * sa), (x - sa * fw * 2.1, y + ca * fw * 2.1)
                pen(polygon([A, Bp, C]), fill=c)
                pat = i % 3
                if pat == 0:                            # dots
                    for u, v in ((0.0, 0.35), (-0.25, 0.15), (0.25, 0.15), (0.0, 0.65)):
                        px_, py_ = x + ca * fw * u - sa * fw * 2.1 * v, y + sa * fw * u + ca * fw * 2.1 * v
                        pen(circle(px_, py_, fw * 0.1), fill=mix(c, "#FFFFFF", 0.6))
                elif pat == 1:                          # a stripe
                    v0, v1 = 0.18, 0.32
                    pen(polygon([(A[0] + (C[0] - A[0]) * v0, A[1] + (C[1] - A[1]) * v0), (Bp[0] + (C[0] - Bp[0]) * v0, Bp[1] + (C[1] - Bp[1]) * v0),
                                 (Bp[0] + (C[0] - Bp[0]) * v1, Bp[1] + (C[1] - Bp[1]) * v1), (A[0] + (C[0] - A[0]) * v1, A[1] + (C[1] - A[1]) * v1)]),
                        fill=mix(c, "#FFFFFF", 0.55))
                pen(polygon([A, Bp], closed=False), stroke=wire, width=s * 0.004)
            else:
                drop = s * rng.uniform(0.04, 0.12)
                pen(Path().M(x, y).L(x, y + drop), stroke=wire, width=s * 0.002)
                p(x, y + drop + s * 0.04, s * rng.uniform(0.06, 0.08))
    if flags or lights:
        p.kinds = [kind_word.lower()] + p.kinds
    kinds = p.kinds or [kind_word.lower()]
    extra = f" with {_join([x.title() for x in kinds[:3]])}" if not lights and not flags else ""
    full = (f"{label} {kind_word}{extra} Hanging Across the Top, Festive {_cols_words(pal)} Vector Decoration with Copy Space "
            f"for Party Banners, Cards and Posters")
    shorts = [f"{label} {kind_word} Decoration", f"{label} {kind_word}", f"{label} Garland"]
    desc = f"{label} {kind_word.lower()} hanging across the top{', ' + ', '.join(kinds[:3]) if extra else ''}, with copy space below."
    return doc, _info("garland", f"{label} {kind_word}", full, shorts, desc,
                      ["garland", "hanging", "decoration", "party", "header", "copy space", "festive"]
                      + (["string lights", "fairy lights", "bulbs"] if lights else ["bunting", "flags", "pennant"] if flags else []) + kw,
                      pal, ["garland", "decoration", label.lower()], kinds)


# ------------------------------------------------------------------ divider set
def dividers(rng, W, H, pal):
    label, motifs, kw, seasonal = _theme(rng, pal)
    doc = Doc(W, H, pal.bg)
    pen = Pen(doc)
    p = _Painter(doc, pal, rng, motifs)
    s = min(W, H)
    rows = rng.choice([6, 7, 8]) if H >= W else rng.choice([5, 6])
    cols = 1 if W <= H * 1.2 else 2
    n = rows * cols
    cw, rh = W / cols, H / (rows + 0.6)
    col = rng.choice(p.cols)
    w = s * 0.003
    kinds_d = ["center", "three", "dots", "wave", "double", "flourish"]
    for i in range(n):
        x0 = cw * (i % cols) + cw * 0.08
        x1 = cw * (i % cols + 1) - cw * 0.08
        y = rh * (i // cols + 0.8)
        cx = (x0 + x1) / 2
        ms = rh * 0.32
        kd = kinds_d[i % len(kinds_d)] if i < len(kinds_d) else rng.choice(kinds_d)
        c = rng.choice(p.cols) if rng.random() < 0.3 else col
        if kd == "center":
            p(cx, y, ms)
            for sx in (-1, 1):
                pen(Path().M(cx + sx * ms * 0.8, y).L(cx + sx * (x1 - cx), y), stroke=c, width=w)
                pen(circle(cx + sx * (x1 - cx), y, w * 2.2), fill=c)
        elif kd == "three":
            for k in (-1, 0, 1):
                p(cx + k * ms * 1.5, y, ms * (1 if k == 0 else 0.7))
            for sx in (-1, 1):
                pen(Path().M(cx + sx * ms * 2.3, y).L(cx + sx * (x1 - cx), y), stroke=c, width=w)
        elif kd == "dots":
            dd = ms * 0.35
            xx = x0
            while xx < cx - ms:
                pen(circle(xx, y, w * 1.6), fill=c)
                xx += dd
            xx = x1
            while xx > cx + ms:
                pen(circle(xx, y, w * 1.6), fill=c)
                xx -= dd
            p(cx, y, ms)
        elif kd == "wave":
            for sx in (-1, 1):
                pts = [(cx + sx * (ms * 0.8 + (x1 - cx - ms * 0.8) * t / 30), y + math.sin(t / 30 * math.pi * 6) * ms * 0.12) for t in range(31)]
                pen(smooth_open(pts), stroke=c, width=w)
            p(cx, y, ms * 0.9)
        elif kd == "double":
            for sx in (-1, 1):
                for dy in (-ms * 0.1, ms * 0.1):
                    pen(Path().M(cx + sx * ms * 0.8, y + dy).L(cx + sx * (x1 - cx) * (0.9 if dy > 0 else 1), y + dy), stroke=c, width=w * 0.8)
                pen(polygon([(cx + sx * (x1 - cx) * 1.0, y), (cx + sx * (x1 - cx) * 0.96, y - ms * 0.15),
                             (cx + sx * (x1 - cx) * 0.92, y), (cx + sx * (x1 - cx) * 0.96, y + ms * 0.15)]), fill=c)
            p(cx, y, ms * 0.9)
        else:
            for sx in (-1, 1):
                pts = []
                for t in range(41):
                    u = t / 40
                    pts.append((cx + sx * (ms * 0.8 + (x1 - cx - ms * 0.8) * u), y - math.sin(u * math.pi) * ms * 0.25))
                pen(smooth_open(pts), stroke=c, width=w)
                ex = cx + sx * (x1 - cx)
                curl = [(ex - sx * ms * 0.2 * (1 - math.cos(a)), y - ms * 0.2 * math.sin(a)) for a in [k * 0.35 for k in range(16)]]
                pen(smooth_open(curl), stroke=c, width=w * 0.9)
            p(cx, y, ms)
    kinds = p.kinds
    full = (f"Set of {n} {label} Dividers, Decorative Text Separator Lines with {_join([x.title() for x in kinds[:3]])}, "
            f"{_cols_words(pal)} Vector Design Elements for Cards, Invitations and Blogs")
    shorts = [f"Set of {n} {label} Dividers", f"{label} Text Dividers", f"{label} Dividers"]
    desc = f"{n} decorative {label.lower()} divider lines with {', '.join(kinds[:4])}, dots, waves and flourishes."
    return doc, _info("dividers", f"{label} Dividers", full, shorts, desc,
                      ["divider", "dividers", "separator", "line", "text divider", "header", "ornamental", "set"] + kw, pal,
                      ["divider", "design elements", label.lower()], kinds)


STYLES = {"motif_border": "Page border of motifs", "corner_set": "Corner decorations", "wreath_frame": "Wreath frame",
          "garland": "Hanging garland / lights / bunting", "dividers": "Divider set"}
GENERATORS = {"motif_border": motif_border, "corner_set": corner_set, "wreath_frame": wreath_frame, "garland": garland,
              "dividers": dividers}
