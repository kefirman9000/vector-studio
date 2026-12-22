"""More from the late December references (own designs, general techniques):
  duo_rooms    - furniture, plants and small things in two inks and thin outlines, scattered in isometric view
  icon_collage - big cut-paper shapes with patterns and shadows, clouds, and white line icons on top
  stair_palace - a mirrored palace of patterned blocks, stairs and round openings
  robe_figure  - a figure seen from behind in a robe of woven bands, in front of a wall of the same bands
  pop_lounge   - a flat lounge scene in five bright colours: lamp, bottle, leaves and a figure in profile"""
import math

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _ell, _out, _page, _polys, _put, _rot
from .geoart12 import Kit, _join
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart3 import _rect
from .geoart5 import _off
from .overprint import SC
from .retro3d import seal

import pyclipper as pc


# ---------------------------------------------------------------- two-ink isometric things
DUO = [("#FFFFFF", "#FF1A12", "#1206F5"), ("#FFF7EC", "#FF5A36", "#143C8C"), ("#FFFFFF", "#FF7FB4", "#0F6B4F"), ("#FFFBEF", "#F7B500", "#3B1C8C"), ("#F4FAFF", "#FF6A4D", "#0B5563"), ("#FFF4F6", "#F0356B", "#2A1470")]


def duo_rooms(rng, W, H, pal=None, theme="home"):
    paper, red, blue = rng.choice(DUO)
    doc = Doc(W, H, paper)
    doc.layer("Things")
    m = min(W, H)
    k = Kit(doc, "Things", blue)
    page = _page(W, H)
    X, Y = W / m, H / m
    lw = 0.0022
    C30 = math.cos(math.pi / 6)
    st = {"x": 0, "y": 0, "s": 1, "d": 1}

    def iso(x, y, z=0.0):
        return st["x"] + st["d"] * (x - y) * C30 * st["s"], st["y"] + ((x + y) * 0.5 - z) * st["s"]

    def face(pts, c, line=True):
        P = k.poly(pts)
        if line:
            k.put(_off(P, lw * m / 2, pc.JT_ROUND), blue)
            k.put(_off(P, -lw * m / 2), c)
        else:
            k.put(P, c)

    def wire(pts, w=1.0, c=None, closed=False):
        k.put(pen(k, pts, lw * w, closed), c or blue)

    def box(x, y, z, w, d, h, top=paper, left=paper, right=blue):
        """x to the lower right, y to the lower left; the two sides we see are at x + w and y + d."""
        face([iso(x, y + d, z), iso(x + w, y + d, z), iso(x + w, y + d, z + h), iso(x, y + d, z + h)], left)
        face([iso(x + w, y, z), iso(x + w, y + d, z), iso(x + w, y + d, z + h), iso(x + w, y, z + h)], right)
        face([iso(x, y, z + h), iso(x + w, y, z + h), iso(x + w, y + d, z + h), iso(x, y + d, z + h)], top)

    def disc(x, y, z, r, c, line=True):
        face([iso(x + r * math.cos(t), y + r * math.sin(t), z) for t in (TAU * i / 48 for i in range(48))], c, line)

    def cyl(x, y, z, r, h, top=paper, side=red):
        a = [iso(x + r * math.cos(t), y + r * math.sin(t), z) for t in (TAU * i / 48 for i in range(48))]
        b = [iso(x + r * math.cos(t), y + r * math.sin(t), z + h) for t in (TAU * i / 48 for i in range(48))]
        l, r_ = min(a), max(a)
        lb, rb = min(b), max(b)
        body = _join(k.poly(a) + k.poly(b) + k.poly([l, r_, rb, lb]))
        k.put(_off(body, lw * m / 2, pc.JT_ROUND), blue)
        k.put(_off(body, -lw * m / 2), side)
        face(b, top)

    def leafy(x, y, s, kind=None):
        """A tuft of leaves standing at a point of the page."""
        kind = kind or rng.choice(["blades", "round", "coral", "fan"])
        c1, c2 = rng.sample([red, blue, paper], 2)
        if kind in ("blades", "fan"):
            n = 7
            for q in sorted(range(n), key=lambda v: -abs(v - (n - 1) / 2)):
                a = (q - (n - 1) / 2) * (0.36 if kind == "blades" else 0.42)
                L, w = s * (1.0 - 0.07 * abs(q - 3)), s * (0.12 if kind == "blades" else 0.17)
                P = _rot([(x + w * math.sin(math.pi * t) * (1.35 - t * 0.7), y - L * t) for t in (i / 14 for i in range(15))] + [(x - w * math.sin(math.pi * t) * (1.35 - t * 0.7), y - L * t) for t in (1 - i / 14 for i in range(15))], a, x, y)
                face(P, c1 if q % 2 else c2)
        elif kind == "round":
            for q, (dx, dy) in enumerate(((-0.38, -0.42), (0.36, -0.36), (0.02, -0.72), (-0.22, -0.95), (0.3, -0.92))):
                wire([(x, y), (x + dx * s * 0.5, y + dy * s * 0.7), (x + dx * s, y + dy * s)])
                face([(x + dx * s + s * 0.17 * math.cos(t), y + dy * s + s * 0.2 * math.sin(t)) for t in (TAU * i / 30 for i in range(30))], [red, blue, paper][q % 3])
        else:
            L = [((x, y), (x - s * 0.05, y - s * 0.75)), ((x - s * 0.02, y - s * 0.3), (x + s * 0.3, y - s * 0.62)), ((x - s * 0.02, y - s * 0.38), (x - s * 0.34, y - s * 0.66)), ((x + s * 0.18, y - s * 0.5), (x + s * 0.16, y - s * 0.8)), ((x - s * 0.22, y - s * 0.55), (x - s * 0.2, y - s * 0.86))]
            P = _join([r for a, b in L for r in pen(k, [a, b], s * 0.13)])
            k.put(_off(P, lw * m / 2, pc.JT_ROUND), blue)
            k.put(_off(P, -lw * m / 2), red if c1 == paper else c1)

    # ------------------------------------------------ things; each about one unit wide, standing on z = 0
    def chair():
        a, b = rng.sample([red, paper, blue], 2)
        for x, y in ((0, 0), (0.42, 0), (0, 0.42)):
            box(x, y, 0, 0.06, 0.06, 0.45)
        box(0, 0, 0.45, 0.06, 0.06, 0.55)
        box(0, 0.42, 0.45, 0.06, 0.06, 0.55)
        for z in (0.62, 0.84):
            box(0, 0.06, z, 0.05, 0.36, 0.12, a, a, blue)
        box(0.42, 0.42, 0, 0.06, 0.06, 0.45)
        box(0, 0, 0.45, 0.48, 0.48, 0.06, b if b != blue else red)

    def table():
        for x, y in ((0, 0), (0.94, 0), (0, 0.54), (0.94, 0.54)):
            box(x, y, 0, 0.06, 0.06, 0.55)
        c = rng.choice([paper, red])
        box(0, 0, 0.55, 1.0, 0.6, 0.06, c)
        q = rng.choice(["books", "cup", "bowl", "lamp"])
        if q == "books":
            for i in range(3):
                box(0.2 + 0.02 * i, 0.15, 0.61 + i * 0.06, 0.34, 0.24, 0.055, [red, paper, blue][i] if c != red or i else paper, paper, blue)
        elif q == "cup":
            cyl(0.3, 0.3, 0.61, 0.07, 0.12, blue, paper if c == red else red)
            cyl(0.62, 0.24, 0.61, 0.05, 0.24, paper, blue)
        elif q == "bowl":
            cyl(0.45, 0.3, 0.61, 0.17, 0.08, blue, paper if c == red else red)
            for dx, dy in ((-0.06, 0), (0.06, 0.02), (0, 0.07)):
                u, v = iso(0.45 + dx, 0.3 + dy, 0.75)
                face([(u + 0.06 * st["s"] * math.cos(t), v + 0.06 * st["s"] * math.sin(t)) for t in (TAU * i / 24 for i in range(24))], red if c != red else paper)
        else:
            u, v = iso(0.5, 0.3, 0.61)
            cyl(0.5, 0.3, 0.61, 0.09, 0.03, paper, blue)
            wire([(u, v - 0.02 * st["s"]), (u, v - 0.3 * st["s"])], 3)
            s = st["s"]
            face([(u - 0.07 * s, v - 0.46 * s), (u + 0.07 * s, v - 0.46 * s), (u + 0.17 * s, v - 0.26 * s), (u - 0.17 * s, v - 0.26 * s)], red if c != red else paper)

    def stool():
        for q in range(3):
            t = q * TAU / 3 + 0.4
            u, v = iso(0.25 + 0.17 * math.cos(t), 0.25 + 0.17 * math.sin(t), 0.42)
            a, b = iso(0.25 + 0.22 * math.cos(t), 0.25 + 0.22 * math.sin(t), 0)
            wire([(u, v), (a, b)], 5)
        cyl(0.25, 0.25, 0.42, 0.24, 0.05, rng.choice([paper, red]), blue)

    def shelf():
        w, d, h = 1.0, 0.32, 1.25
        face([iso(0, 0, 0), iso(0, d, 0), iso(0, d, h), iso(0, 0, h)], blue)
        face([iso(0, d, 0), iso(w, d, 0), iso(w, d, h), iso(0, d, h)], paper)
        t = 0.05
        for r in range(3):
            z0, z1 = t + r * (h - t) / 3, (r + 1) * (h - t) / 3
            for c in range(2):
                x0, x1 = t + c * (w - t) / 2, (c + 1) * (w - t) / 2
                Q = [iso(x0, d, z0), iso(x1, d, z0), iso(x1, d, z1), iso(x0, d, z1)]
                face(Q, blue)
                q = rng.choice(["books", "books", "pot", "cat", "box"])
                if q == "books":
                    x = x0 + 0.02
                    while x < x1 - 0.07:
                        ww, hh = rng.uniform(0.035, 0.07), rng.uniform(0.6, 0.92) * (z1 - z0)
                        face([iso(x, d, z0), iso(x + ww, d, z0), iso(x + ww, d, z0 + hh), iso(x, d, z0 + hh)], rng.choice([red, red, paper]))
                        x += ww + (0.012 if rng.random() < 0.8 else 0.07)
                elif q == "box":
                    face([iso(x0 + 0.08, d, z0), iso(x1 - 0.08, d, z0), iso(x1 - 0.08, d, z0 + 0.2), iso(x0 + 0.08, d, z0 + 0.2)], red)
                    u, v = iso((x0 + x1) / 2, d, z0 + 0.1)
                    k.put(k.ell(u, v, 0.02 * st["s"]), paper)
                else:
                    u, v = iso((x0 + x1) / 2, d, z0)
                    s = st["s"]
                    if q == "pot":
                        leafy(u, v - 0.1 * s, 0.17 * s, "blades")
                        face([(u - 0.06 * s, v - 0.13 * s), (u + 0.06 * s, v - 0.13 * s), (u + 0.045 * s, v - 0.01 * s), (u - 0.045 * s, v - 0.01 * s)], paper)
                    else:
                        P = _join(k.ell(u, v - 0.09 * s, 0.085 * s, 0.09 * s) + k.ell(u, v - 0.21 * s, 0.062 * s) + k.poly([(u - 0.06 * s, v - 0.2 * s), (u - 0.055 * s, v - 0.31 * s), (u, v - 0.25 * s), (u + 0.055 * s, v - 0.31 * s), (u + 0.06 * s, v - 0.2 * s)]))
                        k.put(P, red)
                        for z in (-1, 1):
                            k.put(k.ell(u + z * 0.024 * s, v - 0.215 * s, 0.009 * s), paper)
        face([iso(w, 0, 0), iso(w, d, 0), iso(w, d, h), iso(w, 0, h)], blue)
        face([iso(0, 0, h), iso(w, 0, h), iso(w, d, h), iso(0, d, h)], red)
        cyl(0.22, 0.16, h, 0.07, 0.14, blue, paper)
        u, v = iso(0.72, 0.16, h + 0.1)
        leafy(u, v, 0.3 * st["s"])
        cyl(0.72, 0.16, h, 0.08, 0.12, paper, blue)

    def cabinet():
        box(0, 0, 0.16, 1.15, 0.42, 0.5, red, paper, blue)
        for x, y in ((0.08, 0.38), (1.07, 0.38), (1.07, 0.06)):
            u, v = iso(x, y, 0.16)
            wire([(u, v), (u, v + 0.15 * st["s"])], 4)
        for x in (0.385, 0.77):
            wire([iso(x, 0.42, 0.16), iso(x, 0.42, 0.66)])
        for x in (0.33, 0.44, 0.83):
            u, v = iso(x, 0.42, 0.42)
            k.put(k.ell(u, v, 0.018 * st["s"]), red)
        q = rng.choice(["player", "vase", "radio"])
        if q == "player":
            box(0.3, 0.06, 0.66, 0.46, 0.32, 0.07, paper)
            disc(0.5, 0.22, 0.731, 0.13, blue)
            disc(0.5, 0.22, 0.732, 0.04, red)
            wire([iso(0.7, 0.12, 0.74), iso(0.66, 0.28, 0.74), iso(0.6, 0.27, 0.74)], 2)
        elif q == "vase":
            u, v = iso(0.35, 0.2, 0.85)
            leafy(u, v, 0.42 * st["s"])
            cyl(0.35, 0.2, 0.66, 0.08, 0.2, blue, paper)
        else:
            box(0.35, 0.1, 0.66, 0.42, 0.18, 0.26, paper, paper, blue)
            u, v = iso(0.48, 0.28, 0.79)
            face([iso(0.48 + 0.08 * math.cos(t), 0.28, 0.79 + 0.08 * math.sin(t)) for t in (TAU * i / 30 for i in range(30))], red)
            wire([iso(0.62, 0.28, 0.85), iso(0.74, 0.28, 0.85)], 2)
            wire([iso(0.62, 0.28, 0.76), iso(0.74, 0.28, 0.76)], 2)

    def sofa():
        c = rng.choice([red, red, paper])
        box(0, 0, 0.08, 0.2, 1.25, 0.6, c, c, blue)
        box(0.2, 0, 0.08, 0.5, 0.16, 0.42, c, c, blue)
        for y in (0.16, 0.625):
            box(0.2, y, 0.08, 0.5, 0.465, 0.24, paper if c == red else red, c, blue)
        box(0.2, 1.09, 0.08, 0.5, 0.16, 0.42, c, c, blue)
        u, v = iso(0.32, 0.4, 0.46)
        s = st["s"]
        face(_rot([(u - 0.12 * s, v - 0.1 * s), (u + 0.12 * s, v - 0.1 * s), (u + 0.12 * s, v + 0.1 * s), (u - 0.12 * s, v + 0.1 * s)], 0.35, u, v), blue)

    def bed():
        box(0, 0, 0.05, 0.08, 0.9, 0.62, red, red, blue)
        box(0.08, 0, 0.05, 1.2, 0.9, 0.18, paper)
        box(0.08, 0.02, 0.23, 1.18, 0.86, 0.1, paper, paper, paper)
        box(0.5, 0.0, 0.23, 0.8, 0.9, 0.13, red, red, blue)
        for y in (0.1, 0.5):
            box(0.12, y, 0.33, 0.26, 0.3, 0.07, paper, paper, blue)

    def rug():
        c = rng.choice([red, blue])
        w, d = rng.uniform(0.9, 1.2), rng.uniform(0.6, 0.75)
        for i in range(17):
            for x, e in ((0, -0.07), (w, 0.07)):
                wire([iso(x, d * i / 16), iso(x + e, d * i / 16)])
        face([iso(0, 0), iso(w, 0), iso(w, d), iso(0, d)], c)
        wire([iso(0.08, 0.08), iso(w - 0.08, 0.08), iso(w - 0.08, d - 0.08), iso(0.08, d - 0.08)], 2, paper, True)
        q = rng.choice(["zig", "discs", "bars"])
        if q == "zig":
            wire([iso(0.14 + (w - 0.28) * i / 12, d / 2 + (0.1 if i % 2 else -0.1)) for i in range(13)], 4, paper)
        elif q == "discs":
            for i in range(3):
                disc(w * (i + 1) / 4, d / 2, 0, 0.1, paper, False)
        else:
            for i in range(5):
                face([iso(0.16 + i * (w - 0.32) / 5, 0.15), iso(0.16 + (i + 0.5) * (w - 0.32) / 5, 0.15), iso(0.16 + (i + 0.5) * (w - 0.32) / 5, d - 0.15), iso(0.16 + i * (w - 0.32) / 5, d - 0.15)], paper, False)

    def lamp():
        cyl(0.2, 0.2, 0, 0.16, 0.04, paper, blue)
        u, v = iso(0.2, 0.2, 0.04)
        s = st["s"]
        wire([(u, v), (u, v - 1.15 * s)], 5)
        face([(u - 0.1 * s, v - 1.42 * s), (u + 0.1 * s, v - 1.42 * s), (u + 0.27 * s, v - 1.05 * s), (u - 0.27 * s, v - 1.05 * s)], rng.choice([red, paper]))
        wire([(u + 0.17 * s, v - 1.05 * s), (u + 0.17 * s, v - 0.86 * s)])
        k.put(k.ell(u + 0.17 * s, v - 0.85 * s, 0.016 * s), red)

    def plant():
        s = st["s"]
        u, v = iso(0.2, 0.2, 0.26)
        leafy(u, v, rng.uniform(0.6, 0.85) * s)
        c = rng.choice([red, blue])
        face([(u - 0.18 * s, v - 0.02 * s), (u + 0.18 * s, v - 0.02 * s), (u + 0.13 * s, v + 0.34 * s), (u - 0.13 * s, v + 0.34 * s)], c)
        face([(u - 0.21 * s, v - 0.06 * s), (u + 0.21 * s, v - 0.06 * s), (u + 0.21 * s, v + 0.03 * s), (u - 0.21 * s, v + 0.03 * s)], paper)

    def planter():
        box(0, 0, 0, 1.1, 0.42, 0.3, blue, paper, blue)
        for i in range(5):
            u, v = iso(0.12 + i * 0.21, 0.2 + 0.08 * (i % 2), 0.3)
            leafy(u, v + 0.02 * st["s"], rng.uniform(0.32, 0.5) * st["s"])

    def tubes():
        cyl(0.0, 0.0, 0, 0.09, 0.42, paper, red)
        cyl(0.24, 0.05, 0, 0.07, 0.2, paper, blue)
        cyl(0.1, 0.28, 0, 0.08, 0.3, red, paper)

    def book():
        s = 0.36
        face([iso(0, 0), iso(s, 0), iso(s, s), iso(0, s)], paper)
        face([iso(s, 0), iso(s * 2, 0), iso(s * 2, s), iso(s, s)], paper)
        for q in range(5):
            for a in (0.05, s + 0.05):
                wire([iso(a, 0.06 + q * 0.06), iso(a + s - 0.1, 0.06 + q * 0.06)])

    def telly():
        box(0, 0, 0.18, 0.3, 0.72, 0.5, red, red, paper)
        face([iso(0.3, 0.06, 0.24), iso(0.3, 0.52, 0.24), iso(0.3, 0.52, 0.62), iso(0.3, 0.06, 0.62)], blue)
        for z in (0.54, 0.42):
            u, v = iso(0.3, 0.62, z)
            k.put(k.ell(u, v, 0.022 * st["s"]), red)
        for x, y in ((0.27, 0.05), (0.27, 0.67)):
            u, v = iso(x, y, 0.18)
            wire([(u, v), (u, v + 0.17 * st["s"])], 4)
        u, v = iso(0.15, 0.36, 0.68)
        s = st["s"]
        wire([(u - 0.16 * s, v - 0.26 * s), (u, v), (u + 0.13 * s, v - 0.3 * s)], 2)

    def ladder():
        s = st["s"]
        a, b, c, d = iso(0, 0.3, 0), iso(0.3, 0.12, 1.2), iso(0, 0, 0), iso(0.3, -0.18, 1.2)
        for q in range(6):
            t = (q + 0.7) / 6.5
            wire([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (c[0] + (d[0] - c[0]) * t, c[1] + (d[1] - c[1]) * t)], 6, red)
        wire([a, b], 8)
        wire([c, d], 8)
        del s

    def bits():
        x, y, s = st["x"], st["y"], st["s"]
        leafy(x, y, 0.5 * s)
        for q in range(3):
            k.put(k.ell(x + rng.uniform(-0.4, 0.4) * s, y - rng.uniform(0.3, 0.8) * s, rng.uniform(0.014, 0.03) * s), rng.choice([red, blue]))
    def desk():
        for x in (0.02, 1.0):
            box(x, 0.04, 0, 0.06, 0.5, 0.5, paper, blue, blue)
        box(0.72, 0.06, 0.12, 0.3, 0.46, 0.38, paper, red, blue)
        for z in (0.24, 0.36):
            wire([iso(0.72, 0.52, z), iso(1.02, 0.52, z)])
        box(0, 0, 0.5, 1.12, 0.58, 0.05, paper)
        # the screen stands on the far edge and faces the sitter
        box(0.42, 0.1, 0.55, 0.18, 0.1, 0.03, blue)
        box(0.22, 0.12, 0.66, 0.6, 0.05, 0.38, paper, blue, blue)
        a, b, c, d = iso(0.25, 0.17, 0.69), iso(0.79, 0.17, 0.69), iso(0.79, 0.17, 1.01), iso(0.25, 0.17, 1.01)
        face([a, b, c, d], rng.choice([red, paper]))
        q = lambda u, v: (a[0] + (b[0] - a[0]) * u + (d[0] - a[0]) * v, a[1] + (b[1] - a[1]) * u + (d[1] - a[1]) * v)
        for u, h in ((0.14, 0.4), (0.32, 0.6), (0.5, 0.5), (0.68, 0.8)):
            face([q(u, 0.1), q(u + 0.12, 0.1), q(u + 0.12, h), q(u, h)], blue, False)
        face([iso(0.28, 0.32, 0.555), iso(0.72, 0.32, 0.555), iso(0.72, 0.47, 0.555), iso(0.28, 0.47, 0.555)], red)
        for z in range(3):
            wire([iso(0.31, 0.355 + z * 0.04, 0.557), iso(0.69, 0.355 + z * 0.04, 0.557)], 1.4, paper)
        cyl(0.94, 0.2, 0.55, 0.05, 0.1, blue, red)

    def swivel():
        for q in range(5):
            t = q * TAU / 5 + 0.3
            wire([iso(0.25, 0.25, 0.08), iso(0.25 + 0.24 * math.cos(t), 0.25 + 0.24 * math.sin(t), 0.02)], 5)
            u, v = iso(0.25 + 0.24 * math.cos(t), 0.25 + 0.24 * math.sin(t), 0.0)
            k.put(k.ell(u, v, 0.022 * st["s"]), blue)
        wire([iso(0.25, 0.25, 0.08), iso(0.25, 0.25, 0.36)], 9)
        c = rng.choice([red, paper])
        box(0.0, 0.05, 0.5, 0.06, 0.4, 0.42, c, c, blue)
        box(0.04, 0.03, 0.36, 0.44, 0.44, 0.08, c, c, blue)

    def files():
        h = rng.choice([0.66, 0.96])
        box(0, 0, 0, 0.42, 0.42, h, red, paper, blue)
        n = 2 if h < 0.8 else 3
        for i in range(n):
            z = h * i / n
            wire([iso(0, 0.42, z), iso(0.42, 0.42, z)])
            face([iso(0.13, 0.42, z + h / n * 0.62), iso(0.29, 0.42, z + h / n * 0.62), iso(0.29, 0.42, z + h / n * 0.78), iso(0.13, 0.42, z + h / n * 0.78)], red)
        if rng.random() < 0.6:
            u, v = iso(0.2, 0.2, h + 0.1)
            leafy(u, v, 0.4 * st["s"])
            cyl(0.2, 0.2, h, 0.09, 0.13, paper, blue)
        else:
            for i in range(3):
                box(0.05 + 0.02 * i, 0.06, h + i * 0.05, 0.3, 0.24, 0.045, [paper, red, blue][i])

    def printer():
        box(0, 0, 0, 0.62, 0.5, 0.26, paper, paper, blue)
        box(0.08, 0.02, 0.26, 0.46, 0.34, 0.08, red, red, blue)
        face([iso(0.1, 0.5, 0.1), iso(0.52, 0.5, 0.1), iso(0.52, 0.72, 0.04), iso(0.1, 0.72, 0.04)], paper)
        for z in range(3):
            wire([iso(0.16, 0.55 + z * 0.05, 0.088 - z * 0.014), iso(0.46, 0.55 + z * 0.05, 0.088 - z * 0.014)])

    def laptop():
        box(0, 0, 0, 0.56, 0.4, 0.025, paper)
        face([iso(0.07, 0.06, 0.026), iso(0.49, 0.06, 0.026), iso(0.49, 0.22, 0.026), iso(0.07, 0.22, 0.026)], blue)
        face([iso(0.2, 0.27, 0.026), iso(0.36, 0.27, 0.026), iso(0.36, 0.36, 0.026), iso(0.2, 0.36, 0.026)], paper)
        a, b, c, d = iso(0, 0, 0.025), iso(0.56, 0, 0.025), iso(0.56, -0.1, 0.4), iso(0, -0.1, 0.4)
        face([a, b, c, d], blue)
        g = lambda u, v: (a[0] + (b[0] - a[0]) * u + (d[0] - a[0]) * v, a[1] + (b[1] - a[1]) * u + (d[1] - a[1]) * v)
        face([g(0.06, 0.09), g(0.94, 0.09), g(0.94, 0.92), g(0.06, 0.92)], red)
        for v in (0.7, 0.52, 0.34):
            wire([g(0.16, v), g(0.62 if v != 0.52 else 0.8, v)], 2, paper)

    def board():
        for x in (0.08, 1.0):
            wire([iso(x, 0, 0), iso(x, 0, 0.5)], 5)
            wire([iso(x, -0.14, 0), iso(x, 0.16, 0)], 5)
        a, b, c, d = iso(0, 0, 0.42), iso(1.08, 0, 0.42), iso(1.08, 0, 1.12), iso(0, 0, 1.12)
        face([a, b, c, d], paper)
        g = lambda u, v: (a[0] + (b[0] - a[0]) * u + (d[0] - a[0]) * v, a[1] + (b[1] - a[1]) * u + (d[1] - a[1]) * v)
        wire([g(0.08, 0.3), g(0.22, 0.52), g(0.34, 0.4), g(0.5, 0.78)], 3, red)
        for i, (u, v) in enumerate(((0.62, 0.6), (0.78, 0.68), (0.66, 0.24), (0.82, 0.28))):
            face([g(u, v), g(u + 0.12, v), g(u + 0.12, v + 0.17), g(u, v + 0.17)], [red, blue, blue, red][i])

    def stove():
        box(0, 0, 0, 0.6, 0.6, 0.72, paper, paper, blue)
        face([iso(0.07, 0.6, 0.12), iso(0.53, 0.6, 0.12), iso(0.53, 0.6, 0.48), iso(0.07, 0.6, 0.48)], blue)
        face([iso(0.13, 0.6, 0.18), iso(0.47, 0.6, 0.18), iso(0.47, 0.6, 0.4), iso(0.13, 0.6, 0.4)], red)
        wire([iso(0.1, 0.62, 0.53), iso(0.5, 0.62, 0.53)], 3)
        for x in (0.12, 0.24, 0.36, 0.48):
            u, v = iso(x, 0.6, 0.63)
            k.put(k.ell(u, v, 0.022 * st["s"]), red)
        for x, y in ((0.16, 0.16), (0.44, 0.16), (0.16, 0.44), (0.44, 0.44)):
            disc(x, y, 0.721, 0.1, blue)
        q = rng.choice([0, 1])
        cyl(0.44, 0.44, 0.73, 0.13, 0.17, paper, red)
        wire([iso(0.44, 0.44, 0.92), iso(0.44, 0.44, 0.96)], 4)
        if q:
            cyl(0.16, 0.16, 0.73, 0.12, 0.05, blue, red)
            wire([iso(0.05, 0.16, 0.76), iso(-0.18, 0.16, 0.8)], 4)

    def fridge():
        box(0, 0, 0.04, 0.6, 0.56, 1.35, red, red, blue)
        wire([iso(0, 0.56, 0.9), iso(0.6, 0.56, 0.9)], 1.6)
        for a, b in ((0.6, 0.82), (0.98, 1.16)):
            wire([iso(0.52, 0.58, a), iso(0.52, 0.58, b)], 4, paper)
        for i, (x, z) in enumerate(((0.12, 1.12), (0.26, 1.02), (0.14, 0.6))):
            face([iso(x, 0.561, z), iso(x + 0.11, 0.561, z), iso(x + 0.11, 0.561, z + 0.13), iso(x, 0.561, z + 0.13)], [paper, blue, paper][i])

    def counter():
        box(0, 0, 0, 1.25, 0.5, 0.62, paper, paper, blue)
        box(-0.02, 0, 0.62, 1.29, 0.54, 0.05, red)
        for x in (0.42, 0.83):
            wire([iso(x, 0.5, 0), iso(x, 0.5, 0.62)])
        for x in (0.34, 0.5, 0.92):
            u, v = iso(x, 0.5, 0.46)
            k.put(k.ell(u, v, 0.018 * st["s"]), red)
        face([iso(0.1, 0.1, 0.671), iso(0.5, 0.1, 0.671), iso(0.5, 0.42, 0.671), iso(0.1, 0.42, 0.671)], blue)
        wire([iso(0.3, 0.08, 0.67), iso(0.3, 0.08, 0.9), iso(0.3, 0.2, 0.92), iso(0.3, 0.24, 0.85)], 4)
        cyl(0.72, 0.2, 0.67, 0.05, 0.26, paper, blue)
        cyl(0.72, 0.2, 0.93, 0.022, 0.1, red, red)
        cyl(0.98, 0.26, 0.67, 0.14, 0.07, blue, paper)
        for dx, dy in ((-0.06, 0), (0.05, -0.02), (0.0, 0.06)):
            u, v = iso(0.98 + dx, 0.26 + dy, 0.8)
            face([(u + 0.052 * st["s"] * math.cos(t), v + 0.052 * st["s"] * math.sin(t)) for t in (TAU * i / 24 for i in range(24))], paper)

    def kettle():
        cyl(0.2, 0.2, 0, 0.19, 0.24, red, red)
        cyl(0.2, 0.2, 0.24, 0.1, 0.04, paper, blue)
        wire([iso(0.36, 0.2, 0.08), iso(0.5, 0.2, 0.24)], 9)
        u, v = iso(0.2, 0.2, 0.26)
        s = st["s"]
        wire([(u + 0.18 * s * math.cos(t), v - 0.04 * s + 0.24 * s * math.sin(t)) for t in (math.pi + math.pi * i / 16 for i in range(17))], 5)

    def pan():
        cyl(0.24, 0.24, 0, 0.23, 0.07, blue, red)
        disc(0.24, 0.24, 0.072, 0.13, paper)
        disc(0.26, 0.24, 0.074, 0.055, red)
        wire([iso(0.47, 0.24, 0.05), iso(0.86, 0.24, 0.08)], 8)

    def jars():
        for i, (x, y, h) in enumerate(((0, 0, 0.3), (0.26, 0.02, 0.22), (0.08, 0.26, 0.17))):
            c = [red, paper, blue][i]
            cyl(x, y, 0, 0.1, h, c, c)
            cyl(x, y, h, 0.075, 0.05, blue if c != blue else red, blue if c != blue else red)

    def toaster():
        box(0, 0, 0.03, 0.44, 0.24, 0.26, paper, red, blue)
        for y in (0.06, 0.15):
            face([iso(0.07, y, 0.291), iso(0.37, y, 0.291), iso(0.37, y + 0.035, 0.291), iso(0.07, y + 0.035, 0.291)], blue)
        face([iso(0.1, 0.075, 0.29), iso(0.34, 0.075, 0.29), iso(0.34, 0.075, 0.42), iso(0.29, 0.075, 0.46), iso(0.15, 0.075, 0.46), iso(0.1, 0.075, 0.42)], paper)

    def fruit():
        x, y, s = st["x"], st["y"], st["s"]
        q = rng.choice(["pear", "carrot", "cherry", "leek"])
        if q == "pear":
            face(smooth([(x, y - 0.42 * s), (x + 0.07 * s, y - 0.34 * s), (x + 0.15 * s, y - 0.14 * s), (x, y), (x - 0.15 * s, y - 0.14 * s), (x - 0.07 * s, y - 0.34 * s)], True, 8), red)
            wire([(x, y - 0.42 * s), (x + 0.03 * s, y - 0.52 * s)], 3)
        elif q == "carrot":
            leafy(x - 0.13 * s, y - 0.3 * s, 0.26 * s, "blades")
            face([(x - 0.2 * s, y - 0.32 * s), (x - 0.06 * s, y - 0.36 * s), (x + 0.24 * s, y)], red)
        elif q == "cherry":
            for z in (-1, 1):
                wire([(x + z * 0.12 * s, y - 0.1 * s), (x, y - 0.42 * s)], 2)
                face([(x + z * 0.12 * s + 0.1 * s * math.cos(t), y - 0.1 * s + 0.1 * s * math.sin(t)) for t in (TAU * i / 26 for i in range(26))], red)
        else:
            leafy(x, y - 0.12 * s, 0.4 * s, "fan")
            face([(x - 0.05 * s, y - 0.2 * s), (x + 0.05 * s, y - 0.2 * s), (x + 0.04 * s, y), (x - 0.04 * s, y)], paper)
    big = [table, shelf, cabinet, sofa, bed, rug, planter, chair, telly]
    mid = [chair, stool, lamp, plant, plant, ladder, tubes, telly]
    small = [tubes, book, bits, bits, stool]
    R = {table: 0.6, shelf: 0.85, cabinet: 0.72, sofa: 0.74, bed: 0.8, rug: 0.7, planter: 0.65, chair: 0.52, telly: 0.55, stool: 0.33, lamp: 0.55, plant: 0.45, ladder: 0.55, tubes: 0.3, book: 0.36, bits: 0.3}
    if theme == "office":
        big, mid, small = [desk, desk, shelf, files, board, printer], [swivel, swivel, plant, files, laptop, lamp], [laptop, book, bits, tubes]
    elif theme == "kitchen":
        big, mid, small = [counter, stove, fridge, table, shelf], [chair, stool, kettle, plant, pan, toaster], [jars, fruit, fruit, bits, pan]
    R.update({desk: 0.72, swivel: 0.42, files: 0.5, printer: 0.45, laptop: 0.4, board: 0.72, stove: 0.58, fridge: 0.78, counter: 0.78, kettle: 0.36, pan: 0.42, jars: 0.32, toaster: 0.36, fruit: 0.28})
    S = rng.choice([0.19, 0.23, 0.28])
    got = []
    bag = []
    for pool, tries, f in ((big, 260, 1.0), (mid, 420, 1.0), (small, 900, 1.0)):
        for _ in range(tries):
            if not bag or bag[-1] not in pool:
                bag = pool[:]
                rng.shuffle(bag)
            it = bag[-1]
            r = R[it] * S * 0.98
            x, y = rng.uniform(-0.04, X + 0.04), rng.uniform(-0.02, Y + 0.08)
            if all(math.hypot(x - a, (y - b) * 1.05) > r + c for a, b, c, _ in got):
                got.append((x, y, r, it))
                bag.pop()
    k.frame(0, 0, m, page)
    centre = {desk: (0.55, 0.28, 0.5), swivel: (0.25, 0.25, 0.42), files: (0.2, 0.2, 0.5), printer: (0.3, 0.3, 0.15), laptop: (0.28, 0.15, 0.15), board: (0.54, 0, 0.55), stove: (0.3, 0.3, 0.45), fridge: (0.3, 0.28, 0.7), counter: (0.62, 0.25, 0.42), kettle: (0.25, 0.2, 0.18), pan: (0.45, 0.24, 0), jars: (0.1, 0.1, 0.15), toaster: (0.22, 0.12, 0.2), fruit: (0, 0, 0.2), lamp: (0.2, 0.2, 0.7), ladder: (0.15, 0.1, 0.6), shelf: (0.5, 0.16, 0.65), chair: (0.24, 0.24, 0.45), plant: (0.2, 0.2, 0.45), table: (0.5, 0.3, 0.45), cabinet: (0.57, 0.21, 0.4), sofa: (0.35, 0.62, 0.3), bed: (0.64, 0.45, 0.25), rug: (0.52, 0.33, 0), planter: (0.55, 0.21, 0.35), telly: (0.15, 0.36, 0.4), stool: (0.25, 0.25, 0.22), tubes: (0.1, 0.1, 0.2), book: (0.36, 0.18, 0), bits: (0, 0, 0.25)}
    for x, y, r, it in sorted(got, key=lambda e: e[1]):
        st.update(s=S, d=rng.choice([1, -1]), x=0, y=0)
        u, v = iso(*centre[it])
        st.update(x=x - u, y=y - v)
        it()
    full, name, shorts, what, tags = {
        "home": ("Two Color Isometric Furniture And Plants, Chairs, Shelves, Sofas And Rugs, Playful Line Art Pattern, Modern Editorial Interior Illustration", "Two Color Furniture", ["Two Color Isometric Furniture", "Playful Home Pattern", "Furniture Line Art"],
                 "Chairs, shelves, plants and rugs", ["furniture", "interior", "home", "plants", "living room", "chair", "bookshelf"]),
        "office": ("Two Color Isometric Office Things, Desks, Computers, Laptops, Files And Swivel Chairs, Playful Line Art Pattern, Modern Workplace Illustration", "Two Color Office", ["Two Color Isometric Office", "Playful Workplace Pattern", "Office Line Art"],
                   "Desks, laptops, files and swivel chairs", ["office", "workplace", "desk", "computer", "business", "coworking", "remote work"]),
        "kitchen": ("Two Color Isometric Kitchen Things, Stoves, Fridges, Pans, Jars And Fruit, Playful Line Art Pattern, Modern Cooking Illustration", "Two Color Kitchen", ["Two Color Isometric Kitchen", "Playful Cooking Pattern", "Kitchen Line Art"],
                    "Stoves, fridges, pans, jars and fruit", ["kitchen", "cooking", "food", "stove", "fridge", "restaurant", "recipe"])}[theme]
    return doc, _out({"home": "duo_rooms"}.get(theme, "duo_" + theme), name, full, shorts, what + " in two inks and thin outlines, scattered over the page in isometric view.",
                     tags + ["isometric", "two color", "line art", "editorial"], [red, blue], paper)


