"""Whirlpools that carry whole worlds (own designs): a strip of small dotted things is bent by a conformal map, so that it wells up out of one
point and runs down into another, over and over. The strip repeats, so the way never ends:
  whirl_worlds - one, two, four or six whirlpools full of cubes, flowers, aliens, leaves, dancers and stars (type a word)"""
import math

import numpy as np

from . import anim, params
from .core import Doc, Shape, mix
from .geoart import _out
from .geoart78 import _icon
from .geoart80 import _thing
from .moves import FPS, MOVES, pose
from .overprint import SC, _to_path

TAU = math.tau
RAINBOW = ["#FF2A3C", "#FF7A14", "#FFD81E", "#7CF02A", "#1FE05A", "#14E0C8", "#1FB4FF", "#2A5CFF", "#7A3CFF", "#C83CFF", "#FF3CC8", "#FF2A7A"]
SETS = [("Rainbow", RAINBOW), ("Rainbow", RAINBOW), ("Rainbow", RAINBOW), ("Neon", ["#FF2AD8", "#FF5AF0", "#C04AFF", "#7A5AFF", "#3A8AFF", "#1FD8FF", "#4AFFF0", "#1FD8FF", "#3A8AFF", "#7A5AFF", "#C04AFF", "#FF5AF0"]),
        ("Candy", ["#FF6AA8", "#FF9AC8", "#FFC89A", "#FFE88A", "#C8F0A0", "#8AF0D0", "#8AD8FF", "#A8B0FF", "#D0A0FF", "#FFA0F0", "#FF8AC8", "#FF6A8A"]), ("Ember", ["#FF3A14", "#FF6A14", "#FF9A1F", "#FFC83A", "#FFE88A", "#FFFFFF", "#FFE88A", "#FFC83A", "#FF9A1F", "#FF6A14", "#FF3A14", "#D81E2A"]),
        ("Ice", ["#2A6AFF", "#3A9AFF", "#5AC8FF", "#8AE8FF", "#C8F8FF", "#FFFFFF", "#C8F8FF", "#8AE8FF", "#5AC8FF", "#3A9AFF", "#6A7AFF", "#4A5AFF"])]
WHITE, GREY = 100.0, 101.0                                                    # colours outside the round


# ---------------------------------------------------------------- the things: dots (x, y, size, place in the colour round, light) about 1 to every side
def _lines(P, gap):
    """Dots along broken lines [(points, closed)], evenly spaced."""
    out = []
    for Q, shut in P:
        Q = np.asarray(Q + Q[:1] if shut else Q, float)
        d = np.hypot(*np.diff(Q, axis=0).T)
        far = np.concatenate([[0], np.cumsum(d)])
        n = max(2, int(far[-1] / gap) + 1)
        w = np.linspace(0, far[-1], n, endpoint=not shut)
        out.append(np.stack([np.interp(w, far, Q[:, 0]), np.interp(w, far, Q[:, 1])], 1))
    return out


def _dots(P, size, col, light=1.0):
    P = np.asarray(P, float)
    n = len(P)
    return np.stack([P[:, 0], P[:, 1], np.broadcast_to(np.asarray(size, float), n), np.broadcast_to(np.asarray(col, float), n), np.broadcast_to(np.asarray(light, float), n)], 1)


