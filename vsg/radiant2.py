"""More radiant geometry (general constructions, not copies of any work):
  spin_halo    - polygons stacked round a dark disc, each a little smaller and turned further: a glow that spins
  star_petals  - a star of petals, every petal a nest of coloured bands
  mirror_prism - a net of triangles in a kaleidoscope: every facet is mirrored twelve times round the middle
  beam_rods    - a grid of glowing rods that run back to one vanishing point
  ring_blocks  - rings of blocks that turn against each other
  wing_fans    - two mirrored fans of feathers, stepped in colour from the root to the tip
  swirl_bloom  - the petals between circles, wound up into a whirl
  pole_garden  - the net of curves between four or six poles
In videos the parts turn or the colours run; every movement comes back to where it began."""
import cmath
import math
import random

from . import anim
from .core import Doc, Shape, circle, mix, polygon
from .radiant import INK, PAPER, TAU, _at, _many, _net, _page_clip, _pick, _round, _run, _say
from .retro3d import seal


def _ngon(cx, cy, r, n, a):
    return polygon([(cx + r * math.cos(a + TAU * i / n), cy + r * math.sin(a + TAU * i / n)) for i in range(n)])


def spin_halo(rng, W, H, pal=None):
    name, cols = _round(rng)
    bg = rng.choice([INK, "#050510", "#0B0612"])
    m = min(W, H)
    n = _many(rng.choice([54, 72, 90, 120]), 20)
    sides = int(_pick("rad_sides", rng.choice([3, 4, 4, 5, 6])))
    eye = m * rng.uniform(0.10, 0.19)
    step = rng.choice([-1, 1]) * rng.uniform(0.35, 1.1) * TAU / sides / n * rng.choice([1, 2, 3])
    span, turn, bow = rng.uniform(0.3, 0.8), rng.random(), rng.uniform(1.3, 2.1)
    run = _run()
    r1, r0 = m * 0.49, eye / math.cos(math.pi / sides) * 1.01
    doc = Doc(W, H, bg)
    doc.layer("Halo")
    for i in range(n):
        t = i / (n - 1)
        r = r1 + (r0 - r1) * t ** (1 / bow)
        c = _at(cols, turn + span * t + run)
        c = mix(bg, c, min(1.0, 0.04 + 1.25 * t)) if t < 0.77 else mix(c, "#FFFFFF", (t - 0.77) / 0.23)
        doc.add("Halo", Shape(_ngon(W / 2, H / 2, r, sides, step * i + TAU / sides * run), fill=mix(c, "#000000", 0.10) if i % 2 else c))
    doc.add("Halo", Shape(circle(W / 2, H / 2, eye), fill=bg))
    title = f"{name} Spinning Halo Around a Dark Disc, Glowing Eclipse Made of Turned {({3: 'Triangles', 4: 'Squares', 5: 'Pentagons', 6: 'Hexagons'})[sides]}, Light Vortex Abstract Background"
    return doc, _say("spin_halo", "Spinning Eclipse Halo", title, [f"{name} Eclipse Halo", "Spinning Light Vortex", "Glowing Ring on Black"], "Polygons stacked round a dark disc, each smaller and turned further.",
                     ["eclipse", "halo", "vortex", "spin", "glow", "ring", "black hole", "light", "space", name.lower()], cols, bg)


