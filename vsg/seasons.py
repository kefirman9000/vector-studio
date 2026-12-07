"""Seasonal packs: motifs, palettes, keywords and a make-ahead calendar.

Stock buyers shop for seasonal content weeks to months early, so the calendar
suggests seasons whose peak is 1-3 months away.
"""
import math

from .core import Path, polygon, rect, circle, ellipse, star, smooth_closed, arc

# ---------------------------------------------------------------- motifs
# Centered at (0, 0), about 1 unit across. Roles: fill (main color), accent
# (second color), ink (high-contrast color), light (light color), leaf (green),
# line / inkline (strokes), thick (heavy stroke), vein (background-colored stroke).


def mo_tree(rot=0):
    body = polygon([(0, -0.5), (0.27, -0.12), (0.14, -0.12), (0.4, 0.28), (-0.4, 0.28), (-0.14, -0.12), (-0.27, -0.12)])
    return [("leaf", body), ("ink", rect(-0.06, 0.28, 0.12, 0.16)), ("accent", star(0, -0.5, 0.11, 0.05, 5))], "christmas trees"


def mo_ornament(rot=0):
    out = [("fill", circle(0, 0.08, 0.36)), ("ink", rect(-0.09, -0.36, 0.18, 0.1))]
    for x, y in ((-0.14, 0.02), (0.14, 0.02), (0, 0.2), (0, -0.14)):
        out.append(("light", circle(x, y, 0.055)))
    return out, "christmas ornaments"


def mo_gift(rot=0):
    return [("fill", rect(-0.36, -0.14, 0.72, 0.56)), ("accent", rect(-0.07, -0.14, 0.14, 0.56)),
            ("fill", rect(-0.42, -0.3, 0.84, 0.17)), ("accent", rect(-0.07, -0.3, 0.14, 0.17)),
            ("accent", ellipse(-0.13, -0.37, 0.13, 0.07, 0.3)), ("accent", ellipse(0.13, -0.37, 0.13, 0.07, -0.3))], "gift boxes"


def mo_candy(rot=0):
    p = Path().M(0.12, 0.5).L(0.12, -0.2).C(0.12, -0.5, -0.28, -0.5, -0.28, -0.2)
    return [("thick", p.rotate(rot * 0.3, 0, 0))], "candy canes"


def mo_snowflake(rot=0):
    out = []
    for k in range(3):
        a = rot + k * math.pi / 3
        ca, sa = math.cos(a), math.sin(a)
        out.append(("line", polygon([(0.48 * ca, 0.48 * sa), (-0.48 * ca, -0.48 * sa)], closed=False)))
        for sgn in (1, -1):
            bx, by = sgn * 0.3 * ca, sgn * 0.3 * sa
            for d in (0.75, -0.75):
                b = a + (math.pi if sgn > 0 else 0) + d
                out.append(("line", polygon([(bx, by), (bx + 0.14 * math.cos(b), by + 0.14 * math.sin(b))], closed=False)))
    return out, "snowflakes"


def mo_star(rot=0):
    return [("accent", star(0, 0, 0.45, 0.2, 5, -math.pi / 2 + rot * 0.3))], "stars"


def mo_dot(rot=0):
    return [("accent", circle(0, 0, 0.22))], "dots"


def mo_heart(rot=0):
    p = Path().M(0, 0.45)
    p.C(-0.1, 0.38, -0.55, 0.1, -0.55, -0.15).C(-0.55, -0.38, -0.38, -0.5, -0.22, -0.5)
    p.C(-0.1, -0.5, -0.02, -0.43, 0, -0.32).C(0.02, -0.43, 0.1, -0.5, 0.22, -0.5)
    p.C(0.38, -0.5, 0.55, -0.38, 0.55, -0.15).C(0.55, 0.1, 0.1, 0.38, 0, 0.45).Z()
    return [("fill", p.rotate(rot * 0.4, 0, 0))], "hearts"


def mo_envelope(rot=0):
    body = rect(-0.42, -0.28, 0.84, 0.56)
    flap = polygon([(-0.42, -0.28), (0, 0.06), (0.42, -0.28)], closed=False)
    h = mo_heart()[0][0][1].scale(0.28).translate(0, 0.1)
    return [("light", body), ("inkline", body), ("inkline", flap), ("fill", h)], "love letters"


