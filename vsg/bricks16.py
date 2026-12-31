"""Patterns laid from toy bricks that fill the page, and clay animation in bricks:
brick_weave - bricks laid crosswise, in herringbone, as a woven mat; brick_pyramids - fields of stepped pyramids that rise and sink;
brick_spirals - squares of brick spirals; brick_paths - ribbons of bricks that cross over and under;
brick_fractal - a cube of cubes of cubes, zoom without end; brick_loops - noodles of bricks that writhe in the air; brick_melt - shapes that melt and drip; brick_pop - blobs that swell, burst into bricks and grow again"""
import math
import random

import numpy as np

from . import anim, iso
from .bricks import BRICK, PLATE, _ANY, _BACK, _COLORS, _TONE, _colors, _pick, _say
from .bricks10 import FILM, _SPARK, _back, _lay, _parts, _start, _thin
from .bricks11 import _awake
from .bricks13 import disc, lively, side, stud
from .bricks14 import _page, _seen
from .bricks5 import Film, _cells, _grid, _skin, _turn
from .core import Doc, Shape, luminance, mix, polygon, shade, smooth_closed

TAU = math.tau
LAYS = {"basket": "Crosswise, like a basket", "herring": "Herringbone", "mat": "Woven mat", "bond": "In rows"}
PEAKS = {"pyramid": "Pyramids", "both": "Up and down by turns", "diamond": "Diamonds", "waves": "Rings of waves", "stairs": "Endless stairs"}
SKINS = {"swirl": "Liquid swirls", "bands": "Rainbow bands", "zebra": "Zebra stripes", "spots": "Spots", "dither": "Dithered shades", "plain": "One color"}
LOOPS = {"mixed": "A mix", "knot": "Knots", "ring": "Wavy rings", "pretzel": "Figures of eight", "spring": "Springs"}
MELTS = {"mixed": "A mix", "donut": "Rings", "heart": "Hearts", "star": "Stars", "smile": "Smileys", "ball": "Balls"}
_SOME = ("brk_many", "How many", {**_ANY, "few": "A few, large", "some": "Some", "many": "Many, small"})


# ------------------------------------------------------------------ a page full of bricks
def _floor(doc, layer, at, cells, order, r=0.29):
    """cells: {(u, v): (how high, colour, which brick)}; every cell is one stud. Drawn far ones first, sides only where a neighbour is lower."""
    for u, v in order:
        got = cells.get((u, v))
        if got is None:
            continue
        z, c, no = got
        for (a, b), (p, q), (nu, nv) in (((u, v + 1), ((u, v + 1), (u + 1, v + 1)), (0, 1)), ((u + 1, v), ((u + 1, v), (u + 1, v + 1)), (1, 0))):
            other = cells.get((a, b))
            low = other[0] if other else z
            if low < z - 0.01:
                t = side(c, nu, nv)
                doc.add(layer, Shape(polygon([at(*p, z), at(*q, z), at(*q, low), at(*p, low)]), fill=t, stroke=t, width=1.0, join="round"))
                k = z - BRICK
                while k > low + 0.05:                                         # the joints between the courses
                    doc.add(layer, Shape(polygon([at(*p, k + 0.035), at(*q, k + 0.035), at(*q, k - 0.035), at(*p, k - 0.035)]), fill=shade(t, -0.14)))
                    k -= BRICK
        top = shade(c, 0.03)
        doc.add(layer, Shape(polygon([at(u, v, z), at(u + 1, v, z), at(u + 1, v + 1, z), at(u, v + 1, z)]), fill=top, stroke=top, width=1.0, join="round"))
        w = 0.035
        for (a, b), P in (((u - 1, v), ((u, v), (u + w, v), (u + w, v + 1), (u, v + 1))), ((u, v - 1), ((u, v), (u + 1, v), (u + 1, v + w), (u, v + w)))):
            other = cells.get((a, b))                                         # the joint to the brick beside it
            if other and other[2] != no and abs(other[0] - z) < 0.3:
                doc.add(layer, Shape(polygon([at(*q, z) for q in P]), fill=shade(c, -0.20)))
        for (a, b), P in (((u + 1, v), ((u + 1 - w, v), (u + 1, v), (u + 1, v + 1), (u + 1 - w, v + 1))), ((u, v + 1), ((u, v + 1 - w), (u + 1, v + 1 - w), (u + 1, v + 1), (u, v + 1)))):
            other = cells.get((a, b))                                         # the light on its near edges
            if other and other[0] < z - 0.01:
                doc.add(layer, Shape(polygon([at(*q, z) for q in P]), fill=shade(c, 0.22)))
        doc.add(layer, Shape(smooth_closed(disc(at, u + 0.42, v + 0.60, z, r, 8)), fill=shade(c, -0.10)))
        stud(doc, layer, u + 0.5, v + 0.5, z, c, at, r=r, h=0.18, glint=False)


def _board(rng, W, H, pal, sizes, sets=("candy", "classic", "retro", "neon", "pastel")):
    """What all the patterns begin with."""
    name, cols, bg = _colors(rng, pal, sets)
    film = Film(rng)
    use = lively(rng, cols, bg)
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    s = m / sizes.get(many, sizes["some"])
    order = dice.sample(use, len(use))
    if len(order) < 3:
        order += ["#FFFFFF" if luminance(bg) < 0.6 else "#2A2D3A"]
    doc = Doc(W, H, shade(order[0], -0.35))
    doc.layer("Bricks")
    _awake(doc, "Bricks", film)
    at = _page(W, H, s)
    return name, film, order, dice, doc, at, s, _seen(at, W, H, s, 5)


