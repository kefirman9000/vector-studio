"""A flight into a fractal without end (own design): a cube with holes, made of smaller cubes with the same holes, and so on. We look at its front corner,
and come closer and closer: the small cube at the corner grows until it is the large one. Dithered with square grain, or in smooth colours."""
import math
from functools import lru_cache

import numpy as np

from . import anim, params, picks, press
from .core import Doc, Shape, mix, polygon
from .geoart import _page
from .geoart50 import SHADE, Kit, _area, _grow, _union, paint
from .geoart61 import _out
from .overprint import SC
from .retro3d import BAYER, seal

C30 = math.cos(math.pi / 6)
SHAPES = {"auto": "Random", "sponge": "Hollow cube", "windows": "Cube of windows", "lace": "Lace cube", "random": "A new shape every time"}
LOOKS = {"auto": "Random", "dither": "Dithered", "smooth": "Smooth colors", "bands": "Flat colors"}
SPEEDS = {"auto": "Normal", "slow": "Slow", "fast": "Fast"}
NAMES = {"sponge": "Hollow Cube", "windows": "Cube Of Windows", "lace": "Lace Cube", "random": "Carved Cube"}


def _gone(rng, shape):
    """(b, cells that are missing): the cube is b x b x b smaller ones."""
    if shape == "sponge":
        return 3, frozenset((x, y, z) for x in range(3) for y in range(3) for z in range(3) if (x == 1) + (y == 1) + (z == 1) >= 2)
    if shape == "windows":                                                    # four by four, a cross of beams between the holes
        return 4, frozenset((x, y, z) for x in range(4) for y in range(4) for z in range(4) if sum(q in (1, 2) for q in (x, y, z)) >= 2)
    if shape == "lace":                                                       # holes on the slant
        return 4, frozenset((x, y, z) for x in range(4) for y in range(4) for z in range(4) if sorted((x, y, z))[1:] in ([1, 3], [2, 2], [0, 3], [1, 1], [0, 0]) and (x, y, z) != (3, 3, 3))
    b = rng.choice([3, 3, 4, 4])                                              # the same seen from all three sides
    kin = {}
    for x in range(b):
        for y in range(b):
            for z in range(b):
                kin.setdefault(min((x, y, z), (y, z, x), (z, x, y)), set()).update(((x, y, z), (y, z, x), (z, x, y)))
    edge = lambda k: sum(q == b - 1 for q in k)
    face, deep = [k for k in kin if edge(k) == 1], [k for k in kin if edge(k) == 0]      # the edges stay whole: with nicks in them it would be a heap of crumbs
    out = set()
    for k in rng.sample(face, rng.choice([1, 2, 2, 3] if b == 3 else [2, 3, 4, 5])) + [k for k in deep if rng.random() < 0.7]:
        out |= kin[k]
    return b, frozenset(out)


@lru_cache(maxsize=12)
def _seen(b, gone, levels):
    """What is seen at every little triangle of the three outer faces: (way it faces, how deep it lies in cells; -1: nothing there)."""
    one = np.ones((b, b, b), bool)
    for q in gone:
        one[q] = False
    full = one
    for _ in range(levels - 1):
        full = np.kron(full, one)
    n = b ** levels
    way, deep = np.full((3, n, n, 2), 3, np.int8), np.full((3, n, n, 2), -1, np.int16)
    I, J = np.mgrid[0:n, 0:n]
    for ax in range(3):
        o1, o2 = [i for i in range(3) if i != ax]
        for half in (0, 1):
            first, second = (o1, o2) if half == 0 else (o2, o1)
            p = np.zeros((3, n * n), np.int32)
            p[ax], p[o1], p[o2] = n - 1, I.ravel(), J.ravel()
            left, side = np.arange(n * n), ax
            W, D = way[ax, :, :, half].ravel(), deep[ax, :, :, half].ravel()
            for k in range(3 * n):
                hit = full[p[0], p[1], p[2]]
                W[left[hit]], D[left[hit]] = side, n - 1 - p[side][hit]
                left, p = left[~hit], p[:, ~hit]
                side = (second, first, ax)[k % 3]
                p[side] -= 1
                ok = p[side] >= 0
                left, p = left[ok], p[:, ok]
                if not len(left):
                    break
            way[ax, :, :, half], deep[ax, :, :, half] = W.reshape(n, n), D.reshape(n, n)
    return way, deep


def _look_up(maps, n, X, Y):
    """What lies at places of the page, in cells from the corner."""
    way, deep = maps
    u = X / C30
    a, b = Y + u / 2, Y - u / 2                                               # on the top
    top = (a <= 0) & (b <= 0)
    right = ~top & (u >= 0)
    ax = np.where(top, 2, np.where(right, 0, 1))
    side = -np.abs(u)                                                         # right: the face x = n (y, z); left: y = n (x, z)
    p, q = np.where(top, a, side) + n, np.where(top, b, side / 2 - Y) + n
    i, j = np.floor(p).astype(np.int32), np.floor(q).astype(np.int32)
    half = ((p - i) < (q - j)).astype(np.int8)
    ok = (i >= 0) & (j >= 0) & (i < n) & (j < n)
    i, j = np.clip(i, 0, n - 1), np.clip(j, 0, n - 1)
    return np.where(ok, way[ax, i, j, half], 3), np.where(ok, deep[ax, i, j, half], 0)