def star_petals(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = _pick("rad_back", "dark" if rng.random() < 0.7 else "light") == "dark"
    bg = INK if dark else PAPER
    m = min(W, H)
    n = _many(rng.choice([8, 10, 12, 16]), 5)
    bands = rng.choice([5, 6, 8, 10])
    kind = _pick("rad_petal", rng.choice(["round", "point", "flare"]))
    layers = rng.choice([1, 2, 2, 3])
    hole, span, turn = rng.uniform(0.04, 0.12), rng.uniform(0.4, 1.0), rng.random()
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Petals")
    R = m * 0.475

    def petal(L, half, q, a):
        """One petal along the angle a; q: the size of this band inside it."""
        r0 = R * hole
        pts = []
        for z in (-1, 1):
            side = []
            for j in range(19):
                t = j / 18
                w = {"round": math.sin(math.pi * t ** 1.25) ** 0.8 if t < 1 else 0, "point": math.sin(math.pi * t ** 0.85) ** 1.15 if t < 1 else 0, "flare": (0.08 + 0.92 * t ** 0.9) * (1.0 if t < 1 else 0.96)}[kind]
                u, v = r0 + (L - r0) * t * q, half * w * q ** 0.85 * z
                side.append((u, v))
            pts += side if z < 0 else side[::-1]
        if kind == "flare":                                                   # a cut, slightly rounded end
            u, v = pts[18]
            pts[19:19] = [(u + (L - r0) * 0.05 * q * math.cos(math.pi * s / 16), v * -math.sin(math.pi * s / 16)) for s in range(-7, 8)]
        c, s = math.cos(a), math.sin(a)
        return polygon([(W / 2 + u * c - v * s, H / 2 + u * s + v * c) for u, v in pts])

    for lay in range(layers):
        L = R * (1 - 0.24 * lay)
        half = L * math.sin(math.pi / n) * {"round": 0.86, "point": 0.80, "flare": 0.62}[kind] * (0.95 if lay else 1.0)
        for i in range(n):
            a = TAU * (i + 0.5 * (lay % 2)) / n - math.pi / 2 + TAU / n * 0.4 * anim.wave(1) * (1 if lay % 2 == 0 else -1)
            for b in range(bands):
                c = _at(cols, turn + span * b / bands + 0.27 * lay + run)
                doc.add("Petals", Shape(petal(L, half, 1 - 0.86 * b / bands, a), fill=c))
    doc.add("Petals", Shape(circle(W / 2, H / 2, R * hole * 1.02), fill=bg))
    seal(doc, W, H)
    title = f"{name} Star Flower With {n} Petals in Nested Color Bands, Radial Geometric Burst, Retro Kaleidoscope Emblem on {'Black' if dark else 'White'}"
    return doc, _say("star_petals", "Star of Banded Petals", title, [f"{name} Star Flower", "Nested Petal Burst", "Radial Color Bloom"], "A star of petals, every petal a nest of coloured bands.",
                     ["flower", "petals", "star", "burst", "radial", "kaleidoscope", "retro", "bands", "emblem", name.lower()], cols, bg)


def mirror_prism(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = rng.random() < 0.75
    bg = "#0A0B14" if dark else "#F1EEE8"
    m = min(W, H)
    s = m / rng.choice([7, 9, 11]) / _many(100, 25) ** 0.5 * 10
    h = s * math.sqrt(3) / 2
    salt, turn, span = rng.randrange(1 << 30), rng.random(), rng.uniform(0.25, 0.8)
    split, empty = rng.uniform(0.15, 0.4), rng.uniform(0.0, 0.14)
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Facets")

    def seed(x, y):
        """The same number for all twelve mirrored places."""
        r, a = math.hypot(x, y), math.atan2(y, x) % (math.pi / 3)
        a = min(a, math.pi / 3 - a)
        return random.Random(salt * 1009 + round(r * math.cos(a) / s * 12) * 7919 + round(r * math.sin(a) / s * 12)), r

    def facet(P, depth=0):
        x, y = sum(p[0] for p in P) / 3, sum(p[1] for p in P) / 3
        g, r = seed(x, y)
        if depth < 2 and g.random() < split:
            a, b, c = P
            ab, bc, ca = [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for p, q in ((a, b), (b, c), (c, a))]
            for T in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)):
                facet(T, depth + 1)
            return
        if g.random() < empty:
            return
        base = _at(cols, turn + span * r / m + 0.16 * g.random() + run)
        base = mix(base, "#FFFFFF" if g.random() < 0.5 else "#000000", 0.38 * g.random())
        way = g.choice(["three", "three", "nest", "flat"])
        T = [(W / 2 + p, H / 2 + q) for p, q in P]
        if way == "flat":
            doc.add("Facets", Shape(polygon(T), fill=base))
            return
        c = (W / 2 + x, H / 2 + y)
        if way == "nest":
            for i in range(5):
                q = 1 - i / 5
                doc.add("Facets", Shape(polygon([(c[0] + (u - c[0]) * q, c[1] + (v - c[1]) * q) for u, v in T]), fill=mix(base, "#FFFFFF" if dark else "#000000", 0.13 * i)))
            return
        for i in range(3):                                                    # a low pyramid with the light in the middle of the page
            u, v = T[i], T[(i + 1) % 3]
            d = math.hypot((u[0] + v[0]) / 2 - W / 2, (u[1] + v[1]) / 2 - H / 2) - r
            q = max(-1.0, min(1.0, d / (s * 0.29 / 2 ** depth)))
            doc.add("Facets", Shape(polygon([u, v, c]), fill=mix(base, "#FFFFFF" if q < 0 else "#000000", 0.30 * abs(q))))

    J, I = int(H / 2 / h) + 2, int(W / 2 / s) + 2
    for j in range(-J, J):
        for i in range(-I - J, I + J):
            x, y = i * s + j * s / 2, j * h
            for P in (((x, y), (x + s, y), (x + s / 2, y + h)), ((x + s, y), (x + s * 1.5, y + h), (x + s / 2, y + h))):
                if max(p[0] for p in P) > -W / 2 and min(p[0] for p in P) < W / 2 and max(p[1] for p in P) > -H / 2 and min(p[1] for p in P) < H / 2:
                    facet(P)
    seal(doc, W, H)
    title = f"{name} Prism Kaleidoscope of Mirrored Triangles, Crystal Facets in Sixfold Symmetry, Geometric Mosaic {'Dark' if dark else 'Light'} Background"
    return doc, _say("mirror_prism", "Mirrored Prism Mosaic", title, [f"{name} Triangle Kaleidoscope", "Crystal Facet Mosaic", "Sixfold Prism Pattern"], "A net of triangles in a kaleidoscope, every facet mirrored round the middle.",
                     ["kaleidoscope", "triangles", "prism", "crystal", "facets", "mosaic", "symmetry", "sacred geometry", "mirror", name.lower()], cols, bg)


