"""More toy letters (type a word, or take a logo of your own).
Of bricks:   brick_train - the word rides on a toy train; brick_sea - it lies on the bottom of the sea; brick_rows - rows of it run past each other
Of others:   toy_beads - melting beads on a pegboard; toy_pegs - glowing pegs in a dark board; toy_balls - letters filled with balls; toy_cubes - of cubes of jelly, ice, wood .."""
import math
import random

import numpy as np

from . import anim, iso, params, pixelfont
from . import bricks9 as more
from .bricks import PLATE, _ANY, _BACK, _COLORS, _FINISH, _TONE, _apart, _colors, _pick, _say
from .bricks10 import FACES, FILM, _SCENE, _SPARK, _back, _lay, _made, _thin, _parts, _start, _word
from .bricks5 import Film, _cells, _grid, _turn
from .bricks7 import FINE, _far, _letter
from .core import Doc, Shape, luminance, mix, polygon, shade, smooth_closed

TAU = math.tau
RIDES = {"meadow": "Green meadow", "snow": "Snow", "desert": "Desert", "autumn": "Autumn", "candy": "Candy land", "night": "At night"}
SWIMS = {"mixed": "A bit of everything", "fish": "Fish", "jelly": "Jellyfish", "turtle": "Turtles", "none": "Nobody"}
SEAS = {"reef": "Bright reef", "deep": "Deep sea", "lagoon": "Lagoon", "dusk": "Purple dusk"}
RUNS = {"run": "The rows run past each other", "wave": "They run and wave", "same": "They all run one way", "climb": "They run slantwise"}
ROWS = {"one": "One row stands out", "each": "Every row another color", "fade": "They fade from top to bottom", "letters": "Every letter another color"}
BOARDS = {"plain": "Plain board", "full": "Filled with beads", "check": "Checkered", "sunset": "Sunset stripes", "rainbow": "Rainbow stripes", "rings": "Rings", "diamonds": "Diamonds"}
BEADS = {"beads": "Melting beads", "ironed": "Ironed flat", "buttons": "Buttons", "tiles": "Little tiles", "gems": "Rhinestones"}
SIGNS = {"mixed": "A bit of everything", "hearts": "Hearts", "stars": "Stars", "flowers": "Flowers", "spooky": "Skulls and ghosts", "sweets": "Fruit and sweets", "none": "None"}
GOES = {"wave": "A wave runs through", "drop": "They fall into place", "blink": "They blink", "still": "Only the little pictures hop"}
LIGHTS = {"chase": "Light runs round", "twinkle": "They twinkle", "rainbow": "The colors change", "scan": "Lit up from left to right", "still": "They glow"}
BALLS = {"pit": "Ball pit", "gum": "Gumballs", "pearl": "Pearls", "pom": "Pom-poms", "marble": "Marbles", "beach": "Beach balls", "eyes": "Googly eyes", "chrome": "Chrome balls"}
ROLLS = {"jiggle": "They jiggle", "rain": "They pour in and fall out", "pop": "They burst apart", "ripple": "A wave runs through"}
CUBES = {"jelly": "Jelly", "ice": "Ice", "wood": "Wood", "candy": "Sugared candy", "metal": "Metal", "faces": "With little faces", "dice": "Dice"}
SHAKES = {"wobble": "They wobble", "hop": "They hop", "build": "They pile up", "swell": "They swell by turns"}


def _dots_of(word_, face, tall):
    """{(column, row): number of the letter} of the word, the middle at (0, 0); how many columns and rows it has."""
    lines, _word_, logo = word_
    pitch = max(1, tall)
    cells, _many = more._cells_of(lines, face, logo, pitch)
    X, Y = [c[0] for c in cells] or [0], [c[1] for c in cells] or [0]
    a, b = (min(X) + max(X)) // 2, (min(Y) + max(Y)) // 2
    return {(x - a, y - b): k for (x, y), k in cells.items()}, max(X) - min(X) + 1, max(Y) - min(Y) + 1


def _ring(x, y, r, n=14, sq=0.0):
    """A circle, or with sq a square with round corners."""
    out = []
    for i in range(n):
        a = TAU * i / n
        c, s = math.cos(a), math.sin(a)
        k = 1.0 if not sq else (1 - sq) + sq / max(abs(c), abs(s)) * 0.94
        out.append((x + r * k * c, y + r * k * s))
    return smooth_closed(out)


def _awake(doc, layer, film):
    """Say that what follows in this layer moves: a video draws everything only once that is the same at its start and a while later (anim._still_prefix),
    and here much stands still first and moves after that. (A speck beside the page.)"""
    if film.live:
        x = -50.0 - 40.0 * film.now
        doc.add(layer, Shape(polygon([(x, -50), (x + 1, -50), (x, -49)]), fill=doc.background))


def _titled(word_):
    return ("Logo", "A logo", []) if word_[2] else (word_[1].title(), f"The word {word_[1].title()}", [q.lower() for q in word_[1].split()])


# ------------------------------------------------------------------ a train
#           ground, its second tone, ballast, sky, what grows
_RIDE = {"meadow": ("#63B946", "#58AC3D", "#B9B2A4", "#BFE6F7", ["#2F8F3C", "#3FA84A"]), "snow": ("#F4F8FD", "#E2EBF6", "#AEB9C8", "#BFD6EE", ["#4F8A6A", "#E9F2FB"]), "desert": ("#EBC477", "#E0B463", "#B98A54", "#FFE2B8", ["#4E9A4A", "#5FAE55"]),
         "autumn": ("#B9A23C", "#A98E32", "#9A8A72", "#FBE0C0", ["#E0662A", "#F0A22E", "#D9412A"]), "candy": ("#FF9CCB", "#FFB3DA", "#FFF3FA", "#E2F3FF", ["#7ADBE8", "#FFE46A", "#C79BFF"]), "night": ("#1F4A3A", "#1A4034", "#4A5164", "#141A3A", ["#17603C", "#1E7048"])}


