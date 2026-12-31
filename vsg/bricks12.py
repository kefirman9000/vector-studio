"""Still more toy letters (type a word, or take a logo of your own).
Of bricks:   brick_balloons - carried by balloons; brick_cake - on a birthday cake; brick_bloom - overgrown with flowers, with butterflies; brick_parade - carried by animals
Of others:   toy_plush - sewn from felt and plush; toy_treats - iced biscuits, doughnuts, chocolate, gummies; toy_domino - standing dominoes that fall over in a wave"""
import math
import random

import numpy as np
import pyclipper as pc

from . import anim, iso, params
from . import bricks9 as more
from . import bricklight as light
from .bricks import BRICK, PLATE, _ANY, _BACK, _COLORS, _FINISH, _TONE, _apart, _colors, _pick, _say, Build, Kit
from .bricks10 import FACES, FILM, _SCENE, _SPARK, _back, _lay, _made, _parts, _start, _thin, _word
from .bricks11 import RIDES, _RIDE, _awake, _strip, _titled
from . import bricks13 as cut
from .bricks5 import Film, _cells, _grid, _stars, _turn
from .bricks7 import FINE, FONT, _far, _letter
from .core import Doc, Path, Shape, luminance, mix, polygon, shade, smooth_closed

TAU, SC = math.tau, 1e6                                                       # areas are kept this fine (coarser, round letters got burrs)
new = lambda: params.get().word_set >= 28                                     # (designs made before stay as they were)
LIFTS = {"party": "Party balloons", "bunch": "A bunch for every letter", "hearts": "Heart balloons", "air": "Hot air balloons"}
SKIES = {"day": "Blue sky", "sunset": "Sunset", "night": "Night", "pink": "Pink sky", "set": "The colors of the set"}
CAKES = {"berry": "Strawberry", "choco": "Chocolate", "vanilla": "Vanilla with sprinkles", "mint": "Mint", "blue": "Blueberry", "rainbow": "Rainbow layers"}
BLOOMS = {"spring": "Spring meadow", "cherry": "Cherry blossom", "jungle": "Jungle", "roses": "Roses", "sun": "Sunflowers"}
PLUSH = {"felt": "Felt with stitches", "plush": "Fluffy plush", "denim": "Denim", "cord": "Corduroy", "dots": "Polka dots", "check": "Gingham", "patch": "Patchwork"}
TREATS = {"cookie": "Iced biscuits", "donut": "Doughnuts", "choco": "Chocolate", "gummy": "Gummies", "waffle": "Waffles with cream", "candy": "Hard candy"}
HOPS = {"bounce": "They bounce", "sway": "They sway", "breathe": "They breathe", "still": "Only what is around them"}
FALLS = {"sweep": "From left to right", "middle": "From the middle", "ring": "From a corner", "still": "They stand"}


def _names(word_):
    lines, word, logo = word_
    return [lines[0][0]] if logo else list(" ".join("".join(L) for L in lines))


# ------------------------------------------------------------------ carried by balloons
def _balloon(kind, film, c, two, ph, line):
    """(cells, middle), the middle at the knot; a string of so many plates hangs from it."""
    R = {"air": 7.0, "hearts": 5.6}.get(kind, 5.0)
    n = int(math.ceil(R * 2.3 / 2)) * 2
    P = _grid(n, R * 3.0)
    x, y, z = P[..., 0] / R, P[..., 1] / R, P[..., 2] / R
    turn = 0.25 * math.sin(film.round(6, 1, ph)) if film.live else 0.0
    if kind == "air":
        k = z - 1.72
        r = np.hypot(x, y)
        w = np.where(k > -0.15, np.sqrt(np.clip(1 - (np.maximum(k, 0) / 0.95) ** 2, 0, 1)), 1 - np.maximum(0, -0.15 - k) ** 1.5 * 0.72)
        bag = (r < w * 0.98) & (k > -0.98) & (k < 0.95)
        a = np.floor((np.arctan2(y, x) / TAU + turn * 0.3 + 1) * 10).astype(int) % 2
        ropes = (np.abs(np.abs(x) - 0.22) < 0.05) & (np.abs(np.abs(y) - 0.22) < 0.05) & (z > 0.45) & (z < 0.80)
        box = (np.maximum(np.abs(x), np.abs(y)) < 0.30) & (z > 0.08) & (z < 0.46)
        band = bag & (np.abs(k - 0.05) < 0.10)
        vox = _cells(bag | ropes | box, np.where(box, 3, np.where(ropes, 4, np.where(band, 2, a))), [c, two, mix(two, "#FFFFFF", 0.5), "#A8703C", "#6A4630"])
        foot = 0.08 * R / PLATE
    else:
        k = z - 1.12
        if kind == "hearts":
            u = np.abs(x * math.cos(0.6) - y * math.sin(0.6))
            d = np.abs(x * math.sin(0.6) + y * math.cos(0.6))
            on = (u * 1.02) ** 2 + (k * 1.02 - 0.72 * np.sqrt(u)) ** 2 + (d * 1.7) ** 2 < 0.86
        else:
            on = x ** 2 + y ** 2 + (k / np.where(k > 0, 1.02, 1.12)) ** 2 < 0.92
        shine = ((x + 0.52) ** 2 + (y - 0.40) ** 2 + (k - 0.50) ** 2 < 0.075) & on
        knot = (np.maximum(np.abs(x), np.abs(y)) < 0.15) & (z < 0.12)
        vox = _cells(on | knot, np.where(knot, 1, np.where(shine, 2, 0)), [c, shade(c, -0.25), mix(c, "#FFFFFF", 0.65)])
        foot = 0
    m = n // 2
    vox = {(a, b, d + line): q for (a, b, d), q in vox.items()}
    for d in range(line + int(foot)):
        vox[m, m, d] = "#F4F3EE" if d % 2 else "#D9DCE4"
    return vox, (m + 0.5, m + 0.5, line * PLATE)


def brick_balloons(rng, W, H, pal=None):
    if new():
        return cut.brick_balloons(rng, W, H, pal)
    word_ = _word(rng, 16, 6)
    lines, word, logo = word_
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("candy", "classic", "pastel", "neon"))
    how = _pick("brk_lift", rng.choice(["party", "party", "bunch", "hearts", "air"]))
    sky = _pick("brk_sky", rng.choice(["day", "day", "sunset", "pink", "night", "set"]))
    kind = _pick("brk_type", rng.choice(["puffy", "puffy", "chunky", "round", "fat"]))
    kind = kind if kind in FACES else "puffy"
    if not p.custom_palette and not p.picks and p.brk_tone == "auto" and sky != "set":
        bg = doc.background = {"day": "#A9DDF6", "sunset": "#FFC39A", "night": "#141C48", "pink": "#FFD0E4"}.get(sky, bg)
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.8), mix(bg, "#FFFFFF", 0.4), mix(bg, "#FF9A7A", 0.3)], W, H, ["clouds", "clouds", "clouds", "rays"] if sky != "night" else ["plain", "clouds", "nebula"])
    use = [c for c in _apart(cols, bg, 0.14) if _far(c, bg) > 110] or ["#E8322E", "#FFD21F", "#1C6FD0"]
    use = use if len(use) > 1 else use + ["#FBFAF5"]
    m, seed = min(W, H), rng.randrange(10 ** 6)
    tall = 24 if logo else 15
    wide = lambda q: tall * 0.45 if q == " " else (_letter(q, kind, tall, seed)[1] + 5.4) * iso.C30
    long = max(sum(wide(q) for q in L) for L in lines)
    high = _letter(lines[0][0], kind, tall)[0].shape[0] / FINE - 10 if logo else tall
    over = {"air": 24, "bunch": 22}.get(how, 19)
    lead = high + over + 1
    s = min(W * 0.92 / long, H * 0.88 / (lead * len(lines) + 4)) * min(1.5, max(0.4, p.logo_size))
    things, balls, no = [], [], 0
    dice = random.Random(rng.random())
    for r, L in enumerate(lines):
        x = -sum(wide(q) for q in L) / 2
        for q in L:
            w = wide(q)
            if q != " ":
                ph = dice.random()
                X = W / 2 + (x + w / 2) * s + s * 0.7 * math.sin(film.glide(6, 1, ph))
                Y = H / 2 + ((r - (len(lines) - 1) / 2) * lead + over / 2) * s + s * (1.5 * math.sin(film.glide(5, 1, ph * 2)) + dice.uniform(-1.3, 1.3))
                swing = 0.10 * math.sin(film.round(4, 1, ph)) if film.live else dice.uniform(-0.08, 0.08)
                c = use[no % len(use)]
                two = use[(no + 1) % len(use)]
                many = {"bunch": 3, "party": 1 if w < tall * 1.25 else 2}.get(how, 1 if not logo else 3)
                many = max(many, round(w / 16)) if how != "bunch" else many
                for i in range(many):
                    e = (i - (many - 1) / 2)
                    kx = e * (5.0 if how == "bunch" else w / many)
                    line = 6 if how == "air" else 9 + (5 if how == "bunch" and i == 1 else 2 * (i % 2))
                    bx, by = X + kx * s, Y - (high / 2 + line * PLATE - 0.4) * s
                    cb = use[(no + i + 1) % len(use)]
                    size = s * (0.92 if how == "bunch" else 1.0)
                    things.append((2 + no * 0.01 + (0.004 if i == 1 else 0.001 * i), 100 + no * 5 + i, "Behind", bx, by, size, lambda cb=cb, two=two, ph=ph, line=line, i=i: _balloon("party" if how == "bunch" else how, film, cb, two if two != cb else "#FFFFFF", ph + i * 0.2, line)))
                    balls.append((bx, by - 6 * s, 5 * s, no * 5 + i))
                things.append((3 + no * 0.01, 1 + no, "Letters", X, Y, s, _made(film, q, kind, tall, seed, c, _turn(swing, 0.0, 0.0))))
                no += 1
            x += w
    for i in range(int(9 * W * H / m ** 2)):                                  # others that are off on their own, and clouds
        ph, d = dice.random(), dice.uniform(0.25, 0.6)
        up = 1
        X = W * dice.random() + m * 0.015 * math.sin(film.glide(5, 1, ph))
        Y = H * 1.15 - (dice.random() + (film.now * up if film.live else 0.0)) % 1.0 * H * 1.3
        c = mix(dice.choice(use), bg, 0.55 - 0.5 * d)
        if i % 3 == 2:
            X = (dice.random() + (film.now if film.live else 0.0)) % 1.0 * W * 1.3 - W * 0.15
            Y = H * dice.choice([dice.uniform(0.02, 0.2), dice.uniform(0.8, 0.98)])
            things.append((-6 + d, 700 + i, "Behind", X, Y, m / 190 * (0.8 + d), lambda ph=ph: more.ball("clouds", film, 9.0, "#FFFFFF", use, "#FFFFFF", ph, 0.0)))
            continue
        things.append((-5 + d, 700 + i, "Behind", X, Y, s * d, _thin(film, lambda c=c, ph=ph: _balloon("party" if how == "bunch" else how, film, c, mix(c, "#FFFFFF", 0.5), ph, 10))))
    _lay(doc, film, things)
    _parts(doc, film, W, H, [b for b in balls if 0 < b[0] < W and 0 < b[1] < H])
    what, it, tags = _titled(word_)
    of = {"hearts": "Heart Balloons", "air": "Hot Air Balloons"}.get(how, "Balloons")
    title = f"{what} Carried by {of} in Toy Brick Letters, Floating 3D Typography in the Sky, Playful Birthday and Party Lettering"
    return doc, _say("brick_balloons", f"{what} With {of}", title, [f"{what} With {of}", "Letters on Balloons", "Floating Toy Brick Word"], f"{it} in toy bricks, carried through the sky by {of.lower()}.", ["lettering", "typography", "balloons", "sky", "birthday", "party", "celebration", "floating", "clouds", *of.lower().split(), *tags], use[:6], bg)


