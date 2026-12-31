"""Toy bricks made to be watched, in endless loops:
brick_tunnel - a flight through a tunnel of bricks; brick_rings - rings of bricks that turn against each other; brick_vortex - bricks that spiral into the middle;
brick_beat - bars of bricks that bounce to a beat; brick_flip - a board whose pieces flip from picture to picture; brick_hop - bricks that hop down stairs without end"""
import math
import random

from . import anim, iso
from .bricks import BRICK, PLATE, _ANY, _BACK, _COLORS, _TONE, _colors, _pick, _say
from .bricks10 import FILM, _back, _lay, _parts, _start
from .bricks11 import _awake
from .bricks13 import lively, prism, stud
from .bricks14 import _page
from .bricks16 import _SOME, _board, _floor
from .bricks5 import Film
from .core import Doc, Shape, mix, polygon, shade, smooth_closed

TAU = math.tau
SIDES = {"four": "Square", "six": "Six-sided", "eight": "Eight-sided"}
RUNS = {"rings": "Rings", "spiral": "A spiral", "checker": "Checkers", "mixed": "Mixed"}
SHOWS = {"mixed": "A mix", "love": "Hearts and flowers", "fun": "Smileys, stars and bolts"}


def _set(rng, W, H, pal, sets=("candy", "neon", "classic", "retro", "pastel")):
    name, cols, bg = _colors(rng, pal, sets)
    film = Film(rng)
    use = lively(rng, cols, bg)
    dice = random.Random(rng.randrange(10 ** 6))
    order = dice.sample(use, len(use))
    if len(order) < 3:
        order.append("#FFFFFF")
    return name, bg, film, order, dice


