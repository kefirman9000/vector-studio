"""World maps made of dots and hexagons, connection arcs, globes and location pins.
Land shapes come from the embedded Natural Earth mask (public domain). Flat colors only."""
import math

from . import anim as _A

from .core import Doc, Shape, polygon, rect, circle, regular_polygon, smooth_open, smooth_closed, shade, mix, luminance, contrast
from .params import S, cells, count, var, blocked, get
from .tech import _dark_bg, _bright
from .worldmask import land
from .worldshapes import countries, CONTINENTS
from .core import Path, star, rounded_rect

STYLES = {
    "dotmap": "Dotted world map",
    "hexmap": "Hexagon world map",
    "connections": "Global connections",
    "globe": "Dotted globe",
    "pins": "World map with pins",
    "solid": "Solid world map",
    "political": "Colorful countries map",
    "outline": "Line art world map",
    "continent": "Continent close-up",
    "vintage": "Vintage nautical map",
    "flights": "Flight routes map",
    "bubbles": "Data bubbles map",
    "stripes": "Striped line world map",
}

LAT_TOP, LAT_BOT = 84, -58          # leave out Antarctica


def _info(style, subject, motifs, tags, colors, bg):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["world map", "global", "earth", "continents"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "adobe_category": 3, "ss_categories": ["Backgrounds/Textures", "Business/Finance"]}


def _frame(W, H):
    """Fit the map into the artboard (keeping copy space clear): returns (x0, y0, w, h)."""
    cs = get().copy_space
    ax0, ay0, ax1, ay1 = {"left": (0.42, 0, 1, 1), "right": (0, 0, 0.58, 1), "top": (0, 0.38, 1, 1),
                          "bottom": (0, 0, 1, 0.62)}.get(cs, (0, 0, 1, 1))
    ax0, ax1, ay0, ay1 = ax0 * W, ax1 * W, ay0 * H, ay1 * H
    aspect = 360 / (LAT_TOP - LAT_BOT)
    pad = 0.05 * min(W, H) * get().margin
    aw, ah = ax1 - ax0 - 2 * pad, ay1 - ay0 - 2 * pad
    w = min(aw, ah * aspect)
    h = w / aspect
    return ax0 + pad + (aw - w) / 2, ay0 + pad + (ah - h) / 2, w, h


def _proj(fr, lon, lat):
    x0, y0, w, h = fr
    return x0 + (lon + 180) / 360 * w, y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * h


def _land_cells(fr, step, hexes=False):
    x0, y0, w, h = fr
    out = []
    j = 0
    y = y0 + step / 2
    while y < y0 + h:
        x = x0 + step / 2 + (step / 2 if hexes and j % 2 else 0)
        while x < x0 + w:
            lon = (x - x0) / w * 360 - 180
            lat = LAT_TOP - (y - y0) / h * (LAT_TOP - LAT_BOT)
            if land(lon, lat):
                out.append((x, y, lon, lat))
            x += step
        y += step * (0.866 if hexes else 1)
        j += 1
    return out


def _colors(rng, pal, dark_p):
    bg = _dark_bg(pal) if rng.random() < dark_p else pal.bg
    c1, c2 = _bright(pal, bg, 2)
    return bg, c1, c2


def _dots(doc, rng, fr, c1, c2, step, shape="dot", hot=0.0, layer="Map"):
    pts = _land_cells(fr, step, hexes=shape == "hex")
    r = step * (0.36 if shape == "dot" else 0.5)
    for (x, y, lon, lat) in pts:
        col = c2 if rng.random() < hot else c1
        if shape == "hex":
            doc.add(layer, Shape(regular_polygon(x, y, r * 0.92, 6, rot=math.pi / 6), fill=col))
        elif shape == "square":
            doc.add(layer, Shape(rect(x - r, y - r, 2 * r, 2 * r), fill=col))
        else:
            doc.add(layer, Shape(circle(x, y, r), fill=col))
    return pts


def dotmap(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.55)
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    step = fr[2] / cells(rng.choice([110, 140, 180]), 50, 400)
    shape = rng.choice(["dot", "dot", "square"])
    tint = rng.random() < 0.5
    _dots(doc, rng, fr, c1, c2, step, shape, hot=0.06 if tint else 0.0)
    return doc, _info("dotmap", "Dotted World Map", ["dotted map", "world map", "dots", "halftone map", "globe"],
                      ["travel", "business", "international", "geography", "infographic", "network"], [c1, c2], bg)


