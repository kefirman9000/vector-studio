"""Detailed and transit maps: Robinson world maps, regional and state maps from Natural Earth 1:50m
(public domain), plus made-up subway and city street maps (no real places, no text).
"""
import math

from .core import Doc, Shape, Path, polygon, rect, circle, rounded_rect, smooth_open, smooth_closed, shade, mix, luminance, contrast
from .params import S, cells, count, var, get
from .tech import _dark_bg
from . import geo50

# ------------------------------------------------------------------ projections

_ROB = [  # Robinson table: latitude every 5 degrees -> (X factor, Y factor)
    (1.0000, 0.0000), (0.9986, 0.0620), (0.9954, 0.1240), (0.9900, 0.1860), (0.9822, 0.2480), (0.9730, 0.3100),
    (0.9600, 0.3720), (0.9427, 0.4340), (0.9216, 0.4958), (0.8962, 0.5571), (0.8679, 0.6176), (0.8350, 0.6769),
    (0.7986, 0.7346), (0.7597, 0.7903), (0.7186, 0.8435), (0.6732, 0.8936), (0.6213, 0.9394), (0.5722, 0.9761),
    (0.5322, 1.0000)]


def robinson(lon, lat):
    a = min(90.0, abs(lat)) / 5
    i = min(int(a), 17)
    t = a - i
    X = _ROB[i][0] + (_ROB[i + 1][0] - _ROB[i][0]) * t
    Y = _ROB[i][1] + (_ROB[i + 1][1] - _ROB[i][1]) * t
    return 0.8487 * X * math.radians(lon), 1.3523 * Y * (1 if lat >= 0 else -1)


def albers(lon0, lat1, lat2, lat0):
    p1, p2, p0 = map(math.radians, (lat1, lat2, lat0))
    n = (math.sin(p1) + math.sin(p2)) / 2
    C = math.cos(p1) ** 2 + 2 * n * math.sin(p1)
    r0 = math.sqrt(max(0.0, C - 2 * n * math.sin(p0))) / n

    def f(lon, lat):
        r = math.sqrt(max(0.0, C - 2 * n * math.sin(math.radians(lat)))) / n
        th = n * math.radians(lon - lon0)
        return r * math.sin(th), r0 - r * math.cos(th)
    return f


class Fit:
    """Projected (x, y up) -> artboard pixels, scaled to fit a box."""

    def __init__(self, proj, bbox, box, cover=False):
        (px0, py0, px1, py1), (bx, by, bw, bh) = bbox, box
        self.proj = proj
        self.s = (max if cover else min)(bw / (px1 - px0), bh / (py1 - py0))
        self.ox = bx + (bw - (px1 - px0) * self.s) / 2 - px0 * self.s
        self.oy = by + (bh - (py1 - py0) * self.s) / 2 + py1 * self.s
        self.w, self.h = (px1 - px0) * self.s, (py1 - py0) * self.s

    def __call__(self, lon, lat):
        x, y = self.proj(lon, lat)
        return self.ox + x * self.s, self.oy - y * self.s


def _bbox(proj, rings):
    xs, ys = [], []
    for r in rings:
        for lo, la in r:
            x, y = proj(lo, la)
            xs.append(x)
            ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def _ring_path(fit, rings, view=None, closed=True):
    p = Path()
    for r in rings:
        lons = [lo for lo, la in r]
        if max(lons) - min(lons) > 180:        # crosses the date line: skip rather than smear across the map
            continue
        if view and all(not (view[0] - 8 <= lo <= view[1] + 8 and view[2] - 8 <= la <= view[3] + 8) for lo, la in r):
            continue
        pts = [fit(lo, la) for lo, la in r]
        p.M(*pts[0])
        for q in pts[1:]:
            p.L(*q)
        if closed:
            p.Z()
    return p


def _box(W, H, pad_k=0.05):
    cs = get().copy_space
    ax0, ay0, ax1, ay1 = {"left": (0.42, 0, 1, 1), "right": (0, 0, 0.58, 1), "top": (0, 0.36, 1, 1),
                          "bottom": (0, 0, 1, 0.64)}.get(cs, (0, 0, 1, 1))
    pad = pad_k * min(W, H) * get().margin
    return ax0 * W + pad, ay0 * H + pad, (ax1 - ax0) * W - 2 * pad, (ay1 - ay0) * H - 2 * pad


def _info(style, subject, motifs, tags, colors, bg, extra_tags=("map", "cartography", "geography")):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + list(extra_tags), "colors": colors, "bg": bg, "size_class": "large_digital",
            "adobe_category": 3, "ss_categories": ["Backgrounds/Textures", "Business/Finance"], "noun": ""}


def _cols(pal, bg, k=1.25):
    return [c for c in pal.colors if contrast(c, bg) > k] or [shade(bg, -0.35), shade(bg, 0.35)]


def _four_colors(items, neighbours, ncol):
    """Greedy colouring so neighbouring regions differ (neighbours: idx -> set of idx)."""
    col = {}
    order = sorted(range(len(items)), key=lambda i: -len(neighbours.get(i, ())))
    for i in order:
        used = {col[j] for j in neighbours.get(i, ()) if j in col}
        col[i] = next((c for c in range(ncol) if c not in used), i % ncol)
    return col


