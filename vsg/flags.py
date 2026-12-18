"""Flags of the world: accurate flags of 255 countries and territories (vsg/flagdata, converted once from public-domain
Wikimedia Commons SVGs, official proportions and colours) and sellable variations of them, plus historical American
flags drawn here from their descriptions and nautical signal flags.

Styles:
- flag_exact: one flag at its official proportions, isolated on white
- flag_waving: a waving flag with soft folds, on a pole or free
- flag_round: a round flag button / badge
- flag_heart: a flag in a heart
- flag_map: a country's outline filled with its flag
- flag_grunge: a distressed, worn flag with rough edges
- flag_set: a set of flags (a region, or the world) with country names
- flag_round_set: a set of round flag icons with names
- flag_bunting: a bunting garland of flag pennants
- us_historic: historical American flags (Gadsden, Culpeper, First Navy Jack, Betsy Ross, Grand Union, Bennington,
  Pine Tree, Moultrie, 15, 48 and 49 star flags...)
- us_evolution: the evolution of the American flag, with years
- signal_flags: the international maritime signal flags alphabet A to Z"""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, star, mix, shade, luminance
from .clipshape import clip
from . import flagdata

# ------------------------------------------------------------------ flag data
_PARSED = {}


def _parse(s):
    p = Path()
    t = s.split()
    i, n = 0, len(t)
    while i < n:
        c = t[i]
        if c == "Z":
            p.cmds.append(("Z",)); i += 1
        elif c == "C":
            p.cmds.append(("C", float(t[i + 1]), float(t[i + 2]), float(t[i + 3]), float(t[i + 4]), float(t[i + 5]), float(t[i + 6]))); i += 7
        else:
            p.cmds.append((c, float(t[i + 1]), float(t[i + 2]))); i += 3
    return p


def codes():
    """Countries and territories (not the US state or historical flags)."""
    return sorted(c for c in flagdata.table() if not c.startswith(("US-", "H-")))


def state_codes():
    return sorted(c for c in flagdata.table() if c.startswith("US-"))


def info(code):
    """(name, region, sub_region, iso3, height for a width of 1000)"""
    v = flagdata.table()[code]
    return v[0], v[1], v[2], v[3], v[4]


def ratio(code):
    return info(code)[4] / 1000.0


def _rows(code):
    if code not in _PARSED:
        _PARSED[code] = [(f, s, w, eo, cap or "butt", join or "miter", _parse(d)) for f, s, w, eo, cap, join, d in flagdata.table()[code][5]]
    return _PARSED[code]


def flag_shapes(code, x, y, w):
    """The flag's shapes with its top-left corner at (x, y), w wide (height w * ratio)."""
    k = w / 1000.0
    out = []
    for f, s, wd, eo, cap, join, p in _rows(code):
        out.append(Shape(p.map(lambda X, Y: (x + X * k, y + Y * k)), fill=f, stroke=s, width=wd * k, cap=cap, join=join, evenodd=bool(eo)))
    return out


def complexity(code):
    return len(flagdata.table()[code][5])


def _light_edge(code):
    """True when a light colour touches the flag's edge (white flags need a thin border on white)."""
    h = info(code)[4]
    for f, s, wd, eo, cap, join, p in _rows(code):
        if f and luminance(f) > 0.85:
            x0, y0, x1, y1 = p.bbox()
            if x0 < 2 or y0 < 2 or x1 > 998 or y1 > h - 2:
                return True
    return False


def _colours(code, n=4):
    """The flag's main colours by area (roughly)."""
    area = {}
    for f, s, wd, eo, cap, join, p in _rows(code):
        if f:
            x0, y0, x1, y1 = p.bbox()
            area[f] = area.get(f, 0) + (x1 - x0) * (y1 - y0)
    return [c for c, _a in sorted(area.items(), key=lambda kv: -kv[1])][:n]


