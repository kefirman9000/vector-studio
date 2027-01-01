"""The reference head (vsg/sculpt.py) told by its depth and its light alone, for the Underground: dots that glow and are blown away by the wind, a map with height lines
on which the nose is the summit, and op art stripes that run straight over the page and bend where the face comes forward. In videos it turns."""
import math
import random

import numpy as np

from . import anim
from . import retro3d  # noqa: F401  (must come first: the modules below are taken in by it)
from . import sculpt as S
from .core import Doc, Shape, circle, luminance, mix
from .headart import SEEN, _alone, _head
from .headodd import _moved, _view
from .headwild import TURN, _tall, _worn
from .ugkit import Ras, ramp, specks

F32 = np.float32
FLOW = {"wind": "Dots blown away by the wind", "map": "Map with height lines", "stripes": "Stripes that bend over the face"}
CALLED = {"wind": "Head Blown Away In Dots", "map": "Topographic Map Head", "stripes": "Op Art Striped Head"}
WORDS = {"wind": ["dots", "particles", "wind", "dissolving", "dispersion", "halftone", "glowing"], "map": ["topographic", "map", "contour lines", "height map", "terrain", "island", "cartography"],
         "stripes": ["op art", "stripes", "optical illusion", "lines", "hypnotic", "distorted"]}
# page, then from dark or low to light or high
FLOWS = {"Ember": ("#0B0A1F", "#3A2BD9", "#8A3FFF", "#FF4FA3", "#FF9A5A", "#FFF1C9"), "Atlas": ("#0E3B52", "#1F7A6B", "#7DB65B", "#E8C55F", "#C2543A", "#F6EFE4"), "Signal": ("#F5F0E6", "#16161C", "#7A1420", "#E5322B", "#FF6A4D", "#FFC9A8"),
         "Deep Sea": ("#04141F", "#0B4F6C", "#1292A8", "#3FD8C0", "#B6F5D8", "#FFFFFF"), "Acid": ("#101208", "#37520F", "#6FA81C", "#C9FF3B", "#E9FFA0", "#FFFFFF"), "Candy": ("#FFE3EC", "#5A1E7A", "#B0309A", "#FF4F8B", "#FF9A76", "#FFE27A"),
         "Sunrise": ("#FFD23F", "#1B1446", "#6A1F7A", "#D9345A", "#FF7A3C", "#FFF0B8"), "Frost": ("#E6F0F5", "#14284F", "#2C5C9E", "#4FA3D9", "#A3DDF0", "#FFFFFF"), "Copper": ("#17100D", "#5A2413", "#A84A20", "#E98A3C", "#FFC98A", "#FFF4E2")}


def _carried(R, V, F, r):
    """F softened on the head only, and carried on a little past its edge."""
    on = V["on"].astype(float)
    return R.blur(np.where(V["on"], F, 0), r) / np.maximum(R.blur(on, r), 0.02)


def _wind(d, R, V, cols, seed, wild, wide, blow):
    """Every dot is as large and as light as the head is there; the back of it is carried off."""
    W, H, m = R.W, R.H, R.m
    C = ramp(cols[1:] if luminance(cols[0]) < 0.35 else cols[-2:0:-1], 14)            # on a light page the shadows are what is drawn
    light = luminance(cols[0]) >= 0.35
    p = 0.0185 * max(0.75, wide ** 0.5)
    nx, ny = int(2 * R.ax / p) + 3, int(2 * R.ay / (p * 0.866)) + 3
    g = np.random.default_rng(seed)
    U = g.random((4, ny, nx))
    J, I = np.mgrid[0:ny, 0:nx]
    x, y = (I - nx / 2 + 0.5 * (J % 2)) * p, (J - ny / 2) * p * 0.866
    z = random.Random(seed)
    far, lumps = _moved(R, R.noise(z, 0.42), x, y), _moved(R, R.noise(z, 0.16), x, y)
    v = np.clip(_moved(R, _carried(R, V, V["v"], 0.004), x, y), 0, 1)
    v = np.clip(v + 0.9 * (_moved(R, V["lens"], x, y, False) > 0), 0, 1)
    on = _moved(R, V["on"], x, y, False) & (np.abs(x) < R.ax) & (np.abs(y) < R.ay)
    js, is_ = np.nonzero(V["on"])
    mid = float(R.X[0, 0] + np.median(is_) * R.u) if len(is_) else 0.0
    k = np.clip((blow * (x - mid) - 0.08 + 0.10 * far - 0.12 * y) / 0.42, 0, None) * min(1.6, 0.25 + 0.75 * wild)      # how far the wind has got
    t = 1 - v if light else v
    r = p * (0.10 + 0.40 * t ** 0.8) * np.where(k > 0, np.maximum(0.30, 1 - 0.40 * k * U[0]), 1)
    on &= (U[1] > 0.28 * np.minimum(1.6, k)) | (k == 0)
    q = k * k * (0.30 + 0.9 * U[2] ** 2)
    X, Y = x + blow * 0.55 * q, y - 0.20 * q + 0.13 * np.minimum(1.5, k) * lumps * (0.3 + q)
    on &= (np.abs(X) < R.ax + p) & (np.abs(Y) < R.ay + p)
    c = np.clip((0.08 + 0.86 * t) * 14, 0, 13).astype(int)
    for n in range(14):
        for a, b in zip(*np.nonzero(on & (c == n))):
            d.add("Dots", Shape(circle(W / 2 + X[a, b] * m, H / 2 + Y[a, b] * m, r[a, b] * m), fill=C[n]))