# ------------------------------------------------------------------ on a cake
#            sponge, cream between, icing, drips, the plate's rim, what lies on it
_CAKE = {"berry": ("#F3C98B", "#FFF6EC", "#FF9FC0", "#F0417A", "#E8243C"), "choco": ("#7A4526", "#F3E2CC", "#5A2F1A", "#8E5A34", "#E8243C"), "vanilla": ("#F6D79C", "#FFFFFF", "#FFF7E6", "#FFD36E", "#36B5E8"), "mint": ("#6A3F28", "#EFFFF6", "#A6E8CE", "#3FBF95", "#5A2F1A"),
         "blue": ("#F3D3A0", "#FFFFFF", "#A9C2FF", "#5470E0", "#3A3FA8"), "rainbow": ("#F0304E", "#FFFFFF", "#FFFFFF", "#7AD0F0", "#FFD21F")}


def brick_cake(rng, W, H, pal=None):
    word_ = _word(rng, 14, 6)
    lines, word, logo = word_
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("candy", "pastel", "classic", "neon"))
    taste = _pick("brk_cake", rng.choice(["berry", "berry", "choco", "vanilla", "mint", "blue", "rainbow"]))
    taste = taste if taste in _CAKE else "berry"
    kind = _pick("brk_type", rng.choice(["chunky", "chunky", "round", "fat", "puffy", "slab"]))
    kind = kind if kind in FACES else "chunky"
    sponge, cream, icing, drip, fruit = _CAKE[taste]
    fresh = new()
    if fresh:
        kind = _pick("brk_type", rng.choice(["chunky", "round", "round", "block"]))
        kind = kind if kind in FACES else "round"
        use = cut.lively(rng, cols, bg)
    _back(doc, rng, film, bg, use, W, H, ["rays", "rays", "dots", "plain", "rings", "swirl", "bubbles"])
    seed, m = rng.randrange(10 ** 6), min(W, H)
    letters = _names(word_)
    tall = 26 if logo else 20 if fresh else 15
    wide = [4.5 if q == " " else _letter(q, kind, tall, seed)[1] + (2.6 if fresh else 1.8) for q in letters]
    room = 9 if fresh else 7
    long, deep = int(round(sum(wide))) + 2 * room, 30 if fresh else 20
    floors = 33 if fresh else 24                                                               # plates high
    top = floors * PLATE
    s = min(W * 0.90 / ((long + deep + 8) * iso.C30), H * 0.86 / ((long + deep + 8) * iso.S30 + top + tall * 0.9)) * min(1.4, max(0.5, p.logo_size))
    ox, oy = W / 2, H / 2 + (top + tall) * s * 0.40
    at = lambda u, v, z: (ox + iso.P(u, v, z)[0] * s, oy + iso.P(u, v, z)[1] * s)
    dice = random.Random(seed)
    RAIN = ["#F0304E", "#FF9A1E", "#FFD21F", "#35B44A", "#2F8FE0", "#8A4BD0"]

    def cake():
        g, vox = random.Random(seed), {}
        x0, y0 = 4, 4
        for x in range(long + 8):                                             # the plate it stands on
            for y in range(deep + 8):
                if min(x, long + 7 - x) + min(y, deep + 7 - y) > 2:
                    rim = x < 1 or y < 1 or x > long + 6 or y > deep + 6
                    vox[x, y, 0] = shade("#EDEFF6", -0.10) if rim else "#F7F8FC"
        run = [4 + g.randrange(8) for _ in range(2 * (long + deep))]
        if fresh:                                                             # it runs down in tongues, longer in their middle
            run, q = [], 0
            while len(run) < 2 * (long + deep):
                w, far = g.choice([4, 5, 6]), g.randrange(7, 20)
                run += [max(5, round(far * math.sin(math.pi * (i + 0.9) / (w + 0.8)) ** 0.55)) for i in range(w)] + [5]
        for x in range(long):
            for y in range(deep):
                if min(x, long - 1 - x) + min(y, deep - 1 - y) < 1:
                    continue
                edge = min(x, long - 1 - x, y, deep - 1 - y) < 1 or min(x, long - 1 - x) + min(y, deep - 1 - y) < 2
                for z in range(1, floors + 1):
                    if not edge and z < floors:
                        continue
                    k = x + y if x >= y else y + long
                    low = floors - run[(k if fresh else k // 2) % len(run)]
                    if z > low:
                        c = icing if z > low + 1 or taste != "vanilla" else shade(icing, -0.08)
                    elif taste == "rainbow":
                        c = RAIN[(z - 1) * 6 // floors]
                    else:
                        c = cream if z in ((8, 9, 16) if not fresh else (10, 11, 12)) else fruit if fresh and z == 9 and taste != "choco" else shade(sponge, -0.05 if (x * 3 + y * 5 + z) % 7 == 0 and not fresh else 0.0)
                    vox[x + x0, y + y0, z] = c
        for q in range(0, 2 * (long + deep), 3):                              # little heaps of cream along the edge
            x, y = (q % long, 0 if q < long else deep - 1) if q < 2 * long else (0 if q < 2 * long + deep else long - 1, (q - 2 * long) % deep)
            x, y = min(long - 3, max(1, x)), min(deep - 3, max(1, y))
            for a in (0, 1):
                for b in (0, 1):
                    vox[x + x0 + a, y + y0 + b, floors + 1] = cream if taste != "choco" else "#F3E2CC"
            vox[x + x0, y + y0 + 1, floors + 2] = cream if taste != "choco" else "#F3E2CC"
        for _ in range(int(long * deep * (0.035 if fresh else 0.07))):                              # sprinkles
            x, y = g.randrange(3, long - 3), g.randrange(3, deep - 3)
            vox.setdefault((x + x0, y + y0, floors + 1), g.choice(RAIN if taste in ("vanilla", "rainbow", "choco") else [drip, "#FFFFFF", fruit]))
        for x in range(1, long + 7, 4):                                       # pearls round the foot
            vox[x, deep + 4, 1] = vox[x, deep + 4, 2] = drip
        for y in range(1, deep + 5, 4):
            vox[long + 4, y, 1] = vox[long + 4, y, 2] = drip
        return vox, ((long + 8) / 2, (deep + 8) / 2, 0)
    things = [(0.0, 1, "Behind", *at(0, 0, 0), s, _thin(film, cake) if long > 80 else cake)]

    def candle(c, two, ph):
        vox = {}
        for x in (0, 1):
            for y in (0, 1):
                for z in range(48 if fresh else 36):
                    vox[x, y, z] = c if (z + x) // 3 % 2 else two
        if fresh:
            return vox, (1, 1, 0)
        h = 5 + (int(film.n * 7 + ph * 10) % 3 if film.live else int(ph * 3))
        for z in range(h):
            lean = 1 if film.live and (film.n + int(ph * 9)) % 4 == 0 and z > h - 3 else 0
            vox[lean, 1, 36 + z] = "#FF8A1E" if z < 2 else "#FFD23E" if z < h - 1 else "#FFF3B0"
            if 0 < z < h - 2:
                vox[1, 1, 36 + z] = vox[0, 0, 36 + z] = "#FFB01E"
                vox[1, 0, 36 + z] = "#FF8A1E"
        return vox, (1, 1, 0)

    def berry():
        vox = {}
        for z in range(9):
            r = 2.1 * math.sin(math.pi * min(1, (z + 1.3) / 10)) ** 0.6 * (1 - z * 0.045)
            for x in range(-2, 3):
                for y in range(-2, 3):
                    if x * x + y * y <= r * r + 0.2:
                        vox[x, y, z] = "#FFE79A" if taste != "blue" and (x * 3 + y * 5 + z * 2) % 7 == 0 else fruit if taste != "choco" else "#E8243C"
        for x, y in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            vox[x, y, 9] = "#3FA84A"
        return vox, (0.5, 0.5, 0)
    for i in range(max(3, int(long / 9))):                                    # candles behind the word, fruit before it
        u = -long / 2 + 5 + (long - 10) * i / max(1, int(long / 9) - 1 if long / 9 >= 3 else 2)
        c = use[i % len(use)]
        things.append((1 + i * 0.01, 20 + i, "Behind", *at(u, -deep / 2 + 4, top + PLATE), s, lambda c=c, i=i: candle(c, "#FFFFFF" if _far(c, "#FFFFFF") > 120 else "#FF5A7A", (i * 0.37) % 1)))
    for i in range(max(3, int(long / 8))):
        u = -long / 2 + 5 + (long - 10) * i / max(1, max(3, int(long / 8)) - 1)
        things.append((5 + i * 0.01, 60 + i, "Front", *at(u, deep / 2 - 4, top + PLATE), s * 0.92, berry))
    if fresh:                                                                 # flames without edges
        F = [(0.0, -1.0), (0.10, -0.72), (0.30, -0.38), (0.42, -0.02), (0.36, 0.30), (0.16, 0.46), (-0.16, 0.46), (-0.36, 0.30), (-0.42, -0.02), (-0.24, -0.36), (-0.06, -0.70)]
        for i in range(max(3, int(long / 9))):
            u = -long / 2 + 5 + (long - 10) * i / max(1, int(long / 9) - 1 if long / 9 >= 3 else 2)
            X, Y = at(u, -deep / 2 + 4, top + PLATE + 48 * PLATE)

            def flame(d, name_, X, Y, r, i=i):
                lean = 0.22 * math.sin(film.round(0.7, 1, i * 0.37)) if film.live else 0.06
                tip = 1.0 + (0.14 * math.sin(film.round(0.45, 1, i * 0.61)) if film.live else 0.0)
                for k, dy, q in ((1.0, 0.0, "#FF7A1E"), (0.72, 0.10, "#FFB62E"), (0.42, 0.20, "#FFF0A8")):
                    d.add(name_, Shape(smooth_closed([(X + r * (x * k + lean * max(0.0, 0.3 - y) * k), Y - 0.55 * r + r * (y * k * (tip if y < 0 else 1) + dy)) for x, y in F]), fill=q))
            if cut.pure():
                from . import bricks15
                things.append((1 + i * 0.01 + 0.005, 700 + i, "Behind", X, Y + 0.2 * s, s, bricks15.flame((film.n if film.live else 0) + i)))
                continue
            things.append((1 + i * 0.01 + 0.005, 700 + i, "Behind", X, Y, 3.4 * s, lambda flame=flame: (None, flame)))
    ink = [c for c in _apart([*use, "#FBFAF5"], icing, 0.10) if _far(c, icing) > 150 and _far(c, bg) > 80] or ["#E8322E", "#1C6FD0", "#FFD21F"]
    ink = ink if len(ink) > 1 else ink + [shade(ink[0], 0.35 if luminance(ink[0]) < 0.4 else -0.35)]
    u = -sum(wide) / 2
    for i, (q, w) in enumerate(zip(letters, wide)):
        if q != " ":
            X, Y = at(u + w / 2, 0.5, top + PLATE + tall / 2)
            hop = max(0.0, math.sin(film.glide(1.8, 1, -i * 0.10)))
            things.append((3 + i * 0.01, 200 + i, "Letters", X, Y - 1.1 * s * hop, s, _made(film, q, kind, tall, seed, ink[i % len(ink)], _turn(0.0, 0.0), "none") if not fresh else cut.clean(film, q, kind, tall, seed, ink[i % len(ink)], cut.rim(ink[i % len(ink)]))))
        u += w
    for i in range(int(46 * W * H / m ** 2)):                                 # confetti
        x, y, q = dice.random(), dice.random(), dice.uniform(0.35, 1.0)
        X, Y = W * x + m * 0.02 * math.sin(film.flow(3, 1, x)), (y + (film.free * (1 + round(q)) if film.live else 0.0)) % 1.0 * H * 1.1 - H * 0.05
        c, a = dice.choice([*use, "#FFD21F", "#FFFFFF"]), dice.uniform(0, TAU)

        def bit(d, name_, X, Y, _s, c=c, a=a, q=q):
            r = m * 0.008 * q
            d.add(name_, Shape(polygon([(X + r * math.cos(a) * u_ - r * math.sin(a) * v_ * 0.5, Y + r * math.sin(a) * u_ + r * math.cos(a) * v_ * 0.5) for u_, v_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), fill=c))
        things.append((-3 if i % 6 else 9, 400 + i, "Behind" if i % 6 else "Front", X, Y, 1.0, lambda bit=bit: (None, bit)))
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    what, it, tags = _titled(word_)
    of = {"berry": "Strawberry", "choco": "Chocolate", "vanilla": "Vanilla", "mint": "Mint", "blue": "Blueberry", "rainbow": "Rainbow"}[taste]
    title = f"{what} on a {of} Birthday Cake Built From Toy Bricks, 3D Letters With Candles and Confetti, Playful Isometric Party Typography"
    return doc, _say("brick_cake", f"{what} on a Cake", title, [f"{what} Birthday Cake", "Letters on a Cake", "Toy Brick Cake Lettering"], f"{it} on a {of.lower()} cake of toy bricks, with candles.", ["lettering", "typography", "cake", "birthday", "party", "candles", "confetti", "celebration", "dessert", "anniversary", of.lower(), *tags], [icing, drip, sponge, *ink[:3]], bg)


# ------------------------------------------------------------------ in bloom
_BLOOM = {"spring": ("#5CBF4A", ["#FF7AB8", "#FFD21F", "#FFFFFF", "#8A6BFF"], ["#DDF3D0", "#CFEAF8", "#FFF3CF"]), "cherry": ("#8A5F42", ["#FFB3D1", "#FF8FBC", "#FFE1EC"], ["#FFEAF2", "#DDEEFB", "#F3E6F8"]), "jungle": ("#1F8A4A", ["#FF4B3E", "#FF9A1E", "#FF3E93", "#FFD21F"], ["#0E3B34", "#0B2F3A", "#12402A"]),
          "roses": ("#2F7F3A", ["#E0243A", "#FF7A93", "#FFF3F0"], ["#FBE6E4", "#2A1220", "#F4EADB"]), "sun": ("#4E9A3A", ["#FFC21E", "#FFD94A", "#FF9A1E"], ["#BFE6F7", "#FFF0C4", "#1E3A5A"])}


def _flower(film, look, c, ph, R=4.2):
    n = int(math.ceil(R * 2.2 / 2)) * 2
    P = _grid(n, R * 2.2)
    up = P.shape[2] * PLATE / 2
    x, y, z = P[..., 0] / R, P[..., 1] / R, (P[..., 2] - up) / R              # it looks at us: its face lies across +v
    a, r = np.arctan2(z, x) + 0.12 * math.sin(film.round(4, 1, ph)) + ph, np.hypot(x, z)
    k = {"sun": 11, "roses": 5}.get(look, 5)
    if look == "roses":
        on = r ** 2 + (y * 1.5) ** 2 < 0.72
        coil = np.floor(r * 5.5 + a / TAU * 2) % 2
        return _cells(on, np.where(coil > 0, 1, 0), [c, shade(c, -0.22)]), (n / 2, n / 2, up)
    leaf = (r < 0.60 + 0.38 * np.abs(np.cos(a * k / 2))) & (np.abs(y) < 0.16)
    heart = r ** 2 + (np.maximum(y, 0) * 1.4) ** 2 < (0.46 if look == "sun" else 0.34) ** 2
    return _cells(leaf | heart & (y > -0.16), np.where(heart, 2, np.where(np.cos(a * k) < -0.55, 1, 0)), [c, shade(c, -0.14), "#6A3F1E" if look == "sun" else "#FFC21E" if _far(c, "#FFC21E") > 160 else "#8A4A20"]), (n / 2, n / 2, up)


def _butterfly(film, c, two, ph):
    R = 8.0
    n = 18
    P = _grid(n, R * 2)
    up = P.shape[2] * PLATE / 2
    x, y, z = P[..., 0] / R, P[..., 1] / R, (P[..., 2] - up) / R
    fold = 0.35 + 0.65 * abs(math.sin(film.round(0.8, 1, ph))) if film.live else 0.8 + 0.2 * ph
    u = np.abs(x) / fold                                                      # the wings, folded more or less
    lie = np.abs(y - 0.55 * np.abs(x) * (1 - fold) / fold) < 0.13
    wing = ((u - 0.52) / 0.46) ** 2 + ((z - 0.32) / 0.50) ** 2 < 1
    low = ((u - 0.40) / 0.36) ** 2 + ((z + 0.42) / 0.38) ** 2 < 1
    body = (np.abs(x) < 0.12) & (np.abs(y) < 0.14) & (np.abs(z) < 0.62)
    spot = ((u - 0.58) / 0.20) ** 2 + ((z - 0.36) / 0.22) ** 2 < 1
    edge = wing & (((u - 0.52) / 0.46) ** 2 + ((z - 0.32) / 0.50) ** 2 > 0.66)
    return _cells((wing | low) & lie | body, np.where(body, 3, np.where(edge, 2, np.where(spot, 1, 0))), [c, two, shade(c, -0.35), "#2A2430"]), (n / 2, n / 2, up)


def brick_bloom(rng, W, H, pal=None):
    word_ = _word(rng, 18, 7)
    lines, word, logo = word_
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("pastel", "candy", "classic", "retro"))
    look = _pick("brk_bloom", rng.choice(["spring", "spring", "cherry", "jungle", "roses", "sun"]))
    look = look if look in _BLOOM else "spring"
    kind = _pick("brk_type", rng.choice(["chunky", "chunky", "round", "fat", "puffy", "slab", "groovy"]))
    kind = kind if kind in FACES else "chunky"
    green, petals, grounds = _BLOOM[look]
    own = p.custom_palette or p.picks or p.brk_colors != "auto"
    fresh = new()
    if fresh:
        kind = _pick("brk_type", rng.choice(["round", "round", "chunky", "block"]))
        kind = kind if kind in FACES else "round"
    if not own and p.brk_tone == "auto":
        bg = doc.background = rng.choice(grounds)
    if own:
        petals = [c for c in _apart(cols, bg, 0.1) if _far(c, bg) > 100] or petals
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.6), mix(bg, petals[0], 0.5), mix(bg, green, 0.5)], W, H, ["plain", "rays", "rings", "clouds", "dots", "ribbons"])
    m, seed = min(W, H), rng.randrange(10 ** 6)
    ink = {"cherry": ["#8A5F42", "#A3714E"], "roses": [green, shade(green, 0.12)], "jungle": [green, shade(green, 0.14)]}.get(look, [green, shade(green, 0.12)])
    body = _pick("brk_ink", rng.choice(["leaf", "leaf", "white", "each", "each"] if luminance(bg) < 0.45 else ["leaf", "leaf", "leaf", "each", "each"]))
    if fresh and body == "each":
        ink = [c for c in cut.lively(rng, cols, bg) if _far(c, green) > 120] or ink
    elif body == "white":
        ink = ["#FBFAF5"] if luminance(bg) < 0.6 else ["#FFFFFF", "#F6EFE0"]
    elif body == "each":
        ink = [c for c in _apart(cols, bg, 0.1) if _far(c, bg) > 130] or ink
    elif body == "gold":
        ink = ["#F2C230"]
    elif body == "one":
        ink = [max(use, key=lambda c: _far(c, bg))]
    tall = 28 if logo else 18 if len(max(lines, key=len)) <= 6 else 15
    tall += 4 if fresh and not logo else 0
    wide = lambda q: tall * 0.42 if q == " " else (_letter(q, kind, tall, seed)[1] + 5.0) * iso.C30
    long = max(sum(wide(q) for q in L) for L in lines)
    high = _letter(lines[0][0], kind, tall)[0].shape[0] / FINE - 10 if logo else tall
    lead = high * 1.36 + 4
    s = min(W * 0.86 / long, H * 0.76 / (lead * len(lines) + 4)) * min(1.6, max(0.35, p.logo_size))
    dice = random.Random(rng.random())
    things, no = [], 0
    for r, L in enumerate(lines):
        x = -sum(wide(q) for q in L) / 2
        for q in L:
            w = wide(q)
            if q != " ":
                X = W / 2 + (x + w / 2) * s
                Y = H / 2 + (r - (len(lines) - 1) / 2) * lead * s + s * 0.6 * math.sin(film.glide(5, 1, no * 0.13))
                c = ink[no % len(ink)]
                g = random.Random(seed + no * 7)
                o = [g.uniform(0, 6) for _ in range(4)]
                vine, lit = (green, shade(green, 0.22)) if _far(c, green) > 90 else (shade(green, -0.28), shade(green, 0.30))

                def paint(Q, c=c, o=o, vine=vine, lit=lit):                   # leaves that climb over it
                    a = np.sin(0.75 * Q[..., 0] + o[0] + 1.6 * np.sin(0.5 * Q[..., 2] + o[1])) + np.sin(0.85 * Q[..., 2] + o[2] + 1.2 * np.sin(0.7 * Q[..., 0] + o[3]))
                    k = np.sin(Q[..., 0] * 2.1 + Q[..., 2] * 1.7 + Q[..., 1])
                    return np.where(a > 1.02, np.where(k > 0.2, 2, 1), 0), [c, vine, lit]
                if fresh:
                    climb = lambda a, b, d, front, o=o, vine=vine, lit=lit: ((lit if (a * 3 + b) % 5 < 2 else vine) if math.sin(0.55 * a + o[0] + 1.6 * math.sin(0.16 * b + o[1])) + math.sin(0.27 * b + o[2] + 1.2 * math.sin(0.5 * a + o[3])) > 1.15 else front)
                    things.append((1 + no * 0.01, 1 + no, "Letters", X, Y, s, cut.clean(film, q, kind, tall, seed, c, None, 3, climb)))
                else:
                    things.append((1 + no * 0.01, 1 + no, "Letters", X, Y, s, _made(film, q, kind, tall, seed, c, _turn(0.0, 0.0), "none", paint)))
                A, wd, foot, room = _letter(q, kind, tall, seed)
                taken = []
                for _ in range(200):                                          # flowers sit on its front, most of them at its edge
                    if len(taken) >= ((5 if fresh else 3) if not logo else 14):
                        break
                    a, b = g.uniform(0, wd), g.uniform(0, high)
                    i, j = int((a + room) * FINE), int((b + foot) * FINE)
                    if not (0 <= j < A.shape[0] and 0 <= i < A.shape[1]) or not -0.3 < A[j, i] < 0.9 or any(math.hypot(a - u, b - v) < 5.2 for u, v in taken):
                        continue
                    taken.append((a, b))
                    dx, dy = iso.P(a - wd / 2, 1.6, b - high / 2)
                    pc_, ph, R = g.choice(petals), g.random(), g.choice([1.0, 0.8, 1.2])
                    grow = 1.0 + (0.10 * math.sin(film.glide(3, 1, ph)) if film.live else 0.0)
                    things.append((2 + no * 0.01, 1000 + no * 40 + len(taken), "Front", X + dx * s, Y + dy * s, s * (0.52 if not fresh else 0.40) * R * grow, lambda pc_=pc_, ph=ph: _flower(film, look, pc_, ph)))
                no += 1
            x += w
    if fresh:                                                                 # flowers and leaves grow in from two corners
        g = random.Random(seed + 5)
        for k, (cx, cy, dx, dy) in enumerate(((0, 0, 1, 1), (W, H, -1, -1), (W, 0, -1, 1), (0, H, 1, -1))):
            much = 1.0 if k < 2 else 0.55
            for i in range(int(15 * much) + 3):
                a, r = g.uniform(0.02, 0.98) * math.pi / 2, m * 0.31 * much * g.uniform(0.0, 1.0) ** 0.7
                X, Y = cx + dx * r * math.cos(a) * 1.25, cy + dy * r * math.sin(a)
                ph, q = g.random(), g.uniform(0.75, 1.25) * (1.25 - 0.55 * r / (m * 0.31))
                Y += m * 0.004 * math.sin(film.glide(4, 1, ph))
                if i % 5 < 2:
                    a = math.atan2(dy * math.sin(a), dx * math.cos(a)) + g.uniform(-0.5, 0.5)

                    def leaf(d, name_, X, Y, z, a=a, c=g.choice([green, shade(green, 0.14), shade(green, -0.14)])):
                        ca, sa = math.cos(a), math.sin(a)
                        P = [(t, 0.30 * math.sin(math.pi * t) ** 0.8) for t in (i / 10 for i in range(11))]
                        f = lambda x, y: (X + z * (x * ca - y * sa), Y + z * (x * sa + y * ca))
                        d.add(name_, Shape(polygon([f(x, y) for x, y in P] + [f(x, -y) for x, y in reversed(P)]), fill=c))
                        d.add(name_, Shape(polygon([f(x, y) for x, y in P] + [f(1, 0), f(0, 0)]), fill=shade(c, -0.12)))
                    if cut.pure():
                        from . import bricks15
                        things.append((-2 + i * 0.001, 1500 + k * 40 + i, "Behind", X, Y, m * 0.15 * q / 12, bricks15.leaf(g.choice([green, shade(green, 0.14), shade(green, -0.14)]), -a, 12.0)))
                        continue
                    things.append((-2 + i * 0.001, 1500 + k * 40 + i, "Behind", X, Y, m * 0.15 * q, lambda leaf=leaf: (None, leaf)))
                    continue
                c = g.choice(petals)
                c = c if _far(c, bg) > 90 else petals[0]
                things.append((-1 + i * 0.001, 1500 + k * 40 + i, "Behind", X, Y, m / 95 * q, lambda c=c, ph=ph: _flower(film, look, c, ph)))
    wings = [c for c in (petals if not fresh else [*petals, "#FF9A1E", "#4FB3FF"]) if not fresh or _far(c, "#FFFFFF") > 150 and _far(c, bg) > 120] or petals
    for i in range(int((7 if not fresh else 5) * (W * H / m ** 2) ** 0.7)):                         # butterflies
        ph, q = dice.random(), dice.choice([0.7, 0.9, 1.2])
        a = film.glide(9, dice.choice([-1, 1]), ph)
        cx, cy = W * dice.uniform(0.08, 0.92), H * dice.choice([dice.uniform(0.08, 0.26), dice.uniform(0.74, 0.92)])
        X, Y = cx + m * 0.09 * math.cos(a), cy + m * 0.05 * math.sin(2 * a)
        c, two = dice.sample(wings, 2) if len(wings) > 1 else (wings[0], "#FFFFFF")
        c = c if _far(c, bg) > 110 else shade(c, -0.35)
        things.append((6 + i * 0.01, 600 + i, "Front", X, Y, m / 190 * q, lambda c=c, two=two, ph=ph: _butterfly(film, c, two, ph)))
    for i in range(int(20 * W * H / m ** 2)):                                 # loose flowers, and petals that come down
        ph, q = dice.random(), dice.uniform(0.18, 0.5)
        X = W * dice.random() + m * 0.03 * math.sin(film.flow(5, 1, ph))
        Y = (dice.random() + (film.free if film.live else 0.0)) % 1.0 * H * 1.16 - H * 0.08
        c = mix(dice.choice(petals), bg, 0.5 - 0.6 * q)
        things.append((-5 + q, 700 + i, "Behind", X, Y, m / 150 * q, _thin(film, lambda c=c, ph=ph: _flower(film, look, c, ph))))
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    what, it, tags = _titled(word_)
    of = {"spring": "Spring Flowers", "cherry": "Cherry Blossoms", "jungle": "Jungle Flowers", "roses": "Roses", "sun": "Sunflowers"}[look]
    title = f"{what} in Toy Brick Letters Overgrown With {of}, Floral 3D Typography With Leaves and Butterflies, Playful Botanical Lettering"
    return doc, _say("brick_bloom", f"{what} With {of}", title, [f"{what} With {of}", "Floral Brick Letters", "Letters in Bloom"], f"{it} in toy bricks, overgrown with {of.lower()}.", ["lettering", "typography", "flowers", "floral", "spring", "botanical", "butterflies", "leaves", "garden", "nature", *of.lower().split(), *tags], [*petals, *ink][:6], bg)


