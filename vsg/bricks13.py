"""Toys cut clean: glossy balloons that carry brick letters, and designs of toy bricks that need no word.
brick_balloons - (from 1.324; the one before is in bricks12.py)
brick_afloat   - rings, stars, hearts, springs, bolts ... of bricks that float together
brick_twist    - towers of turned plates that twist and wave
brick_gears    - toy gears that turn each other on a studded board
brick_layers   - a block of coloured layers cut open: hills, craters, spirals
brick_tiles    - patterns laid from flat tiles that turn round"""
import math
import random

import numpy as np

from . import anim, iso, params
from .bricks import BRICK, PLATE, _ANY, _BACK, _COLORS, _TONE, _colors, _pick, _say, Build, Kit
from .bricks10 import FACES, FILM, _SPARK, _back, _lay, _parts, _start, _thin, _word
from .bricks11 import _awake, _titled
from .bricks5 import Film
from .bricks7 import FINE, _far, _letter
from .core import Doc, Shape, luminance, mix, polygon, shade, smooth_closed

TAU = math.tau
LIFTS = {"party": "Party balloons", "bunch": "A bunch for every letter", "hearts": "Heart balloons", "air": "Hot air balloons"}
SKIES = {"day": "Blue sky", "sunset": "Sunset", "night": "Night", "pink": "Pink sky", "set": "The colors of the set"}
SOLIDS = {"mixed": "All sorts", "round": "Rings, balls and springs", "love": "Hearts and stars", "sharp": "Bolts, arrows and crosses", "geo": "Cubes, pyramids and gems"}
PAINTS = {"mixed": "A mix", "plain": "One color each", "bands": "Rainbow layers", "core": "Another color inside"}
PLATES = {"mixed": "A mix", "square": "Square", "hex": "Six-sided", "tri": "Three-sided", "star": "Star", "flower": "Flower", "heart": "Heart", "gear": "Cogs"}
TOWERS = {"one": "One large one", "few": "A few", "field": "A field of them"}
GROWN = {"straight": "Straight", "vase": "Like a vase", "ball": "Like a ball", "cone": "Like a cone", "waist": "Narrow in the middle"}
CUTS = {"hills": "Hills", "crater": "A crater", "spiral": "A spiral", "rings": "Ripples", "canyon": "A canyon", "heart": "A heart", "steps": "Steps"}
LAID = {"quarter": "Quarter rounds", "mixed": "All sorts", "round": "Rounds and rings", "tri": "Triangles", "arcs": "Arcs that join up"}
FOLDS = {"star": "Like a kaleidoscope", "mirror": "Mirrored", "repeat": "Repeated", "free": "At random"}
BOARDS = {"studs": "With studs", "plain": "Smooth"}

LIVELY = (["#FF3B5C", "#FFB800", "#00B8D9", "#7B4DFF", "#2ECC71"], ["#FF6B35", "#FFD23F", "#0EAD69", "#3BCEAC", "#EE4266"], ["#F72585", "#7209B7", "#4361EE", "#4CC9F0", "#FFBE0B"], ["#E63946", "#F4A261", "#2A9D8F", "#457B9D", "#FFD166"], ["#FF5DA2", "#FFC857", "#19C3B2", "#5B8DEF", "#9B5DE5"])


pure = lambda: params.get().word_set >= 32                                    # nothing but bricks (designs made before keep their balloons and eyes)


def chosen():
    """Has the user picked colours?"""
    p = params.get()
    return p.custom_palette or bool(p.picks) or p.brk_colors != "auto"


def lively(rng, cols, bg):
    """Without what is muddy; when little is left, a set that is bright all through."""
    if chosen():
        return cols

    def good(c):
        r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
        return max(r, g, b) > 150 and max(r, g, b) - min(r, g, b) > 70 and _far(c, bg) > 130
    L = [c for c in cols if good(c)]
    if len(L) < 4:
        L = [c for c in rng.choice(LIVELY) if _far(c, bg) > 130]
    return L if len(L) > 1 else L + ["#FFFFFF" if luminance(bg) < 0.5 else "#24262D"]


def clean(film, q, kind, tall, seed, c, edge=None, deep=3, paint=None):
    """A letter of bricks cut straight, front and sides flat, its strokes even on both sides; edge: a colour along its rim in front."""
    A, wide, foot, room = _letter(q, kind, tall, seed)
    high = A.shape[0] / FINE - 2 * room if q.startswith("logo:") else tall

    if float(A.max()) < 1.9:                                                  # strokes too narrow to have an edge
        edge = None

    def make():
        n, m = max(2, round(wide)), max(2, round(high / PLATE))
        x, z = (np.arange(n) + 0.5) * wide / n, (np.arange(m) + 0.5) * high / m
        i = np.clip(((x + room) * FINE).astype(int), 0, A.shape[1] - 1)
        j = np.clip(((z + foot) * FINE).astype(int), 0, A.shape[0] - 1)
        D = A[np.ix_(j, i)]
        on = D > 0.02
        two = shade(c, -0.10 if luminance(c) > 0.03 else 0.1)
        vox = {}
        for b, a in np.argwhere(on):
            front = c if edge is None or D[b, a] > 1.0 else edge
            if paint:
                front = paint(a, b, D[b, a], front)
            for d in range(deep):
                vox[int(a), d, int(b)] = front if d == deep - 1 else two if edge is None and not paint else c
        return vox, (n / 2, deep / 2, m * PLATE / 2)
    return make


def rim(c):
    """An edge in front is white; what is pale itself goes without."""
    return "#FFFFFF" if luminance(c) < 0.50 else None


def width(q, kind, tall, seed=0):
    return _letter(q, kind, tall, seed)[1]


# ------------------------------------------------------------------ solids with true edges, in the brick view
def side(c, nu, nv):
    """The tone of an upright face that looks to (nu, nv): light comes from the left."""
    t = (nu - nv) / max(1e-9, math.hypot(nu, nv)) / math.sqrt(2)
    return shade(c, -0.17 - 0.13 * t)


def prism(doc, layer, R, z, h, c, at, top=None):
    """An upright solid over the outline R [(u, v)], counted against the clock."""
    n = len(R)
    area = sum(R[i][0] * R[(i + 1) % n][1] - R[(i + 1) % n][0] * R[i][1] for i in range(n))
    R = R if area > 0 else R[::-1]
    run, tone, L = [], None, []
    for i in range(n + 1):
        (u0, v0), (u1, v1) = R[i % n], R[(i + 1) % n]
        nu, nv = v1 - v0, u0 - u1
        seen = nu + nv > 1e-6 and i < n
        q = side(c, nu, nv) if seen else None
        if seen and q == tone:
            run.append((u1, v1))
            continue
        if run:
            L.append((tone, run))
        run, tone = ([(u0, v0), (u1, v1)], q) if seen else ([], None)
    L.sort(key=lambda q: min(u + v for u, v in q[1]))
    for q, run in L:
        doc.add(layer, Shape(polygon([at(u, v, z + h) for u, v in run] + [at(u, v, z) for u, v in reversed(run)]), fill=q))
    doc.add(layer, Shape(polygon([at(u, v, z + h) for u, v in R]), fill=top or shade(c, 0.05)))


def disc(at, u, v, z, r, n=14):
    return [at(u + r * math.cos(TAU * i / n), v + r * math.sin(TAU * i / n), z) for i in range(n)]


def stud(doc, layer, u, v, z, c, at, r=0.30, h=0.20, glint=True):
    k = [(-math.pi / 4 + math.pi * i / 8) for i in range(9)]                  # the half of its rim that we see
    P = [(u + r * math.cos(q), v + r * math.sin(q)) for q in k]
    for part, tone in ((P[:5], -0.26), (P[4:], -0.10)):
        doc.add(layer, Shape(polygon([at(*q, z + h) for q in part] + [at(*q, z) for q in reversed(part)]), fill=shade(c, tone)))
    doc.add(layer, Shape(smooth_closed(disc(at, u, v, z + h, r, 10)), fill=shade(c, 0.13)))
    if glint:
        doc.add(layer, Shape(smooth_closed(disc(at, u, v, z + h, r * 0.70, 8)), fill=shade(c, 0.06)))