def _touching(rings_list, tol=0.06):
    """Which regions share border points (grid-hashed vertices)."""
    cellmap = {}
    for i, rings in enumerate(rings_list):
        for r in rings:
            for lo, la in r[::2]:
                cellmap.setdefault((round(lo / tol), round(la / tol)), set()).add(i)
    nb = {}
    for s in cellmap.values():
        if len(s) > 1:
            for i in s:
                nb.setdefault(i, set()).update(s - {i})
    return nb


# ------------------------------------------------------------------ detailed world map

def detailed(rng, W, H, pal):
    light = rng.random() < 0.7
    ocean = pal.bg if light else _dark_bg(pal)
    if rng.random() < 0.35:
        ocean = rng.choice(["#D6ECF5", "#DCEFF7", "#E3F1F6", "#CFE6F2"]) if light else rng.choice(["#0E2235", "#10263B", "#132A3A"])
    doc = Doc(W, H, ocean)
    data = geo50.countries()
    fit = Fit(robinson, (-math.pi * 0.8487, -1.3523 * 0.62, math.pi * 0.8487, 1.3523 * 0.98), _box(W, H, 0.04))
    mode = rng.choice(["political", "political", "mono", "continents"])
    cols = _cols(pal, ocean)
    land = rng.choice(["#F4F1EA", "#EFEBE1", "#FAF7F0"]) if light else shade(ocean, 0.18)
    border = "#FFFFFF" if light else shade(ocean, -0.2)
    if mode == "mono":
        border = mix(land, "#000000", 0.25) if light else shade(land, 0.25)
    lw = fit.w * 0.0007
    grat = mix(ocean, "#FFFFFF" if not light or luminance(ocean) < 0.5 else "#5B7C99", 0.35)
    if rng.random() < 0.75:   # graticule every 15 / 30 degrees, drawn as curves
        step = rng.choice([15, 30])
        for lon in range(-180, 181, step):
            pts = [fit(lon, la) for la in range(-60, 85, 3)]
            doc.add("Graticule", Shape(polygon(pts, closed=False), stroke=grat, width=lw * 0.8))
        for lat in range(-60, 81, step):
            pts = [fit(lo, lat) for lo in range(-180, 181, 4)]
            doc.add("Graticule", Shape(polygon(pts, closed=False), stroke=grat, width=lw * 0.8))
        edge = [fit(-180, la) for la in range(-60, 86, 2)] + [fit(180, la) for la in range(85, -61, -2)]
        doc.add("Graticule", Shape(polygon(edge), stroke=grat, width=lw * 1.6))
    nb = _touching([d[3] for d in data]) if mode == "political" else {}
    cmap = _four_colors(data, nb, len(cols)) if mode == "political" else {}
    cont_col = {c: cols[i % len(cols)] for i, c in enumerate(["North America", "South America", "Europe", "Africa", "Asia", "Oceania"])}
    for i, (iso, cont, name, rings) in enumerate(data):
        if mode == "political":
            f = cols[cmap[i]]
        elif mode == "continents":
            f = cont_col.get(cont, cols[0])
        else:
            f = land
        doc.add("Countries", Shape(_ring_path(fit, rings), fill=f, stroke=border, width=lw, join="round", evenodd=True))
    water = ocean
    for name, rank, rings in geo50.lakes(4):
        doc.add("Lakes", Shape(_ring_path(fit, rings), fill=water, evenodd=True))
    if rng.random() < 0.6:
        rc = mix(water, "#2F6F9F", 0.35) if light else shade(water, 0.25)
        for name, rank, lines in geo50.rivers(3):
            for ln in lines:
                doc.add("Rivers", Shape(polygon([fit(lo, la) for lo, la in ln], closed=False), stroke=rc, width=lw * 1.2))
    label = {"political": "Detailed Political World Map", "mono": "Detailed World Map", "continents": "Detailed World Map With Continents"}[mode]
    return doc, _info("detailed", label, ["world map", "countries", "borders", "lakes", "rivers", "robinson projection"],
                      ["political map", "atlas", "education", "travel", "global", "detailed map", "earth"],
                      [cols[0], land if mode == "mono" else cols[1 % len(cols)]], ocean)


# ------------------------------------------------------------------ regional maps (Albers, 1:50m)

REGIONS = {   # name: (lon0, lon1, lat0, lat1, highlight continents or iso codes)
    "Europe": (-25, 45, 34, 71, ("Europe",)),
    "Africa": (-19, 52, -36, 38, ("Africa",)),
    "North America": (-168, -52, 7, 72, ("North America",)),
    "South America": (-82, -34, -56, 13, ("South America",)),
    "Asia": (26, 150, -11, 62, ("Asia",)),
    "Australia and Oceania": (110, 180, -48, -3, ("Oceania",)),
    "Middle East": (25, 63, 12, 42, ("SAU", "IRN", "IRQ", "SYR", "JOR", "ISR", "PSX", "LBN", "TUR", "YEM", "OMN", "ARE", "QAT", "KWT", "BHR", "EGY", "CYP", "CYN")),
    "Southeast Asia": (92, 142, -11, 24, ("THA", "VNM", "LAO", "KHM", "MMR", "MYS", "SGP", "IDN", "PHL", "BRN", "TLS")),
    "Central America and Caribbean": (-93, -59, 7, 24, ("MEX", "GTM", "BLZ", "SLV", "HND", "NIC", "CRI", "PAN", "CUB", "JAM", "HTI", "DOM", "PRI", "BHS")),
    "Scandinavia": (3, 32, 54, 71.5, ("NOR", "SWE", "DNK", "FIN", "ISL")),
    "Mediterranean": (-8, 37, 29, 47, ("ESP", "FRA", "ITA", "GRC", "TUR", "HRV", "MLT", "CYP", "SVN", "ALB", "MNE", "BIH", "TUN", "LBY", "EGY", "MAR", "DZA", "ISR", "LBN", "SYR", "PRT")),
    "East Asia": (98, 147, 18, 53, ("CHN", "JPN", "KOR", "PRK", "MNG", "TWN")),
    "South Asia": (60, 98, 5, 37, ("IND", "PAK", "BGD", "NPL", "BTN", "LKA", "AFG", "MDV")),
}