def _tree(vox, x, y, land, c, g):
    if land == "desert":
        h = g.randrange(9, 14)
        for z in range(1, h):
            vox[x, y, z] = c
        for z in range(h // 2, h - 2):
            vox[x + 1, y, z] = c
        for z in range(h // 2 + 2, h - 1):
            vox[x - 1, y, z] = c
        return
    h = g.randrange(4, 7)
    for z in range(1, h + 1):
        vox[x, y, z] = "#FFFFFF" if land == "candy" else "#7A4E2E"
    if land == "snow" or land in ("meadow", "night") and g.random() < 0.5:
        for j in range(15):
            r = (1 - j / 15) * 3.0 * (0.72 + 0.28 * ((j + 1) % 4 != 0))
            for u in range(-3, 4):
                for v in range(-3, 4):
                    if u * u + v * v <= r * r + 0.3:
                        vox[x + u, y + v, h + 1 + j] = "#FBFDFF" if land == "snow" and j % 4 == 3 else c
        return
    r = g.choice([2.4, 3.0])
    k = int(2 * r / PLATE)
    for u in range(-3, 4):
        for v in range(-3, 4):
            for z in range(k + 1):
                if u * u + v * v + ((z - k / 2) * PLATE * 1.05) ** 2 < r * r:
                    vox[x + u, y + v, h + z] = shade(c, 0.12 if (u * 3 + v * 5 + z) % 5 == 0 else 0.0)


def _strip(i, land, long, wide, seed):
    """A piece of the land with the track on it: cells, x along the track."""
    ground, two, ballast, _sky, crowns = _RIDE[land]
    g, vox = random.Random(seed + 77 * i), {}
    mid = wide // 2 + 1
    for x in range(long):
        for y in range(wide):
            track = abs(y - mid + 0.5) < 3.6
            vox[x, y, 0] = ballast if track else two if (x // 3 * 7 + y // 3 * 5 + i) % 5 == 0 else ground
            vox[x, y, -1 + 0] = vox[x, y, 0]
            if track and x % 4 < 2 and abs(y - mid + 0.5) < 3.1:
                vox[x, y, 1] = "#7A5234" if land != "candy" else "#8A4B2E"
        for y in (mid - 3, mid + 2):
            vox[x, y, 1] = vox[x, y, 2] = "#9AA3B2" if land != "candy" else "#E24B6A"
    room = [(x, y) for x in range(3, long - 3) for y in range(3, mid - 7)]
    taken = []
    for _ in range(g.choice([2, 3, 3, 4])):
        x, y = g.choice(room) if room else (4, 3)
        if all(abs(x - a) + abs(y - b) > 7 for a, b in taken):
            taken.append((x, y))
            _tree(vox, x, y, land, g.choice(crowns), g)
    for _ in range(9):                                                        # low things before the track
        x, y = g.randrange(1, long - 2), g.randrange(mid + 5, wide - 1)
        c = g.choice(["#FFFFFF", "#FFD23E", "#FF6FA8", "#E8432E"] if land not in ("snow", "desert", "night") else ["#8E98A6", "#B8C4D2", shade(ground, -0.25)])
        vox[x, y, 1] = c if land in ("snow", "desert") else crowns[0]
        if land not in ("snow", "desert"):
            vox[x, y, 2] = c
    return {(x, y, z + 1): c for (x, y, z), c in vox.items()}


def _wagon(c, own, long, engine, lit):
    """A wagon, or the engine that pulls them (it drives towards +x): cells, 8 studs wide."""
    vox, dark, steel = {}, "#2B2E38", "#9AA3B2"

    def put(x0, x1, y0, y1, z0, z1, col):
        for x in range(x0, x1):
            for y in range(y0, y1):
                for z in range(z0, z1):
                    vox[x, y, z] = col
    for x in (1, 2, long - 3, long - 2) if long > 8 else (1, 2, long - 3, long - 2):
        put(x, x + 1, 1, 7, 0, 3, dark)
    put(0, long, 0, 8, 3, 5, c)
    put(0, long, 0, 8, 5, 6, own)
    put(-1, 0, 3, 5, 3, 4, dark)
    if not engine:
        return vox
    for x in range(5, long - 1):                                              # the boiler
        for y in range(8):
            for z in range(6, 19):
                if math.hypot(y - 3.5, (z - 12) * PLATE) < 3.0:
                    vox[x, y, z] = own if x in (6, 12) else c
    for y in range(1, 7):
        for z in range(8, 17):
            if math.hypot(y - 3.5, (z - 12) * PLATE) < 2.6:
                vox[long - 1, y, z] = "#FFE79A" if lit and abs(z - 12) < 3 and y in (3, 4) else dark if math.hypot(y - 3.5, (z - 12) * PLATE) < 1.8 else steel
    put(0, 5, 0, 8, 6, 22, c)                                                 # the cab, with windows and a roof
    for z in range(13, 19):
        for x in (1, 2, 3):
            vox[x, 7, z] = "#FFE79A" if lit else "#BFE8FA"
        for y in (2, 3, 4, 5):
            vox[4, y, z] = "#FFE79A" if lit else "#BFE8FA"
    put(-1, 6, -1, 9, 22, 24, own)
    put(long - 4, long - 2, 3, 5, 19, 26, dark)
    put(long - 5, long - 1, 2, 6, 26, 28, own)
    put(8, 10, 3, 5, 19, 22, "#F2C230")
    for x, w in ((0, 4), (1, 3), (2, 2)):                                     # what sweeps the track
        put(long + x, long + x + 1, 4 - w, 4 + w, 1, 4 - x, "#E8432E" if _far(c, "#E8432E") > 160 else "#F2C230")
    return vox


def brick_train(rng, W, H, pal=None):
    word_ = _word(rng, 14, 6)
    lines, word, logo = word_
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("classic", "candy", "retro", "pastel"))
    land = _pick("brk_ride", rng.choice(["meadow", "meadow", "snow", "desert", "autumn", "candy", "night"]))
    land = land if land in _RIDE else "meadow"
    kind = _pick("brk_type", rng.choice(["chunky", "chunky", "round", "fat", "slab", "block", "groovy"]))
    kind = kind if kind in FACES else "chunky"
    if not p.custom_palette and not p.picks and p.brk_tone == "auto":
        bg = doc.background = _RIDE[land][3]
    if land == "night":
        from .bricks5 import _stars
        _stars(doc, random.Random(rng.random()), "#0B1030", W, H)
        doc.layers.sort(key=lambda q: q[0] != "Stars")
    else:
        _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.7), mix(bg, "#FFB37A", 0.5), mix(bg, "#7A9CFF", 0.4)], W, H, ["clouds", "clouds", "rays", "plain"])
    seed, m = rng.randrange(10 ** 6), min(W, H)
    letters = [lines[0][0]] if logo else list(" ".join("".join(L) for L in lines))
    tall = 17
    wide = [5.0 if q == " " else max(9.0, _letter(q, kind, tall, seed)[1] + 2.0) for q in letters]
    gap, engine, coal = 1.6, 17, 8
    total = sum(wide) + gap * (len(wide) + 1) + engine + coal
    s = min(W * 0.92 / ((total + 12) * iso.C30), H * 0.90 / ((total + 12) * iso.S30 + tall + 8)) * min(1.4, max(0.5, p.logo_size))
    s = min(s, m / 34)
    # u runs to the lower right: the engine is in front there, and the word is read from the upper left towards it
    ox, oy = W / 2, H / 2 + (tall + 4) * s * 0.36
    at = lambda u, v, z: (ox + iso.P(u, v, z)[0] * s, oy + iso.P(u, v, z)[1] * s)
    long, broad = 12, 44
    reach = max(W / (iso.C30 * s) / 2 + 40, 40)
    pieces = 2 * math.ceil(reach / long)
    period = max(4, min(8, pieces))                                           # so many different ones, over and over
    laps = max(1, round(anim.seconds() * 16 / (period * long)))
    run = (film.now * laps * period * long) if film.live else 0.0
    things = []
    ink = _apart(cols, _RIDE[land][0], 0.12) or cols
    ink = [c for c in ink if _far(c, _RIDE[land][0]) > 120 and _far(c, bg) > 90] or ["#E8322E", "#1C6FD0", "#FFD21F"]
    ink = ink if len(ink) > 1 else ink + [shade(ink[0], -0.35 if luminance(ink[0]) > 0.3 else 0.4)]
    dice = random.Random(rng.random())
    for i in range(-pieces // 2 - period, pieces // 2 + 2):
        u = i * long - run % (period * long) + period * long / 2
        X, Y = at(u + long / 2, 0, 0)
        no = i % period
        if not film.live and not (-(long + broad) * 0.5 * s < X < W + (long + broad) * 0.5 * s and -(long + broad) * 0.4 * s < Y < H + (long + broad) * 0.4 * s):
            continue                                                          # (beside the page: in a video it may still come into the picture)
        things.append((-5 + u / 10000, 5000 + i, "Behind", X, Y, s, _thin(film, lambda no=no: (_strip(no, land, long, broad, seed), (long / 2, broad / 2 + 1, 3 * PLATE)))))
    u = -total / 2
    base = 2 * PLATE
    for i, (q, w) in enumerate(zip(letters, wide)):
        n = int(round(w))
        X, Y = at(u + w / 2, 0, base)
        Y += s * 0.12 * math.sin(film.glide(0.7, 1, i * 0.37))
        c = ink[i % len(ink)]
        flat = dice.choice(["#4A5164", "#6A4630"]) if land != "candy" else "#8A4B2E"
        things.append((1 + i * 0.01, 10 + 2 * i, "Behind", X, Y, s, lambda n=n, flat=flat, c=c: (_wagon(flat, mix(c, "#FFFFFF", 0.35), n, False, False), (n / 2, 4, 0))))
        if q != " ":
            X, Y = at(u + w / 2, 0, base + 6 * PLATE + tall / 2)
            hop = max(0.0, math.sin(film.glide(1.6, 1, -i * 0.12)))
            things.append((1.005 + i * 0.01, 11 + 2 * i, "Letters", X, Y - s * 0.7 * hop, s, _made(film, q, kind, tall, seed, c, _turn(0.0, 0.0))))
        u += w + gap
    c = max(ink, key=lambda c: _far(c, ink[(len(letters) - 1) % len(ink)]) + dice.random())

    def tender():                                                             # the coal, right behind the engine
        vox = _wagon(c, "#2B2E38", coal, False, False)
        g = random.Random(seed)
        for x in range(coal):
            for y in range(8):
                rim = x in (0, coal - 1) or y in (0, 7)
                for z in range(6, 11 if rim else 11 + g.randrange(3)):
                    vox[x, y, z] = c if rim else "#24262D" if g.random() < 0.7 else "#3A3E4A"
        return vox, (coal / 2, 4, 0)
    X, Y = at(u + coal / 2, 0, base)
    things.append((1.9, 899, "Behind", X, Y + s * 0.12 * math.sin(film.glide(0.7, 1, 0.3)), s, tender))
    u += coal + gap
    X, Y = at(u + engine / 2, 0, base)
    Y += s * 0.12 * math.sin(film.glide(0.7, 1, 0.6))
    things.append((2, 900, "Front", X, Y, s, lambda: (_wagon(c, "#F2C230" if _far(c, "#F2C230") > 150 else "#FBFAF5", engine, True, land == "night"), (engine / 2, 4, 0))))
    puffs = 9
    for i in range(puffs):                                                    # smoke
        q = (i / puffs + (film.now * max(1, round(anim.seconds() / 3.0)) if film.live else 0.0)) % 1.0
        X, Y = at(u + engine - 3 - 26 * q, 0, base + 29 * PLATE + 9 * q ** 0.7)
        r = random.Random(seed + i)
        size = s * (0.16 + 0.62 * q) * (1.0 if q < 0.7 else max(0.02, (1 - q) / 0.3)) * 0.8
        things.append((3 - q, 920 + i, "Front", X, Y, size, lambda r=r: more.ball("clouds", film, 8.0, "#FFFFFF", use, "#FFFFFF", r.random(), 0.0)))
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [])
    what, it, tags = _titled(word_)
    where = {"meadow": "Green Meadows", "snow": "Snow", "desert": "the Desert", "autumn": "an Autumn Land", "candy": "Candy Land", "night": "the Night"}[land]
    title = f"{what} on a Toy Brick Train Through {where}, 3D Letters on Wagons With a Steam Engine, Playful Isometric Kids Typography"
    return doc, _say("brick_train", f"{what} on a Toy Train", title, [f"{what} on a Toy Train", "Letters on Wagons", "Toy Brick Train Lettering"], f"{it} rides on the wagons of a toy train of bricks.", ["lettering", "typography", "train", "railway", "locomotive", "wagon", "steam", "birthday", "isometric", *tags], [*ink[:4], _RIDE[land][0]], bg)


# ------------------------------------------------------------------ under the sea
_SEA = {"reef": ("#0FA3C9", "#066A98", "#F1D9A0"), "deep": ("#0B4A86", "#041B42", "#8A8FB0"), "lagoon": ("#4FD9D2", "#0E93B0", "#F8E6B4"), "dusk": ("#6A4BC0", "#1E1454", "#C9A0C8")}


def _swimmer(kind, film, R, c, two, ph, way):
    """(cells, middle) of something that swims, looking to the right (way 1) or to the left."""
    n = int(math.ceil(R * 2.7 / 2)) * 2
    P = _grid(n, R * 2.7)
    up = P.shape[2] * PLATE / 2
    wag = math.sin(film.round(1.2, 1, ph)) if film.live else 0.4
    Q = (P - [0, 0, up]) @ _turn(0.35 * way + 0.08 * wag, 0.0) / R
    x, y, z = Q[..., 0] * way, Q[..., 1], Q[..., 2]
    if kind == "jelly":
        z = z - 0.25 - 0.06 * wag
        r = np.hypot(x, y)
        bell = (r / (0.72 - 0.05 * wag)) ** 2 + (z / 0.70) ** 2 < 1
        bell &= z > -0.02
        a = np.floor((np.arctan2(y, x) / TAU + 0.5) * 8)
        legs = (np.abs(r - 0.42 - 0.07 * np.sin(z * 9 + 3 * wag)) < 0.10) & (z <= 0) & (z > -1.35 + 0.3 * (a % 2)) & (np.abs((np.arctan2(y, x) / TAU * 8) % 1 - 0.5) < 0.22)
        eye = bell & (y > 0.3) & (np.abs(z - 0.22) < 0.12) & (np.abs(np.abs(x) - 0.24) < 0.10)
        return _cells(bell | legs, np.where(eye, 3, np.where(legs, 1, np.where((z < 0.14), 2, 0))), [c, mix(c, "#FFFFFF", 0.45), mix(c, "#FFFFFF", 0.7), "#1E2230"]), (n / 2, n / 2, up)
    if kind == "turtle":
        shell = (x / 0.72) ** 2 + (y / 0.60) ** 2 + ((z - 0.02) / 0.46) ** 2 < 1
        shell &= z > -0.14
        head = (x - 0.88) ** 2 + y ** 2 + (z + 0.0) ** 2 < 0.24 ** 2
        k = 0.22 * wag
        fins = (np.abs(z + 0.12 + k * np.abs(y)) < 0.09) & (((x - 0.42) / 0.24) ** 2 + (y / 1.12) ** 2 < 1)
        fins |= (np.abs(z + 0.12 - k * np.abs(y)) < 0.09) & (((x + 0.50) / 0.18) ** 2 + (y / 0.85) ** 2 < 1)
        eye = head & (np.abs(x - 0.96) < 0.10) & (z > 0.02) & (np.abs(y) > 0.10)
        spots = (np.floor(x * 4.2) + np.floor(y * 4.2)) % 2 == 0
        return _cells(shell | head | fins, np.where(eye, 3, np.where(shell & ~head, np.where(spots, 0, 1), 2)), [c, shade(c, -0.22), "#8FCB6A" if _far(c, "#8FCB6A") > 120 else "#E8C27A", "#1E2230"]), (n / 2, n / 2, up)
    flat = 0.34
    body = (x / 0.80) ** 2 + (y / flat) ** 2 + (z / 0.52) ** 2 < 1
    bend = y - 0.16 * wag * np.clip(-x - 0.4, 0, 1) * 1.6
    tail = (x < -0.62) & (x > -1.18) & (np.abs(bend) < 0.10) & (np.abs(z) < (-x - 0.55) * 0.95 + 0.06) & (np.abs(z) > (-x - 1.0) * 1.1)
    fin = (np.abs(y) < 0.09) & (z > 0.30) & (z < 0.80 - 0.55 * np.abs(x + 0.05)) & (np.abs(x) < 0.5)
    side = (np.abs(np.abs(y) - flat - 0.02) < 0.12) & ((x - 0.02) ** 2 + (z + 0.10) ** 2 < 0.17 ** 2)
    eye = body & (np.abs(y) > 0.12) & ((x - 0.50) ** 2 + (z - 0.10) ** 2 < 0.020)
    ring = body & (np.abs(y) > 0.10) & ((x - 0.50) ** 2 + (z - 0.10) ** 2 < 0.055)
    band = body & ((np.abs(x - 0.18) < 0.09) | (np.abs(x + 0.32) < 0.09))
    return _cells(body | tail | fin | side, np.where(eye, 3, np.where(ring | band, 2, np.where(tail | fin | side, 1, 0))), [c, two, "#FFFFFF", "#1E2230"]), (n / 2, n / 2, up)