def _make(rng, W, H):
    v, ch = rng.uniform, rng.choice
    P = params.get()
    shape = ch(["sponge", "sponge", "windows", "lace", "random", "random", "random"])
    shape = P.dive_shape if P.dive_shape in NAMES else shape
    look = ch(["dither", "dither", "dither", "smooth", "bands"])
    look = P.dive_look if P.dive_look in ("dither", "smooth", "bands") else look
    params.note(dive_shape=shape, dive_look=look)
    b, gone = _gone(rng, shape)
    ramp = ch(SHADE)[1]
    if P.color_seed:
        import random
        ramp = random.Random(P.color_seed).choice(SHADE)[1]
    own = picks.get("back")
    if own:
        C = picks.spread(own, 3)
        ramp = [mix(C[0], "#FFFFFF", 0.80), *C, mix(C[-1], "#05030F", 0.80)]
    if picks.one("page"):                                                     # deep inside
        ramp = ramp[:-1] + [picks.one("page")]
    side = [v(0.36, 0.44), v(0.60, 0.70)]
    if rng.random() < 0.5:
        side.reverse()
    return dict(W=W, H=H, shape=shape, look=look, b=b, gone=gone, ramp=ramp, base=[side[0], side[1], v(0.02, 0.10)], cell=min(W, H) / ch([120, 150, 180]), x=W / 2, y=H * v(0.46, 0.54), near=v(0, 1))


def _tone(d, ax, far, x, y):
    """How dark (0 .. 1): by the way it faces, how far in it lies, and where on the page it is."""
    m = min(d["W"], d["H"])
    base = np.array(d["base"] + [1.0])[ax]
    t = np.clip(base + 0.30 * (1 - np.exp(-far / (0.16 * m))) + 0.26 * (y - d["y"]) / d["H"] + 0.10 * (x - d["x"]) / d["W"], 0, 0.999)
    q = np.where(np.asarray(ax) == 3, 1.0, np.clip((far / _side(d, 0) - 0.30) / 0.35, 0, 1))      # far inside it is dark
    return t + (0.985 - t) * q * q * (3 - 2 * q)


def _side(d, z):
    """How long the side of the whole cube is: always more than the page."""
    return 1.24 * math.hypot(max(d["x"], d["W"] - d["x"]), max(d["y"], d["H"] - d["y"])) * d["b"] ** z


def _paint(d, w, h, z, where=False):
    """The picture at the zoom z (0 .. 1: until the next cube has grown as large as this one)."""
    W, b = d["W"], d["b"]
    lv = {3: 5, 4: 4}[b]
    n = b ** lv
    up = 2 if min(w, h) <= 1100 else 1.5
    ww, hh = round(w * up), round(h * up)
    k = W / ww
    s = _side(d, z)
    cell = s / n
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    x, y = (xx + 0.5) * k, (yy + 0.5) * k
    X, Y = (x - d["x"]) / cell, (y - d["y"]) / cell
    fine = _look_up(_seen(b, d["gone"], lv), n, X, Y)
    big = _look_up(_seen(b, d["gone"], lv - 1), n // b, X / b, Y / b)
    grow = min(1.0, max(0.0, z * 1.25))                                       # the smallest holes come little by little
    grow = grow * grow * (3 - 2 * grow)
    if where:                                                                 # only where the outer faces are
        a = (np.where(grow > 0.5, fine[1], big[1]) == 0) & (np.where(grow > 0.5, fine[0], big[0]) < 3)
        from PIL import Image
        return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32) / 255
    rgb = lambda C: np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in C], np.float32)
    R = rgb(d["ramp"])
    tf, tb = _tone(d, fine[0], fine[1] * cell, x, y), _tone(d, big[0], big[1] * cell * b, x, y)
    if d["look"] == "dither":
        c = d["cell"] / k
        i, j = (yy / c).astype(int), (xx / c).astype(int)
        th = np.asarray(BAYER, np.float32)[i % 8, j % 8] * 0.96 + 0.02
        t2 = np.asarray(BAYER, np.float32)[(i + 3) % 8, (j + 5) % 8] * 0.96 + 0.02
        f = grow > t2
        t = np.where(f, tf, tb) * (len(R) - 1)
        K = np.minimum((t + th).astype(int), len(R) - 1)
        out = R[K]
    else:
        def col(way, t):
            q = t * (len(R) - 1)
            if d["look"] == "bands":
                q = np.array(d["base"] + [1.0])[way] * (len(R) - 1) + np.round((t - np.array(d["base"] + [1.0])[way]) * 14) / 14 * (len(R) - 1)
            q = np.clip(q, 0, len(R) - 1.001)
            i = q.astype(int)
            c = R[i] + (R[i + 1] - R[i]) * (q - i)[..., None]
            return c
        a = col(big[0], tb)
        out = a + (col(fine[0], tf) - a) * grow
        out = out + np.random.default_rng(5).random((hh, ww, 1), dtype=np.float32) - 0.5
    from PIL import Image
    im = Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))
    return im.resize((w, h), Image.BOX if up == 2 else Image.LANCZOS)