def _region_view(name):
    lon0, lon1, lat0, lat1, hi = REGIONS[name]
    return albers((lon0 + lon1) / 2, lat0 + (lat1 - lat0) / 6, lat1 - (lat1 - lat0) / 6, (lat0 + lat1) / 2), (lon0, lon1, lat0, lat1), hi


def region(rng, W, H, pal):
    name = rng.choice(list(REGIONS))
    proj, view, hi = _region_view(name)
    lon0, lon1, lat0, lat1 = view
    edge = [(lon0, la) for la in range(int(lat0), int(lat1) + 1)] + [(lo, lat1) for lo in range(int(lon0), int(lon1) + 1)] + \
           [(lon1, la) for la in range(int(lat1), int(lat0) - 1, -1)] + [(lo, lat0) for lo in range(int(lon1), int(lon0) - 1, -1)]
    bb = _bbox(proj, [edge])
    light = rng.random() < 0.7
    sea = rng.choice(["#D6ECF5", "#DFF0F7", pal.bg, pal.bg]) if light else _dark_bg(pal)
    doc = Doc(W, H, sea)
    fit = Fit(proj, bb, _box(W, H, 0.03))    # whole region visible; neighbouring land fills the sides
    cols = _cols(pal, sea)
    other = rng.choice(["#EDEAE3", "#F2EFE9", "#E8E4DC"]) if light else shade(sea, 0.12)
    border = "#FFFFFF" if light else shade(sea, -0.15)
    lw = min(W, H) * 0.0012
    wide = (view[0] - 45, view[1] + 45, view[2] - 30, view[3] + 30)
    data = [d for d in geo50.countries() if any(wide[0] <= lo <= wide[1] and wide[2] <= la <= wide[3]
                                                   for r in d[3] for lo, la in r[::4])]
    mode = rng.choice(["political", "political", "solid"])
    inside = [i for i, d in enumerate(data) if d[1] in hi or d[0] in hi]
    nb = _touching([data[i][3] for i in inside])
    cmap = _four_colors(inside, nb, len(cols))
    k = {idx: cmap[j] for j, idx in enumerate(inside)}
    for i, (iso, cont, cname, rings) in enumerate(data):
        if i in k:
            f = cols[k[i]] if mode == "political" else cols[0]
            st = border if mode == "political" else mix(cols[0], "#FFFFFF" if light else "#000000", 0.45)
            doc.add("Countries", Shape(_ring_path(fit, rings, wide), fill=f, stroke=st, width=lw, join="round", evenodd=True))
        else:
            doc.add("Neighbours", Shape(_ring_path(fit, rings, wide), fill=other, stroke=shade(other, -0.08), width=lw * 0.7, join="round", evenodd=True))
    for lname, rank, rings in geo50.lakes(6):
        doc.add("Lakes", Shape(_ring_path(fit, rings, wide), fill=sea, evenodd=True))
    rc = mix(sea, "#2F6F9F", 0.4) if light else shade(sea, 0.3)
    if rng.random() < 0.7:
        for rname, rank, lines in geo50.rivers(5):
            for ln in lines:
                if any(view[0] <= lo <= view[1] and view[2] <= la <= view[3] for lo, la in ln):
                    doc.add("Rivers", Shape(polygon([fit(lo, la) for lo, la in ln], closed=False), stroke=rc, width=lw * 1.3))
    doc.layers.sort(key=lambda l: ["Neighbours", "Countries", "Lakes", "Rivers"].index(l[0]) if l[0] in ("Neighbours", "Countries", "Lakes", "Rivers") else 9)
    return doc, _info("region", f"{name} Map", [f"{name.lower()} map", "countries", "borders", "regional map", "lakes", "rivers"],
                      ["political map", "atlas", "travel", "tourism", "education", "detailed map"], cols[:3], sea)


# ------------------------------------------------------------------ countries with states / provinces

STATE_VIEWS = {   # iso: (label, lon0, lat1, lat2, lat0, drop postal codes)
    "USA": ("United States", -96, 29.5, 45.5, 37.5, ("AK", "HI")),
    "CAN": ("Canada", -96, 50, 70, 60, ()),
    "AUS": ("Australia", 134, -18, -36, -27, ()),
    "BRA": ("Brazil", -54, -5, -25, -14, ()),
    "IND": ("India", 80, 12, 28, 21, ()),
    "CHN": ("China", 105, 25, 47, 35, ()),
    "ZAF": ("South Africa", 25, -24, -33, -29, ()),
}


