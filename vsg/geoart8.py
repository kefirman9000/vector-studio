"""Geometry from the late December references (own designs, general techniques):
  paper_canyon   - a hole cut through dozens of coloured paper sheets
  pixel_medallion- mirrored beams of big pixels with a turned one in the middle
  whirl_panels   - a page of panels, each a whirlpool of shrinking polygons
  zoom_frames    - gradient tiles and frames repeating smaller and smaller towards the middle
  glossy_blobs   - fat rounded shapes that fit into each other, with shine lines
  vapor_crystal  - a crystal over a mirror floor in a curved room of grid lines
  stripe_burst   - mirrored wedges of barcode stripes flying out from one point
  sunray_collage - a huge wheel of checkered rays over panels of arcs and discs
  facet_tiles    - small tiles of triangles and chevrons in three brights and charcoal
  arc_lattice    - arcs, bars and crosses in thin lines on one grid
  woven_rings    - bundles of rings passing over and under each other on a dotted check
  rainbow_fans   - a rosette of rhombs, each a small folded fan"""
import math

import pyclipper as pc

from .core import Doc, Path, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot, _stripes
from .geoart3 import _area, _rect
from .geoart4 import _pick
from .geoart5 import _off
from .overprint import SC, _to_path, _union
from .retro3d import seal
from .spectrum import _ramp


def _halfplane(P, a, b, c):
    """The part of a convex polygon with a*x + b*y <= c."""
    out = []
    for i, p in enumerate(P):
        q = P[(i + 1) % len(P)]
        u, v = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if u <= 0:
            out.append(p)
        if (u < 0 < v) or (v < 0 < u):
            t = u / (u - v)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def _cells(rng, W, H, n, relax=2, grow=0.0):
    """Voronoi cells: [(centre, polygon, neighbours)]."""
    pts = [(rng.uniform(0, W), rng.uniform(0, H)) for _ in range(n)]
    for it in range(relax + 1):
        out = []
        for i, (x, y) in enumerate(pts):
            P = _rect(-grow, -grow, W + grow, H + grow)
            nb = []
            for j, (u, v) in sorted(enumerate(pts), key=lambda q: math.hypot(q[1][0] - x, q[1][1] - y))[1:]:
                R = max(math.hypot(p[0] - x, p[1] - y) for p in P)
                if math.hypot(u - x, v - y) > 2 * R:
                    break
                Q = _halfplane(P, u - x, v - y, ((u * u + v * v) - (x * x + y * y)) / 2)
                if len(Q) != len(P) or Q != P:
                    nb.append(j)
                P = Q
            out.append(((x, y), P, nb))
        if it < relax:
            pts = [(sum(p[0] for p in c[1]) / len(c[1]), sum(p[1] for p in c[1]) / len(c[1])) for c in out]
    return out


# ---------------------------------------------------------------- paper canyon
SHEETS = [("Rainbow", "#FFFDF6", ["#FFF6D0", "#FFE01E", "#FFA81E", "#FF5A1E", "#E81E2E", "#C01E6A", "#7A2A9A", "#3A3AA8", "#1E8AA8", "#1EA88A", "#F0C81E", "#F07A1E"]), ("Ocean", "#F4FBFF", ["#D8F4F8", "#8AE0E8", "#3AB8D8", "#1E80C8", "#1E4AA8", "#2A2A7A", "#5A3AA8", "#A85AC8", "#F08AC0"]),
          ("Ember", "#FFF4E8", ["#FFE0B0", "#FFB85A", "#FF8A2A", "#F0502A", "#C82A3A", "#8A1A4A", "#4A1440", "#7A2A6A", "#D84A6A"]), ("Meadow", "#FBFFF0", ["#EAF8B0", "#B8E05A", "#5AC05A", "#1E9A6A", "#0E6A6A", "#1E3A5A", "#E0B83A", "#F08A4A"]), ("Night", "#12102A", ["#2A1E5A", "#5A2A9A", "#A83AC0", "#F05AA8", "#FF9A8A", "#FFD88A", "#6AE0D8", "#2A8AD0"])]


def paper_canyon(rng, W, H, pal=None):
    name, page_c, cols = rng.choice(SHEETS)
    doc = Doc(W, H, page_c)
    doc.layer("Sheets")
    page = _page(W, H)
    m = min(W, H)
    N = rng.choice([44, 52, 60])
    lobes = rng.choice([7, 9, 11, 13])
    ax, ay = min(W * 0.53, H * 1.05), min(H * 0.53, W * 1.05)
    dx, dy = rng.uniform(-0.12, 0.12) * W, rng.uniform(0.05, 0.22) * H
    seeds = [(rng.randint(2, 6), rng.uniform(0, 6.3), rng.uniform(0.2, 0.5)) for _ in range(4)]
    a0, twist = rng.uniform(0, 6.3), rng.uniform(-0.5, 0.5)
    cyc = rng.uniform(1.6, 2.6)
    ramp = _ramp(cols + cols[1:-1][::-1], 200)
    depth = m * 0.006

    def sheet(i):
        t = i / N
        s = (1 - t) ** 1.25
        sharp = min(1, t * 2.2)
        pts = []
        n = lobes * 24
        for q in range(n):
            a = q / n * 2 * math.pi
            u = a * lobes + a0 + twist * t * 6
            soft = math.cos(u) + 0.35 * math.cos(2 * u + 1.1) + 0.28 * math.sin(3 * u)
            tri = 1 - 4 * abs((u / (2 * math.pi)) % 1.0 - 0.5)
            w = soft * (1 - sharp) * 0.13 + tri * sharp * 0.13
            w += 0.05 * sum(k * math.sin(f * a + p) for f, p, k in seeds) * (1 - 0.5 * t) + 0.012 * math.sin(a * 53 + i * 2.1)
            r = s * (0.86 + w)
            pts.append((W / 2 + dx * (1 - s) + ax * r * math.cos(a), H / 2 + dy * (1 - s) + ay * r * math.sin(a)))
        return pts
    for i in range(N):
        P = _clip(_polys([sheet(i)]), page, AND)
        if not P or _area(P) < m * m * 0.00004:
            break
        c = ramp[int((i / N * cyc % 1.0) * 199)] if name != "Rainbow" or i / N < 0.75 else rng.choice(cols[1:])
        c = mix(c, "#0A0614", 0.42 * (i / N) ** 1.4)
        d = depth * (1 - i / N) ** 0.5 + m * 0.0012
        _put(doc, "Sheets", P, mix(c, "#0A0614", 0.5))                 # the sheet above keeps the light off its upper edge
        for z, f in ((1.0, 0.22), (1.9, 0.0)):
            low = [[(x + int(d * 0.35 * z * SC), y + int(d * z * SC)) for x, y in r] for r in P]
            _put(doc, "Sheets", _clip(low, P, AND), mix(c, "#0A0614", f))
    seal(doc, W, H)
    title = f"Layered Paper Cut Canyon in {name} Colors, Deep Hole through Stacked Sheets, 3D Papercraft Tunnel Illusion, Vibrant Abstract Background"
    return doc, _out("paper_canyon", "Paper Cut Canyon", title, ["Layered Paper Tunnel", "3D Paper Cut Hole", "Stacked Paper Art"],
                     "A jagged hole cut through dozens of coloured sheets, each a little smaller than the one above.",
                     ["paper cut", "layers", "3d", "tunnel", "papercraft", "depth", "vibrant", "hole", "psychedelic"], cols[1:6], page_c)


# ---------------------------------------------------------------- pixel medallion
PIX = [("#FFFCD8", ["#FF6A14", "#FFF000", "#2A80B8", "#4F4FFF", "#0A0A0A", "#52DC38", "#F40A18", "#3898DC", "#900080", "#2ADCC4", "#FF3888"]), ("#1A1230", ["#FF5DA2", "#FFC93C", "#3ABEFF", "#7C5CFF", "#F6F0FF", "#2EE6A8", "#FF7A3C", "#B03AE0"]),
       ("#F4E9D8", ["#B8321E", "#E0A03A", "#1E5A6A", "#2A2A3A", "#6A9A8A", "#D86A4A", "#8A2A4A", "#F4D8A0"]), ("#EAF6FF", ["#0A3AA8", "#FF4A3A", "#FFC81E", "#12101E", "#1EB4A0", "#8A4AE0", "#FF9AC8"])]


