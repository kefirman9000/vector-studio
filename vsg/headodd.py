"""Abstract portraits from the reference head (vsg/sculpt.py), for the Underground: two faces back to back, a totem of faces, twisted, rippling, in layers that come apart,
with a hole where the face was, of balls; and portraits put together from several views: cubist, in tiles, in strips, in turned rings, in blocks of colour, as one spiral, as sound waves, with an aura."""
import math
import random

import numpy as np

from . import anim
from . import retro3d  # noqa: F401  (must come first: the modules below are taken in by it)
from . import sculpt as S
from .core import Doc, Path, Shape, luminance, mix
from .headart import SEEN, _alone, _head
from .headwild import HUES, TURN, _behind, _tall, _tones, _worn
from .ugkit import Ras, ramp, specks

F32 = np.float32
ODD = {"janus": "Two faces, back to back", "totem": "Totem of faces", "twist": "Twisted", "ripple": "Rippling", "layers": "Layers that come apart", "hole": "A hole where the face was", "balls": "Made of balls",
       "cubist": "Cubist, many sides at once", "tiles": "Portrait in tiles", "strips": "Two views in strips", "rings": "Turned rings", "blocks": "Blocks of color", "spiral": "One spiral line", "waves": "Sound waves", "aura": "Color aura",
       "half": "Half from the front, half from the side", "kaleido": "Kaleidoscope of faces"}
CALLED = {"janus": "Two Faced Head", "totem": "Totem Of Faces", "twist": "Twisted Head", "ripple": "Rippling Head", "layers": "Head Coming Apart In Layers", "hole": "Head With A Hole For A Face", "balls": "Head Made Of Balls",
          "cubist": "Cubist Portrait", "tiles": "Patchwork Portrait In Tiles", "strips": "Portrait In Strips", "rings": "Portrait In Turned Rings", "blocks": "Color Block Portrait", "spiral": "Spiral Line Portrait", "waves": "Sound Wave Portrait",
          "aura": "Portrait With Color Aura", "half": "Half Front Half Profile Portrait", "kaleido": "Kaleidoscope Of Faces"}
WORDS = {"janus": ["two faces", "janus", "duality", "gemini"], "totem": ["totem", "stacked faces", "many faces"], "twist": ["twisted", "spiral", "distorted"], "ripple": ["ripple", "wavy", "distorted", "glitch"], "layers": ["layers", "nested", "inner self", "exploded view"],
         "hole": ["hole", "empty", "faceless", "void"], "balls": ["balls", "spheres", "bubbles"], "cubist": ["cubism", "cubist", "geometric", "fragmented"], "tiles": ["mosaic", "tiles", "patchwork", "collage"], "strips": ["strips", "lenticular", "interlaced", "two faces"],
         "rings": ["rings", "concentric", "rotated", "optical"], "blocks": ["color blocking", "fauvism", "colorful", "pop art"], "spiral": ["spiral", "line art", "one line"], "waves": ["sound waves", "lines", "ridgeline", "music"], "aura": ["aura", "outline", "radiating", "psychedelic"], "half": ["split face", "duality", "profile"], "kaleido": ["kaleidoscope", "mandala", "symmetry", "many faces"]}
FLOATS = ("totem", "layers", "balls", "rings", "tiles", "spiral", "kaleido")                         # better without a neck
CLEAN = ("janus", "twist", "spiral", "kaleido", "totem", "layers", "hole", "balls", "waves")                          # better without hair and glasses, unless they are asked for


def _spin(p, a):
    """Turned about the upright axis, every place by its own angle."""
    c, s = np.cos(a).astype(F32), np.sin(a).astype(F32)
    return np.stack([p[:, 0] * c - p[:, 2] * s, p[:, 1], p[:, 0] * s + p[:, 2] * c], 1)


