"""More lava in lines (own designs): the wax of vsg/wax.py shows only in what it does to a pattern; the pattern behind it stays as it is.
  lava_ribbons - every line in a colour of its own; rings that follow the edge of the wax; ridges that rise over it
  lava_etched  - lines that grow thick and thin with the light, a checkerboard that bulges, crossed lines, spirals, dots"""
import math

import numpy as np

from . import anim, params, press
from .core import Doc, luminance, mix
from .geoart import AND, SUB, _out, _put
from .geoart67 import _turn
from .geoart68 import _page
from .geoart69 import _areas, _blur
from .geoart70 import RIM, _grid, _wax
from .geoart73 import PAIRS, _at, _deep, _finer, _slopes
from .overprint import SC, _clip, _polys

TAU = math.tau
#        name, page, lines behind, lines on the wax (they follow one another)
RAMPS = [("Rainbow", "#120A24", ["#2A1A5A", "#3A2478"], ["#FF3A5A", "#FF8A1F", "#FFE03A", "#2FD070", "#1FA8F8", "#8A4AF8"]), ("Sunset", "#1E0620", ["#4A1040", "#6A1848"], ["#7A1060", "#D8205A", "#FF5A3A", "#FF9A2A", "#FFD85A", "#FF7A3A"]),
         ("Burning Red", "#1A0200", ["#4A0600", "#6A0E04"], ["#8A0A04", "#E00A00", "#FF4A14", "#FF9A1F", "#FFE83A", "#FF7A14"]), ("Ocean", "#021426", ["#0A2E52", "#0E3E6A"], ["#0A5AA8", "#1F9AE0", "#4AE0E0", "#C8FFF0", "#5AE8C0", "#1F7AD0"]),
         ("Candy", "#FFF0F6", ["#FFD0E4", "#FFBCD8"], ["#FF3A8A", "#FF8AC0", "#FFC84A", "#5AD8E0", "#8A6AF8", "#F05AD0"]), ("Seventies", "#FBE9C6", ["#F0D09A", "#E8BE80"], ["#5A2A1A", "#B8401F", "#F0742A", "#F8B83A", "#2F7A6A", "#8AB07A"]),
         ("Toxic", "#060E08", ["#123A1A", "#1A4E22"], ["#0F7A2A", "#3AD03A", "#B8FF3A", "#F8FFA0", "#8AF03A", "#1FA850"]), ("Pink Love", "#2A0618", ["#5A1034", "#741644"], ["#B00A48", "#F0286A", "#FF7AA0", "#FFD0DC", "#FF9AB8", "#E03A78"])]


def _pick(rng, L, page):
    want = params.get().background
    P = [q for q in L if (luminance(page(q)) < 0.06 if want == "dark" else luminance(page(q)) > 0.7 if want in ("white", "light") else True)] or L
    return rng.choice(P)


def _glow(rng):
    from .geoart110 import glowing
    return glowing(rng)


