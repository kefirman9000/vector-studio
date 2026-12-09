"""Local maps around a searched place (city, strait, sea, state, island ...), flat or 3D,
with a marker, an optional name label, a scale bar and a small locator globe.
Data: Natural Earth 1:10m / 1:110m (public domain).
"""
import math

import pyclipper

from .core import Doc, Shape, Path, polygon, rect, circle, rounded_rect, shade, mix, contrast, luminance, extrude
from .params import get
from . import geo10
from . import lettering as L

ALIASES = {"usa": "United States of America", "us": "United States of America", "america": "United States of America",
           "uk": "United Kingdom", "britain": "United Kingdom", "great britain": "United Kingdom", "uae": "United Arab Emirates",
           "drc": "Dem. Rep. Congo", "nyc": "New York", "la": "Los Angeles", "sf": "San Francisco", "dc": "Washington, D.C.",
           "washington dc": "Washington, D.C.", "holland": "Netherlands", "south korea": "Korea", "russia": "Russia"}

# picked at random when no place is set: well-known, frequently searched locations
FAMOUS = ["Strait of Hormuz", "Suez Canal", "Panama Canal", "Strait of Gibraltar", "Bosporus", "Taiwan Strait",
          "Strait of Malacca", "Persian Gulf", "Red Sea", "Black Sea", "South China Sea", "Gaza Strip", "Crimea",
          "Korean Peninsula", "English Channel", "Bab el Mandeb", "Hawaii", "Great Barrier Reef", "Sinai Peninsula",
          "New York", "London", "Paris", "Tokyo", "Dubai", "Singapore", "Hong Kong", "Istanbul", "Cairo", "Sydney",
          "Rio de Janeiro", "Los Angeles", "San Francisco", "Chicago", "Toronto", "Mexico City", "Mumbai", "Rome",
          "Barcelona", "Berlin", "Florida", "California", "Texas", "Bavaria", "Iceland", "Japan", "Italy", "Ukraine",
          "Israel", "Iran", "Venezuela", "Greenland", "Cuba", "Lake Tahoe", "Great Lakes", "Grand Canyon", "Bering Strait"]

WATER_KINDS = {"strait", "sea", "gulf", "bay", "channel", "canal", "sound", "inlet", "lagoon", "fjord", "ocean", "reef", "lake", "river", "generic"}


def search(text, limit=25):
    q = " ".join(text.lower().split())
    out = geo10.search(ALIASES.get(q, text), limit)
    if q in ALIASES:
        out += [p for p in geo10.search(text, limit) if p not in out]
    return out[:limit]


def resolve(text, rng=None):
    if text:
        p = geo10.find(text)
        if p is None and text.lower().strip() in ALIASES:
            p = geo10.find(ALIASES[text.lower().strip()])
        if p:
            return p
    name = rng.choice(FAMOUS) if rng else FAMOUS[0]
    return geo10.find(name)


THEMES = {
    "atlas": {"sea": "#CFE6F2", "land": "#F3EFE6", "other": "#E9E4D8", "border": "#B9B2A3", "hi": "#E07A5F", "ink": "#2B2D42",
              "river": "#8FC1DE", "state": "#D6CFC0"},
    "news": {"sea": "#E3EBF0", "land": "#D9D9D9", "other": "#CFCFCF", "border": "#FFFFFF", "hi": "#D7263D", "ink": "#1E1E1E",
             "river": "#B9CEDC", "state": "#C4C4C4"},
    "dark": {"sea": "#0E1A2B", "land": "#2A3547", "other": "#232D3D", "border": "#3F4C63", "hi": "#FF5370", "ink": "#F2F2F2",
             "river": "#1E3A5C", "state": "#35425A"},
    "mint": {"sea": "#D8F0EA", "land": "#FFFFFF", "other": "#F4F7F6", "border": "#A9C9C0", "hi": "#2A9D8F", "ink": "#264653",
             "river": "#A8DCD1", "state": "#E2ECE9"},
    "sand": {"sea": "#BFD7EA", "land": "#F6E7C8", "other": "#EEDDB8", "border": "#C9AE7D", "hi": "#B5452B", "ink": "#3D2C1E",
             "river": "#9EC3DE", "state": "#E3CC9E"},
}