def pixel_medallion(rng, W, H, pal=None):
    bg, cols = rng.choice(PIX)
    cols = cols[:]
    rng.shuffle(cols)
    doc = Doc(W, H, bg)
    for l in ("Outside", "Middle"):
        doc.layer(l)
    m = min(W, H)

    def design(n):
        """Colours for one eighth of a square n across; the rest is mirrored."""
        d_w, p = rng.choice([3, 4]), [rng.choice(cols) for _ in range(16)]
        for i in range(1, 16):
            while p[i] == p[i - 1]:
                p[i] = rng.choice(cols)
        reach = rng.choice([n - 1, n - 2, int(n * 0.8)])
        core = rng.choice([2, 3])
        bars = rng.choice([1, 2])
        arrow = rng.randint(int(n * 0.45), int(n * 0.7))
        g = {}
        for i in range(n):
            for j in range(i + 1):
                d, s = i - j, i + j
                c = None
                if i <= core:                                       # rings round the middle
                    c = p[i]
                elif d <= d_w and i <= reach:                       # the diagonal beam, striped along its length
                    c = p[4 + d]
                elif j <= 2 and arrow <= i <= n:                     # chevrons on the axes
                    c = p[9 + (i + j) % 3] if i - j >= arrow - 1 else None
                elif i < arrow and j <= i - d_w:
                    c = p[12 + (i // bars) % 2]
                elif arrow <= i and s <= arrow + 3 + (n - arrow):
                    c = p[9 + (i + j) % 3] if (i + j) % 3 < 2 or j < 4 else None
                g[i, j] = c
        return g

    def lay(layer, g, n, cx, cy, u, ang, fill=None):
        groups = {}
        for x in range(-n, n):
            for y in range(-n, n):
                a, b = (x if x >= 0 else -x - 1), (y if y >= 0 else -y - 1)
                c = g.get((max(a, b), min(a, b))) or fill
                if c:
                    groups.setdefault(c, []).append((x, y))
        for c, cells in groups.items():
            cells.sort(key=lambda q: (q[1], q[0]))
            runs = []
            for x, y in cells:
                if runs and runs[-1][1] == y and runs[-1][2] == x:
                    runs[-1][2] = x + 1
                else:
                    runs.append([x, y, x + 1])
            _put(doc, layer, _clip(_union(_polys([_rot(_rect(cx + a * u, cy + y * u, cx + b * u, cy + (y + 1) * u), ang, cx, cy) for a, y, b in runs])), _page(W, H), AND), c)
    n = rng.choice([12, 14, 16])
    u = m / 2 / n
    many = rng.random() < 0.35
    g = design(n)
    N = math.ceil(max(W, H) / 2 / u) + 1
    big = {}
    for i in range(N):                                               # past the square the design folds back like a mirror
        for j in range(i + 1):
            f = lambda q: q % (2 * n) if q % (2 * n) < n else 2 * n - 1 - q % (2 * n)
            a, b = f(i), f(j)
            big[i, j] = g.get((max(a, b), min(a, b)))
    inv = {k: big.get((max(0, N - 1 - k[1]), max(0, N - 1 - k[0]))) for k in big} if rng.random() < 0.0 else big
    lay("Outside", inv, N, W / 2, H / 2, u, 0)
    if not many:
        n2 = rng.choice([9, 10, 11])
        u2 = m * rng.uniform(0.27, 0.33) / n2
        lay("Middle", design(n2), n2, W / 2, H / 2, u2, math.pi / 4, bg)
    seal(doc, W, H)
    title = "Pixel Block Mandala with Mirrored Beams and Chevrons, Bold 8 Bit Quilt Symmetry, Bright Geometric Folk Mosaic Background"
    return doc, _out("pixel_medallion", "Pixel Block Medallion", title, ["8 Bit Mandala Pattern", "Pixel Quilt Mosaic", "Symmetric Block Pattern"],
                     "Rows of big square pixels mirrored eight ways, with a second medallion turned on its corner.",
                     ["pixel art", "mandala", "symmetry", "quilt", "8 bit", "mosaic", "folk", "squares", "bright"], cols[:5], bg)


# ---------------------------------------------------------------- whirling panels
WHIRL = [("#2E4A1E", ["#FF3EC0", "#5A1EFF", "#FF1E1E", "#1E3AFF", "#FF5A1E", "#1EB4F0", "#0A0A0A"]), ("#0E0E16", ["#FF5A5F", "#FFC93C", "#2EC4B6", "#5F6BFF", "#FF9FD0", "#F4F4F0"]), ("#F6EFE0", ["#1E3A5F", "#D1495B", "#EDAE49", "#2A8C82", "#6A3A7A", "#E4572E"]),
         ("#1B1464", ["#FF6B4A", "#FFD93D", "#6BE0C0", "#FF8FC7", "#F6F1FF", "#4AA0FF"]), ("#FFD21E", ["#111114", "#E8203A", "#1E4AE0", "#FFFFFF", "#1E9A5A"])]


def whirl_panels(rng, W, H, pal=None):
    base, cols = rng.choice(WHIRL)
    doc = Doc(W, H, base)
    doc.layer("Whirls")
    m = min(W, H)
    n = rng.choice([5, 7, 9, 12])
    cells = _cells(rng, W, H, n, 1, m * 0.02)
    t = rng.choice([0.05, 0.07, 0.09, 0.12])
    used = {}
    for i, (c, P, nb) in enumerate(cells):
        if pc.Area([(int(x), int(y)) for x, y in P]) < 0:
            P = P[::-1]
        P = [p for k, p in enumerate(P) if math.hypot(p[0] - P[k - 1][0], p[1] - P[k - 1][1]) > m * 0.03] or P
        if len(P) < 3:
            continue
        col = _pick(rng, cols, *[used[j] for j in nb if j in used])
        used[i] = col
        d = i % 2 == 0
        size = math.sqrt(abs(pc.Area([(int(x), int(y)) for x, y in P])))
        k = 0
        shade = mix(base, "#000000", 0.35) if luminance(base) > 0.02 else mix(base, "#FFFFFF", 0.1)
        while size > m * 0.012 and k < 90:
            _put(doc, "Whirls", _clip(_polys([P]), _page(W, H), AND), base if k % 2 == 0 else mix(col, "#000000" if luminance(base) > 0.3 else "#FFFFFF", min(0.22, 0.004 * k)))
            L = len(P)
            f = t * (1 if k % 2 else 0.85)
            P = [(P[q][0] + (P[(q + (1 if d else -1)) % L][0] - P[q][0]) * f, P[q][1] + (P[(q + (1 if d else -1)) % L][1] - P[q][1]) * f) for q in range(L)]
            size = math.sqrt(abs(pc.Area([(int(x), int(y)) for x, y in P])))
            k += 1
        for a, b in zip(cells[i][1], cells[i][1][1:] + cells[i][1][:1]):
            doc.add("Whirls", Shape(polygon([a, b], closed=False), stroke=shade, width=m * 0.003))
    title = "Whirling Polygon Panels, Op Art Spiral Illusion in Bright Colors, Hypnotic Twisting Stripes Patchwork, Geometric Abstract Background"
    return doc, _out("whirl_panels", "Whirling Polygon Panels", title, ["Twisting Polygon Illusion", "Op Art Whirl Patchwork", "Hypnotic Spiral Panels"],
                     "Every panel turns into its own whirlpool as smaller and smaller polygons twist inwards.",
                     ["op art", "spiral", "optical illusion", "whirl", "polygons", "hypnotic", "stripes", "patchwork", "bright"], cols[:5], base)


# ---------------------------------------------------------------- frames into infinity
ZOOM = [("Neon", "#08051A", ["#FF14B4", "#1EF05A", "#1E5AFF", "#8A2AFF", "#0AE0E0", "#FF3A3A", "#F0FF8A", "#FF9AE8"]), ("Sunset", "#1A0620", ["#FF5A3C", "#FFB03C", "#FF3E8A", "#8A2AC8", "#FFE88A", "#4A2AD8", "#FF8AB8"]), ("Lagoon", "#04121E", ["#1EE0C0", "#2A8AFF", "#B4FFE0", "#6A5AFF", "#0AA08A", "#F0F8A0", "#5AD0FF"]),
        ("Candy", "#2A1048", ["#FF8AD0", "#8AF0FF", "#FFF08A", "#B48AFF", "#FF6A8A", "#8AFFC0", "#FFFFFF"])]


def _zoom_rings(doc, W, H, parts, fold, q, cols, dark, s, lv, least, m, flat=None):
    """The rings of tiles and frames, from the outermost one (as large as s, its colours from lv on) to the smallest."""
    page = _page(W, H)
    cx, cy = W / 2, H / 2
    rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]

    def shades(C, h):                                                    # so many that no step shows
        far = sum(max(abs(a - b) for a, b in zip(rgb(p), rgb(n))) for p, n in zip(C, C[1:]))
        return _ramp(C, int(max(4, min(far / 3.5, h / m * 420))))
    while s > least:
        for kind, r, off, sz, rot, c1, c2 in parts:
            for k in range(fold):
                a = (k + off) / fold * 2 * math.pi
                x, y, h = cx + s * r * math.cos(a), cy + s * r * math.sin(a), s * sz
                if x < -h * 1.5 or y < -h * 1.5 or x > W + h * 1.5 or y > H + h * 1.5:
                    continue
                A, B = cols[(c1 + lv + (k % 2) * 2) % len(cols)], cols[(c2 + lv) % len(cols)]
                sq = _rot(_rect(x - h, y - h, x + h, y + h), rot + (math.pi / 4 if k % 2 and kind != "frame" else 0), x, y)
                u, v = sq[0], sq[2]
                if flat:                                                 # only what is where: frames, tiles
                    P = _polys([sq])
                    if kind == "frame":
                        P = _clip(P, _off(P, -max(h * 0.075, m * 0.0008)) or [], SUB)
                    if kind == "tri":
                        P = _polys([[sq[0], sq[1], sq[2]]])
                    P = _clip(P, page, AND)
                    _put(doc, "Frames", P, dark if kind == "bars" else flat[kind == "frame"])
                    if kind == "bars":
                        _put(doc, "Frames", _clip(_stripes(_polys([sq]), a, h * 0.5, 0.45), page, AND), flat[0])
                    continue
                if kind == "frame":
                    P = _polys([sq])
                    I = _off(P, -max(h * 0.075, m * 0.0008))
                    if I:
                        _grad(doc, "Frames", _clip(_clip(P, I, SUB), page, AND), u, v, shades([A, mix(A, "#FFFFFF", 0.5), B], h))
                elif kind == "tile":
                    _grad(doc, "Frames", _clip(_polys([sq]), page, AND), u, v, shades([mix(A, dark, 0.15), dark], h))
                    _grad(doc, "Frames", _clip(_polys([[sq[0], sq[1], sq[3]]]), page, AND), u, v, shades([B, mix(B, dark, 0.75)], h))
                elif kind == "tri":
                    _grad(doc, "Frames", _clip(_polys([[sq[0], sq[1], sq[2]]]), page, AND), sq[1], ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2), shades([mix(A, "#FFFFFF", 0.3), mix(A, dark, 0.45)], h))
                elif kind == "gem":
                    for z in range(4):
                        _put(doc, "Frames", _clip(_polys([[sq[z], sq[(z + 1) % 4], (x, y)]]), page, AND), mix((A, B)[z % 2], dark, 0.18 * z))
                else:
                    P = _clip(_polys([sq]), page, AND)
                    _put(doc, "Frames", P, dark)
                    _put(doc, "Frames", _clip(_stripes(_polys([sq]), a, h * 0.5, 0.45), page, AND), A)      # the whole tile is striped, then cut: its stripes stay put where it runs off the page
        s /= q
        lv += 1


