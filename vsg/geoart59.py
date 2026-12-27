"""Crossings of our own looks (own designs):
  tunnel_beams  - beams that cross and turn inside a corridor of triangle tiles
  tunnel_light  - the corridor with windows: hard sunlight falls over the floor and up the wall
  tile_tunnel   - a corridor whose frames and walls each carry another geometric tile
  truss_tunnel  - a corridor that is only a framework of striped pipes
  tile_beams    - beams in a frame, dressed in triangle tiles
  stripe_beams  - beams, crosses and cube frames drawn with nothing but stripes
  sun_tiles     - stairs, gates and columns in hard light, dressed in stripes, checks and triangles"""
import math

from . import anim
from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _ell, _out, _page, _polys, _put, _stripes
from .geoart5 import _off
from .geoart16 import _colors
from .geoart57 import blend, sun_steps
from .overprint import _union
from .retro3d import seal

TAU = math.tau
#       four tile colours, the dark end, three tones for a beam (front, side, top)
ROOM = [(["#28C8A0", "#5A3CDC", "#FFA03C", "#F078C8"], "#1E1450", ("#FFF3D6", "#F2C230", "#FFFFFF")), (["#1E6E5A", "#F0D28C", "#E6643C", "#8CC8BE"], "#0A2832", ("#FF8264", "#2D2D46", "#FFC8AA")), (["#00B400", "#5A96FF", "#FF5050", "#B482B4"], "#14143C", ("#FFE650", "#E6322D", "#FFFFFF")),
        (["#2D1450", "#FF7864", "#FFC896", "#8C46B4"], "#140A28", ("#28DCC8", "#1478A0", "#C8FFF0")), (["#F5F0E6", "#1E3C96", "#E63232", "#FFC800"], "#0A1432", ("#28D2DC", "#0F7896", "#D2FFFA")), (["#FFFFFF", "#141414", "#C8C8D2", "#3C3C46"], "#0A0A0F", ("#FF5A1E", "#A02D0A", "#FFB48C")),
        (["#0078C8", "#64D2E6", "#FFF0C8", "#FF6E5A"], "#0A285A", ("#FFD23C", "#E6821E", "#FFF5B4"))]


class Merge:
    """Colours that stay in one piece: whatever is put on top is cut out of the rest."""

    def __init__(o, view):
        o.R, o.view = {}, view

    def cut(o, P):
        """Take P away from everything that lies there already."""
        a = _box(P)
        for L in o.R.values():
            for i, (Q, b) in enumerate(L):
                if Q and b[0] < a[2] and b[2] > a[0] and b[1] < a[3] and b[3] > a[1]:
                    L[i] = (_clip(Q, P, SUB), b)

    def put(o, key, P, cut=True):
        P = _clip(P, o.view, AND)
        if P:
            if cut:
                o.cut(P)
            o.R.setdefault(key, []).append((P, _box(P)))

    def pieces(o, close):
        for k, L in o.R.items():
            P = _union([r for Q, _b in L for r in Q])
            if P:
                yield k, _clip(_off(_off(P, close), -close), o.view, AND)


def _box(P):
    x, y = [p[0] for r in P for p in r], [p[1] for r in P for p in r]
    return min(x), min(y), max(x), max(y)


def _solid(P):
    """Without the shapes that are thinner than anything one could draw."""
    return [q for q in P if abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]))) > 200]


def _depth(Q, z, way):
    """The part of the polygon (side, depth) that lies beyond depth z (way 1) or before it (way -1)."""
    out = []
    for (a, p), (b, q) in zip(Q, Q[1:] + Q[:1]):
        u, v = (p - z) * way, (q - z) * way
        if u >= 0:
            out.append((a, p))
        if (u >= 0) != (v >= 0):
            f = u / (u - v)
            out.append((a + (b - a) * f, z))
    return out


