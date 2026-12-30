"""Psychedelic bands (general constructions, not copies of any work). A field is worked out over the page and cut into bands;
the bands lie on top of one another as smooth shapes, so there are no gaps between them.
  mirror_melt - melting bands folded in a mirror, two to eight times: ink blots, masks and flowers that nobody drew
  liquid_disc - marbled stripes stirred inside a disc, with split colour edges
  glow_cells  - a net of glowing cells that change from circles to squares over the page
  chroma_orbs - bodies made of bent lines whose colours have come apart
  drop_flame  - drops inside drops that flare out to the edge of the page
  ray_lattice - rays that bend from one pole to the next
  eye_trip    - an eye whose lids echo outwards in bands
  hex_maze    - hexagons inside hexagons, cut into blocks of colour
  moire_bloom - two fans of rays that cross and leave a flower between them
  love_trip   - hearts echoing in melting bands (Valentine's Day)
In videos the bands run on and the field sways; every movement comes back to where it began."""
import math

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


def _over(F, level):
    """The rings round everything higher than level: [[(column, row)]]."""
    F = np.pad(F, 1, constant_values=level - 1e-3)
    B = F > level
    C = B[:-1, :-1] * 1 + B[:-1, 1:] * 2 + B[1:, 1:] * 4 + B[1:, :-1] * 8
    J, I = np.nonzero((C > 0) & (C < 15))
    if not len(J):
        return []
    G = F.tolist()
    nxt, at = {}, {}

    def cross(side, j, i):
        if side == 0 or side == 2:
            j += side == 2
            key = (0, j, i)
            if key not in at:
                a, b = G[j][i], G[j][i + 1]
                at[key] = (i + (level - a) / (b - a) - 1, j - 1)
        else:
            i += side == 1
            key = (1, j, i)
            if key not in at:
                a, b = G[j][i], G[j + 1][i]
                at[key] = (i - 1, j + (level - a) / (b - a) - 1)
        return key
    for j, i, c in zip(J.tolist(), I.tolist(), C[J, I].tolist()):
        for a, b in _TURN[c]:
            nxt[cross(a, j, i)] = cross(b, j, i)
    rings = []
    while nxt:
        k, _v = next(iter(nxt.items()))
        ring = []
        while k in nxt:
            ring.append(at[k])
            k = nxt.pop(k)
        if len(ring) > 3:
            rings.append(ring)
    return rings


def _path(rings, back):
    """The rings as smooth curves on the page."""
    x0, y0, s = back
    p = Path()
    done = False
    for r in rings:
        q = [r[0]]
        for a in r[1:]:
            if abs(a[0] - q[-1][0]) + abs(a[1] - q[-1][1]) > 0.9:
                q.append(a)
        if len(q) < 4:
            continue
        q = [(x0 + u * s, y0 + v * s) for u, v in q]
        n = len(q)
        p.M(*q[0])
        for i in range(n):
            a, b, c, d = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
            p.C(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1])
        p.Z()
        done = True
    return p if done else None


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


def eye_trip(rng, W, H, pal=None):
    name, cols = _acid(rng)
    m = min(W, H)
    X, Y, back = _grid(W, H, 280)
    upright = H > W * 1.2
    if upright and rng.random() < 0.5:
        X, Y = Y, X
    else:
        upright = False
    f, p = [rng.uniform(1.4, 3.4) for _ in range(3)], [rng.random() for _ in range(3)]
    op = rng.uniform(0.36, 0.5)
    lens = np.abs(Y) / op + (X / 0.98) ** 2 * rng.uniform(0.8, 1.0)            # 1 on the lids
    waves = rng.choice([0, 0, 5, 7, 9])
    a = np.arctan2(Y, X)
    warp = 0.08 * np.sin(f[0] * 2 * X + TAU * p[0] + 0.7 * _sway(1, p[0])) + 0.07 * np.sin(f[1] * 2 * Y + TAU * p[1])
    out = np.clip(lens - 1, 0, None)
    F = -np.sqrt(out) * rng.uniform(3.6, 5.6) * math.sqrt(params.get().density) + (warp * 4 + (0.4 * np.cos(2 * waves * a) if waves else 0)) * np.clip(out, 0, 1)
    doc = Doc(W, H, cols[0])
    doc.layer("Bands")
    _bands(doc, "Bands", F + _shift(cols), back, cols)
    lid = 1 - lens
    for w, c in ((-0.09, INK), (0.0, "#FFF9EE")):
        q = _path(_over(lid - w, 0.0), back)
        if q is not None:
            doc.add("Bands", Shape(q, evenodd=True, fill=c))
    # the iris: rings of petals, all inside the lids
    look, r0 = 0.10 * _sway(1, p[2]), op * 0.93
    ix, iy = (0.0, look) if upright else (look, 0.0)
    XX, YY = (Y, X) if upright else (X, Y)
    R, A = np.hypot(XX - ix, YY - iy) / r0, np.arctan2(YY - iy, XX - ix)
    n, kind = rng.choice([8, 10, 12, 16, 20]), rng.choice(["petals", "spiral", "rings"])
    G = (1 - R) * rng.choice([5, 6, 7])
    if kind == "petals":
        G = G + 0.55 * np.cos(n * A) * np.clip(R * 1.3, 0, 1)
    elif kind == "spiral":
        G = G + 0.6 * np.cos(n / 2 * A + 5 * R) * np.clip(R * 1.4, 0, 1)
    run = (anim.t() or 0.0) * anim.way() * len(cols)
    inside = np.minimum(lid - 0.03, (1 - R)) * 40
    doc.add("Bands", Shape(_path(_over(np.minimum(lid - 0.03, (1.05 - R)) * 40, 0.0), back) or circle(0, 0, 1), evenodd=True, fill=INK))
    H1 = G + run
    lo, hi = math.floor(float(H1[inside > 0].min())), math.ceil(float(H1[inside > 0].max()))
    for k in range(lo, hi):
        q = _path(_over(np.minimum((H1 - k) * 6, inside), 0.0), back)
        if q is not None:
            doc.add("Bands", Shape(q, evenodd=True, fill=cols[(k + 2) % len(cols)]))
    cx, cy, r = W / 2 + ix * m / 2, H / 2 + iy * m / 2, r0 * m / 2
    doc.add("Bands", Shape(circle(cx, cy, r * 0.40), fill=INK))
    doc.add("Bands", Shape(circle(cx - r * 0.17, cy - r * 0.2, r * 0.13), fill="#FFFFFF"))
    doc.add("Bands", Shape(circle(cx + r * 0.16, cy + r * 0.15, r * 0.055), fill="#FFFFFF"))
    title = f"{name} Psychedelic Eye With Echoing Lids, All Seeing Third Eye in Trippy Color Bands, Mystic Vision Poster, Sixties Style Abstract Background"
    return doc, _say("eye_trip", "Psychedelic Eye", title, [f"{name} Third Eye", "Trippy Eye Poster", "Echoing Eye Bands"], "An eye whose lids echo outwards in bands.",
                     ["eye", "third eye", "vision", "mystic", "sixties", "poster", "surreal", "spiritual", "hypnotic", name.lower()], cols, cols[0])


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


