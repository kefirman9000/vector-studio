"""Toy brick scenes that move as if somebody pushed them on by hand:
brick_snakes - brick snakes that wind through one another on a studded board; brick_maze - marbles that roll through a maze;
brick_traffic - streets with cars; brick_falls - an island in the air with a waterfall; brick_fireworks - fireworks of bricks round a word;
brick_bouquet - flowers in a vase; brick_food - food that floats"""
import math
import random

import numpy as np

from . import anim, iso, params
from .bricks import PLATE, _ANY, _BACK, _COLORS, _TONE, _colors, _pick, _say
from .bricks10 import FACES, FILM, _SPARK, _back, _lay, _parts, _start, _thin, _word
from .bricks11 import _awake, _titled
from .bricks13 import clean, disc, lively, prism, pure, rim, shadow_of, stud, width
from .bricks5 import Film, _cells, _grid
from .bricks7 import FINE, _far, _letter
from .core import Doc, Shape, luminance, mix, polygon, shade, smooth_closed

TAU = math.tau
DAYS = {"day": "Summer", "autumn": "Autumn", "snow": "Snow", "candy": "Candy colors", "night": "Night"}
FOODS = {"mixed": "All sorts", "sweet": "Sweets", "fruit": "Fruit", "fast": "Snacks"}
STEMS = {"mixed": "A mix", "daisy": "Daisies", "rose": "Roses", "sun": "Sunflowers", "tulip": "Tulips"}
MARBLES = {"cars": "Little brick cars", "bricks": "Loose bricks", "glass": "Glass marbles", "chrome": "Steel balls", "eyes": "Eyeballs"}
PARTY = ["HAPPY NEW YEAR", "CHEERS", "PARTY", "HOORAY", "BOOM", "WOW", "CONGRATS", "YAY", "CELEBRATE"]


def _page(W, H, s):
    return lambda u, v, z: (W / 2 + iso.P(u, v, z)[0] * s, H / 2 + iso.P(u, v, z)[1] * s)


def _seen(at, W, H, s, room=3):
    """The places of a board that are on the page: (u, v), whole numbers, far ones first."""
    K = int((W / iso.C30 + 2 * H) / s / 2) + room + 2
    e = room * s
    L = [(u, v) for u in range(-K, K) for v in range(-K, K) for x, y in (at(u + 0.5, v + 0.5, 0),) if -e < x < W + e and -e < y < H + e]
    return sorted(L, key=lambda q: (q[0] + q[1], q[0]))


def _round(cells, dice):
    """A way round a group of double cells {(a, b)} that comes by every single cell once and ends where it began: along a tree through the group, always
    with the tree on the same side."""
    cells = sorted(cells)
    seen, links, L = {cells[0]}, set(), [cells[0]]
    while L:
        a, b = L.pop(dice.randrange(len(L)) if dice.random() < 0.4 else -1)
        near = [q for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)) if q in cells and q not in seen]
        if near:
            q = dice.choice(near)
            seen.add(q)
            links |= {((a, b), q), (q, (a, b))}
            L += [(a, b), q]
    joined = lambda p, q: (p, q) in links

    def on(x, y):                                                             # from a single cell to the next one, against the clock round the tree
        a, b, i, j = x // 2, y // 2, x % 2, y % 2
        if (i, j) == (0, 0):
            return (x, y - 1) if joined((a, b), (a, b - 1)) else (x + 1, y)
        if (i, j) == (1, 0):
            return (x + 1, y) if joined((a, b), (a + 1, b)) else (x, y + 1)
        if (i, j) == (1, 1):
            return (x, y + 1) if joined((a, b), (a, b + 1)) else (x - 1, y)
        return (x - 1, y) if joined((a, b), (a - 1, b)) else (x, y - 1)
    at = first = (2 * cells[0][0], 2 * cells[0][1])
    way = []
    while True:
        way.append(at)
        at = on(*at)
        if at == first or len(way) > 4 * len(cells) + 4:
            return way, links


