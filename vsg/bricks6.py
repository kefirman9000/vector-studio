"""More toy bricks afloat in space, filmed as clay is (bricks5.py): they glide, while their shapes are built anew in steps.
  brick_planets - worlds of bricks: striped giants with a storm, one with rings, blue ones with land and ice, moons full of craters; a rocket passes
  brick_drift   - a word in puffy letters that sway in space (type a word)"""
import math
import random

import numpy as np

from . import anim, glide, iso, params, pixelfont
from .bricks import PLATE, WORDS, _ANY, _BACK, _COLORS, _FINISH, _apart, _colors, _pick, _say
from .bricks5 import PLACES, SKINS, Film, _afloat, _cells, _grid, _lump, _one_ramp, _set, _skin, _soft, _stars, _turn

from .core import Doc, luminance, mix, shade
from .glide import ONLY

TAU = math.tau
WORLDS = {"system": "All kinds", "rings": "Ringed planets", "giants": "Striped giants", "earths": "Blue worlds", "moons": "Moons with craters"}


# ------------------------------------------------------------------ planets
def _noise(D, w):
    """Soft hills and seas on a ball. D: directions (.., 3), w: [(direction, phase, how much)]"""
    f = np.zeros(D.shape[:-1])
    for k, p, much in w:
        f += much * np.sin(D @ k + p)
    return f


def _world(rng, kind, cols):
    """How one planet looks: form(film, R, seen, spin, ph) -> (cells, middle)."""
    c = rng.choice(cols)
    d = rng.choice([q for q in cols if q != c] or [shade(c, 0.4)])
    tilt, lean = rng.uniform(0.15, 0.55) * rng.choice([-1, 1]), rng.uniform(-0.4, 0.4)
    w = [(np.array([rng.gauss(0, 1) for _ in range(3)]) * f, rng.uniform(0, TAU), 1 / f ** 0.7) for f in (1.6, 1.9, 2.6, 3.4, 5.2, 6.5)]
    holes = []
    while len(holes) < 13:
        v = np.array([rng.gauss(0, 1) for _ in range(3)])
        v /= math.sqrt(float(v @ v))
        if all(float(v @ q[0]) < math.cos(q[1] + 0.16) for q in holes) or rng.random() < 0.05:
            holes.append((v, rng.choice([0.16, 0.22, 0.30, 0.40])))
    storm = np.array([math.cos(0.4), math.sin(0.4), -0.32])
    bands = [rng.choice([0, 1, 2, 3, 4]) for _ in range(12)]
    bands = [b if b != a else (b + 2) % 5 for a, b in zip([9] + bands, bands)]
    if kind == "earth":
        paint = [*rng.choice([("#12498F", "#1D6FC2", "#3E9BE0"), ("#0F5E73", "#1489A0", "#45B9C6"), ("#2B2A8C", "#4A48C4", "#7B7BE8")]), "#EBD59A", *rng.choice([("#3FA653", "#2B7F40"), ("#7FB23A", "#5B8A28"), ("#D9823B", "#A95B28")]), "#F7FAFC"]
    elif kind == "moon":
        paint = [shade(c, -0.34), shade(c, -0.12), c, shade(c, 0.22)]
    else:
        paint = [shade(c, -0.20), c, shade(c, 0.24), d, mix(c, d, 0.5), rng.choice([q for q in cols if q not in (c, d)] or [shade(d, 0.3)])]
    ring = [shade(d, 0.10), shade(d, -0.18), shade(d, 0.34)]

    def form(film, R, seen, spin, ph):
        size = R / 1.95 if kind == "rings" else R
        n, high = int(math.ceil((R if kind == "rings" else size) * 2.06 / 2)) * 2, (size * 2.25 if kind == "rings" else size * 2.06)
        P = _grid(n, high)
        up = P.shape[2] * PLATE / 2
        axis = _turn(0, tilt + film.off(0.012), lean)                         # its axis leans, and keeps leaning
        A = (P - [0, 0, up]) @ axis
        far = np.sqrt((A ** 2).sum(-1)) + 1e-6
        D = (A / far[..., None]) @ _turn(film.round(10, spin, ph), 0)
        on = far < size * (1 + film.off(0.012))
        lat = D[..., 2]
        idx = np.ones(on.shape, int)
        if kind in ("giant", "rings"):
            q = np.clip((lat + 0.05 * np.sin(np.arctan2(D[..., 1], D[..., 0]) * 3 + 6 * lat) + 1) / 2 * len(bands), 0, len(bands) - 1e-3).astype(int)
            idx = np.array(bands)[q]
            if kind == "giant":
                e = D - storm / math.sqrt(float(storm @ storm))
                e = np.sqrt((e[..., 0] ** 2 + e[..., 1] ** 2) * 0.45 + e[..., 2] ** 2 * 2.4)
                idx = np.where(e < 0.20, 5, np.where(e < 0.29, 2, idx))
        elif kind == "earth":
            h = _noise(D, w)
            idx = np.where(h > 0.95, 5, np.where(h > 0.42, 4, np.where(h > 0.27, 3, np.where(h > -0.2, 2, np.where(h > -0.8, 1, 0)))))
            idx = np.where(np.abs(lat) + 0.05 * np.sin(h * 5) > 0.86, 6, idx)
            on = far < size * (1 + film.off(0.01) + 0.035 * (h > 0.42) + 0.03 * (h > 0.95))
        elif kind == "moon":
            idx = np.where(_noise(D, w) > 0.5, 1, 2)
            deep = np.zeros(on.shape)
            for v, a in holes:
                k = np.arccos(np.clip(D @ v, -1, 1)) / a
                idx = np.where(k < 0.78, 0, np.where(k < 1.05, 3, idx))
                deep = np.where(k < 0.78, 0.10 * a / 0.3, np.where(k < 1.05, -0.03, deep))
            on = far < size * (0.97 - deep)
        vox = _cells(on, idx, paint)
        if kind == "rings":
            flat = np.sqrt(A[..., 0] ** 2 + A[..., 1] ** 2) / size
            thin = np.abs(A[..., 2]) < 0.36 + 0.30 * abs(tilt)
            for a, b, col in ((1.24, 1.44, 0), (1.44, 1.52, 1), (1.60, 1.76, 2), (1.76, 1.92, 0)):
                vox.update(_cells(thin & (flat > a) & (flat < b), np.zeros(on.shape, int), [ring[col]]))
        return vox, (n / 2, n / 2, up)
    return form


