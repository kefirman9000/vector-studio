"""After the references (own designs):
  facet_melt   - clowns that melt, cut into bright facets
  crystal_cave - a cave in many layers with glowing crystals and a lake"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge
from .geoart21 import _start
from .geoart34 import _cutter, _mir, _sym
from .geoart36 import _face
from .retro3d import seal


def facet_melt(rng, W, H, pal=None):
    (b0, b1, fur, fur2, pale, night), doc, k, X, Y, P, facets = _face(rng, W, H, 0.8, 0.0, 0.62)
    v = rng.uniform
    tall = Y > 1.3
    red = ["#5A0A2E", "#A8123A", "#E0263A", "#FF5A3A", "#FF8F5A", "#FFC0A0"]
    reds = _cutter(rng, k, P, red, red, pale, night)
    A, B = ("f", "g") if rng.random() < 0.55 else ("g", "f")
    mood = rng.choice(["grin", "sad", "teeth", "grin"])
    deep = 1.4 if tall else 1.0                                               # how far things run down

    def drips(x0, x1, y, lens, w=None):
        """The lower edge of something that melts, from x1 back to x0: long and short runs with pointed drops."""
        n = len(lens)
        R = []
        g = (x1 - x0) / n
        for i in range(n - 1, -1, -1):
            a, b, L = x0 + g * i, x0 + g * (i + 1), lens[i]
            c = (a + b) / 2
            if L < 0.05:
                R += [(b, y), (c, y + L + 0.02)]
                continue
            q = g * 0.3
            R += [(b, y), (c + q, y + 0.1 * L + 0.02), (c + q * 0.8, y + L * 0.62), (c + q * 1.15, y + L * 0.86), (c, y + L), (c - q * 1.15, y + L * 0.86), (c - q * 0.8, y + L * 0.62), (c - q, y + 0.1 * L + 0.02)]
        R.append((x0, y))
        return R
    lens = lambda n, a, b: [v(a, b) * deep if i % 2 == rng.choice([0, 1]) or rng.random() < 0.35 else v(0.02, 0.05) for i in range(n)]
    # hair runs down at both sides
    for z in (-1, 1):
        n = 9
        up = [(0.2 + 0.31 * math.sin(math.pi * 0.62 * i / n) * (1.0 if i % 2 else 0.84), -0.3 - 0.0 * i + 0.052 * i * i / n * 1.25) for i in range(n + 1)]
        up = [(0.16, -0.32), (0.24, -0.47), (0.31, -0.36), (0.42, -0.42), (0.43, -0.29), (0.56, -0.26), (0.5, -0.15), (0.63, -0.06), (0.54, 0.02), (0.6, 0.12)]
        R = up + drips(0.26, 0.58, 0.18, [v(0.15, 0.3) * deep, v(0.3, 0.52) * deep, v(0.1, 0.25) * deep, v(0.28, 0.45) * deep])
        facets(R if z > 0 else _mir(R), A, 0.44, 0.7, 0.12)
        R = [(0.26, -0.25), (0.35, -0.33), (0.38, -0.24), (0.47, -0.2), (0.44, -0.1), (0.52, -0.02), (0.46, 0.08)] + drips(0.28, 0.46, 0.12, [v(0.08, 0.2), v(0.15, 0.3), v(0.05, 0.15)])
        facets(R if z > 0 else _mir(R), A, 0.7, 0.6, 0.1)
    # the face, longer than it should be, with runs along the chin
    L = [v(0.05, 0.14) * deep, v(0.18, 0.4) * deep, v(0.03, 0.08), v(0.26, 0.5) * deep, v(0.06, 0.2) * deep, v(0.3, 0.55) * deep, v(0.02, 0.06), v(0.16, 0.38) * deep, v(0.04, 0.12) * deep]
    skin = [(-0.3, 0.33), (-0.35, 0.14), (-0.37, -0.06), (-0.345, -0.24), (-0.26, -0.38), (-0.13, -0.455), (0, -0.47), (0.13, -0.455), (0.26, -0.38), (0.345, -0.24), (0.37, -0.06), (0.35, 0.14), (0.3, 0.33)] + drips(-0.29, 0.29, 0.4, L)
    facets(skin, "p", 0.74, 0.5, 0.105)
    both = lambda R, *a, **o: (facets(R, *a, **o), facets(_mir(R), *a, **o))
    both([(0.18, 0.12), (0.27, 0.08), (0.335, 0.13), (0.31, 0.23), (0.27, 0.36), (0.24, 0.25)], "p", 0.2, 0.5, 0.1)
    # eyes at different heights, the paint runs down
    C = rng.choice([A, B, "g"])
    iris = rng.choice([fur2[1], fur2[2], "#3FAE5A", "#8A4FD0"])
    ys = [-0.1 + v(-0.03, 0.02), -0.03 + v(0.0, 0.07)]
    if rng.random() < 0.5:
        ys.reverse()
    for z, ey, r in ((-1, ys[0], v(0.066, 0.078)), (1, ys[1], v(0.066, 0.082))):
        ex = 0.155
        R = [(ex - 0.11, ey), (ex - 0.07, ey - 0.13), (ex + 0.02, ey - 0.18), (ex + 0.11, ey - 0.1), (ex + 0.12, ey + 0.04)] + drips(ex - 0.1, ex + 0.11, ey + 0.08, [v(0.05, 0.14), v(0.2, 0.36), v(0.04, 0.2)])
        facets(R if z > 0 else _mir(R), C, 0.45, 0.8, 0.09)
        E = _rot([(-1.12 * r, 0.1 * r), (-0.6 * r, -0.66 * r), (0.35 * r, -0.74 * r), (1.12 * r, -0.05 * r), (0.5 * r, 0.66 * r), (-0.45 * r, 0.7 * r)], v(-0.1, 0.35))
        T = lambda pts: P([(z * (ex + a), ey + b) for a, b in pts])
        k.put(T([(a * 1.3, b * 1.34) for a, b in E]), night[0])
        k.put(T(E), WHITE)
        k.put(_clip(T(E), T([(-0.5 * r, 0.3 * r), (0, -r), (2 * r, -r), (2 * r, 2 * r)]), AND), pale[0])
        dx, dy = v(-0.15, 0.15) * r, v(-0.1, 0.25) * r
        O = lambda q, n=9: P([(z * ex + dx + q * r * math.cos(TAU * i / n), ey + dy + q * r * math.sin(TAU * i / n)) for i in range(n)])
        k.put(_clip(O(0.55), T(E), AND), iris)
        k.put(O(0.27, 7), night[0])
        k.put(P([(z * ex + dx - 0.34 * r, ey + dy - 0.38 * r), (z * ex + dx - 0.04 * r, ey + dy - 0.42 * r), (z * ex + dx - 0.12 * r, ey + dy - 0.12 * r), (z * ex + dx - 0.32 * r, ey + dy - 0.14 * r)]), WHITE)
        k.put(_clip(T(E), T([(-2 * r, -2 * r), (2 * r, -2 * r), (2 * r, -0.15 * r), (-2 * r, -0.42 * r)]), AND), (fur if C == "f" else fur2)[2])
        by = ey - 0.2
        q = -0.05 if mood != "teeth" else 0.05
        k.put(P([(z * a, b) for a, b in ((0.06, by + q), (0.16, by - 0.03), (0.26, by + 0.035), (0.265, by + 0.12), (0.245, by + 0.065), (0.155, by + 0.012), (0.075, by + q + 0.035))]), night[0])
    # mouth
    my = 0.27
    if mood == "sad":
        reds([(-0.19, my + 0.1), (-0.12, my + 0.0), (0, my - 0.035), (0.12, my + 0.0), (0.19, my + 0.1)] + drips(-0.18, 0.18, my + 0.12, [v(0.06, 0.16), v(0.02, 0.05), v(0.14, 0.32) * deep, v(0.02, 0.05), v(0.1, 0.24)]), "f", 0.44, 0.8, 0.08)
        k.put(P(_sym([(0, my + 0.02), (0.09, my + 0.045), (0.155, my + 0.11), (0.08, my + 0.07), (0, my + 0.05)])), night[0])
    else:
        reds([(-0.25, my - 0.1), (-0.21, my - 0.09), (-0.09, my - 0.035), (0, my - 0.03), (0.09, my - 0.035), (0.21, my - 0.09), (0.25, my - 0.1), (0.24, my + 0.0), (0.19, my + 0.08)] + drips(-0.17, 0.17, my + 0.11, [v(0.12, 0.3) * deep, v(0.02, 0.05), v(0.2, 0.42) * deep, v(0.02, 0.05), v(0.08, 0.26) * deep]) + [(-0.19, my + 0.08), (-0.24, my + 0.0)], "f", 0.42, 0.8, 0.08)
        k.put(P(_sym([(0, my - 0.002), (0.09, my - 0.008), (0.2, my - 0.06), (0.17, my + 0.035), (0.08, my + 0.08), (0, my + 0.09)])), night[0])
        for i in range(-2, 3) if mood == "grin" else range(-3, 4):
            if mood == "grin":
                u, w = i * 0.05, my - 0.004 - 0.006 * abs(i)
                k.put(P([(u - 0.022, w), (u + 0.022, w), (u + 0.018, w + 0.032), (u, w + 0.046 if i % 2 else w + 0.034), (u - 0.018, w + 0.032)]), WHITE if i % 2 == 0 else pale[0])
            else:
                u, w = i * 0.05, my - 0.004 - 0.04 * (abs(i) / 3) ** 2
                k.put(P([(u - 0.024, w), (u + 0.024, w), (u, w + 0.05)]), WHITE if i % 2 else pale[0])
    # nose, with a drop of its own
    N = [(0.084 * math.cos(math.pi + math.pi * i / 7), 0.09 + 0.08 * math.sin(math.pi + math.pi * i / 7)) for i in range(8)] + [(0.07, 0.15), (0.035, 0.18), (0.028, 0.25), (0.036, 0.285), (0.008, 0.325), (-0.02, 0.285), (-0.012, 0.25), (-0.03, 0.18), (-0.07, 0.15)]
    k.put(P([(a * 1.12, 0.12 + (b - 0.12) * 1.06) for a, b in N]), night[0])
    reds(N, "f", 0.52, 0.9, 0.07)
    k.put(P([(-0.047, 0.05), (-0.01, 0.034), (-0.016, 0.062), (-0.044, 0.078)]), WHITE)
    # a small hat that slides off, or a tuft
    if rng.random() < 0.55:
        t = v(0.15, 0.4) * rng.choice([1, -1])
        at = lambda pts: [(0.1 * (1 if t > 0 else -1) + a, -0.42 + b) for a, b in _rot(pts, t)]
        facets(at([(-0.14, 0.02), (-0.1, -0.09), (0.03, -0.22), (0.12, -0.08), (0.15, 0.02)]), B, 0.55, 0.6, 0.1)
        facets(at([(-0.125, -0.02), (-0.105, -0.07), (0.118, -0.07), (0.137, -0.02)]), "p", 0.7, 0.4, 0.12)
        reds(at([(0.03 + 0.04 * math.cos(TAU * i / 8), -0.2 + 0.04 * math.sin(TAU * i / 8)) for i in range(8)]), "f", 0.6, 0.8, 0.06)
        facets(at([(-0.16, 0.04), (-0.15, 0.0), (0.16, 0.0), (0.17, 0.04)] + drips(-0.14, 0.15, 0.045, [v(0.02, 0.05), v(0.06, 0.14), v(0.02, 0.04), v(0.08, 0.2)])), B, 0.42, 0.5, 0.1)
    else:
        facets([(-0.08, -0.43), (-0.15, -0.55), (-0.04, -0.53), (-0.01, -0.6), (0.05, -0.54), (0.14, -0.57), (0.1, -0.43)] + drips(-0.08, 0.1, -0.42, [v(0.03, 0.1), v(0.12, 0.2), v(0.03, 0.09)]), A, 0.6, 0.6, 0.1)
    # loose drops and a pool at the foot of the page
    yb = (Y / 2 - 0.0) / 1.0
    del yb
    for _ in range(9):
        x, y, r = v(-0.5, 0.5), v(0.62, 0.78) * (1.0 if not tall else 1.3), v(0.014, 0.028)
        (facets if rng.random() < 0.6 else reds)([(x, y - 1.9 * r), (x + 0.9 * r, y), (x + 0.45 * r, y + 0.8 * r), (x - 0.45 * r, y + 0.8 * r), (x - 0.9 * r, y)], rng.choice([A, "p"]) if rng.random() < 0.6 else "f", 0.6, 0.8, 0.05)
    seal(doc, W, H)
    m_ = {"grin": "Grinning", "sad": "Sad", "teeth": "Creepy"}[mood]
    title = "%s Melting Clown Made Of Geometric Facets, Surreal Polygon Pop Art Face With Dripping Paint" % m_
    return doc, _out("facet_melt", "Melting Facet Clown", title, ["Melting Clown Pop Art", "Surreal Clown Portrait", "Polygon Drip Art"], "A %s clown melts: hair, paint and chin run down in long bright drops made of facets." % m_.lower(),
                     ["clown", "melting", "dripping", "surreal", "pop art", "polygon", "facets", "portrait", "circus", "creepy", "low poly", "psychedelic", "t shirt"], [fur[1], fur[3], fur2[1], fur2[2]], b0)


# ---------------------------------------------------------------- the cave
#        light, middle, dark, crystals, name
CAVES = [("#D8FFF4", "#2A9FA8", "#071E34", ["#5CF0D8", "#FF7AC0", "#FFD86A"], "Turquoise"), ("#FFE3F4", "#A04FC0", "#1A0A38", ["#FF8AD0", "#6AD8FF", "#FFE07A"], "Violet"), ("#FFF1C0", "#D8703A", "#260C22", ["#FFC24A", "#FF6F7A", "#6AE0E0"], "Amber"), ("#D4E8FF", "#3F6AD0", "#0A0F38", ["#7AC8FF", "#B48AFF", "#FFB0E0"], "Blue"), ("#EFFFC8", "#4FA866", "#08261E", ["#A8F06A", "#FFE05A", "#5CE8E8"], "Emerald")]


def crystal_cave(rng, W, H, pal=None):
    light, mid, dark, cr, name = _colors(rng, CAVES)
    doc, k, X, Y, m = _start(W, H, light, dark)
    v = rng.uniform
    tone = lambda t: mix(light, mid, t / 0.5) if t < 0.5 else mix(mid, dark, (t - 0.5) / 0.5)
    cx, hz = X * v(0.42, 0.58), Y * (0.6 if Y < 1.3 else 0.62)                # where the lake begins
    N = 90
    for q in range(N, 0, -1):
        k.put(k.ell(cx, hz - 0.16, 1.0 * q / N * max(1, X * 0.8), 1.0 * q / N * max(1, Y * 0.8)), tone(0.55 * (q / N) ** 0.75))
    LAY = 6
    ups, downs = [], []

    def shape(j):
        """One layer of rock: (roof, ground) as outlines; the opening gets wider towards the viewer."""
        t = j / (LAY - 1)
        rx = (0.24 + 0.5 * t) * max(0.8, X * 0.75)
        up = (0.35 + 0.27 * t) * (1 if Y < 1.3 else 1.45)
        wl = hz + (Y - hz) * (0.03, 0.1, 0.22, 0.41, 0.68, 1.35)[j]           # where the water meets this bank
        s1, s2 = v(0, 6), v(0, 6)
        n = 130
        roof, floor = [], []
        for i in range(n + 1):
            x = -0.1 + (X + 0.2) * i / n
            g = abs(x - cx) / rx
            e = math.sqrt(max(0.0, 1 - min(1, g) ** 2.4))
            wob = (0.02 + 0.012 * t) * (math.sin(i * 0.33 + s1) + 0.6 * math.sin(i * 0.81 + s2))
            roof.append((x, hz - 0.06 - up * e + wob * (0.4 + e)))
            u = min(1.0, max(0.0, (1 - g) / 0.36))
            floor.append((x, min(wl, hz - 0.055 + (wl - hz + 0.055) * u ** 1.15 - wob * 0.8 * (1 - u) + 0.006 * math.sin(i * 0.9 + s2) * u * (1 - u) * 4)))
        return t, rx, roof, floor, wl

    def at(L, x):
        return L[max(0, min(len(L) - 1, round((x + 0.1) / (X + 0.2) * (len(L) - 1))))][1]

    def spike(x, y, w, L, up=False):
        """Rock that hangs down or stands up, with small rings."""
        z = -1 if up else 1
        R = [(x - w * 1.9, y - z * 0.05), (x - w * 0.85, y + z * L * 0.12), (x - w * 0.55, y + z * L * 0.42), (x - w * 0.2, y + z * L * 0.82), (x, y + z * L), (x + w * 0.22, y + z * L * 0.8), (x + w * 0.6, y + z * L * 0.4), (x + w * 0.9, y + z * L * 0.1), (x + w * 1.9, y - z * 0.05)]
        return k.poly(smooth(R, False, 6))

    def prism(x, y, h, w, a, c, back=0.0):
        """One crystal: three faces and a cut tip, leaning by a."""
        T = lambda pts: k.poly([(x + p, y + q) for p, q in _rot([(p * w, -q * h) for p, q in pts], a)])
        c = mix(c, tone(0.5), back)
        k.put(T([(-1, -0.12), (-1, 0.76), (-0.35, 0.7), (-0.35, -0.12)]), mix(c, WHITE, 0.32))
        k.put(T([(-0.35, -0.12), (-0.35, 0.7), (0.45, 0.72), (0.45, -0.12)]), c)
        k.put(T([(0.45, -0.12), (0.45, 0.72), (1, 0.8), (1, -0.12)]), mix(c, dark, 0.34))
        k.put(T([(-1, 0.76), (-0.35, 0.7), (0.12, 1.0)]), mix(c, WHITE, 0.72))
        k.put(T([(-0.35, 0.7), (0.45, 0.72), (0.12, 1.0)]), mix(c, WHITE, 0.45))
        k.put(T([(0.45, 0.72), (1, 0.8), (0.12, 1.0)]), mix(c, dark, 0.12))
        k.put(T([(-0.82, 0.04), (-0.82, 0.64), (-0.66, 0.62), (-0.66, 0.04)]), mix(c, WHITE, 0.62))

    def cluster(x, y, h, c, back=0.0, down=False):
        """Crystals that grow out of one spot."""
        n = rng.choice([5, 6, 7])
        Q = []
        for i in range(n):
            u = (i - (n - 1) / 2) / ((n - 1) / 2)
            Q.append((u, h * (1.0 - 0.52 * abs(u)) * v(0.82, 1.1)))
        for u, L in sorted(Q, key=lambda q: -q[1]):
            prism(x + u * h * 0.26, y + 0.015, L, h * v(0.075, 0.115), u * 0.62 + (math.pi if down else 0), mix(c, WHITE, v(0.0, 0.15)), back)

    def glow(x, y, r, c, base):
        for q in range(16, 0, -1):
            k.put(k.ell(x, y, r * q / 16, r * 0.8 * q / 16), mix(base, c, 0.42 * (1 - q / 17)))
    # ------------------------------------------------ the lake with the light on it
    lake = k.poly([(-0.1, hz - 0.02), (X + 0.1, hz - 0.02), (X + 0.1, Y + 0.1), (-0.1, Y + 0.1)])
    for i in range(40):
        y = hz - 0.02 + (Y - hz + 0.06) * i / 40
        k.put(k.poly([(-0.1, y), (X + 0.1, y), (X + 0.1, y + (Y - hz + 0.06) / 40 + 0.003), (-0.1, y + (Y - hz + 0.06) / 40 + 0.003)]), tone(0.3 + 0.45 * i / 40))
    for i in range(34):                                                       # broken light
        t = i / 34
        y = hz + (Y - hz) * t ** 1.3
        w = (0.05 + 0.25 * t) * v(0.4, 1.0)
        k.put(_clip(k.ell(cx + v(-0.12, 0.12) * (0.6 + t), y, w, 0.0018 + 0.0055 * t), lake, AND), tone(max(0, 0.08 + 0.26 * t - v(0, 0.05))))
    what = rng.choice(["boat", "boat", "gate", "giant", "heron", "giant"])
    c0 = cr[0]
    if what == "giant":                                                       # a huge crystal in the water
        glow(cx, hz - 0.2, 0.0001, c0, tone(0.2))
        for u, h_, w_, a in ((-0.075, 0.24, 0.03, -0.32), (0.085, 0.27, 0.032, 0.28), (-0.035, 0.34, 0.036, -0.12), (0.03, 0.42, 0.045, 0.05)):
            prism(cx + u, hz + 0.045, h_, w_, a, c0, 0.0)
        for i in range(7):
            k.put(k.ell(cx + v(-0.04, 0.04), hz + 0.065 + 0.024 * i, 0.12 - 0.011 * i, 0.004), mix(c0, tone(0.4), 0.25 + 0.07 * i))
    elif what == "gate":                                                      # a gate at the far shore, with steps
        g = tone(0.62)
        y = hz + 0.02
        for i in range(4):
            k.put(k.poly([(cx - 0.18 + 0.018 * i, y - 0.014 * i), (cx + 0.18 - 0.018 * i, y - 0.014 * i), (cx + 0.18 - 0.018 * i, y - 0.014 * (i + 1) - 0.001), (cx - 0.18 + 0.018 * i, y - 0.014 * (i + 1) - 0.001)]), mix(g, light, 0.1 + 0.08 * i))
        y -= 0.055
        k.put(k.poly([(cx - 0.11, y), (cx - 0.11, y - 0.24), (cx, y - 0.32), (cx + 0.11, y - 0.24), (cx + 0.11, y)]), g)
        k.put(k.poly([(cx - 0.13, y - 0.23), (cx, y - 0.335), (cx + 0.13, y - 0.23), (cx + 0.13, y - 0.215), (cx, y - 0.312), (cx - 0.13, y - 0.215)]), mix(g, dark, 0.35))
        for r, c in ((0.062, mix(g, dark, 0.4)), (0.052, mix(c0, WHITE, 0.35)), (0.036, mix(c0, WHITE, 0.75))):
            k.put(k.poly([(cx - r, y), (cx - r, y - 0.13)] + [(cx - r * math.cos(math.pi * i / 24), y - 0.13 - r * math.sin(math.pi * i / 24)) for i in range(25)] + [(cx + r, y - 0.13), (cx + r, y)]), c)
        for z in (-1, 1):
            k.put(k.poly([(cx + z * 0.082, y), (cx + z * 0.082, y - 0.2), (cx + z * 0.1, y - 0.2), (cx + z * 0.1, y)]), mix(g, light, 0.25))
        for i in range(6):
            k.put(k.ell(cx + v(-0.02, 0.02), hz + 0.05 + 0.03 * i, 0.05 + 0.006 * i, 0.004), mix(c0, WHITE, 0.4))
    # ------------------------------------------------ rock, from far to near
    for j in range(LAY):
        t, rx, roof, floor, wl = shape(j)
        c = tone(0.36 + 0.62 * t)
        R = k.poly(roof + [(X + 0.1, -0.2), (-0.1, -0.2)])
        for sgn in (-1, 1):                                                   # no gap where roof and bank meet
            R += k.poly([(cx + sgn * rx * 0.985, hz - 0.13), (cx + sgn * 3, hz - 0.13), (cx + sgn * 3, hz - 0.0), (cx + sgn * rx * 1.0, hz - 0.03)])
        G = []
        for sgn in (-1, 1):                                                   # a bank on either side, flat where the water begins
            E = [p for p in floor if (p[0] - cx) * sgn > rx * 0.64]
            if len(E) > 2:
                a = min(E, key=lambda p: abs(p[0] - cx))[0]
                G += k.poly([(a, wl)] + (E if sgn > 0 else E[::-1]) + [(E[-1][0] if sgn > 0 else E[0][0], wl)])
                k.put(k.ell(a + sgn * 0.02, wl, 0.07 * (0.5 + t), 0.004 + 0.005 * t), tone(0.2 + 0.3 * t))
        z = 0.5 + 0.8 * t
        S = []
        n = [9, 9, 8, 7, 6, 5][j]
        for i in range(n):                                                    # hanging rock, longest at the sides
            x = X * (i + v(0.15, 0.85)) / n
            g = min(1.0, abs(x - cx) / rx)
            y = at(roof, x)
            L = v(0.05, 0.13) * z * (0.55 + 0.9 * g)
            if y + L < hz - 0.09 or g > 0.96:
                S += spike(x, y - 0.012, v(0.012, 0.024) * z, L)
        for i in range(n - 2):
            x = X * (i + v(0.1, 0.9)) / (n - 2)
            g = abs(x - cx) / rx
            if 0.74 < g < 1.15:
                S += spike(x, at(floor, x) + 0.015, v(0.014, 0.024) * z, v(0.05, 0.11) * z, True)
        # crystals stand on this ground, behind its edge
        P = []
        for sgn in (-1, 1):
            for _ in range(2 if j in (2, 3, 4) else 1):
                x = cx + sgn * rx * v(0.79, 0.97)
                if 0.02 < x < X - 0.02 and j:
                    P.append((x, at(floor, x) + 0.02, v(0.1, 0.17) * z, cr[(j + (sgn > 0) + _) % 3], 0.55 - 0.55 * t))
        for x, y, h_, cc, bk in P:
            cluster(x, y, h_, cc, bk)
        k.put(_merge([r if pc.Orientation(r) else r[::-1] for r in R + S + G]), c)
        # edges that catch the light: thin planes along the ground and on the rock
        hi = mix(c, light, 0.2 - 0.06 * t)
        A = _merge([r if pc.Orientation(r) else r[::-1] for r in G])
        for sgn in (-1, 1):
            E = [p for p in floor if 0.64 * rx < (p[0] - cx) * sgn < rx * 0.97]
            if len(E) > 2:
                Lp = k.poly([(x, y - 0.002) for x, y in E] + [(x, y + 0.013 * z + 0.006 * math.sin(i * 0.7)) for i, (x, y) in reversed(list(enumerate(E)))])
                k.put(_clip(Lp, A, AND), hi)
        for _ in range(7):                                                    # flat facets in the rock
            x, y = v(0, X), v(0, Y)
            if y < at(roof, x) - 0.07 * z or y > at(floor, x) + 0.06 * z:
                r = v(0.025, 0.06) * z
                a = v(0, TAU)
                k.put(_clip(k.poly([(x + r * math.cos(a + q) * v(0.7, 1.2), y + r * 0.6 * math.sin(a + q) * v(0.7, 1.2)) for q in (0, 1.4, 2.7, 4.3)]), _merge([r_ if pc.Orientation(r_) else r_[::-1] for r_ in R + G]), AND), mix(c, light, 0.07) if rng.random() < 0.6 else mix(c, dark, 0.22))
        if j == 3 and what in ("boat", "heron"):                              # on the water between the rocks
            x, y = cx + v(-0.05, 0.05), hz + (0.17 if Y < 1.3 else 0.22)
            f = rng.choice([1, -1])
            q = 0.2
            G_ = lambda pts: k.poly([(x + f * a * q, y + b * q) for a, b in pts])
            d2 = tone(0.95)
            for i in range(5):
                k.put(k.ell(x, y + 0.02 + 0.014 * i, (0.85 - 0.1 * i) * q, 0.004), mix(tone(0.5), light, 0.35 - 0.05 * i))
            if what == "boat":
                glow(x - f * 0.72 * q, y - 0.62 * q, 0.05, "#FFE08A", mix(tone(0.42), "#FFE08A", 0.25))
                k.put(pen(k, [(x - f * 0.62 * q, y - 0.05 * q), (x - f * 0.72 * q, y - 0.86 * q), (x - f * 0.72 * q, y - 0.72 * q)], 0.022 * q), d2)
                k.put(k.ell(x - f * 0.72 * q, y - 0.62 * q, 0.075 * q, 0.1 * q), "#FFF6D0")
                k.put(pen(k, [(x + f * 0.1 * q, y - 0.62 * q), (x + f * 0.62 * q, y + 0.25 * q)], 0.022 * q), d2)
                k.put(G_(smooth([(0.12, 0.0), (0.08, -0.36), (0.16, -0.56), (0.32, -0.56), (0.42, -0.34), (0.44, 0.0)], False, 8)), d2)
                k.put(k.ell(x + f * 0.22 * q, y - 0.68 * q, 0.1 * q, 0.115 * q), d2)
                k.put(G_([(0.02, -0.7), (0.23, -0.88), (0.46, -0.7)]), d2)
                k.put(G_(smooth([(-0.92, -0.2), (-0.6, -0.03), (0.0, 0.0), (0.6, -0.03), (0.95, -0.22), (0.72, 0.12), (0.4, 0.2), (-0.4, 0.2), (-0.72, 0.12)], True, 8)), d2)
                k.put(G_([(-0.8, -0.1), (-0.5, -0.0), (0.0, 0.03), (0.5, 0.0), (0.82, -0.12), (0.5, 0.045), (0.0, 0.075), (-0.5, 0.045)]), mix(d2, light, 0.3))
            else:
                B_ = G_(smooth([(-0.32, -0.5), (-0.1, -0.62), (0.3, -0.5), (0.55, -0.32), (0.2, -0.32), (-0.18, -0.34)], True, 10)) + pen(k, [(x + f * a * q, y + b * q) for a, b in smooth([(-0.26, -0.5), (-0.42, -0.72), (-0.24, -0.95), (-0.34, -1.12)], False, 10)], 0.075 * q) + G_([(-0.28, -1.17), (-0.4, -1.17), (-0.72, -1.08), (-0.38, -1.06)]) + G_([(-0.3, -1.17), (-0.05, -1.13), (-0.3, -1.11)])
                for u in (-0.02, 0.12):
                    B_ += pen(k, [(x + f * u * q, y - 0.36 * q), (x + f * (u + 0.05) * q, y - 0.16 * q), (x + f * (u - 0.01) * q, y + 0.04 * q)], 0.025 * q)
                k.put(_merge([r if pc.Orientation(r) else r[::-1] for r in B_]), d2)
        if j == 2 and rng.random() < 0.6:                                     # bats
            for _ in range(6):
                x, y, r = cx + v(-0.24, 0.24) * min(1.2, X), hz - v(0.2, 0.36), v(0.018, 0.034)
                k.put(k.poly([(x + a * r, y + b * r) for a, b in ((0, 0.35), (-0.18, 0.05), (-0.4, 0.22), (-0.6, -0.02), (-0.85, 0.12), (-1.3, 0.05), (-0.95, -0.55), (-0.5, -0.38), (-0.16, -0.1), (-0.12, -0.36), (0, -0.22), (0.12, -0.36), (0.16, -0.1), (0.5, -0.38), (0.95, -0.55), (1.3, 0.05), (0.85, 0.12), (0.6, -0.02), (0.4, 0.22), (0.18, 0.05))]), tone(0.75))
    for _ in range(int(30 * X)):                                              # sparks in the air
        x, y, r = v(0, X), v(0.05, Y - 0.03), v(0.0012, 0.0034)
        c = rng.choice(cr)
        k.put(k.ell(x, y, r), mix(c, WHITE, 0.55))
        if r > 0.0028:
            k.put(k.poly([(x + (r * 3.4 if i % 2 == 0 else r * 0.6) * math.cos(TAU * i / 8), y + (r * 3.4 if i % 2 == 0 else r * 0.6) * math.sin(TAU * i / 8)) for i in range(8)]), mix(c, WHITE, 0.6))
    seal(doc, W, H)
    nm = {"boat": "A Boat With A Lantern", "gate": "A Hidden Gate", "giant": "A Giant Crystal", "heron": "A Heron"}[what]
    title = "%s Crystal Cave With Underground Lake And %s, Layered Fantasy Landscape With Glowing Gems" % (name, nm)
    return doc, _out("crystal_cave", "%s Crystal Cave With %s" % (name, nm), title, ["Crystal Cave Landscape", "Fantasy Cavern Background", "%s Glowing Crystals" % name], "Layers of rock open on an underground lake with glowing crystals and %s." % nm.lower(),
                     ["cave", "crystals", "underground lake", "fantasy", "landscape", "layers", "glowing", "gems", nm.split()[-1].lower(), "stalactites", "adventure", "game background", "magic"], [mid, dark, *cr[:2]], light)


STYLES = {"facet_melt": "Melting clowns in bright facets", "crystal_cave": "Crystal cave with an underground lake"}
GENERATORS = {k: globals()[k] for k in STYLES}
del luminance