def duo_office(rng, W, H, pal=None):
    return duo_rooms(rng, W, H, pal, "office")


def duo_kitchen(rng, W, H, pal=None):
    return duo_rooms(rng, W, H, pal, "kitchen")


# ---------------------------------------------------------------- cut paper with line icons
PAPER = [("#ECE8F4", ["#FF8A4C", "#5B4BD6", "#1DB9A0", "#F2508A", "#F9C440", "#2C6FE0", "#A64BC8"]), ("#F3E9DC", ["#FF6B4A", "#2E7F8C", "#F6B93B", "#7A4CC0", "#F59BB4", "#2F4B8F", "#6CC5A1"]), ("#E3ECF6", ["#2F6BFF", "#FF5C8A", "#FFC93C", "#1FB5A6", "#7C4DFF", "#FF8A3C", "#0E2F6B"]),
         ("#1B1740", ["#FF4F8B", "#4C5CFF", "#FFC23A", "#1FC8B4", "#8E3CE0", "#FF7A45", "#3CB0FF"]), ("#FBE6E2", ["#E8436A", "#F9A03F", "#3C7DD9", "#6B2D8C", "#33B58F", "#F7C948", "#E86F9E"])]
TOPICS = {"social media": ["bubble heart", "bubble", "heart", "play", "bell", "hash", "camera", "star", "profile", "smile"], "ideas and business": ["bulb", "gear", "chart", "target", "bolt", "pencil", "magnifier", "rocket", "bubble", "star"],
          "music and podcast": ["note", "headphones", "mic", "play", "wave", "star", "bolt", "heart", "camera", "bubble"], "education": ["book", "pencil", "bulb", "globe", "atom", "magnifier", "star", "note", "gear", "smile"], "online shopping": ["cart", "tag", "bag", "heart", "star", "pin", "percent", "gift", "bell", "bolt"],
          "travel": ["plane", "globe", "pin", "camera", "sun", "compass", "heart", "cup", "star", "bag"]}


