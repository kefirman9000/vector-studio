"""Stripes, ribbons and colour-bar art (own designs, general techniques):
  neon_weave      - diagonal beams of neon stripes meeting other stripes at right angles
  kinetic_diamond - a diamond of fanned or ribbed lines over slanted checks, dimming in the middle
  flow_stripes    - stripes folding like liquid through one long colour gradient
  glitch_room     - the corner of a room covered in colour bars that shrink towards the corner
  racing_ribbon   - a looping band: coloured stripes on one side, fine lines on the other
  scribble_ribbon - a glossy coil of iridescent ribbon
  stripe_patch    - circles and lines cutting the page into pieces, each with its own stripes
"""
import math

import pyclipper as pc

from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, INK, PAPER, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot, _stripes
from .overprint import SC, _union
from .retro3d import seal
from .spectrum import _ramp


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _area(polys):
    return abs(sum(pc.Area(p) for p in polys)) / SC / SC


# ---------------------------------------------------------------- neon beams
NEON = [("Cyan and Magenta", ["#00F0FF", "#4A9BFF", "#9A63FF", "#C93BFF", "#FF10F0"], ["#2A0A8C", "#A0009A", "#FF0A46", "#FF8A00"], ["#0A0AA0", "#0A6CD8", "#12B4FF"]),
        ("Sunset", ["#FFD21E", "#FF8A2A", "#FF4A6A", "#E02AA8", "#8A35FF"], ["#3A0A6A", "#0A5CFF", "#00D8E8", "#E8FFB0"], ["#7A0A3A", "#E0142E", "#FF7A1E"]),
        ("Lime and Blue", ["#C8FF2E", "#3CE88A", "#12C8D8", "#2A8CFF", "#5A4AFF"], ["#4A0A7A", "#E0148C", "#FF6A3A", "#FFD23A"], ["#0A3A6A", "#0A9AA0", "#8AFFC8"]),
        ("Hot Pink and Aqua", ["#FF4FA0", "#FF7A7A", "#FFC46A", "#8AE8C0", "#1EC8E8"], ["#2A1A8C", "#6A3AFF", "#C86AFF", "#FFC8F0"], ["#0A4A5A", "#0AA08C", "#C8F05A"])]


def neon_weave(rng, W, H, pal=None):
    name, page_c, hot, cool = rng.choice(NEON)
    base = rng.choice(["#000000", "#07060F", "#0B0A1E"])
    doc = Doc(W, H, base)
    doc.layer("Stripes")
    doc.layer("Accents")
    page = _page(W, H)
    m = min(W, H)
    g = m / rng.choice([46, 54, 62])                              # one stripe step
    ang = rng.choice([math.pi / 4, math.pi / 4, -math.pi / 4, math.radians(30)])
    R = int(math.hypot(W, H) / 2 / g) + 4
    leaves = []

    def cut(x0, y0, x1, y1, beam_h, depth):
        """A beam runs across the piece; what is left on both sides gets beams, or stripes, at right angles to it."""
        w, h = (x1 - x0, y1 - y0) if beam_h else (y1 - y0, x1 - x0)
        t = rng.choice([7, 8, 10, 12])
        if depth > 5 or h < t + 10 or w < 14:
            if h >= 1 and w >= 1:
                leaves.append((x0, y0, x1, y1, not beam_h, False))
            return
        p = rng.randint(4, h - t - 4)
        if beam_h:
            leaves.append((x0, y0 + p, x1, y0 + p + t, True, True))
            cut(x0, y0, x1, y0 + p, False, depth + 1)
            cut(x0, y0 + p + t, x1, y1, False, depth + 1)
        else:
            leaves.append((x0 + p, y0, x0 + p + t, y1, False, True))
            cut(x0, y0, x0 + p, y1, True, depth + 1)
            cut(x0 + p + t, y0, x1, y1, True, depth + 1)
    cut(-R, -R, R, R, rng.random() < 0.5, 0)
    cx, cy = W / 2, H / 2

    def place(q):
        return _rot([(cx + x * g, cy + y * g) for x, y in q], ang, cx, cy)
    plain = []
    for x0, y0, x1, y1, along_x, beam in leaves:
        n = (y1 - y0) if along_x else (x1 - x0)
        sh0, sh1 = rng.uniform(0.25, 0.75), rng.uniform(0.25, 0.75)
        every = rng.choice([3, 4, 5]) if not beam else rng.choice([2, 2, 3])
        off = rng.randrange(every)
        ramp_h, ramp_c = _ramp(hot, 22), _ramp(cool, 22)
        for i in range(n):
            sh = sh0 + (sh1 - sh0) * i / max(1, n)
            a, b = (y0 if along_x else x0) + i, (y0 if along_x else x0) + i + sh
            full = a + 1
            gap = 0.0 if beam else 0.5
            q = [(x0 + gap, a), (x1 - gap, a), (x1 - gap, b), (x0 + gap, b)] if along_x else [(a, y0 + gap), (b, y0 + gap), (b, y1 - gap), (a, y1 - gap)]
            plain.append(place(q))
            if i % every == off and rng.random() < (0.9 if beam else 0.65):
                qa = [(x0 + gap, b), (x1 - gap, b), (x1 - gap, full), (x0 + gap, full)] if along_x else [(b, y0 + gap), (full, y0 + gap), (full, y1 - gap), (b, y1 - gap)]
                P = place(qa)
                vis = _clip(_polys([P]), page, AND)
                if not vis:
                    continue
                s, e = (P[0], P[1]) if along_x else (P[0], P[3])
                L = math.hypot(e[0] - s[0], e[1] - s[1])
                if L > m * 1.1:                                 # long beams: the gradient runs over the part you see
                    xs, ys = [x / SC for r in vis for x, _ in r], [y / SC for r in vis for _, y in r]
                    ux, uy = (e[0] - s[0]) / L, (e[1] - s[1]) / L
                    pr = [(x - s[0]) * ux + (y - s[1]) * uy for x, y in zip(xs, ys)]
                    s, e = (s[0] + ux * min(pr), s[1] + uy * min(pr)), (s[0] + ux * max(pr), s[1] + uy * max(pr))
                r = ramp_h if rng.random() < 0.58 else ramp_c
                _grad(doc, "Accents", vis, s, e, r if rng.random() < 0.5 else r[::-1])
    d = rng.choice([(1, 0), (1, 0.35), (1, -0.35)])
    k = abs(d[1]) * H / 2
    _grad(doc, "Stripes", _clip(_union(_polys(plain)), page, AND), (0, H / 2 - k * (1 if d[1] > 0 else -1)), (W, H / 2 + k * (1 if d[1] > 0 else -1)), _ramp(page_c, 56))
    seal(doc, W, H)
    title = f"Diagonal Neon Stripes in {name}, Interlocking Gradient Beams on Black, Bold Geometric Abstract Background"
    return doc, _out("neon_weave", "Neon Stripe Weave", title, ["Neon Diagonal Stripes", "Gradient Line Weave", "Electric Stripe Background"],
                     "Beams of neon stripes running into each other at right angles, all in one long gradient.",
                     ["neon", "stripes", "diagonal", "lines", "gradient", "vibrant", "electric", "weave", "dynamic"], page_c[::2] + hot[1:], base)


