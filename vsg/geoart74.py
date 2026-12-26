"""Drawn light (own designs):
  scribble_heads - people in flat colour, a scribble for a head
  glow_slots     - soft light that wanders through long glass slots, which join and part again"""
import math

import numpy as np

from . import anim, params
from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _out, _put
from .geoart62 import BAYER
from .geoart68 import _page
from .overprint import _clip, _polys, _union
from .retro3d import _blend
from .retro_os2 import blit

TAU = math.tau
DRAWN = 8                                                                     # drawings a second
#          name, page, clothes, lines
ROOMS = [("Midnight Blue", "#17151C", ["#1F3BFF", "#0F6BFF", "#8AA4FF", "#3A2BD8", "#7A4BE8"], ["#FF9A8A", "#BFD4FF", "#F4C0D8", "#C8F04A", "#A8C4FF"]), ("Violet Room", "#120C22", ["#7A3BFF", "#B05CFF", "#3A1FB8", "#FF5AB0", "#4A5BFF"], ["#FFE45A", "#8AF0D0", "#FFC0E0", "#FFFFFF"]),
         ("Paper", "#F5EFE3", ["#14120F", "#E8432E", "#2B4BE0", "#F2B51F", "#0F7A5A"], ["#14120F", "#E8432E", "#2B4BE0", "#0F7A5A"]), ("Peach", "#FFD3B8", ["#D8283A", "#7A1F5A", "#FF6A3C", "#2A2A6A", "#F2476A"], ["#3A0F3A", "#FFF6E8", "#2A2A6A", "#C81F4A"]),
         ("Mint", "#BDEBD6", ["#0F4A4A", "#1F8A6A", "#FF6A4A", "#2A2F7A", "#F2C03A"], ["#0F2A3A", "#FF4A3A", "#FFFFFF", "#2A2F9A"]), ("Red Room", "#C81F2A", ["#FFF0DC", "#2A0A14", "#FF8A5A", "#7A0F24", "#FFC24A"], ["#FFF0DC", "#1A060C", "#FFD24A"]),
         ("Forest", "#0C1A14", ["#1F8A4A", "#8AD04A", "#0F5A4A", "#E8E04A", "#3AC8A0"], ["#FFB0D0", "#F4FFD8", "#FF7A3C", "#8AF0FF"]), ("Lilac", "#D8C8FF", ["#3A1F9A", "#FF5A8A", "#6A4BF0", "#1A1440", "#FFB03A"], ["#1A1440", "#E01F6A", "#FFFFFF", "#3A1FD0"]),
         ("Butter", "#FFE48A", ["#1F3BE0", "#E8322E", "#14120F", "#FF8AB8", "#0F8A7A"], ["#14120F", "#E8322E", "#1F3BE0"]), ("Black And White", "#F6F3EC", ["#0E0E12", "#0E0E12", "#4A4A54", "#8A8A94"], ["#0E0E12"]), ("Chalk", "#0E0E12", ["#F6F3EC", "#C8C4BA", "#8A8A94", "#5A5A64"], ["#F6F3EC", "#FFFFFF"])]


def _bend(P, n=9):
    """A soft line through the points; (x, y, 1) is a sharp corner."""
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        a = b if len(b) > 2 else a
        d = c if len(c) > 2 else d
        for k in range(n):
            t = k / n
            out.append(tuple(b[q] + 0.5 * t * (c[q] - a[q] + t * (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q] + t * (3 * (b[q] - c[q]) + d[q] - a[q]))) for q in (0, 1)))
    return out + [P[-1][:2]]


