"""Holographic foil: whatever it lies on is blown up like a balloon, mirrors a studio, and its colour runs through the rainbow with the way it faces.
For the letters of any logo, for its page, and as a filling of bling letters. (The single balloons of holo.py are made one by one; this one takes any shape.)"""
import math

import numpy as np

from .core import mix
from .holo import FOIL

F = np.float32
NAMES = {"holo": "Holographic foil", "oil": "Oil slick (dark holographic)"}
OIL = ["#04030A", "#0E0820", "#241050", "#4A1C8C", "#8A2AA8", "#D0409A", "#F0805A", "#E8D04A", "#58D88A", "#22B4D8", "#3A68E8", "#8A78F4", "#E0D8FF", "#FFFFFF"]
RAMP = {"holo": FOIL["holo"], "oil": OIL, "dim": [mix(c, "#07041A", 0.48) for c in [*OIL[:-2], "#B8A0F8"]], "pale": [mix(c, "#FFFFFF", 0.52) for c in FOIL["holo"]]}


PAGES = ("dim", "pale")                                                       # foil for what lies behind letters


def behind(page, logo, dark):
    """Which foil a page gets, so that the letters on it can be read. dark: whether the page was dark."""
    return "dim" if logo == "holo" else "pale" if logo == "oil" else "dim" if dark else "pale"


def is_dark(a, M=None):
    """Whether a page is dark, where no letters are."""
    v = _lum(a[::4, ::4])
    if M is not None:
        v = v[M[::4, ::4] < 0.1]
    return not v.size or float(v.mean()) < 0.5


def table(kind, n=90):
    from .bling import _soft, _steps
    return _soft(_steps(RAMP[kind], 60), 3.0, n)


def _blur(A, s):
    from .ugkit import gauss
    return gauss(A.astype(F), max(0.6, float(s)))


def _shine(Z, x, y, phase, deep=False, soft=0.75):
    """The field of colour (0..1) of a relief Z: where it looks, and what it sees there."""
    from .solids import _studio
    gy, gx = np.gradient(Z)
    k = 1 / np.sqrt((gx * gx + gy * gy) * 2.2 + 1)
    nx, ny, nz = -gx * 1.48 * k, -gy * 1.48 * k, k
    X, Y = np.tanh(0.45 * x), np.tanh(0.45 * y)
    rx, ry, rz = 2 * nz * nx + 0.30 * X, 2 * nz * ny + 0.30 * Y, 2 * nz * nz - 1
    q = np.sqrt(rx * rx + ry * ry + rz * rz) + 1e-6
    rx, ry, rz = rx / q, ry / q, rz / q
    v = _studio(rx, ry, rz)
    lit = np.clip(-0.48 * nx - 0.66 * ny + 0.58 * nz, 0, 1)
    t = 0.16 + 0.68 * (0.5 + 0.5 * np.sin(4.4 * ry + 2.9 * rx + 2.0 * x + 0.7 * np.sin(1.3 * y + 0.6 * x) + phase + 1.3 * np.sin(2.1 * rx - 1.2 * y)))
    t = t * (1 - np.clip((0.20 - v) * 3.4, 0, 0.80))
    t = np.where(v > 0.60, t + (1 - t) * np.clip((v - 0.60) * 3.0, 0, 1), t)
    t = np.where(lit > 0.965, t + (1 - t) * np.clip((lit - 0.965) * 40, 0, 1), t)
    return _blur(np.clip(t, 0, 0.998), soft)


_HELD = {}


def _held(u, h, w, seed):
    """All frames of a video are made with the measure of the first: it must not waver with every frame, or all that is mirrored trembles."""
    if not FILM:
        return u
    key = (h, w, seed)
    old = _HELD.get(key)
    if old is None or not 0.80 < u / old < 1.25:                              # (another design, or a part that has just come in)
        if len(_HELD) > 40:
            _HELD.clear()
        _HELD[key] = old = u
    return old


FILM = []                                                                     # something in it while the frame of a video is made


def width(M):
    """How thick the strokes of a shape are, about, in its own points."""
    gy, gx = np.gradient(M.astype(F))
    return 2.0 * float(M.sum()) / max(1.0, float(np.hypot(gx, gy).sum()))


