"""Real fonts for lettering. The outlines come from SIL Open Font License fonts, converted once into vsg/fontdata (licenses
in vsg/fontdata/LICENSES), and are drawn as filled vector shapes, so stock files never contain live fonts.

A design gets a pairing: a heading font for big text and a body font for small text. lettering.text() uses the active
pairing when there is one (set by batch.make_one from the Font option), otherwise the built-in rounded lettering."""
import contextvars
import importlib
import random
import re

from .core import Path, Shape

FONTS = {   # key: (label, kind)
    "great_vibes": ("Great Vibes (script)", "script"),
    "dancing_script": ("Dancing Script (script)", "script"),
    "pacifico": ("Pacifico (retro script)", "script"),
    "lobster": ("Lobster (bold script)", "script"),
    "caveat": ("Caveat (handwritten)", "hand"),
    "amatic": ("Amatic SC (hand drawn caps)", "hand"),
    "playfair": ("Playfair Display (elegant serif)", "serif"),
    "cinzel": ("Cinzel (classic roman)", "serif"),
    "abril": ("Abril Fatface (bold display)", "display"),
    "bebas": ("Bebas Neue (tall caps)", "display"),
    "oswald": ("Oswald (condensed)", "display"),
    "montserrat": ("Montserrat (clean sans)", "sans"),
    "montserrat_bold": ("Montserrat Bold (strong sans)", "sans"),
    "josefin": ("Josefin Sans (geometric)", "sans"),
    "fredoka": ("Fredoka (rounded, kids)", "rounded"),
    "kaushan": ("Kaushan Script (brush)", "script"),
    "shrikhand": ("Shrikhand (groovy 70s)", "display"),
    "arvo": ("Arvo (slab serif)", "serif"),
    "special_elite": ("Special Elite (typewriter)", "typewriter"),
    "permanent_marker": ("Permanent Marker (marker)", "hand"),
    "blackletter": ("UnifrakturMaguntia (blackletter)", "blackletter"),
}
# the Font option as shown in the app: label -> choice
OPTIONS = {"Auto (suits the design)": "auto", "🎲 Random font": "random", "Classic rounded (built in)": "classic",
           **{label: key for key, (label, _k) in FONTS.items()}}
# what to call a font style in keywords
STYLE_WORDS = {"script": ["script lettering", "calligraphy", "hand lettering"], "hand": ["handwritten", "hand lettering"],
               "serif": ["serif typography", "elegant typography"], "display": ["bold typography", "display font"],
               "sans": ["modern typography"], "rounded": ["rounded font", "playful typography"],
               "typewriter": ["typewriter font", "vintage typography"], "blackletter": ["blackletter", "gothic lettering"]}
# heading fonts that read best in Title Case rather than all capitals
TITLE_CASE = {"great_vibes", "dancing_script", "pacifico", "lobster", "caveat", "kaushan", "shrikhand", "blackletter"}
SMALL_WORDS = {"and", "of", "the", "a", "to", "in", "on", "for", "with", "at", "by"}