def _solid(kind, t, tilt, c0):
    """A wire body that turns: cube, pyramid pair, ball."""
    if kind == "cube":
        V = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        E = [(i, j) for i in range(8) for j in range(i + 1, 8) if sum(a != b for a, b in zip(V[i], V[j])) == 1]
        V = np.array(V) * 0.56
    elif kind == "gem":
        V = np.array([(0, 0, 1), (0, 0, -1)] + [(math.cos(TAU * i / 5), math.sin(TAU * i / 5), 0) for i in range(5)]) * 0.92
        E = [(a, 2 + i) for a in (0, 1) for i in range(5)] + [(2 + i, 2 + (i + 1) % 5) for i in range(5)]
    else:
        V, E = np.zeros((0, 3)), []
    a, b = TAU * t, tilt
    R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]).T @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]).T
    out = []
    if kind == "globe":
        for q in range(12):
            w = np.linspace(-1.5, 1.5, 24)
            P = np.stack([np.cos(w) * math.cos(TAU * q / 12), np.sin(w), np.cos(w) * math.sin(TAU * q / 12)], 1) @ R * 0.92
            out.append(_dots(P[:, :2], 0.022, q / 12 + c0, np.where(P[:, 2] > 0, 1.0, 0.28)))
        w = np.linspace(0, TAU, 120, endpoint=False)
        return out + [_dots(np.stack([np.cos(w), np.sin(w)], 1) * 0.96, 0.028, WHITE)]
    W = V @ R
    for q, (i, j) in enumerate(E):
        n = 15
        f = np.linspace(0, 1, n)[:, None]
        P = W[i] * (1 - f) + W[j] * f
        out.append(_dots(P[:, :2], 0.026, q / len(E) + c0, 0.45 + 0.55 * np.clip(P[:, 2] + 0.5, 0, 1)))
    # faint threads inside
    for q in range(0, len(V)):
        f = np.linspace(0.1, 0.9, 9)[:, None]
        out.append(_dots((W[q] * f)[:, :2], 0.016, GREY, 0.7))
    return out + [_dots(W[:, :2], 0.055, WHITE)]