# ---------------------------------------------------------------- solids: (distance, what it is made of; as in vsg/headwild.py)
def _solid(kind, worn, alone, seed, wild):
    solids, names = _head(*worn, alone=alone)
    g = np.random.default_rng(seed)
    if kind in ("janus", "totem", "layers", "balls"):
        solids, names = _head(*worn, alone=True)
    f = lambda p: solids(p).min(0)
    plain = lambda p: names[solids(p).argmin(0)]
    if kind == "janus":
        turn = [(S.ry(a).astype(F32), S.V(x, 0, 0.02).astype(F32)) for a, x in ((-1.40, -0.21), (1.40, 0.21))]
        if (S.V(0, 0, 1.0) @ S.ry(-1.40).T)[0] > 0:                             # each looks away from the other
            turn = [(turn[1][0], turn[0][1]), (turn[0][0], turn[1][1])]
        body = lambda p: S.smax(S.reference_head(p, worn[0]), p[:, 1] + 0.62, 0.05)
        each = lambda p: [solids((p - a) @ M) for M, a in turn]

        def dist(p):
            a, b = each(p)
            d = S.smin(a.min(0), b.min(0), 0.07)
            return d if alone else S.smin(d, body(p), 0.10)

        def what(p):
            a, b = each(p)
            k = np.where(p[:, 0] < 0, names[a.argmin(0)], np.where(names[b.argmin(0)] == 0, 4, names[b.argmin(0)]))
            return k if alone else np.where(body(p) < np.minimum(a.min(0), b.min(0)), 0, k)
        return dist, what
    if kind == "totem":
        s = 0.62
        at = [(S.V(0, y, z).astype(F32), S.ry(a).astype(F32)) for y, z, a in ((0.66, -0.03, 0.42 * wild), (0.0, 0.02, -0.38 * wild), (-0.66, 0.05, 0.34 * wild))]
        each = lambda p: np.stack([solids(((p - a) @ M) / F32(s)) * s for a, M in at])

        def dist(p):
            d = each(p).min(1)
            return S.smin(S.smin(d[0], d[1], 0.09), d[2], 0.09)

        def what(p):
            d = each(p)
            i = d.min(1).argmin(0)
            k = names[np.take_along_axis(d, i[None, None], 0)[0].argmin(0)]
            return np.where((k == 0) & (i > 0), np.array([0, 4, 5])[i], k)
        return dist, what
    if kind == "twist":
        way = lambda p: _spin(p, (4.0 * wild * np.clip((p[:, 1] + 0.05) / 1.6, -0.5, 0.5)).astype(F32))
        return (lambda p: f(way(p)) * 0.42), (lambda p: plain(way(p)))
    if kind == "ripple":
        ph = g.uniform(0, 6)

        def way(p):
            q = p.copy()
            q[:, 0] += (0.080 * wild * np.sin(p[:, 1] * 15 + ph)).astype(F32)
            q[:, 2] += (0.030 * wild * np.cos(p[:, 1] * 15 + ph)).astype(F32)
            return q
        return (lambda p: f(way(p)) * 0.62), (lambda p: plain(way(p)))
    if kind == "layers":
        far = 0.40 * wild ** 0.5
        cut = lambda p: p[:, 2] - 0.10 - 0.10 * p[:, 1]
        front, back = S.V(0, 0, far).astype(F32), S.V(0, 0, -0.42 * far).astype(F32)
        mid = lambda p: solids((p - S.V(0, -0.03, 0.02).astype(F32)) / F32(0.66)) * 0.66
        shell = lambda p: (lambda d: np.maximum(d, -d - 0.052))(f(p))
        A = lambda p: S.smax(shell(p - front), -cut(p - front), 0.008)
        B = lambda p: S.smax(shell(p - back), cut(p - back), 0.008)

        def what(p):
            a, b, m = A(p), B(p), mid(p)
            i = np.stack([a, b, m.min(0)]).argmin(0)
            q = np.where((i == 0)[:, None], p - front, p - back)
            k = np.where(f(q) < -0.010, 5, plain(q))
            return np.where(i == 2, np.where(names[m.argmin(0)] == 0, 4, names[m.argmin(0)]), k)
        return (lambda p: np.minimum(np.minimum(A(p), B(p)), mid(p).min(0))), what
    if kind == "hole":
        bore = lambda p: S.ell(np.stack([p[:, 0], p[:, 1] + 0.03 - 0.10 * p[:, 2], 0 * p[:, 2]], 1), (0, 0, 0), (0.315, 0.415, 0.36))
        ball = lambda p: np.sqrt((p[:, 0] ** 2) + (p[:, 1] - 0.02) ** 2 + (p[:, 2] - 0.12) ** 2) - 0.135
        return (lambda p: np.minimum(S.smax(f(p), -bore(p), 0.035), ball(p))), (lambda p: np.where(ball(p) < 0.006, 4, np.where(bore(p) < 0.012, 5, plain(p))))
    if kind == "balls":
        c, r = 0.046, 0.0340
        m = (13, 20, 18)
        G = np.stack(np.meshgrid(*[np.arange(-k, k + 1) for k in m], indexing="ij"), -1)
        P = (G.reshape(-1, 3) * c).astype(F32)
        d = f(P)
        full = ((G.sum(-1).ravel() % 2 == 0) & (d < -0.008) & (d > -0.10)).reshape(G.shape[:3])
        made = np.where((g.random(len(P)) < 0.05 * wild) & (plain(P) == 0), 5, plain(P)).reshape(G.shape[:3])
        near = np.array([(0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)])
        top = np.array(m)

        def seek(p):
            i = np.round(p / F32(c)).astype(int)
            best, k = np.full(len(p), 9.0, F32), np.zeros(len(p), int)
            for o in near:
                j = i + o
                q = np.clip(j + top, 0, 2 * top)
                on = full[q[:, 0], q[:, 1], q[:, 2]] & (np.abs(j) <= top).all(1)
                e = np.where(on, np.sqrt(((p - j * F32(c)) ** 2).sum(1)) - r, 9.0)
                k = np.where(e < best, made[q[:, 0], q[:, 1], q[:, 2]], k)
                best = np.minimum(best, e)
            return best, k

        def dist(p):
            d = f(p)
            b = np.full(len(p), 9.0, F32)
            on = np.nonzero(d < 0.10)[0]
            if len(on):
                b[on] = seek(p[on])[0]
            return np.minimum(np.minimum(b, np.maximum(d - 0.036, 0.012)), d + 0.060)
        return dist, (lambda p: (lambda b, k: np.where(b < 0.010, k, 6))(*seek(p)))
    return f, plain


