"""Geometric art from the December references (general techniques, not copies of any work):
  cube_globe     - tumbling cubes in mixed-light colours seen through a round lens
  geo_blocks     - 45 degree patchwork of stripes, checks and runs of slanted blocks
  neon_shards    - bevelled neon blades over black with light discs, line bundles and glints
  line_facets    - facets drawn only by vertical lines that thicken and change colour
  ring_cross     - rings crossed by diagonal bars, colours swapping at every crossing, grainy fades
  window_wall    - a wall of deep window frames in steep perspective
  coil_tubes     - wavy striped tubes lying side by side
  slab_city      - a plain cut into ever smaller blocks of slabs, with loose wire boxes
  shear_columns  - slanted colour steps sliding from column to column
  hourglass_grid - a colour grid swelling from two sides and pinched in the middle
  gradient_tower - stacked solids with gradient faces and white outlines
"""
import math

import pyclipper as pc

from .core import Doc, Shape, circle, luminance, mix, polygon
from .overprint import SC, _clip, _polys, _to_path, _union
from .posterart import _dither_layer
from .refs7 import _info
from .retro3d import seal
from .spectrum import SPECTRA, _ramp, spec_pick

INK = "#0B0B0E"
PAPER = "#F6F3EC"
AND, SUB = pc.CT_INTERSECTION, pc.CT_DIFFERENCE


def _out(style, name, title, shorts, desc, tags, colors, bg):
    return _info(style, name, title, shorts, desc, tags + ["abstract", "geometric", "modern art", "background"], colors, bg,
                 element=False, extra={"themed": True, "noun": "", "size_class": "large_digital"})


def _ell(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=96):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def _rot(pts, a, cx=0.0, cy=0.0):
    c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def _page(W, H):
    return _polys([[(0, 0), (W, 0), (W, H), (0, H)]])


def _put(doc, layer, polys, col, stroke=None, width=0.0):
    if polys:
        doc.add(layer, Shape(evenodd=True, path=_to_path(polys), fill=col, stroke=stroke, width=width))


def _stripes(polys, ang, step, share, phase=0.0):
    """Parallel stripes at an angle, cut to polys."""
    if not polys:
        return []
    xs = [x / SC for p in polys for x, _ in p]
    ys = [y / SC for p in polys for _, y in p]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    R = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + step
    k = int(R / step) + 1
    rs = [_rot([(cx - R, cy + (i + phase) * step), (cx + R, cy + (i + phase) * step), (cx + R, cy + (i + phase + share) * step),
                (cx - R, cy + (i + phase + share) * step)], ang, cx, cy) for i in range(-k, k + 1)]
    return _clip(_polys(rs), polys, AND)


