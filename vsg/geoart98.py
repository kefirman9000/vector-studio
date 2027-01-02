"""Glass marbles before the psychedelic letterings of vsg/geoart92.py (own designs): what lies behind a marble is seen in it upside down,
bent and small, and it runs there as it does outside.
  grind_marbles - over thorny lettering, rings, whirls and rays whose colours run
  haze_marbles  - over the soft rainbow without a line
The still picture bends the outlines themselves; for a video the page is kept as a map of the round of colours, read anew through the glass."""
import contextvars
import math

import numpy as np
import pyclipper as pc
from PIL import Image

from . import anim, params, press, sway
from .core import Doc, Path, Shape, mix, polygon, subpaths
from .geoart import AND, SUB
from .geoart69 import _areas
from .geoart76 import _gone
from .geoart92 import grind_haze, phantom_grind
from .overprint import SC, _polys, _to_path, _union
from .overprint import _clip as _cut

TAU = math.tau
N = 480                                                                       # colours in the round
_KEPT = {}
DARK = "#07040F"


def _still(make, rng, W, H, room=1.0):
    """The design under the marbles as it stands before any time has passed."""
    def go():
        anim._T.set(None)
        anim.ROOM.set(room)
        anim.INSIDE.set(True)
        anim.QUICK.set(make is grind_haze)
        return make(rng, W, H)
    return contextvars.copy_context().run(go)


# what a user can choose (vsg/params.py: ball_kind, ball_move)
KINDS = {"auto": "Random", "glass": "Glass marbles", "mirror": "Mirror balls", "eye": "Eyeballs", "head": "Little heads", "diamond": "Clear diamonds", "dice": "Clear dice", "iced": "Blinged out dollar bills", "bubble": "Soap bubbles", "tint": "Colored glass", "gold": "Gold balls", "mixed": "All mixed up"}
MOVES = {"auto": "Random", "bounce": "DVD bounce", "float": "Hover round the logo", "orbit": "Orbit the logo (behind it and before it)", "orbit_up": "Orbit over the top and under it", "orbit_cross": "Two rings that cross, opposite ways", "cross": "Two big ones, orbits crossed like an X", "cross4": "Four big ones, orbits crossed like an X", "cross3": "Three big ones, orbits like an atom", "cross_many": "Two crossed orbits full of them, evenly spaced", "orbit_belts": "Belts above and below, opposite ways", "train": "A train round the logo", "circle": "Run round the border", "drift": "Drift across", "wave": "Ride a wave", "rise": "Rise up the sides", "fall": "Fall down the sides", "still": "Stand still"}
BOX = contextvars.ContextVar("vector_studio_word_box", default=None)          # where the word stands that they fly round: (x0, y0, x1, y1) from the middle of the page, in short sides of it; they keep clear of it
RINGS = ("orbit_up", "orbit_cross", "orbit_belts")
CROSS = ("cross", "cross4", "cross3", "cross_many")                                          # a few large ones, each on a leaning orbit of its own
MANY, SIZE = {"few": 0.45, "some": 1.0, "many": 1.9}, {"small": 0.68, "big": 1.4}


SYNCS = {"auto": "Each for itself", "together": "All at the same thing"}
LOOKS = {"auto": "Random", "jump": "Natural (jump to the next spot)", "glide": "Slow glide"}


def _cuts(own, n):
    """When an eye leaps, 0..1 of the loop: some looks last long, some are short."""
    import random
    g = random.Random(own)
    w = [g.choice([0.55, 0.8, 1.0, 1.3, 1.7]) for _ in range(n)]
    at, out = g.random() / n, []
    for q in w:
        out.append(at % 1.0)
        at += q / sum(w)
    return sorted(out)


def _leaps(own, period=1.0, late=0.0):
    """Eyes that leap: (the last thing looked at, the next one, how far on the way 0..1), numbers of things. They rest quite still on each, and
    are at the next within two or three pictures. late: seconds by which this eye is behind the others."""
    n, secs = anim.per_loop(period), anim.seconds()
    cut = _cuts(own, n)
    t = ((anim.t() or 0.0) - late / max(0.1, secs)) % 1.0
    i = max((q for q in range(n) if cut[q] <= t), default=-1)
    a = min(1.0, ((t - cut[i]) if i >= 0 else t + 1 - cut[-1]) * secs / 0.042)
    return (i - 1) % n, i % n, a


_SPOTS = {}


def _spots(own, n, far=0.32):
    """n places to look at, (sideways, down) within 0..1, each well away from the one before - the first from the last too. Now and then straight ahead."""
    import random
    key = (own, n, far)
    if key not in _SPOTS:
        if len(_SPOTS) > 4000:
            _SPOTS.clear()
        g, out = random.Random(f"s{own}"), []
        for j in range(n):
            best = None
            for _ in range(60):
                a, r = g.uniform(0, TAU), g.uniform(0.0, 0.15) if g.random() < 0.18 else g.uniform(0.65, 1.0)
                q = (r * math.cos(a), r * math.sin(a))
                near = min([math.dist(q, out[-1])] if out else [9], default=9)
                if j == n - 1 and n > 1:
                    near = min(near, math.dist(q, out[0]))
                if best is None or near > best[0]:
                    best = (near, q)
                if near > 2 * far:
                    break
            out.append(best[1])
        _SPOTS[key] = out
    return _SPOTS[key]


def _together():
    """Do all eyes look at the same thing at the same time?"""
    return params.get().eye_sync == "together"


def _aims():
    """Eyes that shoot at the logo look at it, most of the time."""
    p = params.get()
    return p.eye_aim == "logo" or p.bolt_top in ("balls", "web", "laser")


def _jumps(seed):
    """Do the eyes of this design leap?"""
    q = params.get().eye_look
    return q == "jump" or q != "glide" and seed % 5 != 0


