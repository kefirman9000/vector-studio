"""Glowing gradient solids, isometric (own designs):
  gradient_isles - islands that float, joined by steps, with waterfalls
  gradient_spire - towers with stairs that wind round them"""
import math
from types import SimpleNamespace

import pyclipper as pc

from .core import luminance, mix
from .geoart import _out
from .geoart14 import TAU, WHITE, pen
from .geoart16 import _colors
from .geoart19 import C30, Iso
from .geoart20 import _merge
from .geoart21 import _start
from .geoart34 import GLOW, _glow
from .geoart5 import _off
from .retro3d import seal

NAME = {"#FFC21E": "Blue And Yellow", "#FF8A4A": "Violet And Orange", "#F4E04A": "Green And Yellow", "#FFB03A": "Pink And Orange", "#7AF0D0": "Blue And Mint", "#FFD04A": "Red And Yellow"}


def _sky(rng, k, X, Y, cols):
    """Behind the scene: a glowing disc, thin orbits, stars and small clouds."""
    bg, ink, warm, cool, deep, extra = cols
    v = rng.uniform
    cx, cy, R = X * v(0.36, 0.64), Y * v(0.36, 0.46), min(0.42, X * 0.42)
    kind = rng.choice(["disc", "disc", "bands", "ring"])
    lo = lambda c, t: mix(bg, c, t)
    if kind == "bands":
        for i in range(5):
            k.put(k.ell(cx, cy, R * (1.25 - 0.2 * i)), [lo(cool, 0.12 + 0.09 * i), lo(deep, 0.2 + 0.1 * i)])
    elif kind == "ring":
        k.put(k.ell(cx, cy, R * 1.1), [lo(warm, 0.75), lo(cool, 0.5), bg])
        k.put(k.ell(cx, cy, R * 0.8), bg)
        k.put(k.ell(cx, cy, R * 0.6), [lo(deep, 0.6), bg])
    else:
        k.put(k.ell(cx, cy, R), [lo(warm, 0.8), lo(cool, 0.55), bg])
    for r in (1.18, 1.42):
        k.put(pen(k, [(cx + R * r * math.cos(TAU * i / 160), cy + R * r * math.sin(TAU * i / 160)) for i in range(160)], 0.0016, True), lo(ink, 0.35))
        a = v(0, TAU)
        k.put(k.ell(cx + R * r * math.cos(a), cy + R * r * math.sin(a), 0.016), [warm, extra])
    for _ in range(int(70 * X * Y)):
        x, y, r = v(0, X), v(0, Y), v(0.0012, 0.003)
        k.put(k.ell(x, y, r), lo(ink, v(0.35, 0.8)))


def _cloud(rng, k, x, y, w, cols, lw):
    bg, ink, _warm, cool, _deep, extra = cols
    R = []
    for u, r, d in ((-0.36, 0.13, 0.0), (-0.14, 0.2, -0.08), (0.12, 0.24, -0.1), (0.36, 0.15, 0.0)):
        R += k.ell(x + u * w, y + d * w, r * w)
    R += k.poly([(x - 0.4 * w, y), (x + 0.4 * w, y), (x + 0.4 * w, y + 0.13 * w), (x - 0.4 * w, y + 0.13 * w)])
    R += k.ell(x - 0.4 * w, y + 0.03 * w, 0.1 * w) + k.ell(x + 0.42 * w, y + 0.03 * w, 0.1 * w)
    R = _merge(R)
    k.put(_off(R, lw * k.U / 2, pc.JT_ROUND), ink)
    k.put(R, [mix(extra, WHITE, 0.6), mix(cool, WHITE, 0.25)])


def _fit(I, X, Y, top=0.93, side=0.95):
    """Scale and place everything collected so that it fills the page."""
    P = [(I.way * (x - y) * C30, (x + y) / 2 - z) for b, _f in I.items for x in (b[0], b[3]) for y in (b[1], b[4]) for z in (b[2], b[5])]
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    I.s = min(X * side / (x1 - x0), Y * top / (y1 - y0))
    I.cx, I.cy = X / 2 - (x0 + x1) / 2 * I.s, Y / 2 - (y0 + y1) / 2 * I.s