_ZOOMED = {}


def _zoomed(spec, cols, dark, step, w, h, flat=None):
    """The rings as they are when so many have gone by, drawn once and larger than needed: until the next one goes by, the camera only comes closer."""
    from . import export
    key = (repr(spec), tuple(cols), dark, step % len(cols), w, h, flat)
    if key not in _ZOOMED:
        while len(_ZOOMED) > 2:
            _ZOOMED.pop(next(iter(_ZOOMED)))
        parts, fold, q = spec
        W, H = 2 * round(w * q / 2), 2 * round(h * q / 2)
        doc = Doc(W, H, dark)
        doc.layer("Frames")
        s = math.hypot(w, h) * 0.95 * q ** 4                             # the first ring lies far outside: none pops up at the edge
        _zoom_rings(doc, W, H, parts, fold, q, cols, dark, s, step - 3, min(w, h) * 0.0025, min(W, H), flat)
        for sh in doc.layers[0][1]:                                      # as thin as can be: the next ring has to look the same
            sh.stroke, sh.width = sh.fill, min(W, H) * 0.00025
        _ZOOMED[key] = export.render(doc, round(max(W, H) * (1 if flat else 2))).convert("RGB")
    return _ZOOMED[key]


def zoom_frames(rng, W, H, pal=None):
    from . import anim
    name, dark, cols = rng.choice(ZOOM)
    doc = Doc(W, H, dark)
    doc.layer("Frames")
    m = min(W, H)
    fold = rng.choice([8, 8, 12])
    q = rng.choice([1.5, 1.62, 1.75])
    parts = []
    for _ in range(rng.choice([6, 7, 8])):                               # the motif: tiles and frames at set places round the ring
        parts.append((rng.choice(["tile", "tile", "tri", "tri", "frame", "frame", "gem", "bars"]), rng.uniform(0.62, 1.05), rng.choice([0, 0, 0.5]), rng.uniform(0.12, 0.27), rng.choice([0, math.pi / 4]), rng.randrange(len(cols)), rng.randrange(len(cols))))
    parts.sort(key=lambda p: (p[0] in ("frame",), -p[3]))
    if not any(p[0] == "frame" for p in parts):
        parts.append(("frame", 0.8, 0, 0.26, math.pi / 4, 0, 3))
    t = anim.t()
    if t is None:
        _zoom_rings(doc, W, H, parts, fold, q, cols, dark, math.hypot(W, H) * 0.95, 0, m * 0.012, m)
    else:                                                                # a flight into it that never ends
        for i, c in enumerate(cols):                                     # its colours, so that a change of colours reaches the painting too
            doc.add("Frames", Shape(polygon([(i * m / 40 + t * m / 90, 0), ((i + 1) * m / 40 + t * m / 90, 0), (i * m / 40, m / 40)]), fill=c))
        L, n = doc.layers[0][1], len(cols)
        gone = t * n * max(1, round(anim.per_loop(1.9) / n))             # rings that have gone by: after as many as there are colours it is the same again

        def paint(w, h, flat=None):
            from PIL import Image
            k = min(1.0, (720 if flat else 1440) / min(w, h))
            a, b = round(w * k), round(h * k)
            step = math.floor(gone + 1e-9)
            big = _zoomed((parts, fold, q), [s.fill for s in L[:n]] if not flat else ["#000000"] * n, doc.background if not flat else "#000000", step, a, b, flat)
            f = q ** (1 - (gone - step))                                 # so much more than the page it still shows
            x, y = big.width / 2, big.height / 2
            bw, bh = big.width * a * f / (2 * round(a * q / 2)) / 2, big.height * b * f / (2 * round(b * q / 2)) / 2
            im = big.resize((w, h), Image.LANCZOS, box=(max(0, x - bw), max(0, y - bh), min(big.width, x + bw), min(big.height, y + bh)))
            if flat:
                return im
            import numpy as np
            e = round(0.17 * min(w, h))                                  # new rings come up out of the dark in the middle, slowly
            x0, y0 = w // 2 - e, h // 2 - e
            yy, xx = np.mgrid[y0:y0 + 2 * e, x0:x0 + 2 * e]
            r = np.hypot(xx + 0.5 - w / 2, yy + 0.5 - h / 2) / min(w, h)
            u = np.clip((r - 0.012) / 0.140, 0, 1)
            u = (u * u * (3 - 2 * u))[..., None]
            night = np.array([int(doc.background[i:i + 2], 16) for i in (1, 3, 5)], float)
            a = np.asarray(im.crop((x0, y0, x0 + 2 * e, y0 + 2 * e))).astype(float)
            im.paste(Image.fromarray(np.clip(night + (a - night) * u + 0.5, 0, 255).astype(np.uint8)), (x0, y0))
            return im
        doc.paint = paint
    seal(doc, W, H)
    from . import press
    if press.wanted():
        kept = {}

        def part(ch):
            def mask(w, h):
                if (w, h) not in kept:
                    kept.clear()
                    if t is None:
                        from .export import render
                        q_ = Doc(W, H, "#000000")
                        q_.layer("Frames")
                        _zoom_rings(q_, W, H, parts, fold, q, cols, "#000000", math.hypot(W, H) * 0.95, 0, m * 0.012, m, ("#00FF00", "#FF0000"))
                        kept[w, h] = render(q_, max(w, h)).convert("RGB").resize((w, h))
                    else:
                        kept[w, h] = paint(w, h, ("#00FF00", "#FF0000"))
                import numpy as np
                return np.asarray(kept[w, h])[..., ch].astype(np.float32) / 255
            return mask
        doc.parts = {"logo": part(0), "balls": part(1)}
    title = f"Infinite Zoom of Glowing Frames and Tiles in {name} Colors, Kaleidoscope Fractal Geometry, Psychedelic Digital Mandala Background"
    return doc, _out("zoom_frames", "Infinite Frame Kaleidoscope", title, ["Fractal Frame Mandala", "Kaleidoscope Zoom Tiles", "Psychedelic Digital Geometry"],
                     "Gradient tiles and bright frames repeat around the middle, smaller with every ring.",
                     ["kaleidoscope", "fractal", "mandala", "frames", "psychedelic", "digital", "neon", "infinity", "vibrant"], cols[:5], dark)


