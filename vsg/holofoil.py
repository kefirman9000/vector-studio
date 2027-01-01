"""Holographic foil, a category of its own: words, things, sets and pages that shimmer (holo.py, holoart.py, holothings.py), here for the holidays, numbers, whole pages of foil and seamless patterns."""
import dataclasses
import math
import random

import numpy as np

from . import params
from .core import Doc, Path, Shape, mix
from .holothings import SETS

TAU, F = math.tau, np.float32
SHEETS = {"auto": "Random", "crumpled": "Crumpled foil", "liquid": "Liquid", "waves": "Waves", "silk": "Soft folds", "ripples": "Ripples", "facets": "Facets", "hammered": "Small dents", "melt": "Melting bands"}
LAYS = {"auto": "Random", "set": "A set of icons", "one": "One big thing", "word": "A word with things round it"}
WORDS = {"halloween": "BOO, TRICK OR TREAT, SPOOKY, HALLOWEEN, EEK, GHOUL GANG, CREEP IT REAL, SPOOKY SEASON, FANGTASTIC, HEY BOO, WITCHY, OCTOBER 31, NO TRICKS JUST TREATS", "xmas": "JOY, MERRY, MERRY CHRISTMAS, NOEL, HO HO HO, LET IT SNOW, JINGLE, SLEIGH, BE MERRY, NAUGHTY, NICE, FROSTY, WINTER, HAPPY HOLIDAYS",
         "easter": "EASTER, HAPPY EASTER, HOP HOP, SOME BUNNY, EGG HUNT, HOPPY EASTER, SPRING, BUNNY, HELLO SPRING, BLOOM", "party": "HAPPY BIRTHDAY, BIRTHDAY GIRL, BIRTHDAY BOY, PARTY, CHEERS, CELEBRATE, YAY, HOORAY, CONGRATS, WOOHOO, MAKE A WISH, PARTY TIME, BDAY, HAPPY NEW YEAR",
         "space": "COSMIC, GALAXY, STARDUST, TO THE MOON, SPACED OUT, MOON CHILD, STARRY, ORBIT, LUNAR, SOLAR", "gadgets": "Y2K, DIAL UP, LOADING, ONLINE, BRB, TTYL, CTRL, GAME OVER, PLAY, REWIND, 2000S, OFFLINE", "shapes": "CHROME, GLOSS, FLUX, SHINE, WAVY, HOLO, FUTURE, AURA, GLOW",
         "zoo": "WILD, MEOW, WOOF, ROAR, PARTY ANIMAL, WILD THING, PAWS, PURRFECT, BEST FRIENDS, WILD AND FREE", "sea": "OCEAN, SEA YA, MERMAID, SPLASH, SALTY, DEEP BLUE, VITAMIN SEA, UNDER THE SEA, WAVES",
         "lucky": "LUCKY, GOOD LUCK, LUCKY GIRL, CHARMED, BLESSED, SO LUCKY, LUCKY DAY", "zodiac": "ARIES, TAURUS, GEMINI, LEO, VIRGO, LIBRA, SCORPIO, SAGITTARIUS, CAPRICORN, AQUARIUS, PISCES"}
WORDS = {k: [q.strip() for q in v.split(",")] for k, v in WORDS.items()}
WORDS["halloween"] = [q for q in WORDS["halloween"] if q != "NO TRICKS JUST TREATS"]
AGES = "1 2 3 4 5 6 7 8 9 10 13 15 16 18 20 21 25 30 35 40 45 50 60 65 70 75 80 90 100".split()
NUMBERS = [*AGES, *AGES, "2027", "2027", "2028", "2030", "0", "1ST", "NO 1", "365", "24/7"]
STYLE = {"halloween": "bling_holohalloween", "xmas": "bling_holoxmas", "easter": "bling_holoeaster", "party": "bling_holoparty", "space": "bling_holospace", "zodiac": "bling_holozodiac", "gadgets": "bling_hologadgets", "shapes": "bling_holoshapes", "lucky": "bling_hololucky", "zoo": "bling_holozoo", "sea": "bling_holosea"}
SAID = {"halloween": "Halloween", "xmas": "Christmas", "easter": "Easter", "party": "Birthday and Party", "space": "Space", "zodiac": "Zodiac Sign", "gadgets": "Retro Tech", "shapes": "Abstract Y2K", "lucky": "Good Luck", "zoo": "Cute Animal", "sea": "Ocean"}


def _word(rng, W, H, style, word, sets, name, tags, foil, page, stick, behind="none", heart="no"):
    """Letters of foil with other settings; what the user has set himself stays."""
    from . import holo
    foil, page = holo.neon(rng, foil, page)
    p, plain = params.get(), params.RenderParams()
    new = dict(word=p.word.strip() or word, hl_foil=foil, hl_page=page, hl_stick=stick, hl_behind=behind, hl_heart=heart)
    token = params.use(dataclasses.replace(p, **{k: v for k, v in new.items() if k == "word" or getattr(p, k) == getattr(plain, k)}))
    try:
        doc, info = holo._make(rng, W, H)
    finally:
        params.reset(token)
    full, shorts, desc = info["title_parts"]
    a, *rest = full.split(", ")
    info = dict(info, style=style, title_parts=(", ".join([a, name, *rest]), shorts, desc), tags=[*tags, *[q for q in info.get("tags", ()) if q not in tags]])
    return doc, info