def inside(R, u, v):
    hit = False
    for (a, b), (c, d) in zip(R, R[1:] + R[:1]):
        if (b > v) != (d > v) and u < (c - a) * (v - b) / (d - b) + a:
            hit = not hit
    return hit


def shadow_of(bg, much=0.16):
    return mix(bg, "#000000" if luminance(bg) > 0.03 else "#000004", much)


# ------------------------------------------------------------------ carried by balloons
def _ring(kind):
    """The outline of a balloon one unit in radius, its knot at (0, 0)."""
    P = []
    if kind == "hearts":
        for i in range(44):
            t = TAU * i / 44
            P.append((0.066 * 16 * math.sin(t) ** 3, -1.10 - 0.066 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
        return P
    for i in range(36):
        t = TAU * i / 36
        low = max(0.0, -math.cos(t))
        P.append((math.sin(t) * (1 - 0.20 * low ** 2), -1.20 - (1.08 if low == 0 else 1.18) * math.cos(t)))
    return P


def balloon(kind, c, two, line, sway=0.0, bold=1.0, bg="#FFFFFF"):
    """What draws one: drawn(doc, layer, X, Y, r) with its knot at (X, Y)."""
    def draw(d, name, X, Y, r):
        pt = lambda x, y: (X + x * r, Y + y * r)
        put = lambda P, q: d.add(name, Shape(smooth_closed([pt(*a) for a in P]), fill=q))
        flat = lambda P, q: d.add(name, Shape(polygon([pt(*a) for a in P]), fill=q))
        foot = 0.62 if kind == "air" else 0.0
        S = [(sway * math.sin(i / 14 * TAU * 0.8) * (i / 14) * (1 - i / 14) * 2.2, foot + (line - foot) * i / 14) for i in range(15)]
        w = 0.022 * bold
        flat([(x - w, y) for x, y in S] + [(x + w, y) for x, y in reversed(S)], mix(bg, "#FFFFFF" if luminance(bg) < 0.45 else "#5A6072", 0.8))
        if kind == "air":
            def body(k):                                                      # half its width at a height k (0 the mouth, 1 the crown)
                return math.sqrt(max(0.0, 1 - ((k - 0.62) / 0.38) ** 2)) if k > 0.62 else 0.26 + 0.74 * math.sin(math.pi / 2 * k / 0.62) ** 0.9
            K = [i / 18 for i in range(19)]
            n = 8
            for i in range(n):                                                # its panels, narrower to the sides
                a, b = math.pi * (i / n - 0.5), math.pi * ((i + 1) / n - 0.5)
                q = c if i % 2 else two
                tone = shade(q, 0.10 if i in (1, 2) else 0.0 if i < 5 else -0.10 if i < 7 else -0.18)
                L = [(body(k) * math.sin(a), -2.35 * k) for k in K]
                Q = [(body(k) * math.sin(b) + 0.004, -2.35 * k) for k in K]
                flat(L + Q[::-1], tone)
            for k, h, q in ((0.33, 0.10, mix(c, "#FFFFFF", 0.35)),):          # a band round it
                L = [(x * body(k), -2.35 * k + 0.10 * math.sqrt(1 - x * x)) for x in (j / 10 - 1 for j in range(21))]
                Q = [(x * body(k + h), -2.35 * (k + h) + 0.10 * math.sqrt(1 - x * x)) for x in (j / 10 - 1 for j in range(21))]
                flat(L + Q[::-1], q)
            flat([(-0.26, 0.0), (0.26, 0.0), (0.21, 0.09), (-0.21, 0.09)], shade(c, -0.35))
            for x in (-0.18, -0.06, 0.06, 0.18):
                flat([(x - 0.008, 0.08), (x + 0.008, 0.08), (x * 0.95 + 0.008, 0.36), (x * 0.95 - 0.008, 0.36)], "#6A4630")
            B = Build({(a, b, h): "#C98A4A" if h < 4 else "#A8683A" for a in range(4) for b in range(4) for h in range(5)}, random.Random(3), hz=PLATE)
            B.on_table = False
            s = r * 0.062
            px, py = iso.P(2, 2, 2.0)
            B.draw(Kit(d, s, X - px * s, Y + 0.33 * r - py * s, name), None)
            return
        R = _ring(kind)
        cx, cy = 0.0, -1.25
        inner = lambda k, dx, dy: [(cx + (x - cx) * k + dx, cy + (y - cy) * k + dy) for x, y in R]
        put(R, shade(c, -0.20))
        put(inner(0.93, -0.035, -0.035), shade(c, -0.07))
        put(inner(0.82, -0.085, -0.080), c)
        put(inner(0.58, -0.190, -0.200), shade(c, 0.09))
        put(inner(0.32, -0.290, -0.330) if kind != "hearts" else inner(0.26, -0.36, -0.30), shade(c, 0.20))
        a = -0.65 if kind != "hearts" else -0.5                               # the window it mirrors
        hx, hy = (-0.46, -1.74) if kind != "hearts" else (-0.52, -1.56)
        put([(hx + 0.17 * math.cos(t) * math.cos(a) - 0.075 * math.sin(t) * math.sin(a), hy + 0.17 * math.cos(t) * math.sin(a) + 0.075 * math.sin(t) * math.cos(a)) for t in (TAU * i / 12 for i in range(12))], mix(c, "#FFFFFF", 0.86))
        put([(hx - 0.17 + 0.035 * math.cos(t), hy + 0.24 + 0.045 * math.sin(t)) for t in (TAU * i / 8 for i in range(8))], mix(c, "#FFFFFF", 0.70))
        arc = [(0.80 * math.cos(t), -1.20 + 0.86 * math.sin(t)) for t in (0.35 + 0.75 * i / 8 for i in range(9))]
        if kind != "hearts":                                                  # light that comes back from below
            put(arc + [(x * 0.95, -1.20 + (y + 1.20) * 0.95) for x, y in reversed(arc)], shade(c, 0.06))
        flat([(-0.05, -0.05), (0.05, -0.05), (0.13, 0.10), (-0.13, 0.10)], shade(c, -0.24))
        put([(0.13 * math.cos(TAU * i / 8), 0.10 + 0.035 * math.sin(TAU * i / 8)) for i in range(8)], shade(c, -0.36))
    return draw


def brick_balloons(rng, W, H, pal=None):
    word_ = _word(rng, 16, 6)
    lines, word, logo = word_
    p = params.get()
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("candy", "classic", "pastel", "neon"))
    how = _pick("brk_lift", rng.choice(["party", "party", "bunch", "hearts", "air", "air"]))
    sky = _pick("brk_sky", rng.choice(["day", "day", "sunset", "pink", "night"]))
    kind = _pick("brk_type", rng.choice(["round", "round", "chunky", "block"]))
    kind = kind if kind in FACES else "round"
    if not p.custom_palette and not p.picks and p.brk_tone == "auto" and sky != "set":
        bg = doc.background = {"day": "#8FD3F5", "sunset": "#FFB48A", "night": "#1B2460", "pink": "#FFC9E0"}.get(sky, bg)
    _back(doc, rng, film, bg, [mix(bg, "#FFFFFF", 0.8), mix(bg, "#FFFFFF", 0.5), mix(bg, "#FFFFFF", 0.3)], W, H, ["clouds", "clouds", "clouds", "rays"] if sky != "night" else ["clouds", "nebula"])
    use = lively(rng, cols, bg)
    use = [c for c in use if _far(c, bg) > 110] or use
    use = use if len(use) > 1 else use + ["#FFFFFF"]
    m, seed = min(W, H), rng.randrange(10 ** 6)
    tall, deep = 26 if logo else 19, 3
    trim = _pick("brk_rim", rng.choice(["white", "white", "none"]))
    wide = lambda q: tall * 0.40 if q == " " else (width(q, kind, tall, seed) + deep + 1.3) * iso.C30
    long = max(sum(wide(q) for q in L) for L in lines)
    high = (_letter(lines[0][0], kind, tall)[0].shape[0] / FINE - 10) if logo else tall
    R = tall * {"air": 0.38, "bunch": 0.30, "hearts": 0.35}.get(how, 0.35)
    line = {"air": 1.05, "bunch": 1.3, "hearts": 1.0}.get(how, 1.15)
    over = R * (line + 2.4 + (0.6 if how == "bunch" else 0.0))
    lead = high * 1.15 + over
    s = min(W * 0.90 / long, H * 0.90 / (lead * len(lines) + 2)) * min(1.5, max(0.4, p.logo_size))
    dice, things, balls, no = random.Random(rng.random()), [], [], 0
    laid = pure() and p.brk_shine != "glossy"
    all_ = sum(q != " " for L in lines for q in L) * (3 if how == "bunch" else 1)
    fine = 10.0 if all_ < 6 else 8.0 if all_ < 12 else 6.5 if all_ < 24 else 5.0                    # studs in half a balloon: fewer when there are many
    order = dice.sample(use, len(use))
    for r, L in enumerate(lines):
        x = -sum(wide(q) for q in L) / 2
        for q in L:
            w = wide(q)
            if q != " ":
                ph = dice.random()
                X = W / 2 + (x + w / 2) * s + s * 0.5 * math.sin(film.glide(6, 1, ph))
                Y = H / 2 + ((r - (len(lines) - 1) / 2) * lead + over / 2) * s + s * (1.3 * math.sin(film.glide(5, 1, ph * 2)) + (no % 2 - 0.5) * tall * 0.10)
                c, two = order[no % len(order)], order[(no + 1) % len(order)]
                many = 3 if how == "bunch" else 1 if not logo else 3
                many = max(many, round(w / (2.4 * R)))
                hold = 0.42 if q in "HUVYMWNKXL" else 0.10                    # where the string is tied
                for i in range(many):
                    e = i - (many - 1) / 2
                    bx = X + e * (R * 1.05 if how == "bunch" else w / many) * s
                    up = line + (0.55 if how == "bunch" and i == 1 else 0.0) + (0.25 if how != "bunch" and i % 2 else 0.0)
                    by = Y - (high / 2 + R * up) * s + 0.6 * s
                    cb = order[(no + i + 1) % len(order)]
                    white = "#FFFFFF" if _far(cb, "#FFFFFF") > 120 and dice.random() < 0.7 else two
                    lean = -e * 1.6 * R * 1.05 * s if how == "bunch" else 0.0
                    things.append((2 + no * 0.01 + (0.004 if i == 1 else 0.001 * i), 100 + no * 5 + i, "Behind", bx, by, R * s / (fine if laid else 1), _knotted("party" if how == "bunch" else how, cb, white, up + hold * high / R, dice.uniform(-0.3, 0.3), bg, lean / (R * s), fine)))
                    balls.append((bx, by - 1.2 * R * s, R * s, no * 5 + i))
                things.append((3 + no * 0.01, 1 + no, "Letters", X, Y, s, clean(film, q, kind, tall, seed, c, None if trim == "none" else rim(c), deep)))
                no += 1
            x += w
    n = int(9 * W * H / m ** 2)
    for i in range(n):                                                        # others, far off on their own
        ph, d = dice.random(), dice.uniform(0.18, 0.50)
        X = W * (i * 0.618 + 0.13 * dice.random()) % W + m * 0.012 * math.sin(film.glide(5, 1, ph))
        Y = H * 1.12 - (dice.random() + (film.now if film.live else 0.0)) % 1.0 * H * 1.30
        c = dice.choice(use)
        q = mix(c, bg, 0.62 - 0.9 * d)
        if laid:
            things.append((-5 + d, 700 + i, "Behind", X, Y, R * s * d / 6.5, _thin(film, _knotted("party" if how == "bunch" else how, q, mix(q, "#FFFFFF", 0.6), 0.8, 0.0, bg, 0.0, 6.5))))
            continue
        things.append((-5 + d, 700 + i, "Behind", X, Y, R * s * d, (lambda q=q, ph=ph: (None, balloon("party" if how == "bunch" else how, q, mix(q, "#FFFFFF", 0.6), 1.5, 0.3 * ph, 1.4, bg)))))
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [b for b in balls if 0 < b[0] < W and 0 < b[1] < H])
    what, it, tags = _titled(word_)
    of = {"hearts": "Heart Balloons", "air": "Hot Air Balloons"}.get(how, "Balloons")
    title = f"{what} Carried by {of} in Toy Brick Letters, Floating 3D Typography in the Sky, Playful Birthday and Party Lettering"
    return doc, _say("brick_balloons", f"{what} With {of}", title, [f"{what} With {of}", "Letters on Balloons", "Floating Toy Brick Word"], f"{it} in toy bricks, carried through the sky by {of.lower()}.", ["lettering", "typography", "balloons", "sky", "birthday", "party", "celebration", "floating", "clouds", *of.lower().split(), *tags], use[:6], bg)