# ---------------------------------------------------------------- a view of it, and how that is painted
def _view(R, f, what, M, sc, at, lamp, key, steps=90):
    o = S.look(f, R, M, sc, at, light=(0.55 * lamp, 0.65, 0.62), key=key, fine=14, steps=steps)
    on, p = o["mask"], o["at"]
    w = np.full(on.shape, -1)
    if on.any():
        w[on] = what(p[on].astype(F32))
    g = np.clip(o["shade"], 0, 1.2)
    g = np.where(w == 1, g * (0.72 + 0.28 * np.sin(np.arctan2(p[..., 0], p[..., 1] + 0.6) * 70)), g)
    g = np.where(w == 3, g * 0.8, g)
    v = R.blur(np.where(on, g, 0), 0.0035) / np.maximum(R.blur(on.astype(float), 0.0035), 0.2)
    lens = np.minimum(0.020 - np.abs(p[..., 1] - 0.03 + 0.7 * (p[..., 0] - 0.2 * np.sign(p[..., 0]))), p[..., 2] - 0.40)
    return {"on": on, "w": w, "v": v, "lens": np.where(w == 2, lens, -9.0), "z": p @ M[2].astype(F32), "at": p}


def _paint(d, R, V, main, page, within=None, n=8, layer="Head"):
    """In tones, every material in its colour; within: only there (a field, more than 0 inside)."""
    on = V["on"] if within is None else V["on"] & (within > -2 * R.u)
    if not on.any():
        return
    e = R.cells(V["on"])
    e = e if within is None else np.minimum(e, within)
    R.put(d, layer, e, mix(main[0], "#07060F", 0.80), True)
    for k in sorted(set(np.unique(V["w"][on]).tolist())):
        part = np.minimum(R.cells(V["w"] == k) + R.u * 0.45, e)
        R.cuts(d, layer, V["v"], part, [0.06 + 0.98 * (i + 1) / n for i in range(n - 1)], _tones(main.get(k, main[0]), n, page))
        if k == 2:
            R.put(d, layer, np.minimum(V["lens"], part), "#F4F2EE")