def _reef(what, g, c, sway):
    """Something that grows on the bottom: cells, the foot at (0, 0, 0)."""
    vox = {}
    if what == "weed":
        h = g.randrange(26, 52)
        ph = g.uniform(0, 6)
        for z in range(h):
            x = round(1.6 * math.sin(z * 0.16 + ph + sway) * z / h * 1.6)
            vox[x, 0, z] = vox[x + 1, 0, z] = c if z % 6 < 4 else shade(c, 0.18)
            if z % 7 == 3:
                vox[x + (2 if z % 2 else -1), 0, z] = shade(c, 0.18)
    elif what == "fan":
        for a in range(-9, 10):
            for z in range(0, 34):
                r = math.hypot(a, z * PLATE)
                if r < 9.5 and (abs(a) < 2 and z < 12 or (a * 3 + z) % 4 < 2 and z * PLATE > abs(a) * 0.45):
                    vox[a, 0, z] = c
    elif what == "tube":
        for _ in range(4):
            x, y, h = g.randrange(-4, 5), g.randrange(-2, 3), g.randrange(9, 24)
            for u in range(3):
                for v in range(3):
                    for z in range(h):
                        vox[x + u, y + v, z] = shade(c, -0.4) if u == 1 and v == 1 and z == h - 1 else shade(c, 0.22) if z == h - 1 else c
    elif what == "branch":
        def grow(x, y, z, dx, n):
            for i in range(n):
                vox[round(x), y, z] = vox[round(x) + 1, y, z] = c if n > 4 or i < n - 2 else shade(c, 0.35)
                z += 1
                x += dx
                if i == n // 2 and n > 6:
                    grow(x, y, z, dx + 0.45, n * 2 // 3)
                    grow(x, y, z, dx - 0.45, n * 2 // 3)
        grow(0, 0, 0, 0.0, g.randrange(12, 18))
    else:                                                                     # a rock
        r = g.uniform(3, 5.5)
        for u in range(-6, 7):
            for v in range(-6, 7):
                for z in range(0, 14):
                    if (u / r) ** 2 + (v / r) ** 2 + (z * PLATE / r / 0.75) ** 2 < 1 + 0.2 * math.sin(u * 2 + v):
                        vox[u, v, z] = c
    return vox


def brick_sea(rng, W, H, pal=None):
    word_ = _word(rng, 18, 7)
    lines, word, logo = word_
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("candy", "classic", "neon", "ocean"))
    sea = _pick("brk_sea", rng.choice(["reef", "reef", "lagoon", "deep", "dusk"]))
    sea = sea if sea in _SEA else "reef"
    who = _pick("brk_swim", rng.choice(["mixed", "mixed", "mixed", "fish", "jelly", "turtle"]))
    kind = _pick("brk_type", rng.choice(["puffy", "puffy", "round", "chunky", "fat", "groovy"]))
    kind = kind if kind in FACES else "puffy"
    hi, lo, sand = _SEA[sea]
    if p.custom_palette or p.picks or p.brk_tone != "auto":
        hi, lo = mix(bg, "#FFFFFF", 0.25), shade(bg, -0.45)
    m, seed = min(W, H), rng.randrange(10 ** 6)
    doc.background = bg = lo
    doc.layer("Scene")
    turn = film.round if film.live else (lambda secs, w=1: 0.0)
    put = lambda pts, c: doc.add("Scene", Shape(polygon(pts), fill=c))
    n = 9
    for i in range(n):                                                        # the water, lighter above
        y = H * i / n
        X = [W * k / 24 for k in range(-1, 26)]
        put([(x, (y + m * 0.012 * math.sin(x / m * 7 + i * 1.3 + turn(5))) if i else -9) for x in X] + [(W * 1.1, H * 1.1), (-W * 0.1, H * 1.1)], mix(hi, lo, i / (n - 1)))
    g = random.Random(rng.random())
    for i in range(6):                                                        # rays from above
        x, w = W * (i + g.uniform(0.1, 0.9)) / 6, W * g.uniform(0.02, 0.06)
        k = 0.5 + 0.5 * math.sin(turn(6) + i * 1.9)
        long = H * g.uniform(0.45, 0.8)
        for j in range(5):
            a, b = long * j / 5, long * (j + 1) / 5
            sl = 0.32
            put([(x + a * sl - w * (0.5 + j * 0.1), a), (x + a * sl + w * (0.5 + j * 0.1), a), (x + b * sl + w * (0.6 + j * 0.1), b), (x + b * sl - w * (0.6 + j * 0.1), b)], mix(mix(hi, lo, (a + b) / 2 / H), "#FFFFFF", (0.05 + 0.13 * k) * (1 - j / 5)))
    dunes = [(0.90, 0.35), (0.945, 0.12)]
    for y0, deep in dunes:
        put([(W * k / 30, H * y0 + m * 0.02 * math.sin(k * 0.5 + y0 * 50)) for k in range(-1, 32)] + [(W * 1.1, H * 1.1), (-W * 0.1, H * 1.1)], mix(sand, lo, deep))
    doc.layers.sort(key=lambda q: q[0] != "Scene")
    dice = random.Random(rng.random())
    pool = [c for c in _apart([*use, "#FBFAF5", "#FFD21F", "#FF6F61"], mix(hi, lo, 0.4), 0.10) if _far(c, mix(hi, lo, 0.4)) > 180] or ["#FFD21F", "#FF6F61", "#FBFAF5"]
    tall = 18 if len(max(lines, key=len)) <= 6 else 15
    if logo:
        tall = 26
    wide = lambda q: tall * 0.42 if q == " " else (_letter(q, kind, tall, seed)[1] + 5.2) * iso.C30
    long = max(sum(wide(q) for q in L) for L in lines)
    high = _letter(lines[0][0], kind, tall)[0].shape[0] / FINE - 10 if logo else tall
    lead = high * 1.32 + 4
    s = min(W * 0.88 / long, H * 0.60 / (lead * len(lines))) * min(1.6, max(0.35, p.logo_size))
    things, balls, no = [], [], 0
    for r, L in enumerate(lines):
        x = -sum(wide(q) for q in L) / 2
        for q in L:
            w = wide(q)
            if q != " ":
                X = W / 2 + (x + w / 2) * s + s * 0.5 * math.sin(film.glide(6, 1, no * 0.21))
                Y = H * 0.47 + (r - (len(lines) - 1) / 2) * lead * s + s * 0.9 * math.sin(film.glide(5, 1, no * 0.13))
                T = _turn(0.10 * math.sin(film.round(6, 1, no * 0.17)) if film.live else 0.05 * (no % 3 - 1), 0.0, 0.05 * math.sin(film.round(5, 1, no * 0.3)) if film.live else 0.0)
                c = pool[no % len(pool)]
                spots = random.Random(seed + no)
                o = [spots.uniform(0, 6) for _ in range(4)]
                moss = ["#3FA86A", "#FF8FB0", "#F2B84A"][no % 3]

                def paint(Q, c=c, o=o, moss=moss, tall=tall):                 # what has settled on it: more of it further down
                    f = np.sin(0.8 * Q[..., 0] + o[0]) + np.sin(0.9 * Q[..., 2] + o[1] + 1.3 * np.sin(0.6 * Q[..., 0] + o[2]))
                    k = Q[..., 2] / tall + 0.5
                    return np.where(f > 1.25 + 1.3 * k, 1, np.where(f > 1.0 + 1.3 * k, 2, 0)), [c, moss, shade(moss, 0.25)]
                things.append((1 + no * 0.01, 1 + no, "Letters", X, Y, s, _made(film, q, kind, tall, seed, c, T, "none", paint)))
                no += 1
            x += w
    stud = m / 105
    for i in range(int(17 * W / m)):                                          # what grows on the bottom
        near = i % 3 == 0
        what = dice.choice(["weed", "weed", "fan", "tube", "branch", "rock", "branch"])
        c = {"weed": dice.choice(["#2FA35A", "#5CBF4A", "#1F7F5A"]), "rock": mix(sand, lo, 0.55)}.get(what) or dice.choice(["#FF6F61", "#FF9AC0", "#FFB01E", "#B05AE0", "#F25A8A", "#36D0C0"])
        c = mix(c, lo, 0.05 if near else 0.38)
        X = W * (i + dice.uniform(0.0, 1.0)) / int(17 * W / m)
        Y = H * (0.985 if near else 0.915) + m * dice.uniform(-0.01, 0.02)
        size = stud * (1.15 if near else 0.72) * dice.uniform(0.85, 1.2)
        gg = dice.random()
        ph = dice.uniform(0, TAU)
        things.append((5 + i * 0.001 if near else -5 + i * 0.001, 300 + i, "Front" if near else "Behind", X, Y, size,
                       lambda what=what, gg=gg, c=c, ph=ph: (_reef(what, random.Random(gg), c, math.sin((film.round(4) if film.live else 0.0) + ph)), (0, 0, 0))))
    kinds = ["fish", "fish", "fish", "jelly", "turtle"] if who == "mixed" else [who]
    for i in range(int((9 if who != "none" else 0) * (W * H / m ** 2) ** 0.5)):
        k, way, ph = kinds[i % len(kinds)], dice.choice([-1, 1]), dice.random()
        q = [0.55, 0.75, 1.0, 1.35][i % 4]
        front = q > 1.2
        c, two = dice.choice(pool), dice.choice(use)
        c = mix(c, mix(hi, lo, 0.5), max(0.0, 0.62 - 0.55 * q))
        R, size = 9.0, m / 175 * q
        span = W + 4 * R * size
        laps = 1 if q < 1.2 else max(1, round(anim.seconds() / 8))
        if k == "jelly":
            X, Y = W * dice.uniform(0.05, 0.95), (H * (dice.random() - (film.now if film.live else 0.0))) % (H * 1.2) - H * 0.1
            if front:
                X = W * dice.choice([0.06, 0.94])
        else:
            X = (dice.random() * span + way * (film.now * laps * span if film.live else 0.0)) % span - 2 * R * size
            Y = H * (dice.choice([dice.uniform(0.05, 0.20), dice.uniform(0.70, 0.86)]) if not front else dice.choice([0.07, 0.86])) + m * 0.012 * math.sin(film.glide(3, 1, ph))
        things.append((6.0 if front else -6 + q, 400 + i, "Front" if front else "Behind", X, Y, size, lambda k=k, R=R, c=c, two=two, ph=ph, way=way: _swimmer(k, film, R, c, two, ph, way)))
        balls.append((X, Y, R * size * 0.7, i))
    for i in range(int(26 * W * H / m ** 2)):                                 # bubbles
        r, up = m * dice.uniform(0.004, 0.017), dice.choice([1, 1, 2])
        X = W * dice.random() + r * 1.5 * math.sin(film.glide(2, 1, dice.random()))
        Y = H * 1.05 - (dice.random() + (film.now * up if film.live else 0.0)) % 1.0 * H * 1.1

        def bubble(d, name, x, y, _s, r=r):
            d.add(name, Shape(_ring(x, y, r), fill=mix(hi, "#FFFFFF", 0.55)))
            d.add(name, Shape(_ring(x, y, r * 0.84), fill=mix(hi, "#FFFFFF", 0.16)))
            d.add(name, Shape(_ring(x - r * 0.34, y - r * 0.36, r * 0.20, 8), fill="#FFFFFF"))
        things.append((-4 if i % 4 else 7, 600 + i, "Behind" if i % 4 else "Front", X, Y, 1.0, lambda bubble=bubble: (None, bubble)))
    _lay(doc, film, things)
    _parts(doc, film, W, H, [b for b in balls if 0 < b[0] < W and 0 < b[1] < H])
    what, it, tags = _titled(word_)
    title = f"{what} Under the Sea in Toy Brick Letters, 3D Underwater Typography With Fish, Coral and Bubbles, Playful Ocean Lettering"
    return doc, _say("brick_sea", f"{what} Under the Sea", title, [f"{what} Under the Sea", "Underwater Brick Letters", "Toy Brick Ocean Lettering"], f"{it} in toy bricks under the sea, with fish and coral.", ["lettering", "typography", "underwater", "ocean", "sea", "fish", "coral", "reef", "bubbles", "aquarium", "summer", *tags], [*pool[:4], hi, lo], bg)


# ------------------------------------------------------------------ rows that run past each other
def brick_rows(rng, W, H, pal=None):
    word_ = _word(rng, 14, 7)
    lines, word, logo = word_
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("neon", "candy", "retro", "classic"))
    run = _pick("brk_run", rng.choice(["run", "run", "run", "wave", "wave", "climb", "same"]))
    look = _pick("brk_rows", rng.choice(["one", "one", "each", "each", "fade", "letters"]))
    kind = _pick("brk_type", rng.choice(["chunky", "chunky", "puffy", "round", "fat", "poster", "block"]))
    kind = kind if kind in FACES else "chunky"
    many = {"few": 3, "some": 5, "many": 7}.get(_pick("brk_many", rng.choice(["few", "some", "some", "many"])), 5)
    _back(doc, rng, film, bg, use, W, H, ["plain"])
    seed, m = rng.randrange(10 ** 6), min(W, H)
    text = [lines[0][0]] if logo else list(" ".join("".join(L) for L in lines))
    tall = 13 if not logo else 16
    rows = max(2, round(many * H / m))
    lean = -0.16 if run == "climb" else 0.0
    high = _letter(text[0], kind, tall)[0].shape[0] / FINE - 10 if logo else tall
    s = H * (1.0 if not lean else 1.12) / rows / (high * 1.12 + 3.6) * min(1.4, max(0.6, p.logo_size))
    wide = [tall * 0.62 if q == " " else (_letter(q, kind, tall, seed)[1] + 4.2) * iso.C30 for q in text]
    gap = tall * 0.75
    long = sum(wide) + gap
    use = use if len(use) > 2 else use + [shade(use[0], 0.3)]
    star = max(use + ["#FBFAF5"], key=lambda c: min(300, _far(c, bg)) + max(int(c[i:i + 2], 16) for i in (1, 3, 5)) - min(int(c[i:i + 2], 16) for i in (1, 3, 5)))
    quiet = mix(bg, star, 0.36)
    dice = random.Random(rng.random())
    pick = (rows - 1) // 2
    things, no = [], 0
    step = H * (1.0 if not lean else 1.2) / rows
    for r in range(rows):
        way = 1 if run == "same" or r % 2 else -1
        n = math.ceil(W * 1.1 / (long * s)) + 2
        laps = max(1, round(anim.seconds() * m * 0.10 / (long * s)))
        shift = (dice.random() if r != pick else 0.0) + (film.now * laps * way if film.live else 0.0)
        for k in range(n):
            x = ((k + shift) % n - 1) * long * s
            if not film.live and r == pick:                                   # in a picture this row stands in the middle
                x = W / 2 + (k - n // 2) * long * s - (long - gap) * s / 2
            for i, (q, w) in enumerate(zip(text, wide)):
                X, x = x + w * s / 2, x + w * s
                no += 1
                if q == " ":
                    continue
                Y = (r + 0.5) * step - (H * 0.1 if lean else 0) + lean * (X - W / 2)
                if run == "wave":
                    Y += s * 2.6 * math.sin(X / W * TAU * 1.0 + film.glide(3.5) + r * 0.35)
                c = {"one": star if r == pick else quiet, "each": use[r % len(use)], "fade": mix(star, bg, 0.80 * abs(r - pick) / max(1, rows - 1 - pick) if look == "fade" else 0), "letters": use[(i + r) % len(use)]}[look]
                made = _made(film, q, kind, tall, seed, c, _turn(0.0, 0.0))
                if film.live or -30 * s < X < W + 30 * s:                     # (in a picture nothing is drawn beside the page)
                    things.append((r + X / W * 0.01, no, "Letters" if look != "one" or r == pick else "Behind", X, Y, s, _thin(film, made) if rows > 6 else made))
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [])
    what, it, tags = _titled(word_)
    title = f"{what} Repeated in Rows of {name} Toy Brick Letters, Bold Kinetic 3D Typography Background, Word Pattern Wall"
    return doc, _say("brick_rows", f"{what} in Rows", title, [f"{what} in Rows", "Repeating Brick Type", "Kinetic Toy Brick Letters"], f"{it} over and over, in rows of toy brick letters.", ["lettering", "typography", "repeat", "pattern", "kinetic", "poster", "background", "rows", "bold", "wall", *tags], [star, *use][:6], bg)


