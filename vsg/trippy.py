"""Psychedelic bands (general constructions, not copies of any work). A field is worked out over the page and cut into bands;
the bands lie on top of one another as smooth shapes, so there are no gaps between them.
  mirror_melt - melting bands folded in a mirror, two to eight times: ink blots, masks and flowers that nobody drew
  liquid_disc - marbled stripes stirred inside a disc, with split colour edges
  glow_cells  - a net of glowing cells that change from circles to squares over the page
  chroma_orbs - bodies made of bent lines whose colours have come apart
  drop_flame  - drops inside drops that flare out to the edge of the page
  ray_lattice - rays that bend from one pole to the next
  eye_trip    - eyes with lashes and a kaleidoscope for an iris
  hex_maze    - hexagons inside hexagons, cut into blocks of colour
  moire_bloom - two fans of rays that cross and leave a flower between them
  love_trip   - hearts in even bands, as a checkered vortex, or melting (Valentine's Day)
In videos the bands run on and the field sways; every movement comes back to where it began."""
import math
import random

import numpy as np

from . import anim, params
from .core import Doc, Path, Shape, circle, luminance, mix, polygon
from .radiant import LOVE_TAGS, TAU, _many, _pick

INK = "#07060D"
ACID = {
    "Acid": ["#FF2E93", "#FF8A00", "#FFE600", "#2BE07A", "#00C2FF", "#7A2BFF"],
    "Blacklight": ["#12062B", "#4B12B8", "#B51CFF", "#FF2FB9", "#FF9BE8", "#19F0E0", "#1464FF"],
    "Seventies": ["#3B1B12", "#A3341B", "#EE6B1F", "#F9B233", "#FFF0CF", "#5C8F7B", "#1E4B57"],
    "Bubblegum": ["#FF4FA3", "#FFA6D5", "#FFF3FA", "#9BE7FF", "#3A9BFF", "#5B3DF0", "#C44BF2"],
    "Toxic": ["#0A1410", "#0E5A3C", "#26C45A", "#C6FF2E", "#FFFBC2", "#FF5BD0", "#5A1290"],
    "Cosmic": ["#0A0A2E", "#2A1A7A", "#8F2BB8", "#FF4D7E", "#FFB05C", "#FFF6D6", "#38C6D9", "#135A9C"],
    "Lava": ["#160509", "#6B0F1A", "#D7261E", "#FF7A1A", "#FFD23F", "#FFF7D6", "#FF5C8A"],
    "Black And White": ["#0B0B10", "#F6F2E8"],
}
VALENTINE = {"Candy Pink": ["#FF3D86", "#FF86B8", "#FFD6E6", "#FFF6FA", "#F0287A", "#A8124F"], "Hot Love": ["#3A0520", "#A80D3C", "#FF2D55", "#FF8A9E", "#FFE9E2", "#FFB347"], "Violet Love": ["#24093F", "#6B1FA8", "#C24BE8", "#FF77C0", "#FFE0F0", "#FF3D86"]}


def _acid(rng, table=None, two=0.0):
    """A set of colours that follow each other round and round."""
    table = table or ACID
    names = [n for n in table if n != "Black And White"]
    name = "Black And White" if two and rng.random() < two else rng.choice(names)
    cols = list(table[name])
    want = params.get().spectrum
    from .spectrum import SPECTRA
    if want in SPECTRA:
        name, cols = want.title(), list(SPECTRA[want])
    r = rng.randrange(len(cols))
    return name, cols[r:] + cols[:r]


# ---------------------------------------------------------------- the engine
def _grid(W, H, fine=230):
    """Places over the page (a little more than it): x, y from the middle, 1 = half the short side; and the way back to the page."""
    m = min(W, H)
    s = max(W, H) / fine
    nx, ny = int(W / s) + 5, int(H / s) + 5
    X, Y = np.meshgrid((np.arange(nx) - (nx - 1) / 2) * s, (np.arange(ny) - (ny - 1) / 2) * s)
    return X / (m / 2), Y / (m / 2), (W / 2 - (nx - 1) / 2 * s, H / 2 - (ny - 1) / 2 * s, s)


# corners: 1 up left, 2 up right, 4 down right, 8 down left; sides: 0 up, 1 right, 2 down, 3 left; the high side is always on the same hand
_TURN = {1: ((3, 0),), 2: ((0, 1),), 3: ((3, 1),), 4: ((1, 2),), 5: ((3, 0), (1, 2)), 6: ((0, 2),), 7: ((3, 2),), 8: ((2, 3),), 9: ((2, 0),), 10: ((0, 1), (2, 3)), 11: ((2, 1),), 12: ((1, 3),), 13: ((1, 0),), 14: ((0, 3),)}


_A, _B = (np.array([[(_TURN[c][q][w] if c in _TURN and len(_TURN[c]) > q else -1) for c in range(16)] for q in (0, 1)]) for w in (0, 1))


def _over(F, level):
    """The rings round everything higher than level: [[(column, row)]]."""
    F = np.pad(F, 1, constant_values=level - 1e-3)
    B = (F > level).view(np.uint8)                                            # (bytes: a large picture goes by several times as fast)
    C = B[:-1, :-1] + B[:-1, 1:] * 2 + B[1:, 1:] * 4 + B[1:, :-1] * 8
    at = np.flatnonzero((C - np.uint8(1)) < 14)                               # (neither all low nor all high)
    if not len(at):
        return []
    c, wide = C.ravel()[at], F.shape[1]
    J, I = np.divmod(at, C.shape[1])
    two = np.flatnonzero((c == 5) | (c == 10))                                # (a saddle: two lines pass through it)
    a, b, j, i = _A[0][c], _B[0][c], J, I
    if len(two):
        put = two + 1
        a, b = np.insert(a, put, _A[1][c[two]]), np.insert(b, put, _B[1][c[two]])
        j, i = np.insert(J, put, J[two]), np.insert(I, put, I[two])

    def side(q):
        """A number for the side q of each cell: twice the place of its first corner, one more if it goes down."""
        down = (q == 1) | (q == 3)
        return ((j + (q == 2)) * wide + i + (q == 1)) * 2 + down
    A, N = side(a), len(a)
    slot = np.full(2 * F.size, -1, np.int64)
    slot[A] = np.arange(N)
    after = slot[side(b)].tolist()
    down, k = (A & 1).astype(bool), A >> 1
    f = F.ravel().astype(float)
    p = f[k]
    t = (float(level) - p) / (f[np.where(down, k + wide, k + 1)] - p)
    j, i = np.divmod(k, wide)
    P = list(zip(np.where(down, i - 1, i + t - 1).tolist(), np.where(down, j + t - 1, j - 1).tolist()))
    done, rings = [False] * N, []
    for s in range(N):
        if done[s]:
            continue
        ring = []
        while s >= 0 and not done[s]:
            done[s] = True
            ring.append(P[s])
            s = after[s]
        if len(ring) > 3:
            rings.append(ring)
    return rings