def beam_rods(rng, W, H, pal=None):
    name, cols = _round(rng)
    bg = INK
    m = min(W, H)
    short = _many(rng.choice([4, 5, 6, 8]), 2)
    gap = m / (short + 0.6)
    nx, ny = max(2, int(W / gap - 0.3)), max(2, int(H / gap - 0.3))
    shape = _pick("rad_end", rng.choice(["round", "round", "square", "ring"]))
    vx, vy = W * rng.choice([0.5, 0.5, 0.2, 0.8]), H * rng.choice([0.5, 1.15, -0.15, 0.5])
    n, deep, size = 30, rng.uniform(0.3, 0.6), gap * rng.uniform(0.17, 0.27)
    across, turn, span = rng.uniform(0.0, 0.8), rng.random(), rng.uniform(0.25, 0.6)
    run = _run()
    vx, vy = vx + 0.05 * m * anim.wave(1), vy
    doc = Doc(W, H, bg)
    doc.layer("Rods")
    P = [((i - (nx - 1) / 2) * gap + W / 2, (j - (ny - 1) / 2) * gap + H / 2) for j in range(ny) for i in range(nx)]
    P.sort(key=lambda p: -math.hypot(p[0] - vx, p[1] - vy))
    end = (lambda x, y, r: circle(x, y, r)) if shape != "square" else (lambda x, y, r: _ngon(x, y, r * 1.3, 4, math.pi / 4))
    for i in range(n):                                                        # all rods grow towards the eye together
        t = i / (n - 1)
        q = 1 - deep * (1 - t)
        for x, y in P:
            c = _at(cols, turn + across * (x / W + y / H) / 2 + span * t + run)
            c = mix(bg, c, 0.10 + 0.9 * t ** 1.3)
            if i == n - 1:
                c = mix(c, "#FFFFFF", 0.72)
            doc.add("Rods", Shape(end(vx + (x - vx) * q, vy + (y - vy) * q, size * q), fill=c))
    if shape == "ring":
        for x, y in P:
            doc.add("Rods", Shape(circle(x, y, size * 0.62), fill=bg))
    title = f"{name} Glowing Rods Running to a Vanishing Point, Neon Light Beams in Perspective Grid, 3D Extruded {({'round': 'Dots', 'square': 'Squares', 'ring': 'Tubes'})[shape]} on Black Background"
    return doc, _say("beam_rods", "Glowing Rods in Perspective", title, [f"{name} Light Rods", "Neon Perspective Grid", "Extruded Dot Beams"], "A grid of glowing rods that run back to one vanishing point.",
                     ["rods", "beams", "perspective", "vanishing point", "neon", "glow", "3d", "grid", "dots", "techno", name.lower()], cols, bg)


