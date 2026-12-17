"""Packaging labels: jar label sets (jam, honey, pickles, sauces), candle labels with scents and botanical sprigs, soap band
wraps, and coffee bag fronts with roast level and tasting notes. Shop names are placeholders."""
import math

from .core import Doc, Path, rect, rounded_rect, circle, ellipse, polygon, star, smooth_open, shade, mix, luminance
from .brand import Pen, _cols_txt, _join
from .wedding import _leafy, _eucalyptus

SHOPS = ["YOUR SHOP NAME", "SMALL BATCH CO", "THE PANTRY", "FARMHOUSE KITCHEN", "HOMESTEAD", "LITTLE MEADOW"]


def _scallop(cx, cy, r, n=24, depth=0.06):
    pts = []
    for i in range(n * 8):
        a = i * 2 * math.pi / (n * 8)
        rr = r * (1 - depth * (0.5 - 0.5 * math.cos(a * n)))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return polygon(pts)


def _fruit(pen, kind, x, y, r, s):
    if kind == "strawberry":
        p = Path().M(x, y + r).C(x - r * 1.1, y + r * 0.1, x - r * 0.9, y - r * 0.8, x, y - r * 0.6)
        p.C(x + r * 0.9, y - r * 0.8, x + r * 1.1, y + r * 0.1, x, y + r)
        pen(p.Z(), fill="#E63946")
        for k in range(9):
            pen(ellipse(x + r * 0.5 * math.cos(k * 1.9), y + r * 0.1 + r * 0.4 * math.sin(k * 2.3), r * 0.05, r * 0.08), fill="#FFE8A3")
        for k in range(5):
            a = -math.pi / 2 + (k - 2) * 0.5
            pen(ellipse(x + r * 0.3 * math.cos(a), y - r * 0.65 + r * 0.25 * math.sin(a), r * 0.28, r * 0.1, a), fill="#2D9A4E")
        return "Strawberry"
    if kind == "lemon":
        pen(ellipse(x, y, r * 0.95, r * 0.72, -0.3), fill="#F9D923")
        pen(ellipse(x + r * 0.55, y - r * 0.6, r * 0.35, r * 0.15, -0.8), fill="#2D9A4E")
        return "Lemon"
    if kind == "honey":
        for k in range(3):                                  # honeycomb cells
            for j in range(2):
                cx, cy = x + (k - 1) * r * 0.6 + (j * r * 0.3), y + (j - 0.5) * r * 0.52
                pts = [(cx + r * 0.32 * math.cos(a), cy + r * 0.32 * math.sin(a)) for a in [i * math.pi / 3 + math.pi / 6 for i in range(6)]]
                pen(polygon(pts), fill="#F4A300")
                pen(polygon(pts), stroke="#B86E00", width=r * 0.05)
        pen(ellipse(x + r * 0.2, y - r * 0.75, r * 0.22, r * 0.15), fill="#FFD166")
        pen(ellipse(x + r * 0.2, y - r * 0.75, r * 0.22, r * 0.15), stroke="#2B2B2B", width=r * 0.04)
        return "Honey"
    if kind == "cucumber":
        pen(rounded_rect(x - r * 0.35, y - r * 0.95, r * 0.7, r * 1.9, r * 0.35), fill="#4F8A3A")
        for k in range(5):
            pen(circle(x + (k % 2 - 0.5) * r * 0.25, y - r * 0.7 + k * r * 0.35, r * 0.05), fill="#B6D7A8")
        return "Pickle"
    if kind == "cherry":
        for dx in (-0.35, 0.35):
            pen(circle(x + dx * r, y + r * 0.35, r * 0.4), fill="#B5171E")
            pen(smooth_open([(x + dx * r, y), (x + dx * r * 0.5, y - r * 0.5), (x + r * 0.1, y - r * 0.9)]), stroke="#4B7F2A", width=r * 0.08)
        pen(ellipse(x + r * 0.35, y - r * 0.9, r * 0.3, r * 0.12, -0.3), fill="#2D9A4E")
        return "Cherry"
    pen(circle(x, y + r * 0.1, r * 0.75), fill="#E63946")              # tomato / sauce
    pen(star(x, y - r * 0.6, r * 0.35, r * 0.12, 5), fill="#2D9A4E")
    return "Tomato"


