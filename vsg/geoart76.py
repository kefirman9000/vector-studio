"""Shapes that stand still and seem to move (own designs):
  phantom_motion - colours run round and round in a shape; a hair-thin edge is a quarter of a round behind them on one side and
                   ahead on the other. The eye takes that for motion: stars turn, gears run, words drift, tunnels open without end,
                   and nothing leaves its place."""
import math

import numpy as np

from . import wordbank as _wb
from . import anim, params
from .core import Doc, mix
from .geoart import AND, SUB, _out, _put
from .geoart68 import _page
from .geoart69 import _set_words
from .geoart70 import _shape
from .overprint import SC, _clip, _polys, _union

TAU = math.tau
#          name, page (as light as the middle of the colours), the colours, round and back to the first
LOOPS = [("Rainbow", "#7C7C7C", ["#3A0CA8", "#1F55FF", "#1FC8F0", "#8AF078", "#F0D83A", "#FF7A14", "#D81E3A", "#7A0A78"]), ("Rainbow", "#7C7C7C", ["#3A0CA8", "#1F55FF", "#1FC8F0", "#8AF078", "#F0D83A", "#FF7A14", "#D81E3A", "#7A0A78"]),
         ("Sunset", "#A8607A", ["#2A0A4A", "#8A1A7A", "#F0406A", "#FF9A4A", "#FFF0B0", "#FF9A4A", "#F0406A", "#8A1A7A"]), ("Ocean", "#4A8296", ["#04122E", "#0A3A7A", "#1F8AC0", "#5AE0D0", "#F0FFF0", "#5AE0D0", "#1F8AC0", "#0A3A7A"]),
         ("Black And White", "#808080", ["#000000", "#3A3A3A", "#808080", "#C8C8C8", "#FFFFFF", "#C8C8C8", "#808080", "#3A3A3A"]), ("Candy", "#C07AB0", ["#5A1F9A", "#C83AC0", "#FF7AB8", "#FFC8D8", "#FFFFFF", "#A8E8F8", "#5AA8F0", "#4A4AD0"]),
         ("Gold", "#8E7040", ["#1E0E02", "#6A3A08", "#C8882A", "#FFD870", "#FFFDE8", "#FFD870", "#C8882A", "#6A3A08"]), ("Toxic", "#5A8A3A", ["#06140A", "#0F5A2A", "#3CC83C", "#D8FF4A", "#FFFFF0", "#D8FF4A", "#3CC83C", "#0F5A2A"]), ("Fire And Ice", "#8A7A8A", ["#0A1A7A", "#2A7AF0", "#A8F0FF", "#FFFFFF", "#FFE08A", "#FF7A2A", "#C01F2A", "#3A0A4A"])]
WORDS = ["MOVE", "DRIFT", "FLOW", "TURN", "GO", "SPIN", "ILLUSION", "TRICK", "STILL", "FASTER", "NOT MOVING", "LOOK", "HYPNO", "WAVE"]
WORDS = _wb.plus(WORDS, _wb.fit(_wb.MOVE, 13), _wb.fit(_wb.SHORT, 7))


class Tint(str):
    """A colour that knows its place in the round, so that a video only has to turn the colours (anim.draw) and not to draw all anew."""
    __slots__ = ("ring", "at")

    def turned(s, on):
        n = len(s.ring)
        p = (s.at + on) % n
        k = int(p)
        return s.ring[k % n] if p == k else mix(s.ring[k % n], s.ring[(k + 1) % n], p - k)


def _colour(C, n):
    """The colours as a ring of n steps."""
    out = []
    for i in range(n):
        f = i / n * len(C)
        k = int(f)
        q = f - k
        out.append(Tint(mix(C[k % len(C)], C[(k + 1) % len(C)], q)))
        out[-1].ring, out[-1].at = out, i
    return out