def _about(key, rng, W, H, style):
    from . import bling as B, holoart, holo
    about = SETS[key]
    typed = bool(params.get().word.strip())
    lay = B._pick("hl_lay", "word" if typed else rng.choice(["set"] * 5 + ["one"] * 3 + ["word"] * 3))
    if lay == "word":
        foil = rng.choice(about[1])
        page = rng.choice(about[2])
        stick = key if key != "zodiac" else "space"
        return _word(rng, W, H, style, rng.choice(WORDS[key]), key, f"{SAID[key]} Typography", list(about[3]), foil, page if foil != "oil" or page not in holo.DARK else "swirl", stick)
    return (holoart._icon if lay == "one" else holoart._set)(rng, W, H, False, style, about)


def _number(rng, W, H, style):
    foil = rng.choice(["holo"] * 4 + ["candy", "candy", "ice", "gold", "gold", "silver", "pink", "ember", "opal"])
    page = rng.choice({"opal": ["hot", "black"], "gold": ["black", "blush", "pastel", "night"]}.get(foil, ["pastel", "blush", "peach", "black", "swirl", "mint"]))
    word = rng.choice(NUMBERS)
    name = "New Year Number Balloons" if word.startswith("20") and len(word) == 4 else f"Birthday Number Balloons" if word in AGES else "Number Balloons"
    return _word(rng, W, H, style, word, None, name, ["number", "numbers", "birthday", "anniversary", "balloon numbers", "party"], foil, page, rng.choice(["party"] * 4 + ["balloons", "none"]))


# ---------------------------------------------------------------- a whole page of foil
def _heights(kind, a, x, y, g, m):
    """How the sheet lies: its slopes across and down. x, y: 1 is the short side."""
    from .bling import _noise
    from .ugkit import gauss
    ny, nx = x.shape
    low = lambda k: _noise(a, ny, nx, m / k) - 0.5
    w = [g.uniform(0, TAU) for _ in range(9)]
    if kind in ("crumpled", "facets"):                                        # flat pieces, each tilted its own way, with soft edges
        gx, gy = np.zeros_like(x), np.zeros_like(x)
        wx, wy = (x + 0.10 * low(3), y + 0.10 * low(3)) if kind == "crumpled" else (x, y)
        for n, k, soft in (((2.6, 0.62, 0.020), (6, 0.34, 0.010), (13, 0.13, 0.005)) if kind == "crumpled" else ((4.5, 0.80, 0.0075),)):
            asp = x.max() - x.min(), y.max() - y.min()
            many = int(n * n * asp[0] * asp[1]) + 4
            px, py = a.uniform(x.min() - 0.1, x.max() + 0.1, many), a.uniform(y.min() - 0.1, y.max() + 0.1, many)
            tx, ty = a.normal(0, k, many), a.normal(0, k, many)
            best, who = np.full(x.shape, 9e9), np.zeros(x.shape, int)
            for i in range(many):
                d = (wx - px[i]) ** 2 + (wy - py[i]) ** 2
                who = np.where(d < best, i, who)
                best = np.minimum(best, d)
            gx += gauss(tx[who].astype(F), max(0.8, soft * m))
            gy += gauss(ty[who].astype(F), max(0.8, soft * m))
        return gx, gy
    if kind == "liquid":
        e, f = x + 0.55 * low(2.2), y + 0.55 * low(2.2)
        Z = 0.5 * np.sin(5.2 * e + 2.2 * f + w[0]) + 0.42 * np.sin(-3.1 * e + 6.0 * f + w[1]) + 0.24 * np.sin(8.8 * e + 6.2 * f + w[2]) + 0.12 * np.sin(-13 * e + 9 * f + w[3])
        k = 0.11
    elif kind == "waves":
        c = g.uniform(-0.6, 0.6)
        e, f = x * math.cos(c) + y * math.sin(c), y * math.cos(c) - x * math.sin(c)
        Z = np.sin(13 * f + 1.5 * np.sin(3.2 * e + w[0]) + 0.9 * np.sin(1.7 * e + w[1]))
        k = 0.085
    elif kind == "silk":
        c = g.uniform(-0.9, 0.9)
        e, f = x * math.cos(c) + y * math.sin(c) + 0.35 * low(2), y * math.cos(c) - x * math.sin(c) + 0.25 * low(2)
        Z = 0.60 * np.sin(6.5 * e + 1.6 * f + w[0]) + 0.34 * np.sin(12.5 * e - 2.8 * f + w[1]) * (0.55 + 0.45 * np.sin(2.1 * f + w[2])) + 0.08 * np.sin(25 * e + 5 * f + w[3])
        k = 0.14
    elif kind == "ripples":
        Z = 0
        for i in range(3):
            d = np.hypot(x - g.uniform(-0.8, 0.8), y - g.uniform(-0.5, 0.5))
            Z = Z + np.sin(g.uniform(15, 24) * d + w[i]) / (1 + 1.4 * d)
        k = 0.060
    elif kind == "hammered":
        Z = 2.6 * low(5) + 0.9 * low(9) + 1.6 * low(2.5)
        k = 0.060
    else:                                                                     # bands that melt downward
        e = x + 0.10 * np.sin(5 * y + w[0]) + 0.30 * low(3)
        Z = np.sin(15 * e + 1.8 * np.sin(4 * y + w[1] + 3 * low(3))) + 0.35 * np.sin(6 * y + w[2] + 3 * e)
        k = 0.080
    gy, gx = np.gradient(gauss(np.asarray(Z, F), 2.3 if kind == "melt" else 1.8) * m * k)
    return gx, gy


