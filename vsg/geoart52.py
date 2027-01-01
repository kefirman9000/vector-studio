"""Solids in square grain (own designs):
  echo_heads   - odd heads (sliced, twisted, ringed, full of balls ...) in front of repeated type
  echo_forms   - hands, flowers, mushrooms, horns, chains and other solids in front of repeated type
  grain_panels - one solid turning from panel to panel, each in other colours
  grain_trail  - a solid dragging a trail of its own outline behind it, no words"""
import math

import pyclipper as pc

from . import params, wire
from .core import luminance
from .geoart import AND, _clip, _out, _polys
from .geoart5 import _off
from .geoart7 import _bend, _measure
from .geoart16 import _colors
from .geoart51 import F, Page, _rows, _say
from .grain import level, rects
from .overprint import SC
from .retro3d import seal

#       paper, type, shades dark to light, second lamp
LAMP = [("#F7C81E", "#140D38", ["#140D38", "#3A2FD8", "#FF6AA8", "#FFF3B8"], "#2FE0E8"), ("#FF5A2A", "#1A0A14", ["#1A0A14", "#8A1240", "#FF8A5A", "#FFF0C8"], "#5A6BFF"), ("#F2EDE0", "#14121C", ["#14121C", "#E8322E", "#FFC23A", "#FFF8E0"], "#2F8FF0"), ("#0D0B1E", "#F6F0FF", ["#1A0A4A", "#8A2FF0", "#FF5AB0", "#FFE9C8"], "#2FE8D0"), ("#1230D8", "#F6F4FF", ["#060A3A", "#5A1FC8", "#FF7AC0", "#FFF6E0"], "#3FF0FF"),
        ("#FFB3D1", "#A80F2A", ["#3A0618", "#C8142E", "#FF7A5A", "#FFF4D8"], "#7A4FF0"), ("#0C2A28", "#8AF5D8", ["#04100F", "#0F7A78", "#7AF0D0", "#FFFFF0"], "#FF7A4A"), ("#D9FF4A", "#0C1410", ["#0C1410", "#1F6A8A", "#5FE0A8", "#FFFFE8"], "#FF4FA0"), ("#EDEDEA", "#101012", ["#101012", "#55555E", "#B4B4BC", "#FFFFFF"], "#FF3A1E"), ("#B9A4FF", "#1C0F4A", ["#1C0F4A", "#E0327A", "#FF9A4A", "#FFF6C8"], "#3FD8FF"),
        ("#17181C", "#FF8A2A", ["#14080A", "#B02A12", "#FF8A2A", "#FFEFC0"], "#3A7BFF"), ("#8FE0F5", "#10204F", ["#10204F", "#2F5FE0", "#FF9AC0", "#FFFBE8"], "#FFE23A"), ("#E8322E", "#FFF2DC", ["#2A060C", "#7A0F3A", "#FF9A6A", "#FFF6DC"], "#FFC83A"), ("#FFFFFF", "#0F1A6A", ["#0F1A6A", "#2F6BFF", "#5FE0F0", "#FFFFFF"], "#FF4FA0")]


def _solid(p, nets, view, box, cell, cols, rim=None, lamp=1, edge=None, clip=None):
    """The thing with its light, a coloured second light from the other side, and a rim that keeps it off the ground."""
    put = (lambda P, c: p.put(_clip(P, clip, AND), c)) if clip else p.put
    T = wire.tones(nets, view, box, cell, (-0.55 * lamp, 0.65, 0.55))
    if edge:
        halo = {(x + a, y + b) for x, y in T for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2) if abs(a) + abs(b) < 4}
        put(rects(list(halo), cell), edge)
    wire.grain(put, T, cell, cols, 1.06, 0.0)
    if rim:
        S = wire.tones(nets, view, box, cell, (0.95 * lamp, -0.15, -0.12))
        G = [(i, j) for (i, j), t in S.items() if T.get((i, j), 1) < 0.62 and (t - 0.36) * 1.9 > level(i, j)]
        if G:
            put(rects(G, cell), rim)
    return T