def _topping(rng, I, G, x, y, z, w, d, kind, h=1.2):
    """Put one thing on the plot (x, y) of the size w x d at height z."""
    r = min(w, d) / 2 * 0.92
    mx, my = x + w / 2, y + d / 2
    B = (x, y, z, x + w, y + d, z + h)
    if kind == "ball":
        I.add((mx - r, my - r, z, mx + r, my + r, z + 2 * r), lambda: G.ball(mx, my, z, r))
    elif kind == "vase":
        I.add((mx - r, my - r, z, mx + r, my + r, z + h), lambda: G.vase(mx, my, z, r, h))
    elif kind == "pyramid":
        I.add((mx - r, my - r, z, mx + r, my + r, z + h), lambda: G.pyramid(mx - r, my - r, z, 2 * r, h))
    elif kind in ("cone", "tube"):
        I.add((mx - r, my - r, z, mx + r, my + r, z + h), lambda: G.tube(mx, my, z, r, h, 0.0 if kind == "cone" else r * 0.72))
    elif kind == "eye":
        I.add((mx - r, my - r, z, mx + r, my + r, z + 0.1 + 2 * r), lambda: (G.tube(mx, my, z, r * 0.55, 0.16), G.eye(mx, my, z + 0.1, r)))
    elif kind == "ring":
        I.add((mx - r, my - 0.14, z, mx + r, my + 0.14, z + 2 * r), lambda: G.ring(mx, my - 0.13, z, r))
    elif kind == "arch":
        I.add(B, lambda: G.arch(x, y, z, w, d, h))
    elif kind == "stairs":
        I.add(B, lambda: G.stairs(x, y, z, w, d, h, 5))
    elif kind == "slats":
        I.add(B, lambda: G.slats(x, y, z, min(w, d), h))
    elif kind == "tree":                                                      # a round tree
        I.add((mx - r, my - r, z, mx + r, my + r, z + h + 2 * r), lambda: (G.tube(mx, my, z, r * 0.16, h * 0.62), G.ball(mx, my, z + h * 0.5, r * 0.95)))
    elif kind == "fir":
        def fir():
            G.tube(mx, my, z, r * 0.16, h * 0.4)
            for q in range(3):
                G.tube(mx, my, z + h * (0.25 + 0.3 * q), r * (0.95 - 0.2 * q), h * 0.55, 0.0)
        I.add((mx - r, my - r, z, mx + r, my + r, z + h * 1.4), fir)
    elif kind == "house":                                                     # a hut with a pointed roof
        I.add((x, y, z, x + w, y + d, z + h * 1.55), lambda: (G.block(x + 0.06, y + 0.06, z, w - 0.12, d - 0.12, h * 0.85), I.face([(mx - 0.13 * w, y + d - 0.06, z), (mx + 0.13 * w, y + d - 0.06, z)] + [(mx + 0.13 * w * math.cos(math.pi * i / 16), y + d - 0.06, z + h * 0.4 + 0.13 * w * math.sin(math.pi * i / 16)) for i in range(17)], [G.warm, mix(G.warm, WHITE, 0.4)]),
                                                                    G.pyramid(x, y, z + h * 0.85, w, h * 0.7) if abs(w - d) < 0.01 else None))
    else:
        I.add((x, y, z, x + w, y + d, z + h * 0.5), lambda: (G.block(x, y, z, w, d, h * 0.5), I.face([(x + 0.15, y + 0.15, z + h * 0.5), (x + w - 0.15, y + 0.15, z + h * 0.5), (x + w - 0.15, y + d - 0.15, z + h * 0.5), (x + 0.15, y + d - 0.15, z + h * 0.5)], [G.deep, G.cool])))


THINGS = ["ball", "vase", "pyramid", "cone", "tube", "eye", "ring", "slats", "tree", "fir", "house", "tree", "low"]


