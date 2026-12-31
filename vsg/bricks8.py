"""The field of bricks and the falling bricks, made anew.
  waves - a page of real bricks: courses of 2 x 4 laid in bond, plates, or towers. Every step is a whole brick or a whole plate high, in videos as well,
          where the field is built anew for every picture, as somebody would do it by hand.
  rain  - falling bricks in many layers, from tiny ones far away, that fade into the page, to a few huge ones right before us."""
import math
import random

from . import anim, glide, iso, params
from .bricks import BRICK, PLATE, _apart, _colors, _merge, _pick, _ramp_of, _say, Build, Kit
from .core import Doc, mix, shade
from .glide import ONLY

TAU = math.tau
RISES = {"bricks": "Real bricks, a whole brick high", "plates": "Flat plates, finer steps", "towers": "Towers of bricks", "smooth": "Smooth columns (as before)"}
KINDS = {"swell": "Waves", "ripple": "Ripples", "hills": "Hills", "steps": "Pyramids", "spiral": "A whirl", "zigzag": "Zigzag"}
LAYERS = {"few": "3 layers", "some": "5 layers", "many": "8 layers"}
FALLS = {"bricks": "Bricks", "shapes": "Hearts, stars, planets", "mixed": "Bricks and shapes"}


def _bond(z, u, v):
    """Which 2 x 4 of course z a place belongs to: laid in bond, every other course the other way round, so that no joint lies over a joint."""
    if z % 2:
        u, v = v, u
    row = (v + z // 2 % 2) // 2
    return z % 2, (u + 2 * (row % 2) + (z // 2 % 2)) // 4, row


def _laid(b, plan=None):
    """The courses of a Build laid by that plan and not by chance, so that a field stays as it is where nothing moves."""
    for z, L in b.rows.items():
        groups = {}
        for x, y, dx, dy, c in L:
            for i in range(dx):
                for j in range(dy):
                    groups.setdefault(((plan[x + i, y + j] if plan else _bond(z, x + i, y + j)), c), {})[x + i, y + j] = c
        out = []
        for (_no, c), g in groups.items():
            x0, x1, y0, y1 = min(p[0] for p in g), max(p[0] for p in g) + 1, min(p[1] for p in g), max(p[1] for p in g) + 1
            out += [(x0, y0, x1 - x0, y1 - y0, c)] if len(g) == (x1 - x0) * (y1 - y0) else _merge(g, random.Random(x0 * 7 + y0 * 13 + z))
        b.rows[z] = out
    b.when = {(z, i): 0.5 for z, L in b.rows.items() for i in range(len(L))}
    return b


def _roll(rng):
    """Everything about a field in waves that is left to chance."""
    a, b, ph, q = rng.uniform(0.17, 0.30), rng.uniform(-0.16, 0.24), rng.uniform(0, TAU), rng.uniform(0.12, 0.26)
    cu, cv = rng.uniform(-6, 6), rng.uniform(-6, 6)
    return dict(a=a, b=b, ph=ph, q=q, cu=cu, cv=cv, way=rng.choice([-1, 1]))


def _more(own):
    g = random.Random(own["ph"])
    own.update(no=g.randrange(9999), drops=[(g.uniform(-14, 14), g.uniform(-14, 14), g.uniform(0, TAU)) for _ in range(4)])
    return own


def _lift(kind, own, run):
    """-> height(u, v), -1 ... 1. run(seconds, way): how far on it is."""
    from .bricks9 import MORE_KINDS, lift as more
    a, b, ph, q, cu, cv, way = (own[k] for k in ("a", "b", "ph", "q", "cu", "cv", "way"))
    if kind in MORE_KINDS:
        return lambda u, v: more(kind, u - (cu if kind in ("heart", "star") else 0) * 0.85, v - (cv if kind in ("heart", "star") else 0) * 0.85, run, own)

    def lift(u, v):
        if kind == "ripple":
            return math.cos(math.hypot(u - cu, v - cv) * (a + 0.16) - run(4))
        if kind == "hills":
            return 0.5 * (math.sin(u * a + ph + run(7)) + math.sin(v * (a + 0.04) - ph + run(7, way)))
        if kind == "steps":
            return math.cos(max(abs(u - cu), abs(v - cv)) * 0.34 - run(5))
        if kind == "spiral":
            return math.sin(2 * math.atan2(v - cv, u - cu) + math.hypot(u - cu, v - cv) * 0.34 - run(4))
        if kind == "zigzag":
            k = (u * 0.10 + 0.55 * abs((v * 0.085 + ph) % 2 - 1) + run(5) / TAU) % 1
            return 4 * abs(k - 0.5) - 1
        return 0.70 * math.sin(u * a + v * b + ph + run(5)) + 0.30 * math.sin(v * q - u * 0.09 + ph * 2 + run(8, way))
    return lift


def height_of(kind, rng, film, old=None, smooth=False):
    """The same for another design; old: what this gave before, now without steps in time (for what rides on the field)."""
    own = old.own if old else _more(_roll(rng))
    how = film.glide if smooth else film.round
    f = _lift(kind, own, (lambda secs, w=1: how(secs, w)) if film.live else (lambda secs, w=1: 0.0))
    out = lambda u, v: f(u, v)
    out.own = own
    return out


def waves(rng, W, H, pal=None):
    from . import bricks9 as more
    from .bricks5 import Film
    p = params.get()
    new = p.word_set >= 23
    name, cols, bg = _colors(rng, pal)
    ramp = _ramp_of(rng, cols)
    g = random.Random((getattr(rng, "seed_no", 0) or 0) * 31 + 7)             # (dice of its own: older designs keep theirs)
    kind = _pick("brk_wave", rng.choice(["swell", "swell", "ripple", "hills", "steps", "spiral", "zigzag"]))
    if new and p.brk_wave == "auto" and g.random() < 0.45:
        kind = _pick("brk_wave", g.choice(list(more.MORE_KINDS)))
    how = _pick("brk_rise", rng.choice(["bricks", "bricks", "bricks", "towers", "towers", "plates"]))
    paint = _pick("brk_paint", g.choice(["height"] * 4 + ["foam", "courses", "confetti", "fade", "land", "lava", "night"])) if new else "height"
    extra = _pick("brk_extra", g.choice(["none"] * 4 + ["bricks", "bricks", "balls", "clay", "mixed"])) if new else "none"
    cells = params.cells(27, 12, 46) * rng.choice([0.85, 1.0, 1.0, 1.2])
    s = max(max(W, H) / cells / 1.1, min(W, H) / 38)
    hz = PLATE if how == "plates" else BRICK
    n = max(2, round((rng.choice([4, 5, 6]) if hz == BRICK else rng.choice([9, 11, 13])) * min(1.6, max(0.4, p.variation))))      # so many steps from the lowest to the highest
    if new:
        n = max(2, round(n * {"low": 0.5, "high": 1.7}.get(_pick("brk_high", g.choice(["medium", "medium", "medium", "low", "high"])), 1.0)))
    own = _roll(rng)
    film = Film(rng)
    if new:
        _more(own)
    lift = _lift(kind, own, (lambda secs, w=1: film.round(secs, w)) if film.live else (lambda secs, w=1: 0.0))
    doc = Doc(W, H, ramp[0])
    glide.tell(doc, film.n)
    what = {"swell": "Rolling Waves", "ripple": "Round Ripples", "hills": "Soft Hills", "steps": "Stepped Pyramids", "spiral": "a Whirl", "zigzag": "Zigzag Ridges", "drops": "Crossing Ripples", "bars": "Equalizer Bars", "canyon": "Canyon Terraces",
            "heart": "Spreading Hearts", "star": "Spreading Stars", "weave": "Woven Bumps"}.get(kind, "Rolling Waves")
    kit = Kit(doc, s, W / 2, H / 2 + n * hz * s / 2)
    if not ONLY.get():
        reach = int((W / iso.C30 + 2 * H) / s / 2) + int(n * hz) + 10
        see = {}
        for u in range(-reach, reach):
            for v in range(-reach, reach):
                x, y = kit.at(u + 0.5, v + 0.5, 0)
                if -s * 3.5 < x < W + s * 3.5 and -s * 4 < y < H + s * (n * hz + 4):
                    see[u, v] = 1
        plan = None
        if how == "towers":                                                   # each stands on its own footprint, and is one height
            plan, mid = {}, {}
            for i, (x, y, dx, dy, _c) in enumerate(_merge(see, random.Random(7), 0, [(2, 2), (4, 2), (2, 4), (2, 2), (1, 2), (2, 1), (1, 1)])):
                for e in range(dx):
                    for f in range(dy):
                        plan[x + e, y + f], mid[x + e, y + f] = i, (x + dx / 2, y + dy / 2)
            level = {k: round((lift(*mid[k]) + 1) / 2 * n) for k in see}
        else:
            level = {(u, v): round((lift(u + 0.5, v + 0.5) + 1) / 2 * n) for u, v in see}
        shades = [ramp[min(len(ramp) - 1, int(i / (n + 1) * len(ramp)))] for i in range(n + 1)]
        shades = [shade(c, 0.05 * ((i % 2) - 0.5)) if i and shades[i - 1] == c else c for i, c in enumerate(shades)]      # two courses are never quite the same
        color = more.painter(paint, shades, cols, bg, n, W, s, plan, g.randrange(10 ** 6))
        vox = {(u, v, z): color(u, v, z, k) for (u, v), k in level.items() for z in range(k + 1)}
        lay = _laid(Build(vox, random.Random(1), hz=hz), plan)
        lay.quick = new
        if new and film.live:
            doc.fine = True
        if len(vox) > 9000 and kit.real:
            kit.fine = True
        still = anim._T.set(None)
        try:
            lay.draw(kit, None)
        finally:
            anim._T.reset(still)
    if extra != "none":
        high = _lift(kind, own, (lambda secs, w=1: film.glide(secs, w)) if film.live else (lambda secs, w=1: 0.0))
        still = anim._T.set(None)
        try:
            more.riders(doc, film, extra, random.Random(own["no"]), cols, bg, W, H, s, kit, lambda u, v: (high(u, v) + 1) / 2 * n * hz + hz)
        finally:
            anim._T.reset(still)
    of = {"bricks": "Stacked Bricks", "plates": "Flat Plates", "towers": "Brick Towers"}.get(how, "Stacked Bricks")
    title = f"{name} Toy Brick Field in {what}, {of} in Real Steps, Isometric 3D Building Block Pattern With Round Studs, Playful Abstract Background"
    return doc, _say("brick_waves", "Field of Toy Bricks", title, [f"{name} Brick Waves", "Building Block Background", f"Toy Bricks in {what}"], f"A page full of toy bricks stacked in {what.lower()}, every step a whole {'plate' if how == 'plates' else 'brick'} high.",
                     ["waves", "isometric", "background", "abstract", "pattern", "stacked", "steps", "construction", what.lower()], ramp, doc.background)


# ------------------------------------------------------------------ falling bricks
SIZES = [(2, 4), (4, 2), (2, 4), (4, 2), (2, 2), (2, 3), (3, 2), (1, 2), (2, 1), (1, 4), (4, 1), (1, 1)]


def brick(doc, film, a, b, h, c, X, Y, stud, no, part, simple=False):
    """One loose brick with its middle at (X, Y)."""
    layer = f"Thing {no}" if film.live else part
    if film.live:
        doc.fine = True
        glide.tell(doc, film.n if part != "Rain" else 0, layer, X, Y, stud, part)
    px, py = iso.P(a / 2, b / 2, h / 2)
    kit = Kit(doc, stud, X - px * stud, Y - py * stud, layer)
    if simple:                                                                # far away nobody sees more than this
        kit.real = False
        kit.box(0, 0, 0, a, b, h, c)
        for u in range(a):
            for v in range(b):
                x, y = kit.at(u + 0.5, v + 0.5, h)
                kit.stud(u + 0.5, v + 0.5, h, c, shadow=False)
        return
    B = Build({(u, v, 0): c for u in range(a) for v in range(b)}, random.Random(1), hz=h)
    B.on_table = False
    B.rows = {0: [(0, 0, a, b, c)]}
    B.when = {(0, 0): 0.5}
    B.draw(kit, None)


def layers(n, low=0.17, high=2.7):
    """[(how large its bricks are, 0 far .. 1 near)] of n layers, far ones first."""
    return [(low * (high / low) ** (i / (n - 1)), i / (n - 1)) for i in range(n)]


def rain(rng, W, H, pal=None):
    from .bricks5 import Film, _soft
    from .bricks7 import _ball
    p = params.get()
    name, cols, bg = _colors(rng, pal)
    use = _apart(cols, bg, 0.12)
    n = {"few": 3, "some": 5, "many": 8}.get(_pick("brk_layers", rng.choice(["some", "many", "many"])), 8)
    falls = _pick("brk_fall", rng.choice(["bricks", "bricks", "bricks", "mixed", "shapes"]))
    film = Film(rng)
    film.fall()
    doc = Doc(W, H, bg)
    if film.live:
        glide.tell(doc, 0)                                                    # (nothing changes its shape: all is drawn once for the whole video)
    m = min(W, H)
    s0 = m / 34 * p.scale
    many = params.count(100, 15, 400) / 100
    things, no = [], 0
    L = layers(n)
    for i, (q, d) in enumerate(L):
        stud = s0 * q
        size = 4.4 * stud                                                     # about how wide a brick is
        cover = 0.10 + 0.05 * (1 - abs(2 * d - 1)) if d < 0.95 else 0.05      # how much of the page this layer fills
        cover *= {"shapes": 0.55, "mixed": 0.8}.get(falls, 1.0) if d >= 0.3 else 1.0
        count = max(2, min(130, round(cover * many * W * H / (size * size * 0.42) * (5 / n) ** 0.5)))
        edge = size * 1.1
        tall, wide = H + 2 * edge, W + 2 * edge
        fade = 0.74 * (1 - d) ** 1.25                                         # the farther off, the more of the page is in its colour
        speed = max(1, round(anim.seconds() * (0.045 + 0.30 * d ** 1.4))) if film.live else 0
        put = []
        for _ in range(count):
            a, b = rng.choice(SIZES)
            x, y = max(((rng.uniform(0, wide), rng.uniform(0, tall)) for _k in range(12 if d < 0.95 else 30)),
                       key=lambda g: min((math.hypot(g[0] - u, min(abs(g[1] - v), tall - abs(g[1] - v))) for u, v in put), default=0) + (0 if d < 0.95 else 1.4 * abs(g[0] - wide / 2)))
            put.append((x, y))
            c, ph, h = rng.choice(use), rng.random(), rng.choice([BRICK, BRICK, BRICK, PLATE])
            shape = d >= 0.3 and (falls == "shapes" and rng.random() < 0.8 or falls == "mixed" and rng.random() < 0.3)
            what = rng.choice(["hearts", "stars", "planets", "blobs"]) if shape else None
            own = _soft(rng) if what == "blobs" else rng.choice([g for g in use if g != c] or [shade(c, 0.4)])
            Y = (y + (film.now * speed * tall if film.live else 0.0)) % tall - edge
            X = x - edge + size * 0.10 * math.sin(film.glide(5, 1, ph))
            things.append((i, no, X, Y, stud, mix(c, bg, fade), d, a, b, h, what, own if not isinstance(own, str) else mix(own, bg, fade), ph))
            no += 1
    still = anim._T.set(None)
    try:
        for _i, k, X, Y, stud, c, d, a, b, h, what, own, ph in things:
            if ONLY.get():
                glide.tell(doc, 0, f"Thing {k}", X, Y, stud, "Rain")
                continue
            if what is None:
                brick(doc, film, a, b, h, c, X, Y, stud, k, "Rain", d < 0.3)
                continue
            film.dice = random.Random(k)
            vox, mid = _ball(what, film, 3.6 if d < 0.5 else 5.0, c, use, own, ph, ph * TAU)
            z = stud * (0.75 if d < 0.5 else 0.55)
            if vox:
                B = Build(vox, film.dice, hz=PLATE)
                B.on_table = False
                layer = f"Thing {k}" if film.live else "Rain"
                if film.live:
                    doc.fine = True
                    glide.tell(doc, 0, layer, X, Y, stud, "Rain")
                px, py = iso.P(*mid)
                B.draw(Kit(doc, z, X - px * z, Y - py * z, layer), None)
    finally:
        anim._T.reset(still)
    thing = {"shapes": "Toy Brick Hearts, Stars and Planets", "mixed": "Toy Bricks, Hearts and Stars"}.get(falls, "Toy Bricks")
    title = f"Falling {name} {thing} in Many Layers, Loose 3D Building Blocks With Depth From Far to Near, Playful Isometric Kids Background"
    return doc, _say("brick_rain", "Falling Toy Bricks", title, [f"{name} Falling Bricks", "Falling Building Blocks", "Raining Toy Bricks"], "Loose toy bricks in the air, tiny ones far away and huge ones close by.",
                     ["falling", "scattered", "isometric", "background", "confetti", "depth", "layers", "childhood", "playroom", "kindergarten"], use[:6], bg)