# ---------------------------------------------------------------- interlocking blobs
def _soften(ring, reach):
    """A closed outline with its corners melted: even points, then averaged with their neighbours."""
    pts = [(x / SC, y / SC) for x, y in ring]
    closed = pts + pts[:1]
    L = [0.0]
    for p, q in zip(closed, closed[1:]):
        L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    st = reach / 5
    n = max(16, int(L[-1] / st))
    E, i = [], 0
    for z in range(n):
        w = L[-1] * z / n
        while L[i + 1] < w:
            i += 1
        t = (w - L[i]) / ((L[i + 1] - L[i]) or 1)
        E.append((closed[i][0] + (closed[i + 1][0] - closed[i][0]) * t, closed[i][1] + (closed[i + 1][1] - closed[i][1]) * t))
    k = min(5, n // 6)
    for _ in range(3):
        E = [(sum(E[(z + d) % n][0] for d in range(-k, k + 1)) / (2 * k + 1), sum(E[(z + d) % n][1] for d in range(-k, k + 1)) / (2 * k + 1)) for z in range(n)]
    return [(int(x * SC), int(y * SC)) for x, y in E]


BLB = [("#FFFFFF", ["#F5BA18", "#EE4424", "#4DAFB7", "#E77D7D", "#12695F", "#0A5A9C"]), ("#FFF4E4", ["#FF6B6B", "#4ECDC4", "#FFD93D", "#6A4C93", "#FF9F1C"]), ("#141B33", ["#FF8FA3", "#FFD166", "#06D6A0", "#5AA9FF", "#F6F2FF"]), ("#F2E6FF", ["#7B2CBF", "#FF6D00", "#FF9E00", "#3C096C", "#E0559A", "#2AA5A0"]),
       ("#E3F4EA", ["#1B7A5A", "#F2784B", "#F9C74F", "#234E70", "#EF9FB4"])]


def glossy_blobs(rng, W, H, pal=None):
    bg, cols = rng.choice(BLB)
    doc = Doc(W, H, bg)
    for l in ("Blobs", "Shine"):
        doc.layer(l)
    m = min(W, H)
    n = int(rng.choice([46, 60, 80]) * max(W, H) / m)
    cells = _cells(rng, W, H, n, 2)
    a = math.sqrt(W * H / n)
    free = set(range(n))
    groups = []
    while free:                                                    # join neighbours into long, bent shapes
        i = rng.choice(sorted(free))
        free.discard(i)
        g = [i]
        for _ in range(rng.choice([0, 1, 2, 3, 3, 4, 5])):
            e = g[-1]
            nx = [j for j in cells[e][2] if j in free and sum(j in cells[q][2] for q in g) <= 2]
            if not nx:
                break
            j = rng.choice(nx)
            g.append(j)
            free.discard(j)
        groups.append(g)
    owner = {c: k for k, g in enumerate(groups) for c in g}
    col = {}
    gap = a * rng.uniform(0.1, 0.16)
    edge = _polys([_rect(gap, gap, W - gap, H - gap)])
    for k, g in enumerate(groups):
        near = {col[owner[j]] for c in g for j in cells[c][2] if owner[j] in col}
        col[k] = _pick(rng, cols, *near)
        P = _union(_off(_union(_polys([cells[c][1] for c in g])), 2))
        P = _clip(P, edge, AND)
        P = _off(P, -gap / 2)
        r = a * 0.27                                                 # round the outer corners, then the inner ones
        Q = _off(_off(P, -r, pc.JT_ROUND) or [], r, pc.JT_ROUND) or _off(_off(P, -r * 0.45, pc.JT_ROUND) or [], r * 0.45, pc.JT_ROUND)
        if not Q:
            continue
        Q = _off(_off(Q, r * 0.8, pc.JT_ROUND), -r * 0.8, pc.JT_ROUND)
        Q = [_soften(r_, a * 0.2) for r_ in Q]
        _put(doc, "Blobs", Q, col[k])
        S = _off(Q, -a * 0.075, pc.JT_ROUND)
        c = mix("#FFFFFF", bg, 0.0) if luminance(col[k]) < 0.75 else mix(col[k], "#4A2A6A", 0.4)
        for ring in S or []:                                          # shine: broken lines along the edges that face the light
            pts = [(x / SC, y / SC) for x, y in ring]
            if not pc.Orientation(ring) or len(pts) < 8:
                continue
            L = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:] + pts[:1]))
            M = max(40, int(L / (a * 0.03)))
            E, acc, i = [], 0.0, 0
            closed = pts + pts[:1]
            for z in range(M):
                want = L * z / M
                while i < len(pts) - 1 and acc + math.hypot(closed[i + 1][0] - closed[i][0], closed[i + 1][1] - closed[i][1]) < want:
                    acc += math.hypot(closed[i + 1][0] - closed[i][0], closed[i + 1][1] - closed[i][1])
                    i += 1
                d = math.hypot(closed[i + 1][0] - closed[i][0], closed[i + 1][1] - closed[i][1]) or 1
                t = min(1, (want - acc) / d)
                E.append((closed[i][0] + (closed[i + 1][0] - closed[i][0]) * t, closed[i][1] + (closed[i + 1][1] - closed[i][1]) * t))
            lit = []
            for z in range(M):
                p, q = E[(z - 2) % M], E[(z + 2) % M]
                d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
                lit.append(((q[1] - p[1]) * 0.8 + (q[0] - p[0]) * 0.6) / d > 0.45)      # facing up and to the right
            if all(lit) or not any(lit):
                continue
            z0 = next(z for z in range(M) if lit[z] and not lit[z - 1])
            run = []
            for z in range(M + 1):
                w = (z0 + z) % M
                if z < M and lit[w]:
                    run.append(E[w])
                else:
                    if len(run) > 7:
                        cut = int(len(run) * rng.uniform(0.62, 0.8))
                        for R in ((run[:cut], run[cut + 3:]) if len(run) > 14 else (run,)):
                            if len(R) > 2:
                                doc.add("Shine", Shape(polygon(R, closed=False), stroke=c, width=a * 0.034, cap="round", join="round"))
                    run = []
    title = "Interlocking Organic Blobs with Glossy Shine Lines, Playful Liquid Shapes in Bold Flat Colors, Modern Cutout Style Abstract Background"
    return doc, _out("glossy_blobs", "Interlocking Glossy Blobs", title, ["Organic Blob Pattern", "Playful Liquid Shapes", "Glossy Cutout Blobs"],
                     "Fat rounded shapes that fit around each other like puzzle pieces, with little lines of shine.",
                     ["blobs", "organic", "liquid", "playful", "cutout", "shapes", "glossy", "colorful", "fluid"], cols[:5], bg)


# ---------------------------------------------------------------- crystal room
VAP = [("Magenta and Blue", "#0C0514", "#FF2E8A", "#4A54FF", "#8AB4FF"), ("Cyan and Violet", "#060A1E", "#1EE8E0", "#8A3AFF", "#E0B4FF"), ("Orange and Purple", "#160620", "#FF8A2A", "#8A2AE8", "#FFD88A"), ("Green and Teal", "#03120E", "#3AFF8A", "#0A8A9A", "#D8FFB4")]
SOLID = {"Octahedron": ([(0, 1.25, 0), (1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, -1.25, 0)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 1, 4)]),
         "Pyramid": ([(0, 1.15, 0), (1, -0.8, 1), (-1, -0.8, 1), (-1, -0.8, -1), (1, -0.8, -1)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1), (1, 4, 3, 2)]),
         "Cube": ([(x, y, z) for x in (-0.8, 0.8) for y in (-0.8, 0.8) for z in (-0.8, 0.8)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)])}
_g = (1 + 5 ** 0.5) / 2
_iv = [(0, a, b * _g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * _g, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * _g, 0, a) for a in (-1, 1) for b in (-1, 1)]
SOLID["Icosahedron"] = ([tuple(q * 0.62 for q in v) for v in _iv], [(i, j, k) for i in range(12) for j in range(i + 1, 12) for k in range(j + 1, 12)
                        if all(abs(sum((_iv[a][z] - _iv[b][z]) ** 2 for z in range(3)) - 4) < 1e-6 for a, b in ((i, j), (j, k), (i, k)))])