def _back(p, rng, a, b, how):
    """The type behind. Gives back what may be laid over the solid again."""
    W, H, m = p.W, p.H, p.m
    v, ch = rng.uniform, rng.choice
    one = W < H * 1.2
    from . import anim
    T = anim.t()                                                              # in a video the words run past, neighbours the other way
    go = lambda s: 0.0 if T is None else (T * anim.per_loop(s)) % 1.0
    if how == "rows":
        _rows(p, rng, a, b, 0, one, ch(["turn", "turn", "edge", "all"]))
        return None
    if how == "giant":                                                        # the words as tall as the page allows
        L = a.split() + (b.split() if b != a else [])
        L = L[:4] if H > W * 0.9 else a.split()[:3]                           # whole phrases only
        i = next((i for i, q in enumerate(L[:-1]) if len(q) == 1), None)      # a lone I would become a bar: it goes with the next word
        if i is not None:
            L[i:i + 2] = [" ".join(L[i:i + 2])]
        if len(L) == 1:
            L = L * (3 if H > W * 1.2 else 2)
        mg = m * 0.045
        g = m * 0.03
        h = (H - 2 * mg - g * (len(L) - 1)) / len(L)
        front = None
        k = rng.randrange(len(L))
        for i, t in enumerate(L):
            P = p.word(t, mg, mg + i * (h + g), W - mg, mg + i * (h + g) + h, 45)
            P = _off(P, h * 0.006)
            thin = i == k and len(L) > 1 and rng.random() < 0.6
            w_ = W - 2 * mg + m * 0.12                                        # from one to the next of the same word
            for x_ in ((0.0,) if T is None else [(q + (go(12) if i % 2 else -go(12))) * w_ for q in (-1, 0, 1)]):
                if abs(x_) < W:
                    Q = P if x_ == 0 else _bend(P, lambda x, y, x_=x_: (x + x_, y))
                    if thin:
                        p.hollow(Q, m * 0.0045)
                    else:
                        p.put(Q)
        return front
    if how == "columns":                                                      # reading upwards
        n = ch([5, 7, 9]) if W > H else ch([4, 5, 6])
        mg = m * 0.045
        s = (W - 2 * mg) / n
        h = s * 0.78
        for i in range(n):
            t = (a, b)[i % 2]
            w = _measure(t, F, 40)
            k = max(1, round((H - 2 * mg) / (w * h / 1000 * 1.15)))
            L = (H - 2 * mg + s * 0.3) / k
            up = 0.0 if T is None else go(14) * 2 * L * (1 if i % 2 else -1)
            for q in range(k) if T is None else range(-3, k + 3):
                if T is not None and not -L < H - mg - q * L + up < H + L:
                    continue
                P = _bend(p.word(t, 0, 0, L - s * 0.3, h, 40), lambda x, y, i=i, q=q: (mg + i * s + (s - h) / 2 + y, H - mg - q * L - x + up))
                if (i + q) % 2:
                    p.hollow(P, max(m * 0.0022, h * 0.03))
                else:
                    p.put(P)
        return None
    if how == "slant":
        t = a if a == b else a + "  " + b
        an = v(0.12, 0.3) * ch([-1, 1])
        n = ch([7, 9, 11])
        R = math.hypot(W, H)
        s = R / n
        h = s * 0.74
        w = _measure(t + "  ", F, 40) * h / 1000
        ca, sa = math.cos(an), math.sin(an)
        for i in range(-1, n + 1):
            for q in range(-1 if T is None else -2, int(R / w) + 2):
                x0 = q * w - (i * 0.37 % 1) * w + (go(9) if i % 2 else 1 - go(9) if T is not None else 0) * w
                P = _bend(p.word(t, 0, 0, _measure(t, F, 40) * h / 1000, h, 40), lambda x, y: ((x + x0 - R / 2) * ca - (y + i * s - R / 2) * sa + W / 2, (x + x0 - R / 2) * sa + (y + i * s - R / 2) * ca + H / 2))
                if i % 2:
                    p.hollow(P, max(m * 0.0022, h * 0.03))
                else:
                    p.put(P)
        return None
    # rings of type round the middle
    from .geoart7 import _dense
    n = ch([4, 5, 6])
    r1 = math.hypot(W, H) * 0.52
    r0 = m * 0.2
    s = (r1 - r0) / n
    for i in range(n):
        t = (a, b)[i % 2]
        R = r0 + (i + 0.5) * s
        h = s * 0.72
        w = _measure(t + "  ", F, 40)
        k = max(1, round(math.tau * R / (w * h / 1000)))
        f = _measure(t, F, 40) / w
        o_ = v(0, 6)
        if T is not None:
            o_ += (1 if i % 2 else -1) * T * math.tau / k * max(1, round(k * anim.seconds() / 45))
        for q in range(k):
            P = _dense(p.word(t, 0, 0, f * 1000, 1000, 40), 14)
            P = _bend(P, lambda x, y, q=q: (W / 2 + (R + h / 2 - y / 1000 * h) * math.cos((q + x / 1000) / k * math.tau + o_), H / 2 + (R + h / 2 - y / 1000 * h) * math.sin((q + x / 1000) / k * math.tau + o_)))
            if i % 2:
                p.hollow(P, max(m * 0.0022, h * 0.03))
            else:
                p.put(P)
    return None


