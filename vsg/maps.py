"""World maps made of dots and hexagons, connection arcs, globes and location pins.
Land shapes come from the embedded Natural Earth mask (public domain). Flat colors only."""
import math

from .core import Doc, Shape, polygon, rect, circle, regular_polygon, smooth_open, shade, mix, luminance, contrast
from .params import S, cells, count, var, blocked, get
from .tech import _dark_bg, _bright
from .worldmask import land

STYLES = {
    "dotmap": "Dotted world map",
    "hexmap": "Hexagon world map",
    "connections": "Global connections",
    "globe": "Dotted globe",
    "pins": "World map with pins",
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
    bg, c1, c2 = _colors(rng, pal, 0.8)
    doc = Doc(W, H, bg)
    cs = get().copy_space
    cx, cy = {"left": (0.7 * W, 0.5 * H), "right": (0.3 * W, 0.5 * H), "center": (0.75 * W, 0.5 * H),
              "top": (0.5 * W, 0.66 * H), "bottom": (0.5 * W, 0.34 * H)}.get(cs, (0.5 * W, 0.5 * H))
    R = S(min(W, H) * rng.uniform(0.32, 0.4))
    lon0, lat0 = rng.uniform(-150, 150), rng.uniform(-10, 30)
    doc.add("Sphere", Shape(circle(cx, cy, R * 1.12), fill=mix(c1, bg, 0.92)))
    doc.add("Sphere", Shape(circle(cx, cy, R), fill=mix(c1, bg, 0.85)))
    n = cells(rng.choice([90, 120]), 40, 260)
    dr = 2 * R / n
    sl, cl = math.sin(math.radians(lat0)), math.cos(math.radians(lat0))
    for j in range(n):
        for i in range(n):
            x, y = (i + 0.5) / n * 2 - 1, (j + 0.5) / n * 2 - 1
            rho = math.hypot(x, y)
            if rho >= 0.995:
                continue
            c = math.asin(rho)
            lat = math.degrees(math.asin(math.cos(c) * sl - (y * math.sin(c) * cl / rho if rho else 0)))
            lon = lon0 + math.degrees(math.atan2(x * math.sin(c), rho * math.cos(c) * cl + y * math.sin(c) * sl))
            lon = (lon + 180) % 360 - 180
            if land(lon, lat):
                shade_t = 0.25 + 0.75 * (1 - rho ** 2) ** 0.5     # dots shrink toward the rim
                doc.add("Land", Shape(circle(cx + x * R, cy + y * R, dr * 0.4 * (0.5 + 0.5 * shade_t)), fill=mix(c1, c2, 1 - shade_t)))
    lw = min(W, H) * 0.002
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
    return doc, _info("globe", "Dotted Earth Globe", ["globe", "planet earth", "dotted globe", "orbit", "world"],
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
    for _ in range(count(rng.randint(5, 10), 1, 50)):
        x, y = pts[rng.randrange(len(pts))][:2]
        doc.add("Shadows", Shape(circle(x, y, s * 0.18), fill=mix(bg, "#000000", 0.25)))
        _pin(doc, x, y, s, rng.choice(cols), bg)
    return doc, _info("pins", "World Map With Location Pins", ["location pins", "map markers", "world map", "destinations", "gps"],
                      ["travel", "navigation", "tourism", "delivery", "international", "business locations"], [c1, c2], bg)


GENERATORS = {"dotmap": dotmap, "hexmap": hexmap, "connections": connections, "globe": globe, "pins": pins}