class Glass:
    """The marbles: where they are, and what of the page is seen in them."""

    def __init__(o, rng, W, H, kind="glass"):
        o.W, o.H, o.m, o.kind, o.box = W, H, min(W, H), kind, BOX.get()
        w, h, v, ch, S = W / o.m, H / o.m, rng.uniform, rng.choice, lambda q: math.sin(TAU * q)
        ask, classic = params.get(), params.get().ball_move == "classic"
        many = size = 1.0
        o.crisp = ask.word_set >= 48                                          # (diamonds: cleargem.py)
        move = None
        if not classic:
            q = ask.ball_kind if ask.ball_kind in KINDS else "auto"
            if q != "auto":
                kind = q
            elif kind == "glass":                                             # marbles most of the time
                kind = ch(["glass"] * 6 + ["mirror", "eye", "bubble", "mixed", "mixed"])
            move = ask.ball_move if ask.ball_move in MOVES and ask.ball_move != "auto" else ch(["rise", "rise", "bounce", "float"] if kind == "bubble" else ["bounce"] * 3 + ["float"] * 3 + ["circle"] * 2 + ["rise", "fall"])
            many = MANY.get(ask.ball_many) or ch([0.6, 1.0, 1.0, 1.35])
            size = (SIZE.get(ask.ball_size) or ch([0.85, 1.0, 1.0, 1.15])) * min(4.0, max(0.15, ask.ball_scale))
            o.kind = kind
            params.note(ball_kind=kind, ball_move=move, ball_many="few" if many < 0.8 else "some" if many < 1.5 else "many")
        o.tints = None
        if kind in ("tint", "gold"):
            o.dress(kind, rng)
            kind = o.kinds[0]
        from . import picks
        if picks.one("liquid"):                                               # a colour picked for the balls
            q = picks.one("liquid")
            o.tints = [tuple(int(q[i:i + 2], 16) for i in (1, 3, 5))] * 64
        o.kinds = [ch(["glass", "glass", "mirror", "eye", "bubble"]) if kind == "mixed" else kind for _ in range(64)] if not classic else [kind] * 64
        o.turn = [(rng.random(), rng.random(), ch([-1, 1]), v(0, TAU)) for _ in range(64 if kind != "glass" or not classic else 0)]      # (eyes: how each looks about)
        if classic and kind == "bubble" or move in ("rise", "fall"):
            return o._rise(rng, w, h, many, size, -1 if move == "fall" else 1)
        if move in RINGS:
            o._rings(rng, w, h, many, size, move)
            return o._calm(rng)
        if move in CROSS:
            o._cross(rng, w, h, many, size, move)
            return o._calm(rng)
        if o.box is not None and not classic and move not in ("orbit", "float", "still"):      # whoever crosses the page does so behind the word
            o.deep = lambda t: [-1.0] * len(o.R)
        if move in ("orbit", "train"):
            o._round(rng, w, h, many, size, move == "orbit")
            return o._calm(rng) if move == "orbit" else None
        if move == "bounce":
            return o._bounce(rng, w, h, many, size)
        if move in ("drift", "wave"):
            return o._across(rng, w, h, many, size, move == "wave")
        if move == "circle" or not move and rng.random() < 0.45:                                               # they go round the page in a row, as a frame of the word
            o.how = "Circling"
            a, b = w / 2 - 0.070, h / 2 - 0.065
            P = [(math.copysign(abs(math.cos(q)) ** 0.5, math.cos(q)) * a, math.copysign(abs(math.sin(q)) ** 0.5, math.sin(q)) * b) for q in (TAU * i / 2000 for i in range(2001))]
            L = [0.0]
            for p, q in zip(P, P[1:]):
                L.append(L[-1] + math.dist(p, q))
            four = ch([[0.092, 0.050, 0.068], [0.098, 0.044, 0.044], [0.080, 0.056], [0.105, 0.040, 0.066, 0.040]])      # four times the same row: after a quarter of the way all looks as before
            four = [min(0.115, q * size * (0.85 if many > 1.5 else 1)) for q in four]
            free = L[-1] / 4 - 2 * sum(four)
            if many < 0.6:
                four = four[:max(1, len(four) // 2)]
            while free > len(four) * 0.13 / many:
                four = four + [ch([0.044, 0.054, 0.066]) * size]
                free = L[-1] / 4 - 2 * sum(four)
            f = min(1.0, (L[-1] / 4) / (2 * sum(four) + 0.014 * len(four)))
            four = [q * f for q in four]
            gap = (L[-1] / 4 - 2 * sum(four)) / len(four)
            at, x = [], 0.0
            for g in range(4):
                for q in four:
                    x += q + gap / 2
                    at.append((x, q))
                    x += q + gap / 2
            o.R, way, k = [q for _x, q in at], ch([-1, 1]), anim.per_loop(9)
            X, Y = [p[0] for p in P], [p[1] for p in P]

            def where(t):
                Q = [(x + way * t * k * L[-1] / 4) % L[-1] for x, _q in at]
                return list(zip(np.interp(Q, L, X).tolist(), np.interp(Q, L, Y).tolist()))
            o.where = where
            if not classic:                                                   # at the corners of the page they come closer to one another than along the way
                worst = 1.0
                for i in range(24):
                    D = where(i / 24 / k / 4)
                    worst = min([worst] + [math.dist(D[a], D[b]) / (o.R[a] + o.R[b] + 0.012) for a in range(len(D)) for b in (a - 1,)])
                o.R = [q * worst for q in o.R]
            return
        o.how, A = "Floating", []                                             # they float at the sides and in the corners; the middle stays free for the word
        k = anim.per_loop(6)
        for i in range(5000):
            big = 0.150 if i < 60 else 0.105 if i < 700 else 0.066
            r = v(0.60, 1.0) * big * size * (0.85 if many > 1.5 else 1)
            x, y = v(-w / 2 - 0.4 * r, w / 2 + 0.4 * r), v(-h / 2 - 0.4 * r, h / 2 + 0.4 * r)
            inner = (max(0.0, abs(x) - 0.55 * r) / (0.40 * w)) ** 4 + (max(0.0, abs(y) - 0.55 * r) / (0.355 * h)) ** 4
            if o.box is not None:                                             # (never at a letter, also when the word turns)
                inner = 2 if math.hypot(max(o.box[0] - x, 0, x - o.box[2]), max(o.box[1] - y, 0, y - o.box[3])) > r + 0.045 else 0
            if inner < 1 or any(math.hypot(x - a, y - b) < r + q + 0.050 for a, b, q, *_z in A):
                continue
            A.append((x, y, r, v(0, 1), ch([-1, 1]), v(0.010, 0.020)))
            if len(A) >= 17 * (w * h) ** 0.6 * many:
                break
        o.R = [q[2] for q in A]
        if move == "still":
            o.how = "Shining"
            o.where = lambda t: [q[:2] for q in A]
            return
        o.where = lambda t: [(x + e * S(k * t * g + c), y + e * S(k * t * g + c + 0.25)) for x, y, _r, c, g, e in A]

    def _reach(o, w, h):
        """Half the width and height of the word, from the middle of the page, with some room round it: it turns a little."""
        b = o.box or (-0.40 * w, -0.18 * h, 0.40 * w, 0.18 * h)
        return max(-b[0], b[2]) + 0.045, max(-b[1], b[3]) + 0.040

    @staticmethod
    def _off(x, y, r, bw, bh):
        """A place before the word, moved outwards from its middle until the ball there is clear of the letters."""
        q = ((abs(x) / (1.09 * (bw + r))) ** 8 + (abs(y) / (1.09 * (bh + r))) ** 8) ** 0.125
        return (x, y) if q >= 1 else (x / max(q, 0.05), y / max(q, 0.05))

    def _calm(o, rng):
        """Those on rings begin where the fewest of them are before the word: so it can be read in a picture."""
        if o.box is None:
            return
        x0, y0, x1, y1 = o.box
        where, grow, deep, best = o.where, o.grow, o.deep, None
        for i in range(36):
            t = i / 36
            bad = sum(max(0.0, min(x1, x + r * g) - max(x0, x - r * g)) * max(0.0, min(y1, y + r * g) - max(y0, y - r * g)) for (x, y), g, z, r in zip(where(t), grow(t), deep(t), o.R) if z > 0)
            for (x, y), g, z, r in zip(where(t), grow(t), deep(t), o.R):      # and where the most of them are to be seen
                e = r * g
                see = max(0.0, min(o.W / o.m / 2, x + e) - max(-o.W / o.m / 2, x - e)) * max(0.0, min(o.H / o.m / 2, y + e) - max(-o.H / o.m / 2, y - e))
                bad -= 0.3 * see if z > 0 or not (x0 < x < x1 and y0 < y < y1) else 0
            if best is None or bad < best[0] - 1e-6:
                best = bad, t
        s = best[1]
        o.where, o.grow, o.deep = lambda t: where(t + s), lambda t: grow(t + s), lambda t: deep(t + s)

    def _rings(o, rng, w, h, many, size, move):
        """Rings in the room round the logo, as true ones: what comes to the front is nearer, larger and passes before it, what goes round the back is hidden by it. Where they
        change from the one to the other they are beside the word, above or below it: they never go through a letter. Where there is room, they keep clear of it all the way."""
        o.how, k, at, way, eye = "Orbiting", anim.per_loop(9), rng.uniform(0, 1), rng.choice([-1, 1]), 2.3
        many = 0.6 if many < 0.6 else 1.0 if many < 1.6 else 1.5
        r = 0.066 * min(1.6, size) * (0.9 if many > 1.2 else 1.0)
        bw, bh = o._reach(w, h)
        r = min(r, max(0.042, 0.55 * max(0.5 * w - bw, 0.5 * h - bh)))        # (smaller ones where the word leaves little room)
        L = []                                                                # (middle, one half axis, the other: to the front, to the back, how deep, how many, which way)
        side, top = bw + 1.45 * r, bh + 1.45 * r                              # so far out they are clear of the letters
        if move == "orbit_up":                                                # to the front on one side of the word, and back behind it
            a, s = rng.uniform(0.10, 0.20) * rng.choice([-1, 1]), rng.choice([-1, 1])
            L.append(((0, 0), (a * 0.5 * h, max(0.5 * h - r, top)), (s * max(0.24 * w, side), 0.0), (s * 0.24 * w, 0.0), 0.5 * h, round(8 * many), way))
        elif move == "orbit_cross":                                           # the one comes to the front under the word, the other one above it
            for s in (1, -1):
                u, v = max(0.46 * w - 0.6 * r, side), 0.40 * h - 0.6 * r
                L.append(((0, 0), (u, s * 0.55 * v), (-s * 0.05 * w, s * max(top, 0.3 * h)), (s * 0.05 * w, s * 0.55 * v), 0.5 * min(1.0, math.hypot(u, v)), round(7 * many * max(1.0, max(w, h) ** 0.5)), s * way))
        else:
            high = 0.055 * h
            y = max(0.345 * h, min(top + 1.3 * high, 0.5 * h - 0.4 * r))
            for i in (-1, 1):
                L.append(((0, i * y), (0.5 * w - 0.9 * r, 0.02 * i * w), (0, high), (0, high), 0.5 * min(w, 1.2), round(6 * many * max(1.0, w ** 0.5)), way * i))
        A = [(ring, TAU * (i / ring[5] + at + 0.13 * j)) for j, ring in enumerate(L) for i in range(ring[5])]
        o.R = [r * (1.0, 0.80, 0.92)[i % 3] for i in range(len(A))]

        def place(t):
            out = []
            for ((mid, u, fore, back, deep, _n, go), q), size_ in zip(A, o.R):
                q += TAU * k * t * go
                z = math.sin(q)
                v, f = fore if z > 0 else back, eye / (eye - z * deep)
                x, y = (mid[0] + u[0] * math.cos(q) + v[0] * z) * f ** 0.6, (mid[1] + u[1] * math.cos(q) + v[1] * z) * f ** 0.6
                out.append((*(o._off(x, y, size_ * f ** 1.7, bw, bh) if z > 0 else (x, y)), f ** 1.7, z))
            return out
        o.where = lambda t: [q[:2] for q in place(t)]
        o.grow = lambda t: [q[2] for q in place(t)]
        o.deep = lambda t: [q[3] for q in place(t)]

    def _cross(o, rng, w, h, many, size, move):
        """Large ones on orbits that lean from corner to corner and cross behind the logo and before it. While the one passes before it the other is behind it; in the corners,
        clear of the letters, they change from back to front."""
        o.how, k, way, eye, deep = "Orbiting", anim.per_loop(7), rng.choice([-1, 1]), 2.3, 0.55
        bw, bh = o._reach(w, h)
        if move == "cross_many":
            return o._lanes(w, h, 8 if many < 0.6 else 12 if many < 1.6 else 16, size, way, eye, deep, max(0.5 * w - bw, 0.5 * h - bh))
        r = 0.150 * min(1.6, size) * {"cross": 1.0, "cross4": 0.80, "cross3": 0.86}[move] * (0.8 if many > 1.5 else 1.0)
        r = min(r, max(0.088 * min(1.0, size), max(0.5 * w - bw, 0.5 * h - bh) / 2.0))
        U, V = 0.5 * w - 1.04 * r, 0.5 * h - 1.06 * r
        L = []                                                                # (one half axis, the other, where on it they are)
        each = (2 if move == "cross4" else 1) * (2 if many > 1.5 else 1)
        for j, s in enumerate((1, -1)):
            a = 0.17 * min(w, h, 1.3) / math.hypot(U, V)
            L.append(((U, s * V), (-s * V * a, U * a), j * (0.5 if each > 1 else 1.0)))
        if move == "cross3":
            L = [(u, v, q * 2 / 3) for (u, v, _q), q in zip(L, (0, 1))] + [((U, 0.0), (0.0, max(0.62 * V, min(V, bh + 0.9 * r))), 4 / 3)]
        A = [(u, v, math.pi * (at + 2 * i / each)) for u, v, at in L for i in range(each)]
        o.R = [r] * len(A)

        def place(t):
            out = []
            for u, v, q in A:
                q += TAU * k * t * way
                z = math.sin(q)
                f = eye / (eye - z * deep)
                out.append(((u[0] * math.cos(q) + v[0] * z) * f ** 0.25, (u[1] * math.cos(q) + v[1] * z) * f ** 0.25, f ** 1.25, z))
            return out
        o.where = lambda t: [q[:2] for q in place(t)]
        o.grow = lambda t: [q[2] for q in place(t)]
        o.deep = lambda t: [q[3] for q in place(t)]
        o.trail = 0.34 / k                                                    # how long what they leave behind them is seen

    def _lanes(o, w, h, n, size, way, eye, deep, room):
        """Both orbits full: n on each, the same way apart as one sees it, and those of the one pass through the gaps of the other where the two cross."""
        r = min(0.076, 0.78 / n) * min(1.6, size) * min(1.0, max(w, h) ** 0.5 / 1.33) * (0.76 if h > 1.15 * w else 1.0)   # (on a tall page they fly one above the other)
        U, V = 0.5 * w - 1.04 * r, 0.5 * h - 1.06 * r
        a, q = 0.13 * min(w, h, 1.3) / math.hypot(U, V), np.linspace(0, TAU, 1441)
        z = np.sin(q)
        f = eye / (eye - z * deep)
        L = []
        for s in (1, -1):
            x, y = (U * np.cos(q) - s * V * a * z) * f ** 0.25, (s * V * np.cos(q) + U * a * z) * f ** 0.25
            far = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
            far /= far[-1]
            mid, back = (float(np.interp(0.0, x[i:j][::g], far[i:j][::g])) for i, j, g in ((0, 720, -1), (720, 1441, 1)))      # where the two cross, before the word and behind it
            e = 0.0
            for _ in range(40):                                               # half of them from the one to the other, in both: so each passes through a gap both times
                e += 0.5 - (back - mid + e * (1 - math.cos(TAU * (back - mid))) / 2)
            far = far + e * (1 - np.cos(TAU * (far - mid))) / 2
            L.append((x, y, far, mid))
        A = [(j, (i + 0.5 * j) / n) for j in (0, 1) for i in range(n)]
        o.R = [r] * len(A)
        turns = anim.per_loop(13)

        def place(t):
            out = []
            for j, at in A:
                x, y, far, mid = L[j]
                p = far[0] + (mid + at + way * turns * t - far[0]) % 1.0
                zz = math.sin(float(np.interp(p, far, q)))
                out.append((float(np.interp(p, far, x)), float(np.interp(p, far, y)), (eye / (eye - zz * deep)) ** 1.25, zz))
            return out
        o.where = lambda t: [q[:2] for q in place(t)]
        o.grow = lambda t: [q[2] for q in place(t)]
        o.deep = lambda t: [q[3] for q in place(t)]
        o.trail, o.full = 0.10 / turns, True

    def _round(o, rng, w, h, many, size, orbit):
        """They circle the logo: on an orbit that is seen from a little above, so that they pass behind it and before it, or one close behind the other like a train."""
        v, ch, way = rng.uniform, rng.choice, rng.choice([-1, 1])
        if orbit:
            o.how, k = "Orbiting", anim.per_loop(8)
            n = 4 if many < 0.6 else 6 if many < 1.0 else 7 if many < 1.2 else 9 if many < 1.6 else 12
            lean, a, b, at = v(0.05, 0.16) * ch([-1, 1]), 0.5 * w - 0.105 * min(1.3, size), 0.305 * h if h < 1.3 * w else 0.20 * h, v(0, 1)
            fore = b
            if o.box is not None:                                             # round the word, never through it: to the front it passes under the letters, and back behind them
                bw, bh = o._reach(w, h)
                size = min(size, max(0.48, 6.2 * max(0.5 * w - bw, 0.5 * h - bh)))
                r = min(0.088 * size, 0.075)
                a, fore, lean = max(a, bw + 1.45 * r), max(b, bh + 1.6 * r), 0.4 * lean
            P = [(a * math.cos(TAU * i / 720), b * math.sin(TAU * i / 720)) for i in range(721)]
            L = [0.0]
            for p, q in zip(P, P[1:]):
                L.append(L[-1] + math.dist(p, q))
            step = L[-1] / n
            o.R = [min(0.088 * size, 0.34 * step) * q for q in ([1.0, 0.72, 0.86, 0.66] * 4)[:n]]
            A = np.linspace(0, TAU, 721)
            turn = lambda t: [float(np.interp((i / n + at + way * k * t) % 1.0 * L[-1], L, A)) for i in range(n)]
            o.where = lambda t: [(a * math.cos(q), b * math.sin(q) + lean * a * math.cos(q)) for q in turn(t)]
            if o.box is not None:
                o.where = lambda t: [o._off(a * math.cos(q), fore * math.sin(q) + lean * a * math.cos(q), e * (1 + 0.34 * math.sin(q)), bw, bh) if math.sin(q) > 0 else (a * math.cos(q), b * math.sin(q) + lean * a * math.cos(q))
                                     for q, e in zip(turn(t), o.R)]
            o.grow = lambda t: [1.0 + 0.34 * math.sin(q) for q in turn(t)]    # (nearer: larger)
            o.deep = lambda t: [math.sin(q) for q in turn(t)]
            return
        o.how, k = "Circling", anim.per_loop(10)
        big = min(0.115, 0.088 * size)
        a, b = 0.5 * w - big - 0.025, 0.5 * h - big - 0.025
        P = [(math.copysign(abs(math.cos(q)) ** 0.8, math.cos(q)) * a, math.copysign(abs(math.sin(q)) ** 0.8, math.sin(q)) * b) for q in (TAU * i / 2000 for i in range(2001))]
        L = [0.0]
        for p, q in zip(P, P[1:]):
            L.append(L[-1] + math.dist(p, q))
        small, gap = 0.72 * big, 0.020
        n = max(3, int(L[-1] * (0.30 if many < 0.6 else 0.48 if many < 1.0 else 0.58 if many < 1.6 else 0.80) / (2 * small + gap)))      # so much of the way is taken: the rest is free
        o.R, at, x = [big] + [small] * (n - 1), [], 0.0
        for i, r in enumerate(o.R):
            x += (o.R[i - 1] + r + gap) if i else 0.0
            at.append(x)
        X, Y, at0 = [p[0] for p in P], [p[1] for p in P], v(0, L[-1])

        def where(t):
            Q = [(at0 + way * (t * k * L[-1] - z)) % L[-1] for z in at]
            return list(zip(np.interp(Q, L, X).tolist(), np.interp(Q, L, Y).tolist()))
        o.where = where
        worst = 1.0
        for i in range(60):                                                   # in the bends they come closer
            D = where(i / 60 / k)
            worst = min([worst] + [math.dist(D[q], D[q - 1]) / (o.R[q] + o.R[q - 1] + 0.010) for q in range(1, n)])
        o.R = [q * worst for q in o.R]

    def behind(o, t):
        """Which of them are behind the logo now."""
        return {i for i, q in enumerate(o.deep(t)) if q < (-0.05 if o.box is None else 0.0)} if getattr(o, "deep", None) else set()

    def dress(o, kind, rng):
        """Coloured glass, every ball in a colour of its own, or mirror balls of gold."""
        import colorsys
        o.kinds = ["mirror" if kind == "gold" else "glass"] * 64
        h = rng.random()
        from . import picks
        if picks.one("liquid"):
            return
        o.tints = [(255, 196, 70)] * 64 if kind == "gold" else [tuple(round(255 * q) for q in colorsys.hsv_to_rgb((h + i * 0.381966) % 1.0, 0.86, 1.0)) for i in range(64)]

    def dye(o, no):
        """What the ball number no does to a colour seen in it (rgb rows 0..255): nothing, or it takes its own."""
        if not getattr(o, "tints", None) or o.kinds[no % 64] in ("eye", "bubble", "head", "diamond", "dice", "iced"):
            return None
        c, gold = np.array(o.tints[no % 64], np.float32), o.kinds[no % 64] == "mirror"

        def go(C):
            L = 80 + 0.69 * (C @ np.array([0.30, 0.59, 0.11], np.float32))
            own = (C * 0.30 + L[..., None] * 0.70) * (0.12 * 255 + 0.88 * c) / 255 * 1.12
            return np.clip(own * 0.86 + c * (0.12 if gold else 0.20), 0, 255)
        return go

    def dyed(o, no, colour):
        go = o.dye(no)
        return "#%02X%02X%02X" % tuple(int(q) for q in go(np.array([[int(colour[i:i + 2], 16) for i in (1, 3, 5)]], np.float32))[0]) if go else colour

    def _across(o, rng, w, h, many, size, wave):
        """They drift across the page, in lanes, or one behind the other along a wave. All equally fast: none ever meets another."""
        v, k, way = rng.uniform, anim.per_loop(15), rng.choice([-1, 1])
        size, A = size * (0.85 if many > 1.5 else 1), []
        o.how = "Riding" if wave else "Drifting"
        if wave:
            r = [q * size for q in (0.105, 0.060, 0.082, 0.052)]
            n = max(3, round((w + 0.3) / (0.24 * size) * min(1.4, many ** 0.6)))
            R = [r[i % 4] * v(0.92, 1.0) for i in range(n)]
            span = max(w + 2.4 * max(R), sum(2 * q + 0.02 for q in R))
            free, x = (span - sum(2 * q for q in R)) / n, 0.0
            for q in R:
                A.append((x + q, 0.0, q, 0.0))
                x += 2 * q + free
            high, long, at = 0.5 * h - max(R) * 1.05, w / rng.choice([1.0, 1.5, 2.0]), v(0, 1)
        else:
            lanes = max(2, round(h / (0.235 * size)))
            span = w + 0.34 * max(1.0, size)
            for j in range(lanes):
                y, x = (j + 0.5) / lanes * h - h / 2, v(0, span)
                if abs(y) < 0.20 * h and h < 1.6 * w:                         # the word stays free
                    continue
                go = 0.0
                while True:
                    q = v(0.45, 0.88) * h / lanes / 2
                    gap = v(0.10, 0.42) / many
                    if go + 2 * q + 0.05 > span:
                        break
                    A.append(((x + go + q) % span, y, q, rng.random()))
                    go += 2 * q + gap
        o.R = [q[2] for q in A]
        if wave:
            def where(t):
                X = [(x + way * k * t * span) % span - span / 2 for x, *_q in A]
                return [(x, high * math.sin(TAU * (x / long + at))) for x in X]
            o.where = where
        else:
            o.where = lambda t: [((x + way * k * t * span) % span - span / 2, y + 0.010 * math.sin(TAU * (2 * k * t + c))) for x, y, _r, c in A]

    def _rise(o, rng, w, h, many=1.0, size=1.0, up=1):
        """Balls that climb (or sink) at both sides, all of one side equally fast: none ever meets another."""
        v, o.how, A, k = rng.uniform, "Rising" if up > 0 else "Falling", [], up * anim.per_loop(14)
        size = size * (0.85 if many > 1.5 else 1)
        tall = h + 0.34 * max(1.0, size)
        for i in range(6000):
            big = (0.145 if i < 80 else 0.095 if i < 900 else 0.055) * size
            r, side = v(0.55, 1.0) * big, rng.choice([-1, 1])
            deep = v(-0.3 * r, min(0.36, 0.17 * w + 0.02) if w > 1.2 else 0.16)
            x, y = side * (w / 2 - deep), v(0, tall)
            if any(math.hypot(x - a, min(abs(y - b), tall - abs(y - b))) < r + q + 0.034 for a, b, q, _c in A):
                continue
            A.append((x, y, r, rng.random()))
            if len(A) >= 26 * many:
                break
        o.R = [q[2] for q in A]
        o.where = lambda t: [(x + 0.012 * math.sin(TAU * (2 * k * t + c)), (y - k * t * tall) % tall - tall / 2) for x, y, _r, c in A]

    def _bounce(o, rng, w, h, many, size):
        """They fly about the whole page and bounce off its edges, like the logo of a player that waits. Everything about them is tried out
        first: only those stay whose ways never touch."""
        o.how, k = "Bouncing", anim.per_loop(11)
        st = np.random.default_rng(rng.getrandbits(32))
        T = np.linspace(0, 1, 260 * k + 1)[:-1]
        tri = lambda q: np.abs((q % 1.0) * 2 - 1) * 2 - 1                     # -1 .. 1 and back at a steady speed
        want, A, P = max(2, round(6.5 * (w * h / 1.78) ** 0.5 * many)), [], []
        for i in range(want * 5):
            big = 0.125 if i < 2 else 0.095 if i < want else 0.068 if i < 2 * want else 0.050
            r = big * float(st.uniform(0.75, 1.0)) * size * (0.8 if many > 1.5 else 1)
            n = 500
            kx, ky = k * st.integers(1, 3, n), k * st.integers(1, 3, n)
            a, b = st.random(n), st.random(n)
            X = tri(kx[:, None] * T + a[:, None]) * (w / 2 - r)
            Y = tri(ky[:, None] * T + b[:, None]) * (h / 2 - r)
            gap = np.full(n, 9.0)
            for (x, y), q in zip(P, A):
                gap = np.minimum(gap, np.hypot(X - x, Y - y).min(1) - r - q[4])
            good = np.nonzero((gap > 0.012) & ((kx != ky) | (np.abs((a - b) % 0.5 - 0.25) < 0.17)))[0]      # (not up and down one and the same line)
            if not len(good):
                continue
            j = int(good[0])
            A.append((int(kx[j]), int(ky[j]), float(a[j]), float(b[j]), r))
            P.append((X[j], Y[j]))
            if len(A) >= want:
                break
        o.R = [q[4] for q in A]
        o.where = lambda t: [(float(tri(np.float64(p * t + a))) * (w / 2 - r), float(tri(np.float64(q * t + b))) * (h / 2 - r)) for p, q, a, b, r in A]

    def follow(o, i, x, y, t):
        """Something moves about over the page, and all eyes watch it."""
        a, (p, q), k = o.fly if hasattr(o, "fly") else (o.turn[0][0], (1, 2), anim.per_loop(9))

        def at(fx, fy, x, y):
            dx, dy = (fx - x) / o.m, (fy - y) / o.m
            d = math.hypot(dx, dy) + 1e-9
            w = 0.60 * d / (d + 0.28)
            return w * dx / d, w * dy / d
        if _jumps(int(a * 1e6)):                                              # it leaps, and they all leap after it
            own, n = int(a * 1e9), anim.per_loop(1.05)
            p, q, f = _leaps(own, 1.05, 0.05 * o.turn[i % 64][0])
            S, C, L = _spots(own, n), _cuts(own, n), []
            for j in (p, q):                                                  # (seen from where the eye was as it leapt: in between it does not stir)
                bx, by = o.where(C[j])[i]
                L.append(at(o.W * (0.5 + 0.48 * S[j][0]), o.H * (0.5 + 0.46 * S[j][1]), o.W / 2 + bx * o.m, o.H / 2 + by * o.m))
            return L[0][0] + (L[1][0] - L[0][0]) * f, L[0][1] + (L[1][1] - L[0][1]) * f
        return at(o.W / 2 + 0.44 * o.W * math.sin(TAU * (k * p * t + a)), o.H / 2 + 0.42 * o.H * math.sin(TAU * (k * q * t + a * 1.7)), x, y)

    def gaze(o, i, x, y, t):
        """Where eye i looks: (sideways, down), as the sine of the angle."""
        if _together():
            return o.follow(i, x, y, t)
        a, b, g, c = o.turn[i % 64]
        if _jumps(int(o.turn[0][0] * 1e6)):
            own, n = int(a * 1e9), anim.per_loop(1.0)
            p, q, f = _leaps(own)
            S = _spots(own, n)
            L = []
            for j in (p, q):                                                  # between two leaps it does not stir, however its ball moves
                if _aims() and (own + j) % 5:                                 # somewhere on the word
                    bx, by = o.where(_cuts(own, n)[j])[i]
                    to = math.atan2(0.20 * o.H * S[j][1] - by * o.m, 0.30 * o.W * S[j][0] - bx * o.m)
                    L.append((0.46 * math.cos(to), 0.46 * math.sin(to)))
                elif (own + j) % 3 == 0:                                        # a look at the word, from where the ball was as it leapt
                    bx, by = o.where(_cuts(own, n)[j])[i]
                    to = math.atan2(-by, -bx)
                    L.append((0.46 * math.cos(to), 0.46 * math.sin(to)))
                else:
                    L.append((0.52 * S[j][0], 0.52 * S[j][1]))
            return L[0][0] + (L[1][0] - L[0][0]) * f, L[0][1] + (L[1][1] - L[0][1]) * f
        k = anim.per_loop(6)
        to = math.atan2(o.H / 2 - y, o.W / 2 - x)                             # at the word most of the time, and about it
        w = 0.40 + 0.10 * math.sin(TAU * (k * t + a))
        to += (0.30 if _aims() else 0.85) * math.sin(TAU * (k * t * g + b)) * (0.6 + 0.4 * math.sin(TAU * k * t + c))
        return w * math.cos(to), w * math.sin(to)

    def lens(o, x, y, r, kind=None):
        """How a ball shows the page: (the middle of what it shows, which way round, far from the middle at 0..1 of its radius)."""
        d, kind = np.linspace(0, 0.9995, 400), kind or o.kind
        if kind == "mirror":                                                # the whole page, small
            return (o.W / 2 + 0.45 * (x - o.W / 2), o.H / 2 + 0.45 * (y - o.H / 2)), 1.0, 0.52 * o.m * d / (1 - 0.72 * d * d) ** 0.8, d
        if kind == "bubble":                                                  # nearly as it is
            return (x, y), 1.0, r * (d - 0.16 * d ** 7), d
        return (x, y), -1.0, np.arcsin(d) * o.pull(r), d

    def now(o, t):
        """[(x, y, radius, number)] on the page."""
        if params.get().fx_bare == "balls":
            return []
        out = [(o.W / 2 + x * o.m, o.H / 2 + y * o.m, r * o.m, i) for i, ((x, y), r) in enumerate(zip(o.where(t), o.R if not getattr(o, "grow", None) else [r * q for r, q in zip(o.R, o.grow(t))]))]
        if getattr(o, "deep", None):
            z = o.deep(t)
            out.sort(key=lambda q: z[q[3]])                                   # the nearest last
        return [q for q in out if -q[2] < q[0] < o.W + q[2] and -q[2] < q[1] < o.H + q[2]]

    def tell(o, t, tilt=None, letters=None, on=True):
        """Say where the balls and the letters are, for whatever is laid on the picture (bolts.py)."""
        from . import bolts
        B = o.now(t or 0.0) if on else []
        if tilt:
            B = [(a, b, r * k, i) for x, y, r, i in B for a, b, k in [sway.lift(x, y, 0.03 * o.m + r, *tilt, o.W, o.H)]]
        E = {}                                                                # the eyes: (their pupil, a place straight before them on the page), or None: at you
        for x, y, r, i in B:                                                  # (as they are drawn: turned with the page)
            if o.kinds[i % 64] == "eye":
                gx, gy = o.gaze(i, x, y, t or 0.0)
                n = math.hypot(gx, gy)
                a, b = (x + gx * r, y + gy * r), (x + gx * r + gx / max(n, 1e-6) * o.m * 0.2, y + gy * r + gy / max(n, 1e-6) * o.m * 0.2)
                E[i] = (*a, *b) if n > 0.12 else None
        bolts.tell(o.W, o.H, B, letters, E)

    def pull(o, r):
        """How wide the glass sees: a place at the angle a in it shows what is a * pull away from its middle."""
        return 0.95 * r + 0.13 * o.m


def _clip(a, b, how):
    """As in vsg/overprint.py, but crumbs of nothing are no reason to stop."""
    a = [q for q in a if len(q) > 2 and abs(pc.Area(q)) > 2]
    return _cut(a, b, how) if a and b else a if how == SUB else []


# ---------------------------------------------------------------- the still picture: flat shapes
def _disc(x, y, r, n=140):
    return _polys([[(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n)]])


def _dense(r, step):
    out = []
    for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
        n = max(1, math.ceil(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out


def _through(G, x, y, r, lens, step):
    """The polygons G as the ball at (x, y) shows them."""
    (cx, cy), way, F, D = lens
    G = _clip(G, _disc(cx, cy, F[-1] * 0.985, 90), AND) if G else []
    if not G:
        return []
    P, far = [], [0]
    for q in G:
        P += q
        far.append(len(P))
    P, far = np.array(P, float), np.array(far)
    nxt = np.arange(1, len(P) + 1)
    nxt[far[1:] - 1] = far[:-1]
    go = P[nxt] - P                                                           # as in _dense, all at once
    n = np.maximum(1, np.ceil(np.hypot(go[:, 0], go[:, 1]) / (step * SC))).astype(np.int64)
    ends = np.concatenate([[0], np.cumsum(n)])
    i, n_ = np.arange(ends[-1]) - np.repeat(ends[:-1], n), np.repeat(n, n)
    a, b = ((np.repeat(P[:, w], n) + np.repeat(go[:, w], n) * i / n_) / SC - c for w, c in ((0, cx), (1, cy)))
    d = np.hypot(a, b) + 1e-9
    k = way * r * np.interp(d, F, D) / d
    Q = list(zip(((x + a * k) * SC).astype(np.int64).tolist(), ((y + b * k) * SC).astype(np.int64).tolist()))
    out = [Q[u:v] for u, v in zip(ends[far[:-1]].tolist(), ends[far[1:]].tolist())]
    return pc.CleanPolygons(out, 0.0006 * r * SC + 2)


def _eye_at(gx, gy, q, a):
    """The place on an eye (1 = its radius) at the angle q from where it looks, in the direction a round that."""
    gz = math.sqrt(1 - gx * gx - gy * gy)
    n = math.hypot(gx, gy) + 1e-9
    e, f = (-gy / n, gx / n), (gx * gz / n, gy * gz / n)                      # two directions across the look
    c, s_ = math.cos(q), math.sin(q)
    return gx * c + s_ * (math.cos(a) * e[0] + math.sin(a) * f[0]), gy * c + s_ * (math.cos(a) * e[1] + math.sin(a) * f[1])


IRIS, PUPIL = 0.62, 0.27                                                      # angles


def _veins(turn):
    """Red threads that run over an eye towards the iris: [[(angle from the look, direction)]]."""
    import random
    g, out = random.Random(turn[3]), []
    for i in range(9):
        a, q, L = TAU * (i + g.uniform(-0.3, 0.3)) / 9, 1.75, []
        end = g.uniform(0.80, 1.10)
        while q > end:
            L.append((q, a))
            q -= 0.09
            a += g.uniform(-0.10, 0.10)
            if len(L) == 4:
                b, p, M = a + g.choice([-0.12, 0.12]), q, [(q, a)]
                for _ in range(4):
                    p -= 0.09
                    b += (b - a) * 0.5 + g.uniform(-0.03, 0.03)
                    M.append((p, b))
                out.append(M)
        out.append(L)
    return out


def _mark(doc, G, col):
    G = [q for q in G if len(q) > 2 and abs(pc.Area(q)) > 30] if G else []
    if G:
        doc.add("Glass", Shape(_to_path(G), fill=col, evenodd=True))


SHEEN = 0.42                                                          # how white the window mirrored in a marble is


def _shines(x, y, r):
    """The window mirrored in a marble, and the small light opposite: [(outline, how white)]."""
    arc = lambda lo, hi, a0, a1: [(x + r * lo * math.cos(a0 + (a1 - a0) * i / 14), y + r * lo * math.sin(a0 + (a1 - a0) * i / 14)) for i in range(15)] + [(x + r * hi * math.cos(a1 - (a1 - a0) * i / 14), y + r * hi * math.sin(a1 - (a1 - a0) * i / 14)) for i in range(15)]
    return [(arc(0.70, 0.86, -2.62, -2.02), 1.0), (arc(0.70, 0.86, -1.94, -1.72), 1.0), ([(x + r * (0.50 + 0.07 * math.cos(TAU * i / 30)), y + r * (0.56 + 0.07 * math.sin(TAU * i / 30))) for i in range(30)], 0.75)]


def _flat(doc, parts, B, glass, bare, soft, seen_soft=None):
    """doc: the page. parts: [(polygons, colour)] as they lie on it, the lowest first; bare: the page under them; soft: a page of one smooth gradient."""
    m, W, H = glass.m, glass.W, glass.H
    page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
    doc.layer("Glass")
    shade = lambda c, k: mix(DARK, c, k)
    zones, dark = (5, 6) if soft else (4, 4)
    all_zones = zones
    small = parts
    if not soft and any(glass.kinds[no % 64] == "mirror" for _x, _y, _r, no in B):                                   # a whole page in every ball: fine corners and fine steps of colour are not seen there
        small = few = []
        for G, c in parts:
            G = [q for q in pc.CleanPolygons(G, 0.0022 * m * SC) if len(q) > 2 and abs(pc.Area(q)) > (0.004 * m * SC) ** 2]
            if few and sum(abs(int(c[i:i + 2], 16) - int(few[-1][1][i:i + 2], 16)) for i in (1, 3, 5)) < 40:
                few[-1][0].extend(G)
            elif G:
                few.append([list(G), c])
        small = [(_union(G), c) for G, c in few]
    low = parts[::3] if soft else parts                                       # (in a shadow every other step is enough)
    for i in range(dark if getattr(glass, "shadows", True) else 0):                                                     # the shadows they throw, darker towards the middle: discs inside one another, with the page in them
        D = _clip(_union([q for x, y, r, _n in B for q in _disc(x + 0.14 * r, y + 0.30 * r, r * (1.28 - 0.32 * i / dark))]), page, AND)
        k = 1 - (0.14 if set(glass.kinds) == {"bubble"} else 0.40) * (i + 1) / dark
        _mark(doc, D, shade(bare, k))
        for G, c in low:
            _mark(doc, _clip(G, D, AND), shade(c, k))
    glass_page = None
    for x, y, r, no in B:
        kind = glass.kinds[no % 64]
        zones, few = (3, small) if kind == "mirror" else (all_zones, parts)
        shade = lambda c, k, no=no: mix(DARK, glass.dyed(no, c), k)
        if kind == "eye":
            _eye(doc, parts, x, y, r, no, glass, bare, soft, seen_soft, page)
            continue
        if kind in ("diamond", "dice", "iced"):
            from . import cleargem, orbs
            from .export import render
            if glass_page is None:
                glass_page = orbs.about(np.asarray(render(doc, 108).convert("RGB")), 108 / max(W, H))
            inside = 1.2 * r < x < W - 1.2 * r and 1.2 * r < y < H - 1.2 * r
            for R, c in cleargem.ball(x, y, r, kind, glass, no, 0.0, glass_page):
                if inside:                                                    # as it is, with all its fine print
                    p = Path()
                    for q in R:
                        p.M(*q[0])
                        for e in q[1:]:
                            p.L(*e)
                        p.Z()
                    doc.layer("Glass").append(Shape(p, fill=c, evenodd=len(R) > 1))
                    continue
                _mark(doc, _clip(_polys(R), page, AND), c)
            continue
        if kind == "head":
            from . import headball
            for R, c in headball.pieces(x, y, r, glass.gaze(no, x, y, 0.0), *headball.of(glass, no), False, no):
                _mark(doc, _clip(_polys(R), page, AND), c)
            continue
        lens = glass.lens(x, y, r, kind)
        (lx, ly), far = lens[0], float(lens[2][-1])
        if soft:
            under, seen = seen_soft(x, y, r, lens)
        else:
            under, seen = bare, []
            for G, c in few:                                                  # past the edge of the page it goes on as in a mirror
                G = list(G)
                for on, at in ((lx - far < 0, (0, 0.0)), (lx + far > W, (0, W)), (ly - far < 0, (1, 0.0)), (ly + far > H, (1, H))):
                    if on:
                        ax, e = at[0], int(2 * at[1] * SC)
                        G = G + [[(e - a, b) if ax == 0 else (a, e - b) for a, b in q][::-1] for q in _clip(G, _disc(*((2 * at[1] - lx, ly) if ax == 0 else (lx, 2 * at[1] - ly)), far * 1.02, 40), AND)]
                seen.append((_through(G, x, y, r, lens, (0.022 if kind == "mirror" else 0.012) * m), c))
        for i in range(zones):                                                # the glass: dark at its rim, clear in the middle
            f = 1 - 0.44 * (i / zones) ** 1.3
            k = 0.52 + 0.48 * ((i + 1) / zones) ** 0.8
            if kind == "bubble":                                        # clear, with a skin that shines in all colours at its rim
                film, on = FILM[(i + no) % len(FILM)], 0.62 * (1 - i / zones) ** 1.6 + 0.05
                shade = lambda c, _k, film=film, on=on: mix(c, film, on)
            D = _clip(_disc(x, y, r * f), page, AND)
            _mark(doc, D, shade(under, k))
            for G, c in seen:
                _mark(doc, _clip(G, D, AND), shade(c, k))
        D = _clip(_clip(_disc(x, y, r * 1.002), _disc(x, y, r - (0.0014 if kind == "bubble" else 0.0024) * m), SUB), page, AND)
        if kind == "bubble":
            _mark(doc, D, "#FFFFFF")
        else:                                                                 # no black line: the glass only gets a little deeper there, in its own colours
            _mark(doc, D, shade(under, 0.40))
            for G, c in (seen[::3] if soft else seen):
                _mark(doc, _clip(G, D, AND), shade(c, 0.40))
        for P, white in _shines(x, y, r):
            D, k = _clip(_polys([P]), page, AND), 0.80                        # a pale sheen: what is seen in the glass shows through it
            _mark(doc, D, mix(shade(under, k), "#FFFFFF", SHEEN * white))
            for G, c in (seen[::3] if soft else seen):
                _mark(doc, _clip(G, D, AND), mix(shade(c, k), "#FFFFFF", SHEEN * white))


FILM = ["#FF8AE0", "#8AE8FF", "#FFF08A", "#9AFFB8", "#B8A0FF"]


def _eye(doc, parts, x, y, r, no, glass, bare, soft, seen_soft, page):
    """An eyeball that shows the page in its iris."""
    m = glass.m
    gx, gy = glass.gaze(no, x, y, 0.0)
    to = lambda q, a: tuple(z + r * e for z, e in zip((x, y), _eye_at(gx, gy, q, a)))
    ball = _clip(_disc(x, y, r), page, AND)
    if not ball:
        return
    for i in range(14):                                                       # white, darker towards the lower right
        f = i / 13
        _mark(doc, _clip(_clip(_disc(x - 0.26 * r * f, y - 0.30 * r * f, r * (1.0 - 0.72 * f)), ball, AND), page, AND), mix("#8A5A78", "#FFFDF6", f ** 0.55))
    for L in _veins(glass.turn[no % 64]):
        P = [to(*q) for q in L if math.cos(q[0]) * math.sqrt(1 - gx * gx - gy * gy) - math.sin(q[0]) * math.sin(q[1]) * math.hypot(gx, gy) > 0.12]
        if len(P) < 3:
            continue
        side = []
        for i, (a, b) in enumerate(P):
            (p, q), (u, w) = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
            n, wd = math.hypot(u - p, w - q) + 1e-9, 0.013 * r * (1 - 0.8 * i / len(P))
            side.append(((a - (w - q) / n * wd, b + (u - p) / n * wd), (a + (w - q) / n * wd, b - (u - p) / n * wd)))
        _mark(doc, _clip(_union(_polys([[q[0] for q in side] + [q[1] for q in side][::-1]])), ball, AND), "#D8364A")
    rim = lambda q: _clip(_polys([[to(q, TAU * i / 90) for i in range(90)]]), ball, AND)
    _mark(doc, rim(IRIS * 1.07), mix(DARK, bare, 0.28))
    cx, cy = x + gx * r, y + gy * r
    e = r * math.sin(IRIS)                                                    # the iris is a small marble of its own, over the page round the eye
    lens = Glass.lens(glass, cx, cy, e, "glass")
    if soft:
        under, seen = seen_soft(cx, cy, e, lens)
    else:
        under, seen = bare, [(_through(list(G), cx, cy, e, lens, 0.012 * m), c) for G, c in parts]
    for i in range(3):
        D, k = rim(IRIS * (1 - 0.16 * i)), 0.62 + 0.19 * i
        _mark(doc, D, mix(DARK, under, k))
        for G, c in seen:
            _mark(doc, _clip(G, D, AND), mix(DARK, c, k))
    _mark(doc, rim(PUPIL), "#050308")
    for P, white in _shines(x, y, r)[:2]:
        _mark(doc, _clip(_polys([P]), page, AND), "#FFFFFF")


# ---------------------------------------------------------------- moving pictures
def _map(doc, w, h):
    """Every pixel's place in the round of colours (N: none, the bare page)."""
    from . import raster_cairo
    from .export import render
    code = lambda n: "#%02X%02X%02X" % (n >> 8, n & 255, 0)
    flat = Doc(doc.width, doc.height, code(N))
    for name, L in doc.layers:
        flat.layer(name).extend(Shape(q.path, code(int(round(q.fill.at)) % N) if hasattr(q.fill, "at") else code(N), None, 0, evenodd=q.evenodd) for q in L)
    if raster_cairo.cairo is None:
        a = np.asarray(render(flat, max(w, h), supersample=1).convert("RGB").resize((w, h), Image.NEAREST))
    else:
        cairo = raster_cairo.cairo
        S = cairo.ImageSurface(cairo.FORMAT_RGB24, w, h)
        ctx = cairo.Context(S)
        ctx.set_antialias(cairo.ANTIALIAS_NONE)
        ctx.set_source_rgb(*raster_cairo._rgb(flat.background))
        ctx.paint()
        ctx.scale(w / doc.width, h / doc.height)
        ctx.set_tolerance(0.2)
        for _n, L in flat.layers:
            for q in L:
                ctx.set_source_rgb(*raster_cairo._rgb(q.fill))
                ctx.new_path()
                raster_cairo._trace(ctx, q.path.cmds)
                ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD if q.evenodd else cairo.FILL_RULE_WINDING)
                ctx.fill()
        S.flush()
        a = np.ndarray((h, w, 4), np.uint8, bytes(S.get_data()), 0, (S.get_stride(), 4, 1))[..., 2::-1]
    return np.minimum(a[..., 0].astype(np.int32) * 256 + a[..., 1], N).astype(np.uint16)


def lay_balls(out, B, over, glass, s, fetch, now=0.0):
    """Lay the glass balls on a finished picture (h x w x 3, numbers with a point, changed in place). B: where their shadows fall; over: where they
    are; s: pixels to a length of the page; fetch(x, y): the colours of the page at those pixels, as seen through the glass."""
    cv = anim.opencv()
    fh, fw = out.shape[:2]
    ink = np.array([int(DARK[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    for part, (x, y, r, no) in [(0, q) for q in B] + [(1, q) for q in over]:         # first all shadows, then the glass
        x, y, r, kind = x * s, y * s, r * s, glass.kinds[no % 64]
        x0, x1, y0, y1 = max(0, int(x - 1.5 * r)), min(fw, int(x + 1.7 * r) + 1), max(0, int(y - 1.4 * r)), min(fh, int(y + 1.9 * r) + 1)
        if x0 >= x1 or y0 >= y1:
            continue
        a, b = np.meshgrid((np.arange(x0, x1, dtype=np.float32) + 0.5 - x) / r, (np.arange(y0, y1, dtype=np.float32) + 0.5 - y) / r)
        sub = out[y0:y1, x0:x1]
        if part == 0:
            d = np.hypot(a - 0.14, b - 0.30)                                      # its shadow, and the light it gathers in it
            q = np.clip((1.34 - d) / 0.62, 0, 1)
            q = (0.16 if kind == "bubble" else 0.46) * q * q * (3 - 2 * q)
            sub += (ink - sub) * q[..., None]
            g = np.clip(1 - np.hypot(a - 0.20, b - 0.86) / 0.60, 0, 1) ** 2 * (0.30 if kind == "glass" else 0.0)
            sub += (255 - sub) * g[..., None]
            continue
        if kind in ("diamond", "dice", "iced") and cv is not None:
            from . import cleargem, orbs
            z = 72 / min(fw, fh)
            seen = orbs.about(cv.resize(np.clip(out, 0, 255).astype(np.uint8), (max(1, round(fw * z)), max(1, round(fh * z))), interpolation=cv.INTER_AREA), z * s)
            img = np.ascontiguousarray(np.clip(sub + 0.5, 0, 255).astype(np.uint8))
            for R, c in cleargem.ball(x / s, y / s, r / s, kind, glass, no, now, seen, True):
                cv.fillPoly(img, [np.round((q * s - (x0, y0) - 0.5) * 16).astype(np.int32) for q in R], tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)), cv.LINE_AA, 4)
            sub[:] = img
            continue
        if kind == "head":
            from . import headball
            headball.lay(sub, x - x0, y - y0, r, glass.gaze(no, x / s, y / s, now), *headball.of(glass, no), no, now)
            continue
        d = np.hypot(a, b)
        cover = np.clip((1 - d) * r + 0.5, 0, 1)
        on = cover > 0
        if not on.any():
            continue
        A, B_, D = a[on], b[on], np.minimum(d[on], 0.9995)
        if kind == "eye":                                                     # turned towards what it looks at: how far each place is from there
            lx, ly = glass.gaze(no, x / s, y / s, now)
            lz = math.sqrt(1 - lx * lx - ly * ly)
            Z = np.sqrt(1 - D * D)
            ang = np.arccos(np.clip(A * lx + B_ * ly + Z * lz, -1, 1))
            f = np.minimum(ang / IRIS, 1.0)
            u, w_ = A - lx, B_ - ly
            nn = np.hypot(u, w_) + 1e-6
            k = -np.arcsin(np.minimum(f, 0.9995)) * glass.pull(r / s * math.sin(IRIS)) * s / nn
            gx, gy = x + lx * r + u * k, y + ly * r + w_ * k
        else:
            (cx, cy), way, far, at = glass.lens(x / s, y / s, r / s, kind)
            k = way * s * np.interp(D, at, far) / np.maximum(D, 1e-5)
            gx, gy = cx * s + A * k, cy * s + B_ * k
        # past the edge of the page it goes on as in a mirror
        fold = lambda q, n: np.abs((q + n) % (2 * n) - n)
        gx, gy = fold(gx, fw - 1.0), fold(gy, fh - 1.0)
        C = fetch(gx, gy)
        go = glass.dye(no)
        if go:
            C = go(C)
        lit = 1 - 0.44 * np.clip((D - 0.62) / 0.38, 0, 1) ** 1.8 - 0.12 * np.clip(-(A * 0.5 + B_ * 0.8), 0, 1)
        if kind == "bubble":
            an = np.arctan2(B_, A)
            q = (D * 1.6 + 0.16 * np.sin(2 * an + glass.turn[no % 64][3]) + 0.10 * np.sin(3 * an - TAU * anim.per_loop(5) * now) + no * 0.37) % 1.0 * 5
            i = q.astype(int) % 5
            film = np.array([[int(c[j:j + 2], 16) for j in (1, 3, 5)] for c in FILM], np.float32)
            film = film[i] + (film[(i + 1) % 5] - film[i]) * (q - np.floor(q))[..., None]
            C = C + (film - C) * (0.07 + 0.72 * D ** 5)[..., None]
        elif kind == "eye":
            base = np.clip(np.hypot(A + 0.30, B_ + 0.36) / 1.40, 0, 1)
            W_ = np.array([255, 253, 246], np.float32) + (np.array([120, 74, 104], np.float32) - np.array([255, 253, 246], np.float32)) * (base ** 2.4)[..., None]
            if cv is not None:                                                # its threads turn with it: read by angle and direction
                kept = glass.__dict__.setdefault("threads", {})
                if no not in kept:
                    T = np.zeros((512, 1024), np.uint8)
                    for L in _veins(glass.turn[no % 64]):
                        for off_ in (-1024, 0, 1024):
                            Q = np.array([[b_ / TAU * 1024 + off_, a_ / 2.0 * 512] for a_, b_ in L])
                            for z_, (p_, q_) in enumerate(zip(Q, Q[1:])):
                                cv.line(T, tuple(int(v_ * 16) for v_ in p_), tuple(int(v_ * 16) for v_ in q_), 255, max(1, 4 - z_ // 2), cv.LINE_AA, 4)
                    kept[no] = T
                n = math.hypot(lx, ly) + 1e-9
                e1 = (A * -ly + B_ * lx) / n
                e2 = (A * lx * lz + B_ * ly * lz) / n - Z * n
                an = np.arctan2(e2, e1) % TAU
                v_ = cv.remap(kept[no], (an / TAU * 1023)[None].astype(np.float32), (ang / 2.0 * 511)[None].astype(np.float32), cv.INTER_LINEAR)[0] / 255.0 if len(an) < 32000 else \
                    kept[no][np.minimum(ang / 2.0 * 511, 511).astype(int), (an / TAU * 1023).astype(int)] / 255.0
                W_ = W_ + (np.array([216, 40, 60], np.float32) - W_) * (0.85 * v_)[..., None]
            e = 1.4 / r
            C = ink + (C - ink) * (1.0 - 0.45 * np.clip((ang / IRIS - 0.45) / 0.55, 0, 1) ** 1.5)[..., None]
            C = C * np.clip((ang - PUPIL) / e, 0, 1)[..., None]
            rim = np.clip((IRIS * 1.07 - ang) / e, 0, 1)
            C = C + (ink - C) * (0.72 * np.clip((ang - IRIS) / e + 0.5, 0, 1))[..., None]
            C = W_ + (C - W_) * rim[..., None]
            lit = 1 - 0.30 * np.clip((D - 0.80) / 0.20, 0, 1) ** 2
        elif kind == "mirror":                                                # chrome: deep at its rim, bright from above
            lit = 1.06 - 0.62 * np.clip((D - 0.70) / 0.30, 0, 1) ** 2 - 0.16 * np.clip(B_, 0, 1)
        if kind != "bubble":
            C = ink + (C - ink) * lit[..., None]
        white = (0.0 if kind == "eye" else 0.42) * np.clip((A * 0.45 + B_ * 0.75) * D - 0.42, 0, 1) * 1.6 + 0.10 * np.clip(-(A * 0.55 + B_ * 0.8) - 0.2, 0, 1)
        an = np.arctan2(B_, A)
        e = 1.6 / r
        for lo, hi, a0, a1, w_ in ((0.70, 0.86, -2.62, -2.02, 1.0), (0.70, 0.86, -1.94, -1.72, 1.0)):
            w_ = 0.66 if kind == "eye" else SHEEN * (0.45 + 0.85 * np.clip((D - lo) / (hi - lo), 0, 1))      # (a sheen, brighter towards the rim)
            white = np.maximum(white, w_ * np.clip(np.minimum(D - lo, hi - D) / e, 0, 1) * np.clip(np.minimum(an - a0, a1 - an) * D / e, 0, 1))
        if kind != "eye":
            white = np.maximum(white, 0.75 * SHEEN * np.clip((0.07 - np.hypot(A - 0.50, B_ - 0.56)) / e, 0, 1))
        C = C + (255 - C) * np.clip(white, 0, 1)[..., None]
        edge = np.clip((D - 1) * r / (0.0026 * min(fw, fh)) + 1, 0, 1)
        C = C + ((255 if kind == "bubble" else ink) - C) * ((0.35 if kind == "bubble" else 0.22) * edge)[..., None]
        c = cover[on][..., None]
        sub[on] = sub[on] * (1 - c) + C * c


def _paint(key, F, ring, bare, B, glass, gone, w, h, under=None, tilt=None, now=0.0):
    """The page with its marbles, w x h pixels. F: the design (hard edges: a Doc; soft: a field of rounds, its offset and its cell)."""
    from .export import render
    soft = isinstance(F, tuple)
    cv = anim.opencv()
    z = 1.0 if soft else max(1.0, min(2.0, (3840 if tilt else 3000) / max(w, h)))                 # hard edges are drawn larger and shrunk
    fw, fh = round(w * z), round(h * z)
    lut = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in ring], np.float32)
    s = fw / glass.W
    bw, bh = (round(under.width * s), round(under.height * s)) if tilt else (fw, fh)      # (a page to be turned is larger than the picture)
    kk = (key, fw, fh)
    if _KEPT.get("map", (None,))[0] != kk:
        if soft:
            A, off, cell = F
            x0 = off + 0.5
            _KEPT["map"] = kk, np.asarray(Image.fromarray(A.astype(np.float32), "F").resize((bw, bh), Image.BICUBIC, (x0, x0, x0 + (under.width if tilt else glass.W) / cell, x0 + (under.height if tilt else glass.H) / cell)))
        else:
            _KEPT["map"] = kk, _map(F, bw, bh)
    P = _KEPT["map"][1]
    if tilt:                                                                  # the page is being turned: its letters stand on it
        if _KEPT.get("stand", (None,))[0] != kk:
            mask = None
            if not soft:
                d = Doc(under.width, under.height, "#000000")
                d.layer("Letters").append(Shape(under.letters, "#FFFFFF", None, 0, evenodd=True))
                mask = np.asarray(render(d, max(P.shape)).convert("L").resize(P.shape[::-1])) * (params.get().fx_bare != "logo")
            _KEPT["stand"] = kk, sway.Page(P, mask, fw, fh)
        P = _KEPT["stand"][1].frame(*tilt, N, N + 1)
    if soft:
        k = 8
        t = np.arange(N * k) / k
        i = t.astype(int)
        fine = lut[i] + (np.roll(lut, -1, 0)[i] - lut[i]) * (t - i)[:, None]
        look = lambda q: fine[np.floor((q - gone) * len(fine)).astype(np.int64) % len(fine)]
    else:
        fine = np.concatenate([np.roll(lut, int(round(gone * N)) % N, 0), [[int(bare[i:i + 2], 16) for i in (1, 3, 5)]]]).astype(np.float32)
        if tilt:                                                              # and the colours once more for the sides of the letters: darker
            fine = np.concatenate([fine, fine[:N] * 0.50]).astype(np.float32)
        look = lambda q: fine[q]
    out = look(P)
    over = [(a, b, r * k, i) for x, y, r, i in B for a, b, k in [sway.lift(x, y, 0.03 * glass.m + r, *tilt, glass.W, glass.H)]] if tilt else B
    B = [(a, b, r * k, i) for x, y, r, i in B for a, b, k in [sway.lift(x, y, 0, *tilt, glass.W, glass.H)]] if tilt else B      # (where their shadows fall)
    def fetch(gx, gy):
        if soft:
            return look(cv.remap(P, gx[None].astype(np.float32), gy[None].astype(np.float32), cv.INTER_LINEAR)[0] if cv is not None and len(gx) < 32000 else _read(P, gx, gy))
        return look(P[gy.astype(np.int32), gx.astype(np.int32)])
    lay_balls(out, B, over, glass, s, fetch, now)
    if soft:                                                                  # what stands between two levels is spread evenly
        yy, xx = np.mgrid[0:fh, 0:fw]
        out = out + ((xx * 0.7548776662 + yy * 0.5698402910) % 1.0).astype(np.float32)[..., None] - 0.5
    img = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    if (fw, fh) != (w, h):
        img = cv.resize(img, (w, h), interpolation=cv.INTER_AREA) if cv is not None else np.asarray(Image.fromarray(img).resize((w, h), Image.BOX))
    fx = getattr(glass, "fx", None)
    if fx:
        if _KEPT.get("mask", (None,))[0] != (kk, w, h):
            d = Doc(under.width, under.height, "#000000")
            d.layer("Letters").append(Shape(under.letters, "#FFFFFF", None, 0, evenodd=True))
            q = w / glass.W
            size = (round(under.width * q), round(under.height * q)) if tilt else (w, h)
            _KEPT["mask"] = (kk, w, h), np.asarray(render(d, max(size)).convert("L").resize(size))
        M = _KEPT["mask"][1] * (params.get().fx_bare != "logo")
        if tilt:
            M = sway.cover(M, *tilt, w, h, not soft)
        img = press.paint(img, fx, M.astype(np.float32) / 255, [(x * w / glass.W, y * w / glass.W, r * w / glass.W, no) for x, y, r, no in over])
    return Image.fromarray(img)


def _cover_of(under, w, h, W, tilt=None):
    """How much of every place is lettering, w x h."""
    from .export import render
    d = Doc(under.width, under.height, "#000000")
    d.layer("Letters").append(Shape(under.letters, "#FFFFFF", None, 0, evenodd=True))
    q = w / W
    size = (round(under.width * q), round(under.height * q)) if tilt else (w, h)
    M = np.asarray(render(d, max(size)).convert("L").resize(size))
    return (sway.cover(M, *tilt, w, h, True) if tilt else M).astype(np.float32) / 255


def _read(P, x, y):
    """P between its pixels."""
    h, w = P.shape
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = x.astype(np.int64), y.astype(np.int64)
    p, q = x - i, y - j
    F, n = P.ravel(), j * w + i
    return (F[n] * (1 - p) + F[n + 1] * p) * (1 - q) + (F[n + w] * (1 - p) + F[n + w + 1] * p) * q


def _marbled(key, make, marbles=True, kind="glass"):
    def design(rng, W, H, pal=None):
        tilt = anim.TILT.get() if anim.t() is not None else None
        state = (key, rng.getstate(), W, H, anim.seconds(), repr(params.get()), bool(tilt))
        if _KEPT.get("design", (None,))[0] != state:
            doc, inf = _still(make, rng, W, H, sway.ROOM if tilt else 1.0)
            _KEPT["design"] = state, doc, inf, Glass(rng, W, H, kind), rng.getstate()
            _KEPT["design"][3].fx = press.plan(state[1], True)
        _s, under, inf, glass, after = _KEPT["design"]
        rng.setstate(after)
        inf = dict(inf)
        soft = make is grind_haze
        t = anim.t()
        ring = next(q.fill.ring for _n, L in under.layers for q in L if hasattr(q.fill, "ring"))
        bare = under.background or "#FFFFFF"
        gone = 0.0 if t is None else _gone(t, anim.seconds()) / N
        B = glass.now(t or 0.0) if marbles else []
        F = under.paint if soft else under
        doc = Doc(W, H, bare)
        glass.tell(t, tilt, lambda w, h: _cover_of(under, w, h, W, tilt), marbles)
        if t is not None or anim.QUICK.get():
            z = glass.m * 1e-5 * (1 + (t or 0.0))
            doc.layer("Page")
            doc.add("Page", Shape(polygon([(0, 0), (z, 0), (0, z)]), fill=ring[0]))
            doc.paint = lambda w, h: _paint(state, F, ring, bare, B, glass, gone, w, h, under, tilt, t or 0.0)
        else:
            parts = []
            page = _polys([[(0, 0), (W, 0), (W, H), (0, H)]])
            if soft:                                                          # as in vsg/geoart92.py: every level lies on all those before it
                A, off, cell = F
                x0 = -off * cell
                step = 4
                lo, hi = math.floor(A.min() * N / step), math.ceil(A.max() * N / step)
                bare = str(ring[(lo * step) % N])
                doc.layer("Page")
                doc.add("Page", Shape(_to_path(page), fill=bare))
                for i in range(lo + 1, hi):
                    G = [q for q in pc.CleanPolygons(_areas(A - i * step / N, 0.0, cell, x0, x0), glass.m * 0.00022 * SC) if len(q) > 2 and abs(pc.Area(q)) > (0.0016 * glass.m * SC) ** 2]
                    if G:
                        G = _clip(G, page, AND)
                        parts.append((G, str(ring[(i * step) % N])))
                        doc.add("Page", Shape(_to_path(G), fill=parts[-1][1], evenodd=True))
            else:
                for name, L in under.layers:
                    doc.layer(name).extend(L)
                    for q in L:
                        G = [[(int(a * SC), int(b * SC)) for a, b in r] for r in subpaths(q.path) if len(r) > 2]
                        parts.append((pc.SimplifyPolygons(G, pc.PFT_EVENODD if q.evenodd else pc.PFT_NONZERO), str(q.fill)))

            def through(x, y, r, lens):
                """The gradient as a marble shows it: read anew, and cut into levels."""
                n = max(44, min(130, int(r / glass.m * 460)))
                a, b = np.meshgrid(np.linspace(-1.02, 1.02, n), np.linspace(-1.02, 1.02, n))
                d = np.minimum(np.hypot(a, b), 0.9995)
                k = lens[1] * np.interp(d, lens[3], lens[2]) / np.maximum(d, 1e-5)
                fold = lambda q, e: np.abs((q + e) % (2 * e) - e)
                V = _read(A, fold(lens[0][0] + a * k, W) / cell + off, fold(lens[0][1] + b * k, H) / cell + off)
                g, st = 2.04 * r / (n - 1), 6 if r > 0.12 * glass.m else 8 if r > 0.07 * glass.m else 12
                st = 14 if lens[1] > 0 else st
                lo, hi = math.floor(V.min() * N / st), math.ceil(V.max() * N / st)
                out = [(pc.CleanPolygons(_areas(V - i * st / N, 0.0, g, x - 1.02 * r, y - 1.02 * r), 0.0016 * glass.m * SC), str(ring[(i * st) % N])) for i in range(lo + 1, hi)]
                return str(ring[(lo * st) % N]), out
            _flat(doc, parts, B, glass, bare, soft, through if soft else None)
            if glass.fx:
                G = [[(int(a * SC), int(b * SC)) for a, b in r] for r in subpaths(under.letters) if len(r) > 2]
                press.vector(doc, glass.fx, pc.SimplifyPolygons(G, pc.PFT_EVENODD), B, ("Page effect", "Logo effect", "Glass effect"))
        if not marbles:
            return doc, inf
        if inf.get("title_parts"):                                            # what stands over it is told in the title
            q = tuple(inf["title_parts"])
            inf["title_parts"] = (q[0].replace(" Lettering,", f" Lettering With {glass.how} {BALLS[glass.kind][0]},", 1),) + q[1:]
        inf["style"] = key
        if isinstance(inf.get("tags"), list):
            inf["tags"] = BALLS[glass.kind][1] + inf["tags"]
        inf["own_page"] = True
        return doc, inf
    design.__name__ = key
    return design


BALLS = {"diamond": ("Clear Diamonds", ["diamonds", "gems", "jewels", "crystal"]), "dice": ("Clear Dice", ["dice", "casino", "lucky", "gambling"]), "iced": ("Diamond Dollar Bills", ["money", "dollar bills", "cash", "rich"]), "head": ("Little Heads", ["heads", "faces", "busts", "sculpture"]), "glass": ("Glass Marbles", ["glass marbles", "glass", "refraction", "orbs"]), "mirror": ("Mirror Balls", ["mirror balls", "chrome", "reflection", "spheres"]),
         "eye": ("Eyeballs", ["eyeballs", "eyes", "bloodshot", "weird"]), "bubble": ("Soap Bubbles", ["soap bubbles", "bubbles", "iridescent", "transparent"]),
         "tint": ("Colored Glass Balls", ["colored glass", "glass balls", "colorful", "orbs"]), "gold": ("Gold Balls", ["gold", "golden", "metallic", "spheres"]),
         "mixed": ("Marbles, Mirror Balls And Eyeballs", ["marbles", "mirror balls", "eyeballs", "bubbles", "glass"])}


def _either(key, kind, haze):
    """Over the lettering in outlines or over the soft rainbow."""
    a, b = _marbled(key, phantom_grind, kind=kind), _marbled(key, grind_haze, kind=kind)

    def design(rng, W, H, pal=None):
        return (b if rng.random() < haze else a)(rng, W, H, pal)
    design.__name__ = key
    return design


STYLES = {"grind_marbles": "Psychedelic grindcore with marbles", "haze_marbles": "Soft rainbow grindcore with marbles",
          "grind_mirrors": "Psychedelic grindcore with mirror balls"}
GENERATORS = {"grind_marbles": _marbled("grind_marbles", phantom_grind), "haze_marbles": _marbled("haze_marbles", grind_haze),
              "grind_mirrors": _either("grind_mirrors", "mirror", 0.3)}