# ------------------------------------------------------------------ a tunnel
def brick_tunnel(rng, W, H, pal=None):
    name, bg, film, order, dice = _set(rng, W, H, pal)
    sides = {"four": 4, "six": 6, "eight": 8}.get(_pick("brk_sides", rng.choice(["four", "four", "six", "eight"])), 4)
    run = _pick("brk_run2", rng.choice(["rings", "spiral", "spiral", "checker", "mixed"]))
    deep = mix(dice.choice(order), "#07071A", 0.86)
    doc = Doc(W, H, deep)
    doc.layer("Bricks")
    _awake(doc, "Bricks", film)
    n, m = len(order), min(W, H)
    across = {4: 6, 6: 4, 8: 3}[sides]                                        # bricks on each wall
    long = 0.42                                                               # how long a brick is, where the tunnel is 1 in radius
    period = n if run in ("rings", "spiral") else 2 * n
    now = film.now if film.live else dice.random()
    speed = max(1, round(anim.seconds() * 5 / period))
    go = now * speed * period                                                 # so many rows have gone by
    twist = dice.choice([-1, 1]) * dice.uniform(0.05, 0.11)
    spin = dice.uniform(0, TAU) + (0.55 * math.sin(film.glide(5)) if film.live else 0.0)      # it leans to one side and back (a whole turn would not meet its start)
    sway = 0.10 * m
    size = math.hypot(W, H) * 0.42
    seed = dice.randrange(10 ** 6)
    R = 1 / math.cos(math.pi / sides)

    def at(row, wall, k, up=0.0):
        """A place on the wall: row along the tunnel, wall and k (0 .. 1) round it, up: how far it stands out from it."""
        z = max(0.10, row * long)
        a0, a1 = TAU * wall / sides + math.pi / sides, TAU * (wall + 1) / sides + math.pi / sides
        x = R * (math.cos(a0) * (1 - k) + math.cos(a1) * k) * (1 - up)
        y = R * (math.sin(a0) * (1 - k) + math.sin(a1) * k) * (1 - up)
        t = spin + twist * (row - 2)
        cx = W / 2 + sway * math.sin(film.glide(6) if film.live else 1.0) * (1 - 1 / (1 + 0.35 * z))
        cy = H / 2 + sway * math.cos(film.glide(6) if film.live else 1.0) * (1 - 1 / (1 + 0.35 * z))
        return cx + (x * math.cos(t) - y * math.sin(t)) * size / z, cy + (x * math.sin(t) + y * math.cos(t)) * size / z
    first = math.floor(go)
    for r in range(30, -1, -1):
        no = first + r                                                        # which row this is, for ever
        row = no - go + 0.55
        near = 1 / (1 + (row * long / 3.6) ** 2)
        for wall in range(sides):
            for b in range(across + (no % 2)):
                k0 = max(0.0, (b - 0.5 * (no % 2)) / across)
                k1 = min(1.0, (b + 1 - 0.5 * (no % 2)) / across)
                g = random.Random(f"{seed} {no % period} {wall} {b}")
                i = no % n if run == "rings" else (no + wall * (n if sides % n == 0 else 1)) % n if run == "spiral" else (no + b + wall) % 2 * (1 + no // 2 % (n - 1)) if run == "checker" else g.randrange(n)
                c = mix(deep, shade(order[i % n], g.choice([-0.03, 0.0, 0.03])), min(1.0, 0.04 + near * 1.05))
                out = 0.045 if g.random() < 0.16 else 0.0                     # some stand out
                Q = [at(row, wall, k0, out), at(row, wall, k1, out), at(row + 1, wall, k1, out), at(row + 1, wall, k0, out)]
                if not any(-0.2 * W < x < 1.2 * W and -0.2 * H < y < 1.2 * H for x, y in Q):
                    X, Y = [q[0] for q in Q], [q[1] for q in Q]
                    if max(X) < 0 or min(X) > W or max(Y) < 0 or min(Y) > H:
                        continue
                tilt = math.sin(TAU * (wall + 0.5) / sides + math.pi / sides + spin + twist * (row - 2))      # the floor is lit, the ceiling is not
                tone = shade(c, 0.10 * tilt - 0.02)
                if out:
                    doc.add("Bricks", Shape(polygon([at(row, wall, k0), at(row + 1, wall, k0), Q[3], Q[0]]), fill=shade(tone, -0.22)))
                    doc.add("Bricks", Shape(polygon([at(row, wall, k1), at(row + 1, wall, k1), Q[2], Q[1]]), fill=shade(tone, -0.22)))
                if out:
                    doc.add("Bricks", Shape(polygon([at(row, wall, k0), at(row, wall, k1), Q[1], Q[0]]), fill=shade(tone, -0.30)))
                doc.add("Bricks", Shape(polygon(Q), fill=tone, stroke=shade(tone, -0.24), width=m * 0.0022 * min(2.2, 1 / (row * long + 0.3)) + 0.5, join="round"))
                if row > 15 or k1 - k0 < 0.6 / across:
                    continue
                for i_ in (0.25, 0.75):
                    for j_ in (0.25, 0.75):
                        k, w, z = k0 + (k1 - k0) * i_, (k1 - k0) * 0.155, 0.155
                        ring = lambda up, q=1.0, k=k, w=w, z=z, j_=j_: [at(row + j_ + z * q * math.sin(TAU * e / 10), wall, k + w * q * math.cos(TAU * e / 10), up) for e in range(10)]
                        doc.add("Bricks", Shape(smooth_closed(ring(out)), fill=shade(tone, -0.26)))
                        doc.add("Bricks", Shape(smooth_closed(ring(out + 0.022)), fill=shade(tone, 0.10)))
    title = f"Endless Tunnel Built From Toy Bricks in {name} Colors, Hypnotic 3D Perspective With Building Blocks, Trippy Pop Art Background"
    return doc, _say("brick_tunnel", "Toy Brick Tunnel", title, ["Toy Brick Tunnel", "Hypnotic Block Tunnel", "3D Brick Perspective"], "A tunnel of toy bricks that leads on without end.", ["tunnel", "perspective", "hypnotic", "optical illusion", "infinite", "vortex", "portal", "depth", "geometric", "psychedelic", "speed", "background"], order[:6], deep)


# ------------------------------------------------------------------ rings
def brick_rings(rng, W, H, pal=None):
    name, bg, film, order, dice = _set(rng, W, H, pal)
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    n, m = len(order), min(W, H)
    ground = shade(order[-1], -0.42)
    doc = Doc(W, H, ground)
    for q in ("Shadow", "Bricks"):
        doc.layer(q)
    _awake(doc, "Shadow", film)
    wide = m / {"few": 11.0, "many": 24.0}.get(many, 16.0)                    # a brick from its inner to its outer rim: two studs
    fold = dice.choice([6, 8, 8, 10])
    cx, cy = W / 2, H / 2
    now = film.now if film.live else 0.35
    rings = int(math.hypot(W, H) / 2 / wide) + 1
    a_ = [dice.choice([1, 1, 2]) for _ in range(rings + 1)]
    plan = [dice.randrange(3) for _ in range(rings + 1)]
    for r in range(rings, 0, -1):
        r0, r1 = r * wide - 0.46 * wide, r * wide + 0.46 * wide
        if r1 < 0:
            continue
        count = max(fold, round(TAU * r * wide / (1.95 * wide) / fold) * fold)    # as many bricks as go round, about two studs by four
        way = 1 if r % 2 else -1
        turn = TAU / fold * way * now * a_[r] * max(1, round(anim.seconds() / 5)) + (0.5 * TAU / count if r % 2 else 0)
        pulse = 0.5 + 0.5 * math.sin(TAU * now * max(1, round(anim.seconds() / 2)) - r * 0.75) if film.live else 0.5 + 0.5 * math.sin(r * 0.75)
        lift = wide * (0.05 + 0.10 * pulse)
        base = order[r % n]
        two = order[(r + 1 + n // 2) % n]
        for i in range(count):
            t0, t1 = turn + TAU * i / count, turn + TAU * (i + 1) / count
            e = 0.030 * wide / r1
            t0, t1 = t0 + e, t1 - e
            x, y = cx + (r0 + r1) / 2 * math.cos((t0 + t1) / 2), cy + (r0 + r1) / 2 * math.sin((t0 + t1) / 2)
            if not (-wide * 1.6 < x < W + wide * 1.6 and -wide * 1.6 < y < H + wide * 1.6):
                continue
            place = i % (count // fold)
            c = base if plan[r] == 0 else (base if place % 2 == 0 else two) if plan[r] == 1 else (two if place == 0 else base)
            c = c if place != (count // fold) // 2 or plan[r] == 0 else mix(c, "#FFFFFF", 0.35)
            steps = 5 if r < 4 else 3
            arc = lambda rr, dx=0.0, dy=0.0, t0=t0, t1=t1, steps=steps: [(cx + dx + rr * math.cos(t0 + (t1 - t0) * k / steps), cy + dy + rr * math.sin(t0 + (t1 - t0) * k / steps)) for k in range(steps + 1)]
            body = lambda dx, dy, g=0.0: arc(r1 - g, dx, dy) + arc(r0 + g, dx, dy)[::-1]
            doc.add("Shadow", Shape(polygon(body(lift * 0.7, lift * 1.6)), fill=shade(ground, -0.35)))
            doc.add("Bricks", Shape(polygon(body(0, lift * 0.6)), fill=shade(c, -0.26), stroke=shade(c, -0.26), width=lift * 0.5, join="round"))
            doc.add("Bricks", Shape(polygon(body(0, 0)), fill=c, stroke=shade(c, 0.16), width=wide * 0.022, join="round"))
            across = 4 if (t1 - t0) * r * wide > 1.5 * wide else 3 if (t1 - t0) * r * wide > 1.1 * wide else 2
            for rr in (r0 + 0.25 * (r1 - r0), r0 + 0.75 * (r1 - r0)):
                for k in range(across):
                    t = t0 + (t1 - t0) * (k + 0.5) / across
                    x, y, q = cx + rr * math.cos(t), cy + rr * math.sin(t), min(0.135 * wide, 0.33 * rr * (t1 - t0) / across)
                    dot = lambda q, dx, dy, x=x, y=y: smooth_closed([(x + dx + q * math.cos(TAU * j / 10), y + dy + q * math.sin(TAU * j / 10)) for j in range(10)])
                    doc.add("Bricks", Shape(dot(q, wide * 0.018, wide * 0.040), fill=shade(c, -0.24)))
                    doc.add("Bricks", Shape(dot(q, 0, 0), fill=shade(c, 0.16)))
                    doc.add("Bricks", Shape(dot(q * 0.80, 0, wide * 0.008), fill=shade(c, 0.05)))
    q = 0.50 * wide
    c = order[0]
    for dy, col, k in ((0.13, shade(c, -0.3), 1.0), (0, c, 1.0), (0.05, shade(c, -0.22), 0.50), (0, shade(c, 0.12), 0.50)):
        doc.add("Bricks", Shape(smooth_closed([(cx + q * k * math.cos(TAU * j / 20), cy + dy * wide + q * k * math.sin(TAU * j / 20)) for j in range(20)]), fill=col))
    title = f"Spinning Rings of Toy Bricks in {name} Colors, Hypnotic Building Block Mandala, Kaleidoscope Pop Art Background"
    return doc, _say("brick_rings", "Toy Brick Mandala", title, ["Toy Brick Mandala", "Spinning Brick Rings", "Hypnotic Block Circles"], "Rings of toy bricks that turn against each other.", ["mandala", "rings", "circles", "kaleidoscope", "hypnotic", "spinning", "radial", "geometric", "pattern", "psychedelic", "background", "target"], order[:6], ground)


# ------------------------------------------------------------------ a vortex
def brick_vortex(rng, W, H, pal=None):
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("neon", "candy", "classic", "ocean"))
    use = lively(rng, cols, bg)
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    _back(doc, rng, film, bg, use, W, H, ["plain", "plain", "nebula", "rays", "swirl", "rings"])
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    N = {"few": 150, "many": 420}.get(many, 270)
    arms = dice.choice([2, 3, 3, 4, 5])
    order = dice.sample(use, len(use))
    now = film.now if film.live else dice.random()
    laps = max(1, round(anim.seconds() / 4))
    R = math.hypot(W, H) * 0.56
    way = dice.choice([-1, 1])
    flat = dice.uniform(0.62, 0.80)
    turns = dice.uniform(0.9, 1.4)
    big = m * {"few": 0.030, "many": 0.018}.get(many, 0.0225)
    things = []
    for i in range(N):
        g = random.Random(i * 7919 + arms)
        q = (g.random() + now * laps) % 1.0                                   # 0 far out, 1 swallowed
        far = (1 - q) ** 1.45
        arm = i % arms
        a = way * (TAU * arm / arms + TAU * turns * q ** 1.6 * 1.35) + g.gauss(0, 0.20) * (0.35 + far)
        r = R * (0.055 + 0.945 * far)
        lift = 0.055 * R * math.sin(TAU * g.random()) * far
        X, Y = W / 2 + r * math.cos(a), H / 2 + r * math.sin(a) * flat - lift
        s = big * (0.22 + 1.05 * far ** 0.75) * min(1.0, 12 * (1 - q)) * min(1.0, 14 * q + 0.05) * g.uniform(0.75, 1.25)
        if s < big * 0.03 or not (-3 * s < X < W + 3 * s and -3 * s < Y < H + 3 * s):
            continue
        c = order[(arm + (1 if g.random() < 0.18 else 0)) % len(order)]
        c = mix(c, bg, 0.30 * q ** 3)
        things.append((far * 10 + math.sin(a) * 0.4, 10 + i, "Letters", X, Y, s, (c, g.choice([(1, 1), (1, 2), (2, 2), (2, 4), (2, 3), (2, 1), (4, 2)]), g.choice([BRICK, BRICK, PLATE]), s < big * 0.4)))
    heart = dice.choice(order)

    def core():                                                               # what they fall into: a ball of bricks that beats
        vox, L = {}, 7.0 + (0.7 if film.live and film.n % 4 < 2 else 0.0)
        a = int(L) + 1
        for x in range(-a, a + 1):
            for y in range(-a, a + 1):
                for z in range(-int(L / PLATE) - 1, int(L / PLATE) + 2):
                    if x * x + y * y + (z * PLATE) ** 2 < L * L:
                        k = (math.atan2(y, x) / TAU * 4 + z * 0.045 + (now * 2 if film.live else 0)) % 1.0
                        vox[x + a, y + a, z + 24] = heart if k < 0.5 else order[(order.index(heart) + 1) % len(order)]
        return vox, (a + 0.5, a + 0.5, 24 * PLATE)
    things.append((1.0, 1, "Letters", W / 2, H / 2, R * 0.052 / 7.0, core))
    _lay(doc, film, things)
    _parts(doc, film, W, H, [(W / 2, H / 2, R * 0.05, 1)])
    title = f"Vortex of Toy Bricks in {name} Colors, Building Blocks Spiraling Into the Center, Dynamic 3D Galaxy Swirl Background"
    return doc, _say("brick_vortex", "Toy Brick Vortex", title, ["Toy Brick Vortex", "Spiral of Building Blocks", "Brick Galaxy Swirl"], "Loose toy bricks that spiral into the middle.", ["vortex", "spiral", "swirl", "galaxy", "whirlpool", "motion", "dynamic", "explosion", "energy", "scattered", "background", "3d"], use[:6], bg)


# ------------------------------------------------------------------ to the beat
def brick_beat(rng, W, H, pal=None):
    name, film, order, dice, doc, at, s, places = _board(rng, W, H, pal, {"few": 26.0, "some": 36.0, "many": 50.0}, ("neon", "candy", "classic", "retro"))
    n = len(order)
    ground = mix(order[0], "#0B0A1E", 0.72)
    doc.background = ground
    P, now = 3, film.now if film.live else dice.random()
    beats = max(1, round(anim.seconds() * 2))                                 # two to the second
    hit = lambda q, k=5.0: math.exp(-((q % 1.0) * k))                         # loud at once, then it dies away
    seed = dice.randrange(10 ** 6)
    plan = dice.choice(["level", "level", "band"])
    cells = {}
    for u, v in places:
        a, b, x, y = u // P, v // P, u % P, v % P
        if x == P - 1 or y == P - 1:
            cells[u, v] = (0.0, ground if (u + v) % 2 else shade(ground, 0.06), (u, v))
            continue
        g = random.Random(f"{seed} {a} {b}")
        t = now * beats
        far = math.hypot(a, b)
        h = 0.5 + 2.6 * hit(t - 0.045 * far, 3.6) * (0.55 + 0.45 * math.cos(far * 0.8)) + 2.2 * hit(t / 2 + g.random() * 0.5, 3.0) * g.random() + 0.9 * (0.5 + 0.5 * math.sin(a * 0.7 + b * 0.5 + TAU * now))
        k = max(1, min(9, round(h * 1.5)))
        c = order[min(n - 1, int(k / 9.5 * n))] if plan == "level" else order[(a + b) % n]
        cells[u, v] = (PLATE * 2 * k, c, (a, b))
    _floor(doc, "Bricks", at, cells, places)
    title = f"Dancing Bars of Toy Bricks in {name} Colors, Isometric 3D Music Equalizer Built From Building Blocks, Party Beat Background"
    return doc, _say("brick_beat", "Toy Brick Equalizer", title, ["Toy Brick Equalizer", "Dancing Brick Bars", "3D Block Sound Waves"], "Bars of toy bricks that bounce to a beat like an equalizer.", ["music", "equalizer", "beat", "sound", "dance", "party", "audio", "disco", "bars", "rhythm", "isometric", "background"], order[:6], ground)


# ------------------------------------------------------------------ a board that flips
def _shown(kind, a, b, order):
    """What colour a picture has at (a, b), each from -1 to 1 and upwards; None: the ground."""
    n = len(order)
    r, t = math.hypot(a, b), math.atan2(a, b)
    if kind == "heart":
        q = (a * 1.12) ** 2 + (b * 1.12 + 0.10 - 0.62 * math.sqrt(abs(a * 1.12))) ** 2
        return order[0] if q < 0.50 else order[1 % n] if q < 0.80 else None
    if kind == "star":
        f = abs((t / TAU * 5 + 0.5) % 1 - 0.5) * 2
        q = r / (0.44 / (0.44 + 0.56 * f))
        return order[1 % n] if q < 0.55 else order[2 % n] if q < 0.98 else None
    if kind == "smile":
        if r > 0.90:
            return None
        if math.hypot((a - 0.30) * 1.3, b - 0.24) < 0.17 or math.hypot((a + 0.30) * 1.3, b - 0.24) < 0.17 or abs(math.hypot(a, b + 0.02) - 0.54) < 0.085 and b < -0.14:
            return "#24262D"
        return "#FFC21E"
    if kind == "bolt":
        P = [(0.18, 0.95), (-0.52, -0.10), (-0.05, -0.10), (-0.22, -0.95), (0.52, 0.20), (0.05, 0.20), (0.48, 0.95)]
        hit = False
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            if (y0 > b) != (y1 > b) and a < (x1 - x0) * (b - y0) / (y1 - y0) + x0:
                hit = not hit
        return order[2 % n] if hit else None
    if kind == "flower":
        return "#FFC21E" if r < 0.27 else order[(3 if int((t / TAU * 6 + 6.5)) % 2 else 1) % n] if r < 0.52 + 0.40 * abs(math.cos(t * 3)) else None
    if kind == "rainbow":
        q = math.hypot(a, b + 0.55)
        return order[int((q - 0.45) / 0.70 * 5) % n] if 0.45 < q < 1.15 and b > -0.55 else "#FFFFFF" if b <= -0.40 and b > -0.75 and abs(abs(a) - 0.78) < 0.30 else None
    if kind == "rings":
        return order[int(r * 5.0) % n] if r < 1.0 else None
    q = abs(a) + abs(b)                                                       # a gem of squares
    return order[int(q * 4.4) % n] if q < 1.0 else None


def brick_flip(rng, W, H, pal=None):
    name, bg, film, order, dice = _set(rng, W, H, pal, ("candy", "classic", "neon", "retro"))
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    what = _pick("brk_show", rng.choice(["mixed", "mixed", "love", "fun"]))
    menu = {"love": ["heart", "flower", "rainbow", "gem", "heart"], "fun": ["smile", "star", "bolt", "rings"]}.get(what, ["heart", "star", "smile", "bolt", "flower", "rainbow", "rings", "gem"])
    m = min(W, H)
    rows = {"few": 20, "many": 40}.get(many, 28)
    s = m / rows
    dark = dice.random() < 0.5
    grounds = [mix(c, "#0B0A1E", 0.62) if dark else mix(c, "#FFFFFF", 0.72) for c in order]
    show = dice.sample(menu, min(len(menu), 4 if anim.seconds() > 3 else 2))
    doc = Doc(W, H, mix(order[0], "#0B0A1E", 0.80))
    doc.layer("Bricks")
    _awake(doc, "Bricks", film)
    N = len(show)
    now = film.now * N if film.live else 0.62 + dice.randrange(N)
    A, B = math.ceil(W / s / 2) + 1, math.ceil(H / s / 2) + 1
    tiles = max(1, round(W / H - 0.35)) if W > H else 1                       # side by side on a wide page
    ease = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, q)))
    way = dice.choice(["side", "ring", "slant"])
    for j in range(-B, B):
        for i in range(-A, A):
            x, y = W / 2 + (i + 0.5) * s, H / 2 + (j + 0.5) * s
            late = {"side": (i + A) / (2 * A), "ring": math.hypot(x - W / 2, y - H / 2) / math.hypot(W, H) * 2}.get(way, (i + j + A + B) / (2 * (A + B)))
            q = now - 0.42 * late
            k, f = math.floor(q), ease((q % 1.0) / 0.13)                      # it flips at the start of each turn, then it stays
            old, new = show[(k - 1) % N], show[k % N]
            step = min(W / tiles, H * 1.0)
            u = ((x - W / 2 + tiles * step / 2) % step) / step * 2 - 1 if abs(x - W / 2) < tiles * step / 2 else 9.0
            v = -(y - H / 2) / (H / 2)
            fit = min(1.0, step / H)
            a, b = u * step / H / fit * 1.10 if u < 9 else 9.0, v / fit * 1.10
            pic = new if f > 0.5 else old
            c = _shown(pic, a, b, order) if u < 9 else None
            i_ = show.index(pic)
            c = c or shade(grounds[(i_ + 1) % len(grounds)], 0.05 if (i + j) % 2 else -0.02)
            w = max(0.06, abs(math.cos(math.pi * f)))
            up = math.sin(math.pi * f) * 0.10 * s
            e = 0.475 * s
            box = lambda dx, dy, k=1.0: polygon([(x + p * e * k * w + dx, y + o * e * k + dy) for p, o in ((-1, -0.90), (-0.90, -1), (0.90, -1), (1, -0.90), (1, 0.90), (0.90, 1), (-0.90, 1), (-1, 0.90))])
            doc.add("Bricks", Shape(box(0.02 * s + up * 0.5, 0.05 * s + up), fill=shade(doc.background, -0.4)))
            doc.add("Bricks", Shape(box(0, -up), fill=shade(c, 0.13)))
            doc.add("Bricks", Shape(box(0.012 * s * w, 0.018 * s - up, 0.965), fill=c))
            dot = lambda r, dx, dy: smooth_closed([(x + dx + r * s * w * math.cos(TAU * t / 10), y + dy - up + r * s * math.sin(TAU * t / 10)) for t in range(10)])
            doc.add("Bricks", Shape(dot(0.31, 0.02 * s, 0.045 * s), fill=shade(c, -0.24)))
            doc.add("Bricks", Shape(dot(0.31, 0, 0), fill=shade(c, 0.17)))
            doc.add("Bricks", Shape(dot(0.265, 0.004 * s, 0.012 * s), fill=shade(c, 0.05)))
    called = {"heart": "Heart", "star": "Star", "smile": "Smiley", "bolt": "Lightning Bolt", "flower": "Flower", "rainbow": "Rainbow", "rings": "Target", "gem": "Diamond"}[show[int(0.62 + math.floor(now)) % N if not film.live else 0]]
    title = f"{called} Mosaic of Toy Brick Studs in {name} Colors, Pixel Art Picture From Round Plates, Playful Retro Pop Art Background"
    return doc, _say("brick_flip", f"Toy Brick {called} Mosaic", title, [f"Toy Brick {called} Mosaic", "Brick Pixel Art", "Studded Mosaic Picture"], "A picture laid from small studded plates.", ["mosaic", "pixel art", "studs", "retro", "pop art", "picture", "emoji", "8 bit", "game", "background", *called.lower().split()], order[:6], doc.background)


# ------------------------------------------------------------------ stairs without end
def brick_hop(rng, W, H, pal=None):
    name, bg, film, order, dice = _set(rng, W, H, pal)
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    n, m = len(order), min(W, H)
    s = m / {"few": 25.0, "many": 52.0}.get(many, 36.0)
    D, T = 4, BRICK * 2                                                       # a step: how deep, how high
    now = film.now if film.live else dice.random()
    doc = Doc(W, H, shade(order[0], -0.4))
    doc.layer("Bricks")
    _awake(doc, "Bricks", film)
    laps = max(1, round(anim.seconds() / 5))
    go = -now * laps * n                                                      # so many steps have come up
    base = _page(W, H, s)
    at = lambda u, v, z: base(u, v + (go - math.floor(go)) * D, z - (go - math.floor(go)) * T)
    first = math.floor(go)                                                    # (whole steps are only another colour)
    cells, where = {}, []
    K = int((W / iso.C30 + 2 * H) / s / 2) + 8
    seed = dice.randrange(10 ** 6)
    strip = 8
    for u in range(-K, K):
        for v in range(-K, K):
            step = v // D
            z = -step * T
            x, y = at(u + 0.5, v + 0.5, z)
            if not (-3 * s < x < W + 3 * s and -4 * s < y < H + 6 * s):
                continue
            k = (step - first) % n
            c = order[k]
            if (u // strip) % 2:
                c = order[(k + n // 2) % n] if n > 3 else mix(c, "#FFFFFF", 0.35)
            cells[u, v] = (z, c, (u // 4, v // 2) if v // 2 % 2 == 0 else ((u + 2) // 4, v // 2, 1))
            where.append((u, v))
    where.sort(key=lambda q: (q[0] + q[1], q[0]))
    _floor(doc, "Bricks", at, cells, where)
    # Bricks that hop down. Everything is counted on the stairs themselves: a brick stands on a step and rides up with it, crouches, jumps off from there
    # and comes down on the next one. In a loop they take as many steps as have come up (and a few more, when the stairs are slow): so it closes.
    gap, rest = 3, 0.46
    hops = laps * n + (gap if n < 5 else 0)
    ease = lambda q: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, q)))
    jump = []
    for lane in range(-2 * K // strip - 1, 2 * K // strip + 2):
        g = random.Random(f"{seed} {lane}")
        first_, tone = g.random() * gap, "#FFFFFF" if lane % 3 == 0 else order[(lane * 2 + 1) % n]
        for e in range(-26, 27):
            t = now * hops + first_
            k = math.floor(t)
            f = t - k
            stands = e * gap + k                                              # the step it stands on, or has jumped from
            if f < rest:                                                      # it has landed: pressed flat, up again, then down to jump
                q, down = f / rest, 0.0
                flat = 1.0 - 0.30 * math.exp(-q * 6.0) - 0.20 * ease((q - 0.62) / 0.38)
            else:
                q = (f - rest) / (1 - rest)
                down, flat = q, 1.0 + 0.10 * math.sin(math.pi * q)
            where_ = stands + down + go                                       # on the page: the stairs have come up by go
            jump.append((lane * strip // 2 + 1, where_ * D + D / 2 - 1, -where_ * T + 4 * 2.9 * down * (1 - down), flat, tone, stands, down))
    for u, v, z, flat, c, stands, down in sorted(jump, key=lambda q: q[0] + q[1]):
        x, y = base(u + 1, v + 1, z)
        if not (-4 * s < x < W + 4 * s and -5 * s < y < H + 5 * s):
            continue
        step = stands + (1 if down > 0.5 else 0)                              # its shadow lies on the step it leaves, then on the one it comes down on
        k = step % n
        under = order[k]
        if (u // strip) % 2:
            under = order[(k + n // 2) % n] if n > 3 else mix(under, "#FFFFFF", 0.35)
        low = -(step + go) * T
        v0 = (step + go) * D + D / 2 - 1
        dark = shade(under, -0.34 if down == 0 else -0.24)
        out = 0.38 if down == 0 else 0.0
        doc.add("Bricks", Shape(polygon([base(*q, low) for q in ((u - out, v0), (u + 2, v0), (u + 2, v0 + 2 + out), (u - out, v0 + 2 + out))]), fill=dark))
        if down:
            for a, b in ((0.5, 0.5), (1.5, 0.5), (0.5, 1.5), (1.5, 1.5)):
                stud(doc, "Bricks", u + a, v0 + b, low, dark, base, glint=False)
        h, w = BRICK * 1.35 * flat, 0.55 * (1 - flat)
        prism(doc, "Bricks", [(u - w, v - w), (u + 2 + w, v - w), (u + 2 + w, v + 2 + w), (u - w, v + 2 + w)], z, h, c, base)
        for a, b in ((0.5, 0.5), (1.5, 0.5), (0.5, 1.5), (1.5, 1.5)):
            stud(doc, "Bricks", u + 1 + (a - 1) * (1 + w), v + 1 + (b - 1) * (1 + w), z + h, c, base)
    title = f"Endless Stairs Built From Toy Bricks in {name} Colors, Hopping Building Blocks, Isometric 3D Optical Illusion Background"
    return doc, _say("brick_hop", "Endless Brick Stairs", title, ["Endless Brick Stairs", "Hopping Toy Bricks", "Isometric Block Staircase"], "Toy bricks that hop down stairs which never end.", ["stairs", "staircase", "steps", "endless", "optical illusion", "isometric", "growth", "progress", "career", "climb", "background", "playful"], order[:6], doc.background)


STYLES = {"brick_tunnel": "A flight through a toy brick tunnel", "brick_rings": "Rings of toy bricks that turn", "brick_vortex": "Toy bricks that spiral into the middle",
          "brick_beat": "Toy brick bars that bounce to a beat", "brick_flip": "A toy brick board that flips from picture to picture", "brick_hop": "Toy bricks that hop down endless stairs"}
GENERATORS = {"brick_tunnel": brick_tunnel, "brick_rings": brick_rings, "brick_vortex": brick_vortex, "brick_beat": brick_beat, "brick_flip": brick_flip, "brick_hop": brick_hop}
_BEHIND = ("brk_scene", "Background", {**_ANY, "plain": "Plain", "studs": "A studded plate", "rays": "Rays", "swirl": "Swirl", "rings": "Rings", "nebula": "Space"})
OPTIONS = (
    (("brick_tunnel",), [("brk_sides", "The tunnel", {**_ANY, **SIDES}), ("brk_run2", "Colored in", {**_ANY, **RUNS}), FILM, _COLORS]),
    (("brick_rings", "brick_beat", "brick_hop"), [_SOME, FILM, _COLORS]),
    (("brick_vortex",), [_SOME, _BEHIND, FILM, _COLORS, _BACK, _TONE]),
    (("brick_flip",), [("brk_show", "Pictures", {**_ANY, **SHOWS}), _SOME, FILM, _COLORS]),
)
