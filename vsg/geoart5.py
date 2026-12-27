"""Poster geometry (own designs, general techniques):
  retro_tracks   - bundles of parallel lines turning and crossing, colours mixing where they overlap
  arrow_ribbons  - fat diagonal ribbons with notched ends and soft shadows
  glitch_pixels  - smeared rows of glowing pixels
  fade_shards    - see-through diamonds fading out sideways and mixing where they overlap
  edge_layers    - one bent edge repeated in layers, each with a gradient sliding along
  outline_tiles  - rows of square tiles in flat colours with fat outlines
  leaded_glass   - big flat pieces between thick black lines
  chevron_quilt  - a symmetric quilt of chevrons, frames and triangles
  number_floor   - a floor of block digits running to the horizon
  letter_slices  - one big letter per row, sliced into patterned panels
  line_panel     - a two-colour line drawing panel with blobs, stairs and patterns
  pop_tiles      - hand-cut looking tiles: eyes, blobs, squiggles and waves
  bold_play      - big loose shapes, bars and dots, mixing where they cross
  block_relief   - flat painted blocks standing together like a small building
"""
import math
import random as _random

import pyclipper as pc

from . import wordbank as _wb
from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot, _stripes
from .geoart3 import _area, _rect
from .geoart4 import _blob, _pick
from .overprint import SC, _union
from .retro3d import seal
from .spectrum import _ramp


