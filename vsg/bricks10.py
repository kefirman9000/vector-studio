"""Five more ways to write with toy bricks (type a word, or take a logo of your own):
  brick_orbit  - the word goes round a planet (or a donut, a mirror ball ..), behind it and before it, in one ring or several
  brick_isles  - every letter is an island in the sky, with trees, ponds and waterfalls
  brick_echo   - the word with a long trail of coloured copies behind it
  brick_burst  - the letters fly apart into single bricks and come together again
  brick_skyline - the letters are skyscrapers with lit windows, with a town and cars at their feet"""
import functools
import math
import random

import numpy as np

from . import anim, bolts, glide, iso, params, pixelfont
from . import bricks9 as more
from .bricks import BRICK, PLATE, WORDS, _ANY, _BACK, _COLORS, _FINISH, _TONE, _apart, _colors, _pick, _say, _sorted, Build, Kit
from .bricks5 import Film, _cells, _set, _soft, _stars, _turn
from .bricks7 import FINE, SOFT, TYPES, _ball, _body, _cover, _far, _in_lines, _letter
from .bricks8 import SIZES, brick as loose_brick, layers
from .core import Doc, luminance, mix, shade
from .glide import ONLY

TAU = math.tau
FILM = ("brk_film", "Look of the movement (video)", {**_ANY, "hand": "Stop motion, moved by hand", "twos": "Stop motion, finer steps", "smooth": "Smooth"})
FACES = {k: v for k, v in TYPES.items() if k in ("puffy", "chunky", "round", "slab", "groovy", "fat", "block", "poster")}
_SPARK = [("brk_volt", "Lightning", {**_ANY, **more.VOLTS}), ("brk_burn", "Fire", {**_ANY, **more.BURNS})]
CORES = {"earth": "Blue planet", "giant": "Gas giant", "rings": "Ringed planet", "moon": "Moon", "mirror": "Mirror ball", "smileys": "Smiley", "donuts": "Donut", "eyes": "Eyeball", "hearts": "Heart", "none": "Nothing"}
ROUNDS = {"one": "One ring", "two": "Two rings, one each way", "three": "Three rings, like a globe"}
LANDS = {"meadow": "Green meadows", "autumn": "Autumn", "winter": "Winter", "desert": "Desert", "beach": "Tropical beach", "candy": "Candy land", "lava": "Volcano", "blossom": "Cherry blossom"}
TRAILS = {"deep": "Into the distance", "up": "Upward", "down": "Downward", "side": "To the side", "wave": "In a wave", "spiral": "In a spiral", "zoom": "Out of the middle"}
TINTS = {"set": "The colors of the set", "rainbow": "Rainbow", "fade": "Fades into the page", "two": "Two colors by turns", "heat": "From yellow to red to violet"}
BURSTS = {"blast": "They explode", "sweep": "They crumble from one side", "rain": "They fall from the sky", "whirl": "A whirlwind takes them", "rise": "They rise from below", "shuffle": "The bricks change places"}
TOWNS = {"night": "Night", "neon": "Neon night", "day": "Day", "sunset": "Sunset", "snow": "Snowy night"}


def _word(rng, most=24, short=8):
    """(lines, the word as it is called, key of the logo or None)"""
    p = params.get()
    typed = " ".join("".join(q for q in params.typed() if q in pixelfont.G and q not in ".:-" or q in "!?&'+")[:most].split())
    word = typed or rng.choice([w for w in WORDS if len(w) <= short] or WORDS)
    if p.logo:
        from . import ownlogo
        if ownlogo.rings(p.logo):
            return [[f"logo:{p.logo}"]], "Logo", p.logo
    return _in_lines(word), word, None


def _start(rng, W, H, pal, sets=("classic", "candy", "neon", "pastel", "retro", "ocean")):
    name, cols, bg = _colors(rng, pal, sets)
    use = _apart(cols, bg, 0.24)
    use = use if len(use) > 1 else use + [shade(use[0], 0.35 if luminance(bg) < 0.3 else -0.35)]
    rng.shuffle(use)
    film = Film(rng)
    doc = Doc(W, H, bg)
    for q in ("Behind", "Letters", "Front"):
        doc.layer(q)
    return name, cols, bg, use, film, doc


def _back(doc, rng, film, bg, use, W, H, kinds, own=None):
    """What lies behind it all."""
    back = _pick("brk_scene", own or rng.choice(kinds))
    if back != "plain":
        more.scene(doc, back, film, random.Random(rng.random()), bg, use, W, H)
    elif luminance(bg) < 0.08:
        _stars(doc, random.Random(rng.random()), bg, W, H)
    doc.layers.sort(key=lambda q: q[0] not in ("Stars", "Scene"))


def _loose(dice, film, bg, use, W, H, kind, first=600):
    """Loose bricks in layers behind everything, a few before it at the edges: [(depth, number, part, X, Y, stud, how it is made)]"""
    out, m, no = [], min(W, H), first
    if kind == "none":
        return out
    for q, d in layers(6, 0.16, 1.9):
        stud, front, e = m / 60 * q, d > 0.99, m / 12 * q
        for _ in range(max(2, int((26 - 20 * d if not front else 3) * W * H / m ** 2 * (0.5 if kind == "some" else 1)))):
            c, ph, size, h = dice.choice(use), dice.random(), dice.choice(SIZES), dice.choice([BRICK, BRICK, PLATE])
            x, y = dice.uniform(0, W + 2 * e), dice.uniform(0, H + 2 * e)
            if front:
                x = dice.choice([dice.uniform(0, 0.10), dice.uniform(0.90, 1.0)]) * (W + 2 * e)
            falls = max(1, round(anim.seconds() * (0.05 + 0.22 * d))) if kind == "fall" and film.live else 0
            X = x - e + 0.10 * e * math.sin(film.glide(6, 1, ph))
            Y = (y + film.now * falls * (H + 2 * e) if falls else y + 0.14 * e * math.sin(film.glide(5, 1, ph * 3))) % (H + 2 * e) - e
            out.append((9.0 if front else -9 + d, no, "Front" if front else "Behind", X, Y, stud, (mix(c, bg, 0.70 * (1 - d) ** 1.3), size, h, d < 0.25)))
            no += 1
    return out


def _lay(doc, film, things, pose=None):
    """Draw them, far ones first, or only tell where they are. how it is made: () -> (cells, middle), or -> (None, what draws it), or a loose brick."""
    still = anim._T.set(None)
    pose = film.n if pose is None else pose
    glide.tell(doc, pose)
    try:
        for _near, k, part, X, Y, size, make in sorted(things, key=lambda q: (q[0], q[1])):
            if ONLY.get():
                glide.tell(doc, pose, f"Thing {k}", X, Y, size, part)
                continue
            film.dice = random.Random(film.seed + 7919 * pose + 104729 * k)
            if isinstance(make, tuple):
                c, (a, b), h, simple = make
                loose_brick(doc, film, a, b, h, c, X, Y, size, k, part, simple)
                continue
            film.thin = False                                                 # (it may say that its studs can be plain)
            vox, mid = make()
            if vox is None:
                name = f"Thing {k}" if film.live else part
                if film.live:
                    glide.tell(doc, pose, name, X, Y, size, part)
                mid(doc, name, X, Y, size)
            elif vox:
                _set(doc, film, vox, mid, X, Y, size, k, part)
    finally:
        anim._T.reset(still)
    doc.pose = pose


def _parts(doc, film, W, H, balls):
    cover = glide.cover if film.live else functools.partial(_cover, doc)
    doc.parts = {"logo": cover, "round": balls}
    bolts.tell(W, H, balls, cover, solid=True, stand=glide.stand if film.live else None)


