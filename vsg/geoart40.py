"""After the references (own designs):
  dream_totem - a mirrored island where trees, flowers and hills make a face
  rainbow_bands - people with huge rainbow hair, round glasses and loud sleeves"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge
from .geoart21 import _start
from .geoart5 import _off
from .overprint import SC
from .retro3d import seal


def _paint(k):
    """Drawing helpers for flat patterned forms on the kit k."""
    def fix(R):
        return _merge([r if pc.Orientation(r) else r[::-1] for r in R])

    def box_of(A):
        xs, ys = [p / SC for r in A for p, _ in r], [q / SC for r in A for _, q in r]
        return (min(xs) - k.cx) / k.U, (min(ys) - k.cy) / k.U, (max(xs) - k.cx) / k.U, (max(ys) - k.cy) / k.U

    def fill(A, kind, c, g=0.03, w=0.45, turn=0.0):
        """Print a pattern of the colour c on the shape A."""
        if not A:
            return
        x0, y0, x1, y1 = box_of(A)
        cx, cy, R = (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0) / 2 + g
        T = lambda pts: k.poly([(cx + a, cy + b) for a, b in _rot(pts, turn)])
        n, Z = int(R / g) + 1, []
        if kind == "dots":
            for i in range(-n, n + 1):
                for j in range(-n, n + 1):
                    p = _rot([((i + 0.5 * (j % 2)) * g, j * g * 0.87)], turn)[0]
                    Z += k.ell(cx + p[0], cy + p[1], g * w * 0.6)
        elif kind == "stripes":
            for i in range(-n, n + 1):
                Z += T([(-R, i * g), (R, i * g), (R, (i + w) * g), (-R, (i + w) * g)])
        elif kind == "bars":
            for i in range(-n, n + 1):
                Z += T([(i * g, -R), ((i + w) * g, -R), ((i + w) * g, R), (i * g, R)])
        elif kind == "check":
            for i in range(-n, n + 1):
                for j in range(-n, n + 1):
                    if (i + j) % 2:
                        Z += T([(i * g, j * g), (i * g + g, j * g), (i * g + g, j * g + g), (i * g, j * g + g)])
        elif kind == "zig":
            for i in range(-n, n + 1):
                Lz = [(-R + g * 0.5 * q, i * g + (0.42 * g if q % 2 else 0)) for q in range(int(4 * R / g) + 2)]
                Z += T(Lz + [(a, b + w * g) for a, b in reversed(Lz)])
        elif kind == "scales":
            for j in range(n, -n - 1, -1):
                for i in range(-n, n + 1):
                    p = ((i + 0.5 * (j % 2)) * g, j * g * 0.5)
                    Z += pen(k, [(cx + p[0] + 0.5 * g * math.cos(math.pi * q / 10), cy + p[1] + 0.5 * g * math.sin(math.pi * q / 10)) for q in range(11)], g * 0.12)
        Z = _clip(Z if kind == "check" else fix(Z), A, AND)
        if Z:
            k.put(Z, c)
    return fix, fill


# ---------------------------------------------------------------- the face in the landscape
#        sky, water, ink, cream, five paints
TOTEM = [("#62C2D0", "#0B5E86", "#1C1410", "#F8F3C8", ["#EC337A", "#F59410", "#EF7FB0", "#8A8A1E", "#8E1E5A"]), ("#F6C84A", "#C23A2E", "#231018", "#FFF6E0", ["#1F7F86", "#E8442E", "#F59AB0", "#3F3F7E", "#F28A2A"]), ("#2A2152", "#151038", "#0C0820", "#FFE9C0", ["#FF5F8F", "#FFB43A", "#5CD0C0", "#8A5AE0", "#F27A3A"]), ("#F4A8B8", "#7A2F6E", "#2A1026", "#FFF3E0", ["#E8432E", "#F9B53A", "#2F8F8A", "#5A3FA0", "#F26A8E"]),
         ("#BFE3C0", "#1F6E5E", "#10241E", "#FFF9E2", ["#F2643D", "#F6BE3A", "#E88AB0", "#2F6FA8", "#A83A5E"]), ("#F2E4C8", "#2F5F8A", "#1E1A22", "#FFFFFF", ["#D8402E", "#F2A93A", "#3F9A94", "#EF8AA8", "#5A3A78"])]


def dream_totem(rng, W, H, pal=None):
    sky, sea, ink, cream, ps = _colors(rng, TOTEM)
    doc, k, X, Y, m = _start(W, H, sky, ink)
    fix, fill = _paint(k)
    v = rng.uniform
    P = list(ps)
    rng.shuffle(P)
    p1, p2, p3, p4, p5 = P
    cx = X / 2
    s = 0.94 if Y < 1.3 else min(1.25, X * 1.2)
    wl = Y * 0.86 if Y < 1.3 else Y * 0.76                                    # water line
    T = lambda pts, z=1: k.poly([(cx + z * a * s, wl + b * s) for a, b in pts])
    M = lambda pts, z=1, n=12: T(smooth(pts, True, n), z)
    E = lambda a, b, r, r2=None, z=1, t=0.0: T([(a + p, b + q) for p, q in _rot([(r * math.cos(TAU * i / 80), (r2 or r) * math.sin(TAU * i / 80)) for i in range(80)], t)], z)
    pats = ["dots", "stripes", "bars", "scales", "dots", "zig"]
    dim = lambda c: mix(c, ink, 0.55) if luminance(c) > 0.12 else mix(c, cream, 0.35)

    def two(f):
        for z in (-1, 1):
            f(z)

    def pat(A, c, kind=None, g=0.024, w=0.42):
        fill(A, kind or rng.choice(pats), c, g, w)
    # ------------------------------------------------ behind: stripes of sky, moon, clouds
    if X > 1.2 or Y > 1.3:
        for i in range(7):
            r = 1.05 - 0.09 * i
            k.put(k.ell(cx, wl - 0.36 * s, r * s, r * 0.95 * s), mix(sky, (cream if luminance(sky) > 0.2 else p4), 0.035 * (i + 1)))
    k.put(E(0, -0.83, 0.075), cream)
    cl = lambda x, y, r, z: k.put(fix(E(x, y, r, None, z) + E(x + r * 1.05, y + 0.25 * r, r * 0.72, None, z) + E(x - r * 1.0, y + 0.3 * r, r * 0.66, None, z) + T([(x - r * 1.1, y + 0.2 * r), (x + r * 1.2, y + 0.2 * r), (x + r * 1.2, y + r * 0.96), (x - r * 1.1, y + r * 0.96)], z)), cream)
    two(lambda z: (cl(0.36, -0.62, 0.05, z), cl(0.5, -0.26, 0.048, z)))
    if X > 1.2:
        two(lambda z: (cl(0.68, -0.52, 0.04, z), cl(0.64, -0.72, 0.03, z)))
    # ------------------------------------------------ what crowns it
    crown = rng.choice(["rainbow", "rainbow", "petals", "peaks", "fan"])
    if crown == "rainbow":
        for i, c in enumerate((p1, p2, p5 if p5 != p1 else p3, p3, p1)):
            r = 0.3 - 0.037 * i
            k.put(E(0, -0.5, r, r * 1.02), c)
    elif crown == "petals":
        for q, (r, c) in enumerate(((0.3, p1), (0.225, p2), (0.15, p3))):
            for i in range(9):
                a = math.pi * (0.02 + 0.96 * i / 8)
                A = E(0.62 * r * math.cos(a), -0.52 - 0.72 * r * math.sin(a), r * 0.42, r * 0.17, 1, -a)
                k.put(_off(A, 0.003 * k.U, pc.JT_ROUND), ink)
                k.put(A, c if i % 2 else mix(c, cream, 0.2))
                fill(A, "dots" if q == 0 else "stripes", dim(c), 0.017, 0.4)
    elif crown == "peaks":
        for a, h, w, c in ((-0.15, 0.3, 0.17, p4), (0.15, 0.3, 0.17, p4), (0.0, 0.4, 0.2, p1)):
            A = T([(a - w, -0.42), (a, -0.42 - h), (a + w, -0.42)])
            k.put(A, c)
            pat(A, dim(c), "stripes", 0.028, 0.4)
            k.put(_clip(A, T([(a - w, -0.42 - h * 0.66)] + [(a - w * 0.5 + w * i / 6, -0.42 - h * (0.66 if i % 2 else 0.54)) for i in range(7)] + [(a + w, -0.42 - h * 0.66), (a + w, -1.2), (a - w, -1.2)]), AND), cream)
    else:
        for i in range(9):
            a = math.pi * i / 9
            A = T([(0, -0.48)] + [(0.33 * math.cos(a + math.pi / 9 * j / 8), -0.48 - 0.33 * math.sin(a + math.pi / 9 * j / 8)) for j in range(9)])
            k.put(A, (p1, p2, p3)[i % 3])
            if i % 2:
                fill(A, "dots", dim((p1, p2, p3)[i % 3]), 0.022, 0.4)
        k.put(pen(k, [(cx + 0.33 * s * math.cos(math.pi * i / 40), wl - 0.48 * s - 0.33 * s * math.sin(math.pi * i / 40)) for i in range(41)], 0.014), cream)
    # a small flower on the forehead
    n = rng.choice([5, 6, 7])
    k.put(fix([r for i in range(n) for r in E(0.05 * math.cos(TAU * i / n - 1.57), -0.63 + 0.05 * math.sin(TAU * i / n - 1.57), 0.034)]), p3 if crown != "rainbow" else cream)
    k.put(E(0, -0.63, 0.036), p5)
    k.put(E(0, -0.63, 0.016), p2)
    # ------------------------------------------------ hills at the sides, ears, trunks

    def side(z):
        A = M([(0.16, -0.05), (0.15, -0.42), (0.22, -0.6), (0.29, -0.62), (0.34, -0.5), (0.38, -0.2), (0.38, -0.02)], z)
        k.put(A, sea if sea != sky else p4)
        fill(A, "stripes", dim(sea), 0.032, 0.4)
    two(side)
    ear = rng.choice(["shell", "leaf", "snail", "moon"])

    def ears(z):
        if ear == "shell":
            for q, c, pt in ((1.0, p1, None), (0.78, ink, None), (0.62, p4, "dots"), (0.3, p1, None)):
                A = M([(0.3, -0.27 - 0.15 * q), (0.38, -0.27 - 0.21 * q), (0.47, -0.27 - 0.15 * q), (0.48, -0.27 + 0.02 * q), (0.42, -0.27 + 0.16 * q), (0.33, -0.27 + 0.13 * q)] if q > 0.5 else [(0.3, -0.33), (0.36, -0.32), (0.37, -0.25), (0.3, -0.22)], z)
                k.put(A, c)
                if pt:
                    fill(A, pt, dim(c), 0.018, 0.5)
        elif ear == "leaf":
            for i in range(5):
                a = -0.95 + 0.45 * i
                L = [(0, 0), (0.09, -0.045), (0.2, 0), (0.09, 0.045)]
                A = T([(0.31 + p, -0.27 + q) for p, q in _rot(smooth(L, True, 10), a)], z)
                c = (p1, p2, p4, p2, p1)[i]
                k.put(_off(A, 0.003 * k.U, pc.JT_ROUND), ink)
                k.put(A, c)
                fill(A, "stripes", dim(c), 0.02, 0.35)
        elif ear == "snail":
            for i, r in enumerate((0.125, 0.1, 0.075, 0.05, 0.026)):
                k.put(E(0.41 - 0.012 * i, -0.28 + 0.006 * i, r, None, z), (p1, cream, p5, p2, ink)[i])
        else:
            A = _clip(E(0.38, -0.28, 0.14, None, z), E(0.31, -0.31, 0.1, None, z), SUB)
            k.put(A, p2)
            fill(A, "dots", dim(p2), 0.02, 0.45)
            k.put(E(0.33, -0.3, 0.045, None, z), p1)
            k.put(E(0.33, -0.3, 0.02, None, z), cream)
    two(ears)

    def trunk(z):
        for a, w, c, c2 in ((0.285, 0.036, ink, p5), (0.235, 0.022, p2, p3)):
            A = T([(a - w / 2, -0.4), (a + w / 2, -0.4), (a + w / 2 + 0.006, 0.0), (a - w / 2 - 0.006, 0.0)], z)
            k.put(A, c)
            fill(A, "stripes", c2, 0.034, 0.5)
    face = M([(0, -0.55), (0.14, -0.5), (0.22, -0.36), (0.235, -0.18), (0.21, 0.0), (-0.21, 0.0), (-0.235, -0.18), (-0.22, -0.36), (-0.14, -0.5)])
    k.put(face, mix(ink, sea if luminance(sea) > 0.03 else p4, 0.6))
    two(trunk)
    # ------------------------------------------------ the nose: a tree, a mountain, a bird or a vase
    nose = rng.choice(["tree", "volcano", "bird", "vase"])
    if nose == "tree":
        A = M([(0, -0.53), (0.045, -0.46), (0.05, -0.34), (0.1, -0.24), (0.105, -0.17), (0, -0.155), (-0.105, -0.17), (-0.1, -0.24), (-0.05, -0.34), (-0.045, -0.46)])
        k.put(A, sea)
        fill(A, "dots", ink if luminance(sea) > 0.05 else cream, 0.026, 0.45)
    elif nose == "volcano":
        A = T(smooth([(-0.12, -0.16), (-0.07, -0.3), (-0.035, -0.5)], False, 10) + smooth([(0.035, -0.5), (0.07, -0.3), (0.12, -0.16)], False, 10))
        k.put(A, p4)
        fill(A, "zig", dim(p4), 0.032, 0.4)
        k.put(T([(-0.035, -0.5), (0.035, -0.5), (0.052, -0.4), (0.03, -0.42), (0.016, -0.36), (0.0, -0.41), (-0.02, -0.38), (-0.03, -0.43), (-0.052, -0.4)]), p2)
        for i, r in enumerate((0.022, 0.028, 0.02)):
            k.put(E((-0.012, 0.014, -0.004)[i], -0.52 - 0.026 * i, r), cream)
    elif nose == "bird":
        A = M([(0, -0.52), (0.05, -0.48), (0.055, -0.4), (0.1, -0.28), (0.07, -0.17), (0, -0.14), (-0.07, -0.17), (-0.1, -0.28), (-0.055, -0.4), (-0.05, -0.48)])
        k.put(A, p1)
        B = M([(0, -0.38), (0.07, -0.27), (0.045, -0.16), (0, -0.14), (-0.045, -0.16), (-0.07, -0.27)])
        k.put(B, cream)
        fill(B, "scales", p5, 0.03, 0.4)
        k.put(T([(-0.02, -0.455), (0.02, -0.455), (0, -0.405)]), p2)
    else:
        A = M([(-0.03, -0.52), (0.03, -0.52), (0.022, -0.45), (0.05, -0.38), (0.1, -0.27), (0.07, -0.17), (0, -0.155), (-0.07, -0.17), (-0.1, -0.27), (-0.05, -0.38), (-0.022, -0.45)])
        k.put(A, p3)
        fill(A, "stripes", dim(p3), 0.036, 0.4)
        k.put(E(0, -0.28, 0.04), cream)
        k.put(E(0, -0.28, 0.022), p1)

    def nostril(z):
        for r, c in ((0.04, cream), (0.03, p2), (0.02, p1), (0.011, ink)):
            k.put(E(0.062, -0.235, r, None, z), c)
    two(nostril)
    # ------------------------------------------------ eyes
    eye = rng.choice(["almond", "round", "sun"])

    def eyes(z):
        x, y = 0.158, -0.4
        if eye == "sun":
            k.put(T([((0.13 if i % 2 == 0 else 0.095) * math.cos(TAU * i / 28) + x, (0.13 if i % 2 == 0 else 0.095) * math.sin(TAU * i / 28) + y) for i in range(28)], z), p2)
        else:
            A = E(x, y, 0.108, 0.104, z)
            k.put(A, p4)
            fill(A, "dots", dim(p4), 0.017, 0.5)
            B = _clip(A, T([(-1, y), (1, y), (1, 1), (-1, 1)]), AND)
            k.put(B, p5)
            fill(B, "bars", dim(p5), 0.026, 0.35)
        if eye == "almond":
            Al = T(smooth([(x - 0.115, y + 0.004), (x, y - 0.066), (x + 0.115, y + 0.004)], False, 12) + smooth([(x + 0.115, y + 0.004), (x, y + 0.066), (x - 0.115, y + 0.004)], False, 12)[1:-1], z)
        else:
            Al = E(x, y, 0.08, None, z)
        k.put(Al, cream)
        for r, c in ((0.058, p1), (0.045, p2), (0.027, ink)):
            k.put(_clip(E(x, y, r, None, z), Al, AND), c)
        k.put(E(x - 0.012 * z, y - 0.012, 0.007, None, z), cream)
        if eye != "sun":
            for i in range(5):                                                # lashes
                a = -math.pi / 2 + (i - 2) * 0.33
                k.put(T([(x + 0.112 * math.cos(a) - 0.005, y + 0.108 * math.sin(a)), (x + 0.15 * math.cos(a), y + 0.146 * math.sin(a)), (x + 0.112 * math.cos(a) + 0.005, y + 0.108 * math.sin(a))], z), ink)
    two(eyes)
    # ------------------------------------------------ mouth: a flower, a fish, a boat or a sun
    mouth = rng.choice(["flower", "fish", "boat", "sun"])
    if mouth == "flower":
        k.put(pen(k, [(cx, wl - 0.1 * s), (cx, wl)], 0.007), p4)
        for q in (-1, 1):
            k.put(M([(0, -0.045), (0.05, -0.07), (0.1, -0.062), (0.05, -0.03)], q), p4)
        for a, w_, c in ((-0.75, 0.032, p3), (0.75, 0.032, p3), (-0.38, 0.036, p1), (0.38, 0.036, p1), (0, 0.04, p2)):
            k.put(T([(p, -0.085 + q) for p, q in _rot(smooth([(0, 0.03), (w_, -0.02), (0, -0.085), (-w_, -0.02)], True, 8), a)]), c)
    elif mouth == "fish":
        A = M([(-0.1, -0.08), (-0.04, -0.125), (0.05, -0.115), (0.09, -0.08), (0.05, -0.045), (-0.04, -0.035)])
        k.put(T([(0.075, -0.08), (0.135, -0.125), (0.12, -0.08), (0.135, -0.035)]), p2)
        k.put(A, p1)
        fill(A, "scales", dim(p1), 0.026, 0.4)
        k.put(E(-0.06, -0.09, 0.013), cream)
        k.put(E(-0.06, -0.09, 0.006), ink)
    elif mouth == "boat":
        A = T(smooth([(-0.12, -0.1), (-0.06, -0.075), (0, -0.07), (0.06, -0.075), (0.12, -0.1)], False, 10) + smooth([(0.12, -0.1), (0.07, -0.03), (0, -0.015), (-0.07, -0.03), (-0.12, -0.1)], False, 10)[1:-1])
        k.put(A, p1)
        fill(A, "bars", cream, 0.03, 0.4)
    else:
        A = T([(0.1 * math.cos(math.pi * i / 30), -0.035 - 0.085 * math.sin(math.pi * i / 30)) for i in range(31)])       # a small rising sun
        for i in range(9):
            a = math.pi * (i + 0.5) / 9
            k.put(T([(0.105 * math.cos(a - 0.1), -0.035 - 0.09 * math.sin(a - 0.1)), (0.142 * math.cos(a), -0.035 - 0.124 * math.sin(a)), (0.105 * math.cos(a + 0.1), -0.035 - 0.09 * math.sin(a + 0.1))]), p2)
        k.put(A, p1)
        fill(A, "stripes", cream, 0.026, 0.35)
    # ------------------------------------------------ flowers that look, mushrooms, birds
    def bloom(x, y, r, c, z, foot):
        k.put(k.poly([(cx + z * a * s, wl + b * s) for a, b in (lambda S: [(p - 0.005, q) for p, q in S] + [(p + 0.005, q) for p, q in reversed(S)])(smooth([(x, y), (x + 0.012, (y + foot[1]) / 2), foot], False, 8))]), sea if luminance(sea) > 0.03 else p4)
        n = 9
        for i in range(n):
            a = TAU * i / n
            k.put(T([(x + p, y + q) for p, q in _rot(smooth([(0, 0.0), (r * 0.5, -r * 0.24), (r, 0), (r * 0.5, r * 0.24)], True, 8), a)], z), c if i % 2 else mix(c, cream, 0.18))
        k.put(E(x, y, r * 0.52, None, z), ink if luminance(sky) > 0.1 else p4)
        k.put(T(smooth([(x - r * 0.5, y), (x, y - r * 0.3), (x + r * 0.5, y)], False, 8) + smooth([(x + r * 0.5, y), (x, y + r * 0.3), (x - r * 0.5, y)], False, 8)[1:-1], z), cream)
        k.put(E(x, y, r * 0.24, None, z), p5)
        k.put(E(x, y, r * 0.12, None, z), ink)

    def front(z):
        bloom(0.17, -0.15, 0.06, p3, z, (0.155, 0.0))
        bloom(0.36, -0.07, 0.055, p2, z, (0.33, 0.05))
        for x, y, h, c in ((0.1, 0.0, 0.055, p2), (0.225, 0.0, 0.05, p5)):    # bushes with dots
            A = _clip(E(x, y, h * 0.95, h * 1.1, z), T([(-1, -1), (1, -1), (1, 0.0), (-1, 0.0)]), AND)
            k.put(A, c)
            fill(A, "dots", dim(c), 0.016, 0.45)
        if bird == "sing":                                                    # a bird on every hill
            x, y = 0.3, -0.645
            k.put(M([(x + 0.03, y - 0.04), (x + 0.052, y), (x + 0.03, y + 0.045), (x, y + 0.03), (x + 0.004, y - 0.02)], z), sea if luminance(sky) > 0.1 else p3)
            k.put(E(x + 0.022, y - 0.05, 0.022, None, z), sea if luminance(sky) > 0.1 else p3)
            k.put(E(x + 0.022, y - 0.05, 0.012, None, z), cream)
            k.put(E(x + 0.022, y - 0.05, 0.006, None, z), ink)
            k.put(T([(x + 0.04, y - 0.06), (x + 0.085, y - 0.085), (x + 0.095, y - 0.05), (x + 0.042, y - 0.044)], z), p2)
        else:
            for i in range(3):                                                # drops
                x, y, r = 0.3 + 0.05 * i, -0.7 + 0.035 * (i % 2), 0.013
                k.put(M([(x, y - 2.2 * r), (x + r, y), (x, y + r), (x - r, y)], z, 8), (p1, p2, p3)[i])
    bird = rng.choice(["sing", "sing", "drops"])
    two(front)
    # ------------------------------------------------ the island and what the water makes of it
    k.put(T([(-9, 0.0), (9, 0.0), (9, 9), (-9, 9)]), sea)
    isl = T(smooth([(-0.42, 0.045), (-0.3, -0.025), (-0.12, -0.03), (0, -0.012), (0.12, -0.03), (0.3, -0.025), (0.42, 0.045)], False, 12) + [(0.42, 0.05), (-0.42, 0.05)])
    k.put(isl, p1)
    fill(isl, "scales", dim(p1), 0.036, 0.4)
    low = (Y - wl) / s + 0.05
    wave = lambda x, ph, amp=0.022: [(x + amp * math.sin(ph + (y * 34)), 0.05 + y) for y in [low * i / 60 for i in range(61)]]
    A = T(wave(-0.1, 0) + [(-a, b) for a, b in reversed(wave(-0.1, 0))])
    k.put(A, p3)

    def refl(z):
        a, b = wave(0.18, 1.0), wave(0.28, 1.0)
        k.put(T(a + b[::-1], z), p4)
        a, b = wave(0.34, 2.0, 0.016), wave(0.4, 2.0, 0.016)
        k.put(T(a + b[::-1], z), p2)
        for i in range(4 if X > 1.2 or Y > 1.3 else 1):
            y = 0.075 + 0.055 * i
            for q in range(3):
                x = 0.5 + 0.16 * q + 0.05 * (i % 2)
                k.put(T(smooth([(x, y), (x + 0.05, y - 0.008), (x + 0.1, y), (x + 0.05, y + 0.008)], True, 6), z), mix(sea, cream, 0.3))
    k.put(_clip(A, T([(-0.04 + 0.02 * math.sin(i), 0.05 + low * i / 30) for i in range(31)] + [(0.04 - 0.02 * math.sin(i), 0.05 + low * i / 30) for i in range(30, -1, -1)]), AND), p2)
    two(refl)
    k.put(T([(-0.42, 0.045), (0.42, 0.045), (0.42, 0.056), (-0.42, 0.056)]), mix(p1, ink, 0.35))
    seal(doc, W, H)
    title = "Psychedelic Face Made Of Trees, Flowers And Hills On An Island, Mirrored Surreal Folk Art Landscape Poster"
    return doc, _out("dream_totem", "Surreal Landscape Face", title, ["Psychedelic Landscape Face", "Surreal Folk Art Poster", "Hidden Face Illustration"], "Hills, trunks, flowers and birds stand so that a face looks out of the island.",
                     ["psychedelic", "surreal", "face", "landscape", "folk art", "symmetry", "eyes", "flowers", "island", "totem", "1960s", "decorative", "mirror", nose], [p1, p2, p3, sea], sky)


# ---------------------------------------------------------------- rainbow hair
#        page, skin, lips and nails, glasses, hair (5), sleeves (2)
FRO = [("#F5AFCD", "#FFF1F0", "#E01E3C", "#1D4FA0", ["#1D4FA0", "#1F8F4A", "#F6C81E", "#F27A1E", "#E0262E"], ("#E0262E", "#F6C81E")), ("#F9D24A", "#8A4A32", "#D81E5A", "#FFFFFF", ["#7A2FA0", "#E0307A", "#FF7A3A", "#FFFFFF", "#1FA0A8"], ("#1FA0A8", "#FFFFFF")), ("#7FD0D8", "#F6C6A4", "#D8262E", "#1B1B3A", ["#1B1B3A", "#D8262E", "#F28A2A", "#F9D24A", "#FFFFFF"], ("#1B1B3A", "#FFFFFF")), ("#1F2A5E", "#C88A5E", "#FF4F7A", "#FFD23F", ["#FF4F7A", "#FF9A3A", "#FFD23F", "#4FD0A0", "#4FA8FF"], ("#FF4F7A", "#FFD23F")),
       ("#F2643D", "#FFE8DA", "#7A1E4A", "#123A4E", ["#123A4E", "#1F8A94", "#F9E2B0", "#F9B53A", "#7A1E4A"], ("#F9B53A", "#123A4E")), ("#C9B4F2", "#5E3324", "#FF5F7A", "#FFE04A", ["#3F2F8E", "#7A5AE0", "#FF7AB0", "#FFB04A", "#FFE04A"], ("#3F2F8E", "#FF7AB0"))]


def rainbow_bands(rng, W, H, pal=None):
    bg, skin, red, frame, hair, (s1, s2) = _colors(rng, FRO)
    doc, k, X, Y, m = _start(W, H, bg, mix(bg, "#000000", 0.7))
    fix, fill = _paint(k)
    ink = "#1A1420"
    cx = X / 2
    s = 1.0 if Y < 1.3 else min(1.2, X * 1.16)
    oy = (0.5 if Y < 1.3 else Y * 0.52)
    T = lambda pts, z=1: k.poly([(cx + z * a * s, oy + b * s) for a, b in pts])
    M = lambda pts, z=1, n=12: T(smooth(pts, True, n), z)
    E = lambda a, b, r, r2=None, z=1, t=0.0: T([(a + p, b + q) for p, q in _rot([(r * math.cos(TAU * i / 90), (r2 or r) * math.sin(TAU * i / 90)) for i in range(90)], t)], z)
    dk = mix(skin, red, 0.32) if luminance(skin) > 0.3 else mix(skin, "#000000", 0.25)
    kind = rng.choice(["arch", "scallop", "rays", "waves", "puffs", "swirl"])
    who = rng.choice(["person", "person", "clown", "person"]) if luminance(skin) > 0.6 else "person"
    eyes = rng.choice(["open", "open", "lash", "shade"]) if luminance(skin) > 0.6 else rng.choice(["lash", "shade"])
    n = len(hair)
    # ------------------------------------------------ large quiet shapes behind
    if rng.random() < 0.6:
        c = mix(bg, WHITE if luminance(bg) > 0.15 else s1, 0.16)
        back = rng.choice(["sun", "dots", "bars"])
        if back == "sun":
            for i in range(24):
                a = TAU * i / 24
                k.put(k.poly([(cx, oy - 0.05 * s), (cx + 3 * math.cos(a), oy - 0.05 * s + 3 * math.sin(a)), (cx + 3 * math.cos(a + TAU / 48), oy - 0.05 * s + 3 * math.sin(a + TAU / 48))]), c)
        elif back == "dots":
            for i in range(int(X / 0.09) + 2):
                for j in range(int(Y / 0.078) + 2):
                    k.put(k.ell((i + 0.5 * (j % 2)) * 0.09, j * 0.078, 0.017), c)
        else:
            for i in range(int(X / 0.1) + 1):
                k.put(k.poly([(i * 0.1, -0.1), (i * 0.1 + 0.05, -0.1), (i * 0.1 + 0.05, Y + 0.1), (i * 0.1, Y + 0.1)]), c)
    # ------------------------------------------------ the hair
    hy = -0.03                                                                # where it ends
    cut = T([(-2, -2), (2, -2), (2, hy), (-2, hy)])
    R0, step = 0.42, 0.058
    if kind == "arch":
        for i, c in enumerate(hair):
            k.put(_clip(E(0, hy, R0 - step * i), cut, AND), c)
    elif kind == "scallop":                                                   # the edge of every band is a row of rounds
        for i, c in enumerate(hair):
            r = R0 - step * i
            q = max(5, 11 - i)
            Z = E(0, hy, r - 0.014)
            for j in range(q + 1):
                a = math.pi * j / q
                Z += E((r - 0.026) * math.cos(a), hy - (r - 0.026) * math.sin(a), 0.052)
            k.put(_clip(fix(Z), T([(-2, -2), (2, -2), (2, hy + 0.045), (-2, hy + 0.045)]), AND), c)
    elif kind == "rays":
        q = 15
        for i, c in enumerate(hair):
            r = R0 + 0.03 - step * 1.0 * i
            for j in range(q):
                a0, a1 = math.pi * j / q, math.pi * (j + 1) / q
                k.put(T([(0, hy)] + [(r * (1 + 0.05 * math.sin(math.pi * e / 8)) * math.cos(a0 + (a1 - a0) * e / 8), hy - r * (1 + 0.05 * math.sin(math.pi * e / 8)) * math.sin(a0 + (a1 - a0) * e / 8)) for e in range(9)]), hair[(i + j) % n])
    elif kind == "waves":
        for i, c in enumerate(hair):
            r = R0 + 0.01 - step * i
            k.put(T([((r + 0.02 * math.sin(e * TAU / 9 + 1.7 * i)) * math.cos(math.pi * e / 90), hy + 0.06 - (r + 0.02 * math.sin(e * TAU / 9 + 1.7 * i)) * 1.08 * math.sin(math.pi * e / 90)) for e in range(91)]), c)
    elif kind == "puffs":
        for i, c in enumerate(hair):
            r = R0 - 0.02 - step * 1.02 * i
            q = 9 if i < 2 else 7
            for j in range(q + 1):
                a = -0.12 + (math.pi + 0.24) * j / q
                k.put(E(r * 0.9 * math.cos(a), hy - 0.02 - r * 0.92 * math.sin(a), 0.082), mix(c, WHITE, 0.0 if j % 2 else 0.12))
            k.put(_clip(E(0, hy - 0.02, r * 0.95), cut, AND), c)
        k.put(E(0, -0.12, 0.17), hair[-1])
    else:                                                                     # two great rolls that curl outwards
        for z in (-1, 1):
            for i, c in enumerate(hair):
                k.put(E(0.215, -0.12, 0.215 - 0.04 * i, None, z), c)
        for i, c in enumerate(hair):
            k.put(_clip(E(0, -0.1, R0 * 0.72 - 0.05 * i, R0 * 0.88 - 0.055 * i), T([(-2, -2), (2, -2), (2, -0.09), (-2, -0.09)]), AND), c)
    in_ = hair[-1]
    # ------------------------------------------------ body and sleeves
    pt = rng.choice(["check", "stripes", "dots", "zig", "check"])
    pose = rng.choice(["cheeks", "cheeks", "sweet", "wave"])
    neck = T([(-0.045, 0.12), (0.045, 0.12), (0.05, 0.27), (0.0, 0.3), (-0.05, 0.27)])
    top = M([(-0.1, 0.265), (0, 0.29), (0.1, 0.265), (0.25, 0.32), (0.3, 0.62), (0.2, 1.4), (-0.2, 1.4), (-0.3, 0.62), (-0.25, 0.32)])
    k.put(top, s1)
    fill(top, pt, s2, 0.052, 0.5)
    k.put(neck, dk)
    for z in (-1, 1):                                                         # collar
        k.put(M([(0.0, 0.3), (0.06, 0.245), (0.12, 0.27), (0.1, 0.34), (0.05, 0.35)], z, 8), WHITE if WHITE not in (s1, bg) else frame)
    # ------------------------------------------------ head
    for z in (-1, 1):
        k.put(E(0.128, 0.0, 0.022, 0.034, z), dk)
        k.put(E(0.138, 0.055, 0.02, None, z), hair[2] if hair[2] != bg else red)
    head = M([(0, -0.17), (0.09, -0.15), (0.125, -0.06), (0.12, 0.04), (0.075, 0.14), (0.0, 0.18), (-0.075, 0.14), (-0.12, 0.04), (-0.125, -0.06), (-0.09, -0.15)])
    k.put(head, skin)
    fr = rng.choice(["straight", "curved", "part"])                           # the front of the hair
    if fr == "straight":
        F = T([(-0.14, -0.2), (0.14, -0.2), (0.135, -0.075), (-0.135, -0.075)])
    elif fr == "curved":
        F = T([(-0.14, -0.2), (0.14, -0.2), (0.135, -0.05)] + smooth([(0.135, -0.05), (0.06, -0.09), (0, -0.098), (-0.06, -0.09), (-0.135, -0.05)], False, 8))
    else:
        F = T([(-0.14, -0.2), (0.14, -0.2), (0.137, -0.03)] + smooth([(0.137, -0.03), (0.1, -0.09), (0.0, -0.15), (-0.1, -0.09), (-0.137, -0.03)], False, 8))
    k.put(_clip(F, _off(head, 0.006 * k.U, pc.JT_ROUND), AND), in_)
    # glasses
    gl = rng.choice(["round", "round", "heart", "star", "cat"])
    ey = -0.005
    for z in (-1, 1):
        c = (0.06, ey)
        S = {"round": lambda r: E(*c, r, None, z), "heart": lambda r: T([(c[0] + r * 0.068 * 16 * math.sin(t) ** 3, c[1] - r * 0.072 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 60 for i in range(60))], z), "star": lambda r: T([(c[0] + (1.35 if i % 2 == 0 else 0.72) * r * math.sin(TAU * i / 10), c[1] - (1.35 if i % 2 == 0 else 0.72) * r * math.cos(TAU * i / 10)) for i in range(10)], z), "cat": lambda r: M([(c[0] - r, c[1] - 0.1 * r), (c[0] + 0.2 * r, c[1] - 0.75 * r), (c[0] + 1.45 * r, c[1] - 1.0 * r), (c[0] + 1.1 * r, c[1] + 0.3 * r), (c[0] + 0.1 * r, c[1] + 0.8 * r), (c[0] - 0.8 * r, c[1] + 0.5 * r)], z)}[gl]
        k.put(S(0.056), frame)
        lens = S(0.036)
        glass = WHITE if frame != WHITE else mix(bg, ink, 0.6)
        if eyes == "shade":                                                   # tinted glasses with a gleam
            k.put(lens, hair[0] if hair[0] != frame else hair[1])
            k.put(_clip(lens, T([(0.03, 0.06), (0.062, -0.07), (0.078, -0.07), (0.046, 0.06)], z), AND), WHITE)
        elif eyes == "lash":                                                  # closed, with lashes
            tint = mix(skin, WHITE, 0.16)
            k.put(lens, tint)
            dk_ = ink if luminance(skin) > 0.12 else "#120A08"
            L_ = [(0.034 + 0.052 * i / 14, ey - 0.004 + 0.015 * math.sin(math.pi * i / 14)) for i in range(15)]
            k.put(_clip(pen(k, [(cx + z * a * s, oy + b * s) for a, b in L_], 0.0065 * s), S(0.04), AND), dk_)
            for i in (4, 7, 10, 13):
                a, b = L_[i]
                k.put(pen(k, [(cx + z * a * s, oy + b * s), (cx + z * (a + 0.004 * (i - 6) * 0.5) * s, oy + (b + 0.012) * s)], 0.004 * s), dk_)
        else:
            k.put(lens, glass)
            k.put(_clip(E(0.06, ey + 0.004, 0.022, None, z), lens, AND), ink if frame != WHITE else WHITE)
            k.put(E(0.052, ey - 0.005, 0.006, None, z), WHITE if frame != WHITE else ink)
    k.put(T([(-0.012, ey - 0.008), (0.012, ey - 0.008), (0.012, ey + 0.008), (-0.012, ey + 0.008)]), frame)
    # nose, cheeks, mouth
    if who == "clown":
        k.put(E(0, 0.055, 0.03), red)
        k.put(E(-0.009, 0.046, 0.008), WHITE)
        k.put(M([(-0.08, 0.085), (-0.03, 0.098), (0.03, 0.098), (0.08, 0.085), (0.045, 0.14), (0, 0.152), (-0.045, 0.14)]), WHITE if luminance(skin) < 0.7 else mix(skin, red, 0.25))
        k.put(M([(-0.058, 0.1), (0, 0.112), (0.058, 0.1), (0.03, 0.133), (0, 0.14), (-0.03, 0.133)]), red)
    else:
        k.put(T(smooth([(-0.004, 0.02), (-0.016, 0.058), (0.006, 0.063)], False, 8) + smooth([(0.006, 0.063), (-0.01, 0.054), (0.0, 0.02)], False, 8)), dk)
        lip = rng.choice(["smile", "kiss", "open"])
        if lip == "smile":
            k.put(M([(-0.045, 0.094), (-0.016, 0.09), (0, 0.094), (0.016, 0.09), (0.045, 0.094), (0.02, 0.122), (0, 0.127), (-0.02, 0.122)]), red)
            k.put(T(smooth([(-0.04, 0.097), (0, 0.104), (0.04, 0.097)], False, 8) + smooth([(0.04, 0.097), (0, 0.108), (-0.04, 0.097)], False, 8)[1:-1]), mix(red, ink, 0.4))
        elif lip == "kiss":
            for z in (-1, 1):
                k.put(M([(0, 0.092), (0.012, 0.08), (0.028, 0.09), (0.014, 0.112), (0, 0.122)], z, 8), red)
        else:
            k.put(M([(-0.04, 0.092), (0, 0.088), (0.04, 0.092), (0.022, 0.13), (0, 0.137), (-0.022, 0.13)]), red)
            k.put(M([(-0.03, 0.098), (0, 0.095), (0.03, 0.098), (0, 0.108)], 1, 8), WHITE)
    for z in (-1, 1):
        k.put(E(0.082, 0.07, 0.018, 0.014, z), mix(skin, red, 0.4))
    # ------------------------------------------------ arms, hands and nails

    def limb(L, w0, w1, z):
        S = smooth(L, False, 14)
        U, D = [], []
        for i, (a, b) in enumerate(S):
            p, q = S[max(0, i - 1)], S[min(len(S) - 1, i + 1)]
            d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
            w = w0 + (w1 - w0) * i / (len(S) - 1)
            U.append((a + (q[1] - p[1]) / d * w / 2, b - (q[0] - p[0]) / d * w / 2))
            D.append((a - (q[1] - p[1]) / d * w / 2, b + (q[0] - p[0]) / d * w / 2))
        return T(U + D[::-1], z)

    def sleeve(A, z):
        k.put(_off(A, 0.004 * k.U, pc.JT_ROUND), mix(s1, ink, 0.45))
        k.put(A, s1)
        fill(A, pt, s2, 0.052, 0.5, 0.0)

    def hand(x, y, t, z, spread=0.16):
        """Four fingers, a thumb and nails; the wrist at (x, y), fingers along the angle t."""
        Q = lambda pts: T([(x + a, y + b) for a, b in _rot(pts, t)], z)
        for i in range(4):
            a = (i - 1.5) * spread
            L = (0.082, 0.094, 0.09, 0.076)[i]
            c = (0.052 + 0.0, (i - 1.5) * 0.0165)
            tip = (c[0] + L * math.cos(a), c[1] + L * math.sin(a))
            B = Q([(c[0] + p, c[1] + q) for p, q in _rot([(0, -0.0088), (L, -0.0078), (L + 0.005, 0), (L, 0.0078), (0, 0.0088)], a)]) + E(0, 0, 0.0001) * 0
            ring = Q([(tip[0] + 0.0082 * math.cos(TAU * j / 16), tip[1] + 0.0082 * math.sin(TAU * j / 16)) for j in range(16)])
            k.put(_off(fix(B + ring), 0.0016 * k.U, pc.JT_ROUND), dk)
            k.put(fix(B + ring), skin)
            k.put(Q([(tip[0] + p, tip[1] + q) for p, q in _rot([(-0.007 + 0.0115 * math.cos(TAU * j / 16) + 0.004, 0.0062 * math.sin(TAU * j / 16)) for j in range(16)], a)]), red)
        k.put(Q(smooth([(-0.02, -0.026), (0.03, -0.034), (0.066, -0.03), (0.07, 0.0), (0.066, 0.03), (0.03, 0.034), (-0.02, 0.026)], True, 8)), skin)
        k.put(Q(smooth([(0.0, -0.022), (0.03, -0.05), (0.066, -0.06), (0.07, -0.05), (0.045, -0.032), (0.03, -0.012)], True, 8)), skin)
    ledge = (Y - oy) / s > 0.72                                               # tall pages: the elbows rest on a table
    if pose == "cheeks":
        for z in (-1, 1):
            sleeve(M([(0.17, 0.35), (0.25, 0.27), (0.36, 0.29), (0.4, 0.4), (0.36, 0.6), (0.24, 0.72), (0.14, 0.62), (0.13, 0.45)], z), z)
            k.put(limb([(0.14, 0.62), (0.105, 0.42), (0.118, 0.2)], 0.075, 0.052, z), skin)
            hand(0.118, 0.215, -math.pi / 2 + 0.22, z)
    else:
        z = rng.choice([-1, 1])
        sleeve(M([(0.16, 0.34), (0.25, 0.29), (0.34, 0.36), (0.36, 0.56), (0.28, 0.76), (0.17, 0.72)], -z), -z)
        sleeve(M([(0.16, 0.34), (0.25, 0.28), (0.37, 0.33), (0.4, 0.46), (0.34, 0.6), (0.22, 0.6), (0.15, 0.48)], z), z)
        k.put(limb([(0.3, 0.5), (0.3, 0.34), (0.26, 0.2)] if pose == "sweet" else [(0.3, 0.5), (0.335, 0.32), (0.32, 0.18)], 0.075, 0.05, z), skin)
        if pose == "wave":
            hand(0.32, 0.19, -math.pi / 2 - 0.1, z, 0.24)
        else:                                                                 # a lolly
            k.put(T([(0.244, -0.02), (0.254, -0.02), (0.262, 0.27), (0.252, 0.27)], z), WHITE if bg != WHITE else ink)
            for i, r in enumerate((0.085, 0.066, 0.048, 0.03, 0.013)):
                k.put(E(0.248, -0.09, r, None, z), (red, WHITE, hair[1], WHITE, red)[i])
            k.put(E(0.262, 0.185, 0.034, 0.03, z), skin)
            for i in range(4):
                B = E(0.248, 0.155 + 0.0185 * i, 0.031, 0.0098, z, 0.1)
                k.put(_off(B, 0.0014 * k.U, pc.JT_ROUND), dk)
                k.put(B, skin)
    if ledge:
        tb = T([(-3, 0.635), (3, 0.635), (3, 3), (-3, 3)])
        k.put(tb, hair[0] if hair[0] != s1 else hair[1])
        fill(T([(-X, 0.665), (X, 0.665), (X, (Y - oy) / s + 0.1), (-X, (Y - oy) / s + 0.1)]), rng.choice(["scales", "check", "dots", "zig"]), mix(hair[0] if hair[0] != s1 else hair[1], WHITE, 0.2), 0.07, 0.42)
        k.put(T([(-3, 0.635), (3, 0.635), (3, 0.65), (-3, 0.65)]), hair[2] if hair[2] != bg else hair[3])
    seal(doc, W, H)
    nm = {"person": "Woman", "clown": "Clown"}[who]
    title = "%s With Huge Rainbow Hair, %s Glasses And Patterned Sleeves, Bold Flat Pop Art Portrait" % (nm, {"round": "Round", "heart": "Heart", "star": "Star", "cat": "Cat Eye"}[gl])
    return doc, _out("rainbow_bands", "Rainbow Hair Portrait", title, ["Rainbow Hair Pop Portrait", "Bold Flat %s Illustration" % nm, "Colorful Retro Portrait"], "Bands of color arch over a face with big glasses, red lips and loud sleeves.",
                     ["rainbow", "hair", "portrait", nm.lower(), "pop art", "flat design", "glasses", "retro", "1970s", "colorful", "fashion", "bold", "poster"], [*hair[:3], s1], bg)


STYLES = {"dream_totem": "Landscape that is a face (mirrored)", "rainbow_bands": "Portraits with rainbow hair"}
GENERATORS = {k: globals()[k] for k in STYLES}
