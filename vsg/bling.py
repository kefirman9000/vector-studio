"""Bling lettering: heavy letters set with stones, with a metal rim, a deep block and light that sparkles on them. Type a word (params.word); a / starts
a new line ("BIG MONEY / WORLD / TOUR"). General constructions: no real names, no labels of anybody.
  bling_diamond - packed diamonds in a gold rim
  bling_glitter - glitter letters on a deep dark block, in a hot glow
  bling_tour    - three lines: an arch, a small line, and a huge word below
  bling_cover   - the title of a mixtape: a frame of stones, fire or smoke behind it
  bling_chain   - the word hangs from a heavy link chain
  bling_gold    - polished gold or chrome, with a horizon in it; or candy paint, airbrushed flames, leopard
  bling_medal   - a round medallion on a chain
  bling_duo     - the front of an album: two lines arched round a sign or a ball
  bling_tags    - two dog tags on a chain of balls
  bling_pour    - a foam cup tips over, and purple syrup runs down the letters (drank.py)
  bling_head    - the reference head cast in gold behind the word, in glasses, with a crown or a chain (goldhead.py)
  bling_label   - the badge of a record label: words round a record, a name before it
  bling_sign    - warning signs and emblems of metal and stones
In videos the letters turn and the stones flash (sway.py asks for glints())."""
import contextvars
import math
import random

import numpy as np
import pyclipper as pc

from . import blingmore, blingpaint, blingwords, drank, emblems, fonts, goldhead, iris, japanart, japanese, jewel, jewels, moneyrain, neonpop, orbs, ownlogo, params, plate, realstones, shine, picks, slang, thin, walls, wordbank as _wb
from .core import Doc, Shape, circle, hex_to_rgb, luminance, mix, polygon, subpaths
from .geoart import AND, SUB, _clip, _grad, _out, _page
from .geoart11 import _steps
from .metalfin import bounds, dial, move, off, size
from .overprint import SC, _to_path

TAU = math.tau
BIGGER = contextvars.ContextVar("vector_studio_bling_page", default=3200.0)      # the short side of the page
SOLID = contextvars.ContextVar("vector_studio_bling_solid", default=False)      # drawn for bling3d.py: no block, the stones on a sheet of their own
METALS = {"auto": "Random", "gold": "Gold", "silver": "Silver", "rose": "Rose gold", "black": "Black steel", "blue": "Blue steel", "holo": "Holographic", "neon": "Neon rainbow"}
SIDES = {"auto": "Random", "metal": "The same metal", "glass": "Black glass", **jewels.SIDES}
FACES = {"auto": "Random", "diamonds": "Packed round stones", "iced": "Iced out: thousands of tiny stones", "baguette": "Long cut stones", "princess": "Square cut stones, side by side", "clusters": "Large and small stones", "chrome": "Black chrome", "steel": "Brushed steel with a hot light", "leaf": "Speckled metal, brushed where it shines", "halves": "Half stones, half brushed metal", **blingpaint.FACES, **iris.FACES, "fine": "Fine sparkling glitter", "glitter": "Glitter mosaic (big pieces)", "polished": "Polished metal", "candy": "Candy paint", "flames": "Airbrushed flames", "leopard": "Leopard print", "liquid": "Liquid metal", "horizon": "Two-tone chrome", "brushed": "Brushed metal, light streaks", "studs": "Single stones on metal", "lava": "Black with glowing cracks", "bulbs": "Light bulbs", **jewels.FACES, **neonpop.FACES}
STONES = {"auto": "Random", "diamond": "Diamonds", "canary": "Yellow diamonds", "ruby": "Rubies", "emerald": "Emeralds", "sapphire": "Sapphires", "pink": "Pink diamonds", "purple": "Amethysts", "black": "Black diamonds", "rainbow": "Rainbow"}
BENDS = {"auto": "Random", "bridge": "Arch, long at the ends", "arc": "Arc", "bulge": "Bulge", "pinch": "Pinched", "rise": "Growing", "wave": "Wave", "smile": "Hanging arc", "cradle": "Hanging arch, long at the ends", "straight": "Straight"}
FONTS = {"auto": "Random", "arvo": "Slab", "abril": "Fat serif", "shrikhand": "Fat italic", "bebas": "Tall", "montserrat_bold": "Wide", "blackletter": "Old English", "lobster": "Script"}
BACKS = {"auto": "Random", "black": "Plain black", "white": "Plain white", "fire": "Fire", "burst": "Explosion", "smoke": "Colored smoke", "gold": "Gold dust", "night": "Dark glow", "sunset": "Burning sunset", "storm": "Stormy sky", "gems": "A floor of diamonds", "bricks": "Brick wall", "foil": "Crumpled gold foil", "city": "City at night", "rays": "Beams of light", **walls.KINDS}
EDGES = {"auto": "Random", "black": "Black border", "full": "Full background", "frame": "Full background, frame of stones", "carved": "Carved gold frame"}
SET = {"none": "Off", "auto": "Random", "diamonds": "Packed round stones", "iced": "Iced out: thousands of tiny stones", "baguette": "Long cut stones", "princess": "Square cut stones, side by side", "clusters": "Large and small stones", "chrome": "Black chrome", "steel": "Brushed steel with a hot light", "leaf": "Speckled metal, brushed where it shines", "halves": "Half stones, half brushed metal", **blingpaint.FACES, **iris.FACES, "fine": "Fine sparkling glitter", "glitter": "Glitter mosaic (big pieces)", "polished": "Polished metal", "candy": "Candy paint", "flames": "Airbrushed flames", "leopard": "Leopard print", "liquid": "Liquid metal", "horizon": "Two-tone chrome", "brushed": "Brushed metal, light streaks", "studs": "Single stones on metal", "lava": "Black with glowing cracks", "bulbs": "Light bulbs"}      # for metal logos (bling_on)
LEANS = {"auto": "Random", "down": "Straight down", "left": "Down to the left", "right": "Down to the right", "deep": "Deep, to one point", **jewels.FACES}
OPTIONS = ((("bling_diamond", "bling_glitter", "bling_tour", "bling_cover", "bling_chain", "bling_gold", "bling_medal", "bling_duo", "bling_sign", "bling_tags", "bling_label", "bling_pour", "bling_plate", "bling_lines", "bling_halves", "bling_giant", "bling_love", *blingmore.STYLES, *japanart.STYLES),
            [("bl_plate", "Shape of the gold plate", plate.CUTS), ("bl_syrup", "Syrup", drank.KINDS), ("bl_clear", "Syrup: thick or clear", drank.CLEAR), ("bl_drank", "Syrup: color", drank.COLOURS), ("bl_cups", "Syrup: the cup", drank.CUPS), ("bl_blobs", "Syrup: how heavy", drank.BLOBS), ("bl_drips", "Syrup: how far it runs", drank.FAR), ("bl_pours", "Syrup in videos", drank.SHOW), ("bl_ride", "The cup in videos", drank.RIDE), ("bl_face", "The letters are", FACES), ("bl_stone", "Stones", STONES), ("bl_metal", "Metal", METALS), ("bl_border", "Border of the letters", jewel.BORDERS), ("bl_side", "Sides of the letters", SIDES), ("bl_color", "Coloring", neonpop.COLORS), ("bl_lang", "Words in", japanese.LANGS), ("bl_jp_font", "Japanese letters", japanese.FACES), ("bl_jp_way", "Japanese runs", japanese.WAYS), ("bl_font", "Lettering", FONTS), ("bl_bend", "Shape of the word", BENDS), ("bl_lean", "Block", LEANS), ("bl_back", "Background", BACKS), ("bl_edge", "Edge (covers, skies, diamonds)", EDGES), ("bl_sign", "Sign or emblem", emblems.KINDS), ("bl_rain", "Falling round it", moneyrain.KINDS), ("bl_balls", "Hovering round it", orbs.KINDS), ("bl_more", "And also", orbs.MORE), ("bl_fx", "Light effects", shine.KINDS), ("bl_finish", "Hovering signs are", orbs.things.FINISH), ("bl_skull", "Hovering skulls are", orbs.things._skulls.HUES)]),)
OPTIONS += ((("bling_head",), [*goldhead.OPTIONS, *OPTIONS[0][1]]),)
#        from the deepest shade to the brightest light
METAL = {"gold": ["#3E1F04", "#7A4508", "#B87412", "#E8A820", "#FFD95A", "#FFF3B8", "#FFFFFF"], "silver": ["#14181F", "#39424F", "#6E7A8A", "#A4B0BE", "#D3DBE4", "#F3F7FA", "#FFFFFF"],
         "rose": ["#3B1512", "#7A3327", "#B9624D", "#E39A80", "#FAC7AE", "#FFEADD", "#FFFFFF"], "black": ["#020203", "#0C0D11", "#1E2027", "#3B3F4A", "#737986", "#C9CED8", "#FFFFFF"],
         "blue": ["#050B24", "#10235C", "#1F48A8", "#3F7FE8", "#86BEFF", "#DDF0FF", "#FFFFFF"], "holo": ["#1E0E3C", "#6A2FA0", "#E85CB4", "#FFB79E", "#C9F2C4", "#A6DCFF", "#FFFFFF"], "neon": ["#1A0A5A", "#7A1AE8", "#FF2EA8", "#FF9A2A", "#FFF04A", "#5AF0E8", "#FFFFFF"]}
STONE = {"diamond": ["#39424F", "#76828F", "#A9B4C0", "#D2DBE4", "#EDF3F8", "#FFFFFF"], "canary": ["#6B4300", "#B07A00", "#E3B008", "#FFD93B", "#FFF08C", "#FFFFFF"], "ruby": ["#3A0008", "#7E0016", "#C00A28", "#F02B45", "#FF8494", "#FFFFFF"],
         "emerald": ["#00241A", "#00583A", "#009458", "#1FCB7C", "#8FF5BE", "#FFFFFF"], "sapphire": ["#030F45", "#0A2A9C", "#1C55E6", "#4C92FF", "#A9D2FF", "#FFFFFF"], "pink": ["#5C0A3A", "#A81E6C", "#EA4A9C", "#FF86C0", "#FFC9E2", "#FFFFFF"],
         "purple": ["#1E0546", "#4A1396", "#7C32DE", "#AC6CFF", "#DCC0FF", "#FFFFFF"], "black": ["#000000", "#0B0C10", "#1C1F26", "#3A3F4A", "#7E8694", "#FFFFFF"]}
BOWS = ["ruby", "canary", "emerald", "sapphire", "purple", "pink"]
SAY = _wb.later([q.strip() for q in """BIG MONEY, ICED OUT, PAID IN FULL, ALL GOLD, TOO RICH, NO SLEEP, BOSS LEVEL, SELF MADE, HUSTLE HARD, FULLY PAID, SO FRESH, STAY ICY, LATE NIGHTS, FAST CARS, BIG DREAMS, STREET LEGEND, GOLD RUSH, COLD WORLD,
        DAY ONES, TOP FLOOR, ON REPEAT, MAIN EVENT, REAL ONES, SOUTHSIDE, WESTSIDE, NORTHSIDE, EASTSIDE, KING SIZE, DRIPPING, FOREVER YOUNG, CHASING PAPER, NEW MONEY, OLD MONEY, HEAVY HITTER, LOUD PACK LUNCH, RENT IS DUE, EXTRA CHEESE, NIGHT SHIFT""".replace("LOUD PACK LUNCH, ", "").split(",")], [])
SMALL = ["WORLD", "THE", "LIVE", "ONE NIGHT ONLY", "ALL CITY", "SUMMER", "LATE NIGHT", "NONSTOP", "THE OFFICIAL", "WORLDWIDE"]
BIG = ["TOUR", "SEASON", "VOL. 1", "MIXTAPE", "FOREVER", "RETURNS", "WORLD", "LIVE", "PARTY", "CLUB", "VOL. 2", "EMPIRE"]
# the South, slowed down: places, cars, tapes, slang. No names of anybody, no titles, no lines out of songs
SOUTH = [q.strip() for q in """DIRTY SOUTH, DOWN SOUTH, THIRD COAST, BLUFF CITY, BLUFF CITY NIGHTS, MEMPHIS MADE, MEMPHIS AFTER DARK, NORTH MEMPHIS, SOUTH MEMPHIS, ORANGE MOUND, WHITEHAVEN, 901, 901 ALL DAY, YEAH MANE, MANE LISTEN, FA REAL MANE, MANE HOLD UP, JOOKIN ALL NIGHT,
    COWBELL HEAVY, TAPE HISS, DARK TAPE, BASEMENT TAPE, CASSETTE ONLY, DUBBED TWICE, SIDE A SIDE B, TRUNK RATTLE, 808 HEAVY, 808 IN THE TRUNK, TRIPLE TIME, GRAVEYARD SHIFT, MIDNIGHT TAPE, UNDERGROUND TAPE, HAND TO HAND TAPES, OUT THE TRUNK,
    GEORGIA MADE, GEORGIA CLAY, PEACH STATE, PEACHES AND BASS, ATL, ATL AFTER DARK, ATLANTA NIGHTS, EASTSIDE ATLANTA, WESTSIDE ATLANTA, DECATUR, COLLEGE PARK, 404, 770, SAVANNAH HEAT, MACON BACON, AUGUSTA GOLD, LEMON PEPPER WET, WINGS AND 808S, SKATE NIGHT, SHAWTY, AYE SHAWTY, WHAT IT DO,
    CHOPPED AND SLOWED, SLOWED DOWN, SLOW IT DOWN, HALF SPEED, 33 RPM, PITCHED DOWN, SLOW ROLLIN, CRAWLIN SLOW, MELT THE TAPE, TAPE DECK SOUL, MOLASSES MODE, THICK AS MOLASSES, SWEET TEA SIPPIN, PURPLE SKIES, PURPLE SUNSET, REWIND THAT, RUN IT BACK, SAY IT TWICE TWICE, CHOP CHOP CHOP, DRAGGIN BASS, BASS DROPS LOW,
    CANDY PAINT, CANDY PAINT SEASON, SLAB SUNDAY, SWANGIN WIDE, WOOD GRAIN WHEEL, CHROME AND CANDY, DROP TOP WEATHER, BIG BODY, TRUNK OPEN, HYDRAULICS, THREE WHEEL MOTION, PARKING LOT PARTY, LOW AND SLOW, SPINNERS SPINNIN,
    GOLD TEETH, GOLD GRILL, DIAMOND SMILE, ICE IN MY TEETH, SMILE LIKE MONEY, GRITS AND GOLD, COUNTRY FRIED, SOUTHERN COMFORTABLE, PORCH TALK, COOKOUT KING, PLAYA MADE, PLAYERS ONLY, PLAYA FOR LIFE, TOO PLAYA,
    BOUNCE THAT, STOMP THE YARD SALE, WOBBLE SEASON, BACK TO THE BASEMENT, CORNER STORE, BLOCK HOT, HOMETOWN HERO, STACK IT UP, COUNT IT TWICE, RUBBER BANDS, NO DAYS OFF, HUSTLER SPIRIT, TEN TOES DOWN, OUT THE MUD, COME UP STORY, STAY DOWN COME UP, REAL RECOGNIZE REAL, TRUST THE HUSTLE,
    CASHED UP, BANKROLL, BIG TIPPER, ALL IN ONES, VALET ONLY, VIP SECTION, FLY FOREVER, HUMID AND FAMOUS, HOT SUMMER COLD CHAIN, COLD CHAIN, HEAVY CHAIN, SWAMP HEAT, GATOR BOOTS, FRESH WHITE TEES, FITTED AND CLEAN""".split(",")]
SOUTH = [q for q in SOUTH if q not in ("STOMP THE YARD SALE", "MACON BACON", "SOUTHERN COMFORTABLE")]
HAZARDS = ["TOXIC", "HAZARD", "DANGER", "WARNING", "TOO HOT", "HANDLE WITH CARE", "KEEP OUT", "CONTAGIOUS", "HIGHLY FLAMMABLE", "RADIOACTIVE FLOW", "BIOHAZARD", "CAUTION", "DO NOT TOUCH", "POTENT STUFF", "HIGH VOLTAGE", "NUCLEAR", "GLOW IN THE DARK", "MELTDOWN"]
# a few that don't take it all so seriously: a name, or three lines with a punch line at the end
FUNNY = ["BIG FLUSH", "LIL REFUND", "YUNG MORTGAGE", "OG LEFTOVERS", "DJ LOWER BACK", "COUPON KINGPIN", "GAS STATION SUSHI", "MOMS MINIVAN", "BIG CASSEROLE", "LIL PARKING TICKET"]
FUNNY_3 = [("BIG FLUSH", "CLOGGED IT", "AGAIN"), ("THEY CALL HIM", "ASK THE PLUMBER", "BIG FLUSH"), ("BIG FLUSH", "LIGHT A MATCH", "TOUR"), ("LIL REFUND", "I KEPT THE", "RECEIPT"), ("YUNG MORTGAGE", "THIRTY YEARS", "FIXED"),
           ("OG LEFTOVERS", "DAY THREE", "STILL GOOD"), ("ICED OUT", "BY MY", "DENTIST"), ("PAID IN FULL", "IN FOUR EASY", "PAYMENTS")]
SMALL_2 = ["DOWN SOUTH", "SLOWED DOWN", "CHOPPED AND SLOWED", "OUT THE TRUNK", "FROM THE BASEMENT", "MEMPHIS", "GEORGIA", "ATL", "901", "404", "THE UNDERGROUND", "STRAIGHT TO TAPE", "ONE MORE", "HALF SPEED", "BASS HEAVY", "THIRD COAST"]
BIG_2 = ["TAPE", "SIDE A", "SIDE B", "NIGHTS", "ALL STARS", "HUSTLE", "BOUNCE", "SEASON 2", "VOL. 3", "THE TAPE", "SLOWED", "SUMMER", "RIDE", "BASS", "MONEY", "CAMP"]


def _said(own, more):
    """The phrases there were when a design was made, or all of them (the new ones as often as the first)."""
    return list(own) if params.get().word_set < 17 else list(own) + list(more)


TAGS = ["bling", "diamond", "gold", "hip hop", "rap", "lettering", "typography", "jewelry", "luxury", "90s", "y2k", "street style", "mixtape", "t shirt design", "sparkle", "ice"]


def _pick(key, rolled):
    got = getattr(params.get(), key, "auto") or "auto"
    out = rolled if got == "auto" else got
    params.note(**{key: out})
    return out


def _lines(rng, most):
    """What it says, line by line; and whether the user has said it."""
    raw = params.get().word.strip()
    ok = set(fonts.font("arvo").GLYPHS)
    import unicodedata
    clean = lambda s: " ".join("".join(c for c in unicodedata.normalize("NFKD", s).upper() if c in ok or c == " ").split())
    L = [japanese.clean(q, clean) for q in raw.replace("／", "/").split("/")]
    L = [q for q in L if q]
    if L and ("/" in raw or most == 1):
        return L[:4], True
    said = bool(L)
    if japanese.on() and (not said or japanese.has(L[0])):
        word = L[0] if said else rng.choice(japanese.SAY if rng.random() < 0.93 else japanese.FUNNY)[0]
        also = japanese.means([word]) if params.get().bl_lang == "both" and most > 1 else ""
        return [word, also] if also else [word], said
    if params.get().bl_lang == "en_ja" and most > 1:
        if not said:
            return list(rng.choice(japanese.SAY)[::-1]), False
        also = japanese.in_kanji(L[0])
        return [L[0], also] if also else [L[0]], True
    if not said and params.get().word_set >= 18 and rng.random() < 0.07:
        return [rng.choice(slang.plus(FUNNY, slang.FUNNY))], False
    return [L[0] if L else str(rng.choice(slang.plus(_said(SAY, SOUTH), slang.SAY)))], said


def _wrap(text, wide):
    """In as many lines as fit a page this wide (in heights) best."""
    if japanese.has(text):
        return japanese.wrap(text, wide)
    W = text.split()
    best = None
    for n in range(1, min(len(W), 3) + 1):
        for cut in _cuts(len(W), n):
            L = [" ".join(W[a:b]) for a, b in zip((0,) + cut, cut + (len(W),))]
            w = max(map(len, L)) * 0.72
            k = min(wide / w, 1.0 / n / 1.15, 0.62)
            if best is None or k > best[0] * 1.08:
                best = k, L
    return best[1]


def _cuts(m, n):
    import itertools
    return list(itertools.combinations(range(1, m), n - 1))


# ---------------------------------------------------------------- letters
def _glyphs(text, key, heavy=0.0):
    """[[rings of a letter]], 1 high (y from 0 at the top to 1 on the line), and how wide it all is."""
    if japanese.has(text):
        key, text = japanese.face(key), text.replace(" ", "")
        heavy = {"jp_heavy": -0.014, "jp_serif": 0.009}.get(key, 0.0) + (0.5 * heavy if heavy < 0 else 0.0)
    elif key in ("blackletter", "pacifico", "kaushan"):                                                  # nobody can read its capitals in a row
        text = " ".join(w[:1] + w[1:].lower() for w in text.split(" "))
    S = fonts.text(key, text, 0, 0, 1000, None, "#000000", True)[0]
    out = []
    for s in S:
        R = [[(x, y + 500) for x, y in r] for r in subpaths(s.path, 26) if len(r) > 2]
        P = pc.SimplifyPolygons([[(int(x * 100), int(y * 100)) for x, y in r] for r in R], pc.PFT_EVENODD)
        if heavy:
            o = pc.PyclipperOffset(4, 25)
            o.AddPaths(P, pc.JT_MITER, pc.ET_CLOSEDPOLYGON)
            P = o.Execute(heavy * 1e5)
        if P:
            out.append([[(x / 1e5, y / 1e5) for x, y in r] for r in P])
    xs = [x for G in out for r in G for x, _ in r] or [0, 1]
    a = min(xs)
    return [[[(x - a, y) for x, y in r] for r in G] for G in out], max(xs) - a


def _bd(name):
    """One of the sliders that only bling has: 1 = as designed."""
    return max(0.0, float(getattr(params.get(), "bd_" + name, 1.0)))


def _loose(G, w):
    """The letters further apart, or closer together."""
    k = 0.13 * (_bd("space") - 1)
    if abs(k) < 1e-4 or len(G) < 2:
        return G, w
    G = [[[(x + k * i, y) for x, y in r] for r in g] for i, g in enumerate(G)]
    a, b = min(x for g in G for r in g for x, _y in r), max(x for g in G for r in g for x, _y in r)
    return [[[(x - a, y) for x, y in r] for r in g] for g in G], b - a


def _leaning(out, mid):
    """The letters tilted to one side, like italics."""
    k = 0.55 * (min(2.0, _bd("slant")) - 1)
    return out if abs(k) < 1e-4 else [[[(int(x - k * (y - mid * SC)), y) for x, y in r] for r in g] for g in out]


def _bend(how, a):
    """u from -1 to 1 along the word -> where its top and its foot are, 0 to 1 down the box."""
    k = max(0.0, a if a < 1 else min(1.5, 1 + (a - 1) * 0.1))                 # (further, and the letters would fold up)
    F = {"straight": lambda u: (0.0, 1.0), "bridge": lambda u: (0.11 * k * u * u, 1 - 0.36 * min(k, 1.7) * (1 - u * u)), "arc": lambda u: (0.42 * k * u * u, 1 - 0.42 * k * (1 - u * u)),
         "cradle": lambda u: (0.36 * min(k, 1.7) * (1 - u * u), 1 - 0.11 * k * u * u),
         "smile": lambda u: (0.36 * k * (1 - u * u), 1 - 0.36 * k * u * u), "bulge": lambda u: (0.26 * min(k, 1.5) * u * u, 1 - 0.26 * min(k, 1.5) * u * u), "pinch": lambda u: (0.17 * k * (1 - u * u), 1 - 0.17 * k * (1 - u * u)),
         "rise": lambda u: (0.40 * min(k, 1.6) * (1 - u) / 2, 1 - 0.14 * k * (1 - u) / 2), "wave": lambda u: (0.17 * k * (1 + math.sin(math.pi * u)), 1 - 0.17 * k * (1 - math.sin(math.pi * u)))}
    return F[how]


def _set_to(text, key, box, f, heavy, keep=False, scale=1):
    """The letters of a line drawn out to fill a box, whatever its shape: f(u) as in _bend(). keep: no wider than they are made. scale: the box is in units of so many."""
    G, w = _loose(*_glyphs(text, key, heavy))
    if not G:
        return [], 1.0
    ys = [y for g in G for r in g for _, y in r]
    lo, hi = min(ys), max(ys)
    x0, y0, x1, y1 = [q * scale for q in box]
    W, H = x1 - x0, y1 - y0
    if keep and w / (hi - lo) * H < W:
        W = w / (hi - lo) * H
        x1 = x0 + W
    out = []
    for g in G:
        P = []
        for r in g:
            z = []
            for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
                n = max(1, math.ceil(math.hypot(bx - ax, by - ay) / 0.03))
                for i in range(n):
                    x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                    a_, b_ = f(x / w * 2 - 1)
                    z.append((int((x0 + x / w * W) * SC), int((y0 + H * (a_ + (b_ - a_) * (y - lo) / (hi - lo))) * SC)))
            P.append(z)
        out.append(pc.SimplifyPolygons(P, pc.PFT_NONZERO))
    return _leaning(out, (y0 + y1) / 2), H * sum(f(u / 10)[1] - f(u / 10)[0] for u in range(-10, 11)) / 21 * japanese.fine(text)


def _set(text, key, box, how, a, heavy):
    """The letters of a line in a box (page measures), as [polygons of a letter], and how high they are."""
    G, w = _loose(*_glyphs(text, key, heavy))
    if not G:
        return [], 1.0
    ys = [y for g in G for r in g for _, y in r]
    lo, hi = min(ys), max(ys)                           # (tails of a script or a comma)
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    f = _bend(*(japanese.calm(text, how, a) if japanese.has(text) else (how, a)))
    mean = sum(f(u / 10)[1] - f(u / 10)[0] for u in range(-10, 11)) / 21
    k = W / w                                                                 # as wide as the box; as high as it wants to be, or up to a half more
    h = min(H, k * (1.18 if japanese.has(text) else min(2.3, 1.55 + 0.09 * max(0, len(text) - 6))) / mean)
    if k * 0.92 > h * mean:                                                   # a short word is not pulled wide
        W = h * mean * w / 0.92
        k = W / w
    cx, top = (x0 + x1) / 2, (y0 + y1 - h) / 2
    out = []
    for g in G:
        P = []
        for r in g:
            q = []
            for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
                n = max(1, math.ceil(math.hypot(bx - ax, by - ay) / (0.05 if H < 900 else 0.028)))
                q += [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n)]
            z = []
            for x, y in q:
                u, v = x / w * 2 - 1, (y - lo) / (hi - lo)
                a_, b_ = f(u)
                z.append((int((cx + u * W / 2) * SC), int((top + h * (a_ + (b_ - a_) * v)) * SC)))
            P.append(z)
        out.append(pc.SimplifyPolygons(P, pc.PFT_NONZERO))
    return _leaning(out, top + h / 2), h * mean * japanese.fine(text)


def _join(L):
    o = pc.Pyclipper()
    P = [r for q in L for r in q if len(r) > 2]
    if realstones.real():                                                     # (slivers without any area stop the whole thing)
        P = [r for r in P if pc.Area(r)]
    if not P:
        return []
    o.AddPaths(P, pc.PT_SUBJECT, True)
    return o.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)


def _ccw(q):
    if len(q) == 4:                                                           # (nearly all are; only where the sum is next to nothing it has to be taken with care)
        (a, b), (c, d), (e, f), (g, h) = q
        s = a * d - c * b + (c * f - e * d) + (e * h - g * f) + (g * b - a * h)
        if s > 1e-4:
            return q
        if s < -1e-4:
            return q[::-1]
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]))
    return q if a > 0 else q[::-1]