# pairings (heading, body) by kind of design: chosen at random per design when the Font option is Auto
PAIRS = {
    "wedding": [("great_vibes", "montserrat"), ("dancing_script", "montserrat"), ("playfair", "montserrat"),
                ("cinzel", "josefin"), ("great_vibes", "cinzel"), ("playfair", "josefin")],
    "card": [("great_vibes", "montserrat"), ("dancing_script", "montserrat_bold"), ("lobster", "montserrat"),
             ("playfair", "montserrat"), ("pacifico", "montserrat"), ("abril", "montserrat"), ("caveat", "montserrat"),
             ("kaushan", "montserrat"), ("shrikhand", "josefin")],
    "certificate": [("cinzel", "montserrat"), ("playfair", "montserrat"), ("cinzel", "josefin"), ("great_vibes", "cinzel")],
    "logo": [("cinzel", "montserrat"), ("playfair", "josefin"), ("bebas", "montserrat"), ("abril", "montserrat"),
             ("montserrat_bold", "montserrat"), ("josefin", "montserrat")],
    "poster": [("bebas", "montserrat"), ("abril", "montserrat"), ("oswald", "montserrat"), ("lobster", "montserrat"),
               ("pacifico", "montserrat"), ("montserrat_bold", "montserrat"), ("amatic", "josefin"), ("shrikhand", "montserrat"),
               ("permanent_marker", "montserrat"), ("kaushan", "oswald"), ("blackletter", "special_elite"), ("arvo", "montserrat")],
    "label": [("playfair", "montserrat"), ("pacifico", "montserrat"), ("lobster", "josefin"), ("cinzel", "montserrat"),
              ("dancing_script", "montserrat"), ("abril", "montserrat"), ("amatic", "montserrat"), ("arvo", "special_elite"),
              ("special_elite", "special_elite"), ("blackletter", "arvo"), ("shrikhand", "montserrat")],
    "worksheet": [("fredoka", "fredoka"), ("fredoka", "montserrat_bold"), ("caveat", "fredoka")],
    "planner": [("playfair", "montserrat"), ("dancing_script", "montserrat"), ("caveat", "montserrat"), ("bebas", "montserrat"),
                ("josefin", "montserrat"), ("amatic", "montserrat"), ("permanent_marker", "montserrat"), ("special_elite", "montserrat")],
    "map": [("cinzel", "cinzel"), ("playfair", "cinzel"), ("cinzel", "josefin"), ("blackletter", "cinzel"), ("special_elite", "special_elite")],
    "zodiac": [("cinzel", "josefin"), ("playfair", "montserrat"), ("josefin", "montserrat")],
    "social": [("montserrat_bold", "montserrat"), ("josefin", "josefin"), ("fredoka", "fredoka"), ("playfair", "montserrat")],
    "sports": [("bebas", "montserrat_bold"), ("oswald", "montserrat"), ("permanent_marker", "montserrat_bold")],
    "sale": [("bebas", "montserrat_bold"), ("oswald", "montserrat_bold"), ("montserrat_bold", "montserrat"), ("abril", "montserrat"),
             ("shrikhand", "montserrat_bold"), ("permanent_marker", "montserrat_bold"), ("lobster", "montserrat_bold"), None, None],
    "calendar": [("playfair", "montserrat"), ("josefin", "montserrat"), ("bebas", "montserrat"), ("montserrat_bold", "montserrat"),
                 ("dancing_script", "montserrat"), ("cinzel", "josefin"), ("arvo", "montserrat"), ("amatic", "josefin"), None],
    "document": [("montserrat_bold", "montserrat"), ("special_elite", "special_elite"), ("arvo", "montserrat"), ("josefin", "montserrat"),
                 ("oswald", "montserrat"), None],
    "chalk": [("caveat", "caveat"), ("amatic", "amatic"), ("permanent_marker", "caveat"), ("fredoka", "fredoka"), None],
    "any": [("playfair", "montserrat"), ("bebas", "montserrat"), ("montserrat_bold", "montserrat"), ("cinzel", "josefin"),
            ("abril", "montserrat"), ("josefin", "montserrat")],
}
# which designs use which pairings (by module name); designs not listed keep the built-in lettering on Auto
MODULE_PAIRS = {"wedding": "wedding", "cards": "card", "brand": "logo", "posters": "poster", "labels": "label",
                "worksheets": "worksheet", "planners": "planner", "kitchen": "planner", "fantasy": "map", "zodiac": "zodiac",
                "social": "social", "fields": "sports", "geometric": "zodiac", "packs": "worksheet",
                "sale": "sale", "calendars": "calendar", "finance": "document", "maps": "map", "retro": "card", "school": "chalk"}
STYLE_PAIRS = {"certificate": "certificate", "award_badges": "certificate", "laurels": "certificate",
               "monogram": "logo", "crest": "certificate", "year_kids": "worksheet", "blocks": "worksheet", "ticker_board": "sale",
               "blackfriday": "sale", "cybermonday": "sale"}

_active = contextvars.ContextVar("vector_studio_fonts", default=None)   # (heading key, body key) or None
_used = contextvars.ContextVar("vector_studio_fonts_used", default=None)
_size = contextvars.ContextVar("vector_studio_fonts_size", default=0)
_last = contextvars.ContextVar("vector_studio_fonts_last", default=None)   # (key, text as drawn, cap px) of the last line
_cache = {}


def font(key):
    m = _cache.get(key)
    if m is None:
        m = importlib.import_module(f".fontdata.{key}", __package__)
        m._paths = {}
        _cache[key] = m
    return m


def choose(module_name, style, choice, rng):
    """The (heading, body) pairing for a design, or None for the built-in lettering.
    choice: "auto" | "classic" | "random" | a font key."""
    if choice in (None, "", "classic"):
        return None
    if choice == "random":
        return rng.choice([p for ps in PAIRS.values() for p in ps])
    if choice in FONTS:
        kind = FONTS[choice][1]
        body = choice if kind in ("sans", "rounded", "typewriter") else ("josefin" if choice == "cinzel" else "montserrat")
        return (choice, body)
    group = STYLE_PAIRS.get(style) or MODULE_PAIRS.get(module_name.rsplit(".", 1)[-1])
    if not group:
        return None
    return rng.choice(PAIRS[group])


def activate(pair, doc_size=0):
    _used.set(set())
    _size.set(doc_size)
    return _active.set(pair)


def reset(token):
    _active.reset(token)