def _mul(a, b):
    """Two inks printed over each other."""
    return "#" + "".join("%02X" % (int(a[i:i + 2], 16) * int(b[i:i + 2], 16) // 255) for i in (1, 3, 5))


def _off(polys, d, join=pc.JT_MITER):
    o = pc.PyclipperOffset()
    o.AddPaths(polys, join, pc.ET_CLOSEDPOLYGON)
    return o.Execute(d * SC)


def _dots(polys, step, r, stagger=True, n=14):
    xs, ys = [x / SC for p in polys for x, _ in p], [y / SC for p in polys for _, y in p]
    out, j = [], 0
    y = min(ys) + step * 0.5
    while y < max(ys) + step:
        x = min(xs) + (step / 2 if stagger and j % 2 else 0)
        while x < max(xs) + step:
            out.append(_ell(x, y, r, r, n=n)[:-1])
            x += step
        y += step * (0.5 if stagger else 1)
        j += 1
    return _clip(_polys(out), polys, AND)


# ---------------------------------------------------------------- line tracks
TRACK = [("#F2F0EB", ["#00A0B6", "#E5AA00", "#D86518"]), ("#FFF4E0", ["#E4572E", "#2E86AB", "#F3B61F"]), ("#F5EFE6", ["#D1495B", "#30638E", "#EDAE49", "#6BAA75"]),
         ("#EFF6F2", ["#3A7D44", "#F29559", "#F0A6CA", "#4A7FC1"]), ("#FFF1F1", ["#FF6B9A", "#3BC9DB", "#FFD43B", "#7950F2"])]


def retro_tracks(rng, W, H, pal=None):
    base, inks = rng.choice(TRACK)
    inks = inks[:]
    rng.shuffle(inks)
    doc = Doc(W, H, base)
    doc.layer("Lines")
    page = _page(W, H)
    m = min(W, H)
    g = m / rng.choice([26, 30, 34, 40])                            # line = gap = g, so bundles interlock when they meet
    n = rng.choice([3, 3, 4])
    wd = (2 * n - 1) * g
    far = W + H
    snap = lambda v: round(v / g) * g
    bundles = []
    kinds = ["turn", "straight", "ring", "turn", "ring", "corner"]
    rng.shuffle(kinds)
    k = rng.choice([3, 3, 4])
    for i in range(k):
        kind = kinds[i % len(kinds)]
        r = snap(m * rng.uniform(0.2, 0.34))                          # inner radius
        cx, cy = snap(W * ((i + 0.5) / k * 0.9 + 0.05 + rng.uniform(-0.08, 0.08))), snap(H * rng.choice([0.2, 0.35, 0.65, 0.8]))
        rings = []
        t = rng.choice([0, 1, 2, 3])
        for q in range(n):
            a, b = r + 2 * q * g, r + (2 * q + 1) * g
            if kind == "straight":
                p = [_rect(cx + 2 * q * g, -far, cx + (2 * q + 1) * g, far)]
                p = [_rot(p[0], (t % 2) * math.pi / 2, cx, cy)]
                P = _polys(p)
            elif kind == "ring":
                P = _clip(_polys([_ell(cx, cy, b, b, n=170)]), _polys([_ell(cx, cy, a, a, n=170)]), SUB)
            elif kind == "corner":                                   # comes in straight, turns once
                arc = _ell(cx, cy, b, b, 0, math.pi / 2, 60) + _ell(cx, cy, a, a, 0, math.pi / 2, 60)[::-1]
                P = _union(_polys([_rot(x, t * math.pi / 2, cx, cy) for x in (arc, _rect(cx + a, cy - far, cx + b, cy + 1), _rect(cx - far, cy + a, cx + 1, cy + b))]))
            else:                                                    # a U-turn
                arc = _ell(cx, cy, b, b, -math.pi / 2, math.pi / 2, 90) + _ell(cx, cy, a, a, -math.pi / 2, math.pi / 2, 90)[::-1]
                P = _union(_polys([_rot(x, t * math.pi / 2, cx, cy) for x in (arc, _rect(cx - far, cy + a, cx + 1, cy + b), _rect(cx - far, cy - b, cx + 1, cy - a))]))
            rings += P
        bundles.append((_clip(rings, page, AND), inks[i % len(inks)]))
    done = []                                                         # regions already printed: (polys, colour)
    for P, c in bundles:
        nxt = []
        rest = P
        for Q, d in done:
            both = _clip(Q, P, AND)
            if both:
                nxt.append((both, _mul(c, d) if c != d else mix(c, "#000000", 0.25)))
                nxt.append((_clip(Q, P, SUB), d))
                rest = _clip(rest, Q, SUB)
            else:
                nxt.append((Q, d))
        nxt.append((rest, c))
        done = [q for q in nxt if q[0]]
    for Q, d in done:
        _put(doc, "Lines", Q, d)
    seal(doc, W, H)
    title = "Retro Line Bundles Turning and Overlapping, Seventies Track Stripes with Overprint Colors, Minimal Geometric Abstract Background"
    return doc, _out("retro_tracks", "Overprinted Retro Tracks", title, ["Retro Track Lines", "Seventies Line Curves", "Overprint Stripe Circles"],
                     "Bundles of parallel lines run, turn and circle, and mix like inks where they cross.",
                     ["retro", "70s", "lines", "stripes", "circles", "overprint", "minimal", "mid century", "curves"], inks, base)


# ---------------------------------------------------------------- arrow ribbons
RIB = [("#06022C", [("#FFDD00", "#F8A008"), ("#0A82DC", "#06E0F0"), ("#FF8A24", "#FC2276"), ("#2A3AFF", "#CC0AFF")]), ("#141418", [("#FF4E50", "#F9D423"), ("#11998E", "#38EF7D"), ("#FC466B", "#3F5EFB"), ("#F7F7F7", "#C8D0E0")]),
       ("#FFF6E8", [("#FF6B6B", "#FFA94D"), ("#4DABF7", "#22D3C5"), ("#845EF7", "#F06595"), ("#FFD43B", "#FF922B")]), ("#0B2B33", [("#F9C74F", "#F8961E"), ("#43AA8B", "#B8F2C8"), ("#F94144", "#F9844A"), ("#4D7FC4", "#8AD0F0")])]


def arrow_ribbons(rng, W, H, pal=None):
    base, cols = rng.choice(RIB)
    doc = Doc(W, H, base)
    doc.layer("Ribbons")
    page = _page(W, H)
    m = min(W, H)
    ang = rng.choice([-1, 1]) * math.pi / 4
    cx, cy = W / 2, H / 2
    R = math.hypot(W, H) / 2 * 1.1
    items = []
    v = -R
    last = -1
    while v < R:                                                     # lanes side by side, some a little over their neighbour
        w = m * rng.uniform(0.13, 0.25)
        u = -R - rng.uniform(0, 1) * m
        while u < R:
            L = m * rng.uniform(0.55, 1.35)
            c = rng.choice([i for i in range(4) if i != last])
            last = c
            # both ends are cut by a horizontal and a vertical line
            n0, n1 = w / 2, w / 2
            q = [(u, v), (u + L, v), (u + L - n1, v + w / 2), (u + L, v + w), (u, v + w), (u - n0 if rng.random() < 0.5 else u + n0, v + w / 2)]
            items.append((_rot([(cx + a, cy + b) for a, b in q], ang, cx, cy), c, (u, L, v)))
            u += L + m * rng.uniform(0.06, 0.22)
        v += w * rng.choice([0.8, 0.88, 1.06, 1.16])
    rng.shuffle(items)
    placed = []
    dark = luminance(base) < 0.3
    for pts, c, (u, L, v) in items:
        P = _clip(_polys([pts]), page, AND)
        if not P:
            continue
        a, b = _rot([(cx + u, cy + v), (cx + u + L, cy + v)], ang, cx, cy)
        for z, sd in enumerate((0.036, 0.029, 0.022, 0.015, 0.008)):   # the shadow it throws on what lies below
            S = _off(P, m * sd * 0.6, pc.JT_ROUND)
            S = [[(int(x + m * 0.008 * SC), int(y + m * 0.012 * SC)) for x, y in p] for p in S]
            f = 0.1 * (z + 1)
            for Q, cc, qa, qb in placed:
                k = _clip(S, Q, AND)
                if k:
                    _grad(doc, "Ribbons", k, qa, qb, [mix(x, "#0A0420", f) for x in _ramp(list(cols[cc]), 9)])
        placed = [(q, cc, qa, qb) for q, cc, qa, qb in ((_clip(Q, P, SUB), cc, qa, qb) for Q, cc, qa, qb in placed) if q]
        _grad(doc, "Ribbons", P, a, b, _ramp(list(cols[c]), 26))
        placed.append((P, c, a, b))
    seal(doc, W, H)
    title = f"Diagonal Gradient Ribbons with Notched Ends and Soft Shadows, Dynamic Arrow Shapes {'on Dark' if dark else 'on Light'}, Bold Sporty Abstract Background"
    return doc, _out("arrow_ribbons", "Diagonal Arrow Ribbons", title, ["Gradient Arrow Ribbons", "Dynamic Diagonal Shapes", "Sporty Ribbon Background"],
                     "Fat gradient ribbons race across the page and throw soft shadows on each other.",
                     ["diagonal", "ribbons", "arrows", "dynamic", "gradient", "sport", "motion", "bold", "vibrant"], [c[0] for c in cols], base)


# ---------------------------------------------------------------- glitch pixels
SMEAR = [("Neon", ["#2A0A3A", "#5A0A6A", "#FF14E0", "#FF5AF0", "#8A2AFF", "#2A4AFF", "#0AA0FF", "#0AF0FF", "#0AF0B0", "#0AE84A", "#0A5A3A", "#F8F08A", "#FF6AA0", "#C81E6A"]),
         ("Sunset", ["#1A0A2A", "#5A0A3A", "#C81E4A", "#FF5A3A", "#FF9A3A", "#FFE07A", "#FFF6D8", "#FFB0A0", "#E05AA0", "#7A3AC0", "#2A2A8A"]),
         ("Ice", ["#050A20", "#0A2A6A", "#1A5AE0", "#3AA0FF", "#8AE0FF", "#F0FCFF", "#A8B8FF", "#6A5AE8", "#3A1A8A"]), ("Acid", ["#0A0A0A", "#1E4A0A", "#7AD80A", "#E8FF2A", "#FFFFFF", "#FF7AE8", "#D80AA0", "#4A0A8A", "#0A2AFF", "#0AD8D8"])]


def glitch_pixels(rng, W, H, pal=None):
    name, cols = rng.choice(SMEAR)
    doc = Doc(W, H, cols[0])
    doc.layer("Pixels")
    nx = rng.choice([72, 96, 110])
    s = W / nx
    ny = int(H / s) + 1
    ramp = _ramp(cols, 240)
    breaks = sorted(rng.sample(range(8, nx - 8), rng.choice([1, 2, 3])))      # hard vertical tears
    drift = [rng.random() * 240 for _ in range(len(breaks) + 1)]
    f1, f2, p1, p2 = rng.uniform(0.7, 1.5), rng.uniform(2.5, 5), rng.uniform(0, 6), rng.uniform(0, 6)

    def tone(i, r):
        z = sum(i >= b for b in breaks)
        x = i / nx
        return drift[z] + 120 * x * f1 + 46 * math.sin(x * f2 * 3 + p1 + r * 0.9) + 26 * math.sin(x * 23 + p2 + r * 2.3)
    y = 0
    r = 0.0
    while y < ny:
        thin = rng.random() < 0.32 and y > 0
        h = 1 if thin else rng.choice([3, 4, 5, 7, 10, 12, 12])
        r += rng.uniform(0.15, 0.8)
        shift = rng.randint(-9, 9) if thin else 0
        i = 0
        while i < nx:
            w = rng.choice([1, 1, 2, 2, 3, 4])
            for b in breaks:
                if i < b < i + w:
                    w = b - i
            w = min(w, nx - i)
            t = tone(min(nx - 1, max(0, i + shift)), r) + rng.uniform(-9, 9)
            sl = rng.uniform(-22, 22) if h > 3 and rng.random() < 0.6 else 0       # some smears change colour on the way down
            steps = max(1, min(h, 8)) if sl else 1
            for q in range(steps):
                y0, y1 = y + h * q // steps, y + h * (q + 1) // steps
                doc.add("Pixels", Shape(polygon(_rect(i * s, y0 * s, (i + w) * s, min(H, y1 * s))), fill=ramp[int(t + sl * q / steps) % 240 if int((t + sl * q / steps) / 240) % 2 == 0 else 239 - int(t + sl * q / steps) % 240]))
            i += w
        y += h
    seal(doc, W, H)
    title = f"Smeared Glitch Pixels in {name} Colors, Corrupted Digital Video Blocks, Vibrant Datamosh Abstract Background"
    return doc, _out("glitch_pixels", "Smeared Glitch Pixels", title, ["Datamosh Pixel Glitch", "Corrupted Video Blocks", "Neon Pixel Smear"],
                     "Rows of glowing pixels stretched and torn like a broken video signal.",
                     ["glitch", "pixels", "datamosh", "digital", "corrupted", "neon", "technology", "vibrant", "error"], cols[2::2], cols[0])


# ---------------------------------------------------------------- fading diamonds
SHARD = [("Teal, Pink and Orange", ["#0AA89A", "#F0287A", "#F05A28", "#2A78B8", "#0A6A78"]), ("Blue and Violet", ["#1E4AE8", "#8A2AE0", "#1EB8E8", "#E03A9A", "#2A2A8A"]),
         ("Autumn", ["#E07A1E", "#C82A3A", "#5A8A3A", "#F0B41E", "#7A2A4A"]), ("Candy", ["#FF5AA0", "#5AC8FA", "#FFC23A", "#8A6AFF", "#3AD8A0"])]


def fade_shards(rng, W, H, pal=None):
    name, inks = rng.choice(SHARD)
    base = "#FFFFFF"
    doc = Doc(W, H, base)
    doc.layer("Diamonds")
    m = min(W, H)
    tl = math.tan(math.radians(rng.choice([30, 30, 26.6, 38])))
    shards = []
    ncol = 180
    cw = W / ncol
    spots = [(W * rng.uniform(0.05, 0.3), H * rng.uniform(0.3, 0.8)), (W * rng.uniform(0.7, 0.95), H * rng.uniform(0.2, 0.7))]
    for i in range(rng.choice([30, 36, 42])):                          # a few giants, then small ones crowding round two spots
        if i < 7:
            a, b = m * rng.uniform(0.35, 0.85), m * rng.uniform(0.35, 0.85)
            x, y = W * rng.uniform(-0.1, 0.8), H * rng.uniform(0, 1)
        else:
            big = rng.random() < 0.35
            a, b = m * rng.uniform(0.05, 0.3 if big else 0.1), m * rng.uniform(0.05, 0.3 if big else 0.1)
            sx, sy = rng.choice(spots)
            x, y = rng.gauss(sx, W * 0.13), rng.gauss(sy, H * 0.2)
        # everything sits on one lattice, so tips and crossings always fall exactly between two columns
        a, b = max(2, round(a / cw)) * cw, max(2, round(b / cw)) * cw
        i0, j0 = round(x / cw), round(y / cw / tl)
        x, y = i0 * cw, (j0 + (i0 + j0) % 2) * cw * tl
        shards.append((x, y, a, b, rng.choice(inks), rng.random() < 0.5, rng.uniform(0.75, 1), rng.uniform(0.7, 1.3)))
    # a diamond with its left tip at (x, y): a = run of the upper left side, b = run of the lower left side
    for c in range(ncol):
        xa, xb = W * c / ncol, W * (c + 1) / ncol
        xm = (xa + xb) / 2
        act = []
        for x, y, a, b, ink, rev, dens, pw in shards:
            L = a + b
            t = (xm - x) / L
            if not 0 < t < 1:
                continue
            up = lambda X, x=x, y=y, a=a, L=L: y - tl * (X - x) if X - x < a else y - tl * a + tl * (X - x - a)
            dn = lambda X, x=x, y=y, b=b, L=L: y + tl * (X - x) if X - x < b else y + tl * b - tl * (X - x - b)
            al = dens * ((1 - t) if not rev else t) ** pw
            act.append((up, dn, ink, al, max(x, xa), min(x + L, xb)))
        cuts = sorted([(f(xm), f) for s in act for f in s[:2]], key=lambda q: q[0])
        for z0, ((y0, f0), (y1, f1)) in enumerate(zip(cuts, cuts[1:])):
            if y1 - y0 < m * 0.00002 or y1 < 0 or y0 > H:
                continue
            ym = (y0 + y1) / 2
            col = [1.0, 1.0, 1.0]
            hit = False
            for up, dn, ink, al, _, _ in act:
                if up(xm) <= ym <= dn(xm):
                    hit = True
                    for z in range(3):
                        col[z] *= 1 - al * (1 - int(ink[1 + 2 * z:3 + 2 * z], 16) / 255)
            if hit:
                hx = "#%02X%02X%02X" % tuple(int(v * 255) for v in col)
                if min(col) < 0.985:
                    q = [(xa, f0(xa)), (xb, f0(xb)), (xb, f1(xb)), (xa, f1(xa))]
                    if q[3][1] < q[0][1]:
                        q[0] = q[3] = (xa, (q[0][1] + q[3][1]) / 2)
                    if q[2][1] < q[1][1]:
                        q[1] = q[2] = (xb, (q[1][1] + q[2][1]) / 2)
                    doc.add("Diamonds", Shape(polygon([(px, min(H, max(0, py))) for px, py in q]), fill=hx))
    seal(doc, W, H)
    title = f"Transparent Diamonds Fading Sideways in {name}, Overlapping Geometric Gradients on White, Modern Business Abstract Background"
    return doc, _out("fade_shards", "Fading Transparent Diamonds", title, ["Transparent Geometric Shapes", "Fading Diamond Overlay", "Modern Gradient Shards"],
                     "See-through diamonds fade out sideways and mix their colours where they overlap.",
                     ["transparent", "diamonds", "overlapping", "gradient", "modern", "business", "clean", "geometry", "white"], inks[:5], base)


# ---------------------------------------------------------------- layered edge
EDGE = [("Aurora", ["#5A2AC8", "#9A1ED0", "#FF7A5A", "#F8D0D8", "#F0E0F0", "#2A7AA0", "#0A3A7A", "#04081A", "#04101E", "#0A4A6A", "#1E7A90", "#E8B8DC"]),
        ("Sunrise", ["#1A0A3A", "#5A1A7A", "#C82A7A", "#FF6A4A", "#FFB85A", "#FFF0C0", "#FFFFFF", "#A8D8F0", "#3A7AD0", "#1A2A6A"]),
        ("Forest", ["#04140E", "#0A3A2A", "#1E7A5A", "#8AD8A0", "#F4F8D8", "#F8C87A", "#E0703A", "#6A1E2A", "#1A0A14"]),
        ("Candy", ["#FFF0F8", "#FFA8D0", "#FF5A9A", "#A83AE0", "#4A2AD8", "#1E1A6A", "#2A8AF0", "#8AF0F0", "#FFFFFF"])]


def edge_layers(rng, W, H, pal=None):
    name, cols = rng.choice(EDGE)
    doc = Doc(W, H, cols[0])
    doc.layer("Layers")
    page = _page(W, H)
    m = min(W, H)
    D = math.hypot(W, H)
    ramp = _ramp(cols + cols[::-1][1:-1], 1320)
    bend = rng.choice(["fold", "fold", "wave", "arc"])
    n = rng.choice([22, 26, 32])
    tilt = rng.uniform(-0.75, 0.75)
    s1, s2 = rng.uniform(0.7, 1.6), rng.uniform(0.35, 0.9)
    soft = m * rng.uniform(0.06, 0.16)
    drift = rng.uniform(-0.9, 0.9)
    ph = rng.uniform(0, 6)
    fx = rng.uniform(0.35, 0.65)

    def edge(u, i):                                               # the edge gets softer from layer to layer
        s = soft * (0.5 + 2.2 * i / n)
        if bend == "fold":
            return -(s1 + s2) / 2 * (math.sqrt(u * u + s * s) - s) * -1 + (s1 - s2) / 2 * -u
        if bend == "wave":
            return m * 0.16 * math.sin(u / m * 4.2 + ph + i * 0.05) + s1 * 0.25 * u
        return math.copysign(1, 1) * (u * u) / (D * (0.75 + 0.4 * i / n))
    span = D * 1.35
    step = span / n
    a0 = rng.uniform(0, 220)
    turn = rng.uniform(3.0, 5.5)
    lens = rng.uniform(80, 150)
    for i in range(n):
        off = -span * 0.62 + i * step
        pts = [((-D + 2 * D * j / 200), 0) for j in range(201)]
        pts = [(u + drift * i * step * 0.35, edge(u, i) + off) for u, _ in pts] + [(D * 1.5, D * 1.6), (-D * 1.5, D * 1.6)]
        P = _rot([(W * fx + a, H * 0.5 + b) for a, b in pts], tilt, W * fx, H * 0.5)
        nxt_off = off + step
        P = _clip(_polys([P]), page, AND)
        if not P:
            continue
        lo = a0 + i * turn * 2
        g = [ramp[int((lo + lens * q / 130) * 6) % 1320] for q in range(131)]
        ang = tilt + 0.45 + 0.02 * i
        dx, dy = math.cos(ang) * D / 2, math.sin(ang) * D / 2
        # a thin light rim, then the layer itself
        _grad(doc, "Layers", P, (W / 2 - dx, H / 2 - dy), (W / 2 + dx, H / 2 + dy), g)
    seal(doc, W, H)
    title = f"Layered {'Folds' if bend == 'fold' else 'Waves' if bend == 'wave' else 'Curves'} in {name} Gradient Colors, Smooth Repeating Edges with Depth, Modern Wallpaper Style Abstract Background"
    return doc, _out("edge_layers", "Layered Gradient Edges", title, ["Layered Gradient Folds", "Smooth Gradient Layers", "Modern Gradient Wallpaper"],
                     "One bent edge repeated layer after layer while a gradient slides along it.",
                     ["gradient", "layers", "folds", "depth", "smooth", "modern", "wallpaper", "glow", "minimal"], cols[::2], cols[0])


# ---------------------------------------------------------------- outlined tiles
TILE = [["#FFC09A", "#4512E8", "#F0321A", "#F0C8EC", "#007460", "#FFB400", "#FFFFFF"], ["#FFD6E0", "#FF5D8F", "#2EC4B6", "#FFBF69", "#3D5AF1", "#FFFFFF", "#7AE582"],
        ["#F4F1DE", "#E07A5F", "#3D405B", "#81B29A", "#F2CC8F", "#FFFFFF", "#5FA8D3"], ["#FFF275", "#FF8C42", "#FF3C38", "#A23E48", "#6C8EAD", "#FFFFFF", "#9BE7C4"]]


def outline_tiles(rng, W, H, pal=None):
    cols = rng.choice(TILE)
    ink = "#0A0A0C"
    back = rng.choice(["#6A6A6A", "#FFFFFF", mix(cols[0], "#FFFFFF", 0.35), ink])
    doc = Doc(W, H, back)
    doc.layer("Tiles")
    m = min(W, H)
    ny = rng.choice([4, 5, 6]) if H <= W * 1.1 else rng.choice([6, 7, 8])
    gap = m * rng.choice([0.0, 0.012, 0.018])
    s = (H - gap) / ny - gap
    nx = max(2, int((W - gap) / (s + gap)))
    s = min(s, (W - gap) / nx - gap)
    ox, oy = (W - nx * (s + gap) + gap) / 2, (H - ny * (s + gap) + gap) / 2
    lw = s * 0.036
    kinds = ["sun", "bars", "diag", "ring", "steps", "arch", "eye", "cross", "hill"]
    rng.shuffle(kinds)
    for j in range(ny):
        k = kinds[j % len(kinds)]
        a, b, c, d = rng.sample(cols, 4)
        alt = rng.random() < 0.7                                     # every other tile mirrored
        nb = rng.choice([7, 9, 11])
        for i in range(nx):
            x, y = ox + i * (s + gap), oy + j * (s + gap)
            fl = alt and i % 2
            U = lambda pts: [(x + ((1 - p) if fl else p) * s, y + q * s) for p, q in pts]

            def put(pts, col, st=True):
                doc.add("Tiles", Shape(polygon(U(pts)), fill=col, stroke=ink if st else None, width=lw if st else 0, join="miter"))
            full = [(0, 0), (1, 0), (1, 1), (0, 1)]
            put(full, a)
            if k == "sun":
                put([(0, 0.5), (1, 0.5), (1, 1), (0, 1)], b)
                put(_ell(0.5, 0.5, 0.33, 0.33, n=80), c)
            elif k == "bars":
                for z in range(1, nb, 2):
                    put([(z / nb, 0), ((z + 1) / nb, 0), ((z + 1) / nb, 0.66), (z / nb, 0.66)], b)
                put([(0, 0.66), (1, 0.66), (1, 1), (0, 1)], c)
            elif k == "diag":
                for z in range(nb):
                    put([(0, z / nb), (1, z / nb), (1, (z + 0.5) / nb), (0, (z + 0.5) / nb)], ink, False)
                put([(0, 0), (1, 0), (1, 1)], b)
            elif k == "ring":
                for z in range(nb):
                    put([(z / nb, 0), ((z + 0.5) / nb, 0), ((z + 0.5) / nb, 0.5), (z / nb, 0.5)], ink, False)
                put([(0, 0.5), (1, 0.5), (1, 1), (0, 1)], b)
                put(_ell(0.5, 0.5, 0.34, 0.34, n=80), c)
                put(_ell(0.5, 0.5, 0.15, 0.15, n=60), d)
            elif k == "steps":
                pts = [(0, 1)]
                for z in range(4):
                    pts += [(z / 4, 1 - (z + 1) / 4), ((z + 1) / 4, 1 - (z + 1) / 4)]
                put(pts + [(1, 1)], b)
                put(_ell(0.25, 0.25, 0.14, 0.14, n=60), c)
            elif k == "arch":
                for r, cc in ((0.44, b), (0.3, c), (0.16, d)):
                    put([(0.5 - r, 1)] + _ell(0.5, 0.5, r, r, math.pi, 2 * math.pi, 50) + [(0.5 + r, 1)], cc)
            elif k == "eye":
                put(_ell(0.5, 0.79, 0.51, 0.51, -math.pi / 2 - 0.96, -math.pi / 2 + 0.96, 40) + _ell(0.5, 0.21, 0.51, 0.51, math.pi / 2 - 0.96, math.pi / 2 + 0.96, 40), "#FFFFFF")
                put(_ell(0.5, 0.5, 0.17, 0.17, n=60), b)
                put(_ell(0.5, 0.5, 0.07, 0.07, n=40), ink)
            elif k == "cross":
                put([(0, 0), (0.5, 0.5), (0, 1)], b)
                put([(1, 0), (0.5, 0.5), (1, 1)], c)
            else:
                put(_ell(0.0, 1.0, 0.8, 0.8, -math.pi / 2, 0, 50) + [(0, 1)], b)
                put(_ell(0.0, 1.0, 0.5, 0.5, -math.pi / 2, 0, 50) + [(0, 1)], c)
                put(_ell(0.76, 0.24, 0.13, 0.13, n=60), d)
            doc.add("Tiles", Shape(polygon(U(full)), stroke=ink, width=lw * 1.5, join="miter"))
    title = "Bold Outlined Tiles with Circles, Stripes and Triangles in Flat Colors, Memphis Style Geometric Tile Pattern Background"
    return doc, _out("outline_tiles", "Bold Outlined Tiles", title, ["Memphis Tile Pattern", "Bold Outline Geometry", "Flat Color Tiles"],
                     "Rows of simple square tiles in flat colours with fat black outlines.",
                     ["memphis", "tiles", "outline", "pattern", "bold", "flat", "80s", "circles", "triangles"], cols[:5], back)


# ---------------------------------------------------------------- thick lines
LEAD = [["#BBACD6", "#FFD000", "#46B8BC", "#F4714F", "#7A5AA6", "#F25C74", "#8AD2C2", "#0A86D0", "#EEF0F4", "#7E8C38", "#4CBFA0"],
        ["#FF6F59", "#254441", "#43AA8B", "#B2B09B", "#EF3054", "#FFE066", "#70C1B3", "#F3FFBD", "#247BA0"], ["#F7B801", "#7678ED", "#F18701", "#F35B04", "#3D348B", "#FFFFFF", "#9BF6FF", "#FFADAD"],
        ["#E63946", "#F1FAEE", "#A8DADC", "#457B9D", "#FFB703", "#FB8500", "#8ECAE6", "#FFC8DD"]]


def leaded_glass(rng, W, H, pal=None):
    cols = rng.choice(LEAD)
    ink = "#0B0A0C"
    doc = Doc(W, H, ink)
    doc.layer("Pieces")
    m = min(W, H)
    lw = m * rng.uniform(0.018, 0.027)
    mg = lw * rng.choice([0.5, 1.3])
    parts = [_polys([_rect(mg, mg, W - mg, H - mg)])]
    big = W + H
    want = rng.choice([13, 16, 19])
    arcs = rng.choice([1, 2, 2])
    guard = 0
    while len(parts) < want and guard < 200:
        guard += 1
        parts.sort(key=lambda p: -_area(p))
        p = parts[0]
        xs, ys = [x / SC for q in p for x, _ in q], [y / SC for q in p for _, y in q]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        cx, cy = x0 + (x1 - x0) * rng.uniform(0.3, 0.7), y0 + (y1 - y0) * rng.uniform(0.3, 0.7)
        if arcs and guard > 1:                                        # a big quarter or half disc in rings
            r = min(x1 - x0, y1 - y0) * rng.uniform(0.75, 1.0)
            ex, ey = rng.choice([x0, x1]), y1
            D0, D1 = _polys([_ell(ex, ey, r, r, n=140)]), _polys([_ell(ex, ey, r * 0.68, r * 0.68, n=140)])
            new = [_clip(p, D0, SUB), _clip(_clip(p, D0, AND), D1, SUB), _clip(p, D1, AND)]
            arcs -= 1
        else:
            a = rng.choice([0, math.pi / 2, math.pi / 4, 0, math.pi / 2, -math.pi / 4])
            if x1 - x0 > 1.5 * (y1 - y0) and abs(a) < 0.1:
                a = math.pi / 2
            h = _polys([_rot([(cx - big, cy), (cx + big, cy), (cx + big, cy + big), (cx - big, cy + big)], a, cx, cy)])
            new = [_clip(p, h, AND), _clip(p, h, SUB)]
        new = [q for q in new if q]
        if len(new) > 1 and min(_area(q) for q in new) > m * m * 0.012:
            parts = parts[1:] + new
    last = None
    for p in parts:
        q = _off(p, -lw / 2)
        if not q:
            continue
        c = _pick(rng, cols, last)
        last = c
        _put(doc, "Pieces", q, c)
        r = rng.random()
        if _area(q) < m * m * 0.02 or r < 0.3:
            continue
        c2, c3 = _pick(rng, cols, c), _pick(rng, cols, c)
        if r < 0.65:                                                 # a frame, sometimes with a slanted bar of light
            f1, f2 = _off(q, -lw * 2.1), _off(q, -lw * 3.1)
            if f2 and _area(f2) > m * m * 0.004:
                _put(doc, "Pieces", f1, ink)
                _put(doc, "Pieces", f2, c2)
                if rng.random() < 0.6:
                    _put(doc, "Pieces", _stripes(f2, rng.choice([math.pi / 4, -math.pi / 4]), lw * rng.choice([5, 7, 9]), 0.18, rng.random()), ink)
        elif r < 0.85:                                               # bars
            a, st = rng.choice([0, math.pi / 2, math.pi / 4, -math.pi / 4]), lw * rng.choice([3.4, 4.4, 6])
            _put(doc, "Pieces", _stripes(q, a, st, 0.5), c2)
            for z in (0, 0.5):
                _put(doc, "Pieces", _stripes(q, a, st, lw * 0.7 / st, z), ink)
        else:
            f = q
            for z in range(4):
                f = _off(f, -lw * 2.2)
                if not f:
                    break
                _put(doc, "Pieces", f, ink)
                f = _off(f, -lw * 0.7)
                if not f:
                    break
                _put(doc, "Pieces", f, (c2, c3)[z % 2])
    title = "Bold Color Blocks between Thick Black Lines, Stained Glass Style Geometry, Neo Pop Architecture Abstract Background"
    return doc, _out("leaded_glass", "Thick Line Color Blocks", title, ["Bold Black Line Geometry", "Stained Glass Color Blocks", "Neo Pop Geometric Art"],
                     "Big flat pieces of colour set between heavy black lines, with frames, bars and arches.",
                     ["stained glass", "black lines", "color blocks", "bold", "pop art", "architecture", "flat", "outline", "mural"], cols[:5], ink)


# ---------------------------------------------------------------- quilt
QUILT = [("#4B2C7E", ["#EE575C", "#F29B92", "#F8CBE0", "#FCF2F5", "#9554A2"]), ("#12355B", ["#D72638", "#F49D37", "#F6E8C3", "#3F88C5", "#7FC8B8"]), ("#1F3B2D", ["#E9C46A", "#F4A261", "#F7EBD0", "#7FB069", "#C8553D"]),
         ("#F7F0E6", ["#264653", "#2A9D8F", "#E9C46A", "#F4A261", "#E76F51"]), ("#0D0D16", ["#FF2E63", "#FF9A3C", "#FFF6E0", "#08D9D6", "#7A5CFF"])]


def chevron_quilt(rng, W, H, pal=None):
    base, cols = rng.choice(QUILT)
    cols = cols[:]
    rng.shuffle(cols)
    doc = Doc(W, H, base)
    doc.layer("Quilt")
    m = min(W, H)
    many = rng.random() < 0.5
    N = 14                                                          # units across one block
    S = m * 0.94 if not many else m / rng.choice([1, 2]) * (1.0)
    u = S / N
    nx, ny = (1, 1) if not many else (math.ceil(W / S) + (math.ceil(W / S) % 2 == 0), math.ceil(H / S) + (math.ceil(H / S) % 2 == 0))
    seq = [rng.choice(cols + [base]) for _ in range(9)]
    for i in range(1, 9):
        while seq[i] == seq[i - 1]:
            seq[i] = rng.choice(cols + [base])
    arm = rng.choice([1, 2, 2, 3])                                    # columns on each side of an arm
    ctr = rng.choice([0, 1, 2])
    rings = [rng.choice(cols) for _ in range(5)]
    cor = rng.choice([0, 1])
    page = _page(W, H)
    shapes = []
    r0 = 2
    # one eighth is designed; the rest is mirrored
    for c in range(arm):                                             # slanted stripes, leaning the other way in the next column
        for k in range(-1, 6):
            lo, hi = r0 + k, r0 + k + 1
            a = c % 2
            shapes.append(([(c, lo + a), (c + 1, lo + 1 - a), (c + 1, hi + 1 - a), (c, hi + a)], seq[(k + 1 + c) % 9] if c % 2 == 0 else mix(seq[(k + 1 + c - 1) % 9], "#1A0A2A", 0.16)))
    L0 = arm + 1
    body = []
    for z in range(5):                                               # nested corner frames
        a, b = L0 + z * 0.8, 7 - 0.4 * (cor == 1) - z * 0.15
        if a < 6.4:
            body.append(([(a, a), (6.6, a), (6.6, 6.6), (a, 6.6)], rings[z] if z % 2 == 0 else base))
    for z in range(3):                                               # diagonal bands joining the arms
        d = 2 * L0 + 1.5 + z * 1.4
        body.append(([(L0 - 1 + 0.0, d - L0 + 1), (L0 - 1, d - L0 + 1.7), (d - L0 + 1.7, L0 - 1), (d - L0 + 1, L0 - 1)], cols[(z + 2) % 5]))
    cen = [([(0, 0), (2, 0), (0, 2)], cols[0]), ([(2, 0), (2, 2), (0, 2)], cols[1]), ([(0, 0), (1, 0), (0, 1)], cols[2])] if ctr == 0 else \
        [([(0, 0), (2, 0), (2, 2), (0, 2)], cols[1]), ([(0, 0), (1.5, 0), (0, 1.5)], base), ([(0, 0), (1, 0), (1, 1), (0, 1)], cols[3])] if ctr == 1 else \
        [([(0, 0), (2, 0), (2, 2), (0, 2)], base), ([(2, 0), (2, 1), (1, 1)], cols[3]), ([(0, 2), (1, 2), (1, 1)], cols[3]), ([(0, 0), (1, 1), (2, 0)], cols[0]), ([(0, 0), (1, 1), (0, 2)], cols[4])]
    for gx in range(nx):
        for gy in range(ny):
            X, Y = W / 2 + (gx - (nx - 1) / 2) * S, H / 2 + (gy - (ny - 1) / 2) * S
            alt = (gx + gy) % 2 and many
            for group in (body, shapes, cen):
                for pts, col in group:
                    if alt and col in cols:
                        col = cols[(cols.index(col) + 2) % 5]
                    for sx in (1, -1):
                        for sy in (1, -1):
                            for sw in ((0, 1) if group is shapes else (0,)):
                                q = [(X + sx * (b if sw else a) * u, Y + sy * (a if sw else b) * u) for a, b in pts]
                                _put(doc, "Quilt", _clip(_polys([q]), page, AND), col)
    seal(doc, W, H)
    title = f"Symmetric Chevron Quilt {'Pattern' if many else 'Medallion'} with Frames and Triangles, Bold Geometric Folk Mosaic, Modern Patchwork Background"
    return doc, _out("chevron_quilt", "Chevron Quilt Medallion", title, ["Geometric Quilt Pattern", "Chevron Mosaic Medallion", "Modern Patchwork Block"],
                     "Slanted stripes, nested frames and triangles mirrored into one crisp quilt block.",
                     ["quilt", "chevron", "symmetry", "patchwork", "mosaic", "triangles", "folk", "medallion", "tribal pattern"], cols, base)


# ---------------------------------------------------------------- floor of digits
DIG = {c: r for c, r in zip("0123456789", ("111 101 101 101 111", "010 110 010 010 111", "111 001 111 100 111", "111 001 111 001 111", "101 101 111 001 001", "111 100 111 001 111",
                                          "111 100 111 101 111", "111 001 001 001 001", "111 101 111 101 111", "111 101 111 001 111"))}
FLOOR = [("Black and White", "#08080C", ["#FFFFFF"], None), ("Matrix Green", "#020C06", ["#0A5A2A", "#1EE06A", "#D8FFE0"], "#FFFFFF"), ("Neon", "#0A0620", ["#3A1AC8", "#E01EB4", "#FF8AD8"], "#2AF0FF"),
         ("Amber", "#120A04", ["#7A3A0A", "#FF9A1E", "#FFE8B0"], "#FFFFFF"), ("Blue", "#040A1E", ["#0A3A9A", "#2A9AFF", "#D8F4FF"], "#FFD21E"), ("Paper", "#F4F1E8", ["#1A1A24"], "#E8203A")]


def number_floor(rng, W, H, pal=None):
    name, base, cols, hot = rng.choice(FLOOR)
    doc = Doc(W, H, base)
    doc.layer("Digits")
    page = (0, 0, W, H)
    vx, vy = W * rng.uniform(0.35, 0.65), -H * rng.uniform(0.02, 0.18)
    room = rng.random() < 0.3                                         # a ceiling of digits as well
    if room:
        vy = H * rng.uniform(0.42, 0.5)
    z0 = 1.0
    cw = max(W, H) / rng.choice([22, 26, 32])                           # digit width at the bottom edge
    ramp = _ramp(cols, 24) if len(cols) > 1 else cols * 24
    empty = rng.uniform(0.02, 0.09)
    streak = [rng.random() for _ in range(400)]
    sheets = [(vy, H)] + ([(vy, 0)] if room else [])
    for hz, edge in sheets:
        dh = edge - hz
        k = 0
        z = z0
        while True:
            zz = z + 0.062 * z0 * (1.62 * cw * 22 / max(W, H))
            y0, y1 = hz + dh / z, hz + dh / zz                             # near edge, far edge
            if abs(y0 - y1) < min(W, H) * 0.0024 or z > 16:
                gl = [mix(ramp[5], base, 0.35 + 0.6 * (q / 17) ** 0.7) for q in range(18)]
                _grad(doc, "Digits", _polys([_rect(0, min(y0, hz), W, max(y0, hz))]), (0, y0), (0, hz), gl)
                break
            n = int(max(vx, W - vx) / (cw / z)) + 2
            groups = {}
            for i in range(-n, n + 1):
                xl, xr = vx + i * cw / z, vx + (i + 1) * cw / z
                if xr < -cw or xl > W + cw or rng.random() < empty:
                    continue
                bits = DIG[rng.choice("0123456789")].split()
                t = max(0, min(23, int((1 - (z - 1) / 6) * 23 * (0.55 + 0.45 * streak[(i * 7 + k // 5 * 31) % 400]))))
                col = hot if hot and rng.random() < 0.02 else ramp[t]
                if len(cols) == 1:
                    col = mix(cols[0], base, min(0.75, 0.5 * (z - 1) / 7 + 0.25 * (streak[(i * 5 + k) % 400] > 0.85)))
                for r in range(5):
                    fa, fb = 0.09 + 0.82 * (4 - r) / 5, 0.09 + 0.82 * (5 - r) / 5          # the top row of a digit lies further away
                    za, zb = z + (zz - z) * fa, z + (zz - z) * fb
                    ya, yb = hz + dh / za, hz + dh / zb
                    s = 0
                    while s < 3:
                        if bits[r][s] == "1":
                            e = s
                            while e < 3 and bits[r][e] == "1":
                                e += 1
                            p, q = i + 0.12 + 0.76 * s / 3, i + 0.12 + 0.76 * e / 3
                            groups.setdefault(col, []).append([(vx + p * cw / za, ya), (vx + q * cw / za, ya), (vx + q * cw / zb, yb), (vx + p * cw / zb, yb)])
                            s = e
                        else:
                            s += 1
            for col, qs in groups.items():
                _put(doc, "Digits", _clip(_union(_polys(qs)), _page(W, H), AND), col)
            z = zz
            k += 1
    title = f"Endless {'Room' if room else 'Floor'} of Numbers in {name}, Block Digits Running to the Horizon, Big Data Technology Abstract Background"
    return doc, _out("number_floor", "Floor of Numbers", title, ["Digital Number Perspective", "Big Data Digits", "Endless Number Grid"],
                     "Thousands of block digits laid out in rows that run away to the horizon.",
                     ["numbers", "digits", "data", "technology", "perspective", "digital", "code", "matrix", "big data"], cols + [base], base)


# ---------------------------------------------------------------- sliced letters
PRINT = [("#FFFFFF", ["#E20A17", "#FAE100", "#0A4694", "#161616"]), ("#FFF3E0", ["#FF5A5F", "#00A699", "#FFB400", "#2D2A4A"]), ("#F4F4F8", ["#6A00F4", "#F20089", "#00C2D1", "#15131C"]), ("#FFF8E7", ["#2B9348", "#F77F00", "#D62828", "#003049"])]
WORDS = ["MUSIC", "COLOR", "RETRO", "PUNCH", "BLOCK", "SOUND", "DANCE", "PRINT", "SUPER", "FRESH", "NOISE", "SWING"]
WORDS = _wb.plus(WORDS, _wb.fit(_wb.SHORT, 5, 5))
_LET = {}


def _letter(ch, key):
    """One capital as clipper polygons, 1000 high, left edge at 0, top at 0."""
    if (ch, key) not in _LET:
        from .element_sets import _glyph_rings
        rings = [r for r in _glyph_rings(key, ch, 0, 0, 1.0, 12) if len(r) > 2]
        xs, ys = [p[0] for r in rings for p in r], [p[1] for r in rings for p in r]
        k = 1000 / (max(ys) - min(ys))
        P = [[(int((x - min(xs)) * k * SC), int((y - min(ys)) * k * SC)) for x, y in r] for r in rings]
        c = pc.Pyclipper()
        c.AddPaths(P, pc.PT_SUBJECT, True)
        _LET[ch, key] = (c.Execute(pc.CT_UNION, pc.PFT_EVENODD, pc.PFT_EVENODD), (max(xs) - min(xs)) * k)
    return _LET[ch, key]


def letter_slices(rng, W, H, pal=None):
    paper, inks = rng.choice(PRINT)
    doc = Doc(W, H, paper)
    doc.layer("Panels")
    word = rng.choice(WORDS)
    key = rng.choice(["montserrat_bold", "montserrat_bold", "fredoka", "abril", "shrikhand"])
    m = min(W, H)
    mg = m * rng.choice([0.0, 0.03, 0.045])
    rows = len(word) if H > W * 0.8 else rng.choice([3, 4])
    word = word[:rows] if rows < len(word) else word
    rh = (H - 2 * mg) / rows
    for j in range(rows):
        P, lw = _letter(word[j], key)
        lh = rh * 0.78
        x = mg
        y = mg + j * rh
        end = W - mg
        i = 0
        prev = None
        down = rng.random() < 0.5
        full = lw * lh / 1000 + rh * 0.24
        while x < end - 1:
            t = (x - mg) / (end - mg)
            f = 1 - 0.85 * (t if down else abs(1 - 2 * t) ** 1.5 * 0.9 if rng.random() < 0 else t)          # panels get narrower along the row
            w = max(rh * 0.2, full * rng.uniform(0.75, 1.05) * max(0.22, f))
            if end - x - w < rh * 0.2:
                w = end - x
            cell = _polys([_rect(x, y, x + w, y + rh)])
            bg = _pick(rng, inks + [paper, paper], prev)
            prev = bg
            _put(doc, "Panels", cell, bg)
            pat = rng.choice(["flat", "flat", "stripes", "stripes", "dots", "checks"])
            ink2 = _pick(rng, inks + [paper], bg)
            g = rh * rng.choice([0.05, 0.075, 0.1])
            if pat == "stripes":
                _put(doc, "Panels", _stripes(cell, rng.choice([math.pi / 4, -math.pi / 4]), g, 0.5), ink2)
            elif pat == "dots":
                _put(doc, "Panels", _dots(cell, g * 1.25, g * 0.38), ink2)
            elif pat == "checks":
                a = _stripes(cell, 0, g * 1.6, 0.5)
                b = _stripes(cell, math.pi / 2, g * 1.6, 0.5)
                _put(doc, "Panels", _clip(a, b, AND) + _clip(_clip(cell, a, SUB), b, SUB), ink2)
            else:
                ink2 = bg
            lc = _pick(rng, inks + [paper], bg, ink2)
            k = lh / 1000
            ox, oy = x + rh * 0.12, y + rh * 0.11
            L = _clip([[(int(a * k + ox * SC), int(b * k + oy * SC)) for a, b in r] for r in P], cell, AND)
            if L:
                if rng.random() < 0.14:                                # outline only
                    _put(doc, "Panels", L, lc)
                    ins = _off(L, -rh * 0.022, pc.JT_ROUND)
                    _put(doc, "Panels", _clip(ins, cell, AND), bg if pat == "flat" else paper)
                else:
                    _put(doc, "Panels", L, lc)
            x += w
            i += 1
    seal(doc, W, H)
    title = "Sliced Letters in Stripes, Dots and Flat Colors, Swiss Style Typography Poster, Bold Pop Type Collage Background"
    return doc, _out("letter_slices", "Sliced Letter Poster", title, ["Swiss Typography Poster", "Bold Letter Collage", "Pop Type Pattern"],
                     "One big letter to a row, repeated in slimmer and slimmer panels of stripes, dots and flat colour.",
                     ["typography", "letters", "swiss style", "poster", "stripes", "dots", "pop art", "type", "collage"], inks, paper)


# ---------------------------------------------------------------- two-colour line panel
DUO = [("#E96F66", "#5A215C"), ("#F6D55C", "#173F5F"), ("#9AD9C6", "#1F2041"), ("#F4F1EA", "#E4572E"), ("#23395B", "#F7E1C6"), ("#F7B2AD", "#0B5351"), ("#1C1C22", "#F3C623"), ("#B8C5F2", "#3A0CA3")]


def line_panel(rng, W, H, pal=None):
    base, ink = rng.choice(DUO)
    doc = Doc(W, H, base)
    for l in ("Fills", "Lines", "Blobs"):
        doc.layer(l)
    m = min(W, H)
    mg = m * 0.05
    lw = m * 0.0042
    X0, Y0, X1, Y1 = mg, mg, W - mg, H - mg
    nx, ny = max(4, round(4.6 * (X1 - X0) / m)), max(4, round(4.6 * (Y1 - Y0) / m))

    def cuts(a, b, n):
        w = [rng.uniform(0.7, 1.35) for _ in range(n)]
        p, out = 0, [a]
        for q in w:
            p += q
            out.append(a + (b - a) * p / sum(w))
        return out
    xs, ys = cuts(X0, X1, nx), cuts(Y0, Y1, ny)
    used = set()
    cells = []
    for j in range(ny):
        for i in range(nx):
            if (i, j) in used:
                continue
            w = rng.choice([1, 1, 2]) if i + 1 < nx and (i + 1, j) not in used else 1
            h = rng.choice([1, 1, 2]) if j + 1 < ny and all((i + q, j + 1) not in used for q in range(w)) else 1
            for a in range(w):
                for b in range(h):
                    used.add((i + a, j + b))
            cells.append((xs[i], ys[j], xs[i + w], ys[j + h]))

    def line(pts, closed=False, w=lw):
        doc.add("Lines", Shape(polygon(pts, closed=closed), stroke=ink, width=w, join="round"))
    bag = []
    for x0, y0, x1, y1 in cells:
        w, h = x1 - x0, y1 - y0
        r = min(w, h)
        cell = _polys([_rect(x0, y0, x1, y1)])
        line(_rect(x0, y0, x1, y1), True)
        if not bag:
            bag = ["dots", "vlines", "sun", "tri", "diag", "stairs", "arc", "bars", "wave", "empty", "half", "empty", "window", "eye"]
            rng.shuffle(bag)
        k = bag.pop()
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if k == "dots":
            _put(doc, "Fills", _dots(cell, m * 0.034, m * 0.0058, n=18), ink)
        elif k == "vlines":
            n = max(4, int(w / (m * 0.022)))
            for z in range(1, n):
                line([(x0 + w * z / n, y0), (x0 + w * z / n, y1)])
        elif k == "sun":
            q = r * 0.42
            line(_ell(cx, cy, q, q, n=90), True)
            a = rng.choice([0, math.pi / 2, math.pi])
            line(_ell(cx, cy, q * 0.76, q * 0.76, a, a + math.pi, 50), True)
        elif k == "tri":
            line([(x0, y1), (cx, y0), (x1, y1)])
            line(_ell(cx, y1 - h * 0.36, r * 0.16, r * 0.16, n=60), True)
        elif k == "diag":
            line([(x0, y0), (x1, y1)])
            a, b = x0 + w * 0.2, x0 + w * 0.36
            _put(doc, "Fills", _polys([[(a, y0 + h * 0.2), (b, y0 + h * 0.36), (b, y1), (a, y1)]]), ink)
        elif k == "stairs":
            n = max(4, int(w / (m * 0.04)))
            pts = []
            for z in range(n):
                pts += [(x0 + w * z / n, y1 - h * (z + 1) / n), (x0 + w * (z + 1) / n, y1 - h * (z + 1) / n)]
            pts = [(x0, y1)] + pts
            line(pts)
            P = _polys([pts + [(x1, y1)]])
            P = _off(P, -m * 0.012)
            for _ in range(int(w * h / (m * m) * 420)):                 # little squiggles under the stairs
                a, b, t = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0, 6.3)
                if any(pc.PointInPolygon((int(a * SC), int(b * SC)), q) for q in P):
                    if rng.random() < 0.3:
                        _put(doc, "Fills", _polys([_ell(a, b, lw * 0.8, lw * 0.8, n=14)]), ink)
                    else:
                        s = m * 0.0085
                        line(_rot([(a + s * (z - 1.5), b + s * 0.45 * (-1) ** z) for z in range(4)], t, a, b))
        elif k == "arc":
            line(_ell(x0, y1, w * 0.86, h * 0.86, -math.pi / 2, 0, 60))
            line(_ell(x0, y1, w * 0.45, h * 0.45, -math.pi / 2, 0, 60))
        elif k == "bars":
            n = max(4, int(h * 0.66 / (m * 0.022)))
            for z in range(n):
                line([(x0 + w * 0.12, y0 + h * 0.12 + h * 0.6 * z / n), (x1 - w * 0.12, y0 + h * 0.12 + h * 0.6 * z / n)])
            line(_ell(cx, y1 - h * 0.14, r * 0.07, r * 0.07, n=40), True)
        elif k == "wave":
            for z in range(rng.choice([1, 3, 5])):
                line([(x0 + w * q / 50, cy + (z - 1) * m * 0.02 + h * 0.18 * math.cos(q / 50 * math.pi * 2)) for q in range(51)])
        elif k == "half":
            t = rng.choice([0.7, -0.7, 0, math.pi])
            _put(doc, "Fills", _polys([_ell(cx, cy, r * 0.38, r * 0.38, t, t + math.pi, 60)]), ink)
        elif k == "window":
            line([(x0 + w * 0.2, y1)] + _ell(cx, y0 + h * 0.2 + w * 0.3 * min(1, h / w), w * 0.3, w * 0.3 * min(1, h / w), math.pi, 2 * math.pi, 40) + [(x0 + w * 0.8, y1)])
            line([(cx, y0 + h * 0.2), (cx, y1)])
        elif k == "eye":
            line(_ell(cx, cy + r * 0.25, r * 0.45, r * 0.45, -math.pi / 2 - 0.98, -math.pi / 2 + 0.98, 40) + _ell(cx, cy - r * 0.25, r * 0.45, r * 0.45, math.pi / 2 - 0.98, math.pi / 2 + 0.98, 40), True)
            _put(doc, "Fills", _polys([_ell(cx, cy, r * 0.1, r * 0.1, n=50)]), ink)
    fr = _polys([_rect(X0, Y0, X1, Y1)])
    for side in (0, 1):                                               # two tall liquid shapes growing in from the sides
        x = X0 if side == 0 else X1
        d = 1 if side == 0 else -1
        top = Y0 + (Y1 - Y0) * rng.uniform(0.05, 0.45)
        ln = (Y1 - Y0) * rng.uniform(0.4, 0.6)
        A = m * rng.uniform(0.09, 0.14)
        p1, p2 = rng.uniform(0, 6), rng.uniform(1.6, 2.6)
        ed = [(x + d * A * min(1, math.sin(math.pi * min(1, q / 80 + 0.0)) * 3) ** 0.7 * (1 + 0.62 * math.sin(q / 80 * p2 * 6.28 + p1)), top + ln * q / 80) for q in range(81)]
        _put(doc, "Blobs", _clip(_polys([[(x - d * m, top)] + ed + [(x - d * m, top + ln)]]), fr, AND), ink)
    line(_rect(X0, Y0, X1, Y1), True, lw * 1.4)
    title = "Two Color Line Art Panel with Shapes, Stairs, Dots and Liquid Blobs, Modern Poster Composition, Minimal Geometric Abstract Background"
    return doc, _out("line_panel", "Two Color Line Panel", title, ["Line Art Geometry Poster", "Two Color Shape Grid", "Memphis Line Drawing"],
                     "A grid drawn in one ink: circles, stairs, waves and dots, with two dark liquid shapes growing in.",
                     ["line art", "two color", "memphis", "grid", "poster", "minimal", "shapes", "stairs", "outline"], [base, ink], base)


# ---------------------------------------------------------------- pop tiles
POP = [["#F0183C", "#FFDE14", "#1450D8", "#7ACBF0", "#FF9ACB", "#FF6A14"], ["#FF4F79", "#FFC145", "#2D7DD2", "#97CC04", "#F7F0F5", "#6A4C93"], ["#EF6F3C", "#AFAB23", "#457A6D", "#F6C28B", "#D94F70", "#7FC8E8"]]


def pop_tiles(rng, W, H, pal=None):
    cols = rng.choice(POP)
    ink, white = "#0B0A0D", "#FFFDF6"
    doc = Doc(W, H, ink)
    doc.layer("Tiles")
    ny = rng.choice([3, 4, 4]) if W >= H else rng.choice([5, 6])
    s = H / ny
    nx = max(2, round(W / s))
    sx = W / nx
    bag, lb = [], None
    for j in range(ny):
        for i in range(nx):
            x, y = i * sx, j * s
            cell = _polys([_rect(x, y, x + sx, y + s)])
            U = lambda pts: [(x + a * sx, y + b * s) for a, b in pts]
            put = lambda pts, c, holes=None: _put(doc, "Tiles", _clip(_polys([U(pts)]), cell, AND), c)
            if not bag:
                bag = ["eyes", "blobs", "loops", "wave", "bow", "flowers", "lens", "doodles", "eyes", "sunny", "wave", "stripes"]
                rng.shuffle(bag)
            k = bag.pop()
            bg = _pick(rng, cols + [ink], lb)
            lb = bg
            _put(doc, "Tiles", cell, bg)
            oth = [c for c in cols + [ink] if c != bg]
            rng.shuffle(oth)
            if k == "eyes":                                         # two tall cartoon eyes looking the same way
                look, tall, lean = rng.choice([-1, 1]), rng.uniform(0.28, 0.4), rng.uniform(-0.12, 0.12)
                for z in (0.29, 0.71):
                    e = lambda rx, ry, dx=0, dy=0: _rot(_ell(z + dx, 0.5 + dy, rx, ry, n=70), lean, 0.5, 0.5)
                    if bg != ink:
                        put(e(0.2, tall + 0.03), ink)
                    put(e(0.175, tall), white)
                    put(e(0.09, tall * 0.62, look * 0.06, tall * 0.12), ink)
                    put(_rot([(z + look * 0.06, 0.5 + tall * 0.12), (z + look * 0.06 - look * 0.1, 0.5 + tall * 0.0), (z + look * 0.06 - look * 0.1, 0.5 + tall * 0.3)], lean, 0.5, 0.5), white)
                if rng.random() < 0.5:
                    put([(0.5 + 0.035 * math.sin(t) * (1 - math.cos(t)) , 0.9 - 0.04 * math.cos(t)) for t in (q / 30 * 6.283 for q in range(30))], oth[0] if oth[0] != ink else oth[1])
            elif k in ("blobs", "loops"):
                pts = []
                for _ in range(300):
                    if len(pts) >= 10:
                        break
                    a, b, r = rng.uniform(0.02, 0.98), rng.uniform(0.02, 0.98), rng.uniform(0.09, 0.16)
                    if all(math.hypot(a - p, b - q) > (r + t) * 1.12 for p, q, t in pts):
                        pts.append((a, b, r))
                for z, (a, b, r) in enumerate(pts):
                    sd = rng.randrange(1 << 30)
                    put(_blob(_random.Random(sd), a, b, r * 0.92, amp=0.22, n=60), oth[z % len(oth)])
                    if k == "loops":
                        put(_blob(_random.Random(sd), a, b, r * 0.46, amp=0.22, n=60), bg)
            elif k == "wave":                                         # wavy rays out of the bottom
                n = rng.choice([7, 9, 11])
                px, ph = rng.uniform(0.35, 0.65), rng.uniform(0, 6)
                f = lambda t, h: (px + (t - 0.5) * 2.6 * h ** 1.15 + 0.06 * math.sin(h * 9 + ph) * h, 1.02 - h * 1.1)
                for z in range(0, n, 2):
                    put([f(z / n, q / 24) for q in range(25)] + [f((z + 1) / n, q / 24) for q in range(24, -1, -1)], oth[(z // 2) % 3])
            elif k == "bow":
                a, b = oth[0], oth[1]
                put([(0, 0), (1, 0), (0.5, 0.5)], a)
                put([(0, 1), (1, 1), (0.5, 0.5)], a if rng.random() < 0.5 else b)
            elif k == "flowers":
                for z, (a, b, r) in enumerate([(0.26, 0.28, 0.24), (0.74, 0.2, 0.17), (0.72, 0.62, 0.25), (0.24, 0.76, 0.2), (0.5, 0.98, 0.15), (1.0, 0.95, 0.16)]):
                    t0 = rng.uniform(0, 6.3)
                    put([(a + r * (0.42 + 0.58 * abs(math.cos(2.5 * t)) ** 0.8) * math.cos(t + t0), b + r * (0.42 + 0.58 * abs(math.cos(2.5 * t)) ** 0.8) * math.sin(t + t0)) for t in (q / 100 * 6.283 for q in range(100))], oth[z % 3])
            elif k == "lens":
                for z, c in enumerate(oth[:5]):
                    q = 0.62 - z * 0.12
                    R = (0.62 ** 2 + q ** 2) / (2 * q)
                    a = math.asin(min(1, 0.62 / R))
                    put(_ell(0.5 - q + R, 0.5, R, R, math.pi - a, math.pi + a, 30) + _ell(0.5 + q - R, 0.5, R, R, -a, a, 30), c)
            elif k == "sunny":                                        # one wobbly many-pointed sun, never black
                c = [q for q in oth if q != ink][0]
                n = rng.choice([13, 15, 17])
                put([(0.5 + (rng.uniform(0.42, 0.5) if z % 2 == 0 else rng.uniform(0.24, 0.3)) * math.cos(z * math.pi / n), 0.5 + (rng.uniform(0.42, 0.5) if z % 2 == 0 else 0.27) * math.sin(z * math.pi / n)) for z in range(2 * n)], c)
                put(_ell(0.5, 0.5, 0.13, 0.13, n=50), [q for q in oth if q not in (ink, c)][0])
            elif k == "stripes":
                _put(doc, "Tiles", _stripes(cell, rng.choice([0, math.pi / 2, 0.7, -0.7]), s / rng.choice([4, 5, 6]), 0.5), oth[0])
            else:                                                     # little cut-paper doodles on a grid
                for a in range(3):
                    for b in range(3):
                        cx, cy, c = (a + 0.5) / 3, (b + 0.5) / 3, oth[(a + b * 2) % 4]
                        t, r = rng.uniform(0, 6.3), 0.13
                        d = rng.choice(["zig", "dot", "tri", "ring", "bars", "cross", "worm"])
                        if d == "zig":
                            up = [(cx - r + 2 * r * q / 4, cy + (0.05 if q % 2 else -0.05)) for q in range(5)]
                            q = up + [(px, py + 0.06) for px, py in up[::-1]]
                        elif d == "worm":
                            up = [(cx - r + 2 * r * q / 24, cy + 0.045 * math.sin(q / 24 * 9)) for q in range(25)]
                            q = up + [(px, py + 0.055) for px, py in up[::-1]]
                        elif d == "tri":
                            q = [(cx + r * math.cos(z * 2.094), cy + r * math.sin(z * 2.094)) for z in range(3)]
                        elif d == "cross":
                            e = r * 0.33
                            q = [(cx - e, cy - r), (cx + e, cy - r), (cx + e, cy - e), (cx + r, cy - e), (cx + r, cy + e), (cx + e, cy + e), (cx + e, cy + r), (cx - e, cy + r), (cx - e, cy + e), (cx - r, cy + e), (cx - r, cy - e), (cx - e, cy - e)]
                        else:
                            q = _ell(cx, cy, r * 0.8, r * 0.8, n=40)
                        put(_rot(q, t, cx, cy), c)
                        if d == "ring":
                            put(_ell(cx, cy, r * 0.4, r * 0.4, n=30), bg)
                        if d == "bars":
                            put([(cx - r, cy - 0.02), (cx + r, cy - 0.02), (cx + r, cy + 0.02), (cx - r, cy + 0.02)], bg)
    seal(doc, W, H)
    title = "Playful Pop Tiles with Cartoon Eyes, Blobs, Waves and Flowers, Bold Cut Paper Doodle Patchwork, Funky Street Art Background"
    return doc, _out("pop_tiles", "Funky Pop Tiles", title, ["Cartoon Eyes Patchwork", "Funky Doodle Tiles", "Pop Art Shape Grid"],
                     "A patchwork of loud little tiles: eyes looking around, blobs, waves, flowers and doodles.",
                     ["pop art", "eyes", "doodle", "patchwork", "funky", "tiles", "street art", "playful", "blobs"], cols[:5], ink)


# ---------------------------------------------------------------- big loose shapes
PLAYG = [("#FFE5BC", ["#0010FF", "#7414F4", "#FF9E04", "#FF00F0", "#0CFF00"], "#160658"), ("#FFF7F0", ["#FF4D6D", "#3A86FF", "#FFBE0B", "#8338EC", "#06D6A0"], "#1B1035"), ("#D8F0EC", ["#EF476F", "#118AB2", "#FFD166", "#F78C6B", "#7A5CFF"], "#073B4C"),
         ("#1C1233", ["#FF5DA2", "#4CC9F0", "#FFD23F", "#7B61FF", "#5CF0A8"], "#FFF6E6")]


def bold_play(rng, W, H, pal=None):
    base, cols, ink = rng.choice(PLAYG)
    doc = Doc(W, H, base)
    for l in ("Bars", "Shapes", "Dots"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    above, near = [], []

    def free(x, y, R, *n):                                        # a colour nothing close by has
        c = _pick(rng, cols, *n, *[q for a, b, r, q in near if math.hypot(a - x, b - y) < (R + r) * 1.15])
        near.append((x, y, R, c))
        return c

    def put(P, c, layer="Shapes", cross=True):
        P = _clip(P, page, AND)
        if not P:
            return
        _put(doc, layer, P, c)
        if cross:                                                    # where two shapes cross, the dark ink shows
            for Q in above[-6:]:
                k = _clip(P, Q, AND)
                if k and _area(k) < _area(P) * 0.6:
                    _put(doc, layer, k, ink)
        above.append(P)

    def rr(x, y, w, h, r):
        r = min(r, w / 2, h / 2)
        return _ell(x + w - r, y + r, r, r, -math.pi / 2, 0, 14) + _ell(x + w - r, y + h - r, r, r, 0, math.pi / 2, 14) + _ell(x + r, y + h - r, r, r, math.pi / 2, math.pi, 14) + _ell(x + r, y + r, r, r, math.pi, math.pi * 1.5, 14)
    # diagonal bars through the whole page
    a = rng.choice([-1, 1]) * math.radians(rng.uniform(38, 52))
    bx, by, bw = W * rng.uniform(0.35, 0.6), H * rng.uniform(0.4, 0.6), m * rng.uniform(0.035, 0.05)
    cs = rng.sample(cols, 3)
    o = 0
    for c in cs:
        L0, L1 = -W * rng.uniform(0.3, 0.9), W * rng.uniform(0.25, 0.7)
        _put(doc, "Bars", _clip(_polys([_rot(rr(bx + L0, by + o, L1 - L0, bw, bw * 0.3), a, bx, by)]), page, AND), c)
        o += bw * rng.choice([1, 1, 1.9])
    nx, ny = (5, 4) if W >= H else (4, 5)
    if W > 1.6 * H:
        nx, ny = 7, 4
    spots = [(i, j) for i in range(nx) for j in range(ny)]
    rng.shuffle(spots)
    kinds = ["disc", "split", "pac", "pill", "cut", "tri", "half", "duo", "lines", "slab", "disc", "steps", "dots", "dots"]
    g = min(W / nx, H / ny)
    last = None
    for z, (i, j) in enumerate(spots):
        x, y = W * (i + 0.5 + rng.uniform(-0.2, 0.2)) / nx, H * (j + 0.5 + rng.uniform(-0.2, 0.2)) / ny
        k = kinds[z % len(kinds)]
        r = g * rng.choice([0.28, 0.38, 0.5, 0.62])
        c = free(x, y, r * 1.2, *(cs if abs((x - bx) * math.sin(a) - (y - by) * math.cos(a)) < r + bw * 3 else ()))
        t = rng.choice([0, math.pi / 2, math.pi, -math.pi / 2])
        if k == "disc":
            put(_polys([_ell(x, y, r, r, n=120)]), c)
        elif k == "split":
            r *= 1.25
            put(_polys([_ell(x, y, r, r, math.pi / 2 + t, math.pi * 1.5 + t, 80)]), c, cross=False)
            put(_polys([_ell(x, y, r, r, -math.pi / 2 + t, math.pi / 2 + t, 80)]), _pick(rng, cols, c), cross=False)
        elif k == "pac":
            put(_polys([[(x, y)] + _ell(x, y, r, r, t, t + math.pi * 1.5, 90)]), rng.choice([c, ink]))
        elif k == "pill":
            put(_polys([rr(x - g * 0.12, y - g * 0.5, g * 0.26, g * 1.0, g * 0.09)]), c)
        elif k == "slab":
            put(_polys([rr(x - g * 0.3, y - g * 0.12, g * 0.6, g * 0.26, g * 0.07)]), c)
        elif k == "cut":
            put(_clip(_polys([_ell(x, y, r, r, n=120)]), _polys([_rect(x - r * 2, y - r * 2, x + r * 2, y - r * 0.5)]), SUB), c)
        elif k == "tri":
            q = _polys([_rot([(x - r, y + r * 0.8), (x + r, y + r * 0.8), (x + r, y - r)], t, x, y)])
            put(_off(_off(q, -r * 0.1), r * 0.1, pc.JT_ROUND), c)
        elif k == "half":
            put(_polys([_ell(x, y, r, r, t, t + math.pi, 80)]), c)
        elif k == "duo":
            put(_polys([_ell(x, y - r * 0.45, r * 0.75, r * 0.75, n=100)]), c)
            put(_polys([_ell(x, y + r * 0.45, r * 0.7, r * 0.7, n=100)]), _pick(rng, cols, c))
        elif k == "lines":
            for q in range(3):
                put(_polys([rr(x + (q - 1) * g * 0.2, y - g * 0.3 + q * g * 0.12, g * 0.085, g * 0.55, g * 0.05)]), ink, "Dots", False)
        elif k == "steps":
            for q in range(3):
                put(_polys([rr(x - q * g * 0.12, y + q * g * 0.15, g * 0.24, g * 0.08, g * 0.04)]), c, "Dots", False)
        else:
            n, d = rng.choice([4, 6, 8]), rng.choice([(1, 0), (0, 1), (0.7, 0.7), (0.7, -0.7)])
            for q in range(n):
                put(_polys([_ell(x + (q - n / 2) * d[0] * g * 0.17, y + (q - n / 2) * d[1] * g * 0.17, g * 0.045, g * 0.045, n=30)]), ink, "Dots", False)
    seal(doc, W, H)
    title = "Big Loose Shapes, Diagonal Bars and Dots in Electric Colors, Playful Modern Geometry, Kids and Party Style Abstract Background"
    return doc, _out("bold_play", "Electric Shape Playground", title, ["Bold Geometric Shapes", "Playful Shape Party", "Electric Color Geometry"],
                     "Discs, pills, wedges and dots scattered around three long diagonal bars, dark where they cross.",
                     ["shapes", "circles", "playful", "dots", "memphis", "electric", "vibrant", "kids", "party"], cols, base)


# ---------------------------------------------------------------- painted blocks
RELIEF = [["#DA2032", "#0A2CA0", "#0AA038", "#FFD600", "#111111", "#0A9AD8", "#FFC088", "#A81A54", "#FF82A6", "#FF6A1E", "#A892D8", "#4A52BA", "#0A4E8A", "#46C0E4", "#E0409A"],
          ["#F28482", "#84A59D", "#F6BD60", "#F7EDE2", "#3D405B", "#E07A5F", "#81B29A", "#5E6EA0", "#D9AE94", "#2F3E46"], ["#FF7B00", "#FFD000", "#7209B7", "#3A0CA3", "#4CC9F0", "#F72585", "#FFFFFF", "#80ED99", "#1B1035"]]


def block_relief(rng, W, H, pal=None):
    cols = rng.choice(RELIEF)
    base = rng.choice(["#FFFFFF", "#F5EFE4", "#EAF1F4", "#FFE9E4", "#FFF3CF"])
    cols = [c for c in cols if c != base]
    ink = "#17131A"
    doc = Doc(W, H, base)
    doc.layer("Blocks")
    m = min(W, H)
    lw = m * 0.0016
    last = [None]

    def col(*n):
        c = _pick(rng, cols, last[0], *n)
        last[0] = c
        return c
    items = []

    def face(O, a, b, deco=True):
        """A painted face: O corner, a and b its two edges."""
        P = lambda u, v: (O[0] + a[0] * u + b[0] * v, O[1] + a[1] * u + b[1] * v)
        R = lambda u0, v0, u1, v1: [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
        la, lb = math.hypot(*a), math.hypot(*b)
        c = col()
        items.append((R(0, 0, 1, 1), c))
        if not deco or min(la, lb) < m * 0.07:
            return
        k = rng.choice(["frame", "frame", "nest", "bars", "bands", "plain", "door"])
        t = m * rng.uniform(0.024, 0.036)
        if k in ("frame", "nest"):
            for z in range(1, 2 if k == "frame" else 4):
                u, v = t * z / la, t * z / lb
                if u < 0.42 and v < 0.42:
                    items.append((R(u, v, 1 - u, 1 - v), col(c)))
        elif k == "bars":
            n = rng.choice([2, 3, 4])
            c2 = col(c)
            for z in range(n):
                items.append((R(t / la, (z + 0.22) / n, 1 - t / la, (z + 0.78) / n), c2 if z % 2 == 0 else _pick(rng, cols, c, c2)))
        elif k == "bands":
            n = rng.choice([2, 3])
            c2 = col(c)
            for z in range(n):
                items.append((R(0, z / n, 1, (z + 0.3) / n), c2))
        elif k == "door":
            items.append((R(0.2, 0.18, 0.8, 1), col(c)))
            items.append((R(0.34, 0.32, 0.66, 1), col(c)))

    def box(x, y, w, h, d, sd):
        """Front, one side and the top of a block standing at (x, y = its foot); sd: which side shows."""
        dx, dy = sd * d, -d * 0.62
        f = x + w if sd > 0 else x
        face((f, y - h), (dx, dy), (0, h))
        items.append(([(x, y - h), (x + w, y - h), (x + w + dx, y - h + dy), (x + dx, y - h + dy)], col()))
        face((x, y - h), (w, 0), (0, h))
    span = min(W * 0.8, m * 1.35)
    n = max(3, round(span / (m * 0.26)))
    x = -span / 2
    for row in range(3):                                               # tall things at the back, low blocks in front
        ws = [rng.uniform(0.75, 1.3) for _ in range(n - (row == 2))]
        tot = sum(ws)
        x = -span / 2 * (1 - 0.1 * row) + (row % 2) * span * 0.03
        order = list(range(len(ws)))
        for i in order:
            w = span * (0.94 - 0.06 * row) * ws[i] / tot
            mid = 1 - abs((x + w / 2) / (span / 2))
            h = m * ((0.62, 0.42, 0.22)[row] + 0.16 * mid) * rng.uniform(0.75, 1.15)
            y = m * 0.08 * row + rng.uniform(-0.02, 0.03) * m
            if row == 0 and rng.random() < 0.3:                          # a rainbow arch instead of a block
                r = w * 0.62
                for z in range(3):
                    q = r * (1 - 0.27 * z)
                    items.append((_ell(x + w / 2, y - h * 0.6, q, q, math.pi, 2 * math.pi, 50) + [(x + w / 2 + q, y), (x + w / 2 - q, y)], col()))
            elif row == 0 and rng.random() < 0.35:
                face((x, y - h), (w * 0.9, -w * 0.5 * rng.choice([1, -1])), (0, h))
            else:
                box(x, y, w * 0.86, h, w * rng.uniform(0.2, 0.42), 1 if x + w / 2 > 0 else -1)
            x += w
    xs, ys = [p[0] for q, _ in items for p in q], [p[1] for q, _ in items for p in q]
    k = min(W * 0.88 / (max(xs) - min(xs)), H * 0.86 / (max(ys) - min(ys)))
    ox, oy = W / 2 - k * (max(xs) + min(xs)) / 2, H / 2 - k * (max(ys) + min(ys)) / 2
    for q, c in items:
        doc.add("Blocks", Shape(polygon([(ox + k * a, oy + k * b) for a, b in q]), fill=c, stroke=ink, width=lw, join="round"))
    title = "Painted Wooden Blocks Standing Like a Little City, Bold Hard Edge Color Architecture, Playful Geometric Sculpture Illustration"
    return doc, _out("block_relief", "Painted Block City", title, ["Colorful Block Architecture", "Hard Edge Color Sculpture", "Toy Block City"],
                     "Flat painted blocks with frames, doors and stripes stacked into a small bright building.",
                     ["blocks", "architecture", "hard edge", "colorful", "sculpture", "building", "toy", "pop art", "flat"], cols[:5], base)


STYLES = {"retro_tracks": "Overprinted retro tracks", "arrow_ribbons": "Diagonal arrow ribbons", "glitch_pixels": "Smeared glitch pixels", "fade_shards": "Fading transparent diamonds",
          "edge_layers": "Layered gradient edges", "outline_tiles": "Bold outlined tiles", "leaded_glass": "Thick line color blocks",
          "chevron_quilt": "Chevron quilt", "number_floor": "Floor of numbers", "letter_slices": "Sliced letter poster", "line_panel": "Two color line panel",
          "pop_tiles": "Funky pop tiles", "bold_play": "Electric shape playground", "block_relief": "Painted block city"}
GENERATORS = {k: globals()[k] for k in STYLES}