def _rocket(rng, cols):
    body, trim = "#F4F3EE", rng.choice(cols)
    dark = rng.choice([c for c in cols if c != trim] or [shade(trim, -0.3)])

    def form(film, R, seen, spin, ph):
        n = int(math.ceil(R * 2.2 / 2)) * 2
        P = _grid(n, R * 2.2)
        up = P.shape[2] * PLATE / 2
        A = (P - [0, 0, up]) @ _turn(math.pi / 4 + film.off(0.03), 0.62 + 0.12 * math.sin(film.round(5, 1, ph)), 0) / R
        z, r = A[..., 2], np.sqrt(A[..., 0] ** 2 + A[..., 1] ** 2)
        hull = 0.27 * np.sqrt(np.clip(1 - np.clip((z - 0.05) / 0.9, -0.75, 1) ** 2, 0, 1))
        on = (z > -0.5) & (z < 0.95) & (r < hull)
        idx = np.where(z > 0.56, 1, np.where((z > -0.12) & (z < -0.02), 1, 0))
        port = (np.sqrt((z - 0.27) ** 2 + np.minimum(np.abs(A[..., 0]), np.abs(A[..., 1])) ** 2) < 0.12) & on
        idx = np.where(port, 2, idx)
        fins = (np.minimum(np.abs(A[..., 0]), np.abs(A[..., 1])) < 0.055) & (z > -0.74) & (z < -0.18) & (r < 0.27 + (-0.18 - z) * 0.62)
        flame = (z < -0.5) & (z > -0.98 - film.off(0.10)) & (r < 0.19 * (1 + (z + 0.5) / 0.52))
        idx = np.where(fins & ~on, 1, np.where(flame & ~on, np.where(r < 0.08, 4, 3), idx))
        return _cells(on | fins | flame, idx, [body, trim, dark, "#FF8A1E", "#FFE14A"]), (n / 2, n / 2, up)
    return form