# ---------------------------------------------------------------- kinetic diamond
KIN = [("Yellow and Blue", "#F2DC14", "#1494E8"), ("Coral and Teal", "#FF6B4A", "#14B8A6"), ("White and Red", "#F7F3EA", "#E8243C"),
       ("Lime and Violet", "#C6F135", "#7C3AED"), ("Pink and Cyan", "#FF4FA3", "#22C7F0"), ("Orange and Indigo", "#FF9A1E", "#4F46E5")]


def kinetic_diamond(rng, W, H, pal=None):
    m = min(W, H)
    cx, cy = W / 2, H / 2
    ribs = rng.random() < 0.4
    light = ribs and rng.random() < 0.5
    base = "#F4F2EE" if light else rng.choice(["#0C0C0F", "#0B0F1C", "#140C1A"])
    doc = Doc(W, H, base)
    doc.layer("Checks")
    doc.layer("Lines")
    kind = rng.choice(["diamond", "diamond", "circle", "hexagon"])
    R = m * 0.46
    form = {"diamond": [(cx, cy - R), (cx + R, cy), (cx, cy + R), (cx - R, cy)], "circle": _ell(cx, cy, R, R, n=160)[:-1],
            "hexagon": [(cx + R * math.cos(math.pi / 3 * i), cy + R * math.sin(math.pi / 3 * i)) for i in range(6)]}[kind]
    F = _polys([form])
    if ribs:
        cname = rng.choice(["Iridescent", "Sunset", "Ocean"])
        ra = _ramp({"Iridescent": ["#FF9A3C", "#FF3E7F", "#8A2BE2", "#2F6BFF", "#6FE0D0", "#FFD86B", "#FF9A3C"], "Sunset": ["#FFE08A", "#FF7A3C", "#E0245E", "#6A1B9A", "#FFE08A"],
                    "Ocean": ["#CFF7E8", "#22B8CF", "#1C4FD8", "#3B1A8C", "#CFF7E8"]}[cname], 60)
        n = rng.choice([72, 84, 96])
        w = 2 * R / n
        k1, k2, sh = rng.uniform(0.7, 1.3), rng.uniform(0.7, 1.3), rng.uniform(0.2, 0.5)
        rows = 72
        for i in range(n):
            x0 = cx - R + i * w
            u = (i + 0.5) / n * 2 - 1
            for half, (a, b) in enumerate(((0, 0.62), (0.62, 1.0))):
                strip = _clip(_polys([_rect(x0 + a * w, cy - R, x0 + b * w, cy + R)]), F, AND)
                last, y0 = None, 0
                for j in range(rows + 1):
                    v = (j + 0.5) / rows * 2 - 1
                    if j == rows:
                        c = None
                    else:                                         # the two halves of a rib read the gradient differently, and it flips at the middle
                        f = (abs(u) * k1 + abs(v) * k2 + (0.5 if v > 0 else 0)) if half == 0 else (abs(u) * k2 - abs(v) * k1 + sh + (0.33 if v > 0 else 0))
                        c = ra[int(f * 60) % 60]
                        if half:
                            c = mix(c, "#0A0420", 0.45)
                    if c != last:
                        if last is not None:
                            _put(doc, "Lines", _clip(strip, _polys([_rect(x0 - 1, cy - R + 2 * R * y0 / rows, x0 + w + 1, cy - R + 2 * R * j / rows)]), AND), last)
                        last, y0 = c, j
        title = f"{cname} Ribbed {kind.title()}, Kinetic Color Lines Changing Hue, Optical Art Relief, Geometric Abstract Background"
        cols = ra[::12]
    else:
        cname, hi, lo = rng.choice(KIN)
        g = R / rng.choice([8, 9, 11])
        # slanted checks in four quarters, turning from bright to dim, leaving the middle empty
        hole = _polys([[(cx + (x - cx) * 0.24, cy + (y - cy) * 0.24) for x, y in form]])
        for qx, qy, dim in ((-1, -1, 0.0), (1, -1, 0.5), (1, 1, 0.0), (-1, 1, 0.38)):
            q = _clip(_clip(_polys([_rect(min(cx, cx + qx * R), min(cy, cy + qy * R), max(cx, cx + qx * R), max(cy, cy + qy * R))]), F, AND), hole, SUB)
            s1 = _stripes(q, -qx * qy * math.pi / 4, g * 0.95, 0.52)
            s2 = _stripes(s1, math.pi / 2, g * 0.95, 0.56)
            a, b = (cx, cy), (cx + qx * R * 0.6, cy + qy * R * 0.6)
            _grad(doc, "Checks", s2, a, b, [mix(lo, base, min(0.94, dim + 0.4 * (1 - i / 9))) for i in range(10)])
        # the fan: every line leaves the middle nearly upright and leans further out the further it is from the centre
        n = rng.choice([17, 19, 22])
        d = R / n * rng.uniform(0.92, 1.0)
        lean = rng.uniform(-0.55, 0.75)
        lean = lean if abs(lean) > 0.25 else 0.5
        up, dn = [], []
        for i in range(-n, n + 1):
            x = cx + i * d
            t = -lean * i / n
            for s, out in ((-1, up), (1, dn)):
                w0, w1 = d * 0.09, d * 0.5
                xe = x + t * R
                out.append([(x - w0 / 2, cy), (x + w0 / 2, cy), (xe + w1 / 2, cy + s * R), (xe - w1 / 2, cy + s * R)])
        ramp = [mix(hi, base, 0.82 * (1 - i / 15) ** 1.3) for i in range(16)]
        for s, out in ((-1, up), (1, dn)):
            _grad(doc, "Lines", _clip(_union(_polys(out)), F, AND), (cx, cy), (cx, cy + s * R * 0.72), ramp)
        title = f"Kinetic {kind.title()} of Fanned Lines in {cname}, Layered Checks Glowing out of Black, Op Art Geometric Abstract Background"
        cols = [hi, lo]
    seal(doc, W, H)
    return doc, _out("kinetic_diamond", "Kinetic Line Diamond", title, ["Kinetic Op Art Lines", "Optical Line Diamond", "Fanned Line Illusion"],
                     "Lines fanning across a single bold form, with a second pattern flickering behind them.",
                     ["kinetic art", "op art", "lines", kind, "optical illusion", "minimal", "contrast", "hypnotic", "poster"], cols, base)


