"""Prisms, cuts and words (own designs):
  op_cuts       - black and cream op art, cut out and laid on a plain ground
  wave_tiles    - curved tiles in waves, each with a gradient of its own
  prism_burst   - kaleidoscope flowers and suns whose edges break into colours
  prism_tiles   - patterns whose edges break into colours
  ring_cone     - rings that run away into the dark
  word_wall     - rows of one word, stretched and squeezed
  letter_blocks - letters as blocks, every side another colour"""
import math

import pyclipper as pc

from . import wordbank as _wb
from . import anim, params
from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _out, _put
from .geoart5 import _letter, _off
from .geoart67 import LOOPS, _band, _loop, _mixed, _turn
from .overprint import SC, _clip, _polys, _union

TAU = math.tau


def _page(W, H):
    return _polys([[(0, 0), (W, 0), (W, H), (0, H)]])


def _paper(rng, colors, dark):
    """A ground from the user's choice of background, else one of ours."""
    want = params.get().background
    return "#FFFFFF" if want == "white" else rng.choice(dark) if want == "dark" else "#F6EDE0" if want == "light" else rng.choice(colors)


# ---------------------------------------------------------------- op art, cut out
CUTS = {"wells": "Square Wells", "disc": "Twisted Disc", "warp": "Bent Checkerboard", "folds": "Folded Stripes", "rings": "Leaning Circles"}