def _grad(doc, layer, polys, a, b, cols):
    """Fill polys with stepped colour bands running from point a to point b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    dx, dy = dx / L, dy / L
    from .bands import finer
    cols = finer(cols, L, max(doc.width, doc.height), 400 if sum(map(len, polys)) < 2500 else 150)      # (every band is cut out of the outline: a long one takes time)
    far, n = L * 20 + 9000, len(cols)
    for i, c in enumerate(cols):
        s, e = (-far if i == 0 else L * i / n), (far if i == n - 1 else L * (i + 2) / n)      # each band runs on under the next one, so no seam can show
        band = [(a[0] + dx * s - dy * far, a[1] + dy * s + dx * far), (a[0] + dx * e - dy * far, a[1] + dy * e + dx * far),
                (a[0] + dx * e + dy * far, a[1] + dy * e - dx * far), (a[0] + dx * s + dy * far, a[1] + dy * s - dx * far)]
        _put(doc, layer, _clip(_polys([band]), polys, AND), c)


def _vivid(rng, skip=("mono", "ice")):
    from . import params
    n = spec_pick(rng)
    if params.get().spectrum not in SPECTRA and n in skip:
        n = rng.choice(["spectrum", "fire", "holo", "rainbow", "candy"])
    return n


# ---------------------------------------------------------------- cubes in a lens
LIGHTS = [("RGB", (255, 30, 40), (0, 235, 70), (30, 40, 255)), ("Sunset", (255, 60, 30), (255, 200, 0), (120, 20, 230)),
          ("Lagoon", (0, 90, 255), (0, 240, 170), (190, 30, 220)), ("Candy", (255, 40, 130), (255, 190, 40), (40, 150, 255)),
          ("Ultraviolet", (230, 0, 160), (0, 200, 255), (70, 20, 255))]


def cube_globe(rng, W, H, pal=None):
    name, A, B, C = rng.choice(LIGHTS)
    dark = rng.random() < 0.8
    bg = "#000000" if dark else PAPER
    doc = Doc(W, H, bg)
    doc.layer("Cubes")
    m = min(W, H)
    full = rng.random() < 0.4
    R = math.hypot(W, H) / 2 * 1.06 if full else m * 0.46
    cx, cy = W / 2, H / 2
    span = rng.uniform(2.6, 4.2) * (1.5 if full else 1.0)      # cube edges from the middle to the rim
    k = rng.choice([4, 5, 6])
    turn = rng.uniform(0, math.pi)
    off = rng.uniform(0.0, 0.45) * span                          # the lens isn't centred on the pattern: cubes grow to one side
    oa = rng.uniform(0, 2 * math.pi)
    ox, oy = math.cos(oa) * off, math.sin(oa) * off

    def lens(u, v):
        # points of the pattern plane -> the round lens; the pattern is squeezed towards the rim, more so away from the offset
        d = math.hypot(u, v)
        if d < 1e-9:
            return cx, cy
        t = min(1.0, d / span)
        g = math.sin(t * math.pi / 2)
        w = 1 - 0.28 * (1 - t) * (u * math.cos(oa) + v * math.sin(oa)) / d
        q = R * min(1.0, g * w)
        return cx + u / d * q, cy + v / d * q
    e = [(math.cos(turn + i * 2 * math.pi / 3), math.sin(turn + i * 2 * math.pi / 3)) for i in range(3)]
    pairs = [(0, 1, A, C), (1, 2, B, C), (2, 0, A, B)]
    line = mix(bg, "#000000", 0.6) if dark else "#1A1A20"
    n = int(span * 1.6) + 3
    lw = m * 0.0007
    seen = set()
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            # corners of the cube tiling: the points of the triangular lattice whose (i - j) is divisible by 3
            if (i - j) % 3:
                continue
            px = i * e[0][0] - j * e[2][0] - ox
            py = i * e[0][1] - j * e[2][1] - oy
            if math.hypot(px, py) > span + 1.8 or (i, j) in seen:
                continue
            seen.add((i, j))
            for a, b, ca, cb in pairs:
                for s in range(k):
                    for t in range(k):
                        q = [((s + ds) / k, (t + dt) / k) for ds, dt in ((0, 0), (1, 0), (1, 1), (0, 1))]
                        P = [(px + e[a][0] * x + e[b][0] * y, py + e[a][1] * x + e[b][1] * y) for x, y in q]
                        if min(math.hypot(x, y) for x, y in P) >= span * 0.999:
                            continue
                        fs, ft = (s + 0.5) / k, (t + 0.5) / k
                        v = 1 - (rng.random() ** 2) * 0.35       # a few squares sit a little darker
                        col = "#%02X%02X%02X" % tuple(int(max(14, min(255, (ca[z] * fs + cb[z] * ft) * v + 26 * fs * ft))) for z in range(3))
                        doc.add("Cubes", Shape(polygon([lens(x, y) for x, y in P]), fill=col, stroke=line, width=lw, join="round"))
    title = (f"{'Warped' if full else 'Round Lens of'} Tumbling Cubes in Mixed {name} Light, 3D Optical Illusion Mosaic "
             f"{'on Black ' if dark and not full else ''}Abstract Background")
    return doc, _out("cube_globe", "Tumbling Cubes in a Lens", title, ["RGB Cube Sphere Illusion", "Warped Cube Mosaic", "Optical Cube Globe"],
                     "Tumbling cubes tiled in small squares of mixed coloured light and bent through a round lens.",
                     ["cubes", "optical illusion", "op art", "sphere", "mosaic", "3d", "rgb", "colorful", "fisheye"],
                     ["#%02X%02X%02X" % c for c in (A, B, C)], bg)


# ---------------------------------------------------------------- 45 degree patchwork
GEO = [("Forest", "#2B3F29", "#2F6335", "#477E6B", "#CDE9F2", ["#F9DE00", "#00AEEF", "#C86E15", "#DA9A28"]),
       ("Berry", "#2A1636", "#5B2A6E", "#8C4FA0", "#FFE9D6", ["#FF5A5F", "#FFB400", "#19C3B2", "#FF8FB1"]),
       ("Harbor", "#12233F", "#1E4A78", "#3F7FA6", "#FFF4DC", ["#FF6B35", "#FFD23F", "#EE4266", "#3BCEAC"]),
       ("Brick", "#3A1F1D", "#7A2E22", "#B4532E", "#FFF1D0", ["#F4B942", "#2A9D8F", "#4AB5DE", "#EF6F4C"]),
       ("Mint", "#17302E", "#1F5F5B", "#3FA796", "#FDF6E3", ["#FF7F6A", "#F5D547", "#5D5FEF", "#FFB3C6"])]


def geo_blocks(rng, W, H, pal=None):
    name, d0, d1, d2, light, br = rng.choice(GEO)
    br = br[:]
    rng.shuffle(br)
    doc = Doc(W, H, d0)
    doc.layer("Panels")
    doc.layer("Blocks")
    g = min(W, H) / rng.choice([22, 26])
    page = _page(W, H)
    # 1. the page is cut by straight and 45 degree lines into big panels
    panels = [[(0, 0), (W, 0), (W, H), (0, H)]]
    panels = [_polys(panels)]
    big = math.hypot(W, H) * 2
    for _ in range(40):
        panels.sort(key=lambda p: -sum(abs(pc.Area(q)) for q in p))
        if len(panels) >= rng.choice([11, 13, 15]):
            break
        p = panels.pop(0)
        xs = [x / SC for q in p for x, _ in q]
        ys = [y / SC for q in p for _, y in q]
        px = round((min(xs) + (max(xs) - min(xs)) * rng.uniform(0.35, 0.65)) / g) * g
        py = round((min(ys) + (max(ys) - min(ys)) * rng.uniform(0.35, 0.65)) / g) * g
        ang = rng.choice([math.pi / 4, -math.pi / 4, math.pi / 4, -math.pi / 4, math.pi / 2])
        half = _polys([_rot([(px - big, py), (px + big, py), (px + big, py + big), (px - big, py + big)], ang, px, py)])
        a, b = _clip(p, half, AND), _clip(p, half, SUB)
        panels += [q for q in (a, b) if q]
    last, nests = None, 0
    for p in panels:
        kind = rng.choice([k for k in ("stripes", "bands", "diamonds", "lines", "plain", "nest", "stripes") if k != last and (k != "nest" or nests < 2)])
        nests += kind == "nest"
        last = kind
        base = rng.choice([d0, d1, d2, d1])
        _put(doc, "Panels", p, base)
        a45 = rng.choice([math.pi / 4, -math.pi / 4])
        if kind == "stripes":
            _put(doc, "Panels", _stripes(p, a45, g * rng.choice([1, 1.5, 2]), 0.5), rng.choice([c for c in (d0, d1, d2) if c != base]))
        elif kind == "bands":                         # wide bands, each a new colour
            st = g * 6
            for i, c in enumerate([br[0], br[1], base, d2, br[2], light]):
                _put(doc, "Panels", _stripes(p, a45, st, 1 / 6 * rng.choice([1, 1, 0.6]), i / 6), c)
        elif kind == "diamonds":
            s1 = _stripes(p, a45, g * 1.5, 0.5)
            chk = _clip(_stripes(p, a45 + math.pi / 2, g * 1.5, 0.5), s1, AND)
            oc = rng.choice([br[1], br[0]])
            for q in chk:                              # each diamond a step between two colours, by its height
                yy = sum(y for _, y in q) / len(q) / SC / H
                _put(doc, "Panels", [q], mix(oc, d2, round(min(1, max(0, yy + rng.uniform(-0.25, 0.25))) * 4) / 4))
        elif kind == "lines":
            _put(doc, "Panels", _stripes(p, rng.choice([0, math.pi / 2, a45]), g * 0.55, 0.14), rng.choice([light, br[1], br[0]]))
        elif kind == "nest":                           # outlines inside outlines
            off = pc.PyclipperOffset()
            off.AddPaths(p, pc.JT_MITER, pc.ET_CLOSEDPOLYGON)
            for i, c in enumerate([br[2], base, br[3], base, br[0], base, light, d0]):
                q = off.Execute(-(i + 1) * g * 0.42 * SC)
                if not q:
                    break
                _put(doc, "Panels", q, c)
    # 2. runs of slanted blocks marching along the diagonals
    def block(x, y, w, h, dep, cs, extra=0):
        k = dep
        F = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        T = [(x, y), (x + k, y - k), (x + w + k, y - k), (x + w, y)]
        S = [(x + w, y), (x + w + k, y - k), (x + w + k, y + h - k), (x + w, y + h)]
        for q, c in ((F, cs[0]), (T, cs[1]), (S, cs[2])):
            _put(doc, "Blocks", _clip(_polys([q]), page, AND), c)
        if extra == 1:
            _put(doc, "Blocks", _clip(_stripes(_polys([F]), math.pi / 4, g * 0.5, 0.4), page, AND), mix(cs[0], d0, 0.35))
        elif extra == 2:
            _put(doc, "Blocks", _clip(_stripes(_polys([S]), math.pi / 2, g * 0.5, 0.3), page, AND), light)
        elif extra == 3:
            _put(doc, "Blocks", _clip(_polys([[(x, y + h * 0.42), (x + w, y + h * 0.42), (x + w, y + h * 0.55), (x, y + h * 0.55)]]), page, AND), light)
            _put(doc, "Blocks", _clip(_polys([[(x + w, y + h * 0.42), (x + w + k, y + h * 0.42 - k), (x + w + k, y + h * 0.55 - k), (x + w, y + h * 0.55)]]), page, AND), cs[1])
    runs = rng.choice([3, 4])
    sets = [(br[0], br[1], d1), (br[2], br[3], d0), (d2, br[1], d0), (br[3], light, br[2])]
    rng.shuffle(sets)
    for r in range(runs):
        cs = sets[r]
        n = rng.randint(4, 7)
        w, h, dep = g * rng.choice([2, 3, 4]), g * rng.choice([2, 3, 5]), g * rng.choice([2, 3])
        sx = 1 if r % 2 else -1
        x = W * (0.12 + 0.76 * (r + 0.5) / runs) - sx * n * w * 0.5
        y = H * rng.uniform(0.18, 0.5)
        extra = rng.choice([0, 1, 2, 3])
        grow = rng.choice([1.0, 1.0, 1.14])
        z = 1.0
        for i in range(n):
            block(round(x / g) * g, round(y / g) * g, w * z, h * z, dep * z, cs, extra if i % 2 == 0 else 0)
            x += sx * w * z
            y += (h * z * 0.5 if h > w else h * z)
            z *= grow
    seal(doc, W, H)
    title = f"{name} Color Isometric Patchwork of 45 Degree Stripes, Diamonds and Slanted Blocks, Retro Geometric Mural Background"
    return doc, _out("geo_blocks", "Geometric Block Patchwork", title, ["Isometric Block Mural", "45 Degree Geometric Patchwork", "Retro Geometric Blocks"],
                     "Flat panels of stripes, diamonds and nested outlines cut at 45 degrees, with runs of slanted blocks.",
                     ["isometric", "blocks", "stripes", "diamonds", "patchwork", "mural", "retro", "bauhaus", "flat"], br + [d1], d0)


# ---------------------------------------------------------------- neon shards
NEON = ["#FF2FA0", "#FF5A00", "#FFB800", "#8A3BFF", "#1030FF", "#00E0F0", "#FF6A88", "#22D67A"]


def neon_shards(rng, W, H, pal=None):
    bg = rng.choice(["#050506", "#07060C", "#04070B"])
    doc = Doc(W, H, bg)
    for n in ("Back", "Shards", "Light"):
        doc.layer(n)
    m = min(W, H)
    page = _page(W, H)
    lean = math.radians(rng.choice([-52, -45, 45, 52]) + rng.uniform(-5, 5))
    cols = NEON[:]
    rng.shuffle(cols)
    # faint line bundles behind
    for _ in range(rng.randint(5, 7)):
        a = rng.choice([lean, lean + math.pi / 2.6, math.pi / 2, 0])
        cx, cy = rng.uniform(0.1, 0.9) * W, rng.uniform(0.1, 0.9) * H
        L = m * rng.uniform(0.35, 0.8)
        c = mix(bg, rng.choice(["#8890A0"] + cols[:3]), 0.4)
        for i in range(rng.randint(5, 8)):
            o = i * m * 0.011
            _put(doc, "Back", _clip(_polys([_rot([(cx - L / 2, cy + o), (cx + L / 2, cy + o), (cx + L / 2, cy + o + m * 0.0016), (cx - L / 2, cy + o + m * 0.0016)], a, cx, cy)]), page, AND), c)
    for _ in range(3):                                 # patches of little triangles
        cx, cy, a = rng.uniform(0.12, 0.88) * W, rng.uniform(0.12, 0.88) * H, rng.uniform(0, math.pi)
        c, s = mix(bg, rng.choice(cols), 0.7), m * 0.013
        wn, hn = rng.randint(12, 18), rng.randint(6, 9)
        for i in range(wn):
            for j in range(hn):
                if i < j * 1.1 or i > wn - j * 0.4:
                    continue
                x, y = cx + (i - wn / 2) * s * 1.25, cy + (j - hn / 2) * s * 1.35
                doc.add("Back", Shape(polygon(_rot([(x, y - s / 2), (x + s / 2, y + s / 2), (x - s / 2, y + s / 2)], a, cx, cy)), fill=c))
    # the shards: a long bevelled beam with a glassy triangular blade hanging off it; big ones in the middle
    n = rng.randint(6, 8)
    lay = []
    ux, uy = math.cos(lean), math.sin(lean)
    vx, vy = -uy, ux
    for i in range(n):
        f = (i + 0.5) / n - 0.5
        reach = min(abs(W * vx) * 0.72 + abs(H * vy) * 0.72, m * 1.15)
        along = rng.uniform(-0.1, 0.1) * m
        size = m * (0.86 - abs(f) * 0.85) * rng.uniform(0.88, 1.06)
        lay.append((size, W / 2 + vx * f * reach + ux * along, H / 2 + vy * f * reach + uy * along, i))
    lay.sort()
    tips, faces = [], []
    for size, cx, cy, i in lay:
        col = cols[i % len(cols)]
        a = lean + math.radians(rng.uniform(-13, 13))
        flip = 1 if i % 2 else -1
        L, wd, b = size, size * rng.uniform(0.26, 0.38), m * rng.uniform(0.024, 0.036)
        ap = rng.uniform(0.12, 0.38) * rng.choice((1, -1))
        T = lambda pts: _rot([(cx + x, cy + flip * y) for x, y in pts], a, cx, cy)
        body = T([(-L / 2, 0), (L / 2, 0), (L * ap, wd)])
        beam = T([(-L / 2 - b, -b * 0.2), (-L / 2 + b * 0.2, -b * 1.4), (L / 2 - b * 0.2, -b * 1.4), (L / 2 + b, -b * 0.2), (L / 2, 0), (-L / 2, 0)])
        P = _clip(_polys([body]), page, AND)
        _put(doc, "Shards", _clip(_polys([[(x + m * 0.014, y + m * 0.018) for x, y in body]]), page, AND), "#000000")
        _put(doc, "Shards", P, col)
        off = pc.PyclipperOffset()
        off.AddPaths(_polys([body]), pc.JT_MITER, pc.ET_CLOSEDPOLYGON)
        inner = _clip(off.Execute(-b * 0.8 * SC), page, AND)
        deep = rng.random() < 0.55                     # a deep glass panel, or a face ruled with fine lines
        if inner:
            q0, q1 = T([(0, 0)])[0], T([(0, wd)])[0]
            if deep:
                _grad(doc, "Shards", inner, q0, q1, [mix(col, "#000000", 0.25 + 0.5 * j / 9) for j in range(10)])
                for _ in range(4):                     # facets of light in the glass
                    x0 = rng.uniform(-0.4, 0.3) * L
                    fac = _clip(_polys([T([(x0, -wd), (x0 + L * rng.uniform(0.05, 0.16), -wd), (x0 + L * rng.uniform(0.1, 0.45), wd * 1.2), (x0 + L * 0.06, wd * 1.2)])]), inner, AND)
                    _put(doc, "Shards", fac, mix(col, "#000000", rng.uniform(0.15, 0.7)))
            else:
                _grad(doc, "Shards", inner, q0, q1, [mix(col, "#FFFFFF" if j < 3 else "#000000", 0.18 - 0.05 * j if j < 3 else 0.045 * (j - 2)) for j in range(9)])
                _put(doc, "Shards", _stripes(inner, a, m * 0.013, 0.28), mix(col, "#000000", 0.32))
        _put(doc, "Shards", _clip(_polys([beam]), page, AND), mix(col, "#000000", 0.28))
        _put(doc, "Shards", _clip(_polys([T([(-L / 2, -b * 0.28), (L / 2, -b * 0.28), (L / 2, b * 0.02), (-L / 2, b * 0.02)])]), page, AND), mix(col, "#FFFFFF", 0.55))
        faces.append((P, col))
        tips += T([(-L / 2, 0), (L / 2, 0), (L * ap, wd)])
    # discs of coloured light: on black they barely show, on a shard they change its colour
    top = [f for f in faces]
    for _ in range(rng.randint(4, 6)):
        P, _c = rng.choice(top)
        if not P:
            continue
        x, y = P[0][rng.randrange(len(P[0]))]
        r, lc = m * rng.uniform(0.055, 0.1), rng.choice(cols)
        disc = _clip(_polys([_ell(x / SC, y / SC, r, r)]), page, AND)
        rest = disc
        for F, c in reversed(top):
            hit = _clip(rest, F, AND)
            if hit:
                a, b = [[int(k[z:z + 2], 16) for z in (1, 3, 5)] for k in (c, lc)]
                scr = "#%02X%02X%02X" % tuple(int(255 - (255 - p) * (255 - q) / 255) for p, q in zip(a, b))
                _put(doc, "Light", hit, mix(mix(c, lc, 0.55), scr, 0.4))
            rest = _clip(rest, F, SUB)
            if not rest:
                break
        _put(doc, "Back", rest, mix(bg, lc, 0.24))
    tips = [t for t in tips if m * 0.04 < t[0] < W - m * 0.04 and m * 0.04 < t[1] < H - m * 0.04]
    for x, y in rng.sample(tips, min(len(tips), rng.randint(4, 6))):       # glints
        r, a0 = m * rng.uniform(0.035, 0.065), rng.uniform(0, 1)
        gc = mix(rng.choice(cols), "#FFFFFF", 0.65)
        for k in range(4):
            a = a0 + k * math.pi / 4
            q = r * (1 if k % 2 == 0 else 0.45)
            s = m * 0.0022
            doc.add("Light", Shape(polygon([(x + math.cos(a) * q, y + math.sin(a) * q), (x - math.sin(a) * s, y + math.cos(a) * s),
                                            (x - math.cos(a) * q, y - math.sin(a) * q), (x + math.sin(a) * s, y - math.cos(a) * s)]), fill=gc))
    title = "Neon Glass Shards with Bevelled Edges, Light Discs and Glints on Black, 80s Futuristic Abstract Background"
    return doc, _out("neon_shards", "Neon Glass Shards", title, ["Neon Geometric Shards", "Bevelled Neon Blades", "80s Neon Triangles"],
                     "Long bevelled blades in neon colours over black, with discs of light, fine line bundles and glints.",
                     ["neon", "shards", "triangles", "glass", "futuristic", "80s", "retro", "glow", "black background"], cols[:5], bg)


# ---------------------------------------------------------------- line-built facets
FACETS = [("Yellow", "#F7C900", "#FFF04A", "#EFB489"), ("Coral", "#FF5A3C", "#FFC24A", "#C7265E"), ("Blue", "#1C49E8", "#5AD8FF", "#7A2BD6"),
          ("Green", "#0E9F6E", "#C8F24B", "#0B4F6C"), ("Pink", "#FF77B0", "#FFE3EC", "#FF3B30"), ("Violet", "#5B2BE0", "#FF8AD8", "#16125A"),
          ("Black and White", "#F7F7F4", "#0B0B0E", "#8A8A90")]


def line_facets(rng, W, H, pal=None):
    name, bg, c1, c2 = rng.choice(FACETS)
    doc = Doc(W, H, bg)
    doc.layer("Lines")
    n = rng.choice([2, 3, 4])
    cell = min(W, H) / n
    nx, ny = math.ceil(W / cell), math.ceil(H / cell)
    x0, y0 = (W - nx * cell) / 2, (H - ny * cell) / 2
    look = rng.choice(["repeat", "diamond", "pinwheel", "waves", "circles"])
    lines = {2: 58, 3: 44, 4: 34}[n]
    travel = rng.random() < 0.5 and name != "Black and White"         # the second colour walks through a third across the page
    c3 = rng.choice([f[2] for f in FACETS if f[0] not in (name, "Black and White")])
    for j in range(ny):
        for i in range(nx):
            X, Y = x0 + i * cell, y0 + j * cell
            up = {"repeat": False, "diamond": (i + j) % 2 == 1, "pinwheel": j % 2 == 1}.get(look, False)
            rev = {"diamond": (i % 2) == 1, "pinwheel": i % 2 == 1}.get(look, False)
            q = (i + j) / max(1, nx + ny - 2)
            a, b = c1, (mix(c2, c3, q) if travel else c2)
            for k in range(lines):
                t = (k + 0.5) / lines                            # lines crowd together towards one side of the cell
                u = 1 - (1 - t) ** 1.55
                w = cell / lines * (0.62 - 0.3 * t)
                x = X + (1 - u if rev else u) * cell
                f = (x - X) / cell
                if look == "waves":
                    cut = [0.5 + 0.38 * math.sin(2 * math.pi * f)]
                elif look == "circles":
                    d = 0.44 ** 2 - (f - 0.5) ** 2
                    h = math.sqrt(d) if d > 0 else 0
                    cut = [0.5 - h, 0.5 + h]
                else:
                    cut = [1 - f if up else f]
                xa, xb = max(X, x - w / 2), min(X + cell, x + w / 2)
                segs = [(0, cut[0], b), (cut[0], 1, a)] if len(cut) == 1 else [(0, cut[0], b), (cut[0], cut[1], a), (cut[1], 1, b)]
                for s, e, c in segs:
                    if e - s > 0.002:
                        doc.add("Lines", Shape(polygon([(xa, Y + s * cell), (xb, Y + s * cell), (xb, Y + e * cell), (xa, Y + e * cell)]), fill=c))
    what = {"repeat": "Triangles", "diamond": "Diamonds", "pinwheel": "Pinwheels", "waves": "Waves", "circles": "Circles"}[look]
    title = f"{name} Op Art {what} Built from Fine Vertical Lines, Minimal Color Field Optical Abstract Background"
    return doc, _out("line_facets", "Line Art Facets", title, [f"Op Art Line {what}", "Vertical Line Facets", "Minimal Line Color Field"],
                     "Shapes that appear only because fine vertical lines crowd together and change colour.",
                     ["op art", "lines", "vertical lines", "minimal", "triangles", "color field", "optical illusion", "stripes"], [c1, c2, bg], bg)


# ---------------------------------------------------------------- rings crossed by bars
PRINT = [("#0068EA", "#FF3D00", "#FFDD00", "#FFB8E4", INK), ("#0A8F5B", "#FF5C8A", "#FFC629", "#BFE8FF", "#14213D"),
         ("#6A35E0", "#FF6A1A", "#FFE05A", "#B8F2D0", INK), ("#E4283C", "#1257D6", "#FFC400", "#FFD6C2", "#1A1423"),
         ("#00A6A6", "#F45D01", "#FFD400", "#E9C8FF", "#1B1B3A")]


def ring_cross(rng, W, H, pal=None):
    cols = list(rng.choice(PRINT))
    bg = rng.choice([PAPER, "#FBF7EF", cols[3]])
    doc = Doc(W, H, bg)
    for n in ("Flat", "Fades", "Grain"):
        doc.layer(n)
    page = _page(W, H)
    layout = rng.choice(["one", "one", "grid", "grid"])
    if layout == "one":
        cells, S = [(W / 2, H / 2)], min(W, H) * 0.94
    else:
        n = rng.choice([2, 3])
        S = min(W, H) / n
        nx, ny = math.ceil(W / S - 0.01), math.ceil(H / S - 0.01)
        cells = [(W / 2 + (i - (nx - 1) / 2) * S, H / 2 + (j - (ny - 1) / 2) * S) for j in range(ny) for i in range(nx)]
    fades = []
    pool = [c for c in cols if c != bg]

    def pick(*no):
        return rng.choice([c for c in pool if c not in no] or pool)
    tilt = math.pi / 4 if layout == "one" or rng.random() < 0.5 else 0.0
    nr = rng.choice([4, 5])
    tables = []
    for _ in range(1 if layout == "one" else 2):       # one colour plan (two in a grid, laid as a check), the same in all four arms
        T, pa, pb, pc_ = [], None, None, None
        for r in range(nr):
            a = pick(pa)
            f = pick(a, pa)
            c = pick(a, pc_)
            tb = pick(pb, a, c)
            T.append((a, f, c, tb))
            pa, pb, pc_ = a, tb, c
        tables.append((T, pick(T[0][0])))
    half = rng.uniform(0.2, 0.25) * S                  # half width of the bars
    for z, (cx, cy) in enumerate(cells):
        T, arm = tables[(int(round(cx / S)) + int(round(cy / S))) % len(tables)]
        R0 = S * (0.43 if layout == "one" else 0.485)
        big = S * (0.49 if tilt else 0.5) * (1.0 if layout == "one" else (0.72 if tilt else 1.0))
        rot = lambda pts: _polys([_rot([(cx + x, cy + y) for x, y in pts], tilt, cx, cy)])
        tile = page if layout == "one" else _clip(_polys([[(cx - S / 2, cy - S / 2), (cx + S / 2, cy - S / 2), (cx + S / 2, cy + S / 2), (cx - S / 2, cy + S / 2)]]), page, AND)
        E = big * 1.12
        hb = rot([(-E, -half), (E, -half), (E, half), (-E, half)])
        vb = rot([(-half, -E), (half, -E), (half, E), (-half, E)])
        mid, arms = _clip(hb, vb, AND), _clip(_union(hb + vb), _clip(hb, vb, AND), SUB)
        _put(doc, "Flat", _clip(arms, tile, AND), arm)
        radii = [R0 * (1 - 0.82 * r / nr) for r in range(nr)] + [R0 * 0.16]
        for r in range(nr):
            ring = _polys([_ell(cx, cy, radii[r], radii[r], n=120)])
            if r < nr - 1:
                ring = _clip(ring, _polys([_ell(cx, cy, radii[r + 1], radii[r + 1], n=120)]), SUB)
            ring = _clip(ring, tile, AND)
            a, f, c, tb = T[r]
            _put(doc, "Flat", _clip(_clip(ring, _union(hb + vb), SUB), page, AND), tb)      # between the bars
            _put(doc, "Flat", _clip(ring, mid, AND), c)                                       # the middle square
            seg = _clip(ring, arms, AND)
            _put(doc, "Flat", seg, a)
            if seg and r < nr - 1:                     # inside the bars the ring turns grainily into a second colour, going round
                def t(X, Y, cx=cx, cy=cy, tilt=tilt, half=half):
                    import numpy as np
                    c_, s_ = math.cos(tilt), math.sin(tilt)
                    U, V = (X - cx) * c_ + (Y - cy) * s_, -(X - cx) * s_ + (Y - cy) * c_
                    along = np.where(np.abs(U) > np.abs(V), V * np.sign(U), -U * np.sign(V))
                    return 0.5 + along / half * 0.62
                fades.append((seg, f, t))
        d = R0 * 0.16
        _put(doc, "Grain", _clip(_polys([_ell(cx, cy, d, d)]), page, AND), pick(T[-1][2]))
    _dither_layer(doc, "Fades", W, H, fades, rng, int(W / min(W, H) * 420))
    m = min(W, H)
    for _ in range(1400):                              # paper showing through the ink
        x, y, r = rng.uniform(0, W), rng.uniform(0, H), m * rng.uniform(0.0004, 0.0011)
        doc.add("Grain", Shape(circle(x, y, r), fill=bg))
    title = ("Retro Print of Rings Crossed by Bars with Grainy Color Fades, " + ("Bold Mid Century Emblem Poster" if layout == "one" else "Mid Century Tile Grid Poster") + ", Geometric Abstract Background")
    return doc, _out("ring_cross", "Rings and Crossed Bars", title, ["Grainy Ring Cross Print", "Mid Century Geometric Print", "Retro Concentric Poster"],
                     "Concentric rings crossed by two wide bars; the colours swap at every crossing and fade into each other with grain.",
                     ["rings", "concentric circles", "cross", "grain", "retro print", "mid century", "poster", "bold", "screen print"], cols, bg)


# ---------------------------------------------------------------- a wall of windows
WALLS = [("#1B2368", "#19B5C4", "#F4F5FA", "#E0245E", ("#FFD400", "#FF8A00", "#E8001C")), ("#3A0F5C", "#FF7BAC", "#FFF4EA", "#FFD23F", ("#7DF9FF", "#2D7DFF", "#3412A8")),
         ("#0F3B3A", "#F2A541", "#FFF8E7", "#E4572E", ("#FFE9A8", "#7BD389", "#0E7C7B")), ("#7A1330", "#FFB3A7", "#FFFFFF", "#1C1C3C", ("#FFF1C9", "#FF9F6B", "#D7263D")),
         ("#101014", "#8E9AAF", "#FFFFFF", "#FF3D7F", ("#F9F871", "#FF9671", "#845EC2"))]


def window_wall(rng, W, H, pal=None):
    dark, lit, frame, accent, stops = rng.choice(WALLS)
    ramp = _ramp(list(stops), 14)
    doc = Doc(W, H, dark)
    doc.layer("Windows")
    page = _page(W, H)
    m = min(W, H)
    yaw = math.radians(rng.uniform(28, 46)) * rng.choice((1, -1))
    pitch = math.radians(rng.uniform(30, 44)) * rng.choice((1, 1, -1))
    roll = math.radians(rng.uniform(-16, 16))
    F = m * rng.uniform(1.0, 1.35)
    dist = rng.uniform(7.0, 10.0)
    cw, ch = 1.0, rng.choice([1.25, 1.5, 1.0])          # window size on the wall
    pro, dep = 0.32, rng.uniform(0.5, 0.75)              # how far frames stand out, how deep the windows are

    def cam(x, y, z):
        # the wall is the z = 0 plane; the camera looks at its origin from an angle
        X = x * math.cos(yaw) + z * math.sin(yaw)
        Z = -x * math.sin(yaw) + z * math.cos(yaw)
        Y = y * math.cos(pitch) - Z * math.sin(pitch)
        Z = y * math.sin(pitch) + Z * math.cos(pitch)
        X, Y = X * math.cos(roll) - Y * math.sin(roll), X * math.sin(roll) + Y * math.cos(roll)
        return X, Y, dist - Z

    def pr(x, y, z=0.0):
        X, Y, D = cam(x, y, z)
        D = max(D, 0.6)
        return W / 2 + F * X / D * 1.6, H / 2 + F * Y / D * 1.6
    px, py = cw * 1.22, ch * 1.24
    items = []
    for i in range(-22, 23):
        for j in range(-22, 23):
            x, y = i * px, (j + (0.5 if i % 2 else 0.0)) * py
            D = cam(x, y, 0)[2]
            if D < 2.2 or D > 26:
                continue
            a, b = pr(x, y)
            if -m * 0.45 < a < W + m * 0.45 and -m * 0.45 < b < H + m * 0.45:
                items.append((D, x, y))
    items.sort(reverse=True)
    lo, hi = min(d for d, _, _ in items), max(d for d, _, _ in items)
    for D, x, y in items:
        rect_ = lambda k, z: [pr(x + sx * cw / 2 * k, y + sy * ch / 2 * (1 - (1 - k) * cw / ch), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        o, w = rect_(1.0, pro), rect_(1.0, 0)
        for k in range(4):                              # the frame's outer sides
            q = [w[k], w[(k + 1) % 4], o[(k + 1) % 4], o[k]]
            _put(doc, "Windows", _clip(_polys([q]), page, AND), lit if k % 2 == 0 else mix(dark, "#000000", 0.25))
        _put(doc, "Windows", _clip(_polys([o]), page, AND), frame)
        hole = _clip(_polys([rect_(0.78, pro)]), page, AND)
        if not hole:
            continue
        inn, back = rect_(0.78, pro), rect_(0.78, pro - dep)
        _put(doc, "Windows", hole, dark)
        for k in range(4):                              # the reveals; only the ones facing us stay inside the hole
            q = [inn[k], inn[(k + 1) % 4], back[(k + 1) % 4], back[k]]
            _put(doc, "Windows", _clip(_polys([q]), hole, AND), lit if k % 2 == 0 else mix(dark, "#000000", 0.0))
        t = ((D - lo) / max(0.01, hi - lo)) ** 0.75
        _put(doc, "Windows", _clip(_polys([back]), hole, AND), accent)
        bk = [pr(x + sx * cw / 2 * 0.72, y + sy * ch / 2 * (1 - 0.28 * cw / ch), pro - dep) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        _put(doc, "Windows", _clip(_polys([bk]), hole, AND), ramp[min(13, int(t * 14))])
    seal(doc, W, H)
    title = "Wall of Colorful Window Frames in Steep Perspective, Bold Architectural Facade Pattern, Flat Geometric Abstract Background"
    return doc, _out("window_wall", "Wall of Window Frames", title, ["Perspective Window Facade", "Colorful Building Windows", "Architectural Window Pattern"],
                     "Deep window frames repeated across a wall in steep perspective, the panes changing colour with distance.",
                     ["architecture", "windows", "facade", "building", "perspective", "3d", "flat", "bold colors", "city"], [dark, lit, accent] + list(stops), dark)


# ---------------------------------------------------------------- striped tubes
def coil_tubes(rng, W, H, pal=None):
    dark = rng.random() < 0.7
    body = INK if dark else "#FBFAF6"
    doc = Doc(W, H, body)
    doc.layer("Tubes")
    m = min(W, H)
    page = _page(W, H)
    name = _vivid(rng)
    n = rng.choice([6, 7, 8, 10])
    stops = [c for c in SPECTRA[name] if (luminance(c) > 0.1 if dark else luminance(c) < 0.6)]
    mono = not dark and rng.random() < 0.3
    diag = math.hypot(W, H)
    ang = math.radians(rng.choice([45, -45, 30, -30, 0, 90]) + rng.uniform(-6, 6))
    reach = abs(W * math.sin(ang)) + abs(H * math.cos(ang))
    gap = reach * 1.12 / n
    r = gap * 0.78
    amp, wl = gap * rng.uniform(0.35, 0.8), diag / rng.choice([1.3, 1.8, 2.4])
    pitch = gap * rng.uniform(0.2, 0.3)
    bulge = r * rng.uniform(0.75, 1.1)
    wl = max(wl, 2 * math.pi * math.sqrt(amp * r / 0.55))                     # never bend tighter than the tube is wide: the stripes would fold over each other
    cols = _ramp(stops, n + 1)
    ph = rng.uniform(0, 6.28)
    drift = rng.uniform(0.0, 0.5)
    for k in range(-1, n + 1):
        base = (k + 0.5) / n * reach * 1.12 - reach * 0.56
        cen = lambda s: (s, base + amp * math.sin(2 * math.pi * s / wl + ph + k * drift))
        col = INK if mono else cols[max(0, min(n, k))]

        def arc(s):
            x, y = cen(s)
            x2, y2 = cen(s + 1.0)
            d = math.hypot(x2 - x, y2 - y)
            tx, ty = (x2 - x) / d, (y2 - y) / d
            pts = []
            for i in range(49):
                a = math.pi * i / 48
                u, v = -math.cos(a) * r, math.sin(a) * bulge
                pts.append((x - ty * u + tx * v, y + tx * u + ty * v))
            return _rot([(W / 2 + p, H / 2 + q) for p, q in pts], ang, W / 2, H / 2)
        s, e = -diag * 0.75, diag * 0.65
        edge = [arc(s + (e - s) * i / 400) for i in range(401)]
        tube = [a[0] for a in edge] + [a[-1] for a in edge][::-1]
        _put(doc, "Tubes", _clip(_union(_polys([tube])), page, AND), body)
        while s < e:
            rib = [arc(s + pitch * 0.5 * i / 4) for i in range(5)]
            q = rib[0] + [z[-1] for z in rib[1:-1]] + rib[-1][::-1] + [z[0] for z in rib[-2:0:-1]]
            if any(-r < x < W + r and -r < y < H + r for x, y in q):
                _put(doc, "Tubes", _clip(_polys([q]), page, AND), col)
            s += pitch
    look = "Black and White" if mono else ("" if name == "spectrum" else name.title() + " ") + "Rainbow" if name != "rainbow" else "Rainbow"
    title = f"{look} Striped Wavy Tubes, 3D Op Art Coils, Optical Illusion Abstract Background".replace("  ", " ")
    return doc, _out("coil_tubes", "Striped Wavy Tubes", title, ["Op Art Striped Tubes", "Wavy Coil Illusion", "3D Striped Waves"],
                     "Wavy tubes lying side by side, each drawn only with curved stripes in its own colour.",
                     ["op art", "tubes", "stripes", "waves", "optical illusion", "3d", "coil", "rainbow", "psychedelic"], cols[::2], body)


# ---------------------------------------------------------------- slabs
SLABS = [("#F6F0FB", ["#35258A", "#FFC000", "#FF7CC8", "#3B6E6A"]), ("#FFF8EC", ["#E4572E", "#17BEBB", "#FFC914", "#2E282A"]),
         ("#101225", ["#FF4D6D", "#4CC9F0", "#F9C74F", "#7B5CFF"]), ("#EAF6F6", ["#0A2463", "#FB3640", "#3E92CC", "#FFB627"]),
         ("#17120F", ["#FF8A3D", "#19A38C", "#FFE27A", "#E63B52"])]


def slab_city(rng, W, H, pal=None):
    bg, cols = rng.choice(SLABS)
    doc = Doc(W, H, bg)
    doc.layer("Slabs")
    m = min(W, H)
    # the ground plane: two slanted axes; height goes straight up the page
    a1, a2 = math.radians(rng.uniform(48, 64)), math.radians(rng.uniform(-14, -7))
    if rng.random() < 0.5:
        a1, a2 = math.radians(180) - a1, math.radians(180) - a2
    k1, k2 = 1.0, 1.0
    e1, e2 = (math.cos(a1) * k1, math.sin(a1) * k1), (math.cos(a2) * k2, math.sin(a2) * k2)
    det = e1[0] * e2[1] - e1[1] * e2[0]

    def inv(x, y):
        x, y = x - W / 2, y - H / 2
        return (x * e2[1] - y * e2[0]) / det, (y * e1[0] - x * e1[1]) / det
    co = [inv(x, y) for x, y in ((0, 0), (W, 0), (W, H), (0, H + m * 0.3))]
    u0, u1 = min(c[0] for c in co) - m * 0.1, max(c[0] for c in co) + m * 0.1
    v0, v1 = min(c[1] for c in co) - m * 0.1, max(c[1] for c in co) + m * 0.1
    P = lambda u, v, z=0.0: (W / 2 + u * e1[0] + v * e2[0], H / 2 + u * e1[1] + v * e2[1] - z)
    leaves = []

    def cut(u, v, w, h, d):
        if (d >= 3 and rng.random() < 0.3) or d >= 7 or min(w, h) < m * 0.085:
            leaves.append((u, v, w, h))
            return
        t = rng.uniform(0.3, 0.7)
        if w > h:
            cut(u, v, w * t, h, d + 1)
            cut(u + w * t, v, w * (1 - t), h, d + 1)
        else:
            cut(u, v, w, h * t, d + 1)
            cut(u, v + h * t, w, h * (1 - t), d + 1)
    cut(u0, v0, u1 - u0, v1 - v0, 0)
    bars = []
    for u, v, w, h in leaves:
        along = rng.random() < 0.5                      # bars run along one axis or the other
        nb = rng.choice([3, 4, 5, 7, 9]) if max(w, h) < m * 0.6 else rng.choice([4, 5, 7])
        pad = 0.06 * min(w, h)
        hz = min(min(w, h), m * 0.32) * rng.uniform(0.12, 0.42)
        order = rng.sample(cols, len(cols))
        for b in range(nb):
            if along:
                q = (u + pad, v + pad + (h - 2 * pad) * b / nb, w - 2 * pad, (h - 2 * pad) / nb * 0.68)
            else:
                q = (u + pad + (w - 2 * pad) * b / nb, v + pad, (w - 2 * pad) / nb * 0.68, h - 2 * pad)
            bars.append((q, hz * rng.uniform(0.6, 1.2), order[b % len(order)], rng.random() < 0.3))
    near_v = e2[1] > 0
    key = lambda b: P(b[0][0] + b[0][2] / 2, b[0][1] + b[0][3] / 2)[1]
    lw = m * 0.0013
    for (u, v, w, h), z, c, wire in sorted(bars, key=key):
        cs = [P(u, v), P(u + w, v), P(u + w, v + h), P(u, v + h)]
        if max(x for x, _ in cs) < 0 or min(x for x, _ in cs) > W or max(y for _, y in cs) < -m * 0.1 or min(y for _, y in cs) > H + z:
            continue
        top = [(x, y - z) for x, y in cs]
        fv = v + h if near_v else v
        s1 = [P(u + w, v), P(u + w, v + h), P(u + w, v + h, z), P(u + w, v, z)]
        s2 = [P(u, fv), P(u + w, fv), P(u + w, fv, z), P(u, fv, z)]
        doc.add("Slabs", Shape(polygon(s2), fill=mix(c, "#000000", 0.24)))
        doc.add("Slabs", Shape(polygon(s1), fill=mix(c, "#000000", 0.1)))
        doc.add("Slabs", Shape(polygon(top), fill=mix(c, "#FFFFFF", 0.07)))
        if wire:                                        # an empty wire box slipped off its slab
            wc = rng.choice([x for x in cols if x != c] + ["#FFFFFF" if luminance(bg) < 0.3 else c])
            dz = z * rng.uniform(0.25, 0.8)
            for ring in ([(x, y - z - dz) for x, y in cs], [(x, y - dz) for x, y in cs]):
                doc.add("Slabs", Shape(polygon(ring), stroke=wc, width=lw, join="miter"))
            for x, y in cs:
                doc.add("Slabs", Shape(polygon([(x, y - dz), (x, y - z - dz)]), stroke=wc, width=lw))
    for _, shapes in doc.layers:
        for sh in shapes:
            if sh.fill:
                sh.stroke, sh.width = sh.fill, m * 0.0004
    title = "Isometric City of Colorful Slabs with Wire Boxes, Generative Block Landscape, Contemporary Abstract Background"
    return doc, _out("slab_city", "City of Slabs", title, ["Generative Slab Landscape", "Isometric Bars and Wire Boxes", "Abstract Block City"],
                     "A plain divided into smaller and smaller plots, each filled with rows of coloured slabs and loose wire boxes.",
                     ["isometric", "slabs", "blocks", "generative art", "city", "bars", "wireframe", "data", "colorful"], cols, bg)


# ---------------------------------------------------------------- sliding colour steps
STEPS = [["#0A0A0C", "#4B1566", "#2F56DD", "#14A0E2", "#7CD8E8", "#F4F3F1", "#F4F3F1", "#FFC400", "#FF6204", "#BE2744"],
         ["#0A0A0C", "#2B2C3C", "#696C80", "#A5A7B6", "#D5D5DC", "#F4F3F1", "#E6D300", "#E9661A", "#D7363F", "#571340"],
         ["#0B1026", "#12308A", "#0A66C8", "#35B4DE", "#A2D3D8", "#F4F3F1", "#F4F3F1", "#FFB8C9", "#F0527D", "#7A1550"],
         ["#0B1410", "#0D4A3C", "#0F8A6A", "#6CCB8B", "#D3EFA8", "#F7F5EA", "#FFD94A", "#FF9A2E", "#EF4B3A", "#5A1238"],
         ["#0A0A0C", "#3A1D8A", "#7A3BEA", "#C08CFF", "#F0DDFF", "#F7F5F2", "#BFF7E8", "#39D6C0", "#0C8FA0", "#0B3450"]]


def shear_columns(rng, W, H, pal=None):
    cols = rng.choice(STEPS)
    if rng.random() < 0.5:
        cols = cols[::-1]
    bg = "#F4F3F1"
    doc = Doc(W, H, bg)
    doc.layer("Steps")
    page = _page(W, H)
    m = min(W, H)
    look = rng.choice(["slant", "slant", "blocks"])      # slanted steps, or square ones on a tilted page
    ang = math.radians(rng.choice([0, 0, 90]) if look == "slant" else rng.choice([-42, 42, -35, 35]))
    u = m / rng.choice([8, 10, 13])
    slope = {"slant": rng.choice([1.0, -1.0]), "blocks": 0.0}[look]
    L = math.hypot(W, H) * 0.62
    x, off, i, move = -L, 0.0, 0, rng.choice((1, -1))
    step = u if look == "slant" else u * 0.95
    while x < L:
        w = u * rng.choice([1, 1, 1, 2] if look == "slant" else [1, 1, 1.0, 2])
        rot = lambda q: _rot([(W / 2 + a, H / 2 + b) for a, b in q], ang, W / 2, H / 2)
        k0 = int((-L * 1.2 - off - abs(slope) * L) / step) - 1
        for k in range(k0, k0 + int((2.4 * L + 2 * abs(slope) * L) / step) + 4):
            y = off + k * step
            q = rot([(x, y + slope * x), (x + w, y + slope * (x + w)), (x + w, y + step + slope * (x + w)), (x, y + step + slope * x)])
            if all(a < 0 for a, _ in q) or all(a > W for a, _ in q) or all(b < 0 for _, b in q) or all(b > H for _, b in q):
                continue
            _put(doc, "Steps", _clip(_polys([q]), page, AND), cols[k % len(cols)])
        x += w
        i += 1
        if i % rng.choice([3, 4, 5]) == 0:                # every few columns the slide jumps or turns round
            off += step * rng.choice([2, 3, -3])
            move = -move if rng.random() < 0.5 else move
        else:
            off += step * move
    seal(doc, W, H)
    title = f"Stepped Color Bands Sliding Between {'Columns' if look == 'slant' else 'Diagonal Rows'}, Spectrum Gradient Screen Print, Contemporary Geometric Abstract Background"
    return doc, _out("shear_columns", "Sliding Color Steps", title, ["Stepped Spectrum Columns", "Sliding Color Bands", "Shifted Gradient Blocks"],
                     "A stepped gradient from dark through white to hot colours, sliced into columns that slide past each other.",
                     ["gradient", "steps", "columns", "spectrum", "screen print", "stripes", "pixel", "contemporary", "color blocks"], cols[1:9:2], bg)


# ---------------------------------------------------------------- pinched grid
HOUR = [("#FF2A3C", "#2A0E1C", ["#0A9E3F", "#0A8F8F", "#0772B8", "#0C3C96", "#5A4CA6", "#94458F", "#BC6A22"]),
        ("#29F0C0", "#071A2A", ["#FF4D8D", "#FF7A3D", "#FFC23D", "#8BD450", "#22A7E0", "#5B5BE0", "#B04BD0"]),
        ("#FFC93C", "#2A1206", ["#E63946", "#F3722C", "#90BE6D", "#43AA8B", "#277DA1", "#5E548E", "#C9184A"]),
        ("#5B8CFF", "#0A0A24", ["#F72585", "#B5179E", "#7209B7", "#3A0CA3", "#4361EE", "#4CC9F0", "#80FFDB"])]


def hourglass_grid(rng, W, H, pal=None):
    hot, deep, cols = rng.choice(HOUR)
    cols = cols[:]
    k = rng.randrange(7)
    cols = cols[k:] + cols[:k]
    bg = mix(deep, "#000000", 0.35)
    doc = Doc(W, H, bg)
    doc.layer("Grid")
    layout = rng.choice(["vertical", "horizontal", "corners", "single"])
    framed = rng.random() < 0.45 and layout != "corners"
    mg = min(W, H) * (0.04 if framed else 0.0)
    w, h = W - 2 * mg, H - 2 * mg
    cell = min(w, h) / rng.choice([17, 21, 25])
    nx, ny = max(5, round(w / cell)) | 1, max(5, round(h / cell)) | 1
    cw, ch = w / nx, h / ny
    if layout == "vertical":
        R = min(h * 0.485, w * 0.48)
        cs = [(W / 2, mg), (W / 2, H - mg)]
    elif layout == "horizontal":
        R = min(w * 0.485, h * 0.48)
        cs = [(mg, H / 2), (W - mg, H / 2)]
    elif layout == "corners":
        R = min(W, H) * 0.49
        cs = [(0, 0), (W, 0), (0, H), (W, H)]
    else:
        R = min(w, h) * 0.47
        cs = [(W / 2, H / 2)]
    lens = rng.uniform(0.62, 0.8)

    def warp(x, y):
        for cx, cy in cs:
            d = math.hypot(x - cx, y - cy) / R
            if 0 < d < 1:
                g = (math.sin(d * math.pi / 2) * lens + d * (1 - lens)) * 1.0
                g = 1 - (1 - g) ** 1.12
                return cx + (x - cx) / d * g, cy + (y - cy) / d * g
        return x, y

    def glow(x, y):                                     # lines burn bright in the pinch and sink into the dark where the grid swells
        d = min(math.hypot(x - cx, y - cy) / R for cx, cy in cs)
        return mix(deep, hot, max(0.0, min(1.0, (d - 0.12) / 0.95)) ** 1.3)
    pick = rng.choice(["columns", "columns", "rings"])
    for j in range(ny):
        for i in range(nx):
            x, y = mg + i * cw, mg + j * ch

            def quad(p):
                a, b, c, d = x + cw * p, y + ch * p, x + cw * (1 - p), y + ch * (1 - p)
                n = 4
                e = [(a + (c - a) * t / n, b) for t in range(n)] + [(c, b + (d - b) * t / n) for t in range(n)] + \
                    [(c + (a - c) * t / n, d) for t in range(n)] + [(a, d + (b - d) * t / n) for t in range(n)]
                return polygon([warp(*q) for q in e])
            mx, my = warp(x + cw / 2, y + ch / 2)
            z = abs(i - nx // 2) if pick == "columns" else max(abs(i - nx // 2), abs(j - ny // 2))
            g = glow(mx, my)
            doc.add("Grid", Shape(quad(0.0), fill=g, stroke=g, width=min(W, H) * 0.0006))
            doc.add("Grid", Shape(quad(0.1), fill=cols[z % 7]))
    what = {"vertical": "Pinched Between Two Domes", "horizontal": "Pinched from the Sides", "corners": "Swelling at the Corners", "single": "Swelling into a Sphere"}[layout]
    title = f"Glowing Color Grid {what}, 1970s Op Art Optical Illusion, Vibrant Geometric Abstract Background"
    return doc, _out("hourglass_grid", "Pinched Glowing Grid", title, ["Op Art Warped Color Grid", "Hourglass Grid Illusion", "Glowing 70s Grid"],
                     "A grid of coloured squares on glowing lines, swelling into domes and pinched where they meet.",
                     ["op art", "grid", "warped grid", "optical illusion", "1970s", "squares", "glow", "3d", "vibrant"], [hot] + cols[:4], bg)


# ---------------------------------------------------------------- stacked solids with gradient faces
TOWER = [["#0A5FD8", "#009CF0", "#00C8D8", "#8FD8A8", "#FFD000", "#FF9F2E"], ["#4B1D95", "#8B3FE0", "#FF4FA0", "#FF8A5C", "#FFD166", "#FFF0C9"],
         ["#0B3D3A", "#0E8F80", "#5FD6A2", "#E8F59A", "#FFB84D", "#FF6B4A"], ["#1B1F6B", "#3457E8", "#5CC2FF", "#D7ECFF", "#FF9CC8", "#FF4D7D"]]


def gradient_tower(rng, W, H, pal=None):
    c = rng.choice(TOWER)
    dark = rng.random() < 0.7
    bg = "#050507" if dark else rng.choice([PAPER, "#EAF0FA"])
    line = "#FFFFFF" if dark else "#16162A"
    doc = Doc(W, H, bg)
    doc.layer("Solids")
    m = min(W, H)
    lw = m * 0.0032
    K = 26

    def face(pts, a=None, b=None, cols=None, plain=None):
        P = _polys([pts])
        if plain:
            _put(doc, "Solids", P, plain)
        else:
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            i = rng.randrange(len(c) - 2) if cols is None else cols
            st = [c[i], c[i + 1], c[i + 2]]
            if rng.random() < 0.5:
                st.reverse()
            if a is None:
                a, b = ((min(xs), 0), (max(xs), 0)) if rng.random() < 0.6 else ((0, min(ys)), (0, max(ys)))
            _grad(doc, "Solids", P, a, b, _ramp(st, K))
        doc.add("Solids", Shape(polygon(pts), stroke=line, width=lw, join="round"))

    def box(x, y, w, h, d, deco=None):                   # (x, y) is the bottom left of the front
        face([(x, y - h), (x + d, y - h - d), (x + w + d, y - h - d), (x + w, y - h)])
        face([(x + w, y - h), (x + w + d, y - h - d), (x + w + d, y - d), (x + w, y)], plain=mix(c[0], "#000000", 0.12) if rng.random() < 0.6 else None)
        face([(x, y - h), (x + w, y - h), (x + w, y), (x, y)])
        if deco == "grid":
            n, r = max(3, int(w / (h / 2))), 2
            for i in range(1, n):
                doc.add("Solids", Shape(polygon([(x + w * i / n, y - h), (x + w * i / n, y)]), stroke=line, width=lw * 0.7))
            doc.add("Solids", Shape(polygon([(x, y - h / r), (x + w, y - h / r)]), stroke=line, width=lw * 0.7))
        elif deco == "steps":
            for i in range(1, 5):
                doc.add("Solids", Shape(polygon([(x, y - h * i / 5), (x + w, y - h * i / 5), (x + w + d, y - h * i / 5 - d)][:3]), stroke=line, width=lw * 0.6))
        elif deco == "window":
            q = min(w, h) * 0.32
            face(_ell(x + w / 2, y - h / 2, q, q, n=40))
            face(_ell(x + w / 2, y - h / 2, q * 0.45, q * 0.45, n=30), plain=c[4])

    def cyl(x, y, w, h, taper=1.0):
        cx, r, r2, e = x + w / 2, w / 2, w / 2 * taper, 0.24
        body = _ell(cx, y, r, r * e, 0, math.pi, 24) + _ell(cx, y - h, r2, r2 * e, math.pi, 2 * math.pi, 24)
        face(body, (cx - r, 0), (cx + r, 0))
        face(_ell(cx, y - h, r2, r2 * e), plain=None)
        if rng.random() < 0.5:                          # wavy veins round the body
            for k in (0.35, 0.6):
                y0 = y - h * k
                pts = [(cx - (r + (r2 - r) * k) + 2 * (r + (r2 - r) * k) * i / 24, y0 + math.sin(i / 24 * math.pi) * r * e + math.sin(i * 0.9) * h * 0.035) for i in range(25)]
                from .core import smooth_open
                doc.add("Solids", Shape(smooth_open(pts), stroke=line, width=lw * 0.8))

    def ball(x, y, r):
        face(_ell(x, y - r, r, r, n=56), (x - r, 0), (x + r, 0))
        if rng.random() < 0.5:
            face(_ell(x, y - r, r * 0.55, r * 0.55, n=40))
            face(_ell(x, y - r, r * 0.22, r * 0.22, n=30), plain=bg)

    def arch(x, y, w, d):                                # a thick half ring standing on its feet, with depth
        r, q, cx = w / 2, w / 2 * 0.52, x + w / 2
        back = _ell(cx + d, y - d, r, r, math.pi, 2 * math.pi, 36) + _ell(cx + d, y - d, q, q, 2 * math.pi, math.pi, 30)
        face(back, plain=mix(c[0], "#000000", 0.2))
        # the outer skin between front and back
        a0, a1 = math.pi * 1.25, 2 * math.pi
        skin = _ell(cx, y, r, r, a0, a1, 30) + _ell(cx + d, y - d, r, r, a1, a0, 30)
        face(skin)
        face(_ell(cx, y, r, r, math.pi, 2 * math.pi, 40) + _ell(cx, y, q, q, 2 * math.pi, math.pi, 34), (x, 0), (x + w, 0))

    def pyr(x, y, w, h, d):
        ax, ay = x + w / 2 + d / 2, y - h - d / 2
        face([(x + w, y), (x + w + d, y - d), (ax, ay)], plain=mix(c[0], "#000000", 0.12))
        face([(x, y), (x + w, y), (ax, ay)])
        for t in (0.3, 0.55, 0.77):
            doc.add("Solids", Shape(polygon([(x + (ax - x) * t, y + (ay - y) * t), (x + w + (ax - x - w) * t, y + (ay - y) * t)]), stroke=line, width=lw * 0.6))

    def stairs(x, y, w, h, d, n=5):
        pts = [(x, y)]
        for i in range(n):
            pts += [(x + w * i / n, y - h * (i + 1) / n), (x + w * (i + 1) / n, y - h * (i + 1) / n)]
        pts.append((x + w, y))
        for i in range(n):
            a, b, yy = x + w * i / n, x + w * (i + 1) / n, y - h * (i + 1) / n
            face([(a, yy), (b, yy), (b + d, yy - d), (a + d, yy - d)])
        face([(x + w, y), (x + w + d, y - d), (x + w + d, y - h - d), (x + w, y - h)], plain=mix(c[0], "#000000", 0.12))
        face(pts)
    # a platform, then columns of solids built up from it; the middle columns are the tallest
    d = m * 0.055
    pw = min(W * 0.93 - d * 2.6, H * 1.25)
    gx, gy = (W - pw - d * 2.6) / 2, H * (0.95 if W > H * 0.8 else 0.86)
    bh = m * 0.045
    box(gx, gy, pw, bh, d * 2.6, "grid" if rng.random() < 0.5 else None)
    n = max(3, min(6, round(pw / (m * 0.25))))
    ws = [rng.uniform(0.85, 1.2) for _ in range(n)]
    ws = [w * (pw - d * 1.2) / sum(ws) for w in ws]

    def column(x, w, y, top, dd, back):
        """Pile solids from y up to about top. Wide steady ones below, a crown on top."""
        first = True
        while True:
            room = y - top
            if room < m * 0.09:
                return
            if room < m * 0.24 and not first:
                k = rng.choice(["ball", "arch", "pyr", "ball"])
                if k == "ball":
                    ball(x + w * 0.5 + dd * 0.4, y - dd * 0.4, min(w * 0.36, room / 2))
                elif k == "arch":
                    arch(x + w * 0.06, y - dd * 0.2, w * 0.86, dd * 0.8)
                else:
                    pyr(x + w * 0.04, y - dd * 0.05, w * 0.9, min(room, w * 0.9), dd * 0.8)
                return
            k = rng.choice(["box", "box", "cyl", "cyl", "stairs", "tall"] if first else ["box", "cyl", "cone", "arch", "tall", "stairs"])
            if k in ("box", "tall"):
                h = min(room, w * (rng.uniform(0.35, 0.6) if k == "box" else rng.uniform(0.9, 1.5)))
                box(x + w * 0.03, y, w * 0.9, h, dd, rng.choice([None, "grid", "steps", "window"] if k == "tall" else [None, "grid", None]))
                y -= h
            elif k == "stairs":
                h = min(room, w * 0.8)
                stairs(x + w * 0.03, y, w * 0.9, h, dd)
                y -= h
                box(x + w * 0.45, y, w * 0.48, min(max(m * 0.05, room - h) * 0.5, w * 0.5), dd)
                return
            elif k == "arch":
                h = w * 0.45
                arch(x + w * 0.04, y, w * 0.9, dd * 0.9)
                y -= h + dd * 0.1
                bb = w * 0.12
                box(x + w * 0.03, y, w * 0.9, bb, dd)
                y -= bb
            else:
                h = min(room, w * rng.uniform(0.6, 1.1))
                cyl(x + w * 0.1 + dd * 0.5, y - dd * 0.5, w * 0.76, h, 1.0 if k == "cyl" else rng.uniform(0.4, 0.65))
                y -= h + dd * 0.5
            first = False
    base = gy - bh
    env = lambda i: H * (0.06 + 0.24 * abs((i + 0.5) / n - 0.5) * 2 + rng.uniform(0, 0.08))
    x = gx + d * 1.6
    xs = []
    for w in ws:
        xs.append(x)
        x += w * 0.985
    order = sorted(range(n), key=lambda i: -xs[i])
    for i in order:                                      # back row, from right to left so depth overlaps the right way
        column(xs[i] + d * 0.2, ws[i], base - d * 1.4, env(i), d, True)
    for i in order:                                      # a lower front row
        if rng.random() < 0.75:
            column(xs[i] - d * 1.2, ws[i] * 0.8, base - d * 0.15, base - m * rng.uniform(0.16, 0.34), d * 0.7, False)
    title = f"Surreal Tower of Geometric Solids with Gradient Faces and {'White' if dark else 'Dark'} Outlines, Isometric Monument, Contemporary Abstract Background"
    return doc, _out("gradient_tower", "Tower of Gradient Solids", title, ["Geometric Solids Tower", "Gradient Isometric Monument", "Surreal Shape Sculpture"],
                     "Boxes, cylinders, arches, stairs and spheres piled into a monument, each face a stepped gradient with a clean outline.",
                     ["isometric", "solids", "gradient", "outline", "sculpture", "monument", "surreal", "shapes", "3d"], c, bg)


STYLES = {"cube_globe": "Tumbling cubes in a lens (mixed light)", "geo_blocks": "45 degree block patchwork", "neon_shards": "Neon glass shards",
          "line_facets": "Line-built op art facets", "ring_cross": "Rings and crossed bars (grainy print)", "window_wall": "Wall of window frames (perspective)",
          "coil_tubes": "Striped wavy tubes", "slab_city": "City of slabs and wire boxes", "shear_columns": "Sliding colour step columns",
          "hourglass_grid": "Pinched glowing grid", "gradient_tower": "Tower of gradient solids"}
GENERATORS = {k: globals()[k] for k in STYLES}
