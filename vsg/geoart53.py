"""Figures of many colours in square grain (own designs):
  echo_clowns, echo_fruit, echo_beasts, echo_snacks, echo_eyes, echo_hands
                - one figure with words, rings, rays or a disc behind it
  figure_panels - a grid of bright panels, a figure in each
  figure_crowd  - the whole page full of them"""
import math

from . import figures, figures2, figures3, figures4, handpose, params, wire
from .core import luminance
from .geoart import AND, _clip, _out, _polys
from .geoart5 import _off
from .geoart16 import _colors
from .geoart51 import Page
from .geoart52 import _back, _smooth
from .grain import level, rects
from .retro3d import seal

#        dark, middle, light (the darkest step is shared)
RAMP = {"white": ("#8F96C8", "#E4E6F2", "#FFFFFF"), "cream": ("#D89A62", "#F8DDB0", "#FFF9E8"), "butter": ("#C8A83A", "#F2E48A", "#FFFBD0"), "red": ("#A0122E", "#EE2E34", "#FF9A7A"), "orange": ("#C2401A", "#FF8A1E", "#FFD27A"), "yellow": ("#D87A12", "#FFCB1E", "#FFF6A0"), "lime": ("#3F8F2A", "#9ADF3A", "#F0FF9A"), "green": ("#0F5F4A", "#1FA85A", "#8AF08A"), "mint": ("#2F9A94", "#8AE8CC", "#EAFFF4"),
        "blue": ("#1F3FB8", "#2F8FF5", "#9AE4FF"), "purple": ("#4A1F9A", "#9A4AF0", "#E4B0FF"), "pink": ("#C8246A", "#FF7AB4", "#FFD4E4"), "peach": ("#D8503A", "#FFA06A", "#FFE0A8"), "brown": ("#4A1F1E", "#94502E", "#E0A060"), "wafer": ("#B0622A", "#EFB25A", "#FFE8A8"), "black": ("#1A1438", "#2E2858", "#7A74B8"), "steel": ("#5468A0", "#B0C2E2", "#FFFFFF"), "grey": ("#5A6080", "#A0A6BE", "#E8EAF4"), "lid": ("#C8246A", "#FF7AB4", "#FFD4E4")}
RAMP["void"] = ("#0B0820", "#1A1536", "#4A4470")
RAMP["acid"] = ("#6A9A0A", "#D4F21E", "#FCFFB0")
RAMP["skin"] = RAMP["pink"]
RAMP["sleeve"] = RAMP["blue"]
RAMP["cuff"] = RAMP["white"]
RAMP["thing"] = RAMP["yellow"]


def tone_groups(put, S, nets, cell, dark, rim, lamp=1, ramps=None):
    """Lay the thing down, every colour in its own shades."""
    from .grain import level, rects
    T = wire.lit(S, (-0.55 * lamp, 0.65, 0.55))
    R = ramps or RAMP
    G = {}
    for k, o in S.items():
        m = nets.mats[o[2]]
        if callable(m):
            m = m(min(1.0, max(0.0, o[3])), o[4] % 1.0 if o[4] != 1.0 else 1.0)
        G.setdefault(m, {})[k] = T[k]
    put(rects(list(S), cell), dark)
    for m, t in G.items():
        wire.grain(put, t, cell, [dark] + list(R[m]), 1.1, 0.04)
    if rim:
        L = wire.lit(S, (0.95 * lamp, -0.15, -0.12))
        Q = [k for k, t in L.items() if T[k] < 0.5 and (t - 0.4) * 1.7 > level(*k)]
        if Q:
            put(rects(Q, cell), rim)


#         paper, ink for the type, second paper tone (in the grain), second lamp
GROUND = [("#FFCB1E", "#1A1040", "#FF8A2E", "#4FD0FF"), ("#FF6A3A", "#24081A", "#FFB43A", "#5A7BFF"), ("#F4EEE0", "#17131F", "#FFC8A0", "#3A8BFF"), ("#130F2A", "#F6F0FF", "#4A2AA8", "#FF5AB0"), ("#2A5FE8", "#FFF6E0", "#6AC0FF", "#FF7AD0"), ("#FF9AC4", "#3A0A34", "#FFD8E4", "#4F7BFF"), ("#0F3A38", "#C8FFE8", "#1F8A7A", "#FF9A4A"),
          ("#C8F04A", "#10201A", "#7AD84A", "#FF4FA8"), ("#B8A2FF", "#1E0F4A", "#E4D4FF", "#3FE0E8"), ("#8FDDF2", "#0F2050", "#D8F6FF", "#FF7AA8"), ("#E8323A", "#FFF0DA", "#FF8A5A", "#FFD23A"), ("#FFFFFF", "#141A5A", "#C8DCFF", "#FF5AA0"), ("#7A3FE8", "#FFF2C8", "#B88AFF", "#4FF0D0"), ("#17171C", "#FFD23A", "#3A3A48", "#4F8BFF")]