def gradient_isles(rng, W, H, pal=None):
    cols = bg, ink, warm, cool, deep, extra = _colors(rng, GLOW)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    v = rng.uniform
    tall = Y > 1.3
    _sky(rng, k, X, Y, cols)
    I = Iso(k, 0, 0, 0.05, ink, 0.0024)
    I.way = rng.choice([1, -1])
    G = SimpleNamespace(**_glow(rng, k, I, cols))
    lift = 2.4 if tall else 1.0
    # x, y, width, depth, height of the ground, thickness of the rock
    isles = [(0, 0, 4, 4, 0.0, 3.2), (5.7, 0.8, 2, 3, -0.9 * lift, 1.8), (0.9, 5.6, 3, 2, -1.1 * lift, 1.8)]
    more = [(-3.7, 1.0, 2, 2, 1.1 * lift, 1.5), (1.0, -3.7, 2, 2, 1.5 * lift, 1.5)]
    isles += more if X > 1.2 or tall else [rng.choice(more)]
    rock_l, rock_r = ([cool, deep], [deep, mix(deep, bg, 0.45)])

    def isle(x, y, w, d, z, t):
        I.add((x, y, z - 0.35, x + w, y + d, z), lambda: G.block(x, y, z - 0.35, w, d, 0.35, ([mix(warm, WHITE, 0.2), extra], [extra, cool], [mix(extra, WHITE, 0.35), extra, cool])))
        n = max(3, round(t / 0.55))
        a = [0.0] * 4
        z1 = z - 0.35
        for i in range(n):                                                    # rock that gets smaller downwards
            for q in range(4):
                a[q] += v(0.1, 0.26) * (w if q % 2 == 0 else d) / n * 1.6 * (0.5 + i / n)
            x0, x1, y0, y1 = x + a[0], x + w - a[2], y + a[1], y + d - a[3]
            if x1 - x0 < 0.25 or y1 - y0 < 0.25:
                break
            h = t / n * v(0.8, 1.3)
            I.add((x0, y0, z1 - h, x1, y1, z1), lambda b=(x0, y0, z1 - h, x1 - x0, y1 - y0, h), q=i / n: G.block(*b, ([mix(rock_l[0], deep, q), mix(rock_l[1], bg, q * 0.4)], rock_r, [cool, deep])))
            z1 -= h
        for q in range(2):                                                    # crumbs below
            u, w_, s_ = x + w * v(0.3, 0.7), y + d * v(0.3, 0.7), v(0.14, 0.26)
            z2 = z1 - v(0.3, 0.6) - 0.5 * q
            I.add((u, w_, z2, u + s_, w_ + s_, z2 + s_), lambda b=(u, w_, z2, s_, s_, s_): G.block(*b, ([cool, deep], rock_r, [extra, cool])))

    def fall(x, y, z, w, L, on):
        """Water over the edge that faces y or x."""
        pt = (lambda a, e, h: (x + a, y + e, h)) if on == "y" else (lambda a, e, h: (x + e, y + a, h))
        back = -1.1

        def f():
            I.face([pt(0, back, z + 0.002), pt(w, back, z + 0.002), pt(w, 0, z + 0.002), pt(0, 0, z + 0.002)], [mix(cool, WHITE, 0.75), mix(cool, WHITE, 0.45)])
            low = [pt(w * (1 - i / 24), 0.02, z - L - 0.12 * math.sin(i * 1.05) - 0.1) for i in range(25)]
            I.face([pt(0, 0.02, z), pt(w, 0.02, z)] + low, [mix(cool, WHITE, 0.6), cool, mix(cool, bg, 0.55)])
            for i in range(1, 4):
                I.line([pt(w * i / 4, 0.02, z - 0.08), pt(w * i / 4, 0.02, z - L * (0.5 + 0.13 * (i % 2)))], 0.9, mix(cool, WHITE, 0.85))
        I.add((x, y - 0.0, z - L, x + w, y + 0.02, z + 0.001) if on == "y" else (x, y, z - L, x + 0.02, y + w, z + 0.001), f)
    last = []
    for n, (x, y, w, d, z, t) in enumerate(isles):
        isle(x, y, w, d, z, t)
        if n == 0:                                                            # the big one: a palace at the back
            h = 1.9 if not tall else 2.8
            I.add((0.3, 0.3, z, 2.3, 2.3, z + h), lambda h=h, z=z: G.block(0.3, 0.3, z, 2.0, 2.0, h))
            _topping(rng, I, G, 0.3, 0.3, z + h, 2.0, 2.0, rng.choice(["arch", "arch", "ball", "eye"]), 1.75)
            I.add((2.45, 0.4, z, 3.7, 1.6, z + 1.2), lambda z=z: G.stairs(2.45, 0.4, z, 1.25, 1.2, 1.2, 5))
            _topping(rng, I, G, 0.35, 2.5, z, 1.1, 1.1, rng.choice(["house", "tube", "vase"]), 1.1)
            for u, w_ in ((2.75, 2.0), (1.75, 2.7)):
                q = rng.choice([o for o in ("tree", "fir", "ball", "cone", "vase", "pyramid") if o not in last[-2:]])
                last.append(q)
                _topping(rng, I, G, u, w_, z, 0.75, 0.75, q, 0.95)
            fall(2.75, 4.0, z, 0.8, 2.7, "y")
        else:
            cells = [(x + i, y + j) for i in range(int(w)) for j in range(int(d))]
            cells.sort(key=lambda q: q[0] + q[1])
            for i, (u, w_) in enumerate(cells):
                if i == len(cells) - 1 or (i == len(cells) - 2 and rng.random() < 0.4):
                    continue
                q = rng.choice([o for o in THINGS if o not in last[-4:]])
                last.append(q)
                _topping(rng, I, G, u + 0.1, w_ + 0.1, z, 0.8, 0.8, q, v(0.9, 1.25) + (0.45 if i == 0 else 0))
            if n in (1, 2) and rng.random() < 0.6:
                fall(x + w, y + d - 0.75, z, 0.55, 1.7, "x")
    # floating steps from isle to isle
    a, za, zb = [], 0.0, isles[1][4]
    for i in range(3):
        t_ = (i + 0.5) / 3
        a.append((4.1 + 0.54 * i, 1.7, za + (zb - za) * t_))
    zb = isles[2][4]
    for i in range(3):
        t_ = (i + 0.5) / 3
        a.append((1.6, 4.1 + 0.5 * i, zb * t_))
    if (-3.7, 1.0) in [q[:2] for q in isles]:
        for i in range(3):
            a.append((-0.55 - 0.54 * i, 1.7, more[0][4] * (i + 0.5) / 3))
    if (1.0, -3.7) in [q[:2] for q in isles]:
        for i in range(3):
            a.append((1.7, -0.55 - 0.54 * i, more[1][4] * (i + 0.5) / 3))
    for x, y, z in a:
        I.add((x, y, z - 0.18, x + 0.44, y + 0.44, z), lambda b=(x, y, z - 0.18, 0.44, 0.44, 0.18): G.block(*b, ([warm, mix(warm, deep, 0.4)], [deep, cool], [mix(warm, WHITE, 0.5), warm])))
    _fit(I, X, Y, 0.92, 0.92)
    for u, w_ in ([(0.12, 0.16), (0.86, 0.2), (0.14, 0.86), (0.9, 0.84)] if X > 1.2 else [(0.17, 0.09), (0.83, 0.13), (0.17, 0.92), (0.82, 0.9)]):
        if rng.random() < 0.8:
            _cloud(rng, k, X * u + v(-0.03, 0.03), Y * w_ + v(-0.02, 0.02), v(0.11, 0.19), cols, 0.0024)
    I.flush()
    seal(doc, W, H)
    nm = NAME[warm]
    title = "Floating Islands With Waterfalls, Stairs And Trees In %s Gradients, Isometric Surreal Dream World With Line Art" % nm
    return doc, _out("gradient_isles", "%s Floating Islands" % nm, title, ["Isometric Floating Islands", "Surreal Gradient World", "Dreamlike Sky Islands"], "Islands float in the sky, joined by loose steps, with waterfalls, trees, huts and round eyes.",
                     ["floating islands", "isometric", "gradient", "surreal", "waterfall", "fantasy", "dream", "sky", "stairs", "line art", "game world", "3d"], [warm, cool, deep, extra], bg)


