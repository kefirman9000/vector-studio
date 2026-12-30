"""Varieties of the radiant styles, many to a page (general constructions, not copies of any work):
  halo_garden   - spinning halos side by side, every one with other corners
  star_garden   - a field of banded stars and flowers, large and small
  mirror_square - the prism kaleidoscope in squares, mirrored eight times
  beam_burst    - stars, crosses, triangles or rings that fly out of the middle and leave trails of light
  deco_fans     - rows of overlapping fans with banded feathers
  whirl_garden  - petal whirls packed close, turning left and right
  spiral_blocks - blocks that grow along the arms of a spiral
  love_burst    - hearts flying out of the middle (Valentine's Day)
  love_spiral   - hearts along a sunflower spiral (Valentine's Day)
In videos the parts turn or the colours run; every movement comes back to where it began."""
import math
import random

from . import anim, params
from .core import Doc, Shape, circle, mix, polygon
from .radiant import INK, LOVE_TAGS, NIGHT, PAPER, TAU, _at, _heart, _love_round, _many, _page_clip, _pick, _round, _run, _say
from .radiant2 import _ngon
from .retro3d import seal


def _ring(cx, cy, r, f, n=60):
    return polygon([(cx + r * f(TAU * i / n) * math.cos(TAU * i / n), cy + r * f(TAU * i / n) * math.sin(TAU * i / n)) for i in range(n)])


def _staggered(W, H, across, edge=0.0):
    """Places in staggered rows that fill the page: [(x, y, column, row)], and the distance between them."""
    d = W / across
    v = d * math.sqrt(3) / 2
    rows = max(1, round(H / v))
    v = H / rows
    return [((i + (0.5 if j % 2 == 0 else 0.0)) * d, (j + 0.5) * v, i, j) for j in range(rows) for i in range(across + (1 if j % 2 else 0))], min(d, v * 1.12)


def halo_garden(rng, W, H, pal=None):
    name, cols = _round(rng)
    bg = rng.choice([INK, "#050510", "#0B0612"])
    m = min(W, H)
    P, d = _staggered(W, H, max(2, round(W / m * _many(rng.choice([2, 3, 4]), 1))))
    n = 40 if len(P) < 12 else 28
    kind, span, slip, turn = rng.choice([0, 3, 4, 5, 6]), rng.uniform(0.3, 0.7), rng.uniform(0.04, 0.17), rng.random()
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Halos")
    for x, y, i, j in P:
        sides = kind or rng.choice([3, 4, 5, 6])
        R, eye = d * 0.52, d * rng.uniform(0.09, 0.15)
        r0 = eye / math.cos(math.pi / sides) * 1.01
        step = (1 if (i + j) % 2 else -1) * TAU / sides / n * rng.uniform(0.8, 2.0)
        for q in range(n):
            t = q / (n - 1)
            c = _at(cols, turn + span * t + slip * (i + 2 * j) + run)
            c = mix(bg, c, min(1.0, 0.06 + 1.3 * t)) if t < 0.8 else mix(c, "#FFFFFF", (t - 0.8) / 0.2)
            doc.add("Halos", Shape(_ngon(x, y, R + (r0 - R) * t ** 0.6, sides, step * q + TAU / sides * run), fill=mix(c, "#000000", 0.1) if q % 2 else c))
        doc.add("Halos", Shape(circle(x, y, eye), fill=bg))
    title = f"{name} Pattern of Spinning Light Halos, Rows of Glowing Vortex Rings on Black, Hypnotic Eclipse Grid, Abstract Neon Background"
    return doc, _say("halo_garden", "Grid of Spinning Halos", title, [f"{name} Halo Pattern", "Glowing Vortex Grid", "Hypnotic Light Rings"], "Spinning halos side by side on a dark page.",
                     ["halo", "vortex", "eclipse", "pattern", "grid", "glow", "neon", "spin", "hypnotic", name.lower()], cols, bg)


def _bloom(doc, layer, x, y, R, n, kind, bands, cols, at, span, a0, hole):
    """One flower of n petals, every petal a nest of bands."""
    for i in range(n):
        a = a0 + TAU * i / n
        c, s = math.cos(a), math.sin(a)
        for b in range(bands):
            q = 1 - 0.85 * b / bands
            pts = []
            for z in (-1, 1):
                side = []
                for j in range(13):
                    t = j / 12
                    w = math.sin(math.pi * t ** (1.25 if kind == "round" else 0.8)) ** (0.8 if kind == "round" else 1.15) if t < 1 else 0
                    u, v = R * (hole + (1 - hole) * t * q), z * R * math.sin(math.pi / n) * 0.86 * w * q ** 0.85
                    side.append((x + u * c - v * s, y + u * s + v * c))
                pts += side if z < 0 else side[::-1]
            doc.add(layer, Shape(polygon(pts), fill=_at(cols, at + span * b / bands)))