def hexmap(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.5)
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    step = fr[2] / cells(rng.choice([90, 120, 150]), 40, 300)
    pts = _land_cells(fr, step, hexes=True)
    cols = [c for c in pal.colors if contrast(c, bg) > 1.5] or [c1, c2]
    mode = rng.choice(["mono", "gradient", "regions"])
    for (x, y, lon, lat) in pts:
        if mode == "mono":
            col = c1
        elif mode == "gradient":
            col = mix(c1, c2, (lon + 180) / 360)
        else:
            col = cols[int((lon + 180) / 60 + (lat > 15)) % len(cols)]
        doc.add("Map", Shape(regular_polygon(x, y, step * 0.5, 6, rot=math.pi / 6), fill=col))
    return doc, _info("hexmap", "Hexagon World Map", ["hexagon map", "pixel map", "world map", "hex grid", "mosaic"],
                      ["geography", "global business", "infographic", "technology", "modern", "international"], [c1, c2], bg)


def _arc(fr, a, b, lift):
    (x1, y1), (x2, y2) = a, b
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    d = math.hypot(x2 - x1, y2 - y1)
    return [(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t - math.sin(math.pi * t) * d * lift) for t in [i / 24 for i in range(25)]]


def connections(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.85)
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    step = fr[2] / cells(150, 60, 400)
    pts = _dots(doc, rng, fr, mix(c1, bg, 0.55), c1, step)
    hubs = [pts[rng.randrange(len(pts))][:2] for _ in range(count(rng.randint(10, 18), 3, 80))]
    lw = min(W, H) * 0.0022
    star = rng.random() < 0.5
    center = hubs[0]
    links = [(center, h) for h in hubs[1:]] if star else \
            [(hubs[i], hubs[j]) for i in range(len(hubs)) for j in range(i + 1, len(hubs)) if rng.random() < 0.18]
    for a, b in links:
        if math.dist(a, b) < step * 3:
            continue
        doc.add("Routes", Shape(smooth_open(_arc(fr, a, b, 0.22)), stroke=c2, width=lw, cap="round"))
    for (x, y) in hubs:
        doc.add("Hubs", Shape(circle(x, y, lw * 6), fill=mix(c2, bg, 0.6)))
        doc.add("Hubs", Shape(circle(x, y, lw * 3), fill=c2))
    return doc, _info("connections", "Global Network Connections Map",
                      ["global network", "connection lines", "flight routes", "world connections", "logistics"],
                      ["communication", "worldwide", "internet", "business", "shipping", "airline", "technology"], [c1, c2], bg)


