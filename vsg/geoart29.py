"""Clowns in the manner of the shaded still life (own designs):
  shaded_clown - portraits from flat bright shapes with soft dark edges
  shaded_melt  - the same clowns while they melt"""
import math

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _drips, _merge, _star
from .geoart21 import _start
from .geoart27 import _petal, _soft
from .retro3d import seal

#        ground, disc behind, shade, face, red, four bright colours, leaf
TENT = [("#0B0709", "#1B1318", "#0B0709", "#FFF4E6", "#F0382E", ["#FFC21A", "#FF4FA3", "#1E8FD0", "#FF8A1E"], "#128A4A"), ("#101A3C", "#1C2A5C", "#0C1330", "#FFF1DE", "#FF4B3E", ["#FFD23F", "#F77FBE", "#5CC8EE", "#FF8A4D"], "#1FA37A"), ("#26102E", "#3F1C4C", "#1C0A24", "#FFEEDF", "#F23A4E", ["#FFC93C", "#FF7A3D", "#5BC8E8", "#B25CF0"], "#3FA66B"),
        ("#F6E7CE", "#F3C877", "#22204E", "#FFFFFF", "#E8372C", ["#F5A81C", "#E0568F", "#2F7FC4", "#1D9A7A"], "#1D7A52"), ("#07302F", "#0F4A47", "#052422", "#FFF6E2", "#F2503A", ["#FFCB2E", "#FF8FB8", "#6FD0C4", "#F2902E"], "#5FBF5A"), ("#F2A7BE", "#F7C6D3", "#4A1238", "#FFF7F0", "#D8203C", ["#FFD23F", "#2F9FD8", "#7A3FC0", "#FF7A3C"], "#1F9A78"), ("#F2B51D", "#F8CB57", "#3A1410", "#FFF8EA", "#D92B20", ["#1F8FA8", "#F2648C", "#F2702A", "#6A3FB0"], "#1E7F56")]