def gradient_spire(rng, W, H, pal=None):
    cols = bg, ink, warm, cool, deep, extra = _colors(rng, GLOW)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    v = rng.uniform
    _sky(rng, k, X, Y, cols)
    I = Iso(k, 0, 0, 0.05, ink, 0.0024)
    I.way = rng.choice([1, -1])
    G = SimpleNamespace(**_glow(rng, k, I, cols))
    tall = Y > 1.3
    plans = [(0.0, 0.0, 3, rng.choice([4, 5]) if tall else 3)]
    if X > 1.2:
        plans = [(0.0, 0.0, 3, 3), (6.0, -4.6, 2.2, 2), (-4.6, 6.0, 2.2, 2)]
        if rng.random() < 0.5:
            plans = [(0.0, 0.0, 3, 3), (5.6, -4.4, 2.2, 3), (-4.4, 5.6, 2.2, 1)]

    def spire(x, y, w, floors):
        """A square tower that gets slimmer; a stair climbs along its two sides that one sees."""
        e = 0.62                                                              # width of the stair
        b = w + 2 * e + 0.9
        x0, y0 = x - b / 2, y - b / 2
        I.add((x0, y0, -0.5, x0 + b, y0 + b, 0), lambda: G.block(x0, y0, -0.5, b, b, 0.5, ([cool, mix(cool, WHITE, 0.4)], [deep, cool], [mix(cool, WHITE, 0.3), cool, deep])))
        I.add((x0 + 0.5, y0 + 0.5, -1.0, x0 + b - 0.5, y0 + b - 0.5, -0.5), lambda: G.block(x0 + 0.5, y0 + 0.5, -1.0, b - 1, b - 1, 0.5, ([deep, mix(deep, bg, 0.5)], [mix(deep, bg, 0.3), bg], [cool, deep])))
        z, q = 0.0, w
        for n in range(floors):
            h = 2.5 * (q / w) ** 0.35 + (0.35 if n == 0 else 0)
            X0, X1, Y0, Y1 = x - q / 2, x + q / 2, y - q / 2, y + q / 2

            def body(X0=X0, X1=X1, Y0=Y0, Y1=Y1, z=z, h=h, q=q, n=n, t=rng.randrange(4)):
                G.block(X0, Y0, z, q, q, h)
                # windows above the stair on both sides
                for on in ("y", "x"):
                    pt = (lambda a, u: (X0 + a, Y1, u)) if on == "y" else (lambda a, u: (X1, Y0 + a, u))
                    zz = z + h * (0.72 if on == "y" else 0.24)
                    if on == "x" and n % 2:
                        zz = z + h * 0.2
                    cs = range(2) if q > 2 else range(1)
                    for i in cs:
                        c = q * ((i + 0.5) / len(cs))
                        c = c * 0.62 + (0.06 * q if on == "y" else 0.32 * q)
                        r = 0.17 * min(1.2, q / 2)
                        if t == 0:
                            I.face([pt(c + r * math.cos(TAU * j / 40), zz + r * math.sin(TAU * j / 40)) for j in range(40)], [warm, extra])
                        else:
                            I.face([pt(c - r, zz - 1.4 * r), pt(c + r, zz - 1.4 * r)] + [pt(c + r * math.cos(math.pi * j / 16), zz + 0.4 * r + r * math.sin(math.pi * j / 16)) for j in range(17)], [mix(warm, WHITE, 0.4), warm] if t < 3 else [mix(deep, bg, 0.4), deep])
            I.add((X0, Y0, z, X1, Y1, z + h), body)
            # the stair: along the left side, then along the right side
            m_ = max(4, round(q / 0.36))
            rise = h / (2 * m_ + 1)
            zz = z
            for i in range(m_):
                zz += rise
                a = X0 + q * i / m_
                lo = max(z, zz - 0.5) if n or i > 2 else z
                I.add((a, Y1, lo, a + q / m_, Y1 + e, zz), lambda b=(a, Y1, lo, q / m_, e, zz - lo): G.block(*b, ([mix(warm, WHITE, 0.25), warm], [deep, cool], [mix(warm, WHITE, 0.6), warm])))
            zz += rise
            lo = zz - 0.5
            I.add((X1, Y1, lo, X1 + e, Y1 + e, zz), lambda b=(X1, Y1, lo, e, e, zz - lo): G.block(*b, ([mix(extra, WHITE, 0.3), extra], [deep, cool], [mix(extra, WHITE, 0.6), extra])))      # the landing on the corner
            for i in range(m_):
                zz += rise
                a = Y1 - q * (i + 1) / m_
                lo = zz - 0.5
                I.add((X1, a, lo, X1 + e, a + q / m_, zz), lambda b=(X1, a, lo, e, q / m_, zz - lo): G.block(*b, ([mix(warm, WHITE, 0.25), warm], [deep, cool], [mix(warm, WHITE, 0.6), warm])))
            z += h
            # a ledge between the floors
            g = 0.16
            I.add((X0 - g, Y0 - g, z, X1 + g, Y1 + g, z + 0.2), lambda b=(X0 - g, Y0 - g, z, q + 2 * g, q + 2 * g, 0.2): G.block(*b, ([mix(extra, WHITE, 0.4), extra], [cool, deep], [mix(cool, WHITE, 0.35), cool])))
            z += 0.2
            q *= 0.78
        top = rng.choice(["ball", "eye", "cone", "ring", "arch", "vase", "pyramid"])
        q = max(q, 1.1)
        _topping(rng, I, G, x - q / 2, y - q / 2, z, q, q, top, q * 1.3 if top != "cone" else q * 1.9)
        # small things on the plate
        for u, w_ in ((x0 + b - 0.8, y0 + b - 0.8), (x0 + 0.05, y0 + b - 0.85), (x0 + b - 0.85, y0 + 0.05)):
            if rng.random() < 0.8:
                _topping(rng, I, G, u, w_, 0.0, 0.68, 0.68, rng.choice(["tree", "fir", "ball", "cone", "vase", "pyramid"]), 0.8)
    for p in plans:
        spire(*p)
    _fit(I, X, Y, 0.94, 0.92)
    for u, w_ in ([(0.1, 0.2), (0.9, 0.14), (0.3, 0.1), (0.08, 0.6), (0.93, 0.62)] if X > 1.2 else [(0.15, 0.1), (0.85, 0.16), (0.12, 0.42), (0.9, 0.5)]):
        if rng.random() < 0.8:
            _cloud(rng, k, X * u + v(-0.03, 0.03), Y * w_ + v(-0.02, 0.02), v(0.11, 0.18), cols, 0.0024)
    I.flush()
    seal(doc, W, H)
    nm = NAME[warm]
    title = "Fantasy Tower%s With Winding Stairs In %s Gradients, Isometric Surreal Architecture With Line Art" % ("s" if len(plans) > 1 else "", nm)
    return doc, _out("gradient_spire", "%s Winding Towers" % nm, title, ["Isometric Fantasy Tower", "Winding Stairs Illustration", "Surreal Gradient Architecture"], "Stairs wind up slim towers with glowing windows; an eye, a ball or a gate sits on top.",
                     ["tower", "stairs", "isometric", "gradient", "surreal", "architecture", "fantasy", "castle", "impossible", "line art", "dream", "3d"], [warm, cool, deep, extra], bg)


STYLES = {"gradient_isles": "Floating gradient islands (isometric)", "gradient_spire": "Gradient towers with winding stairs (isometric)"}
GENERATORS = {k: globals()[k] for k in STYLES}
del luminance