class Tones(dict):
    """Many small pieces, put together by colour: {colour: [rings in page measures]}."""
    def __init__(self, *a):
        super().__init__(*a)
        self.stones = []                                                      # (what realstones.lay() laid in it)

    def put(self, c, q):
        if len(q) == 4:
            (a, b), (d, e), (f, g), (h, i) = q
            s = a * e - d * b + (d * g - f * e) + (f * i - h * g) + (h * b - a * i)
            if s > 1e-4 or s < -1e-4:                                         # (nearly all: it is known which way they turn)
                self.setdefault(c, []).append(q if s > 0 else q[::-1])
                try:
                    self.sure[c] = self.sure.get(c, 0) + 1
                except AttributeError:
                    self.sure = {c: 1}
                return
        self.setdefault(c, []).append(_ccw(q))

    def lay(self, doc, layer, clip=None):
        self._lay(doc, layer, clip)
        if self.stones and SOLID.get() and doc.layer(layer) and hasattr(doc, "solid"):      # a video: the same stones as the light goes round in them
            last, more = doc.layer(layer)[-1], []
            for k in range(2, realstones.clearcuts.PHASES, 2):
                T, d = Tones(), Doc(doc.width, doc.height, "#000000")
                tok = realstones.TURN.set(k)
                try:
                    for q in self.stones:
                        realstones.lay(T, *q)
                finally:
                    realstones.TURN.reset(tok)
                T._lay(d, layer, clip)
                more.append(d.layer(layer))
            doc.solid.setdefault("rock", []).append((layer, last, more))      # (they go right on top of these)

    def _lay(self, doc, layer, clip=None):
        from .core import Path
        for c, L in self.items():
            if clip is not None:
                P = [[(int(x * SC), int(y * SC)) for x, y in r] for r in L]
                P = _clip(_join([P]) if realstones.real() else P, clip, AND)
                if P:
                    doc.add(layer, Shape(_to_path(P), fill=c, evenodd=True))
                continue
            if len(L) <= 40 and realstones.real():                            # (pieces that lie in one another are no holes)
                P = _join([[[(int(x * SC), int(y * SC)) for x, y in r] for r in L]])
                if P:
                    doc.add(layer, Shape(_to_path(P), fill=c, evenodd=True))
                continue
            cmds, end = [], ("Z",)
            for r in L:
                cmds.append(("M", *r[0]))
                cmds += [("L", x, y) for x, y in r[1:]]
                cmds.append(end)
            p = Path(cmds)
            if len(L) > 40 and getattr(self, "sure", {}).get(c) == len(L):    # four corners each, and all turn the right way
                p.note(4)
            doc.add(layer, Shape(p, fill=c))


def _soft(cols, step=3.5, most=110):
    """A row of colours with so many between them that nobody sees a step."""
    if not realstones.real():
        return cols
    C = [hex_to_rgb(c) for c in cols]
    far = max(max(abs(p - q) for p, q in zip(a, b)) for a, b in zip(C, C[1:]))
    k = max(1, min(round(far / step), most // max(1, len(cols) - 1)))
    return _steps(cols, (len(cols) - 1) * k + 1)


def _tone(ramp, v):
    v = max(0.0, min(0.9999, v)) * (len(ramp) - 1)
    i = int(v)
    k = 14 if realstones.real() else 8
    return mix(ramp[i], ramp[i + 1], round((v - i) * k) / k)                  # (few shades: few shapes)


def _clean(P, h):
    """Without the tiny steps in a line that would each mirror light their own way (as specks)."""
    e, out = (0.0030 * h * SC) ** 2, []
    for r in P:
        q = []
        for p in r:
            if not q or (p[0] - q[-1][0]) ** 2 + (p[1] - q[-1][1]) ** 2 >= e:
                q.append(p)
        while len(q) > 3 and (q[0][0] - q[-1][0]) ** 2 + (q[0][1] - q[-1][1]) ** 2 < e:
            q.pop()
        out.append(q if len(q) > 2 else r)
    return out


def _edges(P):
    for r in P:
        n = len(r)
        s = 1 if pc.Orientation(r) else -1
        for i in range(n):
            (ax, ay), (bx, by) = r[i], r[(i + 1) % n]
            d = math.hypot(bx - ax, by - ay)
            if d > 0:
                yield ax / SC, ay / SC, bx / SC, by / SC, (by - ay) / d * s, -(bx - ax) / d * s


def _even(P, tol):
    """The same outlines without their tiny kinks: as few points as stay within tol of them."""
    from .thin import _few
    rings = [np.array(r + r[:1] if isinstance(r, list) else list(r) + [r[0]], float) for r in P if len(r) > 2]
    if not rings:
        return []
    at = np.cumsum([0] + [len(r) for r in rings])
    keep, out = _few(np.concatenate(rings), at, tol * SC), []
    for r, a in zip(rings, at):
        q = r[keep[a:a + len(r)]][:-1]
        if len(q) > 2:
            out.append([(int(x), int(y)) for x, y in q])
    return out


def _facets(P, deep, h, long=0.10):
    """An edge cut all along the outlines P, deep wide, in pieces that meet in a true mitre where it turns at once, and go over into one another in a bend:
    [(ring, which way it looks (u, v), where (x, y))]. long: no piece is longer."""
    eps = 0.0011 * h
    for r in P:
        p = np.array(r, float) / SC
        d = np.roll(p, -1, 0) - p
        L = np.hypot(d[:, 0], d[:, 1])
        p, d, L = p[L > 1e-6], d[L > 1e-6], L[L > 1e-6]
        m = len(p)
        if m < 3:
            continue
        s, t = 1 if pc.Orientation(r) else -1, d / L[:, None]
        n = np.stack([t[:, 1] * s, -t[:, 0] * s], 1)                          # outwards
        o = np.roll(n, 1, 0)
        dot = (n * o).sum(1)
        bis = (n + o) / np.maximum(1 + dot, 0.12)[:, None]                    # along the mitre
        soft = dot > 0.86                                                     # only a bend
        mid = (n + o) / np.maximum(np.hypot(*(n + o).T), 1e-9)[:, None]
        k = (((np.roll(p, -1, 0) - np.roll(bis, -1, 0) * deep) - (p - bis * deep)) * t).sum(1).tolist()
        p, bis, n, mid, soft, L = (q.tolist() for q in (p, bis, n, mid, soft, L))
        cos, sin = math.cos, math.sin
        for i in range(m):
            j = (i + 1) % m
            (ax, ay), (ex, ey), (bx, by), (fx, fy) = p[i], p[j], bis[i], bis[j]
            l_, ki = L[i], k[i]
            if ki <= 0:                                                       # it is used up before it gets so deep
                s = l_ / (l_ - ki)
                Ax = Ex = ax - bx * deep * s
                Ay = Ey = ay - by * deep * s
            else:
                Ax, Ay, Ex, Ey = ax - bx * deep, ay - by * deep, ex - fx * deep, ey - fy * deep
            (u0, u1), (w0, w1) = mid[i] if soft[i] else n[i], mid[j] if soft[j] else n[i]
            g0, turn = math.atan2(u1, u0), math.atan2(u0 * w1 - u1 * w0, u0 * w0 + u1 * w1)
            c = max(1, math.ceil(abs(turn) / 0.06), math.ceil(l_ / (long * h)))
            dx, dy, Dx, Dy, e0, e1 = ex - ax, ey - ay, Ex - Ax, Ey - Ay, eps / l_ if soft[i] else 0, eps / l_ if soft[j] else 0
            for q in range(c):
                f0 = q / c - (eps / l_ if q else e0)
                f1 = (q + 1) / c + (eps / l_ if q < c - 1 else e1)
                x0, y0, x1, y1 = ax + dx * f0, ay + dy * f0, ax + dx * f1, ay + dy * f1
                g = g0 + turn * (q + 0.5) / c
                yield [(x0, y0), (x1, y1), (Ax + Dx * f1, Ay + Dy * f1), (Ax + Dx * f0, Ay + Dy * f0)], cos(g), sin(g), (x0 + x1) / 2, (y0 + y1) / 2


def _corners(P, h):
    """The true corners of an outline, {(x, y)}: where it turns at once. Neither the many small steps of a bend are corners, nor the tiny kinks that are left where shapes were joined."""
    out = set()
    for r in P:
        if len(r) < 3:
            continue
        q = np.array(r, float) / SC
        d = np.hypot(*(np.roll(q, -1, 0) - q).T)
        at = np.concatenate([[0], np.cumsum(d)])
        whole = at[-1]
        if whole < 0.15 * h:
            continue

        def turn(far):                                                        # how much the way changes between so far before and so far after
            go = lambda k: np.stack([np.interp((at[:-1] + k) % whole, at, np.append(q[:, i], q[0, i])) for i in (0, 1)], 1)
            a, b = q - go(-far), go(far) - q
            return np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1)))
        near, wide = turn(0.010 * h), turn(0.035 * h)
        good = np.nonzero((near > 0.45) & (wide > 0.45) & (near > 0.72 * wide))[0]
        kept = []
        for i in sorted(good, key=lambda i: -near[i]):                        # one of several that lie close together
            if all(min(abs(at[i] - at[j]), whole - abs(at[i] - at[j])) > 0.05 * h for j in kept):
                kept.append(i)
                out.add(tuple(q[i]))
    return out


# ---------------------------------------------------------------- what the letters are made of
class Look:
    pass


def _shades(c, stone):
    """From one colour all the shades of a stone, or of a metal."""
    v = luminance(c)
    if stone:
        return [mix(c, "#000000", 0.74), mix(c, "#000000", 0.45), mix(c, "#000000", 0.12), mix(c, "#FFFFFF", 0.22), mix(c, "#FFFFFF", 0.62), "#FFFFFF"]
    c = mix(c, "#FFFFFF", 0.12) if v < 0.12 else c
    return [mix(c, "#000000", 0.80), mix(c, "#000000", 0.58), mix(c, "#000000", 0.26), mix(c, "#FFFFFF", 0.06), mix(c, "#FFFFFF", 0.42), mix(c, "#FFFFFF", 0.82), "#FFFFFF"]


REAL = {"gold": ["#2B1703", "#6E4708", "#A9790F", "#D6A521", "#F2D054", "#FFF2BC", "#FFFFFF"], "silver": ["#08090B", "#22272D", "#545C65", "#98A1AA", "#DADFE3", "#F9FBFC", "#FFFFFF"]}      # (deeper shades, as polished metal has)
GLASS = ["#010102", "#050608", "#0D0F12", "#1D2126", "#3C434B", "#A9B3BC", "#FFFFFF"]


def _slab(doc, layer, U, L, h, vp):
    """The sides of the letters as they are on something that is really polished: each is one flat mirror, light runs down it in bands, and its edges shine."""
    U = _clean(U, 0.5 * h)
    dx, dy, q = L.lean
    to = lambda x, y, t: (x + dx * h * t + (vp[0] - x) * q * t, y + dy * h * t + (vp[1] - y) * q * t)
    ramp, dark, ran = L.side, L.side is GLASS, jewels.run(L.side)
    S = [[(int(X * SC), int(Y * SC)) for X, Y in (to(x / SC, y / SC, 1) for x, y in r)] for r in U]
    n = 18
    all_, T, B = [S, U], [Tones() for _ in range(n)], Tones()                 # (laid from the back to the front, each a little over the last: no seams)
    thin = 0.0055 * h
    before, true = None, _corners(U, h)
    for ax, ay, bx, by, u, v in _edges(U):
        ex, ey = to((ax + bx) / 2, (ay + by) / 2, 1)
        ex, ey = ex - (ax + bx) / 2, ey - (ay + by) / 2
        long = math.hypot(ex, ey) or 1
        face = (u * ex + v * ey) / long
        if face <= 0.02:
            before = None
            continue
        all_.append([[(int(x * SC), int(y * SC)) for x, y in _ccw([to(ax, ay, 0), to(bx, by, 0), to(bx, by, 1), to(ax, ay, 1)])]])
        a = math.atan2(v, u)
        for j in range(n - 1, -1, -1):
            t = (j + 0.5) / n
            if ran:                                                           # metal that has run
                k = jewels.marbled((ax + bx) / 2, (ay + by) / 2, t, h)
            elif dark:                                                        # black glass: a dim room, and a window that lies slantwise in it
                k = 0.10 + 0.10 * math.cos(2 * a + 0.4) + 0.12 * math.sin(3 * a + 2.2 * (ax + bx) / h) * (1 - t) + 0.34 * math.exp(-((t - 0.30 - 0.12 * math.sin(2 * a + (ax + ay) / h)) / 0.13) ** 2) * max(0.0, math.sin(2 * a + 0.9))
            else:
                k = 0.34 + 0.26 * math.cos(2 * a + 0.5) + 0.12 * math.sin((ax + bx) / h * 1.7 + a) - 0.36 * t + 0.42 * math.exp(-((t - 0.16) / 0.10) ** 2) * (0.5 + 0.5 * math.sin(2 * a + 0.8))
            T[j].put(_tone(ramp, max(0.0, min(0.86, k))), [to(ax, ay, j / n), to(bx, by, j / n), to(bx, by, min(1.0, (j + 1.9) / n)), to(ax, ay, min(1.0, (j + 1.9) / n))])
        e = thin / long * (1.0 if dark else 0.8)
        B.put(ramp[5] if dark else ramp[4], [to(ax, ay, 1 - 2.2 * e), to(bx, by, 1 - 2.2 * e), to(bx, by, 1), to(ax, ay, 1)])      # its back edge
        if before and (ax, ay) in true and abs(before[2] - ax) + abs(before[3] - ay) < 0.01 * h:      # and where two of them meet
            w = 0.6 * thin
            B.put(ramp[5], [to(ax - v * w, ay + u * w, 0), to(ax + v * w, ay - u * w, 0), to(ax + v * w, ay - u * w, 1), to(ax - v * w, ay + u * w, 1)])
        before = (u, v, bx, by)
    sil = _join(all_)
    doc.add(layer, Shape(_to_path(sil), fill=ramp[0], evenodd=True))
    for t in T[::-1]:
        t.lay(doc, layer)
    B.lay(doc, layer, sil)
    return sil


def _block(doc, layer, U, L, h, vp):
    """The sides of the letters, down to the back."""
    if realstones.real():
        return _slab(doc, layer, U, L, h, vp)
    dx, dy, q = L.lean
    n = 5
    to = lambda x, y, t: (x + dx * h * t + (vp[0] - x) * q * t, y + dy * h * t + (vp[1] - y) * q * t)
    ramp = L.side
    E = list(_edges(U))
    S = [[(int(X * SC), int(Y * SC)) for X, Y in (to(x / SC, y / SC, 1) for x, y in r)] for r in U]
    all_ = [S, U]
    for j in range(n - 1, -1, -1):
        T = Tones()
        for ax, ay, bx, by, u, v in E:
            ex, ey = to((ax + bx) / 2, (ay + by) / 2, 1)
            ex, ey = ex - (ax + bx) / 2, ey - (ay + by) / 2
            face = (u * ex + v * ey) / (math.hypot(ex, ey) or 1)
            if face <= 0.02:
                continue
            quad = [to(ax, ay, j / n), to(bx, by, j / n), to(bx, by, (j + 1.04) / n), to(ax, ay, (j + 1.04) / n)]
            a = math.atan2(v, u)
            val = 0.30 + 0.30 * math.cos(a * 2 + 0.5) + 0.16 * math.sin((ax + bx) / h * 2.2) - 0.05 * j + (0.16 if j == 0 else 0)
            T.put(_tone(ramp, max(0.02, val) * 0.92), quad)
            if j == 0:
                all_.append([[(int(x * SC), int(y * SC)) for x, y in _ccw([to(ax, ay, 0), to(bx, by, 0), to(bx, by, 1), to(ax, ay, 1)])]])
        if j == n - 1:
            sil = _join(all_)
            doc.add(layer, Shape(_to_path(sil), fill=ramp[0], evenodd=True))
        T.lay(doc, layer)
    return sil


def _rim(doc, layer, F, L, w, h):
    """A rounded rim of metal round the letters F, w wide: two slopes and a ridge that catches the light."""
    outer = off(F, w)
    ramp = L.mt
    ring = _clip(outer, off(F, -0.10 * w), SUB)
    doc.add(layer, Shape(_to_path(ring if SOLID.get() and (L.face != "polished" or getattr(L, "open", False)) else outer), fill=ramp[2], evenodd=True))
    for r0, r1, turn in ((1.0, 0.52, 1), (0.52, -0.10, -1)):
        T = Tones()
        mid = off(F, w * r0)
        for ax, ay, bx, by, u, v in _edges(mid):
            d = w * (r0 - r1)
            a = math.atan2(v, u)
            lit = -(0.50 * u + 0.86 * v) * turn
            val = 0.48 + 0.40 * lit + 0.13 * math.sin((ax + 0.6 * ay) / h * 5.0 + 2 * a)
            T.put(_tone(ramp, val), [(ax, ay), (bx, by), (bx - u * d, by - v * d), (ax - u * d, ay - v * d)])
        T.lay(doc, layer, ring)
    return outer