def _main(skin, second, spot):
    return {0: skin, 1: second, 2: "#121016", 3: mix(second, skin, 0.22), 4: second if luminance(second) > 0.03 else mix(second, "#FFFFFF", 0.22), 5: spot, 6: mix(skin, "#07060F", 0.86)}


def _sets(cols, g):
    """Several colourings that go together: (field, skin, hair)."""
    page, skin, second, spot = cols
    all_ = [c for c in dict.fromkeys((page, skin, second, spot, mix(skin, spot, 0.5)))]
    out = []
    for a in all_:
        for b in all_:
            if abs(luminance(a) - luminance(b)) > 0.12 and luminance(b) > 0.05:
                out.append((a, b, max(all_, key=lambda c: abs(luminance(c) - luminance(b)))))
    g.shuffle(out)
    return out


def _moved(R, F, X, Y, soft=True):
    """The picture F read at other places."""
    i, j = (X - R.X[0, 0]) / R.u, (Y - R.Y[0, 0]) / R.u
    i, j = np.clip(i, 0, F.shape[1] - 1.001), np.clip(j, 0, F.shape[0] - 1.001)
    if not soft:
        return F[np.round(j).astype(int), np.round(i).astype(int)]
    a, b = i.astype(int), j.astype(int)
    p, q = i - a, j - b
    return (F[b, a] * (1 - p) + F[b, a + 1] * p) * (1 - q) + (F[b + 1, a] * (1 - p) + F[b + 1, a + 1] * p) * q


def _patches(kind, R, g, wild, size, mid):
    """The parts of the page for the portraits put together from several views: [(a field, more than 0 inside; which view)]"""
    if kind == "strips":
        c = 0.125 / max(0.5, wild) ** 0.5
        k = int(math.ceil(R.ax / c / 2)) * 2
        return [(c / 2 - np.abs(R.X - (i + 0.5) * c), i % 2) for i in range(-k, k)]
    if kind == "tiles":
        c = 0.40 / max(0.5, wild) ** 0.5
        nx = max(2, round(2 * R.ax / c))
        c = 2 * R.ax / nx
        ny = max(2, math.ceil(2 * R.ay / c - 0.02))
        return [(np.minimum(c / 2 - np.abs(R.X + R.ax - (i + 0.5) * c), c / 2 - np.abs(R.Y - (j + 0.5 - ny / 2) * c)), g.randrange(3)) for j in range(ny) for i in range(nx)]
    n = int(9 + 4 * wild)                                                     # shards with straight edges, smaller round the face
    P = []
    for _ in range(400):
        q = (g.gauss(0, 0.42) * size, mid + g.gauss(0, 0.50) * size)
        if all(math.hypot(q[0] - a, q[1] - b) > 0.30 * size for a, b in P):
            P.append(q)
        if len(P) == n:
            break
    P += [(1.35 * size * math.cos(a), mid + 1.45 * size * math.sin(a)) for a in (i * math.tau / 7 + g.uniform(-0.2, 0.2) for i in range(7))]
    D = np.stack([np.hypot(R.X - x, R.Y - y) for x, y in P])
    s = np.partition(D, 1, 0)
    return [((np.where(D[i] <= s[0] + 1e-12, s[1], s[0]) - D[i]) / 2 * 1.2, i % 3 if i < 3 else g.randrange(3)) for i in range(len(P))]