def _shaded(rng, W, H, melt, fair=False):
    bg, disc, dk, white, red, br, leaf = _colors(rng, TENT)
    doc, k, X, Y, m = _start(W, H, bg)
    pick = lambda *no: rng.choice([c for c in br if c not in no])
    ground = rng.choice(["disc", "curtain", "rays", "disc"])
    side = rng.choice([-1, 1])
    if fair:
        from .geoart47 import fairground
        fairground(k, rng, X, Y, side, bg, disc, dk, white, red, br, leaf)
        ground = "fair"
    if ground == "fair":
        pass
    elif ground == "rays":
        for q in range(16):
            a = TAU * q / 16
            k.put(k.poly([(X / 2, Y / 2), (X / 2 + 3 * math.cos(a), Y / 2 + 3 * math.sin(a)), (X / 2 + 3 * math.cos(a + TAU / 32), Y / 2 + 3 * math.sin(a + TAU / 32))]), disc)
    elif ground == "curtain":
        c = pick("#FFFFFF")
        k.put(k.ell(X / 2, Y / 2, 0.47), disc)
        n = 4 if X > 1.2 else 2
        w = (X - 0.86) / 2 / n + 0.03
        for s in (0, 1):
            for q in range(n):                                                # folds, the ones at the edge in front
                j = n - 1 - q
                e = lambda v, z: (z * w * (1 - 0.35 * math.sin(math.pi * min(1, v * 1.15)) ** 2) - 0.03)
                L = [(e(v / 20, j), Y * 1.02 * v / 20 - 0.01) for v in range(21)]
                R = [(e(v / 20, j + 1.15), Y * 1.02 * v / 20 - 0.01) for v in range(21)]
                P = L + R[::-1]
                _soft(k, k.poly([(X - u if s else u, v) for u, v in P]), mix(c, dk, 0.12), dk, math.pi if s == 0 else 0.0, w * 0.75, 0.75)
    else:
        k.put(k.ell(X / 2, Y / 2, 0.47), disc)
    if melt and rng.random() < 0.6:                                           # paint that runs in from above
        c, u = pick(), -0.03
        D = k.poly([(-0.05, -0.05), (X + 0.05, -0.05), (X + 0.05, 0.03), (-0.05, 0.03)])
        while u < X:
            w, L = rng.uniform(0.022, 0.05), rng.uniform(0.05, 0.24) * Y * (0.5 + 0.8 * abs(2 * u / X - 1))
            D += k.poly([(u, 0), (u, L)] + [(u + w / 2 - w / 2 * math.cos(t), L + w * 0.55 * math.sin(t)) for t in (math.pi * z / 20 for z in range(21))] + [(u + w, L), (u + w, 0)])
            u += w + rng.uniform(0.02, 0.06)
        from .geoart5 import _off
        import pyclipper as pc
        D = _off(_off(_merge(D), 0.014 * k.U, pc.JT_ROUND), -0.014 * k.U, pc.JT_ROUND)
        _soft(k, D, c, dk, math.pi, 0.02, 0.75)

    worn = []

    def clown(x, y, s):
        tilt = rng.choice([0, 0, -0.07, 0.07])
        G = lambda pts: [(x + a * s, y + b * s) for a, b in _rot(pts, tilt)]
        P = lambda pts: k.poly(G(pts))
        E = lambda u, v, r, r2=None, a=0.0: P(_rot([(u + r * math.cos(TAU * i / 80), v + (r2 or r) * math.sin(TAU * i / 80)) for i in range(80)], a, u, v))

        def S(R, c, ang=0.8, size=0.1, to=0.86, light=0.0, run=False):
            if melt and run and R:
                R = _drips(k, rng, R, s, True, False, 1.15, 1.15)
            _soft(k, R, c, dk, ang, size * s, to, max(12, min(40, int(size * s * 420))), light)
        side = rng.choice([1, -1])
        w = rng.uniform(0.355, 0.41)
        c1 = pick(*worn)                                                      # hair: another colour for each clown
        worn.append(c1)
        c2 = pick(c1)                                                         # hat
        c3 = pick(c1, c2)                                                     # make-up, ruff
        c4 = pick(c1, c2, c3)
        # ------------------------------------------------ shoulders and collar
        coat = rng.choice([c2, c4])
        B = P(smooth([(-0.95, 1.3), (-0.8, 0.86), (-0.42, 0.7), (0, 0.66), (0.42, 0.7), (0.8, 0.86), (0.95, 1.3)], False, 12) + [(1.0, 2.4), (-1.0, 2.4)])
        S(B, coat, math.pi, 0.4)
        for q in range(-4, 5):
            u = 0.2 * q
            S(_clip(B, P([(u - 0.045, 0.5), (u + 0.045, 0.5), (u * 1.35 + 0.06, 2.4), (u * 1.35 - 0.06, 2.4)]), AND), c4 if coat != c4 else c2, math.pi, 0.06)
        collar = rng.choice(["ruff", "ruff", "petals", "bow"])
        if collar == "ruff":                                                  # three rows of round folds
            for row, (r, n, R, yy) in enumerate(((0.6, 13, 0.18, 0.6), (0.44, 11, 0.16, 0.57), (0.29, 9, 0.13, 0.54))):
                N = [(r * math.cos(a), yy + 0.42 * r * math.sin(a), a) for a in (-0.35 + (math.pi + 0.7) * i / (n - 1) for i in range(n))]
                N.sort(key=lambda q: q[1])
                for i, (u, v, a) in enumerate(N):
                    S(E(u, v, R, R * 0.88), (white, c3, white)[row], 0.9, 0.12, run=row == 0)
        elif collar == "petals":
            for row, (L, n, z) in enumerate(((0.72, 13, 0.24), (0.52, 11, 0.21))):
                for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
                    a = 0.1 + (math.pi - 0.2) * i / (n - 1)
                    S(P([(u, 0.42 + v * 0.86) for u, v in _petal(L, z, a, 1.2)]), (c3, white)[row] if i % 2 else (white, c3)[row], a + (1.5 if a < 1.57 else -1.5), 0.1, run=row == 0)
        else:
            for z in (-1, 1):
                S(P(smooth([(z * 0.04, 0.62), (z * 0.3, 0.44), (z * 0.56, 0.42), (z * 0.6, 0.66), (z * 0.54, 0.86), (z * 0.28, 0.8)], True, 12)), c3, 0.8, 0.16, run=True)
                for u, v in ((0.22, 0.6), (0.38, 0.54), (0.38, 0.73), (0.5, 0.63)):
                    k.put(E(z * u, v, 0.032), white)
        # ------------------------------------------------ hair
        hair = rng.choice(["balls", "balls", "petals", "locks", "grapes", "curls"])
        for z in (-1, 1):
            hx = z * (w + 0.13)
            if hair in ("balls", "curls"):
                N = [(0.16, 0.26, 0.13), (0.26, 0.13, 0.15), (0.07, 0.15, 0.15), (0.31, -0.06, 0.16), (0.1, -0.03, 0.17), (0.25, -0.24, 0.15), (0.05, -0.23, 0.16), (0.13, -0.38, 0.13), (-0.03, -0.36, 0.13)]
                rng.shuffle(N)
                for i, (u, v, r) in enumerate(N):
                    c = c1 if i % 3 else mix(c1, WHITE, 0.2)
                    u, v = hx + z * (u - 0.12), v
                    S(E(u, v, r * 1.06), c, 0.8, 0.15, run=v > 0.1)
                    if hair == "curls":
                        T = [(u + r * 0.78 * (1 - q / 60) * math.cos(z * q * 0.19 + i), v + r * 0.78 * (1 - q / 60) * math.sin(z * q * 0.19 + i)) for q in range(56)]
                        k.put(pen(k, G(T), 0.021 * s), mix(c1, dk, 0.62))
            elif hair == "grapes":
                for row, n in enumerate((2, 3, 4, 3, 2, 1)):
                    for q in range(n):
                        S(E(hx + z * 0.02 + (q - (n - 1) / 2) * 0.15, -0.3 + 0.13 * row, 0.093), c1 if (row + q) % 3 else mix(c1, WHITE, 0.18), 0.8, 0.095, run=row > 3)
                S(P([(hx + a, -0.34 + b) for a, b in _petal(0.27, 0.15, -math.pi / 2 + z * 0.8)]), leaf, 0.8, 0.07)
            elif hair == "petals":
                for row, (L, n) in enumerate(((0.44, 9), (0.33, 8), (0.22, 7))):
                    for i in range(n):
                        a = (-1.45 + 2.9 * (i + 0.5 * (row % 2) * 0.6) / (n - 1))
                        a = a if z > 0 else math.pi - a
                        S(P([(z * (w - 0.08) + u, -0.05 + v) for u, v in _petal(L, 0.17, a, 1.25)]), (c1, mix(c1, WHITE, 0.2), c1)[row], a + 1.5, 0.085, run=False)
            else:
                for i in range(8):                                            # pointed locks that blow outwards
                    t = i / 7
                    a = -1.15 + 2.2 * t
                    L = 0.4 + 0.1 * math.sin(math.pi * t)
                    M = smooth([(0, -0.09), (L * 0.5, -0.12), (L, -0.1 - 0.08), (L * 0.62, 0.05), (0, 0.1)], True, 10)
                    M = _rot(M, a)
                    S(P([(z * (w - 0.1 + u), -0.38 + 0.6 * t + v) for u, v in M]), c1 if i % 2 else mix(c1, WHITE, 0.18), 1.4 if z > 0 else 1.75, 0.11, run=t > 0.7)
        # ------------------------------------------------ face
        jaw = rng.uniform(0.9, 1.06)
        for z in (-1, 1):
            S(E(z * (w + 0.0), 0.04, 0.085, 0.115), white, 0.0 if z > 0 else math.pi, 0.1)
        F = P(smooth([(0, -0.56), (0.26, -0.5), (w, -0.24), (w * 1.03, 0.08), (0.3 * jaw, 0.4), (0.13 * jaw, 0.54), (0, 0.565), (-0.13 * jaw, 0.54), (-0.3 * jaw, 0.4), (-w * 1.03, 0.08), (-w, -0.24), (-0.26, -0.5)], True, 14))
        S(F, white, 0.55, 0.3, 0.6, run=melt)
        hat = rng.choice(["cone", "cone", "top", "bowler", "tuft", "flower", "fruit"])
        # ------------------------------------------------ make-up and eyes
        mark = rng.choice(["diamond", "star", "drop", "oval", "petal"])
        ex, ey = 0.165, -0.13
        look = rng.choice([0.3, 0.9, 1.4, 2.2, 2.8])
        wink = rng.random() < 0.15
        for z in (-1, 1):
            u, v, c = z * ex, ey, c3 if z < 0 or rng.random() < 0.7 else c4
            if mark == "diamond":
                S(P([(u, v - 0.29), (u + 0.12, v), (u, v + 0.31), (u - 0.12, v)]), c, 0.8, 0.08)
            elif mark == "star":
                S(P(_star(u, v, 0.225, 5, 0.52, 0.0)), c, 0.8, 0.08)
            elif mark == "drop":
                S(P(smooth([(u, v - 0.17), (u + 0.125, v - 0.02), (u + 0.09, v + 0.11), (u, v + 0.36), (u - 0.09, v + 0.11), (u - 0.125, v - 0.02)], True, 12)), c, 0.8, 0.09, run=True)
            elif mark == "oval":
                S(E(u, v - 0.02, 0.135, 0.215), c, 0.8, 0.1, run=True)
            else:
                for i in range(7):
                    a = TAU * i / 7 - math.pi / 2
                    S(P([(u + p, v + q) for p, q in _petal(0.215, 0.13, a, 1.25)]), c, a + 1.4, 0.05)
            r = 0.112
            if wink and z == side:
                k.put(pen(k, G([(u - 0.09 + 0.18 * i / 20, v + 0.03 - 0.075 * math.sin(math.pi * i / 20)) for i in range(21)]), 0.03 * s), dk)
            else:
                I_ = E(u, v, r * 0.76, r)
                k.put(E(u, v, r * 0.76 + 0.011, r + 0.011), dk)
                S(I_, "#FFFFFF", 0.9, 0.05, 0.4)
                pu, pv = u + 0.2 * r * math.cos(look), v + 0.24 * r * math.sin(look)
                g = -0.75 if math.cos(look) >= -0.1 else math.pi + 0.75
                Q = _clip(_clip(E(pu, pv, r * 0.47, r * 0.64), P([(pu, pv), (pu + math.cos(g - 0.36), pv + math.sin(g - 0.36)), (pu + math.cos(g + 0.36), pv + math.sin(g + 0.36))]), SUB), I_, AND)
                if Q:
                    k.put(Q, dk)
                if rng.random() < 0.55:
                    S(_clip(E(u, v, r * 0.76 + 0.011, r + 0.011), P([(u - 1, v - 1), (u + 1, v - 1), (u + 1, v - 0.35 * r), (u - 1, v - 0.35 * r)]), AND), c4, -1.57, 0.04)
            a = -math.pi / 2 + z * rng.uniform(0.0, 0.3)                      # brow
            bw = smooth([(u - 0.1, v - 0.215), (u, v - 0.275 - 0.02), (u + 0.1, v - 0.215), (u, v - 0.255)], True, 10)
            if hat == "flower" and mark not in ("star", "diamond", "petal"):
                S(P([(p + z * 0.01, q - 0.055) for p, q in bw]), dk if luminance(white) > 0.5 else c4, 0.8, 0.02)
        # ------------------------------------------------ cheeks, mouth, nose
        cheek = rng.choice(["ball", "slice", "none", "heart"])
        for z in (-1, 1):
            u, v = z * 0.277, 0.125
            if cheek == "ball":
                S(E(u, v, 0.075), mix(red, WHITE, 0.25), 0.8, 0.08, 0.6)
            elif cheek == "slice":                                            # an orange slice
                S(E(u, v, 0.09), c4, 0.8, 0.03)
                k.put(E(u, v, 0.078), mix(c4, WHITE, 0.75))
                for q in range(8):
                    a = TAU * q / 8 + 0.2
                    S(P([(u + 0.006 * math.cos(a), v + 0.006 * math.sin(a))] + [(u + 0.068 * math.cos(a + d), v + 0.068 * math.sin(a + d)) for d in (-0.32 + 0.08 * i for i in range(9))]), mix(c4, WHITE, 0.12), a + 1.57, 0.018)
            elif cheek == "heart":
                S(P([(u + 0.0045 * 16 * math.sin(t) ** 3, v - 0.0045 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 70 for i in range(70))]), mix(red, WHITE, 0.2), 0.8, 0.06, 0.6)
        mouth = rng.choice(["grin", "grin", "laugh", "smile", "oh"])
        if mouth == "oh":
            S(E(0, 0.37, 0.12, 0.13), red, 0.8, 0.09, light=0.2)
            k.put(E(0, 0.375, 0.062, 0.072), dk)
        else:
            mw, top, low = {"grin": (0.225, 0.07, 0.19), "laugh": (0.215, 0.045, 0.25), "smile": (0.245, 0.1, 0.15)}[mouth]
            v0 = 0.235
            bow = lambda q, d, h: [(-q * math.cos(math.pi * i / 40), v0 + d + h * math.sin(math.pi * i / 40) ** 1.12) for i in range(41)]
            up, dn = bow(mw, 0.0, top), bow(mw, 0.0, top + low)
            U_ = P([(mw * math.cos(math.pi - 0) * 0 + p, q - 0.035 * (1 - (p / mw) ** 2)) for p, q in up] + dn[::-1])
            S(_merge(U_ + E(-mw, v0 + 0.004, 0.035) + E(mw, v0 + 0.004, 0.035)), red, 0.9, 0.09, run=True, light=0.15)
            if mouth != "smile":
                q = mw * 0.8
                M = P(bow(q, 0.03, top * 0.95) + bow(q, 0.03, top + low * 0.72)[::-1])
                k.put(M, dk)
                T = _clip(M, E(0, v0 + top + low * 0.92, 0.11, 0.09), AND)
                if T:
                    S(T, mix(red, WHITE, 0.35), 0.9, 0.04)
                N = _clip(M, P([(p, z_ - 0.02) for p, z_ in bow(q * 1.1, 0.03, top * 0.95)] + [(p, z_ + 0.055) for p, z_ in bow(q * 1.1, 0.03, top * 0.95)][::-1]), AND)
                if N:
                    S(N, "#FFFFFF", -1.57, 0.03, 0.35)
                    for i in range(-3, 4):
                        k.put(_clip(N, P([(i * 0.052 - 0.003, 0), (i * 0.052 + 0.003, 0), (i * 0.052 + 0.003, 1), (i * 0.052 - 0.003, 1)]), AND), mix(white, dk, 0.45))
            else:
                k.put(pen(k, G(bow(mw * 0.86, 0.03, top + low * 0.42)), 0.016 * s), dk)
        r = rng.uniform(0.095, 0.125)
        S(E(0, 0.09 + 0.02, r), red, 0.75, 0.15, light=0.25)
        k.put(E(-r * 0.36, 0.11 - r * 0.42, r * 0.2, r * 0.15, -0.5), mix(red, WHITE, 0.8))
        # ------------------------------------------------ hat
        ha = side * rng.uniform(0.05, 0.22) if hat not in ("tuft", "flower") else 0
        h0 = (side * 0.06 if ha else 0, -0.47)
        T = lambda pts: P([(h0[0] + a, h0[1] + b) for a, b in _rot(pts, ha)])
        ball = lambda u, v, r, c, **kw: S(T(_rot([(u + r * math.cos(TAU * i / 70), v + r * math.sin(TAU * i / 70)) for i in range(70)], 0)), c, 0.8 - ha, r * 1.2, **kw)
        if hat == "cone":
            hh = rng.uniform(0.5, 0.62)
            C = T([(-0.27, 0.02)] + [(-0.27 * math.cos(math.pi * i / 30), 0.02 + 0.075 * math.sin(math.pi * i / 30)) for i in range(31)] + [(0.018, -hh), (-0.018, -hh)])
            S(C, c2, math.pi + ha, 0.24)
            how = rng.choice(["zig", "bands", "dots", "swirl"])
            if how == "dots":
                for u, v in ((-0.12, -0.05), (0.1, -0.09), (-0.03, -0.23), (0.07, -0.36), (-0.03, -0.47)):
                    S(_clip(C, T([(u + 0.042 * math.cos(TAU * i / 40), v + 0.042 * math.sin(TAU * i / 40)) for i in range(40)]), AND), c4, 0.8, 0.03)
            else:
                for q in range(3):
                    v = -0.04 - hh * 0.27 * q
                    if how == "zig":
                        z_ = [(-0.4 + 0.8 * i / 20, v - 0.045 + (0.05 if i % 2 else 0)) for i in range(21)]
                    else:
                        z_ = [(-0.4 + 0.8 * i / 20, v - 0.05 + 0.04 * math.sin(math.pi * i / 20) + (0.35 * (i / 20 - 0.5) if how == "swirl" else 0)) for i in range(21)]
                    S(_clip(C, T(z_ + [(a, b + 0.065) for a, b in reversed(z_)]), AND), white if q % 2 else c4, math.pi + ha, 0.2)
            for i in range(9):                                                # a frill along the edge
                a = math.pi * i / 8
                ball(-0.27 * math.cos(a), 0.03 + 0.075 * math.sin(a), 0.052, white, run=False)
            ball(0, -hh - 0.03, 0.085, c4)
        elif hat in ("top", "bowler"):
            if hat == "top":
                C = T([(-0.2, 0.0)] + [(-0.2 * math.cos(math.pi * i / 30), 0.045 * math.sin(math.pi * i / 30)) for i in range(31)] + smooth([(0.2, 0), (0.195, -0.2), (0.25, -0.42)], False, 10) + [(0.25 * math.cos(math.pi * i / 30), -0.42 - 0.05 * math.sin(math.pi * i / 30)) for i in range(31)] + smooth([(-0.25, -0.42), (-0.195, -0.2), (-0.2, 0)], False, 10))
            else:
                C = T([(-0.24 * math.cos(math.pi * i / 30), 0.05 * math.sin(math.pi * i / 30)) for i in range(31)] + [(0.24 * math.cos(math.pi * i / 40), -0.3 * math.sin(math.pi * i / 40) ** 0.8) for i in range(41)])
            brim = T([(0.37 * math.cos(TAU * i / 80), 0.03 + 0.07 * math.sin(TAU * i / 80) - 0.05 * abs(math.cos(TAU * i / 80)) ** 3) for i in range(80)])
            S(brim, mix(c2, dk, 0.15), -1.2, 0.06, run=False)
            S(C, c2, math.pi + ha, 0.3)
            S(_clip(C, T([(-0.4 + 0.8 * i / 20, -0.085 + 0.05 * math.sin(math.pi * i / 20)) for i in range(21)] + [(0.4 - 0.8 * i / 20, 0.0 + 0.05 * math.sin(math.pi * i / 20)) for i in range(21)]), AND), c4, math.pi + ha, 0.3)
            u, v = side * 0.19, -0.1                                          # a daisy in the band
            for i in range(9):
                a = TAU * i / 9
                S(T([(u + p, v + q) for p, q in _petal(0.125, 0.075, a, 1.25)]), white, a + 1.5, 0.03)
            ball(u, v, 0.045, c3)
        elif hat == "tuft":
            for u, v, r in ((-0.12, 0.02, 0.1), (0.13, 0.01, 0.1), (-0.06, -0.09, 0.1), (0.08, -0.1, 0.095), (0.0, -0.02, 0.105)):
                ball(u, v, r, c1 if u else mix(c1, WHITE, 0.2))
        elif hat == "flower":
            k.put(pen(k, G([(0, -0.5), (0.015, -0.72)]), 0.03 * s), leaf)
            S(T([(0.01 + p, -0.1 + q) for p, q in _petal(0.2, 0.1, -0.5)]), leaf, 1.4, 0.05)
            for i in range(9):
                a = TAU * i / 9
                S(T([(0.02 + p, -0.32 + q) for p, q in _petal(0.21, 0.13, a, 1.25)]), c2, a + 1.5, 0.05)
            ball(0.02, -0.32, 0.075, c4)
        else:                                                                 # a bowl of fruit worn as a hat
            for u, v, r, c in ((-0.15, -0.2, 0.115, c4), (0.16, -0.19, 0.11, red), (0.01, -0.27, 0.125, "#FF9A1E")):
                ball(u, v, r, c)
                S(T([(u + p, v - r * 0.9 + q) for p, q in _petal(0.15, 0.075, -0.7 if u > 0 else -2.4)]), leaf, 0.8, 0.04)
            for q in range(2):
                M = [(0.24 * math.cos(a), 0.19 * math.sin(a)) for a in (0.2 + 2.6 * i / 24 for i in range(25))] + [(0.2 * math.cos(a), 0.085 * math.sin(a)) for a in (2.8 - 2.6 * i / 24 for i in range(25))]
                S(T([(side * (0.13 - 0.05 * q) + a, -0.24 + 0.03 * q + b) for a, b in _rot(M, side * -0.35)]), "#FFD23F", 1.4, 0.06, 0.7)
            C = T([(-0.27, -0.16)] + smooth([(-0.27, -0.16), (-0.22, -0.02), (-0.1, 0.055), (0.1, 0.055), (0.22, -0.02), (0.27, -0.16)], False, 12) + [(0.27 * math.cos(math.pi * i / 30), -0.16 + 0.04 * math.sin(math.pi * i / 30)) for i in range(31)])
            S(C, c2, math.pi + ha, 0.3)
            for i in range(-3, 4):
                S(_clip(C, T([(i * 0.09 - 0.045, -0.02), (i * 0.09, -0.09), (i * 0.09 + 0.045, -0.02), (i * 0.09, 0.05)]), AND), white, math.pi + ha, 0.08)
    if fair:
        spots = [(X * (0.5 + 0.2 * side), Y * 0.66, 0.5)] if X > 1.2 else [(X / 2, Y - 0.36, 0.52)]
    elif X > 1.25 and rng.random() < (0.42 if X < 1.7 else 0.9):
        n = 2 if X < 1.9 else 3
        spots = [(X * (i + 0.5) / n + (0.02 if i == 0 else -0.02 if i == n - 1 else 0), Y * 0.635, min(0.54, X / n * 0.68)) for i in range(n)]
    else:
        s = 0.55 if Y < 1.3 else 0.6
        spots = [(X / 2, Y * 0.635 if Y < 1.3 else Y * 0.6, s)]
    for q in spots:
        clown(*q)
    seal(doc, W, H)
    name = "shaded_melt" if melt else "shaded_clown"
    if fair:
        title = "Friendly Clown At The Fair With Ferris Wheel, Striped Tents And Balloons, Bold Flat Shapes With Soft Dark Shading"
        return doc, _out("shaded_fair", "Shaded Clown At The Fair", title, ["Clown At The Fair", "Ferris Wheel And Circus Tents", "Carnival Poster"], "A clown in front of a ferris wheel, striped tents and balloons, made of bright flat shapes that fade into the dark.",
                         ["clown", "fair", "carnival", "ferris wheel", "circus tent", "balloons", "amusement park", "poster", "shading", "bold", "funny", "night"], br[:3] + [red], bg)
    title = ("Melting Clown Portrait" if melt else "Friendly Clown Portrait") + " In Bold Flat Shapes With Soft Dark Shading, Colorful Circus Poster Illustration"
    return doc, _out(name, "Shaded Melting Clown" if melt else "Shaded Circus Clown", title, ["Melting Clown Poster", "Surreal Clown Face", "Trippy Circus Portrait"] if melt else ["Bold Clown Portrait", "Circus Poster Illustration", "Colorful Clown Face"],
                     "A clown with a red nose, big eyes and a ruff, made of bright flat shapes that fade into the dark" + (", dripping like warm wax." if melt else "."), ["clown", "circus", "portrait", "face", "carnival", "poster", "shading", "bold", "funny", "party", "red nose"] + (["melting", "surreal", "drip"] if melt else ["show", "costume"]), [red, *br[:3]], bg)


def shaded_clown(rng, W, H, pal=None):
    return _shaded(rng, W, H, False)


def shaded_melt(rng, W, H, pal=None):
    return _shaded(rng, W, H, True)


def shaded_fair(rng, W, H, pal=None):
    return _shaded(rng, W, H, False, True)


STYLES = {"shaded_fair": "Clown at the fair with soft shading", "shaded_clown": "Clown portraits with soft shading", "shaded_melt": "Melting clowns with soft shading"}
GENERATORS = {k: globals()[k] for k in STYLES}