def states(rng, W, H, pal):
    iso = rng.choice(["USA", "USA", "USA", "CAN", "AUS", "BRA", "IND", "CHN", "ZAF"])
    label, lon0, la1, la2, la0, drop = STATE_VIEWS[iso]
    regs = [s for s in geo50.states(iso) if s[2] not in drop]
    proj = albers(lon0, la1, la2, la0)
    bb = _bbox(proj, [r for s in regs for r in s[3]])
    light = rng.random() < 0.75
    bg = pal.bg if light else _dark_bg(pal)
    doc = Doc(W, H, bg)
    fit = Fit(proj, bb, _box(W, H, 0.06))
    cols = _cols(pal, bg)
    mode = rng.choice(["political", "political", "mono", "outline", "dots"])
    border = bg if mode == "political" else (mix(cols[0], bg, 0.55) if mode == "mono" else cols[0])
    lw = min(W, H) * rng.uniform(0.0012, 0.002)
    if rng.random() < 0.4 and mode != "dots":    # neighbouring countries, faded
        oth = mix(cols[0], bg, 0.88)
        for ciso, cont, cname, rings in geo50.countries():
            if ciso != iso and any(abs(lo - lon0) < 45 and abs(la - la0) < 30 for r in rings for lo, la in r[::6]):
                doc.add("Neighbours", Shape(_ring_path(fit, rings), fill=oth, evenodd=True))
    if mode == "dots":
        import pyclipper as pc
        polys = []
        for s in regs:
            for r in s[3]:
                polys.append([fit(lo, la) for lo, la in r])
        step = fit.w / cells(rng.choice([70, 90, 110]), 30, 250)
        x0 = fit.ox + bb[0] * fit.s
        y0 = fit.oy - bb[3] * fit.s
        y = y0 + step / 2
        while y < y0 + fit.h:
            x = x0 + step / 2
            while x < x0 + fit.w:
                if any(pc.PointInPolygon((x, y), p) for p in polys):
                    doc.add("Dots", Shape(circle(x, y, step * 0.36), fill=cols[0]))
                x += step
            y += step
    else:
        nb = _touching([s[3] for s in regs], 0.08)
        cmap = _four_colors(regs, nb, len(cols))
        for i, (ciso, name, postal, rings) in enumerate(regs):
            if mode == "political":
                f = cols[cmap[i]]
            elif mode == "mono":
                f = cols[0]
            else:
                f = None
            doc.add("States", Shape(_ring_path(fit, rings), fill=f, stroke=border if mode != "outline" else cols[0],
                                    width=lw * (0.8 if mode == "political" else 1), join="round", evenodd=True))
    unit = {"USA": "States", "CAN": "Provinces", "AUS": "States", "BRA": "States", "IND": "States", "CHN": "Provinces", "ZAF": "Provinces"}[iso]
    short = {"USA": "USA"}.get(iso, label)
    one = unit[:-1] if unit.endswith("s") else unit
    kind = {"political": f"Political {short} Map With Colorful {unit}", "mono": f"{short} Map With {one} Borders",
            "outline": f"{short} Outline Map With {one} Borders", "dots": f"Dotted {short} Map"}[mode]
    return doc, _info("states", kind, [f"{label.lower()} map", f"{unit.lower()}", f"{one.lower()} borders", "country map", "administrative map"],
                      ["political map", "atlas", "education", "geography", "detailed map", label.lower()], cols[:3], bg,
                      ("map", "cartography", "country"))


# ------------------------------------------------------------------ subway / metro map (made up)

TRANSIT = ["#E53935", "#1E88E5", "#43A047", "#FB8C00", "#8E24AA", "#FDD835", "#6D4C41", "#EC407A", "#00ACC1", "#7CB342", "#3949AB"]


def _octi(a, b, diag_first):
    """Octilinear connection from a to b on a grid (a straight leg and a 45-degree leg)."""
    (x1, y1), (x2, y2) = a, b
    dx, dy = x2 - x1, y2 - y1
    d = min(abs(dx), abs(dy))
    sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
    mid = (x1 + sx * d, y1 + sy * d) if diag_first else (x2 - sx * d, y2 - sy * d)
    return [a, mid, b]


def _clean(pts):
    out = []
    for p in pts:
        if not out or (abs(p[0] - out[-1][0]) > 1e-6 or abs(p[1] - out[-1][1]) > 1e-6):
            out.append(p)
    i = 1
    while i < len(out) - 1:        # drop points on straight runs
        (ax, ay), (bx, by), (cx, cy) = out[i - 1], out[i], out[i + 1]
        if abs((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) < 1e-6:
            out.pop(i)
        else:
            i += 1
    return out


def _rounded_poly(pts, r):
    """Polyline with rounded corners (quadratic-ish via cubic)."""
    p = Path().M(*pts[0])
    for i in range(1, len(pts) - 1):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[i + 1]
        l1, l2 = math.hypot(bx - ax, by - ay), math.hypot(cx - bx, cy - by)
        rr = min(r, l1 / 2, l2 / 2)
        p1 = (bx - (bx - ax) / l1 * rr, by - (by - ay) / l1 * rr)
        p2 = (bx + (cx - bx) / l2 * rr, by + (cy - by) / l2 * rr)
        p.L(*p1)
        p.C(p1[0] + (bx - p1[0]) * 0.55, p1[1] + (by - p1[1]) * 0.55, p2[0] + (bx - p2[0]) * 0.55, p2[1] + (by - p2[1]) * 0.55, *p2)
    p.L(*pts[-1])
    return p


def _along(pts, step):
    """Points every `step` along a polyline (excluding the ends' half step)."""
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs)
    n = max(2, int(total / step))
    out = []
    for k in range(n + 1):
        d = total * k / n
        for a, b in segs:
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if d <= L + 1e-9:
                t = d / L if L else 0
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.atan2(b[1] - a[1], b[0] - a[0])))
                break
            d -= L
    return out


