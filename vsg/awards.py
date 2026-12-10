"""More certificates and awards: certificate templates in six layouts (corner ribbons, waves, side band, header band,
ornate double frame, geometric shards), trophy sets, hanging medals on striped ribbons, and winner emblems.
Colours come from the chosen palette most of the time, so changing the palette changes the design."""
import math

from .core import Doc, Path, rect, rounded_rect, circle, ellipse, polygon, star, regular_polygon, smooth_open, smooth_closed, \
    smooth_area, shade, mix, contrast, luminance
from .brand import Pen, GOLD, SILVER, BRONZE, INKS, CREAMS, CERT_KINDS, _rosette, _laurel, _cols_txt, _join

METALS = {"gold": ("#D4AF37", "#F5DC7A", "#9C7A1C"), "silver": ("#B4BAC2", "#E8ECF0", "#7B828B"),
          "bronze": ("#B87333", "#E3A06A", "#7A4A1E"), "rose": ("#C98A7A", "#F0C3B5", "#8E5546")}


def _sat(c):
    c = c.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    mx, mn = max(r, g, b), min(r, g, b)
    return 0 if mx == 0 else (mx - mn) / mx


def _scheme(rng, pal):
    """(paper, ink, accent, metal name). Usually built from the palette: its darkest colour as ink and its most colourful
    one as accent; sometimes the classic navy-and-gold."""
    metal = rng.choice(["gold", "gold", "silver", "bronze", "rose"])
    cs = list(pal.colors) + [pal.bg]
    if rng.random() < 0.3 or len(cs) < 2:
        return rng.choice(CREAMS), rng.choice(INKS), rng.choice(GOLD), "gold"
    ink = min(cs, key=luminance)
    if luminance(ink) > 0.12:
        ink = shade(ink, -0.55 if luminance(ink) > 0.3 else -0.35)
    acc = max((c for c in cs if c != ink), key=lambda c: _sat(c) * (1.0 - abs(luminance(c) - 0.35)))
    if contrast(acc, "#FFFFFF") < 1.6:
        acc = shade(acc, -0.35)
    paper = rng.choice(CREAMS) if rng.random() < 0.6 else mix(acc, "#FFFFFF", rng.uniform(0.9, 0.95))
    return paper, ink, acc, metal


def _metal(name):
    return METALS[name]


# ------------------------------------------------------------------ certificate text block
def _body(pen, rng, x0, x1, ytop, ybot, ink, acc, paper, kind, s, title_col=None, align_seal=True, seal=None):
    """Title, subtitle, presented-to line, name, description lines and date / signature lines, filling x0..x1 and
    ytop..ybot. Returns the y of the signature line."""
    cx, w = (x0 + x1) / 2, x1 - x0
    H = ybot - ytop
    th = min(s * 0.085, w * 0.11)
    y = ytop + H * 0.08 + th * 0.5
    title = rng.choice(["CERTIFICATE", "CERTIFICATE", "AWARD", "DIPLOMA"]) if kind != "AWARD" else "AWARD"
    pen.text(title, cx, y, th, title_col or ink, w * 0.86, 1.6, role="heading")
    y += th * 1.15
    sub = f"OF {kind}" if title != "AWARD" else rng.choice(["OF EXCELLENCE", "OF HONOR", "OF MERIT"])
    sw = pen.text(sub, cx, y, th * 0.34, acc, w * 0.6, 1.8)
    for k in (-1, 1):
        a = cx + k * (sw / 2 + s * 0.018)
        pen(Path().M(a, y).L(a + k * w * 0.12, y), stroke=acc, width=s * 0.0028)
    y += th * 0.95
    pen.text(rng.choice(["THIS CERTIFICATE IS PROUDLY PRESENTED TO", "THIS IS TO CERTIFY THAT", "PRESENTED TO", "IS HEREBY AWARDED TO"]),
             cx, y, th * 0.19, mix(ink, paper, 0.3), w * 0.7, 1.3)
    y += th * 0.95
    pen.text(rng.choice(["NAME SURNAME", "YOUR NAME HERE", "Name Surname"]), cx, y, th * 0.55, ink, w * 0.8, 1.3,
             role=rng.choice(["heading", "body"]))
    y += th * 0.55
    pen(Path().M(cx - w * 0.36, y).L(cx + w * 0.36, y), stroke=acc, width=s * 0.0028)
    sig_y = ybot - H * 0.1
    room = sig_y - H * 0.12 - (y + th * 0.4)
    nl = 3 if room > th * 1.2 else 2
    step = min(th * 0.42, max(room, th * 0.5) / (nl + 0.4))
    y += th * 0.4 + max(0.0, room - step * nl) * 0.35
    for k in range(nl):
        lw = w * (0.7 - 0.06 * k) if k < nl - 1 else w * 0.38
        pen(rounded_rect(cx - lw / 2, y + k * step, lw, th * 0.085, th * 0.042), fill=mix(ink, paper, 0.78))
    pen.text_bottom = y + (nl - 1) * step + th * 0.1
    spread = w * (0.32 if seal else 0.3)
    for side, lab in ((-1, "DATE"), (1, "SIGNATURE")):
        sx = cx + side * spread
        half = w * 0.13
        pen(Path().M(sx - half, sig_y).L(sx + half, sig_y), stroke=ink, width=s * 0.0024)
        pen.text(lab, sx, sig_y + th * 0.28, th * 0.16, mix(ink, paper, 0.35), w * 0.25, 1.4)
    return sig_y