def _map(d, R, V, cols, seed, wild, wide):
    """Height lines and coloured heights; round it shallow water."""
    page = cols[0]
    e = R.blur(R.cells(V["on"]), 1.1 * R.u)
    shore = mix(page, cols[2] if luminance(page) < 0.35 else "#FFFFFF", 0.55)
    off = -e + 0.05 * R.noise(random.Random(seed), 0.5)
    for i in range(9, 0, -1):
        R.put(d, "Water", 0.040 * i ** 1.25 - off, mix(shore, page, (i / 9.5) ** 0.7))
    z = _carried(R, V, V["z"], 0.008)
    low, high = (float(q) for q in np.percentile(z[V["on"]], (4, 99.95)))
    gy, gx = np.gradient(z, R.u)
    slope = np.sqrt(gx * gx + gy * gy) + 0.12
    n = int(np.clip(round(30 * (0.4 + 0.6 * wild)), 10, 52))
    C = ramp(cols[1:], n + 1)
    dark = mix(cols[1], "#0A0A14", 0.55)
    R.put(d, "Land", e, dark)
    land = e - 0.005
    R.put(d, "Land", land, C[0])
    for i in range(1, n + 1):
        t = i / n
        F = (z - (low + (high - low) * (1 - (1 - t) ** 1.35))) / slope                # closer together near the top, where the face is
        R.put(d, "Land", np.minimum(F, land), mix(C[i], dark, 0.70))
        R.put(d, "Land", np.minimum(F - (0.0042 if i % 5 == 0 else 0.0019) * wide, land), C[i])


def _stripes(d, R, Q, V, cols, wild, wide):
    """Stripes of the page that the depth of the face pushes up, thicker in the shade."""
    page = cols[0]
    dark = luminance(page) < 0.35
    ink = cols[-2] if dark else cols[1]
    hot, on_hot = cols[3], page if dark else cols[1]
    e = _moved(R, R.blur(R.cells(V["on"]), 1.1 * R.u), Q.X, Q.Y)
    z, v = (_moved(R, _carried(R, V, V[k], r), Q.X, Q.Y) for k, r in (("z", 0.006), ("v", 0.010)))
    w = np.round(_moved(R, V["w"].astype(float), Q.X, Q.Y, False))
    n = 24 / max(0.6, wide)
    wave = lambda F: np.abs((F % 1.0) - 0.5) * 2
    Q.put(d, "Stripes", np.minimum((0.5 - wave(Q.Y * n * 0.5)) / n, -e), ink)
    Q.put(d, "Head", e, hot)
    F = (np.clip(0.90 - 0.85 * v, 0.14, 0.80) - wave(Q.Y * n * 0.92 + z * n * 0.62 * wild)) / n
    Q.put(d, "Head", np.minimum(F, e), on_hot)
    for k, c in ((1, cols[2]), (3, cols[2]), (2, cols[-1])):                          # hair, beard and glasses in an ink of their own
        part = Q.blur(Q.cells(w == k), Q.u) if (w == k).any() else None
        if part is not None:
            Q.put(d, "Head", np.minimum(part, e), c)
            Q.put(d, "Head", np.minimum(np.minimum(F, part), e), on_hot if c != on_hot else hot)


def head_flow(rng, W, H, pal=None):
    from .underground import _dial, _look, _moment, _one, _pick, _pose, _say
    kind, view = _one(rng, "ug_flow", FLOW), _one(rng, "ug_view", SEEN)
    if _pick("ug_view", "auto") == "auto":                                            # from where it is seen best
        view = {"map": "front", "stripes": "front"}.get(kind, view if view != "front" else "quarter")
    shape, grown, glasses, brows = _worn(rng, "plain" if kind == "wind" else "gold")
    alone = _alone(rng, 0.10)
    pose, up = _pose()
    left = rng.choice((-1, 1))
    name, cols = _look(rng, "ug_c_flow", FLOWS)
    seed, grit = rng.randrange(1 << 30), _dial("ug_grit")
    wild, wide = _dial("lt_wild", 0.0, 2.2), _dial("lt_weight", 0.5, 1.6)
    live = anim.t() is not None
    d = Doc(W, H, cols[0])
    R = Ras(W, H, 420 if live else 900 if kind == "map" else 640)
    solids, names = _head(shape, grown, glasses, brows, alone=alone)
    tags = np.array(names)
    size, at = _tall(kind, R.ay, 0.94, (0.10 * left if kind == "wind" else 0.0, -up), 0.36, alone)
    V = _view(R, lambda p: solids(p).min(0), lambda p: tags[np.argmin(solids(p), 0)], pose @ S.rx(0.03) @ S.ry(TURN[view] * left), size, at, left,
              ("flow", shape, grown, glasses, brows, alone) if live else None)
    if V["on"].any():
        if kind == "wind":
            _wind(d, R, V, cols, seed, wild, wide, -left)
        elif kind == "map":
            _map(d, R, V, cols, seed, wild, wide)
        else:
            _stripes(d, R, Ras(W, H, 700 if live else 1200), V, cols, wild, wide)
    if live:
        _moment(d)
    elif grit > 1.05:                                                                 # clean, unless the worn print is asked for
        specks(d, R, rng, grit, 0.18)
    called = CALLED[kind]
    return d, _say("head_flow", called, f"{called} In {name} Colors, Abstract 3D Portrait{' With Glasses' if glasses == 'clear' else ' With Sunglasses' if glasses else ''}, Surreal Modern Art Poster Graphic, Underground Street Art Print", [called, "Abstract Portrait", "Surreal Face Art"],
                   "A modelled head, drawn from its depth and its light.", WORDS[kind] + ["abstract", "portrait", "surreal", "head", "face", "3d", "man", "poster", "street art"], list(cols[1:]), cols[0])