#   one side of a body, from the middle of the neck outwards and down: x to the side, y down; the shoulders are about 1 wide
BODIES = {"coat": [(0, 0.05), (0.22, 0.04), (0.36, -0.12), (0.42, -0.34, 1), (0.54, -0.04), (0.84, 0.16), (1.06, 0.46), (1.14, 1.1), (1.20, 3.2)],
          "crew": [(0, 0.02), (0.20, 0.0), (0.27, -0.06, 1), (0.42, 0.04), (0.78, 0.15), (0.98, 0.42), (1.06, 1.0), (1.10, 3.2)],
          "roll": [(0, -0.30), (0.20, -0.30), (0.265, -0.24), (0.27, -0.04), (0.44, 0.07), (0.80, 0.17), (0.98, 0.46), (1.05, 1.1), (1.08, 3.2)],
          "hood": [(0, 0.02), (0.18, -0.02), (0.36, -0.20), (0.54, -0.16), (0.60, 0.04), (0.88, 0.20), (1.10, 0.55), (1.20, 1.2), (1.22, 3.2)],
          "jacket": [(0, 0.10), (0.16, 0.03), (0.30, -0.16, 1), (0.52, 0.0), (1.02, 0.05), (1.16, 0.20), (1.18, 1.0), (1.22, 3.2)],
          "slim": [(0, 0.0), (0.15, -0.02), (0.20, -0.20, 1), (0.25, 0.0), (0.50, 0.12), (0.76, 0.26), (0.84, 0.75), (0.80, 1.6), (0.92, 3.2)],
          "puff": [(0, -0.12), (0.24, -0.14), (0.36, -0.04), (0.46, 0.06), (0.92, 0.10), (1.26, 0.36), (1.32, 0.72), (1.24, 0.84), (1.34, 1.2), (1.28, 1.5), (1.36, 3.2)]}


def _body(rng, kind, x, y, s, t):
    """A body with its neck at (x, y): both sides, a little different; it breathes."""
    v = rng.uniform
    up = 0.02 * math.sin(t + v(0, TAU))
    lean = v(-0.10, 0.10)
    sides = []
    for q in (-1, 1):
        w, d = v(0.92, 1.08), v(-0.05, 0.05)
        P = [(a[0] * w * (1 + up * 0.5) * q, a[1] * (1 + 0.3 * d) + (d + up) * min(1.0, a[0]), *a[2:]) for a in BODIES[kind]]
        P = _bend(P)
        sides.append(P + [(P[-1][0], 9.0)])                                   # down to the foot of the page
    return [(x + (a + lean * b * 0.25) * s, y + b * s) for a, b in sides[0][::-1] + sides[1][1:]]