def _knotted(kind, c, two, line, sway, bg, lean, fine=10.0):
    if pure() and params.get().brk_shine != "glossy":
        from . import bricks15
        return bricks15.balloon(kind, c, two, max(0.1, line - (0.62 if kind == "air" else 0.0)), fine)

    def make():
        draw = balloon(kind, c, two, line, sway, 1.0, bg)
        if abs(lean) < 0.01:
            return None, draw

        def drawn(d, name, X, Y, r):                                          # the strings of a bunch meet at the letter
            w = 0.022 * r
            q = mix(bg, "#FFFFFF" if luminance(bg) < 0.45 else "#5A6072", 0.8)
            a, b = (X, Y), (X + lean * 0.62 * r, Y + line * r)
            d.add(name, Shape(polygon([(a[0] - w, a[1]), (a[0] + w, a[1]), (b[0] + w, b[1]), (b[0] - w, b[1])]), fill=q))
            balloon(kind, c, two, 0.02, 0.0, 1.0, bg)(d, name, X, Y, r)
        return None, drawn
    return make


# ------------------------------------------------------------------ shapes that float
def _form(kind, R):
    """(cells inside, how deep below the skin 0..1, places): a solid about R studs in radius, seen best from the front left."""
    n = int(math.ceil(R)) * 2 + 2
    k = int(math.ceil((2 * R + 2) / PLATE))
    u, v, z = np.meshgrid(np.arange(n) + 0.5 - n / 2, np.arange(n) + 0.5 - n / 2, (np.arange(k) + 0.5 - k / 2) * PLATE, indexing="ij")
    x, y, z = u / R, v / R, z / R
    r = np.sqrt(x * x + y * y + z * z)
    flat = np.abs(y) < 0.17
    if kind == "ball":
        return r < 1, r, (x, y, z)
    if kind == "cut":                                                         # a ball with a piece out of it
        return (r < 1) & ~((x > 0.02) & (y > 0.02) & (z > 0.02)), r, (x, y, z)
    if kind == "ring":
        q = np.hypot(np.hypot(x, z) - 0.68, y)
        return q < 0.30, q / 0.30, (x, y, z)
    if kind == "lying":
        q = np.hypot(np.hypot(x, y) - 0.68, z)
        return q < 0.31, q / 0.31, (x, y, z)
    if kind == "spring":
        a = np.arctan2(y, x) / TAU
        t = z * 1.75
        d = np.abs(t - a - np.round(t - a)) / 1.75
        q = np.hypot(np.hypot(x, y) - 0.70, d * 1.2)
        return (q < 0.17) & (np.abs(z) < 0.98), np.abs(z), (x, y, z)
    if kind == "heart":
        w, h = x * 1.12, z * 1.12 + 0.10
        q = w * w + (h - 0.62 * np.sqrt(np.abs(w))) ** 2
        return (q < 0.80) & flat, q / 0.8, (x, y, z)
    if kind == "star":
        a = np.arctan2(x, z)
        f = np.abs(((a / TAU * 5 + 0.5) % 1) - 0.5) * 2
        edge = 0.42 / (0.42 + 0.58 * f) * 1.02
        q = np.hypot(x, z) / edge
        return (q < 1) & flat, q, (x, y, z)
    if kind == "bolt":
        P = [(0.18, 1.0), (-0.55, -0.12), (-0.06, -0.12), (-0.22, -1.0), (0.55, 0.22), (0.04, 0.22), (0.50, 1.0)]
        return _poly(P, x, z) & flat, r, (x, y, z)
    if kind == "arrow":
        P = [(0, 1.0), (-0.85, 0.12), (-0.36, 0.12), (-0.36, -1.0), (0.36, -1.0), (0.36, 0.12), (0.85, 0.12)]
        return _poly(P, x, z) & flat, r, (x, y, z)
    if kind == "cross":
        b = 0.30
        on = ((np.abs(x) < b) & (np.abs(y) < b)) | ((np.abs(x) < b) & (np.abs(z) < b)) | ((np.abs(y) < b) & (np.abs(z) < b))
        return on & (np.maximum(np.maximum(np.abs(x), np.abs(y)), np.abs(z)) < 0.95), r, (x, y, z)
    if kind == "frame":
        e = np.sort(np.stack([np.abs(x), np.abs(y), np.abs(z)]), 0)
        return (e[1] > 0.50) & (e[2] < 0.78), r, (x, y, z)
    if kind == "pyramid":
        q = np.maximum(np.abs(x), np.abs(y))
        t = np.floor((z + 0.8) / 0.2) * 0.2
        return (q < 0.95 - t * 0.62) & (np.abs(z) < 0.8), (z + 0.8) / 1.6, (x, y, z)
    if kind == "gem":
        q = np.abs(x) + np.abs(y) + np.abs(z) * 0.95
        return q < 1.05, q, (x, y, z)
    if kind == "arch":
        q = np.hypot(x, z + 0.55)
        return (q > 0.42) & (q < 1.12) & (z > -0.55) & (np.abs(y) < 0.24), (q - 0.42) / 0.70, (x, y, z)
    if kind == "moon":
        return (np.hypot(x, z) < 0.98) & (np.hypot(x - 0.42, z - 0.10) > 0.76) & flat, r, (x, y, z)
    if kind == "stairs":
        t = (np.arctan2(y, x) / TAU + 0.5) * 8
        q = np.hypot(x, y)
        return (q < 0.85) & (z < -0.85 + np.floor(t) * 0.22) & (z > -0.95 + np.floor(t) * 0.22 - 2), t / 8, (x, y, z)
    q = np.maximum(np.maximum(np.abs(x), np.abs(y)), np.abs(z))               # a cube
    return q < 0.72, q, (x, y, z)