def _sheet(rng, W, H, style):
    from . import bling as B, film, holo, picks
    from .solids import _studio
    from .trippy import _over, _path
    from .ugkit import gauss
    g = random.Random(rng.getrandbits(40))
    a = np.random.default_rng(rng.getrandbits(32))
    kind = B._pick("hl_sheet", rng.choice(["crumpled"] * 4 + ["liquid"] * 4 + ["waves", "waves", "silk", "silk", "ripples", "facets", "facets", "hammered", "melt", "melt"]))
    kind = kind if kind in SHEETS and kind != "auto" else "crumpled"
    foil = B._pick("hl_foil", holo.neon(rng, rng.choice(["holo"] * 6 + ["opal"] * 3 + ["candy"] * 3 + ["ice"] * 3 + ["oil"] * 3 + ["ember", "ember", "green", "silver", "gold", "pink", "lilac"]), much=0.5)[0])
    foil = foil if foil in holo.FOIL else "holo"
    nx = 360
    s = max(W, H) / nx
    Y, X = np.mgrid[0:int(H / s) + 5, 0:int(W / s) + 5].astype(F)
    m = min(W, H) / s
    x, y = (X - X.max() / 2) / m, (Y - Y.max() / 2) / m
    gx, gy = _heights(kind, a, x, y, g, m)
    k = 1 / np.sqrt(gx * gx * 1.6 + gy * gy * 1.6 + 1)
    n1, n2, n3 = -gx * 1.26 * k, -gy * 1.26 * k, k
    rx, ry, rz = 2 * n3 * n1 + 0.22 * x, 2 * n3 * n2 + 0.22 * y, 2 * n3 * n3 - 1
    q = np.sqrt(rx * rx + ry * ry + rz * rz)
    rx, ry, rz = rx / q, ry / q, rz / q
    lit = np.clip(-0.48 * n1 - 0.66 * n2 + 0.58 * n3, 0, 1)
    drift = B._noise(a, *X.shape, int(m / 1.6))
    if foil in holo.RAIN:
        v = _studio(rx, ry, rz)

        def tone(p):
            t = 0.17 + 0.67 * (0.5 + 0.5 * np.sin(3.9 * ry + 2.7 * rx + 1.5 * x + 1.1 * y + 3.4 * drift + p + 1.2 * np.sin(2.1 * rx - 1.2 * y)))
            t = t * (1 - np.clip((0.17 - v) * 2.6, 0, 0.62))
            t = np.where(v > 0.66, t + (1 - t) * np.clip((v - 0.66) * 2.6, 0, 1), t)
            return gauss(np.clip(t, 0, 0.998).astype(F), 0.8)
    else:
        def tone(p):
            b = 0.16 * math.sin(p)
            v = _studio(rx * math.cos(b) + rz * math.sin(b), ry + 0.06 * (math.cos(p) - 1), rz * math.cos(b) - rx * math.sin(b))
            return gauss(np.clip(0.88 * v + 0.20 * lit + 0.04, 0, 0.998).astype(F), 0.8)
    C = holo.FOIL[foil]
    own = picks.get("back")
    if own:
        C = picks.spread(own, 7)
    cols = B._soft(B._steps(C, 110), 2.6, 120)
    doc = Doc(W, H, cols[0])
    doc.gems, doc.stars, doc.lit, doc.fronts, doc.foil = [], [], [], [], []
    t, back = tone(0.0), (-1.5 * s, -1.5 * s, s)
    low = int(float(t.min()) * len(cols))
    doc.background = cols[low]
    for i in range(low + 1, len(cols)):
        r = _path(_over(t * len(cols), i), back)
        if r is not None:
            doc.add("Foil", Shape(r, evenodd=True, fill=cols[i]))
    doc.foil.append((tone, np.full(t.shape, 4.0, F), back, film.colours(cols), None))
    doc.calm = True                                                           # (in a video the page stays where it is)
    B._reach(doc, W, H)
    B.thin.drawing(doc)
    what = {"crumpled": "Crumpled", "liquid": "Liquid", "waves": "Wavy", "silk": "Silky", "ripples": "Rippled", "facets": "Faceted", "hammered": "Hammered", "melt": "Melting"}[kind]
    name = f"{what} {holo.WHAT[foil]} Foil Background".replace("Foil Foil", "Foil")
    return doc, B._out(style, name, f"{name}, Iridescent Shiny Texture, Abstract Y2K Aesthetic Wallpaper", [name, f"{holo.WHAT[foil]} Texture", "Iridescent Foil Wallpaper"], f"A whole page of {what.lower()} foil in shifting colors.",
                       ["holographic" if foil in holo.RAIN else "metallic", "foil", "background", "texture", "iridescent", "wallpaper", "shiny", "gradient", "abstract", what.lower(), "y2k", "rainbow", "metallic", "hologram", "backdrop"], [C[len(C) // 2], C[2], C[-3]], doc.background)


# ---------------------------------------------------------------- a pattern without seams
FLAT = {"pastel": "#F3D3EA", "blush": "#FFC2D2", "mint": "#CDEFE2", "sky": "#C4E0FA", "butter": "#FFEFC4", "lilac": "#DCCBF7", "hot": "#FF4FA8", "night": "#1F1144", "black": "#0D0A12", "peach": "#FFD4BE", "white": "#F7F5FA"}


def _tile(rng, W, H, style):
    """Things strewn over the page; what crosses an edge comes in again on the other side."""
    from . import bling as B, holo, holoart, picks
    g = random.Random(rng.getrandbits(40))
    key = B._pick("hl_about", rng.choice(["love"] * 3 + ["y2k"] * 3 + [k for k in SETS if k not in ("zoo", "sea") or params.get().word_set >= holo.NEWER]))
    pool, name, tags = (holoart.LOVE, "Love", ["hearts", "valentine"]) if key == "love" else (holoart.Y2K, "Y2K", ["y2k"]) if key not in SETS else (SETS[key][0], SETS[key][4], SETS[key][3])
    foils = SETS[key][1] if key in SETS else ["holo", "holo", "candy", "ice", "silver", "pink"]
    foil = B._pick("hl_foil", holo.neon(rng, rng.choice(foils))[0])
    foil = foil if foil in holo.FOIL else "holo"
    other = holo.partner(rng, foil, key == "love")
    dark = key in ("halloween", "space", "zodiac") and rng.random() < 0.7 or rng.random() < 0.15
    bg = picks.one("page") or FLAT[rng.choice(["night", "black"] if dark else ["hot", "lilac"] if foil == "opal" else ["pastel", "blush", "mint", "sky", "butter", "lilac", "peach", "white", "hot"])]
    from .core import luminance
    dark = luminance(bg) < 0.25
    doc = Doc(W, H, bg)
    for n in ("Shadows", "Letters"):
        doc.layer(n)
    doc.gems, doc.stars, doc.lit, doc.fronts, doc.foil = [], [], [], [], []
    m = math.sqrt(W * H)
    pool = list(pool)
    g.shuffle(pool)
    at, i = [], 0
    doc.calm = True                                                           # (in a video nothing moves from its place, or the edges would not meet)
    big = m * rng.choice([0.072, 0.082, 0.092])
    way = lambda a, b, s: min(abs(a - b), s - abs(a - b))
    for size, many, air in ((big, 60, 1.16), (0.34 * big, 80, 1.5)):          # the things, then small stars and hearts between them
        n = 0
        for _ in range(5000):
            r = size * g.uniform(0.90, 1.10)
            x, y = g.uniform(0, W), g.uniform(0, H)
            if any(math.hypot(way(x, a, W), way(y, b, H)) < air * (r + c) for a, b, c, *_r in at):
                continue
            kind = pool[i % len(pool)] if size == big else g.choice({"halloween": ["star", "spark"], "xmas": ["star", "snowflake"], "love": ["heart", "spark"]}.get(key, ["star", "spark", "heart"]))
            i += size == big
            at.append((x, y, r, kind, g.uniform(-0.45, 0.45), g.random() < 0.5))
            n += 1
            if n >= many:
                break
    for x, y, r, kind, t, f in at:
        P = holoart.outline(kind, 0, 0, 1000, t)
        from .metalfin import bounds
        from .overprint import SC
        b = [q / SC / 1000 for q in bounds(P)]
        r = r * 1.9 / max(b[2] - b[0], b[3] - b[1], 1.7)
        for dx in (-W, 0, W):
            for dy in (-H, 0, H):
                u, v = x + dx, y + dy
                if u + 1.35 * r < 0 or u - 1.35 * r > W or v + 1.45 * r < 0 or v - 1.35 * r > H:
                    continue
                holoart.under(doc, holoart.outline(kind, u, v, r, t), r, bg, dark, "Shadows", False)
                holoart.draw(doc, g, kind, u, v, r, t, *((foil, other) if f else (other, foil)), "Letters", 0.50, 26)
    B.thin.drawing(doc)
    full = f"{holo.WHAT[foil]} {name} Seamless Pattern"
    return doc, B._out(style, full, f"{full}, Inflated 3D Foil Icons, Repeating Y2K Aesthetic Background", [full, f"{name} Foil Pattern", "Repeating Y2K Background"], f"Shiny foil things on a plain color; the pattern repeats without a seam.",
                       ["seamless", "pattern", "repeating", *tags, "holographic" if foil in holo.RAIN else "chrome", "3d", "foil", "balloon", "y2k", "wrapping paper", "fabric", "wallpaper", "iridescent", "background"], [holo.FOIL[foil][len(holo.FOIL[foil]) // 2], bg], bg)


SIGNS = {"auto": "Random", "az": "A to Z", "all": "A to Z and 0 to 9", "num": "0 to 9 and signs"}
FRAMES = {"auto": "Random", "heart": "Heart", "circle": "Circle", "star": "Star", "cloud": "Cloud", "box": "Rounded box", "arch": "Arch", "flower": "Flower", "spark": "Sparkle", "wavy": "Wavy box"}
TUBES = {"auto": "Random", "tube": "One thick tube", "two": "Two tubes", "balls": "Balls", "hearts": "Hearts", "stars": "Stars", "twist": "A twisted rope"}


def _abc(rng, W, H, style):
    """Every letter by itself, in rows, all at one size."""
    from . import bling as B, holo, holoart
    about = (None, ["holo"] * 5 + ["candy", "candy", "neon", "neon", "ice", "gold", "silver", "pink", "oil", "ember", "opal", "red"], ["pastel", "pastel", "blush", "mint", "peach", "night", "black", "chrome", "swirl"], ["alphabet", "letters", "font", "abc", "balloon letters"], "Alphabet")
    g, foil, other, page, dark, doc, at, C = holoart._begin(rng, W, H, False, about)
    what = B._pick("hl_signs", rng.choice(["az"] * 4 + ["all"] * 3 + ["num"] * 2))
    text = {"az": "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "all": "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", "num": "0123456789!?&%+"}.get(what, "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    font = B._pick("bl_font", rng.choice(["fredoka"] * 5 + ["shrikhand", "shrikhand", "montserrat_bold", "blackletter"]))
    heavy = {"fredoka": 0.030, "montserrat_bold": 0.012}.get(font, 0.0)
    L = []
    for c in text:
        try:
            G, _w = B._glyphs(c, font, heavy)
        except KeyError:
            continue
        if G:
            L.append([r for q in G for r in q])
    box = lambda R: (min(x for r in R for x, _y in r), min(y for r in R for _x, y in r), max(x for r in R for x, _y in r), max(y for r in R for _x, y in r))
    n = len(L)
    a = W / H
    nx = min(range(1, n + 1), key=lambda k: abs(math.log((k * 1.0) / math.ceil(n / k) / a)) + 0.35 * ((-n) % k) / k)
    ny = math.ceil(n / nx)
    lo, hi = min(box(R)[1] for R in L), max(box(R)[3] for R in L)
    wide = max(box(R)[2] - box(R)[0] for R in L)
    cx, cy = 0.94 * W / nx, 0.92 * H / ny
    f = min(0.88 * cy / (hi - lo), 0.95 * cx / wide)
    from .metalfin import off
    from .overprint import SC, _to_path
    from .core import polygon  # noqa: F401
    import pyclipper as pc
    cut = g.random() < 0.45
    hh = 0.62 * f * (hi - lo)
    for i, R in enumerate(L):
        row, col = divmod(i, nx)
        last = n - (ny - 1) * nx if row == ny - 1 else nx
        x, y = W / 2 + (col - (last - 1) / 2) * cx, H / 2 + (row - (ny - 1) / 2) * cy
        b = box(R)
        P = [[(int((x + (u - (b[0] + b[2]) / 2) * f) * SC), int((y + (v - (lo + hi) / 2) * f) * SC)) for u, v in r] for r in R]
        P = pc.SimplifyPolygons(P, pc.PFT_EVENODD)
        holoart.under(doc, P, 0.62 * hh, at(x, y), dark, "Stickers", cut)
        doc.add("Letters", Shape(_to_path(off(P, 0.010 * hh)), fill=mix(holo.FOIL[foil][0], holo.FOIL[foil][1], 0.45), evenodd=True))
        doc.group = len(doc.foil)
        holo._letters(doc, [P], 1.15 * hh, foil, g, 200, res=int(110 if n < 30 else 92), levels=46)
    name = f"{holo.WHAT[foil]} {'Number' if what == 'num' else 'Alphabet'} Set"
    full = {"az": "A to Z", "all": "A to Z and 0 to 9", "num": "0 to 9 and Signs"}.get(what, "A to Z")
    return holoart._end(doc, W, H, style, False, foil, C, name, f"{name}, {full}, Inflated 3D Foil Balloon Letters, Glossy Y2K Aesthetic Font", ["set", "typography", "numbers" if what != "az" else "uppercase", "characters"], about)


def _outline(kind, rx, ry):
    """The line of a frame, closed, about 0, 0."""
    from .airscenes import smooth
    from .holoart import _heart
    n = 240
    if kind == "heart":
        k = min(rx, ry * 1.06)
        return [(1.02 * k * x, 1.02 * k * (y + 0.02)) for x, y in _heart()[0]]
    if kind == "star":
        k = min(rx, ry) * 1.12
        P = [(k * (1 if i % 2 == 0 else 0.60) * math.sin(math.pi * i / 5), 0.07 * k - k * (1 if i % 2 == 0 else 0.60) * math.cos(math.pi * i / 5)) for i in range(10)]
        from .holoart import _round
        return [(x * k, y * k) for x, y in _round([[(x / k, y / k) for x, y in P]], 0.09)[0]]
    if kind in ("flower", "cloud"):
        k, e = (7, 0.115) if kind == "flower" else (9, 0.085)
        return [((rx if kind == "cloud" else min(rx, ry)) * (1 - e + e * (2 * abs(math.sin(k * t / 2)) - 0.5)) * math.cos(t), (ry if kind == "cloud" else min(rx, ry)) * (1 - e + e * (2 * abs(math.sin(k * t / 2)) - 0.5)) * math.sin(t)) for t in (TAU * i / n for i in range(n))]
    if kind == "spark":
        q = lambda v: math.copysign(abs(v) ** 2.8, v)
        return [(rx * 1.04 * q(math.cos(t)) , ry * 1.04 * q(math.sin(t))) for t in (TAU * i / n for i in range(n))]
    if kind == "circle":
        k = min(rx, ry)
        return [(k * math.cos(t), k * math.sin(t)) for t in (TAU * i / n for i in range(n))]
    if kind == "arch":
        w = min(rx, 0.80 * ry)
        return [(w * math.cos(t), -ry + w + w * math.sin(t)) for t in (math.pi + math.pi * i / 90 for i in range(91))] + [(w, ry - 0.16 * w + 0.0)] + [(w - 0.16 * w + 0.16 * w * math.cos(t), ry - 0.16 * w + 0.16 * w * math.sin(t)) for t in (math.pi / 2 * i / 12 for i in range(13))] + [(-w + 0.16 * w + 0.16 * w * math.cos(t), ry - 0.16 * w + 0.16 * w * math.sin(t)) for t in (math.pi / 2 + math.pi / 2 * i / 12 for i in range(13))]
    r = 0.30 * min(rx, ry)
    P = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 0.5), (-1, -1, 1.0), (1, -1, 1.5)):
        P += [(sx * (rx - r) + r * math.cos(math.pi * (a0 + 0.5 * i / 14)), sy * (ry - r) + r * math.sin(math.pi * (a0 + 0.5 * i / 14))) for i in range(15)]
    if kind == "wavy":
        P = _even(P, n)
        k = max(10, 2 * round((rx + ry) / min(rx, ry) * 3.4))
        return [(x * (1 + 0.035 * min(rx, ry) / rx * math.sin(TAU * k * i / n)), y * (1 + 0.035 * min(rx, ry) / ry * math.sin(TAU * k * i / n))) for i, (x, y) in enumerate(P)]
    return P


def _even(P, n):
    """n places at the same distance along a closed line."""
    Q = P + P[:1]
    d = [0.0]
    for a, b in zip(Q, Q[1:]):
        d.append(d[-1] + math.dist(a, b))
    X = np.interp(np.linspace(0, d[-1], n, endpoint=False), d, [q[0] for q in Q])
    Y = np.interp(np.linspace(0, d[-1], n, endpoint=False), d, [q[1] for q in Q])
    return list(zip(X.tolist(), Y.tolist()))


def _frame(rng, W, H, style):
    """A frame blown up of foil; its middle is free."""
    from . import bling as B, holo, holoart
    from .metalfin import off
    from .overprint import SC, _to_path
    import pyclipper as pc
    key = B._pick("hl_about", rng.choice(["love"] * 3 + ["y2k"] * 4 + ["xmas", "halloween", "easter", "party", "party", "space", "sea", "zoo"]))
    key = key if key in ABOUT and key != "auto" else "y2k"
    foils, pages = (SETS[key][1], SETS[key][2]) if key in SETS else (["holo", "holo", "candy", "neon", "silver", "pink"], ["pastel", "blush", "peach", "hot", "black", "swirl", "mint", "night"])
    tags = list(SETS[key][3]) if key in SETS else ["valentine", "love"] if key == "love" else ["y2k"]
    about = (None, foils, pages, tags, "Frame")
    g, foil, other, page, dark, doc, at, C = holoart._begin(rng, W, H, False, about)
    m = min(W, H)
    kind = B._pick("hl_frame", rng.choice({"love": ["heart"] * 3 + ["cloud", "circle"]}.get(key, ["circle", "star", "cloud", "cloud", "box", "box", "arch", "flower", "flower", "spark", "wavy", "wavy", "heart"])))
    kind = kind if kind in FRAMES and kind != "auto" else "box"
    how = B._pick("hl_tube", rng.choice(["tube"] * 4 + ["two"] * 2 + ["balls"] * 2 + ["twist"] * 2 + ["hearts" if key == "love" else "stars"]))
    w = 0.066 * m
    rx, ry = 0.5 * W - 0.115 * m, 0.5 * H - 0.115 * m
    if kind in ("box", "wavy", "cloud", "spark"):
        rx = min(rx, 1.55 * ry)
        ry = min(ry, 1.55 * rx)
    line = [(W / 2 + x, H / 2 + y) for x, y in _even(_outline(kind, rx, ry), 360)]
    I = [[(int(x * SC), int(y * SC)) for x, y in line]]
    I = I if pc.Orientation(I[0]) else [I[0][::-1]]
    ring = lambda a, b: pc.SimplifyPolygons(off(I, a) + [q[::-1] for q in off(I, b)], pc.PFT_EVENODD)
    inside = off(I, -0.2 * w)
    for i in range(8):                                                        # its shadow
        low = [[(x + int(0.10 * w * SC), y + int(0.42 * w * SC)) for x, y in q] for q in ring(w * (0.85 - 0.07 * i), -w * (0.85 - 0.07 * i))]
        doc.add("Stickers", Shape(_to_path(low), fill=mix(C[1], "#000000" if dark else "#4A2A72", 0.04 + 0.028 * i), evenodd=True))
    paper = "#FFFFFF" if not dark else mix(C[1], "#FFFFFF", 0.10)
    doc.add("Stickers", Shape(_to_path(inside), fill=mix(paper, C[0], 0.10 if not dark else 0), evenodd=True))
    for i in range(5):                                                        # and the shadow on what is inside
        doc.add("Stickers", Shape(_to_path(ring(0, -w * (1.15 - 0.10 * i))), fill=mix(mix(paper, C[0], 0.10 if not dark else 0), "#000000" if dark else "#6A4A92", 0.03 + 0.035 * i), evenodd=True))

    def part(P, f, h, res, lev=60):
        doc.add("Letters", Shape(_to_path(off(P, 0.03 * w)), fill=mix(holo.FOIL[f][0], holo.FOIL[f][1], 0.45), evenodd=True))
        holo._letters(doc, [P], h, f, g, 230, res=res, levels=lev)
    doc.group = 0
    if how in ("tube", "two"):
        for a, b, f in (((0.5, -0.5, foil),) if how == "tube" else ((0.66, 0.02, foil), (-0.10, -0.60, other))):
            part(ring(a * w, b * w), f, 5.0 * w * (a - b), 430)
    elif how == "twist":                                                      # two strands, piece over piece
        n = 2 * round(sum(math.dist(a, b) for a, b in zip(line, line[1:] + line[:1])) / (1.05 * w) / 2)
        Q = _even(line, n)
        for i, (x, y) in enumerate(Q):
            (a, b), (c, d) = Q[i - 1], Q[(i + 1) % n]
            t = math.atan2(d - b, c - a) + 0.62
            P = [[(int((x + 0.86 * w * math.cos(u) * math.cos(t) - 0.47 * w * math.sin(u) * math.sin(t)) * SC), int((y + 0.86 * w * math.cos(u) * math.sin(t) + 0.47 * w * math.sin(u) * math.cos(t)) * SC)) for u in (TAU * j / 40 for j in range(40))]]
            part(P, foil if i % 2 else other, 2.6 * w, 40, 30)
    else:
        n = round(sum(math.dist(a, b) for a, b in zip(line, line[1:] + line[:1])) / ((1.12 if how == "balls" else 1.42) * w))
        for i, (x, y) in enumerate(_even(line, n)):
            if how == "balls":
                k = 0.58 if i % 2 else 0.50
                part([[(int((x + k * w * math.cos(u)) * SC), int((y + k * w * math.sin(u)) * SC)) for u in (TAU * j / 40 for j in range(40))]], foil if i % 2 else other, 4.4 * w * k, 36, 30)
            else:
                holoart.draw(doc, g, how[:-1], x, y, 0.70 * w, g.uniform(-0.25, 0.25), foil if i % 2 else other, other, "Letters", 0.40, 28)
    pool = list(holoart.LOVE if key == "love" else holoart.Y2K if key not in SETS else SETS[key][0])
    g.shuffle(pool)
    spots = rng.choice([(0.125, 0.625), (0.375, 0.875), (0.125, 0.375, 0.625, 0.875), (0.10, 0.16, 0.60, 0.66)])
    for i, q in enumerate(spots):                                             # a few things sit on it
        t = TAU * q
        want = (W / 2 + 2 * W * math.cos(t), H / 2 + 2 * H * math.sin(t))
        x, y = min(line, key=lambda z: math.dist(z, want))
        r = m * (0.105 if i % 2 == 0 else 0.080)
        x, y = min(W - 1.12 * r, max(1.12 * r, x)), min(H - 1.15 * r, max(1.15 * r, y))
        a = g.uniform(-0.3, 0.3)
        holoart.under(doc, holoart.outline(pool[i], x, y, r, a), 0.6 * r, mix(C[1], "#FFFFFF", 0.2), dark, "Letters", False)
        holoart.draw(doc, g, pool[i], x, y, r, a, other, foil, "Letters", 0.75, 40)
    shape = {"box": "Rounded", "wavy": "Wavy", "arch": "Arch", "spark": "Sparkle"}.get(kind, kind.title())
    topic = {"love": "Love ", "y2k": "Y2K "}.get(key) or SETS[key][4] + " "
    name = f"{holo.WHAT[foil]} {topic}{shape} Frame"
    return holoart._end(doc, W, H, style, False, foil, C, name, f"{name}, Inflated 3D Foil Border With Copy Space, Glossy Y2K Aesthetic Template", ["frame", "border", "copy space", "template", "blank", kind if kind not in ("box", "spark") else "photo frame"], about)


def _styled(make, style):
    def design(rng, W, H, pal=None):
        from . import film
        one = lambda rng, W, H: make(rng, W, H, style)
        one.__module__ = style                                                # (film.py keeps what it has drawn by this name)
        return film.made(rng, W, H, one, film.shimmer) or one(rng, W, H)
    return design


from .holo import GENERATORS as _G, STYLES as _S  # noqa: E402
OWN = {"bling_holopage": "Holographic foil background", "bling_holonumber": "Foil number balloons", "bling_holohalloween": "Holographic Halloween", "bling_holoxmas": "Holographic Christmas", "bling_holoeaster": "Holographic Easter", "bling_holoparty": "Holographic birthday party", "bling_holospace": "Holographic sun, moon and planets",
       "bling_holozodiac": "Holographic zodiac signs", "bling_hologadgets": "Holographic gadgets of 2000", "bling_holoshapes": "Holographic abstract shapes", "bling_hololucky": "Holographic lucky charms", "bling_holozoo": "Holographic animals", "bling_holosea": "Holographic sea animals", "bling_holoabc": "Holographic foil alphabet and numbers", "bling_holoframe": "Holographic foil frame", "bling_holotile": "Seamless pattern of holographic foil icons"}
from . import neon90 as _n  # noqa: E402
STYLES = {**_S, **OWN, **_n.STYLES}
GENERATORS = {**_G, **_n.GENERATORS, "bling_holopage": _styled(_sheet, "bling_holopage"), "bling_holonumber": _styled(_number, "bling_holonumber"), "bling_holotile": _styled(_tile, "bling_holotile"), "bling_holoabc": _styled(_abc, "bling_holoabc"), "bling_holoframe": _styled(_frame, "bling_holoframe"),
              **{v: _styled(lambda rng, W, H, style, k=k: _about(k, rng, W, H, style), v) for k, v in STYLE.items()}}
ABOUT = {"auto": "Random", "love": "Love", "y2k": "Y2K", "halloween": "Halloween", "xmas": "Christmas", "easter": "Easter", "party": "Birthday party", "space": "Sun, moon and planets", "zodiac": "Zodiac signs", "gadgets": "Gadgets of 2000", "shapes": "Abstract shapes", "lucky": "Lucky charms", "zoo": "Animals", "sea": "Sea animals"}
from .holo import BEHIND, FOILS, HEARTO, PAGES, STICK  # noqa: E402
from .bling import FONTS  # noqa: E402
from .holoart import THINGS  # noqa: E402
OPTIONS = ((("bling_holoabc",), [("hl_signs", "Signs", SIGNS), ("bl_font", "Lettering", FONTS), ("hl_foil", "Foil", FOILS), ("hl_page", "Page", PAGES)]), (("bling_holoframe",), [("hl_frame", "Shape", FRAMES), ("hl_tube", "Made of", TUBES), ("hl_about", "With it", ABOUT), ("hl_foil", "Foil", FOILS), ("hl_page", "Page", PAGES)]),
           (("bling_holopage",), [("hl_sheet", "The foil is", SHEETS), ("hl_foil", "Foil", FOILS)]), (("bling_holotile",), [("hl_about", "About", ABOUT), ("hl_foil", "Foil", FOILS)]),
           (("bling_holonumber",), [("hl_foil", "Foil", FOILS), ("hl_page", "Page", PAGES), ("hl_stick", "Round it", STICK), ("hl_behind", "Behind the word", BEHIND)]),
           (tuple(STYLE.values()), [("hl_lay", "What it shows", LAYS), ("hl_foil", "Foil", FOILS), ("hl_page", "Page", PAGES)]),
           (("bling_holoicon", "bling_loveicon"), [("hl_thing", "Thing", THINGS), ("hl_foil", "Foil", FOILS), ("hl_page", "Page", PAGES)]), (("bling_holoset", "bling_loveset"), [("hl_foil", "Foil", FOILS), ("hl_page", "Page", PAGES)]))