def _theme(rng, pal):
    name = rng.choice(list(THEMES) + ["palette"])
    if name != "palette":
        return name, dict(THEMES[name])
    bg = pal.bg
    acc = max(pal.colors, key=lambda c: contrast(c, "#F4F1EA"))
    return "palette", {"sea": mix(bg, "#9CCBEA", 0.35), "land": "#FAF8F4", "other": "#EFECE5", "border": "#BDB6A8", "hi": acc,
                       "ink": "#2B2D42", "river": mix(bg, "#7FB5DA", 0.5), "state": "#DDD7CB"}


class View:
    """Local equirectangular (cos-latitude) projection in km around a centre, mapped to the artboard."""

    def __init__(self, lon0, lat0, radius_km, W, H, zoom=1.0):
        self.lon0, self.lat0 = lon0, lat0
        self.k = math.cos(math.radians(lat0))
        hw = max(radius_km * 1.25, radius_km * 1.1 * W / H) / zoom
        hh = hw * H / W
        self.hw, self.hh = hw, hh
        self.s = W / (2 * hw)
        self.W, self.H = W, H
        self.dlon = hw / (111.32 * max(self.k, 0.15))
        self.dlat = hh / 110.57

    def __call__(self, lon, lat):
        d = lon - self.lon0
        if d > 180:
            d -= 360
        elif d < -180:
            d += 360
        x = d * 111.32 * self.k
        y = (lat - self.lat0) * 110.57
        return self.W / 2 + x * self.s, self.H / 2 - y * self.s

    def ring(self, pts):
        """Project a ring or line without letting it jump across the world: each point is unwrapped next to the
        one before it, so a coastline that runs past the far side of the globe stays in one piece (off the map)."""
        out, prev = [], None
        for lon, lat in pts:
            d = lon - self.lon0
            if prev is None:
                if d > 180:
                    d -= 360
                elif d < -180:
                    d += 360
            else:
                while d - prev > 180:
                    d -= 360
                while d - prev < -180:
                    d += 360
            prev = d
            out.append((self.W / 2 + d * 111.32 * self.k * self.s, self.H / 2 - (lat - self.lat0) * 110.57 * self.s))
        return out

    def bbox(self, m=0.3):
        return (self.lon0 - self.dlon * (1 + m), self.lat0 - self.dlat * (1 + m), self.lon0 + self.dlon * (1 + m), self.lat0 + self.dlat * (1 + m))


def _hit(b, v):
    return not (b[2] < v[0] or b[0] > v[2] or b[3] < v[1] or b[1] > v[3])


SC = 64.0


def _clip_rings(view, rings, W, H, m=0.06):
    """Project rings and clip them to the artboard (plus a margin) so files stay small."""
    box = [(-W * m, -H * m), (W * (1 + m), -H * m), (W * (1 + m), H * (1 + m)), (-W * m, H * (1 + m))]
    out = []
    for r in rings:
        lons = [lo for lo, la in r]
        if max(lons) - min(lons) > 180:      # crosses the date line
            continue
        pts = view.ring(r) if hasattr(view, "ring") else [view(lo, la) for lo, la in r]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if max(xs) < -W * m or min(xs) > W * (1 + m) or max(ys) < -H * m or min(ys) > H * (1 + m):
            continue
        if min(xs) >= -W * m and max(xs) <= W * (1 + m) and min(ys) >= -H * m and max(ys) <= H * (1 + m):
            out.append(pts)
            continue
        pc = pyclipper.Pyclipper()
        try:
            pc.AddPath([(int(x * SC), int(y * SC)) for x, y in pts], pyclipper.PT_SUBJECT, True)
        except pyclipper.ClipperException:
            continue
        pc.AddPath([(int(x * SC), int(y * SC)) for x, y in box], pyclipper.PT_CLIP, True)
        for poly in pc.Execute(pyclipper.CT_INTERSECTION, pyclipper.PFT_EVENODD, pyclipper.PFT_EVENODD):
            out.append([(x / SC, y / SC) for x, y in poly])
    return out