def _path(rings, back, gap=0.9):
    """The rings as smooth curves on the page."""
    x0, y0, s = back
    cmds = []
    for r in rings:
        u, v = r[0]
        q = [r[0]]
        for a in r:
            if abs(a[0] - u) + abs(a[1] - v) > gap:
                u, v = a
                q.append(a)
        if len(q) < 4:
            continue
        X, Y = [x0 + u * s for u, _v in q], [y0 + v * s for _u, v in q]
        cmds.append(("M", X[0], Y[0]))
        X2, Y2 = X[1:] + X[:1], Y[1:] + Y[:1]
        cmds += [("C", bx + (cx - ax) / 6, by + (cy - ay) / 6, cx - (dx - bx) / 6, cy - (dy - by) / 6, cx, cy)
                 for ax, ay, bx, by, cx, cy, dx, dy in zip(X[-1:] + X, Y[-1:] + Y, X, Y, X2, Y2, X2[1:] + X2[:1], Y2[1:] + Y2[:1])]
        cmds.append(("Z",))
    return Path(cmds) if cmds else None


def _bands(doc, layer, F, back, cols, most=60):
    """F cut at every whole number; the band above k has the colour k, and the colours come round again."""
    lo, hi = math.floor(float(F.min())), math.ceil(float(F.max()))
    if hi - lo > most:
        F = np.clip(F, (lo + hi - most) / 2, (lo + hi + most) / 2)
        lo, hi = math.floor(float(F.min())), math.ceil(float(F.max()))
    doc.background = cols[lo % len(cols)]
    for k in range(lo + 1, hi):
        p = _path(_over(F, k), back)
        if p is not None:
            doc.add(layer, Shape(p, evenodd=True, fill=cols[k % len(cols)]))


def _shift(cols):
    """How far the bands have run: once through all colours in a loop."""
    return (anim.t() or 0.0) * anim.way() * len(cols)


def _sway(k=1, phase=0.0):
    """A slow swing for videos; still pictures stand at 0."""
    return anim.wave(k, phase) - (math.sin(TAU * phase) if anim.t() is not None else 0.0)


def _say(style, subject, title, shorts, desc, tags, cols, bg):
    from .refs7 import _info
    if title.startswith("Black"):                                             # no colours in there to speak of
        for u, v in (("Color Bands", "Bands"), ("Colored Blocks", "Blocks")):
            title = title.replace(u, v)
    return _info(style, subject, title, shorts, desc, tags + ["psychedelic", "trippy", "abstract"], cols, bg, element=False, extra={"themed": True, "noun": ""})


# ---------------------------------------------------------------- the styles
def mirror_melt(rng, W, H, pal=None):
    name, cols = _acid(rng, two=0.12)
    fold = _pick("trip_fold", rng.choice(["2", "2", "4", "6", "8"]))
    n = int(fold)
    X, Y, back = _grid(W, H, 260)
    if n == 2:
        U, V = np.sqrt(X * X + 0.004), Y
    elif n == 4:
        U, V = np.sqrt(X * X + 0.004), np.sqrt(Y * Y + 0.004)
        if rng.random() < 0.5:
            U, V = np.maximum(U, V), np.minimum(U, V)
    else:
        R, A = np.hypot(X, Y), np.arctan2(Y, X)
        A = np.abs((A + math.pi / n) % (TAU / n) - math.pi / n)
        U, V = R * np.cos(A), R * np.sin(A)
    q = rng.uniform(1.0, 1.7) * math.sqrt(params.get().density)
    f = [rng.uniform(1.3, 3.0) * q for _ in range(6)]
    p = [rng.random() for _ in range(6)]
    a, b = rng.uniform(0.2, 0.42), rng.uniform(0.12, 0.28)
    P = U + a * np.sin(f[0] * V + TAU * p[0] + 0.5 * _sway(1, p[0])) + b * np.sin(f[1] * U * 1.7 + f[2] * V + TAU * p[1])
    Q = V + a * np.sin(f[3] * U + TAU * p[2] + 0.5 * _sway(1, p[2])) + b * np.sin(f[4] * V * 1.6 - f[2] * U + TAU * p[3])
    F = np.sin(f[5] * P + TAU * p[4]) + np.cos(f[1] * Q + TAU * p[5]) + 0.55 * np.sin(1.9 * (P + Q) * q) + rng.uniform(0.2, 0.8) * np.hypot(X, Y)
    F = (F - F.min()) / (F.max() - F.min()) * rng.uniform(11, 19) + _shift(cols)      # always enough bands
    doc = Doc(W, H, cols[0])
    doc.layer("Bands")
    _bands(doc, "Bands", F, back, cols)
    kind = {2: "Ink Blot Mask", 4: "Butterfly Blot", 6: "Melting Snow Flower", 8: "Melting Mandala"}[n]
    title = f"{name} Psychedelic {kind}, Mirrored Liquid Color Bands, Trippy Symmetrical Melting Pattern, Sixties Poster Style Abstract Background"
    return doc, _say("mirror_melt", "Mirrored Melting Bands", title, [f"{name} Psychedelic Blot", "Mirrored Liquid Pattern", "Trippy Symmetry"], "Melting colour bands folded in a mirror.",
                     ["mirror", "symmetry", "ink blot", "liquid", "melting", "sixties", "kaleidoscope", "mask", name.lower()], cols, cols[0])


def liquid_disc(rng, W, H, pal=None):
    name, cols = _acid(rng, two=0.25)
    dark = _pick("rad_back", "dark" if rng.random() < 0.65 else "light") == "dark"
    bg = INK if dark else "#F6F2E8"
    X, Y, back = _grid(W, H, 280)
    R0 = 0.86
    swirl, wind = rng.random() < 0.55, rng.uniform(2.0, 5.5) * rng.choice([-1, 1])
    f = [rng.uniform(2.0, 4.5) for _ in range(5)]
    p = [rng.random() for _ in range(5)]
    amp, dens, tilt = rng.uniform(0.12, 0.3), rng.uniform(4.0, 7.5) * math.sqrt(params.get().density), rng.uniform(0, math.pi)
    doc = Doc(W, H, bg)
    doc.layer("Disc")

    def field(dx):
        x, y = X - dx, Y
        r = np.hypot(x, y)
        if swirl:
            t = wind * (1 - np.clip(r / R0, 0, 1)) ** 1.4 + tilt + 0.25 * _sway(1, p[0])
            x, y = x * np.cos(t) - y * np.sin(t), x * np.sin(t) + y * np.cos(t)
        u = x + amp * np.sin(f[0] * y + TAU * p[1]) + amp * 0.6 * np.sin(f[1] * x + f[2] * y + TAU * p[2] + 0.6 * _sway(1, p[2]))
        v = y + amp * np.sin(f[3] * u + TAU * p[3]) + amp * 0.5 * np.cos(f[4] * u - f[0] * y + TAU * p[4])
        return np.cos(tilt) * u + np.sin(tilt) * v + 0.25 * np.sin(3.1 * v + f[1])

    split = _pick("trip_split", "split" if rng.random() < 0.5 else "clean") == "split"
    edge = (R0 - np.hypot(X, Y)) * 60
    layers = ((-0.02, "#00E5FF" if dark else "#00B7E0"), (0.02, "#FF1F6B")) if split else ()
    for dx, c in layers:                                                      # the same drawing a little to the side, in one ink
        G = field(dx) * dens
        w = 0.5 - np.abs((G + _shift([0] * 6)) % 2 - 1)                        # (an even number of steps, so that it closes)
        path = _path(_over(np.minimum(w, (R0 - np.hypot(X - dx, Y)) * 60), 0.0), back)
        if path is not None:
            doc.add("Disc", Shape(path, evenodd=True, fill=c))
    F = field(0.0) * dens + _shift(cols)
    lo, hi = math.floor(float(F.min())), math.ceil(float(F.max()))
    for k in range(lo, hi):
        path = _path(_over(np.minimum((F - k) * 4, edge), 0.0), back)
        if path is None:
            continue
        doc.add("Disc", Shape(path, evenodd=True, fill=cols[k % len(cols)]))
    if split:
        for dx, c in layers:
            ring = np.minimum((np.hypot(X, Y) - R0) * 60, (R0 - np.hypot(X - dx, Y)) * 60)
            path = _path(_over(ring, 0.0), back)
            if path is not None:
                doc.add("Disc", Shape(path, evenodd=True, fill=c))
    m = min(W, H)
    doc.add("Disc", Shape(circle(W / 2, H / 2, R0 * m / 2), stroke=INK if dark else cols[1] if len(cols) > 2 else INK, width=m * 0.007))      # a clean rim
    title = f"{name} Marbled Liquid Disc, Stirred Swirling Stripes in a Circle, Psychedelic Planet of Flowing Paint on {'Black' if dark else 'White'}, Abstract Sphere"
    return doc, _say("liquid_disc", "Marbled Liquid Disc", title, [f"{name} Marble Planet", "Swirling Paint Circle", "Liquid Stripe Disc"], "Marbled stripes stirred inside a disc.",
                     ["marble", "swirl", "liquid", "disc", "circle", "planet", "stripes", "paint", "fluid", name.lower()], cols, bg)