def _faces(d, z):
    """The same as shapes: {(way, how deep): triangles}."""
    W, H, b = d["W"], d["H"], d["b"]
    lv = {3: 4, 4: 3}[b]
    n = b ** lv
    s = _side(d, z)
    c = s / n
    way, deep = _seen(b, d["gone"], lv)
    I, J = np.mgrid[0:n, 0:n] - n
    out = {}
    for ax in range(3):
        to = {2: lambda p, q: ((p - q) * C30, (p + q) / 2), 0: lambda p, q: (-p * C30, p / 2 - q), 1: lambda p, q: (p * C30, p / 2 - q)}[ax]
        for half in (0, 1):
            A = [to(I, J), to(I + (half == 0), J + (half == 1)), to(I + 1, J + 1)]
            T = np.stack([np.stack([d["x"] + a * c, d["y"] + b_ * c], -1) for a, b_ in A], 2)
            on = (T[..., 0].max(2) > 0) & (T[..., 0].min(2) < W) & (T[..., 1].max(2) > 0) & (T[..., 1].min(2) < H) & (way[ax, :, :, half] < 3)
            for w_, e, t in zip(way[ax, :, :, half][on].tolist(), deep[ax, :, :, half][on].tolist(), T[on].tolist()):
                out.setdefault((w_, e), []).append([(int(x * SC), int(y * SC)) for x, y in t])
    return c, out


def fractal_dive(rng, W, H, pal=None):
    d = _make(rng, W, H)
    m, t = min(W, H), anim.t()
    doc = Doc(W, H, mix(d["ramp"][-1], d["ramp"][-2], 0.06))
    doc.layer("Art")
    rounds = 0 if t is None else max(1, anim.per_loop({"slow": 5.0, "fast": 2.0}.get(params.get().dive_speed, 3.2) * (1.26 if d["b"] == 4 else 1)))
    if t is not None or anim.QUICK.get():
        z = m * 1e-4 * (1 + (t or 0.0))
        doc.add("Art", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=d["ramp"][0]))
        at = ((t or 0.0) * rounds + d["near"]) % 1.0

        def look(w, h):
            k = min(1.0, 1440 / min(w, h))
            im = _paint(d, round(w * k), round(h * k), at)
            from PIL import Image
            return im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)
        doc.paint = look
    else:
        page = _page(W, H)
        k = Kit(doc, "Art", "#000000")
        k.frame(0, 0, 1, page)
        c, F = _faces(d, d["near"])
        for (ax, deep), P in sorted(F.items()):
            U = _grow(_union([q if _area(q) > 0 else q[::-1] for q in P]), 0.3)
            far = deep * c
            g = lambda x, y, ax=ax, far=far: float(_tone(d, ax, far, x, y))
            if d["look"] == "dither":
                paint(k, page, U, d["ramp"], g, d["cell"])
            else:
                X = [q[0] / SC for r in U for q in r]
                Y = [q[1] / SC for r in U for q in r]
                q = g(sum(X) / len(X), sum(Y) / len(Y)) * (len(d["ramp"]) - 1)
                i = min(len(d["ramp"]) - 2, int(q))
                k.put(U, mix(d["ramp"][i], d["ramp"][i + 1], q - i))
        seal(doc, W, H)
        at = d["near"]
    if press.wanted():

        def faces(w, h):
            k = min(1.0, 1080 / min(w, h))
            return _paint(d, round(w * k), round(h * k), at, True)
        doc.parts = {"logo": faces}
    nm = NAMES[d["shape"]]
    how = {"dither": "Dithered Retro Bitmap Shading", "smooth": "Smooth Gradient Colors", "bands": "Flat Graphic Colors"}[d["look"]]
    title = f"Endless Zoom Into A {nm} Fractal, Cubes Within Cubes In Isometric View, {how}, Hypnotic Recursive 3D Geometry Background"
    inf = _out("fractal_dive", f"Endless {nm} Fractal", title, ["Infinite Cube Zoom", "Recursive Isometric Fractal", "Hypnotic Cube Tunnel"], "A cube made of cubes, and we fall into it for ever.",
               ["fractal", "zoom", "infinite", "cube", "isometric", "recursive", "3d", "geometric", "hypnotic", "mathematics", "optical illusion", "abstract", "dither" if d["look"] == "dither" else "gradient", "retro"], d["ramp"][:4], d["ramp"][-1])
    inf["own_page"] = True
    return doc, inf


STYLES = {"fractal_dive": "Endless zoom into a fractal cube"}
GENERATORS = {"fractal_dive": fractal_dive}