def globe(rng, W, H, pal):
    """A dotted Earth: round, square or hexagon dots; plain, with orbits, with glowing connection arcs between
    places, or with a latitude/longitude wireframe; centered, or a half globe rising from the bottom edge."""
    bg, c1, c2 = _colors(rng, pal, 0.8)
    doc = Doc(W, H, bg)
    cs = get().copy_space
    cx, cy = {"left": (0.7 * W, 0.5 * H), "right": (0.3 * W, 0.5 * H), "center": (0.75 * W, 0.5 * H),
              "top": (0.5 * W, 0.66 * H), "bottom": (0.5 * W, 0.34 * H)}.get(cs, (0.5 * W, 0.5 * H))
    R = S(min(W, H) * rng.uniform(0.32, 0.4))
    rise = cs == "none" and rng.random() < 0.2
    if rise:                                  # a big half globe coming up from the bottom
        R = W * rng.uniform(0.42, 0.55)
        cx, cy = W / 2, H + R * rng.uniform(0.05, 0.35)
    lon0, lat0 = rng.uniform(-150, 150), rng.uniform(-10, 30) if not rise else rng.uniform(-30, 10)
    doc.add("Sphere", Shape(circle(cx, cy, R * 1.12), fill=mix(c1, bg, 0.92)))
    doc.add("Sphere", Shape(circle(cx, cy, R), fill=mix(c1, bg, 0.85)))
    dot = rng.choice(["dot", "dot", "square", "hex"])
    look = rng.choice(["orbits", "orbits", "arcs", "wire", "plain"])
    n = cells(rng.choice([70, 90, 120]), 40, 260)
    dr = 2 * R / n
    sl, cl = math.sin(math.radians(lat0)), math.cos(math.radians(lat0))
    def proj(lon, lat):
        """Orthographic: (x, y, visible)."""
        p, cp = math.sin(math.radians(lat)), math.cos(math.radians(lat))
        dl = math.radians(lon - lon0)
        cosc = sl * p + cl * cp * math.cos(dl)
        return cx + R * cp * math.sin(dl), cy - R * (cl * p - sl * cp * math.cos(dl)), cosc > 0
    if look == "wire":
        wl = min(W, H) * 0.0012
        for lat in range(-60, 81, 20):
            pts = [proj(lo, lat) for lo in range(-180, 181, 4)]
            seg = []
            for x, y, v in pts + [(0, 0, False)]:
                if v:
                    seg.append((x, y))
                elif len(seg) > 1:
                    doc.add("Wire", Shape(polygon(seg, closed=False), stroke=mix(c1, bg, 0.6), width=wl))
                    seg = []
                else:
                    seg = []
        for lon in range(-180, 180, 20):
            pts = [proj(lon, la) for la in range(-88, 89, 4)]
            seg = []
            for x, y, v in pts + [(0, 0, False)]:
                if v:
                    seg.append((x, y))
                elif len(seg) > 1:
                    doc.add("Wire", Shape(polygon(seg, closed=False), stroke=mix(c1, bg, 0.6), width=wl))
                    seg = []
                else:
                    seg = []
    land_pts = []
    for j in range(n):
        for i in range(n):
            x, y = (i + 0.5) / n * 2 - 1, (j + 0.5) / n * 2 - 1
            rho = math.hypot(x, y)
            if rho >= 0.995:
                continue
            px, py = cx + x * R, cy + y * R
            if py - dr > H or px + dr < 0 or px - dr > W:
                continue
            c = math.asin(rho)
            lat = math.degrees(math.asin(math.cos(c) * sl - (y * math.sin(c) * cl / rho if rho else 0)))
            lon = lon0 + math.degrees(math.atan2(x * math.sin(c), rho * math.cos(c) * cl + y * math.sin(c) * sl))
            lon = (lon + 180) % 360 - 180
            if land(lon, lat):
                shade_t = 0.25 + 0.75 * (1 - rho ** 2) ** 0.5     # dots shrink toward the rim
                r = dr * 0.4 * (0.5 + 0.5 * shade_t)
                col = mix(c1, c2, 1 - shade_t)
                if dot == "square":
                    doc.add("Land", Shape(rect(px - r * 0.9, py - r * 0.9, r * 1.8, r * 1.8), fill=col))
                elif dot == "hex":
                    doc.add("Land", Shape(polygon([(px + r * 1.05 * math.cos(k * math.pi / 3), py + r * 1.05 * math.sin(k * math.pi / 3)) for k in range(6)]), fill=col))
                else:
                    doc.add("Land", Shape(circle(px, py, r), fill=col))
                if rho < 0.8:
                    land_pts.append((px, py))
    lw = min(W, H) * 0.002
    if look == "orbits":
        for k in range(rng.randint(1, 3)):
            tilt = rng.uniform(-0.5, 0.5)
            rx, ry = R * (1.25 + 0.15 * k), R * rng.uniform(0.18, 0.35)
            pts = []
            for t in range(41):
                a = math.pi * 2 * t / 40
                px, py = rx * math.cos(a), ry * math.sin(a)
                pts.append((cx + px * math.cos(tilt) - py * math.sin(tilt), cy + px * math.sin(tilt) + py * math.cos(tilt)))
            doc.add("Orbits", Shape(smooth_open(pts), stroke=mix(c2, bg, 0.3), width=lw, cap="round"))
            px, py = pts[rng.randrange(40)]
            doc.add("Orbits", Shape(circle(px, py, lw * 5), fill=c2))
    elif look == "arcs" and len(land_pts) > 10:       # glowing links between places, bowed away from the centre
        hubs = rng.sample(land_pts, min(len(land_pts), rng.randint(6, 10)))
        acc = c2 if contrast(c2, bg) > 1.8 else c1
        for k in range(len(hubs) + 3):
            (x0, y0), (x1, y1) = rng.sample(hubs, 2)
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            dx, dy = mx - cx, my - cy
            d = math.hypot(dx, dy) or 1
            lift = math.hypot(x1 - x0, y1 - y0) * 0.35
            qx, qy = mx + dx / d * lift, my + dy / d * lift
            pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * qx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * qy + t * t * y1) for t in [q / 24 for q in range(25)]]
            doc.add("Arcs", Shape(polygon(pts, closed=False), stroke=mix(acc, bg, 0.6), width=lw * 2.4, cap="round"))
            doc.add("Arcs", Shape(polygon(pts, closed=False), stroke=acc, width=lw * 0.9, cap="round"))
        for x, y in hubs:
            doc.add("Arcs", Shape(circle(x, y, lw * 5), fill=mix(acc, bg, 0.6)))
            doc.add("Arcs", Shape(circle(x, y, lw * 2.6), fill=acc))
    motifs = ["globe", "planet earth", "dotted globe", "world"] + {"orbits": ["orbit"], "arcs": ["global network", "connections"],
                                                                     "wire": ["wireframe", "latitude and longitude"], "plain": []}[look]
    return doc, _info("globe", "Dotted Earth Globe", motifs,
                      ["global", "international", "technology", "communication", "science", "worldwide"], [c1, c2], bg)