class Room:
    """A corridor seen from one end. x, y are places on the page's own plane; d is how far away."""

    def __init__(o, rng, W, H, tiles, depth, C, deep):
        o.W, o.H, o.C, o.deep, o.rng = W, H, C, deep, rng
        m = min(W, H)
        s = m / tiles
        o.nx, o.ny = max(6, 2 * round(W / s / 2)), max(6, 2 * round(H / s / 2))
        o.tx, o.ty = W / o.nx, H / o.ny
        o.t = (o.tx + o.ty) / 2
        o.K, o.f = depth, m * rng.uniform(0.8, 1.05)
        o.run, o.more = 0.0, 0                                                # in a video: how many tiles we have come along
        q = rng.choice([0, 1])
        o.vx, o.vy = W / 2 + q * W * rng.uniform(-0.1, 0.1), H / 2 + q * H * rng.uniform(-0.1, 0.1)
        o.page = _page(W, H)
        o.tones = [("#FFFFFF", 0.42), (deep, 0.34), ("#FFFFFF", 0.16), (deep, 0.18)]                # floor, left, right, roof
        if rng.random() < 0.35:
            o.tones = [("#FFFFFF", 0.42), ("#FFFFFF", 0.16), (deep, 0.34), (deep, 0.18)]

    def at(o, i, j, k):
        """i, j in tiles from the top left corner, k in tiles away from us."""
        if o.more:
            k = min(o.K, max(-o.lim, k - o.run))
        z = o.f / (o.f + k * o.t)
        return o.vx + (i * o.tx - o.vx) * z, o.vy + (j * o.ty - o.vy) * z

    def wall(o, w):
        """(place, number of tiles) for a wall: 0 floor, 1 left, 2 right, 3 roof."""
        X, Y = o.nx - 1, o.ny - 1
        return {0: (lambda u, k: o.at(1 + u, Y, k), o.nx - 2), 3: (lambda u, k: o.at(1 + u, 1, k), o.nx - 2), 1: (lambda u, k: o.at(1, 1 + u, k), o.ny - 2), 2: (lambda u, k: o.at(X, 1 + u, k), o.ny - 2)}[w]

    def tone(o, w, k, c, dim=0.0):
        a, b = o.tones[w]
        f = min(1.0, max(0.0, k + 0.5 - o.run) / o.K0) if o.more else round(k) / o.K
        c = mix(mix(c, a, b), o.deep, (0.62 if (o.K0 if o.more else o.K) < 30 else 0.4) * f ** 1.1)
        c = mix(c, o.deep, dim) if dim else c
        return o.haze(c, k + 0.5) if o.more else c

    def haze(o, c, k):
        """In a video the far end melts away into the dark."""
        z = o.f / (o.f + max(0.0, k - o.run) * o.t)
        z1 = o.f / (o.f + (o.K - 2) * o.t)
        f = min(1.0, max(0.0, (z - z1) / (0.105 - z1)))
        return mix(o.fog, c, f * f * (3 - 2 * f))

    def tiles(o, doc, w, tile, region=None, dim=0.0, layer="Walls"):
        """Tile a wall; region keeps only a part of it (sunlight, shadows)."""
        p, n = o.wall(w)
        out = {}
        if o.more:
            return o._tiles_far(doc, w, tile, region, dim, layer, p, n)
        for k in range(o.K):
            for i in range(n):
                for ring, c in tile(i, k, w):
                    out.setdefault(o.tone(w, k, c, dim), []).append([p(i + a, k + b) for a, b in ring])
        for c, R in out.items():
            P = _clip(_union(_polys(R)), o.page, AND)
            _put(doc, layer, _clip(P, region, AND) if region is not None else P, c)

    def _tiles_far(o, doc, w, tile, region, dim, layer, p, n):
        """The walls in a video. Tiles that get very small turn into the colour they have together, so nothing far away flickers."""
        m = min(o.W, o.H)
        side = o.H if w in (0, 3) else o.W
        k0, k1 = math.floor(o.run - o.lim), math.ceil(o.K + o.run - 0.01)
        row = {}

        def mean(k):
            if k not in row:
                q, t = [0.0, 0.0, 0.0], 0.0
                for i in range(4):
                    for ring, c in tile(i, k, w):
                        a = abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]))) + 1e-9
                        t += a
                        for z in range(3):
                            q[z] += a * int(c[1 + 2 * z:3 + 2 * z], 16)
                row[k] = [z / t for z in q]
            return row[k]
        zed = lambda k: o.f / (o.f + max(-o.lim, k - o.run) * o.t)
        cut = lambda P: _clip(P, region, AND) if P and region is not None else P
        todo = []
        for k in range(k1 - 1, k0 - 1, -1):                                   # first the one colour of every row
            R = [mean(z) for z in range(k - 2, k + 3)]
            grey = "#%02X%02X%02X" % tuple(round(sum(r[z] for r in R) / 5) for z in range(3))
            size = min(o.ty * zed(k + 0.5), side * 0.5 * (zed(k) - zed(k + 1))) / m * 1080
            f = min(1.0, max(0.0, (size - 2.0) / 8.0))
            f = f * f * (3 - 2 * f)
            if k + 1 - o.run > -o.lim + 0.02:
                Q = _polys([[p(0, k - 1), p(n, k - 1), p(n, k + 1), p(0, k + 1)]])[0]                # under the next row as well, so nothing shows between
                if abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(Q, Q[1:] + Q[:1]))) > 200:
                    _put(doc, layer, cut(_clip([Q], o.page, AND)), o.tone(w, k, grey, dim))
            if f >= 0.02:
                todo.append((k, grey, f))
        for k, grey, f in todo:                                               # then the tiles, a hair too large, so no line shows between them
            out = {}
            for i in range(n):
                for ring, c in tile(i, k, w):
                    out.setdefault(c, []).append([p(i + a, k + b) for a, b in ring])
            for c, L in out.items():
                Q = [q for q in _polys(L) if abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]))) > 200]
                P = _clip(_off(_union(Q), m / 1080 * 0.45), o.page, AND) if Q else []
                if P:
                    _put(doc, layer, cut(P), o.tone(w, k, mix(grey, c, f), dim))

    def fly(o, period, secs):
        """In a video we move along: after `period` tiles everything looks as before. The end lies far off, and there is no
        frame in front: the walls run past us."""
        if anim.t() is not None:
            o.more, o.run = period, (anim.t() * anim.per_loop(secs) % 1.0) * period
            o.K0, o.K = 4 * o.K, 300
            o.lim = o.f / o.t * 0.42
            o.fog = mix(o.deep, "#000000", 0.45)                              # always darker than the walls, never a glow

    def front(o, doc, tile):
        """The frame that faces us, one tile wide."""
        if o.more:
            return
        out = {}
        for i in range(o.nx):
            for j in range(o.ny):
                if min(i, j, o.nx - 1 - i, o.ny - 1 - j) == 0:
                    for ring, c in tile(i, j, 4):
                        out.setdefault(c, []).append([((i + a) * o.tx, (j + b) * o.ty) for a, b in ring])
        for c, R in out.items():
            _put(doc, "Frame", _clip(_union(_polys(R)), o.page, AND), c)

    def end(o, doc, tile=None, plain=None):
        a, b = o.at(1, 1, o.K + o.run), o.at(o.nx - 1, o.ny - 1, o.K + o.run)
        P = _polys([[a, (b[0], a[1]), b, (a[0], b[1])]])
        if plain:
            _put(doc, "End", P, plain)
            return
        n, q = (o.nx - 2) // 2, (o.ny - 2) // 2
        out = {}
        for i in range(n):
            for j in range(q):
                for ring, c in tile(i, j, 4):
                    out.setdefault(mix(c, o.deep, 0.5), []).append([(a[0] + (b[0] - a[0]) * (i + x) / n, a[1] + (b[1] - a[1]) * (j + y) / q) for x, y in ring])
        for c, R in out.items():
            _put(doc, "End", _clip(_union(_polys(R)), o.page, AND), c)