def brick_weave(rng, W, H, pal=None):
    lay = _pick("brk_lay", rng.choice(["basket", "herring", "mat", "mat", "bond"]))
    name, film, order, dice, doc, at, s, places = _board(rng, W, H, pal, {"few": 17.0, "some": 24.0, "many": 34.0})
    plan = dice.choice(["way", "rows", "each", "wave"])
    seed = dice.randrange(10 ** 6)
    t = film.glide(4) if film.live else dice.uniform(0, TAU)
    n = len(order)

    def brick(u, v):
        """(which brick lies there, which way it goes, its middle)"""
        if lay == "basket":
            a, b = u // 4, v // 4
            across = (a + b) % 2
            return ((a, b, (v % 4) // 2), 0, (a * 4 + 2, v // 2 * 2 + 1)) if across else ((a, b, (u % 4) // 2), 1, (u // 2 * 2 + 1, b * 4 + 2))
        if lay == "herring":                                                  # bricks of 2 by 4 whose heads meet the sides of the next
            a, b = u // 2, v // 2
            k = (a - b) % 4
            if k in (0, 1):
                x = a - k
                return (x, b, 0), 0, (x * 2 + 2, b * 2 + 1)
            y = b if k == 3 else b - 1
            return (a, y, 1), 1, (a * 2 + 1, y * 2 + 2)
        if lay == "bond":
            b = v // 2
            a = (u + 2 * (b % 2)) // 4
            return (a, b), 0, (a * 4 + 2 - 2 * (b % 2), b * 2 + 1)
        a, b = u // 2, v // 2                                                 # a mat: strips that go over and under by turns
        over = (a + b) % 2
        return ((a, b, over), over, (a * 2 + 1, b * 2 + 1))
    cells = {}
    for u, v in places:
        no, way, (x, y) = brick(u, v)
        g = random.Random(f"{seed} {no}")
        wave = 0.5 + 0.5 * math.sin(0.30 * (x + y) + 0.12 * (x - y) - t)
        if lay == "mat":
            strip = (v // 2 if way else u // 2)
            c = order[strip % (n - 1) + 1] if way else order[0] if plan != "rows" else order[(strip + 1) % n]
            z = PLATE * (3 if (math.sin(0.35 * (x + y) - t) > -0.2) == bool(way) else 2) if plan == "wave" else PLATE * (2 + round(wave * 2))
            no = (strip, way, (u if way else v) // 4)
        else:
            c = {"way": order[way] if g.random() < 0.8 else order[2 + g.randrange(max(1, n - 2))] if n > 2 else order[way], "rows": order[int((x + y) // 4) % n], "wave": order[int(wave * (n - 0.01))]}.get(plan, g.choice(order))
            z = PLATE * round(5 * wave * (0.6 + 0.4 * g.random()))
        cells[u, v] = (z, c, no)
    _floor(doc, "Bricks", at, cells, places)
    of = {"basket": "Basket Weave", "herring": "Herringbone", "mat": "Woven Mat", "bond": "Running Bond"}.get(lay, "Woven")
    title = f"Toy Brick {of} Pattern in {name} Colors, Isometric 3D Building Block Texture, Playful Geometric Background"
    return doc, _say("brick_weave", f"Toy Brick {of}", title, [f"Toy Brick {of}", f"{of} Block Pattern", "Building Block Texture"], f"Toy bricks laid as a {of.lower()} pattern.", ["pattern", "texture", "background", "geometric", "isometric", "wallpaper", "tiles", "parquet", "abstract", "weave", *of.lower().split()], order[:6], doc.background)


def brick_pyramids(rng, W, H, pal=None):
    kind = _pick("brk_peak", rng.choice(["pyramid", "both", "both", "diamond", "waves", "stairs"]))
    name, film, order, dice, doc, at, s, places = _board(rng, W, H, pal, {"few": 25.0, "some": 34.0, "many": 46.0})
    n = len(order)
    P = 10 if kind != "stairs" else 8
    plan = dice.choice(["steps", "steps", "each"])
    now = film.now if film.live else 0.0
    turns = max(1, round(anim.seconds() / 4))
    first = 0.0 if film.live else 0.10
    cells = {}
    for u, v in places:
        a, b = u // P, v // P
        x, y = u % P, v % P
        e = min(x, y, P - 1 - x, P - 1 - y)                                   # 0 at the rim of its square, 4 in the middle
        ph = math.sin(TAU * (now * turns + first + 0.11 * (a - b) + 0.07 * (a + b)))
        tone = (a * 2 + b * 3) % n
        if kind == "diamond":
            d = abs(x - (P - 1) / 2) + abs(y - (P - 1) / 2)
            e = max(0, 4 - int(d // 2)) if d < 9.5 else 0
            z = e * (0.65 + 0.45 * ph)
        elif kind == "waves":
            d = math.hypot(x - (P - 1) / 2, y - (P - 1) / 2)
            z = 2.0 + 1.9 * math.sin(d * 1.15 - TAU * (now * turns) - (a + b) * 0.8)
            e = int(d * 0.9)
        elif kind == "stairs":                                                # flights that go round every square
            k = {0: x, 1: P - 1 + y, 2: 2 * (P - 1) + (P - 1 - x), 3: 3 * (P - 1) + (P - 1 - y)}[0 if y == e and x < P - 1 - e else 1 if x == P - 1 - e and y < P - 1 - e else 2 if y == P - 1 - e and x > e else 3]
            q = (k / (4 * (P - 1)) + now * turns) % 1.0
            z = 5.0 * abs(2 * q - 1) * (1 - e * 0.18)
            e = int(q * 8) if plan == "steps" else e
        elif kind == "both":
            up = 1 if (a + b) % 2 else -1
            z = 2.2 + up * (e - 2) * (0.50 + 0.50 * ph)
        else:
            z = e * (0.60 + 0.42 * ph)
        c = order[(e + tone) % n] if plan == "steps" else order[tone] if e % 2 == 0 else mix(order[tone], "#FFFFFF", 0.28)
        cells[u, v] = (PLATE * round(max(0.0, z) * BRICK / PLATE), c, (u // 2, v // 2) if kind != "stairs" else (u, v))
    _floor(doc, "Bricks", at, cells, places)
    of = {"pyramid": "Stepped Pyramids", "both": "Pyramids and Pits", "diamond": "Diamonds", "waves": "Wave Rings", "stairs": "Endless Stairs"}.get(kind, "Pyramids")
    title = f"Pattern of {of} Built From Toy Bricks in {name} Colors, Isometric 3D Geometric Optical Illusion, Playful Building Block Background"
    return doc, _say("brick_pyramids", f"Toy Brick {of}", title, [f"Toy Brick {of}", "3D Block Pattern", "Geometric Brick Relief"], f"{of} of toy bricks side by side.", ["pattern", "geometric", "pyramid", "optical illusion", "isometric", "background", "relief", "texture", "wallpaper", "abstract", *of.lower().replace(" and", "").split()], order[:6], doc.background)


def brick_spirals(rng, W, H, pal=None):
    name, film, order, dice, doc, at, s, places = _board(rng, W, H, pal, {"few": 21.0, "some": 30.0, "many": 42.0})
    n = len(order)
    P = 12
    run, x, y, d = {}, 0, 0, 0                                                # the way into the middle of a square: a wall, and a gap beside it
    ways = ((1, 0), (0, 1), (-1, 0), (0, -1))
    taken = {(0, 0)}
    run[0, 0] = 0
    while True:
        for turn in (0, 1):
            dx, dy = ways[(d + turn) % 4]
            a, b = x + dx, y + dy
            two = (a + dx, b + dy)
            if 0 <= a < P - 1 and 0 <= b < P - 1 and (a, b) not in taken and two not in taken:
                d = (d + turn) % 4
                break
        else:
            break
        x, y = a, b
        taken.add((x, y))
        run[x, y] = len(run)
    long = max(run.values()) + 1
    now = film.now if film.live else 0.0
    plan = dice.choice(["run", "run", "fade", "each"])
    speed = max(1, round(anim.seconds() / 3))
    stripes = 3 if plan == "run" else 1
    ground = order[0]
    two = shade(ground, 0.10 if luminance(ground) < 0.6 else -0.10)
    cells = {}
    for u, v in places:
        a, b = u // P, v // P
        x, y = u % P, v % P
        if a % 2:                                                             # each the mirror image of the next
            x = P - 1 - x - 1
        if b % 2:
            y = P - 1 - y - 1
        k = run.get((x, y))
        if k is None:
            cells[u, v] = (0.0, two if (u // 2 + v // 2) % 2 else ground, (u // 2, v // 2))
            continue
        q = (k / long * stripes - now * speed + 0.13 * (a + b)) % 1.0
        c = order[1 + int(q * (n - 1)) % (n - 1)] if plan != "each" else order[1 + (a * 2 + b) % (n - 1)]
        if plan == "fade":
            c = mix(order[1], "#FFFFFF", round(abs(2 * q - 1) * 5) / 5 * 0.7)
        z = BRICK * (1.0 + 1.25 * (k / long) + 0.5 * math.sin(TAU * q))
        cells[u, v] = (PLATE * max(1, round(z / PLATE)), c, (a, b, k // 2))
    _floor(doc, "Bricks", at, cells, places)
    title = f"Square Spirals Built From Toy Bricks in {name} Colors, Isometric 3D Labyrinth Pattern, Hypnotic Building Block Background"
    return doc, _say("brick_spirals", "Toy Brick Spirals", title, ["Toy Brick Spirals", "Square Spiral Pattern", "3D Brick Labyrinth"], "Squares of brick spirals that wind up to their middle.", ["spiral", "pattern", "labyrinth", "maze", "hypnotic", "optical illusion", "geometric", "isometric", "background", "greek key", "wallpaper", "abstract"], order[:6], doc.background)


def brick_paths(rng, W, H, pal=None):
    name, film, order, dice, doc, at, s, places = _board(rng, W, H, pal, {"few": 24.0, "some": 34.0, "many": 46.0})
    n = len(order)
    seed = dice.randrange(10 ** 6)
    P = 6                                                                     # tiles of 6 by 6; ribbons 2 wide enter in the middle of each side
    ground = order[0]
    two = shade(ground, 0.09 if luminance(ground) < 0.6 else -0.09)
    now = film.now if film.live else 0.0
    speed = max(1, round(anim.seconds() / 2))
    plan = dice.choice(["two", "two", "each"])

    def kind(a, b):
        return random.Random(f"{seed} {a} {b}").choice(["bend", "bend", "bend2", "bend2", "cross", "cross2"])
    cells = {}
    for u, v in places:
        a, b = u // P, v // P
        x, y = u % P, v % P
        k = kind(a, b)
        mx, my = x in (2, 3), y in (2, 3)
        part, z = None, 0.0
        if k in ("cross", "cross2"):                                          # one goes over the other
            over = (my if k == "cross" else mx)
            if over:
                w = x if k == "cross" else y
                z = PLATE * (3 if w in (0, 5) else 4 if w in (1, 4) else 5)
                part = ("u" if k == "cross" else "v")
            elif mx or my:
                z, part = PLATE * 2, "v" if k == "cross" else "u"
        else:
            if k == "bend":                                                   # joins left to top, right to bottom
                on1, on2 = (mx and y < 2 or my and x < 2 or mx and my and x + y <= 5), (mx and y > 3 or my and x > 3 or mx and my and x + y > 5)
            else:
                on1, on2 = (mx and y < 2 or my and x > 3 or mx and my and x >= y), (mx and y > 3 or my and x < 2 or mx and my and x < y)
            if on1 or on2:
                z, part = PLATE * 2, "u" if on1 else "v"
        if part is None:
            cells[u, v] = (0.0, two if (u // 2 + v // 2) % 2 else ground, (u // 2, v // 2))
            continue
        i = 1 + (0 if part == "u" else 1) if plan == "two" else 1 + (a + 2 * b + (part == "u")) % (n - 1)
        c = order[min(n - 1, i)] if n > 2 else order[1]
        if part == "v" and n <= 2:
            c = mix(order[1], "#FFFFFF", 0.4)
        lit = math.sin(TAU * ((u + v) / 12 - now * speed)) > 0.80             # light bricks that run along
        c = mix(c, "#FFFFFF", 0.45) if lit else c
        cells[u, v] = (PLATE * round(z / PLATE), c, (a, b, part, x // 2, y // 2))
    _floor(doc, "Bricks", at, cells, places)
    title = f"Interlaced Paths Built From Toy Bricks in {name} Colors, Isometric 3D Truchet Pattern With Bridges, Playful Building Block Background"
    return doc, _say("brick_paths", "Toy Brick Paths", title, ["Toy Brick Paths", "Interlaced Block Pattern", "3D Truchet Tiles"], "Ribbons of toy bricks that wind over and under one another.", ["pattern", "paths", "interlaced", "truchet", "network", "roads", "circuit", "geometric", "isometric", "background", "connection", "wallpaper"], order[:6], doc.background)


# ------------------------------------------------------------------ clay animation
def _afloat(rng, W, H, pal, scenes):
    """(name, colours, ground, film, page, places of things [(x, y, r)], dice)"""
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("candy", "neon", "classic", "pastel", "retro"))
    use = lively(rng, cols, bg)
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    _back(doc, rng, film, bg, use, W, H, scenes)
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    base, spots = {"few": 0.33, "many": 0.17}.get(many, 0.235) * m, []
    for q, n in ((1.0, 5), (0.62, 8), (0.36, 14)):
        room = len(spots) + int({1.0: 99, 0.62: 7, 0.36: 6}[q] * (W * H / m ** 2) * (0.235 * m / base) ** 1.4)
        for _ in range(int(n * 90 * W * H / m ** 2)):
            if len(spots) >= room:                                            # (every one of them takes its time in a video)
                break
            r = base * q * dice.uniform(0.92, 1.08)
            x, y = dice.uniform(0.02, 0.98) * W, dice.uniform(0.02, 0.98) * H
            if q == 1.0 and not (r * 1.05 < x < W - r * 1.05 and r * 1.05 < y < H - r * 1.05):
                continue
            if all(math.hypot(x - a, y - b) > (r + c) * 1.06 for a, b, c in spots):
                spots.append((x, y, r))
    return name, dice.sample(use, len(use)), bg, film, doc, spots, dice, m, base


def _loose(things, film, dice, use, spots, W, H, m, many=26):
    for i in range(int(many * W * H / m ** 2)):
        ph, x, y, r = dice.random(), dice.random() * W, dice.random() * H, m * dice.uniform(0.009, 0.017)
        if any(math.hypot(x - a, y - b) < c * 0.98 + r for a, b, c in spots):
            continue
        things.append((-1, 8000 + i, "Behind", x, y + m * 0.012 * math.sin(film.glide(4, 1, ph)), r, (dice.choice(use), dice.choice([(1, 1), (1, 2), (2, 2), (2, 4)]), dice.choice([BRICK, PLATE]), False)))


def _ramp(use, i, skin, bg):
    c, d = use[i % len(use)], use[(i + 1) % len(use)]
    if skin == "plain":
        return [c]
    if skin == "dither":
        return [shade(c, -0.30), shade(c, -0.12), c, mix(c, "#FFFFFF", 0.45)]
    if skin in ("zebra", "spots"):
        return [c, mix(c, d, 0.5), "#FFFFFF" if luminance(c) < 0.6 else d]
    return [use[(i + k) % len(use)] for k in range(min(4, len(use)))]


def _cut(film, size, n, tall):
    P = _grid(n, tall)
    return P, P.shape[2] * PLATE / 2


def brick_loops(rng, W, H, pal=None):
    kind = _pick("brk_loop", rng.choice(["mixed", "mixed", "knot", "ring", "pretzel", "spring"]))
    skin = _pick("brk_skin", rng.choice(["bands", "swirl", "zebra", "dither", "plain"]))
    name, use, bg, film, doc, spots, dice, m, base = _afloat(rng, W, H, pal, ["plain", "rays", "swirl", "rings", "dots", "nebula", "bubbles", "studs"])
    names = ["knot", "ring", "pretzel", "spring"]

    def thing(what, R, i, ph):
        def make():
            n = int(math.ceil(R)) * 2 + 4
            P, up = _cut(film, R, n, 2 * R + 4)
            t = film.round(4, 1, ph)
            K = np.linspace(0, TAU, 90, endpoint=False)
            wob = 0.10 * np.sin(3 * K + t) + 0.05 * np.sin(5 * K - 2 * t)
            if what == "knot":
                r = 0.52 + 0.24 * np.cos(3 * K) + wob * 0.5
                C = np.stack([r * np.cos(2 * K), 0.30 * np.sin(3 * K), r * np.sin(2 * K)], -1)
                thick = 0.155
            elif what == "pretzel":
                C = np.stack([0.78 * np.sin(K) + 0.3 * wob, 0.24 * np.cos(K), 0.62 * np.sin(2 * K) * (1 + 0.2 * math.sin(t)) + wob * 0.6], -1)
                thick = 0.185
            elif what == "spring":
                L = np.linspace(-1, 1, 110)
                q = 0.80 + 0.12 * math.sin(t)
                C = np.stack([0.52 * np.cos(L * TAU * 1.6 + t), 0.52 * np.sin(L * TAU * 1.6 + t), L * q], -1)
                K = np.linspace(0, TAU, 110, endpoint=False)
                thick = 0.150
            else:
                r = 0.68 + 0.13 * np.sin(5 * K + t)
                C = np.stack([r * np.cos(K), 0.14 * np.sin(3 * K - t), r * np.sin(K)], -1)
                thick = 0.215
            C = C @ _turn(0.35 * math.sin(t), 0.18 * math.sin(film.round(5, 1, ph + 0.3)), 0.0).T * R + [0, 0, up]
            F = P.reshape(-1, 3)
            keep = np.linalg.norm(F - [0, 0, up], axis=1) < R * 1.18
            F_ = F[keep]
            F_, C = F_.astype(np.float32), C.astype(np.float32)
            D = (F_ ** 2).sum(-1)[:, None] + (C ** 2).sum(-1)[None] - 2 * F_ @ C.T
            j = D.argmin(1)
            d = np.full(len(F), 99.0)
            d[keep] = np.sqrt(np.maximum(0, D[np.arange(len(j)), j]))
            along = np.zeros(len(F))
            along[keep] = K[j] / TAU
            on = (d < thick * R * (1 + 0.08 * np.sin(8 * TAU * along + 2 * t))).reshape(P.shape[:-1])
            ramp = _ramp(use, i, skin, bg)
            run = along.reshape(P.shape[:-1]) * (6 if len(ramp) > 3 else 9) - film.t * (2 if film.live else 0) + ph
            tone = _skin(skin, P - [0, 0, up], R, len(ramp), ph * 6) if skin in ("swirl", "dither", "spots") else (np.floor(run * len(ramp)) % len(ramp)).astype(int)
            return _cells(on, tone, ramp), (n / 2, n / 2, up)
        return make
    things = []
    for i, (x, y, r) in enumerate(spots):
        ph = dice.random()
        X, Y = x + m * 0.008 * math.sin(film.glide(6, 1, ph)), y + 0.08 * r * math.sin(film.glide(4, 1, ph * 3))
        big = 13.0 if r > base * 0.8 else 9.0 if r > base * 0.5 else 7.0
        what = kind if kind in names else names[(i + dice.randrange(2)) % 4]
        things.append((r, 1 + i, "Letters", X, Y, r / big / 1.02, _thin(film, thing(what, big, i, ph)) if r < base * 0.8 else thing(what, big, i, ph)))
    _loose(things, film, dice, use, spots, W, H, m)
    _lay(doc, film, things)
    _parts(doc, film, W, H, [(x, y, r, i) for i, (x, y, r) in enumerate(spots) if r > base * 0.5])
    of = {"knot": "Knots", "ring": "Wavy Rings", "pretzel": "Twisted Loops", "spring": "Springs"}.get(kind, "Loops and Knots")
    title = f"Floating {of} Built From Toy Bricks in {name} Colors, Squiggly 3D Noodle Shapes in Claymation Style, Playful Abstract Background"
    return doc, _say("brick_loops", f"Floating Brick {of}", title, [f"Floating Brick {of}", "Squiggly Block Noodles", "Brick Claymation Shapes"], f"{of} of toy bricks that writhe in the air like clay.", ["abstract", "loops", "knots", "squiggle", "noodles", "claymation", "floating", "groovy", "3d shapes", "background", "psychedelic", "pop art"], use[:6], bg)


def brick_melt(rng, W, H, pal=None):
    kind = _pick("brk_melt", rng.choice(["mixed", "mixed", "donut", "heart", "star", "smile"]))
    skin = _pick("brk_skin", rng.choice(["plain", "plain", "plain", "dither", "bands"]))
    name, use, bg, film, doc, spots, dice, m, base = _afloat(rng, W, H, pal, ["plain", "rays", "swirl", "rings", "dots", "nebula", "clouds"])
    names = ["donut", "heart", "star", "smile", "ball"]

    def thing(what, R, i, ph):
        def make():
            n = int(math.ceil(R)) * 2 + 4
            P, up = _cut(film, R, n, 3.3 * R)
            mid = up + 0.55 * R
            x, y, z = P[..., 0] / R, P[..., 1] / R, (P[..., 2] - mid) / R
            t = film.round(4, 1, ph)
            x = x * (1 + 0.05 * math.sin(t)) + 0.04 * np.sin(3 * z + t)
            z = z * (1 - 0.05 * math.sin(t))
            thick = np.abs(y) < 0.24
            if what == "donut":
                on = np.hypot(np.hypot(x, z) - 0.62, y) < 0.32
                low = lambda u: np.sqrt(np.clip(0.94 ** 2 - u * u, 0, None))
            elif what == "heart":
                h = z * 1.06 + 0.08
                on = (x * x * 1.1 + (h - 0.62 * np.sqrt(np.abs(x))) ** 2 < 0.84) & thick
                low = lambda u: 0.95 - 0.98 * np.abs(u)
            elif what == "star":
                a = np.arctan2(x, z)
                f = np.abs(((a / TAU * 5 + 0.5) % 1) - 0.5) * 2
                on = (np.hypot(x, z) < 0.98 * 0.52 / (0.52 + 0.48 * f)) & thick
                low = lambda u: 0.35 + 0.55 * np.clip(1 - np.abs(np.abs(u) - 0.55) * 3, 0, 1)
            else:
                on = (np.hypot(x, z) < 0.88) & (np.abs(y) < 0.30 if what == "smile" else np.sqrt(x * x + y * y + z * z) < 0.88)
                low = lambda u: np.sqrt(np.clip(0.88 ** 2 - u * u, 0, None))
            g = random.Random(int(ph * 10 ** 6))
            goo = z > 0.30 + 0.10 * np.sin(4.2 * x + ph * 9) + 0.05 * np.sin(9 * x + 2 * ph) - 0.10 * y      # it is poured over the shape from above
            for k in range(7):                                                # and runs down it, longer and longer, and lets go
                u0 = -0.78 + 0.26 * k + g.uniform(-0.05, 0.05)
                q = ((film.t if film.live else 0.0) * max(1, round(anim.seconds() / 4)) + g.random()) % 1.0
                far = (0.35 + 1.25 * g.random()) * (math.sin(math.pi * min(1.0, q / 0.8)) if film.live else 0.45 + 0.55 * g.random())
                w = 0.105 * (1 + 0.35 * g.random())
                foot = 0.32 - far
                goo |= (np.abs(x - u0) < w * (0.80 + 0.35 * np.exp(-((z - foot) / 0.12) ** 2))) & (z > foot) & (z < 0.5)
                edge = -float(low(np.array(min(0.9, abs(u0)))))
                if foot < edge and abs(u0) < 0.8:                             # past the lower rim it hangs free
                    d = np.hypot(x - u0, y - 0.10)
                    on |= (d < w * 0.95) & (z > foot) & (z < edge + 0.25)
                    ball = np.sqrt((x - u0) ** 2 + (y - 0.10) ** 2 + (z - foot) ** 2) < w * 1.45
                    on |= ball
                    goo |= ball | (d < w * 0.95) & (z > foot) & (z < edge)
                if film.live and q > 0.80:                                    # a drop that falls
                    ball = np.sqrt((x - u0) ** 2 + (y - 0.10) ** 2 + (z - min(foot, edge) + 0.2 + (q - 0.8) * 4) ** 2) < w * 1.25
                    on |= ball
                    goo |= ball
            ramp = _ramp(use, i, skin, bg)
            c = _skin(skin, np.stack([x, y, z + (0.5 * math.sin(t) if film.live else 0)], -1), 1.0, len(ramp), ph * 6 + (film.t if film.live else 0))
            under = use[(i + 2) % len(use)] if skin in ("plain", "dither") else "#FFFFFF" if luminance(bg) < 0.75 else mix(use[(i + 2) % len(use)], "#FFFFFF", 0.35)
            under = under if under != ramp[0] else mix(under, "#FFFFFF", 0.55)
            ramp = [*ramp, under]
            c = np.where(goo, c, len(ramp) - 1)
            if what == "smile":                                               # its face is printed on
                dark = "#24262D"
                ramp = [*ramp, dark]
                face = (y > 0.20) & ((np.hypot((x - 0.27) * 1.25, z - 0.20) < 0.17) | (np.hypot((x + 0.27) * 1.25, z - 0.20) < 0.17) | (np.abs(np.hypot(x, z + 0.02) - 0.50) < 0.075) & (z < -0.16))
                c = np.where(face, len(ramp) - 1, c)
            return _cells(on, c, ramp), (n / 2, n / 2, mid)
        return make
    things = []
    for i, (x, y, r) in enumerate(spots):
        ph = dice.random()
        X, Y = x + m * 0.006 * math.sin(film.glide(6, 1, ph)), y - 0.12 * r + 0.06 * r * math.sin(film.glide(4, 1, ph * 3))
        big = 12.0 if r > base * 0.8 else 9.0 if r > base * 0.5 else 6.5
        what = kind if kind in names else names[(i + dice.randrange(2)) % 5]
        things.append((r, 1 + i, "Letters", X, Y, r / big / 1.12, _thin(film, thing(what, big, i, ph)) if r < base * 0.8 else thing(what, big, i, ph)))
    _loose(things, film, dice, use, spots, W, H, m, 18)
    _lay(doc, film, things)
    _parts(doc, film, W, H, [(x, y, r, i) for i, (x, y, r) in enumerate(spots) if r > base * 0.5])
    of = {"donut": "Rings", "heart": "Hearts", "star": "Stars", "smile": "Smileys", "ball": "Balls"}.get(kind, "Shapes")
    title = f"Melting {of} Built From Toy Bricks in {name} Colors, Dripping 3D Shapes in Claymation Style, Trippy Pop Art Background"
    return doc, _say("brick_melt", f"Melting Brick {of}", title, [f"Melting Brick {of}", "Dripping Block Shapes", "Brick Claymation Drips"], f"{of} of toy bricks that melt and drip like clay.", ["melting", "dripping", "drip", "claymation", "floating", "trippy", "psychedelic", "pop art", "abstract", "background", "groovy", of.lower()], use[:6], bg)


def brick_pop(rng, W, H, pal=None):
    skin = _pick("brk_skin", rng.choice(["swirl", "swirl", "bands", "zebra", "spots", "dither"]))
    name, use, bg, film, doc, spots, dice, m, base = _afloat(rng, W, H, pal, ["plain", "rays", "swirl", "rings", "dots", "nebula", "bubbles"])
    turns = max(1, round(anim.seconds() / 4))
    things = []
    ease = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, q)))
    k = 2000
    for i, (x, y, r) in enumerate(spots):
        ph, no = dice.random(), dice.randrange(10 ** 6)
        big = 11.0 if r > base * 0.8 else 8.0 if r > base * 0.5 else 5.5
        q = (film.t * turns + ph) % 1.0 if film.live else (0.30 if i % 3 else 0.86 if i else 0.4)
        whole = q < 0.76
        size = ease(q / 0.20) * (1 + 0.10 * math.sin(q * 38) * max(0, 1 - q / 0.34)) if q < 0.60 else 1 + 0.16 * ease((q - 0.60) / 0.16)
        ramp = _ramp(use, i, skin, bg)

        def make(big=big, size=size, q=q, ramp=ramp, ph=ph, no=no):
            n = int(math.ceil(big * 1.25)) * 2 + 2
            P, up = _cut(film, big, n, 2.6 * big)
            Q = (P - [0, 0, up]) @ _turn(TAU * q * 0.5, 0.2 * math.sin(TAU * q), 0.0) / big / max(0.12, size)
            g = random.Random(no)
            f = np.zeros(P.shape[:-1])
            shaky = 1.0 + (1.2 if q > 0.60 else 0.0)
            for _ in range(5):
                a, b, rr = g.uniform(0, TAU), g.uniform(-0.8, 0.8), g.uniform(0.42, 0.58)
                w = TAU * q + g.uniform(0, TAU)
                c = np.array([0.42 * math.cos(a) * math.cos(b), 0.42 * math.sin(a) * math.cos(b), 0.42 * math.sin(b)]) * (1 + 0.16 * shaky * math.sin(2 * w))
                f += rr * rr / (((Q - c) ** 2).sum(-1) + 0.03)
            return _cells(f > 1.55, _skin(skin, Q, 1.0, len(ramp), ph * 6), ramp), (n / 2, n / 2, up)
        X, Y = x + m * 0.006 * math.sin(film.glide(6, 1, ph)), y + 0.05 * r * math.sin(film.glide(4, 1, ph * 3))
        if whole:
            things.append((r, 1 + i, "Letters", X, Y, r / big / 1.05, _thin(film, make) if r < base * 0.8 else make))
            continue
        e = (q - 0.76) / 0.24                                                 # it has burst: bricks fly off and get fewer
        out = 1 - (1 - e) ** 2.4
        g = random.Random(no + 1)
        for j in range(int(34 if r > base * 0.8 else 22 if r > base * 0.5 else 12)):
            k += 1
            a, far = TAU * (j * 0.618), 0.35 + 0.65 * g.random()
            d = r * far * (0.45 + 0.95 * out)
            z = r * 0.085 * g.uniform(0.7, 1.4) * min(1.0, 1.7 * (1 - e)) + 1e-3
            things.append((r + 0.1, k + i * 100, "Letters", X + d * math.cos(a), Y + d * math.sin(a) * 0.92 + 0.35 * r * e * e, z, (g.choice(ramp + [use[(i + 1) % len(use)]]), g.choice([(1, 1), (1, 2), (2, 2), (2, 3)]), g.choice([BRICK, PLATE]), False)))
    _loose(things, film, dice, use, spots, W, H, m, 16)
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    title = f"Bursting Blobs Built From Toy Bricks in {name} Colors, Floating 3D Claymation Bubbles That Pop Into Pieces, Playful Abstract Background"
    return doc, _say("brick_pop", "Bursting Brick Blobs", title, ["Bursting Brick Blobs", "Popping Block Bubbles", "Brick Claymation Blobs"], "Blobs of toy bricks that swell, burst into single bricks and grow again.", ["blobs", "bubbles", "burst", "explosion", "claymation", "floating", "abstract", "liquid", "pop art", "background", "energy", "3d shapes"], use[:6], bg)


# ------------------------------------------------------------------ a fractal that never ends
#             of the 27 parts of a cube those are missing that have so many middle thirds
_HOLES = {"sponge": (2, 3), "jewel": (2,), "lattice": (1,), "dust": (1, 2, 3)}
RULES = {"sponge": "A sponge of holes", "jewel": "Holes with a cube inside", "lattice": "A lattice", "dust": "Cubes within cubes"}
ZOOMS = {"in": "Into it, for ever", "out": "Out of it, for ever"}


def brick_fractal(rng, W, H, pal=None):
    """We look at the near corner of a cube without end. A third of it is like the whole: three times as near, it looks the same, so that the way in never ends.
    On the way every brick falls into 27 smaller ones (without those that are missing), each at a moment of its own."""
    rule = _pick("brk_rule", rng.choice(["sponge", "sponge", "sponge", "jewel", "lattice", "dust"]))
    rule = rule if rule in _HOLES else "sponge"
    zoom = _pick("brk_zoom", rng.choice(["in", "in", "in", "out"]))
    name, cols, bg = _colors(rng, pal, ("candy", "neon", "classic", "retro", "ocean"))
    film = Film(rng)
    use = lively(rng, cols, bg)
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    order = dice.sample(use, len(use))
    order = order if len(order) > 2 else [*order, "#FFFFFF", "#FFC21E"]
    plan = dice.choice(["place", "place", "sides", "ring"])
    deep = mix(dice.choice(order), "#0B0A1E", 0.80)
    doc = Doc(W, H, deep)
    doc.layer("Bricks")
    _awake(doc, "Bricks", film)
    loops = max(1, round(anim.seconds() / 4))
    q = (film.now * loops) % 1.0 if film.live else dice.uniform(0.25, 0.75)
    q = 1.0 - q if zoom == "out" and film.live else q
    s = m / {"few": 13.0, "many": 27.0}.get(many, 19.0) * 3 ** (q % 1.0)      # how large a whole brick is now: from 1 to 3 times
    f = s / 3                                                                 # and the parts of one that has fallen apart
    ox, oy = W / 2, H * dice.uniform(0.46, 0.54)
    C = iso.C30
    miss = np.zeros(4, bool)
    miss[list(_HOLES[rule])] = True
    seed = dice.randrange(1, 10 ** 6)

    def split(a, b, c):                                                       # has this brick fallen apart yet?
        h = (a * 73856093 ^ b * 19349663 ^ c * 83492791 ^ seed * 2654435) % 997 / 997
        return (q % 1.0) > 0.06 + 0.88 * h

    def there(P):
        """Is there a brick at these places? (counted in small parts from the corner, inwards)"""
        d = P % 3
        big = P // 3
        ok = ~(miss[(d == 1).sum(-1)] & split(big[..., 0], big[..., 1], big[..., 2]))
        for _ in range(7):
            d = big % 3
            ok &= ~miss[(d == 1).sum(-1)]
            big = big // 3
        return ok
    # the page as small triangles, and what each of them shows: straight into the cube until something is hit
    I = int(W / 2 / C / f) + 2
    i, j = np.meshgrid(np.arange(-I, I + 1), np.arange(-int(1.5 * max(H, W) / f) - 3, int(1.5 * max(H, W) / f) + 4), indexing="ij")
    i, j = i.ravel(), j.ravel()
    i, j, k = np.r_[i, i], np.r_[j, j], np.r_[np.zeros(len(i), int), np.ones(len(i), int)]
    u, v = i + np.where(k == 0, 2 / 3, 1 / 3), j + np.where(k == 0, 1 / 3, 2 / 3)
    x, y = ox + u * C * f, oy + (v - u / 2) * f
    on = (x > -f) & (x < W + f) & (y > -f) & (y < H + f)
    i, j, k, u, v = (t[on] for t in (i, j, k, u, v))
    P = np.stack([np.zeros(len(u)), u, v], -1)
    P -= P.min(-1, keepdims=True)
    face = P.argmin(-1)
    cell = np.floor(P + 1e-9).astype(int)
    far = np.zeros(len(u))
    left = np.arange(len(u))
    hit = np.zeros(len(u), bool)
    for _ in range(170):
        yes = there(cell[left])
        hit[left[yes]] = True
        left = left[~yes]
        if not len(left):
            break
        t = cell[left] + 1 - P[left]
        a = t.argmin(-1)
        far[left] = t.min(-1)
        cell[left, a] += 1
        face[left] = a
    # triangles that belong together: whole faces of whole bricks, else faces of small parts, else single ones
    whole, small = {}, {}
    for n in np.flatnonzero(hit):
        c = tuple(int(e) for e in cell[n])
        big = (c[0] // 3, c[1] // 3, c[2] // 3)
        fa = int(face[n])
        if not bool(split(*big)) and c[fa] % 3 == 0:
            whole.setdefault((big, fa), []).append(int(n))
        else:
            small.setdefault((c, fa), []).append(int(n))
    todo = []
    for (big, fa), L in whole.items():
        if len(L) == 18:
            todo.append((sum(big) * 3, big, fa, 3, L[0], None))
        else:
            for n in L:
                small.setdefault((tuple(int(e) for e in cell[n]), fa), []).append(n)
    for (c, fa), L in small.items():
        if len(L) == 2:
            todo.append((sum(c), c, fa, 1, L[0], None))
        else:
            todo.append((sum(c), c, fa, 1, L[0], L[0]))
    at = lambda a, b, c: (ox + (b - a) * C * f, oy + (c - (a + b) / 2) * f)
    n = len(order)
    look = {0: (1, 0), 1: (0, 1)}
    for _d, c, fa, size, no, lone in sorted(todo, key=lambda t: -t[0]):
        big = c if size == 3 else tuple(e // 3 for e in c)
        apart = size == 1 and bool(split(*big))
        own = c if apart or size == 3 else big                                # the brick it belongs to
        d = [e % 3 for e in own]
        if plan == "place":
            col = order[(d[0] + 2 * d[1] + 3 * d[2] + (d.count(1) > 0)) % n]
        elif plan == "sides":
            col = order[fa % n] if d.count(1) == 0 else order[(fa + 1) % n] if d.count(1) == 1 else order[(fa + 2) % n]
        else:
            col = order[d.count(1) % n] if (d[0] + d[1] + d[2]) % 2 else mix(order[d.count(1) % n], "#FFFFFF", 0.25)
        dim = 1 - 1 / (1 + float(far[no]) * f / m * 2.6)                      # the deeper, the darker
        col = mix(col, deep, min(0.88, dim * 1.15))
        tone = shade(col, 0.05) if fa == 2 else side(col, *look[fa])
        if lone is not None:
            a, b = int(i[lone]), int(j[lone])
            T = [(a, b), (a + 1, b), (a + 1, b + 1)] if k[lone] == 0 else [(a, b), (a, b + 1), (a + 1, b + 1)]
            pts = [at(0, p, r) for p, r in T]
        else:
            g, h, l = (e * size for e in c)
            z = size
            pts = [at(*p) for p in {0: ((g, h, l), (g, h + z, l), (g, h + z, l + z), (g, h, l + z)), 1: ((g, h, l), (g + z, h, l), (g + z, h, l + z), (g, h, l + z)), 2: ((g, h, l), (g + z, h, l), (g + z, h + z, l), (g, h + z, l))}[fa]]
        whole_one = size == 3 or apart
        doc.add("Bricks", Shape(polygon(pts), fill=tone, stroke=shade(tone, -0.13) if whole_one and lone is None else tone, width=max(1.0, 0.012 * size * f if whole_one else 1.0), join="round"))
        if fa == 2 and lone is None and size * f > m * 0.012 and whole_one:
            g, h, l = (e * size for e in c)
            here = lambda a, b, z, l=l: (ox + (a - b) * C * f, oy + (l - z + (a + b) / 2) * f)
            for a, b in (((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)) if size == 3 or size * f > m * 0.035 else ((0.5, 0.5),)):
                r = (0.15 if size == 3 or size * f > m * 0.035 else 0.29) * size
                stud(doc, "Bricks", -(g + (1 - a) * size), -(h + (1 - b) * size), 0.0, col, here, r=r, h=0.55 * r, glint=size * f > m * 0.03)
    of = {"sponge": "Sponge", "jewel": "Jewel Box", "lattice": "Lattice", "dust": "Cubes"}[rule]
    title = f"Infinite Fractal {of} Built From Toy Bricks in {name} Colors, Mind-Bending Isometric 3D Zoom, Hypnotic Mathematical Block Art"
    return doc, _say("brick_fractal", f"Toy Brick Fractal {of}", title, [f"Toy Brick Fractal {of}", "Infinite Block Zoom", "Isometric Fractal Cubes"], "A cube of toy bricks in which every brick is made of smaller ones, without end.", ["fractal", "infinite", "zoom", "menger sponge", "cube", "mathematics", "hypnotic", "optical illusion", "psychedelic", "isometric", "geometric", "trippy", "recursion"], order[:6], doc.background)


STYLES = {"brick_weave": "Toy bricks laid as a woven pattern", "brick_pyramids": "A pattern of toy brick pyramids", "brick_spirals": "A pattern of toy brick spirals", "brick_paths": "Paths of toy bricks, over and under",
          "brick_fractal": "A toy brick fractal, zoom without end",
          "brick_loops": "Floating toy brick loops and knots (clay animation)", "brick_melt": "Toy brick shapes that melt (clay animation)", "brick_pop": "Toy brick blobs that burst (clay animation)"}
GENERATORS = {"brick_weave": brick_weave, "brick_pyramids": brick_pyramids, "brick_spirals": brick_spirals, "brick_paths": brick_paths, "brick_fractal": brick_fractal, "brick_loops": brick_loops, "brick_melt": brick_melt, "brick_pop": brick_pop}
_BEHIND = ("brk_scene", "Background", {**_ANY, "plain": "Plain", "studs": "A studded plate", "rays": "Rays", "swirl": "Swirl", "rings": "Rings", "dots": "Dots", "nebula": "Space", "bubbles": "Bubbles", "clouds": "Clouds"})
_LOOK = ("brk_skin", "Colored", {**_ANY, **SKINS})
OPTIONS = (
    (("brick_weave",), [("brk_lay", "Laid", {**_ANY, **LAYS}), _SOME, FILM, _COLORS]),
    (("brick_pyramids",), [("brk_peak", "Shapes", {**_ANY, **PEAKS}), _SOME, FILM, _COLORS]),
    (("brick_spirals", "brick_paths"), [_SOME, FILM, _COLORS]),
    (("brick_fractal",), [("brk_rule", "The fractal", {**_ANY, **RULES}), ("brk_zoom", "The way (video)", {**_ANY, **ZOOMS}), _SOME, FILM, _COLORS]),
    (("brick_loops",), [("brk_loop", "Shapes", {**_ANY, **LOOPS}), _LOOK, _SOME, _BEHIND, *_SPARK, FILM, _COLORS, _BACK, _TONE]),
    (("brick_melt",), [("brk_melt", "Shapes", {**_ANY, **MELTS}), _LOOK, _SOME, _BEHIND, *_SPARK, FILM, _COLORS, _BACK, _TONE]),
    (("brick_pop",), [_LOOK, _SOME, _BEHIND, FILM, _COLORS, _BACK, _TONE]),
)
