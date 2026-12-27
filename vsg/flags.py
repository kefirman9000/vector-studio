"""Flags of the world: accurate flags of 254 countries and territories, all US states and the states, provinces, regions and cities
of some countries (vsg/flagdata and flagdata2, converted once from public-domain Wikimedia Commons SVGs, official proportions and colours) and sellable variations of them, plus historical American
flags drawn here from their descriptions and nautical signal flags.

Styles:
- flag_exact: one flag at its official proportions, isolated on white
- flag_waving: a waving flag with soft folds, on a pole or free
- flag_round: a round flag button / badge
- flag_heart: a flag in a heart
- flag_map: a country's outline filled with its flag
- flag_set: a set of flags (a region, or the world) with country names
- flag_round_set: a set of round flag icons with names
- flag_bunting: a bunting garland of flag pennants
- us_historic: historical American flags (Gadsden, Culpeper, First Navy Jack, Betsy Ross, Grand Union, Bennington,
  Pine Tree, Moultrie, 15, 48 and 49 star flags...)
- us_evolution: the evolution of the American flag, with years
- signal_flags: the international maritime signal flags alphabet A to Z"""
import math

from .core import subpaths, Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, star, mix, shade, luminance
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
    """Countries and territories (not the flags of states, regions and cities, nor historical ones)."""
    return sorted(c for c in flagdata.table() if "-" not in c or c.split("-")[0] not in OTHERS)


def state_codes(group="US"):
    """The flags of a group: US states ("US"), Canadian provinces ("CA"), German states ("DE"), US cities ("CITY")..."""
    return sorted(c for c in flagdata.table() if c.startswith(group + "-"))


CA_TERRITORIES = {"CA-NT", "CA-NU", "CA-YT"}


def _g(sub, adj, plural, country, tags):
    return dict(sub=sub, adj=adj, plural=plural, country=country, tags=tags)


# prefix of the codes: what one is called, "German State" Flags, the lot of them, the country, tags
GROUPS = {"US": _g("State", "US State", "US States", "United States", ["us state", "united states", "usa", "america", "american"]),
          "CA": _g("Province", "Canadian Provincial", "Canadian Provinces and Territories", "Canada", ["canadian province", "canada", "canadian", "north america"]),
          "AU": _g("State", "Australian State", "Australian States and Territories", "Australia", ["australian state", "australia", "australian", "oceania"]),
          "DE": _g("State", "German State", "German States", "Germany", ["german state", "germany", "german", "bundesland", "europe"]),
          "ES": _g("Region", "Spanish Regional", "Spanish Regions", "Spain", ["spanish region", "spain", "spanish", "autonomous community", "europe"]),
          "FR": _g("Region", "French Regional", "French Regions", "France", ["french region", "france", "french", "historical region", "europe"]),
          "UK": _g("County", "English County", "English Counties", "England", ["english county", "england", "english", "united kingdom", "britain"]),
          "NL": _g("Province", "Dutch Provincial", "Dutch Provinces", "Netherlands", ["dutch province", "netherlands", "dutch", "holland", "europe"]),
          "JP": _g("Prefecture", "Japanese Prefecture", "Japanese Prefectures", "Japan", ["japanese prefecture", "japan", "japanese", "asia"]),
          "CH": _g("Canton", "Swiss Canton", "Swiss Cantons", "Switzerland", ["swiss canton", "switzerland", "swiss", "alps", "europe"]),
          "AT": _g("State", "Austrian State", "Austrian States", "Austria", ["austrian state", "austria", "austrian", "bundesland", "europe"]),
          "IT": _g("Region", "Italian Regional", "Italian Regions", "Italy", ["italian region", "italy", "italian", "europe"]),
          "BR": _g("State", "Brazilian State", "Brazilian States", "Brazil", ["brazilian state", "brazil", "brazilian", "south america"]),
          "PT": _g("Region", "Portuguese Regional", "Portuguese Autonomous Regions", "Portugal", ["portuguese region", "portugal", "portuguese", "atlantic islands", "europe"]),
          "CO": _g("Department", "Colombian Department", "Colombian Departments", "Colombia", ["colombian department", "colombia", "colombian", "south america"]),
          "CITY": _g("City", "US City", "US Cities", "United States", ["us city", "city flag", "american city", "united states", "usa"])}
OTHERS = set(GROUPS) | {"H", "X"}
# styles that show one flag, so that a whole collection can be made in them (see every())
ONE_FLAG = ["flag_sky", "flag_closeup", "flag_waving", "flag_exact", "flag_round", "flag_heart", "flag_shield", "flag_icon", "flag_pin", "flag_stamp",
            "flag_torn", "flag_halftone", "flag_pixel", "flag_lowpoly", "flag_bw"]


def every(groups=("",), twins=False):
    """The codes of all flags of some groups ("" = countries and territories), by name. twins: also flags that look just like
    another one (Réunion flies the French flag...), which stock sites turn down as duplicates."""
    out, seen = [], set()
    for g in groups:
        cs = codes() if g == "" else state_codes(g)
        for c in sorted(cs, key=lambda c: (c not in POPULAR, info(c)[0])):        # of two alike the better known stays
            looks = repr(flagdata.table()[c][4:])
            if twins or looks not in seen:
                seen.add(looks)
                out.append(c)
    return sorted(out, key=lambda c: (list(groups).index(group_of(c) or ""), info(c)[0]))




def group_of(code):
    """The group a flag is in ("US" for US-TX), or None for a country."""
    a, dash, _b = code.partition("-")
    return a if dash and a in GROUPS else None


def some_group(rng, least=1):
    """A group of states or regions, the best known more often."""
    have = [(g, w) for g, w in (("US", 40), ("CA", 13), ("AU", 8), ("DE", 8), ("JP", 9), ("CH", 7), ("BR", 7), ("IT", 4), ("ES", 4), ("AT", 3), ("FR", 2), ("UK", 4), ("NL", 4), ("CO", 3), ("CITY", 6), ("PT", 1))
            if len(state_codes(g)) >= least]
    return rng.choices([g for g, _w in have], [w for _g_, w in have])[0]


def sub_word(code):
    """'State', 'Province', 'County'... for the flag of a part of a country."""
    if code in CA_TERRITORIES or code in ("AU-ACT", "AU-NT"):
        return "Territory"
    return GROUPS[group_of(code) or "US"]["sub"]


# ------------------------------------------------------------------ national days
# (code, holiday, month, day or rule, first line, second line). Rules: ("last_mon", m) / ("first_mon", m).
# Only fixed, well established national holidays; moveable or disputed ones are left out.
HOLIDAYS = [
    ("US", "Independence Day", 7, 4, "Happy", None), ("US", "Flag Day", 6, 14, "Happy", None),
    ("US", "Memorial Day", 5, ("last_mon", 5), None, "Remember and Honor"), ("US", "Veterans Day", 11, 11, None, "Thank You for Your Service"),
    ("US", "Labor Day", 9, ("first_mon", 9), "Happy", None),
    ("CA", "Canada Day", 7, 1, "Happy", None), ("MX", "Independence Day", 9, 16, "Happy", None),
    ("BR", "Independence Day", 9, 7, "Happy", None), ("AR", "Independence Day", 7, 9, "Happy", None),
    ("AR", "May Revolution Day", 5, 25, "Happy", None), ("CL", "Independence Day", 9, 18, "Happy", None),
    ("CO", "Independence Day", 7, 20, "Happy", None), ("PE", "Independence Day", 7, 28, "Happy", None),
    ("VE", "Independence Day", 7, 5, "Happy", None), ("EC", "Independence Day", 8, 10, "Happy", None),
    ("UY", "Independence Day", 8, 25, "Happy", None), ("PY", "Independence Day", 5, 15, "Happy", None),
    ("BO", "Independence Day", 8, 6, "Happy", None), ("CR", "Independence Day", 9, 15, "Happy", None),
    ("GT", "Independence Day", 9, 15, "Happy", None), ("HN", "Independence Day", 9, 15, "Happy", None),
    ("SV", "Independence Day", 9, 15, "Happy", None), ("NI", "Independence Day", 9, 15, "Happy", None),
    ("PA", "Independence Day", 11, 3, "Happy", None), ("DO", "Independence Day", 2, 27, "Happy", None),
    ("JM", "Independence Day", 8, 6, "Happy", None), ("HT", "Independence Day", 1, 1, "Happy", None),
    ("TT", "Independence Day", 8, 31, "Happy", None), ("BB", "Independence Day", 11, 30, "Happy", None),
    ("BS", "Independence Day", 7, 10, "Happy", None),
    ("AU", "Australia Day", 1, 26, "Happy", None), ("NZ", "Waitangi Day", 2, 6, "Happy", None),
    ("FJ", "Fiji Day", 10, 10, "Happy", None), ("PG", "Independence Day", 9, 16, "Happy", None),
    ("IE", "St. Patrick's Day", 3, 17, "Happy", None), ("FR", "Bastille Day", 7, 14, "Happy", None),
    ("DE", "German Unity Day", 10, 3, "Happy", None), ("IT", "Republic Day", 6, 2, "Happy", None),
    ("ES", "National Day of Spain", 10, 12, "Happy", None), ("PT", "Portugal Day", 6, 10, "Happy", None),
    ("NL", "King's Day", 4, 27, "Happy", None), ("BE", "Belgian National Day", 7, 21, "Happy", None),
    ("CH", "Swiss National Day", 8, 1, "Happy", None), ("AT", "Austrian National Day", 10, 26, "Happy", None),
    ("PL", "Independence Day", 11, 11, "Happy", None), ("PL", "Constitution Day", 5, 3, "Happy", None),
    ("UA", "Independence Day", 8, 24, "Happy", None), ("RU", "Russia Day", 6, 12, "Happy", None),
    ("SE", "National Day of Sweden", 6, 6, "Happy", None), ("NO", "Constitution Day", 5, 17, "Happy", None),
    ("DK", "Constitution Day", 6, 5, "Happy", None), ("FI", "Independence Day", 12, 6, "Happy", None),
    ("IS", "National Day", 6, 17, "Happy", None), ("GR", "Independence Day", 3, 25, "Happy", None),
    ("TR", "Republic Day", 10, 29, "Happy", None), ("CZ", "Independence Day", 10, 28, "Happy", None),
    ("SK", "Constitution Day", 9, 1, "Happy", None), ("HU", "Saint Stephen's Day", 8, 20, "Happy", None),
    ("RO", "Great Union Day", 12, 1, "Happy", None), ("BG", "Liberation Day", 3, 3, "Happy", None),
    ("HR", "Statehood Day", 5, 30, "Happy", None), ("RS", "Statehood Day", 2, 15, "Happy", None),
    ("SI", "Statehood Day", 6, 25, "Happy", None), ("LT", "Independence Day", 2, 16, "Happy", None),
    ("LV", "Independence Day", 11, 18, "Happy", None), ("EE", "Independence Day", 2, 24, "Happy", None),
    ("MT", "Independence Day", 9, 21, "Happy", None), ("CY", "Independence Day", 10, 1, "Happy", None),
    ("LU", "National Day", 6, 23, "Happy", None), ("MC", "National Day", 11, 19, "Happy", None),
    ("MK", "Independence Day", 9, 8, "Happy", None), ("AL", "Independence Day", 11, 28, "Happy", None),
    ("MD", "Independence Day", 8, 27, "Happy", None), ("BY", "Independence Day", 7, 3, "Happy", None),
    ("GE", "Independence Day", 5, 26, "Happy", None), ("AM", "Independence Day", 9, 21, "Happy", None),
    ("UZ", "Independence Day", 9, 1, "Happy", None), ("EU", "Europe Day", 5, 9, "Happy", None),
    ("GB-SCT", "St. Andrew's Day", 11, 30, "Happy", None), ("GB-WLS", "St. David's Day", 3, 1, "Happy", None),
    ("GB-ENG", "St. George's Day", 4, 23, "Happy", None),
    ("IN", "Independence Day", 8, 15, "Happy", None), ("IN", "Republic Day", 1, 26, "Happy", None),
    ("PK", "Independence Day", 8, 14, "Happy", None), ("BD", "Independence Day", 3, 26, "Happy", None),
    ("LK", "Independence Day", 2, 4, "Happy", None), ("CN", "National Day", 10, 1, "Happy", None),
    ("JP", "National Foundation Day", 2, 11, None, None), ("KR", "Liberation Day", 8, 15, "Happy", None),
    ("PH", "Independence Day", 6, 12, "Happy", None), ("VN", "National Day", 9, 2, "Happy", None),
    ("ID", "Independence Day", 8, 17, "Happy", None), ("MY", "Merdeka Day", 8, 31, "Happy", None),
    ("SG", "National Day", 8, 9, "Happy", None),
    ("SA", "Saudi National Day", 9, 23, "Happy", None), ("AE", "UAE National Day", 12, 2, "Happy", None),
    ("QA", "Qatar National Day", 12, 18, "Happy", None), ("KW", "Kuwait National Day", 2, 25, "Happy", None),
    ("BH", "Bahrain National Day", 12, 16, "Happy", None), ("JO", "Independence Day", 5, 25, "Happy", None),
    ("LB", "Independence Day", 11, 22, "Happy", None), ("IQ", "National Day", 10, 3, "Happy", None),
    ("EG", "Revolution Day", 7, 23, "Happy", None), ("MA", "Throne Day", 7, 30, "Happy", None),
    ("DZ", "Independence Day", 7, 5, "Happy", None), ("TN", "Independence Day", 3, 20, "Happy", None),
    ("NG", "Independence Day", 10, 1, "Happy", None), ("GH", "Independence Day", 3, 6, "Happy", None),
    ("KE", "Jamhuri Day", 12, 12, "Happy", None), ("ZA", "Freedom Day", 4, 27, "Happy", None),
    ("UG", "Independence Day", 10, 9, "Happy", None), ("SN", "Independence Day", 4, 4, "Happy", None),
    ("CI", "Independence Day", 8, 7, "Happy", None), ("CM", "National Day", 5, 20, "Happy", None),
    ("ZW", "Independence Day", 4, 18, "Happy", None), ("ZM", "Independence Day", 10, 24, "Happy", None),
    ("US-TX", "Texas Independence Day", 3, 2, "Happy", None), ("CA-QC", "Quebec National Holiday", 6, 24, "Happy", None),
]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def holiday_date(h, year):
    import datetime
    code, name, mo, rule = h[:4]
    if isinstance(rule, int):
        return datetime.date(year, mo, rule)
    kind, m = rule
    if kind == "first_mon":
        d = datetime.date(year, m, 1)
        return d + datetime.timedelta(days=(0 - d.weekday()) % 7)
    d = datetime.date(year, m, 31 if m in (1, 3, 5, 7, 8, 10, 12) else 30)
    return d - datetime.timedelta(days=(d.weekday() - 0) % 7)