def _pin(C, how="pin"):
    """A square of four triangles."""
    T = [[(0, 0), (1, 0), (0.5, 0.5)], [(1, 0), (1, 1), (0.5, 0.5)], [(1, 1), (0, 1), (0.5, 0.5)], [(0, 1), (0, 0), (0.5, 0.5)]]
    turn = {"pin": lambda i, j: 0, "slant": lambda i, j: (i + j) % 4, "star": lambda i, j: (i % 2) + 2 * (j % 2)}[how]
    return lambda i, j, w: [(T[q], C[(q + turn(i, j)) % 4]) for q in range(4)]


SQ = [(0, 0), (1, 0), (1, 1), (0, 1)]


def _circ(x, y, r, a=0.0, b=TAU, n=28):
    return [(x + r * math.cos(a + (b - a) * q / n), y + r * math.sin(a + (b - a) * q / n)) for q in range(n + (0 if b - a > 6.2 else 1))]


def _tile(kind, C):
    a, b, c, d = C
    if kind == "pin":
        return _pin(C, "pin")
    if kind == "star":
        return _pin(C, "star")

    def f(i, j, w):
        q = (i + j) % 2
        bg, fg = (a, b) if q else (b, a)
        if kind == "disc":
            return [(SQ, bg), (_circ(0.5, 0.5, 0.4), c), (_circ(0.5, 0.5, 0.17), d)]
        if kind == "stripe":
            return [(SQ, a), ([(0, 0), (1, 0), (1, 0.25), (0, 0.25)], b), ([(0, 0.5), (1, 0.5), (1, 0.75), (0, 0.75)], c)]
        if kind == "check":
            return [(SQ, bg), ([(0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)], fg), ([(0.5, 0.5), (1, 0.5), (1, 1), (0.5, 1)], fg)]
        if kind == "round":
            x, t = ((0, 0), 0) if (i * 7 + j * 3) % 4 == 0 else ((1, 0), 1) if (i * 7 + j * 3) % 4 == 1 else ((1, 1), 2) if (i * 7 + j * 3) % 4 == 2 else ((0, 1), 3)
            return [(SQ, bg), ([x] + _circ(*x, 1.0, t * math.pi / 2, (t + 1) * math.pi / 2, 18), c if q else d), ([x] + _circ(*x, 0.45, t * math.pi / 2, (t + 1) * math.pi / 2, 12), bg)]
        if kind == "diamond":
            return [(SQ, a), ([(0.5, 0), (1, 0.5), (0.5, 1), (0, 0.5)], c if q else d), ([(0.5, 0.25), (0.75, 0.5), (0.5, 0.75), (0.25, 0.5)], b)]
        if kind == "nest":
            e = [(0, a), (0.17, b), (0.33, c)]
            return [([(z, z), (1 - z, z), (1 - z, 1 - z), (z, 1 - z)], k) for z, k in e]
        if kind == "chevron":
            return [(SQ, a), ([(0, 0), (0.5, 0.5), (1, 0), (1, 0.4), (0.5, 0.9), (0, 0.4)], b if q else c)]
        return [(SQ, bg), ([(0, 0), (1, 0), (0, 1)], c if q else d)]          # "half"
    return f


KINDS = ["pin", "disc", "stripe", "check", "round", "diamond", "nest", "chevron", "half", "star"]