def _turn(a, b, c):
    a1 = math.atan2(b[1] - a[1], b[0] - a[0])
    a2 = math.atan2(c[1] - b[1], c[0] - b[0])
    d = abs(a2 - a1) % math.tau
    return min(d, math.tau - d)


def _seg_dist(x, y, pts):
    best = 1e18
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay
        L = dx * dx + dy * dy
        t = 0 if L == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def _crossings(p, q):
    out = []
    for (a, b) in zip(p, p[1:]):
        for (c, d) in zip(q, q[1:]):
            r = (b[0] - a[0], b[1] - a[1])
            s_ = (d[0] - c[0], d[1] - c[1])
            den = r[0] * s_[1] - r[1] * s_[0]
            if abs(den) < 1e-9:
                continue
            t = ((c[0] - a[0]) * s_[1] - (c[1] - a[1]) * s_[0]) / den
            u = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / den
            if 0 <= t <= 1 and 0 <= u <= 1:
                out.append((a[0] + t * r[0], a[1] + t * r[1]))
    return out


def subway(rng, W, H, pal):
    dark = rng.random() < 0.3
    bg = rng.choice(["#FFFFFF", "#FAFAF7", "#F5F5F2"]) if not dark else rng.choice(["#121826", "#1A1F2B", "#0F1B2D"])
    ink = "#1E1E1E" if not dark else "#F2F2F2"
    doc = Doc(W, H, bg)
    g = min(W, H) / cells(rng.choice([16, 18, 20]), 8, 40)          # grid unit
    nx, ny = int(W / g), int(H / g)
    lw = g * 0.32 * get().stroke
    # water and parks underneath
    if rng.random() < 0.8:
        wy = rng.uniform(0.3, 0.7) * H
        pts = [(-W * 0.05 + W * 1.1 * t / 6, wy + rng.uniform(-0.12, 0.12) * H) for t in range(7)]
        wcol = "#CFE8F7" if not dark else "#1E3550"
        doc.add("Water", Shape(smooth_open(pts), stroke=wcol, width=g * rng.uniform(1.2, 2.0), cap="butt"))
    pcol = "#DDEFD5" if not dark else "#1F3326"
    for _ in range(rng.randint(2, 4)):
        w, h = g * rng.randint(2, 5), g * rng.randint(2, 4)
        x, y = rng.uniform(0, W - w), rng.uniform(0, H - h)
        doc.add("Parks", Shape(rounded_rect(x, y, w, h, g * 0.6), fill=pcol))
    # lines through a few hubs
    cx, cy = nx // 2, ny // 2
    hubs = [(cx + rng.randint(-3, 3), cy + rng.randint(-2, 2)) for _ in range(rng.randint(2, 3))]
    nlines = count(rng.randint(4, 7), 2, len(TRANSIT))
    colors = TRANSIT[:]
    rng.shuffle(colors)
    lines = []
    sides = [("L", "R"), ("T", "B"), ("L", "B"), ("T", "R"), ("L", "T"), ("B", "R")]
    def edge_pt(side):
        m = 1
        if side == "L":
            return (m, rng.randint(2, ny - 3))
        if side == "R":
            return (nx - m, rng.randint(2, ny - 3))
        if side == "T":
            return (rng.randint(2, nx - 3), m)
        return (rng.randint(2, nx - 3), ny - m)
    used_offsets = set()

    def overlaps(pts, others):
        samp = _along(pts, g * 0.5)
        run = 0
        for (x, y, _) in samp:
            close = any(_seg_dist(x, y, o) < lw * 1.3 for o in others)
            run = run + 1 if close else 0
            if run >= 3:
                return True
        return False

    for li in range(nlines):
        for attempt in range(25):
            s1, s2 = sides[li % len(sides)] if attempt == 0 else rng.choice(sides)
            a, b = edge_pt(s1), edge_pt(s2)
            hub = hubs[(li + attempt) % len(hubs)]
            off = (rng.randint(-1, 1), rng.randint(-1, 1))
            if off in used_offsets and attempt < 10:
                continue
            h = (hub[0] + off[0], hub[1] + off[1])
            via = [a, h]
            if rng.random() < 0.4:
                h2 = hubs[(li + 1) % len(hubs)]
                via.append((h2[0] + off[1], h2[1] - off[0]))
            via.append(b)
            pts = []
            for i in range(len(via) - 1):
                seg = _octi(via[i], via[i + 1], rng.random() < 0.5)
                pts += seg if not pts else seg[1:]
            pts = _clean([(x * g, y * g) for x, y in pts])
            turns_ok = all(_turn(pts[i - 1], pts[i], pts[i + 1]) < math.radians(100) for i in range(1, len(pts) - 1))
            length = sum(math.hypot(q[0] - p_[0], q[1] - p_[1]) for p_, q in zip(pts, pts[1:]))
            if turns_ok and length > min(W, H) * 0.7 and not overlaps(pts, [p for _, p in lines]):
                used_offsets.add(off)
                lines.append((colors[li % len(colors)], pts))
                break
    nlines = len(lines)
    loop = rng.random() < 0.35
    if loop:                                   # circle line as a rounded octagon around the centre
        r = min(nx, ny) * g * 0.28
        oc = [(W / 2 + r * math.cos(a), H / 2 + r * math.sin(a)) for a in [math.pi / 8 + k * math.pi / 4 for k in range(8)]]
        lines.append((colors[nlines % len(colors)], oc + [oc[0]]))
    for col, pts in lines:
        doc.add("Lines", Shape(_rounded_poly(pts, g * 0.9), stroke=col, width=lw, join="round", cap="round"))
    # interchanges where lines cross, merged when close together
    cross = []
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            for p in _crossings(lines[i][1], lines[j][1]):
                if g < p[0] < W - g and g < p[1] < H - g:
                    cross.append(p)
    hubs_px = []
    for p in cross:
        for hp in hubs_px:
            if math.hypot(p[0] - hp[0], p[1] - hp[1]) < g * 1.1:
                hp[2].append(p)
                break
        else:
            hubs_px.append([p[0], p[1], [p]])
    hubs_px = [(sum(q[0] for q in h[2]) / len(h[2]), sum(q[1] for q in h[2]) / len(h[2]), len(h[2])) for h in hubs_px]
    tick = rng.random() < 0.5
    spacing = g * rng.choice([1.5, 2, 2.5])
    for li, (col, pts) in enumerate(lines):
        for (x, y, ang) in _along(pts, spacing)[1:-1]:
            if not (g < x < W - g and g < y < H - g):
                continue
            if any(math.hypot(x - hx, y - hy) < g * 0.9 for hx, hy, _ in hubs_px):
                continue
            if tick:
                nxp, nyp = -math.sin(ang), math.cos(ang)
                doc.add("Stations", Shape(polygon([(x, y), (x + nxp * lw * 1.1, y + nyp * lw * 1.1)], closed=False), stroke=col, width=lw * 0.6, cap="butt"))
            else:
                doc.add("Stations", Shape(circle(x, y, lw * 0.62), fill=bg, stroke=col, width=lw * 0.3))
    for hx, hy, n in hubs_px:
        r = lw * (1.05 if n == 1 else 1.35)
        doc.add("Interchanges", Shape(circle(hx, hy, r), fill=bg, stroke=ink, width=lw * 0.38))
    # terminus discs
    for col, pts in lines[:nlines]:
        for (x, y) in (pts[0], pts[-1]):
            if not (0 <= x <= W and 0 <= y <= H):
                continue
            doc.add("Termini", Shape(circle(x, y, lw * 1.1), fill=col, stroke=bg, width=lw * 0.25))
    return doc, _info("subway", "Subway Metro Map", ["subway map", "metro map", "transit lines", "stations", "interchanges", "underground"],
                      ["public transport", "city transit", "train", "railway", "scheme", "transportation", "urban", "infographic"],
                      [colors[0], colors[1]], bg, ("transport map", "city map", "navigation"))


