"""Nothing but bricks: the ground, the clouds, the fire and the smoke too.
brick_stack - towers of large bricks that are stacked and taken down; brick_wall - a wall whose bricks slide in and out;
brick_ship - a ship on a sea of bricks; brick_castle - a castle with a moat; brick_volcano - a volcano that throws bricks;
brick_rocket - a rocket that takes off and lands; brick_fair - a fair with a big wheel"""
import math
import random

from . import anim, iso, params
from .bricks import BRICK, PLATE, _ANY, _BACK, _COLORS, _TONE, _colors, _pick, _say
from .bricks10 import FILM, _back, _lay, _parts, _start, _thin
from .bricks13 import lively
from .bricks14 import DAYS, _TOWN, _grow_tree
from .bricks5 import Film
from .bricks7 import _far
from .core import Doc, luminance, mix, shade

TAU = math.tau
FORMS = {"waves": "Waves run through", "heart": "A heart", "rings": "Rings", "zigzag": "Zigzag", "random": "Here and there"}
HUES = {"rainbow": "Rainbow", "form": "The shape in another color", "mixed": "Mixed", "one": "One color"}
SHIPS = {"pirate": "A big sailing ship", "sail": "A sailing boat", "steam": "A steamer"}
STONES = {"grey": "Grey stone", "sand": "Sandstone", "candy": "Candy colors", "dark": "Dark stone"}
SEA = {"day": ["#1C78C8", "#2F94E0", "#4DB2F0", "#FFFFFF"], "autumn": ["#2A6F9A", "#3C8AB4", "#66AECB", "#FFF6E6"], "snow": ["#4C8FC0", "#68A9D6", "#94C8E8", "#FFFFFF"], "candy": ["#2FB9DE", "#4CD0EC", "#8AE6F6", "#FFFFFF"], "night": ["#1B3F8C", "#2653AE", "#3F74D6", "#BFD6FF"]}
FIRE = ["#E8322E", "#FF6A1E", "#FFA21E", "#FFD93E", "#FFF3B0"]


def box(vox, x0, x1, y0, y1, z0, z1, c):
    for x in range(x0, x1):
        for y in range(y0, y1):
            for z in range(z0, z1):
                vox[x, y, z] = c


def tube(vox, cx, cy, r, z0, z1, c, wall=None):
    """An upright round thing; c: a colour, or what tells it from (angle, height)."""
    a = int(r) + 2
    for x in range(int(cx) - a, int(cx) + a + 1):
        for y in range(int(cy) - a, int(cy) + a + 1):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if d < r and (wall is None or d > r - wall):
                for z in range(z0, z1):
                    vox[x, y, z] = c if isinstance(c, str) else c(math.atan2(y + 0.5 - cy, x + 0.5 - cx), z)


def cone(vox, cx, cy, r, z0, high, c, two=None):
    for z in range(high):
        q = r * (1 - z / high)
        tube(vox, cx, cy, max(0.75, q), z0 + z, z0 + z + 1, c if two is None or z // 3 % 2 == 0 else two)


def cloud(seed, c="#FFFFFF", R=8.0):
    """A cloud of bricks: round heaps side by side as we see it, flat below."""
    def make():
        g = random.Random(seed)
        many = g.choice([4, 5, 5, 6])
        B = []
        for i in range(many):
            e = (i / (many - 1) - 0.5) * 2                                    # from left to right
            r = R * (0.30 + 0.26 * math.cos(e * 1.25)) * g.uniform(0.85, 1.12)
            k = 0.62 * R * e
            B.append((k + g.uniform(-0.06, 0.06) * R, -k, 0.10 * r, r))
        n = int(R * 1.25)
        vox = {}
        for x in range(-n, n + 1):
            for y in range(-n, n + 1):
                for z in range(int(R * 1.9)):
                    if any((x - a) ** 2 + (y - b) ** 2 + (z * PLATE - h) ** 2 * 1.15 < r * r for a, b, h, r in B):
                        vox[x + n, y + n, z] = shade(c, -0.07) if z < 2 else c
        return vox, (n + 0.5, n + 0.5, 1.6)
    return make


def _sky(things, film, dice, W, H, s, bg, keep, many=7, low=True):
    """Clouds of bricks that pass behind; keep(x, y): is this place taken?"""
    m = min(W, H)
    c = "#FFFFFF" if luminance(bg) > 0.2 else mix(bg, "#FFFFFF", 0.35)
    n = int(many * W * H / m ** 2)
    for i in range(n):
        q, ph = dice.uniform(0.55, 1.0), dice.random()
        for _ in range(12):
            x, y = dice.random() * W, H * (dice.uniform(0.03, 0.97) if low else dice.uniform(0.03, 0.5))
            if not keep(x, y):
                break
        else:
            continue
        x += m * 0.02 * math.sin(film.glide(7, 1, ph))
        things.append((-20 + q, 7000 + i, "Behind", x, y, s * q, _thin(film, cloud(dice.randrange(10 ** 6), mix(c, bg, 0.25 * (1 - q)), dice.choice([6.5, 8.0, 9.5])))))


# ------------------------------------------------------------------ stacks
def brick_stack(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("classic", "candy", "pastel", "neon", "retro"))
    film = Film(rng)
    use = lively(rng, cols, bg)
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    doc = Doc(W, H, bg)
    for q in ("Behind", "Letters"):
        doc.layer(q)
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    s = m / {"few": 17.0, "many": 38.0}.get(many, 26.0)
    ox, oy = W / 2, H / 2 + 2.6 * s
    at = lambda u, v, z: (ox + iso.P(u, v, z)[0] * s, oy + iso.P(u, v, z)[1] * s)
    P = 4.0
    K = int((W / iso.C30 + 2 * H) / s / 2 / P) + 3
    seed = dice.randrange(10 ** 6)
    f = [dice.uniform(0, TAU) for _ in range(4)]
    plan = dice.choice(["each", "mixed", "mixed", "fade"])
    now = film.now if film.live else None
    ease = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, q)))
    things, no = [], 0
    for a in range(-K, K):
        for b in range(-K, K):
            u, v = a * P, b * P
            x, y = at(u + 2, v + 2, 0)
            no += 40
            if not (-4 * s < x < W + 4 * s and -4 * s < y < H + 11 * s):
                continue
            g = random.Random(seed + a * 7919 + b * 104729)
            tall = 1 + int(5.2 * (0.5 + 0.28 * math.sin(a * 0.8 + f[0]) + 0.28 * math.sin(b * 0.7 + f[1]) + g.uniform(-0.28, 0.28)))
            tall = max(1, min(6, tall))
            own = g.choice(use)
            for k in range(tall):
                cs = [own if plan == "each" else use[(k + a + b) % len(use)] if plan == "fade" else g.choice(use) for _ in range(2)]
                off = 0.0
                loose = k >= 1 and k >= tall - 3
                if now is not None and loose:                                 # those on top are taken away one after another, and come back
                    t = (now + 0.055 * (a - b) + 0.5 * g.random()) % 1.0
                    first = 0.10 + 0.045 * (tall - 1 - k)
                    back = 0.62 + 0.05 * (k - max(1, tall - 3))
                    off = 7.0 * (ease((t - first) / 0.06) - ease((t - back) / 0.06))
                    if off > 6.9:
                        continue
                across = k % 2
                for h in range(2):
                    w, d = (4, 2) if across else (2, 4)
                    du, dv = (0, 2 * h) if across else (2 * h, 0)
                    X, Y = at(u + du + w / 2, v + dv + d / 2, (k + 0.5) * BRICK + off)
                    if Y < -4 * s or Y > H + 4 * s:
                        continue
                    things.append(((a + b) * 100 + k * 4 + h + a * 0.001, no + k * 2 + h, "Letters", X, Y, s, (cs[h], (w, d), BRICK, many == "many")))
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [])
    title = f"Stacked Toy Bricks in {name} Colors, Isometric 3D Towers of Building Blocks, Playful Construction Background"
    return doc, _say("brick_stack", "Stacked Toy Bricks", title, ["Stacked Toy Bricks", "Colorful Block Towers", "Building Block Background"], "Towers of large toy bricks side by side.", ["stack", "towers", "construction", "building blocks", "background", "isometric", "growth", "colorful", "abstract", "development", "playroom"], use[:6], bg)


