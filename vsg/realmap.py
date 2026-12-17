"""Real region maps: an actual country or US state from Natural Earth 1:10m (public domain), with its neighbours, sea,
internal borders, real rivers and lakes, and its real cities in their true places. Looks: city names, pins on the main
cities, a road-trip route through real cities, a night map with glowing cities, and a minimal dot map.
A place typed into the search box is used when it is a country or a state; otherwise a popular one is picked."""
import math

from .core import Doc, Shape, Path, polygon, circle, rounded_rect, smooth_closed, smooth_open, mix, shade
from .params import get
from . import geo10
from .maploc import View, THEMES, _clip_rings, _clip_lines, _hit

COUNTRIES = ["Germany", "France", "Italy", "Spain", "United Kingdom", "Japan", "Australia", "Mexico", "Brazil", "India", "Poland",
             "Netherlands", "Portugal", "Greece", "Ireland", "Sweden", "Norway", "Switzerland", "Austria", "Turkey", "South Korea",
             "Vietnam", "Thailand", "Philippines", "Colombia", "Argentina", "Chile", "Peru", "Egypt", "Morocco", "South Africa",
             "Kenya", "New Zealand", "Canada", "Ukraine", "Romania", "Czechia", "Belgium", "Denmark", "Finland", "Croatia"]
US_STATES = ["Texas", "California", "Florida", "New York", "Michigan", "Ohio", "Pennsylvania", "Illinois", "Georgia", "North Carolina",
             "Washington", "Arizona", "Colorado", "Tennessee", "Virginia", "Massachusetts", "Oregon", "Utah", "Nevada", "Minnesota",
             "Wisconsin", "Louisiana", "Alabama", "Kentucky", "Missouri", "Indiana", "South Carolina", "Oklahoma", "New Jersey", "Maine"]


def _target(rng):
    """-> ("country", (iso, name, rings, bbox)) or ("state", (iso, name, rings, bbox))."""
    want = (get().place or "").strip().lower()
    cs, ss = geo10.countries(), geo10.states()
    if want:
        for c in cs:
            if c[1].lower() == want or c[0].lower() == want:
                return "country", c
        for s in ss:
            if s[1].lower() == want:
                return "state", s
    if rng.random() < 0.5:
        name = rng.choice(COUNTRIES)
        for c in cs:
            if c[1] == name:
                return "country", c
    name = rng.choice(US_STATES)
    for s in ss:
        if s[0] == "USA" and s[1] == name:
            return "state", s
    return "country", next(c for c in cs if c[1] == "Germany")


def _inside(lon, lat, rings):
    hit = False
    for r in rings:
        n = len(r)
        for i in range(n):
            x0, y0 = r[i]
            x1, y1 = r[(i + 1) % n]
            if (y0 > lat) != (y1 > lat) and lon < x0 + (lat - y0) * (x1 - x0) / (y1 - y0):
                hit = not hit
    return hit


def _main_rings(rings, bbox):
    """For countries with far-off territories (France, USA, Norway...), the rings near the biggest piece only."""
    big = max(rings, key=len)
    bx = [p[0] for p in big]
    by = [p[1] for p in big]
    cx, cy = (min(bx) + max(bx)) / 2, (min(by) + max(by)) / 2
    span = max(max(bx) - min(bx), max(by) - min(by))
    bw, bh = max(bx) - min(bx), max(by) - min(by)               # only land close to the main piece (no far islands)
    keep = [r for r in rings if min(bx) - bw * 0.25 - 1 <= sum(p[0] for p in r) / len(r) <= max(bx) + bw * 0.25 + 1
            and min(by) - bh * 0.25 - 1 <= sum(p[1] for p in r) / len(r) <= max(by) + bh * 0.25 + 1]
    xs = [p[0] for r in keep for p in r]
    ys = [p[1] for r in keep for p in r]
    return keep, (min(xs), min(ys), max(xs), max(ys))


def _pin(doc, x, y, r, col):
    pts = [(x, y), (x - r * 0.75, y - r * 1.2), (x - r, y - r * 1.75), (x - r * 0.7, y - r * 2.5), (x, y - r * 2.75), (x + r * 0.7, y - r * 2.5),
           (x + r, y - r * 1.75), (x + r * 0.75, y - r * 1.2)]
    doc.add("Pins", Shape(smooth_closed(pts, 0.4), fill=col))
    doc.add("Pins", Shape(circle(x, y - r * 1.75, r * 0.4), fill="#FFFFFF"))