def _thin(film, make):
    """The same, with plain studs: for what is small, many, and mostly hidden."""
    def out():
        got = make()
        film.thin = True
        return got
    return out


def _made(film, q, kind, tall, seed, c, T, trim="none", paint=None):
    """A letter as a thing: () -> (cells, middle). paint(places on the letter) -> (which colour, the colours)"""
    look = _letter(q, kind, tall, seed)
    deep = {"slim": 1.9, "puffy": 2.7, "round": 3.1}.get(kind, 2.4) * tall / 20

    def make():
        on, Q, part, mid, _tier = _body(film, look, tall, deep, kind in SOFT, T, 1.0, 0, 0.0, trim, seed, "none", (q, kind, tall, seed), "solid")
        shades, ramp = paint(Q) if paint else (np.zeros(on.shape, int), [c])
        n = len(ramp)
        return _cells(on, np.where(part == 1, n, np.where(part == 2, n + 1, shades)), [*ramp, shade(c, 0.45 if luminance(c) < 0.4 else -0.45), shade(c, -0.40 if luminance(c) > 0.10 else 0.3)]), mid
    return make


# ------------------------------------------------------------------ round a planet
def brick_orbit(rng, W, H, pal=None):
    from .bricks6 import _world
    lines, word, logo = _word(rng)
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("neon", "candy", "classic", "ocean", "retro"))
    core = _pick("brk_core", rng.choice(["earth", "earth", "giant", "giant", "rings", "moon", "mirror", "smileys", "donuts", "eyes", "hearts"]))
    rounds = _pick("brk_round", rng.choice(["one", "one", "two", "three"]) if core != "rings" else "one")
    kind = _pick("brk_type", rng.choice(["puffy", "puffy", "chunky", "round", "block", "fat", "groovy"]))
    kind = kind if kind in FACES else "puffy"
    trim = _pick("brk_trim", rng.choice(["none", "none", "sides", "both"]))
    bits = _pick("brk_bits", rng.choice(["some", "many", "many"]))
    _back(doc, rng, film, bg, use, W, H, ["plain", "plain", "nebula", "nebula", "rays", "rings", "speed", "shatter"])
    text = " ".join("".join(L) for L in lines) if not logo else lines[0]
    if isinstance(text, str):
        text = text + ("  " if len(text) > 5 else " ")
    seed = rng.randrange(10 ** 6)
    m = min(W, H)
    tall = 13
    gap = 1.2
    wide = lambda q: tall * 0.5 if q == " " else _letter(q, kind, tall, seed)[1] + gap + 3.6 if not logo else _letter(q, kind, tall, seed)[1] + tall * 0.8
    once = [(q, wide(q)) for q in text]
    long = sum(w for _q, w in once)
    dice = random.Random(rng.random())
    things, balls = _loose(dice, film, bg, use, W, H, bits), []
    #        how far off the middle, how large, how it leans, which way it goes
    R_ = min(W * 0.40, H * 0.52)
    rings = {"one": [(0.0, 1.0, 0.20, 1)], "two": [(-0.38, 0.94, 0.14, -1), (0.38, 0.94, 0.14, 1)], "three": [(-0.62, 0.80, 0.10, -1), (0.0, 1.0, 0.10, 1), (0.62, 0.80, 0.10, -1)]}.get(rounds, [(0.0, 1.0, 0.20, 1)])
    small = {"one": 1.0, "two": 0.80, "three": 0.74}.get(rounds, 1.0)
    s = m * 0.165 / tall * min(1.6, max(0.35, params.get().logo_size))        # about how large a letter should be; then as many words as fit
    many = max(3 if len(once) <= 9 else 2, round(TAU * R_ / (s * small) / long))      # (the word before us may not reach round to the sides)
    round_ = long * many / TAU                                                # how far from the middle they are, in studs
    s = min(R_ / round_ / small, m * 0.21 / tall)
    flat = 0.27                                                               # how far we look down on the rings
    no = 0
    c0 = max(use, key=lambda c: sum(min(260, _far(c, q)) for q in use) + 0.5 * min(200, _far(c, bg)))      # of the planet; the letters keep away from it
    seen = {"earth": "#2A7FD0", "smileys": "#FFD21F", "mirror": "#B4C0D2", "eyes": "#F4F3EE", "donuts": "#D9A05A"}.get(core, c0)
    inks = [c for c in [*use, "#FBFAF5"] if _far(c, seen) > 190 and _far(c, bg) > 110 and not (core == "earth" and int(c[5:7], 16) > int(c[1:3], 16) + 50)] or ["#FBFAF5" if luminance(seen) < 0.5 else "#24262D"]
    inks = inks[:4]
    for j, (off, r, lean, way) in enumerate(rings):
        a0 = dice.uniform(0, 1) * 0 + 0.5 * j
        turns = max(1, round(anim.seconds() / 14 * many)) if film.live else 0      # by whole words: the loop closes
        base = lambda now: -way * TAU * now * turns / many
        a = a0 - (0.5 * (long - (once[-1][1] if once[-1][0] == " " else 0)) / round_ if not film.live else 0.0)      # in a picture the word stands right before us
        for k in range(many):
            x = 0.0
            for i, (q, w) in enumerate(once):
                mid_ = (x + w / 2 + k * long) / round_
                x += w
                no += 1
                if q == " ":
                    continue
                t_glide, t_pose = (base(film.now), base(film.t)) if film.live else (0.0, 0.0)
                th, tp = a + mid_ + t_glide, a + mid_ + t_pose
                near = math.cos(th)
                X0, Y0 = R_ * r * math.sin(th), R_ * r * flat * near - off * R_ * 0.82
                X, Y = W / 2 + X0 * math.cos(lean) - Y0 * math.sin(lean), H / 2 + X0 * math.sin(lean) + Y0 * math.cos(lean)
                size = s * small * (1 + 0.20 * near) * (0.94 if r < 1 else 1.0)
                c = inks[(i + j) % len(inks)] if rounds == "one" and len(inks) > 1 and seed % 3 else inks[j % len(inks)]
                if near < 0:
                    c = mix(c, bg, 0.12 + 0.46 * -near)
                T = _turn(-tp + film.off(0.03), 0.0)
                things.append((near * 2 + (0.0 if near < 0 else 0.5), no, "Letters" if near > 0.0 else "Behind", X, Y, size, _made(film, q, kind, tall, seed, c, T, trim)))
    if core != "none":
        R = 15.0
        own, ph = dice.choice(use), dice.random()
        c = c0
        size = R_ * (0.66 if core != "rings" else 0.62) / R
        size *= {"three": 1.20, "two": 1.0}.get(rounds, 1.0)
        X, Y = W / 2, H / 2 + (0.02 * m * math.sin(film.glide(5)))
        if core in ("earth", "giant", "rings", "moon"):
            form = _world(dice, core, [c0, shade(c0, 0.25), shade(c0, -0.25), mix(c0, use[-1], 0.4)] if core != "moon" else [mix(c0, "#9AA0AC", 0.6)])
            make = lambda R=R, ph=ph: form(film, R, None, 1, ph)
        else:
            make = lambda R=R, ph=ph, c=c, own=own: (more.ball if core in more.BALLS else _ball)(core, film, R * 0.92, c, use, own, ph, film.round(9, 1, ph))
        things.append((0.2, 590, "Behind", X, Y, size, make))
        balls.append((X, Y, R * size * 0.9, 0))
    for i in range(dice.choice([2, 3, 4])):                                   # little moons on ways of their own
        ph, c, k = dice.random(), dice.choice(use), dice.choice(["planets", "stars", "blobs", "mirror", "gems"])
        a = film.glide(10 + 3 * i, 1, ph)
        X, Y, near = W / 2 + W * 0.45 * math.cos(a), H / 2 + H * (0.40 - 0.06 * i) * math.sin(a), math.sin(a)
        own, R = _soft(dice) if k == "blobs" else dice.choice(use), dice.uniform(4.2, 6.0)
        size = m / 170 * (1 + 0.25 * near)
        things.append((3.0 if near > 0 else -4.0, 570 + i, "Front" if near > 0 else "Behind", X, Y, size, lambda k=k, R=R, c=c, own=own, ph=ph: (more.ball if k in more.BALLS else _ball)(k, film, R, c, use, own, ph, film.round(7, 1, ph))))
        balls.append((X, Y, R * size * 0.9, 1 + i))
    _lay(doc, film, things)
    _parts(doc, film, W, H, balls)
    what = "Logo" if logo else word.title()
    thing = {"earth": "a Blue Planet", "giant": "a Gas Giant", "rings": "a Ringed Planet", "moon": "a Moon", "mirror": "a Mirror Ball", "smileys": "a Smiley", "donuts": "a Donut", "eyes": "an Eyeball", "hearts": "a Heart"}.get(core, "the Middle")
    title = f"{what} Orbiting {thing} in {name} Toy Brick Letters, Claymation Style 3D Typography, Playful Text Ring in Space"
    return doc, _say("brick_orbit", f"{what} in Orbit", title, [f"{what} in Orbit", f"Brick Letters Around {thing}", "Orbiting Toy Brick Text"], f"The word {what} in toy brick letters that circle round {thing[0].lower() + thing[1:]}." if not logo else f"A logo of toy bricks that circles round {thing[0].lower() + thing[1:]}.",
                     ["lettering", "typography", "orbit", "planet", "space", "circle", "ring", "floating", "claymation", "stop motion", *([] if logo else [q.lower() for q in word.split()])], use[:6], bg)