LUCKY = [("#FFC81E", "#0E3B22", "#FFE27A", "#FF8A3A"), ("#FFF4DC", "#0E4A2A", "#FFD9A0", "#FF9A3A"), ("#0C2E1E", "#FFE9B0", "#1E6A42", "#FFC83A"), ("#FF8A2E", "#0E2E1C", "#FFC07A", "#FFF0A0"), ("#FF9AC4", "#0E3B22", "#FFD0E4", "#FFE04A"), ("#C8B8FF", "#143A24", "#E8E0FF", "#FFC83A"), ("#FFFFFF", "#0F5A32", "#D0F0DC", "#FFB02E"), ("#101418", "#7AF09A", "#1E4A34", "#FFD23A"), ("#8FDDF2", "#0B3A2A", "#D8F6FF", "#FFD23A")]
LOVELY = [("#FF5A8A", "#4A0620", "#FFA8C0", "#FFD23A"), ("#E8263A", "#FFF0E4", "#FF7A7A", "#FFB0D0"), ("#FFC4D6", "#A80F3A", "#FFE6EC", "#7A5BFF"), ("#FFF1E4", "#C2122E", "#FFCFCF", "#FF5A9A"), ("#6A1F9A", "#FFD8EC", "#A84AD0", "#FF7AB0"), ("#2A0A2A", "#FF8AB8", "#6A1A4A", "#FF5A5A"), ("#8AD8E8", "#8A0F3A", "#CFF4F6", "#FF6A9A"), ("#FFD9A0", "#A8163A", "#FFF0D0", "#FF5A8A"), ("#8A0F2A", "#FFE4D8", "#C2324A", "#FF9AC0")]
WORDS = {"luck": [("LUCKY", "YOU"), ("PURE", "LUCK"), ("GO", "GREEN"), ("GOLD", "AHEAD"), ("FEELING", "LUCKY"), ("PINCH", "PROOF"), ("GOOD LUCK", "HAVE FUN"), ("LUCK OF", "THE DRAW"), ("STAY", "LUCKY"), ("SHAMROCK", "AND ROLL")],
         "cult": [("THEY ARE", "HERE"), ("DO NOT", "LOOK UP"), ("WAKE UP", "WAKE UP"), ("IT SEES", "YOU"), ("NOT FROM", "HERE"), ("WE COME", "IN PIECES"), ("TRUST NO", "SIGNAL"), ("OPEN YOUR", "EYES"), ("HELLO", "HUMAN"), ("TAKE ME", "HOME")],
         "love": [("LOVE YOU", "MORE"), ("BE MINE", "PLEASE"), ("WHOLE HEART", "NO HALVES"), ("CRAZY", "IN LOVE"), ("XOXO", "XOXO"), ("MWAH", "MWAH"), ("LOVE LOUD", "LOVE HARD"), ("HELLO", "LOVER"), ("TRUE LOVE", "NO JOKE"), ("SWEET", "HEART")],
         "bot": [("BEEP", "BOOP"), ("ERROR", "NOT FOUND"), ("HELLO EARTH", "HELLO MARS"), ("OUTER SPACE", "INNER PEACE"), ("NO SIGNAL", "ALL NOISE"), ("FAR OUT", "OUT THERE"), ("NOT HUMAN", "NOT SORRY"), ("STAY WEIRD", "STAY WIRED"), ("TAKE ME", "WITH YOU")],
         "clown": [("CLOWN TIME", "ALL THE TIME"), ("CIRCUS", "EVERY DAY"), ("BIG LAUGH", "SMALL CAR"), ("NOT FUNNY", "VERY FUNNY"), ("HA HA HA", "HO HO HO"), ("CLOWN TOWN", "ALL WELCOME"), ("JUST KIDDING", "MAYBE NOT")],
         "fruit": [("FRESH FRUIT", "EVERY DAY"), ("EXTRA JUICY", "VERY RIPE"), ("SWEET", "SOUR"), ("PICK ME", "PEEL ME"), ("GOOD FRUIT", "BAD APPLES"), ("SUMMER", "ALL YEAR"), ("EAT COLOR", "FEEL GOOD")],
         "beast": [("GOOD BOY", "WILD THING"), ("STAY WILD", "STAY WEIRD"), ("BIG EYES", "SMALL BRAIN"), ("PARTY", "ANIMAL"), ("HELLO YOU", "HELLO ME"), ("VERY CUTE", "VERY STRONG"), ("NO THOUGHTS", "JUST VIBES")],
         "snack": [("EXTRA CHEESE", "NO REGRETS"), ("LATE NIGHT", "SNACK CLUB"), ("SO HUNGRY", "SO HAPPY"), ("ONE MORE", "BITE"), ("FREE LUNCH", "EVERY DAY"), ("TREAT", "YOURSELF"), ("HOT NOW", "GONE SOON")],
         "eyes": [("LOOK AT ME", "LOOKING AT YOU"), ("EYES OPEN", "MIND OPEN"), ("SEEN", "UNSEEN"), ("LOOK AGAIN", "LOOK CLOSER"), ("WIDE AWAKE", "ALL NIGHT"), ("I SEE YOU", "HELLO")],
         "hand": [("HANDS UP", "HEADS UP"), ("HIGH FIVE", "WELL DONE"), ("GOOD WORK", "GOOD LUCK"), ("PEACE", "AND QUIET"), ("HELLO", "GOODBYE"), ("YES YES", "NO NO"), ("HOLD ON", "LET GO")]}