HEAD_NAME = {"shades": "Head With Sunglasses", "sliced": "Sliced Head", "twisted": "Twisted Head", "rings": "Head With Orbit Rings", "phones": "Head With Headphones", "visor": "Head With Visor", "bubbles": "Bubble Head", "spring": "Head With A Spring", "waves": "Wavy Head", "plain": "Mannequin Head", "halves": "Split Head", "planet": "Open Head With Balls", "stripes": "Striped Head"}
FORM_NAME = {"donuts": "Stacked Rings", "blob": "Soft Blob", "star": "Puffy Star", "flower": "Puffy Flower", "mushroom": "Mushroom", "chain": "Chain Links", "urchin": "Spiky Ball", "horn": "Spiral Horn", "twist": "Twisted Column", "ruffle": "Ruffled Ring", "hand": "Open Hand", "peace": "Peace Sign Hand", "pear": "Pear", "balls": "Ball Cluster", "steps": "Spiral Steps"}


def _page_of(rng, W, H, heads):
    paper, ink, cols, rim = _colors(rng, LAMP)
    p = Page(W, H, paper, ink)
    v, ch, m = rng.uniform, rng.choice, p.m
    a, b = _say(rng)
    how = ch(["rows", "rows", "giant", "giant", "columns", "slant", "rings"])
    _back(p, rng, a, b, how)
    kind = params.asked("fig_kind", ch(wire.heads() if heads else wire.FORMS), wire.heads() if heads else wire.FORMS)
    nets, view = (wire.odd_head if heads else wire.form)(kind, rng)
    cell = m / ch([130, 160, 200, 240])
    side = ch([-1, 1])
    if heads:
        tall = kind in ("spring", "planet")
        hh = H * v(0.9, 0.97) if W > H * 1.2 else min(m * 1.2, H * 0.9)
        cx = W * (ch([0.5, 0.5, 0.34, 0.66]) if W > H * 1.2 else 0.5)
        if H > W * 1.4 and tall:
            hh = m * 1.35
        box = (cx - hh * 0.55, H - hh * 0.97, cx + hh * 0.55, H + hh * 0.03)
        if kind == "bubbles":
            box = box[0], box[1] + hh * 0.02, box[2], box[3] + hh * 0.04
    else:
        s = m * v(0.84, 0.95)
        cx, cy = W * (ch([0.5, 0.5, 0.36, 0.64]) if W > H * 1.2 else 0.5), H * 0.5
        cx = min(W - s / 2 - m * 0.03, max(s / 2 + m * 0.03, cx)) if s < W * 0.94 else W / 2
        box = (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2)
        if kind in ("hand", "peace"):                                         # the arm comes up from below the page
            box = (cx - s / 2, H - s * 1.02, cx + s / 2, H + s * 0.1)
        elif kind == "chain" and W > H * 1.2:
            box = (cx - s * 0.75, cy - s / 2, cx + s * 0.75, cy + s / 2)
    _solid(p, nets, view, box, cell, cols, rim if rng.random() < 0.75 else None, side, paper)
    seal(p.doc, W, H)
    return p, kind, a, b, how, [paper, ink] + cols[1:3], paper