def blown(M, phase=0.0, bump=None, much=1.0, seed=0):
    """A shape (0..1 on a grid) as a balloon: its field of colour. bump: a picture on it that shows as relief."""
    h, w = M.shape
    a = width(M)
    u = _held(float(np.clip(a / 0.24, 8.0, 0.60 * h)), h, w, seed)            # (the height of a letter with such strokes)
    Y, X = np.mgrid[0:h, 0:w].astype(F)
    all_ = max(1e-3, float(M.sum()))
    mx, my = float((M.sum(0) * np.arange(w)).sum()) / all_, float((M.sum(1) * np.arange(h)).sum()) / all_
    x, y = (X - mx) / u, (Y - my) / u                                         # (told from the middle of the letters: what they mirror moves along with them)
    U = np.clip(sum(q * np.clip(2 * _blur(M, max(0.5, u * s)) - 1, 0, 1) for s, q in ((0.014, 0.16), (0.030, 0.24), (0.058, 0.32), (0.105, 0.28))), 0, 1)
    Z = _blur(np.sqrt(U * (2 - U)), max(0.7, 0.012 * u) if not FILM else max(1.8 * h / 720, 0.026 * u))      # (in a video nothing may be finer than what a frame can hold)
    Z = Z + 0.045 * np.sin(5.1 * x + 3.7 * y + seed) * np.sin(4.3 * y - 2.2 * x + 2 * seed)
    Z = Z + (0.0 if FILM else 0.016) * np.exp(-((U - 0.18) / 0.13) ** 2) * np.sin(44 * x + 9 * np.sin(6 * y)) * np.sin(38 * y + 7 * np.sin(5 * x))
    Z = Z * u * 0.19
    if bump is not None:
        Z = Z + _blur(bump, max(0.8, h / (260 if not FILM else 170))) * h * 0.011
    g = 3.2 * u / h
    return _calm(_shine(Z * (0.55 + 0.45 * much), x * max(0.35, min(1.6, g)), y * max(0.35, min(1.6, g)), phase, soft=0.75 if not FILM else max(0.75, 1.5 * h / 720)), M)


def _calm(T, M):
    """Where a part is only a few points wide (drips, thorns, hairs) no reflection fits on it: it would leap from frame to frame. There the foil has one soft colour that
    runs along the part, without the dark and the glaring ends, and the wider the part gets, the more it mirrors."""
    s = min(M.shape) / 720
    a = np.clip(M, 0, 1).astype(F)
    r = 9.0 * s
    c = _blur(a, r)                                                           # of a thin stroke little is left
    c = _blur(c * a * a, r) / np.maximum(1e-3, _blur(a * a, r))               # the same all across the stroke
    k = np.clip((c - 0.42) / 0.30, 0, 1)
    k = _blur(k * k * (3 - 2 * k), 2.0 * s)
    q = a * a
    far = _blur(T * q, 11.0 * s) / np.maximum(1e-3, _blur(q, 11.0 * s))
    near = _blur(T * q, 3.5 * s) / np.maximum(1e-3, _blur(q, 3.5 * s))
    soft = 0.5 + 0.85 * (0.88 * far + 0.12 * near - 0.5)
    return np.where(_blur(q, 9.0 * s) > 2e-3, soft + (T - soft) * k, T)


def crumpled(h, w, seed, phase=0.0, much=1.0):
    """A sheet of it that has been crumpled and laid flat again."""
    from .bling import _noise
    g = np.random.default_rng(abs(int(seed)) % (1 << 31))
    m = min(h, w)
    Y, X = np.mgrid[0:h, 0:w].astype(F)
    Z = np.zeros((h, w), F)
    a, b = (_noise(g, h, w, 0.22 * m)[:h, :w] - 0.5 for _ in range(2))
    for size, tall in ((0.42, 1.0), (0.20, 0.55), (0.10, 0.26)):
        q = _noise(g, h, w, max(3.0, size * m))[:h, :w] - 0.5
        q = q + 0.35 * (a * np.cos(7 * X / m) + b * np.sin(6 * Y / m)) * size
        Z += tall * (0.16 - np.sqrt(q * q + 0.0004)) * m * 0.42                # (folds: sharp ridges)
    return _shine(_blur(Z, m / 260) * (0.5 + 0.5 * much), (X - w / 2) / (0.55 * m), (Y - h / 2) / (0.55 * m), phase, soft=1.1)


KEY = "#14F03C"                                                                # letters that wait for their foil, in a video


def keyed(a, kind, seed, t, secs, much):
    """A frame whose letters are of the key colour, with foil in place of it."""
    b = a.astype(F)
    gap = b[..., 1] - np.maximum(b[..., 0], b[..., 2])
    if gap.max() < 60:
        return a
    M = np.clip((gap - 12) / np.maximum(48, 0.90 * _highest(gap, max(2, round(a.shape[0] / 180))) - 12), 0, 1)      # (how much of a point is letter: soft edges stay soft)
    near = (_blur(M, a.shape[0] / 300) > 0.04) | (_blur(M, a.shape[0] / 26) > 0.004) & (gap / np.maximum(b[..., 1], 1) > 0.11)      # (the sides of the letters have taken on some of it)
    flat = np.where(near[..., None], np.stack([b[..., 0], np.minimum(b[..., 1], np.maximum(b[..., 0], b[..., 2])), b[..., 2]], -1), b)      # nothing green is left
    full = _colours_under(lay(np.full_like(a, 190), M, seed, t, secs, much, 1, kind, whole=True)[0].astype(F), M)
    return np.clip(flat * (1 - M[..., None]) + full * M[..., None] + 0.5, 0, 255).astype(np.uint8)