def _gems(rng, F, R):
    """Round stones that fill the letter F: [(x, y, radius)]. They stand along the edge first, then further in, and small ones fill what is left."""
    B = [(x / SC, y / SC) for r in F for x, y in r]
    if not B:
        return []
    E = []
    for r in F:
        for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / SC / (R * 0.3)))
            E += [((ax + (bx - ax) * i / n) / SC, (ay + (by - ay) * i / n) / SC) for i in range(n)]
    E = np.array(E)
    if len(E) > 6000:
        E = E[::math.ceil(len(E) / 6000)]
    out, cells = [], {}
    key = lambda x, y: (int(x // (2 * R)), int(y // (2 * R)))

    def room(x, y):
        i, j = key(x, y)
        return min((math.hypot(x - a, y - b) - c for u in (-1, 0, 1) for w in (-1, 0, 1) for a, b, c in cells.get((i + u, j + w), ())), default=9 * R)

    def add(x, y, r):
        out.append((x, y, r))
        cells.setdefault(key(x, y), []).append((x, y, r))
    for k in range(9):
        P = off(F, -R * (1.03 + 1.80 * k))
        if not P:
            break
        for r in P:
            q = [(x / SC, y / SC) for x, y in r]
            S = [0.0]
            for a, b in zip(q, q[1:] + q[:1]):
                S.append(S[-1] + math.dist(a, b))
            n = max(1, int(S[-1] / (2.03 * R)))
            i = 0
            for j in range(n):
                at = S[-1] * j / n
                while S[i + 1] < at:
                    i += 1
                a, b = q[i], q[(i + 1) % len(q)]
                f = (at - S[i]) / max(1e-9, S[i + 1] - S[i])
                x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
                if room(x, y) > 0.94 * R:
                    add(x, y, R)
    x0, y0, x1, y1 = [q / SC for q in bounds(F)]                              # what is left gets small ones
    new = params.get().word_set >= 26
    n = min(24000 if new else 15000, int((x1 - x0) * (y1 - y0) / R ** 2 * (14 if new else 5)))
    g = np.random.default_rng(rng.getrandbits(32))
    C = np.column_stack([g.uniform(x0, x1, n), g.uniform(y0, y1, n)])
    C = C[_inside(C, F)]
    if len(C):
        D = np.concatenate([np.sqrt(((C[i:i + 400, None] - E[None]) ** 2).sum(2)).min(1) for i in range(0, len(C), 400)])
        L = [(min(d, R * 0.8, room(x, y)), x, y) for d, (x, y) in zip(D.tolist(), C.tolist())]
        for d, x, y in sorted(L, reverse=True):
            d = min(d, room(x, y))
            if d > (0.135 if new else 0.26) * R:
                add(x, y, d * 0.97)
    return out


def _sides(F):
    """A shape made ready for _inside, when it is asked again and again for a few places."""
    out = []
    for r in F:
        a = np.array(r, float) / SC
        out.append((a, np.concatenate([a[1:], a[:1]]), *a.min(0).tolist(), *a.max(0).tolist()))
    return out


def _inside(C, F):
    """Which of the places C lie in the shape F."""
    if len(C) < 200:                                                          # a few places: all the edges at once
        X, Y, got = C[:, 0], C[:, 1], np.zeros(len(C), bool)
        x0, x1, y0, y1 = X.min() if len(C) else 0, X.max() if len(C) else 0, Y.min() if len(C) else 0, Y.max() if len(C) else 0
        for a, b, lx, ly, hx, hy in F if F and isinstance(F[0], tuple) and len(F[0]) == 6 and isinstance(F[0][0], np.ndarray) else _sides(F):
            if y1 < ly or y0 >= hy or x0 > hx + 1:                            # (nowhere near)
                continue
            on = (np.minimum(a[:, 1], b[:, 1]) <= y1) & (np.maximum(a[:, 1], b[:, 1]) > y0)
            a, b = a[on], b[on]
            with np.errstate(divide="ignore", invalid="ignore"):
                cross = (Y >= np.minimum(a[:, 1:], b[:, 1:])) & (Y < np.maximum(a[:, 1:], b[:, 1:])) & (X < a[:, :1] + (Y - a[:, 1:]) * (b[:, :1] - a[:, :1]) / (b[:, 1:] - a[:, 1:]))
            got ^= np.logical_xor.reduce(cross, 0)
        return got
    order = np.argsort(C[:, 1], kind="stable")
    X, Y = C[order, 0], C[order, 1]
    got = np.zeros(len(C), bool)
    for r in F:
        q = np.array(r, float) / SC
        a, b = q, np.roll(q, -1, 0)
        lo, hi = np.searchsorted(Y, np.minimum(a[:, 1], b[:, 1])), np.searchsorted(Y, np.maximum(a[:, 1], b[:, 1]))
        for (ax, ay), (bx, by), i, j in zip(a.tolist(), b.tolist(), lo.tolist(), hi.tolist()):
            if i < j:                                                         # (only those at its height can cross an edge)
                got[i:j] ^= X[i:j] < ax + (Y[i:j] - ay) * (bx - ax) / (by - ay)
    out = np.zeros(len(C), bool)
    out[order] = got
    return out


def _ramp(L, x, box):
    if L.stone != "rainbow":
        return L.st
    f = (x - box[0]) / max(1e-6, box[2] - box[0]) * len(BOWS)
    return STONE[BOWS[int(max(0, min(len(BOWS) - 1, f)))]]


def _stone(rng, T, x, y, r, C, fine):
    """One brilliant cut stone: a table, and slopes round it that each throw another light."""
    if params.get().word_set >= 26:
        return jewel.brilliant(T, x, y, r, C, rng.uniform(0, TAU), rng.randrange(9999), (2 if r > 0.0085 * BIGGER.get() else 1) if fine else 0)
    a0 = rng.uniform(0, TAU)
    n = 8 if fine else 6
    at = lambda a, q: (x + q * math.cos(a), y + q * math.sin(a))
    in_ = 0.50
    T.put(C[2], [at(a0 + TAU * i / (2 * n), r) for i in range(2 * n)])
    flip = rng.random()
    for i in range(n):
        a = a0 + TAU * i / n
        m = a + math.pi / n
        lit = -(0.5 * math.cos(m) + 0.86 * math.sin(m))
        k = 0.50 + 0.30 * lit + (0.24 if (i + (flip > 0.5)) % 2 else -0.20) + rng.uniform(-0.14, 0.14)
        T.put(C[max(0, min(5, round(k * 5)))], [at(a, r * in_), at(a, r), at(m, r), at(a + TAU / n, r), at(a + TAU / n, r * in_)])
    q = r * in_
    k = rng.choice([4, 4, 5, 5, 3])
    T.put(C[k], [at(a0 + TAU * i / n, q) for i in range(n)])
    if fine:
        s = rng.choice([0, 2, 4])
        T.put(C[1 if k > 3 else 5], [(x, y), at(a0 + TAU * s / n, q), at(a0 + TAU * (s + 1) / n, q)])
        T.put(C[3 if k > 3 else 4], [(x, y), at(a0 + TAU * (s + 3) / n, q), at(a0 + TAU * (s + 4) / n, q)])
        T.put(C[5], [(x, y), at(a0 + TAU * (s + 5) / n, q), at(a0 + TAU * (s + 6) / n, q)])


def _long(rng, T, x0, y0, x1, y1, C):
    """A long stone with stepped slopes."""
    w, h = x1 - x0, y1 - y0
    b, d = w * 0.24, min(h * 0.16, w * 0.55)
    k = rng.uniform(-0.8, 0.8)
    q = lambda v: C[max(0, min(5, round(v + k)))]
    T.put(q(4.8), [(x0, y0), (x1, y0), (x1 - b, y0 + d), (x0 + b, y0 + d)])
    T.put(q(0.9), [(x0, y1), (x1, y1), (x1 - b, y1 - d), (x0 + b, y1 - d)])
    T.put(q(3.6), [(x0, y0), (x0 + b, y0 + d), (x0 + b, y1 - d), (x0, y1)])
    T.put(q(1.8), [(x1, y0), (x1 - b, y0 + d), (x1 - b, y1 - d), (x1, y1)])
    a, c, e, f = x0 + b, x1 - b, y0 + d, y1 - d
    c0 = rng.choice([2, 3, 4, 4])
    T.put(C[c0], [(a, e), (c, e), (c, f), (a, f)])
    g, t = rng.uniform(0.05, 0.6), rng.uniform(0.16, 0.36)                    # the light lies across it
    s = 0.22 * (f - e) * rng.choice([-1, 1])
    y = lambda z: max(e, min(f, e + (f - e) * z))
    T.put(C[5], [(a, y(g) + max(0, s)), (c, y(g) + max(0, -s)), (c, min(f, y(g + t) + max(0, -s))), (a, min(f, y(g + t) + max(0, s)))])


def _fine(doc, layer, rng, U, L, gem, box):
    """Real glitter: thousands of tiny six-sided flakes that lie every which way, so each throws another light. They are as small on a giant letter as on
    a little one; what makes a big letter rich is the sheen that runs over all of them."""
    m = min(doc.width, doc.height)
    area = max(1.0, abs(sum(pc.Area(q) for q in U)) / SC ** 2)
    s = max(0.0040 * m * gem, math.sqrt(area / 26000))
    x0, y0, x1, y1 = [q / SC for q in bounds(U)]
    J = np.random.default_rng(rng.getrandbits(32))
    nx, ny = int((x1 - x0) / s) + 2, int((y1 - y0) / (s * 0.87)) + 2
    X = x0 + (np.arange(nx)[None] + 0.5 * (np.arange(ny)[:, None] % 2) + J.uniform(-0.30, 0.30, (ny, nx))) * s
    Y = y0 + (np.arange(ny)[:, None] + J.uniform(-0.30, 0.30, (ny, nx))) * s * 0.87
    P = np.column_stack([X.ravel(), Y.ravel()])
    P = P[_inside(P, off(U, 0.5 * s))]
    n = len(P)
    if not n:
        return []
    P = P[J.permutation(n)]
    sheen = 0.13 * np.sin((P[:, 0] * 0.75 + P[:, 1]) / m * 17.0 + 1.0) + 0.09 * np.sin((P[:, 0] - 0.4 * P[:, 1]) / m * 41.0) + 0.14 * (0.5 - (P[:, 1] - y0) / max(1.0, y1 - y0))
    V = J.normal(0.43, 0.15, n) + sheen
    hot = J.random(n)
    V = np.where(hot > 0.90, V + 0.34, np.where(hot < 0.10, V - 0.28, V))      # some lie just right, some not at all
    size_ = s * J.uniform(0.50, 0.80, n)
    turn = J.uniform(0, math.pi / 3, n)
    ring = np.arange(6) * math.pi / 3
    HX = P[:, :1] + size_[:, None] * np.cos(turn[:, None] + ring)
    HY = P[:, 1:] + size_[:, None] * np.sin(turn[:, None] + ring)
    many = 9
    lev = np.clip((V * many).astype(int), 0, many - 1)
    order = [3, 4, 2, 5, 1, 6, 0, 7, 8]                                       # the brightest lie on top
    where = [0] * n if L.stone != "rainbow" else np.clip(((P[:, 0] - box[0]) / max(1e-6, box[2] - box[0]) * len(BOWS)).astype(int), 0, len(BOWS) - 1).tolist()
    C = [_ramp(L, 0, box)] if L.stone != "rainbow" else [STONE[q] for q in BOWS]
    doc.layer(layer)[-1].fill = C[0][2] if len(C) == 1 else mix(C[0][1], "#000000", 0.3)
    T = Tones()
    H = np.stack([HX, HY], 2).round(1).tolist()
    for k in order:
        for i in np.nonzero(lev == k)[0].tolist():
            f = k / (many - 1) * 5
            R = C[where[i]]
            a = int(min(4, f))
            T.put(mix(R[a], R[a + 1], round((f - a) * 2) / 2), [tuple(q) for q in H[i]])
    T.lay(doc, layer, None if layer != "Logo" else U)
    G = Tones()                                                               # and here and there one flashes
    pts = P[_inside(P[:4000], off(U, -1.2 * s))[:len(P)]] if n <= 4000 else P[:4000][_inside(P[:4000], off(U, -1.2 * s))]
    for i, (x, y) in enumerate(pts[:max(6, int(n / 95))].tolist()):
        q = s * (2.6 if i % 6 == 0 else 1.5) * rng.uniform(0.8, 1.25)
        G.put("#FFFFFF", [(x + q * e * math.cos(a), y + q * e * math.sin(a)) for a, e in ((TAU * j / 8, 1.0 if j % 2 == 0 else 0.20) for j in range(8))])
    G.lay(doc, layer)
    L.grain = s
    return [(float(x), float(y), s) for x, y in pts[:600]]


def _stripe(doc, layer, P, box, cols, tilt=0.0):
    """A smooth fade from the top of the box to its foot."""
    x0, y0, x1, y1 = box
    d = tilt * (y1 - y0)
    _grad(doc, layer, P, ((x0 + x1) / 2 - d, y0), ((x0 + x1) / 2 + d, y1), cols)


def _gloss(doc, layer, letters, h, light, how=0.5):
    """The wet shine on paint: a bright window along the upper left of every letter."""
    for g in letters:
        a, b, c, d = [q / SC for q in bounds(g)]
        I = off(g, -0.045 * h)
        Z = _clip(I, move(I, 0.035 * h, 0.050 * h), SUB)
        n = 24
        top = [(a - 9, b - 9), (c + 9, b - 9)] + [(c + 9 - (c - a + 18) * i / n, b + (d - b) * (how + 0.07 * math.sin(i / n * math.pi * 2))) for i in range(n + 1)]
        Z = _clip(Z, [[(int(x * SC), int(y * SC)) for x, y in top]], AND)
        Z = off(off(Z, -0.004 * h), 0.004 * h)
        if Z:
            doc.add(layer, Shape(_to_path(Z), fill=light, evenodd=True))


def _candy(doc, layer, rng, U, letters, L, h, box):
    """Candy paint: deep colour that glows from within, with metal flake in it, and a wet shine."""
    C = _ramp(L, 0, box) if L.stone not in ("diamond", "rainbow") else STONE[rng.choice(["ruby", "sapphire", "purple", "pink", "emerald"])]
    x0, y0, x1, y1 = box
    for g in letters:
        a, b, c, d = [q / SC for q in bounds(g)]
        _stripe(doc, layer, g, (a, b, c, d), _steps([C[1], C[2], C[3], mix(C[3], C[4], 0.45), C[3], C[2], C[1], C[0]], 70), 0.10)
    m = min(doc.width, doc.height)
    J = np.random.default_rng(rng.getrandbits(32))
    n = int(min(9000, 1.2 * (x1 - x0) * (y1 - y0) / (0.0052 * m) ** 2 * 0.35))
    P = np.column_stack([J.uniform(x0, x1, n), J.uniform(y0, y1, n)])
    P = P[_inside(P, off(U, -0.01 * h))]
    T = Tones()
    for (x, y), k, q in zip(P.tolist(), J.choice([2, 3, 4, 5], len(P), p=[0.15, 0.35, 0.35, 0.15]).tolist(), J.uniform(0.0007, 0.0017, len(P)).tolist()):
        T.put(mix(C[k], C[3], 0.25), [(x + q * m * math.cos(TAU * i / 5 + x), y + q * m * math.sin(TAU * i / 5 + x)) for i in range(5)])
    T.lay(doc, layer)
    _gloss(doc, layer, letters, h, mix(C[5], C[4], 0.25))
    return [(float(x), float(y), 0.02 * h) for x, y in P[:300]]


def _licks(rng, box, h):
    """Hot rod flames that lick up from the foot of the box: long tongues with round pockets between them."""
    x0, y0, x1, y1 = box
    H, W = y1 - y0, x1 - x0
    step = 0.17 * H
    n = max(4, round(W / step) + 2)
    P = [[(x0 - H, y1 + H), (x0 - H, y1 - 0.13 * H), (x1 + H, y1 - 0.13 * H), (x1 + H, y1 + H)]]
    lean = rng.choice([-1, 1])
    for i in range(-1, n + 1):
        x = x0 + W * i / (n - 1) + rng.uniform(-0.2, 0.2) * step
        L = H * rng.choice([0.42, 0.55, 0.70, 0.86, 0.98]) * rng.uniform(0.9, 1.08)
        w0, bow, ph = step * rng.uniform(0.62, 0.85), step * rng.uniform(0.45, 0.85), rng.uniform(-0.5, 0.5)
        A, B = [], []
        for j in range(31):
            t = j / 30
            cx = x + lean * bow * math.sin(TAU * (0.62 * t + 0.05) + ph) + lean * 0.22 * H * t * t
            y = y1 - 0.02 * H - L * t
            w = w0 * (1 - t) ** 1.15 * (1 + 0.25 * math.sin(math.pi * t))
            A.append((cx - w / 2, y))
            B.append((cx + w / 2, y))
        P.append(A + B[::-1])
    Q = _join([[[(int(x * SC), int(y * SC)) for x, y in _ccw(q)]] for q in P])
    r = 0.24 * step                                                           # round pockets between the tongues
    return off(off(Q, r), -r)


def _flames(doc, layer, rng, U, letters, L, h, box):
    """Flames airbrushed on deep lacquer, with a pinstripe round them."""
    C = STONE["black"] if L.stone in ("diamond", "canary", "ruby", "rainbow") else _ramp(L, 0, box)
    cool = L.stone in ("sapphire", "emerald", "purple")
    F = {"sapphire": ["#0B2A9C", "#1E6BFF", "#36C8FF", "#C8F6FF", "#FFFFFF"], "emerald": ["#0A5A2A", "#1FB84A", "#9CF03C", "#F2FFB0", "#FFFFFF"], "purple": ["#5A1296", "#C02BE0", "#FF6AC8", "#FFD2F0", "#FFFFFF"]}[L.stone] if cool else \
        ["#B80E0E", "#F23A0C", "#FF8A12", "#FFD028", "#FFF6B0"]
    _stripe(doc, layer, U, box, _steps([mix(C[1], C[2], 0.6), C[1], mix(C[0], C[1], 0.5), C[0]], 40))
    fire = _clip(_licks(rng, box, h), off(U, 0.02 * h), AND)
    H = box[3] - box[1]
    pin = mix("#36C8FF", "#FFFFFF", 0.2) if not cool else "#FFFFFF"
    put = lambda P, c: P and doc.add(layer, Shape(_to_path(P), fill=c, evenodd=True))
    put(_clip(off(fire, 0.020 * H), U, AND), pin)
    put(_clip(off(fire, 0.008 * H), U, AND), C[0])
    n = 20
    for i in range(n):                                                        # from its edge to its hot heart
        t = i / (n - 1)
        k = t * (len(F) - 1)
        a = min(len(F) - 2, int(k))
        P = move(off(fire, -0.052 * H * t ** 1.2), 0, 0.10 * H * t)
        put(_clip(P, U, AND), mix(F[a], F[a + 1], k - a))
    _gloss(doc, layer, letters, h, mix(C[4], C[5], 0.5), 0.36)
    return [(x / SC, y / SC, 0.02 * h) for r in fire for x, y in r[::14]][:300]


def _leopard(doc, layer, rng, U, letters, L, h, box):
    """Leopard print."""
    C = ["#7A4A14", "#C98A34", "#EBC078", "#2A1406"] if L.stone in ("diamond", "canary", "rainbow") else [_ramp(L, 0, box)[q] for q in (1, 3, 4, 0)]
    _stripe(doc, layer, U, box, _steps([C[2], mix(C[1], C[2], 0.6), mix(C[1], C[2], 0.2), C[1]], 40), 0.15)
    x0, y0, x1, y1 = box
    s = 0.145 * h * max(0.5, L.gem)
    S, B = Tones(), Tones()
    nx, ny = int((x1 - x0) / s) + 2, int((y1 - y0) / s / 0.85) + 2
    seen = []
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + (i + 0.5 * (j % 2) + rng.uniform(-0.22, 0.22)) * s, y0 + (j + rng.uniform(-0.2, 0.2)) * s * 0.85
            r, a0 = s * rng.uniform(0.28, 0.40), rng.uniform(0, TAU)
            sq = rng.uniform(0.7, 1.0)
            B.put(mix(C[0], C[1], 0.55), [(x + 0.72 * r * math.cos(TAU * k / 12), y + 0.72 * r * sq * math.sin(TAU * k / 12)) for k in range(12)])
            parts = rng.choice([2, 2, 3, 3, 1])
            for q in range(parts):                                            # broken rings
                a, d = a0 + TAU * q / parts, TAU / parts * rng.uniform(0.55, 0.78)
                m_ = 9
                out = [(x + r * (1.12 + 0.10 * math.sin(5 * e + a0)) * math.cos(e), y + sq * r * (1.12 + 0.10 * math.sin(5 * e + a0)) * math.sin(e)) for e in (a + d * z / m_ for z in range(m_ + 1))]
                in_ = [(x + r * (0.66 + 0.10 * math.cos(4 * e + a0)) * math.cos(e), y + sq * r * (0.66 + 0.10 * math.cos(4 * e + a0)) * math.sin(e)) for e in (a + d * z / m_ for z in range(m_, -1, -1))]
                S.put(C[3], out + in_)
            seen.append((x, y, 0.02 * h))
            if rng.random() < 0.5:
                x, y, r = x + 0.5 * s, y + rng.uniform(-0.2, 0.2) * s, 0.07 * s
                S.put(C[3], [(x + r * math.cos(TAU * k / 8), y + r * math.sin(TAU * k / 8)) for k in range(8)])
    B.lay(doc, layer, U)
    S.lay(doc, layer, U)
    _gloss(doc, layer, letters, h, mix(C[2], "#FFFFFF", 0.75), 0.42)
    q = _inside(np.array([p[:2] for p in seen]), U)
    return [p for p, o in zip(seen, q) if o]


def _chamfer(doc, layer, U, ramp, h, w, dark=0.0):
    """The edge of a letter, cut at a slant: bright above, deep below."""
    if realstones.real():                                                     # (in strips, so that it closes where a corner opens)
        n = max(4, min(math.ceil(w / (0.0042 * h)), math.ceil(w / (0.00085 * BIGGER.get()))))
        fine, V = 0.0003 * h, _even(U, 0.0004 * h)
        for i in range(n):
            T, d = Tones(), w / n
            o = d * (2.2 if i < n - 1 else 1.0)                               # (well under the next strip)
            for R, u, v, x, y in _facets(_even(off(V, -i * d, pc.JT_MITER), fine) if i else V, o, h, 0.03):
                val = 0.46 - dark - 0.46 * (0.5 * u + 0.86 * v) + 0.10 * math.sin((x - y) / h * 4) + 0.12 * (0.4 - i / n)
                T.put(_tone(ramp, val), R)
            T.lay(doc, layer, U)
        return
    T = Tones()
    for ax, ay, bx, by, u, v in _edges(U):
        val = 0.46 - dark - 0.46 * (0.5 * u + 0.86 * v) + 0.10 * math.sin((ax - ay) / h * 4)
        T.put(_tone(ramp, val), [(ax, ay), (bx, by), (bx - u * w, by - v * w), (ax - u * w, ay - v * w)])
    T.lay(doc, layer, U)


def _sheet(doc, layer, F, k, x0, y0, ramp, U, n=15):
    """A field of heights 0 to 1, laid down in steps of colour inside the letters."""
    from .flames import area
    n = 3 * n if realstones.real() else n
    doc.add(layer, Shape(_to_path(U), fill=ramp[0], evenodd=True))
    for i in range(1, n):
        q = i / n
        P = _clip(move(area(F, q, k), x0, y0), U, AND)
        if P:
            doc.add(layer, Shape(_to_path(P), fill=_tone(ramp, q ** 0.9), evenodd=True))


def _liquid(doc, layer, rng, U, letters, L, h, box, edge=True):
    """Metal like a pool that somebody has touched: patches of light and deep shade that run into one another."""
    x0, y0, x1, y1 = box
    k = h / 46 if (x1 - x0) / h < 9 else h / 34
    nx, ny = int((x1 - x0) / k) + 3, int((y1 - y0) / k) + 3
    g = np.random.default_rng(rng.getrandbits(32))
    Y, X = np.mgrid[0:ny, 0:nx].astype(np.float32) * (k / h)
    a, b, c = (_noise(g, ny, nx, q * h / k)[:ny, :nx] - 0.5 for q in (0.34, 0.20, 0.10))
    s = rng.choice([-1, 1])
    F = 0.5 + 0.5 * np.sin(8.5 * (0.45 * X * s + Y) + 15 * a + 8 * b)
    F = 0.66 * F + 0.34 * (0.5 + 0.5 * np.sin(17 * (Y - 0.5 * s * X) + 12 * b + 10 * a)) + 0.34 * c
    F = np.clip((F - 0.06) / 0.84, 0, 0.999) ** 0.90
    ramp = [mix(L.mt[0], "#000000", 0.25), L.mt[1], L.mt[2], L.mt[3], L.mt[4], L.mt[5]]
    _sheet(doc, layer, F, k, x0 - k / 2, y0 - k / 2, ramp, U)
    if edge:
        _chamfer(doc, layer, U, L.mt, h, 0.030 * h)
    return [(x0 + float(i) * k, y0 + float(j) * k, 0.02 * h) for j, i in zip(*np.nonzero(F > 0.93))][::7][:300]


def _horizon(doc, layer, rng, U, letters, L, h, box):
    """Two-tone chrome: a coloured sky that pales down to a dark, wavy horizon, and bright metal under it."""
    C = L.mt if L.stone in ("diamond", "rainbow", "black") else [mix(_ramp(L, 0, box)[0], "#000000", 0.3), *_ramp(L, 0, box)]
    M = METAL["silver"] if L.metal == "gold" and L.stone != "diamond" or L.stone not in ("diamond", "rainbow", "black") else L.mt
    sky = _steps([C[1], C[2], C[3], mix(C[3], C[4], 0.6), C[5], "#FFFFFF"], 24)
    low = _steps(["#050406", M[0], M[1], M[3], M[5], M[4], M[2], M[3], M[5], "#FFFFFF"], 26)
    ph, seen = rng.uniform(0, TAU), []
    for g in letters:
        a, b, c, d = [q / SC for q in bounds(g)]
        n = max(8, int((c - a) / (0.035 * h)))
        xs = [a - 2 + (c - a + 4) * i / n for i in range(n + 1)]
        line = lambda t, w: [(x, b + (d - b) * t + w * h * (0.028 * math.sin(x / h * 9 + ph) + 0.016 * math.sin(x / h * 21 + 2 * ph))) for x in xs]
        mid, cut = 0.56, []
        for i, col in enumerate(sky):
            t = i / len(sky)
            cut.append((t * mid, 0.2 + 0.8 * t, col))
        for i, col in enumerate(low):
            t = i / len(low)
            cut.append((mid + t * (1 - mid), 1 - 0.75 * t, col))
        for i, (t, w, col) in enumerate(cut):
            top = line(t, w) if i else [(xs[0], b - 9), (xs[-1], b - 9)]
            P = _clip([[(int(x * SC), int(y * SC)) for x, y in top + [(xs[-1], d + 9), (xs[0], d + 9)]]], g, AND)
            if P:
                doc.add(layer, Shape(_to_path(P), fill=col, evenodd=True))
        seen += [(x, y, 0.02 * h) for x, y in line(mid - 0.03, 1)[::4]]
    _chamfer(doc, layer, U, M, h, 0.030 * h)
    return seen


def _brushed(doc, layer, rng, U, letters, L, h, box):
    """Rolled metal: streaks of light run across the whole word at a slant, and a deep chiselled edge."""
    x0, y0, x1, y1 = box
    lean = rng.choice([-1, 1]) * rng.uniform(0.55, 0.9)
    A, B = min(x0, x0 + lean * (y1 - y0)) - 0.1 * h, max(x1, x1 + lean * (y1 - y0)) + 0.1 * h
    P = [(rng.uniform(1.1, 1.7), rng.uniform(0, TAU)), (rng.uniform(2.6, 3.8), rng.uniform(0, TAU)), (rng.uniform(6, 9), rng.uniform(0, TAU))]
    hot, x = [], A + rng.uniform(0.1, 0.5) * h
    while x < B:
        hot.append((x, h * rng.uniform(0.018, 0.045)))
        x += h * rng.choice([0.30, 0.55, 0.85, 1.2])
    w, T = 0.018 * h, Tones()
    n = int((B - A) / w) + 1
    for i in range(n):
        x = A + (i + 0.5) * w
        v = 0.44 + 0.17 * math.sin(P[0][0] * TAU * x / h / 1.6 + P[0][1]) + 0.10 * math.sin(P[1][0] * TAU * x / h / 1.6 + P[1][1]) + 0.05 * math.sin(P[2][0] * TAU * x / h / 1.6 + P[2][1])
        v += sum(0.55 * math.exp(-((x - q) / r) ** 2) for q, r in hot)
        a, b = x - w * 0.52, x + w * 0.52
        T.put(_tone(L.mt[:6], v), [(a, y0 - 2), (b, y0 - 2), (b - lean * (y1 - y0 + 4), y1 + 2), (a - lean * (y1 - y0 + 4), y1 + 2)])
    T.lay(doc, layer, U)
    _chamfer(doc, layer, U, L.mt, h, 0.062 * h, 0.10)
    return [(q - lean * t * (y1 - y0), y0 + t * (y1 - y0), 0.03 * h) for q, _r in hot for t in (0.2, 0.5, 0.8)]


def _flakes(T, ramp, x, y, v, long, thin, a, g, tip=0.5):
    """Many tiny grains of metal at once, each a shade of its own: drawn to a point at both ends."""
    c, s = np.cos(a), np.sin(a)
    Q = np.stack([np.stack([x + long * p * c - thin * q * s, y + long * p * s + thin * q * c], -1) for p, q in ((-1, 0), (-tip, -1), (tip, -1), (1, 0), (tip, 1), (-tip, 1))], 1)
    i = np.clip((v * 26).astype(int), 0, 25)
    for k in np.unique(i):
        T.setdefault(_tone(ramp, (k + 0.5) / 26), []).extend(Q[i == k].tolist())


def scratched(doc, layer, U, P, long, a, box, hot, g):
    """Fine scratches for a video: where they lie, how long and which way, and how each is tipped. Every one lights up when the light comes from its side.
    hot: where one broad light lies on them in the beginning (how far down 0..1, its slant, how wide), or None."""
    doc.solid.setdefault("scratch", []).append(dict(layer=layer, U=U, P=np.asarray(P, float), long=np.asarray(long, float), a=np.asarray(a, float), tip=g.uniform(0, TAU, len(P)), box=box, hot=hot))


def _leaf(doc, layer, rng, U, letters, L, h, box):
    """Real gold seen from near: fine grain all over, every speck of it lit in its own way; and where the light falls, it lies in brush strokes as fine as hairs."""
    x0, y0, x1, y1 = box
    m, M = min(doc.width, doc.height), L.mt[:6] + ["#FFFFFF"]
    g = np.random.default_rng(rng.getrandbits(32))
    wide, tall = x1 - x0, y1 - y0
    k = max(0.006 * m, max(wide, tall) / 150)
    nx, ny = int(wide / k) + 4, int(tall / k) + 4
    Y, X = np.mgrid[0:ny, 0:nx].astype(np.float32)
    n = 0.55 * _noise(g, ny, nx, max(6, nx / 4))[:ny, :nx] + 0.45 * _noise(g, ny, nx, max(4, nx / 11))[:ny, :nx] - 0.5
    lean, at = rng.choice([-1, 1]) * rng.uniform(0.25, 0.6), rng.uniform(0.28, 0.46)
    t = Y * k / tall + lean * (X * k / wide - 0.5) + 0.35 * n
    hot = np.exp(-((t - at) / 0.13) ** 2) + 0.55 * np.exp(-((t - at - 0.55) / 0.09) ** 2)
    live = SOLID.get()                                                       # (a video lights the strokes of the brush itself, wherever the light is just then: bling3d.py)
    F = np.clip(0.47 + 0.34 * n + (0.05 if live else 1) * (0.36 * hot - 0.16 * np.exp(-((t - at - 0.27) / 0.12) ** 2)) - 0.10 * np.clip(t - 0.6, 0, 1), 0.10, 0.96)
    _sheet(doc, layer, F, k, x0 - k / 2, y0 - k / 2, M, U)

    def see(P, A):
        return A[np.clip((P[:, 1] - y0) / k, 0, ny - 1).astype(int), np.clip((P[:, 0] - x0) / k, 0, nx - 1).astype(int)]

    def places(many):
        P = np.column_stack([g.uniform(x0, x1, many), g.uniform(y0, y1, many)])
        return P[_inside(P, U)]
    s, size_, much = 0.00092 * m, wide * tall, _bd("grain")
    T = Tones()
    P = places(int(min(60000, size_ / (3.1 * s) ** 2) * much))                       # the grain
    b = see(P, hot)
    P = P[g.random(len(P)) > (0.0 if live else 0.55) * b]
    v, e = see(P, F), g.exponential(1.0, len(P))
    v = v + (0.45 if live else 1) * np.where(g.random(len(P)) < 0.66, 0.115 * e, -0.045 * e)
    r = s * np.clip(g.lognormal(-0.25, 0.42, len(P)), 0.35, 2.4)
    _flakes(T, M, P[:, 0], P[:, 1], v, r * g.uniform(1.0, 2.1, len(P)), r * 0.62, g.normal(0.35 * lean, 0.7, len(P)), g)
    P = places(int(min(30000, size_ / (4.4 * s) ** 2) * much))                       # the strokes of the brush
    b = see(P, hot)
    if live:
        q = P[:int(0.55 * len(P))]
        scratched(doc, layer, U, q, s * g.uniform(8, 30, len(q)), g.normal(0.18 * lean, 0.035, len(q)) + 0.10 * np.sin(q[:, 0] / wide * 3.0), box, (at, lean, 0.13), g)
    P = P[g.random(len(P)) < (0.0 if live else 0.05) + (0.0 if live else 0.95) * np.clip(b, 0, 1) ** 1.3]
    v, b = see(P, F), see(P, hot)
    v = v + g.normal(0.02, 0.10, len(P)) * (0.5 + b) + np.where(g.random(len(P)) < 0.16, 0.22, 0) * b
    long = s * g.uniform(8, 34, len(P)) * (0.5 + 0.7 * np.clip(b, 0, 1))
    _flakes(T, M, P[:, 0], P[:, 1], v, long, s * g.uniform(0.28, 0.62, len(P)), g.normal(0.18 * lean, 0.035, len(P)) + 0.10 * np.sin(P[:, 0] / wide * 3.0), g, 0.3)
    n = len(doc.layer(layer))
    T.lay(doc, layer, U)
    doc.grain = T, doc.layer(layer)[n:]                                       # (plate.py lays shadows on it)
    _chamfer(doc, layer, U, L.mt, h, 0.022 * h)
    return [(x0 + q * wide, y0 + (at - lean * (q - 0.5)) * tall, 0.04 * h) for q in (0.15, 0.4, 0.6, 0.85)]


def _chrome(doc, layer, rng, U, letters, L, h, box):
    """Black chrome: nearly black, and one horizon in it as sharp as a knife."""
    M, seen = L.mt if L.metal not in ("silver", "blue") else ["#020203", "#0A0B0E", "#1B1F24", "#59626B", "#AEB7BF", "#EEF2F5", "#FFFFFF"], []
    deep = mix(M[0], "#000000", 0.55)
    top = _steps([mix(M[1], "#000000", 0.35), deep, mix(M[1], "#000000", 0.2), M[1], M[2], M[4], "#FFFFFF"], 80)
    low = _steps(["#000000", deep, mix(M[1], "#000000", 0.4), M[1], M[2], mix(M[2], M[3], 0.5)], 60)
    at = rng.uniform(0.44, 0.56)
    for g in letters:
        a, b, c, d = [q / SC for q in bounds(g)]
        mid = b + (d - b) * at
        Y = [b - 2 + (mid - b + 2) * (1 - (1 - i / len(top)) ** 2.6) for i in range(len(top))]      # it gets light late, and all at once
        Y += [mid + (d - mid) * i / len(low) for i in range(len(low))]
        for i, col in enumerate(top + low):                                   # (each only a little way under the next ones: what nobody sees makes large files)
            _band(doc, layer, g, a, c, Y[i], min(d + 2, max(Y[i + 3], Y[i] + 0.004 * h)) if i + 3 < len(Y) else d + 2, col)
        seen += [(a + (c - a) * q, mid - 0.004 * h, 0.03 * h) for q in (0.2, 0.5, 0.8)]
    _chamfer(doc, layer, U, L.mt, h, 0.020 * h)
    return seen


def _band(doc, layer, g, a, c, y0, y1, col):
    P = _clip([[(int(x * SC), int(y * SC)) for x, y in ((a - 9, y0), (c + 9, y0), (c + 9, y1), (a - 9, y1))]], g, AND)
    if P:
        doc.add(layer, Shape(_to_path(P), fill=col, evenodd=True))


def _steel(doc, layer, rng, U, letters, L, h, box):
    """Metal brushed lengthwise: thousands of fine scratches, and one light that burns white in them with the shade right under it."""
    x0, y0, x1, y1 = box
    M, T, seen = L.mt[:6] + ["#FFFFFF"], Tones(), []
    n = max(60, min(460, int((y1 - y0) / (0.0020 * min(doc.width, doc.height)))))
    s, hot, wide = (y1 - y0) / n, rng.uniform(0.36, 0.48), (x1 - x0)
    lean, ph = rng.uniform(-0.10, 0.10), rng.uniform(0, TAU)
    live = SOLID.get()
    if live:
        g = np.random.default_rng(rng.getrandbits(32))
        q = np.column_stack([g.uniform(x0, x1, 9000), g.uniform(y0, y1, 9000)])
        scratched(doc, layer, U, q[_inside(q, U)], h * g.uniform(0.03, 0.16, int(_inside(q, U).sum())), 0.0 * q[_inside(q, U)][:, 0], box, (hot, lean, 0.105), g)

    def light(x, y):
        t = (y - y0) / (y1 - y0) - lean * ((x - x0) / wide - 0.5) - hot
        v = 0.50 + 0.10 * math.sin((x - x0) / wide * 5 + ph) + (0.05 if live else 1) * (0.56 * math.exp(-(t / 0.105) ** 2) - 0.44 * math.exp(-((t - 0.20) / 0.075) ** 2))
        return v + 0.10 * t
    for j in range(n):
        y = y0 + j * s
        x = x0 - rng.uniform(0, 0.5) * h
        while x < x1:
            q = h * rng.uniform(0.10, 0.55)
            T.put(_tone(M, light(x + q / 2, y) + rng.gauss(0, 0.045 * _bd("grain"))), [(x, y), (x + q * 1.02, y), (x + q * 1.02, y + s * 1.12), (x, y + s * 1.12)])
            x += q
    T.lay(doc, layer, U)
    _chamfer(doc, layer, U, L.mt, h, 0.022 * h)
    for q in (0.12, 0.35, 0.6, 0.85):
        x = x0 + q * wide
        seen.append((x, y0 + (y1 - y0) * (hot + lean * (q - 0.5)), 0.04 * h))
    return seen


def _middles(g, step, low):
    """Places along the middle of the strokes of a letter, a step apart: [(x, y, how far to the edge)]."""
    a, b, c, d = [q / SC for q in bounds(g)]
    e = step / 7
    X, Y = np.meshgrid(np.arange(a + e / 2, c, e), np.arange(b + e / 2, d, e))
    P = np.column_stack([X.ravel(), Y.ravel()])
    P = P[_inside(P, g)]
    if not len(P):
        return []
    E = []
    for q in g:
        for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / SC / e))
            E += [((ax + (bx - ax) * i / n) / SC, (ay + (by - ay) * i / n) / SC) for i in range(n)]
    E = np.array(E)
    D = np.concatenate([np.sqrt(((P[i:i + 400, None] - E[None]) ** 2).sum(2)).min(1) for i in range(0, len(P), 400)])
    at = {(round(x / e), round(y / e)): k for (x, y), k in zip(P.tolist(), D.tolist())}
    ridge = np.array([all(at.get((round(x / e) + i, round(y / e) + j), 0) <= k + 0.15 * e or at.get((round(x / e) - i, round(y / e) - j), 0) <= k + 0.15 * e for i, j in ((1, 0), (0, 1), (1, 1), (1, -1)))
                      and sum(at.get((round(x / e) + i, round(y / e) + j), 0) <= k + 0.02 * e and at.get((round(x / e) - i, round(y / e) - j), 0) <= k + 0.02 * e for i, j in ((1, 0), (0, 1), (1, 1), (1, -1))) >= 1 for (x, y), k in zip(P.tolist(), D.tolist())], bool)
    ok = ridge & (D > low)
    P, D = P[ok], D[ok]
    out = []
    if not len(P):
        return out
    i = int(np.argmin(P[:, 1] + 0.3 * P[:, 0]))
    near = np.full(len(P), 1e9)
    while True:
        out.append((float(P[i, 0]), float(P[i, 1]), float(D[i])))
        near = np.minimum(near, np.hypot(P[:, 0] - P[i, 0], P[:, 1] - P[i, 1]))
        free = near >= step
        if not free.any() or len(out) > 400:
            return out
        i = int(np.argmin(np.where(free, near - 0.25 * D, 1e9)))              # the next one along the stroke