JARS = [("strawberry", "STRAWBERRY", "JAM"), ("lemon", "LEMON", "CURD"), ("honey", "WILDFLOWER", "HONEY"),
        ("cucumber", "DILL", "PICKLES"), ("cherry", "CHERRY", "PRESERVES"), ("tomato", "TOMATO", "SAUCE")]


CONTENT = {"strawberry": "#B3202E", "lemon": "#F2C230", "honey": "#E39B1B", "cucumber": "#6E8B3D", "cherry": "#6E0F1A", "tomato": "#C1271E"}


def _jar(pen, cx, base, w, h, k, accent, rng):
    """A mason jar with its contents, a gingham cloth cover tied with twine, and glass highlights."""
    neck = w * 0.78
    body = Path().M(cx - w / 2, base - h * 0.12).C(cx - w / 2, base, cx - w / 2, base, cx - w / 2 + w * 0.1, base).L(cx + w / 2 - w * 0.1, base)
    body.C(cx + w / 2, base, cx + w / 2, base, cx + w / 2, base - h * 0.12).L(cx + w / 2, base - h * 0.8)
    body.C(cx + w / 2, base - h * 0.88, cx + neck / 2, base - h * 0.88, cx + neck / 2, base - h * 0.92).L(cx - neck / 2, base - h * 0.92)
    body.C(cx - neck / 2, base - h * 0.88, cx - w / 2, base - h * 0.88, cx - w / 2, base - h * 0.8).Z()
    pen(body.translate(w * 0.04, w * 0.04), fill=mix("#000000", "#FFFFFF", 0.82))
    pen(body, fill=mix(CONTENT[k], "#FFFFFF", 0.08))
    pen(rect(cx - w / 2 + w * 0.04, base - h * 0.8, w - w * 0.08, h * 0.08), fill=mix(CONTENT[k], "#FFFFFF", 0.25))   # air gap line
    for x0, ww in ((cx - w * 0.38, w * 0.08), (cx - w * 0.26, w * 0.03)):
        pen(rounded_rect(x0, base - h * 0.75, ww, h * 0.6, ww / 2), fill=mix(CONTENT[k], "#FFFFFF", 0.45))
    pen(body, stroke=mix(CONTENT[k], "#000000", 0.35), width=w * 0.012)
    lid_y = base - h * 0.92
    pen(rect(cx - neck * 0.52, lid_y - h * 0.08, neck * 1.04, h * 0.08), fill="#C9CCD1")
    cloth = accent
    skirt_top, skirt_bot = lid_y - h * 0.12, lid_y + h * 0.05
    sw0, sw1 = neck * 0.62, neck * 0.82
    pts = [(cx - sw0, skirt_top), (cx + sw0, skirt_top)]
    n = 10
    for i in range(n + 1):
        t = i / n
        x = cx + sw1 - 2 * sw1 * t
        y = skirt_bot + (h * 0.03 if i % 2 else 0)
        pts.append((x, y))
    pen(polygon(pts), fill="#FFFFFF")
    cs = neck * 0.11
    j = 0
    yy = skirt_top
    while yy < skirt_bot + h * 0.03:
        i = 0
        xx = cx - sw1
        while xx < cx + sw1:
            t = (yy - skirt_top) / (skirt_bot - skirt_top)
            half = sw0 + (sw1 - sw0) * min(1, max(0, t))
            if (i + j) % 2 == 0 and abs(xx + cs / 2 - cx) < half - cs * 0.2 and yy + cs <= skirt_bot + h * 0.02:
                pen(rect(xx, yy, cs, cs), fill=cloth)
            elif (i + j) % 2 == 1 and abs(xx + cs / 2 - cx) < half - cs * 0.2 and yy + cs <= skirt_bot + h * 0.02 and (i % 2 == 0):
                pen(rect(xx, yy, cs, cs), fill=mix(cloth, "#FFFFFF", 0.5))
            xx += cs
            i += 1
        yy += cs
        j += 1
    pen(Path().M(cx - sw0 * 1.02, lid_y - h * 0.035).L(cx + sw0 * 1.02, lid_y - h * 0.035), stroke="#B08D57", width=w * 0.02)
    for sx in (-1, 1):
        pen(ellipse(cx + sx * w * 0.07, lid_y - h * 0.04, w * 0.07, w * 0.035, sx * 0.4), stroke="#B08D57", width=w * 0.015)
        pen(Path().M(cx, lid_y - h * 0.035).L(cx + sx * w * 0.05, lid_y + h * 0.04), stroke="#B08D57", width=w * 0.015)