# ------------------------------------------------------------------ a parade of animals
def brick_parade(rng, W, H, pal=None):
    from .bricks2 import ANIMALS
    word_ = _word(rng, 12, 5)
    lines, word, logo = word_
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("candy", "classic", "retro", "pastel"))
    land = _pick("brk_ride", rng.choice(["meadow", "meadow", "snow", "desert", "autumn", "candy", "night"]))
    land = land if land in _RIDE else "meadow"
    kind = _pick("brk_type", rng.choice(["chunky", "chunky", "round", "fat", "puffy", "block"]))
    kind = kind if kind in FACES else "chunky"
    if not p.custom_palette and not p.picks and p.brk_tone == "auto":
        bg = doc.background = _RIDE[land][3]
    if land == "night":
        _stars(doc, random.Random(rng.random()), "#0B1030", W, H)
        doc.layers.sort(key=lambda q: q[0] != "Stars")
    else:
        _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.7), mix(bg, "#FFB37A", 0.5), mix(bg, "#7A9CFF", 0.4)], W, H, ["clouds", "clouds", "rays", "plain"])
    seed, m = rng.randrange(10 ** 6), min(W, H)
    letters = [q for q in _names(word_) if q != " "]
    fresh = new()
    if fresh:
        kind = _pick("brk_type", rng.choice(["round", "round", "chunky", "block"]))
        kind = kind if kind in FACES else "round"
        cols = cut.lively(rng, cols, _RIDE[land][0])
    tall = 26 if logo else 17 if fresh else 14
    k = 0.95 if fresh else 0.86                                                                  # how large the animals are beside the letters
    who = [q for q in ANIMALS if q in PARADE]
    dice = random.Random(rng.random())
    dice.shuffle(who)
    who = who or list(ANIMALS)
    beasts = []
    for i in range(len(letters)):
        c = (cols[i % len(cols):] + cols[:i % len(cols)]) * 3
        vox = ANIMALS[who[i % len(who)]][1](c[:6])
        X, Y, Z = ([q[j] for q in vox] for j in range(3))
        mx, my = (min(X) + max(X) + 1) / 2, (min(Y) + max(Y) + 1) / 2
        back = max((z for x, y, z in vox if abs(x + 0.5 - mx) < 2.6), default=max(Z)) + 1
        beasts.append((vox, mx, my, back * BRICK * k, (max(X) - min(X) + 1) * k))
    wide = [max(b[4] + 1.5, _letter(q, kind, tall, seed)[1] + (3 if not fresh else 4)) for q, b in zip(letters, beasts)]
    total = sum(wide)
    up = max(b[3] for b in beasts)
    s = min(W * 0.92 / ((total + 14) * iso.C30), H * 0.90 / ((total + 8) * iso.S30 + tall + up)) * min(1.4, max(0.5, p.logo_size))
    s = min(s, m / 38)
    ox, oy = W / 2, H / 2 + (tall + up) * s * 0.40
    at = lambda u, v, z: (ox + iso.P(u, v, z)[0] * s, oy + iso.P(u, v, z)[1] * s)
    long, broad = 12, 48
    pieces = 2 * math.ceil(max(W / (iso.C30 * s) / 2 + 40, 40) / long)
    period = max(4, min(8, pieces))
    run = (film.now * max(1, round(anim.seconds() * 5 / (period * long) + 0.3)) * period * long) if film.live else 0.0
    things = []

    def path(no):                                                             # the strip of the train, with a path of slabs instead of the track
        ballast = _RIDE[land][2]
        vox = {(x, y, z): c for (x, y, z), c in _strip(no, land, long, broad, seed).items() if not (z >= 2 and abs(y - broad // 2 - 0.5) < 5)}
        for x in range(long):
            for y in range(broad):
                if abs(y - broad // 2 - 0.5) < 5.2:
                    vox[x, y, 0] = vox[x, y, 1] = mix(ballast, "#FFFFFF", 0.18 if (x // 4 + y // 3) % 2 else 0.05)
        return vox, (long / 2, broad / 2 + 1, 2 * PLATE)
    for i in range(-pieces // 2 - period, pieces // 2 + 2):
        u = i * long - run % (period * long) + period * long / 2
        X, Y = at(u + long / 2, 0, 0)
        if not film.live and not (-(long + broad) * 0.5 * s < X < W + (long + broad) * 0.5 * s and -(long + broad) * 0.4 * s < Y < H + (long + broad) * 0.4 * s):
            continue
        things.append((-5 + u / 10000, 5000 + i, "Behind", X, Y, s, _thin(film, lambda no=i % period: path(no))))
    ink = [c for c in _apart(cols, _RIDE[land][0], 0.12) if _far(c, _RIDE[land][0]) > 120 and _far(c, bg) > 90] or ["#E8322E", "#1C6FD0", "#FFD21F"]
    ink = ink if len(ink) > 1 else ink + [shade(ink[0], -0.35 if luminance(ink[0]) > 0.3 else 0.4)]
    if fresh:                                                                 # each in the shade of its load
        ink = dice.sample(ink, len(ink))
    u = -total / 2
    for i, (q, w, b) in enumerate(zip(letters, wide, beasts)):
        vox, mx, my, back, _w = b
        hop = abs(math.sin(film.glide(1.1, 1, i * 0.21)))                     # they walk along
        X, Y = at(u + w / 2, 0, 0)
        Y -= 0.9 * s * hop

        def beast(d, name_, X, Y, size, vox=vox, mx=mx, my=my):
            q_ = Build(vox, random.Random(3), hz=BRICK)
            q_.on_table = False
            px, py = iso.P(mx, my, 0)
            q_.draw(Kit(d, size, X - px * size, Y - py * size, name_), None)
        things.append((1 + i * 0.02, 10 + 2 * i, "Behind", X, Y, s * k, lambda beast=beast: (None, beast)))
        X, Y = at(u + w / 2, 0, back + tall / 2)
        things.append((1.01 + i * 0.02, 11 + 2 * i, "Letters", X, Y - 0.9 * s * hop - 0.5 * s * max(0.0, math.sin(film.glide(1.1, 2, i * 0.42 - 0.12))), s, _made(film, q, kind, tall, seed, ink[i % len(ink)], _turn(0.0, 0.0)) if not fresh else cut.clean(film, q, kind, tall, seed, ink[i % len(ink)], cut.rim(ink[i % len(ink)]))))
        u += w
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [])
    what, it, tags = _titled(word_)
    title = f"{what} Carried by Toy Brick Animals in a Parade, 3D Letters on Elephants, Dinosaurs and Friends, Playful Isometric Kids Typography"
    return doc, _say("brick_parade", f"{what} Animal Parade", title, [f"{what} Animal Parade", "Animals Carrying Letters", "Toy Brick Zoo Lettering"], f"{it} carried along by animals of toy bricks.", ["lettering", "typography", "animals", "parade", "zoo", "elephant", "dinosaur", "birthday", "nursery", "isometric", *tags], [*ink[:4], _RIDE[land][0]], bg)


PARADE = ("dinosaur", "elephant", "turtle", "rabbit", "penguin", "dog", "pig", "panda", "frog", "owl")


# ------------------------------------------------------------------ letters as areas (toy_plush, toy_treats)
def _off(A, by, round_=True):
    o = pc.PyclipperOffset(2.0, 0.0006 * SC)
    try:
        o.AddPaths(A, pc.JT_ROUND if round_ else pc.JT_MITER, pc.ET_CLOSEDPOLYGON)
        return [q for r in o.Execute(by * SC) if abs(pc.Area(r)) > 2e-5 * SC * SC for q in (pc.CleanPolygon(r, 0.0012 * SC),) if len(q) > 2]
    except pc.ClipperException:
        return []


def _op(A, B, how):
    if not A:
        return []
    c = pc.Pyclipper()
    try:
        c.AddPaths(A, pc.PT_SUBJECT, True)
        if B:
            c.AddPaths(B, pc.PT_CLIP, True)
        return c.Execute({"and": pc.CT_INTERSECTION, "not": pc.CT_DIFFERENCE, "or": pc.CT_UNION}[how], pc.PFT_NONZERO, pc.PFT_NONZERO)
    except pc.ClipperException:
        return []


def _slide(A, dx, dy):
    a, b = int(dx * SC), int(dy * SC)
    return [[(x + a, y + b) for x, y in r] for r in A]


_AREA = {}


def _area(q, kind):
    """(the letter as an area, one unit high, its foot at 0 and y downwards; its width), corners rounded off."""
    if (q, kind) in _AREA:
        return _AREA[q, kind]
    rings = []
    if q.startswith("logo:"):
        from . import ownlogo
        U = ownlogo.rings(q[5:])
        X, Y = [a[0] for r in U for a in r], [a[1] for r in U for a in r]
        k = min(1.6 / (max(Y) - min(Y)), 5.0 / (max(X) - min(X)))
        rings = [[((x - min(X)) * k, (y - max(Y)) * k) for x, y in r] for r in U]
    else:
        from . import fonts as F
        f = F.font(FONT.get(kind) or "montserrat_bold")
        cur = []
        for op, n in F._glyph(f, q) or F._glyph(f, "?"):
            v = [a / f.CAP for a in n]
            if op == "M":
                cur = [(v[0], -v[1])]
                rings.append(cur)
            elif op == "L":
                cur.append((v[0], -v[1]))
            elif op == "C":
                (x0, y0), n_ = cur[-1], 9
                for i in range(1, n_ + 1):
                    t = i / n_
                    a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
                    cur.append((a * x0 + b * v[0] + c * v[2] + d * v[4], a * y0 - b * v[1] - c * v[3] - d * v[5]))
    c = pc.Pyclipper()
    c.AddPaths([[(int(x * SC), int(y * SC)) for x, y in r] for r in rings if len(r) > 2], pc.PT_SUBJECT, True)
    A = c.Execute(pc.CT_UNION, pc.PFT_EVENODD, pc.PFT_EVENODD)
    A = _off(_off(_off(A, -0.03), 0.075), -0.045)                             # no sharp corners, in or out
    xs = [x for r in A for x, _y in r] or [0]
    A = [[(x - min(xs), y) for x, y in r] for r in A]
    _AREA[q, kind] = A, (max(xs) - min(xs)) / SC
    return _AREA[q, kind]


def _along(ring, step):
    """Points on a ring at every step, with the direction there: [(x, y, dx, dy)]"""
    P = [(x / SC, y / SC) for x, y in ring]
    P.append(P[0])
    L = [math.dist(a, b) for a, b in zip(P, P[1:])]
    n = max(3, round(sum(L) / step))
    out, i, done = [], 0, 0.0
    for k in range(n):
        at = sum(L) * k / n
        while i < len(L) - 1 and done + L[i] < at:
            done += L[i]
            i += 1
        q = (at - done) / max(1e-9, L[i])
        (x0, y0), (x1, y1) = P[i], P[i + 1]
        d = max(1e-9, L[i])
        out.append((x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, (x1 - x0) / d, (y1 - y0) / d))
    return out


def _inside(A, g, n, x1, high):
    """n places within the area."""
    out = []
    for _ in range(n * 14):
        if len(out) >= n:
            break
        x, y = g.uniform(0, x1), -g.uniform(-0.05, high)
        if (sum(1 for r in A if pc.PointInPolygon((int(x * SC), int(y * SC)), r)) % 2 == 1):
            out.append((x, y))
    return out


def _stage(rng, W, H, word_, kind, room=0.88, gap=0.10):
    """Where the letters of a word stand that are areas: (size of one unit, [(letter, number, X of its left side, Y of its foot, its width)])"""
    lines, word, logo = word_
    p = params.get()
    wide = lambda q: 0.34 if q == " " else _area(q, kind)[1] + gap
    long = max(sum(wide(q) for q in L) for L in lines)
    high = 1.0 if not logo else max((-min(y for r in _area(lines[0][0], kind)[0] for _x, y in r)) / SC, 0.2)
    lead = high * 1.30
    s = min(W * room / long, H * 0.76 / (lead * len(lines) - 0.3 * high)) * min(1.5, max(0.35, p.logo_size))
    out, no = [], 0
    for r, L in enumerate(lines):
        x = W / 2 - sum(wide(q) for q in L) * s / 2
        for q in L:
            w = wide(q) * s
            if q != " ":
                out.append((q, no, x + gap * s / 2, H / 2 + (r - (len(lines) - 1) / 2) * lead * s + high * s / 2, w - gap * s))
                no += 1
            x += w
    return s, high, out


def _moved(film, how, no, X, Y, w, s, high):
    """-> at(a, b): a place on a letter (in its own units) on the page, now."""
    a = 0.05 * math.sin(no * 2.4 + 0.6)
    up, sx, sy = 0.0, 1.0, 1.0
    if film.live:
        if how == "bounce":
            q = film.glide(1.5, 1, -no * 0.12)
            up = max(0.0, math.sin(q)) * 0.20
            k = max(0.0, -math.sin(q)) ** 2 * 0.09
            sx, sy = 1 + k, 1 - k
        elif how == "sway":
            a += 0.075 * math.sin(film.glide(3, 1, no * 0.17))
        elif how == "breathe":
            sx = sy = 1 + 0.035 * math.sin(film.glide(2.6, 1, -no * 0.11))
    if film.live and film.held:
        a += film.off(0.012)
        X, Y = X + film.off(0.006) * s, Y + film.off(0.006) * s
    ca, sa = math.cos(a), math.sin(a)
    cx, cy = X + w / 2, Y - up * s

    def at(u, v):
        x, y = (u * s - w / 2) * sx, (v + high / 2) * s * sy
        return cx + x * ca - y * sa, cy - high * s / 2 + (sy - 1) * -high * s / 2 + x * sa + y * ca
    return at


def _path(area, at):
    out = Path()
    for r in area:
        out.extend(polygon([at(x / SC, y / SC) for x, y in r]))
    return out


def _put(doc, layer, A, at, c):
    A = [r for r in A if len(r) > 2]
    if A:
        doc.add(layer, Shape(_path(A, at), fill=c, evenodd=True))


def _bar(x, y, dx, dy, long, thick):
    """A short thread with round ends, as an area of its own."""
    nx, ny = -dy, dx
    P = []
    for i in range(5):
        t = math.pi * (i / 4 - 0.5)
        P.append((x + dx * (long / 2 + thick / 2 * math.cos(t)) + nx * thick / 2 * math.sin(t), y + dy * (long / 2 + thick / 2 * math.cos(t)) + ny * thick / 2 * math.sin(t)))
    for i in range(5):
        t = math.pi * (i / 4 - 0.5)
        P.append((x - dx * (long / 2 + thick / 2 * math.cos(t)) - nx * thick / 2 * math.sin(t), y - dy * (long / 2 + thick / 2 * math.cos(t)) - ny * thick / 2 * math.sin(t)))
    return P


def _stripes(A, step, thick, angle, x1, high):
    """The part of an area under stripes."""
    ca, sa, R = math.cos(angle), math.sin(angle), x1 + high + 1
    L = []
    for i in range(int(-R / step), int(R / step) + 1):
        d = i * step
        L.append([(int((x1 / 2 + ca * a - sa * b) * SC), int((-high / 2 + sa * a + ca * b) * SC)) for a, b in ((-R, d), (R, d), (R, d + thick), (-R, d + thick))])
    return _op(A, L, "and")


def toy_plush(rng, W, H, pal=None):
    word_ = _word(rng, 18, 7)
    name, cols, bg = _colors(rng, pal, ("pastel", "candy", "retro", "classic"))
    film = Film(rng)
    look = _pick("toy_cloth", rng.choice(["felt", "felt", "plush", "plush", "denim", "cord", "dots", "check", "patch"]))
    face = _pick("toy_face", rng.choice(["yes", "yes", "some", "no"]))
    how = _pick("toy_hop", rng.choice(["bounce", "sway", "sway", "breathe"]))
    kind = _pick("brk_type", rng.choice(["round", "round", "puffy", "chunky", "groovy"]))
    kind = kind if kind in ("round", "puffy", "chunky", "groovy", "slab") else "round"
    fresh = new()
    if fresh and params.get().brk_type == "auto":
        kind = "round"
    doc = Doc(W, H, bg)
    use = _apart(cols if not fresh else cut.lively(rng, cols, bg), bg, 0.14)
    use = [c for c in use if _far(c, bg) > 100] or [shade(bg, -0.5 if luminance(bg) > 0.4 else 0.5)]
    use = use if len(use) > 1 else use + [mix(use[0], "#FFFFFF", 0.4)]
    if look == "denim":
        use = ["#3F6CA8", "#2F5488", "#6B93C4", "#274672"] if luminance(bg) > 0.16 else ["#6B93C4", "#4F7DB8", "#8FB0D8"]
    _back(doc, rng, film, bg, use, W, H, ["plain", "plain", "dots", "clouds", "rays", "ribbons", "bubbles"])
    s, high, L = _stage(rng, W, H, word_, kind) if not fresh else _stage(rng, W, H, word_, kind, 0.93, 0.02)
    for q in ("Shadow", "Behind", "Letters"):
        doc.layer(q)
    _awake(doc, "Shadow", film)
    seed, m = rng.randrange(10 ** 6), min(W, H)
    dice = random.Random(rng.random())

    def sewn(A, at, c, layer, g, x1, tall_, eyes):
        """One piece of cloth, stuffed."""
        A = _off(A, 0.035)
        if look == "plush":                                                   # threads all round its rim
            R = []
            for r in A:
                P = _along(r, 0.016)
                R.append([(int((x + dy * e) * SC), int((y - dx * e) * SC)) for i, (x, y, dx, dy) in enumerate(P) for e in ((0.018 if i % 2 else -0.004) * g.uniform(0.5, 1.4),)])
            A = _op(R, None, "or") or A
        dark = shade(c, -0.34)
        _put(doc, layer, _slide(A, 0.012, 0.050), at, dark)
        _put(doc, layer, _slide(A, 0.006, 0.026), at, shade(c, -0.20))
        _put(doc, layer, A, at, c)
        if look in ("cord", "denim"):
            _put(doc, layer, _stripes(A, 0.052 if look == "cord" else 0.020, 0.018 if look == "cord" else 0.005, math.pi / 2 if look == "cord" else math.pi / 4, x1, tall_), at, shade(c, -0.13 if look == "cord" else 0.13))
        elif look == "check":
            two = mix(c, "#FFFFFF", 0.42)
            a, b = _stripes(A, 0.16, 0.08, 0.0, x1, tall_), _stripes(A, 0.16, 0.08, math.pi / 2, x1, tall_)
            _put(doc, layer, a, at, two)
            _put(doc, layer, b, at, two)
            _put(doc, layer, _op(a, b, "and"), at, mix(c, "#FFFFFF", 0.80))
        elif look == "dots":
            D = [[(int((x + 0.034 * math.cos(TAU * i / 12)) * SC), int((y + 0.034 * math.sin(TAU * i / 12)) * SC)) for i in range(12)] for a in range(-1, int(x1 / 0.15) + 2) for b in range(-1, int(tall_ / 0.13) + 2) for x, y in ((a * 0.15 + 0.075 * (b % 2), -b * 0.13),)]
            _put(doc, layer, _op(A, D, "and"), at, mix(c, "#FFFFFF", 0.82) if luminance(c) < 0.72 else use[0] if use[0] != c else use[1])
        elif look == "patch":
            for a in range(-1, int(x1 / 0.36) + 2):
                for b in range(-1, int(tall_ / 0.36) + 2):
                    if (a + b) % 2:
                        k = [(int((a * 0.36 + x) * SC), int((-b * 0.36 + y) * SC)) for x, y in ((0, 0), (0.36, 0.02), (0.35, 0.36), (0.01, 0.35))]
                        piece = _op(A, [k], "and")
                        _put(doc, layer, piece, at, use[(a * 3 + b * 5) % len(use)])
        # the light on what is stuffed: brighter in the middle and to the upper left, darker along the lower right
        rim = _op(A, _slide(_off(A, -0.012), -0.022, -0.034), "not")
        _put(doc, layer, rim, at, shade(c, -0.15))
        if look in ("felt", "plush"):
            for by, k in ((-0.050, 0.07), (-0.085, 0.14)):
                _put(doc, layer, _slide(_off(A, by), -0.012, -0.018), at, shade(c, k))
        n = int((90 if look == "felt" else 200 if look == "plush" else 0) * max(0.5, x1 * tall_))
        for x, y in _inside(_off(A, -0.03), g, n, x1, tall_):                 # threads
            a = g.uniform(0, TAU) if look == "felt" else g.gauss(1.1, 0.5)
            P = _bar(x, y, math.cos(a), math.sin(a), 0.030 if look == "felt" else 0.045, 0.006 if look == "felt" else 0.010)
            doc.add(layer, Shape(polygon([at(*q_) for q_ in P]), fill=shade(c, g.choice([-0.12, 0.12, 0.24]))))
        if look != "plush":                                                   # the seam
            thread = "#F2A93B" if look == "denim" else mix(c, "#FFFFFF", 0.75) if luminance(c) < 0.55 else shade(c, -0.42)
            for r in _off(A, -0.052):
                for x, y, dx, dy in _along(r, 0.082):
                    doc.add(layer, Shape(polygon([at(a + 0.004, b + 0.007) for a, b in _bar(x, y, dx, dy, 0.040, 0.016)]), fill=shade(c, -0.30)))
                    doc.add(layer, Shape(polygon([at(*q_) for q_ in _bar(x, y, dx, dy, 0.040, 0.014)]), fill=thread))
        if eyes:
            ex, ey, k = eyes
            blink = film.live and (int(film.now * anim.seconds() * 5) + int(ex * 100)) % 17 == 0
            ink = "#24202A" if luminance(c) > 0.09 else "#FFFFFF"
            for d in (-1, 1):
                x = ex + d * 0.095 * k
                if blink:
                    doc.add(layer, Shape(polygon([at(*q_) for q_ in _bar(x, ey, 1, 0, 0.05 * k, 0.014)]), fill=ink))
                    continue
                doc.add(layer, Shape(smooth_closed([at(x + 0.036 * k * math.cos(TAU * i / 12), ey + 0.044 * k * math.sin(TAU * i / 12)) for i in range(12)]), fill=ink))
                doc.add(layer, Shape(smooth_closed([at(x - 0.012 * k + 0.012 * k * math.cos(TAU * i / 8), ey - 0.016 * k + 0.012 * k * math.sin(TAU * i / 8)) for i in range(8)]), fill="#FFFFFF" if ink != "#FFFFFF" else "#24202A"))
                doc.add(layer, Shape(smooth_closed([at(ex + d * 0.165 * k + 0.030 * k * math.cos(TAU * i / 10), ey + 0.055 * k + 0.019 * k * math.sin(TAU * i / 10)) for i in range(10)]), fill=mix(c, "#FF5A7A", 0.55)))
            smile = [(ex + 0.045 * k * math.cos(math.pi * i / 6), ey + 0.038 * k + 0.030 * k * math.sin(math.pi * i / 6)) for i in range(7)]
            doc.add(layer, Shape(polygon([at(*q_) for q_ in smile] + [at(a, b - 0.012) for a, b in reversed(smile)]), fill=ink))
    for i in range(int((9 if not fresh else 12) * W * H / m ** 2)):           # little cushions about it
        q, ph = dice.uniform(0.22, 0.42) if not fresh else dice.uniform(0.34, 0.66), dice.random()
        x, y = W * dice.random(), H * dice.choice([dice.uniform(0.04, 0.17), dice.uniform(0.83, 0.96)])
        y += m * 0.012 * math.sin(film.glide(4, 1, ph))
        shape = dice.choice(["heart", "star", "round"])
        if shape == "heart":
            P = [(0.5 + 0.030 * 16 * math.sin(t) ** 3, -0.5 - 0.030 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * k / 40 for k in range(40))]
        elif shape == "star":
            P = [(0.5 + (0.5 if k % 2 == 0 else 0.26) * math.sin(TAU * k / 10), -0.5 - (0.5 if k % 2 == 0 else 0.26) * math.cos(TAU * k / 10)) for k in range(10)]
        else:
            P = [(0.5 + 0.40 * math.cos(TAU * k / 30), -0.5 + 0.40 * math.sin(TAU * k / 30)) for k in range(30)]
        A = _off(_off([[(int(a * SC), int(b * SC)) for a, b in P]], -0.05), 0.05)
        turn, size = dice.uniform(-0.4, 0.4) + 0.12 * math.sin(film.glide(3, 1, ph)), m * 0.115 * q / 0.4
        cs, sn = math.cos(turn), math.sin(turn)
        sewn(A, lambda a, b, x=x, y=y, size=size, cs=cs, sn=sn: (x + size * ((a - 0.5) * cs - (b + 0.5) * sn), y + size * ((a - 0.5) * sn + (b + 0.5) * cs)), mix(use[i % len(use)], bg, 0.30), "Behind", random.Random(seed + i), 1.0, 1.0, None)
    for q, no, X, Y, w in L:
        A, x1 = _area(q, kind)
        at = _moved(film, how, no, X, Y, w, s, high)
        _put(doc, "Shadow", _slide(_off(A, 0.04), 0.035, 0.105), at, mix(bg, "#000000", 0.16))
        g = random.Random(seed + 17 * no)
        eyes = None
        if face == "yes" or face == "some" and no % 2 == seed % 2:            # where it is broadest there is room for a face
            best, B = None, _off(A, -0.125)
            if fresh:                                                         # as near its middle as there is room for one
                far = [(d, C) for d in (0.150, 0.130, 0.115, 0.095) for C in (_off(A, -d),) if C]
                for d, C in far:
                    spots = [(x, -y) for x in (x1 * (i + 0.5) / 24 for i in range(24)) for y in (high * (0.30 + 0.62 * j / 22) for j in range(23)) if all(sum(1 for r in C if pc.PointInPolygon((int((x + e * d * 0.55) * SC), int(-y * SC)), r)) % 2 for e in (-1, 0, 1))]
                    if spots:
                        x, y = min(spots, key=lambda q: abs(q[0] - x1 / 2) * 1.2 + abs(-q[1] - high * 0.66))
                        eyes = (x, y - 0.02, min(1.25, d / 0.112))
                        break
            for _ in range(160 if not eyes else 0):
                x, y = g.uniform(0, x1), -g.uniform(0.15, high * 0.95)
                if all(sum(1 for r in B if pc.PointInPolygon((int((x + d) * SC), int((y + e) * SC)), r)) % 2 for d in (-0.05, 0.05) for e in (0.0, 0.03)):
                    k = -abs(x - x1 / 2) * 0.6 + (-y) * 0.7
                    best = max(best or (-9, 0, 0), (k, x, y))
            if eyes:
                pass
            elif best is None:
                for _ in range(160):
                    x, y = g.uniform(0, x1), -g.uniform(0.1, high * 0.95)
                    if sum(1 for r in _off(A, -0.075) if pc.PointInPolygon((int(x * SC), int(y * SC)), r)) % 2:
                        best = max(best or (-9, 0, 0), (-abs(x - x1 / 2) * 0.6 - y * 0.7, x, y))
                eyes = best and (best[1], best[2], 0.62)
            else:
                eyes = (best[1], best[2], 0.95)
        sewn(A, at, use[no % len(use)], "Letters", g, x1, high, eyes)
    what, it, tags = _titled(word_)
    of = {"felt": "Stitched Felt", "plush": "Fluffy Plush", "denim": "Stitched Denim", "cord": "Corduroy", "dots": "Polka Dot Fabric", "check": "Gingham Fabric", "patch": "Patchwork Fabric"}.get(look, "Stitched Felt")
    title = f"{what} in {name if look != 'denim' else 'Blue'} {of} Letters, Cute Soft Toy Lettering With Seams, Handmade Craft Style Kids Typography"
    return doc, _say("toy_plush", f"{what} in {of}", title, [f"{what} in {of}", f"{of} Lettering", "Soft Toy Letters"], f"{it} sewn from {of.lower()}, stuffed like soft toys.", ["lettering", "typography", "plush", "felt", "stitched", "sewing", "fabric", "soft toy", "handmade", "craft", "cute", "nursery", *of.lower().split(), *tags], use[:6], bg)


def toy_treats(rng, W, H, pal=None):
    word_ = _word(rng, 18, 7)
    name, cols, bg = _colors(rng, pal, ("candy", "pastel", "retro", "classic"))
    film = Film(rng)
    look = _pick("toy_treat", rng.choice(["cookie", "cookie", "donut", "donut", "choco", "gummy", "waffle", "candy"]))
    how = _pick("toy_hop", rng.choice(["bounce", "sway", "breathe"]))
    top = _pick("toy_on", rng.choice(["sprinkles", "sprinkles", "pearls", "stars", "lines"]))
    kind = _pick("brk_type", rng.choice(["round", "round", "chunky", "puffy", "groovy"]))
    kind = kind if kind in ("round", "puffy", "chunky", "groovy", "slab") else "round"
    fresh = new()
    if fresh and params.get().brk_type == "auto":
        kind = rng.choice(["round", "round", "chunky"])
    doc = Doc(W, H, bg)
    use = [c for c in _apart(cols if not fresh else cut.lively(rng, cols, bg), bg, 0.12) if _far(c, bg) > 90 and luminance(c) > 0.04] or ["#FF7AB8", "#7ADBE8", "#FFD36E"]
    use = use if len(use) > 1 else use + [mix(use[0], "#FFFFFF", 0.45)]
    _back(doc, rng, film, bg, use, W, H, ["plain", "plain", "dots", "rays", "rings", "ribbons", "bubbles", "swirl"] if not fresh else ["plain", "dots", "rays", "rings", "swirl"])
    s, high, L = _stage(rng, W, H, word_, kind, 0.88 if not fresh else 0.93, 0.16)
    for q in ("Shadow", "Behind", "Letters"):
        doc.layer(q)
    _awake(doc, "Shadow", film)
    seed, m = rng.randrange(10 ** 6), min(W, H)
    dice = random.Random(rng.random())
    BITS = ["#FF4B7A", "#FFD21F", "#36B5E8", "#5CC85A", "#FFFFFF", "#FF8A1E", "#9A6BFF"]

    def baked(A, at, c, layer, g, x1, tall_, small=False):
        dough = {"cookie": "#E0A458", "donut": "#D9914A", "waffle": "#DE9A48"}.get(look)
        if look in ("cookie", "donut", "waffle"):
            B = _off(A, 0.075 if look != "donut" else 0.085)
            _put(doc, layer, _slide(B, 0.006, 0.058), at, shade(dough, -0.38))
            _put(doc, layer, _slide(B, 0.003, 0.030), at, shade(dough, -0.20))
            _put(doc, layer, B, at, dough)
            _put(doc, layer, _op(B, _slide(B, 0.014, 0.018), "not"), at, shade(dough, 0.24))
            for x, y in _inside(B, g, int(34 * max(0.5, x1)) if not small else 6, x1, tall_):
                r = g.uniform(0.005, 0.012)
                doc.add(layer, Shape(smooth_closed([at(x + r * math.cos(TAU * i / 7), y + r * math.sin(TAU * i / 7)) for i in range(7)]), fill=shade(dough, g.choice([-0.16, 0.14]))))
            if look == "waffle":
                g1 = _op(_stripes(B, 0.115, 0.030, math.pi / 4, x1, tall_), _off(B, -0.03), "and")
                g2 = _op(_stripes(B, 0.115, 0.030, -math.pi / 4, x1, tall_), _off(B, -0.03), "and")
                for Z in (g1, g2):
                    _put(doc, layer, _slide(Z, 0.008, 0.012), at, shade(dough, -0.24))
                for Z in (g1, g2):
                    _put(doc, layer, Z, at, shade(dough, 0.16))
            I = []                                                            # the icing runs a little over, as it likes
            base = _off(A, 0.012 if look != "waffle" else -0.055)
            for r in base:
                P, a, b = _along(r, 0.030), g.uniform(0, 6), g.uniform(0, 6)
                e = 0.016 if look != "donut" else 0.024
                e *= min(1.0, len(P) / 45) ** 2 if fresh else 1.0               # (small holes stay round)
                R = []
                for i, (x, y, dx, dy) in enumerate(P):
                    k = i / len(P) * TAU
                    f = math.sin(k * max(3, round(len(P) / 9)) + a) + 0.6 * math.sin(k * max(2, round(len(P) / 17)) + b)
                    R.append((int((x + dy * e * f) * SC), int((y - dx * e * f) * SC)))
                I.append(R)
            I = _op(I, None, "or") or base
            c_ = c if look != "waffle" else mix(c, "#FFFFFF", 0.55)
            _put(doc, layer, _slide(I, 0.005, 0.022), at, shade(dough, -0.30))
            _put(doc, layer, _slide(I, 0.002, 0.011), at, shade(c_, -0.24))
            _put(doc, layer, I, at, c_)
            _put(doc, layer, _slide(_off(I, -0.036), -0.006, -0.010), at, shade(c_, 0.10))
            glaze = I
        elif look == "choco":
            c_ = g.choice(["#5A2F1A", "#6B3A20", "#7A4526"]) if g.random() < 0.72 else "#F3E2CC"
            B = _off(A, 0.05)
            _put(doc, layer, _slide(B, 0.006, 0.060), at, shade(c_, -0.45))
            _put(doc, layer, _slide(B, 0.003, 0.030), at, shade(c_, -0.28))
            _put(doc, layer, B, at, c_)
            _put(doc, layer, _op(B, _slide(B, 0.013, 0.016), "not"), at, shade(c_, 0.30))
            glaze = _off(B, -0.050)
            _put(doc, layer, _slide(glaze, -0.006, -0.008), at, shade(c_, -0.26))
            _put(doc, layer, glaze, at, shade(c_, 0.08))
            lines_ = _stripes(glaze, 0.13, 0.020, 0.5, x1, tall_)             # thin lines of icing across it
            _put(doc, layer, _slide(lines_, 0.004, 0.008), at, shade(c_, -0.30))
            _put(doc, layer, lines_, at, c)
        else:                                                                 # gummy, candy: light goes through
            B = _off(A, 0.05)
            _put(doc, layer, _slide(B, 0.006, 0.050), at, shade(c, -0.42))
            _put(doc, layer, B, at, shade(c, -0.18))
            for by, k in ((-0.022, -0.04), (-0.048, 0.08), (-0.078, 0.20), (-0.105, 0.32)):
                _put(doc, layer, _slide(_off(B, by), 0.004, 0.014), at, shade(c, k) if look == "gummy" else shade(c, k * 0.8))
            glaze = B
            if look == "candy":                                               # twisted stripes
                _put(doc, layer, _op(_stripes(B, 0.21, 0.085, -0.9, x1, tall_), _off(B, -0.016), "and"), at, mix(c, "#FFFFFF", 0.86))
        shine = _op(_off(glaze, -0.030), _slide(_off(glaze, -0.030), 0.017, 0.022), "not")      # a wet shine along the upper left
        shine = [r for r in shine if abs(pc.Area(r)) > 0.0007 * SC * SC]
        _put(doc, layer, shine, at, mix(c if look not in ("choco",) else "#A8764E", "#FFFFFF", 0.72))
        if look == "gummy":
            for x, y in _inside(B, g, int(110 * max(0.4, x1)) if not small else 14, x1, tall_):
                r = g.uniform(0.006, 0.012)
                doc.add(layer, Shape(polygon([at(x - r, y), at(x, y - r), at(x + r, y), at(x, y + r)]), fill=mix(c, "#FFFFFF", g.uniform(0.55, 0.95))))
            return
        if look in ("candy", "choco") and look == "candy":
            return
        spots = _inside(_off(glaze, -0.035), g, (int(44 * max(0.4, x1) * max(1, tall_)) if not small else 7) if top != "pearls" else (int(26 * max(0.4, x1)) if not small else 4), x1, tall_)
        for x, y in spots:
            c1 = g.choice([b for b in BITS if _far(b, c if look != "choco" else "#6B3A20") > 130])
            a = g.uniform(0, TAU)
            if top == "sprinkles":
                P, Q = _bar(x, y, math.cos(a), math.sin(a), 0.030, 0.017), _bar(x - 0.002, y - 0.004, math.cos(a), math.sin(a), 0.022, 0.006)
                doc.add(layer, Shape(polygon([at(u + 0.004, v + 0.008) for u, v in P]), fill=shade(c if look != "choco" else "#5A2F1A", -0.24)))
                doc.add(layer, Shape(polygon([at(*k) for k in P]), fill=c1))
                doc.add(layer, Shape(polygon([at(*k) for k in Q]), fill=mix(c1, "#FFFFFF", 0.5)))
            elif top == "pearls":
                for r, dx, col in ((0.024, 0.004, shade(c if look != "choco" else "#5A2F1A", -0.24)), (0.023, 0.0, shade(c1, -0.12)), (0.017, -0.003, c1), (0.007, -0.008, "#FFFFFF")):
                    doc.add(layer, Shape(smooth_closed([at(x + dx + r * math.cos(TAU * i / 9), y + dx * 1.6 + r * math.sin(TAU * i / 9)) for i in range(9)]), fill=col))
            elif top == "stars":
                doc.add(layer, Shape(polygon([at(x + (0.030 if i % 2 == 0 else 0.014) * math.cos(a + TAU * i / 10) + 0.003, y + (0.030 if i % 2 == 0 else 0.014) * math.sin(a + TAU * i / 10) + 0.007) for i in range(10)]), fill=shade(c if look != "choco" else "#5A2F1A", -0.24)))
                doc.add(layer, Shape(polygon([at(x + (0.030 if i % 2 == 0 else 0.014) * math.cos(a + TAU * i / 10), y + (0.030 if i % 2 == 0 else 0.014) * math.sin(a + TAU * i / 10)) for i in range(10)]), fill=c1))
        if top == "lines" and look != "choco":
            Z = _op(_stripes(glaze, 0.12, 0.026, 0.45, x1, tall_), _off(glaze, -0.020), "and")
            _put(doc, layer, _slide(Z, 0.003, 0.008), at, shade(c, -0.22))
            _put(doc, layer, Z, at, mix(c, "#FFFFFF", 0.75) if luminance(c) < 0.7 else use[0] if use[0] != c else use[1])
    for i in range(int((10 if not fresh else 14) * W * H / m ** 2)):          # small round ones about it
        q, ph = dice.uniform(0.5, 1.0) if not fresh else dice.uniform(0.9, 1.7), dice.random()
        x, y = W * dice.random(), H * dice.choice([dice.uniform(0.04, 0.17), dice.uniform(0.83, 0.96)])
        y += m * 0.012 * math.sin(film.glide(4, 1, ph))
        O = [(int((0.5 + 0.36 * math.cos(TAU * k / 36)) * SC), int((-0.5 + 0.36 * math.sin(TAU * k / 36)) * SC)) for k in range(36)]
        I = [(int((0.5 + 0.13 * math.cos(-TAU * k / 20)) * SC), int((-0.5 + 0.13 * math.sin(-TAU * k / 20)) * SC)) for k in range(20)]
        size, turn = m * 0.115 * q, ph * 6 + film.glide(12, 1 if i % 2 else -1)
        cs, sn = math.cos(turn), math.sin(turn)
        turn_ = (lambda a, b, x=x, y=y, size=size, cs=cs, sn=sn: (x + size * ((a - 0.5) * cs - (b + 0.5) * sn), y + size * ((a - 0.5) * sn + (b + 0.5) * cs))) if False else (lambda a, b, x=x, y=y, size=size: (x + size * (a - 0.5), y + size * (b + 0.5)))
        baked([O, I] if look == "donut" else [O], turn_, use[i % len(use)], "Behind", random.Random(seed + i), 1.0, 1.0, True)
    for i in range(int(60 * W * H / m ** 2)):                                 # sprinkles that rain
        x, y, q, c = dice.random(), dice.random(), dice.uniform(0.4, 1.0), dice.choice(BITS)
        a = dice.uniform(0, TAU) + (film.flow(4, 1 if i % 2 else -1) if film.live else 0.0)
        X, Y = W * x, (y + (film.free * (1 + round(q)) if film.live else 0.0)) % 1.0 * H * 1.06 - H * 0.03
        doc.add("Shadow", Shape(polygon([(X + u, Y + v) for u, v in _bar(0, 0, math.cos(a), math.sin(a), m * 0.012 * q, m * 0.0065 * q)]), fill=mix(c, bg, 0.35 + 0.3 * (1 - q))))
    for q, no, X, Y, w in L:
        A, x1 = _area(q, kind)
        at = _moved(film, how, no, X, Y, w, s, high)
        _put(doc, "Behind", _slide(_off(A, 0.085), 0.035, 0.115), at, mix(bg, "#000000", 0.15))
    for q, no, X, Y, w in L:
        A, x1 = _area(q, kind)
        baked(A, _moved(film, how, no, X, Y, w, s, high), use[no % len(use)], "Letters", random.Random(seed + 17 * no), x1, high)
    what, it, tags = _titled(word_)
    of = {"cookie": "Iced Cookies", "donut": "Glazed Donuts", "choco": "Chocolate", "gummy": "Sugared Gummies", "waffle": "Waffles", "candy": "Striped Candy"}.get(look, "Iced Cookies")
    title = f"{what} in {name} {of} Letters With Sprinkles, Sweet Dessert Lettering, Delicious Bakery and Candy Shop Typography"
    return doc, _say("toy_treats", f"{what} in {of}", title, [f"{what} in {of}", f"{of} Lettering", "Sweet Dessert Letters"], f"{it} in {of.lower()}.", ["lettering", "typography", "sweets", "dessert", "bakery", "candy", "sprinkles", "icing", "food", "birthday", "yummy", *of.lower().split(), *tags], use[:6], bg)


# ------------------------------------------------------------------ dominoes
def toy_domino(rng, W, H, pal=None):
    p = params.get()
    word_ = _word(rng, 16, 6)
    lines, word, logo = word_
    name, cols, bg = _colors(rng, pal, ("candy", "classic", "retro", "neon", "pastel"))
    film = Film(rng)
    how = _pick("toy_fall", rng.choice(["sweep", "sweep", "middle", "ring"]))
    ground = _pick("toy_field", rng.choice(["yes", "yes", "no"]))
    ink = _pick("brk_ink", rng.choice(["each", "each", "fade", "white"]))
    pips = _pick("toy_pips", rng.choice(["yes", "no", "no"]))
    longest = max(len(L) for L in lines)
    pitch = 2 if longest <= 9 or logo else 1
    cells, many = more._cells_of(lines, "block" if pitch == 1 else _pick("brk_face", rng.choice(["chunky", "chunky", "round"])), logo, pitch)
    X, Y = [(u - v) * iso.C30 for u, v in cells], [(u + v) * iso.S30 for u, v in cells]
    s = min(W * 0.86 / (max(X) - min(X) + 2), H * 0.80 / (max(Y) - min(Y) + 4), min(W, H) / 24) * min(1.5, max(0.4, p.logo_size))
    ox, oy = W / 2 - (max(X) + min(X)) / 2 * s, H / 2 - (max(Y) + min(Y)) / 2 * s + 0.5 * s
    use = [c for c in _apart([*cols, "#FBFAF5"], bg, 0.10) if _far(c, bg) > 130] or ["#E8322E", "#FFD21F", "#1C6FD0"]
    use = use if len(use) > 1 else use + [mix(use[0], "#FFFFFF" if luminance(use[0]) < 0.5 else "#000000", 0.4)]
    fresh, field = new(), None
    if fresh:                                                                 # one strong colour all round, and what is told from it
        use = cut.lively(rng, cols, bg)
        if ground == "yes":
            field = rng.choice([c for c in use if luminance(c) < 0.45] or use)
            bg = shade(field, -0.45)
            use = [c for c in (*use, "#FFFFFF", "#FFD21F") if _far(c, field) > 230] or ["#FFFFFF"]
            use = use if ink == "each" else ["#FFFFFF", *use]
            use = use if len(use) > 1 else use + ["#FFE36B"]
    doc = Doc(W, H, bg)
    doc.layer("Shadow")
    doc.layer("Letters")
    _awake(doc, "Shadow", film)
    tall, thick, wide = 1.20, 0.26, 0.84
    seed = rng.randrange(10 ** 6)
    now = film.now if film.live else None
    ease = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, q)))
    u0, u1 = min(c[0] for c in cells), max(c[0] for c in cells)
    reach = int((W / iso.C30 + 2 * H) / s / 2) + 4
    places = []
    if ground == "yes":
        quiet = [mix(bg, "#FFFFFF", 0.10), mix(bg, "#FFFFFF", 0.17)] if luminance(bg) < 0.3 else [mix(bg, "#FFFFFF", 0.35), mix(bg, "#000000", 0.05)]
        if field:
            quiet = [field, shade(field, -0.07)]
        near = set(cells)
        for u in range(-reach, reach):
            for v in range(-reach, reach):
                x, y = ox + (u - v) * iso.C30 * s, oy + (u + v) * iso.S30 * s
                if -s * 2 < x < W + s * 2 and -s * 2 < y < H + s * 3 and (u, v) not in near:
                    places.append((u, v, quiet[v % 2], False))
    for (u, v), k in cells.items():
        c = {"fade": mix(use[0], use[1], (u - u0) / max(1, u1 - u0)), "white": "#FBFAF5" if _far("#FBFAF5", bg) > 130 else "#24262D", "gold": "#F2C230", "one": use[0]}.get(ink, use[k % len(use)])
        places.append((u, v, c, True))
    span = {"middle": max(abs(u0), abs(u1), reach * 0.7), "ring": reach * 1.2}.get(how, reach * 0.8)

    def fallen(u, v):
        """0: it stands, 1: it lies on the one before it."""
        q = {"middle": abs(u) / span, "ring": (math.hypot(u + span * 0.55, v + span * 0.55)) / (span * 1.7)}.get(how, (u + span) / (2 * span))
        q = min(1.15, max(-0.1, q))
        if now is None:
            edge = {"middle": 0.02, "ring": 0.36}.get(how, (u0 + 0.12 * (u1 - u0) + span) / (2 * span))
            return 0.0 if how == "still" else ease((edge - q) / 0.035)
        if how == "still":
            return 0.0
        return ease((now - 0.10 - 0.36 * q) / 0.030) * (1 - ease((now - 0.58 - 0.30 * q) / 0.05))
    lie = math.acos(min(1.0, thick / tall)) * 0.0 + math.radians(66)          # how far it can fall before the next one holds it
    sun = np.array([-0.55, 0.25, 0.80])
    sun = sun / np.linalg.norm(sun)
    dark = mix(bg, "#000000", 0.20)
    pt = lambda u, v, z: (ox + (u - v) * iso.C30 * s, oy + ((u + v) * iso.S30 - z) * s)
    for u, v, c, word_cell in sorted(places, key=lambda q: (q[0] + q[1], q[0])):
        f = fallen(u, v)
        way = -1 if how == "middle" and u < 0 else 1
        a = (lie * f + (film.off(0.035) if film.live and film.held else 0.0)) * way
        ca, sa = math.cos(a), math.sin(a)
        hinge = u + 0.5 + way * thick / 2                                     # it turns over its lower edge
        P = {}
        for i, e in enumerate((-thick / 2, thick / 2)):
            for j, w in enumerate((0.5 - wide / 2, 0.5 + wide / 2)):
                for k, z in enumerate((0.0, tall)):
                    x = u + 0.5 + e - hinge
                    P[i, j, k] = hinge + x * ca + z * sa, v + w, max(0.0, -x * sa + z * ca if way > 0 else x * -sa + z * ca)
        # its shadow on the ground
        S = [pt(q[0] + 0.55 * q[2], q[1] - 0.22 * q[2], 0) for q in P.values()]
        hull = light._hull([(round(x_, 1), round(y_, 1)) for x_, y_ in S])
        doc.add("Shadow", Shape(polygon(hull), fill=dark))
        faces = [((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))]
        norm = [(-ca, 0, sa), (ca, 0, -sa), (0, 1, 0), (sa, 0, ca)]
        for q, n_ in zip(faces, norm):
            if n_[0] * 0.612 + n_[1] * 0.612 + n_[2] * 0.5 <= 0.01:           # turned away from us
                continue
            k = float(np.dot(n_, sun))
            col = shade(c, 0.20 * k - 0.03 if k > 0 else 0.22 * k - 0.06)
            doc.add("Letters", Shape(polygon([pt(*P[t]) for t in q]), fill=col, stroke=shade(col, -0.10), width=s * 0.02, join="round"))
            if pips == "yes" and word_cell and q is not faces[2] and q is not faces[3]:
                A, B, C_, D = (np.array(P[t]) for t in q)
                g = random.Random(seed + u * 91 + v * 7)
                dot = "#24262D" if luminance(col) > 0.35 else "#FFFFFF"
                for half in (0.25, 0.75):
                    for x, y in {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)]}[g.randrange(1, 5)]:
                        O = [A + (B - A) * (0.5 + x * 0.24 + 0.085 * math.cos(TAU * i / 6)) + (D - A) * (half + y * 0.12 + 0.042 * math.sin(TAU * i / 6)) for i in range(6)]
                        doc.add("Letters", Shape(smooth_closed([pt(*o) for o in O]), fill=dot))
    what, it, tags = _titled(word_)
    title = f"{what} Made of Falling {name} Dominoes, Isometric 3D Lettering in a Domino Field, Chain Reaction Typography"
    return doc, _say("toy_domino", f"{what} in Dominoes", title, [f"{what} in Dominoes", "Domino Chain Lettering", "Falling Domino Word"], f"{it} set up in dominoes that fall over in a wave.", ["lettering", "typography", "dominoes", "domino effect", "chain reaction", "falling", "game", "isometric", "strategy", *tags], use[:6], bg)


STYLES = {"brick_balloons": "Toy brick letters carried by balloons (type a word)", "brick_cake": "A word on a toy brick birthday cake (type a word)", "brick_bloom": "Toy brick letters in bloom (type a word)", "brick_parade": "Toy brick animals carry a word (type a word)",
          "toy_plush": "Letters sewn from felt and plush (type a word)", "toy_treats": "Letters from iced biscuits and sweets (type a word)", "toy_domino": "A word of falling dominoes (type a word)"}
GENERATORS = {"brick_balloons": brick_balloons, "brick_cake": brick_cake, "brick_bloom": brick_bloom, "brick_parade": brick_parade, "toy_plush": toy_plush, "toy_treats": toy_treats, "toy_domino": toy_domino}
_TYPE = ("brk_type", "Letters", {**_ANY, **FACES})
_FLAT = ("brk_type", "Letters", {**_ANY, **{k: v for k, v in FACES.items() if k in ("round", "puffy", "chunky", "groovy", "slab")}})
_HOP = ("toy_hop", "They move (video)", {**_ANY, **HOPS})
OPTIONS = (
    (("brick_balloons",), [("brk_lift", "Carried by", {**_ANY, **LIFTS}), ("brk_sky", "The sky", {**_ANY, **SKIES}), ("brk_shine", "Balloons made of", {**_ANY, "bricks": "Bricks", "glossy": "Shiny rubber"}), _TYPE, *_SPARK, FILM, _COLORS, _TONE, _FINISH]),
    (("brick_cake",), [("brk_cake", "The cake", {**_ANY, **CAKES}), _TYPE, _SCENE, _SPARK[0], FILM, _COLORS, _BACK, _TONE, _FINISH]),
    (("brick_bloom",), [("brk_bloom", "Flowers", {**_ANY, **BLOOMS}), _TYPE, ("brk_ink", "The letters", {**_ANY, "leaf": "Green, or like bark", "white": "White", "each": "Every letter another color", "one": "One color", "gold": "Gold"}), _SCENE, FILM, _COLORS, _TONE, _FINISH]),
    (("brick_parade",), [("brk_ride", "Through", {**_ANY, **RIDES}), _TYPE, *_SPARK, FILM, _COLORS, _TONE, _FINISH]),
    (("toy_plush",), [("toy_cloth", "Sewn from", {**_ANY, **PLUSH}), ("toy_face", "Faces", {**_ANY, "yes": "Every letter has one", "some": "Some have one", "no": "None"}), _FLAT, _HOP, FILM, _SCENE, _COLORS, _BACK, _TONE]),
    (("toy_treats",), [("toy_treat", "Made of", {**_ANY, **TREATS}), ("toy_on", "On top", {**_ANY, "sprinkles": "Sprinkles", "pearls": "Sugar pearls", "stars": "Little stars", "lines": "Lines of icing", "none": "Nothing"}), _FLAT, _HOP, FILM, _SCENE, _COLORS, _BACK, _TONE]),
    (("toy_domino",), [("toy_fall", "They fall", {**_ANY, **FALLS}), FILM, ("toy_field", "Dominoes all round", {**_ANY, "yes": "Yes", "no": "No"}), ("toy_pips", "Dots on them", {**_ANY, "yes": "Yes", "no": "No"}), ("brk_face", "Letters", {**_ANY, **more.FACES}), ("brk_ink", "Their color", {**_ANY, "one": "One color", "each": "Every letter another color", "fade": "Fades through the word", "white": "White", "gold": "Gold"}), _COLORS, _BACK, _TONE]),
)