# ------------------------------------------------------------------ a wall
def brick_wall(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("candy", "classic", "retro", "neon", "pastel"))
    film = Film(rng)
    use = lively(rng, cols, bg)
    form = _pick("brk_form", rng.choice(["waves", "waves", "heart", "rings", "zigzag", "random"]))
    hue = _pick("brk_hue", rng.choice(["rainbow", "rainbow", "mixed", "form", "form", "one"]))
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    s = m / {"few": 21.0, "many": 42.0}.get(many, 30.0)
    order = dice.sample(use, len(use))
    base = order[0]
    doc = Doc(W, H, shade(base, -0.4))
    for q in ("Behind", "Letters"):
        doc.layer(q)
    ox, oy = W / 2, H / 2 + 0.12 * m                                          # two walls that meet at a corner before us
    seed = dice.randrange(10 ** 6)
    t = film.glide(4) if film.live else dice.uniform(0, TAU)
    now = film.now if film.live else dice.random()
    out = []
    zs = int((H / 2 + W / 2 * iso.S30 / iso.C30) / s / BRICK) + 6
    us = int(W / 2 / s / iso.C30 / 4) + 3
    for k in range(-zs, zs + 1):
        for i in range(2 * us):
            left, no = i % 2 == 0, i // 2
            e = -4 * no - 2 - (2 if (k % 2 == 0) != left else 0)              # its middle, along the wall
            place = (lambda push, e=e, left=left, k=k: (e, push - 1, (k + 0.5) * BRICK) if left else (push - 1, e, (k + 0.5) * BRICK))
            x, y = ox + iso.P(*place(1))[0] * s, oy + iso.P(*place(1))[1] * s
            if not (-4 * s < x < W + 4 * s and -4 * s < y < H + 4 * s):
                continue
            a, b = (x - ox) / m * 2, (H / 2 - y) / m * 2                      # where it is in the picture
            g = random.Random(seed + i * 7919 + k * 104729)
            inn = False
            if form == "heart":
                w, h = a * 1.32, b * 1.32 + 0.12
                inn = w * w + (h - 0.62 * math.sqrt(abs(w))) ** 2 < 0.86
                push = 1.35 * inn * (0.72 + 0.28 * math.sin(2 * t)) + 0.16 * (1 + math.sin(t + 3 * a))
            elif form == "rings":
                push = 0.72 * (1 + math.sin(math.hypot(a, b) * 8.5 - t))
                inn = push > 0.8
            elif form == "zigzag":
                q = b * 3.0 + 1.1 * abs((a * 1.6) % 2 - 1)
                push = 0.72 * (1 + math.sin(q * 2.4 - t))
                inn = push > 0.8
            elif form == "random":
                push = 1.5 * max(0.0, math.sin(TAU * (now + g.random()))) ** 2 if g.random() < 0.6 else 0.0
                inn = push > 0.7
            else:
                push = 0.55 * (2 + math.sin(3.1 * a + 1.4 * b - t) + math.sin(2.2 * b - 1.3 * a + t))
                inn = push > 1.1
            if hue == "rainbow":
                c = order[int(((b - abs(a) * 0.577) * 2.1 + 40) % len(order))]
            elif hue == "form":
                c = (order[1] if g.random() < 0.75 else mix(order[1], "#FFFFFF", 0.25)) if inn and form == "heart" else order[0] if form == "heart" else order[1] if inn else order[0]
                c = c if g.random() < 0.85 else shade(c, 0.10)
            elif hue == "one":
                c = shade(base, g.choice([-0.12, 0.0, 0.0, 0.10, 0.18]))
            else:
                c = g.choice(order)
            out.append((k, e, left, *place(push), c, (k + zs) * 400 + i))
    things = []
    for k, _e, left, u, v, z, c, no in out:
        X, Y = ox + iso.P(u, v, z)[0] * s, oy + iso.P(u, v, z)[1] * s
        things.append((k * 1000 + u + v, no, "Letters", X, Y, s, (c, (4, 2) if left else (2, 4), BRICK, many == "many")))
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [])
    of = {"heart": "Heart", "rings": "Ring", "zigzag": "Zigzag"}.get(form, "")
    title = f"Toy Brick Wall{' With ' + of + ' Relief' if of else ' With Bricks Sliding In and Out'} in {name} Colors, 3D Isometric Building Block Texture, Playful Abstract Background"
    return doc, _say("brick_wall", f"Toy Brick {of + ' ' if of else ''}Wall", title, [f"Toy Brick {of + ' ' if of else ''}Wall", "3D Block Wall Relief", "Building Block Texture"], "A wall of toy bricks of which some stand out.", ["wall", "texture", "relief", "background", "building blocks", "pattern", "construction", "isometric", "abstract", "wallpaper", *([of.lower()] if of else [])], order[:6], bg)


# ------------------------------------------------------------------ a block of sea or land, on which a scene stands
def _scene_doc(rng, W, H, pal, day):
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("classic", "candy", "pastel", "ocean"))
    if not p.custom_palette and not p.picks and p.brk_tone == "auto":
        bg = doc.background = _TOWN[day][5]
    return name, cols, bg, film, doc


def _fit(W, H, n, up, down, room=0.90):
    """(size of a stud, where the middle of the block goes): a block n studs wide with something `up` high on it."""
    s = min(W * room / (2 * n * iso.C30), H * room / (2 * n * iso.S30 + up + down))
    return s, H / 2 + (up - down) / 2 * s