def _icon(name):
    """Line drawings in a box of about -0.5 to 0.5: (points, closed?)."""
    o = lambda x, y, r, r2=None, a0=0.0, a1=TAU: [(x + r * math.cos(a0 + (a1 - a0) * i / 40), y + (r2 or r) * math.sin(a0 + (a1 - a0) * i / 40)) for i in range(41)]
    rr = lambda x0, y0, x1, y1, r: [p for cx, cy, a in ((x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi)) for p in o(cx, cy, r, None, a, a + math.pi / 2)[::5]]
    hrt = lambda s, x=0.0, y=0.0: [(x + s * 0.0305 * 16 * math.sin(t) ** 3, y - s * 0.0305 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 60 for i in range(60))]
    star = [((0.48 if q % 2 == 0 else 0.2) * math.sin(q * math.pi / 5), -(0.48 if q % 2 == 0 else 0.2) * math.cos(q * math.pi / 5)) for q in range(10)]
    bub = [(-0.44, -0.4), (0.44, -0.4), (0.44, 0.22), (0.1, 0.22), (0.0, 0.42), (-0.1, 0.22), (-0.44, 0.22)]
    T, F = True, False
    return {"bubble heart": [(bub, T), (hrt(0.46, 0, -0.1), T)], "bubble": [(o(0, -0.06, 0.44, 0.38, 2.2, 2.2 + 5.75) + [(-0.36, 0.44)], T), (o(-0.17, -0.06, 0.03), T), (o(0, -0.06, 0.03), T), (o(0.17, -0.06, 0.03), T)], "heart": [(hrt(1.0), T)], "play": [(rr(-0.48, -0.34, 0.48, 0.34, 0.12), T), ([(-0.12, -0.17), (0.18, 0), (-0.12, 0.17)], T)],
            "bell": [([(-0.4, 0.26), (-0.29, 0.12), (-0.29, -0.1)] + o(0, -0.12, 0.29, None, math.pi, TAU)[1:] + [(0.29, 0.12), (0.4, 0.26)], T), (o(0, 0.28, 0.1, None, 0, math.pi), F), ([(0, -0.41), (0, -0.48)], F)], "hash": [([(-0.12, -0.42), (-0.24, 0.42)], F), ([(0.24, -0.42), (0.12, 0.42)], F), ([(-0.4, -0.15), (0.42, -0.15)], F), ([(-0.44, 0.16), (0.38, 0.16)], F)],
            "camera": [([(-0.48, -0.24), (-0.22, -0.24), (-0.14, -0.38), (0.14, -0.38), (0.22, -0.24), (0.48, -0.24), (0.48, 0.34), (-0.48, 0.34)], T), (o(0, 0.04, 0.19), T), (o(0, 0.04, 0.09), T)], "star": [(star, T)], "profile": [(o(0, -0.2, 0.18), T), ([(-0.36, 0.42)] + o(0, 0.4, 0.36, None, math.pi, TAU) + [(0.36, 0.42)], T)],
            "smile": [(o(0, 0, 0.46), T), (o(0, 0.02, 0.26, None, 0.3, math.pi - 0.3), F), ([(-0.16, -0.2), (-0.16, -0.08)], F), ([(0.16, -0.2), (0.16, -0.08)], F)], "bulb": [(o(0, -0.12, 0.27, None, 0.95 + math.pi / 2 - math.pi / 2 + 0.05, TAU + math.pi - 1.0)[::-1][::-1] and [(0.12, 0.24), (0.12, 0.14)] + o(0, -0.12, 0.27, None, 1.1, 1.1 - (TAU - 2 * (math.pi / 2 - 1.1)))[1:] + [(-0.12, 0.14), (-0.12, 0.24)], F), (rr(-0.12, 0.24, 0.12, 0.42, 0.05), T)] + [([(0.36 * math.cos(a), -0.12 + 0.36 * math.sin(a)), (0.47 * math.cos(a), -0.12 + 0.47 * math.sin(a))], F) for a in (-math.pi, -2.4, -math.pi / 2, -0.74, 0)],
            "gear": [([(r * math.cos(t), r * math.sin(t)) for q in range(8) for r, t in ((0.34, (q - 0.27) * TAU / 8), (0.47, (q - 0.17) * TAU / 8), (0.47, (q + 0.17) * TAU / 8), (0.34, (q + 0.27) * TAU / 8))], T), (o(0, 0, 0.15), T)], "chart": [([(-0.44, -0.42), (-0.44, 0.42), (0.46, 0.42)], F), ([(-0.3, 0.2), (-0.08, -0.06), (0.1, 0.08), (0.42, -0.32)], F), ([(0.24, -0.33), (0.42, -0.32), (0.41, -0.14)], F)],
            "target": [(o(0, 0, 0.45), T), (o(0, 0, 0.27), T), (o(0, 0, 0.09), T)], "bolt": [([(0.1, -0.5), (-0.3, 0.08), (-0.04, 0.08), (-0.12, 0.5), (0.3, -0.1), (0.04, -0.1)], T)], "pencil": [([(-0.44, 0.44), (-0.38, 0.18), (0.22, -0.42), (0.42, -0.22), (-0.18, 0.38)], T), ([(0.1, -0.3), (0.3, -0.1)], F), ([(-0.38, 0.18), (-0.18, 0.38)], F)],
            "magnifier": [(o(-0.08, -0.08, 0.32), T), ([(0.16, 0.16), (0.46, 0.46)], F), (o(-0.08, -0.08, 0.2, None, math.pi, 1.5 * math.pi), F)], "rocket": [([(0, -0.5)] + smooth([(0, -0.5), (0.2, -0.24), (0.19, 0.2)])[1:] + [(-0.19, 0.2)] + smooth([(-0.19, 0.2), (-0.2, -0.24), (0, -0.5)])[1:], T), (o(0, -0.14, 0.085), T), ([(0.19, -0.02), (0.36, 0.2), (0.34, 0.34), (0.19, 0.2)], F), ([(-0.19, -0.02), (-0.36, 0.2), (-0.34, 0.34), (-0.19, 0.2)], F), ([(-0.1, 0.28), (0, 0.5), (0.1, 0.28)], F)],
            "note": [([(-0.18, 0.3), (-0.18, -0.36), (0.32, -0.46), (0.32, 0.2)], F), ([(-0.18, -0.18), (0.32, -0.28)], F), (o(-0.29, 0.3, 0.11), T), (o(0.21, 0.2, 0.11), T)], "headphones": [(o(0, 0.04, 0.4, 0.44, math.pi, TAU), F), (rr(-0.48, 0.04, -0.28, 0.4, 0.08), T), (rr(0.28, 0.04, 0.48, 0.4, 0.08), T)], "mic": [(rr(-0.15, -0.48, 0.15, 0.1, 0.15), T), (o(0, 0.0, 0.29, None, 0.0, math.pi), F), ([(0, 0.29), (0, 0.46)], F), ([(-0.18, 0.46), (0.18, 0.46)], F)],
            "wave": [([(x, -h), (x, h)], F) for x, h in ((-0.44, 0.08), (-0.29, 0.24), (-0.145, 0.42), (0, 0.18), (0.145, 0.34), (0.29, 0.2), (0.44, 0.08))], "book": [([(0, -0.3), (0, 0.38)], F), (smooth([(0, -0.3), (0.2, -0.4), (0.46, -0.36)]) + [(0.46, 0.3)] + smooth([(0.46, 0.3), (0.2, 0.27), (0, 0.38)])[1:], F), (smooth([(0, -0.3), (-0.2, -0.4), (-0.46, -0.36)]) + [(-0.46, 0.3)] + smooth([(-0.46, 0.3), (-0.2, 0.27), (0, 0.38)])[1:], F)],
            "globe": [(o(0, 0, 0.45), T), (o(0, 0, 0.19, 0.45), T), ([(-0.45, 0), (0.45, 0)], F), ([(-0.39, -0.22), (0.39, -0.22)], F), ([(-0.39, 0.22), (0.39, 0.22)], F)], "atom": [(o(0, 0, 0.06), T)] + [(_rot(o(0, 0, 0.47, 0.17), a), T) for a in (0, math.pi / 3, -math.pi / 3)], "cart": [([(-0.5, -0.34), (-0.34, -0.34), (-0.2, 0.18), (0.34, 0.18), (0.46, -0.2), (-0.3, -0.2)], F), (o(-0.12, 0.34, 0.07), T), (o(0.26, 0.34, 0.07), T)],
            "tag": [([(-0.42, -0.42), (0.02, -0.42), (0.44, 0.02), (0.02, 0.44), (-0.42, 0.02)], T), (o(-0.22, -0.22, 0.07), T)], "bag": [([(-0.36, -0.16), (0.36, -0.16), (0.42, 0.44), (-0.42, 0.44)], T), ([(-0.17, -0.02), (-0.17, -0.24)] + o(0, -0.24, 0.17, 0.2, math.pi, TAU)[1:] + [(0.17, -0.02)], F)], "pin": [([(0, 0.48)] + o(0, -0.14, 0.31, None, math.pi - 0.45, TAU + 0.45), T), (o(0, -0.14, 0.12), T)],
            "percent": [([(0.3, -0.38), (-0.3, 0.38)], F), (o(-0.25, -0.24, 0.13), T), (o(0.25, 0.24, 0.13), T)], "gift": [([(-0.38, -0.02), (0.38, -0.02), (0.38, 0.44), (-0.38, 0.44)], T), ([(-0.44, -0.18), (0.44, -0.18), (0.44, -0.02), (-0.44, -0.02)], T), ([(0, -0.18), (0, 0.44)], F), (o(-0.13, -0.29, 0.14, 0.1), T), (o(0.13, -0.29, 0.14, 0.1), T)],
            "plane": [([(0.48, -0.46), (-0.48, -0.04), (-0.14, 0.1), (0.04, 0.46)], T), ([(0.48, -0.46), (-0.14, 0.1)], F)], "sun": [(o(0, 0, 0.21), T)] + [([(0.31 * math.cos(a), 0.31 * math.sin(a)), (0.46 * math.cos(a), 0.46 * math.sin(a))], F) for a in (q * TAU / 8 for q in range(8))], "compass": [(o(0, 0, 0.45), T), ([(0.2, -0.24), (0.07, 0.07), (-0.2, 0.24), (-0.07, -0.07)], T)],
            "cup": [([(-0.34, -0.12), (0.24, -0.12), (0.2, 0.34), (-0.3, 0.34)], T), (o(0.26, 0.07, 0.14, None, -1.3, 1.4), F), (smooth([(-0.16, -0.22), (-0.21, -0.32), (-0.13, -0.4), (-0.17, -0.48)]), F), (smooth([(0.04, -0.22), (-0.01, -0.32), (0.07, -0.4), (0.03, -0.48)]), F)]}[name]