def _cname(col):
    """A plain colour word for metadata."""
    import colorsys
    r, g, b = (int(col[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if l > 0.88:
        return "white"
    if l < 0.14:
        return "black"
    if s < 0.18:
        return "gray"
    d = h * 360
    if d < 15 or d >= 340:
        return "red"
    if d < 40:
        return "orange"
    if d < 68:
        return "yellow"
    if d < 165:
        return "green"
    if d < 255:
        return "blue"
    if d < 290:
        return "purple"
    return "red"


POPULAR = ["US", "GB", "CA", "AU", "DE", "FR", "IT", "ES", "MX", "BR", "JP", "CN", "IN", "KR", "UA", "PL", "NL", "SE", "NO",
           "FI", "DK", "IE", "PT", "GR", "TR", "IL", "SA", "AE", "ZA", "NG", "EG", "AR", "CO", "CL", "PE", "PH", "VN", "TH",
           "ID", "MY", "SG", "NZ", "CH", "AT", "BE", "CZ", "RO", "HU", "PK", "BD", "KE", "MA", "JM", "PR", "CU", "VE", "GB-SCT",
           "GB-ENG", "GB-WLS", "EU", "IS", "HR", "RS", "QA", "KW", "TW", "RU", "IR", "IQ", "GH", "ET"]


def _pick(rng, maxc=None):
    """A country: popular ones more often, but every flag turns up."""
    pool = codes() if rng.random() < 0.55 else [c for c in POPULAR if c in flagdata.table()]
    if maxc:
        pool = [c for c in pool if complexity(c) <= maxc] or [c for c in codes() if complexity(c) <= maxc]
    return rng.choice(pool)


REGIONS = {"Europe": "Europe", "Africa": "Africa", "Asia": "Asia", "Americas": "the Americas", "Oceania": "Oceania"}


def _region_set(rng, n):
    """(label, codes) for a flag set: a region or sub-region, or the world's popular flags."""
    t = codes()
    roll = rng.random()
    if roll < 0.2:
        pool = [c for c in POPULAR if c in t and not c.startswith("GB-") and c != "EU"]
        rng.shuffle(pool)
        return "the World", sorted(pool[:n], key=lambda c: info(c)[0])
    if roll < 0.75:
        reg = rng.choice(list(REGIONS))
        pool = [c for c in t if info(c)[1] == reg and c not in ("EU",)]
        label = REGIONS[reg]
    else:
        subs = {}
        for c in t:
            subs.setdefault(info(c)[2], []).append(c)
        subs = {k: v for k, v in subs.items() if len(v) >= 6 and k not in ("Antarctica",)}
        sub = rng.choice(sorted(subs))
        pool = subs[sub]
        label = sub
    rng.shuffle(pool)
    return label, sorted(pool[:n], key=lambda c: info(c)[0])


# ------------------------------------------------------------------ helpers
def _text(doc, layer, s, cx, cy, cap, maxw, col, font="montserrat_bold"):
    from . import fonts
    shapes, w, cap_used, _t = fonts.text(font, s, cx, cy, cap, maxw, col, keep_case=True)
    for g in shapes:
        doc.add(layer, g)
    return w, cap_used


def _label(doc, layer, s, cx, top, cap, maxw, col, font="montserrat_bold"):
    """A name under a flag: one line, or two lines when it would otherwise shrink a lot. top is the first line's top."""
    from . import fonts
    if fonts.measure(font, s, cap, keep_case=True) > maxw * 1.15 and " " in s:
        words = s.split()
        best = None
        for i in range(1, len(words)):
            a, b = " ".join(words[:i]), " ".join(words[i:])
            wd = max(fonts.measure(font, a, cap, keep_case=True), fonts.measure(font, b, cap, keep_case=True))
            if best is None or wd < best[0]:
                best = (wd, a, b)
        _wd, a, b = best
        c2 = cap * min(1.0, maxw / max(_wd, 1)) if _wd > maxw else cap
        _text(doc, layer, a, cx, top + c2 / 2, c2, maxw, col, font)
        _text(doc, layer, b, cx, top + c2 * 2.05, c2, maxw, col, font)
        return
    _text(doc, layer, s, cx, top + cap / 2, cap, maxw, col, font)


def _subdiv(path, step):
    """Long straight edges split into short ones, so a wave can bend them."""
    out = []
    last = None
    start = None
    for c in path.cmds:
        if c[0] == "M":
            last = start = (c[1], c[2]); out.append(c)
        elif c[0] == "L":
            n = max(1, int(math.hypot(c[1] - last[0], c[2] - last[1]) / step))
            for i in range(1, n + 1):
                out.append(("L", last[0] + (c[1] - last[0]) * i / n, last[1] + (c[2] - last[1]) * i / n))
            last = (c[1], c[2])
        elif c[0] == "C":
            out.append(c); last = (c[5], c[6])
        else:
            if last and start and (last != start):
                n = max(1, int(math.hypot(start[0] - last[0], start[1] - last[1]) / step))
                for i in range(1, n):
                    out.append(("L", last[0] + (start[0] - last[0]) * i / n, last[1] + (start[1] - last[1]) * i / n))
            out.append(c); last = start
    return Path(out)


def _restyle(sh, path=None, fill=None, stroke=None):
    return Shape(path if path is not None else sh.path, fill=fill if fill is not None else sh.fill,
                 stroke=stroke if stroke is not None else sh.stroke, width=sh.width, cap=sh.cap, join=sh.join, evenodd=sh.evenodd)


def _info(style, subject, motifs, tags, colors, title, short, desc, key="object", bg="#FFFFFF"):
    return {"kind": "ornament", "style": style, "subject": subject, "motifs": motifs,
            "tags": tags + ["flag", "national flag", "patriotic", "country", "nation", "symbol", "banner", "emblem"],
            "colors": colors, "bg": bg, "size_class": "design_elements", "title_parts": (title, short, desc),
            "must": [tags[0], "flag"], "generic_key": key}


def _country_tags(code):
    name, reg, sub, a3, h = info(code)
    n = name.split(" (")[0].lower()
    tags = [f"{n} flag", f"flag of {n}", n, f"{n} national flag", reg.lower(), sub.lower(), "official colors",
            "official proportions", "independence day", "national day", "patriotism", "travel", "geography"]
    return [t for t in tags if t != "antarctica" or code == "AQ"]


NON_RECT = {"NP", "US-OH"}     # pennant-shaped flags get no rectangular border


def _flag_box(doc, layer, code, x, y, w, border=None):
    """A flag at (x, y), w wide, with a hairline border when it is light at the edge."""
    for s in flag_shapes(code, x, y, w):
        doc.add(layer, s)
    h = w * ratio(code)
    if code in NON_RECT:
        return h
    if border or (border is None and _light_edge(code)):
        doc.add(layer, Shape(rect(x, y, w, h), stroke=border or "#C9CDD2", width=max(1.0, w * 0.004), join="miter"))
    return h


# ------------------------------------------------------------------ single flags
def flag_exact(rng, W, H, pal, code=None):
    code = code or _pick(rng)
    name = info(code)[0]
    doc = Doc(W, H, "#FFFFFF")
    r = ratio(code)
    w = min(W * 0.86, H * 0.86 / r)
    h = w * r
    x, y = (W - w) / 2, (H - h) / 2
    shadow = rng.random() < 0.35
    if shadow:
        d = min(W, H) * 0.012
        doc.add("Shadow", Shape(rect(x + d, y + d * 1.4, w, h), fill="#E4E6EA"))
    _flag_box(doc, "Flag", code, x, y, w)
    cols = _colours(code)
    nm = name.split(" (")[0]
    title = rng.choice([f"Flag of {name}, Official Colors and Proportions, Isolated Vector Illustration",
                        f"{nm} National Flag Vector, Accurate Colors and Proportions on White Background",
                        f"Official Flag of {name}, Flat Vector Illustration With Correct Proportions"])
    return doc, _info("flag_exact", f"flag of {nm}", [f"{nm.lower()} flag"], _country_tags(code), cols, title,
                      [f"Flag of {nm}", f"{nm} Flag"], f"The national flag of {name} in its official colors and proportions.")


def _wave_shapes(shapes, x0, y0, w, h, amp, waves, phase, pole):
    """Bend the flag into soft folds; shading follows the slope of each fold (flags of few shapes are cut into
    vertical slices so the light can change across them)."""
    A = amp * h
    f = (lambda u: u) if pole else (lambda u: 0.35 + 0.65 * u)

    def disp(x, y):
        u = (x - x0) / w
        return (x - w * 0.012 * f(u) * (1 - math.cos(math.tau * (waves * u) + phase)), y + A * f(u) * math.sin(math.tau * waves * u + phase)
                + A * 0.25 * f(u) * (y - y0) / h * math.sin(math.tau * waves * u * 0.5 + phase))

    def slope(u):
        return math.cos(math.tau * waves * u + phase) * f(u)

    out, shade_out = [], []
    nslice = 28 if len(shapes) <= 90 else 0
    step = w / 60
    if nslice:
        bands = []
        for i in range(nslice):
            sx = x0 + w * i / nslice - (w * 0.002 if i else 0)
            sw = w / nslice + (w * 0.002 if i else 0) + w * 0.0005
            k = 0.16 * slope((i + 0.5) / nslice)
            bands.append((rect(sx, y0 - h, sw, h * 3), k))
        for src in shapes:                       # shape by shape, so a lower colour never peeks through a seam
            for band, k in bands:
                for s in clip([src], band):
                    p = _subdiv(s.path, step).map(disp)
                    out.append(Shape(p, fill=shade(s.fill, k * 0.6 if k > 0 else k), evenodd=s.evenodd))
    else:
        for s in shapes:
            out.append(_restyle(s, path=_subdiv(s.path, step).map(disp)))
    return out


def flag_waving(rng, W, H, pal, code=None):
    code = code or _pick(rng)
    name = info(code)[0]
    nm = name.split(" (")[0]
    doc = Doc(W, H, "#FFFFFF")
    r = ratio(code)
    pole = rng.random() < 0.6
    m = min(W, H)
    w = min(W * (0.72 if pole else 0.8), H * 0.7 / r)
    h = w * r
    x0 = (W - w) / 2 + (m * 0.03 if pole else 0)
    y0 = (H - h) / 2 - (m * 0.05 if pole else 0)
    if pole:
        px = x0 - m * 0.012
        pw = m * 0.018
        top = y0 - m * 0.04
        doc.add("Pole", Shape(rounded_rect(px - pw, top, pw, H * 0.94 - top, pw / 2), fill="#8A8F98"))
        doc.add("Pole", Shape(rect(px - pw * 0.72, top, pw * 0.25, H * 0.94 - top), fill="#B9BEC6"))
        doc.add("Pole", Shape(circle(px - pw / 2, top - pw * 0.4, pw * 0.95), fill="#C9A227"))
        doc.add("Pole", Shape(circle(px - pw * 0.75, top - pw * 0.65, pw * 0.3), fill="#EBD27A"))
    shapes = flag_shapes(code, x0, y0, w)
    for s in _wave_shapes(shapes, x0, y0, w, h, rng.uniform(0.045, 0.075), rng.choice([1.25, 1.5, 1.75]), rng.uniform(0, math.tau), pole):
        doc.add("Flag", s)
    cols = _colours(code)
    title = rng.choice([f"Waving Flag of {name}{' on a Flagpole' if pole else ''}, Realistic Fabric Folds Vector Illustration",
                        f"{nm} Flag Waving in the Wind, Vector Illustration Isolated on White",
                        f"Fluttering {nm} National Flag{' With Pole' if pole else ''}, Patriotic Vector Design"])
    tags = _country_tags(code) + ["waving flag", "waving", "fluttering", "wind", "fabric", "folds", "silk"] + (["flagpole", "pole"] if pole else [])
    return doc, _info("flag_waving", f"waving flag of {nm}", ["waving flag", f"{nm.lower()} flag"], tags, cols, title,
                      [f"Waving {nm} Flag", f"{nm} Flag Waving"], f"The flag of {name} waving in the wind.")


def _cover(code, cx, cy, wmin, hmin):
    r = ratio(code)
    w = max(wmin, hmin / r)
    return flag_shapes(code, cx - w / 2, cy - w * r / 2, w)


def _heart_path(cx, cy, s):
    """A plump heart about s wide, centred."""
    pts = []
    for i in range(120):
        t = math.tau * i / 120
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 34, cy + (y + 1.5) * s / 34))
    return polygon(pts)


def flag_round(rng, W, H, pal, code=None):
    code = code or _pick(rng)
    name = info(code)[0]
    nm = name.split(" (")[0]
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    R = m * 0.36
    cx, cy = W / 2, H / 2
    look = rng.choice(["flat", "rim", "badge"])
    if look != "flat":
        doc.add("Shadow", Shape(circle(cx + R * 0.03, cy + R * 0.06, R * (1.1 if look == "badge" else 1.04)), fill="#E2E4E8"))
    if look == "badge":
        doc.add("Rim", Shape(circle(cx, cy, R * 1.1), fill="#D9DCE1"))
        doc.add("Rim", Shape(circle(cx, cy, R * 1.065), fill="#F5F6F8"))
    for s in clip(_cover(code, cx, cy, 2 * R, 2 * R), circle(cx, cy, R)):
        doc.add("Flag", s)
    if look == "rim":
        doc.add("Rim", Shape(circle(cx, cy, R), stroke="#FFFFFF", width=R * 0.07))
        doc.add("Rim", Shape(circle(cx, cy, R * 1.035), stroke="#C6CAD1", width=R * 0.012))
    elif look == "flat" and _light_edge(code):
        doc.add("Rim", Shape(circle(cx, cy, R), stroke="#C9CDD2", width=R * 0.01))
    cols = _colours(code)
    title = rng.choice([f"Round Flag of {name} Icon, Circle Button Vector Illustration",
                        f"{nm} Flag Circle Badge, Round Country Icon for Web and Apps",
                        f"Circular {nm} Flag Button, Flat Vector Icon Isolated on White"])
    return doc, _info("flag_round", f"round {nm} flag", ["round flag", "circle"], _country_tags(code) + ["round", "circle", "button", "badge", "icon", "web", "app"],
                      cols, title, [f"Round {nm} Flag", f"{nm} Flag Icon"], f"A round flag button of {name}.", key="icons")


def flag_heart(rng, W, H, pal, code=None):
    code = code or _pick(rng)
    name = info(code)[0]
    nm = name.split(" (")[0]
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    s = m * 0.78
    cx, cy = W / 2, H / 2
    hp = _heart_path(cx, cy, s)
    x0, y0, x1, y1 = hp.bbox()
    doc.add("Shadow", Shape(_heart_path(cx + s * 0.012, cy + s * 0.022, s), fill="#E4E6EA"))
    for sh in clip(_cover(code, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0), hp):
        doc.add("Flag", sh)
    if _light_edge(code):
        doc.add("Flag", Shape(hp, stroke="#C9CDD2", width=s * 0.004))
    cols = _colours(code)
    title = rng.choice([f"Heart Shaped Flag of {name}, Love {nm} Patriotic Vector Icon",
                        f"I Love {nm}, Heart With the {nm} Flag Vector Illustration",
                        f"{nm} Flag in a Heart Shape, Patriotic Love Symbol Isolated on White"])
    return doc, _info("flag_heart", f"{nm} flag heart", ["heart", "flag"], _country_tags(code) + ["heart", "love", "pride", "support", "fan"],
                      cols, title, [f"{nm} Flag Heart", f"Love {nm}"], f"A heart filled with the flag of {name}.")


# ------------------------------------------------------------------ map filled with the flag
_MAPS = {}


def _map_rings(iso3):
    if iso3 in _MAPS:
        return _MAPS[iso3]
    from . import geo10
    hit = None
    for c in geo10.countries():
        if c[0] == iso3:
            hit = c
            break
    if not hit:
        _MAPS[iso3] = None
        return None
    rings = hit[2]

    def area(r):
        return abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2

    big = max(rings, key=area)
    A = area(big)
    bx0, by0 = min(p[0] for p in big), min(p[1] for p in big)
    bx1, by1 = max(p[0] for p in big), max(p[1] for p in big)
    ex, ey = (bx1 - bx0) * 0.35 + 0.5, (by1 - by0) * 0.35 + 0.5
    keep = []
    for r in rings:
        if len(r) < 4 or area(r) < A * 0.004:
            continue
        cx = sum(p[0] for p in r) / len(r)
        cy = sum(p[1] for p in r) / len(r)
        if bx0 - ex <= cx <= bx1 + ex and by0 - ey <= cy <= by1 + ey:
            keep.append(r)
    _MAPS[iso3] = keep
    return keep


def _map_area(iso3):
    rings = _map_rings(iso3)
    if not rings:
        return 0.0
    tot = 0.0
    for r in rings:
        k = math.cos(math.radians(sum(p[1] for p in r) / len(r)))
        tot += abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2 * k
    return tot


def _mappable():
    out = []
    for c in codes():
        a3 = info(c)[3]
        if a3 and c not in ("AQ", "UM", "BV", "HM", "TF", "IO", "GS"):
            out.append(c)
    return out


def flag_map(rng, W, H, pal):
    for _ in range(40):
        code = _pick(rng)
        if code in _mappable() and _map_area(info(code)[3]) >= 0.8:
            break
    else:
        code = "US"
    name, reg, sub, a3, _h = info(code)
    nm = name.split(" (")[0]
    rings = _map_rings(a3)
    lat0 = sum(p[1] for r in rings for p in r) / sum(len(r) for r in rings)
    k = math.cos(math.radians(lat0))
    pts = [[(x * k, -y) for x, y in r] for r in rings]
    x0 = min(p[0] for r in pts for p in r); x1 = max(p[0] for r in pts for p in r)
    y0 = min(p[1] for r in pts for p in r); y1 = max(p[1] for r in pts for p in r)
    doc = Doc(W, H, "#FFFFFF")
    label = rng.random() < 0.5
    area_h = H * (0.74 if label else 0.84)
    s = min(W * 0.84 / (x1 - x0), area_h / (y1 - y0))
    ox = W / 2 - (x0 + x1) / 2 * s
    oy = (H * 0.46 if label else H / 2) - (y0 + y1) / 2 * s
    p = Path()
    for r in pts:
        p.extend(polygon([(ox + x * s, oy + y * s) for x, y in r]))
    bx0, by0, bx1, by1 = p.bbox()
    shadow = p.map(lambda x, y: (x + W * 0.006, y + W * 0.009))
    doc.add("Shadow", Shape(shadow, fill="#E1E3E7"))
    doc.add("Map", Shape(p, fill="#FFFFFF"))
    for sh in clip(_cover(code, (bx0 + bx1) / 2, (by0 + by1) / 2, bx1 - bx0, by1 - by0), p):
        doc.add("Map", sh)
    doc.add("Map", Shape(p, stroke="#3A3F47", width=min(W, H) * 0.0025))
    if label:
        _text(doc, "Label", nm.upper(), W / 2, min(H * 0.92, by1 + (H - by1) / 2), min(W, H) * 0.045, W * 0.8, "#2A2E35", "bebas")
    cols = _colours(code)
    title = rng.choice([f"Map of {name} Filled With the National Flag, Vector Country Silhouette",
                        f"{nm} Map With Flag Texture, Detailed Country Outline Vector Illustration",
                        f"{nm} Flag Map, Country Shape in National Colors Isolated on White"])
    return doc, _info("flag_map", f"{nm} flag map", ["map", "flag"], _country_tags(code) + ["map", "country map", "silhouette", "outline", "border", "territory", "cartography"],
                      cols, title, [f"{nm} Flag Map", f"Map of {nm}"], f"The map of {name} filled with its flag.")


# ------------------------------------------------------------------ grunge
def flag_grunge(rng, W, H, pal, code=None):
    code = code or _pick(rng, maxc=400)
    name = info(code)[0]
    nm = name.split(" (")[0]
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#F4EFE6"])
    doc = Doc(W, H, bg)
    r = ratio(code)
    w = min(W * 0.84, H * 0.8 / r)
    h = w * r
    x, y = (W - w) / 2, (H - h) / 2
    # rough, torn edge
    edge = []
    n = 90
    for side in range(4):
        for i in range(n):
            u = i / n
            jit = rng.uniform(0, 1) ** 2 * w * 0.012
            if side == 0:
                edge.append((x + w * u, y + jit))
            elif side == 1:
                edge.append((x + w - jit, y + h * u))
            elif side == 2:
                edge.append((x + w * (1 - u), y + h - jit))
            else:
                edge.append((x + jit, y + h * (1 - u)))
    outline = polygon(edge)
    for s in clip(flag_shapes(code, x, y, w), outline):
        doc.add("Flag", s)
    # wear: specks, scuffs and scratches in the background colour
    m = min(w, h)
    for _ in range(rng.randint(260, 420)):
        cx, cy = rng.uniform(x, x + w), rng.uniform(y, y + h)
        rr = m * rng.uniform(0.002, 0.012) * (2.2 if rng.random() < 0.08 else 1)
        k = rng.randint(5, 8)
        pts = [(cx + rr * rng.uniform(0.5, 1.2) * math.cos(math.tau * j / k), cy + rr * rng.uniform(0.5, 1.2) * math.sin(math.tau * j / k)) for j in range(k)]
        doc.add("Wear", Shape(polygon(pts), fill=bg))
    for _ in range(rng.randint(14, 26)):
        cx, cy = rng.uniform(x, x + w), rng.uniform(y, y + h)
        a = rng.uniform(-0.5, 0.5) + (math.pi / 2 if rng.random() < 0.3 else 0)
        L = m * rng.uniform(0.06, 0.25)
        t = m * rng.uniform(0.002, 0.005)
        pts = [(cx - L / 2 * math.cos(a), cy - L / 2 * math.sin(a)), (cx + t * math.sin(a), cy - t * math.cos(a)),
               (cx + L / 2 * math.cos(a), cy + L / 2 * math.sin(a)), (cx - t * math.sin(a), cy + t * math.cos(a))]
        doc.add("Wear", Shape(polygon(pts), fill=bg))
    cols = _colours(code)
    title = rng.choice([f"Grunge Flag of {name}, Distressed Vintage Texture Vector Illustration",
                        f"Worn {nm} Flag With Scratches, Rough Grunge Style Vector Background",
                        f"Old Distressed {nm} National Flag, Weathered Retro Grunge Vector"])
    return doc, _info("flag_grunge", f"grunge {nm} flag", ["grunge flag", "distressed"], _country_tags(code) + ["grunge", "distressed", "vintage", "retro", "worn", "old", "texture", "scratched", "weathered"],
                      cols, title, [f"Grunge {nm} Flag", f"Distressed {nm} Flag"], f"A worn, distressed flag of {name}.")


# ------------------------------------------------------------------ sets
def _cells(n, W, H, top, bottom, margin, aspect):
    """Grid cells (x, y, w, h) for n items of the given aspect (h/w, label included) filling the area best."""
    IW, IH = W - 2 * margin, H - top - bottom
    best = None
    for cols in range(1, n + 1):
        rows = math.ceil(n / cols)
        cw, ch = IW / cols, IH / rows
        s = min(cw, ch / aspect)
        if best is None or s > best[0]:
            best = (s, cols, rows, cw, ch)
    s, cols, rows, cw, ch = best
    out = []
    for i in range(n):
        r, c = divmod(i, cols)
        in_row = min(cols, n - r * cols)
        x = margin + (IW - in_row * cw) / 2 + c * cw
        y = top + (IH - rows * ch) / 2 + r * ch
        out.append((x, y, cw, ch))
    return out


def flag_set(rng, W, H, pal):
    n = rng.choice([12, 16, 20, 24, 30])
    label, cs = _region_set(rng, n)
    n = len(cs)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    head = rng.random() < 0.5
    top = m * (0.13 if head else 0.05)
    if head:
        _text(doc, "Title", f"FLAGS OF {label.upper()}", W / 2, m * 0.07, m * 0.04, W * 0.86, "#1E2430", "bebas")
    cells = _cells(n, W, H, top, m * 0.04, m * 0.05, 0.92)
    cap = None
    for i, (cx, cy, cw, ch) in enumerate(cells):
        fw = min(cw * 0.78, ch * 0.62 / 0.6667)
        cap = ch * 0.075 if cap is None else cap
        code = cs[i]
        r = ratio(code)
        fh = fw * r
        fx = cx + (cw - fw) / 2
        box_h = fw * 0.6667
        fy = cy + ch * 0.06 + (box_h - fh) / 2 if fh <= box_h else cy + ch * 0.06
        if fh > box_h:                  # tall flags (Nepal, Switzerland) fit the box height
            fw2 = box_h / r
            fx = cx + (cw - fw2) / 2
            _flag_box(doc, f"Flags", code, fx, fy, fw2, border="#D3D6DB")
        else:
            _flag_box(doc, f"Flags", code, fx, fy, fw, border="#D3D6DB")
        _label(doc, "Names", info(code)[0].split(" (")[0], cx + cw / 2, cy + ch * 0.06 + box_h + cap * 1.1, cap, cw * 0.92, "#2A2E35")
    title = rng.choice([f"Flags of {label} Vector Set, {n} National Flags With Country Names",
                        f"Set of {n} Flags of {label}, Official Colors and Proportions With Names",
                        f"{label.replace('the ', '').title() if label.startswith('the ') else label} Country Flags Collection, {n} Flat Vector Flags With Names"])
    tags = ["flags", "flag set", "flags of the world", "country flags", label.replace("the ", "").lower(), "collection", "names",
            "international", "geography", "education", "travel"] + [info(c)[0].split(" (")[0].lower() for c in cs[:12]]
    return doc, _info("flag_set", f"flags of {label}", ["flags", "set"], tags, [], title,
                      [f"Flags of {label}", f"{label} Flags Set"], f"A set of {n} flags of {label} with country names.", key="icons")


def flag_round_set(rng, W, H, pal):
    n = rng.choice([12, 16, 20, 24, 30, 36])
    label, cs = _region_set(rng, n)
    cs = [c for c in cs if complexity(c) <= 500] or cs
    n = len(cs)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    names = rng.random() < 0.75
    cells = _cells(n, W, H, m * 0.05, m * 0.04, m * 0.05, 1.25 if names else 1.0)
    rim = rng.random() < 0.5
    cap = None
    for i, (cx, cy, cw, ch) in enumerate(cells):
        R = min(cw, ch / (1.25 if names else 1.0)) * 0.36
        cap = R * 0.32 if cap is None else cap
        x = cx + cw / 2
        y = cy + (R * 1.15 if names else ch / 2)
        code = cs[i]
        for s in clip(_cover(code, x, y, 2 * R, 2 * R), circle(x, y, R)):
            doc.add("Flags", s)
        doc.add("Flags", Shape(circle(x, y, R), stroke="#FFFFFF" if rim else "#D3D6DB", width=R * (0.07 if rim else 0.02)))
        if rim:
            doc.add("Flags", Shape(circle(x, y, R * 1.035), stroke="#C9CDD2", width=R * 0.015))
        if names:
            _label(doc, "Names", info(code)[0].split(" (")[0], x, y + R * 1.22, cap, cw * 0.92, "#2A2E35")
    title = rng.choice([f"Round Flags of {label} Icon Set, {n} Circle Country Flag Buttons",
                        f"Set of {n} Circular Flag Icons of {label}{' With Country Names' if names else ''}, Flat Vector",
                        f"{n} Round Country Flag Badges of {label}, Vector Icons Collection"])
    tags = ["round flags", "flag icons", "circle flags", "country flags", label.replace("the ", "").lower(), "buttons", "badges",
            "icon set", "language selection", "web", "app"] + [info(c)[0].split(" (")[0].lower() for c in cs[:10]]
    return doc, _info("flag_round_set", f"round flags of {label}", ["round flags", "icons"], tags, [], title,
                      [f"Round Flags of {label}", f"Round Flag Icons"], f"A set of {n} round flag icons of {label}.", key="icons")


def flag_bunting(rng, W, H, pal):
    single = rng.random() < 0.45
    if single:
        code = _pick(rng, maxc=250)
        cs = [code]
        label = info(code)[0].split(" (")[0]
    else:
        label, cs = _region_set(rng, 14)
        cs = [c for c in cs if complexity(c) <= 250] or ["US", "GB", "FR"]
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    rows = rng.choice([1, 2]) if H > W * 0.6 else 1
    n = rng.randint(8, 12)
    for row in range(rows):
        y0 = H * (0.2 if rows == 1 else 0.14 + row * 0.42)
        sag = H * rng.uniform(0.08, 0.14)
        xa, xb = W * 0.04, W * 0.96
        curve = lambda u: (xa + (xb - xa) * u, y0 + sag * 4 * u * (1 - u))
        doc.add("String", Shape(smooth_open([curve(i / 30) for i in range(31)]), stroke="#5B5F66", width=m * 0.004))
        pw = (xb - xa) / n * 0.86
        for i in range(n):
            u = (i + 0.5) / n
            cx, cy = curve(u)
            ax, ay = curve(u - 0.43 / n)
            bx, by = curve(u + 0.43 / n)
            ang = math.atan2(by - ay, bx - ax)
            L = pw * 1.3
            tip = (cx - math.sin(ang) * L, cy + math.cos(ang) * L)
            tri = polygon([(ax, ay), (bx, by), tip])
            code = cs[(i + row * 3) % len(cs)]
            tx0, ty0, tx1, ty1 = tri.bbox()
            for s in clip(_cover(code, (tx0 + tx1) / 2, ty0 + (ty1 - ty0) * 0.45, tx1 - tx0, (ty1 - ty0) * 0.95), tri):
                doc.add(f"Pennants", s)
            doc.add("Pennants", Shape(tri, stroke="#D3D6DB", width=m * 0.0015))
    title = (rng.choice([f"{label} Flag Bunting Garland, Festive Pennant Decoration Vector",
                         f"Bunting With the Flag of {label}, Party Pennants on a String Vector Illustration"]) if single else
             rng.choice([f"Bunting Garland With Flags of {label}, International Pennants Vector Decoration",
                         f"Festive Flag Pennants of {label} on a String, Party Bunting Vector Illustration"]))
    tags = ["bunting", "garland", "pennants", "party decoration", "festival", "celebration", "string", "triangle flags",
            label.lower()] + ([f"{label.lower()} flag"] if single else ["international", "flags of the world"])
    return doc, _info("flag_bunting", f"{label} flag bunting", ["bunting", "pennants"], tags, [], title,
                      [f"{label} Flag Bunting", "Flag Bunting Garland"], f"A bunting garland of {label} flag pennants.")


# ------------------------------------------------------------------ historical American flags
RED, WHITE, BLUE = "#B22234", "#FFFFFF", "#3C3B6E"


def _stripes(add, x, y, w, h, n, first=RED, second=WHITE):
    add(Shape(rect(x, y, w, h), fill=second))
    sh = h / n
    for i in range(0, n, 2):
        add(Shape(rect(x, y + i * sh, w, sh), fill=first))


def _star(cx, cy, r, n=5, rot=-math.pi / 2, inner=None):
    if inner is None:
        inner = 0.382 if n == 5 else (0.5 if n == 6 else 0.45)
    return star(cx, cy, r, r * inner, n, rot)


def _union_1606(add, x, y, w, h):
    """The King's Colours (before 1801): St George's cross on St Andrew's saltire, as the Grand Union canton."""
    box = rect(x, y, w, h)
    add(Shape(box, fill="#012169"))
    d = math.hypot(w, h)
    sw = h * 0.2
    sal = [Shape(polygon([(x, y), (x + w, y + h)], closed=False), stroke=WHITE, width=sw, cap="butt"),
           Shape(polygon([(x + w, y), (x, y + h)], closed=False), stroke=WHITE, width=sw, cap="butt")]
    for s in clip(sal, box):
        add(s)
    add(Shape(rect(x + w / 2 - h / 6, y, h / 3, h), fill=WHITE))
    add(Shape(rect(x, y + h / 2 - h / 6, w, h / 3), fill=WHITE))
    add(Shape(rect(x + w / 2 - h / 10, y, h / 5, h), fill="#C8102E"))
    add(Shape(rect(x, y + h / 2 - h / 10, w, h / 5), fill="#C8102E"))


def _us_base(add, x, y, w, h, n_stripes=13, canton_rows=7):
    _stripes(add, x, y, w, h, n_stripes)
    ch = h * canton_rows / n_stripes
    cw = h * 0.76 * 13 / 13
    add(Shape(rect(x, y, cw, ch), fill=BLUE))
    return cw, ch


def us_betsy_ross(add, x, y, w, h):
    cw, ch = _us_base(add, x, y, w, h)
    R = ch * 0.34
    for i in range(13):
        a = -math.pi / 2 + math.tau * i / 13
        add(Shape(_star(x + cw / 2 + R * math.cos(a), y + ch / 2 + R * math.sin(a), ch * 0.075, rot=a), fill=WHITE))


def us_cowpens(add, x, y, w, h):
    cw, ch = _us_base(add, x, y, w, h)
    R = ch * 0.34
    for i in range(12):
        a = -math.pi / 2 + math.tau * i / 12
        add(Shape(_star(x + cw / 2 + R * math.cos(a), y + ch / 2 + R * math.sin(a), ch * 0.07), fill=WHITE))
    add(Shape(_star(x + cw / 2, y + ch / 2, ch * 0.09), fill=WHITE))


def us_hopkinson(add, x, y, w, h):
    cw, ch = _us_base(add, x, y, w, h)
    rows = [3, 2, 3, 2, 3]
    for r, k in enumerate(rows):
        yy = y + ch * (r + 0.5) / 5
        for j in range(k):
            xx = x + cw * ((j * 2 + (0 if k == 3 else 1)) + 0.5) / 5.5 + cw * 0.04
            add(Shape(_star(xx, yy, ch * 0.075, 6, rot=-math.pi / 2), fill=WHITE))


def us_grid(add, x, y, w, h, rows, cols):
    cw, ch = _us_base(add, x, y, w, h)
    r = ch * 0.055
    for i in range(rows):
        for j in range(cols):
            add(Shape(_star(x + cw * (j + 0.5) / cols, y + ch * (i + 0.5) / rows, r), fill=WHITE))


def us_48(add, x, y, w, h):
    us_grid(add, x, y, w, h, 6, 8)


def us_49(add, x, y, w, h):
    cw, ch = _us_base(add, x, y, w, h)
    r = ch * 0.05
    for i in range(7):
        for j in range(7):
            xx = x + cw * (j * 2 + (i % 2) + 1) / 16
            yy = y + ch * (i + 0.5) / 7
            add(Shape(_star(xx, yy, r), fill=WHITE))


def us_15(add, x, y, w, h):
    _stripes(add, x, y, w, h, 15)
    ch = h * 8 / 15
    cw = h * 0.76
    add(Shape(rect(x, y, cw, ch), fill=BLUE))
    for i in range(5):
        for j in range(3):
            xx = x + cw * (j * 2 + (1 if i % 2 else 0) + 0.75) / 6.5
            yy = y + ch * (i + 0.5) / 5
            add(Shape(_star(xx, yy, ch * 0.065), fill=WHITE))


def us_grand_union(add, x, y, w, h):
    _stripes(add, x, y, w, h, 13)
    _union_1606(add, x, y, h * 0.9, h * 7 / 13)


def us_bennington(add, x, y, w, h, text):
    _stripes(add, x, y, w, h, 13, first=WHITE, second=RED)
    ch = h * 9 / 13
    cw = h * 0.85
    add(Shape(rect(x, y, cw, ch), fill=BLUE))
    R = cw * 0.36
    ccx, ccy = x + cw / 2, y + ch * 0.62
    for i in range(11):
        a = math.pi + math.pi * (i + 0.5) / 11
        add(Shape(_star(ccx + R * math.cos(a), ccy + R * math.sin(a) * 1.05, ch * 0.045, 7, inner=0.45), fill=WHITE))
    add(Shape(_star(x + cw * 0.1, y + ch * 0.1, ch * 0.045, 7, inner=0.45), fill=WHITE))
    add(Shape(_star(x + cw * 0.9, y + ch * 0.1, ch * 0.045, 7, inner=0.45), fill=WHITE))
    text("76", ccx, ccy + ch * 0.02, ch * 0.2, cw * 0.4, WHITE, "playfair")


# ---- the rattlesnake
SNAKE = dict(body="#D9A72B", dark="#6B4E12", line="#1E1A10", belly="#F0CF6A", mouth="#C8263A", tongue="#B0102A")


def _tube_pieces(pts, widths, per=7):
    """Left and right edges of a body following pts, cut into overlapping pieces drawn tail to head, so a coil
    passing over another part of the body hides it."""
    left, right = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = widths[i] / 2
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    out = []
    for s in range(0, n - 1, per):
        e = min(n - 1, s + per + 1)
        out.append((list(range(s, e + 1)), left, right))
    return out


def _snake_body(add, pts, widths, lw, C, marks=True):
    for idx, left, right in _tube_pieces(pts, widths):
        L = [left[i] for i in idx]
        R = [right[i] for i in idx]
        add(Shape(polygon(L + R[::-1]), fill=C["body"]))
        if marks:                                      # diamond markings along the back
            for i in idx[:-1]:
                if i % 4 == 0 and 3 < i < len(pts) - 4:
                    (x, y), (lx, ly), (rx, ry) = pts[i], left[i], right[i]
                    j = min(len(pts) - 1, i + 2)
                    fx, fy = pts[j][0] - x, pts[j][1] - y
                    d = [(x + (lx - x) * 0.55, y + (ly - y) * 0.55), (x + fx * 0.5, y + fy * 0.5),
                         (x + (rx - x) * 0.55, y + (ry - y) * 0.55), (x - fx * 0.5, y - fy * 0.5)]
                    add(Shape(polygon(d), fill=C["dark"]))
        add(Shape(polygon(R, closed=False), stroke=C["line"], width=lw * 0.8, cap="round"))
        add(Shape(polygon(L, closed=False), stroke=C["line"], width=lw, cap="round"))


def _snake_head(add, hx, hy, S, facing, lw, C):
    """Open-mouthed head at (hx, hy) (where the neck joins), facing -1 (left) or 1 (right)."""
    f = facing
    P = lambda dx, dy: (hx - f * dx * S, hy + dy * S)
    add(Shape(polygon([P(0.0, 0.03), P(-0.17, 0.01), P(-0.2, 0.12), P(-0.03, 0.075)]), fill=C["mouth"], stroke=C["line"], width=lw * 0.7))
    for fx in (-0.155, -0.06):                         # fangs
        add(Shape(polygon([P(fx, 0.012), P(fx + 0.014, 0.012), P(fx + 0.004, 0.055)]), fill="#FFFFFF", stroke=C["line"], width=lw * 0.4))
    tongue = [P(-0.1, 0.06), P(-0.26, 0.07), P(-0.3, 0.045), P(-0.27, 0.075), P(-0.31, 0.1), P(-0.26, 0.082), P(-0.1, 0.072)]
    add(Shape(polygon(tongue), fill=C["tongue"], stroke=C["line"], width=lw * 0.35))
    jaw = [P(0.03, 0.03), P(-0.04, 0.085), P(-0.2, 0.135), P(-0.215, 0.12), P(-0.17, 0.095), P(-0.03, 0.055)]
    add(Shape(smooth_closed(jaw), fill=C["body"], stroke=C["line"], width=lw))
    head = [P(0.05, 0.05), P(0.04, -0.06), P(-0.05, -0.095), P(-0.15, -0.075), P(-0.22, -0.035), P(-0.235, 0.0),
            P(-0.2, 0.02), P(-0.1, 0.018), P(-0.02, 0.04)]
    add(Shape(smooth_closed(head), fill=C["body"], stroke=C["line"], width=lw))
    add(Shape(smooth_open([P(-0.16, -0.055), P(-0.1, -0.075), P(-0.03, -0.06)]), stroke=C["line"], width=lw * 0.6))
    add(Shape(circle(*P(-0.11, -0.04), S * 0.017), fill=C["line"]))
    add(Shape(circle(*P(-0.113, -0.045), S * 0.005), fill="#FFFFFF"))


def _rattle(add, x, y, ang, S, lw, C, n=13):
    """13 rattle segments from the tail end, getting smaller."""
    d = 0
    for i in range(n):
        s = S * 0.034 * (1 - i / (n * 1.35))
        cx, cy = x + math.cos(ang) * d, y + math.sin(ang) * d
        add(Shape(ellipse(cx, cy, s * 0.75, s, rot=ang + math.pi / 2), fill=C["belly"], stroke=C["line"], width=lw * 0.5))
        d += s * 1.05


def coiled_snake(add, cx, cy, S, lw, C=SNAKE, facing=-1):
    """A Gadsden-style coiled timber rattlesnake: three coils rising, the head raised and facing the hoist (facing=-1:
    left), mouth open with fangs and tongue, thirteen rattles. cx, cy is the middle of the bottom coil; S its width."""
    f = facing
    pts, wid = [], []
    turns = 2.45
    N = 150
    for i in range(N + 1):
        t = i / N
        th = math.tau * turns * t
        r = 0.5 - 0.2 * t
        x = cx - f * r * math.cos(th) * S
        y = cy + (r * 0.4 * math.sin(th) - 0.34 * t) * S
        pts.append((x, y))
        wid.append(S * (0.025 + 0.1 * min(1, t / 0.12)) * (1 - 0.18 * t))
    ex, ey = pts[-1]
    neck = [(ex, ey), (cx - f * 0.02 * S, cy - 0.58 * S), (cx + f * 0.06 * S, cy - 0.74 * S), (cx - f * 0.04 * S, cy - 0.86 * S),
            (cx - f * 0.16 * S, cy - 0.9 * S)]
    path = smooth_open(neck)
    from .fx import _polyline
    npts = _polyline(path, steps=10)[1:]
    for k, p in enumerate(npts):
        pts.append(p)
        wid.append(wid[N] * (1 - 0.05 * k / len(npts)))
    tx, ty = pts[0]
    ang = math.atan2(pts[0][1] - pts[2][1], pts[0][0] - pts[2][0]) - f * 0.9
    _rattle(add, tx, ty, ang, S, lw, C)
    _snake_body(add, pts, wid, lw, C)
    hx, hy = pts[-1]
    _snake_head(add, hx + f * S * 0.03, hy, S * 0.95, f, lw, C)


def _grass(add, cx, cy, w, h, rng):
    pts = [(cx - w / 2, cy + h * 0.25)]
    n = 26
    for i in range(n + 1):
        x = cx - w / 2 + w * i / n
        pts.append((x, cy - h * rng.uniform(0.4, 1.0) * (1 - abs(i / n - 0.5) * 1.2)))
        if i < n:
            pts.append((x + w / n * 0.5, cy + h * 0.05))
    pts.append((cx + w / 2, cy + h * 0.25))
    add(Shape(polygon(pts), fill="#3E8E2F"))
    add(Shape(ellipse(cx, cy + h * 0.22, w * 0.5, h * 0.18), fill="#2F6F23"))


def us_gadsden(add, x, y, w, h, text, rng):
    add(Shape(rect(x, y, w, h), fill="#F6C915"))
    S = h * 0.5
    cx, cy = x + w / 2 + S * 0.05, y + h * 0.6
    lw = h * 0.006
    _grass(add, cx, cy + S * 0.2, S * 1.15, S * 0.12, rng)
    coiled_snake(add, cx, cy, S, lw)
    text("DONT TREAD ON ME", x + w / 2, y + h * 0.88, h * 0.075, w * 0.86, "#111111", "playfair")


def us_culpeper(add, x, y, w, h, text, rng):
    add(Shape(rect(x, y, w, h), fill="#FFFFFF"))
    S = h * 0.36
    cx, cy = x + w / 2 + S * 0.05, y + h * 0.69
    coiled_snake(add, cx, cy, S, h * 0.005, dict(SNAKE, body="#B88A3A", dark="#5A3E14"))
    text("THE CULPEPER MINUTE MEN", x + w / 2, y + h * 0.085, h * 0.05, w * 0.8, "#111111", "playfair")
    text("LIBERTY OR DEATH", x + w * 0.5, y + h * 0.185, h * 0.05, w * 0.8, "#111111", "playfair")
    text("DONT TREAD ON ME", x + w / 2, y + h * 0.91, h * 0.06, w * 0.8, "#111111", "playfair")


def us_navy_jack(add, x, y, w, h, text, rng):
    _stripes(add, x, y, w, h, 13)
    S = h * 0.55
    pts, wid = [], []
    N = 140
    for i in range(N + 1):
        t = i / N
        xx = x + w * (0.1 + 0.72 * t)
        yy = y + h * (0.62 - 0.22 * t) + h * 0.09 * math.sin(math.tau * 2.1 * t)
        pts.append((xx, yy))
        wid.append(h * (0.012 + 0.05 * min(1, t / 0.12)))
    lw = h * 0.005
    C = dict(SNAKE, body="#C99A3B", dark="#5A3E14")
    _rattle(add, pts[0][0], pts[0][1], math.atan2(pts[0][1] - pts[2][1], pts[0][0] - pts[2][0]), S, lw, C)
    _snake_body(add, pts, wid, lw, C)
    hx, hy = pts[-1]
    _snake_head(add, hx - S * 0.0, hy, S * 0.5, 1, lw, C)
    text("DONT TREAD ON ME", x + w / 2, y + h * 0.885, h * 0.06, w * 0.7, "#111111", "playfair")


def _pine(add, cx, base, H, rng):
    add(Shape(rect(cx - H * 0.025, base - H * 0.2, H * 0.05, H * 0.2), fill="#6B4A2B"))
    tiers = 7
    for i in range(tiers):
        t = i / (tiers - 1)
        yb = base - H * (0.16 + 0.8 * t)
        hw = H * (0.36 - 0.29 * t)
        th = H * 0.22
        pts = [(cx - hw, yb)]
        k = 7
        for j in range(1, k):
            u = j / k
            pts.append((cx - hw + 2 * hw * u, yb + (H * 0.025 if j % 2 else -H * 0.01)))
        pts += [(cx + hw, yb), (cx + hw * 0.25, yb - th * 0.6), (cx, yb - th), (cx - hw * 0.25, yb - th * 0.6)]
        add(Shape(polygon(pts), fill="#2E6B2F" if i % 2 == 0 else "#3A7D3A"))


def us_pine_tree(add, x, y, w, h, text, rng):
    add(Shape(rect(x, y, w, h), fill="#FFFFFF"))
    text("AN APPEAL TO HEAVEN", x + w / 2, y + h * 0.13, h * 0.07, w * 0.86, "#111111", "playfair")
    _pine(add, x + w / 2, y + h * 0.93, h * 0.56, rng)


def us_moultrie(add, x, y, w, h, text, rng):
    add(Shape(rect(x, y, w, h), fill="#1F3C88"))
    R = h * 0.2
    cx, cy = x + w * 0.2, y + h * 0.3
    outer = [(cx + R * math.cos(a), cy + R * math.sin(a)) for a in (math.radians(d) for d in range(-30, 211, 4))]
    R2 = R * 0.82
    c2 = (cx + R * 0.05, cy - R * 0.32)
    inner = [(c2[0] + R2 * math.cos(a), c2[1] + R2 * math.sin(a)) for a in (math.radians(d) for d in range(196, -17, -4))]
    add(Shape(polygon(outer + inner), fill="#FFFFFF"))
    text("LIBERTY", cx + R * 0.03, cy - R * 0.08, R * 0.2, R * 0.95, "#FFFFFF", "playfair")


def us_dont_give_up(add, x, y, w, h, text, rng):
    add(Shape(rect(x, y, w, h), fill="#1B2A4E"))
    text("DONT GIVE UP", x + w / 2, y + h * 0.35, h * 0.2, w * 0.86, "#FFFFFF", "bebas")
    text("THE SHIP", x + w / 2, y + h * 0.66, h * 0.2, w * 0.86, "#FFFFFF", "bebas")


def us_sons_of_liberty(add, x, y, w, h):
    add(Shape(rect(x, y, w, h), fill=WHITE))
    for i in range(0, 9, 2):
        add(Shape(rect(x + w * i / 9, y, w / 9 + 0.01, h), fill=RED))


HISTORIC = {
    # key: (name, ratio h/w, drawer, needs text/rng, tags, year)
    "gadsden": ("Gadsden Flag", 2 / 3, us_gadsden, True, ["gadsden flag", "dont tread on me", "rattlesnake", "snake", "liberty", "revolution", "1775", "yellow flag"], "1775"),
    "culpeper": ("Culpeper Minutemen Flag", 2 / 3, us_culpeper, True, ["culpeper flag", "dont tread on me", "liberty or death", "rattlesnake", "minutemen", "virginia", "revolution", "1775"], "1775"),
    "navy_jack": ("First Navy Jack", 2 / 3, us_navy_jack, True, ["first navy jack", "dont tread on me", "rattlesnake", "navy", "stripes", "naval jack", "revolution"], "1775"),
    "betsy_ross": ("Betsy Ross Flag", 10 / 19, us_betsy_ross, False, ["betsy ross flag", "13 stars", "thirteen colonies", "colonial", "1777", "stars and stripes"], "1777"),
    "hopkinson": ("Francis Hopkinson Flag", 10 / 19, us_hopkinson, False, ["hopkinson flag", "13 stars", "thirteen colonies", "colonial", "1777", "stars and stripes"], "1777"),
    "cowpens": ("Cowpens Flag", 10 / 19, us_cowpens, False, ["cowpens flag", "13 stars", "thirteen colonies", "battle of cowpens", "1781"], "1781"),
    "grand_union": ("Grand Union Flag", 10 / 19, us_grand_union, False, ["grand union flag", "continental colors", "union jack", "1775", "colonies", "first flag"], "1775"),
    "bennington": ("Bennington Flag", 10 / 19, us_bennington, "text", ["bennington flag", "76", "1776", "spirit of 76", "13 stars", "seven pointed stars"], "1776"),
    "star_spangled": ("Star-Spangled Banner Flag", 10 / 19, us_15, False, ["star spangled banner", "15 stars", "15 stripes", "fort mchenry", "1795", "war of 1812"], "1795"),
    "us48": ("48-Star American Flag", 10 / 19, us_48, False, ["48 star flag", "1912", "old glory", "world war 2", "vintage american flag"], "1912"),
    "us49": ("49-Star American Flag", 10 / 19, us_49, False, ["49 star flag", "1959", "alaska", "vintage american flag"], "1959"),
    "pine_tree": ("Pine Tree Flag (An Appeal to Heaven)", 2 / 3, us_pine_tree, True, ["pine tree flag", "an appeal to heaven", "washington cruisers", "pine", "revolution", "1775"], "1775"),
    "moultrie": ("Moultrie Liberty Flag", 2 / 3, us_moultrie, True, ["moultrie flag", "liberty flag", "crescent", "south carolina", "fort moultrie", "1776"], "1776"),
    "dont_give_up": ("Don't Give Up the Ship Flag", 2 / 3, us_dont_give_up, True, ["dont give up the ship", "perry flag", "navy", "war of 1812", "lake erie", "1813"], "1813"),
    "sons_of_liberty": ("Sons of Liberty Flag", 2 / 3, us_sons_of_liberty, False, ["sons of liberty", "rebellious stripes", "nine stripes", "boston", "1765"], "1765"),
}


def draw_historic(doc, layer, key, x, y, w, rng):
    name, r, fn, extra, tags, yr = HISTORIC[key]
    h = w * r
    add = lambda s: doc.add(layer, s)

    def text(s, cx, cy, cap, maxw, col, font):
        _text(doc, layer, s, cx, cy, cap, maxw, col, font)

    if extra is True:
        fn(add, x, y, w, h, text, rng)
    elif extra == "text":
        fn(add, x, y, w, h, text)
    else:
        fn(add, x, y, w, h)
    return h


DATA_HISTORIC = {"H-TXR": ["republic of texas", "burnet flag", "lone star", "texas history", "1836"],
                 "H-TXN": ["texas navy", "texas naval ensign", "lone star", "republic of texas", "1836"],
                 "H-BEAR": ["bear flag", "bear flag revolt", "california republic", "1846", "california history"],
                 "H-CALS": ["california lone star flag", "1836", "california history", "lone star"],
                 "H-VTR": ["vermont republic", "green mountain boys", "vermont history", "revolution", "1777"]}


def _data_historic(rng, W, H, code):
    n = info(code)[0]
    doc = Doc(W, H, "#FFFFFF")
    r = ratio(code)
    w = min(W * 0.86, H * 0.86 / r)
    _flag_box(doc, "Flag", code, (W - w) / 2, (H - w * r) / 2, w)
    title = rng.choice([f"{n} Flag, Historical American Flag Vector Illustration Isolated on White",
                        f"Historic {n} Flag, Flat Vector Reproduction"])
    return doc, _info("us_historic", n.lower(), ["historical flag", "american flag"],
                      DATA_HISTORIC[code] + ["historical flag", "history", "america", "usa", "vintage", "state history"],
                      _colours(code), title, [n, f"Historic {n}"], f"The {n}, a historical American flag.")


def us_historic(rng, W, H, pal):
    if rng.random() < 0.25:
        return _data_historic(rng, W, H, rng.choice(sorted(DATA_HISTORIC)))
    key = rng.choice(list(HISTORIC))
    name, r, fn, extra, tags, yr = HISTORIC[key]
    doc = Doc(W, H, "#FFFFFF")
    w = min(W * 0.86, H * 0.86 / r)
    h = w * r
    x, y = (W - w) / 2, (H - h) / 2
    draw_historic(doc, "Flag", key, x, y, w, rng)
    if key in ("culpeper", "pine_tree"):
        doc.add("Flag", Shape(rect(x, y, w, h), stroke="#C9CDD2", width=w * 0.002))
    title = rng.choice([f"{name}, Historical American Flag Vector Illustration Isolated on White",
                        f"Historic {name} of the United States, Flat Vector Reproduction",
                        f"{name} ({yr}), American Revolution Era Flag Vector" if int(yr) < 1800 else f"{name} ({yr}), Vintage United States Flag Vector"])
    return doc, _info("us_historic", name.lower(), ["historical flag", "american flag"],
                      tags + ["american flag", "usa", "united states", "historical flag", "history", "america", "patriotic", "4th of july", "independence day", "vintage", "colonial"],
                      ["#B22234", "#FFFFFF", "#3C3B6E"] if key not in ("gadsden",) else ["#F6C915", "#111111"], title,
                      [name, f"Historic {name}"], f"The {name}, a historical American flag.")


EVOLUTION = [("grand_union", "Grand Union Flag", "1775-1777"), ("betsy_ross", "Betsy Ross Flag", "1777-1795"),
             ("star_spangled", "15 Stars, 15 Stripes", "1795-1818"), ("us48", "48 Stars", "1912-1959"),
             ("us49", "49 Stars", "1959-1960"), ("US", "50 Stars", "1960-Present")]


def us_evolution(rng, W, H, pal):
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    head = rng.random() < 0.6
    top = m * (0.14 if head else 0.05)
    if head:
        _text(doc, "Title", "EVOLUTION OF THE AMERICAN FLAG", W / 2, m * 0.075, m * 0.042, W * 0.88, "#1E2430", "bebas")
    cells = _cells(len(EVOLUTION), W, H, top, m * 0.04, m * 0.05, 0.82)
    cap = None
    for i, (cx, cy, cw, ch) in enumerate(cells):
        key, label, yrs = EVOLUTION[i]
        fw = min(cw * 0.82, ch * 0.5 * 19 / 10)
        cap = cap or ch * 0.06
        fx = cx + (cw - fw) / 2
        fy = cy + ch * 0.06
        if key == "US":
            fh = _flag_box(doc, "Flags", "US", fx, fy, fw, border=False)
        else:
            fh = draw_historic(doc, "Flags", key, fx, fy, fw, rng)
        _text(doc, "Names", label, cx + cw / 2, fy + fh + cap * 1.7, cap, cw * 0.9, "#1E2430")
        _text(doc, "Names", yrs, cx + cw / 2, fy + fh + cap * 3.6, cap * 0.85, cw * 0.9, "#6B7280", "montserrat")
    title = rng.choice(["Evolution of the American Flag Vector Set, Historical US Flags With Years",
                        "History of the United States Flag, From the Grand Union to 50 Stars, Vector Infographic",
                        "American Flag Through History, Six Historical US Flags With Dates Vector"])
    return doc, _info("us_evolution", "evolution of the american flag", ["american flag", "history"],
                      ["american flag history", "evolution", "us flag", "historical flags", "betsy ross", "grand union", "48 stars",
                       "50 stars", "timeline", "education", "usa", "united states", "america", "4th of july", "stars and stripes"],
                      ["#B22234", "#FFFFFF", "#3C3B6E"], title, ["Evolution of the US Flag", "American Flag History"],
                      "Six historical flags of the United States with their years.", key="infographic")


# ------------------------------------------------------------------ nautical signal flags
SR, SY, SB, SK, SW = "#D7262E", "#FFD100", "#0F4C9C", "#111111", "#FFFFFF"
NATO = ["Alfa", "Bravo", "Charlie", "Delta", "Echo", "Foxtrot", "Golf", "Hotel", "India", "Juliett", "Kilo", "Lima", "Mike",
        "November", "Oscar", "Papa", "Quebec", "Romeo", "Sierra", "Tango", "Uniform", "Victor", "Whiskey", "X-ray", "Yankee", "Zulu"]


def signal_flag(add, letter, x, y, w, h):
    """One international code of signals flag in the box (x, y, w, h)."""
    R = lambda a, b, c, d, col: add(Shape(rect(x + a * w, y + b * h, c * w, d * h), fill=col))
    P = lambda pts, col: add(Shape(polygon([(x + a * w, y + b * h) for a, b in pts]), fill=col))
    box = rect(x, y, w, h)
    if letter in "AB":
        outline = polygon([(x, y), (x + w, y), (x + w * 0.72, y + h / 2), (x + w, y + h), (x, y + h)])
        if letter == "A":
            add(Shape(outline, fill=SB))
            R(0, 0, 0.5, 1, SW)
        else:
            add(Shape(outline, fill=SR))
        add(Shape(outline, stroke="#9AA0A8", width=w * 0.01))
        return
    if letter == "C":
        for i, c in enumerate([SB, SW, SR, SW, SB]):
            R(0, i / 5, 1, 0.2001, c)
    elif letter == "D":
        R(0, 0, 1, 1, SY); R(0, 0.25, 1, 0.5, SB)
    elif letter == "E":
        R(0, 0, 1, 0.5, SB); R(0, 0.5, 1, 0.5, SR)
    elif letter == "F":
        R(0, 0, 1, 1, SW); P([(0.5, 0), (1, 0.5), (0.5, 1), (0, 0.5)], SR)
    elif letter == "G":
        for i in range(6):
            R(i / 6, 0, 1 / 6 + 0.001, 1, SY if i % 2 == 0 else SB)
    elif letter == "H":
        R(0, 0, 0.5, 1, SW); R(0.5, 0, 0.5, 1, SR)
    elif letter == "I":
        R(0, 0, 1, 1, SY); add(Shape(circle(x + w / 2, y + h / 2, min(w, h) * 0.25), fill=SK))
    elif letter == "J":
        R(0, 0, 1, 1, SB); R(0, 1 / 3, 1, 1 / 3, SW)
    elif letter == "K":
        R(0, 0, 0.5, 1, SY); R(0.5, 0, 0.5, 1, SB)
    elif letter == "L":
        R(0, 0, 0.5, 0.5, SY); R(0.5, 0, 0.5, 0.5, SK); R(0, 0.5, 0.5, 0.5, SK); R(0.5, 0.5, 0.5, 0.5, SY)
    elif letter == "M":
        R(0, 0, 1, 1, SB)
        for s in clip([Shape(polygon([(x, y), (x + w, y + h)], closed=False), stroke=SW, width=h * 0.2, cap="square"),
                       Shape(polygon([(x + w, y), (x, y + h)], closed=False), stroke=SW, width=h * 0.2, cap="square")], box):
            add(s)
    elif letter == "N":
        for i in range(4):
            for j in range(4):
                R(j / 4, i / 4, 0.2501, 0.2501, SB if (i + j) % 2 == 0 else SW)
    elif letter == "O":
        P([(0, 0), (1, 0), (1, 1)], SR); P([(0, 0), (1, 1), (0, 1)], SY)
    elif letter == "P":
        R(0, 0, 1, 1, SB); R(1 / 3, 1 / 3, 1 / 3, 1 / 3, SW)
    elif letter == "Q":
        R(0, 0, 1, 1, SY)
    elif letter == "R":
        R(0, 0, 1, 1, SR); R(0.42, 0, 0.16, 1, SY); R(0, 0.4, 1, 0.2, SY)
    elif letter == "S":
        R(0, 0, 1, 1, SW); R(1 / 3, 1 / 3, 1 / 3, 1 / 3, SB)
    elif letter == "T":
        R(0, 0, 1 / 3 + 0.001, 1, SR); R(1 / 3, 0, 1 / 3 + 0.001, 1, SW); R(2 / 3, 0, 1 / 3, 1, SB)
    elif letter == "U":
        R(0, 0, 0.5, 0.5, SR); R(0.5, 0, 0.5, 0.5, SW); R(0, 0.5, 0.5, 0.5, SW); R(0.5, 0.5, 0.5, 0.5, SR)
    elif letter == "V":
        R(0, 0, 1, 1, SW)
        for s in clip([Shape(polygon([(x, y), (x + w, y + h)], closed=False), stroke=SR, width=h * 0.2, cap="square"),
                       Shape(polygon([(x + w, y), (x, y + h)], closed=False), stroke=SR, width=h * 0.2, cap="square")], box):
            add(s)
    elif letter == "W":
        R(0, 0, 1, 1, SB); R(1 / 6, 1 / 6, 2 / 3, 2 / 3, SW); R(1 / 3, 1 / 3, 1 / 3, 1 / 3, SR)
    elif letter == "X":
        R(0, 0, 1, 1, SW); R(0.42, 0, 0.16, 1, SB); R(0, 0.4, 1, 0.2, SB)
    elif letter == "Y":
        R(0, 0, 1, 1, SY)
        bands = []
        for k in range(-3, 3):
            o = k * 0.4
            bands.append(Shape(polygon([(x + (o - 0.1) * w, y), (x + (o + 0.1) * w, y), (x + (o + 1.1) * w, y + h), (x + (o + 0.9) * w, y + h)]), fill=SR))
        for s in clip(bands, box):
            add(s)
    elif letter == "Z":
        P([(0, 0), (1, 0), (0.5, 0.5)], SY); P([(1, 0), (1, 1), (0.5, 0.5)], SB)
        P([(1, 1), (0, 1), (0.5, 0.5)], SR); P([(0, 1), (0, 0), (0.5, 0.5)], SK)
    add(Shape(box, stroke="#9AA0A8", width=w * 0.01, join="miter"))


def signal_flags(rng, W, H, pal):
    doc = Doc(W, H, rng.choice(["#FFFFFF", "#FFFFFF", "#F3F6FA"]))
    m = min(W, H)
    words = rng.random() < 0.6
    cells = _cells(26, W, H, m * 0.05, m * 0.04, m * 0.05, 1.3 if words else 1.15)
    cap = None
    for i, (cx, cy, cw, ch) in enumerate(cells):
        L = chr(65 + i)
        fw = min(cw * 0.7, ch / (1.3 if words else 1.15) * 0.78)
        fh = fw * 0.85
        fx, fy = cx + (cw - fw) / 2, cy + ch * 0.04
        signal_flag(lambda s: doc.add("Flags", s), L, fx, fy, fw, fh)
        cap = cap or fw * 0.16
        _text(doc, "Letters", L, cx + cw / 2, fy + fh + cap * 1.25, cap, cw * 0.9, "#1E2430", "montserrat_bold")
        if words:
            _text(doc, "Letters", NATO[i], cx + cw / 2, fy + fh + cap * 2.75, cap * 0.75, cw * 0.92, "#6B7280", "montserrat")
    title = rng.choice(["Nautical Signal Flags Alphabet, International Maritime Code Flags A to Z Vector Set",
                        "International Code of Signals Flags With Letters" + (" and Phonetic Alphabet" if words else "") + ", Marine Vector Set",
                        "Set of 26 Nautical Flags From A to Z, Sailing Signal Flag Alphabet Vector"])
    return doc, _info("signal_flags", "nautical signal flags", ["signal flags", "nautical"],
                      ["nautical flags", "signal flags", "maritime", "international code of signals", "alphabet", "letters", "sailing",
                       "marine", "navy", "boat", "ship", "yacht", "sea", "communication", "phonetic alphabet", "nautical decor"],
                      [SR, SY, SB, SK], title, ["Nautical Signal Flags", "Signal Flag Alphabet"],
                      "The 26 international maritime signal flags from A to Z with their letters.", key="icons")


# ------------------------------------------------------------------ US state flags
STATE_LOOKS = {"flat": flag_exact, "waving": flag_waving, "round": flag_round, "heart": flag_heart, "grunge": flag_grunge}


def _state_tags(code):
    n = info(code)[0]
    nl = n.lower()
    return [f"{nl} flag", f"{nl} state flag", f"flag of {nl}", nl, "state flag", "us state", "united states", "usa", "america",
            "american", "patriotic", "state pride", "travel", "geography"]


def state_flag(rng, W, H, pal):
    code = rng.choice(state_codes())
    n = info(code)[0]
    look = rng.choice(["flat", "flat", "waving", "waving", "round", "heart", "grunge"])
    doc, inf = STATE_LOOKS[look](rng, W, H, pal, code=code)
    state = "" if code == "US-DC" else " State"
    titles = {"flat": [f"{n}{state} Flag, Official Colors and Proportions, Vector Illustration Isolated on White",
                       f"Flag of {n}, US{state} Flag Flat Vector With Accurate Proportions"],
              "waving": [f"Waving {n}{state} Flag, Fabric Folds Vector Illustration",
                         f"{n} Flag Waving in the Wind, United States{state} Flag Vector"],
              "round": [f"Round {n}{state} Flag Icon, Circle Button Vector",
                        f"{n} Flag Circle Badge, US{state} Icon for Web and Apps"],
              "heart": [f"Heart Shaped {n} Flag, Love {n} Vector Icon",
                        f"I Love {n}, Heart With the {n}{state} Flag Vector"],
              "grunge": [f"Grunge {n}{state} Flag, Distressed Vintage Texture Vector",
                         f"Worn {n} Flag With Scratches, Retro Grunge Vector"]}[look]
    extra = {"waving": ["waving flag", "waving", "wind", "fabric"], "round": ["round", "circle", "button", "badge", "icon"],
             "heart": ["heart", "love", "pride"], "grunge": ["grunge", "distressed", "vintage", "worn", "retro"]}.get(look, [])
    inf.update(style="state_flag", subject=f"{n} state flag", motifs=["state flag", f"{n.lower()} flag"],
               tags=_state_tags(code) + extra + ["flag", "banner", "symbol", "emblem"], must=[f"{n.lower()} flag", "flag"],
               title_parts=(rng.choice(titles), [f"{n} Flag", f"{n}{state} Flag"], f"The state flag of {n}."))
    return doc, inf


_STATE_RINGS = {}


def _state_rings(name):
    if name not in _STATE_RINGS:
        from . import geo10
        nm = "District of Columbia" if name.startswith("Washington") else name
        hit = next((x for x in geo10.states() if x[0] == "USA" and x[1] == nm), None)
        _STATE_RINGS[name] = None
        if hit:
            rings = hit[2]
            area = lambda r: abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2
            A = max(area(r) for r in rings)
            _STATE_RINGS[name] = [r for r in rings if len(r) > 3 and area(r) >= A * 0.01]
    return _STATE_RINGS[name]


def state_map(rng, W, H, pal):
    code = rng.choice([c for c in state_codes() if c not in ("US-DC", "US-RI")])
    n = info(code)[0]
    rings = _state_rings(n)
    if code == "US-HI":                          # the main islands only
        rings = [r for r in rings if min(p[0] for p in r) > -161]
    lat0 = sum(p[1] for r in rings for p in r) / sum(len(r) for r in rings)
    k = math.cos(math.radians(lat0))
    if code == "US-AK":                          # the Aleutians cross the date line
        rings = [r for r in rings if min(p[0] for p in r) > -170 and max(p[0] for p in r) < 0]
    pts = [[(x * k, -y) for x, y in r] for r in rings]
    x0 = min(p[0] for r in pts for p in r); x1 = max(p[0] for r in pts for p in r)
    y0 = min(p[1] for r in pts for p in r); y1 = max(p[1] for r in pts for p in r)
    doc = Doc(W, H, "#FFFFFF")
    label = rng.random() < 0.55
    sc = min(W * 0.84 / (x1 - x0), H * (0.72 if label else 0.84) / (y1 - y0))
    ox = W / 2 - (x0 + x1) / 2 * sc
    oy = (H * 0.45 if label else H / 2) - (y0 + y1) / 2 * sc
    p = Path()
    for r in pts:
        p.extend(polygon([(ox + x * sc, oy + y * sc) for x, y in r]))
    bx0, by0, bx1, by1 = p.bbox()
    doc.add("Shadow", Shape(p.map(lambda x, y: (x + W * 0.006, y + W * 0.009)), fill="#E1E3E7"))
    doc.add("Map", Shape(p, fill="#FFFFFF"))
    for sh in clip(_cover(code, (bx0 + bx1) / 2, (by0 + by1) / 2, bx1 - bx0, by1 - by0), p):
        doc.add("Map", sh)
    doc.add("Map", Shape(p, stroke="#3A3F47", width=min(W, H) * 0.0025))
    if label:
        _text(doc, "Label", n.upper(), W / 2, min(H * 0.93, by1 + (H - by1) / 2), min(W, H) * 0.045, W * 0.8, "#2A2E35", "bebas")
    title = rng.choice([f"Map of {n} Filled With the State Flag, US State Silhouette Vector",
                        f"{n} State Map With Flag Texture, Outline Vector Illustration",
                        f"{n} Flag Map, State Shape in Flag Colors Isolated on White"])
    return doc, _info("state_map", f"{n} flag map", ["map", "state flag"], _state_tags(code) + ["map", "state map", "silhouette", "outline", "border"],
                      _colours(code), title, [f"{n} Flag Map", f"Map of {n}"], f"The map of {n} filled with its state flag.")


def state_flags_set(rng, W, H, pal):
    cs = state_codes()
    if rng.random() < 0.4:
        rng.shuffle(cs)
        cs = cs[:rng.choice([9, 12])]
    cs = sorted(cs, key=lambda c: info(c)[0])
    n = len(cs)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    head = rng.random() < 0.5
    top = m * (0.13 if head else 0.05)
    if head:
        _text(doc, "Title", "US STATE FLAGS", W / 2, m * 0.07, m * 0.04, W * 0.86, "#1E2430", "bebas")
    cells = _cells(n, W, H, top, m * 0.04, m * 0.05, 0.92)
    cap = None
    for i, (cx, cy, cw, ch) in enumerate(cells):
        code = cs[i]
        box_w = min(cw * 0.78, ch * 0.62 / 0.6667)
        box_h = box_w * 0.6667
        cap = cap or ch * 0.075
        r = ratio(code)
        fw = box_w if box_w * r <= box_h else box_h / r
        fx, fy = cx + (cw - fw) / 2, cy + ch * 0.06 + (box_h - fw * r) / 2
        _flag_box(doc, "Flags", code, fx, fy, fw, border="#D3D6DB")
        _label(doc, "Names", info(code)[0], cx + cw / 2, cy + ch * 0.06 + box_h + cap * 1.1, cap, cw * 0.92, "#2A2E35")
    title = rng.choice([f"US State Flags Vector Set, {n} American State Flags With Names",
                        f"Set of {n} United States State Flags, Official Colors With State Names",
                        f"American State Flags Collection, {n} Flat Vector Flags of US States"])
    tags = ["state flags", "us states", "united states", "american states", "flags", "collection", "usa", "america", "geography",
            "education"] + [info(c)[0].lower() for c in cs[:12]]
    return doc, _info("state_flags_set", "us state flags", ["state flags", "set"], tags, [], title,
                      ["US State Flags", "American State Flags"], f"A set of {n} US state flags with names.", key="icons")


STYLES = {"flag_exact": "Country flag (official proportions)", "flag_waving": "Waving flag", "flag_round": "Round flag button",
          "flag_heart": "Flag heart", "flag_map": "Country map filled with flag", "flag_grunge": "Grunge distressed flag",
          "flag_set": "Flags set with names (region or world)", "flag_round_set": "Round flag icons set",
          "flag_bunting": "Flag bunting garland", "us_historic": "Historical American flags (Gadsden, Betsy Ross...)",
          "us_evolution": "Evolution of the American flag", "signal_flags": "Nautical signal flags A-Z",
          "state_flag": "US state flag (Texas, Alaska, Colorado...)", "state_map": "US state map filled with its flag",
          "state_flags_set": "US state flags set with names"}
GENERATORS = {"flag_exact": flag_exact, "flag_waving": flag_waving, "flag_round": flag_round, "flag_heart": flag_heart,
              "flag_map": flag_map, "flag_grunge": flag_grunge, "flag_set": flag_set, "flag_round_set": flag_round_set,
              "flag_bunting": flag_bunting, "us_historic": us_historic, "us_evolution": us_evolution, "signal_flags": signal_flags,
              "state_flag": state_flag, "state_map": state_map, "state_flags_set": state_flags_set}