def _dense(P, step):
    """An outline with points close together, its corners kept."""
    out = []
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        n = max(1, math.ceil(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out


def _star(n, r, q, a0):
    return [((r if i % 2 == 0 else r * q) * math.cos(math.pi * i / n + a0), (r if i % 2 == 0 else r * q) * math.sin(math.pi * i / n + a0)) for i in range(2 * n)]


def _gear(n, r, deep=0.17):
    """A wheel with n teeth."""
    out = []
    for i in range(n):
        for a, q in ((-0.265, 1 - deep), (-0.145, 1.0), (0.145, 1.0), (0.265, 1 - deep)):
            out.append((r * q * math.cos(TAU * (i + a) / n), r * q * math.sin(TAU * (i + a) / n)))
        out.append((r * (1 - deep) * math.cos(TAU * (i + 0.5) / n), r * (1 - deep) * math.sin(TAU * (i + 0.5) / n)))
    return out


def _hoop(r, n=120):
    return [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n)) for i in range(n)]


def _thing(rng, kind, r):
    """[outline, holes...] round (0, 0)."""
    ch, v = rng.choice, rng.uniform
    small = lambda P, k: [(x * k, y * k) for x, y in P]
    if kind == "star":
        n = ch([5, 5, 5, 4, 8])
        P = _star(n, r, {4: 0.42, 5: 0.46, 8: 0.66}[n], -math.pi / 2 + v(-0.3, 0.3))
        return [P, small(P, 0.50 if n != 4 else 0.45)] if rng.random() < 0.8 else [P]
    if kind == "heart":
        P = [(x, y) for x, y in _shape("heart", r * 0.98, 120)]
        return [P, [(x * 0.52, y * 0.52 - r * 0.02) for x, y in P]] if rng.random() < 0.6 else [P]
    if kind == "ring":
        return [_hoop(r), _hoop(r * v(0.50, 0.64))]
    if kind == "flower":
        n = ch([5, 6, 8])
        P = [(r * (0.80 + 0.20 * math.cos(n * a)) * math.cos(a), r * (0.80 + 0.20 * math.cos(n * a)) * math.sin(a)) for a in (TAU * i / 180 for i in range(180))]
        return [P, _hoop(r * 0.34, 90)]
    if kind == "gear":
        return [_gear(ch([8, 10, 12]), r), _hoop(r * 0.36, 90)]
    if kind == "arrow":
        return [[(r, 0), (0.12 * r, -0.80 * r), (0.12 * r, -0.36 * r), (-0.92 * r, -0.36 * r), (-0.92 * r, 0.36 * r), (0.12 * r, 0.36 * r), (0.12 * r, 0.80 * r)]]
    if kind == "square":
        P = [(-r * 0.8, -r * 0.8), (r * 0.8, -r * 0.8), (r * 0.8, r * 0.8), (-r * 0.8, r * 0.8)]
        return [P, small(P, 0.5)]
    if kind == "drop":
        P = [(r * 0.68 * math.sin(s) * (abs(math.sin(s / 2)) ** 1.3), -r * math.cos(s)) for s in (TAU * i / 140 for i in range(140))]
        return [P]
    P = [(0.24, -1.0), (-0.52, 0.12), (-0.06, 0.12), (-0.24, 1.0), (0.52, -0.20), (0.06, -0.20)]                                    # a bolt
    return [[(x * r, y * r) for x, y in P]]


def _gone(t, secs):
    """So many of the 480 colours have gone by at time t of the round."""
    return anim.way() * round(t * max(1, round(anim.tempo() * secs)) * 480)