# ------------------------------------------------------------------ islands
#                 top, its other tones, earth, rock, what grows (crown colours), water, sky by day
_LANDS = {"meadow": (["#7CCB4A", "#6DBE40", "#8DD85A"], "#8A5A34", "#7C7F86", ["#2F8F3C", "#3FA84A", "#257A34"], "#3FB4E8"),
          "autumn": (["#B9A23C", "#A98E32", "#C9B34C"], "#7A4A2A", "#6E6A68", ["#E0662A", "#D9412A", "#F0A22E"], "#4AA3C8"),
          "winter": (["#F6FAFF", "#E4EEF8", "#FFFFFF"], "#8C97A8", "#6B7686", ["#E9F2FB", "#4F8A6A", "#D3E4F2"], "#A9DCF5"),
          "desert": (["#EBC477", "#E0B463", "#F2D08C"], "#C98A48", "#A8683A", ["#4E9A4A", "#5FAE55", "#3E8A40"], "#35B8C8"),
          "beach": (["#F3DFA2", "#EBD390", "#F8E9B8"], "#D8B878", "#9A8F84", ["#2FA84A", "#44BC55", "#239040"], "#25C4D8"),
          "candy": (["#FF9CCB", "#FFB3DA", "#FF86BE"], "#8A4B2E", "#5E3220", ["#7ADBE8", "#FFE46A", "#C79BFF"], "#FFFFFF"),
          "lava": (["#3A3038", "#2E262E", "#4A3C44"], "#241C22", "#1A151A", ["#5A2A22", "#7A3426", "#3E2A2A"], "#FF7A1E"),
          "blossom": (["#7CC46A", "#6DB65C", "#8ED27C"], "#8A5F42", "#80828C", ["#FFB3D1", "#FF93BE", "#FFD0E2"], "#5CC0EC")}


LOW = 34                                                                      # so many plates an island reaches down at most