def head_odd(rng, W, H, pal=None):
    from .underground import _dial, _look, _moment, _one, _pick, _pose, _say
    kind, view = _one(rng, "ug_odd", ODD), _one(rng, "ug_view", SEEN)
    if _pick("ug_view", "auto") == "auto":                                    # from where it is seen best
        view = {"janus": "front", "layers": "quarter", "hole": "quarter" if view == "side" else view, "waves": "front", "spiral": "quarter" if view == "side" else view, "rings": "quarter" if view == "side" else view, "balls": "quarter" if view == "side" else view, "kaleido": "front", "twist": "front", "totem": "front", "aura": "side" if view == "front" else view}.get(kind, view)
    shape, grown, glasses, brows = _worn(rng, "gold" if kind in CLEAN else "plain")
    if kind not in CLEAN and _pick("ug_glasses", "auto") == "auto":
        glasses = rng.random() < 0.3
    if kind == "hole":
        glasses = False                                                       # there is nothing to put them on
    alone = _alone(rng, 0.85 if kind in FLOATS else 0.25) or kind in ("totem", "layers", "balls", "kaleido")
    worn = (shape, grown, glasses, brows)
    pose, up = _pose()
    left = rng.choice((-1, 1))
    name, cols = _look(rng, "ug_c_wild", HUES)
    page, skin, second, spot = cols
    seed, grit = rng.randrange(1 << 30), _dial("ug_grit")
    wild, wide = _dial("lt_wild", 0.0, 2.2), _dial("lt_weight", 0.5, 1.6)
    live = anim.t() is not None
    g = random.Random(seed)
    many = kind in ("cubist", "tiles", "strips")
    d = Doc(W, H, page)
    R = Ras(W, H, 420 if live else 560 if many else 720)
    f, what = _solid(kind, worn, alone, seed, wild)
    size, at = _tall(kind, R.ay, {"totem": 0.80, "layers": 0.79, "janus": 0.86}.get(kind, 0.92) * wide ** 0.25, ({"layers": -0.10 * left}.get(kind, 0.0), -up), 0.20 if kind in ("janus", "layers", "cubist") else 0.36, alone)
    key = ("odd", kind, seed, wild, worn, alone) if live else None
    fine = None if kind == "balls" else key                                    # the balls are too small for the grid that videos remember a solid in
    turn = lambda a, b=0.05: pose @ S.rx(b) @ S.ry(a * left)
    see = lambda M: _view(R, f, what, M, size, at, left, fine, {"twist": 230, "ripple": 150, "layers": 140, "totem": 120, "balls": 130, "janus": 110}.get(kind, 90))

    def see_plain(solids, names):
        """How light the face itself is, also a little beyond its edge."""
        q = _view(R, lambda p: solids(p).min(0), lambda p: names[solids(p).argmin(0)], turn(TURN[view]), size, at, left, ("bare", *key) if key else None)
        v = np.where(q["w"] == 2, 0.02, q["v"])
        full = R.blur(q["on"].astype(float), 0.03)
        return np.where(q["on"], v, R.blur(np.where(q["on"], v, 0), 0.03) / np.maximum(full, 0.05))
    main = _main(skin, second, spot)
    if many:
        views = [see(turn(a)) for a in (((-0.62, 0.62) if view != "side" else (0.0, 1.42)) if kind == "strips" else (0.08, 1.42, -0.62))]
        sets = _sets(cols, g)
        parts = _patches(kind, R, g, wild, size, at[1])
        last = None
        for i, (field, v) in enumerate(parts):
            field = field + R.u * 0.6                                         # they overlap a hair, so that no page shows between
            s = sets[v % len(sets)] if kind == "strips" else next((q for q in g.sample(sets, len(sets)) if q[0] != last), sets[0])
            last = s[0]
            R.put(d, "Fields", field, s[0], True)
            _paint(d, R, views[v], _main(s[1], s[2], spot if spot != s[1] else skin), s[0], field, 6)
        if kind == "cubist":                                                  # drawn round with a brush
            edge = np.max(np.stack([q for q, _ in parts]), 0)
            R.put(d, "Lines", 0.0085 * wide - edge, "#121016" if luminance(page) > 0.05 or luminance(second) > 0.05 else "#F4EDE2")
    elif kind == "rings":
        V = see(turn(TURN[view]))
        _behind(d, R, random.Random(seed), "letters", cols, live)
        r = np.hypot(R.X - at[0], R.Y - at[1])
        c = 0.150 * size
        n = 7
        for i in range(n, -1, -1):
            a = 0.0 if i == n else wild * (0.42 * (1 if i % 2 else -1) + g.uniform(-0.12, 0.12)) * (0.45 + 0.09 * i)
            ca, sa = math.cos(a), math.sin(a)
            X, Y = at[0] + (R.X - at[0]) * ca - (R.Y - at[1]) * sa, at[1] + (R.X - at[0]) * sa + (R.Y - at[1]) * ca
            on = _moved(R, V["on"].astype(float), X, Y) > 0.5
            Q = {"on": on, "w": np.where(on, np.maximum(_moved(R, V["w"], X, Y, False), 0), -1), "v": _moved(R, V["v"], X, Y), "lens": _moved(R, V["lens"], X, Y)}
            field = (i + 1) * c - r if i < n else np.full(r.shape, 9.0)
            R.put(d, "Rings", field, (mix(page, spot, 0.80) if i % 2 else page) if i < n else page, True)
            _paint(d, R, Q, main if i % 2 else _main(mix(skin, spot, 0.30), second, spot), page, field - 0.004 * (i < n), 7)
    elif kind == "half":
        a, b = see(turn(0.0)), see(turn(1.42))
        x = R.X - at[0]
        side = 1 if S.ry(1.42 * left)[0, 2] > 0 else -1                        # the profile looks away from the middle
        bright = mix(page, spot, 0.80)
        R.put(d, "Fields", side * x, bright, True)
        _paint(d, R, a, main, page, -side * x + R.u * 0.5, 9)
        q = dict(b)
        shift = side * 0.10 * size                                           # its ear lies near the middle
        for k in ("on", "w", "v", "lens"):
            q[k] = _moved(R, b[k].astype(float), R.X - shift, R.Y, k in ("v", "lens"))
        q["on"], q["w"] = q["on"] > 0.5, q["w"].astype(int)
        _paint(d, R, q, _main(second if luminance(second) > 0.04 else mix(skin, page, 0.45), skin, spot), bright, side * x, 9)
    elif kind == "kaleido":
        n = 6 if wild < 1.6 else 8
        V = see(turn(0.0))
        big = 0.98
        for ring, (k, turned, cl) in enumerate(((1.0, 0.0, main), (0.40, 0.5, _main(spot, second, skin)))):
            r = np.hypot(R.X, R.Y) / big / k
            t = np.arctan2(R.X, -R.Y) / math.tau * n + turned
            fold = np.abs(t - np.round(t)) / n * math.tau * np.sign(1)
            low, high = at[1] + 1.36 * size, at[1] - 0.82 * size              # chin to the middle, crown outside
            X, Y = at[0] + r * np.sin(fold) * (low - high), low - r * np.cos(fold) * (low - high)
            on = (_moved(R, V["on"].astype(float), X, Y) > 0.5) & (r < 1.05)
            Q = {"on": on, "w": np.where(on, np.maximum(_moved(R, V["w"], X, Y, False), 0), -1), "v": _moved(R, V["v"], X, Y), "lens": _moved(R, V["lens"], X, Y)}
            R.put(d, "Behind", 1.04 * big * k - np.hypot(R.X, R.Y), mix(page, spot, 0.75) if ring == 0 else page, True)
            _paint(d, R, Q, cl, page, None, 8)
        R.put(d, "Behind", 0.075 * big - np.hypot(R.X, R.Y), skin, True)
    elif kind == "blocks":
        V = see(turn(TURN[view]))
        _behind(d, R, random.Random(seed), "plain", cols, live)
        P = np.random.default_rng(seed).uniform((-0.62, -1.5, -0.75), (0.62, 0.95, 0.80), (46, 3)).astype(F32)
        q = V["at"][V["on"]].astype(F32)
        near = np.full(V["on"].shape, -1)
        near[V["on"]] = np.concatenate([((c[:, None] - P[None]) ** 2).sum(2).argmin(1) for c in np.array_split(q, max(1, len(q) // 20000))]) if len(q) else 0
        paint = [c for c in dict.fromkeys((skin, spot, mix(skin, spot, 0.5), second if luminance(second) > 0.05 else mix(second, skin, 0.45), "#FF5A36", "#2F8BFF", "#FFC531", "#19B38A", "#FF7DB4", "#7B3BFF")) if abs(luminance(c) - luminance(page)) > 0.03]
        first, rest = paint[:3], paint[3:]
        g.shuffle(rest)
        paint = first + rest[:4]
        pick = np.array([g.randrange(len(paint)) for _ in P] + [0])
        got = np.where(V["on"], pick[near], -1)
        e = R.cells(V["on"])
        R.put(d, "Head", e, "#141018", True)
        solid = V["w"] == 2
        for i, c in enumerate(paint):
            part = np.minimum(R.cells((got == i) & ~solid) + R.u * 0.45, e)
            dim = np.where(V["w"] == 1, V["v"] * 0.55, V["v"])
            R.cuts(d, "Head", dim, part, [0.20, 0.42, 0.66, 0.86], [mix(c, "#0B0618", 0.80), mix(c, "#1A0D38", 0.50), mix(c, "#1A0D38", 0.16), c, mix(c, "#FFFFFF", 0.50)])
        if solid.any():
            part = np.minimum(R.cells(solid) + R.u * 0.45, e)
            R.put(d, "Head", part, "#121016")
            R.put(d, "Head", np.minimum(V["lens"], part), "#F4F2EE")
    elif kind in ("spiral", "waves"):
        V = see(turn(TURN[view]))
        dark = luminance(page) < 0.22
        ink = max((skin, second, spot), key=lambda c: abs(luminance(c) - luminance(page)))
        if kind == "spiral":
            c = 0.0255
            x, y = R.X - at[0], R.Y - at[1] + 0.02 * size
            r = np.hypot(x, y)
            t = np.where(V["on"], np.where(V["w"] == 1, V["v"] * 0.5, V["v"]), 0.0 if dark else 1.0)
            t = np.where(V["w"] == 2, 0.0, np.clip((t - 0.16) / 0.66, 0, 1)) if V["on"].any() else t
            t = np.where(V["on"], np.maximum(t, 0.10 if dark else 0.0), 0.0 if dark else 1.0)
            t = R.blur(t, 0.005)
            much = np.clip(t if dark else 1 - t, 0, 1)
            k = r / c - np.arctan2(y, x) / math.tau
            line = c * (0.045 + 0.41 * much * wide ** 0.5 - np.abs(k - np.round(k)))
            R.put(d, "Line", np.minimum(line, min(1.06 * size, 0.97) * (1 if R.ay < 1.2 else 1.0) - r), ink)
        else:
            z = np.where(V["on"], np.clip((V["z"] + 0.75) / 1.45, 0, 1), 0.0)
            soft = R.blur(z, 0.10) / np.maximum(R.blur(V["on"].astype(float), 0.10), 0.3)
            z = R.blur(z, 0.007) * 0.52 + np.where(V["on"], np.clip(R.blur(z - soft, 0.007), -0.10, 0.10), 0) * 1.9      # the features stand out more than they do
            step, tall = 0.0235, 0.52 * (0.4 + 0.6 * wild)
            m = R.m
            ii = np.arange(0, R.nx, 2)
            xs = W / 2 + R.X[0, ii] * m
            rows = np.arange(-R.ay + 0.12, R.ay + tall, step)
            tint = ramp([ink, spot if abs(luminance(spot) - luminance(page)) > 0.08 else ink, ink], len(rows))
            noise = np.random.default_rng(seed)
            for y, c in zip(rows, tint):
                j = int(np.clip((y - tall * 0.42 - R.Y[0, 0]) / R.u, 0, R.ny - 1))
                q = z[j, ii]
                buzz = np.convolve(noise.standard_normal(len(ii) + 8), np.ones(9) / 9, "valid") * 0.007
                ys = H / 2 + (y - tall * q + buzz * (0.35 + (q > 0.05))) * m
                p = Path().M(xs[0], ys[0])
                for a, b in zip(xs[1:], ys[1:]):
                    p.L(float(a), float(b))
                under = Path().M(xs[0], ys[0])
                for a, b in zip(xs[1:], ys[1:]):
                    under.L(float(a), float(b))
                low = H / 2 + (y + 0.10) * m
                d.add("Waves", Shape(under.L(float(xs[-1]), low).L(float(xs[0]), low).Z(), fill=page))
                d.add("Waves", Shape(p, stroke=c, width=0.0062 * wide * m, join="round", cap="round"))
    else:
        V = see(turn(TURN[view] if kind != "janus" else {"front": 0.0, "quarter": 0.5, "side": 1.0}[view], 0.0 if kind == "janus" else 0.05))
        if kind == "aura":
            e = R.cells(V["on"])
            wideR = Ras(W, H, 150)                                                # these soft lines need no fine grid
            e = _moved(R, R.blur(e, 0.020), wideR.X, wideR.Y)
            c = 0.092 / max(0.45, wild) ** 0.5
            tint = [q for q in dict.fromkeys((spot, page, second, mix(skin, spot, 0.5), page)) if q != skin]
            n = int(math.hypot(R.ax, R.ay) * 1.7 / c) + 1
            for i in range(n, 0, -1):
                wideR.put(d, "Aura", e + i * c, mix(tint[i % len(tint)], page, min(0.55, 0.018 * i)), True)
        else:
            _behind(d, R, random.Random(seed), kind, cols, live)
        if kind == "balls":                                                   # the light of the whole face lies over that of the balls: else there is none to be seen
            solids, names = _head(*worn, alone=True)
            o = see_plain(solids, names)
            V["v"] = np.clip(V["v"] * 0.42 + 0.95 * o ** 1.25 * (0.55 + 0.6 * V["v"]), 0, 1.15)
        _paint(d, R, V, main, page, None, 9)
    if live:
        _moment(d)
    elif grit > 0.04:
        specks(d, R, rng, grit, 0.10 if kind in ("waves", "spiral") else 0.20)
    called = CALLED[kind]
    return d, _say("head_odd", called, f"{called} In {name}, Abstract 3D Portrait{' With Glasses' if glasses == 'clear' else ' With Sunglasses' if glasses else ''}, Surreal Modern Art Poster Graphic, Underground Street Art Print", [called, "Abstract Portrait", "Surreal Face Art"],
                   "A modelled head, taken apart and put together in another way.", WORDS[kind] + ["abstract", "portrait", "surreal", "head", "face", "sculpture", "3d", "man", "poster", "street art"], list(cols[1:]), page)