def echo_heads(rng, W, H, pal=None):
    p, kind, a, _b, _how, cols, bg = _page_of(rng, W, H, True)
    nm = HEAD_NAME[kind]
    title = f"Surreal Dithered {nm} Over Repeated {a.title()} Typography, 3D Bust Poster With Bitmap Gradient Shading, Retro Pixel Grain, Y2K Album Art Style"
    return p.doc, _out("echo_heads", f"Dithered {nm}", title, [f"Surreal {nm} Poster", "Dithered 3D Bust", "Echo Type Album Art"], "A strange head shaded in square grain in front of repeated type.", ["head", "bust", "surreal", "dither", "bitmap", "3d", "typography", "poster", "retro", "album art"], cols, bg)


def echo_forms(rng, W, H, pal=None):
    p, kind, a, _b, _how, cols, bg = _page_of(rng, W, H, False)
    nm = FORM_NAME[kind]
    title = f"Dithered 3D {nm} Over Repeated {a.title()} Typography, Bitmap Gradient Shading, Bold Echo Type Poster, Retro Pixel Grain, Y2K Graphic Design"
    return p.doc, _out("echo_forms", f"Dithered {nm}", title, [f"Dithered {nm} Poster", "3D Bitmap Shape", "Echo Type Poster"], "A solid shaded in square grain in front of repeated type.", [nm.lower(), "dither", "bitmap", "3d", "typography", "poster", "retro", "pixel", "gradient", "y2k"], cols, bg)