def _thing_dots(kind, t, spin, c0, rng):
    """t: 0..1 through the loop; spin: whole turns in it."""
    a = TAU * t * spin
    turn = lambda P: np.asarray(P) @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    if kind in ("cube", "gem", "globe"):
        return _solid(kind, t * spin, 0.5 + rng * 0.5, c0)
    if kind == "rose":                                                        # a flower drawn in one line
        k = 5 + int(rng * 3)
        out = []
        for ring, z in ((1.0, 0.0), (0.66, 0.5)):
            w = np.linspace(0, TAU, 420, endpoint=False)
            q = np.abs(np.cos(k * w / 2 + z * math.pi)) ** 0.7 * ring
            out.append(_dots(turn(np.stack([q * np.cos(w), q * np.sin(w)], 1)), 0.018, w / TAU * 2 + c0 + z * 0.3))
        return out
    if kind == "daisy":                                                       # rays with white tips
        out, n = [], 18
        for q in range(n):
            w = TAU * q / n
            r = np.linspace(0.18, 0.80 + 0.08 * (q % 2), 9)
            out.append(_dots(turn(np.stack([r * math.cos(w), r * math.sin(w)], 1)), 0.020 + 0.026 * r, q / n + c0))
        w = np.linspace(0, TAU, 72, endpoint=False)
        q = 0.93 + 0.055 * np.cos(9 * 2 * w)
        return out + [_dots(turn(np.stack([q * np.cos(w), q * np.sin(w)], 1)), 0.034, WHITE)]
    if kind == "rings":                                                       # dashes round and round, every ring the other way
        out = []
        for z in range(5):
            r = 0.18 + 0.19 * z
            n = 6 + 7 * z
            w = np.repeat(TAU * np.arange(n) / n, 3) + np.tile([-0.03, 0, 0.03], n) / r * 0.9 + a * (1 if z % 2 else -1)
            out.append(_dots(np.stack([r * np.cos(w), r * np.sin(w)], 1), 0.024, np.repeat(np.arange(n) / n, 3) + z * 0.13 + c0))
        return out
    if kind == "galaxy":
        w = np.linspace(0.02, 1, 90)
        out = []
        for q in range(4):
            g = 5.2 * w + TAU * q / 4 - a
            out.append(_dots(np.stack([w * np.cos(g), w * np.sin(g)], 1), 0.014 + 0.020 * w, w * 0.8 + q * 0.25 + c0))
        return out
    if kind == "knot":                                                        # a line that never ends
        w = np.linspace(0, TAU, 460, endpoint=False)
        p, q = ((3, 4), (3, 5), (5, 4))[int(rng * 2.99)]
        return [_dots(np.stack([0.94 * np.sin(p * w + a), 0.94 * np.sin(q * w)], 1), 0.017, w / TAU * 2 + c0)]
    if kind == "dancer":                                                      # someone who walks or runs
        name = "walk" if rng < 0.5 else "run"
        n = MOVES[name][4]
        rounds = max(1, round(anim.seconds() * FPS / n)) if anim.t() is not None else 1
        J = pose(name, (t * rounds + rng) % 1.0 * n / FPS)
        y = math.radians(MOVES[name][1])
        X = np.stack([J[:, 0] * math.cos(y) + J[:, 2] * math.sin(y), J[:, 1] + 0.5], 1) * 1.75
        X[:, 0] -= X[0, 0]
        top = X[2] + (X[3] - X[2]) * 0.85
        L = [(X[[0, 1, 2]], 0.0), (X[[4, 5, 6, 7]], 0.12), (X[[8, 9, 10, 11]], 0.12), (X[[12, 13, 14, 15]], 0.30), (X[[16, 17, 18, 19]], 0.30)]
        out = [_dots(np.concatenate([_lines([([tuple(q) for q in P], False)], 0.040)[0] + np.array([dx, 0]) for dx in (-0.022, 0.022)]), 0.024, z + c0) for P, z in L]
        w = np.linspace(0, TAU, 20, endpoint=False)
        return out + [_dots(top + np.stack([np.cos(w), np.sin(w)], 1) * 0.115, 0.024, WHITE), _dots(top + np.stack([np.cos(w[::2]), np.sin(w[::2])], 1) * 0.055, 0.022, WHITE)]
    if kind in ("alien", "skull", "mushroom", "ghost"):
        parts, D, _L = _icon(kind)
        wag = 0.16 * math.sin(a)
        rot = lambda P: np.asarray(P) @ np.array([[math.cos(wag), math.sin(wag)], [-math.sin(wag), math.cos(wag)]])
        out = []
        for z, (rings, _s, _w) in enumerate(parts):
            for Q in _lines([(list(map(tuple, r)), True) for r in rings], 0.042):
                out.append(_dots(rot(Q), 0.026, (WHITE if z == 0 else 0.3 * z + c0)))
        for z, Q in enumerate(_lines([(list(map(tuple, d)), True) for d in D], 0.042)):
            out.append(_dots(rot(Q), 0.022, z * 0.21 + c0 + np.linspace(0, 0.4, len(Q))))
        return out
    parts, lines = _thing(kind)                                               # leaves, snowflakes, butterflies ...
    out = [_dots(turn(Q), 0.026, np.linspace(0, 0.5, len(Q)) + c0) for Q in _lines([(p, True) for p in parts], 0.042)]
    return out + [_dots(turn(Q), 0.020, WHITE if kind == "snow" else 0.5 + c0) for Q in _lines([(p, False) for p, _w in lines], 0.050)]


def _word(word, n=12):
    """The word in square dots, n rows high, all in one line: x from 0, y round 0, in dots."""
    from PIL import Image, ImageDraw
    from .geoart69 import _letter
    ring = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))
    out, x0 = [], 0.0
    top = None
    for c in word:
        if c == " ":
            x0 += n * 0.45
            continue
        if c == "-":
            y, x = np.mgrid[0:2, 0:6]
            out.append(np.stack([x.ravel() + x0 + 0.5, y.ravel() - 0.5], 1))
            x0 += 8
            continue
        G = _letter(c, "montserrat_bold")[0]
        P = [[(q[0], q[1]) for q in r] for r in G]
        if not P:
            continue
        ys = [y for r in P for _x, y in r]
        xs = [x for r in P for x, _y in r]
        top = top or max(max(ys) - min(ys), 1)
        f = n / top
        w = max(2, round((max(xs) - min(xs)) * f))
        h = max(1, round((max(ys) - min(ys)) * f))
        I = Image.new("L", (w * 8, h * 8), 0)
        d = ImageDraw.Draw(I)
        big = max(P, key=lambda r: abs(ring(r)))
        way = 1 if ring(big) > 0 else -1
        for r in sorted(P, key=lambda r: -abs(ring(r))):
            d.polygon([((x - min(xs)) * f * 8, (y - min(ys)) * f * 8) for x, y in r], fill=255 if ring(r) * way > 0 else 0)
        y, x = np.nonzero(np.asarray(I.resize((w, h), Image.BOX)) > 118)
        up = 0 if c in "'\"" else n - h
        out.append(np.stack([x + x0 + 0.5, y + up + 0.5 - n / 2], 1))
        x0 += w + 2
    return (np.concatenate(out), x0 - 2) if out else None


