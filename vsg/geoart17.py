"""Experiments with the repeating outlined tubes of geoart16 (own designs):
  tube_dither  - letters whose light is made of square pixels (ordered dither), in odd two- and three-colour sets
  tube_mixed   - the alphabet and the digits side by side, every sign in its own colour
  tube_inks    - the same letters printed two or three times in see-through inks, one plate fading out in pixels
  tube_spectrum- one colour gradient that runs over the whole page through all letters
  tube_swell   - a field of letters that swells and shrinks as if seen through a lens
  tube_stripes - letters drawn with four or five coloured lines each, in the style of the seventies"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _grad, _out, _page
from .geoart11 import _steps
from .geoart12 import Kit
from .geoart14 import TAU, WHITE, pen
from .geoart16 import LETTER, POSTS, _arc, _colors, _pick_lit, _tube
from .geoart5 import _off
from .overprint import SC, _union

MORE = {"D": [[(0.05, 0.0), (0.4, 0.0)] + _arc(0.4, 0.5, 0.45, -90, 90, 0.5, 44) + [(0.05, 1.0), (0.05, 0.0)]], "F": [[(0.8, 0.0), (0.05, 0.0), (0.05, 1.0)], [(0.05, 0.5), (0.62, 0.5)]], "I": [[(0.1, 0.0), (0.1, 1.0)]], "J": [[(0.68, 0.0), (0.68, 0.66)] + _arc(0.36, 0.66, 0.32, 0, 165, 0.34)], "L": [[(0.05, 0.0), (0.05, 1.0), (0.72, 1.0)]],
        "Q": [_arc(0.47, 0.5, 0.45, -90, 270, 0.5, 72), [(0.58, 0.68), (0.9, 1.0)]], "T": [[(0.0, 0.0), (0.84, 0.0)], [(0.42, 0.0), (0.42, 1.0)]], "V": [[(0.0, 0.0), (0.43, 1.0), (0.86, 0.0)]], "1": [[(0.05, 0.22), (0.32, 0.0), (0.32, 1.0)]], "4": [[(0.62, 1.0), (0.62, 0.0), (0.0, 0.68), (0.84, 0.68)]],
        "6": [[(0.62, 0.0), (0.14, 0.52)] + _arc(0.42, 0.68, 0.36, 206, -154, 0.32, 64)], "7": [[(0.0, 0.0), (0.78, 0.0), (0.3, 1.0)]], "9": [[(0.22, 1.0), (0.7, 0.48)] + _arc(0.42, 0.32, 0.36, 26, -334, 0.32, 64)], "0": [_arc(0.4, 0.5, 0.36, -90, 270, 0.5, 72)], "!": [[(0.1, 0.0), (0.1, 0.62)], [(0.1, 0.99), (0.1, 0.995)]],
        "#": [[(0.3, 0.0), (0.2, 1.0)], [(0.68, 0.0), (0.58, 1.0)], [(0.04, 0.33), (0.86, 0.33)], [(0.0, 0.68), (0.82, 0.68)]]}
ALL = {**LETTER, **MORE}
NAME = {"&": "Ampersand", "?": "Question Mark", "!": "Exclamation Mark", "#": "Hashtag"}
B8 = [[0]]
for _ in range(3):                                                            # ordered dither, 8 by 8
    B8 = [[4 * v + a for v in r] + [4 * v + b for v in r] for r, a, b in [(r, 0, 2) for r in B8] + [(r, 3, 1) for r in B8]]


def _label(ch):
    if ch in NAME:
        return NAME[ch]
    return ("Number " if ch.isdigit() else "Letter ") + ch


def _tags(ch):
    return ["typography", "alphabet", "lettering", "font", "3d", "outline", "repeat"] + ([NAME[ch].lower(), "punctuation"] if ch in NAME else ["number", "number " + ch] if ch.isdigit() else ["letter", "letter " + ch.lower()])


def _wide(g):
    return max(x for s in g for x, _ in s)


def _grid(rng, g, X, Y, ns, tight=None):
    """Rows and columns of a sign: height, places, number of columns and rows."""
    n = rng.choice(ns)
    sh = 0.9 / n
    px, py = sh * (_wide(g) + rng.choice([0.34, 0.42])), sh * (tight or rng.choice([0.78, 0.92, 1.2]))
    if any(g is ALL[c] for c in POSTS):
        py = sh * 1.32
    if rng.random() < 0.5:                                                    # a framed block or a page filled to the edge
        nx, ny = max(2, round((X - 0.14 - sh) / px) + 1), max(2, round((Y - 0.14 - sh) / py) + 1)
        while (nx - 1) * px + sh * _wide(g) > X - 0.1 and nx > 2:
            nx -= 1
        while (ny - 1) * py + sh > Y - 0.1 and ny > 2:
            ny -= 1
        return sh, px, py, (X - (nx - 1) * px - sh * _wide(g)) / 2, (Y - (ny - 1) * py - sh) / 2, nx, ny
    return sh, px, py, -px * 0.7, -py * 0.7, int(X / px) + 3, int(Y / py) + 3


def _at(g, x0, y0, sh):
    return [[(x0 + x * sh, y0 + y * sh) for x, y in s] for s in g]


def _field(rng, X, Y):
    """A soft light over the page, 0 to 1."""
    kind = rng.choice(["ball", "waves", "slope", "rings", "two"])
    a, ph, fx = rng.uniform(0, TAU), rng.uniform(0, TAU), rng.uniform(0.9, 1.5)
    cx, cy = X * rng.uniform(0.3, 0.7), Y * rng.uniform(0.3, 0.7)
    D = math.hypot(X, Y)
    if kind == "ball":
        return lambda x, y: min(1, math.hypot(x - cx, y - cy) / (0.52 * D))
    if kind == "waves":
        return lambda x, y: 0.5 + 0.5 * math.sin(TAU * fx * (x * math.cos(a) + y * math.sin(a)) + 0.9 * math.sin(4 * y) + ph)
    if kind == "slope":
        return lambda x, y: min(1, max(0, 0.5 + 1.15 * ((x - X / 2) * math.cos(a) + (y - Y / 2) * math.sin(a)) / D))
    if kind == "rings":
        return lambda x, y: 0.5 + 0.5 * math.cos(TAU * 1.6 * math.hypot(x - cx, y - cy) + ph)
    return lambda x, y: min(1, 2.6 * min(math.hypot(x - X * 0.2, y - Y * 0.25), math.hypot(x - X * 0.8, y - Y * 0.75)) / D)


def _pixels(k, body, f, cols, p):
    """Fill body with cols, mixed by ordered dither; f(x, y) runs from 0 to 1, p is the size of a pixel (all in units of the kit)."""
    U = k.U * SC
    xs, ys = [x for r in body for x, _ in r], [y for r in body for _, y in r]
    i0, i1, j0, j1 = int(min(xs) / U / p) - 1, int(max(xs) / U / p) + 1, int(min(ys) / U / p) - 1, int(max(ys) / U / p) + 1
    runs = {}
    n = len(cols) - 1
    for j in range(j0, j1 + 1):
        last, a = None, i0
        for i in range(i0, i1 + 2):
            c = None
            if i <= i1:
                v = min(0.9999, max(0.0, f((i + 0.5) * p, (j + 0.5) * p))) * n
                c = int(v) + (1 if v - int(v) > (B8[j % 8][i % 8] + 0.5) / 64 else 0)
            if c != last:
                if last:                                                      # colour 0 lies under everything
                    runs.setdefault(last, []).append([(int(a * p * U), int(j * p * U)), (int(i * p * U), int(j * p * U)), (int(i * p * U), int((j + 1) * p * U)), (int(a * p * U), int((j + 1) * p * U))])
                last, a = c, i
    k.put(body, cols[0])
    for c in sorted(runs):                                                    # each colour also lies under the later ones, so no seam can show between pixels
        P = _clip(_union([r for q, R in runs.items() if q >= c for r in R]), body, AND)
        if P:
            k.put(P, cols[c])


#        ground, line, side, light to dark on the face
DITH = [("#D7FF3E", "#0B0B12", "#0B0B12", ["#FFFFFF", "#FF5CCB", "#5B2BFF"]), ("#FF4B2B", "#1B0A2E", "#1B0A2E", ["#FFE9D6", "#FFB000", "#E0247A"]), ("#1C2BFF", "#070A3A", "#FF6AD5", ["#E9FFF4", "#4DF0C0", "#1C2BFF"]), ("#F2ECDD", "#16130F", "#FF4A1C", ["#F2ECDD", "#16130F"]), ("#0C0C14", "#FFFFFF", "#7A2BFF", ["#0C0C14", "#FF3D8B", "#FFD23F"]),
        ("#FFB8D9", "#3A0A2C", "#E3123F", ["#FFF3E8", "#FF7A00", "#E3123F"]), ("#0B3D2E", "#04140F", "#FF7A45", ["#F6FFD9", "#A9E34B", "#0F9D6A"]), ("#C9BCFF", "#1A1040", "#1A1040", ["#FFFFFF", "#FFE14D", "#FF5A36"]), ("#00B8D9", "#04233A", "#FFE800", ["#FFFFFF", "#FF2E93", "#5A00B8"]), ("#EDE6D6", "#122C91", "#122C91", ["#EDE6D6", "#FF5B4A", "#122C91"]), ("#111111", "#EDEDED", "#444444", ["#EDEDED", "#111111"])]


def tube_dither(rng, W, H, pal=None):
    bg, ink, side, cols = _colors(rng, DITH)
    ch = rng.choice(list(ALL))
    g = ALL[ch]
    doc = Doc(W, H, bg)
    doc.layer("Letters")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Letters", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    p = 1 / rng.choice([110, 140, 180])
    sh, px, py, ox, oy, nx, ny = _grid(rng, g, X, Y, [2, 3, 3, 4, 5])
    w, lw = sh * rng.choice([0.2, 0.24, 0.27]), sh * 0.045
    d = (sh * rng.choice([0.11, -0.11]), sh * 0.12)
    F = _field(rng, X, Y)
    own = rng.random() < 0.4                                                  # light on each letter, or one light on the whole page
    if rng.random() < 0.5:                                                    # the ground fades too
        low = mix(bg, side if side != ink else cols[1], 0.4)
        _pixels(k, k.poly([(0, 0), (X, 0), (X, Y), (0, Y)]), lambda x, y: 0.75 * (1 - y / Y), [bg, low], p)
    for j in range(ny):
        for i in range(nx):
            x0, y0 = ox + i * px, oy + j * py
            body = _tube(doc, k, "Letters", _at(g, x0, y0, sh), w, lw, d, (ink, side, cols[0]))
            body = _clip(body, page, AND)
            if not body:
                continue
            f = (lambda x, y: (y - y0) / sh * 1.1 + 0.25 * math.sin(i * 1.3 + j * 0.9)) if own else F
            _pixels(k, body, f, cols, p)
    n = _label(ch)
    full = f"{n} In Pixel Dither Gradient, Repeating Chunky 3D Tube Typography, Limited Colors, Retro Computer And Riso Print Style Background"
    return doc, _out("tube_dither", f"{n} Pixel Dither", full, [f"Dithered {n}", "Pixel Gradient Typography", "Retro Bitmap Letters"], "Chunky outlined letters whose light is built from square pixels in a few flat colours.",
                     _tags(ch) + ["dither", "pixel", "bitmap", "retro computer", "riso"], cols + [side], bg)


#        ground, line, side or None for a darker face, faces
MIXED = [("#FFF4E0", "#1D1A2E", None, ["#FF5A5F", "#FFB400", "#00A699", "#3D5AFE", "#FF8AC4", "#7BC950"]), ("#15132B", "#050410", None, ["#FF3D8B", "#FFD23F", "#2DE2E6", "#8C5CFF", "#FF7A3D", "#F4F1FF"]), ("#FFD8E4", "#4A0D2E", None, ["#E4003A", "#FF7A00", "#7A1FA2", "#FFFFFF", "#FF5CA8", "#FFC247"]), ("#BFE9FF", "#10204A", "#10204A", ["#FFFFFF", "#FFDD33", "#FF6B6B", "#2F6BFF", "#33C48D"]),
         ("#F5C23B", "#241300", "#241300", ["#FFFFFF", "#E8402A", "#1F6E8C", "#F7A6B8", "#35A270"]), ("#1E8C6E", "#06261D", None, ["#FFF6DC", "#FFB52E", "#F2583E", "#9BE7C4", "#F7A8C9"]), ("#F2F2EE", "#111111", "#111111", ["#FF3B1F", "#FFFFFF", "#1447FF", "#FFD500", "#FFFFFF"])]


def tube_mixed(rng, W, H, pal=None, finish="plain"):
    bg, ink, side, cols = _colors(rng, MIXED)
    if finish == "flow":
        bg, ink, flow = _colors(rng, SPEC)
    doc = Doc(W, H, bg)
    doc.layer("Letters")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Letters", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    mode = rng.choice(["abc", "abc", "abc123", "shuffle", "numbers", "signs"])
    S = {"abc": "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abc123": "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", "numbers": "0123456789", "signs": "&?!#", "shuffle": "ABCDEFGHIJKLMNOPQRSTUVWXYZ&?!#0123456789"}[mode]
    if mode == "shuffle":
        S = "".join(rng.sample(S, len(S)))
    full_set = mode in ("abc", "abc123")
    if full_set:                                                              # every sign exactly once
        n = len(S)
        best = None
        for nx in range(3, n + 1):
            ny = math.ceil(n / nx)
            sz = min((X - 0.12) / nx, (Y - 0.12) / ny * 0.92)
            sz *= 1 - 0.02 * (nx * ny - n)
            if best is None or sz > best[0]:
                best = (sz, nx, ny)
        _, nx, ny = best
    else:
        ny = rng.choice([4, 5, 6])
        nx = max(3, round(ny * X / Y * 1.05))
    cw, rh = (X - 0.12) / nx, (Y - 0.12) / ny
    sh = min(cw * 0.86, rh * 0.86)
    w, lw = sh * rng.choice([0.2, 0.23, 0.26]), sh * 0.045
    d = (sh * 0.1, sh * 0.12)
    light = rng.random() < 0.75
    p = 1 / rng.choice([150, 190, 230])
    F = _field(rng, X, Y)
    turn = rng.choice([(1, 0), (0, 1), (0.7, 0.7), (0.7, -0.7)])
    step = rng.choice([1, 2])
    rows = [S[j * nx:(j + 1) * nx] for j in range(ny)] if full_set else ["".join(S[(i + j * (nx + step)) % len(S)] for i in range(nx)) for j in range(ny)]
    for j, row in enumerate(rows):
        off = (nx - len(row)) * cw / 2
        for i, ch in enumerate(row):
            g = ALL[ch]
            c = cols[(i + j * 2) % len(cols)]
            x0, y0 = 0.06 + off + (i + 0.5) * cw - _wide(g) * sh / 2 - d[0] / 2, 0.06 + (j + 0.5) * rh - sh / 2 - d[1] / 2
            ramp = _steps([mix(c, WHITE, 0.55), c, mix(c, ink, 0.22)], 50)
            P = _at(g, x0, y0, sh)
            if finish == "plain":
                _tube(doc, k, "Letters", P, w, lw, d, (ink, side or mix(c, ink, 0.55), c), (math.pi / 2, ramp) if light and c != "#FFFFFF" else None, page)
            elif finish == "dither":
                body = _tube(doc, k, "Letters", P, w, lw, d, (ink, side or mix(c, ink, 0.6), c))
                nxt = cols[(i + j * 2 + 1 + (len(cols) > 5)) % len(cols)]
                _pixels(k, body, (lambda x, y: (y - y0) / sh * 1.05 - 0.02) if light else F, [c, nxt], p)
            elif finish == "stripes":
                k.put(_union([r for q in P for z in range(7) for r in pen(k, [(x + d[0] * z / 6, y + d[1] * z / 6) for x, y in q], w * 1.5 + lw)]), ink)
                cc = [cols[(i + j * 2 + z) % len(cols)] for z in range(4)]
                for z in range(4):
                    k.put(_union([r for q in P for r in pen(k, q, w * 1.5 * (1 - z / 4))]), cc[z])
            else:
                x1, x2 = x0 - w / 2, x0 + _wide(g) * sh + w / 2
                t0 = lambda x, y: ((x / X - 0.5) * turn[0] + (y / Y - 0.5) * turn[1]) / (abs(turn[0]) + abs(turn[1])) + 0.5

                def at(t):
                    t = min(0.9999, max(0, t)) * (len(flow) - 1)
                    return mix(flow[int(t)], flow[int(t) + 1], t - int(t))
                cx, cy = (x1 + x2) / 2, y0 + sh / 2
                R = (abs(turn[0]) * (x2 - x1) + abs(turn[1]) * (sh + w)) / 2
                a, b = (cx - R * turn[0], cy - R * turn[1]), (cx + R * turn[0], cy + R * turn[1])
                body = _tube(doc, k, "Letters", P, w, lw, d, (ink, mix(at(t0(cx, cy)), ink, 0.55), at(t0(cx, cy))))
                _grad(doc, "Letters", body, (a[0] * m, a[1] * m), (b[0] * m, b[1] * m), [at(t0(a[0] + (b[0] - a[0]) * (q + 0.5) / 40, a[1] + (b[1] - a[1]) * (q + 0.5) / 40)) for q in range(40)])
    what = {"abc": "Complete Alphabet A To Z", "abc123": "Alphabet And Numbers", "numbers": "Numbers 0 To 9", "signs": "Ampersands, Question Marks, Exclamation Marks And Hashtags", "shuffle": "Mixed Letters And Numbers"}[mode]
    look, tags = {"plain": ("In Chunky 3D Tube Lettering, Colorful Rounded Letters With Bold Outlines, Playful Retro Typography Poster", []), "dither": ("With Pixel Dither Shading, Colorful Chunky 3D Letters, Retro Computer And Riso Print Typography Poster", ["dither", "pixel", "riso"]),
                  "stripes": ("In Groovy Seventies Stripes, Colorful Rounded Multi Line Lettering, Retro Typography Poster", ["stripes", "groovy", "70s"]), "flow": ("In Flowing Rainbow Gradient, Chunky 3D Rounded Lettering, Vibrant Modern Typography Poster", ["rainbow", "gradient", "spectrum"])}[finish]
    full = f"{what} {look}"
    if finish == "flow":
        cols = flow
    return doc, _out({"plain": "tube_mixed", "dither": "abc_dither", "stripes": "abc_stripes", "flow": "abc_flow"}[finish], {"plain": "Colorful Tube", "dither": "Dithered", "stripes": "Striped", "flow": "Rainbow"}[finish] + (" Alphabet" if mode != "numbers" else " Numbers"), full, [what, "Rounded 3D Lettering", "Playful Typography"], "Rounded letters with thick outlines and deep sides in lively colours.",
                     tags + ["alphabet", "letters", "abc", "typography", "font", "numbers", "colorful", "3d", "kids", "education", "school", "lettering", "retro"], cols, bg)


def abc_dither(rng, W, H, pal=None):
    return tube_mixed(rng, W, H, pal, "dither")


def abc_stripes(rng, W, H, pal=None):
    return tube_mixed(rng, W, H, pal, "stripes")


def abc_flow(rng, W, H, pal=None):
    return tube_mixed(rng, W, H, pal, "flow")


INK3 = [("#F7F3EA", ["#00A0DF", "#F0208C", "#FFD900"]), ("#F6F1E4", ["#FF4B3E", "#1F6BFF", "#FFC800"]), ("#F8F4EC", ["#FF5CA8", "#00B39B", "#FFD23F"]), ("#FBF6EC", ["#FF7A00", "#5A3BE0", "#20C4B0"]), ("#F4F0E6", ["#1BA94C", "#FF4F81", "#3C6CF0"])]


def _mult(*cs):
    v = [1, 1, 1]
    for c in cs:
        v = [a * int(c[1 + 2 * i:3 + 2 * i], 16) / 255 for i, a in enumerate(v)]
    return "#%02X%02X%02X" % tuple(round(255 * a) for a in v)


def tube_inks(rng, W, H, pal=None):
    bg, inks = _colors(rng, INK3)
    inks = inks[:]
    rng.shuffle(inks)
    ch = rng.choice(list(ALL))
    doc = Doc(W, H, bg)
    doc.layer("Ink")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Ink", "#111111")
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    how = rng.choice(["shift", "shift", "scales"])
    g = ALL[ch]
    sh, px, py, ox, oy, nx, ny = _grid(rng, g, X, Y, [2, 3, 4], 1.22)
    w = sh * rng.choice([0.2, 0.25, 0.3])
    e = sh * rng.uniform(0.13, 0.2)
    two = rng.choice([c for c in ALL if c != ch])
    plates = []
    for z in range(3):
        R = []
        a = z * TAU / 3 + 0.5
        gz = ALL[two] if how == "pair" and z == 1 else g
        s = sh * ({0: 1, 1: 0.6, 2: 1.45}[z] if how == "scales" else 1)
        for j in range(ny):
            for i in range(nx):
                x0, y0 = ox + i * px + sh * _wide(g) / 2 - s * _wide(gz) / 2, oy + j * py + (sh - s) / 2
                if how != "scales":
                    x0, y0 = x0 + e * math.cos(a), y0 + e * math.sin(a)
                for q in _at(gz, x0, y0, s):
                    R += pen(k, q, w * (0.8 if how == "scales" and z == 2 else 1))
        plates.append(_clip(_union(R), page, AND))
    p = 1 / rng.choice([120, 150, 200])
    fade = rng.sample([0, 1, 2], rng.choice([1, 2, 3]))
    for z in fade:                                                            # this plate runs out of ink in square pixels
        F = _field(rng, X, Y)
        U = m * SC
        R = []
        for j in range(int(Y / p) + 1):
            a = None
            for i in range(int(X / p) + 2):
                on = i <= X / p and 0.15 + 0.95 * F((i + 0.5) * p, (j + 0.5) * p) > (B8[(j + z * 3) % 8][(i + z * 5) % 8] + 0.5) / 64
                if on and a is None:
                    a = i
                if not on and a is not None:
                    R.append([(int(a * p * U), int(j * p * U)), (int(i * p * U), int(j * p * U)), (int(i * p * U), int((j + 1) * p * U)), (int(a * p * U), int((j + 1) * p * U))])
                    a = None
        plates[z] = _clip(_union(R), plates[z], AND)
    A, B, C = plates
    for P, c in ((A, [0]), (B, [1]), (C, [2])):
        k.put(P, inks[c[0]])
    AB, AC, BC = _clip(A, B, AND), _clip(A, C, AND), _clip(B, C, AND)
    for P, c in ((AB, (0, 1)), (AC, (0, 2)), (BC, (1, 2)), (_clip(AB, C, AND) if AB else [], (0, 1, 2))):
        if P:
            k.put(P, _mult(*[inks[q] for q in c]))
    n = _label(ch) + (f" And {_label(two)}" if how == "pair" else "")
    full = f"{n} Overprinted In Three Transparent Inks With Pixel Dither Fade, Misregistered Riso Print Typography, Bold Modern Poster Background"
    return doc, _out("tube_inks", f"{n} Overprint", full, [f"Riso {n}", "Overprint Typography", "Three Ink Letters"], "Thick round letters printed in three see-through inks that mix where they overlap, with pixel fades.",
                     [t for t in _tags(ch) if t not in ("3d", "outline")] + ["riso", "risograph", "overprint", "transparent", "dither", "print"], inks, bg)


#        ground, line, colours the gradient runs through
SPEC = [("#0B0820", "#0B0820", ["#FF2E63", "#FF9A3C", "#FFE45C", "#2EE6A6", "#2EA8FF", "#8C4BFF", "#FF4FC3"]), ("#FFFFFF", "#1A1035", ["#FF5F6D", "#FFC371", "#43E3B0", "#3AA0FF", "#A25BFF"]), ("#FFF1E6", "#3A1030", ["#FF3D3D", "#FF8A3D", "#FFD43D", "#FF6FB5", "#8A4DFF"]), ("#07252B", "#031316", ["#E6FF6A", "#4BE38E", "#12B5CB", "#4C63FF", "#C04BFF"]), ("#D9F3FF", "#0C1D4F", ["#3A6BFF", "#7A5CFF", "#FF5CC8", "#FF8D5C", "#FFE066"]), ("#1A0B2E", "#F7ECFF", ["#FF6EC7", "#FFB86B", "#FFF07A", "#6BFFE0", "#7AA2FF", "#C58BFF"])]


def tube_spectrum(rng, W, H, pal=None):
    bg, ink, cs = _colors(rng, SPEC)
    ch = rng.choice(list(ALL))
    g = ALL[ch]
    doc = Doc(W, H, bg)
    doc.layer("Letters")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Letters", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    sh, px, py, ox, oy, nx, ny = _grid(rng, g, X, Y, [2, 3, 4, 5], rng.choice([0.42, 0.55, 0.75]))
    w, lw = sh * rng.choice([0.2, 0.24]), sh * 0.035
    a = rng.choice([math.pi / 4, 0.3, -math.pi / 4, 1.2])
    ca, sa = math.cos(a), math.sin(a)
    lo, hi = min(0, X * ca) + min(0, Y * sa), max(0, X * ca) + max(0, Y * sa)
    turns = rng.choice([1.0, 1.0, 1.6])
    loop = cs + [cs[0]] if turns > 1 else cs

    def at(t):
        t = ((t - lo) / (hi - lo)) * turns % 1.0001 * (len(loop) - 1)
        i = min(len(loop) - 2, max(0, int(t)))
        return mix(loop[i], loop[i + 1], min(1, max(0, t - i)))
    R = (abs(ca) * (_wide(g) * sh + w) + abs(sa) * (sh + w)) / 2
    n = 40
    dn = (sh * 0.09, sh * 0.12)
    for j in range(ny):
        for i in range(nx):
            x0, y0 = ox + i * px, oy + j * py
            cx, cy = x0 + _wide(g) * sh / 2, y0 + sh / 2
            t = cx * ca + cy * sa
            mid = at(t)
            sd = mix(mid, bg if luminance(bg) < 0.2 else ink, 0.55)
            body = _tube(doc, k, "Letters", _at(g, x0, y0, sh), w, lw, dn, (ink, sd, mid))
            body = _clip(body, page, AND)
            if body:
                _grad(doc, "Letters", body, ((cx - R * ca) * m, (cy - R * sa) * m), ((cx + R * ca) * m, (cy + R * sa) * m), [at(t - R + 2 * R * (q + 0.5) / n) for q in range(n)])
    nme = _label(ch)
    full = f"{nme} In Flowing Rainbow Gradient, Overlapping Rows Of Chunky 3D Tubes, Vibrant Spectrum Typography, Modern Colorful Background"
    return doc, _out("tube_spectrum", f"{nme} Spectrum", full, [f"Rainbow {nme}", "Spectrum Typography", "Colorful Gradient Letters"], "Rows of overlapping tube letters share one gradient that flows across the whole page.",
                     _tags(ch) + ["rainbow", "gradient", "spectrum", "vibrant", "colorful"], cs, bg)


SWELL = [("#FFFFFF", "#0C0C10", "#FF3B1F", "#FFFFFF", "#FF3B1F"), ("#0C0C10", "#0C0C10", "#7A5CFF", "#F4F4F4", "#C6FF3D"), ("#FF5C8A", "#2A0620", "#2A0620", "#FFF0E0", "#FFD23F"), ("#2646FF", "#06104A", "#06104A", "#FFFFFF", "#FF7A3D"), ("#F3E9D2", "#1D2B2A", "#E07A2F", "#FFFDF5", "#1E9E8A"), ("#BFF5DC", "#0E2C3A", "#FF6F61", "#FFFFFF", "#7A3CE0"), ("#FFC21A", "#2B1500", "#E0341F", "#FFF9E8", "#1D7DD8")]


def tube_swell(rng, W, H, pal=None):
    bg, ink, side, face, glow = _colors(rng, SWELL)
    ch = rng.choice([c for c in ALL if c not in "I1!LTFHJ"])
    g = ALL[ch]
    wd = _wide(g)
    doc = Doc(W, H, bg)
    doc.layer("Letters")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Letters", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    how = rng.choice(["lens", "lens", "waist", "wave"])
    ny = rng.choice([9, 11, 13])
    nx = max(5, round(ny * X / Y * 0.95)) | 1
    pw = rng.uniform(1.7, 2.2)

    def cuts(n, L, f):
        q = [f((i + 0.5) / n) for i in range(n)]
        t = sum(q)
        o = [0]
        for v in q:
            o.append(o[-1] + v / t * L)
        return o
    bell = lambda t: 0.28 + math.sin(math.pi * t) ** pw * 1.5
    ph = rng.uniform(0, TAU)
    fx, fy = {"lens": (bell, bell), "waist": (lambda t: 1.6 - math.sin(math.pi * t) ** pw * 0.95, bell), "wave": (lambda t: 1.0 + 0.72 * math.sin(TAU * 1.5 * t + ph), lambda t: 1.0 + 0.6 * math.sin(TAU * t + ph))}[how]
    xs, ys = cuts(nx, X * 1.06, fx), cuts(ny, Y * 1.06, fy)                   # columns and rows of different size; the letters stretch with them
    lit, _ = _pick_lit(rng, nx, ny)
    ramp = _steps([mix(face, glow, 0.2), glow, mix(glow, ink, 0.4)], 50)
    for j in range(ny):
        for i in range(nx):
            x0, x1, y0, y1 = xs[i] - X * 0.03, xs[i + 1] - X * 0.03, ys[j] - Y * 0.03, ys[j + 1] - Y * 0.03
            a, b = x1 - x0, y1 - y0
            s = min(a, b * 1.1)
            w = s * 0.24
            P = [[(x0 + a * 0.13 + x / wd * a * 0.7, y0 + b * 0.1 + y * b * 0.78) for x, y in q] for q in g]
            _tube(doc, k, "Letters", P, w, s * 0.05, (s * 0.1, s * 0.11), (ink, side, face), (math.pi / 2, ramp) if lit(i, j) else None, page)
    n = _label(ch)
    full = f"{n} Op Art Pattern Swelling And Shrinking Like Through A Lens, Stretched 3D Tube Typography, Bold Retro Optical Illusion Background"
    return doc, _out("tube_swell", f"{n} Op Art", full, [f"Swelling {n}", "Optical Typography", "Stretched Letter Pattern"], "A field of one tube letter whose rows and columns swell and shrink, so the page seems to bulge.",
                     _tags(ch) + ["op art", "optical illusion", "distorted", "bulge", "retro"], [ink, side, glow, face], bg)


#        ground, line, stripes from the outside in
SEV = [("#F6E3C0", "#3B1F14", ["#7A2E1D", "#D9481C", "#F28C28", "#F7C548", "#FFF3D6"]), ("#2B1B17", "#120A08", ["#B23A1E", "#E8702A", "#F6B042", "#F9E3B4", "#4F9D8F"]), ("#0F4C5C", "#062029", ["#E36414", "#FB8B24", "#FFD27D", "#FFF4DE", "#9A031E"]), ("#FFF2E2", "#1D1A4B", ["#2B2D8C", "#E4337A", "#FF7B54", "#FFC24B", "#FFFFFF"]), ("#15151F", "#15151F", ["#FF4D8D", "#FF9A4D", "#FFE66D", "#4DE0C1", "#5C8CFF"]), ("#F3C9D6", "#4A1230", ["#A3123F", "#F0436A", "#FF8E72", "#FFD5A1", "#FFFFFF"]), ("#E9EFE0", "#16332A", ["#1F5F4A", "#5FA55A", "#C9D858", "#FFF7D1", "#F2783D"])]


def tube_stripes(rng, W, H, pal=None):
    bg, ink, cs = _colors(rng, SEV)
    ch = rng.choice(list(ALL))
    g = ALL[ch]
    doc = Doc(W, H, bg)
    doc.layer("Letters")
    page = _page(W, H)
    m = min(W, H)
    k = Kit(doc, "Letters", ink)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    n = rng.choice([4, 5])
    tight = rng.choice([0.52, 0.7, 1.32])
    sh, px, py, ox, oy, nx, ny = _grid(rng, g, X, Y, [2, 2, 3, 4], tight)
    w = sh * rng.choice([0.3, 0.36])
    px = max(px, sh * _wide(g) + w * 1.06)
    if ox > 0:
        while (nx - 1) * px + sh * _wide(g) + w > X - 0.06 and nx > 1:
            nx -= 1
        ox = (X - (nx - 1) * px - sh * _wide(g)) / 2
    turn = rng.random() < 0.5                                                 # the order of the colours moves on from row to row
    line = rng.random() < 0.5
    for j in range(ny):
        for i in range(nx):
            P = _at(g, ox + i * px, oy + j * py, sh)
            c = cs[(j + i) % 5:] + cs[:(j + i) % 5] if turn else cs
            k.put(_union([r for q in P for r in pen(k, q, w * 1.14)]), ink)
            for z in range(n):
                k.put(_union([r for q in P for r in pen(k, q, w * (1 - z / n))]), c[z])
                if line and z:
                    e = w * (1 - z / n)
                    a = _union([r for q in P for r in pen(k, q, e + w * 0.025)])
                    b = _union([r for q in P for r in pen(k, q, e - w * 0.025)])
                    k.put(_clip(a, b, SUB), ink)
    nme = _label(ch)
    full = f"{nme} In Seventies Rainbow Stripes, Repeating Rounded Multi Line Typography, Groovy Retro Poster Background"
    return doc, _out("tube_stripes", f"{nme} Retro Stripes", full, [f"Seventies {nme}", "Groovy Stripe Lettering", "Multi Line Typography"], "Round letters made of four or five coloured lines side by side, repeated over the page.",
                     [t for t in _tags(ch) if t != "3d"] + ["seventies", "70s", "groovy", "stripes", "retro", "inline"], cs, bg)


STYLES = {"tube_dither": "Tube letters in pixel dither", "tube_mixed": "Colorful tube alphabet", "abc_dither": "Dithered colorful alphabet", "abc_stripes": "Striped retro alphabet", "abc_flow": "Rainbow flow alphabet", "tube_inks": "Tube letters in three inks", "tube_spectrum": "Tube letters in a rainbow flow", "tube_swell": "Tube letters, op art bulge", "tube_stripes": "Tube letters, 70s stripes"}
GENERATORS = {k: globals()[k] for k in STYLES}
