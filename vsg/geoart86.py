"""Valentine illusions, second part (own designs): hearts that stand still and seem to move. With the edges of vsg/geoart76.py.
  love_vortex - whirls of hearts, a tunnel of hearts, flowers of hearts     love_parade - arrows of love, lips, balloons, linked hearts
  love_beat   - a heart made of hearts, a heart on beating stripes, rays"""
import math

from . import params
from .core import mix
from .geoart import AND, SUB, _put
from .geoart70 import _shape
from .geoart76 import Stage, _hoop
from .geoart78 import _end, _grow, _line, _right
from .geoart79 import FEAST, _say
from .overprint import SC, _clip, _polys, _union

TAU = math.tau
SETS = FEAST["love"]["sets"] + [
    ("Hot Neon Love", "#5A2A6A", ["#2A0A4A", "#7A0FA8", "#E01FB8", "#FF5A8A", "#FFC04A", "#FFF4C8", "#FF8AD0", "#B03AF0"]),
    ("Cherry Mint", "#7AA898", ["#5A0A1F", "#C8143A", "#FF5A6A", "#FFC8B8", "#F4FFF4", "#A8F0D8", "#3AB8A0", "#8A2A4A"]),
    ("Lavender Kiss", "#9A84B8", ["#2A1060", "#5A2AC0", "#9A6AF8", "#E0A8FF", "#FFF0FF", "#FFB0D8", "#F0508A", "#8A1A6A"])]
HEART = _shape("heart", 0.98)


def _start(rng, W, H):
    want = params.get().background
    nm, bg, C = rng.choice(SETS)
    bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.35), "dark": mix(bg, "#000000", 0.45)}.get(want, bg)
    return nm, C, Stage(W, H, bg, C, min(W, H))


def _put_in(S, P, x, y, r, turn=0.0, squash=1.0):
    """The outline P, r large, turned, at (x, y), as clipper polygons."""
    c, s = math.cos(turn), math.sin(turn)
    return _polys([_right([(x + (a * squash * c - b * s) * r, y + (a * squash * s + b * c) * r) for a, b in P])])


def _heart(S, x, y, r, go, ph, hair, turn=0.0, out=0, shade=True, hole=0.0):
    G = _put_in(S, HEART, x, y, r, turn)
    whole = G
    if hole:
        G = _clip(G, _put_in(S, HEART, x, y - r * 0.01, r * hole, turn), SUB)
    flat = (-math.sin(turn), math.cos(turn), r * 2.6) if shade else None
    S.lay(G, x, y, lambda _a, _b: ph, go, hair, None, flat, out)
    return whole


def _stack(S, L):
    """Hearts that lie over one another, the lowest first: [(x, y, r, go, ph, hair, turn, out, hole)]. What is covered shows no edge."""
    G, free, left = [], [], S.wide
    for x, y, r, _go, _ph, hair, turn, _out_, hole in L:
        whole = _put_in(S, HEART, x, y, r, turn)
        G.append(_clip(whole, _put_in(S, HEART, x, y - r * 0.01, r * hole, turn), SUB) if hole else whole)
    for g in G[::-1]:
        free.append(left)
        left = _clip(left, g, SUB)
    for (x, y, r, go, ph, hair, turn, out, _h), g, f in zip(L, G, free[::-1]):
        S.lay(g, x, y, lambda _a, _b, ph=ph: ph, go, hair, None, (-math.sin(turn), math.cos(turn), r * 2.6), out, f)


def _day(S, key, nm, C, what, tell, more=()):
    doc, inf = _end(S, key, nm, C, what, tell, FEAST["love"]["tags"] + list(more))
    return doc, _say(inf, ", Valentine's Day Background")