def _poly(P, x, z):
    hit = np.zeros(x.shape, bool)
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]):
        if b != d:
            hit ^= ((b > z) != (d > z)) & (x < (c - a) * (z - b) / (d - b) + a)
    return hit


GROUPS = {"round": ["ring", "cut", "spring", "ball", "lying", "arch", "moon"], "love": ["heart", "star", "moon", "heart", "ring", "arch"], "sharp": ["bolt", "arrow", "cross", "star", "stairs", "frame"], "geo": ["frame", "pyramid", "gem", "cube", "cross", "stairs", "cut"],
          "mixed": ["ring", "star", "spring", "bolt", "heart", "cut", "frame", "arch", "gem", "stairs", "moon", "lying", "cross", "pyramid"]}
CALLED = {"round": "Rings and Springs", "love": "Hearts and Stars", "sharp": "Lightning Bolts and Arrows", "geo": "Geometric Solids", "mixed": "Abstract Shapes"}


def _thing(kind, R, paint, c, use):
    def make():
        on, d, (x, y, z) = _form(kind, R)
        ramp = [c]
        i = use.index(c) if c in use else 0
        L = (use[i:] + use[:i]) * 2
        if paint == "bands":
            ramp = L[:5]
            t = d if kind in ("arch", "heart", "star", "cut", "ring", "lying") else (z + 1) / 2
            n = 4 if kind in ("arch", "cut", "heart", "star") else 5
            w = np.clip((t * n).astype(int), 0, n - 1)
        elif paint == "core":
            ramp = [c, L[1], L[2]]
            w = np.where(np.abs(y) < 0.12, 1, 0) if kind not in ("cut", "heart", "star", "frame", "cube", "ball") else np.where(d < (0.72 if kind == "cut" else 0.55), np.where((d < 0.40) & (kind == "cut"), 2, 1), 0)
        else:
            w = np.zeros(on.shape, int)
        if kind in ("bolt", "arrow", "moon") or kind in ("heart", "star") and paint == "core":   # a front of one colour, the body of another
            ramp, w = [c, L[1]], np.where(y < 0.10, 1, 0)
        n, _n, k = on.shape
        return {(int(a), int(b), int(h)): ramp[int(w[a, b, h])] for a, b, h in np.argwhere(on)}, (n / 2, n / 2, k * PLATE / 2)
    return make


def brick_afloat(rng, W, H, pal=None):
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("candy", "neon", "classic", "pastel"))
    group = _pick("brk_solid", rng.choice(["mixed", "mixed", "round", "love", "sharp", "geo"]))
    group = group if group in GROUPS else "mixed"
    paint = _pick("brk_paint", rng.choice(["mixed", "bands", "bands", "core", "plain"]))
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    use = lively(rng, cols, bg)
    _back(doc, rng, film, bg, use, W, H, ["plain", "plain", "rays", "dots", "rings", "swirl", "nebula", "clouds"])
    m, seed = min(W, H), rng.randrange(10 ** 6)
    dice = random.Random(seed)
    kinds = GROUPS[group][:]
    dice.shuffle(kinds)
    spots = []                                                                # large ones first, the small ones in between
    base = {"few": 0.27, "many": 0.165}.get(many, 0.21) * m
    for q, n in ((1.0, 4), (0.66, 8), (0.40, 18)):
        for _ in range(int(n * 90 * W * H / m ** 2)):
            r = base * q * dice.uniform(0.9, 1.1)
            x, y = dice.uniform(0.02, 0.98) * W, dice.uniform(0.02, 0.98) * H
            if q == 1.0 and not (r * 1.25 < x < W - r * 1.25 and r * 1.25 < y < H - r * 1.25):
                continue
            if all(math.hypot(x - a, y - b) > (r + c) * 1.12 for a, b, c in spots):
                spots.append((x, y, r))
    order = dice.sample(use, len(use))
    things = []
    for i, (x, y, r) in enumerate(spots):
        ph = dice.random()
        X, Y = x + m * 0.006 * math.sin(film.glide(6, 1, ph)), y + 0.09 * r * math.sin(film.glide(4, 1, ph * 3))
        big = 11.0 if r > base * 0.8 else 8.0 if r > base * 0.5 else 5.5       # so many studs across half of it
        how = dice.choice(["bands", "core", "plain"]) if paint == "mixed" else paint
        things.append((r, 1 + i, "Letters", X, Y, r / big / 1.32, _thing(kinds[i % len(kinds)], big, how, order[i % len(order)], order)))
    for i in range(int(26 * W * H / m ** 2)):                                 # loose bricks
        ph, x, y, r = dice.random(), dice.random() * W, dice.random() * H, m * dice.uniform(0.009, 0.017)
        if any(math.hypot(x - a, y - b) < c * 1.02 + r for a, b, c in spots):
            continue
        things.append((-1, 800 + i, "Behind", x, y + m * 0.012 * math.sin(film.glide(4, 1, ph)), r, (dice.choice(use), dice.choice([(1, 1), (1, 2), (2, 2), (2, 1), (2, 4)]), dice.choice([BRICK, PLATE]), False)))
    _lay(doc, film, things, 0)
    _parts(doc, film, W, H, [(x, y, r, i) for i, (x, y, r) in enumerate(spots) if r > base * 0.5 and 0 < x < W and 0 < y < H])
    what = CALLED[group]
    title = f"Floating Toy Brick {what} in {name} Colors, Abstract 3D Building Block Composition, Playful Isometric Background"
    return doc, _say("brick_afloat", f"Floating Brick {what}", title, [f"Floating Brick {what}", "Abstract Brick Shapes", "Toy Block Background"], f"{what} built from toy bricks, floating together.", ["abstract", "shapes", "geometric", "floating", "background", "building blocks", "isometric", "pop art", *what.lower().replace(" and", "").split()], use[:6], bg)


