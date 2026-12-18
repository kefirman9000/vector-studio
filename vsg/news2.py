"""More Tech news backgrounds after popular headline-image looks, all generic and text-free, each leaving copy space:
a wireframe globe split by a band, a light burst of data streams and flying squares, a dotted world map with data pins
and a hexagon network, bold chevron stripes on a solid colour, and a flat node network on a solid colour."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_open, shade, mix
from .tech5 import _radial, _grad
from .news import _info, _poly, _sphere_proj

_DARK = ["#0F1724", "#0B1220", "#101A2B", "#0D1B1E", "#14101F"]
_LINES = ["#4FD1A5", "#38E1FF", "#5C9DFF", "#F2C14E", "#B388FF", "#FF6B8B"]


# ============================================================================== wireframe globe split by a band
def wire_globe(rng, W, H, pal):
    s = min(W, H)
    bg0, col = rng.choice(_DARK), rng.choice(_LINES)
    doc = Doc(W, H, bg0)
    layout = rng.choice(["band", "band", "side"])
    if layout == "band":
        cx, cy, R = W * 0.5, H * 0.5, H * rng.uniform(0.6, 0.72)
    else:                                                        # globe on one side, copy space on the other
        cx, cy, R = W * rng.choice([0.7, 0.3]), H * 0.5, H * rng.uniform(0.5, 0.58)
    proj = _sphere_proj(cx, cy, R, rng.uniform(0, 360), rng.uniform(20, 40))
    back, front = mix(bg0, col, 0.28), col
    lw = s * rng.uniform(0.0036, 0.0048)
    lines = []
    for lon in range(0, 360, rng.choice([10, 12, 15])):          # meridians
        lines.append([proj(lon, -90 + 180 * i / 60) for i in range(61)])
    for lat in range(-75, 90, 15):                                # parallels
        lines.append([proj(360 * i / 90, lat) for i in range(91)])
    for want_front in (False, True):                              # back half dim first, then the front half bright
        for pts in lines:
            seg = []
            for (x, y, z) in pts + [(None, None, None)]:
                if x is not None and (z > 0) == want_front:
                    seg.append((x, y))
                    continue
                if len(seg) > 1:
                    doc.add("Front" if want_front else "Back", Shape(smooth_open(seg), stroke=front if want_front else back,
                                                                     width=lw if want_front else lw * 0.8, cap="round"))
                seg = []
    if layout == "band":                                          # the band of copy space across the middle
        bh = H * rng.uniform(0.26, 0.32)
        doc.add("Band", Shape(rect(0, cy - bh / 2, W, bh), fill=bg0))
    return doc, _info("wire_globe", "Wireframe Globe Grid on Dark Background with Copy Space",
                      ["wireframe globe", "latitude and longitude grid", "copy space band"],
                      ["global", "fintech", "world", "network", "news", "business", "worldwide", "globe", "banner", "header"],
                      [col], bg0)


# ============================================================================== light burst: data streams and flying squares
def light_burst(rng, W, H, pal):
    s = min(W, H)
    hue = rng.choice([("#071033", "#2F6BFF", "#8F5BFF", "#3FE0FF"), ("#0A0718", "#7B3FFF", "#FF4FD8", "#4FC3FF"),
                      ("#04140F", "#00C49A", "#3FE0FF", "#B6FF5C"), ("#140707", "#FF6B3D", "#FFB13D", "#FF3D7F")])
    bg0, c1, c2, c3 = hue
    doc = Doc(W, H, bg0)
    ox, oy = W * rng.uniform(0.44, 0.52), H * rng.uniform(0.5, 0.6)
    _radial(doc, W, H, ox, oy, mix(bg0, c1, 0.45), bg0, sq=0.55)
    streams = []
    for k in range(rng.randint(55, 75)):                          # streams fanning out to the right
        ey = H * rng.uniform(-0.25, 1.25)
        ex = W * 1.05
        bend = rng.uniform(0.25, 0.6)
        p = Path()
        p.M(ox, oy)
        p.C(ox + (ex - ox) * 0.3, oy + (ey - oy) * 0.05, ox + (ex - ox) * bend, ey, ex, ey)
        t = rng.random()
        col = mix(mix(c1, c2, t), "#FFFFFF", rng.uniform(0.0, 0.4))
        col = mix(bg0, col, rng.uniform(0.35, 1.0))
        doc.add("Streams", Shape(p, stroke=col, width=s * rng.uniform(0.0008, 0.0028), cap="round"))
        streams.append((ex, ey, bend))
    for k in range(rng.randint(10, 16)):                          # a few short streams to the left of the light
        ey = oy + H * rng.uniform(-0.12, 0.12)
        p = Path()
        p.M(ox, oy)
        p.C(ox - W * 0.15, oy, ox - W * 0.3, ey, ox - W * rng.uniform(0.3, 0.5), ey)
        doc.add("Streams", Shape(p, stroke=mix(bg0, c1, rng.uniform(0.25, 0.6)), width=s * 0.0012, cap="round"))
    for _ in range(rng.randint(150, 200)):                        # flying squares along the streams, bigger nearer the edge
        ex, ey, bend = rng.choice(streams)
        t = rng.uniform(0.2, 1.0) ** 0.7
        a = (1 - t) ** 3 * 0 + 3 * (1 - t) ** 2 * t * 0.3 + 3 * (1 - t) * t * t * bend + t ** 3
        b = 3 * (1 - t) ** 2 * t * 0.05 + 3 * (1 - t) * t * t + t ** 3
        x, y = ox + (ex - ox) * a, oy + (ey - oy) * b
        k = s * (0.006 + 0.034 * t ** 2) * rng.uniform(0.5, 1.3)
        col = rng.choice([c3, c1, c2, "#FFFFFF", mix(c1, c3, 0.5)])
        col = mix(bg0, col, rng.uniform(0.4, 1.0) if t > 0.5 else rng.uniform(0.3, 0.7))
        doc.add("Blocks", Shape(rect(x - k / 2, y - k / 2, k, k), fill=col))
    for _ in range(140):                                          # dust of tiny dots
        x, y = rng.uniform(ox, W), rng.uniform(0, H)
        doc.add("Dots", Shape(circle(x, y, s * rng.uniform(0.0008, 0.002)), fill=mix(bg0, c3, rng.uniform(0.3, 0.9))))
    for k, (rr, c) in enumerate(((0.09, mix(c1, "#FFFFFF", 0.2)), (0.05, mix(c3, "#FFFFFF", 0.4)), (0.022, "#FFFFFF"))):   # the light
        doc.add("Light", Shape(ellipse(ox, oy, s * rr * 1.9, s * rr * 0.5), fill=mix(bg0, c, 0.35 + 0.3 * k)))
    doc.add("Light", Shape(ellipse(ox, oy, s * 0.45, s * 0.004), fill=mix(c3, "#FFFFFF", 0.5)))
    doc.add("Light", Shape(circle(ox, oy, s * 0.012), fill="#FFFFFF"))
    return doc, _info("light_burst", "Light Burst of Glowing Data Streams and Flying Squares with Copy Space",
                      ["light burst", "data streams", "flying squares", "digital particles"],
                      ["data", "speed", "big data", "technology", "internet", "information", "network", "banner", "header", "abstract"],
                      [c1, c2, c3], bg0)


# ============================================================================== dotted world map with data pins
def data_map(rng, W, H, pal):
    from .worldmask import land
    from . import fonts
    s = min(W, H)
    bg0 = rng.choice(["#06202B", "#0A1A2F", "#0C1530", "#071B24"])
    dot = rng.choice(["#2DD4E6", "#38BDF8", "#3FE0C5"])
    warm = rng.choice(["#FF5A5F", "#FF8A3D", "#FF4F79"])
    doc = Doc(W, H, bg0)
    _radial(doc, W, H, W * 0.6, H * 0.45, mix(bg0, dot, 0.18), bg0, sq=0.7)
    for _ in range(rng.randint(10, 16)):                          # flat bokeh circles in the back
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), s * rng.uniform(0.02, 0.08)
        doc.add("Bokeh", Shape(circle(x, y, r), fill=mix(bg0, rng.choice([dot, warm, "#FFFFFF"]), rng.uniform(0.08, 0.22))))
    lon0, lon1 = -125.0, 155.0
    lat0, lat1 = 72.0, -48.0
    mx0, mx1 = W * rng.uniform(0.18, 0.28), W * 1.08               # map sits right of centre, leaving copy space on the left
    my0, my1 = H * 0.08, H * 1.02
    step = 1.9
    pins = []
    lat = lat0
    while lat > lat1:
        lon = lon0
        while lon < lon1:
            if land(lon, lat):
                x = mx0 + (lon - lon0) / (lon1 - lon0) * (mx1 - mx0)
                y = my0 + (lat0 - lat) / (lat0 - lat1) * (my1 - my0)
                doc.add("Land", Shape(circle(x, y, s * 0.0042), fill=mix(bg0, dot, rng.uniform(0.55, 1.0))))
                if rng.random() < 0.006:
                    pins.append((x, y))
            lon += step
        lat -= step
    lw = s * 0.0016
    for (x, y) in pins[:rng.randint(10, 16)]:                     # data pins: a vertical line with rings and dots on it
        top = y - H * rng.uniform(0.15, 0.5)
        col = rng.choice([warm, warm, "#FFFFFF", "#FFB13D"])
        _poly(doc, "Pins", [(x, y), (x, top)], stroke=mix(bg0, col, 0.7), width=lw, closed=False)
        for k in range(rng.randint(1, 3)):
            yy = y - (y - top) * rng.random()
            if rng.random() < 0.5:
                doc.add("Rings", Shape(circle(x, yy, s * 0.009), stroke=col, width=lw * 1.4))
            else:
                doc.add("Rings", Shape(circle(x, yy, s * 0.007), fill=col))
        doc.add("Rings", Shape(circle(x, y, s * 0.006), fill="#FFFFFF"))
    hx, hy, hr = W * rng.uniform(0.1, 0.16), H * rng.uniform(0.45, 0.6), s * 0.11   # hexagon network with a user and a magnifier
    centres = [(hx, hy), (hx + hr * 1.75, hy - hr * 1.0), (hx + hr * 1.75, hy + hr * 1.0)]
    for (x, y) in centres:
        _poly(doc, "Hex", [(x + math.cos(math.pi / 6 + k * math.pi / 3) * hr, y + math.sin(math.pi / 6 + k * math.pi / 3) * hr) for k in range(6)],
              stroke=mix(bg0, dot, 0.75), width=lw * 1.4)
    for (x, y) in centres[1:] + [(hx + hr * 3.3, hy)]:
        doc.add("Hex", Shape(circle(x, y, s * 0.006), fill=mix(bg0, "#FFFFFF", 0.8)))
    ux, uy = hx, hy
    doc.add("Hex", Shape(circle(ux - hr * 0.15, uy - hr * 0.25, hr * 0.17), fill=mix(bg0, dot, 0.8)))
    p = Path()
    p.M(ux - hr * 0.5, uy + hr * 0.35)
    p.C(ux - hr * 0.45, uy - hr * 0.05, ux + hr * 0.15, uy - hr * 0.05, ux + hr * 0.2, uy + hr * 0.35)
    p.Z()
    doc.add("Hex", Shape(p, fill=mix(bg0, dot, 0.8)))
    doc.add("Hex", Shape(circle(ux + hr * 0.28, uy - hr * 0.1, hr * 0.2), stroke=mix(bg0, "#FFFFFF", 0.85), width=lw * 2.2))
    _poly(doc, "Hex", [(ux + hr * 0.42, uy + hr * 0.04), (ux + hr * 0.62, uy + hr * 0.25)], stroke=mix(bg0, "#FFFFFF", 0.85), width=lw * 3, closed=False)
    for _ in range(rng.randint(5, 8)):                            # floating binary digits
        txt = rng.choice(["10", "01", "1", "0", "101", "10"])
        x, y = rng.uniform(0.05, 0.5) * W, rng.uniform(0.1, 0.9) * H
        sh, w, _, _ = fonts.text("montserrat_bold", txt, x, y, s * rng.uniform(0.03, 0.07), None,
                                 mix(bg0, "#FFFFFF", rng.uniform(0.35, 0.85)), keep_case=True)
        for g in sh:
            doc.add("Digits", g)
    return doc, _info("data_map", "Dotted World Map with Data Points, Hexagon Network and Binary Code",
                      ["dotted world map", "data pins", "hexagon network", "user icon", "magnifier", "binary code", "bokeh"],
                      ["global data", "world map", "big data", "analytics", "network", "connectivity", "fintech", "business",
                       "information", "digital transformation"], [dot, warm], bg0)


# ============================================================================== bold chevron stripes on a solid colour
def chevrons(rng, W, H, pal):
    s = min(W, H)
    base = rng.choice(["#1E5BE6", "#5B2EE6", "#0F9D8A", "#E5322D", "#F2701D", "#1B1F3B", "#0B7BD6"])
    doc = Doc(W, H, base)
    card = False                                                  # (the framed card look was dropped: full bleed reads better)
    if card:
        doc.add("Frame", Shape(rect(0, 0, W, H), fill=mix(base, "#FFFFFF", 0.88)))
        m = s * 0.04
        doc.add("Card", Shape(rounded_rect(m, m, W - 2 * m, H - 2 * m, s * 0.05), fill=base))
    direction = rng.choice(["up", "up", "right"])
    n = rng.randint(6, 9)
    ax = W * rng.uniform(0.72, 0.82)
    band = s * rng.uniform(0.045, 0.06)
    span = W * rng.uniform(0.28, 0.36)
    for k in range(n):                                            # nested chevrons, lighter towards the front
        col = mix(base, "#FFFFFF", 0.08 + 0.32 * (k / (n - 1)) ** 1.4)
        if direction == "up":
            y = H * 0.12 + k * band * 2.1
            pts = [(ax - span, y + span * 1.1), (ax, y), (ax + span, y + span * 1.1)]
        else:
            x = W * 0.48 + k * band * 2.1
            pts = [(x, H * 0.5 - span * 1.1), (x + span * 0.9, H * 0.5), (x, H * 0.5 + span * 1.1)]
        doc.add("Chevrons", Shape(polygon(pts, closed=False), stroke=col, width=band, cap="butt", join="miter"))
    if card:                                                      # keep the chevrons inside the card
        m = s * 0.04
        light = mix(base, "#FFFFFF", 0.88)
        doc.add("Mask", Shape(rect(0, 0, W, m), fill=light))
        doc.add("Mask", Shape(rect(0, H - m, W, m), fill=light))
        doc.add("Mask", Shape(rect(W - m, 0, m, H), fill=light))
        doc.add("Mask", Shape(rect(0, 0, m, H), fill=light))
        doc.add("Mask", Shape(rounded_rect(m, m, W - 2 * m, H - 2 * m, s * 0.05), stroke=light, width=s * 0.03))
    return doc, _info("chevrons", "Bold Chevron Arrow Stripes on Solid Color Background with Copy Space",
                      ["chevron stripes", "arrows", "solid color", "copy space"],
                      ["corporate", "banner", "growth", "business", "presentation", "fintech", "minimal", "header", "award",
                       "announcement"], [base], base)


# ============================================================================== flat node network on a solid colour
def plexus_flat(rng, W, H, pal):
    s = min(W, H)
    base = rng.choice(["#E10A16", "#1E5BE6", "#0F9D8A", "#F2701D", "#5B2EE6", "#111827", "#F2C14E"])
    dark = shade(base, -0.65) if base != "#111827" else "#8B95A7"
    doc = Doc(W, H, base)

    def mesh(n, cols_k, width, layer, node_r):
        pts = [(rng.uniform(0.06, 0.94) * W, rng.uniform(0.06, 0.94) * H) for _ in range(n)]
        seen = set()
        for i, (x, y) in enumerate(pts):
            near = sorted(range(n), key=lambda j: (pts[j][0] - x) ** 2 + (pts[j][1] - y) ** 2)[1:rng.randint(3, 4)]
            for j in near:
                key = (min(i, j), max(i, j))
                if key in seen:
                    continue
                seen.add(key)
                _poly(doc, layer, [pts[i], pts[j]], stroke=mix(base, dark, cols_k), width=width, closed=False)
        return pts
    back = mesh(rng.randint(40, 55), 0.22, s * 0.0018, "Back", 0)
    for (x, y) in back:
        doc.add("Back", Shape(circle(x, y, s * rng.uniform(0.003, 0.008)), fill=mix(base, dark, 0.22)))
    front = mesh(rng.randint(18, 26), 0.75, s * 0.0026, "Links", 0)
    for _ in range(rng.randint(2, 4)):                            # a few long lines reaching out to the edges
        a = rng.choice(front)
        edge = (rng.choice([0, W]), rng.uniform(0, H)) if rng.random() < 0.5 else (rng.uniform(0, W), rng.choice([0, H]))
        _poly(doc, "Links", [a, edge], stroke=mix(base, dark, 0.75), width=s * 0.0026, closed=False)
    for i, (x, y) in enumerate(front):
        r = s * rng.uniform(0.007, 0.015)
        doc.add("Nodes", Shape(circle(x, y, r), fill=mix(base, dark, 0.85)))
    for (x, y) in rng.sample(front, rng.randint(2, 3)):           # hub nodes with a ring
        r = s * rng.uniform(0.016, 0.026)
        doc.add("Hubs", Shape(circle(x, y, r), fill=mix(base, dark, 0.85)))
        doc.add("Hubs", Shape(circle(x, y, r * 1.7), stroke=mix(base, dark, 0.75), width=s * 0.0026))
    return doc, _info("plexus_flat", "Flat Network Mesh of Connected Nodes on Solid Color Background",
                      ["network mesh", "connected nodes", "hub nodes", "lines"],
                      ["network", "connection", "blockchain", "communication", "social network", "abstract", "minimal",
                       "geometric", "banner", "background"], [base, dark], base)


# ============================================================================== fading nested shapes (the chevrons' family)
_FADE_BASES = ["#1E5BE6", "#5B2EE6", "#0F9D8A", "#E5322D", "#F2701D", "#1B1F3B", "#0B7BD6", "#111827", "#C2185B", "#2E7D32",
               "#0E3B5C", "#6D28D9"]


def _fshape(kind, cx, cy, r):
    """One outline of `kind`, centred at (cx, cy), about r in radius."""
    if kind == "ring":
        return circle(cx, cy, r)
    if kind == "diamond":
        return polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)])
    if kind == "hexagon":
        return polygon([(cx + math.cos(math.pi / 6 + k * math.pi / 3) * r, cy + math.sin(math.pi / 6 + k * math.pi / 3) * r) for k in range(6)])
    if kind == "triangle":
        return polygon([(cx, cy - r), (cx + r * 0.95, cy + r * 0.62), (cx - r * 0.95, cy + r * 0.62)])
    if kind == "square":
        return rounded_rect(cx - r, cy - r, 2 * r, 2 * r, r * 0.22)
    if kind == "pill":
        return rounded_rect(cx - r * 1.5, cy - r * 0.62, r * 3, r * 1.24, r * 0.62)
    if kind == "arch":                                           # an open-bottomed arch
        p = Path()
        p.M(cx - r, cy + r * 1.4)
        p.L(cx - r, cy)
        for i in range(1, 25):
            a = math.pi + math.pi * i / 24
            p.L(cx + math.cos(a) * r, cy + math.sin(a) * r)
        p.L(cx + r, cy + r * 1.4)
        return p
    raise KeyError(kind)


def fade_shapes(rng, W, H, pal):
    s = min(W, H)
    base = rng.choice(_FADE_BASES)
    light = "#FFFFFF"
    doc = Doc(W, H, base)
    m = s * 0.04
    card = False                                                  # full bleed, no frame
    if card:
        doc.add("Frame", Shape(rect(0, 0, W, H), fill=mix(base, light, 0.88)))
        doc.add("Card", Shape(rounded_rect(m, m, W - 2 * m, H - 2 * m, s * 0.05), fill=base))
    kind = rng.choice(["ring", "diamond", "hexagon", "triangle", "square", "pill", "arch", "waves"])
    mode = rng.choice(["outline", "outline", "filled"])
    place = rng.choice(["corner", "side", "bleed"])
    n = rng.randint(6, 10)
    fade_up = rng.random() < 0.6                                 # inner shapes lighter, or outer shapes lighter
    if place == "corner":
        ax, ay = W * rng.uniform(0.88, 1.0), H * rng.choice([rng.uniform(0.85, 1.0), rng.uniform(0.0, 0.12)])
        R = s * rng.uniform(0.9, 1.2)
    elif place == "side":
        ax, ay = W * rng.uniform(0.72, 0.8), H * rng.uniform(0.45, 0.55)
        R = s * rng.uniform(0.42, 0.5)
    else:
        ax, ay = W * rng.uniform(0.85, 0.95), H * rng.uniform(0.3, 0.7)
        R = s * rng.uniform(0.6, 0.8)
    tunnel = rng.random() < 0.4 and kind != "waves"              # nested shapes drift towards one side, like a tunnel
    tdx, tdy = rng.uniform(-0.5, 0.0) * R / n, rng.uniform(-0.35, 0.35) * R / n
    band = R / n * rng.uniform(0.42, 0.55)
    layer = "Shapes"
    if kind == "waves":                                          # stacked wavy lines down one side
        x0 = W * rng.uniform(0.45, 0.6)
        amp, fr, ph = H * rng.uniform(0.02, 0.05), rng.uniform(1.0, 2.2), rng.uniform(0, 6)
        for k in range(n + 4):
            y = H * (k + 0.5) / (n + 4)
            pts = [(x, y + math.sin((x - x0) / W * fr * math.tau + ph) * amp * (0.3 + 0.7 * (x - x0) / (W - x0)))
                   for x in [x0 + (W * 1.02 - x0) * i / 40 for i in range(41)]]
            t = k / (n + 3)
            col = mix(base, light, 0.06 + 0.3 * (t if fade_up else 1 - t))
            doc.add(layer, Shape(smooth_open(pts), stroke=col, width=H / (n + 4) * 0.38, cap="round"))
    else:
        for k in range(n):                                       # largest first, so stepped fills stack properly
            t = k / (n - 1)
            r = R * (1 - t * 0.88)
            cx, cy = ax + tdx * k * (n / 4) if tunnel else ax, ay + tdy * k * (n / 4) if tunnel else ay
            col = mix(base, light, 0.05 + 0.32 * ((t if fade_up else 1 - t) ** 1.3))
            if mode == "filled":
                doc.add(layer, Shape(_fshape(kind, cx, cy, r), fill=col))
            else:
                doc.add(layer, Shape(_fshape(kind, cx, cy, r - band / 2), stroke=col, width=band, cap="butt", join="miter"))
    if rng.random() < 0.5:                                       # a few small accents in the copy-space side
        acc = mix(base, light, 0.35)
        for _ in range(rng.randint(2, 4)):
            x, y, r = W * rng.uniform(0.06, 0.4), H * rng.uniform(0.1, 0.9), s * rng.uniform(0.012, 0.028)
            akind = rng.choice(["ring", "plus", "dots"])
            if akind == "ring":
                doc.add("Accents", Shape(circle(x, y, r), stroke=acc, width=s * 0.004))
            elif akind == "plus":
                doc.add("Accents", Shape(polygon([(x - r, y), (x + r, y)], closed=False), stroke=acc, width=s * 0.005, cap="round"))
                doc.add("Accents", Shape(polygon([(x, y - r), (x, y + r)], closed=False), stroke=acc, width=s * 0.005, cap="round"))
            else:
                for i in range(3):
                    for j in range(3):
                        doc.add("Accents", Shape(circle(x + i * r * 0.9, y + j * r * 0.9, s * 0.0035), fill=acc))
    if card:                                                     # keep the shapes inside the card
        fr_ = mix(base, light, 0.88)
        for rc in (rect(0, 0, W, m), rect(0, H - m, W, m), rect(W - m, 0, m, H), rect(0, 0, m, H)):
            doc.add("Mask", Shape(rc, fill=fr_))
        doc.add("Mask", Shape(rounded_rect(m, m, W - 2 * m, H - 2 * m, s * 0.05), stroke=fr_, width=s * 0.03))
    name = {"ring": "Concentric Rings", "diamond": "Nested Diamonds", "hexagon": "Nested Hexagons", "triangle": "Nested Triangles",
            "square": "Nested Rounded Squares", "pill": "Nested Pill Shapes", "arch": "Nested Arches", "waves": "Stacked Wavy Lines"}[kind]
    return doc, _info("fade_shapes", f"{name} Fading on Solid Color Background with Copy Space",
                      [name.lower(), "tonal fade", "solid color", "copy space"],
                      ["corporate", "banner", "business", "presentation", "minimal", "geometric", "header", "modern",
                       "abstract", "announcement"], [base], base)


STYLES = {"wire_globe": "Wireframe globe band", "light_burst": "Light burst data streams", "data_map": "Dotted data world map",
          "chevrons": "Bold chevron stripes", "plexus_flat": "Flat node network", "fade_shapes": "Fading nested shapes"}
GENERATORS = {k: globals()[k] for k in STYLES}
