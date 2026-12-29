"""Radiant geometry (general constructions, not copies of any work):
  circle_bloom - many circles through one point: the cells between them open like petals, straight on or seen from the side
  twin_poles   - a net of curves that all run from one point to another, every mesh a shaded scale
  hoop_halo    - fine hoops standing round a ring: their edges draw a halo with a dark eye
  turned_rings - rings cut from one sweep of colour, each turned a little further than the last
  wire_solids  - one outline repeated along a path until it reads as a solid
  disc_rows    - rows of overlapping discs that step through the colours, every other row running back
In videos the colours run and the rings turn; every movement comes back to where it began."""
import cmath
import math

import pyclipper as pc

from . import anim, params
from .core import Doc, Shape, circle, mix, polygon
from .overprint import _clip, _polys, _to_path
from .refs7 import _info
from .retro3d import seal
from .spectrum import SPECTRA, _ramp

TAU = math.tau
INK, PAPER = "#08080E", "#F5F2EC"
# closed rounds of colour (the last runs back into the first)
ROUNDS = {
    "Rainbow": ["#1B2FD6", "#18A5E8", "#25C6A1", "#C9E265", "#FFD23F", "#FF8A2A", "#F2355B", "#8E2BC4"],
    "Sunset": ["#1C1440", "#5B2A86", "#C2336E", "#FF6B3D", "#FFC857", "#FFF1C9", "#F79A6B", "#7A2C6B"],
    "Ocean": ["#071A3D", "#0C4A8A", "#1593C6", "#5FD9D4", "#E8FBF1", "#8AD4E8", "#2C6FC0", "#142A68"],
    "Aurora": ["#0B1238", "#1E4FA3", "#20B7A8", "#9BE870", "#F4F7C5", "#F59AC0", "#9A4FD0", "#2D1F73"],
    "Ember": ["#12060C", "#5A0F24", "#C4252B", "#FF6A1F", "#FFC043", "#FFF4D2", "#FF9A3D", "#7E1830"],
    "Candy": ["#FF5FA8", "#FF9BC9", "#FFE0EC", "#BFE9FF", "#5BBBFF", "#6A6BFF", "#B05BF0", "#F05BD0"],
}


def _round(rng):
    """A closed round of colours, or the spectrum chosen under Customize (there and back again)."""
    name = rng.choice(list(ROUNDS))
    want = params.get().spectrum
    if want in SPECTRA:
        s = SPECTRA[want]
        return want.title(), _ramp(s + s[-2:0:-1] + s[:1], 241)
    return name, _ramp(ROUNDS[name] + ROUNDS[name][:1], 241)


def _at(cols, t):
    return cols[int((t % 1.0) * (len(cols) - 1))]


def _many(n, lo=6):
    """A count that follows the "how many" slider."""
    return max(lo, int(round(n * params.get().density)))


def _run():
    return (anim.t() or 0.0) * anim.way()