def glow_cells(rng, W, H, pal=None):
    name, cols = _acid(rng, two=0.1)
    X, Y, back = _grid(W, H, 300)
    k = rng.choice([3, 4, 5]) * math.sqrt(params.get().density) * math.pi / 2 * (0.9 if W > H * 1.4 else 1.0)
    way = _pick("trip_cells", rng.choice(["square", "diamond", "weave", "hex"]))
    bend, turn = rng.uniform(0.0, 0.22), rng.random()
    x = X + bend * np.sin(1.7 * Y + TAU * turn + 0.6 * _sway(1, turn))
    y = Y + bend * np.sin(1.5 * X + TAU * turn * 2 + 0.6 * _sway(1, turn * 2))
    a, b = np.cos(2 * k * x), np.cos(2 * k * y)
    if way == "square":
        F = np.minimum(a, b) * 0.65 + (a + b) * 0.25
    elif way == "diamond":
        F = a * b * 0.6 + (a + b) * 0.35
    elif way == "weave":
        F = a * np.cos(k * y) + b * np.cos(k * x)
    else:
        F = (np.cos(2 * k * x) + np.cos(k * (x + 1.732 * y)) + np.cos(k * (x - 1.732 * y))) * 0.55
    drift = rng.choice(["none", "side", "middle", "wave"])
    G = {"none": 0 * X, "side": Y * 0.8 + X * 0.4, "middle": -np.hypot(X, Y) * 1.1, "wave": 0.8 * np.sin(1.6 * X + 1.1 * Y)}[drift]
    F = (F * rng.uniform(2.2, 3.4) + G * rng.uniform(1.0, 2.2)) + turn + _shift(cols)
    doc = Doc(W, H, cols[0])
    doc.layer("Cells")
    _bands(doc, "Cells", F, back, cols)
    nm = {"square": "Squares", "diamond": "Diamonds", "weave": "Woven Knots", "hex": "Honeycomb Cells"}[way]
    title = f"{name} Pattern of Glowing {nm}, Psychedelic Grid of Nested Color Bands, Trippy Retro Op Art Wallpaper, Hypnotic Abstract Background"
    return doc, _say("glow_cells", f"Grid of Glowing {nm}", title, [f"{name} Cell Pattern", "Psychedelic Glow Grid", "Hypnotic Retro Wallpaper"], "A net of glowing cells that change over the page.",
                     ["grid", "cells", "pattern", "glow", "op art", "wallpaper", "hypnotic", "retro", nm.lower(), name.lower()], cols, cols[0])


def chroma_orbs(rng, W, H, pal=None):
    bg = rng.choice(["#000000", "#050508", "#08050F"])
    m = min(W, H)
    inks = rng.choice([("#FF2A2A", "#1CFF6A", "#2B5BFF"), ("#FF2E93", "#FFE600", "#00D5FF"), ("#FF5A1F", "#2BE0C2", "#7A2BFF")])
    body = _pick("trip_body", rng.choice(["ball", "ball", "shell", "ring", "saddle", "pod"]))
    n = _many(rng.choice([26, 34, 44]), 10)
    split = m * rng.uniform(0.009, 0.017)
    f, p, amp = rng.choice([2, 3, 4]), rng.random(), rng.uniform(0.15, 0.5)
    tilt, lean = rng.uniform(-0.6, 0.6), rng.uniform(0.35, 1.0)
    R, wide = m * 0.41, m * rng.uniform(0.0030, 0.0046) * params.get().stroke
    sway, turn = _sway(1, p), (anim.t() or 0.0) * anim.way()

    def line(i):
        """The points of line i, each from -1 to 1."""
        v = (i + 0.5 + turn) / n * 2 - 1
        if v > 1:
            v -= 2
        out = []
        for j in range(61):
            u = j / 30 - 1
            if body == "ball":                                                # parallels of a ball that sway as they go
                h = v + amp * 0.35 * (1 - v * v) * math.sin(f * u * 1.7 + TAU * p + sway)
                w = math.sqrt(max(0.0, 1 - h * h))
                out.append((u * w, h))
            elif body == "shell":
                a = math.pi * u
                r = (v + 1) / 2
                a2 = a + (2.2 + amp * 2) * (1 - r) + 0.4 * sway
                out.append((r * math.cos(a2) * (1 - 0.35 * lean * (1 - r)) + 0.32 * lean * (1 - r), r * math.sin(a2) * (1 - 0.2 * (1 - r))))
            elif body == "ring":
                a, b = math.pi * (v + 1), math.pi * u
                r = 0.66 + 0.33 * math.cos(b)
                out.append((r * math.cos(a), r * math.sin(a) * (0.35 + 0.45 * lean) - 0.33 * math.sin(b) * (0.9 - 0.45 * lean)))
            elif body == "saddle":
                h = v * (0.35 + 0.65 * u * u) + amp * 0.6 * math.sin(math.pi * u + 0.5 * sway) * (1 - abs(v) * 0.3)
                out.append((u * 0.98, h * 0.8))
            else:
                a, r = math.pi * u, abs(v) ** 0.8
                w = 1 + 0.35 * amp * math.cos(f * a + TAU * p + sway)
                out.append((r * w * math.cos(a) * 0.95, r * math.sin(a) * 0.6 + 0.55 * lean * ((1 - r) ** 1.5 - 0.3)))
        return out

    c, s = math.cos(tilt), math.sin(tilt)
    doc = Doc(W, H, bg)
    doc.layer("Lines")
    from .core import polyline
    L = [line(i) for i in range(n)]
    for k, ink in ((-1, inks[0]), (1, inks[2]), (0.45, inks[1]), (None, "#FFFFFF")):
        for q in L:
            pts = []
            for u, v in q:
                g = split * (0.35 + 0.65 * (u * u + v * v)) * (k or 0)        # further apart towards the edge
                pts.append((W / 2 + (u * c - v * s) * R + g, H / 2 + (u * s + v * c) * R + g * 0.45))
            doc.add("Lines", Shape(polyline(pts), stroke=ink, width=wide * (0.6 if k is None else 1.0)))
    nm = {"ball": "Sphere", "shell": "Spiral Shell", "ring": "Torus Ring", "saddle": "Warped Sheet", "pod": "Pod"}[body]
    title = f"Chromatic Aberration {nm} Made of Bent Lines, Split RGB Glitch Colors, Futuristic Wireframe Shape on Black, Trippy Techno Abstract"
    return doc, _say("chroma_orbs", f"Split Color Line {nm}", title, [f"RGB Split {nm}", "Chromatic Line Shape", "Glitch Wireframe Orb"], "A body made of bent lines whose colours have come apart.",
                     ["chromatic aberration", "rgb", "glitch", "wireframe", "line art", "sphere", "techno", "futuristic", "cyber", nm.lower()], list(inks), bg)


