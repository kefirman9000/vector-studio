"""A family round the repeating tubes, and more from the same references (own designs, general techniques):
  tube_letters - one letter in chunky outlined tubes, repeated in tight overlapping rows
  tube_maze    - long outlined tubes that wind over the page, with a gradient travelling along them
  tube_weave   - short outlined tubes woven over and under each other
  tube_links   - rows of outlined rings that are linked into chain mail
  tube_trail   - one big sign repeated along a path, copy over copy
  cover_stacks - stacks of booklets with abstract covers on a coloured table, in isometric view
  ribbon_loops - one long ribbon in perfectly regular loops
  pool_day     - a swimming pool from straight above, with floats, swimmers, parasols and palms"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot
from .geoart11 import _steps
from .geoart12 import Kit, _join
from .geoart14 import GLYPH, RIB, TAU, TUBE, WHITE, pen, smooth
from .geoart3 import _rect
from .geoart5 import _off
from .overprint import SC, _union
from .retro3d import seal

TUBES = TUBE + [("#F4511E", "#2A0E3A", "#FFC23A", "#FFF6E8", "#D81E6A"), ("#1E1B4B", "#0C0A24", "#FF5C8A", "#FFFFFF", "#5C7CFF"), ("#C8F04A", "#14281E", "#1FA06A", "#FFFFFF", "#1E6BE0"), ("#F3D9EC", "#3A0F3E", "#B04AE0", "#FFFFFF", "#FF6A4C"), ("#0E7C7B", "#062A30", "#FFB84C", "#FFF8EA", "#E8466A"), ("#FFFFFF", "#121212", "#FFD400", "#FFFFFF", "#FF3D57")]


def _arc(cx, cy, r, a0, a1, r2=None, n=44):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + (r2 or r) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# letters as strokes in a box 1 wide and 1 high (y down)
LETTER = {"A": [[(0.0, 1.0), (0.45, 0.0), (0.9, 1.0)], [(0.2, 0.66), (0.7, 0.66)]], "B": [[(0.05, 1.0), (0.05, 0.0), (0.45, 0.0)] + _arc(0.45, 0.24, 0.24, -90, 90) + [(0.05, 0.48), (0.5, 0.48)] + _arc(0.5, 0.74, 0.26, -90, 90) + [(0.05, 1.0)]], "C": [_arc(0.48, 0.5, 0.45, -48, -312, 0.5)],
          "E": [[(0.8, 0.0), (0.05, 0.0), (0.05, 1.0), (0.8, 1.0)], [(0.05, 0.5), (0.65, 0.5)]], "G": [_arc(0.48, 0.5, 0.45, -48, -350, 0.5) + [(0.92, 0.55), (0.55, 0.55)]], "H": [[(0.05, 0.0), (0.05, 1.0)], [(0.8, 0.0), (0.8, 1.0)], [(0.05, 0.5), (0.8, 0.5)]], "K": [[(0.05, 0.0), (0.05, 1.0)], [(0.8, 0.0), (0.08, 0.55)], [(0.35, 0.36), (0.85, 1.0)]],
          "M": [[(0.0, 1.0), (0.0, 0.0), (0.45, 0.62), (0.9, 0.0), (0.9, 1.0)]], "N": [[(0.0, 1.0), (0.0, 0.0), (0.8, 1.0), (0.8, 0.0)]], "O": [_arc(0.47, 0.5, 0.45, -90, 270, 0.5, 72)], "P": [[(0.05, 1.0), (0.05, 0.0), (0.5, 0.0)] + _arc(0.5, 0.29, 0.29, -90, 90) + [(0.05, 0.58)]],
          "R": [[(0.05, 1.0), (0.05, 0.0), (0.48, 0.0)] + _arc(0.48, 0.27, 0.27, -90, 90) + [(0.05, 0.54)], [(0.42, 0.54), (0.8, 1.0)]], "S": [_arc(0.42, 0.25, 0.36, -25, -270, 0.25) + _arc(0.42, 0.75, 0.38, -90, 155, 0.25)], "U": [[(0.05, 0.0), (0.05, 0.6)] + _arc(0.44, 0.6, 0.39, 180, 0, 0.4) + [(0.83, 0.0)]],
          "W": [[(0.0, 0.0), (0.22, 1.0), (0.47, 0.3), (0.72, 1.0), (0.94, 0.0)]], "X": [[(0.0, 0.0), (0.85, 1.0)], [(0.85, 0.0), (0.0, 1.0)]], "Y": [[(0.0, 0.0), (0.42, 0.5), (0.84, 0.0)], [(0.42, 0.5), (0.42, 1.0)]], "Z": [[(0.05, 0.0), (0.82, 0.0), (0.05, 1.0), (0.85, 1.0)]],
          "2": [_arc(0.42, 0.3, 0.37, 190, 400, 0.3) + [(0.05, 1.0), (0.82, 1.0)]], "3": [_arc(0.4, 0.25, 0.33, 205, 450, 0.25) + _arc(0.4, 0.75, 0.37, -90, 155, 0.25)], "5": [[(0.75, 0.0), (0.16, 0.0), (0.1, 0.44)] + _arc(0.4, 0.68, 0.36, -120, 140, 0.32)], "8": [_arc(0.42, 0.25, 0.31, 90, 450, 0.25, 30), _arc(0.42, 0.75, 0.38, -90, 270, 0.25, 30)],
          "&": [[(0.92, 1.0), (0.22, 0.3)] + _arc(0.4, 0.2, 0.21, 160, 395, 0.2) + [(0.2, 0.55)] + _arc(0.33, 0.76, 0.31, -130, -330, 0.25) + [(0.88, 0.56)]], "?": [_arc(0.4, 0.27, 0.34, 190, 410, 0.27) + [(0.4, 0.66)], [(0.4, 0.96), (0.4, 0.965)]]}
POSTS = set("EFHIKLMNPT14!")                                                   # upright strokes: rows that overlap would join them into ladders
SIGN = {"arrow": [[(0.1, 0.9), (0.85, 0.15)], [(0.25, 0.12), (0.88, 0.12), (0.88, 0.75)]], "heart": [[(0.5 + 0.0295 * 16 * math.sin(t) ** 3, 0.47 - 0.031 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 60 for i in range(61))]],
        "star": [[(0.5 + (0.5 if q % 2 == 0 else 0.22) * math.sin(q * math.pi / 5), 0.52 - (0.5 if q % 2 == 0 else 0.22) * math.cos(q * math.pi / 5)) for q in range(11)]], "plus": [[(0.5, 0.0), (0.5, 1.0)], [(0.0, 0.5), (1.0, 0.5)]], "smile": [_arc(0.5, 0.5, 0.5, -90, 270, None, 72), _arc(0.5, 0.52, 0.28, 20, 160), [(0.34, 0.32), (0.34, 0.4)], [(0.66, 0.32), (0.66, 0.4)]],
        "bolt": [[(0.72, 0.0), (0.18, 0.56), (0.7, 0.5), (0.25, 1.02)]], "spiral": [[(0.5 + (0.07 + 0.43 * i / 90) * math.cos(i * 0.16), 0.5 + (0.07 + 0.43 * i / 90) * math.sin(i * 0.16)) for i in range(91)]], "loop": [smooth([(0.0, 0.7), (0.35, 0.75), (0.68, 0.42), (0.5, 0.12), (0.3, 0.42), (0.6, 0.78), (1.0, 0.7)], False, 12)]}


def _colors(rng, sets):
    from . import params
    import random
    first = rng.choice(sets)
    cs = params.get().color_seed
    return random.Random(cs).choice(sets) if cs else first


def _tube(doc, k, layer, P, w, lw, d, cols, lit=None, page=None, closed=False):
    """One sign (a list of strokes): coloured side, outline, face, and a gradient if lit: (angle, colours)."""
    ink, side, face = cols
    U = k.U * SC
    body = _union([r for s in P for r in pen(k, s, w, closed)])
    if d != (0, 0):
        n = max(3, int(math.hypot(*d) / (w * 0.09)))
        sweep = _union([[(int(u + d[0] * U * q / n), int(v + d[1] * U * q / n)) for u, v in z] for q in range(n + 1) for z in body])
        k.put(_off(sweep, lw * k.U / 2, pc.JT_ROUND), ink)
        k.put(sweep, side)
    k.put(_off(body, lw * k.U / 2, pc.JT_ROUND), ink)
    k.put(body, face)
    if lit:
        a, ramp = lit
        inner = _clip(body, page, AND) if page else body
        if inner and sum(abs(pc.Area(r)) for r in inner) > (w * U) ** 2 * 0.2:
            xs, ys = [x / SC for r in inner for x, _ in r], [y / SC for r in inner for _, y in r]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            R = (abs(math.cos(a)) * (max(xs) - min(xs)) + abs(math.sin(a)) * (max(ys) - min(ys))) / 2
            _grad(doc, layer, inner, (cx - R * math.cos(a), cy - R * math.sin(a)), (cx + R * math.cos(a), cy + R * math.sin(a)), ramp)
    return body


def _shape_in(kind, u, v):
    """Is a point (about -1 to 1) inside a simple sign? For the lit part of a pattern."""
    if kind == "heart":
        x, y = u * 1.25, -v * 1.2 + 0.12
        return (x * x + y * y - 1) ** 3 - x * x * y ** 3 < 0
    if kind == "disc":
        return u * u + v * v < 0.62
    if kind == "ring":
        return 0.28 < u * u + v * v < 0.75
    if kind == "waves":
        return abs((v - 0.32 * math.sin(u * 4)) % 0.9 - 0.45) < 0.16
    if kind == "zig":
        return abs((v * 1.4 + abs((u * 2) % 2 - 1)) % 1.2 - 0.6) < 0.2
    return abs(u) + abs(v) < 0.8                                              # diamond


def _pick_lit(rng, nx, ny):
    how = rng.choice(["diagonal", "diagonal", "steps", "heart", "disc", "ring", "waves", "zig", "diamond", "cross"])
    a, b, e = rng.randrange(6), rng.choice([1, -1]), max(5, min(nx, ny))
    asp = nx / ny

    def f(i, j):
        if how == "diagonal":
            return (i - b * j - a) % e == 0
        if how == "steps":
            return (i - b * j - a) % 5 < 2
        u, v = (2 * i - nx + 1) / (nx - 1), (2 * j - ny + 1) / (ny - 1)
        if how == "cross":
            return abs(abs(u) * asp - abs(v)) < 1.6 / ny if asp >= 1 else abs(abs(u) - abs(v) / asp) < 1.6 / nx
        return _shape_in(how, u * max(1, asp), v * max(1, 1 / asp))
    return f, how


# ---------------------------------------------------------------- letters
def tube_letters(rng, W, H, pal=None):
    bg, ink, side, face, glow = _colors(rng, TUBES)
    ch = rng.choice(list(LETTER))
    g = LETTER[ch]
    doc = Doc(W, H, bg)
    doc.layer("Letters")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Letters", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    n = rng.choice([3, 4, 5, 6, 7])
    sh = 0.9 / n                                                              # height of a letter; rows and columns lie closer than that
    wide = max(x for s in g for x, _ in s)
    px, py = sh * (wide + rng.choice([0.34, 0.42])), sh * rng.choice([0.8, 0.95, 1.18])
    if ch in POSTS:
        py = sh * 1.3
    framed = rng.random() < 0.55
    nx, ny = (max(2, round((X - 0.16 - sh) / px) + 1), max(2, round((Y - 0.16 - sh) / py) + 1)) if framed else (int(X / px) + 3, int(Y / py) + 3)
    ox, oy = ((X - (nx - 1) * px - sh * wide) / 2, (Y - (ny - 1) * py - sh) / 2) if framed else (-px * 0.7, -py * 0.7)
    w = sh * rng.choice([0.19, 0.22, 0.25])
    lw = sh * 0.055
    d = (sh * rng.choice([0.1, 0.13, -0.1]), sh * 0.11)
    lit, how = _pick_lit(rng, nx, ny)
    slant = rng.choice([0, 0, -0.16])
    ang = rng.choice([math.pi / 2, math.pi / 4, 0])
    ramp = _steps([mix(face, glow, 0.12), glow, mix(glow, ink, 0.45)], 60)
    brick = 0.5 if rng.random() < 0.3 else 0
    for j in range(ny):
        for i in range(nx + (1 if brick and not framed else 0)):
            x0, y0 = ox + (i - (brick if j % 2 else 0) * (0 if framed else 1)) * px, oy + j * py
            P = [[(x0 + (x + slant * (y - 0.5)) * sh, y0 + y * sh) for x, y in s] for s in g]
            _tube(doc, k, "Letters", P, w, lw, d, (ink, side, face), (ang, ramp) if lit(i, j) else None, page)
    kind = "Number" if ch.isdigit() else "Letter" if ch.isalpha() else "Sign"
    name = {"&": "Ampersand", "?": "Question Mark"}.get(ch, ch)
    title = f"{kind if ch not in '&?' else ''} {name} Repeating In Chunky 3D Tubes, Bold Outlined Typography Pattern With Gradient Accents, Retro Print Style Background".strip()
    return doc, _out("tube_letters", f"{kind if ch not in '&?' else ''} {name} Pattern".strip(), title, [f"Repeating {name if ch in '&?' else kind + ' ' + ch}", "3D Tube Typography", "Bold Alphabet Pattern"], "One letter built from thick outlined tubes repeats in tight rows; some copies glow with a gradient.",
                     ["typography", "letter", f"letter {ch.lower()}" if ch.isalpha() else name.lower(), "alphabet", "3d", "outline", "repeat", "retro", "poster", "lettering"], [ink, side, glow, face], bg)


# ---------------------------------------------------------------- long winding tubes
def tube_maze(rng, W, H, pal=None):
    bg, ink, side, face, glow = _colors(rng, TUBES)
    doc = Doc(W, H, bg)
    doc.layer("Tubes")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Tubes", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    form = rng.choice(["snakes", "blocks", "blocks", "spiral", "tour", "tour", "tour"])
    paths = []
    st = 1.0 / rng.choice([7, 8, 10, 12])                                     # distance from tube to tube
    if form == "snake":                                                       # one tube, back and forth
        n = round((Y - 0.14) / st)
        y0 = (Y - (n - 1) * st) / 2
        x0, x1 = 0.07 + st * 0.7, X - 0.07 - st * 0.7
        P = []
        for j in range(n):
            a, b = (x0, x1) if j % 2 == 0 else (x1, x0)
            y = y0 + j * st
            P += [(a, y), (b, y)]
            if j < n - 1:
                P += _arc(b, y + st / 2, st / 2, -90, 90 if j % 2 == 0 else -270, None, 14)
        paths = [P]
    elif form == "snakes":                                                    # nested waves, tube beside tube
        L = rng.choice([5, 7, 9]) * st
        a = rng.uniform(0.6, 0.95) * L / TAU
        for i in range(-3, int(Y / st) + 4):
            P = []
            x = -0.1
            while x < X + 0.1:
                P.append((x, i * st + a * math.sin(TAU * x / L)))
                x += L / 40
            paths.append(P)
        st *= 0.72
    elif form == "blocks":                                                    # tiles of nested U shapes, turned at random
        n = rng.choice([2, 3])
        T = 1.0 / n
        q = rng.choice([3, 4])
        st = T / (2 * q)
        for j in range(int(math.ceil(Y / T - 0.01))):
            for i in range(int(math.ceil(X / T - 0.01))):
                r = rng.randrange(4)
                cx, cy = (i + 0.5) * T + (X - math.ceil(X / T - 0.01) * T) / 2, (j + 0.5) * T + (Y - math.ceil(Y / T - 0.01) * T) / 2
                for z in range(q):
                    e = (z + 0.5) * st
                    U = [(-e, T / 2 - st * 0.42), (-e, 0)] + _arc(0, 0, e, 180, 360) + [(e, T / 2 - st * 0.42)]
                    paths.append([(cx + x, cy + y) for x, y in _rot(U, r * math.pi / 2)])
    elif form == "spiral":                                                    # two arms wound into each other
        R = math.hypot(X, Y) / 2 + st
        for arm in range(2):
            P, t = [], 0.6
            while True:
                r = 2 * st * (t + arm * math.pi) / TAU
                if r > R + st:
                    break
                P.append((X / 2 + r * math.cos(t + 0 * arm), Y / 2 + r * math.sin(t)) if arm == 0 else (X / 2 + r * math.cos(t), Y / 2 + r * math.sin(t)))
                t += 0.1 if r > 0.1 else 0.18
            paths.append(P)
    else:                                                                     # a closed walk through every cell of a grid, with round corners
        n = rng.choice([4, 5, 6])
        gx, gy = max(2, round((X - 0.1) * n)), max(2, round((Y - 0.1) * n))
        parent, tree = {}, set()
        cells = [(i, j) for i in range(gx) for j in range(gy)]
        seen, stack = {(0, 0)}, [(0, 0)]
        while stack:
            c = stack[rng.choice([-1, -1, rng.randrange(len(stack))])]
            nb = [(c[0] + dx, c[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (c[0] + dx, c[1] + dy) not in seen and 0 <= c[0] + dx < gx and 0 <= c[1] + dy < gy]
            if not nb:
                stack.remove(c)
                continue
            q = rng.choice(nb)
            seen.add(q)
            stack.append(q)
            tree.add((c, q))
            tree.add((q, c))
        del parent, cells
        # walk round the tree on the grid of half cells: always keep the wall to the right
        u, v, path = 0, 0, []
        dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        cell = lambda a, b: (a // 2, b // 2)

        def ok(a, b, d):
            p, q = a + dirs[d][0], b + dirs[d][1]
            if not (0 <= p < 2 * gx and 0 <= q < 2 * gy):
                return False
            if cell(a, b) == cell(p, q):                                      # inside one cell the step is free unless a branch of the tree runs through it
                c = cell(a, b)
                if dirs[d][0]:
                    o = (c[0], c[1] + (1 if b % 2 else -1))
                else:
                    o = (c[0] + (1 if a % 2 else -1), c[1])
                return (c, o) not in tree
            return (cell(a, b), cell(p, q)) in tree
        prev = None
        while True:
            path.append((u, v))
            nxt = next(((u + dirs[d][0], v + dirs[d][1]) for d in range(4) if ok(u, v, d) and (u + dirs[d][0], v + dirs[d][1]) != prev and ((u + dirs[d][0], v + dirs[d][1]) not in path[1:] or len(path) >= 4 * gx * gy)), None)
            prev = (u, v)
            if nxt is None or nxt == path[0] or len(path) > 4 * gx * gy:
                break
            u, v = nxt
        st = min((X - 0.1) / (2 * gx), (Y - 0.1) / (2 * gy))
        Q = [(X / 2 + (a - gx + 0.5) * st, Y / 2 + (b - gy + 0.5) * st) for a, b in path]
        P = []
        for i in range(len(Q)):
            a, b, c = Q[i - 1], Q[i], Q[(i + 1) % len(Q)]
            if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 1e-9:
                p, q = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), ((c[0] + b[0]) / 2, (c[1] + b[1]) / 2)
                P += [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * (b[0] * 0.92 + (p[0] + q[0]) * 0.04) + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * (b[1] * 0.92 + (p[1] + q[1]) * 0.04) + t * t * q[1]) for t in (z / 8 for z in range(9))]
            else:
                P.append(b)
        paths = [P + [P[0]]]
    w = st * rng.choice([0.52, 0.6, 0.66])
    lw = st * 0.1
    d = (st * 0.16, st * 0.2)
    # sides and outlines of everything first, so no tube covers its neighbour's face
    U = k.U * SC
    body = _union([r for P in paths for r in pen(k, P, w)])
    sweep = _union([[(int(u + d[0] * U * q / 6), int(v + d[1] * U * q / 6)) for u, v in z] for q in range(7) for z in body])
    k.put(_off(sweep, lw * m / 2, pc.JT_ROUND), ink)
    k.put(sweep, side)
    k.put(_off(body, lw * m / 2, pc.JT_ROUND), ink)
    k.put(body, face)
    # light that runs along the tubes
    glow2 = side if luminance(side) > 0.06 else mix(glow, WHITE, 0.4)
    ramp = _steps([face, mix(face, glow, 0.5), glow, mix(glow, ink, 0.4), glow, mix(face, glow2, 0.6), face], 320)
    for z, P in enumerate(paths):
        L = [0.0]
        for a, b in zip(P, P[1:]):
            L.append(L[-1] + math.dist(a, b))
        if len(paths) > 2 and (z + rng.randrange(2)) % 3:
            continue
        spans = max(1, round(L[-1] / 5.5)) if len(paths) <= 2 else 1
        for s in range(spans):
            long_ = min(L[-1] * (0.55 / spans if len(paths) <= 2 else 1.0), 2.6 if len(paths) <= 2 else 9)
            s0 = L[-1] * (s + rng.uniform(0.1, 0.4)) / spans if len(paths) <= 2 else 0
            N = max(320, int(long_ / (w * 0.06)))
            j = 0
            pts = []
            for q in range(N + 1):
                g = s0 + long_ * q / N
                if g > L[-1]:
                    break
                while j < len(P) - 2 and L[j + 1] < g:
                    j += 1
                f = (g - L[j]) / max(1e-9, L[j + 1] - L[j])
                pts.append((P[j][0] + (P[j + 1][0] - P[j][0]) * f, P[j][1] + (P[j + 1][1] - P[j][1]) * f))
            B, last = [], None
            for q in range(len(pts) - 1):                                     # runs of one colour, each a short piece of the tube
                c = ramp[min(319, int(319 * q / max(1, N)))]
                if c != last and B:
                    k.put(_clip(pen(k, B + [pts[min(len(pts) - 1, q + 1)]], w * 1.02, False, False), body, AND), last)
                    B = [pts[q]]
                last = c
                B.append(pts[q])
            if len(B) > 1:
                k.put(_clip(pen(k, B, w * 1.02, False, False), body, AND), last)
    title = {"snake": "One Long 3D Tube Winding Back And Forth", "snakes": "Nested Wavy 3D Tubes", "blocks": "Nested U Shaped 3D Tubes In Blocks", "spiral": "Two 3D Tubes Wound Into A Giant Spiral", "tour": "Endless 3D Tube Maze In One Single Line"}[form]
    full = f"{title}, Bold Outlines And Flowing Gradient Light, Retro Two Color Print Look, Playful Geometric Background"
    return doc, _out("tube_maze", "Winding Tubes", full, ["Winding 3D Tubes", "Tube Maze Pattern", "Endless Tube Line"], "Long outlined tubes wind over the page while a gradient travels along them.",
                     ["tubes", "maze", "labyrinth", "3d", "outline", "line", "gradient", "retro", "pipes", "endless"], [ink, side, glow, face], bg)


# ---------------------------------------------------------------- woven
def tube_weave(rng, W, H, pal=None):
    bg, ink, side, face, glow = _colors(rng, TUBES)
    doc = Doc(W, H, bg)
    doc.layer("Weave")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Weave", ink)
    X, Y = W / m, H / m
    n = rng.choice([5, 6, 8, 10])
    st = 1.0 / n
    turn = rng.choice([0, math.pi / 4])
    k.frame(W / 2, H / 2, m, page)
    R = int(math.hypot(X, Y) / 2 / st) + 2 if turn else 0
    ax, ay = (R, R) if turn else (int(X / 2 / st) + 2, int(Y / 2 / st) + 2)
    w = st * rng.choice([0.6, 0.68, 0.76])
    lw = st * 0.07
    reach = st * 0.86
    rot = lambda pts: _rot(pts, turn)
    lit, how = _pick_lit(rng, 2 * ax + 1, 2 * ay + 1)
    two = rng.random() < 0.5                                                  # second direction in the side colour
    cells = [(i, j) for j in range(-ay, ay + 1) for i in range(-ax, ax + 1)]
    faces = {}
    for i, j in cells:                                                        # whole pieces first, their ends will be covered
        flat = (i + j) % 2 == 0
        x, y = i * st, j * st
        a, b = ((x - reach, y), (x + reach, y)) if flat else ((x, y - reach), (x, y + reach))
        c = face if flat or not two else side
        if lit(i + ax, j + ay):
            c = glow
        faces[i, j] = (flat, c)
        P = rot([a, b])
        k.put(pen(k, P, w + lw), ink)
        k.put(pen(k, P, w - lw), c)
    for (i, j), (flat, c) in faces.items():                                   # then the middles, which lie on top
        x, y = i * st, j * st
        h = st / 2 + (st - w) / 2 + lw * 0.2
        rc = lambda q, e: k.poly(rot(_rect(x - q, y - e, x + q, y + e) if flat else _rect(x - e, y - q, x + e, y + q)))
        k.put(rc(h, (w + lw) / 2), ink)
        N = 14
        for q in range(N):                                                    # darker where it dives under its neighbours
            f = 1 - q / N
            t = (q / (N - 1)) ** 0.8
            k.put(rc(h * f if q else h, (w - lw) / 2), mix(mix(c, ink if c != face else glow, 0.5 if c != face else 0.55), c, t))
    title = f"Woven 3D Tubes Going Over And Under, Bold Outlined Basket Weave{' On The Diagonal' if turn else ''}, Retro Geometric Pattern Background"
    return doc, _out("tube_weave", "Outlined Tube Weave", title, ["Woven 3D Tubes", "Bold Basket Weave", "Outlined Weave Pattern"], "Short round tubes with thick outlines pass over and under each other like a woven mat.",
                     ["weave", "woven", "basket", "tubes", "3d", "outline", "interlaced", "retro", "textile"], [ink, side, glow, face], bg)


# ---------------------------------------------------------------- linked rings
def tube_links(rng, W, H, pal=None):
    bg, ink, side, face, glow = _colors(rng, TUBES)
    doc = Doc(W, H, bg)
    doc.layer("Rings")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Rings", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    n = rng.choice([3, 4, 5, 6])
    st = 1.0 / n
    r = st * 0.565                                                            # rings reach into their neighbours, but not as far as the middle of a cell
    w = st * rng.choice([0.115, 0.135, 0.155])
    lw = st * 0.03
    nx, ny = int(X / st) + 3, int(Y / st) + 3
    ox, oy = X / 2 - (nx - 1) * st / 2, Y / 2 - (ny - 1) * st / 2
    base = _ell(0, 0, r, r, n=120)[:-1]
    lit, how = _pick_lit(rng, nx, ny)
    ang = rng.choice([math.pi / 4, math.pi / 2])
    r1, r2 = _steps([mix(face, glow, 0.25), glow, mix(glow, ink, 0.4)], 60), _steps([mix(side, WHITE, 0.35), side, mix(side, ink, 0.35)], 60)
    col, O, I = {}, {}, {}
    for j in range(ny):
        for i in range(nx):
            body = pen(k, [(ox + i * st + x, oy + j * st + y) for x, y in base], w, True)
            O[i, j], I[i, j] = _off(body, lw * m / 2, pc.JT_ROUND), _off(body, -lw * m / 2)
            col[i, j] = r1 if lit(i, j) else r2 if (i * 2 + j) % 5 == 3 else None

    def ring(i, j, A):
        P = _clip(O[i, j], A, AND)
        if P:
            _put(doc, "Rings", P, ink)
        P = _clip(I[i, j], A, AND)
        if not P:
            return
        if col[i, j] is None:
            _put(doc, "Rings", P, face)
        else:
            x, y, e = (ox + i * st) * m, (oy + j * st) * m, r * m
            _grad(doc, "Rings", P, (x - e * math.cos(ang), y - e * math.sin(ang)), (x + e * math.cos(ang), y + e * math.sin(ang)), col[i, j])
    sh = _union([[(int(u + 0.05 * st * m * SC), int(v + 0.08 * st * m * SC)) for u, v in z] for o in O.values() for z in o])
    k.put(sh, mix(bg, ink, 0.4))
    for j in range(ny):
        for i in range(nx):
            ring(i, j, page)
    # neighbours cross twice; at one of the two crossings the lower ring goes over the upper one
    half = st / 2
    reach = math.sqrt(r * r - half * half)
    for j in range(ny):
        for i in range(nx):
            for dx, dy, px, py in ((1, 0, half, reach), (0, 1, reach, half)):
                if i + dx < nx and j + dy < ny:
                    x, y = ox + i * st + px, oy + j * st + py
                    A = _clip(_clip(k.ell(x, y, st * 0.2), O[i + dx, j + dy], AND), page, AND)
                    if A:
                        ring(i, j, A)
    name = "Rings"
    title = f"Interlocking 3D {name} Linked Like Chain Mail, Thick Outlines And Gradient Accents, Connection Concept, Retro Geometric Pattern Background"
    return doc, _out("tube_links", "Interlocking Rings", title, [f"Interlocking 3D {name}", "Chain Link Pattern", "Linked Rings Background"], f"Outlined {name.lower()} are linked over and under in all directions.",
                     ["rings", "chain", "interlocking", "linked", "connection", "3d", "outline", "retro", "network"], [ink, side, glow, face], bg)


# ---------------------------------------------------------------- one sign, copy over copy
def tube_trail(rng, W, H, pal=None):
    bg, ink, side, face, glow = _colors(rng, TUBES)
    doc = Doc(W, H, bg)
    doc.layer("Trail")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Trail", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    pool = {**SIGN, **{c: LETTER[c] for c in "SZNKRAGMW&?"}, **{q: GLYPH[q] for q in ("arch", "wave", "bolt")}}
    name = rng.choice(list(SIGN) * 2 + list("SZNKRAGMW&?"))
    g = pool[name]
    s = rng.uniform(0.34, 0.5)
    n = rng.choice([14, 18, 24])
    how = rng.choice(["line", "arc", "wave", "arc"])
    wide = max(x for q in g for x, _ in q)
    gx, gy = X - s * wide - 0.16, Y - s - 0.16
    d0 = rng.choice([1, -1])
    ramp = _steps([glow, mix(glow, face, 0.55), face], max(3, n // 2))
    w, lw = s * (rng.choice([0.17, 0.2, 0.23]) if name not in ("spiral", "smile") else 0.1), s * (0.03 if name not in ("spiral", "smile") else 0.018)
    for q in range(n):
        t = q / (n - 1)
        f = 1.0
        if how == "line":
            x, y = 0.08 + gx * t, 0.08 + gy * (t if d0 > 0 else 1 - t)
        elif how == "arc":
            x, y = 0.08 + gx * t, 0.08 + gy * (0.5 + d0 * 0.5 * math.cos(math.pi * 2 * t))
        elif how == "wave":
            x, y = 0.08 + gx * t, 0.08 + gy * (0.5 + 0.42 * math.sin(TAU * 1.25 * t + d0))
        else:
            f = 0.35 + 0.95 * t ** 1.4
            x, y = X * 0.5 - s * wide * f / 2 + (X * 0.32) * math.cos(TAU * 0.8 * t + 2.2) * (1 - t * 0.9), Y * 0.5 - s * f / 2 + Y * 0.3 * math.sin(TAU * 0.8 * t + 2.2) * (1 - t * 0.9)
        P = [[(x + a * s * f, y + b * s * f) for a, b in z] for z in g]
        c = ramp[q] if q < len(ramp) else face
        last = q == n - 1
        _tube(doc, k, "Trail", P, w * f, lw * max(0.6, f), (s * 0.06, s * 0.08) if last else (0, 0), (ink, side, c if not last else face), (math.pi / 3, _steps([WHITE if luminance(face) > 0.5 else face, glow, mix(glow, ink, 0.4)], 30)) if last else None, page)
    label = {"loop": "Loop", "bolt": "Lightning Bolt", "smile": "Smiley Face", "plus": "Plus Sign", "&": "Ampersand", "?": "Question Mark", "arrow": "Arrow", "heart": "Heart", "star": "Star", "spiral": "Spiral"}.get(name, f"Letter {name}")
    title = f"{label} Leaving A Trail Of Copies, Chunky Outlined 3D Tube, Bold Retro Motion Effect Poster Background"
    return doc, _out("tube_trail", f"{label} Trail", title, [f"{label} Echo Trail", f"3D {label} Motion", "Repeated Outline Effect"], f"A big {label.lower()} moves over the page and leaves every step of its way behind.",
                     ["motion", "echo", "trail", "repeat", label.lower(), "3d", "outline", "retro", "poster", "dynamic"], [ink, side, glow, face], bg)


# ---------------------------------------------------------------- booklets
TABLE = [("#2F8FC4", ["#E23D62", "#F0861E", "#9A98D8", "#14161C", "#F4D03F", "#1FA083"]), ("#F2A900", ["#1D3557", "#E4572E", "#17BEBB", "#FFFFFF", "#76297E", "#111111"]), ("#EF6F6C", ["#2E294E", "#F7C548", "#1B998B", "#FFFFFF", "#465775", "#F4F1DE"]), ("#1B998B", ["#F46036", "#2E294E", "#FFD23F", "#EE4266", "#C5D86D", "#FFFFFF"]),
         ("#C9B6E4", ["#FF4D6D", "#1D2671", "#FFB703", "#219EBC", "#111111", "#FB8500"]), ("#20232E", ["#FF5964", "#35A7FF", "#FFE74C", "#6BF178", "#FFFFFF", "#B388EB"])]


def cover_stacks(rng, W, H, pal=None):
    ground, cols = _colors(rng, TABLE)
    doc = Doc(W, H, ground)
    doc.layer("Table")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Table", "#111111")
    k.frame(W / 2, H / 2, m, page)
    X, Y = W / m, H / m
    ink = "#121318"
    a = rng.choice([math.radians(30), math.radians(24)])
    ux, uy = (math.cos(a), math.sin(a)), (-math.cos(a), math.sin(a))
    S = rng.choice([0.26, 0.32, 0.42])                                        # short side of a booklet
    L = S * 1.4
    gap = S * rng.choice([0.22, 0.34])
    iso = lambda u, v, z=0.0: (u * ux[0] + v * uy[0], u * ux[1] + v * uy[1] - z)
    sheet = "#F6F5F1"
    motif = rng.choice(["cuts", "circles", "stripes", "mixed", "mixed", "mixed"])

    def cover(u0, v0, z, r):
        """An abstract cover: a white sheet, a frame and flat shapes, drawn in the plane of the booklet."""
        F = lambda pts: k.poly([iso(u0 + x * S, v0 + y * L, z) for x, y in pts])
        k.put(F(_rect(0, 0, 1, 1)), sheet)
        q = r.choice(["cuts", "circles", "stripes", "hills", "grid"]) if motif == "mixed" else motif
        A = F(_rect(0.08, 0.13, 0.92, 0.93))
        c = r.sample(cols, 5)
        lw = 0.016 * S
        if q == "cuts":
            k.put(A, sheet)
            cells = [_rect(0.08, 0.13, 0.92, 0.93)]
            lines = []
            t0 = r.uniform(0.5, 0.9) * r.choice([-1, 1])
            for i in range(6):
                area = lambda p: abs(sum(e[0] * f[1] - f[0] * e[1] for e, f in zip(p, p[1:] + p[:1])))
                cells.sort(key=area, reverse=True)
                p = cells.pop(0)
                cx, cy = sum(e[0] for e in p) / len(p) + r.uniform(-0.06, 0.06), sum(e[1] for e in p) / len(p) + r.uniform(-0.06, 0.06)
                t = t0 if i % 2 else t0 + 1.35
                nx, ny = -math.sin(t), math.cos(t)
                d = [(e[0] - cx) * nx + (e[1] - cy) * ny for e in p]
                P, Q = [], []
                for z_ in range(len(p)):
                    e, f, de, df = p[z_], p[(z_ + 1) % len(p)], d[z_], d[(z_ + 1) % len(p)]
                    (P if de >= 0 else Q).append(e)
                    if de * df < 0:
                        s = de / (de - df)
                        s = (e[0] + (f[0] - e[0]) * s, e[1] + (f[1] - e[1]) * s)
                        P.append(s)
                        Q.append(s)
                cells += [P, Q]
            for i, p in enumerate(cells):
                k.put(F(p), c[i] if i < 4 else sheet)
                lines += pen(k, [iso(u0 + x * S, v0 + y * L, z) for x, y in p], lw * 1.6, True, False)
            k.put(_union(lines), ink)
        elif q == "circles":
            k.put(A, c[0])
            for i in range(3):
                x, y, R = r.uniform(0.25, 0.75), 0.3 + i * 0.23, r.uniform(0.16, 0.3)
                O = _clip(F([(x + R * math.cos(t), y + R / 1.4 * math.sin(t)) for t in (TAU * z_ / 60 for z_ in range(60))]), A, AND)
                k.put(O, c[1 + i])
                k.put(_clip(O, F(_rect(-1, y, 2, 2)), AND), mix(c[1 + i], ink, 0.25) if r.random() < 0.5 else c[4])
        elif q == "stripes":
            k.put(A, c[0])
            n = r.choice([5, 7, 9])
            for i in range(n):
                y0 = 0.13 + 0.8 * i / n
                k.put(_clip(F([(-0.1, y0 + 0.12), (1.1, y0 - 0.12), (1.1, y0 - 0.12 + 0.4 / n), (-0.1, y0 + 0.12 + 0.4 / n)]), A, AND), c[1 + i % 3])
        elif q == "hills":
            k.put(A, c[0])
            k.put(_clip(F([(0.62 + 0.17 * math.cos(t), 0.36 + 0.121 * math.sin(t)) for t in (TAU * z_ / 60 for z_ in range(60))]), A, AND), c[1])
            for i in range(3):
                k.put(_clip(F([(x / 20, 0.56 + i * 0.13 + 0.06 * math.sin(x / 20 * 6 + i * 2)) for x in range(21)] + [(1, 1), (0, 1)]), A, AND), c[2 + i])
        else:
            for i in range(3):
                for j in range(4):
                    x0, y0, w_, h_ = 0.08 + i * 0.28, 0.13 + j * 0.2, 0.28, 0.2
                    k.put(F(_rect(x0, y0, x0 + w_, y0 + h_)), c[(i + j * 2) % 5])
                    t = r.choice(["tri", "disc", "quarter", "no"])
                    e = c[(i + j * 2 + 2) % 5]
                    if t == "tri":
                        k.put(F([(x0, y0), (x0 + w_, y0 + h_), (x0, y0 + h_)]), e)
                    elif t == "disc":
                        k.put(F([(x0 + w_ / 2 + w_ * 0.36 * math.cos(b), y0 + h_ / 2 + h_ * 0.36 * math.sin(b)) for b in (TAU * z_ / 40 for z_ in range(40))]), e)
                    elif t == "quarter":
                        k.put(F([(x0, y0)] + [(x0 + w_ * math.cos(b), y0 + h_ * math.sin(b)) for b in (math.pi / 2 * z_ / 20 for z_ in range(21))]), e)
        for i, w_ in enumerate((0.3, 0.17)):                                  # a line or two where a title would be
            k.put(F(_rect(0.08, 0.055 + i * 0.027, 0.08 + w_, 0.068 + i * 0.027)), ink)

    import random
    Pu, Pv = S + gap, L + gap
    R = math.hypot(X, Y) / 2 + L
    nu, nv = int(R / Pu) + 2, int(R / Pv) + 2
    todo = []
    for i in range(-nu, nu + 1):
        for j in range(-nv, nv + 1):
            u, v = i * Pu, j * Pv + (Pv / 2 if i % 2 else 0)
            x, y = iso(u + S / 2, v + L / 2)
            if abs(x) < X / 2 + L and abs(y) < Y / 2 + L:
                todo.append((u + v, u, v, rng.randrange(10 ** 9)))
    todo.sort()
    skip = rng.choice([0.0, 0.0, 0.12])
    todo = [t for t in todo if rng.random() >= skip]
    high = {t[3]: random.Random(t[3]).choice([1, 1, 2, 4, 7, 10]) for t in todo}
    th = S * 0.028
    for _, u, v, sd in todo:                                                  # soft shadows first
        h = high[sd] * th
        for q in range(6):
            e = (6 - q) * S * 0.013
            p = [iso(u - e + h * 0.3, v - e), iso(u + S + e + h * 0.9, v - e), iso(u + S + e + h * 0.9, v + L + e + h * 0.5), iso(u - e + h * 0.3, v + L + e + h * 0.5)]
            k.put(_off(k.poly(p), S * 0.012 * m, pc.JT_ROUND), mix(ground, ink, 0.05 * (q + 1)))
    for _, u, v, sd in todo:
        r = random.Random(sd)
        z = 0.0
        for q in range(high[sd]):
            du, dv = (r.uniform(-0.012, 0.012) * S, r.uniform(-0.012, 0.012) * S) if q else (0, 0)
            a0, a1, b0, b1 = u + du, u + S + du, v + dv, v + L + dv
            k.put(k.poly([iso(a0, b1, z), iso(a1, b1, z), iso(a1, b1, z + th), iso(a0, b1, z + th)]), mix(sheet, ink, 0.12 if q % 2 else 0.2))
            k.put(k.poly([iso(a1, b0, z), iso(a1, b1, z), iso(a1, b1, z + th), iso(a1, b0, z + th)]), mix(sheet, mix(ground, ink, 0.5), 0.5 if q % 2 else 0.6))
            z += th
            if q == high[sd] - 1:
                cover(a0, b0, z, r)
    title = "Stacks Of Booklets With Abstract Geometric Covers On A Colored Table, Isometric Flat Lay, Modern Print Design And Publishing Background"
    return doc, _out("cover_stacks", "Abstract Booklet Stacks", title, ["Isometric Booklet Stacks", "Abstract Cover Designs", "Printed Magazines Flat Lay"], "Booklets with bold abstract covers lie in neat stacks on a coloured table, seen at an angle.",
                     ["booklet", "magazine", "cover", "stack", "print", "publishing", "isometric", "brochure", "catalog", "design studio", "poster"], cols, ground)


# ---------------------------------------------------------------- ribbons in perfect loops
def ribbon_loops(rng, W, H, pal=None):
    bg, front, back = _colors(rng, RIB)
    doc = Doc(W, H, bg)
    doc.layer("Shadow")
    doc.layer("Ribbon")
    page = _page(W, H)
    m = min(W, H)
    X, Y = W / m, H / m
    dark = luminance(bg) < 0.2
    form = rng.choice(["rosette", "rosette", "coil"])
    N = 1500
    C = []
    if form == "rosette":
        p = rng.choice([5, 6, 7, 8, 9])
        e = rng.uniform(1.0, 1.5)
        R = 0.415 / (1 + e)
        for i in range(N):
            t = TAU * i / N
            C.append((X / 2 + R * (math.cos(t) + e * math.cos((p - 1) * t)), Y / 2 + R * (math.sin(t) - e * math.sin((p - 1) * t))))
        turns = p
    elif form == "star":
        p, q = rng.choice([(5, 2), (7, 3), (8, 3), (9, 4)])
        for i in range(N):
            t = TAU * q * i / N
            r = 0.27 + 0.13 * math.cos(p * t / q)
            C.append((X / 2 + r * math.cos(t), Y / 2 + r * math.sin(t)))
        turns = p
    elif form == "lissajous":
        a, b = rng.choice([(3, 2), (4, 3), (5, 4), (5, 3)])
        for i in range(N):
            t = TAU * i / N
            C.append((X / 2 + (X / 2 - 0.12) * math.sin(a * t + 0.6), Y / 2 + (Y / 2 - 0.12) * math.sin(b * t)))
        turns = a + b
    else:                                                                     # a coil that runs across the page
        n = max(5, round(X * 5))
        N = 260 * n
        for i in range(N):
            t = i / N
            C.append((-0.15 + (X + 0.3) * t + 0.17 * math.cos(TAU * n * t), Y / 2 + 0.29 * math.sin(TAU * n * t) + 0.05 * math.sin(TAU * t * 1.5)))
        turns = n
    w0 = {"rosette": 0.085, "star": 0.075, "lissajous": 0.08, "coil": 0.09}[form] * rng.uniform(0.85, 1.2)
    f0 = rng.uniform(0, TAU)
    lag = rng.choice([0, 0, 1, 2])
    n = len(C)
    E = []
    for i, (x, y) in enumerate(C):
        f = f0 + lag * TAU * i / n * (1 if form != "coil" else 0)
        E.append((x - w0 / 2 * math.cos(f), y - w0 / 2 * math.sin(f), x + w0 / 2 * math.cos(f), y + w0 / 2 * math.sin(f), f))
    c = pc.Pyclipper()
    rs = []
    last = n if form != "coil" else n - 6
    for i in range(0, last, 3):
        a, b = E[i], E[(i + 4) % n]
        r = [(int(u * m * SC), int(v * m * SC)) for u, v in ((a[0], a[1]), (b[0], b[1]), (b[2], b[3]), (a[2], a[3]))]
        if pc.Area(r):
            rs.append(r if pc.Orientation(r) else r[::-1])
    c.AddPaths(rs, pc.PT_SUBJECT, True)
    S = c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)
    tint = mix(bg, "#2A1A50" if not dark else "#000000", 0.9)
    for q in range(9):
        P = _off([[(int(u - 0.016 * m * SC), int(v + 0.026 * m * SC)) for u, v in r] for r in S], (0.018 - q * 0.003) * m, pc.JT_ROUND)
        _put(doc, "Shadow", _clip(P, page, AND), mix(bg, tint, 0.022 * (q + 1)))
    run, key = [], None
    cyc = max(1, round(turns / 2)) if form != "coil" else turns / 3

    def flush():
        if run:
            _put(doc, "Ribbon", _clip(_union(_polys(run)), page, AND), key)
    for i in range(last):
        a, b, d = E[i], E[(i + 1) % n], E[min(i + 2, n - 1) if form == "coil" else (i + 2) % n]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1e-9
        s = (tx * math.sin(a[4]) - ty * math.cos(a[4])) / L
        ramp = front if s > 0 else back
        pos = (i / n * 4 * cyc) % 4
        q = int(pos)
        col = mix(ramp[q], ramp[(q + 1) % 4], pos - q)
        z = abs(s)
        hi = 0.5 + 0.5 * math.sin(math.atan2(ty, tx) * 2 + 1.0)
        col = mix(col, "#0A0620" if dark else "#200A28", 0.36 * (1 - z) ** 1.4 + 0.12 * (1 - hi))
        col = mix(col, WHITE, 0.8 * max(0.0, (z - 0.55) / 0.45) * max(0.0, hi - 0.45) ** 1.5)
        if i % 3 == 0 or key is None:
            if col != key:
                flush()
                run, key = [], col
        run.append([(a[0] * m, a[1] * m), (b[0] * m, b[1] * m), (d[0] * m, d[1] * m), (d[2] * m, d[3] * m), (b[2] * m, b[3] * m), (a[2] * m, a[3] * m)])
    flush()
    what = {"rosette": "Flower Shaped Loops", "star": "A Woven Star", "lissajous": "Crossing Waves", "coil": "A Rolling Coil"}[form]
    title = f"Endless 3D Ribbon In {what}, Smooth Two Sided Color Gradient With Soft Shadow, Elegant Modern Abstract Background"
    return doc, _out("ribbon_loops", "Perfect Ribbon Loops", title, ["Endless Ribbon Loops", "3D Ribbon Emblem", "Smooth Ribbon Curves"], "One long two-sided ribbon runs in perfectly regular loops and throws a soft shadow.",
                     ["ribbon", "loops", "infinity", "endless", "3d", "elegant", "spirograph", "motion", "symmetry"], front + back[:3], bg)


# ---------------------------------------------------------------- the pool
#        water, light, deck, deck line, colours, ink
POOL = [("#2BB3E6", "#8FE0F7", "#FBE3C4", "#F0CDA0", ["#FF4F5E", "#FFC93C", "#FFFFFF", "#FF8FB1", "#2A4BB8", "#2FA56A"], "#14305E"), ("#14B8B0", "#8CEBDD", "#FFD9CF", "#F5B9AC", ["#FF6B4A", "#FFE066", "#FFFFFF", "#7A4CE0", "#0F4C75", "#3FAE5A"], "#0C3546"), ("#4C7DF0", "#A9C8FF", "#FFE9B8", "#F4D084", ["#F2386E", "#FF9A3C", "#FFFFFF", "#38D0C0", "#5B2BB0", "#2E9E62"], "#1A1F5C"),
        ("#1FA2D6", "#9BE6F2", "#EFE6F7", "#D6C6EA", ["#FF5C9A", "#FFD23F", "#FFFFFF", "#FF8552", "#3A2E8C", "#36A778"], "#1C2350")]


def pool_day(rng, W, H, pal=None):
    water, light, deck, seam, cols, ink = _colors(rng, POOL)
    doc = Doc(W, H, deck)
    doc.layer("Pool")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Pool", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    red, yel, whi, pink, nav, green = cols
    sd = (-0.022, 0.026)

    def shadow(P, lift=1.0, on=deck):
        d = [[(int(u + sd[0] * lift * m * SC), int(v + sd[1] * lift * m * SC)) for u, v in r] for r in P]
        k.put(d, mix(on, ink, 0.24))
    t = 0.085
    for i in range(int(X / t) + 2):                                           # tiles of the deck
        k.put(k.poly(_rect(i * t - 0.0012, 0, i * t + 0.0012, Y)), seam)
    for j in range(int(Y / t) + 2):
        k.put(k.poly(_rect(0, j * t - 0.0012, X, j * t + 0.0012)), seam)
    form = rng.choice(["box", "bean", "ell", "box"])
    mg = 0.2
    if form == "box":
        pool = k.box(mg, mg, X - mg, Y - mg, 0.05)
    elif form == "ell":
        pool = _union(k.box(mg, mg, X - mg, mg + (Y - 2 * mg) * 0.58, 0.05) + k.box(mg, mg, mg + (X - 2 * mg) * 0.52, Y - mg, 0.05))
    else:
        a, b = X / 2 - mg, Y / 2 - mg
        pool = k.poly(smooth([(X / 2 + a * math.cos(q) * (1 + 0.06 * math.sin(3 * q)), Y / 2 + b * math.sin(q) * (1 - 0.24 * (math.exp(-((q - math.pi / 2) / 0.5) ** 2)))) for q in (TAU * i / 14 for i in range(14))], True, 12))
    k.put(_off(pool, 0.034 * m, pc.JT_ROUND), WHITE)
    k.put(_off(pool, 0.02 * m, pc.JT_ROUND), mix(water, WHITE, 0.55))
    k.put(pool, mix(water, ink, 0.18))
    k.put(_clip(pool, [[(int(u + 0.014 * m * SC), int(v + 0.02 * m * SC)) for u, v in r] for r in pool], AND), water)
    if form == "box" and rng.random() < 0.6:                                  # lanes
        for q in range(1, 4):
            y = mg + (Y - 2 * mg) * q / 4
            x = mg + 0.03
            i = 0
            while x < X - mg - 0.03:
                k.put(k.box(x, y - 0.007, min(x + 0.028, X - mg - 0.03), y + 0.007, 0.006), (red, whi)[i % 2])
                x += 0.03
                i += 1
    for _ in range(int(60 * X * Y)):                                          # light on the water
        x, y, s = rng.uniform(mg, X - mg), rng.uniform(mg, Y - mg), rng.uniform(0.025, 0.06)
        P = smooth([(x - s, y), (x - s * 0.5, y - 0.009), (x, y), (x + s * 0.5, y + 0.009), (x + s, y)], False, 6)
        k.put(_clip(pen(k, P, 0.0045), _off(pool, -0.03 * m), AND), mix(water, light, 0.75))
    got = []
    inside = lambda x, y, r: all(pc.PointInPolygon((int((x + r * math.cos(q * TAU / 8)) * m * SC), int((y + r * math.sin(q * TAU / 8)) * m * SC)), pool[0]) for q in range(8))
    free = lambda x, y, r: all(math.hypot(x - a, y - b) > r + c + 0.012 for a, b, c in got)

    def person(x, y, s, a, skin, cap, top, tube=False):
        """Someone floating on the back or sitting in a tube, seen from above; a is the way the head points."""
        F = lambda pts: k.poly([(x + (u * math.cos(a) - v * math.sin(a)) * s, y + (u * math.sin(a) + v * math.cos(a)) * s) for u, v in pts])
        G = lambda pts, w: pen(k, [(x + (u * math.cos(a) - v * math.sin(a)) * s, y + (u * math.sin(a) + v * math.cos(a)) * s) for u, v in pts], w * s)
        for z in (-1, 1):
            k.put(G([(-0.18, z * 0.09), (-0.62, z * (0.13 if not tube else 0.2))], 0.13), skin)
            k.put(G([(0.3, z * 0.16), (0.42, z * 0.36), (0.66 if not tube else 0.34, z * (0.42 if not tube else 0.56))], 0.095), skin)
        k.put(F(smooth([(0.36, -0.19), (0.38, 0), (0.36, 0.19), (0.1, 0.15), (-0.22, 0.18), (-0.26, 0), (-0.22, -0.18), (0.1, -0.15)], True, 6)), skin)
        k.put(F(smooth([(0.06, -0.15), (0.06, 0.15), (-0.24, 0.185), (-0.28, 0), (-0.24, -0.185)], True, 6)), top)
        if rng.random() < 0.5:
            k.put(F(_rect(0.2, -0.17, 0.3, 0.17)), top)
        k.put(F(_ell(0.52, 0, 0.17, 0.155, n=30)), cap)
        k.put(F(_ell(0.49, 0, 0.12, 0.115, n=30)), skin)
        k.put(G([(0.53, -0.075), (0.53, 0.075)], 0.045), ink)

    def ring(x, y, r):
        q = rng.choice(["ring", "donut", "melon", "ring"])
        O = _clip(k.ell(x, y, r), k.ell(x, y, r * 0.42), SUB)
        shadow(O, 0.8, water)
        if q == "ring":
            a, b = rng.choice([(red, whi), (nav, whi), (pink, whi), (yel, red)])
            k.put(O, a)
            for i in range(6):
                t0 = i * TAU / 6 + 0.2
                k.put(_clip(O, k.poly([(x, y)] + [(x + 1.2 * r * math.cos(t0 + u * TAU / 120), y + 1.2 * r * math.sin(t0 + u * TAU / 120)) for u in range(11)]), AND), b)
        elif q == "donut":
            k.put(O, "#E8B06A")
            ice = k.poly(smooth([(x + r * (0.9 if i % 2 else 0.8) * math.cos(i * TAU / 16), y + r * (0.9 if i % 2 else 0.8) * math.sin(i * TAU / 16)) for i in range(16)], True, 6))
            k.put(_clip(ice, k.ell(x, y, r * 0.5), SUB), pink)
            for i in range(26):
                t0, rr, b = rng.uniform(0, TAU), rng.uniform(0.56, 0.76) * r, rng.uniform(0, 3)
                u, v = x + rr * math.cos(t0), y + rr * math.sin(t0)
                k.put(pen(k, [(u, v), (u + 0.075 * r * math.cos(b), v + 0.075 * r * math.sin(b))], 0.03 * r), rng.choice([whi, yel, nav, green]))
        else:
            k.put(O, green)
            k.put(_clip(k.ell(x, y, r * 0.9), k.ell(x, y, r * 0.42), SUB), whi)
            k.put(_clip(k.ell(x, y, r * 0.84), k.ell(x, y, r * 0.42), SUB), red)
            for i in range(12):
                t0 = i * TAU / 12
                k.put(k.ell(x + r * 0.66 * math.cos(t0), y + r * 0.66 * math.sin(t0), r * 0.055, r * 0.03, rot=t0), ink)
        k.put(_clip(_clip(k.ell(x, y, r * 0.8), k.ell(x, y, r * 0.74), SUB), k.poly([(x, y), (x - 2 * r, y - 1.2 * r), (x - 1.0 * r, y - 2 * r)]), AND), mix(whi, pink, 0.1))
    skins = ["#FFD9BF", "#F2B58E", "#C98454", "#8A5335", "#5C3524"]
    n = max(4, round(X * Y * 5))
    for _ in range(900):
        if len(got) >= n:
            break
        r = rng.uniform(0.07, 0.105)
        x, y = rng.uniform(mg, X - mg), rng.uniform(mg, Y - mg)
        if not inside(x, y, r * 1.12) or not free(x, y, r):
            continue
        got.append((x, y, r))
        q = ["ring", "sit", "lilo", "swim", "ring", "ball", "lilo"][len(got) % 7]
        a = rng.uniform(0, TAU)
        skin, cap, top = rng.choice(skins), rng.choice([ink, "#7A3B1E", "#E8B04A", red, "#C8542A"]), rng.choice([red, yel, nav, green, pink])
        if q == "ring":
            ring(x, y, r * 0.8)
        elif q == "sit":
            ring(x, y, r * 0.9)
            person(x, y, r * 1.0, a, skin, cap, top, True)
        elif q == "lilo":
            F = lambda pts: _rot([(x + u, y + v) for u, v in pts], a, x, y)
            B = k.poly(F(_rect(-r, -r * 0.44, r, r * 0.44)))
            B = _off(_off(B, -0.012 * m), 0.012 * m, pc.JT_ROUND)
            shadow(B, 0.7, water)
            c1, c2 = rng.sample([red, whi, yel, pink, nav], 2)
            k.put(B, c1)
            for z in range(4):
                k.put(_clip(k.poly(F(_rect(-r, -r * 0.44 + z * r * 0.22 + r * 0.02, r, -r * 0.44 + z * r * 0.22 + r * 0.11))), B, AND), c2)
            k.put(_clip(k.poly(F(_rect(r * 0.55, -r, r, r))), B, AND), mix(c1, ink, 0.16))
            person(x, y, r * 1.05, a, skin, cap, top if top not in (c1, c2) else green)
        elif q == "swim":
            for z in (0.95, 0.72):
                k.put(_clip(pen(k, _rot(_arc(x, y, r * z, 110, 250, None, 14), a), 0.0055), pool, AND), light) if False else None
            for z in (-1, 1):
                w_ = [(x - r * (0.5 + 0.45 * u), y + z * r * (0.2 + 0.4 * u)) for u in (0, 0.33, 0.66, 1)]
                k.put(pen(k, _rot(w_, a, x, y), 0.007), WHITE)
            person(x, y, r * 0.95, a, skin, rng.choice([red, yel, whi, pink]), top)
        else:
            B = k.ell(x, y, r * 0.42)
            shadow(B, 0.6, water)
            for z, c1 in enumerate((red, whi, yel, whi, nav, whi)):
                k.put(_clip(B, k.poly([(x - r * 0.1, y - r * 0.12)] + [(x + r * math.cos(z * TAU / 6 + u * TAU / 60), y + r * math.sin(z * TAU / 6 + u * TAU / 60)) for u in range(11)]), AND), c1)
            k.put(k.ell(x - r * 0.1, y - r * 0.12, r * 0.07), whi)
    # ladder
    lx = X * rng.uniform(0.35, 0.65)
    if form != "bean":
        for z in (-0.026, 0.026):
            k.put(pen(k, [(lx + z, mg - 0.05), (lx + z, mg + 0.05)], 0.009), WHITE)
        for z in (0.012, 0.034):
            k.put(pen(k, [(lx - 0.026, mg + z), (lx + 0.026, mg + z)], 0.007), WHITE)

    # ------------------------------------------------ on the deck
    def bed(x, y, a):
        s = 0.1
        F = lambda pts: _rot([(x + u * s, y + v * s) for u, v in pts], a, x, y)
        B = k.poly(F(_rect(-0.9, -0.36, 0.9, 0.36)))
        shadow(B, 0.6)
        c1, c2 = rng.choice([(whi, red), (whi, nav), (yel, whi), (whi, green), (pink, whi)])
        k.put(B, c1)
        for z in range(4):
            k.put(k.poly(F(_rect(-0.9, -0.36 + z * 0.18 + 0.035, 0.9, -0.36 + z * 0.18 + 0.12))), c2)
        k.put(k.poly(F(_rect(0.36, -0.36, 0.4, 0.36))), mix(c1, ink, 0.3))
        k.put(k.poly(F(_rect(0.6, -0.24, 0.84, 0.24))), whi if c1 != whi else c2)
        if rng.random() < 0.45:
            person(x, y, s * 1.2, a, rng.choice(skins), rng.choice([ink, "#7A3B1E", "#E8B04A"]), rng.choice([red, yel, nav, green]))

    def parasol(x, y, r):
        n_ = 8
        O = k.poly([(x + r * math.cos(i * TAU / n_ + 0.2), y + r * math.sin(i * TAU / n_ + 0.2)) for i in range(n_)])
        shadow(O, 1.9)
        c1, c2 = rng.choice([(red, whi), (nav, whi), (yel, whi), (green, whi), (pink, red)])
        q = rng.choice(["wedge", "rings"])
        for i in range(n_):
            a0, a1 = i * TAU / n_ + 0.2, (i + 1) * TAU / n_ + 0.2
            P = lambda e: k.poly([(x, y), (x + r * e * math.cos(a0), y + r * e * math.sin(a0)), (x + r * e * math.cos(a1), y + r * e * math.sin(a1))])
            dim = 0.0 if i in (3, 4, 5) else 0.1 if i in (2, 6) else 0.2
            if q == "wedge":
                k.put(P(1), mix((c1, c2)[i % 2], ink, dim))
            else:
                for z, e in enumerate((1, 0.78, 0.56, 0.34)):
                    k.put(P(e), mix((c1, c2)[z % 2], ink, dim))
        k.put(k.ell(x, y, r * 0.07), whi)

    def palm(x, y, r):
        L = []
        for i in range(9):
            a = i * TAU / 9 + rng.uniform(-0.12, 0.12)
            c = [(x + r * t * math.cos(a + 0.35 * t * t), y + r * t * math.sin(a + 0.35 * t * t), a + 0.7 * t) for t in (z / 14 for z in range(15))]
            w = lambda z: r * 0.17 * math.sin(math.pi * min(1, z / 14 * 0.92 + 0.08)) * (1 if z % 2 else 0.62)
            L.append(k.poly([(u - w(z) * math.sin(b), v + w(z) * math.cos(b)) for z, (u, v, b) in enumerate(c)] + [(u + w(z) * math.sin(b), v - w(z) * math.cos(b)) for z, (u, v, b) in list(enumerate(c))[::-1]]))
        shadow(_union([r_ for l_ in L for r_ in l_]), 2.4)
        for i, l_ in enumerate(L):
            k.put(l_, [green, mix(green, ink, 0.2), mix(green, yel, 0.25)][i % 3])
        k.put(k.ell(x, y, r * 0.09), "#8A5A34")
    c = 0.1
    side = []
    x = 0.17
    while x < X - 0.12:
        side += [(x, c, math.pi / 2 * -1), (x, Y - c, math.pi / 2)]
        x += 0.125
    y = mg + 0.12
    while y < Y - mg - 0.05:
        side += [(c, y, math.pi), (X - c, y, 0.0)]
        y += 0.125
    for i, (x, y, a) in enumerate(side):
        if form != "bean" and abs(x - lx) < 0.09 and y < 0.2:
            continue
        if rng.random() < 0.72:
            bed(x, y, a)
    for x, y in ((0.02, 0.03), (X - 0.02, 0.02), (0.0, Y - 0.02), (X - 0.01, Y - 0.02)):
        palm(x, y, rng.uniform(0.2, 0.26))
    n = round(X * 2.4) + round(Y * 1.6)
    spots = [(X * (i + 0.5 + rng.uniform(-0.15, 0.15)) / max(1, round(X * 1.4)), y) for i in range(max(1, round(X * 1.4))) for y in (0.05, Y - 0.05)]
    for x, y in spots[:n]:
        if 0.24 < x < X - 0.24 and (form == "bean" or abs(x - lx) > 0.16 or y > 0.5):
            parasol(x, y, rng.uniform(0.085, 0.11))
    seal(doc, W, H)
    title = "Swimming Pool From Above With People Floating On Rings, Sun Loungers, Striped Umbrellas And Palm Trees, Bright Flat Summer Vacation Illustration"
    return doc, _out("pool_day", "Pool From Above", title, ["Swimming Pool From Above", "Summer Pool Party", "Top View Resort Pool"], "A pool seen from straight above, with swimmers, floats, loungers, parasols and palm trees.",
                     ["pool", "swimming", "summer", "vacation", "resort", "hotel", "top view", "palm", "umbrella", "float", "travel", "party"], [water, red, yel, pink, green, nav], deck)


STYLES = {"tube_letters": "3D tube letter patterns", "tube_maze": "Winding 3D tubes", "tube_weave": "Outlined tube weave", "tube_links": "Interlocking outlined rings", "tube_trail": "Big sign with an echo trail", "cover_stacks": "Isometric booklet stacks",
          "ribbon_loops": "Ribbons in perfect loops", "pool_day": "Swimming pool from above"}
GENERATORS = {k: globals()[k] for k in STYLES}