def ring_blocks(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = _pick("rad_back", "dark" if rng.random() < 0.75 else "light") == "dark"
    bg = INK if dark else PAPER
    m = min(W, H)
    k = _many(rng.choice([6, 8, 11, 14]), 3)
    grow = rng.choice([1.0, 1.35, 1.7])
    bands, duty, air = rng.choice([1, 2, 3, 3]), rng.uniform(0.5, 0.8), rng.uniform(0.62, 0.9)
    base = rng.choice([8, 12, 16, 24])
    step, span, turn = rng.choice([0, 0, 2, 4]), rng.uniform(0.3, 1.0), rng.random()
    stagger, mirror = rng.random() < 0.6, rng.random() < 0.3
    ways = [rng.choice([-2, -1, 1, 2]) for _ in range(k)]
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Blocks")
    R, hole = m * 0.47, rng.uniform(0.06, 0.2)
    for j in range(k):
        a0, a1 = (R * (hole + (1 - hole) * (q / k) ** grow) for q in (j, j + 1))
        a1 = a0 + (a1 - a0) * air
        n = base + step * j
        for i in range(n):
            mid = TAU * (i + (0.5 if stagger and j % 2 else 0) + ways[j] * run) / n - math.pi / 2
            half = math.pi / n * duty
            for b in range(bands):
                r0, r1 = a0 + (a1 - a0) * b / bands, a0 + (a1 - a0) * (b + 1) / bands
                g = [mid - half + 2 * half * q / 8 for q in range(9)]
                w = abs(2 * (((mid + math.pi / 2) / TAU) % 1) - 1) if mirror else 0
                c = _at(cols, turn + span * (j + b / bands) / k + 0.5 * w + run)
                doc.add("Blocks", Shape(polygon([(W / 2 + r1 * math.cos(a), H / 2 + r1 * math.sin(a)) for a in g] + [(W / 2 + r0 * math.cos(a), H / 2 + r0 * math.sin(a)) for a in g[::-1]]), fill=c))
    seal(doc, W, H)
    title = f"{name} Rings of Radial Blocks, Concentric Segments in Color Steps, Futuristic Circular Tech Emblem on {'Black' if dark else 'White'}, Abstract Geometric Art"
    return doc, _say("ring_blocks", "Rings of Color Blocks", title, [f"{name} Block Rings", "Radial Segment Circle", "Circular Tech Emblem"], "Rings of blocks that step through the colours.",
                     ["rings", "blocks", "segments", "radial", "concentric", "circle", "tech", "hud", "emblem", name.lower()], cols, bg)


def wing_fans(rng, W, H, pal=None):
    name, cols = _round(rng)
    bg = INK
    n = _many(rng.choice([14, 18, 24, 30]), 8)
    bend, rows = rng.uniform(0.35, 0.85) * rng.choice([-1, 1]), rng.choice([7, 9, 12])
    slip, span, turn, lean = rng.uniform(0.25, 1.1), rng.uniform(0.45, 1.0), rng.random(), rng.uniform(0.1, 0.4)
    fold = rng.uniform(0.12, 0.26)
    flat = rng.random() < 0.3
    cy = H * (0.5 if flat else rng.uniform(0.36, 0.64))
    R = math.hypot(W, H) * 0.72
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Feathers")

    def at(i, t):
        """Along the edge between two feathers: i of n from straight up to straight down."""
        a = math.pi * i / n
        a += bend * math.sin(2 * a) * t ** 0.8
        return math.sin(a) * R * t, -math.cos(a) * R * t

    T, L = 10, []
    for i in range(n):
        up = math.cos(math.pi * (i + 0.5) / n)
        for j in range(rows):
            t0, t1 = (j / rows) ** 1.25, ((j + 1) / rows) ** 1.25
            c = _at(cols, turn + span * j / rows + slip * i / n + lean * abs(up) + run)
            q = [t0 + (t1 - t0) * z / T for z in range(T + 1)]
            tip = t1 + (t1 - t0) * 0.35
            for lo, hi, sh in ((0.0, 0.5, "#FFFFFF"), (0.5, 1.0, "#000000")):
                one, two = [at(i + lo, t) for t in q], [at(i + hi, t) for t in q]
                (two if hi == 0.5 else one).append(at(i + 0.5, tip))
                for z in (-1, 1):
                    p = _page_clip([(W / 2 + z * x, cy + y) for x, y in one + two[::-1]], W, H)
                    if p is not None:
                        L.append((j, p, mix(c, sh, fold)))
    for _j, p, c in sorted(L, key=lambda r: -r[0]):                           # the inner rows lie over the outer ones
        doc.add("Feathers", Shape(p, fill=c))
    seal(doc, W, H)
    title = f"{name} Mirrored Wings of Curved Feathers, Symmetrical Fan of Color Steps, Radiant Geometric Butterfly Shape, Art Deco Abstract Background"
    return doc, _say("wing_fans", "Mirrored Feather Fans", title, [f"{name} Geometric Wings", "Symmetrical Feather Fan", "Radiant Wing Pattern"], "Two mirrored fans of feathers, stepped in colour from the root to the tip.",
                     ["wings", "feathers", "fan", "butterfly", "symmetry", "mirror", "art deco", "radial", "peacock", name.lower()], cols, bg)


def swirl_bloom(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = _pick("rad_back", "dark" if rng.random() < 0.7 else "light") == "dark"
    bg = INK if dark else PAPER
    full = _pick("rad_page", "full" if rng.random() < 0.4 else "round") == "full"
    n = 2 * (_many(rng.choice([20, 26, 32, 40]), 12) // 2)
    wind = rng.uniform(0.6, 1.5) * rng.choice([-1, 1])
    span, turn, lean = rng.uniform(0.5, 1.2), rng.random(), rng.uniform(0.1, 0.5)
    fold = rng.uniform(0.12, 0.28)
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Petals")
    m = min(W, H)
    R = math.hypot(W, H) * 0.52 if full else m * 0.46

    def node(a, d):
        r, t = math.cos(math.pi * d / n), TAU * (a + d / 2 * (1 + wind)) / n
        return W / 2 + math.cos(t) * r * R, H / 2 + math.sin(t) * r * R

    for d in range(n // 2 - 1):
        for a in range(n):
            top, right, tip, left = _net(node, a, d)
            c = _at(cols, turn + span * d / (n / 2) + lean * (0.5 + 0.5 * math.sin(TAU * a / n)) + run)
            for half, sh in ((right, "#000000"), (left, "#FFFFFF")):
                p = _page_clip([top] + half + [tip], W, H)
                if p is not None:
                    doc.add("Petals", Shape(p, fill=mix(c, sh, fold)))
    seal(doc, W, H)
    title = f"{name} Whirling Petal Rosette, Spiral Flower of Folded Blades, {'Full Page' if full else 'Round'} Geometric Swirl, Radiant Abstract {'Dark' if dark else 'Light'} Background"
    return doc, _say("swirl_bloom", "Whirling Petal Bloom", title, [f"{name} Spiral Flower", "Whirling Petal Rosette", "Geometric Swirl"], "The petals between circles, wound up into a whirl.",
                     ["swirl", "spiral", "petals", "flower", "whirl", "rosette", "radial", "vortex", "pinwheel", name.lower()], cols, bg)


def pole_garden(rng, W, H, pal=None):
    name, cols = _round(rng)
    bg = INK
    n = 2 * (_many(rng.choice([20, 26, 32]), 12) // 2)
    p = 2 if _pick("rad_count", rng.choice(["four", "four", "six"])) == "four" else 3
    m = min(W, H)
    gap = m * rng.uniform(0.27, 0.36)
    spin = 0 if rng.random() < 0.6 else math.pi / (2 * p)
    along, turn, fold = rng.uniform(0.4, 1.0), rng.random(), rng.uniform(0.12, 0.28)
    step = math.pi / n
    rows = 2 * int(2.0 / step)
    run = _run()
    doc = Doc(W, H, mix(_at(cols, turn + run), "#000000", fold / 2))          # far out the meshes end in one colour
    doc.layer("Net")

    def flat(a, d):
        w = complex((d - rows) * step, TAU * (a + d / 2) / n)
        return cmath.sinh(w / 2) / cmath.cosh(w / 2)

    for d in range(2 * rows):
        for a in range(n):
            far = abs(((a + d / 2) / n) % 1.0 - 0.5) * 2 * n
            if abs(d + 1 - rows) + far < 1.02:                                # the mesh round the point that lies endlessly far away
                continue
            top, right, tip, left = _net(flat, a, d)
            mid = cmath.exp(cmath.log(flat(a - 0.5, d + 1)) / p)
            u = (d + 1 - rows) / rows
            c = _at(cols, turn + along * abs(u) + run)
            c = mix(c, "#FFFFFF", 0.6 * max(0.0, abs(u) - 0.5) / 0.5)

            def root(z):
                """The p-th root next to the middle of the mesh (there are p to choose from)."""
                if abs(z) < 1e-9:
                    return 0j
                q = cmath.exp(cmath.log(z) / p)
                return max((q * cmath.exp(1j * TAU * g / p) for g in range(p)), key=lambda v: (v * mid.conjugate()).real)
            R1, R2 = [root(z) for z in [top] + right + [tip]], [root(z) for z in [top] + left + [tip]]
            for g in range(p):
                t = cmath.exp(1j * (TAU * g / p + spin)) * gap
                for L, sh in ((R1, "#000000"), (R2, "#FFFFFF")):
                    P = _page_clip([(W / 2 + (z * t).real, H / 2 + (z * t).imag) for z in L], W, H)
                    if P is not None:
                        doc.add("Net", Shape(P, fill=mix(c, sh, fold)))
    seal(doc, W, H)
    count = "Four" if p == 2 else "Six"
    title = f"{name} Field Lines Between {count} Glowing Poles, Curved Scale Lattice With Lens Shapes, Symmetrical Op Art Energy Pattern, Abstract Background"
    return doc, _say("pole_garden", f"Field Between {count} Poles", title, [f"{name} {count} Pole Field", "Magnetic Scale Lattice", "Glowing Energy Symmetry"], "A net of curves between several poles, every mesh a shaded scale.",
                     ["magnetic field", "field lines", "poles", "scales", "op art", "energy", "symmetry", "glow", "lattice", name.lower()], cols, bg)


STYLES = {"spin_halo": "Spinning halo round a dark disc", "star_petals": "Star of banded petals", "mirror_prism": "Kaleidoscope of prism triangles", "beam_rods": "Glowing rods to a vanishing point",
          "ring_blocks": "Turning rings of color blocks", "wing_fans": "Mirrored feather fans", "swirl_bloom": "Whirling petal bloom", "pole_garden": "Field of scales between four or six poles"}
GENERATORS = {k: globals()[k] for k in STYLES}

_BACK = ("rad_back", "Ground", {"auto": "Random", "dark": "Dark", "light": "Light"})
OPTIONS = (
    (("spin_halo",), [("rad_sides", "Made of", {"auto": "Random", "3": "Triangles", "4": "Squares", "5": "Pentagons", "6": "Hexagons"})]),
    (("star_petals",), [("rad_petal", "Petals", {"auto": "Random", "round": "Round", "point": "Pointed", "flare": "Cut off"}), _BACK]),
    (("beam_rods",), [("rad_end", "Ends", {"auto": "Random", "round": "Round", "square": "Square", "ring": "Open tubes"})]),
    (("ring_blocks",), [_BACK]),
    (("swirl_bloom",), [("rad_page", "On the page", {"auto": "Random", "round": "One round shape", "full": "Fills the page"}), _BACK]),
    (("pole_garden",), [("rad_count", "Poles", {"auto": "Random", "four": "Four", "six": "Six"})]),
)