# ---------------------------------------------------------------- liquid stripes
FLOW = [("Neon", ["#FFD400", "#FF3A00", "#FF00B4", "#FF00FF", "#B45AFF", "#46F0FF", "#1E6BFF", "#0A00FF"]),
        ("Sunset", ["#FFF07A", "#FFB03A", "#FF5E4A", "#E02A8A", "#7A2AD8", "#2A2AC8"]), ("Aurora", ["#E8FF5A", "#4AF08A", "#12D8D0", "#1E8CFF", "#6A3AFF", "#E03AF0"]),
        ("Candy", ["#FFFFFF", "#FFC2E8", "#FF6AB8", "#B46AFF", "#5AB8FF", "#C2FFF0"]), ("Lava", ["#FFF2A6", "#FFB21E", "#FF5A1E", "#E01446", "#7A0A5A"])]


def flow_stripes(rng, W, H, pal=None):
    name, cols = rng.choice(FLOW)
    dark = rng.random() < 0.8
    base = rng.choice(["#1E1E22", "#0B0B0E", "#141026"]) if dark else PAPER
    if not dark:
        cols = [mix(c, "#14062A", 0.12) for c in cols if luminance(c) < 0.75]
    doc = Doc(W, H, base)
    doc.layer("Stripes")
    m = min(W, H)
    turn = rng.uniform(0, math.pi)
    # shears one after another: smooth folds that can never cross themselves
    sh = []
    for i in range(3):
        L = m * rng.uniform(0.85, 1.5)
        sh.append((i % 2, L * rng.uniform(0.16, 0.26), 2 * math.pi / L, rng.uniform(0, 6.3), rng.uniform(0.15, 0.35), rng.uniform(1.5, 2.1), rng.uniform(0, 6.3)))
    ct, st = math.cos(turn), math.sin(turn)

    def P(u, v):
        for ax, A, k, ph, a2, k2, p2 in sh:
            if ax:
                u += A * (math.sin(v * k + ph) + a2 * math.sin(v * k * k2 + p2))
            else:
                v += A * (math.sin(u * k + ph) + a2 * math.sin(u * k * k2 + p2))
        return W / 2 + u * ct - v * st, H / 2 + u * st + v * ct
    R = math.hypot(W, H) / 2 + m * 0.75
    step = m / rng.choice([15, 18, 22, 27])
    share = rng.uniform(0.46, 0.6)
    du = m / 110
    nu = int(2 * R / du)
    polys = []
    for i in range(int(-R / step), int(R / step) + 1):
        a = [P(-R + j * du, i * step) for j in range(nu + 1)]
        b = [P(-R + j * du, (i + share) * step) for j in range(nu + 1)]
        polys += _polys([a + b[::-1]])
    vis = _clip(polys, _page(W, H), AND)
    d = rng.uniform(-0.5, 0.5)
    _grad(doc, "Stripes", vis, (0, H * (0.5 - d)), (W, H * (0.5 + d)), _ramp(cols, 72))
    seal(doc, W, H)
    title = f"Liquid Stripes Folding Through a {name} Gradient, Flowing Wavy Lines {'on Dark' if dark else 'on White'}, Psychedelic Abstract Background"
    return doc, _out("flow_stripes", "Liquid Gradient Stripes", title, ["Wavy Gradient Stripes", "Liquid Neon Lines", "Flowing Stripe Background"],
                     "Smooth stripes bending and folding like liquid, coloured by one long gradient.",
                     ["wavy", "stripes", "liquid", "fluid", "gradient", "psychedelic", "flow", "curves", "vibrant"], cols[::2], base)