# ------------------------------------------------------------------ towers of turned plates
def _plan(kind):
    """The outline of a plate, one unit in radius, and after what part of a turn it looks the same."""
    if kind == "square":
        L, n = [(1, 1), (-1, 1), (-1, -1), (1, -1)], 4
        P = []
        for i, (a, b) in enumerate(L):                                        # corners a little rounded
            for q in range(5):
                t = math.pi / 2 * (i + q / 4)
                P.append((0.80 * (a * 0.84 + 0.16 * math.cos(t)), 0.80 * (b * 0.84 + 0.16 * math.sin(t))))
        return P, n
    if kind in ("hex", "tri"):
        n = 6 if kind == "hex" else 3
        P, e = [], 0.10 if n == 6 else 0.20
        for i in range(n):
            a = TAU * i / n
            for q in range(5):
                t = a - math.pi / n + TAU / n * q / 4
                P.append(((1 - e) * math.cos(a) + e * math.cos(t), (1 - e) * math.sin(a) + e * math.sin(t)))
        return P, n
    if kind == "star":
        return [((0.80 + 0.22 * math.cos(5 * TAU * i / 60)) * math.cos(TAU * i / 60), (0.80 + 0.22 * math.cos(5 * TAU * i / 60)) * math.sin(TAU * i / 60)) for i in range(60)], 5
    if kind == "flower":
        return [((0.72 + 0.28 * abs(math.cos(3 * TAU * i / 72))) * math.cos(TAU * i / 72), (0.72 + 0.28 * abs(math.cos(3 * TAU * i / 72))) * math.sin(TAU * i / 72)) for i in range(72)], 6
    if kind == "gear":
        return cog(12, 1.0, 0.16), 12
    P = []
    for i in range(48):
        t = TAU * i / 48
        P.append((0.060 * 16 * math.sin(t) ** 3, 0.060 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + 0.10))
    return P, 1


def cog(n, r, deep):
    """The outline of a gear with n teeth, r to their tips."""
    P = []
    for i in range(n):
        for q, w in ((-0.27, 0), (-0.13, 1), (0.13, 1), (0.27, 0)):
            a, k = TAU * (i + q) / n, r - deep * (1 - w)
            P.append((k * math.cos(a), k * math.sin(a)))
    return P


def _grow(shape, q):
    return {"vase": 0.72 + 0.28 * math.sin(TAU * (0.92 * q + 0.03)), "ball": math.sqrt(max(0.05, 1 - (2 * q - 1) ** 2 * 0.93)), "cone": 1.0 - 0.72 * q, "waist": 0.52 + 0.48 * abs(2 * q - 1) ** 1.4}.get(shape, 1.0)