def drop_flame(rng, W, H, pal=None):
    name, cols = _acid(rng)
    X, Y, back = _grid(W, H, 260)
    up = rng.choice([1, 1, -1])
    y = Y * up + rng.uniform(-0.05, 0.3)
    f, p = [rng.uniform(1.5, 4.0) for _ in range(4)], [rng.random() for _ in range(4)]
    x = np.sqrt(X * X + 0.0012)
    curl = rng.uniform(0.0, 0.3)
    x = x + curl * np.sin(f[0] * y + TAU * p[0] + 0.7 * _sway(1, p[0])) * np.clip(x, 0, 1)
    r = np.hypot(x, y)
    a = np.arctan2(x, -y)                                                     # 0 at the tip, pi at the round end
    sharp = rng.uniform(0.35, 0.75)
    D = r * (1 + sharp * np.exp(-(a / rng.uniform(0.35, 0.6)) ** 2) * -1 * np.clip(1.2 - r * 0.4, 0, 1) + 0.18 * np.cos(a))
    waves = rng.choice([0, 6, 8, 10, 14])
    D = D + rng.uniform(0.02, 0.07) * np.cos(waves * a + _sway(1, p[1])) * np.clip(r - 0.25, 0, 1.2) if waves else D
    F = np.log(np.maximum(D, 0.02) + 0.1) * rng.uniform(4.5, 8.0) * math.sqrt(params.get().density) + 0.35 * np.sin(f[2] * y * 2 + TAU * p[2]) * np.clip(r, 0, 1)
    F = -F + _shift(cols)
    doc = Doc(W, H, cols[0])
    doc.layer("Drops")
    _bands(doc, "Drops", F, back, cols)
    title = f"{name} Flame Drop in Nested Color Bands, Psychedelic Teardrop Aura, Mirrored Sixties Poster Art, Glowing Spiritual Abstract Background"
    return doc, _say("drop_flame", "Nested Flame Drops", title, [f"{name} Flame Drop", "Psychedelic Teardrop", "Nested Aura Bands"], "Drops inside drops that flare out to the edge of the page.",
                     ["flame", "drop", "teardrop", "aura", "sixties", "poster", "spiritual", "nested", "glow", name.lower()], cols, cols[0])


def ray_lattice(rng, W, H, pal=None):
    name, cols = _acid(rng, two=0.45)
    X, Y, back = _grid(W, H, 420)
    d = 2 / rng.choice([1.5, 2, 2, 3]) / math.sqrt(params.get().density)
    rays = rng.choice([8, 10, 12, 16])
    shape = _pick("trip_poles", rng.choice(["square", "square", "rows"]))
    nx, ny = int(W / min(W, H) / d) + 3, int(H / min(W, H) / d) + 3
    A = np.zeros_like(X)
    dist = np.full_like(X, 9.0)
    for j in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            x0, y0 = (i + (0.5 if shape == "rows" and j % 2 else 0.0)) * d, j * d * (0.87 if shape == "rows" else 1.0)
            sign = 1 if ((i + j) % 2 if shape == "square" else j % 2) == 0 else -1
            A += sign * np.arctan2(Y - y0, X - x0)
            dist = np.minimum(dist, np.hypot(X - x0, Y - y0))
    turn = (anim.t() or 0.0) * anim.way() * TAU
    S = np.cos(rays * A + turn) * np.clip(dist / (d * 0.10), 0.3, 1)
    two = len(cols) < 3
    dark, light = (cols[0], cols[1]) if two else (INK, "#FFF8EA")
    if two and luminance(dark) > luminance(light):
        dark, light = light, dark
    doc = Doc(W, H, light)
    doc.layer("Rays")
    if not two or rng.random() < 0.6:                                         # colour beside every ray
        for sh, c in ((0.75, cols[1 % len(cols)] if not two else "#FF3B30"), (0.4, cols[3 % len(cols)] if not two else "#2B5BFF")):
            q = _path(_over(np.cos(rays * A + turn + sh) * np.clip(dist / (d * 0.10), 0.3, 1), 0.0), back)
            if q is not None:
                doc.add("Rays", Shape(q, evenodd=True, fill=c))
    q = _path(_over(S, 0.08), back)
    if q is not None:
        doc.add("Rays", Shape(q, evenodd=True, fill=dark))
    m = min(W, H)
    for j in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            x0, y0 = (i + (0.5 if shape == "rows" and j % 2 else 0.0)) * d, j * d * (0.87 if shape == "rows" else 1.0)
            x, y, r = W / 2 + x0 * m / 2, H / 2 + y0 * m / 2, d * m / 2 * 0.085
            if -r < x < W + r and -r < y < H + r:
                doc.add("Rays", Shape(circle(x, y, r), fill=dark))
                doc.add("Rays", Shape(circle(x, y, r * 0.5), fill=light if two else cols[(i + j) % len(cols)]))
    title = f"{'Black and White' if two else name} Op Art Rays Bending Between Points, Magnetic Starburst Lattice, Hypnotic Optical Illusion Pattern, Trippy Retro Background"
    return doc, _say("ray_lattice", "Rays Between Poles", title, ["Bending Starburst Pattern", "Magnetic Op Art Rays", "Hypnotic Ray Lattice"], "Rays that bend from one pole to the next.",
                     ["op art", "rays", "starburst", "optical illusion", "magnetic", "lattice", "hypnotic", "pattern", "black and white" if two else name.lower()], cols, light)


# ---------------------------------------------------------------- crisp shapes: eyes and hearts
def _ring_of(P, d, rounded=True):
    """The outline P (page measures) moved outwards by d (inwards when negative)."""
    import pyclipper as pc
    from .geoart5 import _off
    return _off(P, d, pc.JT_ROUND if rounded else pc.JT_MITER)


def _cut(A, B, keep=True):
    from .geoart import AND, SUB, _clip
    return _clip(A, B, AND if keep else SUB) if A and B else ([] if keep else A)


def _poly(pts):
    from .overprint import _polys
    return _polys([pts])


def _join(A, B):
    from .geoart20 import _merge
    import pyclipper as pc
    return _merge([r if pc.Orientation(r) else r[::-1] for r in A + B])


def _lay(doc, layer, P, c):
    from .overprint import _to_path
    if P:
        doc.add(layer, Shape(_to_path(P), evenodd=True, fill=c))