# ------------------------------------------------------------------ city street map (made up)

CITY_THEMES = {
    "day": {"bg": "#F1EEE8", "block": "#E3DFD7", "street": "#FFFFFF", "major": "#FFD46B", "casing": "#E8B84A",
            "water": "#AADAFF", "park": "#C8E6C0", "route": "#2B7BFF", "pin": "#E53935"},
    "light": {"bg": "#F6F6F4", "block": "#E9E9E6", "street": "#FFFFFF", "major": "#FFFFFF", "casing": "#D5D5D0",
              "water": "#C9E3F2", "park": "#D6EBD0", "route": "#1A73E8", "pin": "#EA4335"},
    "night": {"bg": "#1D2330", "block": "#262E3D", "street": "#38445A", "major": "#56657F", "casing": "#2E3749",
              "water": "#0F1A2B", "park": "#203329", "route": "#4FC3F7", "pin": "#FF5370"},
    "blueprint": {"bg": "#1F4E79", "block": "#24598A", "street": "#3C76A9", "major": "#9CC3E6", "casing": "#2F679A",
                  "water": "#173C5E", "park": "#2B6487", "route": "#FFD54F", "pin": "#FF7043"},
}


def citymap(rng, W, H, pal):
    theme_name = rng.choice(["day", "light", "light", "night", "blueprint", "palette"])
    if theme_name == "palette":
        base = pal.bg if luminance(pal.bg) > 0.6 else "#F4F2EE"
        acc = max(pal.colors, key=lambda c: contrast(c, base))
        th = {"bg": base, "block": shade(base, -0.06), "street": "#FFFFFF", "major": mix(acc, "#FFFFFF", 0.65),
              "casing": mix(acc, base, 0.4), "water": mix("#9CCBEA", base, 0.3), "park": mix("#BFE0B5", base, 0.3),
              "route": acc, "pin": next((c for c in pal.colors if c != acc and contrast(c, base) > 2), "#E53935")}
    else:
        th = CITY_THEMES[theme_name]
    doc = Doc(W, H, th["street"])
    blk = S(min(W, H) / rng.uniform(16, 24))      # block size
    gap = blk * rng.uniform(0.16, 0.24)            # street width
    zones = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(-0.6, 0.6) if k else 0.0, blk * rng.uniform(0.8, 1.3))
             for k in range(rng.randint(2, 4))]
    # river: a band of smooth curve, avoided by blocks
    river = None
    if rng.random() < 0.75:
        vert = rng.random() < 0.5
        n = 6
        if vert:
            pts = [(W * rng.uniform(0.3, 0.7) + W * 0.12 * math.sin(t * 1.3 + rng.uniform(0, 3)), -H * 0.1 + H * 1.2 * t / n) for t in range(n + 1)]
        else:
            pts = [(-W * 0.1 + W * 1.2 * t / n, H * rng.uniform(0.3, 0.7) + H * 0.12 * math.sin(t * 1.3 + rng.uniform(0, 3))) for t in range(n + 1)]
        rw = blk * rng.uniform(1.2, 2.2)
        dense = _along(_dense(pts), blk * 0.3)
        river = ([(x, y) for x, y, _ in dense], rw)
    def near_river(x, y, m):
        if not river:
            return False
        return any((x - px) ** 2 + (y - py) ** 2 < (river[1] / 2 + m) ** 2 for px, py in river[0])
    parks = set()
    blocks = []
    for zi, (zx, zy, ang, bsz) in enumerate(zones):
        ca, sa = math.cos(ang), math.sin(ang)
        R = math.hypot(W, H)
        n = int(R / bsz) + 2
        for j in range(-n, n):
            for i in range(-n, n):
                u, v = i * bsz, j * bsz
                cxp = zx + (u + bsz / 2) * ca - (v + bsz / 2) * sa
                cyp = zy + (u + bsz / 2) * sa + (v + bsz / 2) * ca
                if not (-bsz < cxp < W + bsz and -bsz < cyp < H + bsz):
                    continue
                d = sorted((math.hypot(cxp - z[0], cyp - z[1]), k) for k, z in enumerate(zones))
                if d[0][1] != zi or (len(d) > 1 and d[1][0] - d[0][0] < bsz * 0.45):
                    continue
                if near_river(cxp, cyp, bsz * 0.75):
                    continue
                q = [(u + gap / 2, v + gap / 2), (u + bsz - gap / 2, v + gap / 2), (u + bsz - gap / 2, v + bsz - gap / 2), (u + gap / 2, v + bsz - gap / 2)]
                poly = [(zx + a * ca - b * sa, zy + a * sa + b * ca) for a, b in q]
                blocks.append((poly, (cxp, cyp)))
    # parks: a few clusters of neighbouring blocks
    centers = [rng.choice(blocks)[1] for _ in range(rng.randint(1, 3))] if blocks else []
    for poly, (x, y) in blocks:
        park = any(math.hypot(x - px, y - py) < blk * rng.uniform(1.2, 2.2) for px, py in centers)
        doc.add("Parks" if park else "Blocks", Shape(polygon(poly), fill=th["park"] if park else th["block"]))
    doc.layers.insert(0, ("Ground", [Shape(rect(0, 0, W, H), fill=th["street"])]))
    if river:
        doc.add("Water", Shape(polygon(river[0], closed=False), stroke=th["water"], width=river[1], cap="butt"))
    # major roads: long gentle curves with casing
    majors = []
    for k in range(rng.randint(2, 4)):
        if k % 2 == 0:
            y = H * rng.uniform(0.15, 0.85)
            pts = [(-W * 0.05, y), (W * 0.35, y + H * rng.uniform(-0.12, 0.12)), (W * 0.7, y + H * rng.uniform(-0.12, 0.12)), (W * 1.05, y + H * rng.uniform(-0.1, 0.1))]
        else:
            x = W * rng.uniform(0.15, 0.85)
            pts = [(x, -H * 0.05), (x + W * rng.uniform(-0.12, 0.12), H * 0.35), (x + W * rng.uniform(-0.12, 0.12), H * 0.7), (x + W * rng.uniform(-0.1, 0.1), H * 1.05)]
        majors.append(_dense(pts))
    mw = gap * 1.9
    for pts in majors:
        doc.add("Road casing", Shape(polygon(pts, closed=False), stroke=th["casing"], width=mw * 1.35))
    for pts in majors:
        doc.add("Roads", Shape(polygon(pts, closed=False), stroke=th["major"], width=mw))
    # navigation route along a major road, with start dot and destination pin
    if rng.random() < 0.8 and majors:
        road = rng.choice(majors)
        n = len(road)
        i0 = rng.randint(int(n * 0.1), int(n * 0.35))
        i1 = rng.randint(int(n * 0.65), int(n * 0.9))
        route = road[i0:i1 + 1]
        doc.add("Route", Shape(polygon(route, closed=False), stroke=shade(th["route"], -0.25), width=mw * 0.95))
        doc.add("Route", Shape(polygon(route, closed=False), stroke=th["route"], width=mw * 0.7))
        sx, sy = route[0]
        doc.add("Route", Shape(circle(sx, sy, mw * 0.75), fill="#FFFFFF"))
        doc.add("Route", Shape(circle(sx, sy, mw * 0.5), fill=th["route"]))
        ex, ey = route[-1]
        _pin(doc, ex, ey, blk * 0.9, th["pin"], "#FFFFFF")
    for _ in range(rng.randint(0, 4)):          # a few points of interest
        if blocks:
            poly, (x, y) = rng.choice(blocks)
            _pin(doc, x, y, blk * 0.55, rng.choice([th["pin"], th["route"], "#FB8C00", "#43A047"]), "#FFFFFF")
    return doc, _info("citymap", "City Street Map", ["city map", "street map", "streets", "blocks", "river", "parks", "gps route"],
                      ["navigation", "location", "urban", "town plan", "delivery", "directions", "travel", "gps"],
                      [th["route"], th["block"]], th["bg"], ("map", "city plan", "navigation map"))