def _pin(doc, x, y, s, col, hole):
    pts = [(x, y)]
    for t in range(21):
        a = math.pi * (0.8 + 1.4 * t / 20)
        pts.append((x + s * 0.5 * math.cos(a), y - s * 1.05 + s * 0.5 * math.sin(a)))
    doc.add("Pins", Shape(polygon(pts), fill=col))
    doc.add("Pins", Shape(circle(x, y - s * 1.05, s * 0.2), fill=hole))


def pins(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.35)
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    step = fr[2] / cells(130, 50, 400)
    pts = _dots(doc, rng, fr, mix(c1, bg, 0.45) if rng.random() < 0.5 else c1, c1, step)
    cols = [c for c in pal.colors if contrast(c, bg) > 1.8 and c != c1] or [c2]
    s = S(fr[2] * rng.uniform(0.025, 0.035))
    live = _A.t() is not None
    placed = []
    for _ in range(count(rng.randint(5, 10), 1, 50)):
        x, y = pts[rng.randrange(len(pts))][:2]
        col = rng.choice(cols)
        if live:
            placed.append((x, y, col))
            continue
        doc.add("Shadows", Shape(circle(x, y, s * 0.18), fill=mix(bg, "#000000", 0.25)))
        _pin(doc, x, y, s, col, bg)
    if live:                                           # videos: pins drop in one by one, flights arc between them, then all fade
        tt = _A.t()
        n = len(placed)
        vis = 1.0 if tt < 0.88 else max(0.0, 1 - (tt - 0.88) / 0.1)
        lw = s * 0.06
        for i in range(1, n):
            (xa, ya, _c), (xb, yb, cb) = placed[i - 1], placed[i]
            t0 = 0.08 + 0.62 * i / n
            f = min(1.0, max(0.0, (tt - t0) / 0.12))
            if f <= 0:
                continue
            mx, my = (xa + xb) / 2, (ya + yb) / 2 - math.hypot(xb - xa, yb - ya) * 0.28
            arc = [((1 - u) ** 2 * xa + 2 * (1 - u) * u * mx + u * u * xb, (1 - u) ** 2 * ya + 2 * (1 - u) * u * my + u * u * yb)
                   for u in [f * q / 24 for q in range(25)]]
            doc.add("Flights", Shape(polygon(arc, closed=False), stroke=mix(bg, c2, 0.85 * vis), width=lw, cap="round"))
            if f < 1:
                hx, hy = arc[-1]
                doc.add("Flights", Shape(circle(hx, hy, lw * 2.2), fill=mix(bg, mix(c2, "#FFFFFF", 0.4), vis)))
        for i, (x, y, col) in enumerate(placed):
            t0 = 0.04 + 0.62 * i / n
            a = (tt - t0) / 0.07
            if a <= 0:
                continue
            a = min(1.0, a)
            drop = (1 - a) ** 2 * s * 1.6 - math.sin(math.pi * min(1.0, a * 1.15)) * s * 0.08 * (1 - a)
            doc.add("Shadows", Shape(circle(x, y, s * 0.18 * a), fill=mix(bg, mix(bg, "#000000", 0.25), a * vis)))
            _pin(doc, x, y - drop, s, mix(bg, col, vis), bg)
    return doc, _info("pins", "World Map With Location Pins", ["location pins", "map markers", "world map", "destinations", "gps"],
                      ["travel", "navigation", "tourism", "delivery", "international", "business locations"], [c1, c2], bg)


# ------------------------------------------------------------------ outline-based maps
def _world_paths(fr, lat_top=LAT_TOP, lat_bot=LAT_BOT, lon0=-180, lon1=180, only=None):
    """One even-odd Path per country, projected into the frame."""
    x0, y0, w, h = fr
    sx, sy = w / (lon1 - lon0), h / (lat_top - lat_bot)
    out = []
    for iso, cont, name, rings in countries():
        if only and cont not in only:
            continue
        p = Path()
        for ring in rings:
            if all(not (lon0 - 5 <= lo <= lon1 + 5 and lat_bot - 5 <= la <= lat_top + 5) for lo, la in ring):
                continue
            p.M(x0 + (ring[0][0] - lon0) * sx, y0 + (lat_top - ring[0][1]) * sy)
            for lo, la in ring[1:]:
                p.L(x0 + (lo - lon0) * sx, y0 + (lat_top - la) * sy)
            p.Z()
        if p.cmds:
            out.append((iso, cont, p))
    return out


def _palette3(rng, pal, bg, k=1.4):
    return [c for c in pal.colors if contrast(c, bg) > k] or [shade(bg, -0.4), shade(bg, 0.4)]


