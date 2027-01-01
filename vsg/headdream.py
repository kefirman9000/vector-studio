"""More abstract portraits from the reference head (vsg/sculpt.py), for the Underground: a cage, too many eyes, a planet with rings, stacked discs, a puzzle, a flower for a face, two heads that
grow into one, a hydra, stretched long; and as a glitch, three inks over each other, an op art checkerboard, stained glass, a paper collage, with a landscape inside, a head in a head in a head."""
import math
import random

import numpy as np

from . import anim
from . import retro3d  # noqa: F401  (must come first: the modules below are taken in by it)
from . import sculpt as S
from .core import Doc, luminance, mix
from .headart import SEEN, _alone, _head
from .headodd import _main, _moved, _paint, _sets, _view
from .headwild import HUES, TURN, _behind, _tall, _worn
from .ugkit import Ras, ramp, specks

F32 = np.float32
DREAM = {"cage": "Cage with a head inside", "eyes": "Too many eyes", "planet": "Planet with rings", "discs": "Stacked discs", "puzzle": "Puzzle", "flower": "A flower for a face", "merge": "Two heads grow into one", "hydra": "Many heads on one body", "fingers": "Heads on his fingertips",
         "long": "Stretched long", "glitch": "Glitch", "inks": "Three inks, three sides", "checker": "Op art checkerboard", "glass": "Stained glass", "collage": "Paper collage", "land": "Landscape inside", "endless": "A head in a head in a head"}
CALLED = {"cage": "Caged Head", "eyes": "Head With Too Many Eyes", "planet": "Planet Head With Rings", "discs": "Head Of Stacked Discs", "puzzle": "Puzzle Head", "flower": "Flower Faced Head", "merge": "Two Heads Merging Into One", "hydra": "Many Headed Portrait", "fingers": "Hand With Heads On Its Fingertips",
          "long": "Stretched Long Head", "glitch": "Glitch Portrait", "inks": "Overprint Portrait", "checker": "Op Art Checkerboard Head", "glass": "Stained Glass Portrait", "collage": "Paper Collage Portrait", "land": "Landscape Inside A Head", "endless": "Endless Head In A Head"}
WORDS = {"cage": ["cage", "trapped", "inner self", "wire"], "eyes": ["eyes", "many eyes", "third eye", "vision"], "planet": ["planet", "rings", "saturn", "space"], "discs": ["discs", "stacked", "layers"], "puzzle": ["puzzle", "jigsaw", "pieces", "mind"],
         "flower": ["flower", "bloom", "petals", "faceless"], "merge": ["merging", "kiss", "couple", "connection"], "fingers": ["hand", "fingers", "fingertips", "finger puppets", "many heads", "five"], "hydra": ["hydra", "many heads", "multiple personality"], "long": ["stretched", "elongated", "distorted"], "glitch": ["glitch", "distorted", "digital", "error"],
         "inks": ["overprint", "transparent", "screen print", "riso"], "checker": ["op art", "checkerboard", "optical illusion", "checkered"], "glass": ["stained glass", "mosaic", "window"], "collage": ["collage", "cut out", "paper", "dada"],
         "land": ["double exposure", "landscape", "mountains", "sunset", "mind"], "endless": ["infinite", "droste", "nested", "recursion"]}
FLOATS = ("planet", "glitch", "endless", "checker", "land", "puzzle")            # better without a neck
CLEAN = ("cage", "eyes", "planet", "discs", "puzzle", "flower", "merge", "hydra", "fingers", "long", "endless", "land", "inks")