_TODAY = []


def _today():
    import datetime
    if not _TODAY:                                   # fixed for the whole run, so a seed draws the same design all day
        _TODAY.append(datetime.date.today())
    return _TODAY[0]


def next_date(h):
    t = _today()
    d = holiday_date(h, t.year)
    return d if d >= t else holiday_date(h, t.year + 1)


def upcoming(lo=12, hi=80):
    """Holidays coming up in lo..hi days: the window stock buyers shop in."""
    t = _today()
    return [h for h in HOLIDAYS if lo <= (next_date(h) - t).days <= hi and h[0] in flagdata.table()]


def holidays_of(code):
    return [h for h in HOLIDAYS if h[0] == code]


def date_text(h, d):
    """US style for the US and a few others, day first elsewhere."""
    if h[0] in ("US", "CA", "PH", "US-TX", "FM"):
        return f"{MONTHS[d.month - 1]} {d.day}"
    return f"{d.day} {MONTHS[d.month - 1]}"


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


def _has_canton(code):
    """True when the flag has a canton: a panel in the top hoist corner (US, Australia, Malaysia, Greece...)."""
    h = info(code)[4]
    rows = _rows(code)
    for f, s_, wd, eo, cap, join, p in rows[1:]:
        if f:
            x0, y0, x1, y1 = p.bbox()
            if x0 < 3 and y0 < 3 and 150 < x1 < 620 and h * 0.3 < y1 < h * 0.75:
                return True
    return False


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


def chosen():
    """The countries picked under Customize (codes or names, comma separated), as flag codes; [] = any."""
    from . import params
    raw = (params.get().countries or "").strip()
    if not raw:
        return []
    table = flagdata.table()
    order = sorted(table, key=lambda c: "-" not in c)            # Georgia is the country, "US-GA" the state
    by_name = {info(c)[0].split(" (")[0].lower(): c for c in order}
    by_name.update({info(c)[0].lower(): c for c in order})
    out = []
    for tok in raw.replace(";", ",").split(","):
        t = tok.strip()
        if not t:
            continue
        c = t.upper() if t.upper() in table else by_name.get(t.lower())
        if c and c not in out:
            out.append(c)
    return out


def _pick(rng, maxc=None):
    """A country: one whose national day is coming up (buyers shop weeks ahead) a good part of the time, popular ones
    more often, but every flag turns up. Countries picked under Customize win."""
    roll = rng.random()
    mine = chosen()
    if mine:
        ok = [c for c in mine if not maxc or complexity(c) <= maxc] or mine
        return rng.choice(ok)
    soon = sorted({h[0] for h in upcoming()} & set(codes()))
    if soon and roll < 0.4:
        pool = soon
    elif roll < 0.72:
        pool = codes()
    else:
        pool = [c for c in POPULAR if c in flagdata.table()]
    if maxc:
        pool = [c for c in pool if complexity(c) <= maxc] or [c for c in codes() if complexity(c) <= maxc]
    return rng.choice(pool)


REGIONS = {"Europe": "Europe", "Africa": "Africa", "Asia": "Asia", "Americas": "the Americas", "Oceania": "Oceania"}


def _region_set(rng, n):
    """(label, codes) for a flag set: a region or sub-region, or the world's popular flags."""
    t = codes()
    roll = rng.random()
    mine = chosen()
    if len(mine) >= 2:
        regs = {info(c)[1] for c in mine}
        label = REGIONS.get(next(iter(regs)), "the World") if len(regs) == 1 else "the World"
        return label, sorted(mine[:max(n, 2)], key=lambda c: info(c)[0])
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
        return top + c2 * 2.55
    _text(doc, layer, s, cx, top + cap / 2, cap, maxw, col, font)
    return top + cap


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
    for h in holidays_of(code):
        tags += [h[1].lower(), f"{n} {h[1].lower()}", f"{MONTHS[h[2] - 1].lower()} {h[3]}" if isinstance(h[3], int) else MONTHS[h[2] - 1].lower()]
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


def _wave_shapes(shapes, x0, y0, w, h, amp, waves, phase, pole, size=1.0):
    """Bend the flag into soft folds and light it: the light follows the slope of each fold, darker in the troughs and
    bright on the crests. Big areas are cut into thin vertical bands, closer together where the light changes fast,
    so the shading is smooth; small details take the light of where they sit. Every flag gets shaded, emblems too.
    size: the flag's width as a share of the picture's; small flags in a set get coarser bands (each band is only a
    few pixels wide there anyway), so a set of many flags stays a reasonable file."""
    A = amp * h
    f = (lambda u: u) if pole else (lambda u: 0.35 + 0.65 * u)

    def disp(x, y):
        u = (x - x0) / w
        return (x - w * 0.012 * f(u) * (1 - math.cos(math.tau * (waves * u) + phase)), y + A * f(u) * math.sin(math.tau * waves * u + phase)
                + A * 0.25 * f(u) * (y - y0) / h * math.sin(math.tau * waves * u * 0.5 + phase))

    def light(u):
        th = math.tau * waves * u + phase
        return (math.cos(th) * f(u) + 0.25 * math.cos(2 * th + 0.8) * f(u)) / 1.25

    strength = 0.34

    def tone(col, u):
        k = light(u) * strength
        return mix(col, "#FFFFFF", min(0.8, k * 0.95)) if k > 0 else mix(col, "#000000", min(0.6, -k * 1.1))

    small = max(1.0, 0.55 / max(0.05, size))
    thr, max_w = min(0.012, 0.0035 * small), min(1 / 30, small / 90)
    cuts = [0.0]
    last = light(0.0)
    u = 0.0
    while u < 1.0:
        u += 1 / 2400
        lv = light(min(u, 1.0))
        if abs(lv - last) * strength >= thr or u - cuts[-1] >= max_w:
            cuts.append(min(u, 1.0))
            last = lv
    if cuts[-1] < 1.0:
        cuts.append(1.0)
    bands = []
    for i, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
        ov = max(w * 0.004, w / max(0.05, size) * 0.0015) if i else w * 0.02   # overlap: no seam shows, even small
        bands.append((rect(x0 + w * u0 - ov, y0 - h, w * (u1 - u0) + ov + (w * 0.02 if u1 >= 1.0 else w * 0.0005), h * 3), (u0 + u1) / 2))
    step = w / 70
    min_part = 0.0015 if len(shapes) < 120 else 0.01      # a detailed coat of arms: only its big areas get bands
    out = []
    for src in shapes:
        if not src.fill:
            out.append(_restyle(src, path=_subdiv(src.path, step).map(disp)))
            continue
        bx0, by0, bx1, by1 = src.path.bbox()
        over = [b for b in bands if not (b[0].cmds[1][1] < bx0 or b[0].cmds[0][1] > bx1)]
        if len(over) < 2 or (bx1 - bx0) * (by1 - by0) < w * h * min_part:  # tiny emblem parts: one tone is enough                              # one tone fits it: the light doesn't change across it
            out.append(Shape(_subdiv(src.path, step).map(disp), fill=tone(src.fill, ((bx0 + bx1) / 2 - x0) / w), evenodd=src.evenodd))
            continue
        for band, um in over:
            rx0 = band.cmds[0][1]
            rx1 = band.cmds[1][1]
            if rx1 < bx0 or rx0 > bx1:
                continue
            for piece in clip([src], band):
                out.append(Shape(_subdiv(piece.path, step).map(disp), fill=tone(src.fill, um), evenodd=piece.evenodd))
    return out


def _heading(doc, layer, x0, y0, h, w, px):
    """The white canvas strip along the held side, with a metal eyelet and a clip to the pole (its edge at px) at both ends."""
    hw = w * 0.026
    doc.add(layer, Shape(rect(x0 - hw, y0, hw * 1.1, h), fill="#B4BAC6"))
    b = hw * 0.07
    doc.add(layer, Shape(rect(x0 - hw + b, y0 + b, hw - b * 1.8, h - 2 * b), fill="#F6F5F1"))
    doc.add(layer, Shape(rect(x0 - hw + b, y0 + b, hw * 0.2, h - 2 * b), fill="#E2E4EA"))
    cx, R = x0 - hw * 0.5, hw * 0.3
    for y in (y0 + max(R * 1.7, h * 0.045), y0 + h - max(R * 1.7, h * 0.045)):
        for q, c in ((1.0, "#6F5A2E"), (0.86, "#D9B45C"), (0.52, "#3A3428")):
            doc.add(layer, Shape(circle(cx, y, R * q), fill=c))
        for q, c in ((1.0, "#4B5058"), (0.45, "#C9CED6")):
            doc.add(layer, Shape(rounded_rect(px - w * 0.004, y - R * 0.26 * q, cx + R * 0.2 - px + w * 0.004, R * 0.52 * q, R * 0.25 * q), fill=c))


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
        px = x0 - w * 0.044
        pw = m * 0.018
        top = y0 - m * 0.04
        doc.add("Pole", Shape(rounded_rect(px - pw, top, pw, H * 0.94 - top, pw / 2), fill="#8A8F98"))
        doc.add("Pole", Shape(rect(px - pw * 0.72, top, pw * 0.25, H * 0.94 - top), fill="#B9BEC6"))
        doc.add("Pole", Shape(circle(px - pw / 2, top - pw * 0.4, pw * 0.95), fill="#C9A227"))
        doc.add("Pole", Shape(circle(px - pw * 0.75, top - pw * 0.65, pw * 0.3), fill="#EBD27A"))
    shapes = flag_shapes(code, x0, y0, w)
    if _light_edge(code):                            # a hairline edge so white parts don't vanish on white
        shapes.insert(0, Shape(rect(x0 - w * 0.002, y0 - w * 0.002, w * 1.004, h + w * 0.004), fill="#C9CDD2"))
    for s in _wave_shapes(shapes, x0, y0, w, h, rng.uniform(0.045, 0.075), rng.choice([1.25, 1.5, 1.75]), rng.uniform(0, math.tau), pole):
        doc.add("Flag", s)
    if pole:
        _heading(doc, "Flag", x0, y0, h, w, px)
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
        code = next((c for c in chosen() if c in _mappable()), "US")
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
# ------------------------------------------------------------------ effects
def _name(code):
    return info(code)[0].split(" (")[0]


def _is_state(code):
    return group_of(code) is not None


def _sampler(code, cols):
    """fn(u, v) -> the flag's colour at (u, v) in 0..1, snapped to the flag's own colours (no blended edge pixels)."""
    from .export import render
    r = ratio(code)
    W = 1000
    doc = Doc(W, max(1, int(W * r)), "#FFFFFF")
    for s in flag_shapes(code, 0, 0, W):
        doc.add("F", s)
    px = max(60, cols * 4)
    img = render(doc, px).convert("RGB")
    iw, ih = img.size
    data = img.load()
    fills = sorted({f for f, *_rest in [(row[0],) for row in flagdata.table()[code][5]] if f})
    pal_rgb = [(c, tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))) for c in fills] or [("#FFFFFF", (255, 255, 255))]
    cache = {}

    def at(u, v):
        x = min(iw - 1, max(0, int(u * iw)))
        y = min(ih - 1, max(0, int(v * ih)))
        p = data[x, y]
        if p not in cache:
            cache[p] = min(pal_rgb, key=lambda c: sum((a - b) ** 2 for a, b in zip(c[1], p)))[0]
        return cache[p]
    return at


def _pick_fx(rng, maxc=None):
    """Effect styles: a country, or now and then a US state or Canadian province."""
    if chosen():
        return _pick(rng, maxc)
    if rng.random() < 0.32:
        grp = some_group(rng)
        return rng.choice([c for c in state_codes(grp) if not maxc or complexity(c) <= maxc] or state_codes(grp))
    return _pick(rng, maxc)


def _effect_box(code, W, H, fill=0.82):
    r = ratio(code)
    w = min(W * fill, H * fill / r)
    h = w * r
    return (W - w) / 2, (H - h) / 2, w, h


def _effect_info(code, effect, words, title_opts, extra_tags, key="object"):
    n = _name(code)
    st = _is_state(code)
    kind = f"{sub_word(code)} Flag" if st else "Flag"
    titles = [t.format(n=n, kind=kind) for t in title_opts]
    tags = (_state_tags(code) if st else _country_tags(code)) + extra_tags
    return n, titles, tags


def _finish(code, style, rng, effect_word, title_opts, extra_tags, desc, key="object"):
    n, titles, tags = _effect_info(code, effect_word, None, title_opts, extra_tags, key)
    return _info(style, f"{n} flag {effect_word}", [effect_word, "flag"], tags, _colours(code), rng.choice(titles),
                 [f"{n} Flag {effect_word.title()}", f"{effect_word.title()} {n} Flag"], desc.format(n=n), key=key)


def _brush_band(rng, x0, x1, ya, yb, m):
    """A ragged horizontal brush stroke from x0 to x1 between ya and yb, with long dry-brush bristles at both ends."""
    polys = []
    h = yb - ya
    k = 48
    def edge(y0, sgn):
        out, v = [], 0.0
        for i in range(k + 1):
            v = v * 0.7 + rng.uniform(-1, 1) * 0.3
            out.append((x0 + (x1 - x0) * i / k, y0 + sgn * (abs(v) * 0.08 + rng.uniform(0, 0.025)) * h))
        return out
    top, bot = edge(ya, 1), edge(yb, -1)
    polys.append(top + bot[::-1])
    for side in (-1, 1):
        n = rng.randint(14, 22)
        base = x0 if side < 0 else x1
        for j in range(n):
            ty = ya + h * (j + rng.uniform(0.0, 0.25)) / n
            th = h / n * rng.uniform(0.5, 1.0)
            L = h * (0.15 + rng.expovariate(1 / 0.7))
            L = min(L, h * 2.6)
            tip = base + side * L
            back = base - side * h * 0.08
            mid = ty + th * rng.uniform(0.35, 0.65)
            polys.append([(back, ty), (base + side * L * 0.6, ty + th * 0.1), (tip, mid), (base + side * L * 0.55, ty + th * 0.9), (back, ty + th)])
    out = []
    for p in polys:
        a = sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))
        out.append(p if a > 0 else p[::-1])
    return out