def solid(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.4)
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    by_cont = rng.random() < 0.4
    cols = _palette3(rng, pal, bg)
    cmap = {c: cols[i % len(cols)] for i, c in enumerate(CONTINENTS)}
    for iso, cont, p in _world_paths(fr):
        doc.add("Land", Shape(p, fill=cmap.get(cont, c1) if by_cont else c1, evenodd=True))
    if rng.random() < 0.4:   # soft shadow copy behind
        sh = []
        for iso, cont, p in _world_paths((fr[0] + fr[2] * 0.006, fr[1] + fr[2] * 0.006, fr[2], fr[3])):
            sh.append(Shape(p, fill=mix(bg, "#000000", 0.18), evenodd=True))
        doc.layers.insert(0, ("Shadow", sh))
    return doc, _info("solid", "World Map Silhouette", ["world map", "continents", "map silhouette", "earth map", "atlas"],
                      ["geography", "travel", "business", "global", "flat map", "education"], [c1, c2], bg)


def political(rng, W, H, pal):
    bg = pal.bg if rng.random() < 0.7 else _dark_bg(pal)
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    cols = _palette3(rng, pal, bg, 1.2)
    border = bg if rng.random() < 0.6 else ("#FFFFFF" if luminance(bg) < 0.4 else shade(bg, -0.5))
    lw = fr[2] * 0.0009
    paths = _world_paths(fr)
    for k, (iso, cont, p) in enumerate(paths):
        col = cols[(sum(map(ord, iso)) + k) % len(cols)]
        doc.add("Countries", Shape(p, fill=col, stroke=border, width=lw, join="round", evenodd=True))
    return doc, _info("political", "Colorful Political World Map", ["political map", "countries", "world map", "borders", "colorful map"],
                      ["geography", "education", "school", "atlas", "nations", "international"], cols[:3], bg)


def outline(rng, W, H, pal):
    """A line art world map with country borders: unfilled, one soft fill, colored by continent or by country;
    with no grid, a line grid or dots where the lines cross; sometimes inside a frame with degree ticks."""
    bg, c1, c2 = _colors(rng, pal, 0.45)
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    lw = fr[2] * rng.uniform(0.0008, 0.0018)
    mode = rng.choice(["none", "soft", "soft", "continent", "country"])
    cols = _palette3(rng, pal, bg, 1.2)
    conts = {}
    for iso, cont, p in _world_paths(fr):
        if mode == "none":
            fill = None
        elif mode == "soft":
            fill = mix(c1, bg, 0.9)
        elif mode == "continent":
            if cont not in conts:
                conts[cont] = mix(cols[len(conts) % len(cols)], bg, 0.55)
            fill = conts[cont]
        else:
            fill = mix(rng.choice(cols), bg, rng.uniform(0.45, 0.8))
        doc.add("Lines", Shape(p, fill=fill, stroke=c1 if mode != "country" else mix(bg, "#FFFFFF", 0.6), width=lw, join="round", evenodd=True))
    grid = rng.choice(["none", "lines", "lines", "dots"])
    x0, y0, w, h = fr
    gc = mix(c2, bg, 0.6)
    if grid == "lines":
        for lon in range(-150, 181, 30):
            x = x0 + (lon + 180) / 360 * w
            doc.add("Grid", Shape(polygon([(x, y0), (x, y0 + h)], closed=False), stroke=gc, width=lw * 0.6, cap="butt"))
        for lat in range(-30, 81, 30):
            y = y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * h
            doc.add("Grid", Shape(polygon([(x0, y), (x0 + w, y)], closed=False), stroke=gc, width=lw * 0.6, cap="butt"))
        doc.layers.insert(0, doc.layers.pop())
    elif grid == "dots":
        for lon in range(-165, 181, 15):
            for lat in range(-45, 81, 15):
                doc.add("Grid", Shape(circle(x0 + (lon + 180) / 360 * w, y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * h, lw * 1.4), fill=gc))
        doc.layers.insert(0, doc.layers.pop())
    if rng.random() < 0.3:        # a frame with degree ticks, like an atlas page
        pad = min(W, H) * 0.02
        doc.add("Frame", Shape(rect(x0 - pad, y0 - pad, w + 2 * pad, h + 2 * pad), stroke=c1, width=lw * 1.6))
        for lon in range(-180, 181, 10):
            x = x0 + (lon + 180) / 360 * w
            t = pad * (0.6 if lon % 30 else 1.0)
            for yy, sg in ((y0 - pad, 1), (y0 + h + pad, -1)):
                doc.add("Frame", Shape(polygon([(x, yy), (x, yy + sg * t)], closed=False), stroke=c1, width=lw))
    motifs = ["outline map", "line art map", "world map", "country borders", "thin line"]
    if mode in ("continent", "country"):
        motifs.append("political map")
    return doc, _info("outline", "Line Art World Map", motifs, ["geography", "minimal", "atlas", "travel", "education", "contour"], [c1, c2], bg)