def icon_collage(rng, W, H, pal=None):
    bg, cols = rng.choice(PAPER)
    topic = rng.choice(list(TOPICS))
    doc = Doc(W, H, bg)
    doc.layer("Paper")
    doc.layer("Icons")
    m = min(W, H)
    page = _page(W, H)
    k = Kit(doc, "Paper", "#1A1024")
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    sdx, sdy = rng.choice([-1, 1]) * 0.016, 0.022
    done = []                                                                 # what lies on the page so far: (area, colour)

    def lay(P, c, pat=None, s=0.09, lift=1.0):
        """A sheet of paper with its shadow falling on whatever is under it."""
        P = _clip(P, page, AND)
        if not P:
            return
        d = [[(int(x + sdx * lift * m * SC), int(y + sdy * lift * m * SC)) for x, y in r] for r in P]
        S = _clip(_clip(d, P, SUB), page, AND)
        rest = S
        for A, q in reversed(done):
            if not rest:
                break
            hit = _clip(rest, A, AND)
            if hit:
                _put(doc, "Paper", hit, mix(q, "#1A0A30", 0.3))
                rest = _clip(rest, A, SUB)
        if rest:
            _put(doc, "Paper", rest, mix(bg, "#1A0A30", 0.17 if luminance(bg) > 0.2 else 0.5))
        k.put(P, c, pat, s=s, pc_=mix(c, WHITE, 0.28) if pat else None)
        done.append((P, c))

    def grid(P, c):
        n = []
        x = 0
        while x < X:
            n += k.poly(_rect(x, 0, x + 0.0028, Y))
            x += 0.05
        y = 0
        while y < Y:
            n += k.poly(_rect(0, y, X, y + 0.0028))
            y += 0.05
        k.put(_clip(_join(n), P, AND), mix(c, WHITE, 0.35))
    U = lambda *r: k.poly(*r)
    cu = cols[:]
    rng.shuffle(cu)
    n = max(7, round(X * Y * 6.5))
    gx = max(2, round(X / 0.5))
    gy = max(2, round(Y / 0.5))
    cells = [(i, j) for j in range(gy) for i in range(gx)]
    rng.shuffle(cells)
    kinds = ["box", "disc", "tri", "ring", "arrow", "steps", "arc", "wavebox", "box", "disc", "plus"]
    rng.shuffle(kinds)
    for q in range(n):
        i, j = cells[q % len(cells)]
        x, y = X * (i + rng.uniform(0.25, 0.75)) / gx, Y * (j + rng.uniform(0.25, 0.75)) / gy
        s = rng.uniform(0.32, 0.46) * (1 if q < len(cells) else 0.42)
        c = cu[q % len(cu)]
        t = kinds[q % len(kinds)]
        pat = rng.choice(["zig", "dots", "lines", "scales", None, None, "grid"])
        if t == "box":
            P = U(_rect(x - s, y - s * 0.75, x + s, y + s * 0.75))
        elif t == "disc":
            P = k.ell(x, y, s * 0.9)
        elif t == "tri":
            d = rng.choice([-1, 1])
            P = U([(x - d * s, y + s * 0.8), (x + d * s, y + s * 0.8), (x + d * s, y - s * 0.9)])
        elif t == "ring":
            P = _clip(k.ell(x, y, s * 0.72), k.ell(x, y, s * 0.28), SUB)
        elif t == "arrow":
            P = U([(x - s * 1.6, y - s * 0.32), (x + s * 0.7, y - s * 0.32), (x + s * 1.1, y), (x + s * 0.7, y + s * 0.32), (x - s * 1.6, y + s * 0.32)])
        elif t == "steps":
            P = U([(x - s, y - s * 0.7), (x, y - s * 0.7), (x, y - s * 0.2), (x + s * 0.6, y - s * 0.2), (x + s * 0.6, y + s * 0.6), (x - s, y + s * 0.6)])
        elif t == "arc":
            a = rng.choice([0, math.pi / 2, math.pi, 1.5 * math.pi]) + 0.3
            P = U(_ell(x, y, s * 1.15, s * 1.15, a, a + math.pi * 1.05) + _ell(x, y, s * 0.55, s * 0.55, a, a + math.pi * 1.05)[::-1])
        elif t == "plus":
            w = s * 0.2
            P = _join(U(_rot(_rect(x - s * 0.55, y - w, x + s * 0.55, y + w), 0.35, x, y)) + U(_rot(_rect(x - w, y - s * 0.55, x + w, y + s * 0.55), 0.35, x, y)))
        else:
            P = U(_rect(x - s, y - s * 0.6, x + s, y + s * 0.6))
        lay(P, c, pat if pat != "grid" and t not in ("wavebox", "plus") else None, 0.1)
        if t == "wavebox":
            z = x - s
            while z < x + s:
                L = smooth([(z + 0.02 * math.sin(v * 1.7), y - s * 0.65 + v * s * 0.13) for v in range(11)])
                k.put(_clip(pen(k, L, 0.045), P, AND), mix(c, WHITE, 0.25))
                z += 0.12
        elif pat == "grid" and t != "plus":
            grid(P, c)
    for _ in range(max(3, round(X * 2.6))):                                   # clouds
        x, y, s = rng.uniform(0, X), rng.uniform(0.05, Y - 0.05), rng.uniform(0.6, 1.5)
        P = _join(k.ell(x, y, 0.06 * s) + k.ell(x + 0.065 * s, y + 0.022 * s, 0.038 * s) + k.ell(x - 0.065 * s, y + 0.027 * s, 0.033 * s) + k.poly(_rect(x - 0.065 * s, y + 0.01 * s, x + 0.065 * s, y + 0.06 * s)))
        lay(_clip(P, k.poly(_rect(-1, -1, X + 1, y + 0.058 * s)), AND), WHITE, lift=0.7)
    k.layer = "Icons"                                                         # icons only where the paper under them is coloured enough for white lines
    names = TOPICS[topic][:]
    rng.shuffle(names)
    got = []
    for r0, tries, how in ((0.12, 260, "big"), (0.07, 500, "mid"), (0.022, 500, "dot")):
        for _ in range(tries):
            x, y = rng.uniform(r0, X - r0), rng.uniform(r0, Y - r0)
            if any(math.hypot(x - a, y - b) < r0 + c + 0.03 for a, b, c in got):
                continue
            ok = 0
            for dx, dy in ((0, 0), (-0.95, 0), (0.95, 0), (0, -0.95), (0, 0.95), (-0.7, -0.7), (0.7, -0.7), (0.7, 0.7), (-0.7, 0.7)):
                p = (int((x + dx * r0) * m * SC), int((y + dy * r0) * m * SC))
                under = next((c for A, c in reversed(done) if sum(pc.PointInPolygon(p, z) != 0 for z in A) % 2), bg)
                ok += luminance(under) < 0.62
            if ok < (9 if how != "dot" else 6):
                continue
            if how != "dot" and sum(1 for g in got if g[2] == r0) >= (5 if how == "big" else 8) * X * Y / 1.5:
                break
            if how == "dot" and sum(1 for g in got if g[2] == r0) >= 14 * X * Y / 1.5:
                break
            got.append((x, y, r0))
            if how == "dot":
                q = rng.choice(["ring", "x", "star4", "two"])
                w = 0.0042
                if q == "ring":
                    k.put(pen(k, _ell(x, y, 0.014, 0.014, n=24)[:-1], w, True), WHITE)
                elif q == "x":
                    for a in (0, math.pi / 3, -math.pi / 3):
                        k.put(pen(k, [(x - 0.02 * math.cos(a), y - 0.02 * math.sin(a)), (x + 0.02 * math.cos(a), y + 0.02 * math.sin(a))], w), WHITE)
                elif q == "two":
                    k.put(pen(k, _ell(x, y, 0.014, 0.014, n=24)[:-1], w, True), WHITE)
                    k.put(pen(k, _ell(x + 0.024, y + 0.014, 0.007, 0.007, n=20)[:-1], w, True), WHITE)
                else:
                    k.put(k.poly([(x + (0.02 if z % 2 == 0 else 0.007) * math.cos(z * math.pi / 4), y + (0.02 if z % 2 == 0 else 0.007) * math.sin(z * math.pi / 4)) for z in range(8)]), WHITE)
                continue
            f = r0 * 1.75
            a = rng.uniform(-0.2, 0.2)
            c, s = math.cos(a), math.sin(a)
            L = []
            for pts, closed in _icon(names[len([g for g in got if g[2] != 0.022]) % len(names) - 1]):
                L += pen(k, [(x + f * (u * c - v * s), y + f * (u * s + v * c)) for u, v in pts], 0.0052 if how == "mid" else 0.0066, closed)
            k.put(_union_all(L), WHITE)
    seal(doc, W, H)
    title = f"{topic.title()} Concept Collage With White Line Icons On Cut Paper Shapes, Patterns And Clouds, Colorful Modern Creative Background"
    return doc, _out("icon_collage", f"{topic.title()} Collage", title, [f"{topic.title()} Collage", f"{topic.title()} Icons Background", "Cut Paper Icon Collage"], f"Large patterned paper shapes with shadows, clouds and white line icons about {topic}.",
                     topic.split() + ["icons", "collage", "cut paper", "creative", "clouds", "concept", "digital", "marketing"] + [q for q in names[:4]], cols, bg)