def _scribble(rng, kind, t):
    """A scribble about 1 high and 0.8 wide round (0, 0), as a list of points."""
    v, ch = rng.uniform, rng.choice
    p = [v(0, TAU) for _ in range(12)]
    s = ch([-1, 1])
    n = {"ball": ch([7, 9, 11]), "nest": ch([10, 13, 16]), "wild": ch([9, 11, 13]), "zig": ch([9, 11, 13]), "whirl": ch([7, 9]), "loops": ch([13, 16, 19])}[kind]
    N = n * 34
    out = []
    a0, wide = v(0, math.pi), v(0.72, 0.92)
    for i in range(N + 1):
        u = i / N
        a = TAU * n * u * s + p[0]
        w1, w2, w3 = math.sin(TAU * 2 * u + p[1] + t), math.sin(TAU * 3 * u + p[2] - t), math.sin(TAU * 5 * u + p[3] + t)
        if kind == "ball":                                                    # hoops that turn, as round a globe
            f, r, q = a0 + TAU * 1.5 * u + 0.20 * w2 + 0.10 * math.sin(t + p[4]), 0.48 + 0.035 * w3, 0.26 + 0.20 * math.sin(TAU * 1.5 * u + p[5] + t * 0)
            x, y = r * math.cos(a), q * math.sin(a)
            x, y = x * math.cos(f) - y * math.sin(f), x * math.sin(f) + y * math.cos(f)
            x *= wide + 0.06
        elif kind == "nest":                                                  # round and round, near the edge
            r = 0.40 + 0.09 * w1 + 0.045 * w3
            x, y = r * wide * math.cos(a) + 0.045 * w2, (r + 0.05) * math.sin(a) + 0.04 * w1
        elif kind == "wild":
            f, r = 1.9 * w1 + 0.8 * w3, 0.40 + 0.10 * w2
            x, y = r * math.cos(a) * 1.05, r * math.sin(a) * (0.62 + 0.38 * w3)
            x, y = (x * math.cos(f) - y * math.sin(f)) * 0.92, x * math.sin(f) + y * math.cos(f)
        elif kind == "zig":                                                   # to and fro, from top to bottom and back
            h = math.cos(TAU * u + p[5] * 0) * 0.47
            r = math.sqrt(max(0.02, 0.25 - h * h)) * wide * 1.02 * (1 + 0.12 * w3)
            x, y = r * math.sin(a) + 0.02 * w1, -h + 0.05 * math.cos(a * 0.5 + p[6]) + 0.02 * w2
        elif kind == "whirl":                                                 # from the middle outwards
            r = 0.03 + 0.43 * u ** 0.75 + 0.035 * w2 + 0.022 * w3
            x, y = r * wide * math.cos(a + 0.25 * math.sin(t)), r * 1.04 * math.sin(a + 0.25 * math.sin(t))
        else:                                                                 # a real tangle: small and large rounds, wherever the hand goes
            b, z = TAU * u + p[7], 0.5 + 0.5 * math.sin(TAU * 4 * u + p[8])
            r = 0.17 + 0.20 * z
            x, y = 0.25 * (1 - z * 0.7) * math.cos(b + 0.8 * w2) + r * math.cos(a) + 0.03 * w3, 0.28 * (1 - z * 0.7) * math.sin(b * 2 + p[9]) + r * 1.12 * math.sin(a + 0.5 * w1) + 0.03 * w2
        out.append((x, y))
    x, y = out[-1]                                                            # the pen leaves with a flick
    dx, dy = x - out[-4][0], y - out[-4][1]
    k = 0.10 / (math.hypot(dx, dy) + 1e-6)
    for i in range(1, 9):
        q = i / 8
        out.append((x + dx * k * q * 1.6 + 0.03 * q * q, y + dy * k * q * 1.6 * (1 - 0.35 * q)))
    return out


def _people(rng, W, H, lay):
    """[(x, y of the neck, size)], from the back to the front."""
    v, m = rng.uniform, min(W, H)
    A = W / H
    if lay == "one":
        return [(W / 2, H * 0.62, min(H * 0.34, W * 0.36))]
    if lay == "pair":
        s = min(H * 0.29, W * 0.25)
        d = s * v(0.86, 1.10)
        return [(W / 2 + d * rng.choice([-1, 1]) * 1.0, H * v(0.50, 0.55), s * 0.94)] + [(W / 2, H * 0.68, s)] if rng.random() < 0.0 else sorted([(W / 2 - d, H * v(0.52, 0.66), s), (W / 2 + d, H * v(0.52, 0.66), s * v(0.88, 1.0))], key=lambda q: q[1])
    rows = max(2, round({"crowd": 2.7, "row": 1}[lay] * max(1.0, (1 / A) ** 0.75))) if lay == "crowd" else max(1, round(1 / A * 0.9))
    out = []
    if lay == "row":
        s = min(H / rows * 0.24, W * 0.19)
        n = max(2, round(W / (s * 2.05)))
        for j in range(rows):
            for i in range(n):
                out.append((W * (i + 0.5) / n + v(-0.08, 0.08) * s, H * (j + 1) / rows - s * v(1.05, 1.75), s * v(0.88, 1.02)))
        return sorted(out, key=lambda q: q[1])
    for j in range(rows):
        f = j / max(1, rows - 1)
        s = m * (0.105 + 0.052 * f) * min(1.0, max(0.75, A))
        n = max(2, round(W / (s * 2.05)))
        base = H * (0.30 + 0.52 * f)
        for i in range(n + 1):
            out.append((W * (i + (0.0 if j % 2 else 0.5)) / n + v(-0.18, 0.18) * s, base + v(-0.30, 0.30) * s, s * v(0.9, 1.08)))
    return sorted(out, key=lambda q: q[1])


