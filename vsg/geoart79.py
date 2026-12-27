"""Things that seem to move, second part (own designs), with the edges of vsg/geoart76.py:
  phantom_drip    - clowns, aliens, skulls and mushrooms whose paint seems to run down for ever
  phantom_windows - old computer windows that seem to slide, stack and turn
  phantom_city    - an isometric town at night: light runs up the towers, cars seem to drive, nothing leaves its place
  love_phantom, luck_phantom, egg_phantom - hearts, shamrocks and eggs that seem to float, turn and swell"""
import math
import random

import pyclipper as pc

from . import params
from .core import Shape, mix, polygon
from .geoart import AND, SUB, _put
from .geoart12 import Kit
from .geoart20 import _clown, _drips, _seen, _spec
from .geoart5 import _off
from .geoart68 import _page
from .geoart69 import _set_words
from .geoart70 import _shape
from .geoart76 import Stage, _hoop, _star, asked
from .geoart78 import _end, _grow, _icon, _line, _right, _set, _spin, _tidy
from .overprint import SC, _clip, _polys, _union

TAU = math.tau
DARK, LIGHT = "#0A0A12", "#FFFFFF"


def _echo(S, T, gap, start, way, page_left, hair, ph=0.0):
    """Rings of the outline T out to the edge of the page; they seem to run outwards (way 1) or in."""
    def wider(P, d):
        if not P:
            return P
        o = pc.PyclipperOffset(2.0, 0.02 * SC)
        o.AddPaths(P, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        return pc.CleanPolygons([z for z in o.Execute(d * SC) if pc.Orientation(z)], 0.03 * SC)
    W, H = S.doc.width, S.doc.height
    page = S.wide
    d, k = start, 0
    P = wider(_tidy(T, S.m * 0.006), start)
    while d < math.hypot(W, H) * 0.7:                                         # every ring grows out of the one before it
        Q = wider(P, gap * 0.56)
        G = _clip(Q, P, SUB)
        if not _clip(page, P, SUB):
            break
        if G:
            S.lay(G, W / 2, H / 2, lambda a, b, k=k: ph - way * k * 0.115, None, hair, None, None, way, page_left)
        P = wider(Q, gap * 0.44)
        d, k = d + gap, k + 1


def _plain(P, e):
    """The region without steps and burrs smaller than e, which would leave ticks on its edge."""
    Q = _off(_off(P, e, pc.JT_ROUND), -2 * e, pc.JT_ROUND)
    Q = _off(Q, e, pc.JT_ROUND) if Q else Q
    return pc.CleanPolygons(Q, 0.12 * SC) if Q else P


# ---------------------------------------------------------------- paint that runs
def phantom_drip(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, C, S = _set(rng, W, H)
    m = S.m
    X, Y = W / m, H / m
    page = _page(W, H)
    k = Kit(S.doc, "Shapes", DARK)
    k.frame(0, 0, m, page)
    kind = ch(["clown", "clown", "clown", "clown", "alien", "alien", "skull", "mushroom", "ghost"])
    wide = X > 1.3
    many = 1 if rng.random() < 0.55 or not (wide or Y > 1.3) else 2 if max(X, Y) < 2.6 else 3
    s = min(Y * 0.50, X * 0.56) if many == 1 else min(0.47, max(X, Y) / many * 0.52)
    spots = [(X / 2, Y * 0.50)] if many == 1 else [((X * (i + 0.5) / many, Y * 0.48) if wide else (X / 2, Y * (i + 0.47) / many)) for i in range(many)]
    back = ch(["rings", "top"]) if many == 1 else "top"
    hair = m * (0.0058 if many == 1 else 0.0046)
    down = _line(0.0, 1.0)
    piles = []                                                                # [(region, what it is), ...] of every figure, back to front
    for q, (x, y) in enumerate(spots):
        L = []
        if kind == "clown":
            col = {"ink": DARK, "face": "#FFF1E0", "red": "#E01020", "hair": "#10C060", "hat": "#8010D0", "a1": "#F0C010", "a2": "#1080F0"}
            order = {c: i for i, c in enumerate(("#FFF1E0", "#E01020", "#10C060", "#8010D0", "#F0C010", "#1080F0"))}
            tag = lambda c: c if c in (DARK, LIGHT) else order.get(c, 1 + len(c) % 5)

            def put(P, c, line=True):
                if P:
                    L.append((_drips(k, rng, P, s, line, c in (col["a1"], col["a2"], col["red"]), 1.25), tag(c)))
            _clown(k, _spec(rng), x, y - 0.05 * s, s, col, put)
        else:
            parts, D, G = _icon(kind)
            if kind == "mushroom":                                            # the stem grows up into the cap
                parts = [([[(a, b - 0.17 * (1 - b)) for a, b in parts[1][0][0]]], 0.35, None), parts[0]]
            r = s * 0.86
            at = lambda P: k.poly(_right([(x + a * r, y - 0.10 * s + b * r) for a, b in P]))
            for i, (rings, _sh, _w) in enumerate(parts):
                P = _drips(k, rng, at(rings[0]), s, True, False, 1.35, 1.25)
                L.append((P, i * 2))
                for z in rings[1:]:                                           # holes: other colours inside
                    L.append((_drips(k, rng, at(z), s, False, True, 1.0) if kind == "mushroom" else _clip(at(z), P, AND), DARK if kind == "skull" else 3))
            for z in D:
                L.append((_drips(k, rng, at(z), s, True, True, 0.9) if kind in ("alien", "ghost") and sum(b for _a, b in z) / len(z) < 0.1 and max(a for a, _b in z) - min(a for a, _b in z) > 0.15 else at(z), DARK))
            for z in G:
                L.append((at(z), LIGHT))
        piles.append(L)
    whole = _union([r for L in piles for P, _c in L for r in P])
    if back == "top":                                                         # paint comes over the upper edge too
        u, T = -0.02, []
        n = 0
        while u < X:
            w = v(0.035, 0.075)
            L_ = v(0.10, 0.34) * Y * (0.35 + 1.0 * min(1.0, abs(2 * u / X - 1) * 1.15)) if many == 1 else v(0.05, 0.16) * Y
            T.append((n, [(u, -0.05), (u + w, -0.05), (u + w, L_)] + [(u + w / 2 + w / 2 * math.cos(t), L_ + w * 0.55 * math.sin(t)) for t in (math.pi * z / 24 for z in range(25))] + [(u, L_)]))
            u += w + v(0.012, 0.030)
            n += 1
        for i, P in T:
            G = _clip(k.poly(_right(P)), whole, SUB)
            if G:
                S.lay(G, W / 2, 0, lambda a, b, i=i: i * 0.23, down, hair * 0.9, None, (0.0, 1.0, m * 0.8))
    elif back == "rings":
        full = [r for r in _off(whole, m * 0.012, pc.JT_ROUND) if pc.Orientation(r)]
        _echo(S, full, m * ch([0.05, 0.065]), m * 0.012, 1, None, hair * 0.85)
    details = []
    for q, L in enumerate(piles):
        for P, c in _seen(L):
            if c in (DARK, LIGHT):
                details.append((P, c))
                continue
            P = _plain(P, m * 0.0022)
            P = _off(P, -m * 0.0013) or P                                     # a hair of the page between two colours
            S.lay(P, W / 2, spots[q][1] * m, lambda a, b, c=c, q=q: c * 0.17 + q * 0.3, down, hair * (0.8 if kind == "clown" else 1.0), None, (0.0, 1.0, s * m * 1.9))
    S.doc.layer("Details")
    for P, c in details:
        _put(S.doc, "Details", _clip(P, page, AND), c)
    one = {"clown": "Clown", "alien": "Alien", "skull": "Skull", "mushroom": "Mushroom", "ghost": "Ghost"}[kind]
    what = f"Melting {one}" + ("s" if many > 1 else "")
    return _end(S, "phantom_drip", nm, C, what, "Paint that seems to run down for ever although nothing moves.", ["melting", "drip", "dripping paint", "face", "street art", one.lower()])


# ---------------------------------------------------------------- windows
TITLES = ["DRIFT.EXE", "LOOK.EXE", "NOT MOVING", "TRICK.EXE", "RAINBOW.BMP", "HYPNO.EXE", "STILL.EXE", "FLOAT.EXE", "ILLUSION.DLL", "SPIN.EXE", "WAVE.EXE", "GO.EXE", "LOOP.EXE", "DREAM.EXE", "BRAIN.SYS"]


def phantom_windows(rng, W, H, pal=None):
    return _desk(rng, W, H, "phantom_windows", ["trail", "trail", "trail", "tiles", "tiles", "stairs", "ring"])


def phantom_desk(rng, W, H, pal=None):
    """More of them: a tunnel of windows, rows that pass each other, a wall, one large one full of pop-ups."""
    return _desk(rng, W, H, "phantom_desk", ["tunnel", "tunnel", "rows", "rows", "wall", "wall", "popups", "popups", "popups", "snake", "snake"])


def _desk(rng, W, H, key, lays):
    from .retro_os2 import Desk, pointer
    ch, v = rng.choice, rng.uniform
    nm, C, S = _set(rng, W, H)
    o = Desk(rng, W, H, ch(["classic", "classic", "classic", "one bit", "night", "bubblegum"]))
    m = S.m
    o.doc = S.doc                                                             # both draw on one page
    for q in ("Windows", "Buttons", "Shapes", "Edges", "Pointer"):
        S.doc.layer(q)
    order = {"Windows": 0, "Buttons": 1, "Shapes": 2, "Edges": 3, "Pointer": 4}
    S.doc.layers.sort(key=lambda q: order.get(q[0], 2))
    o.t = m * 0.0034
    box = lambda x, y, w, h: _polys([[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]])
    hair = m * 0.0052
    lay = ch(lays)
    names = rng.sample(TITLES, len(TITLES))
    A = W / H
    F = []                                                                    # x, y, w, h, way it seems to go, colour shift, what is in it
    if lay in ("trail", "stairs"):
        n = ch([9, 11, 13])
        k = 1 if lay == "trail" else 2
        for q in range(k):
            w, h = (min(W * 0.46, m * 0.72), min(H * 0.46, m * 0.52)) if k == 1 else (min(W * 0.36, m * 0.52), min(H * 0.32, m * 0.34))
            s = 1 if q == 0 else -1
            bow = v(-0.16, 0.16) if k == 1 else 0.0
            for i in range(n):
                f = i / (n - 1)
                if k == 1:
                    x, y = 0.03 * W + (0.94 * W - w) * f, 0.05 * H + (0.90 * H - h) * (f + bow * math.sin(math.pi * f))
                else:
                    x, y = 0.03 * W + (0.94 * W - w) * (f if s > 0 else 1 - f), (0.04 if q == 0 else 0.53) * H + (0.43 * H - h) * f
                F.append((x, y, w, h, (s, 0.8 * (H / W) ** 0.3), i * 0.095, "plain"))
    elif lay == "tunnel":                                                     # window in window in window, each a step further in
        n = ch([9, 11])
        q = ch([0.74, 0.78])
        sx, sy, w, h = v(-0.10, 0.10) * W, v(-0.08, 0.08) * H, W * 0.96, H * 0.94
        for i in range(n):
            k = q ** i
            F.append((W / 2 + sx * (1 - k) - w * k / 2, H / 2 + sy * (1 - k) - h * k / 2, w * k, h * k, None, i * 0.11, "grow"))
    elif lay == "rows":                                                       # rows of overlapping ones that pass each other
        n = max(2, round(H / m * ch([3, 4])))
        h = H / n * 0.92
        w = h * 1.35
        for j in range(n):
            s = 1 if j % 2 == 0 else -1
            step = w * 0.34
            k = math.ceil((W + w) / step) + 1
            for i in range(k):
                q = -w * 0.8 + i * step
                F.append((q if s > 0 else W - w - q, (j + 0.04) * H / n, w, h, (float(s), 0.0), i * 0.085 + j * 0.2, "plain"))
    elif lay == "snake":
        n = ch([30, 36])
        w = m * 0.30
        for i in range(n):
            f = i / (n - 1)
            x, y = (W + w * 1.3) * f - w * 1.1, H / 2 + H * 0.30 * math.sin(TAU * f * 1.5 * max(1.0, W / H / 1.6))
            dy = H * 0.30 * math.cos(TAU * f * 1.5 * max(1.0, W / H / 1.6)) * TAU * 1.5 * max(1.0, W / H / 1.6)
            F.append((x, y - w * 0.37, w, w * 0.74, (W, dy), i * 0.075, "plain"))
    elif lay == "wall":                                                       # all alike, the same pattern in each, turn about
        k = ch([2, 3, 3])
        nx, ny = max(2, round(W / m * k * 0.86)), max(2, round(H / m * k))
        g = m * 0.022
        w, h = (W - g * (nx + 1)) / nx, (H - g * (ny + 1)) / ny
        two = rng.sample(["swirl", "arrows", "rings", "waves", "stars", "hearts", "drops"], 2)
        for j in range(ny):
            for i in range(nx):
                F.append((g + i * (w + g), g + j * (h + g), w, h, (1 if (i + j) % 2 == 0 else -1, 0.0), (i + j) * 0.14, two[(i + j) % 2]))
    elif lay == "popups":                                                     # one large one, and small ones that keep popping up over it
        F = [(0.025 * m, 0.025 * m, W - 0.05 * m, H - 0.05 * m, (1, 0.0), 0.0, ch(["swirl", "rings", "waves", "stars"]))]
        spots = []
        for _ in range(2000):
            w = m * v(0.24, 0.36)
            h = w * v(0.62, 0.80)
            x, y = v(0.06 * m, W - w - 0.06 * m), v(0.12 * m, H - h - 0.07 * m)
            if all(x > a + c + 0.03 * m or a > x + w + 0.03 * m or y > b + d + 0.03 * m or b > y + h + 0.03 * m for a, b, c, d in spots):
                spots.append((x, y, w, h))
            if len(spots) >= round(4 * max(1.0, W * H / m / m) ** 0.9):
                break
        ks = ["arrows", "hearts", "drops", "swirl", "rings", "stars", "waves"]
        rng.shuffle(ks)
        F += [(*q, (1 if i % 2 else -1, 0.0), 0.3 + i * 0.17, ks[i % len(ks)]) for i, q in enumerate(spots)]
    elif lay == "ring":
        n = ch([10, 12])
        w, h = m * 0.40, m * 0.29
        for i in range(n):
            a = TAU * i / n - math.pi / 2
            F.append((W / 2 + (W * 0.47 - w / 2) * math.cos(a) - w / 2, H / 2 + (H * 0.46 - h / 2) * math.sin(a) - h / 2, w, h, (-math.sin(a), math.cos(a)), i / n * 2, "plain"))
    else:
        g = m * 0.022
        R = [(g, g, W - 2 * g, H - 2 * g)]
        while len(R) < round(4 + 2.2 * max(A, 1 / A)):
            R.sort(key=lambda q: -q[2] * q[3])
            x, y, w, h = R.pop(0)
            f = v(0.40, 0.60)
            R += [(x, y, w * f - g / 2, h), (x + w * f + g / 2, y, w * (1 - f) - g / 2, h)] if w > h * 1.15 else [(x, y, w, h * f - g / 2), (x, y + h * f + g / 2, w, h * (1 - f) - g / 2)]
        kinds = ["swirl", "arrows", "rings", "waves", "alien", "stars", "drops", "eye", "hearts"]
        rng.shuffle(kinds)
        kinds = [q for q in kinds if q not in ("alien", "eye")]               # patterns only, no faces
        F = [(*q, (1 if i % 2 else -1, 0.0), i * 0.17, kinds[i % len(kinds)]) for i, q in enumerate(R)]
    snap = lambda q: round(q)
    F = [tuple(snap(q) for q in f[:4]) + f[4:] for f in F]
    inner = []
    for i, (x, y, w, h, _go, _p, _k) in enumerate(F):
        inner.append(o.win(x, y, w, h, names[i % len(names)] if lay in ("tiles", "wall", "popups") else names[0] if lay != "stairs" else names[0 if i < len(F) / 2 else 1]))
    front = []
    for i in range(len(F) - 1, -1, -1):                                       # from the front one back: each shows only what the others leave free
        x, y, w, h, go, p, kd = F[i]
        a, b, c, d = inner[i]
        grow = go is None
        go = go or (1.0, 0.0)
        g = math.hypot(*go) or 1.0
        go = (go[0] / g, go[1] / g)
        t = o.t
        free = _clip(box(0, 0, W, H), front, SUB) if front else box(0, 0, W, H)
        rim = _clip(box(x - 2.2 * t, y - 2.2 * t, w + 4.4 * t, h + 4.4 * t), box(x, y, w, h), SUB)
        field = _clip(box(a, b, c, d), free, AND)
        cx, cy = a + c / 2, b + d / 2
        if lay not in ("tiles", "wall"):
            rim = _clip(rim, free, AND)
            if rim:
                S.lay(rim, x + w / 2, y + h / 2, lambda _a, _b, p=p: p + 0.5, _line(*go), hair, None, None, 1 if grow else 0, free)
        if field:
            _fill(S, rng, kd, field, cx, cy, c, d, go, p, hair, free if lay not in ("tiles", "wall") else field)
        front = _union(front + box(x - 2.2 * t, y - 2.2 * t, w + 4.4 * t, h + 4.4 * t))
    x, y, w, h = F[-1][:4]
    pointer(o, x + w * 0.80, y + h * 0.80)
    say = {"trail": "Sliding Computer Windows", "stairs": "Computer Windows Sliding Apart", "ring": "Circling Computer Windows", "tiles": "Retro Computer Windows", "tunnel": "Endless Tunnel Of Computer Windows", "rows": "Passing Rows Of Computer Windows", "wall": "Wall Of Retro Computer Windows", "popups": "Pop Up Window Chaos", "snake": "Snake Of Computer Windows"}[lay]
    return _end(S, key, nm, C, say, "Old computer windows that stand still and seem to slide.", ["computer windows", "retro computer", "y2k", "vaporwave", "pop up", "desktop"])


def _fill(S, rng, kd, field, cx, cy, w, h, go, p, hair, free):
    """Something that seems to move, inside a window. field: what is seen of its inside."""
    r = min(w, h)
    at = lambda P, x=0.0, y=0.0, z=1.0: _polys([_right([(cx + x + a * z, cy + y + b * z) for a, b in P])])
    lay = lambda G, ph, g, wide=1.0, sw=None, fl=None, out=0: G and S.lay(_clip(G, field, AND), cx, cy, lambda _a, _b: p + ph, g, hair * wide, sw, fl, out, field)
    if kd == "grow":
        S.lay(field, cx, cy, lambda _a, _b: p, _grow(1), hair, None, None, 1, free)
        return
    if kd == "plain":                                                         # a gradient along the way
        S.lay(field, cx, cy, lambda _a, _b: p, _line(*go), hair, None, (go[0], go[1], max(w, h) * 1.5), 0, free)
        return
    s = 1 if go[0] >= 0 else -1
    if kd == "swirl":
        n, far = 10, math.hypot(w, h) * 0.55
        for k in range(n):
            f = [far * (0.05 ** (1 - i / 40)) for i in range(41)]
            e = lambda q, half: (q * math.cos(TAU * k / n + s * 2.6 * math.log(q / far) / 3 + half), q * math.sin(TAU * k / n + s * 2.6 * math.log(q / far) / 3 + half))
            lay(at([e(q, -0.16) for q in f] + [e(q, 0.16) for q in f[::-1]]), k / n, _spin(s))
    elif kd in ("arrows", "drops", "hearts"):
        ny = max(2, round(h / r * 3))
        z = h / ny
        nx = max(2, math.ceil(w / (z * 1.05)) + 1)
        for j in range(ny):
            q = s if j % 2 == 0 else -s
            P = [(0.42 * q, 0), (0.0, -0.40), (-0.42 * q, -0.40), (0.0, 0), (-0.42 * q, 0.40), (0.0, 0.40)] if kd == "arrows" else [(a * 0.40, b * 0.40) for a, b in _shape("heart", 1.0, 60)] if kd == "hearts" else _hoop(0.36, 44)
            for i in range(nx):
                x, y = (i - (nx - 1) / 2) * z * 1.05, (j - (ny - 1) / 2) * z
                lay(at(P, x, y, z), q * x / r * 0.55 + j * 0.12, _line(float(q), 0.0), 0.85)
    elif kd in ("rings", "stars"):
        n = 7
        far = math.hypot(w, h) * (0.55 if kd == "rings" else 0.95)
        P = _hoop(1.0, 100) if kd == "rings" else _star(5, 1.0, 0.5, -math.pi / 2)
        for i in range(n):
            a, b = far * 0.62 ** (n - 1 - i), far * 0.62 ** (n - 1 - i) * 0.80
            lay(_clip(at(P, 0, 0, a), at(P, 0, 0, b), SUB), i * 0.12, _grow(s), 0.6 + 0.6 * i / n)
    elif kd == "waves":
        n = max(5, round(h / r * 7))
        z = h / n
        for j in range(-1, n + 2):
            X = [-w / 2 - 4 + (w + 8) * i / 60 for i in range(61)]
            f = lambda x: z * 1.0 * math.sin(TAU * x / r * 1.1) + (j - n / 2) * z
            lay(at([(x, f(x) - z * 0.29) for x in X] + [(x, f(x) + z * 0.29) for x in X[::-1]]), -s * j * 0.12, _line(0.0, float(s)))
    else:
        parts, D, L = _icon(kd)
        z = r * 0.44
        for rings, shift, way in parts:
            G = at(rings[0], 0, 0, z)
            for q in rings[1:]:
                G = _clip(G, at(q, 0, 0, z), SUB)
            lay(G, shift, _spin(s) if way else _line(*go), 1.0, s if way and shift else None, None if way else (go[0], go[1], z * 2.6), 1 if way and not shift else 0)
        S.doc.layers.sort(key=lambda q: {"Pointer": 9, "Details": 8}.get(q[0], 0))
        for P, c in [(q, DARK) for q in D] + [(q, LIGHT) for q in L]:
            S.doc.add("Details", Shape(polygon([(cx + a * z, cy + b * z) for a, b in P]), fill=c))
        S.doc.layers.sort(key=lambda q: {"Pointer": 9, "Details": 8}.get(q[0], 0))


# ---------------------------------------------------------------- a town
def phantom_city(rng, W, H, pal=None):
    ch = rng.choice
    nm, C, S = _set(rng, W, H)
    m = S.m
    dusk = ch([("#1B1836", "#2B2652", "#3A346A", "#141128"), ("#1C2430", "#2B3646", "#3C4A5E", "#141A24"), ("#2A1836", "#40254E", "#583468", "#1C1026"), ("#26262C", "#393942", "#4E4E5A", "#1A1A20"), ("#122A30", "#1D3F48", "#2A5560", "#0C1E22")])
    left, right_, roof, ground = dusk
    S.doc.background = ground
    doc = S.doc
    for q in ("Walls", "Shapes", "Edges"):
        doc.layer(q)
    doc.layers.sort(key=lambda q: {"Walls": 0, "Shapes": 1, "Edges": 2}[q[0]])
    c30, s30 = math.cos(math.pi / 6), 0.5
    u = m / ch([4.6, 5.6, 6.6])
    at = lambda x, y, z=0.0: (W / 2 + (x - y) * c30 * u, H / 2 + ((x + y) * s30 - z) * u)
    page = _page(W, H)
    n = math.ceil(math.hypot(W, H) / u) + 4
    hair = m * 0.0032
    B = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            a, b, c, e = rng.random(), rng.random(), rng.random(), rng.getrandbits(30)
            X, Y = at(i, j)
            if not (-u < X < W + u and -u < Y < H + 4.5 * u):
                continue
            B.append((i, j, 0.34 + 0.10 * b, 0.45 + 2.2 * a ** 1.7 + 0.4 * c, e))
    B.sort(key=lambda q: -(q[0] + q[1]))
    done, walls = [], []
    for i, j, hw, h, seed in B:                                               # from the front to the back
        g = random.Random(seed)
        up = 1 if (i + j) % 2 == 0 else -1
        look = g.choice(["windows", "windows", "windows", "bands", "bars", "arrows"])
        x0, x1, y0, y1 = i - hw, i + hw, j - hw, j + hw
        out = _polys([_right([at(x0, y0, h), at(x1, y0, h), at(x1, y0), at(x1, y1), at(x0, y1), at(x0, y1, h)])])
        free = _clip(_clip(out, done, SUB) if done else out, page, AND)
        if free:
            T = _polys([_right([at(x0, y0, h), at(x1, y0, h), at(x1, y1, h), at(x0, y1, h)])])
            faces = [((x0, y1), (1, 0), left, 0), ((x1, y1), (0, -1), right_, 1)]
            walls.append((_clip(T, free, AND), roof))
            k = 0.62                                                          # a sign on the roof
            sign = [at(i + a * hw * k, j + b * hw * k, h) for a, b in (_star(5, 0.95, 0.5, g.uniform(0, 6)) if g.random() < 0.3 else _hoop(0.8, 40) if g.random() < 0.6 else [(-1, -1), (1, -1), (1, 1), (-1, 1)])]
            G = _clip(_polys([_right(sign)]), free, AND)
            if G and g.random() < 0.75:
                X, Y = at(i, j, h)
                S.lay(G, X, Y, lambda a, b, i=i, j=j: i * 0.21 + j * 0.13, _spin(up), hair, up, None, 0, free)
            for (fx, fy), (dx, dy), wall, side in faces:
                P = lambda f, z: at(fx + dx * f * 2 * hw, fy + dy * f * 2 * hw, z)
                wallp = _clip(_polys([_right([P(0, h), P(1, h), P(1, 0), P(0, 0)])]), free, AND)
                if not wallp:
                    continue
                walls.append((wallp, wall))
                rows = max(2, round(h / 0.21))
                cols = 3
                cells = []
                if look == "bands":
                    cells = [((0.08, 0.92, (z + 0.24) / rows, (z + 0.76) / rows), z, 0) for z in range(rows)]
                elif look == "bars":
                    cells = [(((q + 0.22) / cols, (q + 0.78) / cols, 0.05, 0.95), 0, q) for q in range(cols)]
                elif look == "arrows":
                    cells = [((0.16, 0.84, (z + 0.14) / rows, (z + 0.86) / rows), z, -1) for z in range(rows)]
                else:
                    cells = [(((q + 0.18) / cols, (q + 0.82) / cols, (z + 0.20) / rows, (z + 0.80) / rows), z, q) for z in range(rows) for q in range(cols)]
                for (a, b, lo, hi), z, q in cells:
                    if q == -1:
                        lo, hi, mid = lo * h, hi * h, (a + b) / 2
                        e = (hi - lo) * 0.5 * up
                        zz = (lo + hi) / 2
                        pts = [P(a, zz - e), P(mid, zz + e * 0.1), P(b, zz - e), P(b, zz + e * 0.0), P(mid, zz + e * 1.1), P(a, zz)]
                    else:
                        pts = [P(a, hi * h), P(b, hi * h), P(b, lo * h), P(a, lo * h)]
                    G = _clip(_polys([_right(pts)]), wallp, AND)
                    if not G:
                        continue
                    X, Y = P((a + b) / 2, (lo + hi) / 2 * (h if q != -1 else 1))
                    if look == "bars":
                        S.lay(G, X, Y, lambda _a, _b, q=q, i=i, side=side: q * 0.2 + i * 0.3 + side * 0.25, _line(0.0, -float(up)), hair, None, (0.0, -float(up), u * 0.9), 0, wallp)
                    else:
                        S.lay(G, X, Y, lambda _a, _b, z=z, i=i, j=j, side=side: up * z * 0.10 + i * 0.27 + j * 0.19 + side * 0.12, _line(0.0, -float(up)), hair * 0.9, None, None, 0, wallp)
        done = _union(done + out)
    # the streets: cars between the blocks, one way on one side and the other way on the other
    left_over = _clip(page, done, SUB)
    for line in range(-n, n + 1):
        for ax in (0, 1):
            for side in (-1, 1):
                for q in range(-n * 2, n * 2 + 1):
                    if (q * 7 + line * 3 + ax * 5) % 4 == 0:
                        continue
                    a, b = line + 0.5 + side * 0.035, q * 0.5 + (0.12 if side > 0 else 0.33)
                    p = (a, b) if ax else (b, a)
                    X, Y = at(*p)
                    if not (-u * 0.2 < X < W + u * 0.2 and -u * 0.2 < Y < H + u * 0.2) or abs((b - 0.5) % 1.0 - 0.0) < 0.10 or abs((b - 0.5) % 1.0 - 1.0) < 0.10:
                        continue
                    ln, br = 0.075, 0.022
                    d = side
                    box = [(-ln, -br), (ln * 0.75, -br), (ln, 0.0), (ln * 0.75, br), (-ln, br)]
                    pts = [at(p[0] + (y_ if ax else x_ * d), p[1] + (x_ * d if ax else y_)) for x_, y_ in box]
                    G = _clip(_polys([_right(pts)]), left_over, AND)
                    if G:
                        e = at(p[0] + (0 if ax else d), p[1] + (d if ax else 0))
                        gx, gy = e[0] - X, e[1] - Y
                        g_ = math.hypot(gx, gy)
                        S.lay(G, X, Y, lambda _a, _b, q=q, d=d: d * q * 0.13 + line * 0.2, _line(gx / g_, gy / g_), hair * 0.8, None, None, 0, left_over)
    for P, c in walls:
        _put(doc, "Walls", P, c)
    return _end(S, "phantom_city", nm, C, "Isometric Night City", "A town that stands still while its lights seem to climb and its cars seem to drive.", ["isometric", "city", "buildings", "night", "neon", "skyscraper", "urban", "cityscape"])


# ---------------------------------------------------------------- holidays
FEAST = {
    "love": {"sets": [("Valentine Pink", "#C4708C", ["#5A0424", "#A80E3A", "#F0204E", "#FF6A8A", "#FFB8CC", "#FFF4F6", "#FFB8CC", "#FF6A8A"]), ("Red And Cream", "#B8605A", ["#4A0410", "#9A0A1A", "#E01828", "#FF6A4A", "#FFD0B0", "#FFFAEE", "#FFC0A8", "#F04A3A"]), ("Candy Heart", "#B884B8", ["#6A1A9A", "#C02AA8", "#FF4A9A", "#FFA0C0", "#FFF0D8", "#B8F0E8", "#8AB0F8", "#7A5AE0"]),
                      ("Rainbow", "#7C7C7C", ["#3A0CA8", "#1F55FF", "#1FC8F0", "#8AF078", "#F0D83A", "#FF7A14", "#E01E4A", "#A00A78"]), ("Rose Gold", "#A87468", ["#3A0F1A", "#8A2F3A", "#C86A62", "#F0A88A", "#FFE4CC", "#FFFFFF", "#F0B8A0", "#B8584E"])],
             "words": ["LOVE", "XOXO", "MWAH", "BE MINE", "KISS", "CRUSH", "AMOR", "HUGS", "MY HEART"], "noun": "Hearts", "one": "Heart", "day": "Valentine's Day", "tags": ["valentine", "valentines day", "love", "heart", "romantic", "february"]},
    "luck": {"sets": [("Emerald And Gold", "#6A8A4A", ["#04260F", "#0A5A24", "#18A040", "#6ADE5A", "#F0FF9A", "#FFE04A", "#E0A01A", "#4A7A1A"]), ("Irish Green", "#5A9A6A", ["#02200E", "#06502A", "#0F9A4A", "#5AE07A", "#E8FFD8", "#8AF0A0", "#1FB85A", "#07602E"]), ("Irish Flag", "#8A9A6A", ["#024A22", "#0F9A4A", "#7AE08A", "#FFFFFF", "#FFE0B0", "#FF9A3A", "#D8621A", "#5A5A1A"]),
                      ("Lucky Rainbow", "#7C7C7C", ["#3A0CA8", "#1F55FF", "#1FC8F0", "#5AF078", "#F0E83A", "#FF8A14", "#D81E3A", "#7A0A78"])],
             "words": ["LUCKY", "LUCK", "CHEERS", "SLAINTE", "GO GREEN", "CLOVER", "MARCH 17"], "noun": "Shamrocks", "one": "Shamrock", "day": "St Patrick's Day", "tags": ["st patricks day", "shamrock", "clover", "irish", "lucky", "march"]},
    "egg": {"sets": [("Pastel Easter", "#A89CB4", ["#6A5AD0", "#6AA8F0", "#8AE8E0", "#C0F4B0", "#FFF4B0", "#FFC898", "#F88A9A", "#B870D0"]), ("Spring Garden", "#8AA87A", ["#1F6A4A", "#4AB86A", "#C8F08A", "#FFFBD0", "#FFD85A", "#FF9A8A", "#E85A9A", "#6A5AB0"]), ("Bright Easter", "#8C8C98", ["#5A2AE0", "#2A9AFF", "#3AE8D0", "#A8F05A", "#FFF04A", "#FF9A3A", "#FF5A8A", "#C03AD0"])],
            "words": ["EASTER", "HOP", "SPRING", "EGG HUNT", "HELLO SPRING", "BUNNY"], "noun": "Easter Eggs", "one": "Easter Egg", "day": "Easter", "tags": ["easter", "easter egg", "spring", "egg", "pastel", "april"]}}


def _token(day, leaves=3):
    """One heart, shamrock or egg round (0, 0), about 1 to every side: [[outline, holes...], ...]."""
    if day == "love":
        return [[_shape("heart", 0.98, 120)]]
    if day == "egg":                                                          # an egg in bands, straight, wavy or toothed
        egg = [(0.72 * math.sin(a) * (1 - 0.17 * math.cos(a)), -0.96 * math.cos(a)) for a in (TAU * i / 120 for i in range(120))]
        return [[egg]]
    heart = _shape("heart", 0.50, 60)
    low = max(y for _x, y in heart)
    out = []
    for i in range(leaves):
        a = TAU * (i / leaves) + (math.pi / 4 if leaves == 4 else 0.0)
        Q = [(x * 1.02, y - low - 0.015) for x, y in heart]
        out.append([[(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a) - 0.06) for x, y in Q]])
    stem = [(-0.03, 0.02), (0.03, 0.02), (0.05, 0.40), (0.15, 0.80), (0.05, 0.86), (-0.04, 0.44)]
    return out + [[stem]]


def _feast(day):
    def make(rng, W, H, pal=None):
        ch, v = rng.choice, rng.uniform
        D = FEAST[day]
        nm, bg, C = asked(ch(D["sets"]))
        want = params.get().background
        bg = {"white": "#FFFFFF", "light": mix(bg, "#FFFFFF", 0.35), "dark": mix(bg, "#000000", 0.45)}.get(want, bg)
        m = min(W, H)
        S = Stage(W, H, bg, C, m)
        typed = "".join(q for q in params.typed() if q.isalnum() or q in "!?& ")[:16].strip()
        lay = "word" if typed else ch(["echo", "rise", "rows", "wheel", "wheel", "ball", "ball", "tunnel", "word", "word"])
        if day != "love" and lay == "tunnel":
            lay = "echo"
        leaves = ch([3, 3, 4])
        T = _token(day, leaves)
        if day == "luck" and leaves == 4:
            D = dict(D, noun="Four Leaf Clovers", one="Four Leaf Clover", tags=D["tags"] + ["four leaf clover"])
        hair = m * 0.0056
        band = ch(["waves", "teeth", "lines"])

        def token(x, y, r, go, ph, wide=1.0, turn=0.0, flat=True, out=0, swirl=None):
            c, s = math.cos(turn), math.sin(turn)
            P = lambda q: [(x + (a * c - b * s) * r, y + (a * s + b * c) * r) for a, b in q]
            if day == "egg":
                egg = _polys([_right(P(T[0][0]))])
                n = 6
                for i in range(n):                                            # its bands, each a step later
                    y0, y1 = -1.0 + 2.0 * i / n, -1.0 + 2.0 * (i + 0.80) / n
                    U = [-1 + 2 * j / 48 for j in range(49)]
                    w = {"waves": lambda a: 0.055 * math.sin(a * 13), "teeth": lambda a: 0.075 * (abs((a * 2.5) % 1.0 * 2 - 1) - 0.5), "lines": lambda a: 0.0}[band if i % 2 else "lines" if band != "lines" else "waves"]
                    U = U if band != "teeth" else [-1 + 0.2 * j for j in range(11)]
                    G = _clip(_polys([_right(P([(a, y0 + w(a)) for a in U] + [(a, y1 + w(a)) for a in U[::-1]]))]), egg, AND)
                    if G:
                        S.lay(G, x, y, lambda _a, _b, i=i: ph + i * 0.11, go, hair * wide, None, None, out)
                return egg
            whole = []
            for i, z in enumerate(T):
                G = _polys([_right(P(z[0]))])
                whole += G
                S.lay(G, x, y, lambda _a, _b, i=i: ph + (i * 0.12 if day == "luck" else 0.0), go, hair * wide, swirl, (0.0, 1.0, r * 2.6) if flat and not swirl else None, out)
            return _union(whole)
        what = ""
        if lay == "word":
            word = typed or ch(D["words"])
            L = _set_words(word, ch(["fredoka", "montserrat_bold", "shrikhand"]), W, H, wide=0.80, room=0.60, tall=2.1, narrow=0.45, broad=1.5)
            whole = _union([r for q in L for r in q[0]])
            for i, (G, x, y, w, h) in enumerate(L):
                S.lay(G, x + w / 2, y + h / 2, lambda a, b, i=i: i * 0.11, _line(0.0, -1.0), hair, None, (0.0, -1.0, h * 1.6))
            around = _off(whole, m * 0.035, pc.JT_ROUND)                      # small ones all round it
            spots = []
            for _ in range(900):
                r = m * ch([0.075, 0.055, 0.04])
                x, y = v(0.02, 0.98) * W, v(0.03, 0.97) * H
                if all(math.hypot(x - a, y - b) > (r + q) * 1.12 for a, b, q in spots) and not _clip(_polys([[(x + r * a, y + r * b) for a, b in _hoop(1.0, 16)]]), around, AND):
                    spots.append((x, y, r))
                    if len(spots) > 46 * max(1.0, W * H / m / m) ** 0.7:
                        break
            for i, (x, y, r) in enumerate(spots):
                token(x, y, r, _line(0.0, -1.0), i * 0.37, 0.7, v(-0.3, 0.3))
            what = f"{word.title()} With Floating {D['noun']}"
        elif lay in ("echo", "tunnel"):
            r = m * (0.30 if lay == "echo" else 0.10)
            G = token(W / 2, H / 2 + (m * 0.02 if day == "love" else 0), r, _grow(1), 0.0, 1.0, 0.0, True, 1)
            gap, way = m * (ch([0.045, 0.060, 0.075]) if lay == "echo" else 0.075), ch([1, 1, -1])
            if day == "love":                                                 # hearts round the heart, each with its notch and its point
                a, k, cy = r + m * 0.032, 0, H / 2 + m * 0.02
                while a < math.hypot(W, H) * 1.3:
                    ring = lambda z: _polys([_right([(W / 2 + p * z, cy + 0.24 * r + (q - 0.24) * z) for p, q in T[0][0]])])
                    b = a + gap * 0.62
                    S.lay(_clip(ring(b), ring(a), SUB), W / 2, cy, lambda _a, _b, k=k: -way * k * 0.115, None, hair * 0.95, None, None, way)
                    a, k = a + gap * 1.20, k + 1
            else:
                _echo(S, _union(_off(G, m * 0.001) or G), gap, m * 0.022, way, None, hair * 0.95)
            what = f"Beating {D['one']}" if day == "love" else f"Giant {D['one']}"
        elif lay == "wheel":                                                  # rings of them that seem to turn against each other
            token(W / 2, H / 2, m * 0.10, _grow(1), 0.0, 1.0, 0.0, True, 1)
            far = math.hypot(W, H) / 2
            r0, j = m * 0.24, 0
            while r0 < far + m * 0.12:
                z = m * 0.062 * (1 + 0.16 * j)
                cnt = max(6, round(TAU * r0 / (z * 2.25)))
                s = 1 if j % 2 == 0 else -1
                for i in range(cnt):
                    a = TAU * (i + 0.5 * (j % 2)) / cnt
                    token(W / 2 + r0 * math.cos(a), H / 2 + r0 * math.sin(a), z, _line(-s * math.sin(a), s * math.cos(a)), i / cnt * 2 + j * 0.15, 0.8, a + math.pi / 2, False)
                r0 += z * 2.25
                j += 1
            what = f"Rings Of Turning {D['noun']}"
        elif lay == "ball":                                                   # large in the middle, as if on a ball that swells
            n = ch([7, 9])
            u = m / n
            nx, ny = math.ceil(W / u / 2) + 2, math.ceil(H / u / 2) + 2
            for j in range(-ny, ny + 1):
                for i in range(-nx, nx + 1):
                    x, y = (i + (0.5 if j % 2 else 0)) * u, j * u * 0.92
                    f = 1 + 0.85 * math.exp(-(x * x + y * y) / (m * 0.52) ** 2)
                    X, Y, d = W / 2 + x * f * 0.94, H / 2 + y * f * 0.94, math.hypot(x, y)
                    if -u < X < W + u and -u < Y < H + u:
                        g = d * f + 1e-6
                        e = f - 1.7 * (d / (m * 0.52)) ** 2 * math.exp(-(d / (m * 0.52)) ** 2)      # how far apart they stand there, along the way out
                        token(X, Y, u * 0.43 * max(0.34, min(f, e)), _line(x * f / g, y * f / g) if d > 1 else _grow(1), d / m * 1.5, 0.85, 0.0, False, 0 if d > 1 else 1)
            what = f"Exploding {D['noun']}"
        else:
            n = ch([4, 5])
            nx, ny = max(2, round(W / m * n)), max(2, round(H / m * n))
            cw, chh = W / nx, H / ny
            for j in range(ny):
                for i in range(nx):
                    s = 1 if (j if lay == "rows" else i) % 2 == 0 else -1
                    g = _line(float(s), 0.0) if lay == "rows" else _line(0.0, -float(s))
                    token((i + 0.5) * cw, (j + 0.5) * chh, min(cw, chh) * 0.42, g, i * 0.13 + j * 0.19, 0.95)
            what = f"Floating {D['noun']}" if lay == "rise" else f"Marching {D['noun']}"
        doc, inf = _end(S, day + "_phantom", nm, C, what, f"{D['noun']} that stand still and seem to move.", D["tags"])
        return doc, _say(inf, f", {D['day']} Background")
    make.__name__ = day + "_phantom"
    return make


def _say(inf, more):
    for q in ("title", "adobe_title", "seo"):
        if isinstance(inf.get(q), str) and "Psychedelic Rainbow Op Art Background" in inf[q]:
            inf[q] = inf[q].replace(", Psychedelic Rainbow Op Art Background", more)
    return inf


love_phantom, luck_phantom, egg_phantom = _feast("love"), _feast("luck"), _feast("egg")
STYLES = {"phantom_drip": "Melting clowns and aliens (motion illusion)", "phantom_windows": "Computer windows that seem to slide (motion illusion)", "phantom_desk": "Tunnels, rows and pop-ups of computer windows (motion illusion)", "phantom_city": "City whose lights seem to move (motion illusion)"}
GENERATORS = {"phantom_drip": phantom_drip, "phantom_windows": phantom_windows, "phantom_desk": phantom_desk, "phantom_city": phantom_city}
LOVE_S, LOVE_G = {"love_phantom": "Hearts that seem to move (type a word)"}, {"love_phantom": love_phantom}
LUCK_S, LUCK_G = {"luck_phantom": "Shamrocks that seem to move (type a word)"}, {"luck_phantom": luck_phantom}
EGG_S, EGG_G = {"egg_phantom": "Easter eggs that seem to move (type a word)"}, {"egg_phantom": egg_phantom}