def love_trip(rng, W, H, pal=None):
    name, cols = _acid(rng, dict(VALENTINE, Acid=ACID["Acid"], Bubblegum=ACID["Bubblegum"]) if rng.random() < 0.8 else None)
    X, Y, back = _grid(W, H, 270)
    how = _pick("trip_love", rng.choice(["one", "one", "pair", "many"]))
    P = {"one": [(0, 0, 1)], "pair": [(-0.55, 0.05, 0.62), (0.55, -0.05, 0.62)], "many": [(rng.uniform(-0.95, 0.95) * W / min(W, H), rng.uniform(-0.9, 0.9), rng.uniform(0.3, 0.62)) for _ in range(5)]}[how]
    if how == "pair" and H > W:
        P = [(y, x, s) for x, y, s in P]
    f, p = [rng.uniform(1.5, 3.5) for _ in range(4)], [rng.random() for _ in range(4)]
    amp = rng.uniform(0.0, 0.11)
    x = X + amp * np.sin(f[0] * 2 * Y + TAU * p[0] + 0.7 * _sway(1, p[0]))
    y = Y + amp * np.sin(f[1] * 2 * X + TAU * p[1] + 0.7 * _sway(1, p[1]))
    D = None
    for x0, y0, s in P:
        u, v = np.abs(x - x0) / s, (y - y0) / s
        up = -v + 0.12
        # a heart as the curve x^2 + (y - |x|^0.66 * 0.75)^2 = r^2
        d = np.sqrt((u * 1.02) ** 2 + (up - 0.72 * np.power(u + 1e-4, 0.66)) ** 2) * s
        D = d if D is None else -np.log(np.exp(-6 * D) + np.exp(-6 * d)) / 6  # neighbours flow into one another
    F = -D * rng.uniform(5.0, 8.5) * math.sqrt(params.get().density) + 0.3 + _shift(cols)
    doc = Doc(W, H, cols[0])
    doc.layer("Hearts")
    _bands(doc, "Hearts", F, back, cols)
    title = f"{name} Psychedelic Heart in Echoing Color Bands, Trippy Melting Love Poster, Groovy Seventies Valentine, Retro Rainbow Heart Background"
    return doc, _say("love_trip", "Psychedelic Echo Hearts", title, [f"{name} Groovy Heart", "Trippy Echo Heart", "Retro Love Bands"], "Hearts echoing outwards in melting bands.",
                     LOVE_TAGS + ["groovy", "seventies", "retro", "bands", "rainbow"], cols, cols[0])


STYLES = {"mirror_melt": "Mirrored melting bands (trippy blots)", "liquid_disc": "Marbled liquid disc", "glow_cells": "Grid of glowing cells", "chroma_orbs": "Split color line shapes (RGB)",
          "drop_flame": "Nested flame drops", "ray_lattice": "Rays bending between poles", "eye_trip": "Psychedelic eye with echoing lids", "hex_maze": "Maze of nested color blocks", "moire_bloom": "Moire flower of crossing rays"}
GENERATORS = {k: globals()[k] for k in STYLES}
LOVE_S = {"love_trip": "Psychedelic echo hearts"}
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
    (("love_trip",), [("trip_love", "Hearts", {"auto": "Random", "one": "One", "pair": "Two", "many": "Many"})]),
)