# ---------------------------------------------------------------- glitch room
ROOM = [("RGB", ["#1F14FF", "#00C8FF", "#FF35C8", "#FF4A00", "#E6E60A", "#00CC2E", "#FFFFFF"]), ("Candy", ["#FF5DA2", "#FFC93C", "#3ABEFF", "#7C5CFF", "#FFFFFF", "#FF7A3C"]),
        ("Primary", ["#E8201E", "#1B49D8", "#FFD400", "#FFFFFF", "#12A150"]), ("Vapor", ["#FF71CE", "#01CDFE", "#05FFA1", "#B967FF", "#FFFB96", "#FFFFFF"])]


def glitch_room(rng, W, H, pal=None):
    name, cols = rng.choice(ROOM)
    ground = rng.choice(["#000000", "#000000", "#0A0A1E", "#FFFFFF"])
    if ground == "#FFFFFF":
        cols = [c for c in cols if c != "#FFFFFF"] + ["#000000"]
    doc = Doc(W, H, ground)
    doc.layer("Walls")
    page = _page(W, H)
    cx, cy = W * rng.uniform(0.36, 0.64), H * rng.uniform(0.42, 0.62)
    a1, a2 = math.radians(rng.uniform(24, 36)), math.radians(rng.uniform(18, 32))
    if rng.random() < 0.3:
        a1 = a2 = math.radians(30)
    up, lf, rt = (0, -1), (-math.cos(a1), math.sin(a1)), (math.cos(a2), math.sin(a2))
    D = math.hypot(W, H) * 1.7
    pw = rng.uniform(1.9, 2.5)                                    # everything gets smaller towards the corner

    def rect(ea, eb, u0, v0, u1, v1):
        q = []
        for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
            u, v = D * u ** pw, D * v ** pw
            q.append((cx + ea[0] * u + eb[0] * v, cy + ea[1] * u + eb[1] * v))
        return q

    def fill(q, c):
        if c != ground:
            _put(doc, "Walls", _clip(_polys([q]), page, AND), c)

    def split(E, u0, v0, u1, v1, depth, prev):
        w, h = u1 - u0, v1 - v0
        if depth < 4 or (depth < 7 and max(w, h) > 0.11 and rng.random() < 0.86):
            t = rng.choice([0.3, 0.38, 0.5, 0.62, 0.7])
            if (w > h) == (rng.random() < 0.85):
                split(E, u0, v0, u0 + w * t, v1, depth + 1, prev)
                split(E, u0 + w * t, v0, u1, v1, depth + 1, prev)
            else:
                split(E, u0, v0, u1, v0 + h * t, depth + 1, prev)
                split(E, u0, v0 + h * t, u1, v1, depth + 1, prev)
            return
        r = rng.random()
        if r < 0.24 and w * h < 0.03:                                             # left empty: the ground shows
            return
        c0 = rng.choice([c for c in cols if c != prev[0]])
        prev[0] = c0
        fill(rect(*E, u0, v0, u1, v1), c0)
        if r > 0.38:                                             # colour bars, side by side
            along = (w > h) == (rng.random() < 0.8)
            n = rng.choice([2, 3, 3, 4])
            cs = rng.sample([c for c in cols + [ground] if c != c0], n - 1)
            ws = [rng.choice([1, 1, 2]) for _ in range(n)]
            pos = 0
            for i, c in enumerate([c0] + cs):
                s, e = pos / sum(ws), (pos + ws[i]) / sum(ws)
                pos += ws[i]
                if i:
                    q = rect(*E, u0, v0 + h * s, u1, v0 + h * e) if along else rect(*E, u0 + w * s, v0, u0 + w * e, v1)
                    fill(q, c) if c != ground else _put(doc, "Walls", _clip(_polys([q]), page, AND), c)
    for E in ((up, lf), (up, rt), (lf, rt)):
        split(E, 0, 0, 1, 1, 0, [None])
    seal(doc, W, H)
    title = f"Room Corner of {name} Color Bars, Glitch Blocks in 3D Perspective, Bold Digital Geometric Abstract Background"
    return doc, _out("glitch_room", "Glitch Color Room", title, ["Color Bar Room Corner", "Glitch Block Perspective", "Digital Color Blocks"],
                     "Three walls meeting in a corner, tiled with colour bars that get smaller towards it.",
                     ["glitch", "color blocks", "3d", "perspective", "digital", "corner", "bold", "colorful", "pixel"], cols[:5], ground)