def _highest(A, r):
    """The highest value within r points."""
    from PIL import Image, ImageFilter
    q = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * min(r, 6) + 1))
    return _blur(np.asarray(q), r)


def _colours_under(f, M):
    """The foil as it goes on beneath its soft edge, as far as thin parts are nowhere whole."""
    a = np.clip(M, 0, 1) ** 2
    w = _blur(a, 1.6)
    g = np.stack([_blur(f[..., i] * a, 1.6) for i in range(3)], -1) / np.maximum(1e-4, w)[..., None]
    k = np.clip((M - 0.75) * 5, 0, 1)[..., None]
    return np.where((w < 1e-4)[..., None], f, g + (f - g) * k)


def letters(a, on, near):
    """How much of every point of a frame is letter. on: about where the logo is; near: that without its glow, in coarse steps (glitches.only)."""
    if near is on:                                                            # a scene all over the page: the outline is all there is
        return closed(on)
    b = a.astype(F)
    rim = np.concatenate([b[:4].reshape(-1, 3), b[-4:].reshape(-1, 3), b[:, :4].reshape(-1, 3), b[:, -4:].reshape(-1, 3)])
    page = np.median(rim, 0)
    far = np.abs(b - page).max(2)
    part = np.minimum(np.clip(near * 1.6, 0, 1), np.clip((far - 34) / 44, 0, 1))
    dark = np.clip(((page - b).max(2) - 10) / 14, 0, 1)                       # a glow is lighter than its page: what is darker are outlines
    M = closed(np.minimum(on, np.maximum(part, dark)))
    h = a.shape[0]
    k = np.clip((_blur(M, h / 110) - 0.055) / 0.05, 0, 1)                     # sparks and dust are no letters
    return M * k


def closed(M):
    """A mask without its small holes: glints and dots in the letters belong to them."""
    r = max(1.5, min(M.shape) / 190)
    wide = np.clip((_blur(M, r) - 0.22) * 9, 0, 1)                            # wider, and then as narrow as before
    return np.maximum(M, np.clip((_blur(wide, r) - 0.80) * 9, 0, 1))


def _lum(a):
    return (a.astype(F) @ np.array([0.30, 0.59, 0.11], F)) / 255


def sheets(a, M, kind, seed, phase, much):
    """What to lay on a picture a (h x w x 3) where M is (None: on the whole of it): [(field of colour, how much of each place, which foil)], all of them h x w."""
    h, w = a.shape[:2]
    lum = _lum(a)
    if kind in PAGES:
        return [(crumpled(h, w, seed, 0.5 * phase, much), np.ones((h, w), F) if M is None else M, kind)]
    if M is None:
        lo, hi = float(np.quantile(lum, 0.03)), float(np.quantile(lum, 0.97))
        page = lum[:: max(1, h // 60), [0, -1]].mean()                        # (the sides of the page are page)
        dark = page < 0.5
        on = np.clip(((lum - lo) / max(0.05, hi - lo) - 0.5) * 6 + 0.5, 0, 1)
        on = on if dark else 1 - on
        if on.mean() < 0.004 or hi - lo < 0.12:
            return [(crumpled(h, w, seed, phase, much), np.ones((h, w), F), kind)]
        return [(crumpled(h, w, seed, 0.5 * phase, much), np.ones((h, w), F), "oil" if dark else "holo"), (blown(on, phase, lum, much, seed % 7), on, "holo" if dark else "oil")]
    inside = M > 0.6
    if not inside.any():
        return []
    v = lum[inside]
    if v.std() > 0.20 and M.mean() < 0.97:                                    # it has a light and a dark part: both stay told apart
        mid = 0.5 * (float(np.quantile(v, 0.10)) + float(np.quantile(v, 0.90)))
        top = np.clip((_blur(lum, 0.8) - mid) * 9 + 0.5, 0, 1)
        up = top * np.clip(M * 1.02, 0, 1)
        if 0.04 < (up > 0.5).sum() / inside.sum() < 0.96:
            return [(blown(M, phase + 1.5, lum, much, seed % 7), M, "oil" if kind == "holo" else "dim"), (blown(up, phase, lum, much, seed % 7), up, kind)]
    return [(blown(M, phase, lum if v.std() > 0.04 else None, much, seed % 7), M, kind)]


def _colours(t, kind):
    C = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in table(kind)], F)
    v = np.clip(t, 0, 0.999) * (len(C) - 1)
    i = v.astype(int)
    return C[i] + (C[np.minimum(i + 1, len(C) - 1)] - C[i]) * (v - i)[..., None]