NAMES = {"luck": {"clover": "Shamrock", "four": "Four Leaf Clover", "hat": "Leprechaun Hat", "pot": "Pot Of Gold", "shoe": "Lucky Horseshoe", "coin": "Lucky Gold Coins", "mug": "Green Mug With Foam", "rainbow": "Rainbow And Pot Of Gold", "sprite": "Leprechaun", "alien": "Alien In A Leprechaun Hat", "boot": "Leprechaun Boot With Clovers"},
         "cult": {"grey": "Green Alien", "peace": "Alien Peace Sign", "hood": "Hooded Alien", "trio": "Three Aliens", "pyramid": "All Seeing Pyramid", "foil": "Tin Foil Hat Head", "dish": "Satellite Dish", "camera": "Surveillance Camera", "eyehand": "Hand With An Eye", "slab": "Alien Monolith", "moon": "Moon With A Door", "ufo": "Flying Saucer", "brain": "Brain In A Jar", "skull": "Skull", "screen": "TV Head Man", "wave": "Waving Alien", "rock": "Alien Rock Horns", "shades": "Cool Alien In Sunglasses", "phones": "Alien In Headphones", "suit": "Alien In A Suit", "pilot": "Alien In A Flying Saucer", "zen": "Meditating Alien", "jar": "Alien In A Jar", "treat": "Alien With Ice Cream", "cat": "Alien Holding A Cat", "beanie": "Alien In A Propeller Hat", "scarf": "Alien In A Scarf", "cowboy": "Cowboy Alien", "king": "Alien King", "astro": "Alien Astronaut", "santa": "Christmas Alien In Santa Hat", "bloom": "Alien With A Flower", "wizard": "Alien Wizard", "triclops": "Three Eyed Alien", "boombox": "Alien With Boombox"},
         "love": {"heart": "Walking Heart", "melt": "Melting Heart", "arrow": "Heart With Arrow", "rose": "Red Rose", "candy": "Candy Hearts", "bear": "Teddy Bear With Heart", "pet": "Cute Pet With Heart", "clown": "Clown With Heart Nose", "hand": "Hand Holding A Heart", "letter": "Love Letter", "box": "Box Of Chocolates", "ring": "Diamond Ring", "balloons": "Heart Balloons", "lips": "Glossy Lips", "potion": "Love Potion"},
         "bot": {"boxbot": "Retro Toy Robot", "dome": "One Wheel Robot", "alien": "Alien", "ufo": "Flying Saucer", "astronaut": "Astronaut", "skull": "Skull", "skullmelt": "Dripping Skull", "rocket": "Rocket", "raygun": "Toy Ray Gun", "brain": "Brain In A Jar", "screen": "TV Head Man"},
         "clown": {"cone": "Clown In A Cone Hat", "puffs": "Clown With Hair Puffs", "afro": "Curly Haired Clown", "top": "Clown In A Top Hat", "retro": "Retro Cartoon Eyed Clown", "melt": "Melting Clown", "sliced": "Sliced Clown", "mohawk": "Mohawk Clown", "rings": "Clown With Orbit Rings"},
         "fruit": {"apple": "Apple", "banana": "Bananas", "strawberry": "Strawberry", "cherries": "Cherries", "grapes": "Grapes", "pineapple": "Pineapple", "orange": "Orange Half", "melon": "Watermelon Slice", "avocado": "Avocado Half", "lemon": "Lemon Half", "peach": "Peach", "bowl": "Fruit Bowl"},
         "beast": {"frog": "Frog", "duck": "Rubber Duck", "snail": "Snail", "octopus": "Octopus", "fish": "Striped Fish", "cat": "Cat", "rabbit": "Rabbit", "snake": "Striped Snake", "dino": "Dinosaur", "whale": "Whale", "bird": "Bird", "pig": "Pig"},
         "snack": {"cone": "Ice Cream Cone", "burger": "Burger", "donut": "Donut", "hotdog": "Hot Dog", "cupcake": "Cupcake", "coffee": "Coffee Cup", "sushi": "Sushi", "pop": "Melting Ice Pop", "fries": "French Fries", "pizza": "Dripping Pizza Slice"},
         "eyes": {"ball": "Giant Eye", "cluster": "Eyeball Cluster", "flower": "Eye Flower", "ringed": "Eye Planet", "stalks": "Many Eyed Monster", "tower": "Eyeball Tower", "snail": "Snail With Big Eyes", "mush": "Eyeball Mushrooms", "heart": "Walking Heart With An Eye", "hand": "Hand With An Eye", "cactus": "Cactus With Eyes"},
         "hand": {"open": "Open Hand", "peace": "Peace Sign Hand", "point": "Pointing Hand", "rock": "Rock Horns Hand", "ok": "OK Hand", "thumb": "Thumbs Up Hand", "hold": "Hand Holding A Ball", "count": "Three Fingers Hand", "call": "Hang Loose Hand", "love": "I Love You Sign Hand", "vulcan": "Split Finger Salute Hand", "fist": "Raised Fist"}}