def scribble_heads(rng, W, H, pal=None):
    ch = rng.choice
    want = params.get().background
    P = [r for r in ROOMS if (luminance(r[1]) < 0.05 if want == "dark" else luminance(r[1]) > 0.7 if want in ("white", "light") else True)] or ROOMS
    nm, bg, wear, pens = ch(P)
    bg = "#FFFFFF" if want == "white" else bg
    far = lambda a, b: sum(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (1, 3, 5))
    wear = [c for c in wear if far(c, bg) > 90]
    lay = ch(["crowd", "crowd", "crowd", "row", "row", "pair", "one", "panels", "panels"])
    look = ch(["flat", "flat", "flat", "dither", "dither", "inks"]) if nm not in ("Black And White", "Chalk") else ch(["flat", "dither"])
    if look == "inks" and lay in ("crowd", "panels"):                         # a crowd in clear inks would be mud
        lay = ch(["row", "row", "pair"])
    m, t = min(W, H), 0.0
    sheet = 0 if anim.t() is None else int(anim.t() * max(1, round(DRAWN * anim.seconds())) + 1e-6)          # which drawing of the video this is
    page = _page(W, H)
    doc = Doc(W, H, bg)
    cells = [(0, 0, W, H, lay, bg)]
    if lay == "panels":                                                       # one to a panel, every panel in its own colour
        k = ch([1, 2, 2]) if 0.6 < W / H < 1.7 else ch([1, 2])
        ny = max(1, round(k * max(1, H / W * 1.1)))
        nx = max(2, round(W / (H / ny) * 1.15))
        G = [bg] + wear
        last, above = None, []
        cells = []
        for j in range(ny):
            row = []
            for i in range(nx):
                c = ch([q for q in G if q != last and (j == 0 or q != above[i])] or G)
                last = c
                row.append(c)
                cells.append((W * i / nx, H * j / ny, W / nx, H / ny, "one", c))
            above = row
    kinds, tangles = list(BODIES), ["ball", "ball", "nest", "nest", "wild", "wild", "loops", "loops", "loops", "zig", "whirl"]
    if look == "inks":
        bg = doc.background = "#FFFFFF" if want == "white" else "#F7F2E8"
        wear, pens = ch([(["#00AEEF", "#EC008C", "#FFE600"], ["#1A1420"]), (["#FF48B0", "#0078BF", "#FFE800"], ["#1C1A3A"]), (["#FF6C2F", "#00A3A8", "#FFE800"], ["#14202A"])])
    plates = {c: [] for c in wear}
    folk = []
    for x0, y0, w, h, how, g in cells:
        box = _clip(_polys([[(x0 - 0.3, y0 - 0.3), (x0 + w + 0.3, y0 - 0.3), (x0 + w + 0.3, y0 + h + 0.3), (x0 - 0.3, y0 + h + 0.3)]]), page, AND)
        if len(cells) > 1:
            doc.layer("Panels")
            _put(doc, "Panels", box, g)
        prev = []
        for x, y, s in _people(rng, w, h, how):
            near = [c for (a, b, r, c) in prev if math.hypot(a - x, (b - y) * 0.8) < 2.7 * s]
            pool = [c for c in wear if far(c, g) > 110] or [c for c in wear if c != g] or wear
            c = ch([q for q in pool if q not in near] or [q for q in pool if q not in near[-2:]] or pool)
            pen = [q for q in pens if far(q, g) > 170 and q != c] or sorted(pens + ["#FFFFFF", "#14120F"], key=lambda q: -far(q, g))[:1]
            pen = [q for q in pen if all(far(q, z) > 170 for z in near)] or sorted(pens + ["#FFFFFF", "#14120F"], key=lambda q: -min([far(q, z) for z in near] + [far(q, g)]))[:1]
            prev.append((x, y, s, c))
            folk.append((x + x0, y + y0, s, c, ch(pen), ch(kinds), ch(tangles), box, rng.getrandbits(30)))
    import random
    one = look != "inks"
    shade = {}
    px = max(m / 300, math.sqrt(W * H / 160000))
    for i, (x, y, s, c, pen, kind, tangle, box, seed) in enumerate(folk):
        r = random.Random(seed)
        B = _clip(_polys([_body(r, kind, x, y, s, t)]), box, AND)
        if one:
            L = "People"
            doc.layer(L)
            _put(doc, L, B, c)
            if look == "dither" and B:                                        # the colour deepens downwards, in small squares
                deep = shade.setdefault(c, mix(c, min([bg] + wear, key=luminance) if luminance(c) > 0.05 else "#FFFFFF", 0.62 if luminance(c) > 0.05 else 0.35))
                _fade(doc, L, B, deep, y + s * 0.05, y + s * 2.1, px, W, H)
        else:
            plates[c].extend(B)
    if not one:
        doc.layer("Inks")
        R = [_union(plates[c]) for c in wear]
        for k in range(1, 8):
            on, off = [R[i] for i in range(3) if k >> i & 1], [R[i] for i in range(3) if not k >> i & 1]
            Q = on[0]
            for z in on[1:]:
                Q = _clip(Q, z, AND) if Q and z else []
            for z in off:
                Q = _clip(Q, z, SUB) if Q else []
            _put(doc, "Inks", Q, _blend(bg, wear, k, "multiply"))
    # the heads: drawn when all who stand behind are there, so that every scribble is whole
    for i, (x, y, s, c, pen, kind, tangle, box, seed) in enumerate(folk):
        r = random.Random(seed + 1)
        size, a, w = s * r.uniform(1.02, 1.22), r.uniform(-0.25, 0.25), r.choice([0.017, 0.021, 0.026])
        up = {"roll": 0.44, "coat": 0.14, "hood": 0.26, "puff": 0.28, "jacket": 0.12}.get(kind, 0.16)
        cy = y - size * 0.5 - s * (up - 0.10)
        r = random.Random(seed * 1009 + sheet)                                # each picture of a video is a new drawing by the same hand
        if anim.t() is not None:
            a += r.uniform(-0.09, 0.09)
            size *= r.uniform(0.95, 1.05)
            cy += r.uniform(-0.03, 0.03) * s
            x += r.uniform(-0.03, 0.03) * s
        S = _scribble(r, tangle, 0.0)
        pts = [(x + (p * math.cos(a) - q * math.sin(a)) * size, cy + (p * math.sin(a) + q * math.cos(a)) * size) for p, q in S]
        w = max(m * 0.0022, size * w * (r.uniform(0.92, 1.10) if anim.t() is not None else 1))
        doc.add("Heads", Shape(polygon(pts, closed=False), fill=None, stroke=pen, width=w, cap="round", join="round"))
    n = len(folk)
    say = "Portrait" if n == 1 else "Couple" if lay == "pair" else "Panel Portraits" if lay == "panels" else "Crowd" if lay == "crowd" else "Friends"
    how = {"flat": "Flat Color Silhouettes", "dither": "Dithered Pixel Shading", "inks": "Riso Overprint Ink"}[look]
    title = f"Scribble Head People {say}, Faceless Figures With Tangled Line Heads, {how}, {nm if one else 'CMYK'} Colors, Modern Abstract Mental Health Concept Art"
    inf = _out("scribble_heads", f"Scribble Head {say}", title, [f"Scribble Head {say}", "Faceless Tangled Mind People", "Abstract Line Head Figures"], "People in flat colour with a scribble for a head.",
               ["people", "scribble", "faceless", "silhouette", "doodle", "tangled", "mind", "thoughts", "mental health", "anxiety", "line art", "portrait", "crowd", "modern", "psychology", "confusion"], (wear + pens)[:3], bg)
    inf["own_page"] = True
    return doc, inf