def flag_grunge(rng, W, H, pal, code=None):
    """Brush-stroke flag: the flag painted in a few ragged horizontal strokes with dry-brush ends."""
    code = code or _pick_fx(rng, maxc=400)
    doc = Doc(W, H, rng.choice(["#1E2127", "#2B2F36", "#E9E4DA", "#DCE1E7"] if _light_edge(code) or any(luminance(c) > 0.85 for c in _colours(code, 6))
                               else ["#FFFFFF", "#F4EFE6", "#1E2127", "#E9E4DA"]))
    x, y, w, h = _effect_box(code, W, H, 0.66)
    m = min(w, h)
    n = rng.choice([3, 4, 5, 6])
    outline = Path()
    for i in range(n):
        ya = y + h * i / n - h * 0.02
        yb = y + h * (i + 1) / n + h * 0.02
        dx = rng.uniform(-0.03, 0.03) * w
        for p in _brush_band(rng, x + dx + w * rng.uniform(0, 0.03), x + w + dx - w * rng.uniform(0, 0.03), ya, yb, m):
            outline.extend(polygon(p))
    bg = doc.background
    streaks = []                                   # dry-brush gaps in the paint near the stroke ends
    for _ in range(rng.randint(30, 50)):
        sx = x + w * (rng.uniform(0.0, 0.16) if rng.random() < 0.5 else rng.uniform(0.84, 1.0))
        sy = y + rng.uniform(0, h)
        L = w * rng.uniform(0.02, 0.09)
        t = h * rng.uniform(0.002, 0.007)
        streaks.append(polygon([(sx - L / 2, sy), (sx, sy - t), (sx + L / 2, sy), (sx, sy + t)]))
    bx0, by0, bx1, by1 = outline.bbox()
    cxm = x + w / 2
    wide = [_restyle(q, path=q.path.map(lambda X, Y: (cxm + (X - cxm) * 1.3, Y))) for q in flag_shapes(code, x, y, w)]
    for s in clip(wide, outline):
        doc.add("Flag", s)
    for p in streaks:
        doc.add("Flag", Shape(p, fill=bg))
    return doc, _finish(code, "flag_grunge", rng, "brush stroke",
                        ["{n} {kind} Painted With Brush Strokes, Grunge Vector Illustration",
                         "Brush Stroke {n} {kind}, Hand Painted Grunge Style Vector",
                         "Grunge Paint Brush {n} {kind} Isolated on White Background"],
                        ["brush stroke", "brush", "paint", "painted", "grunge", "hand drawn", "artistic", "ink", "rough"],
                        "The flag of {n} painted with ragged brush strokes.")


def flag_halftone(rng, W, H, pal, code=None):
    code = code or _pick_fx(rng)
    doc = Doc(W, H, "#FFFFFF")
    x, y, w, h = _effect_box(code, W, H, 0.84)
    cols = rng.choice([36, 44, 52])
    step = w / cols
    rows = int(h / step)
    at = _sampler(code, cols)
    fade = rng.choice(["right", "radial", "none"])
    for i in range(rows):
        for j in range(cols):
            off = step / 2 if (i % 2 and rng is not None and fade != "none") else 0
            cx = x + (j + 0.5) * step + off
            if cx > x + w:
                continue
            cy = y + (i + 0.5) * (h / rows)
            u, v = (cx - x) / w, (cy - y) / h
            if fade == "right":
                k = 1 - 0.82 * u ** 1.4
            elif fade == "radial":
                k = 1 - 0.85 * min(1, math.hypot(u - 0.5, (v - 0.5) * h / w) / 0.6) ** 1.6
            else:
                k = 1.0
            r = step * 0.48 * k
            if r < step * 0.06:
                continue
            col = at(u, v)
            if luminance(col) > 0.9:
                col = "#E3E6EA"
            doc.add("Dots", Shape(circle(cx, cy, r), fill=col))
    return doc, _finish(code, "flag_halftone", rng, "halftone",
                        ["Halftone Dots {n} {kind}, Modern Dotted Vector Design", "{n} {kind} Made of Halftone Dots, Pop Art Vector",
                         "Dotted Halftone {n} {kind} Background, Abstract Vector Illustration"],
                        ["halftone", "dots", "dotted", "pop art", "abstract", "modern", "pattern"], "The flag of {n} made of halftone dots.")


def flag_pixel(rng, W, H, pal, code=None):
    code = code or _pick_fx(rng)
    doc = Doc(W, H, "#FFFFFF")
    x, y, w, h = _effect_box(code, W, H, 0.84)
    cols = rng.choice([24, 32, 40])
    step = w / cols
    rows = max(1, int(round(h / step)))
    sh = h / rows
    at = _sampler(code, cols)
    gap = step * rng.choice([0.0, 0.1, 0.14])
    rnd = rng.random() < 0.4
    for i in range(rows):
        for j in range(cols):
            col = at((j + 0.5) / cols, (i + 0.5) / rows)
            if gap and luminance(col) > 0.9:
                col = "#E6E9ED"
            px, py = x + j * step + gap / 2, y + i * sh + gap / 2
            p = rounded_rect(px, py, step - gap, sh - gap, (step - gap) * 0.25) if rnd and gap else rect(px, py, step - gap + (0 if gap else 0.6), sh - gap + (0 if gap else 0.6))
            doc.add("Pixels", Shape(p, fill=col))
    if not gap and _light_edge(code):
        doc.add("Pixels", Shape(rect(x, y, w, h), stroke="#C9CDD2", width=w * 0.002))
    return doc, _finish(code, "flag_pixel", rng, "pixel art",
                        ["Pixel Art {n} {kind}, 8-Bit Retro Game Style Vector", "{n} {kind} in Pixel Mosaic Style, Square Tiles Vector",
                         "Pixelated {n} {kind}, Retro Digital Vector Illustration"],
                        ["pixel art", "pixel", "8 bit", "retro", "game", "mosaic", "squares", "digital"], "The flag of {n} as pixel art.")