MAKER = {"luck": (figures4.luck, figures4.LUCK), "cult": (figures3.cult, tuple(figures3.CULT) + figures3.FOLK * 2), "love": (figures2.love, figures2.LOVES), "bot": (figures2.bot, figures2.BOTS), "clown": (figures.clown, figures.CLOWNS), "fruit": (figures.fruit, figures.FRUIT), "beast": (figures.beast, figures.BEASTS), "snack": (figures.snack, figures.SNACKS), "eyes": (figures.eyes, figures.EYES), "hand": (wire.hand, wire.HANDS)}


def _rgb(c):
    return [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def _far(a, b):
    return math.dist(_rgb(a), _rgb(b))


def _suit(rng):
    """Skin and sleeve colours for hands: any colour but a plain one."""
    skin = rng.choice(["pink", "yellow", "purple", "blue", "orange", "mint", "white", "red", "lime", "cream", "brown"])
    sleeve = rng.choice([c for c in ("blue", "red", "yellow", "green", "purple", "orange", "pink", "black") if c != skin])
    R = dict(RAMP)
    R.update(skin=RAMP[skin], sleeve=RAMP[sleeve], cuff=RAMP[rng.choice([c for c in ("white", "yellow", "red", "mint") if c not in (skin, sleeve)])], thing=RAMP[rng.choice([c for c in ("yellow", "red", "blue", "lime") if c not in (skin, sleeve)])])
    return R


def _main(S, nets, R):
    """The colours that fill most of it."""
    n = {}
    for i, o in enumerate(S.values()):
        if i % 7 == 0:
            m = nets.mats[o[2]]
            m = m(min(1.0, max(0.0, o[3])), min(1.0, o[4])) if callable(m) else m
            n[m] = n.get(m, 0) + 1
    t = sum(n.values())
    return [R[m][1] for m, q in n.items() if q > 0.2 * t] or [R[max(n, key=n.get)][1]]


def _ground(rng, main, sets=None):
    """A page colour that the figure stands out from."""
    sets = sets or GROUND
    g = _colors(rng, sets)
    if min(_far(g[0], c) for c in main) > 0.5:
        return g
    L = [q for q in sets if abs(luminance(q[0]) - luminance(g[0])) < 0.45 and min(_far(q[0], c) for c in main) > 0.5]
    return rng.choice(L or sorted(sets, key=lambda q: -min(_far(q[0], c) for c in main))[:3])


def _halo(S, n):
    R = range(-n, n + 1)
    D = [(a, b) for a in R for b in R if a * a + b * b <= (n + 0.4) ** 2]
    return {(x + a, y + b) for x, y in S for a, b in D}


SPIN = {"ufo", "strawberry", "pineapple", "cherries", "grapes", "apple", "peach", "donut", "burger", "boxbot", "rocket", "cone", "cupcake", "coffee", "duck", "pyramid", "mug", "pot", "hat"}      # these have a back


def seen(nets, view, box, cell):
    """What the still picture shows: colours are chosen from it, so that they don't change while the thing turns."""
    from . import anim
    with anim.still():
        return wire.scan(nets, view, box, cell)


def _one(rng, W, H, group):
    v, ch = rng.uniform, rng.choice
    fn, kinds = MAKER[group]
    more = wire.SIGNS if group == "hand" else ()
    kind = params.asked("fig_kind", ch(kinds + more if handpose.late() else kinds), kinds + more)
    nets, view = fn(kind, rng)
    if kind in SPIN and group != "clown" and hasattr(nets, "mats"):
        nets.spin = True
    m = min(W, H)
    wide = W > H * 1.2
    cell = m / ch([150, 180, 210, 240])
    R = _suit(rng) if group == "hand" else dict(RAMP)
    if group != "hand":
        s_ = _suit(rng)
        R.update({k: s_[k] for k in ("skin", "sleeve", "cuff")})
        R["lid"] = RAMP[ch(["pink", "purple", "blue", "green", "peach"])]
    s = m * v(0.86, 0.94)

    typed = bool((params.get().word or "").strip())
    how = ch(["type"] * 5 + ([] if typed else ["rings", "rings", "disc", "rays"]))
    x = W * (ch([0.5, 0.5, 0.35, 0.65]) if wide and how == "type" else 0.5)
    x = min(W - s / 2 - m * 0.03, max(s / 2 + m * 0.03, x)) if s < W * 0.94 else W / 2
    y = H * 0.5
    box = [x - s / 2, y - s / 2, x + s / 2, y + s / 2]
    if group == "clown" or (group == "cult" and kind in figures3.BUSTS) or (group == "luck" and kind in figures4.BUSTS):                                                      # a bust: it stands on the lower edge
        h = min(H * 0.95, m * 1.12)
        box = [x - h / 2, H - h * 0.985, x + h / 2, H + h * 0.02]
    elif group == "hand" and kind not in ("thumb",):
        h = min(H * 0.98, m * 1.15)
        box = [x - h / 2, H - h * 0.97, x + h / 2, H + h * 0.05]
    from . import anim
    S = wire.scan(nets, view, box, cell)
    looks = _main(S if anim.t() is None else seen(nets, view, box, cell), nets, R)
    paper, ink, tone, rim = _ground(rng, looks, LOVELY if group == "love" else LUCKY if group == "luck" else None)
    p = Page(W, H, paper, ink)
    a = ""
    if how == "type":
        from .geoart51 import _say
        a, b = _say(rng) if typed else ch(WORDS[group])
        lay = ch(["rows", "rows", "giant", "giant", "columns", "slant", "rings"])
        if group in ("cult", "luck") and lay == "giant" and not typed:                  # great letters have room for two words: ones that stand alone
            a = b = ch(["LUCKY YOU", "PURE LUCK", "GO GREEN", "GOLD AHEAD", "PINCH PROOF"] if group == "luck" else ["WAKE UP", "THEY KNOW", "HELLO HUMAN", "LOOK UP", "STAY WEIRD", "FAR OUT", "NOT HUMAN", "TAKE ME", "GOOD GRAVY", "STILL HERE"])
        _back(p, rng, a, b, lay)
    elif how == "disc":                                                       # a disc and a floor, both sinking into the page
        r = m * v(0.4, 0.46) * (1 + 0.035 * anim.wave(anim.per_loop(4)))
        G = [(i, j) for j in range(int(H / cell) + 1) for i in range(int(W / cell) + 1) if (math.hypot((i + 0.5) * cell - x, (j + 0.5) * cell - H * 0.47) < r and 1.15 - ((j + 0.5) * cell - H * 0.47 + r) / (2 * r) * 1.15 > level(i, j))]
        p.put(rects(G, cell), tone)
        more = rng.random() < 0.5
        if anim.t() is not None:                                              # rings leave it one after another and get thinner on their way
            for i in range(6):
                q = ((i + anim.t() * anim.per_loop(9) * (6 if anim.seconds() > 9 else 3)) % 6) / 6
                p.ring(x, H * 0.47, r * (1.0 + 1.5 * q), r * (1.0 + 1.5 * q), m * 0.011 * (1 - q) ** 0.8 * min(1, q * 12), tone)
        elif more:
            for q in (1.12, 1.24, 1.36):
                p.ring(x, H * 0.47, r * q, r * q, m * 0.006, tone)
    elif how == "rays":
        n = ch([12, 16, 20])
        L = []
        o_ = v(0, 1) + (0.0 if anim.t() is None else anim.t() * anim.per_loop(3.5))             # they turn
        far = math.hypot(W, H)
        for i in range(n):
            t0, t1 = (i + o_) * math.tau / n, (i + 0.5 + o_) * math.tau / n
            L.append([(x, y), (x + far * math.cos(t0), y + far * math.sin(t0)), (x + far * math.cos(t1), y + far * math.sin(t1))])
        P = _clip(_polys(L), p.page, AND)
        from .grain import paint
        from .geoart12 import Kit
        k = Kit(p.doc, "Art", ink)
        k.frame(0, 0, 1, p.page)
        paint(k, p.page, P, [paper, tone], lambda X, Y: math.hypot(X - x, Y - y) / (0.55 * far) * 0.8 + 0.25, cell)
    else:                                                                     # its outline, again and again
        O = _smooth(rects(list(S if anim.t() is None else seen(nets, view, box, cell)), cell), cell)
        band = [tone, rim, paper] if rng.random() < 0.5 else [paper, tone]
        g = m * v(0.045, 0.075)
        run = 0.0 if anim.t() is None else (anim.t() * anim.per_loop(1.6 * len(band))) % 1.0 * len(band)                     # they flow outwards
        for i in range(int(math.hypot(W, H) * 0.7 / g) + 1, 0 if not run else -len(band), -1):
            import pyclipper as pc
            z = i + run
            if z <= 0.02:
                continue
            P = _off([r for r in O if pc.Orientation(r)] or O, z * g * (0.8 + 0.02 * z), pc.JT_ROUND)
            p.put(P, band[i % len(band)])
            p.hollow(P, m * 0.0028, ink if luminance(ink) < luminance(paper) else "#140D38")
    dark = "#140D38"
    E = _halo(S, 2)
    edge = dark if luminance(paper) > 0.3 or how in ("rings", "rays", "disc") else paper
    if how == "type":
        p.put(rects(list(_halo(S, 4)), cell), paper)
    p.put(rects(list(E if edge == dark else S), cell), edge)
    tone_groups(p.put, S, nets, cell, dark, rim if rng.random() < 0.6 else None, 1, R)
    seal(p.doc, W, H)
    return p, kind, a, how, [paper, tone, ink] + looks[:2], paper


TEXT = {"luck": ("echo_luck", "st patricks day", "St Patrick's Day"), "cult": ("echo_aliens", "alien", "UFO And Alien"), "love": ("echo_love", "valentines day", "Valentine's Day"), "bot": ("echo_bots", "sci fi", "Sci Fi"), "clown": ("echo_clowns", "clown", "Circus"), "fruit": ("echo_fruit", "fruit", "Food"), "beast": ("echo_beasts", "animal", "Cute Animal"), "snack": ("echo_snacks", "food", "Snack"), "eyes": ("echo_eyes", "eye", "Surreal"), "hand": ("echo_hands", "hand", "Hand Gesture")}
BACK = {"rings": "With Echo Outlines", "disc": "On A Dithered Disc", "rays": "With Dithered Rays"}


def _finish(group, got):
    p, kind, a, how, cols, bg = got
    key, word, sort = TEXT[group]
    nm = NAMES[group][kind]
    what = f"Over Bold {a.title()} Typography" if a else BACK[how]
    title = f"Dithered 3D {nm} {what}, Colorful Pixel Grain Shading, Retro Bitmap {sort} Poster Art, Y2K Graphic Design"
    return p.doc, _out(key, f"Dithered 3D {nm}", title, [f"Dithered {nm} Poster", f"Retro Pixel {nm}", f"{sort} Bitmap Art"], f"{nm} shaded in small squares in many colours.", [word, nm.lower(), "dither", "pixel", "3d", "retro", "bitmap", "poster", "colorful"] + (["typography"] if a else ["pop art"]), cols, bg)


def echo_love(rng, W, H, pal=None):
    doc, info = _finish("love", _one(rng, W, H, "love"))
    info["tags"] = ["valentine", "love", "heart", "romantic"] + info["tags"]
    return doc, info


def echo_aliens(rng, W, H, pal=None):
    return _finish("cult", _one(rng, W, H, "cult"))


def echo_bots(rng, W, H, pal=None):
    return _finish("bot", _one(rng, W, H, "bot"))


def echo_clowns(rng, W, H, pal=None):
    return _finish("clown", _one(rng, W, H, "clown"))


def echo_fruit(rng, W, H, pal=None):
    return _finish("fruit", _one(rng, W, H, "fruit"))


def echo_beasts(rng, W, H, pal=None):
    return _finish("beast", _one(rng, W, H, "beast"))


def echo_snacks(rng, W, H, pal=None):
    return _finish("snack", _one(rng, W, H, "snack"))


def echo_eyes(rng, W, H, pal=None):
    return _finish("eyes", _one(rng, W, H, "eyes"))


def echo_hands(rng, W, H, pal=None):
    return _finish("hand", _one(rng, W, H, "hand"))


GROUPS = {"clown": "Clowns", "fruit": "Fruit", "beast": "Animals", "snack": "Snacks", "eyes": "Eyes", "hand": "Hands", "bot": "Robots and skulls", "cult": "Aliens and UFOs", "mix": "A mix"}
PLURAL = {"luck": "Lucky Charms", "cult": "Aliens And UFOs", "love": "Valentines", "bot": "Robots And Aliens", "clown": "Clowns", "fruit": "Fruit", "beast": "Animals", "snack": "Snacks", "eyes": "Eyes", "hand": "Hands", "mix": "Toys"}


def _bag(rng, group, n):
    """n figures, no two alike while there are others."""
    out = []
    while len(out) < n:
        if group == "mix":
            L = [(g, k) for g, (_f, K) in MAKER.items() if g not in ("love", "luck") for k in rng.sample(sorted(set(K)), min(3, len(set(K))))]
        else:
            L = [(group, k) for k in sorted(set(MAKER[group][1] + (wire.SIGNS if group == "hand" and handpose.late() else ())))]
        rng.shuffle(L)
        out += L
    return out[:n]


def _dress(rng, g):
    R = _suit(rng)
    R["lid"] = RAMP[rng.choice(["pink", "purple", "blue", "green", "peach"])]
    return R


def figure_panels(rng, W, H, pal=None, group=None):
    from . import anim
    v, ch = rng.uniform, rng.choice
    r = W / H
    nx, ny = ch([(3, 1) if group == "cult" else (3, 2), (3, 2), (4, 2), (3, 2), (4, 2)] if r > 1.2 and group in ("cult", "luck") else [(3, 2), (4, 2), (4, 3), (3, 1)] if r > 1.2 else [(2, 2), (3, 3)] if r > 0.8 else [(2, 3), (2, 4), (3, 5)])
    group = group or params.asked("fig_group", ch(["clown", "fruit", "beast", "snack", "eyes", "hand", "bot", "cult", "mix"]), GROUPS)
    sets = LOVELY if group == "love" else LUCKY if group == "luck" else GROUND
    first = _colors(rng, sets)
    p = Page(W, H, first[0], first[1])
    cw, chh = W / nx, H / ny
    s = min(cw, chh)
    cell = s / (110 if nx * ny < 7 else 90)
    gap = ch([0, 0, s * 0.045])
    if gap:
        p.box(0, 0, W, H, first[0])
    last = {}
    for q, (g, k) in enumerate(_bag(rng, group, nx * ny)):
        i, j = q % nx, q // nx
        x0, y0, x1, y1 = i * cw + gap * (1 if i == 0 else 0.5), j * chh + gap * (1 if j == 0 else 0.5), (i + 1) * cw - gap * (1 if i == nx - 1 else 0.5), (j + 1) * chh - gap * (1 if j == ny - 1 else 0.5)
        clip = _polys([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])
        nets, view = MAKER[g][0](k, rng)
        cx, cy, t = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0)
        box = [cx - t * 0.45, cy - t * 0.43, cx + t * 0.45, cy + t * 0.43]
        if g == "luck":
            box = [cx - t * 0.48, cy - t * 0.47, cx + t * 0.48, cy + t * 0.47]
        if g == "clown" or (g == "hand" and k != "thumb"):
            box = [cx - t * 0.5, y1 - t * 0.93, cx + t * 0.5, y1 + t * 0.03]
        elif g == "cult" and k in figures3.BUSTS or g == "luck" and k in figures4.BUSTS:                             # they stand on the edge, as large as the panel allows
            h = min(1.35 * (x1 - x0), 0.94 * (y1 - y0))
            box = [cx - h * 0.5, y1 - h * 0.985, cx + h * 0.5, y1 + h * 0.015]
        if k in SPIN and g != "clown" and hasattr(nets, "mats"):
            nets.spin = True
        S = wire.scan(nets, view, box, cell)
        R = _dress(rng, g)
        main = _main(S if anim.t() is None else seen(nets, view, box, cell), nets, R)
        L = [c for c in sets if min(_far(c[0], z) for z in main) > 0.5 and c[0] not in (last.get((i - 1, j)), last.get((i, j - 1)), first[0] if gap else None)]
        paper, _ink, tone, rim = ch(L or [c for c in sets if c[0] != last.get((i - 1, j))])
        last[(i, j)] = paper
        e = 0.0 if gap else 0.5
        p.box(x0, y0, x1 + e, y1 + e, paper)
        put = lambda P, c: p.put(_clip(P, clip, AND), c)
        if rng.random() < 0.75:
            rr, yy = t * v(0.37, 0.45) * (1 + 0.05 * anim.wave(anim.per_loop(3.5), q * 0.29)), cy
            G = [(a, b) for b in range(int((yy - rr) / cell), int((yy + rr) / cell) + 1) for a in range(int((cx - rr) / cell), int((cx + rr) / cell) + 1) if math.hypot((a + 0.5) * cell - cx, (b + 0.5) * cell - yy) < rr and 1.1 - ((b + 0.5) * cell - yy + rr) / (2 * rr) * 1.15 > level(a, b)]
            if G:
                put(rects(G, cell), tone)
        put(rects(list(_halo(S, 1)), cell), "#140D38")
        tone_groups(put, S, nets, cell, "#140D38", rim, 1, R)
    seal(p.doc, W, H)
    nm = PLURAL[group]
    title = f"Dithered 3D {nm} In Bright Color Panels, Retro Pixel Grain Pop Art Grid, Bitmap Shaded Collection, Colorful Y2K Graphic Poster"
    return p.doc, _out("figure_panels", f"Dithered {nm} Grid", title, [f"Pop Art {nm} Grid", f"Retro Pixel {nm}", "Dithered 3D Collection"], "Bright panels, each with a figure shaded in small squares.", ["pop art", "grid", nm.lower(), "dither", "pixel", "3d", "retro", "collection", "colorful", "bitmap"], list(last.values())[:4], first[0])


