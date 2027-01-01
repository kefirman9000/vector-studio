"""Effects a user can put on the logo, the balls, the background or all of a metal logo: pixels, printed dots, engraved lines.
The still picture gets real shapes (vector), a video the same worked out in pixels (paint)."""
import contextlib
import copy
import io
import math
import random
import zlib

import numpy as np
import pyclipper as pc
from PIL import Image

from . import glitches, iris, params
from .core import Doc, Shape, mix
from .geoart import AND, SUB

FX = {"none": "As drawn", "pixel": "Dithered pixels", "mosaic": "Big pixels", "bit": "Black and white pixels", "cmyk": "CMYK dots", "ink": "Black ink dots", "lines": "Engraved lines", "random": "Surprise me"}
METAL_FX = {"none": "As drawn", "jpeg": "Saved at 5% quality", **{k: v for k, v in FX.items() if k != "none"}}     # that one is for the metal logos alone
FOILED = {"holo", "oil"}
LOGO_FX = {**METAL_FX, **glitches.NAMES}                                   # and what can go wrong with a picture (glitches.py): on everything that takes effects
BALL_FX = {**LOGO_FX, "mix": "A mix, every ball its own"}
BLOB_FX = {**METAL_FX, "smooth": "Smooth, no dots", "mosh": glitches.NAMES["mosh"]}                         # single blobs (blobfx)
PIECE_FX = {**FX, "mix": "A mix, every one its own"}
GRAIN = {"fine": "Fine", "medium": "Medium", "coarse": "Coarse"}
REAL = [k for k in FX if k not in ("none", "random")]
CELLS = {"pixel": (240, 170, 110), "bit": (240, 170, 110), "mosaic": (84, 54, 34), "jpeg": (400, 264, 168), **{k: (400, 264, 168) for k in ("mosh", "sort", "tear", "slit", "kaleido", "heat")}, "vhs": (480, 330, 220), "holo": (400, 264, 168), "oil": (400, 264, 168), "gif": glitches.GIF, "glit": glitches.GIF, "ascii": glitches.TEXT, "smooth": (540, 540, 540)}     # on the short side of the page
DOTS = {"cmyk": (108, 84, 58), "ink": (130, 92, 60), "lines": (110, 78, 50)}
PAPER, BLACK = "#FBF6EA", "#17131C"
PROC = [("#00A9E0", 15), ("#EC1688", 75), ("#FFE100", 0), ("#17131C", 45)]
# the inks of the pixels: enough to mix whatever colour runs by
PAL = ["#0B0713", "#FFFBEF", "#FF1F4B", "#FF8A00", "#FFE600", "#22D84E", "#00C8E8", "#1746FF", "#8A22F0", "#FF3EC0", "#8C8796", "#23104F", "#FFB9A8"]


def wanted(p=None):
    """Has somebody asked for an effect?"""
    p = params.get() if p is None else p
    get = (lambda k: p.get(k, "none")) if isinstance(p, dict) else (lambda k: getattr(p, k, "none"))
    return any((get(k) or "none") not in ("none", "auto") for k in ("fx_all", "fx_logo", "fx_balls", "fx_page", *("fx_b_" + q for q in BLOB_FX if q not in ("none", "random")), "fx_b_mix", "fx_b_own"))


def settle(p, style, seed):
    """Metal logos of which nobody asked anything ("auto"): now and then one of them gets an effect by itself. Returns the settings with that told."""
    get = (lambda k: p.get(k, "none")) if isinstance(p, dict) else (lambda k: getattr(p, k, "none"))
    if p is None:
        return p
    pool = [k for k in ((p.get("fx_pool") if isinstance(p, dict) else getattr(p, "fx_pool", "")) or "").split(",") if k in REAL + ["jpeg", *glitches.NAMES]]
    if pool and get("fx_all") in ("none", "auto"):                            # effects were ticked: this design gets of those
        from .metal import STYLES as metal
        g = random.Random(f"pool{style}{seed}")
        on = p.get("fx_on", "auto") if isinstance(p, dict) else p.fx_on
        mine = parted().get(style)
        balls = style in BALLED or mine and "fx_balls" in mine
        free = [k for k in ("fx_logo", "fx_page", "fx_balls") if get(k) in ("none", "auto") and (not mine or k in mine)]
        out = {"fx_all": "none", "fx_pool": ""}
        if style not in metal and (style in WHOLE or not _own(style)):        # one picture all over
            on = "all"
        if on == "auto":
            on = g.choice(["all", "all", *(["logo"] * 2 if not mine or "fx_logo" in mine else []), "page"] + (["balls"] * 2 if balls else []) + (["each"] * 2 if len(pool) > 1 else []))
        if on == "all":
            out["fx_all"] = g.choice(pool)
        elif on == "each":
            L = g.sample(pool, len(pool))
            out.update({k: L[i % len(L)] for i, k in enumerate(free)})
        elif "fx_" + on in free:
            out["fx_" + on] = g.choice(pool)
        return _with(p, out)
    if get("fx_all") != "auto":
        return p
    from . import sway
    if sway.jewels(style, p):                                                 # nobody wants his diamonds smeared by chance
        return _with(p, {"fx_all": "none"})
    from .metal import STYLES
    g = random.Random(f"fx{style}{seed}")
    out = {"fx_all": "none"}
    if style in STYLES and not any(get(k) not in ("none", "auto") for k in ("fx_logo", "fx_balls", "fx_page")) and g.random() < 0.17:
        kind = "jpeg" if g.random() < 0.7 else g.choice(REAL)
        balls = style in BALLED
        out[g.choice(["fx_logo", "fx_logo", "fx_all", "fx_page"] + (["fx_balls"] * 2 if balls else []))] = kind
        out["fx_grain"] = g.choice(["fine", "medium", "coarse"] if kind == "jpeg" else ["medium"])
    return _with(p, out)