VIEWS = {   # continent: (lon0, lon1, lat_bot, lat_top)
    "Europe": (-25, 45, 34, 72), "Africa": (-20, 53, -36, 38), "North America": (-170, -50, 8, 75),
    "South America": (-83, -33, -56, 13), "Asia": (25, 150, -10, 60), "Oceania": (110, 180, -48, -5),
}


def continent(rng, W, H, pal):
    name = rng.choice(list(VIEWS))
    lon0, lon1, lat_bot, lat_top = VIEWS[name]
    bg = pal.bg if rng.random() < 0.6 else _dark_bg(pal)
    doc = Doc(W, H, bg)
    k = math.cos(math.radians((lat_top + lat_bot) / 2))
    aspect = (lon1 - lon0) * k / (lat_top - lat_bot)
    cs = get().copy_space
    ax0, ay0, ax1, ay1 = {"left": (0.45, 0, 1, 1), "right": (0, 0, 0.55, 1)}.get(cs, (0, 0, 1, 1))
    pad = min(W, H) * 0.06
    aw, ah = (ax1 - ax0) * W - 2 * pad, (ay1 - ay0) * H - 2 * pad
    w = min(aw, ah * aspect)
    h = w / aspect
    fr = (ax0 * W + pad + (aw - w) / 2, ay0 * H + pad + (ah - h) / 2, w, h)
    cols = _palette3(rng, pal, bg, 1.2)
    style = rng.choice(["political", "solid", "dots"])
    lw = w * 0.0012
    others = mix(cols[0], bg, 0.82)
    for iso, cont, p in _world_paths(fr, lat_top, lat_bot, lon0, lon1):
        if cont != name:
            doc.add("Neighbours", Shape(p, fill=others, evenodd=True))
        elif style == "political":
            doc.add("Countries", Shape(p, fill=cols[sum(map(ord, iso)) % len(cols)], stroke=bg, width=lw, evenodd=True))
        elif style == "solid":
            doc.add("Countries", Shape(p, fill=cols[0], stroke=mix(cols[0], bg, 0.5), width=lw, evenodd=True))
    if style == "dots":
        step = w / cells(70, 30, 200)
        y = fr[1] + step / 2
        while y < fr[1] + h:
            x = fr[0] + step / 2
            while x < fr[0] + w:
                lo = lon0 + (x - fr[0]) / w * (lon1 - lon0)
                la = lat_top - (y - fr[1]) / h * (lat_top - lat_bot)
                if land(lo, la):
                    doc.add("Dots", Shape(circle(x, y, step * 0.38), fill=cols[0]))
                x += step
            y += step
        doc.layers = [l for l in doc.layers if l[0] != "Neighbours"]
    if rng.random() < 0.5:   # a few pins
        pts = []
        for _ in range(400):
            lo, la = rng.uniform(lon0, lon1), rng.uniform(lat_bot, lat_top)
            if land(lo, la):
                pts.append((fr[0] + (lo - lon0) / (lon1 - lon0) * w, fr[1] + (lat_top - la) / (lat_top - lat_bot) * h))
            if len(pts) >= rng.randint(3, 6):
                break
        pin_col = max(pal.colors + ["#E5484D"], key=lambda c: contrast(c, cols[0]))
        for (x, y) in pts:
            _pin(doc, x, y, w * 0.035, pin_col, bg)
    return doc, _info("continent", f"{name} Map", [f"{name.lower()} map", "regional map", name.lower(), "countries", "map"],
                      ["geography", "travel", "tourism", "atlas", "region", "borders"], cols[:3], bg)


def _compass(doc, x, y, r, c1, c2, bg):
    doc.add("Compass", Shape(circle(x, y, r * 1.05), stroke=c1, width=r * 0.02))
    doc.add("Compass", Shape(circle(x, y, r * 0.92), stroke=c1, width=r * 0.01))
    for i in range(32):
        a = math.tau * i / 32
        L = r * (0.12 if i % 4 else 0.2)
        doc.add("Compass", Shape(polygon([(x + r * 0.92 * math.cos(a), y + r * 0.92 * math.sin(a)),
                                          (x + (r * 0.92 - L) * math.cos(a), y + (r * 0.92 - L) * math.sin(a))], closed=False),
                                 stroke=c1, width=r * 0.01, cap="butt"))
    for big, rot, col in ((0.5, math.pi / 4, mix(c1, bg, 0.4)), (0.85, 0, c1)):
        for i in range(4):
            a = rot + i * math.pi / 2 - math.pi / 2
            tip = (x + r * big * math.cos(a), y + r * big * math.sin(a))
            l = (x + r * 0.12 * math.cos(a - math.pi / 2), y + r * 0.12 * math.sin(a - math.pi / 2))
            rr = (x + r * 0.12 * math.cos(a + math.pi / 2), y + r * 0.12 * math.sin(a + math.pi / 2))
            doc.add("Compass", Shape(polygon([(x, y), l, tip]), fill=col))
            doc.add("Compass", Shape(polygon([(x, y), tip, rr]), fill=c2 if col == c1 else shade(col, -0.2)))
    doc.add("Compass", Shape(circle(x, y, r * 0.06), fill=c2))