def mo_egg(rot=0):
    out = [("fill", ellipse(0, 0.04, 0.3, 0.42).rotate(rot * 0.3, 0, 0))]
    for x, y in ((-0.12, -0.08), (0.12, -0.08), (0, 0.12), (-0.13, 0.26), (0.13, 0.26)):
        out.append(("light", circle(x, y, 0.05).rotate(rot * 0.3, 0, 0)))
    return out, "easter eggs"


def mo_bunny(rot=0):
    return [("fill", ellipse(-0.12, -0.24, 0.09, 0.26, -0.15)), ("fill", ellipse(0.12, -0.24, 0.09, 0.26, 0.15)),
            ("light", ellipse(-0.12, -0.24, 0.04, 0.17, -0.15)), ("light", ellipse(0.12, -0.24, 0.04, 0.17, 0.15)),
            ("fill", circle(0, 0.16, 0.27)), ("ink", circle(-0.09, 0.12, 0.03)), ("ink", circle(0.09, 0.12, 0.03))], "bunnies"


def mo_tulip(rot=0):
    p = Path().M(-0.25, -0.35).L(-0.12, -0.2).L(0, -0.4).L(0.12, -0.2).L(0.25, -0.35)
    p.C(0.3, -0.05, 0.18, 0.08, 0, 0.08).C(-0.18, 0.08, -0.3, -0.05, -0.25, -0.35).Z()
    stem = polygon([(0, 0.08), (0, 0.5)], closed=False)
    leaf = Path().M(0, 0.4).C(0.12, 0.2, 0.28, 0.18, 0.32, 0.22).C(0.25, 0.35, 0.12, 0.42, 0, 0.4).Z()
    r = rot * 0.2
    return [("fill", p.rotate(r, 0, 0)), ("leafline", stem.rotate(r, 0, 0)), ("leaf", leaf.rotate(r, 0, 0))], "tulips"


def mo_flower(rot=0):
    out = []
    for k in range(5):
        a = rot + k * math.tau / 5
        out.append(("fill", ellipse(0.26 * math.cos(a), 0.26 * math.sin(a), 0.22, 0.16, a)))
    out.append(("accent", circle(0, 0, 0.13)))
    return out, "flowers"


def mo_daisy(rot=0):
    out = []
    for k in range(10):
        a = rot + k * math.tau / 10
        out.append(("light", ellipse(0.3 * math.cos(a), 0.3 * math.sin(a), 0.22, 0.07, a)))
    out.append(("accent", circle(0, 0, 0.12)))
    return out, "daisies"


def mo_leaf(rot=0):
    p = Path().M(0, -0.55).C(0.32, -0.3, 0.32, 0.25, 0, 0.55).C(-0.32, 0.25, -0.32, -0.3, 0, -0.55).Z()
    vein = polygon([(0, -0.35), (0, 0.42)], closed=False)
    return [("leaf", p.rotate(rot, 0, 0)), ("vein", vein.rotate(rot, 0, 0))], "leaves"


def mo_maple(rot=0):
    pts = []
    n = 5
    for i in range(n * 2):
        a = -math.pi / 2 + i * math.pi / n
        r = 0.46 if i % 2 == 0 else 0.2
        pts.append((r * math.cos(a), r * math.sin(a) - 0.04))
    body = smooth_closed(pts, tension=0.45)
    stem = polygon([(0, 0.1), (0.06, 0.52)], closed=False)
    return [("fill", body.rotate(rot, 0, 0)), ("inkline", stem.rotate(rot, 0, 0))], "autumn leaves"


def mo_acorn(rot=0):
    nut = ellipse(0, 0.12, 0.22, 0.3)
    cap = arc(0, -0.04, 0.29, math.pi, math.tau).Z()
    return [("fill", nut.rotate(rot * 0.3, 0, 0)), ("accent", cap.rotate(rot * 0.3, 0, 0)),
            ("inkline", polygon([(0, -0.33), (0.05, -0.45)], closed=False).rotate(rot * 0.3, 0, 0))], "acorns"


def mo_mushroom(rot=0):
    cap = arc(0, 0.02, 0.42, math.pi, math.tau).Z()
    return [("light", rect(-0.11, 0.0, 0.22, 0.38)), ("fill", cap), ("light", circle(-0.18, -0.14, 0.06)),
            ("light", circle(0.05, -0.25, 0.07)), ("light", circle(0.22, -0.1, 0.05))], "mushrooms"


