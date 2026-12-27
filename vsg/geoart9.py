"""Third group of late December references (own designs, general techniques):
  shadow_forms  - giant letters lit from above, stepping out of black
  string_flow   - sheets of fine threads stretched between moving curves
  pixel_shadows - square pixels throwing long coloured, dithered shadows
  quad_lines    - tiles inside tiles, all drawn with parallel lines
  disc_sweep    - one disc dragged along a path while its colour keeps changing
  iso_maze      - labyrinths drawn on isometric floors and walls
  poly_blocks   - rounded blocks that fit together like a puzzle
  aura_smile    - soft glowing rings of colour around simple curves
  ray_words     - words filled with nested rainbow frames over a burst of rays
  zig_blocks    - zigzag bars and stairs in three flat tones, piled up"""
import math

import pyclipper as pc

from .core import Doc, Path, Shape, luminance, mix, polygon
from . import wordbank as _wb
from .geoart import AND, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot, _stripes
from .geoart3 import _rect
from .geoart4 import _pick
from .geoart5 import _letter, _off
from .geoart6 import _measure, _word
from .geoart7 import _ink
from .overprint import SC, _union
from .posterart import _dither_layer
from .retro3d import seal
from .spectrum import _ramp


# ---------------------------------------------------------------- letters out of the dark
SHADE = [("Emerald", "#010805", "#0AA04A", ["#1EFFE0", "#8AFF3A", "#FF4A3A"]), ("Cobalt", "#02030C", "#2A58F0", ["#FF5AC8", "#5AF0FF", "#FFE01E"]), ("Crimson", "#0A0204", "#E8243E", ["#FFB01E", "#FF9AD0", "#FFF4E0"]), ("Violet", "#06030E", "#8A3AF0", ["#FF7A3A", "#3AF0B0", "#FFD0F0"]),
         ("Amber", "#0A0602", "#F09A1E", ["#FF4A2A", "#FFF0A0", "#1ED0C0"]), ("Silver", "#050507", "#B8BCC8", ["#FF3A5A", "#3AC8FF", "#FFE03A"])]
NIGHT = [["AFTER", "DARK"], ["MIDNIGHT", "SUN"], ["ECLIPSE"], ["NIGHT", "GARDEN"], ["SHADOW", "PLAY"], ["DEEP", "FOREST"], ["MOON", "RISE"], ["SILENT", "CITY"], ["VELVET", "HOUR"], ["LOW", "LIGHT"], ["DUSK", "TILL", "DAWN"], ["NOCTURNE"], ["DREAM", "STATE"]]