def _dense(pts, n=14):
    """Catmull-Rom sampled polyline through the points."""
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[d]) + (-p0[d] + p2[d]) * t + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t2 +
                                    (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * t3) for d in (0, 1)))
    out.append(pts[-1])
    return out


def _pin(doc, x, y, s, col, hole):
    pts = [(x, y)]
    for t in range(21):
        a = math.pi * (0.8 + 1.4 * t / 20)
        pts.append((x + s * 0.5 * math.cos(a), y - s * 1.05 + s * 0.5 * math.sin(a)))
    doc.add("Pins", Shape(circle(x, y, s * 0.16), fill=mix(col, "#000000", 0.5)))
    doc.add("Pins", Shape(polygon(pts), fill=col))
    doc.add("Pins", Shape(circle(x, y - s * 1.05, s * 0.2), fill=hole))


# ------------------------------------------------------------------ isometric 3D map

def isometric(rng, W, H, pal):
    from .worldshapes import countries as c110
    light = rng.random() < 0.6
    bg = pal.bg if light else _dark_bg(pal)
    doc = Doc(W, H, bg)
    which = rng.choice(["world", "world", "region"])
    if which == "world":
        data = [(d[0], d[1], d[3]) for d in c110()]
        proj = robinson
        bb = (-math.pi * 0.8487, -1.3523 * 0.62, math.pi * 0.8487, 1.3523 * 0.98)
        subject = "Isometric 3D World Map"
        hi = None
    else:
        name = rng.choice(["Europe", "Africa", "North America", "South America", "Australia and Oceania"])
        proj, view, hi = _region_view(name)
        lon0, lon1, lat0, lat1 = view
        data = []
        for d in geo50.countries():
            if not (d[1] in hi or d[0] in hi) or d[0] == "RUS":
                continue
            rings = [r for r in d[3] if lon0 <= sum(p[0] for p in r) / len(r) <= lon1 and lat0 <= sum(p[1] for p in r) / len(r) <= lat1]
            if rings:
                data.append((d[0], d[1], rings))
        bb = _bbox(proj, [r for d in data for r in d[2]])
        subject = f"Isometric 3D {name} Map"
    tilt = rng.uniform(0.58, 0.7)
    P = lambda lo, la: (proj(lo, la)[0], proj(lo, la)[1] * tilt)
    rings_all = [(iso, cont, [r for r in rings if max(p[0] for p in r) - min(p[0] for p in r) <= 180]) for iso, cont, rings in data]
    full = _bbox(P, [r for _, _, rr in rings_all for r in rr])
    df = rng.uniform(0.045, 0.07)                       # extrusion depth as a share of the map height
    depth_u = df * (full[3] - full[1])

    def big(r):    # islands smaller than the extrusion would turn into tall slivers
        x0, y0, x1, y1 = _bbox(P, [r])
        return max(x1 - x0, y1 - y0) > depth_u * 1.6
    kept = [(iso, cont, [r for r in rr if big(r)]) for iso, cont, rr in rings_all]
    kept = [k for k in kept if k[2]]
    x0, y0, x1, y1 = _bbox(P, [r for _, _, rr in kept for r in rr])
    # room below and to the right for the sides and the drop shadow, then fill the artboard
    fit = Fit(P, (x0, y0 - depth_u * 1.7, x1 + depth_u * 0.7, y1), _box(W, H, 0.035))
    cols = _cols(pal, bg, 2.2)
    top = cols[0]
    multi = rng.random() < 0.5
    depth = depth_u * fit.s
    steps = 10
    shadow = mix(bg, "#000000", 0.18)
    paths = [(iso, cont, _ring_path(fit, rr)) for iso, cont, rr in kept]
    for iso, cont, p in paths:
        doc.add("Shadow", Shape(p.translate(depth * 0.6, depth * 1.6), fill=shadow, evenodd=True))
    for k in range(steps, 0, -1):
        dy = depth * k / steps
        for i, (iso, cont, p) in enumerate(paths):
            base = cols[(sum(map(ord, iso))) % len(cols)] if multi else top
            doc.add("Sides", Shape(p.translate(0, dy), fill=shade(base, -0.28 - 0.1 * k / steps), evenodd=True))
    for i, (iso, cont, p) in enumerate(paths):
        f = cols[(sum(map(ord, iso))) % len(cols)] if multi else top
        doc.add("Top", Shape(p, fill=f, stroke=mix(f, "#FFFFFF", 0.4), width=min(W, H) * 0.0008, join="round", evenodd=True))
    return doc, _info("isometric", subject, ["isometric map", "3d map", "extruded map", "world map", "continents"],
                      ["three dimensional", "infographic", "global business", "geography", "modern", "perspective"],
                      cols[:2], bg)


STYLES = {
    "detailed": "Detailed world map (lakes, rivers)",
    "region": "Detailed regional maps",
    "states": "Country maps with states / provinces",
    "subway": "Subway / metro map (made up)",
    "citymap": "City street map with route (made up)",
    "isometric": "Isometric 3D map",
}
GENERATORS = {"detailed": detailed, "region": region, "states": states, "subway": subway, "citymap": citymap, "isometric": isometric}