def lay(a, on, seed, t, secs, much, grain, kind="holo", whole=False):
    """For glitches.py: the picture with foil on that part of it, its colours on their way in a video."""
    from PIL import Image
    h, w = a.shape[:2]
    k = min(1.0, 760 / min(h, w))
    q = (max(8, round(w * k)), max(8, round(h * k)))
    fit = lambda A: np.asarray(Image.fromarray(A).resize(q, Image.BOX)) if k < 1 else A
    M = None if on is None else np.clip(fit(on.astype(F)), 0, 1)
    turns = 0.0 if t is None else math.tau * t * max(1, round((secs or 10.0) / 5))
    out = a.astype(F)
    FILM[:] = [1] if t is not None else []
    for T, cover, foil in sheets(fit(a), M, kind, abs(int(seed or 0)) % 9973, turns, much):
        if k < 1:
            T, cover = (np.asarray(Image.fromarray(z.astype(F)).resize((w, h), Image.BILINEAR)) for z in (T, cover))
        if on is not None and foil == kind:
            cover = np.minimum(cover, np.clip(on, 0, 1)) if cover.max() > 0 else cover
        out = _colours(T, foil) if whole else out + (_colours(T, foil) - out) * np.clip(cover, 0, 1)[..., None]      # (whole: who asks lays it on)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8), on


def shapes(doc, where, img, G, kind, seed, full, much=1.0, cover=None):
    """The same as shapes on the page: one for each step of colour. G: that part, as clipper polygons (the whole page if full)."""
    from PIL import Image
    from .core import Shape
    from .flames import area
    from .geoart import AND
    from .metalfin import move
    from .overprint import _clip, _to_path
    W, H = doc.width, doc.height
    n = 230 if full or cover is None else 430
    s = min(W, H) / n
    q = (round(W / s), round(H / s))
    a = np.asarray(Image.fromarray(img).resize(q, Image.BOX))
    M = None if full or cover is None else np.asarray(Image.fromarray(cover.astype(F)).resize(q, Image.BOX))
    for T, part, foil in sheets(a, M, kind, abs(int(seed or 0)) % 9973, 0.0, much):
        cols = table(foil, 44)
        P = G
        if M is None and part.min() < 0.5 or M is not None and np.abs(part - M).max() > 0.5:      # only the light part of it
            P = _clip(move(area(np.pad(part, 1, mode="edge"), 0.5, s), -0.5 * s, -0.5 * s), G, AND)
        if not P:
            continue
        doc.add(where, Shape(_to_path(P), fill=cols[0], evenodd=True))
        T = np.pad(np.where(part > 0.02, T, _near(T, part)), 1, mode="edge")
        for i in range(1, len(cols)):
            R = _rings(T, i / len(cols), s)
            R = _clip(move(R, -0.5 * s, -0.5 * s), P, AND) if R else None
            if R:
                doc.add(where, Shape(_to_path(R), fill=cols[i], evenodd=True))


def _rings(T, q, s):
    """Round everything above q; specks are left out, and corners that nobody sees."""
    import pyclipper as pc
    from .flames import area
    from .overprint import SC
    R = area(T, q, s, 1)
    R = [r for r in pc.CleanPolygons(R, 0.22 * s * SC) if len(r) > 2 and abs(pc.Area(r)) > (1.1 * s * SC) ** 2] if R else R
    return R


def _near(T, part):
    """Beyond the edge of a part its colours go on, so that nothing of the edge stays bare."""
    a = (part > 0.5).astype(F)
    return _blur(T * a, 2.5) / np.maximum(1e-3, _blur(a, 2.5)) * (_blur(a, 2.5) > 1e-3)


def face(kind):
    """A filling for bling letters."""
    def paint(doc, layer, rng, U, letters, L, h, box):
        from .bling import _sheet
        from .holo import _blown
        x0, y0, x1, y1 = box
        pad = 0.06 * h
        b = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
        side = int(min(760, max(220, 130 * max(x1 - x0, y1 - y0) / h)))
        M, s, _b = _blown(U, b, side)
        T = blown(M, rng.uniform(0, math.tau), None, 1.0, rng.randrange(7))
        T = np.where(M > 0.02, T, _near(T, M))
        _sheet(doc, layer, T, s, b[0] + 0.5 * s, b[1] + 0.5 * s, RAMP[kind], U, 15)
        return [(b[0] + float(i) * s, b[1] + float(j) * s, 0.02 * h) for j, i in zip(*np.nonzero((T > 0.95) & (M > 0.9)))][::5][:300]
    return paint


FACES = {"holo": "Holographic foil", "oil": "Oil slick (dark holographic)"}
PAINTS = {k: face(k) for k in FACES}


def told(stone, metal):
    return {"holo": f"Holographic Foil and {metal}", "oil": f"Oil Slick Chrome and {metal}"}