def figure_crowd(rng, W, H, pal=None, group=None):
    v, ch = rng.uniform, rng.choice
    group = group or params.asked("fig_group", ch(["clown", "fruit", "beast", "snack", "eyes", "hand", "bot", "cult", "mix", "mix"]), GROUPS)
    paper, ink, tone, rim = _colors(rng, LOVELY if group == "love" else LUCKY if group == "luck" else GROUND)
    p = Page(W, H, paper, ink)
    m = min(W, H)
    cell = math.sqrt(W * H) / ch([210, 235, 260])
    m = max(m, 0.62 * math.sqrt(W * H))
    # places: a few big ones, then smaller ones in the gaps
    big = m * v(0.2, 0.26)
    D = []
    for r, tries in ((big, 60), (big * 0.75, 200), (big * 0.55, 500), (big * 0.4, 1200), (big * 0.29, 1500)):
        for _ in range(tries):
            x, y = v(-0.03 * W, 1.03 * W), v(-0.03 * H, 1.03 * H)
            if all(math.hypot(x - a, y - b) > (r + c) * 0.84 for a, b, c in D):
                D.append((x, y, r))
    D = D[:80]
    from .grain import paint
    from .geoart12 import Kit
    k_ = Kit(p.doc, "Art", ink)
    k_.frame(0, 0, 1, p.page)
    paint(k_, p.page, p.page, [paper, tone], lambda X, Y: Y / H * 1.1 - 0.1, cell)
    kinds = _bag(rng, group, min(12, len(set(MAKER[group][1])) + 3 if group != "mix" else 12))
    bag = [kinds[i % len(kinds)] + (i % len(kinds),) for i in range(len(D))]
    made, seen = {}, {}                                                       # each is built once, looked at once a size, and put down often
    for (x, y, r), (g, k, n) in sorted(zip(D, bag), key=lambda t: t[0][1]):
        if n not in made:
            made[n] = MAKER[g][0](k, rng)
        nets, view = made[n]
        if (n, r) not in seen:
            seen[(n, r)] = wire.scan(nets, view, [-r, -r, r, r], cell, 1.0)
        a, b = round(x / cell), round(y / cell)
        S = {(i + a, j + b): o for (i, j), o in seen[(n, r)].items() if -4 < i + a < W / cell + 4 and -4 < j + b < H / cell + 4}
        if not S:
            continue
        R = _dress(rng, g)
        p.put(rects(list(_halo(S, 3)), cell), "#FFFFFF" if luminance(paper) < 0.75 else ink)
        p.put(rects(list(_halo(S, 1)), cell), "#140D38")
        tone_groups(p.put, S, nets, cell, "#140D38", None, 1, R)
    seal(p.doc, W, H)
    nm = PLURAL[group]
    title = f"Crowd Of Dithered 3D {nm}, Sticker Style Collage With Pixel Grain Shading, Colorful Retro Bitmap Background, Fun Y2K Pop Art"
    return p.doc, _out("figure_crowd", f"Crowd Of Dithered {nm}", title, [f"{nm} Sticker Collage", f"Retro Pixel {nm} Background", "Dithered 3D Crowd"], "The whole page full of figures shaded in small squares.", ["collage", "stickers", nm.lower(), "dither", "pixel", "3d", "retro", "colorful", "background", "pop art"], [paper, tone, ink], paper)