def grain_panels(rng, W, H, pal=None):
    v, ch = rng.uniform, rng.choice
    heads = rng.random() < 0.5
    if params.get().fig_kind in HEAD_NAME or params.get().fig_kind in FORM_NAME:
        heads = params.get().fig_kind in HEAD_NAME
    many = rng.sample(LAMP, len(LAMP))
    first = _colors(rng, LAMP)
    many = [first] + [c for c in many if c != first]
    p = Page(W, H, first[0], first[1])
    r = W / H
    nx, ny = ch([(2, 2), (3, 2), (4, 2), (3, 1)] if r > 1.2 else [(2, 2), (3, 3)] if r > 0.8 else [(2, 3), (2, 4), (1, 3)])
    cw, chh = W / nx, H / ny
    cell = min(cw, chh) / ch([80, 100, 120])
    same = rng.random() < 0.6
    pool = list(wire.heads() if heads else wire.FORMS)
    seed = rng.randrange(10 ** 6)
    import random
    drawn = ch(pool)
    kind = params.asked("fig_kind", drawn, pool)
    same = same or kind != drawn
    bag = list(dict.fromkeys(rng.sample(pool, len(pool))))
    for j in range(ny):
        for i in range(nx):
            q = j * nx + i
            paper, _ink_, cols, rim = many[q % len(many)]
            x0, y0, x1, y1 = i * cw, j * chh, (i + 1) * cw, (j + 1) * chh
            clip = _polys([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])
            p.box(x0, y0, x1 + (0.5 if x1 < W else 0), y1 + (0.5 if y1 < H else 0), paper)
            if rng.random() < 0.65:                                           # a disc behind, fading in the same grain
                R = min(cw, chh) * v(0.36, 0.44)
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                G = [(a, b) for b in range(int((cy - R) / cell), int((cy + R) / cell) + 1) for a in range(int((cx - R) / cell), int((cx + R) / cell) + 1) if math.hypot((a + 0.5) * cell - cx, (b + 0.5) * cell - cy) < R and 1.05 - ((b + 0.5) * cell - cy + R) / (2 * R) * 1.1 > level(a, b)]
                if G:
                    p.put(_clip(rects(G, cell), clip, AND), rim if abs(luminance(rim) - luminance(paper)) > 0.12 else cols[2])
            k = kind if same else bag[q % len(bag)]
            nets, view = (wire.odd_head if heads else wire.form)(k, random.Random(seed) if same else rng)
            if same:                                                          # a little further round each time
                an = -0.9 + 1.8 * q / max(1, nx * ny - 1) if heads else q * math.tau / (nx * ny)
                view = wire.turn(an + (math.pi / 2 if heads else 0), 0.08 if heads and k not in ("sliced", "stripes") else 0.3, 0 if heads else v(-0.25, 0.25))
                if k in ("star", "flower", "hand", "peace"):
                    view = wire.turn(-0.6 + 1.2 * q / max(1, nx * ny - 1), 0.12, v(-0.2, 0.2))
            s = min(cw, chh)
            if heads:
                box = ((x0 + x1) / 2 - s * 0.55, y1 - s * 0.9, (x0 + x1) / 2 + s * 0.55, y1 + s * 0.04)
            elif k in ("hand", "peace"):
                box = ((x0 + x1) / 2 - s * 0.5, y1 - s * 0.94, (x0 + x1) / 2 + s * 0.5, y1 + s * 0.1)
            else:
                box = ((x0 + x1) / 2 - s * 0.42, (y0 + y1) / 2 - s * 0.42, (x0 + x1) / 2 + s * 0.42, (y0 + y1) / 2 + s * 0.42)
            _solid(p, nets, view, box, cell, cols, rim, 1, None, clip)
    seal(p.doc, W, H)
    nm = (HEAD_NAME if heads else FORM_NAME)[kind] if same else "Heads" if heads else "Shapes"
    title = f"Pop Art Panels With Dithered 3D {nm}, Bitmap Gradient Shading In Bright Colors, Retro Pixel Grain Grid Poster, Modern Y2K Graphic Art"
    return p.doc, _out("grain_panels", f"Dithered {nm} Panels", title, [f"{nm} Pop Art Grid", "Dithered 3D Panels", "Bitmap Color Grid"], "Panels in bright colours, each with a solid shaded in square grain.", ["pop art", "dither", "bitmap", "3d", "grid", "panels", "colorful", "retro", "pixel", nm.lower()], [c[0] for c in many[:4]], first[0])


def _smooth(S, c):
    """The outline of a shape of squares, its steps ironed out."""
    R = pc.JT_ROUND
    S = _off(_off(_off(S, 3 * c, R), -5 * c, R), 2 * c, R)
    out = []
    for r in S:
        P = [(x / SC, y / SC) for x, y in r]
        L = [math.dist(P[i - 1], P[i]) for i in range(len(P))]
        n = int(sum(L) / (1.2 * c))
        if n < 14:
            continue
        Q, i, at = [], 0, 0.0                                                 # points at even steps, then each the mean of its neighbours
        st = sum(L) / n
        for q in range(n):
            t = q * st
            while at + L[i] < t and i < len(P) - 1:
                at += L[i]
                i += 1
            f = (t - at) / (L[i] or 1)
            Q.append((P[i - 1][0] + (P[i][0] - P[i - 1][0]) * f, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * f))
        for _ in range(3):
            Q = [tuple(sum(Q[(q + w) % n][z] for w in (-2, -1, 0, 1, 2)) / 5 for z in (0, 1)) for q in range(n)]
        out.append(Q)
    return pc.SimplifyPolygons([[(int(x * SC), int(y * SC)) for x, y in Q] for Q in out], pc.PFT_EVENODD)