def vapor_crystal(rng, W, H, pal=None):
    name, dark, line, face, lite = rng.choice(VAP)
    doc = Doc(W, H, dark)
    for l in ("Room", "Floor", "Crystal"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    hz = H * rng.uniform(0.54, 0.6)
    lw = m * 0.0022
    # the wall: a tall soft-lit panel, and grid lines that curl down into the floor
    _grad(doc, "Room", _polys([_rect(0, 0, W, hz)]), (0, 0), (0, hz), _ramp([mix(line, dark, 0.72), mix(face, dark, 0.55), mix(line, dark, 0.5)], 30))
    pw = W * rng.uniform(0.34, 0.5)
    px = W / 2 + rng.uniform(-0.08, 0.08) * W
    _grad(doc, "Room", _polys([_rect(px - pw / 2, 0, px + pw / 2, hz)]), (0, 0), (0, hz), _ramp([mix(face, dark, 0.1), face, mix(face, lite, 0.35)], 24))
    kind = rng.choice(["sun", "peak", "door"])
    if kind == "sun":
        r = pw * 0.36
        S = _clip(_polys([_ell(px, hz - r * 0.55, r, r, n=120)]), _polys([_rect(0, 0, W, hz)]), AND)
        bars = _polys([_rect(0, hz - r * (0.02 + 0.155 * z), W, hz - r * (0.02 + 0.155 * z) + r * (0.075 - z * 0.008)) for z in range(7)])
        _grad(doc, "Room", _clip(S, bars, SUB), (0, hz - 1.55 * r), (0, hz), _ramp([lite, line], 20))
    elif kind == "peak":
        _grad(doc, "Room", _clip(_polys([[(px - pw * 0.42, 0), (px + pw * 0.42, 0), (px, hz * 0.62)]]), page, AND), (0, 0), (0, hz * 0.62), _ramp([mix(lite, dark, 0.1), mix(lite, face, 0.6)], 20))
    else:
        _put(doc, "Room", _polys([[(px - pw * 0.24, hz)] + _ell(px, hz * 0.5, pw * 0.24, pw * 0.24, math.pi, 2 * math.pi, 60) + [(px + pw * 0.24, hz)]]), dark)
    st = lambda pts, c, w, l="Room": doc.add(l, Shape(polygon(pts, closed=False), stroke=c, width=w))
    dim = mix(line, dark, 0.45)
    far = 1 / 0.035
    foc = H * 0.62
    f3 = lambda x, z: (W / 2 + x * foc / z, hz + (H - hz) / z * 1.0)
    n = 13
    for side in (-1, 1):                                                # the wall lines run down and bend forward
        for i in range(1, n):
            x = W / 2 + side * (i / n) ** 0.9 * W * 0.62
            if x < -lw or x > W + lw:
                continue
            st([(x, 0), (x, hz)], dim, lw)
    for j in range(1, 12):
        y = hz * j / 12
        sag = hz * 0.05 * (1 - j / 12)
        st([(W * q / 40, y - sag * ((q / 20 - 1) ** 2) * 2) for q in range(41)], dim, lw)
    # floor
    _grad(doc, "Floor", _polys([_rect(0, hz, W, H)]), (0, hz), (0, H), _ramp([mix(line, dark, 0.6), dark, mix(dark, "#000000", 0.5)], 24))
    sd = rng.uniform(-0.5, 0.5)
    cx, cy, R = W * rng.uniform(0.4, 0.6), hz - m * 0.12, m * rng.uniform(0.21, 0.26)
    sname = rng.choice(list(SOLID))
    V, F = SOLID[sname]
    ry, rx = rng.uniform(0.2, 1.3), rng.uniform(-0.35, 0.1)

    def view(v):
        x, y, z = v
        x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
        y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
        k = 4.2 / (4.2 - z)
        return cx + x * R * k, cy - y * R * k, z
    Q = [view(v) for v in V]
    low = max(q[1] for q in Q)
    ground = max(low + m * 0.02, hz + (H - hz) * 0.12)

    def solid(layer, T, fade):
        for f in sorted(F, key=lambda f: sum(Q[i][2] for i in f) / len(f)):
            P = [T(Q[i]) for i in f]
            a = sum((P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1]) for i in range(len(P)))
            zc = sum(Q[i][2] for i in f) / len(f)
            lit = 0.5 + 0.5 * math.sin(sum(Q[i][0] - cx for i in f) / len(f) / R * 1.7 + 0.8)
            c0, c1 = mix(mix(face, lite, 0.75 * lit), dark, 0.1), mix(face, dark, 0.65 - 0.3 * lit)
            top, bot = min(P, key=lambda p: p[1]), max(P, key=lambda p: p[1])
            C = _clip(_polys([P]), page, AND)
            _grad(doc, layer, C, top, bot, [mix(c, dark, fade) for c in _ramp([c0, c1], 14)])
            tri = P[:3]                                                    # a fine lattice inside each face
            for z in range(1, 6):
                t = z / 6
                for A, B, D in ((tri[0], tri[1], tri[2]), (tri[1], tri[2], tri[0])):
                    p, q = (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t), (A[0] + (D[0] - A[0]) * t, A[1] + (D[1] - A[1]) * t)
                    if len(P) == 4:
                        p, q = ((P[0][0] + (P[1][0] - P[0][0]) * t, P[0][1] + (P[1][1] - P[0][1]) * t), (P[3][0] + (P[2][0] - P[3][0]) * t, P[3][1] + (P[2][1] - P[3][1]) * t)) if A is tri[0] else ((P[0][0] + (P[3][0] - P[0][0]) * t, P[0][1] + (P[3][1] - P[0][1]) * t), (P[1][0] + (P[2][0] - P[1][0]) * t, P[1][1] + (P[2][1] - P[1][1]) * t))
                    if max(p[1], q[1]) < H * 1.02:
                        st([p, q], mix(mix(line, lite, 0.4), dark, fade * 0.9 + 0.15), lw * 0.7, layer)
            doc.add(layer, Shape(polygon(P), stroke=mix(lite, dark, fade), width=lw * 2.4, join="round"))
    solid("Floor", lambda q: (q[0], 2 * ground - q[1] + 0.0), 0.72)
    for z in range(17):                                                 # floor lines, brighter and fatter towards us
        t = (z / 16) ** 2.3
        y = hz + (H - hz) * t
        st([(0, y), (W, y)], mix(line, dark, 0.45 * (1 - t)), lw * (0.7 + 3.4 * t), "Floor")
    vx = W / 2 + sd * W * 0.3
    for i in range(-22, 23):
        x1 = vx + i * W * 0.16
        w = lw * 2.6
        _put(doc, "Floor", _clip(_polys([[(vx + i * W * 0.011 - lw * 0.25, hz), (vx + i * W * 0.011 + lw * 0.25, hz), (x1 + w * (4 if i == 2 else 1), H), (x1 - w * (4 if i == 2 else 1), H)]]), page, AND), mix(line, dark, 0.0 if i == 2 else 0.18))
    st([(0, hz), (W, hz)], lite, lw * 1.6, "Floor")
    solid("Crystal", lambda q: (q[0], q[1]), 0.0)
    seal(doc, W, H)
    title = f"Floating {sname} Crystal over a Mirror Grid Floor in {name}, Vaporwave Room, Retro 90s Computer Graphics, Synthwave 3D Background"
    return doc, _out("vapor_crystal", "Vaporwave Crystal Room", title, ["Synthwave Crystal Grid", "Retro 3D Polyhedron Room", "90s Computer Graphics Scene"],
                     "A lattice crystal hangs over a shiny grid floor in an early computer graphics room.",
                     ["vaporwave", "synthwave", "crystal", "grid", "3d", "retro", "90s", "reflection", "polyhedron"], [line, face, lite, dark], dark)


# ---------------------------------------------------------------- stripe burst
BURST = [("#0C1A22", ["#FF5A0A", "#FF1E6A", "#FFC8E4", "#FFFFFF", "#1E78B8", "#0E3A58", "#C85A5A", "#FF7A1E"]), ("#160A2A", ["#FFD21E", "#FF5A8A", "#FFFFFF", "#8A4AFF", "#2AD0C8", "#3A1A7A", "#FF8A3A"]), ("#0A1C14", ["#D8FF3A", "#1EC87A", "#FFFFFF", "#FF7AB0", "#0A5A4A", "#FFB03A", "#1E8AC8"]),
         ("#1A0E0A", ["#F0502A", "#F8B04A", "#FFF4DC", "#2A6A7A", "#8A2A3A", "#E8D0A0", "#123A48"])]


def stripe_burst(rng, W, H, pal=None):
    dark, cols = rng.choice(BURST)
    doc = Doc(W, H, dark)
    doc.layer("Stripes")
    page = _page(W, H)
    m = min(W, H)
    R = math.hypot(W, H) * 1.3
    cy = H * rng.uniform(0.35, 0.65)
    cx = W / 2
    # one long barcode; every wedge reads it from its own place
    code = []
    p = 0.0
    while p < 1:
        run = rng.choice(["fine", "wide", "fade"])
        a, b = rng.sample(cols + [dark], 2)
        if run == "fine":
            for z in range(rng.randint(5, 11)):
                w = 0.0035 * (1 + 0.12 * z)
                code.append((p, a if z % 2 else b))
                p += w
        elif run == "wide":
            code.append((p, a))
            p += rng.uniform(0.02, 0.045)
        else:
            for z in range(8):
                code.append((p, mix(a, b, z / 7)))
                p += 0.006
    code.append((p, dark))
    half = rng.choice([6, 7, 8, 9])
    ang = [0.0]
    for z in range(half):
        ang.append(ang[-1] + rng.uniform(0.6, 1.5))
    ang = [-math.pi / 2 + a / ang[-1] * math.pi for a in ang]                    # from straight down to straight up, on the right
    scale = m * rng.uniform(1.3, 1.9)
    for z in range(half):
        a0, a1 = ang[z], ang[z + 1]
        am = (a0 + a1) / 2
        st = rng.uniform(0, 0.5)
        for s, (b0, b1) in enumerate(((a0, am), (am, a1))):
            e = b0 if s == 0 else b1                                       # the stripes run along the outer edge of the wedge and meet in the middle
            nx, ny = (-math.sin(e), math.cos(e)) if s == 0 else (math.sin(e), -math.cos(e))
            reach = R * math.sin(abs(b1 - b0))
            wedge = [(0, 0), (R * math.cos(b0), R * math.sin(b0)), (R * math.cos(b1), R * math.sin(b1))]
            dx, dy = math.cos(e), math.sin(e)
            for q in range(len(code) - 1):
                for rep in range(3):
                    lo, hi = (code[q][0] - st + rep * code[-1][0]) * scale, (code[q + 1][0] - st + rep * code[-1][0]) * scale
                    if hi <= 0 or lo > reach:
                        continue
                    lo = max(0, lo)
                    strip = [(nx * lo - dx * R, ny * lo - dy * R), (nx * lo + dx * R, ny * lo + dy * R), (nx * hi + dx * R, ny * hi + dy * R), (nx * hi - dx * R, ny * hi - dy * R)]
                    K = _clip(_polys([strip]), _polys([wedge]), AND)
                    if not K:
                        continue
                    for mir in (1, -1):
                        J = [[(int(cx * SC + mir * x), int(cy * SC - y)) for x, y in r] for r in K]
                        J = [r if pc.Orientation(r) else r[::-1] for r in J]
                        _put(doc, "Stripes", _clip(J, page, AND), code[q][1])
    if rng.random() < 0.75:                                              # two bent bands sweeping down over the wedges
        w0, w1 = m * rng.uniform(0.05, 0.07), m * rng.uniform(0.09, 0.14)
        x0, x1 = W * rng.uniform(0.08, 0.16), W * rng.uniform(0.3, 0.42)
        n = 90
        cc = [(cx + x0 + (x1 - x0) * (q / n) ** 2.6, -m * 0.05 + (H + m * 0.1) * q / n) for q in range(n + 1)]
        for q in range(n):
            t = q / n
            ca, cb = cc[q], cc[q + 1]
            wa, wb = w0 + (w1 - w0) * t, w0 + (w1 - w0) * (q + 1) / n
            c = code[int((t * 2.2 % 1.0) * (len(code) - 1))][1]
            for mir in (1, -1):
                X = lambda x: cx + mir * (x - cx)
                _put(doc, "Stripes", _clip(_polys([[(X(ca[0]), ca[1]), (X(ca[0] + wa), ca[1]), (X(cb[0] + wb), cb[1] + 1), (X(cb[0]), cb[1] + 1)]]), page, AND), c)
                _put(doc, "Stripes", _clip(_polys([[(X(ca[0] + wa), ca[1]), (X(ca[0] + wa * 1.22), ca[1]), (X(cb[0] + wb * 1.22), cb[1] + 1), (X(cb[0] + wb), cb[1] + 1)]]), page, AND), mix(c, dark, 0.55))
    seal(doc, W, H)
    title = "Mirrored Burst of Barcode Stripes, Sharp Wedges and Chevrons Flying from the Center, Dynamic Op Art, Futuristic Geometric Abstract Background"
    return doc, _out("stripe_burst", "Mirrored Stripe Burst", title, ["Barcode Stripe Explosion", "Mirrored Op Art Wedges", "Dynamic Chevron Burst"],
                     "Barcode stripes fold into sharp wedges that fly out from one point, mirrored left and right.",
                     ["stripes", "burst", "symmetry", "op art", "chevron", "dynamic", "futuristic", "explosion", "perspective"], cols[:5], dark)