def _page_clip(pts, W, H):
    """A polygon, or None when it is off the page. What reaches far out is cut (well outside the page, so no edge shows)."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    if max(xs) < 0 or min(xs) > W or max(ys) < 0 or min(ys) > H:
        return None
    m = max(W, H)
    if all(-m < x < W + m and -m < y < H + m for x, y in pts):
        return polygon(pts)
    R = _clip(_polys([pts]), _polys([[(-m, -m), (W + m, -m), (W + m, H + m), (-m, H + m)]]), pc.CT_INTERSECTION)
    return _to_path(R) if R else None


def _net(node, a, d, k=6):
    """A mesh of the net: its outline in two halves (left and right of the spine), sides as curves with k steps."""
    top, tip = node(a, d), node(a - 1, d + 2)
    right = [node(a, d + j / k) for j in range(1, k + 1)] + [node(a - j / k, d + 1 + j / k) for j in range(1, k)]
    left = [node(a - j / k, d + j / k) for j in range(1, k + 1)] + [node(a - 1, d + 1 + j / k) for j in range(1, k)]
    return top, right, tip, left


def _say(style, subject, title, shorts, desc, tags, cols, bg):
    return _info(style, subject, title, shorts, desc, tags + ["geometric", "abstract", "gradient", "modern art"], cols[::40], bg, element=False, extra={"themed": True, "noun": ""})


def circle_bloom(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = rng.random() < 0.7
    bg = INK if dark else PAPER
    full = rng.random() < 0.4
    n = 2 * (_many(rng.choice([24, 30, 36, 44]), 12) // 2)
    side = rng.choice([0.0, 0.0, rng.uniform(0.3, 0.6)])                      # 0: straight on; more: the heart moves down, as in a lotus
    lean, bands, turn = rng.uniform(0.35, 1.0), rng.uniform(0.5, 1.15), rng.random()
    fold = rng.uniform(0.10, 0.24)
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Petals")
    m = min(W, H)
    R = math.hypot(W, H) * 0.5 * (1.05 + side) / (1 - side * 0.2) if full else m * 0.45
    cx, cy = W / 2, H / 2

    def node(a, d):
        z = cmath.rect(max(0.0, math.cos(math.pi * d / n)), TAU * (a + d / 2) / n)
        z = (z + 1j * side) / (1 - 1j * side * z)                              # moves the heart, and circles stay circles
        return cx + z.real * R, cy + z.imag * R

    for d in range(n // 2 - 1):
        for a in range(n):
            top, right, tip, left = _net(node, a, d)
            th = TAU * (a + d / 2) / n
            c = _at(cols, turn + bands * d / (n / 2) + lean * (0.5 + 0.5 * math.sin(th)) + run)
            for half, sh in ((right, "#000000"), (left, "#FFFFFF")):
                p = _page_clip([top] + half + [tip], W, H)
                if p is not None:
                    doc.add("Petals", Shape(p, fill=mix(c, sh, fold)))
    seal(doc, W, H)
    what = "Lotus Bloom" if side else "Petal Rosette"
    title = f"{name} {what} of Overlapping Circles, {'Full Page' if full else 'Round'} Geometric Flower With Folded Petals, Radiant Abstract {'Dark' if dark else 'Light'} Background"
    return doc, _say("circle_bloom", "Circle Petal Bloom", title, [f"{name} Petal Rosette", "Overlapping Circle Flower", "Geometric Lotus Bloom"],
                     "Many circles through one point; the cells between them open like petals.", ["petals", "rosette", "flower", "lotus", "circles", "mandala", "sacred geometry", "radial", "symmetry", name.lower()], cols, bg)


def twin_poles(rng, W, H, pal=None):
    name, cols = _round(rng)
    bg = INK
    n = _many(rng.choice([26, 32, 40, 48]), 12)
    up = H > W * 1.05 or (abs(W - H) < W * 0.05 and rng.random() < 0.5) or rng.random() < 0.25
    gap = rng.uniform(0.22, 0.34) * (H if up else W)                          # from the middle to each pole
    skew = rng.choice([1.0, 1.0, 1.45, 0.7])
    along, across, turn = rng.uniform(0.35, 0.9), rng.choice([0, 1, 1, 2]), rng.random()
    fold = rng.uniform(0.12, 0.28)
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Net")
    m = min(W, H)
    step = math.pi / n * skew
    rows = int(4.8 / step)

    def node(a, d):
        w = complex((d - rows) * step, TAU * (a + d / 2) / n)
        z = cmath.sinh(w / 2) / cmath.cosh(w / 2) * gap
        return (W / 2 + z.imag, H / 2 + z.real) if up else (W / 2 + z.real, H / 2 + z.imag)

    for d in range(2 * rows):
        for a in range(n):
            far = abs(((a + d / 2) / n) % 1.0 - 0.5) * 2 * n
            if abs(d + 1 - rows) + far < 1.02:                                # the mesh round the point that lies endlessly far away
                continue
            top, right, tip, left = _net(node, a, d)
            u, th = (d + 1 - rows) / rows, TAU * (a + d / 2) / n
            c = _at(cols, turn + along * abs(u) + 0.22 * math.cos(across * th) + run)
            c = mix(c, "#FFFFFF", 0.55 * max(0.0, abs(u) - 0.45) / 0.55)        # light gathers at the poles
            for half, sh in ((right, "#000000"), (left, "#FFFFFF")):
                p = _page_clip([top] + half + [tip], W, H)
                if p is not None:
                    doc.add("Net", Shape(p, fill=mix(c, sh, fold)))
    for e in (-1, 1):                                                         # the poles themselves
        px, py = (W / 2, H / 2 + e * gap) if up else (W / 2 + e * gap, H / 2)
        doc.add("Net", Shape(circle(px, py, gap * 0.02), fill=mix(_at(cols, turn + along + run), "#FFFFFF", 0.6)))
    seal(doc, W, H)
    title = f"{name} Field Between Two Glowing Poles, Curved Scale Pattern Like Magnetic Field Lines, Op Art Symmetry Abstract Background"
    return doc, _say("twin_poles", "Twin Pole Field", title, [f"{name} Magnetic Field Pattern", "Curved Scales Between Two Points", "Two Pole Op Art"],
                     "A net of curves running from one point to another, every mesh a shaded scale.", ["magnetic field", "field lines", "poles", "scales", "op art", "energy", "symmetry", "glow", "physics", name.lower()], cols, bg)


def hoop_halo(rng, W, H, pal=None):
    name, cols = _round(rng)
    cols = [mix(c, "#FFFFFF", 0.32) for c in cols]
    bg = rng.choice([INK, "#05060F", "#0D0716"])
    n = _many(rng.choice([72, 96, 120, 150]), 24)
    m = min(W, H)
    lobes = rng.choice([0, 0, 2, 3, 4, 5, 6])
    eye = rng.uniform(0.07, 0.3)                                              # the dark eye, as a share of the whole
    r = m * 0.46 * (1 + eye) / 2
    ring = m * 0.46 - r
    wob = rng.uniform(0.10, 0.24) if lobes else 0.0
    rounds, turn = rng.choice([1, 1, 2]), rng.random()
    wide = m * rng.uniform(0.0011, 0.0019) * params.get().stroke
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Hoops")
    for i in range(n):
        a = TAU * i / n
        q = r * (1 - wob * (0.5 + 0.5 * math.cos(lobes * a))) if lobes else r
        doc.add("Hoops", Shape(circle(W / 2 + math.cos(a) * ring, H / 2 + math.sin(a) * ring, q), stroke=_at(cols, turn + rounds * i / n + run), width=wide))
    title = f"{name} Halo of Fine Hoops Around a Dark Eye, {f'{lobes} Fold ' if lobes else ''}Spirograph Line Art, Glowing Circles on Black, Minimal Abstract Background"
    return doc, _say("hoop_halo", "Halo of Hoops", title, [f"{name} Hoop Halo", "Fine Line Circle Halo", "Spirograph Ring"],
                     "Fine hoops standing round a ring, whose edges draw a halo.", ["halo", "hoops", "circles", "spirograph", "line art", "fine lines", "ring", "eclipse", "minimal", name.lower()], cols, bg)


def turned_rings(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = rng.random() < 0.5
    bg = INK if dark else rng.choice([PAPER, "#FFFFFF", "#E9EBF2"])
    k = _many(rng.choice([4, 6, 9, 13]), 3)
    n = 180
    sweeps = rng.choice([1, 2, 2, 3])
    off, more = rng.uniform(0.03, 0.14) * rng.choice([-1, 1]), rng.uniform(0.0, 0.02)
    hole, turn = rng.choice([0.0, 0.0, 0.12, 0.3]), rng.random()
    crop = rng.random() < 0.3                                                 # so large that it runs off the page
    speeds = [rng.choice([-2, -1, 1, 1, 2]) for _ in range(k)]
    grow = rng.choice([1.0, 0.75, 1.35])
    m = min(W, H)
    R = math.hypot(W, H) * 0.56 if crop else m * 0.44
    cx, cy = (W * rng.uniform(0.3, 0.7), H * rng.uniform(0.3, 0.7)) if crop else (W / 2, H / 2)
    if crop:
        R *= 1.35
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Rings")
    for j in range(k):
        r0, r1 = (R * (hole + (1 - hole) * (q / k) ** grow) for q in (j, j + 1))
        at = turn + j * off + j * j * more
        for i in range(n):
            a0, a1 = TAU * i / n, TAU * (i + (1.7 if i < n - 1 else 1)) / n      # (under the next one, so no seam shows)
            f = (sweeps * i / n + at + speeds[j] * run)
            pts = [(cx + math.cos(a) * r, cy + math.sin(a) * r) for a, r in ((a0, r1), (a1, r1), (a1, r0), (a0, r0))][:4 if r0 > 0 else 3]
            p = _page_clip(pts, W, H)
            if p is not None:
                doc.add("Rings", Shape(p, fill=_at(cols, f)))
    seal(doc, W, H)
    title = f"{name} Color Dial of {k} Turned Rings, Shifted Conic Gradient Disc, Kinetic Geometric Art, {'Dark' if dark else 'Light'} Abstract Background"
    return doc, _say("turned_rings", "Dial of Turned Rings", title, [f"{name} Ring Dial", "Shifted Conic Gradient Rings", "Kinetic Color Disc"],
                     "Rings cut from one sweep of colour, each turned further than the last.", ["rings", "dial", "disc", "conic gradient", "kinetic", "concentric", "circle", "color wheel", "spectrum", name.lower()], cols, bg)


def _outline(kind, n=96):
    """A closed outline about one unit wide: a soft square, a triangle, a hexagon, a circle or a pill."""
    out = []
    for i in range(n):
        a = TAU * i / n
        c, s = math.cos(a), math.sin(a)
        if kind == "circle":
            r = 1.0
        elif kind == "square":
            r = (abs(c) ** 5 + abs(s) ** 5) ** (-1 / 5) * 0.86
        elif kind == "pill":
            r = (abs(c / 0.62) ** 4 + abs(s) ** 4) ** (-1 / 4)
        else:
            q = {"triangle": 3, "hexagon": 6}[kind]
            b = (a + math.pi / 2) % (TAU / q) - math.pi / q
            r = min(1.0, math.cos(math.pi / q) / math.cos(b) * (0.86 if q == 6 else 1) + 0.10)
        out.append((c * r, s * r))
    return out


def wire_solids(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = rng.random() < 0.75
    bg = INK if dark else PAPER
    cols = [mix(c, "#FFFFFF", 0.35) if dark else mix(c, "#000000", 0.18) for c in cols]
    kind = rng.choice(["square", "circle", "triangle", "hexagon", "pill"])
    n = _many(rng.choice([34, 46, 60, 80]), 12)
    m = min(W, H)
    spin, shrink = rng.choice([0, 0, rng.uniform(-1.4, 1.4)]), rng.choice([1.0, 1.0, rng.uniform(0.3, 0.7)])
    ang, bend, reach = rng.uniform(0, TAU), rng.choice([0, rng.uniform(-1.6, 1.6)]), rng.uniform(0.5, 0.95)
    r, tilt, base = m * rng.uniform(0.21, 0.28), rng.uniform(0.6, 1.0), rng.uniform(0, TAU)
    span, turn = rng.uniform(0.35, 0.9), rng.random()
    wide = m * rng.uniform(0.0016, 0.0030) * params.get().stroke
    run, sway = _run(), 0.35 * anim.wave(1)
    shape = _outline(kind)
    x = y = 0.0
    path = []
    for i in range(n):
        path.append((x, y))
        a = ang + (bend + sway) * i / n
        x, y = x + math.cos(a) * m * reach / n, y + math.sin(a) * m * reach / n
    copies = []
    for i, (px, py) in enumerate(path):
        t = i / (n - 1)
        s, b = r * (1 + (shrink - 1) * t), base + spin * t
        copies.append([(px + (u * math.cos(b) - v * math.sin(b)) * s, py + (u * math.sin(b) + v * math.cos(b)) * s * tilt) for u, v in shape])
    xs, ys = [p[0] for c in copies for p in c], [p[1] for c in copies for p in c]
    fit = min(W * 0.84 / (max(xs) - min(xs)), H * 0.84 / (max(ys) - min(ys)), 1.5)
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    doc = Doc(W, H, bg)
    doc.layer("Solid")
    for i, c in enumerate(copies):
        pts = [(W / 2 + (px - mx) * fit, H / 2 + (py - my) * fit) for px, py in c]
        doc.add("Solid", Shape(polygon(pts), fill=bg, stroke=_at(cols, turn + span * i / n + run), width=wide, join="round"))
    nm = {"square": "Soft Square", "circle": "Circle", "triangle": "Triangle", "hexagon": "Hexagon", "pill": "Pill"}[kind]
    title = f"{name} Line Solid Made From a Repeated {nm} Outline, {'Bent ' if bend else ''}3D Wire Extrusion, Fine Line Geometric Art on {'Black' if dark else 'White'}"
    return doc, _say("wire_solids", "Wire Line Solid", title, [f"{name} {nm} Extrusion", "Repeated Outline Solid", "3D Line Art Shape"],
                     "One outline repeated along a path until it reads as a solid.", ["line art", "wireframe", "extrusion", "3d", "outline", "repeated", nm.lower(), "fine lines", "minimal", "techno", name.lower()], cols, bg)


def disc_rows(rng, W, H, pal=None):
    name, cols = _round(rng)
    bg = rng.choice([INK, PAPER])
    m = min(W, H)
    rows = max(2, int(round(rng.choice([3, 4, 5, 7]) * H / m * math.sqrt(params.get().density))))
    dia = H / rows
    step = dia * rng.choice([0.2, 0.28, 0.36, 0.5])
    span, slip, turn = rng.uniform(0.5, 1.0), rng.uniform(0.06, 0.3), rng.random()
    split = rng.random() < 0.55                                               # each disc in a light and a darker half
    back = rng.random() < 0.75
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Discs")
    n = int((W + 2 * dia) / step) + 1
    for j in range(rows):
        flip = back and j % 2
        cy = (j + 0.5) * dia
        for i in range(n):
            x = -dia / 2 + i * step
            cx = W - x if flip else x
            c = _at(cols, turn + span * x / W + slip * j + run)
            if not split:
                doc.add("Discs", Shape(circle(cx, cy, dia * 0.6), fill=c))
                continue
            for up, sh in ((-1, "#FFFFFF"), (1, "#000000")):
                pts = [(cx + math.cos(a) * dia * 0.6, cy + up * math.sin(a) * dia * 0.6) for a in [math.pi * q / 36 for q in range(37)]]
                doc.add("Discs", Shape(polygon(pts), fill=mix(c, sh, 0.15)))
    title = f"{name} Rows of Overlapping Discs, Stepped Color Gradient Circles {'Running Back and Forth' if back else 'in Rows'}, Bold Retro Geometric Background"
    return doc, _say("disc_rows", "Rows of Stepped Discs", title, [f"{name} Disc Rows", "Overlapping Circle Gradient", "Stepped Color Scallops"],
                     "Rows of overlapping discs that step through the colours.", ["discs", "circles", "rows", "scallops", "overlapping", "stepped", "color steps", "retro", "pattern", name.lower()], cols, bg)


STYLES = {"circle_bloom": "Petals between circles (rosette, lotus)", "twin_poles": "Field of scales between two poles", "hoop_halo": "Halo of fine hoops",
          "turned_rings": "Dial of turned color rings", "wire_solids": "Solids from repeated outlines", "disc_rows": "Rows of stepped discs"}
GENERATORS = {k: globals()[k] for k in STYLES}