def grain_trail(rng, W, H, pal=None):
    paper, _ink_, cols, rim = _colors(rng, LAMP)
    v, ch = rng.uniform, rng.choice
    p = Page(W, H, paper, cols[0])
    m = p.m
    heads = rng.random() < 0.45
    kind = ch([k for k in wire.heads() if k != "bubbles"] if heads else [k for k in wire.FORMS if k not in ("urchin", "balls")])
    kind = params.asked("fig_kind", kind, (set(HEAD_NAME) | set(wire.FORMS)) - {"bubbles"})
    heads = kind not in wire.FORMS
    nets, view = (wire.odd_head if heads else wire.form)(kind, rng)
    cell = m / ch([140, 170, 210])
    how = ch(["slide", "grow", "grow"])
    s = m * (v(0.56, 0.66) if how != "slide" else v(0.6, 0.72))
    e = ch([-1, 1])
    wide = W > H * 1.2
    gap = m * v(0.05, 0.085)
    way = (e, -v(0.0, 0.3)) if wide else (e * v(0.25, 0.5), -1.0)              # the trail runs off the page
    n = int((W if wide else H) / gap) + 2 if how == "slide" else 0
    cx = W / 2 - (e * (W * 0.24 if wide else W * 0.08) if how == "slide" else 0)
    cy = H * 0.5 + ((H * 0.05 if wide else H * 0.2) if how == "slide" else 0)
    if how == "grow":
        n = int(math.hypot(W, H) * 0.62 / gap) + 1
    if heads and how == "grow":
        cy = H - s * 0.46
    box = (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2)
    T = wire.tones(nets, view, box, cell, (-0.55, 0.65, 0.55))
    S = rects(list(T), cell)
    S = _smooth(S, cell)
    band = [cols[1], cols[2], rim, cols[3]] if rng.random() < 0.75 else [cols[2], cols[3], rim]
    for i in range(n, 0, -1):
        c = band[i % len(band)]
        if how == "grow":
            P = _off([r for r in S if pc.Orientation(r)] or S, i * gap * (0.8 + 0.6 * i / n), pc.JT_ROUND)
        else:
            P = _bend(S, lambda x, y, i=i: (x + way[0] * gap * i, y + way[1] * gap * i))
        p.put(_off(P, m * 0.0035, pc.JT_ROUND), cols[0])
        p.put(P, c)
    p.put(_off(S, m * 0.007, pc.JT_ROUND), cols[0])
    _solid(p, nets, view, box, cell, cols, rim, 1, None)
    seal(p.doc, W, H)
    nm = (HEAD_NAME if heads else FORM_NAME)[kind]
    title = f"Dithered 3D {nm} With Colorful Echo Trail, Repeating Outline Motion Effect, Bitmap Gradient Shading, Retro Psychedelic Poster Art"
    return p.doc, _out("grain_trail", f"Dithered {nm} With Echo Trail", title, [f"{nm} Echo Trail", "Colorful Outline Echo", "Retro Dithered 3D Art"], "A solid in square grain with rings or a trail of its own outline.", ["echo", "trail", "dither", "bitmap", "3d", "psychedelic", "colorful", "retro", "motion", nm.lower()], [paper] + cols[1:], paper)


STYLES = {"echo_heads": "Surreal dithered heads and type", "echo_forms": "Dithered 3D shapes and type", "grain_panels": "Dithered 3D color panels", "grain_trail": "Dithered 3D with an echo trail"}
GENERATORS = {"echo_heads": echo_heads, "echo_forms": echo_forms, "grain_panels": grain_panels, "grain_trail": grain_trail}
OPTIONS = ((("echo_forms",), [("fig_kind", "What is shown", {"auto": "Random", **FORM_NAME})]), (("echo_heads",), [("fig_kind", "What is shown", {"auto": "Random", **{k: HEAD_NAME[k] for k in wire.heads()}})]),
           (("grain_trail", "grain_panels"), [("fig_kind", "What is shown", {"auto": "Random", **FORM_NAME, **{k: HEAD_NAME[k] for k in wire.heads() if k != "bubbles"}})]))