# colours the user can ask for: what they are called in the app, and (name, page, round of colours)
ASK = {
    "rainbow": ("Rainbow", ("Rainbow", "#7C7C7C", ["#3A0CA8", "#1F55FF", "#1FC8F0", "#8AF078", "#F0D83A", "#FF7A14", "#D81E3A", "#7A0A78"])),
    "red": ("Burning red", ("Burning Red", "#5A140C", ["#2A0200", "#8A0A04", "#E00A00", "#FF3A14", "#FF8A1F", "#FFE81F", "#FF9A14", "#E02400"])),
    "pink": ("Valentine pink", ("Valentine Pink", "#C4708C", ["#5A0424", "#A80E3A", "#F0204E", "#FF6A8A", "#FFB8CC", "#FFF4F6", "#FFB8CC", "#FF6A8A"])),
    "pastel": ("Pastel rainbow", ("Pastel Rainbow", "#A89CB4", ["#6A5AD0", "#6AA8F0", "#8AE8E0", "#C0F4B0", "#FFF4B0", "#FFC898", "#F88A9A", "#B870D0"])),
    "neon": ("Neon at night", ("Night Neon", "#14122E", ["#05041A", "#2A0F8A", "#6A1FF0", "#E01FE0", "#FF5AA8", "#FFE8A8", "#1FE8E0", "#0F5AC8"])),
    "ocean": ("Ocean", ("Ocean", "#3A6A84", ["#04143A", "#0A3A8A", "#0F7AD0", "#2AC8E8", "#A8FFF0", "#F4FFFF", "#5AE0D8", "#0F5AA8"])),
    "sunset": ("Sunset", ("Sunset", "#7A4A5A", ["#1A0A3A", "#5A1470", "#C01F6A", "#FF4A4A", "#FF9A3A", "#FFE08A", "#FF8A5A", "#A01F7A"])),
    "green": ("Emerald", ("Emerald", "#4A7A58", ["#02200E", "#06502A", "#0F9A4A", "#5AE07A", "#E8FFD8", "#8AF0A0", "#1FB85A", "#07602E"])),
    "gold": ("Gold", ("Gold", "#8E7040", ["#1E0E02", "#6A3A08", "#C8882A", "#FFD870", "#FFFDE8", "#FFD870", "#C8882A", "#6A3A08"])),
    "gray": ("Black and white", ("Black And White", "#808080", ["#000000", "#3A3A3A", "#808080", "#C8C8C8", "#FFFFFF", "#C8C8C8", "#808080", "#3A3A3A"])),
}


def asked(got):
    """The colours that were drawn, (name, page, round), or those the user asked for."""
    from . import picks
    C, page = picks.get("back"), picks.one("page")
    if C:                                                                     # picked by hand
        return (picks.name(C), page or got[1], picks.loop(C)) + tuple(got[3:])
    q = ASK.get(params.get().illu_colors)
    q = q[1] if q else got
    return (q[0], page) + tuple(q[2:]) if page else q