def _union_all(P):
    c = pc.Pyclipper()
    P = [r for r in P if len(r) > 2 and pc.Area(r)]
    if not P:
        return []
    c.AddPaths(P, pc.PT_SUBJECT, True)
    return c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)


# ---------------------------------------------------------------- palace
PAL = [("#3A1466", "#FFE3D1", ["#FF6A3C", "#FFC94A", "#FF9FB8", "#E8315A", "#1E8FB0", "#6B2FA8"], "#A8F0E0", "#160824"), ("#0E4D64", "#FCE6C8", ["#F2643D", "#F7B733", "#FBC9B8", "#C8323C", "#1F8A8C", "#5E2750"], "#8FE0E0", "#10202C"), ("#2B1055", "#F3D9F2", ["#FF5CA8", "#FFB13C", "#FFC9DC", "#E0306A", "#5B3FE0", "#1FB6A8"], "#FFE27A", "#160A30"),
       ("#F7B8A0", "#FFF2E0", ["#E2532F", "#F3A92E", "#FFFFFF", "#0F6E6A", "#17406D", "#B9304A"], "#FFE08A", "#1A1A2A"), ("#0B3D2E", "#E4F2DC", ["#F0A01E", "#E8552F", "#F8D9A8", "#1F9E74", "#0F6A8C", "#7A2A4A"], "#FFF0B0", "#0A1A14")]