def _isle(q, kind, tall, seed, land, i, film, logo):
    """One letter as an island: (cells, middle), laid flat; it is read along u."""
    from .bricks7 import _look_up
    g = random.Random(seed + 97 * i)
    top, earth, rock, crown, water = _LANDS[land]
    A, wide, foot, room = _letter(q, kind, tall)
    high = A.shape[0] / FINE - 2 * room if logo else tall
    nx, ny = int(math.ceil(wide)) + 2, int(math.ceil(high)) + 2
    a, b = np.meshgrid(np.arange(nx) - 0.5, np.arange(ny) - 0.5, indexing="ij")
    d = _look_up(A, (a + room) * FINE - 0.5, (high - b + foot) * FINE - 0.5)
    on = d > (-1.2 if not logo else -0.3)                                     # (a little broader than the letter: something has to grow on it)
    vox = {}
    low = {}
    brim = {"winter": "#BFD6EE", "lava": "#FF8A2A", "desert": "#FBE6B4", "beach": "#FFF6D6", "candy": "#FFF3FA"}.get(land, "#F1E2A8")      # a light rim: so the letter is read, whatever grows on it
    for x, y in np.argwhere(on):
        x, y = int(x), int(y)
        deep = 6 + int(4.4 * max(0.0, d[x, y]) + 2.2 * (1 + math.sin(x * 1.1 + i * 2 + 1.7 * math.sin(y * 0.8))) + g.random() * 2.2)
        low[x, y] = deep
        for z in range(-deep, 1):
            vox[x, y, z] = brim if z >= -1 and d[x, y] < (0.15 if not logo else 0.5) else top[(x // 2 * 7 + y // 2 * 13 + i) % 11 % 3] if z >= 0 or z == -1 and (x * 3 + y * 5) % 4 else earth if z > -4 - (x * 5 + y * 3) % 3 else shade(rock, -0.10 if (x // 2 + y // 2 + z // 3) % 3 == 0 else 0.04)
    inside = [p for p in low if d[p] > 1.0]
    g.shuffle(inside)
    taken = []

    def free(r):
        for p in inside:
            if all(math.hypot(p[0] - u, p[1] - v) > r + e for u, v, e in taken):
                taken.append((*p, r))
                return p
        return None
    # ---- a pond, and the water that falls from the edge towards us
    run = film.n if film.live else 0
    edges = [p for p in low if (p[0], p[1] + 1) not in low and (p[0] + 1, p[1] + 1) not in low and (p[0] + 1, p[1]) in low and (p[0] + 1, p[1] + 1) not in low]
    if edges and (i % 2 == seed % 2 or len(low) > 300):
        x, y = g.choice(edges)
        taken.append((x, y, 2.6))
        for u in range(x - 2, x + 4):
            for v in range(y - 4, y + 1):
                if (u, v) in low and ((u - x - 0.5) / 2.2) ** 2 + ((v - y + 1) / 2.6) ** 2 < 1.3:
                    vox[u, v, 0] = mix(water, "#FFFFFF", 0.35 if (u + v + run) % 5 == 0 else 0.0)
        long = 20 + g.randrange(10)
        for u in (x, x + 1):
            for z in range(-long, 1):
                if (u + 3 * z + run * 2) % 13 or z > -long + 5:
                    vox[u, y + 1, z] = mix(water, "#FFFFFF", (0.55 if (z + run + u * 3) % 4 == 0 else 0.12) if land != "lava" else 0.0) if land != "lava" else ("#FFD23E" if (z + run + u * 3) % 4 == 0 else "#FF7A1E")
    # ---- what grows and stands there
    tree = 0
    for _ in range(max(2, len(low) // (74 if land != "lava" else 110))):
        p = free(2.3)
        if not p:
            break
        x, y = p
        tree += 1
        c = g.choice(crown)
        kind_ = g.random()
        if land == "desert" or land == "beach" and kind_ < 0.0:               # a cactus
            h = g.randrange(6, 10)
            for z in range(1, h):
                vox[x, y, z] = c
            for z in range(h // 2, h - 1):
                vox[x + 1, y, z] = c
            continue
        if land == "beach":                                                   # a palm
            h = g.randrange(9, 13)
            for z in range(1, h):
                vox[x, y, z] = "#A9743C"
            for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for e in range(1, 4):
                    vox[x + u * e, y + v * e, h - (1 if e == 3 else 0)] = c
                    if e == 1:
                        vox[x + u, y + v, h - 1] = "#8A4B2E"
            vox[x, y, h] = c
            continue
        if land == "candy" and kind_ < 0.5:                                   # a lollipop
            for z in range(1, 6):
                vox[x, y, z] = "#FFFFFF"
            for u in range(-2, 3):
                for z in range(6, 15):
                    if u * u + ((z - 10) * 0.45) ** 2 < 4.6:
                        vox[x + u, y, z] = c if (u * u + ((z - 10) * 0.45) ** 2) ** 0.5 % 1.6 < 0.8 else "#FFFFFF"
            continue
        if land == "lava":                                                    # a bare rock, or a small volcano
            for r, z in ((2, 1), (2, 2), (1, 3), (1, 4), (0, 5)):
                for u in range(-r, r + 1):
                    for v in range(-r, r + 1):
                        vox[x + u, y + v, z] = "#FF7A1E" if z >= 4 else c
            continue
        pine = land == "winter" or land == "meadow" and kind_ < 0.45
        h = g.randrange(2, 4)
        for z in range(1, h + 1):
            vox[x, y, z] = "#7A4E2E"
        if pine:
            c = "#3E7F5C" if land == "winter" else c
            for j, r in enumerate((2.3, 2.3, 1.5, 1.5, 1.5, 0.8, 0.8, 0.4)):
                for u in range(-2, 3):
                    for v in range(-2, 3):
                        if u * u + v * v <= r * r + 0.3:
                            vox[x + u, y + v, h + 1 + j] = "#F6FAFF" if land == "winter" and j % 3 == 1 else c
        else:
            r = g.choice([1.9, 2.3])
            for u in range(-2, 3):
                for v in range(-2, 3):
                    for z in range(0, 9):
                        if u * u + v * v + ((z - 4) * 0.52) ** 2 < r * r:
                            vox[x + u, y + v, h + 1 + z] = shade(c, 0.12 if (u * 3 + v * 5 + z) % 4 == 0 else 0.0)
    if g.random() < 0.55 and tree and land != "lava":                         # a little house
        p = free(2.6)
        if p:
            x, y = p
            wall, roof = g.choice(["#FFF6E4", "#F4D8B0", "#FFFFFF"]), g.choice(["#D9412A", "#2F6FC4", "#8E3B8C", "#E88A1E"])
            for u in range(-2, 2):
                for v in range(-2, 2):
                    for z in range(1, 6):
                        vox[x + u, y + v, z] = "#5A3524" if v == 1 and u == 0 and z < 5 else "#FFE07A" if (v == 1 and u == -2 or u == 1 and v == -1) and z in (3, 4) else wall
                for z in range(4):
                    for v in range(-3 + z, 3 - z):
                        vox[x + u, y + v, 6 + z] = roof
    vox = {(u, v, z + LOW): c for (u, v, z), c in vox.items() if z >= -LOW}      # (a build has no cells below its floor)
    for p in inside[::9]:                                                     # flowers, or stones
        if (p[0], p[1], 1 + LOW) not in vox and all(math.hypot(p[0] - u, p[1] - v) > 1.6 for u, v, _e in taken):
            vox[p[0], p[1], 1 + LOW] = g.choice(["#FFFFFF", "#FFD23E", "#FF6FA8"] if land in ("meadow", "blossom", "autumn", "candy") else ["#B8C4D2", shade(rock, 0.2)])
    return vox, (nx / 2, ny / 2, LOW * PLATE)


def brick_isles(rng, W, H, pal=None):
    p = params.get()
    lines, word, logo = _word(rng, 20, 6)
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("ocean", "pastel", "candy", "classic"))
    land = _pick("brk_isle", rng.choice(list(LANDS)))
    land = land if land in _LANDS else "meadow"
    kind = _pick("brk_type", rng.choice(["chunky", "chunky", "round", "fat", "slab", "block"]))
    kind = kind if kind in ("chunky", "round", "fat", "slab", "block", "groovy", "poster") else "chunky"
    sky = {"meadow": "#BFE6F7", "autumn": "#FBE3C4", "winter": "#CFE0F2", "desert": "#FFE2B8", "beach": "#B9F0F2", "candy": "#FFE3F3", "lava": "#2A1220", "blossom": "#D8EDFB"}[land]
    if not p.custom_palette and not p.picks and p.brk_tone == "auto":
        bg = sky if _pick("brk_back", "dark" if land == "lava" or rng.random() < 0.2 else "light") == "light" or land == "lava" else {"winter": "#16284A", "lava": "#2A1220"}.get(land, "#1C2A5A")
        doc.background = bg
    sky_ = [mix(bg, "#FFFFFF", 0.7), mix(bg, "#FFB37A", 0.6), mix(bg, "#7A5CFF", 0.4)]
    _back(doc, rng, film, bg, sky_, W, H, ["clouds", "clouds", "clouds", "rays", "plain"])
    longest = max(len(L) for L in lines)
    tall = 38 if logo else 26 if longest <= 5 else 22 if longest <= 8 else 18
    seed, m = rng.randrange(10 ** 6), min(W, H)
    gap, lead = tall * 0.24, tall * 1.42
    place = []
    for r, L in enumerate(lines):
        x = 0.0
        row = []
        for q in L:
            w = tall * 0.45 if q == " " else _letter(q, kind, tall)[1] + gap
            row.append((q, x + w / 2))
            x += w
        place += [(q, u - x / 2, (r - (len(lines) - 1) / 2) * lead) for q, u in row if q != " "]
    half = tall * 0.6
    P = [((u - v) * iso.C30, (u + v) * iso.S30) for _q, a, b in place for u in (a - half * 0.8, a + half * 0.8) for v in (b - half, b + half)]
    x0, x1, y0, y1 = min(q[0] for q in P), max(q[0] for q in P), min(q[1] for q in P), max(q[1] for q in P)
    s = min(W * 0.90 / (x1 - x0), H * 0.84 / (y1 - y0 + 16)) * min(1.5, max(0.4, p.logo_size))
    dice = random.Random(rng.random())
    things = []
    for i, (q, a, b) in enumerate(place):
        X, Y = W / 2 + ((a - b) * iso.C30 - (x0 + x1) / 2) * s, H / 2 + ((a + b) * iso.S30 - (y0 + y1) / 2 + 1.5) * s
        ph = dice.random()
        Y += s * 1.5 * math.sin(film.glide(5, 1, ph)) + s * dice.uniform(-1.4, 1.4)
        things.append(((a + b) / 50, i + 1, "Letters", X, Y, s, lambda q=q, i=i: _isle(q, kind, tall, seed, land, i, film, logo)))
    for i in range(int(7 * W * H / m ** 2)):                                  # clouds, and small rocks
        ph, front = dice.random(), i % 4 == 0
        X = (dice.random() + (film.now if film.live else 0.0)) % 1.0 * (W * 1.3) - W * 0.15
        Y = H * (dice.choice([dice.uniform(0.03, 0.24), dice.uniform(0.78, 0.97)]) if not front else dice.choice([0.05, 0.95]))
        R = dice.uniform(6, 10)
        rock_ = dice.random() < 0.3
        c = _LANDS[land][2]
        size = s * dice.uniform(0.5, 0.9) * (1.2 if front else 1.0)
        things.append((8.0 if front else -8.0 + i * 0.01, 500 + i, "Front" if front else "Behind", X, Y, size,
                       (lambda R=R, ph=ph, c=c: _ball("blobs", film, R * 0.6, c, use, _soft(random.Random(ph)), ph, 0.0)) if rock_ else (lambda R=R, ph=ph: more.ball("clouds", film, R, "#FFFFFF", use, "#FFFFFF", ph, 0.0))))
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    what = "Logo" if logo else word.title()
    where = {"meadow": "Green Meadow", "autumn": "Autumn", "winter": "Winter", "desert": "Desert", "beach": "Tropical Beach", "candy": "Candy Land", "lava": "Volcano", "blossom": "Cherry Blossom"}[land]
    title = f"{what} as Floating {where} Islands Built From Toy Bricks, Isometric 3D Letter Landscape With Trees and Waterfalls, Playful Typography"
    return doc, _say("brick_isles", f"{what} as Floating Islands", title, [f"{what} as Floating Islands", f"{where} Letter Islands", "Toy Brick Island Lettering"], f"{'A logo' if logo else 'The word ' + what} as islands of toy bricks that float in the sky.",
                     ["lettering", "typography", "island", "floating", "sky", "landscape", "nature", "isometric", "trees", "waterfall", where.lower(), *([] if logo else [q.lower() for q in word.split()])], [*_LANDS[land][0][:1], _LANDS[land][1], _LANDS[land][3][0], _LANDS[land][4]], bg)


# ------------------------------------------------------------------ a trail of copies
def brick_echo(rng, W, H, pal=None):
    p = params.get()
    lines, word, logo = _word(rng, 18, 7)
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("neon", "candy", "retro", "classic"))
    trail = _pick("brk_trail", rng.choice(["deep", "deep", "up", "down", "side", "wave", "wave", "spiral", "zoom"]))
    tint = _pick("brk_tint", rng.choice(["set", "set", "rainbow", "fade", "two", "heat"]))
    kind = _pick("brk_type", rng.choice(["chunky", "chunky", "puffy", "round", "fat", "groovy", "block"]))
    kind = kind if kind in FACES else "chunky"
    bits = _pick("brk_bits", rng.choice(["none", "none", "some", "many"]))
    n = {"few": 5, "some": 8, "many": 13}.get(_pick("brk_many", rng.choice(["some", "some", "many"])), 8)
    _back(doc, rng, film, bg, use, W, H, ["plain"] * 5 + ["dots", "rays", "rings", "grid"])
    seed, m = rng.randrange(10 ** 6), min(W, H)
    many = sum(len(L) for L in lines)
    n = max(4, round(n * min(1.0, 7 / many) ** 0.4))
    if p.word_set >= 25:
        n = min(n, max(4, 50 // max(1, many)))                                # (the files must not grow too large for the stock sites)
    tall = 20 if many <= 6 else 17
    wide = lambda q: tall * 0.42 if q == " " else (_letter(q, kind, tall, seed)[1] + 5.0) * iso.C30
    rows = [[(q, wide(q)) for q in L] for L in lines]
    W_ = max(sum(w for _q, w in L) for L in rows)
    high = _letter(lines[0][0], kind, tall)[0].shape[0] / FINE - 10 if logo else tall
    lead = high * 1.34 + 4
    H_ = lead * len(lines)
    dx, dy = {"deep": (-0.34, -0.42), "up": (0.0, -0.62), "down": (0.0, 0.62), "side": (-0.55, 0.0), "wave": (0.0, -0.60), "spiral": (0.0, 0.0), "zoom": (0.0, 0.0)}.get(trail, (-0.34, -0.42))
    s = min(W * 0.86 / (W_ + abs(dx) * tall * 1.6), H * 0.84 / (H_ + 4 + (abs(dy) * tall * 1.9 if trail not in ("spiral", "zoom") else tall * 0.8))) * min(1.6, max(0.35, p.logo_size))
    if trail in ("spiral", "zoom"):
        s = min(s, W * 0.56 / W_, H * 0.40 / H_)
    step = 2.7 * tall * s / max(5, n)                                         # from copy to copy
    front = max(_apart(cols + ["#FBFAF5", "#24262D"], bg, 0.3), key=lambda c: min(330, _far(c, bg)) + 0.9 * (max(int(c[i:i + 2], 16) for i in (1, 3, 5)) - min(int(c[i:i + 2], 16) for i in (1, 3, 5))) - 260 * (luminance(c) < 0.05) + 60 * (luminance(c) > 0.8))
    rest = [c for c in use if _far(c, front) > 170] or [shade(front, -0.45), shade(front, 0.35)]
    RAIN = ["#E8322E", "#FF8A1E", "#FFD21F", "#35B44A", "#1C8CE0", "#6A3FD6", "#E24BA8"]
    HEAT = ["#FFE45A", "#FFB01E", "#FF7A1E", "#E8322E", "#B3186A", "#6A1FA0", "#2E1A7A"]
    grad = lambda L, q: (lambda x: mix(L[int(x)], L[min(len(L) - 1, int(x) + 1)], x % 1))(min(0.999, max(0.0, q)) * (len(L) - 1))
    tone = {"rainbow": lambda k: RAIN[(k - 1) % 7], "heat": lambda k: grad(HEAT, (k - 1) / max(1, n - 1)), "two": lambda k: rest[0] if k % 2 else (rest[1] if len(rest) > 1 else shade(rest[0], 0.4)),
            "fade": lambda k: mix(front, bg, 0.18 + 0.74 * k / n)}.get(tint, lambda k: rest[(k - 1) % len(rest)])
    dice = random.Random(rng.random())
    things = _loose(dice, film, bg, use, W, H, bits, 5000)
    move = _pick("brk_dance", rng.choice(["wave", "wave", "sway", "hop"]))
    base_x, base_y = W / 2 - dx * step * n * 0.42, H / 2 - dy * step * n * 0.42
    no = 0
    for k in range(n, -1, -1):                                                # the farthest copy first
        c = front if k == 0 else tone(k)
        late = 0.055 * k                                                      # each does what the one before it did a moment ago
        size = s * (1 - 0.022 * k if trail not in ("zoom", "spiral") else 1.085 ** k)
        for r, L in enumerate(rows):
            x = -sum(w for _q, w in L) / 2
            for i, (q, w) in enumerate(L):
                if q == " ":
                    x += w
                    continue
                beat = -0.10 * i - late
                ox, oy = (x + w / 2) * size, (r - (len(rows) - 1) / 2) * lead * size
                X, Y = base_x + dx * step * k + ox, base_y + dy * step * k + oy
                if trail == "wave":
                    X += 0.5 * tall * s * math.sin(0.55 * k + film.glide(4) * 1.0) * min(1.0, k / 3)
                elif trail == "spiral":
                    a = 0.42 * k + 0.0
                    X += 0.22 * tall * s * k ** 0.8 * math.cos(film.glide(6, 1, a / TAU))
                    Y += 0.22 * tall * s * k ** 0.8 * math.sin(film.glide(6, 1, a / TAU))
                elif trail == "zoom":
                    X, Y = W / 2 + ox + 0.05 * m * (k / n) * math.sin(film.glide(6, 1, -late)), H / 2 + oy + 0.05 * m * (k / n) * math.cos(film.glide(6, 1, -late))
                amp = tall * s * (0.10 if move != "hop" else 0.22)
                if move == "hop":
                    Y -= amp * max(0.0, math.sin(film.glide(2.4, 1, beat)))
                elif move == "wave":
                    Y += amp * math.sin(film.glide(3.2, 1, beat))
                elif move == "sway":
                    X += amp * 1.2 * math.sin(film.glide(4, 1, -late))
                no += 1
                made = _made(film, q, kind, tall, seed, c, _turn(0.0, 0.0))
                things.append((1.0 - k, no, "Letters" if k == 0 else "Behind", X, Y, size, _thin(film, made) if k > 1 and p.word_set >= 25 else made))
                x += w
    _lay(doc, film, things, 0)                                                # (nothing changes its shape: all is drawn once for the whole video)
    _parts(doc, film, W, H, [])
    what = "Logo" if logo else word.title()
    title = f"{what} With a Colorful Echo Trail in {name} Toy Brick Letters, Kinetic 3D Typography, Retro Repeating Text Effect"
    return doc, _say("brick_echo", f"{what} Echo", title, [f"{what} Echo Trail", "Repeating Brick Letters", "Kinetic Toy Brick Type"], f"{'A logo' if logo else 'The word ' + what} in toy brick letters with a long trail of coloured copies.",
                     ["lettering", "typography", "echo", "trail", "repeat", "kinetic", "retro", "poster", "colorful", "motion", *([] if logo else [q.lower() for q in word.split()])], [front, *rest][:6], bg)


# ------------------------------------------------------------------ into single bricks
def _pieces(on, col):
    """The cells of a letter as bricks, in the order in which they can be drawn: [(x, y, z, dx, dy, colour)]"""
    from .bricks import _merge
    out = []
    for z in range(on.shape[2]):
        cells = {(int(a), int(b)): col(int(a), int(b), z) for a, b in np.argwhere(on[..., z])}
        if not cells:
            continue
        L = _merge(cells, random.Random(z * 31 + 5), z)
        out += [(x, y, z, dx, dy, c) for x, y, dx, dy, c in (L[i] for i in _sorted([(x, y, x + dx, y + dy) for x, y, dx, dy, _c in L]))]
    return out


def brick_burst(rng, W, H, pal=None):
    p = params.get()
    lines, word, logo = _word(rng, 16, 6)
    name, cols, bg, use, film, doc = _start(rng, W, H, pal)
    how = _pick("brk_burst", rng.choice(["blast", "blast", "sweep", "sweep", "rain", "whirl", "rise", "shuffle"]))
    kind = _pick("brk_type", rng.choice(["chunky", "chunky", "block", "slab", "fat", "poster"]))
    kind = kind if kind in ("chunky", "block", "slab", "fat", "poster", "groovy", "round") else "chunky"
    skin = _pick("brk_paint", rng.choice(["one", "one", "confetti", "courses", "fade"]))
    many = sum(len(L) for L in lines)
    _back(doc, rng, film, bg, use, W, H, ["plain"] * 4 + ["speed", "rays", "rings", "nebula", "shatter", "dots"])
    seed, m = rng.randrange(10 ** 6), min(W, H)
    tall = 24 if logo else 18 if many <= 5 else 15 if many <= 9 else 12
    deep = 2 if many <= 9 else 1
    looks = {q: _letter(q, kind, tall) for L in lines for q in L if q != " "}
    wide = lambda q: tall * 0.45 if q == " " else (looks[q][1] + 2.4 + deep) * iso.C30
    W_ = max(sum(wide(q) for q in L) for L in lines)
    high = looks[lines[0][0]][0].shape[0] / FINE - 10 if logo else tall
    lead = high * 1.35 + 5
    s = min(W * 0.84 / W_, H * 0.70 / (lead * len(lines))) * min(1.6, max(0.35, p.logo_size))
    dice = random.Random(rng.random())
    now = film.now if film.live else None

    def apart(q, u):
        """How far apart it is, 0 whole .. 1, for a brick with the dice q at u (0 left .. 1 right) of the word. The loop begins with the word whole."""
        ease = lambda v: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, v)))
        if now is None:
            return {"blast": 0.004 + 0.17 * q ** 6, "sweep": max(0.0, (u - 0.60) / 0.40) ** 1.5 * (0.10 + 0.75 * q * q)}.get(how, max(0.0, (u - 0.56) / 0.44) ** 1.4 * (0.05 + 0.70 * q * q))
        late = 0.16 * u if how in ("sweep", "rain", "rise", "whirl") else 0.0
        go, back = 0.26 + late + 0.05 * q, 0.62 + late + 0.07 * q
        fast = 0.10 if how == "blast" else 0.17
        return (1 - (1 - ease((now - go) / (2.4 * fast))) ** 2) * (1 - ease((now - back) / 0.15) ** 1.4)
    things, no = [], 0
    count = 0
    mid = W / 2, H / 2
    for r, L in enumerate(lines):
        x0 = W / 2 - sum(wide(q) for q in L) * s / 2
        for i, q in enumerate(L):
            w = wide(q)
            if q == " ":
                x0 += w * s
                continue
            A, wd, foot, room = looks[q]
            nx, nz = int(math.ceil(wd)), int(math.ceil((high if logo else tall) / BRICK))
            a, z_ = np.meshgrid(np.arange(nx) + 0.5, (np.arange(nz) + 0.5) * BRICK, indexing="ij")
            from .bricks7 import _look_up
            on = _look_up(A, (a + room) * FINE - 0.5, (z_ + foot) * FINE - 0.5) > 0
            on = np.repeat(on[:, None, :], deep, 1)
            c = use[count % len(use)]
            count += 1
            g = random.Random(seed + count)
            col = {"confetti": lambda x, y, z: use[(x // 2 * 7 + z * 13 + (x // 2 * z) % 5 + count) % len(use)], "courses": lambda x, y, z: use[(z + count) % len(use)],
                   "fade": lambda x, y, z: (lambda t: mix(use[0], use[1], round(t * 6) / 6))(min(1.0, z / max(1, nz - 1)))}.get(skin, lambda x, y, z: c)
            X0, Y0 = x0 + w * s / 2, H / 2 + (r - (len(lines) - 1) / 2) * lead * s
            hx, hy = iso.P(nx / 2, deep / 2, nz * BRICK / 2)
            for x, y, z, ddx, ddy, cc in _pieces(on, col):
                px, py = iso.P(x + ddx / 2, y + ddy / 2, (z + 0.5) * BRICK)
                X, Y = X0 + (px - hx) * s, Y0 + (py - hy) * s
                q1, q2, q3 = g.random(), g.uniform(-1, 1), g.uniform(-1, 1)
                e = apart(q1, min(1.0, max(0.0, X / W)))
                size = s
                if e > 0.0005:
                    dx, dy = X - mid[0], Y - mid[1]
                    far = math.hypot(dx, dy) + 1
                    if how == "blast":
                        k = e * m * (0.16 + 0.62 * q1 ** 1.5)
                        X, Y, size = X + dx / far * k * 1.2 + q2 * 0.24 * m * e, Y + dy / far * k + q3 * 0.28 * m * e, s * (1 + e * (1.7 * q1 - 0.45))
                    elif how == "sweep":
                        X, Y, size = X + e * m * (0.55 + 0.5 * q1), Y - e * m * (0.32 * q1 + 0.20) + q2 * 0.22 * m * e, s * (1 + 0.5 * e * q3)
                    elif how == "rain":
                        Y, X, size = Y - e * H * (0.75 + 0.5 * q1), X + q2 * 0.10 * m * e, s * (1 + 0.35 * e * q3)
                    elif how == "rise":
                        Y, X, size = Y + e * H * (0.75 + 0.5 * q1), X + q2 * 0.10 * m * e, s * (1 + 0.35 * e * q3)
                    elif how == "whirl":
                        a_ = e * (3.0 + 2.5 * q1)
                        k = 1 + e * (0.5 + 0.8 * q1)
                        X, Y = mid[0] + (dx * math.cos(a_) - dy * math.sin(a_) * 1.4) * k, mid[1] + (dx * math.sin(a_) * 0.5 + dy * math.cos(a_)) * k - e * 0.10 * m
                        size = s * (1 + 0.35 * e * math.sin(a_))
                    else:
                        X, Y = X + e * 0.5 * W * q2 * 0.8, Y + e * 0.5 * H * q3 * 0.9
                        size = s * (1 + 0.4 * e * (q1 - 0.5))
                no += 1
                things.append((0.0, no, "Letters", X, Y, size, (cc, (ddx, ddy), BRICK, False)))
            x0 += w * s
    bits = _pick("brk_bits", rng.choice(["none", "some", "many"]))
    things += _loose(dice, film, bg, use, W, H, bits, 100000)
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [])
    what = "Logo" if logo else word.title()
    does = {"blast": "Exploding", "sweep": "Crumbling", "rain": "Falling Into Place", "whirl": "in a Whirlwind", "rise": "Rising Into Place", "shuffle": "Scattering"}.get(how, "Exploding")
    title = f"{what} {does} in {name} Toy Bricks, 3D Letters Breaking Into Building Blocks, Dynamic Isometric Typography"
    return doc, _say("brick_burst", f"{what} {does}", title, [f"{what} {does}", "Exploding Brick Letters", "Letters Breaking Into Toy Bricks"], f"{'A logo' if logo else 'The word ' + what} in toy bricks that fly apart.",
                     ["lettering", "typography", "explosion", "burst", "scattered", "breaking", "dynamic", "assemble", "pieces", "isometric", *([] if logo else [q.lower() for q in word.split()])], use[:6], bg)


# ------------------------------------------------------------------ a town of letters
#          street, line, low houses, grass, lit windows, dark window, tower tones (None: the colours of the set)
_TOWNS = {"night": ("#262B3C", "#5B6480", ["#3A4260", "#48507A", "#333A54"], "#23503A", ["#FFE07A", "#FFD04A", "#FFF0B0"], "#1C2136"),
          "neon": ("#120C28", "#FF2E88", ["#241850", "#2E1E68", "#1C1440"], "#12304A", ["#00E5FF", "#FF2E88", "#F9F002"], "#0C081C"),
          "day": ("#8A8F9A", "#F4F4F0", ["#E8D9C0", "#D98A6A", "#B8C8D8", "#F2E6CC"], "#6BBF59", ["#BFE8FA", "#D8F2FF"], "#6FA8C8"),
          "sunset": ("#5A3A5E", "#FFB37A", ["#8E4A6A", "#A85A6E", "#6E3E66"], "#6A7A4A", ["#FFE08A", "#FFC45A"], "#4A2A4E"),
          "snow": ("#D6E2F0", "#A8BCD4", ["#6E86A8", "#8AA0C0", "#5A7296"], "#F4F9FF", ["#FFE07A", "#FFD04A"], "#33486A")}


def brick_skyline(rng, W, H, pal=None):
    from .bricks8 import _laid
    from .bricks9 import _cells_of
    p = params.get()
    lines, word, logo = _word(rng, 20, 7)
    name, cols, bg = _colors(rng, pal)
    town = _pick("brk_city", rng.choice(["night", "night", "neon", "day", "sunset", "snow"]))
    town = town if town in _TOWNS else "night"
    face = _pick("brk_face", rng.choice(["block", "block", "chunky", "slab"]))
    film = Film(rng)
    street, line, houses, grass, lit, dim_ = _TOWNS[town]
    longest = max(len(L) for L in lines)
    pitch = 1 if longest > 8 and not logo else 2
    face = "block" if pitch == 1 else face
    cells, many = _cells_of(lines, face, logo, pitch)
    dice = random.Random(rng.random())
    floors = {"low": 5, "medium": 8, "high": 13}.get(_pick("brk_high", rng.choice(["medium", "medium", "high", "low"])), 8)
    steps = [floors] * many
    X, Y = [(u - v) * iso.C30 for u, v in cells], [(u + v) * iso.S30 for u, v in cells]
    s = min(W * 0.84 / (max(X) - min(X) + 2), H * 0.76 / (max(Y) - min(Y) + 2 + floors * BRICK)) * min(1.5, max(0.4, p.logo_size))
    s = min(s, min(W, H) / 26)
    tones = [c for c in cols if 0.05 < luminance(c) < 0.8] or cols
    roof_far = lambda c: _far(c, street)
    one = max(cols + ["#FBFAF5"], key=roof_far)
    ink = _pick("brk_ink", rng.choice(["one", "each", "each", "white"]))
    roof = {"each": lambda k: tones[k % len(tones)], "white": lambda k: "#FBFAF5", "gold": lambda k: "#F2C230", "fade": lambda k: mix(tones[0], tones[-1], k / max(1, many - 1))}.get(ink, lambda k: one)
    doc = Doc(W, H, street)
    glide.tell(doc, film.n)
    kit = Kit(doc, s, W / 2 - (max(X) + min(X)) / 2 * s, H / 2 - (max(Y) + min(Y)) / 2 * s + floors * BRICK * s * 0.5)
    seed = dice.randrange(10 ** 6)
    B = 9                                                                     # streets every so many studs
    lane = lambda q: (q + seed % 5) % B < 3
    near = set()
    for u, v in cells:
        near.update((u + a, v + b) for a in range(-3, 4) for b in range(-3, 4))
    hash_ = lambda *k: (sum(q * n for q, n in zip(k, (73856093, 19349663, 83492791))) ^ seed * 2654435) % 1009

    def cover(w, h, win=None):
        from PIL import Image, ImageDraw
        x0, y0, wide = win or (0, 0, W)
        q = w / wide
        pic = Image.new("L", (w, h))
        d = ImageDraw.Draw(pic)
        for (u, v), k in cells.items():
            t = steps[k] * BRICK
            d.polygon([((a - x0) * q, (b - y0) * q) for a, b in (kit.at(u, v, t), kit.at(u + 1, v, t), kit.at(u + 1, v, 0), kit.at(u + 1, v + 1, 0), kit.at(u, v + 1, 0), kit.at(u, v + 1, t))], fill=255)
        return np.asarray(pic, np.float32) / 255
    if not ONLY.get():
        reach = int((W / iso.C30 + 2 * H) / s / 2) + int(floors * BRICK) + 12
        vox = {}
        beat = film.n if film.live else 0
        for u in range(-reach, reach):
            for v in range(-reach, reach):
                x, y = kit.at(u + 0.5, v + 0.5, 0)
                if not (-s * 3.5 < x < W + s * 3.5 and -s * 4 < y < H + s * (floors * BRICK + 4)):
                    continue
                k = cells.get((u, v))
                if k is not None:
                    c, n = roof(k), steps[k]
                    wall = shade(mix(c, street, 0.30), -0.10) if town != "day" else shade(c, -0.04)
                    for z in range(n):
                        if z == n - 1:
                            vox[u, v, z] = c
                            continue
                        window = z % 2 == 1 and (u + v) % 2 == 0
                        q = hash_(u, v, z)
                        on = q % 10 < (6 if town != "day" else 7) if (q // 10 + beat // 3) % 23 else q % 10 >= 6
                        vox[u, v, z] = (lit[q % len(lit)] if on else dim_) if window else wall
                    continue
                a, b = lane(u), lane(v)
                if a or b:
                    mark = a and not b and (u + seed % 5) % B == 1 and v % 4 < 2 or b and not a and (v + seed % 5) % B == 1 and u % 4 < 2
                    vox[u, v, 0] = line if mark else street
                    continue
                vox[u, v, 0] = shade(street, 0.10)
                if (u, v) in near:
                    vox[u, v, 0] = grass if hash_(u // 2, v // 2, 1) % 3 else shade(grass, 0.10)
                    continue
                bu, bv = (u + seed % 5) // B, (v + seed % 5) // B
                iu, iv = (u + seed % 5) % B - 3, (v + seed % 5) % B - 3       # 0 .. 5 within its block
                which = hash_(bu, bv, 3)
                if which % 4 == 0:                                            # a park with trees
                    vox[u, v, 0] = grass
                    if iu % 3 == 1 and iv % 3 == 1:
                        vox[u, v, 1] = "#7A4E2E"
                        vox[u, v, 2] = vox[u, v, 3] = shade(grass, -0.15 if town != "snow" else -0.02)
                    continue
                hu, hv = iu // 3, iv // 3                                     # four houses to a block
                h = 1 + hash_(bu * 2 + hu, bv * 2 + hv, 5) % 4
                c = houses[hash_(bu * 2 + hu, bv * 2 + hv, 7) % len(houses)]
                if iu % 3 == 2 and iv % 3 == 2 and h < 3:
                    continue
                for z in range(1, h + 1):
                    q = hash_(u, v, z + 40)
                    vox[u, v, z] = c if z == h or (u + v) % 2 else (lit[q % len(lit)] if q % 5 < 2 else c)
                vox[u, v, h] = shade(c, 0.14) if town != "snow" else "#F4F9FF"
        g = random.Random(seed)                                               # cars: they drive one stud on for every picture, and are whole in the loop
        span = 2 * reach
        total = max(1, round((8 if film.rate == "hand" else 12 if film.rate == "twos" else 24) * anim.seconds())) if film.live else 1
        paint = ["#E8322E", "#FFD21F", "#FBFAF5", "#1C8CE0", "#35B44A", "#FF8A1E"]
        for lane_ in range(-reach // B, reach // B + 1):
            for along in (0, 1):
                for side in (0, 2):
                    n_cars = 2 + g.randrange(3)
                    gap_ = total if film.live and total < span else span
                    while film.live and gap_ < 9:
                        gap_ *= 2
                    for first in range(g.randrange(gap_), span + gap_, max(gap_, 8)) if film.live else [g.randrange(span) for _ in range(n_cars)]:
                        c, way = g.choice(paint), 1 if side else -1
                        pos = -reach + (first + way * beat) % (span + gap_)
                        across = lane_ * B - seed % 5 + side
                        for e in range(3):
                            at = (pos + e, across) if along else (across, pos + e)
                            if (*at, 0) in vox and at not in cells and lane(at[0] if not along else at[1]):
                                vox[(*at, 1)] = c if e != 1 else mix(c, "#101018", 0.55)
        lay = _laid(Build(vox, random.Random(1), hz=BRICK))
        lay.quick = True
        lay.thin = p.word_set >= 25 and len(vox) > 7000
        doc.fine = film.live                                                  # (studs are round enough as they are: smoothing.py)
        still = anim._T.set(None)
        try:
            lay.draw(kit, None)
        finally:
            anim._T.reset(still)
    doc.parts = {"logo": cover, "round": [], "own": cover}
    bolts.tell(W, H, [], cover, solid=True, stand=lambda w, h, balls=False: cover(w, h))
    what = "Logo" if logo else word.title()
    when = {"night": "at Night", "neon": "in Neon Light", "day": "by Day", "sunset": "at Sunset", "snow": "in the Snow"}[town]
    title = f"{what} as Skyscrapers in a Toy Brick City {when}, Isometric 3D Letter Buildings With Windows and Streets, Playful Urban Typography"
    return doc, _say("brick_skyline", f"{what} City", title, [f"{what} City {when}", "Skyscraper Letters", "Toy Brick City Lettering"], f"{'A logo' if logo else 'The word ' + what} built as skyscrapers, high over a town of toy bricks.",
                     ["lettering", "typography", "city", "skyline", "skyscraper", "buildings", "urban", "architecture", "isometric", "street", "windows", *([] if logo else [q.lower() for q in word.split()])], [*{roof(k): 1 for k in range(min(4, many))}, houses[0], lit[0]][:6], street)


STYLES = {"brick_orbit": "Toy brick word in orbit round a planet (type a word)", "brick_isles": "Letters as floating toy brick islands (type a word)", "brick_echo": "Toy brick letters with an echo trail (type a word)",
          "brick_burst": "Toy brick letters that fly apart into bricks (type a word)", "brick_skyline": "Letters as skyscrapers in a toy brick city (type a word)"}
GENERATORS = {"brick_orbit": brick_orbit, "brick_isles": brick_isles, "brick_echo": brick_echo, "brick_burst": brick_burst, "brick_skyline": brick_skyline}
_TYPE = ("brk_type", "Letters", {**_ANY, **FACES})
_BITS = ("brk_bits", "Loose bricks", {**_ANY, "none": "None", "some": "A few", "many": "Many layers", "fall": "Many layers, falling"})
_SCENE = ("brk_scene", "Behind them", {**_ANY, **more.SCENES})
OPTIONS = (
    (("brick_orbit",), [_TYPE, ("brk_core", "In the middle", {**_ANY, **CORES}), ("brk_round", "Rings", {**_ANY, **ROUNDS}), ("brk_trim", "Edge and sides", {**_ANY, "none": "One color", "sides": "Sides of another color", "edge": "An edge of another color", "both": "Edge and sides"}), _BITS, _SCENE, _SPARK[0], FILM, _COLORS, _BACK, _TONE, _FINISH]),
    (("brick_isles",), [("brk_isle", "Land", {**_ANY, **LANDS}), ("brk_type", "Letters", {**_ANY, **{k: v for k, v in FACES.items() if k != "puffy"}}), _SCENE, FILM, _BACK, _TONE, _FINISH]),
    (("brick_echo",), [_TYPE, ("brk_trail", "The trail goes", {**_ANY, **TRAILS}), ("brk_tint", "Its colors", {**_ANY, **TINTS}), ("brk_many", "How many copies", {**_ANY, "few": "A few", "some": "Some", "many": "Many"}), ("brk_dance", "They move (video)", {**_ANY, "wave": "In a wave", "sway": "They sway", "hop": "They hop", "still": "Only the trail moves"}),
                       _BITS, _SCENE, *_SPARK, _COLORS, _BACK, _TONE, _FINISH]),
    (("brick_burst",), [("brk_burst", "What happens", {**_ANY, **BURSTS}), ("brk_type", "Letters", {**_ANY, **{k: v for k, v in FACES.items() if k != "puffy"}}), ("brk_paint", "Colored", {**_ANY, "one": "Every letter one color", "confetti": "Every brick another color", "courses": "Every layer another color", "fade": "Fades from below to above"}),
                        _BITS, _SCENE, *_SPARK, _COLORS, _BACK, _TONE, _FINISH]),
    (("brick_skyline",), [("brk_city", "The town", {**_ANY, **TOWNS}), ("brk_face", "Letters", {**_ANY, **more.FACES}), ("brk_ink", "The roofs", {**_ANY, **more.INKS}), ("brk_high", "How high", {**_ANY, "low": "Low", "medium": "Medium", "high": "High"}),
                          ("brk_volt", "Lightning", {**_ANY, **{k: v for k, v in more.VOLTS.items() if k in ("none", "storm", "strike", "arcs", "burst")}}), ("brk_burn", "Fire", {**_ANY, **{k: v for k, v in more.BURNS.items() if k in ("none", "letters", "embers", "inferno")}}), FILM, _COLORS, _FINISH]),
)