def region_map(rng, W, H, pal):
    from . import fonts
    kind, T_ = _target(rng)
    iso, name, rings, bbox = T_
    rings, bbox = _main_rings(rings, bbox)
    look = rng.choice(["labels", "labels", "pins", "route", "night", "minimal"])
    theme = "dark" if look == "night" else rng.choice(["atlas", "news", "mint", "sand"])
    th = dict(THEMES[theme])
    lon0, lat0 = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
    k = math.cos(math.radians(lat0))
    hw_km = (bbox[2] - bbox[0]) / 2 * 111.32 * k
    hh_km = (bbox[3] - bbox[1]) / 2 * 110.57
    side = rng.choice([0, 0, 1, -1])                          # sometimes off to one side, leaving copy space
    need = max(hw_km * (1.3 if not side else 2.0), hh_km * 1.3 * W / H)
    r_km = need / max(1.25, 1.1 * W / H)
    view0 = View(lon0, lat0, r_km, W, H)
    if side:                                                  # move the centre so the region sits in one half
        lon0 = lon0 - side * view0.dlon * 0.42
        view0 = View(lon0, lat0, r_km, W, H)
    view = view0
    vb = view.bbox(0.4)
    s = min(W, H)
    doc = Doc(W, H, th["sea"])
    # neighbours
    for c in geo10.countries():
        if c[0] == iso and kind == "country":
            continue
        if not _hit(c[3], vb):
            continue
        for p in _clip_rings(view, c[2], W, H):
            doc.add("Neighbours", Shape(polygon(p), fill=mix(th["other"], th["sea"], 0.15), stroke=th["border"], width=s * 0.0012))
    if kind == "state":                                       # the other states of the same country
        for st in geo10.states():
            if st[0] != iso or st[1] == name or not _hit(st[3], vb):
                continue
            for p in _clip_rings(view, st[2], W, H):
                doc.add("Neighbours", Shape(polygon(p), fill=mix(th["other"], th["land"], 0.4), stroke=th["border"], width=s * 0.0012))
    # the region itself, with its states as thin lines (for a country)
    hi = mix(th["land"], th["hi"], 0.07 if look != "minimal" else 0.16)
    for p in _clip_rings(view, rings, W, H):
        doc.add("Region", Shape(polygon(p).translate(s * 0.004, s * 0.006), fill=mix(th["sea"], "#000000", 0.12)))
    for p in _clip_rings(view, rings, W, H):
        doc.add("Region", Shape(polygon(p), fill=hi, stroke=th["hi"], width=s * 0.0035))
    if kind == "country":
        for st in geo10.states():
            if st[0] != iso or not _hit(st[3], bbox):
                continue
            for p in _clip_rings(view, st[2], W, H):
                doc.add("States", Shape(polygon(p), stroke=th["state"], width=s * 0.0012))
    for lk in geo10.lakes():
        if _hit(lk[2], vb):
            for p in _clip_rings(view, lk[1], W, H):
                doc.add("Water", Shape(polygon(p), fill=th["sea"]))
    for rv in geo10.rivers():
        try:
            rank = float(rv[1])
        except ValueError:
            rank = 9
        if rank > 7 or not _hit(rv[3], vb):
            continue
        for ln in _clip_lines(view, rv[2], W, H):
            doc.add("Water", Shape(smooth_open(ln) if len(ln) > 2 else polygon(ln, closed=False), stroke=th["river"],
                                   width=s * (0.004 if rank <= 3 else 0.0025), cap="round", join="round"))
    # real cities inside the region
    cities = [p for p in geo10.places() if p[1] == "city" and bbox[0] <= p[3] <= bbox[2] and bbox[1] <= p[4] <= bbox[3] and _inside(p[3], p[4], rings)]
    cities.sort(key=lambda p: (p[6], -p[5]))
    n = {"labels": 14, "pins": 6, "route": 6, "night": 400, "minimal": 40}[look]
    if look in ("pins", "route", "labels"):                    # spread out: skip cities right next to one already picked
        pick = []
        gap = s * (0.11 if look != "labels" else 0.05)
        for p in cities:
            x, y = view(p[3], p[4])
            if all(math.hypot(x - a, y - b) > gap for a, b, _ in pick):
                pick.append((x, y, p))
            if len(pick) >= n:
                break
        cities = [p for _, _, p in pick]
    cities = cities[:n]
    ink = th["ink"]
    taken = []

    def free(box):
        return all(box[2] < b[0] or box[0] > b[2] or box[3] < b[1] or box[1] > b[3] for b in taken)
    if look == "night":
        glow = rng.choice(["#FFD27A", "#FFE9A8", "#7FDBFF"])
        for p in cities:
            x, y = view(p[3], p[4])
            r = s * (0.012 if p[6] == 2 else 0.008 if p[6] == 4 else 0.004)
            for f, a in ((3.2, 0.12), (2.0, 0.25)):
                doc.add("Lights", Shape(circle(x, y, r * f), fill=mix(th["land"], glow, a)))
            doc.add("Lights", Shape(circle(x, y, r), fill=glow))
            for _ in range({2: 26, 4: 16}.get(p[6], 8)):          # smaller towns scattered round each city
                tx, ty = x + rng.gauss(0, s * 0.03), y + rng.gauss(0, s * 0.03)
                tr = s * rng.uniform(0.0015, 0.004)
                doc.add("Lights", Shape(circle(tx, ty, tr * 2.2), fill=mix(th["land"], glow, 0.2)))
                doc.add("Lights", Shape(circle(tx, ty, tr), fill=mix(glow, "#FFFFFF", 0.3)))
    elif look == "route":                                     # a dashed road-trip line through real cities, west to east
        pts = [view(p[3], p[4]) for p in cities]
        if len(pts) >= 3:
            order = [min(range(len(pts)), key=lambda i: pts[i][0])]
            while len(order) < len(pts):
                last = pts[order[-1]]
                order.append(min((i for i in range(len(pts)) if i not in order), key=lambda i: math.hypot(pts[i][0] - last[0], pts[i][1] - last[1])))
            path = [pts[i] for i in order]
            c = smooth_open(path)
            doc.add("Route", Shape(c, stroke="#FFFFFF", width=s * 0.012, cap="round", join="round"))
            from .export import _flatten
            flat = [q for seg, _cl in _flatten(c, 1.0, s * 0.002) for q in seg]
            acc, on = 0.0, True
            for a, b in zip(flat, flat[1:]):
                d = math.hypot(b[0] - a[0], b[1] - a[1])
                if on:
                    doc.add("Route", Shape(polygon([a, b], closed=False), stroke=th["hi"], width=s * 0.006, cap="round"))
                acc += d
                if acc > s * 0.015:
                    acc, on = 0.0, not on
            for k_, i in enumerate(order, 1):
                x, y = pts[i]
                doc.add("Route", Shape(circle(x, y, s * 0.02), fill=th["hi"], stroke="#FFFFFF", width=s * 0.004))
                for g in fonts.text("montserrat_bold", str(k_), x, y, s * 0.018, None, "#FFFFFF", keep_case=True)[0]:
                    doc.add("Route", g)
                taken.append((x - s * 0.025, y - s * 0.025, x + s * 0.025, y + s * 0.025))
    for p in (cities if look in ("labels", "pins", "route", "minimal") else []):
        x, y = view(p[3], p[4])
        big = p[6] == 2
        if look == "pins":
            _pin(doc, x, y, s * 0.022, th["hi"])
            taken.append((x - s * 0.025, y - s * 0.065, x + s * 0.025, y))
        elif look != "route":
            r = s * (0.013 if big else 0.009 if look == "labels" else 0.008)
            doc.add("Cities", Shape(circle(x, y, r), fill=ink if look == "labels" else th["hi"], stroke="#FFFFFF", width=r * 0.4))
            taken.append((x - r, y - r, x + r, y + r))
    if look in ("labels", "pins", "route"):                   # real city names, placed where they don't collide
        for p in cities:
            x, y = view(p[3], p[4])
            cap = s * (0.032 if p[6] == 2 else 0.024)
            sh, tw = fonts.text("montserrat_bold" if p[6] == 2 else "montserrat", p[0], 0, 0, cap, None, ink, keep_case=True)[:2]
            gap = s * (0.05 if look == "route" else 0.025)
            for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
                ox = x + dx * (gap + tw / 2) if dx else x
                oy = y + dy * (gap + cap if look != "pins" or dy > 0 else s * 0.075)
                box = (ox - tw / 2 - cap * 0.3, oy - cap * 0.75, ox + tw / 2 + cap * 0.3, oy + cap * 0.75)
                if box[0] > 0 and box[2] < W and box[1] > 0 and box[3] < H and free(box):
                    taken.append(box)
                    doc.add("Labels", Shape(rounded_rect(box[0], box[1], box[2] - box[0], box[3] - box[1], cap * 0.35),
                                            fill=mix(th["land"], "#FFFFFF", 0.4)))
                    for g in sh:
                        g.path = g.path.translate(ox, oy)
                        doc.add("Labels", g)
                    break
    what = {"labels": "Map with Major Cities", "pins": "Map with City Pins", "route": "Road Trip Route Map", "night": "Night Map with City Lights",
            "minimal": "Minimal Map with Cities"}[look]
    country_name = name if kind == "country" else ("USA" if iso == "USA" else iso)
    subject = f"{name} {what}" + (f", {country_name}" if kind == "state" else "")
    return doc, {"kind": "background", "style": "region_map", "subject": subject,
                 "motifs": [f"{name} map", "cities", "rivers", "borders"] + (["road trip"] if look == "route" else []),
                 "tags": ["map", name.lower(), "cartography", "geography", "cities", "travel", "atlas", "location", "region",
                          "country map" if kind == "country" else "state map", "vector map"] + ([country_name.lower()] if kind == "state" else []),
                 "colors": [th["land"], th["hi"], th["sea"]], "bg": th["sea"], "size_class": "large_digital", "adobe_category": 3,
                 "title_parts": (f"{name} {what}, Real {'Country' if kind == 'country' else 'State'} Map with Rivers, Lakes and Borders, Vector Cartography",
                                 [f"{name} Map", f"{name} {what}", f"Map of {name}"], f"Map of {name} with real cities, rivers and borders."),
                 "must": [name.lower(), "map"], "generic_key": "map"}


STYLES = {"region_map": "Real region map (country or state, real cities, rivers; search or random)"}
GENERATORS = {"region_map": region_map}