# ---------------------------------------------------------------- solids: (distance, what it is made of; as in vsg/headwild.py)
def _solid(kind, worn, alone, seed, wild):
    solids, names = _head(*worn, alone=alone or kind in ("merge", "hydra", "fingers"))
    g = np.random.default_rng(seed)
    f = lambda p: solids(p).min(0)
    plain = lambda p: names[solids(p).argmin(0)]
    dress = lambda k, c: np.where(k == 0, c, k)                                # another colour for the skin, the rest as it is
    shift = lambda p, x, y, z: p - S.V(x, y, z).astype(F32)
    if kind == "cage":
        n = 22

        def bars(p):
            z = p[:, 2] + 0.06
            r = np.sqrt(p[:, 0] ** 2 + z * z)
            a = np.arctan2(p[:, 0], z) / math.tau * n
            up = np.abs(a - np.round(a)) / n * math.tau * r
            h = (p[:, 1] - 0.05) / 0.165
            b = np.minimum(up, np.abs(h - np.round(h)) * 0.165) - 0.021
            return np.minimum(b, p[:, 1] + 0.70)                          # the neck stays whole
        inner = lambda p: solids(shift(p, 0, 0.02, -0.02) / F32(0.60)) * 0.60
        cut = lambda p: np.maximum(inner(p).min(0), -0.52 - p[:, 1])

        def cage(p):
            d = f(p)
            return S.smax(np.maximum(d, -d - 0.045), bars(p), 0.016) * 0.8
        return (lambda p: np.minimum(cage(p), cut(p))), (lambda p: np.where(cut(p) < cage(p), 5, dress(plain(p), 0)))
    if kind == "eyes":
        lo, hi, n = -0.050, 0.150, 3
        step = hi - lo

        def parts(p):
            out = []
            for k in range(n):
                q = shift(p, 0, k * step, 0)
                band = np.maximum(np.where(k > 0, lo, -9.0) - q[:, 1], q[:, 1] - np.where(k < n - 1, hi, 9.0))
                out.append(S.smax(f(q), band, 0.012))
            return np.stack(out)

        def dist(p):
            d = parts(p)
            e = d[0]
            for q in d[1:]:
                e = S.smin(e, q, 0.040)
            return e * 0.85
        return dist, (lambda p: (lambda k: plain(np.stack([p[:, 0], p[:, 1] - k * F32(step), p[:, 2]], 1).astype(F32)))(parts(p).argmin(0)))
    if kind == "planet":
        T = (S.rx(0.30) @ S.rz(0.24)).astype(F32)
        moons = [((-1.02, 0.60, 0.25), 0.10, 4), ((0.98, -0.52, 0.40), 0.07, 5)]

        def ring(p):
            q = shift(p, 0, 0.02, 0) @ T
            r = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2)
            return np.maximum(np.abs(q[:, 1]) - 0.013, np.abs(r - 1.02) - 0.22), r

        def dist(p):
            d = np.minimum(f(p), ring(p)[0] * 0.95)
            for c, r, _ in moons:
                d = np.minimum(d, np.sqrt((shift(p, *c) ** 2).sum(1)) - r)
            return d

        def what(p):
            d, r = ring(p)
            k = np.where(d < f(p), np.where((np.abs(r - 0.955) < 0.050) | (r > 1.17), 4, np.where(np.abs(r - 1.045) < 0.018, 6, 5)), plain(p))
            for c, r_, m in moons:
                k = np.where(np.sqrt((shift(p, *c) ** 2).sum(1)) - r_ < 0.006, m, k)
            return k
        return dist, what
    if kind == "discs":
        h = 0.052

        def layer(p, i):
            q = p.copy()
            q[:, 1] = (i + 0.5) * F32(h)
            odd = i % 2 == 0
            return S.smax((f(q) + np.where(odd, 0.028 * min(1.6, wild), 0.0)) * 0.9, np.abs(p[:, 1] - (i + 0.5) * h) - np.where(odd, 0.52, 0.40) * h, 0.012)

        def dist(p):
            i = np.floor(p[:, 1] / h).astype(int)
            t = np.where(p[:, 1] / h - i > 0.5, 1, -1)
            return np.minimum(layer(p, i), layer(p, i + t))

        def what(p):
            i = np.floor(p[:, 1] / h).astype(int)
            t = np.where(p[:, 1] / h - i > 0.5, 1, -1)
            i = np.where(layer(p, i) <= layer(p, i + t), i, i + t)
            q = p.copy()
            q[:, 1] = (i + 0.5) * F32(h)
            return dress(plain(q), np.where(i % 2 == 0, 5, 0))
        return dist, what
    if kind == "flower":
        rings = ((0.33, 9, 0.30, 0.175, 5), (0.23, 8, 0.37, 0.145, 4), (0.135, 6, 0.43, 0.110, 5), (0.055, 4, 0.47, 0.075, 4))

        def petals(p):
            x, y = p[:, 0], p[:, 1] + 0.05
            a, r = np.arctan2(x, y), np.sqrt(x * x + y * y)
            D = []
            for i, (at, n, z, ln, _c) in enumerate(rings):
                w = math.tau / n
                t = a + i * 0.35
                t = t - np.round(t / w) * w
                q = np.stack([r * np.sin(t), r * np.cos(t), p[:, 2]], 1)
                tip = 0.10 * ((q[:, 1] - at) / ln) ** 2 + 0.45 * np.clip(q[:, 1] - at, -0.2, 0.3) * (0.4 + 0.5 * i)      # they curl to the front
                q[:, 2] -= tip
                D.append(S.ell(q.astype(F32), (0, at, z), (min(0.6 * w * (at + 0.05), 0.15), ln, 0.034)) * 0.62)
            D.append(np.sqrt(x * x + y * y + (p[:, 2] - 0.52) ** 2) - 0.050)
            return np.stack(D)
        flat = lambda p: S.smax(f(p), p[:, 2] - 0.30 - 0.10 * p[:, 1], 0.07)
        mat = np.array([q[4] for q in rings] + [1])
        return (lambda p: np.minimum(flat(p), petals(p).min(0))), (lambda p: (lambda D: np.where(D.min(0) < flat(p), mat[D.argmin(0)], plain(p)))(petals(p)))
    if kind == "merge":
        a = -1.42 if S.ry(-1.42)[0, 2] > 0 else 1.42                            # the left one looks to the right
        far = 0.60
        two = [(S.V(-far, 0, 0).astype(F32), S.ry(-a).T.astype(F32)), (S.V(far, 0, 0).astype(F32), S.ry(a).T.astype(F32))]
        each = lambda p: [solids((p - o) @ M) for o, M in two]
        dist = lambda p: (lambda q: S.smin(q[0].min(0), q[1].min(0), 0.24 * min(1.5, 0.3 + 0.7 * wild)))(each(p))
        return dist, (lambda p: (lambda q: np.where(q[0].min(0) < q[1].min(0), names[q[0].argmin(0)], dress(names[q[1].argmin(0)], 5)))(each(p)))
    if kind == "hydra":
        s = 0.44
        spots = [(-0.86, -0.02, 0.02, 0.50, 0.55), (-0.50, 0.50, -0.10, 0.25, 0.28), (0.0, 0.72, -0.16, 0.0, 0.0), (0.50, 0.50, -0.10, -0.25, -0.28), (0.86, -0.02, 0.02, -0.50, -0.55), (0.0, 0.02, 0.22, 0.0, 0.0)]
        sg = 1 if S.ry(0.5)[0, 2] < 0 else -1
        many = [(S.V(x, y, z).astype(F32), (S.rz(lean) @ S.ry(sg * t)).astype(F32)) for x, y, z, t, lean in spots]
        body = lambda p: S.smax(S.reference_head(p, worn[0]), p[:, 1] + 0.86, 0.10)

        def heads(p):
            return np.stack([solids(((p - o) @ M) / F32(s)) * s for o, M in many])

        def necks(p):
            d = body(p)
            for o, M in many:
                e = o + (M @ np.array([0, -0.26, -0.05])).astype(F32)
                mid = (e * 0.55 + S.V(0, -0.86, -0.14) * 0.45) + S.V(e[0] * 0.16, -0.06, 0)
                d = S.smin(d, S.cone(p, (e[0] * 0.10, -1.0, -0.16), tuple(mid), 0.17, 0.125), 0.10)
                d = S.smin(d, S.cone(p, tuple(mid), tuple(e), 0.125, 0.150), 0.08)
            return d

        def what(p):
            h = heads(p)
            i = h.min(1).argmin(0)
            k = names[np.take_along_axis(h, i[None, None], 0)[0].argmin(0)]
            return np.where(necks(p) < h.min((0, 1)), 0, dress(k, np.array([5, 0, 5, 0, 5, 4])[i]))
        return (lambda p: S.smin(necks(p), heads(p).min((0, 1)), 0.06)), what
    if kind == "fingers":                                                      # his open hand (vsg/handman.py), a head on every finger, which is its neck
        back = g.random() < 0.35
        turn = F32(-1 if back else 1)
        mid = F32(0.24) * turn
        s = 0.292 * min(1.15, 0.85 + 0.15 * wild)
        sg = 1 if S.ry(0.5)[0, 2] > 0 else -1
        lean_ = 1 if S.rz(0.1)[0, 1] > 0 else -1
        many = []
        for (c, a, _b, _o, _ha, _hb), t, out, side, col in zip(S.hand_shape("man").NAILS, (0.45, 0.30, 0.08, -0.12, -0.45), (0.165, 0.165, 0.195, 0.160, 0.160), (0.01, 0.035, 0.022, -0.022, -0.025), (5, 0, 5, 0, 5) if g.random() < 0.6 else (4, 5, 0, 5, 4)):
            x, z = (c[0] + a[0] * out + side) * turn - mid, c[2] * turn + 0.02
            lean = math.atan2(a[0] * turn, a[1]) * 0.85
            many.append((S.V(x, c[1] + a[1] * out, z).astype(F32), (S.rz(lean * lean_) @ S.ry(sg * t * turn)).astype(F32), col))

        def hand(p):
            q = p.copy()
            q[:, 0] = (p[:, 0] + mid) * turn
            q[:, 2] = p[:, 2] * turn
            return S.reference_hand(q, "man")

        def heads(p):
            """(how far, which head, what it is there)"""
            best, who, k = np.full(len(p), 9.0, F32), np.zeros(len(p), int), np.zeros(len(p), int)
            for i, (o, M, _c) in enumerate(many):
                far = np.sqrt(((p - o) ** 2).sum(1)) - F32(1.12 * s)               # roughly round it: most places need no more than that
                d = np.maximum(far, 0.04).astype(F32)
                on = np.nonzero(far < 0.04)[0]
                if len(on):
                    e = solids(((p[on] - o) @ M) / F32(s)) * F32(s)
                    d[on] = e.min(0)
                    near = on[d[on] < best[on]]
                    k[near] = names[e.argmin(0)][d[on] < best[on]]
                who = np.where(d < best, i, who)
                best = np.minimum(best, d)
            return best, who, k

        def what(p):
            d, i, k = heads(p)
            return np.where(hand(p) < d, 0, dress(k, np.array([q[2] for q in many])[i]))
        return (lambda p: S.smin(hand(p), heads(p)[0], 0.018)), what
    if kind == "long":
        k = 1.42 ** min(1.5, wild)

        def way(p):
            q = p.copy()
            y = p[:, 1] / F32(k)
            low = np.clip(-0.66 - y, 0, None)
            q[:, 1] = y + low * F32(0.52)
            q[:, 0] = p[:, 0] * F32(1.10)
            return q
        return (lambda p: f(way(p)) * 0.68), (lambda p: plain(way(p)))
    return f, plain


