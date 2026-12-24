"""One thing, its name in big type and nothing else (own designs), in the way of vsg/flagposter:
  type_poster - an alien, a clown, a fruit, an animal, a snack in square grain with its name"""
from . import figures3, figures4, wire
from .core import luminance
from .geoart import _out
from .geoart53 import MAKER, NAMES, RAMP, SPIN, _far, _halo, _main, _suit, seen, tone_groups
from .grain import rects

SAY = {"cult": "ALIEN", "bot": "TOYS AND SPACE", "clown": "CLOWN", "fruit": "FRUIT", "beast": "ANIMAL", "snack": "SNACK"}
#       a word for each: short, and what it is
WORD = {"grey": "ALIEN", "peace": "PEACE", "ufo": "UFO", "camera": "CAMERA", "dish": "SIGNAL", "brain": "BRAIN", "skull": "SKULL", "wave": "HELLO", "rock": "ROCK ON", "shades": "COOL", "phones": "LOUD", "cat": "CAT PERSON", "cowboy": "COWBOY", "king": "KING", "astro": "ASTRONAUT", "bloom": "BLOOM", "wizard": "WIZARD", "boombox": "BOOMBOX", "treat": "ICE CREAM", "suit": "MANAGER", "zen": "CALM", "pilot": "PILOT",
        "boxbot": "ROBOT", "rocket": "ROCKET", "raygun": "RAY GUN", "astronaut": "ASTRONAUT", "screen": "SCREEN TIME",
        "cone": "CLOWN", "puffs": "CLOWN", "afro": "CLOWN", "top": "SHOWTIME", "retro": "HA HA HA", "melt": "MELTDOWN", "sliced": "SLICED", "mohawk": "PUNK",
        "apple": "APPLE", "banana": "BANANA", "strawberry": "STRAWBERRY", "cherries": "CHERRY", "grapes": "GRAPES", "pineapple": "PINEAPPLE", "orange": "ORANGE", "melon": "MELON", "avocado": "AVOCADO", "lemon": "LEMON", "peach": "PEACH",
        "frog": "FROG", "duck": "DUCK", "snail": "SLOW", "octopus": "OCTOPUS", "fish": "FISH", "cat_": "CAT", "rabbit": "RABBIT", "dino": "DINO", "whale": "WHALE", "bird": "BIRD", "pig": "PIG",
        "burger": "BURGER", "donut": "DONUT", "hotdog": "HOT DOG", "cupcake": "CUPCAKE", "coffee": "COFFEE", "sushi": "SUSHI", "pop": "ICE POP", "fries": "FRIES", "pizza": "PIZZA"}
KINDS = {"cult": ["grey", "peace", "ufo", "wave", "rock", "shades", "phones", "cat", "cowboy", "king", "astro", "bloom", "wizard", "boombox", "treat", "suit", "zen", "pilot", "brain", "camera"], "bot": ["boxbot", "rocket", "raygun", "astronaut"],
         "clown": ["cone", "puffs", "afro", "top", "retro", "melt", "sliced", "mohawk"], "fruit": ["apple", "banana", "strawberry", "cherries", "grapes", "pineapple", "orange", "melon", "avocado", "lemon", "peach"],
         "beast": ["frog", "duck", "snail", "octopus", "fish", "cat", "rabbit", "dino", "whale", "bird", "pig"], "snack": ["cone", "burger", "donut", "hotdog", "cupcake", "coffee", "sushi", "pop", "fries", "pizza"]}
LINE = {"cult": ["NOT FROM HERE", "HERE TO VISIT"], "bot": ["BATTERIES NOT INCLUDED", "READY TO GO"], "clown": ["ONE NIGHT ONLY", "NO REFUNDS"], "fruit": ["PICKED TODAY", "VERY RIPE"], "beast": ["DO NOT FEED", "ONE OF A KIND"], "snack": ["MADE TO ORDER", "SERVES ONE"]}


def peek():
    """What each one shows, for the search."""
    return {(g, k): f"{NAMES[g][k]} {SAY[g]}" for g, K in KINDS.items() for k in K}