def mo_sun(rot=0):
    out = [("fill", circle(0, 0, 0.24))]
    for k in range(8):
        a = rot + k * math.tau / 8
        out.append(("accent", polygon([(0.32 * math.cos(a - 0.18), 0.32 * math.sin(a - 0.18)),
                                       (0.5 * math.cos(a), 0.5 * math.sin(a)),
                                       (0.32 * math.cos(a + 0.18), 0.32 * math.sin(a + 0.18))])))
    return out, "suns"


def mo_watermelon(rot=0):
    rind = arc(0, -0.15, 0.46, 0, math.pi).Z()
    flesh = arc(0, -0.15, 0.38, 0, math.pi).Z()
    out = [("leaf", rind.rotate(rot * 0.3, 0, 0)), ("fill", flesh.rotate(rot * 0.3, 0, 0))]
    for x, y in ((-0.15, 0.0), (0.0, 0.08), (0.15, 0.0)):
        out.append(("ink", ellipse(x, y, 0.03, 0.05).rotate(rot * 0.3, 0, 0)))
    return out, "watermelons"


def mo_icecream(rot=0):
    return [("accent", polygon([(-0.2, -0.02), (0.2, -0.02), (0, 0.55)])),
            ("fill", circle(0, -0.18, 0.24)), ("light", circle(0.08, -0.26, 0.05))], "ice cream cones"


def mo_pumpkin(rot=0):
    return [("leaf", rect(-0.04, -0.4, 0.08, 0.16)),
            ("fill", ellipse(-0.18, 0.08, 0.22, 0.32)), ("fill", ellipse(0.18, 0.08, 0.22, 0.32)),
            ("fillvein", ellipse(0, 0.08, 0.22, 0.34))], "pumpkins"


def mo_bat(rot=0):
    half = [(0.05, -0.2), (0.09, -0.08), (0.24, -0.14), (0.52, -0.22), (0.46, 0.02), (0.36, 0.0),
            (0.28, 0.13), (0.18, 0.05), (0.09, 0.16), (0, 0.11)]
    pts = half + [(-x, y) for x, y in reversed(half[:-1])]
    return [("ink", polygon(pts).rotate(rot * 0.3, 0, 0))], "bats"


def mo_ghost(rot=0):
    p = Path().M(-0.3, 0.45).L(-0.3, -0.1).C(-0.3, -0.42, 0.3, -0.42, 0.3, -0.1).L(0.3, 0.45)
    p.L(0.2, 0.36).L(0.1, 0.45).L(0, 0.36).L(-0.1, 0.45).L(-0.2, 0.36).Z()
    r = rot * 0.25
    return [("light", p.rotate(r, 0, 0)), ("dark", ellipse(-0.1, -0.08, 0.045, 0.075).rotate(r, 0, 0)),
            ("dark", ellipse(0.1, -0.08, 0.045, 0.075).rotate(r, 0, 0))], "ghosts"


def crescent(R=0.45, a=1.1, cx=0.25):
    """Crescent opening to the right: outer arc through the left side, inner arc back."""
    p = Path()
    arc(0, 0, R, -a, a - math.tau, path=p)
    bx, by = R * math.cos(a) - cx, R * math.sin(a)
    r2 = math.hypot(bx, by)
    bb = math.atan2(by, bx)
    arc(cx, 0, r2, bb, math.tau - bb, path=p, move=False)
    return p.Z()


def mo_moon(rot=0):
    return [("accent", crescent().rotate(-0.5 + rot * 0.2, 0, 0))], "moons"


