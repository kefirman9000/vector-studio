"""The figures of geoart53 by themselves (own designs):
  toy_sticker  - one figure on a clear ground, plain or cut out with a white rim
  toy_sheet    - a sheet of them, set out in rows
  toy_pattern  - a tile that repeats without a seam, nothing overlapping
  and love_* of the last two and of the first for Valentine's Day"""
import math

import pyclipper as pc

from . import params, wire
from .core import Doc, Shape, luminance
from .geoart16 import _colors
from .geoart52 import _smooth
from .geoart53 import GROUND, GROUPS, LOVELY, MAKER, NAMES, PLURAL, _bag, _dress, _far, _halo, _main, tone_groups
from .grain import rects
from .overprint import SC, _to_path
from .params import get
from .refs7 import _info

DARK = "#140D38"
WORD = {"luck": ["st patricks day", "shamrock", "lucky", "irish", "green"], "cult": ["alien", "ufo", "space", "sci fi", "paranormal"], "love": ["valentine", "valentines day", "love", "heart", "romantic"], "bot": ["robot", "alien", "space", "sci fi", "toy"], "clown": ["clown", "circus", "funny", "jester"], "fruit": ["fruit", "food", "fresh", "healthy"], "beast": ["animal", "cute", "pet", "kids"], "snack": ["food", "snack", "fast food", "dessert"], "eyes": ["eye", "surreal", "weird", "psychedelic"], "hand": ["hand", "gesture", "sign", "finger"], "mix": ["fun", "toys", "colorful", "cute"]}
LOOK = ["dither", "pixel", "3d", "retro", "sticker"]


def _put_on(doc, layer):
    def put(P, c):
        if P:
            doc.add(layer, Shape(evenodd=True, path=_to_path(P), fill=c))
    return put


def _figure(put, S, nets, R, cell, rim=None, white=0, line=None):
    """One figure with its dark edge, and if wanted a white rim round it with a smooth outline."""
    if white:
        O = _smooth(rects(list(_halo(S, white)), cell), cell)
        O = [r for r in O if abs(pc.Area(r)) > (9 * cell * SC) ** 2]          # no pinholes in the rim
        if line:
            from .geoart5 import _off
            put(_off(O, cell * 0.8, pc.JT_ROUND), line)
        put(O, "#FFFFFF")
    put(rects(list(_halo(S, 1)), cell), DARK)
    tone_groups(put, S, nets, cell, DARK, rim, 1, R)


def _pick(rng, love):
    return "love" if love else params.asked("fig_group", rng.choice(["clown", "fruit", "beast", "snack", "eyes", "hand", "cult", "bot", "bot"]), [k for k in GROUPS if k != "mix"])


def toy_sticker(rng, W, H, pal=None, love=False):
    ch = rng.choice
    g = _pick(rng, love)
    k = ch(MAKER[g][1])
    nets, view = MAKER[g][0](k, rng)
    m = min(W, H)
    cell = m / ch([130, 160, 190])
    cut = rng.random() < 0.6
    s = m * (0.84 if cut else 0.92)
    S = wire.scan(nets, view, [(W - s) / 2, (H - s) / 2, (W + s) / 2, (H + s) / 2], cell, 1.0)
    R = _dress(rng, g)
    doc = Doc(W, H, None)
    doc.layer("Figure")
    _figure(_put_on(doc, "Figure"), S, nets, R, cell, ch(GROUND)[3] if rng.random() < 0.5 else None, round(m * 0.024 / cell) if cut else 0, "#C9CCD8" if cut else None)
    nm = NAMES[g][k]
    what = "Die Cut Sticker With White Border" if cut else "Clip Art"
    title = f"{nm} Dithered 3D {what} Isolated On Transparent Background, Retro Pixel Grain Shading, Colorful Vector Element For Print And Merch"
    return doc, _info("love_sticker" if love else "toy_sticker", f"{nm} Sticker", title, [f"{nm} Pixel Sticker", f"Retro 3D {nm} Clip Art", f"{nm} Isolated"], f"{nm} shaded in small squares, on a clear ground.", [nm.lower()] + WORD[g] + LOOK + ["isolated", "clip art", "transparent", "print on demand"], [R[c][1] for c in ("red", "blue", "yellow")], "#FFFFFF", extra={"themed": True, "noun": "", "size_class": "design_elements"})