def brick_twist(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("candy", "neon", "classic", "pastel"))
    film = Film(rng)
    hand = lambda much: film.off(much) if film.live and film.held else 0.0       # (as it was put down this time)
    doc = Doc(W, H, bg)
    use = lively(rng, cols, bg)
    kind = _pick("brk_plate", rng.choice(["square", "square", "hex", "tri", "star", "flower", "gear", "heart", "mixed", "mixed"]))
    where = _pick("brk_tower", rng.choice(["one", "few", "few", "field"]))
    shape = _pick("brk_grown", rng.choice(["mixed", "straight", "vase", "ball", "cone", "waist"]))
    _back(doc, rng, film, bg, use, W, H, ["plain", "plain", "rays", "rings", "dots", "swirl"])
    doc.layer("Shadow")
    doc.layer("Towers")
    _awake(doc, "Towers", film)
    dice, m = random.Random(rng.randrange(10 ** 6)), min(W, H)
    names = [k for k in PLATES if k not in ("mixed", "heart")]
    dice.shuffle(names)
    now = film.now if film.live else 0.0
    places, tall, R = [], 34, 4.2
    if where == "one":
        s, places, tall = min(W / 13.0, H / 29.0), [(0.0, 0.0)], 40
    elif where == "field":
        s, gap = m / 44, 9.4
        N = int(max(W, H * 1.8) / s / gap / 1.2) + 3
        places = [(a * gap, b * gap) for a in range(-N, N + 1) for b in range(-N, N + 1)]
        tall = 15
    else:
        s, gap = m / (44 if W < H * 1.3 else 27), 9.6
        places = [(a * gap, b * gap) for a, b in ((0, 0), (1, -1), (-1, 1), (0, -1), (-1, 0))] if W < H * 1.3 else [(a * gap, -a * gap) for a in range(-3, 4) if abs(a) * gap * 1.74 * s < W * 0.5]
        tall = 46
    step = PLATE if where != "one" else PLATE * 1.15
    mid = tall * step * (0.5 if where != "field" else 0.3)
    ox = W / 2
    cv = sum((a + b) * iso.S30 for a, b in places) / len(places)
    oy = H / 2 + (mid - cv) * s
    at = lambda u, v, z: (ox + iso.P(u, v, z)[0] * s, oy + iso.P(u, v, z)[1] * s)
    dark = shadow_of(doc.background, 0.13 if where != "field" else 0.08)
    for no, (a, b) in enumerate(sorted(places, key=lambda q: (q[0] + q[1], q[0]))):
        x, y = at(a, b, 0)
        if not (-R * 1.4 * s < x < W + R * 1.4 * s and -R * s < y < H + (tall * step + R) * s):
            continue
        g = random.Random(int(a * 10) * 7919 + int(b * 10) * 104729 + len(use))
        k = names[g.randrange(len(names))] if kind == "mixed" else kind
        k = k if k in PLATES and k != "mixed" else "square"
        P, turns = _plan(k)
        grown = g.choice(list(GROWN)) if shape == "mixed" else shape
        n = tall if where == "one" else int(tall * g.uniform(0.62, 1.0)) if where == "few" else int(tall * g.uniform(0.35, 1.0))
        ph = g.random()
        first = g.randrange(len(use))
        plan = g.choice(["fade", "bands", "two"]) if where != "one" else ["fade", "bands"][first % 2]
        way = g.choice([-1, 1])
        rs = R * (1.0 if where != "one" else 1.15)
        if k == "heart":                                                      # it swings, since a whole turn would be fast
            spin = lambda q: 0.5 * math.sin(TAU * (now - q * 0.8 + ph)) + math.pi * 0.25
        else:
            spin = lambda q, turns=turns: way * (TAU / turns * (now + ph) + 1.5 * q + 0.42 * math.sin(TAU * (now + ph - q)))
        foot = _grow(grown, 0) * rs
        doc.add("Shadow", Shape(smooth_closed(disc(at, a - 0.4, b + 1.0, 0, foot * (1.12 if where != "field" else 1.0), 20)), fill=dark))
        rings, turned = [], []
        for i in range(n):
            q = i / max(1, n - 1)
            r = rs * _grow(grown, q)
            t = spin(q) + hand(0.05)
            turned.append(t)
            ca, sa = math.cos(t), math.sin(t)
            rings.append([(a + r * (x_ * ca - y_ * sa), b + r * (x_ * sa + y_ * ca)) for x_, y_ in P])
        for i, ring in enumerate(rings):
            q = i / max(1, n - 1)
            if plan == "fade":
                t = q * (len(use) - 1) + first
                c = mix(use[int(t) % len(use)], use[(int(t) + 1) % len(use)], round((t % 1) * 6) / 6)
            else:
                c = use[(first + i // (3 if plan == "bands" else 1) % (len(use) if plan == "bands" else 2)) % len(use)]
            z = i * step
            prism(doc, "Towers", ring, z, step * 1.01, c, at)
            last = i == n - 1
            r = rs * _grow(grown, q)
            up = rs * _grow(grown, (i + 1) / max(1, n - 1)) if not last else 0.0
            if last or up < r * 0.86:                                         # studs where they are not covered
                t = turned[i]
                ca, sa = math.cos(t), math.sin(t)
                N = int(r) + 1
                for e in sorted(((e, f) for e in range(-N, N + 1) for f in range(-N, N + 1)), key=lambda w: (w[0] * ca - w[1] * sa) + (w[0] * sa + w[1] * ca)):
                    x_, y_ = (e[0] + 0.5 * (k == "square")) * 1.0, (e[1] + 0.5 * (k == "square")) * 1.0
                    u, v = a + x_ * ca - y_ * sa, b + x_ * sa + y_ * ca
                    small = [(a + (p_ - a) * (1 - 0.46 / max(r, 0.6)), b + (q_ - b) * (1 - 0.46 / max(r, 0.6))) for p_, q_ in ring]
                    if inside(small, u, v) and (last or math.hypot(u - a, v - b) > up * 0.80):
                        stud(doc, "Towers", u, v, z + step, c, at, glint=where != "field")
    of = {"square": "Square", "hex": "Hexagon", "tri": "Triangle", "star": "Star", "flower": "Flower", "heart": "Heart", "gear": "Cog"}.get(kind, "Colorful")
    title = f"Twisted Towers of {of} Toy Plates in {name} Colors, Isometric 3D Stacked Block Sculpture, Playful Abstract Geometric Art"
    return doc, _say("brick_twist", f"Twisted {of} Towers", title, [f"Twisted {of} Towers", "Stacked Toy Plates", "Spiral Block Sculpture"], "Towers of toy plates, each turned a little further than the one below.", ["abstract", "twisted", "spiral", "tower", "stack", "geometric", "isometric", "sculpture", "gradient", "building blocks", of.lower()], use[:6], bg)


# ------------------------------------------------------------------ gears
def brick_gears(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("classic", "candy", "neon", "pastel"))
    film = Film(rng)
    hand = lambda much: film.off(much) if film.live and film.held else 0.0       # (as it was put down this time)
    use = lively(rng, cols, bg)
    board = _pick("brk_board", rng.choice(["studs", "studs", "studs", "plain"]))
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    ground = bg
    use = [c for c in use if _far(c, ground) > 120] or use
    doc = Doc(W, H, bg)
    for q in ("Board", "Gears"):
        doc.layer(q)
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    s = m / {"few": 17.0, "many": 32.0}.get(many, 23.0)
    ox, oy = W / 2, H / 2
    at = lambda u, v, z: (ox + iso.P(u, v, z)[0] * s, oy + iso.P(u, v, z)[1] * s)
    G = []                                                                    # u, v, teeth, angle at the start, which way, colour
    N0 = dice.choice([32, 16])
    G.append([0.0, 0.0, N0, 0.0, 1])
    seen = lambda u, v, r: -r * 1.3 * s < at(u, v, 0)[0] < W + r * 1.3 * s and -r * s < at(u, v, 0)[1] < H + r * s
    tries = 0
    while tries < 2600 and len(G) < 90:
        tries += 1
        i = dice.randrange(len(G))
        u, v, n, a, way = G[i]
        k = dice.choice([8, 8, 16, 16, 16, 32])
        d = (n + k) / 8.0
        t = dice.randrange(24) * TAU / 24
        x, y, r = u + d * math.cos(t), v + d * math.sin(t), k / 8.0
        if not seen(x, y, r) or any(j != i and math.hypot(x - q[0], y - q[1]) < r + q[2] / 8.0 + 0.45 for j, q in enumerate(G)):
            continue
        G.append([x, y, k, -(n / k) * (a - t) + t + math.pi + math.pi / k, -way])
    dark = shadow_of(ground, 0.17)
    zg = 0.55
    for u, v, n, a, way in G:                                                 # what they throw on the board
        doc.add("Board", Shape(smooth_closed(disc(at, u - 0.28, v + 0.62, 0, n / 8.0 + 0.02, 24)), fill=dark))
    if board == "studs":
        K = int((W / iso.C30 + 2 * H) / s / 2) + 3
        for u in range(-K, K):
            for v in range(-K, K):
                a, b = u + 0.5, v + 0.5
                x, y = at(a, b, 0)
                if not (-s < x < W + s and -s < y < H + s):
                    continue
                if any(math.hypot(a - q[0], b - q[1]) < q[2] / 8.0 - 0.55 for q in G):
                    continue
                shady = any(math.hypot(a - q[0] + 0.28, b - q[1] - 0.62) < q[2] / 8.0 for q in G)
                stud(doc, "Board", a, b, 0, dark if shady else ground, at, glint=False)
    _awake(doc, "Gears", film)
    now = film.now if film.live else 0.0
    M = 8 * anim.per_loop(4)                                                           # teeth that pass in a loop
    order = dice.sample(use, len(use))
    top_ = [dice.choice(["cross", "flower", "brick", "eye", "star", "cross"]) for _ in G]
    for i in sorted(range(len(G)), key=lambda q: G[q][0] + G[q][1]):
        u, v, n, a, way = G[i]
        c = order[i % len(order)]
        r = n / 8.0
        a = a + way * TAU * M * now / n + hand(0.016)
        u, v = u + hand(0.02), v + hand(0.02)
        ca, sa = math.cos(a), math.sin(a)
        put = lambda P: [(u + x * ca - y * sa, v + x * sa + y * ca) for x, y in P]
        prism(doc, "Gears", put(cog(n, r + 0.13, 0.27)), zg, 0.75, c, at)
        z = zg + 0.75
        on = lambda P, q, up=0.0: doc.add("Gears", Shape(polygon([at(x, y, z + up) for x, y in put(P)]), fill=q))
        circ = lambda x, y, q, k=16: [(x + q * math.cos(TAU * j / k), y + q * math.sin(TAU * j / k)) for j in range(k)]
        if n > 8:
            on(circ(0, 0, r - 0.42, 28), shade(c, -0.07))
            on(circ(0, 0, r - 0.52, 28), shade(c, 0.03))
        deep = shade(c, -0.42)

        def hole(x, y, q):                                                    # we see its wall on the far side
            X, Y = u + x * ca - y * sa, v + x * sa + y * ca
            doc.add("Gears", Shape(smooth_closed(disc(at, X, Y, z, q)), fill=shade(c, -0.24)))
            doc.add("Gears", Shape(smooth_closed(disc(at, X + 0.16 * q, Y + 0.16 * q, z - 0.05, q * 0.84)), fill=dark if luminance(ground) > 0.05 else deep))
        for j in range({16: 4, 32: 4}.get(n, 0)):
            hole((r * 0.56) * math.cos(TAU * j / 4), (r * 0.56) * math.sin(TAU * j / 4), {16: 0.36, 32: 0.92}[n])
        if n == 32:
            for j in range(4):
                stud(doc, "Gears", u + 2.45 * math.cos(a + TAU * (j + 0.5) / 4), v + 2.45 * math.sin(a + TAU * (j + 0.5) / 4), z, c, at)
        two = order[(i + 1) % len(order)]
        kind = top_[i] if n > 8 else "cross"
        kind = "brick" if kind == "eye" and pure() else kind
        if kind == "cross":                                                   # an axle, with a bush round it
            prism(doc, "Gears", [(u + 0.52 * math.cos(TAU * j / 20), v + 0.52 * math.sin(TAU * j / 20)) for j in range(20)], z, 0.32, two if n > 8 else c, at)
            w = 0.10
            X = [(w, w), (w, 0.34), (-w, 0.34), (-w, w), (-0.34, w), (-0.34, -w), (-w, -w), (-w, -0.34), (w, -0.34), (w, -w), (0.34, -w), (0.34, w)]
            prism(doc, "Gears", put(X), z + 0.32, 0.30, "#3A3E48", at)
        elif kind == "brick":
            e = 0.95 if n > 16 else 0.62
            prism(doc, "Gears", put([(-e, -e), (e, -e), (e, e), (-e, e)]), z, 0.85, two, at)
            for x, y in sorted(((x, y) for x in (-0.5, 0.5) for y in (-0.5, 0.5)), key=lambda q: (q[0] * ca - q[1] * sa) + (q[0] * sa + q[1] * ca)) if n > 16 else ((0, 0),):
                stud(doc, "Gears", u + x * ca - y * sa, v + x * sa + y * ca, z + 0.85, two, at)
        elif kind == "eye":
            e = min(1.15, r * 0.52)
            for q, h, col in ((e, 0.30, "#FFFFFF"), (e * 0.62, 0.02, two), (e * 0.36, 0.02, "#1E2028")):
                prism(doc, "Gears", circ(u + (e * 0.10 if q < e else 0), v + (e * 0.10 if q < e else 0), q, 22), z + (0.0 if q == e else 0.30), h, col, at, top=col)
            doc.add("Gears", Shape(smooth_closed(disc(at, u - e * 0.30, v - e * 0.02, z + 0.33, e * 0.12, 8)), fill="#FFFFFF"))
        else:
            e = min(1.25, r * 0.55)
            P = [((0.68 + 0.32 * math.cos(4 * TAU * j / 48)) * e * math.cos(TAU * j / 48), (0.68 + 0.32 * math.cos(4 * TAU * j / 48)) * e * math.sin(TAU * j / 48)) for j in range(48)] if kind == "flower" else [((1 if j % 2 == 0 else 0.46) * e * 1.1 * math.cos(TAU * j / 8), (1 if j % 2 == 0 else 0.46) * e * 1.1 * math.sin(TAU * j / 8)) for j in range(8)]
            prism(doc, "Gears", put(P), z, 0.40, two, at)
            stud(doc, "Gears", u, v, z + 0.40, order[(i + 2) % len(order)], at, r=0.34, h=0.22)
    title = f"Colorful Toy Gears on a Building Plate in {name} Colors, Isometric 3D Cogwheel Machine, Playful Engineering and Teamwork Background"
    return doc, _say("brick_gears", "Toy Gears", title, ["Colorful Toy Gears", "Cogwheels on a Plate", "Isometric Gear Machine"], "Toy gears of many sizes that turn each other on a studded plate.", ["gears", "cogwheels", "mechanism", "machine", "engineering", "teamwork", "technology", "isometric", "abstract", "background", "innovation"], use[:6], bg)


# ------------------------------------------------------------------ layers, cut open
def brick_layers(rng, W, H, pal=None):
    name, cols, bg, use, film, doc = _start(rng, W, H, pal, ("candy", "neon", "retro", "ocean", "pastel"))
    kind = _pick("brk_cut", rng.choice(list(CUTS)))
    use = lively(rng, cols, bg)
    _back(doc, rng, film, bg, use, W, H, ["plain", "plain", "rays", "rings", "clouds", "dots", "swirl"])
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    n = 36
    levels = dice.choice([7, 8, 9])
    thick = 3                                                                 # plates to a layer
    q = (np.arange(n) + 0.5) / n * 2 - 1
    u, v = np.meshgrid(q, q, indexing="ij")
    r, a = np.hypot(u, v), np.arctan2(v, u)
    f = [dice.uniform(0, TAU) for _ in range(6)]
    t = film.round(6) if film.live else 0.0
    if kind == "crater":
        h = np.clip(1.02 - np.exp(-(r / (0.62 + 0.10 * math.sin(t))) ** 2 * 1.2) * 1.05 + 0.10 * np.sin(3 * a + f[0]) * r, 0, 1)
    elif kind == "spiral":
        h = ((a / TAU + 1.55 * r - (film.t if film.live else 0.0)) % 1.0) * (0.35 + 0.65 * np.clip(1.25 - r, 0, 1))
    elif kind == "rings":
        h = 0.5 + 0.5 * np.cos(r * 9.5 - t) * np.clip(1.25 - 0.62 * r, 0, 1)
    elif kind == "canyon":
        w = 0.34 * np.sin(2.4 * u + f[0] + 0.6 * math.sin(t)) + 0.10 * np.sin(5 * u + f[1])
        h = np.clip(np.abs(v - w) * 1.55 + 0.10 * np.sin(6 * u + f[2]), 0, 1) ** 0.8
    elif kind == "heart":
        k = 1.28 - 0.10 * math.sin(t)
        x, y = (u - v) / math.sqrt(2) * k, -(u + v) / math.sqrt(2) * k * 1.05
        d = x * x + (y + 0.08 - 0.62 * np.sqrt(np.abs(x))) ** 2
        h = np.clip(1.10 - d * 0.62, 0.05, 1) if dice.random() < 0.5 else np.clip(d * 0.62, 0.05, 1)
    elif kind == "steps":
        h = np.clip(1.0 - np.maximum(np.abs(u - 0.2 * math.sin(t)), np.abs(v - 0.2 * math.cos(t))) * 1.02, 0, 1)
    else:
        h = 0.5 + 0.27 * np.sin(2.6 * u + f[0] + 0.5 * math.sin(t)) * np.cos(2.3 * v + f[1]) + 0.24 * np.sin(1.7 * (u + v) + f[2] + t) + 0.10 * np.sin(4.4 * (u - v) + f[3])
    top = np.clip(np.floor(np.clip(h, 0, 0.999) * levels).astype(int), 0, levels - 1) + 1
    order = dice.sample(use, len(use))
    ramp = [order[i % len(order)] for i in range(levels + 1)]

    def make():
        vox = {}
        for x in range(n):
            for y in range(n):
                k = int(top[x, y]) * thick
                low = 0 if x == n - 1 or y == n - 1 else min(k - 1, int(min(top[min(x + 1, n - 1), y], top[x, min(y + 1, n - 1)])) * thick - 1)
                for z in range(max(0, low), k):
                    vox[x, y, z] = ramp[z // thick]
        return vox, (n / 2, n / 2, levels * thick * PLATE / 2)
    high = levels * thick * PLATE
    s = min(W * 0.86 / (2 * n * iso.C30), H * 0.84 / (2 * n * iso.S30 + high))
    things = [(1, 1, "Letters", W / 2, H / 2 + 0.6 * s * math.sin(film.glide(4)), s, make)]
    for i in range(int(20 * W * H / m ** 2)):
        ph, x, y = dice.random(), dice.random() * W, dice.random() * H
        if abs(x - W / 2) / (n * iso.C30 * s) + abs(y - H / 2) / ((n * iso.S30 + high / 2) * s) < 1.12:
            continue
        things.append((-1, 800 + i, "Behind", x, y + m * 0.012 * math.sin(film.glide(4, 1, ph)), m * dice.uniform(0.010, 0.018), (dice.choice(use), dice.choice([(1, 1), (1, 2), (2, 2), (2, 4)]), dice.choice([BRICK, PLATE]), False)))
    _lay(doc, film, things)
    _parts(doc, film, W, H, [])
    of = {"hills": "Hills", "crater": "Crater", "spiral": "Spiral", "rings": "Ripples", "canyon": "Canyon", "heart": "Heart", "steps": "Pyramid"}.get(kind, "Hills")
    title = f"Layered Toy Brick {of} in {name} Colors, Isometric 3D Terraced Block With Colorful Strata, Abstract Topographic Building Art"
    return doc, _say("brick_layers", f"Layered Brick {of}", title, [f"Layered Brick {of}", "Colorful Brick Strata", "Terraced Toy Block"], f"A block of colored toy brick layers, cut into {of.lower()}.", ["abstract", "layers", "strata", "topographic", "terrain", "isometric", "geometric", "terraces", "building blocks", "landscape", of.lower()], use[:6], bg)


# ------------------------------------------------------------------ tiles
def brick_tiles(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("candy", "retro", "classic", "neon", "pastel"))
    film = Film(rng)
    hand = lambda much: film.off(much) if film.live and film.held else 0.0       # (as it was put down this time)
    use = lively(rng, cols, bg)
    laid = _pick("brk_laid", rng.choice(list(LAID)))
    fold = _pick("brk_fold", rng.choice(["star", "star", "mirror", "repeat", "free"]))
    many = _pick("brk_many", rng.choice(["few", "some", "some", "many"]))
    doc = Doc(W, H, bg)
    for q in ("Board", "Tiles"):
        doc.layer(q)
    m, dice = min(W, H), random.Random(rng.randrange(10 ** 6))
    n = {"few": 8, "many": 16}.get(many, 12)
    s = m / n
    A, B = 2 * math.ceil(W / s / 2 + 0.01), 2 * math.ceil(H / s / 2 + 0.01)
    ink = [*use, "#FFFFFF" if luminance(bg) < 0.6 else "#2A2D3A"]
    menu = {"quarter": ["quarter"], "round": ["round", "ring", "round", "quarter"], "tri": ["tri", "tri", "square"], "arcs": ["arcs"]}.get(laid, ["quarter", "quarter", "tri", "round", "ring", "square", "half"])
    H2 = B // 2

    def pick(i, j):
        """What lies at a place counted from the middle of the page, both ways from 0, and how it is turned."""
        x, y = i if i >= 0 else -1 - i, j if j >= 0 else -1 - j
        qx, qy = i >= 0, j >= 0
        flip = False
        if fold == "star" and y > x:
            x, y, flip = y, x, True
        if fold == "repeat":
            x, y = i % 4, j % 4
        elif fold == "free":
            x, y = i + 50, j + 50
        g = random.Random((x * 7919 + y * 104729 + seed) % 2 ** 31)
        k, turn = g.choice(menu), g.randrange(4)
        c = g.sample(range(len(ink)), 3) if len(ink) > 2 else [0, 1, 0]
        if fold in ("star", "mirror"):
            if flip:
                turn = {0: 0, 1: 3, 2: 2, 3: 1}[turn]
            if not qx:
                turn = {0: 1, 1: 0, 2: 3, 3: 2}[turn]
            if not qy:
                turn = {0: 3, 1: 2, 2: 1, 3: 0}[turn]
        far = (abs(i + 0.5) + abs(j + 0.5)) / (A + B) * 2
        return k, turn, [ink[q] for q in c], far, qx, qy
    seed = dice.randrange(10 ** 6)
    board = shade(bg, -0.12 if luminance(bg) > 0.1 else 0.10)
    ox, oy = W / 2, H / 2
    ease = lambda q: (lambda q: q * q * q * (q * (6 * q - 15) + 10))(min(1.0, max(0.0, q)))
    doc.add("Board", Shape(polygon([(0, 0), (W, 0), (W, H), (0, H)]), fill=board))
    _awake(doc, "Tiles", film)
    for j in range(-H2, H2):
        for i in range(-A // 2, A // 2):
            k, turn, (c0, c1, c2), far, qx, qy = pick(i, j)
            part, small = 0.0, 1.0
            if film.live:                                                     # four quarter turns in a loop, from the middle outwards
                q = (film.now * 4 - 0.55 * far) % 4
                w = ease((q % 1) / 0.45)
                way = 1 if (qx == qy or fold in ("repeat", "free")) else -1
                part = way * (int(q) + w)
                small = 1 - 0.20 * math.sin(math.pi * w)
            cx, cy = ox + (i + 0.5) * s, oy + (j + 0.5) * s
            t = (turn + part) * math.pi / 2 + hand(0.03)
            ca, sa = math.cos(t), math.sin(t)
            e = 0.475 * small

            def put(P, c, dx=0.0, dy=0.0, soft=False):
                L = [(cx + s * (e * (x * ca - y * sa) + dx), cy + s * (e * (x * sa + y * ca) + dy)) for x, y in P]
                doc.add("Tiles", Shape(smooth_closed(L) if soft else polygon(L), fill=c))
            sq = [(-1, -0.93), (-0.93, -1), (0.93, -1), (1, -0.93), (1, 0.93), (0.93, 1), (-0.93, 1), (-1, 0.93)]
            inner = [(x * 0.955, y * 0.955) for x, y in sq]
            put(sq, shade(board, -0.22), 0.012, 0.030)
            put(sq, shade(c0, -0.16))
            put(sq, shade(c0, 0.14), -0.006, -0.008)
            put(inner, c0)

            def piece(P, c, soft=False):                                      # a flat piece that lies on the tile
                put(P, shade(c0, -0.20), 0.008, 0.018, soft)
                put(P, shade(c, 0.18), -0.004, -0.006, soft)
                put(P, c, 0, 0, soft)
            ring = lambda r, x=0.0, y=0.0, n_=28: [(x + r * math.cos(TAU * q / n_), y + r * math.sin(TAU * q / n_)) for q in range(n_)]
            wedge = lambda r, x=-0.955, y=-0.955, a0=0.0, a1=math.pi / 2: [(x, y)] + [(x + r * math.cos(a0 + (a1 - a0) * q / 16), y + r * math.sin(a0 + (a1 - a0) * q / 16)) for q in range(17)]
            if k == "quarter":
                piece(wedge(1.86), c1)
                put(wedge(1.02), c2)
                if (turn + int(far * 7)) % 2:
                    put(wedge(0.46), c0)
            elif k == "round":
                piece(ring(0.78), c1, True)
                put(ring(0.40), c2, 0, 0, True)
            elif k == "ring":
                piece(ring(0.80), c1, True)
                put(ring(0.50), c0, 0, 0, True)
                put(ring(0.24), c2, 0, 0, True)
            elif k == "half":
                piece(wedge(0.93, 0.0, -0.955, 0.0, math.pi), c1)
                piece(wedge(0.93, 0.0, 0.955, math.pi, TAU), c2)
            elif k == "tri":
                piece([(-0.955, -0.955), (0.955, -0.955), (-0.955, 0.955)], c1)
                if int(far * 9) % 2:
                    put([(-0.955, -0.955), (0.05, -0.955), (-0.955, 0.05)], c2)
            elif k == "arcs":
                for x, y, a0 in ((-0.955, -0.955, 0.0), (0.955, 0.955, math.pi)):
                    o = [(x + 1.27 * math.cos(a0 + math.pi / 2 * q / 14), y + 1.27 * math.sin(a0 + math.pi / 2 * q / 14)) for q in range(15)]
                    o += [(x + 0.64 * math.cos(a0 + math.pi / 2 * q / 10), y + 0.64 * math.sin(a0 + math.pi / 2 * q / 10)) for q in range(10, -1, -1)]
                    piece(o, ink[(0 if fold != "free" else seed) % len(ink)] if ink[(0 if fold != "free" else seed) % len(ink)] != c0 else c1)
            else:
                piece([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)], c1)
    of = {"quarter": "Quarter Circle", "round": "Circle", "tri": "Triangle", "arcs": "Curved Path"}.get(laid, "Geometric")
    how = "Kaleidoscope" if fold == "star" else "Mosaic"
    title = f"{of} Tile {how} in {name} Colors, Abstract Geometric Toy Tile Pattern, Modern Bauhaus Style Background"
    return doc, _say("brick_tiles", f"{of} Tile {how}", title, [f"{of} Tile {how}", "Geometric Tile Pattern", "Toy Tile Background"], f"Flat toy tiles laid as a {how.lower()}.", ["pattern", "tiles", "mosaic", "kaleidoscope", "geometric", "bauhaus", "abstract", "background", "mid century", "modern", "wallpaper"], use[:6], bg)


STYLES = {"brick_afloat": "Toy brick shapes that float together", "brick_twist": "Twisted towers of toy plates", "brick_gears": "Toy gears that turn each other", "brick_layers": "Colored toy brick layers, cut open", "brick_tiles": "Patterns of toy tiles (kaleidoscope)"}
GENERATORS = {"brick_afloat": brick_afloat, "brick_twist": brick_twist, "brick_gears": brick_gears, "brick_layers": brick_layers, "brick_tiles": brick_tiles}
_SOME = ("brk_many", "How many", {**_ANY, "few": "A few, large", "some": "Some", "many": "Many, small"})
_BEHIND = ("brk_scene", "Background", {**_ANY, "plain": "Plain", "rays": "Rays", "swirl": "Swirl", "rings": "Rings", "dots": "Dots", "clouds": "Clouds"})
OPTIONS = (
    (("brick_afloat",), [("brk_solid", "Shapes", {**_ANY, **SOLIDS}), ("brk_paint", "Colored", {**_ANY, **PAINTS}), _SOME, _BEHIND, *_SPARK, FILM, _COLORS, _BACK, _TONE]),
    (("brick_twist",), [("brk_plate", "The plates", {**_ANY, **PLATES}), ("brk_tower", "Towers", {**_ANY, **TOWERS}), ("brk_grown", "Grown", {**_ANY, "mixed": "A mix", **GROWN}), _BEHIND, FILM, _COLORS, _BACK, _TONE]),
    (("brick_gears",), [("brk_board", "The board", {**_ANY, **BOARDS}), _SOME, FILM, _COLORS, _BACK, _TONE]),
    (("brick_layers",), [("brk_cut", "Cut into", {**_ANY, **CUTS}), _BEHIND, FILM, _COLORS, _BACK, _TONE]),
    (("brick_tiles",), [("brk_laid", "Pieces", {**_ANY, **LAID}), ("brk_fold", "Laid", {**_ANY, **FOLDS}), _SOME, FILM, _COLORS, _BACK, _TONE]),
)