def jar_labels(rng, W, H, pal):
    if rng.random() < 0.5:
        return _jar_mockup(rng, W, H, pal)
    return _jar_sheet(rng, W, H, pal)


def _jar_mockup(rng, W, H, pal):
    """Labelled jam jars standing in a row: each jar with a cloth top and a round label."""
    bg = rng.choice(["#F6F1E7", "#EEF2E6", "#F4ECE4", "#E9EEF1"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    n = rng.choice([3, 3, 4]) if W > H else 2
    items = rng.sample(JARS, n)
    shop = rng.choice(SHOPS)
    ink = rng.choice(["#3D2B1F", "#2F3E46", "#5B2333"])
    paper = "#FFFDF7"
    shelf = H * 0.84
    pen(rect(0, shelf, W, H - shelf), fill=shade(bg, -0.08))
    pen(rect(0, shelf, W, s * 0.008), fill=shade(bg, -0.16))
    gw = W / (n + 0.4)
    kinds = []
    th = {"leaf": "#8FA58A", "leaf2": "#6F8B6A"}
    for i, (k, w1, w2) in enumerate(items):
        cx = gw * (i + 0.7)
        jw = min(gw * 0.78, s * 0.52)
        jh = jw * rng.uniform(1.25, 1.4)
        accent = {"strawberry": "#E63946", "lemon": "#E9B200", "honey": "#D98E04", "cucumber": "#4F8A3A", "cherry": "#B5171E",
                  "tomato": "#C1121F"}[k]
        _jar(pen, cx, shelf, jw, jh, k, accent, rng)
        r = jw * 0.36
        cy = shelf - jh * 0.42
        pen(_scallop(cx, cy, r), fill=accent)
        pen(circle(cx, cy, r * 0.86), fill=paper)
        pen(circle(cx, cy, r * 0.8), stroke=accent, width=s * 0.0015)
        kinds.append(_fruit(pen, k, cx, cy - r * 0.32, r * 0.2, s))
        pen.text(w1, cx, cy + r * 0.12, r * 0.15, ink, r * 1.4, 1.6)
        pen.text(w2, cx, cy + r * 0.36, r * 0.12, accent, r * 1.1, 1.5)
        pen.text("HOMEMADE", cx, cy + r * 0.58, r * 0.07, ink, r, 1.2)
    for side in (-1, 1):                                       # a few sprigs on the shelf
        _leafy(pen, W / 2 + side * W * 0.47, shelf, s * 0.22, -math.pi / 2 - side * 0.5, th, s)
    names = [f"{a.title()} {b.title()}" for _, a, b in items]
    full = (f"Homemade Jam Jars with Labels, {n} Mason Jars of {_join(names[:3])} with Gingham Covers and Round Labels, "
            f"Farmhouse Pantry Vector Illustration")
    shorts = ["Homemade Jam Jars with Labels", "Mason Jars with Labels", "Jam Jars"]
    desc = f"{n} mason jars with cloth covers and round homemade labels: {', '.join(names)}."
    return doc, _meta("jar_labels", "Jar Labels", full, shorts, desc, [bg, ink], bg,
                      ["jar", "mason jar", "canning", "jam", "preserves", "pantry", "kitchen", "homemade", "gingham", "farmhouse"]
                      + [x.lower() for x in kinds], ["jar", "label", "homemade"])


def _jar_sheet(rng, W, H, pal):
    bg = rng.choice(["#F6F1E7", "#FFFFFF", "#EEF2E6", "#2F3E46"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    n = 6 if W != H else rng.choice([4, 9])
    if n == 9:
        n = 6
    cols = 3 if W >= H else 2
    rows = math.ceil(n / cols)
    m = s * 0.05
    gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
    items = rng.sample(JARS, n)
    shape = rng.choice(["scallop", "circle", "oval"])
    shop = rng.choice(SHOPS)
    ink = rng.choice(["#3D2B1F", "#2F3E46", "#5B2333"])
    paper = "#FFFDF7"
    kinds = []
    for i, (k, w1, w2) in enumerate(items):
        cx, cy = m + gw * (i % cols + 0.5), m + gh * (i // cols + 0.5)
        r = min(gw, gh) * 0.43
        accent = {"strawberry": "#E63946", "lemon": "#E9B200", "honey": "#D98E04", "cucumber": "#4F8A3A", "cherry": "#B5171E",
                  "tomato": "#C1121F"}[k]
        if shape == "scallop":
            pen(_scallop(cx, cy, r), fill=accent)
            pen(circle(cx, cy, r * 0.86), fill=paper)
        elif shape == "circle":
            pen(circle(cx, cy, r), fill=accent)
            pen(circle(cx, cy, r * 0.92), fill=paper)
            pen(circle(cx, cy, r * 0.86), stroke=accent, width=s * 0.002)
        else:
            pen(ellipse(cx, cy, r, r * 0.78), fill=accent)
            pen(ellipse(cx, cy, r * 0.92, r * 0.7), fill=paper)
        rr = r * (0.78 if shape != "oval" else 0.68)
        pen.text("HOMEMADE", cx, cy - rr * 0.72, rr * 0.1, accent, rr * 1.0, 1.4)
        kinds.append(_fruit(pen, k, cx, cy - rr * 0.3, rr * 0.25, s))
        pen.text(w1, cx, cy + rr * 0.15, rr * 0.16, ink, rr * 1.5, 1.7)
        pen.text(w2, cx, cy + rr * 0.38, rr * 0.13, accent, rr * 1.2, 1.6)
        pen.text("NET WT 8 OZ", cx, cy + rr * 0.62, rr * 0.07, ink, rr, 1.2)
    names = [f"{a.title()} {b.title()}" for _, a, b in items]
    full = (f"Homemade Jar Labels Set, {n} Printable Canning Stickers for {_join(names[:3])}, "
            f"{'Scalloped' if shape == 'scallop' else 'Round' if shape == 'circle' else 'Oval'} Vector Pantry Label Templates")
    shorts = ["Homemade Jar Labels Set", "Canning Jar Labels", "Jar Labels"]
    desc = f"Set of {n} homemade jar labels: {', '.join(names)}, each with a fruit illustration and net weight."
    return doc, _meta("jar_labels", "Jar Labels", full, shorts, desc, [bg, ink], bg,
                      ["jar", "canning", "jam", "preserves", "pantry", "kitchen", "homemade", "sticker", "farmhouse"] + [x.lower() for x in kinds],
                      ["jar labels", "label", "homemade"])


SCENTS = [("LAVENDER", "#9B8BC4"), ("VANILLA", "#E8D5A9"), ("SEA SALT", "#8FB8C9"), ("CEDARWOOD", "#9C7A54"), ("EUCALYPTUS", "#8FA58A"),
          ("ROSE", "#E3A5A5"), ("CITRUS", "#F2B84B"), ("SANDALWOOD", "#B48A6A"), ("PINE", "#4F6F52"), ("JASMINE", "#F1E4C3")]


def candle_labels(rng, W, H, pal):
    dark = rng.random() < 0.4
    bg = rng.choice(["#1E1E1E", "#2B2D42"]) if dark else rng.choice(["#F4EFE8", "#EAE6DF", "#FFFFFF"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    n = 4 if W != H else 4
    cols = 4 if W > H * 1.7 else 2
    rows = math.ceil(n / cols)
    m = s * 0.06
    gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
    scents = rng.sample(SCENTS, n)
    paper = "#111111" if dark and rng.random() < 0.5 else "#FFFDF8"
    ink = "#F2E8D5" if luminance(paper) < 0.3 else "#2B2B2B"
    th = {"leaf": "#8FA58A", "leaf2": "#6F8B6A"}
    for i, (nm, col) in enumerate(scents):
        cx, cy = m + gw * (i % cols + 0.5), m + gh * (i // cols + 0.5)
        lh = min(gh * 0.84, gw * 1.15)
        lw = min(gw * 0.8, lh * 0.78)
        x0, y0 = cx - lw / 2, cy - lh / 2
        pen(rounded_rect(x0, y0, lw, lh, s * 0.01), fill=paper)
        pen(rounded_rect(x0 + lw * 0.06, y0 + lw * 0.06, lw * 0.88, lh - lw * 0.12, s * 0.008), stroke=col, width=s * 0.0025)
        th2 = {"leaf": col, "leaf2": shade(col, -0.25)}
        _leafy(pen, cx - lw * 0.05, y0 + lh * 0.38, lh * 0.22, -math.pi / 2 - 0.25, th2, s)
        _leafy(pen, cx + lw * 0.05, y0 + lh * 0.38, lh * 0.18, -math.pi / 2 + 0.35, th2, s)
        pen.text(nm, cx, y0 + lh * 0.52, lw * 0.11, ink, lw * 0.75, 1.4)
        pen(Path().M(cx - lw * 0.18, y0 + lh * 0.6).L(cx + lw * 0.18, y0 + lh * 0.6), stroke=col, width=s * 0.002)
        pen.text("SOY WAX CANDLE", cx, y0 + lh * 0.67, lw * 0.05, ink, lw * 0.7, 1.2)
        pen.text("HAND POURED", cx, y0 + lh * 0.74, lw * 0.04, mix(ink, paper, 0.3), lw * 0.7, 1.1)
        pen.text("8 OZ", cx, y0 + lh * 0.85, lw * 0.045, ink, lw * 0.5, 1.2)
    names = [nm.title() for nm, _ in scents]
    full = (f"Minimal Candle Labels Set, {_join(names)} Scents with Botanical Sprigs, Printable Soy Wax Candle Jar "
            f"Label Templates in Vector")
    shorts = ["Minimal Candle Labels Set with Botanical Sprigs", "Candle Labels Set", "Candle Labels"]
    desc = f"Set of {n} minimal candle labels for {', '.join(n_.lower() for n_ in names)} scents, with botanical sprigs and 8 oz weight."
    return doc, _meta("candle_labels", "Candle Labels", full, shorts, desc, [bg, paper] + [c for _, c in scents], bg,
                      ["candle", "candle label", "soy wax", "scent", "aromatherapy", "botanical", "minimal", "hand poured"] + [x.lower() for x in names],
                      ["candle labels", "label", "candle"])


SOAPS = [("OATMEAL", "HONEY", "#D9B27C"), ("LAVENDER", "CALM", "#9B8BC4"), ("CHARCOAL", "DETOX", "#3B3B3B"), ("ROSE", "CLAY", "#D98C8C"),
         ("LEMON", "ZEST", "#E9B200"), ("GOAT MILK", "PURE", "#E8DCC8"), ("MINT", "FRESH", "#6FB59A"), ("COCONUT", "LIME", "#9CCB6B")]


def soap_wraps(rng, W, H, pal):
    bg = rng.choice(["#EFE9E1", "#F6F3EE", "#E6ECE8"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    n = 4 if H >= W * 0.9 else 3
    m = s * 0.06
    bh = (H - 2 * m) / n
    soaps = rng.sample(SOAPS, n)
    paper = rng.choice(["#FFFDF8", "#D9C9AE", "#FFFFFF"])
    ink = "#3D2B1F"
    for i, (a, b, col) in enumerate(soaps):
        y = m + bh * i + bh * 0.12
        h = bh * 0.76
        x0, x1 = m, W - m
        pen(rect(x0, y, x1 - x0, h), fill=paper)
        pen(rect(x0, y, (x1 - x0) * 0.04, h), fill=col)
        pen(rect(x1 - (x1 - x0) * 0.04, y, (x1 - x0) * 0.04, h), fill=col)
        cx = W / 2
        th2 = {"leaf": col, "leaf2": shade(col, -0.3)}
        for side in (-1, 1):
            _leafy(pen, cx + side * h * 1.25, y + h / 2, h * 0.75, math.pi / 2 + side * math.pi / 2, th2, s)
        pen(circle(cx, y + h / 2, h * 0.42), fill=paper)
        pen(circle(cx, y + h / 2, h * 0.42), stroke=col, width=s * 0.003)
        pen.text(a, cx, y + h * 0.42, h * 0.12, ink, h * 0.7, 1.5)
        pen.text(b, cx, y + h * 0.58, h * 0.08, col if luminance(col) < 0.7 else shade(col, -0.4), h * 0.6, 1.3)
        pen.text("HANDMADE SOAP", x0 + (x1 - x0) * 0.13, y + h * 0.5, h * 0.07, ink, (x1 - x0) * 0.16, 1.2)
        pen.text("NET WT 4 OZ", x1 - (x1 - x0) * 0.13, y + h * 0.5, h * 0.07, ink, (x1 - x0) * 0.16, 1.2)
    names = [f"{a.title()} {b.title()}" for a, b, _ in soaps]
    full = (f"Handmade Soap Label Wraps Set, {_join(names)} Natural Soap Bands with Botanical Leaves, Printable Vector "
            f"Packaging Templates")
    shorts = ["Handmade Soap Label Wraps Set", "Soap Label Wraps", "Soap Labels"]
    desc = f"Set of {n} handmade soap band wraps: {', '.join(names)}, with leaves, a round centre label and net weight."
    return doc, _meta("soap_wraps", "Soap Labels", full, shorts, desc, [bg, paper] + [c for _, _, c in soaps], bg,
                      ["soap", "soap label", "handmade soap", "natural", "organic", "spa", "wrap", "band", "botanical", "skincare"],
                      ["soap labels", "label", "handmade"])


def coffee_bag(rng, W, H, pal):
    bg = rng.choice(["#EDE6DA", "#F4F1EC", "#E3E8E4"])
    bag = rng.choice(["#2B2B2B", "#C8A27A", "#6B3E26", "#1F4E5F", "#EFE6D8"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    n = 1 if H > W * 1.05 else (3 if W > H * 1.3 else 2)
    gw = W / n
    roasts = ["LIGHT", "MEDIUM", "DARK"]
    origins = ["ETHIOPIA", "COLOMBIA", "GUATEMALA", "KENYA", "BRAZIL", "SUMATRA", "COSTA RICA", "PERU"]
    notes_pool = ["CHOCOLATE", "CARAMEL", "BERRY", "CITRUS", "HAZELNUT", "FLORAL", "HONEY", "CHERRY", "TOFFEE", "SPICE"]
    picks = rng.sample(origins, n)
    used = []
    for i in range(n):
        cx = gw * (i + 0.5)
        bw, bh_ = min(gw * 0.7, H * 0.55), H * 0.82
        x0, y0 = cx - bw / 2, H * 0.09
        bc = bag if n == 1 else rng.choice(["#2B2B2B", "#C8A27A", "#6B3E26", "#1F4E5F", "#EFE6D8", "#7A2E2E"])
        pen(rounded_rect(x0 + s * 0.01, y0 + s * 0.014, bw, bh_, s * 0.02), fill=mix(shade(bg, -0.4), bg, 0.5))
        pen(rounded_rect(x0, y0, bw, bh_, s * 0.02), fill=bc)
        for k in range(12):                                 # crimped top seal
            pen(rect(x0 + bw * 0.04 + k * bw * 0.077, y0 + bh_ * 0.015, bw * 0.04, bh_ * 0.035), fill=shade(bc, -0.15))
        pen(circle(x0 + bw * 0.8, y0 + bh_ * 0.14, bw * 0.045), fill=shade(bc, -0.2))
        pen(circle(x0 + bw * 0.8, y0 + bh_ * 0.14, bw * 0.02), fill=shade(bc, 0.15))
        paper = "#FFFDF8" if luminance(bc) < 0.6 else "#2B2B2B"
        ink = "#2B2B2B" if paper == "#FFFDF8" else "#F4EFE8"
        lx, ly, lw_, lh = x0 + bw * 0.12, y0 + bh_ * 0.25, bw * 0.76, bh_ * 0.62
        pen(rounded_rect(lx, ly, lw_, lh, s * 0.01), fill=paper)
        lc = cx
        pen.text(rng.choice(["COFFEE ROASTERS", "ROASTING CO", "COFFEE HOUSE"]), lc, ly + lh * 0.09, lw_ * 0.06, ink, lw_ * 0.8, 1.3)
        mtn = [(lc - lw_ * 0.28, ly + lh * 0.32), (lc - lw_ * 0.1, ly + lh * 0.18), (lc, ly + lh * 0.26), (lc + lw_ * 0.12, ly + lh * 0.15),
               (lc + lw_ * 0.28, ly + lh * 0.32)]
        pen(polygon(mtn), fill=ink)
        pen(circle(lc + lw_ * 0.18, ly + lh * 0.17, lw_ * 0.04), fill=ink)
        pen.text(picks[i], lc, ly + lh * 0.42, lw_ * 0.12, ink, lw_ * 0.85, 1.7)
        pen.text("SINGLE ORIGIN", lc, ly + lh * 0.51, lw_ * 0.05, mix(ink, paper, 0.3), lw_ * 0.7, 1.2)
        roast = rng.randrange(3)
        for k in range(3):                                  # roast meter
            bx = lc - lw_ * 0.24 + k * lw_ * 0.24
            if k <= roast:
                pen(circle(bx, ly + lh * 0.62, lw_ * 0.035), fill=ink)
            else:
                pen(circle(bx, ly + lh * 0.62, lw_ * 0.035), stroke=ink, width=s * 0.002)
            pen.text(roasts[k], bx, ly + lh * 0.69, lw_ * 0.035, ink, lw_ * 0.22, 1.1)
        notes = rng.sample(notes_pool, 3)
        pen.text(" ".join(notes), lc, ly + lh * 0.8, lw_ * 0.042, ink, lw_ * 0.85, 1.2)
        pen.text("WHOLE BEAN  NET WT 12 OZ", lc, ly + lh * 0.91, lw_ * 0.036, mix(ink, paper, 0.3), lw_ * 0.85, 1.1)
        used.append(f"{picks[i].title()} {roasts[roast].title()} Roast")
    full = (f"Coffee Bag Packaging Design{' Set' if n > 1 else ''}, {_join(used)}, Kraft Pouch with Label, Roast Meter and Tasting "
            f"Notes, Vector Template for Coffee Roasters")
    shorts = [f"Coffee Bag Packaging Design{' Set' if n > 1 else ''} with Label", "Coffee Bag Packaging", "Coffee Bag"]
    desc = f"Coffee bag front{'s' if n > 1 else ''} with a label: {', '.join(used)}, a roast meter, tasting notes and net weight."
    return doc, _meta("coffee_bag", "Coffee Bag Packaging", full, shorts, desc, [bg, bag], bg,
                      ["coffee", "coffee bag", "pouch", "roast", "single origin", "coffee beans", "cafe", "roastery", "kraft"] + [p.lower() for p in picks],
                      ["coffee bag", "packaging", "label"])


def _meta(style, subj, full, shorts, desc, cols, bg, extra, must):
    return {"kind": "ornament", "style": style, "subject": subj, "motifs": [subj.lower()],
            "tags": ["label", "packaging", "template", "printable", "product", "sticker", "design"] + extra,
            "colors": cols, "bg": bg, "size_class": "design_elements", "title_parts": (full, shorts, desc), "must": must,
            "generic_key": "label"}


STYLES = {"jar_labels": "Jar labels (jam, honey, pickles)", "candle_labels": "Candle labels", "soap_wraps": "Soap band wraps",
          "coffee_bag": "Coffee bag front"}
GENERATORS = {"jar_labels": jar_labels, "candle_labels": candle_labels, "soap_wraps": soap_wraps, "coffee_bag": coffee_bag}


from . import symbols as _sym  # noqa: E402
STYLES.update(_sym.STYLES)
GENERATORS.update(_sym.GENERATORS)