def _seal(pen, rng, cx, cy, r, metal, ink, kind="rosette"):
    base, light, dark = _metal(metal)
    if kind == "rosette":
        _rosette(pen, cx, cy, r, base, dark, light, [rng.choice(["AWARD", "BEST", "WINNER", "1ST", str(rng.randint(2025, 2027))])],
                 ribbons=True, ink=shade(base, -0.5))
    elif kind == "seal":
        pen(star(cx, cy, r, r * 0.88, 36), fill=base)
        pen(circle(cx, cy, r * 0.8), fill=dark)
        pen(circle(cx, cy, r * 0.74), fill=base)
        pen(circle(cx, cy, r * 0.62), stroke=light, width=r * 0.03)
        pen(star(cx, cy, r * 0.32, r * 0.13, 5), fill=shade(base, -0.45))
    else:   # badge with a laurel
        pen(circle(cx, cy, r), fill=ink)
        pen(circle(cx, cy, r * 0.9), stroke=base, width=r * 0.05)
        _laurel(pen, cx, cy, r * 0.68, base, leaves=7, gap=0.6)
        pen(star(cx, cy - r * 0.05, r * 0.24, r * 0.1, 5), fill=base)


def certificate_plus(rng, W, H, pal):
    """Certificate templates in six layouts, coloured from the palette."""
    paper, ink, acc, metal = _scheme(rng, pal)
    base, light, dark = _metal(metal)
    doc = Doc(W, H, paper)
    pen = Pen(doc)
    s = min(W, H)
    layout = rng.choice(["corners", "waves", "side", "header", "ornate", "shards"])
    kind = rng.choice(CERT_KINDS)
    pen(rect(0, 0, W, H), fill=paper)
    m = s * 0.05
    x0, x1, y0, y1 = m * 2, W - m * 2, m * 1.6, H - m * 1.6
    seal_kind = rng.choice(["rosette", "seal", "laurel"])
    seal_at = "bottom"
    if layout == "corners":
        a = s * rng.uniform(0.28, 0.4)
        for (px, py, dx, dy) in ((0, 0, 1, 1), (W, H, -1, -1)) if rng.random() < 0.7 else ((0, 0, 1, 1), (W, 0, -1, 1), (0, H, 1, -1), (W, H, -1, -1)):
            bands = [(ink, 1.0), (acc, 0.82), (base, 0.66)]
            for col, f in bands:
                pen(polygon([(px, py), (px + dx * a * f, py), (px, py + dy * a * f)]), fill=col)
            pen(polygon([(px, py), (px + dx * a * 0.6, py), (px, py + dy * a * 0.6)]), fill=paper)
        pen(rect(m, m, W - 2 * m, H - 2 * m), stroke=mix(ink, paper, 0.6), width=s * 0.002)
        what = "Diagonal Corner Ribbons"
    elif layout == "waves":
        for top in (True, False):
            for k, col in enumerate((base, acc, ink)):
                amp = s * (0.05 + k * 0.01)
                yb = (H * (0.09 + 0.035 * (2 - k))) if top else (H * (0.91 - 0.035 * (2 - k)))
                ph = rng.uniform(0, 6.28)
                pts = [(W * i / 40, yb + amp * math.sin(i / 40 * math.pi * 2 * 1.1 + ph + k * 0.6)) for i in range(41)]
                edge = [(W, 0), (0, 0)] if top else [(W, H), (0, H)]
                pen(smooth_area(pts, edge), fill=col)
        y0, y1 = H * 0.17, H * 0.78
        what = "Flowing Waves"
    elif layout == "side":
        bw = W * rng.uniform(0.22, 0.28) if W >= H else W * 0.18
        left = rng.random() < 0.7
        bx = 0 if left else W - bw
        pen(rect(bx, 0, bw, H), fill=ink)
        pen(rect(bx + (bw if left else 0) - s * 0.012 * (1 if left else -1) * 0 - (s * 0.012 if left else 0), 0, s * 0.012, H), fill=base)
        for k in range(3):
            pen(rect(bx + bw * (0.2 + k * 0.08), 0, bw * 0.04, H), fill=mix(acc, ink, 0.5))
        x0, x1 = (bw + m, W - m * 1.2) if left else (m * 1.2, W - bw - m)
        cxs = bx + bw / 2
        r = min(bw * 0.36, s * 0.1)
        rib_w = r * 0.9
        pen(polygon([(cxs - rib_w / 2, 0), (cxs + rib_w / 2, 0), (cxs + rib_w / 2, H * 0.35), (cxs - rib_w / 2, H * 0.35)]), fill=acc)
        _seal(pen, rng, cxs, H * 0.38, r, metal, ink, seal_kind)
        seal_at = "side"
        what = "Side Band and Ribbon"
    elif layout == "header":
        hh = H * rng.uniform(0.26, 0.32)
        pen(rect(0, 0, W, hh), fill=ink)
        pen(rect(0, hh, W, s * 0.012), fill=base)
        for k in range(14):                                # faint diagonal rays in the header
            xa = W * k / 13
            pen(polygon([(xa, 0), (xa + W * 0.025, 0), (xa - W * 0.08, hh), (xa - W * 0.105, hh)]), fill=mix(acc, ink, 0.78))
        pen(rect(0, H - s * 0.03, W, s * 0.03), fill=acc)
        th = min(s * 0.09, W * 0.1)
        pen.text("CERTIFICATE", W / 2, hh * 0.45, th, "#FFFFFF", W * 0.7, 1.6, role="heading")
        pen.text(f"OF {kind}", W / 2, hh * 0.45 + th * 0.95, th * 0.32, base, W * 0.5, 1.9)
        y0 = hh + s * 0.03
        what = "Bold Header Band"
    elif layout == "ornate":
        pen(rect(m * 0.6, m * 0.6, W - 1.2 * m, H - 1.2 * m), stroke=base, width=s * 0.006)
        pen(rect(m, m, W - 2 * m, H - 2 * m), stroke=ink, width=s * 0.002)
        pen(rect(m * 1.2, m * 1.2, W - 2.4 * m, H - 2.4 * m), stroke=ink, width=s * 0.001)
        r = m * 1.6
        for cx_, cy_, sx, sy in ((m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
            for k in range(3):                         # quarter-circle flourishes in the corners
                rr = r * (1 - k * 0.25)
                p = Path().M(cx_ + sx * rr, cy_)
                for i in range(1, 17):
                    t = math.pi / 2 * i / 16
                    p.L(cx_ + sx * rr * math.cos(t), cy_ + sy * rr * math.sin(t))
                pen(p, stroke=base if k != 1 else acc, width=s * 0.003)
            pen(regular_polygon(cx_, cy_, m * 0.35, 4), fill=acc)
        for k in range(int((W - 6 * m) / (s * 0.03))):    # dotted rule along top and bottom
            xx = 3 * m + k * s * 0.03
            for yy in (m * 0.6, H - m * 0.6):
                pen(circle(xx, yy, s * 0.003), fill=paper)
        what = "Ornate Double Frame"
    else:   # shards
        cols = [ink, acc, shade(acc, -0.25), base, mix(acc, paper, 0.4)]
        for edge in ("top", "bottom") if rng.random() < 0.6 else ("left", "right"):
            n = rng.randint(7, 12)
            L = W if edge in ("top", "bottom") else H
            depth = s * rng.uniform(0.1, 0.16)
            pts = [(L * i / n, depth * rng.uniform(0.3, 1.0)) for i in range(n + 1)]
            for i in range(n):
                (a0, d0), (a1, d1) = pts[i], pts[i + 1]
                tri = [(a0, 0), (a1, 0), ((a0 + a1) / 2, (d0 + d1) / 2 * 1.2)] if i % 2 == 0 else [(a0, 0), (a1, 0), (a1, d1), (a0, d0)]
                def m_(p):
                    a, d = p
                    return {"top": (a, d), "bottom": (a, H - d), "left": (d, a), "right": (W - d, a)}[edge]
                pen(polygon([m_(p) for p in tri]), fill=rng.choice(cols))
        y0, y1 = H * 0.16, H * 0.86
        x0, x1 = W * 0.1, W * 0.9
        what = "Geometric Shards"
    title_col = ink
    sig = _body(pen, rng, x0, x1, y0, y1, ink, acc if luminance(acc) < 0.6 else ink, paper, kind, s, title_col,
                seal=seal_at == "bottom") if layout != "header" else _body_rest(pen, rng, x0, x1, y0, y1, ink, acc, paper, s)
    if seal_at == "bottom":
        top_ = getattr(pen, "text_bottom", sig - s * 0.15) + s * 0.025
        bot_ = y1 - s * 0.01
        gap = (x1 - x0) * 0.64 - (x1 - x0) * 0.26       # the space between the date and signature lines
        def fit(kind):
            below = 1.95 if kind == "rosette" else 1.0
            return min(s * (0.085 if W >= H else 0.1), gap * 0.42, (bot_ - top_) / (1.0 + below)), below
        r, below = fit(seal_kind)
        if seal_kind == "rosette" and r < s * 0.055:     # no room for the ribbon tails: use a plain seal
            seal_kind = "seal"
            r, below = fit(seal_kind)
        cy_ = max(top_ + r, min(sig - r * 0.15, bot_ - r * below))
        _seal(pen, rng, (x0 + x1) / 2, cy_, r, metal, ink, seal_kind)
    cn = _cols_txt([ink, acc])
    kt = kind.title()
    full = (f"Certificate of {kt} Template with {what}, {cn} and {metal.title()} Award Design with Seal, "
            f"Printable Vector Diploma for Business, School and Courses")
    shorts = [f"Certificate of {kt} Template with {what}", f"Certificate of {kt} Template", "Certificate Template"]
    desc = (f"Certificate of {kind.lower()} template with {what.lower()} in {cn.lower()} and {metal}, award seal, name line "
            f"and places for the date and signature.")
    return doc, {"kind": "ornament", "style": "certificate_plus", "subject": f"Certificate of {kt}",
                 "motifs": ["certificate", "award seal", what.lower(), "signature line"],
                 "tags": ["certificate", "diploma", "award", kind.lower(), "template", "seal", "achievement", "recognition",
                          "graduation", "school", "business", "course", "printable", "official", "layout"],
                 "colors": [paper, ink, acc, base], "bg": paper, "size_class": "design_elements", "title_parts": (full, shorts, desc),
                 "must": ["certificate", "template", "award"], "generic_key": "certificate"}


def _body_rest(pen, rng, x0, x1, y0, y1, ink, acc, paper, s):
    """The body of a certificate whose title sits in a header band."""
    cx, w = (x0 + x1) / 2, x1 - x0
    th = min(s * 0.085, w * 0.11)
    y = y0 + th * 1.0
    pen.text(rng.choice(["THIS CERTIFICATE IS PROUDLY PRESENTED TO", "PRESENTED TO", "IS HEREBY AWARDED TO"]), cx, y, th * 0.2,
             mix(ink, paper, 0.3), w * 0.7, 1.3)
    y += th * 1.0
    pen.text("NAME SURNAME", cx, y, th * 0.6, ink, w * 0.8, 1.3, role="heading")
    y += th * 0.6
    pen(Path().M(cx - w * 0.3, y).L(cx + w * 0.3, y), stroke=acc, width=s * 0.003)
    y += th * 0.55
    for k in range(2):
        lw = w * (0.6 if k == 0 else 0.4)
        pen(rounded_rect(cx - lw / 2, y + k * th * 0.4, lw, th * 0.085, th * 0.042), fill=mix(ink, paper, 0.78))
    sig = y1 - (y1 - y0) * 0.08
    for side, lab in ((-1, "DATE"), (1, "SIGNATURE")):
        sx = cx + side * w * 0.32
        pen(Path().M(sx - w * 0.13, sig).L(sx + w * 0.13, sig), stroke=ink, width=s * 0.0024)
        pen.text(lab, sx, sig + th * 0.28, th * 0.16, mix(ink, paper, 0.35), w * 0.25, 1.4)
    return sig


# ------------------------------------------------------------------ trophies
def _trophy(pen, rng, cx, by, h, metal, kind, label=None):
    """A trophy standing on y = by, h tall."""
    base, light, dark = _metal(metal)
    w = h * 0.62
    # plinth
    ph = h * 0.16
    pen(rect(cx - w * 0.42, by - ph, w * 0.84, ph), fill="#2B2B33")
    pen(rect(cx - w * 0.36, by - ph * 0.8, w * 0.72, ph * 0.5), fill=base)
    if label:
        pen.text(label, cx, by - ph * 0.55, ph * 0.32, shade(base, -0.6), w * 0.66, 1.5)
    pen(rect(cx - w * 0.3, by - ph - h * 0.04, w * 0.6, h * 0.04), fill=dark)
    top = by - ph - h * 0.04
    if kind == "cup":
        stem_h = h * 0.22
        pen(polygon([(cx - w * 0.08, top), (cx + w * 0.08, top), (cx + w * 0.04, top - stem_h), (cx - w * 0.04, top - stem_h)]), fill=dark)
        pen(ellipse(cx, top - stem_h * 0.55, w * 0.1, h * 0.025), fill=base)
        bt = top - stem_h
        bowl_h = h * 0.5
        for side in (-1, 1):            # handles
            p = Path().M(cx + side * w * 0.36, bt - bowl_h * 0.85)
            for i in range(1, 17):
                t = i / 16 * math.pi
                p.L(cx + side * (w * 0.36 + w * 0.16 * math.sin(t)), bt - bowl_h * 0.85 + bowl_h * 0.5 * (1 - math.cos(t)) / 2)
            pen(p, stroke=dark, width=h * 0.035, cap="round")
        bowl = [(cx - w * 0.4, bt - bowl_h), (cx - w * 0.38, bt - bowl_h * 0.55), (cx - w * 0.22, bt - bowl_h * 0.12), (cx, bt),
                (cx + w * 0.22, bt - bowl_h * 0.12), (cx + w * 0.38, bt - bowl_h * 0.55), (cx + w * 0.4, bt - bowl_h)]
        pen(smooth_area(bowl[:4], (), bowl[3:]), fill=base)
        pen(smooth_area([(cx - w * 0.3, bt - bowl_h * 0.95), (cx - w * 0.27, bt - bowl_h * 0.5), (cx - w * 0.15, bt - bowl_h * 0.22)],
                        [(cx - w * 0.08, bt - bowl_h * 0.3), (cx - w * 0.16, bt - bowl_h * 0.95)]), fill=light)
        pen(rect(cx - w * 0.42, bt - bowl_h - h * 0.03, w * 0.84, h * 0.035), fill=dark)
        pen(star(cx + w * 0.04, bt - bowl_h * 0.55, w * 0.12, w * 0.05, 5), fill=shade(base, -0.3))
    elif kind == "star":
        col_h = h * 0.38
        pen(polygon([(cx - w * 0.1, top), (cx + w * 0.1, top), (cx + w * 0.06, top - col_h), (cx - w * 0.06, top - col_h)]), fill=base)
        pen(polygon([(cx - w * 0.1, top), (cx - w * 0.02, top), (cx - w * 0.01, top - col_h), (cx - w * 0.06, top - col_h)]), fill=light)
        r = w * 0.42
        sy = top - col_h - r * 0.8
        pen(star(cx, sy, r, r * 0.42, 5), fill=base)
        pen(star(cx, sy, r * 0.6, r * 0.25, 5), fill=light)
        pen(star(cx, sy, r * 0.36, r * 0.15, 5), fill=dark)
    elif kind == "goblet":
        stem_h = h * 0.32
        pen(polygon([(cx - w * 0.05, top), (cx + w * 0.05, top), (cx + w * 0.05, top - stem_h), (cx - w * 0.05, top - stem_h)]), fill=dark)
        for k in range(3):
            pen(ellipse(cx, top - stem_h * (0.25 + k * 0.25), w * 0.1, h * 0.02), fill=base)
        bt = top - stem_h
        bowl_h = h * 0.4
        cup = [(cx - w * 0.3, bt - bowl_h), (cx - w * 0.28, bt - bowl_h * 0.4), (cx, bt), (cx + w * 0.28, bt - bowl_h * 0.4), (cx + w * 0.3, bt - bowl_h)]
        pen(smooth_area(cup[:3], (), cup[2:]), fill=base)
        pen(polygon([(cx - w * 0.22, bt - bowl_h * 0.9), (cx - w * 0.15, bt - bowl_h * 0.9), (cx - w * 0.08, bt - bowl_h * 0.2)]), fill=light)
        pen(ellipse(cx, bt - bowl_h, w * 0.3, h * 0.03), fill=dark)
    else:   # laurel trophy: a disc in a wreath on a column
        col_h = h * 0.25
        pen(rect(cx - w * 0.07, top - col_h, w * 0.14, col_h), fill=base)
        pen(rect(cx - w * 0.07, top - col_h, w * 0.04, col_h), fill=light)
        r = w * 0.36
        cy = top - col_h - r * 1.05
        _laurel(pen, cx, cy, r * 1.12, base, leaves=8, gap=0.5)
        pen(circle(cx, cy, r * 0.78), fill=dark)
        pen(circle(cx, cy, r * 0.7), fill=base)
        pen(star(cx, cy, r * 0.38, r * 0.16, 5), fill=light)


def trophies(rng, W, H, pal):
    """Trophy sets: a 1st, 2nd and 3rd podium or a row of different trophy shapes, on light, dark or palette backgrounds."""
    look = rng.choice(["light", "dark", "palette", "palette"])
    cs = list(pal.colors) + [pal.bg]
    if look == "light":
        bg = rng.choice(CREAMS + ["#EEF2F7"])
    elif look == "dark":
        bg = rng.choice(["#111827", "#14213D", "#1A1A1A", "#0B1D2A"])
    else:
        bg = min(cs, key=luminance) if rng.random() < 0.5 else max(cs, key=lambda c: _sat(c))
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    pen(rect(0, 0, W, H), fill=bg)
    acc = max(cs, key=lambda c: contrast(c, bg))
    layout = rng.choice(["podium", "podium", "row"])
    shapes = ["cup", "star", "goblet", "laurel"]
    if layout == "podium":
        if rng.random() < 0.6:                          # rays behind
            cx, cy = W / 2, H * 0.4
            for k in range(24):
                a = k / 24 * 2 * math.pi
                pen(polygon([(cx, cy), (cx + s * 2 * math.cos(a), cy + s * 2 * math.sin(a)),
                             (cx + s * 2 * math.cos(a + 0.12), cy + s * 2 * math.sin(a + 0.12))]), fill=mix(acc, bg, 0.9))
        kind = rng.choice(shapes)
        floor = H * 0.88
        pw = min(W * 0.22, s * 0.38)
        steps = [(0, pw * 0.75, "gold", "1"), (-1, pw * 0.45, "silver", "2"), (1, pw * 0.3, "bronze", "3")]
        for pos, ph, metal, lab in steps:
            x = W / 2 + pos * pw
            col = mix(acc, bg, 0.2) if pos == 0 else mix(acc, bg, 0.4)
            pen(rect(x - pw / 2, floor - ph, pw, ph), fill=col)
            pen(rect(x - pw / 2, floor - ph, pw, ph * 0.12), fill=shade(col, 0.2))
            pen.text(lab, x, floor - ph * 0.5, min(ph * 0.5, pw * 0.4), "#FFFFFF" if luminance(col) < 0.5 else shade(col, -0.6), pw * 0.6, 1.5, role="heading")
            th = s * (0.42 if pos == 0 else 0.33)
            _trophy(pen, rng, x, floor - ph, th, metal, kind)
        pen(rect(0, floor, W, H - floor), fill=shade(bg, -0.15) if luminance(bg) > 0.2 else shade(bg, 0.12))
        what = f"First, Second and Third Place {kind.title()} Trophies on Podium"
    else:
        n = 4 if W >= H else 3
        metals = [rng.choice(["gold", "gold", "silver", "bronze", "rose"]) for _ in range(n)]
        kinds = rng.sample(shapes, n) if n <= 4 else shapes
        floor = H * 0.82
        for i in range(n):
            x = W * (i + 0.5) / n
            _trophy(pen, rng, x, floor, min(H * 0.6, W / n * 1.2), metals[i], kinds[i],
                    label=rng.choice(["WINNER", "CHAMPION", "1ST PLACE", "BEST", "MVP", None]))
        pen(rect(0, floor, W, s * 0.008), fill=mix(acc, bg, 0.5))
        what = "Set of Gold and Silver Trophy Cups"
    cn = _cols_txt([bg, acc])
    full = f"{what}, Award Trophy Vector Illustration on {cn} Background for Winners, Competitions and Championships"
    shorts = [what, "Trophy Set", "Award Trophies"]
    desc = f"{what} in flat vector style on a {cn.lower()} background."
    return doc, {"kind": "ornament", "style": "trophies", "subject": "Trophies", "motifs": ["trophy", "cup", "podium", "star"],
                 "tags": ["trophy", "cup", "award", "winner", "champion", "first place", "prize", "gold", "silver", "bronze",
                          "competition", "victory", "podium", "success", "achievement"],
                 "colors": [bg, acc, METALS["gold"][0]], "bg": bg, "size_class": "design_elements",
                 "title_parts": (full, shorts, desc), "must": ["trophy", "award", "winner"], "generic_key": "certificate"}


# ------------------------------------------------------------------ medals
def _medal(pen, rng, cx, top, L, r, metal, rib, rib2, face, label):
    base, light, dark = _metal(metal)
    cy = top + L + r * 0.9
    ww = r * 0.62
    for side in (-1, 1):                               # a V ribbon from the top edge to the medal
        x_top = cx + side * r * 0.9
        q = [(x_top - ww / 2, top), (x_top + ww / 2, top), (cx + side * ww * 0.35 + ww / 2 * side * 0, cy - r * 0.6), (cx - side * ww * 0.6, cy - r * 0.75)]
        col = rib if side < 0 else shade(rib, -0.15)
        pen(polygon(q), fill=col)
        # stripes down the ribbon
        for f in (0.33, 0.66):
            a = (q[0][0] * (1 - f) + q[1][0] * f, top)
            b = (q[3][0] * (1 - f) + q[2][0] * f, q[3][1] * (1 - f) + q[2][1] * f)
            pen(Path().M(*a).L(*b), stroke=rib2, width=ww * 0.12, cap="butt")
    pen(rect(cx - r * 0.35, cy - r * 1.15, r * 0.7, r * 0.3), fill=dark)
    pen(circle(cx, cy, r), fill=dark)
    pen(circle(cx, cy, r * 0.92), fill=base)
    pen(circle(cx, cy, r * 0.78), stroke=light, width=r * 0.04)
    ink = shade(base, -0.5)
    if face == "number":
        pen.text(label, cx, cy, r * 0.75, ink, r * 1.2, 1.4, role="heading")
    elif face == "star":
        pen(star(cx, cy, r * 0.5, r * 0.21, 5), fill=ink)
    elif face == "laurel":
        _laurel(pen, cx, cy, r * 0.66, ink, leaves=7, gap=0.55)
        pen.text(label, cx, cy, r * 0.42, ink, r * 0.7, 1.4, role="heading")
    else:
        pen(regular_polygon(cx, cy, r * 0.6, 6), fill=shade(base, -0.15))
        pen.text(label, cx, cy, r * 0.42, ink, r * 0.8, 1.4, role="heading")
    pen(polygon([(cx - r * 0.55, cy - r * 0.55), (cx - r * 0.35, cy - r * 0.7), (cx - r * 0.75, cy + r * 0.05), (cx - r * 0.8, cy - r * 0.15)]),
        fill=mix(light, base, 0.3))


def medals(rng, W, H, pal):
    """Medals hanging from striped ribbons: a 1-2-3 set or a row in one metal, ribbon colours taken from the palette."""
    cs = list(pal.colors) + [pal.bg]
    dark = rng.random() < 0.4
    bg = rng.choice(["#111827", "#14213D", "#1A1A1A"]) if dark else rng.choice(CREAMS + ["#EEF2F7", mix(cs[0], "#FFFFFF", 0.88)])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    pen(rect(0, 0, W, H), fill=bg)
    ribs = sorted(cs, key=lambda c: -_sat(c))
    n = 3 if rng.random() < 0.6 else (5 if W > H * 1.3 else 4)
    face = rng.choice(["number", "star", "laurel", "hex"])
    one_metal = n != 3 and rng.random() < 0.5
    order = ["silver", "gold", "bronze"] if n == 3 else (["gold"] * n if one_metal else [rng.choice(list(METALS)) for _ in range(n)])
    labels = ["2", "1", "3"] if n == 3 else [rng.choice(["1", "WIN", "MVP", "TOP", "★"]) if face != "number" else str(i + 1) for i in range(n)]
    if face == "star" or labels[0] == "★":
        labels = [l if l != "★" else "1" for l in labels]
    for i in range(n):
        cx = W * (i + 0.5) / n
        r = min(W / n * 0.32, H * 0.2) * (1.15 if (n == 3 and i == 1) else 1.0)
        L = H * (0.5 if (n == 3 and i == 1) else 0.44) + rng.uniform(-0.02, 0.02) * H
        rib = ribs[i % len(ribs)] if rng.random() < 0.7 else rng.choice(["#C62828", "#1F6FB2", "#2E7D32", "#6A1B9A"])
        rib2 = "#FFFFFF" if luminance(rib) < 0.6 else shade(rib, -0.4)
        _medal(pen, rng, cx, 0, L, r, order[i], rib, rib2, face, labels[i])
    cn = _cols_txt([bg] + ribs[:2])
    full = (f"{'Gold, Silver and Bronze Medals' if n == 3 else 'Set of Award Medals'} with Striped Ribbons, {cn} Vector Prize "
            f"Illustration for Winners, Sport Championships and First Place")
    shorts = [f"{'Gold, Silver and Bronze Medals' if n == 3 else 'Award Medals'} with Ribbons", "Medal Set", "Award Medals"]
    desc = f"{n} award medals hanging from striped ribbons in {cn.lower()}."
    return doc, {"kind": "ornament", "style": "medals", "subject": "Medals", "motifs": ["medal", "ribbon", "star", "laurel"],
                 "tags": ["medal", "award", "ribbon", "winner", "champion", "first place", "prize", "gold medal", "silver medal",
                          "bronze medal", "sport", "competition", "victory", "achievement"],
                 "colors": [bg] + ribs[:2], "bg": bg, "size_class": "design_elements", "title_parts": (full, shorts, desc),
                 "must": ["medal", "award", "ribbon"], "generic_key": "certificate"}


# ------------------------------------------------------------------ winner emblem
def winner_emblem(rng, W, H, pal):
    """One big winner emblem: a laurel wreath, a ribbon banner across it, stars and a headline, on rays or plain."""
    cs = list(pal.colors) + [pal.bg]
    bg = rng.choice([min(cs, key=luminance), mix(max(cs, key=_sat), "#000000", 0.55), "#14213D", "#FFFFFF", "#FBF8F1"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    pen(rect(0, 0, W, H), fill=bg)
    metal = rng.choice(["gold", "gold", "silver", "rose"])
    base, light, dark = _metal(metal)
    acc = max((c for c in cs if c != bg), key=lambda c: _sat(c) + contrast(c, bg) * 0.05)
    cx, cy = W / 2, H * 0.47
    R = s * 0.36
    if rng.random() < 0.6:
        for k in range(30):
            a = k / 30 * 2 * math.pi
            pen(polygon([(cx, cy), (cx + s * 2 * math.cos(a), cy + s * 2 * math.sin(a)),
                         (cx + s * 2 * math.cos(a + 0.1), cy + s * 2 * math.sin(a + 0.1))]), fill=mix(base, bg, 0.88))
    disc = mix(acc, bg, 0.2)
    if contrast(disc, base) < 1.6:
        disc = shade(disc, -0.55) if luminance(disc) > 0.3 else shade(disc, 0.4)
    pen(circle(cx, cy, R * 0.86), fill=disc)
    pen(circle(cx, cy, R * 0.78), stroke=base, width=s * 0.006)
    _laurel(pen, cx, cy, R, base, leaves=rng.choice([9, 11]), gap=0.55, berries=rng.random() < 0.5)
    word = rng.choice(["WINNER", "CHAMPION", "BEST", "1ST PLACE", "AWARD", "VICTORY"])
    ink = "#FFFFFF" if luminance(disc) < 0.55 else shade(disc, -0.65)
    for k in (-1, 0, 1):
        pen(star(cx + k * R * 0.22, cy - R * (0.38 if k == 0 else 0.32), R * (0.09 if k == 0 else 0.065), R * 0.035, 5), fill=base)
    pen.text(word, cx, cy - R * 0.02, R * 0.26, ink, R * 1.3, 1.4, role="heading")
    # ribbon banner
    by, bh, bw = cy + R * 0.42, R * 0.24, R * 1.5
    for side in (-1, 1):
        x = cx + side * bw / 2
        pen(polygon([(x, by - bh * 0.2), (x + side * bh * 1.2, by - bh * 0.2), (x + side * bh * 0.8, by + bh * 0.4),
                     (x + side * bh * 1.2, by + bh), (x, by + bh)]), fill=shade(base, -0.3))
    pen(rect(cx - bw / 2, by - bh / 2, bw, bh), fill=base)
    pen.text(str(rng.randint(2025, 2027)) if rng.random() < 0.5 else rng.choice(["AWARD", "FIRST PLACE", "TOP RATED"]), cx, by,
             bh * 0.5, shade(base, -0.6), bw * 0.8, 1.8)
    cn = _cols_txt([bg, acc])
    t = word.title().replace("1St", "1st")
    full = f"{t} Emblem with Laurel Wreath, Stars and Ribbon Banner, {cn} and {metal.title()} Vector Award Badge for Contests and Prizes"
    shorts = [f"{t} Emblem with Laurel Wreath and Ribbon", f"{t} Award Emblem", "Winner Emblem"]
    desc = f"{t} award emblem with a {metal} laurel wreath, stars and a ribbon banner on {cn.lower()}."
    return doc, {"kind": "ornament", "style": "winner_emblem", "subject": f"{t} Emblem",
                 "motifs": ["laurel wreath", "ribbon banner", "stars", "badge"],
                 "tags": ["winner", "award", "badge", "laurel wreath", "emblem", "champion", "first place", "prize", "victory",
                          "ribbon", "stars", "contest", "achievement", "gold"],
                 "colors": [bg, acc, base], "bg": bg, "size_class": "design_elements", "title_parts": (full, shorts, desc),
                 "must": ["winner", "award", "emblem"], "generic_key": "certificate"}


STYLES = {"certificate_plus": "Certificate templates (more layouts)", "trophies": "Trophy sets and podium",
          "medals": "Medals on ribbons", "winner_emblem": "Winner emblem with laurel"}
GENERATORS = {"certificate_plus": certificate_plus, "trophies": trophies, "medals": medals, "winner_emblem": winner_emblem}