def op_cuts(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    kind = ch(["wells", "disc", "disc", "warp", "warp", "folds", "rings"])
    bg = _paper(rng, ["#FF2A14", "#FF2A14", "#1F3BFF", "#FFC21A", "#0FA968", "#FF7AC0"], ["#14100E"])
    ink, pap = "#100C0C", "#FBEFD2"
    if bg == "#14100E":
        ink = "#D8200E"
    if bg == "#F6EDE0":
        pap = "#FFFFFF"
    doc = Doc(W, H, bg)
    doc.layer("Cut")
    t = _turn(7)
    page = _page(W, H)
    pw, ph = (W * 0.86, H * 0.84) if kind not in ("disc",) else (m * 0.88, m * 0.88)
    x0, y0 = (W - pw) / 2, (H - ph) / 2
    black, form = [], []
    if kind in ("wells", "rings"):
        s = ch([1, 2, 2, 3]) if kind == "wells" else ch([2, 3])
        nx, ny = max(1, round(s * max(1, A))), max(1, round(s * max(1, 1 / A)))
        cw, chh = pw / nx, ph / ny
        n = ch([9, 11, 13]) if s < 3 else 7
        k = 4 if kind == "wells" else 64
        form.append([(x0, y0), (x0 + pw, y0), (x0 + pw, y0 + ph), (x0, y0 + ph)])
        flip, lean = rng.random() < 0.5, (ch([0.25, 0.125, 0.5, 0.0]), ch([0.25, 0.125, 0.5]), ch([0, 1]), v(0, TAU))
        for j in range(ny):
            for i in range(nx):
                cx, cy = x0 + cw * (i + 0.5), y0 + chh * (j + 0.5)
                # the bottom of each well leans; all of them lean round together
                b = TAU * (t + (i * lean[0] + j * lean[1])) + (math.pi * ((i + j) % 2) * lean[2]) + lean[3]
                lx, ly = math.cos(b) * cw * 0.20, math.sin(b) * chh * 0.20
                f0 = _turn(3) % 1.0
                R = []
                for q in range(2 * n + 2):
                    f = (q - 2 + 2 * f0 * 1.0 + (1 if flip and (i + j) % 2 else 0)) / (2 * n)
                    f = min(1.0, max(0.0, f))
                    z = (1 - f) ** 1.12
                    ox, oy = lx * (1 - z), ly * (1 - z)
                    if k == 4:
                        R.append([(cx + ox + sx * cw / 2 * z, cy + oy + sy * chh / 2 * z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                    else:
                        R.append([(cx + ox + cw * 0.5 * z * math.cos(TAU * e / k), cy + oy + chh * 0.5 * z * math.sin(TAU * e / k)) for e in range(k)])
                for q in range(0, 2 * n + 1, 2):
                    if abs(R[q][0][0] - R[q + 1][0][0]) > 1e-6:
                        a, b = _polys([R[q]]), [z for z in _polys([R[q + 1]]) if abs(pc.Area(z)) > SC * SC]
                        black += _clip(a, b, pc.CT_DIFFERENCE) if b else a
    else:
        if kind == "disc":
            rn, sn = ch([12, 16, 20]), ch([36, 48, 60])
            tw, hole = v(0.5, 1.1) * ch([-1, 1]), 0.05
            nd = max(1, round(max(A, 1 / A) * ch([1, 1, 2]) * 0.8))
            R = min(m * 0.44, max(W, H) * 0.44 / nd)
            mid = [(W / 2 + (q - (nd - 1) / 2) * (W / nd if A > 1 else 0), H / 2 + (q - (nd - 1) / 2) * (0 if A > 1 else H / nd)) for q in range(nd)]

            def at(u, w):
                r = hole + (1 - hole) * u ** 0.85
                a = TAU * w + tw * math.sin(math.pi * r * 2 + TAU * t) * (0.4 + r) + TAU * _turn(20) * 2 / sn * 6
                return R * r * math.cos(a), R * r * math.sin(a)
            nu, nv, du, dv = rn, sn, 4, 3
            form += [[(a + R * math.cos(TAU * e / 160), b + R * math.sin(TAU * e / 160)) for e in range(160)] for a, b in mid]
        elif kind == "warp":
            nu, nv, du, dv = ch([18, 22, 26]), 0, 4, 4
            nu = round(nu * max(1, A))
            nv = max(8, round(nu * ph / pw * v(0.7, 1.4)))
            a, b, c = v(0.10, 0.15), v(0.05, 0.10), ch([1, 2])

            def at(u, w):
                s, q = u - 0.5, w - 0.5
                s2 = s + a * math.sin(TAU * s) * math.cos(TAU * (q * 0.5 * c + t)) * 0.95
                q2 = q + b * math.sin(TAU * q) * math.sin(TAU * (s * c + t))
                return x0 + pw * (s2 + 0.5), y0 + ph * (q2 + 0.5)
        else:
            nu, nv, du, dv = ch([6, 7, 9]), ch([18, 24, 30]), 1, 1
            nu = max(3, round(nu * (max(1, A) if A > 1 else 0.8)))
            wob = [v(0, 1) for _ in range(nu + 1)]
            C = [(i + (0.30 * math.sin(TAU * (t + wob[i])) if 0 < i < nu else 0)) / nu for i in range(nu + 1)]
            amp = v(1.6, 3.4)

            def at(u, w):
                i = int(round(u * nu))
                return x0 + pw * C[i], y0 + ph * (w + (amp if i % 2 else -amp) / nv * 0.5 + 2 * (_turn(4) % 1.0) / nv)
        for i in range(nu):
            for j in range(-6 if kind == "folds" else 0, nv + (6 if kind == "folds" else 0)):
                if ((j if kind == "folds" else i + j)) % 2:
                    continue
                u0, u1, w0, w1 = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv
                P = [at(u0 + (u1 - u0) * e / du, w0) for e in range(du)] + [at(u1, w0 + (w1 - w0) * e / dv) for e in range(dv)] + [at(u1 + (u0 - u1) * e / du, w1) for e in range(du)] + [at(u0, w1 + (w0 - w1) * e / dv) for e in range(dv)]
                black += _polys([P] if kind != "disc" else [[(a + (x if q % 2 == 0 else -x), b + y) for x, y in P] for q, (a, b) in enumerate(mid)])
        if not form:
            form.append([(x0, y0), (x0 + pw, y0), (x0 + pw, y0 + ph), (x0, y0 + ph)])
            if kind == "folds":                                               # the upper and lower edge fold with the stripes
                form = [[(x0 + pw * C[i], y0 + ph * ((amp if i % 2 else -amp) / nv * 0.5 + 0.03)) for i in range(nu + 1)] + [(x0 + pw * C[i], y0 + ph * (0.97 + (amp if i % 2 else -amp) / nv * 0.5)) for i in range(nu, -1, -1)]]
    F = _clip(_polys(form), page, AND)
    _put(doc, "Cut", F, pap)
    _put(doc, "Cut", _clip(black if kind != "folds" else _union(black), F, AND), ink)
    title = f"Op Art {CUTS[kind]}, Black And Cream Optical Illusion Cut Out On A Bold Color Background, Hypnotic Geometric Stripes, Modernist Poster"
    inf = _out("op_cuts", f"Op Art {CUTS[kind]}", title, [f"Op Art {CUTS[kind]}", "Black And Cream Illusion", "Hypnotic Geometric Poster"], "Black and cream op art, cut out and laid on a plain ground.",
               ["op art", "optical illusion", "black and white", "stripes", "checkerboard", "hypnotic", "geometric", "modernist", "poster", "sixties", "retro", "pattern", "abstract", "kinetic", "bold"], [bg, ink, pap], bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- tiles in waves
def wave_tiles(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    nm, C = ch(LOOPS)
    dark = mix(min(C, key=luminance), "#000000", 0.6)
    doc = Doc(W, H, dark)
    doc.layer("Tiles")
    lng, wide = m / ch([4.0, 5.0, 6.0]), m / ch([7.0, 8.5, 10.0])
    an, amp, lam = ch([0, 0, math.pi / 4, -math.pi / 4, math.pi / 2]), v(0.07, 0.14) * m, m * v(0.7, 1.1)
    t, run = _turn(8), _turn(10)
    D = math.hypot(W, H) / 2 + amp + lng
    ca, sa = math.cos(an), math.sin(an)
    bend = ch([0.0, 0.5, 1.0])
    fa, fb, p1, span = v(0.4, 0.9), v(0.3, 0.8), v(0, TAU), v(0.45, 0.8)
    seam = ch([0.0, 0.5, 0.5, "steps"])

    def at(u, w):
        y = w + amp * math.sin(TAU * u / lam + bend * w / m * 3 + TAU * t)
        return W / 2 + u * ca - y * sa, H / 2 + u * sa + y * ca
    nj, ni = math.ceil(D / wide) + 1, math.ceil(D / lng) + 2
    S = 28
    for j in range(-nj, nj + 1):
        for i in range(-ni, ni + 1):
            u0 = (i + (j * 0.23 if seam == "steps" else seam * (j % 2))) % (2 * ni + 1) - ni
            u0 *= lng
            w0 = j * wide
            cx, cy = at(u0 + lng / 2, w0 + wide / 2)
            if not (-lng < cx < W + lng and -lng < cy < H + lng):
                continue
            f = span * (0.5 * math.sin(cx / m * 2.6 * fa + p1 + TAU * run) + 0.5 * math.cos(cy / m * 3.0 * fb - p1 + TAU * run)) + 0.35 * cy / m * span
            c0, c1 = _loop(C, f), _loop(C, f + 0.16)
            for k in range(S):
                g = (k + 0.5) / S
                c = mix(c0, c1, g)
                c = mix(c, dark, 0.80 * (1 - g) ** 2.6)                       # it comes out from under the tile before
                c = mix(c, "#FFFFFF", 0.30 * max(0.0, g - 0.6) / 0.4)
                a, b = u0 + lng * k / S, u0 + lng * (k + 1) / S
                doc.add("Tiles", Shape(polygon([at(a, w0), at((a + b) / 2, w0), at(b, w0), at(b, w0 + wide * 0.5), at(b, w0 + wide), at((a + b) / 2, w0 + wide), at(a, w0 + wide), at(a, w0 + wide * 0.5)]), fill=c, stroke=c, width=m * 0.0009, join="round"))
    title = f"Wavy Woven Tiles In {nm} Gradient Colors, Overlapping Curved Bricks, Modern Abstract 3D Background, Flowing Geometric Texture"
    inf = _out("wave_tiles", f"Wavy Gradient Tiles {nm}", title, ["Wavy Gradient Tiles", "Flowing Color Bricks", "Woven Gradient Waves"], "Curved tiles in waves, each coming out from under the one before.",
               ["tiles", "waves", "gradient", "woven", "bricks", "3d", "flow", "geometric", "abstract", "modern", "colorful", "texture", "background", "mosaic", nm.lower()], C[:3], dark)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- edges that break into colours
LIGHTS = [["#FF1E1E", "#1EFF3C", "#2A3CFF"], ["#FF1E1E", "#1EFF3C", "#2A3CFF"], ["#FF4A1E", "#1EC8B4", "#3C3CFF"], ["#FF2A5A", "#3CE05A", "#4A64FF"], ["#F0501E", "#0FAFA0", "#FFF0B4"]]
INKS3 = ["#00AEEF", "#EC008C", "#FFE600"]
BURSTS = {"flower": "Petal Kaleidoscope", "star": "Star Mandala", "sun": "Ray Sun", "wings": "Butterfly Fan", "blocks": "Block Rings", "swirl": "Pinwheel"}


def _petal(a, r0, r1, w, n=18, sharp=0.75):
    """A petal along the angle a, from r0 to r1, w its half breadth."""
    L, R = [], []
    ca, sa = math.cos(a), math.sin(a)
    for i in range(n + 1):
        t = i / n
        r, b = r0 + (r1 - r0) * t, w * math.sin(math.pi * t ** 0.8) ** sharp
        L.append((r * ca - b * sa, r * sa + b * ca))
        R.append((r * ca + b * sa, r * sa - b * ca))
    return L + R[-2:0:-1]


def _burst(kind, S, t, R):
    """Rings of polygons round (0, 0); where an odd number of them lie, there is light."""
    out, n = [], S["n"]
    spin = TAU * t * 2 / n
    if kind == "flower":
        for q, (rr, off, dr) in enumerate(((1.0, 0, 1), (0.80, 0.5, -1), (0.52, 0, 1))[:S["layers"]]):
            for i in range(n):
                a = TAU * (i + off) / n + spin * dr
                w = math.tan(math.pi / n) * R * rr * S["fat"]
                g = [r for e, s in ((1.0, 0.0), (0.80, 0.17), (0.56, 0.32), (0.28, 0.46)) for r in [_petal(a, R * rr * (0.10 + s * 0.55), R * rr * (0.10 + 0.90 * (0.36 + 0.64 * e)), w * e)]]
                out.append(g)
    elif kind == "star":
        L = []
        for q in range(S["layers"] * 3 + 2):
            f = 1 - q / (S["layers"] * 3 + 2)
            dent = S["dent"] * (0.7 + 0.5 * math.sin(q * 1.1 + S["p"] + TAU * t))
            L.append([(R * f * (1 - dent * (0.5 - 0.5 * math.cos(n * a * 1.0)) ** S["pow"]) * math.cos(a + spin * 0.5 + (math.pi / n if q % 4 > 1 else 0)), R * f * (1 - dent * (0.5 - 0.5 * math.cos(n * a)) ** S["pow"]) * math.sin(a + spin * 0.5 + (math.pi / n if q % 4 > 1 else 0))) for a in (TAU * i / 240 for i in range(240))])
        out.append(L)
    elif kind == "sun":
        N = n * 4
        c = 0.46 + 0.03 * math.sin(TAU * t)
        for i in range(N):
            a, h = TAU * i / N + spin * 0.5, math.pi / N * 0.55
            r1 = R * (1.0 if i % 2 else 0.86) if S["layers"] > 2 or S["small"] else R * 2.2
            out.append([[(R * (c + 0.05) * math.cos(a), R * (c + 0.05) * math.sin(a)), (r1 * math.cos(a - h), r1 * math.sin(a - h)), (r1 * math.cos(a + h), r1 * math.sin(a + h))]])
        out.append([[(R * c * f * math.cos(TAU * i / 120), R * c * f * math.sin(TAU * i / 120)) for i in range(120)] for f in (1.0, 0.56, 0.42, 0.16)])
    elif kind == "wings":
        k = S["k"]
        for q in range(9):
            f, e = 1 - q * 0.105, 0.50 + 0.05 * q + 0.14 * math.sin(TAU * t)
            g = lambda a: R * f * (0.035 + 0.965 * abs(math.cos(k * a)) ** e)
            out.append([[(g(a) * math.cos(a), g(a) * math.sin(a)) for a in (TAU * i / 360 for i in range(360))]])
        out = [[r for g in out for r in g]]
    elif kind == "blocks":
        for q in range(8):
            r0, r1 = R * (0.12 + 0.112 * q), R * (0.12 + 0.112 * q + 0.076)
            N = n * (1 if q < 3 else 2 if q < 6 else 2)
            for i in range(N):
                a, h = TAU * (i + 0.5 * (q % 2)) / N + spin * (1 if q % 2 else -1) * (n * 2 / N) * 0.5, math.pi / N * (0.62 + 0.18 * math.sin(q + TAU * t))
                E = [a - h + 2 * h * e / 6 for e in range(7)]
                out.append([[(r0 * math.cos(e), r0 * math.sin(e)) for e in E] + [(r1 * math.cos(e), r1 * math.sin(e)) for e in reversed(E)]])
    else:
        n = max(6, n - n % 2)
        for i in range(n):
            tw = S["tw"] * (1 + 0.25 * math.sin(TAU * t))
            E = [e / 26 for e in range(27)]
            f = lambda e, o: (R * (0.06 + 0.94 * e) * math.cos(TAU * (i + o) / n + tw * e + spin), R * (0.06 + 0.94 * e) * math.sin(TAU * (i + o) / n + tw * e + spin))
            out.append([[f(e, 0.0) for e in E] + [f(1.0, 0.5 * z / 5) for z in range(1, 5)] + [f(e, 0.5) for e in reversed(E)]])
            out.append([[f(e, 0.12) for e in E[7:22]] + [f(e, 0.36) for e in reversed(E[7:22])]])
    return out


def _odd(groups):
    """Where an odd number of the shapes lie, as clipper polygons."""
    c = pc.Pyclipper()
    c.AddPaths([[(int(x * SC), int(y * SC)) for x, y in r] for g in groups for r in g], pc.PT_SUBJECT, True)
    return c.Execute(pc.CT_UNION, pc.PFT_EVENODD, pc.PFT_EVENODD)


def _clean(P):
    """The same areas with sound outlines (rounding can make an edge cross itself)."""
    c = pc.Pyclipper()
    c.StrictlySimple = True
    c.AddPaths(P, pc.PT_SUBJECT, True)
    return c.Execute(pc.CT_UNION, pc.PFT_EVENODD, pc.PFT_EVENODD)


def _three(rng):
    """Ground, three lights or inks, how they mix."""
    want = params.get().background
    if want in ("white", "light") or (want == "palette" and rng.random() < 0.18):
        return ("#FFFFFF" if want == "white" else "#F6F1E6"), INKS3, "multiply"
    return rng.choice(["#000000", "#0B0B10", "#120608"]), rng.choice(LIGHTS), "screen"


def prism_burst(rng, W, H, pal=None, three=None):
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    bg, inks, mode = _three(rng) if three is None else three
    kinds = list(BURSTS)
    rng.shuffle(kinds)
    kind = kinds[0]
    lay = ch(["one", "one", "full", "set"])
    if lay == "one":
        spots = [(W / 2, H / 2, m * 0.465)]
    elif lay == "full":
        spots = [(W / 2, H / 2, math.hypot(W, H) * (0.52 if kind != "star" else 0.60))]
    else:
        nx, ny = max(2, round(2 * max(1, A))), max(2, round(2 * max(1, 1 / A)))
        z = min(W / nx, H / ny)
        spots = [(W / 2 + (i - (nx - 1) / 2) * z, H / 2 + (j - (ny - 1) / 2) * z, z * 0.44) for j in range(ny) for i in range(nx)]
    fringe, t = v(0.045, 0.085), _turn(15)
    breath = 1 + 0.45 * math.sin(TAU * _turn(6)) * (0 if anim.t() is None else 1)
    plates = [[], [], []]
    twist = ch([0.0, 0.0, 0.03])
    for q, (x, y, R) in enumerate(spots):
        S = {"small": lay == "set", "n": ch([6, 8, 8, 10, 12]), "layers": ch([2, 3, 3]), "fat": v(0.62, 0.95), "dent": v(0.22, 0.5), "p": v(0, TAU), "pow": ch([0.7, 1.0, 2.0]), "k": ch([1, 2, 2, 3]), "tw": v(0.9, 2.2) * ch([-1, 1])}
        S["n"] = 8 if S["n"] == 6 and kinds[q % len(kinds)] == "star" else S["n"]
        P = _odd(_burst(kinds[q % len(kinds)], S, t, R))
        for k in range(3):
            g = 1 - fringe * breath * (2 - k if mode == "screen" else k)
            ca, sa = math.cos(twist * (k - 1)) * g, math.sin(twist * (k - 1)) * g
            plates[k] += [[(int(x * SC + a * ca - b * sa), int(y * SC + a * sa + b * ca)) for a, b in r] for r in P]
    page = _page(W, H)
    doc = Doc(W, H, bg)
    _mixed(doc, W, H, [_clip(_clean(p), page, AND) for p in plates], inks, bg, mode)
    nm = BURSTS[kind] if lay != "set" else "Kaleidoscope Shapes Set"
    title = f"{nm} With Prism Color Edges, Chromatic Light Split, Symmetrical Retro Futuristic Geometric Burst, Red Yellow Cyan Blue Fringe"
    inf = _out("prism_burst", f"Prism {nm}", title, [f"Prism {nm}", "Chromatic Mandala Burst", "Rainbow Edge Symmetry"], "A turning kaleidoscope figure whose edges break into colours, as through a prism.",
               ["kaleidoscope", "prism", "chromatic aberration", "mandala", "burst", "symmetry", "geometric", "retro", "futuristic", "rgb", "flower", "star", "abstract", "psychedelic", "light"], inks, bg)
    inf["own_page"] = True
    return doc, inf


TILES = {"ogee": "Ogee Lattice", "diamond": "Diamond Frames", "blobs": "Soft Squares", "glass": "Hourglass Columns", "scale": "Fish Scales", "petals": "Four Petal Flowers", "hex": "Hexagon Cells"}


def prism_tiles(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    bg, inks, mode = _three(rng)
    inks = LIGHTS[0] if inks == LIGHTS[-1] else inks                           # (cream light drowns a full page)
    kind = ch(list(TILES))
    d = m / ch([4, 5, 6, 7])
    dx, dy, brick = {"ogee": (1, 1, 1), "diamond": (1, 1, 0), "blobs": (1, 1, 1), "glass": (1, 1, 0), "scale": (1, 0.5, 1), "petals": (1, 1, 0), "hex": (1, 0.75 * 1.1547, 1)}[kind]
    if kind == "ogee":
        d *= 1.4
        dy = 0.62
    dx, dy = d * dx, d * dy
    slip, an = d * v(0.10, 0.17), ch([math.pi / 2, math.pi / 2, math.pi / 4, 0])
    if mode == "multiply":
        slip *= 0.8
    t, p1, lx, ly = _turn(6), v(0, 1), ch([0, 1, 1]), ch([1, 1, 2])
    nx, ny = math.ceil(W / dx / 2) + 2, math.ceil(H / dy / 2) + 2
    G = []
    deep = v(0.35, 0.6)
    for j in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            x, y = W / 2 + (i + (0.5 if brick and j % 2 else 0)) * dx, H / 2 + j * dy
            s = 0.5 + 0.5 * math.sin(TAU * (x / W * lx * 0.8 + y / H * ly * 0.6 - t + p1))   # a wave of small and large
            z = 1 - deep * s
            R = []
            if kind == "ogee":
                f = lambda k, g: [(x + g * d * 0.5 * k * math.copysign((0.5 + 0.5 * math.cos(math.pi * e)), 1), y + dy * e * k) for e in (b / 14 - 1 for b in range(29))]
                for k in (1.0 * (0.72 + 0.24 * z), 0.62 * z, 0.26 * z):
                    R.append(f(k, 1) + f(k, -1)[-2:0:-1])
            elif kind == "diamond":
                for k in (0.96, 0.96 - 0.42 * z, 0.40 * z, 0.16 * z):
                    R.append([(x + d * 0.5 * k, y), (x, y + d * 0.5 * k), (x - d * 0.5 * k, y), (x, y - d * 0.5 * k)])
            elif kind in ("blobs", "petals"):
                for k in ((0.92 * z + 0.02, 0.44 * z * s + 0.04) if kind == "blobs" else (0.98 * (0.6 + 0.4 * z), 0.60 * z, 0.24 * z)):
                    if kind == "blobs":
                        e = 2 + 3 * (1 - s)
                        R.append([(x + d * 0.5 * k * math.copysign(abs(math.cos(a)) ** (2 / e), math.cos(a)), y + d * 0.5 * k * math.copysign(abs(math.sin(a)) ** (2 / e), math.sin(a))) for a in (TAU * b / 40 for b in range(40))])
                    else:
                        R.append([(x + d * 0.5 * k * (0.26 + 0.74 * abs(math.cos(2 * a)) ** 0.55) * math.cos(a), y + d * 0.5 * k * (0.26 + 0.74 * abs(math.cos(2 * a)) ** 0.55) * math.sin(a)) for a in (TAU * b / 72 for b in range(72))])
            elif kind == "glass":
                f = lambda g, k: [(x + g * d * k * (0.10 + 0.36 * z * abs(math.cos(math.pi * e)) ** 0.9), y + d * e * 1.0) for e in (b / 24 - 0.5 for b in range(25))]
                R.append(f(1, 1.0) + f(-1, 1.0)[::-1])
                R.append([(x + d * 0.17 * z * math.cos(a), y + d * 0.5 + d * 0.17 * z * math.sin(a)) for a in (TAU * b / 40 for b in range(40))])
            elif kind == "scale":
                for k in (0.98, 0.98 - 0.30 * z, 0.52 * z, 0.24 * z):
                    R.append([(x + d * 0.5 * k * math.cos(a), y + d * 0.25 + d * 0.5 * k * math.sin(a)) for a in (math.pi + math.pi * b / 30 for b in range(31))])
            else:
                for k in (0.97, 0.97 - 0.36 * z, 0.42 * z):
                    R.append([(x + d * 0.5774 * k * math.sin(TAU * b / 6), y + d * 0.5774 * k * math.cos(TAU * b / 6)) for b in range(6)])
            G.append(R)
    P = _odd(G)
    page = _page(W, H)
    plates = []
    for k in range(3):
        ox, oy = int(slip * (k - 1) * math.cos(an) * SC), int(slip * (k - 1) * math.sin(an) * SC)
        plates.append(_clip([[(a + ox, b + oy) for a, b in r] for r in P], page, AND))
    doc = Doc(W, H, bg)
    _mixed(doc, W, H, plates, inks, bg, mode)
    nm = TILES[kind]
    title = f"{nm} Pattern With Prism Color Edges, Chromatic Aberration Geometric Background, Retro Futuristic Red Yellow Cyan Blue, Wave Of Changing Shapes"
    inf = _out("prism_tiles", f"Prism Pattern {nm}", title, [f"Prism {nm} Pattern", "Chromatic Geometric Pattern", "Rainbow Edge Lattice"], "A lattice of shapes that grow and shrink in a wave, their edges broken into colours.",
               ["pattern", "prism", "chromatic aberration", "geometric", "retro", "futuristic", "rgb", "lattice", "tiles", "rainbow", "op art", "background", "abstract", "colorful", nm.lower()], inks, bg)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- rings into the dark
CONES = [("Orange", "#FF9A12", "#5A2408", "#140602"), ("Red", "#FF1E1E", "#4A0408", "#120103"), ("Blue", "#2A3CFF", "#0A0F5A", "#020314"), ("Pink", "#FF5FB4", "#5A0F4A", "#160412"), ("Green", "#2CE07A", "#06402A", "#02120C"), ("Cream", "#FFF0D2", "#3A2A24", "#0C0807"), ("Cyan", "#28D8F0", "#063A5A", "#020E18")]


def ring_cone(rng, W, H, pal=None, hues=None):
    ch, v = rng.choice, rng.uniform
    m, D = min(W, H), math.hypot(W, H)
    nm, hot, low, black = ch(hues or CONES)
    how = ch(["bands", "bands", "blocks", "blocks", "fade", "fade", "split"])
    if how == "fade":
        C = ch(LOOPS)
        nm, black = C[0], mix(min(C[1], key=luminance), "#000000", 0.75)
        C = C[1]
    if how == "split":
        black, nm = "#000000", "RGB"
    doc = Doc(W, H, black)
    doc.layer("Rings")
    n = ch([22, 28, 34])
    a = _turn(1.9) % 1.0                                                      # a ring goes one place further
    b0, curl, side = v(0, TAU) + 0.35 * math.sin(TAU * _turn(9)), v(0.8, 3.2) * ch([-1, 1]), v(0.30, 0.46)
    big = D * 0.98
    sq = v(0.72, 1.0)                                                         # seen a little from the side
    tilt = v(0, math.pi)
    ct, st = math.cos(tilt), math.sin(tilt)

    def ring(f):
        r = big * (1 - f) ** 1.7 + m * 0.012
        off = (big - r) * side * 0.62
        b = b0 + curl * f
        return W / 2 + off * math.cos(b), H / 2 + off * math.sin(b), r

    def oval(x, y, r, N=96, a0=0.0, a1=TAU):
        E = [a0 + (a1 - a0) * e / N for e in range(N + (0 if a1 - a0 >= TAU else 1))]
        return [(x + (r * math.cos(e) * ct - r * sq * math.sin(e) * st), y + (r * math.cos(e) * st + r * sq * math.sin(e) * ct)) for e in E]
    page = _page(W, H)
    if how == "split":
        plates = [[], [], []]
        for k in range(3):
            for i in range(n):
                f = (i + a) / n
                if f > 0.88:                                                  # far away it is dark
                    continue
                x, y, r = ring(min(1.0, f + 0.012 * (k - 1) * (1 - f)))
                plates[k] += _band(oval(x, y, r), max(m * 0.0022, m * 0.030 * (1 - f) ** 1.1 * min(1.0, f * n, max(0.02, (0.88 - f) * 9))), True)
        _mixed(doc, W, H, [_clip(_union(p), page, AND) for p in plates], ["#FF1E1E", "#1EFF3C", "#2A3CFF"], black, "screen")
    else:
        hue = _turn(8)
        for i in range(-1, n):
            f = max(0.0, (i + a) / n)
            g = min(1.0, max(0.0, (i + 0.55 + a) / n))
            dim = min(1.0, max(0.0, (f - 0.35) / 0.60)) ** 1.3                # far away it is dark
            x, y, r = ring(f)
            x2, y2, r2 = ring(g)
            if how == "bands":
                lit, off = mix(hot, black, dim * 0.92), mix(low, black, 0.25 + dim * 0.75)
                _put(doc, "Rings", _clip(_polys([oval(x, y, r)]), page, AND), lit)
                _put(doc, "Rings", _clip(_polys([oval(x2, y2, r2)]), page, AND), off)
            elif how == "fade":                                               # each step shades off into the next
                h = max(0.0, (i + 1 + a) / n)
                for e in range(22):
                    q = f + (min(1.0, h) - f) * e / 22
                    c = mix(_loop(C, f * 1.4 + 0.10 - hue), _loop(C, f * 1.4 + 0.35 - hue), e / 21)
                    c = mix(mix(c, black, 0.72 * (e / 21) ** 1.4), black, dim * 0.95)
                    P = _clip(_polys([oval(*ring(q))]), page, AND)
                    _put(doc, "Rings", P, c)
            else:
                N, h = 40, 0.60
                tw = curl * 0.5 * f + TAU / N * (_turn(3))
                P = []
                for e in range(N):
                    p, q = TAU * e / N + tw, TAU * (e + h) / N + tw
                    P.append(oval(x, y, r, 4, p, q) + oval(x2, y2, r2, 4, p + curl * 0.25 / n, q + curl * 0.25 / n)[::-1])
                _put(doc, "Rings", _clip(_union(_polys([oval(x, y, r)])), page, AND), black)
                _put(doc, "Rings", _clip(_polys(P), page, AND), mix(hot, black, dim * 0.92))
    say = {"bands": "Hypnotic Ring Cone", "blocks": "Vortex Of Blocks", "fade": "Glowing Gradient Vortex", "split": "Split Light Horn"}[how]
    title = f"{say} In {nm}, Rings Winding Away Into The Dark, Optical Illusion Tunnel, Hypnotic Abstract Background, Bold Retro Poster Art"
    inf = _out("ring_cone", f"{say} {nm}", title, [f"{say} {nm}", "Hypnotic Ring Vortex", "Endless Ring Spiral"], "Rings that wind away into the dark, one behind another.",
               ["rings", "vortex", "cone", "tunnel", "hypnotic", "optical illusion", "spiral", "op art", "circles", "abstract", "retro", "poster", "depth", "kinetic", str(nm).lower()], [hot, low, black] if how != "fade" else C[:3], black)
    inf["own_page"] = True
    return doc, inf


# ---------------------------------------------------------------- words
POP = ["#FF5FC0", "#2FC4FF", "#FFD62E", "#10C46A", "#FF3A1E", "#7A1FFF", "#F6EDE0"]
SAY = ["HELLO", "WEEKEND", "EXPLORE", "PLAY", "DREAM", "GOOD MOOD", "SUNSHINE", "KEEP GOING", "LOUD", "DANCE", "OK COOL", "NEW DAY", "WANDER", "REPEAT", "FRIDAY", "SLOW DOWN", "MAKE ART", "SO FRESH", "BE BOLD", "WOW"]
SAY = _wb.plus(SAY, _wb.HAPPY, _wb.SHORT, _wb.EDGY, _wb.fit(_wb.MOVE, 14))


def _word(rng):
    return "".join(q for q in params.typed() if q.isalnum() or q in "!?& ")[:24].strip() or rng.choice(SAY)


def _far(a, b):
    return sum(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5))


def word_wall(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    word = _word(rng)
    how = ch(["rows", "rows", "slant", "cells"])
    if how == "cells" and min(map(len, word.split())) < 3:                    # one or two letters across the whole page cannot be read
        how = "rows"
    bg = _paper(rng, ["#0A0A0C", "#0A0A0C", "#FF3A1E", "#F6EDE0", "#10C46A", "#5A1FE0"], ["#0A0A0C", "#1A0A2E"])
    cols = [c for c in POP + ["#0A0A0C"] if _far(c, bg) > 230 and (c != "#0A0A0C" or luminance(bg) > 0.3)]
    rng.shuffle(cols)
    key = ch(["bebas", "montserrat_bold", "fredoka", "montserrat_bold"])
    doc = Doc(W, H, bg)
    doc.layer("Words")
    page = _page(W, H)
    if how == "cells":                                                        # each letter fills a field, letter and ground in two strong colours
        rows = word.split() * (2 if len(word.split()) == 1 and len(word) < 9 else 1)
        if A < 0.8 and len(rows) < 3:
            rows = rows * 2
        t = _turn(6)
        hs = [1 + 0.34 * math.sin(TAU * (t + j / len(rows))) for j in range(len(rows))]
        y, last = 0.0, []
        big = [c for c in POP if c != "#F6EDE0"]
        for j, wd in enumerate(rows):
            h = H * hs[j] / sum(hs)
            ws = [(0.55 if q == "I" else 1.0) * (1 + 0.36 * math.sin(TAU * (t + k / len(wd) + j * 0.3))) for k, q in enumerate(wd)]
            x, now = 0.0, []
            for k, q in enumerate(wd):
                w = W * ws[k] / sum(ws)
                near = ([now[-1][0]] if now else []) + [c for c, a, b in last if a < (k + 1) / len(wd) and b > k / len(wd)]
                g = ch([c for c in big if c not in near] or big)
                f = ch([c for c in big + ["#0A0A0C", "#F6EDE0"] if _far(c, g) > 260] or ["#0A0A0C"])
                now.append((g, k / len(wd), (k + 1) / len(wd)))
                _put(doc, "Words", _clip(_polys([[(x - 1, y - 1), (x + w + 1, y - 1), (x + w + 1, y + h + 1), (x - 1, y + h + 1)]]), page, AND), g)
                P, wide = _letter(q, "montserrat_bold")
                px, py = w * 0.06, h * 0.05
                _put(doc, "Words", [[(int((x + px) * SC + a / (wide * SC) * (w - 2 * px) * SC), int((y + py) * SC + b / (1000 * SC) * (h - 2 * py) * SC)) for a, b in r] for r in P], f)
                x += w
            last = now
            y += h
    else:
        an = 0.0 if how == "rows" else ch([-1, 1]) * v(0.28, 0.5)
        L = math.hypot(W, H) if an else W
        T = math.hypot(W, H) if an else H
        rows = max(4, round(T / m * ch([5, 6, 7])))
        t = _turn(8)
        hs = [1 + 0.52 * math.sin(TAU * (t + j * 0.17)) for j in range(rows)]
        k = T * 1.0 / sum(hs)
        gap = 0.10 * T / rows
        ca, sa = math.cos(an), math.sin(an)
        base = T / rows - gap
        step = sum(_letter(q, key)[1] / 1000 if q != " " else 0.30 for q in word) + 0.07 * len(word) + 0.22
        unit = L / max(1, round(L / (base * step)))                           # how long one word is
        lam, amp = L / ch([1, 2]), v(0.45, 0.8)
        y = -T / 2
        by = ch(["row", "letter"])
        for j in range(rows):
            h = hs[j] * k - gap
            way = 1 if j % 2 else -1
            run = way * _turn(9) * unit
            p = v(0, TAU)

            def warp(u):                                                      # squeezed here, stretched there
                return u + amp * lam / TAU * math.sin(TAU * u / lam + p) * 0.98
            for w in range(-3, math.ceil(L / unit) + 3):
                s = w * unit - L / 2 + (run % unit)
                x = s + 0.11 * unit / step
                for n, q in enumerate(word):
                    if q == " ":
                        x += 0.37 * unit / step
                        continue
                    P, wide = _letter(q, key)
                    ww = wide / 1000 * unit / step
                    R = [[(warp(x + a / (wide * SC) * ww), y + gap / 2 + b / (1000 * SC) * h) for a, b in r] for r in P]
                    R = [[(int((W / 2 + a * ca - b * sa) * SC), int((H / 2 + a * sa + b * ca) * SC)) for a, b in r] for r in R]
                    R = _clip(R, page, AND)
                    _put(doc, "Words", R, cols[(j if by == "row" else n + j) % len(cols)])
                    x += ww + 0.07 * unit / step
            y += hs[j] * k
    nice = word.title()
    title = f"{nice} Repeated Word Typography, Stretched And Squeezed Bold Letters In Rows, Colorful Kinetic Type Poster, Modern Graphic Background"
    inf = _out("word_wall", f"Word Wall {nice}", title, [f"{nice} Kinetic Typography", f"{nice} Word Pattern", "Stretched Letters Poster"], f"The word {nice} again and again, stretched and squeezed.",
               ["typography", "kinetic type", "word", "repeated", "bold", "colorful", "poster", "rows", "stretched", "letters", "modern", "graphic"] + word.lower().split(), cols[:3], bg)
    inf["own_page"] = True
    return doc, inf


def _sides(doc, layer, walls, m, front=None):
    """The sides of solid letters, [(how near, outline, colour)]: every colour becomes one clean area in place of hundreds of narrow
    strips, whose seams showed as fine lines in videos. front: what stands before all of them."""
    e = max(1, int(m * 0.0004 * SC))                                          # neighbours reach a hair into one another, so no joint stays open
    front = _union(front) if front else []
    seen, laid, solid = {}, [], []
    for _z, P, c in sorted(walls, key=lambda q: -q[0]):                       # from the front to the back: what is still to be seen of each
        (ax, ay), (bx, by) = P[0], P[1]
        d = math.hypot(bx - ax, by - ay) + 1e-9
        ex, ey = (bx - ax) / d * e, (by - ay) / d * e                         # (only along the edge: the outline stays straight)
        Q = [(round(x * SC + q * ex), round(y * SC + q * ey)) for (x, y), q in zip(P, (-1, 1, 1, -1))]
        if not pc.Orientation(Q):
            Q = Q[::-1]
        if abs(pc.Area(Q)) < e * e:
            continue
        x0, x1, y0, y1 = min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q)
        over = [q for a0, a1, b0, b1, q in laid if a0 < x1 and a1 > x0 and b0 < y1 and b1 > y0]
        G = _clip([Q], over, SUB) if over else [Q]
        if G and front:
            G = _clip(G, front, SUB)
        if G:
            seen.setdefault(c, []).extend(G)
        laid.append((x0, x1, y0, y1, Q))
        solid.append(Q)
    solid = _union(solid)
    for c, G in seen.items():                                                 # each reaches a little under the ones laid over it, never past the outline
        G = _clip(_off(_union(G), m * 0.0016), solid, AND)
        _put(doc, layer, [r for r in G if abs(pc.Area(r)) > (m * 0.0012 * SC) ** 2], c)


def letter_blocks(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m, A = min(W, H), W / H
    word = _word(rng)
    bg = _paper(rng, ["#0A0A0C", "#0A0A0C", "#F6EDE0", "#10C46A", "#FF5FC0", "#5A1FE0", "#FFD62E"], ["#0A0A0C", "#101024"])
    front = ch(["#F6EDE0", "#F6EDE0", "each"]) if luminance(bg) < 0.6 else ch(["#0A0A0C", "each", "#FF5FC0" if bg != "#FF5FC0" else "#0A0A0C"])
    sides = [c for c in POP[:6] if _far(c, bg) > 150 and _far(c, front if front != "each" else bg) > 150]
    rng.shuffle(sides)
    key = ch(["montserrat_bold", "montserrat_bold", "bebas", "fredoka"])
    lines = word.split()
    if A < 0.9:
        lines = [t[i:i + k] for t in lines for k in (len(t) if len(t) < 5 else math.ceil(len(t) / 2),) for i in range(0, len(t), k)]
    elif A > 1.4 and len(lines) == 1 and len(word) > 6:
        lines = [word[:math.ceil(len(word) / 2)], word[math.ceil(len(word) / 2):]]
    # the letters: each line as wide as the page allows, all lines within its height
    deep = m * v(0.10, 0.16)
    wide, room, gap, lead = W * 0.86 - deep, H * 0.86 - deep, 0.075, 0.13
    wid = lambda t: sum(_letter(q, key)[1] / 1000 for q in t) + gap * (len(t) - 1)
    hs = [min(wide / wid(t) * 1.75, room / len(lines)) for t in lines]
    k = min(1.0, room / (sum(hs) + lead * sum(hs[:-1])))
    hs = [q * k for q in hs]
    sx = [min(1.45, max(0.55, wide / (wid(t) * q))) for t, q in zip(lines, hs)]
    turn = 0.0 if anim.t() is None else math.sin(TAU * _turn(7))
    a = ch([-1, 1]) * v(0.45, 0.85) + 0.75 * turn                             # which way they go back
    dx, dy = deep * math.sin(a), deep * math.cos(a) * ch([1, 1, -1])
    y = (H - sum(hs) - lead * sum(hs[:-1])) / 2 - dy / 2
    doc = Doc(W, H, bg)
    for L in ("Sparks", "Sides", "Fronts"):
        doc.layer(L)
    walls, fronts, i, boxes = [], [], 0, []
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    lit = ch([4, 4, 3])
    for t, h, s in zip(lines, hs, sx):
        x = (W - wid(t) * h * s) / 2 - dx / 2
        for q in t:
            P, w = _letter(q, key)
            G = [[(p / SC / 1000 * h * s + x, r / SC / 1000 * h + y) for p, r in z] for z in P]
            own = front if front != "each" else POP[:6][i % 6] if _far(POP[i % 6], bg) > 120 else "#F6EDE0"
            mine = [c for c in sides if c != own] or sides
            shift = 0 if front != "each" else i
            for z in G:
                for e, p0 in enumerate(z):
                    p1 = z[(e + 1) % len(z)]
                    d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                    if d < 1e-6:
                        continue
                    nx, ny = (p1[1] - p0[1]) / d, -(p1[0] - p0[0]) / d
                    if nx * ux + ny * uy <= 0.001:                            # turned away from us
                        continue
                    c = mine[(int(round((math.atan2(ny, nx) / TAU) * lit * 2 + 0.001)) + shift) % len(mine)]
                    parts = max(1, math.ceil(d / (h * 0.10)))
                    for b in range(parts):
                        a0 = (p0[0] + (p1[0] - p0[0]) * b / parts, p0[1] + (p1[1] - p0[1]) * b / parts)
                        a1 = (p0[0] + (p1[0] - p0[0]) * (b + 1) / parts, p0[1] + (p1[1] - p0[1]) * (b + 1) / parts)
                        walls.append(((a0[0] + a1[0]) / 2 * ux + (a0[1] + a1[1]) / 2 * uy, [a0, a1, (a1[0] + dx, a1[1] + dy), (a0[0] + dx, a0[1] + dy)], c))
            fronts.append(([[(int(p * SC), int(r * SC)) for p, r in z] for z in G], own))
            boxes.append((x - m * 0.04, y - m * 0.04, x + w / 1000 * h * s + m * 0.04, y + h + m * 0.04))
            x += (w / 1000 + gap) * h * s
            i += 1
        y += h * (1 + lead)
    _sides(doc, "Sides", walls, m)
    for G, c in fronts:
        _put(doc, "Fronts", _off(G, m * 0.0012), c)
    if rng.random() < 0.7:                                                    # a few sparks in the room that is left
        done = []
        big = deep * 1.25
        for n in range(600):
            x, y, r = v(0.02, 0.98) * W, v(0.03, 0.97) * H, m * ch([0.005, 0.007, 0.014, 0.020])
            if any(p - r - big < x < q + r + big and s - r - big < y < e + r + big for p, s, q, e in boxes) or any(math.hypot(x - p, y - q) < r + s + m * 0.05 for p, q, s in done):
                continue
            done.append((x, y, r))
            z = r * (1 if anim.t() is None else 0.75 + 0.35 * math.sin(TAU * (_turn(2.4) + n * 0.37)))
            if r < m * 0.01:
                S = polygon([(x + z * math.cos(TAU * b / 24), y + z * math.sin(TAU * b / 24)) for b in range(24)])
            else:
                S = polygon([(x + z * (1.4 if b % 2 == 0 else 0.42) * math.cos(TAU * b / 8), y + z * (1.4 if b % 2 == 0 else 0.42) * math.sin(TAU * b / 8)) for b in range(8)])
            doc.add("Sparks", Shape(S, fill=ch(sides)))
            if len(done) > 45:
                break
    nice = word.title()
    title = f"{nice} 3D Block Letters With Multicolor Sides, Bold Pop Typography, Colorful Extruded Lettering Poster, Playful Modern Graphic"
    inf = _out("letter_blocks", f"3D Block Letters {nice}", title, [f"{nice} 3D Block Letters", "Multicolor Extruded Type", "Bold Pop Lettering"], f"The word {nice} as blocks, every side of a letter in a colour of its own.",
               ["typography", "3d letters", "block letters", "extruded", "colorful", "bold", "pop", "lettering", "poster", "word", "playful", "modern"] + word.lower().split(), sides[:3], bg)
    inf["own_page"] = True
    return doc, inf


STYLES = {"op_cuts": "Op art cut out on a bold color", "wave_tiles": "Wavy woven gradient tiles", "prism_burst": "Kaleidoscope bursts with prism edges", "prism_tiles": "Patterns with prism edges", "ring_cone": "Rings winding into the dark",
          "word_wall": "Stretched word rows (type a word)", "letter_blocks": "3D block letters, colored sides (type a word)"}
GENERATORS = {"op_cuts": op_cuts, "wave_tiles": wave_tiles, "prism_burst": prism_burst, "prism_tiles": prism_tiles, "ring_cone": ring_cone, "word_wall": word_wall, "letter_blocks": letter_blocks}