# ---------------------------------------------------------------- ribbons
def _extrude(pts, V, closed=False, depth=None):
    """Pieces of the band swept from a curve along V, back to front: [(point, next point, faces us?, how flat to V, place on the curve)].
    depth: how near each point is to us; the nearer piece lies in front."""
    n = len(pts)
    out = []
    L = math.hypot(*V)
    for i in range(n if closed else n - 1):
        p, q = pts[i], pts[(i + 1) % n]
        dx, dy = q[0] - p[0], q[1] - p[1]
        d = math.hypot(dx, dy) or 1
        c = (dx * V[1] - dy * V[0]) / d / L
        out.append((p, q, c > 0, abs(c), i / n))
    if depth:
        out.sort(key=lambda r: depth[round(r[4] * n)] + depth[(round(r[4] * n) + 1) % n])
    return out


def _coil(cx, cy, ang, length, turns, R, view, share, n, env=None, start=0.0):
    """A real coil in space, seen at an angle: points on the page, their depth, and the band's width along the axis.
    The band is narrower than the gap between two turns, so no turn can ever run into another."""
    cv, sv = math.cos(view), math.sin(view)
    ux, uy, vx, vy = math.cos(ang), math.sin(ang), -math.sin(ang), math.cos(ang)
    w = length / turns * share
    pts, dep = [], []
    for i in range(n + 1):
        t = i / n
        a = start + t * turns * 2 * math.pi
        rr = R * (env(t) if env else 1)
        sx, z = (t - 0.5) * length - w / 2, rr * math.sin(a)
        x, y = sx * cv + z * sv, rr * math.cos(a)
        pts.append((cx + ux * x + vx * y, cy + uy * x + vy * y))
        dep.append(z * cv - sx * sv)
    return pts, dep, (ux * w * cv, uy * w * cv)


RACE = [("Retro", ["#D9345B", "#FFFFFF", "#2FA84F", "#F0441E", "#3A2A8C", "#C81E2E", "#6CC5B0", "#F0441E", "#111111", "#E8331E", "#FFD21E"]),
        ("Rainbow", ["#E8203A", "#FF7A1E", "#FFD21E", "#2FB34A", "#1EA0E8", "#4A3AD8", "#B02AC8"]), ("Seventies", ["#5A2A1E", "#B8431E", "#EE7A1E", "#F6B83A", "#FBE8C0", "#2A8C82"]),
        ("Miami", ["#FF3E8A", "#FF8AB8", "#FFFFFF", "#6AE0E8", "#1EA8D8", "#2A3AA0"]), ("Citrus", ["#0A8A5A", "#7AC83A", "#F0E83A", "#FFFFFF", "#FF8A1E", "#F0441E"])]