def _spike(x, y, a, L, w, bend=0.0, n=10):
    """A tapering stroke from (x, y) along the angle a: a lash, a ray, a fibre."""
    A, B = [], []
    for i in range(n + 1):
        t = i / n
        q = w / 2 * (1 - t) ** 0.8
        A.append((x - math.sin(a) * q, y + math.cos(a) * q))
        B.append((x + math.sin(a) * q, y - math.cos(a) * q))
        x, y, a = x + math.cos(a) * L / n, y + math.sin(a) * L / n, a + bend / n
    return A + B[::-1]


def _eye(doc, layer, rng, cx, cy, w, cols, look, drip=False, open_=0.0, under=None):
    """One eye, 2w wide: lid, lashes, white with shadow, and an iris with many fibres."""
    cream = "#FFF6E6"
    hu, hl = w * (0.60 + open_), w * (0.37 + open_ * 0.6)
    ts = [i / 40 * 2 - 1 for i in range(41)]
    up = lambda t, h: -h * (1 - abs(t) ** 2.3) ** 0.82 if abs(t) < 1 else 0.0
    lo = lambda t, h: h * (1 - abs(t) ** 2.0) ** 0.9 if abs(t) < 1 else 0.0
    lens = lambda a, b, k=1.0: [(cx + t * w * k, cy + up(t, a)) for t in ts] + [(cx + t * w * k, cy + lo(t, b)) for t in ts[::-1]]
    E = _poly(lens(hu, hl))
    lid, lid2, warm = cols[1 % len(cols)], cols[2 % len(cols)], cols[3 % len(cols)]
    # lashes behind the lid
    for z in (-1, 1):
        for i in range(8):
            t = (0.06 + 0.88 * i / 7) * z
            a = -math.pi / 2 + t * 0.95
            _lay(doc, layer, _poly(_spike(cx + t * w * 0.99, cy + up(t, hu * 1.42) * 0.97, a, w * (0.34 - 0.06 * abs(t)), w * 0.075, 0.55 * z)), INK)
            if i % 2 == 0:
                u = (0.12 + 0.72 * i / 7) * z
                _lay(doc, layer, _poly(_spike(cx + u * w * 0.98, cy + lo(u, hl * 1.13), math.pi / 2 - u * 0.9, w * 0.17, w * 0.05, -0.5 * z)), INK)
    if drip:                                                                  # colour runs out of the eye
        run = [c for c in cols if c != under and luminance(c) > 0.03]
        for i, t in enumerate((-0.66, -0.42, -0.16, 0.12, 0.38, 0.62)):
            L = w * (0.32 + 0.55 * abs(math.sin(i * 2.4 + 1))) * (1 + 0.12 * anim.wave(1, i / 6) if anim.t() is not None else 1)
            q, x, y = w * (0.055 + 0.025 * (i % 3)), cx + t * w, cy + lo(t, hl) * 0.96
            body = [(x - q * 1.6, y), (x - q, y + q * 1.6)] + [(x - q * 1.12 * math.cos(b), y + L + q * 1.35 * math.sin(b)) for b in (math.pi * g / 14 for g in range(15))] + [(x + q, y + q * 1.6), (x + q * 1.6, y)]
            _lay(doc, layer, _ring_of(_poly(body), w * 0.018), INK)
            _lay(doc, layer, _poly(body), run[i % len(run)])
            _lay(doc, layer, _poly([(x - q * 0.45 + q * 0.16 * math.cos(b), y + L * 0.72 + L * 0.2 * math.sin(b)) for b in (TAU * g / 18 for g in range(18))]), "#FFFFFF")
    # the lid with its fold, then the outline
    _lay(doc, layer, _ring_of(_poly(lens(hu * 1.42, hl * 1.07, 1.04)), w * 0.028), INK)
    _lay(doc, layer, _poly(lens(hu * 1.42, hl * 1.07, 1.04)), lid)
    _lay(doc, layer, _poly(lens(hu * 1.27, hl * 0.9, 1.02)), lid2)
    _lay(doc, layer, _ring_of(E, w * 0.04), INK)
    _lay(doc, layer, E, cream)
    for z in (-1, 1):                                                         # warm corners
        _lay(doc, layer, _cut(_poly([(cx + z * w * 1.0 + w * 0.26 * math.cos(b), cy + w * 0.24 * math.sin(b)) for b in (TAU * g / 30 for g in range(30))]), E), mix(warm, cream, 0.35))
    # the iris
    R, ix, iy = w * (0.46 + open_ * 0.5), cx + look[0] * w * 0.3, cy - w * 0.055 + look[1] * w * 0.12
    disc = lambda r, n=72: [(ix + r * math.cos(TAU * g / n), iy + r * math.sin(TAU * g / n)) for g in range(n)]
    put = lambda pts, c: _lay(doc, layer, _cut(_poly(pts), E), c)
    turn = (anim.t() or 0.0) * anim.way()
    k = rng.choice([22, 26, 32])
    c1, c2, c3, c4 = (cols[(q + 2) % len(cols)] for q in range(4))
    put(disc(R * 1.07), INK)
    put(disc(R), c1)

    def fibres(r0, r1, n, wide, c, off=0.0, wave=0.0):
        """A star whose points run from r0 to r1."""
        pts = []
        for g in range(n):
            a = TAU * (g + off) / n + 2 * TAU / n * turn
            q = r1 * (1 + wave * (0.5 if g % 2 else -0.5))
            for u, v in ((-0.5 * wide, r0), (-0.16 * wide, r0 + (q - r0) * 0.55), (0, q), (0.16 * wide, r0 + (q - r0) * 0.55), (0.5 * wide, r0)):
                pts.append((ix + v * math.cos(a + u * TAU / n), iy + v * math.sin(a + u * TAU / n)))
        put(pts, c)
    fibres(R * 0.97, R * 0.55, k, 0.9, mix(c1, INK, 0.45))
    fibres(R * 0.5, R * 0.93, k, 0.95, c2, 0.5, 0.22)
    fibres(R * 0.45, R * 0.76, k, 0.95, c3, 0.0, 0.2)
    fibres(R * 0.4, R * 0.60, k // 2, 0.95, c4, 0.25)
    put(disc(R * 0.42), INK)
    for g in range(k // 2):                                                   # beads round the rim
        a = TAU * (g + 0.5) / (k // 2) - TAU / (k // 2) * turn
        put([(ix + R * 0.92 * math.cos(a) + R * 0.032 * math.cos(b), iy + R * 0.92 * math.sin(a) + R * 0.032 * math.sin(b)) for b in (TAU * q / 12 for q in range(12))], cream)
    # the shadow the lid throws, and the lights
    shade = _cut(E, _poly([(x, y + w * 0.10) for x, y in lens(hu, hl * 1.6)]), False)
    _lay(doc, layer, shade, mix(INK, lid, 0.25))
    put([(ix - R * 0.30 + R * 0.19 * math.cos(b) * (1 + 0.15 * math.sin(b)), iy - R * 0.30 + R * 0.145 * math.sin(b)) for b in (TAU * g / 30 for g in range(30))], "#FFFFFF")
    put([(ix + R * 0.25 + R * 0.07 * math.cos(b), iy + R * 0.27 + R * 0.07 * math.sin(b)) for b in (TAU * g / 20 for g in range(20))], "#FFFFFF")


def eye_trip(rng, W, H, pal=None):
    name, cols = _acid(rng)
    m = min(W, H)
    how = _pick("trip_eye", rng.choice(["rays", "rays", "drip", "drip", "many"]))
    look = (0.6 * _sway(1, 0.1), 0.3 * _sway(2, 0.2))
    n, rings, w = rng.choice([24, 32, 40]), rng.choice([2, 2, 3]), m * rng.uniform(0.42, 0.48)
    turn = (anim.t() or 0.0) * anim.way()
    doc = Doc(W, H, cols[0])
    doc.layer("Ground")
    doc.layer("Eyes")
    if how == "drip":
        w *= 0.84
    w = min(w, W * 0.325)
    cx, cy = W / 2, H / 2 + w * (-0.10 if how == "drip" else 0.2)
    far = math.hypot(W, H) * 1.4
    if how != "many":                                                         # rays that change colour from ring to ring
        L = [w * 1.15 * (far / (w * 1.15)) ** (q / rings) for q in range(rings + 1)]
        for q in range(rings, 0, -1):
            for g in range(n):
                a0, a1 = TAU * (g + turn * 2) / n, TAU * (g + 1 + turn * 2) / n
                mid = (a0 + a1) / 2
                c = cols[(q + (0 if g % 2 else len(cols) // 2)) % len(cols)]
                r = L[q]
                T = [(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0)), (cx + r * 1.14 * math.cos(mid), cy + r * 1.14 * math.sin(mid)), (cx + r * math.cos(a1), cy + r * math.sin(a1))]
                _lay(doc, "Ground", _cut(_poly(T), _poly([(-9, -9), (W + 9, -9), (W + 9, H + 9), (-9, H + 9)])), c)
        halo = [(cx + w * 1.42 * math.cos(b) * (1 + 0.05 * math.cos(16 * b)), cy + w * (0.02 if how == "drip" else -0.20) + w * (1.12 if how == "drip" else 0.90) * math.sin(b) * (1 + 0.05 * math.cos(16 * b))) for b in (TAU * g / 640 for g in range(640))]
        for d, c in ((0.10, INK), (0.07, cols[0]), (0.0, INK), (-0.03, cols[4 % len(cols)])):
            _lay(doc, "Ground", _ring_of(_poly(halo), w * d), c)
        _eye(doc, "Eyes", rng, cx, cy, w, cols, look, how == "drip", under=cols[4 % len(cols)])
    else:
        across = max(2, round(W / m * rng.choice([2, 3]) * math.sqrt(params.get().density)))
        d = W / across
        v = d * 0.74
        rows = int(H / v) + 2
        doc.background = mix(cols[0], INK, 0.25)
        for j in range(-1, rows + 1):
            for i in range(-1, across + 1):
                x, y = (i + (1.0 if j % 2 else 0.5)) * d, (j + 0.5) * v + (H - rows * v) / 2
                r = (i * 2 + j * 3) % len(cols)
                C = [c for c in cols[r:] + cols[:r] if luminance(c) > 0.03]
                C = C if len(C) > 2 else C + [mix(C[0], INK, 0.5)]
                for q in range(5, 0, -1):
                    e = 0.40 + 0.075 * q
                    _lay(doc, "Ground", _cut(_poly([(x + d * e * math.cos(b), y + d * e * 0.80 * math.sin(b)) for b in (TAU * g / 60 for g in range(60))]), _poly([(-9, -9), (W + 9, -9), (W + 9, H + 9), (-9, H + 9)])), INK if q == 5 else C[q % len(C)])
        for j in range(-1, rows + 1):
            for i in range(-1, across + 1):
                x, y = (i + (1.0 if j % 2 else 0.5)) * d, (j + 0.5) * v + (H - rows * v) / 2
                r = (i * 2 + j * 3) % len(cols)
                gaze = random.Random(i * 31 + j * 7 + len(name))
                _eye(doc, "Eyes", gaze, x, y, d * 0.34, cols[r:] + cols[:r], (gaze.uniform(-0.7, 0.7) + look[0], gaze.uniform(-0.4, 0.4) + look[1]), False)
    kind = {"rays": "Eye in a Sunburst", "drip": "Eye Dripping Color", "many": "Eyes Pattern"}[how]
    title = f"{name} Psychedelic {kind}, All Seeing Third Eye With Lashes and Kaleidoscope Iris, Trippy Sixties Poster Art, Mystic Pop Art Background"
    return doc, _say("eye_trip", f"Psychedelic {kind}", title, [f"{name} Third Eye", "Kaleidoscope Iris Eye", "Trippy Eye Poster"], "An eye with lashes and a kaleidoscope for an iris.",
                     ["eye", "third eye", "lashes", "iris", "mystic", "sixties", "poster", "surreal", "pop art", name.lower()], cols, cols[0])


def hex_maze(rng, W, H, pal=None):
    name, cols = _acid(rng, two=0.12)
    dark = _pick("rad_back", "dark" if rng.random() < 0.75 else "light") == "dark"
    bg = INK if dark else "#F8F4EA"
    m = min(W, H)
    many = rng.random() < 0.6
    sides = int(_pick("trip_sides", rng.choice(["6", "6", "6", "4", "8"])))
    if many:
        k = max(1, round(rng.choice([1.5, 2, 3]) * math.sqrt(params.get().density)))
        R = m / k / 2 * (1.0 if sides != 6 else 1.06)
    else:
        R = m * 0.47
    rings, duty, air = rng.choice([4, 5, 6] if many else [6, 8, 10]), rng.uniform(0.76, 0.93), rng.uniform(0.74, 0.92)
    slip, along, twist = rng.choice([1, 2, 3]), rng.choice([1, 1, 2]), rng.choice([0, 0, rng.uniform(-0.4, 0.4)])
    if sides == 6:
        a0, dx, dy = math.pi / 6, R * math.sqrt(3), R * 1.5
    elif sides == 4:
        a0, dx, dy = math.pi / 4, R * math.sqrt(2), R * math.sqrt(2)
    else:
        a0, dx, dy = math.pi / 8, R * 2 * math.cos(math.pi / 8), R * 2 * math.cos(math.pi / 8)
    P = [(W / 2, H / 2, 0, 0)]
    if many:
        P = [(W / 2 + (i + (0.5 if sides == 6 and j % 2 else 0)) * dx, H / 2 + j * dy, i, j) for j in range(-int(H / dy / 2) - 1, int(H / dy / 2) + 2) for i in range(-int(W / dx / 2) - 2, int(W / dx / 2) + 2)]
    run = (anim.t() or 0.0) * anim.way()
    doc = Doc(W, H, bg)
    doc.layer("Blocks")
    for x, y, i, j in P:
        for q in range(rings):
            r1, r0 = R * 0.96 * (1 - q / rings), R * 0.96 * (1 - (q + air) / rings)
            bits = max(1, round((rings - q) * 0.5)) * along
            tw = a0 + twist * q / rings + 0.25 * _sway(1, 0.0) * q / rings * (1 if (i + j) % 2 else -1)
            for e in range(sides):
                b0, b1 = tw + TAU * e / sides, tw + TAU * (e + 1) / sides
                for g in range(bits):
                    mid, half = (g + 0.5) / bits, 0.5 / bits * duty
                    def at(r, t):
                        return x + r * (math.cos(b0) * (1 - t) + math.cos(b1) * t), y + r * (math.sin(b0) * (1 - t) + math.sin(b1) * t)
                    T = [at(r1, mid - half), at(r1, mid + half), at(r0, mid + half), at(r0, mid - half)]
                    if max(p[0] for p in T) < 0 or min(p[0] for p in T) > W or max(p[1] for p in T) < 0 or min(p[1] for p in T) > H:
                        continue
                    c = (q * slip + g + e * (bits % 2) + i + 2 * j) / len(cols) + run
                    c = (c % 1.0) * len(cols)
                    doc.add("Blocks", Shape(polygon(T), fill=mix(cols[int(c) % len(cols)], cols[(int(c) + 1) % len(cols)], max(0.0, (c % 1.0) * 4 - 3) if anim.t() is not None else 0.0)))
    nm = {6: "Hexagon", 4: "Square", 8: "Octagon"}[sides]
    title = f"{name} {nm} Maze of Colored Blocks, Nested Geometric Rings, Trippy Retro Arcade {'Pattern' if many else 'Emblem'} on {'Black' if dark else 'White'}, Op Art Abstract"
    return doc, _say("hex_maze", f"{nm} Block Maze", title, [f"{name} {nm} Maze", "Nested Block Rings", "Retro Arcade Geometry"], "Shapes inside shapes, cut into blocks of colour.",
                     [nm.lower(), "maze", "blocks", "nested", "geometric", "arcade", "pattern", "op art", "retro", name.lower()], cols, bg)


def moire_bloom(rng, W, H, pal=None):
    name, cols = _acid(rng, two=0.2)
    X, Y, back = _grid(W, H, 440)
    n = rng.choice([12, 16, 20, 24])
    wind, bow = rng.uniform(2.0, 6.5), rng.uniform(-1.2, 1.2)
    how = _pick("trip_cross", rng.choice(["spiral", "spiral", "rings", "shifted"]))
    turn = (anim.t() or 0.0) * anim.way() * TAU
    R, A = np.hypot(X, Y), np.arctan2(Y, X)
    if how == "spiral":
        F = np.cos(n * A + wind * R * 2.4 + bow * R * R * 3 + turn) * np.cos(n * A - wind * R * 2.4 - turn)
    elif how == "rings":
        F = np.cos(n * A + bow * R * 4 + turn) * np.cos((8 + wind) * np.sqrt(R + 0.02) * 3.0 - turn)
    else:
        e = rng.uniform(0.06, 0.16)
        k = 14 + wind * 3
        F = np.cos(k * np.hypot(X - e, Y) + turn) * np.cos(k * np.hypot(X + e, Y) + turn)
    F = F - {"spiral": 0.16, "rings": 0.0, "shifted": 0.24}[how]
    two = len(cols) < 3
    dark, light = (INK, "#F6F2E8") if two else (rng.choice([INK, "#160A33", "#1B0620"]), None)
    doc = Doc(W, H, light or cols[0])
    doc.layer("Bloom")
    if light is None:                                                         # rings of colour that shine through between the dark parts
        w = rng.uniform(2.0, 4.5)
        G = -R * w + 0.35 * np.cos(rng.choice([6, 8, 12]) * A) * np.clip(R, 0, 1) + _shift(cols)
        _bands(doc, "Bloom", G, back, cols)
    q = _path(_over(F, 0.0), back)
    if q is not None:
        doc.add("Bloom", Shape(q, evenodd=True, fill=dark))
    title = f"{'Black and White' if two else name} Moire Flower of Crossing Rays, Hypnotic Op Art Vortex, Psychedelic Optical Illusion, Trippy Mandala Background"
    return doc, _say("moire_bloom", "Moire Ray Flower", title, ["Hypnotic Moire Flower", "Op Art Vortex", "Trippy Crossing Rays"], "Two fans of rays that cross and leave a flower between them.",
                     ["moire", "op art", "optical illusion", "vortex", "mandala", "hypnotic", "rays", "spiral", "black and white" if two else name.lower()], cols, dark)


def _hearts(cx, cy, r, n=120, twist=0.0):
    """A full, even heart about 2r wide."""
    from .radiant import _heart
    return [(cx + u * r, cy + v * r) for u, v in (_heart(TAU * i / n + twist) for i in range(n))]


def love_trip(rng, W, H, pal=None):
    table = dict(VALENTINE, Acid=ACID["Acid"], Bubblegum=ACID["Bubblegum"], Blacklight=ACID["Blacklight"], Seventies=ACID["Seventies"])
    name, cols = _acid(rng, table)
    m, n = min(W, H), len(cols)
    how = _pick("trip_love", rng.choice(["echo", "vortex", "vortex", "drip", "drip"]))
    t = (anim.t() or 0.0) * anim.way()
    page = _poly([(-9, -9), (W + 9, -9), (W + 9, H + 9), (-9, H + 9)])
    doc = Doc(W, H, cols[0])
    doc.layer("Bands")
    cx, cy = W / 2, H * (0.5 if how != "drip" else 0.43)
    dark = min(cols, key=luminance)
    dark = dark if luminance(dark) < 0.12 else "#2A0618"
    if how == "vortex":                                                       # a checkerboard drawn into a heart
        rings, sect = rng.choice([10, 13, 16]), 2 * rng.choice([9, 11, 13, 16])
        r1, r0 = math.hypot(W, H) * 1.6, m * 0.05
        grow = (r1 / r0) ** (1 / rings)
        from .radiant import _heart
        fine = [_heart(TAU * (i / 1440 + 0.75)) for i in range(1441)]
        S = [0.0]
        for u, v in zip(fine, fine[1:]):
            S.append(S[-1] + math.hypot(v[0] - u[0], v[1] - u[1]))
        S = np.array(S) / S[-1]
        at = lambda f: fine[int(np.abs(S - f % 1.0).argmin())]
        edge = [[at((g - 0.5 + f / 12) / sect) for f in range(13)] for g in range(sect)]     # squares of even width, one of them across the notch
        run = (t * 2) % 2                                                     # two rings on, and the squares are the same again
        warm = [c for c in cols if 0.07 < luminance(c) < 0.5 and c != dark]
        accent = rng.choice(warm) if warm and rng.random() < 0.75 else dark
        doc.background = "#FFF6F0"
        for q in range(-2, rings + 1):
            a, b = r0 * grow ** (q + run), r0 * grow ** (q + 1 + run)
            for g in range(q % 2, sect, 2):
                T = _cut(_poly([(cx + u * b, cy + v * b) for u, v in edge[g]] + [(cx + u * a, cy + v * a) for u, v in edge[g][::-1]]), page)
                _lay(doc, "Bands", T, accent if q % 2 else dark)
        r = r0 * grow ** max(1, round(math.log(2.2) / math.log(grow))) / 1.16
        for d, c in ((1.16, dark), (1.0, cols[1 % n]), (0.70, cols[2 % n]), (0.42, cols[3 % n])):
            _lay(doc, "Bands", _poly(_hearts(cx, cy, r * d)), c)
    else:
        base = m * (0.2 if how == "echo" else 0.37)
        band = m * rng.choice([0.075, 0.09, 0.11])
        shift = t * n
        top = int(math.hypot(W, H) * 0.62 / band) + 1
        if how == "echo":
            bead = rng.choice(["hearts", "dots", "none"])
            for k in range(top * 2, -int(base / band) - 1, -1):               # every band ends in a true heart
                d = base + (k + shift % 1) * band
                if d < band * 0.25:
                    continue
                idx = (k - math.floor(shift)) % n
                _lay(doc, "Bands", _cut(_poly(_hearts(cx, cy, d)), page), cols[idx])
                if bead != "none" and k >= 0 and idx in (0, n // 2):          # some bands carry a chain
                    line = _ring_of(_poly(_hearts(cx, cy, d)), -band * 0.42)
                    if line:
                        from .overprint import SC
                        R = max(line, key=len)
                        pts = [(u / SC, v / SC) for u, v in R]
                        S = [0.0]
                        for u, v in zip(pts, pts[1:] + pts[:1]):
                            S.append(S[-1] + math.hypot(v[0] - u[0], v[1] - u[1]))
                        many, g = max(8, 2 * round(S[-1] / (band * 0.8) / 2)), 0
                        c = "#FFFFFF" if luminance(cols[idx]) < 0.55 else dark
                        for h in range(many):
                            at = S[-1] * (h + 0.5) / many
                            while g < len(pts) - 1 and S[g + 1] < at:
                                g += 1
                            u, v = pts[g], pts[(g + 1) % len(pts)]
                            f = (at - S[g]) / max(1e-6, S[g + 1] - S[g])
                            x, y = u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f
                            if -band < x < W + band and -band < y < H + band and (abs(x - cx) > band * 0.6 or y > cy):
                                doc.add("Bands", Shape(circle(x, y, band * 0.13) if bead == "dots" else polygon(_hearts(x, y, band * 0.2, 28)), fill=c))
        else:                                                                 # a glossy heart that melts in layers over rays
            rays = 2 * rng.choice([12, 16, 20])
            far = math.hypot(W, H)
            for g in range(rays):
                a0, a1 = TAU * (g + 2 * t) / rays, TAU * (g + 1 + 2 * t) / rays
                _lay(doc, "Bands", _cut(_poly([(cx, cy), (cx + far * math.cos(a0), cy + far * math.sin(a0)), (cx + far * math.cos(a1), cy + far * math.sin(a1))]), page), cols[0] if g % 2 else mix(cols[0], cols[1 % n], 0.55))
            layers = [c for c in cols[1:] if c != dark][:4]
            runs = (((-0.72, 0.16), (-0.42, 0.46), (-0.12, 0.26), (0.2, 0.62), (0.5, 0.3), (0.76, 0.2)), ((-0.5, 0.24), (-0.08, 0.40), (0.34, 0.20), (0.62, 0.13)), ((-0.36, 0.13), (0.12, 0.26), (0.5, 0.10)), ((-0.1, 0.14),))
            flip = rng.choice([-1, 1])
            for q, c in enumerate(layers):
                size = base * (1.0, 0.78, 0.55, 0.32)[q]
                h = _hearts(cx, cy - base * 0.035 * q, size)
                P = _poly(h)
                for g, (f, long) in enumerate(runs[q]):                       # a few heavy runs of paint from the lower edge
                    x = cx + f * flip * size
                    y = max([v for u, v in h if abs(u - x) < size * 0.08] or [cy])
                    wide = size * (0.085 if g % 2 else 0.065) * (1 + 0.25 * q)
                    long = base * long * (1 + 0.16 * anim.wave(1, (g * 0.37 + q * 0.21) % 1) if anim.t() is not None else 1)
                    y0 = y - size * 0.22
                    P = _join(P, _poly([(x - wide, y0)] + [(x - wide * 1.1 * math.cos(b), y + long + wide * 1.3 * math.sin(b)) for b in (math.pi * z / 14 for z in range(15))] + [(x + wide, y0)]))
                soft = size * 0.05
                P = _ring_of(_ring_of(P, soft), -soft)                        # round where the paint leaves the edge
                _lay(doc, "Bands", _ring_of(P, m * 0.009), dark)
                _lay(doc, "Bands", P, c)
            for x, y, a, b, r in ((-0.56, -0.44, 0.17, 0.075, -0.75), (-0.76, -0.17, 0.05, 0.035, -1.2)):
                pts = [(cx + base * (x + a * math.cos(z) * math.cos(r) - b * math.sin(z) * math.sin(r)), cy + base * (y + a * math.cos(z) * math.sin(r) + b * math.sin(z) * math.cos(r))) for z in (TAU * g / 40 for g in range(40))]
                _lay(doc, "Bands", _poly(pts), "#FFFFFF")
    kind = {"echo": "Heart With Echoing Bands", "vortex": "Heart Checkerboard Vortex", "drip": "Melting Heart With Dripping Paint"}[how]
    title = f"{name} Psychedelic {kind}, Trippy Pop Art Love Poster, Groovy Sixties Valentine, Bold Retro Heart Background"
    return doc, _say("love_trip", f"Psychedelic {kind}", title, [f"{name} Trippy Heart", "Groovy Heart Poster", kind], "A bold heart in echoing bands, a checkered vortex or dripping paint.",
                     LOVE_TAGS + ["groovy", "sixties", "retro", "pop art", {"echo": "bands", "vortex": "checkerboard", "drip": "dripping"}[how]], cols, cols[0])


STYLES = {"mirror_melt": "Mirrored melting bands (trippy blots)", "liquid_disc": "Marbled liquid disc", "glow_cells": "Grid of glowing cells", "chroma_orbs": "Split color line shapes (RGB)",
          "drop_flame": "Nested flame drops", "ray_lattice": "Rays bending between poles", "eye_trip": "Psychedelic eyes (sunburst, dripping, many)", "hex_maze": "Maze of nested color blocks", "moire_bloom": "Moire flower of crossing rays"}
GENERATORS = {k: globals()[k] for k in STYLES}
LOVE_S = {"love_trip": "Psychedelic hearts (bands, vortex, melting)"}
LOVE_G = {"love_trip": love_trip}

_BACK = ("rad_back", "Ground", {"auto": "Random", "dark": "Dark", "light": "Light"})
OPTIONS = (
    (("mirror_melt",), [("trip_fold", "Mirrored", {"auto": "Random", "2": "Left and right", "4": "Four times", "6": "Six times", "8": "Eight times"})]),
    (("liquid_disc",), [("trip_split", "Edges", {"auto": "Random", "clean": "Clean", "split": "Split colors"}), _BACK]),
    (("glow_cells",), [("trip_cells", "Cells", {"auto": "Random", "square": "Squares", "diamond": "Diamonds", "weave": "Woven", "hex": "Honeycomb"})]),
    (("chroma_orbs",), [("trip_body", "Shape", {"auto": "Random", "ball": "Sphere", "shell": "Spiral shell", "ring": "Ring", "saddle": "Bent sheet", "pod": "Pod"})]),
    (("ray_lattice",), [("trip_poles", "Poles", {"auto": "Random", "square": "In squares", "rows": "In rows"})]),
    (("hex_maze",), [("trip_sides", "Shape", {"auto": "Random", "4": "Squares", "6": "Hexagons", "8": "Octagons"}), _BACK]),
    (("moire_bloom",), [("trip_cross", "Crossing", {"auto": "Random", "spiral": "Two spirals", "rings": "Rays and rings", "shifted": "Shifted circles"})]),
    (("love_trip",), [("trip_love", "Hearts", {"auto": "Random", "echo": "Echoing bands", "vortex": "Checkered vortex", "drip": "Melting"})]),
    (("eye_trip",), [("trip_eye", "Eyes", {"auto": "Random", "rays": "In a sunburst", "drip": "Dripping", "many": "Many"})]),
)
