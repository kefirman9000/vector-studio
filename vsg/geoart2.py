"""More geometric art in the spirit of geoart.py (own designs):
  glossy_forms     - big rings, rods and balls in stepped glossy shading, filling the page
  impossible_beams - impossible triangles from three-tone beams: one, nested, or a tiling
  stair_field      - terraces and pyramids of steps seen from above, coloured by height
  vortex_checks    - checks spiralling into a deep funnel
  woven_tubes      - a basket weave of shaded tubes
  arch_arcade      - a sunlit wall of deep arches with skies, suns, stairs and balls inside
  deep_wells       - a grid of shapes sinking towards one vanishing point
  striped_spheres  - striped balls of every size on a striped page
"""
import math

import pyclipper as pc

from . import anim
from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, INK, PAPER, SUB, _clip, _ell, _grad, _out, _page, _polys, _put, _rot, _stripes, _vivid
from .overprint import SC
from .retro3d import seal
from .spectrum import SPECTRA, _ramp

PLAY = [("#ECE4D8", ["#E04414", "#E8D21E", "#24406E", "#7E1206"]), ("#F4E9E1", ["#0E7C7B", "#F4A259", "#D1495B", "#1D3557"]),
        ("#1A1430", ["#FF5D8F", "#FFC145", "#5B5FEF", "#1BE7C5"]), ("#DDE9F2", ["#1746A2", "#FF731D", "#FFF7E9", "#5F9DF7"]),
        ("#F6D8D2", ["#B3123A", "#FFB400", "#2B2D6E", "#F26A4B"])]


def _hull(pts):
    pts = sorted(set(pts))

    def half(ps):
        out = []
        for p in ps:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def _gloss(col, n=9):
    """Dark edge -> body colour -> soft highlight."""
    return [mix(col, "#12041E", 0.55 * (1 - i / (n * 0.55))) if i < n * 0.55 else mix(col, "#FFFFFF", 0.55 * ((i - n * 0.55) / (n * 0.45)) ** 1.4) for i in range(n)]