def racing_ribbon(rng, W, H, pal=None):
    name, cols = rng.choice(RACE)
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#F6EEDF", "#FFD84A", "#BFE6F2", "#FF8FB0"])
    ink = "#0C0C0F"
    fine = "#FFFFFF"
    doc = Doc(W, H, bg)
    doc.layer("Ribbon")
    m = min(W, H)
    look = rng.choice(["loops", "eight", "loops", "knot"])
    N = 1500
    if look == "loops":                                         # a coil running right across the page
        R = m * rng.uniform(0.27, 0.36)
        tilt = math.radians(rng.uniform(-14, 14))
        L = (W * 1.3 + R) / math.cos(tilt)
        gap = R * rng.uniform(1.0, 1.35)
        pts, dep, V = _coil(W / 2, H / 2, tilt, L, max(3, round(L / gap)), R, math.radians(rng.uniform(24, 36)), rng.uniform(0.5, 0.62), 2400, start=rng.uniform(0, 6.3))
        closed = False
    else:                                                       # one strand passing clearly over and under itself
        pts, dep = [], []
        for i in range(N):
            t = i / N * 2 * math.pi
            if look == "eight":
                x, y, z = 0.4 * m * math.sin(t), 0.27 * m * math.sin(2 * t), math.cos(t)
                if W < H:
                    x, y = y, x
            else:
                x, y, z = 0.135 * m * (math.sin(t) + 2 * math.sin(2 * t)), 0.135 * m * (math.cos(t) - 2 * math.cos(2 * t)), -math.sin(3 * t)
            q = _rot([(x, y)], -0.35)[0]
            pts.append((W / 2 + q[0], H / 2 + q[1]))
            dep.append(z)
        closed = True
        va = math.radians(rng.choice([62, 75, 105, 118]))
        vl = m * (rng.uniform(0.15, 0.2) if look == "eight" else rng.uniform(0.1, 0.13))
        V = (math.cos(va) * vl, math.sin(va) * vl)
        pts = [(x - V[0] / 2, y - V[1] / 2) for x, y in pts]
    pieces = _extrude(pts, V, closed, dep)
    n = len(cols)
    lines = 17
    e = 0.012
    for p, q, front, flat, t in pieces:
        dx, dy = (q[0] - p[0]) * 0.35, (q[1] - p[1]) * 0.35      # a tiny overlap hides the joints

        def strip(s0, s1):
            return polygon([(p[0] - dx + V[0] * s0, p[1] - dy + V[1] * s0), (q[0] + dx + V[0] * s0, q[1] + dy + V[1] * s0),
                            (q[0] + dx + V[0] * s1, q[1] + dy + V[1] * s1), (p[0] - dx + V[0] * s1, p[1] - dy + V[1] * s1)])
        if front:
            sh = max(0, 0.34 - flat) * 1.3
            for i, c in enumerate(cols):
                doc.add("Ribbon", Shape(strip(i / n, 1 if i == n - 1 else (i + 1) / n + e), fill=mix(c, ink, round(sh, 2)) if sh > 0.02 else c))
        else:
            doc.add("Ribbon", Shape(strip(0, 1), fill=ink))
            w = 0.016 * min(1, max(0, (flat - 0.18) * 2.2))         # white hairlines swelling where the band turns to us
            if w > 0.002:
                for i in range(1, lines):
                    doc.add("Ribbon", Shape(strip(i / lines - w / 2, i / lines + w / 2), fill=fine))
    title = f"{name} Striped 3D Ribbon in {'a Long Coil' if look == 'loops' else 'an Endless Loop'}, Racing Stripes with Fine Line Sides, Geometric Abstract Background"
    return doc, _out("racing_ribbon", "Looping Racing Stripe Ribbon", title, ["Striped 3D Ribbon Loop", "Retro Racing Stripes", "Looping Rainbow Band"],
                     "A standing band looping over itself: bold colour stripes on one face, fine white lines on the other.",
                     ["ribbon", "stripes", "loop", "3d", "retro", "racing stripes", "line art", "swirl", "bold"], cols[:5], bg)