# ---------------------------------------------------------------- sun wheel collage
SUNW = [["#EE5C1A", "#17ECEE", "#E60000", "#F2C40A", "#3740A0", "#E7E9C4", "#80165F", "#EE96E6", "#08A27A", "#0A0A0A", "#0A9CD0", "#17D69A"], ["#F25C54", "#F7B267", "#1B4965", "#62B6CB", "#FFF1D6", "#5F0F40", "#0F4C5C", "#FB8B24", "#9BC53D", "#F4ACB7"],
        ["#3D1A78", "#FF5D8F", "#FFC93C", "#22CCB2", "#FFF4E0", "#FF7A3D", "#1E3A8A", "#B79CED", "#0E0E1A"]]


def sunray_collage(rng, W, H, pal=None):
    cols = rng.choice(SUNW)[:]
    rng.shuffle(cols)
    doc = Doc(W, H, cols[0])
    for l in ("Panels", "Wheel"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    put = lambda P, c, l="Panels": _put(doc, l, _clip(P, page, AND), c)
    s = m / rng.choice([3.4, 4, 4.6])
    nx, ny = math.ceil(W / s), math.ceil(H / s)
    ox, oy = (W - nx * s) / 2, (H - ny * s) / 2
    last = None
    for j in range(ny):
        for i in range(nx):
            x, y = ox + i * s, oy + j * s
            bg = _pick(rng, cols, last)
            last = bg
            C = _polys([_rect(x, y, x + s, y + s)])
            used = [bg]

            def c():
                q = _pick(rng, cols, *used[-3:])
                used.append(q)
                return q
            put(C, bg)
            k = rng.choice(["quarter", "rainbow", "discs", "bars", "sail", "quarter", "discs"])
            cl = lambda P: _clip(P, C, AND)
            if k == "quarter":
                X, Y = rng.choice([x, x + s]), rng.choice([y, y + s])
                for f in (1.0, 0.74, 0.5, 0.26):
                    put(cl(_polys([_ell(X, Y, s * f, s * f, n=120)])), c())
            elif k == "rainbow":
                for f in (0.5, 0.39, 0.29, 0.18, 0.09):
                    put(cl(_polys([_ell(x + s / 2, y + s * 0.55, s * f, s * f, math.pi, 2 * math.pi, 70)])), c())
                n = rng.choice([7, 9])
                a, b = c(), c()
                for z in range(n):
                    put(_polys([_rect(x + s * z / n, y + s * 0.55, x + s * (z + 1) / n, y + s)]), mix(a, b, abs(z - n // 2) / (n // 2)))
            elif k == "discs":                                          # two discs; where they overlap a third colour
                r1, r2 = s * 0.36, s * 0.24
                a, b = (x + s * 0.38, y + s * 0.4), (x + s * 0.62, y + s * 0.66)
                A, B = _polys([_ell(*a, r1, r1, n=90)]), _polys([_ell(*b, r2, r2, n=80)])
                D = _polys([[(x, y), (x + s, y), (x, y + s)]])
                put(D, c())
                c1, c2, c3, c4 = c(), c(), c(), c()
                put(A, c1)
                put(_clip(A, D, AND), c2)
                put(B, c3)
                put(_clip(A, B, AND), c4)
            elif k == "bars":
                put(_stripes(C, rng.choice([0, math.pi / 2]), s / rng.choice([5, 7, 9]), 0.5), c())
                put(cl(_polys([_ell(x + rng.choice([0, s]), y + s, s * 0.7, s * 0.95, n=100)])), c())
            else:                                                        # leaning sails
                for f, q in ((1.0, 0.0), (0.72, 0.0), (0.44, 0.0)):
                    put(cl(_polys([[(x, y + s)] + [(x + s * f * t / 30, y + s - s * (t / 30) ** 2.2 * 0.95) for t in range(31)] + [(x + s * f, y + s)]])), c())
    # the wheel: rings of rays in two colours, cut in a warm and a cool half
    cx, cy = W * rng.choice([0.3, 0.5, 0.7]) + rng.uniform(-0.05, 0.05) * W, H * rng.uniform(0.3, 0.62)
    n = rng.choice([24, 28, 32]) * 1
    rad = [m * q for q in (0.46, 0.33, 0.225, 0.15)]
    turn = rng.choice([0, math.pi / 2, math.pi, -math.pi / 2])
    halves = [rng.sample(cols, 6), rng.sample(cols, 6)]
    for z in range(3):
        for q in range(n):
            a0, a1 = turn + q / n * 2 * math.pi, turn + (q + 1) / n * 2 * math.pi
            hf = 0 if q < n / 2 else 1
            if z == 0 and hf == 1:                                        # the outer ring only goes half way
                continue
            put(_polys([_ell(cx, cy, rad[z], rad[z], a0, a1, 6) + _ell(cx, cy, rad[z + 1], rad[z + 1], a1, a0, 6)]), halves[hf][z * 2 + q % 2], "Wheel")
    for hf in (0, 1):
        g = rng.sample(cols, 4)
        for f, c in zip((1.0, 0.8, 0.58, 0.36), g):
            put(_polys([_ell(cx, cy, rad[3] * f, rad[3] * f, turn + hf * math.pi, turn + (hf + 1) * math.pi, 60)]), c, "Wheel")
    seal(doc, W, H)
    title = "Giant Wheel of Checkered Sun Rays over a Collage of Arcs, Discs and Rainbows, Joyful Modern Mural, Bold Geometric Abstract Background"
    return doc, _out("sunray_collage", "Sun Wheel Collage", title, ["Checkered Sun Rays", "Geometric Rainbow Mural", "Bold Circle Collage"],
                     "A huge wheel of checkered rays turns over a patchwork of arcs, sails and overlapping discs.",
                     ["sun", "rays", "rainbow", "collage", "circles", "mural", "joyful", "modern", "colorful"], cols[:5], cols[0])


# ---------------------------------------------------------------- facet tiles
FACET = [["#2CA6E0", "#E93A82", "#A8CE30"], ["#FF6B35", "#00B8A9", "#FFD23F"], ["#6C63FF", "#FF6584", "#43E0C0"], ["#F94144", "#F9C74F", "#2D9CDB"], ["#9B5DE5", "#F15BB5", "#FEE440"]]


def facet_tiles(rng, W, H, pal=None):
    br = rng.choice(FACET)
    ch = rng.choice(["#1E1B1B", "#1A2036", "#2A1E30", "#12302E"])
    grey = [ch, mix(ch, "#FFFFFF", 0.1), mix(ch, "#FFFFFF", 0.18), mix(ch, "#000000", 0.45)]
    doc = Doc(W, H, ch)
    doc.layer("Tiles")
    m = min(W, H)
    s = m / rng.choice([6, 7, 9, 11])
    nx, ny = math.ceil(W / s), math.ceil(H / s)
    ox, oy = (W - nx * s) / 2, (H - ny * s) / 2
    groups = {}
    p1, p2, f = rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(0.5, 1.1)
    q, e = rng.choice([0.29, 0.33, 0.25]), rng.choice([0.14, 0.17])
    for j in range(ny):
        for i in range(nx):
            x, y = ox + i * s + s / 2, oy + j * s + s / 2
            l = 0.13 * (0.5 + 0.5 * math.sin(i * f + p1) * math.cos(j * f + p2))
            pairs = [rng.choice(br + grey) for _ in range(12)]
            for z in range(4):
                R = lambda pts: _rot([(x + a * s, y + b * s) for a, b in pts], z * math.pi / 2, x, y)
                c = lambda k: groups.setdefault(mix(pairs[(z * 3 + k) % 12], "#FFFFFF", round(l * 40) / 40), [])
                c(0).append(R([(-0.5, -0.5), (0.5, -0.5), (0, 0)]))
                c(1).append(R([(-0.5, -0.5), (-0.5 + q, -0.5), (0, -0.5 + e * 1.6), (0, 0)]) if False else R([(-0.5, 0), (0, -0.5), (0, -0.5 + e), (-0.5 + e, 0)]))
                c(2).append(R([(-0.5, -0.5), (-0.5 + q, -0.5), (-0.5, -0.5 + q)]))
                c(1).append(R([(0, -0.28), (0.14, -0.14), (0, 0), (-0.14, -0.14)]))
    order = {}
    # triangles first, then the bands, corners and little diamonds on top
    for c, L in groups.items():
        for P in L:
            k = 0 if len(P) == 3 and abs(pc.Area([(int(a), int(b)) for a, b in P])) > s * s * 0.2 else 1
            order.setdefault((k, c), []).append(P)
    for (k, c), L in sorted(order.items(), key=lambda t: t[0][0]):
        _put(doc, "Tiles", _clip(_union(_polys(L)), _page(W, H), AND), c)
    seal(doc, W, H)
    title = "Faceted Triangle Tiles in Bright Colors and Charcoal, Kaleidoscope Diamond Mosaic, Modern Geometric Quilt Pattern Background"
    return doc, _out("facet_tiles", "Faceted Triangle Tiles", title, ["Triangle Mosaic Pattern", "Geometric Diamond Tiles", "Modern Quilt Mosaic"],
                     "Hundreds of small tiles cut into triangles, bands and diamonds, no two the same.",
                     ["mosaic", "triangles", "tiles", "quilt", "diamond", "kaleidoscope", "pattern", "bright", "charcoal"], br + [ch], ch)


# ---------------------------------------------------------------- arcs on a grid
LAT = [("#000000", ["#FF9000", "#DC1650", "#7A0AFF", "#C8D8EC"]), ("#0A1230", ["#FFD23F", "#FF5D8F", "#3AE0D0", "#F4F4FF"]), ("#F6F1E6", ["#1B1B3A", "#E4572E", "#2A8C82", "#E8A818"]), ("#1A0A24", ["#FF4FA3", "#FFB03A", "#8A5BFF", "#5AF0C0"]), ("#04221E", ["#D8FF5A", "#FF8A5A", "#2AE0A0", "#F4FFF0"])]


def arc_lattice(rng, W, H, pal=None):
    bg, cols = rng.choice(LAT)
    doc = Doc(W, H, bg)
    for l in ("Behind", "Front"):
        doc.layer(l)
    m = min(W, H)
    u = m / rng.choice([8, 10, 12])
    lw = m * rng.choice([0.0032, 0.004])
    X, Y = math.ceil(W / u) + 1, math.ceil(H / u) + 1
    paths = {}

    def st(layer, c, pts):
        p = paths.setdefault((layer, c), Path())
        p.M(*pts[0])
        for q in pts[1:]:
            p.L(*q)
    y = -rng.choice([0, 1])
    last = None
    while y < Y:
        h = rng.choice([1, 2, 2, 2, 3])
        # every band gets a dense net of arcs or bars across the page, then one or two lighter things over it
        first = rng.choice(["cups", "caps", "cups", "caps", "bars"])
        for pas, k in enumerate([first] + rng.sample(["cups", "caps", "bars", "cross", "tri", "boxes", "cross"], rng.choice([1, 2, 2]))):
            c = rng.choice([q for q in cols if q != last])
            last = c
            a = 0 if pas == 0 and rng.random() < 0.7 else rng.randrange(0, max(1, X // 2))
            b = X + 3 if pas == 0 or rng.random() < 0.5 else min(X + 3, a + rng.randint(max(4, X // 3), X))
            dense = pas == 0
            lay = "Front" if k in ("cups", "caps") else "Behind"
            y0, y1 = y * u, (y + h) * u
            st(lay, c, [(a * u, y0), (b * u, y0)])
            st(lay, c, [(a * u, y1), (b * u, y1)])
            if k in ("cups", "caps"):
                r = h * u
                step = rng.choice([u / 5, u / 4, u / 3]) if dense else rng.choice([u / 2, u, r])
                x = a * u
                while x + 2 * r <= b * u + 1:
                    st(lay, c, _ell(x + r, y0 if k == "cups" else y1, r, r, *((math.pi, 0) if k == "cups" else (math.pi, 2 * math.pi)), n=48) if k == "caps" else _ell(x + r, y0, r, r, 0, math.pi, 48))
                    x += step
            elif k == "bars":
                step = rng.choice([u / 6, u / 4]) if dense else rng.choice([u / 2, u])
                x = a * u
                while x <= b * u + 1:
                    st(lay, c, [(x, y0), (x, y1)])
                    x += step
            elif k in ("cross", "tri"):
                x = a * u
                while x + h * u <= b * u + 1:
                    st(lay, c, [(x, y0), (x + h * u, y1)])
                    if k == "cross":
                        st(lay, c, [(x + h * u, y0), (x, y1)])
                    x += h * u * (1 if k == "cross" else 0.5)
            else:
                x = a * u
                while x <= b * u + 1:
                    st(lay, c, [(x, y0), (x, y1)])
                    x += h * u
                st(lay, c, [(a * u, (y0 + y1) / 2), (b * u, (y0 + y1) / 2)])
        y += rng.choice([h, max(1, h - 1)])
    for (l, c), p in paths.items():
        doc.add(l, Shape(p, stroke=c, width=lw, join="round"))
    title = "Lattice of Overlapping Arcs, Bars and Crosses in Thin Bright Lines, Generative Grid Geometry, Modern Technical Line Art Background"
    return doc, _out("arc_lattice", "Arc and Bar Lattice", title, ["Overlapping Arc Lines", "Generative Grid Line Art", "Thin Line Geometry"],
                     "Rows of arcs, bars and crosses drawn in thin lines on one strict grid, piling up into dense nets.",
                     ["line art", "arcs", "grid", "generative", "lattice", "thin lines", "modern", "technical", "overlap"], cols, bg)


# ---------------------------------------------------------------- woven rings
RINGS = [("#2A48DC", "#4ABEB0", ["#FF7AB0", "#FFE85A", "#FF5A4A"], ["#0A3A1E", "#FF4A3A", "#123A5A", "#FFE81E", "#E83AB0"], "#4A86D8"), ("#F6E7CF", "#F2B79F", ["#E4572E", "#2A8C82", "#FFC93C"], ["#1D3557", "#E63946", "#F4A261", "#2A9D8F", "#6A4C93"], "#FFF8EA"),
         ("#2B1055", "#5A2A9A", ["#FFC93C", "#FF6FA5", "#3AE0C8"], ["#FF9A3C", "#3AE0C8", "#FF4F8B", "#FFF08A", "#6AB4FF"], "#1A0A38"), ("#FFD84A", "#FFB03A", ["#FFFFFF", "#E8203A", "#1E4AE0"], ["#111114", "#E8203A", "#FFFFFF", "#1E4AE0", "#1EA86A"], "#FFF0B0")]


def woven_rings(rng, W, H, pal=None):
    a, b, dots, cols, between = rng.choice(RINGS)
    doc = Doc(W, H, a)
    for l in ("Ground", "Rings", "Weave"):
        doc.layer(l)
    page = _page(W, H)
    m = min(W, H)
    s = m / rng.choice([9, 10, 12])
    nx, ny = math.ceil(W / s) + 1, math.ceil(H / s) + 1
    _put(doc, "Ground", _clip(_union(_polys([_rect(i * s, j * s, (i + 1) * s, (j + 1) * s) for i in range(nx) for j in range(ny) if (i + j) % 2])), page, AND), b)
    for k, c in enumerate(dots):
        _put(doc, "Ground", _clip(_polys([_ell(i * s, j * s, s * 0.34, s * 0.34, n=50) for i in range(nx + 1) for j in range(ny + 1) if (i + 2 * j) % 3 == k]), page, AND), c)
    k = 2 if max(W, H) < 1.9 * m else 3
    if rng.random() < 0.25:
        k += 1
    lng = max(W, H)
    R = min(m * 0.42, lng / (k * 0.8 + 0.5) / 2 * 1.02)
    d = R * rng.uniform(1.52, 1.66)
    C = [((W / 2 + (i - (k - 1) / 2) * d, H / 2) if W >= H else (W / 2, H / 2 + (i - (k - 1) / 2) * d)) for i in range(k)]
    n = len(cols)
    w = R * rng.uniform(0.05, 0.062)
    g = w * 0.72
    order = [cols[:] if i % 2 == 0 else cols[::-1] for i in range(k)]
    band = lambda c, z: _clip(_polys([_ell(*c, R - z * (w + g), R - z * (w + g), n=180)]), _polys([_ell(*c, R - z * (w + g) - w, R - z * (w + g) - w, n=180)]), SUB)
    rin = R - (n - 1) * (w + g) - w
    for i, c in enumerate(C):
        _put(doc, "Rings", _clip(_clip(_polys([_ell(*c, R, R, n=180)]), _polys([_ell(*c, rin, rin, n=160)]), SUB), page, AND), between)
    for i, c in enumerate(C):
        D = _polys([_ell(*c, rin * 1.01, rin * 1.01, n=160)])
        _put(doc, "Rings", _clip(D, page, AND), mix(b if i % 2 == 0 else a, "#FFFFFF" if luminance(a) < 0.5 else "#000000", 0.08))
        _put(doc, "Rings", _clip(_stripes(D, math.pi / 4 * (1 if i % 2 else -1), rin * 0.16, 0.12), page, AND), mix(b if i % 2 == 0 else a, between, 0.45))
    B = [[_clip(band(c, z), page, AND) for z in range(n)] for c in C]
    for i in range(k):
        for z in range(n):
            _put(doc, "Rings", B[i][z], order[i][z])
    for i in range(k - 1):                                              # over, under, over, under
        for z in range(n):
            for y in range(n):
                if (z + y) % 2 == 0:
                    X = _clip(B[i][z], B[i + 1][y], AND)
                    if X:
                        _put(doc, "Rings", X, order[i][z])
    # inside every ring the threads are woven into a small cloth, their tails running out over the edge
    for i, c in enumerate(C):
        t = rin * 0.115
        q = 6
        warp = [rng.choice(cols + dots) for _ in range(q)]
        weft = [rng.choice(cols + dots) for _ in range(q)]
        x0, y0 = c[0] - q * t / 2, c[1] - q * t / 2
        out = -1 if i == 0 else 1
        if 0 < i < k - 1:
            out = 0
        hor = W >= H
        for z in range(q):                                              # tails first
            if out:
                e = (0 if out < 0 else (W if hor else H))
                if hor:
                    P = _rect(min(e, c[0]), y0 + z * t + t * 0.12, max(e, c[0]), y0 + (z + 1) * t - t * 0.12)
                else:
                    P = _rect(x0 + z * t + t * 0.12, min(e, c[1]), x0 + (z + 1) * t - t * 0.12, max(e, c[1]))
                _put(doc, "Weave", _clip(_polys([P]), page, AND), weft[z] if hor else warp[z])
        _put(doc, "Weave", _polys([_rect(x0 - t * 0.5, y0 - t * 0.5, x0 + (q + 0.5) * t, y0 + (q + 0.5) * t)]), mix(cols[0], "#000000", 0.35))
        for z in range(q):
            for y in range(q):
                _put(doc, "Weave", _polys([_rect(x0 + z * t, y0 + y * t, x0 + (z + 1) * t, y0 + (y + 1) * t)]), warp[z] if (z + y) % 2 else weft[y])
    seal(doc, W, H)
    title = "Interlocking Rings Woven Over and Under on a Polka Dot Checkerboard, Bright Retro Geometry, Linked Circles, Connection Concept Background"
    return doc, _out("woven_rings", "Interwoven Color Rings", title, ["Interlocking Circle Rings", "Woven Ring Geometry", "Linked Circles Pattern"],
                     "Bundles of coloured rings weave through each other over a dotted check, a small woven cloth inside each.",
                     ["rings", "interlocking", "weave", "circles", "polka dots", "checkerboard", "connection", "retro", "bright"], cols, a)


# ---------------------------------------------------------------- rainbow rosette
FANS = [("Rainbow", ["#FF2E4A", "#FF8A1E", "#FFE03A", "#3AD86A", "#1EB4F0", "#5A4AF0", "#D83AC8"], "#1A0A2E"), ("Candy", ["#FF5D8F", "#FF9A6A", "#FFD86A", "#6AE0B8", "#5AB4FF", "#9A7AFF"], "#3A1650"), ("Seventies", ["#5A1E1A", "#B83A1E", "#EE7A2A", "#F6B84A", "#F8E8C4", "#4A9A8A", "#1E4A52"], "#2A1210"),
        ("Neon Night", ["#FF2E8A", "#FF7A3A", "#FFE03A", "#2EF0A8", "#1EA8FF", "#8A3AFF"], "#0A0620"), ("Ocean", ["#062A5E", "#0A5AA8", "#1E9AD8", "#6AD8E8", "#D8F8F0", "#4AC0B0"], "#041430"), ("Sunset", ["#2A1258", "#6A1E8A", "#C82A8A", "#FF5A6A", "#FF9A4A", "#FFE08A"], "#160830")]


def rainbow_fans(rng, W, H, pal=None):
    """A rosette of rhombs: every rhomb is a small folded fan, light on one side and shaded on the other."""
    name, cols, deep = rng.choice(FANS)
    doc = Doc(W, H, deep)
    doc.layer("Fans")
    page = _page(W, H)
    m = min(W, H)
    n = rng.choice([8, 10, 12, 12, 16])
    full = rng.random() < 0.65
    unit = (math.hypot(W, H) / 2 * 1.02 if full else m * 0.485) * math.sin(math.pi / n)
    cx, cy = W / 2, H / 2
    a0 = -math.pi / 2 + rng.choice([0, math.pi / n])
    e = [(math.cos(a0 + 2 * math.pi * j / n), math.sin(a0 + 2 * math.pi * j / n)) for j in range(n)]

    def V(j, k):
        return cx + unit * sum(e[(j + q) % n][0] for q in range(k)), cy + unit * sum(e[(j + q) % n][1] for q in range(k))
    ramp = _ramp(cols + cols[:1], 240)
    look = lambda t: ramp[int((t % 1.0) * 239)]
    s = rng.choice([4, 5, 6])                                              # folds on each half of a fan
    turn = rng.uniform(0.1, 0.22) * rng.choice([1, -1])
    spread = rng.uniform(0.35, 0.6)
    swirl = rng.choice([0, 0, 1.0 / n, 2.0 / n])
    flip = rng.random() < 0.5
    for k in range(1, n // 2 + (n % 2)):
        for j in range(n):
            I, A, B, O = V(j + 1, k - 1), V(j, k), V(j + 1, k), V(j, k + 1)
            out = (k % 2 == 0) if flip else False
            tip, far = (O, I) if out else (I, O)
            base = k * turn + j * swirl
            for side, P in ((0, A), (1, B)):
                for z in range(s):
                    t0, t1 = z / s, (z + 1) / s
                    q = [tip, (P[0] + (far[0] - P[0]) * t0, P[1] + (far[1] - P[1]) * t0), (P[0] + (far[0] - P[0]) * t1, P[1] + (far[1] - P[1]) * t1)]
                    c = look(base + spread * z / s)
                    c = mix(c, deep, 0.3 if side else 0.0) if z % 2 == 0 else mix(c, "#FFFFFF", 0.0 if side else 0.22)
                    C = _clip(_polys([q]), page, AND)
                    if C:
                        r = max(math.hypot(q[1][0] - tip[0], q[1][1] - tip[1]), 1)
                        ux, uy = (q[1][0] + q[2][0]) / 2, (q[1][1] + q[2][1]) / 2
                        _grad(doc, "Fans", C, tip, (ux, uy), _ramp([mix(c, deep, 0.42), c, mix(c, "#FFFFFF", 0.08)], 7))
    seal(doc, W, H)
    title = f"{name} Rosette of Folded Fans, {n} Fold Star Mandala with Faceted Rhombs, Kaleidoscope Jewel Geometry, Vivid Abstract Background"
    return doc, _out("rainbow_fans", "Folded Fan Rosette", title, [f"{name} Star Mandala", "Faceted Rhomb Rosette", "Kaleidoscope Fan Star"],
                     "Rhombs fan out from the middle, each one a small folded fan with a bright and a shaded side.",
                     ["rosette", "mandala", "kaleidoscope", "star", "facets", "rhombus", "folded paper", "jewel", "symmetry"], cols[:5], deep)


STYLES = {"paper_canyon": "Paper cut canyon", "pixel_medallion": "Pixel block medallion", "whirl_panels": "Whirling polygon panels", "zoom_frames": "Infinite frame kaleidoscope", "glossy_blobs": "Interlocking glossy blobs", "vapor_crystal": "Vaporwave crystal room",
          "stripe_burst": "Mirrored stripe burst", "sunray_collage": "Sun wheel collage", "facet_tiles": "Faceted triangle tiles", "arc_lattice": "Arc and bar lattice", "woven_rings": "Interwoven color rings",
          "rainbow_fans": "Folded fan rosette"}
GENERATORS = {k: globals()[k] for k in STYLES}