def brick_planets(rng, W, H, pal=None):
    name, cols, _bg = _colors(rng, pal, ("classic", "candy", "neon", "pastel", "ocean", "retro"))
    kind = _pick("brk_world", rng.choice(["system", "system", "system", "rings", "giants", "earths", "moons"]))
    where = _pick("brk_float", rng.choice(["heap", "heap", "planet", "ring", "helix", "one"]))
    where = where if where in PLACES and where != "plate" else "heap"
    night = rng.choice(["#0B0B1E", "#12082A", "#07162E", "#1A0B36", "#0C1424", "#1B0B22"])
    light = _pick("brk_back", "dark") == "light"
    bg = _bg if light and luminance(_bg) > 0.3 else "#EAF4FB" if light else night
    if params.get().custom_palette:
        bg = _bg
    use = [c for c in _apart(cols, bg, 0.20) if luminance(c) < 0.86] or _apart(cols, bg, 0.12)
    film = Film(rng)
    doc = Doc(W, H, bg)
    if not light:
        dice = random.Random(rng.random())
        _stars(doc, dice, bg, W, H)
        _stars(doc, dice, bg, W, H)
    deck = {"system": ["rings", "earth", "giant", "moon", "giant", "earth", "rings", "moon"], "rings": ["rings"], "giants": ["giant", "giant", "moon"], "earths": ["earth", "earth", "moon"], "moons": ["moon"]}.get(kind, ["giant"])
    at = rng.randrange(len(deck)) if kind != "system" else 0
    fly = where != "one" and rng.random() < 0.6

    def make(dice, q, i):
        if fly and i == 3:
            return _rocket(dice, use), 0.24
        k = deck[(at + i) % len(deck)]
        if q < 0.13 and k == "rings":
            k = "moon"
        return _world(dice, k, use), q * (0.98 if k == "rings" else 0.74) if where == "one" else q * (1.22 if k == "rings" else dice.uniform(0.58, 0.92))
    still = anim._T.set(None)
    try:
        _afloat(doc, rng, film, where, "made", "plain", use, bg, W, H, make=make, loose=[*use, "#F6F5F0"])
    finally:
        anim._T.reset(still)
    what = {"system": "Planets", "rings": "Ringed Planets", "giants": "Gas Giants", "earths": "Blue Planets", "moons": "Cratered Moons"}.get(kind, "Planets")
    title = f"{name} {what} Built From Toy Bricks Floating in Space, Claymation Style Solar System, Playful Isometric 3D Astronomy Illustration"
    return doc, _say("brick_planets", f"Toy Brick {what}", title, [f"{name} Toy Brick {what}", f"Toy Brick {what} in Space", f"Toy Brick {what}"], f"{what} built from flat toy bricks, afloat in space among loose bricks.",
                     ["planets", "space", "solar system", "galaxy", "astronomy", "cosmos", "stars", "floating", "stop motion", "isometric", "science"], use[:6], bg)


# ------------------------------------------------------------------ letters afloat
def _puffy(q, pitch, fat):
    """The strokes of a letter: lines between the dots of the pixel letter that touch. -> [(from, to)] in studs from its middle"""
    rows = pixelfont.G[q]
    dots = [(c, 6 - r) for r, row in enumerate(rows) for c, on in enumerate(row) if on == "1"]
    have, out = set(dots), []
    for x, y in dots:
        near = [(x + 1, y), (x, y + 1)]
        near += [(x + a, y + 1) for a in (-1, 1) if (x + a, y) not in have and (x, y + 1) not in have]      # slanting strokes, but no corners cut
        got = [p for p in near if p in have]
        out += [((x, y), p) for p in got] or [((x, y), (x, y))]
    xs = [p[0] for p in dots] or [2]
    mid = (min(xs) + max(xs)) / 2
    return [tuple(np.array([(p[0] - mid) * pitch, 0.0, (p[1] - 3) * pitch]) for p in ab) for ab in out], (max(xs) - min(xs)) * pitch + 2 * fat


