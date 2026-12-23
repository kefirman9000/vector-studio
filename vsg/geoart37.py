"""Two more places (own designs):
  roller_disco - a roller disco seen from above
  deep_reef    - a coral reef in many layers with light from above"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart19 import C30, SKINS, Iso, _worker
from .geoart20 import _merge, _star
from .geoart21 import _start
from .geoart32 import _limb
from .geoart5 import _off
from .retro3d import seal

# ---------------------------------------------------------------- roller disco
#        page, walls (2), carpet, line, lights (5), wood
DISCO = [("#1A1040", "#5A2A9A", "#47207E", "#2A1860", "#0C0624", ["#FF4FA8", "#3FE0E8", "#FFD23F", "#8CF06A", "#FF8A3A"], "#E8A860"), ("#F7D9C4", "#F2845C", "#DE6E4A", "#F9EBDD", "#33140E", ["#E8306A", "#2FA8B8", "#FFC93C", "#7A4FD0", "#F2743A"], "#C8783E"), ("#0B2C3E", "#1C6E8A", "#155A74", "#103F55", "#041620", ["#FF7A9A", "#FFD95A", "#5CE8D0", "#B48AF8", "#FF9F4A"], "#E0A868"), ("#F6C2D6", "#D85A9A", "#C24786", "#FBE6EE", "#34102C", ["#FF5A8A", "#3FB8D8", "#FFD84A", "#8A5AE0", "#4FCF9A"], "#E8B080")]


def roller_disco(rng, W, H, pal=None):
    from .geoart28 import _sign, _wide
    bg, w1, w2, fl, ink, lit, wood = _colors(rng, DISCO)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    n1, n2, n3, n4, n5 = lit
    w, d, h = 10.6, 10.0, 4.3
    s = min(X * 0.96 / ((w + d) * C30), Y * 0.95 / ((w + d) / 2 + h + 0.3))
    I = Iso(k, X / 2, Y / 2 - ((w + d) / 2 + 0.3 - h) * s / 2, s, ink, 0.0016)
    I.way = rng.choice([1, -1])
    I.cx = X / 2 - I.way * (w - d) * C30 * s / 2
    I.floor = fl
    F = I.face
    I.box(0, 0, -0.25, w, d, 0.25, mix(fl, ink, 0.2), top=fl)
    t = 0.18
    F([(-t, -t, h), (w, -t, h), (w, 0, h), (0, 0, h), (0, d, h), (-t, d, h)], mix(w1, WHITE, 0.35))
    F([(w, -t, -0.25), (w, 0, -0.25), (w, 0, h), (w, -t, h)], mix(w2, ink, 0.2))
    F([(-t, d, -0.25), (0, d, -0.25), (0, d, h), (-t, d, h)], mix(w1, ink, 0.12))
    F([(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)], w1)
    F([(0, 0, 0), (0, d, 0), (0, d, h), (0, 0, h)], w2)
    on_y = lambda u, z, e=0.01: (u, e, z)
    on_x = lambda u, z, e=0.01: (e, u, z)
    # rainbow stripes that run along both walls and swing up round the sign
    for i, c in enumerate((n1, n5, n3, n2)):
        z = 1.45 + 0.16 * (3 - i)
        F([on_y(0, z), on_y(w, z), on_y(w, z + 0.16), on_y(0, z + 0.16)], c, False)
        F([on_x(0, z), on_x(d, z), on_x(d, z + 0.16), on_x(0, z + 0.16)], mix(c, ink, 0.12), False)
    for on, a in ((on_y, w * 0.8), (on_x, d * 0.27)):                         # records on the wall
        for q in range(3):
            c = a - 0.95 + 0.95 * q
            for r, col in ((0.4, mix(ink, w1, 0.12)), (0.3, mix(ink, WHITE, 0.16)), (0.28, mix(ink, w1, 0.12)), (0.15, lit[(q + (on is on_x) * 2) % 5]), (0.03, ink)):
                F([on(c + r * math.cos(TAU * j / 40), 3.2 + (0.25 if q == 1 else 0) + r * math.sin(TAU * j / 40), 0.02) for j in range(40)], col, r == 0.4)
    word = rng.choice(["DISCO", "ROLLER", "GROOVE", "FUNKY"])
    hh = min(0.9, 4.6 / _wide(word, 1.0))
    a = w * 0.4
    b = _wide(word, hh) / 2 + 0.28
    Z = [on_y(a + p, 3.0 + hh / 2 + q, 0.02) for p, q in [(x_ * (b - 0.2) + 0.2 * math.cos(t_), y_ * (hh / 2 + 0.05) + 0.2 * math.sin(t_)) for x_, y_, t0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for t_ in (t0 + math.pi / 2 * i / 8 for i in range(9))]]
    F(Z, mix(ink, w1, 0.15), lw=1.2)
    I.line([*Z, Z[0]], 2.8, n2)
    for e, c in ((0.03, mix(n1, ink, 0.45)), (0.045, n1)):
        _sign(I, word, "y", e, a + (0.03 if e < 0.04 else 0), 3.0 - (0.03 if e < 0.04 else 0), hh, c)
    # ------------------------------------------------ the rink: glowing tiles in an oval with a rail
    rx0, ry0, rx1, ry1 = 2.7, 2.7, 9.2, 8.4
    ox, oy, rr = (rx0 + rx1) / 2, (ry0 + ry1) / 2, 2.0

    def oval(g):
        R = []
        for sx, sy, t0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)):
            for i in range(17):
                a = t0 + math.pi / 2 * i / 16
                R.append((ox + sx * ((rx1 - rx0) / 2 - rr) + (rr + g) * math.cos(a), oy + sy * ((ry1 - ry0) / 2 - rr) + (rr + g) * math.sin(a)))
        return R
    F([(*p, 0.002) for p in oval(0.42)], mix(wood, ink, 0.12))
    F([(*p, 0.003) for p in oval(0.12)], n3, lw=0.8)
    base = k.poly([I.p(*p, 0.004) for p in oval(0.0)])
    k.put(base, mix(ink, w1, 0.2))
    g = 0.72
    pat = rng.choice(["rings", "waves", "random", "diagonal"])
    for i in range(int((rx1 - rx0) / g) + 2):
        for j in range(int((ry1 - ry0) / g) + 2):
            x, y = rx0 + g * i, ry0 + g * j
            r = math.hypot(x + g / 2 - ox, (y + g / 2 - oy) * 1.1)
            q = {"rings": int(r / 0.62), "waves": int(i + 1.3 * math.sin(j * 0.9) + 9), "random": rng.randrange(5), "diagonal": i + j}[pat]
            c = lit[q % 5]
            T_ = _clip(k.poly([I.p(x + 0.03, y + 0.03, 0.005), I.p(x + g - 0.03, y + 0.03, 0.005), I.p(x + g - 0.03, y + g - 0.03, 0.005), I.p(x + 0.03, y + g - 0.03, 0.005)]), base, AND)
            if T_:
                k.put(T_, mix(c, WHITE, 0.12 if (i + j) % 2 else 0.34))
                T2 = _clip(k.poly([I.p(x + 0.16, y + 0.16, 0.006), I.p(x + g - 0.16, y + 0.16, 0.006), I.p(x + g - 0.16, y + g - 0.16, 0.006), I.p(x + 0.16, y + g - 0.16, 0.006)]), base, AND)
                if T2:
                    k.put(T2, mix(c, WHITE, 0.4 if (i + j) % 2 else 0.62))
    R_ = oval(0.27)                                                           # rail: posts and two bars, cut in short pieces for the right order
    gate = lambda x, y: x > ox + 1.2 and y > oy + 1.6                         # an opening at the front
    n = len(R_)
    pts = []
    for i in range(n):
        p, q = R_[i], R_[(i + 1) % n]
        m_ = max(1, round(math.hypot(q[0] - p[0], q[1] - p[1]) / 0.4))
        pts += [(p[0] + (q[0] - p[0]) * z / m_, p[1] + (q[1] - p[1]) * z / m_) for z in range(m_)]
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        if gate(*p) or gate(*q):
            continue

        def rail(p=p, q=q, i=i):
            if i % 3 == 0:
                I.line([(*p, 0), (*p, 0.62)], 2.0)
            for z in (0.36, 0.62):
                I.line([(*p, z), (*q, z)], 2.6 if z > 0.5 else 1.4)
            I.line([(*p, 0.62), (*q, 0.62)], 1.5, n2)
        I.add((min(p[0], q[0]) - 0.02, min(p[1], q[1]) - 0.02, 0, max(p[0], q[0]) + 0.02, max(p[1], q[1]) + 0.02, 0.64), rail)
    # ------------------------------------------------ people
    look = ([n1, n2, n3, n4, n5, WHITE], ink if luminance(ink) > 0.03 else mix(ink, w1, 0.3), None, SKINS)

    def skater(x, y):
        pose = rng.choice(["up", "walk", "point", "walk", "up"])
        c = rng.choice([WHITE, n1, n2, n5])

        def boots():
            for z in (-0.1, 0.12):
                u, v = I.p(x + z, y - z, 0.0)
                for r_, cc in ((I.lw, ink), (0, c)):
                    k.put(k.poly([(u - 0.09 * s - r_, v - 0.2 * s - r_), (u + 0.02 * s + r_, v - 0.2 * s - r_), (u + 0.13 * s + r_, v - 0.1 * s - r_), (u + 0.13 * s + r_, v - 0.05 * s + r_), (u - 0.09 * s - r_, v - 0.05 * s + r_)]), cc)
                for e in (-0.06, 0.09):
                    k.put(k.ell(u + e * s, v - 0.015 * s, 0.038 * s), ink)
        _worker(I, rng, x, y, 0.1, 1.2, look, pose)
        I.add((x - 0.18, y - 0.18, 0.0, x + 0.18, y + 0.18, 0.101), boots)
    P = []
    tries = 0
    while len(P) < 11 and tries < 900:
        tries += 1
        a, q = rng.uniform(0, TAU), rng.uniform(0.3, 0.8)
        x, y = ox + (rx1 - rx0) / 2 * q * math.cos(a), oy + (ry1 - ry0) / 2 * q * math.sin(a)
        if all(math.hypot(x - u, y - v) > 1.05 for u, v in P):
            P.append((x, y))
    for p in P:
        skater(*p)
    who = lambda x, y, pose=None: _worker(I, rng, x, y, 0, 1.2, look, pose)
    # ------------------------------------------------ disc jockey on a stage in the corner
    I.add((0.15, 0.15, 0, 2.7, 2.3, 0.35), lambda: (I.box(0.15, 0.15, 0, 2.55, 2.15, 0.35, mix(w1, ink, 0.35)), [I.disc((0.42 + 0.33 * i, 2.303, 0.18), 0.08, "y", lit[i % 5], False) for i in range(7)]))
    for x, y in ((0.25, 1.35), (1.95, 0.25)):
        def speaker(x=x, y=y):
            I.box(x, y, 0.35, 0.65, 0.65, 1.75, mix(ink, w1, 0.22))
            for z, r in ((0.72, 0.24), (1.3, 0.2), (1.76, 0.12)):
                for on in ("y", "x"):
                    c = (x + 0.325, y + 0.653, z + 0.1) if on == "y" else (x + 0.653, y + 0.325, z + 0.1)
                    I.disc(c, r, on, mix(ink, WHITE, 0.3), lw=0.6)
                    c = tuple(q + (0.002 if j == (1 if on == "y" else 0) else 0) for j, q in enumerate(c))
                    I.disc(c, r * 0.5, on, n1 if z < 1.5 else n3, False)
        I.add((x, y, 0.35, x + 0.65, y + 0.65, 2.1), speaker)
    _worker(I, rng, 1.05, 0.75, 0.35, 1.2, look, "up")

    def desk():
        I.box(1.05, 1.25, 0.35, 1.5, 0.65, 0.68, n4)
        F([(1.15 + 0.05, 1.903, 0.45), (2.45, 1.903, 0.45), (2.45, 1.903, 0.92), (1.2, 1.903, 0.92)], mix(ink, w1, 0.2), lw=0.6)
        for i in range(6):
            q = (0.15, 0.32, 0.24, 0.38, 0.2, 0.3)[i]
            F([(1.26 + 0.2 * i, 1.905, 0.48), (1.4 + 0.2 * i, 1.905, 0.48), (1.4 + 0.2 * i, 1.905, 0.48 + q), (1.26 + 0.2 * i, 1.905, 0.48 + q)], lit[i % 5], False)
        for x in (1.42, 2.18):
            I.disc((x, 1.57, 1.032), 0.25, "z", ink, False)
            I.disc((x, 1.57, 1.033), 0.1, "z", n1 if x < 2 else n2, False)
    I.add((1.05, 1.25, 0.35, 2.55, 1.9, 1.05), desk)
    # ------------------------------------------------ snack bar along the back wall
    def shelf():
        for z in (1.0, 1.55):
            I.box(6.9, 0.02, z - 0.06, 3.0, 0.28, 0.06, wood)
            for i in range(9):
                c = lit[(i * 2 + int(z * 2)) % 5]
                I.tube((7.08 + 0.32 * i, 0.16, z), 0.075, 0.26, "z", c)
                I.tube((7.08 + 0.32 * i, 0.16, z + 0.26), 0.03, 0.1, "z", c)
    I.add((6.9, 0.02, 0.9, 9.9, 0.3, 2.0), shelf)
    who(7.7, 0.62, "stand")
    who(9.2, 0.62, "point")

    def bar():
        I.box(6.8, 1.0, 0, 3.3, 0.6, 0.9, n5, top=mix(wood, WHITE, 0.25))
        for i in range(8):
            F([(6.92 + 0.4 * i, 1.603, 0.1), (7.2 + 0.4 * i, 1.603, 0.1), (7.2 + 0.4 * i, 1.603, 0.78), (6.92 + 0.4 * i, 1.603, 0.78)], (n3, mix(n5, WHITE, 0.55))[i % 2], lw=0.5)
        for i in range(4):
            I.tube((7.15 + 0.8 * i, 1.3, 0.9), 0.08, 0.2, "z", mix(WHITE, lit[i], 0.35))
    I.add((6.8, 1.0, 0, 10.1, 1.6, 1.15), bar)
    for i in range(4):
        x = 7.1 + 0.85 * i
        I.add((x - 0.2, 1.75, 0, x + 0.2, 2.15, 0.56), lambda x=x, i=i: (I.tube((x, 1.95, 0), 0.05, 0.46, "z", mix(ink, WHITE, 0.55)), I.tube((x, 1.95, 0.44), 0.2, 0.11, "z", lit[i % 5])))
    # ------------------------------------------------ jukebox, skate rental and a corner sofa on the other wall
    def juke():
        x, y = 0.12, 3.1
        I.box(x, y, 0, 0.7, 1.1, 1.35, wood)
        F([(x + 0.703, y + 0.1, 0.12), (x + 0.703, y + 1.0, 0.12), (x + 0.703, y + 1.0, 0.72), (x + 0.703, y + 0.1, 0.72)], n1, lw=0.8)
        for i in range(4):
            F([(x + 0.705, y + 0.2 + 0.19 * i, 0.2), (x + 0.705, y + 0.3 + 0.19 * i, 0.2), (x + 0.705, y + 0.3 + 0.19 * i, 0.64), (x + 0.705, y + 0.2 + 0.19 * i, 0.64)], n3, False)
        Arc = lambda r, e: [(x + e, y + 0.55 + r * math.cos(math.pi * i / 24), 1.35 + r * math.sin(math.pi * i / 24)) for i in range(25)]
        A, B = [I.p(*q) for q in Arc(0.55, 0.0)], [I.p(*q) for q in Arc(0.55, 0.7)]
        S = _merge([r if pc.Orientation(r) else r[::-1] for r in k.poly(A) + k.poly(B) + [z for i in range(24) for z in k.poly([A[i], A[i + 1], B[i + 1], B[i]])]])
        k.put(_off(S, I.lw * k.U / 2, pc.JT_ROUND), ink)
        k.put(S, mix(wood, WHITE, 0.2))
        for r, c in ((0.55, n2), (0.44, n3), (0.33, mix(ink, w1, 0.2))):
            F(Arc(r, 0.702), c, lw=0.6)
    I.add((0.12, 3.1, 0, 0.83, 4.2, 1.92), juke)
    who(1.35, 3.6, "point")

    def rental():
        x, y = 0.06, 4.75
        I.box(x, y, 0, 0.5, 2.3, 1.95, wood)
        for r in range(3):
            for c in range(4):
                y0, z0 = y + 0.1 + 0.55 * c, 0.12 + 0.6 * r
                F([(x + 0.502, y0, z0), (x + 0.502, y0 + 0.47, z0), (x + 0.502, y0 + 0.47, z0 + 0.5), (x + 0.502, y0, z0 + 0.5)], mix(ink, wood, 0.25), lw=0.6)
                cc = (WHITE, n1, n2, n3)[(r + c) % 4]
                q = lambda a, b: (x + 0.504, y0 + 0.235 - I.way * 0.0 + a, z0 + b)
                F([q(-0.13, 0.12), q(0.16, 0.12), q(0.16, 0.2), q(0.03, 0.27), q(0.02, 0.42), q(-0.13, 0.42)], cc, lw=0.5)
                for e in (-0.08, 0.1):
                    F([q(e + 0.045 * math.cos(TAU * i / 12), 0.075 + 0.045 * math.sin(TAU * i / 12)) for i in range(12)], n5, False)
    I.add((0.06, 4.75, 0, 0.58, 7.05, 1.95), rental)
    who(1.3, 5.6, "carry")

    def sofa():
        I.box(0.15, 7.55, 0, 0.75, 2.2, 0.42, n1)
        I.box(0.15, 7.55, 0.42, 0.26, 2.2, 0.55, mix(n1, WHITE, 0.12))
        for i in range(1, 4):
            I.line([(0.413, 7.55 + 0.55 * i, 0.42), (0.413, 7.55 + 0.55 * i, 0.97)], 0.8)
            I.line([(0.9, 7.55 + 0.55 * i, 0.0), (0.9, 7.55 + 0.55 * i, 0.42), (0.413, 7.55 + 0.55 * i, 0.42)], 0.8)
    I.add((0.15, 7.55, 0, 0.9, 9.75, 0.97), sofa)

    def table():
        I.tube((1.55, 8.65, 0), 0.07, 0.5, "z", mix(ink, WHITE, 0.55))
        I.tube((1.55, 8.65, 0.5), 0.48, 0.07, "z", n3)
        I.tube((1.4, 8.55, 0.57), 0.08, 0.22, "z", WHITE)
        I.tube((1.75, 8.8, 0.57), 0.08, 0.22, "z", n2)
    I.add((1.07, 8.17, 0, 2.03, 9.13, 0.8), table)
    for x, y, p in ((2.5, 9.45, "stand"), (4.4, 9.4, "point"), (5.2, 9.45, "stand"), (9.95, 7.4, "walk"), (10.0, 4.6, "stand"), (8.6, 9.3, "walk"), (4.6, 1.7, "stand"), (5.4, 1.35, "point")):
        who(x, y, p)
    # ------------------------------------------------ the mirror ball over the rink
    def mirror():
        u, v = I.p(ox, oy, 3.0)
        r = 0.72 * s
        k.put(k.poly([(u - I.lw * 0.7, v), (u + I.lw * 0.7, v), (u + I.lw * 0.7, v - 1.3 * s), (u - I.lw * 0.7, v - 1.3 * s)]), ink if luminance(bg) > 0.2 else mix(ink, WHITE, 0.6))
        B = k.ell(u, v, r)
        k.put(_off(B, I.lw * k.U, pc.JT_ROUND), ink)
        k.put(B, mix(ink, WHITE, 0.4))
        In = _off(B, -0.0005 * k.U, pc.JT_ROUND)
        for j in range(-5, 6):
            a0, a1 = (j - 0.42) * math.pi / 11, (j + 0.42) * math.pi / 11
            for i in range(-6, 6):
                b0, b1 = (i + 0.06) * math.pi / 12, (i + 0.94) * math.pi / 12
                T_ = [(u + r * math.cos(p) * math.sin(q), v + r * math.sin(p)) for p, q in ((a0, b0), (a0, b1), (a1, b1), (a1, b0))]
                L = math.cos((a0 + 0.6)) * math.cos(b0 + 0.6)
                c = mix(mix("#5A6A8C", lit[(i * 3 + j * 5) % 5], 0.35), WHITE, max(0, min(0.9, L * 0.75 + rng.uniform(-0.2, 0.2))))
                Z_ = _clip(k.poly(T_), In, AND) if k.poly(T_) else None
                if Z_:
                    k.put(Z_, c)
        for dx, dy, q in ((-0.35, -0.4, 0.34), (0.42, 0.1, 0.2)):
            c = (u + dx * r, v + dy * r)
            k.put(k.poly([(c[0] + (q if i % 2 == 0 else q * 0.16) * r * math.cos(TAU * i / 8), c[1] + (q if i % 2 == 0 else q * 0.16) * r * math.sin(TAU * i / 8)) for i in range(8)]), WHITE)
    I.flush()
    mirror()
    # ------------------------------------------------ a big thing on a small plate in each free corner
    q_ = min(0.088, X * 0.075) if Y < 1.3 else 0.13
    at = [(0.125 * X, 0.135), (X - 0.125 * X, 0.135), (0.125 * X, Y - 0.115), (X - 0.125 * X, Y - 0.115)] if Y < 1.3 else [(X * 0.22, Y * 0.13), (X * 0.78, Y * 0.13), (X * 0.22, Y * 0.89), (X * 0.78, Y * 0.89)]
    for (u, v), what, c in zip(at, rng.sample(["skate", "radio", "disc", "mic", "tape", "shake"], 4), rng.sample(lit, 4)):
        J = Iso(k, u, v, q_ * 0.62, ink, 0.0018)
        J.floor = c
        J.way = rng.choice([1, -1])
        c2, c3 = rng.sample([z for z in lit if z != c], 2)
        J.box(-1, -1, -0.24, 2, 2, 0.24, c)
        J.face([(-0.8, -0.8, 0.001), (0.8, -0.8, 0.001), (0.8, 0.8, 0.001), (-0.8, 0.8, 0.001)], mix(c, WHITE, 0.55), lw=0.7)
        if what == "skate":                                                   # a boot with four wheels, cut from a profile
            for x in (-0.42, 0.4):
                J.tube((x, -0.3, 0.16), 0.16, 0.14, "y", c3)
            y0, y1 = -0.22, 0.26
            Pf = [(-0.6, 0.34), (0.66, 0.34), (0.68, 0.56), (0.5, 0.74), (0.14, 0.82), (0.02, 1.0), (0.02, 1.62), (-0.6, 1.62)]
            J.face([(0.68, y0, 0.34), (0.68, y1, 0.34), (0.68, y1, 0.56), (0.68, y0, 0.56)], mix(WHITE, ink, 0.25))
            for p, q in zip(Pf[2:6], Pf[3:7]):
                J.face([(p[0], y0, p[1]), (p[0], y1, p[1]), (q[0], y1, q[1]), (q[0], y0, q[1])], mix(WHITE, ink, 0.12), lw=0.6)
            J.face([(-0.6, y0, 1.62), (0.02, y0, 1.62), (0.02, y1, 1.62), (-0.6, y1, 1.62)], mix(ink, c2, 0.35))
            J.face([(p, y1, q) for p, q in Pf], WHITE)
            J.face([(-0.6, y1 + 0.002, 1.34), (0.02, y1 + 0.002, 1.34), (0.02, y1 + 0.002, 1.5), (-0.6, y1 + 0.002, 1.5)], c2, lw=0.5)
            J.face([(-0.62, y1 + 0.002, 0.3), (0.68, y1 + 0.002, 0.3), (0.68, y1 + 0.002, 0.42), (-0.62, y1 + 0.002, 0.42)], c2, lw=0.6)
            for q in range(4):
                J.line([(-0.14 + 0.05 * q, y1 + 0.004, 1.2 - 0.12 * q), (0.06 + 0.08 * q, y1 + 0.004, 1.16 - 0.12 * q)], 1.4)
            for x in (-0.42, 0.4):
                J.tube((x, y1 - 0.02, 0.16), 0.17, 0.12, "y", c3)
                J.disc((x, y1 + 0.102, 0.16), 0.06, "y", WHITE, False)
        elif what == "radio":
            J.box(-0.85, -0.2, 0.0, 1.7, 0.42, 0.85, c2)
            J.line([(-0.6, 0.0, 0.85), (-0.6, 0.0, 1.12), (0.6, 0.0, 1.12), (0.6, 0.0, 0.85)], 3.0)
            for x in (-0.5, 0.5):
                for r, z in ((0.27, ink), (0.2, mix(ink, WHITE, 0.35)), (0.09, c3)):
                    J.disc((x, 0.222, 0.36), r, "y", z, False)
            J.face([(-0.18, 0.222, 0.2), (0.18, 0.222, 0.2), (0.18, 0.222, 0.5), (-0.18, 0.222, 0.5)], mix(ink, w1, 0.2), lw=0.5)
            J.face([(-0.7, 0.222, 0.68), (0.7, 0.222, 0.68), (0.7, 0.222, 0.78), (-0.7, 0.222, 0.78)], WHITE, lw=0.5)
        elif what == "disc":
            for i in range(4):
                J.box(-0.75, -0.75, 0.09 * i, 1.5, 1.5, 0.09, lit[(i * 2) % 5])
            for r, z in ((0.62, ink), (0.5, mix(ink, WHITE, 0.22)), (0.47, ink), (0.22, c2), (0.04, ink)):
                J.disc((0, 0, 0.361), r, "z", z, False)
        elif what == "mic":
            J.tube((0, 0, 0), 0.42, 0.1, "z", mix(ink, w1, 0.3))
            J.tube((0, 0, 0.1), 0.06, 1.0, "z", mix(ink, WHITE, 0.6))
            a, b = J.p(0, 0, 1.45)
            Bm = k.box(a - 0.3 * J.s, b - 0.48 * J.s, a + 0.3 * J.s, b + 0.4 * J.s, 0.28 * J.s)
            k.put(_off(Bm, 0.0012 * k.U, pc.JT_ROUND), ink)
            k.put(Bm, mix(WHITE, ink, 0.14))
            for q in range(5):
                k.put(_clip(k.poly([(a - J.s, b + (-0.34 + 0.15 * q) * J.s), (a + J.s, b + (-0.34 + 0.15 * q) * J.s), (a + J.s, b + (-0.28 + 0.15 * q) * J.s), (a - J.s, b + (-0.28 + 0.15 * q) * J.s)]), Bm, AND), c2 if q == 2 else mix(ink, WHITE, 0.25))
        elif what == "tape":
            J.box(-0.8, -0.1, 0, 1.6, 0.26, 1.05, c2)
            J.face([(-0.66, 0.162, 0.34), (0.66, 0.162, 0.34), (0.66, 0.162, 0.93), (-0.66, 0.162, 0.93)], WHITE, lw=0.6)
            J.face([(-0.42, 0.164, 0.46), (0.42, 0.164, 0.46), (0.42, 0.164, 0.76), (-0.42, 0.164, 0.76)], ink, False)
            for x in (-0.25, 0.25):
                J.disc((x, 0.166, 0.61), 0.11, "y", WHITE, False)
                J.disc((x, 0.168, 0.61), 0.045, "y", ink, False)
            J.face([(-0.45, 0.164, 0.0), (0.45, 0.164, 0.0), (0.36, 0.164, 0.22), (-0.36, 0.164, 0.22)], mix(c2, ink, 0.3), lw=0.6)
        else:                                                                 # a milk shake
            J.tube((0, 0, 0), 0.34, 0.07, "z", WHITE)
            J.tube((0, 0, 0.07), 0.1, 0.2, "z", mix(WHITE, c2, 0.3))
            J.tube((0, 0, 0.27), 0.22, 0.85, "z", mix(c2, WHITE, 0.45), r2=0.42)
            for x, y, z, r in ((-0.18, 0.05, 1.2, 0.24), (0.2, 0.05, 1.2, 0.24), (0, 0.1, 1.2, 0.26), (0, 0, 1.42, 0.22)):
                a, b = J.p(x, y, z)
                k.put(k.ell(a, b, r * J.s + 0.0011), ink)
                k.put(k.ell(a, b, r * J.s), WHITE)
            J.line([(0.15, 0, 1.3), (0.35, 0, 2.0)], 5.5)
            J.line([(0.15, 0, 1.3), (0.35, 0, 2.0)], 3.6, c3)
            a, b = J.p(0, 0, 1.68)
            k.put(k.ell(a, b, 0.12 * J.s + 0.0011), ink)
            k.put(k.ell(a, b, 0.12 * J.s), "#F0304E")
    seal(doc, W, H)
    title = "Retro Roller Disco With Glowing Dance Floor, Mirror Ball, Skaters, DJ And Snack Bar, Isometric Seventies Interior"
    return doc, _out("roller_disco", "Isometric Roller Disco", title, ["Isometric Roller Rink", "Seventies Disco Interior", "Retro Skate Party"], "Skaters circle on a glowing floor under a mirror ball; a DJ plays, others wait at the snack bar and the skate rental.",
                     ["roller disco", "roller skating", "disco", "1970s", "dance floor", "mirror ball", "isometric", "party", "dj", "retro", "interior", "people", "jukebox"], [w1, *lit[:3]], bg)


# ---------------------------------------------------------------- the reef
#        light, middle, dark, coral colours, name
REEF = [("#C8FBF2", "#1FA0B8", "#06283E", ["#FF7A6A", "#FFB23F", "#F25A9A", "#8A6AE0", "#FFE07A"], "Turquoise"), ("#BFE4FF", "#2F6FD0", "#0A1440", ["#FF6F9A", "#FF9F4A", "#5CE0D8", "#B07AF0", "#FFE27A"], "Blue"), ("#FFD9EC", "#A05AC8", "#22104A", ["#FF8A5C", "#FFD04A", "#FF5F9E", "#4FD8D0", "#F9A8D0"], "Violet"), ("#F4F9C0", "#3FAE88", "#07302E", ["#FF7A4D", "#FFC83A", "#E84F7A", "#7AE0C0", "#F9A0A0"], "Emerald"), ("#FFE4B8", "#E0707A", "#2C1040", ["#FFC94A", "#FF8F6A", "#5CC8D8", "#F2558A", "#FFF0A8"], "Sunset")]


def deep_reef(rng, W, H, pal=None):
    light, mid, dark, cor, name = _colors(rng, REEF)
    doc, k, X, Y, m = _start(W, H, light, dark)
    v = rng.uniform
    tone = lambda t: mix(light, mid, t / 0.5) if t < 0.5 else mix(mid, dark, (t - 0.5) / 0.5)
    cx = X * v(0.38, 0.62)
    N = 110
    for q in range(N, 0, -1):                                                 # light spreads from the surface
        k.put(k.ell(cx, -0.12, 1.75 * q / N * max(1, X * 0.75), 1.5 * Y * q / N), tone(0.06 + 0.66 * (q / N) ** 0.8))
    for q in range(7):                                                        # rays
        a = (q - 3) * 0.17 + v(-0.05, 0.05)
        w_ = v(0.02, 0.06)
        L = Y * v(0.75, 1.0)
        x0 = cx + (q - 3) * 0.05
        for i in range(3):
            z = 1 - 0.28 * i
            k.put(k.poly([(x0 - 0.01 * z, -0.1), (x0 + 0.012 * z, -0.1), (x0 + L * math.tan(a) + w_ * 1.6 * z, L * z), (x0 + L * math.tan(a) * 1.0 - w_ * z, L * z)]), tone(0.2 - 0.045 * i + 0.05 * abs(q - 3))) if i == 0 else None

    def frond(x, y, L, c, sway, w):
        """Kelp: a stem with long leaves on both sides."""
        S = smooth([(x, y), (x + sway * 0.6, y - L * 0.35), (x - sway * 0.4, y - L * 0.7), (x + sway * 0.5, y - L)], False, 14)
        n = len(S)
        Z = pen(k, S, w * 0.4)
        for i in range(3, n - 1, 3):
            for z in (-1, 1):
                q = w * 4.2 * (1 - 0.55 * i / n)
                M = _rot(smooth([(0, 0), (q * 0.5, -q * 0.14), (q, 0), (q * 0.5, q * 0.14)], True, 6), -math.pi / 2 + z * 0.75)
                Z += k.poly([(S[i][0] + a, S[i][1] + b) for a, b in M])
        k.put(_merge([r if pc.Orientation(r) else r[::-1] for r in Z]), c)

    def branch(x, y, L, c, c2, w):
        """Coral that forks again and again."""
        Z, T_ = [], []

        def grow(x, y, a, L, w, n):
            q = (x + L * math.cos(a), y + L * math.sin(a))
            Z.extend(k.poly(_limb([(x, y), ((x + q[0]) / 2 + 0.06 * L * math.sin(a), (y + q[1]) / 2), q], w, w * 0.78)[0]))
            Z.extend(k.ell(*q, w * 0.39))
            if n:
                for z in (-1, 1) if rng.random() < 0.85 else (-1, 0.1, 1):
                    grow(*q, a + z * v(0.32, 0.55), L * v(0.68, 0.86), w * 0.76, n - 1)
            else:
                T_.extend(k.ell(*q, w * 0.36))
        for a in (-0.35, 0.05, 0.4):
            grow(x + a * 0.05, y, -math.pi / 2 + a, L * 0.36, w, 3)
        k.put(_merge([r if pc.Orientation(r) else r[::-1] for r in Z]), c)
        k.put(_merge(T_), c2)

    def fan(x, y, r, c, c2):
        """A fan with veins."""
        A = k.poly([(x - 0.06 * r, y + 0.05 * r)] + [(x + r * (1 + 0.045 * math.sin(i * 1.9)) * math.cos(-math.pi * (0.06 + 0.88 * i / 40)), y - 0.12 * r + r * (1 + 0.045 * math.sin(i * 1.9)) * math.sin(-math.pi * (0.06 + 0.88 * i / 40))) for i in range(41)][::-1] + [(x + 0.06 * r, y + 0.05 * r)])
        k.put(A, c)
        Z = []
        for i in range(9):
            a = -math.pi * (0.1 + 0.8 * i / 8)
            Z += pen(k, [(x, y), (x + r * 0.9 * math.cos(a), y - 0.1 * r + r * 0.9 * math.sin(a))], 0.022 * r)
        for q in (0.4, 0.6, 0.8):
            Z += pen(k, [(x + q * r * math.cos(-math.pi * (0.1 + 0.8 * i / 30)), y - 0.1 * r + q * r * math.sin(-math.pi * (0.1 + 0.8 * i / 30))) for i in range(31)], 0.016 * r)
        k.put(_clip(_merge([z if pc.Orientation(z) else z[::-1] for z in Z]), A, AND), c2)

    def tubes(x, y, h, c, c2):
        """Sponges like a bunch of pipes."""
        for u, q in ((-0.42, 0.72), (0.4, 0.8), (-0.16, 1.0), (0.18, 0.62)):
            w = 0.15 * h
            a, b = x + u * h * 0.75, y - q * h
            k.put(k.poly([(a - w * 0.75, y + 0.02), (a - w, b), (a + w, b), (a + w * 0.75, y + 0.02)]), c)
            k.put(k.poly([(a + w * 0.35, y + 0.02), (a + w * 0.5, b), (a + w, b), (a + w * 0.75, y + 0.02)]), mix(c, dark, 0.16))
            k.put(k.ell(a, b, w * 1.08, w * 0.42), mix(c, light, 0.28))
            k.put(k.ell(a, b, w * 0.72, w * 0.25), mix(c, dark, 0.5))
        del c2

    def brain(x, y, r, c, c2):
        """A dome with winding grooves."""
        A = _clip(k.ell(x, y, r, r * 0.78), k.poly([(x - 2 * r, y - 2 * r), (x + 2 * r, y - 2 * r), (x + 2 * r, y + 0.02), (x - 2 * r, y + 0.02)]), AND)
        k.put(A, c)
        for q in range(1, 5):
            t = q / 5
            k.put(_clip(pen(k, [(x + r * t * (1 + 0.09 * math.sin(i * 0.9 + q)) * math.cos(-math.pi * i / 40), y - 0.03 * r + r * 0.78 * t * (1 + 0.09 * math.sin(i * 0.9 + q)) * math.sin(-math.pi * i / 40)) for i in range(41)], r * 0.05), A, AND), c2)

    def anemone(x, y, r, c, c2):
        for i in range(11):
            a = -math.pi * (0.08 + 0.84 * i / 10)
            L = r * (1.0 + 0.16 * math.sin(i * 2.1))
            S = smooth([(x + 0.2 * r * math.cos(a), y), (x + 0.55 * L * math.cos(a), y - 0.55 * L * abs(math.sin(a)) - 0.12 * r), (x + L * math.cos(a) * 0.9, y - L * abs(math.sin(a)) - 0.1 * r)], False, 8)
            k.put(k.poly(_limb(S, r * 0.2, r * 0.13)[0]) + k.ell(*S[-1], r * 0.1), c if i % 2 else mix(c, light, 0.16))
            k.put(k.ell(*S[-1], r * 0.075), c2)
        k.put(k.poly([(x - 0.42 * r, y - 0.1 * r), (x + 0.42 * r, y - 0.1 * r), (x + 0.5 * r, y + 0.3 * r), (x - 0.5 * r, y + 0.3 * r)]), mix(c, dark, 0.22))

    def fish(x, y, r, f, c, c2, kind=0):
        P = lambda pts: k.poly([(x + f * a * r, y + b * r) for a, b in pts])
        if kind == 0:                                                         # slim one of a school
            k.put(P(smooth([(-1, 0), (-0.4, -0.3), (0.4, -0.22), (0.9, 0), (0.4, 0.22), (-0.4, 0.3)], True, 6)) + P([(0.75, 0), (1.35, -0.35), (1.2, 0), (1.35, 0.35)]), c)
            return
        k.put(P(smooth([(0.6, 0), (1.05, -0.5), (1.25, -0.42), (1.08, 0), (1.25, 0.42), (1.05, 0.5)], True, 8)), c2)
        k.put(P(smooth([(-0.3, -0.5), (0.1, -1.0), (0.6, -0.75), (0.5, -0.3)], True, 8)) + P(smooth([(-0.1, 0.5), (0.3, 0.9), (0.55, 0.65), (0.45, 0.3)], True, 8)), c2)
        B = P(smooth([(-1, 0.03), (-0.55, -0.5), (0.1, -0.62), (0.65, -0.2), (0.75, 0), (0.65, 0.2), (0.1, 0.62), (-0.55, 0.5)], True, 10))
        k.put(B, c)
        for a, w_ in ((-0.4, 0.16), (0.14, 0.18), (0.58, 0.1)):
            Z = _clip(P(smooth([(a - w_ / 2, -1), (a - w_ / 2 - 0.1, 0), (a - w_ / 2, 1)], False, 8) + smooth([(a + w_ / 2, 1), (a + w_ / 2 - 0.1, 0), (a + w_ / 2, -1)], False, 8)), B, AND)
            if Z:
                k.put(Z, WHITE if kind == 1 else c2)
        k.put(k.ell(x - f * 0.68 * r, y - 0.12 * r, 0.12 * r), WHITE)
        k.put(k.ell(x - f * 0.7 * r, y - 0.12 * r, 0.065 * r), dark)
        k.put(P(smooth([(-0.18, 0.05), (0.1, -0.08), (0.18, 0.1), (0.02, 0.25)], True, 6)), mix(c, dark, 0.18))
    # ------------------------------------------------ far rocks, then a big visitor, then the reef
    LAY = 5
    ground = lambda t: Y * (0.68 if Y < 1.3 else 0.74) + (Y * 0.34 if Y < 1.3 else Y * 0.27) * t
    big = rng.choice(["whale", "turtle", "wreck", "jelly", "manta", "turtle", "whale"])
    gap = lambda x, t: max(0.0, abs(x - cx) / (X / 2) - 0.25)                 # the reef climbs at both sides

    def ridge(t, c, rough, seed):
        L = []
        for i in range(81):
            x = -0.05 + (X + 0.1) * i / 80
            e = gap(x, t)
            L.append((x, ground(t) - (0.42 - 0.12 * t) * e ** 1.25 * (1 if Y < 1.3 else 1.2) - rough * (math.sin(i * 0.42 + seed) + 0.5 * math.sin(i * 0.93 + 2 * seed))))
        k.put(k.poly(L + [(X + 0.1, Y + 0.1), (-0.1, Y + 0.1)]), c)
        return lambda x: L[max(0, min(80, round((x + 0.05) / (X + 0.1) * 80)))][1]
    for j in range(2):                                                        # needles of rock in the distance
        c = tone(0.3 + 0.1 * j)
        for q in range(4):
            x = X * (0.04 + 0.12 * q + 0.03 * j) if q < 2 else X * (0.74 + 0.13 * (q - 2) + 0.04 * j)
            h_ = v(0.35, 0.6) * (1 - 0.15 * j)
            w_ = v(0.05, 0.09)
            top = ground(0) - h_
            S = smooth([(x - w_ * 1.5, Y), (x - w_ * 0.9, ground(0) - h_ * 0.4), (x - w_ * 0.75, ground(0) - h_ * 0.7), (x - w_ * 0.3, top), (x + w_ * 0.4, top + 0.02), (x + w_ * 0.7, ground(0) - h_ * 0.6), (x + w_ * 1.0, ground(0) - h_ * 0.3), (x + w_ * 1.6, Y)], False, 10)
            k.put(k.poly(S), c)
        ridge(-0.28 + 0.12 * j, tone(0.34 + 0.1 * j), 0.008, j * 2.0)
    bx, by, bs = cx + v(-0.04, 0.04), Y * (0.4 if Y < 1.3 else 0.42), min(0.36, X * 0.36)
    f = rng.choice([1, -1])
    tl = f * v(-0.35, -0.15) if big == "manta" else 0.0
    B0 = lambda pts: [(bx + p, by + q) for p, q in _rot([(f * a * bs, b * bs) for a, b in pts], tl)]
    B = lambda pts, n=12, sm=True: k.poly(B0(smooth(pts, True, n) if sm else pts))
    dk2 = tone(0.8)
    if big == "whale":
        Bd = B([(-1.0, 0.02), (-0.92, -0.17), (-0.55, -0.27), (0.0, -0.24), (0.5, -0.1), (0.86, -0.06), (0.84, 0.02), (0.45, 0.1), (0.0, 0.2), (-0.5, 0.24), (-0.88, 0.17)])
        k.put(B([(0.8, -0.05), (0.98, -0.12), (1.12, -0.3), (1.16, -0.12), (1.08, -0.02), (1.2, 0.12), (1.06, 0.1), (0.9, 0.02)]), dk2)
        k.put(Bd, dk2)
        Bl = _clip(B([(-1.05, 0.06), (-0.7, 0.07), (-0.2, 0.1), (0.3, 0.12), (0.0, 0.4), (-0.9, 0.4)]), Bd, AND)
        k.put(Bl, mix(light, mid, 0.35))
        for q in range(6):
            k.put(_clip(pen(k, [(bx + f * a * bs, by + b * bs) for a, b in smooth([(-0.98, 0.075 + 0.026 * q), (-0.5, 0.1 + 0.03 * q), (0.1, 0.12 + 0.024 * q)], False, 10)], 0.006 * bs), Bl, AND), tone(0.62))
        k.put(B([(-0.42, 0.12), (-0.2, 0.14), (-0.08, 0.42), (-0.18, 0.5), (-0.32, 0.36)]), mix(dk2, dark, 0.35))
        k.put(k.ell(bx - f * 0.7 * bs, by + 0.03 * bs, 0.018 * bs), light)
        k.put(k.ell(bx - f * 0.703 * bs, by + 0.032 * bs, 0.01 * bs), dark)
        k.put(B([(0.34, -0.15), (0.46, -0.25), (0.5, -0.1)]), dk2)
    elif big == "turtle":
        g1, g2 = mix(cor[1], mid, 0.35), mix(dark, mid, 0.35)
        bs *= 0.92
        k.put(B([(0.3, 0.12), (0.62, 0.3), (0.72, 0.5), (0.5, 0.42), (0.2, 0.26)]), mix(g1, dark, 0.3))
        k.put(B([(-0.3, 0.1), (-0.2, 0.42), (0.05, 0.72), (0.02, 0.4), (-0.02, 0.2)]), mix(g1, dark, 0.3))
        k.put(B([(-0.42, -0.02), (-0.62, -0.14), (-0.84, -0.12), (-0.92, 0.02), (-0.8, 0.12), (-0.5, 0.14)]), g1)
        k.put(k.ell(bx - f * 0.78 * bs, by - 0.03 * bs, 0.032 * bs), light)
        k.put(k.ell(bx - f * 0.785 * bs, by - 0.03 * bs, 0.02 * bs), dark)
        k.put(B([(-0.55, 0.12), (-0.1, 0.24), (0.4, 0.22), (0.62, 0.12), (0.3, 0.3), (-0.3, 0.3)]), mix(g1, light, 0.5))
        Sh = B([(-0.56, 0.12), (-0.42, -0.14), (-0.08, -0.29), (0.3, -0.2), (0.58, 0.02), (0.7, 0.14), (0.3, 0.21), (-0.2, 0.22)])
        k.put(Sh, g2)
        for a, b, r in ((-0.32, 0.0, 0.13), (-0.08, -0.1, 0.15), (0.18, -0.05, 0.14), (0.4, 0.05, 0.11), (-0.12, 0.13, 0.11), (0.12, 0.13, 0.11)):
            Z = _clip(B([(a + r * math.cos(TAU * i / 6 + 0.4), b + r * 0.85 * math.sin(TAU * i / 6 + 0.4)) for i in range(6)], 1, False), _off(Sh, -0.012 * bs * k.U, pc.JT_ROUND), AND)
            if Z:
                k.put(_off(Z, -0.012 * bs * k.U, pc.JT_ROUND), mix(cor[1], g2, 0.35 if b < 0.05 else 0.55))
        Fl = B([(-0.34, 0.12), (-0.5, 0.36), (-0.44, 0.7), (-0.3, 0.86), (-0.24, 0.52), (-0.1, 0.22)])
        k.put(Fl, g1)
        for a, b, r in ((-0.36, 0.36, 0.05), (-0.28, 0.28, 0.04), (-0.36, 0.52, 0.045), (-0.33, 0.66, 0.035), (-0.7, 0.04, 0.03), (-0.6, 0.02, 0.035)):
            k.put(B([(a + r * math.cos(TAU * i / 6), b + r * math.sin(TAU * i / 6)) for i in range(6)], 1, False), mix(g1, dark, 0.4))
    elif big == "manta":
        k.put(pen(k, B0(smooth([(0.44, 0.0), (0.8, 0.12), (1.2, 0.12), (1.45, 0.24)], False, 14)), 0.018 * bs), dk2)
        half = [(-0.5, -0.05), (-0.36, -0.16), (-0.12, -0.46), (0.3, -0.92), (0.33, -0.55), (0.42, -0.16), (0.5, -0.03)]
        k.put(B(half + [(a, -b) for a, b in reversed(half)], 14), dk2)
        half = [(-0.38, -0.05), (-0.12, -0.26), (0.2, -0.5), (0.24, -0.2), (0.36, -0.03)]
        k.put(B(half + [(a, -b) for a, b in reversed(half)], 12), mix(dk2, mid, 0.35))
        for z in (-1, 1):
            k.put(B([(-0.46, 0.0 + z * 0.05), (-0.64, 0.02 + z * 0.1), (-0.7, 0.02 + z * 0.02), (-0.5, 0.02 + z * 0.015)], 8), dk2)
            k.put(k.ell(*B0([(-0.42, z * 0.09)])[0], 0.017 * bs), light)
        for a, b in ((0.05, -0.12), (0.12, 0.0), (0.05, 0.12), (0.17, -0.22), (0.17, 0.22)):
            k.put(k.ell(*B0([(a, b)])[0], 0.018 * bs), light)
    elif big == "jelly":
        for a, b, r, c in ((0.0, -0.1, 0.42, cor[2]), (-0.85, 0.2, 0.22, cor[3]), (0.8, 0.12, 0.26, cor[0])):
            x, y, q = bx + a * bs, by + b * bs, r * bs
            for i in range(9):                                                # threads
                u = (i - 4) / 4.4
                S = smooth([(x + u * q * 0.85, y), (x + u * q * 0.9 + 0.12 * q * math.sin(i * 2), y + q * 0.8), (x + u * q * 0.7 - 0.14 * q * math.sin(i * 2), y + q * 1.6), (x + u * q * 0.8 + 0.1 * q, y + q * (2.1 + 0.4 * math.cos(i * 1.7)))], False, 12)
                k.put(k.poly(_limb(S, q * (0.1 if i % 2 else 0.17), q * 0.02)[0]), mix(c, light, 0.3 if i % 2 else 0.12))
            D = k.poly([(x + q * math.cos(math.pi + math.pi * i / 40), y + 0.05 * q + q * 0.95 * math.sin(math.pi + math.pi * i / 40)) for i in range(41)] + [(x + q * (1 - 2 * i / 48), y + 0.05 * q + 0.11 * q * abs(math.sin(i * math.pi / 8))) for i in range(49)])
            k.put(D, c)
            k.put(_clip(D, k.ell(x + 0.12 * q, y + 0.2 * q, q * 0.98, q * 0.95), SUB), mix(c, light, 0.45))
            for u in (-0.5, 0.0, 0.5):
                k.put(k.poly(smooth([(x + u * q * 0.9, y - q * (0.7 - 0.35 * abs(u))), (x + (u + 0.12) * q, y - q * 0.3), (x + u * q, y - 0.06 * q), (x + (u - 0.12) * q, y - q * 0.3)], True, 8)), mix(c, light, 0.28))
    else:                                                                     # an old ship on the ground
        by = ground(0.02) - 0.16
        bs *= 1.05
        c = tone(0.62)
        for a, h_ in ((-0.35, 0.95), (0.25, 0.75)):
            k.put(k.poly([(bx + f * (a - 0.02) * bs, by), (bx + f * (a - 0.13) * bs, by - h_ * bs), (bx + f * (a - 0.1) * bs, by - h_ * bs), (bx + f * (a + 0.03) * bs, by)]), c)
            for q in (0.55, 0.85):
                k.put(pen(k, [(bx + f * (a - 0.1 * q - 0.24) * bs, by - h_ * q * bs - 0.02), (bx + f * (a - 0.1 * q + 0.24) * bs, by - h_ * q * bs + 0.03)], 0.02 * bs), c)
        k.put(pen(k, [(bx - f * 0.45 * bs, by - 0.93 * bs), (bx - f * 1.12 * bs, by - 0.1 * bs)], 0.008 * bs) + pen(k, [(bx - f * 0.45 * bs, by - 0.93 * bs), (bx + f * 0.16 * bs, by - 0.7 * bs)], 0.008 * bs) + pen(k, [(bx + f * 0.16 * bs, by - 0.72 * bs), (bx + f * 0.84 * bs, by - 0.28 * bs)], 0.008 * bs), c)
        Hl = B([(-1.15, -0.18), (-0.75, -0.02), (0.0, 0.02), (0.45, -0.04), (0.5, -0.24), (0.88, -0.3), (0.84, 0.2), (0.6, 0.62), (-0.6, 0.62), (-0.92, 0.25)], 1, False)
        k.put(Hl, tone(0.7))
        for q in range(4):
            k.put(_clip(pen(k, [(bx + f * a * bs, by + (b + 0.13 * q) * bs) for a, b in smooth([(-1.1, 0.0), (-0.5, 0.12), (0.3, 0.12), (0.9, 0.0)], False, 10)], 0.012 * bs), Hl, AND), tone(0.86))
        for a, b, r in ((-0.3, 0.28, 0.13), (0.42, 0.2, 0.09)):
            k.put(B([(a + r * (1 if i % 2 else 0.7) * math.cos(TAU * i / 9), b + r * 0.9 * (1 if i % 2 else 0.75) * math.sin(TAU * i / 9)) for i in range(9)], 1, False), dark)
        for a in (0.58, 0.72):
            k.put(B([(a - 0.04, -0.2), (a + 0.04, -0.21), (a + 0.04, -0.12), (a - 0.04, -0.11)], 1, False), cor[4])
    for _ in range(2):                                                        # schools of small fish
        x, y, f2, c = X * rng.choice([v(0.08, 0.25), v(0.72, 0.9)]), Y * v(0.1, 0.34), rng.choice([1, -1]), tone(v(0.55, 0.72))
        for i in range(15):
            fish(x + v(-0.12, 0.12), y + v(-0.05, 0.05), v(0.008, 0.013), f2, c, c)
    used = []
    for j in range(LAY):
        t = j / (LAY - 1)
        c = tone(0.46 + 0.5 * t)
        n = [9, 8, 7, 5, 4][j] + (2 if X > 1.4 else 0)
        # the plants stand on their ridge; the ridge itself comes after them and hides their feet
        L_ = []
        seed = v(0, 6)
        base = lambda x, t=t, seed=seed: ground(t * 0.9 - 0.06) - (0.42 - 0.12 * t) * gap(x, t) ** 1.25 * (1 if Y < 1.3 else 1.2) + 0.012
        for i in range(n):
            x = X * (i + v(0.2, 0.8)) / n
            if j >= 3 and abs(x - cx) < 0.2 * X:
                x += (0.16 if x > cx else -0.16) * X
            L_.append(x)
        for x in L_:
            y = base(x)
            z = 0.55 + 0.75 * t
            vivid = lambda q: mix(cor[q % 5], tone(0.5 + 0.3 * t), 0.62 - 0.55 * min(1, t * 1.5))
            q = rng.randrange(5)
            kind = rng.choice([o for o in ("branch", "fan", "tubes", "brain", "anemone", "kelp", "kelp", "branch") if o not in used[-2:]])
            used.append(kind)
            if kind == "kelp":
                for u in (-0.03, 0.0, 0.035):
                    frond(x + u * z, y + 0.02, v(0.22, 0.42) * z, mix(c, mid, 0.25), v(-0.04, 0.04), 0.013 * z)
            elif kind == "branch":
                branch(x, y + 0.02, v(0.17, 0.24) * z, vivid(q), mix(vivid(q), WHITE, 0.4), 0.021 * z)
            elif kind == "fan":
                fan(x, y + 0.01, v(0.075, 0.115) * z, vivid(q), mix(vivid(q), dark, 0.3))
            elif kind == "tubes":
                tubes(x, y, v(0.1, 0.15) * z, vivid(q), None)
            elif kind == "brain":
                brain(x, y + 0.01, v(0.055, 0.09) * z, vivid(q), mix(vivid(q), dark, 0.3))
            else:
                anemone(x, y - 0.01, v(0.055, 0.08) * z, vivid(q), mix(vivid(q + 1), WHITE, 0.3))
        ridge(t * 0.9 - 0.06, c, 0.007 + 0.004 * t, seed)
        if j < LAY - 1:
            r_ = v(0.022, 0.034) * (0.7 + 0.6 * t)
            for _ in range(2 + (X > 1.2)):
                x = X * v(0.1, 0.9)
                fish(x, base(x) - v(0.1, 0.26), r_ * v(0.8, 1.1), rng.choice([1, -1]), mix(cor[(j * 2 + _) % 5], tone(0.5), 0.35 - 0.3 * t), mix(cor[(j * 2 + _ + 1) % 5], tone(0.5), 0.35 - 0.3 * t), rng.choice([1, 2]))
    for _ in range(int(7 * X) + 3):                                           # bubbles in strings
        x, y = X * v(0.04, 0.96), Y * v(0.2, 0.9)
        for i in range(rng.randrange(2, 5)):
            r = v(0.004, 0.011)
            a, b = x + 0.012 * math.sin(i * 1.9), y - 0.035 * i
            k.put(_clip(k.ell(a, b, r), k.ell(a, b, r * 0.78), SUB), mix(light, WHITE, 0.3))
            k.put(k.ell(a - r * 0.3, b - r * 0.3, r * 0.2), WHITE)
    seal(doc, W, H)
    what = {"whale": "A Whale", "turtle": "A Sea Turtle", "wreck": "A Sunken Ship", "jelly": "Jellyfish", "manta": "A Manta Ray"}[big]
    title = "%s Coral Reef With %s, Tropical Fish And Sunlight From Above, Layered Underwater Landscape" % (name, what)
    return doc, _out("deep_reef", "%s Reef With %s" % (name, what), title, ["Coral Reef Landscape", "Layered Underwater Scene", "%s Ocean Background" % name], "Layers of coral and kelp frame %s in the light that falls from the surface." % what.lower(),
                     ["coral reef", "underwater", "ocean", "sea", "fish", what.split()[-1].lower(), "tropical", "marine life", "layers", "landscape", "kelp", "bubbles", "nature"], [mid, dark, *cor[:2]], light)


STYLES = {"roller_disco": "Roller disco (isometric)", "deep_reef": "Coral reef in many layers"}
GENERATORS = {k: globals()[k] for k in STYLES}
del _star