class Stage:
    """The page: the colours, how far they have come, and what is laid on it."""

    def __init__(s, W, H, bg, C, m):
        s.doc, s.ring, s.m, s.n = Doc(W, H, bg), _colour(C, 480), m, 480
        s.page = _page(W, H)
        o = m * 0.06                                                          # everything runs on past the page, and is cut off there at the very end
        s.wide = _polys([[(-o, -o), (W + o, -o), (W + o, H + o), (-o, H + o)]])
        s.t = 0.0 if anim.t() is None else _gone(anim.t(), anim.seconds()) / 480
        s.fill, s.edge = {}, {}
        for q in ("Shapes", "Edges"):
            s.doc.layer(q)

    def add(s, rings, x, y, phase, go, wide, swirl=None, flat=None):
        """A shape at (x, y). phase(px, py) = where in the round its colour is at a place; go(px, py) = which way it is to seem to move there."""
        G = _polys([[(x + a, y + b) for a, b in rings[0]]])
        if len(rings) > 1:
            G = _clip(G, _polys([[(x + a, y + b) for a, b in r] for r in rings[1:]]), SUB)
        s.lay(G, x, y, phase, go, wide, swirl, flat)

    def lay(s, G, x, y, phase, go, wide, swirl=None, flat=None, out=0, within=None):
        """swirl: rounds of colour in one turn about the middle; flat: (direction, length of a round) of a colour that runs straight.
        out: 1 = it seems to swell everywhere, -1 = to shrink (in place of go). within: the edge is only drawn inside this."""
        n = s.n
        G = _clip(G, s.wide, AND)
        if not G:
            return
        put = lambda D, f, R: D.setdefault(int(round(f * n)) % n, []).extend(R)
        base = phase(0.0, 0.0) - s.t
        if swirl:
            far = max(math.hypot(a / SC - x, b / SC - y) for r in G for a, b in r) + 2
            N = n if far > s.m * 0.24 and anim.t() is None else 240            # so many that no step shows
            for i in range(N):                                                # a slice for every colour; each lies a little under the next
                a0, a1 = TAU * i / N - (0.002 if i else 0.16), min(TAU, TAU * (i + 1) / N + 0.16)
                w = _clip(G, _polys([[(x, y)] + [(x + far * math.cos(a0 + (a1 - a0) * q / 2) * 1.01, y + far * math.sin(a0 + (a1 - a0) * q / 2) * 1.01) for q in range(3)]]), AND)
                w = w and _clip(w, s.page, AND)
                if w:
                    s.doc.add("Shapes", _shape_of(w, s.ring[int(round((base + swirl * (i + 0.5) / N) * n)) % n]))
        elif flat:
            dx, dy, length = flat
            Q = [((a / SC - x) * dx + (b / SC - y) * dy) for r in G for a, b in r]
            lo, hi, st = min(Q), max(Q), max(length / 240, s.m * 0.0016)          # small things need fewer steps
            k = max(1, math.ceil((hi - lo) / st))
            R = s.m * 4
            for i in range(k):
                q0, q1 = lo + i * st - 0.02, lo + (i + 1) * st + (max(4.0, s.m * 0.012) if i < k - 1 else 1)
                w = _clip(G, _polys([[(x + dx * q0 - dy * R, y + dy * q0 + dx * R), (x + dx * q1 - dy * R, y + dy * q1 + dx * R), (x + dx * q1 + dy * R, y + dy * q1 - dx * R), (x + dx * q0 + dy * R, y + dy * q0 - dx * R)]]), AND)
                w = w and _clip(w, s.page, AND)
                if w:
                    s.doc.add("Shapes", _shape_of(w, s.ring[int(round((base + (lo + (i + 0.5) * st) / length) * n)) % n]))
        else:
            put(s.fill, base, G)
        # the edge
        import pyclipper as pc
        mine = {} if within is not None else s.edge
        for r in G:
            P = [(a / SC, b / SC) for a, b in r]
            step = max(1.0, s.m * 0.006)
            if swirl:                                                         # small round things need shorter pieces
                step = max(1.0, min(step, sum(math.dist(a, b) for a, b in zip(P, P[1:] + P[:1])) / 90))
            P = _dense(P, step)
            if len(P) < 3:
                continue
            sg = 1 if pc.Area(r) > 0 else -1                                  # which side is outside
            A = np.array(P)
            e = np.roll(A, -1, 0) - A
            e /= np.hypot(e[:, 0], e[:, 1])[:, None] + 1e-9
            N1 = np.stack([e[:, 1], -e[:, 0]], 1)
            if pc.Orientation(r) != (sg > 0):
                N1 = -N1
            # a round edge has one normal at every point, a corner has two
            B1 = np.roll(N1, 1, 0)
            soft = (N1 * B1).sum(1) > 0.90
            mean = (N1 + B1) / (np.hypot(*(N1 + B1).T)[:, None] + 1e-9)
            at_a, at_b = np.where(soft[:, None], mean, N1), np.where(np.roll(soft, -1)[:, None], np.roll(mean, -1, 0), N1)
            # in a corner that points inwards the edge stops at the corner itself: past it there would be a stub
            notch = ~soft & ((e * B1).sum(1) > 0.05)
            # and where both sides of a point are lit, their edges meet in a point of their own
            long = (N1 + B1) / np.maximum(1 + (N1 * B1).sum(1), 0.18)[:, None]
            point = ~soft & ~notch
            if not out:
                D = np.array([go(q[0] - x, q[1] - y) for q in A])
                z1, z0 = (N1 * D).sum(1), (B1 * D).sum(1)
                point &= np.minimum(abs(z1), abs(z0)) > 0.10                     # also where one side is lit and the other dark: they meet at the tip
            # close to a corner both lines of an edge end where they meet those of the other side
            turn_in, turn_out = np.full(len(P), -1), np.full(len(P), -1)
            for K, T, w in ((notch, turn_out, wide), (point, turn_in, wide * 0.25)):
                for q in np.flatnonzero(K):
                    near = np.hypot(*(A - A[q]).T) < max(w * math.sqrt(max(0.0, float(long[q] @ long[q]) - 1)), 1e-6)
                    T[near] = q
            for i in range(len(P)):
                a, b = A[i], A[(i + 1) % len(P)]
                c = (a + b) / 2
                if out:
                    z = za = zb = out if pc.Orientation(r) else -out
                else:
                    gx, gy = go(c[0] - x, c[1] - y)
                    z, za, zb = (q[0] * gx + q[1] * gy for q in (N1[i], at_a[i], at_b[i]))                   # in front (1), behind (-1), or beside it (0)
                if abs(z) < 0.04:
                    continue
                wa, wb = (wide * min(1.0, max(0.0, abs(q) * 1.6 - 0.06)) if q * z > 0 else 0.0 for q in (za, zb))
                if max(wa, wb) < 0.05 * wide:                                  # nothing to see (and no region at all where both are 0)
                    continue
                if flat:
                    f = base + ((c[0] - x) * flat[0] + (c[1] - y) * flat[1]) / flat[2]
                elif swirl:
                    f = base + swirl * ((math.atan2(c[1] - y, c[0] - x) / TAU) % 1.0)
                else:
                    f = base
                f += 0.25 if z > 0 else -0.25
                j = (i + 1) % len(P)
                j = (i + 1) % len(P)
                va, vb = long[i] if point[i] else at_a[i], long[j] if point[j] else at_b[i]
                E = e[i] * min(1.2, s.m * 0.0012, step * 0.2)
                q = []
                for g, p_, n_, w, back in ((i, a, va, wa, -1), (j, b, vb, wb, 1)):
                    k = turn_out[g]
                    far = A[k] + long[k] * w if k >= 0 else p_ + n_ * w + (E * back * 0.3 if point[g] else E * back)
                    k = turn_in[g]
                    q.append((A[k] - long[k] * 0.25 * w if k >= 0 else p_ - (long[g] if notch[g] else n_) * 0.25 * w + (0 if notch[g] else E * back * 0.3 if point[g] else E * back), far))
                q = [tuple(z) for z in (q[0][0], q[1][0], q[1][1], q[0][1])]
                if sum(u[0] * v_[1] - v_[0] * u[1] for u, v_ in zip(q, q[1:] + q[:1])) < 0:
                    q = q[::-1]
                q = _polys([q])
                if q and abs(pc.Area(q[0])) > 4:                              # a sliver of nothing is no region
                    put(mine, f, q)
        if within is not None and mine:
            Q = [q for R in mine.values() for r in R for q in r]
            a, b, c, d = min(q[0] for q in Q), min(q[1] for q in Q), max(q[0] for q in Q), max(q[1] for q in Q)
            within = _clip(within, [[(a, b), (c, b), (c, d), (a, d)]], AND)
            for k, R in mine.items():
                s.edge.setdefault(k, []).extend(_clip(_union(R), within, AND))

    def end(s):
        for D, L in ((s.fill, "Shapes"), (s.edge, "Edges")):
            now = 0 if anim.t() is None else _gone(anim.t(), anim.seconds())
            for k, R in sorted(D.items(), key=lambda q: (q[0] + now) % s.n):  # one order for the whole of a video, whatever colour each has just now
                _put(s.doc, L, _clip(_union(R), s.page, AND), s.ring[k])
        return s.doc