def stair_palace(rng, W, H, pal=None):
    sky, floor, cols, portal, ink = rng.choice(PAL)
    doc = Doc(W, H, sky)
    doc.layer("Palace")
    m = min(W, H)
    k = Kit(doc, "Palace", ink)
    X, Y = W / m, H / m
    page = _page(W, H)
    k.frame(W / 2, 0, m, page)                                                # 0 is the middle of the page; everything is drawn twice, mirrored
    hx = X / 2
    gy = Y * 0.92                                                             # the floor line
    dark = lambda c, t=0.3: mix(c, ink, t)
    cc = cols[:]
    pick = lambda *no: rng.choice([c for c in cc if c not in no])
    pats = ["bars", "dots", "rows", "check", None, "rows", "bars", "bw"]

    def fill(P, c, pat=None, step=0.03):
        """Flat colour with straight-edged patterns."""
        k.put(P, c)
        if not pat or not P:
            return
        xs, ys = [x / SC / m - k.cx / m for r in P for x, _ in r], [y / SC / m for r in P for _, y in r]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        c2 = pick(c) if pat != "bw" else (ink if luminance(c) > 0.4 else WHITE)
        L = []
        if pat in ("rows", "bw"):
            y = y0
            while y < y1:
                L += k.poly(_rect(x0, y, x1, y + step / 2))
                y += step
        elif pat == "bars":
            x = x0
            while x < x1:
                L += k.poly(_rect(x, y0, x + step / 2, y1))
                x += step
        elif pat == "check":
            j = 0
            y = y0
            while y < y1:
                x = x0 + (step if j % 2 else 0)
                while x < x1:
                    L += k.poly(_rect(x, y, x + step, y + step))
                    x += 2 * step
                y += step
                j += 1
        else:
            j, y = 0, y0
            while y < y1 + step:
                x = x0 + (step / 2 if j % 2 else 0)
                while x < x1 + step:
                    L += k.ell(x, y, step * 0.23)
                    x += step
                y += step * 0.62
                j += 1
            c2 = WHITE if luminance(c) < 0.45 else ink
        if L:
            k.put(_clip(L, P, AND), c2)

    def block(u0, u1, y0, y1, c, pat=None, d=0.06, hole=None, side=None, cap=None):
        """One block on both sides: front from u0 to u1, its inner side turned to the middle."""
        c2 = side or dark(c)
        st = rng.choice([0.024, 0.032, 0.042])
        for s in (-1, 1):
            f = lambda u: s * u
            k.put(k.poly([(f(u0), y0), (f(u0 - d), y0 + d * 0.55), (f(u0 - d), y1 - d * 0.3), (f(u0), y1)]), c2)
            state = rng.getstate()
            fill(k.poly([(f(u0), y0), (f(u1), y0 - (u1 - u0) * 0.1), (f(u1), y1 + (u1 - u0) * 0.04), (f(u0), y1)]), c, pat, st)
            if cap:
                k.put(k.poly([(f(u0 - d), y0 + d * 0.55), (f(u0), y0), (f(u1), y0 - (u1 - u0) * 0.1), (f(u1 - d * 0.6), y0 - (u1 - u0) * 0.1 - 0.0)]), cap)
            if hole:
                h, a = hole
                uc, r = (u0 + u1) / 2, min(u1 - u0, y1 - y0) * a
                yc = (y0 + y1) / 2 + (0.02 if h == "round" else 0)
                hc, hd = holes
                if h == "round":
                    O = k.ell(f(uc), yc, r, r * 1.06)
                    k.put(O, hd)
                    k.put(_clip(O, k.ell(f(uc + r * 0.2), yc + r * 0.05, r, r * 1.06), AND), hc)
                elif h == "arch":
                    O = k.poly([(f(uc - r), y1 - 0.0)] + [(f(uc + r * math.cos(t)), yc - r * 0.1 + r * math.sin(t)) for t in (math.pi + math.pi * i / 30 for i in range(31))] + [(f(uc + r), y1)])
                    k.put(O, hd)
                    k.put(_clip(O, k.poly([(f(uc - r * 0.75), y1)] + [(f(uc + r * 0.2 + r * math.cos(t)), yc - r * 0.05 + r * math.sin(t)) for t in (math.pi + math.pi * i / 30 for i in range(31))] + [(f(uc + r * 1.3), y1)]), AND), hc)
                else:
                    O = k.poly(_rect(min(f(uc - r), f(uc + r)), yc - r * 1.15, max(f(uc - r), f(uc + r)), yc + r * 1.15))
                    k.put(O, hd)
                    k.put(_clip(O, k.poly([(f(uc - r * 0.72), yc - r * 0.9), (f(uc + r * 2), yc - r * 0.9), (f(uc + r * 2), yc + r * 2), (f(uc - r * 0.72), yc + r * 2)]), AND), hc)
            if s < 0:
                rng.setstate(state)

    def stairs(u0, u1, y0, y1, n, c1, c2, c3, up=1):
        """Side stairs that climb outwards (up = 1) or inwards; front of each step c1, top c2, patterned wall under them c3."""
        w, h = (u1 - u0) / n, (y1 - y0) / n
        for s in (-1, 1):
            for q in range(n):
                i = q if up > 0 else n - 1 - q
                a = u0 + i * w
                t = y1 - (q + 1) * h
                R = lambda p, r, v, z: k.poly(_rect(min(s * p, s * r), v, max(s * p, s * r), z)) if z - v > 0.001 else []
                k.put(R(a, a + w, t, y1), c3)
                e = w / 6
                for z in range(3):
                    k.put(R(a + z * 2 * e, a + (z * 2 + 1) * e, t + h, y1), mix(c3, WHITE, 0.7) if luminance(c3) < 0.5 else ink)
                k.put(R(a, a + w * 1.45 if up > 0 else a + w, t, t + h * 0.62), c1)
                k.put(k.poly([(s * a, t), (s * (a + w * 1.45), t), (s * (a + w * 1.3), t - h * 0.42), (s * (a + w * 0.15), t - h * 0.42)]), c2)
    holes = (pick(), None)
    holes = (holes[0], dark(holes[0], 0.5))
    pt = Y * 0.47 if Y < 1.3 else Y * 0.44                                    # height of the portal
    pr = min(0.17, X * 0.17)
    # a big striped tower far behind, in the middle
    tw = rng.choice(["ziggurat", "tower", "sun"])
    a, b = rng.sample([cols[0], cols[1], cols[3], WHITE], 2)
    top = Y * 0.045
    if tw == "ziggurat":
        n = 9
        for q in range(n):
            w = 0.03 + 0.2 * (q + 1) / n
            y0 = top + (pt - top) * q / n
            y1 = top + (pt - top) * (q + 1) / n + 0.002
            c = a if q % 2 == 0 else b
            for s, f in ((-1, 0.0), (1, 0.22)):
                k.put(k.poly([(0, y0 + 0.012), (s * w, y0), (s * w, y1), (0, y1 + 0.012)]), mix(c, ink, f * 0.9 if c != WHITE else 0.12 * (s > 0)))
    elif tw == "tower":
        for w, y0, c, pat in ((0.21, top + 0.16, a, "rows"), (0.15, top + 0.08, b, "bars"), (0.09, top, a, None)):
            fill(k.poly(_rect(-w, y0, w, pt)), c, pat, 0.034)
        k.put(k.ell(0, top + 0.06, 0.045), portal)
    else:
        for q in range(7):
            k.put(k.ell(0, pt - 0.12, 0.44 - q * 0.05), (a, b)[q % 2])
    # blocks from the outside in and from the back to the front
    for u, w, y0, y1 in ((0.26, 0.2, 0.14, 0.62), (0.42, 0.26, 0.04, 0.6), (0.64, 0.24, 0.1, 0.66), (0.86, 0.3, -0.02, 0.7), (1.14, 0.3, 0.08, 0.7), (1.42, 0.3, 0.0, 0.7)):
        c = pick()
        block(u, u + w, Y * (y0 + rng.uniform(-0.03, 0.03)), Y * y1, c, rng.choice(pats), 0.05)
    c = pick()
    block(0.24, 0.45, Y * 0.36, Y * 0.7, c, None, 0.05, ("round", 0.36))
    s1, s2, s3 = rng.sample(cols, 3)
    stairs(0.42, 0.74, Y * 0.27, Y * 0.52, 7, s1, mix(s2, WHITE, 0.15), s3)
    block(0.6, 0.84, Y * 0.4, Y * 0.74, pick(), rng.choice(["dots", "rows"]), 0.05)
    block(0.8, 1.12, Y * 0.46, Y * 0.86, pick(), None, 0.06, (rng.choice(["square", "round", "arch"]), 0.33))
    block(1.12, 1.6, Y * 0.42, Y * 0.86, pick(), rng.choice(pats), 0.06)
    block(0.38, 0.66, Y * 0.5, Y * 0.82, pick(), None, 0.05, (rng.choice(["round", "arch"]), 0.36))
    s1, s2, s3 = rng.sample(cols, 3)
    stairs(0.26, 0.56, Y * 0.52, Y * 0.86, 8, s1, s2, s3)
    # the portal with its stairs down to us
    rings = [cols[4] if cols[4] != sky else cols[5], cols[1], dark(portal, 0.35), portal]
    for q, r in enumerate((1.36, 1.17, 1.08, 1.0)):
        P = k.ell(0, pt, pr * r) if q != 3 else _clip(k.ell(0, pt, pr), k.ell(0, pt + pr * 0.09, pr), AND)
        k.put(P, rings[q])
    n = 11
    y0 = pt + pr * 0.62
    step_a, step_b = cols[4], mix(cols[4], portal, 0.45)
    for q in range(n):
        t = (q / n) ** 1.25
        t1 = ((q + 1) / n) ** 1.25
        w0, w1 = 0.095 + 0.13 * t, 0.095 + 0.13 * t1
        a0, a1 = y0 + (gy - y0) * t, y0 + (gy - y0) * t1
        am = a0 + (a1 - a0) * 0.42
        k.put(k.poly([(-w0, a0), (w0, a0), (w1, am), (-w1, am)]), step_b)
        k.put(k.poly(_rect(-w1, am - 0.0005, w1, a1 + 0.0005)), step_a if q % 2 == 0 else dark(step_a, 0.25))
    c = pick(cols[4])
    for s in (-1, 1):                                                         # walls along the stairs
        k.put(k.poly([(s * 0.095, y0), (s * 0.125, y0 - 0.05), (s * 0.27, gy - 0.1), (s * 0.225, gy)]), c)
        k.put(k.poly([(s * 0.125, y0 - 0.05), (s * 0.165, y0 - 0.05), (s * 0.34, gy - 0.1), (s * 0.27, gy - 0.1)]), mix(c, WHITE, 0.4))
        k.put(k.poly(_rect(min(s * 0.27, s * 0.34), gy - 0.1, max(s * 0.27, s * 0.34), gy)), dark(c, 0.15))
    # someone on the stairs
    fy, fs = y0 + (gy - y0) * 0.2, 0.1
    fc = WHITE if luminance(portal) < 0.75 else ink
    k.put(_join(k.ell(0, fy - fs * 0.9, fs * 0.085, fs * 0.11) + k.poly([(-fs * 0.1, fy - fs * 0.8), (fs * 0.1, fy - fs * 0.8), (fs * 0.2, fy - fs * 0.68), (fs * 0.22, fy - fs * 0.36), (fs * 0.2, fy - fs * 0.24), (-fs * 0.2, fy - fs * 0.24), (-fs * 0.22, fy - fs * 0.36), (-fs * 0.2, fy - fs * 0.68)])
                + k.poly(_rect(-fs * 0.12, fy - fs * 0.26, -fs * 0.02, fy)) + k.poly(_rect(fs * 0.02, fy - fs * 0.26, fs * 0.12, fy + fs * 0.03))), fc)
    # the floor with loose cubes on it
    k.put(k.poly(_rect(-hx - 0.1, gy, hx + 0.1, Y + 0.1)), floor)
    k.put(k.poly([(-0.225, gy), (0.225, gy), (0.3, gy + 0.03), (-0.3, gy + 0.03)]), dark(floor, 0.22))
    block(0.62, 0.98, Y * 0.72, Y * 0.95, pick(), None, 0.12, None, None, mix(floor, WHITE, 0.3))
    block(1.0, 1.7, Y * 0.76, Y * 0.95, pick(), rng.choice([None, "bw", "rows"]), 0.1, None, None, mix(floor, WHITE, 0.3))

    def cube(x, y, s, c):
        k.put(k.poly([(x, y), (x - s, y - s * 0.5), (x - s, y - s * 1.5), (x, y - s)]), c)
        k.put(k.poly([(x, y), (x + s, y - s * 0.5), (x + s, y - s * 1.5), (x, y - s)]), dark(c, 0.32))
        k.put(k.poly([(x, y - s), (x - s, y - s * 1.5), (x, y - s * 2), (x + s, y - s * 1.5)]), mix(c, WHITE, 0.42))
    z = 0.042
    seq = [pick() for _ in range(9)]
    for s in (-1, 1):
        for i, (r, q) in enumerate(((0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (2, 0))):
            cube(s * (0.41 + z * (2 * q + r)), gy + 0.045 - r * z * 1.0, z, seq[i])
    seal(doc, W, H)
    title = "Surreal Symmetrical Palace Of Patterned Blocks, Stairs And A Glowing Round Portal, Small Figure Walking Up, Bold Colorful Geometric Dream Architecture"
    return doc, _out("stair_palace", "Patterned Stair Palace", title, ["Surreal Stair Palace", "Geometric Dream City", "Portal And Stairs"], "Mirrored blocks with stripes, dots, stairs and round openings lead up to a glowing round gate.",
                     ["stairs", "palace", "portal", "architecture", "surreal", "symmetry", "patterned", "dream", "city", "journey", "pop art"], cols + [portal], sky)


# ---------------------------------------------------------------- the woven robe
ROBE = [("#F4EFE2", "#12121C", ["#F2C14A", "#1F5C52", "#D9572E", "#7FB8C9", "#8E2F45", "#E9A5A0"]), ("#F7E9D2", "#1A1420", ["#E8B23A", "#B5341F", "#1F6E6A", "#F08A4A", "#2A3F7A", "#7FC0B0"]), ("#FBEFE6", "#14101E", ["#F27DA0", "#5B2BB0", "#F5A83C", "#1C8FB0", "#A81E5A", "#B9E0D0"]), ("#EFE6D6", "#101418", ["#2F8A5E", "#E5C04A", "#C8482E", "#154B6E", "#E99C7A", "#8A9A4E"])]
SKIN = ["#4A2B2E", "#6E4030", "#8E5638", "#C58457", "#E7B48E"]


def robe_figure(rng, W, H, pal=None):
    pale, ink, cols = rng.choice(ROBE)
    skin = rng.choice(SKIN)
    doc = Doc(W, H, pale)
    doc.layer("Wall")
    doc.layer("Figure")
    m = min(W, H)
    page = _page(W, H)
    X, Y = W / m, H / m
    k = Kit(doc, "Wall", ink)
    k.frame(W / 2, 0, m, page)
    allc = cols + [pale, ink]

    def tile(u0, y0, w, h, kind, seed):
        """One woven tile and its mirror image."""
        import random
        for s in (-1, 1):
            r = random.Random(seed)
            c = r.sample(allc, 6)
            f = lambda u: s * (u0 + u * w)
            box = lambda a, b, p, q: k.poly(_rect(min(f(a), f(b)), y0 + p * h, max(f(a), f(b)), y0 + q * h))
            cell = box(0, 1, 0, 1)
            k.put(cell, c[0])
            if kind == "wheel":
                n = max(1, round(w / h))
                for i in range(n):
                    x, R = (i + 0.5) / n, min(w / n, h) / 2
                    for q in range(4):
                        t = q * math.pi / 2
                        P = [(f(x), y0 + h / 2)] + [(f(x) + s * R * math.cos(t + math.pi / 2 * z / 16), y0 + h / 2 + R * math.sin(t + math.pi / 2 * z / 16)) for z in range(17)]
                        k.put(k.poly(P), ink if q % 2 else pale)
            elif kind == "bars":
                seq = [1, 2, 3, 4, 3, 2, 1] if r.random() < 0.5 else [1, 2] * 5
                for i, q in enumerate(seq):
                    k.put(box(i / len(seq), (i + 1) / len(seq), 0, 1), c[q])
            elif kind == "rows":
                n = r.choice([7, 9, 11])
                for i in range(n):
                    k.put(box(0, 1, i / n, (i + 1) / n), c[1 + i % 2] if i != n // 2 else c[3])
            elif kind == "chevron":
                n = 6
                for i in range(-3, n + 1):
                    a, b, d = i / n, (i + 1) / n, 0.28
                    k.put(_clip(k.poly([(f(0), y0 + (a + d) * h), (f(0.5), y0 + a * h), (f(1), y0 + (a + d) * h), (f(1), y0 + (b + d) * h), (f(0.5), y0 + b * h), (f(0), y0 + (b + d) * h)]), cell, AND), c[(i + 6) % 5])
            elif kind == "peak":
                k.put(box(0.08, 0.92, 0.12, 0.9), c[1])
                k.put(k.poly([(f(0.08), y0 + 0.9 * h), (f(0.5), y0 + 0.12 * h), (f(0.92), y0 + 0.9 * h)]), ink if c[1] != ink else pale)
            elif kind == "slant":
                n = 5
                for i in range(-3, n + 1):
                    k.put(_clip(k.poly([(f(0), y0 + (i + 0.0) / n * h), (f(1), y0 + (i + 1.9) / n * h), (f(1), y0 + (i + 2.9) / n * h), (f(0), y0 + (i + 1.0) / n * h)]), cell, AND), c[(i + 5) % 5 + 1] if (i + 5) % 5 + 1 < 6 else c[1])
            else:                                                             # a small patchwork
                for i in range(3):
                    for j in range(3):
                        k.put(box(i / 3, (i + 1) / 3, j / 3, (j + 1) / 3), c[(i * 2 + j) % 5])
    u = 0.25 if X < 1.3 else 0.27
    n = int(X / 2 / u) + 1
    kinds = ["wheel", "bars", "rows", "chevron", "peak", "slant", "patch", "bars", "rows"]
    y, j = 0.0, 0
    prev = [None] * n
    while y < Y:
        h = u * rng.choice([1, 1, 0.5, 0.75, 1.25])
        for i in range(n):
            q = rng.choice([z for z in kinds if z != prev[i] and (z != "wheel" or h >= u * 0.49)])
            prev[i] = q
            if q == "wheel" and h > u * 1.01:
                q = "peak"
            tile(i * u, y, u, h, q, rng.randrange(10 ** 9))
        y += h
        j += 1
    # ------------------------------------------------ the figure, from the back, on the middle line
    k.layer = "Figure"
    many = X > 1.25 and rng.random() < 0.6
    F = min(Y * (0.96 if not many else 0.94), X * 1.9)
    top = Y - F * 0.985
    robes = 3 if many else 1
    for fig in ((0, 2, 1) if many else (0,)):
        k.frame(W / 2 + (fig - 1) * min(X * 0.31, 0.46) * m if many else W / 2, top * m, F * (1.0 if fig == 1 or not many else 0.93) * m, page)
        if fig != 1 and many:
            k.cy = (Y - F * 0.93 * 0.985) * m
        _robe(k, rng, cols, pale, ink, skin if not many else rng.choice(SKIN))
    seal(doc, W, H)
    title = f"{'Three Figures' if robes > 1 else 'Figure'} From Behind In {'Long Patterned Robes' if robes > 1 else 'A Long Patterned Robe'} Before A Wall Of Geometric Textile Tiles, Symmetrical Woven Stripes, Contemporary Fashion Art"
    return doc, _out("robe_figure", "Woven Robe Figure", title, ["Woven Robe Figure", "Geometric Textile Portrait", "Patterned Fashion Art"], "Standing figures seen from the back; robes and wall are made of the same striped and checked bands.",
                     ["fashion", "woman", "robe", "textile", "woven", "stripes", "symmetry", "culture", "pattern", "wall art", "figure"], cols, pale)


def _robe(k, rng, cols, pale, ink, skin):
    c = cols[:]
    rng.shuffle(c)
    pose = rng.choice(["down", "down", "hips"])
    dk = mix(skin, ink, 0.35)
    # feet and legs
    for s in (-1, 1):
        k.put(k.poly([(s * 0.004, 0.9), (s * 0.034, 0.9), (s * 0.032, 0.945), (s * 0.042, 0.962), (s * 0.088, 0.988), (s * 0.085, 0.996), (s * 0.02, 0.996), (s * 0.004, 0.985)]), skin)
    # sleeves with bands across them
    for s in (-1, 1):
        if pose == "hips":
            arm = [(s * 0.13, 0.33), (s * 0.165, 0.33), (s * 0.172, 0.36), (s * 0.1, 0.425), (s * 0.085, 0.4)]
            hand = [(s * 0.108, 0.392), (s * 0.115, 0.415), (s * 0.085, 0.435), (s * 0.066, 0.43), (s * 0.068, 0.408), (s * 0.088, 0.396)]
            slv = [(s * 0.06, 0.168), (s * 0.103, 0.182), (s * 0.196, 0.325), (s * 0.13, 0.385), (s * 0.06, 0.29)]
        else:
            arm = [(s * 0.12, 0.36), (s * 0.142, 0.35), (s * 0.15, 0.44), (s * 0.13, 0.445)]
            hand = [(s * 0.13, 0.43), (s * 0.151, 0.43), (s * 0.158, 0.475), (s * 0.15, 0.51), (s * 0.136, 0.515), (s * 0.128, 0.475)]
            slv = [(s * 0.06, 0.168), (s * 0.103, 0.182), (s * 0.178, 0.385), (s * 0.088, 0.43), (s * 0.06, 0.33)]
        k.put(k.poly(smooth(arm, True, 6)), skin)
        k.put(k.poly(smooth(hand, True, 6)), skin)
        S = k.poly(slv)
        nb = 10
        ax, ay = 0.36, 0.93                                                   # bands lie across the sleeve
        for i in range(-3, nb + 5):
            v0, v1 = 0.12 + i * 0.03, 0.12 + (i + 1) * 0.03
            k.put(_clip(k.poly([(s * 0.0, v0 / ay), (s * 0.4, (v0 - 0.4 * ax) / ay), (s * 0.4, (v1 - 0.4 * ax) / ay), (s * 0.0, v1 / ay)]), S, AND), [c[0], c[1], pale, c[2], c[3], c[0], c[4]][(i + 3) % 7])
    # skirt: rays from the waist crossed by bands, a loose plaid
    wy, hy = 0.4, 0.915
    ww, hw = 0.07, rng.uniform(0.17, 0.2)
    nr, nb = 13, rng.choice([20, 24, 28])
    bands = [rng.randrange(6) for _ in range(nb)]
    at = lambda a, t: (a * (ww + (hw - ww) * t ** 0.85), wy + (hy - wy) * t + 0.018 * (1 - abs(a)) * t)
    dots = rng.randrange(nb // 2, nb - 5)
    for j in range(nb):
        for i in range(nr):
            a0, a1 = -1 + 2 * i / nr, -1 + 2 * (i + 1) / nr
            t0, t1 = j / nb, (j + 1) / nb
            q = abs(i - nr // 2)
            col = c[bands[j]] if q % 2 == 0 else c[(bands[j - j % 2] + 2 + q % 3) % 6]
            if q == 0:
                col = pale
            if j == nb - 1:
                col = c[3] if q % 2 else c[1]
            e = 0.0008
            P = [at(a0, t0), at(a1 + e, t0), at(a1 + e, t1 + 0.002), at(a0, t1 + 0.002)]
            k.put(k.poly(P), col)
            if dots <= j < dots + 4 and q:
                x, y = at((a0 + a1) / 2, (t0 + t1) / 2)
                r = (at(a1, t0)[0] - at(a0, t0)[0]) * 0.38
                k.put(k.ell(x, y, r, r, math.pi / 2 * ((i + j) % 2) * 2, math.pi / 2 * ((i + j) % 2) * 2 + math.pi), ink)
                k.put(k.ell(x, y, r, r, math.pi + math.pi * ((i + j) % 2), TAU + math.pi * ((i + j) % 2)), pale)
    # the back of the robe: long stripes and a button row
    B = k.poly(smooth([(-0.094, 0.196), (-0.066, 0.17), (0, 0.166), (0.066, 0.17), (0.094, 0.196)], False, 10) + [(0.1, 0.4), (-0.1, 0.4)])
    k.put(B, c[0])
    seq = [pale, c[4], c[1], c[2], c[0], c[3], c[5], c[1], c[0], c[2]]
    for i in range(10):
        for s in (-1, 1):
            a, b = i * 0.0102, (i + 1) * 0.0102 + 0.0004
            k.put(_clip(k.poly(_rect(min(s * a, s * b), 0.1, max(s * a, s * b), 0.45)), B, AND), seq[i])
    for s in (-1, 1):
        k.put(k.poly(_rect(min(s * 0.012, s * 0.034), 0.172, max(s * 0.012, s * 0.034), 0.4)), c[2])
        for i in range(12):
            y, r = 0.182 + i * 0.0188, 0.0092
            for q in range(4):
                k.put(k.ell(s * 0.023, y, r, r, 0, 0.01) and k.poly([(s * 0.023, y)] + [(s * 0.023 + r * math.cos(q * math.pi / 2 + z * math.pi / 20), y + r * math.sin(q * math.pi / 2 + z * math.pi / 20)) for z in range(11)]), ink if q % 2 else pale)
    k.put(k.poly(_rect(-0.075, 0.396, 0.075, 0.408)), c[5])
    # neck and hair
    k.put(k.poly(smooth([(-0.066, 0.172), (-0.034, 0.158), (-0.03, 0.11), (0.03, 0.11), (0.034, 0.158), (0.066, 0.172), (0, 0.178)], True, 8)), skin)
    hair = rng.choice([ink, ink, mix(ink, "#5A2A18", 0.6)])
    how = rng.choice(["sweep", "bun", "crown", "round"])
    if how == "sweep":
        k.put(k.ell(0.044, 0.09, 0.008, 0.014), dk)
        k.put(k.poly(smooth([(0.0, 0.012), (0.036, 0.024), (0.046, 0.06), (0.036, 0.1), (0.012, 0.135), (-0.03, 0.16), (-0.062, 0.17), (-0.046, 0.145), (-0.046, 0.1), (-0.05, 0.055), (-0.036, 0.022)], True, 10)), hair)
    elif how == "bun":
        for s in (-1, 1):
            k.put(k.ell(s * 0.044, 0.092, 0.008, 0.014), dk)
        k.put(k.ell(0, 0.075, 0.046, 0.056), hair)
        k.put(k.ell(0, 0.018, 0.026, 0.024), hair)
        k.put(k.box(-0.022, 0.032, 0.022, 0.042, 0.005), c[1])
    elif how == "crown":
        for s in (-1, 1):
            k.put(k.ell(s * 0.044, 0.095, 0.008, 0.014), dk)
        k.put(k.ell(0, 0.082, 0.045, 0.05), hair)
        for i in range(5):                                                    # a wound headscarf
            k.put(k.ell(0, 0.062 - i * 0.012, 0.05 - i * 0.004, 0.022), [c[1], c[0], c[4], c[3], c[5]][i])
    else:
        k.put(k.ell(0, 0.072, 0.066, 0.064), hair)
    if how != "sweep":
        for s in (-1, 1):                                                     # earrings
            k.put(k.poly([(s * 0.047, 0.106), (s * 0.056, 0.13), (s * 0.038, 0.13)]), c[4])


# ---------------------------------------------------------------- lounge
LOUNGE = [("#F9C3A8", "#2F7F8C", "#E8503A", "#F7D66A", "#1C2B4F"), ("#FF9BB8", "#6A3CF0", "#FF4A2E", "#FFD23A", "#1E0A5C"), ("#FFB52E", "#0F9E9A", "#E8352E", "#FFE9C8", "#0B2F5C"), ("#8FE0D0", "#F0506E", "#FFB62E", "#2A6FE0", "#1A1450"), ("#FF7A3C", "#2F2FC8", "#FFD84A", "#FF9CC4", "#14104A")]


def pop_lounge(rng, W, H, pal=None):
    a, b, c, d, navy = rng.choice(LOUNGE)
    doc = Doc(W, H, a)
    doc.layer("Room")
    doc.layer("Figure")
    m = min(W, H)
    page = _page(W, H)
    X, Y = W / m, H / m
    k = Kit(doc, "Room", "#000000")
    k.frame(0, 0, m, page)
    black = "#0A0A0A"
    skin = rng.choice([WHITE, WHITE, "#FFE3CF", "#C98458", "#7A4730"])
    fl = rng.choice([-1, 1])
    cx = X * (0.5 + 0.1 * fl)
    M = lambda x: cx + fl * x                                                 # the figure may face either way
    P = lambda pts: k.poly([(M(x), y) for x, y in pts])
    base = Y
    # the wall: a tall window with the view, or a striped wall with pictures
    room = rng.choice(["window", "window", "pictures"])
    lx = M(-0.42)
    if room == "window":
        ww, wt = 0.3, base - 0.9
        night = rng.random() < 0.5
        k.put(k.poly(_rect(0, base - 0.16, X, Y)), mix(a, navy, 0.16))
        O = k.box(lx - ww, wt, lx + ww, base + 0.5, ww)
        k.put(k.box(lx - ww - 0.03, wt - 0.03, lx + ww + 0.03, base + 0.5, ww + 0.03), d if d != a else c)
        O = _clip(O, k.poly(_rect(0, 0, X, base - 0.16)), AND)
        k.put(O, navy if night else b)
        k.put(_clip(O, k.ell(lx + fl * 0.08, wt + 0.25, 0.1), AND), d if night else WHITE)
        if night:
            k.put(_clip(O, k.ell(lx + fl * 0.12, wt + 0.22, 0.09), AND), navy)
            for _ in range(16):
                k.put(_clip(O, k.ell(lx + rng.uniform(-ww, ww), wt + rng.uniform(0.03, 0.4), 0.004), AND), WHITE)
            x = lx - ww
            while x < lx + ww:                                                # a skyline with lit windows
                w_, h_ = rng.uniform(0.05, 0.1), rng.uniform(0.12, 0.34)
                col = rng.choice([b, mix(b, navy, 0.4), c])
                k.put(_clip(O, k.poly(_rect(x, base - 0.16 - h_, x + w_, base)), AND), col)
                for i in range(int(h_ / 0.035)):
                    for j in range(2):
                        if rng.random() < 0.6:
                            k.put(_clip(O, k.poly(_rect(x + w_ * (0.2 + 0.4 * j), base - 0.15 - h_ + i * 0.035, x + w_ * (0.4 + 0.4 * j), base - 0.133 - h_ + i * 0.035)), AND), d)
                x += w_
        else:
            for q, (px, r_, col) in enumerate(((-0.2, 0.3, c), (0.22, 0.34, navy), (-0.02, 0.22, d))):
                k.put(_clip(O, k.ell(lx + px, base - 0.05, r_, r_ * 0.95), AND), col)
        k.put(_clip(O, k.poly(_rect(lx - 0.008, 0, lx + 0.008, Y)), AND), d if d != a else c)
        k.put(_clip(O, k.poly(_rect(0, wt + 0.36, X, wt + 0.376)), AND), d if d != a else c)
    else:
        for q in range(int(X / 0.09) + 1):
            if q % 2:
                k.put(k.poly(_rect(q * 0.09, 0, q * 0.09 + 0.09, Y)), mix(a, WHITE, 0.22))
        for px, py, w_, h_ in ((-0.72, 0.8, 0.13, 0.17), (-0.44, 0.88, 0.1, 0.1), (-0.4, 0.62, 0.12, 0.09), (0.44, 0.9, 0.12, 0.15)):
            x, y = M(px), base - py
            k.put(k.poly(_rect(x - w_ - 0.012, y - 0.012, x + w_ + 0.012, y + h_ * 1.6 + 0.012)), navy)
            k.put(k.poly(_rect(x - w_, y, x + w_, y + h_ * 1.6)), rng.choice([b, d, WHITE]))
            I = k.poly(_rect(x - w_, y, x + w_, y + h_ * 1.6))
            q = rng.choice(["sun", "half", "bars"])
            if q == "sun":
                k.put(_clip(I, k.ell(x, y + h_ * 1.6, w_ * 0.8), AND), c)
            elif q == "half":
                k.put(_clip(I, k.ell(x, y + h_ * 0.8, w_ * 0.6, w_ * 0.6, -math.pi / 2, math.pi / 2), AND), navy)
                k.put(_clip(I, k.ell(x, y + h_ * 0.8, w_ * 0.6, w_ * 0.6, math.pi / 2, 1.5 * math.pi), AND), c)
            else:
                for z in range(4):
                    k.put(k.poly(_rect(x - w_ * 0.8 + z * w_ * 0.42, y + h_ * 0.3 + z * h_ * 0.2, x - w_ * 0.58 + z * w_ * 0.42, y + h_ * 1.6)), (c, navy)[z % 2])
    # a tall potted palm behind the sofa
    px, py = M(0.52), base - 0.3
    for q in range(7):
        r_ = (q - 3) * 0.42 + 0.1
        L_, e = rng.uniform(0.34, 0.46), []
        for t in (i / 16 for i in range(17)):
            e.append((px + math.sin(r_) * L_ * t, py - 0.08 - math.cos(r_ * 0.7) * L_ * t + 0.3 * abs(r_) * L_ * t * t))
        up = [(x - 0.034 * math.sin(math.pi * i / 16), y - 0.018 * math.sin(math.pi * i / 16)) for i, (x, y) in enumerate(e)]
        lo = [(x + 0.034 * math.sin(math.pi * i / 16), y + 0.018 * math.sin(math.pi * i / 16)) for i, (x, y) in enumerate(e)]
        g = b if room == "pictures" or b not in (a,) else navy
        k.put(k.poly(up + e[::-1]), g)
        k.put(k.poly(lo + e[::-1]), mix(g, navy, 0.55))
    # sofa
    k.put(k.box(min(M(0.02), M(0.62)), base - 0.26, max(M(0.02), M(0.62)), base + 0.3, 0.12), c)
    k.layer = "Figure"
    # ------------------------------------------------ the figure leans back on the sofa, seen from the side
    sleeve = rng.choice([navy, black, d])
    body = rng.choice([black, black, navy])
    if sleeve == body:
        sleeve = c if body != c else b
    trunk = smooth([(-0.005, base - 0.475), (0.03, base - 0.5), (0.115, base - 0.505), (0.2, base - 0.475), (0.215, base - 0.4), (0.16, base - 0.3), (0.06, base - 0.2), (-0.03, base - 0.06), (-0.12, base + 0.02), (-0.42, base + 0.02), (-0.5, base - 0.09), (-0.46, base - 0.155), (-0.33, base - 0.215), (-0.2, base - 0.25), (-0.1, base - 0.265), (-0.06, base - 0.34), (-0.045, base - 0.42)], True, 10)
    # far arm, bent up to hold a glass
    hx, hy = -0.17, base - 0.5
    k.put(P(smooth([(-0.02, base - 0.46), (-0.05, base - 0.4), (-0.13, base - 0.285), (-0.19, base - 0.28), (-0.205, base - 0.33), (-0.175, base - 0.4), (-0.1, base - 0.46)], True, 8)), sleeve)
    k.put(P(smooth([(-0.2, base - 0.3), (-0.215, base - 0.33), (-0.19, base - 0.42), (-0.175, hy + 0.02), (-0.145, hy + 0.02), (-0.15, base - 0.4), (-0.16, base - 0.31)], True, 8)), skin)
    k.put(P(trunk), body)
    wear = rng.choice(["stripes", "dots", "plain"])
    B_ = _clip(P(trunk), page, AND)
    pcol = rng.choice([q for q in (WHITE, d, b) if q != body])
    if wear == "stripes":
        for q in range(26):
            k.put(_clip(P([(-0.6, base - 0.52 + q * 0.034), (0.3, base - 0.6 + q * 0.034), (0.3, base - 0.588 + q * 0.034), (-0.6, base - 0.508 + q * 0.034)]), B_, AND), pcol)
    elif wear == "dots":
        for q in range(16):
            for z in range(24):
                k.put(_clip(k.ell(M(-0.52 + z * 0.034 + (q % 2) * 0.017), base - 0.5 + q * 0.034, 0.0065), B_, AND), pcol)
    # neck and head
    k.put(P(smooth([(0.036, base - 0.485), (0.052, base - 0.535), (0.052, base - 0.6), (0.13, base - 0.6), (0.135, base - 0.54), (0.16, base - 0.488), (0.1, base - 0.47)], True, 8)), body if rng.random() < 0.6 else skin)
    from .profiles import _curve
    f, ox, oy = -0.0345, 0.247, base - 0.86                                   # the head from the profile portraits' own construction, here facing the other way
    T = lambda pts: [(ox + x * f, oy + y * -f) for x, y in pts]
    face = _curve((5.7, 1.3), ((6.35, 1.7), (6.62, 2.5), (6.52, 3.25)), ((6.48, 3.6), (6.22, 3.75), (6.24, 4.1)), ((6.3, 4.6), (6.85, 5.15), (7.2, 5.62)), ((7.36, 5.86), (7.12, 6.12), (6.72, 6.1)), ((6.5, 6.12), (6.52, 6.35), (6.56, 6.5)),
                  ((6.84, 6.62), (6.98, 6.86), (6.62, 7.0)), ((6.92, 7.12), (6.86, 7.44), (6.5, 7.46)), ((6.3, 7.52), (6.4, 7.72), (6.48, 7.95)), ((6.6, 8.5), (6.1, 8.82), (5.6, 8.74)), ((4.7, 8.6), (3.7, 8.0), (3.25, 7.1)), ((2.4, 5.6), (2.2, 3.4), (3.1, 2.0)), ((3.8, 1.0), (5.0, 0.9), (5.7, 1.3)))
    hat = rng.choice(["scarf", "beret", "none", "scarf"])
    hx0, hy0 = T([(3.9, 3.6)])[0]
    hc = c if hat != "none" else None
    k.put(P(T(face)), skin)
    hair = black if body != black or hat != "none" else navy
    k.put(P(T(_curve((6.4, 2.3), ((6.2, 0.4), (1.7, -0.6), (1.6, 3.6)), ((1.45, 5.4), (1.5, 6.6), (2.3, 7.4)), ((3.2, 7.4), (4.2, 7.2), (4.9, 6.5)), ((4.1, 6.4), (3.9, 5.6), (4.1, 4.8)), ((4.3, 3.7), (5.4, 3.3), (6.4, 2.3))))), hair)
    if hat == "scarf":                                                        # a wide band knotted at the back
        k.put(P(T(smooth([(6.3, 1.35), (6.5, 2.35), (4.6, 2.9), (2.9, 4.3), (1.5, 4.6), (1.5, 3.2), (2.6, 1.6), (4.4, 0.7)], True, 10))), hc)
        k.put(P(T(smooth([(1.7, 4.2), (0.2, 3.4), (-0.4, 4.6), (1.0, 4.7), (0.2, 6.0), (1.3, 6.0)], True, 8))), mix(hc, navy, 0.25))
    if hat == "beret":
        k.put(P(T(smooth([(6.4, 1.9), (4.4, 1.5), (2.0, 2.5), (0.6, 2.6), (0.4, 0.9), (2.4, -0.7), (5.2, -0.2)], True, 10))), hc)
    # closed eye, brow, lips, earring
    k.put(P(T(smooth([(5.35, 4.55), (5.7, 4.2), (6.1, 4.3), (6.22, 4.65), (5.8, 4.85)], True, 8))), a if a != skin else d)
    k.put(P(T(smooth([(5.2, 4.72), (5.7, 4.98), (6.22, 4.72), (5.75, 5.12)], True, 8))), black)
    k.put(P(T(smooth([(5.0, 3.7), (5.6, 3.35), (6.2, 3.55), (5.6, 3.5)], True, 8))), black)
    k.put(P(T(_curve((6.56, 6.5), ((6.84, 6.62), (6.98, 6.86), (6.62, 7.0)), ((6.92, 7.12), (6.86, 7.44), (6.5, 7.46)), ((6.2, 7.3), (6.0, 7.1), (5.85, 6.98)), ((6.1, 6.8), (6.3, 6.55), (6.56, 6.5))))), c if c != skin else "#D7263D")
    ex, ey = T([(3.95, 6.9)])[0]
    k.put(k.ell(M(ex), ey, 0.016), d)
    # hand and glass
    k.put(P(smooth([(-0.185, hy + 0.045), (-0.19, hy + 0.01), (-0.182, hy - 0.018), (-0.16, hy - 0.026), (-0.138, hy - 0.012), (-0.138, hy + 0.02), (-0.15, hy + 0.05)], True, 8)), skin)
    drink = rng.choice(["mug", "book", "mug", "phone"])
    gx, gy = -0.16, hy - 0.035
    if drink == "mug":
        k.put(pen(k, [(M(gx - 0.034 + 0.02 * math.cos(t)), gy - 0.03 + 0.02 * math.sin(t)) for t in (TAU * i / 20 for i in range(20))], 0.009, True), d if d != a else WHITE)
        k.put(P([(gx - 0.034, gy - 0.075), (gx + 0.034, gy - 0.075), (gx + 0.03, gy + 0.012), (gx - 0.03, gy + 0.012)]), d if d != a else WHITE)
        k.put(P([(gx - 0.034, gy - 0.045), (gx + 0.034, gy - 0.045), (gx + 0.033, gy - 0.02), (gx - 0.033, gy - 0.02)]), c)
        for z in (-1, 1):
            k.put(pen(k, smooth([(M(gx + z * 0.012), gy - 0.09), (M(gx + z * 0.012 + 0.008), gy - 0.115), (M(gx + z * 0.012 - 0.004), gy - 0.14), (M(gx + z * 0.012 + 0.006), gy - 0.165)], False, 6), 0.005), WHITE)
    elif drink == "book":
        k.put(P([(gx - 0.085, gy - 0.115), (gx + 0.004, gy - 0.095), (gx + 0.012, gy + 0.03), (gx - 0.077, gy + 0.012)]), c)
        k.put(P([(gx + 0.004, gy - 0.095), (gx + 0.05, gy - 0.115), (gx + 0.056, gy + 0.008), (gx + 0.012, gy + 0.03)]), mix(c, navy, 0.35))
        k.put(P([(gx - 0.066, gy - 0.085), (gx - 0.016, gy - 0.074), (gx - 0.012, gy - 0.05), (gx - 0.062, gy - 0.06)]), WHITE)
    else:
        k.put(P([(gx - 0.026, gy - 0.095), (gx + 0.022, gy - 0.1), (gx + 0.03, gy + 0.012), (gx - 0.018, gy + 0.018)]), navy)
        k.put(P([(gx - 0.018, gy - 0.085), (gx - 0.002, gy - 0.087), (gx - 0.001, gy - 0.07), (gx - 0.017, gy - 0.068)]), d if d != a else WHITE)
    for q in range(3):                                                        # fingers over the glass
        k.put(pen(k, [(M(gx + 0.024), hy + 0.012 - q * 0.013), (M(gx - 0.012), hy + 0.004 - q * 0.013)], 0.011), skin)
        k.put(k.ell(M(gx - 0.014), hy + 0.004 - q * 0.013, 0.0055, 0.0045), c)
    # near arm, along the back of the sofa
    k.put(P(smooth([(0.14, base - 0.5), (0.21, base - 0.485), (0.29, base - 0.38), (0.345, base - 0.29), (0.32, base - 0.255), (0.26, base - 0.275), (0.21, base - 0.35), (0.165, base - 0.42)], True, 8)), sleeve)
    k.put(P(smooth([(0.345, base - 0.3), (0.35, base - 0.262), (0.3, base - 0.245), (0.2, base - 0.24), (0.13, base - 0.225), (0.1, base - 0.23), (0.11, base - 0.26), (0.2, base - 0.28), (0.29, base - 0.295)], True, 8)), skin)
    for q, (dx, dy) in enumerate(((-0.038, 0.012), (-0.034, 0.03), (-0.02, 0.043), (-0.004, 0.047))):
        k.put(pen(k, [(M(0.125), base - 0.24), (M(0.105 + dx * 0.5), base - 0.236 + dy * 0.6), (M(0.105 + dx), base - 0.235 + dy)], 0.0125), skin)
        k.put(k.ell(M(0.105 + dx), base - 0.231 + dy, 0.0052, 0.0065), c if c != skin else d)
    # beads
    if rng.random() < 0.6:
        for z in range(9):
            t = math.pi * z / 8
            k.put(k.ell(M(0.096 - 0.052 * math.cos(t)), base - 0.487 + 0.06 * math.sin(t), 0.0095), [d, WHITE, c][z % 3])
    # a cat asleep on the seat, or a small round table with a record player
    if rng.random() < 0.55:
        qx, qy, col = M(-0.4), base - 0.12, d if d != a else WHITE
        k.put(k.poly(smooth([(qx - 0.13, qy + 0.02), (qx - 0.1, qy - 0.07), (qx, qy - 0.1), (qx + 0.1, qy - 0.06), (qx + 0.13, qy + 0.02)], False, 10)), col)
        hx_ = qx - fl * 0.105
        k.put(_join(k.ell(hx_, qy - 0.025, 0.05, 0.044) + k.poly([(hx_ - 0.045, qy - 0.035), (hx_ - 0.04, qy - 0.09), (hx_ - 0.006, qy - 0.062)]) + k.poly([(hx_ + 0.045, qy - 0.035), (hx_ + 0.04, qy - 0.09), (hx_ + 0.006, qy - 0.062)])), mix(col, navy, 0.12))
        for z in (-1, 1):
            k.put(pen(k, smooth([(hx_ + z * 0.022 - 0.01, qy - 0.028), (hx_ + z * 0.022, qy - 0.021), (hx_ + z * 0.022 + 0.01, qy - 0.028)], False, 4), 0.0035), navy)
        k.put(k.poly([(hx_ - 0.006, qy - 0.012), (hx_ + 0.006, qy - 0.012), (hx_, qy - 0.005)]), c)
        k.put(pen(k, smooth([(qx + fl * 0.11, qy + 0.006), (qx + fl * 0.16, qy - 0.02), (qx + fl * 0.17, qy + 0.04)], False, 8), 0.02), col)
        k.put(k.poly(_rect(0, base - 0.1, X, Y)) and k.box(qx - 0.24, base - 0.105, qx + 0.24, base + 0.2, 0.05), navy)
    else:
        tx = M(-0.42)
        k.put(k.poly(_rect(tx - 0.014, base - 0.1, tx + 0.014, base + 0.1)), navy)
        k.put(k.box(tx - 0.21, base - 0.12, tx + 0.21, base - 0.09, 0.015), navy)
        k.put(k.box(tx - 0.15, base - 0.185, tx + 0.15, base - 0.12, 0.012), b if b != c else d)
        k.put(k.ell(tx - 0.03, base - 0.187, 0.1, 0.018), black)
        k.put(k.ell(tx - 0.03, base - 0.187, 0.03, 0.006), d if d != a else WHITE)
        k.put(pen(k, [(tx + 0.12, base - 0.205), (tx + 0.1, base - 0.235), (tx + 0.02, base - 0.196)], 0.006), WHITE)
        for z in (0, 1):
            k.put(k.ell(tx + 0.09 + z * 0.03, base - 0.15, 0.009), WHITE)
    if X > 1.25:                                                              # room for a side table with a record or a vase
        sx = M(-0.92) if 0.1 < M(-0.92) < X - 0.1 else M(0.82)
        k.put(k.poly(_rect(sx - 0.012, base - 0.2, sx + 0.012, base + 0.1)), navy)
        k.put(k.ell(sx, base - 0.2, 0.15, 0.03), c if abs(sx - M(-0.44)) > 0.4 else d)
        k.put(k.ell(sx, base - 0.29, 0.06, 0.082), b if sx < M(-0.2) or fl < 0 else d)
        k.put(_clip(k.ell(sx, base - 0.29, 0.06, 0.082), k.poly(_rect(sx, 0, sx + 1, Y)), AND), navy)
        for q, r in enumerate((-0.5, 0.0, 0.5)):
            e = (sx + 0.26 * math.sin(r), base - 0.36 - 0.24 * math.cos(r))
            k.put(pen(k, [(sx, base - 0.36), e], 0.006), navy)
            k.put(k.ell(e[0], e[1], 0.042), [c, d, WHITE][q])
            k.put(k.ell(e[0], e[1], 0.042, 0.042, -math.pi / 2, math.pi / 2), [navy, b, c][q])
    seal(doc, W, H)
    title = f"Stylish Woman Relaxing On A Sofa {dict(mug='With A Hot Drink', book='Reading A Book', phone='With Her Phone')[drink]}, Flat Pop Art Living Room With {'Tall Window' if room == 'window' else 'Framed Pictures'} And Plant, Bold Color Block Illustration"
    return doc, _out("pop_lounge", "Pop Lounge Scene", title, ["Pop Lounge Scene", "Color Block Woman On Sofa", "Retro Lounge Poster"], "A figure in profile leans back on a sofa at home, all in flat bright colours.",
                     ["woman", "lounge", "sofa", "fashion", "relax", "at home", "color block", "poster", "interior", "retro", "cozy", {"mug": "coffee", "book": "reading", "phone": "phone"}[drink]], [a, b, c, d, navy], a)


STYLES = {"duo_rooms": "Two-color isometric furniture", "duo_office": "Two-color isometric office", "duo_kitchen": "Two-color isometric kitchen", "icon_collage": "Cut paper collage with line icons", "stair_palace": "Patterned stair palace", "robe_figure": "Figure in a woven robe", "pop_lounge": "Pop lounge scenes"}
GENERATORS = {k: globals()[k] for k in STYLES}