class Relief:
    """The page as a net, the wax on it, how high it stands, and the light on it."""

    def __init__(s, rng, W, H, lift, soft=9):
        s.W, s.H = W, H
        p, s.src = params.get(), None
        z = p.lava_zoom if p.lava_zoom in ("0.55", "0.8", "1.15", "1.7", "2.5") else None
        if z is None and p.word_set >= 6 and rng.random() < 0.7:
            z = rng.choice(["0.8", "1.15", "1.7", "1.7", "2.5"])
        if z or any(getattr(p, "fx_b_" + k) != "none" for k in ("mix", *(q for q in press.BLOB_FX if q not in ("none", "random")))) or p.fx_b_own or p.word_set >= 6:      # near by or far off, and every lump known by itself
            from .geoart110 import Wax
            params.note(lava_zoom=z or "1.15")
            zoom = float(z or 1.15)
            s.src = R = Wax(rng, W, H, zoom, (rng.uniform(0, TAU), rng.uniform(0, TAU)) if zoom < 1.5 or rng.random() < 0.35 else None)
            s.m, s.step, s.X, s.Y, s.o, s.F = R.m, R.step, R.X, R.Y, R.o, R.F
            lift, soft = lift / max(1.0, zoom) ** 0.55, soft if zoom < 1.5 else 5
        else:
            s.m, s.step, s.X, s.Y = _grid(W, H, 190000, RIM)
            s.o = -RIM * s.step
            s.F = _blur(_wax(rng, s.X, s.Y, W / s.m, H / s.m, False), 3)
        U = _blur(_deep(s.F), 4 if not s.src or s.src.z < 1.5 else 2)
        s.U = _blur(_slopes(np.maximum(U, 0.0), 0.62 * s.step / s.m / max(lift, 1e-6)), soft) if lift else U      # no steeper than the lines on it: else they fold back
        s.page = _page(W, H)
        s.wax = s.area(s.F)
        s.z = 3 if anim.t() is not None else 2

    def area(s, F, lv=0.0, clip=None, z=1):
        A = _clip([r for r in _areas(F, lv, s.step / z, s.o, s.o) if len(r) > 5], s.page, AND)
        return _clip(A, clip, AND) if clip else A

    def depth(s):
        """How far every place in the wax is from its edge (in heights of the page); below 0 outside."""
        P = np.array([p for r in _areas(s.F, 0.0, s.step, s.o, s.o) for p in r[::max(1, 1 + len(r) // 900)]], float) / SC
        e = (RIM - 1.5) * s.step                                              # (where the net ends the wax does not)
        P = P[(P[:, 0] > -e) & (P[:, 0] < s.W + e) & (P[:, 1] > -e) & (P[:, 1] < s.H + e)]
        D = np.where(s.F > 0, 0.0, s.F)
        J, I = np.nonzero(s.F > 0)
        q = np.stack([s.o + I * s.step, s.o + J * s.step], 1)
        if not len(q):
            return D
        T = 12                                                                # squares of the net at a time: only the part of the edge that can be nearest to one of them
        order = np.lexsort((I // T, J // T))
        tile = ((J // T) * (s.F.shape[1] // T + 1) + I // T)[order]
        for A in np.split(order, np.flatnonzero(np.diff(tile)) + 1):
            c = q[A]
            lo, hi = c.min(0), c.max(0)
            mid, half = (lo + hi) / 2, math.hypot(*(hi - lo)) / 2
            far = np.sqrt(((P - mid) ** 2).sum(1))
            N = P[far <= far.min() + 2 * half + 1e-3 * s.step]
            dx, dy = c[:, None, 0] - N[None, :, 0], c[:, None, 1] - N[None, :, 1]
            D[J[A], I[A]] = np.sqrt((dx * dx + dy * dy).min(1)) / s.m
        return D

    def fine(s, A):
        return _finer(A, s.z)

    def lines(s, q, share, clip=None, out=None):
        """The lines cos(2 pi q) > share, on the fine net."""
        G = s.area(np.cos(TAU * q) - share, 0.0, clip, s.z)
        return _clip(G, out, SUB) if out else G


def _known(doc, R, glow=None):
    """Tell the effects which lumps there are; and light up the page round them when they glow."""
    if glow:
        from .geoart110 import shine_out
        lit = Doc(doc.width, doc.height, doc.background)
        for col, G in shine_out(R, glow):
            _put(lit, "Glow", G, col)
        doc.layers[:0] = [("Glow", [q for _n, L in lit.layers for q in L])]
    if R.src and press.wanted():
        from .geoart110 import _KEPT
        doc.parts = {"blobs": R.src.lumps, "areas": R.src.of, "there": lambda t: _KEPT["who"](t)[2], "wax": R.src.wax, "seed": _KEPT["key"][0]}


def _way(rng, R, ways):
    way = rng.choice(ways)
    if way == "rings":
        return way, np.hypot(R.X - rng.uniform(-0.3, 0.3) * R.W / R.m, R.Y - rng.uniform(-0.3, 0.3) * R.H / R.m)
    an = {"across": 0.0, "up": math.pi / 2, "slant": rng.choice([-1, 1]) * rng.uniform(0.5, 0.9)}[way]
    return way, R.X * math.sin(an) + R.Y * math.cos(an)


def _say(key, nm, what, tell, C, bg, more):
    title = f"Lava Lamp Blobs In {what}, {nm} Colors, Op Art Line Relief, 3D Illusion Of Rising Wax, Hypnotic Groovy Background"
    inf = _out(key, f"{nm} Lava {what}", title, [f"{nm} Lava Lines", f"{what} Lava Lamp", "Op Art Blob Illusion"], tell,
               ["op art", "lines", "lava lamp", "blobs", "optical illusion", "relief", "3d", "hypnotic", "groovy", "poster", "wavy", "abstract"] + more + nm.lower().split(), C, bg)
    inf["own_page"] = True
    return inf


# ---------------------------------------------------------------- lines in many colours
def lava_ribbons(rng, W, H, pal=None):
    ch = rng.choice
    nm, bg, B, C = _pick(rng, RAMPS, lambda q: q[1])
    glow = _glow(rng)
    if glow:
        nm, bg, B, C = glow[0], glow[1][0], [glow[1][2], glow[1][3]], [glow[2][0], glow[2][1], glow[2][2], glow[2][3], glow[2][4], glow[2][2]]
    look = ch(["ribbons", "ribbons", "contours", "contours", "ridges", "ridges"])
    K = len(C)
    doc = Doc(W, H, bg)
    for q in ("Behind", "Lava"):
        doc.layer(q)
    if look == "ribbons":
        lift = ch([0.055, 0.070])
        R = Relief(rng, W, H, lift)
        way, s = _way(rng, R, ["across", "across", "slant", "up", "rings"])
        n = ch([24, 30, 36])
        flow = _turn(4.0 * K) * K
        S, U = R.fine(s), R.fine(R.U)
        _put(doc, "Behind", R.lines(S * n / 2 - flow / 2, 0.0, None, R.wax), B[0])
        q = (S + lift * U) * n - flow
        _put(doc, "Lava", R.wax, C[0])
        for k in range(1, K):                                                 # each a hair wider than its place, so that nothing shines through
            _put(doc, "Lava", R.area(np.cos(TAU * (q - k - 0.5) / K) - math.cos(math.pi / K * 1.05), 0.0, R.wax, R.z), C[k])
        what, more = "Rainbow Ribbons" if nm == "Rainbow" else "Colorful Ribbons", ["ribbons", "stripes", "colorful"]
    elif look == "contours":                                                  # rings that follow the edge of the wax, and run inwards
        R = Relief(rng, W, H, 0)
        d = ch([0.0125, 0.016])
        flow = _turn(3.2 * K) * K
        # height without end: steady steps from the edge in
        T = _blur(R.depth(), 3) / d
        _way_, s = _way(rng, R, ["across", "slant", "rings"])
        _put(doc, "Behind", R.lines(R.fine(s) * 15 - _turn(5), 0.0, None, R.wax), B[0])
        _put(doc, "Lava", R.wax, C[(-1 - math.floor(flow)) % K])
        top = math.ceil(float(T.max())) + 1
        k0, fr = math.floor(flow), flow - math.floor(flow)
        for i in range(0, top + 1):
            G = R.area(T, i + fr, R.wax)
            if G:
                _put(doc, "Lava", G, C[(i - k0) % K])
        what, more = "Contour Rings", ["contour", "rings", "topographic", "concentric"]
    else:                                                                     # lines one behind another that rise over the wax and hide what is behind them
        R = Relief(rng, W, H, 0)
        n = ch([38, 46, 54])
        lift = ch([0.075, 0.095])
        U = _blur(R.U, 10)
        h = H / R.m
        on = _turn(3.0)
        on = on - math.floor(on)
        cols = np.arange(-2, R.X.shape[1] - 2 * RIM + 2) + RIM
        top = math.ceil((lift + 0.02) * n)
        N = math.ceil(h * n) + top + 2
        px = (cols - RIM) * R.step
        w = R.m / n * 0.30
        for i in range(-2, N):
            y = -h / 2 + (i + on) / n                                         # in heights of the page
            j = (y * R.m + H / 2) / R.step + RIM
            e = _at(U, np.full(len(cols), j, float), cols.astype(float)) if j < U.shape[0] + 30 else np.zeros(len(cols))
            e = e * np.clip((U.shape[0] - 1 - j) / 6 + 1, 0, 1)
            Yl = (y - lift * e) * R.m + H / 2
            below = [(int(a * SC), int(b * SC)) for a, b in zip(px, Yl)] + [(int(px[-1] * SC), int((y * R.m + H / 2 + R.m / n * 3) * SC)), (int(px[0] * SC), int((y * R.m + H / 2 + R.m / n * 3) * SC))]
            G = _clip([below], R.page, AND)
            if not G:
                continue
            _put(doc, "Lava", G, bg)
            # the line itself, thicker where it is high up
            f = np.clip(e * 1.25, 0, 1)
            wd = w * (0.55 + 0.85 * f)
            band = [(int(a * SC), int(b * SC)) for a, b in zip(px, Yl)] + [(int(a * SC), int((b + c) * SC)) for a, b, c in zip(px[::-1], Yl[::-1], wd[::-1])]
            band = _clip([band], R.page, AND)
            _put(doc, "Lava", band, B[1])
            for lo, c in ((0.10, C[0]), (0.32, C[1]), (0.54, C[2]), (0.74, C[3]), (0.90, C[4])):      # its colour goes with the height
                run = np.flatnonzero(np.diff(np.concatenate([[0], (f > lo).astype(int), [0]])))
                P = []
                for a, b in zip(run[::2], run[1::2]):
                    x0 = px[a] - (R.step * (f[a] - lo) / max(1e-6, f[a] - f[a - 1]) if a else 0)
                    x1 = px[b - 1] + (R.step * (f[b - 1] - lo) / max(1e-6, f[b - 1] - f[b]) if b < len(f) else 0)
                    P.append([(x0, 0), (x1, 0), (x1, H), (x0, H)])
                if P:
                    _put(doc, "Lava", _clip(band, _polys(P), AND), c)
        what, more = "Rising Ridge Lines", ["ridges", "landscape", "terrain", "waves", "sound waves"]
    _known(doc, R, glow if look != "ridges" else None)
    return doc, _say("lava_ribbons", nm, what, "Lines in changing colours that follow lumps of rising wax.", C[1:4], bg, more)


# ---------------------------------------------------------------- two tones
def lava_etched(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    nm, a, b, c, d = _pick(rng, PAIRS, lambda q: q[1])
    a = "#FFFFFF" if params.get().background == "white" else a
    glow = _glow(rng)
    if glow:
        nm, a, b, c, d = glow[0], glow[1][0], glow[1][2], glow[2][2], mix(glow[2][0], glow[1][1], 0.4)
    look = ch(["etched", "etched", "check", "check", "cross", "spiral", "spiral", "dots", "dots"])
    doc = Doc(W, H, a)
    for q in ("Behind", "Lava", "On the lava"):
        doc.layer(q)
    flow = _turn(5)
    if look == "etched":                                                      # straight lines, thick in the light and thin in the shade
        R = Relief(rng, W, H, 0)
        way, s = _way(rng, R, ["across", "slant", "slant", "rings"])
        n = ch([40, 48, 56])
        U = _blur(R.U, 8)
        gy, gx = np.gradient(U * 0.10, R.step / R.m)
        L = np.clip((0.55 * gx + 0.62 * gy + 0.56) / np.sqrt(gx * gx + gy * gy + 1), 0, 1)
        S = R.fine(s) * n - flow
        _put(doc, "Behind", R.lines(S, 0.80, None, R.wax), b)
        _put(doc, "Lava", R.wax, c)
        T = np.cos(TAU * S) - np.cos(math.pi * np.clip(0.06 + 1.02 * R.fine(_blur(L, 3)) ** 1.5, 0.05, 0.96))
        _put(doc, "On the lava", R.area(T, 0.0, R.wax, R.z), d)
        what, more = "Engraved Lines", ["engraving", "etching", "halftone", "shading"]
    elif look == "check":                                                     # squares that bulge like on a ball
        R = Relief(rng, W, H, 0.04)
        n = ch([7, 9, 11])
        q = np.clip(_blur(R.depth(), 3) / 0.13, 0, 1)                         # rises so gently that no square folds over another
        U = _blur(q * q * (3 - 2 * q), 11)
        gy, gx = np.gradient(U, R.step / R.m)
        k = 0.0021
        an = ch([0.0, 0.0, math.pi / 4])
        rot = lambda x, y: (x * math.cos(an) + y * math.sin(an), y * math.cos(an) - x * math.sin(an))
        flat = [R.fine(q) * n for q in rot(R.X, R.Y)]
        bent = [R.fine(q) * n for q in rot((R.X + k * gx) * 1.0, (R.Y + k * gy) * 1.0)]
        T = lambda q: np.sin(TAU * (q[0] - on) / 2 * 1.0) * np.sin(TAU * q[1] / 2)
        on = _turn(4) * 2
        _put(doc, "Behind", _clip(R.area(T(flat), 0.0, None, R.z), R.wax, SUB), b)
        _put(doc, "Lava", R.wax, c)
        _put(doc, "On the lava", R.area(T(bent), 0.0, R.wax, R.z), d)
        what, more = "Bulging Checkerboard", ["checkerboard", "checkered", "squares", "bulge"]
    elif look == "cross":                                                     # the lines on the wax run across those behind it
        lift = ch([0.045, 0.060])
        R = Relief(rng, W, H, lift)
        n = ch([26, 32])
        an = ch([0.0, math.pi / 4, -math.pi / 4])
        s0, s1 = R.X * math.sin(an) + R.Y * math.cos(an), R.X * math.cos(an) - R.Y * math.sin(an)
        _put(doc, "Behind", R.lines(R.fine(s0) * n - flow, v(0.1, 0.4), None, R.wax), b)
        _put(doc, "Lava", R.wax, c)
        _put(doc, "On the lava", R.lines((R.fine(s1) + lift * R.fine(R.U)) * n + flow, -0.05, R.wax), d)
        what, more = "Crossed Lines", ["stripes", "crossed"]
    elif look == "spiral":
        lift = ch([0.045, 0.060])
        R = Relief(rng, W, H, lift)
        n, arms = ch([14, 18]), ch([1, 2, 3])
        k = ch([-1, 1])
        x, y = R.X - v(-0.2, 0.2) * W / R.m, R.Y - v(-0.15, 0.15) * H / R.m
        z = R.z
        r, U = np.maximum(R.fine(np.hypot(x, y)), 1e-3), R.fine(R.U)
        fx, fy = R.fine(x), R.fine(y)
        turn = np.arctan2(fy, fx) / TAU * arms * k
        _put(doc, "Behind", R.lines(r * n + turn - flow * 2, v(0.0, 0.3), None, R.wax), b)
        _put(doc, "Lava", R.wax, c)
        _put(doc, "On the lava", R.lines((r + lift * U) * n - turn - flow * 2, -0.05, R.wax), d)
        what, more = "Hypnotic Spirals", ["spiral", "swirl", "vortex"]
    else:                                                                     # dots, large on top of the wax and small at its edge
        R = Relief(rng, W, H, 0)
        U = _blur(R.U, 8)
        u = 1 / ch([30, 36, 42])
        G0, G1 = [], []
        nx, ny = math.ceil(W / R.m / u) + 3, math.ceil(H / R.m / (u * 0.866)) + 3
        ring = [(math.cos(TAU * i / 28), math.sin(TAU * i / 28)) for i in range(28)]
        on = _turn(4)
        on -= math.floor(on)
        for j in range(-1, ny):
            x = (np.arange(-1, nx) + (0.5 if j % 2 else 0.0) + on - nx / 2) * u
            y = (j - ny / 2) * u * 0.866
            I, J = (x * R.m + W / 2) / R.step + RIM, np.full(len(x), (y * R.m + H / 2) / R.step + RIM)
            e, f = _at(U, J, I), _at(R.F, J, I)
            for p, q, z in zip(x, e, f):
                px, py = p * R.m + W / 2, (y - 0.030 * q) * R.m + H / 2       # they rise with it a little
                r0, r1 = 0.15 * u * R.m, u * R.m * (0.14 + 0.36 * max(0.0, q) ** 1.3)
                if z < 0.012:
                    G0.append([(px + r0 * i, y * R.m + H / 2 + r0 * k) for i, k in ring])
                if z > -0.012:
                    G1.append([(px + r1 * i, py + r1 * k) for i, k in ring])
        _put(doc, "Behind", _clip(_clip(_polys(G0), R.page, AND), R.wax, SUB), b)
        _put(doc, "Lava", R.wax, c)
        _put(doc, "On the lava", _clip(_clip(_polys(G1), R.page, AND), R.wax, AND), d)
        what, more = "Halftone Dots", ["dots", "halftone", "polka dots"]
    _known(doc, R, glow)
    return doc, _say("lava_etched", nm, what, "A plain pattern that lumps of rising wax bend out of shape.", [c, d, b], a, more)


STYLES = {"lava_ribbons": "Lava in rainbow lines, contour rings and ridges", "lava_etched": "Lava in engraved lines, checks, spirals and dots"}
GENERATORS = {"lava_ribbons": lava_ribbons, "lava_etched": lava_etched}