def last():
    return _last.get()


def set_last(v):
    _last.set(v)


def active():
    return _active.get()


def used_kinds():
    """Font kinds actually drawn in the design being built (for keywords)."""
    u = _used.get()
    return sorted({FONTS[k][1] for k in u}) if u else []


def used_fonts():
    u = _used.get()
    return sorted(u) if u else []


def pick(height, stroke, doc_size=None, role=None):
    """Heading font for big text, body font for small text (None = built-in lettering).
    role "heading" or "body" overrides the size rule."""
    pair = _active.get()
    if not pair:
        return None
    doc_size = doc_size or _size.get()
    big = role == "heading" or (role != "body" and doc_size and height >= doc_size * 0.032)
    if big:
        return pair[0]
    body = pair[1]
    if body == "montserrat" and stroke >= 1.75:
        body = "montserrat_bold"
    return body


def _glyph(f, ch):
    p = f._paths.get(ch)
    if p is not None:
        return p
    d = f.GLYPHS.get(ch)
    if d is None:
        f._paths[ch] = None
        return None
    cmds = []
    for m in re.finditer(r"([MLCZ])([^MLCZ]*)", d):
        op, nums = m.group(1), [int(v) for v in m.group(2).split()] if m.group(2).strip() else []
        cmds.append((op, nums))
    f._paths[ch] = cmds
    return cmds


KEEP_UPPER = {"RSVP", "DIY", "USA", "UK", "OZ", "NET", "WT", "AM", "PM", "ABC", "BTS", "FAQ", "VIP", "SALE", "NO", "XOXO"}


def case_for(key, s):
    if key in TITLE_CASE:
        words = s.split(" ")
        out = []
        for i, w in enumerate(words):
            lw = w.lower()
            if w.upper() in KEEP_UPPER and w.isupper():
                out.append(w.upper())
            elif i and lw in SMALL_WORDS:
                out.append(lw)
            else:
                out.append(lw[:1].upper() + lw[1:])
        return " ".join(out).replace(" And ", " and ")
    return s.upper()


def tracking(key, s):
    """Extra letter spacing (in em) for all-capital small text in sans and serif fonts."""
    if key in TITLE_CASE or key in ("bebas", "oswald", "abril", "amatic", "special_elite", "permanent_marker"):
        return 0.0
    return 0.06 if s.isupper() else 0.0


def measure(key, s, cap_px, keep_case=False):
    f = font(key)
    s = s if keep_case else case_for(key, s)
    k = cap_px / f.CAP
    tr = tracking(key, s) * f.UPM
    w = 0.0
    for i, ch in enumerate(s):
        w += f.ADV.get(ch, f.ADV.get(" ", f.UPM * 0.3)) + (tr if i < len(s) - 1 else 0)
        if i < len(s) - 1:
            w += f.KERN.get(ch + s[i + 1], 0)
    return w * k


def text(key, s, cx, cy, cap_px, max_width, color, keep_case=False):
    """Filled glyph shapes for one line centred on (cx, cy). cap_px = height of the capitals.
    keep_case draws the text exactly as given (chemical symbols, formulas) instead of the font's usual case.
    Returns (shapes, width, cap height actually used, the text as drawn)."""
    f = font(key)
    s = s if keep_case else case_for(key, s)
    if key in TITLE_CASE:
        cap_px *= 1.05                               # script capitals are tall but the lowercase is small
    w = measure(key, s, cap_px, keep_case=True)      # s is already in its final case
    if max_width and w > max_width:
        cap_px *= max_width / w
        w = max_width
    k = cap_px / f.CAP
    tr = tracking(key, s) * f.UPM
    x = cx - w / 2
    base = cy + cap_px / 2
    shapes = []
    for i, ch in enumerate(s):
        cmds = _glyph(f, ch)
        if cmds:
            p = Path()
            for op, n in cmds:
                if op == "M":
                    p.M(x + n[0] * k, base - n[1] * k)
                elif op == "L":
                    p.L(x + n[0] * k, base - n[1] * k)
                elif op == "C":
                    p.C(x + n[0] * k, base - n[1] * k, x + n[2] * k, base - n[3] * k, x + n[4] * k, base - n[5] * k)
                else:
                    p.Z()
            if p.cmds:
                shapes.append(Shape(p, fill=color, evenodd=True))
        x += (f.ADV.get(ch, f.UPM * 0.3) + (tr if i < len(s) - 1 else 0)) * k
        if i < len(s) - 1:
            x += f.KERN.get(ch + s[i + 1], 0) * k
    u = _used.get()
    if u is not None:
        u.add(key)
    _last.set((key, s, cap_px))
    return shapes, w, cap_px, s


def css(key):
    f = font(key)
    return f.FAMILY, f.WEIGHT