def _clip_lines(view, lines, W, H, m=0.05):
    out = []
    for ln in lines:
        pts = view.ring(ln) if hasattr(view, "ring") else [view(lo, la) for lo, la in ln]
        if all(not (-W * 0.1 <= x <= W * 1.1 and -H * 0.1 <= y <= H * 1.1) for x, y in pts):
            continue
        pc = pyclipper.Pyclipper()
        try:
            pc.AddPath([(int(x * SC), int(y * SC)) for x, y in pts], pyclipper.PT_SUBJECT, False)
        except pyclipper.ClipperException:      # degenerate line (all points the same)
            continue
        pc.AddPath([(int(-W * m * SC), int(-H * m * SC)), (int(W * (1 + m) * SC), int(-H * m * SC)),
                    (int(W * (1 + m) * SC), int(H * (1 + m) * SC)), (int(-W * m * SC), int(H * (1 + m) * SC))], pyclipper.PT_CLIP, True)
        tree = pc.Execute2(pyclipper.CT_INTERSECTION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
        for path in pyclipper.OpenPathsFromPolyTree(tree):
            if len(path) >= 2:
                out.append([(x / SC, y / SC) for x, y in path])
    return out


def _land_clip(land_layer, inset):
    """(all land, land pulled in from the coast by `inset`) as clipper integer polygons."""
    pc = pyclipper.Pyclipper()
    for polys, _, _ in land_layer:
        for pts in polys:
            if len(pts) > 2:
                try:
                    pc.AddPath([(int(x * SC), int(y * SC)) for x, y in pts], pyclipper.PT_SUBJECT, True)
                except pyclipper.ClipperException:
                    pass
    try:
        land = pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_EVENODD, pyclipper.PFT_EVENODD)
    except pyclipper.ClipperException:
        land = []
    co = pyclipper.PyclipperOffset()
    co.AddPaths(land, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
    return land, (co.Execute(-inset * SC) if land else [])


def _intersect(polys, clip):
    if not clip:
        return []
    pc = pyclipper.Pyclipper()
    try:
        for pts in polys:
            if len(pts) > 2:
                pc.AddPath([(int(x * SC), int(y * SC)) for x, y in pts], pyclipper.PT_SUBJECT, True)
        pc.AddPaths(clip, pyclipper.PT_CLIP, True)
        out = pc.Execute(pyclipper.CT_INTERSECTION, pyclipper.PFT_EVENODD, pyclipper.PFT_NONZERO)
    except pyclipper.ClipperException:
        return []
    return [[(x / SC, y / SC) for x, y in q] for q in out]


def _inland(polys, inner):
    """The outlines of `polys` kept only where they run over land (away from the coast)."""
    if not inner:
        return []
    pc = pyclipper.Pyclipper()
    n = 0
    for pts in polys:
        if len(pts) > 2:
            ring = [(int(x * SC), int(y * SC)) for x, y in pts]
            try:
                pc.AddPath(ring + [ring[0]], pyclipper.PT_SUBJECT, False); n += 1
            except pyclipper.ClipperException:
                pass
    if not n:
        return []
    try:
        pc.AddPaths(inner, pyclipper.PT_CLIP, True)
        tree = pc.Execute2(pyclipper.CT_INTERSECTION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
    except pyclipper.ClipperException:
        return []
    return [[(x / SC, y / SC) for x, y in q] for q in pyclipper.OpenPathsFromPolyTree(tree) if len(q) > 1]


def _path(polys, closed=True):
    p = Path()
    for pts in polys:
        if len(pts) < 2:
            continue
        p.M(*pts[0])
        for q in pts[1:]:
            p.L(*q)
        if closed:
            p.Z()
    return p


def _pin(doc, layer, x, y, s, col, hole="#FFFFFF"):
    pts = [(x, y)]
    for t in range(25):
        a = math.pi * (0.78 + 1.44 * t / 24)
        pts.append((x + s * 0.5 * math.cos(a), y - s * 1.05 + s * 0.5 * math.sin(a)))
    doc.add(layer, Shape(polygon(pts), fill=col, stroke="#FFFFFF", width=s * 0.06, join="round"))
    doc.add(layer, Shape(circle(x, y - s * 1.05, s * 0.19), fill=hole))


def _nice(v):
    e = 10 ** math.floor(math.log10(v))
    for m in (1, 2, 5, 10):
        if m * e >= v:
            return m * e
    return 10 * e


def _scalebar(doc, view, x, y, ink, bg):
    km = _nice(view.hw * 0.35)
    if km > view.hw * 0.6:
        km = km / 2
    w = km * view.s
    h = view.H * 0.006
    doc.add("Scale", Shape(rect(x, y, w / 2, h), fill=ink))
    doc.add("Scale", Shape(rect(x + w / 2, y, w / 2, h), fill=bg, stroke=ink, width=h * 0.25))
    lab = f"{int(km)} KM" if km >= 1 else f"{int(km * 1000)} M"
    for sh in L.text(lab, x + w / 2, y + h * 4.2, h * 3.2, None, ink, 1.1)[0]:
        doc.add("Scale", sh)


def _globe(doc, cx, cy, R, lon0, lat0, th):
    from .worldshapes import countries as c110
    doc.add("Locator", Shape(circle(cx, cy, R * 1.06), fill="#FFFFFF" if luminance(th["sea"]) > 0.3 else shade(th["sea"], 0.2)))
    doc.add("Locator", Shape(circle(cx, cy, R), fill=th["sea"]))
    sl, cl = math.sin(math.radians(lat0)), math.cos(math.radians(lat0))
    for c in c110():
        for ring in c[3]:
            pts, vis = [], False
            for lo, la in ring:
                dl = math.radians(lo - lon0)
                p, cp = math.sin(math.radians(la)), math.cos(math.radians(la))
                cosc = sl * p + cl * cp * math.cos(dl)
                x = cp * math.sin(dl)
                y = cl * p - sl * cp * math.cos(dl)
                if cosc < 0:            # behind the globe: pin to the rim
                    n = math.hypot(x, y) or 1
                    x, y = x / n, y / n
                else:
                    vis = True
                pts.append((cx + x * R, cy - y * R))
            if vis and len(pts) > 2:
                doc.add("Locator", Shape(polygon(pts), fill=th["land"]))
    doc.add("Locator", Shape(circle(cx, cy, R * 0.07), fill=th["hi"], stroke="#FFFFFF", width=R * 0.025))
    doc.add("Locator", Shape(circle(cx, cy, R), stroke=th["border"], width=R * 0.02))


def _label(doc, text, x, y, h, th, W):
    t = "".join(ch for ch in text.upper() if ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .-")
    shapes, w, hh = L.text(t, x, y, h, W * 0.5, th["ink"], 1.3)
    pad = h * 0.55
    plate = "#FFFFFF" if luminance(th["ink"]) < 0.5 else "#141B26"
    doc.add("Label", Shape(rounded_rect(x - w / 2 - pad, y - h / 2 - pad, w + 2 * pad, h + 2 * pad, h * 0.4), fill=plate,
                           stroke=th["hi"], width=h * 0.08))
    for sh in shapes:
        doc.add("Label", sh)


def build(rng, W, H, pal, three_d=False):
    place = resolve(get().place, rng)
    name, kind, country, lon0, lat0, rad, rank = place
    tname, th = _theme(rng, pal)
    zoom = rng.uniform(0.85, 1.15)
    if kind in WATER_KINDS:
        rad = max(rad, 60)
    view = View(lon0, lat0, rad, W, H, zoom)
    vb = view.bbox()
    doc = Doc(W, H, th["sea"])
    lw = min(W, H) * 0.0012
    cm = 0.0 if three_d else 0.06        # 3D: clip exactly at the tile edge
    hi_country = (kind == "country")
    hi_state = (kind == "state")
    land_layer = []
    for iso, cname, rings, b in geo10.countries():
        if not _hit(b, vb):
            continue
        polys = _clip_rings(view, rings, W, H, cm)
        if not polys:
            continue
        is_hi = hi_country and (cname == name or cname == country)
        land_layer.append((polys, is_hi, cname))
    for polys, is_hi, cname in land_layer:
        doc.add("HiLand" if is_hi else "Land", Shape(_path(polys), fill=th["hi"] if is_hi else th["land"], stroke=th["border"], width=lw, join="round", evenodd=True))
    target_state = None
    if hi_state:     # the state that contains the searched point (names can differ: Bavaria / Bayern)
        for ciso, sname, rings, b in geo10.states():
            if b[0] <= lon0 <= b[2] and b[1] <= lat0 <= b[3]:
                if sname == name or any(pyclipper.PointInPolygon((int(lon0 * 1000), int(lat0 * 1000)),
                                                                   [(int(x * 1000), int(y * 1000)) for x, y in r]) for r in rings):
                    target_state = sname if sname == name else (target_state or sname)
                    if sname == name:
                        break
    land_clip = None
    if True:
        if view.hw < 1600:
            for ciso, sname, rings, b in geo10.states():
                if _hit(b, vb):
                    polys = _clip_rings(view, rings, W, H, cm)
                    if polys:
                        hs = hi_state and sname == target_state
                        if three_d and not hs:
                            continue
                        if land_clip is None:
                            land_clip = _land_clip(land_layer, lw * 2.5)
                        if hs:       # the province data is coarser than the coastline: keep its fill on land
                            polys = _intersect(polys, land_clip[0]) or polys
                            doc.add("Highlight", Shape(_path(polys), fill=mix(th["hi"], th["land"], 0.2), stroke=shade(th["hi"], -0.2),
                                                       width=lw * 0.7, join="round", evenodd=True))
                        else:        # inland borders only: no doubled coastlines, no lines across the sea
                            lines = _inland(polys, land_clip[1])
                            if lines:
                                doc.add("States", Shape(_path(lines, closed=False), stroke=th["state"], width=lw * 0.7, join="round", cap="round"))
        for lname, rings, b in geo10.lakes():
            if _hit(b, vb):
                polys = _clip_rings(view, rings, W, H, cm)
                if polys:
                    doc.add("Water", Shape(_path(polys), fill=th["sea"], evenodd=True))
        max_rank = 4 if view.hw > 1500 else 6 if view.hw > 600 else 9
        for rname, srank, lines, b in geo10.rivers():
            if int(float(srank)) <= max_rank and _hit(b, vb):
                for ln in _clip_lines(view, lines, W, H, cm):
                    doc.add("Rivers", Shape(polygon(ln, closed=False), stroke=th["river"], width=lw * (2.2 if int(float(srank)) <= 3 else 1.4), join="round", cap="round"))
    order = ["Land", "States", "Water", "Rivers", "HiLand", "Highlight"]
    doc.layers.sort(key=lambda l: order.index(l[0]) if l[0] in order else 99)
    if three_d:
        doc, (mx, my), tf, tilt = _to_3d(doc, rng, W, H, th)
    else:
        mx, my, tf, tilt = W / 2, H / 2, None, 1.0
    s = min(W, H) * 0.06
    water = kind in WATER_KINDS
    if water or kind in ("desert", "range", "range/mtn", "region", "peninsula", "islands", "island group", "territory", "basin", "plateau", "plain"):
        rr = min(max(rad * view.s * 0.35, min(W, H) * 0.06), min(W, H) * 0.18)
        ring = circle(W / 2, H / 2, rr)
        if tf:
            ring = ring.map(tf)
        doc.add("Marker", Shape(ring, stroke=th["hi"], width=lw * 3.2))
        doc.add("Marker", Shape(circle(mx, my, s * 0.12), fill=th["hi"], stroke="#FFFFFF", width=s * 0.03))
    elif not (hi_country or hi_state):
        for k in (2.2, 1.6):
            g = circle(W / 2, H / 2, s * 0.12 * k)
            doc.add("Marker", Shape(g.map(tf) if tf else g, fill=mix(th["hi"], th["land"], 0.75 if k > 2 else 0.55)))
        _pin(doc, "Marker", mx, my, s, th["hi"])
    labelled = rng.random() < 0.7
    if labelled:
        ly = my - s * 1.75 if not (hi_country or hi_state or water) else my - (s * 0.9 if three_d else 0)
        if ly < H * 0.08:
            ly = my + s * 0.9
        _label(doc, name, mx, ly, min(W, H) * 0.028, th, W)
    if not three_d:
        _scalebar(doc, view, W * 0.05, H * 0.92, th["ink"], th["land"])
        if rng.random() < 0.75 and view.hw < 3000:
            R = min(W, H) * 0.11
            corner = rng.choice([(W - R * 1.35, R * 1.35), (W - R * 1.35, H - R * 1.35)])
            _globe(doc, corner[0], corner[1], R, lon0, lat0, th)
    order = (["Shadow", "Sides", "Tile", "Land", "States", "Water", "Rivers", "HiSides", "HiLand", "Highlight"] if three_d else
             ["Land", "HiLand", "States", "Highlight", "Water", "Rivers"]) + ["Marker", "Label", "Scale", "Locator"]
    doc.layers.sort(key=lambda l: order.index(l[0]) if l[0] in order else 99)
    what = {"city": "City", "country": "Country", "state": "Region"}.get(kind, kind.title())
    subject = f"{'3D ' if three_d else ''}{name} Map"
    mark = ("highlighted country" if hi_country else "highlighted region" if hi_state else
            "location marker" if water or kind not in ("city", "place", "cape", "waterfall") else "location pin")
    motifs = [f"{name.lower()} map", f"{name.lower()}", mark, "borders", "coastline"]
    if country and country != name:
        motifs.append(f"{country.lower()} map")
    tags = ["location map", "locator map", "geography", "cartography", "news graphic", "atlas", "travel", what.lower()] + \
           (["3d map", "isometric"] if three_d else ["scale bar"])
    return doc, {"kind": "background", "style": "locator3d" if three_d else "locator", "subject": subject, "motifs": motifs,
                 "tags": tags, "colors": [th["hi"], th["land"]], "bg": th["sea"], "size_class": "large_digital",
                 "adobe_category": 3, "ss_categories": ["Backgrounds/Textures", "Business/Finance"], "noun": "",
                 "place": name, "place_kind": kind, "place_country": country, "labelled": labelled}


def _to_3d(doc2, rng, W, H, th):
    """Put the flat map on a rotated, tilted slab; the highlighted area is raised above it."""
    ang = rng.uniform(-0.38, -0.18)
    tilt = rng.uniform(0.55, 0.66)
    ca, sa = math.cos(ang), math.sin(ang)
    cx, cy = W / 2, H / 2

    def R(x, y):
        x, y = x - cx, y - cy
        return x * ca - y * sa, (x * sa + y * ca) * tilt
    corners = [R(0, 0), R(W, 0), R(W, H), R(0, H)]
    xs, ys = [p[0] for p in corners], [p[1] for p in corners]
    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
    dk = 0.07                                       # slab depth as a share of the tile's height on screen
    sc = min(W * 0.86 / bw, H * 0.8 / (bh * (1 + dk * 1.6)))
    ox = W / 2 - (min(xs) + max(xs)) / 2 * sc
    oy = H / 2 - (min(ys) + max(ys)) / 2 * sc - bh * sc * dk * 0.6

    def T(x, y):
        a, b = R(x, y)
        return ox + a * sc, oy + b * sc
    depth = bh * sc * dk
    page = "#F4F4F2" if luminance(th["sea"]) > 0.35 else "#0A0F18"
    doc = Doc(W, H, page)
    tile = polygon([T(0, 0), T(W, 0), T(W, H), T(0, H)])
    doc.add("Shadow", Shape(tile.translate(depth * 0.5, depth * 1.9), fill=mix(page, "#000000", 0.14)))
    for sh in extrude(tile, 0, depth, lambda t: shade(th["sea"], -0.25 - 0.12 * t), bands=5):
        doc.add("Sides", sh)
    doc.add("Tile", Shape(tile, fill=th["sea"]))
    raise_ = depth * 0.55
    for name, shapes in doc2.layers:
        for sh in shapes:
            p = sh.path.map(T)
            w = sh.width * sc if sh.width else sh.width
            if name in ("HiLand", "Highlight") and sh.fill:
                for side in extrude(p.translate(0, -raise_), 0, raise_, lambda t, f=sh.fill: shade(f, -0.3), bands=1, evenodd=sh.evenodd):
                    doc.add("HiSides", side)
                p = p.translate(0, -raise_)
            doc.add(name, Shape(p, fill=sh.fill, stroke=sh.stroke, width=w, join=sh.join, cap=sh.cap, evenodd=sh.evenodd))
    mx, my = T(cx, cy)
    return doc, (mx, my), T, tilt


def locator(rng, W, H, pal):
    return build(rng, W, H, pal, False)


def locator3d(rng, W, H, pal):
    return build(rng, W, H, pal, True)


STYLES = {"locator": "Local map of a place (search)", "locator3d": "3D local map of a place (search)"}
GENERATORS = {"locator": locator, "locator3d": locator3d}