def shadow_forms(rng, W, H, pal=None):
    name, dark, col, hot = rng.choice(SHADE)
    doc = Doc(W, H, dark)
    doc.layer("Letters")
    page = _page(W, H)
    m = min(W, H)
    words = rng.choice([w for w in NIGHT if len(w) > 1] if W < H * 1.3 else NIGHT)
    key = rng.choice(["montserrat_bold", "abril", "montserrat_bold", "fredoka"])
    if W < H * 0.8:                                                      # tall page: break long words
        words = [q for w in words for q in ([w] if len(w) < 6 else _wb.halves(w, len(w) // 2))]
    mg = m * 0.045
    wts = [min(1.6, 1 / max(0.35, _measure(w, key, 30) / 4000)) for w in words]
    top = H * 0.13
    hh = [(H - top - mg - m * 0.035 * (len(words) - 1)) * t / sum(wts) for t in wts]
    vx, vy = W * rng.uniform(0.35, 0.65), -H * rng.uniform(0.6, 1.1)           # everything is drawn out towards a light high above
    depth = rng.uniform(0.1, 0.15)
    y = top
    n_hot = 0
    letters = []
    for w, h in zip(words, hh):
        for ch, a, b, c, d in _word(w, key, mg, y, W - mg, y + h, 30)[1]:
            letters.append((ch, a, b, c, d))
        y += h + m * 0.035
    hot_i = set(rng.sample(range(len(letters)), min(len(letters), rng.choice([1, 2]))))
    steps = 26
    for li, (ch, a, b, c, d) in enumerate(letters):
        P = _ink(_word(ch, key, a, b, c, d)[0])
        k0 = col if li not in hot_i else rng.choice(hot)
        T = lambda x, y_, f: (x + (vx - x) * f, y_ + (vy - y_) * f)
        sides = {}
        for ring in P:
            r = [(x / SC, y_ / SC) for x, y_ in ring]
            for (x0, y0), (x1, y1) in zip(r, r[1:] + r[:1]):
                L = math.hypot(x1 - x0, y1 - y0)
                if L < 1e-6:
                    continue
                nx, ny = (y1 - y0) / L, -(x1 - x0) / L                     # outward for clipper's outer rings
                dx, dy = vx - (x0 + x1) / 2, vy - (y0 + y1) / 2
                D = math.hypot(dx, dy)
                vis = (nx * dx + ny * dy) / D
                if vis <= 0.01:
                    continue
                lit = max(0.3, min(1, 0.34 + 0.95 * max(0, -ny) * 0.75 + 0.45 * max(0, -nx * 0.7)))
                for s in range(steps):                                    # bright by the letter, gone into the dark at the back
                    f0, f1 = depth * s / steps, depth * (s + 1.25) / steps
                    tone = round(lit * (1 - s / steps) ** 1.25 * 48)
                    sides.setdefault((s, tone), []).append([T(x0, y0, f0), T(x1, y1, f0), T(x1, y1, f1), T(x0, y0, f1)])
        for (s, tone), Q in sorted(sides.items(), key=lambda q: (-q[0][0], q[0][1])):
            _put(doc, "Letters", _clip(_union(_polys(Q)), page, AND), mix(dark, k0, tone / 48))
        g = rng.choice(["left", "low", "right"])                              # the face itself: nearly black, a glow creeping in from one side
        A, B = {"left": ((a, 0), (c, 0)), "right": ((c, 0), (a, 0)), "low": ((0, d), (0, b))}[g]
        face = [mix(dark, k0, 0.8 * max(0, 1 - q / 14) ** 1.6) for q in range(24)]
        _grad(doc, "Letters", _clip(P, page, AND), A, B, face)
    seal(doc, W, H)
    tx = " ".join(words).title() if W >= H * 0.8 else "Midnight Type"
    title = f"{tx} Giant 3D Letters Emerging from Black in {name} Light, Dramatic Shadow Typography, Moody Modern Poster Background"
    return doc, _out("shadow_forms", "Letters in the Dark", title, [f"{name} Shadow Typography", "Dark 3D Lettering", "Moody Night Poster"],
                     "Huge black letters catch the light only along their upper edges and sink back into the dark.",
                     ["typography", "3d letters", "dark", "shadow", "dramatic", "night", "poster", "moody", "light"], [col, dark] + hot, dark)


# ---------------------------------------------------------------- threads between curves
STR = [("Embers", "#3A0208", ["#F0A01E", "#1E9AF0", "#FF7AA8", "#FF2A1E", "#1EC8E8"]), ("Deep Sea", "#02101E", ["#3AE8D8", "#2A7AF0", "#C8F8FF", "#8A6AFF"]), ("Orchid", "#1A0428", ["#FF6AD0", "#FFB45A", "#9A6AFF", "#5AE0F0"]), ("Forest", "#04140C", ["#B8F05A", "#2AD88A", "#F8E08A", "#1EA8B8"]), ("Paper", "#F6F1E6", ["#1E2A5A", "#D83A2A", "#1E8A8A", "#E89A1E"])]


def string_flow(rng, W, H, pal=None):
    name, bg, cols = rng.choice(STR)
    doc = Doc(W, H, bg)
    doc.layer("Threads")
    m = min(W, H)

    def spline(P, n):
        out = []
        P = [P[-1]] + P + P[:2]
        for i in range(1, len(P) - 2):
            for q in range(n):
                t = q / n
                out.append(tuple(0.5 * (2 * P[i][z] + (P[i + 1][z] - P[i - 1][z]) * t + (2 * P[i - 1][z] - 5 * P[i][z] + 4 * P[i + 1][z] - P[i + 2][z]) * t * t + (3 * P[i][z] - P[i - 1][z] - 3 * P[i + 1][z] + P[i + 2][z]) * t ** 3) for z in (0, 1)))
        return out
    # two or three round windows that the threads bend around
    holes = []
    for _ in range(60):
        if len(holes) >= rng.choice([2, 3]):
            break
        r = m * rng.uniform(0.13, 0.21)
        x, y = rng.uniform(W * 0.2, W * 0.8), rng.uniform(H * 0.25, H * 0.75)
        if all(math.hypot(x - a, y - b) > (r + c) * 1.35 for a, b, c in holes):
            holes.append((x, y, r))
    lw = m * 0.0017
    dark = luminance(bg) < 0.4
    for s in range(rng.choice([8, 9, 10])):
        hx, hy, hr = holes[s % len(holes)]
        col = cols[s % len(cols)]
        n = rng.choice([150, 190, 230])
        k = rng.choice([5, 6, 7])
        a0 = rng.uniform(0, 6.3)
        span = rng.uniform(0.55, 1.0) * 2 * math.pi
        inner = [(hx + hr * math.cos(a0 + span * q / n), hy + hr * math.sin(a0 + span * q / n)) for q in range(n)]
        far = [(hx + (W * 0.6) * rng.uniform(0.6, 1.1) * math.cos(a0 + q / k * 2 * math.pi), hy + (H * 0.6) * rng.uniform(0.6, 1.1) * math.sin(a0 + q / k * 2 * math.pi)) for q in range(k)]
        F = spline([(min(W * 0.96, max(W * 0.04, x)), min(H * 0.95, max(H * 0.05, y))) for x, y in far], 60)
        lag = rng.uniform(-0.18, 0.18)
        tw = rng.uniform(0.35, 0.8) * rng.choice([1, -1])
        dash = rng.random() < 0.3
        for q in range(n):
            x0, y0 = inner[q]
            x3, y3 = F[int(((q / n * span / (2 * math.pi) + lag) % 1.0) * (len(F) - 1))]
            ang = a0 + span * q / n
            d = math.hypot(x3 - x0, y3 - y0)
            tx, ty = -math.sin(ang) * tw / abs(tw), math.cos(ang) * tw / abs(tw)       # leave the ring along its edge, then swing out
            x1, y1 = x0 + tx * d * 0.45, y0 + ty * d * 0.45
            x2, y2 = x3 + (hx - x3) * 0.3, y3 + (hy - y3) * 0.3
            pts = [((1 - t) ** 3 * x0 + 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t * t * x2 + t ** 3 * x3, (1 - t) ** 3 * y0 + 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t * t * y2 + t ** 3 * y3) for t in (z / 44 for z in range(45))]
            for z in range(3):                                             # brighter by the ring, fading on the way out
                seg = pts[z * 14:(z + 1) * 14 + 3]
                c = mix(col, "#FFFFFF" if dark else bg, 0.12) if z == 0 else mix(col, bg, 0.16 * z + 0.02)
                if dash and z:
                    p = Path()
                    for i in range(len(seg) - 1):
                        p.M(*seg[i])
                        p.L((seg[i][0] + seg[i + 1][0]) / 2, (seg[i][1] + seg[i + 1][1]) / 2)
                    doc.add("Threads", Shape(p, stroke=c, width=lw * 1.5, cap="round"))
                else:
                    doc.add("Threads", Shape(polygon(seg, closed=False), stroke=c, width=lw))
    title = f"Flowing Thread Sculpture, Fine Curved Lines Stretched around Circular Voids in {name} Colors, Generative String Art, Elegant Abstract Background"
    return doc, _out("string_flow", "Flowing Thread Sculpture", title, ["Generative String Art", "Fine Line Flow", "Curved Thread Geometry"],
                     "Hundreds of fine threads leave the rims of a few empty circles and swing out into soft sheets.",
                     ["string art", "threads", "generative", "flow", "fine lines", "curves", "elegant", "motion", "organic"], cols, bg)


# ---------------------------------------------------------------- pixels with long shadows
PXS = [("#E9EDF6", ["#1E2AA8", "#F01EE0", "#5AC0DC", "#FF1E50", "#FF8A1E", "#0A1430", "#A00AE0"]), ("#FFF3E4", ["#E4472E", "#F6A81E", "#1E4A6A", "#2AA08A", "#7A2A5A", "#F48AA0"]), ("#0E1024", ["#FF4AA8", "#FFC83A", "#3AD8E8", "#7A5AFF", "#F4F0FF", "#FF6A3A"]), ("#E6F5EA", ["#0A6A4A", "#1EB478", "#F2C230", "#F0603A", "#123A5A", "#9AD85A"])]


def pixel_shadows(rng, W, H, pal=None):
    bg, cols = rng.choice(PXS)
    doc = Doc(W, H, bg)
    for l in ("Shadows", "Pixels"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    u = m / rng.choice([8, 8, 10])
    vx, vy = W * rng.uniform(0.1, 0.5), -H * rng.uniform(0.25, 0.7)            # the light
    nx, ny = math.ceil(W / u), math.ceil(H / u)
    taken, sq = set(), []
    for _ in range(int(nx * ny * 0.2)):
        i, j = rng.randrange(nx), rng.randrange(ny)
        if rng.random() < 0.55 and sq:                                       # new ones like to touch a corner of an old one
            a, b = rng.choice(list(taken))
            i, j = a + rng.choice([-1, 1]), b + rng.choice([-1, 1])
        if 0 <= i < nx and 0 <= j < ny and (i, j) not in taken:
            taken.add((i, j))
            sq.append((i * u, j * u, u, _pick(rng, cols, sq[-1][3] if sq else None)))
    for _ in range(int(nx * ny * 0.35)):
        s = u * rng.choice([0.5, 0.25, 0.25, 0.125, 0.125])
        sq.append((round(rng.uniform(0, W) / s) * s, round(rng.uniform(0, H) / s) * s, s, rng.choice(cols)))
    sq.sort(key=lambda q: (q[2] < u, q[1]))
    items = []
    import numpy as np
    for x, y, s, c in sq:
        ln = s * rng.uniform(1.6, 3.2)
        cx, cy = x + s / 2, y + s / 2
        d = math.hypot(cx - vx, cy - vy)
        dx, dy = (cx - vx) / d * ln, (cy - vy) / d * ln
        g = 1 + 0.35 * ln / d
        base = _rect(x, y, x + s, y + s)
        end = [(cx + (p - cx) * g + dx, cy + (q - cy) * g + dy) for p, q in base]
        from .geoart2 import _hull
        P = _clip(_clip(_polys([_hull(base + end)]), _polys([base]), SUB), page, AND)
        if not P:
            continue
        ex, ey = dx / ln, dy / ln
        off = s * 0.5 * (abs(ex) + abs(ey))
        tf = lambda X, Y, cx=cx, cy=cy, ex=ex, ey=ey, off=off, ln=ln: np.clip(1 - (((X - cx) * ex + (Y - cy) * ey) - off * 0.75) / ln, 0, 1) ** 1.25 * 0.95
        items.append((P, mix(c, bg, 0.3), tf))
        if dx > 0:                                                         # the side of the block away from the light is a little darker
            side = _clip(_clip(_polys([[(x + s, y), (x + s, y + s), end[2], end[1]]]), _polys([base]), SUB), page, AND)
            if side:
                items.append((side, mix(mix(c, "#0A0A2A", 0.25), bg, 0.12), lambda X, Y, f=tf: f(X, Y) * 0.8))
    _dither_layer(doc, "Shadows", W, H, items, rng, max(300, int(520 * W / math.sqrt(W * H))))
    for x, y, s, c in sq:
        P = _clip(_polys([_rect(x, y, x + s, y + s)]), page, AND)
        if P:
            _grad(doc, "Pixels", P, (x, y), (x, y + s), _ramp([mix(c, "#FFFFFF", 0.07), c, mix(c, "#0A0A2A", 0.07)], 8))
    title = "Bright Square Pixels Casting Long Dithered Shadows, Grainy Gradient Light Rays, Floating Digital Blocks, Modern Data Abstract Background"
    return doc, _out("pixel_shadows", "Pixels with Long Shadows", title, ["Dithered Pixel Shadows", "Floating Square Blocks", "Grainy Gradient Pixels"],
                     "Squares of every size float over the page and throw long coloured shadows that crumble into grain.",
                     ["pixels", "squares", "dither", "grain", "shadows", "digital", "gradient", "data", "modern"], cols[:5], bg)


# ---------------------------------------------------------------- lines in tiles in tiles
QL = [("#0A0A0C", ["#F6F6F2"]), ("#F4EFE4", ["#16161C"]), ("#0B1E5A", ["#FFFFFF", "#8AC8FF"]), ("#E8432A", ["#FFF1DC"]), ("#0A2A22", ["#F6C945", "#7AE0B0"]), ("#1A0A2E", ["#FF6AB0", "#7AE8FF", "#FFE27A"])]


def quad_lines(rng, W, H, pal=None):
    bg, cols = rng.choice(QL)
    doc = Doc(W, H, bg)
    doc.layer("Lines")
    m = min(W, H)
    mg = m * rng.choice([0.0, 0.045])
    big = (m - 2 * mg) / rng.choice([2, 3, 3])
    nx, ny = max(1, round((W - 2 * mg) / big)), max(1, round((H - 2 * mg) / big))
    s = min((W - 2 * mg) / nx, (H - 2 * mg) / ny)
    if not mg:
        s = max(W / nx, H / ny)
    ox, oy = (W - nx * s) / 2, (H - ny * s) / 2
    lw = m * rng.uniform(0.0026, 0.0034)
    paths = {}

    def st(c, pts, closed=False):
        p = paths.setdefault(c, Path())
        p.M(*pts[0])
        for q in pts[1:]:
            p.L(*q)
        if closed:
            p.Z()

    def tile(x, y, s, d):
        if d < 3 and (d == 0 and rng.random() < 0.8 or d and rng.random() < 0.6):
            for a in (0, 1):
                for b in (0, 1):
                    tile(x + a * s / 2, y + b * s / 2, s / 2, d + 1)
            return
        c = rng.choice(cols)
        n = {0: 14, 1: 9, 2: 6, 3: 5}[d] if rng.random() < 0.75 else {0: 8, 1: 5, 2: 3, 3: 2}[d]
        k = rng.choice(["arcs", "arcs", "box", "bars", "corner", "corner", "gate", "drop"])
        r = rng.randrange(4)
        T = lambda P: _rot([(x + s / 2 + (a - 0.5) * s, y + s / 2 + (b - 0.5) * s) for a, b in P], r * math.pi / 2, x + s / 2, y + s / 2)
        st(c, T([(0, 0), (1, 0), (1, 1), (0, 1)]), True)
        for z in range(1, n):
            f = z / n
            if k == "arcs":
                st(c, T(_ell(0, 0, f, f, 0, math.pi / 2, max(10, int(36 * f)))))
            elif k == "box":
                if f < 1 and z <= n * 0.8:
                    e = f * 0.5
                    st(c, T([(e, e), (1 - e, e), (1 - e, 1 - e), (e, 1 - e)]), True)
            elif k == "bars":
                st(c, T([(f, 0), (f, 1)]))
            elif k == "corner":
                st(c, T([(f, 1), (f, f), (1, f)]))
            elif k == "gate":
                if f * 0.5 < 0.48:
                    st(c, T([(f * 0.5, 1), (f * 0.5, f * 0.5), (1 - f * 0.5, f * 0.5), (1 - f * 0.5, 1)]))
            else:                                                          # round on one corner, square on the other
                st(c, T([(f, 1), (f, 0.5)] if False else [(1 - f, 0)] + _ell(1, 0, f, f, math.pi, math.pi / 2, max(8, int(30 * f)))[1:]))
        if k == "arcs" and rng.random() < 0.3:
            doc.add("Lines", Shape(polygon(T([(0, 0)] + _ell(0, 0, 1 / n, 1 / n, 0, math.pi / 2, 12))), fill=c))
    for i in range(nx):
        for j in range(ny):
            tile(ox + i * s, oy + j * s, s, 0)
    for c, p in paths.items():
        doc.add("Lines", Shape(p, stroke=c, width=lw, cap="square", join="miter"))
    if mg:
        pass
    title = "Nested Tiles of Parallel Lines, Arcs and Squares, Generative Labyrinth Line Art, Detailed Black and White Op Art Pattern Background" if len(cols) == 1 else "Nested Tiles of Parallel Lines, Arcs and Squares, Generative Labyrinth Line Art, Detailed Geometric Op Art Pattern Background"
    return doc, _out("quad_lines", "Nested Line Tiles", title, ["Generative Line Tiles", "Parallel Line Labyrinth", "Op Art Tile Pattern"],
                     "Every tile is ruled with parallel lines, and tiles split into smaller and smaller ones.",
                     ["line art", "tiles", "generative", "op art", "labyrinth", "parallel lines", "arcs", "pattern", "detailed"], cols + [bg], bg)


# ---------------------------------------------------------------- a disc on the move
SWP = [("#EFEBE4", ["#FF8A6A", "#0A5AC8", "#0A8A4A", "#FFC81E", "#FF3A1E", "#FF2AB0", "#8A4AF0", "#FFD8E0", "#FF6A1E"]), ("#0C0A1A", ["#FF3E8A", "#FF9A3A", "#FFE86A", "#3AE0B0", "#2A8AFF", "#8A3AFF", "#FF6AD0"]), ("#F6F0FF", ["#3A1EC8", "#8A5AFF", "#FF7AC8", "#FFB45A", "#FFF0A0", "#5AE0D8", "#1E6AF0"]), ("#0A2A2E", ["#FFE8B0", "#FF9A5A", "#E8403A", "#8A1E5A", "#2A7AA8", "#6AE8C8"])]


def disc_sweep(rng, W, H, pal=None):
    bg, cols = rng.choice(SWP)
    doc = Doc(W, H, bg)
    for l in ("Sweep", "Lines"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    ramp = _ramp(cols + cols[:1], 1440)
    tall = H > W
    form = rng.choice(["snake", "spiral", "knot", "snake"])
    r = m * rng.uniform(0.13, 0.17)
    N = 420
    L0, S0 = (H, W) if tall else (W, H)
    pts = []
    for i in range(N + 1):
        t = i / N
        if form == "snake":                                               # back and forth across the page
            k = max(2, round(L0 / S0 * 2.2))
            a, b = 0.5 + (0.5 - r / L0 * 1.35) * (2 * t - 1), 0.5 + (0.5 - r / S0 * 1.35) * math.sin(t * k * math.pi * 2 + 0.6)
            p = (a * L0, b * S0)
        elif form == "spiral":
            a = t * 2 * math.pi * 2.3 + 0.4
            q = 0.08 + 0.92 * t
            p = (L0 / 2 + (L0 / 2 - r * 1.3) * q * math.cos(a), S0 / 2 + (S0 / 2 - r * 1.3) * q * math.sin(a))
        else:
            a = t * 2 * math.pi
            p = (L0 / 2 + (L0 / 2 - r * 1.3) * math.sin(3 * a + 0.5), S0 / 2 + (S0 / 2 - r * 1.3) * math.sin(2 * a))
        pts.append((p[1], p[0]) if tall else p)
    # even steps along the way
    D = [0.0]
    for p, q in zip(pts, pts[1:]):
        D.append(D[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    st = r * 0.012
    n = int(D[-1] / st)
    P, i = [], 0
    for z in range(n + 1):
        w = min(D[-1], z * st)
        while i < N - 1 and D[i + 1] < w:
            i += 1
        f = (w - D[i]) / ((D[i + 1] - D[i]) or 1)
        P.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f))
    speed = rng.uniform(0.9, 1.6)
    ph = rng.random()
    breathe = rng.choice([0, 0.25, 0.35])
    rad = lambda z: r * (1 + breathe * math.sin(z / n * 9))
    tone = lambda z: ramp[int(((z / n * speed + ph) % 1.0) * 1439)]
    group = max(1, n // 1900)
    for z in range(0, n + 1, group):                                        # each step a new disc in a slightly new colour
        x, y = P[z]
        _put(doc, "Sweep", _clip(_polys([_ell(x, y, rad(z), rad(z), n=64)]), page, AND), tone(z))
    x, y = P[-1]                                                            # the disc it ends on keeps a soft gradient
    R = rad(n)
    # fine lines riding over parts of the way: the same discs as outlines, in the colour from elsewhere on the path
    lw = m * 0.0009
    for _ in range(rng.choice([4, 5, 6])):
        a = rng.randrange(0, int(n * 0.85))
        b = a + int(n * rng.uniform(0.06, 0.12))
        dd = rng.uniform(0.3, 0.6)
        sc = rng.uniform(0.55, 0.9)
        for z in range(a, min(n, b), max(2, int(r * 0.055 / st))):
            f = 1 - 0.75 * (z - a) / (b - a)
            doc.add("Lines", Shape(polygon(_ell(P[z][0], P[z][1], rad(z) * sc * f, rad(z) * sc * f, n=60)[:-1]), stroke=mix(ramp[int(((z / n * speed + ph + dd) % 1.0) * 1439)], "#FFFFFF", 0.3), width=lw))
    title = "Rolling Gradient Ribbon Made by a Moving Disc, Smooth 3D Color Tube with Fine Line Details, Vibrant Motion Poster Style Abstract Background"
    return doc, _out("disc_sweep", "Rolling Gradient Ribbon", title, ["3D Gradient Tube", "Rolling Disc Ribbon", "Colorful Motion Shape"],
                     "One disc rolls along a path, changing colour all the way, and leaves a glossy gradient body behind it.",
                     ["gradient", "ribbon", "3d", "tube", "motion", "vibrant", "smooth", "poster", "spectrum"], cols[:5], bg)


# ---------------------------------------------------------------- isometric labyrinth
MAZE = [["#0E9E48", "#6AC038", "#E6DFD4", "#1072B8", "#744064", "#EE5250", "#F49494", "#FFBC40", "#FF6A1E"], ["#2A1E5C", "#5A3AB0", "#FF7AA8", "#FFC24A", "#3AC8C0", "#F6EEFF", "#E0405A"], ["#0A4A52", "#1E8A88", "#F4E4C0", "#F09A3A", "#D84A2E", "#8AD0B4", "#2A2A3A"], ["#1B2A6A", "#2A6AE0", "#8AD0FF", "#FFFFFF", "#FF5A3A", "#FFD23A", "#12123A"]]


def iso_maze(rng, W, H, pal=None):
    cols = rng.choice(MAZE)
    doc = Doc(W, H, cols[0])
    for l in ("Fields", "Paths"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    u = m / rng.choice([26, 32, 38])
    c30, s30 = 0.8660254, 0.5
    ex, ey = (c30 * u, s30 * u), (-c30 * u, s30 * u)
    I = lambda x, y: (W / 2 + x * ex[0] + y * ey[0], H / 2 + x * ex[1] + y * ey[1])
    R = int(math.hypot(W, H) / u * 0.75) + 2
    # big coloured fields: slabs of floor and wall, later ones on top
    fields = []
    area = W * H / (u * u)
    for _ in range(int(area / rng.choice([34, 40, 48]))):
        px, py = rng.uniform(-0.12, 1.0) * W - W / 2, rng.uniform(-0.2, 0.95) * H - H / 2        # a spot on the page, in floor steps
        x, y = round((px / (c30 * u) + py / (s30 * u)) / 2), round((py / (s30 * u) - px / (c30 * u)) / 2)
        kind = rng.choice(["floor", "floor", "wall", "wall", "band"])
        a, b = rng.randint(8, 22), rng.randint(6, 16)
        if kind == "band":
            a, b = rng.choice([(rng.randint(24, 50), rng.randint(2, 4)), (rng.randint(2, 4), rng.randint(24, 50))])
        fields.append((kind, x, y, a, b, rng.randint(4, 12)))
    fields.insert(0, ("floor", -R, -R, 2 * R, 2 * R, 0))
    lw = u * 0.3

    def maze(cx, cy, vx, vy, a, b, region, col, w):
        """A wandering line maze on a grid spanned by two directions, shown only inside the region."""
        seen, edges = {(0, 0)}, []
        stack = [(0, 0)]
        while stack:
            p = stack[-1] if rng.random() < 0.8 else rng.choice(stack)
            nb = [(p[0] + d, p[1] + e) for d, e in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= p[0] + d < a and 0 <= p[1] + e < b and (p[0] + d, p[1] + e) not in seen]
            if not nb:
                stack.remove(p)
                continue
            q = rng.choice(nb)
            seen.add(q)
            edges.append((p, q))
            stack.append(q)
        T = lambda p: (cx + (p[0] + 0.5) * vx[0] + (p[1] + 0.5) * vy[0], cy + (p[0] + 0.5) * vx[1] + (p[1] + 0.5) * vy[1])
        Q = []
        hw = w / 2
        for p, q in edges:
            if rng.random() < 0.13:                                     # a few breaks, so there are ends and islands
                continue
            (x0, y0), (x1, y1) = T(p), T(q)
            if max(x0, x1) < -u or min(x0, x1) > W + u or max(y0, y1) < -u or min(y0, y1) > H + u:
                continue
            d = math.hypot(x1 - x0, y1 - y0)
            ux, uy = (x1 - x0) / d * hw, (y1 - y0) / d * hw
            Q.append([(x0 - ux * 0.6 - uy, y0 - uy * 0.6 + ux), (x1 + ux * 0.6 - uy, y1 + uy * 0.6 + ux), (x1 + ux * 0.6 + uy, y1 + uy * 0.6 - ux), (x0 - ux * 0.6 + uy, y0 - uy * 0.6 - ux)])
        if Q:
            _put(doc, "Fields", _clip(_union(_polys(Q)), region, AND), col)
    last = None
    for kind, x, y, a, b, h in fields:
        bg = cols[0] if h == 0 else _pick(rng, cols, last)
        last = bg
        fg = max(rng.sample([c for c in cols if c != bg], 3), key=lambda c: abs(luminance(c) - luminance(bg)))
        o = I(x, y)
        if kind == "wall":
            v1, v2, n1, n2 = ex if rng.random() < 0.5 else ey, (0, -u), a, h
        else:
            v1, v2, n1, n2 = ex, ey, a, b
        P = _polys([[o, (o[0] + v1[0] * n1, o[1] + v1[1] * n1), (o[0] + v1[0] * n1 + v2[0] * n2, o[1] + v1[1] * n1 + v2[1] * n2), (o[0] + v2[0] * n2, o[1] + v2[1] * n2)]])
        P = _clip([r if pc.Orientation(r) else r[::-1] for r in P], page, AND)
        if not P:
            continue
        _put(doc, "Fields", P, bg)
        if min(n1, n2) > 2:
            s = 2 if h else rng.choice([2, 2])
            maze(o[0], o[1], (v1[0] * s, v1[1] * s), (v2[0] * s, v2[1] * s), max(1, n1 // s), max(1, n2 // s), P, fg, lw * rng.choice([1, 1, 2.2]))
        if kind == "wall":                                                # the thickness of the wall
            t = ey if v1 is ex else ex
            top = (o[0] + v2[0] * n2, o[1] + v2[1] * n2)
            E = _polys([[top, (top[0] + v1[0] * n1, top[1] + v1[1] * n1), (top[0] + v1[0] * n1 - t[0], top[1] + v1[1] * n1 - t[1]), (top[0] - t[0], top[1] - t[1])]])
            _put(doc, "Fields", _clip([r if pc.Orientation(r) else r[::-1] for r in E], page, AND), _pick(rng, cols, bg, fg))
    seal(doc, W, H)
    title = "Isometric Labyrinth of Colorful Mazes on Floors and Walls, Retro Video Game Map Style, Intricate Path Puzzle Geometry Background"
    return doc, _out("iso_maze", "Isometric Maze Fields", title, ["Isometric Maze Pattern", "Colorful Labyrinth Paths", "Retro Game Puzzle Map"],
                     "Winding maze paths cover tilted floors, walls and long roads in clashing flat colours.",
                     ["maze", "labyrinth", "isometric", "puzzle", "paths", "retro game", "colorful", "intricate", "geometric"], cols[:5], cols[0])


# ---------------------------------------------------------------- rounded puzzle blocks
POLY = [("#EBE4D0", ["#FFB32A", "#BAD21C", "#2084FA", "#FF4F22", "#FE9CBE"]), ("#1C1A2E", ["#FF6B6B", "#FFD93D", "#4ECDC4", "#A78BFA", "#F4F1FF"]), ("#FFFFFF", ["#1E3A5F", "#E4572E", "#F3A712", "#2A9D8F", "#A8C5DA"]), ("#FFD9E4", ["#D7263D", "#1B998B", "#2E294E", "#F46036", "#FFFFFF"]), ("#D6EFE6", ["#0B6E4F", "#FA9F42", "#2B4162", "#F06C9B", "#FFF8E8"])]


def poly_blocks(rng, W, H, pal=None):
    bg, cols = rng.choice(POLY)
    doc = Doc(W, H, bg)
    for l in ("Blocks", "Details"):
        doc.layer(l)
    m = min(W, H)
    mg = m * 0.055
    s = m * 0.89 / rng.choice([7, 8, 9, 10])
    nx, ny = max(3, int((W - 2 * mg) / s)), max(3, int((H - 2 * mg) / s))
    s = min((W - 2 * mg) / nx, (H - 2 * mg) / ny)
    ox, oy = (W - nx * s) / 2, (H - ny * s) / 2
    own = {}
    parts = []
    order = [(i, j) for i in range(nx) for j in range(ny)]
    order.sort(key=lambda q: (q[0] // 2 + q[1] // 2, rng.random()))
    for c in order:
        if c in own:
            continue
        k = len(parts)
        g = [c]
        own[c] = k
        for _ in range(rng.choice([1, 2, 3, 4, 5, 6, 7])):
            f = [(i + a, j + b) for i, j in g for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + a < nx and 0 <= j + b < ny and (i + a, j + b) not in own]
            if not f:
                break
            q = rng.choice(f)
            own[q] = k
            g.append(q)
        parts.append(g)
    for k, g in enumerate(parts):                                          # single cells left over join a neighbour
        if len(g) == 1:
            i, j = g[0]
            nb = [own[(i + a, j + b)] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + a, j + b) in own and own[(i + a, j + b)] != k]
            if nb:
                t = min(nb, key=lambda q: len(parts[q]))
                parts[t].append(g[0])
                own[g[0]] = t
                parts[k] = []
    col = {}
    gap = s * 0.045
    look = rng.choice(["flat", "flat", "line", "eyes"])
    for k, g in enumerate(parts):
        if not g:
            continue
        near = {col[own[(i + a, j + b)]] for i, j in g for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if own.get((i + a, j + b)) in col}
        col[k] = _pick(rng, cols, *near)
        P = _union(_off(_union(_polys([_rect(ox + i * s, oy + j * s, ox + (i + 1) * s, oy + (j + 1) * s) for i, j in g])), 1))
        P = _off(P, -gap)
        r = s * 0.44
        Q = _off(_off(P, -r, pc.JT_ROUND), r, pc.JT_ROUND) if r < s / 2 - gap else P
        r2 = s * 0.44 + gap * 1.6
        Q = _off(_off(Q, r2, pc.JT_ROUND), -r2, pc.JT_ROUND)
        Q = _clip(Q, _off(P, s * 0.4, pc.JT_ROUND), AND)
        _put(doc, "Blocks", Q, col[k])
        c = mix(col[k], "#FFFFFF", 0.32) if luminance(col[k]) < 0.6 else mix(col[k], "#2A1A3A", 0.16)
        if look == "line":
            I = _off(Q, -s * 0.2, pc.JT_ROUND)
            if I:
                _put(doc, "Details", _clip(I, _off(I, -s * 0.04, pc.JT_ROUND) or [], SUB), c)
        elif look == "eyes" and len(g) > 2 and rng.random() < 0.6:
            i, j = min(g, key=lambda q: (q[1], q[0]))
            x, y = ox + (i + 0.5) * s, oy + (j + 0.5) * s
            lx, ly = rng.uniform(-0.04, 0.04) * s, rng.uniform(-0.02, 0.05) * s
            for d in (-1, 1):
                _put(doc, "Details", _polys([_ell(x + d * s * 0.15, y, s * 0.11, s * 0.13, n=40)]), "#FFFFFF")
                _put(doc, "Details", _polys([_ell(x + d * s * 0.15 + lx, y + ly, s * 0.055, s * 0.065, n=30)]), "#16121E")
    title = f"Rounded Puzzle Blocks{' with Friendly Eyes' if look == 'eyes' else ''} Fitting Together, Soft Tetris Style Shapes in Bold Flat Colors, Playful Modular Geometric Background"
    title = title.replace("Tetris Style", "Block Puzzle")
    return doc, _out("poly_blocks", "Rounded Puzzle Blocks", title, ["Soft Block Puzzle", "Rounded Modular Shapes", "Playful Interlocking Blocks"],
                     "Soft-cornered blocks of every shape sit snugly side by side with one thin gap between them.",
                     ["puzzle", "blocks", "rounded", "modular", "playful", "flat", "interlocking", "shapes", "teamwork"], cols, bg)


# ---------------------------------------------------------------- soft auras
AURA = [("#F21A10", [["#FFB81E", "#8AD01E", "#5AD08A", "#8AD0E8"], ["#D83AA8", "#8A5AA8", "#1E7A9A", "#0A8A5A"], ["#FF7A1E", "#C8A01E", "#2AB04A", "#1EB4A0"]], "#1E4AFF", "#FFB4CC"), ("#1E1A6A", [["#FFF0A0", "#FF9A5A", "#F03A8A", "#8A2AC8"], ["#C8FFF0", "#3AE0D0", "#1E8AF0", "#3A3AD8"], ["#FFD0F0", "#FF6AB8", "#B03AE0", "#5A2AC0"]], "#FF3A3A", "#FFE08A"),
        ("#FFD21E", [["#FFFFFF", "#8AE0F0", "#3A8AF0", "#4A3AC8"], ["#FFE0D0", "#FF8A6A", "#F03A5A", "#C01E6A"], ["#F0FFB0", "#7AD84A", "#1EA86A", "#0A6A6A"]], "#16121E", "#FFFFFF"), ("#0E5A4A", [["#FFF4C0", "#FFC83A", "#FF7A2A", "#E03A3A"], ["#FFE0F4", "#FF9AD0", "#D85AC0", "#7A3AB0"], ["#E8FFD0", "#9AE86A", "#3AC08A", "#1E8AA0"]], "#1A1030", "#C8F0D8")]


def _round(polys, d):
    """Grow shapes with truly round corners, using no more points than the eye needs."""
    o = pc.PyclipperOffset(2.0, max(20.0, d * SC * 0.0008))
    o.AddPaths(polys, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
    return o.Execute(d * SC)


def aura_smile(rng, W, H, pal=None):
    bg, sets, ink, blush = rng.choice(AURA)
    doc = Doc(W, H, bg)
    for l in ("Glow", "Lines"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    _grad(doc, "Glow", page, (0, 0), (0, H), [mix(bg, "#1A0A2A", 0.2 * q / 23) for q in range(24)])
    sets = sets[:]
    rng.shuffle(sets)

    def curve(x, y, w, sag, tilt, fat, taper=True):
        """A bent brush mark: thick in the middle or at one end."""
        up, dn = [], []
        for q in range(41):
            t = q / 40
            a = (t - 0.5) * 2
            px, py = a * w / 2, sag * (1 - a * a)
            f = fat * (math.sin(math.pi * t) ** 0.7 if taper else max(0.02, 1 - t) ** 0.8)
            sl = -2 * a * sag * 2 / w
            d = math.hypot(1, sl)
            up.append((x + px - sl / d * f, y + py + f / d))
            dn.append((x + px + sl / d * f, y + py - f / d))
        return _rot(up + dn[::-1], tilt, x, y)

    def glow(shape, reach, cols, cut):
        """Bands of colour spreading out from a line, smooth like airbrush."""
        P = _union([r if pc.Orientation(r) else r[::-1] for r in _polys([shape])])
        n = 44
        g = _ramp(cols, n)
        for z in range(n - 1, -1, -1):
            Q = _round(P, reach * ((z + 1) / n))
            Q = _clip(Q, page, AND)
            if cut:
                Q = _clip(Q, cut, SUB)
            _put(doc, "Glow", Q, g[z])
        out = _round(P, reach)
        _put(doc, "Lines", _clip(P, page, AND), ink)
        return out
    mode = rng.choice(["face", "face", "field", "field"])
    if mode == "face":
        cx, cy = W / 2, H / 2
        s = min(W / 1.05, H / 1.15)
        E = []
        tl = rng.uniform(-0.12, 0.12)
        M = glow(curve(cx, cy + s * 0.1, s * 0.66, s * 0.27, tl, s * 0.032, rng.random() < 0.6), s * 0.205, sets[2], None)
        E = M
        for d, k in ((-1, 0), (1, 1)):
            shp = curve(cx + d * s * rng.uniform(0.23, 0.26), cy - s * rng.uniform(0.26, 0.31), s * 0.17, -s * 0.045, d * rng.uniform(-0.1, 0.35), s * 0.018)
            E = _clip(E, glow(shp, s * 0.165, sets[k], E), pc.CT_UNION)
        P = _polys([_ell(cx + s * 0.02, cy - s * 0.045, s * 0.04, s * 0.02, n=50)])
        for z in range(18, 0, -1):
            _put(doc, "Glow", _clip(_round(P, s * 0.05 * z / 18), E, SUB), mix(blush, bg, (z / 18) ** 0.8))
        if W > H * 1.25 or H > W * 1.25:                                     # more marks where the page is longer than the face
            for _ in range(40):
                x, y = rng.uniform(0, W), rng.uniform(0, H)
                r = s * rng.uniform(0.08, 0.13)
                T = _polys([_ell(x, y, r * 2, r * 1.7, n=40)])
                if not _clip(T, E, AND):
                    E = _clip(E, glow(curve(x, y, r * 1.3, r * rng.choice([-0.4, 0.4]), rng.uniform(0, 3.1), r * 0.15), r, sets[rng.randrange(3)], E), pc.CT_UNION)
    else:
        E = []
        tries = 0
        for r in [m * 0.2] * 3 + [m * 0.15] * 5 + [m * 0.1] * 10 + [m * 0.065] * 16:
            for _ in range(30):
                tries += 1
                x, y = rng.uniform(0, W), rng.uniform(0, H)
                a = rng.uniform(0, 3.14)
                shp = curve(x, y, r * 1.7, r * rng.choice([-0.6, 0.6, 0.35]), a, r * 0.13, rng.random() < 0.7)
                T = _off(_union([q if pc.Orientation(q) else q[::-1] for q in _polys([shp])]), r * 1.02, pc.JT_ROUND)
                if E and _clip(T, E, AND):
                    continue
                E = _clip(E, glow(shp, r, sets[rng.randrange(3)], E), pc.CT_UNION) if E else glow(shp, r, sets[rng.randrange(3)], None)
                break
    what = "Smiling Face" if mode == "face" else "Curved Marks"
    title = f"{what} with Glowing Airbrush Color Rings, Soft Gradient Aura Shapes, Joyful Contemporary Painting Style, Vibrant Abstract Background"
    return doc, _out("aura_smile", "Glowing Aura Marks", title, ["Airbrush Smile Art", "Glowing Gradient Aura", "Soft Color Halo Shapes"],
                     "Simple curved marks sit inside thick soft halos of colour, sometimes adding up to a smile.",
                     ["aura", "airbrush", "gradient", "smile", "glow", "contemporary", "joyful", "soft", "painting"], [bg, ink] + sets[0][:3], bg)


# ---------------------------------------------------------------- words full of frames
RAYW = [["LETS ALL", "GO OUT", "AND PLAY"], ["YOU ARE", "MADE OF", "STARS"], ["TURN THE", "MUSIC", "UP LOUD"], ["LOVE IS", "ALL YOU", "NEED"], ["DANCE", "LIKE IT", "IS FREE"], ["SAY YES", "TO MORE", "COLOR"], ["GOOD", "THINGS", "TAKE", "TIME"], ["BE YOUR", "OWN", "RAINBOW"], ["KEEP", "SHINING", "ON"]]
RAYC = [["#8A1020", "#F01E1E", "#FF7A0A", "#FFF01E", "#5AD85A", "#0A8A5A", "#2A1EC8", "#8A5AD0", "#F07AC8"], ["#1A1464", "#5A2AD0", "#C83AD0", "#FF5A8A", "#FF9A5A", "#FFE07A", "#8AE8C8", "#2AA8D8"], ["#3A0A2A", "#A81E4A", "#F0503A", "#FFA83A", "#FFE8A0", "#6AC8A8", "#1E7A8A", "#123A5A"]]


def ray_words(rng, W, H, pal=None):
    lines = rng.choice(RAYW)
    cols = rng.choice(RAYC)
    doc = Doc(W, H, cols[1])
    for l in ("Rays", "Words"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    cx, cy = W / 2, H / 2
    R = math.hypot(W, H)
    n = rng.choice([26, 32, 40])
    ang = [q + rng.uniform(-0.3, 0.3) for q in range(n)]
    order = []
    while len(order) < n:                                                  # neighbours never share a colour
        c = rng.choice(cols)
        if not order or c != order[-1]:
            order.append(c)
    for q in range(n):
        a0, a1 = ang[q] / n * 2 * math.pi, (ang[(q + 1) % n] + (n if q == n - 1 else 0)) / n * 2 * math.pi
        _put(doc, "Rays", _clip(_polys([[(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))]]), page, AND), order[q])
    mg = m * 0.04
    gap = m * 0.045
    h = (H - 2 * mg - gap * (len(lines) - 1)) / len(lines)
    T = []
    for z, t in enumerate(lines):
        key = "montserrat_bold" if (W - 2 * mg) / _measure(t, "montserrat_bold", 45) * 1000 > h * 0.55 else "bebas"
        T += _ink(_word(t, key, mg, mg + z * (h + gap), W - mg, mg + z * (h + gap) + h, 45)[0])
    k = rng.choice([8, 9, 10, 12])                                            # frames inside frames, the same for all the words
    line = "#FFF6E0"
    wl = m * 0.0022
    seq = cols + cols[1:-1][::-1]
    _put(doc, "Words", _off(T, m * 0.006), mix(cols[0], "#000000", 0.55))
    for z in range(k):
        f = z / k * 0.5
        O = _polys([_rect(mg + (W - 2 * mg) * f, mg + (H - 2 * mg) * f, W - mg - (W - 2 * mg) * f, H - mg - (H - 2 * mg) * f)])
        F = _clip(T, O, AND)
        if z:
            _put(doc, "Words", F, line)
            e = _polys([_rect(mg + (W - 2 * mg) * f + wl, mg + (H - 2 * mg) * f + wl, W - mg - (W - 2 * mg) * f - wl, H - mg - (H - 2 * mg) * f - wl)])
            F = _clip(T, e, AND)
        _put(doc, "Words", F, seq[z % len(seq)])
    seal(doc, W, H)
    tx = " ".join(lines).title()
    title = f"{tx} Rainbow Lettering over Exploding Color Rays, Nested Frame Typography, Joyful Pop Art Statement Poster Background"
    return doc, _out("ray_words", "Rainbow Ray Lettering", title, [f"{tx} Lettering", "Color Ray Typography", "Pop Art Statement Poster"],
                     "Big words striped by rainbow frames, one inside the other, on top of rays bursting from the middle.",
                     ["typography", "rainbow", "rays", "pop art", "lettering", "statement", "joyful", "burst", "poster"], cols[:5], cols[1])


# ---------------------------------------------------------------- zigzag blocks
ZIG = [("#0A0A18", [("#FF2A0A", "#FF6A48", "#F08A84"), ("#5A0A18", "#C85ABA", "#D8A0DC"), ("#FFA00A", "#FFC80A", "#F0D878"), ("#0A0A2A", "#0A82E8", "#6AC0F8"), ("#062A20", "#0AB49A", "#6AF0D8"), ("#8A1A2A", "#D0305A", "#C85A8A")]),
       ("#F4EEE2", [("#1E3A5F", "#3A6A9A", "#A8C8E0"), ("#B8391E", "#E4673E", "#F6B08A"), ("#C88A0A", "#F0B82A", "#F8E0A0"), ("#1E6A5A", "#3AA08A", "#A0DCC8"), ("#5A2A5A", "#9A5A9A", "#DCB4DC")]),
       ("#160A2E", [("#FF2E7A", "#FF6AA0", "#FFB4D0"), ("#1EB4C8", "#5AE0E8", "#C0F8F8"), ("#E88A0A", "#FFC03A", "#FFE8A0"), ("#5A2AD0", "#8A5AF0", "#C8B0FF"), ("#0A8A5A", "#3AD090", "#B0F4D0")])]


def zig_blocks(rng, W, H, pal=None):
    bg, tones = rng.choice(ZIG)
    doc = Doc(W, H, bg)
    doc.layer("Blocks")
    page = _page(W, H)
    m = min(W, H)
    u = m / rng.choice([11, 13, 15])
    items = []

    def ribbon(P, V, tn, step=False):
        """A flat zigzag pushed along V: the front in the deep tone, tops and sides in the two lighter ones."""
        front, top, side = tn
        out = []
        n = len(P)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            nx, ny = (b[1] - a[1]), -(b[0] - a[0])
            if nx * V[0] + ny * V[1] > 1e-6:
                c = top if abs(nx) < abs(ny) * 1.3 else side
                out.append(([a, b, (b[0] + V[0], b[1] + V[1]), (a[0] + V[0], a[1] + V[1])], c))
        out.append((P, front))
        return out
    cells = [(i, j) for i in range(-2, math.ceil(W / (u * 4.2)) + 2) for j in range(-2, math.ceil(H / (u * 3.2)) + 2)]
    rng.shuffle(cells)
    under = len(cells)
    cells = cells + [(i + 0.5, j + 0.5) for i, j in cells]
    last = None
    base = rng.uniform(0.35, 0.6)                                              # most bars run the same way
    for ci, (i, j) in enumerate(cells):
        x, y = i * u * 4.2 + rng.uniform(-0.6, 0.6) * u, j * u * 3.2 + rng.uniform(-0.6, 0.6) * u
        tn = _pick(rng, tones, last)
        last = tn
        kind = rng.choice(["block", "beam", "saw", "chev"] if ci < under else ["zig", "zig", "zig", "beam", "saw", "chev"])
        a = base + rng.choice([0, 0, 0, math.pi / 2, -0.9])
        t = u * (rng.uniform(1.4, 2.4) if ci < under else rng.uniform(0.75, 1.15))
        V = (u * rng.uniform(0.7, 1.2), -u * rng.uniform(0.7, 1.1))
        if kind == "zig":                                                   # a stair seen from the side
            n = rng.choice([4, 6, 8, 10])
            up = [(0, 0)]
            for z in range(n):
                p = up[-1]
                up.append((p[0] + u * 1.15, p[1] + u * 0.12) if z % 2 == 0 else (p[0] + u * 0.32, p[1] + u * 0.95))
            P = up + [(q[0] - t * 0.55, q[1] + t) for q in up[::-1]]
            P = _rot([(x + q[0] - up[-1][0] / 2, y + q[1] - up[-1][1] / 2) for q in P], a - 0.6, x, y)
        elif kind == "beam":
            L = u * rng.uniform(3, 7)
            P = _rot(_rect(x - L / 2, y - t / 2, x + L / 2, y + t / 2), a, x, y)
        elif kind == "saw":
            n = rng.choice([3, 4, 5])
            P = [(x - n * u * 0.55 + z * u * 0.55, y - (u * 0.95 if z % 2 else 0)) for z in range(2 * n + 1)] + [(x + n * u * 0.55, y + u * 0.7), (x - n * u * 0.55, y + u * 0.7)]
            P = _rot(P, rng.choice([0, 0, math.pi / 4, -math.pi / 4]), x, y)
        elif kind == "chev":
            w = u * rng.uniform(1.3, 2)
            P = [(x - w, y - w * 0.7), (x, y + w * 0.3), (x + w, y - w * 0.7), (x + w, y - w * 0.7 + t), (x, y + w * 0.3 + t), (x - w, y - w * 0.7 + t)]
        else:
            w, h = u * rng.uniform(1.8, 3), u * rng.uniform(2.2, 4)
            P = [(x, y), (x + w, y + w * 0.8), (x + w, y + w * 0.8 + h), (x, y + h)]
        if pc.Area([(int(p), int(q)) for p, q in P]) < 0:
            P = P[::-1]
        items.append(((ci >= under) + (kind == "zig"), ribbon(P, V, tn)))
    items.sort(key=lambda q: q[0])                                          # the long stairs lie on top
    for _, faces in items:
        for P, c in faces:
            r = _polys([P])
            r = [q if pc.Orientation(q) else q[::-1] for q in r]
            _put(doc, "Blocks", _clip(_union(r), page, AND), c)
    seal(doc, W, H)
    title = "Zigzag Bars and Stairs Piled Up in Flat 3D, Bold Hard Edge Geometry with Bright Tones and Deep Shadows, Dynamic Abstract Background"
    return doc, _out("zig_blocks", "Zigzag Block Tumble", title, ["3D Zigzag Shapes", "Hard Edge Block Geometry", "Bold Stair Pattern"],
                     "Zigzag stairs, beams and saw teeth in three flat tones each, tumbling over one another.",
                     ["zigzag", "3d", "blocks", "hard edge", "stairs", "bold", "dynamic", "flat", "colorful"], [t[1] for t in tones[:5]], bg)


STYLES = {"shadow_forms": "Letters in the dark", "string_flow": "Flowing thread sculpture", "pixel_shadows": "Pixels with long shadows", "quad_lines": "Nested line tiles", "disc_sweep": "Rolling gradient ribbon", "iso_maze": "Isometric maze fields",
          "poly_blocks": "Rounded puzzle blocks", "aura_smile": "Glowing aura marks", "ray_words": "Rainbow ray lettering", "zig_blocks": "Zigzag block tumble"}
GENERATORS = {k: globals()[k] for k in STYLES}