def _with(p, out):
    if isinstance(p, dict):
        return dict(p, **out)
    q = copy.copy(p)
    for k, v in out.items():
        setattr(q, k, v)
    return q


BALLED = {"grind_marbles", "haze_marbles", "grind_mirrors", "dot_eyes", "grind_lava", "grind_drip", "grind_slime", "grind_pour"}


def plan(seed, metal=False):
    """What each part gets: {"page", "logo", "balls": 64 of them, "grain"}, or None when all stays as drawn. seed: anything that names the design."""
    if not wanted():
        return None
    p, g = params.get(), random.Random(zlib.crc32(repr(seed).encode()))
    some = REAL + ["jpeg"] if metal and p.word_set >= 3 else REAL
    one = lambda v: g.choice(some) if v == "random" else v if v in some or v in ("jpeg", "smooth") or v in glitches.NAMES else "none"
    if p.fx_all not in ("none", "auto", "mix"):
        a = one(p.fx_all)
        part = lambda v: a if p.word_set < 4 or v in ("none", "auto", "mix") else one(v)        # what was picked for one part goes before
        x, y, z = part(p.fx_page), part(p.fx_logo), part(p.fx_balls)
        got = {"page": x, "logo": y, "balls": [z] * 64}
        params.note(fx_all=a, fx_page=x if x != a else "none", fx_logo=y if y != a else "none", fx_balls=z if z != a else "none")
    elif p.fx_all == "mix":
        a, b, c = g.sample(some, 3)
        got = {"page": a, "logo": b, "balls": [c] * 64}
        params.note(fx_all="none", fx_page=a, fx_logo=b, fx_balls=c)
    else:
        got = {"page": one(p.fx_page), "logo": one(p.fx_logo)}
        L = some + ["none"]
        off = g.randrange(len(L))
        got["balls"] = [L[(i + off) % len(L)] for i in range(64)] if p.fx_balls == "mix" else [one(p.fx_balls)] * 64
        params.note(fx_all="none", fx_page=got["page"], fx_logo=got["logo"], fx_balls="mix" if p.fx_balls == "mix" else got["balls"][0])
    params.note(fx_grain=p.fx_grain)
    got["grain"] = {"fine": 0, "coarse": 2}.get(p.fx_grain, 1)
    return got


def _rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def _crush(small):
    """Saved far too small, twice: squares of 8, ripples round every edge, colours that run out of their lines."""
    a = small
    k = params.get().fx_quality
    for q in (max(1, min(75, round(9 * k))), max(1, min(60, round(5 * k)))):
        f = io.BytesIO()
        a.save(f, "JPEG", quality=q, subsampling=2)
        a = Image.open(io.BytesIO(f.getvalue())).convert("RGB")
    return np.asarray(a)