IRID = [("Iridescent", ["#FFE24A", "#FF9A4A", "#FF6AA8", "#D83AF0", "#5A2AF0", "#2A6AF0", "#2AA8D8", "#FF5A8A"], "#17171A", "#7A2AFF"),
        ("Ocean", ["#D8FFF0", "#5AE8D8", "#2AA8F0", "#2A4AE8", "#6A2AD8", "#F06AC8"], "#0E1530", "#1E5AFF"),
        ("Fire", ["#FFF2A0", "#FFC02A", "#FF7A1E", "#F02A4A", "#B01478", "#5A1AA0"], "#1C1014", "#FF3E5A"),
        ("Candy", ["#FFFFFF", "#FFD0F0", "#FF7AC8", "#B05AFF", "#5A8AFF", "#8AF0F0"], "#2A1650", "#FF8AC8"),
        ("Tropical", ["#FFF05A", "#8AF05A", "#1ED8A0", "#1EA0E8", "#6A3AE8", "#FF5AA0"], "#0F2A2E", "#FFC23A")]


def scribble_ribbon(rng, W, H, pal=None):
    name, cols, base, side = rng.choice(IRID)
    if rng.random() < 0.3:
        base, side = "#F4F1EC", mix(side, "#FFFFFF", 0.35)
    doc = Doc(W, H, base)
    doc.layer("Back")
    doc.layer("Ribbon")
    page = _page(W, H)
    m = min(W, H)
    # behind it: a flat panel and two big discs fading into the ground
    px = W * rng.uniform(0.66, 0.78)
    wide = W >= H
    panel = _polys([_rect(px, 0, W, H) if wide else _rect(0, H * 0.72, W, H)])
    _put(doc, "Back", panel, side)
    far = "#000000" if luminance(base) < 0.3 else "#D8D2C8"
    for sx, sy, r in ((0.3, 0.62, 0.42), (0.68, 0.42, 0.42)) if wide else ((0.35, 0.34, 0.4), (0.62, 0.64, 0.4)):
        d = _clip(_polys([_ell(W * sx, H * sy, m * r, m * r, n=160)]), page, AND)
        _grad(doc, "Back", d, (W * sx - m * r, H * sy + m * r * 0.6), (W * sx + m * r, H * sy - m * r * 0.4), [mix(mix(base, "#FFFFFF", 0.1), far, i / 21) for i in range(22)])
    k = rng.choice([6, 7, 8, 9])
    ax = math.atan2(H * 0.62, W * 0.62) if wide else math.atan2(H * 0.7, W * 0.5)      # the coil travels along the diagonal
    ax += rng.uniform(-0.12, 0.12)
    fat = rng.uniform(0.7, 0.9)
    pts, dep, V = _coil(W / 2, H / 2, ax, math.hypot(W, H) * rng.uniform(0.6, 0.66), k, m * rng.uniform(0.28, 0.32), math.radians(rng.uniform(20, 32)), rng.uniform(0.56, 0.7), k * 170,
                        env=lambda t: 0.42 + 0.58 * math.sin(math.pi * t) ** fat, start=-math.pi / 2 + rng.uniform(-0.3, 0.3))      # both ends sit at the back
    ramp = _ramp(cols + cols[::-1][1:-1] + cols[:1], 160)
    n = 9
    streak = [rng.uniform(-0.05, 0.05) for _ in range(n)]
    f1 = rng.choice([1.5, 2.5]) * k / 9
    near = max(zip(dep, _extrude(pts, V)), key=lambda q: q[0])[1][2]           # which side of the band is its outside
    for p, q, front, flat, t in _extrude(pts, V, False, dep):
        dx, dy = (q[0] - p[0]) * 0.4, (q[1] - p[1]) * 0.4
        bend = 1 - min(1, flat * 1.25)                           # at the turns the colours bunch up into streaks
        for i in range(n):
            s0, s1 = i / n, min(1, (i + 1) / n + 0.02)
            f = t * f1 + streak[i] * (0.6 + 2.2 * bend) + 0.12 * i / n           # one colour run along the whole band, inside and out
            c = ramp[int(f * 160) % 160]
            gl = math.sin((i + 0.5) / n * math.pi)
            c = mix(c, "#FFFFFF", 0.22 * gl * (1 - bend)) if front == near else mix(c, "#12063A", 0.42 + 0.14 * (1 - gl) - 0.12 * bend)
            doc.add("Ribbon", Shape(polygon([(p[0] - dx + V[0] * s0, p[1] - dy + V[1] * s0), (q[0] + dx + V[0] * s0, q[1] + dy + V[1] * s0),
                                             (q[0] + dx + V[0] * s1, q[1] + dy + V[1] * s1), (p[0] - dx + V[0] * s1, p[1] - dy + V[1] * s1)]), fill=c))
    title = f"{name} Ribbon Coil Spiraling over Dark Circles, Glossy 3D Holographic Swirl, Modern Poster Style Abstract Background"
    if luminance(base) > 0.3:
        title = title.replace("Dark Circles", "Soft Circles")
    return doc, _out("scribble_ribbon", "Iridescent Ribbon Coil", title, ["Holographic Ribbon Swirl", "Iridescent Spiral Ribbon", "Glossy Gradient Coil"],
                     "One long glossy ribbon wound into an open coil, its colours sliding as it turns.",
                     ["ribbon", "iridescent", "holographic", "3d", "swirl", "spiral", "gradient", "poster", "vibrant"], cols[:5], base)