def star_garden(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = _pick("rad_back", "dark" if rng.random() < 0.6 else "light") == "dark"
    bg = INK if dark else PAPER
    m = min(W, H)
    P, d = _staggered(W, H, max(2, round(W / m * _many(rng.choice([3, 4, 5]), 2))))
    span, slip, turn, mixed = rng.uniform(0.3, 0.8), rng.uniform(0.07, 0.3), rng.random(), rng.random() < 0.7
    one = (rng.choice([6, 8, 10, 12]), rng.choice(["round", "point"]), rng.choice([4, 5, 6]))
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Flowers")
    for x, y, i, j in P:
        n, kind, bands = (rng.choice([6, 7, 8, 10, 12]), rng.choice(["round", "point"]), rng.choice([4, 5, 6])) if mixed else one
        at = turn + slip * (i + 2 * j) + run
        sway = 0.3 * TAU / n * anim.wave(1) * (1 if (i + j) % 2 else -1)
        _bloom(doc, "Flowers", x, y, d * 0.49, n, kind, bands, cols, at, span, sway - math.pi / 2, 0.06)
        _bloom(doc, "Flowers", x, y, d * 0.27, n, kind, 3, cols, at + 0.45, span * 0.6, math.pi / n - sway - math.pi / 2, 0.1)
        doc.add("Flowers", Shape(circle(x, y, d * 0.05), fill=_at(cols, at + 0.25)))
    for x, y, i, j in P:                                                      # small ones in the gaps
        if y + d * 0.58 < H + d * 0.2:
            _bloom(doc, "Flowers", x, y + d * 0.58, d * 0.115, 6, "round", 2, cols, turn + slip * (i + 2 * j) + 0.5 + run, 0.3, 0.0, 0.05)
    title = f"{name} Flower Pattern in Nested Color Bands, Geometric Star Blossoms, Retro Seventies Floral Mosaic on {'Black' if dark else 'White'} Background"
    return doc, _say("star_garden", "Field of Banded Stars", title, [f"{name} Star Flowers", "Banded Blossom Pattern", "Retro Geometric Floral"], "A field of banded stars and flowers.",
                     ["flowers", "stars", "pattern", "floral", "retro", "seventies", "bands", "mosaic", "blossom", name.lower()], cols, bg)


def mirror_square(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = rng.random() < 0.7
    bg = "#0A0B14" if dark else "#F1EEE8"
    m = min(W, H)
    s = m / _many(rng.choice([6, 8, 10]), 3)
    salt, turn, span, split, empty = rng.randrange(1 << 30), rng.random(), rng.uniform(0.25, 0.8), rng.uniform(0.2, 0.45), rng.uniform(0, 0.12)
    diamond = rng.random() < 0.4
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Facets")

    def facet(P, depth=0):
        """A right triangle: its long side first, then the corner."""
        x, y = sum(p[0] for p in P) / 3, sum(p[1] for p in P) / 3
        u, v = sorted((abs(x), abs(y)))
        g = random.Random(salt * 1009 + round(u / s * 24) * 7919 + round(v / s * 24))
        r = u + v if diamond else max(u, v)
        if depth < 3 and g.random() < split:
            a, b, c = P
            h = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            facet((a, c, h), depth + 1)
            facet((c, b, h), depth + 1)
            return
        if g.random() < empty:
            return
        base = _at(cols, turn + span * r / m + 0.17 * g.random() + run)
        base = mix(base, "#FFFFFF" if g.random() < 0.5 else "#000000", 0.42 * g.random())
        T = [(W / 2 + p, H / 2 + q) for p, q in P]
        c = (W / 2 + x, H / 2 + y)
        if g.random() < 0.3:
            for i in range(5):
                q = 1 - i / 5
                doc.add("Facets", Shape(polygon([(c[0] + (p - c[0]) * q, c[1] + (k - c[1]) * q) for p, k in T]), fill=mix(base, "#FFFFFF" if dark else "#000000", 0.13 * i)))
            return
        for i in range(3):
            p, k = T[i], T[(i + 1) % 3]
            q = math.hypot((p[0] + k[0]) / 2 - W / 2, (p[1] + k[1]) / 2 - H / 2) - math.hypot(x, y)
            q = max(-1.0, min(1.0, q / (s * 0.25 / 1.41 ** depth)))
            doc.add("Facets", Shape(polygon([p, k, c]), fill=mix(base, "#FFFFFF" if q < 0 else "#000000", 0.26 * abs(q))))

    for j in range(-int(H / 2 / s) - 1, int(H / 2 / s) + 1):
        for i in range(-int(W / 2 / s) - 1, int(W / 2 / s) + 1):
            K = [(i * s, j * s), ((i + 1) * s, j * s), ((i + 1) * s, (j + 1) * s), (i * s, (j + 1) * s)]
            o = ((i + 0.5) * s, (j + 0.5) * s)
            for q in range(4):
                facet((K[q], K[(q + 1) % 4], o))
    seal(doc, W, H)
    title = f"{name} Quilt Kaleidoscope of Mirrored Triangles, Folded Paper Facets in Eightfold Symmetry, Geometric Mosaic {'Dark' if dark else 'Light'} Background"
    return doc, _say("mirror_square", "Mirrored Quilt Mosaic", title, [f"{name} Quilt Kaleidoscope", "Folded Facet Mosaic", "Eightfold Triangle Pattern"], "The prism kaleidoscope in squares, mirrored eight times.",
                     ["kaleidoscope", "quilt", "triangles", "mosaic", "facets", "origami", "symmetry", "tiles", "mirror", name.lower()], cols, bg)


def _end(kind, x, y, r, a):
    if kind == "ring" or kind == "disc":
        return circle(x, y, r)
    if kind == "heart":
        c, s = math.cos(a), math.sin(a)
        return polygon([(x + (u * c - v * s) * r * 1.1, y + (u * s + v * c) * r * 1.1) for u, v in (_heart(TAU * i / 40) for i in range(40))])
    if kind == "triangle":
        return _ngon(x, y, r * 1.25, 3, a)
    if kind == "star":
        return polygon([(x + r * (1.3 if i % 2 == 0 else 0.58) * math.cos(a + i * math.pi / 5), y + r * (1.3 if i % 2 == 0 else 0.58) * math.sin(a + i * math.pi / 5)) for i in range(10)])
    w = r * 0.42
    return polygon([(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in ((-w, -r * 1.15), (w, -r * 1.15), (w, -w), (r * 1.15, -w), (r * 1.15, w), (w, w), (w, r * 1.15), (-w, r * 1.15), (-w, w), (-r * 1.15, w), (-r * 1.15, -w), (-w, -w))])


def beam_burst(rng, W, H, pal=None, love=False):
    name, cols = _love_round(rng) if love else _round(rng)
    bg = NIGHT if love else INK
    m = min(W, H)
    kind = "heart" if love else _pick("rad_shape", rng.choice(["star", "star", "plus", "triangle", "ring", "disc"]))
    rings = rng.choice([1, 2, 3, 3])
    count = _many(rng.choice([8, 10, 12, 16]), 5)
    n, deep, twist = 24, rng.uniform(0.45, 0.85), rng.choice([0, 0, rng.uniform(-0.9, 0.9)])
    span, slip, turn = rng.uniform(0.3, 0.7), rng.uniform(0.0, 0.3), rng.random()
    stagger, face = rng.random() < 0.7, rng.random() < 0.6
    wide = 1 if W <= H * 1.15 else rng.choice([1, 1, W / H * 0.8])
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Trails")
    P = []
    for j in range(rings):
        r = m * 0.42 * ((j + 1) / rings) ** 0.85
        size = min(m * 0.062, r * math.sin(math.pi / count) * 0.72) * (1.0 if rings > 1 else 1.25)
        for i in range(count):
            P.append((r, TAU * (i + (0.5 if stagger and j % 2 else 0)) / count - math.pi / 2, size, j, i))
    swing = TAU / count * run * (1 if rng.random() < 0.5 else -1)
    for j in reversed(range(rings)):                                          # the inner ones fly in front
        for q in range(n):
            t = q / (n - 1)
            z = 1 - deep * (1 - t)
            for r, a, size, k, i in P:
                if k != j:
                    continue
                b = a + swing + twist * (1 - t) * (1 if k % 2 == 0 else -1)
                c = _at(cols, turn + span * t + slip * k + run)
                c = mix(bg, c, 0.08 + 0.92 * t ** 1.4)
                if q == n - 1:
                    c = mix(c, "#FFFFFF", 0.7)
                x, y = W / 2 + r * z * math.cos(b) * wide, H / 2 + r * z * math.sin(b)
                doc.add("Trails", Shape(_end(kind, x, y, size * z, (b + (math.pi / 2 if kind == "heart" else 0)) if face or kind != "heart" else 0.0), fill=c))
                if kind == "ring" and q == n - 1:
                    doc.add("Trails", Shape(circle(x, y, size * 0.6), fill=bg))
    if love:
        title = f"{name} Hearts Bursting Out of the Middle With Trails of Light, Glowing 3D Valentine Explosion, Romantic Neon Background"
        return doc, _say("love_burst", "Burst of Glowing Hearts", title, [f"{name} Heart Burst", "Hearts With Light Trails", "Glowing Valentine Explosion"], "Hearts fly out of the middle and leave trails of light.",
                         LOVE_TAGS + ["burst", "explosion", "glow", "3d", "neon"], cols, bg)
    nm = {"star": "Stars", "plus": "Crosses", "triangle": "Triangles", "ring": "Rings", "disc": "Dots"}[kind]
    title = f"{name} {nm} Bursting Out of the Middle With Trails of Light, Radial 3D Explosion, Neon Party Fireworks Shape on Black Background"
    return doc, _say("beam_burst", f"Burst of Glowing {nm}", title, [f"{name} {nm} Burst", "Radial Light Trails", "Neon Shape Explosion"], "Shapes fly out of the middle and leave trails of light.",
                     ["burst", "explosion", "radial", "trails", "neon", "glow", "3d", "party", "fireworks", nm.lower(), name.lower()], cols, bg)


def deco_fans(rng, W, H, pal=None):
    name, cols = _round(rng)
    m = min(W, H)
    across = max(2, round(W / m * _many(rng.choice([2, 3, 4, 5]), 1)))
    d = W / across
    v = d * rng.choice([0.36, 0.42, 0.5])
    feathers, bands = rng.choice([8, 10, 12, 16]), rng.choice([4, 5, 6, 8])
    span, slip, turn, fold = rng.uniform(0.35, 0.9), rng.uniform(0.05, 0.25), rng.random(), rng.uniform(0.08, 0.2)
    scallop = rng.random() < 0.7
    run = _run()
    bg = mix(_at(cols, turn + run), "#000000", 0.3)
    doc = Doc(W, H, bg)
    doc.layer("Fans")
    for j in range(-1, int(H / v) + int(d / v) + 2):
        cy = (j + 1) * v
        for i in range(-1, across + 1):
            cx = (i + (1.0 if j % 2 else 0.5)) * d
            at = turn + slip * j + run
            doc.add("Fans", Shape(circle(cx, cy, d * 0.512), fill=mix(_at(cols, at + span), "#FFFFFF", 0.45)))
            for b in range(bands):
                r = d * 0.5 * (1 - b / bands)
                for f in range(feathers):
                    a0, a1 = -math.pi * (1 + 0.0) + math.pi * f / feathers, -math.pi + math.pi * (f + 1) / feathers
                    c = _at(cols, at + span * (1 - b / bands))
                    e = [(a0 + (a1 - a0) * q / 6, r * ((1 - 0.055 * abs(q - 3) ** 1.6 / 5.8 * (bands / 3)) if scallop else 1.0)) for q in range(7)]
                    for lo, hi, sh in ((0, 4, "#FFFFFF"), (3, 7, "#000000")):
                        doc.add("Fans", Shape(polygon([(cx, cy)] + [(cx + q * math.cos(a), cy + q * math.sin(a)) for a, q in e[lo:hi]]), fill=mix(c, sh, fold)))
            doc.add("Fans", Shape(circle(cx, cy, d * 0.045), fill=mix(_at(cols, at), "#FFFFFF", 0.5)))
    title = f"{name} Art Deco Fan Pattern With Banded Feathers, Overlapping Scallops in Stepped Colors, Elegant Peacock Style Geometric Background"
    return doc, _say("deco_fans", "Art Deco Feather Fans", title, [f"{name} Deco Fans", "Banded Scallop Pattern", "Geometric Peacock Fans"], "Rows of overlapping fans with banded feathers.",
                     ["art deco", "fans", "scallops", "feathers", "peacock", "pattern", "elegant", "retro", "gatsby", name.lower()], cols, bg)


def whirl_garden(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = _pick("rad_back", "dark" if rng.random() < 0.6 else "light") == "dark"
    bg = INK if dark else PAPER
    m = min(W, H)
    big = m * rng.uniform(0.17, 0.27) / math.sqrt(params.get().density)
    want, span, turn, fold = rng.choice([26, 40, 60]), rng.uniform(0.5, 1.0), rng.random(), rng.uniform(0.14, 0.28)
    P = []
    for i in range(2600):                                                     # packed at random, the large ones first
        if len(P) >= want * max(1.0, W * H / m / m) * params.get().density:
            break
        r = big * (1.0 if i < 60 else 0.62 if i < 400 else 0.36 if i < 1300 else 0.2)
        x, y = rng.uniform(-0.03, 1.03) * W, rng.uniform(-0.03, 1.03) * H
        if all(math.hypot(x - u, y - v) > r + q + m * 0.006 for u, v, q in P):
            P.append((x, y, r))
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Whirls")
    for k, (x, y, R) in enumerate(P):
        n = 22 if R > big * 0.8 else 16 if R > big * 0.5 else 12
        wind, at = rng.uniform(0.7, 1.5) * rng.choice([-1, 1]), turn + rng.random()

        def node(a, d):
            r, t = math.cos(math.pi * d / n), TAU * (a + d / 2 * (1 + wind)) / n
            return x + math.cos(t) * r * R, y + math.sin(t) * r * R
        for d in range(n // 2 - 1):
            for a in range(n):
                top, tip = node(a, d), node(a - 1, d + 2)
                c = _at(cols, at + span * d / (n / 2) + run)
                doc.add("Whirls", Shape(polygon([top, node(a, d + 0.5), node(a, d + 1), node(a - 0.5, d + 1.5), tip]), fill=mix(c, "#000000", fold)))
                doc.add("Whirls", Shape(polygon([top, node(a - 0.5, d + 0.5), node(a - 1, d + 1), node(a - 1, d + 1.5), tip]), fill=mix(c, "#FFFFFF", fold)))
    seal(doc, W, H)
    title = f"{name} Whirling Rosettes in Many Sizes, Packed Spiral Flowers and Pinwheels, Playful Geometric Swirl Pattern on {'Black' if dark else 'White'} Background"
    return doc, _say("whirl_garden", "Garden of Petal Whirls", title, [f"{name} Swirl Pattern", "Packed Spiral Flowers", "Pinwheel Rosettes"], "Petal whirls in many sizes, turning left and right.",
                     ["swirl", "spiral", "pinwheel", "rosette", "circles", "pattern", "candy", "playful", "flowers", name.lower()], cols, bg)


def spiral_blocks(rng, W, H, pal=None):
    name, cols = _round(rng)
    dark = _pick("rad_back", "dark" if rng.random() < 0.7 else "light") == "dark"
    bg = INK if dark else PAPER
    m = min(W, H)
    arms = _many(rng.choice([12, 16, 21, 28]), 6)
    full = _pick("rad_page", "full" if rng.random() < 0.6 else "round") == "full"
    lean = rng.choice([-1, 1]) * rng.choice([0.5, 1.0, 1.5, 2.0])
    grow = 1 + TAU / arms * rng.uniform(0.7, 1.1)
    duty, split = rng.uniform(0.66, 0.9), rng.random() < 0.55
    along, across, turn = rng.uniform(0.02, 0.09), rng.choice([0, 1, 1, 2]), rng.random()
    R = math.hypot(W, H) * 0.53 if full else m * 0.46
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Blocks")
    rows = int(math.log(R / (m * 0.018)) / math.log(grow))
    for j in range(rows):
        for i in range(arms):
            def at(u, v):
                """u across the block, v along it, from the middle, each from -1 to 1."""
                p = j + 0.5 + v * duty / 2
                r, a = R / grow ** p, TAU * (i + 0.5 + u * duty / 2 + lean * p / 2 + run) / arms
                return W / 2 + r * math.cos(a), H / 2 + r * math.sin(a)
            c = _at(cols, turn + along * j + across * ((i + run) / arms) + lean * across * j / 2 / arms + run)
            e = [q / 3 for q in range(-3, 4)]
            if split:
                for z, sh in ((-1, "#FFFFFF"), (1, "#000000")):
                    p = _page_clip([at(-1, z)] + [at(u, z) for u in e] + [at(1, -z)] if z > 0 else [at(u, -1) for u in e] + [at(-1, 1)], W, H)
                    if p is not None:
                        doc.add("Blocks", Shape(p, fill=mix(c, sh, 0.2)))
            else:
                p = _page_clip([at(u, -1) for u in e] + [at(u, 1) for u in e[::-1]], W, H)
                if p is not None:
                    doc.add("Blocks", Shape(p, fill=c))
    title = f"{name} Spiral of Growing Blocks, Hypnotic Tile Vortex in Color Steps, Op Art Tunnel of Squares on {'Black' if dark else 'White'}, Abstract Geometric Background"
    return doc, _say("spiral_blocks", "Spiral of Blocks", title, [f"{name} Block Spiral", "Hypnotic Tile Vortex", "Growing Squares Tunnel"], "Blocks that grow along the arms of a spiral.",
                     ["spiral", "blocks", "squares", "vortex", "tunnel", "op art", "hypnotic", "tiles", "perspective", name.lower()], cols, bg)


def love_spiral(rng, W, H, pal=None):
    name, cols = _love_round(rng)
    dark = _pick("rad_back", "dark" if rng.random() < 0.5 else "light") == "dark"
    bg = NIGHT if dark else "#FFF1F4"
    m = min(W, H)
    full = _pick("rad_page", "full" if rng.random() < 0.6 else "round") == "full"
    n = _many(rng.choice([160, 240, 360]), 40)
    R = math.hypot(W, H) * 0.54 if full else m * 0.45
    pw, span, turn = rng.uniform(0.6, 0.85), rng.uniform(0.5, 1.2), rng.random()
    out, nest = rng.random() < 0.7, rng.random() < 0.6
    run = _run()
    doc = Doc(W, H, bg)
    doc.layer("Hearts")
    for i in range(n, 0, -1):
        t = i / n
        a, r = i * 2.399963, R * t ** pw
        x, y = W / 2 + r * math.cos(a), H / 2 + r * math.sin(a)
        size = R * 1.36 / math.sqrt(n) * t ** (pw - 0.5) * (0.55 + 0.25 * pw)
        if not (-size < x < W + size and -size < y < H + size):
            continue
        q = a + math.pi / 2 if out else 0.0
        c = _at(cols, turn + span * t + run)
        doc.add("Hearts", Shape(_end("heart", x, y, size, q), fill=c))
        if nest:
            doc.add("Hearts", Shape(_end("heart", x, y, size * 0.62, q), fill=_at(cols, turn + span * t + 0.3 + run)))
            doc.add("Hearts", Shape(_end("heart", x, y, size * 0.28, q), fill=_at(cols, turn + span * t + 0.6 + run)))
    title = f"{name} Spiral of Hearts, Sunflower Swirl Made of {'Nested ' if nest else ''}Valentine Hearts, Radial Love Pattern, Romantic {'Dark' if dark else 'Light'} Background"
    return doc, _say("love_spiral", "Sunflower Spiral of Hearts", title, [f"{name} Heart Spiral", "Sunflower Heart Swirl", "Radial Valentine Pattern"], "Hearts along a sunflower spiral, growing outwards.",
                     LOVE_TAGS + ["spiral", "swirl", "radial", "sunflower", "pattern"], cols, bg)


STYLES = {"halo_garden": "Rows of spinning halos", "star_garden": "Field of banded stars and flowers", "mirror_square": "Quilt kaleidoscope", "beam_burst": "Burst of shapes with light trails",
          "deco_fans": "Art deco feather fans", "whirl_garden": "Garden of petal whirls", "spiral_blocks": "Spiral of growing blocks"}
GENERATORS = {k: globals()[k] for k in STYLES}
LOVE_S = {"love_burst": "Burst of glowing hearts", "love_spiral": "Sunflower spiral of hearts"}
LOVE_G = {"love_burst": lambda rng, W, H, pal=None: beam_burst(rng, W, H, pal, love=True), "love_spiral": love_spiral}

_BACK = ("rad_back", "Ground", {"auto": "Random", "dark": "Dark", "light": "Light"})
_PAGE = ("rad_page", "On the page", {"auto": "Random", "round": "One round shape", "full": "Fills the page"})
OPTIONS = (
    (("star_garden", "whirl_garden"), [_BACK]),
    (("beam_burst",), [("rad_shape", "Shapes", {"auto": "Random", "star": "Stars", "plus": "Crosses", "triangle": "Triangles", "ring": "Rings", "disc": "Dots"})]),
    (("spiral_blocks", "love_spiral"), [_PAGE, _BACK]),
)