def _fade(doc, L, B, c, y0, y1, px, W, H):
    """Squares of another colour inside B, more of them from y0 down to y1."""
    from .overprint import SC
    from PIL import Image, ImageDraw
    import pyclipper as pc
    xs, ys = [p[0] / SC for r in B for p in r], [p[1] / SC for r in B for p in r]
    i0, i1, j0, j1 = max(0, math.floor(min(xs) / px)), math.ceil(min(W, max(xs)) / px), max(0, math.floor(min(ys) / px)), math.ceil(min(H, max(ys)) / px)
    if i1 <= i0 or j1 <= j0:
        return
    im = Image.new("L", (i1 - i0, j1 - j0), 0)
    d = ImageDraw.Draw(im)
    for r in sorted(B, key=lambda r: -abs(pc.Area(r))):
        d.polygon([(a / SC / px - i0 - 0.5, b / SC / px - j0 - 0.5) for a, b in r], fill=255 if pc.Orientation(r) else 0)
    M = np.asarray(im) > 0
    P = np.pad(M, 1)
    M = M & P[:-2, 1:-1] & (P[2:, 1:-1] | (np.arange(j0, j1)[:, None] >= math.floor(H / px) - 1)) & (P[1:-1, :-2] | (np.arange(i0, i1) <= 0)) & (P[1:-1, 2:] | (np.arange(i0, i1) >= math.floor(W / px) - 1))
    v = np.clip(((np.arange(j0, j1) + 0.5) * px - y0) / (y1 - y0), 0, 1)[:, None]
    th = np.tile(BAYER, ((j1 // 8) + 2, (i1 // 8) + 2))[j0:j1, i0:i1]
    A = np.where(M & (v > th * 0.98 + 0.02), 0, -1)
    if (A >= 0).any():
        blit(doc, L, A, i0 * px, j0 * px, px, [c])


# ---------------------------------------------------------------- light in slots
LIGHT = [("Electric Blue", ["#000004", "#04063A", "#0A1590", "#1F3BE8", "#4A86FF", "#8AC8FF", "#D8F2FF"]), ("Electric Blue", ["#000004", "#04063A", "#0A1590", "#1F3BE8", "#4A86FF", "#8AC8FF", "#D8F2FF"]), ("Ultraviolet", ["#040008", "#16043A", "#3C0F9A", "#7A2BF0", "#B06AFF", "#E0B0FF", "#FFF0FF"]),
         ("Radioactive Green", ["#000400", "#021F0A", "#065A1E", "#12A83A", "#5AF05A", "#B8FF8A", "#F4FFE0"]), ("Infrared", ["#060000", "#2A0208", "#7A0A14", "#E0281E", "#FF7A3C", "#FFC07A", "#FFF4DC"]), ("Amber", ["#050200", "#261002", "#6A3204", "#C87A0A", "#FFB42A", "#FFDE7A", "#FFFBE4"]),
         ("Ice", ["#02040A", "#0A1A2E", "#1F4A6A", "#4A90B0", "#90D0E0", "#D0F4F8", "#FFFFFF"]), ("Hot Pink", ["#060004", "#2A0420", "#7A0A5A", "#E01F9A", "#FF6AC0", "#FFB0DC", "#FFF0F8"]), ("Aurora", ["#02030C", "#0A1450", "#1F3BC8", "#1FB0D8", "#4AF0B0", "#C0FFA8", "#FAFFE8"])]


def glow_slots(rng, W, H, pal=None):
    ch, v = rng.choice, rng.uniform
    m = min(W, H)
    px = max(m / 360, math.sqrt(W * H / 200000))
    cols, rows = math.ceil(W / px), math.ceil(H / px)
    lay = ch(["bars", "bars", "bars", "poles", "poles", "tiles", "tiles"])
    nm, C = ch(LIGHT)
    two = ch([None, None, None, None, ch(LIGHT)[1]])
    live, T = anim.t() is not None, anim.t() or 0.0
    flip = lay == "poles"
    A, B = (rows, cols) if flip else (cols, rows)                             # along a slot, across the slots
    M = min(cols, rows)
    edge = round(M * 0.045)
    cell = M * v(0.052, 0.085) if lay != "tiles" else M * v(0.10, 0.16)
    n = max(4, round((B - 2 * edge) / cell))
    y = (np.arange(B) + 0.5 - edge) / (B - 2 * edge) * n                      # which slot, and where in it
    yi = np.clip(np.floor(y).astype(int), 0, n - 1)
    q = y - yi
    size = (B - 2 * edge) / n
    x = (np.arange(A) + 0.5) / M
    long = A / M
    # slots that stand open to the next one: they go and come in a video
    turns = anim.per_loop(14) if live else 1
    doors = np.zeros(n + 1)
    if lay != "tiles":
        spots = [(v(0, n), v(1.0, 2.6) * max(1, n / 13), v(0, TAU), v(-0.35, 0.35)) for _ in range(max(1, round(n / 6)))]
        for i in range(1, n):
            z = max((1 - (abs(i - a) / r) ** 2) * 0.9 + 0.75 * math.sin(TAU * turns * T + p) + e for a, r, p, e in spots)
            doors[i] = np.clip(z * 2.2, 0, 1)
            doors[i] = doors[i] ** 2 * (3 - 2 * doors[i])
    # the light: lumps that wander along each slot
    k_ = lambda lo, hi: [(max(1, round(v(lo, hi) * long)), ch([-1, 1]), v(0, TAU), v(0.5, 1.0)) for _ in range(4)]
    G, S = np.zeros((n, A)), np.zeros((n, A))
    goes = anim.per_loop(11) if live else 1
    for i in range(n):
        for a, d, p, h in k_(1.0, 4.6):
            G[i] += h * np.sin(TAU * a * x / long / 1.0 + p + d * TAU * goes * T + 0.5 * np.sin(TAU * x / long * 2 + p * 3 + TAU * T * goes))
        for a, d, p, h in k_(0.5, 1.6):
            S[i] += h * np.sin(TAU * a * x / long + p + d * TAU * goes * T)
    G /= 2.0
    S = S / 3.0
    ends = np.exp(-x / 0.10) + np.exp(-(long - x) / 0.10)                     # it gathers at both ends
    up, dn = doors[yi], doors[yi + 1]
    s_ = lambda a: a * a * (3 - 2 * a)
    wu, wd = np.where(q < 0.5, s_(0.5 - q), 0) * up, np.where(q > 0.5, s_(q - 0.5), 0) * dn
    a_, b_ = np.maximum(yi - 1, 0), np.minimum(yi + 1, n - 1)
    mixd = lambda Z: Z[yi] * (1 - wu - wd)[:, None] + Z[a_] * wu[:, None] + Z[b_] * wd[:, None]
    X = np.broadcast_to(x, (B, A))
    if lay != "tiles":
        wob = 0.10 * np.sin(TAU * (np.arange(B)[:, None] / M * 3.1) + X * 9 + TAU * T * goes)
        F = mixd(G) + 0.9 * ends * (0.6 + 0.4 * np.sin(yi * 2.4))[:, None] + wob
        Q = mixd(S)
        bow = np.where(q < 0.5, (0.5 - q) * (1 - up), (q - 0.5) * (1 - dn)) * 2
        F = F - 0.34 * (bow ** 2)[:, None]                                    # round lumps, not blocks
    # how far from the glass, in cells
    far = lambda open_, d: d * size - max(1.0, size * 0.07) * (1 - open_) + np.clip(open_ - 0.93, 0, 1) * 900      # the wall gets thin, then it is gone
    dy = np.minimum(far(up, q), far(dn, 1 - q))[:, None]
    dx = np.minimum(np.arange(A) + 0.5 - edge, A - edge - np.arange(A) - 0.5)[None]
    R = size * 0.24
    ax, ay = np.clip(R - dx, 0, None), np.clip(R - dy, 0, None)
    D = np.where((ax > 0) & (ay > 0), R - np.hypot(ax, ay), np.minimum(dx, dy))
    if lay == "tiles":                                                        # soft lights that glide from place to place in their row
        L = np.full((B, A), 0.0)
        w = size * 0.80
        for i in range(n):
            c0 = max(2, round(long * M / size * 0.42))
            row = yi == i
            yy = (q[row] - 0.5)[:, None] * size
            for j in range(c0):
                p, f, h = v(0, TAU), ch([1, 1, 2]), v(0.35, 1.0)
                cx = (0.09 + 0.82 * (j + 0.5) / c0 + 0.34 / c0 * math.sin(TAU * f * goes * T + p) * 1.6) * A
                lit = h * (0.62 + 0.38 * math.sin(TAU * goes * T + p * 2.3))
                wide = w * (1 + 0.35 * abs(math.cos(TAU * f * goes * T + p)))
                u = np.maximum(np.abs(np.arange(A)[None] + 0.5 - cx) - wide / 2 + w * 0.22, 0)
                o = np.maximum(np.abs(yy) - w / 2 + w * 0.22, 0)
                d = np.hypot(u, o) - w * 0.22
                L[row] = np.maximum(L[row], lit * np.clip(0.5 - d / (size * 0.10), 0, 1) + 0.24 * lit * np.exp(-np.clip(d, 0, None) / (size * 0.22)))
        lum = np.clip(L * 0.86 + 0.02, 0, 1)
    else:
        inside = D > 0
        e = np.clip(F / 0.09 + 0.5, 0, 1)
        rim = np.exp(-(np.abs(F - 0.05) / 0.055) ** 2)                        # a bright skin round each lump
        base = 0.17 + 0.16 * Q
        lum = base * (1 - e) + (0.60 + 0.16 * np.clip(F, 0, 1.2) + 0.08 * Q) * e + 0.24 * rim
        glass = np.exp(-(np.clip(D - 0.6, 0, None) / 1.1) ** 2)
        lum = np.where(inside, np.clip(np.maximum(lum, glass * (0.40 + 0.38 * e)), 0.03, 1), 0)
    if flip:
        lum = lum.T
    th = np.tile(BAYER, (rows // 8 + 2, cols // 8 + 2))[:rows, :cols]
    N = len(C)
    K = np.clip(np.floor(lum * (N - 1) + th * 0.998), 0, N - 1).astype(int)
    ramp = list(C)
    if two:                                                                   # a second light from the other side
        side = np.linspace(0, 1, cols)[None] * 0.8 + np.linspace(0, 1, rows)[:, None] * 0.2
        K = np.where((side > np.roll(th, 3, 1) * 0.6 + 0.2) & (K > 0), K + N, K)
        ramp += list(two)
    doc = Doc(W, H, C[0])
    doc.layer("Light")
    blit(doc, "Light", K, 0, 0, px, ramp)
    say = {"bars": "Glowing Light Bars", "poles": "Glowing Light Columns", "tiles": "Glowing Light Tiles"}[lay]
    title = f"{say} In {nm}, Hologram Light Installation, Liquid Glow In Glass Slots, Dithered Digital Texture, Futuristic Abstract Background"
    inf = _out("glow_slots", f"{nm} {say}", title, [f"{nm} {say}", "Hologram Glow Pattern", "Futuristic Light Background"], "Soft light that wanders through rows of glass slots.",
               ["glow", "light", "hologram", "neon", "bars", "futuristic", "digital", "dither", "technology", "cyber", "installation", "data", "liquid", "sci fi", nm.lower()], [C[3], C[5], C[2]], C[0])
    inf["own_page"] = True
    return doc, inf


STYLES = {"scribble_heads": "People with scribble heads", "glow_slots": "Glowing light slots and tiles"}
GENERATORS = {"scribble_heads": scribble_heads, "glow_slots": glow_slots}