# ---------------------------------------------------------------- whirls
def love_vortex(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, C, S = _start(rng, W, H)
    m, hair = S.m, S.m * 0.0058
    cx, cy = W / 2, H / 2
    far = math.hypot(W, H) / 2
    lay = ch(["whirl", "whirl", "tunnel", "tunnel", "flower", "flower"])
    if lay == "whirl":                                                        # arms of hearts, small in the middle, large outside
        arms, k = ch([6, 8, 9, 10]), ch([-1, 1])
        q = ch([1.26, 1.30, 1.34])
        bend = ch([0.20, 0.27, 0.34]) * k
        r = m * 0.022
        j, L, full = 0, [], ch([1.45, 1.60, 1.80])
        way = ch([-1, 1])                                                     # they seem to run out along the arms, or in
        lead = math.atan2(bend, math.log(q))                                  # the arms run at this angle to the way out
        while r < far * 1.16:
            for i in range(arms):
                a = TAU * i / arms + bend * j
                x, y = cx + r * math.cos(a), cy + r * math.sin(a)
                z = max(r * TAU / arms * 0.62, r * (q - 1) * full)
                g = a + lead
                L.append((x, y, z, _line(way * math.cos(g), way * math.sin(g)), i / arms * 1.0 + j * 0.10, hair * min(1.5, 0.45 + z / m * 7), g + math.pi / 2, 0, 0.0))
            r *= q
            j += 1
        _stack(S, L[::-1] + [(cx, cy + m * 0.004, m * 0.062, _grow(1), 0.0, hair * 0.75, 0.0, 1, 0.0)])
        what = "Vortex Of Hearts"
    elif lay == "tunnel":                                                     # hearts in hearts, each larger by the same share
        q = ch([1.22, 1.28, 1.36])
        turn = ch([0.0, 0.0, 0.05, -0.05])
        r, j, k = m * 0.045, 0, ch([1, 1, -1])
        _heart(S, cx, cy, r, _grow(k), 0.0, hair * 0.5, 0.0, k)
        n = []
        while r < far * 2.4:
            n.append((r * 1.10, r * 1.10 * (1 + (q - 1) * 0.56), j))
            r *= q
            j += 1
        for a, b, j in n:
            t = turn * j
            G = _clip(_put_in(S, HEART, cx, cy + b * 0.02, b, t), _put_in(S, HEART, cx, cy + a * 0.02, a, t), SUB)
            S.lay(G, cx, cy, lambda _a, _b, j=j: j * 0.13 * k, _grow(k), hair * min(1.7, 0.5 + b / m * 2.0), None, None, k)
        what = "Endless Tunnel Of Hearts"
    else:                                                                     # a flower whose petals are hearts, ring over ring
        n = ch([6, 8, 10])
        rings, L = [], []
        r = m * 0.075
        while r < far * 1.35:
            rings.append(r)
            r *= {6: 1.62, 8: 1.50, 10: 1.40}[n]
        for j in range(len(rings) - 1, -1, -1):                               # the outer ones lie below
            r = rings[j]
            for i in range(n):
                a = TAU * (i + 0.5 * (j % 2)) / n
                z = r * math.tan(math.pi / n) * 1.30
                g = _line(math.cos(a), math.sin(a)) if j % 2 == 0 else _line(-math.cos(a), -math.sin(a))
                L.append((cx + r * math.cos(a), cy + r * math.sin(a), z, g, i / n * 2 + j * 0.21, hair * min(1.5, 0.6 + z / m * 2.2), a + math.pi / 2, 0, 0.0))
        _stack(S, L + [(cx, cy + m * 0.004, m * 0.080, _grow(1), 0.0, hair * 0.8, 0.0, 1, 0.0)])
        what = "Blooming Flower Of Hearts"
    return _day(S, "love_vortex", nm, C, what, "Hearts that stand still and seem to whirl.", ["vortex", "spiral", "tunnel"])


# ---------------------------------------------------------------- things that go by
def _lips(x, y, r, open_=0.10):
    up = [(-1.0, 0.0), (-0.72, -0.20), (-0.42, -0.44), (-0.20, -0.50), (0.0, -0.36), (0.20, -0.50), (0.42, -0.44), (0.72, -0.20), (1.0, 0.0)]
    low = [(1.0, 0.0), (0.70, 0.30), (0.36, 0.50), (0.0, 0.56), (-0.36, 0.50), (-0.70, 0.30), (-1.0, 0.0)]
    in_u = [(-0.86, 0.0), (-0.40, -0.08 - open_ * 0.5), (0.0, -0.03 - open_ * 0.5), (0.40, -0.08 - open_ * 0.5), (0.86, 0.0)]
    in_l = [(0.86, 0.02), (0.40, 0.08 + open_), (0.0, 0.10 + open_), (-0.40, 0.08 + open_), (-0.86, 0.02)]
    f = lambda P: [(x + a * r, y + b * r) for a, b in P]
    return f(_soft(up) + _soft(in_u)[::-1]), f(_soft(low) + _soft(in_l)[::-1])


def _soft(P, n=8):
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)))
    return out + [P[-1]]