def brick_ship(rng, W, H, pal=None):
    day = _pick("brk_day", rng.choice(["day", "day", "autumn", "candy", "night", "snow"]))
    day = day if day in SEA else "day"
    name, cols, bg, film, doc = _scene_doc(rng, W, H, pal, day)
    kind = _pick("brk_ship", rng.choice(["pirate", "pirate", "sail", "steam"]))
    kind = kind if kind in SHIPS else "pirate"
    dice = random.Random(rng.randrange(10 ** 6))
    sea = SEA[day]
    bright = lively(rng, cols, sea[1])
    c1, c2 = dice.sample(bright, 2) if len(bright) > 1 else (bright[0], "#FFFFFF")
    c1 = "#E8322E" if params.get().brk_colors == "auto" and not params.get().picks and dice.random() < 0.6 else c1
    n, deep = 40, 14
    dice.random()
    f = [dice.uniform(0, TAU) for _ in range(4)]
    t = film.round(4) if film.live else 0.8
    lit = day == "night"
    wood, plank = "#8A5530", "#A86C3E"

    def wave(x, y):
        return 1.6 * math.sin(0.34 * x + 0.16 * y - t + f[0]) + 1.1 * math.sin(0.30 * y - 0.12 * x - t + f[1])

    def make():
        vox, top = {}, {}
        for x in range(n):
            for y in range(n):
                h = wave(x, y)
                z = deep + int(math.floor(h + 0.5))
                top[x, y] = z
                for k in range(0 if x == n - 1 or y == n - 1 else z - 5, z + 1):
                    vox[x, y, k] = sea[0] if k < z - 4 else sea[1] if k < z else sea[3] if h > 2.25 else sea[2] if h > 0.7 else sea[1]
        # a rock with a lighthouse, and one of sand
        for cx, cy, r, high in ((6.5, 7.5, 5.6, 7), (33.5, 6.5, 3.6, 4)):
            for x in range(n):
                for y in range(n):
                    d = math.hypot(x + 0.5 - cx, y + 0.5 - cy) / r
                    if d < 1:
                        for z in range(deep - 5, deep + int(high * math.sqrt(1 - d * d)) + 1):
                            vox[x, y, z] = "#8D96A4" if high > 5 else "#EBCB83"
        z = deep + 6
        tube(vox, 6.5, 7.5, 2.6, z, z + 24, lambda a, k, z=z: "#FFFFFF" if (k - z) // 6 % 2 else "#E8413C")
        tube(vox, 6.5, 7.5, 3.1, z + 24, z + 25, "#4A5060")
        tube(vox, 6.5, 7.5, 1.9, z + 25, z + 29, "#FFE27A" if lit or film.n % 4 < 2 else "#BFE4F5")
        cone(vox, 6.5, 7.5, 3.0, z + 29, 6, "#E8413C")
        for x, y in ((33, 6),):                                               # a palm
            for k in range(11):
                vox[x + k // 5, y, deep + 4 + k] = "#9A6A3C"
            for a in range(6):
                for r in range(1, 5):
                    u, v = x + 2 + round(r * math.cos(a * TAU / 6)), y + round(r * math.sin(a * TAU / 6))
                    vox[u, v, deep + 15 - max(0, r - 2)] = "#3FA84A"
        # the ship: along u, its bow to the lower right; it rides the waves
        ride = int(round(1.4 * math.sin(t + f[2])))
        z0 = deep - 3 + ride
        x0, y0 = 9, 17
        long = {"pirate": 25, "sail": 17, "steam": 24}[kind]
        x0 += (25 - long) // 2
        half = {"pirate": 4.4, "sail": 3.0, "steam": 4.0}[kind]
        side = 9 if kind == "pirate" else 7
        hull = wood if kind == "pirate" else c1
        for x in range(long):
            q = x / (long - 1)
            w = half * min(1.0, (1 - q) * 3.4 + 0.08) ** 0.6 * min(1.0, 0.78 + q * 1.5)
            rise = int(round(4.5 * max(0, q - 0.72) / 0.28 * 0.8 + (3.0 if q < 0.22 and kind == "pirate" else 0)))
            for y in range(-5, 5):
                d = abs(y + 0.5)
                for z in range(side + rise):
                    if d < w * min(1.0, 0.62 + z * 0.09):
                        edge = d > w * min(1.0, 0.62 + z * 0.09) - 1.15
                        if z >= side - 2 and not edge and z > 5:
                            continue
                        band = z == side - 3
                        vox[x0 + x, y0 + 5 + y, z0 + z] = "#FFFFFF" if band else shade(hull, -0.12) if z < 4 else hull if kind != "pirate" or z % 3 else plank
        deck = z0 + side - 2
        cy = y0 + 5
        if kind == "steam":
            box(vox, x0 + 4, x0 + 15, cy - 2, cy + 2, deck, deck + 6, "#FFFFFF")
            for x in range(x0 + 5, x0 + 14, 3):
                box(vox, x, x + 2, cy + 1, cy + 2, deck + 2, deck + 5, "#7CC4EE" if not lit else "#FFE27A")
            box(vox, x0 + 10, x0 + 15, cy - 2, cy + 2, deck + 6, deck + 11, "#FFFFFF")
            box(vox, x0 + 14, x0 + 15, cy - 2, cy + 2, deck + 8, deck + 10, "#7CC4EE" if not lit else "#FFE27A")
            box(vox, x0 + 11, x0 + 15, cy - 2, cy + 2, deck + 11, deck + 12, c2)
            for x in (6, 9):
                tube(vox, x0 + x, cy, 1.5, deck + 6, deck + 17, lambda a, k: "#24262D" if k > deck + 14 else "#FFFFFF" if k in (deck + 12, deck + 13) else c2)
        else:
            masts = [(6, 30, 5), (14, 38, 6), (20, 26, 4)] if kind == "pirate" else [(8, 40, 0)]
            for no, (x, high, wide) in enumerate(masts):
                box(vox, x0 + x, x0 + x + 1, cy, cy + 1, deck - 2, deck + high, "#6A4326")
                blow = 1 if math.sin(t + no) > 0 else 0
                if kind == "sail":                                            # one great sail and a small one before it
                    for k in range(33):
                        w = int(8 * (1 - k / 33)) + 1
                        for a in range(1, w):
                            vox[x0 + x - a, cy, deck + 4 + k] = c2 if (k // 4) % 2 == 0 and c2 != "#FFFFFF" else "#FFFFFF"
                        if k < 27:
                            for a in range(1, int(7 * (1 - k / 27)) + 1):
                                vox[x0 + x + a, cy + (1 if a > 3 and blow else 0), deck + 4 + k] = c1 if (k // 4) % 2 else "#FFFFFF"
                else:                                                         # sails across the ship, blown forward
                    for z1, z2, w in ((6, high * 0.52, wide), (high * 0.58, high - 4, wide - 1)):
                        z1, z2 = int(z1), int(z2)
                        for k in range(z1, z2 + 1):
                            q = (k - z1) / max(1, z2 - z1)
                            belly = 1 + int(round((1.6 + blow) * math.sin(math.pi * q)))
                            for y in range(-w, w + 1):
                                vox[x0 + x + belly, cy + y, deck + k] = ("#FFFFFF" if (y + 20) // 2 % 2 else c1) if q < 0.94 else "#6A4326"
                top_ = deck + high
                for a in range(1, 5):                                         # a flag
                    up = 1 if math.sin(t * 2 - a * 0.9) > 0 else 0
                    box(vox, x0 + x - a, x0 + x - a + 1, cy, cy + 1, top_ - 3 + up, top_ + up, c2 if kind == "pirate" else c1)
            if kind == "pirate":
                box(vox, x0, x0 + 5, cy - 3, cy + 3, deck + 1, deck + 5, plank)
                for y in (-2, 1):
                    box(vox, x0, x0 + 1, cy + y, cy + y + 1, deck + 2, deck + 4, "#FFE27A")
                for a in range(6):
                    box(vox, x0 + long + a, x0 + long + a + 1, cy, cy + 1, deck + 3 + a // 2, deck + 5 + a // 2, "#6A4326")
                for x in range(4, long - 4, 4):
                    box(vox, x0 + x, x0 + x + 1, cy + 3, cy + 5, deck - 4, deck - 3, "#24262D")
        for a in range(5):                                                    # white water behind it and at its bow
            for y in (cy - 3 - a // 2, cy + 3 + a // 2):
                x = x0 - 1 - a
                if (x, y) in top and (a + film.n) % 3:
                    vox[x, y, top[x, y] + 1] = sea[3]
        return vox, (n / 2, n / 2, deep * PLATE)
    up, down = 17.0, deep * PLATE
    s, cy_ = _fit(W, H, n, up, down)
    things = [(1, 1, "Letters", W / 2, cy_, s, make)]
    keep = lambda x, y: abs(x - W / 2) < n * 0.90 * iso.C30 * s and abs(y - H / 2) < H * 0.33
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.4)], W, H, ["plain"])
    _sky(things, film, dice, W, H, s * 0.8, bg, keep)
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    of = {"pirate": "Sailing Ship", "sail": "Sailboat", "steam": "Steamship"}[kind]
    title = f"Toy Brick {of} on a Sea of Building Blocks With Lighthouse, Isometric 3D Ocean Scene, Playful Nautical Adventure"
    return doc, _say("brick_ship", f"Toy Brick {of}", title, [f"Toy Brick {of}", "Brick Ship at Sea", "Block Ocean Scene"], f"A {of.lower()} on waves of toy bricks, with a lighthouse.", ["ship", "sea", "ocean", "waves", "sailing", "lighthouse", "nautical", "adventure", "voyage", "isometric", "summer", *of.lower().split()], [c1, c2, *sea[:3], wood], bg)


# ------------------------------------------------------------------ a castle
_STONE = {"grey": ("#B9C0CB", "#A6AEBB", "#8E97A6"), "sand": ("#E9CF9C", "#DEC08A", "#C6A56E"), "candy": ("#FFD3E8", "#FFBEDD", "#E79CC6"), "dark": ("#6B7488", "#5D667A", "#4A5266")}


def brick_castle(rng, W, H, pal=None):
    day = _pick("brk_day", rng.choice(["day", "day", "autumn", "snow", "candy", "night"]))
    day = day if day in _TOWN else "day"
    name, cols, bg, film, doc = _scene_doc(rng, W, H, pal, day)
    stone = _pick("brk_stone", {"candy": "candy", "night": "dark"}.get(day) or rng.choice(["grey", "grey", "sand", "candy"]))
    wall, wall2, wall3 = _STONE.get(stone, _STONE["grey"])
    dice = random.Random(rng.randrange(10 ** 6))
    grass, two, _s, _l, pave, _pg, crowns, _w = _TOWN[day]
    sea = SEA[day]
    bright = [c for c in lively(rng, cols, wall) if _far(c, wall) > 150] or ["#E8322E", "#1C6FD0"]
    roof, flag = dice.choice(bright), dice.choice(bright)
    roof = {"day": dice.choice(["#D8423C", "#2F6FD0", roof]), "candy": "#8A5BD6"}.get(day, roof)
    n, base = 46, 10
    lit = day == "night"
    seed = dice.randrange(10 ** 6)
    t = film.round(2) if film.live else 1.0
    c0 = n / 2

    def make():
        g = random.Random(seed)
        vox = {}
        for x in range(n):
            for y in range(n):
                e = max(abs(x + 0.5 - c0), abs(y + 0.5 - c0))
                r = math.hypot(x + 0.5 - c0, y + 0.5 - c0)
                moat = 15.5 < max(e, r * 0.86) < 19.0
                road = abs(x + 0.5 - c0) < 2.4 and y > c0 + 14
                z = base - 2 if moat else base
                low = 0 if x == n - 1 or y == n - 1 else base - 4
                for k in range(low, z + 1):
                    vox[x, y, k] = ("#9A6B45" if k < base - 2 else "#7E9A4A" if day == "day" else mix(grass, "#6A4326", 0.4)) if k < z else sea[2] if moat and (x + y * 2 + film.n) % 7 == 0 else sea[1] if moat else pave if road or e < 13 and abs(x + 0.5 - c0) < 2.4 and y > c0 else grass if (x // 3 + y // 3) % 2 else two
        b = base + 1

        def bond(a, k):
            return wall if (k // 3 + int(a) // 3) % 4 else wall2

        def merlons(x0, x1, y0, y1, z):
            for x in range(x0, x1):
                for y in range(y0, y1):
                    if (x in (x0, x1 - 1) or y in (y0, y1 - 1)) and ((x - x0) // 2 + (y - y0) // 2) % 2 == 0:
                        box(vox, x, x + 1, y, y + 1, z, z + 3, wall)
        a0, a1, high = int(c0 - 12), int(c0 + 12), 17
        for i in range(a0, a1):                                               # walls round the yard
            for k in range(high):
                for d in (0, 1):
                    vox[i, a0 + d, b + k] = bond(i, k)
                    vox[a0 + d, i, b + k] = bond(i, k)
                    vox[i, a1 - 1 - d, b + k] = bond(i, k)
                    vox[a1 - 1 - d, i, b + k] = bond(i, k)
        for i in range(a0, a1, 2):
            if (i // 2) % 2:
                for x, y in ((i, a0), (i, a1 - 1), (a0, i), (a1 - 1, i)):
                    box(vox, x, x + 1, y, y + 1, b + high, b + high + 3, wall)
                    if x == i:
                        box(vox, x + 1, x + 2, y, y + 1, b + high, b + high + 3, wall)
                    else:
                        box(vox, x, x + 1, y + 1, y + 2, b + high, b + high + 3, wall)

        def tower(cx, cy, r, h, top, k0=b, no=0):
            tube(vox, cx, cy, r, k0, k0 + h, lambda a, k: wall if (k // 3 + int((a + 4) * r / 2.2)) % 4 else wall2)
            tube(vox, cx, cy, r + 0.9, k0 + h, k0 + h + 3, wall)
            for k in (int(h * 0.45), int(h * 0.75)):                          # windows
                for a in (0.0, math.pi / 2):
                    x, y = int(cx + (r - 0.6) * math.cos(a)), int(cy + (r - 0.6) * math.sin(a))
                    for z in range(4):
                        vox[x, y, k0 + k + z] = "#FFE27A" if lit else "#39415A"
            cone(vox, cx, cy, r + 1.3, k0 + h + 3, top + 9, roof, shade(roof, 0.12))
            z = k0 + h + 12 + top
            box(vox, int(cx), int(cx) + 1, int(cy), int(cy) + 1, z - 1, z + 7, "#6A4326")
            for a in range(1, 6):
                up = 1 if math.sin(t * 1.0 - a * 1.1 + no) > 0 else 0
                box(vox, int(cx) + a, int(cx) + a + 1, int(cy), int(cy) + 1, z + 3 + up, z + 6 + up, flag)
        tower(a0 + 1, a0 + 1, 3.6, 25, 15, no=0)
        tower(a1 - 1, a0 + 1, 3.6, 25, 15, no=1)
        tower(a0 + 1, a1 - 1, 3.6, 25, 15, no=2)
        box(vox, int(c0) - 7, int(c0) + 5, int(c0) - 8, int(c0) + 2, b, b + 28, wall)                     # the keep
        for x in range(int(c0) - 7, int(c0) + 5):
            for y in range(int(c0) - 8, int(c0) + 2):
                for k in range(28):
                    if (k // 3 + (x + y) // 3) % 4 == 0:
                        vox[x, y, b + k] = wall2
        merlons(int(c0) - 8, int(c0) + 6, int(c0) - 9, int(c0) + 3, b + 28)
        box(vox, int(c0) - 8, int(c0) + 6, int(c0) - 9, int(c0) + 3, b + 26, b + 28, wall3)
        for k in (18,):
            for i in (int(c0) - 5, int(c0) - 1, int(c0) + 2):
                box(vox, i, i + 2, int(c0) + 1, int(c0) + 2, b + k, b + k + 5, "#FFE27A" if lit else "#39415A")
            for i in (int(c0) - 6, int(c0) - 2):
                box(vox, int(c0) + 4, int(c0) + 5, i, i + 2, b + k, b + k + 5, "#FFE27A" if lit else "#39415A")
        tower(c0 - 1, c0 - 3, 3.4, 13, 18, b + 28, 3)
        gx = int(c0)                                                          # the gate
        box(vox, gx - 5, gx + 5, a1 - 3, a1 + 1, b, b + 22, wall)
        merlons(gx - 5, gx + 5, a1 - 3, a1 + 1, b + 22)
        box(vox, gx - 5, gx + 5, a1 - 3, a1 + 1, b + 19, b + 20, wall3)
        for x in range(gx - 3, gx + 3):
            for k in range(12 if abs(x + 0.5 - gx) < 2 else 10):
                vox[x, a1, b + k] = "#4A2F1C" if (x + 40) % 2 else "#5E3D24"
        for x in range(gx - 3, gx + 3):                                       # the bridge
            for y in range(a1 + 1, a1 + 10):
                vox[x, y, base] = "#8A5A34" if y % 2 else "#9C6A40"
        tower(a1 - 1, a1 - 1, 3.6, 25, 15, no=4)
        spots = []
        for _ in range(200):
            x, y = g.randrange(2, n - 2), g.randrange(2, n - 2)
            e = max(abs(x - c0), math.hypot(x - c0, y - c0) * 0.86)
            if e < 21.0 or abs(x - c0) < 5 and y > c0 or any(math.hypot(x - a, y - q) < 4.4 for a, q in spots) or len(spots) > 14:
                continue
            spots.append((x, y))
            _grow_tree(vox, g, x, y, crowns, day == "snow" or g.random() < 0.5, base + 1)
        for _ in range(40):
            x, y = g.randrange(n), g.randrange(n)
            if (x, y, base + 1) not in vox and (x, y, base) in vox and vox[x, y, base] in (grass, two):
                vox[x, y, base + 1] = g.choice(["#FFFFFF", "#FFD21F", "#FF6FA8", "#E8413C"])
        return vox, (n / 2, n / 2, base * PLATE)
    s, cy_ = _fit(W, H, n, 27.0, base * PLATE)
    things = [(1, 1, "Letters", W / 2, cy_, s, make)]
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.4)], W, H, ["plain"])
    _sky(things, film, dice, W, H, s * 0.8, bg, lambda x, y: abs(x - W / 2) < n * 0.88 * iso.C30 * s and abs(y - H / 2) < H * 0.36)
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    of = {"day": "Medieval", "autumn": "Autumn", "snow": "Winter", "candy": "Fairy Tale", "night": "Night"}[day]
    title = f"{of} Castle Built From Toy Bricks With Towers, Flags and Moat, Isometric 3D Fantasy Kingdom, Playful Building Block Scene"
    return doc, _say("brick_castle", f"{of} Brick Castle", title, [f"{of} Brick Castle", "Toy Brick Fortress", "Block Kingdom Scene"], "A castle of toy bricks with towers, flags and a moat.", ["castle", "medieval", "fortress", "kingdom", "fantasy", "fairy tale", "towers", "flags", "isometric", "history", "knight"], [wall, roof, flag, grass, sea[1]], bg)


# ------------------------------------------------------------------ a volcano
def brick_volcano(rng, W, H, pal=None):
    day = _pick("brk_day", rng.choice(["day", "autumn", "night", "night", "candy", "snow"]))
    day = day if day in _TOWN else "day"
    name, cols, bg, film, doc = _scene_doc(rng, W, H, pal, day)
    dice = random.Random(rng.randrange(10 ** 6))
    grass, two, _s, _l, _p, _pg, crowns, _w = _TOWN[day]
    sea = SEA[day]
    rock = {"candy": ["#8A5BB8", "#7A4DA8", "#6A4098"], "snow": ["#7E8A9C", "#6E7A8C", "#5E6A7C"], "night": ["#4A4560", "#3E3A54", "#332F48"]}.get(day, ["#6E5A54", "#5E4C48", "#4E3F3E"])
    lava = ["#E0301E", "#FF5A1E", "#FF8A1E", "#FFC23E"] if day != "candy" else ["#FF3E93", "#FF6FB0", "#FF9A5A", "#FFD23F"]
    n, base = 42, 8
    c0 = n / 2 - 1
    seed, f = dice.randrange(10 ** 6), [dice.uniform(0, TAU) for _ in range(5)]
    streams = [dice.uniform(0.25, 0.7), dice.uniform(1.1, 1.6), dice.uniform(-0.6, -0.2)]
    peak = 46

    def rise(r, a):
        return peak * max(0.0, 1 - r / 16.5) ** 1.35 + 1.4 * math.sin(3 * a + f[0]) * min(1, r / 6)
    t = film.n if film.live else 3

    def make():
        g = random.Random(seed)
        vox, high = {}, {}
        for x in range(n):
            for y in range(n):
                u, v = x + 0.5 - c0, y + 0.5 - c0
                r, a = math.hypot(u, v), math.atan2(v, u)
                shore = 18.6 + 1.5 * math.sin(3 * a + f[1]) + 0.9 * math.sin(5 * a + f[2])
                if r < shore:
                    z = base + 1 + int(max(0, rise(r, a))) if r > 3.1 else base + 1 + int(rise(3.1, a)) - 5
                else:
                    z = base - 1 + int(round(0.7 * math.sin(0.5 * x + 0.3 * y - (film.round(3) if film.live else 0))))
                high[x, y] = (z, r, a, shore)
        for (x, y), (z, r, a, shore) in high.items():
            near = [high[q][0] for q in ((x + 1, y), (x, y + 1)) if q in high]
            low = 0 if len(near) < 2 else max(0, min(z, *near) - 1)
            hot = r < 3.1 or any(abs((a - q - 0.16 * math.sin(r * 0.7 + f[3]) + math.pi) % TAU - math.pi) * r < 1.5 + r * 0.035 for q in streams) and r < 17.2
            for k in range(low, z + 1):
                if r >= shore:
                    c = sea[2] if k == z and z >= base else sea[1] if k > base - 4 else sea[0]
                elif hot:
                    c = lava[(int(r * 0.9) + (z - k) // 3 - t) % 4] if k > base else rock[2]
                elif r > shore - 1.8:
                    c = "#EBCB83" if day != "snow" else "#DDE6F0"
                elif r > 11.0:
                    c = (grass if (x // 3 + y // 3) % 2 else two) if k > z - 2 else "#8A6544"
                else:
                    c = rock[(x // 2 + y // 3 + k // 3) % 3] if day != "snow" or r > 7.5 or k < z - 1 else "#FFFFFF"
                vox[x, y, k] = c
        spots = []
        for _ in range(300):
            x, y = g.randrange(3, n - 3), g.randrange(3, n - 3)
            z, r, a, shore = high[x, y]
            if not 11.6 < r < shore - 3 or any(abs((a - q + math.pi) % TAU - math.pi) * r < 4.2 for q in streams) or any(math.hypot(x - u, y - v) < 4.2 for u, v in spots) or len(spots) > 12:
                continue
            spots.append((x, y))
            _grow_tree(vox, g, x, y, crowns, day == "snow" or g.random() < 0.3, z + 1)
        return vox, (c0, c0, base * PLATE)
    s, cy_ = _fit(W, H, n, 27.0, base * PLATE)
    X0, Y0 = W / 2, cy_
    things = [(1, 1, "Letters", X0, Y0, s, make)]
    mouth = (peak * (1 - 3.1 / 16.5) ** 1.35) * PLATE
    loops = max(1, round(anim.seconds() / 1.6))
    now = film.free if film.live else None
    for i in range(34):                                                       # bricks that are thrown out, and fall
        g = random.Random(seed + 91 * i)
        ph, a, wide, up = g.random(), g.uniform(0, TAU), g.uniform(3, 15), g.uniform(5.5, 11.5)
        q = ((now * loops if now is not None else 0.0) + ph) % 1.0
        u, v = wide * math.cos(a) * q, wide * math.sin(a) * q
        z = mouth - 1 + 4 * up * q * (1 - q) - q * q * mouth * 0.8
        size = min(1.0, 5 * q, 9 * (1 - q))
        x, y = X0 + iso.P(u, v, z)[0] * s, Y0 + iso.P(u, v, z)[1] * s
        things.append((2 + (u + v) * 0.01 if u + v > -1 else 0.5, 100 + i, "Front" if u + v > -1 else "Behind", x, y, s * max(0.02, size), (g.choice(lava[1:] + rock[:1]), g.choice([(1, 1), (1, 2), (2, 2), (2, 1)]), g.choice([BRICK, PLATE]), False)))
    smoke = "#8E94A2" if day != "candy" else "#FFFFFF"
    slow = max(1, round(anim.seconds() / 4))
    for i in range(9):                                                        # smoke in puffs of bricks
        g = random.Random(seed + 7 * i)
        q = ((film.now * slow if film.live else 0.0) + i / 9) % 1.0
        z = mouth + 1 + 15.0 * q
        x = X0 + (1.2 + 6.5 * q * q + math.sin(i * 2.4) * (0.6 + 2.2 * q)) * s
        y = Y0 - z * s
        size = (0.34 + 0.75 * q) * min(1.0, 7 * (1 - q)) * min(1.0, 8 * q + 0.1)
        things.append((0.2 - q * 0.1, 300 + i, "Behind", x, y, s * max(0.02, size), _thin(film, cloud(seed + i, mix(smoke, bg, 0.45 * q), 5.5))))
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.4)], W, H, ["plain"])
    _sky(things, film, dice, W, H, s * 0.8, bg, lambda x, y: abs(x - W / 2) < n * 0.88 * iso.C30 * s and abs(y - H / 2) < H * 0.36, 5)
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    title = "Erupting Volcano Island Built From Toy Bricks, Lava Flows and Flying Blocks, Isometric 3D Landscape, Playful Prehistoric Adventure Scene"
    return doc, _say("brick_volcano", "Toy Brick Volcano", title, ["Toy Brick Volcano", "Erupting Block Volcano", "Volcano Island Scene"], "A volcano of toy bricks that throws out bricks, on an island in the sea.", ["volcano", "eruption", "lava", "island", "geology", "nature", "disaster", "landscape", "adventure", "isometric", "fire", "prehistoric"], [*lava[:3], *rock[:2], sea[1]], bg)


# ------------------------------------------------------------------ a rocket
def brick_rocket(rng, W, H, pal=None):
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("classic", "candy", "neon"))
    dice = random.Random(rng.randrange(10 ** 6))
    if not p.custom_palette and not p.picks and p.brk_tone == "auto":
        bg = doc.background = dice.choice(["#151A44", "#1D1147", "#0F2A4A", "#BFE6F7", "#FFD9B8"])
    dark = luminance(bg) < 0.2
    paint = lively(rng, cols, bg)
    c1, c2 = dice.sample([c for c in paint if _far(c, "#FFFFFF") > 150] or ["#E8322E", "#1C6FD0"], 1)[0], dice.choice(paint)
    ground = dice.choice([("#C9CEDA", "#B4BAC8", "#969DAE"), ("#E8955A", "#D98048", "#B9683A"), ("#63B946", "#58AC3D", "#8A6544")]) if dark else ("#63B946", "#58AC3D", "#8A6544")
    n, base = 40, 7
    seed = dice.randrange(10 ** 6)
    ease = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, q)))
    now = film.now if film.live else 0.33
    up = 15.0 * (ease((now - 0.16) / 0.36) - ease((now - 0.60) / 0.34)) if film.live else dice.choice([10.0, 12.0])       # it takes off, and comes down where it stood
    fire = 1.0 if not film.live or 0.08 < now < 0.94 else 0.0
    f = film.n if film.live else 2

    def pad():
        g = random.Random(seed)
        vox = {}
        holes = [(8, 30, 3.6), (32, 9, 4.2), (31, 32, 2.8), (7, 9, 2.6)] if ground[0] != "#63B946" else []
        for x in range(n):
            for y in range(n):
                z = base
                for a, b, r in holes:
                    d = math.hypot(x - a, y - b) / r
                    z = base - 1 if d < 0.72 else base + 1 if d < 1.05 else z
                r = math.hypot(x + 0.5 - n / 2, y + 0.5 - n / 2)
                for k in range(0 if x == n - 1 or y == n - 1 else base - 3, z + 1):
                    vox[x, y, k] = ground[2] if k < base - 1 else ground[(x // 3 + y // 3) % 2]
                if r < 9.5:                                                   # where it stands
                    box(vox, x, x + 1, y, y + 1, base, base + 2, "#FFC21E" if 7.6 < r and int(math.atan2(y - n / 2, x - n / 2) / TAU * 20 + 20) % 2 else "#24262D" if 7.6 < r else "#7C8494")
        for k in range(56):                                                   # the tower beside it
            for a, b in ((0, 0), (3, 0), (0, 3), (3, 3)):
                vox[7 + a, 17 + b, base + 1 + k] = "#E8413C"
            if k % 7 == 6:
                box(vox, 7, 11, 17, 21, base + 1 + k, base + 2 + k, "#E8413C")
            elif k % 7 < 4:
                vox[7 + k % 7, 20, base + 1 + k] = "#FFFFFF"
                vox[10, 17 + k % 7, base + 1 + k] = "#FFFFFF"
        if up < 1:
            box(vox, 11, 16, 18, 20, base + 31, base + 32, "#E8413C")
        for x, y, c in ((30, 20, "#FFFFFF"), (24, 33, paint[0])):             # a dome, a little house
            for a in range(-4, 5):
                for b in range(-4, 5):
                    for k in range(12):
                        if a * a + b * b + (k * PLATE * 1.0) ** 2 < 15:
                            vox[x + a, y + b, base + 1 + k] = c if k != 3 else "#7CC4EE"
        for _ in range(26):
            x, y = g.randrange(n), g.randrange(n)
            if (x, y, base + 1) not in vox and (x, y, base) in vox:
                vox[x, y, base + 1] = ground[1] if ground[0] != "#63B946" else g.choice(["#FFFFFF", "#FFD21F", "#FF6FA8"])
        return vox, (n / 2, n / 2, base * PLATE)

    def ship():
        vox, c0 = {}, 9.0
        L, k0 = 58, 34
        for z in range(L):
            q = z / (L - 1)
            r = 3.9 * min(1.0, 0.80 + q * 1.2) if q < 0.58 else 3.9 * max(0.0, math.cos((q - 0.58) / 0.42 * math.pi / 2)) ** 0.72
            c = c1 if q > 0.74 or q < 0.06 or 0.62 < q < 0.67 else c2 if 0.50 < q < 0.58 else "#FFFFFF"
            tube(vox, c0, c0, max(0.8, r), k0 + z, k0 + z + 1, c)
        for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1)):                       # fins
            for z in range(24):
                far = 3 + round(4.2 * (1 - z / 24) ** 0.8)
                for e in range(2, far + 1):
                    if z > 3 or e > 4:
                        for w in (-1, 0):
                            x, y = (int(c0) + (e if a > 0 else -1 - e), int(c0) + w) if a else (int(c0) + w, int(c0) + (e if b > 0 else -1 - e))
                            vox[x, y, k0 - 4 + z] = c1
        tube(vox, c0, c0, 2.4, k0 - 3, k0, "#4A5060")
        if fire:                                                              # its fire, other bricks in every picture
            long = 17 + (f * 5) % 6 if up > 1 else 6 + f % 3
            g = random.Random(seed + f)
            for z in range(long):
                r = 2.3 * (1 - z / long) ** 0.7
                tube(vox, c0, c0, max(0.8, r), k0 - 4 - z, k0 - 3 - z, lambda a, k, z=z: FIRE[min(4, max(0, 4 - int(z / long * 4.6) + (-1 if g.random() < 0.2 else 0)))])
        return vox, (c0, c0, (k0 - 4) * PLATE)
    s, cy_ = _fit(W, H, n, 39.0, base * PLATE, 0.92)
    X0 = W / 2
    shake = (0.12 * s * (1 if f % 2 else -1)) if fire and film.live else 0.0
    ground_y = cy_ - 2 * PLATE * s
    things = [(1, 1, "Letters", X0, cy_, s, pad), (3, 2, "Letters", X0 + shake, ground_y - (up + 0.2) * s, s, ship)]
    if fire:
        near = max(0.0, 1 - up / 17.0)
        for i in range(16):                                                   # smoke that rolls away over the ground
            g = random.Random(seed + 13 * i)
            a = TAU * i / 16 + 0.3
            q = ((film.now * 3 * max(1, round(anim.seconds() / 4)) if film.live else 0.35) + g.random()) % 1.0
            r = 2.5 + 9.5 * q
            u, v = r * math.cos(a), r * math.sin(a)
            size = (0.42 + 0.42 * q) * min(1.0, 5 * (1 - q)) * (0.35 + 0.65 * near)
            x, y = X0 + iso.P(u, v, 1.0)[0] * s, ground_y + iso.P(u, v, 1.0)[1] * s
            things.append((2 + (u + v) * 0.01 if u + v < 0 else 4 + (u + v) * 0.01, 100 + i, "Front", x, y, s * max(0.02, size), _thin(film, cloud(seed + i, "#FFFFFF" if i % 3 else "#E3E7EF", 5.0))))
        for i in range(6):                                                    # and under the rocket
            q = (i + (f % 2) * 0.5) / 6
            if up * q > 0.4:
                things.append((2.5, 200 + i, "Front", X0 + math.sin(i * 2.1 + f) * 0.7 * s, ground_y - up * q * s, s * (0.62 - 0.22 * q), _thin(film, cloud(seed + 40 + i, "#FFFFFF", 5.0))))
    m = min(W, H)
    for i in range(int(46 * W * H / m ** 2) if dark else 0):                  # stars: single bricks
        x, y, q = dice.random() * W, dice.random() * H, dice.uniform(0.25, 0.6)
        if abs(x - X0) < n * 0.8 * iso.C30 * s and y > H * 0.52:
            continue
        things.append((-10, 400 + i, "Behind", x, y, s * q, (dice.choice(["#FFFFFF", "#FFE27A", "#BFD6FF"]), (1, 1), PLATE, True)))
    if not dark:
        _sky(things, film, dice, W, H, s * 0.8, bg, lambda x, y: abs(x - X0) < 9 * s or y > H * 0.60, 6)
    else:
        for i, (x, y, r) in enumerate(((0.16, 0.20, 5.5), (0.86, 0.30, 4.0))):
            c, d = dice.sample(paint, 2) if len(paint) > 1 else (paint[0], "#FFFFFF")

            def planet(c=c, d=d, r=r, ring=i == 0):
                vox, a = {}, int(r) + 6
                for x_ in range(-a, a + 1):
                    for y_ in range(-a, a + 1):
                        for z in range(-int(r / PLATE) - 1, int(r / PLATE) + 2):
                            e = math.sqrt(x_ * x_ + y_ * y_ + (z * PLATE) ** 2)
                            if e < r:
                                vox[x_ + a, y_ + a, z + 20] = c if (z + 30) // 3 % 3 else d
                            elif ring and z == 0 and r + 1.4 < math.hypot(x_, y_) < r + 4.2:
                                vox[x_ + a, y_ + a, z + 20] = d
                return vox, (a + 0.5, a + 0.5, 20 * PLATE)
            things.append((-5, 500 + i, "Behind", x * W, y * H + 0.4 * s * math.sin(film.glide(5, 1, i * 0.4)), s * 0.8, planet))
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.3)], W, H, ["plain"])
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    title = "Toy Brick Rocket Launch With Smoke and Fire, Isometric 3D Space Base Built From Blocks, Playful Startup and Science Concept"
    return doc, _say("brick_rocket", "Toy Brick Rocket Launch", title, ["Toy Brick Rocket Launch", "Block Rocket Takeoff", "Brick Space Base"], "A rocket of toy bricks that takes off from its base.", ["rocket", "launch", "space", "startup", "takeoff", "science", "spaceship", "astronomy", "innovation", "exploration", "success", "isometric"], [c1, c2, *ground[:2], "#FFFFFF"], bg)


# ------------------------------------------------------------------ a fair
def brick_fair(rng, W, H, pal=None):
    day = _pick("brk_day", rng.choice(["day", "day", "candy", "candy", "night", "autumn"]))
    day = day if day in _TOWN else "day"
    name, cols, bg, film, doc = _scene_doc(rng, W, H, pal, day)
    dice = random.Random(rng.randrange(10 ** 6))
    grass, two, _s, _l, pave, _pg, crowns, _w = _TOWN[day]
    paint = lively(rng, cols, bg)
    paint = paint if len(paint) > 2 else [*paint, "#E8413C", "#FFC21E", "#2F8FE0"]
    n, base = 44, 7
    lit = day == "night"
    seed = dice.randrange(10 ** 6)
    R, cx, cy, hub = 15.0, 22, 10, 19.0                                       # the wheel: how large, where, how high its axle (in studs)
    turn = TAU / 10 * (film.t * max(1, round(anim.seconds() / 2.5))) if film.live else 0.2     # by whole cabins in a loop, all alike in shape
    c1, c2 = paint[0], "#FFFFFF"
    around = film.t if film.live else 0.1

    def make():
        g = random.Random(seed)
        vox = {}
        for x in range(n):
            for y in range(n):
                path = abs(x + 0.5 - 22) < 2.6 and y > 13 or abs(y + 0.5 - 27) < 2.6
                for k in range(0 if x == n - 1 or y == n - 1 else base - 2, base + 1):
                    vox[x, y, k] = "#8A6544" if k < base - 1 else pave if path else grass if (x // 3 + y // 3) % 2 else two
        b = base + 1
        for d, y in ((0, cy - 4), (1, cy + 4)):                               # what bears the wheel
            for k in range(int(hub / PLATE)):
                w = 8.0 * (1 - k / (hub / PLATE))
                for e in (-1, 1):
                    x = int(cx + e * w)
                    vox[x, y, b + k] = vox[x + 1, y, b + k] = "#FFFFFF" if k // 5 % 2 else c1
        z0 = b + int(hub / PLATE)
        for y in range(cy - 4, cy + 5):
            box(vox, cx - 1, cx + 2, y, y + 1, z0 - 3, z0 + 4, "#4A5060")
        for y in (cy - 2, cy + 2):                                            # its two rims, and the spokes
            for x in range(cx - 17, cx + 19):
                for k in range(-int(R / PLATE) - 2, int(R / PLATE) + 3):
                    u, w = x + 0.5 - cx - 0.5, k * PLATE
                    r = math.hypot(u, w)
                    if abs(r - R) < 0.62 or abs(r - R * 0.62) < 0.42:
                        a = (math.atan2(w, u) + turn) / TAU * 20
                        vox[x, y, z0 + k] = c1 if int(a + 40) % 2 or abs(r - R) > 0.7 else (c2 if not lit else "#FFE27A")
                    elif 1 < r < R:
                        a = (math.atan2(w, u) + turn) / TAU * 10
                        if abs(a - round(a)) * TAU / 10 * r < 0.42:
                            vox[x, y, z0 + k] = "#FFFFFF" if not lit else "#9FB4F0"
        for i in range(10):                                                   # the cabins hang down, whatever the wheel does
            a = TAU * i / 10 - turn
            x, k = cx + int(round(R * math.cos(a))), z0 + int(round(R * math.sin(a) / PLATE))
            c = paint[i % 2 + 1] if len(paint) > 2 else paint[0]
            box(vox, x - 1, x + 3, cy - 1, cy + 2, k - 9, k - 5, c)
            for u in (-1, 2):
                for v in (-1, 1):
                    box(vox, x + u, x + u + 1, cy + v, cy + v + 1, k - 5, k - 2, "#FFFFFF")
            box(vox, x - 1, x + 3, cy - 1, cy + 2, k - 2, k, c)
            box(vox, x, x + 2, cy - 2, cy + 3, k, k + 1, "#4A5060")
        px, py = 9, 34                                                        # a roundabout
        tube(vox, px + 0.5, py + 0.5, 7.0, b, b + 2, lambda a, k: paint[int((a + math.pi) / TAU * 12 + around * 12 * 2) % 2 + 1])
        tube(vox, px + 0.5, py + 0.5, 1.4, b + 2, b + 17, "#FFC21E")
        for i in range(6):
            a = TAU * (i / 6 + around)
            x, y = int(px + 0.5 + 5.0 * math.cos(a)), int(py + 0.5 + 5.0 * math.sin(a))
            up = 2 + int(round(1.5 + 1.5 * math.sin(TAU * (around * 3 + i / 2))))
            box(vox, x, x + 1, y, y + 1, b + 2, b + 17, "#FFFFFF")
            box(vox, x - 1, x + 2, y - 1, y + 1, b + 1 + up, b + 4 + up, paint[i % len(paint)])
        for k in range(9):
            tube(vox, px + 0.5, py + 0.5, 7.6 * (1 - k / 9.5), b + 17 + k, b + 18 + k, lambda a, z: c1 if int((a + math.pi) / TAU * 12 + around * 12 * 2) % 2 else "#FFFFFF")
        box(vox, px, px + 1, py, py + 1, b + 26, b + 30, "#FFC21E")
        for x0, y0, c in ((29, 33, paint[1]), (36, 33, c1), (33, 18, paint[2 % len(paint)])):                 # stalls with striped roofs
            box(vox, x0, x0 + 6, y0, y0 + 5, b, b + 4, "#C98A4A")
            for u, v in ((0, 0), (5, 0), (0, 4), (5, 4)):
                box(vox, x0 + u, x0 + u + 1, y0 + v, y0 + v + 1, b + 4, b + 11, "#FFFFFF")
            for u in range(6):
                for v in range(5):
                    vox[x0 + u, y0 + v, b + 4] = g.choice(paint + ["#FFFFFF"]) if (u + v) % 2 else "#C98A4A"
            for k in range(4):
                for u in range(-1 + k, 7 - k):
                    for v in range(-1 + min(k, 2), 6 - min(k, 2)):
                        vox[x0 + u, y0 + v, b + 11 + k] = c if u % 2 else "#FFFFFF"
        for x, y in ((3, 4), (3, 12), (40, 4), (40, 12), (40, 25), (15, 40), (4, 22), (27, 41)):
            if (x, y, b) not in vox:
                _grow_tree(vox, g, x, y, crowns, False, b)
        for i in range(8):                                                    # flags on a line
            x = 18 if i % 2 else 26
            y = 17 + (i // 2) * 7
            if y < n - 1:
                box(vox, x, x + 1, y, y + 1, b, b + 12, "#FFFFFF")
                for a in range(1, 4):
                    k = 1 if math.sin(film.round(1) - a + i) > 0 and film.live else 0
                    box(vox, x + a, x + a + 1, y, y + 1, b + 8 + k, b + 11 + k, paint[i % len(paint)])
        return vox, (n / 2, n / 2, base * PLATE)
    s, cy_ = _fit(W, H, n, 25.0, base * PLATE, 0.92)
    things = [(1, 1, "Letters", W / 2, cy_, s, make)]
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.4)], W, H, ["plain"])
    _sky(things, film, dice, W, H, s * 0.8, bg, lambda x, y: abs(x - W / 2) < n * 0.85 * iso.C30 * s and abs(y - H / 2) < H * 0.36, 6)
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    of = {"day": "Summer", "candy": "Candy Colored", "night": "Night", "autumn": "Autumn", "snow": "Winter"}[day]
    title = f"{of} Amusement Park Built From Toy Bricks, Ferris Wheel and Carousel, Isometric 3D Fairground, Playful Building Block Scene"
    return doc, _say("brick_fair", f"{of} Brick Fairground", title, [f"{of} Brick Fairground", "Toy Brick Ferris Wheel", "Block Amusement Park"], "A fair of toy bricks with a big wheel, a roundabout and stalls.", ["amusement park", "ferris wheel", "carousel", "fair", "fairground", "carnival", "fun", "festival", "summer", "isometric", "holiday", "family"], [*paint[:4], grass], bg)


STYLES = {"brick_stack": "Stacks of large toy bricks", "brick_wall": "A wall of toy bricks that slide in and out", "brick_ship": "A toy brick ship at sea", "brick_castle": "A toy brick castle",
          "brick_volcano": "A toy brick volcano", "brick_rocket": "A toy brick rocket takes off", "brick_fair": "A toy brick fair with a big wheel"}
GENERATORS = {"brick_stack": brick_stack, "brick_wall": brick_wall, "brick_ship": brick_ship, "brick_castle": brick_castle, "brick_volcano": brick_volcano, "brick_rocket": brick_rocket, "brick_fair": brick_fair}
_SOME = ("brk_many", "How many", {**_ANY, "few": "A few, large", "some": "Some", "many": "Many, small"})
_WHEN = ("brk_day", "When", {**_ANY, **DAYS})
OPTIONS = (
    (("brick_stack",), [_SOME, FILM, _COLORS, _BACK, _TONE]),
    (("brick_wall",), [("brk_form", "What stands out", {**_ANY, **FORMS}), ("brk_hue", "Colored", {**_ANY, **HUES}), _SOME, FILM, _COLORS]),
    (("brick_ship",), [("brk_ship", "The ship", {**_ANY, **SHIPS}), _WHEN, FILM, _COLORS, _TONE]),
    (("brick_castle",), [("brk_stone", "Built from", {**_ANY, **STONES}), _WHEN, FILM, _COLORS, _TONE]),
    (("brick_volcano",), [_WHEN, FILM, _TONE]),
    (("brick_rocket",), [FILM, _COLORS, _TONE]),
    (("brick_fair",), [_WHEN, FILM, _COLORS, _TONE]),
)


# ------------------------------------------------------------------ brick parts for the styles before these
def leaf(c, a, R=7.0):
    """A leaf of bricks that points to a (0 to the right, a quarter turn up)."""
    def make():
        n = int(R * 1.2) + 1
        k = int(R * 1.2 / PLATE) + 2
        vox = {}
        for x in range(-n, n + 1):
            for z in range(-k, k + 1):
                u, w = x * iso.C30 * 1.15, z * PLATE - x * iso.S30            # as we see it
                p, q = u * math.cos(a) + w * math.sin(a), -u * math.sin(a) + w * math.cos(a)
                if 0 <= p < R and abs(q) < 0.30 * R * math.sin(math.pi * min(1, p / R + 0.02)) ** 0.75 + 0.1:
                    vox[x + n, 0, z + k] = shade(c, -0.16) if abs(q) < 0.45 else c
        return vox, (n + 0.5, 0.5, k * PLATE)
    return make


def flame(n, tall=11):
    """A flame of bricks; n: its picture."""
    def make():
        vox = {}
        high = tall + (n * 5) % 4
        for z in range(high):
            q = z / high
            r = 1.75 * math.sin(math.pi * min(1.0, q * 0.86 + 0.16)) ** 0.8 * (1.12 - q * 0.45)
            dx = round(0.8 * math.sin(n * 1.9) * q)
            tube(vox, 2.0 + dx, 2.0 - dx, max(0.72, r), z, z + 1, "#FFF3B0" if q < 0.30 else "#FFC23E" if q < 0.62 else "#FF7A1E")
        return vox, (2.0, 2.0, 0.0)
    return make


def balloon(kind, c, two, line, R=10.0):
    """A balloon of small bricks, R studs in radius; line: how long its string is, in radii. -> what makes it"""
    def make():
        vox = {}
        n = int(R) + 2
        hi, lo = mix(c, "#FFFFFF", 0.62), shade(c, -0.10)
        if kind == "air":
            for z in range(0, int(R * 2.35 / PLATE)):
                k = z * PLATE / (R * 2.35)
                r = R * (math.sqrt(max(0.0, 1 - ((k - 0.62) / 0.38) ** 2)) if k > 0.62 else 0.26 + 0.74 * math.sin(math.pi / 2 * k / 0.62) ** 0.9)
                for x in range(-n, n + 1):
                    for y in range(-n, n + 1):
                        d = math.hypot(x, y)
                        if d < r and d > r - 2.2 or d < r and k > 0.9:
                            vox[x + n, y + n, 24 + z] = mix(c, "#FFFFFF", 0.35) if 0.33 < k < 0.42 else c if int((math.atan2(y, x) + math.pi * 0.875) / TAU * 12 + 24) % 2 else two
            for x in range(-2, 3):
                for y in range(-2, 3):
                    for z in range(4, 14):
                        vox[x + n, y + n, z] = "#C98A4A" if z % 4 else "#A8683A"
                    if abs(x) == 2 and abs(y) == 2:
                        for z in range(14, 25):
                            vox[x + n, y + n, z] = "#6A4630"
            foot = 24
        else:
            for x in range(-n, n + 1):
                for y in range(-n, n + 1):
                    for z in range(0, int(R * 2.5 / PLATE)):
                        w = z * PLATE - R * 1.18
                        if kind == "hearts":
                            u, d = (x - y) / 1.414 / R * 1.06, (x + y) / 1.414 / R * 1.55
                            h = w / R * 1.02 + 0.05
                            on = u * u + (h - 0.62 * math.sqrt(abs(u))) ** 2 + d * d < 0.90
                        else:
                            r = R * (1.0 if w > 0 else 1.0 - 0.10 * (w / R) ** 2)
                            on = (x * x + y * y) / (r * r) + (w / (R * (1.04 if w > 0 else 1.16))) ** 2 < 1
                        if on:
                            shine = (x + 0.10 * R) ** 2 + (y - 0.62 * R) ** 2 + (w - 0.52 * R) ** 2 < (0.27 * R) ** 2
                            vox[x + n, y + n, z + 2] = hi if shine else lo if w < -0.72 * R else c
            for x, y, z in ((0, 0, 0), (0, 0, 1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0)):
                vox[x + n, y + n, z] = shade(c, -0.25)
            foot = 0
        down = int(line * R / PLATE)
        vox = {(x, y, z + down): q for (x, y, z), q in vox.items()}
        for z in range(0, down + (4 if kind == "air" else 0)):
            vox[n, n, z] = "#FFFFFF" if z // 3 % 2 else "#D5D9E2"
        return vox, (n + 0.5, n + 0.5, (down + foot) * PLATE)
    return make