def type_poster(rng, W, H, pal=None):
    from .flagposter import LAYS, Board, layout                               # here, as the flags lean on this family of styles themselves
    ch = rng.choice
    from .params import subject
    group, kind = subject(getattr(rng, "seed_no", None) or rng.randrange(10 ** 7), peek())
    word = {("beast", "cat"): "CAT", ("snack", "cone"): "ICE CREAM"}.get((group, kind)) or WORD[kind]
    nets, view = MAKER[group][0](kind, rng)
    R = dict(RAMP)
    q = _suit(rng)
    R.update({k: q[k] for k in ("skin", "sleeve", "cuff")})
    m = min(W, H)
    cell = m / ch([190, 220, 240])
    # what it is made of settles the paper
    if kind in SPIN and group != "clown" and hasattr(nets, "mats"):
        nets.spin = True
    main = _main(seen(nets, view, [0, 0, m, m], m / 60), nets, R)
    P = [("#E9E6DC", "#141316"), ("#D8DAD6", "#141316"), ("#F0E9DA", "#141316"), ("#0F0E13", "#F1EFE6")] + [(c, "#141316") for c in ("#FFCB1E", "#FF9AC4", "#8FDDF2", "#FF7A3A", "#B8A2FF", "#8AE0B0")] + [("#2A4FE0", "#FFF6E0"), ("#D8322E", "#FFF2DC")]
    P = [c for c in P if all(_far(c[0], k) > 0.45 for k in main)] or P[:3]
    paper, ink = ch(P)
    o = Board(rng, W, H, paper, ink)
    bust = group == "clown" or (group == "cult" and kind in figures3.BUSTS) or (group == "luck" and kind in figures4.BUSTS)
    dark = "#140D38"

    def place(x0, y0, x1, y1):
        x0, x1 = max(x0, o.M * 0.4), min(x1, W - o.M * 0.4)
        s = min(x1 - x0, (y1 - y0) * 1.02)
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        if bust:                                                              # it stands on the lower edge of the page
            s = min(x1 - x0, H - y0)
            box = [x - s / 2, H - s * 0.985, x + s / 2, H + s * 0.015]
        else:
            box = [x - s / 2, y - s / 2, x + s / 2, y + s / 2]
        S = wire.scan(nets, view, box, cell)
        p = o.p
        p.put(rects(list(_halo(S, 4)), cell), paper)
        p.put(rects(list(_halo(S, 1)), cell), dark if luminance(paper) > 0.1 else "#3A3560")
        tone_groups(p.put, S, nets, cell, dark, None, 1, R)
    lays = LAYS
    if bust:
        lays = ["steps", "sides", "end", "corner", "bars"]
    lay = ch(lays)
    if bust and lay in ("corner", "bars"):                                    # their word must be the upper one
        rr = o.rng
        for _ in range(12):
            st = rr.getstate()
            if (rr.random() < 0.5) if lay == "corner" else (rr.choice([0, 1]) == 0):
                rr.setstate(st)
                break
    layout(o, lay, word, place)
    n = NAMES[group][kind]
    a, b = [f"NO {rng.randrange(1, 100):02d}", SAY[group], ch(LINE[group])], [" / ".join(c.upper() for c in main[:2]), "DITHERED", "SQUARE GRAIN"]
    o.rows(a, b if not bust else a[:0])
    title = ch([f"Dithered 3D {n} With Big Bold Typography, Minimal Poster Design, Retro Pixel Shading", f"{n} Poster With Heavy Lettering, Colorful Bitmap Dither, Modern Brutalist Graphic"])
    inf = _out("type_poster", f"{n} typography poster", title, [f"{n} Typography Poster", f"Dithered {n} Print"], f"{n} in square grain with its name in heavy type.", [n.lower(), SAY[group].lower(), "typography", "poster", "minimal", "dither", "pixel", "3d", "brutalist", "retro", "bitmap", "modern"], [paper, ink] + main[:2], paper)
    inf["tags"] = [t for t in inf["tags"] if t not in ("abstract", "geometric", "background", "modern art")]
    inf["own_page"] = True
    return o.p.doc, inf


STYLES = {"type_poster": "One thing and big type poster (dithered)"}
GENERATORS = {"type_poster": type_poster}