# ------------------------------------------------------------------ little pictures from dots
_PICS = {
    "heart": (["0110110", "1211111", "1111111", "0111110", "0011100", "0001000"], ["#F0304E", "#FFB3C4"]),
    "star": (["00010000", "00111000", "11111110", "01212100", "01111100", "01101100", "11000110"], ["#FFD21F", "#24262D"]),
    "flower": (["0110110", "1111111", "0112110", "1122211", "0112110", "1111111", "0110110"], ["#FF7AB8", "#FFD21F"]),
    "daisy": (["0010100", "0111110", "1112111", "0122210", "1112111", "0111110", "0010100"], ["#FFFFFF", "#FFB01E"]),
    "skull": (["0111110", "1111111", "1221221", "1221221", "1112111", "0111110", "0101010"], ["#F6F3EA", "#24262D"]),
    "ghost": (["0011100", "0111110", "1121211", "1121211", "1111111", "1111111", "1010101"], ["#EAF2FF", "#2A3350"]),
    "bat": (["100000001", "110010011", "111111111", "111212111", "011111110", "001010100"], ["#5A3A8E", "#FFD21F"]),
    "cherry": (["0000220", "0002020", "0020020", "0111000", "1311131", "1111111", "0110110"], ["#E0243A", "#3FA84A", "#FFB3C4"]),
    "melon": (["1000000", "2100000", "3210000", "3321000", "4332100", "3343210", "1111111"], ["#2F8F3C", "#CDEB9A", "#F0404E", "#24262D"]),
    "cone": (["0011100", "0121110", "1111121", "1121111", "0333330", "0343430", "0034300", "0003000"], ["#FF9CCB", "#FFFFFF", "#E0A458", "#B97A34"]),
    "candy": (["1000001", "1102011", "1121211", "0212120", "1121211", "1102011", "1000001"], ["#36C5E0", "#FFFFFF"]),
    "bolt": (["0001110", "0011100", "0111000", "1111110", "0011100", "0111000", "0110000", "0100000"], ["#FFD21F"]),
    "smile": (["0111110", "1111111", "1121211", "1111111", "1211121", "1122211", "0111110"], ["#FFD21F", "#24262D"]),
    "gem": (["0111110", "1212121", "1121211", "0112110", "0011100", "0001000"], ["#36C5E0", "#D8F7FF"]),
    "cactus": (["0011000", "0011010", "1011010", "1011110", "1111000", "0011000", "0011000", "2222200"], ["#3FA84A", "#C65D3B"]),
    "rainbow": (["001111100", "012222210", "123333321", "123444321", "123000321", "550000055", "555000555"], ["#F0304E", "#FFB01E", "#3FA84A", "#2F7DE1", "#FFFFFF"]),
    "moon": (["0011100", "0111000", "1110000", "1110000", "1110001", "0111111", "0011110"], ["#FFE48A"]),
    "leaf": (["0000011", "0011111", "0111121", "0111210", "1112110", "1121100", "0200000", "2000000"], ["#5CBF4A", "#2F7F3A"]),
}
_SETS = {"hearts": ["heart", "gem"], "stars": ["star", "moon", "bolt"], "flowers": ["flower", "daisy", "leaf", "cactus"], "spooky": ["skull", "ghost", "bat", "moon"], "sweets": ["cherry", "melon", "cone", "candy"]}