def _blocks(on):
    """Every square of 8 x 8 that is touched is taken in whole."""
    r, c = on.shape
    a = np.pad(on, ((0, -r % 8), (0, -c % 8)))
    a = a.reshape(a.shape[0] // 8, 8, a.shape[1] // 8, 8).max((1, 3))
    return np.repeat(np.repeat(a, 8, 0), 8, 1)[:r, :c]


def _grid(img, kind, grain, W, H, many=0):
    """The picture in the cells of a pixel effect: (number of the colour per cell, the colours, the size of a cell on a page W x H)."""
    c = min(W, H) / CELLS[kind][grain]
    cols, rows = math.ceil(W / c - 1e-6), math.ceil(H / c - 1e-6)
    h, w = img.shape[:2]
    k = w / W
    a = np.pad(img, ((0, max(0, math.ceil(rows * c * k) - h)), (0, max(0, math.ceil(cols * c * k) - w)), (0, 0)), mode="edge")
    small = Image.fromarray(a).resize((cols, rows), Image.BOX, (0, 0, min(a.shape[1], cols * c * k), min(a.shape[0], rows * c * k)))
    return (*_cells(small, kind, many), c)


def _cells(small, kind, many=0):
    """One pixel for every cell: (number of the colour per cell, the colours)."""
    from .geoart99 import _set
    cols, rows = small.size
    if kind in ("jpeg", "smooth") or kind in glitches.NAMES:
        q = _crush(small) if kind == "jpeg" else np.asarray(small)
        if many:                                                              # for shapes: fewer colours
            q = np.asarray(Image.fromarray(q).quantize(240 if kind == "smooth" else many, Image.Quantize.MEDIANCUT, kmeans=1, dither=Image.Dither.NONE).convert("RGB"))
        q = q.astype(int)
        code = q[..., 0] * 65536 + q[..., 1] * 256 + q[..., 2]
        u, idx = np.unique(code, return_inverse=True)
        return idx.reshape(rows, cols), ["#%06X" % v for v in u]
    if kind == "mosaic":
        q = np.asarray(small).astype(int) // 26 * 26 + 12
        q = np.minimum(q, 255)
        code = q[..., 0] * 65536 + q[..., 1] * 256 + q[..., 2]
        u, idx = np.unique(code, return_inverse=True)
        return idx.reshape(rows, cols), ["#%06X" % v for v in u]
    if kind == "bit":
        q = np.asarray(small).astype(np.float32) @ np.array([0.30, 0.59, 0.11], np.float32)
        q = np.clip((q - 128) * 1.25 + 128, 0, 255).astype(np.uint8)
        return _set(np.stack([q] * 3, -1), ["#0B0A0C", "#F7F2E6"]), ["#0B0A0C", "#F7F2E6"]
    return _set(small, PAL), PAL


def _amounts(img, kind):
    """How much of each ink, 0..1: [(amount, colour, angle)]."""
    a = img.astype(np.float32) / 255
    if kind == "cmyk":
        q = 1 - a
        k = np.clip(q.min(-1) * 1.05 - 0.12, 0, 1)
        q = np.clip((q - k[..., None] * 0.85) / np.maximum(1 - k[..., None] * 0.85, 0.05), 0, 1)
        q = np.where(k[..., None] > 0.9, 0, q)                                # nothing is seen under solid black
        return [(q[..., i], PROC[i][0], PROC[i][1]) for i in range(3)] + [(k, PROC[3][0], PROC[3][1])]
    v = 1 - a @ np.array([0.30, 0.59, 0.11], np.float32)
    return [(np.clip((v - 0.5) * 1.25 + 0.5, 0, 1), BLACK, 45 if kind == "ink" else 30)]


def _screen(X, Y, p, deg, kind):
    """The threshold of the dots (or lines) at (X, Y): evenly spread over 0..1."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    u, v = (X * c + Y * s) / p, (Y * c - X * s) / p
    if kind == "lines":
        v = v + 0.10 * np.sin(u * 0.55)
        return np.abs((v % 1.0) * 2 - 1)
    q = (np.cos(math.tau * u) + np.cos(math.tau * v)) / 4 + 0.5               # its values crowd at the middle: spread out
    return np.where(q < 0.5, 2 * q * q * 0.9 + 0.1 * q, 1 - (2 * (1 - q) ** 2 * 0.9 + 0.1 * (1 - q)))


# ---------------------------------------------------------------- in pixels, for videos and quick looks
def _soften(a, k):
    h, w = a.shape[:2]
    im = Image.fromarray(a)
    return np.asarray(im.resize((max(1, round(w / k)), max(1, round(h / k))), Image.BOX).resize((w, h), Image.BILINEAR)) if k > 1.2 else a


def _whole(img, kind, grain, mask):
    """The effect over the whole picture, and the mask as the effect has it (pixels take in every cell they touch)."""
    h, w = img.shape[:2]
    if kind == "smooth":
        return img, mask
    if kind in glitches.NAMES or kind in iris.PAGES:
        from . import mosh
        return mosh.melt(kind, img, mask, grain)
    if kind in CELLS:
        idx, pal, c = _grid(img, kind, grain, w, h)
        rows, cols = idx.shape
        J, I = np.minimum(((np.arange(h) + 0.5) / c).astype(int), rows - 1), np.minimum(((np.arange(w) + 0.5) / c).astype(int), cols - 1)
        out = np.array([_rgb(q) for q in pal], np.uint8)[idx][J][:, I]
        if mask is not None:
            a = np.pad(mask, ((0, math.ceil(rows * c) - h + 1), (0, math.ceil(cols * c) - w + 1)))
            m = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((cols, rows), Image.BOX, (0, 0, cols * c, rows * c)))
            m = _blocks(m > 40) if kind == "jpeg" else m > 14
            mask = m.astype(np.float32)[J][:, I]
        return out, mask
    p = min(w, h) / DOTS[kind][grain]
    soft = _soften(img, p * 0.45)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    out = np.empty((h, w, 3), np.float32)
    out[:] = _rgb(PAPER)
    for v, col, deg in _amounts(soft, kind):
        cov = np.clip((v - _screen(X, Y, p, deg, kind)) * p * 0.42 + 0.5, 0, 1).astype(np.float32)[..., None]
        out *= 1 - cov * (1 - np.array(_rgb(col), np.float32) / 255)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8), mask


def _boxes(M, gap):
    """Where a mask has anything: [(x0, x1, y0, y1)], things that stand apart one by one."""
    out, cols = [], np.flatnonzero(M.max(0) > 0)
    if not len(cols):
        return out
    cut = np.flatnonzero(np.diff(cols) > gap)
    for a, b in zip(np.concatenate([[0], cut + 1]), np.concatenate([cut, [len(cols) - 1]])):
        x0, x1 = int(cols[a]), int(cols[b]) + 1
        rows = np.flatnonzero(M[:, x0:x1].max(1) > 0)
        up = np.flatnonzero(np.diff(rows) > gap)
        for c, d in zip(np.concatenate([[0], up + 1]), np.concatenate([up, [len(rows) - 1]])):
            out.append((x0, x1, int(rows[c]), int(rows[d]) + 1))
    return out


def lay_in(out, img, kind, grain, M):
    """An effect of the picture img laid on out (h x w x 3, floats) where the mask M is: the same as _whole, reckoned only round there."""
    h, w = img.shape[:2]
    if kind in ("none", "smooth"):
        for x0, x1, y0, y1 in _boxes(M, 8) if kind == "smooth" else ():
            q = slice(y0, y1), slice(x0, x1)
            out[q] += (img[q] - out[q]) * M[q][..., None]
        return
    if kind in glitches.NAMES:                                                # these take from all over the picture
        q, m = _whole(img, kind, grain, M)
        out += (q - out) * m[..., None]
        return
    if kind in CELLS:
        c = min(w, h) / CELLS[kind][grain]
        step = 1 if kind == "mosaic" else 16                                  # (squares and dots lie where they would on the whole picture)
        cols, rows = math.ceil(w / c - 1e-6), math.ceil(h / c - 1e-6)
        for x0, x1, y0, y1 in _boxes(M, math.ceil(c * (2 if step == 1 else 20))):
            i0, j0 = int(x0 / c) // step * step, int(y0 / c) // step * step
            i1, j1 = min(cols, -(-math.ceil(x1 / c) // step) * step), min(rows, -(-math.ceil(y1 / c) // step) * step)
            a0, b0 = int(i0 * c), int(j0 * c)
            a1, b1 = math.ceil(i1 * c) + 1, math.ceil(j1 * c) + 1
            pad = lambda A: np.pad(A[b0:b1, a0:a1], ((0, max(0, b1 - h)), (0, max(0, a1 - w))) + ((0, 0),) * (A.ndim - 2), mode="edge" if A.ndim == 3 else "constant")
            box = (i0 * c - a0, j0 * c - b0, i1 * c - a0, j1 * c - b0)
            small = Image.fromarray(pad(img)).resize((i1 - i0, j1 - j0), Image.BOX, box)
            idx, pal = _cells(small, kind)
            m = np.asarray(Image.fromarray((np.clip(pad(M), 0, 1) * 255).astype(np.uint8)).resize((i1 - i0, j1 - j0), Image.BOX, box))
            m = _blocks(m > 40) if kind == "jpeg" else m > 14
            X, Y = np.arange(a0, min(w, a1 - 1)), np.arange(b0, min(h, b1 - 1))
            I, J = np.clip(((X + 0.5) / c).astype(int) - i0, 0, i1 - i0 - 1), np.clip(((Y + 0.5) / c).astype(int) - j0, 0, j1 - j0 - 1)
            q = slice(b0, b0 + len(Y)), slice(a0, a0 + len(X))
            on = m[J][:, I]
            out[q] = np.where(on[..., None], np.array([_rgb(z) for z in pal], np.float32)[idx][J][:, I], out[q])
        return
    p = min(w, h) / DOTS[kind][grain]
    for x0, x1, y0, y1 in _boxes(M, math.ceil(p * 3)):
        a0, b0, a1, b1 = max(0, x0 - 2 * int(p)) // 32 * 32, max(0, y0 - 2 * int(p)) // 32 * 32, min(w, x1 + 2 * int(p) + 1), min(h, y1 + 2 * int(p) + 1)
        soft = _soften(img[b0:b1, a0:a1], p * 0.45)[y0 - b0:y1 - b0, x0 - a0:x1 - a0]
        Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32) + 0.5
        got = np.empty((y1 - y0, x1 - x0, 3), np.float32)
        got[:] = _rgb(PAPER)
        for v, col, deg in _amounts(soft, kind):
            cov = np.clip((v - _screen(X, Y, p, deg, kind)) * p * 0.42 + 0.5, 0, 1).astype(np.float32)[..., None]
            got *= 1 - cov * (1 - np.array(_rgb(col), np.float32) / 255)
        q = slice(y0, y1), slice(x0, x1)
        out[q] += (got - out[q]) * M[q][..., None]


def paint(img, fx, letters, balls, masks=None, front=None):
    """front: the picture the logo is made from, if not img. img: h x w x 3. letters: how much each place belongs to the logo (0..1). balls: [(x, y, radius, number)] in pixels."""
    h, w = img.shape[:2]
    src, grain = img, fx["grain"]
    out = img.astype(np.float32)
    every = {fx["page"], fx["logo"], *(fx["balls"][q[3] % 64] for q in balls)} if masks is None else {fx["page"], *masks} if letters is None else {fx["page"], fx["logo"], *masks}
    if every == {"none"}:
        return img
    if len(every) == 1 and not (every & FOILED and (letters is not None or masks)):      # (foil has to know where the letters are)
        return _whole(src, every.pop(), grain, None)[0]
    if fx["page"] in FOILED:
        fx = dict(fx, page=iris.behind(fx["page"], fx["logo"] if letters is not None else next((k for k in FOILED if k in (masks or {})), "none"), iris.is_dark(img, letters)))
    groups = {}
    for x, y, r, no in balls:
        groups.setdefault(fx["balls"][no % 64], []).append((x, y, r))
    all_balls = np.zeros((h, w), np.float32)
    for M in (masks or {}).values():
        all_balls = np.maximum(all_balls, M)
    masks = dict(masks or {})
    for kind, L in groups.items():
        M = masks[kind] = np.zeros((h, w), np.float32)
        for x, y, r in L:
            x0, x1, y0, y1 = max(0, int(x - r) - 1), min(w, int(x + r) + 2), max(0, int(y - r) - 1), min(h, int(y + r) + 2)
            if x0 < x1 and y0 < y1:
                d = np.hypot(np.arange(x0, x1) + 0.5 - x, (np.arange(y0, y1) + 0.5 - y)[:, None])
                M[y0:y1, x0:x1] = np.maximum(M[y0:y1, x0:x1], np.clip(r - d + 0.5, 0, 1))
        all_balls = np.maximum(all_balls, M)
    if fx["page"] != "none":
        q = _whole(src, fx["page"], grain, None)[0]
        k = ((1 - (0 if letters is None else letters)) * (1 - all_balls))[..., None]
        out += (q - out) * k
    if (fx["logo"] != "none" or front is not None) and letters is not None:
        q, M = _whole(src if front is None else front, fx["logo"], grain, letters) if fx["logo"] != "none" else (front, letters)
        out += (q - out) * (M * (1 - all_balls))[..., None]
    for kind, M in masks.items():
        if kind != "none":
            q, M = _whole(src, kind, grain, M)
            out += (q - out) * M[..., None]
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- as shapes, for the still picture
def _cover(W, H, G, side):
    from .export import render
    from .overprint import _to_path
    d = Doc(W, H, "#000000")
    if G:
        d.add("x", Shape(_to_path(G), fill="#FFFFFF", evenodd=True))
    return np.asarray(render(d, side).convert("L")).astype(np.float32) / 255


def vector(doc, fx, letters, balls, layers=("Page effect", "Logo", "Glass"), groups=None, img=None, front=None):
    """Lay the effects over a finished design. letters: its logo as clipper polygons; balls: [(x, y, radius, number)]; groups: {effect: polygons}
    in place of the balls; img: the picture they are made from, if not the design as it is."""
    from .export import render
    from .geoart61 import _pixels
    from .geoart69 import _areas
    from .geoart98 import _disc
    from .overprint import SC, _clip, _polys, _to_path, _union
    W, H = doc.width, doc.height
    m, side = min(W, H), round(max(W, H) / min(W, H) * 1080)
    img = np.asarray(render(doc, side).convert("RGB")) if img is None else img
    if front is not None:                                                     # the logo is made from another picture than the rest
        front = np.asarray(Image.fromarray(np.asarray(front).astype(np.uint8)).resize(img.shape[1::-1], Image.BICUBIC))
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    groups = {k: _clip(G, page, AND) for k, G in groups.items()} if groups else {}
    for x, y, r, no in balls:
        groups.setdefault(fx["balls"][no % 64], []).extend(_clip(_disc(x, y, r), page, AND))
    Gb = _union([q for L in groups.values() for q in L]) if groups else []
    Gl = _clip(letters, page, AND) if letters else []
    if Gb and Gl:
        Gl = _clip(Gl, Gb, SUB)
    Gp = _clip(page, _union(Gl + Gb), SUB) if Gl or Gb else page
    every = {fx["page"], fx["logo"], *groups} if letters else {fx["page"], *groups}
    jobs = [(fx["page"], page, layers[0], True)] if len(every) == 1 and not (every & FOILED and (Gl or Gb)) else \
        [(fx["page"], Gp, layers[0], True), (fx["logo"], Gl, layers[1], False)] + [(k, G, layers[2], False) for k, G in groups.items()]

    if jobs[0][0] in FOILED and len(jobs) > 1:                                # (the letters have to be read on it)
        jobs[0] = (iris.behind(jobs[0][0], next((k for k, G, *_q in jobs[1:] if G and k in FOILED), fx["logo"]), iris.is_dark(img)), *jobs[0][1:])

    def put(where, G, col):
        if G:
            doc.add(where, Shape(_to_path(G), fill=col, evenodd=True))
    rest = img
    for kind, G, where, exact in jobs:
        img = front if front is not None and where == layers[2 if fx["logo"] == "none" else 1] else rest
        if kind == "none" or not G:
            continue
        doc.layer(where)
        full = G is page
        if kind in FOILED or kind in iris.PAGES:                                                    # as smooth shapes, a step of colour each
            from . import anim
            iris.shapes(doc, where, img, G, kind, anim._SEED.get() or 0, full or exact, getattr(params.get(), "fx_mosh", 1.0), None if full or exact else _cover(W, H, G, side))
            continue
        if kind in glitches.NAMES:
            from . import mosh
            straight, fine = img, None if full else _cover(W, H, G, side)
            if fine is not None and fine.shape != img.shape[:2]:
                fine = np.asarray(Image.fromarray((fine * 255).astype(np.uint8)).resize(img.shape[1::-1])).astype(np.float32) / 255
            if fine is not None and not exact and doc.background:
                fine = glitches.only(img, fine, _rgb(doc.background))
            img, spoilt = mosh.melt(kind, img, None if exact else fine, fx["grain"])
        if kind in CELLS:
            idx, pal, c = _grid(img, kind, fx["grain"], W, H, 40)
            rows, cols = idx.shape
            if full:
                _pixels(doc, where, idx + 1, c, [None] + pal, W, H)
                continue
            fine = spoilt if kind in glitches.NAMES and not exact else _cover(W, H, G, side)
            k = side / max(W, H)
            a = np.pad(fine, ((0, math.ceil(rows * c * k) - fine.shape[0] + 1), (0, math.ceil(cols * c * k) - fine.shape[1] + 1)))
            on = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((cols, rows), Image.BOX, (0, 0, cols * c * k, rows * c * k))).astype(int)
            whole = on >= 254 if exact else _blocks(on > 40) if kind == "jpeg" else on > 14
            if exact:                                                         # what lies at an edge is cut along it, and reaches under the rest
                cut = {}
                for j, i in zip(*np.nonzero((on > 0) & ~whole)):
                    cut.setdefault(int(idx[j, i]), []).append([((i - 0.25) * c, (j - 0.25) * c), ((i + 1.25) * c, (j - 0.25) * c), ((i + 1.25) * c, (j + 1.25) * c), ((i - 0.25) * c, (j + 1.25) * c)])
                for q, L in cut.items():
                    put(where, _clip(_union(_polys(L)), G, AND), pal[q])
            _pixels(doc, where, np.where(whole, idx + 1, 0), c, [None] + pal, W, H)
            if kind in glitches.NAMES:
                img = straight
            continue
        p = m / DOTS[kind][fx["grain"]]
        step = p / 7
        cols, rows = math.ceil(W / step) + 2, math.ceil(H / step) + 2
        k = side / max(W, H)
        soft = _soften(img, p * k * 0.45)
        I, J = np.minimum(((np.arange(cols)) * step * k).astype(int), soft.shape[1] - 1), np.minimum(((np.arange(rows)) * step * k).astype(int), soft.shape[0] - 1)
        small = soft[J][:, I]
        near = None
        if not full:                                                          # only where it is needed
            a = _cover(W, H, pc_offset(G, p * SC), side)
            near = a[J][:, I] > 0.02
        Y, X = np.mgrid[0:rows, 0:cols] * step
        put(where, G, PAPER)
        inks = []
        for v, col, deg in _amounts(small, kind):
            F = v - _screen(X, Y, p, deg, kind)
            if near is not None:
                F = np.where(near, F, -1.0)
            A = [q for q in pc.CleanPolygons(_areas(F, 0.0, step), 0.022 * p * SC) if len(q) > 2 and abs(pc.Area(q)) > (0.13 * p * SC) ** 2]
            inks.append((_clip(A, G, AND) if A else [], col))
        over = lambda *C: "#%02X%02X%02X" % tuple(round(255 * math.prod(_rgb(c)[i] / 255 for c in C + (PAPER,))) for i in range(3))
        if kind != "cmyk":
            put(where, inks[0][0], BLACK)
            continue
        (C, c), (M, g), (Yy, y), (K, b) = inks
        both = lambda P, Q: [q for q in _clip(P, Q, AND) if abs(pc.Area(q)) > (0.10 * p * SC) ** 2] if P and Q else []
        cm, cy, my = both(C, M), both(C, Yy), both(M, Yy)
        for G2, col in ((C, over(c)), (M, over(g)), (Yy, over(y)), (cm, over(c, g)), (cy, over(c, y)), (my, over(g, y)), (both(cm, Yy), mix(over(c, g, y), "#3A2A2A", 0.2)), (K, b)):
            put(where, G2, col)
    return doc


def pc_offset(G, d):
    o = pc.PyclipperOffset(2, 200)
    o.AddPaths(G, pc.JT_MITER, pc.ET_CLOSEDPOLYGON)
    return o.Execute(d)


# ---------------------------------------------------------------- pictures of many things: the motion illusions and the graffiti
WHOLE = {"love_silk", "love_melt", "orb_illusion", "orb_motion"}              # one picture all over: nothing can be told apart in them
SINGLE = ("blob_orbit", "blob_tumble", "dither_blobs", "lava_lines", "lava_ribbons", "lava_etched")     # whose blobs are known one by one (blobfx.py)
_AREA = {}


def parted():
    """Styles that tell their parts themselves (doc.parts): {style: what the settings fx_logo, fx_balls and fx_page mean there}."""
    from . import geoart103
    front = {"fx_balls": "Lava or balls in front", "fx_page": "The tunnel"}
    blobs = {"fx_balls": "All other blobs", "fx_page": "The background"}
    return {**{k: blobs for k in SINGLE}, **{k: {"fx_logo": "The letters", "fx_balls": "The balls", "fx_page": "The background"} for k in LETTERED}, "lava_classic": {"fx_logo": "The wax", "fx_balls": "The lamps", "fx_page": "The background"}, "fractal_dive": {"fx_logo": "The faces", "fx_page": "The holes"}, "fractal_morph": {"fx_logo": "The bright parts", "fx_page": "The dark parts"}, "fractal_grow": {"fx_logo": "The branches", "fx_page": "The background"},
            "zoom_frames": {"fx_logo": "The frames", "fx_balls": "The tiles", "fx_page": "The background"}, **{k: front for k in geoart103.ALL - set(geoart103.METAL)}}


def scenes():
    """The motion illusions that take effects (their shapes stand still, only the colours run)."""
    from . import anim
    return (set(anim.TURNING) - {"phantom_grind", "grind_haze"}) | WHOLE


LETTERED = {"brick_drift", "brick_volt", "brick_fire", "brick_surge", "brick_orbit", "brick_isles", "brick_echo", "brick_burst", "brick_skyline", "brick_train", "brick_sea", "brick_rows", "brick_balloons", "brick_cake", "brick_bloom", "brick_parade", "brick_fireworks"}                                                    # letterings in other categories that take the lightning and the fire of the logos


def home(module, style):
    """Where a design is at home, for what only goes on logos."""
    return "vsg.metal" if style in LETTERED else module


def takes(style):
    """Does dress() put the effects on it? (The metal logos see to it themselves; flags stay as they are.)"""
    return _own(style) or not _never(style)


def _set(style):
    """A metal logo that is set with stones (bling.py): its parts are told apart like those of the bling letters."""
    from . import sway
    return style in sway.SOLID and sway.jewels(style, params.get())


def _own(style):
    """Styles whose parts can be told apart."""
    return style.startswith(("graf_", "bling_")) and style != "graf_lofi" or _set(style) or style in scenes() or style in parted()


_NEVER = set()


def _never(style):
    if not _NEVER:
        from . import batch, metal
        _NEVER.update(metal.STYLES, batch.CATEGORIES["Flags of the world"][1].STYLES, {"graf_lofi"})
    return style in _NEVER or "flag" in style


def _pieces(doc, behind=()):
    """Everything that lies on the page, one by one: [polygons of one thing with its holes]."""
    from .core import subpaths
    from .overprint import SC
    hero = getattr(doc, "hero", None)
    if hero:
        return [list(hero)]
    body = getattr(doc, "body", None)
    if body:                                                                  # it knows its outlines: no need to add up every flake of glitter
        return [list(q) for q in body if q]
    P = pc.Pyclipper()
    behind = {id(s) for s in behind or ()}
    for name, L in doc.layers:
        for s in L:
            if not s.fill or name in ("Wall", "Glow") or id(s) in behind:                                  # (that belongs to the page itself)
                continue
            R = [[(int(x * SC), int(y * SC)) for x, y in r] for r in subpaths(s.path) if len(r) > 2]
            R = pc.SimplifyPolygons(R, pc.PFT_EVENODD if s.evenodd else pc.PFT_NONZERO)
            if R:
                P.AddPaths(R, pc.PT_SUBJECT, True)
    try:
        tree = P.Execute2(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)
    except pc.ClipperException:
        return []
    out, todo = [], list(tree.Childs)
    least = (0.004 * min(doc.width, doc.height) * SC) ** 2
    while todo:
        q = todo.pop()
        if abs(pc.Area(q.Contour)) > least:
            out.append([q.Contour] + [c.Contour for c in q.Childs])
        for c in q.Childs:
            todo.extend(c.Childs)
    out.sort(key=lambda G: (round(min(p[1] for p in G[0]) / SC / doc.height * 6), min(p[0] for p in G[0])))
    return out


def _parts(doc, style, seed):
    """(the effects, {effect: polygons})."""
    fx = plan((style, seed))
    p = params.get()
    if style in WHOLE or style in SINGLE or not _own(style):
        if fx is None or p.fx_all in ("none", "auto"):
            return None, None
        return dict(fx, logo=fx["page"]), {}
    if fx is None:
        return None, None
    G = _pieces(doc, getattr(doc, "back", None) if fx["logo"] in FOILED else ())      # (a glow behind the letters is no letter)
    kinds = [fx["logo"]] * len(G)
    if p.fx_logo == "mix" and p.fx_all in ("none", "auto") or p.fx_all == "mix":
        g, last = random.Random(zlib.crc32(repr((style, seed, "mix")).encode())), None
        for i in range(len(G)):
            last = kinds[i] = g.choice([k for k in REAL if k != last and (k != fx["page"] or fx["page"] == "none")])
    out = {}
    for k, q in zip(kinds, G):
        out.setdefault(k, []).extend(q)
    return fx, out


@contextlib.contextmanager
def known(seed):
    """What spoils a picture goes by the number of the design: also where it is drawn by itself, outside a video."""
    from . import anim, mosh
    tok, calm = None if anim._SEED.get() else anim._SEED.set(seed), mosh.CALM.set(True)
    try:
        yield
    finally:
        mosh.CALM.reset(calm)
        if tok is not None:
            anim._SEED.reset(tok)


def dress(doc, info, style, seed):
    """The effects on a finished design (see _dress)."""
    if style.startswith(("graf_", "bling_")) or style in LETTERED or _set(style):      # (letterings: as they are)
        return _dress(doc, info, style, seed)
    look = getattr(doc, "paint", None)
    with known(seed):
        doc = _dress(doc, info, style, seed)
    new = getattr(doc, "paint", None)
    if new is not None and new is not look:                                   # (that is drawn later)
        def paint(w, h):
            with known(seed):
                return new(w, h)
        doc.paint = paint
    return doc


def _dress(doc, info, style, seed):
    """Put what was asked for on a finished design. Called for the still picture (vsg/batch.py) and for every frame of a video (vsg/anim.py)."""
    from . import anim
    mine = getattr(doc, "parts", None)
    if mine and "blobs" in mine:
        from . import blobfx
        if blobfx.ASKED.get():                                                # somebody only wants to know who they are
            raise blobfx.Found(mine)
    if mine:                                                                  # it knows its parts itself
        fx = plan((style, seed))
        if fx and "blobs" in mine:
            from . import blobfx
            blobfx.lay(doc, info, fx, mine)
        elif fx:
            over(doc, fx, mine.get("logo") or (lambda w, h: np.zeros((h, w), np.float32)), mine.get("round", ()), mine.get("balls"))
            if info is not None:
                told(info, fx, [fx["balls"][0]])
        return doc
    if anim.t() is None and not anim.QUICK.get():
        fx, groups = _parts(doc, style, seed)
        if fx and (style.startswith(("graf_", "bling_")) or _set(style)) and fx["page"] != "none":         # the wall goes on under the writing: that may float in a video
            back = Doc(doc.width, doc.height, doc.background)
            back.layers = [(n, list(L)) for n, L in doc.layers if n == "Wall"]
            vector(back, dict(fx, logo=fx["page"]), [], [], ("Page effect",) * 3)
            doc.layers[:] = [("Page effect", L) for n, L in back.layers if n == "Page effect"] + [q for q in doc.layers if q[0] != "Wall"]
            told(info, fx, groups)
            fx = dict(fx, page="none")
        if fx:
            vector(doc, fx, None, [], ("Page effect", "Shapes effect", "Shapes effect"), groups)
            told(info, fx, groups)
        return doc
    key = (style, seed, doc.width, doc.height, repr(params.get()))
    if key not in _AREA:
        _AREA.clear()
        _AREA[key] = (*_parts(doc, style, seed), {})
    fx, groups, masks = _AREA[key]
    if not fx:
        return doc
    if info is not None:
        told(info, fx, groups)
    old = Doc(doc.width, doc.height, doc.background, doc.clip)
    old.layers, old.paint = doc.layers, getattr(doc, "paint", None)
    m = min(doc.width, doc.height) * 1e-5 * (1 + (anim.t() or 0.0))
    from .core import polygon
    doc.layers = []
    doc.add("Page", Shape(polygon([(0, 0), (m, 0), (0, m)]), fill="#808080"))

    def look(w, h):
        from .export import render
        img = np.asarray(render(old, max(w, h), supersample=2).convert("RGB").resize((w, h)))
        if (w, h) not in masks:
            masks.clear()
            masks[w, h] = {}
            for k, G in groups.items():
                a = np.asarray(Image.fromarray((_cover(old.width, old.height, G, max(w, h)) * 255).astype(np.uint8)).resize((w, h)))
                masks[w, h][k] = a.astype(np.float32) / 255
        return Image.fromarray(paint(img, fx, None, [], masks[w, h]))
    doc.paint = look
    return doc


MELTS = ("pixel", "bit", "mosaic", "jpeg")


def _melted(cover, own, kinds, grain, w, h):
    """Where letters and liquid run into one another and one of them has an effect: (the letters', the liquid's), on w x h places. Letters of pixels
    crumble into the liquid pixel by pixel; anything else fades."""
    from . import clay
    size = lambda A: np.asarray(Image.fromarray(np.clip(A, 0, 1).astype(np.float32)).resize((w, h), Image.BILINEAR))
    cover, own, m = size(cover), size(own), min(w, h)
    kind = next((k for k in kinds if k in MELTS), None)
    c = m / (min(CELLS[kind][grain], 240) if kind else 240)
    k = clay_blur(cover, 1.5 * c)
    soft = np.clip(clay_blur(own * cover, 1.5 * c) / np.maximum(k, 1e-3), 0, 1)      # (among what is liquid at all: the page has no say)
    soft = soft * soft * (3 - 2 * soft)
    if kind:
        c = m / CELLS[kind][grain]
        n = 8 if kind == "jpeg" else 1                                        # (whole squares of 8)
        cols, rows = math.ceil(w / c / n - 1e-6), math.ceil(h / c / n - 1e-6)
        P = np.pad(soft, ((0, max(0, math.ceil(rows * c * n) - h)), (0, max(0, math.ceil(cols * c * n) - w))), mode="edge")
        a = np.asarray(Image.fromarray(P.astype(np.float32)).resize((cols, rows), Image.BOX, (0, 0, cols * c * n, rows * c * n)))
        on = a > np.clip(clay.screen(rows, cols), 0, 1) * 0.86 + 0.07
        fx, fy = (np.arange(w) + 0.5) / c / n, (np.arange(h) + 0.5) / c / n
        pick = on[np.minimum(fy.astype(int), rows - 1)][:, np.minimum(fx.astype(int), cols - 1)]
        e = 0.6 / c / n                                                       # (off the border lines of the cells, or the next one would count as touched)
        inner = ((fy % 1 > e) & (fy % 1 < 1 - e))[:, None] & ((fx % 1 > e) & (fx % 1 < 1 - e))[None]
        there = cover > 0.5
        mine, rest = there & pick, there & ~pick
        if kinds[0] in MELTS:
            return (mine & inner).astype(np.float32), rest.astype(np.float32)
        return mine.astype(np.float32), (rest & inner).astype(np.float32)
    if any(k in glitches.NAMES for k in kinds):                               # (torn as it is)
        soft = np.clip((soft - 0.5) * 6 + 0.5, 0, 1)
    return cover * soft, cover * (1 - soft)


def clay_blur(A, s):
    from .pour import _blur
    return _blur(np.asarray(A, np.float32), s)


def over(doc, fx, letters, balls=(), liquid=None, meet=None):
    """meet: for letters that run into a liquid, how (geoart104._logo_in). Lay the effects over a picture that is painted. letters(w, h), liquid(w, h): how much of each place belongs to them, asked after the picture
    has been drawn; balls: [(x, y, radius, number)] on the page."""
    from . import anim
    if not fx:
        return doc
    W, H = doc.width, doc.height
    if anim.t() is None and not anim.QUICK.get():
        from .geoart63 import _loops
        from .overprint import SC

        def outline(M):
            if M is None:
                return []
            k = W / M.shape[1]
            return pc.SimplifyPolygons([[(int(x * k * SC), int(y * k * SC)) for x, y in r] for r in _loops(M.astype(np.float32), 0.5)], pc.PFT_EVENODD)
        k = 720 / min(W, H)
        w, h = round(W * k), round(H * k)
        if meet:
            cover, own, front = meet(w, h)
            L, G = _melted(cover, own, (fx["logo"], fx["balls"][0]), fx["grain"], round(W * 1080 / min(W, H)), round(H * 1080 / min(W, H)))
            if not {fx["logo"], fx["balls"][0]} & set(MELTS):                 # (shapes don't fade: they meet half way)
                L, G = L * 1.0 > G, None
            else:
                G = G > 0.5
            L = np.asarray(L, np.float32)
            G = (np.asarray(Image.fromarray(np.clip(cover, 0, 1).astype(np.float32)).resize(L.shape[::-1], Image.BILINEAR)) > 0.5) & (L < 0.5) if G is None else G
            return vector(doc, fx, outline(L), [], ("Page effect", "Logo effect", "Glass effect"), {fx["balls"][0]: outline(np.asarray(G, np.float32))}, front=front)
        wet = outline(liquid(w, h)) if liquid else []
        return vector(doc, fx, outline(letters(w, h)), list(balls), ("Page effect", "Logo effect", "Glass effect"), {fx["balls"][0]: wet} if wet else None)
    look = doc.paint

    def paint_(w, h):
        img = np.asarray(look(w, h).convert("RGB"))
        size = lambda M: None if M is None else np.asarray(Image.fromarray((np.clip(M, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32) / 255
        q = w / W
        if meet:
            cover, own, front = meet(w, h)
            L, G = _melted(cover, own, (fx["logo"], fx["balls"][0]), fx["grain"], w, h)
            front = np.asarray(Image.fromarray(front.astype(np.uint8)).resize((w, h), Image.BICUBIC if front.shape[0] > 0.6 * h else Image.NEAREST))
            return Image.fromarray(paint(img, fx, L, [], {fx["balls"][0]: G}, front))
        wet = size(liquid(w, h)) if liquid else None
        return Image.fromarray(paint(img, fx, size(letters(w, h)), [(x * q, y * q, r * q, no) for x, y, r, no in balls], None if wet is None else {fx["balls"][0]: wet}))
    doc.paint = paint_
    return doc


WORDS = {"holo": ["holographic", "iridescent", "y2k", "foil", "chrome"], "oil": ["iridescent", "oil slick", "holographic", "chrome", "dark"], "gif": ["dithered", "pixel", "retro web", "low resolution"], "glit": ["glitter", "sparkle", "y2k", "2000s"], "slit": ["warped", "distorted", "wavy", "slit scan"], "kaleido": ["kaleidoscope", "symmetry", "mandala", "psychedelic"], "heat": ["thermal", "heat map", "infrared", "thermal camera"], "sort": ["pixel sorting", "glitch art", "glitch", "streaks"], "tear": ["glitch", "glitch art", "distorted", "rgb split"], "vhs": ["vhs", "retro tape", "80s", "analog", "glitch"], "ascii": ["ascii art", "text art", "terminal", "hacker", "code"], "mosh": ["datamosh", "glitch", "glitch art", "corrupted video", "melting"], "jpeg": ["low quality", "compressed", "glitch"], "pixel": ["pixel art", "dither"], "mosaic": ["pixelated", "pixel"], "bit": ["1 bit", "dither", "black and white"], "cmyk": ["cmyk", "halftone", "print dots"],
         "ink": ["halftone", "ink", "dots"], "lines": ["engraving", "line art", "etching"]}


def told(info, fx, groups=()):
    """Keywords for what was put on."""
    L = [w for k in dict.fromkeys([fx["page"], fx["logo"], *groups]) if k in WORDS for w in WORDS[k]]
    tags = list(info.get("tags", []))
    info["tags"] = tags[:4] + [w for w in dict.fromkeys(L) if w not in tags][:5] + tags[4:]