# ---------------------------------------------------------------- beams in the corridor
def tunnel_beams(rng, W, H, pal=None):
    C, deep, B = _colors(rng, ROOM)
    doc = Doc(W, H, deep)
    ch, m = rng.choice, min(W, H)
    o = Room(rng, W, H, ch([10, 12]), 18, rng.sample(C, 4), deep)
    how = ch(["pin", "pin", "star", "slant"])
    tile = _pin([mix(c, deep, 0.2) for c in o.C], how)                        # the walls step back a little, so the beams stand out
    # ---- beams: right angled walks from wall to wall, in tiles
    x1, y1 = o.nx - 2, o.ny - 2
    V = {}
    n = rng.randint(6, 8)
    for b in range(n):
        for _t in range(80):
            k = 2 + round(b * 14 / n) + ch([0, 1])
            a0 = ch([0, 1])
            p = [rng.randint(1, x1), rng.randint(1, y1), k]
            p[a0] = ch([1, x1 if a0 == 0 else y1])
            way = 1 if p[a0] == 1 else -1
            path = [tuple(p)]
            legs = ch([1, 2, 3, 3])
            ax = a0
            for q in range(legs):
                hi = (x1, y1, o.K - 2)[ax]
                L = ch([2, 3, 4, 5]) if q < legs - 1 else 99                  # the last leg runs on to the wall
                for _ in range(L):
                    p[ax] += way
                    if not 1 <= p[ax] <= hi:
                        p[ax] -= way
                        break
                    path.append(tuple(p))
                ax = ch([i for i in (0, 1, 2) if i != ax]) if q < legs - 2 else ch([i for i in (0, 1) if i != ax] or [0])
                way = ch([-1, 1])
            S = set(path)
            if len(S) > 5 and not any((x + a, y + c, z + d) in V for x, y, z in S for a, c, d in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                near = [q for q in S if q[2] < 7]                             # nothing big right in front of the middle
                if not any(abs(q[0] + 0.5 - o.nx / 2) < 2.2 and abs(q[1] + 0.5 - o.ny / 2) < 1.4 for q in near):
                    for q in S:
                        V[q] = b
                    break
    # ---- the room, darker under the beams
    o.end(doc, tile)
    for w in range(4):
        o.tiles(doc, w, tile)
    p, _n = o.wall(0)
    sh = {(x, z) for x, y, z in V}
    R = _union(_polys([[p(x - 1, z), p(x, z), p(x, z + 1), p(x - 1, z + 1)] for x, z in sh]))
    if R:
        o.tiles(doc, 0, tile, _clip(R, o.page, AND), 0.5, "Shadows")
    # ---- beams, the far ones first
    M = Merge(o.page)
    fr, sd, tp = B
    ex, ey = o.vx / o.tx, o.vy / o.ty
    quad = lambda *P: _polys([[o.at(*q) for q in P]])
    for x, y, z in sorted(V, key=lambda q: (-q[2], -abs(q[0] + 0.5 - ex) - abs(q[1] + 0.5 - ey))):
        if (x + 1, y, z) not in V and x + 1 < ex:
            M.put(("s", z, V[x, y, z]), quad((x + 1, y, z), (x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x + 1, y, z + 1)))
        if (x - 1, y, z) not in V and x > ex:
            M.put(("s", z, V[x, y, z]), quad((x, y, z), (x, y + 1, z), (x, y + 1, z + 1), (x, y, z + 1)))
        if (x, y - 1, z) not in V and y > ey:
            M.put(("t", z, V[x, y, z]), quad((x, y, z), (x + 1, y, z), (x + 1, y, z + 1), (x, y, z + 1)))
        if (x, y + 1, z) not in V and y + 1 < ey:
            M.put(("u", z, V[x, y, z]), quad((x, y + 1, z), (x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x, y + 1, z + 1)))
        if (x, y, z - 1) not in V:
            M.put(("f", z, V[x, y, z]), quad((x, y, z), (x + 1, y, z), (x + 1, y + 1, z), (x, y + 1, z)))
    hot = sorted(o.C, key=lambda c: -abs(luminance(c) - luminance(deep)))[:2]                 # most in the loud colour, a few in a tile colour
    sets = [(fr, sd, tp)] * 3 + [(mix(c, "#FFFFFF", 0.12), mix(c, deep, 0.5), mix(c, "#FFFFFF", 0.6)) for c in hot]
    two = [ch(sets) for _ in range(n)]
    for (k, z, b), P in M.pieces(m * 0.0004):
        f, s, t = two[b]
        _put(doc, "Beams", P, mix({"f": f, "s": s, "t": t, "u": mix(s, deep, 0.45)}[k], deep, 0.5 * (z / o.K) ** 1.2))
    o.front(doc, _pin(o.C, how))
    seal(doc, W, H)
    title = "Beams Crossing Inside A Tunnel Of Triangle Tiles, Optical Illusion Corridor With Turning Bars, Colorful Geometric Perspective Art"
    return doc, _out("tunnel_beams", "Beams In The Tunnel", title, ["Op Art Beam Corridor", "Triangle Tunnel With Beams", "Geometric Perspective Room"], "Beams run from wall to wall through a corridor of triangles.", ["op art", "tunnel", "beams", "triangles", "perspective", "optical illusion", "corridor", "3d", "bold", "geometric"], C, deep)


# ---------------------------------------------------------------- sunlight in the corridor
SKY = ["#FFF6D2", "#BEE6FF", "#FFD2B4", "#FFF0A0"]


def tunnel_light(rng, W, H, pal=None):
    C, deep, B = _colors(rng, ROOM)
    doc = Doc(W, H, deep)
    ch, v = rng.choice, rng.uniform
    o = Room(rng, W, H, ch([9, 10]), 34, rng.sample(C, 4), deep)
    tile = _tile(ch(["pin", "pin", "pin", "star", "check", "diamond"]), o.C)
    sun = ch([2, 1])                                                          # the wall with the windows
    o.tones = [("#FFFFFF", 0.0)] * 4
    nx, ny = o.nx - 2, o.ny - 2
    gap = ch([5, 6])
    ww = gap - 2
    h0, h1 = 0.6, ny * v(0.72, 0.84)                                          # window from h0 to h1 above the floor
    if rng.random() < 0.4:
        h0 = ny * 0.3
    run = nx / ny * v(1.0, 1.5)                                               # how far the light travels sideways while it falls
    slip = v(0.1, 0.5) * ch([-1, 1])
    lit = {0: [], 1: [], 2: [], 3: []}
    holes = []
    other = 1 if sun == 2 else 2
    o.fly(gap * (1 if gap % 2 == 0 else 2), 2.8 if gap % 2 == 0 else 4.6)
    p, _ = o.wall(sun)
    fl, _ = o.wall(0)
    ot, _ = o.wall(other)
    away = lambda s: nx - s if sun == 2 else s                                # a place on the floor, counted from the window
    hs = min(h1, nx / run)
    for k in range(1 - (2 * gap if o.more else 0), o.K - ww + o.more + (gap if o.more else 0), gap):
        if o.more and k >= o.K + o.run:
            break
        holes.append((k, k + ww))
        d = lambda h: slip * h
        Q = [(h0 * run, k + d(h0)), (h0 * run, k + ww + d(h0)), (hs * run, k + ww + d(hs)), (hs * run, k + d(hs))]
        if o.more:                                                            # cut off what lies behind us, or beyond the end, before it is drawn
            near = lambda q: _depth(_depth(q, o.run - o.lim * 0.95, 1), o.run + o.K, -1)
            Q = near(Q)
            if len(Q) > 2:
                lit[0].append([fl(away(s), z) for s, z in Q])
            if h1 > hs:
                Q = near([(ny, k + d(hs)), (ny, k + ww + d(hs)), (ny - h1 + hs, k + ww + d(h1)), (ny - h1 + hs, k + d(h1))])
                if len(Q) > 2:
                    lit[other].append([ot(s, z) for s, z in Q])
            continue
        lit[0].append([fl(away(s), max(0, z)) for s, z in Q])
        if h1 > hs:                                                           # what misses the floor climbs the far wall
            up = h1 - hs
            lit[other].append([ot(ny, max(0, k + d(hs))), ot(ny, max(0, k + ww + d(hs))), ot(ny - up, max(0, k + ww + d(h1))), ot(ny - up, max(0, k + d(h1)))])
    sky = ch(SKY)
    o.end(doc, plain=o.fog if o.more else sky)
    grey = mix(deep, max(o.C, key=luminance), 0.3)
    soft = lambda i, k, w: [(r, mix(c, grey, 0.45)) for r, c in tile(i, k, w)]                 # in the shade the tiles come closer to one another
    for w, dim in ((0, 0.5), (1, 0.45), (2, 0.45), (3, 0.62)):
        o.tiles(doc, w, soft, None, dim + (0.12 if w == sun else 0))
        if _solid(_polys(lit[w])):
            R = _clip(_union(_solid(_polys(lit[w]))), o.page, AND)
            o.tones = [("#FFF3C8", 0.34)] * 4
            o.tiles(doc, w, tile, R, 0.0, "Light")
            o.tones = [("#FFFFFF", 0.0)] * 4
    for a, b in reversed(holes):                                              # the windows, with the thickness of the wall
        if o.more and (b - o.run < -o.lim or a - o.run > o.K - 0.1):
            continue
        P = _solid(_polys([[p(ny - h0, a), p(ny - h0, b), p(ny - h1, b), p(ny - h1, a)]]))
        if not P:
            continue
        P = _clip(P, o.page, AND)
        X = (o.nx - 1, o.nx - 0.4) if sun == 2 else (1, 0.4)
        y0, y1 = 1 + ny - h1, 1 + ny - h0
        side = lambda *q: _clip(_solid(_polys([[o.at(*c) for c in q]])), P, AND) if P and _solid(_polys([[o.at(*c) for c in q]])) else []
        jamb = side((X[0], y0, b), (X[1], y0, b), (X[1], y1, b), (X[0], y1, b))
        sill = side((X[0], y1, a), (X[1], y1, a), (X[1], y1, b), (X[0], y1, b))
        head = side((X[0], y0, a), (X[1], y0, a), (X[1], y0, b), (X[0], y0, b))                    # its underside at the top: the sun comes from above, so this one is in the shade
        c = [(mix(o.C[0], deep, 0.6), "#04050B", 0.62, 0.10), (sky, deep, 0.0, 0.35), (o.C[0], deep, 0.25, 0.4), (o.C[2], "#FFFFFF", 0.45, 0.0)]
        c = [mix(p1, p2, z0 + z1 * a / o.K) if not o.more else o.haze(mix(p1, p2, z0 + (0.05 if z1 == 0.4 else 0)), a) for p1, p2, z0, z1 in c]
        _put(doc, "Windows", P, c[0])                                         # the shade lies under all of it: no light shows along the edges
        walls = _union(jamb + sill + head) if jamb + sill + head else []
        _put(doc, "Windows", _clip(P, walls, SUB) if walls and P else P, c[1])
        _put(doc, "Windows", jamb, c[2])
        _put(doc, "Windows", sill, c[3])
    o.front(doc, tile)
    seal(doc, W, H)
    title = "Sunlight Falling Through Windows Into A Tunnel Of Geometric Tiles, Long Light Patches On Triangle Floor, Colorful Perspective Hallway"
    return doc, _out("tunnel_light", "Sunlight In The Tunnel", title, ["Sunlit Geometric Corridor", "Hallway With Light Patches", "Triangle Tile Hallway"], "Windows throw hard sunlight over a corridor of tiles.", ["sunlight", "tunnel", "corridor", "triangles", "tiles", "perspective", "light and shadow", "windows", "architecture", "op art"], C, deep)


# ---------------------------------------------------------------- another tile on every wall
def tile_tunnel(rng, W, H, pal=None):
    C, deep, B = _colors(rng, ROOM)
    doc = Doc(W, H, deep)
    ch = rng.choice
    bay = ch([4, 5])
    o = Room(rng, W, H, ch([8, 10]), bay * 4, rng.sample(C, 4), deep)
    how = ch(["walls", "bays", "both"])
    K = rng.sample(KINDS, len(KINDS))
    T = [_tile(k, rng.sample(o.C, 4)) for k in K]
    solid = _tile("pin", o.C)

    def tile(i, k, w):
        k %= 4 * bay
        if how != "walls" and k % bay == 0:                                   # a ring of plain bars between two bays
            return [(SQ, o.C[(i + k // bay) % 4])]
        q = w if how == "walls" else k // bay if how == "bays" else k // bay * 3 + w
        return T[q % len(T)](i, k, w)
    o.fly(4 * bay if how != "walls" else 4, 9 if how != "walls" else 1.9)
    o.end(doc, solid, o.fog if o.more else None)
    for w in range(4):
        o.tiles(doc, w, tile)
    o.front(doc, T[5] if how == "walls" else solid)
    seal(doc, W, H)
    names = {"pin": "Triangles", "disc": "Discs", "stripe": "Stripes", "check": "Checkers", "round": "Quarter Circles", "diamond": "Diamonds", "nest": "Nested Squares", "chevron": "Chevrons", "half": "Half Squares", "star": "Stars"}
    title = f"Geometric Tunnel With A Different Pattern On Every Wall, {names[K[0]]}, {names[K[1]]} And {names[K[2]]} In Perspective, Bold Op Art Room"
    return doc, _out("tile_tunnel", "Tunnel Of Many Tiles", title, ["Patterned Perspective Room", "Geometric Tile Corridor", "Op Art Pattern Tunnel"], "Every wall of the corridor has its own geometric tile.", ["op art", "tunnel", "tiles", "pattern", "perspective", "geometric", "corridor", "patchwork", "bold", "room"], C, deep)


# ---------------------------------------------------------------- a corridor of pipes
PIPE = [("#0E2540", ["#1D3BFF", "#1D3BFF", "#FFE14D", "#FF2E1F"], ["#FF2E1F", "#FFE14D", "#FFFFFF", "#1D3BFF"]), ("#F4F1E8", ["#141428", "#E6323C", "#FFB43C", "#FFFFFF"], ["#141428", "#1E64DC", "#64C8E6", "#FFFFFF"]), ("#1A0A2E", ["#5A1EB4", "#FF3CA0", "#FFC878", "#FFFFFF"], ["#1E3CB4", "#28C8DC", "#C8FFF0", "#FFFFFF"]),
        ("#0A0A0C", ["#50505A", "#F0F0F0", "#FF5A1E", "#A02D0A"], ["#3C3C46", "#A0A0AA", "#FFFFFF", "#787882"]), ("#0A3C3C", ["#062828", "#1ED2A0", "#F0FFC8", "#FF7850"], ["#062828", "#FF7850", "#FFDCA0", "#FFFFFF"]), ("#FFD9D0", ["#7A1440", "#E63C6E", "#FFFFFF", "#3C50DC"], ["#1E1E6E", "#3C50DC", "#FFFFFF", "#E63C6E"])]


def truss_tunnel(rng, W, H, pal=None):
    bg, R1, R2 = _colors(rng, PIPE)
    doc = Doc(W, H, bg)
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    page = _page(W, H)
    how = ch(["box", "box", "hex", "oct"])
    f = m * v(0.75, 1.0)
    vx, vy = W / 2 + W * v(-0.05, 0.05), H / 2 + H * v(-0.05, 0.05)
    s = m / ch([2, 3])                                                        # one bay
    if how == "box":
        nx, ny = max(2, round(W * 1.0 / s)), max(2, round(H * 1.0 / s))
        a, b = W * 0.47, H * 0.47
        ring = [(-a + 2 * a * i / nx, -b) for i in range(nx)] + [(a, -b + 2 * b * i / ny) for i in range(ny)] + [(a - 2 * a * i / nx, b) for i in range(nx)] + [(-a, b - 2 * b * i / ny) for i in range(ny)]
    else:
        n = 6 if how == "hex" else 8
        k = ch([1, 2])
        ax, by = W * 0.49, H * 0.49
        if n == 6:
            ax = by = m * 0.6
        V = [(ax * math.cos(TAU * (i + 0.5) / n), by * math.sin(TAU * (i + 0.5) / n)) for i in range(n)]
        ring = [(V[i][0] + (V[(i + 1) % n][0] - V[i][0]) * j / k, V[i][1] + (V[(i + 1) % n][1] - V[i][1]) * j / k) for i in range(n) for j in range(k)]
    N = len(ring)
    spin = ch([0, 0, 0.09, -0.13]) if how != "box" else ch([0, 0, 0.05])
    K = 10

    def at(p, k):
        z = f / (f + k * s * 0.9)
        c, q = math.cos(spin * k), math.sin(spin * k)
        return vx + (p[0] * c - p[1] * q) * z, vy + (p[0] * q + p[1] * c) * z, z
    sun = ch(R1[1:])
    x, y, z = at((0, 0), K + 6)
    r = min(math.hypot(at(p, K)[0] - vx, at(p, K)[1] - vy) for p in ring)
    for i in range(24):                                                       # a light at the far end
        t = i / 24
        _put(doc, "Light", _polys([_ell(vx, vy, r * (1.7 - 1.2 * t), r * (1.7 - 1.2 * t), n=80)]), blend([bg, mix(bg, sun, 0.5), sun, mix(sun, "#FFFFFF", 0.6)], (i + 1) / 24))
    w0 = m * v(0.03, 0.038)
    S = []
    for k in range(K + 1):
        for i in range(N):
            a, b = ring[i], ring[(i + 1) % N]
            S.append((k + 0.02, (a, k), (b, k), 1.0, 0 if k % 2 == 0 else 1))
            S.append((k + 0.01, (a, k), None, 0, 0))                          # the joint, once every pipe of the ring is there
            if k < K:
                S.append((k + 0.5, (a, k), (a, k + 1), 1.0, 0))
                p, q = ((a, k), (b, k + 1)) if (i + k) % 2 == 0 else ((b, k), (a, k + 1))
                S.append((k + 0.55, p, q, 0.72, 1))
    S.sort(key=lambda q: -q[0])

    def pipe(A, B, w, ramp, fog):
        d = math.hypot(B[0] - A[0], B[1] - A[1])
        if d < 0.3:
            return
        nx_, ny_ = -(B[1] - A[1]) / d, (B[0] - A[0]) / d
        if nx_ < -0.05 or (abs(nx_) <= 0.05 and ny_ < 0):                     # the light always falls on the same side
            nx_, ny_ = -nx_, -ny_
        wa, wb = w * A[2], w * B[2]

        def strip(p, q, c, cut=0.0):
            ux, uy = (B[0] - A[0]) * cut, (B[1] - A[1]) * cut
            Q = [(A[0] + ux + nx_ * wa * p, A[1] + uy + ny_ * wa * p), (B[0] - ux + nx_ * wb * p, B[1] - uy + ny_ * wb * p), (B[0] - ux + nx_ * wb * q, B[1] - uy + ny_ * wb * q), (A[0] + ux + nx_ * wa * q, A[1] + uy + ny_ * wa * q)]
            _put(doc, "Pipes", _clip(_polys([Q]), page, AND), c)
        strip(-0.78, 0.78, bg, 0.1)
        n = len(ramp)
        for i, c in enumerate(ramp):
            strip(-0.5 + i / n, 0.5, mix(c, bg, fog))
    for d, (p, k0), far, w, kind in S:
        A = at(p, k0)
        if far is None:
            for e, c in ((0.95, R1[0]), (0.55, R1[2]), (0.24, R1[0])):
                _put(doc, "Pipes", _clip(_polys([_ell(A[0], A[1], w0 * A[2] * e, w0 * A[2] * e, n=26)]), page, AND), mix(c, bg, 0.55 * (d / K)))
            continue
        B = at(*far)
        if max(A[0], B[0]) < -w0 * 2 or min(A[0], B[0]) > W + w0 * 2 or max(A[1], B[1]) < -w0 * 2 or min(A[1], B[1]) > H + w0 * 2:
            continue
        pipe(A, B, w0 * w, (R1, R2)[kind], 0.55 * (d / K))
    seal(doc, W, H)
    title = "Tunnel Built From A Framework Of Striped Pipes, Steel Truss Corridor In Perspective With A Light At The End, Geometric Line Art"
    return doc, _out("truss_tunnel", "Pipe Framework Tunnel", title, ["Truss Corridor Perspective", "Striped Pipe Tunnel", "Geometric Scaffold Tunnel"], "A corridor made only of pipes, with a light at its end.", ["tunnel", "truss", "pipes", "framework", "perspective", "scaffold", "line art", "structure", "engineering", "geometric"], [R1[1], R1[2], R1[3], R2[1]], bg)


# ---------------------------------------------------------------- beams with patterns on them
def _maze(rng, W, H, e, s, kind):
    """Cubes on a grid that make up beams: {cube: which beam}, and the way from the grid to the page."""
    ch, v, m = rng.choice, rng.uniform, min(W, H)
    n = {"cross": ch([3, 4, 5]), "cage": ch([3, 4, 5]), "both": ch([5, 6])}.get(kind, 0)
    if n:                                                                     # one big thing that fills the page
        s = 0.92 * (m - 2 * e) / (1.03 * (2 * n + 1) if kind == "cross" else 1.66 * (2 * n + 1) if kind == "cage" else 1.66 * (2 * n - 3))
    az, el = (v(0.55, 1.0), v(0.34, 0.52)) if kind == "maze" else (math.pi / 4 + v(-0.12, 0.12), v(0.52, 0.66))
    X, Y, Z = (math.sin(az) * s, math.cos(az) * math.sin(el) * s), (-math.cos(az) * s, math.sin(az) * math.sin(el) * s), -math.cos(el) * s
    V = {}
    at = lambda x, y, z, ox=0, oy=0: (W / 2 + X[0] * x + Y[0] * y, H / 2 + X[1] * x + Y[1] * y + Z * z)
    near = lambda p: (p[0] * math.cos(az) + p[1] * math.sin(az)) * math.cos(el) + p[2] * math.sin(el)
    inside = lambda p, k=0.0: e + W * k < at(*p)[0] < W - e - W * k and e + H * k < at(*p)[1] < H - e - H * k
    if kind == "maze":
        N = int(max(W, H) / s) + 3
        cols, rows = max(2, round(W / m * 2)), max(2, round(H / m * 2))
        spots = [((i + 0.5) / cols, (j + 0.5) / rows) for i in range(cols) for j in range(rows)]
        rng.shuffle(spots)
        for b, (su, sw) in enumerate(spots):
            for _ in range(500):
                p = tuple(3 * rng.randint(-N // 3, N // 3) for _ in range(3))
                if inside(p, 0.06) and abs(at(*p)[0] / W - su) < 0.6 / cols and abs(at(*p)[1] / H - sw) < 0.6 / rows and p not in V:
                    break
            else:
                continue
            a0 = None
            for leg in range(rng.randint(3, 6)):
                a = ch([i for i in range(3) if i != a0])
                a0, d = a, ch([-1, 1])
                if not inside(tuple(c + (d * 6 if i == a else 0) for i, c in enumerate(p))):
                    d = -d
                L = 27 if leg == 0 and rng.random() < 0.6 else 3 * rng.randint(2, 4)
                for i in range(L + 1):
                    V.setdefault(tuple(c + (d * i if j == a else 0) for j, c in enumerate(p)), b)
                p = tuple(c + (d * L if j == a else 0) for j, c in enumerate(p))
    else:
        def cross(c, n, b):
            for i in range(-n, n + 1):
                for a in range(3):
                    V.setdefault(tuple(q + (i if j == a else 0) for j, q in enumerate(c)), b)

        def cage(c, n, b):                                                    # the twelve edges of a cube
            for i in range(-n, n + 1):
                for p in (-n, n):
                    for q in (-n, n):
                        for t in ((i, p, q), (p, i, q), (p, q, i)):
                            V.setdefault(tuple(a + d for a, d in zip(c, t)), b)
        if kind == "cross":
            cross((0, 0, 0), n, 0)
        elif kind == "cage":
            cage((0, 0, 0), n, 0)
            if n > 4:
                cage((0, 0, 0), n - 3, 1)
        elif kind == "both":
            cross((0, 0, 0), n, 0)
            cage((0, 0, 0), n - 2, 1)
        else:                                                                 # a lattice of crosses in one layer after the other
            q = 6
            for i in range(-4, 5):
                for j in range(-4, 5):
                    c = (q * i, q * j, 0)
                    if inside(c, -0.3):
                        cross(c, 2, (i + 2 * j) % 3)
    keep = {p: b for p, b in V.items() if -s * 2 < at(*p)[0] < W + s * 2 and -s * 3 < at(*p)[1] < H + s * 3}
    return keep, at, near


def _cube_sides(V, p, at):
    x, y, z = p
    F = []
    if (x, y, z + 1) not in V:
        F.append((0, [(x, y, z + 1), (x + 1, y, z + 1), (x + 1, y + 1, z + 1), (x, y + 1, z + 1)]))
    if (x, y + 1, z) not in V:
        F.append((1, [(x, y + 1, z + 1), (x + 1, y + 1, z + 1), (x + 1, y + 1, z), (x, y + 1, z)]))
    if (x + 1, y, z) not in V:
        F.append((2, [(x + 1, y + 1, z + 1), (x + 1, y, z + 1), (x + 1, y, z), (x + 1, y + 1, z)]))
    return [(k, [at(*q) for q in r]) for k, r in F]


def tile_beams(rng, W, H, pal=None):
    C, deep, B = _colors(rng, ROOM)
    ch, m = rng.choice, min(W, H)
    C = rng.sample(C, 4)
    lightest = max(C, key=luminance)
    bg = ch([deep, mix(lightest, "#FFFFFF", 0.35), deep])
    doc = Doc(W, H, bg)
    n = ch([14, 16])
    nx, ny = 2 * round(W / m * n / 2), n
    tx, ty = W / nx, H / ny
    e = (tx + ty) / 2
    kind = ch(["maze", "maze", "maze", "both", "cage"])
    V, at, near = _maze(rng, W, H, e, m * ch([0.062, 0.075]) if kind == "maze" else m * 0.062, kind)
    view = _polys([[(tx, ty), (W - tx, ty), (W - tx, H - ty), (tx, H - ty)]])
    tones = [("#FFFFFF", 0.4), ("#FFFFFF", 0.0), (deep, 0.42)]
    M = Merge(view)
    for p in sorted(V, key=near):
        for k, Q in _cube_sides(V, p, at):
            o = (sum(q[0] for q in Q) / 4, sum(q[1] for q in Q) / 4)
            whole = _clip(_polys([Q]), view, AND)
            if not whole:
                continue
            M.cut(whole)                                                      # clear the place first, then four triangles
            for i in range(4):
                M.put((k, C[i]), _polys([[Q[i], Q[(i + 1) % 4], o]]), False)
    for k, P in M.pieces(m * 0.0004):
        _put(doc, "Beams", P, mix(k[1], *tones[k[0]]))
    out = {}
    t = _pin(C, ch(["pin", "star"]))                                          # and a frame of the same tiles
    for i in range(nx):
        for j in range(ny):
            if min(i, j, nx - 1 - i, ny - 1 - j) == 0:
                for ring, c in t(i, j, 4):
                    out.setdefault(c, []).append([((i + a) * tx, (j + b) * ty) for a, b in ring])
    for c, R in out.items():
        _put(doc, "Frame", _clip(_union(_polys(R)), _page(W, H), AND), c)
    seal(doc, W, H)
    title = "Beams Covered In Triangle Tiles Crossing In Space Inside A Patterned Frame, Colorful Isometric Op Art, Bold Geometric Poster"
    return doc, _out("tile_beams", "Beams In Triangle Tiles", title, ["Triangle Patterned Beams", "Op Art Isometric Beams", "Geometric Beam Poster"], "Beams turn corners in space, dressed in small triangles.", ["op art", "beams", "triangles", "isometric", "pattern", "frame", "geometric", "tiles", "optical illusion", "bold"], C, bg)


STRIPE = [("#F4F1E8", "#1E28D2", "#A8ACA8", ["#1E28D2", "#E63C32", "#141428"]), ("#0C0C10", "#F4F4EE", "#46465A", ["#F4F4EE", "#FF5A3C", "#3CC8F0"]), ("#FFE650", "#141414", "#FFFFFF", ["#141414", "#E6322D", "#1E46DC"]), ("#101E4A", "#FF7864", "#28376E", ["#FF7864", "#FFDC82", "#64DCDC"]),
          ("#F5D2DC", "#0F5A46", "#FFF5F0", ["#0F5A46", "#E6325A", "#2D3CB4"]), ("#E6321E", "#FFF5DC", "#8C140A", ["#FFF5DC", "#FFC83C", "#FFA0A5"])]


def stripe_beams(rng, W, H, pal=None):
    bg, ink, base, L = _colors(rng, STRIPE)
    doc = Doc(W, H, bg)
    ch, m = rng.choice, min(W, H)
    kind = ch(["cross", "cage", "both", "maze", "maze", "field"])
    s = m * {"cross": 0.105, "cage": 0.07, "both": 0.066, "maze": 0.07, "field": 0.075}[kind]
    V, at, near = _maze(rng, W, H, 0, s, kind)
    page = _page(W, H)
    M = Merge(page)
    many = kind in ("maze", "field", "both", "cage")
    for p in sorted(V, key=near):
        for k, Q in _cube_sides(V, p, at):
            M.put((k, V[p] % 3 if many else 0), _polys([Q]))
    # every way a side can face has its own slant and weight, so the solid shows without any shading
    a = [at(1, 0, 0), at(0, 1, 0), at(0, 0, 0)]
    dx, dy = math.atan2(a[0][1] - a[2][1], a[0][0] - a[2][0]), math.atan2(a[1][1] - a[2][1], a[1][0] - a[2][0])
    looks = ch([[(0.0, 0.42), (0.95, 0.5), (-0.62, 0.68)], [(dx, 0.3), (math.pi / 2, 0.5), (dy, 0.72)], [(math.pi / 2, 0.24), (dx + 0.9, 0.5), (dy - 0.8, 0.7)]])
    step = m * ch([0.011, 0.014, 0.018])
    plain = ch([base, base, bg])
    grid = {k: _stripes(page, looks[k][0], step, looks[k][1]) for k in range(3)}
    for (k, b), P in M.pieces(m * 0.0004):
        _put(doc, "Beams", P, plain)
        c = L[b] if many else ink
        _put(doc, "Stripes", _clip(grid[k], P, AND), c)
    seal(doc, W, H)
    what = {"cross": "Three Beam Cross", "cage": "Nested Cube Frames", "both": "Cross Inside A Cube Frame", "maze": "Maze Of Crossing Beams", "field": "Field Of Crosses"}[kind]
    title = f"{what} Drawn Only With Stripes, Isometric Op Art Construction In Slanted Lines, Minimal Modern Geometric Poster"
    return doc, _out("stripe_beams", "Beams Made Of Stripes", title, ["Striped Isometric Beams", "Line Pattern Construction", "Op Art Striped Structure"], "Three slants of stripes are enough to show the beams.", ["stripes", "isometric", "op art", "beams", "lines", "structure", "minimal", "geometric", "hatching", "poster"], L, bg)


# ---------------------------------------------------------------- hard light, dressed
def sun_tiles(rng, W, H, pal=None):
    doc, i = sun_steps(rng, W, H, pal, dressed=True)
    title = "Stairs, Gates And Columns Covered In Stripes, Checks And Triangles In Hard Sunlight, Patterned Isometric Architecture With Long Shadows"
    cols = i.get("colors") or [doc.background]
    return doc, _out("sun_tiles", "Patterned Stairs In Sunlight", title, ["Patterned Architecture Scene", "Striped Stairs And Shadows", "Playful Isometric Terrace"], "A sunny terrace where every solid wears a pattern.", ["isometric", "stairs", "pattern", "stripes", "checkerboard", "shadow", "sunlight", "architecture", "playful", "postmodern"], cols[:4], doc.background)


STYLES = {"tunnel_beams": "Beams in the tunnel", "tunnel_light": "Sunlight in the tunnel", "tile_tunnel": "Tunnel of many tiles", "truss_tunnel": "Pipe framework tunnel", "tile_beams": "Beams in triangle tiles", "stripe_beams": "Beams made of stripes", "sun_tiles": "Patterned stairs in sunlight"}
GENERATORS = {"tunnel_beams": tunnel_beams, "tunnel_light": tunnel_light, "tile_tunnel": tile_tunnel, "truss_tunnel": truss_tunnel, "tile_beams": tile_beams, "stripe_beams": stripe_beams, "sun_tiles": sun_tiles}