def _studs(doc, layer, rng, U, letters, L, h, box):
    """Single large stones in a row along every stroke, on poured metal."""
    _liquid(doc, layer, rng, U, letters, L, h, box)
    T, S, seen = Tones(), Tones(), []
    fat = sorted(q[2] for g in letters for q in _middles(g, 0.22 * h, 0.0))
    fat = [q for q in fat if q > 0.42 * fat[-1]]
    wide = fat[len(fat) // 2] if fat else 0.05 * h                      # the same for all its letters
    for g in letters:
        r0 = min(0.060 * h * max(0.5, min(1.7, L.gem)), 0.62 * max(wide, 0.02 * h))
        for x, y, d in _middles(g, 2.75 * r0, 0.55 * r0):
            r = min(r0, 0.86 * d) * rng.choice([1.0, 1.0, 0.94, 0.80])
            for q, c in ((1.30, L.mt[0]), (1.17, L.mt[4]), (1.02, L.mt[1])):    # a little cup that holds it
                S.setdefault((q, c), []).append([(x + q * r * math.cos(TAU * i / 20), y + q * r * math.sin(TAU * i / 20)) for i in range(20)])
            _stone(rng, T, x, y, r, _ramp(L, x, box), True)
            seen.append((x, y, r))
    for q, c in sorted(S, key=lambda e: -e[0]):
        P = Tones()
        for ring in S[(q, c)]:
            P.put(c, ring)
        P.lay(doc, layer)
    Tones({c: T[c] for c in sorted(T, key=lambda c: c != _ramp(L, 0, box)[2])}).lay(doc, layer)
    return seen


def _lava(doc, layer, rng, U, letters, L, h, box):
    """A black crust, and what glows through its cracks and along its edge."""
    H = {"emerald": ["#0B3A10", "#1FA82E", "#8CFF3C", "#F2FFB8"], "sapphire": ["#07205C", "#1464E8", "#5CD0FF", "#F0FCFF"], "purple": ["#2C0A5C", "#8A24E0", "#E07CFF", "#FCEBFF"], "pink": ["#5C0A38", "#E0248A", "#FF8AC8", "#FFF0F8"]}.get(L.stone, ["#5A0D05", "#DE370A", "#FF961E", "#FFF0A0"])
    x0, y0, x1, y1 = box
    k = h / 50 if (x1 - x0) / h < 9 else h / 38
    nx, ny = int((x1 - x0) / k) + 3, int((y1 - y0) / k) + 3
    g = np.random.default_rng(rng.getrandbits(32))
    a, b, c = (_noise(g, ny, nx, q * h / k)[:ny, :nx] for q in (0.30, 0.17, 0.07))
    crack = lambda n: np.clip(1 - np.abs(n * 2 - 1) * 3.6, 0, 1)
    F = np.maximum(crack(a * 0.72 + b * 0.28) ** 1.6, 0.86 * crack(b * 0.75 + c * 0.25) ** 2.4) * (0.62 + 0.55 * _noise(g, ny, nx, 0.4 * h / k)[:ny, :nx])
    _sheet(doc, layer, np.clip(F, 0, 0.999), k, x0 - k / 2, y0 - k / 2, ["#07060A", "#0E0A0C", mix(H[0], "#0E0A0C", 0.35), H[1], H[2], H[3]], U, 13)
    n = 9                                                                     # the heat round its edge
    for i in range(n):
        t = i / (n - 1)
        P = _clip(U, off(U, -0.052 * h * (1 - t) ** 1.3 - 0.006 * h), SUB)
        q = t * 2.999
        if P:
            doc.add(layer, Shape(_to_path(P), fill=mix([mix(H[0], "#0E0A0C", 0.35), H[1], H[2], H[3]][int(q)], [H[1], H[1], H[2], H[3]][int(q) + 1] if int(q) < 3 else H[3], q - int(q)), evenodd=True))
    return [(x0 + float(i) * k, y0 + float(j) * k, 0.02 * h) for j, i in zip(*np.nonzero(F > 0.8))][::11][:200]


def _bulbs(doc, layer, rng, U, letters, L, h, box):
    """The letters of a show: painted, with a row of lit bulbs in them."""
    C = _ramp(L, 0, box) if L.stone not in ("diamond", "rainbow", "black") else STONE[rng.choice(["ruby", "ruby", "sapphire", "purple", "emerald"])]
    for g in letters:
        _stripe(doc, layer, g, [q / SC for q in bounds(g)], _steps([C[2], mix(C[2], C[1], 0.5), C[1], C[0]], 34), 0.0)
    _chamfer(doc, layer, U, [C[0], C[1], C[2], C[3], C[4]], h, 0.026 * h)
    fat = sorted(q[2] for g in letters for q in _middles(g, 0.22 * h, 0.0))
    fat = [q for q in fat if q > 0.42 * fat[-1]] if fat else [0.05 * h]
    r0 = min(0.040 * h * max(0.6, min(1.6, L.gem)), 0.42 * fat[len(fat) // 2])
    seen = [(x, y, min(r0, 0.6 * d)) for g in letters for x, y, d in _middles(g, 3.3 * r0, 0.7 * r0)]
    for q, c, dx in ((2.35, mix(C[2], "#FFB43C", 0.38), 0), (1.85, mix(C[2], "#FFC85C", 0.68), 0), (1.32, "#7A4A10", 0), (1.12, "#FFB72E", 0), (0.88, "#FFE07A", 0.04), (0.60, "#FFF7D2", 0.10), (0.28, "#FFFFFF", 0.20)):
        T = Tones()
        for x, y, r in seen:
            T.put(c, [(x - dx * r + q * r * math.cos(TAU * i / 18), y - dx * r + q * r * math.sin(TAU * i / 18)) for i in range(18)])
        T.lay(doc, layer, U if q > 1.5 else None)
    return seen


def _vinyl(doc, layer, rng, U, letters, L, h, box):
    """A record: grooves, the light that lies on them, and a coloured label."""
    x0, y0, x1, y1 = box
    x, y, R = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
    put = lambda q, c, n=160: doc.add(layer, Shape(polygon([(x + q * R * math.cos(TAU * i / n), y + q * R * math.sin(TAU * i / n)) for i in range(n)]), fill=c))
    put(1.0, "#0B0C10")
    fans = [(-2.25, 0.34), (-2.25 + math.pi, 0.34), (-0.85, 0.16), (-0.85 + math.pi, 0.16)]
    for i in range(44):                                                       # every groove by itself, brighter where the light lies
        q = 0.985 - 0.0142 * i
        put(q, "#17181F" if i % 2 else "#0B0C10")
        if i % 2 == 0:
            for a, w in fans:
                for j in range(6):
                    s = w * (1 - j / 6)
                    c = mix("#17181F", "#9AA2B4", ((j + 1) / 6) ** 1.8 * (0.75 if w > 0.3 else 0.4))
                    n = 14
                    ring = lambda e: [(x + e * R * math.cos(a - s + 2 * s * z / n), y + e * R * math.sin(a - s + 2 * s * z / n)) for z in range(n + 1)]
                    doc.add(layer, Shape(polygon(ring(q) + ring(q - 0.0142)[::-1]), fill=c))
    C = L.st if L.stone not in ("diamond", "rainbow") else STONE["ruby"]
    for q, c in ((0.365, L.mt[1]), (0.355, L.mt[4]), (0.335, C[1]), (0.325, C[2])):
        put(q, c)
    return [(x + 0.8 * R * math.cos(-2.25), y + 0.8 * R * math.sin(-2.25), 0.02 * h)]


PAINTS = {**jewels.PAINTS, "leaf": _leaf, "halves": blingwords.halves, **blingpaint.PAINTS, **iris.PAINTS, **neonpop.PAINTS, "chrome": _chrome, "steel": _steel, "lava": _lava, "bulbs": _bulbs, "vinyl": _vinyl, "candy": _candy, "flames": _flames, "leopard": _leopard, "liquid": _liquid, "horizon": _horizon, "brushed": _brushed, "studs": _studs}


def _face(doc, layer, rng, letters, L, h, box):
    """Fill the letters. Tells where the stones are."""
    ramp, seen = L.mt, []
    U = _join(letters)
    gem = max(0.35, min(2.6, L.gem))
    if L.face == "polished":
        x0, y0, x1, y1 = [q / SC for q in bounds(U)]
        sky, low = ([ramp[4], ramp[5], ramp[6]], [ramp[1], ramp[2], ramp[4], ramp[5]])
        cols = _steps([ramp[3], ramp[4], ramp[6], ramp[5], ramp[4]], 26) + _steps([ramp[0], ramp[1], ramp[3], ramp[4], ramp[6]], 30)
        if realstones.real():
            cols = _soft(cols[:26], 3.5, 100) + _soft(cols[26:], 3.5, 100)
        for g in letters:                                                     # every letter mirrors the same horizon
            a, b, c, d = [q / SC for q in bounds(g)]
            _grad(doc, layer, g, ((a + c) / 2, b), ((a + c) / 2, d), cols)
        if realstones.real():
            _chamfer(doc, layer, U, ramp, h, 0.045 * h, -0.04)
            return [(x / SC, y / SC, 0.03 * h) for r in U for x, y in r[::9]]
        T = Tones()
        w = 0.045 * h
        for ax, ay, bx, by, u, v in _edges(U):                                # and has a chamfer
            val = 0.5 - 0.46 * (0.5 * u + 0.86 * v) + 0.12 * math.sin((ax - ay) / h * 4)
            T.put(_tone(ramp, val), [(ax, ay), (bx, by), (bx - u * w, by - v * w), (ax - u * w, ay - v * w)])
        T.lay(doc, layer, U)
        return [(x / SC, y / SC, 0.03 * h) for r in U for x, y in r[::9]]
    seat = mix(ramp[0], ramp[1], 0.5) if L.stone != "black" else ramp[1]
    doc.add(layer, Shape(_to_path(U), fill=seat, evenodd=True))
    if L.face in PAINTS:
        return PAINTS[L.face](doc, layer, rng, U, letters, L, h, box)
    if L.face == "fine":
        return _fine(doc, layer, rng, U, L, gem, box)
    if L.face == "glitter":
        s = 0.021 * h * gem
        x0, y0, x1, y1 = [q / SC for q in bounds(U)]
        nx, ny = int((x1 - x0) / s) + 2, int((y1 - y0) / s) + 2
        J = np.random.default_rng(rng.getrandbits(32))
        dx, dy = J.uniform(-0.42, 0.42, (ny + 1, nx + 1)), J.uniform(-0.42, 0.42, (ny + 1, nx + 1))
        gx, gy = x0 + (np.arange(nx + 1)[None] - 0.5 + dx) * s, y0 + (np.arange(ny + 1)[:, None] - 0.5 + dy) * s
        mid = np.column_stack([(gx[:-1, :-1] + s / 2).ravel(), (gy[:-1, :-1] + s / 2).ravel()])
        V = np.clip(J.normal(0, 0.24, (ny, nx)) + 0.55 + 0.17 * np.sin((gx[:-1, :-1] * 0.8 + gy[:-1, :-1]) / h * 6.0) + 0.16 * (0.5 - (gy[:-1, :-1] - y0) / (y1 - y0)), 0, 0.999)
        ok = _inside(mid, off(U, s * 0.75)).reshape(ny, nx)
        T = Tones()
        C3 = _ramp(L, 0, box)
        doc.layer(layer)[-1].fill = C3[2]
        for j, i in zip(*np.nonzero(ok)):
            C = _ramp(L, gx[j, i], box) if L.stone == "rainbow" else C3
            c = int(V[j, i] * 6)
            if c == 2 and L.stone != "rainbow":
                continue
            T.put(C[c], [(float(gx[j + a, i + b]), float(gy[j + a, i + b])) for a, b in ((0, 0), (0, 1), (1, 1), (1, 0))])
        T.lay(doc, layer, U)
        pts = mid[_inside(mid, U)]
        return [(float(x), float(y), s) for x, y in pts[J.permutation(len(pts))[:500]]]
    if realstones.real():
        return realstones.face(doc, layer, rng, letters, L, h, box, gem, BIGGER.get())
    T, beads = Tones(), Tones()
    if L.face == "baguette":
        a, b = 0.052 * h * gem, 0.128 * h * gem
        for g in letters:
            g_ = off(g, -0.008 * h)
            if not g_:
                continue
            x0, y0, x1, y1 = [q / SC for q in bounds(g_)]
            one = Tones()
            nx, ny = max(1, round((x1 - x0) / a)), max(1, round((y1 - y0) / b))
            a_, b_, z = (x1 - x0) / nx, (y1 - y0) / ny, 0.0028 * h
            for j in range(ny):
                for i in range(nx):
                    x, y = x0 + i * a_, y0 + j * b_
                    _long(rng, one, x + z, y + z * 1.6, x + a_ - z, y + b_ - z * 1.6, _ramp(L, x, box))
                    seen.append((x + a_ / 2, y + b_ * rng.uniform(0.25, 0.75), a_ / 2))
            one.lay(doc, layer, g_)
        q = np.array([p[:2] for p in seen]) if seen else np.zeros((0, 2))
        ok = _inside(q, U) if len(q) else []
        return [p for p, o in zip(seen, ok) if o]
    R = 0.047 * h * gem
    for g in letters:
        for x, y, r in _gems(rng, off(g, -0.004 * h), R):
            if r < 0.42 * R:                                                  # the smallest are beads of the metal that hold the others
                beads.put(ramp[4], [(x + r * math.cos(TAU * i / 8), y + r * math.sin(TAU * i / 8)) for i in range(8)])
                beads.put(ramp[6], [(x - r * 0.25 + r * 0.4 * math.cos(TAU * i / 6), y - r * 0.3 + r * 0.4 * math.sin(TAU * i / 6)) for i in range(6)])
                continue
            _stone(rng, T, x, y, r, _ramp(L, x, box), r > 0.7 * R)
            seen.append((x, y, r))
    beads.lay(doc, layer)
    order = Tones({c: T[c] for c in sorted(T, key=lambda c: c != _ramp(L, 0, box)[2])})      # the rounds first, their slopes on them
    order.lay(doc, layer)
    return seen


def _flare(x, y, r, turn=0.0):
    """A sparkle: four long rays and four short ones."""
    pts = []
    if realstones.real():                                                     # fine as needles, and a breath of light round its middle
        for i in range(48):
            q = 1.0 if i % 12 == 0 else 0.46 if i % 12 == 6 else 0.17 if i % 4 == 0 else 0.10 if i % 2 == 0 else 0.045
            pts.append((x + r * q * math.cos(TAU * i / 48 + turn), y + r * q * math.sin(TAU * i / 48 + turn)))
        return polygon(pts)
    for i in range(16):
        a = TAU * i / 16 + turn
        q = r if i % 4 == 0 else r * 0.34 if i % 4 == 2 else r * 0.075
        pts.append((x + q * math.cos(a), y + q * math.sin(a)))
    return polygon(pts)


def _border(L):
    """What runs round the letters: picked, or by chance (the same for the whole design)."""
    if not hasattr(L, "border"):
        g = random.Random(f"{L.font}{L.metal}{L.stone}{L.face}{L.arch}{L.back}{getattr(L, 'own', 0)}")
        L.border = _pick("bl_border", g.choice(["duo", "duo", "duo", "plain", "double", "beads", "stones"]) if realstones.real() else g.choice(["plain", "plain", "double", "beads", "stones", "rope"] if L.face not in ("diamonds", "studs") else ["plain", "plain", "double", "double", "beads", "rope"]))
        L.border = L.border if L.border in jewel.WIDE else "plain"
    return L.border


def _word(doc, rng, letters, L, h, W, H, layer="Logo", vp=None, plate=False):
    """A finished line of lettering."""
    if not letters:
        return
    if params.get().word_set >= 43:                                          # (what is in the letters changes nothing round them: a slider leaves the page as it is)
        rng = random.Random(rng.getrandbits(32))
    m = min(W, H)
    F = _join(letters)
    new = params.get().word_set >= 26
    edge = _border(L) if new else None
    rim = L.rim * h * (jewel.WIDE[edge] if new else 1.0) * (min(3.0, max(0.2, _bd("edge"))))
    doc.tint = L.mt[4]
    outer = off(F, rim, pc.JT_MITER if getattr(L, "thorny", False) else pc.JT_ROUND)
    box = [q / SC for q in bounds(F)]
    vp = vp or (W / 2, H * 0.5)
    solid, stones = SOLID.get(), layer
    if not plate:
        doc.fronts.append((outer, h))                                         # (what syrup runs over)
    if solid and plate:                                                       # what the word lies on: a body of its own
        doc.lit.append((off(outer, 0.05 * h), min(h, 0.42 * m)))
        doc.solid.update(side=L.side, view=L.view, disc=0.055 * m)
        stones = layer + " stones"
        if L.face in PAINTS or L.face == "polished":                                                  # (poured metal and records have no stones that light up one by one)
            doc.solid.setdefault("zones", []).append((F, 0))
    elif solid:                                                                 # (the block will be a real one)
        doc.lit.append((off(outer, 0.05 * h), min(h, 0.42 * m) * getattr(L, "halo", 1.0)))
        S = doc.solid
        S["thick"] = max(S.get("thick", 0.0), min(0.30 * m, 3.0 * L.depth * min(h, 0.5 * m)))
        S["deep"], S["side"], S["view"], S["link"] = max(S.get("deep", 0.0), 0.040 * min(h, 0.5 * m)), L.side, L.view, 0.045 * m
        S["gem"] = 0.0026 * m * max(0.35, min(2.6, L.gem)) if L.face == "fine" else 0.047 * h * max(0.35, min(2.6, L.gem))
        if L.face != "polished":
            stones = "Stones"
            S.setdefault("zones", []).append((F, 0 if L.face in PAINTS else S["gem"]))
        S.setdefault("cuts", []).append([off(g, rim) for g in letters])       # (letters that come one by one)
    else:
        tmp = Doc(W, H, "#000000")
        sil = _block(tmp, layer, outer, L, min(h, 0.32 * m), vp)          # (giant letters are not that much deeper)
        doc.lit.append((sil, min(h, 0.42 * m) * getattr(L, "halo", 1.0)))
        soft = params.get().word_set >= 27                                    # (no black line round it all)
        line = off(sil, (0.004 if soft else 0.016) * h)
        doc.add(layer, Shape(_to_path(line), fill=mix(L.side[0], L.side[1], 0.5) if soft else L.line, evenodd=True))
        doc.layer(layer).extend(tmp.layer(layer))
    if new:
        ring = _clip(outer, off(F, -0.10 * rim), SUB) if solid and (L.face != "polished" or getattr(L, "open", False)) else outer
        jewel.rim(doc, layer, F, L, rim, h, edge, ring, L.st if L.stone not in ("rainbow", "black") else STONE["diamond"])
    else:
        _rim(doc, layer, F, L, rim, h)
    inner = [off(g, -0.02 * h) or g for g in letters]
    if L.face != "polished":                                                  # the stones sit a little deeper than the rim
        doc.add(stones, Shape(_to_path(off(F, 0.3 * rim) if solid else F), fill=L.mt[0], evenodd=True))
        letters = inner
    gems = _face(doc, stones, rng, letters, L, h, box)
    doc.gems += [(x, y, r, h) for x, y, r in gems]
    tips = [(x / SC, y / SC) for r in outer for x, y in r]
    rng.shuffle(tips)
    k = round(L.spark * max(2, min(9, (box[2] - box[0]) / h * 1.5)))
    for x, y in tips:
        if k < 1:
            break
        if all(math.dist((x, y), q[:2]) > 0.55 * h for q in doc.stars):
            r = min(h, 0.24 * m) * rng.uniform(0.13, 0.30) * min(1.5, 0.7 + 0.3 * L.spark) * _bd("ray")
            doc.stars.append((x, y, r))
            k -= 1


def _light(doc, glow, inside=None):
    """The light that falls out behind the letters: one for all the lines. On some pages it is their shadow (walls.py)."""
    wider = _bd("glow")
    if not glow and wider > 1.02 and doc.lit and doc.background == "#000000":  # (a black page has none of its own)
        for i in range(44):
            t = i / 43
            P = _join([off(S, 0.17 * (wider - 1) * h * (1 - t) ** 1.5 + 0.004 * h) for S, h in doc.lit])
            doc.add("Glow" if SOLID.get() else "Wall", Shape(_to_path(P), fill=mix("#000000", doc.tint, min(1.0, 0.35 + 0.4 * (wider - 1)) * t ** 2), evenodd=True))
        return
    if hasattr(glow, "cast"):
        if not SOLID.get():
            glow.cast(doc)
        return
    if not glow or not doc.lit or wider < 0.03:
        return
    doc.shine = True
    n, e = 64 if realstones.real() else 26, 0.00012 * min(doc.width, doc.height) * SC                      # (light is soft: no need for corners finer than that)
    lit = [(pc.CleanPolygons(S, e) or S, h) for S, h in doc.lit]

    def wide(S, d):
        o = pc.PyclipperOffset(3, 2 * e)
        o.AddPaths(S, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        return o.Execute(d * SC)
    for i in range(n):
        t = i / (n - 1)
        P = _join([wide(S, (0.175 * (1 - t) ** 1.25 + 0.012) * h * wider) for S, h in lit])
        if params.get().word_set >= 26:                                       # (no notches where two letters meet)
            q = 0.11 * max(h for _S, h in lit) * (1 - 0.55 * t)
            P = off(off(P, q), -q)
        P = _clip(P, inside, AND) if inside else P
        doc.add("Glow" if SOLID.get() else "Wall", Shape(_to_path(P), fill=mix(glow[1], glow[0], t ** 0.8), evenodd=True))


ALIKE = ["disco"] * 6 + ["eye"] * 4 + ["diamond"] * 3 + ["s_biohazard", "s_radio", "s_skull", "s_dollar", "cash", "tape", "record", "speaker"] * 2 + ["gems", "gold", "chrome", "dice", "coin", "bar", "ring", "cd", "boombox", "wheel", "mic", "eight", "card",
                                                                                                "pager", "lock", "tag", "s_crown", "s_volt", "s_fire", "s_poison", "s_star", "s_grill", "s_aim"]

NEWER = ["goblet", "goblet", "watch", "watch", "crown3", "crown3", "sack", "sack", "bottle", "ice"] * 2


def _orbs(doc, rng, W, H):
    """Eyeballs, mirror balls and the like in the room that the word leaves free, behind it."""
    seed = rng.getrandbits(30)
    p = params.get()
    asked = p.ball_kind not in ("auto", "") or p.ball_move not in ("auto", "classic", "") or p.ball_many != "auto" or p.ball_scale != 1.0
    kind = _pick("bl_balls", rng.choice(["none"] * (0 if asked else 7) + ["eye", "disco", "mixed", "mixed", "gems", "gold", "dice", "glass", "bubble", "tint"] + (["hazard", "hazard", "street", "street", "street", "diamond", "tape", "cash", "mixed"] if p.word_set >= 18 else [])) if p.word_set >= 17 and (asked or p.bling_on == "none") else "none")
    if kind == "none" and p.bl_more in orbs.KINDS and p.bl_more != "none":
        kind = p.bl_more
    heart = getattr(doc, "heart", None)
    if p.word_set >= 22 and p.bl_balls == "auto" and (asked or p.bling_on == "none"):      # one kind of thing for the whole design; only now and then all of them mixed
        kind = "none" if not asked and not heart and rng.random() < 0.26 else rng.choice(["street", "mixed", "hazard"]) if rng.random() < 0.12 else rng.choice(ALIKE)
        if p.word_set >= 27 and kind in ALIKE:
            kind = rng.choice(ALIKE + NEWER)
            if japanese.on() and random.Random(f"japan{seed}").random() < 0.5:
                kind = "japan"
            if p.word_set >= 44 and kind not in ("none", "japan"):                           # clear diamonds before all else, and clear dice
                q = random.Random(f"clear{seed}").random()
                kind = "diamond" if q < 0.50 else "dice" if q < 0.64 else "iced" if q < 0.76 else kind
            if p.word_set >= 36 and random.Random(f"heads{seed}").random() < 0.07:
                kind = "head"
        params.note(bl_balls=kind)
    if p.word_set >= 19 and p.bl_balls == "auto" and kind in orbs.CLEAR:      # (soap bubbles and marbles only when somebody asks for them: they are of another world)
        kind = rng.choice(["disco", "disco", "disco", "eye", "gems"])
        params.note(bl_balls=kind)
    heart = getattr(doc, "heart", None)
    if heart and kind == "none":                                              # (the middle of the page waits for one)
        kind = rng.choice(["disco", "disco", "disco", "eye", "gems", "dice", "diamond", "record", "street", "hazard", "speaker"])
        params.note(bl_balls=kind)
    if kind == "auto" or kind not in orbs.KINDS or kind == "none" or not doc.lit:
        return
    U = _join([S for S, _h in doc.lit])
    edge = getattr(doc, "inset", 0.066 * min(W, H)) if getattr(doc, "framed", False) else 0.0
    st = [STONE[q] for q in ("sapphire", "emerald", "ruby", "purple", "canary", "pink")]
    taken = []
    step = 0.012 * min(W, H)
    for q in U:
        for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
            n = max(1, int(math.hypot(bx - ax, by - ay) / SC / step))
            taken += [((ax + (bx - ax) * i / n) / SC, (ay + (by - ay) * i / n) / SC) for i in range(n)]
    d = orbs.plan(seed, W, H, kind, taken, lambda P: _inside(P, U), st, p, edge, heart)
    doc.orbs = d
    if not SOLID.get() and not orbs.clear(d):
        at = [n for n, _q in doc.layers].index("Wall") + 1                    # (a layer of their own, just before the wall: flames go in between)
        doc.layers.insert(at, ("Balls", orbs.shapes(d, None, 0)))
        if orbs.before(d):                                                    # and those that pass before it just now
            doc.layer("Balls before").extend(orbs.shapes(d, None, 1))
    from . import bolts
    B = d["glass"].now(0.0)
    E = {}
    for x, y, q, i in B:
        if d["kinds"][i % 64] == "eye":
            gx, gy = d["glass"].gaze(i, x, y, 0.0)
            E[i] = (x + gx * q, y + gy * q, x + 1.4 * gx * q, y + 1.4 * gy * q)
    doc.told = B, E


def _rain(doc, rng, W, H):
    """Money, coins or stones that fall round it, now and then or when asked for."""
    seed = rng.getrandbits(30)
    new = params.get().word_set >= 17
    has = getattr(doc, "orbs", None)
    kind = _pick("bl_rain", "none" if has and rng.random() < 0.75 else rng.choice(["none"] * 9 + ["bills", "coins", "stones"]) if new and params.get().bling_on == "none" else "none")
    if kind == "none":
        return
    doc.rain = moneyrain.items(seed, kind)
    if SOLID.get():
        return
    doc.layer("Wall").extend(moneyrain.shapes([q for q in doc.rain if q["near"] < 0], None, W, H))
    doc.layer("Rain").extend(moneyrain.shapes([q for q in doc.rain if q["near"] > 0], None, W, H))


def _sparkle(doc, L):
    """The sparkles come last, on top of it all; a video draws its own (glints)."""
    p = params.get()
    g = random.Random(f"shine{getattr(L, 'own', 0)}{len(doc.stars) if p.word_set < 43 else ''}")
    fx = _pick("bl_fx", g.choice(["none", "none", "flares", "flares", "run", "dust", "all"]) if p.word_set >= 27 and p.bling_on == "none" else "none")
    doc.fx = shine.plan(doc, f"{getattr(L, 'own', 0)}", fx, L.mt[5], L.st if L.stone not in ("rainbow", "black") else STONE["diamond"])
    if SOLID.get():
        return
    if getattr(doc, "orbs", None) and orbs.clear(doc.orbs):
        orbs.lens_flat(doc, doc.orbs)
    elif getattr(doc, "orbs", None):
        orbs.look(doc, doc.orbs)
    warm = L.mt[5]
    for x, y, r in doc.stars:
        doc.add("Sparkle", Shape(_flare(x, y, r), fill=warm))
        doc.add("Sparkle", Shape(_flare(x, y, r * 0.78), fill="#FFFFFF"))
        doc.add("Sparkle", Shape(circle(x, y, r * 0.085 / max(1.0, _bd("ray")) ** 0.7), fill="#FFFFFF"))
    if doc.fx:
        for n, S in shine.shapes(doc.fx):
            doc.layer(n).extend(S)


# ---------------------------------------------------------------- what is behind it
def _noise(g, n, m, k):
    from PIL import Image
    q = g.random((max(4, int(n / k)) + 3, max(4, int(m / k)) + 3)).astype(np.float32)
    return np.asarray(Image.fromarray(q).resize((m, n), Image.BICUBIC))


FIRE = ["#0B0202", "#2A0502", "#5C0C03", "#9A1C04", "#D43A06", "#F96A0C", "#FF9C1C", "#FFC93C", "#FFEB84", "#FFFBE0"]
SMOKE = [["#07040F", "#1B0C3A", "#43177A", "#7D2BB8", "#C04BE0", "#F09AF6"], ["#03070F", "#081C40", "#0F3F86", "#1F72CC", "#58ACF5", "#B8E2FF"], ["#0A0303", "#320A10", "#74121E", "#B8222C", "#EE5148", "#FFA88C"], ["#020A07", "#06281C", "#0B5A3C", "#159A62", "#4AD88E", "#B6FFD2"],
         ["#0A0612", "#2B0F4C", "#6A1470", "#C02A6A", "#FF6A4A", "#FFC864"]]


class Field:
    """A page that moves: F(t) are heights, 0 to 1, that get the colours. It closes at t = 1."""

    def __init__(o, cols, still, wob=None, much=0.0, flame=None):
        o.cols, o.still, o.wob, o.much, o.flame, o.n = cols, still, wob, much, flame, 0
        o.soft = 0.0                                                          # blurred by so many places of its grid: soft pages are made on a coarse one, and it must not show
        o.tender = False                                                      # the same only in videos (pictures made before stay as they are)

    def at(o, t=None, secs=10.0):
        F = o._at(t, secs)
        k = o.soft or (1.0 if o.tender and t is not None else 0.0)
        if not k:
            return F
        from .ugkit import gauss
        r = 4
        return gauss(np.pad(np.asarray(F, np.float32), r, mode="edge"), k)[r:-r, r:-r]

    def _at(o, t, secs):
        if t is None or not secs:
            return o.still if o.flame is None else o.flame(0.0)
        if o.flame is not None:
            return o.flame(t * max(1, round(secs / 5.0)))
        k = max(1, round(secs / 6.0))
        return o.still + o.much * (np.sin(TAU * (k * t + o.wob)) - np.sin(TAU * o.wob))

    def paint(o, w, h, t, secs, cv):
        """The page as a picture, w x h."""
        F = np.clip(o.at(t, secs), 0, 0.999).astype(np.float32)[2:-3, 2:-3]
        z = 2 if w > 900 else 1
        F = cv.resize(F, (w // z, h // z), interpolation=cv.INTER_CUBIC)
        if not hasattr(o, "lut"):
            from .core import hex_to_rgb
            C = np.array([hex_to_rgb(c) for c in o.cols], np.float32)
            x = np.linspace(0, len(C) - 1, 256)
            o.lut = np.stack([np.interp(x, np.arange(len(C)), C[:, i]) for i in range(3)], 1).astype(np.uint8)[:, None]
        if getattr(o, "grain", None) is None or o.grain.shape != F.shape:     # a little noise, always the same: dark colours that fade show no steps
            o.grain = np.random.default_rng(5).random(F.shape, np.float32) * 1.6 - 0.8
        g = cv.convertScaleAbs(cv.max(cv.add(cv.multiply(F, 255.0), o.grain), 0.0))
        out = cv.LUT(cv.merge([g] * 3), o.lut)
        return out if z == 1 else cv.resize(out, (w, h), interpolation=cv.INTER_LINEAR)


def _floor(doc, rng, W, H, L):
    """Loose diamonds all over the page, small as sand, with large ones among them; dark towards its edges."""
    doc.background = "#050508"
    m, T, S = min(W, H), Tones(), Tones()
    C = L.st if L.stone != "rainbow" else STONE["diamond"]
    G = ["#0A0B10", mix(C[0], "#000000", 0.45), C[0], C[1], C[2], C[4], "#FFFFFF"]
    dim = lambda x, y: 1.0 if L.edge != "black" else max(0.0, min(1.0, min(x, W - x, y, H - y) / (0.16 * m)))
    s = max(0.0105 * m, math.sqrt(W * H / 15000))
    for j in range(int(H / s) + 1):
        for i in range(int(W / s) + 1):
            x, y = (i + rng.uniform(0.1, 0.9)) * s, (j + rng.uniform(0.1, 0.9)) * s
            r, a, n = s * rng.uniform(0.34, 0.72), rng.uniform(0, TAU), rng.choice([3, 4, 5])
            v = rng.choice([0, 1, 1, 2, 2, 2, 3, 3, 4, 5]) * (0.25 + 0.75 * dim(x, y))
            T.put(G[int(v)], [(x + r * rng.uniform(0.7, 1) * math.cos(a + TAU * q / n), y + r * rng.uniform(0.7, 1) * math.sin(a + TAU * q / n)) for q in range(n)])
    P = []
    for i in range(1500):
        big = 0.036 if i < 60 else 0.022 if i < 400 else 0.013
        r = m * big * rng.uniform(0.6, 1.0)
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if all(math.hypot(x - a, y - b) > r + q for a, b, q in P):
            P.append((x, y, r))
        if len(P) > 190:
            break
    T.lay(doc, "Wall")
    under = Tones()
    for x, y, r in P:
        under.put("#050508", [(x + 0.12 * r + 1.16 * r * math.cos(TAU * i / 16), y + 0.18 * r + 1.16 * r * math.sin(TAU * i / 16)) for i in range(16)])
        k = 0.30 + 0.70 * dim(x, y)
        _stone(rng, S, x, y, r, [mix("#050508", c, k) for c in C], True)
    under.lay(doc, "Wall")
    S.lay(doc, "Wall")
    for x, y, r in sorted(P, key=lambda q: -q[2] * dim(*q[:2]))[:11]:
        doc.add("Wall", Shape(_flare(x - 0.2 * r, y - 0.2 * r, r * rng.uniform(1.6, 2.8)), fill="#FFFFFF"))
    return "#FFFFFF", mix(C[3], "#000000", 0.35)


def _bricks(doc, rng, W, H, L):
    """A brick wall with a lamp on its middle."""
    m, T = min(W, H), Tones()
    c = [L.mist[0], L.mist[1], L.mist[3], L.mist[4]] if L.mist else rng.choice([["#1A0B08", "#5A2216", "#A8482C", "#E08A5C"]] * 3 + [["#0C0E14", "#2A303C", "#5C6676", "#A4AEBE"], ["#0A0E1C", "#1C2A52", "#3A5496", "#86A4E0"]])
    doc.background = mix(c[0], "#000000", 0.45)
    h = 0.062 * m
    w = 2.45 * h
    base = math.hypot(W, H) / 2

    def light(x, y):
        v = 1.12 - 1.05 * math.hypot(x - W / 2, (y - H / 2) * 1.1) / base
        if L.edge == "black":
            v *= max(0.0, min(1.0, min(x, W - x, y, H - y) / (0.16 * m) + 0.05))
        return max(0.03, min(1.0, v))
    for j in range(-1, int(H / h) + 2):
        x = -w * (1.0 if j % 2 else 0.5) - rng.uniform(0, 0.05) * w
        while x < W + w:
            q = w * rng.uniform(0.95, 1.05) * (0.5 if rng.random() < 0.06 else 1)
            y, z = j * h, 0.055 * h
            v = light(x + q / 2, y + h / 2)
            tone = lambda k: _tone(c, max(0.0, min(0.999, v * k)))
            k = rng.uniform(0.62, 0.92)
            a, b, d, e = x + z, y + z, x + q - z, y + h - z
            n = lambda s: rng.uniform(-s, s) * h
            P = [(a + n(.04), b + n(.03)), ((a + d) / 2, b + n(.03)), (d + n(.04), b + n(.03)), (d + n(.04), e + n(.03)), ((a + d) / 2, e + n(.03)), (a + n(.04), e + n(.03))]
            T.put(tone(k), P)
            T.put(tone(k * 1.28), [P[0], P[1], P[2], (P[2][0] - z, P[2][1] + 1.3 * z), (P[1][0], P[1][1] + 1.3 * z), (P[0][0] + z, P[0][1] + 1.3 * z)])
            T.put(tone(k * 0.66), [P[5], P[4], P[3], (P[3][0] - z, P[3][1] - 1.5 * z), (P[4][0], P[4][1] - 1.5 * z), (P[5][0] + z, P[5][1] - 1.5 * z)])
            for _ in range(rng.choice([0, 1, 2, 3])):
                r, X, Y = h * rng.uniform(0.02, 0.07), rng.uniform(a + 2 * z, max(a + 2 * z, d - 2 * z)), rng.uniform(b + 2.5 * z, e - 2.5 * z)
                T.put(tone(k * rng.choice([0.78, 1.14])), [(X + r * rng.uniform(0.7, 1.4) * math.cos(TAU * i / 7), Y + 0.7 * r * math.sin(TAU * i / 7)) for i in range(7)])
            x += q
    T.lay(doc, "Wall")
    return "#FFFFFF", mix(c[2], "#000000", 0.25)


def _city(doc, rng, W, H, L):
    """Towers at night, lit windows, and the glow of the town behind them."""
    m = min(W, H)
    c = L.mist or rng.choice([["#04030C", "#140A34", "#3C1470", "#8A2A9C", "#E8587A", "#FFB45C"], ["#02040C", "#081838", "#12386E", "#2C6CB0", "#6CB4E8", "#D8F2FF"], ["#080204", "#260810", "#5E1220", "#B03020", "#F07A2C", "#FFD27A"]])
    doc.background = c[0]
    sky = _steps([c[0], c[0], c[1], c[2], c[3], c[4], c[5]], 60)
    for i, q in enumerate(sky[1:]):
        r = 1.0 - i / 60
        doc.add("Wall", Shape(polygon([(W / 2 + 1.05 * W * r * math.cos(a), 0.92 * H - 1.10 * H * r * math.sin(a)) for a in (-0.4 + (math.pi + 0.8) * k / 60 for k in range(61))]), fill=q))
    S = Tones()
    for _ in range(140):
        x, y, r = rng.uniform(0, W), rng.uniform(0, 0.45 * H), m * rng.uniform(0.0007, 0.0022)
        S.put("#FFFFFF" if r > 0.0015 * m else c[4], [(x + r * math.cos(TAU * i / 6), y + r * math.sin(TAU * i / 6)) for i in range(6)])
    S.lay(doc, "Wall")
    for row, (tall, wide, dark) in enumerate(((0.62, 0.070, 0.62), (0.50, 0.095, 0.36), (0.36, 0.125, 0.10))):
        B, G, x = Tones(), Tones(), -0.03 * W
        body = mix(c[0], c[2], dark)
        while x < W:
            w = m * wide * rng.uniform(0.7, 1.35)
            h = H * tall * rng.uniform(0.55, 1.0) * (0.72 + 0.4 * abs((x + w / 2) / W * 2 - 1) ** 1.5)
            y = H - h
            B.put(body, [(x, H + 9), (x, y), (x + w, y), (x + w, H + 9)])
            top = rng.random()
            if top < 0.35:                                                    # steps, a mast, or a slanted roof
                B.put(body, [(x + 0.2 * w, y + 2), (x + 0.2 * w, y - 0.03 * H), (x + 0.8 * w, y - 0.03 * H), (x + 0.8 * w, y + 2)])
                B.put(body, [(x + 0.47 * w, y), (x + 0.49 * w, y - 0.10 * H), (x + 0.51 * w, y - 0.10 * H), (x + 0.53 * w, y)])
            elif top < 0.55:
                B.put(body, [(x, y + 2), (x + w, y - 0.045 * H), (x + w, y + 2)])
            n, s = max(3, int(w / (0.0135 * m * (1 + 0.25 * row)))), None
            s = w / (n + 0.6)
            on = rng.uniform(0.25, 0.6)
            for j in range(int(h / (1.5 * s))):
                for i in range(n):
                    if rng.random() < on:
                        a, b = x + (i + 0.5) * s, y + (j + 0.7) * 1.5 * s
                        G.put(rng.choice(["#FFE9A8", "#FFD26A", "#FFF6DA", mix(c[4], "#FFFFFF", 0.4)]) if rng.random() < 0.75 else mix(body, "#FFD26A", 0.4), [(a, b), (a + 0.55 * s, b), (a + 0.55 * s, b + 0.85 * s), (a, b + 0.85 * s)])
            x += w * rng.uniform(0.96, 1.12)
        B.lay(doc, "Wall")
        G.lay(doc, "Wall")
    return "#FFFFFF", c[4]


def _behind(doc, rng, kind, W, H, L):
    """The page: (colours of the light round the letters: inside, outside), or None where there is none."""
    from .trippy import _over, _path
    g = np.random.default_rng(rng.getrandbits(32))
    s = max(W, H) / 190
    nx, ny = int(W / s) + 5, int(H / s) + 5
    back = (W / 2 - (nx - 1) / 2 * s, H / 2 - (ny - 1) / 2 * s, s)
    Y, X = np.mgrid[0:ny, 0:nx].astype(np.float32)
    u, v = (X / (nx - 1) * 2 - 1), (Y / (ny - 1) * 2 - 1)
    asp = W / H
    if kind in ("black", "white"):
        doc.background = L.page or ("#000000" if kind == "black" else "#FFFFFF")
        return None
    if kind in walls.KINDS:
        return walls.lay(doc, rng, kind, W, H, L)
    if kind == "gems":
        return _floor(doc, rng, W, H, L)
    if kind in ("bricks", "city"):
        return (_bricks if kind == "bricks" else _city)(doc, rng, W, H, L)
    big = _noise(g, ny, nx, 34) * 0.5 + _noise(g, ny, nx, 17) * 0.3 + _noise(g, ny, nx, 9) * 0.2
    wob = _noise(g, ny, nx, 40) * 1.6 + big * 0.8
    smooth = params.get().word_set >= 47                                      # (nothing of its coarse grid shows)
    if kind == "fire":
        cols = _steps(FIRE, 26)
        wx = (_noise(g, ny, nx, 30) - 0.5) * 26 + (_noise(g, ny, nx, 13) - 0.5) * 10
        many = 96                                                             # rows after which the lumps come again
        tile = lambda k: (lambda q: (q[:many] * (np.arange(many)[:, None] / many) + q[many:many * 2] * (1 - np.arange(many)[:, None] / many)))(_noise(g, many * 2, nx, k))
        a, b = tile(15), tile(7)
        at = np.clip(X + wx, 0, nx - 1)
        ix = at.astype(int)
        ix1, fx = np.minimum(ix + 1, nx - 1), at - ix
        still = [not smooth]

        def row(N, y):                                                        # tongues: lumps that are drawn out upwards and swayed
            y0 = np.floor(y)
            f = y - y0
            y0 = y0.astype(int)
            if still[0]:
                return N[y0 % many, ix] * (1 - f) + N[(y0 + 1) % many, ix] * f
            g_ = lambda j: N[j, ix] * (1 - fx) + N[j, ix1] * fx               # (between two columns: or its edges get teeth)
            return g_(y0 % many) * (1 - f) + g_((y0 + 1) % many) * f

        def flame(t):
            still[0] = not smooth and t == 0.0
            n = row(a, Y * 0.55 + many * t) * 0.62 + row(b, Y * 0.55 + 2 * many * t) * 0.38
            return (0.80 * n - 0.135 + 0.44 * (v * 0.5 + 0.5) ** 0.9 + 0.14 * (np.abs(u) - 0.4) - 0.10) / 0.95
        field = Field(cols, None, flame=flame)
        glow = ("#FFF6C0", "#F2620C")
    elif kind == "burst":
        c = L.mist or SMOKE[rng.choice([0, 2, 4])]
        cols = _steps([c[1], c[2], c[3], "#F2620C", "#FFB01C", "#FFE45C", "#FFFBE0"], 26)
        r = np.hypot(u * min(1.3, asp) * 0.8, v)
        a = np.arctan2(v, u * asp)
        ray = np.cos(a * rng.choice([11, 13, 17]) + 3 * big) * 0.10 + np.cos(a * 29 + 2) * 0.05
        field = Field(cols, 1.08 - 0.72 * r + 0.55 * (big - 0.5) + ray * np.clip(r, 0, 1), wob - 1.2 * r, 0.075)
        glow = ("#FFFFFF", "#FFD23C")
    elif kind == "smoke":                                                     # lumps pushed about by other lumps: it curls
        c = rng.choice(SMOKE)
        c = L.mist or c
        cols = _steps(c, 30)
        px, py = (_noise(g, ny, nx, 26) - 0.5) * 60, (_noise(g, ny, nx, 26) - 0.5) * 60
        px, py = px + (_noise(g, ny, nx, 11) - 0.5) * 18, py + (_noise(g, ny, nx, 11) - 0.5) * 18
        N = _noise(g, ny + 80, nx + 80, 30) * 0.6 + _noise(g, ny + 80, nx + 80, 13) * 0.4
        sy, sx = np.clip(Y + 40 + py, 0, ny + 78), np.clip(X + 40 + px, 0, nx + 78)
        iy, ix = sy.astype(int), sx.astype(int)
        q = N[np.clip(Y + 40 + py, 0, ny + 79).astype(int), np.clip(X + 40 + px, 0, nx + 79).astype(int)]
        if smooth:
            fy, fx = sy - iy, sx - ix
            q = (N[iy, ix] * (1 - fx) + N[iy, ix + 1] * fx) * (1 - fy) + (N[iy + 1, ix] * (1 - fx) + N[iy + 1, ix + 1] * fx) * fy
        q = (q + np.roll(q, 1, 0) + np.roll(q, 1, 1) + np.roll(q, -1, 0) + np.roll(q, -1, 1)) / 5
        field = Field(cols, 0.12 + 0.95 * np.clip(q - 0.22, 0, 1) + 0.10 * (1 - np.hypot(u, v)), wob, 0.09)
        glow = ("#FFFFFF", c[4])
    elif kind in ("sunset", "storm"):                                         # clouds drawn out sideways, and it ends in black towards the edges of the page
        from PIL import Image
        long = lambda k, q: np.asarray(Image.fromarray(_noise(g, ny, max(6, int(nx / q)), k)).resize((nx, ny), Image.BICUBIC))
        edge = np.minimum(np.minimum(X, nx - 1 - X), np.minimum(Y, ny - 1 - Y)) / (0.060 * min(nx, ny)) - 0.30
        edge = np.clip(edge + 0.35 * (big - 0.5), 0, 1)
        edge = edge * edge * (3 - 2 * edge) if L.edge == "black" else np.ones_like(edge)
        if kind == "sunset":
            c = L.mist or rng.choice([["#0A0204", "#3A0A08", "#8E1E0A", "#DE4A0C", "#FF8A1E", "#FFC84A", "#FFF2B8"], ["#0A0204", "#3A0A08", "#8E1E0A", "#DE4A0C", "#FF8A1E", "#FFC84A", "#FFF2B8"], ["#07020C", "#2C0A3A", "#7A1658", "#D8385A", "#FF7A4A", "#FFBE5C", "#FFF0C0"]])
            sun = np.hypot(u * min(1.4, asp) * 0.72, (v - 0.05) * 0.95)
            q = 1.02 - 0.62 * sun ** 0.85 - 0.95 * np.clip(long(9, 4.5) * 0.7 + long(5, 6) * 0.3 - 0.52, 0, 1) * (0.35 + sun) + 0.20 * (big - 0.5)
            glow = ("#FFFFFF", "#FFD27A")
        else:
            c = L.mist or rng.choice([["#030204", "#22060A", "#5E0C12", "#A81A1A", "#E8402A", "#FF9A6A", "#FFE6D0"], ["#020308", "#0A1430", "#1A3470", "#3C6AC0", "#86B4F0", "#CFE4FF", "#FFFFFF"], ["#040208", "#1C0A36", "#4A1A7E", "#8238C8", "#BE7CF4", "#E8CCFF", "#FFFFFF"]])
            n_ = lambda k: 1 - np.abs(_noise(g, ny, nx, k) * 2 - 1)             # heaps of cloud, lit from above and from the middle
            N = 0.44 * n_(30) + 0.27 * n_(15) + 0.17 * n_(8) + 0.12 * _noise(g, ny, nx, 5)
            N = (N + np.roll(N, 1, 0) + np.roll(N, 1, 1) + np.roll(N, -1, 0) + np.roll(N, -1, 1)) / 5
            lit = N - (np.roll(N, 3, 0) + np.roll(N, 5, 0) + np.roll(N, 8, 0)) / 3
            far = np.hypot(u * min(1.4, asp) * 0.6, v - 0.1)
            q = 0.10 + 1.05 * np.clip(N - 0.42, 0, 1) + 1.9 * np.clip(lit, -0.12, 0.30) + 0.34 * (1 - far)
            glow = ("#FFFFFF", c[4])
        cols = _steps(["#000000", *c], 40)
        field = Field(cols, np.clip(q, 0, 0.99) * edge, wob, 0.06 * edge)
    elif kind == "foil":                                                      # folds and creases, each with a bright and a dark side
        M = METAL["gold"] if L.metal == "own" or not L.mist else [mix(L.mist[0], "#000000", 0.2), *L.mist]
        cols = _steps([mix(M[0], "#000000", 0.2), M[1], M[2], M[3], M[4], M[5], "#FFFFFF"], 34)

        def flats(many, steep):                                               # flat faces that meet in sharp creases, each leaning another way
            p, a = g.random((many, 2)) * (nx, ny), g.random(many) * TAU
            wx, wy = X + (_noise(g, ny, nx, 12) - 0.5) * 7, Y + (_noise(g, ny, nx, 12) - 0.5) * 7
            d = (wx[..., None] - p[:, 0]) ** 2 + (wy[..., None] - p[:, 1]) ** 2
            i = d.argmin(-1)
            return 0.5 + steep * ((X - p[i, 0]) * np.cos(a[i]) + (Y - p[i, 1]) * np.sin(a[i])) / math.sqrt(nx * ny / many) + (g.random(many)[i] - 0.5) * 0.55
        many = max(20, int(46 * nx * ny / 24000))
        q = 0.50 * flats(many, 0.62) + 0.34 * flats(many * 3, 0.55) + 0.16 * flats(many * 9, 0.5)
        q = np.clip((q - 0.5) * 1.75 + 0.50, 0, 1) + 0.12 * (0.5 - np.hypot(u, v) * 0.7)
        edge = 1.0 if L.edge != "black" else np.clip(np.minimum(np.minimum(X, nx - 1 - X), np.minimum(Y, ny - 1 - Y)) / (0.05 * min(nx, ny)) - 0.3, 0, 1)
        field = Field(cols, np.clip(q, 0, 0.99) * edge, wob, 0.05 * edge)
        glow = ("#FFFFFF", "#7A4508")
    elif kind == "rays":
        c = L.mist or rng.choice(SMOKE)
        cols = _steps(["#000000", c[0], c[1], c[2], c[3], c[4], "#FFFFFF"], 40)
        a, r = np.arctan2(v, u * asp), np.hypot(u * asp, v)
        q = sum(k * np.clip(np.cos(a * n + p), 0, 1) ** e for n, p, k, e in ((9, rng.uniform(0, 6), 0.34, 2.0), (17, rng.uniform(0, 6), 0.24, 3.0), (31, rng.uniform(0, 6), 0.16, 4.0), (5, rng.uniform(0, 6), 0.22, 1.5)))
        q = (0.16 + q) * np.clip(1.25 - 0.62 * r / max(1.0, asp * 0.8), 0.10, 1.2) + 0.55 * np.exp(-(r / 0.55) ** 2) + 0.05 * (big - 0.5)
        field = Field(cols, np.clip(q, 0, 0.99), wob + 3.0 * np.cos(a * 4), 0.075)
        glow = ("#FFFFFF", c[4])
    elif kind == "gold":
        cols = _steps(["#050301", "#1D1204", "#4A2E08", "#8A5A10"], 60)
        field = Field(cols, 0.95 - 0.95 * np.hypot(u * 0.75, v) + 0.35 * (big - 0.5), wob, 0.07)
        glow = None
    else:
        c = rng.choice(SMOKE)
        c = L.mist or c
        cols = _steps([mix(c[0], "#000000", 0.5), c[0], c[1], c[2]], 64)
        field = Field(cols, 0.98 - 0.92 * np.hypot(u * 0.75, v), wob * 0 + 0.1, 0.07)
        glow = None
    if kind not in ("foil", "rays"):                                         # (those have edges)
        field.soft, field.tender = (1.15 if kind == "storm" else 0.95) if smooth else 0.0, True
    if kind in ("smoke", "storm", "foil", "rays") and params.get().word_set >= walls.SINCE and random.Random(f"veil{getattr(L, 'own', 0)}").random() < 0.72:
        return walls.veil(doc, field, back, cols)
    cols = field.cols = _soft(cols, 3.0, 130)
    F = np.clip(field.at(), 0, 0.999) * len(cols)
    doc.background = cols[0]
    wall = doc.layer("Wall")
    for k in range(1, len(cols)):
        p = _path(_over(F, k), back)
        if p is not None:
            doc.add("Wall", Shape(p, evenodd=True, fill=cols[k]))
    field.n = len(wall)
    doc.field = field
    if kind in ("gold", "fire"):                                              # dust, or sparks that fly up
        T, C = Tones(), METAL["gold"][3:] if kind == "gold" else ["#FF9C1C", "#FFD23C", "#FFF3B0"]
        for _ in range(420 if kind == "gold" else 130):
            x, y = rng.uniform(0, W), (rng.gauss(0.5, 0.24) if kind == "gold" else rng.uniform(0, 0.8)) * H
            r = min(W, H) * rng.choice([1, 1, 1, 2, 3]) * rng.uniform(0.0008, 0.0022)
            T.put(rng.choice(C), [(x + r * math.cos(TAU * i / 7) * (1 if kind == "gold" else 0.7), y + r * math.sin(TAU * i / 7) * (1 if kind == "gold" else 1.6)) for i in range(7)])
        T.lay(doc, "Wall")
    return glow


# ---------------------------------------------------------------- the light in videos
@__import__("functools").lru_cache(maxsize=64)
def _star(r):
    """A sparkle as light, 2 r + 1 across: 0 to 1."""
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32) / r
    d = np.hypot(x, y)
    ray = lambda a, b: np.exp(-np.abs(b) * 34 / (0.25 + 1 - np.minimum(1, np.abs(a)))) * np.clip(1 - np.abs(a), 0, 1) ** 1.6
    q = (x + y) * 0.7071 * 2.3, (x - y) * 0.7071 * 2.3
    return np.clip(ray(x, y) + ray(y, x) + 0.6 * (ray(*q) + ray(q[1], q[0])) + np.exp(-(d / 0.10) ** 2) + 0.22 * np.exp(-(d / 0.34) ** 2) * np.clip(1 - d, 0, 1), 0, 1)[..., None]


def glow_at(img, P, colour):
    """Sparks of light on a frame: [(x, y, radius, how bright)]."""
    H, W = img.shape[:2]
    C = np.array(colour, np.float32)
    for x, y, r, c in P:
        k = max(2, int(r))
        x, y = int(round(x)), int(round(y))
        x0, y0, x1, y1 = max(0, x - k), max(0, y - k), min(W, x + k + 1), min(H, y + k + 1)
        if c < 0.03 or x0 >= x1 or y0 >= y1:
            continue
        s = _star(k)[y0 - y + k:y1 - y + k, x0 - x + k:x1 - x + k] * c
        v = img[y0:y1, x0:x1]
        v[:] = (v + (np.maximum(C, v) - v) * s).astype(np.uint8)


class Lights:
    """The stones that flash in a video, and the sparkles on the rims."""

    def __init__(o, doc, scale):
        g = random.Random(f"{len(doc.gems)}{doc.width}{doc.stars[:1]}")
        G = g.sample(doc.gems, min(len(doc.gems), 260))
        o.P = [(x * scale, y * scale, h * scale * g.uniform(0.07, 0.17), 30, g.uniform(0, TAU), g.uniform(24, 46) * g.choice([-1, 1]), g.uniform(20, 44), g.choice([1, 1, 2])) for x, y, _r, h in G]
        o.P += [(x * scale, y * scale, r * scale * 1.15, 3, g.uniform(0, TAU), g.uniform(8, 15) * g.choice([-1, 1]), g.uniform(8, 15), 1) for x, y, r in doc.stars]
        o.fx, o.k = getattr(doc, "fx", None), scale

    def on(o, img, turn=None, tt=0.0, secs=10.0, at=None, round_=None, much=1.0, band=None, w=1):
        """Lay them on a frame. turn: (yaw, pitch) of letters that turn: the light depends on nothing else, as with real stones."""
        H, W = img.shape[:2]
        for x, y, r, sharp, p, a, b, n in o.P:
            q = p + (a * turn[0] + b * turn[1] if turn else TAU * n * max(1, round(secs / (2.4 if sharp > 9 else 4.0))) * tt)
            if round_ is not None:                                            # (whole numbers: after a full turn all is as it was)
                q = p + max(2, round(abs(a) / 3)) * round_
            c = math.cos(q)
            c = max(0.0, c) ** sharp
            if c <= 0 and band is None:
                continue
            if band is not None:                                              # the light that sweeps past wakes them all
                c = max(c, math.exp(-(((x + 0.5 * (y - H / 2)) / w - band) / 0.045) ** 2))
            if c < 0.06:
                continue
            if at is not None:
                x, y = at(x, y)
            k = max(3, int(r * (0.55 + 0.45 * c)))
            x, y = int(round(x)), int(round(y))
            x0, y0, x1, y1 = max(0, x - k), max(0, y - k), min(W, x + k + 1), min(H, y + k + 1)
            if x0 >= x1 or y0 >= y1:
                continue
            s = _star(k)[y0 - y + k:y1 - y + k, x0 - x + k:x1 - x + k] * min(1.0, 1.25 * c) * much
            v = img[y0:y1, x0:x1]
            v[:] = (v + (255 - v.astype(np.float32)) * s).astype(np.uint8)
        if o.fx:
            shine.draw(img, o.fx, o.k, tt, secs, at, much)
        return img


def lights(doc, scale):
    """The lights of a design for a video, or None; its drawn sparkles are left out then."""
    if not getattr(doc, "stars", None) or any("effect" in n for n, _L in doc.layers):
        return None
    doc.layers[:] = [q for q in doc.layers if q[0] != "Sparkle"]
    return Lights(doc, scale)


# ---------------------------------------------------------------- the styles
def _look(rng, face, metal, font, bend, lean, back, stone=("diamond",)):
    """Everything that can be chosen; what isn't, comes by chance."""
    L = Look()
    c = [rng.choice(q) for q in (face, metal, font, bend, lean, back, stone)]
    L.face, L.metal, L.font, L.bend, lean, L.back, L.stone = (_pick("bl_" + k, q) for k, q in zip(("face", "metal", "font", "bend", "lean", "back", "stone"), c))
    p = params.get()
    if L.face not in FACES or L.face in ("princess", "clusters", "iced", "chrome", "steel", "leaf", "halves", "jewels", "rows") and p.word_set < 34:
        L.face = "diamonds"
    if p.word_set >= 34 and p.bl_face == "auto" and L.face in ("diamonds", "baguette"):      # (more ways to set them, by chance)
        L.face = random.Random(f"set{L.metal}{L.font}{rng.getstate()[1][5]}").choice({"diamonds": ["iced"] * 6 + ["diamonds"] * 3 + ["clusters"] * 2 + ["princess"], "baguette": ["baguette"] * 3 + ["princess"]}[L.face])
    if p.background in ("white", "light", "dark") and p.bl_back == "auto":
        L.back = {"white": "white", "light": "white", "dark": "black"}[p.background]
    own = picks.one("logo"), picks.one("liquid")                              # colours picked by hand
    L.st = _shades(own[0], True) if own[0] else STONE.get(L.stone, STONE["diamond"])
    L.mt = _shades(own[1], False) if own[1] else REAL.get(L.metal, METAL[L.metal]) if p.word_set >= 34 else METAL[L.metal]
    L.stone = "own" if own[0] else L.stone
    L.metal = "own" if own[1] else L.metal
    L.page = picks.one("page") or (p.bg_color if p.background == "custom" else None)
    if L.page and p.bl_back == "auto":
        L.back = "black"
    if p.word_set >= walls.SINCE and p.bl_back == "auto" and p.background not in ("white", "light", "dark") and not L.page:
        L.own = rng.getrandbits(20)
        L.back = walls.more(L, L.metal, L.back)
        if japanese.on() and random.Random(f"japan{L.own}{L.font}").random() < 0.45:
            L.back = random.Random(f"page{L.own}{L.font}").choice(list(japanart.WALLS))
        params.note(bl_back=L.back)
    C = sorted(picks.get("back"), key=luminance)
    L.mist = [mix(C[0], "#000000", 0.9), mix(C[0], "#000000", 0.6), *([mix(C[0], "#000000", 0.25), C[0], mix(C[0], "#FFFFFF", 0.3)] if len(C) == 1 else C if len(C) > 2 else [C[0], mix(C[0], C[1], 0.5), C[1]]), mix(C[-1], "#FFFFFF", 0.6)] if C else None
    if C and p.bl_back == "auto" and L.back in ("black", "white", "gold", "fire"):
        L.back = "smoke"
    L.lt = {"arvo": 0.030, "abril": 0.016, "bebas": 0.020, "montserrat_bold": 0.022, "blackletter": 0.012, "lobster": 0.016, "shrikhand": 0.0}.get(L.font, 0.0) + 0.034 * (dial("weight") - 1)
    L.lt = max(-0.03, min(0.075, L.lt))
    L.own = rng.getrandbits(20) if p.word_set >= 26 else 0
    L.arch, L.gem, L.spark = dial("wings"), 0.55 + 0.45 * dial("spikes"), min(4.0, dial("wild"))
    deep = 0.16 * (0.15 + 0.85 * min(4.0, dial("drips")))
    L.lean = {"down": (0, deep * 1.15, 0.0), "left": (-deep * 0.8, deep, 0.0), "right": (deep * 0.8, deep, 0.0), "deep": (0, deep * 0.9, 0.10 * min(3.0, dial("drips")))}[lean]
    L.depth = deep
    L.view = {"down": (0.0, 0.26), "left": (0.24, 0.20), "right": (-0.24, 0.20), "deep": (0.0, 0.30)}[lean]      # from where a solid word is seen: as its block lies in a picture
    L.rim, L.side, L.line = 0.048, L.mt, L.mt[0]
    if p.word_set >= 34:
        g = random.Random(f"side{L.font}{L.metal}{L.stone}{L.face}{L.back}{getattr(L, 'own', 0)}")
        if p.bl_face == "auto" and L.face in ("polished", "liquid") and L.metal in ("gold", "rose") and g.random() < 0.6:
            L.face = "leaf"
        if p.bl_face == "auto" and L.face in ("horizon", "brushed") and g.random() < 0.6:
            L.face = {"horizon": "chrome", "brushed": "steel"}[L.face]
        side = g.choice(["glass"] * (4 if L.metal in ("silver", "black", "blue") else 1) + ["metal"] * 3)
        if p.word_set >= 41:
            if g.random() < 0.20:
                side = {"gold": "amber", "rose": "purple"}.get(L.metal, g.choice(["amber", "purple", "silver"]))
            if p.bl_face == "auto" and L.face in ("diamonds", "iced", "baguette", "studs", "clusters", "fine") and g.random() < 0.24 and getattr(L, "metal", "") != "black":
                L.face = g.choice(["jewels", "jewels", "rows"])
                params.note(bl_face=L.face)
        side = _pick("bl_side", side)
        L.side = GLASS if side == "glass" else jewels.RUN.get(side, L.mt)
    neonpop.dress(L, rng)
    L.edge = _pick("bl_edge", rng.choice(["black", "full", "full", "frame", "carved"] if p.word_set >= 20 else ["black", "full", "full", "frame"]) if p.word_set >= 19 else "black")
    L.edge = L.edge if L.edge in ("full", "frame", "carved") else "black"
    return L


def _begin(W, H, layer="Logo"):
    doc = Doc(W, H, "#000000")
    BIGGER.set(min(W, H))
    doc.layer("Wall")
    if SOLID.get():
        doc.layer("Glow")                                                     # (under the letters, whenever it is drawn)
    doc.layer(layer)
    doc.gems, doc.stars, doc.lit, doc.fronts = [], [], [], []
    if SOLID.get():
        doc.solid = {}
    return doc


def _own(rng):
    """The user's own logo as one letter, or None."""
    p = params.get()
    return ownlogo.rings(p.logo) if p.logo else None


def _stack(rng, text, L, box, said=None):
    """A few words in lines in a box: [(letters, how high)]."""
    x0, y0, x1, y1 = box
    own = _own(rng)
    if own:
        P = pc.SimplifyPolygons(own, pc.PFT_EVENODD)
        a, b, c, d = bounds(P)
        f = min((x1 - x0) * SC / (c - a), (y1 - y0) * SC / (d - b))
        P = [[(int(((x0 + x1) / 2) * SC + (x - (a + c) / 2) * f), int(((y0 + y1) / 2) * SC + (y - (b + d) / 2) * f)) for x, y in r] for r in P]
        return [([P], (d - b) * f / SC * 0.62)]
    lines = said or _wrap(text, (x1 - x0) / (y1 - y0))
    n = len(lines)
    jp = japanese.has(lines[0])
    if jp and (n == 1 or not japanese.has(lines[-1])) and japanese.down(lines[0], box, L):
        return _column(lines[0], lines[1:], L, box)
    lens = [max(1.0 if jp else 2.6, (japanese.size(q) if jp else len(q)) * 0.72) for q in lines]
    want = [1 / q for q in lens]                                              # a short line stands taller
    top = max(want)
    want = [max(q, 0.42 * top) for q in want]
    if not jp and n > 1 and japanese.has(lines[-1]) and not japanese.has(lines[-2]):      # (and so does Japanese under English)
        want[-1] = 0.36 * max(want[:-1])
    if jp:                                                                    # (the English under it stays small)
        want = [q if japanese.has(s) else 0.24 * max(w_ for w_, z in zip(want, lines) if japanese.has(z)) for q, s in zip(want, lines)]
    gap = 0.075 * (y1 - y0) if n > 1 else 0
    Hs = (y1 - y0) - gap * (n - 1)
    out, y = [], y0
    for i, (q, w) in enumerate(zip(lines, want)):
        h = Hs * w / sum(want)
        how = L.bend if n == 1 else {"arc": "arc", "smile": "smile", "cradle": "straight" if i < n - 1 else "cradle", "wave": "wave", "rise": "rise", "straight": "straight", "bridge": "bridge" if i == 0 else "straight",
                                     "bulge": "bulge", "pinch": "pinch"}[L.bend]
        out.append(_set(q, L.font, (x0, y, x1, y + h), how, L.arch * (1.0 if n == 1 else 0.62), L.lt))
        y += h + gap
    if n > 1:                                                                 # drawn together where the bends leave air between them
        for i in range(1, n):
            up = [q for G in out[:i] for g in G[0] for q in g]
            now = [q for g in out[i][0] for q in g]
            if not up or not now:
                continue
            d = 0.0
            step = 0.01 * (y1 - y0)
            pad = off(up, 0.085 * (y1 - y0) + 0.10 * out[i - 1][1])
            while d < 0.5 * (y1 - y0) and not _clip(pad, move(now, 0, -(d + step)), AND):
                d += step
            out[i] = ([move(g, 0, -d) for g in out[i][0]], out[i][1])
        all_ = [q for G in out for g in G[0] for q in g]
        a, b, c, e = [q / SC for q in bounds(all_)]
        f = min((x1 - x0) / (c - a), (y1 - y0) / (e - b))
        mx, my = (a + c) / 2, (b + e) / 2
        T = lambda g: [[(int(((x0 + x1) / 2 + (x / SC - mx) * f) * SC), int(((y0 + y1) / 2 + (y / SC - my) * f) * SC)) for x, y in r] for r in g]
        out = [([T(g) for g in G[0]], G[1] * f) for G in out]
    return out


def _column(text, small, L, box):
    """Japanese down the page, as it is written by hand: in columns, the first one at the right. small: a line of English under it."""
    x0, y0, x1, y1 = box
    grow = 0.10 * (y1 - y0) * (not small)                                     # (a column needs its height)
    y0, y1 = y0 - grow, y1 + grow
    foot = 0.15 * (y1 - y0) if small else 0.0
    text = text.replace(" ", "")
    n = len(text)
    cols = 1 if n <= 5 else 2 if n <= 10 else 3
    rows = math.ceil(n / cols)
    a = min((y1 - y0 - foot) / rows, (x1 - x0) / cols / 1.06)
    key, out = japanese.face(L.font), []
    f = fonts.font(key)
    left, top = (x0 + x1) / 2 + a * 1.06 * (cols / 2 - 0.5), y0 + (y1 - y0 - foot - a * rows) / 2
    for i, c in enumerate(text):
        G, _w = _glyphs(c, key, L.lt)
        if not G:
            continue
        P = [r for g in G for r in g]
        S = fonts.text(key, c, 0, 0, 1000, None, "#000000", True)[0][0].path.bbox()
        k, adv = a * 0.96 * 0.88 / 1000, f.ADV.get(c, 1000) / 0.88             # from its drawing, 1000 to the height of a letter, to its square
        cx, cy = left - a * 1.06 * (i // rows), top + a * (i % rows + 0.5)
        ox, oy = (S[0] + S[2]) / 2, (S[1] + S[3]) / 2
        lo_x, lo_y = min(x for r in P for x, _ in r), min(y for r in P for _, y in r)
        hi_x, hi_y = max(x for r in P for x, _ in r), max(y for r in P for _, y in r)
        turn = c in "ー〜～"                                                   # these stand upright
        dx, dy = (0.12, -0.12) if c in "ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮ、。" else (0.0, 0.0)
        R = []
        for r in P:
            q = [((x - (lo_x + hi_x) / 2) * 1000, (y - (lo_y + hi_y) / 2) * 1000) for x, y in r]
            q = [(-v, u) for u, v in q] if turn else q
            R.append([(int((cx + dx * a + u * k) * SC), int((cy + dy * a + v * k) * SC)) for u, v in q])
        out.append(pc.SimplifyPolygons(R, pc.PFT_NONZERO))
    done = [(out, a * 0.92 * japanese.fine(text))]
    if small:
        done.append(_set(small[0], L.font, (x0, y1 - foot * 0.78, x1, y1), "straight", 1.0, L.lt))
    return done


def _box(W, H, fx, fy, cy=0.5):
    k = size()
    if params.get().bl_syrup == "cup":                                        # room for the cup above it
        fy, cy = fy * 0.80, cy + 0.10
    w, h = min(W * 0.97, W * fx * k), min(H * 0.95, H * fy * k)
    return W / 2 - w / 2, H * cy - h / 2, W / 2 + w / 2, H * cy + h / 2


def _reach(doc, W, H):
    """Tell fire and lightning where the letters are."""
    from . import bolts
    shapes = [s for s, _h in doc.lit]
    doc.body = [list(s) for s in shapes]

    def cover(w, h):                                                          # where the letters are, for fire and lightning
        from PIL import Image, ImageDraw
        got = np.zeros((h, w), bool)
        for P in shapes:
            one = np.zeros((h, w), bool)
            for r in P:
                im = Image.new("1", (w, h))
                ImageDraw.Draw(im).polygon([(x / SC * w / W, y / SC * h / H) for x, y in r], fill=1)
                one ^= np.asarray(im)
            got |= one
        return got.astype(np.float32)
    front = next((n for n, q in doc.layers if n not in ("Wall", "Glow") and q), None)
    balls = (getattr(doc, "told", None) or (None, None))[0]
    if balls and getattr(doc, "orbs", None):                                  # they fly on in a video: where they are at that moment
        here, glass = balls, doc.orbs["glass"]
        mine = {q[3] for q in here}
        balls = lambda: [q for q in glass.now(bolts.NOW[0]) if q[3] in mine] if bolts.NOW[0] else here
    bolts.tell(W, H, balls, cover, (getattr(doc, "told", None) or (None, None))[1], front=front)


def _more(L, stone, metal):
    return {"liquid": f"Liquid {metal}", "horizon": f"Two Tone {metal if L.stone in ('diamond', 'rainbow', 'black') else stone} Chrome", "brushed": f"Brushed {metal}", "studs": f"{stone} Studded {metal}", "lava": f"Molten Black and {metal}", "bulbs": f"Marquee Bulb and {metal}", "iced": f"Iced Out {stone} Pave and {metal}", "princess": f"Square Cut {stone} and {metal}", "clusters": f"{stone} Cluster and {metal}",
            "chrome": f"Black Chrome and {metal}", "steel": f"Brushed {metal}", "leaf": f"Speckled {metal}", "jewels": f"Jeweled {metal}", "rows": f"Rows of {stone} on {metal}", "halves": f"{stone} and Brushed {metal}", **blingpaint.told(stone, metal), **{**iris.told(stone, metal), **neonpop.told(stone, metal)}, "plate": f"Solid {metal}"}


def _syrup(doc, style, W, H):
    """Syrup that runs over the letters, out of a cup or not."""
    p = params.get()
    if style != "bling_pour" and p.bl_syrup in ("auto", "none", "") or not doc.fronts:
        return []
    q = doc.fronts[0][0][0]
    own = random.Random(f"{q[:3]}{len(doc.fronts)}").getrandbits(30)
    d = drank.plan(own, doc.fronts, p, "cup", random.Random(own).choice(["purple"] * 7 + ["pink"]))
    if not d:
        return []
    doc.syrup = d
    if not SOLID.get():
        L = drank.shapes(d, W, H, doc)
        n = [i for i, q in enumerate(doc.layers) if q[0] == "Rain"]
        doc.layers.insert(n[0] if n else len(doc.layers), ("Syrup", L))
    return ["syrup", "drip", "dripping", "liquid", d["colour"]] + (["foam cup", "pour"] if d["cup"] else [])


def _tell(style, L, word, kind, W, H, doc, extra=()):
    _reach(doc, W, H)
    late = params.get().word_set >= 41                                        # (the syrup was not thinned before)
    if not late:
        thin.drawing(doc)
    extra = [*extra, *_syrup(doc, style, W, H)]
    if late:
        thin.drawing(doc)
    nice = word.title()
    if japanese.has(word):                                                    # (titles for the stock sites are English)
        extra = [*extra, "japanese", "kanji", "japan"]
        nice = japanese.english(word)
        word = nice.upper()
    stone = {"diamond": "Diamond", "canary": "Yellow Diamond", "ruby": "Ruby Red", "emerald": "Emerald Green", "sapphire": "Sapphire Blue", "pink": "Pink Diamond", "purple": "Amethyst Purple", "black": "Black Diamond", "rainbow": "Rainbow Gemstone", "own": "Colored Gemstone"}[L.stone]
    metal = {"gold": "Gold", "silver": "Silver", "rose": "Rose Gold", "black": "Black Steel", "blue": "Blue Steel", "holo": "Holographic", "neon": "Neon Rainbow", "own": "Colored Metal"}[L.metal]
    what = {"diamonds": f"{stone} and {metal}", "baguette": f"Baguette {stone} and {metal}", "glitter": f"{stone} Glitter and {metal}", "fine": f"Sparkling {stone} Glitter and {metal}", "polished": f"Polished {metal}", "candy": f"Candy Paint and {metal}", "flames": f"Hot Rod Flames and {metal}", "leopard": f"Leopard Print and {metal}", **_more(L, stone, metal)}[L.face]
    on = {"black": "on a Plain Background" if L.page else "on Black", "white": "on a Plain Background" if L.page else "on White", "fire": "Over Fire", "burst": "Over an Explosion", "smoke": "Over Colored Smoke", "gold": "Over Gold Dust", "night": "in the Dark", "sunset": "Over a Burning Sunset", "storm": "Under a Stormy Sky", "gems": "on a Floor of Diamonds", "bricks": "on a Brick Wall", "foil": "on Gold Foil", "city": "Over a City at Night", "rays": "in Beams of Light", **walls.ON}[L.back]
    title = f"{nice} Bling Lettering, {what} {kind}, 3D Hip Hop Typography {on}, Nineties Rap Mixtape Style"
    return doc, _out(style, f"{nice} {what} Lettering", title, [f"{nice} Bling Text", f"{metal} {stone} Lettering", "Hip Hop Typography"], f"{nice} in heavy {what.lower()} letters that sparkle.",
                     TAGS + [metal.lower(), stone.lower(), "3d", *extra, *[w.lower() for w in word.split() if len(w) > 2]], [L.mt[3], L.mt[5], L.st[3]], doc.background)


def _sign(rng, roll):
    """Which sign or emblem comes along: what was picked, or what is rolled."""
    p = params.get()
    if p.word_set < 18:
        return "none"
    k = _pick("bl_sign", rng.choice(roll))
    k = rng.choice(emblems.HAZARD) if k == "auto" else k
    return k if k in emblems.KINDS and not _own(rng) else "none"


def _emblem(doc, rng, L, kind, x, y, r, W, H, faces=()):
    """A sign of metal and stones."""
    import copy
    M = copy.copy(L)
    if faces and params.get().bl_face == "auto":
        M.face = rng.choice(faces)
    M.halo = 0.55 * getattr(L, "halo", 1.0)
    M.rim, M.spark, M.gem = min(L.rim, 0.036), L.spark * 0.8, L.gem * (0.62 if M.face in ("diamonds", "baguette") else 0.8)
    _word(doc, rng, emblems.letter(kind, x, y, r), M, 1.25 * r, W, H)
    return M


ALONE = ["none"] * 24 + list(emblems.HAZARD[::2]) + ["crown", "dollar"]


def _above(doc, rng, L, W, H, box, roll=ALONE):
    """Sometimes a sign stands over the word: draws it, and tells what is left of the box."""
    k = _sign(rng, roll)
    if k == "none":
        return box, k
    x0, y0, x1, y1 = box
    a, b = max(0.055 * H, y0 - 0.08 * H), min(0.95 * H, y1 + 0.06 * H)
    r = min(0.235 * (b - a), 0.30 * (x1 - x0))
    _emblem(doc, rng, L, k, W / 2, a + r, r, W, H, () if L.face in ("diamonds", "studs", "liquid") else ("diamonds", "studs"))
    return (x0, a + 2.25 * r, x1, b), k


def _simple(style, kind, L, rng, W, H, box, extra=()):
    lines, typed = _lines(rng, 2)
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    word = "Custom Logo" if _own(rng) else " ".join(lines)
    box, sign = _above(doc, rng, L, W, H, box)
    if sign != "none":
        kind, extra = f"Letters With {emblems.NAMES[sign]}", [*extra, *emblems.NAMES[sign].lower().split()[:2]]
    G = _stack(rng, lines[0], L, box, lines if len(lines) > 1 else None)
    if G and not SOLID.get():                                                 # with its block it stands in the middle
        d = -0.5 * L.lean[0] * min(max(h for _l, h in G), 0.32 * min(W, H))
        G = [([move(g, d, 0) for g in letters], h) for letters, h in G]
    for letters, h in G:
        _word(doc, rng, letters, L, h, W, H)
    _light(doc, glow)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    return _tell(style, L, word, kind, W, H, doc, extra)


def bling_diamond(rng, W, H, pal=None):
    new = params.get().word_set >= 18
    L = _look(rng, ["diamonds"] * 4 + ["baguette"] + ["studs"] * 2 * new, ["gold"] * 5 + ["silver", "rose"], ["arvo", "arvo", "abril", "shrikhand", "montserrat_bold", "blackletter"], ["bridge", "bridge", "arc", "bulge", "rise", "straight", "wave"],
              ["down", "down", "left", "right", "deep"], ["black", "black", "white", "gold", "night", "smoke", "fire"], ["diamond"] * 6 + ["ruby", "canary", "sapphire", "emerald", "pink", "rainbow"])
    return _simple("bling_diamond", "Letters", L, rng, W, H, _box(W, H, 0.84, 0.62, 0.48), ["pave"])


def bling_glitter(rng, W, H, pal=None):
    new = params.get().word_set >= 16                                         # (designs made before stay the mosaic they were)
    L = _look(rng, ["fine", "fine", "fine", "fine", "glitter"] if new else ["glitter"], ["silver", "silver", "silver", "black", "blue", "gold"], ["shrikhand", "montserrat_bold", "bebas", "arvo", "shrikhand"], ["arc", "bridge", "rise", "bulge", "pinch", "straight"], ["deep", "deep", "down", "left", "right"],
              ["burst", "burst", "smoke", "fire", "black", "night"], ["diamond"] * 5 + ["purple", "ruby", "sapphire", "canary", "rainbow"])
    x, y, q = L.lean
    L.lean, L.rim = (x * 1.35, y * 1.45, q * 1.3), 0.034
    L.side = L.side if L.side is GLASS else [mix(c, "#000000", d) for c, d in zip(L.mt, (0.9, 0.85, 0.75, 0.5, 0.25, 0.1, 0))]      # a dark block with bright streaks
    L.line = "#000000"
    return _simple("bling_glitter", "Letters With a Deep Dark Block", L, rng, W, H, _box(W, H, 0.84, 0.58, 0.46), ["glitter", "glow"])


def bling_gold(rng, W, H, pal=None):
    L = _look(rng, ["polished", "candy", "flames", "leopard", "liquid", "liquid", "horizon", "horizon", "brushed", "cash", "cash", "tread", "marble", "marble", "ember", "holo", "holo", "holo", "oil", "oil"] if params.get().word_set >= 44 else ["polished", "candy", "flames", "leopard", "liquid", "liquid", "horizon", "horizon", "brushed", "cash", "cash", "tread", "marble", "marble", "ember"] if params.get().word_set >= 43 else ["polished", "candy", "flames", "leopard", "liquid", "liquid", "horizon", "horizon", "brushed"] if params.get().word_set >= 18 else ["polished", "polished", "candy", "flames", "leopard"] if params.get().word_set >= 17 else ["polished"], ["gold", "gold", "gold", "silver", "silver", "rose", "blue"], ["shrikhand", "abril", "blackletter", "lobster", "arvo", "montserrat_bold", "bebas"], ["bridge", "arc", "bulge", "rise", "wave", "straight"],
              ["down", "left", "right", "deep"], ["black", "black", "night", "gold", "smoke", "white", "fire"], ["diamond"] if params.get().word_set < 17 else ["diamond", "diamond", "ruby", "sapphire", "purple", "pink", "emerald"])
    return _simple("bling_gold", "Letters", L, rng, W, H, _box(W, H, 0.82, 0.60, 0.48), ["polished", "chrome", "metallic"])


def _three(rng, first=None):
    """An arch, a small line and a big word."""
    lines, typed = _lines(rng, 3)
    if len(lines) == 2 and japanese.has(lines[1]) and not japanese.has(lines[0]):
        return lines
    if japanese.has(lines[0]):
        return list(rng.choice(japanese.TRIPLES)[:3]) if not typed and len(lines) == 1 and rng.random() < 0.7 else lines
    if not typed and params.get().word_set >= 18 and rng.random() < 0.10:
        return list(rng.choice(slang.plus(FUNNY_3, slang.FUNNY_3)))
    if len(lines) == 1:
        W = lines[0].split()
        a, b, c = str(lines[0]), rng.choice(_said(SMALL if params.get().word_set < 17 else [q for q in SMALL if q != "THE"], slang.plus(SMALL_2, slang.SMALL))), rng.choice(slang.plus(_said(BIG, BIG_2), slang.BIG))
        if typed and len(W) > 2:                                              # only what the user has said
            lines = [" ".join(W[:-1]), W[-1]]
        elif typed and len(W) == 2:
            lines = W
        elif not typed:
            lines = [a, b, c if c not in a and c not in b else "TOUR" if "TOUR" not in a else "LIVE"]
            if len(set(a.split()) & set(b.split())):                          # nothing is said twice
                lines[1] = next(q for q in SMALL if not set(q.split()) & set((a + " " + c).split()))
    return lines


def _tour(doc, rng, lines, L, W, H, box):
    import copy
    x0, y0, x1, y1 = box
    h, w = y1 - y0, x1 - x0
    own = _own(rng)
    if own or len(lines) == 1:
        for letters, q in _stack(rng, lines[0], L, box, lines):
            _word(doc, rng, letters, L, q, W, H)
        return
    M = copy.copy(L)                                                          # the small line: smaller stones, and hardly bent
    M.gem, M.spark = L.gem * 1.35, L.spark * 0.7
    last = L if rng.random() < 0.6 or L.face != "diamonds" else copy.copy(L)
    if last is not L:
        last.gem = L.gem * 1.25
    mid = lines[1:-1]
    top = L.bend if L.bend not in ("smile", "cradle") else "bridge"
    A = _set(lines[0], L.font, (x0, y0, x1, y0 + h * (0.52 if mid else 0.56)), top, L.arch, L.lt)
    B = _set(lines[-1], L.font, (x0 + 0.04 * w, y0 + h * 0.60, x1 - 0.04 * w, y1), "straight" if L.bend != "bulge" else "pinch", L.arch, L.lt)
    ink = [q for g in A[0] for q in g]
    low = [q for g in B[0] for q in g]
    mids = []
    y = y0
    # the small lines nestle under the arch, the big word comes up under them
    pad = lambda P, d: off(P, d * h)

    def settle(P, over, d):
        step, up = 0.006 * h, 0.0
        O = pad(over, d)
        if _clip(O, P, AND):
            while up > -h and _clip(O, move(P, 0, -(up - step)), AND):
                up -= step
            return up - step
        while up < h and not _clip(O, move(P, 0, -(up + step)), AND):
            up += step
        return up
    for i, q in enumerate(mid):
        ww = w * min(0.60 if L.bend in ("bridge", "arc") else 0.74, 0.085 * len(q) + 0.12)
        C = _set(q, L.font, (W / 2 - ww / 2, y0 + 0.5 * h, W / 2 + ww / 2, y0 + 0.5 * h + 0.135 * h), "straight", 1.0, L.lt + 0.006)
        P = [r for g in C[0] for r in g]
        if P:
            d = settle(P, ink, 0.062)
            C = ([move(g, 0, -d) for g in C[0]], C[1])
            mids.append(C)
            ink = ink + [r for g in C[0] for r in g]
    if low:
        d = settle(low, ink, 0.066)
        B = ([move(g, 0, -d) for g in B[0]], B[1])
    G = [A, *mids, B]
    a, b, c, e = [q / SC for q in bounds([r for q in G for g in q[0] for r in g])]
    f = min(w / (c - a), h / (e - b))
    T = lambda g: [[(int((W / 2 + (x / SC - (a + c) / 2) * f) * SC), int(((y0 + y1) / 2 + (yy / SC - (b + e) / 2) * f) * SC)) for x, yy in r] for r in g]
    looks = [L, *[M] * len(mids), last]
    G = [([T(g) for g in q[0]], q[1] * f) for q in G]
    for (letters, q), K in zip(G, looks):
        _word(doc, rng, letters, K, q, W, H)


def bling_tour(rng, W, H, pal=None):
    L = _look(rng, ["diamonds"] * 4 + ["baguette", "fine" if params.get().word_set >= 16 else "glitter"], ["gold"] * 5 + ["silver", "rose"], ["arvo", "arvo", "arvo", "abril", "montserrat_bold", "shrikhand"], ["bridge", "bridge", "bridge", "arc", "bulge"], ["down", "down", "deep"],
              ["black", "black", "white", "white", "night", "smoke", "fire"], ["diamond"] * 7 + ["canary", "ruby", "sapphire"])
    lines = _three(rng)
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    box, sign = _above(doc, rng, L, W, H, _box(W, H, 0.80, 0.78, 0.48))
    _tour(doc, rng, lines, L, W, H, box)
    _light(doc, glow)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    return _tell("bling_tour", L, "Custom Logo" if _own(rng) else " ".join(lines), "Tour Shirt Lettering in Stacked Lines", W, H, doc, ["tour", "merch", "streetwear"])


def p26():
    return params.get().word_set >= 26


def bling_cover(rng, W, H, pal=None):
    L = _look(rng, ["diamonds", "diamonds", "fine" if params.get().word_set >= 16 else "glitter", "baguette"], ["gold", "gold", "gold", "silver"], ["arvo", "arvo", "shrikhand", "abril", "montserrat_bold"], ["bridge", "arc", "bridge", "bulge", "rise"], ["down", "deep", "left"],
              ["fire", "fire", "fire", "burst", "smoke", "smoke"], ["diamond"] * 6 + ["canary", "ruby", "sapphire"])
    lines = _three(rng)
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    if hasattr(glow, "ready"):                                                # (the frame is built round the page that is there)
        glow.ready(doc)
    m = min(W, H)
    if L.edge == "carved":
        return _carved(doc, rng, L, lines, glow, W, H)
    if L.edge == "frame" and not getattr(doc, "field", None):                  # (diamonds or a plain page end at the frame)
        L.edge = "black"
    black = L.edge == "black"
    if getattr(doc, "field", None) and black:                                 # (it ends at the frame: black round it, also when it turns)
        doc.layer("Wall").insert(0, Shape(polygon([(0, 0), (W, 0), (W, H), (0, H)]), fill=doc.background))
        doc.field.n += 1
        doc.background = "#000000"
    doc.framed = black
    new = p26()
    a, b = (0.022 if black else 0.040 if new else 0.052) * m, (0.050 if new else 0.030) * m                                               # the frame: a rim, stones, a rim
    R = lambda d: [[(int(x * SC), int(y * SC)) for x, y in ((d, d), (W - d, d), (W - d, H - d), (d, H - d))]]
    band = _clip(R(a + 0.007 * m), R(a + b), SUB)
    keep = L.gem, L.stone
    layer = "Frame"
    if black:
        doc.add("Wall", Shape(_to_path(_clip(R(-9), R(a), SUB)), fill="#000000", evenodd=True))
    kept = len(doc.layer("Wall"))
    if new:
        jewel.frame(doc, W, H, a, b + 0.007 * m, L, L.st if L.stone != "rainbow" else STONE["diamond"])
    else:
        full = _clip(R(a), R(a + b + 0.007 * m), SUB)
        doc.add("Wall", Shape(_to_path(full), fill=L.mt[2], evenodd=True))
        T = Tones()
        for d0, d1 in ((a, a + 0.007 * m), (a + b, a + b + 0.007 * m)):
            P, Q = [(d0, d0), (W - d0, d0), (W - d0, H - d0), (d0, H - d0)], [(d1, d1), (W - d1, d1), (W - d1, H - d1), (d1, H - d1)]
            for i, v in enumerate((0.92, 0.35, 0.42, 0.75)):
                j = (i + 1) % 4
                for z in range(24):
                    e = lambda A, B, t: (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
                    T.put(_tone(L.mt, v + 0.16 * math.sin(z * 1.1)), [e(P[i], P[j], z / 24), e(P[i], P[j], (z + 1) / 24), e(Q[i], Q[j], (z + 1) / 24), e(Q[i], Q[j], z / 24)])
        T.lay(doc, "Wall")
        doc.add("Wall", Shape(_to_path(band), fill=L.mt[0], evenodd=True))
        S, r = Tones(), (b - 0.007 * m) / 2 * 0.95
        c = a + 0.007 * m + (b - 0.007 * m) / 2
        C = L.st
        nx, ny = round((W - 2 * c) / (2.08 * r)), round((H - 2 * c) / (2.08 * r))
        spots = [(c + (W - 2 * c) * i / nx, y) for i in range(nx + 1) for y in (c, H - c)] + [(x, c + (H - 2 * c) * j / ny) for j in range(1, ny) for x in (c, W - c)]
        for x, y in spots:
            _stone(rng, S, x, y, r, C, True)
        Tones({q: S[q] for q in sorted(S, key=lambda q: q != C[2])}).lay(doc, "Wall")
    if L.edge == "full":                                                      # the page alone, right to its edges
        del doc.layer("Wall")[kept:]
    box, sign = _above(doc, rng, L, W, H, _box(W, H, *((0.80, 0.74) if black else (0.75, 0.70) if L.edge == "frame" else (0.86, 0.80)), 0.485))
    _tour(doc, rng, lines, L, W, H, (box[0], max(box[1], 0.09 * min(W, H)), box[2], min(box[3], H - 0.10 * min(W, H))))
    _light(doc, glow, R(a + b + 0.007 * m) if L.edge != "full" else None)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    return _tell("bling_cover", L, "Custom Logo" if _own(rng) else " ".join(lines), "Mixtape Cover Title in a Jeweled Frame", W, H, doc, ["album cover", "frame", "cover art"])


def _carved(doc, rng, L, lines, glow, W, H):
    """The same in a heavy carved frame, as an old painting has it, with a stone at every corner."""
    m = min(W, H)
    if getattr(doc, "field", None):
        doc.layer("Wall").insert(0, Shape(polygon([(0, 0), (W, 0), (W, H), (0, H)]), fill=doc.background))
        doc.field.n += 1
        doc.background = "#000000"
    doc.framed = True
    L.halo = 0.45
    b, ramp = (0.105 if p26() else 0.088) * m, L.mt
    R = lambda d: [[(int(x * SC), int(y * SC)) for x, y in ((d, d), (W - d, d), (W - d, H - d), (d, H - d))]]
    c = 0.5 * b
    if p26():
        jewel.carved(doc, W, H, b, L, L.st if L.stone != "rainbow" else STONE["diamond"])
    else:
        doc.add("Wall", Shape(_to_path(_clip(R(-2), R(b), SUB)), fill=ramp[1], evenodd=True))
        T = Tones()
        prof = [(0.00, 0.06, 0.9), (0.06, 0.12, 0.35), (0.12, 0.17, 0.12), (0.17, 0.26, 0.62), (0.26, 0.74, 0.40), (0.74, 0.82, 0.68), (0.82, 0.87, 0.15), (0.87, 0.94, 0.85), (0.94, 1.0, 0.25)]      # how its wood is turned: (from, to, how bright)
        for d0, d1, v in prof:
            P, Q = [[(d, d), (W - d, d), (W - d, H - d), (d, H - d)] for d in (d0 * b, d1 * b)]
            for i, s in enumerate((0.16, -0.05, -0.12, 0.06)):
                j, n = (i + 1) % 4, 30
                e = lambda A, B, t: (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)
                for z in range(n):
                    T.put(_tone(ramp, v + s + 0.10 * math.sin(z * 0.9 + i)), [e(P[i], P[j], z / n), e(P[i], P[j], (z + 1) / n), e(Q[i], Q[j], (z + 1) / n), e(Q[i], Q[j], z / n)])
        T.lay(doc, "Wall")
        leaf = [(0, 0), (0.16, -0.20), (0.44, -0.30), (0.78, -0.18), (1.0, 0.10), (0.92, 0.30), (0.70, 0.34), (0.60, 0.20), (0.70, 0.08), (0.62, 0.0), (0.38, 0.02), (0.18, 0.10)]      # a scroll that runs along, one way and the other
        low, mid, top = Tones(), Tones(), Tones()

        def scroll(x, y, ux, uy, s, up):
            at = lambda p, dx=0.0, k=1.0: (x + ((p[0] - 0.5) * k * ux - (p[1] * k * up) * uy) * s + dx, y + ((p[0] - 0.5) * k * uy + (p[1] * k * up) * ux) * s + dx)
            low.put(ramp[0], [at(p, 0.05 * s, 1.06) for p in leaf])
            mid.put(ramp[4], [at(p) for p in leaf])
            top.put(ramp[2], [at(p, 0.018 * s, 0.70) for p in leaf])
            cx, cy = at((0.84, 0.12))
            for q, c, T_ in ((0.105, ramp[5], mid), (0.05, ramp[1], top)):
                T_.put(c, [(cx + q * s * math.cos(TAU * i / 12), cy + q * s * math.sin(TAU * i / 12)) for i in range(12)])
        c = 0.5 * b
        for (ax, ay), (bx, by) in (((b, c), (W - b, c)), ((W - c, b), (W - c, H - b)), ((W - b, H - c), (b, H - c)), ((c, H - b), (c, b))):
            d = math.dist((ax, ay), (bx, by))
            n = 2 * max(2, round(d / (0.80 * b) / 2))
            ux, uy = (bx - ax) / d, (by - ay) / d
            for i in range(n):
                t = (i + 0.5) / n
                scroll(ax + (bx - ax) * t, ay + (by - ay) * t, ux if i < n // 2 else -ux, uy if i < n // 2 else -uy, 0.80 * d / n / 0.8, (1 if i % 2 else -1) * (1 if i < n // 2 else -1))
        for q in (low, mid, top):
            q.lay(doc, "Wall")
        G = Tones()
        for x in (c, W - c):
            for y in (c, H - c):
                for q, col in ((0.50, ramp[0]), (0.47, ramp[3]), (0.42, ramp[5]), (0.38, ramp[2]), (0.33, ramp[0])):
                    doc.add("Wall", Shape(polygon([(x + q * b * sx, y + q * b * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), fill=col))
                _stone(rng, G, x, y, 0.31 * b, L.st, True)
        Tones({q: G[q] for q in sorted(G, key=lambda q: q != L.st[2])}).lay(doc, "Wall")
    for x in (c, W - c):
        doc.add("Wall", Shape(_flare(x - 0.08 * b, 0.42 * b, 0.42 * b), fill="#FFFFFF"))
    box, _s = _above(doc, rng, L, W, H, _box(W, H, 0.76, 0.70, 0.485))
    _tour(doc, rng, lines, L, W, H, (box[0], max(box[1], 1.35 * b), box[2], min(box[3], H - 1.6 * b)))
    _light(doc, glow, R(b))
    doc.inset = b
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    return _tell("bling_cover", L, "Custom Logo" if _own(rng) else " ".join(lines), "Mixtape Cover Title in a Carved Gold Frame", W, H, doc, ["album cover", "frame", "baroque"])


def _links(doc, rng, P, w, L, layer="Logo"):
    """A heavy chain of flat, twisted links along a line."""
    S = [0.0]
    for a, b in zip(P, P[1:]):
        S.append(S[-1] + math.dist(a, b))
    n = max(4, round(S[-1] / (0.62 * w)))
    ramp = L.mt
    i = 0
    for k in range(n + 1):
        at = min(S[-1] - 1e-6, S[-1] * k / n)
        while i < len(P) - 2 and S[i + 1] < at:
            i += 1
        a, b = P[i], P[i + 1]
        f = (at - S[i]) / max(1e-9, S[i + 1] - S[i])
        x, y, t = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, math.atan2(b[1] - a[1], b[0] - a[0]) + 1.02
        co, si = math.cos(t), math.sin(t)

        def ring(rx, ry, n=26, ox=0.0, oy=0.0):
            out = []
            for j in range(n):
                q = TAU * j / n
                u, v = (abs(math.cos(q)) ** 0.75 * (1 if math.cos(q) > 0 else -1)) * rx + ox, (abs(math.sin(q)) ** 0.85 * (1 if math.sin(q) > 0 else -1)) * ry + oy
                out.append((x + u * co - v * si, y + u * si + v * co))
            return out
        put = lambda pts, c: doc.add(layer, Shape(polygon(pts), fill=c))
        put(ring(0.66 * w, 0.43 * w), ramp[0])
        T = Tones()
        A, B, C = ring(0.62 * w, 0.385 * w), ring(0.52 * w, 0.29 * w), ring(0.31 * w, 0.115 * w)
        for j in range(26):
            z = (j + 1) % 26
            q = math.atan2((A[j][1] + A[z][1]) / 2 - y, (A[j][0] + A[z][0]) / 2 - x)
            lit = -(0.5 * math.cos(q) + 0.86 * math.sin(q))
            T.put(_tone(ramp, 0.50 + 0.42 * lit), [A[j], A[z], B[z], B[j]])
            T.put(_tone(ramp, 0.62 - 0.26 * lit + 0.1 * math.sin(q * 3 + k)), [B[j], B[z], C[z], C[j]])
        T.lay(doc, layer)
        put(C, ramp[0])
        if L.face != "polished":                                              # small stones on the flat of every link
            G = Tones()
            C_ = L.st
            for j in range(12):
                q = TAU * (j + 0.5) / 12
                u, v = 0.415 * w * math.cos(q), 0.205 * w * math.sin(q)
                X, Y = x + u * co - v * si, y + u * si + v * co
                _stone(rng, G, X, Y, 0.062 * w, C_, False)
                if j == 3:
                    doc.gems.append((X, Y, 0.06 * w, w * 2))
            Tones({q: G[q] for q in sorted(G, key=lambda q: q != C_[2])}).lay(doc, layer)


def bling_chain(rng, W, H, pal=None):
    L = _look(rng, ["diamonds"] * 4 + ["baguette", "polished"], ["gold"] * 5 + ["silver", "silver", "rose"], ["arvo", "abril", "shrikhand", "blackletter", "montserrat_bold", "lobster"], ["bulge", "smile", "straight", "arc", "smile"], ["down", "down", "left", "right"],
              ["black", "black", "night", "smoke", "gold", "white"], ["diamond"] * 7 + ["ruby", "emerald", "canary"])
    lines, _t = _lines(rng, 2)
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    m = min(W, H)
    G = _stack(rng, lines[0], L, _box(W, H, 0.72, 0.44, 0.66), lines if len(lines) > 1 else None)
    if G and G[0][0]:
        P = [r for q in G for g in q[0] for r in g]
        x0, y0, x1, y1 = [q / SC for q in bounds(P)]
        w = 0.105 * m * (0.6 + 0.4 * size())
        first, end = G[0][0][0], G[0][0][-1]
        hook = []
        for g, side in ((first, -1), (end, 1)):
            a, b, c, d = [q / SC for q in bounds(g)]
            hook.append((a + 0.30 * (c - a) if side < 0 else c - 0.30 * (c - a), b))
        for (hx, hy), side in zip(hook, (-1, 1)):
            ex, ey = W / 2 + side * min(0.40 * W, max(0.33 * m, abs(hx - W / 2) * 1.02)), -(0.36 if SOLID.get() else 0.09) * m
            bx, by = hx + side * 0.05 * m, (hy + ey) / 2 + 0.03 * m
            line = [((1 - t) ** 2 * ex + 2 * t * (1 - t) * bx + t * t * hx, (1 - t) ** 2 * ey + 2 * t * (1 - t) * by + t * t * (hy - 0.055 * m)) for t in (i / 60 for i in range(61))]
            chain = "Chain" if SOLID.get() else "Logo"
            _links(doc, rng, line, w, L, chain)
            ramp = L.mt                                             # the bail that holds the word
            r = 0.050 * m * (0.6 + 0.4 * size())
            for q, c in ((1.10, ramp[0]), (1.0, ramp[3]), (0.86, ramp[5]), (0.70, ramp[2]), (0.52, ramp[0])):
                doc.add(chain, Shape(circle(hx, hy - 0.022 * m, r * q), fill=c))
    for letters, h in G:
        _word(doc, rng, letters, L, h, W, H)
    _light(doc, glow)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    return _tell("bling_chain", L, "Custom Logo" if _own(rng) else " ".join(lines), "Name Pendant on a Heavy Link Chain", W, H, doc, ["necklace", "pendant", "chain", "nameplate"])


def bling_medal(rng, W, H, pal=None):
    """A round medallion: a plate of stones or paint in a ring of larger stones, the word raised across it."""
    import copy
    L = _look(rng, ["diamonds", "diamonds", "polished", "polished", "baguette"], ["gold"] * 5 + ["silver", "silver", "rose"], ["arvo", "arvo", "abril", "shrikhand", "montserrat_bold", "blackletter", "bebas"], ["bulge", "bulge", "straight", "arc", "pinch"], ["down", "down", "left", "right"],
              ["black", "black", "night", "smoke", "gold", "white", "fire"], ["diamond"] * 7 + ["ruby", "emerald", "canary"])
    lines, _t = _lines(rng, 2)
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    m = min(W, H)
    R = 0.355 * m * min(1.12, 0.5 + 0.5 * size())
    cx, cy = W / 2, H / 2 + 0.085 * m
    disc = lambda q, n=220: [(int((cx + q * math.cos(TAU * i / n)) * SC), int((cy + q * math.sin(TAU * i / n)) * SC)) for i in range(n)]
    chain = "Chain" if SOLID.get() else "Logo"
    w = 0.092 * m * (0.6 + 0.4 * size())
    for side in (-1, 1):                                                      # the chain runs through one bail at the top
        ex, ey = cx + side * min(0.46 * W, 0.52 * m), -(0.36 if SOLID.get() else 0.09) * m
        hx, hy = cx + side * 0.028 * m, cy - R - 0.085 * m
        bx, by = cx + side * 0.30 * m, hy - 0.02 * m
        _links(doc, rng, [((1 - t) ** 2 * ex + 2 * t * (1 - t) * bx + t * t * hx, (1 - t) ** 2 * ey + 2 * t * (1 - t) * by + t * t * hy) for t in (i / 60 for i in range(61))], w, L, chain)
    for q, c in ((1.10, L.mt[0]), (1.0, L.mt[3]), (0.84, L.mt[5]), (0.68, L.mt[2]), (0.50, L.mt[0])):
        doc.add(chain, Shape(circle(cx, cy - R - 0.055 * m, 0.062 * m * q), fill=c))
    M = copy.copy(L)
    M.face = rng.choice(["fine", "fine", "diamonds", "polished"] if L.face != "polished" else ["fine", "diamonds", "diamonds"])
    dark = [q for q in ("black", "ruby", "sapphire", "emerald", "purple") if q != L.stone]
    M.stone = rng.choice(dark) if L.face != "polished" or rng.random() < 0.6 else L.stone if L.stone != "rainbow" else "diamond"
    M.st = STONE[M.stone] if L.stone != "own" else L.st
    M.open = True
    M.lean = tuple(0.45 * q for q in M.lean)
    M.rim, M.spark, M.gem = 0.045, 0.6 * L.spark, L.gem * 0.95
    h = 0.42 * m
    layer = "Disc" if SOLID.get() else "Logo"
    _word(doc, rng, [[disc(R)]], M, h, W, H, layer, plate=True)
    S = Tones()                                                               # the ring of large stones
    r = 0.062 * R
    n = int(TAU * 0.905 * R / (2.12 * r))
    on = layer + " stones" if SOLID.get() else "Logo"
    doc.add(on, Shape(_to_path([disc(0.985 * R), disc(0.825 * R)[::-1]]), fill=L.mt[1], evenodd=True))
    for q0, q1, c in ((0.990, 0.972, 4), (0.838, 0.818, 5)):
        doc.add(on, Shape(_to_path([disc(q0 * R), disc(q1 * R)[::-1]]), fill=L.mt[c], evenodd=True))
    C = L.st if L.stone != "rainbow" else STONE["diamond"]
    for i in range(n):
        a = TAU * i / n
        x, y = cx + 0.905 * R * math.cos(a), cy + 0.905 * R * math.sin(a)
        _stone(rng, S, x, y, r, C, True)
        doc.gems.append((x, y, r, h))
    Tones({q: S[q] for q in sorted(S, key=lambda q: q != C[2])}).lay(doc, on)
    L.lean = tuple(q * k for q, k in zip(L.lean, (0.55, 0.55, 0.4)))
    said = lines if len(lines) > 1 else lines[0].split() if 1 < len(lines[0].split()) < 4 else lines
    wide = 0.90 * R if len(said) == 1 else 0.76 * R
    tall = 0.50 * R if len(said) == 1 else 0.60 * R
    if L.bend in ("arc", "pinch") and len(said) > 1:
        L.bend = "bulge"
    G = _stack(rng, lines[0], L, (cx - wide, cy - tall, cx + wide, cy + tall), said)
    for letters, q in G:
        _word(doc, rng, letters, L, q, W, H)
    if SOLID.get():
        doc.solid["thick"] = min(doc.solid.get("thick", 0.05 * m), 0.075 * m)
    _light(doc, glow)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    return _tell("bling_medal", L, "Custom Logo" if _own(rng) else " ".join(lines), "Round Medallion on a Heavy Chain", W, H, doc, ["medallion", "pendant", "necklace", "chain", "coin"])


COVER_2 = ["lava", "bulbs"]
SKIES_2 = ["bricks", "bricks", "foil", "city", "city", "rays", "rays"]
COVER = ["liquid"] * 4 + ["horizon"] * 3 + ["brushed"] * 2 + ["studs"] * 3 + ["fine", "fine", "diamonds"]
SKIES = ["sunset"] * 3 + ["storm"] * 3 + ["gems", "gems", "smoke", "burst", "fire", "night"]


def bling_duo(rng, W, H, pal=None):
    """The front of an album: one line arched over a sign or a ball in the middle, the other hung under it the other way round."""
    import copy
    lines, typed = _lines(rng, 2)
    if not typed and params.get().word_set >= 18 and rng.random() < 0.08:
        lines = [q for q in rng.choice(slang.plus(FUNNY_3[:1] + FUNNY_3[3:], slang.FUNNY_3))][::2]
    first = str(lines[0]).split()
    if len(lines) == 1 and not typed:
        lines = [lines[0], rng.choice([q for q in slang.plus(_said(BIG, BIG_2) + SMALL_2, slang.BIG) if not set(q.split()) & set(first)])]
    elif len(lines) == 1 and len(first) > 1:                                  # cut where both halves are about as long
        i = min(range(1, len(first)), key=lambda i: abs(len(" ".join(first[:i])) - len(" ".join(first[i:]))))
        lines = [" ".join(first[:i]), " ".join(first[i:])]
    late = params.get().word_set >= 20
    L = _look(rng, COVER + COVER_2 * late, ["gold"] * 5 + ["silver"] * 3 + ["rose", "blue"], ["arvo", "arvo", "abril", "montserrat_bold", "bebas", "shrikhand"], ["bridge", "bridge", "bridge", "arc", "straight"], ["down", "down", "deep", "left", "right"], SKIES + SKIES_2 * late,
              ["diamond"] * 5 + ["ruby", "ruby", "emerald", "sapphire", "purple", "canary"])
    L.rim, L.halo = 0.034, 0.60
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    own = _own(rng)
    tall = min(0.90 * H, 0.98 * W)
    x0, x1, y0, y1 = 0.075 * W, 0.925 * W, H / 2 - tall / 2, H / 2 + tall / 2
    sign = _sign(rng, ["none"] * 5 + list(emblems.HAZARD) + ["skull", "aim", "crown", "dollar", "star"])
    r = 0.178 * tall
    second = {"bridge": "cradle", "arc": "smile", "bulge": "bulge", "pinch": "pinch", "wave": "wave", "rise": "rise", "smile": "arc", "cradle": "bridge", "straight": "straight"}[L.bend]
    M = L
    if rng.random() < 0.6 and params.get().bl_face == "auto":                 # the lower line is often of another make
        M = copy.copy(L)
        M.face = rng.choice([q for q in COVER if q != L.face])
        if rng.random() < 0.5 and params.get().bl_metal == "auto" and L.metal != "own":
            M.metal = {"gold": "silver", "silver": "gold", "rose": "silver", "blue": "silver"}.get(L.metal, "gold")
            M.mt = METAL[M.metal]
            M.side, M.line = M.mt, M.mt[0]
    if own or len(lines) == 1:                                                # only one thing to say: large in the middle, a sign over it
        box = (x0, H / 2 - 0.30 * tall, x1, H / 2 + 0.30 * tall)
        if sign != "none":
            _emblem(doc, rng, L, sign, W / 2, y0 + 1.15 * r, r, W, H, ("diamonds", "studs", "fine"))
            box = (x0, y0 + 2.5 * r, x1, y1 - 0.06 * tall)
        for letters, h in _stack(rng, lines[0], L, box):
            _word(doc, rng, letters, L, h, W, H)
        sign = sign if sign != "none" else "word"
    else:
        flat = L.bend not in ("bridge", "arc", "smile", "cradle")
        up = _set(lines[0], L.font, (x0, y0, x1, y0 + (0.31 if flat else 0.43) * tall), L.bend, L.arch, L.lt)
        low = _set(lines[1], L.font, (x0, y1 - (0.29 if flat else 0.41) * tall, x1, y1 - 0.02 * tall), second, L.arch, L.lt)
        ink = [[q for g in G[0] for q in g] for G in (up, low)]
        if ink[0] and ink[1]:                                                 # both go to the edges of the page, and what is in the middle fills the room between them
            a, b = bounds(ink[0])[1] / SC, bounds(ink[1])[3] / SC
            up = [move(g, 0, y0 + 0.02 * tall - a) for g in up[0]], up[1]
            low = [move(g, 0, y1 - 0.05 * tall - b) for g in low[0]], low[1]
            half = 0.16 * W
            near = lambda G, how, z: how([y / SC for g in G[0] for q in g for x, y in q if abs(x / SC - W / 2) < half] or [z])
            top, foot = near(up, max, y0 + 0.4 * tall) + 0.045 * tall, near(low, min, y1 - 0.4 * tall) - 0.015 * tall
            r = max(0.07 * tall, min(0.235 * tall, (foot - top) / 2 * 0.97))
            cy = (top + foot) / 2
        else:
            cy = H / 2
        if sign != "none":
            _emblem(doc, rng, L, sign, W / 2, cy, r, W, H, ("diamonds", "studs", "studs", "fine", "liquid"))
        else:
            doc.heart = (W / 2, cy, r * 1.04)
        for G, Q in ((up, L), (low, M)):
            _word(doc, rng, G[0], Q, G[1], W, H)
    _light(doc, glow)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    kind = f"Album Cover Title With {emblems.NAMES[sign]}" if sign in emblems.NAMES else "Album Cover Title in Two Arches"
    return _tell("bling_duo", L, "Custom Logo" if own else " ".join(lines), kind, W, H, doc, ["album cover", "cover art", *(emblems.NAMES[sign].lower().split()[:2] if sign in emblems.NAMES else [])])


def bling_sign(rng, W, H, pal=None):
    """A warning sign, all iced out; a few words under it."""
    L = _look(rng, ["diamonds"] * 4 + ["studs"] * 3 + ["liquid", "liquid", "fine", "horizon", "baguette"], ["gold"] * 5 + ["silver"] * 3 + ["black", "rose"], ["arvo", "arvo", "montserrat_bold", "abril", "bebas"], ["straight", "smile", "cradle", "arc"], ["down", "down", "deep", "left", "right"],
              ["black"] * 3 + ["storm", "storm", "gems", "smoke", "smoke", "sunset", "night", "fire", "white"], ["diamond"] * 5 + ["canary", "canary", "emerald", "emerald", "ruby", "purple", "black"])
    own = _own(rng)
    lines, typed = _lines(rng, 2)
    if not typed:                                                             # often it stands alone
        lines = [rng.choice(slang.plus(HAZARDS, slang.HAZARDS))] if rng.random() < 0.6 else []
    p = params.get()
    k = _pick("bl_sign", rng.choice(list(emblems.HAZARD) + ["skull", "aim", "crown", "dollar", "star"]))
    k = k if k in emblems.NAMES else rng.choice(emblems.HAZARD)
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    tall = min(0.90 * H, 1.20 * W)
    y0, y1 = H / 2 - tall / 2, H / 2 + tall / 2
    part = 0.0 if own or not lines else 0.30 if len(" ".join(lines)) < 12 else 0.34
    r = min(0.44 * W, (0.92 if not part else 0.97 - part) * tall / 2)
    L.rim, L.halo = 0.036, 0.75
    if own:                                                                   # the user's own logo in place of the sign
        for letters, h in _stack(rng, "", L, _box(W, H, 0.74, 0.74, 0.48)):
            _word(doc, rng, letters, L, h, W, H)
    else:
        _emblem(doc, rng, L, k, W / 2, H / 2 if not part else y0 + r, r, W, H)
        if part:
            import copy
            M = copy.copy(L)
            if p.bl_face == "auto":
                M.face = rng.choice([q for q in ("liquid", "polished", "fine", "horizon", "studs", "diamonds") if q != L.face])
            for letters, h in _stack(rng, lines[0], M, (0.13 * W, y0 + 2 * r + 0.045 * tall, 0.87 * W, y1 - 0.045 * tall), lines if len(lines) > 1 else [lines[0]]):
                _word(doc, rng, letters, M, h, W, H)
    _light(doc, glow)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    word = "Custom Logo" if own else " ".join(lines) or emblems.NAMES[k]
    return _tell("bling_sign", L, word, "Custom Logo" if own else emblems.NAMES[k] if lines else "Emblem", W, H, doc, ["hazard", "warning", *emblems.NAMES[k].lower().split()[:2]])


def _beads(doc, P, r, L, layer):
    """A chain of little balls along a line."""
    S = [0.0]
    for a, b in zip(P, P[1:]):
        S.append(S[-1] + math.dist(a, b))
    n = int(S[-1] / (2.18 * r))
    X, Y = np.interp(np.linspace(0, S[-1], n + 1), S, [p[0] for p in P]), np.interp(np.linspace(0, S[-1], n + 1), S, [p[1] for p in P])
    T = Tones()
    if n:
        for (ax, ay), (bx, by) in zip(zip(X, Y), zip(X[1:], Y[1:])):
            d = math.dist((ax, ay), (bx, by)) + 1e-9
            u, v = -(by - ay) / d * 0.22 * r, (bx - ax) / d * 0.22 * r
            T.put(L.mt[1], [(ax + u, ay + v), (bx + u, by + v), (bx - u, by - v), (ax - u, ay - v)])
    for q, c, e in ((1.0, 0, 0), (0.93, 2, 0.02), (0.76, 3, 0.10), (0.54, 4, 0.20), (0.28, 6, 0.30)):
        for x, y in zip(X, Y):
            T.setdefault((q, L.mt[c]), []).append(_ccw([(float(x) - e * r + q * r * math.cos(TAU * i / 16), float(y) - e * r + q * r * math.sin(TAU * i / 16)) for i in range(16)]))
    Tones({k: v for k, v in T.items() if isinstance(k, str)}).lay(doc, layer)
    for (q, c), v in sorted(((k, v) for k, v in T.items() if not isinstance(k, str)), key=lambda e: -e[0][0]):
        Tones({c: v}).lay(doc, layer)


def bling_tags(rng, W, H, pal=None):
    """Two dog tags on a chain of balls."""
    import copy
    lines, typed = _lines(rng, 2)
    L = _look(rng, ["polished", "polished", "diamonds", "diamonds", "liquid", "horizon"], ["silver"] * 4 + ["gold"] * 4 + ["rose", "black"], ["arvo", "arvo", "montserrat_bold", "bebas", "abril"], ["straight", "straight", "bulge", "straight"], ["down", "left", "right"],
              ["black", "black", "night", "smoke", "gems", "city", "bricks", "rays"], ["diamond"] * 6 + ["ruby", "sapphire", "canary"])
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    m = min(W, H)
    s = min(1.12, 0.5 + 0.5 * size())
    tw, th = 0.205 * m * s, 0.285 * m * s                                     # half of a tag
    if W > 1.25 * H:
        tw, th = tw * 1.18, th * 1.06
    chain, layer = ("Chain" if SOLID.get() else "Logo"), ("Disc" if SOLID.get() else "Logo")
    cy = H / 2 + 0.085 * m
    first = str(lines[0]).split()
    own = _own(rng)
    if len(lines) > 1:
        said = [" ".join(lines[:-1]), lines[-1]]
    elif len(first) > 1:
        i = min(range(1, len(first)), key=lambda i: abs(len(" ".join(first[:i])) - len(" ".join(first[i:]))))
        said = [" ".join(first[:i]), " ".join(first[i:])]
    else:
        said = [None, lines[0]]
    k = _sign(rng, list(emblems.HAZARD) + ["crown", "dollar", "skull", "star"]) if said[0] is None or params.get().bl_sign not in ("auto", "none") else "none"
    if said[0] is None and k == "none":
        k = "star"
    if k != "none" and said[0] is not None:                                   # a sign on the first tag, all the words on the second
        said = [None, " ".join(said)]
    M = copy.copy(L)
    M.face = rng.choice(["brushed", "liquid", "polished", "brushed"]) if L.face not in ("polished", "liquid") else rng.choice(["fine", "brushed", "diamonds"])
    M.open, M.rim, M.spark = True, 0.040, 0.5 * L.spark
    M.lean = tuple(0.40 * q for q in M.lean)
    tags = []
    for n, side in enumerate((-1, 1)):
        a = side * rng.uniform(0.10, 0.17) * -1
        co, si = math.cos(a), math.sin(a)
        cx, y = W / 2 + side * 1.12 * tw, cy + (0.030 * m if n else -0.030 * m)
        tags.append((cx, y, co, si))
    turn = lambda p, t: (t[0] + p[0] * t[2] - p[1] * t[3], t[1] + p[0] * t[3] + p[1] * t[2])

    def shape(dx, t):
        e, w, h = 0.62 * tw - dx, tw - dx, th - dx
        P = [(sx * (w - e) + e * math.cos(b + j * math.pi / 24), sy * (h - e) + e * math.sin(b + j * math.pi / 24)) for sx, sy, b in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for j in range(13)]
        return [(int(x * SC), int(y * SC)) for x, y in (turn(p, t) for p in P)]
    hole = lambda t, r: [(int(x * SC), int(y * SC)) for x, y in (turn((r * math.cos(TAU * i / 40), -th + 0.150 * th + r * math.sin(TAU * i / 40)), t) for i in range(40))]
    for (t, side) in zip(tags, (-1, 1)):                                      # the chain runs through both holes
        hx, hy = turn((0, -th + 0.150 * th), t)
        ex, ey = W / 2 + side * min(0.44 * W, 0.50 * m), -(0.36 if SOLID.get() else 0.06) * m
        bx, by = hx + side * 0.10 * m, (hy + ey) / 2 + 0.05 * m
        _beads(doc, [((1 - q) ** 2 * ex + 2 * q * (1 - q) * bx + q * q * hx, (1 - q) ** 2 * ey + 2 * q * (1 - q) * by + q * q * hy) for q in (i / 60 for i in range(61))], 0.0125 * m, L, chain)
    a, b = (turn((0, -th + 0.150 * th), t) for t in tags)
    _beads(doc, [(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q - 0.055 * m * math.sin(math.pi * q)) for q in (i / 30 for i in range(31))], 0.0125 * m, L, chain)
    _word(doc, rng, [[shape(0, t), hole(t, 0.052 * th)[::-1]] for t in tags], M, 0.42 * m, W, H, layer, plate=True)
    on = layer + " stones" if SOLID.get() else "Logo"
    S, r = Tones(), 0.0118 * m * s
    C = L.st if L.stone != "rainbow" else STONE["diamond"]
    for t in tags:                                                            # stones all along the edge
        doc.add(on, Shape(_to_path([shape(0.040 * m * s, t), shape(0.010 * m * s, t)[::-1]]), fill=L.mt[1], evenodd=True))
        P = [(x / SC, y / SC) for x, y in shape(0.025 * m * s, t)]
        P.append(P[0])
        D = [0.0]
        for p, q in zip(P, P[1:]):
            D.append(D[-1] + math.dist(p, q))
        n = int(D[-1] / (2.1 * r))
        for i in range(n):
            q = D[-1] * i / n
            x, y = float(np.interp(q, D, [p[0] for p in P])), float(np.interp(q, D, [p[1] for p in P]))
            _stone(rng, S, x, y, r, C, True)
            doc.gems.append((x, y, r, 0.3 * m))
    Tones({q: S[q] for q in sorted(S, key=lambda q: q != C[2])}).lay(doc, on)
    L.lean = tuple(q * k_ for q, k_ in zip(L.lean, (0.45, 0.45, 0.3)))
    L.halo = 0.7
    for n, (t, q) in enumerate(zip(tags, said)):
        bw, bh = 0.80 * tw, 0.66 * th
        if own or q is None:
            if own and n == 0:
                G = _stack(rng, "", L, (-bw, 0.10 * th - bh, bw, 0.10 * th + bh))
            elif own:
                G = [(emblems.letter("star", 0, 0.10 * th, 0.80 * bw), bw)]
            else:
                G = [(emblems.letter(k, 0, 0.10 * th, 0.96 * bw), 1.15 * bw)]
        else:
            W_ = q.split()
            G = _stack(rng, q, L, (-bw, 0.10 * th - bh, bw, 0.10 * th + bh), W_ if 1 < len(W_) < 4 else None)
        for letters, h in G:
            letters = [[[(int(x * SC), int(y * SC)) for x, y in (turn((a_ / SC, b_ / SC), t) for a_, b_ in ring)] for ring in g] for g in letters]
            _word(doc, rng, letters, L, h, W, H)
    if SOLID.get():
        doc.solid["thick"] = min(doc.solid.get("thick", 0.05 * m), 0.055 * m)
        doc.solid["disc"] = 0.035 * m
    _light(doc, glow)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    return _tell("bling_tags", L, "Custom Logo" if own else " ".join(lines), "Dog Tags on a Ball Chain", W, H, doc, ["dog tags", "necklace", "pendant", "military"])


def _round_text(text, key, x, y, r0, r1, foot, heavy, most):
    """A line that runs round a circle: over it, or under it (foot), between the radii r0 and r1; no longer than so many radians."""
    G, w = _glyphs(text, key, heavy)
    if not G:
        return [], 1.0
    h, mid = r1 - r0, (r0 + r1) / 2
    k = min(1.25 * h, most * mid / w)                                         # how wide a letter as high as 1 gets
    out = []
    for g in G:
        P = []
        for r in g:
            z = []
            for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
                n = max(1, math.ceil(math.hypot(bx - ax, by - ay) / 0.06))
                for i in range(n):
                    u, v = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                    e = (u - w / 2) * k / mid
                    a, q = (math.pi / 2 - e, r0 + v * h) if foot else (-math.pi / 2 + e, r1 - v * h)
                    z.append((int((x + q * math.cos(a)) * SC), int((y + q * math.sin(a)) * SC)))
            P.append(z)
        out.append(pc.SimplifyPolygons(P, pc.PFT_NONZERO))
    return out, h


ROUND = [("STRAIGHT FROM", "THE SOUTH"), ("DOWN SOUTH", "RECORDS"), ("SLOWED DOWN", "SOUND"), ("THIRD COAST", "RECORDS"), ("OUT THE TRUNK", "TAPES"), ("BASS HEAVY", "MUSIC"), ("PLAY IT", "LOUD"), ("HALF SPEED", "SIDE B"), ("ALL NIGHT", "RADIO"), ("BASEMENT", "SESSIONS")]


def bling_label(rng, W, H, pal=None):
    """The badge of a record label: a record, words round its rim, and the name in front of it."""
    import copy
    lines, typed = _lines(rng, 3)
    L = _look(rng, ["polished", "horizon", "horizon", "liquid", "diamonds", "studs", "fine"], ["silver"] * 4 + ["gold"] * 4 + ["blue", "rose"], ["arvo", "abril", "shrikhand", "montserrat_bold", "blackletter"], ["bulge", "bulge", "straight", "pinch"], ["down", "down", "left", "right"],
              ["rays", "rays", "black", "smoke", "storm", "bricks", "city", "foil", "night"], ["diamond"] * 4 + ["ruby", "ruby", "sapphire", "emerald", "purple"])
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    m = min(W, H)
    R = 0.415 * m * min(1.1, 0.5 + 0.5 * size())
    cx, cy = W / 2, H / 2
    disc = lambda q, n=240: [(int((cx + q * math.cos(TAU * i / n)) * SC), int((cy + q * math.sin(TAU * i / n)) * SC)) for i in range(n)]
    own = _own(rng)
    name = lines[0]
    if len(lines) > 2:
        up, name, down = lines[:3]
    elif len(lines) == 2:
        name, down = lines
        up = None if typed else rng.choice(slang.plus(ROUND, slang.ROUND))[0]
    elif typed:
        up = down = None
    else:
        up, down = rng.choice([q for q in slang.plus(ROUND, slang.ROUND) if not set(" ".join(q).split()) & set(str(name).split())])
    M = copy.copy(L)
    M.face, M.open, M.rim, M.spark, M.halo = "vinyl", True, 0.030, 0.4 * L.spark, 0.7
    M.lean = tuple(0.40 * q for q in M.lean)
    _word(doc, rng, [[disc(R)]], M, 0.42 * m, W, H, "Disc" if SOLID.get() else "Logo", plate=True)
    T = copy.copy(L)
    T.face, T.rim, T.halo, T.spark = rng.choice(["polished", "polished", "fine"]) if params.get().bl_face == "auto" else L.face, 0.045, 0.5, 0.5 * L.spark
    T.lean = tuple(0.40 * q for q in L.lean)
    T.gem = L.gem * 1.3
    key = L.font if L.font in ("arvo", "montserrat_bold", "abril") else "arvo"
    for text, foot in ((up, False), (down, True)):
        if text and not own:
            G, h = _round_text(text, key, cx, cy, 0.725 * R, 0.930 * R, foot, 0.012, 2.05)
            _word(doc, rng, G, T, h, W, H)
    L.halo, L.rim = 0.62, 0.040
    wide = min(0.46 * W, 1.32 * R)
    tall = (0.35 if up or down else 0.50) * R
    for letters, h in _stack(rng, name, L, (cx - wide, cy - tall - 0.02 * R, cx + wide, cy + tall - 0.02 * R), [name] if up or down or len(str(name)) < 13 else None):
        _word(doc, rng, letters, L, h, W, H)
    if SOLID.get():
        doc.solid["disc"] = 0.030 * m
    _light(doc, glow)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    said = [q for q in (up, name, down) if q]
    return _tell("bling_label", L, "Custom Logo" if own else " ".join(said), "Record Label Badge", W, H, doc, ["record label", "vinyl", "badge", "logo", "music"])


def _pieces(U):
    """The parts of a shape that hang together, each with its holes."""
    o = pc.Pyclipper()
    o.AddPaths(U, pc.PT_SUBJECT, True)
    out, todo = [], list(o.Execute2(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO).Childs)
    while todo:
        q = todo.pop()
        out.append([q.Contour] + [c.Contour for c in q.Childs])
        for c in q.Childs:
            todo.extend(c.Childs)
    return out


def set_stones(rng, W, H, U, inf):
    """A metal logo, thorns and all, set with stones: U is its shape. (metal.py asks, when bling_on says so)"""
    how = params.get().bling_on
    L = _look(rng, [how] if how in FACES and how != "auto" else ["diamonds"] * 4 + ["fine", "fine", "baguette", "polished"], ["gold", "gold", "gold", "silver", "silver", "black", "rose", "blue"], ["arvo"], ["straight"], ["down", "down", "deep", "left", "right"],
              ["black", "black", "black", "night", "smoke", "smoke", "fire", "white", "burst"], ["diamond"] * 5 + ["ruby", "ruby", "emerald", "purple", "canary", "sapphire", "black"])
    m = min(W, H)
    U = pc.CleanPolygons(_join([U]), 0.0006 * m * SC)
    U = [q for q in U if len(q) > 2]
    if not U:
        return None
    area = sum(pc.Area(q) if pc.Orientation(q) else -abs(pc.Area(q)) for q in U) / SC ** 2
    round_ = sum(math.dist(a, b) for q in U for a, b in zip(q, q[1:] + q[:1])) / SC
    h = max(0.17 * m, min(0.36 * m, 11.0 * area / max(1.0, round_)))         # how high letters with strokes like these would be: the stones and the rim are made to that
    a, b, c, d = [q / SC for q in bounds(U)]
    f = min(1.0, 0.90 * W / (c - a), 0.86 * H / (d - b))                      # (it needs room for its rim, its block and to turn)
    if f < 1:
        T = lambda q: [(int((W / 2 + (x / SC - (a + c) / 2) * f) * SC), int((H / 2 + (y / SC - (b + d) / 2) * f) * SC)) for x, y in q]
        U = [T(q) for q in U]
    L.rim, L.thorny = 0.036, True
    L.lean = tuple(q * k for q, k in zip(L.lean, (0.75, 0.75, 1)))
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    parts = [g for g in _pieces(U) if abs(pc.Area(g[0])) > (0.0025 * m * SC) ** 2]
    _word(doc, rng, parts, L, h, W, H)
    _light(doc, glow)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    _reach(doc, W, H)
    metal = {"gold": "Gold", "silver": "Silver", "rose": "Rose Gold", "black": "Black Steel", "blue": "Blue Steel", "holo": "Holographic", "neon": "Neon Rainbow", "own": "Colored Metal"}[L.metal]
    stone = STONES.get(L.stone, "Colored stones").title()
    what = {"diamonds": f"{stone} And {metal}", "baguette": f"Baguette {stone} And {metal}", "glitter": f"Glitter And {metal}", "fine": f"Sparkling Glitter And {metal}", "polished": f"Polished {metal}", "candy": f"Candy Paint and {metal}", "flames": f"Hot Rod Flames and {metal}", "leopard": f"Leopard Print and {metal}", **_more(L, stone, metal)}[L.face]
    inf = dict(inf)
    if inf.get("title_parts"):
        title, shorts, desc = inf["title_parts"]
        inf["title_parts"] = title.split(",")[0] + f", Iced Out In {what}, 3D Bling Band Logo, " + ",".join(title.split(",")[1:2]).strip(), [f"{what} Metal Logo", *shorts[:2]], desc.rstrip(".") + f", set in {what.lower()}."
    tags = list(inf.get("tags", []))
    inf["tags"] = tags[:5] + [q for q in ("bling", "rhinestone", "jewelry", metal.lower(), stone.lower(), "sparkle", "iced out", "3d") if q not in tags] + tags[5:]
    inf["bg"] = doc.background
    return doc, inf


# slow and sweet. No names, no titles
POUR = [q.strip() for q in """PURPLE DRANK, PURP DRANK, DRANK, PURP, SYZZURP, SIZZURP, SLOW POUR, SIPPIN SLOW, SLOW SIPPIN, SLOWED DOWN, DRIPPIN, DRIPPIN SLOW, STICKY, STICKY SWEET, TWO CUPS STACKED, STYROFOAM DREAMS, GRAPE DRANK, GRAPE SODA, PURPLE SKIES, PURPLE SUNSET,
    PURPLE CITY NIGHTS, MOLASSES MODE, THICK AS MOLASSES, POUR SLOW, SYRUP SEASON, EXTRA SYRUP, PANCAKES TOO, HALF SPEED, SCREWED UP SUNDAY, CHOPPED AND SLOWED, MELT THE TAPE, HOUSTON NIGHTS, H TOWN, THIRD COAST, DIRTY SOUTH, SOUTHSIDE, SO THROWED, MOVIN SLOW, ON ICE, SPILLED IT""".split(",")]


def bling_pour(rng, W, H, pal=None):
    """A cup of syrup tips over the word."""
    p = params.get()
    L = _look(rng, ["diamonds", "diamonds", "liquid", "horizon", "fine", "polished", "candy", "baguette", "studs"], ["silver", "silver", "gold", "gold", "black"], ["arvo", "abril", "shrikhand", "montserrat_bold", "blackletter", "shrikhand"], ["bridge", "arc", "bulge", "rise", "straight", "wave"],
              ["down", "down", "deep", "left", "right"], ["night", "smoke", "smoke", "black", "city", "bricks", "storm", "rays", "gems"], ["diamond"] * 4 + ["purple"] * 3 + ["pink", "sapphire"])
    lines, typed = _lines(rng, 2)
    if not typed and not p.logo:
        lines = [rng.choice(slang.plus(POUR, slang.POUR))]
    doc = _begin(W, H)
    if L.back in ("night", "smoke", "storm", "rays") and p.bl_back == "auto" and not picks.get("back") and p.bl_drank in ("auto", "purple"):      # the room goes with it
        L.mist = ["#07020F", "#1A0636", "#3B0F78", "#6A22C4", "#A65CF0", "#E6C6FF"]
    glow = _behind(doc, rng, L.back, W, H, L)
    box = _box(W, H, 0.84, 0.60, 0.50) if p.bl_syrup == "cup" else (_box(W, H, 0.84, 0.47, 0.645) if p.word_set >= 31 else _box(W, H, 0.84, 0.50, 0.61)) if p.bl_syrup in ("auto", "") else _box(W, H, 0.84, 0.60, 0.46)
    for letters, h in _stack(rng, lines[0], L, box, lines if len(lines) > 1 else None):
        _word(doc, rng, letters, L, h, W, H)
    _light(doc, glow)
    _orbs(doc, rng, W, H)
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    return _tell("bling_pour", L, "Custom Logo" if _own(rng) else " ".join(lines), "Letters Under Dripping Syrup", W, H, doc, ["slowed", "southern"])


def bling_head(rng, W, H, pal=None):
    """The head of the house, cast in metal, behind the word."""
    p = params.get()
    L = _look(rng, ["diamonds"] * 2 + ["iced", "iced", "clusters", "princess", "polished", "leaf", "horizon", "liquid", "baguette", "candy"], ["gold"] * 5 + ["silver", "silver", "rose"], ["blackletter", "blackletter", "arvo", "abril", "shrikhand", "montserrat_bold"], ["bridge", "arc", "bulge", "straight", "rise"],
              ["down", "down", "deep"], ["night", "smoke", "smoke", "black", "burst", "fire", "bricks", "city", "rays", "gold"], ["diamond"] * 5 + ["ruby", "emerald", "sapphire", "purple", "canary"])
    lines, _t = _lines(rng, 2)
    wide = W / H > 1.25
    roll = {"bh_where": ["middle"] * 5 + ["two", "two"] + ["side", "side"] * wide, "bh_view": ["quarter"] * 4 + ["front", "front", "side"], "bh_made": ["same"] * 7 + ["black", "silver", "stones"], "bh_glasses": ["dark"] * 3 + ["iced"] * 4 + ["tint", "off", "off", "off"],
            "bh_worn": ["none"] * 4 + ["crown"] * 3 + ["beanie", "bandana"], "bh_chain": ["plain", "plain", "iced", "iced", "none"], "bh_grown": ["none"] * 3 + ["buzz", "beard", "both", "hair"], "bh_shape": ["ultimate"] * 4 + ["strong"]}
    c = {}
    for k, q in roll.items():
        r = rng.choice(q)
        c[k] = getattr(p, k, "auto")
        c[k] = c[k] if c[k] in dict((a, z) for a, _b, z in goldhead.OPTIONS)[k] and c[k] != "auto" else r
    g = random.Random(f"crew{rng.getstate()[1][3]}")                          # (an own die: designs made before stay as they were)
    if p.word_set >= 39 and p.bh_where == "auto" and g.random() < (0.22 if wide else 0.10):
        c["bh_where"] = "crew"
    if p.word_set >= 39 and p.bh_made == "auto" and g.random() < 0.20:
        c["bh_made"] = "trim"
    if c["bh_made"] == "trim" and p.bh_grown == "auto" and c["bh_grown"] in ("none", "buzz"):      # there has to be something to set with stones
        c["bh_grown"] = g.choice(["both", "both", "hair", "beard"])
    if c["bh_made"] == "trim" and p.bh_worn == "auto" and c["bh_worn"] in ("beanie", "bandana"):
        c["bh_worn"] = "none"
    if c["bh_where"] == "two" and p.bh_view == "auto":
        c["bh_view"] = "side" if rng.random() < 0.5 else "quarter"
    if c["bh_where"] == "side" and not wide:
        c["bh_where"] = "middle"
    params.note(**c)
    st = L.st if L.stone not in ("rainbow",) else STONE["diamond"]
    lens = STONE[rng.choice(["ruby", "sapphire", "purple", "canary", "emerald"])] if L.stone in ("diamond", "black") and c["bh_glasses"] == "tint" else st
    cloth = rng.choice(["#17181F", "#B3122B", "#15409C", "#1C6B3C", "#5A1E9C", "#E9E6DF"])
    doc = _begin(W, H)
    glow = _behind(doc, rng, L.back, W, H, L)
    B = goldhead.Bust(c, L.mt, METAL, st, cloth, rng.getrandbits(20))
    if lens is not st:
        B.tinted(lens)
    left = c["bh_where"] == "side"
    if left:
        x = B.places(W / min(W, H), H / min(W, H))[0][0]
        a, b = (0.43, 0.975) if x < 0 else (0.025, 0.57)
        k = 0.5 + 0.5 * size()
        box = (W * a, H * (0.5 - 0.31 * k), W * b, H * (0.5 + 0.31 * k))
    else:
        m = min(W, H) / 2
        B.ax = W / 2 / m
        box = _box(W, H, 0.92 if H > 1.05 * W else 0.90, 0.31 if W > 1.05 * H else 0.23 * W / H + 0.10, 0.5 + B.word_at(H / 2 / m) * m / H)
    said = lines if len(lines) > 1 else lines[0].split() if left and 1 < len(lines[0].split()) < 4 else None
    for letters, h in _stack(rng, lines[0], L, box, said):
        _word(doc, rng, letters, L, h, W, H)
    _light(doc, glow)
    if SOLID.get():
        doc.bust = B
    else:
        head = Doc(W, H, "#000000")
        B.draw(head)
        h = max(q for _s, q in doc.lit)
        under = _join([off(s, 0.040 * min(q, 0.30 * min(W, H))) for s, q in doc.lit])      # the word stands clear of it
        head.add("Head", Shape(_to_path(under), fill=B.line, evenodd=True))
        at = [n for n, _q in doc.layers].index("Wall") + 1
        doc.layers.insert(at, ("Head", head.layer("Head")))
    _orbs(doc, rng, W, H)
    if not SOLID.get() and "none" != (p.fx_page if p.fx_page != "none" else p.fx_all):      # an effect on the page takes in all that stands before the wall, as in videos
        for name in ("Balls", "Head"):
            doc.layer("Wall").extend(next((q for n, q in doc.layers if n == name), []))
        doc.layers[:] = [q for q in doc.layers if q[0] not in ("Balls", "Head")]
    _sparkle(doc, L)
    _rain(doc, rng, W, H)
    more = {"off": [], "clear": ["glasses"]}.get(c["bh_glasses"], ["sunglasses"]) + [q for q in (B.worn,) if q != "none"] + ["chain"] * (B.chain != "none")
    kind = f"With a {'Pair of Metal Heads' if c['bh_where'] == 'two' else 'Crew of Three Metal Heads' if c['bh_where'] == 'crew' else 'Metal Head'}" + (" in Sunglasses" if "sunglasses" in more else "") + (" and a Crown" if B.worn == "crown" else "")
    return _tell("bling_head", L, "Custom Logo" if _own(rng) else " ".join(lines), kind, W, H, doc, ["head", "bust", "statue", "portrait", *more])


STYLES = {"bling_head": "Gold head behind the word", "bling_pour": "Purple drank: a cup pours over the word", "bling_diamond": "Diamonds in gold letters", "bling_glitter": "Glitter letters with a deep block", "bling_tour": "Tour shirt: three stacked lines", "bling_cover": "Mixtape cover title", "bling_chain": "Name on a chain", "bling_gold": "Polished gold, chrome and custom paint", "bling_medal": "Medallion on a chain", "bling_duo": "Album cover: two arches and a sign", "bling_sign": "Hazard signs, iced out", "bling_tags": "Dog tags on a chain", "bling_label": "Record label badge", "bling_plate": "Gold plate set with stones, raised letters", **blingwords.STYLES, **blingmore.STYLES, **japanart.STYLES}
GENERATORS = {"bling_head": bling_head, "bling_pour": bling_pour, "bling_diamond": bling_diamond, "bling_glitter": bling_glitter, "bling_tour": bling_tour, "bling_cover": bling_cover, "bling_chain": bling_chain, "bling_gold": bling_gold, "bling_medal": bling_medal, "bling_duo": bling_duo, "bling_sign": bling_sign, "bling_tags": bling_tags, "bling_label": bling_label, "bling_plate": plate.bling_plate, **blingwords.GENERATORS, **blingmore.GENERATORS, **japanart.GENERATORS}

from . import airbrush, holo      # noqa: E402  (it draws with what is above)
STYLES.update({**airbrush.STYLES, **{k: v for k, v in holo.STYLES.items() if k == "bling_holo"}})
GENERATORS.update({**airbrush.GENERATORS, "bling_holo": holo.GENERATORS["bling_holo"]})
OPTIONS += (airbrush.OPTIONS, holo.OPTIONS)