def vintage(rng, W, H, pal):
    bg = rng.choice(["#F1E4C8", "#EADBB8", "#F4E9D2", "#E8D9B5"])
    ink = rng.choice(["#5B4630", "#4A3B2A", "#3E4A5B", "#6B4F3A"])
    land_col = mix(ink, bg, rng.uniform(0.55, 0.7))
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    x0, y0, w, h = fr
    lw = w * 0.0008
    for lon in range(-180, 181, 15):
        x = x0 + (lon + 180) / 360 * w
        doc.add("Grid", Shape(polygon([(x, y0), (x, y0 + h)], closed=False), stroke=mix(ink, bg, 0.75), width=lw, cap="butt"))
    for lat in range(-45, 85, 15):
        y = y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * h
        doc.add("Grid", Shape(polygon([(x0, y), (x0 + w, y)], closed=False), stroke=mix(ink, bg, 0.75), width=lw, cap="butt"))
    cx, cy = x0 + w * rng.uniform(0.3, 0.5), y0 + h * rng.uniform(0.55, 0.8)
    for i in range(16):   # rhumb lines from the compass
        a = math.tau * i / 16
        dx, dy = math.cos(a), math.sin(a)
        ts = [t for t in ((x0 - cx) / dx if dx < -1e-9 else None, (x0 + w - cx) / dx if dx > 1e-9 else None,
                          (y0 - cy) / dy if dy < -1e-9 else None, (y0 + h - cy) / dy if dy > 1e-9 else None) if t is not None]
        L = min(ts)
        doc.add("Rhumb", Shape(polygon([(cx, cy), (cx + dx * L, cy + dy * L)], closed=False),
                               stroke=mix(ink, bg, 0.82), width=lw * 0.8, cap="butt"))
    for iso, cont, p in _world_paths(fr):
        doc.add("Land", Shape(p, fill=land_col, stroke=ink, width=lw * 1.2, join="round", evenodd=True))
    _compass(doc, cx, cy, w * 0.07, ink, mix(ink, "#B23A2E", 0.5), bg)
    doc.add("Frame", Shape(rect(x0 - w * 0.01, y0 - w * 0.01, w * 1.02, h + w * 0.02), stroke=ink, width=lw * 3))
    doc.add("Frame", Shape(rect(x0 - w * 0.016, y0 - w * 0.016, w * 1.032, h + w * 0.032), stroke=ink, width=lw))
    return doc, _info("vintage", "Vintage Nautical World Map", ["vintage map", "old map", "nautical chart", "compass rose", "antique map"],
                      ["retro", "explorer", "sailing", "history", "parchment", "adventure", "cartography"], [ink, land_col], bg)