# ---------------------------------------------------------------- the bent strip
FIELDS = {"pair": ("Two Whirlpools", 1), "four": ("Four Whirlpools", 2), "six": ("Six Whirlpools", 3), "eye": ("Endless Whirlpool", 1), "three": ("Three Whirlpools", 3)}


def whirl_worlds(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    nm, C = ch(SETS)
    want = params.get().background
    white = want in ("white", "light")
    bg = "#FFFFFF" if want == "white" else "#F4F1EA" if want == "light" else ch(["#000000", "#000000", "#05060C"])
    field = ch(["pair", "pair", "pair", "four", "four", "six", "eye", "three"])
    n = FIELDS[field][1]
    a = {"pair": 0.62, "four": 0.60, "six": 0.62, "eye": 1.0, "three": 0.62}[field] * m / 2
    if field == "pair":
        a = min(0.30 * max(W, H), 0.36 * m * max(1.0, (max(W, H) / m) ** 0.6))
    elif field in ("four", "six"):
        a *= min(1.32, (max(W, H) / m) ** 0.5)
    turn0 = {"pair": 0.0 if W > H * 1.05 else math.pi / 2 if H > W * 1.05 else ch([0.0, 0.6]), "four": math.pi / 4}.get(field, v(0, TAU)) + v(-0.10, 0.10)
    A = complex(1, 0)                                                         # where it wells up, in the plane of z^n (radius 1)
    B = None if field in ("eye", "three") else complex(-1, 0)                 # where it runs down
    # the strip: p along the stream, q across; both repeat
    Lp, Lq = ch([4.0, 5.0, 6.0]), 2.0
    typed = params.typed().strip()[:22]
    D = []
    got = _word(typed) if typed else None
    if got:
        u = 0.36 / 12
        Lp = float(min(8, max(Lp, math.ceil(got[1] * u + 0.5))))
    n1, n2 = (ch([1, 1, 2]), ch([2, 3])) if field != "eye" else (1, ch([2, 3]))
    side = ch([-1, 1])
    alpha = 2j * math.pi / complex(n1 * Lp * side, n2 * Lq)
    if alpha.real < 0:
        alpha = -alpha
        n1, n2 = -n1, -n2
    t = anim.t() or 0.0
    go = anim.per_loop(2.6 * Lp) if anim.t() is not None else 1
    # what drifts in the strip
    kinds = ["cube", "rose", "daisy", "rings", "gem", "globe", "galaxy", "knot", "dancer", "dancer", "alien", "leaf", "maple", "snow", "butterfly", "heart", "star", "mushroom", "ghost", "skull"]
    rng.shuffle(kinds)
    cells = [(i, j) for i in range(int(Lp)) for j in range(int(Lq))]
    rng.shuffle(cells)
    taken = set()
    seen = []
    if got:
        P, wide = got
        u = min(u, (Lp - 0.4) / wide)
        times = max(1, int(Lp / (wide * u + 0.7)))
        for q in range(times):
            D.append(_dots(P * u + np.array([Lp * (q + 0.5) / times - wide * u / 2, 0.5]), u * 0.53, WHITE, 2.0))
        taken |= {(i, 0) for i in range(int(Lp))}
    k = 0
    for i, j in cells:
        if (i, j) in taken:
            continue
        nb = ((i + 1) % int(Lp), j)
        kd = kinds[k % len(kinds)]
        k += 1
        big = nb not in taken and rng.random() < 0.30 and kd in ("rose", "daisy", "globe", "rings", "knot", "galaxy")
        r, x, y = (0.62, i + 1.0, j + 0.5) if big else (ch([0.30, 0.36, 0.42]), i + 0.5 + v(-0.08, 0.08), j + 0.5)
        taken.add((i, j))
        if big:
            taken.add(nb)
        seen.append(kd)
        for Q in _thing_dots(kd, t, ch([-1, 1, 1, 2]), v(0, 1), rng.random()):
            Q = Q.copy()
            Q[:, :2] *= r
            Q[:, 2] *= r * 1.25
            Q[:, 0] += x
            Q[:, 1] += y
            D.append(Q)
    # the lines of the stream, in dashes, and dotted lines across
    lines = ch([6, 8, 10]) if field == "eye" else ch([4, 6, 8])
    for q in range(lines):
        w = np.arange(0, Lp, 0.105)
        for d in (-0.028, 0.0, 0.028):
            D.append(_dots(np.stack([w + d, np.full(len(w), (q + 0.0) * Lq / lines)], 1), 0.0145, q / lines + (t if anim.t() is not None else 0.0), 0.95))
    for p in range(int(Lp)):
        w = np.arange(0, Lq, 0.10)
        D.append(_dots(np.stack([np.full(len(w), float(p)), w], 1), 0.0115, GREY, 0.75))
    st = np.random.default_rng(rng.getrandbits(32))
    D.append(_dots(np.stack([st.uniform(0, Lp, 90), st.uniform(0, Lq, 90)], 1), st.uniform(0.006, 0.018, 90), np.where(st.random(90) < 0.4, WHITE, st.random(90)), st.uniform(0.3, 1, 90)))
    D = np.concatenate(D)
    s0 = D[:, 0] + 1j * D[:, 1] + t * go * Lp
    # every copy of the strip that can be seen
    cx, cy = W / 2, H / 2
    small = 0.00017 * max(W, H)                                               # smaller dots are left out
    disc = ch([True, True, False]) if max(W, H) < 1.3 * m else False
    R = 0.485 * m
    got = []
    grow = (alpha * Lp).real
    N = math.ceil(9.5 / grow) + 2
    e0 = math.e ** (turn0 * 1j)
    z0 = 0.17 * m if field == "eye" else 0.0
    for i in range(-N - 2, N + 3):
        for j in range(abs(n2)):
            w = alpha * (s0 + i * Lp + 1j * j * Lq)
            if w.real.min() > 11 or w.real.max() < -11:
                continue
            e = np.exp(w)
            with np.errstate(all="ignore"):
                if B is None:
                    u, du = (e if field == "eye" else A + e), e
                else:
                    u, du = (A - B * e) / (1 - e), e * (A - B) / (1 - e) ** 2
                for b in range(n):
                    z = u if n == 1 else np.exp(np.log(u) / n + 2j * math.pi * b / n)
                    dz = du / (n * z ** (n - 1)) if n > 1 else du
                    f = (z0 or a) * e0
                    x, y = cx + (z * f).real, cy + (z * f).imag
                    k_ = dz * alpha * f * D[:, 2]                             # half a dot, along the stream
                    sz = np.abs(k_)
                    ok = np.isfinite(x) & np.isfinite(y) & (sz > small) & (x > -sz) & (x < W + sz) & (y > -sz) & (y < H + sz)
                    if disc:
                        ok &= (x - cx) ** 2 + (y - cy) ** 2 < R * R
                    if ok.any():
                        got.append(np.stack([x[ok], y[ok], k_.real[ok], k_.imag[ok], D[ok, 3], D[ok, 4] * np.clip(sz[ok] / (small * 3.2), 0.55, 1)], 1))
    if disc:                                                                  # a rim of dots
        q = TAU * np.arange(240) / 240
        got.append(np.stack([cx + R * 1.006 * np.cos(q), cy + R * 1.006 * np.sin(q), 0.0021 * m * np.cos(q), 0.0021 * m * np.sin(q), np.arange(240) / 240 + t, np.full(240, 0.8)], 1))
    G = np.concatenate(got)
    big = np.hypot(G[:, 2], G[:, 3])
    cap = np.where(G[:, 5] > 1.05, 1, np.minimum(1, 0.0095 * m / np.maximum(big, 1e-9)))                    # very near dots do not become walls
    G[:, 2] *= cap
    G[:, 3] *= cap
    nc, nl = len(C), 5
    ci = np.where(G[:, 4] >= 100.5, nc + 1, np.where(G[:, 4] >= 99.5, nc, np.floor(np.mod(G[:, 4], 1.0) * nc))).astype(int)
    li = np.clip((G[:, 5] * nl).astype(int), 0, nl - 1)
    doc = Doc(W, H, bg)
    doc.layer("Stream")
    ink = [mix(c, "#000000", 0.18) for c in C] + ["#14141C", "#A8A8B4"] if white else C + ["#FFFFFF", "#6A6A74"]
    X = np.stack([G[:, 0] + G[:, 2] - G[:, 3], G[:, 1] + G[:, 3] + G[:, 2], G[:, 0] - G[:, 2] - G[:, 3], G[:, 1] - G[:, 3] + G[:, 2],
                  G[:, 0] - G[:, 2] + G[:, 3], G[:, 1] - G[:, 3] - G[:, 2], G[:, 0] + G[:, 2] + G[:, 3], G[:, 1] + G[:, 3] - G[:, 2]], 1)
    X = np.round(X * SC).astype(np.int64)
    for c in [nc + 1] + list(range(nc)) + [nc]:
        for q in range(nl):
            ok = (ci == c) & (li == q)
            if ok.any():
                rows = X[ok].tolist()
                doc.add("Stream", Shape(_to_path([[(r[0], r[1]), (r[2], r[3]), (r[4], r[5]), (r[6], r[7])] for r in rows]), fill=mix(bg, ink[c], 0.28 + 0.72 * (q + 1) / nl)))
    what, _n = FIELDS[field]
    names = {"cube": "Cubes", "rose": "Flowers", "daisy": "Flowers", "gem": "Crystals", "globe": "Planets", "galaxy": "Galaxies", "dancer": "Running People", "alien": "Aliens", "leaf": "Leaves", "maple": "Leaves", "snow": "Snowflakes", "butterfly": "Butterflies", "heart": "Hearts",
             "star": "Stars", "mushroom": "Mushrooms", "ghost": "Ghosts", "skull": "Skulls"}
    most = list(dict.fromkeys(names[q] for q in seen if q in names))[:3]
    with_ = ", ".join(most[:-1]) + (" And " if len(most) > 1 else "") + most[-1] if most else "Dotted Shapes"
    title = f"{what} Of Glowing Dots Carrying {with_}, {nm} Colors, Endless Flow Field, Psychedelic Math Art, Digital Vortex Background"
    inf = _out("whirl_worlds", f"{nm} {what}", title, [f"{what} With {most[0] if most else 'Shapes'}", f"{nm} Dotted Vortex", "Endless Digital Stream"], "Two points where a whole world wells up and runs down again, for ever.",
               ["vortex", "whirlpool", "spiral", "dots", "pixels", "flow", "math art", "conformal", "psychedelic", "infinite", "space", "generative", "trippy", nm.lower()] + [q.lower() for q in most], [C[0], C[4], C[8]], bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"whirl_worlds": "Whirlpools that carry whole worlds (type a word)"}
GENERATORS = {"whirl_worlds": whirl_worlds}