SEASONS = {
    "christmas": {
        "label": "Christmas", "peak": [12], "event": "Christmas",
        "motifs": [mo_tree, mo_gift, mo_ornament, mo_star, mo_snowflake, mo_candy, mo_dot],
        "keywords": ["christmas", "xmas", "holiday", "festive", "merry christmas", "winter", "new year", "noel", "december", "seasonal"],
        "palettes": [["#FBF6EE", "#C1272D", "#1F6E43", "#D4A537", "#0F3D2A", "#E8B4B0"],
                     ["#1F3D2B", "#C1272D", "#F4E9D8", "#D4A537", "#7FA88A", "#FFFFFF"],
                     ["#B3202A", "#FFFFFF", "#1F6E43", "#E9C46A", "#F4E9D8", "#0F3D2A"]],
    },
    "winter": {
        "label": "Winter", "peak": [12, 1, 2], "event": "winter",
        "motifs": [mo_snowflake, mo_star, mo_tree, mo_dot, mo_snowflake],
        "keywords": ["winter", "snow", "snowy", "cold", "frosty", "seasonal", "january", "holiday season", "ice", "cozy"],
        "palettes": [["#EAF2F8", "#2B4C7E", "#8EB8E5", "#5E81AC", "#C9D6DF", "#1B2A41"],
                     ["#1B2A41", "#FFFFFF", "#8EB8E5", "#C9D6DF", "#5E81AC", "#F4D35E"]],
    },
    "valentine": {
        "label": "Valentine's Day", "peak": [2], "event": "Valentine's Day",
        "motifs": [mo_heart, mo_envelope, mo_heart, mo_flower, mo_dot],
        "keywords": ["valentines day", "valentine", "love", "romantic", "romance", "february", "sweetheart", "anniversary", "be mine", "holiday"],
        "palettes": [["#FFF0F3", "#E63950", "#FF8FA3", "#C9184A", "#FFB3C1", "#590D22"],
                     ["#FDF6F0", "#D1495B", "#EDAE49", "#F4A6B5", "#7A1F3D", "#FFD6DD"],
                     ["#7A1F3D", "#FF8FA3", "#FFD6DD", "#E63950", "#FFFFFF", "#EDAE49"]],
    },
    "easter": {
        "label": "Easter", "peak": [3, 4], "event": "Easter",
        "motifs": [mo_egg, mo_bunny, mo_tulip, mo_flower, mo_egg, mo_dot],
        "keywords": ["easter", "easter egg", "spring", "springtime", "holiday", "april", "pastel", "bunny", "celebration", "seasonal"],
        "palettes": [["#FFFBF0", "#F49CB0", "#7FC8A9", "#F6C85F", "#A58BD6", "#6FA8DC"],
                     ["#F2FBF6", "#FF8F7A", "#6FB7E0", "#F2C94C", "#8CCB8C", "#B08BD9"]],
    },
    "spring": {
        "label": "Spring", "peak": [3, 4, 5], "event": "spring",
        "motifs": [mo_tulip, mo_flower, mo_daisy, mo_leaf, mo_dot],
        "keywords": ["spring", "springtime", "floral", "blossom", "bloom", "garden", "fresh", "nature", "botanical", "seasonal"],
        "palettes": [["#FAFFF5", "#F28FAD", "#FFD166", "#06A77D", "#A8DADC", "#3D405B"],
                     ["#F7FBEF", "#E9806E", "#F5CB5C", "#8AB17D", "#6CA6C1", "#2A9D8F"]],
    },
    "summer": {
        "label": "Summer", "peak": [6, 7, 8], "event": "summer",
        "motifs": [mo_sun, mo_watermelon, mo_icecream, mo_sun, mo_dot],
        "keywords": ["summer", "summertime", "sunny", "beach", "vacation", "holiday", "tropical", "fruit", "fun", "seasonal"],
        "palettes": [["#FFF9EC", "#FF6B6B", "#FFB703", "#2BB673", "#1A936F", "#FF9F1C"],
                     ["#E9F8F9", "#F94144", "#F9A03F", "#43AA8B", "#277DA1", "#F8961E"]],
    },
    "autumn": {
        "label": "Autumn", "peak": [9, 10, 11], "event": "autumn",
        "motifs": [mo_maple, mo_leaf, mo_acorn, mo_mushroom, mo_dot],
        "keywords": ["autumn", "fall", "thanksgiving", "harvest", "foliage", "september", "october", "november", "cozy", "seasonal"],
        "palettes": [["#FBF3E8", "#C8553D", "#E9A03B", "#7A4419", "#6B8F4E", "#D9A384"],
                     ["#2D2018", "#E07A2F", "#E9C46A", "#B5523B", "#8AB17D", "#F4E9D8"]],
    },
    "halloween": {
        "label": "Halloween", "peak": [10], "event": "Halloween",
        "motifs": [mo_pumpkin, mo_bat, mo_ghost, mo_moon, mo_star, mo_dot],
        "keywords": ["halloween", "spooky", "october", "trick or treat", "scary", "pumpkin", "holiday", "autumn", "night", "seasonal"],
        "palettes": [["#1A1423", "#F28C28", "#E9C46A", "#7B2CBF", "#4C8C4A", "#F4F1DE"],
                     ["#231B1B", "#FF7518", "#F4F1DE", "#6A994E", "#9D4EDD", "#FFD166"],
                     ["#FBF3E6", "#F28C28", "#2B2B2B", "#7B2CBF", "#6A994E", "#E9C46A"]],
    },
}