def _sprinkle(taken, cols_, rows_, kinds, dice, much):
    """Little pictures where there is room: [(kind, column, row)]; what they cover is added to taken."""
    out = []
    names = _SETS.get(kinds) or list(_PICS)
    if kinds == "none":
        return out
    for _ in range(700):
        if len(out) >= much:
            break
        k = names[(len(out) + dice.randrange(2)) % len(names)] if len(names) > 1 else names[0]
        D = _PICS[k][0]
        w, h = len(D[0]), len(D)
        x, y = dice.randrange(-cols_ // 2 + 1, cols_ // 2 - w), dice.randrange(-rows_ // 2 + 2, rows_ // 2 - h)
        area = {(x + a, y + b) for a in range(-1, w + 1) for b in range(-2, h + 1)}
        if area & taken:
            continue
        taken |= area
        out.append((k, x, y))
    return out


def _dot_board(rng, W, H, pal, glow):
    """What beads and pegs have in common: (word, film, colours .., the size of a dot, {(column, row): colour}, which of them are letters)."""
    p = params.get()
    word_ = _word(rng, 24, 8)
    lines, word, logo = word_
    name, cols, bg = _colors(rng, pal, ("candy", "classic", "retro", "pastel", "neon") if not glow else ("neon", "candy", "classic"))
    film = Film(rng)
    face = _pick("brk_face", rng.choice(["block", "block", "chunky", "round", "slab"]))
    longest = max(len(L) for L in lines)
    size = 2 if longest <= 6 or logo else 1
    face = "block" if size == 1 else face
    cells, w, h = _dots_of(word_, face, size)
    m = min(W, H)
    d = min(W / max(w + 7, 34 if W <= H else 46), H / max(h + 31, 34)) * min(1.5, max(0.6, p.logo_size))
    return word_, name, cols, bg, film, cells, d, int(W / d) + 3, int(H / d) + 3, m


def _bead(doc, layer, x, y, r, c, look, hole, squash=1.0):
    add = lambda path, col: doc.add(layer, Shape(path, fill=col))
    if look == "tiles":
        q = r * 0.93
        add(polygon([(x - q, y - q), (x + q, y - q), (x + q, y + q), (x - q, y + q)]), shade(c, -0.20))
        add(polygon([(x - q, y - q), (x + q, y - q), (x + q * 0.74, y + q * 0.70), (x - q, y + q * 0.70)]), c)
        add(polygon([(x - q, y - q), (x + q, y - q), (x + q * 0.8, y - q * 0.72), (x - q * 0.74, y - q * 0.72), (x - q * 0.74, y + q * 0.6), (x - q, y + q * 0.7)]), shade(c, 0.30))
        return
    if look == "gems":
        P = [(x + r * 0.96 * math.cos(TAU * (i + 0.5) / 8), y + r * 0.96 * math.sin(TAU * (i + 0.5) / 8)) for i in range(8)]
        Q = [(x + r * 0.50 * math.cos(TAU * (i + 0.5) / 8), y + r * 0.50 * math.sin(TAU * (i + 0.5) / 8)) for i in range(8)]
        for i in range(8):
            j = (i + 1) % 8
            a = TAU * (i + 1) / 8
            add(polygon([P[i], P[j], Q[j], Q[i]]), shade(c, 0.42 * math.cos(a + 2.35) if math.cos(a + 2.35) > 0 else 0.34 * math.cos(a + 2.35)))
        add(polygon(Q), shade(c, 0.28))
        add(polygon([Q[4], Q[5], (x, y - r * 0.06)]), mix(c, "#FFFFFF", 0.8))
        return
    sq = 0.75 if look == "ironed" else 0.0
    add(_ring(x + r * 0.07, y + r * 0.10, r * 0.97, 12, sq), shade(c, -0.30))
    add(_ring(x, y, r * 0.94, 12, sq), c)
    if look == "buttons":
        add(_ring(x, y, r * 0.70), shade(c, -0.16))
        add(_ring(x + r * 0.03, y + r * 0.04, r * 0.64), shade(c, 0.06))
        for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            add(_ring(x + a * r * 0.21, y + b * r * 0.21, r * 0.115, 8), shade(c, -0.5))
        add(_ring(x - r * 0.50, y - r * 0.56, r * 0.10, 8), mix(c, "#FFFFFF", 0.7))
        return
    k = 0.20 if look == "ironed" else 0.42
    add(_ring(x, y, r * (k + 0.10)), shade(c, 0.16 if look != "ironed" else -0.10))
    add(_ring(x, y, r * k), shade(c, -0.36))
    add(_ring(x + r * 0.03, y + r * 0.06, r * k * 0.80), hole)
    a0 = math.radians(200)                                                    # a shine on the rim
    P = [(x + r * 0.76 * math.cos(a0 + i * 0.22), y + r * 0.76 * math.sin(a0 + i * 0.22)) for i in range(6)]
    P += [(x + r * 0.64 * math.cos(a0 + i * 0.22), y + r * 0.64 * math.sin(a0 + i * 0.22)) for i in range(5, -1, -1)]
    add(smooth_closed(P), mix(c, "#FFFFFF", 0.62 if look != "ironed" else 0.25))


def toy_beads(rng, W, H, pal=None):
    word_, name, cols, bg, film, cells, d, nx, ny, m = _dot_board(rng, W, H, pal, False)
    look = _pick("toy_bead", rng.choice(["beads", "beads", "beads", "ironed", "buttons", "tiles", "gems"]))
    board = _pick("toy_board", rng.choice(["plain", "plain", "full", "check", "sunset", "rainbow", "rings", "diamonds"]))
    signs = _pick("toy_signs", rng.choice(["mixed", "mixed", "hearts", "stars", "flowers", "spooky", "sweets"]))
    move = _pick("toy_go", rng.choice(["wave", "wave", "drop", "still"]))
    ink = _pick("brk_ink", rng.choice(["each", "each", "one", "fade"]))
    dice = random.Random(rng.random())
    paper = bg if luminance(bg) > 0.35 or board != "plain" else mix(bg, "#FFFFFF", 0.04)
    use = _apart(cols, bg, 0.22)
    low, high = min((c[1] for c in cells), default=0), max((c[1] for c in cells), default=1)
    one = max(use, key=lambda c: _far(c, bg))
    ink_ = {"each": lambda x, y, k: use[k % len(use)], "white": lambda x, y, k: "#FBFAF5", "gold": lambda x, y, k: ["#F7DE8A", "#F2C230", "#C98A1E"][min(2, (y - low) * 3 // max(1, high - low + 1))],
            "fade": lambda x, y, k: mix(use[0], use[1 % len(use)], round((y - low) / max(1, high - low) * 5) / 5)}.get(ink, lambda x, y, k: one)
    put = {}
    taken = set()
    edge = "#24262D" if luminance(bg) > 0.2 else "#FBFAF5"
    if board != "plain" and luminance(bg) <= 0.2:
        edge = "#0E0F16" if luminance(one) > 0.25 else "#FBFAF5"
    clear = [c for c in use if _far(c, edge) > 190 and _far(c, bg) > 130] or [one if _far(one, edge) > 150 else "#FFD21F"]
    use[:] = clear if len(clear) > 1 else clear + [mix(clear[0], "#FFFFFF", 0.45)]
    one = max(use, key=lambda c: _far(c, bg))
    if board != "plain":                                                      # the board is full: stripes and patterns, all quieter than the word
        soft = [mix(c, bg, 0.70) for c in (use + [mix(bg, "#FFFFFF", 0.3)])]
        RAIN = [mix(c, bg, 0.30) for c in ("#F0304E", "#FF8A1E", "#FFD21F", "#35B44A", "#1C8CE0", "#7A3FD6")]
        SUN = [mix(c, bg, 0.18) for c in ("#3B1C6A", "#7A2A80", "#C43A78", "#F0605A", "#FF9A4A", "#FFD27A")]
        go = int(film.now * 12) if film.live else 0
        fill = {"full": lambda x, y: soft[0] if (x * 7 + y * 13 + (x * y) % 5) % 9 else soft[1 % len(soft)], "check": lambda x, y: soft[(x // 3 + y // 3) % 2],
                "sunset": lambda x, y: SUN[min(5, max(0, int((y + ny / 2) / ny * 6)))], "rainbow": lambda x, y: RAIN[(x + y + go) // 3 % 6], "rings": lambda x, y: soft[int(math.hypot(x, y) / 3 - go / 3) % len(soft)],
                "diamonds": lambda x, y: soft[(abs(x) + abs(y) - go) // 4 % len(soft)]}.get(board, lambda x, y: soft[0])
        for x in range(-nx // 2, nx // 2 + 1):
            for y in range(-ny // 2, ny // 2 + 1):
                put[x, y] = (fill(x, y), 0)
    for x, y in cells:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                put[x + a, y + b] = (edge, 1)
                taken |= {(x + a * 2, y + b * 2), (x + a, y + b)}
    for (x, y), k in cells.items():
        put[x, y] = (ink_(x, y, k), 2 + k)
    pics = _sprinkle(taken, nx - 2, ny - 2, signs, dice, int(16 * W * H / m ** 2))
    beat = int(film.now * max(2, round(anim.seconds() * 2))) if film.live else 0
    for i, (k, x0, y0) in enumerate(pics):                                    # they hop, one place up and down, as in an old game
        D, C = _PICS[k]
        up = (beat + i) % 2 if film.live else 0
        for b, row in enumerate(D):
            for a, q in enumerate(row):
                if q != "0":
                    put[x0 + a, y0 + b - up] = (C[min(len(C), int(q)) - 1], 1000 + i)
    doc = Doc(W, H, paper)
    doc.layer("Board")
    doc.layer("Beads")
    _awake(doc, "Beads", film)
    hole = mix(paper, "#000000", 0.18)
    peg, dim_ = mix(paper, "#FFFFFF", 0.5) if luminance(paper) < 0.8 else "#FFFFFF", mix(paper, "#000000", 0.13)
    r = d / 2
    now = (film.free if move == "drop" else film.now) if film.live else None
    ease = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, q)))
    for x in range(-nx // 2, nx // 2 + 1):
        for y in range(-ny // 2, ny // 2 + 1):
            X, Y = W / 2 + x * d, H / 2 + y * d
            if board == "plain":
                doc.add("Board", Shape(_ring(X + r * 0.06, Y + r * 0.08, r * 0.30, 8), fill=dim_))
                doc.add("Board", Shape(_ring(X, Y, r * 0.26, 8), fill=peg))
    for (x, y), (c, k) in sorted(put.items(), key=lambda q: (q[1][1] > 0, q[0][1])):
        X, Y, q = W / 2 + x * d, H / 2 + y * d, 1.0
        if now is not None and k:
            if move == "wave":
                f = math.sin(TAU * (now * max(1, round(anim.seconds() / 2.5)) - (x + 0.5 * y) / max(20, nx)))
                q = 1 + 0.10 * f
                c = shade(c, 0.16 * max(0.0, f))
            elif move == "drop" and k < 1000:
                h = random.Random(x * 91 + y * 17 + 3)
                late = 0.14 * (x / nx + 0.5) + 0.10 * (y / ny + 0.5) * -1 + 0.05 * h.random()
                out, back = ease((now - 0.42 - late) / 0.10), ease((now - 0.70 - late) / 0.10)
                gone = out * (1 - back)
                if gone > 0.98:
                    continue
                q = (1 - 0.9 * gone) if back <= 0 else 1 + 1.1 * (1 - back)
                Y -= 0 if back <= 0 else (1 - back) * d * 3
        if -d < X < W + d and -d < Y < H + d:
            _bead(doc, "Beads", X, Y, r * q, c, look, hole if board == "plain" else shade(c, -0.55))
    what, it, tags = _titled(word_)
    of = {"beads": "Fuse Beads", "ironed": "Melted Beads", "buttons": "Buttons", "tiles": "Mosaic Tiles", "gems": "Rhinestones"}.get(look, "Fuse Beads")
    title = f"{what} in {name} {of}, Pixel Art Lettering With Cute Icons on a Pegboard, Retro Kids Craft Typography"
    return doc, _say("toy_beads", f"{what} in {of}", title, [f"{what} in {of}", f"{of} Lettering", "Pixel Bead Art Word"], f"{it} laid from {of.lower()}, with little pictures around it.", ["lettering", "typography", "beads", "pixel art", "craft", "pegboard", "8 bit", "nineties", "diy", "mosaic", *tags], use[:6], paper)


def toy_pegs(rng, W, H, pal=None):
    word_, name, cols, bg, film, cells, d, nx, ny, m = _dot_board(rng, W, H, pal, True)
    signs = _pick("toy_signs", rng.choice(["mixed", "mixed", "hearts", "stars", "flowers", "spooky", "sweets"]))
    move = _pick("toy_light", rng.choice(["chase", "twinkle", "rainbow", "scan"]))
    ink = _pick("brk_ink", rng.choice(["each", "each", "one", "fade"]))
    frame = _pick("toy_frame", rng.choice(["yes", "yes", "no"]))
    dice = random.Random(rng.random())
    base = bg if luminance(bg) < 0.06 else mix(min(cols, key=luminance), "#08080E", 0.80)
    bright = lambda c: c if max(int(c[i:i + 2], 16) for i in (1, 3, 5)) > 200 else shade(c, 0.35)
    use = [bright(c) for c in _apart(cols, base, 0.25)] or ["#FF3E93", "#36C5E0", "#FFD21F"]
    low, high = min((c[1] for c in cells), default=0), max((c[1] for c in cells), default=1)
    WHEEL = ["#FF3B4E", "#FF9A1E", "#FFE23A", "#3BE06A", "#2FC4FF", "#7A6BFF", "#FF5AD0"]
    now = film.free if film.live else None       # (lamps switch by themselves)
    secs = anim.seconds()
    turns = max(1, round(secs / 3))
    doc = Doc(W, H, base)
    for q in ("Board", "Glow", "Glow 2", "Pegs"):
        doc.layer(q)
    _awake(doc, "Board", film)
    lit, taken = {}, set()

    def tint(x, y, k):
        if move == "rainbow":
            return WHEEL[int((x + y) / 3 + (now or 0) * 7 * turns) % 7]
        if ink == "each":
            return use[k % len(use)]
        if ink == "fade":
            return mix(use[0], use[1 % len(use)], round((y - low) / max(1, high - low) * 5) / 5)
        return {"white": "#FFF6DC", "gold": "#FFC83A"}.get(ink, use[0])
    for (x, y), k in cells.items():
        lit[x, y] = tint(x, y, k), 1.0
        taken |= {(x + a, y + b) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)}
    cx, cy = nx // 2 - 2, ny // 2 - 2
    if frame == "yes":                                                        # a string of lights round the page
        ring = [(x, -cy) for x in range(-cx, cx)] + [(cx, y) for y in range(-cy, cy)] + [(x, cy) for x in range(cx, -cx, -1)] + [(-cx, y) for y in range(cy, -cy, -1)]
        n = len(ring) // 4 * 4
        go = int((now or 0) * 4 * max(1, round(secs * 1.5)))
        for i, q in enumerate(ring[:n] if len(ring) - n < 1 else ring):
            lit[q] = use[(i // 2) % len(use)], 1.0 if (i + go) % 4 < 2 else 0.30
            taken |= {(q[0] + a, q[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    beat = int((now or 0) * max(2, round(secs * 2)))
    for i, (k, x0, y0) in enumerate(_sprinkle(taken, 2 * cx - 2, 2 * cy - 2, signs, dice, int(14 * W * H / m ** 2))):
        D, C = _PICS[k]
        up = (beat + i) % 2 if now is not None and move != "still" else 0
        for b, row in enumerate(D):
            for a, q in enumerate(row):
                c = C[min(len(C), int(q)) - 1] if q != "0" else None
                if c and luminance(c) > 0.05:
                    lit[x0 + a, y0 + b - up] = bright(c), 0.92
    r = d / 2
    hole, rim = mix(base, "#000000", 0.55), mix(base, "#FFFFFF", 0.09)
    for x in range(-nx // 2, nx // 2 + 1):
        for y in range(-ny // 2, ny // 2 + 1):
            if (x, y) not in lit:
                X, Y = W / 2 + x * d, H / 2 + y * d
                doc.add("Board", Shape(_ring(X, Y, r * 0.40, 8), fill=rim))
                doc.add("Board", Shape(_ring(X - r * 0.03, Y - r * 0.05, r * 0.33, 8), fill=hole))
    for (x, y), (c, k) in lit.items():
        X, Y = W / 2 + x * d, H / 2 + y * d
        if now is not None and (x, y) in cells:
            h = random.Random(x * 91 + y * 17)
            if move == "twinkle":
                k *= 0.62 + 0.38 * math.sin(TAU * (now * h.choice([1, 2, 3]) * turns + h.random()))
            elif move == "chase":
                k *= 0.70 + 0.30 * math.sin(TAU * (now * turns * 2 - (x + y) / 16))
            elif move == "scan":
                q = (x / nx + 0.5) * 0.8
                k *= max(0.10, min(1.0, (now - q * 0.5) / 0.03 + 0.5) if now < 0.55 else min(1.0, 1 - (now - 0.90) / 0.06))
        k = min(1.0, max(0.06, k))
        doc.add("Glow", Shape(_ring(X, Y, r * (1.25 + 0.75 * k), 10), fill=mix(base, c, 0.17 * k)))
        doc.add("Glow 2", Shape(_ring(X, Y, r * (1.0 + 0.32 * k), 10), fill=mix(base, c, 0.12 + 0.30 * k)))
        body = mix(mix(base, c, 0.30), c, k)
        doc.add("Pegs", Shape(_ring(X, Y, r * 0.86), fill=shade(body, -0.22)))
        doc.add("Pegs", Shape(_ring(X, Y, r * 0.72), fill=body))
        doc.add("Pegs", Shape(_ring(X, Y, r * 0.46, 10), fill=mix(body, "#FFFFFF", 0.45 * k)))
        doc.add("Pegs", Shape(_ring(X - r * 0.10, Y - r * 0.12, r * 0.22, 8), fill=mix(body, "#FFFFFF", 0.15 + 0.80 * k)))
    what, it, tags = _titled(word_)
    title = f"{what} in Glowing {name} Light Pegs, Retro Toy Pegboard Lettering With Neon Dots and Pixel Icons, Nostalgic Night Light Typography"
    return doc, _say("toy_pegs", f"{what} in Glowing Pegs", title, [f"{what} in Light Pegs", "Glowing Peg Lettering", "Retro Light Board Word"], f"{it} in glowing pegs on a dark board.", ["lettering", "typography", "lights", "glow", "neon", "pixel art", "pegboard", "eighties", "nostalgia", "led", *tags], use[:6], base)


# ------------------------------------------------------------------ letters filled with balls
def _ball(doc, name, x, y, r, c, look, ph, dim_=0.0, bg="#000000"):
    c = mix(c, bg, dim_) if dim_ else c
    add = lambda path, col: doc.add(name, Shape(path, fill=col))
    if look == "pom":                                                         # threads all round
        g = random.Random(int(ph * 9999))
        for k, (q, col) in enumerate(((1.10, shade(c, -0.20)), (0.94, c), (0.70, shade(c, 0.12)), (0.42, shade(c, 0.26)))):
            n = 22 - 4 * k
            P = []
            for i in range(n * 2):
                a = TAU * (i + g.uniform(-0.2, 0.2)) / (n * 2)
                e = q * (1.0 if i % 2 else 0.84) * g.uniform(0.95, 1.05)
                P.append((x - r * 0.10 * k + r * e * math.cos(a), y - r * 0.11 * k + r * e * math.sin(a)))
            add(polygon(P), col)
        return
    add(_ring(x, y, r), shade(c, -0.34 if look != "pearl" else -0.22))
    add(_ring(x - r * 0.05, y - r * 0.07, r * 0.92), shade(c, -0.12))
    if look == "beach":
        T = [c, "#FFFFFF"]
        for i in range(6):
            a, b = ph * TAU + TAU * i / 6, ph * TAU + TAU * (i + 1) / 6
            ox, oy = x - r * 0.22, y - r * 0.26
            P = [(ox, oy)] + [(x - r * 0.04 + r * 0.90 * math.cos(a + (b - a) * k / 5), y - r * 0.05 + r * 0.90 * math.sin(a + (b - a) * k / 5)) for k in range(6)]
            add(polygon(P), T[i % 2])
        add(_ring(x - r * 0.22, y - r * 0.26, r * 0.13, 8), shade(c, -0.15))
    elif look == "eyes":
        add(_ring(x - r * 0.03, y - r * 0.04, r * 0.90), "#FBFBFD")
        a = ph * TAU
        add(_ring(x + r * 0.30 * math.cos(a), y + r * 0.30 * math.sin(a), r * 0.50), "#17181F")
        add(_ring(x + r * 0.30 * math.cos(a) - r * 0.18, y + r * 0.30 * math.sin(a) - r * 0.20, r * 0.13, 8), "#FFFFFF")
        return
    elif look == "chrome":
        add(_ring(x - r * 0.06, y - r * 0.10, r * 0.84), mix(c, "#E8EEF8", 0.62))
        P = [(x - r * 0.88 + r * 1.76 * i / 8, y + r * (0.10 + 0.10 * math.sin(i * 1.1 + ph * 6))) for i in range(9)]
        add(smooth_closed(P + [(x + r * 0.60, y + r * 0.58), (x, y + r * 0.80), (x - r * 0.60, y + r * 0.58)]), mix(c, "#1C2230", 0.60))
        add(_ring(x, y + r * 0.58, r * 0.26, 10), mix(c, "#FFFFFF", 0.35))
    else:
        add(_ring(x - r * 0.12, y - r * 0.15, r * 0.74), c if look != "pearl" else mix(c, "#FFFFFF", 0.35))
        add(_ring(x - r * 0.22, y - r * 0.27, r * 0.48), shade(c, 0.14) if look != "pearl" else mix(c, "#FFFFFF", 0.62))
        if look == "marble":
            for j, col in ((0, "#FFFFFF"), (1, shade(c, -0.40))):
                a = ph * TAU + j * 1.9
                P = [(x + r * (0.70 * t * math.cos(a) - 0.26 * math.sin(3.1 * t) * math.sin(a)), y + r * (0.70 * t * math.sin(a) + 0.26 * math.sin(3.1 * t) * math.cos(a))) for t in (-1, -0.6, -0.2, 0.2, 0.6, 1)]
                Q = [(u + r * 0.17 * math.cos(a + 1.57) * math.cos(1.5 * (k - 2.5) / 2.5), v + r * 0.17 * math.sin(a + 1.57) * math.cos(1.5 * (k - 2.5) / 2.5)) for k, (u, v) in enumerate(P)]
                add(smooth_closed(P + Q[::-1]), mix(col, c, 0.15))
    if look != "pit":
        add(_ring(x - r * 0.34, y - r * 0.40, r * 0.19, 9), "#FFFFFF")
        add(_ring(x + r * 0.42, y + r * 0.48, r * 0.12, 8), mix(c, "#FFFFFF", 0.35))
    else:
        add(_ring(x - r * 0.36, y - r * 0.42, r * 0.15, 8), mix(c, "#FFFFFF", 0.70))


def toy_balls(rng, W, H, pal=None):
    p = params.get()
    word_ = _word(rng, 18, 7)
    lines, word, logo = word_
    name, cols, bg = _colors(rng, pal, ("candy", "classic", "pastel", "neon", "retro"))
    film = Film(rng)
    doc = Doc(W, H, bg)
    use = _apart(cols, bg, 0.16)
    use = use if len(use) > 2 else use + [shade(use[0], 0.3), shade(use[0], -0.25)]
    look = _pick("toy_ball", rng.choice(list(BALLS)))
    move = _pick("toy_roll", rng.choice(["jiggle", "rain", "rain", "pop", "ripple"]))
    kind = _pick("brk_type", rng.choice(["chunky", "chunky", "fat", "round", "puffy"]))
    kind = kind if kind in ("chunky", "fat", "round", "puffy", "groovy") else "chunky"
    ink = _pick("brk_ink", rng.choice(["mixed", "mixed", "mixed", "each", "fade"]))
    _back(doc, rng, film, bg, use, W, H, ["plain", "plain", "rays", "rings", "dots", "ribbons", "swirl"])
    m, seed = min(W, H), rng.randrange(10 ** 6)
    longest = max(len(L) for L in lines)
    tall = 28 if logo else {1: 22, 2: 20, 3: 18}.get(longest, 15 if longest <= 6 else 12)
    wide = lambda q: tall * 0.4 if q == " " else _letter(q, kind, tall, seed)[1] + 1.6
    long = max(sum(wide(q) for q in L) for L in lines)
    high = _letter(lines[0][0], kind, tall)[0].shape[0] / FINE - 10 if logo else tall
    lead = high * 1.22
    s = min(W * 0.90 / long, H * 0.80 / (lead * len(lines))) * min(1.6, max(0.35, p.logo_size))
    now = film.now if film.live else None
    ease = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, q)))
    B, no = [], 0
    dice = random.Random(rng.random())
    for r, L in enumerate(lines):
        x0 = -sum(wide(q) for q in L) / 2
        for q in L:
            w = wide(q)
            if q == " ":
                x0 += w
                continue
            A, wd, foot, room = _letter(q, kind, tall, seed)
            g = random.Random(seed + no * 31)
            for layer, gap, R in ((0, 1.12, 0.66), (1, 1.18, 0.62)):          # those behind fill the gaps between those in front
                for j in range(int(high / (gap * 0.866)) + 3):
                    for i in range(int(wd / gap) + 3):
                        a, b = (i + 0.5 * (j % 2) + 0.27 * layer) * gap, (j - 0.5) * gap * 0.866 + 0.3 * layer
                        u, v = int((a + room) * FINE), int((b + foot) * FINE)
                        if not (0 <= v < A.shape[0] and 0 <= u < A.shape[1]) or A[v, u] < (0.10 if layer else -0.05):
                            continue
                        c = use[g.randrange(len(use))] if ink == "mixed" else use[no % len(use)] if ink == "each" else {"white": "#FBFAF5", "gold": "#F2C230"}.get(ink) or mix(use[0], use[1], min(1.0, max(0.0, b / high)))
                        if ink != "mixed":
                            c = shade(c, g.uniform(-0.12, 0.14))
                        B.append((layer, W / 2 + (x0 + 0.8 + a + g.uniform(-0.06, 0.06)) * s, H / 2 + ((r - (len(lines) - 1) / 2) * lead + high / 2 - b + g.uniform(-0.06, 0.06)) * s, R * s * g.uniform(0.92, 1.06), c, g.random(), g.random()))
            no += 1
            x0 += w
    doc.layer("Behind")
    doc.layer("Letters")
    doc.layer("Front")
    _awake(doc, "Behind", film)
    for i in range(int(34 * W * H / m ** 2)):                                 # some that lie about, far and near
        d = dice.random()
        near = i % 9 == 0
        r = s * (0.35 + 0.8 * d if not near else 2.6)
        x, y = W * dice.random(), H * dice.random()
        if near:
            x = W * dice.choice([dice.uniform(-0.02, 0.05), dice.uniform(0.95, 1.02)])
        ph = dice.random()
        if now is not None:
            y = (y + film.free * (1 + round(d)) * (H + 6 * r)) % (H + 6 * r) - 3 * r if move == "rain" else y + 1.2 * r * math.sin(film.glide(4, 1, ph))
        _ball(doc, "Front" if near else "Behind", x, y, r, dice.choice(use), look, ph + (now or 0) * (1 if ph > 0.5 else -1), 0.0 if near else 0.62 * (1 - d), bg)
    for layer, x, y, r, c, q1, ph in sorted(B, key=lambda q: (q[0], q[2])):
        spin = 0.0
        if now is not None:
            if move == "jiggle":
                x, y = x + r * 0.10 * math.sin(film.glide(1.3, 1, ph)), y + r * 0.12 * math.sin(film.glide(1.1, 1, q1))
                spin = 0.04 * math.sin(film.glide(2, 1, ph))
            elif move == "ripple":
                f = math.sin(film.glide(2.4) - x / m * 6)
                y, r = y - r * 0.7 * f, r * (1 + 0.12 * f)
                spin = 0.05 * f
            elif move == "rain":                                              # out below, and in again from above; whole at the start of the loop
                e = 0.10 * (1 - y / H) + 0.07 * q1
                out = max(0.0, (now - 0.34 - 0.10 * q1 - 0.08 * (y / H < 0.5)) / 0.26)
                back = min(1.0, max(0.0, (now - 0.55 - 1.2 * e) / 0.16))
                if out < 1.0 or back <= 0:
                    y, x = y + out ** 2 * H * 1.6, x + (q1 - 0.5) * out * m * 0.15
                    spin = out * (ph - 0.5) * 2
                else:
                    k = 1 - back
                    y = y - (1 - back ** 2) * (H * 1.1 + (H - y) * 0.2) if back < 1 else y - r * 0.0 * k
                    spin = k * (ph - 0.5)
                over = (now - 0.71 - 1.2 * e) / 0.08                          # a small bounce when it lands
                if 0 < over < 1:
                    y -= r * 0.9 * math.sin(math.pi * over) * (0.4 + q1)
            else:
                go = ease((now - 0.36 - 0.03 * q1) / 0.16) * (1 - ease((now - 0.64 - 0.05 * q1) / 0.16))
                dx, dy = x - W / 2, y - H / 2
                x, y, r = x + dx * go * (0.6 + 1.3 * q1) + (ph - 0.5) * go * m * 0.5, y + dy * go * (0.9 + 1.5 * q1) + (q1 - 0.5) * go * m * 0.6, r * (1 + go * (1.4 * ph - 0.3))
                spin = go * (ph - 0.5) * 1.5
        if -3 * r < y < H + 3 * r:
            _ball(doc, "Letters", x, y, r, c if layer else shade(c, -0.22), look, (ph + spin) % 1.0)
    what, it, tags = _titled(word_)
    of = {"pit": "Ball Pit Balls", "gum": "Gumballs", "pearl": "Pearls", "pom": "Pom Poms", "marble": "Marbles", "beach": "Beach Balls", "eyes": "Googly Eyes", "chrome": "Chrome Balls"}.get(look, "Balls")
    title = f"{what} Filled With {name} {of}, 3D Bubble Lettering Made of Little Balls, Colorful Fun Kids Typography"
    return doc, _say("toy_balls", f"{what} in {of}", title, [f"{what} in {of}", f"{of} Lettering", "Letters Made of Balls"], f"{it} filled with {of.lower()}.", ["lettering", "typography", "balls", "spheres", "colorful", "party", "bubble letters", "fun", *of.lower().split(), *tags], use[:6], bg)


# ------------------------------------------------------------------ letters of cubes
def _cube(doc, name, at, c, look, g, sq=1.0, blink=False, d=0.965):
    """One cube with its lower back corner at `at`(0, 0, 0); at(u, v, z) puts a point of it on the page, 0 .. 1 each way."""
    e = (1 - d) / 2
    F = {"left": lambda a, b: at(e + a * d, 1 - e, e + b * d), "right": lambda a, b: at(1 - e, 1 - e - a * d, e + b * d), "top": lambda a, b: at(e + a * d, e + b * d, 1 - e)}
    add = lambda pts, col, round_=True: doc.add(name, Shape((smooth_closed if round_ else polygon)(pts), fill=col))

    def face(f, k, col, soft=0.13):
        """A face, k of its size, with round corners."""
        q, r = (1 - k) / 2, soft
        P = []
        for (a, b), (da, db), (ea, eb) in (((q, q), (0, 1), (1, 0)), ((1 - q, q), (-1, 0), (0, 1)), ((1 - q, 1 - q), (0, -1), (-1, 0)), ((q, 1 - q), (1, 0), (0, -1))):
            P += [(a + da * r, b + db * r), (a + (da + ea) * r * 0.29, b + (db + eb) * r * 0.29), (a + ea * r, b + eb * r)]
        doc.add(name, Shape(polygon([F[f](*p_) for p_ in P]), fill=col, stroke=col, width=rim, join="round"))
    rim = abs(at(1, 0, 0)[0] - at(0, 0, 0)[0]) * 0.030
    tone = {"left": shade(c, -0.10), "right": shade(c, -0.27), "top": shade(c, 0.14)}
    hull = [at(e, 1 - e, e), at(1 - e, 1 - e, e), at(1 - e, e, e), at(1 - e, e, 1 - e), at(e, e, 1 - e), at(e, 1 - e, 1 - e)]
    doc.add(name, Shape(polygon(hull), fill=shade(c, -0.40 if look in ("jelly", "ice") else -0.34), stroke=shade(c, -0.40), width=rim * 1.6, join="round"))
    for f in ("left", "right", "top"):
        face(f, 0.955, tone[f])
    if look in ("jelly", "ice"):                                              # light gathers in it: brighter low down, and a hard shine above
        ice = look == "ice"
        for f, k in (("left", 0.0), ("right", -0.10), ("top", 0.12)):
            face(f, 0.74, mix(tone[f], "#FFFFFF", (0.16 if not ice else 0.34) + k * 0.5), 0.20)
            face(f, 0.46, mix(tone[f], "#FFFFFF", (0.30 if not ice else 0.56) + k * 0.5), 0.22)
        for f, col in (("left", 0.85), ("top", 0.95)):
            add([F[f](a, b) for a, b in ((0.12, 0.62), (0.16, 0.82), (0.24, 0.88), (0.40, 0.88), (0.42, 0.80), (0.27, 0.78), (0.22, 0.62))] if f == "left" else [F[f](a, b) for a, b in ((0.14, 0.14), (0.44, 0.12), (0.46, 0.20), (0.23, 0.23), (0.21, 0.46), (0.13, 0.44))], mix(c, "#FFFFFF", col))
        if ice:
            for _ in range(2):
                a, b = g.uniform(0.3, 0.6), g.uniform(0.15, 0.5)
                f = g.choice(["left", "right"])
                add([F[f](a, b), F[f](a + 0.16, b + 0.20), F[f](a + 0.20, b + 0.36), F[f](a + 0.13, b + 0.22)], "#FFFFFF", False)
    elif look == "wood":
        for f in ("left", "right", "top"):
            for j in range(4):
                y, w = 0.12 + 0.22 * j + g.uniform(-0.03, 0.03), g.uniform(0.012, 0.028)
                L = [(a, y + 0.035 * math.sin(a * 5 + j + g.random())) for a in (0.05, 0.28, 0.5, 0.72, 0.95)]
                add([F[f](a, b) for a, b in L] + [F[f](a, b + w) for a, b in reversed(L)], shade(tone[f], -0.13))
        face_ = [F["left"](a, b) for a, b in ((0.03, 0.95), (0.97, 0.95), (0.97, 0.985), (0.03, 0.985))]
        add(face_, shade(c, 0.32), False)
    elif look == "candy":                                                     # sugar
        for f in ("left", "right", "top"):
            for _ in range(11):
                a, b, w = g.uniform(0.08, 0.92), g.uniform(0.08, 0.92), g.uniform(0.018, 0.040)
                add([F[f](a - w, b), F[f](a, b + w), F[f](a + w, b), F[f](a, b - w)], mix(tone[f], "#FFFFFF", g.uniform(0.45, 0.9)), False)
    elif look == "metal":
        for f, a0 in (("left", 0.10), ("right", 0.30), ("top", 0.05)):
            add([F[f](a, b) for a, b in ((a0, 0.05), (a0 + 0.24, 0.05), (a0 + 0.54, 0.95), (a0 + 0.30, 0.95))], mix(tone[f], "#FFFFFF", 0.42), False)
            add([F[f](a, b) for a, b in ((a0 + 0.32, 0.05), (a0 + 0.38, 0.05), (a0 + 0.68, 0.95), (a0 + 0.62, 0.95))], mix(tone[f], "#FFFFFF", 0.42), False)
    elif look == "dice":
        ink = "#24262D" if luminance(c) > 0.45 else "#FFFFFF"
        S = {1: [(0.5, 0.5)], 2: [(0.27, 0.73), (0.73, 0.27)], 3: [(0.25, 0.75), (0.5, 0.5), (0.75, 0.25)], 5: [(0.26, 0.26), (0.26, 0.74), (0.74, 0.26), (0.74, 0.74), (0.5, 0.5)], 6: [(0.28, 0.22), (0.28, 0.5), (0.28, 0.78), (0.72, 0.22), (0.72, 0.5), (0.72, 0.78)], 4: [(0.27, 0.27), (0.27, 0.73), (0.73, 0.27), (0.73, 0.73)]}
        N = g.sample([1, 2, 3, 4, 5, 6], 3)
        for f, n in zip(("left", "right", "top"), N):
            for a, b in S[n]:
                add([F[f](a + 0.09 * math.cos(TAU * i / 8), b + 0.09 * math.sin(TAU * i / 8)) for i in range(8)], ink)
    elif look == "faces":
        ink = "#24262D" if luminance(c) > 0.10 else "#FFFFFF"
        for a in (0.31, 0.69):
            w, h = 0.062, 0.095 if not blink else 0.014
            add([F["left"](a + w * math.cos(TAU * i / 10), 0.56 + h * math.sin(TAU * i / 10)) for i in range(10)], ink)
            if not blink:
                add([F["left"](a - 0.016 + 0.022 * math.cos(TAU * i / 6), 0.60 + 0.026 * math.sin(TAU * i / 6)) for i in range(6)], "#FFFFFF" if ink != "#FFFFFF" else "#24262D")
            add([F["left"](a + (a - 0.5) * 0.55 + 0.055 * math.cos(TAU * i / 8), 0.38 + 0.034 * math.sin(TAU * i / 8)) for i in range(8)], mix(tone["left"], "#FF5A7A", 0.55))
        if g.random() < 0.6:
            P = [(0.40 + 0.20 * i / 6, 0.40 - 0.085 * math.sin(math.pi * i / 6)) for i in range(7)]
            add([F["left"](*q) for q in P] + [F["left"](a, b + 0.03) for a, b in reversed(P)], ink)
        else:
            add([F["left"](0.5 + 0.055 * math.cos(TAU * i / 8), 0.36 + 0.06 * math.sin(TAU * i / 8)) for i in range(8)], ink)


def toy_cubes(rng, W, H, pal=None):
    p = params.get()
    word_ = _word(rng, 14, 5)
    lines, word, logo = word_
    look = _pick("toy_cube", rng.choice(["jelly", "jelly", "jelly", "ice", "wood", "candy", "metal", "faces", "faces", "dice"]))
    name, cols, bg = _colors(rng, pal, ("candy", "classic", "pastel", "neon", "ocean"))
    film = Film(rng)
    doc = Doc(W, H, bg)
    use = _apart(cols, bg, 0.20)
    use = [c if luminance(c) > 0.035 else shade(c, 0.30) for c in use] or ["#FF5A7A"]
    if look == "ice":
        use = [mix(c, "#9ADCF7", 0.55) for c in use]
    elif look == "wood" and _pick("brk_ink", rng.choice(["wood", "wood", "each"])) in ("wood", "auto"):
        use = ["#D9A566", "#C98F4E", "#E6BC82", "#B97A3E"]
    move = _pick("toy_shake", rng.choice(["wobble", "wobble", "hop", "build", "swell"]))
    ink = _pick("brk_ink", rng.choice(["each", "each", "mixed", "fade"]))
    _back(doc, rng, film, bg, use, W, H, ["plain", "plain", "rays", "rings", "clouds", "bubbles", "dots", "swirl"])
    m, seed = min(W, H), rng.randrange(10 ** 6)
    letters = []
    lead = 9.4
    logo_ = None
    if logo:
        cells, w, h = _dots_of(word_, "block", 1)
        step = max(1, math.ceil(max(w, h) / 26))
        logo_ = {(x // step, y // step) for x, y in cells}
        X, Y = [q[0] for q in logo_], [q[1] for q in logo_]
        letters.append((0.0, 0.0, [(x - (min(X) + max(X)) / 2, max(Y) - y - (max(Y) - min(Y)) / 2) for x, y in logo_], 0))
        long, high = max(X) - min(X) + 1, max(Y) - min(Y) + 1
    else:
        no = 0
        long = max(sum(3.0 if q == " " else 6.3 for q in L) for L in lines)
        high = lead * len(lines) - 2.4
        for r, L in enumerate(lines):
            x = -sum(3.0 if q == " " else 6.3 for q in L) / 2
            for q in L:
                if q == " ":
                    x += 3.0
                    continue
                D = pixelfont.G[q]
                P = [(a, len(D) - 1 - b) for b, row in enumerate(D) for a, on in enumerate(row) if on == "1"]
                x0, x1 = min(a for a, _b in P), max(a for a, _b in P)
                letters.append((x + 3.15, ((len(lines) - 1) / 2 - r) * lead, [(a - (x0 + x1) / 2, b - 3) for a, b in P], no))
                no += 1
                x += 6.3
    across = long * iso.C30 + 1.6
    down = high + 2.6
    s = min(W * 0.90 / across, H * 0.82 / down) * min(1.6, max(0.35, p.logo_size))
    now = film.now if film.live else None
    dice = random.Random(rng.random())
    doc.layer("Shadow")
    doc.layer("Behind")
    doc.layer("Letters")
    _awake(doc, "Behind", film)
    count = 0
    for x0, z0, P, no in letters:
        g = random.Random(seed + 13 * no)
        X0, Y0 = W / 2 + x0 * iso.C30 * s, H / 2 - z0 * s
        wob, up, low = 0.0, 0.0, min(b for _a, b in P)
        if now is not None:
            if move == "wobble":
                wob = 0.055 * math.sin(film.glide(1.4, 1, no * 0.13))
            elif move == "hop":
                q = film.glide(1.5, 1, -no * 0.11)
                up, wob = max(0.0, math.sin(q)) * 1.1, 0.07 * math.cos(q * 2) * (math.sin(q) < 0.2)
        for a, b in sorted(P, key=lambda q: (q[1], q[0])):                    # from below, from the left: how they can be drawn
            count += 1
            q1 = g.random()
            size, rise = 1.0, 0.0
            if now is not None and move == "swell":
                size = 1 + 0.07 * math.sin(film.glide(1.8) - (a + x0) * 0.35 - b * 0.4)
            if now is not None and move == "build":                           # each drops in from above, row by row; the loop starts with all in place
                late = 0.010 * (no % 9) + 0.025 * (b - low) + 0.02 * q1
                out = min(1.0, max(0.0, (now - 0.40 - 0.10 * q1 - 0.008 * no) / 0.10))
                back = min(1.0, max(0.0, (now - 0.56 - late) / 0.09))
                if out >= 1 and back <= 0:
                    continue
                size = 1 - out if back <= 0 else 1.0
                rise = 0.0 if back <= 0 else (1 - back) ** 2 * (H / s * 0.7 + 4)
                if back >= 1 and out >= 1:
                    f = (now - 0.65 - late) / 0.05
                    wob_ = 0.13 * math.sin(math.pi * f) if 0 < f < 1 else 0.0
                    size, rise = 1.0, -wob_ * 0.0
                if size < 0.05:
                    continue
            c = {"mixed": use[g.randrange(len(use))], "fade": mix(use[0], use[1 % len(use)], (b - low) / 6.0 if not logo else 0.5)}.get(ink) or ({"white": "#F4F3EE", "gold": "#F2C230", "one": use[0]}.get(ink) or use[no % len(use)])
            if look == "wood" and ink not in ("white", "gold"):
                c = use[g.randrange(len(use))]
            z = (b - low) * (1 + wob) + low + up + rise + 3.5 * 0.0
            lean = wob * (b - low) * 0.9 if move == "wobble" else 0.0

            def at(u, v, w, a=a, z=z, lean=lean, size=size, wob=wob):
                x, y = iso.P(a - 0.5 + lean + 0.5 + (u - 0.5) * size, v * size - 0.5 * size, z - 0.5 + (0.5 + (w - 0.5) * size) * (1 + wob))
                return X0 + x * s, Y0 + y * s
            blink = now is not None and int(film.now * anim.seconds() * 6 + q1 * 40) % 19 == 0
            _cube(doc, "Letters", at, shade(c, g.uniform(-0.05, 0.06)), look, random.Random(seed + count * 7), blink=blink)
    for i in range(int(11 * W * H / m ** 2)):                                 # loose ones
        q = dice.uniform(0.35, 0.95)
        x, y = W * dice.random(), H * dice.choice([dice.uniform(0.02, 0.16), dice.uniform(0.86, 0.98)])
        ph = dice.random()
        y += s * 0.3 * math.sin(film.glide(4, 1, ph))
        c = mix(dice.choice(use), bg, 0.65 * (1 - q))
        _cube(doc, "Behind", lambda u, v, w, x=x, y=y, q=q: (x + iso.P(u - 0.5, v - 0.5, w - 0.5)[0] * s * q, y + iso.P(u - 0.5, v - 0.5, w - 0.5)[1] * s * q), c, look, random.Random(seed + i))
    what, it, tags = _titled(word_)
    of = {"jelly": "Jelly Cubes", "ice": "Ice Cubes", "wood": "Wooden Cubes", "candy": "Sugar Candy Cubes", "metal": "Metal Cubes", "faces": "Cute Cubes With Faces", "dice": "Dice"}.get(look, "Cubes")
    title = f"{what} Built From {name if look != 'wood' else 'Natural'} {of}, Isometric 3D Lettering, Playful Toy Block Typography"
    return doc, _say("toy_cubes", f"{what} in {of}", title, [f"{what} in {of}", f"{of} Lettering", "3D Cube Letters"], f"{it} built from {of.lower()}.", ["lettering", "typography", "cubes", "isometric", "3d text", "blocks", *of.lower().replace("with ", "").split(), *tags], use[:6], bg)


STYLES = {"brick_train": "A word on a toy brick train (type a word)", "brick_sea": "Toy brick letters under the sea (type a word)", "brick_rows": "Rows of toy brick letters that run past each other (type a word)",
          "toy_beads": "Letters from melting beads and pixel icons (type a word)", "toy_pegs": "Glowing pegs on a dark board (type a word)", "toy_balls": "Letters filled with balls (type a word)", "toy_cubes": "Letters from jelly, ice or wooden cubes (type a word)"}
GENERATORS = {"brick_train": brick_train, "brick_sea": brick_sea, "brick_rows": brick_rows, "toy_beads": toy_beads, "toy_pegs": toy_pegs, "toy_balls": toy_balls, "toy_cubes": toy_cubes}
_TYPE = ("brk_type", "Letters", {**_ANY, **FACES})
_SOLID = ("brk_type", "Letters", {**_ANY, **{k: v for k, v in FACES.items() if k in ("chunky", "fat", "round", "puffy", "groovy")}})
_FACE = ("brk_face", "Letters", {**_ANY, **more.FACES})
_INK = ("brk_ink", "Their color", {**_ANY, "one": "One color", "each": "Every letter another color", "fade": "Fades from top to bottom", "white": "White", "gold": "Gold"})
_MIX = ("brk_ink", "Their color", {**_ANY, "mixed": "All mixed", "each": "Every letter another color", "fade": "Fades from top to bottom", "white": "White", "gold": "Gold"})
_SIGNS = ("toy_signs", "Little pictures", {**_ANY, **SIGNS})
OPTIONS = (
    (("brick_train",), [("brk_ride", "Through", {**_ANY, **RIDES}), _TYPE, *_SPARK, FILM, _COLORS, _TONE, _FINISH]),
    (("brick_sea",), [("brk_sea", "The water", {**_ANY, **SEAS}), ("brk_swim", "Who swims there", {**_ANY, **SWIMS}), _TYPE, _SPARK[0], FILM, _COLORS, _TONE, _FINISH]),
    (("brick_rows",), [("brk_run", "They move (video)", {**_ANY, **RUNS}), ("brk_rows", "Colored", {**_ANY, **ROWS}), ("brk_many", "How many rows", {**_ANY, "few": "A few", "some": "Some", "many": "Many"}), _TYPE, *_SPARK, FILM, _COLORS, _BACK, _TONE, _FINISH]),
    (("toy_beads",), [("toy_bead", "Laid from", {**_ANY, **BEADS}), ("toy_board", "Around it", {**_ANY, **BOARDS}), _SIGNS, _FACE, _INK, ("toy_go", "They move (video)", {**_ANY, **{k: v for k, v in GOES.items() if k != "blink"}}), FILM, _COLORS, _BACK, _TONE]),
    (("toy_pegs",), [("toy_light", "The light (video)", {**_ANY, **LIGHTS}), _SIGNS, ("toy_frame", "Lights round the page", {**_ANY, "yes": "Yes", "no": "No"}), _FACE, _INK, _COLORS, _TONE]),
    (("toy_balls",), [("toy_ball", "Filled with", {**_ANY, **BALLS}), _SOLID, _MIX, ("toy_roll", "They move (video)", {**_ANY, **ROLLS}), FILM, _SCENE, _COLORS, _BACK, _TONE]),
    (("toy_cubes",), [("toy_cube", "Built from", {**_ANY, **CUBES}), _MIX, ("toy_shake", "They move (video)", {**_ANY, **SHAKES}), FILM, _SCENE, _COLORS, _BACK, _TONE]),
)