def _rod(doc, layer, a, b, r, col, page, light=(-0.5, -0.85), n=11):
    """A round-ended rod in stepped shading: each step a slightly smaller rod slid towards the light."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for i, c in enumerate(_gloss(col, n)):
        q, s = r * (1 - i / n) ** 0.8, r * 0.52 * i / n
        ox, oy = light[0] * s, light[1] * s
        cap = _ell(b[0] + ox, b[1] + oy, q, q, ang - math.pi / 2, ang + math.pi / 2, 36) + _ell(a[0] + ox, a[1] + oy, q, q, ang + math.pi / 2, ang + math.pi * 1.5, 36)
        _put(doc, layer, _clip(_polys([cap]), page, AND), c)


def glossy_forms(rng, W, H, pal=None):
    bg, cols = rng.choice(PLAY)
    cols = cols[:]
    rng.shuffle(cols)
    doc = Doc(W, H, bg)
    doc.layer("Forms")
    m = min(W, H)
    page = _page(W, H)
    L = (-0.5, -0.85)
    dark = luminance(bg) < 0.2

    def band(cx, cy, r, e, tilt, depth, col, inner, pegs=0, peg_col=None):
        """An open ring cut from a tube: the outside, the inside in a second colour, and the page seen through it."""
        dx, dy = -math.sin(tilt) * depth, math.cos(tilt) * depth
        f = _rot(_ell(cx, cy, r, r * e, n=90), tilt, cx, cy)
        b = [(x + dx, y + dy) for x, y in f]
        F, B = _polys([f]), _polys([b])
        hull = _polys([_hull(f + b)])
        ux, uy = math.cos(tilt), math.sin(tilt)
        p0, p1 = (cx - ux * r, cy - uy * r), (cx + ux * r, cy + uy * r)
        g = _gloss(col, 12)
        run = g[2:] + g[::-1][1:9] + [mix(col, "#12041E", 0.62)]
        inn = [mix(inner, "#12041E", t) for t in (0.62, 0.55, 0.48, 0.4, 0.32, 0.24, 0.16, 0.08, 0.0)] + [mix(inner, "#FFFFFF", t) for t in (0.1, 0.2, 0.3, 0.2)]
        if ux * L[0] + uy * L[1] < 0 and rng.random() < 0.3:
            run, inn = run[::-1], inn[::-1]
        if pegs:                                          # knobs standing out all round the back of the ring
            for i in range(pegs):
                a = 2 * math.pi * (i + 0.5) / pegs
                q = _rot([(cx + math.cos(a) * r, cy + math.sin(a) * r * e), (cx + math.cos(a) * r * 1.42, cy + math.sin(a) * r * e * 1.42)], tilt, cx, cy)
                if math.sin(a) < 0.25:
                    _rod(doc, "Forms", (q[0][0] + dx / 2, q[0][1] + dy / 2), (q[1][0] + dx / 2, q[1][1] + dy / 2), r * 0.11, peg_col, page)
        sh = pc.PyclipperOffset()
        _grad(doc, "Forms", _clip(_clip(F, B, SUB), page, AND), p0, p1, _ramp(inn, 36))
        _grad(doc, "Forms", _clip(_clip(hull, F, SUB), page, AND), p0, p1, _ramp(run, 44))
        sh.AddPaths(F, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        rim = _clip(F, sh.Execute(-m * 0.0055 * SC), SUB)
        _put(doc, "Forms", _clip(rim, page, AND), mix(inner, "#FFFFFF", 0.45))

    # flat discs far behind, then rings from the back forward with rods threading between them
    for i in range(3):
        r = m * rng.uniform(0.18, 0.34)
        _put(doc, "Forms", _clip(_polys([_ell(rng.uniform(0.05, 0.95) * W, rng.uniform(0.05, 0.95) * H, r, r, n=80)]), page, AND),
             mix(cols[i], "#12041E" if i % 2 == 0 or dark else "#FFFFFF", 0.45))
    n = rng.choice([3, 4, 4, 5])
    span = [((i + 0.5) / n, rng.uniform(0.2, 0.8)) for i in range(n)]
    rng.shuffle(span)

    def rod(k):
        a = rng.choice([math.radians(rng.uniform(-100, -70)), math.radians(rng.uniform(-20, 12)), math.radians(rng.uniform(35, 60))])
        x, y, ln = rng.uniform(0.08, 0.92) * W, rng.uniform(0.08, 0.92) * H, m * rng.uniform(0.18, 0.55)
        _rod(doc, "Forms", (x, y), (x + math.cos(a) * ln, y + math.sin(a) * ln), m * rng.uniform(0.028, 0.045), cols[k % 4], page)
    rod(0)
    rod(1)
    for i, (u, v) in enumerate(span):
        x, y = (u * W, v * H) if W >= H else (v * W, u * H)
        r = m * rng.uniform(0.27, 0.42)
        c = cols[i % 4]
        band(x, y, r, rng.uniform(0.5, 0.85), math.radians(rng.uniform(-60, 60)), r * rng.uniform(0.45, 0.85), c, cols[(i + 1) % 4],
             pegs=rng.choice([0, 0, 9, 11]) if i else 9, peg_col=cols[(i + 2) % 4])
        rod(i + 2)
        if rng.random() < 0.55:                           # a ball
            q = m * rng.uniform(0.05, 0.1)
            bx, by = x + rng.uniform(-1, 1) * r, y + rng.uniform(-1, 1) * r
            _rod(doc, "Forms", (bx, by), (bx + 0.1, by), q, cols[(i + 3) % 4], page, n=14)
    seal(doc, W, H)
    title = "Glossy 3D Rings, Rods and Spheres in Bold Colors, Playful Abstract Sculpture, Contemporary Geometric Background"
    return doc, _out("glossy_forms", "Glossy 3D Forms", title, ["Glossy 3D Abstract Shapes", "Playful Tubes and Rings", "Colorful 3D Sculpture"],
                     "Open rings, rods and balls in smooth stepped shading, tumbling over each other and off the page.",
                     ["3d", "glossy", "tubes", "rings", "sculpture", "shapes", "playful", "bold colors", "render"], cols, bg)


# ---------------------------------------------------------------- impossible triangles
TRI = [("#F7F3EA", ["#E4572E", "#17255A", "#F3C623"]), (INK, ["#FF4D8D", "#5B5FEF", "#2DE2E6"]), ("#0F2A43", ["#F6AE2D", "#F26419", "#FDF0D5"]),
       ("#F3E8FF", ["#5B21B6", "#EC4899", "#FBBF24"]), ("#E8F5E9", ["#0B6E4F", "#FA9F42", "#08415C"]), ("#FFFFFF", ["#101014", "#8A8A92", "#D9D9DE"])]


def impossible_beams(rng, W, H, pal=None):
    bg, tri = rng.choice(TRI)
    tri = tri[:]
    rng.shuffle(tri)
    doc = Doc(W, H, bg)
    doc.layer("Back")
    doc.layer("Beams")
    m = min(W, H)
    page = _page(W, H)
    s3 = math.sqrt(3)

    def penrose(cx, cy, size, bar, turn, cols, deco):
        """size: distance from the middle to the outer edges; bar: beam thickness. Three interlocking L shapes."""
        L = [size - 2 * bar, size - bar, size]
        nv = [(math.cos(turn + k * 2 * math.pi / 3), math.sin(turn + k * 2 * math.pi / 3)) for k in range(3)]

        def X(k, a, j, b):                                # the point at level a from side k and level b from side j
            (p, q), (r, s) = nv[k % 3], nv[j % 3]
            d = p * s - q * r
            return cx + (a * s - b * q) / d, cy + (p * b - r * a) / d
        for k in range(3):
            pts = [X(k - 1, L[2], k, L[1]), X(k - 1, L[1], k, L[2]), X(k, L[2], k + 1, L[1]), X(k + 1, L[1], k + 2, L[0]),
                   X(k + 1, L[0], k + 2, L[0]), X(k + 1, L[0], k, L[1])]
            P = _clip(_polys([pts]), page, AND)
            c = cols[k]
            if deco == "fade":
                _grad(doc, "Beams", P, pts[0], pts[3], [mix(c, "#FFFFFF" if j < 4 else "#000000", (0.3 - 0.075 * j) if j < 4 else 0.055 * (j - 4)) for j in range(12)])
            else:
                _put(doc, "Beams", P, c)
            if deco == "lines":                            # a line down the middle of each beam, turning with it
                mid = lambda a, b: (a + b) / 2
                h = bar * 0.09
                o, i_ = mid(L[1], L[2]), mid(L[0], L[1])
                run = [X(k - 1, mid(L[1], L[2]), k, o), X(k, o, k + 1, i_), X(k + 1, i_, k + 2, L[0])]
                ln = "#FFFFFF" if luminance(c) < 0.45 else "#111118"
                off = pc.PyclipperOffset()
                off.AddPath([(int(x * SC), int(y * SC)) for x, y in run], pc.JT_MITER, pc.ET_OPENBUTT)
                _put(doc, "Beams", _clip(off.Execute(h * SC), P, AND), ln)
            elif deco == "stripes":
                _put(doc, "Beams", _stripes(P, math.atan2(nv[k][1], nv[k][0]), bar * 0.5, 0.3), mix(c, "#FFFFFF" if luminance(c) < 0.4 else "#000000", 0.35))
    deco = rng.choice(["plain", "fade", "lines", "stripes"])
    layout = rng.choice(["tiling", "tiling", "nest", "one"])
    up = -math.pi / 2 + math.pi / 3
    if layout == "tiling":
        # up and down triangles alternating along rows
        size = m / rng.choice([4.4, 5.6, 7.0])
        side = size * 2 * s3 * 0.93
        ht = side * s3 / 2
        for j in range(-1, int(H / ht) + 2):
            for i in range(-2, int(W / (side / 2)) + 3):
                upw = (i + j) % 2 == 0
                x, y = i * side / 2, j * ht + (ht * 2 / 3 if upw else ht / 3)
                cs = tri if upw else [tri[1], tri[2], tri[0]]
                penrose(x, y, size * 0.9, size * 0.36, up + (0 if upw else math.pi), cs, deco)
    else:
        cx, cy = W / 2, H / 2 + m * 0.07
        R = m * 0.27
        if rng.random() < 0.6:
            q = m * 0.44
            _put(doc, "Back", _clip(_polys([_ell(W / 2, H / 2, q, q, n=100)]), page, AND), mix(bg, tri[1], 0.18))
            _put(doc, "Back", _stripes(_clip(_polys([_ell(W / 2, H / 2, q, q, n=100)]), page, AND), 0, m * 0.035, 0.4), mix(bg, tri[1], 0.3))
        if layout == "one":
            penrose(cx, cy, R, R * rng.uniform(0.27, 0.36), up, tri, deco)
        else:
            for i in range(3):
                r = R * (1.08, 0.66, 0.36)[i] if i else R * 1.08
                penrose(cx, cy, r, r * 0.17, up, tri[i:] + tri[:i], deco)
    seal(doc, W, H)
    title = f"Impossible Triangle{'s Tiling' if layout == 'tiling' else 's Nested Inside Each Other' if layout == 'nest' else ''}, Optical Illusion Beams in Three Colors, Geometric Abstract Background"
    return doc, _out("impossible_beams", "Impossible Triangles", title, ["Impossible Triangle Illusion", "Optical Illusion Beams", "Endless Triangle Pattern"],
                     "Three beams joined into a triangle that could never be built.",
                     ["impossible triangle", "optical illusion", "op art", "isometric", "beams", "paradox", "logo", "minimal"], tri, bg)


# ---------------------------------------------------------------- terraces
def stair_field(rng, W, H, pal=None):
    name = _vivid(rng)
    bg = INK if rng.random() < 0.6 else PAPER
    doc = Doc(W, H, bg)
    doc.layer("Steps")
    m = min(W, H)
    u = m / rng.choice([22, 28, 34])                        # half width of a tile on the page
    v, z = u * 0.5, u * rng.uniform(0.55, 0.8)
    period = rng.choice([8, 10, 12, 14])
    look = rng.choice(["pyramids", "pyramids", "ripples", "ridges", "diamond"])
    top = period / 2
    stops = [c for c in SPECTRA[name] if luminance(c) > 0.02]
    ramp = _ramp(stops, int(top) * 2 + 3)
    ph = rng.uniform(0, 6.28)

    def height(i, j):
        a, b = abs(i % period - top), abs(j % period - top)
        if look == "pyramids":                             # peaks and pits by turns
            s = 1 if (i // period + j // period) % 2 == 0 else -1
            return round(s * (top - max(a, b)) + top * 0.5) if s > 0 else round(-(top - max(a, b)) + top * 0.5)
        if look == "ripples":
            return round((math.sin(math.hypot(i, j) * 2 * math.pi / period / 1.3 + ph) + 1) * top * 0.75)
        if look == "ridges":
            return round(abs((i + 2 * int(j / 5)) % period - top) * 1.4)
        return round((a + b) * 0.9)
    n = int((W / u + H / v) / 2) + int(top * z / v) + 4
    lo = min(height(i, j) for i in range(period * 2) for j in range(period * 2))
    hs = {}
    cells = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            h = hs.setdefault((i, j), height(i, j) - lo)
            x, y = W / 2 + (i - j) * u, H / 2 + (i + j) * v - (h - top * 0.6) * z
            if -u < x < W + u and -v * 2 < y < H + (top * 2) * z + v * 2:
                cells.append((i + j, i, j, h, x, y))
    hi = max(c[3] for c in cells) or 1
    lit, dim = (0.24, 0.5)
    for _, i, j, h, x, y in sorted(cells):
        c = ramp[min(len(ramp) - 1, int(h / hi * (len(ramp) - 1)))]
        hl, hr = hs.get((i, j + 1)), hs.get((i + 1, j))
        for near, side, k in ((hl, -1, lit), (hr, 1, dim)):   # walls only where the next tile is lower
            d = h - (near if near is not None else h)
            if d > 0:
                q = [(x + side * u, y), (x, y + v), (x, y + v + d * z), (x + side * u, y + d * z)]
                doc.add("Steps", Shape(polygon(q), fill=mix(c, "#08041A", k)))
        doc.add("Steps", Shape(polygon([(x, y - v), (x + u, y), (x, y + v), (x - u, y)]), fill=c))
    seal(doc, W, H)
    what = {"pyramids": "Pyramids and Pits", "ripples": "Rippling Terraces", "ridges": "Zigzag Ridges", "diamond": "Diamond Terraces"}[look]
    title = f"Isometric Field of Steps, {what} in Stepped {name.title() if name != 'spectrum' else 'Spectrum'} Colors, 3D Optical Abstract Background"
    return doc, _out("stair_field", "Field of Steps", title, ["Isometric Stair Pattern", "Colorful Terraces 3D", "Stepped Pyramid Field"],
                     "Terraces of small blocks rising and falling across the page, each level its own colour.",
                     ["isometric", "stairs", "steps", "terraces", "pyramid", "3d", "blocks", "gradient", "optical"], ramp[::3], bg)


# ---------------------------------------------------------------- funnels
def vortex_checks(rng, W, H, pal=None):
    dark = rng.random() < 0.65
    base = INK if dark else "#FBFAF6"
    name = _vivid(rng)
    ramp = [c for c in _ramp(SPECTRA[name], 40) if (luminance(c) > 0.09 if dark else luminance(c) < 0.62)]
    mono = rng.random() < 0.2
    doc = Doc(W, H, base)
    doc.layer("Checks")
    m = min(W, H)
    cx, cy = W * rng.uniform(0.36, 0.64), H * rng.uniform(0.36, 0.64)
    arms = rng.choice([16, 20, 24, 28, 32])
    twist = rng.uniform(0.5, 1.7) * rng.choice((1, -1))
    squash, tilt = rng.uniform(0.62, 1.0), rng.uniform(0, math.pi)
    k = 2 * math.pi / arms * rng.uniform(0.85, 1.15)
    R = math.hypot(W, H) * 0.95 / squash
    rings = int(math.log(R / (m * 0.006)) / k) + 1
    flow = rng.choice(["rings", "arms", "spiral"])
    pet = rng.choice([0, 0, 3, 4, 5])                        # a soft flower wobble in the funnel
    amp = rng.uniform(0.05, 0.1) if pet else 0

    run = 0.0 if anim.t() is None else anim.t() * 2 * anim.per_loop(1.6)      # in a video the checks come up out of the funnel
    whole, run = int(run), run % 2

    def P(a, b):
        b -= run
        r = R * math.exp(-k * b)
        t = a * 2 * math.pi / arms + twist * k * b
        r *= 1 + amp * math.sin(pet * t)
        x, y = r * math.cos(t), r * math.sin(t) * squash
        return cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)
    for b in range(rings + (2 if run or whole else 0)):
        for a in range(arms):
            if (a + b) % 2:
                continue
            u = max(3, min(16, int(R * math.exp(-k * b) * k / m * 40)))      # more points on the big outer checks
            q = [P(a + t / u, b) for t in range(u)] + [P(a + 1, b + t / u) for t in range(u)] + [P(a + 1 - t / u, b + 1) for t in range(u)] + [P(a, b + 1 - t / u) for t in range(u)]
            if max(x for x, _ in q) < 0 or min(x for x, _ in q) > W or max(y for _, y in q) < 0 or min(y for _, y in q) > H:
                continue
            f = {"rings": max(0.0, min(0.999, (b - run) / rings)), "arms": abs(2 * a / arms - 1), "spiral": ((a / arms) + (b - run) / rings * 2) % 1.0}[flow]
            c = (PAPER if dark else INK) if mono else ramp[min(len(ramp) - 1, int(f * len(ramp)))]
            doc.add("Checks", Shape(polygon(q), fill=mix(c, base, 0.75 * min(1.3, max(0, (b - run) / rings - 0.55) / 0.45))))
    seal(doc, W, H)
    title = f"{'Black and White' if mono else (name.title() + ' ' if name != 'spectrum' else 'Spectrum ').strip()} Checkered Vortex Spiralling into a Funnel, Psychedelic Op Art Optical Illusion Background"
    return doc, _out("vortex_checks", "Checkered Vortex", title, ["Checkered Spiral Vortex", "Psychedelic Funnel Illusion", "Op Art Swirl"],
                     "Checks twisting down into a deep funnel, their colours flowing with the spin.",
                     ["vortex", "checkered", "spiral", "op art", "optical illusion", "psychedelic", "funnel", "swirl", "hypnotic"], ramp[::9], base)


# ---------------------------------------------------------------- weave
def woven_tubes(rng, W, H, pal=None):
    bg, cols = rng.choice(PLAY[:1] + PLAY[2:] + [("#101014", ["#F72585", "#8B2FE0", "#4361EE", "#4CC9F0"]), ("#201A17", ["#FFC93C", "#FF6B3D", "#12A594", "#F43F6B"]), ("#0E1B2A", ["#FF4D4D", "#FFD23F", "#1FC8DB", "#FFFFFF"])])
    cols = cols[:]
    rng.shuffle(cols)
    deep = mix(bg if luminance(bg) < 0.2 else cols[2], "#06030C", 0.82)
    doc = Doc(W, H, deep)
    doc.layer("Weave")
    m = min(W, H)
    page = _page(W, H)
    s = m / rng.choice([5, 6, 7, 9])
    r = s * 0.44
    ang = math.radians(rng.choice([45, 45, 0, 30]))
    R = int(math.hypot(W, H) / s / 2) + 2
    order = rng.choice(["two", "stripes", "four"])
    pick = lambda k, way: {"two": cols[0 if way == 0 else 1], "stripes": cols[k % 2] if way == 0 else cols[2 + k % 2], "four": cols[(k + 2 * way) % 4]}[order]
    ribbed = rng.random() < 0.35
    T = lambda pts: _rot([(W / 2 + x, H / 2 + y) for x, y in pts], ang, W / 2, H / 2)
    N = 18

    def piece(i, j, way):
        """The visible hump of one tube where it passes over a crossing: stepped shading across it, darker at the ends."""
        c = pick(j if way == 0 else i, way)
        L = s * 0.98
        for e, dk in ((1.0, 0.40), (0.96, 0.335), (0.92, 0.27), (0.875, 0.21), (0.83, 0.15), (0.78, 0.105), (0.73, 0.06), (0.675, 0.03), (0.62, 0.0)):
            for t in range(N):
                a, b = -r + 2 * r * t / N, -r + 2 * r * (t + 1) / N
                y = ((a + b) / 2 + r * 0.3) / r
                l = max(0.0, 1 - y * y * 0.75)                  # light sits a little above the middle of the tube
                col = mix(mix(c, "#0A0414", 0.55 * (1 - l)), "#FFFFFF", 0.5 * max(0, l - 0.72) / 0.28)
                hw = lambda q: L * e * (1 - 0.13 * (q / r) ** 2) if e == 1.0 else L * e * (1 - 0.35 * (q / r) ** 2)
                q = [(-hw(a), a), (hw(a), a), (hw(b), b), (-hw(b), b)]
                if way:
                    q = [(-y_, x_) for x_, y_ in q]
                q = T([(i * s + x_, j * s + y_) for x_, y_ in q])
                if any(-s < x_ < W + s and -s < y_ < H + s for x_, y_ in q):
                    _put(doc, "Weave", _clip(_polys([q]), page, AND), mix(col, "#0A0414", dk))
        if ribbed:
            for x in (-0.45, 0.0, 0.45):
                w = s * 0.05
                q = [(x * s - w + 0.12 * s * (1 - (y_ / r) ** 2), y_) for y_ in [r * (z / 6 - 1) for z in range(13)]]
                q += [(x_ + 2 * w, y_) for x_, y_ in q[::-1]]
                if way:
                    q = [(-y_, x_) for x_, y_ in q]
                q = T([(i * s + x_, j * s + y_) for x_, y_ in q])
                _put(doc, "Weave", _clip(_polys([q]), page, AND), mix(c, "#0A0414", 0.5))
    for i in range(-R, R + 1):
        for j in range(-R, R + 1):
            x, y = T([(i * s, j * s)])[0]
            if -s * 1.5 < x < W + s * 1.5 and -s * 1.5 < y < H + s * 1.5:
                piece(i, j, (i + j) % 2)
    seal(doc, W, H)
    title = "Woven Basket of Glossy 3D Tubes, Interlaced Over and Under Color Weave, Bold Geometric Abstract Background"
    return doc, _out("woven_tubes", "Woven Tubes", title, ["3D Woven Tube Pattern", "Interlaced Color Weave", "Glossy Basket Weave"],
                     "Rounded tubes passing over and under each other in a tight weave.",
                     ["weave", "woven", "tubes", "basket", "interlaced", "3d", "glossy", "texture", "braid"], cols, deep)


# ---------------------------------------------------------------- arches
WALLS = [("#F2A48E", "#D9714E", ("#2B3A8C", "#8A5FBF", "#F59AA8", "#FFD9A0"), "#FFF1D6"), ("#F6C9B8", "#C65B4B", ("#0E7C86", "#4DB6AC", "#C8E6C9", "#FFF3C4"), "#F7B32B"),
         ("#F5D76E", "#D99A2B", ("#1B4F8F", "#4E8FD0", "#A9D6E5", "#FDF6E3"), "#FF6B4A"), ("#E7DCCB", "#B89B7A", ("#22223B", "#4A4E69", "#C9ADA7", "#F2E9E4"), "#E07A5F"),
         ("#D7486B", "#97234B", ("#1D1A4B", "#6A3BA8", "#F2739C", "#FFC98B"), "#FFE8C2"), ("#7FB7BE", "#3E7C86", ("#F25F5C", "#FF9A76", "#FFD6A5", "#FFF6E0"), "#FFFFFF")]


def arch_arcade(rng, W, H, pal=None):
    wall, shade_c, sky, sun = rng.choice(WALLS)
    doc = Doc(W, H, wall)
    doc.layer("Wall")
    doc.layer("Arches")
    page = _page(W, H)
    rows = rng.choice([1, 2, 2, 3]) if W >= H else rng.choice([2, 3, 4])
    ch = H / rows
    cw = ch * rng.uniform(0.62, 0.8)
    cols_n = max(1, round(W / cw))
    cw = W / cols_n
    d = min(cw, ch) * rng.uniform(0.14, 0.2) * rng.choice((1, -1))
    ramp = _ramp(list(sky), 30)
    pil = 0.68
    inside = mix(shade_c, "#1A0A1E", 0.12)
    kinds = ["sun", "stairs", "ball", "sun", "arch", "plain"]
    last = None

    def arch(cx, base, w, h):
        r = w / 2
        return [(cx - r, base)] + _ell(cx, base - h + r, r, r, math.pi, 2 * math.pi, 40) + [(cx + r, base)]
    for j in range(rows):
        base = ch * (j + 1) - ch * 0.1
        _put(doc, "Wall", _polys([[(0, base), (W, base), (W, base + ch * 0.1), (0, base + ch * 0.1)]]), mix(wall, "#FFFFFF", 0.35))
        _put(doc, "Wall", _polys([[(0, base), (W, base), (W, base + ch * 0.018), (0, base + ch * 0.018)]]), shade_c)
        for i in range(cols_n):
            cx, w, h = cw * (i + 0.5), cw * pil, ch * 0.76
            A = _polys([arch(cx, base, w, h)])
            # a raised surround, its cast shadow, then the hole
            _put(doc, "Wall", _clip(_polys([[(x + abs(d) * 0.35, y + abs(d) * 0.35) if y < base - 1 else (x + abs(d) * 0.35, y) for x, y in arch(cx, base, w * 1.17, h + w * 0.085)]]), page, AND), mix(wall, shade_c, 0.55))
            _put(doc, "Wall", _clip(_polys([arch(cx, base, w * 1.17, h + w * 0.085)]), page, AND), mix(wall, "#FFFFFF", 0.22))
            back = _clip(_polys([[(x + d, y - abs(d) * 0.45) for x, y in arch(cx, base, w, h)]]), A, AND)
            _put(doc, "Arches", A, inside)
            fl = _polys([[(cx - w / 2, base), (cx + w / 2, base), (cx + w / 2 + d, base - abs(d) * 0.45), (cx - w / 2 + d, base - abs(d) * 0.45)]])
            _put(doc, "Arches", _clip(fl, A, AND), mix(wall, "#FFFFFF", 0.1))
            _grad(doc, "Arches", back, (0, base - h), (0, base), ramp)
            k = rng.choice([q for q in kinds if q != last])
            last = k
            bx, by = cx + d, base - abs(d) * 0.45
            if k == "sun":
                q = w * rng.uniform(0.17, 0.26)
                y = by - h * rng.uniform(0.2, 0.62)
                _put(doc, "Arches", _clip(_polys([_ell(bx, y, q, q)]), back, AND), sun)
                for t in range(3):
                    yy = by - h * 0.1 * (2 - t) * 0.6
                    hill = [(bx - w, by + 1)] + [(bx - w + 2 * w * z / 30, yy - h * 0.1 * math.sin(z / 30 * math.pi * 2 + t * 2 + i)) for z in range(31)] + [(bx + w, by + 1)]
                    _put(doc, "Arches", _clip(_polys([hill]), back, AND), mix(sky[0], sky[1], 0.25 * t))
            elif k == "stairs":
                n = 6
                up = rng.choice((1, -1))
                for t in range(n):
                    x0 = cx + up * (-w / 2 + w * t / n) + d * 0.6
                    x1 = cx + up * w * 0.9 + d * 0.6
                    y = by - h * 0.075 * (t + 1)
                    a, b = min(x0, x1), max(x0, x1)
                    _put(doc, "Arches", _clip(_polys([[(a, y), (b, y), (b, by + abs(d) * 0.3), (a, by + abs(d) * 0.3)]]), A, AND), mix(shade_c, wall, 0.12 + 0.14 * t))
                    _put(doc, "Arches", _clip(_polys([[(a, y), (b, y), (b, y + h * 0.012), (a, y + h * 0.012)]]), A, AND), mix(wall, "#FFFFFF", 0.5))
            elif k == "ball":
                q = w * rng.uniform(0.16, 0.24)
                _put(doc, "Arches", _clip(_polys([_ell(cx + d * 0.5 + q * 0.5, by + abs(d) * 0.2, q * 1.3, q * 0.18)]), A, AND), mix(shade_c, "#1A0A1E", 0.3))
                _rod(doc, "Arches", (cx + d * 0.5, by - q + abs(d) * 0.2), (cx + d * 0.5 + 0.1, by - q + abs(d) * 0.2), q, sun if luminance(sun) < 0.75 else sky[2], A, n=12)
            elif k == "arch":                              # a second arch further in
                A2 = _clip(_polys([arch(bx, by, w * 0.55, h * 0.66)]), back, AND)
                _put(doc, "Arches", back, mix(wall, shade_c, 0.35))
                _put(doc, "Arches", A2, inside)
                b2 = _clip(_polys([[(x + d * 0.5, y - abs(d) * 0.2) for x, y in arch(bx, by, w * 0.55, h * 0.66)]]), A2, AND)
                _grad(doc, "Arches", b2, (0, by - h * 0.6), (0, by), ramp)
    seal(doc, W, H)
    title = "Sunlit Arcade of Deep Arches with Sunset Skies, Stairs and Spheres, Surreal Mediterranean Architecture, Minimal Abstract Background"
    return doc, _out("arch_arcade", "Arcade of Arches", title, ["Surreal Arches Architecture", "Sunset Arch Windows", "Minimal Arcade Illustration"],
                     "Rows of deep arches in a warm wall, each opening onto a sky, a stair, a ball or another arch.",
                     ["arches", "architecture", "arcade", "sunset", "mediterranean", "surreal", "stairs", "boho", "minimal"], [wall, shade_c] + list(sky), wall)


# ---------------------------------------------------------------- wells
def deep_wells(rng, W, H, pal=None):
    name = _vivid(rng)
    dark = rng.random() < 0.6
    bg = INK if dark else PAPER
    doc = Doc(W, H, bg)
    doc.layer("Wells")
    m = min(W, H)
    kind = rng.choice(["square", "hexagon", "circle", "triangle", "square"])
    n = rng.choice([4, 5, 6, 7])
    s = m / n
    depth = rng.choice([7, 9, 11])
    vx, vy = W * rng.uniform(0.3, 0.7), H * rng.uniform(0.3, 0.7)
    vx, vy = vx + W * 0.55 * anim.wave(anim.per_loop(8)), vy + H * 0.5 * anim.wave(2 * anim.per_loop(8))         # in a video we look round
    ramp = _ramp([c for c in SPECTRA[name] if 0.01 < luminance(c)], depth + 1)
    if rng.random() < 0.5:
        ramp = ramp[::-1]
    pull = rng.uniform(0.34, 0.5)
    alt = rng.random() < 0.5

    def tile(cx, cy, r, sides, turn, flip):
        shp = _ell(0, 0, r, r, n=44)[:-1] if sides == 0 else [(r * math.cos(turn + 2 * math.pi * k / sides), r * math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides)]
        dx, dy = (vx - cx) / math.hypot(W, H) * 2 * pull * r, (vy - cy) / math.hypot(W, H) * 2 * pull * r
        ring = lambda t: [(cx + x * (1 - t) + dx * t * 1.25, cy + y * (1 - t) + dy * t * 1.25) for x, y in shp]
        cs = ramp[::-1] if flip else ramp
        for z in range(depth):
            t0, t1 = 0.86 * z / depth, 0.86 * (z + 1) / depth
            a, b = ring(t0), ring(t1)
            if sides:                                      # each wall catches the light differently
                for k in range(sides):
                    ang = turn + 2 * math.pi * (k + 0.5) / sides
                    l = math.cos(ang - math.radians(125))
                    c = mix(cs[z], "#FFFFFF" if l > 0 else "#07030F", abs(l) * (0.28 if l > 0 else 0.42))
                    doc.add("Wells", Shape(polygon([a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]]), fill=c))
            else:
                doc.add("Wells", Shape(polygon(a), fill=cs[z]))
        doc.add("Wells", Shape(polygon(ring(0.86)), fill="#07030F" if not flip else mix(cs[-1], "#FFFFFF", 0.2)))
    g = 0.94
    if kind == "square":
        nx, ny = math.ceil(W / s - 0.01), math.ceil(H / s - 0.01)
        for j in range(ny):
            for i in range(nx):
                tile(W / 2 + (i - (nx - 1) / 2) * s, H / 2 + (j - (ny - 1) / 2) * s, s / math.sqrt(2) * g, 4, math.pi / 4, alt and (i + j) % 2 == 1)
    elif kind == "triangle":
        ht = s * math.sqrt(3) / 2 * 1.3
        sd = s * 1.3
        for j in range(-1, int(H / ht) + 2):
            for i in range(-1, int(2 * W / sd) + 3):
                u = (i + j) % 2 == 0
                tile(i * sd / 2, j * ht + ht * (2 / 3 if u else 1 / 3), sd / math.sqrt(3) * g, 3, -math.pi / 2 if u else math.pi / 2, alt and not u)
    else:
        r = s / 2 * 1.08
        dxx, dyy = (r * math.sqrt(3), r * 1.5) if kind == "hexagon" else (r * 1.93, r * 1.67)
        for j in range(-1, int(H / dyy) + 2):
            for i in range(-1, int(W / dxx) + 2):
                tile((i + (0.5 if j % 2 else 0)) * dxx, j * dyy, r * g, 6 if kind == "hexagon" else 0, math.pi / 6, alt and (i + j) % 2 == 1)
    seal(doc, W, H)
    word = {"square": "Squares", "hexagon": "Hexagons", "circle": "Circles", "triangle": "Triangles"}[kind]
    title = f"Deep {word} Sinking Toward a Vanishing Point, 3D Stepped {name.title() + ' ' if name != 'spectrum' else 'Spectrum '}Color Wells, Op Art Geometric Abstract Background"
    return doc, _out("deep_wells", "Deep Wells", title, [f"3D {word} Depth Illusion", "Op Art Color Wells", "Nested Geometric Tunnels"],
                     "A grid of shapes stepping down into depth, all leaning to the same far point.",
                     ["3d", "depth", "nested", "op art", "tunnel", "optical illusion", "grid", "gradient", word.lower()], ramp[::2], bg)


# ---------------------------------------------------------------- striped balls
def striped_spheres(rng, W, H, pal=None):
    dark = rng.random() < 0.5
    base = INK if dark else "#FBFAF6"
    other = "#FBFAF6" if dark else INK
    name = _vivid(rng)
    cols = [c for c in _ramp(SPECTRA[name], 16) if 0.06 < luminance(c) < 0.7] or ["#FF3D6E"]
    look = rng.choice(["color", "color", "mix", "mono"])
    doc = Doc(W, H, base)
    doc.layer("Stripes")
    doc.layer("Balls")
    m = min(W, H)
    page = _page(W, H)
    st = m / rng.choice([26, 34, 42])
    ba = math.radians(rng.choice([0, 90, 45, -45]))
    camo = rng.random() < 0.7                               # the page is striped too, so the balls swell out of it
    if camo:
        _put(doc, "Stripes", _stripes(page, ba, st, 0.5), other if look == "mono" else mix(base, other, 0.9 if look == "mix" else 0.16))
    balls = []
    for _ in range(4000):                                  # big balls first, then smaller ones in the gaps
        k = len(balls)
        r = m * (rng.uniform(0.2, 0.28) if k < 3 else rng.uniform(0.09, 0.15) if k < 10 else rng.uniform(0.03, 0.075))
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if all(math.hypot(x - a, y - b) > (r + q) * 1.03 for a, b, q in balls):
            balls.append((x, y, r))
        if len(balls) > 46:
            break

    def cap(x, y, r, ax, tau, phi):
        """The visible part of the ball above latitude phi; the pole leans tau towards us along direction ax."""
        k = math.sin(phi) / math.cos(tau)
        if k <= -1:
            return _ell(x, y, r, r, n=160)
        q = -math.tan(phi) * math.tan(tau)
        if q >= 1:
            return None
        t0 = math.pi if q <= -1 else math.acos(q)
        lat = [(math.sin(phi) * math.cos(tau) - math.cos(phi) * math.cos(t) * math.sin(tau), math.cos(phi) * math.sin(t)) for t in [t0 - 2 * t0 * z / 110 for z in range(111)]]
        limb = []
        if k < 1:
            th = math.acos(k)
            limb = [(math.cos(a), math.sin(a)) for a in [-th + 2 * th * z / 110 for z in range(111)]]
        c, s = math.cos(ax), math.sin(ax)
        return [(x + r * (a * c - b * s), y + r * (a * s + b * c)) for a, b in limb + lat]
    for i, (x, y, r) in enumerate(balls):
        ax, tau = rng.uniform(0, 2 * math.pi), rng.uniform(0.25, 1.0)
        n = max(5, min(17, int(r / st * 2.6))) | 1
        c = other if look == "mono" else cols[(i * 5) % len(cols)]
        c2 = base if look != "color" else mix(c, "#0A0414", 0.72) if dark else mix(c, "#FFFFFF", 0.82)
        _put(doc, "Balls", _clip(_polys([_ell(x + r * 0.07, y + r * 0.1, r * 1.03, r * 1.03, n=160)]), page, AND), "#000000" if dark else mix(base, INK, 0.75 if camo and look == "mono" else 0.25))
        _put(doc, "Balls", _clip(_polys([_ell(x, y, r, r, n=160)]), page, AND), c)
        run = 0.0 if anim.t() is None else (anim.t() * 2 * anim.per_loop(2.5 + i % 3)) % 2       # the stripes run over the ball
        for z in range(1 if not run else -1, n):
            z_ = z + run
            if z_ <= 0:
                _put(doc, "Balls", _clip(_polys([_ell(x, y, r, r, n=160)]), page, AND), c if z % 2 == 0 else c2)
                continue
            if z_ >= n:
                break
            q = cap(x, y, r, ax, tau, -math.pi / 2 + math.pi * z_ / n)
            if q:
                _put(doc, "Balls", _clip(_polys([q]), page, AND), c if z % 2 == 0 else c2)
    seal(doc, W, H)
    title = f"{'Black and White' if look == 'mono' else 'Colorful'} Striped Spheres {'Rising from a Striped Surface' if camo else 'Floating in Space'}, 3D Op Art Optical Illusion, Geometric Abstract Background"
    return doc, _out("striped_spheres", "Striped Spheres", title, ["Op Art Striped Balls", "3D Striped Sphere Illusion", "Optical Spheres Pattern"],
                     "Balls of every size wrapped in curved stripes, each turned its own way.",
                     ["spheres", "balls", "stripes", "op art", "optical illusion", "3d", "circles", "bold", "pop art"], cols[::4], base)


STYLES = {"glossy_forms": "Glossy 3D rings, rods and balls", "impossible_beams": "Impossible triangles", "stair_field": "Isometric field of steps",
          "vortex_checks": "Checkered vortex", "woven_tubes": "Woven 3D tubes", "arch_arcade": "Arcade of arches (sunset architecture)",
          "deep_wells": "Deep colour wells", "striped_spheres": "Striped op art spheres"}
GENERATORS = {k: globals()[k] for k in STYLES}