ICON_THEMES = {
    "christmas": ["m:tree", "m:ornament", "gift", "star", "snow", "m:candy", "bell", "heart", "moon"],
    "winter": ["snow", "star", "tree", "coffee", "thermo", "cloud", "moon", "wind", "home"],
    "valentine": ["heart", "gift", "mail", "flower", "star", "music", "coffee", "camera", "chat"],
    "easter": ["m:egg", "m:bunny", "flower", "m:tulip", "leaf", "sun", "heart", "gift", "star"],
    "spring": ["flower", "leaf", "sun", "drop", "rain", "tree", "umbrella", "cloud", "m:tulip"],
    "summer": ["sun", "umbrella", "drop", "camera", "pin", "m:icecream", "m:watermelon", "leaf", "flag"],
    "autumn": ["leaf", "m:maple", "m:acorn", "m:mushroom", "umbrella", "rain", "wind", "coffee", "cloud"],
    "halloween": ["m:pumpkin", "m:bat", "m:ghost", "moon", "star", "eye", "cloud", "bolt", "m:mushroom"],
}

MOTIF_BY_NAME = {"tree": mo_tree, "ornament": mo_ornament, "gift": mo_gift, "candy": mo_candy, "egg": mo_egg,
                 "bunny": mo_bunny, "tulip": mo_tulip, "maple": mo_maple, "acorn": mo_acorn, "mushroom": mo_mushroom,
                 "icecream": mo_icecream, "watermelon": mo_watermelon, "pumpkin": mo_pumpkin, "bat": mo_bat,
                 "ghost": mo_ghost}

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]


def make_now(month):
    """Seasons whose peak falls 1-3 months after `month` (1-12)."""
    ahead = {((month - 1 + k) % 12) + 1 for k in (1, 2, 3)}
    return [k for k, s in SEASONS.items() if ahead & set(s["peak"])]


def calendar_hint(month):
    keys = make_now(month)
    labels = [SEASONS[k]["label"] for k in keys]
    return f"Make now for upcoming demand ({MONTHS[month - 1]}): " + (", ".join(labels) if labels else "evergreen content")


# ---------------------------------------------------------------- painting motifs

def context(pal, rng):
    """Resolve motif roles to concrete colors for a palette."""
    from .core import contrast, shade, luminance
    from .palettes import color_name
    greens = ("green", "sage", "olive", "forest green", "emerald", "mint", "teal")
    leaf = next((c for c in pal.colors if color_name(c) in greens), None) or "#4C8C4A"
    ink = pal.ink()
    light = "#FFFFFF" if luminance(pal.bg) < 0.5 else shade(pal.bg, -0.06)
    if contrast(light, pal.bg) < 1.15:
        light = "#FFFFFF" if luminance(pal.bg) < 0.85 else shade(pal.bg, -0.12)
    dark = "#1E1E1E" if luminance(pal.bg) < 0.5 else ink
    return {"leaf": leaf, "ink": ink, "light": light, "dark": dark, "bg": pal.bg}


def paint(parts, s, x, y, col, accent, ctx):
    from .core import Shape
    out = []
    for role, p in parts:
        p = p.scale(s).translate(x, y)
        if role == "fill":
            out.append(Shape(p, fill=col))
        elif role == "fillvein":
            out.append(Shape(p, fill=col, stroke=ctx["bg"], width=s * 0.03))
        elif role in ("accent", "center"):
            out.append(Shape(p, fill=accent))
        elif role == "ink":
            out.append(Shape(p, fill=ctx["ink"]))
        elif role == "dark":
            out.append(Shape(p, fill=ctx["dark"]))
        elif role == "light":
            out.append(Shape(p, fill=ctx["light"]))
        elif role == "leaf":
            out.append(Shape(p, fill=ctx["leaf"]))
        elif role in ("leafline", "stemline"):
            out.append(Shape(p, stroke=ctx["leaf"], width=s * 0.06))
        elif role == "inkline":
            out.append(Shape(p, stroke=ctx["ink"], width=s * 0.05))
        elif role == "vein":
            out.append(Shape(p, stroke=ctx["bg"], width=s * 0.05))
        elif role == "thick":
            out.append(Shape(p, stroke=col, width=s * 0.16))
        else:  # line
            out.append(Shape(p, stroke=col, width=s * 0.08))
    return out