def love_parade(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, C, S = _start(rng, W, H)
    m, hair = S.m, S.m * 0.0058
    lay = ch(["arrows", "arrows", "lips", "lips", "balloons", "balloons", "links"])
    if lay == "arrows":                                                       # arrows with a heart for a head, rows that fly against each other
        n = ch([4, 5])
        rows = max(3, round(H / m * n))
        h = H / rows
        L = h * ch([2.75, 3.0])
        cols = math.ceil(W / L) + 2
        for j in range(rows):
            s = 1 if j % 2 == 0 else -1
            y = (j + 0.5) * h
            for i in range(-1, cols):
                x = (i + 0.5 * (j % 2)) * L + L * 0.5
                r = h * 0.40
                ph = i * 0.17 + j * 0.23
                go = _line(float(s), 0.0)
                f = lambda P: [(x + a * s * r, y + b * r) for a, b in P]
                shaft = _polys([_right(f([(-1.72, -0.13), (1.5, -0.13), (1.5, 0.13), (-1.72, 0.13)]))])
                head = _put_in(S, HEART, x + s * 2.05 * r, y, r * 1.0, -s * math.pi / 2)
                vane = lambda e: _polys([_right(f([(e, 0.0), (e - 0.42, -0.58), (e - 0.10, -0.58), (e + 0.32, 0.0), (e - 0.10, 0.58), (e - 0.42, 0.58)]))])
                first = _clip(shaft, _polys([_right(f([(-9, -2), (-1.91 - 0.10, -2), (-1.91 - 0.10, -0.58), (-1.91 + 0.32, 0.0), (-1.91 - 0.10, 0.58), (-1.91 - 0.10, 2), (-9, 2)]))]), AND)      # nothing of the shaft shows on the feathers
                S.lay(_clip(_clip(shaft, head, SUB), first, SUB), x, y, lambda _a, _b, ph=ph: ph + 0.10, _line(0.0, 1.0), hair * 0.55, None, None, 0, _clip(S.wide, _union(_fat(head, hair * 1.2) + _fat(vane(-1.91), hair * 0.9)), SUB))
                for q in range(3):                                            # feathers
                    e = -2.75 + q * 0.42
                    S.lay(vane(e), x, y, lambda _a, _b, ph=ph, q=q: ph + 0.16 - 0.05 * q, go, hair * 0.8)
                S.lay(head, x + s * 2.05 * r, y, lambda _a, _b, ph=ph: ph, go, hair, None, (float(s), 0.0, r * 2.8))
        what = "Flying Love Arrows"
    elif lay == "lips":
        n = ch([3, 4])
        nx, ny = max(2, round(W / m * n * 0.86)), max(2, round(H / m * n * 1.12))
        cw, chh = W / nx, H / ny
        for j in range(-1, ny + 1):
            for i in range(-1, nx + 1):
                x, y = (i + 0.5 + (0.5 if j % 2 else 0.0)) * cw, (j + 0.5) * chh
                r = min(cw * 0.46, chh * 0.76)
                s = 1 if (i + j) % 2 == 0 else -1
                ph = i * 0.13 + j * 0.21
                if (i + j) % 3 == 0:
                    _heart(S, x, y, r * 0.66, _grow(1), ph, hair, 0.0, 1)
                    continue
                up, low = _lips(x, y, r, 0.16)
                S.lay(_polys([_right(up)]), x, y, lambda _a, _b, ph=ph: ph, _line(0.0, -float(s)), hair, None, (0.0, 1.0, r * 2.2))
                S.lay(_polys([_right(low)]), x, y, lambda _a, _b, ph=ph: ph + 0.12, _line(0.0, float(s)), hair, None, (0.0, -1.0, r * 2.2))
        what = "Kissing Lips And Hearts"
    elif lay == "balloons":                                                   # they seem to rise; strings below them
        spots = []
        for _ in range(4000):
            r = m * ch([0.15, 0.12, 0.10, 0.08, 0.065])
            x, y = v(-0.02, 1.02) * W, v(-0.06, 1.08) * H
            if all(abs(x - a) > (r + q) * 0.98 or (y - b if y > b else b - y) > (r + q) * 1.12 for a, b, q in spots):
                spots.append((x, y, r))
            if len(spots) > 26 * (W * H / m / m) ** 0.8:
                break
        taken = _union([p for x, y, r in spots for p in _put_in(S, HEART, x, y, r * 1.02)])
        low = max(b for _a, b in HEART)
        lean = [v(-0.14, 0.14) for _ in spots]
        at = lambda i, a, b: (spots[i][0] + (a * math.cos(lean[i]) - b * math.sin(lean[i])) * spots[i][2], spots[i][1] + (a * math.sin(lean[i]) + b * math.cos(lean[i])) * spots[i][2])
        for i, (_x, _y, r) in enumerate(spots):                               # the string hangs from the knot, and that sits on the point of the balloon
            x0, y0 = at(i, 0.0, low + 0.10)
            L = [(x0 + r * 0.13 * math.sin(q * 0.375) * min(1.0, q / 6) * (1 if i % 2 else -1), y0 + r * 0.10 * q) for q in range(21)]
            w = m * 0.0022
            string = _polys([_right([(a - w, b) for a, b in L] + [(a + w, b) for a, b in L[::-1]])])
            _put(S.doc, "Shapes", _clip(_clip(string, S.page, AND), taken, SUB), mix(S.doc.background, "#FFFFFF" if i % 2 else C[0], 0.55))
        S.doc.layer("Shine")
        for i, (x, y, r) in enumerate(spots):
            _heart(S, x, y, r, _line(0.0, -1.0), i * 0.29, hair * (0.75 + r / m * 3), lean[i])
            S.lay(_polys([_right([at(i, -0.075, low + 0.12), at(i, 0.0, low - 0.05), at(i, 0.075, low + 0.12)])]), *at(i, 0.0, low + 0.06), lambda _a, _b, i=i: i * 0.29 + 0.1, _line(0.0, -1.0), hair * 0.5)
            shine = [at(i, -0.46 + 0.104 * math.cos(a) - 0.05 * math.sin(a), -0.42 + 0.10 * math.sin(a) - 0.07 * math.cos(a)) for a in (TAU * z / 40 for z in range(40))]
            _put(S.doc, "Shine", _clip(_polys([_right(shine)]), S.page, AND), mix(C[5], "#FFFFFF", 0.7))
        what = "Rising Heart Balloons"
    else:                                                                     # rows of hearts linked in one another, turning against each other
        n = ch([3, 4])
        rows = max(2, round(H / m * n))
        h = H / rows
        r = h * 0.47
        dx = r * 1.42
        for j in range(rows):
            s = 1 if j % 2 == 0 else -1
            y = (j + 0.5) * h
            N = math.ceil(W / dx) + 3
            rings, small = [], 0.72
            for i in range(-1, N):
                x = (i - 0.25 * (j % 2)) * dx
                rings.append((x, _clip(_put_in(S, HEART, x, y, r), _put_in(S, HEART, x, y - r * 0.015, r * small), SUB)))
            for i, (x, G) in enumerate(rings):                                # over on one side, under on the other
                if i + 1 < len(rings):
                    half = _polys([[(x, y - h), (x + 3 * r, y - h), (x + 3 * r, y - r * 0.22), (x, y - r * 0.22)]])
                    G = _clip(G, _clip(_fat(rings[i + 1][1], m * 0.006), half, AND), SUB)
                if i:
                    half = _polys([[(x - 3 * r, y - r * 0.22), (x, y - r * 0.22), (x, y + h), (x - 3 * r, y + h)]])
                    G = _clip(G, _clip(_fat(rings[i - 1][1], m * 0.006), half, AND), SUB)
                S.lay(G, x, y, lambda _a, _b, i=i: i * 0.16 + j * 0.2, _line(float(s), 0.0), hair * 0.95)

        what = "Chains Of Linked Hearts"
    return _day(S, "love_parade", nm, C, what, "Signs of love that stand still and seem to pass by.", ["cupid", "arrow", "lips", "kiss", "balloons"])


def _fat(G, d):
    import pyclipper as pc
    o = pc.PyclipperOffset(2.0, 0.05 * SC)
    o.AddPaths(G, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    return o.Execute(d * SC)


# ---------------------------------------------------------------- beating
def love_beat(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, C, S = _start(rng, W, H)
    m, hair = S.m, S.m * 0.0056
    cx, cy = W / 2, H / 2
    lay = ch(["mosaic", "mosaic", "stripes", "stripes", "rays", "rays"])
    R = m * 0.45
    big = _put_in(S, HEART, cx, cy + m * 0.01, R)
    ring = _clip(_put_in(S, HEART, cx, cy + m * 0.01, R * 1.10), big, SUB)   # a hoop that hides where the two meet
    rim = _put_in(S, HEART, cx, cy + m * 0.01, R * 1.10)
    inner, outer = _fat(big, -hair * 0.96), _clip(S.wide, _fat(rim, hair * 0.96), SUB)
    if lay == "mosaic":                                                       # a large heart out of small ones, heart in heart: these swell, those round it shrink
        gap = m / ch([15, 17, 19])
        Y0, near = cy + m * 0.01, {}
        line = [(a, b) for a, b in HEART]
        _heart(S, cx, Y0, gap * 0.52, _grow(1), 0.5, hair * 0.7, 0.0, 1, False)
        n = max(1, round(R / gap))
        for k in [*range(n, 0, -1), *range(n + 2, int(math.hypot(W, H) * 1.1 / gap))]:    # its outline first
            r = k * R / n
            z = gap * 0.49 if k <= n else gap * 0.27
            D = [0.0]
            for a, b in zip(line, line[1:] + line[:1]):
                D.append(D[-1] + math.dist(a, b) * r)
            half = D[-1] / 2                                                  # along one side from the notch down to the point; the other is its mirror
            cnt = max(1, round(half / (gap * 1.02)))
            for i in range(cnt + 1):
                want, q = half * i / cnt, 0
                while q < len(line) // 2 and D[q + 1] < want:
                    q += 1
                a, b = line[q % len(line)], line[(q + 1) % len(line)]
                f = min(1.0, (want - D[q]) / (D[q + 1] - D[q] + 1e-9))
                x, y = (a[0] + (b[0] - a[0]) * f) * r, (a[1] + (b[1] - a[1]) * f) * r
                for g in ((1,) if i in (0, cnt) else (1, -1)):
                    X, Y, d = cx + g * x, Y0 + y, math.hypot(x, y) + 1e-6
                    c = (int(X // gap), int(Y // gap))
                    if d < gap * 0.8 or any(math.hypot(X - a, Y - b) < gap * 0.90 for u in (-1, 0, 1) for w in (-1, 0, 1) for a, b in near.get((c[0] + u, c[1] + w), ())):
                        continue                                              # no room left
                    near.setdefault(c, []).append((X, Y))
                    if not (-gap < X < W + gap and -gap < Y < H + gap):
                        continue
                    e = 1 if k <= n else -1
                    _heart(S, X, Y, z, _line(e * g * x / d, e * y / d), 0.5 - k * 0.075 if k <= n else k * 0.06, hair * (0.8 if k <= n else 0.6), 0.0, 0, False)
        what = "Beating Heart Made Of Hearts"
    elif lay == "stripes":                                                    # stripes that run one way behind it and the other way in it
        an = ch([0.0, math.pi / 4, -math.pi / 4, math.pi / 2])
        w = m / ch([14, 17, 20])
        nx_, ny_ = math.cos(an + math.pi / 2), math.sin(an + math.pi / 2)
        far = math.hypot(W, H)
        n = int(far / w / 2) + 2
        for part in (0, 1):                                                   # in the heart they lie across
            px, py = (-ny_, nx_) if part else (nx_, ny_)
            for i in range(-n, n + 1):
                o = (i + 0.5) * w
                bar = _polys([_right([(cx + px * (o + a) - py * b, cy + py * (o + a) + px * b) for a, b in ((-w * 0.27, -far), (w * 0.27, -far), (w * 0.27, far), (-w * 0.27, far))])])
                G = _clip(bar, big, AND) if part else _clip(bar, rim, SUB)
                if G:
                    k = 1 if part else (1 if o > 0 else -1)
                    S.lay(G, cx, cy, lambda _a, _b, i=i: i * 0.11 * k + 0.5 * part, _line(k * px, k * py), hair * 0.9, None, None, 0, inner if part else outer)
        S.lay(ring, cx, cy, lambda _a, _b: 0.3, _grow(1), hair, None, None, 1)
        what = "Heart On Sliding Stripes"
    else:                                                                     # wedges that seem to turn, one way outside and the other inside
        n = ch([24, 30, 36])
        far = math.hypot(W, H)
        k = ch([-1, 1])
        hub = _polys([_hoop_at(cx, cy, m * 0.050)])
        for i in range(n):
            for part, s in ((0, k), (1, -k)):
                a0 = TAU * (i + 0.5 * part) / n
                a1 = a0 + TAU / n * 0.52
                G = _polys([_right([(cx, cy), (cx + far * math.cos(a0), cy + far * math.sin(a0)), (cx + far * math.cos(a1), cy + far * math.sin(a1))])])
                G = _clip(_clip(G, big, AND), hub, SUB) if part else _clip(G, rim, SUB)
                if G:
                    a = (a0 + a1) / 2
                    S.lay(G, cx, cy, lambda _a, _b, i=i: i / n * 3 * s + 0.45 * part, _line(-math.sin(a) * s, math.cos(a) * s), hair * 0.9, None, None, 0, inner if part else outer)
        S.lay(ring, cx, cy, lambda _a, _b: 0.3, _grow(1), hair, None, None, 1)
        _heart(S, cx, cy + m * 0.003, m * 0.036, _grow(1), 0.0, hair * 0.6, 0.0, 1)
        what = "Heart On Turning Rays"
    return _day(S, "love_beat", nm, C, what, "A heart that stands still and seems to beat.", ["heartbeat", "stripes", "rays"])


def _hoop_at(x, y, r):
    return [(x + a, y + b) for a, b in _hoop(r, 90)]


STYLES = {"love_vortex": "Hearts that seem to whirl (motion illusion)", "love_parade": "Arrows, lips, balloons, chains (motion illusion)", "love_beat": "Hearts that seem to beat (motion illusion)"}
GENERATORS = {"love_vortex": love_vortex, "love_parade": love_parade, "love_beat": love_beat}