def _shifted(R, V, X, Y):
    """A view read at other places of the page."""
    on = _moved(R, V["on"].astype(float), X, Y) > 0.5
    return {"on": on, "w": np.where(on, np.maximum(_moved(R, V["w"], X, Y, False), 0), -1), "v": _moved(R, V["v"], X, Y), "lens": _moved(R, V["lens"], X, Y)}


def _jigsaw(X, Y, c, seed):
    """Pieces of a jigsaw: (which one lies here, how far its edge is)."""
    way = np.random.default_rng(seed).choice((-1, 1), (2, 64, 64))
    i, j = np.floor(X / c + 0.5).astype(int), np.floor(Y / c + 0.5).astype(int)
    u, v = X - i * c, Y - j * c                                               # from the middle of the square
    I, J, e = i.copy(), j.copy(), np.minimum(c / 2 - np.abs(u), c / 2 - np.abs(v))
    r, out = 0.165 * c, 0.115 * c
    ring = np.full(X.shape, 9.0)
    for ax in (0, 1):
        for di in (-1, 1):
            a, b = (u, v) if ax == 0 else (v, u)
            s = way[ax, np.clip((i if ax == 0 else j) + (di + 1) // 2 + 30, 0, 63), np.clip((j if ax == 0 else i) + 30, 0, 63)]      # which way the tab on that side points
            q = np.hypot(a - di * c / 2 - s * out, b) - r
            near = np.abs(a - di * c / 2) - np.maximum(0, 0)
            mouth = (np.abs(b) < math.sqrt(max(r * r - out * out, 0))) & (near < r)      # no line across the neck of a tab
            e = np.where(mouth, np.maximum(e, np.minimum(np.abs(q), c / 2 - np.abs(b))), e)
            ring = np.minimum(ring, np.where(s * di < 0, np.abs(q), 9.0))
            into = (q < 0) & (s * di < 0)
            if ax == 0:
                I = np.where(into, i + di, I)
            else:
                J = np.where(into, j + di, J)
    return (I + 50) * 200 + J + 50, np.minimum(e, ring)


def _times(a, b):
    """One ink printed over another."""
    return "#" + "".join(f"{int(a[i:i + 2], 16) * int(b[i:i + 2], 16) // 255:02X}" for i in (1, 3, 5))


def _ridge(R, g, y, tall, rough):
    """A line of hills over the page."""
    x, h = R.X[0], 0
    for k in range(1, 7):
        h = h + math.pow(rough, k) * np.abs(np.sin(x * 1.3 * 1.8 ** k + g.uniform(0, 9)))
    return R.Y - (y - tall * h)[None, :]


def head_dream(rng, W, H, pal=None):
    from .underground import _dial, _look, _moment, _one, _pick, _pose, _say
    kind, view = _one(rng, "ug_dream", DREAM), _one(rng, "ug_view", SEEN)
    if _pick("ug_view", "auto") == "auto":                                    # from where it is seen best
        soft = "quarter" if view == "side" else view
        view = {"eyes": "front", "discs": "side", "puzzle": soft, "flower": soft, "merge": "front", "hydra": "front", "fingers": "front", "checker": soft, "glass": soft, "collage": "quarter", "land": "side", "endless": "front", "planet": soft, "long": soft}.get(kind, view)
    shape, grown, glasses, brows = _worn(rng, "gold" if kind in CLEAN else "plain")
    if kind not in CLEAN and _pick("ug_glasses", "auto") == "auto":
        glasses = rng.random() < 0.3
    if kind in ("flower", "eyes", "collage"):
        glasses = False
    alone = (_alone(rng, 0.85 if kind in FLOATS else 0.2) or kind == "merge") and kind not in ("hydra", "long", "fingers")
    worn = (shape, grown, glasses, brows)
    pose, up = _pose()
    left = rng.choice((-1, 1))
    name, cols = _look(rng, "ug_c_wild", HUES)
    page, skin, second, spot = cols
    seed, grit = rng.randrange(1 << 30), _dial("ug_grit")
    wild, wide = _dial("lt_wild", 0.0, 2.2), _dial("lt_weight", 0.5, 1.6)
    live = anim.t() is not None
    g = random.Random(seed)
    d = Doc(W, H, page)
    R = Ras(W, H, 420 if live else 560 if kind in ("inks", "collage", "hydra") else 860 if kind == "fingers" else 700)
    f, what = _solid(kind, worn, alone, seed, wild)
    size, at = _tall(kind, R.ay, {"planet": 0.74, "merge": 0.68, "hydra": 0.80, "long": 0.66, "eyes": 0.76}.get(kind, 0.90) * wide ** 0.25, (0.0, {"eyes": 0.20, "hydra": 0.12, "long": 0.02}.get(kind, 0.0) - up),
                     0.02 if kind in ("planet", "merge", "hydra") else 0.20 if kind in ("inks", "collage", "glitch", "eyes") else 0.36, alone)
    if kind == "fingers":                                                     # the end of the wrist stays just outside of the page
        size = (0.93 if R.ay <= 1.2 else 1.03) * wide ** 0.25
        at = (0.0, R.ay - 0.585 * size - up)
    key = ("dream", kind, seed, wild, worn, alone) if live else None
    fine = None if kind in ("cage", "planet", "discs", "fingers") else key     # these are too thin for the grid that videos remember a solid in
    turn = lambda a, b=0.05: pose @ S.rx(b) @ S.ry(a * left)
    see = lambda M: _view(R, f, what, M, size, at, left, fine, {"cage": 170, "discs": 170, "planet": 120, "flower": 170, "long": 140, "eyes": 110, "hydra": 110, "fingers": 120}.get(kind, 90))
    main = _main(skin, second, spot)
    if kind == "glitch":
        V = see(turn(TURN[view]))
        _behind(d, R, random.Random(seed), "letters", cols, live)
        tt = int((anim.t() or 0.0) * 12)
        q = random.Random(seed + tt * 7919)                                   # in videos it jumps
        move, y = np.zeros(R.ny), 0
        while y < R.ny:
            h = int(q.choice((0.02, 0.04, 0.07, 0.12, 0.20)) / R.u)
            far = q.choice((0, 0, 1, 1, 2)) * q.uniform(-0.13, 0.13) * wild
            move[y:y + h] = far
            y += max(1, h)
        X = R.X - move[:, None]
        for dx, dy, c in ((-0.060, 0.012, spot), (0.060, -0.012, second if luminance(second) > 0.05 and abs(luminance(second) - luminance(page)) > 0.05 else mix(skin, spot, 0.5))):
            Q = _shifted(R, V, X - dx * wild * left, R.Y - dy)
            R.put(d, "Ghosts", R.cells(Q["on"]), mix(c, page, 0.15), True)
            R.put(d, "Ghosts", np.minimum(R.cells(Q["on"]), 0.34 - Q["v"]), mix(c, "#0B0618", 0.55), True)
        _paint(d, R, _shifted(R, V, X, R.Y), main, page, None, 8)
        for _ in range(int(16 * wild)):                                       # pieces of lines that landed elsewhere
            x, y, w, h = q.uniform(-R.ax, R.ax), at[1] + q.uniform(-0.9, 0.9) * size, q.uniform(0.05, 0.42), q.choice((0.008, 0.014, 0.030))
            R.put(d, "Glitch", np.minimum(w / 2 - np.abs(R.X - x), h / 2 - np.abs(R.Y - y)), q.choice((skin, spot, second, page)))
    elif kind == "inks":
        paper = "#F6EFE0"                                                     # inks show their own colours only on light paper
        d.background = paper
        ink = list(g.choice((("#FF4F7B", "#1FA2FF", "#FFC21F"), ("#FF6A3D", "#2B59FF", "#23C48E"), ("#F23B8F", "#12B5B0", "#FFB52E"), ("#7A3BFF", "#FF7A3D", "#3BD16F"), ("#E8372C", "#2E6BE6", "#F7C325"))))
        g.shuffle(ink)
        G = np.zeros(R.X.shape, int)
        for i, a in enumerate((0.05, 0.66, 1.42)):
            V = see(turn(a if i != 1 else -a))
            G += 3 ** i * np.where(V["on"], np.where((V["v"] < 0.42) | (V["w"] == 1) | (V["w"] == 2), 2, 1), 0)
        for v in np.unique(G):
            if v:
                c = paper
                for i in range(3):
                    s = v // 3 ** i % 3
                    if s:
                        c = _times(c, mix(ink[i], "#FFFFFF", 0.58 if s == 1 else 0.06))
                R.put(d, "Inks", R.cells(G == v) + R.u * 0.5, c, True)
        page = paper
    elif kind == "checker":
        V = see(turn(TURN[view]))
        c = 0.125 / max(0.5, wild) ** 0.4
        z = np.where(V["on"], np.clip((V["z"] + 0.75) / 1.45, 0, 1), 0.0)
        z = R.blur(z, 0.03) / np.maximum(R.blur(V["on"].astype(float), 0.03), 0.3)
        gy, gx = np.gradient(z, R.u)
        bend = 0.17 * size
        on = V["on"]
        U, Q = R.X + np.where(on, bend * np.clip(gx, -1.6, 1.6), 0), R.Y - at[1] + np.where(on, bend * np.clip(gy, -1.6, 1.6), 0)
        F = np.sin(math.pi * U / c) * np.sin(math.pi * Q / c)
        F = F / np.maximum(np.hypot(*np.gradient(F)) / R.u, 1.0)
        other = mix(page, "#FFFFFF" if luminance(page) < 0.2 else "#0A0710", 0.88)
        flat = np.sin(math.pi * R.X / c) * np.sin(math.pi * (R.Y - at[1]) / c) * c / math.pi
        R.put(d, "Checker", flat, other)
        dark = _main(second if abs(luminance(second) - luminance(skin)) > 0.10 else spot, second, spot)
        _paint(d, R, V, main, page, None, 7)
        _paint(d, R, {**V, "w": np.where(V["w"] == 2, 2, np.where(V["on"], 0, -1))}, dark, page, F, 7)
    elif kind == "glass":
        V = see(turn(TURN[view]))
        c = 0.070 / max(0.5, wild) ** 0.4
        nx, ny = int(R.ax / c) + 3, int(R.ay / c) + 3
        jit = np.random.default_rng(seed).uniform(-0.42, 0.42, (2 * ny + 1, 2 * nx + 1, 2))
        I, J = np.round(R.X / c).astype(int), np.round(R.Y / c).astype(int)
        b1, b2, who = np.full(R.X.shape, 9.0), np.full(R.X.shape, 9.0), np.zeros(R.X.shape, int)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                i, j = np.clip(I + di + nx, 0, 2 * nx), np.clip(J + dj + ny, 0, 2 * ny)
                D = np.hypot(R.X - (i - nx + jit[j, i, 0]) * c, R.Y - (j - ny + jit[j, i, 1]) * c)
                near = D < b1
                b2 = np.where(near, b1, np.minimum(b2, D))
                who = np.where(near, j * (2 * nx + 1) + i, who)
                b1 = np.where(near, D, b1)
        part = who * 6 + V["w"] + 1                                           # panes end at the head and at what is worn
        ids, back = np.unique(part, return_inverse=True)
        back = back.reshape(part.shape)
        tone = np.bincount(back.ravel(), V["v"].ravel()) / np.bincount(back.ravel())
        sky = [mix(page, spot, 0.62), mix(page, spot, 0.45), mix(page, spot, 0.30), mix(page, spot, 0.15), page]
        looks = {}
        for n, (k, t) in enumerate(zip(ids, tone)):
            m = int(k % 6) - 1
            if m < 0:
                col = g.choice(sky)
            else:
                t = min(0.999, max(0.0, (t - 0.16) / 0.68))
                tint = {0: [mix(skin, "#1A0B34", 0.84), mix(skin, "#1A0B34", 0.66), mix(mix(skin, spot, 0.55), "#1A0B34", 0.34), mix(skin, "#1A0B34", 0.14), skin, mix(skin, "#FFFFFF", 0.35), mix(skin, "#FFFFFF", 0.65)], 2: ["#16121C", "#221C30", "#2E2740"]}.get(m, [mix(second, "#000000", 0.35), mix(second, spot, 0.25), mix(second, "#FFFFFF", 0.20)])
                col = tint[min(len(tint) - 1, max(0, int(t * len(tint) + g.uniform(-0.25, 0.25))))]
            looks.setdefault(col, []).append(n)
        lut = np.zeros(len(ids), int)
        for n, (col, L) in enumerate(looks.items()):
            lut[L] = n
        got = lut[back]
        for n, col in enumerate(looks):
            R.put(d, "Glass", R.cells(got == n) + R.u, col)
        lead = "#0D0A12" if luminance(page) > 0.03 else "#F1E6CF"
        R.put(d, "Lead", 0.0036 * wide - (b2 - b1) / 2, lead)
        e = R.blur(R.cells(V["on"]), 0.004)
        R.put(d, "Lead", 0.0095 * wide - np.abs(e), lead)
        for k in (1, 2, 3):
            if (V["w"] == k).any():
                R.put(d, "Lead", np.minimum(0.0085 * wide - np.abs(R.blur(R.cells(V["w"] == k), 0.004)), e), lead)
    elif kind == "collage":
        A, B = see(turn(TURN[view])), see(turn(0.0))
        C = see(turn(1.42))
        _behind(d, R, random.Random(seed), "plain", cols, live)
        _paint(d, R, A, main, page, None, 8)
        sets = _sets(cols, g)
        noise = R.noise(g, 0.05) * 0.010 + R.noise(g, 0.013) * 0.004
        grab = [(B, (0.0, 0.05), (0.60, 0.185), 1.45, (0.05 * left, -0.05)), (C, (None, -0.33), (0.33, 0.20), 1.5, (0.16 * left, 0.44)), (B, (0.17 * left, 0.05), (0.21, 0.17), 2.0, (-0.42 * left, -0.62)), (B, (0.0, -0.17), (0.17, 0.24), 1.35, (-0.30 * left, 0.20))]
        nose = 1 if (turn(1.42))[0, 2] > 0 else -1
        for i, (V, (sx, sy), (w, h), zoom, (cx, cy)) in enumerate(grab[:2 + int(round(min(2, 1.6 * wild)))]):
            a = g.uniform(-0.14, 0.14) * wild
            X, Y = R.X - at[0] - cx * size, R.Y - at[1] - cy * size
            X, Y = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
            field = np.minimum(w * size - np.abs(X), h * size - np.abs(Y)) + noise
            s = sets[i % len(sets)]
            sx = nose * 0.42 if sx is None else sx
            Q = _shifted(R, V, at[0] + sx * size + X / zoom, at[1] - sy * size + Y / zoom)
            R.put(d, "Shadow", np.minimum(w * size - np.abs(X - 0.016), h * size - np.abs(Y - 0.020)) + noise + 0.012, mix(page, "#07050C", 0.72))
            R.put(d, "Paper", field + 0.017 + noise * 0.8, "#F6F1E6")
            R.put(d, "Paper", field, s[0], True)
            _paint(d, R, Q, _main(s[1], s[2], spot if spot != s[1] else skin), s[0], field, 7, "Paper")
    elif kind == "land":
        V = see(turn(TURN[view]))
        e = R.cells(V["on"])
        r2 = R.blur(e, 0.003)
        _behind(d, R, random.Random(seed), "letters", cols, live)
        top, low = at[1] - 0.80 * size, at[1] + (0.80 if alone else 1.2) * size
        sky = ramp([mix(second, "#0C0820", 0.35), spot, mix(spot, skin, 0.55), mix(skin, "#FFFFFF", 0.35)], 9)
        R.put(d, "Edge", r2 + 0.016, skin if abs(luminance(skin) - luminance(page)) > 0.1 else "#F6F1E6", True)
        wave = 0.02 * np.sin(R.X * 5 + seed % 7) + 0.012 * np.sin(R.X * 11)
        for i, c in enumerate(sky):
            R.put(d, "Sky", np.minimum(R.Y - (top - 0.1 + i * 0.105 * size) + wave, r2) if i else r2, c, True)
        sx, sy = 0.10 * left * size, at[1] - 0.12 * size
        sun = np.hypot(R.X - sx, R.Y - sy)
        for q, c in ((0.36, mix(sky[4], "#FFFFFF", 0.18)), (0.29, mix(sky[4], "#FFFFFF", 0.40)), (0.22, "#FFF6DC")):
            R.put(d, "Sun", np.minimum(q * size - sun, r2), c, True)
        stars = [(g.uniform(-0.55, 0.55) * size, g.uniform(top, at[1] - 0.35 * size), g.choice((0.004, 0.006, 0.010))) for _ in range(46)]
        S_ = np.full(R.X.shape, -9.0)
        for x, y, q in stars:
            S_ = np.maximum(S_, q - np.hypot(R.X - x, R.Y - y))
        R.put(d, "Stars", np.minimum(S_, r2 - 0.02), "#FFF6DC")
        deep = mix(second if luminance(second) < 0.25 else mix(second, "#0A0714", 0.7), "#0A0714", 0.55)
        hills = ramp([mix(sky[5], deep, 0.32), deep], 5)
        for i, c in enumerate(hills):
            t = i / 4
            line = _ridge(R, g, at[1] + (0.30 + 0.46 * t) * size, (0.34 - 0.20 * t) * size * (0.5 + 0.5 * wild), 0.62)
            R.put(d, "Hills", np.minimum(line, r2), c)
            if i < 3:
                R.put(d, "Hills", np.minimum(np.minimum(line, 0.05 * size - line + 0.035 * np.sin(R.X * 37 + i * 2) - 0.02), r2), mix(c, "#FFF6DC", 0.45))
    elif kind == "puzzle":
        V = see(turn(TURN[view]))
        _behind(d, R, random.Random(seed), "plain", cols, live)
        who, e = _jigsaw(R.X - at[0], R.Y - at[1], 0.290 * size / max(0.6, wild) ** 0.3, seed)
        near = ((R.X - at[0]) / (0.40 * size)) ** 2 + ((R.Y - at[1]) / (0.64 * size)) ** 2 < 1      # where there is a head from every side: in videos the same pieces stay loose
        inside = {k: (near & (who == k)).sum() for k in np.unique(who[near]).tolist()}
        whole = [k for k, n in inside.items() if n > 0.70 * max(inside.values())]
        g.shuffle(whole)
        n = int(round(2.4 * wild))
        gone, loose = whole[:n], whole[n:2 * n + 1]
        away = np.isin(who, gone + loose)
        hole = np.minimum(R.cells(away), R.cells(V["on"]))
        still = dict(V, on=V["on"] & ~away, w=np.where(away, -1, V["w"]))
        R.put(d, "Head", R.cells(still["on"]) + 0.012, mix(skin, "#07060F", 0.80), True)
        _paint(d, R, still, main, page, None, 9)
        line = mix(skin, "#07060F", 0.72)
        R.put(d, "Cuts", np.minimum(0.0042 * wide - e, R.cells(still["on"])), line)
        R.put(d, "Gaps", hole, mix(page, "#07060F", 0.45))
        R.put(d, "Gaps", np.minimum(hole, R.cells(away) - 0.022), mix(page, spot, 0.75))
        for k in loose:
            m = who == k
            x, y = float(R.X[m].mean()), float(R.Y[m].mean())
            far = math.hypot(x - at[0], y - at[1]) + 0.05
            push, a = 0.20 * size * wild ** 0.5, g.uniform(-0.35, 0.35)
            nx, ny = x + (x - at[0]) / far * push, y + (y - at[1]) / far * push - 0.05 * size
            X, Y = R.X - nx, R.Y - ny
            X, Y = x + X * math.cos(a) + Y * math.sin(a), y - X * math.sin(a) + Y * math.cos(a)
            field = _moved(R, R.cells(who == k), X, Y)
            Q = _shifted(R, V, X, Y)
            Q["on"] = Q["on"] & (field > -R.u)
            shape = np.minimum(R.cells(Q["on"]), field)
            shade = np.roll(np.roll(shape, int(0.030 / R.u), 0), int(0.022 / R.u), 1)
            R.put(d, "Pieces", shade, mix(page, "#07060F", 0.55))
            R.put(d, "Pieces", shape + 0.014, "#F6F1E6")
            _paint(d, R, Q, _main(spot if abs(luminance(spot) - luminance(skin)) > 0.02 else second, second, skin), page, field, 7, "Pieces")
    elif kind == "endless":
        V = see(turn(TURN[view]))
        _behind(d, R, random.Random(seed), "plain", cols, live)
        cx, cy = at[0], at[1] - 0.02 * size
        ways = [main, _main(spot, skin, second), _main(second if luminance(second) > 0.04 else mix(spot, skin, 0.5), spot, skin)]
        k = 1.0
        for i in range(7):
            Q = _shifted(R, V, cx + (R.X - cx) / k, cy + (R.Y - cy) / k)
            field = R.cells(Q["on"])
            if i:
                R.put(d, "Head", field + 0.020 * k ** 0.4, page, True)
            _paint(d, R, Q, ways[i % 3], page, None, max(4, 8 - i))
            k *= 0.66 ** min(1.6, max(0.5, wild))
            if k < 0.05:
                break
    else:
        V = see(turn({"merge": 0.0}.get(kind, TURN[view])) if kind not in ("hydra", "fingers") else turn(0.0, 0.0) if kind == "fingers" and view == "front" else turn(0.12 if view == "front" else TURN[view] * 0.6, 0.0))
        _behind(d, R, random.Random(seed), kind, cols, live)
        _paint(d, R, V, main, page, None, 9)
    if live:
        _moment(d)
    elif grit > 0.04:
        specks(d, R, rng, grit, 0.10 if kind in ("checker", "glass", "land") else 0.18)
    called = CALLED[kind]
    return d, _say("head_dream", called, f"{called} In {name}, Abstract 3D Portrait{' With Glasses' if glasses == 'clear' else ' With Sunglasses' if glasses else ''}, Surreal Modern Art Poster Graphic, Underground Street Art Print", [called, "Abstract Portrait", "Surreal Face Art"],
                   "A modelled head as it only looks in dreams.", WORDS[kind] + ["abstract", "portrait", "surreal", "head", "face", "sculpture", "3d", "man", "poster", "street art"], list(cols[1:]), page)
