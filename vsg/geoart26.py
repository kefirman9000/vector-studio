"""More tiny people at work, all in isometric view (own designs):
  giant_snack     - a burger, a cake, a bowl of noodles or donuts as big as a house
  toy_factory     - a conveyor belt that turns blocks into ducks, robots or clown heads
  tiny_city       - a dense town that fills the page: shops, roof gardens, pools, cars
  rocket_stages   - a rocket lying in the hall, its stages pulled apart
  giant_turntable - a record player used as a dance floor"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, _clip, _out
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart19 import SKINS, _cable, _cone, _crate, _ladder, _lamp, _stage, _union, _worker
from .geoart24 import SPARE, _crowd, _eye_y, _hazard, _open, _scaffold
from .geoart5 import _off
from .overprint import _union as _merge
from .retro3d import seal

PI4 = math.pi / 4


# ---------------------------------------------------------------- shapes that are round about an upright axis
def _lathe(I, x, y, z, prof, col, line=True, bands=6, fine=None):
    """A turned body. prof: [(radius, height)] from the bottom up."""
    k = I.k
    size = max(r for r, _h in prof) * I.s
    big = size > 0.012
    P_ = smooth(prof, False, fine or (9 if size > 0.09 else 6 if big else 3)) if len(prof) > 2 else prof
    P_ = [(max(0.002, r), h) for r, h in P_]
    n = 144 if size > 0.09 else 80 if big else 48
    ring = lambda r, h: [I.p(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n), z + h) for i in range(n)]
    R = [ring(r, h) for r, h in P_]
    parts = []
    for q in R:
        parts += k.poly(q)
    tone = {}
    for (r0, h0), (r1, h1), A, B in zip(P_, P_[1:], R, R[1:]):
        dr, dh = r1 - r0, h1 - h0
        L = math.hypot(dr, dh) or 1
        nr, nz = dh / L, -dr / L
        for i in range(n):
            a = TAU * (i + 0.5) / n
            nx, ny = nr * math.cos(a), nr * math.sin(a)
            j = (i + 1) % n
            Q = k.poly([A[i], A[j], B[j], B[i]])
            parts += Q
            if nx + ny + nz <= 0.02:
                continue
            f = max(0.0, min(0.999, 0.34 + 0.4 * nz + 0.34 * ny - 0.34 * nx))
            tone.setdefault(int(f * bands), []).extend(Q)
    body = _union(parts)
    if line:
        k.put(_off(body, I.lw * k.U / 2, pc.JT_ROUND), I.ink)
    k.put(body, mix(col, I.ink, 0.4))
    for t in sorted(tone):                                                    # each lighter tone over the darker ones
        S = _union([r for q in tone if q >= t for r in tone[q]])
        if S and big:                                                         # round off the steps between the patches
            e = min(0.13 * I.s, 0.07 * size) * k.U
            S = _off(_off(_off(S, e, pc.JT_ROUND), -2 * e, pc.JT_ROUND), e, pc.JT_ROUND)
        S = _clip(_off(S, 0.0006 * k.U), body, AND) if S else None
        if S:
            f = t / (bands - 1)
            k.put(S, mix(col, I.ink, 0.4 * (1 - f / 0.62)) if f < 0.62 else mix(col, WHITE, 0.5 * (f - 0.62) / 0.38))
    return body


def _drape(I, x, y, z, r, low, col, a0=-PI4, a1=3 * PI4, line=True, n=90):
    """Icing or a leaf that hangs over the edge of a round thing: from height z down by low(angle)."""
    A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    pts = [(x + r * math.cos(a), y + r * math.sin(a), z) for a in A] + [(x + r * math.cos(a), y + r * math.sin(a), z - low(a)) for a in reversed(A)]
    I.face(pts, col, line, 0.9)


def _drips_on(rng, n, short, long):
    """A function angle -> length for icing with n runs."""
    L = [rng.uniform(short, long) for _ in range(n + 2)]
    return lambda a: max(short * 0.5, 0.0) + L[int(((a + PI4) / math.pi) * n) % len(L)] * (0.5 - 0.5 * math.cos(((a + PI4) / math.pi * n % 1) * TAU)) ** 0.7


def _wavy(x, y, r, e, n, ph=0.0):
    return [(x + (r + e * math.sin(n * t + ph)) * math.cos(t), y + (r + e * math.sin(n * t + ph)) * math.sin(t)) for t in (TAU * i / 180 for i in range(180))]


def _flat(I, pts, z, t, col, lw=1.0):
    """A flat piece of any outline lying at height z, t thick."""
    k = I.k
    up, dn = k.poly([I.p(a, b, z + t) for a, b in pts]), k.poly([I.p(a, b, z) for a, b in pts])
    side = _union(up + dn + [r for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]) for r in k.poly([I.p(a, b, z), I.p(c, d, z), I.p(c, d, z + t), I.p(a, b, z + t)]) or []])
    k.put(_off(side, I.lw * lw * k.U / 2, pc.JT_ROUND), I.ink)
    k.put(side, mix(col, I.ink, 0.28))
    I.face([(a, b, z + t) for a, b in pts], mix(col, WHITE, 0.14), lw=0.7 * lw)


# ---------------------------------------------------------------- food
def giant_snack(rng, W, H, pal=None):
    kind = rng.choice(["burger", "burger", "cake", "ramen", "donuts"])
    w, d = (9.4, 9.0) if kind != "ramen" else (9.8, 9.6)
    doc, k, I, C, look = _open(rng, W, H, w, d, {"burger": 5.6, "cake": 4.9, "ramen": 2.9, "donuts": 4.2}[kind])
    bg, floor, ink, body, two, acc, glow, steel, dark = C
    _hazard(I, 0.45, 0.45, w - 0.45, d - 0.45, two)
    cx, cy, R = (w / 2 - 0.35, d / 2 - 0.35, 2.55) if kind != "ramen" else (w / 2 - 0.2, d / 2 - 0.2, 3.1)
    I.disc((cx + 0.25, cy + 0.25, 0.001), R + 0.75, "z", mix(floor, ink, 0.28), False)
    A = lambda r, a, z: (cx + r * math.cos(a), cy + r * math.sin(a), z)
    slab = lambda z0, z1, fn, r=R: I.add((cx - r, cy - r, z0, cx + r, cy + r, z1), fn)
    on = lambda r, a, z, pose=None: _worker(I, rng, *A(r, a, z), 0.78, look, pose)
    if kind == "burger":
        bun, z = "#E9A04A", 0.0
        slab(0, 0.2, lambda: I.tube((cx, cy, 0), R + 0.45, 0.2, "z", WHITE), R + 0.45)
        slab(0.2, 0.85, lambda: _lathe(I, cx, cy, 0.2, [(R * 0.8, 0), (R * 0.96, 0.12), (R, 0.34), (R * 0.97, 0.6), (R * 0.93, 0.65)], bun))
        slab(0.85, 0.87, lambda: I.disc((cx, cy, 0.855), R * 0.92, "z", "#F8D9A0", lw=0.7))
        gap = 0.62

        def lettuce(z):
            P = _wavy(cx, cy, R * 1.02, 0.12, 15, rng.uniform(0, 6))
            return lambda: [_flat(I, P, z, 0.1, "#6CC04A"), I.face([(a, b, z + 0.101) for a, b in _wavy(cx, cy, R * 0.8, 0.07, 15)], "#93D86A", False)]

        def tomato(z):
            def f():
                for q in range(3):
                    a = TAU * q / 3 + 0.3
                    u, v = cx + R * 0.47 * math.cos(a), cy + R * 0.47 * math.sin(a)
                    I.tube((u, v, z), R * 0.5, 0.16, "z", "#E8402F", cap="#FF7A5C")
                    for j in range(6):
                        b = TAU * j / 6
                        I.face([(u + R * (0.14 + 0.0 * t) * math.cos(b) + R * 0.13 * (math.cos(b) + 0.0) + R * 0.1 * math.cos(t) * math.cos(b) - R * 0.07 * math.sin(t) * math.sin(b), v + R * 0.27 * math.sin(b) + R * 0.1 * math.cos(t) * math.sin(b) + R * 0.07 * math.sin(t) * math.cos(b), z + 0.161) for t in (TAU * i / 24 for i in range(24))], "#FFC9A8", False)
            return f

        def patty(z):
            def f():
                _lathe(I, cx, cy, z, [(R * 0.93, 0), (R * 1.0, 0.12), (R * 1.0, 0.36), (R * 0.93, 0.48)], "#7A4326")
                for q in range(34):
                    a, r = rng.uniform(0, TAU), R * 0.88 * math.sqrt(rng.random())
                    I.disc((*A(r, a, 0)[:2], z + 0.481), 0.05, "z", ("#5C2F1A", "#9A5B36")[q % 2], False)
            return f

        def cheese(z):
            def f():
                e = R * 1.02
                _flat(I, [(cx - e * 0.78, cy - e * 0.78), (cx + e * 0.78, cy - e * 0.78), (cx + e * 0.78, cy + e * 0.78), (cx - e * 0.78, cy + e * 0.78)], z, 0.09, "#FFC62E")
                for u, v, s_ in ((cx + e * 0.78, cy + e * 0.1, "x"), (cx - e * 0.1, cy + e * 0.78, "y")):     # it hangs down over the meat
                    pts = [(u, v - 0.55, z + 0.05), (u, v + 0.55, z + 0.05), (u, v + 0.14, z - 0.42), (u, v - 0.1, z - 0.44)] if s_ == "x" else [(u - 0.55, v, z + 0.05), (u + 0.55, v, z + 0.05), (u + 0.12, v, z - 0.42), (u - 0.12, v, z - 0.44)]
                    I.face(pts, "#F2AF14", lw=0.8)
            return f

        def onion(z):
            def f():
                for q in range(5):
                    a = TAU * q / 5
                    u, v = cx + R * 0.52 * math.cos(a), cy + R * 0.52 * math.sin(a)
                    for r, c in ((0.98, "#A2559E"), (0.88, "#F6E8F4"), (0.6, "#A2559E"), (0.52, "#F6E8F4")):
                        I.disc((u, v, z + 0.05), R * 0.42 * r, "z", c, r > 0.9, 0.8)
            return f
        fill = [("lettuce", 0.1, lettuce), ("patty", 0.48, patty), ("cheese", 0.09, cheese), ("tomato", 0.16, tomato)]
        if rng.random() < 0.5:
            fill = [fill[1], fill[2], fill[3], fill[0]]
        elif rng.random() < 0.5:
            fill[3] = ("onion", 0.06, onion)
        z = 0.85 + gap
        for q, (nm, t, f) in enumerate(fill):
            g = f(z)
            slab(z - (0.44 if nm == "cheese" and False else 0), z + t, g)
            a = (0.1, 1.45, 0.75, 1.9)[q]
            on(R * 0.72, a, z + t, ("point", "up", "carry", "board")[q])
            on(R * 0.7, (1.2, 0.35, 1.6, 0.0)[q], z + t)
            z += t + (gap + 0.1 if nm != "patty" else 0.52)

        def top(z=z):
            _lathe(I, cx, cy, z, [(R * 0.93, 0), (R * 1.0, 0.18), (R * 0.97, 0.55), (R * 0.8, 1.0), (R * 0.45, 1.34), (0.01, 1.45)], bun)
            for q in range(46):                                               # sesame, only on the side that can be seen
                f = math.sqrt(rng.random()) * 0.86
                a = rng.uniform(0, TAU)
                h = 1.45 * math.sqrt(max(0, 1 - f ** 2.6))
                if f > 0.45 and math.cos(a - PI4) < -0.15:
                    continue
                u, v = I.p(cx + R * f * math.cos(a), cy + R * f * math.sin(a), z + h)
                k.put(k.ell(u, v, 0.055 * I.s, 0.035 * I.s, rot=rng.uniform(-0.8, 0.8)), "#FFF0CC")
        slab(z, z + 1.45, top)
        top_z = z + 1.45
        I.add((cx - 0.03, cy - 0.03, top_z, cx + 0.5, cy + 0.03, top_z + 1.0), lambda: [I.line([(cx, cy, top_z - 0.1), (cx, cy, top_z + 1.0)], 4.0, "#B98046"), I.face([(cx, cy, top_z + 1.0), (cx + 0.75, cy, top_z + 0.78), (cx, cy, top_z + 0.55)], two)])
        on(0.7, 0.9, top_z - 0.12, "up")
        nm, what = "Burger", ["burger", "hamburger", "fast food", "bun", "cheese", "lettuce", "restaurant"]
    elif kind == "cake":
        cream, sponge = rng.choice([("#FFB7D0", "#F6DCA6"), ("#FFF4E2", "#8A5030"), ("#A8E3DA", "#FBE3B0"), ("#C9B2F5", "#F7DDB4")])
        berry = rng.choice(["#E8264F", "#5B4FCF"])
        slab(0, 0.2, lambda: I.tube((cx, cy, 0), R + 0.5, 0.2, "z", WHITE), R + 0.5)
        z = 0.2
        T = [(R * 0.98, 1.15), (R * 0.72, 1.05), (R * 0.46, 0.95)]
        for q, (r, h) in enumerate(T):
            z += 0.0 if q == 0 else 0.5

            def tier(z=z, r=r, h=h, q=q):
                I.tube((cx, cy, z), r, h, "z", sponge)
                for e in (0.3, 0.62):                                         # cream between the layers
                    _drape(I, cx, cy, z + h * e + 0.07, r, lambda a: 0.14, cream, line=False)
                I.disc((cx, cy, z + h + 0.001), r, "z", cream, lw=0.8)
                _drape(I, cx, cy, z + h, r + 0.012, _drips_on(rng, 9 - 2 * q, 0.16, 0.52), cream)
                I.disc((cx, cy, z + h + 0.002), r * 0.99, "z", mix(cream, WHITE, 0.3), False)
            slab(z, z + h, tier, r)
            if q < 2:
                m = 7 - 2 * q
                for j in range(m):                                            # berries on dabs of cream round the edge
                    a = -PI4 + math.pi * (j + 0.5) / m
                    x_, y_, _z = A(r * 0.88, a, 0)
                    I.add((x_ - 0.17, y_ - 0.17, z + h, x_ + 0.17, y_ + 0.17, z + h + 0.42), lambda x_=x_, y_=y_, z=z, h=h: [_lathe(I, x_, y_, z + h, [(0.2, 0), (0.2, 0.08), (0.1, 0.16)], WHITE), _lathe(I, x_, y_, z + h + 0.1, [(0.09, 0), (0.16, 0.1), (0.13, 0.22), (0.02, 0.32)], berry)])
                on(r * 0.87, -PI4 + math.pi * 3 / m, z + h, "up")
                r2 = T[q + 1][0]
                for j in range(3):                                            # little pillars hold the next one up
                    a = -PI4 + math.pi * (j + 0.5) / 3
                    x_, y_, _z = A(r2 * 0.8, a, 0)
                    I.atube((x_, y_, z + h), 0.09, 0.5, "z", WHITE)
            z += h
        for j in range(5):
            x_, y_, _z = A(T[2][0] * 0.62, TAU * j / 5, 0)

            def candle(x_=x_, y_=y_, z=z, c=SPARE[j]):
                I.tube((x_, y_, z), 0.07, 0.62, "z", c)
                _lathe(I, x_, y_, z + 0.66, [(0.02, 0), (0.09, 0.1), (0.05, 0.22), (0.005, 0.34)], "#FFC21F")
            I.add((x_ - 0.09, y_ - 0.09, z, x_ + 0.09, y_ + 0.09, z + 1.0), candle)
        nm, what = "Cake", ["cake", "birthday", "bakery", "candles", "celebration", "dessert", "strawberry"]
    elif kind == "ramen":
        pot = rng.choice([two, acc, body])
        soup = "#F0A33C"
        slab(0, 0.25, lambda: I.tube((cx, cy, 0), R * 0.5, 0.25, "z", mix(pot, ink, 0.2)), R * 0.5)
        zb = 2.0

        def bowl():
            _lathe(I, cx, cy, 0.25, [(R * 0.46, 0), (R * 0.72, 0.3), (R * 0.92, 0.95), (R * 1.0, zb - 0.25)], pot)
            for q in range(14):                                               # a pattern of waves round the rim
                a = -PI4 + math.pi * (q + 0.5) / 14
                e = math.pi / 28 * 0.9
                for f, c in ((1.0, WHITE), (0.55, pot)):
                    pts = [(a + e * f * math.cos(t), zb - 0.62 + 0.36 * f * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))]
                    r_ = R * 0.985
                    I.face([(cx + r_ * math.cos(u), cy + r_ * math.sin(u), v) for u, v in pts], c, False)
            I.disc((cx, cy, zb), R, "z", mix(pot, WHITE, 0.45))
            I.disc((cx, cy, zb - 0.02), R * 0.93, "z", mix(soup, ink, 0.25), lw=0.6)
            keep, k.clip = k.clip, _clip(k.poly([I.p(*q) for q in I.ring((cx, cy, zb - 0.02), R * 0.925, "z")]), k.clip, AND)
            I.disc((cx, cy, zb - 0.2), R * 0.95, "z", soup, False)
            for q in range(18):
                a, r = rng.uniform(0, TAU), R * 0.86 * math.sqrt(rng.random())
                I.disc((*A(r, a, 0)[:2], zb - 0.2), rng.uniform(0.05, 0.14), "z", mix(soup, WHITE, 0.4), False)
            for q in range(26):                                               # noodles
                a, r = rng.uniform(0, TAU), R * 0.75 * math.sqrt(rng.random())
                u, v, _z = A(r, a, 0)
                b = rng.uniform(0, TAU)
                pts = [(u + 0.55 * t * math.cos(b) + 0.17 * math.sin(t * 3.4) * math.sin(b), v + 0.55 * t * math.sin(b) - 0.17 * math.sin(t * 3.4) * math.cos(b)) for t in (i / 8 - 2 for i in range(33))]
                L = [(p_, q_, zb - 0.17) for p_, q_ in pts]
                I.line(L, 8.5, mix(ink, soup, 0.35))
                I.line(L, 6.0, "#FFE9A8")
            k.clip = keep
        slab(0.25, zb, bowl)
        egg = lambda a, r: (lambda u, v: I.add((u - 0.5, v - 0.5, zb, u + 0.5, v + 0.5, zb + 0.3), lambda: [_lathe(I, u, v, zb - 0.1, [(0.4, 0), (0.56, 0.16), (0.55, 0.3)], "#FFFFFF"), I.disc((u, v, zb + 0.21), 0.52, "z", "#FFFDF6", lw=0.6), I.disc((u, v, zb + 0.212), 0.3, "z", "#FF9F1C", lw=0.6), I.disc((u - 0.08, v + 0.02, zb + 0.213), 0.09, "z", "#FFD27A", False)]))(*A(r, a, 0)[:2])
        egg(0.35, 1.45)
        egg(1.0, 1.55)

        def swirl(u, v):
            P = [(u + (0.55 + 0.05 * math.cos(9 * t)) * math.cos(t), v + (0.55 + 0.05 * math.cos(9 * t)) * math.sin(t)) for t in (TAU * i / 90 for i in range(90))]
            I.add((u - 0.6, v - 0.6, zb, u + 0.6, v + 0.6, zb + 0.16), lambda: [_flat(I, P, zb, 0.15, "#FFFFFF"), I.line([(u + 0.035 * t * math.cos(t), v + 0.035 * t * math.sin(t), zb + 0.152) for t in (i / 6 for i in range(6, 68))], 4.6, "#FF5C93")])
        swirl(*A(1.35, 2.3, 0)[:2])
        for q in range(3):                                                    # sheets of seaweed stand at the back
            u, v, _z = A(R * 0.72, math.pi + 0.35 * q + 0.35, 0)
            I.add((u - 0.45, v - 0.05, zb, u + 0.45, v + 0.05, zb + 1.5 - 0.2 * q), lambda u=u, v=v, q=q: I.box(u - 0.45, v - 0.05, zb - 0.1, 0.9, 0.1, 1.6 - 0.2 * q, "#2E5E46"))
        for q in range(2):                                                    # sticks across the rim
            I.add((cx - R * 1.25, cy - 0.35 - 0.45 * q, zb + 0.32, cx + R * 1.2, cy - 0.2 - 0.45 * q, zb + 0.5), lambda q=q: I.box(cx - R * 1.25, cy - 0.35 - 0.45 * q, zb + 0.32, R * 2.45, 0.15, 0.15, acc if pot != acc else two))
        for q, (a, r) in enumerate(((1.75, 1.2), (0.1, 2.3), (2.85, 1.9), (0.68, 0.45))):     # bathers with rings
            u, v, _z = A(r, a, 0)
            I.add((u - 0.3, v - 0.3, zb, u + 0.3, v + 0.3, zb + 0.14), lambda u=u, v=v, q=q: [I.tube((u, v, zb - 0.06), 0.3, 0.16, "z", SPARE[q]), I.disc((u, v, zb + 0.101), 0.17, "z", soup, lw=0.6)])
            _worker(I, rng, u, v, zb + 0.15, 0.62, (look[0], look[1], None, look[3]), "up")
        for q in range(3):
            _worker(I, rng, cx + (-1.6, 0.1, 1.7)[q], cy - 0.27, zb + 0.47, 0.75, look, ("walk", "point", "carry")[q])
        _ladder(I, cx + 0.9, cy + R * 0.99, 0, zb, two if pot != two else acc)
        _ladder(I, cx + R * 0.99, cy + 0.8, 0, zb, glow, "x")
        nm, what = "Ramen Bowl", ["ramen", "noodles", "soup", "japanese food", "egg", "chopsticks", "restaurant"]
    else:
        z = 0.0
        slab(0, 0.2, lambda: I.tube((cx, cy, 0), R + 0.4, 0.2, "z", WHITE), R + 0.4)
        z = 0.2
        ices = rng.sample(["#FF7FB0", "#7A4326", "#8AD8E8", "#FFD15C", "#B597F0", "#FFF6E8"], 3)
        for q in range(3):
            r, h = R * (1.0, 0.86, 0.72)[q], (1.0, 0.92, 0.84)[q]

            def donut(z=z, r=r, h=h, c=ices[q]):
                _lathe(I, cx, cy, z, [(r * 0.72, 0), (r * 0.94, 0.12 * h), (r, 0.46 * h), (r * 0.94, 0.8 * h), (r * 0.72, h)], "#E3A35A")
                f = _drips_on(rng, 10, 0.02, 0.34)
                m = 120
                E = [(cx + (r * 0.99) * math.cos(TAU * i / m), cy + (r * 0.99) * math.sin(TAU * i / m), z + 0.56 * h - (f(((TAU * i / m + PI4) % TAU) - PI4) if math.cos(TAU * i / m - PI4) > 0 else 0)) for i in range(m)]
                P = _union(k.poly([I.p(*e) for e in E]) + _off(k.poly([I.p(*e) for e in I.ring((cx, cy, z + h * 0.93), r * 0.86, "z")]), 0.02 * k.U, pc.JT_ROUND))
                k.put(_off(P, I.lw * k.U / 2, pc.JT_ROUND), ink)
                k.put(P, c)
                T = k.poly([I.p(*e) for e in I.ring((cx, cy, z + h * 0.98), r * 0.76, "z")])
                k.put(T, mix(c, WHITE, 0.25))
                for j in range(60):                                           # sprinkles
                    a, e = rng.uniform(0, TAU), rng.uniform(0.42, 0.86) * r
                    b = rng.uniform(0, TAU)
                    zz = z + h * (1.0 - 0.16 * max(0, e / r - 0.6) / 0.26)
                    u, v, _q = A(e, a, 0)
                    I.line([(u - 0.09 * math.cos(b), v - 0.09 * math.sin(b), zz), (u + 0.09 * math.cos(b), v + 0.09 * math.sin(b), zz)], 4.6, rng.choice([s for s in SPARE + [WHITE] if s != c]))
                I.disc((cx, cy, z + h * 0.97), r * 0.32, "z", mix("#E3A35A", ink, 0.25), lw=0.9)
                I.face([(cx + r * 0.3 * math.cos(t) + 0.07, cy + r * 0.3 * math.sin(t) + 0.07, z + h * 0.93) for t in (TAU * i / 50 for i in range(50))], mix("#E3A35A", ink, 0.6), False)
            slab(z, z + h, donut, r)
            on(r * 0.8, (0.2, 1.4, 0.75)[q], z + h * 0.95, ("up", "point", "up")[q])
            if q < 2:
                on(r * 0.82, (1.5, 0.1)[q], z + h * 0.95)
            z += h + 0.52
        nm, what = "Donuts", ["donut", "doughnut", "icing", "sprinkles", "bakery", "sweet", "dessert"]
    if kind != "ramen":
        _scaffold(I, rng, w - 1.75, 0.8, 0.95, 1.9, [1.5, 3.0], two, look, dark)
    ty = d - 1.7                                                              # what comes next stands ready in front
    if kind == "burger":
        for q, c in enumerate(("#E8402F", "#FFC62E")):                        # sauce bottles
            u = w - 1.0 - 0.75 * q
            I.add((u - 0.3, ty - 0.1, 0, u + 0.3, ty + 0.5, 1.7), lambda u=u, c=c: [_lathe(I, u, ty + 0.2, 0, [(0.28, 0), (0.3, 0.1), (0.3, 0.85), (0.2, 1.05), (0.14, 1.1)], c), _lathe(I, u, ty + 0.2, 1.1, [(0.15, 0), (0.12, 0.2), (0.04, 0.55)], WHITE)])
    elif kind in ("cake", "donuts"):
        for q in range(3):                                                    # pots of icing
            u = w - 0.95 - 0.8 * q
            I.add((u - 0.33, ty - 0.13, 0, u + 0.33, ty + 0.53, 0.65), lambda u=u, c=(SPARE[q] if kind == "cake" else ices[q]): [I.tube((u, ty + 0.2, 0), 0.32, 0.6, "z", steel), I.disc((u, ty + 0.2, 0.601), 0.27, "z", c, lw=0.7), _drape(I, u, ty + 0.2, 0.6, 0.325, lambda a: 0.1 + 0.16 * max(0, math.sin(5 * a)), c)])
    else:
        for q in range(4):
            I.atube((w - 0.8 - 0.62 * q, ty + 0.35 + 0.15 * (q % 2), 0), 0.26, 0.28, "z", "#7FC95A", cap="#D9F2BE")
    _crate(I, rng, 0.75, d - 1.6, 0, 0.75, [two, acc, "#D9A066"])
    _crate(I, rng, 0.8, 2.6, 0, 0.6, [two, acc, "#D9A066"])
    for x, y in ((w - 0.7, d * 0.5), (d * 0.36, d - 0.75)):
        _cone(I, x, y, 0, "#FF7A2F")
    _lamp(I, 0.75, d * 0.55, 0, 2.6, two, glow)
    _crowd(I, rng, [(1.0, 0.9), (2.4, 0.8), (0.9, 4.0), (2.3, d - 1.2), (4.0, d - 0.9), (5.4, d - 0.9), (w - 0.9, d * 0.62), (w - 0.8, d * 0.38), (w - 1.7, d - 0.7), (1.2, d - 2.6), (4.4, 0.7)], look, 9)
    I.flush()
    seal(doc, W, H)
    title = f"Giant {nm} Built By Tiny Workers With Ladders And Hard Hats, Isometric Food Construction Site, Fun Restaurant Illustration"
    return doc, _out("giant_snack", f"Giant {nm} And Tiny Workers", title, [f"Giant {nm} Construction", "Tiny People Food", "Isometric Food Factory"], f"A tiny crew builds a giant {nm.lower()} layer by layer on an isometric building site.", what + ["isometric", "tiny people", "construction", "chef", "miniature", "food"], [body, two, acc, floor], bg)


# ---------------------------------------------------------------- the toy factory
def toy_factory(rng, W, H, pal=None):
    tall = H > W * 1.2
    w, d = (12.4, 9.2) if not tall else (9.6, 9.2)
    doc, k, I, C, look = _open(rng, W, H, w, d, 2.9)
    bg, floor, ink, body, two, acc, glow, steel, dark = C
    kind = rng.choice(["duck", "robot", "clown", "bear"])
    tint = {"duck": "#FFD02E", "robot": rng.choice(["#3FB6D9", "#FF6F61", "#4FC98B"]), "clown": "#FFF6EA", "bear": "#C68642"}[kind]
    _hazard(I, 0.35, 0.35, w - 0.35, d - 0.35, two)
    y1, y2, bw = 2.35, 6.35, 1.0                                              # two runs of the belt, joined on one side
    zt = 0.62
    xa, xb = 0.9, w - 1.6

    def belt(x0, y0, L, W_, along):
        def f():
            a, b = (L, W_) if along == "x" else (W_, L)
            I.box(x0, y0, 0.3, a, b, zt - 0.3, steel, top=dark)
            n = int(L / 0.3)
            for i in range(1, n):
                q = L * i / n
                I.line([(x0 + q, y0 + 0.06, zt), (x0 + q, y0 + W_ - 0.06, zt)] if along == "x" else [(x0 + 0.06, y0 + q, zt), (x0 + W_ - 0.06, y0 + q, zt)], 0.9, mix(dark, WHITE, 0.22))
                if i % 2:
                    I.disc((x0 + q, y0 + W_, 0.45), 0.07, "y", ink, False) if along == "x" else I.disc((x0 + W_, y0 + q, 0.45), 0.07, "x", ink, False)
        I.add((x0, y0, 0.3, x0 + (L if along == "x" else W_), y0 + (W_ if along == "x" else L), zt), f)
        n = max(2, int(L / 1.5))
        for i in range(n + 1):
            q = 0.05 + (L - 0.25) * i / n
            x, y = (x0 + q, y0 + W_ - 0.2) if along == "x" else (x0 + W_ - 0.2, y0 + q)
            I.abox(x, y, 0, 0.14, 0.14, 0.3, dark)
    belt(xa, y1, xb - xa, bw, "x")
    belt(xb, y1, y2 - y1 + bw, bw, "y")
    belt(xa, y2, xb - xa, bw, "x")

    def toy(x, y, stage):
        """The toy after so many machines: 0 a block, 1 the plain shape, 2 with colour, 3 done."""
        c = tint if stage >= 2 else "#E9E4DA"
        z = zt
        if stage == 0:
            I.box(x - 0.26, y - 0.26, z, 0.52, 0.52, 0.5, "#E9E4DA")
            return
        if kind == "duck":
            I.blob([(x, y - 0.12, z + 0.24, 0.26), (x, y + 0.14, z + 0.22, 0.24)], c)
            I.blob([(x, y + 0.2, z + 0.62, 0.21)], c)
            if stage >= 3:
                I.blob([(x + 0.0, y + 0.42, z + 0.58, 0.07), (x, y + 0.5, z + 0.57, 0.06)], "#FF7A2F")
                for q in (-0.1, 0.12):
                    u, v = I.p(x + q, y + 0.4, z + 0.72)
                    k.put(k.ell(u, v, 0.055 * I.s, 0.075 * I.s), WHITE)
                    k.put(k.ell(u, v + 0.01 * I.s, 0.032 * I.s, 0.045 * I.s), ink)
        elif kind == "robot":
            I.box(x - 0.2, y - 0.16, z, 0.4, 0.34, 0.36, c)
            I.box(x - 0.25, y - 0.2, z + 0.42, 0.5, 0.42, 0.4, c)
            if stage >= 3:
                for q in (-0.11, 0.11):
                    I.disc((x + q, y + 0.221, z + 0.64), 0.085, "y", WHITE, lw=0.7)
                    I.disc((x + q + 0.015, y + 0.222, z + 0.63), 0.045, "y", ink, False)
                I.line([(x - 0.1, y + 0.221, z + 0.5), (x + 0.1, y + 0.221, z + 0.5)], 2.0)
                I.line([(x, y, z + 0.82), (x, y, z + 0.98)], 2.2)
                I.blob([(x, y, z + 1.02, 0.05)], "#FF3B4E")
                I.disc((x, y + 0.181, z + 0.18), 0.08, "y", "#FFC93C", lw=0.6)
        elif kind == "clown":
            if stage >= 3:
                for q in (-1, 1):
                    I.blob([(x + q * 0.24, y - q * 0.24 - 0.02, z + 0.4, 0.17)], "#FF5A36")
            I.blob([(x, y, z + 0.34, 0.31)], c)
            if stage >= 3:
                u, v = I.p(x + 0.1, y + 0.1, z + 0.36)
                for q in (-1, 1):
                    k.put(k.ell(u + q * 0.13 * I.s, v - 0.08 * I.s, 0.065 * I.s, 0.09 * I.s), "#2F9BE8")
                    k.put(k.ell(u + q * 0.13 * I.s, v - 0.07 * I.s, 0.03 * I.s, 0.045 * I.s), ink)
                k.put(k.ell(u, v + 0.03 * I.s, 0.07 * I.s), "#F0243C")
                k.put(pen(k, [(u + 0.15 * I.s * math.cos(t), v + 0.08 * I.s + 0.1 * I.s * math.sin(t)) for t in (0.2 + 2.74 * i / 16 for i in range(17))], 0.04 * I.s), "#F0243C")
                _lathe(I, x, y, z + 0.64, [(0.17, 0), (0.005, 0.42)], "#8A5CF0")
                I.blob([(x, y, z + 1.08, 0.055)], WHITE)
        else:
            for q in (-1, 1):
                I.blob([(x + q * 0.17, y - q * 0.17, z + 0.78, 0.1)], c)
            I.blob([(x, y, z + 0.24, 0.26)], c)
            I.blob([(x, y, z + 0.6, 0.23)], c)
            if stage >= 3:
                u, v = I.p(x + 0.1, y + 0.1, z + 0.62)
                k.put(k.ell(u, v + 0.03 * I.s, 0.12 * I.s, 0.085 * I.s), "#F2D6A8")
                k.put(k.ell(u, v - 0.01 * I.s, 0.045 * I.s, 0.03 * I.s), ink)
                for q in (-1, 1):
                    k.put(k.ell(u + q * 0.11 * I.s, v - 0.09 * I.s, 0.03 * I.s), ink)
                a, b = I.p(x + 0.18, y + 0.18, z + 0.42)
                for q in (-1, 1):
                    k.put(k.poly([(a, b), (a + q * 0.16 * I.s, b - 0.09 * I.s), (a + q * 0.16 * I.s, b + 0.09 * I.s)]), "#F0243C")
    put = lambda x, y, s: I.add((x - 0.28, y - 0.28, zt, x + 0.28, y + 0.28, zt + 1.0), lambda: toy(x, y, s))

    def gate(x, y, L, c, sign, top):
        """A machine that stands over the belt (which runs along x)."""
        h = 1.55
        a, b = y - 0.22, y + bw + 0.22
        I.abox(x, a, 0, L, 0.2, zt + h, mix(c, ink, 0.2))

        def f():
            yb = b
            I.box(x, a + 0.2, zt + h - 0.62, L, b - a - 0.4, 0.62, c)
            I.face([(x + L, a + 0.2, zt), (x + L, b - 0.2, zt), (x + L, b - 0.2, zt + h - 0.62), (x + L, a + 0.2, zt + h - 0.62)], mix(ink, dark, 0.3), lw=0.8)      # the dark way out with strips
            for q in range(5):
                u = a + 0.24 + q * (b - a - 0.48) / 5
                I.face([(x + L + 0.01, u, zt + 0.42), (x + L + 0.01, u + (b - a - 0.6) / 5, zt + 0.42), (x + L + 0.01, u + (b - a - 0.6) / 5, zt + h - 0.62), (x + L + 0.01, u, zt + h - 0.62)], (two, glow)[q % 2], lw=0.5)
            del yb
        I.add((x, a + 0.2, zt, x + L, b - 0.2, zt + h), f)

        def front():
            I.box(x, b - 0.2, 0, L, 0.2, zt + h, c)
            y_ = b
            I.face([(x + 0.14, y_, zt + 0.3), (x + L - 0.14, y_, zt + 0.3), (x + L - 0.14, y_, zt + h - 0.25), (x + 0.14, y_, zt + h - 0.25)], mix(c, WHITE, 0.35), lw=0.7)
            m, z_ = x + L / 2, zt + h / 2 + 0.05
            if sign == "gear":
                I.face([(m + (0.4 if i % 4 in (0, 1) else 0.31) * math.cos(TAU * i / 40), y_, z_ + (0.4 if i % 4 in (0, 1) else 0.31) * math.sin(TAU * i / 40)) for i in range(40)], acc)
                I.disc((m, y_, z_), 0.13, "y", ink, False)
            elif sign == "drop":
                I.face([(m + 0.34 * math.sin(t) * math.sin(t / 2) ** 1.4, y_, z_ + 0.42 * math.cos(t)) for t in (TAU * i / 50 for i in range(50))], tint if kind != "clown" else acc)
            elif sign == "eyes":
                for q in (-0.24, 0.24):
                    _eye_y(I, m + q, y_, z_, 0.33, 0.5)
            else:
                for q in range(3):
                    I.disc((x + 0.32 + q * (L - 0.64) / 2, y_, z_ + 0.12), 0.13, "y", SPARE[q], lw=0.8)
                I.line([(x + 0.25, y_, z_ - 0.25), (x + L - 0.25, y_, z_ - 0.25)], 3.0)
            for q in range(2):
                I.disc((x + 0.2 + 0.24 * q, y_, 0.34), 0.07, "y", ("#FF3B4E", "#4CD07D")[q], lw=0.6)
        I.add((x, b - 0.2, 0, x + L, b, zt + h), front)
        zz = zt + h
        m, q_ = x + L / 2, y + bw / 2
        if top == "funnel":
            def fu():
                _lathe(I, m, q_, zz, [(0.16, 0), (0.17, 0.2), (0.62, 0.75), (0.64, 0.95)], steel)
                I.disc((m, q_, zz + 0.95), 0.62, "z", dark, lw=0.8)
                for i in range(12):
                    t, r = TAU * i / 12 * 2.4, 0.42 * math.sqrt((i + 0.5) / 12)
                    I.box(m + r * math.cos(t) - 0.1, q_ + r * math.sin(t) - 0.1, zz + 0.92, 0.2, 0.2, 0.17, "#E9E4DA")
            I.add((m - 0.64, q_ - 0.64, zz, m + 0.64, q_ + 0.64, zz + 1.1), fu)
        elif top == "tanks":
            for i, c_ in enumerate((tint if kind != "clown" else "#FF5A36", acc)):
                u = x + L * (0.28 + 0.44 * i)
                I.add((u - 0.3, q_ - 0.3, zz, u + 0.3, q_ + 0.3, zz + 1.1), lambda u=u, c_=c_: _lathe(I, u, q_, zz, [(0.3, 0), (0.3, 0.72), (0.2, 0.96), (0.02, 1.04)], c_))
        elif top == "pipe":
            I.add((m - 0.2, q_ - 0.2, zz, m + 0.2, q_ + 0.2, zz + 1.6), lambda: [I.tube((m, q_, zz), 0.17, 0.95, "z", two), I.tube((m, q_, zz + 0.95), 0.22, 0.14, "z", dark, cap=ink)])

            def puff():
                for r, a, b in ((0.2, 0.05, 0.3), (0.28, 0.2, 0.62), (0.2, -0.16, 0.7), (0.34, 0.1, 1.05)):
                    I.blob([(m + a, q_ - a, zz + 1.05 + b, r)], "#FFFFFF")
            I.add((m - 0.45, q_ - 0.45, zz + 1.61, m + 0.45, q_ + 0.45, zz + 2.6), puff)
        else:
            I.add((m - 0.1, q_ - 0.1, zz, m + 0.1, q_ + 0.1, zz + 0.5), lambda: [I.tube((m, q_, zz), 0.13, 0.12, "z", dark), _lathe(I, m, q_, zz + 0.12, [(0.12, 0), (0.12, 0.16), (0.02, 0.3)], "#FF3B4E")])
        return zz
    L = 1.75 if not tall else 1.4
    span = xb - xa
    g1 = xa + span * (0.2 if not tall else 0.16)
    g2 = xa + span * (0.62 if not tall else 0.6)
    z1 = gate(g1, y1, L, body, "gear", "funnel")
    gate(g2, y1, L, two, "drop", "tanks")
    g3 = xa + span * 0.55
    gate(g3, y2, L, acc, "eyes" if rng.random() < 0.6 else "dots", "pipe")
    x = xa + 0.4
    while x < g1 - 0.25:
        put(x, y1 + bw / 2, 0)
        x += 0.85
    x = g1 + L + 0.45
    while x < g2 - 0.25:
        put(x, y1 + bw / 2, 1)
        x += 0.95
    x = g2 + L + 0.45
    while x < xb:
        put(x, y1 + bw / 2, 2)
        x += 0.95
    y = y1 + bw / 2 + 0.1
    while y < y2:
        put(xb + bw / 2, y, 2)
        y += 1.0
    x = xb - 0.35
    while x > g3 + L + 0.3:
        put(x, y2 + bw / 2, 2)
        x -= 0.95
    x = g3 - 0.4
    while x > xa + 0.2:
        put(x, y2 + bw / 2, 3)
        x -= 0.95
    # boxes to ship, one of them open with a toy looking out
    for q, (x, y, z) in enumerate(((0.55, 8.0, 0), (1.35, 8.05, 0), (0.95, 8.0, 0.6))):
        _crate(I, rng, x, y, z, 0.75, ["#D9A066"])
    bx, by = 2.55, 7.85

    def open_box():
        s_ = 0.95
        I.face([(bx, by, 0), (bx + s_, by, 0), (bx + s_, by, 0.7), (bx, by, 0.7)], "#A9743C")
        I.face([(bx, by, 0), (bx, by + s_, 0), (bx, by + s_, 0.7), (bx, by, 0.7)], "#8F5F2E")
        nonlocal zt
        keep, zt = zt, 0.3
        toy(bx + s_ / 2, by + s_ / 2, 3)
        zt = keep
        I.face([(bx, by + s_, 0), (bx + s_, by + s_, 0), (bx + s_, by + s_, 0.7), (bx, by + s_, 0.7)], "#D9A066")
        I.face([(bx + s_, by, 0), (bx + s_, by + s_, 0), (bx + s_, by + s_, 0.7), (bx + s_, by, 0.7)], "#B07C45")
        I.face([(bx, by + s_, 0.7), (bx + s_, by + s_, 0.7), (bx + s_, by + s_ + 0.3, 0.5), (bx, by + s_ + 0.3, 0.5)], "#E8B47C")
    I.add((bx, by, 0, bx + 0.95, by + 1.25, 1.2), open_box)
    # a bin of plain blocks and a control desk between the belts
    for i in range(2):
        for j in range(2):
            I.abox(0.7 + 0.5 * i, 4.2 + 0.5 * j, 0, 0.44, 0.44, 0.42, "#E9E4DA")
    I.abox(0.95, 4.45, 0.42, 0.44, 0.44, 0.42, "#E9E4DA")
    mx = xa + span * 0.44

    def desk():
        I.box(mx, 4.4, 0, 1.9, 0.6, 0.62, dark)
        for q in range(6):
            I.disc((mx + 0.25 + 0.28 * q, 4.85, 0.621), 0.08, "z", SPARE[q], lw=0.6)
        I.box(mx + 0.2, 4.45, 0.62, 1.5, 0.1, 0.72, steel)
        I.face([(mx + 0.28, 4.551, 0.72), (mx + 1.62, 4.551, 0.72), (mx + 1.62, 4.551, 1.26), (mx + 0.28, 4.551, 1.26)], ink, lw=0.7)
        I.line([(mx + 0.35 + 1.2 * i / 24, 4.552, 0.98 + 0.16 * math.sin(i * 0.9) * math.sin(i * 0.23)) for i in range(25)], 2.6, glow)
    I.add((mx, 4.4, 0, mx + 1.9, 5.0, 1.35), desk)
    _worker(I, rng, mx + 0.6, 5.35, 0, 0.82, look, "point")
    _worker(I, rng, mx + 1.4, 5.4, 0, 0.82, look, "board")
    _ladder(I, g1 + 0.4, y1 + bw + 0.22, 0, z1, dark)
    _worker(I, rng, g1 + 0.28, y1 + 0.25, z1, 0.8, look, "up")
    _worker(I, rng, g3 + L - 0.25, y2 + 0.85, zt + 1.55, 0.8, look, "point")
    _lamp(I, 0.7, 1.2, 0, 2.5, two, glow)
    _cone(I, w - 0.7, 0.8, 0, "#FF7A2F")
    _cone(I, w - 0.6, d - 0.9, 0, "#FF7A2F")
    spots = [(2.2, 1.4), (3.8, 1.3), (6.0, 1.2), (8.2, 1.3), (2.2, 4.6), (3.2, 5.3), (4.6, 7.9), (6.2, 8.2), (7.6, 7.9), (w - 2.2, 8.2), (w - 0.35, 4.2), (w - 2.4, 5.0), (w - 3.2, 4.2), (5.4, 8.5)]
    _crowd(I, rng, [s for s in spots if s[0] < w - 0.3 and not (mx - 0.3 < s[0] < mx + 2.1 and 4 < s[1] < 5.6)], look, 11)
    I.flush()
    seal(doc, W, H)
    nm = {"duck": "Rubber Duck", "robot": "Toy Robot", "clown": "Clown Head", "bear": "Teddy Bear"}[kind]
    title = f"{nm} Factory With Conveyor Belt, Funny Machines And Tiny Workers, Isometric Production Line, Playful Manufacturing Illustration"
    return doc, _out("toy_factory", f"{nm} Factory", title, [f"{nm} Factory", "Isometric Conveyor Belt", "Tiny Workers Production Line"], f"Plain blocks go in and finished {nm.lower()}s come out on a conveyor belt run by a tiny crew.", ["factory", "conveyor belt", "production line", "toy", nm.lower(), "machines", "manufacturing", "isometric", "tiny people", "industry", "automation", "assembly"], [body, two, acc, tint], bg)


# ---------------------------------------------------------------- the town
#        road, pavement, line, houses, windows, green, water, awnings
TOWN = [("#44507A", "#E9E4F2", "#1B1D3A", ["#FF8A6B", "#FFD166", "#F6EFE0", "#6EC6CA", "#F7A1B5", "#8E7CC3"], "#2E3A66", "#6CC08B", "#6FD3EE", ["#F0465A", "#2F7FD8", "#2FA873"]),
        ("#F2C14E", "#FFF3D6", "#2A1E36", ["#E8553F", "#FFF7E6", "#2F8F9D", "#F59A8B", "#345B8C", "#F9D9A0"], "#23395B", "#3FA66B", "#58C4DD", ["#E8553F", "#345B8C", "#2A1E36"]),
        ("#F59BB6", "#FFE9EF", "#3A1236", ["#7A4FE0", "#FFD84D", "#FF6F91", "#FFFFFF", "#4CC9F0", "#FFA94D"], "#4A1F6B", "#3DBE8B", "#7FE0F5", ["#7A4FE0", "#FF6F91", "#FFB52E"]),
        ("#1E2346", "#3A4274", "#0B0D22", ["#5B4FCF", "#E0567D", "#2E86AB", "#F2A65A", "#454E8C", "#C04CFD"], "#FFE27A", "#2E9E78", "#38BDF8", ["#FF5C8A", "#35D6E8", "#FFC93C"]),
        ("#6FBFB2", "#F4F1DE", "#17323B", ["#F2784B", "#F4F1DE", "#E9C46A", "#3D7EA6", "#D95D6A", "#A7D7C5"], "#264653", "#4DA167", "#8FE1F2", ["#E76F51", "#264653", "#E9C46A"])]


def tiny_city(rng, W, H, pal=None):
    road, pave, ink, walls, win, green, water, awn = _colors(rng, TOWN)
    dark = luminance(road) < 0.06
    doc, k, I, X, Y = _stage(rng, W, H, road, road, ink, 10, 10, 3)
    S = I.s = rng.choice([0.05, 0.057, 0.066])
    I.cx, I.cy = X / 2, Y / 2
    I.lw = 0.00115
    look = ([awn[0], awn[1], "#FFFFFF", "#FFC93C", walls[0]], ink if not dark else "#C9CCF0", None, SKINS)
    B, G = 4.6, 1.6                                                           # a block and the road beside it
    T = B + G
    lit = "#FFE27A"
    pick = rng.choice

    def near(i, j):
        u, v = I.p((i + 0.37) * T, (j + 0.37) * T)
        return -4.4 * S < u < X + 4.4 * S and -4.0 * S < v < Y + 9.5 * S
    cells = [(i, j) for i in range(-16, 17) for j in range(-16, 17) if near(i, j)]
    canal = pick([None, 0, 0, 1, -1])                                         # a waterway in place of one street, and a railway over another
    rail = pick([None, 0, 1, -1, -1])
    line = mix(road, WHITE, 0.75 if not dark else 0.5)
    F = I.face
    q4 = lambda x0, y0, x1, y1, z=0.0: [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    fy = lambda x0, x1, y, z0, z1: [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    fx = lambda x, y0, y1, z0, z1: [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]

    def batch(quads, c):
        """Many flat pieces of one colour as one shape."""
        P = [r if pc.Orientation(r) else r[::-1] for q in quads for r in (k.poly([I.p(*e) for e in q]) or [])]
        if P:
            k.put(_merge(P), c)
    marks = []
    for i, j in cells:                                                        # marks on the roads
        x, y = i * T, j * T
        wet = j == canal
        for q in range(6):
            t = 0.35 + q * 0.7
            if not wet:
                marks.append(q4(x + t, y + B + G / 2 - 0.03, x + t + 0.36, y + B + G / 2 + 0.03))
            marks.append(q4(x + B + G / 2 - 0.03, y + t, x + B + G / 2 + 0.03, y + t + 0.36))
        for q in range(6):
            u = B + 0.14 + q * 0.235
            if not wet:
                marks.append(q4(x + B - 0.55, y + u, x + B - 0.1, y + u + 0.12))
                marks.append(q4(x + 0.1, y + u, x + 0.55, y + u + 0.12))
            marks.append(q4(x + u, y + B - 0.55, x + u + 0.12, y + B - 0.1))
            marks.append(q4(x + u, y + 0.1, x + u + 0.12, y + 0.55))
        if not wet:                                                           # arrows, a manhole
            a, b = x + 2.4, y + B + G * 0.76
            marks += [q4(a, b - 0.02, a + 0.3, b + 0.02), [(a + 0.28, b - 0.09, 0), (a + 0.46, b, 0), (a + 0.28, b + 0.09, 0)]]
    batch(marks, line)
    for i, j in cells:
        if rng.random() < 0.6:
            I.disc((i * T + B + rng.uniform(0.3, 1.2), j * T + rng.uniform(1, 3), 0), 0.09, "z", mix(road, ink, 0.35), lw=0.6)
    if canal is not None:
        y = canal * T + B
        a, b = min(c[0] for c in cells) * T - 9, max(c[0] for c in cells) * T + 14
        F(q4(a, y, b, y + G), mix(pave, ink, 0.35))
        F(q4(a, y + 0.12, b, y + G - 0.12), water, lw=0.8)
        ripple = []
        for _ in range(int((b - a) * 1.6)):
            u, v, L = rng.uniform(a, b), y + rng.uniform(0.3, G - 0.3), rng.uniform(0.15, 0.4)
            ripple.append(q4(u, v, u + L, v + 0.035))
        batch(ripple, mix(water, WHITE, 0.55))
    glass = lambda c: (win if abs(luminance(win) - luminance(c)) > 0.13 else mix(water, WHITE, 0.25)) if not dark else pick([win, win, mix(win, walls[0], 0.55), ink])

    # ------------------------------------------------------------ small things
    def tree(x, y, z, r, c=None):
        c = c or pick([green, green, mix(green, "#FFD84D", 0.25), mix(green, ink, 0.12)])
        pine = rng.random() < 0.22

        def f():
            I.line([(x, y, z), (x, y, z + r * 1.4)], 2.8, mix("#7A4A2B", ink, 0.2))
            if pine:
                _lathe(I, x, y, z + r * 0.7, [(r * 0.95, 0), (0.01, r * 2.6)], c)
            else:
                I.blob([(x, y, z + r * 1.9, r)], c)
        I.add((x - r * 0.7, y - r * 0.7, z, x + r * 0.7, y + r * 0.7, z + r * 2.9), f)

    def lamp(x, y, z=0.1):
        def f():
            I.line([(x, y, z), (x, y, z + 0.95)], 2.2)
            I.line([(x, y, z + 0.95), (x + 0.16, y + 0.16, z + 0.95)], 2.0)
            I.disc((x + 0.16, y + 0.16, z + 0.93), 0.07, "z", lit, lw=0.8)
        I.add((x - 0.02, y - 0.02, z, x + 0.18, y + 0.18, z + 1.0), f)

    def bench(x, y, z=0.1):
        I.add((x, y, z, x + 0.42, y + 0.16, z + 0.2), lambda: [I.box(x, y, z + 0.08, 0.42, 0.15, 0.03, "#B9774A"), I.line([(x + 0.05, y + 0.15, z), (x + 0.05, y + 0.15, z + 0.08)], 1.6), I.line([(x + 0.37, y + 0.15, z), (x + 0.37, y + 0.15, z + 0.08)], 1.6)])

    def person(x, y, z=0.1, pose=None):
        _worker(I, rng, x, y, z, 0.4, look, pose)

    def eye(u, v, r, a=0.6):
        """A cartoon eye flat on the page."""
        k.put(k.ell(u, v, r * 0.72, r), ink)
        k.put(k.ell(u, v, r * 0.72 - I.lw * 1.3, r - I.lw * 1.3), WHITE)
        b = -0.55
        k.put(k.poly([(u + 0.1 * r, v + 0.1 * r)] + [(u + 0.1 * r + 0.42 * r * math.cos(t), v + 0.1 * r + 0.64 * r * math.sin(t)) for t in (b + 0.36 + (TAU - 0.72) * i / 30 for i in range(31))]), ink)

    def tent(x, y, z, r, h0, h1, c1, c2, n=16):
        """A round tent with stripes."""
        def f():
            A = lambda e, a, zz: (x + e * math.cos(a), y + e * math.sin(a), zz)
            for q in range(n):
                a0, a1 = TAU * q / n - PI4, TAU * (q + 1) / n - PI4
                m = (a0 + a1) / 2
                if h0 and math.cos(m - PI4) > 0:
                    F([A(r, a0, z), A(r, a1, z), A(r, a1, z + h0), A(r, a0, z + h0)], mix((c1, c2)[q % 2], ink, 0.12 + 0.1 * (math.cos(m) > math.sin(m))), lw=0.6)
            for q in sorted(range(n), key=lambda q: math.cos(TAU * (q + 0.5) / n - PI4 - PI4)):
                a0, a1 = TAU * q / n - PI4, TAU * (q + 1) / n - PI4
                F([A(r * 1.1, a0, z + h0), A(r * 1.1, a1, z + h0), (x, y, z + h0 + h1)], (c1, c2)[q % 2], lw=0.6)
            I.line([(x, y, z + h0 + h1), (x, y, z + h0 + h1 + 0.3)], 1.8)
            F([(x, y, z + h0 + h1 + 0.3), (x + 0.24, y, z + h0 + h1 + 0.22), (x, y, z + h0 + h1 + 0.14)], c1, lw=0.7)
        I.add((x - r, y - r, z, x + r, y + r, z + h0 + h1), f)

    def pyramid(x, y, z, w, d, h, c):
        t = (x + w / 2, y + d / 2, z + h)
        F([(x, y + d, z), (x + w, y + d, z), t], c)
        F([(x + w, y, z), (x + w, y + d, z), t], mix(c, ink, 0.3))

    def gable(x, y, z, w, d, h, c, wall, along="x", over=0.07):
        """A pitched roof with rows of tiles."""
        if along == "x":
            a = [(x - over, y + d + over, z - 0.05), (x + w + over, y + d + over, z - 0.05), (x + w + over, y + d / 2, z + h), (x - over, y + d / 2, z + h)]
            F([(x + w, y, z), (x + w, y + d, z), (x + w, y + d / 2, z + h)], mix(wall, ink, 0.34))
            F([(x + w + over, y - over, z - 0.05), (x + w + over, y - over, z - 0.0), (x + w + over, y + d / 2, z + h + 0.05), (x + w + over, y + d / 2, z + h)], mix(c, ink, 0.4), lw=0.6)
            F(a, c)
            n = max(2, int(d / 0.28))
            for q in range(1, n):
                t = q / n
                I.line([(x - over, y + d + over - (d / 2 + over) * t, z - 0.05 + (h + 0.05) * t), (x + w + over, y + d + over - (d / 2 + over) * t, z - 0.05 + (h + 0.05) * t)], 0.7, mix(c, ink, 0.32))
        else:
            F([(x, y + d, z), (x + w, y + d, z), (x + w / 2, y + d, z + h)], wall)
            I.disc((x + w / 2, y + d, z + h * 0.4), min(0.1, h * 0.17), "y", win if not dark else lit, lw=0.7)
            F([(x + w + over, y + d + over, z - 0.05), (x + w / 2, y + d + over, z + h), (x + w / 2, y - over, z + h), (x + w + over, y - over, z - 0.05)], mix(c, ink, 0.2))
            n = max(2, int(w / 0.28))
            for q in range(1, n):
                t = q / n
                e = (x + w + over - (w / 2 + over) * t, z - 0.05 + (h + 0.05) * t)
                I.line([(e[0], y + d + over, e[1]), (e[0], y - over, e[1])], 0.7, mix(c, ink, 0.45))
            I.line([(x - over, y + d + over, z - 0.05), (x + w / 2, y + d + over, z + h), (x + w + over, y + d + over, z - 0.05)], 3.6)
            I.line([(x - over, y + d + over, z - 0.05), (x + w / 2, y + d + over, z + h), (x + w + over, y + d + over, z - 0.05)], 2.0, WHITE)

    # ------------------------------------------------------------ fronts
    def picture(on, m, z, r, c):
        """A painting or sign: on(du, dz) gives a point of the wall."""
        t = pick(["eyes", "sun", "heart", "star", "drop", "bolt", "swirl"])
        if t == "eyes":
            for s_ in (-1, 1):
                E = lambda e, f: [on(m + s_ * r * 0.52 + e * r * 0.44 * math.cos(a), z + f * r * 0.62 * math.sin(a)) for a in (TAU * i / 40 for i in range(40))]
                F(E(1, 1), WHITE, lw=1.1)
                c0 = (m + s_ * r * 0.52 + 0.06 * r, z - 0.1 * r)
                F([on(*c0)] + [on(c0[0] + 0.27 * r * math.cos(a), c0[1] + 0.4 * r * math.sin(a)) for a in (0.9 + 0.36 + (TAU - 0.72) * i / 30 for i in range(31))], ink, False)
        elif t == "sun":
            batch([[on(m, z), on(m + r * math.cos(TAU * q / 10), z + r * math.sin(TAU * q / 10)), on(m + r * math.cos(TAU * (q + 0.5) / 10), z + r * math.sin(TAU * (q + 0.5) / 10))] for q in range(10)], awn[2])
            F([on(m + r * 0.5 * math.cos(a), z + r * 0.5 * math.sin(a)) for a in (TAU * i / 30 for i in range(30))], "#FFC93C", lw=0.8)
        elif t == "heart":
            e = r * 0.058
            F([on(m + e * 16 * math.sin(a) ** 3, z + e * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in (TAU * i / 60 for i in range(60))], "#F0465A", lw=0.8)
        elif t == "star":
            F([on(m + r * (1 if i % 2 == 0 else 0.45) * math.sin(math.pi * i / 5), z + r * (1 if i % 2 == 0 else 0.45) * math.cos(math.pi * i / 5)) for i in range(10)], "#FFC93C", lw=0.8)
        elif t == "drop":
            F([on(m + r * 0.8 * math.sin(a) * math.sin(a / 2) ** 1.4, z + r * math.cos(a)) for a in (TAU * i / 40 for i in range(40))], water, lw=0.8)
        elif t == "bolt":
            F([on(m + a * r, z + b * r) for a, b in ((0.15, 1), (-0.6, -0.12), (-0.05, -0.12), (-0.25, -1), (0.6, 0.22), (0.06, 0.22))], "#FFC93C", lw=0.8)
        else:
            I.line([on(m + r * a / 16 * math.cos(a), z + r * a / 16 * math.sin(a)) for a in (i / 4 for i in range(62))], 3.2, pick(awn))

    def front(x, y, z, w, d, h, c, ground):
        """Windows, sills, floors, balconies, a fire escape, ivy or a painting on the two sides that can be seen."""
        rows = max(1, round(h / 0.46))
        rh = h / rows
        t = pick(["one", "one", "two", "band", "arch", "tall"])
        trim = mix(c, WHITE, 0.5) if luminance(c) < 0.6 else mix(c, ink, 0.18)
        blank = "x" if rng.random() < 0.16 and h > 1.1 and d > 0.9 else None
        G_, sill, lines = {}, [], []
        for side, L in (("y", w), ("x", d)):
            if side == blank:
                continue
            on = (lambda a, b: (x + a, y + d, b)) if side == "y" else (lambda a, b: (x + w, y + a, b))
            n = max(1, int(L / {"one": 0.36, "two": 0.42, "band": 0.5, "arch": 0.36, "tall": 0.28}[t]))
            e = L / n
            for r in range(rows):
                z0, z1 = z + rh * (r + 0.26), z + rh * (r + (0.76 if t != "tall" else 0.86))
                for q in range(n):
                    a0, a1 = e * (q + 0.24), e * (q + 0.76)
                    if t == "band":
                        a0, a1 = e * (q + (0.0 if q else 0.2)), e * (q + (1.0 if q < n - 1 else 0.8))
                    if t == "arch":
                        P = [on(a0, z0), on(a1, z0)] + [on((a0 + a1) / 2 + (a1 - a0) / 2 * math.cos(b), z1 - 0.06 + 0.08 * math.sin(b)) for b in (math.pi * i / 6 for i in range(7))]
                    elif t == "two":
                        m = (a0 + a1) / 2
                        G_.setdefault((side, glass(c)), []).append([on(a0, z0), on(m - 0.015, z0), on(m - 0.015, z1), on(a0, z1)])
                        P = [on(m + 0.015, z0), on(a1, z0), on(a1, z1), on(m + 0.015, z1)]
                    else:
                        P = [on(a0, z0), on(a1, z0), on(a1, z1), on(a0, z1)]
                    G_.setdefault((side, glass(c)), []).append(P)
                    if t in ("one", "two", "arch") and rows < 9:
                        sill.append([on(a0 - 0.03, z0 - 0.05), on(a1 + 0.03, z0 - 0.05), on(a1 + 0.03, z0), on(a0 - 0.03, z0)])
                if r and (t in ("band", "tall") or r % 3 == 0):
                    lines.append([on(0, z + rh * r), on(L, z + rh * r)])
        for q in lines:
            I.line(q, 0.8, mix(c, ink, 0.4))
        for (side, col), P in G_.items():
            batch(P, col if side == "y" or dark else mix(col, ink, 0.25))
        batch(sill, trim)
        if blank:                                                             # a painted wall
            r = min(d * 0.36, h * 0.34)
            g = pick([q for q in walls if q != c])
            F(fx(x + w, y + 0.08, y + d - 0.08, z + 0.1, z + h - 0.1), g, lw=0.7)
            for q in range(3):
                F([(x + w, y + 0.08 + (d - 0.16) * i / 20, z + 0.1 + (h - 0.2) * (0.3 - 0.1 * q) + 0.05 * math.sin(i * 0.8 + q)) for i in range(21)] + [(x + w, y + d - 0.08, z + 0.1), (x + w, y + 0.08, z + 0.1)], awn[q], False)
            picture(lambda a, b: (x + w, y + a, b), d / 2, z + h * 0.62, r, c)
        elif rng.random() < 0.3 and rows >= 3 and d > 0.9:                    # a fire escape
            a, b = y + d * 0.3, y + d * 0.75
            for r in range(1, rows):
                zz = z + rh * r + 0.03
                F([(x + w, a, zz), (x + w + 0.13, a, zz), (x + w + 0.13, b, zz), (x + w, b, zz)], mix(ink, c, 0.2), False)
                I.line([(x + w + 0.13, a, zz), (x + w + 0.13, b, zz)], 1.4)
                I.line([(x + w + 0.13, a, zz + 0.13), (x + w + 0.13, b, zz + 0.13)], 0.8)
                p, q = (a, b) if r % 2 else (b, a)
                I.line([(x + w + 0.1, p, zz), (x + w + 0.1, q, zz - rh)], 1.3)
        if t in ("one", "two", "arch") and rows >= 2 and rng.random() < 0.4:  # balconies
            n = max(1, int(w / 0.42))
            e = w / n
            bc = pick([WHITE, trim, awn[0]])
            for r in range(1, rows):
                for q in range(n):
                    if (q + r) % 2 == 0:
                        zz = z + rh * (r + 0.1)
                        I.box(x + e * (q + 0.14), y + d, zz, e * 0.72, 0.13, 0.035, bc, line=False)
                        F(fy(x + e * (q + 0.14), x + e * (q + 0.86), y + d + 0.13, zz, zz + 0.13), bc, lw=0.6)
                        if rng.random() < 0.5:
                            u, v = I.p(x + e * (q + 0.3), y + d + 0.13, zz + 0.16)
                            k.put(k.ell(u, v, 0.09 * S, 0.06 * S), green)
        if rng.random() < 0.22:                                               # ivy
            for _ in range(int(h * 16)):
                a, b = abs(rng.gauss(0, 0.16)) * w, rng.uniform(0, 1) ** 1.3 * h * 0.8
                u, v = I.p(x + min(a, w * 0.95), y + d, z + b)
                k.put(k.ell(u, v, rng.uniform(0.05, 0.1) * S, rng.uniform(0.04, 0.08) * S), (green, mix(green, ink, 0.25), mix(green, WHITE, 0.2))[_ % 3])
        if ground:                                                            # a door with steps
            u = x + w * pick([0.3, 0.5, 0.7])
            F(fy(u - 0.13, u + 0.13, y + d, z, z + 0.4), pick(awn), lw=0.8)
            F(fy(u - 0.17, u + 0.17, y + d + 0.09, z, z + 0.05), WHITE, lw=0.6)
            F([(u - 0.2, y + d, z + 0.47), (u + 0.2, y + d, z + 0.47), (u + 0.2, y + d + 0.14, z + 0.42), (u - 0.2, y + d + 0.14, z + 0.42)], pick(awn), lw=0.7)

    def roof(x, y, z, w, d, c):
        m = min(w, d)
        t = pick(["garden", "garden", "pool", "tank", "vents", "sign", "sign", "heli", "solar", "party", "farm", "glass", "laundry", "aerials"])
        if t == "garden" or (t == "farm" and m < 0.9):
            I.add((x + 0.1, y + 0.1, z, x + w - 0.1, y + d - 0.1, z + 0.05), lambda: I.box(x + 0.1, y + 0.1, z, w - 0.2, d - 0.2, 0.05, green))
            for _ in range(int(w * d * 1.6) + 1):
                tree(x + rng.uniform(0.28, max(0.3, w - 0.28)), y + rng.uniform(0.28, max(0.3, d - 0.28)), z + 0.05, rng.uniform(0.12, 0.2))
        elif t == "farm":
            def beds():
                for q in range(int((d - 0.3) / 0.26)):
                    yy = y + 0.2 + 0.26 * q
                    I.box(x + 0.15, yy, z, w - 0.3, 0.15, 0.06, "#9A6A3E")
                    for e in range(int((w - 0.4) / 0.16)):
                        u, v = I.p(x + 0.25 + 0.16 * e, yy + 0.07, z + 0.1)
                        k.put(k.ell(u, v, 0.055 * S), (green, "#FF6B4A", mix(green, WHITE, 0.3))[q % 3])
            I.add((x + 0.12, y + 0.12, z, x + w - 0.12, y + d - 0.12, z + 0.12), beds)
        elif t == "pool" and m > 0.95:
            def pool():
                F(q4(x + 0.16, y + 0.16, x + w - 0.16, y + d - 0.16, z + 0.02), WHITE)
                F(q4(x + 0.26, y + 0.26, x + w - 0.26, y + d * 0.72, z + 0.02), water, lw=0.7)
                batch([q4(x + 0.4 + 0.3 * q, y + 0.42 + 0.14 * (q % 2), x + 0.6 + 0.3 * q, y + 0.45 + 0.14 * (q % 2), z + 0.02) for q in range(int((w - 0.7) / 0.3))], WHITE)
                for q in range(int((w - 0.4) / 0.26)):                        # towels
                    F(q4(x + 0.24 + 0.26 * q, y + d * 0.76, x + 0.38 + 0.26 * q, y + d * 0.76 + 0.17, z + 0.02), awn[q % 3], lw=0.5)
            I.add((x + 0.16, y + 0.16, z, x + w - 0.16, y + d - 0.16, z + 0.03), pool)
            person(x + w * 0.5, y + d * 0.45, z + 0.04, "up")
        elif t == "tank":
            u, v, r = x + w * 0.45, y + d * 0.45, min(0.36, m * 0.28)
            for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                I.add((u + a * r * 0.6 - 0.03, v + b * r * 0.6 - 0.03, z, u + a * r * 0.6 + 0.03, v + b * r * 0.6 + 0.03, z + 0.38), lambda a=a, b=b: I.line([(u + a * r * 0.6, v + b * r * 0.6, z), (u + a * r * 0.6, v + b * r * 0.6, z + 0.4)], 2.2))

            def tk():
                I.tube((u, v, z + 0.38), r, r * 1.5, "z", "#B9774A")
                for e in (0.3, 1.1):
                    _drape(I, u, v, z + 0.38 + r * e + 0.03, r, lambda a: 0.035, ink, line=False, n=30)
                _lathe(I, u, v, z + 0.38 + r * 1.5, [(r * 1.08, 0), (0.01, r * 0.75)], awn[0])
            I.add((u - r, v - r, z + 0.38, u + r, v + r, z + 0.38 + r * 2.3), tk)
            I.abox(x + w * 0.72, y + d * 0.7, z, 0.2, 0.22, 0.16, mix(pave, ink, 0.15))
        elif t == "sign" and w > 1.0:
            h, yy = min(1.0, w * 0.55), y + d * 0.5
            g = pick([q for q in walls if q != c])

            def sg():
                for q in (0.2, 0.5, 0.8):
                    I.line([(x + w * q, yy, z), (x + w * q, yy, z + 0.22)], 2.4)
                    I.line([(x + w * q, yy - 0.25, z), (x + w * q, yy, z + 0.6)], 1.4)
                I.box(x + 0.08, yy - 0.04, z + 0.22, w - 0.16, 0.08, h, g)
                n = int((w - 0.2) / 0.14)
                for q in range(n):                                            # bulbs round the edge
                    for zz in (z + 0.27, z + 0.17 + h):
                        u, v = I.p(x + 0.15 + q * (w - 0.3) / max(1, n - 1), yy + 0.04, zz)
                        k.put(k.ell(u, v, 0.028 * S), lit if (q % 2 == 0) else WHITE)
                picture(lambda a, b: (x + a, yy + 0.04, b), w / 2, z + 0.22 + h / 2, h * 0.36, g)
            I.add((x + 0.08, yy - 0.04, z, x + w - 0.08, yy + 0.04, z + 0.22 + h), sg)
        elif t == "heli" and m > 1.1:
            u, v = x + w / 2, y + d / 2
            I.add((x + 0.1, y + 0.1, z, x + w - 0.1, y + d - 0.1, z + 0.01), lambda: [I.disc((u, v, z + 0.005), m * 0.42, "z", mix(ink, road, 0.4), lw=0.7), I.disc((u, v, z + 0.006), m * 0.35, "z", "#FFC93C", False), I.disc((u, v, z + 0.007), m * 0.3, "z", mix(ink, road, 0.4), False), batch([q4(u - m * 0.13, v - m * 0.15, u - m * 0.08, v + m * 0.15, z + 0.01), q4(u + m * 0.08, v - m * 0.15, u + m * 0.13, v + m * 0.15, z + 0.01), q4(u - m * 0.13, v - m * 0.025, u + m * 0.13, v + m * 0.025, z + 0.01)], WHITE)])
        elif t == "solar":
            for q in range(max(1, int((d - 0.2) / 0.44))):
                yy = y + 0.34 + q * 0.44
                if yy + 0.12 < y + d:
                    I.add((x + 0.12, yy - 0.2, z, x + w - 0.12, yy + 0.12, z + 0.22), lambda yy=yy: [F([(x + 0.14, yy + 0.1, z + 0.03), (x + w - 0.14, yy + 0.1, z + 0.03), (x + w - 0.14, yy - 0.16, z + 0.2), (x + 0.14, yy - 0.16, z + 0.2)], "#2F5FA8", lw=0.8)] + [I.line([(x + 0.14 + (w - 0.28) * e / 5, yy + 0.1, z + 0.03), (x + 0.14 + (w - 0.28) * e / 5, yy - 0.16, z + 0.2)], 0.7, WHITE) for e in range(1, 5)])
        elif t == "party":
            tent(x + w * 0.35, y + d * 0.35, z + 0.3, 0.26, 0, 0.2, awn[0], WHITE, 10)
            if m > 1:
                tent(x + w * 0.68, y + d * 0.62, z + 0.3, 0.26, 0, 0.2, awn[1], WHITE, 10)
            for a, b in ((0.6, 0.25), (0.25, 0.75), (0.85, 0.85)):
                person(x + w * a, y + d * b, z, pick(["up", "stand"]))
        elif t == "glass" and m > 0.8:                                        # a glasshouse
            def gh():
                a, b, e, f = x + 0.18, y + 0.18, w - 0.36, d - 0.36
                gl = mix(water, WHITE, 0.4)
                I.box(a, b, z, e, f, 0.3, gl)
                for q in range(5):
                    u, v = I.p(a + e * (q + 0.5) / 5, b + f, z + 0.1)
                    k.put(k.ell(u, v, 0.08 * S, 0.07 * S), green)
                gable(a, b, z + 0.3, e, f, 0.28, mix(gl, WHITE, 0.3), gl, "x", 0.02)
            I.add((x + 0.18, y + 0.18, z, x + w - 0.18, y + d - 0.18, z + 0.6), gh)
        elif t == "laundry":
            def wash():
                I.line([(x + 0.15, y + d * 0.5, z), (x + 0.15, y + d * 0.5, z + 0.5)], 2.0)
                I.line([(x + w - 0.15, y + d * 0.5, z), (x + w - 0.15, y + d * 0.5, z + 0.5)], 2.0)
                I.line([(x + 0.15 + (w - 0.3) * i / 10, y + d * 0.5, z + 0.48 - 0.07 * math.sin(math.pi * i / 10)) for i in range(11)], 1.0)
                n = int((w - 0.4) / 0.2)
                for q in range(n):
                    a = x + 0.22 + 0.2 * q
                    F(fy(a, a + 0.15, y + d * 0.5, z + 0.2 - 0.05 * (q % 2), z + 0.44), (awn + [WHITE, "#FFC93C"])[q % 5], lw=0.6)
            I.add((x + 0.15, y + d * 0.5 - 0.02, z, x + w - 0.15, y + d * 0.5 + 0.02, z + 0.5), wash)
            I.abox(x + w * 0.6, y + d * 0.15, z, 0.24, 0.24, 0.22, mix(pave, ink, 0.15))
        elif t == "aerials":
            for q in range(3):
                u, v, h = x + w * (0.25 + 0.25 * q), y + d * (0.3 + 0.2 * (q % 2)), 0.5 + 0.3 * (q % 2)
                I.add((u - 0.02, v - 0.02, z, u + 0.02, v + 0.02, z + h), lambda u=u, v=v, h=h: [I.line([(u, v, z), (u, v, z + h)], 1.6)] + [I.line([(u - 0.14 + 0.03 * e, v, z + h * (0.65 + 0.14 * e)), (u + 0.14 - 0.03 * e, v, z + h * (0.65 + 0.14 * e))], 1.2) for e in range(3)])
            u, v = x + w * 0.7, y + d * 0.72
            I.add((u - 0.16, v - 0.16, z, u + 0.16, v + 0.16, z + 0.36), lambda: [I.line([(u, v, z), (u, v, z + 0.2)], 2.2), I.disc((u, v, z + 0.24), 0.17, "y", WHITE), I.disc((u, v + 0.01, z + 0.24), 0.05, "y", awn[0], False)])
        else:
            for q in range(3):
                I.abox(x + w * (0.12 + 0.28 * q), y + d * 0.2, z, 0.24, 0.26, 0.18 + 0.07 * (q % 2), mix(pave, ink, 0.15))
            I.add((x + w * 0.35 - 0.13, y + d * 0.66 - 0.13, z, x + w * 0.35 + 0.13, y + d * 0.66 + 0.13, z + 0.12), lambda: [I.box(x + w * 0.35 - 0.13, y + d * 0.66 - 0.13, z, 0.26, 0.26, 0.12, mix(pave, ink, 0.1)), I.disc((x + w * 0.35, y + d * 0.66, z + 0.121), 0.1, "z", ink, False)])
            I.atube((x + w * 0.72, y + d * 0.68, z), 0.09, 0.42, "z", awn[1], cap=ink)

    def shop(x, y, z, w, d, h0, c0):
        a, a2 = pick(awn), WHITE

        def sf():
            I.box(x, y, z, w, d, h0, c0)
            gl = win if not dark else lit
            goods = awn + ["#FFC93C", "#FF8FC0"]
            for x0, x1 in ((0.08, 0.56), (0.62, 0.94)):
                if x1 - x0 > 0.35:                                            # a window with goods
                    F(fy(x + w * x0, x + w * x1, y + d, z + 0.1, z + 0.44), gl, lw=0.7)
                    n = max(2, int(w * (x1 - x0) / 0.15))
                    for q in range(n):
                        u = x + w * x0 + 0.03 + q * (w * (x1 - x0) - 0.04) / n
                        F(fy(u, u + 0.09, y + d, z + 0.1, z + 0.1 + (0.08, 0.14, 0.1)[q % 3]), goods[q % 5], False)
                else:                                                         # the door
                    F(fy(x + w * 0.68, x + w * 0.88, y + d, z, z + 0.44), mix(c0, ink, 0.45), lw=0.7)
                    F(fy(x + w * 0.71, x + w * 0.85, y + d, z + 0.1, z + 0.4), gl, lw=0.5)
            n = max(1, int(d / 0.6))
            for q in range(n):
                F(fx(x + w, y + d * (q + 0.12) / n, y + d * (q + 0.88) / n, z + 0.1, z + 0.46), mix(gl, ink, 0.2), lw=0.7)
        I.add((x, y, z, x + w, y + d, z + h0), sf)

        def aw():
            n = max(4, int(w / 0.16))
            r = pick([True, False])
            for q in range(n):
                u0, u1 = x + w * q / n, x + w * (q + 1) / n
                c = (a, a2)[q % 2]
                F([(u0, y + d, z + h0 - 0.03), (u1, y + d, z + h0 - 0.03), (u1, y + d + 0.26, z + h0 - 0.18), (u0, y + d + 0.26, z + h0 - 0.18)], c, lw=0.55)
                yy, zz = y + d + 0.26, z + h0 - 0.18
                if r:
                    F([(u0, yy, zz)] + [((u0 + u1) / 2 - (u1 - u0) / 2 * math.cos(b), yy, zz - 0.03 - 0.05 * math.sin(b)) for b in (math.pi * i / 6 for i in range(7))] + [(u1, yy, zz)], mix(c, ink, 0.1), lw=0.5)
                else:
                    F(fy(u0, u1, yy, zz - 0.07, zz), mix(c, ink, 0.1), lw=0.5)
        I.add((x, y + d, z + h0 - 0.27, x + w, y + d + 0.26, z + h0 - 0.03), aw)
        if rng.random() < 0.6:                                                # a cafe table or crates outside
            u, v = x + w * 0.25, y + d + 0.42
            if rng.random() < 0.5:
                I.add((u - 0.1, v - 0.1, z, u + 0.1, v + 0.1, z + 0.2), lambda: [I.line([(u, v, z), (u, v, z + 0.18)], 1.8), I.disc((u, v, z + 0.19), 0.12, "z", WHITE, lw=0.7), I.disc((u, v, z + 0.195), 0.03, "z", awn[0], False)])
                person(u + 0.22, v, z, "stand")
            else:
                for q in range(2):
                    I.add((u + 0.26 * q, v - 0.1, z, u + 0.26 * q + 0.22, v + 0.08, z + 0.14), lambda q=q: [I.box(u + 0.26 * q, v - 0.1, z, 0.22, 0.18, 0.1, "#B9774A")] + [k.put(k.ell(*I.p(u + 0.26 * q + 0.05 + 0.06 * e, v - 0.01, z + 0.13), 0.035 * S), ("#F0465A", "#FFA94D")[q]) for e in range(3)])

    def house(x, y, w, d, big, z=0.1):
        c = pick(walls)
        h = rng.uniform(1.3, 2.5) if not big else rng.uniform(2.6, 5.0)
        is_shop = rng.random() < 0.62
        if is_shop:
            shop(x, y, z, w, d, 0.62, pick([q for q in walls if q != c]))
            z += 0.62
        kind = pick(["flat", "flat", "step", "gable", "tower", "round"]) if h < 2.6 else pick(["flat", "step", "step", "spire", "crown"])
        n = {"step": 2, "spire": 2, "crown": 3}.get(kind, 1)
        cut = {1: (1,), 2: (0.62, 0.38), 3: (0.5, 0.3, 0.2)}[n]
        for q in range(n):
            hh = max(0.45, h * cut[q])

            def f(x=x, y=y, z=z, w=w, d=d, hh=hh, c=c, g=q == 0 and not is_shop):
                I.box(x, y, z, w, d, hh, c)
                front(x, y, z, w, d, hh, c, g)
                e = min(0.08, w * 0.08)                                       # a rim round the roof and a moulding under it
                F(q4(x + e, y + e, x + w - e, y + d - e, z + hh), mix(c, WHITE, 0.12) if not dark else mix(c, ink, 0.2), lw=0.6)
                I.line([(x, y + d, z + hh - 0.08), (x + w, y + d, z + hh - 0.08), (x + w, y, z + hh - 0.08)], 0.9, mix(c, ink, 0.45))
            I.add((x, y, z, x + w, y + d, z + hh), f)
            if q == 0 and rng.random() < 0.3 and hh > 1.1:                    # an upright sign on the corner
                g, zz = pick(awn), z + hh * 0.3
                I.add((x + w * 0.04, y + d, zz, x + w * 0.04 + 0.05, y + d + 0.24, zz + hh * 0.55), lambda x=x, y=y, w=w, d=d, zz=zz, hh=hh, g=g: [I.box(x + w * 0.04, y + d, zz, 0.05, 0.24, hh * 0.55, g)] + [I.disc((x + w * 0.04 + 0.051, y + d + 0.12, zz + hh * 0.55 * (e + 0.5) / 4), 0.07, "x", (WHITE, lit)[e % 2], False) for e in range(4)])
            z += hh
            if q < n - 1:
                x, y, w, d = x + w * 0.13, y + d * 0.13, w * 0.74, d * 0.74
        rc = pick([q for q in awn + walls[:2] if q != c])
        if kind == "gable":
            h1 = min(w, d) * 0.5
            I.add((x, y, z, x + w, y + d, z + h1), lambda: gable(x, y, z, w, d, h1, rc, c, "x"))
            u, v = x + w * 0.25, y + d * 0.3
            I.add((u, v, z + h1 * 0.5, u + 0.16, v + 0.16, z + h1 + 0.3), lambda: [I.box(u, v, z + h1 * 0.4, 0.16, 0.16, h1 * 0.6 + 0.25, mix(c, ink, 0.25)), F(q4(u + 0.03, v + 0.03, u + 0.13, v + 0.13, z + h1 + 0.25), ink, False)])
        elif kind == "tower":                                                 # a pointed turret on the corner
            r = min(w, d) * 0.24
            u, v = x + w - r, y + d - r
            I.add((u - r, v - r, z, u + r, v + r, z + 1.0 + r * 2), lambda: [I.tube((u, v, z), r, 0.5, "z", c), _drape(I, u, v, z + 0.38, r, lambda a: 0.2 if math.sin(9 * a) > 0 else 0.0, win if not dark else lit, line=False, n=60), _lathe(I, u, v, z + 0.5, [(r * 1.2, 0), (0.01, r * 2.2)], rc)])
            I.abox(x + w * 0.12, y + d * 0.15, z, 0.24, 0.26, 0.2, mix(pave, ink, 0.15))
        elif kind == "round":
            r = min(w, d) * 0.4
            I.add((x + w / 2 - r, y + d / 2 - r, z, x + w / 2 + r, y + d / 2 + r, z + 0.3 + r), lambda: [I.tube((x + w / 2, y + d / 2, z), r, 0.22, "z", WHITE), _lathe(I, x + w / 2, y + d / 2, z + 0.22, [(r * 0.98, 0), (r * 0.9, r * 0.45), (r * 0.55, r * 0.85), (0.02, r)], rc)])
        elif kind == "spire":
            I.add((x, y, z, x + w, y + d, z + w * 1.2), lambda: [pyramid(x, y, z, w, d, w * 1.1, rc), I.line([(x + w / 2, y + d / 2, z + w * 1.1), (x + w / 2, y + d / 2, z + w * 1.1 + 0.45)], 2.0)])
        elif kind == "crown":
            I.add((x, y, z, x + w, y + d, z + 0.9), lambda: [_lathe(I, x + w / 2, y + d / 2, z, [(w * 0.42, 0), (w * 0.4, 0.18), (0.06, 0.4)], rc), I.line([(x + w / 2, y + d / 2, z + 0.4), (x + w / 2, y + d / 2, z + 1.0)], 2.2), k.put(k.ell(*I.p(x + w / 2, y + d / 2, z + 1.02), 0.05 * S), "#F0465A")])
        else:
            roof(x, y, z, w, d, c)

    # ------------------------------------------------------------ blocks of another kind
    def lawn(x, y, c=None, m=0.18):
        I.abox(x + m, y + m, 0.1, B - 2 * m, B - 2 * m, 0.04, c or green)

    def park(x, y):
        lawn(x, y)
        cx, cy = x + B / 2, y + B / 2
        P = [(cx + (1.15 + 0.16 * math.sin(3 * t)) * math.cos(t), cy + (0.85 + 0.13 * math.cos(2 * t)) * math.sin(t)) for t in (TAU * i / 70 for i in range(70))]
        W2 = lambda e: [(cx + (a - cx) * e, cy + (b - cy) * e, 0.141) for a, b in P]

        def pond():
            F(W2(1.42), "#F2DDA8", False)
            F(W2(1.24), green, False)
            F(W2(1.0), water)
            batch([q4(cx - 0.6 + 0.5 * q, cy - 0.2 + 0.25 * (q % 2), cx - 0.3 + 0.5 * q, cy - 0.17 + 0.25 * (q % 2), 0.142) for q in range(3)], WHITE)
            for a, b in ((-0.45, 0.3), (0.55, -0.25)):
                I.disc((cx + a, cy + b, 0.142), 0.13, "z", mix(green, WHITE, 0.2), lw=0.6)
            for a, b in ((0.1, 0.35), (-0.2, -0.35)):
                I.blob([(cx + a, cy + b, 0.19, 0.06), (cx + a + 0.08, cy + b + 0.03, 0.26, 0.035)], WHITE)
        I.add((x + 0.4, y + 0.4, 0.14, x + B - 0.4, y + B - 0.4, 0.145), pond)
        for q in range(17):
            t = TAU * q / 17 + 0.2
            tree(cx + rng.uniform(1.78, 2.02) * math.cos(t) * 1.0, cy + rng.uniform(1.72, 2.0) * math.sin(t), 0.14, rng.uniform(0.18, 0.28))
        for a, b in ((1.62, 0.3), (0.2, 1.4), (-1.5, 0.5)):
            person(cx + a, cy + b, 0.145)
        bench(cx + 0.9, cy + 1.15, 0.145)

    def court(x, y):
        c = pick(awn)
        I.abox(x + 0.25, y + 0.55, 0.1, B - 0.5, B - 1.1, 0.03, mix(c, ink, 0.2))

        def marks_():
            F(q4(x + 0.5, y + 0.8, x + B - 0.5, y + B - 0.8, 0.131), c, False)
            Q = [(x + a, y + b, 0.132) for a, b in ((0.5, 0.8), (B - 0.5, 0.8), (B - 0.5, B - 0.8), (0.5, B - 0.8), (0.5, 0.8))]
            I.line(Q, 1.8, WHITE)
            I.line([(x + B / 2, y + 0.8, 0.132), (x + B / 2, y + B - 0.8, 0.132)], 1.8, WHITE)
            I.line([(x + B / 2 + 0.5 * math.cos(t), y + B / 2 + 0.5 * math.sin(t), 0.132) for t in (TAU * i / 40 for i in range(41))], 1.8, WHITE)
            for s_, u in ((1, x + 0.5), (-1, x + B - 0.5)):
                I.line([(u + s_ * 0.75 * math.cos(t), y + B / 2 + 0.75 * math.sin(t), 0.132) for t in (-math.pi / 2 + math.pi * i / 24 for i in range(25))], 1.8, WHITE)
        I.add((x + 0.4, y + 0.6, 0.13, x + B - 0.4, y + B - 0.6, 0.135), marks_)
        for u in (x + 0.42, x + B - 0.42):
            I.add((u - 0.03, y + B / 2 - 0.25, 0.13, u + 0.03, y + B / 2 + 0.25, 1.15), lambda u=u: [I.line([(u, y + B / 2, 0.13), (u, y + B / 2, 0.9)], 2.4), F(fx(u, y + B / 2 - 0.25, y + B / 2 + 0.25, 0.75, 1.1), WHITE), F(fx(u, y + B / 2 - 0.09, y + B / 2 + 0.09, 0.8, 0.93), awn[0], lw=0.6)])
        for _ in range(6):
            person(x + rng.uniform(0.9, B - 0.9), y + rng.uniform(1.1, B - 1.1), 0.135)
        for q in range(5):                                                    # a stand with an audience
            person(x + 0.6 + 0.8 * q, y + 0.36, 0.1, "up")
        for q in range(4):
            tree(x + 0.6 + 1.1 * q, y + B - 0.25, 0.1, 0.18)

    def market(x, y):
        F_ = [(0.35, 0.45), (1.75, 0.45), (3.15, 0.45), (0.35, 2.05), (1.75, 2.05), (3.15, 2.05), (0.35, 3.5), (3.15, 3.5)]
        for q, (a, b) in enumerate(F_):
            u, v, c = x + a, y + b, (awn + walls[:2])[q % 5]

            def stall(u=u, v=v, c=c, q=q):
                I.box(u, v + 0.12, 0.1, 1.05, 0.42, 0.22, "#B9774A")
                for e in range(7):
                    for f in range(2):
                        a_, b_ = I.p(u + 0.1 + 0.14 * e, v + 0.24 + 0.16 * f, 0.36)
                        k.put(k.ell(a_, b_, 0.05 * S), ("#F0465A", "#FFA94D", green, "#FFD84D", "#8E5CD9")[(q + e // 2) % 5])
                for a_, b_ in ((0.03, 0.0), (1.02, 0.0), (0.03, 0.62), (1.02, 0.62)):
                    I.line([(u + a_, v + b_, 0.1), (u + a_, v + b_, 0.72)], 1.7)
                n = 7
                for e in range(n):
                    p0, p1 = u + 1.05 * e / n, u + 1.05 * (e + 1) / n
                    F([(p0, v + 0.32, 0.95), (p1, v + 0.32, 0.95), (p1, v + 0.72, 0.7), (p0, v + 0.72, 0.7)], (c, WHITE)[e % 2], lw=0.55)
                F([(u + 1.05, v - 0.06, 0.7), (u + 1.05, v + 0.72, 0.7), (u + 1.05, v + 0.32, 0.95)], mix(c, ink, 0.3), lw=0.7)
            I.add((u, v, 0.1, u + 1.05, v + 0.72, 0.95), stall)
        cx, cy = x + 2.28, y + 3.55
        I.add((cx - 0.5, cy - 0.5, 0.1, cx + 0.5, cy + 0.5, 1.0), lambda: [I.tube((cx, cy, 0.1), 0.5, 0.16, "z", WHITE), I.disc((cx, cy, 0.261), 0.42, "z", water, lw=0.6), I.tube((cx, cy, 0.26), 0.08, 0.32, "z", WHITE), I.tube((cx, cy, 0.58), 0.22, 0.06, "z", WHITE, cap=water), _lathe(I, cx, cy, 0.64, [(0.03, 0), (0.07, 0.12), (0.02, 0.32)], mix(water, WHITE, 0.6))])
        for _ in range(13):
            person(x + rng.uniform(0.3, B - 0.3), y + pick([1.45, 1.6, 3.05, 3.2, 4.35]), 0.1)

    def church(x, y):
        lawn(x, y)
        c, rc = pick([walls[2], walls[0], WHITE]), pick(awn)
        u, v, w, d = x + 1.5, y + 0.9, 1.5, 2.6

        def nave():
            I.box(u, v, 0.14, w, d, 1.25, c)
            for q in range(4):
                a, b = v + 0.28 + 0.62 * q, 0.42
                F([(u + w, a, b), (u + w, a + 0.26, b)] + [(u + w, a + 0.13 + 0.13 * math.cos(t), b + 0.45 + 0.2 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))], (awn + ["#FFC93C"])[q % 4], lw=0.8)
            F([(u + w * 0.35, v + d, 0.14), (u + w * 0.65, v + d, 0.14)] + [(u + w * 0.5 + w * 0.15 * math.cos(t), v + d, 0.6 + 0.24 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))], "#7A4A2B", lw=0.8)
            gable(u, v, 1.39, w, d, 0.95, rc, c, "y")
            for r, cc in ((0.24, WHITE), (0.18, "#FFC93C"), (0.09, awn[0])):
                I.disc((u + w / 2, v + d + 0.001, 1.72), r, "y", cc, lw=0.7)
        I.add((u, v, 0.14, u + w, v + d, 2.4), nave)
        a, b = x + 0.62, y + 1.2

        def tower():
            I.box(a, b, 0.14, 0.8, 0.8, 2.7, c)
            for F2 in (fy(a + 0.25, a + 0.55, b + 0.8, 2.05, 2.55), fx(a + 0.8, b + 0.25, b + 0.55, 2.05, 2.55)):
                F(F2, ink if not dark else lit, lw=0.7)
            I.disc((a + 0.4, b + 0.8, 1.55), 0.24, "y", WHITE)
            I.line([(a + 0.4, b + 0.8, 1.55), (a + 0.4, b + 0.8, 1.74)], 1.6)
            I.line([(a + 0.4, b + 0.8, 1.55), (a + 0.52, b + 0.8, 1.5)], 1.6)
            pyramid(a - 0.06, b - 0.06, 2.84, 0.92, 0.92, 1.5, rc)
        I.add((a, b, 0.14, a + 0.8, b + 0.8, 4.4), tower)
        for q in range(9):
            tree(x + pick([0.45, 3.6, 3.95]) + rng.uniform(-0.1, 0.1), y + 0.5 + 0.44 * q, 0.14, rng.uniform(0.17, 0.26))
        for a_, b_ in ((2.1, 3.9), (2.5, 4.1), (1.2, 3.6)):
            person(x + a_, y + b_, 0.14)

    def fair(x, y):
        lawn(x, y, mix(green, "#FFE27A", 0.4))
        cx, cy, r = x + 1.75, y + 0.95, 1.5
        zc = 0.14 + r + 0.35
        cs = awn + ["#FFC93C", walls[0]]

        def wheel():
            for s_ in (-1, 1):
                I.line([(cx + s_ * 0.75, cy - 0.12, 0.14), (cx, cy - 0.12, zc)], 3.4)
            for e in (1.0, 0.9):
                I.line([(cx + r * e * math.cos(t), cy, zc + r * e * math.sin(t)) for t in (TAU * i / 60 for i in range(61))], 3.0)
                I.line([(cx + r * e * math.cos(t), cy, zc + r * e * math.sin(t)) for t in (TAU * i / 60 for i in range(61))], 1.5, awn[0])
            for q in range(12):
                t = TAU * q / 12
                I.line([(cx, cy, zc), (cx + r * math.cos(t), cy, zc + r * math.sin(t))], 1.3, mix(ink, WHITE, 0.25))
            for s_ in (-1, 1):
                I.line([(cx + s_ * 0.75, cy + 0.12, 0.14), (cx, cy + 0.12, zc)], 3.4)
                I.line([(cx + s_ * 0.75, cy + 0.12, 0.14), (cx, cy + 0.12, zc)], 1.9, WHITE)
            I.disc((cx, cy + 0.13, zc), 0.16, "y", "#FFC93C")
            for q in range(12):
                t = TAU * q / 12
                a, b = cx + r * math.cos(t), zc + r * math.sin(t)
                F([(a - 0.17, cy + 0.02, b - 0.05), (a + 0.17, cy + 0.02, b - 0.05)] + [(a + 0.17 * math.cos(e), cy + 0.02, b - 0.12 - 0.17 * math.sin(e)) for e in (math.pi * i / 10 for i in range(11))], cs[q % 5], lw=0.8)
                F([(a - 0.2, cy + 0.02, b + 0.08), (a + 0.2, cy + 0.02, b + 0.08), (a, cy + 0.02, b + 0.2)], WHITE, lw=0.7)
        I.add((cx - r, cy - 0.15, 0.14, cx + r, cy + 0.15, zc + r + 0.1), wheel)
        tent(x + 1.2, y + 3.2, 0.14, 0.85, 0.6, 0.75, awn[0], WHITE)
        tent(x + 3.45, y + 2.6, 0.14, 0.55, 0.45, 0.5, awn[1], "#FFC93C", 12)
        for q in range(2):
            u, v = x + 2.5 + 0.9 * q, y + 3.75
            I.add((u, v, 0.14, u + 0.7, v + 0.45, 0.75), lambda u=u, v=v, q=q: [I.box(u, v, 0.14, 0.7, 0.45, 0.42, walls[q]), F(fy(u + 0.08, u + 0.62, v + 0.45, 0.3, 0.5), lit, lw=0.6)] + [F([(u + 0.7 * e / 5, v, 0.75), (u + 0.7 * (e + 1) / 5, v, 0.75), (u + 0.7 * (e + 1) / 5, v + 0.58, 0.56), (u + 0.7 * e / 5, v + 0.58, 0.56)], (awn[2], WHITE)[e % 2], lw=0.5) for e in range(5)])
        for _ in range(12):
            person(x + rng.uniform(0.4, B - 0.4), y + pick([1.7, 1.9, 2.1, 4.35]), 0.14, pick(["up", "walk", "stand", "point"]))

    def site(x, y):
        lawn(x, y, "#D8A566")
        u, v, w, d = x + 0.7, y + 0.7, 2.0, 2.0
        n = rng.randint(3, 4)
        for r in range(n):
            z = 0.14 + 0.72 * r
            I.abox(u, v, z, w, d, 0.09, mix(pave, ink, 0.12))
            if r < n - 1 or rng.random() < 0.7:
                for a in (0.05, 0.95, 1.85):
                    for b in (0.05, 0.95, 1.85):
                        I.abox(u + a, v + b, z + 0.09, 0.1, 0.1, 0.63 if r < n - 1 else 0.35, mix(pave, ink, 0.25))
            person(u + rng.uniform(0.4, 1.6), v + 1.55, z + 0.09)
        cx, cy, hh = x + 3.5, y + 1.0, 4.4

        def mast():
            for a, b in ((-0.1, 0.1), (0.1, 0.1), (0.1, -0.1)):
                I.line([(cx + a, cy + b, 0.14), (cx + a, cy + b, hh)], 2.4)
                I.line([(cx + a, cy + b, 0.14), (cx + a, cy + b, hh)], 1.2, "#FFC93C")
            for q in range(14):
                z = 0.14 + (hh - 0.14) * q / 14
                z2 = z + (hh - 0.14) / 14
                I.line([(cx - 0.1, cy + 0.1, z), (cx + 0.1, cy + 0.1, z2)], 1.0, "#C98A12")
                I.line([(cx + 0.1, cy + 0.1, z), (cx + 0.1, cy - 0.1, z2)], 1.0, "#C98A12")
        I.add((cx - 0.12, cy - 0.12, 0.14, cx + 0.12, cy + 0.12, hh), mast)

        def jib():
            I.box(cx - 0.14, cy - 0.14, hh, 0.28, 0.28, 0.3, "#FFC93C")
            for z in (hh + 0.3, hh + 0.5):
                I.line([(cx, cy, z), (cx, cy + 3.0, hh + 0.3)], 2.4)
                I.line([(cx, cy, z), (cx, cy + 3.0, hh + 0.3)], 1.2, "#FFC93C")
            I.line([(cx, cy, hh + 0.3), (cx, cy - 1.1, hh + 0.3)], 2.6)
            I.box(cx - 0.12, cy - 1.2, hh + 0.05, 0.24, 0.3, 0.25, mix(pave, ink, 0.3))
            I.line([(cx, cy + 2.2, hh + 0.33), (cx, cy + 2.2, hh - 1.0)], 1.2)
            I.box(cx - 0.3, cy + 2.05, hh - 1.2, 0.6, 0.3, 0.16, awn[0])
        I.add((cx - 0.3, cy - 1.2, hh, cx + 0.3, cy + 3.0, hh + 0.55), jib)
        for q in range(3):
            I.abox(x + 0.6 + 0.5 * q, y + 3.4, 0.14, 0.42, 0.6, 0.12 + 0.1 * (q % 2), ("#C8553D", "#D9A066", mix(pave, ink, 0.2))[q])
        a, b = x + 2.7, y + 3.3

        def digger():
            I.box(a, b, 0.14, 0.75, 0.5, 0.14, ink)
            I.box(a + 0.05, b + 0.05, 0.28, 0.6, 0.4, 0.2, "#FFC93C")
            I.box(a + 0.08, b + 0.1, 0.48, 0.28, 0.3, 0.26, win if not dark else lit, top="#FFC93C")
            I.line([(a + 0.6, b + 0.3, 0.45), (a + 1.0, b + 0.35, 0.95), (a + 1.25, b + 0.4, 0.4)], 4.4)
            I.line([(a + 0.6, b + 0.3, 0.45), (a + 1.0, b + 0.35, 0.95), (a + 1.25, b + 0.4, 0.4)], 2.6, "#FFC93C")
        I.add((a, b, 0.14, a + 1.3, b + 0.5, 0.95), digger)
        for q in range(9):                                                    # a striped fence
            I.add((x + 0.25 + 0.46 * q, y + B - 0.24, 0.1, x + 0.68 + 0.46 * q, y + B - 0.2, 0.42), lambda q=q: F(fy(x + 0.25 + 0.46 * q, x + 0.68 + 0.46 * q, y + B - 0.2, 0.14, 0.42), ("#F0465A", WHITE)[q % 2], lw=0.7))
        for _ in range(4):
            _worker(I, rng, x + rng.uniform(0.6, 4.0), y + pick([3.0, 4.2]), 0.14, 0.4, (look[0], look[1], "#FFC93C", SKINS))

    def car(u, v, along, kind=None, z=0.0):
        kind = kind or pick(["car"] * 7 + ["bus", "van", "truck", "taxi", "bike"])
        c = "#FFC93C" if kind == "taxi" else pick(awn + ["#FFFFFF", "#FFC93C", walls[0]])
        L, w_, h = {"bus": (1.75, 0.46, 0.6), "van": (1.05, 0.44, 0.5), "truck": (1.5, 0.46, 0.56), "bike": (0.42, 0.12, 0.3)}.get(kind, (0.92, 0.42, 0.2))
        gl = win if not dark else "#BFD4FF"
        sz = (L, w_) if along == "x" else (w_, L)

        def P(a0, a1, z0, z1):                                                # a piece of the long side
            return fy(u + a0, u + a1, v + w_, z0, z1) if along == "x" else fx(u + w_, v + a0, v + a1, z0, z1)

        def E(b0, b1, z0, z1):                                                # and of the end in front
            return fx(u + L, v + b0, v + b1, z0, z1) if along == "x" else fy(u + b0, u + b1, v + L, z0, z1)

        def f():
            if kind == "bike":
                for e in (0.08, 0.34):
                    I.disc((u + e, v + 0.06, z + 0.09) if along == "x" else (u + 0.06, v + e, z + 0.09), 0.09, "y" if along == "x" else "x", mix(road, WHITE, 0.4), lw=1.2)
                a, b = I.p(u + (0.2 if along == "x" else 0.06), v + (0.06 if along == "x" else 0.2), z + 0.3)
                k.put(k.ell(a, b, 0.09 * S, 0.13 * S), ink)
                k.put(k.ell(a, b, 0.075 * S, 0.115 * S), c)
                k.put(k.ell(a, b - 0.17 * S, 0.055 * S), ink)
                k.put(k.ell(a, b - 0.17 * S, 0.042 * S), pick(SKINS))
                return
            for e in (0.2, 0.8):
                I.disc((u + L * e, v + w_, z + 0.09) if along == "x" else (u + w_, v + L * e, z + 0.09), 0.1, "y" if along == "x" else "x", ink, False)
            if kind == "truck":
                a = L * 0.68
                q = (a, w_) if along == "x" else (w_, a)
                I.box(u, v, z + 0.1, q[0], q[1], h, c)
                F(P(0.1, a - 0.1, z + 0.32, z + 0.42), WHITE, False)
                o = (u + a + 0.02, v) if along == "x" else (u, v + a + 0.02)
                q = (L - a - 0.02, w_) if along == "x" else (w_, L - a - 0.02)
                I.box(o[0], o[1], z + 0.08, q[0], q[1], 0.4, WHITE)
                F(E(0.05, w_ - 0.05, z + 0.26, z + 0.44), gl, lw=0.5)
                F(P(a + 0.1, L - 0.08, z + 0.26, z + 0.44), gl, lw=0.5)
                return
            I.box(u, v, z + 0.08, sz[0], sz[1], h, c)
            if kind in ("bus", "van"):
                n = 6 if kind == "bus" else 3
                batch([P(0.08 + (L - 0.16) * (e + 0.08) / n, 0.08 + (L - 0.16) * (e + 0.92) / n, z + 0.36, z + 0.36 + h * 0.36) for e in range(n)], gl)
                F(E(0.06, w_ - 0.06, z + 0.34, z + 0.36 + h * 0.36), gl, lw=0.5)
                F(P(0.04, L - 0.04, z + 0.2, z + 0.26), WHITE, False)
            else:
                e = 0.2 * L
                q = (u + e, v + 0.05, L - 2 * e, w_ - 0.1) if along == "x" else (u + 0.05, v + e, w_ - 0.1, L - 2 * e)
                I.box(q[0], q[1], z + 0.08 + h, q[2], q[3], 0.17, gl, right=mix(gl, ink, 0.25), top=c)
                if kind == "taxi":
                    batch([P(L * e / 12, L * (e + 1) / 12, z + 0.16, z + 0.21) for e in range(0, 12, 2)], ink)
            for b in (0.1, w_ - 0.1):
                a_, b_ = I.p(*((u + L, v + b, z + 0.2) if along == "x" else (u + b, v + L, z + 0.2)))
                k.put(k.ell(a_, b_, 0.035 * S), lit)
        I.add((u, v, z, u + sz[0], v + sz[1], z + 0.08 + h + 0.17), f)

    def parking(x, y):
        I.abox(x + 0.2, y + 0.2, 0.1, B - 0.4, B - 0.4, 0.02, mix(road, ink, 0.2))
        I.add((x + 0.3, y + 0.3, 0.12, x + B - 0.3, y + B - 0.3, 0.121), lambda: batch([q4(x + 0.55 + 0.58 * q, y + b, x + 0.58 + 0.58 * q, y + b + 1.05, 0.121) for q in range(7) for b in (0.45, 2.9)], WHITE))
        for q in range(6):
            for b in (0.52, 2.97):
                if rng.random() < 0.78:
                    car(x + 0.64 + 0.58 * q, y + b, "y", pick(["car", "car", "taxi", "van"]), 0.12)
        for q in range(4):
            tree(x + 0.8 + 1.0 * q, y + 2.2, 0.12, 0.2)
        u, v = x + 0.45, y + 2.0
        I.add((u - 0.03, v - 0.03, 0.12, u + 0.4, v + 0.03, 1.2), lambda: [I.line([(u, v, 0.12), (u, v, 0.8)], 2.2), F(fy(u - 0.12, u + 0.32, v + 0.01, 0.75, 1.2), "#2F7FD8"), I.line([(u + 0.1 - I.way * 0.07, v + 0.02, 0.83), (u + 0.1 - I.way * 0.07, v + 0.02, 1.12)], 3.2, WHITE), I.line([(u + 0.1 - I.way * 0.07 + I.way * 0.12 * math.sin(t), v + 0.02, 1.04 + 0.08 * math.cos(t)) for t in (math.pi * i / 10 for i in range(11))], 2.6, WHITE)])

    def giant(x, y):
        """One visitor who is far too big for this town."""
        who = pick(["duck", "cat", "octopus", "robot"])
        lawn(x, y)
        cx, cy = x + B / 2, y + B / 2
        if who == "duck":
            c = "#FFD02E"

            def f():
                I.disc((cx, cy, 0.142), 2.05, "z", water)
                for r in (1.9, 1.7):
                    I.line([(cx + r * math.cos(t), cy + r * math.sin(t), 0.143) for t in (TAU * i / 80 for i in range(81))], 1.8, mix(water, WHITE, 0.6))
                I.blob([(cx, cy - 1.0, 1.5, 0.45), (cx, cy - 0.6, 1.1, 0.95), (cx, cy + 0.35, 1.0, 1.15)], c)
                I.blob([(cx + 0.75, cy + 0.1, 1.15, 0.5), (cx + 0.75, cy - 0.5, 1.35, 0.3)], mix(c, "#FF9A1F", 0.25))
                I.blob([(cx, cy + 0.75, 2.75, 0.95)], c)
                I.blob([(cx - 0.1, cy + 1.55, 2.6, 0.3), (cx + 0.05, cy + 1.85, 2.55, 0.24)], "#FF7A2F")
                for s_ in (-1, 1):
                    eye(*I.p(cx + 0.42 * s_, cy + 1.5, 3.15), 0.33 * S)
        elif who == "cat":
            c = pick(["#FF9A4D", "#8A8FA3", "#FFF3E0", "#5B5470"])
            c2 = mix(c, WHITE, 0.45)

            def f():
                I.blob([(cx - 1.2, cy - 1.2, 0.6, 0.25), (cx - 1.5, cy - 0.3, 0.9, 0.24), (cx - 1.45, cy + 0.2, 1.7, 0.22)], c)
                I.blob([(cx, cy - 0.7, 1.15, 1.15), (cx, cy + 0.1, 1.5, 0.95)], c)
                I.blob([(cx, cy + 0.4, 1.35, 0.62)], c2, line=False)
                for s_ in (-1, 1):
                    I.blob([(cx + 0.45 * s_, cy + 0.6, 1.3, 0.3), (cx + 0.5 * s_, cy + 1.0, 0.4, 0.33)], c)
                u, v = I.p(cx, cy + 0.45, 3.05)
                for s_ in (-1, 1):
                    P_ = k.poly([(u + s_ * 0.45 * S, v - 0.95 * S), (u + s_ * 1.2 * S, v - 1.6 * S), (u + s_ * 1.25 * S, v - 0.2 * S)])
                    k.put(_off(P_, I.lw * k.U * 0.9, pc.JT_ROUND), ink)
                    k.put(P_, c)
                    k.put(k.poly([(u + s_ * 0.7 * S, v - 0.95 * S), (u + s_ * 1.1 * S, v - 1.35 * S), (u + s_ * 1.1 * S, v - 0.6 * S)]), "#FFB3C1")
                I.blob([(cx, cy + 0.45, 3.05, 1.08)], c)
                for s_ in (-1, 1):
                    eye(u + s_ * 0.5 * S, v - 0.12 * S, 0.42 * S)
                    for b in (0.36, 0.52):
                        k.put(pen(k, [(u + s_ * 0.55 * S, v + b * S), (u + s_ * 1.6 * S, v + (b * 1.7 - 0.32) * S)], 0.035 * S), ink)
                    k.put(pen(k, [(u + s_ * 0.14 * S - 0.14 * S * math.cos(t), v + 0.46 * S + 0.13 * S * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))], 0.05 * S), ink)
                k.put(k.ell(u, v + 0.38 * S, 0.13 * S, 0.09 * S), "#F0465A")
        elif who == "octopus":
            c = pick(["#FF7A6B", "#B06BE0", "#FF9A3D"])

            def f():
                for q in (2.6, 3.4, 4.3, 5.2, 1.7, -0.5, 0.2, 0.9):
                    ph = q * 3
                    P_ = [(cx + (0.5 + 0.24 * e) * math.cos(q + 0.05 * e * math.sin(ph)), cy + (0.5 + 0.24 * e) * math.sin(q + 0.05 * e * math.sin(ph)), max(0.25, 0.95 - 0.13 * e) + (0.13 * (e - 6) ** 2 * 0.35 if e > 6 else 0), 0.42 - 0.032 * e) for e in range(10)]
                    I.blob(P_, c)
                    for e in range(3, 10):
                        a, b, z, r = P_[e]
                        I.disc((a, b + r * 0.3, z + r * 0.9), r * 0.26, "z", mix(c, WHITE, 0.6), False)
                I.blob([(cx, cy, 1.4, 1.0), (cx - 0.1, cy - 0.1, 2.5, 1.35)], c)
                u, v = I.p(cx + 0.3, cy + 0.3, 1.65)
                for s_ in (-1, 1):
                    eye(u + s_ * 0.48 * S, v - 0.2 * S, 0.42 * S)
                k.put(pen(k, [(u + 0.3 * S * math.cos(t), v + 0.38 * S + 0.18 * S * math.sin(t)) for t in (0.2 + 2.74 * i / 12 for i in range(13))], 0.07 * S), ink)
                for a, b, r in ((-0.7, 2.0, 0.2), (0.3, 2.35, 0.14), (0.75, 1.75, 0.17)):
                    k.put(k.ell(u + a * S, v - b * S, r * S), mix(c, ink, 0.18))
        else:
            c, c2 = pick([q for q in awn + walls if 0.12 < luminance(q) < 0.6] or [awn[0]]), "#FFC93C"

            def f():
                for s_ in (-0.62, 0.1):
                    I.box(cx + s_, cy - 0.35, 0.14, 0.5, 0.9, 0.35, c2)
                    I.box(cx + s_ + 0.1, cy - 0.15, 0.49, 0.3, 0.35, 0.45, mix(ink, WHITE, 0.3))
                I.box(cx - 1.35, cy - 0.3, 1.3, 0.45, 0.5, 1.1, c2)
                I.box(cx - 0.85, cy - 0.55, 0.94, 1.55, 1.1, 1.5, c)
                yf = cy + 0.55
                F(fy(cx - 0.6, cx + 0.75, yf, 1.3, 2.15), mix(ink, c, 0.2))
                for q in range(5):
                    a = 0.15 + 0.5 * abs(math.sin(q * 1.7 + 1))
                    F(fy(cx - 0.5 + 0.25 * q, cx - 0.33 + 0.25 * q, yf, 1.38, 1.38 + a), (awn + [lit, WHITE])[q], False)
                I.box(cx + 0.72, cy - 0.3, 1.3, 0.45, 0.5, 1.1, c2)
                I.box(cx - 0.2, cy - 0.15, 2.44, 0.35, 0.3, 0.18, mix(ink, WHITE, 0.3))
                I.box(cx - 0.75, cy - 0.5, 2.62, 1.4, 1.0, 1.05, c)
                for s_ in (-0.36, 0.28):
                    _eye_y(I, cx + s_, cy + 0.5, 3.28, 0.27, 0.4)
                I.line([(cx - 0.35, cy + 0.5, 2.82), (cx + 0.27, cy + 0.5, 2.82)], 3.4)
                I.line([(cx - 0.05, cy, 3.67), (cx - 0.05, cy, 4.1)], 2.6)
                k.put(k.ell(*I.p(cx - 0.05, cy, 4.15), 0.13 * S), ink)
                k.put(k.ell(*I.p(cx - 0.05, cy, 4.15), 0.11 * S), "#F0465A")
        m = 1.9
        I.add((cx - m, cy - m, 0.14, cx + m, cy + m, 4.4), f)
        for q in range(12):                                                   # everybody comes to look
            t = TAU * q / 12 + 0.3
            u, v = cx + 2.12 * max(-1, min(1, 1.3 * math.cos(t))), cy + 2.12 * max(-1, min(1, 1.3 * math.sin(t)))
            person(u, v, 0.14, pick(["point", "up", "point", "stand"]))

    # ------------------------------------------------------------ the plan
    last = {}
    # the visitor stands where he can be seen
    spot = min(cells, key=lambda c: (lambda q: abs(q[0] - X * pick([0.3, 0.7, 0.5])) + abs(q[1] - Y * 0.55))(I.p((c[0] + 0.37) * T, (c[1] + 0.37) * T, 1)))
    once = {"church": 0, "fair": 0, "site": 0}
    for i, j in sorted(cells, key=lambda c: abs(c[0]) + abs(c[1])):
        x, y = i * T, j * T
        I.abox(x, y, 0, B, B, 0.1, pave)
        beside = [last.get(q) for q in ((i - 1, j), (i, j - 1), (i + 1, j), (i, j + 1))]
        pool = [q for q in ("park", "court", "market", "church", "fair", "site", "parking") if q not in beside and once.get(q, 0) < 2]
        t = "giant" if (i, j) == spot else pick(["four", "four", "five", "two", "row", "one"] + ([pick(pool), pick(pool)] if pool else []))
        last[i, j] = t
        if t in once:
            once[t] += 1
        if t in ("park", "court", "market", "church", "fair", "site", "parking", "giant"):
            {"park": park, "court": court, "market": market, "church": church, "fair": fair, "site": site, "parking": parking, "giant": giant}[t](x, y)
        elif t in ("four", "five"):
            c, e = rng.uniform(0.42, 0.58), rng.uniform(0.42, 0.56)
            for a0, a1 in ((0.05, c), (c, 0.93)):
                for b0, b1 in ((0.05, e), (e, 0.9)):
                    if t == "five" and a0 == c and b0 == e:                   # one lot split into two small ones
                        m = (a0 + a1) / 2
                        house(x + B * a0 + 0.05, y + B * b0 + 0.05, B * (m - a0) - 0.08, B * (b1 - b0) - 0.32, False)
                        house(x + B * m + 0.03, y + B * b0 + 0.05, B * (a1 - m) - 0.08, B * (b1 - b0) - 0.32, False)
                    else:
                        house(x + B * a0 + 0.05, y + B * b0 + 0.05, B * (a1 - a0) - 0.1, B * (b1 - b0) - 0.32, rng.random() < 0.4)
        elif t == "two":
            house(x + 0.3, y + 0.3, B - 0.65, 1.55, rng.random() < 0.5)
            house(x + 0.3, y + 2.3, 1.9, 1.6, rng.random() < 0.3)
            I.abox(x + 2.45, y + 2.25, 0.1, 1.75, 1.85, 0.04, green)          # a courtyard
            for q in range(6):
                tree(x + 2.75 + 0.55 * (q % 3), y + 2.5 + 0.95 * (q // 3), 0.14, rng.uniform(0.16, 0.24))
            bench(x + 2.9, y + 3.0, 0.14)
            person(x + 3.7, y + 3.05, 0.14)
        elif t == "row":                                                      # terraced houses with gables
            n = 5
            for q in range(n):
                w = (B - 0.5) / n
                u, v, c, h = x + 0.22 + q * w, y + 0.7, walls[(q * 2 + i) % len(walls)], rng.uniform(1.25, 1.75)

                def terrace(u=u, v=v, w=w, c=c, h=h, rc=pick(awn)):
                    I.box(u, v, 0.1, w, 2.4, h, c)
                    front(u, v, 0.1, w, 2.4, h, c, True)
                    gable(u, v, 0.1 + h, w, 2.4, 0.55, rc, c, "y", 0.03)
                I.add((u, v, 0.1, u + w, v + 2.4, 0.65 + h), terrace)
                I.abox(u + 0.06, v + 2.72, 0.1, w - 0.12, 0.62, 0.03, green)
                if q % 2:
                    tree(u + w / 2, v + 3.05, 0.13, 0.17)
                else:
                    person(u + w / 2, v + 3.1, 0.13)
        else:
            house(x + 0.45, y + 0.4, B - 1.0, B - 1.15, True)
            for q in range(5):
                tree(x + 0.5 + 0.85 * q, y + B - 0.42, 0.1, 0.18)
        if t in ("four", "five", "two", "one", "row"):                        # the pavement
            for q in range(4):
                a = 0.5 + 1.15 * q + rng.uniform(-0.2, 0.2)
                r = rng.random()
                for side in (0, 1):
                    u, v = (x + a, y + B - 0.14) if side == 0 else (x + B - 0.14, y + a)
                    r = rng.random()
                    if r < 0.42:
                        person(u, v)
                    elif r < 0.62:
                        tree(u, v, 0.1, 0.16)
                    elif r < 0.75 and side == 0:
                        bench(u - 0.2, v - 0.1)
        lamp(x + B - 0.2, y + B - 0.2)
        lamp(x + 0.15, y + B - 0.2)
        wet = j == canal
        if wet:                                                               # bridges and boats
            I.abox(x + B - 0.1, y + B - 0.06, 0.0, G + 0.2, G + 0.12, 0.12, mix(pave, road, 0.4))
            for u in (x + B - 0.1, x + T + 0.04):
                I.add((u, y + B - 0.06, 0.12, u + 0.06, y + T + 0.06, 0.34), lambda u=u, y=y: [I.box(u, y + B - 0.06, 0.12, 0.06, G + 0.12, 0.05, pave), I.box(u, y + B - 0.06, 0.29, 0.06, G + 0.12, 0.05, pave)] + [I.line([(u + 0.06, y + B + (G) * e / 7, 0.12), (u + 0.06, y + B + G * e / 7, 0.3)], 1.4) for e in range(8)])
            if rng.random() < 0.8:
                u, v, c = x + rng.uniform(0.3, 2.4), y + B + G * pick([0.3, 0.55]), pick(awn)

                def boat(u=u, v=v, c=c, L=1.6):
                    hull = [(u, v + 0.05), (u + L * 0.72, v), (u + L, v + 0.22), (u + L * 0.72, v + 0.44), (u, v + 0.39)]
                    _flat(I, hull, 0.02, 0.16, c)
                    F([(u + 0.08, v + 0.1, 0.181), (u + L * 0.7, v + 0.07, 0.181), (u + L * 0.88, v + 0.22, 0.181), (u + L * 0.7, v + 0.37, 0.181), (u + 0.08, v + 0.34, 0.181)], "#E3B27A", lw=0.6)
                    I.box(u + 0.25, v + 0.12, 0.18, 0.55, 0.2, 0.2, WHITE)
                    batch([fy(u + 0.3 + 0.17 * e, u + 0.42 + 0.17 * e, v + 0.32, 0.25, 0.34) for e in range(3)], win if not dark else lit)
                I.add((u, v, 0.0, u + 1.6, v + 0.44, 0.4), boat)
        for lane in (0, 1):
            for along in ("x", "y"):
                if along == "x" and wet:
                    continue
                p = 0.05
                while p < B - 1.4:
                    if rng.random() < 0.42:
                        off = B + (0.2 if lane == 0 else G / 2 + 0.16)
                        a = p + rng.uniform(0, 0.5)
                        if not (along == "y" and i == rail and abs(off + 0.2 - (B + G / 2)) < 0.1):
                            car(*((x + a, y + off) if along == "x" else (x + off, y + a)), along)
                    p += 2.1
        if i == rail:                                                         # the railway on its legs
            m = x + B + G / 2
            for v in (y + 0.4, y + 3.3):
                I.abox(m - 0.07, v, 0, 0.14, 0.14, 1.55, mix(pave, ink, 0.3))
                I.abox(m - 0.32, v - 0.02, 1.55, 0.64, 0.18, 0.1, mix(pave, ink, 0.3))
            I.add((m - 0.3, y, 1.65, m + 0.3, y + T, 1.75), lambda m=m, y=y: [I.box(m - 0.3, y, 1.65, 0.6, T, 0.1, mix(pave, ink, 0.18))] + [I.line([(m - 0.24, y + T * (e + 0.5) / 16, 1.751), (m + 0.24, y + T * (e + 0.5) / 16, 1.751)], 1.4, mix(ink, pave, 0.35)) for e in range(16)] + [I.line([(m + s_, y, 1.755), (m + s_, y + T, 1.755)], 1.5) for s_ in (-0.14, 0.14)])
            if (j + 2) % 3 != 0:
                tc = awn[0]
                for q in range(3):
                    v = y + 0.15 + q * 2.05

                    def wagon(m=m, v=v, q=q, tc=tc, y=y):
                        I.box(m - 0.24, v, 1.8, 0.48, 1.95, 0.55, tc, top=mix(tc, WHITE, 0.55))
                        batch([fx(m + 0.24, v + 0.1 + 0.3 * e, v + 0.32 + 0.3 * e, 2.05, 2.24) for e in range(6)], win if not dark else lit)
                        F(fx(m + 0.24, v + 0.02, v + 1.93, 1.9, 1.96), WHITE, False)
                        F(fy(m - 0.18, m + 0.18, v + 1.95, 2.02, 2.26), win if not dark else lit, lw=0.6)
                    I.add((m - 0.24, v, 1.8, m + 0.24, v + 1.95, 2.35), wagon)
    I.flush()

    # ------------------------------------------------------------ over the roofs
    fly = ["balloon", "blimp", "birds", "balloon"]
    rng.shuffle(fly)
    for q, t in enumerate(fly[:rng.randint(1, 2)]):
        u, v = X * ((0.16, 0.84)[q] + rng.uniform(-0.05, 0.05)), Y * rng.uniform(0.2, 0.38)
        s_ = S * 1.15
        rim = lambda P, c, e=1.2: (k.put(_off(P, I.lw * k.U * e, pc.JT_ROUND), ink), k.put(P, c))
        if t == "balloon":
            R = 1.25 * s_
            shape = [(u + R * math.cos(a), v + R * math.sin(a)) for a in (math.pi - 0.5 + (math.pi + 1.0) * i / 50 for i in range(51))] + [(u + 0.26 * R, v + 1.45 * R), (u - 0.26 * R, v + 1.45 * R)]
            P = k.poly(shape)
            rim(P, awn[0])
            for e, c in ((0.72, WHITE), (0.4, awn[1]), (0.13, WHITE)):
                Q = _clip(P, k.poly([(u + R * e * math.cos(a) * (1.0), v + R * math.sin(a)) for a in (math.pi - 0.5 + (math.pi + 1.0) * i / 50 for i in range(51))] + [(u + 0.26 * R * e, v + 1.5 * R), (u - 0.26 * R * e, v + 1.5 * R)]), AND)
                if Q:
                    k.put(Q, c)
            for a in (-0.22, 0.22):
                k.put(pen(k, [(u + a * R, v + 1.45 * R), (u + a * 0.7 * R, v + 1.8 * R)], I.lw * 1.2), ink)
            rim(k.poly([(u - 0.2 * R, v + 1.78 * R), (u + 0.2 * R, v + 1.78 * R), (u + 0.16 * R, v + 2.08 * R), (u - 0.16 * R, v + 2.08 * R)]), "#B9774A")
        elif t == "blimp":
            R = 1.7 * s_
            for a in (-1, 1):
                rim(k.poly([(u - 0.75 * R, v + a * 0.1 * R), (u - 1.15 * R, v + a * 0.52 * R), (u - 0.95 * R, v + a * 0.08 * R)]), awn[1])
            rim(k.poly([(u - 0.28 * R, v + 0.36 * R), (u + 0.28 * R, v + 0.36 * R), (u + 0.2 * R, v + 0.6 * R), (u - 0.2 * R, v + 0.6 * R)]), WHITE)
            P = k.ell(u, v, R, 0.45 * R)
            rim(P, "#FFC93C")
            Q = _clip(P, k.poly([(u - 1.2 * R, v + 0.1 * R), (u + 1.2 * R, v + 0.1 * R), (u + 1.2 * R, v + R), (u - 1.2 * R, v + R)]), AND)
            k.put(Q, mix("#FFC93C", awn[0], 0.6))
            for a in (-1, 1):
                eye(u + 0.45 * R + a * 0.17 * R, v - 0.1 * R, 0.2 * R)
        else:
            for e in range(5):
                a, b = u + (e - 2) * 0.9 * s_, v + abs(e - 2) * 0.5 * s_
                k.put(pen(k, [(a - 0.36 * s_, b - 0.16 * s_), (a - 0.16 * s_, b - 0.22 * s_), (a, b), (a + 0.16 * s_, b - 0.22 * s_), (a + 0.36 * s_, b - 0.16 * s_)], 0.13 * s_), ink)
                k.put(pen(k, [(a - 0.36 * s_, b - 0.16 * s_), (a - 0.16 * s_, b - 0.22 * s_), (a, b), (a + 0.16 * s_, b - 0.22 * s_), (a + 0.36 * s_, b - 0.16 * s_)], 0.07 * s_), WHITE)
    seal(doc, W, H)
    title = f"Busy Isometric City{' At Night' if dark else ''} With Shops, Markets, Parks, Trains, Cars And A Giant Visitor, Intricate Hidden Object Town Map Illustration"
    return doc, _out("tiny_city", "Busy Night City" if dark else "Busy Tiny City", title, ["Isometric City Map", "Colorful Tiny Town", "Intricate City Search Picture"], "A town full of small stories seen from above: shops, markets, a fair, trains, canals, roof gardens and one giant visitor.", ["city", "town", "isometric", "buildings", "streets", "cars", "urban", "map", "shops", "rooftop", "people", "seek and find", "intricate", "metropolis", "market", "train"], walls[:4], road)


# ---------------------------------------------------------------- the rocket
def rocket_stages(rng, W, H, pal=None):
    R = 1.45
    parts = [("nose", 2.3), ("crew", 1.7), ("cargo", 1.7), ("tank", 2.3), ("engine", 1.7)]
    gap = 0.95
    long = sum(L for _n, L in parts) + gap * (len(parts) - 1) + 3.0
    w, d = 7.4, long
    doc, k, I, C, look = _open(rng, W, H, w, d, 1.5)
    bg, floor, ink, body, two, acc, glow, steel, dark = C
    _hazard(I, 0.4, 0.4, w - 0.4, d - 0.4, two)
    x, zc = 3.3, 1.95
    I.face([(x - R, 0.9, 0.001), (x + R + 0.9, 0.9, 0.001), (x + R + 0.9, d - 1.0, 0.001), (x - R, d - 1.0, 0.001)], mix(floor, ink, 0.26), False)
    white = "#F6F2E8"
    y = 1.0
    end = {}

    def cradle(y):
        def f():
            P = [(x - 1.3, 0), (x + 1.3, 0), (x + 1.3, 0.75)] + [(x + (R + 0.02) * math.cos(t), zc + (R + 0.02) * math.sin(t)) for t in (-0.62 - (math.pi - 1.24) * i / 20 for i in range(21))] + [(x - 1.3, 0.75)]
            I.face([(a, y, b) for a, b in P], mix(dark, ink, 0.3))
            I.face([(x + 1.3, y, 0), (x + 1.3, y + 0.26, 0), (x + 1.3, y + 0.26, 0.95), (x + 1.3, y, 0.95)], mix(dark, ink, 0.3))
            I.face([(a, y + 0.26, b) for a, b in P], dark)
        I.add((x - 1.3, y, 0, x + 1.3, y + 0.26, 0.9), f)
    for n, L in parts:
        y0, y1 = y, y + L
        end[n] = (y0, y1)

        def draw(n=n, y0=y0, y1=y1, L=L):
            if n == "nose":
                prof = [(0.06, 0), (0.55, 0.55), (0.98, 1.1), (1.28, 1.7), (R, L)]
                P = smooth(prof, False, 5)
                for (r0, a), (r1, b) in zip(P, P[1:]):                        # slices of one smooth cone
                    I.k.put(_off(_union(k.poly([I.p(*q) for q in I.ring((x, y0 + a, zc), r0, "y")]) + k.poly([I.p(*q) for q in I.ring((x, y0 + b, zc), r1, "y")])), I.lw * k.U / 2, pc.JT_ROUND), ink)
                n_ = 60
                tone = {}
                for (r0, a), (r1, b) in zip(P, P[1:]):
                    for i in range(n_):
                        t0, t1 = TAU * i / n_, TAU * (i + 1) / n_
                        m = (t0 + t1) / 2
                        ny = -(r1 - r0) / (math.hypot(r1 - r0, b - a) or 1)
                        nx, nz = math.cos(m), math.sin(m)
                        if nx + nz + ny <= 0:
                            continue
                        f = max(0.0, min(0.999, 0.4 + 0.45 * nz - 0.3 * nx))
                        tone.setdefault(int(f * 6), []).extend(k.poly([I.p(x + r0 * math.cos(t0), y0 + a, zc + r0 * math.sin(t0)), I.p(x + r0 * math.cos(t1), y0 + a, zc + r0 * math.sin(t1)), I.p(x + r1 * math.cos(t1), y0 + b, zc + r1 * math.sin(t1)), I.p(x + r1 * math.cos(t0), y0 + b, zc + r1 * math.sin(t0))]) or [])
                for t in sorted(tone):
                    k.put(_off(_union(tone[t]), 0.0006 * k.U), mix(two, ink, 0.4 - 0.1 * t) if t < 4 else mix(two, WHITE, 0.14 * (t - 3)))
                I.disc((x, y1, zc), R, "y", steel)
                I.disc((x, y1, zc), R * 0.86, "y", dark, lw=0.7)
                for q in range(8):
                    t = TAU * q / 8
                    I.disc((x + R * 0.93 * math.cos(t), y1, zc + R * 0.93 * math.sin(t)), 0.05, "y", ink, False)
                I.face([(x + 0.7 * math.cos(t), y1, zc - 0.1 + 0.62 * math.sin(t)) for t in (math.pi * i / 24 for i in range(25))], glow, lw=0.8)     # a folded parachute
                for q in range(5):
                    I.line([(x - 0.6 + 0.3 * q, y1, zc - 0.1), (x, y1, zc - 0.75)], 1.4, WHITE)
                return
            c = {"crew": white, "cargo": body, "tank": white, "engine": steel}[n]
            I.tube((x, y0, zc), R, L, "y", c, cap=steel, bands=7)
            # rings and stripes round the body
            band = lambda a, b, col: I.face([(x + R * 1.004 * math.cos(t), a, zc + R * 1.004 * math.sin(t)) for t in (-PI4 + math.pi * i / 40 for i in range(41))] + [(x + R * 1.004 * math.cos(t), b, zc + R * 1.004 * math.sin(t)) for t in (3 * PI4 - math.pi * i / 40 for i in range(41))], col, lw=0.7)
            on = lambda t, yy, r, col, lw=1.0: I.face([(x + R * math.cos(t + r * math.cos(b) / R), yy + r * math.sin(b), zc + R * math.sin(t + r * math.cos(b) / R)) for b in (TAU * i / 40 for i in range(40))], col, lw=lw)
            if n == "crew":
                band(y0 + 0.12, y0 + 0.34, two)
                for q in range(2):                                            # windows with somebody behind them
                    yy = y0 + 0.62 + 0.72 * q
                    on(0.75, yy, 0.3, steel)
                    on(0.75, yy, 0.22, mix(acc, ink, 0.2), 0.7)
                    on(0.75, yy + 0.02, 0.13, SKINS[q * 2], 0.6)
            elif n == "cargo":
                band(y0 + 0.1, y0 + 0.24, white)
                band(y1 - 0.24, y1 - 0.1, white)
                on(0.75, (y0 + y1) / 2, 0.42, white)
                I.face([(x + R * math.cos(0.75 + s_ * 0.31 * (1 if i % 2 == 0 else 0.42) / R), (y0 + y1) / 2 + 0.31 * (1 if i % 2 == 0 else 0.42) * math.cos(math.pi * i / 5), zc + R * math.sin(0.75 + s_ * 0.31 * (1 if i % 2 == 0 else 0.42) / R)) for i in range(10) for s_ in (math.sin(math.pi * i / 5),)], two, lw=0.7)
            elif n == "tank":
                for q in range(4):
                    band(y0 + 0.2 + q * 0.56, y0 + 0.28 + q * 0.56, acc)
                for q in range(7):                                            # a chequered ring
                    for e in range(2):
                        t0 = -PI4 + math.pi * (q + 0.5 * e) / 7
                        a = y1 - 0.42 + 0.17 * e
                        I.face([(x + R * 1.004 * math.cos(t0 + math.pi / 14 * i / 4), a, zc + R * 1.004 * math.sin(t0 + math.pi / 14 * i / 4)) for i in range(5)] + [(x + R * 1.004 * math.cos(t0 + math.pi / 14 * i / 4), a + 0.17, zc + R * 1.004 * math.sin(t0 + math.pi / 14 * i / 4)) for i in range(4, -1, -1)], ink, False)
            else:
                band(y0 + 0.2, y0 + 0.5, two)
            # what the open end shows
            I.disc((x, y1, zc), R * 0.9, "y", dark, lw=0.8)
            keep, k.clip = k.clip, _clip(k.poly([I.p(*q) for q in I.ring((x, y1, zc), R * 0.9, "y")]), k.clip, AND)
            if n == "crew":
                I.disc((x, y1, zc), R * 0.9, "y", mix(glow, floor, 0.4), False)
                I.face([(x - R, y1, zc - 0.55), (x + R, y1, zc - 0.55), (x + R, y1, zc - R), (x - R, y1, zc - R)], mix(floor, ink, 0.3))
                for q in (-0.62, 0.62):                                       # two at the desk
                    I.face([(x + q - 0.28, y1, zc - 0.55), (x + q + 0.28, y1, zc - 0.55), (x + q + 0.24, y1, zc + 0.12), (x + q - 0.24, y1, zc + 0.12)], (two, acc)[q > 0])
                    I.disc((x + q, y1, zc + 0.3), 0.27, "y", WHITE)
                    I.face([(x + q + 0.19 * math.cos(t), y1, zc + 0.28 + 0.14 * math.sin(t)) for t in (TAU * i / 30 for i in range(30))], mix(acc, ink, 0.45), lw=0.7)
                for q in range(7):
                    I.disc((x - 0.78 + 0.26 * q, y1, zc + 0.95), 0.07, "y", SPARE[q % 6], lw=0.6)
            elif n == "cargo":
                for a, b, e, c_ in ((-1.0, -1.0, 0.75, "#D9A066"), (-0.2, -1.05, 0.85, acc), (0.7, -0.9, 0.5, two), (-0.75, -0.24, 0.62, two), (-0.08, -0.18, 0.55, "#D9A066"), (0.55, -0.35, 0.5, glow), (-0.4, 0.4, 0.5, acc)):
                    I.face([(x + a, y1, zc + b), (x + a + e, y1, zc + b), (x + a + e, y1, zc + b + e), (x + a, y1, zc + b + e)], c_)
                    I.line([(x + a + e * 0.5, y1, zc + b), (x + a + e * 0.5, y1, zc + b + e)], 1.0)
            elif n == "tank":
                f_ = [(x - R + 2 * R * i / 40, y1, zc + 0.12 + 0.12 * math.sin(i * 0.42)) for i in range(41)]
                I.face(f_ + [(x + R, y1, zc - R), (x - R, y1, zc - R)], "#FF8A3D")
                for q in range(7):
                    I.disc((x + rng.uniform(-0.8, 0.8), y1, zc - rng.uniform(0.2, 0.95)), rng.uniform(0.05, 0.14), "y", "#FFC07A", False)
            k.clip = keep
        I.add((x - R, y0, zc - R + 0.5, x + R, y1, zc + R), draw)
        if n != "nose":
            cradle((y0 + y1) / 2 - 0.13)
        else:
            cradle(y1 - 0.5)
        y = y1 + gap
    # the bells of the engine, and fins
    ye = end["engine"][1]
    for q, (a, b) in enumerate(((0, 0.72), (-0.64, 0.02), (0.64, 0.02), (0, -0.68))):
        def bell(a=a, b=b):
            I.tube((x + a, ye, zc + b), 0.2, 0.25, "y", steel)
            I.tube((x + a, ye + 0.25, zc + b), 0.22, 0.62, "y", dark, r2=0.5, cap=ink)
            I.disc((x + a, ye + 0.871, zc + b), 0.34, "y", "#FF7A2F", False)
            I.disc((x + a, ye + 0.872, zc + b), 0.18, "y", "#FFD15C", False)
        I.add((x + a - 0.5, ye + 0.01 * (3 - q), zc + b - 0.5, x + a + 0.5, ye + 0.87, zc + b + 0.5), bell)
    y0, y1 = end["engine"]
    I.add((x - 0.08, y0 + 0.3, zc + R, x + 0.08, y1 + 0.2, zc + R + 1.2), lambda: [I.face([(x - 0.06, y0 + 0.35, zc + R - 0.02), (x - 0.06, y1, zc + R - 0.02), (x - 0.06, y1 + 0.2, zc + R + 1.1), (x - 0.06, y1 - 0.45, zc + R + 1.1)], mix(two, ink, 0.3)), I.face([(x + 0.06, y0 + 0.35, zc + R - 0.02), (x + 0.06, y1, zc + R - 0.02), (x + 0.06, y1 + 0.2, zc + R + 1.1), (x + 0.06, y1 - 0.45, zc + R + 1.1)], two)])
    I.add((x + R, y0 + 0.3, zc - 0.1, x + R + 1.05, y1 + 0.2, zc + 0.1), lambda: [I.face([(x + R - 0.02, y0 + 0.35, zc - 0.06), (x + R - 0.02, y1, zc - 0.06), (x + R + 1.0, y1 + 0.2, zc - 0.06), (x + R + 1.0, y1 - 0.45, zc - 0.06)], mix(two, ink, 0.4)), I.face([(x + R - 0.02, y0 + 0.35, zc + 0.06), (x + R - 0.02, y1, zc + 0.06), (x + R + 1.0, y1 + 0.2, zc + 0.06), (x + R + 1.0, y1 - 0.45, zc + 0.06)], mix(two, WHITE, 0.15))])
    # dashed lines between the pieces
    for (_n, _l), (m, _m) in zip(parts, parts[1:]):
        a, b = end[_n][1], end[m][0]
        for t in (0.1, math.pi / 2):
            u, v = x + R * math.cos(t), zc + R * math.sin(t)
            I.add((u - 0.01, a + 0.02, v - 0.01, u + 0.01, b - 0.02, v + 0.01), lambda u=u, v=v, a=a, b=b: [I.line([(u, a + (b - a) * (q + 0.15) / 4, v), (u, a + (b - a) * (q + 0.65) / 4, v)], 1.9, mix(ink, floor, 0.2)) for q in range(4)])
    # people on top, ladders, a tank truck, hoses
    for n in ("crew", "cargo", "tank", "engine"):
        a, b = end[n]
        if n != "engine":
            _worker(I, rng, x, (a + b) / 2 + rng.uniform(-0.3, 0.3), zc + R, 0.85, look, rng.choice(["up", "point", "carry"]))
    _ladder(I, x + R * 0.86, (end["crew"][0] + end["crew"][1]) / 2, 0, zc + 0.9, acc, "x")
    _ladder(I, x + R * 0.86, (end["tank"][0] + end["tank"][1]) / 2 + 0.3, 0, zc + 0.9, two, "x")
    tx, ty = w - 1.45, end["cargo"][1] + 0.3

    def truck():
        for q in (0.35, 1.0, 1.75):
            I.tube((tx + 0.72, ty + q, 0.17), 0.17, 0.12, "x", ink, cap=steel)
        I.box(tx, ty, 0.2, 0.75, 2.2, 0.16, dark)
        I.tube((tx + 0.375, ty + 0.05, 0.72), 0.36, 1.45, "y", white, cap=acc)
        I.box(tx + 0.04, ty + 1.62, 0.36, 0.67, 0.56, 0.62, two)
        I.face([(tx + 0.12, ty + 2.18, 0.62), (tx + 0.62, ty + 2.18, 0.62), (tx + 0.62, ty + 2.18, 0.9), (tx + 0.12, ty + 2.18, 0.9)], glow, lw=0.7)
        I.face([(tx + 0.71, ty + 1.75, 0.62), (tx + 0.71, ty + 2.08, 0.62), (tx + 0.71, ty + 2.08, 0.9), (tx + 0.71, ty + 1.75, 0.9)], glow, lw=0.7)
    I.add((tx, ty, 0, tx + 0.84, ty + 2.2, 1.1), truck)
    _crate(I, rng, w - 1.5, 1.0, 0, 0.75, [two, acc, "#D9A066"])
    _crate(I, rng, w - 1.4, d - 1.7, 0, 0.7, [two, acc, "#D9A066"])
    _crate(I, rng, 0.6, d - 1.6, 0, 0.7, [two, acc, "#D9A066"])
    I.add((0.6, 0.9, 0, 1.2, 1.6, 0.9), lambda: [I.box(0.6, 0.9, 0, 0.6, 0.7, 0.55, dark), I.box(0.62, 1.0, 0.55, 0.5, 0.08, 0.4, steel)])
    for u, v in ((w - 0.7, 2.6), (0.8, d * 0.5), (w - 0.6, d - 2.6)):
        _cone(I, u, v, 0, "#FF7A2F")
    _crowd(I, rng, [(w - 0.8, 3.4), (w - 1.6, 4.4), (0.9, 3.0), (0.9, 5.0), (0.9, 7.4), (0.9, 9.4), (w - 1.0, d * 0.76), (w - 2.0, d - 0.9), (3.0, d - 0.8), (4.2, d - 0.7), (w - 1.1, d * 0.84), (1.8, d - 0.8), (x + 0.4, end["crew"][1] + 0.5), (x - 0.4, end["tank"][1] + 0.5)], look, 13)
    I.flush()
    seal(doc, W, H)
    title = "Space Rocket Taken Apart Into Stages By Tiny Engineers, Nose Cone, Crew Cabin, Cargo, Fuel Tank And Engines, Isometric Exploded View Illustration"
    return doc, _out("rocket_stages", "Rocket Taken Apart", title, ["Exploded Rocket", "Isometric Spaceship Stages", "Tiny Space Engineers"], "A rocket lies in the hall in five pieces and a tiny crew works on cabin, cargo, tank and engines.", ["rocket", "space", "spaceship", "exploded view", "isometric", "engineers", "astronaut", "engine", "launch", "technology", "tiny people", "science", "hangar"], [body, two, acc, floor], bg)


# ---------------------------------------------------------------- the record player
def giant_turntable(rng, W, H, pal=None):
    w, d = 11.6, 9.4
    doc, k, I, C, look = _open(rng, W, H, w, d, 3.7)
    bg, floor, ink, body, two, acc, glow, steel, dark = C
    x0, y0, bw, bd, bh = 3.0, 2.0, 6.0, 5.0, 1.0
    I.face([(x0 + 0.2, y0 + 0.2, 0.001), (x0 + bw + 0.6, y0 + 0.2, 0.001), (x0 + bw + 0.6, y0 + bd + 0.6, 0.001), (x0 + 0.2, y0 + bd + 0.6, 0.001)], mix(floor, ink, 0.3), False)
    for a in (0.3, bw - 0.7):
        for b in (0.3, bd - 0.7):
            I.atube((x0 + a + 0.2, y0 + b + 0.2, 0), 0.26, 0.22, "z", dark)
    z = 0.22

    def base():
        I.box(x0, y0, z, bw, bd, bh, body)
        yf, xf = y0 + bd, x0 + bw
        n = 22
        for q in range(n):                                                    # a row of lights that dance
            h = 0.12 + 0.5 * abs(math.sin(q * 0.9) * math.cos(q * 0.37))
            u = x0 + 0.35 + q * (bw * 0.62) / n
            for e in range(int(h / 0.1) + 1):
                I.face([(u, yf, z + 0.2 + e * 0.1), (u + 0.12, yf, z + 0.2 + e * 0.1), (u + 0.12, yf, z + 0.27 + e * 0.1), (u, yf, z + 0.27 + e * 0.1)], (acc, two, "#FF3B4E")[min(2, e // 3)] if body not in (acc, two) else ("#4CD07D", "#FFC93C", "#FF3B4E")[min(2, e // 3)], False)
        for q in range(3):
            I.tube((x0 + bw * 0.74 + 0.5 * q, yf, z + 0.52), 0.18, 0.14, "y", (two, glow, acc)[q])
        for q in range(5):
            I.line([(xf, y0 + 0.5, z + 0.25 + 0.13 * q), (xf, y0 + bd - 0.5, z + 0.25 + 0.13 * q)], 2.2)
    I.add((x0, y0, z, x0 + bw, y0 + bd, z + bh), base)
    zt = z + bh
    cx, cy, R = x0 + bd / 2 - 0.05, y0 + bd / 2, bd / 2 - 0.3

    def platter():
        I.tube((cx, cy, zt), R, 0.16, "z", steel)
        for q in range(60):                                                   # dots round the rim
            a = -PI4 + math.pi * (q + 0.5) / 60
            I.face([(cx + R * math.cos(a + t * 0.012), cy + R * math.sin(a + t * 0.012), zt + 0.08 + v) for t, v in ((-1, -0.03), (1, -0.03), (1, 0.03), (-1, 0.03))], ink, False)
        disco = rng.random() < 0.55
        r = R * 0.95
        I.tube((cx, cy, zt + 0.16), r, 0.06, "z", "#17161C", cap="#22212A")
        zz = zt + 0.221
        if disco:                                                             # the record lights up in fields like a dance floor
            for j in range(4):
                n = (22, 18, 14, 10)[j]
                r0, r1 = r * (0.96 - 0.155 * j), r * (0.96 - 0.155 * (j + 1) + 0.012)
                for q in range(n):
                    a0, a1 = TAU * q / n + 0.01, TAU * (q + 1) / n - 0.01
                    arc = lambda e, a, b: [(cx + e * math.cos(a + (b - a) * i / 6), cy + e * math.sin(a + (b - a) * i / 6), zz) for i in range(7)]
                    I.face(arc(r0, a0, a1) + arc(r1, a1, a0), SPARE[(q * 5 + j * 2) % 6] if (q + j) % 3 else "#22212A", False)
        else:
            for q in range(13):
                e = r * (0.96 - 0.046 * q)
                I.line([(cx + e * math.cos(t), cy + e * math.sin(t), zz) for t in (TAU * i / 90 for i in range(91))], 1.1 if q % 4 else 2.4, mix("#22212A", WHITE, 0.2) if q % 4 else ink)
            for f in (PI4 + math.pi / 2, PI4 - math.pi / 2):
                for q in range(5):
                    e = 0.3 * (1 - q / 5.5)
                    P = _clip(k.poly([I.p(cx, cy, zz)] + [I.p(cx + r * 0.96 * math.cos(f + e * (i / 6 - 1)), cy + r * 0.96 * math.sin(f + e * (i / 6 - 1)), zz) for i in range(13)]), k.clip, AND)
                    k.put(P, mix("#22212A", WHITE, 0.05 * (q + 1)))
        I.disc((cx, cy, zz), r * 0.33, "z", two)
        for q in range(12):
            if q % 2:
                I.face([(cx, cy, zz)] + [(cx + r * 0.325 * math.cos(TAU * (q + t / 6) / 12), cy + r * 0.325 * math.sin(TAU * (q + t / 6) / 12), zz) for t in range(7)], glow, False)
        I.disc((cx, cy, zz), r * 0.13, "z", acc, lw=0.7)
        I.tube((cx, cy, zz), 0.05, 0.16, "z", steel)
    I.add((cx - R, cy - R, zt, cx + R, cy + R, zt + 0.23), platter)
    zr = zt + 0.23
    # the arm with its needle
    ax, ay = x0 + bw - 0.62, y0 + 0.85
    I.atube((ax, ay, zt), 0.42, 0.18, "z", dark)
    I.atube((ax, ay, zt + 0.18), 0.22, 0.42, "z", steel)

    def arm():
        P = [(ax + (0 if t < 0.55 else -1.0 * ((t - 0.55) / 0.45) ** 1.6), ay + 2.9 * t, zt + 0.7 - 0.22 * max(0, t - 0.6)) for t in (i / 24 for i in range(25))]
        I.line(P, 12.0)
        I.line(P, 8.0, steel)
        a, b, c = P[-1]
        I.box(a - 0.42, b - 0.16, c - 0.24, 0.5, 0.36, 0.26, acc)
        I.line([(a - 0.3, b + 0.02, c - 0.24), (a - 0.32, b + 0.04, zr)], 2.6)
    I.add((ax - 1.45, ay + 0.43, zr + 0.001, ax + 0.1, ay + 3.2, zt + 0.8), arm)
    I.add((ax - 0.28, ay - 0.75, zt + 0.5, ax + 0.28, ay + 0.42, zt + 0.95), lambda: [I.tube((ax, ay - 0.7, zt + 0.72), 0.24, 0.42, "y", dark), I.tube((ax, ay - 0.28, zt + 0.72), 0.1, 0.72, "y", steel)])
    for q in range(2):                                                        # start, stop and a slider
        I.atube((x0 + 0.42 + 0.5 * q, y0 + bd - 0.38, zt), 0.17, 0.09, "z", ("#4CD07D", "#FF3B4E")[q])

    def slider():
        I.face([(ax - 0.1, y0 + 3.0 + 0.9, zt + 0.001), (ax + 0.1, y0 + 3.9, zt + 0.001), (ax + 0.1, y0 + bd - 0.25, zt + 0.001), (ax - 0.1, y0 + bd - 0.25, zt + 0.001)], ink, False)
        I.box(ax - 0.2, y0 + 4.2, zt, 0.4, 0.2, 0.14, glow)
    I.add((ax - 0.2, y0 + 3.9, zt, ax + 0.2, y0 + bd - 0.2, zt + 0.14), slider)
    # big speakers at the back and in front
    def speaker(x, y, s, h, face):
        def f():
            I.box(x, y, 0, s, s, h, dark)
            if face == "y":
                for q, (e, r) in enumerate(((0.3, 0.38), (0.74, 0.25))):
                    for t, c in ((1.0, steel), (0.84, ink), (0.62, two), (0.3, dark)):
                        I.disc((x + s / 2, y + s, h * e), s * r * t, "y", c, t > 0.9, 0.8)
            else:
                for q, (e, r) in enumerate(((0.3, 0.38), (0.74, 0.25))):
                    for t, c in ((1.0, steel), (0.84, ink), (0.62, two), (0.3, dark)):
                        I.disc((x + s, y + s / 2, h * e), s * r * t, "x", c, t > 0.9, 0.8)
        I.add((x, y, 0, x + s, y + s, h), f)
        return h
    speaker(0.7, 1.0, 1.7, 3.2, "y")
    speaker(x0 + bw + 0.7, 0.6, 1.6, 3.0, "y")
    _worker(I, rng, 1.5, 1.9, 3.2, 0.85, look, "up")
    _worker(I, rng, x0 + bw + 1.5, 1.4, 3.0, 0.85, look, "up")
    bare = (look[0] + ["#FFFFFF"], look[1], None, look[3])
    # dancers
    m = rng.randint(12, 16)
    put = []
    for _ in range(400):
        if len(put) >= m:
            break
        a, r = rng.uniform(0, TAU), R * rng.uniform(0.36, 0.86)
        u, v = cx + r * math.cos(a), cy + r * math.sin(a)
        if any(math.dist((u, v), q) < 0.62 for q in put) or (u > ax - 1.7 and v > ay + 2.0) or u > x0 + bw - 1.3:
            continue
        put.append((u, v))
        _worker(I, rng, u, v, zr, 0.8, bare, rng.choice(["up", "up", "up", "point", "walk"]))
    _worker(I, rng, cx + 0.42, cy + 0.42, zr, 0.95, look, "up")
    # steps up to the floor
    for q in range(6):
        I.abox(x0 + 1.5, y0 + bd + 0.02 + 0.28 * (5 - q), 0, 1.3, 0.28, (q + 1) * zt / 6 - 0.02, mix(steel, WHITE, 0.15))
    _worker(I, rng, x0 + 2.1, y0 + bd + 0.9, zt * 0.5, 0.8, bare, "walk")
    # records leaning on a box, notes in the air
    rx = x0 + bw + 1.05

    def discs():
        for q in range(4):
            y = 6.2 + 0.22 * q
            I.tube((rx + 0.7, y, 0.95), 0.95, 0.06, "y", "#17161C", cap="#22212A")
            for e in (0.8, 0.62):
                I.line([(rx + 0.7 + 0.95 * e * math.cos(t), y + 0.061, 0.95 + 0.95 * e * math.sin(t)) for t in (TAU * i / 60 for i in range(61))], 1.0, mix("#22212A", WHITE, 0.25))
            I.disc((rx + 0.7, y + 0.061, 0.95), 0.32, "y", (two, acc, glow, body)[q], lw=0.7)
            I.disc((rx + 0.7, y + 0.062, 0.95), 0.05, "y", ink, False)
    I.add((rx - 0.25, 6.2, 0, rx + 1.65, 6.95, 1.9), discs)

    def note(u, v, zz, c, two_=False):
        def f():
            a, b = I.p(u, v, zz)
            q = I.s * 0.5
            H_ = k.ell(a, b, 0.24 * q, 0.17 * q, rot=-0.4) + pen(k, [(a + 0.2 * q, b - 0.05 * q), (a + 0.2 * q, b - 1.0 * q)], 0.1 * q)
            if two_:
                H_ += k.ell(a + 0.75 * q, b - 0.12 * q, 0.24 * q, 0.17 * q, rot=-0.4) + pen(k, [(a + 0.95 * q, b - 0.17 * q), (a + 0.95 * q, b - 1.12 * q)], 0.1 * q) + pen(k, [(a + 0.2 * q, b - 0.95 * q), (a + 0.95 * q, b - 1.07 * q)], 0.2 * q)
            else:
                H_ += pen(k, [(a + 0.2 * q, b - 0.95 * q), (a + 0.42 * q, b - 0.72 * q), (a + 0.4 * q, b - 0.45 * q)], 0.12 * q)
            H_ = _union(H_)
            k.put(_off(H_, I.lw * k.U * 1.1, pc.JT_ROUND), ink)
            k.put(H_, c)
        I.add((u - 0.05, v - 0.05, zz, u + 0.05, v + 0.05, zz + 0.4), f)
    for q, (u, v, zz) in enumerate(((1.4, 2.9, 4.6), (2.7, 1.2, 4.4), (x0 + bw + 0.2, 1.0, 4.3), (cx, cy - 2.6, 3.4), (x0 + bw + 2.0, 2.3, 3.5))):
        note(u, v, zz, SPARE[q], q % 2 == 0)
    _lamp(I, 0.8, 4.0, 0, 3.0, two, glow)
    _crate(I, rng, 0.7, d - 1.5, 0, 0.75, [two, acc, "#D9A066"])
    _cable(I, [(2.2, 2.4, 0), (2.7, 3.2, 0), (2.4, 4.4, 0), (3.0, 5.0, 0)], acc)
    _crowd(I, rng, [(1.2, 5.0), (1.9, 6.0), (1.1, 6.8), (2.2, 7.4), (3.4, d - 0.8), (4.0, 8.2), (6.4, 8.0), (7.4, 8.5), (8.4, 7.9), (9.6, 8.4), (w - 0.8, 4.6), (w - 1.4, 3.6), (w - 0.9, 8.6), (2.2, 8.7), (5.6, 8.8)], bare, 14)
    I.flush()
    seal(doc, W, H)
    title = "Giant Record Player As A Dance Floor With Tiny Dancing People, Speakers And Music Notes, Isometric Retro Vinyl Party Illustration"
    return doc, _out("giant_turntable", "Record Player Dance Floor", title, ["Giant Turntable Party", "Tiny People Dancing On Vinyl", "Isometric Music Illustration"], "Tiny people dance on the record of a giant turntable between big speakers.", ["turntable", "record player", "vinyl", "music", "party", "dance", "disco", "isometric", "tiny people", "dj", "speakers", "retro", "festival"], [body, two, acc, floor], bg)


STYLES = {"giant_snack": "Giant food built by tiny workers (isometric)", "toy_factory": "Toy factory with conveyor belt (isometric)", "tiny_city": "Busy tiny city (isometric)", "rocket_stages": "Rocket taken apart (isometric)", "giant_turntable": "Record player dance floor (isometric)"}
GENERATORS = {k: globals()[k] for k in STYLES}