def _plane(doc, x, y, s, a, col):
    ca, sa = math.cos(a), math.sin(a)
    pts = [(1, 0), (0.2, 0.12), (-0.1, 0.9), (-0.3, 0.9), (-0.15, 0.12), (-0.7, 0.1), (-0.85, 0.4), (-1, 0.4), (-0.9, 0),
           (-1, -0.4), (-0.85, -0.4), (-0.7, -0.1), (-0.15, -0.12), (-0.3, -0.9), (-0.1, -0.9), (0.2, -0.12)]
    doc.add("Planes", Shape(smooth_closed([(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts], tension=0.25),
                            fill=col))


def flights(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.5)
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    if rng.random() < 0.5:
        for iso, cont, p in _world_paths(fr):
            doc.add("Land", Shape(p, fill=mix(c1, bg, 0.7), evenodd=True))
    else:
        _dots(doc, rng, fr, mix(c1, bg, 0.55), c1, fr[2] / cells(140, 60, 400))
    lw = fr[2] * 0.0016
    hubs = []
    for _ in range(2000):
        lo, la = rng.uniform(-130, 150), rng.uniform(-40, 65)
        if land(lo, la):
            hubs.append(_proj(fr, lo, la))
        if len(hubs) >= count(rng.randint(5, 9), 2, 40):
            break
    for i in range(len(hubs) - 1):
        a, b = hubs[i], hubs[i + 1]
        pts = _arc(fr, a, b, 0.25)
        # dashed: every other short segment
        for k in range(0, len(pts) - 1, 2):
            doc.add("Routes", Shape(polygon([pts[k], pts[k + 1]], closed=False), stroke=c2, width=lw, cap="round"))
        m = pts[len(pts) // 2]
        n = pts[len(pts) // 2 + 1]
        _plane(doc, m[0], m[1], fr[2] * 0.014, math.atan2(n[1] - m[1], n[0] - m[0]), c2)
    for (x, y) in hubs:
        doc.add("Hubs", Shape(circle(x, y, lw * 4), fill=bg, stroke=c2, width=lw * 1.5))
    return doc, _info("flights", "Airplane Flight Routes Map", ["flight routes", "airplane", "travel map", "dashed route", "journey"],
                      ["travel", "tourism", "airline", "vacation", "trip", "aviation", "world tour"], [c1, c2], bg)


def bubbles(rng, W, H, pal):
    bg = pal.bg if rng.random() < 0.7 else _dark_bg(pal)
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    base = mix(_palette3(rng, pal, bg)[0], bg, 0.75)
    for iso, cont, p in _world_paths(fr):
        doc.add("Land", Shape(p, fill=base, stroke=bg, width=fr[2] * 0.0008, evenodd=True))
    cols = _palette3(rng, pal, bg, 1.6)
    for _ in range(count(rng.randint(10, 18), 2, 80)):
        for _try in range(200):
            lo, la = rng.uniform(-150, 160), rng.uniform(-45, 70)
            if land(lo, la):
                break
        x, y = _proj(fr, lo, la)
        r = fr[2] * rng.choice([0.012, 0.018, 0.025, 0.035, 0.05])
        col = rng.choice(cols)
        doc.add("Bubbles", Shape(circle(x, y, r), fill=mix(col, bg, 0.35)))
        doc.add("Bubbles", Shape(circle(x, y, r), stroke=col, width=fr[2] * 0.0012))
        doc.add("Bubbles", Shape(circle(x, y, max(r * 0.15, fr[2] * 0.003)), fill=col))
    return doc, _info("bubbles", "World Map Data Infographic", ["data map", "infographic map", "bubble chart", "statistics", "world map"],
                      ["business", "report", "analytics", "global data", "presentation", "demographics"], cols[:3], bg)


def stripes(rng, W, H, pal):
    bg, c1, c2 = _colors(rng, pal, 0.5)
    doc = Doc(W, H, bg)
    fr = _frame(W, H)
    x0, y0, w, h = fr
    n = cells(rng.choice([60, 80, 110]), 30, 260)
    step = h / n
    lw = step * rng.uniform(0.45, 0.7)
    grad = rng.random() < 0.5
    res = w / 720
    for j in range(n):
        y = y0 + (j + 0.5) * step
        la = LAT_TOP - (j + 0.5) / n * (LAT_TOP - LAT_BOT)
        run = None
        xs = [x0 + i * res for i in range(int(w / res) + 1)]
        for x in xs + [None]:
            on = x is not None and land((x - x0) / w * 360 - 180, la)
            if on and run is None:
                run = x
            elif not on and run is not None:
                end = x if x is not None else x0 + w
                col = mix(c1, c2, j / n) if grad else c1
                doc.add("Lines", Shape(polygon([(run, y), (end, y)], closed=False), stroke=col, width=lw, cap="round"))
                run = None
    return doc, _info("stripes", "Striped Line World Map", ["striped map", "line map", "world map", "horizontal lines", "modern map"],
                      ["geography", "technology", "business", "minimal", "global", "design"], [c1, c2], bg)


from . import mapsx as _mx                       # noqa: E402  detailed, regional, state, transit and city maps
STYLES.update(_mx.STYLES)
from . import maploc as _ml                      # noqa: E402  local maps of a searched place
STYLES.update(_ml.STYLES)

GENERATORS = {"dotmap": dotmap, "hexmap": hexmap, "connections": connections, "globe": globe, "pins": pins,
              "solid": solid, "political": political, "outline": outline, "continent": continent, "vintage": vintage,
              "flights": flights, "bubbles": bubbles, "stripes": stripes}
GENERATORS.update(_mx.GENERATORS)
GENERATORS.update(_ml.GENERATORS)

from . import maps5 as _m5      # noqa: E402  mosaic world maps
STYLES.update(_m5.STYLES)
GENERATORS.update(_m5.GENERATORS)

from . import realmap as _rm    # noqa: E402  real region maps (country or state, real cities, rivers)
STYLES.update(_rm.STYLES)
GENERATORS.update(_rm.GENERATORS)