def _valentine(fn, key):
    def make(rng, W, H, pal=None):
        doc, info = fn(rng, W, H, pal, "love")
        info["style"] = key
        info["tags"] = ["valentine", "valentines day", "love", "heart"] + info["tags"]
        return doc, info
    return make


def echo_luck(rng, W, H, pal=None):
    return _finish("luck", _one(rng, W, H, "luck"))


def _lucky(fn, key):
    def make(rng, W, H, pal=None):
        doc, info = fn(rng, W, H, pal, "luck")
        info["style"] = key
        info["tags"] = ["st patricks day", "shamrock", "lucky", "irish"] + info["tags"]
        return doc, info
    return make


def _aliens(fn, key):
    def make(rng, W, H, pal=None):
        doc, info = fn(rng, W, H, pal, "cult")
        info["style"] = key
        info["tags"] = ["alien", "ufo", "sci fi", "space"] + info["tags"]
        return doc, info
    return make


STYLES = {"echo_luck": "Dithered 3D St Patrick's Day", "luck_panels": "Dithered lucky charms in panels", "luck_crowd": "Crowd of dithered lucky charms", "alien_panels": "Dithered 3D aliens in pop art panels", "alien_crowd": "Crowd of dithered aliens", "echo_aliens": "Dithered 3D aliens and UFOs", "echo_love": "Dithered 3D Valentine's Day", "love_crowd": "Crowd of dithered valentines", "love_panels": "Dithered valentines in panels", "echo_bots": "Dithered 3D robots, aliens, skulls", "echo_clowns": "Dithered 3D clowns", "echo_hands": "Dithered 3D hands", "echo_fruit": "Dithered 3D fruit", "echo_beasts": "Dithered 3D animals", "echo_snacks": "Dithered 3D snacks", "echo_eyes": "Dithered 3D eyes", "figure_panels": "Dithered 3D figures in panels", "figure_crowd": "Crowd of dithered 3D figures"}
GENERATORS = {"echo_luck": echo_luck, "luck_panels": _lucky(figure_panels, "luck_panels"), "luck_crowd": _lucky(figure_crowd, "luck_crowd"), "alien_panels": _aliens(figure_panels, "alien_panels"), "alien_crowd": _aliens(figure_crowd, "alien_crowd"), "echo_aliens": echo_aliens, "echo_love": echo_love, "love_crowd": _valentine(figure_crowd, "love_crowd"), "love_panels": _valentine(figure_panels, "love_panels"), "echo_bots": echo_bots, "echo_clowns": echo_clowns, "echo_hands": echo_hands, "echo_fruit": echo_fruit, "echo_beasts": echo_beasts, "echo_snacks": echo_snacks, "echo_eyes": echo_eyes, "figure_panels": figure_panels, "figure_crowd": figure_crowd}
_ECHO = {"echo_love": "love", "echo_aliens": "cult", "echo_bots": "bot", "echo_clowns": "clown", "echo_fruit": "fruit", "echo_beasts": "beast", "echo_snacks": "snack", "echo_eyes": "eyes", "echo_hands": "hand"}
OPTIONS = tuple(((st,), [("fig_kind", "What is shown", {"auto": "Random", **{k: v for k, v in NAMES[g].items() if k in MAKER[g][1] or g == "hand"}})]) for st, g in _ECHO.items()) + (
    (("figure_panels", "figure_crowd", "toy_sticker", "toy_sheet", "toy_pattern"), [("fig_group", "What is shown", {"auto": "Random", **GROUPS})]),)
