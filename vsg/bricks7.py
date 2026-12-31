"""Toy brick letters afloat (type a word), with as much to choose as the metal logos have: many kinds of letters (true fonts as well), an edge or
sides of another colour, letters that drip, balls of bricks that go round the word, ways to move and to stand. The effects, the lightning, the fire and
the wax of the logos go on them too: the design tells where its letters and its balls are (doc.parts, bolts.tell)."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw

from . import anim, bolts, glide, iso, params, pixelfont
from . import bricks9 as more
from .bricks import PLATE, WORDS, _ANY, _BACK, _COLORS, _FINISH, _TONE, _apart, _colors, _pick, _say
from .bricks8 import SIZES, brick as loose_brick, layers
from .bricks5 import SKINS, Film, _cells, _grid, _lump, _one_ramp, _set, _skin, _soft, _stars, _turn
from .core import Doc, Path, Shape, luminance, mix, shade
from .glide import ONLY

TAU = math.tau
TYPES = {"puffy": "Puffy", "slim": "Slim", "block": "Square blocks", "chunky": "Chunky sans", "round": "Round balloon", "slab": "Slab serif", "poster": "Tall poster", "groovy": "Groovy seventies", "fat": "Fat display",
         "roman": "Roman capitals", "marker": "Marker pen", "black": "Blackletter", "thorny": "Thorny (metal band)"}
FONT = {"chunky": "montserrat_bold", "round": "fredoka", "slab": "arvo", "poster": "bebas", "groovy": "shrikhand", "fat": "abril", "roman": "cinzel", "marker": "permanent_marker", "black": "blackletter"}
SOFT = {"puffy", "slim", "round", "thorny", "groovy", "marker"}               # rounded front; the others are cut out of a slab
TRIMS = {"none": "One color", "sides": "Sides of another color", "edge": "An edge of another color", "both": "Edge and sides"}
DRIPS = {"none": "None", "some": "Some", "many": "A lot"}
BALLS = {"none": "None", "blobs": "Soft blobs", "eyes": "Eyeballs", "planets": "Planets", "hearts": "Hearts", "stars": "Stars", "mixed": "A mix", "clay": "Claymation blobs", "clay_dots": "Claymation blobs, dithered", "clay_bricks": "Claymation and brick blobs"}
FORMS = {"solid": "Solid", "tiers": "Stepped, like a pyramid", "hollow": "Hollow outlines", "crumble": "Falling apart", "cubes": "Toy cubes with letters"}
MORE = {"confetti": "Every brick another color", "candy": "Candy stripes", "checker": "Checkers", "leopard": "Leopard", "camo": "Camouflage", "layers": "Colored layers", "galaxy": "Galaxy", "cracks": "Glowing cracks"}
BITS = {"some": "A few, drifting", "many": "Many layers, drifting", "clay": "Many layers, bricks and clay", "fall": "Many layers, falling", "none": "None"}
TOPS = {"none": "Nothing", "slime": "Slime runs down", "lava": "Lava", "gold": "Liquid gold", "moss": "Moss and flowers", "snow": "Snow and icicles", "icing": "Icing with sprinkles", "flames": "Flames of bricks"}
MOVES = {"orbit": "Round the word", "hover": "Hover about", "hop": "Hop up and down"}
DANCES = {"wave": "A slow wave", "hop": "They hop, one after another", "spin": "They spin round", "rock": "They rock to the beat", "sway": "They sway", "still": "They only breathe"}
LINES = {"straight": "Straight", "arch": "An arch", "stairs": "Upstairs", "loose": "Loosely thrown"}
FINE = 5                                                                      # so many dots to a stud in the pictures of the letters


# ------------------------------------------------------------------ what a letter looks like from the front
def _dots(q):
    G = pixelfont.G.get(q)
    if not G:
        return None
    D = [(c, 6 - r) for r, row in enumerate(G) for c, on in enumerate(row) if on == "1"]
    x0 = min(p[0] for p in D)
    return [(x - x0, y) for x, y in D]


def _lines(D):
    """The strokes of a pixel letter: lines between dots that touch, slanting ones only where nothing else joins them."""
    have, out = set(D), []
    for x, y in D:
        near = [(x + 1, y), (x, y + 1)] + [(x + a, y + 1) for a in (-1, 1) if (x + a, y) not in have and (x, y + 1) not in have]
        got = [p for p in near if p in have]
        out += [((x, y), p) for p in got] or [((x, y), (x, y))]
    return out


@functools.lru_cache(maxsize=256)
def _letter(q, kind, tall, seed=0):
    """(how deep each dot lies inside the letter, in studs, below 0 outside; its width in studs). Rows run upwards from the foot."""
    room = 5                                                                  # studs left free all round
    if q.startswith("logo:"):                                                 # a logo of the user's own, in one piece
        from . import ownlogo
        U = ownlogo.rings(q[5:])
        X, Y = [p[0] for r in U for p in r], [p[1] for r in U for p in r]
        k = min(tall * 1.5 / (max(Y) - min(Y)), 92 / (max(X) - min(X))) * FINE
        w, h = int((max(X) - min(X)) * k) + 2 * room * FINE, int((max(Y) - min(Y)) * k) + 2 * room * FINE
        M = Image.new("1", (w, h))
        for r in U:
            one = Image.new("1", (w, h))
            ImageDraw.Draw(one).polygon([((x - min(X)) * k + room * FINE, h - ((y - min(Y)) * k + room * FINE)) for x, y in r], fill=1)
            M = ImageChops.logical_xor(M, one)
        return _depth(np.asarray(M, bool)) / FINE, w / FINE - 2 * room, room, room
    D = _dots(q)
    font = FONT.get(kind)
    if font is None and D is None:
        font = "montserrat_bold"
    if font:
        from . import fonts as F
        f = F.font(font)
        cmds = F._glyph(f, q) or F._glyph(f, "?")
        k = tall * FINE / f.CAP
        rings, cur = [], []
        for op, n in cmds:
            if op == "M":
                cur = [(n[0] * k, n[1] * k)]
                rings.append(cur)
            elif op == "L":
                cur.append((n[0] * k, n[1] * k))
            elif op == "C":
                x0, y0 = cur[-1]
                x1, y1, x2, y2, x3, y3 = (v * k for v in n)
                for i in range(1, 9):
                    t = i / 8
                    a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
                    cur.append((a * x0 + b * x1 + c * x2 + d * x3, a * y0 + b * y1 + c * y2 + d * y3))
        X, Y = [p[0] for r in rings for p in r], [p[1] for r in rings for p in r]
        x0, x1, y0, y1 = min(X), max(X), min(0, min(Y)), max(tall * FINE, max(Y))
        w, h = int(x1 - x0) + 2 * room * FINE, int(y1 - y0) + 2 * room * FINE
        M = Image.new("1", (w, h))
        for r in rings:
            one = Image.new("1", (w, h))
            ImageDraw.Draw(one).polygon([(x - x0 + room * FINE, y - y0 + room * FINE) for x, y in r], fill=1)
            M = ImageChops.logical_xor(M, one)
        foot, wide = (room * FINE - y0) / FINE, (x1 - x0) / FINE
    else:
        fat = {"slim": 0.52, "thorny": 0.50}.get(kind, 0.74)                  # half a stroke, in dots of the letter
        pitch = tall / (7 if kind == "block" else 6 + 2 * fat)
        off = 0 if kind == "block" else fat
        cols = max(p[0] for p in D) + (1 if kind == "block" else 0)
        wide = (cols + 2 * off) * pitch
        w, h = int((wide + 2 * room) * FINE), int((tall + 2 * room) * FINE)
        M = Image.new("1", (w, h))
        dr = ImageDraw.Draw(M)
        at = lambda x, y: ((room + (x + off) * pitch) * FINE, (room + (y + off) * pitch) * FINE)
        if kind == "block":
            for x, y in D:
                a, b = at(x, y), at(x + 1, y + 1)
                dr.rectangle([*a, *b], fill=1)
        else:
            r = fat * pitch * FINE
            for p, s in _lines(D):
                a, b = at(*p), at(*s)
                dr.line([a, b], fill=1, width=int(2 * r))
                for x, y in (a, b):
                    dr.ellipse([x - r, y - r, x + r, y + r], fill=1)
            if kind == "thorny":
                g = random.Random(f"{q}{seed}")
                many = {}
                for p, s in _lines(D):
                    many[p] = many.get(p, 0) + 1
                    many[s] = many.get(s, 0) + 1
                cx, cy = cols / 2, 3
                for (x, y), n in sorted(many.items()):
                    end = n <= 1
                    if not end and g.random() > 0.30:
                        continue
                    dx, dy = (x - cx) * 0.7 + g.uniform(-0.6, 0.6), (y - cy) * 0.8 + g.uniform(-0.5, 0.5)
                    if abs(dx) + abs(dy) < 0.3:
                        continue
                    L = math.hypot(dx, dy)
                    dx, dy = dx / L, dy / L
                    far = (g.uniform(1.5, 2.2) if end else g.uniform(0.9, 1.6)) * pitch * FINE
                    a, z = at(x, y), r * 0.80
                    tip = (a[0] + dx * (far + r), a[1] + dy * (far + r))
                    bend = g.uniform(-0.35, 0.35) * far
                    mid = (a[0] + dx * (r + far * 0.45) - dy * bend, a[1] + dy * (r + far * 0.45) + dx * bend)
                    dr.polygon([(a[0] - dy * z, a[1] + dx * z), (mid[0] - dy * z * 0.45, mid[1] + dx * z * 0.45), tip, (mid[0] + dy * z * 0.45, mid[1] - dx * z * 0.45), (a[0] + dy * z, a[1] - dx * z)], fill=1)
        foot = room
    return _depth(np.asarray(M, bool)) / FINE, wide, foot, room


def _depth(M):
    """How far each dot is from the outline: above 0 inside. (By hand: the phone page has neither OpenCV nor SciPy.)"""
    big = 1e6

    def far(on):                                                              # squared distance to the nearest dot that is on: columns first, then rows
        h, w = on.shape
        up = np.where(on, 0.0, big)
        for i in range(1, h):
            up[i] = np.minimum(up[i], up[i - 1] + 1)
        for i in range(h - 2, -1, -1):
            up[i] = np.minimum(up[i], up[i + 1] + 1)
        sq = np.minimum(up, 1e3) ** 2
        off = (np.arange(w)[:, None] - np.arange(w)[None, :]) ** 2
        return np.sqrt(np.stack([(row[None, :] + off).min(1) for row in sq]))
    return np.where(M, far(~M) - 0.5, 0.5 - far(M))


def _look_up(A, x, y):
    """The picture A at the places (x, y), between its dots; far outside of it: -9."""
    h, w = A.shape
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    ok = (i >= 0) & (j >= 0) & (i < w - 1) & (j < h - 1)
    i, j = np.clip(i, 0, w - 2), np.clip(j, 0, h - 2)
    a, b = x - i, y - j
    v = (A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b
    return np.where(ok, v, -9.0)


@functools.lru_cache(maxsize=256)
def _heights(key):
    """(how far below the open air over it a place inside the letter is, how far above the letter a place outside is), both in studs."""
    M = _letter(*key)[0] > 0
    M = np.vstack([M, np.zeros((12 * FINE, M.shape[1]), bool)])               # room over it for what stands there
    y = np.arange(M.shape[0])[:, None]
    over = np.minimum.accumulate(np.where(M, 10 ** 6, y)[::-1], 0)[::-1] - y
    under = y - np.maximum.accumulate(np.where(M, y, -10 ** 6), 0)
    return np.where(M, np.minimum(over, 99 * FINE), 0) / FINE, np.where(M, 0, np.minimum(under, 99 * FINE)) / FINE


def _wave(x, g, film, secs, n=4):
    """A soft uneven line over x that moves, about -1..1."""
    return sum(math.sin(0) + np.sin(x * g.uniform(0.35, 1.5) + g.uniform(0, TAU) + film.round(secs * g.uniform(0.7, 1.3), g.choice([-1, 1]), g.random()) * (secs < 50)) for _ in range(n)) / n * 1.6


# ------------------------------------------------------------------ a letter in bricks
def _body(film, look, tall, deep, soft, T, squash, drips, ph, trim, seed, top="none", key=None, form="solid"):
    """-> (cells filled, places on the letter itself, which part: 0 the front, 1 its edge, 2 its sides, middle)"""
    A, wide, foot, room = look
    hang = tall * 0.42 if drips else 0
    crown = tall * 0.50 if top == "flames" else 1.5 if top != "none" else 0
    tall_ = A.shape[0] / FINE - 2 * room if key and key[0].startswith("logo:") else tall
    if form == "cubes":
        return _cube(film, look, tall, T, squash)
    n = int(math.ceil((wide * abs(math.cos(0.35)) + 2 * deep + 3) / 2)) * 2 + 2
    n = max(n, int(math.ceil(max(wide * abs(T[0, 0]) + 2 * deep * abs(T[0, 1]), wide * abs(T[1, 0]) + 2 * deep * abs(T[1, 1])) / 2)) * 2 + 4)
    high = (tall_ + 2 * room * 0.8 + hang + 2 * crown) * 1.12
    P = _grid(n, high)
    up = P.shape[2] * PLATE / 2
    Q = (P - [0, 0, up]) @ T
    x, y, z = Q[..., 0] / math.sqrt(squash), Q[..., 1], Q[..., 2] / squash + tall_ / 2 - hang * 0.5
    d = _look_up(A, (x + wide / 2 + room) * FINE - 0.5, (z + foot) * FINE - 0.5)
    lump = 0.16 * np.sin(0.9 * x + film.off(3)) * np.sin(0.8 * z + film.off(3)) if film.rate != "smooth" else 0.0
    d = d + (lump + film.off(0.05) if soft else film.off(0.04))
    if soft:
        r = 2.1
        half = deep * np.sqrt(np.clip(1 - (1 - np.clip(d, 0, r) / r) ** 2, 0, 1))
    else:
        half = np.full(d.shape, deep)
    if form == "tiers":                                                       # every step a course of bricks further out
        most = max(1.0, float(A.max()))
        half = deep * np.clip(0.28 + 0.27 * np.floor(d / most * 3.6), 0.28, 1.09)
    on = (d > 0) & (np.abs(y) <= half + 0.15)
    if form == "hollow":
        on &= (d < max(0.95, 0.30 * float(A.max()))) & (np.abs(y) < deep * 0.62)
    elif form == "crumble":                                                   # whole pieces are gone at one end, and fly off
        i, j, k = np.floor(x / 2).astype(int), np.floor(y / 2).astype(int), np.floor(z / 1.2).astype(int)
        h = ((i * 73856093 ^ j * 19349663 ^ k * 83492791 ^ seed * 2654435) % 1009) / 1009
        far = np.clip((x / max(wide, 1) + 0.5) * 0.75 + (z / tall) * 0.55 - 0.42, 0, 1)      # more and more to the upper right
        on &= h > far * 0.92
        loose = (d <= 0) & (d > -4.6) & (np.abs(y) < deep + 1) & (h < 0.11 * far * (1 + d / 4.6) + 0.02 * (far > 0.2)) & (far > 0.08)
        on |= loose
    if drips:                                                                 # they grow, get heavy, and let go
        g = random.Random(seed)
        for _ in range(drips):
            u = g.uniform(0.12, 0.88) * wide
            i = int((u + room) * FINE)
            col = A[:, min(max(i, 0), A.shape[1] - 1)]
            low = np.nonzero(col > 0.4)[0]
            if not len(low):
                continue
            j = low[0] / FINE - foot                                           # the foot of the letter there
            q = (film.round(g.choice([4, 5, 6]), 1, g.random()) / TAU) % 1.0
            long, fat = hang * 0.62 * math.sin(math.pi * min(1.0, q / 0.8)) ** 1.0 * g.uniform(0.6, 1.0), g.uniform(0.75, 1.15)
            dx, dz = x + wide / 2 - u, z - j
            k = np.clip(-dz / max(long, 0.1), 0, 1)
            thin = fat * (1.05 - 0.45 * np.sin(np.pi * k * 0.9) + 0.35 * k ** 4)
            on |= (np.sqrt(dx ** 2 + y ** 2 + np.maximum(-dz - long, 0) ** 2) < thin) & (dz < 0.8)
            if q > 0.8:                                                       # the drop falls
                f = (q - 0.8) / 0.2
                on |= dx ** 2 + y ** 2 + (dz + long + hang * 0.62 * f * f + 1.0) ** 2 < (fat * 1.05) ** 2
    part = np.zeros(d.shape, int)
    if trim in ("edge", "both"):
        part = np.where((d < (0.95 if not soft else 0.8)) & (d > -5), 1, part)
    if trim in ("sides", "both"):
        part = np.where(y < (0.25 if soft else deep - 1.05), 2, part)
    if top != "none":
        In, Out = _heights(key)
        px, py = (x + wide / 2 + room) * FINE - 0.5, (z + foot) * FINE - 0.5
        inn, out = _look_up(In, px, py), _look_up(Out, px, py)
        out = np.where(out <= 0, 99, out)                                     # (nothing of the letter under it)
        g = random.Random(seed + 5)
        if top == "flames":                                                   # tongues that stand on the letter and lick
            lick = _wave(x, g, film, 2.2) * 0.55 + _wave(x * 1.9, g, film, 1.4) * 0.45
            tip = crown * np.clip(0.44 + 0.72 * lick + film.off(0.05), 0.08, 1.15)
            u = out / tip
            here = (out < 98) & (u < 1) & (np.abs(y + 0.25 * np.sin(z * 0.9 + film.off(2))) < deep * 1.02 * np.sqrt(np.clip(1 - u ** 1.6, 0, 1))) & ~on
            part = np.where(here, np.where(u < 0.30, 5, np.where(u < 0.62, 4, 3)), part)
            on = on | here
        else:
            runs = {"lava": 0.40, "gold": 0.34, "moss": 0.17, "slime": 0.36, "icing": 0.24, "snow": 0.10}[top] * tall
            line = _wave(x * (1.0 if top != "snow" else 0.8), g, film, 7.0 if top in ("slime", "lava", "gold") else 99)
            low = 1.3 + runs * np.clip(0.30 + 0.75 * line, 0.02, 1.0) ** (1.6 if top in ("slime", "lava", "gold") else 1.1)
            coat = on & (inn > 0) & (inn < low)
            over = (out < (1.25 if top == "snow" else 0.85)) & (np.abs(y) < deep + 0.4) & ~on
            bulge = (d > 0) & (inn > 0) & (inn < low - 0.3) & (y > 0) & (y < (half if soft else deep) + 0.95) & ~on      # it lies on the front
            part = np.where(coat | over | bulge, 3, part)
            if top in ("slime", "gold"):                                      # a light runs down it
                part = np.where((coat | bulge) & (inn > low - 1.3), 4, part)
                if top == "gold":
                    part = np.where((coat | over | bulge) & (np.abs(np.sin(0.8 * x + 0.35 * z + film.round(5))) > 0.93), 4, part)
            elif top == "lava":                                               # hot at its fronts, a crust where it lies
                a = np.sin(1.1 * x + film.round(6) + 1.3 * np.sin(0.8 * y)) * np.sin(0.9 * y + 0.7 * z)
                part = np.where((coat | over | bulge) & (a > 0.30) & (inn < low - 1.6), 5, part)
                part = np.where((coat | bulge) & (inn > low - 1.4), 4, part)
            elif top == "moss":
                a, b, c = np.floor(x).astype(int), np.floor(y).astype(int), np.floor(z / 0.8).astype(int)
                bit = (a * 73856093 ^ b * 19349663 ^ c * 83492791) % 41
                part = np.where((coat | over | bulge) & (bit % 3 == 0), 4, part)
                part = np.where(over & (bit < 4), 5 + bit % 3, part)
            elif top == "icing":
                a, b, c = np.floor(x * 0.9).astype(int), np.floor(y * 0.9).astype(int), np.floor(z * 1.15).astype(int)
                bit = (a * 73856093 ^ b * 19349663 ^ c * 83492791) % 23
                part = np.where((coat | over | bulge) & (bit < 3), 6 + bit, part)
            else:                                                             # icicles hang from the undersides
                for _ in range(max(2, int(wide / 3.2))):
                    u = g.uniform(0.06, 0.94) * wide
                    col = A[:, min(max(int((u + room) * FINE), 0), A.shape[1] - 1)] > 0.3
                    feet = np.nonzero(col[1:] & ~col[:-1])[0]
                    if not len(feet):
                        continue
                    j, long = feet[g.randrange(len(feet))] / FINE - foot, g.uniform(1.6, 4.6)
                    k = (j + 0.4 - z) / long
                    ice = (k > 0) & (k < 1) & (np.hypot(x + wide / 2 - u, y - g.uniform(-0.5, 0.5) * deep) < 0.95 * (1 - k) + 0.12) & ~on
                    part = np.where(ice, 4, part)
                    over = over | ice
            on = on | over | bulge
    return on, np.stack([x, y, z - tall_ / 2], -1), part, (n / 2, n / 2, up), np.clip(np.floor(d / max(1.0, float(A.max())) * 3.6), 0, 3).astype(int) if form == "tiers" else None


def _cube(film, look, tall, T, squash):
    """The letter on the three sides that we see of a toy cube, raised by one stud."""
    A, wide, foot, room = look
    S = tall * 0.50
    n = int(math.ceil(S * 2.9 / 2)) * 2 + 4
    P = _grid(n, S * 2 * 1.35 + 3)
    up = P.shape[2] * PLATE / 2
    Q = (P - [0, 0, up]) @ T
    x, y, z = Q[..., 0] / math.sqrt(squash), Q[..., 1] / math.sqrt(squash), Q[..., 2] / squash
    k = min(1.0, 1.42 * S / max(wide, 1), 1.42 * S / tall)
    print_ = lambda a, b: _look_up(A, (a / k + wide / 2 + room) * FINE - 0.5, (b / k + tall / 2 + foot) * FINE - 0.5) > 0
    ax, ay, az = np.abs(x), np.abs(y), np.abs(z)
    big = np.maximum(np.maximum(ax, ay), az)
    body = (big < S) & (ax + ay + az < 2.72 * S)                              # its corners are cut
    front, right, top = (np.maximum(ax, az) < S - 1.2) & (y > 0), (np.maximum(ay, az) < S - 1.2) & (x > 0), (np.maximum(ax, ay) < S - 1.2) & (z > 0)
    raised = front & (y >= S) & (y < S + 0.95) & print_(x, z) | right & (x >= S) & (x < S + 0.95) & print_(-y, z) | top & (z >= S) & (z < S + 0.75) & print_(x, -y)
    side = (np.maximum(ax, az) < S - 1.3) & (ay > S - 1.6) | (np.maximum(ay, az) < S - 1.3) & (ax > S - 1.6) | (np.maximum(ax, ay) < S - 1.3) & (az > S - 1.6)
    part = np.where(raised, 2, np.where(body & ~side, 1, 0))
    return body | raised, Q, part, (n / 2, n / 2, up), None


def _more_skin(kind, on, Q, tall, wide, c, use, bg, seed):
    """Patterns only for letters: (which colour, the colours)."""
    x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    g = random.Random(seed)
    dice = lambda *k: (sum(q * m for q, m in zip(k, (73856093, 19349663, 83492791))) ^ seed * 40503) % 997
    whole = lambda q: np.floor(q).astype(int)
    if kind == "confetti":
        row = whole(z / 1.2)
        return dice(whole((x + row % 2) / 2), whole(y / 2), row) % len(use), list(use)
    if kind == "candy":
        other = "#FBFAF5" if luminance(c) < 0.6 else shade(c, -0.5)
        return (whole((x + z * 0.9 + y * 0.5) / 2.6) % 2).astype(int), [c, other]
    if kind == "checker":
        other = shade(c, 0.45) if luminance(c) < 0.35 else shade(c, -0.40)
        return (whole(x / 2.4) + whole(z / 2.4) + whole(y / 2.4)) % 2, [c, other]
    if kind == "layers":
        return whole((z / tall + 0.5) * 10) % len(use), list(use)
    if kind == "camo":
        f = np.sin(0.55 * x + g.uniform(0, 6) + 1.6 * np.sin(0.45 * z + g.uniform(0, 6))) + np.sin(0.62 * z + g.uniform(0, 6) + 1.4 * np.sin(0.5 * y + 0.4 * x))
        return np.digitize(f, (-0.75, 0.15, 0.95)), [shade(c, -0.45), shade(c, -0.18), c, mix(c, "#EADFC2", 0.45)]
    if kind == "galaxy":
        f = np.sin(0.42 * x + 1.7 * np.sin(0.36 * z + g.uniform(0, 6)) + 0.3 * y) + 0.6 * np.sin(0.8 * z - 0.5 * x + g.uniform(0, 6))
        idx = np.digitize(f, (-0.7, 0.1, 0.8))
        star = dice(whole(x), whole(y), whole(z / 0.8)) < 34
        deep = "#241B5E" if luminance(bg) > 0.06 else "#3B2C93"
        return np.where(star, 4, idx), [deep, mix(deep, c, 0.40), mix("#B43CFF", c, 0.35), mix("#39D0FF", c, 0.30), "#FFFFFF"]
    pts = np.array([[g.uniform(-wide / 2 - 1, wide / 2 + 1), g.uniform(-3, 3), g.uniform(-tall / 2 - 1, tall / 2 + 1)] for _ in range(max(6, int(wide * tall / (6.5 if kind == "leopard" else 20))))])
    spots, V = pts.astype(np.float32), Q[on].astype(np.float32)               # only where there is something, one point after another: a large logo has a million cells
    one, two = np.full(len(V), 1e9, np.float32), np.full(len(V), 1e9, np.float32)
    for a, b, e in spots:
        q = (V[:, 0] - a) ** 2 + (V[:, 1] - b) ** 2 * 0.5 + (V[:, 2] - e) ** 2
        two = np.where(q < one, one, np.minimum(two, q))
        one = np.minimum(one, q)
    near, gap = np.zeros(on.shape, np.float32), np.zeros(on.shape, np.float32)
    near[on], gap[on] = np.sqrt(one), np.sqrt(two) - np.sqrt(one)
    if kind == "leopard":
        base = mix(c, "#F2B45A", 0.35)
        ring = (near > 0.55) & (near < 1.25) & (gap > 0.35) & (dice(whole(x * 0.8), 0, whole(z * 0.8)) > 260)
        return np.where(ring, 2, np.where(near <= 0.55, 1, 0)), [base, shade(base, -0.28), "#2A1C16"]
    rock = shade(c, -0.66)                                                    # cracks
    return np.where(gap < 0.42, 2, np.where(gap < 0.95, 1, 0)), [rock, mix(c, "#FF5A14", 0.35), "#FFD04A"]


def _ball(kind, film, R, c, use, own, ph, turn):
    """A ball of bricks: (cells, middle)."""
    n = int(math.ceil(R * 2.2 / 2)) * 2
    P = _grid(n, R * 2.2)
    up = P.shape[2] * PLATE / 2
    V = P - [0, 0, up]
    mid = (n / 2, n / 2, up)
    if kind == "blobs":
        on, _q = _lump(own, None, film, V, R, turn, ph)
        return _cells(on < 0, np.zeros(on.shape, int), [c]), mid
    far = np.sqrt((V ** 2).sum(-1)) + 1e-6
    if kind == "eyes":
        a = 0.55 * math.sin(film.round(5, 1, ph)) + film.off(0.05)
        look = np.array([math.cos(math.pi / 4 + a), math.sin(math.pi / 4 + a), 0.30 + 0.25 * math.sin(film.round(4, 1, ph + 0.3))])
        cos = (V @ (look / np.linalg.norm(look))) / far
        return _cells(far < R, np.where(cos > 0.945, 2, np.where(cos > 0.80, 1, 0)), ["#FBFAF5", c, "#17181F"]), mid
    if kind == "planets":
        Q = V @ _turn(film.round(8, 1, ph), 0.35)
        other = own
        if R > 4.5:
            size = R / 1.7
            r = np.sqrt(Q[..., 0] ** 2 + Q[..., 1] ** 2) / size
            ring = (np.abs(Q[..., 2]) < 0.42) & (r > 1.28) & (r < 1.68)
        else:
            size, ring = R, np.zeros(far.shape, bool)
        idx = ((Q[..., 2] / size + 1) * 2.6 + 0.2 * np.sin(np.arctan2(Q[..., 1], Q[..., 0]) * 2)).astype(int) % 3
        return _cells((far < size) | ring, np.where(ring, 3, idx), [c, shade(c, 0.26), other, shade(other, 0.2)]), mid
    from .bricks5 import _solid
    T = _turn(-math.pi / 4 * 0 + 0.5 * math.sin(film.round(5, 1, ph)) + film.off(0.05), 0)
    on = _solid("heart" if kind == "hearts" else "star", V @ T / R) < 0
    return _cells(on, np.zeros(on.shape, int), [c]), mid


def _clay(film, own, ph, R, c, dots, turn, n=None):
    """A blob of clay, not of bricks: pictures of how light it is. -> put(doc, layer, X, Y, stud) lays it down in shapes."""
    from .geoart61 import _march
    C, S = own
    g = random.Random(int(ph * 1e6))
    p = [[math.sin(film.round(5 + (i + j) % 3, 1, ph + 0.37 * i + 0.21 * j)) + film.off(0.22) for j in range(4)] for i in range(len(S))]
    A, B = _turn(turn, 0.0), _tip(0.5 * math.sin(film.round(7, 1, ph)), 0.4 * math.sin(film.round(9, 1, ph)))
    P = np.array([(q + 0.085 * np.array(w[:3])) @ A.T @ B.T for q, w in zip(C, p)])
    r = np.array([s * (1 + 0.10 * w[3]) for s, w in zip(S, p)])
    n = n or (56 if dots else 120)
    u = n / 2.24
    light = np.array([-0.50, -0.66, -0.56])
    hit, pics = _march(g, [(x, -z, -y) for x, y, z in P], r, 0.20, light / np.linalg.norm(light), n, n, u, 0.024)
    v = np.where(hit, pics[0], 0.0)
    ramp = [shade(c, -0.62), shade(c, -0.42), shade(c, -0.22), c, shade(c, 0.24), shade(c, 0.50), mix(c, "#FFFFFF", 0.80)]

    def put(doc, layer, X, Y, stud):
        k = 2.24 * R * stud / n                                               # a dot of the picture on the page
        at = lambda x, y: (X + (x - n / 2) * k, Y + (y - n / 2) * k)
        if dots:                                                              # printed in a few colours, as old computers did
            lo, hi = np.percentile(v[hit], (2, 99)) if hit.any() else (0, 1)
            q = np.clip((v - lo) / max(1e-6, hi - lo), 0, 1) * 5.2
            b = np.tile(bolts.BAYER, (n // 8 + 1, n // 8 + 1))[:n, :n]
            I = np.clip(np.floor(q + b), 0, 5).astype(int)
            pal = [ramp[0], ramp[1], ramp[2], ramp[3], ramp[4], ramp[6]]
            for i in range(6):
                cmds = []
                for y in range(n):
                    row = hit[y] & (I[y] == i) if i else hit[y]
                    e = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(int), [0]])))
                    for x0, x1 in zip(e[::2], e[1::2]):
                        (a, t), (z, f) = at(x0, y), at(x1, y + 1.03)
                        cmds += [("M", a, t), ("L", z, t), ("L", z, f), ("L", a, f), ("Z",)]
                if cmds:
                    doc.add(layer, Shape(Path(cmds), fill=pal[i]))
            return
        lo, hi = np.percentile(v[hit], (1, 99.5)) if hit.any() else (0, 1)
        q = np.clip((v - lo) / max(1e-6, hi - lo), 0, 1)
        fill = q.copy()                                                       # its light goes on a little past its edge, so the steps of light run up to it
        known = hit.copy()
        for _ in range(4):
            Z, N = np.pad(fill * known, 1), np.pad(known.astype(float), 1)
            s, m = (sum(T[1 + a:n + 1 + a, 1 + b:n + 1 + b] for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))) for T in (Z, N))
            new = ~known & (m > 0)
            fill = np.where(new, s / np.maximum(m, 1), fill)
            known |= new
        from .flames import _soft as blur
        edge = blur(hit.astype(np.float32), 0.8)
        fill = blur(fill.astype(np.float32), 1.0)
        steps = 28
        import pyclipper as pc

        from .geoart import AND
        from .geoart63 import _loops
        from .overprint import _clip
        G = lambda F, lv: pc.SimplifyPolygons([[(int(x * 1000), int(y * 1000)) for x, y in r] for r in _loops(F, lv) if len(r) > 5], pc.PFT_EVENODD)
        body = G(edge, 0.5)
        for i in range(steps):
            lv = i / steps
            T = body if not i else _clip(G(fill, lv), body, AND)
            if not T:
                continue
            j = min(5.999, (lv + 0.5 / steps) ** 0.9 * 6)
            a = int(j)
            cmds = []
            for ring in T:
                Q = [at(x / 1000 + 0.5, y / 1000 + 0.5) for x, y in ring]
                cmds += [("M", *Q[0])] + [("L", *q) for q in Q[1:]] + [("Z",)]
            doc.add(layer, Shape(Path(cmds), fill=mix(ramp[a], ramp[a + 1], j - a), evenodd=True))
    return put


# ------------------------------------------------------------------ the design
def _in_lines(word):
    lines = word.split()
    if len(lines) > 3:                                                        # three lines at most, about as long as one another
        want, out = len(word) / 3, [""]
        for q in lines:
            if len(out) < 3 and out[-1] and len(out[-1]) + len(q) > want + 1:
                out.append("")
            out[-1] = (out[-1] + " " + q).strip()
        lines = out
    return lines


def brick_volt(rng, W, H, pal=None):
    """The same letters, plain and puffy, with everything going on around them."""
    return brick_drift(rng, W, H, pal, "brick_volt")


def brick_fire(rng, W, H, pal=None):
    return brick_drift(rng, W, H, pal, "brick_fire")


def brick_drift(rng, W, H, pal=None, show="brick_drift"):
    p = params.get()
    if p.word_set < 15:                                                       # the first ones, as they were
        from .bricks6 import brick_drift as old
        return old(rng, W, H, pal)
    name, cols, bg = _colors(rng, pal, ("classic", "candy", "neon", "pastel", "retro", "ocean"))
    typed = " ".join("".join(q for q in params.typed() if q in pixelfont.G and q not in ".:-" or q in "!?&'+")[:24].split())
    word = typed or rng.choice(WORDS)
    lines = _in_lines(word)
    logo = None
    if p.logo:
        from . import ownlogo
        logo = p.logo if ownlogo.rings(p.logo) else None
    if logo:                                                                  # it stands there as one single letter
        lines, word = [[f"logo:{logo}"]], "Logo"
    kind = _pick("brk_type", rng.choice(["puffy", "puffy", *TYPES]))
    kind = kind if kind in TYPES else "puffy"
    skin = _pick("brk_skin", rng.choice(["plain", "plain", "plain", "dither", "swirl", "bands", "zebra", "fade", "fade"]))
    new = p.word_set >= 21
    skin = _pick("brk_skin", rng.choice(list(MORE))) if new and p.brk_skin == "auto" and rng.random() < 0.4 else skin
    form = _pick("brk_form", rng.choice(["solid"] * 7 + ["tiers", "tiers", "hollow", "crumble", "cubes", "cubes"]) if new else "solid")
    bits = _pick("brk_bits", rng.choice(["some", "many", "many", "fall"]) if new else "some")
    late = p.word_set >= 23
    full = late and show != "brick_drift"                                     # the letters keep it simple, the rest does not
    if full:
        kind = _pick("brk_type", rng.choice(["puffy", "puffy", "puffy", "round", "chunky", "groovy", "fat", "block"]) if p.brk_type == "auto" else kind)
        skin = _pick("brk_skin", rng.choice(["plain", "plain", "plain", "plain", "fade", "fade", "bands", "dither", "rainbow", "chrome", "candy", "iced"]) if p.brk_skin == "auto" else skin)
        form = _pick("brk_form", "solid" if p.brk_form == "auto" else form)
        bits = _pick("brk_bits", rng.choice(["many", "many", "clay", "clay", "fall"]) if p.brk_bits == "auto" else bits)
    elif late and p.brk_skin == "auto" and rng.random() < 0.25:
        skin = _pick("brk_skin", rng.choice(list(more.SKINS)))
    back = _pick("brk_scene", rng.choice([k for k in more.SCENES if k != "plain"] if full else ["plain"] * 8 + [k for k in more.SCENES if k != "plain"])) if late else "plain"
    trim = _pick("brk_trim", rng.choice(["none", "none", "sides", "sides", "edge", "both"] if kind not in SOFT else ["none", "none", "none", "sides", "edge"]))
    trim = _pick("brk_trim", "none") if skin == "iced" and p.brk_trim == "auto" else trim      # (the stones need all the room there is)
    drip = _pick("brk_drip", rng.choice(["none"] * 6 + ["some", "many"]))
    ball = _pick("brk_ball", rng.choice(["none", "none", "blobs", "eyes", "planets", "hearts", "stars", "mixed"] + (["clay", "clay", "clay_dots", "clay_bricks"] if p.word_set >= 17 else [])))
    top = _pick("brk_top", rng.choice(["none"] * 7 + ["slime", "snow", "icing", "flames"] + (["lava", "gold", "moss"] if p.word_set >= 21 else [])) if p.word_set >= 17 else "none")
    go = _pick("brk_ball_move", rng.choice(["orbit", "orbit", "hover", "hop"]))
    dance = _pick("brk_dance", rng.choice(["wave", "wave", "hop", "sway", "spin", "rock"]))
    line_ = _pick("brk_line", rng.choice(["straight", "straight", "straight", "arch", "stairs", "loose"]))
    if full:
        ball = _pick("brk_ball", rng.choice(["clay", "clay", "clay", "clay_bricks", "clay_dots", "all", "all", "bolts", "bolts", "donuts", "smileys", "mirror", "planets", "blobs"]) if p.brk_ball == "auto" else ball)
        top = _pick("brk_top", "none" if p.brk_top == "auto" else top)
        drip = _pick("brk_drip", "none" if p.brk_drip == "auto" else drip)
        dance = _pick("brk_dance", rng.choice(["wave", "wave", "wave", "sway", "hop"]) if p.brk_dance == "auto" else dance)
    elif late:
        ball = _pick("brk_ball", rng.choice([k for k in more.BALLS])) if p.brk_ball == "auto" and rng.random() < 0.30 else ball
        top = _pick("brk_top", "flames") if p.brk_top == "auto" and rng.random() < 0.12 else top
    use = _apart(cols, bg, 0.24)
    use = use if len(use) > 1 else use + [shade(use[0], 0.35 if luminance(bg) < 0.3 else -0.35)]
    rng.shuffle(use)
    film = Film(rng)
    doc = Doc(W, H, bg)
    for q in ("Behind", "Letters", "Front"):
        doc.layer(q)
    if back != "plain":
        more.scene(doc, back, film, random.Random(rng.random()), bg, use, W, H)
        doc.layers.sort(key=lambda q: q[0] != "Scene")
    elif luminance(bg) < 0.08:
        _stars(doc, random.Random(rng.random()), bg, W, H)
        doc.layers.sort(key=lambda q: q[0] not in ("Stars", "Scene"))
    many = max(1, len(word.replace(" ", "")))
    if p.logo and logo and form == "cubes":
        form = "solid"
    if form == "cubes":
        top, drip, trim = "none", "none", "none"
    if form == "crumble" and p.brk_top == "auto":
        top = "none"                                                          # (one of them is enough to still be read)
    if form in ("hollow", "crumble") and kind in ("slim", "thorny", "black", "roman"):
        kind = "chunky"                                                       # these need broad strokes
    if form == "hollow":
        kind, top = kind if kind in ("chunky", "puffy", "round", "fat", "block", "groovy") else "round", "none"
    tall = (27 if many <= 6 else 22) if form == "hollow" else 21 if many <= 6 else 18 if many <= 12 else 15                      # the height of a letter, in studs
    soft = kind in SOFT
    deep = {"slim": 1.9, "thorny": 1.8, "puffy": 2.7, "round": 3.1}.get(kind, 2.4) * tall / 20
    dice = random.Random(rng.random())
    seed = dice.randrange(10 ** 6)
    look = {q: _letter(q, kind, tall, seed) for q in sorted({q for L in lines for q in L}) if q != " "}
    C30 = iso.C30
    gap = {"thorny": 0.4}.get(kind, 1.3)
    across = (lambda q: tall * 1.52) if form == "cubes" else (lambda q: look[q][1] + 1.42 * deep)
    step = [[(across(q) + gap) * C30 if q != " " else tall * 0.42 for q in L] for L in lines]
    wide = max(sum(L) for L in step)
    big = max((v[1] for v in look.values()), default=8)
    if form == "cubes":
        look = {q: (v[0], v[1], v[2], v[3]) for q, v in look.items()}
        big = tall
    if logo:
        tall_ = look[lines[0][0]][0].shape[0] / FINE - 10
    extra = {"arch": 0.10 * wide, "stairs": 0.16 * wide, "loose": 0.12 * tall}.get(line_, 0)
    line = tall * (1.10 + (0.30 if drip != "none" else 0)) + big * 0.5 * iso.S30 + 1.2 * deep       # from line to line
    room = line * len(lines) + extra + big * 0.5 * iso.S30
    if top == "flames":
        line += tall * 0.22
        room += tall * 0.42 + (len(lines) - 1) * tall * 0.22
    if logo:
        room = line = tall_ * 1.05 + big * 0.62
    s = min(W * 0.84 / wide, H * 0.76 / room, min(W, H) * (0.60 if not logo else 0.86) / (tall + big * 0.5 if not logo else room)) * min(1.6, max(0.35, p.logo_size))
    m = min(W, H)
    # ---- everything there is: (how near, number, what it belongs to, where, how large, how it is made)
    things = []
    small = _apart(cols, bg, 0.16)
    area = W * H / m ** 2
    if bits in ("many", "fall", "clay"):                                              # from tiny ones far away to a few large ones before the word
        no = 100
        for q, d in layers(6, 0.16, 2.0):
            front, stud = d > 0.99, s * q
            for _ in range(max(2, int((34 - 26 * d if not front else 3.4) * area))):
                c, ph, form_, h = dice.choice(small), dice.random(), dice.choice(SIZES), dice.choice([1.2, 1.2, 0.4])
                e = 5 * stud
                x_, y_ = dice.uniform(0, W + 2 * e), dice.uniform(0, H + 2 * e)
                if front:                                                     # only at the edges: the word has to be read
                    x_ = dice.choice([dice.uniform(0, 0.10), dice.uniform(0.90, 1.0)]) * (W + 2 * e)
                turns = max(1, round(anim.seconds() * (0.05 + 0.22 * d))) if bits == "fall" and film.live else 0
                X = x_ - e + 0.10 * e * math.sin(film.glide(6, 1, ph))
                Y = (y_ + film.free * turns * (H + 2 * e) if turns else y_ + 0.14 * e * math.sin(film.glide(5, 1, ph * 3))) % (H + 2 * e) - e
                things.append((-9 + d if not front else 5, no, "Front" if front else "Behind", X, Y, stud, (mix(c, bg, 0.70 * (1 - d) ** 1.3), form_, h, d < 0.25)))
                no += 1
    if bits == "clay":                                                        # and small lumps of clay between them
        for i in range(int(9 * area)):
            ph, c, d = dice.random(), dice.choice(small), dice.uniform(0.25, 0.8)
            X = W * ((i * 0.618 + 0.13) % 1.0) + m * 0.02 * math.sin(film.glide(6, 1, ph))
            Y = H * dice.uniform(0.03, 0.97) + m * 0.03 * math.sin(film.glide(5, 1, ph * 3))
            own, R = _soft(dice), 2.2 + 3.2 * d
            things.append((-9 + d, 400 + i, "Behind", X, Y, s, lambda own=own, ph=ph, R=R, c=mix(c, bg, 0.5 * (1 - d)): (None, _clay(film, own, ph, R, c, False, film.round(7, 1, ph), 64))))
    for i in range(int(22 * area) if bits == "some" else 0):                                            # far behind: loose bricks
        near, c, ph, size_ = dice.uniform(0.35, 0.95), dice.choice(small), dice.random(), dice.choice([(1, 1), (2, 1), (1, 2), (2, 2), (2, 4), (4, 2)])
        X = W * dice.uniform(-0.03, 1.03) + m * 0.02 * near * math.sin(film.glide(6, 1, ph))
        Y = H * dice.uniform(-0.03, 1.03) + m * 0.03 * near * math.sin(film.glide(5, 1, ph * 3))
        things.append((-9 + near, 100 + i, "Behind", X, Y, s * near * 0.95, lambda c=c, size_=size_: ({(a, b, k): c for a in range(size_[0]) for b in range(size_[1]) for k in range(3)}, (size_[0] / 2, size_[1] / 2, 1.5 * PLATE))))
    balls = []
    if ball != "none":
        n = {"few": 3, "some": 6, "many": 11}.get(p.ball_many, dice.choice([4, 6, 8]) if ball[:4] != "clay" else dice.choice([6, 8, 9]))
        half = min(W * 0.46, wide * s * 0.56)
        for i in range(n):
            ph, a0, c = dice.random(), i / n, use[i % len(use)]
            what = ball if ball != "mixed" else dice.choice(["blobs", "eyes", "planets", "hearts", "stars"])
            what = ("clay", "blobs")[i % 2] if ball == "clay_bricks" else ("clay", "bolts", "donuts", "clay", "smileys", "gems", "clay", "mirror", "flowers", "clouds", "clay")[(i + seed) % 11] if ball == "all" else what
            clay = what.startswith("clay")
            R = tall * (dice.uniform(0.15, 0.24) if ball[:4] != "clay" else (0.24, 0.38, 0.30, 0.44, 0.27)[i % 5] * dice.uniform(0.9, 1.1)) * min(2.5, max(0.3, p.ball_scale))
            own = _soft(dice) if what == "blobs" or clay else dice.choice([q for q in use if q != c] or [shade(c, 0.4)])
            if go == "orbit":                                                 # round the word, before it and behind it
                a = film.glide(12, 1, a0)
                X, near = W / 2 + half * 1.02 * math.cos(a), math.sin(a)
                Y = H / 2 + room * s * (0.30 * math.sin(a) + 0.16 * math.sin(a + 1.1)) + tall * s * 0.10 * math.sin(film.glide(5, 1, ph))
                size = s * (1 + 0.22 * near)
            else:
                side = 1 if i % 2 else -1                                     # above and below it, and at its ends
                X = W * (0.08 + 0.84 * ((i + 0.5) / n)) + m * 0.02 * math.sin(film.glide(6, 1, ph))
                Y = H / 2 + side * min(H * 0.44, room * s * 0.62) * dice.uniform(0.92, 1.08)
                Y += -abs(math.sin(film.glide(3, 1, ph) / 1)) * tall * s * 0.26 if go == "hop" else m * 0.03 * math.sin(film.glide(5, 1, ph * 2))
                near, size = (0.5 if dice.random() < 0.5 else -0.5), s * dice.uniform(0.85, 1.1)
            if what in more.BALLS:                                            # finer bricks: one has to see what it is
                R, size = R * 2.0, size * 0.66
            balls.append((X, Y, R * size * 0.92, i))
            things.append((near, 60 + i, "Front" if near > 0 else "Behind", X, Y, size,
                           lambda what=what, R=R, c=c, own=own, ph=ph: (None, _clay(film, own, ph, R, c, what == "clay_dots", film.round(7, 1, ph))) if what.startswith("clay") else (more.ball if what in more.BALLS else _ball)(what, film, R, c, use, own, ph, film.round(7, 1, ph))))
    drops = {"some": 1, "many": 3}.get(drip, 0)
    trims = [q for q in [*use, shade(use[0], -0.4), "#F4F3EE", "#24262D"]]
    no = 0
    for i, L in enumerate(lines):
        x = W / 2 - sum(step[i]) * s / 2
        y0 = H / 2 + (i - (len(lines) - 1) / 2) * line * s
        for q, w in zip(L, step[i]):
            if q == " ":
                x += w * s
                continue
            own = random.Random(seed + 31 * no)
            ph, u = own.random(), (x + w * s / 2 - W / 2) / max(1.0, wide * s / 2)
            X, Y, near = x + w * s / 2, y0, 1.0
            beat = -0.11 * no
            if line_ == "arch":
                Y += extra * s * (u * u - 0.4)
            elif line_ == "stairs":
                Y -= extra * s * u * 0.5
            elif line_ == "loose":
                Y += extra * s * own.uniform(-1, 1)
            turn, nod, tip, squash = film.off(0.05), film.off(0.03), 0.0, 1.0
            if dance == "wave":
                Y += s * tall * 0.055 * math.sin(film.glide(4, 1, beat))
                turn += 0.20 * math.sin(film.round(5, 1, ph))
            elif dance == "hop":
                a = film.glide(2.4, 1, beat)
                Y -= s * tall * 0.20 * max(0.0, math.sin(a))
                squash = 1 + 0.10 * math.sin(film.round(2.4, 1, beat))
            elif dance == "spin":                                             # it faces us for a while, then goes round once
                f = (film.round(6, 1, beat * 0.6) / TAU) % 1.0
                f = min(1.0, f / 0.42) if film.live else 1.0
                turn += TAU * f * f * (3 - 2 * f)
            elif dance == "rock":
                tip = 0.20 * math.sin(film.round(1.5, 1, 0.5 * (no % 2)))
                Y -= s * tall * 0.05 * abs(math.sin(film.glide(1.5, 1, 0.0)))
            elif dance == "sway":
                turn += 0.34 * math.sin(film.round(5, 1, ph))
                nod += 0.12 * math.sin(film.round(4, 1, ph + 0.5))
                tip = 0.07 * math.sin(film.round(6, 1, ph))
            if line_ == "loose":
                tip += own.uniform(-0.18, 0.18)
            if form == "cubes":                                               # a cube stays square to its bricks, or its letters break up
                turn, nod, tip, squash = 0.0, 0.0, 0.0, 1.0
            near = 1 + 0.04 * math.sin(film.glide(5, 1, ph + 0.4))
            c = use[no % len(use)]

            def made(q=q, c=c, own=own, ph=ph, T=(turn, nod, tip), squash=squash, u=u, no=no):
                on, Q, part, mid, tier = _body(film, look[q], tall, deep, soft, _turn(T[0], 0) @ _tip(T[1], T[2]), squash, drops, ph, trim, seed + no, top, (q, kind, tall, seed), form)
                if form == "cubes":                                           # the letter in one colour, its cube in another
                    g = random.Random(seed + 77 * no)
                    face = g.choice([t for t in [*use, "#FBFAF5"] if _far(t, c) > 190] or ["#FBFAF5"])
                    return _cells(on, part, [c, mix(c, face, 0.55) if g.random() < 0.5 else face, face]), mid
                if skin in more.SKINS:
                    shades, ramp = more.skin(skin, on, Q, tall, wide if logo else look[q][1], c, use, bg, seed + no, film)
                elif skin in MORE:
                    shades, ramp = _more_skin(skin, on, Q, tall, wide if logo else look[q][1], c, use, bg, seed + (0 if skin == "layers" else no))
                elif skin == "fade":                                          # one run of colours through the whole word
                    k = np.clip((u + Q[..., 0] / max(1.0, wide) * 2 + 1) / 2, 0, 0.999) * (len(use) - 1)
                    i = k.astype(int)
                    ramp = [mix(use[a], use[a + 1], b / 6) for a in range(len(use) - 1) for b in range(6)]
                    shades = np.clip(i * 6 + ((k - i) * 6).astype(int), 0, len(ramp) - 1)
                else:
                    ramp = _one_ramp(skin, c, use, bg, own)
                    if skin == "swirl":
                        ramp = ramp[:4]                                       # its own colour throughout: it has to be read
                    elif skin == "bands":
                        ramp = [shade(c, -0.26), shade(c, -0.10), c, shade(c, 0.22), shade(c, 0.42)]
                    elif skin == "zebra":
                        ramp = [c, c, shade(c, 0.36 if luminance(c) < 0.4 else -0.24)]
                    shades = _skin(skin, Q, tall / 2, len(ramp), ph * (1 if skin == "bands" else TAU))
                if tier is not None and skin in ("plain", "dither"):          # each step a little lighter than the one below
                    ramp = [shade(c, -0.34), shade(c, -0.10), shade(c, 0.12), shade(c, 0.40)]
                    shades = np.where(Q[..., 1] > 0, tier, 0)
                g = random.Random(seed)
                other = g.choice([t for t in trims if t != c and _far(t, c) > 150 and _far(t, bg) > 70] or [shade(c, -0.45)])
                dark = shade(c, -0.42) if g.random() < 0.55 and luminance(c) > 0.10 else other
                shades = np.where(part == 1, len(ramp), np.where(part == 2, len(ramp) + 1, shades))
                paint = [*ramp, other, dark]
                if top != "none":
                    n, g = len(paint), random.Random(seed)
                    if top == "slime":
                        goo = max(("#62D42A", "#B43CFF", "#FF4FA3"), key=lambda t: (min(_far(t, q) for q in [*use, bg]) > 110) * 200 + min(_far(t, q) for q in use) - 60 * ("#62D42A", "#B43CFF", "#FF4FA3").index(t))
                        paint += [goo, shade(goo, 0.38)]
                    elif top == "lava":
                        paint += ["#FF5A14", "#FFD23E", "#3A2226"]
                    elif top == "gold":
                        paint += ["#E2A61C", "#FFE48A"]
                    elif top == "moss":
                        paint += ["#4C9A32", "#79BE3C", "#FFFFFF", "#FFD23E", "#FF7FB2"]
                    elif top == "snow":
                        paint += ["#F7FBFF" if luminance(bg) < 0.75 else "#E4EFFA", "#A9DCF7"]
                    elif top == "icing":
                        ice = max(("#FF9CC4", "#FFF4DF", "#6B3A22"), key=lambda t: min(_far(t, q) for q in use) + g.random() * 40)
                        paint += [ice, ice, ice, "#FFD23E", "#2FB5E8", "#7BD14A" if ice != "#6B3A22" else "#FF6FA8"]
                    else:
                        paint += ["#E8321A", "#FF8A1E", "#FFD93B"]
                    shades = np.where(part >= 3, n + part - 3, shades)
                return _cells(on, shades, paint), mid
            things.append((0.0, no, "Letters", X, Y + (tall * 0.21 * s if drops else 0), s * near, made))
            x += w * s
            no += 1
    # ---- and now they are drawn, or only told
    order = sorted(things, key=lambda q: (q[0], q[1]))
    still = anim._T.set(None)                                                 # every picture of the film is a still
    try:
        for _near, k, part, X, Y, size, make in order:
            if ONLY.get():
                glide.tell(doc, film.n, f"Thing {k}", X, Y, size, part)
                continue
            film.dice = random.Random(film.seed + 7919 * film.n + 104729 * k)
            if isinstance(make, tuple):
                c, (a, b), h, far_ = make
                loose_brick(doc, film, a, b, h, c, X, Y, size, k, part, far_)
                continue
            vox, mid = make()
            if vox is None:                                                   # not of bricks: it draws itself
                name = part
                if film.live:
                    name = f"Thing {k}"
                    glide.tell(doc, film.n, name, X, Y, size, part)
                mid(doc, name, X, Y, size)
            elif vox:
                _set(doc, film, vox, mid, X, Y, size, k, part)
    finally:
        anim._T.reset(still)
    round_ = [(X, Y, r, i) for X, Y, r, i in balls]
    cover = glide.cover if film.live else functools.partial(_cover, doc)
    doc.parts = {"logo": cover, "round": round_}
    bolts.tell(W, H, round_, cover, solid=True, stand=glide.stand if film.live else None)
    if logo:
        title = f"Logo Emblem Built From {name} Toy Bricks Floating in Space, Claymation Style 3D Badge, Playful Isometric Illustration"
        return doc, _say(show, "Floating Toy Brick Logo", title, ["Logo Built From Toy Bricks", "Floating Brick Emblem", "Toy Brick Badge"], "An emblem of flat toy bricks, afloat in space.",
                         ["logo", "emblem", "badge", "floating", "space", "claymation", "stop motion", "isometric"], use[:6], bg)
    nice = word.title()
    extra = {"brick_volt": ["electric", "lightning", "background"], "brick_fire": ["fire", "flames", "burning"]}.get(show, [])
    how = {"puffy": "Puffy", "slim": "Slim", "block": "Square Block", "chunky": "Chunky", "round": "Balloon", "slab": "Slab Serif", "poster": "Tall Poster", "groovy": "Groovy Seventies", "fat": "Fat Display",
           "roman": "Roman", "marker": "Marker Pen", "black": "Blackletter", "thorny": "Thorny Metal"}[kind]
    around = {"brick_volt": " With Electricity and Clay Shapes,", "brick_fire": " on Fire,"}.get(show, "")
    title = f"{nice} in {how} Letters{around} Built From {name} Toy Bricks Floating in Space, Claymation Style 3D Typography, Playful Isometric Lettering"
    return doc, _say(show, f"Floating Toy Brick Letters {nice}", title, [f"{nice} Floating Brick Letters", "Floating Toy Brick Letters", f"{how} Brick Lettering"], f"The word {nice} in {how.lower()} letters of flat toy bricks, afloat in space.",
                     ["lettering", "typography", "word", "letters", "floating", "space", "claymation", "stop motion", *extra, *[q.lower() for q in lines]], use[:6], bg)


def _far(a, b):
    return sum(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5))


def _tip(nod, tip):
    """Leaning back (about the line it stands on) and to the side (as a clock hand)."""
    a, b, c, d = math.cos(nod), math.sin(nod), math.cos(tip), math.sin(tip)
    return np.array([[1, 0, 0], [0, a, -b], [0, b, a]]) @ np.array([[c, 0, d], [0, 1, 0], [-d, 0, c]])


def _cover(doc, w, h):
    """How much of each place belongs to the letters (of a still picture)."""
    from .export import render
    q = Doc(doc.width, doc.height, "#000000")
    q.layers = [("x", [Shape(sh.path, "#FFFFFF", None, 0, evenodd=sh.evenodd) if part == "Letters" else Shape(sh.path, "#000000", None, 0, evenodd=sh.evenodd) for part, L in doc.layers if part in ("Letters", "Front") for sh in L if sh.fill])]
    return np.asarray(render(q, max(w, h), supersample=2).convert("L").resize((w, h)), np.float32) / 255


STYLES = {"brick_drift": "Toy brick letters afloat (type a word)"}
STYLES.update(brick_volt="Toy brick letters, electric, with clay and moving backgrounds (type a word)", brick_fire="Toy brick letters on fire (type a word)")
GENERATORS = {"brick_drift": brick_drift, "brick_volt": brick_volt, "brick_fire": brick_fire}
OPTIONS = (
    (("brick_drift", "brick_volt", "brick_fire"), [("brk_type", "Letters", {**_ANY, **TYPES}), ("brk_trim", "Edge and sides", {**_ANY, **TRIMS}), ("brk_skin", "Pattern", {**_ANY, **SKINS, "fade": "Fades through the word", **MORE, **more.SKINS}), ("brk_drip", "Drips", {**_ANY, **DRIPS}), ("brk_top", "On the letters", {**_ANY, **TOPS}), ("brk_form", "Built", {**_ANY, **FORMS}), ("brk_bits", "Loose bricks", {**_ANY, **BITS}),
                        ("brk_scene", "Behind them", {**_ANY, **more.SCENES}), _TONE, ("brk_volt", "Lightning", {**_ANY, **more.VOLTS}), ("brk_burn", "Fire", {**_ANY, **more.BURNS}),
                        ("brk_ball", "Balls", {**_ANY, **BALLS, **more.BALLS}), ("brk_ball_move", "The balls", {**_ANY, **MOVES}), ("brk_line", "The word stands", {**_ANY, **LINES}), ("brk_dance", "They move (video)", {**_ANY, **DANCES}),
                        ("brk_film", "Look of the movement (video)", {**_ANY, "hand": "Stop motion, moved by hand", "twos": "Stop motion, finer steps", "smooth": "Smooth"}), _COLORS, _BACK, _FINISH]),
)
