"""Places after the references (own designs):
  forest_light  - a way through a deep forest towards the light, many layers of trees
  arcade_hall   - an amusement arcade seen from above
  stripe_poster - a dreamlike poster built only from bent stripes"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart19 import C30, SKINS, Iso, _worker
from .geoart20 import _merge, _star
from .geoart21 import _start
from .geoart5 import _off
from .retro3d import seal

# ---------------------------------------------------------------- the forest
#          light, middle, dark, warm accent, name
WOODS = [("#F1F7C8", "#5FB58A", "#0B2B2A", "#F6E27A", "Green"), ("#CFE6FF", "#4A78C0", "#0B1238", "#FFE9A8", "Moonlit"), ("#FFE7B0", "#E0803C", "#2E1020", "#FFD45A", "Autumn"), ("#FFD6E6", "#B56AC0", "#26103E", "#FFE58F", "Violet"), ("#FFE1C2", "#E06A72", "#2A0F35", "#FFD27A", "Sunset"), ("#DDFBF2", "#2FA39A", "#072A38", "#FFD98A", "Turquoise")]


def forest_light(rng, W, H, pal=None):
    light, mid, dark, warm, name = _colors(rng, WOODS)
    doc, k, X, Y, m = _start(W, H, light, dark)
    v = rng.uniform
    tone = lambda t: mix(light, mid, t / 0.5) if t < 0.5 else mix(mid, dark, (t - 0.5) / 0.5)
    cx = X * v(0.42, 0.58)
    hz = Y * (0.68 if Y < 1.3 else 0.72)                                      # where the ground meets the light
    for q in range(26, 0, -1):                                                # the glow in the middle, in fine even steps
        k.put(k.ell(cx, hz - 0.27, 0.052 * q * max(1, X * 0.8), 0.052 * q), mix(light, mid, 0.62 * (q / 26) ** 1.3))
    moon = name in ("Moonlit", "Violet", "Sunset")
    if moon:
        k.put(k.ell(cx + v(-0.05, 0.05), hz - 0.36, 0.115), mix(light, WHITE, 0.6))

    def leaves(x, y, w, h, n=9):
        """A clump of leaves: round lobes all about, bigger on top."""
        R = []
        a0 = v(0, 1)
        for i in range(n):
            a = TAU * (i + a0) / n
            r = h * (v(0.42, 0.58) if math.sin(a) < 0.2 else v(0.28, 0.4))
            R += k.ell(x + (w - r * 0.7) * math.cos(a), y + (h - r * 0.75) * math.sin(a), r * 1.15, r)
        return _merge(R + k.ell(x, y, w * 0.86, h * 0.8))

    def roof(t, c, w):
        """The leaves overhead at depth t: hang low at the sides and leave the middle open."""
        R, side = [], []
        gap = 0.05 + 0.2 * t
        low = (0.42 - 0.1 * t) * (1 if Y < 1.3 else 1.35)
        x = -0.12
        while x < X + 0.12:
            r = w * v(0.75, 1.25)
            d = max(0.0, abs(x - cx) - gap) / max(0.2, X / 2 - gap)
            y = -0.08 + low * min(1, d) ** 0.6 * v(0.72, 1.12) - r * 0.5
            R += k.poly([(x - r * 0.9, -0.3), (x + r * 0.9, -0.3), (x + r * 0.9, y), (x - r * 0.9, y)]) + k.ell(x, y, r * 1.12, r)
            if d > 0.05:
                side.append((x, y, r))
            x += r * 1.15
        A = _merge(R)
        k.put(A, c)
        L = []
        for x, y, r in side:                                                  # lit lobes, on the side of the light
            z = 1 if x < cx else -1
            for q in range(2):
                u, w_ = x + z * r * 0.2 - z * q * r * 0.8, y - r * (0.05 + 1.0 * q)
                L += _clip(k.ell(u, w_, r * 0.72, r * 0.62), k.ell(u - z * r * 0.16, w_ - r * 0.2, r * 0.74, r * 0.62), SUB) or []
        k.put(_clip(_merge(L), A, AND), mix(c, light, 0.12))

    def tree(x, base, w, lean, c, ct, cl, crown):
        """A trunk with roots and boughs that reaches past the top of the page."""
        top = -0.1
        mv = [(x, base), (x + lean * 0.25, base * 0.62 + top * 0.38), (x + lean, top)]
        S = smooth(mv, False, 18)
        n = len(S)
        wd = lambda i: w * (0.5 + 0.9 * max(0, 1 - i / n * 7) ** 2.2 + 0.18 * (1 - i / n)) * (1 + 0.25 * (i / n) ** 3)
        P = k.poly([(a - wd(i), b) for i, (a, b) in enumerate(S)] + [(a + wd(i), b) for i, (a, b) in reversed(list(enumerate(S)))])
        T = P
        tips = []
        zz = rng.choice([-1, 1])
        for z, h_ in ((zz, v(0.42, 0.6)), (-zz, v(0.62, 0.8))):
            i = int(n * h_)
            a, b = S[i]
            L = v(0.16, 0.28) * (0.6 + 7 * w)
            Bg = smooth([(a, b + 1.6 * w), (a + z * L * 0.35, b - L * 0.2), (a + z * L * 0.75, b - L * 0.75), (a + z * L * 0.8, b - L * 1.35)], False, 12)
            nb = len(Bg)
            tips.append(Bg[-1])
            U, Dn = [], []
            for j, (p, q) in enumerate(Bg):
                p0, p1 = Bg[max(0, j - 1)], Bg[min(nb - 1, j + 1)]
                d = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1
                g = w * 0.72 * (1 - j / (nb - 1)) ** 0.8 + 0.0008
                U.append((p + (p1[1] - p0[1]) / d * g, q - (p1[0] - p0[0]) / d * g))
                Dn.append((p - (p1[1] - p0[1]) / d * g, q + (p1[0] - p0[0]) / d * g))
            U = U + Dn[::-1]
            T = T + k.poly(U)
        T = _merge([q if pc.Orientation(q) else q[::-1] for q in T])
        k.put(T, c)
        side = 1 if x < cx else -1                                            # the edge towards the light
        Lt = k.poly([(a + side * wd(i) * 0.42, b) for i, (a, b) in enumerate(S)] + [(a + side * wd(i) * 1.02, b) for i, (a, b) in reversed(list(enumerate(S)))])
        k.put(_clip(Lt, T, AND), ct)
        if w > 0.03:                                                          # bark
            for j in range(5):
                u = -0.55 + 0.2 * j
                i0 = rng.randrange(2, n // 2)
                Z = [(S[i][0] + u * side * wd(i) * (1 + 0.1 * math.sin(i)), S[i][1]) for i in range(i0, min(n - 1, i0 + rng.randrange(6, 16)))]
                if len(Z) > 2:
                    k.put(_clip(pen(k, Z, w * 0.09), T, AND), mix(c, dark, 0.45) if c != dark else mix(c, mid, 0.18))
        if crown:
            for a, b in tips[:crown]:                                         # leaves at the end of the boughs
                C = leaves(a, b, v(0.07, 0.11) * (0.8 + 4 * w), v(0.05, 0.075) * (0.8 + 4 * w))
                k.put(C, cl)
                k.put(_clip(C, _clip(C, leaves(a - side * 0.012, b + 0.022, 0.1 * (0.8 + 4 * w), 0.06 * (0.8 + 4 * w), 8), SUB), AND), mix(cl, light, 0.12))

    def bush(x, y, w, h, c, blades=0):
        C = leaves(x, y, w, h, 11)
        C = _merge(C + k.poly([(x - w, y), (x + w, y), (x + w, y + h * 1.2), (x - w, y + h * 1.2)]))
        k.put(C, c)
        k.put(_clip(C, leaves(x + (0.12 * w if x < cx else -0.12 * w), y - h * 0.18, w * 0.62, h * 0.62, 8), AND), mix(c, light, 0.13))
        for _ in range(blades):                                               # long leaves that stick out
            a = -math.pi / 2 + v(-1.0, 1.0)
            L = h * v(0.8, 1.5)
            u = x + v(-0.7, 0.7) * w
            M = smooth([(0, 0), (L * 0.45, -L * 0.1), (L, 0), (L * 0.45, L * 0.1)], True, 8)
            k.put(k.poly([(u + p, y - h * 0.4 + q) for p, q in _rot(M, a)]), mix(c, light, rng.choice([0.0, 0.08, 0.16])))
    # ------------------------------------------------ from far to near
    LAY = 6
    path = lambda t: 0.05 + 0.34 * t ** 1.7                                   # half the width of the way at depth t
    ground = lambda t: hz + (Y - hz + 0.12) * t ** 1.5
    # beams of light, behind all the trees
    for q in range(5):
        a = v(-0.5, 0.5)
        x0 = cx + v(-0.16, 0.16)
        B = k.poly([(x0 - 0.012, -0.1), (x0 + 0.02, -0.1), (x0 + a + 0.07, hz + 0.02), (x0 + a - 0.02, hz + 0.02)])
        k.put(B, mix(light, mid, 0.16))
    for j in range(LAY):
        t = (j + 0.4) / LAY
        c = tone(0.2 + 0.72 * t)
        y = ground(t * 0.92)
        # ground of this layer
        L = [(-0.1 + (X + 0.2) * i / 50, y - 0.012 * math.sin(i * 0.5 + j * 2) - 0.03 * abs((-0.1 + (X + 0.2) * i / 50 - cx) / X) * (1 + t)) for i in range(51)]
        k.put(k.poly(L + [(X + 0.1, Y + 0.1), (-0.1, Y + 0.1)]), mix(tone(0.12 + 0.6 * t), warm, 0.16))
        n = [7, 6, 5, 4, 3, 2][j]
        w = 0.008 + 0.05 * t ** 1.5
        for side in (-1, 1):
            room = cx if side < 0 else X - cx
            for i in range(max(1, round(n * room / 0.75 * 0.62))):
                u = path(t) + 0.035 + (room - path(t)) * (i + v(0.15, 0.75)) / max(1, round(n * room / 0.75 * 0.62))
                if j == LAY - 1:
                    u = max(u, room * 0.72)
                x = cx + side * u
                tree(x, y + 0.02, w * v(0.8, 1.2), -side * v(-0.02, 0.07) * (1 + t), c, mix(c, light, 0.2 * (1 - t) + 0.09), mix(c, mid, 0.18), rng.choice([1, 2]) if j < LAY - 1 else 0)
            if side > 0 and j < LAY:
                roof(t, mix(c, mid, 0.14), 0.05 + 0.055 * t)
            for i in range(round(3 + 2 * room / 0.5)):
                u = path(t) + 0.05 + v(0, 1) * (room - path(t))
                bush(cx + side * u, y + 0.03, v(0.06, 0.12) * (0.7 + 1.1 * t), v(0.03, 0.055) * (0.8 + 1.3 * t), mix(c, mid, 0.12), 0 if j < 3 else 4)
        # patches of light on the way
        for q in range(3):
            a = v(0.3, 0.8) * path(t)
            k.put(k.ell(cx + v(-0.4, 0.4) * path(t), y + 0.018 + 0.034 * t * q, a, 0.004 + 0.007 * t), mix(light, mid, 0.24 + 0.4 * t))
    # ------------------------------------------------ what one finds there
    find = rng.choice(["deer", "house", "fox", "mushrooms", "deer", "lantern"])
    fx, fy = cx + v(-0.02, 0.02), ground(0.36)
    dk2 = mix(dark, mid, 0.12)
    f = rng.choice([1, -1])
    q = 0.19
    G = lambda pts: k.poly([(fx + f * a * q, fy + b * q) for a, b in pts])
    LN = lambda pts, w_: pen(k, [(fx + f * a * q, fy + b * q) for a, b in pts], w_ * q)
    if find == "deer":
        B = G(smooth([(-0.36, -0.7), (-0.1, -0.68), (0.26, -0.72), (0.42, -0.64), (0.44, -0.48), (0.3, -0.44), (0.0, -0.4), (-0.28, -0.4), (-0.4, -0.54)], True, 10))
        B += G(smooth([(-0.42, -0.5), (-0.52, -0.86), (-0.46, -0.98), (-0.32, -0.92), (-0.14, -0.62), (-0.24, -0.44)], True, 10))
        B += G(smooth([(-0.36, -1.0), (-0.46, -1.04), (-0.68, -0.92), (-0.66, -0.86), (-0.44, -0.86)], True, 10))
        B += G([(-0.36, -0.98), (-0.2, -1.05), (-0.32, -0.92)]) + G(smooth([(0.38, -0.66), (0.52, -0.72), (0.47, -0.56), (0.42, -0.54)], True, 6))
        from .geoart32 import _limb
        for L_ in ([(-0.33, -0.5), (-0.33, -0.24), (-0.35, 0.0)], [(-0.2, -0.46), (-0.16, -0.24), (-0.2, 0.0)], [(0.3, -0.54), (0.37, -0.27), (0.31, 0.0)], [(0.38, -0.56), (0.47, -0.28), (0.42, 0.0)]):
            B += G(_limb(smooth(L_, False, 10), 0.15 if L_[0][0] > 0 else 0.11, 0.042)[0])
            B += G([(L_[2][0] - 0.035, 0.012), (L_[2][0] + 0.028, 0.012), (L_[2][0] + 0.022, -0.05), (L_[2][0] - 0.02, -0.05)])
        for z, o in ((-0.4, 0.0), (-0.36, 0.05)):
            S = smooth([(z, -1.0), (z + 0.09 + o, -1.2), (z + 0.02 + o, -1.42)], False, 8)
            B += LN(S, 0.03) + LN([S[5], (S[5][0] - 0.12, S[5][1] - 0.12)], 0.026) + LN([S[9], (S[9][0] + 0.13, S[9][1] - 0.13)], 0.026)
        k.put(k.ell(fx, fy, 0.5 * q, 0.035 * q), mix(mid, dark, 0.4))
        k.put(_merge([z if pc.Orientation(z) else z[::-1] for z in B]), dk2)
    elif find == "fox":
        c = "#E8743A" if name != "Autumn" else "#F4E4CC"
        q *= 0.8
        k.put(k.ell(fx, fy, 0.5 * q, 0.04 * q), mix(mid, dark, 0.4))
        k.put(G(smooth([(0.2, -0.12), (0.55, -0.02), (0.78, -0.2), (0.86, -0.52), (0.62, -0.4), (0.4, -0.3)], True, 10)), c)
        k.put(_clip(G([(0.68, -1), (1.2, -1), (1.2, -0.36), (0.66, -0.36)]), G(smooth([(0.2, -0.12), (0.55, -0.02), (0.78, -0.2), (0.86, -0.52), (0.62, -0.4), (0.4, -0.3)], True, 10)), AND), WHITE)
        k.put(G(smooth([(-0.2, 0.0), (-0.24, -0.4), (-0.1, -0.62), (0.12, -0.5), (0.28, -0.2), (0.26, 0.0)], True, 10)), c)
        k.put(G(smooth([(-0.2, -0.02), (-0.24, -0.4), (-0.12, -0.5), (-0.04, -0.3), (-0.1, -0.02)], True, 8)), WHITE)
        k.put(G([(-0.36, -0.86), (-0.38, -1.12), (-0.2, -0.92)]) + G([(-0.12, -0.92), (0.02, -1.12), (0.06, -0.84)]), dk2)
        k.put(G(smooth([(-0.42, -0.74), (-0.36, -0.92), (0.04, -0.92), (0.1, -0.74), (-0.02, -0.6), (-0.2, -0.5), (-0.34, -0.58)], True, 10)), c)
        k.put(G(smooth([(-0.42, -0.72), (-0.24, -0.66), (-0.1, -0.68), (0.08, -0.72), (-0.02, -0.6), (-0.2, -0.5), (-0.34, -0.58)], True, 8)), WHITE)
        for z in (-0.28, -0.06):
            k.put(k.ell(fx + f * z * q, fy - 0.74 * q, 0.025 * q, 0.035 * q), dk2)
        k.put(k.ell(fx - f * 0.2 * q, fy - 0.54 * q, 0.035 * q, 0.028 * q), dk2)
    elif find in ("house", "lantern"):
        if find == "house":
            q *= 1.15
            k.put(k.ell(fx, fy, 0.62 * q, 0.05 * q), mix(mid, dark, 0.4))
            k.put(G([(-0.42, 0), (-0.42, -0.42), (0.42, -0.42), (0.42, 0)]), mix(dark, mid, 0.28))
            k.put(G([(0.2, -0.6), (0.2, -0.98), (0.32, -0.98), (0.32, -0.5)]), mix(dark, mid, 0.2))
            k.put(G([(-0.56, -0.38), (0.0, -0.98), (0.56, -0.38)]), dk2)
            k.put(G([(-0.56, -0.38), (0.0, -0.98), (0.0, -0.9), (-0.48, -0.38)]), mix(dark, mid, 0.45))
            k.put(k.ell(fx, fy - 0.58 * q, 0.085 * q), warm)
            k.put(G([(-0.32, -0.12), (-0.32, -0.32), (-0.12, -0.32), (-0.12, -0.12)]), warm)
            k.put(LN([(-0.22, -0.32), (-0.22, -0.12)], 0.02) + LN([(-0.32, -0.22), (-0.12, -0.22)], 0.02), dk2)
            k.put(G([(0.08, 0), (0.08, -0.2)] + [(0.19 - 0.11 * math.cos(math.pi * i / 16), -0.2 - 0.11 * math.sin(math.pi * i / 16)) for i in range(17)] + [(0.3, -0.2), (0.3, 0)]), mix(warm, "#E8803A", 0.4))
            for i in range(5):                                                # smoke
                k.put(k.ell(fx + f * (0.27 + 0.05 * math.sin(i * 1.3)) * q, fy - (1.08 + 0.14 * i) * q, (0.045 + 0.018 * i) * q), mix(light, mid, 0.12 + 0.05 * i))
            for i in range(4):
                k.put(k.ell(fx + f * (0.19 + 0.05 * i) * q, fy + (0.07 + 0.11 * i) * q, (0.1 + 0.02 * i) * q, 0.025 * q), mix(warm, mid, 0.25))
        else:
            for side in (-1, 1):
                for j, t in enumerate((0.26, 0.5, 0.8)):
                    x, y, z = cx + side * (path(t) + 0.02), ground(t * 0.92), 0.1 + 0.16 * t
                    k.put(pen(k, [(x, y), (x, y - z)], 0.006 + 0.006 * t), dk2)
                    for i in range(14, 0, -1):                                # a small soft glow
                        k.put(k.ell(x, y - z, (0.011 + 0.0021 * i) * (0.6 + t)), mix(tone(0.2 + 0.45 * t), warm, 0.9 * (1 - i / 15)))
                    k.put(k.ell(x, y - z, 0.013 * (0.7 + t)), mix(warm, WHITE, 0.5))
                    k.put(k.poly([(x - 0.02 * (0.7 + t), y - z - 0.014 * (0.7 + t)), (x + 0.02 * (0.7 + t), y - z - 0.014 * (0.7 + t)), (x, y - z - 0.034 * (0.7 + t))]), dk2)
    # ------------------------------------------------ mushrooms, ferns and sparks in front
    def shroom(x, y, h, c):
        k.put(k.poly(smooth([(x - 0.12 * h, y), (x - 0.08 * h, y - 0.5 * h), (x - 0.07 * h, y - 0.75 * h), (x + 0.07 * h, y - 0.75 * h), (x + 0.08 * h, y - 0.5 * h), (x + 0.13 * h, y)], True, 8)), mix(light, mid, 0.25))
        Cp = k.poly(smooth([(x - 0.44 * h, y - 0.62 * h), (x - 0.32 * h, y - 0.9 * h), (x, y - 1.05 * h), (x + 0.32 * h, y - 0.9 * h), (x + 0.44 * h, y - 0.62 * h), (x, y - 0.56 * h)], True, 10))
        k.put(Cp, c)
        k.put(_clip(Cp, k.ell(x + 0.1 * h * (1 if x < cx else -1), y - 0.98 * h, 0.4 * h, 0.26 * h), AND), mix(c, light, 0.25))
        for u, w_, r in ((-0.2, -0.78, 0.06), (0.05, -0.9, 0.07), (0.24, -0.74, 0.05)):
            k.put(k.ell(x + u * h, y + w_ * h, r * h, r * 0.8 * h), mix(light, WHITE, 0.4))
    red = {"Green": "#E0523E", "Moonlit": "#6FD8E8", "Autumn": "#C8322E", "Violet": "#FF7FB0", "Sunset": "#FFB04A", "Turquoise": "#FF7F5C"}[name]
    many = 5 if find == "mushrooms" else 2
    for side in (-1, 1):
        for i in range(many):
            t = v(0.55, 0.86)
            shroom(cx + side * (path(t) + v(0.02, 0.16)), ground(t * 0.92) + 0.03, v(0.045, 0.085) * (1.25 if many > 3 else 1), red)
        fern = 0.0 if side < 0 else X
        for i in range(8):
            a = -math.pi / 2 - side * v(-0.2, 1.15)
            L = v(0.2, 0.36)
            S = smooth([(0, 0), (L * 0.55, -0.012), (L, 0.055)], False, 10)
            x0, y0 = fern - side * v(-0.02, 0.1), Y + 0.02
            col = mix(dark, mid, v(0.0, 0.25))
            k.put(pen(k, [(x0 + p, y0 + q_) for p, q_ in _rot(S, a)], 0.005), col)
            for j in range(3, len(S), 2):
                for z in (-1, 1):
                    lf = L * 0.24 * (1 - j / len(S)) + 0.012
                    M = _rot(smooth([(0, 0), (lf * 0.5, -lf * 0.17), (lf, 0), (lf * 0.5, lf * 0.17)], True, 6), z * 1.05)
                    k.put(k.poly([(x0 + p, y0 + q_) for p, q_ in _rot([(S[j][0] + p, S[j][1] + q_) for p, q_ in M], a)]), col)
    for _ in range(int(26 * X)):                                              # fireflies or drifting leaves
        x, y, r = v(0, X), v(hz - 0.42, Y - 0.05), v(0.0022, 0.005)
        k.put(k.ell(x, y, r * 2.1), mix(tone(0.45), warm, 0.35))
        k.put(k.ell(x, y, r), mix(warm, WHITE, 0.4))
    seal(doc, W, H)
    what = {"deer": "A Deer", "fox": "A Little Fox", "house": "A Cozy Cabin", "lantern": "Glowing Lanterns", "mushrooms": "Giant Mushrooms"}[find]
    title = "%s Forest Path With Light Between Tall Trees And %s, Layered Fairy Tale Woodland Landscape" % (name, what)
    return doc, _out("forest_light", "%s Forest With %s" % (name, what), title, ["%s Forest Landscape" % name, "Fairy Tale Woodland", "Layered Forest Background"], "Layers of dark trees open on a bright clearing with %s." % what.lower(),
                     ["forest", "trees", "woodland", "landscape", "path", "light", "fairy tale", "nature", "layers", "mist", "adventure", "magic", what.split()[-1].lower()], [mid, dark, warm, light], light)


# ---------------------------------------------------------------- the arcade
#        page, walls (2), floor, floor 2, line, neon (4), coats
ARCADE = [("#1B1240", "#4A2A8C", "#3A2074", "#241A54", "#33246E", "#0C0724", ["#FF4FA8", "#3FE0E8", "#FFD23F", "#8CF06A"], ["#FFD23F", "#FF6F8F", "#5CC8F0", "#FFFFFF"]), ("#F6B8C8", "#F28CA8", "#DE7294", "#FBE3DA", "#F2C2C0", "#3A1230", ["#E8306A", "#2FA8B8", "#FFC93C", "#7A4FD0"], ["#2F6FB0", "#FFC93C", "#FFFFFF", "#7A4FD0"]), ("#0E3A44", "#1F7A86", "#17626E", "#123F4A", "#1B5561", "#04181E", ["#FF7A4D", "#FFD95A", "#F792C0", "#9CF0D0"], ["#FF7A4D", "#FFF3DA", "#F792C0", "#FFD95A"]),
          ("#F4D9A8", "#E89A4A", "#D4853A", "#F7E9CF", "#E9CC9A", "#33170E", ["#D8322E", "#1F8FA0", "#F7D23F", "#7A3F9E"], ["#1F8FA0", "#D8322E", "#FFFFFF", "#7A3F9E"])]


def arcade_hall(rng, W, H, pal=None):
    from .geoart28 import _sign, _wide
    bg, w1, w2, fl, fl2, ink, neon, coats = _colors(rng, ARCADE)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    n1, n2, n3, n4 = neon
    dark_room = luminance(fl) < 0.2
    w, d, h = 10.4, 9.8, 4.2
    s = min(X * 0.96 / ((w + d) * C30), Y * 0.95 / ((w + d) / 2 + h + 0.3))
    I = Iso(k, X / 2, Y / 2 - ((w + d) / 2 + 0.3 - h) * s / 2, s, ink, 0.0016)
    I.way = rng.choice([1, -1])
    I.cx = X / 2 - I.way * (w - d) * C30 * s / 2
    I.floor = fl
    F = I.face
    I.box(0, 0, -0.25, w, d, 0.25, mix(fl, ink, 0.2), top=fl)
    style = rng.choice(["check", "confetti", "check"])
    if style == "check":
        g = 0.8
        for i in range(int(w / g)):
            for j in range(int(d / g) + 1):
                if (i + j) % 2:
                    x0, y0 = i * g, j * g
                    F([(x0, y0, 0.001), (x0 + g, y0, 0.001), (x0 + g, min(d, y0 + g), 0.001), (x0, min(d, y0 + g), 0.001)], fl2, False)
    else:
        for i in range(90):
            x, y, a, c = rng.uniform(0.2, w - 0.3), rng.uniform(0.2, d - 0.3), rng.uniform(0, 6), rng.choice(neon)
            q = rng.randrange(3)
            Z = {0: [(0.14 * math.cos(TAU * z / 3), 0.14 * math.sin(TAU * z / 3)) for z in range(3)], 1: [(0.1 * math.cos(TAU * z / 16), 0.1 * math.sin(TAU * z / 16)) for z in range(16)], 2: [(-0.2, -0.03), (0.2, -0.03), (0.2, 0.03), (-0.2, 0.03)]}[q]
            F([(min(w - 0.05, max(0.05, x + p)), min(d - 0.05, max(0.05, y + r)), 0.001) for p, r in _rot(Z, a)], mix(c, fl, 0.35), False)
    t = 0.18
    F([(-t, -t, h), (w, -t, h), (w, 0, h), (0, 0, h), (0, d, h), (-t, d, h)], mix(w1, WHITE, 0.35))
    F([(w, -t, -0.25), (w, 0, -0.25), (w, 0, h), (w, -t, h)], mix(w2, ink, 0.2))
    F([(-t, d, -0.25), (0, d, -0.25), (0, d, h), (-t, d, h)], mix(w1, ink, 0.12))
    F([(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)], w1)
    F([(0, 0, 0), (0, d, 0), (0, d, h), (0, 0, h)], w2)
    on_y = lambda u, v, e=0.01: (u, e, v)
    on_x = lambda u, v, e=0.01: (e, u, v)
    for z, c in ((2.45, n1), (2.62, n2), (2.79, n3)):                         # neon stripes along both walls
        for on, L in ((on_y, w), (on_x, d)):
            F([on(0, z), on(L, z), on(L, z + 0.09), on(0, z + 0.09)], c if on is on_y else mix(c, ink, 0.12), False)
    if dark_room:                                                             # the machines throw light on the floor
        for x0, y0, x1, y1, c in [(0.95 + 1.12 * i, 1.12, 1.8 + 1.12 * i, 2.0, neon[i % 4]) for i in range(6)] + [(1.12, 4.75 + 1.12 * i, 2.0, 5.6 + 1.12 * i, neon[(i + 1) % 4]) for i in range(3)]:
            F([(x0, y0, 0.002), (x1, y0, 0.002), (x1 + (0.12 if y0 < 1.2 else 0), y1, 0.002), (x0 - (0.12 if y0 < 1.2 else 0), y1, 0.002)], mix(fl, c, 0.28), False)
    # big signs
    word = rng.choice(["ARCADE", "GAME ON", "PLAY", "HIGH SCORE"])
    hh = min(0.85, 5.2 / _wide(word.replace(" ", "") + "I", 1.0))

    def neon_sign(txt, on, a, z, hh, c, c2):
        b = _wide(txt.replace(" ", "") + ("I" if " " in txt else ""), hh) / 2 + 0.28
        pt = on_y if on == "y" else on_x
        Z = [pt(a + p, z + hh / 2 + q, 0.02) for p, q in [(x_ * (b - 0.15) + 0.15 * math.cos(t_), y_ * (hh / 2 + 0.12) + 0.15 * math.sin(t_)) for x_, y_, t0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for t_ in (t0 + math.pi / 2 * i / 8 for i in range(9))]]
        F(Z, mix(ink, w1, 0.15), lw=1.2)
        I.line([*Z, Z[0]], 2.8, c2)
        for e, col in ((0.03, mix(c, ink, 0.45)), (0.045, c)):
            _sign(I, txt, on, e, a + (0.03 if e < 0.04 else 0), z - (0.03 if e < 0.04 else 0), hh, col)
    neon_sign(word, "y", w * 0.5, 3.05, hh, n1, n2)
    neon_sign(rng.choice(["PRIZES", "SNACKS", "TOKENS"]), "x", d * 0.62, 3.1, 0.62, n3, n1)
    # a framed star and a moon of light tubes on the side wall
    S5 = lambda r, on, a, z: [on(a + p, z + q, 0.02) for p, q in _star(0, 0, r, 5, 0.5)]
    I.line([*S5(0.42, on_x, d * 0.2, 3.35), S5(0.42, on_x, d * 0.2, 3.35)[0]], 3.4, n4)
    B_ = [(0.12, 0.5), (-0.28, -0.08), (-0.02, -0.08), (-0.12, -0.5), (0.3, 0.12), (0.04, 0.12)]
    F([on_y(w - 0.95 + p, 3.4 + q, 0.02) for p, q in B_], n3, lw=1.0)         # a flash of light

    class rr:
        _r = __import__("random").Random(rng.random())
        choice = staticmethod(lambda L, r=_r: r.choice(L))
        random = staticmethod(lambda r=_r: r.random())
    GAME = [["0011100", "0111110", "1101011", "1111111", "0100010", "1000001"], ["0010000", "0011000", "1111110", "0011000", "0010000", "0000000"], ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"], ["1110111", "1010101", "1110111", "0001000", "0111110", "0000000"], ["0001000", "0011100", "0111110", "0001000", "0111110", "0001000"]]

    def cabinet(x, y, face, c, c2):
        """An upright game machine, 0.95 wide and 1.0 deep; its front looks to y or x."""
        W_, D_ = 0.95, 1.0
        T = (lambda u, v, z: (x + u, y + v, z)) if face == "y" else (lambda u, v, z: (x + v, y + u, z))
        prof = [(0.0, 0.0), (0.82, 0.0), (0.82, 0.78), (1.0, 0.92), (1.0, 1.04), (0.66, 1.18), (0.5, 1.82), (0.72, 1.98), (0.72, 2.3), (0.0, 2.3)]
        g = rr.choice(GAME)
        scr, dot = rr.choice([("#10203C", "#7CF0C0"), ("#200A34", "#FFD23F"), ("#062A2A", "#FF7FA8"), ("#101018", "#6FD0FF")])

        def f():
            front, side = (c, mix(c, ink, 0.3)) if face == "y" else (mix(c, ink, 0.12), c)
            # the side one sees: the far end across the width
            F([T(W_, a, z) for a, z in prof], side if face == "y" else c)
            F([T(W_, a, z) for a, z in ((0.12, 0.25), (0.62, 0.25), (0.3, 1.7), (0.12, 1.7))], c2, lw=0.6)
            # strips of the front, from low to high
            q = lambda p0, p1, col, e=0.0: F([T(e, *p0), T(W_ - e, *p0), T(W_ - e, *p1), T(e, *p1)], col, lw=0.9 if not e else 0.6)
            q(prof[1], prof[2], front)
            q((0.821, 0.12), (0.821, 0.6), mix(front, ink, 0.35), 0.16)
            for u in (0.3, 0.55):
                F([T(u, 0.823, 0.3), T(u + 0.1, 0.823, 0.3), T(u + 0.1, 0.823, 0.42), T(u, 0.823, 0.42)], n3, lw=0.5)
            q(prof[2], prof[3], mix(front, ink, 0.4))
            q(prof[3], prof[4], c2)
            q(prof[4], prof[5], mix(ink, c, 0.25))
            q(prof[5], prof[6], ink)
            q((0.645, 1.24), (0.515, 1.77), scr, 0.09)
            for j, row in enumerate(g):                                       # the picture on the screen
                for i, z in enumerate(row):
                    if z == "1":
                        a = lambda t_: (0.645 - 0.13 * t_, 1.24 + 0.53 * t_)
                        t0, t1 = 0.86 - 0.115 * j, 0.86 - 0.115 * j - 0.115
                        u0, u1 = 0.2 + 0.08 * i, 0.2 + 0.08 * (i + 1)
                        F([T(u0, a(t0)[0] + 0.002, a(t0)[1]), T(u1, a(t0)[0] + 0.002, a(t0)[1]), T(u1, a(t1)[0] + 0.002, a(t1)[1]), T(u0, a(t1)[0] + 0.002, a(t1)[1])], dot, False)
            q(prof[7], prof[8], c2)
            q((0.722, 2.04), (0.722, 2.24), mix(c2, WHITE, 0.6), 0.1)
            for i in range(3):
                F([T(0.2 + 0.2 * i, 0.723, 2.08), T(0.34 + 0.2 * i, 0.723, 2.08), T(0.34 + 0.2 * i, 0.723, 2.2), T(0.2 + 0.2 * i, 0.723, 2.2)], c, False)
            F([T(0, 0, 2.3), T(W_, 0, 2.3), T(W_, 0.72, 2.3), T(0, 0.72, 2.3)], mix(c, WHITE, 0.3))
            p0 = T(0.26, 0.85, 1.1)                                           # stick and buttons
            I.line([p0, (p0[0], p0[1], p0[2] + 0.16)], 1.8)
            u, v = I.p(p0[0], p0[1], p0[2] + 0.19)
            k.put(k.ell(u, v, 0.055 * s + I.lw * 0.6), ink)
            k.put(k.ell(u, v, 0.055 * s), "#F0304E")
            for i in range(3):
                u, v = I.p(*T(0.5 + 0.13 * i, 0.84 - 0.03 * (i % 2), 1.105))
                k.put(k.ell(u, v, 0.05 * s, 0.034 * s), (n2, n3, n4)[i])
        b = (x, y, 0, x + W_, y + D_, 2.3) if face == "y" else (x, y, 0, x + D_, y + W_, 2.3)
        I.add(b, f)
    pairs = [(n1, n3), (n2, n1), (n3, n4), (n4, n2), (n2, n3), (n1, n2)]
    rng.shuffle(pairs)
    look = (coats, ink if luminance(ink) > 0.03 else mix(ink, w1, 0.3), None, SKINS)
    who = lambda x, y, pose=None: _worker(I, rng, x, y, 0, 1.2, look, pose)
    for i in range(6):                                                        # a row along the back wall
        x = 0.9 + 1.12 * i
        cabinet(x, 0.12, "y", *pairs[i % 6])
        if i in (1, 4) or rng.random() < 0.25:
            who(x + 0.45, 1.6, rng.choice(["stand", "up", "stand"]))
    for i in range(3):                                                        # and along the side wall
        y = 4.7 + 1.12 * i
        cabinet(0.12, y, "x", *pairs[(i + 2) % 6])
    who(1.65, 5.15, "point")
    who(1.7, 6.4, "stand")

    def claw():
        x, y, c = 0.25, 1.75, n1
        I.box(x, y, 0, 1.5, 1.6, 0.9, c)
        F([(x + 1.503, y + 0.95, 0.12), (x + 1.503, y + 1.45, 0.12), (x + 1.503, y + 1.45, 0.55), (x + 1.503, y + 0.95, 0.55)], ink, lw=0.7)
        gl = mix("#BFEFF7", w2, 0.12)
        F([(x, y + 1.6, 0.9), (x + 1.5, y + 1.6, 0.9), (x + 1.5, y + 1.6, 2.4), (x, y + 1.6, 2.4)], gl)
        F([(x + 1.5, y, 0.9), (x + 1.5, y + 1.6, 0.9), (x + 1.5, y + 1.6, 2.4), (x + 1.5, y, 2.4)], mix(gl, ink, 0.1))
        gx, gy = x + 0.8, y + 0.8                                             # claw on its cable
        I.line([(gx, gy, 2.4), (gx, gy, 1.95)], 1.6)
        for z in (-1, 0, 1):
            I.line([(gx, gy, 1.95), (gx + 0.12 * z, gy - 0.12 * z, 1.82), (gx + 0.07 * z, gy - 0.07 * z, 1.7)], 1.8)
        P = []
        for q in range(17):                                                   # plush toys behind the glass
            P.append((x + 0.22 + 0.27 * (q % 5) + 0.06 * (q // 5 % 2), y + 0.25 + 0.42 * (q // 5), 1.05 + 0.05 * (q % 3), (n2, n3, n4, "#FFFFFF", n1)[q % 5]))
        for a, b, z, col in sorted(P, key=lambda q: q[0] + q[1]):
            u, v = I.p(a, b, z)
            for r_, cc in ((0.16 * s + I.lw * 0.7, ink), (0.16 * s, col)):
                k.put([q for z_ in (-1, 1) for q in k.ell(u + z_ * 0.1 * s, v - 0.12 * s, r_ * 0.42)] , cc)
                k.put(k.ell(u, v, r_), cc)
            for z_ in (-1, 1):
                k.put(k.ell(u + z_ * 0.05 * s, v - 0.02 * s, 0.018 * s), ink)
        for a, b in ((0.25, 0.2), (0.6, 0.12)):                               # shine on the glass
            F([(x + a, y + 1.603, 0.95), (x + a + b, y + 1.603, 0.95), (x + a + b + 0.35, y + 1.603, 2.35), (x + a + 0.35, y + 1.603, 2.35)], mix(gl, WHITE, 0.6), False) if a < 0.5 else None
        for p, q in ((x, y + 1.6), (x + 1.5, y + 1.6), (x + 1.5, y)):
            I.line([(p, q, 0.9), (p, q, 2.4)], 2.6, c)
        I.box(x, y, 2.4, 1.5, 1.6, 0.42, c)
        for q in range(6):
            I.disc((x + 0.15 + 0.24 * q, y + 1.603, 2.61), 0.055, "y", "#FFF6C8", False)
            I.disc((x + 1.503, y + 0.17 + 0.25 * q, 2.61), 0.055, "x", "#FFF6C8", False)
    I.add((0.25, 1.75, 0, 1.75, 3.35, 2.82), claw)
    who(2.35, 2.6, "point")

    def hockey():
        x, y, L, B_ = 4.1, 4.0, 3.1, 1.6
        for a, b in ((0.2, 0.2), (L - 0.45, 0.2), (0.2, B_ - 0.45), (L - 0.45, B_ - 0.45)):
            I.box(x + a, y + b, 0, 0.25, 0.25, 0.55, ink)
        I.box(x, y, 0.5, L, B_, 0.32, n2)
        z = 0.822
        F([(x + 0.12, y + 0.12, z), (x + L - 0.12, y + 0.12, z), (x + L - 0.12, y + B_ - 0.12, z), (x + 0.12, y + B_ - 0.12, z)], "#F6FBFF", lw=0.8)
        I.line([(x + L / 2, y + 0.12, z + 0.001), (x + L / 2, y + B_ - 0.12, z + 0.001)], 1.6, n1)
        for a, r in ((L / 2, 0.36),):
            I.line([(x + a + r * math.cos(TAU * i / 40), y + B_ / 2 + r * math.sin(TAU * i / 40), z + 0.001) for i in range(41)], 1.6, n1)
        for a in (0.12, L - 0.12):
            sg = 1 if a < 1 else -1
            I.line([(x + a + sg * 0.3 * math.sin(math.pi * i / 16), y + B_ / 2 - 0.35 * math.cos(math.pi * i / 16), z + 0.001) for i in range(17)], 1.6, "#3E6FD0")
        for a, b, c in ((0.6, 0.55, n1), (2.5, 1.0, n4)):
            I.tube((x + a, y + b, z), 0.14, 0.06, "z", c)
            I.tube((x + a, y + b, z + 0.06), 0.05, 0.12, "z", c)
        I.tube((x + 1.7, y + 0.7, z), 0.09, 0.03, "z", n3)
    I.add((4.1, 4.0, 0, 7.2, 5.6, 0.95), hockey)
    who(3.7, 4.8, "point")
    who(7.65, 4.75, "up")

    def pinball(x, y, c, c2):
        def f():
            for a, b in ((0.08, 0.1), (0.72, 0.1), (0.08, 1.5), (0.72, 1.5)):
                I.box(x + a, y + b, 0, 0.09, 0.09, 0.62 if b > 1 else 0.7, ink)
            # sloping body
            z0, z1 = 0.98, 0.84
            F([(x, y + 1.7, 0.6), (x + 0.9, y + 1.7, 0.6), (x + 0.9, y + 1.7, z1), (x, y + 1.7, z1)], c)
            F([(x + 0.9, y, 0.68), (x + 0.9, y + 1.7, 0.6), (x + 0.9, y + 1.7, z1), (x + 0.9, y, z0)], mix(c, ink, 0.32))
            F([(x, y, z0), (x + 0.9, y, z0), (x + 0.9, y + 1.7, z1), (x, y + 1.7, z1)], mix(ink, c2, 0.3))
            zt = lambda b: z0 + (z1 - z0) * b / 1.7 + 0.003
            for a, b, r, cc in ((0.28, 0.5, 0.11, n3), (0.6, 0.42, 0.11, n1), (0.44, 0.78, 0.1, n2)):
                I.disc((x + a, y + b, zt(b)), r, "z", cc, lw=0.6)
                I.disc((x + a, y + b, zt(b) + 0.002), r * 0.45, "z", WHITE, False)
            for a, e in ((0.26, 0.16), (0.64, -0.16)):
                I.line([(x + a, y + 1.36, zt(1.36)), (x + a + e, y + 1.48, zt(1.48))], 3.0, WHITE)
            for q in range(4):
                I.line([(x + 0.1, y + 0.95 + 0.1 * q, zt(1)), (x + 0.2, y + 1.0 + 0.1 * q, zt(1))], 1.4, n4)
            I.box(x, y, z0, 0.9, 0.22, 0.95, c)
            F([(x + 0.07, y + 0.223, z0 + 0.12), (x + 0.83, y + 0.223, z0 + 0.12), (x + 0.83, y + 0.223, z0 + 0.86), (x + 0.07, y + 0.223, z0 + 0.86)], c2, lw=0.8)
            F([(x + 0.45 + p, y + 0.225, z0 + 0.5 + q) for p, q in _star(0, 0, 0.25, 5, 0.5)], WHITE, lw=0.6)
        I.add((x, y, 0, x + 0.9, y + 1.7, 1.95), f)
    pinball(8.0, 7.1, n3, n1)
    pinball(9.15, 7.1, n1, n2)
    who(8.45, 9.2, "stand")

    def hoops():
        x, y = 8.4, 0.15
        I.box(x, y, 0, 1.3, 2.6, 0.55, n4)
        F([(x + 0.08, y + 0.7, 0.553), (x + 1.22, y + 0.7, 0.553), (x + 1.22, y + 2.5, 0.553), (x + 0.08, y + 2.5, 0.553)], mix(ink, n4, 0.2), lw=0.7)
        I.box(x, y, 0.55, 1.3, 0.16, 1.95, mix(w1, WHITE, 0.25))
        F([(x + 0.14, y + 0.163, 1.4), (x + 1.16, y + 0.163, 1.4), (x + 1.16, y + 0.163, 2.3), (x + 0.14, y + 0.163, 2.3)], WHITE, lw=0.8)
        F([(x + 0.42, y + 0.165, 1.55), (x + 0.88, y + 0.165, 1.55), (x + 0.88, y + 0.165, 1.95), (x + 0.42, y + 0.165, 1.95)], n1, lw=0.6)
        F([(x + 0.49, y + 0.166, 1.62), (x + 0.81, y + 0.166, 1.62), (x + 0.81, y + 0.166, 1.88), (x + 0.49, y + 0.166, 1.88)], WHITE, False)
        R = [(x + 0.65 + 0.24 * math.cos(TAU * i / 30), y + 0.42 + 0.24 * math.sin(TAU * i / 30), 1.55) for i in range(31)]
        for i in range(0, 30, 3):
            I.line([R[i], (x + 0.65 + 0.13 * math.cos(TAU * i / 30), y + 0.42 + 0.13 * math.sin(TAU * i / 30), 1.18)], 0.8, WHITE)
        I.line(R, 2.8, "#F0502E")
        for a, b in ((0.3, 1.9), (0.62, 2.2), (0.95, 1.95), (0.6, 1.7)):
            u, v = I.p(x + a, y + b, 0.7)
            k.put(k.ell(u, v, 0.17 * s + I.lw * 0.7), ink)
            k.put(k.ell(u, v, 0.17 * s), "#F2843A")
            k.put(pen(k, [(u - 0.17 * s, v), (u + 0.17 * s, v)], I.lw) + pen(k, [(u, v - 0.17 * s), (u, v + 0.17 * s)], I.lw), ink)
    I.add((8.4, 0.15, 0, 9.7, 2.75, 2.5), hoops)
    who(9.05, 3.15, "up")

    def dance():
        x, y = 3.3, 7.4
        I.box(x, y, 0, 2.6, 1.7, 0.16, mix(ink, w1, 0.35))
        for q in range(2):
            for i in range(3):
                for j in range(3):
                    if (i, j) != (1, 1) and (i + j) % 2 or (i, j) == (1, 1):
                        a, b = x + 0.1 + 1.25 * q + 0.38 * i, y + 0.28 + 0.4 * j
                        F([(a, b, 0.162), (a + 0.34, b, 0.162), (a + 0.34, b + 0.36, 0.162), (a, b + 0.36, 0.162)], (WHITE if (i, j) == (1, 1) else (n1, n2, n3, n4)[(i + 2 * j + q) % 4]), lw=0.6)
    I.add((3.3, 7.4, 0, 5.9, 9.1, 0.17), dance)
    _worker(I, rng, 3.95, 8.25, 0.17, 1.2, look, "up")
    _worker(I, rng, 5.2, 8.25, 0.17, 1.2, look, "up")

    def counter():
        x, y = 0.2, 8.35
        I.box(x, y, 0, 2.4, 0.85, 0.95, n3)
        F([(x + 0.12, y + 0.853, 0.12), (x + 2.28, y + 0.853, 0.12), (x + 2.28, y + 0.853, 0.78), (x + 0.12, y + 0.853, 0.78)], mix(n3, ink, 0.25), lw=0.7)
        for q in range(5):
            F([(x + 0.35 + 0.43 * q + p, y + 0.855, 0.45 + r) for p, r in _star(0, 0, 0.17, 5, 0.5)], (WHITE, n1, n2, n4, WHITE)[q], lw=0.5)
        I.box(x + 1.7, y + 0.2, 0.95, 0.5, 0.45, 0.35, ink)
        for q in range(3):
            I.tube((x + 0.35 + 0.4 * q, y + 0.42, 0.95), 0.14, 0.42, "z", mix("#D8F4FA", WHITE, 0.2), cap=(n1, n4, n2)[q])
    I.add((0.2, 8.35, 0, 2.6, 9.2, 1.4), counter)
    who(0.95, 7.95, "stand")
    for x, y in ((6.5, 6.7), (7.0, 7.9), (9.6, 4.3), (6.6, 9.2), (3.0, 3.7)):
        who(x, y, rng.choice(["walk", "stand", "carry", "point"]))

    def bin_(x=9.55, y=5.2):
        I.tube((x, y, 0), 0.26, 0.7, "z", n2)
        I.disc((x, y, 0.702), 0.17, "z", ink, False)
    I.add((9.29, 4.94, 0, 9.81, 5.46, 0.72), bin_)
    I.flush()
    # ------------------------------------------------ a big thing on a small plate in each free corner
    q_ = min(0.088, X * 0.075) if Y < 1.3 else 0.13
    if Y < 1.3:
        at = [(0.125 * X + 0.0, 0.135), (X - 0.125 * X, 0.135), (0.125 * X, Y - 0.115), (X - 0.125 * X, Y - 0.115)]
    else:
        at = [(X * 0.22, Y * 0.13), (X * 0.78, Y * 0.13), (X * 0.22, Y * 0.89), (X * 0.78, Y * 0.89)]
    for (u, v), what, c in zip(at, rng.sample(["pad", "coins", "corn", "soda", "stick", "gift", "cart"], 4), rng.sample(neon, 4)):
        J = Iso(k, u, v, q_ * 0.62, ink, 0.0018)
        J.floor = c
        J.way = rng.choice([1, -1])
        c2, c3 = rng.sample([z for z in neon if z != c], 2)
        J.box(-1, -1, -0.24, 2, 2, 0.24, c)
        J.face([(-0.8, -0.8, 0.001), (0.8, -0.8, 0.001), (0.8, 0.8, 0.001), (-0.8, 0.8, 0.001)], mix(c, WHITE, 0.55), lw=0.7)
        if what == "coins":
            for x, y, n in ((-0.35, -0.35, 6), (0.4, -0.3, 3), (-0.3, 0.42, 4), (0.42, 0.42, 2)):
                for i in range(n):
                    J.tube((x + 0.03 * (i % 2), y, 0.13 * i), 0.31, 0.13, "z", "#F2B62E", cap="#FFD95A")
                J.face([(x + 0.03 * ((n - 1) % 2) + p, y + r, 0.13 * n + 0.001) for p, r in _star(0, 0, 0.18, 5, 0.5)], "#FFF3B8", lw=0.6)
        elif what == "corn":
            P5 = [(-0.4, -0.4), (0.4, -0.4), (0.4, 0.4), (-0.4, 0.4)]
            B5 = [(-0.55, -0.55), (0.55, -0.55), (0.55, 0.55), (-0.55, 0.55)]
            for a, b in ((3, 2), (2, 1)):
                for i in range(6):
                    l0 = lambda R, z, t_: (R[a][0] + (R[b][0] - R[a][0]) * t_, R[a][1] + (R[b][1] - R[a][1]) * t_, z)
                    col = c2 if i % 2 else WHITE
                    J.face([l0(P5, 0, i / 6), l0(P5, 0, (i + 1) / 6), l0(B5, 1.25, (i + 1) / 6), l0(B5, 1.25, i / 6)], mix(col, ink, 0.18 if a == 2 else 0.0), lw=0.6)
            G_ = [(x * 0.27 + 0.1 * (y % 2), y * 0.27, 1.27 + 0.14 * (2 - max(abs(x), abs(y)))) for x in range(-2, 3) for y in range(-2, 3)]
            for x, y, z in sorted(G_, key=lambda g: g[0] + g[1] + g[2] * 0.1):
                a, b = J.p(x * 0.9, y * 0.9, z)
                r = 0.19 * J.s
                k.put(k.ell(a, b, r + 0.0011), ink)
                k.put(k.ell(a, b, r), "#FFF0B0")
                k.put(k.ell(a - r * 0.25, b - r * 0.3, r * 0.5), "#FFFBE6")
        elif what == "soda":
            J.tube((0, 0, 0), 0.4, 1.35, "z", c2, r2=0.55)
            J.tube((0, 0, 1.35), 0.6, 0.14, "z", WHITE)
            J.line([(0.05, 0.0, 1.48), (0.05, 0.0, 2.0), (0.35, 0.0, 2.2)], 6.4)
            J.line([(0.05, 0.0, 1.48), (0.05, 0.0, 2.0), (0.35, 0.0, 2.2)], 4.4, c3)
        elif what == "stick":
            J.box(-0.62, -0.62, 0, 1.24, 1.24, 0.42, c2)
            J.disc((-0.05, -0.05, 0.421), 0.32, "z", ink)
            J.line([(-0.05, -0.05, 0.42), (-0.05, -0.05, 1.25)], 6.5)
            J.line([(-0.05, -0.05, 0.42), (-0.05, -0.05, 1.25)], 4.5, "#D5DCE6")
            a, b = J.p(-0.05, -0.05, 1.42)
            for r, z in ((0.36 * J.s + 0.0012, ink), (0.36 * J.s, "#F0304E")):
                k.put(k.ell(a, b, r), z)
            k.put(k.ell(a - 0.12 * J.s, b - 0.13 * J.s, 0.1 * J.s, 0.07 * J.s), "#FFB3C0")
            J.tube((0.4, 0.4, 0.42), 0.14, 0.1, "z", c3)
            J.tube((0.0, 0.45, 0.42), 0.12, 0.1, "z", "#FFD23F")
        elif what == "gift":
            J.box(-0.55, -0.55, 0, 1.1, 1.1, 0.85, c2)
            J.box(-0.62, -0.62, 0.85, 1.24, 1.24, 0.25, mix(c2, WHITE, 0.2))
            for R in ([(-0.12, 0.62, 0.85), (0.12, 0.62, 0.85), (0.12, 0.62, 1.1), (-0.12, 0.62, 1.1)], [(-0.12, 0.551, 0), (0.12, 0.551, 0), (0.12, 0.551, 0.85), (-0.12, 0.551, 0.85)], [(0.62, -0.12, 0.85), (0.62, 0.12, 0.85), (0.62, 0.12, 1.1), (0.62, -0.12, 1.1)], [(0.551, -0.12, 0), (0.551, 0.12, 0), (0.551, 0.12, 0.85), (0.551, -0.12, 0.85)], [(-0.12, -0.62, 1.101), (0.12, -0.62, 1.101), (0.12, 0.62, 1.101), (-0.12, 0.62, 1.101)], [(-0.62, -0.12, 1.102), (0.62, -0.12, 1.102), (0.62, 0.12, 1.102), (-0.62, 0.12, 1.102)]):
                J.face(R, WHITE, lw=0.7)
            a, b = J.p(0, 0, 1.12)
            for z in (-1, 1):
                Lp = k.poly([(a + z * p * J.s, b - r * J.s) for p, r in smooth([(0, 0), (0.18, 0.34), (0.48, 0.36), (0.46, 0.08)], True, 8)])
                k.put(_off(Lp, 0.0012 * k.U, pc.JT_ROUND), ink)
                k.put(Lp, c3)
            k.put(k.ell(a, b - 0.06 * J.s, 0.11 * J.s + 0.0011), ink)
            k.put(k.ell(a, b - 0.06 * J.s, 0.11 * J.s), WHITE)
        elif what == "cart":                                                  # a game cartridge that stands up
            J.box(-0.62, -0.12, 0, 1.24, 0.34, 1.35, c2)
            J.face([(-0.48, 0.221, 0.42), (0.48, 0.221, 0.42), (0.48, 0.221, 1.2), (-0.48, 0.221, 1.2)], WHITE, lw=0.7)
            J.face([(p, 0.223, 0.8 + r) for p, r in _star(0, 0, 0.3, 5, 0.5)], c3, lw=0.7)
            for i in range(4):
                J.face([(-0.45 + 0.25 * i, 0.221, 0.08), (-0.3 + 0.25 * i, 0.221, 0.08), (-0.3 + 0.25 * i, 0.221, 0.28), (-0.45 + 0.25 * i, 0.221, 0.28)], mix(c2, ink, 0.45), lw=0.5)
        else:                                                                 # a game pad
            J.box(-0.75, -0.45, 0, 1.5, 0.95, 0.34, mix(WHITE, ink, 0.06))
            t = 0.342
            for R in ([(-0.6, -0.08), (-0.15, -0.08), (-0.15, 0.1), (-0.6, 0.1)], [(-0.465, -0.215), (-0.285, -0.215), (-0.285, 0.235), (-0.465, 0.235)]):
                J.face([(*p, t) for p in R], ink, False)
            for i, (x, y) in enumerate(((0.28, 0.12), (0.54, -0.1))):
                J.tube((x, y, 0.34), 0.13, 0.08, "z", (c2, "#F0304E")[i])
    seal(doc, W, H)
    title = "Retro Arcade Hall With Game Machines, Pinball, Claw Machine, Air Hockey And Neon Signs, Isometric Eighties Interior"
    return doc, _out("arcade_hall", "Isometric Retro Arcade", title, ["Isometric Arcade Interior", "Retro Game Hall", "Eighties Neon Arcade"], "People play old game machines, pinball, air hockey and basketball in a hall with neon signs.",
                     ["arcade", "retro games", "video game", "pinball", "claw machine", "isometric", "1980s", "neon", "gaming", "interior", "fun", "people", "amusement"], [w1, *neon[:3]], bg)


# ---------------------------------------------------------------- stripes
#         paper, top ink, middle ink, bottom ink
BENTS = [("#F4EDE0", "#17715A", "#E23B26", "#2B1F7A"), ("#FFF0D2", "#D8325E", "#F29A1E", "#1D2F6F"), ("#EAF3EC", "#1F4FA0", "#E8547A", "#0E5E5A"), ("#FBE6DA", "#7A2F8E", "#F26A3A", "#1B4F72"), ("#F6EFD8", "#C8541E", "#1F8F86", "#4A1F4E"), ("#14102A", "#FF5F9E", "#FFC94A", "#4FD0E0")]


def stripe_poster(rng, W, H, pal=None):
    paper, a_, b_, c_ = _colors(rng, BENTS)
    doc, k, X, Y, m = _start(W, H, paper)
    box = lambda x0, y0, x1, y1: k.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    cx = X / 2
    hz0, hz1 = Y * 0.5, Y * 0.585                                             # the band in the middle
    top, midb, bot = box(-1, -1, X + 1, hz0), box(-1, hz0, X + 1, hz1), box(-1, hz1, X + 1, Y + 1)
    step = rng.choice([0.03, 0.034, 0.038])
    cut = rng.choice(["corner", "corner", "round", "peak"])

    def nest(cy, up):
        """Frames in frames that run off the page, as alternating stripes that get heavier outwards."""
        R = []
        n = int((max(X, Y) + 0.4) / step)
        for q in range(n, 0, -1):
            w_, h_ = 0.2 + q * step * (0.95 if X < 1.2 else 1.15), 0.1 + q * step
            e = min(w_, h_) * 0.55
            if cut == "corner":
                P = [(cx - w_, cy + h_), (cx - w_, cy - h_ + e), (cx - w_ + e, cy - h_), (cx + w_ - e, cy - h_), (cx + w_, cy - h_ + e), (cx + w_, cy + h_)]
            elif cut == "round":
                P = [(cx - w_, cy + h_)] + [(cx - w_ * math.cos(math.pi * i / 60), cy - h_ * math.sin(math.pi * i / 60)) for i in range(61)] + [(cx + w_, cy + h_)]
            else:
                P = [(cx - w_, cy + h_), (cx - w_, cy - h_ * 0.35), (cx, cy - h_ * 1.25), (cx + w_, cy - h_ * 0.35), (cx + w_, cy + h_)]
            if not up:
                P = [(x, 2 * cy - y) for x, y in P]
            f = min(0.86, 0.16 + 0.95 * (q / n) ** 0.9)                        # heavier and heavier towards the edge
            R.append((P, f))
        return R
    for area, cy, up, col in ((top, hz0, True, a_), (bot, hz1, False, c_)):
        for P, f in nest(cy, up):                                             # a stripe is one frame minus itself, a little smaller
            A = k.poly(P)
            B = _off(A, -step * f * k.U, pc.JT_MITER)
            S = _clip(_clip(A, B, SUB) if B else A, area, AND)
            if S:
                k.put(S, col)
    n = 7
    for q in range(n):
        y = hz0 + (hz1 - hz0) * q / n
        k.put(box(-0.1, y, X + 0.1, y + (hz1 - hz0) / n * (0.35 + 0.35 * q / n)), b_)

    def lined(S, col, y0, y1, st, grow=True):
        """An area covered with level stripes on paper, with a clean edge."""
        k.put(_off(S, 0.011 * k.U, pc.JT_ROUND), paper)
        T, y, q, nn = [], y0, 0, (y1 - y0) / st
        while y < y1:
            T += box(-0.5, y, X + 0.5, y + st * (0.3 + 0.55 * q / nn if grow else 0.55))
            y += st
            q += 1
        k.put(_clip(_merge(T), S, AND), col)
        k.put(_clip(_off(S, 0.0045 * k.U, pc.JT_ROUND), S, SUB), col)

    def eye(x, y, r, col):
        """An eye in a diamond."""
        D = k.poly([(x, y - 1.5 * r), (x + r, y), (x, y + 1.5 * r), (x - r, y)])
        k.put(_off(D, 0.009 * k.U, pc.JT_MITER), paper)
        k.put(D, col)
        L = smooth([(x - 0.72 * r, y), (x, y - 0.42 * r), (x + 0.72 * r, y)], False, 16)
        U = smooth([(x + 0.72 * r, y), (x, y + 0.42 * r), (x - 0.72 * r, y)], False, 16)
        k.put(k.poly(L + U), paper)
        k.put(k.ell(x, y, 0.31 * r), b_)
        k.put(k.ell(x, y, 0.16 * r), col)
        for i in range(5):
            t = -math.pi / 2 + (i - 2) * 0.42
            k.put(pen(k, [(x + 0.62 * r * math.cos(t) * 0.9, y + 0.52 * r * math.sin(t)), (x + 0.84 * r * math.cos(t) * 0.8, y + 0.78 * r * math.sin(t))], 0.045 * r), paper)
    # ------------------------------------------------ sky: a big disc, and what stands beside it
    R = min(0.2, X * 0.2) if Y < 1.3 else 0.24
    dy = hz0 - R * 1.12 - 0.02
    plan = rng.choice(["one", "big", "big", "three"]) if X > 1.2 else rng.choice(["one", "big", "big"])
    names_ = rng.sample(["cat", "rabbit", "owl", "bear", "fox"], 3)
    big_s = min(0.98, X * 0.8) * (0.86 if names_[0] == "rabbit" else 1) if Y < 1.3 else 1.0
    big_y = (0.5 if names_[0] == "rabbit" else 0.42) if Y < 1.3 else Y * 1.02 - 0.76
    sky = "halo" if plan == "big" else rng.choice(["disc", "disc", "pair", "arch", "moons"])
    if sky == "disc":
        lined(k.ell(cx, dy, R), c_, dy - R, dy + R, 0.024)
        eye(cx, dy, R * 0.45, a_)
    elif sky == "halo":
        hy = big_y
        kind_ = rng.choice(["sun", "star", "eyes"])
        r = 0.36 if Y < 1.3 else 0.42
        if kind_ == "star":
            lined(k.poly(_star(cx, hy, r * 1.12, 16, 0.76)), c_, hy - r * 1.15, hy + r * 1.15, 0.026)
        else:
            lined(k.ell(cx, hy, r), c_, hy - r, hy + r, 0.026)
        for q, z in ((0.79, paper), (0.74, b_)):
            k.put(k.ell(cx, hy, r * q), z)
        for sg in (-1, 1):                                                    # an eye or a moon at either side
            u, w = cx + sg * (0.55 if X > 1.2 else 0.33), (0.2 if Y < 1.3 else 0.3)
            if X > 1.2 or Y > 1.3:
                lined(k.ell(u, w, 0.125), b_ if kind_ == "sun" else c_, w - 0.125, w + 0.125, 0.02)
                eye(u, w, 0.055, a_)
    elif sky == "moons":                                                      # a row of moons, full in the middle
        for i in range(-2, 3):
            r = R * (0.62 - 0.12 * abs(i))
            u = cx + i * R * 1.02 + (0.0 if abs(i) < 2 else (0.1 * R * (-1 if i > 0 else 1)))
            C = k.ell(u, dy, r)
            if not i:
                lined(C, c_, dy - r, dy + r, 0.02)
                eye(u, dy, r * 0.5, a_)
            else:
                S = _clip(C, k.ell(u - (1 if i > 0 else -1) * r * (0.55 if abs(i) > 1 else 0.9), dy, r), SUB)
                k.put(_off(C, 0.011 * k.U, pc.JT_ROUND), paper)
                k.put(C, mix(c_, paper, 0.72))
                k.put(S, c_)
    elif sky == "pair":
        d = R * 1.12
        lined(k.ell(cx - d, dy, R * 0.95), c_, dy - R, dy + R, 0.024)
        eye(cx - d, dy, R * 0.42, a_)
        S = k.poly(_star(cx + d, dy + 0.02 * R, R * 1.08, 8, 0.62))
        lined(S, b_, dy - R * 1.1, dy + R * 1.1, 0.024)
        k.put(k.ell(cx + d, dy, R * 0.32), paper)
        k.put(k.ell(cx + d, dy, R * 0.24), a_)
    else:
        A = _merge(k.ell(cx, dy, R * 1.05) + box(cx - R * 1.05, dy, cx + R * 1.05, hz0))
        lined(A, c_, dy - R * 1.05, hz0, 0.024)
        for q, z in ((0.62, paper), (0.52, b_), (0.36, paper), (0.27, a_)):
            k.put(_merge(k.ell(cx, dy + 0.1, R * q) + box(cx - R * q, dy + 0.1, cx + R * q, hz0)), z)
    # ------------------------------------------------ on the horizon: little domes and pyramids
    for sg in (-1, 1):
        x = cx + sg * (0.36 if X < 1.2 else 0.5)
        for i in range(3 if X > 1.2 else 1):
            q = [0.085, 0.062, 0.045][i]
            u = x + sg * [0.0, 0.14, 0.25][i]
            if (i + (sg > 0)) % 2 == 0:
                for j, z in enumerate((paper, a_, paper, a_, paper, a_)):
                    r = q * (1.12 - 0.19 * j)
                    k.put(_clip(k.ell(u, hz1, r), box(-1, -1, X + 1, hz1), AND), z)
            else:
                k.put(k.poly([(u - q * 1.25, hz1), (u, hz1 - q * 1.9), (u + q * 1.25, hz1)]), paper)
                k.put(k.poly([(u - q * 1.08, hz1), (u, hz1 - q * 1.68), (u, hz1)]), a_)
                for j in range(5):
                    y = hz1 - q * (0.18 + 0.3 * j)
                    h_ = (hz1 - y) / (q * 1.68)
                    k.put(k.poly([(u + 0.004, y), (u + q * 1.08 * (1 - h_), y), (u + q * 1.08 * (1 - h_ - 0.07), y - q * 0.12), (u + 0.004, y - q * 0.12)]), a_)
    def figure(who, s, cx, gy, a_, b_, c_):
        G = lambda pts: k.poly([(cx + u * s, gy + v * s) for u, v in pts])
        E = lambda u, v, r, r2=None: k.ell(cx + u * s, gy + v * s, r * s, (r2 or r) * s)
        M = lambda pts: G(smooth(pts, True, 14))
        coat = M([(-0.12, -0.6), (0.12, -0.6), (0.26, -0.36), (0.34, -0.05), (0.2, 0.0), (-0.2, 0.0), (-0.34, -0.05), (-0.26, -0.36)])
        feet = _merge(E(-0.15, -0.005, 0.12, 0.05) + E(0.15, -0.005, 0.12, 0.05))
        hd = {"cat": E(0, -0.76, 0.2, 0.17) + G([(-0.19, -0.78), (-0.19, -1.02), (-0.04, -0.9)]) + G([(0.19, -0.78), (0.19, -1.02), (0.04, -0.9)]), "rabbit": E(0, -0.74, 0.165, 0.16) + M([(-0.1, -0.84), (-0.16, -1.1), (-0.11, -1.26), (-0.05, -1.14), (-0.02, -0.86)]) + M([(0.1, -0.84), (0.16, -1.1), (0.11, -1.26), (0.05, -1.14), (0.02, -0.86)]),
              "fox": M([(0, -0.93), (0.11, -0.91), (0.19, -0.8), (0.21, -0.72), (0.1, -0.66), (0.0, -0.57), (-0.1, -0.66), (-0.21, -0.72), (-0.19, -0.8), (-0.11, -0.91)]) + G([(-0.18, -0.8), (-0.17, -1.08), (-0.03, -0.9)]) + G([(0.18, -0.8), (0.17, -1.08), (0.03, -0.9)]), "owl": M([(-0.2, -0.95), (-0.1, -0.9), (0.1, -0.9), (0.2, -0.95), (0.21, -0.72), (0.0, -0.58), (-0.21, -0.72)]), "bear": E(0, -0.76, 0.19, 0.175) + E(-0.15, -0.91, 0.07) + E(0.15, -0.91, 0.07)}[who]
        tail = pen(k, [(cx + u * s, gy + v * s) for u, v in smooth([(0.24, -0.06), (0.44, -0.08), (0.46, -0.3), (0.38, -0.42)], False, 14)], (0.07 if who == "cat" else 0.13) * s) if who in ("cat", "fox") else []
        allp = _merge([q if pc.Orientation(q) else q[::-1] for q in coat + feet + hd + tail])
        k.put(_off(allp, 0.017 * k.U, pc.JT_ROUND), paper)
        if tail:
            k.put(tail, c_)
        k.put(feet, a_)
        k.put(_merge([q if pc.Orientation(q) else q[::-1] for q in hd]), a_)
        k.put(coat, paper)
        g, j = 0.066, 0
        y = -0.62
        I_ = _off(coat, -0.008 * k.U, pc.JT_ROUND)
        while y < 0.02:                                                           # the dots
            for i in range(-6, 7):
                Q = _clip(E(i * g * 1.1 + (g * 0.55 if j % 2 else 0), y, 0.021), I_, AND)
                if Q:
                    k.put(Q, b_)
            y += g * 0.9
            j += 1
        k.put(_clip(_off(coat, 0.006 * k.U, pc.JT_ROUND), _off(coat, -0.001 * k.U, pc.JT_ROUND), SUB), a_)
        for sg in (-1, 1):                                                        # sleeves, collar
            Sl = [(sg * 0.17, -0.5), (sg * 0.29, -0.3), (sg * 0.13, -0.24)]
            Z = pen(k, [(cx + u * s, gy + v * s) for u, v in smooth(Sl, False, 12)], 0.088 * s)
            k.put(_off(Z, 0.005 * k.U, pc.JT_ROUND), a_)
            k.put(Z, paper)
            for q in range(4):
                u, v = smooth(Sl, False, 12)[3 + 6 * q]
                k.put(E(u, v, 0.02), b_)
            k.put(E(sg * 0.1, -0.235, 0.052), a_)
            k.put(M([(0.0, -0.56), (sg * 0.13, -0.63), (sg * 0.17, -0.55), (sg * 0.08, -0.48)]), c_)
        # what it holds: a flower
        k.put(pen(k, [(cx, gy - 0.23 * s), (cx + 0.01 * s, gy - 0.36 * s)], 0.018 * s), c_)
        for i in range(7):
            t = TAU * i / 7
            k.put(E(0.01 + 0.05 * math.cos(t), -0.385 + 0.05 * math.sin(t), 0.033), c_)
        k.put(E(0.01, -0.385, 0.032), b_)
        # face
        fy = -0.76 if who != "owl" else -0.79
        if who == "owl":
            for sg in (-1, 1):
                for r, z in ((0.086, paper), (0.062, b_), (0.036, a_), (0.014, paper)):
                    k.put(E(sg * 0.082, fy, r), z)
            k.put(G([(-0.028, fy + 0.03), (0.028, fy + 0.03), (0, fy + 0.11)]), b_)
        else:
            for sg in (-1, 1):
                k.put(k.poly([(cx + (sg * 0.075 + p) * s, gy + (fy - 0.01 + q) * s) for p, q in ((0, -0.052), (0.036, 0), (0, 0.052), (-0.036, 0))]), paper)
                k.put(E(sg * 0.075, fy - 0.01, 0.015), c_)
                if who != "bear":
                    for q in range(3):
                        k.put(pen(k, [(cx + sg * 0.085 * s, gy + (fy + 0.075 + 0.012 * q) * s), (cx + sg * (0.2 if who in ("cat", "fox") else 0.17) * s, gy + (fy + 0.055 + 0.035 * q) * s)], 0.007 * s), paper)
            if who == "bear":
                k.put(E(0, fy + 0.075, 0.075, 0.06), paper)
            k.put(M([(-0.03, fy + 0.045), (0.03, fy + 0.045), (0, fy + 0.078)]), b_)
            k.put(pen(k, [(cx + u * s, gy + (fy + v) * s) for u, v in [(-0.045 + 0.09 * i / 32, 0.092 + 0.022 * abs(math.sin(math.pi * i / 16))) for i in range(33)]], 0.012 * s), paper if who != "bear" else a_)
            if who in ("cat", "fox"):
                for sg in (-1, 1):
                    k.put(G([(sg * 0.165, -0.87), (sg * 0.165, -0.975), (sg * 0.09, -0.91)]), b_)
            elif who == "rabbit":
                for sg in (-1, 1):
                    k.put(M([(sg * 0.075, -0.9), (sg * 0.11, -1.1), (sg * 0.105, -1.18), (sg * 0.07, -1.08), (sg * 0.055, -0.92)]), b_)
    # ------------------------------------------------ in front: somebody in a dotted coat
    who0, s0, cx0 = names_[0], min(0.5, (Y - hz1) * 1.12), cx
    todo = [(who0, s0, cx0, Y - 0.035, 0)]
    if plan == "big":
        todo = [(who0, big_s, cx0, big_y + 0.76 * big_s, 0)]
    elif plan == "three":
        todo = [(names_[1], s0 * 0.78, cx - 0.47, Y - 0.04, 1), (names_[2], s0 * 0.78, cx + 0.47, Y - 0.04, 2), *todo]
    a0_, b0_, c0_ = a_, b_, c_
    for who, s, cx, gy, turn in todo:
        a_, b_, c_ = [(a0_, b0_, c0_), (c0_, b0_, a0_), (b0_, a0_, c0_)][turn]
        figure(who, s, cx, gy, a_, b_, c_)
    who = who0
    seal(doc, W, H)
    nm = {"cat": "Cat", "rabbit": "Rabbit", "owl": "Owl", "bear": "Bear", "fox": "Fox"}[who]
    title = "Surreal %s In A Dotted Coat Before A Striped Sky, Three Color Psychedelic Screen Print Poster Style" % nm
    return doc, _out("stripe_poster", "Striped Dream Poster With %s" % nm, title, ["Psychedelic Stripe Poster", "Surreal %s Illustration" % nm, "Three Color Screen Print"], "A %s in a dotted coat holds a flower under a striped sky that folds round the page." % nm.lower(),
                     ["stripes", "psychedelic", "surreal", nm.lower(), "poster", "screen print", "1960s", "op art", "eye", "dream", "polka dots", "three color", "vintage"], [a_, b_, c_], paper)


STYLES = {"stripe_poster": "Striped dream posters with animals", "arcade_hall": "Retro arcade hall (isometric)", "forest_light": "Deep forest with a bright clearing"}
GENERATORS = {k: globals()[k] for k in STYLES}