def _shape_of(R, c):
    from .core import Shape
    from .overprint import _to_path
    return Shape(_to_path(R), fill=c, evenodd=True)


SAY = {"pair": "Two Shapes Turning Against Each Other", "one": "One Giant Turning Shape", "grid": "Grid Of Turning Shapes", "drift": "Rows Drifting Left And Right", "gears": "Running Gears", "tunnel": "Endless Tunnel", "beat": "Shapes That Grow Forever", "word": "Drifting Letters"}


def phantom_motion(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    want = params.get().background
    nm, bg, C = asked(ch(LOOPS))
    bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.35), "dark": mix(bg, "#000000", 0.45)}.get(want, bg)
    typed = "".join(q for q in params.typed() if q.isalnum() or q in "!?& ")[:16].strip()
    lay = "word" if typed else ch(["pair", "pair", "one", "grid", "grid", "drift", "drift", "gears", "gears", "tunnel", "tunnel", "beat", "word"])
    S = Stage(W, H, bg, C, m)
    hair = m * 0.0062
    spin = lambda k: (lambda a, b: (-b * k / (math.hypot(a, b) + 1e-9), a * k / (math.hypot(a, b) + 1e-9)))
    grow = lambda k: (lambda a, b: (a * k / (math.hypot(a, b) + 1e-9), b * k / (math.hypot(a, b) + 1e-9)))
    line = lambda a: (lambda _x, _y: (math.cos(a), math.sin(a)))
    kinds = ["star", "star", "star", "heart", "ring", "flower", "gear", "square"]
    word, kind = "", ch(kinds)
    if lay == "word":
        word = typed or ch(WORDS)
        key = ch(["montserrat_bold", "bebas", "fredoka"])
        a = ch([0.0, math.pi, 0.0, math.pi, -math.pi / 2, math.pi / 2])
        split = rng.random() < 0.5
        L = _set_words(word, key, W, H, wide=0.86, room=0.66, tall=2.2, narrow=0.40, broad=1.6)
        for i, (G, x, y, w, h) in enumerate(L):
            q = a + (math.pi if split and i % 2 else 0)
            S.lay(G, x + w / 2, y + h / 2, (lambda _a, _b, x=x, y=y, w=w, q=q: (x + w / 2) / m * 0.55 * math.cos(q)), line(q), hair, None, (math.cos(q), math.sin(q), m * 1.3))
    elif lay in ("pair", "one"):
        across = W >= H
        spots = [(W / 2, H / 2, m * 0.42)] if lay == "one" else [(W * f if across else W / 2, H / 2 if across else H * f, min(m * 0.40, max(W, H) * 0.215)) for f in (0.265, 0.735)]
        J = _thing(rng, kind, 1.0)
        for i, (x, y, r) in enumerate(spots):
            k = 1 if i % 2 == 0 else -1
            S.add([[(a * r, b * r) for a, b in q] for q in J], x, y, lambda a, b: 0.0, spin(k), hair * 1.15, k)
    elif lay in ("grid", "beat"):
        n = ch([2, 3, 3, 4])
        nx, ny = max(1, round(W / m * n)), max(1, round(H / m * n))
        cw, chh = W / nx, H / ny
        r = min(cw, chh) * 0.41
        J = [_thing(rng, kind, r)] if rng.random() < 0.6 else [_thing(rng, ch(kinds), r) for _ in range(3)]
        rule = ch(["checks", "rows", "all"])
        for j in range(ny):
            for i in range(nx):
                k = {"checks": 1 if (i + j) % 2 else -1, "rows": 1 if j % 2 else -1, "all": 1}[rule]
                p = (i / nx + j / ny) * ch([0.5]) if lay == "beat" else (i * 0.13 + j * 0.21)
                S.add(J[(i + j * 2) % len(J)], (i + 0.5) * cw, (j + 0.5) * chh, lambda a, b, p=p: p, spin(k) if lay == "grid" else grow(k), hair * (0.95 if n < 4 else 0.8), k if lay == "grid" else None)
    elif lay == "drift":
        n = ch([3, 4, 5])
        ny = max(2, round(H / m * n))
        chh = H / ny
        r = chh * 0.40
        nx = max(2, round(W / (chh * 1.12)))
        kd = ch(["arrow", "arrow", "ring", "bolt", "heart", "square", "drop", "star"])
        J = _thing(rng, kd, r)
        kind = kd
        for j in range(ny):
            k = 1 if j % 2 == 0 else -1
            for i in range(nx):
                x = (i + 0.5) * W / nx
                Q = [[(a * k, b) for a, b in q][::k] for q in J] if kd == "arrow" else J
                S.add(Q, x, (j + 0.5) * chh, lambda a, b, x=x, k=k: x * k / (m * 0.9), line(0.0 if k > 0 else math.pi), hair * 0.95, None, (float(k), 0.0, m * 0.9))
    elif lay == "gears":                                                      # wheels that catch in one another: every one turns against its neighbours
        kind = "gear"
        r0 = m * ch([0.17, 0.21, 0.26])
        G = [(W * v(0.35, 0.65), H * v(0.35, 0.65), 12, 1, v(0, TAU))]
        mod = r0 * 2 / 12                                                     # the breadth of a tooth: the same for all
        rad = lambda z: z * mod / 2
        for _ in range(7000):
            x, y, z, k, a = ch(G)
            z2, b = ch([7, 8, 9, 10, 12, 14, 16, 18]), v(0, TAU)
            d = rad(z) + rad(z2) - 0.92 * mod
            x2, y2 = x + d * math.cos(b), y + d * math.sin(b)
            if not (-rad(z2) * 0.55 < x2 < W + rad(z2) * 0.55 and -rad(z2) * 0.55 < y2 < H + rad(z2) * 0.55):
                continue
            if all(math.hypot(x2 - q[0], y2 - q[1]) > (rad(z2) + rad(q[2])) * 1.03 or q[:2] == (x, y) for q in G):
                # a tooth of one stands in a gap of the other
                f = ((b - a) / TAU * z) % 1.0
                a2 = b + math.pi + TAU / z2 * (0.5 + f)
                G.append((x2, y2, z2, -k, a2))
                if len(G) > 40:
                    break
        for x, y, z, k, a in G:
            r = rad(z)
            turn = lambda P, a=a: [(p * math.cos(a) - q * math.sin(a), p * math.sin(a) + q * math.cos(a)) for p, q in P]
            holes = [_hoop(r * 0.20, 60)] if z < 9 else [_hoop(r * 0.16, 60)] + [[(p + r * 0.50 * math.cos(TAU * i / 5), q + r * 0.50 * math.sin(TAU * i / 5)) for p, q in _hoop(r * 0.155, 48)] for i in range(5)]
            S.add([turn(_gear(z, r, 2.55 / z))] + [turn(q) for q in holes], x, y, lambda p, q, a=a: a / TAU, spin(k), hair * 0.85, k)
    else:                                                                     # frames, one in another: they open towards one for ever
        k = ch([1, 1, -1])
        kind = ch(["ring", "square", "star", "heart", "flower"])
        P = _thing(rng, kind, 1.0)[0]
        n, z = ch([7, 9, 11]), 1.0
        far = math.hypot(W, H) / m
        q = (far * (1.05 if kind in ("ring", "flower") else 1.75) / 0.055) ** (1 / (2 * n))
        for i in range(n):
            big, small = 0.055 * q ** (2 * i + 1) * m, 0.055 * q ** (2 * i) * m
            S.add([[(a * big, b * big) for a, b in P], [(a * small, b * small) for a, b in P]], W / 2, H / 2 + (m * 0.03 if kind == "heart" else 0), lambda a, b, i=i: i * 0.12 * k, grow(k), hair * (0.55 + 0.75 * i / n))
    doc = S.end()
    what = word.title() if word else {"star": "Star", "heart": "Heart", "ring": "Ring", "flower": "Flower", "gear": "Gear", "arrow": "Arrow", "square": "Square", "drop": "Drop", "bolt": "Lightning Bolt"}[kind]
    say = SAY[lay]
    title = f"Motion Illusion, {say}, {what} In {nm} Colors, Shapes That Seem To Move But Stand Still, Hypnotic Optical Illusion, Op Art Gradient Background"
    inf = _out("phantom_motion", f"{what} Motion Illusion {nm}", title, [f"{what} Motion Illusion", f"{nm} Optical Illusion", "Hypnotic Op Art Shapes"], "Shapes that seem to move although they stand still.",
               ["optical illusion", "motion illusion", "op art", "hypnotic", "rainbow", "gradient", "psychedelic", "trippy", "loop", "colorful", "spinning", "visual trick", what.lower(), nm.lower()], [C[1], C[4], C[6]], bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"phantom_motion": "Shapes that seem to move (type a word)"}
GENERATORS = {"phantom_motion": phantom_motion}