# ---------------------------------------------------------------- patchwork of stripes
PATCH = [("Orange, Blue and Green", [("#F56E1E", "#1C54A8"), ("#DA1E4C", "#0E8672"), ("#FFB45E", "#3A9AD6"), ("#F05E78", "#12B898"), ("#F98C3C", "#2A78C0"), ("#FBBE78", "#74AEDE")]),
         ("Pink and Navy", [("#FF5D8F", "#1D2B6B"), ("#FFC145", "#6A2C91"), ("#F9E4C8", "#E63950"), ("#7FD1C7", "#23415F"), ("#FF9A76", "#40367A")]),
         ("Earth", [("#E9C46A", "#264653"), ("#F4A261", "#2A9D8F"), ("#E76F51", "#F3E6CF"), ("#8AB17D", "#5A3A2E"), ("#EFB366", "#287271")]),
         ("Black and White", [("#0E0E12", "#F7F5EF"), ("#F7F5EF", "#0E0E12"), ("#E8203A", "#F7F5EF"), ("#0E0E12", "#F7F5EF"), ("#F2C81E", "#0E0E12")]),
         ("Tropical", [("#00A896", "#F0F3BD"), ("#FF6B6B", "#05668D"), ("#FFD166", "#EF476F"), ("#06D6A0", "#118AB2"), ("#FF9F1C", "#5F0F40")])]


def stripe_patch(rng, W, H, pal=None):
    name, pairs = rng.choice(PATCH)
    doc = Doc(W, H, pairs[0][0])
    doc.layer("Stripes")
    m = min(W, H)
    regions = [_page(W, H)]
    big = math.hypot(W, H) * 2
    cuts = []
    for _ in range(rng.choice([4, 5, 6])):
        r = m * rng.uniform(0.24, 0.46)
        e = rng.choice([1, 1, rng.uniform(0.5, 0.75)])
        x, y = W * rng.uniform(0.1, 0.9), H * rng.uniform(0.1, 0.9)
        cuts.append(_rot(_ell(x, y, r, r * e, n=140)[:-1], rng.uniform(0, math.pi), x, y))
    for _ in range(rng.choice([2, 3])):
        x, y, a = W * rng.uniform(0.25, 0.75), H * rng.uniform(0.25, 0.75), rng.choice([0, math.pi / 2, rng.uniform(0.4, 1.1), -rng.uniform(0.4, 1.1)])
        cuts.append(_rot([(x - big, y), (x + big, y), (x + big, y + big), (x - big, y + big)], a, x, y))
    rng.shuffle(cuts)
    for c in cuts:
        c = _polys([c])
        nxt = []
        for g in regions:
            a, b = _clip(g, c, AND), _clip(g, c, SUB)
            if a and b and min(_area(a), _area(b)) > m * m * 0.004:
                nxt += [a, b]
            else:
                nxt.append(g)
        regions = nxt
    # a cut can leave loose pieces: each gets its own stripes
    parts = []
    for g in regions:
        parts += [[q] for q in g] if all(pc.Orientation(q) for q in g) else [g]
    last = None
    unit = m / rng.choice([44, 52, 60])
    for g in parts:
        c = rng.choice([p for p in pairs if p != last])
        last = c
        a, b = c if rng.random() < 0.5 else c[::-1]
        _put(doc, "Stripes", g, a)
        _put(doc, "Stripes", _stripes(g, rng.uniform(0, math.pi) if rng.random() < 0.7 else rng.choice([0, math.pi / 2, math.pi / 4]),
                                      unit * rng.choice([1.3, 1.8, 2.4, 3.0]), 0.5, rng.random()), b)
    seal(doc, W, H)
    title = f"Patchwork of Stripes in {name}, Overlapping Circles and Lines, Colorful Op Art Collage, Geometric Abstract Background"
    return doc, _out("stripe_patch", "Striped Circle Patchwork", title, ["Striped Circle Collage", "Colorful Stripe Patchwork", "Op Art Stripes"],
                     "Circles and lines cut the page into pieces and every piece gets its own stripes.",
                     ["stripes", "patchwork", "circles", "op art", "collage", "colorful", "mid century", "pattern", "vibrant"], [p[0] for p in pairs[:3]] + [p[1] for p in pairs[:2]], pairs[0][0])


STYLES = {"neon_weave": "Neon stripe weave", "kinetic_diamond": "Kinetic line diamond", "flow_stripes": "Liquid gradient stripes", "glitch_room": "Glitch color room",
          "racing_ribbon": "Looping racing stripe ribbon", "scribble_ribbon": "Iridescent ribbon coil", "stripe_patch": "Striped circle patchwork"}
GENERATORS = {k: globals()[k] for k in STYLES}