def toy_sheet(rng, W, H, pal=None, love=False):
    ch = rng.choice
    g = "love" if love else params.asked("fig_group", ch(["clown", "fruit", "beast", "snack", "eyes", "hand", "cult", "bot", "mix", "mix"]), GROUPS)
    r = W / H
    n = ch([9, 12, 12, 15])
    nx = max(2, round(math.sqrt(n * r)))
    ny = max(2, round(n / nx))
    clear = rng.random() < 0.5                                                # on nothing, or on a soft colour
    paper = None if clear else ch(["#FFE0EA", "#FFF0E0", "#F4D9E8", "#D8ECF4"] if love else ["#DCE8F6", "#FBE6C8", "#E6DDF6", "#D8F0E4", "#FBDCE2", "#23263C"])
    doc = Doc(W, H, paper)
    doc.layer("Figures")
    put = _put_on(doc, "Figures")
    mg = min(W, H) * 0.035
    cw, chh = (W - 2 * mg) / nx, (H - 2 * mg) / ny
    s = min(cw, chh)
    cell = s / 96
    names = []
    for q, (a, k) in enumerate(_bag(rng, g, nx * ny)):
        nets, view = MAKER[a][0](k, rng)
        cx, cy = mg + (q % nx + 0.5) * cw, mg + (q // nx + 0.5) * chh
        bw, bh = min(cw, s * 1.15) * 0.42, s * 0.42
        S = wire.scan(nets, view, [cx - bw, cy - bh, cx + bw, cy + bh], cell, 1.0)
        _figure(put, S, nets, _dress(rng, a), cell, None, 3, "#C9CCD8" if clear else None)
        names.append(NAMES[a][k])
    nm = PLURAL[g]
    title = f"{nm} Sticker Sheet, {nx * ny} Dithered 3D Die Cut Stickers With White Borders, Retro Pixel Grain Clip Art Set{' On Transparent Background' if clear else ''}, Colorful Vector Collection"
    return doc, _info("love_sheet" if love else "toy_sheet", f"{nm} Sticker Sheet", title, [f"{nm} Sticker Set", f"Retro Pixel {nm} Clip Art", f"Dithered {nm} Collection"], f"{nx * ny} stickers: {', '.join(x.lower() for x in names[:5])} and more.", WORD[g] + LOOK + ["sticker sheet", "set", "collection", "clip art", "die cut", "isolated"], ["#FF7AB4", "#2F8FF5", "#FFCB1E"], paper or "#FFFFFF", extra={"themed": True, "noun": "", "size_class": "design_elements"})


def toy_pattern(rng, W, H, pal=None, love=False):
    from .patterns import _info as pinfo, _repeat, _setup, fit_reps
    v, ch = rng.uniform, rng.choice
    T, rx, ry, reps = _setup(rng, W, H)
    if reps > 2 and not get().repeats or reps > 3:                            # so much detail wants a bigger tile
        reps = fit_reps(W, H, 2) if not get().repeats else 3
        T = min(W, H) / reps
        rx, ry = max(1, math.ceil(W / T - 0.02)), max(1, math.ceil(H / T - 0.02))
    g = "love" if love else params.asked("fig_group", ch(["clown", "fruit", "beast", "snack", "eyes", "hand", "cult", "bot", "mix"]), GROUPS)
    paper, ink, tone, _rim = _colors(rng, LOVELY if love else GROUND)
    n = {1: 384, 2: 256, 3: 208}.get(reps, 160)                                         # squares along the tile: a multiple of eight, so the grain fits too
    cell = T / n
    tile, whole = [], []                                                      # whole: where each figure's shapes begin and end

    class Hold:
        def add(o, _layer, sh):
            tile.append(sh)
    put = _put_on(Hold(), "")
    if rng.random() < 0.45:                                                   # a fine printed ground
        d = ch([4, 8])
        put(rects([(i, j) for i in range(n) for j in range(n) if (i % (2 * d) == 0 and j % (2 * d) == 0) or (i % (2 * d) == d and j % (2 * d) == d)], cell), tone)
    q = ch([5, 6, 7, 8])
    kinds = _bag(rng, g, q)
    made = []
    for a, k in kinds:
        made.append((a, k) + tuple(MAKER[a][0](k, rng)))
    white = ch([0, 0, 2])
    f = 4                                                                     # free places are kept track of in coarse squares
    N = n // f
    taken = set()
    colours = []
    big = n * v(0.30, 0.36)
    for size, tries, most in ((big, 60, 3), (big * 0.74, 120, 5), (big * 0.52, 240, 9), (big * 0.36, 300, 14)):
        done = 0
        looks = {}
        for t in range(tries):
            if done >= most:
                break
            z = (done + t // 12 + len(colours)) % q
            if z not in looks:
                a, k, nets, view = made[z]
                h = size / 2 * cell
                S = wire.scan(nets, view, [-h, -h, h, h], cell, 1.0)
                looks[z] = (S, {(i // f, j // f) for i, j in _halo(S, 3 + white)})
            S, M = looks[z]
            x, y = rng.randrange(N), rng.randrange(N)
            P = {((i + x) % N, (j + y) % N) for i, j in M}
            if P & taken:
                continue
            taken |= P
            done += 1
            a, k, nets, view = made[z]
            R = _dress(rng, a)
            Q = {(i + x * f, j + y * f): o for (i, j), o in S.items()}
            main = _main(Q, nets, R)
            colours += main[:1]

            low = min(_far(paper, c) for c in main) < 0.45
            start = len(tile)
            _figure(put, Q, nets, R, cell, None, white or (2 if low else 0))
            whole.append((start, len(tile)))

    # small things in what is left
    for t in range(900):
        x, y = rng.randrange(N), rng.randrange(N)
        P = {((x + i) % N, (y + j) % N) for i in (-1, 0, 1) for j in (-1, 0, 1)}
        if P & taken:
            continue
        taken |= {((x + i) % N, (y + j) % N) for i in range(-3, 4) for j in range(-3, 4)}
        c = [(i, j) for i in range(-3, 3) for j in range(-3, 3)]
        X, Y = x * f + 2, y * f + 2
        if love:
            c = [(i, j) for i, j in ((-2, -2), (-1, -2), (1, -2), (2, -2), (-3, -1), (-2, -1), (-1, -1), (0, -1), (1, -1), (2, -1), (3, -1), (-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1), (-1, 2), (0, 2), (1, 2), (0, 3))]
        else:
            k = (x * 7 + y) % 3
            c = [(i, j) for i, j in c if (k == 0 and (abs(i + 0.5) < 1 or abs(j + 0.5) < 1)) or (k == 1 and math.hypot(i + 0.5, j + 0.5) < 2.6) or (k == 2 and abs(i + 0.5) + abs(j + 0.5) < 3.2)]
        put(rects([(X + i, Y + j) for i, j in c], cell), ch([tone, ink]) if love or luminance(paper) > 0.2 else ch([tone, "#FFFFFF"]))
    doc = Doc(W, H, paper)
    doc.layer("Figures")
    # a figure that crosses the edge of the tile is carried over whole: were it only in parts, the next tile would cover the rest
    out, at = [], 0
    for a, b in whole + [(len(tile), len(tile))]:
        groups = [[sh] for sh in tile[at:a]] + ([tile[a:b]] if b > a else [])
        at = b
        for G in groups:
            B = [sh.bbox() for sh in G]
            x0, y0, x1, y1 = min(q[0] for q in B), min(q[1] for q in B), max(q[2] for q in B), max(q[3] for q in B)
            for dx in [0] + ([T] if x0 < 0 else []) + ([-T] if x1 > T else []):
                for dy in [0] + ([T] if y0 < 0 else []) + ([-T] if y1 > T else []):
                    out += [sh if dx == dy == 0 else sh.moved(dx, dy) for sh in G]
    _repeat(doc, "Figures", out, T, rx, ry)
    nm = PLURAL[g]
    info = pinfo("love_toys" if love else "toy_pattern", f"Dithered 3D {nm}", [NAMES[a][k].lower() for a, k in kinds[:5]], WORD[g] + LOOK[:4] + ["bitmap", "tossed", "colorful", "pop art"], [paper, tone] + colours[:3], paper, reps)
    return doc, info


def _for_love(fn):
    return lambda rng, W, H, pal=None: fn(rng, W, H, pal, True)


SHEETS = {"toy_sticker": "Dithered 3D sticker (clear background)", "toy_sheet": "Dithered 3D sticker sheet", "love_sticker": "Valentine 3D sticker (clear background)", "love_sheet": "Valentine 3D sticker sheet"}
SHEET_GEN = {"toy_sticker": toy_sticker, "toy_sheet": toy_sheet, "love_sticker": _for_love(toy_sticker), "love_sheet": _for_love(toy_sheet)}
TILES = {"toy_pattern": "Dithered 3D toys (clowns, food, animals, robots)", "love_toys": "Dithered 3D valentines"}
TILE_GEN = {"toy_pattern": toy_pattern, "love_toys": _for_love(toy_pattern)}