# ------------------------------------------------------------------ snakes
def brick_snakes(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("candy", "classic", "neon", "pastel"))
    film = Film(rng)
    use = lively(rng, cols, bg)
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    doc = Doc(W, H, bg)
    for q in ("Board", "Snakes"):
        doc.layer(q)
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    s = m / {"few": 16.0, "many": 30.0}.get(many, 22.0)
    at = _page(W, H, s)
    places = _seen(at, W, H, s, 5)
    free = {(u // 2, v // 2) for u, v in places}
    groups = []
    for q in sorted(free, key=lambda q: (q[0] + q[1], q[0])):                 # the board in pieces, one for each snake
        if q not in free:
            continue
        want, G = dice.choice([4, 5, 6, 7, 8]), [q]
        free.discard(q)
        while len(G) < want:
            near = [p for a, b in G for p in ((a + 1, b), (a, b + 1), (a - 1, b), (a, b - 1)) if p in free]
            if not near:
                break
            p = dice.choice(near)
            G.append(p)
            free.discard(p)
        groups.append(G)
    dark = shadow_of(bg, 0.17)
    now = film.now if film.live else 0.0
    laps = max(1, round(anim.seconds() / 5))
    body, wall = {}, 0.09
    order = dice.sample(use, len(use))
    whose, hue = {q: no for no, G in enumerate(groups) for q in G}, {}
    for no, G in enumerate(groups):
        way, _links = _round(set(G), dice)
        n = len(way)
        long = max(2, round(n * dice.uniform(0.50, 0.78))) if n > 4 else 2
        start = dice.randrange(n)
        near = {hue.get(whose.get(p)) for a, b in G for p in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1))}
        c = hue[no] = dice.choice([c for c in order if c not in near] or order)
        two = dice.choice([c, mix(c, "#FFFFFF", 0.55), order[(no + 1) % len(order)], "#FFFFFF"])
        plan = dice.choice(["plain", "rings", "rings", "two", "back"])
        head = start + int(now * laps * n + 1e-6)
        for k in range(long):
            q = way[(head - k) % n]
            ahead = way[(head - k + 1) % n] if k else None
            behind = way[(head - k - 1) % n] if k < long - 1 else None
            tone = c if k == 0 or plan == "plain" else two if (plan == "rings" and k % 3 == 2 or plan == "two" and k % 2 or plan == "back" and k > long * 0.6) else c
            body[q] = (tone, ahead, behind, k == 0, k == long - 1, way[(head + 1) % n], c)
        if n - long > 3:                                                      # and what it is after
            q = way[(start + n - (n - long) // 2) % n]
            if q not in body:
                body[q] = ("food", None, None, False, False, None, order[(no + 2) % len(order)])
    for u, v in places:                                                       # the board: only what is never covered is worth a stud
        doc.add("Board", Shape(smooth_closed(disc(at, u + 0.42, v + 0.60, 0, 0.30, 8)), fill=mix(bg, dark, 0.5)))
        doc.add("Board", Shape(smooth_closed(disc(at, u + 0.5, v + 0.5, 0.12, 0.29, 10)), fill=mix(bg, "#FFFFFF", 0.22) if luminance(bg) < 0.85 else "#FFFFFF"))
    _awake(doc, "Snakes", film)
    high = 0.85
    for (u, v), (c, *_r) in body.items():
        if c != "food":
            doc.add("Snakes", Shape(polygon([at(*p, 0) for p in ((u - 0.32, v + 0.30), (u + 0.8, v + 0.30), (u + 0.8, v + 1.36), (u - 0.32, v + 1.36))]), fill=dark))
    for (u, v), (c, ahead, behind, head, tail, to, own) in sorted(body.items(), key=lambda q: (q[0][0] + q[0][1], q[0][0])):
        if c == "food":
            prism(doc, "Snakes", [(u + 0.5 + 0.34 * math.cos(TAU * i / 14), v + 0.5 + 0.34 * math.sin(TAU * i / 14)) for i in range(14)], 0, 0.5, own, at)
            stud(doc, "Snakes", u + 0.5, v + 0.5, 0.5, own, at, r=0.22, h=0.16)
            continue
        slim = 0.20 if tail else wall
        x0, y0, x1, y1 = u + slim, v + slim, u + 1 - slim, v + 1 - slim
        for q in (ahead, behind):                                             # it joins what is before and after it
            if q:
                x0, x1 = (u if q[0] < u else x0), (u + 1 if q[0] > u else x1)
                y0, y1 = (v if q[1] < v else y0), (v + 1 if q[1] > v else y1)
        h = high + (0.22 if head else -0.2 if tail else 0.0)
        prism(doc, "Snakes", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0, h, c, at)
        if not head:
            stud(doc, "Snakes", u + 0.5, v + 0.5, h, c, at, r=0.27, h=0.17)
            continue
        dx, dy = to[0] - u, to[1] - v
        for e in sorted((-1, 1), key=lambda e: e * (dx - dy)):
            x, y = u + 0.5 + dx * 0.10 - dy * 0.23 * e, v + 0.5 + dy * 0.10 + dx * 0.23 * e
            if pure():                                                        # dark studs for eyes
                stud(doc, "Snakes", x, y, h, "#1E2028", at, r=0.15, h=0.12)
                continue
            prism(doc, "Snakes", [(x + 0.19 * math.cos(TAU * i / 14), y + 0.19 * math.sin(TAU * i / 14)) for i in range(14)], h, 0.14, "#FFFFFF", at, top="#FFFFFF")
            doc.add("Snakes", Shape(smooth_closed(disc(at, x + dx * 0.06, y + dy * 0.06, h + 0.145, 0.10, 8)), fill="#1E2028"))
    title = f"Colorful Toy Brick Snakes Winding on a Studded Board in {name} Colors, Isometric 3D Maze Pattern, Playful Retro Game Background"
    return doc, _say("brick_snakes", "Toy Brick Snakes", title, ["Toy Brick Snakes", "Winding Block Snakes", "Isometric Snake Pattern"], "Snakes of toy bricks that wind through one another on a studded board.", ["snake", "pattern", "maze", "labyrinth", "isometric", "game", "retro game", "arcade", "abstract", "background", "winding", "puzzle"], use[:6], bg)


# ------------------------------------------------------------------ a maze
def _marble(doc, layer, x, y, r, c, look, bg):
    ring = lambda q, dx=0.0, dy=0.0, n=16: Shape(smooth_closed([(x + dx * r + q * r * math.cos(TAU * i / n), y + dy * r + q * r * math.sin(TAU * i / n)) for i in range(n)]), fill="#000000")

    def put(sh, col):
        sh.fill = col
        doc.add(layer, sh)
    if look == "eyes":
        put(ring(1.0), "#C9CED9")
        put(ring(0.93, -0.05, -0.06), "#F7F8FB")
        put(ring(0.52, 0.10, 0.06), c)
        put(ring(0.27, 0.12, 0.08), "#1E2028")
        put(ring(0.13, -0.04, -0.12, 8), "#FFFFFF")
        return
    c = "#A9B2C2" if look == "chrome" else c
    put(ring(1.0), shade(c, -0.32))
    put(ring(0.90, -0.05, -0.07), shade(c, -0.10))
    put(ring(0.72, -0.12, -0.15), c if look != "chrome" else "#C6CDDA")
    put(ring(0.45, 0.22, 0.30, 12), shade(c, 0.12))
    put(ring(0.24, -0.36, -0.42, 10), "#FFFFFF")


def brick_maze(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("candy", "classic", "pastel", "neon"))
    film = Film(rng)
    use = lively(rng, cols, bg)
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    old = rng.choice(["glass", "glass", "chrome", "eyes"])
    look = _pick("brk_marble", old if not pure() else "bricks" if old == "chrome" else "cars")
    doc = Doc(W, H, bg)
    for q in ("Board", "Maze"):
        doc.layer(q)
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    s = m / {"few": 13.0, "many": 26.0}.get(many, 18.0)
    at = _page(W, H, s)
    places = _seen(at, W, H, s, 5)
    rooms = {(u // 2, v // 2) for u, v in places}
    way, links = _round(rooms, dice)
    rooms = {(x // 2, y // 2) for x, y in way}
    dark = shadow_of(bg, 0.18)
    hue = dice.sample(use, len(use))
    plan = dice.choice(["fade", "each", "one"])
    e, high = 0.24, 1.15
    W_ = []                                                                   # the walls: (u0, v0, u1, v1)
    for a, b in rooms:
        for (c, d), box in (((a + 1, b), (2 * a + 2 - e, 2 * b, 2 * a + 2 + e, 2 * b + 2)), ((a, b + 1), (2 * a, 2 * b + 2 - e, 2 * a + 2, 2 * b + 2 + e))):
            if ((a, b), (c, d)) not in links:
                W_.append(box)
    for u, v in places:
        doc.add("Board", Shape(smooth_closed(disc(at, u + 0.5, v + 0.5, 0.0, 0.26, 10)), fill=mix(bg, "#FFFFFF", 0.35) if luminance(bg) < 0.85 else mix(bg, "#000000", 0.05)))
    for x0, y0, x1, y1 in W_:
        doc.add("Board", Shape(polygon([at(*p, 0) for p in ((x0 - 0.5, y0 + 0.5), (x1 - 0.1, y0 + 0.1), (x1, y1), (x1 - 0.5, y1 + 0.75), (x0 - 0.5, y1 + 0.75))]), fill=dark))
    _awake(doc, "Maze", film)
    n = len(way)
    now = film.now if film.live else 0.0
    gap = 7.0
    k = max(2, 2 * round(n / gap / 2))
    step = max(1, round(anim.seconds() * 3.2 / gap / 2)) * 2                  # so many places of a ball in a loop
    things = []
    for x0, y0, x1, y1 in W_:
        c = {"fade": mix(hue[0], hue[1 % len(hue)], round(max(0, min(1, 0.5 + (x0 - y0) * s * iso.C30 / W)) * 8) / 8), "one": hue[0]}.get(plan, hue[int(x0 // 6 + 3 * (y0 // 6)) % len(hue)])
        things.append(((x0 + x1 + y0 + y1) / 2, "wall", (x0, y0, x1, y1, c)))
    for i in range(k):
        q = (i * n / k + now * step * n / k) % n
        a, b = way[int(q)], way[(int(q) + 1) % n]
        f = q % 1
        u, v = a[0] + (b[0] - a[0]) * f + 0.5, a[1] + (b[1] - a[1]) * f + 0.5
        things.append((u + v, "ball", (u, v, hue[(i % 2) + (1 if len(hue) > 2 else 0)] if look != "chrome" else "#A9B2C2", b[0] - a[0], b[1] - a[1])))
    for _d, what, q in sorted(things, key=lambda t: t[0]):
        if what == "ball":
            u, v, c, dx, dy = q
            r = 0.40
            if look in ("cars", "bricks"):
                c = c if _far(c, bg) > 90 else use[0]
                doc.add("Maze", Shape(polygon([at(*p_, 0) for p_ in ((u - 0.55, v - 0.10), (u + 0.25, v - 0.10), (u + 0.25, v + 0.62), (u - 0.55, v + 0.62))]), fill=dark))
                rect = lambda a0, a1, w: [(u + dx * a_ - dy * b_, v + dy * a_ + dx * b_) for a_, b_ in ((a0, -w), (a1, -w), (a1, w), (a0, w))]
                if look == "bricks":
                    prism(doc, "Maze", rect(-0.40, 0.40, 0.40), 0, 0.55, c, at)
                    for a_, b_ in ((-0.2, -0.2), (0.2, -0.2), (-0.2, 0.2), (0.2, 0.2)):
                        stud(doc, "Maze", u + a_, v + b_, 0.55, c, at, r=0.13, h=0.10, glint=False)
                    continue
                prism(doc, "Maze", rect(-0.40, 0.40, 0.29), 0, 0.12, "#24262D", at)
                prism(doc, "Maze", rect(-0.47, 0.47, 0.31), 0.12, 0.24, c, at)
                prism(doc, "Maze", rect(-0.30, 0.16, 0.27), 0.36, 0.20, "#CDE9F7", at, top=c)
                prism(doc, "Maze", rect(-0.32, 0.12, 0.29), 0.56, 0.08, c, at)
                stud(doc, "Maze", u - dx * 0.10, v - dy * 0.10, 0.64, c, at, r=0.13, h=0.09, glint=False)
                stud(doc, "Maze", u + dx * 0.33, v + dy * 0.33, 0.36, "#FFE27A", at, r=0.09, h=0.06, glint=False)
                continue
            doc.add("Maze", Shape(smooth_closed(disc(at, u - 0.16, v + 0.26, 0, r * 0.95, 12)), fill=dark))
            x, y = at(u, v, r * 1.22)
            _marble(doc, "Maze", x, y, r * 1.22 * s, c if _far(c, bg) > 90 else use[0], look, bg)
            continue
        x0, y0, x1, y1, c = q
        prism(doc, "Maze", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0, high, c, at)
        for t in (0.5, 1.5):
            u, v = ((x0 + x1) / 2, y0 + t) if y1 - y0 > 1 else (x0 + t, (y0 + y1) / 2)
            stud(doc, "Maze", u, v, high, c, at, r=0.18, h=0.14, glint=False)
    of = {"cars": "Little Cars", "bricks": "Sliding Bricks", "chrome": "Steel Balls", "eyes": "Rolling Eyeballs"}.get(look, "Glass Marbles")
    title = f"Toy Brick Maze With {of} in {name} Colors, Isometric 3D Labyrinth Pattern, Playful Puzzle Game Background"
    return doc, _say("brick_maze", f"Brick Maze With {of}", title, [f"Brick Maze With {of}", "Isometric Labyrinth", "Marble Maze Game"], f"{of} that find their way through a maze of toy bricks.", ["maze", "labyrinth", *(["cars", "traffic"] if look == "cars" else ["marbles", "balls"] if look not in ("cars", "bricks") else []), "puzzle", "game", "isometric", "strategy", "challenge", "path", "solution", "background"], use[:6], bg)


# ------------------------------------------------------------------ streets
#         grass, its second tone, street, line, pavement, page, crowns of the trees, walls of the houses
_TOWN = {"day": ("#63B946", "#58AC3D", "#5B6270", "#FFFFFF", "#D5D9E0", "#BFE6F7", ["#2F8F3C", "#3FA84A"], ["#E8413C", "#FFC21E", "#2F8FE0", "#FFFFFF", "#F08A2E", "#8A5BD6", "#28B79A"]),
         "autumn": ("#B5A23A", "#A89433", "#5E5A5E", "#FFF3D6", "#DDD3C2", "#FFE2C2", ["#E0682A", "#D8412F", "#F2A82E"], ["#B8432F", "#F2C46A", "#5E8C8A", "#FFF3DC", "#D9772E", "#8A5A6A"]),
         "snow": ("#F3F7FC", "#E3ECF6", "#76808F", "#FFFFFF", "#C9D3E0", "#CFE3F5", ["#4F8A6A", "#5C9A78"], ["#D8423C", "#3F7FC4", "#F2C24A", "#FFFFFF", "#5AA88A", "#8E6BC0"]),
         "candy": ("#FFB3D9", "#FF9FCE", "#7B5EA7", "#FFFFFF", "#FFE8F4", "#D8F3FF", ["#57D9C4", "#7BE0A8"], ["#FF5D9E", "#FFD23F", "#3EC1F3", "#FFFFFF", "#9B6BFF", "#FF914D"]),
         "night": ("#1F4A45", "#1B423E", "#232A45", "#F6D66A", "#3E476B", "#0D1230", ["#1F6A55", "#28785E"], ["#7A2F5A", "#2F4C9A", "#51318F", "#1F6F86", "#8A3F45", "#33407A"])}


def _car(kind, c, way, glow):
    """A little car, 4 studs by 8, along u or v (way: 0, 1; 2, 3 the other way round)"""
    vox = {}
    glass = "#BFE4F5" if not glow else "#8FB4E8"

    def box(x0, x1, y0, y1, z0, z1, q):
        for x in range(x0, x1):
            for y in range(y0, y1):
                for z in range(z0, z1):
                    vox[x, y, z] = q
    long = 11 if kind == "bus" else 8
    for x in (1, long - 3):                                                   # wheels
        for y in (0, 3):
            box(x, x + 2, y, y + 1, 0, 3, "#24262D")
    box(0, long, 0, 4, 1, 5 if kind != "bus" else 6, c)
    for x in (1, long - 3):
        for y in (0, 3):
            box(x, x + 2, y, y + 1, 1, 3, "#24262D")
    if kind == "bus":
        box(0, long, 0, 4, 6, 9, glass)
        for x in (0, 3, 6, 9):
            for y in (0, 3):
                box(x, x + 1, y, y + 1, 6, 9, c)
        box(0, long, 0, 4, 9, 11, mix(c, "#FFFFFF", 0.35))
    elif kind == "truck":
        box(5, 8, 0, 4, 5, 9, c)
        box(7, 8, 0, 4, 6, 8, glass)
        box(6, 7, 0, 1, 6, 8, glass)
        box(6, 7, 3, 4, 6, 8, glass)
        box(0, 5, 0, 4, 5, 10, "#FFFFFF")
        box(0, 5, 0, 4, 7, 8, c)
    else:
        box(1, 6, 0, 4, 5, 7, glass)
        box(1, 2, 0, 4, 5, 7, c)
        box(1, 6, 0, 4, 7, 8, c if kind != "taxi" else "#24262D")
        if kind == "taxi":
            box(3, 4, 1, 3, 8, 9, "#FFFFFF")
    for y in (0, 3):                                                          # lamps
        vox[long - 1, y, 3] = "#FFF3A8"
        vox[0, y, 3] = "#E8322E"
    turn = {0: lambda x, y: (x, y), 1: lambda x, y: (3 - y, x), 2: lambda x, y: (long - 1 - x, 3 - y), 3: lambda x, y: (y, long - 1 - x)}[way]
    vox = {(*turn(x, y), z): q for (x, y, z), q in vox.items()}
    return vox, ((long / 2, 2, 0) if way % 2 == 0 else (2, long / 2, 0))


def _house(vox, g, x0, y0, nx, ny, floors, c, lit, roof):
    """Walls, windows, a roof: at (x0, y0), seen from its two near sides."""
    top = 2 + floors * 6
    pane = lambda x, y, z: (("#FFD86B" if g.random() < 0.62 else "#2A3358") if lit else "#A9D8EE")
    for z in range(2, top):
        k = (z - 2) % 6
        panes = {}
        for x in range(nx):
            for y in range(ny):
                if x not in (0, nx - 1) and y not in (0, ny - 1):
                    continue
                q = c
                if 2 <= k <= 4 and z > 2:
                    i = x if y == ny - 1 else y if x == nx - 1 else None
                    n = nx if y == ny - 1 else ny
                    if i is not None and 0 < i < n - 1 and i % 3 != 0:
                        key = (y == ny - 1, i // 3, z // 6)
                        panes.setdefault(key, pane(x, y, z))
                        q = panes[key]
                if k == 5:
                    q = mix(c, "#FFFFFF", 0.55) if not lit else mix(c, "#FFFFFF", 0.15)
                vox[x0 + x, y0 + y, z] = q
    if roof == "point":
        for k in range(min(nx, ny) // 2 + 1):
            for x in range(-1 + k, nx + 1 - k):
                for y in range(-1 + k, ny + 1 - k):
                    for z in (0, 1):
                        vox[x0 + x, y0 + y, top + 2 * k + z] = "#C8463A" if not lit else "#5A2A48"
    else:
        for x in range(nx):
            for y in range(ny):
                vox[x0 + x, y0 + y, top] = mix(c, "#FFFFFF", 0.7) if not lit else mix(c, "#FFFFFF", 0.2)
        for x, y in ((2, 2), (3, 2), (2, 3), (3, 3)):
            for z in (1, 2, 3):
                vox[x0 + x, y0 + y, top + z] = "#8F98A8" if not lit else "#4A547A"
    for z in range(2, 7):                                                     # the door
        for i in (nx // 2 - 1, nx // 2):
            vox[x0 + i, y0 + ny - 1, z] = "#7A4A2A" if not lit else "#FFE9A0"


def _grow_tree(vox, g, x, y, crowns, pine, base=2):
    c = g.choice(crowns)
    for z in range(3):
        vox[x, y, base + z] = "#7A4F2E"
    if pine:
        for z in range(9):
            r = 2.3 * (1 - (z % 9) / 9.5)
            for a in range(-2, 3):
                for b in range(-2, 3):
                    if a * a + b * b <= r * r + 0.2:
                        vox[x + a, y + b, base + 3 + z] = c if z % 3 else shade(c, 0.12)
        return
    for z in range(7):
        r = 2.5 * math.sqrt(max(0.05, 1 - ((z - 3) / 3.9) ** 2))
        for a in range(-2, 3):
            for b in range(-2, 3):
                if a * a + b * b <= r * r:
                    vox[x + a, y + b, base + 3 + z] = c


def brick_traffic(rng, W, H, pal=None):
    p = params.get()
    name, cols, _bg, use, film, doc = _start(rng, W, H, pal, ("classic", "candy", "retro", "pastel"))
    day = _pick("brk_day", rng.choice(["day", "day", "autumn", "snow", "candy", "night"]))
    day = day if day in _TOWN else "day"
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    grass, two, street, line, pave, page, crowns, walls = _TOWN[day]
    if p.custom_palette or p.picks or p.brk_colors != "auto":
        walls = lively(rng, cols, grass)
    paint = [c for c in lively(rng, cols, street) if _far(c, street) > 150] or ["#E8413C", "#FFC21E", "#2F8FE0"]
    lit = day == "night"
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    s = m / {"few": 40.0, "many": 78.0}.get(many, 56.0)
    doc.background = street
    at = _page(W, H, s)
    block, road = 18, 14
    P = block + road
    K = int((W / iso.C30 + 2 * H) / s / 2 / P) + 3
    seed = dice.randrange(10 ** 6)
    things = []

    def plot(i, j):
        def make():
            g = random.Random(seed + i * 7919 + j * 104729)
            vox = {}
            for x in range(block):
                for y in range(block):
                    e = min(x, y, block - 1 - x, block - 1 - y)
                    vox[x, y, 0] = pave
                    vox[x, y, 1] = pave if e < 2 else grass if (x // 4 + y // 4) % 2 else two
            what = g.choice(["house", "tower", "two", "park", "tower", "two"])
            c = g.choice(walls)
            if what == "house":
                _house(vox, g, 4, 3, 9, 9, 2, c, lit, "point")
                _grow_tree(vox, g, 14, 14, crowns, day == "snow")
                _grow_tree(vox, g, 5, 15, crowns, day == "snow")
            elif what == "tower":
                _house(vox, g, 4, 4, 10, 10, g.choice([3, 4, 5]), c, lit, "flat")
            elif what == "two":
                _house(vox, g, 3, 3, 6, 9, g.choice([2, 3]), c, lit, "flat")
                _house(vox, g, 10, 5, 6, 7, g.choice([1, 2]), g.choice([q for q in walls if q != c] or walls), lit, "point")
                _grow_tree(vox, g, 6, 15, crowns, day == "snow")
            else:
                for x in range(6, 12):                                        # a pond, trees round it
                    for y in range(6, 12):
                        if min(x - 6, 11 - x) + min(y - 6, 11 - y) > 0:
                            vox[x, y, 1] = "#4FB3E8" if not lit else "#2A5C9A"
                for x, y in ((4, 4), (13, 4), (4, 13), (13, 13), (9, 14)):
                    _grow_tree(vox, g, x, y, crowns, day == "snow" or g.random() < 0.3)
            for _ in range(5):                                                # flowers
                x, y = g.randrange(2, block - 2), g.randrange(2, block - 2)
                if (x, y, 2) not in vox:
                    vox[x, y, 2] = g.choice(["#FFFFFF", "#FFD21F", "#FF6FA8"])
            return vox, (0, 0, 0)
        return make
    for i in range(-K, K):
        for j in range(-K, K):
            u, v = i * P + road / 2, j * P + road / 2
            X, Y = at(u, v, 0)
            if -block * iso.C30 * s < X < W + block * iso.C30 * s and -block * s < Y < H + 24 * s:
                things.append(((i + j) * 10.0 - i * 0.01, 5000 + (i + K) * 100 + j + K, "Letters", X, Y, s, _thin(film, plot(i, j)) if many != "few" else plot(i, j)))
                for a, b, k in ((u + block / 2, v - road / 2, 0), (u - road / 2, v + block / 2, 1)):      # the lines on the street before it
                    def dashes(d, name_, X, Y, size, k=k):
                        for t in range(-1, 2):
                            q = [(t * 6 - 1.6, -0.22), (t * 6 + 1.6, -0.22), (t * 6 + 1.6, 0.22), (t * 6 - 1.6, 0.22)]
                            d.add(name_, Shape(polygon([(X + iso.P(*(q_ if k == 0 else q_[::-1]), 0)[0] * size, Y + iso.P(*(q_ if k == 0 else q_[::-1]), 0)[1] * size) for q_ in q]), fill=line))
                    things.append((-10 ** 6, 9000 + ((i + K) * 100 + j + K) * 2 + k, "Behind", *at(a, b, 0), s, lambda dashes=dashes: (None, dashes)))
    laps = 2 * max(1, round(anim.seconds() / 6))                              # cars look the same two crossings further on
    move = (film.now if film.live else 0.0) * laps
    kinds = ["car", "taxi", "bus", "car", "truck", "car"]
    size = s * 0.92
    n = 0
    for along in (0, 1):
        for r in range(-K, K):                                                # a street
            for lane in (0, 1):
                way = 1 if lane == 0 else -1
                for k in range(-K, K):
                    n += 1
                    g = random.Random(seed + along * 31 + r * 1009 + lane * 7 + (k % 2) * 13)
                    if g.random() < 0.36:
                        continue
                    q = (k + way * move + (0.5 if along else 0.0) + 2 * K) % (2 * K) - K      # those across come when the others are past
                    a, b = q * P, r * P + (3.3 if (lane == 0) == (along == 0) else -3.3)
                    u, v = (a, b) if along == 0 else (b, a)
                    X, Y = at(u, v, 0)
                    if not (-9 * s < X < W + 9 * s and -9 * s < Y < H + 12 * s):
                        continue
                    kind, c = g.choice(kinds), g.choice(paint)
                    c = "#FFC21E" if kind == "taxi" and not lit else c
                    i, j = (math.floor(q), r) if along == 0 else (r, math.floor(q))
                    look = along + (0 if way > 0 else 2)
                    if along == 0:
                        deep = (i + j) * 10.0 - (i + 0.5) * 0.01 + (0.001 if v > r * P else 0.0)
                    else:
                        deep = (i + j) * 10.0 - (i + 0.5) * 0.01 + (0.001 if u > r * P else 0.0)
                    things.append((deep, 20000 + n, "Letters", X, Y, size, _thin(film, lambda kind=kind, c=c, look=look: _car(kind, c, look, lit))))
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [])
    of = {"day": "Summer", "autumn": "Autumn", "snow": "Winter", "candy": "Pastel Candy", "night": "Night"}[day]
    title = f"Toy Brick City Streets With Cars in {of} Colors, Isometric 3D Town With Houses, Trees and Traffic, Playful Urban Background"
    return doc, _say("brick_traffic", f"{of} Toy City Traffic", title, [f"{of} Toy City Traffic", "Isometric Brick Town", "Toy Cars on City Streets"], "Streets of a toy brick town with houses, trees and cars.", ["city", "traffic", "cars", "streets", "town", "urban", "transport", "isometric", "map", "bus", "houses", "neighborhood", of.lower()], [*walls[:4], grass, street], page)


# ------------------------------------------------------------------ an island with a waterfall
def brick_falls(rng, W, H, pal=None):
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("classic", "ocean", "candy", "pastel"))
    day = _pick("brk_day", rng.choice(["day", "day", "autumn", "snow", "candy", "night"]))
    day = day if day in _TOWN else "day"
    grass, two, _street, _line, _pave, page, crowns, walls = _TOWN[day]
    if not p.custom_palette and not p.picks and p.brk_tone == "auto":
        bg = doc.background = page
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.7), mix(bg, "#FFFFFF", 0.45), mix(bg, "#FFFFFF", 0.3)], W, H, ["clouds", "clouds", "rays"] if day != "night" else ["nebula", "clouds"])
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    n, deep = 34, 44                                                          # studs across; plates from its lowest rock to the first grass
    seed = dice.randrange(10 ** 6)
    f = [dice.uniform(0, TAU) for _ in range(6)]
    c0 = (n - 1) / 2
    edge = lambda x, y: math.hypot(x - c0, y - c0) / (n / 2 * (0.92 + 0.07 * math.sin(3 * math.atan2(y - c0, x - c0) + f[0]) + 0.05 * math.sin(5 * math.atan2(y - c0, x - c0) + f[1])))
    mid = lambda y: c0 - 1 + 4.2 * math.sin(y * 0.17 + f[2]) + 1.4 * math.sin(y * 0.40 + f[3])      # where the river runs
    rock = {"snow": "#8E9AAC", "candy": "#A57BD0", "night": "#3A4470", "autumn": "#8A7466"}.get(day, "#93887C")
    soil = {"snow": "#A9B4C4", "candy": "#C79AE6", "night": "#2C3560", "autumn": "#9A6A48"}.get(day, "#9A6B45")
    water = {"night": ["#2E63C8", "#3F7BE0", "#7FB0FF", "#E6F2FF"], "candy": ["#35C4E8", "#57D6F2", "#9BECFB", "#FFFFFF"]}.get(day, ["#2F9BE0", "#46B0EE", "#86D2F8", "#FFFFFF"])
    steps = lambda y: 26 if y < n * 0.30 else 16 if y < n * 0.55 else 8 if y < n * 0.78 else 0      # plates above the lowest meadow: it goes down towards us

    def make():
        g = random.Random(seed)
        vox, height, river = {}, {}, {}
        for x in range(n):
            for y in range(n):
                q = edge(x, y)
                if q >= 1:
                    continue
                side = abs(x - mid(y))
                h = steps(y + 2.2 * math.sin(x * 0.33 + f[4]) * (0 if side < 4 else 1))
                if side < 2.4:
                    river[x, y] = h
                    h -= 1
                elif side > 4.5 and y < n * 0.62:
                    h += 2 * round(1.5 + 1.5 * math.sin(x * 0.5 + f[5]) * math.sin(y * 0.4))
                height[x, y] = deep + h
        feet = {(x, y): 2 * int(deep / 2 * min(1.0, edge(x, y) ** 2.4 * 0.95 + 0.08 * abs(math.sin(x // 2 * 1.3 + y // 2 * 0.9 + f[0])))) for x, y in height}
        for (x, y), h in height.items():
            foot = feet[x, y]
            near = [(x + 1, y), (x, y + 1)]
            low = min(height.get(q, -1) for q in near)
            hid = max(feet.get(q, 10 ** 6) for q in near)                     # between these two nobody sees it
            for z in range(foot, h + 1):
                if hid < z < low - 1:
                    continue
                far = h - z
                wet = (x, y) in river
                vox[x, y, z] = (rock if wet else (grass if (x // 3 + y // 3) % 2 else two)) if far < 1 or far < 2 and not wet else soil if far < 6 and (x * 3 + z) % 11 else shade(rock, -0.09 * ((z // 4 + x // 3 + y // 3) % 3))
        t = int(film.t * 8 * max(1, round(anim.seconds() / 1.0))) if film.live else 0      # the water goes on one cell with every picture
        run = {}
        far = 0
        for y in range(n):                                                    # how far the water has come, along the river and down its falls
            row = [h for (x, y_), h in river.items() if y_ == y]
            if not row:
                continue
            last = [h for (x, y_), h in river.items() if y_ == y - 1]
            far += 1 + ((last[0] - row[0]) // 2 if last else 0)
            run[y] = far

        def tone(x, k):
            q = (k + (x * 5) % 7 - t) % 8
            return water[2] if q == 0 else water[1] if q < 4 else water[0]
        ends = {}
        for (x, y), h in river.items():
            z = deep + h
            vox[x, y, z] = tone(x, run[y])
            nxt = river.get((x, y + 1))
            if nxt is not None and nxt < h:                                   # a fall
                for d in range(deep + nxt, z + 1):
                    vox[x, y + 1, d] = tone(x, run[y] + (z - d) // 2)
                for a in (y + 2, y + 3):
                    if (x, a) in river and (x * 7 + a * 3 + t) % 3:
                        vox[x, a, deep + nxt + 1] = water[3]
            elif nxt is None and (x, y + 1) not in height:
                ends[x] = (y, z)
        for x, (y, z) in ends.items():                                        # over the edge of the island, thinner and thinner
            for d in range(z, max(1, z - 40 + (x * 13) % 9), -1):
                k = (z - d) // 2
                if z - d > 26 and (x + d + t) % 3 == 0:
                    continue
                vox[x, y + 1, d] = tone(x, run[y] + k) if z - d < 34 else water[3]
        spots = []
        for _ in range(260):                                                  # trees, a house, flowers
            x, y = g.randrange(3, n - 3), g.randrange(3, n - 3)
            if (x, y) not in height or edge(x, y) > 0.83 or abs(x - mid(y)) < 5.5:
                continue
            if len({height.get((x + a, y + b)) for a in (-1, 0, 1) for b in (-1, 0, 1)}) > 1 or any(math.hypot(x - a, y - b) < 4.6 for a, b in spots) or len(spots) > 13:
                continue
            spots.append((x, y))
            _grow_tree(vox, g, x, y, crowns, day == "snow" or g.random() < 0.45, height[x, y] + 1)
        for _ in range(60):
            x, y = g.randrange(n), g.randrange(n)
            if (x, y) in height and (x, y) not in river and (x, y, height[x, y] + 1) not in vox:
                vox[x, y, height[x, y] + 1] = g.choice(["#FFFFFF", "#FFD21F", "#FF6FA8", "#E8413C"] if day != "snow" else ["#FFFFFF", "#C9D8EA"])
        return vox, (n / 2, n / 2, (deep + 14) * PLATE)
    s = min(W * 0.84 / (2 * n * iso.C30 * 0.92), H * 0.90 / (2 * n * iso.S30 * 0.92 + 30 * PLATE + deep * PLATE * 0.7))
    things = [(1, 1, "Letters", W / 2, H / 2 + 0.5 * s * math.sin(film.glide(5)), s, make)]
    for i in range(int(12 * W * H / m ** 2)):                                 # small islands of rock about it
        ph, x, y, q = dice.random(), dice.random() * W, dice.random() * H, dice.uniform(0.5, 1.0)
        if math.hypot((x - W / 2) / (n * iso.C30 * s * 1.08), (y - H / 2) / (H * 0.46)) < 1:
            continue

        def bit(k=i):
            g = random.Random(seed + k)
            R = g.choice([2.6, 3.4, 4.2])
            a = int(R) + 1
            vox = {}
            for u in range(-a, a + 1):
                for v in range(-a, a + 1):
                    r = math.hypot(u, v) / R
                    if r < 1:
                        for z in range(int(10 * r ** 1.6), 12):
                            vox[u + a, v + a, z] = (grass if (u + v) % 2 else two) if z > 10 else soil if z > 8 else shade(rock, -0.08 * (z % 2))
            if R > 3:
                _grow_tree(vox, g, a, a, crowns, day == "snow", 12)
            return vox, (a + 0.5, a + 0.5, 3.0)
        things.append((-2, 100 + i, "Behind", x, y + m * 0.010 * math.sin(film.glide(4, 1, ph)), s * q, bit))
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    of = {"day": "Summer", "autumn": "Autumn", "snow": "Winter", "candy": "Candy Land", "night": "Night"}[day]
    title = f"Floating {of} Island With Waterfall Built From Toy Bricks, Isometric 3D Fantasy Landscape With Trees and River, Playful Nature Scene"
    return doc, _say("brick_falls", f"{of} Waterfall Island", title, [f"{of} Waterfall Island", "Floating Brick Island", "Toy Brick Landscape"], "An island of toy bricks in the air, with a river that falls over its edge.", ["island", "waterfall", "landscape", "nature", "river", "trees", "fantasy", "floating", "isometric", "environment", "adventure", of.lower()], [grass, soil, rock, water[0], *crowns[:2]], bg)


# ------------------------------------------------------------------ fireworks
def brick_fireworks(rng, W, H, pal=None):
    p = params.get()
    lines, word, logo = _word(rng, 24, 8)
    if not logo and not "".join(params.typed()).strip():
        word = rng.choice(PARTY)
        lines = [list(w) for w in (word.split() if len(word) > 8 else [word])]
    word_ = (lines, word, logo)
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("neon", "candy", "classic"))
    if not p.custom_palette and not p.picks and p.brk_tone == "auto" and p.brk_back != "light":
        bg = doc.background = rng.choice(["#10143A", "#1A0F3C", "#0B1B3A", "#160A2C"])
    use = lively(rng, cols, bg)
    use = [c for c in use if _far(c, bg) > 230] or ["#FF4B6E", "#FFD23F", "#3EC1F3", "#7BE05A"]
    kind = _pick("brk_type", rng.choice(["round", "round", "chunky", "block"]))
    kind = kind if kind in FACES else "round"
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.2), mix(bg, use[0], 0.3)], W, H, ["nebula", "nebula", "plain"])
    m, seed = min(W, H), rng.randrange(10 ** 6)
    dice = random.Random(seed)
    tall = 28 if logo else 18
    wide = lambda q: tall * 0.40 if q == " " else (width(q, kind, tall, seed) + 4.2) * iso.C30
    long = max(sum(wide(q) for q in L) for L in lines)
    high = (_letter(lines[0][0], kind, tall)[0].shape[0] / FINE - 10) if logo else tall
    lead = high * 1.52
    s = min(W * 0.84 / long, H * 0.70 / (lead * len(lines) + 2), m / 40) * min(1.5, max(0.4, p.logo_size))
    things, no = [], 0
    for r, L in enumerate(lines):
        x = -sum(wide(q) for q in L) / 2
        for q in L:
            w = wide(q)
            if q != " ":
                hop = max(0.0, math.sin(film.glide(1.6, 1, -no * 0.09)))
                c = use[no % len(use)]
                things.append((5 + no * 0.01, 1 + no, "Letters", W / 2 + (x + w / 2) * s, H / 2 + (r - (len(lines) - 1) / 2) * lead * s - 1.4 * s * hop, s, clean(film, q, kind, tall, seed, c, rim(c))))
                no += 1
            x += w
    now = film.free if film.live else None
    wh, spots = len(lines) * lead * s / 2, []
    for _ in range(int(500)):                                                 # where they burst: round about the word, apart from each other
        if len(spots) >= int(7 * (W * H / m ** 2) ** 0.8):
            break
        x, y, r = W * dice.uniform(0.04, 0.96), H * dice.uniform(0.04, 0.96), m * dice.uniform(0.15, 0.24)
        if abs(y - H / 2) < wh * 0.55 and W * 0.10 < x < W * 0.90 or any(math.hypot(x - a, y - b) < (r + c) * 0.90 for a, b, c in spots):
            continue
        spots.append((x, y, r))
    k = 1000
    for i, (x, y, r) in enumerate(spots):
        c, two = (use[i % len(use)], use[(i + 1 + i // len(use)) % len(use)]) if len(use) > 1 else (use[0], "#FFFFFF")
        two = two if two != c else "#FFFFFF"
        look = ("rays", "double", "rays", "palm")[i % 4]
        first = (i * 0.618) % 1
        q = (now * max(1, round(anim.seconds() / 2.4)) + first) % 1.0 if now is not None else 0.42 + 0.16 * first
        out = 1 - (1 - min(1.0, q / 0.50)) ** 3                               # fast at first
        fade = 1.0 if q < 0.52 else max(0.0, 1 - (q - 0.52) / 0.44)
        rays = {"rays": 16, "double": 20, "palm": 12}[look]
        for a in range(rays):                                                 # every ray a tail of bricks, larger towards its tip
            t = TAU * (a + 0.5 * (i % 2)) / rays
            far = 0.62 if look == "double" and a % 2 else 1.0
            tone = two if look == "double" and a % 2 else c
            for b in range(6 if far == 1.0 else 4):
                k += 1
                u = (1.0 - 0.135 * b) * out * far
                sag = r * (0.30 if look == "palm" else 0.10) * u * u * (0.35 + q)
                z = m * 0.0128 * (1 - 0.13 * b) * fade * min(1.0, 0.25 + 1.6 * u)
                things.append((-3 - b * 0.01, k, "Behind", x + math.sin(t) * r * u, y - math.cos(t) * r * u + sag, max(z, m * 0.0001), ("#FFFFFF" if b == 0 and look != "double" else mix(tone, two, 0.22 * b) if look == "rays" else tone, (1, 1), PLATE * 2, True)))
    _lay(doc, film, things)                                                   # (drawn anew for every picture: they grow a great deal)
    _parts(doc, film, W, H, [])
    what, it, tags = _titled(word_)
    title = f"{what} With Toy Brick Fireworks, Colorful 3D Block Letters in the Night Sky, Festive New Year and Party Celebration Lettering"
    return doc, _say("brick_fireworks", f"{what} With Fireworks", title, [f"{what} With Fireworks", "Toy Brick Fireworks", "Festive Block Lettering"], f"{it} in toy bricks before fireworks of little bricks.", ["fireworks", "new year", "celebration", "party", "festive", "night sky", "lettering", "typography", "birthday", "anniversary", "congratulations", *tags], use[:6], bg)


# ------------------------------------------------------------------ flowers in a vase
def _tulip(c, ph):
    n = 16
    P = _grid(n, 10.0)
    x, y, z = P[..., 0] / 1.6, P[..., 1] / 1.6, P[..., 2] / 1.6
    r, a = np.hypot(x, y), np.arctan2(y, x)
    top = 4.6 + 1.3 * np.cos(3 * a + ph)
    w = 3.4 * np.sin(np.clip((z + 0.5) / 5.6, 0, 1) * math.pi * 0.72) ** 0.6
    on = (r < w) & (z < top) & ~((r < w - 1.1) & (z > 2.8))
    return _cells(on, np.where(np.cos(3 * a + ph) < -0.6, 1, 0), [c, shade(c, -0.16)]), (n / 2, n / 2, 4.2)


def _face(kind, c, ph, mid="#FFC21E"):
    """A flower that looks at us, up and to the left: larger and rounder than those on letters."""
    R = {"sun": 10.0, "rose": 7.0}.get(kind, 8.4)
    n = int(math.ceil(R * 1.15)) * 2
    P = _grid(n, R * 2.3)
    up = P.shape[2] * PLATE / 2
    x, y, z = P[..., 0] / R, P[..., 1] / R, (P[..., 2] - up) / R
    u, w, d = x, z, y
    r, a = np.hypot(u, w), np.arctan2(w, u) + ph
    if kind == "rose":
        on = r ** 2 + (d * 1.35) ** 2 < 0.80
        return _cells(on, np.floor(r * 5.4 + a / TAU).astype(int) % 2, [c, shade(c, -0.24)]), (n / 2, n / 2, up)
    k = 13 if kind == "sun" else 8
    leaf = (r < 0.58 + 0.40 * np.abs(np.cos(a * k / 2)) ** 0.7) & (np.abs(d) < 0.13)
    heart = r ** 2 + (np.maximum(d, 0) * 1.6) ** 2 < (0.44 if kind == "sun" else 0.32) ** 2
    dots = (np.floor(u * R) + np.floor(w * R / 1.2)) % 2 == 0
    cols = [c, shade(c, -0.15), "#5E3518" if kind == "sun" else mid, "#7A4A22" if kind == "sun" else shade(mid, -0.12)]
    return _cells(leaf | heart & (d > -0.13), np.where(heart, np.where(dots, 2, 3), np.where(np.cos(a * k) < -0.45, 1, 0)), cols), (n / 2, n / 2, up)


def brick_bouquet(rng, W, H, pal=None):
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("pastel", "candy", "retro", "classic"))
    kind = _pick("brk_stems", rng.choice(["mixed", "mixed", "mixed", "daisy", "rose", "sun", "tulip"]))
    kind = kind if kind in STEMS else "mixed"
    bloom = lively(rng, cols, bg)
    if not (p.custom_palette or p.picks):                                     # no heads as green as their leaves
        part = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        bloom = [c for c in bloom if not (part(c)[1] > part(c)[0] + 30 and part(c)[1] > part(c)[2] + 10)] or bloom
        bloom = bloom if len(bloom) > 2 else [*bloom, *[c for c in ("#FF5D9E", "#FFC21E", "#8A6BFF") if _far(c, bg) > 130]]
    if kind == "sun" and p.brk_colors == "auto" and not p.picks and not p.custom_palette:
        bloom = ["#FFC21E", "#FFD94A", "#FF9A1E"]
    _back(doc, rng, film, bg, bloom, W, H, ["plain", "plain", "rings", "rays", "dots", "ribbons"])
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    s = m / 52.0
    cx, foot = W / 2, H * 0.90
    vase = dice.choice([c for c in [*bloom, "#FFFFFF", "#2F6FD0"] if _far(c, bg) > 110] or ["#FFFFFF"])
    two = "#FFFFFF" if _far(vase, "#FFFFFF") > 150 else bloom[0]
    band = dice.choice(["bands", "zig", "plain", "dots"])
    tall, form = 50, dice.choice(["round", "slim", "cone"])
    wide = {"round": lambda q: 3.6 + 3.0 * math.sin(math.pi * min(1, q * 1.12)) - (0.8 if q > 0.9 else 0) + (0.9 if q > 0.96 else 0), "slim": lambda q: 4.4 + 1.0 * math.cos(q * TAU), "cone": lambda q: 3.6 + 2.6 * q}[form]

    def pot():
        vox = {}
        n = 24
        for z in range(tall):
            q = z / (tall - 1)
            r = wide(q) * 1.5
            for x in range(n):
                for y in range(n):
                    e = math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2)
                    if e < r and (e > r - 1.8 or z < 1):
                        a = math.atan2(y + 0.5 - n / 2, x + 0.5 - n / 2)
                        on = {"bands": z // 4 % 3 == 1, "zig": 0.35 < q < 0.65 and abs((a / TAU * 9) % 1 - 0.5) * 2 > (q - 0.35) / 0.3, "dots": (z // 4 % 2 == 1) and int(a / TAU * 14 + (z // 8 % 2) * 0.5) % 2 == 0}.get(band, False)
                        vox[x, y, z] = two if on else vase
        return vox, (n / 2, n / 2, 0)
    dark = shadow_of(bg, 0.14)

    def shade_(d, name_, X, Y, r):
        d.add(name_, Shape(smooth_closed([(X - 0.35 * r + 1.35 * r * math.cos(TAU * i / 20), Y + 0.10 * r + 0.62 * r * math.sin(TAU * i / 20)) for i in range(20)]), fill=dark))
    things = [(-1, 1, "Behind", cx, foot, 6.6 * s * 1.22, lambda: (None, shade_)), (0.5, 2, "Letters", cx, foot, s / 1.5, pot)]
    mouth = foot - (tall / 1.5 * PLATE + 0.4) * s
    green = ["#3FA04A", "#2F8A44", "#58B555"]
    heads = []
    for _ in range(900):                                                      # the heads: in a round heap above the vase
        if len(heads) >= (24 if kind != "sun" else 16):
            break
        a, r = dice.uniform(0, TAU), math.sqrt(dice.random())
        x, y = cx + 18.0 * s * r * math.cos(a), H * 0.40 + 14.0 * s * r * math.sin(a)
        if all(math.hypot(x - u, (y - v) * 1.05) > (6.9 if kind != "sun" else 8.4) * s for u, v in heads):
            heads.append((x, y))
    heads.sort(key=lambda q: q[1])
    for i, (x, y) in enumerate(heads):
        ph = dice.random()
        what = kind if kind != "mixed" else dice.choice(["daisy", "daisy", "rose", "tulip", "sun", "rose"])
        c = bloom[i % len(bloom)] if what != "sun" or kind == "sun" else "#FFC21E"
        c = c if _far(c, bg) > 80 else shade(c, -0.25)
        lean = math.sin(film.glide(4, 1, ph))
        X, Y = x + 0.45 * s * lean, y + 0.18 * s * math.sin(film.glide(3, 1, ph * 2))
        g = dice.choice(green)

        def stem(d, name_, X, Y, z, g=g, x=x, y=y):
            tx, ty = (cx + (x - cx) * 0.13 - X) / z, (mouth + 2.4 * s - Y) / z
            S = [(tx * t * t * 0.35 + tx * t * 0.65, ty * t) for t in (j / 10 for j in range(11))]
            w = 0.42
            d.add(name_, Shape(polygon([(X + (a - w) * z, Y + b * z) for a, b in S] + [(X + (a + w) * z, Y + b * z) for a, b in reversed(S)]), fill=g))
            d.add(name_, Shape(polygon([(X + (a + w * 0.2) * z, Y + b * z) for a, b in S] + [(X + (a + w) * z, Y + b * z) for a, b in reversed(S)]), fill=shade(g, -0.14)))
        things.append((0.1 + i * 0.001, 100 + i, "Behind", X, Y, s, lambda stem=stem: (None, stem)))
        mid = "#FFC21E" if _far(c, "#FFC21E") > 150 else "#8A4A20"
        things.append((1 + i * 0.01, 200 + i, "Front", X, Y, s * (0.60 if what != "tulip" else 0.68), (lambda c=c, ph=ph: _tulip(c, ph)) if what == "tulip" else (lambda what=what, c=c, ph=ph, mid=mid: _face(what, c, ph, mid))))
    for i in range(16):                                                       # leaves between them
        a = math.pi * (1.0 + (i + 0.5) / 16) if i < 11 else dice.uniform(-0.35, 0.05) * math.pi + (math.pi if i % 2 else 0)
        r = dice.uniform(0.82, 1.18)
        x, y = cx + 15.5 * s * r * math.cos(a), H * 0.42 + 12.5 * s * r * math.sin(a)
        t = math.atan2(y - H * 0.52, x - cx) + 0.05 * math.sin(film.glide(4, 1, i * 0.23))

        if pure():
            from . import bricks15
            things.append((0.2 + i * 0.001, 300 + i, "Behind", x, y, 7.5 * s / 12, bricks15.leaf(green[i % 3], -t, 12.0)))
            continue

        def leaf(d, name_, X, Y, z, t=t, g=green[i % 3]):
            f = lambda u, v: (X + z * (u * math.cos(t) - v * math.sin(t)), Y + z * (u * math.sin(t) + v * math.cos(t)))
            P = [(q, 0.27 * math.sin(math.pi * q) ** 0.8) for q in (j / 12 - 0.0 for j in range(13))]
            d.add(name_, Shape(polygon([f(u, v) for u, v in P] + [f(u, -v) for u, v in reversed(P)]), fill=g))
            d.add(name_, Shape(polygon([f(u, v) for u, v in P] + [f(1, 0), f(0, 0)]), fill=shade(g, -0.13)))
        things.append((0.2 + i * 0.001, 300 + i, "Behind", x, y, 7.5 * s, lambda leaf=leaf: (None, leaf)))
    for i in range(int(26 * (W * H / m ** 2))):                               # petals that come down
        ph, q = dice.random(), dice.uniform(0.4, 1.0)
        x, y = W * dice.random(), (dice.random() + (film.free if film.live else 0.0)) % 1.0 * H * 1.1 - H * 0.05
        things.append((-2, 500 + i, "Behind", x + m * 0.02 * math.sin(film.flow(4, 1, ph)), y, m * 0.012 * q, (mix(dice.choice(bloom), bg, 0.35), dice.choice([(1, 1), (1, 2)]), PLATE, False)))
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [])
    of = {"daisy": "Daisies", "rose": "Roses", "sun": "Sunflowers", "tulip": "Tulips"}.get(kind, "Flowers")
    title = f"Bouquet of {of} in a Vase Built From Toy Bricks, Colorful 3D Block Flowers, Playful Botanical Greeting Card Art"
    return doc, _say("brick_bouquet", f"Toy Brick {of}", title, [f"Toy Brick {of}", "Brick Flower Bouquet", "Block Flowers in a Vase"], f"A bouquet of {of.lower()} in a vase, all built from toy bricks.", ["flowers", "bouquet", "vase", "botanical", "floral", "spring", "mothers day", "greeting card", "decoration", "plant", of.lower()], [*bloom[:4], green[0], vase], bg)


# ------------------------------------------------------------------ food
def _dish(kind, R=9.0):
    """(cells, middle): food about R studs in radius, its front to the left."""
    n = int(R) * 2 + 4
    k = int(2 * R / PLATE) + 6
    u, v, z = np.meshgrid(np.arange(n) + 0.5 - n / 2, np.arange(n) + 0.5 - n / 2, (np.arange(k) + 0.5 - k / 2) * PLATE, indexing="ij")
    x, y, z = u / R, v / R, z / R
    on, c, ramp = np.zeros(x.shape, bool), np.zeros(x.shape, int), []
    h = (np.floor(x * R / 1.0) * 7 + np.floor(y * R) * 13 + np.floor(z * R / PLATE) * 5) % 23

    def put(where, col):
        nonlocal on
        if col not in ramp:
            ramp.append(col)
        c[where] = ramp.index(col)
        on = on | where
    flat = np.abs(y) < 0.17
    if kind == "melon":
        q = np.hypot(x, z - 0.42)
        a = flat & (z < 0.42)
        put(a & (q < 1.0), "#2F9A48")
        put(a & (q < 0.90), "#DFF2C4")
        put(a & (q < 0.82), "#F2405A")
        put(a & (q < 0.70) & (np.abs((np.arctan2(x, -(z - 0.42)) * 3.2) % 1 - 0.5) < 0.16) & (np.abs(q - 0.50) < 0.07), "#2A2026")
    elif kind == "pizza":
        w = (0.62 - z) * 0.0 + (z + 0.95) * 0.42
        a = flat & (z > -0.95) & (z < 0.62) & (np.abs(x) < w)
        put(a, "#FFC94A")
        put(a & (y < -0.02), "#E8A24A")
        for px, pz in ((-0.18, 0.30), (0.26, 0.10), (-0.05, -0.18), (0.02, -0.55), (0.40, 0.44)):
            put(a & (np.hypot(x - px, z - pz) < 0.15) & (y > 0.05), "#D8392E")
        put(a & (h == 3) & (y > 0.05), "#4FA84A")
        put((np.hypot(y * 1.0, (z - 0.70)) < 0.20) & (np.abs(x) < 0.76), "#D98A3E")
    elif kind == "cone":
        w = np.clip((z + 0.98) * 0.42, 0, 0.46)
        a = (np.hypot(x, y) < w) & (z > -0.98) & (z < 0.10)
        put(a, "#E3A352")
        put(a & ((np.floor((z + x + y) * 7) % 3 == 0) | (np.floor((z - x - y) * 7) % 3 == 0)), "#C27F35")
        for zc, rc, col in ((0.16, 0.50, "#FF9FC4"), (0.48, 0.42, "#FFF2DA"), (0.76, 0.32, "#8E5A3A")):
            put(np.sqrt(x * x + y * y + ((z - zc) * 1.15) ** 2) < rc, col)
        put(np.sqrt(x * x + y * y + (z - 1.0) ** 2) < 0.13, "#E8243C")
    elif kind == "pop":
        a = (np.abs(x) < 0.42) & flat & (z > -0.40) & ((z < 0.52) | (np.hypot(x, z - 0.52) < 0.42))
        put((np.abs(x) < 0.10) & (np.abs(y) < 0.07) & (z < -0.38) & (z > -0.95), "#E8C48A")
        put(a, "#FF5D8A")
        put(a & (z > -0.08), "#FFB82E")
        put(a & (z > 0.30), "#35C4E8")
        put(a & (np.abs(np.abs(x) - 0.17) < 0.045) & (y > 0.10) & (z < 0.62) & (z > -0.28), "#FFFFFF")
    elif kind == "fries":
        for i in range(5):
            for j in range(3):
                px, py, top = -0.44 + i * 0.22, -0.20 + j * 0.20, 0.55 + 0.30 * math.sin(i * 2.3 + j * 1.7)
                put((np.abs(x - px) < 0.075) & (np.abs(y - py) < 0.075) & (z > -0.3) & (z < top), "#FFD24A" if (i + j) % 2 else "#F7BE34")
        w = 0.50 + (z + 0.9) * 0.10
        a = (np.abs(x) < w) & (np.abs(y) < 0.34) & (z > -0.92) & (z < 0.10 - 0.18 * np.cos(x * 3) * (y > 0))
        put(a & ((np.abs(y) > 0.23) | (np.abs(x) > w - 0.1) | (z < -0.8)), "#E8322E")
        put(a & (np.hypot(x, z + 0.45) < 0.24) & (y > 0.2), "#FFFFFF")
    elif kind == "cake":
        w = 0.40 + (z + 0.85) * 0.22
        a = (np.hypot(x, y) < w) & (z > -0.85) & (z < -0.05)
        put(a, "#3FB6D8")
        put(a & (np.floor(np.arctan2(y, x) / TAU * 18) % 2 == 0), "#8FDCF0")
        for zc, rc in ((0.05, 0.66), (0.30, 0.50), (0.52, 0.34)):
            put(np.sqrt(x * x + y * y + ((z - zc) * 1.7) ** 2) < rc, "#FFB3D4")
        put(on & (z > 0.0) & (h == 5), "#FFFFFF")
        put(on & (z > 0.0) & (h == 11), "#FFD21F")
        put(np.sqrt(x * x + y * y + (z - 0.80) ** 2) < 0.17, "#E8243C")
    elif kind == "donut":
        q = np.hypot(np.hypot(x, z) - 0.60, y)
        put(q < 0.33, "#D9914A")
        a = (q < 0.33) & (y > 0.02 + 0.06 * np.sin(np.arctan2(z, x) * 7))
        put(a, "#FF7AB8")
        put(a & (h == 2), "#FFFFFF")
        put(a & (h == 8), "#FFD21F")
        put(a & (h == 14), "#35C4E8")
    elif kind == "sushi":
        a = (np.abs(x) < 0.62) & (np.abs(y) < 0.36) & (z > -0.45) & (z < 0.02)
        put(a & (np.abs(x) + np.abs(y) < 0.92), "#FFFFFF")
        b = (np.abs(x) < 0.78) & (np.abs(y) < 0.42) & (z > 0.0) & (z < 0.34 - 0.25 * x * x)
        put(b, "#FF8A5A")
        put(b & (np.floor((x + z * 0.6) * 6) % 3 == 0), "#FFC2A0")
        put((np.abs(x) < 0.12) & (np.abs(y) < 0.44) & (z > -0.47) & (z < 0.40), "#1F4A3A")
    elif kind == "berry":
        w = 0.72 * np.sin(np.clip((z + 1.0) / 1.62, 0, 1) * math.pi * 0.78) ** 0.75
        a = (np.hypot(x, y) < w) & (z > -0.95) & (z < 0.56)
        put(a, "#E8243C")
        put(a & (h == 4), "#FFE28A")
        q = np.arctan2(y, x)
        put((np.hypot(x, y) < 0.34 + 0.30 * np.abs(np.cos(q * 2.5))) & (z > 0.50) & (z < 0.64), "#3FA84A")
        put((np.hypot(x, y) < 0.09) & (z > 0.6) & (z < 0.88), "#2F8A3C")
    elif kind == "avocado":
        w = 0.62 - 0.20 * np.clip(z, 0, 1)
        q = np.hypot(x / w, (z + 0.12) / 0.92)
        put((q < 1.0) & flat, "#3F6B2E")
        put((q < 0.88) & flat & (y > 0.0), "#A9CF4A")
        put((q < 0.72) & flat & (y > 0.0), "#E9F08E")
        put(np.sqrt(x * x + (y - 0.12) ** 2 + (z + 0.34) ** 2) < 0.27, "#8A4E28")
    elif kind == "egg":
        a = np.arctan2(z, x)
        put((np.hypot(x, z) < 0.80 + 0.12 * np.sin(3 * a + 1) + 0.06 * np.sin(5 * a)) & (np.abs(y) < 0.10), "#FFFFFF")
        put(np.sqrt((x + 0.08) ** 2 + ((y - 0.08) * 1.5) ** 2 + (z - 0.06) ** 2) < 0.34, "#FFB51E")
    else:                                                                     # burger
        d = np.hypot(x, y)
        put((d < 0.80) & (z > -0.66) & (z < -0.36), "#E0A050")
        put((d < 0.86) & (z >= -0.36) & (z < -0.12), "#6B3A22")
        put((np.maximum(np.abs(x), np.abs(y)) < 0.76) & (z >= -0.12) & (z < -0.04), "#FFC21E")
        put((d < 0.84) & (z >= -0.04) & (z < 0.08), "#E8413C")
        put((d < 0.86 + 0.06 * np.sin(np.arctan2(y, x) * 9)) & (z >= 0.08) & (z < 0.18), "#5CBF4A")
        a = np.sqrt(x * x + y * y + ((z - 0.16) * 1.35) ** 2) < 0.84
        put(a & (z >= 0.18), "#E0A050")
        put(a & (z >= 0.30) & (h == 6), "#FFF2CE")
    return _cells(on, c, ramp), (n / 2, n / 2, k * PLATE / 2)


MENU = {"sweet": ["cone", "donut", "cake", "pop", "berry"], "fruit": ["melon", "berry", "avocado", "melon", "pop"], "fast": ["burger", "pizza", "fries", "sushi", "egg", "donut"], "mixed": ["cone", "pizza", "melon", "donut", "burger", "berry", "fries", "pop", "avocado", "sushi", "cake", "egg"]}


def brick_food(rng, W, H, pal=None):
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("candy", "pastel", "retro", "classic"))
    what = _pick("brk_food", rng.choice(["mixed", "mixed", "mixed", "sweet", "fruit", "fast"]))
    what = what if what in MENU else "mixed"
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    if not p.custom_palette and not p.picks and p.brk_colors == "auto" and p.brk_tone == "auto" and p.brk_back == "auto":
        bg = doc.background = rng.choice(["#FFD84A", "#FF8FB8", "#4CC9C0", "#7FC8F8", "#FFB27A", "#B79CFF", "#FFF0D2", "#2B2F77"])
    use = lively(rng, cols, bg)
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.5), mix(bg, "#FFFFFF", 0.25), shade(bg, -0.2)], W, H, ["plain", "plain", "rays", "rings", "dots", "swirl"])
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    gap = m / {"few": 2.25, "many": 4.3}.get(many, 3.1)
    menu = dice.sample(MENU[what], len(MENU[what]))
    nx, ny = int(W / gap / 2) + 2, int(H / (gap * 0.87) / 2) + 2
    size = gap * 0.40 / 9.0 / 1.02
    things, no = [], 0
    for b in range(-ny, ny + 1):
        for a in range(-nx, nx + 1):
            no += 1
            ph = dice.random()
            x, y = W / 2 + (a + 0.5 * (b % 2)) * gap, H / 2 + b * gap * 0.87
            if not (-gap * 0.6 < x < W + gap * 0.6 and -gap * 0.6 < y < H + gap * 0.6):
                continue
            hop = max(0.0, math.sin(film.glide(2, 1, -(a + b) * 0.13)))
            kind = menu[(a + b * 5 + (b // 2) * 2) % len(menu)]
            things.append((b, no, "Letters", x, y - 0.075 * gap * hop, size, _thin(film, lambda kind=kind: _dish(kind)) if many == "many" else lambda kind=kind: _dish(kind)))
            things.append((-99, 4000 + no, "Behind", x + gap * 0.5, y + 0.02 * gap * math.sin(film.glide(3, 1, ph)), m * dice.uniform(0.009, 0.014), (dice.choice([*use, "#FFFFFF"]), dice.choice([(1, 1), (1, 2), (2, 2)]), PLATE, False)))
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [])
    of = {"sweet": "Sweets and Desserts", "fruit": "Fruit", "fast": "Fast Food"}.get(what, "Food")
    title = f"{of} Built From Toy Bricks, Colorful 3D Block Food Pattern With Playful Isometric Icons, Fun Kitchen and Menu Background"
    return doc, _say("brick_food", f"Toy Brick {of}", title, [f"Toy Brick {of}", "Block Food Pattern", "Isometric Food Icons"], f"{of} built from toy bricks, in rows.", ["food", "pattern", "menu", "restaurant", "kitchen", "snack", "isometric", "icons", "background", "pop art", *of.lower().replace(" and", "").split()], use[:6], bg)


STYLES = {"brick_snakes": "Toy brick snakes on a board", "brick_maze": "A toy brick maze with little cars", "brick_traffic": "Toy brick streets with cars", "brick_falls": "Toy brick island with a waterfall",
          "brick_fireworks": "Toy brick fireworks round a word (type a word)", "brick_bouquet": "Toy brick flowers in a vase", "brick_food": "Toy brick food"}
GENERATORS = {"brick_snakes": brick_snakes, "brick_maze": brick_maze, "brick_traffic": brick_traffic, "brick_falls": brick_falls, "brick_fireworks": brick_fireworks, "brick_bouquet": brick_bouquet, "brick_food": brick_food}
_SOME = ("brk_many", "How many", {**_ANY, "few": "A few, large", "some": "Some", "many": "Many, small"})
_WHEN = ("brk_day", "When", {**_ANY, **DAYS})
_BEHIND = ("brk_scene", "Background", {**_ANY, "plain": "Plain", "rays": "Rays", "swirl": "Swirl", "rings": "Rings", "dots": "Dots", "clouds": "Clouds"})
OPTIONS = (
    (("brick_snakes",), [_SOME, FILM, _COLORS, _BACK, _TONE]),
    (("brick_maze",), [("brk_marble", "What rolls", {**_ANY, **MARBLES}), _SOME, FILM, _COLORS, _BACK, _TONE]),
    (("brick_traffic",), [_WHEN, _SOME, FILM, _COLORS]),
    (("brick_falls",), [_WHEN, FILM, _TONE]),
    (("brick_fireworks",), [("brk_type", "Letters", {**_ANY, **FACES}), *_SPARK, FILM, _COLORS, _BACK, _TONE]),
    (("brick_bouquet",), [("brk_stems", "Flowers", {**_ANY, **STEMS}), _BEHIND, FILM, _COLORS, _BACK, _TONE]),
    (("brick_food",), [("brk_food", "What there is", {**_ANY, **FOODS}), _SOME, _BEHIND, FILM, _COLORS, _BACK, _TONE]),
)