def brick_drift(rng, W, H, pal=None):
    name, cols, bg = _colors(rng, pal, ("classic", "candy", "neon", "pastel", "retro", "ocean"))
    typed = "".join(q for q in params.typed() if q in pixelfont.G and q not in ".:-")[:24].strip()
    word = typed or rng.choice(WORDS)
    lines = word.split()
    if len(lines) > 3:
        want, out = len(word) / 3, [""]
        for q in lines:
            if len(out) < 3 and out[-1] and len(out[-1]) + len(q) > want + 1:
                out.append("")
            out[-1] = (out[-1] + " " + q).strip()
        lines = out
    skin = _pick("brk_skin", rng.choice(["plain", "plain", "dither", "swirl", "bands", "zebra"]))
    puff = _pick("brk_puff", rng.choice(["puffy", "puffy", "slim"]))
    use = _apart(cols, bg, 0.24)
    use = use if len(use) > 1 else use + [shade(use[0], 0.35 if luminance(bg) < 0.3 else -0.35)]
    rng.shuffle(use)
    film = Film(rng)
    doc = Doc(W, H, bg)
    if luminance(bg) < 0.08:
        _stars(doc, random.Random(rng.random()), bg, W, H)
    many = max(1, len(word.replace(" ", "")))
    pitch = 2.9 if many <= 6 else 2.5 if many <= 12 else 2.1
    fat = pitch * (0.80 if puff == "puffy" else 0.58)
    tall = 6 * pitch + 2 * fat
    # how wide each letter stands on the page, and the page they need
    C30, half = iso.C30, 0.5
    look = {q: _puffy(q, pitch, fat) for q in set(word) if q != " "}
    step = [[(look[q][1] * C30 + 1.1 * fat) if q != " " else 2.6 * pitch for q in line] for line in lines]
    wide = max(sum(L) for L in step)
    deep = tall + 5 * pitch * half + 2.2 * fat                                # one line from top to bottom
    s = min(W * 0.86 / wide, H * 0.80 / (len(lines) * deep), min(W, H) * 0.62 / deep)
    dice = random.Random(rng.random())
    still = anim._T.set(None)
    try:
        # behind the word: loose bricks and a few small blobs
        area = W * H / min(W, H) ** 2
        back = []
        for i in range(int(26 * area)):
            back.append((dice.uniform(0.35, 0.95), dice.uniform(-0.03, 1.03), dice.uniform(-0.03, 1.03), "brick" if i % 5 else "blob", dice.choice(cols if len(_apart(cols, bg, 0.16)) < 2 else _apart(cols, bg, 0.16)), dice.random(), _soft(dice), dice.choice([(1, 1), (2, 1), (1, 2), (2, 2), (2, 4), (4, 2)])))
        for no, (near, x, y, what, c, ph, balls, form) in enumerate(sorted(back, key=lambda e: e[0])):
            film.dice = random.Random(film.seed + 7919 * film.n + 104729 * (no + 100))
            X = W * x + min(W, H) * 0.02 * near * math.sin(film.glide(6, 1, ph))
            Y = H * y + min(W, H) * 0.03 * near * math.sin(film.glide(5, 1, ph * 3))
            z = s * near * 0.95
            if ONLY.get():
                glide.tell(doc, film.n, f"Thing {no + 100}", X, Y, z)
                continue
            if what == "brick":
                vox, mid = {(i, j, k): c for i in range(form[0]) for j in range(form[1]) for k in range(3)}, (form[0] / 2, form[1] / 2, 1.5 * PLATE)
            else:
                R = 4.2
                P = _grid(10, 9.2)
                up = P.shape[2] * PLATE / 2
                on, _q = _lump(balls, None, film, P - [0, 0, up], R, film.round(7, 1, ph), ph)
                vox, mid = _cells(on < 0, np.zeros(on.shape, int), [c]), (5, 5, up)
            if vox:
                _set(doc, film, vox, mid, X, Y, z, no + 100)
        no = 0
        for i, line in enumerate(lines):
            x = W / 2 - sum(step[i]) * s / 2
            y0 = H / 2 + (i - (len(lines) - 1) / 2) * deep * s
            for q, w in zip(line, step[i]):
                if q == " ":
                    x += w * s
                    continue
                own = random.Random(film.seed + no)
                film.dice = random.Random(film.seed + 7919 * film.n + 104729 * no)
                ph = own.random()
                X = x + w * s / 2
                Y = y0 + s * tall * (0.055 * math.sin(film.glide(4, 1, -0.13 * no)) + 0.02 * math.sin(film.glide(6, 1, ph)))      # a slow wave runs through the word
                near = 1 + 0.05 * math.sin(film.glide(5, 1, ph + 0.4))
                if ONLY.get():
                    glide.tell(doc, film.n, f"Thing {no}", X, Y, s * near)
                    x += w * s
                    no += 1
                    continue
                strokes, _w = look[q]
                T = _turn(0.24 * math.sin(film.round(5, 1, ph)) + film.off(0.05), 0.10 * math.sin(film.round(4, 1, ph + 0.5)) + film.off(0.03), 0.07 * math.sin(film.round(6, 1, ph)))
                n = int(math.ceil((4 * pitch + 2 * fat) * 1.16 / 2)) * 2
                P = _grid(n, tall * 1.14)
                up = P.shape[2] * PLATE / 2
                Q = (P - [0, 0, up]) @ T
                f = np.zeros(P.shape[:-1])
                a = 2.4 / fat * 2
                for A, B in strokes:
                    d = B - A
                    k = np.clip(((Q - A) @ d) / max(1e-6, float(d @ d)), 0, 1)
                    e = Q - A - k[..., None] * d
                    dist = np.sqrt(e[..., 0] ** 2 + e[..., 2] ** 2 + (e[..., 1] * (0.80 if puff == "puffy" else 0.62)) ** 2)
                    f += np.exp(-a * (dist - fat * (0.80 + film.off(0.05))))
                on = f > 1
                c = use[no % len(use)]
                ramp = _one_ramp(skin, c, use, bg, own)
                if skin == "swirl":
                    ramp = ramp[:4]                                           # its own colour throughout: it has to be read
                elif skin == "bands":
                    ramp = [shade(c, -0.26), shade(c, -0.10), c, shade(c, 0.22), shade(c, 0.42)]
                elif skin == "zebra":
                    ramp = [c, c, shade(c, 0.36 if luminance(c) < 0.4 else -0.24)]
                shades = _skin(skin, Q if skin != "dither" else P - [0, 0, up], tall / 2, len(ramp), ph * (1 if skin == "bands" else TAU))
                vox = _cells(on, shades, ramp)
                if vox:
                    _set(doc, film, vox, (n / 2, n / 2, up), X, Y, s * near, no)
                x += w * s
                no += 1
    finally:
        anim._T.reset(still)
    nice = word.title()
    title = f"{nice} in Puffy Letters Built From {name} Toy Bricks Floating in Space, Claymation Style 3D Typography, Playful Isometric Lettering"
    return doc, _say("brick_drift", f"Floating Toy Brick Letters {nice}", title, [f"{nice} Floating Brick Letters", "Floating Toy Brick Letters", "Puffy Brick Lettering"], f"The word {nice} in puffy letters of flat toy bricks, afloat in space.",
                     ["lettering", "typography", "word", "letters", "floating", "space", "claymation", "stop motion", *[q.lower() for q in lines]], use[:6], bg)


STYLES = {"brick_planets": "Toy brick planets in space", "brick_drift": "Toy brick letters afloat (type a word)"}
GENERATORS = {k: globals()[k] for k in STYLES}
_FILM = ("brk_film", "Movement (video)", {**_ANY, "hand": "Choppy, as if by hand", "twos": "A little choppy", "smooth": "Smooth"})
OPTIONS = (
    (("brick_planets",), [("brk_world", "Planets", {**_ANY, **WORLDS}), ("brk_float", "Where they are", {**_ANY, **{k: v[1] for k, v in PLACES.items() if k != "plate"}}), _FILM, _COLORS, _BACK, _FINISH]),
    (("brick_drift",), [("brk_puff", "Letters", {**_ANY, "puffy": "Puffy", "slim": "Slim"}), ("brk_skin", "Pattern", {**_ANY, **SKINS}), _FILM, _COLORS, _BACK, _FINISH]),
)