def flag_lowpoly(rng, W, H, pal, code=None):
    code = code or _pick_fx(rng)
    doc = Doc(W, H, "#FFFFFF")
    x, y, w, h = _effect_box(code, W, H, 0.84)
    cols = rng.choice([30, 36, 44])
    rows = max(2, int(round(cols * h / w)))
    at = _sampler(code, cols * 3)
    pts = {}
    for i in range(rows + 1):
        for j in range(cols + 1):
            jx = 0 if j in (0, cols) else rng.uniform(-0.35, 0.35)
            jy = 0 if i in (0, rows) else rng.uniform(-0.35, 0.35)
            pts[i, j] = (x + (j + jx) * w / cols, y + (i + jy) * h / rows)
    for i in range(rows):
        for j in range(cols):
            a, b, c, d = pts[i, j], pts[i, j + 1], pts[i + 1, j + 1], pts[i + 1, j]
            tris = [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
            for t in tris:
                u = (sum(p[0] for p in t) / 3 - x) / w
                v = (sum(p[1] for p in t) / 3 - y) / h
                col = shade(at(u, v), rng.uniform(-0.09, 0.09))
                doc.add("Facets", Shape(polygon(list(t)), fill=col, stroke=col, width=w * 0.0006, join="round"))
    return doc, _finish(code, "flag_lowpoly", rng, "low poly",
                        ["Low Poly {n} {kind}, Geometric Triangle Mosaic Vector", "{n} {kind} in Low Poly Style, Faceted Polygonal Vector",
                         "Polygonal {n} {kind} Background, Abstract Triangles Vector Illustration"],
                        ["low poly", "polygonal", "triangles", "geometric", "mosaic", "faceted", "abstract", "crystal"], "The flag of {n} in low poly triangles.")


def _torn(rng, x, y, w, h, amp, n=46):
    pts = []
    for side in range(4):
        L = w if side % 2 == 0 else h
        k = max(8, int(n * L / max(w, h)))
        for i in range(k):
            u = i / k
            j = rng.uniform(0, 1) ** 1.5 * amp * (1.6 if rng.random() < 0.15 else 1)
            if side == 0:
                pts.append((x + w * u, y + j))
            elif side == 1:
                pts.append((x + w - j, y + h * u))
            elif side == 2:
                pts.append((x + w * (1 - u), y + h - j))
            else:
                pts.append((x + j, y + h * (1 - u)))
    return pts


def flag_torn(rng, W, H, pal, code=None):
    code = code or _pick_fx(rng)
    doc = Doc(W, H, rng.choice(["#FFFFFF", "#F2F0EC", "#E9EDF2"]))
    x, y, w, h = _effect_box(code, W, H, 0.78)
    m = min(w, h)
    paper = _torn(rng, x - m * 0.04, y - m * 0.04, w + m * 0.08, h + m * 0.08, m * 0.035)
    doc.add("Paper", Shape(polygon([(px + m * 0.015, py + m * 0.025) for px, py in paper]), fill="#D5D8DD"))
    doc.add("Paper", Shape(polygon(paper), fill="#FFFFFF"))
    inner = polygon(_torn(rng, x, y, w, h, m * 0.03, 60))
    for s in clip(flag_shapes(code, x, y, w), inner):
        doc.add("Flag", s)
    return doc, _finish(code, "flag_torn", rng, "torn paper",
                        ["{n} {kind} on Torn Paper, Ripped Edges Vector Illustration", "Torn Paper {n} {kind}, Ripped Paper Effect Vector",
                         "{n} {kind} Paper Cut Out With Torn Edges, Vector Design"],
                        ["torn paper", "ripped", "paper", "cut out", "collage", "scrapbook", "texture"], "The flag of {n} on a torn piece of paper.")


def flag_stamp(rng, W, H, pal, code=None):
    code = code or _pick_fx(rng)
    n = _name(code)
    back = rng.choice(["#E4EAF1", "#EFE6D6", "#E6EEE8", "#F1E4E4"])
    doc = Doc(W, H, back)
    m = min(W, H)
    r = ratio(code)
    fw = min(W * 0.62, H * 0.5 / r)
    fh = fw * r
    pad = m * 0.04
    sw, shh = fw + pad * 2, fh + pad * 2 + m * 0.12
    sx, sy = (W - sw) / 2, (H - shh) / 2
    hole = m * 0.012
    nx, ny = max(6, int(sw / (hole * 3.2))), max(6, int(shh / (hole * 3.2)))
    body = rect(sx, sy, sw, shh)
    doc.add("Stamp", Shape(rect(sx + m * 0.008, sy + m * 0.012, sw, shh), fill=shade(back, -0.12)))
    doc.add("Stamp", Shape(body, fill="#FFFDF7"))
    for i in range(nx + 1):
        for yy in (sy, sy + shh):
            doc.add("Stamp", Shape(circle(sx + sw * i / nx, yy, hole), fill=back))
    for i in range(ny + 1):
        for xx in (sx, sx + sw):
            doc.add("Stamp", Shape(circle(xx, sy + shh * i / ny, hole), fill=back))
    fx, fy = sx + pad, sy + pad
    _flag_box(doc, "Flag", code, fx, fy, fw, border="#C9CDD2")
    ink = "#2A2E35"
    _text(doc, "Text", n.upper(), W / 2, fy + fh + (shh - pad * 2 - fh) * 0.5 + m * 0.005, m * 0.04, sw * 0.8, ink, "bebas")
    doc.add("Text", Shape(rect(sx + pad, sy + pad - m * 0.0, sw - pad * 2, shh - pad * 2), stroke="#C9CDD2", width=m * 0.002))
    return doc, _finish(code, "flag_stamp", rng, "postage stamp",
                        ["{n} {kind} Postage Stamp Design, Vintage Mail Stamp Vector", "Postage Stamp With the {n} {kind}, Perforated Edge Vector",
                         "{n} Stamp With {kind}, Retro Post Stamp Vector Illustration"],
                        ["postage stamp", "stamp", "mail", "post", "perforated", "vintage", "philately", "letter"], "A postage stamp design with the flag of {n}.")


def flag_pin(rng, W, H, pal, code=None):
    code = code or _pick_fx(rng)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    R = m * 0.24
    cx, cy = W / 2, H * 0.42
    tip = (cx, cy + R * 2.15)
    ang = math.asin(R / (tip[1] - cy))
    pts = []
    for i in range(61):
        a = math.pi / 2 + ang + (2 * math.pi - 2 * ang) * i / 60
        pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    pin = smooth_closed(pts[::3] + [tip]) if False else polygon(pts + [tip])
    doc.add("Shadow", Shape(ellipse(cx, tip[1] + R * 0.02, R * 0.55, R * 0.12), fill="#E1E3E7"))
    col = rng.choice(["#E63946", "#1F2937", "#2563EB", "#FFFFFF"])
    doc.add("Pin", Shape(pin, fill=col, stroke="#C9CDD2" if col == "#FFFFFF" else None, width=R * 0.02))
    doc.add("Pin", Shape(circle(cx, cy, R * 0.8), fill="#FFFFFF"))
    for s in clip(_cover(code, cx, cy, R * 1.44, R * 1.44), circle(cx, cy, R * 0.72)):
        doc.add("Flag", s)
    return doc, _finish(code, "flag_pin", rng, "map pin",
                        ["{n} {kind} Map Pin, Location Marker Icon Vector", "Location Pin With the {n} {kind}, Travel Destination Icon",
                         "{n} {kind} in a Map Marker, GPS Pointer Vector Illustration"],
                        ["map pin", "location", "marker", "pointer", "gps", "travel", "destination", "navigation", "icon"],
                        "A map location pin with the flag of {n}.", key="icons")


def _shield_path(cx, top, w, h):
    pts = [(cx - w / 2, top), (cx + w / 2, top)]
    for i in range(1, 25):
        t = i / 24
        pts.append((cx + w / 2 * (1 - t ** 2.2), top + h * 0.45 + h * 0.55 * t))
    pts += [(cx - w / 2 * (1 - t ** 2.2), top + h * 0.45 + h * 0.55 * t) for t in (i / 24 for i in range(24, 0, -1))]
    return polygon(pts)


def flag_shield(rng, W, H, pal, code=None):
    code = code or _pick_fx(rng)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    w, h = m * 0.62, m * 0.76
    cx, top = W / 2, (H - h) / 2
    rim = rng.choice(["#C9A227", "#9AA0A8", "#1F2937", "#FFFFFF"])
    doc.add("Shadow", Shape(_shield_path(cx + m * 0.01, top + m * 0.015, w * 1.08, h * 1.06), fill="#E1E3E7"))
    doc.add("Rim", Shape(_shield_path(cx, top - h * 0.03, w * 1.08, h * 1.06), fill=rim, stroke="#C9CDD2" if rim == "#FFFFFF" else None, width=m * 0.003))
    sp = _shield_path(cx, top, w, h)
    for s in clip(_cover(code, cx, top + h / 2, w, h), sp):
        doc.add("Flag", s)
    return doc, _finish(code, "flag_shield", rng, "shield",
                        ["{n} {kind} Shield, Patriotic Badge Emblem Vector", "Shield With the {n} {kind}, Protection Badge Icon Vector",
                         "{n} {kind} in a Shield Shape, Coat of Arms Style Emblem Vector"],
                        ["shield", "badge", "emblem", "protection", "defense", "security", "crest"], "A shield with the flag of {n}.", key="icons")


def flag_icon(rng, W, H, pal, code=None):
    code = code or _pick_fx(rng)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    s = m * 0.66
    x, y = (W - s) / 2, (H - s) / 2
    shape = rng.choice(["rounded", "square", "star"])
    if shape == "star":
        p = star(W / 2, H / 2, s * 0.56, s * 0.56 * 0.48, 5)
        doc.add("Shadow", Shape(star(W / 2 + m * 0.01, H / 2 + m * 0.015, s * 0.56, s * 0.56 * 0.48, 5), fill="#E1E3E7"))
    else:
        rr = s * (0.22 if shape == "rounded" else 0.04)
        p = rounded_rect(x, y, s, s, rr)
        doc.add("Shadow", Shape(rounded_rect(x + m * 0.01, y + m * 0.015, s, s, rr), fill="#E1E3E7"))
    bx0, by0, bx1, by1 = p.bbox()
    for sh in clip(_cover(code, (bx0 + bx1) / 2, (by0 + by1) / 2, bx1 - bx0, by1 - by0), p):
        doc.add("Flag", sh)
    doc.add("Flag", Shape(p, stroke="#C9CDD2", width=m * 0.003))
    word = "star" if shape == "star" else "square icon"
    return doc, _finish(code, "flag_icon", rng, word,
                        (["{n} {kind} in a Star Shape, Patriotic Star Icon Vector", "Star Shaped {n} {kind}, Vector Emblem Isolated on White"]
                         if shape == "star" else
                         ["{n} {kind} Square Icon, Rounded App Button Vector", "Square {n} {kind} Button, Flat Country Icon for Web and Apps"]),
                        (["star", "star shape", "emblem"] if shape == "star" else ["square", "rounded square", "app icon", "button", "web", "ui"]),
                        "The flag of {n} in a " + ("star." if shape == "star" else "square icon."), key="icons")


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
STATE_LOOKS = {"flat": flag_exact, "waving": flag_waving, "round": flag_round, "heart": flag_heart,
               "halftone": flag_halftone, "pixel": flag_pixel, "lowpoly": flag_lowpoly, "torn": flag_torn, "stamp": flag_stamp,
               "pin": flag_pin, "shield": flag_shield, "icon": flag_icon}


def _state_tags(code):
    n = _name(code)
    nl = n.lower()
    w = sub_word(code).lower()
    return [f"{nl} flag", f"{nl} {w} flag", f"flag of {nl}", nl, f"{w} flag"] + GROUPS[group_of(code)]["tags"] + [
        "patriotic", f"{w} pride", "travel", "geography"]


def state_flag(rng, W, H, pal):
    code = rng.choice(state_codes(some_group(rng)))
    n = _name(code)
    look = rng.choice(["flat", "flat", "waving", "waving", "round", "heart"])
    doc, inf = STATE_LOOKS[look](rng, W, H, pal, code=code)
    if look not in ("flat", "waving", "round", "heart"):          # effect styles already write state titles
        inf["style"] = "state_flag"
        return doc, inf
    word = sub_word(code)
    state = "" if code == "US-DC" else " " + word
    ctry = GROUPS[group_of(code)]["adj"].split(" ")[0]
    titles = {"flat": [f"{n}{state} Flag, Official Colors and Proportions, Vector Illustration Isolated on White",
                       f"Flag of {n}, {ctry}{state} Flag Flat Vector With Accurate Proportions"],
              "waving": [f"Waving {n}{state} Flag, Fabric Folds Vector Illustration",
                         f"{n} Flag Waving in the Wind, {GROUPS[group_of(code)]['country']}{state} Flag Vector"],
              "round": [f"Round {n}{state} Flag Icon, Circle Button Vector",
                        f"{n} Flag Circle Badge, {ctry}{state} Icon for Web and Apps"],
              "heart": [f"Heart Shaped {n} Flag, Love {n} Vector Icon",
                        f"I Love {n}, Heart With the {n}{state} Flag Vector"],
              "grunge": [f"Grunge {n}{state} Flag, Distressed Vintage Texture Vector",
                         f"Worn {n} Flag With Scratches, Retro Grunge Vector"]}[look]
    extra = {"waving": ["waving flag", "waving", "wind", "fabric"], "round": ["round", "circle", "button", "badge", "icon"],
             "heart": ["heart", "love", "pride"], "grunge": ["grunge", "distressed", "vintage", "worn", "retro"]}.get(look, [])
    inf.update(style="state_flag", subject=f"{n} {word.lower()} flag", motifs=[f"{word.lower()} flag", f"{n.lower()} flag"],
               tags=_state_tags(code) + extra + ["flag", "banner", "symbol", "emblem"], must=[f"{n.lower()} flag", "flag"],
               title_parts=(rng.choice(titles), [f"{n} Flag", f"{n}{state} Flag"], f"The {word.lower()} flag of {n}."))
    return doc, inf


_STATE_RINGS = {}


def _state_rings(name, iso3="USA"):
    if name not in _STATE_RINGS:
        from . import geo10
        nm = "District of Columbia" if name.startswith("Washington") else name
        hit = next((x for x in geo10.states() if x[0] == iso3 and x[1] == nm), None)
        _STATE_RINGS[name] = None
        if hit:
            rings = hit[2]
            area = lambda r: abs(sum(r[i][0] * r[i - 1][1] - r[i - 1][0] * r[i][1] for i in range(len(r)))) / 2
            A = max(area(r) for r in rings)
            _STATE_RINGS[name] = [r for r in rings if len(r) > 3 and area(r) >= A * 0.01]
    return _STATE_RINGS[name]


def state_map(rng, W, H, pal):
    code = rng.choice([c for c in state_codes("US" if rng.random() < 0.6 else "CA") if c not in ("US-DC", "US-RI", "CA-NU", "CA-PE")])
    n = _name(code)
    word = sub_word(code)
    rings = _state_rings(n, "USA" if code.startswith("US-") else "CAN")
    if code.startswith("CA-"):                   # leave out the many tiny Arctic islands
        rings = [r for r in rings if max(p[1] for p in r) < 84]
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
    ctry = "US" if code.startswith("US-") else "Canadian"
    title = rng.choice([f"Map of {n} Filled With the {word} Flag, {ctry} {word} Silhouette Vector",
                        f"{n} {word} Map With Flag Texture, Outline Vector Illustration",
                        f"{n} Flag Map, {word} Shape in Flag Colors Isolated on White"])
    wl = word.lower()
    return doc, _info("state_map", f"{n} flag map", ["map", f"{wl} flag"], _state_tags(code) + ["map", f"{wl} map", "silhouette", "outline", "border"],
                      _colours(code), title, [f"{n} Flag Map", f"Map of {n}"], f"The map of {n} filled with its {wl} flag.")


def state_flags_set(rng, W, H, pal):
    grp = some_group(rng, 6)
    G = GROUPS[grp]
    cs = state_codes(grp)
    if grp in ("US", "CO", "JP", "CH", "BR") and rng.random() < 0.5:
        rng.shuffle(cs)
        cs = cs[:rng.choice([9, 12, 16])]
    cs = sorted(cs, key=lambda c: info(c)[0])
    n = len(cs)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    head = rng.random() < 0.5
    top = m * (0.13 if head else 0.05)
    if head:
        _text(doc, "Title", "US STATE FLAGS" if grp == "US" else "FLAGS OF CANADA'S PROVINCES AND TERRITORIES" if grp == "CA" else f"FLAGS OF {G['plural'].upper()}", W / 2, m * 0.07, m * 0.04, W * 0.86, "#1E2430", "bebas")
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
        _label(doc, "Names", _name(code), cx + cw / 2, cy + ch * 0.06 + box_h + cap * 1.1, cap, cw * 0.92, "#2A2E35")
    if grp == "US":
        title = rng.choice([f"US State Flags Vector Set, {n} American State Flags With Names",
                            f"Set of {n} United States State Flags, Official Colors With State Names",
                            f"American State Flags Collection, {n} Flat Vector Flags of US States"])
        tags = ["state flags", "us states", "united states", "american states", "usa", "america"]
        what = "US State Flags"
    elif grp != "CA":
        what = f"{G['adj']} Flags"
        title = rng.choice([f"Flags of {G['plural']} Vector Set, {n} Flags With Names",
                            f"Set of {n} {what}, Official Colors With Names",
                            f"{what} Collection, {n} Flat Vector Flags of {G['country']}"])
        tags = [what.lower(), G["plural"].lower()] + G["tags"]
    else:
        title = rng.choice(["Flags of Canadian Provinces and Territories Vector Set, 13 Flags With Names",
                            "Canada Provincial and Territorial Flags, Official Colors Vector Collection",
                            "Set of 13 Canadian Province and Territory Flags, Flat Vector With Names"])
        tags = ["provincial flags", "canadian provinces", "territories", "canada", "canadian"]
        what = "Canadian Provincial Flags"
    tags += ["flags", "collection", "geography", "education"] + [_name(c).lower() for c in cs[:12]]
    return doc, _info("state_flags_set", what.lower(), ["flags", "set"], tags, [], title,
                      [what, what + " Set"], f"A set of {n} {what.lower()} with names.", key="icons")


# ------------------------------------------------------------------ sets in other looks, black and white, pairs
def _set_codes(rng, n):
    """(label, codes, is_states) for a set: usually countries by region, sometimes US states."""
    if rng.random() < 0.25:
        grp = some_group(rng, 9)
        cs = state_codes(grp)
        rng.shuffle(cs)
        return GROUPS[grp]["plural"], sorted(cs[:n], key=lambda c: info(c)[0]), grp
    label, cs = _region_set(rng, n)
    return label, cs, False


def _set_title(label, states):
    return ("US State" if states else f"{label.replace('the ', '').title() if label.startswith('the ') else label}")


def flag_waving_set(rng, W, H, pal):
    n = rng.choice([6, 9, 12, 16, 20])
    label, cs, st = _set_codes(rng, n)
    n = len(cs)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    cells = _cells(n, W, H, m * 0.05, m * 0.04, m * 0.05, 0.9)
    cap = None
    for i, (cx, cy, cw, ch) in enumerate(cells):
        code = cs[i]
        r = ratio(code)
        fw = min(cw * 0.78, ch * 0.6 / max(r, 0.5))
        fh = fw * r
        fx, fy = cx + (cw - fw) / 2, cy + ch * 0.08 + (ch * 0.6 - fh) / 2
        for s in _wave_shapes(flag_shapes(code, fx, fy, fw), fx, fy, fw, fh, 0.07, rng.choice([1.25, 1.5]), rng.uniform(0, math.tau), False, size=fw / W):
            doc.add("Flags", s)
        cap = cap or ch * 0.075
        _label(doc, "Names", info(code)[0].split(" (")[0], cx + cw / 2, cy + ch * 0.08 + ch * 0.6 + cap * 1.2, cap, cw * 0.92, "#2A2E35")
    what = f"{GROUPS[st]['adj']} Flags" if st else f"Flags of {label}"
    title = rng.choice([f"Waving {what} Vector Set, {n} Fluttering Flags With Names",
                        f"Set of {n} Waving {(GROUPS[st]['adj'] if st else 'Country')} Flags{'' if st else ' of ' + label}, Realistic Folds Vector"])
    tags = ["waving flags", "flags", "flag set", "fluttering", "wind", "collection", "names"] + (GROUPS[st]["tags"] + [GROUPS[st]["plural"].lower()] if st else
           ["country flags", label.replace("the ", "").lower()]) + [info(c)[0].split(" (")[0].lower() for c in cs[:10]]
    return doc, _info("flag_waving_set", f"waving {what.lower()}", ["waving flags", "set"], tags, [], title,
                      [f"Waving {what}", "Waving Flags Set"], f"A set of {n} waving flags with names.", key="icons")


def _badge(doc, layer, look, code, cx, cy, s, pin_col="#1F2937"):
    """One flag in a badge shape, about s across, centred at (cx, cy)."""
    if look == "heart":
        p = _heart_path(cx, cy, s * 0.95)
    elif look == "shield":
        p = _shield_path(cx, cy - s * 0.48, s * 0.8, s * 0.96)
    elif look == "square":
        p = rounded_rect(cx - s * 0.45, cy - s * 0.45, s * 0.9, s * 0.9, s * 0.18)
    elif look == "star":
        p = star(cx, cy + s * 0.04, s * 0.52, s * 0.25, 5)
    else:                                           # map pin
        R = s * 0.3
        py = cy - s * 0.14
        tip = (cx, py + R * 2.1)
        ang = math.asin(R / (tip[1] - py))
        pts = [(cx + R * math.cos(a), py + R * math.sin(a)) for a in
               (math.pi / 2 + ang + (2 * math.pi - 2 * ang) * i / 48 for i in range(49))]
        doc.add(layer, Shape(polygon(pts + [tip]), fill=pin_col))
        doc.add(layer, Shape(circle(cx, py, R * 0.8), fill="#FFFFFF"))
        for q in clip(_cover(code, cx, py, R * 1.44, R * 1.44), circle(cx, py, R * 0.72)):
            doc.add(layer, q)
        return
    x0, y0, x1, y1 = p.bbox()
    for q in clip(_cover(code, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0), p):
        doc.add(layer, q)
    doc.add(layer, Shape(p, stroke="#C9CDD2", width=s * 0.012))


BADGE_WORDS = {"heart": ("Heart", "heart"), "shield": ("Shield", "shield"), "square": ("Square Icon", "square icon"),
               "pin": ("Map Pin", "map pin")}


def flag_badge_set(rng, W, H, pal):
    look = rng.choice(list(BADGE_WORDS))
    n = rng.choice([9, 12, 16, 20, 24])
    label, cs, st = _set_codes(rng, n)
    cs = [c for c in cs if complexity(c) <= 500] or cs
    n = len(cs)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    cells = _cells(n, W, H, m * 0.05, m * 0.04, m * 0.05, 1.25)
    cap = None
    pin_col = rng.choice(["#1F2937", "#E63946", "#2563EB"])
    for i, (cx, cy, cw, ch) in enumerate(cells):
        s = min(cw, ch / 1.25) * 0.78
        cap = cap or s * 0.12
        code = cs[i]
        _badge(doc, "Flags", look, code, cx + cw / 2, cy + s * 0.58, s, pin_col)
        _label(doc, "Names", info(code)[0].split(" (")[0], cx + cw / 2, cy + s * 1.2, cap, cw * 0.92, "#2A2E35")
    W1, w1 = BADGE_WORDS[look]
    what = f"{GROUPS[st]['adj']} Flags" if st else f"Flags of {label}"
    title = rng.choice([f"{W1} {what} Icon Set, {n} Vector Badges With Names",
                        f"Set of {n} {(GROUPS[st]['adj'] if st else 'Country')} Flag {W1}s{'' if st else ' of ' + label}, Flat Vector Icons"])
    tags = [w1, f"{w1} icons", "flag icons", "flags", "badges", "icon set", "collection"] + (GROUPS[st]["tags"] + [GROUPS[st]["plural"].lower()] if st else
           ["country flags", label.replace("the ", "").lower()]) + [info(c)[0].split(" (")[0].lower() for c in cs[:10]]
    return doc, _info("flag_badge_set", f"{w1} {what.lower()}", [w1, "flags"], tags, [], title,
                      [f"{W1} {what}", f"Flag {W1}s Set"], f"A set of {n} flags as {w1}s with names.", key="icons")


GRAYS = ["#141414", "#4D4D4D", "#8C8C8C", "#C6C6C6", "#FFFFFF"]


def _gray(col):
    l = luminance(col) ** 0.5                        # perceptual-ish lightness
    return GRAYS[min(4, int(l * 5))]


def bw_shapes(code, x, y, w, mode):
    """The flag with no colour: 'gray' maps each colour to a grey tone; 'outline' is black line art on white (a
    colouring page). Stroked parts become filled outlines first so every line has an edge."""
    shapes = flag_shapes(code, x, y, w)
    h = w * ratio(code)
    if any(s.stroke for s in shapes):
        big = rect(x - w, y - h, w * 3, h * 3)
        shapes = [s if not s.stroke else None for s in shapes]
        fixed = []
        for s, orig in zip(shapes, flag_shapes(code, x, y, w)):
            fixed += [s] if s else clip([orig], big)
        shapes = fixed
    out = []
    lw = w * 0.0022
    for s in shapes:
        if not s.fill:
            continue
        if mode == "gray":
            out.append(Shape(s.path, fill=_gray(s.fill), evenodd=s.evenodd))
        else:
            out.append(Shape(s.path, fill="#FFFFFF", stroke="#111111", width=lw, join="round", evenodd=s.evenodd))
    if code not in NON_RECT:
        out.append(Shape(rect(x, y, w, h), stroke="#111111" if mode == "outline" else "#8C8C8C", width=lw * (1.6 if mode == "outline" else 0.8)))
    return out


def flag_bw(rng, W, H, pal):
    mode = rng.choice(["gray", "gray", "outline"])
    code = _pick_fx(rng, maxc=500 if mode == "outline" else None)
    n = _name(code)
    st = _is_state(code)
    kind = f"{sub_word(code)} Flag" if st else "Flag"
    doc = Doc(W, H, "#FFFFFF")
    x, y, w, h = _effect_box(code, W, H, 0.82)
    for s in bw_shapes(code, x, y, w, mode):
        doc.add("Flag", s)
    if mode == "gray":
        titles = [f"Black and White {n} {kind}, Monochrome Grayscale Vector", f"{n} {kind} in Black and White, No Color Vector Illustration",
                  f"Monochrome {n} {kind} Icon, Grayscale Flat Vector"]
        extra = ["black and white", "monochrome", "grayscale", "no color", "gray", "minimal"]
        word = "black and white"
    else:
        titles = [f"{n} {kind} Coloring Page, Black Outline Line Art Vector", f"{n} {kind} Outline for Coloring, Kids Activity Vector",
                  f"Line Art {n} {kind}, Black and White Outline Vector Illustration"]
        extra = ["coloring page", "outline", "line art", "black and white", "kids activity", "education", "printable", "coloring book"]
        word = "outline"
    tags = (_state_tags(code) if st else _country_tags(code)) + extra
    return doc, _info("flag_bw", f"{n} flag {word}", [word, "flag"], tags, ["#111111", "#FFFFFF"], rng.choice(titles),
                      [f"{n} Flag {word.title()}", f"{word.title()} {n} Flag"], f"The flag of {n} in {word}.")


def flag_bw_set(rng, W, H, pal):
    mode = rng.choice(["gray", "outline"])
    n = rng.choice([12, 16, 20, 24])
    label, cs, st = _set_codes(rng, n)
    if mode == "outline":
        cs = [c for c in cs if complexity(c) <= 500] or cs
    n = len(cs)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    cells = _cells(n, W, H, m * 0.05, m * 0.04, m * 0.05, 0.92)
    cap = None
    for i, (cx, cy, cw, ch) in enumerate(cells):
        code = cs[i]
        box_w = min(cw * 0.78, ch * 0.62 / 0.6667)
        box_h = box_w * 0.6667
        cap = cap or ch * 0.075
        r = ratio(code)
        fw = box_w if box_w * r <= box_h else box_h / r
        for s in bw_shapes(code, cx + (cw - fw) / 2, cy + ch * 0.06 + (box_h - fw * r) / 2, fw, mode):
            doc.add("Flags", s)
        _label(doc, "Names", info(code)[0].split(" (")[0], cx + cw / 2, cy + ch * 0.06 + box_h + cap * 1.1, cap, cw * 0.92, "#111111")
    what = f"{GROUPS[st]['adj']} Flags" if st else f"Flags of {label}"
    if mode == "gray":
        title = rng.choice([f"Black and White {what} Set, {n} Monochrome Flags With Names",
                            f"{n} Grayscale {what}, No Color Vector Collection"])
        extra = ["black and white", "monochrome", "grayscale", "no color"]
    else:
        title = rng.choice([f"{what} Coloring Pages, {n} Outline Flags for Kids With Names",
                            f"Outline {what} Set for Coloring, {n} Line Art Vector Flags"])
        extra = ["coloring page", "outline", "line art", "kids activity", "education", "printable", "worksheet"]
    tags = extra + ["flags", "flag set", "collection", "names"] + (GROUPS[st]["tags"] if st else ["country flags", label.replace("the ", "").lower()])
    return doc, _info("flag_bw_set", f"{mode} {what.lower()}", [extra[0], "flags"], tags, ["#111111", "#FFFFFF"], title,
                      [what, f"{extra[0].title()} Flags"], f"A set of {n} {what.lower()} in {extra[0]}.", key="icons")


PAIRS = [("US", "MX"), ("US", "CA"), ("US", "GB"), ("US", "IL"), ("US", "UA"), ("US", "JP"), ("US", "CN"), ("US", "IN"), ("US", "DE"),
         ("US", "FR"), ("US", "KR"), ("GB", "FR"), ("DE", "FR"), ("CN", "JP"), ("IN", "PK"), ("UA", "PL"), ("BR", "AR"), ("EU", "GB"),
         ("EU", "UA"), ("AU", "NZ"), ("CA", "MX"), ("ES", "PT"), ("IT", "FR"), ("KR", "JP"), ("SA", "AE"), ("TR", "GR"), ("US", "PH"),
         ("GB", "IE"), ("NO", "SE"), ("FI", "SE"), ("CO", "VE"), ("EG", "SA"), ("US", "VN"), ("JP", "US")]


def flag_pair(rng, W, H, pal):
    a, b = rng.choice(PAIRS)
    if rng.random() < 0.5:
        a, b = b, a
    na, nb = _name(a), _name(b)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    phase = rng.uniform(0, math.tau)
    fwm = W * 0.36
    for k, code in enumerate((a, b)):
        r = ratio(code)
        fw = min(fwm, H * 0.42 / r)
        fh = fw * r
        x0 = W * (0.1 if k == 0 else 0.55)
        y0 = H * 0.18
        px = x0 - fw * 0.044
        pw = m * 0.016
        doc.add("Poles", Shape(rounded_rect(px - pw, y0 - m * 0.03, pw, H * 0.9 - y0, pw / 2), fill="#8A8F98"))
        doc.add("Poles", Shape(circle(px - pw / 2, y0 - m * 0.04, pw * 0.9), fill="#C9A227"))
        shapes = flag_shapes(code, x0, y0, fw)
        if _light_edge(code):
            shapes.insert(0, Shape(rect(x0 - fw * 0.003, y0 - fw * 0.003, fw * 1.006, fh + fw * 0.006), fill="#C9CDD2"))
        for s in _wave_shapes(shapes, x0, y0, fw, fh, 0.06, 1.5, phase + k * 0.6, True, size=fw / W):
            doc.add("Flags", s)
        _heading(doc, "Flags", x0, y0, fh, fw, px)
    title = rng.choice([f"{na} and {nb} Flags Next to Each Other, Bilateral Relations Vector Illustration",
                        f"Flags of {na} and {nb} Waving Together, Diplomacy and Partnership Vector",
                        f"{na} vs {nb} Flags on Poles, International Relations Vector Concept"])
    tags = [f"{na.lower()} flag", f"{nb.lower()} flag", na.lower(), nb.lower(), "bilateral relations", "diplomacy", "partnership",
            "international relations", "cooperation", "trade", "summit", "alliance", "flags", "waving flags", "flagpole", "politics"]
    return doc, _info("flag_pair", f"{na} and {nb} flags", ["two flags", "diplomacy"], tags, _colours(a)[:2] + _colours(b)[:2], title,
                      [f"{na} and {nb} Flags", f"{na} {nb} Flags"], f"The flags of {na} and {nb} waving side by side.")


# ------------------------------------------------------------------ artsy waving close-up
def flag_closeup(rng, W, H, pal, code=None):
    """Full-frame close-up of a flag waving in silk: real folds, seen straight on, from the side, from below or from above
    (vsg/flagcam.py)."""
    from . import flagcam
    code = code or _pick_fx(rng)
    n, st, cols = _name(code), _is_state(code), _colours(code)
    doc, how = flagcam.closeup(rng, W, H, flag_shapes(code, 0, 0, flagcam.U), ratio(code), cols[0], _has_canton(code))
    kind = f"{sub_word(code)} Flag" if st else "Flag"
    seen = {"front": "", "side": " Seen From The Side", "low": " Seen From Below", "high": " Seen From Above", "tilt": " At A Dramatic Angle"}[how]
    title = rng.choice([f"Close Up of the Waving {n} {kind}{seen}, Silk Fabric Folds Background",
                        f"{n} {kind} Waving in the Wind Close-Up{seen}, Full Frame Satin Texture Background",
                        f"Waving {n} {kind} Background{seen}, Dramatic Light on Rippled Fabric Vector"])
    tags = (_state_tags(code) if st else _country_tags(code)) + ["waving flag", "close up", "full frame", "background", "fabric", "silk",
                                                                 "satin", "folds", "ripple", "wind", "texture", "wallpaper"] + ([] if how == "front" else ["angle", "perspective"])
    inf = _info("flag_closeup", f"{n} flag close-up", ["waving flag", "close up"], tags, cols, title,
                [f"Waving {n} Flag Close-Up", f"{n} Flag Background"], f"A full-frame close-up of the flag of {n} waving in silk.",
                key="background", bg=cols[0])
    inf["own_page"] = True
    return doc, inf


def flag_sky(rng, W, H, pal, code=None, light=None, how=None):
    """Flags in the wind against a clear blue sky, as through a long lens from the ground: one flag filling the picture, its free
    end, a pair, or a row of them."""
    from . import flagcam, params
    p = params.get()
    light, how = light or p.flag_sky or None, how or p.flag_shot or None
    n_ = 1 if code else rng.choice([1, 1, 1, 1, 1, 2, 2, 0, 0])
    if how:
        n_ = {"pair": 2, "row": 0}.get(how, 1)
        how = how if n_ == 1 else None
    code = code or _pick_fx(rng)
    if n_ == 0:
        n_ = rng.choice([3, 4, 5, 6, 7]) if W / H > 0.9 else rng.choice([3, 4, 5])
    codes = [code]
    same = n_ > 2 and rng.random() < 0.45 or n_ == 2 and rng.random() < 0.2
    for _ in range(200):
        if len(codes) >= n_:
            break
        c = code if same else rng.choice(state_codes(group_of(code))) if group_of(code) and not chosen() else _pick_fx(rng)
        if same or c not in codes and group_of(c) == group_of(code):
            codes.append(c)
    codes += [code] * (n_ - len(codes))
    n, st, cols = _name(code), _is_state(code), _colours(code)
    doc, blue, how = flagcam.sky(rng, W, H, [(flag_shapes(c, 0, 0, flagcam.U), ratio(c)) for c in codes], light, how)
    kind = f"{sub_word(code)} Flag" if st else "Flag"
    names = [_name(c) for c in dict.fromkeys(codes)]
    if len(names) > 1:
        who = f"{names[0]} And {names[1]}" if len(names) == 2 else f"{', '.join(names[:3])}{' And More' if len(names) > 3 else ''}"
        what = "Two Flags Side By Side" if len(names) == 2 else "Row Of World Flags" if not st else f"Row Of {GROUPS[group_of(code)]['adj']} Flags"
        title = rng.choice([f"{what} Waving Against A Clear Blue Sky, {who}, Flags On Poles In The Wind", f"{who} Flags Flying On Flagpoles Under A Blue Sky, Low Angle View, {'Diplomacy And Friendship' if len(names) == 2 else 'International Unity'}"])
        short, subj = [f"{who} Flags With Blue Sky", what], f"flags of {who}"
        extra = ["flags", "row of flags" if len(codes) > 2 else "two flags", "international", "diplomacy", "unity"] + [x.lower() for x in names[1:4]]
    elif len(codes) > 1:
        title = f"{'Row Of' if len(codes) > 2 else 'Two'} {n} Flags Waving On Flagpoles Against A Clear Blue Sky, Low Angle View, Patriotic National Holiday"
        short, subj, extra = [f"Row Of {n} Flags", f"{n} Flags With Blue Sky"], f"row of {n} flags", ["flags", "row of flags"]
    else:
        title = rng.choice([f"{n} {kind} Waving Against A Clear Blue Sky, {'Flag On A Pole In The Wind' if how == 'whole' else 'Close-Up In The Wind'}, Low Angle View",
                            f"Waving {n} {kind} On A Flagpole With Blue Sky Background, Patriotic National Holiday Vector",
                            f"{n} {kind} Flying In The Wind Under A Sunny Blue Sky, Realistic Fabric Folds, Telephoto View From Below"])
        short, subj, extra = [f"{n} Flag With Blue Sky", f"Waving {n} Flag On A Pole"], f"{n} flag against a blue sky", []
    tags = (_state_tags(code) if st else _country_tags(code)) + extra + ["waving flag", "blue sky", "sky", "wind", "flagpole", "pole", "fabric", "folds", "sunny", "low angle", "outdoor", "national day"]
    word = "blue sky"
    if doc.light != "day":                                # the same words for another sky
        big, word, sun, more = {"sunset": ("Colorful Sunset Sky", "sunset sky", "At Sunset", ["sunset", "sunrise", "dusk", "golden hour"]),
                                "golden": ("Golden Hour Sky", "golden sky", "At Golden Hour", ["golden hour", "sunrise", "sunlight", "warm light"]),
                                "overcast": ("Gray Overcast Sky", "gray sky", "On A Cloudy Day", ["overcast", "cloudy", "gray", "gloomy"]),
                                "storm": ("Dramatic Stormy Sky", "stormy sky", "Before The Storm", ["storm", "dramatic", "dark sky", "moody"]),
                                "twilight": ("Twilight Sky", "twilight sky", "At Dusk", ["twilight", "dusk", "blue hour", "evening"]),
                                "night": ("Starry Night Sky", "night sky", "At Night", ["night", "stars", "spotlight", "dark"])}[doc.light]
        other = lambda t: (t.replace("Under A Sunny Blue Sky", sun).replace("Clear Blue Sky", big).replace("Blue Sky", word.title()).replace("blue sky", word))
        title, short, subj = other(title), [other(x) for x in short], other(subj)
        tags = [other(x) for x in tags if x != "sunny"] + more + ["gradient sky"]
    inf = _info("flag_sky", subj, ["waving flag", word], tags, cols, title, short, f"The {subj} in the wind, a {'clear ' if word == 'blue sky' else ''}{word} behind.", key="background", bg=blue)
    inf["own_page"] = True
    return doc, inf


# ------------------------------------------------------------------ drawn flags: pride, motor racing, pirate
def _pack_rows(shapes):
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    rows = []
    for s in shapes:
        cmds = " ".join("Z" if c[0] == "Z" else c[0] + " " + " ".join(f(v) for v in c[1:]) for c in s.path.cmds)
        rows.append([s.fill, s.stroke, s.width, 1 if s.evenodd else 0, s.cap if s.stroke else "", s.join if s.stroke else "", cmds])
    return rows


def _stripe_rows(cols, h, parts=None):
    parts = parts or [1] * len(cols)
    tot = sum(parts)
    out, y = [], 0.0
    for c, p in zip(cols, parts):
        hh = h * p / tot
        out.append(Shape(rect(0, y, 1000, hh + (0.6 if y + hh < h - 0.1 else 0)), fill=c))
        y += hh
    return out


PRIDE = [("X-PR-RAINBOW", "Rainbow Pride", 2 / 3, ["#E40303", "#FF8C00", "#FFED00", "#008026", "#24408E", "#732982"], None),
         ("X-PR-BAKER", "Original Rainbow Pride (8 Stripes)", 2 / 3, ["#FF69B4", "#FF0000", "#FF8E00", "#FFFF00", "#008E00", "#00C0C0", "#400098", "#8E008E"], None),
         ("X-PR-TRANS", "Transgender Pride", 3 / 5, ["#5BCEFA", "#F5A9B8", "#FFFFFF", "#F5A9B8", "#5BCEFA"], None),
         ("X-PR-BI", "Bisexual Pride", 3 / 5, ["#D60270", "#9B4F96", "#0038A8"], [2, 1, 2]),
         ("X-PR-PAN", "Pansexual Pride", 3 / 5, ["#FF218C", "#FFD800", "#21B1FF"], None),
         ("X-PR-ACE", "Asexual Pride", 3 / 5, ["#000000", "#A3A3A3", "#FFFFFF", "#800080"], None),
         ("X-PR-NB", "Nonbinary Pride", 3 / 5, ["#FCF434", "#FFFFFF", "#9C59D1", "#2C2C2C"], None),
         ("X-PR-LES", "Lesbian Pride", 3 / 5, ["#D52D00", "#FF9A56", "#FFFFFF", "#D362A4", "#A30262"], None),
         ("X-PR-GF", "Genderfluid Pride", 3 / 5, ["#FF76A4", "#FFFFFF", "#C011D7", "#000000", "#2F3CBE"], None),
         ("X-PR-AGENDER", "Agender Pride", 3 / 5, ["#000000", "#BCC4C7", "#FFFFFF", "#B7F684", "#FFFFFF", "#BCC4C7", "#000000"], None),
         ("X-PR-ARO", "Aromantic Pride", 3 / 5, ["#3DA542", "#A7D379", "#FFFFFF", "#A9A9A9", "#000000"], None)]

RACING = {"X-RC-CHECK": ("Chequered Flag", "End of the race or session"),
          "X-RC-GREEN": ("Green Flag", "Track clear, start"),
          "X-RC-YELLOW": ("Yellow Flag", "Danger, slow down, no overtaking"),
          "X-RC-RED": ("Red Flag", "Session stopped"),
          "X-RC-BLUE": ("Blue Flag", "Let a faster car pass"),
          "X-RC-WHITE": ("White Flag", "Slow vehicle on track"),
          "X-RC-BLACK": ("Black Flag", "Return to the pits"),
          "X-RC-MEATBALL": ("Black and Orange Flag", "Mechanical problem"),
          "X-RC-BW": ("Black and White Flag", "Warning for unsportsmanlike driving"),
          "X-RC-SURFACE": ("Red and Yellow Striped Flag", "Slippery track surface")}


def _racing_shapes(code, h):
    W_ = 1000
    if code == "X-RC-CHECK":
        out = [Shape(rect(0, 0, W_, h), fill="#FFFFFF")]
        cols, rows = 9, 6
        for i in range(rows):
            for j in range(cols):
                if (i + j) % 2 == 0:
                    out.append(Shape(rect(W_ * j / cols, h * i / rows, W_ / cols + 0.5, h / rows + 0.5), fill="#111111"))
        return out
    solid = {"X-RC-GREEN": "#00933C", "X-RC-YELLOW": "#FFD100", "X-RC-RED": "#D7141A", "X-RC-WHITE": "#FFFFFF", "X-RC-BLACK": "#111111"}
    if code in solid:
        return [Shape(rect(0, 0, W_, h), fill=solid[code])]
    if code == "X-RC-BLUE":
        return [Shape(rect(0, 0, W_, h), fill="#1E5BC6"),
                Shape(polygon([(0, h * 0.86), (0, h), (W_ * 0.12, h), (W_, h * 0.14), (W_, 0), (W_ * 0.88, 0)]), fill="#FFD100")]
    if code == "X-RC-MEATBALL":
        return [Shape(rect(0, 0, W_, h), fill="#111111"), Shape(circle(W_ / 2, h / 2, h * 0.3), fill="#FF7A00")]
    if code == "X-RC-BW":
        return [Shape(rect(0, 0, W_, h), fill="#FFFFFF"), Shape(polygon([(0, 0), (W_, 0), (0, h)]), fill="#111111")]
    if code == "X-RC-SURFACE":
        out = []
        for i in range(10):
            out.append(Shape(rect(W_ * i / 10, 0, W_ / 10 + 0.6, h), fill="#FFD100" if i % 2 == 0 else "#D7141A"))
        return out
    return []


def _bone(cx, cy, L, wd, ang, ink, bg):
    """A long bone: a gently waisted shaft ending in two rounded knobs of different sizes at each end."""
    c, s = math.cos(ang), math.sin(ang)
    P = lambda u, v: (cx + c * u - s * v, cy + s * u + c * v)
    sh1 = mix(ink, "#000000", 0.13)
    half = L / 2
    shaft = [P(-half + wd * 0.5, -wd * 0.34), P(-half * 0.55, -wd * 0.27), P(0, -wd * 0.24), P(half * 0.55, -wd * 0.27), P(half - wd * 0.5, -wd * 0.34),
             P(half - wd * 0.5, wd * 0.34), P(half * 0.55, wd * 0.27), P(0, wd * 0.24), P(-half * 0.55, wd * 0.27), P(-half + wd * 0.5, wd * 0.34)]
    knobs = []
    for e in (-1, 1):
        knobs.append((P(e * (half - wd * 0.12), -wd * 0.36), wd * 0.47))
        knobs.append((P(e * (half - wd * 0.2), wd * 0.4), wd * 0.41))
    out = []
    edge = wd * 0.09
    for (x, y), r in knobs:
        out.append(Shape(circle(x, y, r + edge), fill=bg))
    out.append(Shape(polygon(shaft), fill=bg, stroke=bg, width=edge * 2, join="round"))
    for (x, y), r in knobs:
        out.append(Shape(circle(x, y, r), fill=ink))
    out.append(Shape(polygon(shaft), fill=ink))
    for e in (-1, 1):                                # the notch between the two knobs, and shade on the lower knob
        x, y = P(e * (half + wd * 0.2), wd * 0.02)
        out.append(Shape(circle(x, y, wd * 0.13), fill=bg))
        out.append(Shape(circle(*P(e * (half - wd * 0.2), wd * 0.55), wd * 0.2), fill=sh1))
    out.append(Shape(polygon([P(-half + wd * 0.55, wd * 0.12), P(0, wd * 0.08), P(half - wd * 0.55, wd * 0.12),
                              P(half - wd * 0.55, wd * 0.3), P(0, wd * 0.22), P(-half + wd * 0.55, wd * 0.3)]), fill=sh1))
    return out


def _skull(cx, cy, R, ink, bg):
    """A front-on human skull: domed cranium, brow ridge, flaring cheekbones, deep rounded eye sockets, a heart shaped
    nasal opening, two rows of teeth with canines in a dark mouth, and a separate jaw. Two tones of shading give form."""
    P = lambda x, y: (cx + x * R, cy + y * R)
    sh1, sh2 = mix(ink, "#000000", 0.12), mix(ink, "#000000", 0.27)
    S = smooth_closed
    out = []
    cran = [P(0, -1.18), P(0.55, -1.08), P(0.88, -0.78), P(0.98, -0.38), P(0.94, -0.02), P(0.9, 0.18), P(0.93, 0.32),
            P(0.82, 0.43), P(0.64, 0.5), P(0.54, 0.62), P(0.5, 0.74), P(0, 0.72), P(-0.5, 0.74), P(-0.54, 0.62), P(-0.64, 0.5),
            P(-0.82, 0.43), P(-0.93, 0.32), P(-0.9, 0.18), P(-0.94, -0.02), P(-0.98, -0.38), P(-0.88, -0.78), P(-0.55, -1.08)]
    jaw = [P(-0.64, 0.44), P(-0.56, 0.7), P(0, 0.76), P(0.56, 0.7), P(0.64, 0.44), P(0.7, 0.56), P(0.64, 0.88), P(0.5, 1.1),
           P(0.3, 1.23), P(0, 1.27), P(-0.3, 1.23), P(-0.5, 1.1), P(-0.64, 0.88), P(-0.7, 0.56)]
    edge = R * 0.07
    out.append(Shape(S(jaw), fill=bg, stroke=bg, width=edge * 2))
    out.append(Shape(S(cran), fill=bg, stroke=bg, width=edge * 2))
    out.append(Shape(S(jaw), fill=ink))
    out.append(Shape(S([P(0.62, 0.52), P(0.69, 0.6), P(0.66, 0.88), P(0.53, 1.07), P(0.3, 1.19), P(0.36, 1.07), P(0.52, 0.9), P(0.58, 0.7)]), fill=sh1))
    out.append(Shape(S([P(-0.16, 1.14), P(0, 1.18), P(0.16, 1.14), P(0, 1.21)]), fill=sh1))
    out.append(Shape(S(cran), fill=ink))
    # form shading: right side of the dome, temples, under the cheekbones
    out.append(Shape(S([P(0.5, -1.05), P(0.85, -0.76), P(0.96, -0.38), P(0.92, -0.02), P(0.86, 0.14), P(0.78, -0.04),
                        P(0.84, -0.38), P(0.74, -0.76)]), fill=sh1))
    for sx in (-1, 1):
        out.append(Shape(S([P(sx * 0.93, -0.16), P(sx * 0.89, 0.14), P(sx * 0.79, 0.24), P(sx * 0.77, 0.02)]), fill=sh2 if sx > 0 else sh1))
        out.append(Shape(S([P(sx * 0.82, 0.43), P(sx * 0.64, 0.5), P(sx * 0.55, 0.62), P(sx * 0.5, 0.72), P(sx * 0.45, 0.6), P(sx * 0.6, 0.45)]), fill=sh1))
    for sx in (-1, 1):                                # brow ridge shadow
        out.append(Shape(S([P(sx * 0.1, -0.26), P(sx * 0.3, -0.46), P(sx * 0.62, -0.47), P(sx * 0.8, -0.3), P(sx * 0.62, -0.38), P(sx * 0.3, -0.36)]), fill=sh1))
    for sx in (-1, 1):                                # eye sockets: big, round, tilted down toward the nose
        eye = [P(sx * 0.08, -0.06), P(sx * 0.16, -0.28), P(sx * 0.4, -0.36), P(sx * 0.64, -0.29), P(sx * 0.72, -0.08), P(sx * 0.62, 0.13),
               P(sx * 0.4, 0.19), P(sx * 0.19, 0.13)]
        out.append(Shape(S(eye), fill=bg))
    for sx in (-1, 1):                                # cheekbone line
        out.append(Shape(smooth_open([P(sx * 0.86, 0.3), P(sx * 0.66, 0.35), P(sx * 0.48, 0.31)]), stroke=sh2, width=R * 0.03, cap="round"))
    nose = [P(0, 0.13), P(0.07, 0.22), P(0.13, 0.36), P(0.12, 0.46), P(0.05, 0.49), P(0, 0.44), P(-0.05, 0.49), P(-0.12, 0.46),
            P(-0.13, 0.36), P(-0.07, 0.22)]
    out.append(Shape(S(nose), fill=bg))
    # mouth: a dark gap holding two rows of teeth with canines
    out.append(Shape(S([P(-0.47, 0.6), P(0, 0.58), P(0.47, 0.6), P(0.5, 0.79), P(0.46, 0.97), P(0, 1.0), P(-0.46, 0.97), P(-0.5, 0.79)]), fill=bg))
    n = 8
    for i in range(n):
        x0 = -0.44 + 0.88 * i / n + 0.014
        x1 = -0.44 + 0.88 * (i + 1) / n - 0.014
        xm = (x0 + x1) / 2
        canine = i in (1, n - 2)
        arch = 0.04 * abs((i + 0.5) / n - 0.5) * 2       # the rows curve back at the sides
        ub = 0.78 - arch + (0.035 if canine else 0)
        out.append(Shape(polygon([P(x0, 0.59), P(x1, 0.59), P(x1, ub - 0.025), P(xm + 0.015, ub), P(xm - 0.015, ub), P(x0, ub - 0.025)]), fill=ink))
        lt = 0.82 + arch
        out.append(Shape(polygon([P(x0, lt + 0.02), P(xm - 0.015, lt), P(xm + 0.015, lt), P(x1, lt + 0.02), P(x1, 0.985 - arch * 0.5), P(x0, 0.985 - arch * 0.5)]), fill=ink))
    out.append(Shape(S([P(-0.48, 0.58), P(0, 0.555), P(0.48, 0.58), P(0.48, 0.62), P(0, 0.6), P(-0.48, 0.62)]), fill=sh1))
    out.append(Shape(smooth_open([P(0.22, -1.12), P(0.28, -0.98), P(0.22, -0.88), P(0.3, -0.74)]), stroke=sh2, width=R * 0.022, cap="round"))
    return out


def _skull_shapes(h, bg="#111111", ink="#F3EFE4"):
    """A classic Jolly Roger drawn here from scratch: a shaded skull above crossed bones."""
    out = [Shape(rect(0, 0, 1000, h), fill=bg)]
    R = h * 0.19
    cx, cy = 500, h * 0.37
    for a in (0.52, -0.52):
        out += _bone(cx, cy + R * 1.78, R * 3.4, R * 0.4, a, ink, bg)
    out += _skull(cx, cy, R, ink, bg)
    return out


_SPECIAL_DONE = []


def _add_special():
    """Put the drawn flags into the flag table (codes starting X-), so every look can use them."""
    if _SPECIAL_DONE:
        return
    t = flagdata.table()
    for code, name, r, cols, parts in PRIDE:
        h = 1000 * r
        t[code] = [name + " Flag", "Pride", "Pride", "", round(h, 2), _pack_rows(_stripe_rows(cols, h, parts))]
    for code, (name, _m) in RACING.items():
        h = 1000 * 2 / 3
        t[code] = [name, "Racing", "Racing", "", round(h, 2), _pack_rows(_racing_shapes(code, h))]
    t["X-JR"] = ["Jolly Roger Pirate Flag", "Pirate", "Pirate", "", 600.0, _pack_rows(_skull_shapes(600.0))]
    _SPECIAL_DONE.append(1)


def special_codes(kind):
    _add_special()
    pre = {"pride": "X-PR-", "racing": "X-RC-", "pirate": "X-JR"}[kind]
    return sorted(c for c in flagdata.table() if c.startswith(pre))


SPECIAL_LOOKS = ["flat", "flat", "waving", "waving", "round", "heart", "closeup", "pin", "icon"]


def _special_single(rng, W, H, pal, code, style, word, tags, desc):
    look = rng.choice(SPECIAL_LOOKS if code.startswith("X-PR") else ["flat", "flat", "waving", "waving", "closeup", "round", "icon"])
    fn = {"flat": flag_exact, "waving": flag_waving, "round": flag_round, "heart": flag_heart, "closeup": flag_closeup,
          "pin": flag_pin, "icon": flag_icon}[look]
    doc, inf = fn(rng, W, H, pal, code=code)
    n = info(code)[0]
    lw = {"flat": "", "waving": "Waving ", "round": "Round ", "heart": "Heart Shaped ", "closeup": "Close-Up of a Waving ",
          "pin": "Map Pin With ", "icon": ""}[look]
    tail = {"flat": "Flat Vector Illustration Isolated on White", "waving": "Fabric Folds Vector Illustration",
            "round": "Circle Button Icon Vector", "heart": "Love Symbol Vector Icon", "closeup": "Full Frame Silk Background",
            "pin": "Location Marker Icon", "icon": "Square Icon Vector"}[look]
    title = f"{lw}{n}, {word} {tail}"
    look_tags = {"waving": ["waving flag", "wind", "fabric"], "round": ["round", "button", "badge"], "heart": ["heart", "love"],
                 "closeup": ["close up", "background", "silk", "fabric"], "pin": ["map pin", "location"], "icon": ["icon", "square"]}.get(look, [])
    inf.update(style=style, subject=n.lower(), motifs=[word.lower(), "flag"], tags=tags + look_tags + ["flag", "banner", "symbol"],
               must=[tags[0], "flag"], title_parts=(title, [n, f"{n} {word}"], desc), generic_key="object" if look != "closeup" else "background")
    return doc, inf


PRIDE_TAGS = ["pride flag", "lgbtq", "lgbt", "pride", "pride month", "equality", "diversity", "inclusion", "love", "rainbow", "queer",
              "community", "june"]


def pride_flag(rng, W, H, pal):
    code = rng.choice(special_codes("pride") + ["X-PR-RAINBOW"] * 3)
    n = info(code)[0]
    extra = [n.lower(), n.lower().replace(" flag", "")]
    return _special_single(rng, W, H, pal, code, "pride_flag", "Pride Symbol", extra + PRIDE_TAGS,
                           f"The {n.lower()}, an LGBTQ pride symbol.")


def pride_flags_set(rng, W, H, pal):
    _add_special()
    cs = special_codes("pride")
    order = ["X-PR-RAINBOW", "X-PR-BAKER", "X-PR-TRANS", "X-PR-BI", "X-PR-PAN", "X-PR-LES", "X-PR-ACE", "X-PR-NB", "X-PR-GF", "X-PR-AGENDER", "X-PR-ARO"]
    cs = [c for c in order if c in cs]
    look = rng.choice(["flat", "waving", "heart", "round"])
    n = len(cs)
    doc = Doc(W, H, "#FFFFFF")
    m = min(W, H)
    head = rng.random() < 0.5
    top = m * (0.13 if head else 0.05)
    if head:
        _text(doc, "Title", "PRIDE FLAGS", W / 2, m * 0.07, m * 0.045, W * 0.86, "#1E2430", "bebas")
    cells = _cells(n, W, H, top, m * 0.04, m * 0.05, 0.95 if look in ("flat", "waving") else 1.25)
    cap = None
    for i, (cx, cy, cw, ch) in enumerate(cells):
        code = cs[i]
        name = info(code)[0].replace(" Pride Flag", "").replace(" Flag", "")
        if look in ("flat", "waving"):
            box_w = min(cw * 0.8, ch * 0.62 / 0.6667)
            r = ratio(code)
            fw, fh = box_w, box_w * r
            fx, fy = cx + (cw - fw) / 2, cy + ch * 0.06
            shapes = flag_shapes(code, fx, fy, fw)
            if look == "waving":
                shapes = _wave_shapes(shapes, fx, fy, fw, fh, 0.07, 1.4, rng.uniform(0, math.tau), False, size=fw / W)
            elif _light_edge(code):
                shapes.append(Shape(rect(fx, fy, fw, fh), stroke="#D3D6DB", width=fw * 0.004))
            for s in shapes:
                doc.add("Flags", s)
            cap = cap or ch * 0.075
            _label(doc, "Names", name, cx + cw / 2, fy + box_w * 0.6667 + cap * 1.1, cap, cw * 0.92, "#2A2E35")
        else:
            s = min(cw, ch / 1.25) * 0.78
            cap = cap or s * 0.12
            _badge(doc, "Flags", "heart" if look == "heart" else "square", code, cx + cw / 2, cy + s * 0.58, s)
            if look == "round":
                pass
            _label(doc, "Names", name, cx + cw / 2, cy + s * 1.2, cap, cw * 0.92, "#2A2E35")
    lw = {"flat": "", "waving": "Waving ", "heart": "Heart Shaped ", "round": "Square "}[look]
    title = rng.choice([f"{lw}Pride Flags Vector Set, {n} Pride Flags With Names",
                        f"Set of {n} {lw}Pride Flags, Rainbow, Transgender, Bisexual and More, Vector"])
    return doc, _info("pride_flags_set", "lgbtq pride flags", ["pride flags", "set"],
                      ["pride flags", "lgbtq flags", "flag set", "rainbow flag", "transgender flag", "bisexual flag", "pansexual flag",
                       "nonbinary flag", "lesbian flag", "asexual flag"] + PRIDE_TAGS, [], title,
                      ["Pride Flags Set", "LGBTQ Pride Flags"], f"A set of {n} LGBTQ pride flags with names.", key="icons")


def racing_flags(rng, W, H, pal):
    _add_special()
    look = rng.choice(["set", "set", "crossed"])
    m = min(W, H)
    doc = Doc(W, H, "#FFFFFF")
    if look == "crossed":                              # two chequered flags crossed on poles
        code = "X-RC-CHECK"
        r = ratio(code)
        fw = W * 0.3
        fh = fw * r
        cx, cy = W / 2, H * 0.62
        L = H * 0.75
        for side in (-1, 1):
            ang = math.radians(-90 + side * 28)
            tx, ty = cx + math.cos(ang) * L * 0.55, cy + math.sin(ang) * L * 0.55
            bx, by = cx - math.cos(ang) * L * 0.4, cy - math.sin(ang) * L * 0.4
            doc.add("Poles", Shape(polygon([(bx, by), (tx, ty)], closed=False), stroke="#55595F", width=m * 0.014, cap="round"))
            doc.add("Poles", Shape(circle(tx, ty, m * 0.014), fill="#C9A227"))
            x0 = tx if side > 0 else tx - fw
            sh = flag_shapes(code, 0, 0, fw)
            if side < 0:                               # the left flag flies to the left
                sh = [_restyle(q, path=q.path.map(lambda X, Y: (fw - X, Y))) for q in sh]
            sh = [_restyle(q, path=q.path.translate(x0, ty)) for q in sh]
            for q in _wave_shapes(sh, x0, ty, fw, fh, 0.08, 1.3, 1.0 + side, False, size=fw / W):
                doc.add("Flags", q)
        title = rng.choice(["Crossed Chequered Racing Flags, Finish Line Motorsport Vector Icon",
                            "Two Waving Checkered Flags on Poles, Race Finish Symbol Vector Illustration"])
        return doc, _info("racing_flags", "crossed checkered flags", ["checkered flag", "racing"],
                          ["checkered flag", "chequered flag", "racing flag", "finish", "motorsport", "race", "winner", "speed", "rally",
                           "formula", "car racing", "competition", "victory", "black and white"], ["#111111", "#FFFFFF"], title,
                          ["Crossed Checkered Flags", "Racing Flags"], "Two crossed chequered racing flags.")
    cs = list(RACING)
    n = len(cs)
    meanings = rng.random() < 0.7
    cells = _cells(n, W, H, m * 0.05, m * 0.04, m * 0.05, 1.05 if meanings else 0.9)
    cap = None
    for i, (cx, cy, cw, ch) in enumerate(cells):
        code = cs[i]
        fw = min(cw * 0.72, ch * 0.5 / 0.6667)
        fh = fw * 2 / 3
        fx, fy = cx + (cw - fw) / 2, cy + ch * 0.05
        for s in flag_shapes(code, fx, fy, fw):
            doc.add("Flags", s)
        doc.add("Flags", Shape(rect(fx, fy, fw, fh), stroke="#C9CDD2", width=fw * 0.006))
        cap = cap or ch * 0.07
        nm, mean = RACING[code]
        bottom = _label(doc, "Names", nm, cx + cw / 2, fy + fh + cap * 1.0, cap, cw * 0.92, "#1E2430")
        if meanings:
            _label(doc, "Names", mean, cx + cw / 2, bottom + cap * 0.55, cap * 0.75, cw * 0.92, "#6B7280", "montserrat")
    title = rng.choice(["Motor Racing Flags and Their Meanings, Motorsport Signal Flags Vector Set",
                        "Set of 10 Racing Flags, Chequered, Yellow, Blue and More, Motorsport Vector Infographic"])
    return doc, _info("racing_flags", "motor racing flags", ["racing flags", "set"],
                      ["racing flags", "motorsport", "flag meanings", "checkered flag", "yellow flag", "blue flag", "red flag", "race",
                       "formula", "car racing", "track", "marshal", "signals", "infographic", "education"], [], title,
                      ["Racing Flags", "Motorsport Flags"], "The ten motor racing signal flags with their meanings.", key="infographic")


def pirate_flag(rng, W, H, pal):
    _add_special()
    return _special_single(rng, W, H, pal, "X-JR", "pirate_flag", "Skull and Crossbones",
                           ["jolly roger", "pirate flag", "skull and crossbones", "pirate", "skull", "crossbones", "danger", "sea", "ship",
                            "halloween", "adventure", "black flag", "treasure"], "A black Jolly Roger pirate flag with a skull and crossbones.")


# ------------------------------------------------------------------ national day banners
SCRIPT_FONTS_ = ("great_vibes", "dancing_script", "pacifico", "lobster", "kaushan")


def _fit_lines(lines, maxw):
    """Each (text, cap, colour, font) line fitted to maxw: a long line wraps onto two balanced lines before it would
    shrink much. Returns [(text, cap actually used, colour, font, space after)]."""
    from . import fonts
    out = []
    for txt, cap, col, font in lines:
        w = fonts.measure(font, txt, cap, keep_case=True)
        parts = [txt]
        if w > maxw * 1.25 and " " in txt:
            words = txt.split()
            best = None
            for i in range(1, len(words)):
                a_, b_ = " ".join(words[:i]), " ".join(words[i:])
                ww = max(fonts.measure(font, a_, cap, keep_case=True), fonts.measure(font, b_, cap, keep_case=True))
                if best is None or ww < best[0]:
                    best = (ww, [a_, b_])
            w, parts = best
        c2 = cap * min(1.0, maxw / max(w, 1))
        gap = 0.75 if font in SCRIPT_FONTS_ else 0.38      # script letters reach well past their cap height
        for k, p in enumerate(parts):
            out.append((p, c2, col, font, gap if k == len(parts) - 1 else 0.3))
    return out


def _stack(doc, layer, lines, cx, top, maxw):
    """Lines of lettering stacked under one another; returns the bottom."""
    y = top
    fitted = _fit_lines(lines, maxw)
    for i, (txt, c2, col, font, gap) in enumerate(fitted):
        if font in SCRIPT_FONTS_:
            y += c2 * 0.25
        _text(doc, layer, txt, cx, y + c2 / 2, c2, maxw, col, font)
        y += c2 * (1 + (gap if i < len(fitted) - 1 else 0))
    return y


def _stack_height(lines, maxw):
    fitted = _fit_lines(lines, maxw)
    tot = 0.0
    for i, (txt, c2, col, font, gap) in enumerate(fitted):
        tot += c2 * (1 + (gap if i < len(fitted) - 1 else 0)) + (c2 * 0.25 if font in SCRIPT_FONTS_ else 0)
    return tot


def national_day(rng, W, H, pal):
    """A national day banner: 'Happy Independence Day' style lettering with the country's flag, three layouts (a
    waving flag beside the words, a waving flag close-up behind a card, or a flag swoosh along the bottom), with the
    date or without. Holidays coming up in the next weeks are chosen most of the time."""
    soon = upcoming()
    pool = [h for h in HOLIDAYS if h[0] in flagdata.table()]
    h = rng.choice(soon) if soon and rng.random() < 0.7 else rng.choice(pool)
    code, hname = h[0], h[1]
    n = _name(code)
    d = next_date(h)
    show_date = rng.random() < 0.5
    show_country = hname in ("Independence Day", "Republic Day", "National Day", "Constitution Day", "Statehood Day",
                             "Liberation Day", "Revolution Day") or rng.random() < 0.4
    cols = _colours(code, 6)
    darks = [c for c in cols if luminance(c) < 0.35]
    ink = darks[0] if darks else "#1E2430"
    accent = next((c for c in cols if 0.05 < luminance(c) < 0.6 and c != ink), ink)
    m = min(W, H)
    layout = rng.choice(["side", "side", "closeup", "swoosh"])

    def lines_for(scale, ink_, acc_):
        out = []
        if h[4]:
            out.append((h[4].upper() if rng_case else h[4], scale * 0.1, acc_, "bebas" if rng_case else "great_vibes"))
        out.append((hname.upper(), scale * 0.16, ink_, title_font))
        if show_country and hname.lower().find(n.lower()) < 0:
            out.append((n.upper(), scale * 0.075, acc_, "montserrat_bold"))
        if h[5]:
            out.append((h[5], scale * 0.07, acc_, "great_vibes"))
        if show_date:
            out.append((date_text(h, d).upper(), scale * 0.06, ink_, "montserrat"))
        return out

    rng_case = rng.random() < 0.5
    title_font = rng.choice(["bebas", "abril", "montserrat_bold", "oswald"])
    if layout == "closeup":
        doc, _inf = flag_closeup(rng, W, H, pal, code=code)
        cw = W * 0.6
        ls = lines_for(min(cw * 1.15, H * 0.8), "#1E2430", accent)
        th = _stack_height(ls, cw * 0.84)
        if th > H * 0.62:
            ls = lines_for(min(cw * 1.15, H * 0.8) * H * 0.62 / th, "#1E2430", accent)
            th = _stack_height(ls, cw * 0.84)
        ch = th + m * 0.16
        x0, y0 = (W - cw) / 2, (H - ch) / 2
        doc.add("Card", Shape(rounded_rect(x0 + m * 0.01, y0 + m * 0.015, cw, ch, m * 0.03), fill=mix(cols[0], "#000000", 0.45)))
        doc.add("Card", Shape(rounded_rect(x0, y0, cw, ch, m * 0.03), fill="#FFFFFF"))
        _stack(doc, "Words", ls, W / 2, y0 + (ch - th) / 2, cw * 0.84)
    elif layout == "swoosh":                         # the words above a big waving flag, at its true proportions
        doc = Doc(W, H, "#FFFFFF")
        r = ratio(code)
        fh = H * 0.4
        fw = min(W * 0.86, fh / r)
        fh = fw * r
        x0, y0 = (W - fw) / 2, H * 0.94 - fh
        shapes = flag_shapes(code, x0, y0, fw)
        if _light_edge(code):
            shapes.insert(0, Shape(rect(x0 - fw * 0.002, y0 - fw * 0.002, fw * 1.004, fh + fw * 0.004), fill="#C9CDD2"))
        for q in _wave_shapes(shapes, x0, y0, fw, fh, 0.07, 1.4, rng.uniform(0, math.tau), False, size=fw / W):
            doc.add("Flag", q)
        ls = lines_for(min(W * 0.9, H * 0.9), ink, accent)
        area_h = y0 - H * 0.14
        th = _stack_height(ls, W * 0.82)
        if th > area_h:
            ls = lines_for(min(W * 0.9, H * 0.9) * area_h / th, ink, accent)
            th = _stack_height(ls, W * 0.82)
        _stack(doc, "Words", ls, W / 2, H * 0.06 + (area_h - th) / 2, W * 0.82)
    else:                                            # waving flag on the left, words on the right
        doc = Doc(W, H, rng.choice(["#FFFFFF", "#FFFFFF", mix(cols[0], "#FFFFFF", 0.92)]))
        r = ratio(code)
        fw = min(W * 0.46, H * 0.62 / r)
        fh = fw * r
        x0, y0 = W * 0.05, (H - fh) / 2
        shapes = flag_shapes(code, x0, y0, fw)
        if _light_edge(code):
            shapes.insert(0, Shape(rect(x0 - fw * 0.002, y0 - fw * 0.002, fw * 1.004, fh + fw * 0.004), fill="#C9CDD2"))
        for q in _wave_shapes(shapes, x0, y0, fw, fh, 0.07, 1.4, rng.uniform(0, math.tau), False, size=fw / W):
            doc.add("Flag", q)
        tx0 = x0 + fw + W * 0.05
        tw = W - tx0 - W * 0.05
        ls = lines_for(min(tw * 1.25, H * 0.8), ink, accent)
        th = _stack_height(ls, tw)
        if th > H * 0.8:
            ls = lines_for(min(tw * 1.25, H * 0.8) * H * 0.8 / th, ink, accent)
            th = _stack_height(ls, tw)
        _stack(doc, "Words", ls, tx0 + tw / 2, (H - th) / 2, tw)
    greet = (h[4] + " " if h[4] else "") + hname
    where = "" if hname.lower().find(n.lower()) >= 0 else f" {n}"
    dt = f", {date_text(h, d)}" if show_date else ""
    look = {"side": "Banner With Waving Flag", "closeup": "Card on a Waving Flag Background", "swoosh": "Banner With Waving Flag"}[layout]
    title = rng.choice([f"{greet}{where}{dt} {look} Vector Illustration",
                        f"{hname}{where} Greeting{dt}, {look}"])
    tags = [hname.lower(), f"{n.lower()} {hname.lower()}", f"{n.lower()} flag", n.lower(), "national day", "holiday", "celebration",
            "greeting", "banner", "card", "patriotic", "flag", "festive", MONTHS[d.month - 1].lower(), "poster", "social media"]
    if h[4]:
        tags.append(f"happy {hname.lower()}")
    return doc, _info("national_day", f"{hname} {n}", [hname.lower(), "flag"], tags, cols[:3], title,
                      [f"{greet}{where}", f"{hname} {n}"], f"A {hname} greeting for {n} with its flag.", key="card", bg="#FFFFFF")


STYLES = {"flag_exact": "Country flag (official proportions)", "flag_waving": "Waving flag", "flag_round": "Round flag button",
          "flag_heart": "Flag heart", "flag_map": "Country map filled with flag",
          "flag_set": "Flags set with names (region or world)", "flag_round_set": "Round flag icons set",
          "flag_bunting": "Flag bunting garland", "us_historic": "Historical American flags (Gadsden, Betsy Ross...)",
          "us_evolution": "Evolution of the American flag", "signal_flags": "Nautical signal flags A-Z",
          "flag_halftone": "Halftone dots flag", "flag_pixel": "Pixel art flag", "flag_lowpoly": "Low poly flag",
          "flag_torn": "Torn paper flag", "flag_stamp": "Postage stamp flag", "flag_pin": "Map pin flag",
          "flag_shield": "Shield flag", "flag_icon": "Square icon / star flag",
          "flag_waving_set": "Waving flags set", "flag_badge_set": "Flag hearts / shields / pins / icons set",
          "flag_bw": "Black and white flag / coloring page outline", "flag_bw_set": "Black and white flags set",
          "flag_pair": "Two flags side by side (diplomacy)",
          "flag_closeup": "Waving flag close-up (angled shots, silk folds)", "flag_sky": "Flags against the sky (blue, sunset, storm, night...; one, pairs, rows)",
          "national_day": "National day banner (Happy Independence Day...)",
          "pride_flag": "Pride flag (rainbow, trans, bi...)", "pride_flags_set": "Pride flags set",
          "racing_flags": "Motor racing flags and meanings", "pirate_flag": "Pirate flag (Jolly Roger)",
          "state_flag": "State, province, region or city flag (US, Canada, Germany...)", "state_map": "US state / Canadian province map filled with its flag",
          "state_flags_set": "State / province / region / city flags set"}
GENERATORS = {"flag_exact": flag_exact, "flag_waving": flag_waving, "flag_round": flag_round, "flag_heart": flag_heart,
              "flag_map": flag_map, "flag_set": flag_set, "flag_round_set": flag_round_set,
              "flag_bunting": flag_bunting, "us_historic": us_historic, "us_evolution": us_evolution, "signal_flags": signal_flags,
              "flag_halftone": flag_halftone, "flag_pixel": flag_pixel, "flag_lowpoly": flag_lowpoly, "flag_torn": flag_torn,
              "flag_stamp": flag_stamp, "flag_pin": flag_pin, "flag_shield": flag_shield, "flag_icon": flag_icon,
              "flag_waving_set": flag_waving_set, "flag_badge_set": flag_badge_set, "flag_bw": flag_bw, "flag_bw_set": flag_bw_set,
              "flag_pair": flag_pair,
              "flag_closeup": flag_closeup, "flag_sky": flag_sky,
              "national_day": national_day,
              "pride_flag": pride_flag, "pride_flags_set": pride_flags_set, "racing_flags": racing_flags, "pirate_flag": pirate_flag,
              "state_flag": state_flag, "state_map": state_map, "state_flags_set": state_flags_set}


def _again(name):
    """Made again in redo1: looked up when it is first drawn, as that module needs this one."""
    def gen(rng, W, H, pal=None):
        from . import redo1
        return getattr(redo1, name)(rng, W, H, pal)
    return gen


STYLES['flag_heart'], GENERATORS['flag_heart'] = 'Flag heart (glossy, waving, stitched)', _again('flag_heart')


from . import flagart as _flagart  # noqa: E402
STYLES.update(_flagart.STYLES)
GENERATORS.update(_flagart.GENERATORS)
ONE_FLAG += ["flag_half", "flag_dither", "flag_cmyk", "flag_brutal"]
from . import flagscene as _flagscene  # noqa: E402
STYLES.update(_flagscene.STYLES)
GENERATORS.update(_flagscene.GENERATORS)
ONE_FLAG += ["flag_fireworks", "flag_porch", "flag_street", "flag_fans", "flag_fan_set"]
from . import flagposter as _flagposter  # noqa: E402
STYLES.update(_flagposter.STYLES)
GENERATORS.update(_flagposter.GENERATORS)
ONE_FLAG += ["flag_type"]
from . import geoart94 as _geoart94  # noqa: E402
STYLES.update(_geoart94.STYLES)
GENERATORS.update(_geoart94.GENERATORS)
ONE_FLAG += ["flag_inks"]
