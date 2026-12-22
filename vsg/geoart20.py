"""Clowns in different prints (own designs). One clown is put together from many kinds of hair, hats, eyes, mouths and
collars; the styles differ in how it is printed:
  clown_pop    - bold poster with outlines before rays, stripes or a checkerboard
  clown_cmyk   - separated into cyan, magenta, yellow and black plates that are slightly off
  clown_dither - a few colours, shaded with square pixels
  clown_tiles  - a wall of flat clowns, every one different
  clown_repeat - one clown several times, every print in other colours
  clown_melt   - the paint runs down in long drips
  clown_hatch  - drawn with lines like an engraving, in two or three inks
  clown_slices - cut into strips that have slipped sideways"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _out, _page, _rot
from .geoart12 import Kit
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart17 import _pixels
from .geoart19 import _union
from .geoart3 import _rect
from .geoart5 import _off
from .overprint import SC
from .overprint import _union as _merge                                       # keeps holes open

#        ground, second ground, line, face, red, hair, hat, accent, accent 2
POP = [("#FFC933", "#FF8A1F", "#17132B", "#FFF8EC", "#E8263C", "#1FA8E0", "#7A2FE0", "#2FC48D", "#FF6FB5"), ("#1E63E9", "#0E3FB0", "#0C1230", "#FFFFFF", "#FF3B30", "#FF8A1F", "#FFD400", "#FF6FB5", "#22C7A9"), ("#FF6FAE", "#FFB3D2", "#2A0B2E", "#FFF9F2", "#E3122F", "#19B5A5", "#3B2FCB", "#FFD84D", "#FF8A3D"),
       ("#12B39B", "#0C8F88", "#0B2430", "#FFFDF4", "#F23B2F", "#FFCB2E", "#F2499A", "#5B3FE0", "#FFFFFF"), ("#F4EBDD", "#E6D3B8", "#1A1720", "#FFFFFF", "#D9262B", "#E86A17", "#1D3C8F", "#F2B705", "#2E8B6F"), ("#1B1533", "#2E2357", "#0A0718", "#FFF4E3", "#FF3355", "#9BE12B", "#FF9F1C", "#29D3E8", "#FF5FC4")]


def _spec(rng):
    """The parts of one clown."""
    return {"hair": rng.choice(["puffs", "puffs", "curls", "spikes", "afro", "afro", "flame", "long", "balls"]), "hat": rng.choice(["none", "cone", "cone", "bowler", "top", "flower", "none", "crown", "propeller"]),
            "eyes": rng.choice(["star", "diamond", "long", "round", "drop", "cross", "arc", "swirl", "tears"]), "mouth": rng.choice(["grin", "grin", "laugh", "band", "small"]), "collar": rng.choice(["ruff", "ruff", "bow", "both", "zigzag"]),
            "cheek": rng.choice(["disc", "heart", "none", "spiral", "star"]), "nose": rng.uniform(0.17, 0.27), "tilt": rng.choice([0, 0, -0.08, 0.08]), "wide": rng.uniform(0.76, 0.92), "side": rng.choice([1, -1]), "brow": rng.choice(["arc", "line", "none"]), "wink": rng.random() < 0.12, "swap": rng.random() < 0.5, "jaw": rng.choice([0.0, 0.05, 0.05, 0.16, -0.1]), "long": rng.uniform(0.94, 1.08), "pie": rng.random() < 0.25}


def _star(x, y, r, n=5, q=0.45, a=0.0):
    return [(x + (r if i % 2 == 0 else r * q) * math.sin(a + i * math.pi / n), y - (r if i % 2 == 0 else r * q) * math.cos(a + i * math.pi / n)) for i in range(2 * n)]


def _clown(k, S, x, y, s, col, put):
    """Draw a clown whose face is about s high round (x, y). put(region, colour, line=True) prints one part; col: the colours by name."""
    a = S["tilt"]
    F = lambda pts: k.poly(_rot([(x + u * s, y + v * s) for u, v in pts], a, x, y))
    E = lambda u, v, r, r2=None, rot=0.0, n=72: F(_rot([(u + r * math.cos(TAU * i / n), v + (r2 or r) * math.sin(TAU * i / n)) for i in range(n)], rot, u, v))
    P = lambda pts, w, c=False: pen(k, _rot([(x + u * s, y + v * s) for u, v in (smooth(pts, c, 5) if len(pts) > 8 else pts)], a, x, y), w * s, c)
    w = S["wide"] * 0.5
    hair, hat, red, face, ink, a1, a2 = (col[q] for q in ("hair", "hat", "red", "face", "ink", "a1", "a2"))
    # ---------------- collar, behind and below the face
    if S["collar"] in ("ruff", "both"):
        for ring, (r0, yy, n) in enumerate(((0.78, 0.66, 13), (0.6, 0.62, 11))):
            for i in range(n):
                t = math.pi * (0.04 + 0.92 * i / (n - 1))
                u, v = r0 * math.cos(t), yy + r0 * 0.34 * math.sin(t)
                q = math.atan2(math.sin(t) * 0.5, math.cos(t))
                R = 0.17 if ring == 0 else 0.13
                put(F([(u * 0.45, yy - 0.12), (u + R * math.cos(q + 1.35), v + R * math.sin(q + 1.35))] + [(u + R * math.cos(q + 1.35 - 2.7 * j / 40), v + R * math.sin(q + 1.35 - 2.7 * j / 40)) for j in range(41)]), (a1, WHITE, hat, WHITE)[(i + ring) % 2 + (2 if ring else 0)], True if ring == 0 and i % 3 == 1 else "keep")      # only some folds melt
    elif S["collar"] == "zigzag":
        n = 9
        put(F([(-0.3, 0.4)] + [(-0.8 + 1.6 * i / (2 * n), 0.62 + (0.34 if i % 2 else 0.12) + 0.12 * math.sin(math.pi * i / (2 * n))) for i in range(2 * n + 1)] + [(0.3, 0.4)]), a1)
        put(F([(-0.3, 0.4)] + [(-0.6 + 1.2 * i / (2 * n), 0.52 + (0.24 if i % 2 else 0.08) + 0.12 * math.sin(math.pi * i / (2 * n))) for i in range(2 * n + 1)] + [(0.3, 0.4)]), WHITE)
        for i in range(n):
            put(E(-0.8 + 1.6 * (2 * i + 1) / (2 * n), 0.98 + 0.12 * math.sin(math.pi * (2 * i + 1) / (2 * n)), 0.045), hat)
    # ---------------- hair
    H = S["hair"]
    if H in ("puffs", "afro"):
        L = [(0.52, -0.2, 0.25), (0.68, 0.06, 0.24), (0.5, 0.22, 0.2), (0.76, -0.24, 0.19), (0.56, -0.42, 0.2)] if H == "puffs" else [(0.62 * math.cos(t), -0.2 - 0.5 * math.sin(t), 0.23) for t in (math.pi / 2 * i / 5 for i in range(6))] + [(0.62, 0.05, 0.2)]
        for z in (-1, 1):
            R = []
            for u, v, r in L:
                R += E(z * (w + u - 0.42 if H == "puffs" else u), v, r)
            put(_union(R), hair)
            for u, v, r in L[:4]:
                uu = z * (w + u - 0.42 if H == "puffs" else u)
                put(P([(uu + r * 0.55 * math.cos(t), v + r * 0.55 * math.sin(t)) for t in (0.6 + 3.2 * i / 14 for i in range(15))], 0.026), ink, False)
    elif H == "curls":
        for z in (-1, 1):
            for j, (u, v, r) in enumerate(((0.16, -0.42, 0.17), (0.28, -0.14, 0.2), (0.24, 0.16, 0.18), (0.52, -0.3, 0.15), (0.56, 0.02, 0.16))):
                put(E(z * (w + u), v, r), hair if j % 2 == 0 else a2)
                put(P([(z * (w + u) + r * (0.78 - 0.045 * i) * math.cos(z * (0.42 * i) + 1), v + r * (0.78 - 0.045 * i) * math.sin(z * (0.42 * i) + 1)) for i in range(16)], 0.024), ink, False)
    elif H in ("spikes", "flame"):
        for z in (-1, 1):
            n = 6
            for j in range(n):
                t = -1.25 + 1.9 * j / (n - 1)
                L = 0.52 if H == "spikes" else 0.62
                b = 0.17
                u, v = z * w * 0.8 * math.cos(t), 0.55 * math.sin(t)
                e = (u + z * L * math.cos(t), v + L * math.sin(t) - (0.1 if H == "flame" else 0))
                nx, ny = -math.sin(t) * b, math.cos(t) * b
                if H == "spikes":
                    pts = [(u + nx * z, v + ny), e, (u - nx * z, v - ny)]
                else:                                                         # locks that swing upwards like flames
                    A_, B_, gx, gy, t_ = [], [], u, v, t
                    for i in range(25):
                        c_ = 0.125 * (1 - i / 24) ** 0.75
                        A_.append((gx - math.sin(t_) * c_ * z, gy + math.cos(t_) * c_))
                        B_.append((gx + math.sin(t_) * c_ * z, gy - math.cos(t_) * c_))
                        gx, gy = gx + z * L / 24 * 1.12 * math.cos(t_), gy + L / 24 * 1.12 * math.sin(t_)
                        t_ -= 0.062
                    pts = A_ + B_[::-1]
                put(F(pts), hair if j % 2 == 0 else a2)
    elif H == "long":
        for z in (-1, 1):
            for j in range(4):
                u0 = z * (w * 0.55 + 0.1 * j)
                L = [(u0 + z * (0.035 * math.sin(v * 9 + j * 1.1) + 0.1 * v), -0.5 + 0.16 * j * 0.6 + v * (1.35 - 0.1 * j)) for v in (i / 24 for i in range(25))]
                put(_union(P(L, 0.15)), hair if j % 2 == 0 else a2)
    elif H == "balls":
        for z in (-1, 1):
            put(E(z * (w + 0.2), -0.12, 0.29), hair)
            put(E(z * (w + 0.2) - 0.09, -0.23, 0.07, 0.05, -0.6), WHITE, False)
    else:
        for z in (-1, 1):
            for j in range(3):
                t = -0.75 + 0.62 * j
                put(F(smooth([(z * w * 0.7, 0.4 * t), (z * (w + 0.26), 0.4 * t - 0.2 + 0.06 * j), (z * (w + 0.5), 0.55 * t - 0.12), (z * (w + 0.3), 0.55 * t + 0.1)], True, 10)), hair)
    # ---------------- ears and face
    for z in (-1, 1):
        put(E(z * w, 0.02, 0.09, 0.13), mix(face, red, 0.18))
    head = F([(w * math.cos(t) * (1 + S["jaw"] * math.sin(t)), 0.62 * math.sin(t) if math.sin(t) > 0 else 0.6 * math.sin(t)) for t in (TAU * i / 120 for i in range(120))])
    put(head, face)
    # ---------------- hat
    q = S["side"]
    hx = 0.0 if S["hat"] in ("cone",) else 0.13 * q
    G = lambda pts: F(_rot(pts, 0.16 * q, 0, -0.45))
    if S["hat"] == "cone":
        C = G([(-0.27, -0.52), (0.0, -1.14), (0.27, -0.52), (0.14, -0.475), (0.0, -0.46), (-0.14, -0.475)])
        put(C, hat)
        for j in range(3):
            v = -0.62 - j * 0.17
            B = _clip(G([(-0.4, v), (0.4, v - 0.12), (0.4, v - 0.05), (-0.4, v + 0.07)]), _off(C, -0.012 * s * k.U), AND)
            if B:
                put(B, a1 if S["swap"] else WHITE, False)
        put(G(_star(0, -1.15, 0.13)) if S["swap"] else G([(0.11 * math.cos(t), -1.15 + 0.11 * math.sin(t)) for t in (TAU * i / 40 for i in range(40))]), a2)
    elif S["hat"] in ("bowler", "top"):
        if S["hat"] == "bowler":
            put(G([(0.27 * math.cos(math.pi + math.pi * i / 40), -0.6 + 0.32 * math.sin(math.pi + math.pi * i / 40)) for i in range(41)]), hat)
        else:
            put(G([(-0.21, -0.6), (-0.26, -1.05), (0.26, -1.05), (0.21, -0.6)]), hat)
        put(G([(-0.262, -0.6), (-0.255, -0.7), (0.255, -0.7), (0.262, -0.6)]), a1)
        put(G([(0.42 * math.cos(t), -0.585 + 0.06 * math.sin(t)) for t in (TAU * i / 60 for i in range(60))]), hat)
        fx, fy = 0.17 * q, -0.72
        put(G([(fx, fy), (fx + 0.1 * q, fy - 0.3)]) if False else [], a2) if False else None
        put(P(_rot([(fx, fy), (fx + 0.05 * q, fy - 0.24)], 0.16 * q, 0, -0.45), 0.022), "#2FA85A", False)
        for j in range(5):
            t = TAU * j / 5
            put(G([(fx + 0.05 * q + 0.06 * math.cos(t) + 0.05 * math.cos(b), fy - 0.3 + 0.06 * math.sin(t) + 0.05 * math.sin(b)) for b in (TAU * i / 20 for i in range(20))]), a2)
        put(G([(fx + 0.05 * q + 0.04 * math.cos(b), fy - 0.3 + 0.04 * math.sin(b)) for b in (TAU * i / 20 for i in range(20))]), a1)
    elif S["hat"] == "crown":
        put(G([(-0.3, -0.5), (-0.36, -0.84), (-0.19, -0.68), (-0.12, -0.96), (0.0, -0.72), (0.12, -0.96), (0.19, -0.68), (0.36, -0.84), (0.3, -0.5)]), "#FFCF33")
        for u, v in ((-0.36, -0.86), (-0.12, -0.98), (0.12, -0.98), (0.36, -0.86)):
            put(G([(u + 0.035 * math.cos(b), v + 0.035 * math.sin(b)) for b in (TAU * i / 24 for i in range(24))]), a1)
        for j in (-1, 0, 1):
            put(G([(j * 0.16 + 0.03 * math.cos(b), -0.58 + 0.03 * math.sin(b)) for b in (TAU * i / 24 for i in range(24))]), a2)
    elif S["hat"] == "propeller":
        for j in range(4):
            t0, t1 = math.pi + math.pi * j / 4, math.pi + math.pi * (j + 1) / 4
            put(G([(0, -0.5)] + [(0.33 * math.cos(t0 + (t1 - t0) * i / 12), -0.5 + 0.34 * math.sin(t0 + (t1 - t0) * i / 12)) for i in range(13)]), (hat, a1, a2, hat)[j])
        put(P(_rot([(0, -0.84), (0, -0.94)], 0.16 * q, 0, -0.45), 0.03), ink, False)
        for z in (-1, 1):
            put(G([(0.11 * z + 0.11 * math.cos(b), -0.95 + 0.032 * math.sin(b)) for b in (TAU * i / 30 for i in range(30))]), red, "keep")
        put(G([(0.03 * math.cos(b), -0.95 + 0.03 * math.sin(b)) for b in (TAU * i / 20 for i in range(20))]), a1)
    elif S["hat"] == "flower":
        for j in range(7):
            t = TAU * j / 7
            put(E(hx + 0.12 * math.cos(t), -0.62 + 0.12 * math.sin(t), 0.085), a1 if j % 2 else WHITE, "keep")
        put(E(hx, -0.62, 0.08), a2)
    else:
        for j in (-1, 0, 1):
            put(P([(0.05 * j, -0.56), (0.12 * j, -0.72), (0.2 * j, -0.76 + 0.03 * abs(j))], 0.03), hair, False)
    # ---------------- cheeks, eyes, brows
    for z in (-1, 1):
        cx, cy = z * w * 0.62, 0.17
        if S["cheek"] == "disc":
            put(E(cx, cy, 0.095), mix(red, WHITE, 0.42), False)
        elif S["cheek"] == "heart":
            put(F([(cx + 0.0068 * 16 * math.sin(t) ** 3, cy - 0.0068 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 50 for i in range(50))]), a2, False)
        elif S["cheek"] == "star":
            put(F(_star(cx, cy, 0.1)), a1, False)
        elif S["cheek"] == "spiral":
            put(P([(cx + (0.012 + 0.0045 * i) * math.cos(0.5 * i * z), cy + (0.012 + 0.0045 * i) * math.sin(0.5 * i * z)) for i in range(20)], 0.022), red, False)
    ex, ey = w * (0.47 if not S["pie"] else 0.42), -0.15
    for z in (-1, 1):
        c = a1 if (z > 0) != S["swap"] else a2
        X = z * ex
        kind = S["eyes"]
        if S["wink"] and z == q:
            put(P([(X - 0.13 + 0.26 * i / 14, ey + 0.02 - 0.07 * math.sin(math.pi * i / 14)) for i in range(15)], 0.036), ink, False)
            continue
        if kind == "star":
            put(F(_star(X, ey, 0.25, 4, 0.36)), c, False)
        elif kind == "diamond":
            put(F([(X, ey - 0.3), (X + 0.13, ey), (X, ey + 0.27), (X - 0.13, ey)]), c, False)
        elif kind == "long":
            put(F([(X + 0.075 * math.sin(math.pi * i / 20) ** 0.8, ey - 0.32 + 0.6 * i / 20) for i in range(21)] + [(X - 0.075 * math.sin(math.pi * i / 20) ** 0.8, ey - 0.32 + 0.6 * i / 20) for i in range(20, -1, -1)]), c, False)
        elif kind == "round":
            put(E(X, ey, 0.17), c, False)
        elif kind == "drop":
            put(E(X, ey, 0.15), c, False)
            put(F([(X - 0.05, ey + 0.1), (X, ey + 0.36), (X + 0.05, ey + 0.1)]), c, False)
        elif kind == "swirl":
            put(E(X, ey, 0.19), c, False)
            put(P([(X + (0.012 + 0.0062 * i) * math.cos(0.45 * i * z), ey + (0.012 + 0.0062 * i) * math.sin(0.45 * i * z)) for i in range(28)], 0.026), WHITE, False)
        elif kind == "tears":
            for j, (u, v, r) in enumerate(((0, 0.2, 0.05), (0.035 * z, 0.33, 0.036), (-0.02 * z, 0.43, 0.026))):
                put(F([(X + u + r * math.sin(t) * math.sin(t / 2) ** 1.4, ey + v - r * 1.4 * math.cos(t)) for t in (TAU * i / 40 for i in range(40))]), c, False)
            put(P([(X - 0.13 + 0.26 * i / 14, ey - 0.12 - 0.05 * math.sin(math.pi * i / 14)) for i in range(15)], 0.05), c, False)
        elif kind == "arc":
            put(F([(X + 0.18 * math.cos(math.pi + math.pi * i / 24), ey + 0.02 + 0.24 * math.sin(math.pi + math.pi * i / 24)) for i in range(25)]), c, False)
        else:
            put(_union(P([(X, ey - 0.27), (X, ey + 0.27)], 0.045) + P([(X - 0.2, ey), (X + 0.2, ey)], 0.045)), c, False)
        if S["pie"]:                                                          # tall old cartoon eyes with a slice cut out of the pupil
            put(E(X, ey - 0.03, 0.128, 0.205), WHITE, "keep")
            u, v, g = X + 0.022 * q, ey + 0.015, -0.55 if q > 0 else -2.6
            put(F([(u + 0.004 * q, v - 0.006)] + [(u + 0.082 * math.cos(t), v + 0.14 * math.sin(t)) for t in (g + 0.36 + (TAU - 0.72) * i / 40 for i in range(41))]), ink, False)
        else:
            put(E(X, ey, 0.092, 0.11), WHITE, "keep")
            put(E(X + 0.012 * q, ey + 0.018, 0.052, 0.062), ink, False)
            put(E(X + 0.012 * q - 0.018, ey - 0.006, 0.017), WHITE, False)
        if S["brow"] == "arc":
            put(P([(X - 0.11 + 0.22 * i / 12, ey - (0.27 if not S["pie"] else 0.31) - 0.07 * math.sin(math.pi * i / 12)) for i in range(13)], 0.034), hair if luminance(hair) < 0.5 else ink, False)
        elif S["brow"] == "line":
            put(P([(X - 0.09, ey - 0.28 - 0.04 * z), (X + 0.09, ey - 0.28 + 0.04 * z)], 0.036), ink, False)
    # ---------------- mouth, then the nose over it
    M = S["mouth"]
    mw, my = w * 0.78, 0.25
    up = lambda t, d: my + d * math.sin(math.pi * t)
    N = 30
    if M in ("grin", "laugh"):
        lo, hi = (0.27, 0.12) if M == "grin" else (0.33, 0.06)
        put(F([(-mw + 2 * mw * i / N, up(i / N, hi)) for i in range(N + 1)] + [(mw - 2 * mw * i / N, up(i / N, lo)) for i in range(N + 1)]), red)
        for z in (-1, 1):
            put(E(z * mw, my - 0.012, 0.04), red)
        iw = mw * 0.8
        mouth = F([(-iw + 2 * iw * i / N, my + 0.035 + (hi + 0.0) * math.sin(math.pi * i / N)) for i in range(N + 1)] + [(iw - 2 * iw * i / N, my + 0.035 + (lo - 0.085) * math.sin(math.pi * i / N)) for i in range(N + 1)])
        put(mouth, WHITE if M == "grin" else ink, "keep")
        if M == "grin":
            for i in range(1, 8):
                t = i / 8
                L = _clip(P([(-iw + 2 * iw * t, my), (-iw + 2 * iw * t, my + 0.4)], 0.012), mouth, AND)
                if L:
                    put(L, ink, False)
        else:
            T = _clip(E(0, my + 0.36, 0.16, 0.12), mouth, AND)
            if T:
                put(T, mix(red, WHITE, 0.35), False)
            T = _clip(F(_rect(-iw * 0.62, my - 0.1, iw * 0.62, my + 0.145)), mouth, AND)
            if T:
                put(T, WHITE, False)
    elif M == "band":
        put(F([(-mw + 2 * mw * i / N, up(i / N, 0.04)) for i in range(N + 1)] + [(mw - 2 * mw * i / N, up(i / N, 0.32)) for i in range(N + 1)]), WHITE if face != WHITE else mix(face, red, 0.15))
        put(P([(-mw * 0.8 + 1.6 * mw * i / N, my + 0.03 + 0.16 * math.sin(math.pi * i / N)) for i in range(N + 1)], 0.05), red, False)
    else:
        put(F([(0.17 * math.cos(t), my + 0.11 + 0.055 * math.sin(t) - 0.03 * math.cos(2 * t)) for t in (TAU * i / 50 for i in range(50))]), red)
        put(P([(-0.15 + 0.3 * i / 14, my + 0.1 + 0.03 * math.sin(math.pi * i / 14)) for i in range(15)], 0.016), ink, False)
    r = S["nose"] * 0.72
    put(E(0, 0.06, r), red)
    put(E(-r * 0.36, 0.06 - r * 0.4, r * 0.24, r * 0.17, -0.6), WHITE, False)
    if S["collar"] in ("bow", "both"):
        for z in (-1, 1):
            put(F(smooth([(0, 0.7), (z * 0.24, 0.56), (z * 0.46, 0.54), (z * 0.5, 0.72), (z * 0.44, 0.9), (z * 0.22, 0.84)], True, 10)), a2 if S["collar"] == "both" else hat)
            for j in range(3):
                put(E(z * (0.2 + 0.1 * j), 0.71 + 0.06 * (-1) ** j, 0.03), WHITE, False)
        put(E(0, 0.71, 0.09, 0.1), a1)


def _palette(P):
    return dict(zip(("ink", "face", "red", "hair", "hat", "a1", "a2"), P[2:9]))


def _ground(rng, k, X, Y, a, b, cx, cy):
    """Something from the circus behind the clown."""
    kind = rng.choice(["rays", "rays", "tent", "check", "rings", "diamonds"])
    if kind == "rays":
        n = rng.choice([12, 16, 20])
        for i in range(n):
            t0, t1 = TAU * i / n, TAU * (i + 0.5) / n
            k.put(k.poly([(cx, cy), (cx + 3 * math.cos(t0), cy + 3 * math.sin(t0)), (cx + 3 * math.cos(t1), cy + 3 * math.sin(t1))]), b)
    elif kind == "tent":
        n = 9 if X < Y * 1.2 else 13
        for i in range(-n, n + 1):
            if i % 2:
                k.put(k.poly([(cx, -Y * 0.35), (cx + (i - 0.5) * X * 1.6 / n, Y * 1.1), (cx + (i + 0.5) * X * 1.6 / n, Y * 1.1)]), b)
    elif kind == "check":
        s = 1 / rng.choice([6, 8])
        for i in range(int(X / s) + 2):
            for j in range(int(Y / s) + 2):
                if (i + j) % 2:
                    k.put(k.poly(_rect(i * s, j * s, (i + 1) * s, (j + 1) * s)), b)
    elif kind == "rings":
        for i in range(12, 0, -1):
            k.put(k.ell(cx, cy, 0.12 * i), b if i % 2 else a)
    else:
        s = 1 / rng.choice([4, 5])
        for i in range(-1, int(X / s) + 2):
            for j in range(-1, int(Y / (s * 1.7)) + 2):
                x, y = i * s, j * s * 1.7
                k.put(k.poly([(x, y - s * 0.85), (x + s / 2, y), (x, y + s * 0.85), (x - s / 2, y)]), b)
    return kind


TAGS = ["clown", "circus", "carnival", "funny", "face", "jester", "party", "fun fair", "character"]


def _places(rng, X, Y):
    """One big clown, or a few side by side on a wide page."""
    if rng.random() < 0.28:                                                   # so close that hair and collar leave the page
        return [(X * rng.choice([0.5, 0.5, 0.36, 0.64]) if X > Y * 1.25 else X / 2, Y * 0.52, min(Y * 0.74, X * 0.86))]
    if X > Y * 1.25 and rng.random() < 0.4:
        return [(X * (i + 0.5) / 2, Y * 0.53, min(Y * 0.5, X * 0.27)) for i in range(2)] if X < Y * 1.9 else [(X * (i + 0.5) / 3, Y * 0.53, min(Y * 0.48, X * 0.19)) for i in range(3)]
    return [(X / 2, Y * 0.54, min(Y * 0.5, X * 0.56))]


def _drips(k, rng, P, s, line=True, soft=False, much=1.0, fat=1.0):
    """The region P with paint running down from its lower edge. s: the size of the clown; soft: also for small patches of make-up;
    parts put with line="keep" (eyes, teeth) hold their shape."""
    if line == "keep" or not P:
        return P
    m = k.U
    xs, ys = [u / SC / m for r in P for u, _ in r], [v / SC / m for r in P for _, v in r]
    x0, w, h = min(xs), max(xs) - min(xs), max(ys) - min(ys)
    big = line and w > 0.15 * s
    patch = not line and soft and 0.12 * s < w < 0.5 * s and h > 0.1 * s and abs(sum(pc.Area(r) for r in P)) / (SC * m) ** 2 > 0.4 * w * h
    if not (big or patch):
        return P
    sides = [(a[0] / SC / m, a[1] / SC / m, b[0] / SC / m, b[1] / SC / m) for r in P for a, b in zip(r, r[1:] + r[:1]) if a[0] != b[0]]

    def low(u):
        """The lowest point of the part under u."""
        v = [q0 + (q1 - q0) * (u - p0) / (p1 - p0) for p0, q0, p1, q1 in sides if min(p0, p1) <= u <= max(p0, p1)]
        return max(v) if v else None
    D = []
    u = x0 + rng.uniform(0.08, 0.3) * min(w, 0.3 * s)
    turn = rng.randrange(3)
    count = 0
    while u < x0 + w:
        e = fat * s * (rng.uniform(0.017, 0.034) if big else rng.uniform(0.014, 0.02))      # half the width of this run
        f = e * rng.uniform(0.9, 1.5)                                         # how wide it spreads where it leaves the edge
        v, vl, vr = low(u), low(u - e), low(u + e)
        if None not in (v, vl, vr) and abs(vl - v) < 1.3 * e and abs(vr - v) < 1.3 * e and rng.random() < 0.86:
            L = much * s * (rng.uniform(0.2, 0.36) if turn % 3 == 0 else rng.uniform(0.05, 0.15)) * (1 if big else 0.6) * min(1.0, 0.55 + w / s)
            turn += 1
            count += 1
            base = max(v, vl, vr)
            top = base + f * 1.5
            out = []
            for z in (-1, 1):                                                 # a hollow curve from the edge into the run
                g = low(u + z * (e + f))
                g = g if g is not None and abs(g - v) < 2.2 * f + e else None
                if g is None:
                    out.append([(u + z * e, v - 0.6 * e)])
                else:
                    a_, c_ = (u + z * (e + f), g - 0.004 * s), (u + z * e, max(g, base) + 0.1 * f)
                    out.append([((1 - t) ** 2 * a_[0] + 2 * t * (1 - t) * c_[0] + t * t * (u + z * e), (1 - t) ** 2 * a_[1] + 2 * t * (1 - t) * c_[1] + t * t * top) for t in (i / 10 for i in range(11))])
            L = max(L, f * 1.5 + e)
            tip = [(u - e * 1.12 * math.cos(t), base + L + e * 1.25 * math.sin(t)) for t in (math.pi * i / 20 for i in range(21))]
            D += k.poly(out[0] + [(u - e, base + L * 0.55)] + tip + [(u + e, base + L * 0.55)] + out[1][::-1])
            if patch or (w < 0.32 * s and count >= 2):
                break
            u += e + f
        u += e + fat * s * rng.uniform(0.035, 0.085)
    if D:
        P = _merge([q if pc.Orientation(q) else q[::-1] for q in D] + P)
        e = 0.015 * s * fat ** 0.5 * m                                        # round arches between the runs
        P = _off(_off(P, e, pc.JT_ROUND), -e, pc.JT_ROUND) or P
    return P


def _edge_drips(k, rng, X, Y, cols, ink):
    """Paint that runs in from the top edge, one layer for every colour."""
    m = k.U
    for c in cols:
        u, D = -0.02, k.poly(_rect(-0.05, -0.05, X + 0.05, 0.03))
        while u < X:
            w = rng.uniform(0.02, 0.05)
            L = rng.uniform(0.06, 0.34) * Y * (0.6 + 0.8 * abs(2 * u / X - 1))
            g = rng.uniform(0.012, 0.03)
            D += k.poly([(u, 0.0), (u, L)] + [(u + w / 2 - w / 2 * math.cos(t), L + w * 0.55 * math.sin(t)) for t in (math.pi * z / 24 for z in range(25))] + [(u + w, L), (u + w, 0.0)])
            u += w + g * 2
        D = _merge([q if pc.Orientation(q) else q[::-1] for q in D])
        D = _off(_off(D, 0.016 * m, pc.JT_ROUND), -0.016 * m, pc.JT_ROUND)           # round where the drips leave the edge
        k.put(_off(D, 0.005 * m, pc.JT_ROUND), ink)
        k.put(_off(D, -0.004 * m, pc.JT_ROUND), c)


def clown_pop(rng, W, H, pal=None):
    C = _colors(rng, POP)
    doc = Doc(W, H, C[0])
    doc.layer("Clown")
    m = min(W, H)
    k = Kit(doc, "Clown", C[2])
    k.frame(0, 0, m, _page(W, H))
    X, Y = W / m, H / m
    _ground(rng, k, X, Y, C[0], C[1], X / 2, Y * 0.54)
    for x, y, s in _places(rng, X, Y):
        L = []
        lw = 0.017 * s * m

        def put(P, c, line=True):
            if P:
                L.append((P, c, line))
        _clown(k, _spec(rng), x, y, s, _palette(C), put)
        whole = _union([r for P, _c, _l in L for r in _off(P, lw, pc.JT_ROUND)])
        k.put(_off(whole, 0.035 * s * m, pc.JT_ROUND), WHITE)                 # like a sticker
        k.put(whole, C[2])
        for P, c, line in L:
            if line:
                k.put(_off(P, lw / 2, pc.JT_ROUND), C[2])
                Q = _off(P, -lw / 2)
                if Q:
                    k.put(Q, c)
            else:
                k.put(P, c)
    title = "Funny Clown Face With Red Nose, Crazy Hair And Big Smile, Bold Pop Art Circus Poster, Colorful Carnival Party Vector Illustration"
    return doc, _out("clown_pop", "Pop Art Clown", title, ["Pop Art Clown Face", "Circus Clown Poster", "Funny Carnival Clown"], "A clown with a red nose and wild hair in bold flat colours before a circus background.", TAGS + ["pop art", "poster", "sticker"], [C[4], C[5], C[6], C[7]], C[0])


# ---------------------------------------------------------------- printing plates
INK4 = [("#F7F3EA", "#00A0DF", "#F0208C", "#FFD900", "#1A1720"), ("#F6EFE0", "#0098C7", "#E8326E", "#FFC814", "#22202B"), ("#F9F5EE", "#22B5C4", "#FF4A6E", "#FFDD2E", "#262047"), ("#F4F1E6", "#2F6BFF", "#FF3D8B", "#FFD400", "#141433")]


def _seen(L):
    """What stays visible of a pile of (region, colour): [(visible region, colour)]."""
    out, over = [], []
    for P, c in reversed(L):
        V = _clip(P, over, SUB) if over else P
        if V:
            out.append((V, c))
        over = _merge(over + P) if over else P
    return out


def _amounts(c):
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    kk = 1 - max(r, g, b)
    f = lambda v: 0 if kk > 0.97 else (1 - v - kk) / (1 - kk)
    return f(r), f(g), f(b), kk


def clown_cmyk(rng, W, H, pal=None, melt=False):
    paper, *inks = _colors(rng, INK4)
    C = rng.choice(POP)
    doc = Doc(W, H, paper)
    doc.layer("Ink")
    m = min(W, H)
    k = Kit(doc, "Ink", inks[3])
    page = _page(W, H)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    pile = []
    bgk = rng.choice(["paper", "rays", "disc", "rays", "stripes"])
    cx, cy = X / 2, Y * 0.54
    g1, g2 = C[0], C[1]
    if bgk == "rays":
        for i in range(16):
            t0, t1 = TAU * i / 16, TAU * (i + 0.5) / 16
            pile.append((_clip(k.poly([(cx, cy), (cx + 3 * math.cos(t0), cy + 3 * math.sin(t0)), (cx + 3 * math.cos(t1), cy + 3 * math.sin(t1))]), page, AND), g1))
    elif bgk == "disc":
        pile.append((_clip(k.ell(cx, cy, 0.58), page, AND), g1))
    elif bgk == "stripes":
        for i in range(int(Y / 0.12) + 1):
            pile.append((_clip(k.poly(_rect(0, i * 0.12, X, i * 0.12 + 0.06)), page, AND), g1 if i % 2 else g2))
    lines = []
    for x, y, s in _places(rng, X, Y):
        lw = 0.02 * s * m

        def put(P, c, line=True):
            if not P:
                return
            if melt:
                P = _drips(k, rng, P, s, line, c in (C[7], C[8], C[4]))
            if line:
                O = _clip(_off(P, lw * 0.6, pc.JT_ROUND), page, AND)
                if O:
                    pile.append((O, "#000000"))
                P = _off(P, -lw * 0.4)
            P = _clip(P, page, AND) if P else P
            if P:
                pile.append((P, "#000000" if c == C[2] else c))
        _clown(k, _spec(rng), x, y, s, _palette(C), put)
    del lines
    seen = _seen([q for q in pile if q[0]])
    cell = 1 / rng.choice([64, 84, 104])
    look = rng.choice(["dots", "dots", "pixels", "lines"])
    plates = []
    from .geoart17 import B8
    for q in range(4):
        solid, part = [], {}
        for P, c in seen:
            v = _amounts(c)[q] if c != "#000000" else (0, 0, 0, 1)[q]
            if q < 3 and c != "#000000":
                v = v * 1.02 + _amounts(c)[3] * 0.4                          # greys and dark tones come from the colours
            v = min(1, v)
            if q == 3 and v < 0.5:
                continue
            if v > 0.86:
                solid += P
            elif v > 0.07:
                part.setdefault(round(v * 7) / 7, []).extend(P)
        R = list(solid)
        a = math.radians((15, 75, 0, 45)[q])
        ca, sa = math.cos(a), math.sin(a)
        for v, P in part.items():
            P = _merge(P)
            xs, ys = [u for r in P for u, _ in r], [w for r in P for _, w in r]
            x0, x1, y0, y1 = min(xs) / SC / m, max(xs) / SC / m, min(ys) / SC / m, max(ys) / SC / m
            S = []
            if look == "pixels":
                p = cell * 0.42
                for j in range(int(y0 / p), int(y1 / p) + 1):
                    for i in range(int(x0 / p), int(x1 / p) + 1):
                        if v > (B8[(j + 3 * q) % 8][(i + 5 * q) % 8] + 0.5) / 64:
                            S += k.poly(_rect(i * p, j * p, (i + 1) * p, (j + 1) * p))
            else:
                c0, c1 = (x0 + x1) / 2, (y0 + y1) / 2
                n = int(math.hypot(x1 - x0, y1 - y0) / 2 / cell) + 2
                i0, j0 = round((c0 * ca + c1 * sa) / cell), round((-c0 * sa + c1 * ca) / cell)
                r = cell * (math.sqrt(v / math.pi) if v < 0.7 else 0.5 + (v - 0.7) * 0.7)
                for j in range(j0 - n, j0 + n + 1):
                    if look == "lines":
                        u0, u1, w0 = (i0 - n) * cell, (i0 + n) * cell, j * cell
                        h = cell * v / 2
                        S += k.poly([(u0 * ca - (w0 - h) * sa, u0 * sa + (w0 - h) * ca), (u1 * ca - (w0 - h) * sa, u1 * sa + (w0 - h) * ca), (u1 * ca - (w0 + h) * sa, u1 * sa + (w0 + h) * ca), (u0 * ca - (w0 + h) * sa, u0 * sa + (w0 + h) * ca)])
                        continue
                    for i in range(i0 - n, i0 + n + 1):
                        u, w = i * cell, j * cell
                        px, py = u * ca - w * sa, u * sa + w * ca
                        if x0 - r < px < x1 + r and y0 - r < py < y1 + r:
                            S.append([(int((px + r * math.cos(t)) * m * SC), int((py + r * math.sin(t)) * m * SC)) for t in (TAU * z / 16 for z in range(16))])
            if S:
                S = _clip(_union(S), P, AND)
                R += S or []
        plates.append(_merge(R) if R else [])
    e = rng.uniform(0.004, 0.011)
    for q in range(3):                                                        # the plates never lie quite right
        t = rng.uniform(0, TAU)
        plates[q] = _clip([[(int(u + e * math.cos(t) * m * SC), int(v + e * math.sin(t) * m * SC)) for u, v in r] for r in plates[q]], page, AND) if plates[q] else []

    def mult(*cs):
        v = [1, 1, 1]
        for c in cs:
            v = [a * int(c[1 + 2 * i:3 + 2 * i], 16) / 255 for i, a in enumerate(v)]
        return "#%02X%02X%02X" % tuple(round(255 * a) for a in v)
    A, B, D, K = plates
    I = lambda a, b: _clip(a, b, AND) if a and b else []
    AB = I(A, B)
    for P, c in ((A, (0,)), (B, (1,)), (D, (2,)), (AB, (0, 1)), (I(A, D), (0, 2)), (I(B, D), (1, 2)), (I(AB, D), (0, 1, 2))):
        if P:
            k.put(P, mult(*[inks[z] for z in c]))
    if K:
        k.put(K, inks[3])
    if rng.random() < 0.5:                                                    # printer's marks
        for z, c in enumerate(inks):
            k.put(k.ell(0.035 + z * 0.035, Y - 0.035, 0.012), c)
        for x, y in ((0.03, 0.03), (X - 0.03, 0.03), (X - 0.03, Y - 0.03)):
            k.put(_clip(k.ell(x, y, 0.012), k.ell(x, y, 0.0095), SUB) + pen(k, [(x - 0.018, y), (x + 0.018, y)], 0.002) + pen(k, [(x, y - 0.018), (x, y + 0.018)], 0.002), inks[3])
    what = {"dots": "Halftone Dots", "pixels": "Pixel Dither", "lines": "Line Screen"}[look]
    title = f"Clown Face In CMYK Overprint With {what}, Misregistered Cyan Magenta Yellow Ink, Retro Circus Pop Art Print, Colorful Carnival Illustration"
    title = title.replace("Clown Face", "Melting Clown Face With Dripping Paint") if melt else title
    return doc, _out("melt_cmyk" if melt else "clown_cmyk", "Melting CMYK Clown" if melt else "CMYK Clown", title, ["CMYK Clown Print", "Halftone Circus Clown", "Overprint Clown Face"], "A clown printed in see-through cyan, magenta, yellow and black inks that don't quite line up.", TAGS + ["cmyk", "halftone", "overprint", "riso", "print", "pop art"], inks, paper)


#        ground dark, ground light, light, mid, dark, extra
BITS = [("#1B1464", "#3D2CC9", "#FFF6E0", "#FF5CA8", "#1B1464", "#FFD23F"), ("#F3EAD7", "#F2B33D", "#FFFBF0", "#E8402A", "#1C1A2B", "#2A7DE1"), ("#0A0A12", "#5B0F8B", "#F4F4F4", "#FF3D6E", "#0A0A12", "#29E0C6"), ("#0E4D45", "#17A07E", "#F8FFE8", "#FF8A3D", "#07231F", "#FFE45C"), ("#FFC2DC", "#FF7AB0", "#FFFFFF", "#E3123F", "#33103F", "#3FA7F5"), ("#EDEAE2", "#B9B5AA", "#FFFFFF", "#141416", "#141416", "#E2281B"), ("#0C2B66", "#1E7BE6", "#E9FFF7", "#FFC814", "#081A3F", "#FF4F4F")]


def clown_dither(rng, W, H, pal=None, melt=False, sets=None, bend=None, cells=(110, 140, 180)):
    g0, g1, light, mid, dark, extra = _colors(rng, sets or BITS)
    doc = Doc(W, H, g0)
    doc.layer("Clown")
    m = min(W, H)
    k = Kit(doc, "Clown", dark)
    page = _page(W, H)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    p = 1 / rng.choice(cells)
    cx, cy = X / 2, Y * 0.54
    kind = rng.choice(["glow", "rays", "fall", "rings"])
    f = {"glow": lambda x, y: 1.05 - math.hypot(x - cx, y - cy) / 0.85, "fall": lambda x, y: 1 - y / Y, "rays": lambda x, y: (0.5 + 0.5 * math.sin(12 * math.atan2(y - cy, x - cx))) * (0.25 + 0.9 * math.hypot(x - cx, y - cy)), "rings": lambda x, y: 0.5 + 0.5 * math.cos(math.hypot(x - cx, y - cy) * 26)}[kind]
    _pixels(k, page, f, [g0, g1], p)
    # each part of the clown gets two colours and a light from the upper left
    pair = {"face": [mid if luminance(mid) > 0.3 else mix(light, dark, 0.35), light, light], "red": [dark, extra if extra != mid else mid, mix(extra, WHITE, 0.35)], "hair": [dark, mid, light], "hat": [dark, extra, light], "a1": [dark, mid], "a2": [mid, extra], WHITE: [mid, light, light], "ink": None}
    if mid == dark:                                                           # two inks only: light parts stay light, so that the drawing can be read
        pair.update(face=[light, light], hair=[dark, light, light], hat=[dark, light], a1=[light, light], a2=[dark, light], red=[dark, dark, light] if extra == dark else [dark, extra, extra])
        pair[WHITE] = [light, light]
    names = {"ink": "#000001", "face": "#000002", "red": "#000003", "hair": "#000004", "hat": "#000005", "a1": "#000006", "a2": "#000007"}
    back = {v: q for q, v in names.items()}
    for x, y, s in _places(rng, X, Y):
        L = []
        lw = 0.02 * s * m
        W_ = bend(rng, x, y, s, m) if bend else (lambda P: P)
        _clown(k, _spec(rng), x, y, s, names, lambda P, c, line=True: L.append((_drips(k, rng, W_(P), s, line, c in (names["a1"], names["a2"], names["red"])) if melt else P, c, line)) if P else None)
        whole = _union([r for P, _c, _l in L for r in _off(P, lw, pc.JT_ROUND)])
        k.put(whole, dark)
        for P, c, line in L:
            if line:
                k.put(_off(P, lw / 2, pc.JT_ROUND), dark)
                P = _off(P, -lw / 2)
            P = _clip(P, page, AND) if P else P
            if not P:
                continue
            role = back.get(c, c if c == WHITE else None)
            if role == "ink":
                k.put(P, dark)
                continue
            cols = pair.get(role) or pair["a1" if role is None else "a2"]
            if not line and role in ("a1", "a2", "red", None, WHITE):
                k.put(P, cols[-1] if mid != dark or role is None or role == WHITE else dark if extra == dark else extra)
                continue
            xs, ys = [u / SC / m for r in P for u, _ in r], [v / SC / m for r in P for _, v in r]
            x0, y0, r = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(max(xs) - min(xs), max(ys) - min(ys)) / 2
            big = role == "face"
            _pixels(k, P, (lambda u, v: 1.12 - 0.72 * math.hypot(u - x0 + 0.3 * r, v - y0 + 0.38 * r) / r) if not big else (lambda u, v: 1.3 - 0.85 * math.hypot(u - x0 + 0.22 * r, v - y0 + 0.3 * r) / r), cols, p)
    title = "Clown Face In Pixel Dither Shading, Limited Color Retro Computer Graphic, Circus Clown With Red Nose And Ruffled Collar, Riso Print Style Poster"
    title = title.replace("Clown Face", "Melting Clown Face With Dripping Paint") if melt else title
    return doc, _out("melt_dither" if melt else "clown_dither", "Melting Dithered Clown" if melt else "Dithered Clown", title, ["Dithered Clown Face", "Pixel Shaded Circus Clown", "Retro Bitmap Clown"], "A clown in a few flat colours, shaded with square pixels like an old computer picture.", TAGS + ["dither", "pixel", "bitmap", "retro computer", "riso"], [mid, extra, light, g1], g0)


def clown_tiles(rng, W, H, pal=None):
    C = _colors(rng, POP)
    doc = Doc(W, H, C[0])
    doc.layer("Clowns")
    m = min(W, H)
    k = Kit(doc, "Clowns", C[2])
    page = _page(W, H)
    X, Y = W / m, H / m
    n = rng.choice([2, 3, 3, 4])
    nx, ny = max(1, round(X * n)), max(1, round(Y * n))
    cw, ch = X / nx, Y / ny
    s = min(cw, ch)
    grounds = [q for q in (C[0], C[1], C[5], C[6], C[7], C[8]) if q != "#FFFFFF"]
    last = None
    for j in range(ny):
        for i in range(nx):
            tile = k_tile = None
            k.frame(0, 0, m, page)
            tile = _clip(k.poly(_rect(i * cw - 0.0005, j * ch - 0.0005, (i + 1) * cw + 0.0005, (j + 1) * ch + 0.0005)), page, AND)
            g = rng.choice([q for q in grounds if q != last])
            last = g
            k.clip = tile
            k.put(tile, g)
            cx, cy = (i + 0.5) * cw, (j + 0.56) * ch
            other = rng.choice([q for q in grounds if q != g])
            kind = rng.choice(["plain", "disc", "rays", "stripes"])
            if kind == "disc":
                k.put(k.ell(cx, cy - s * 0.04, s * 0.42), other)
            elif kind == "rays":
                for z in range(8):
                    k.put(k.poly([(cx, cy), (cx + s * math.cos(TAU * z / 8), cy + s * math.sin(TAU * z / 8)), (cx + s * math.cos(TAU * (z + 0.5) / 8), cy + s * math.sin(TAU * (z + 0.5) / 8))]), mix(g, other, 0.45))
            elif kind == "stripes":
                for z in range(-8, 9, 2):
                    k.put(k.poly(_rect(cx + z * s * 0.08, cy - s, cx + (z + 1) * s * 0.08, cy + s)), mix(g, other, 0.4))
            pal_ = _palette(C)
            pool = [q for q in (C[5], C[6], C[7], C[8], C[4]) if q != g]
            rng.shuffle(pool)
            pal_.update(hair=pool[0], hat=pool[1], a1=pool[2], a2=pool[3] if len(pool) > 3 else pool[0])
            _clown(k, _spec(rng), cx, cy, s * 0.5, pal_, lambda P, c, line=True: k.put(P, c) if P else None)
            del k_tile
    title = "Many Different Clown Faces In Colorful Tiles, Funny Circus Characters With Red Noses, Wigs And Hats, Flat Playful Carnival Pattern Illustration"
    return doc, _out("clown_tiles", "Clown Faces Tiles", title, ["Funny Clown Faces", "Circus Characters Tiles", "Colorful Clown Pattern"], "A wall of flat clown faces in bright tiles; every one has its own hair, hat, eyes and smile.", TAGS + ["tiles", "pattern", "flat", "mosaic", "collection", "set"], [C[4], C[5], C[6], C[7]], C[0])


def _parts(k, spec, x, y, s, col, lw, melt=None):
    """The parts of a clown as flat shapes with their outlines worked in: [(region, colour)], back to front."""
    L = []

    def put(P, c, line=True):
        if not P:
            return
        if melt:
            P = _drips(k, melt, P, s, line, c in (col["a1"], col["a2"], col["red"]))
        if line:
            L.append((_off(P, lw / 2, pc.JT_ROUND), col["ink"]))
            P = _off(P, -lw / 2)
        if P:
            L.append((P, c))
    _clown(k, spec, x, y, s, col, put)
    return L


def clown_repeat(rng, W, H, pal=None, melt=False):
    C = _colors(rng, POP)
    ink = C[2]
    doc, m = Doc(W, H, C[0]), min(W, H)
    doc.layer("Prints")
    k = Kit(doc, "Prints", ink)
    page = _page(W, H)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    n = rng.choice([2, 2, 3])
    nx, ny = max(1, round(X * n)), max(1, round(Y * n))
    cw, ch = X / nx, Y / ny
    spec = _spec(rng)
    gap = rng.choice([0, 0, 0.012])
    wheel = ["#FF2E63", "#FFD400", "#00B8D9", "#7A2FE0", "#FF7A1F", "#19C37D", "#FF6FB5", "#2D5BFF", "#C6F135", "#FFFFFF"]
    k.put(page, ink if gap else C[0])
    order = wheel[:-1]
    rng.shuffle(order)
    slip = rng.choice([0.0, 0.0, 0.03])
    for j in range(ny):
        for i in range(nx):
            q = i + j * (nx + 1 if nx % 2 == 0 else nx)
            c = [order[(q * 2 + z) % len(order)] for z in range(6)]
            k.clip = _clip(k.poly(_rect(i * cw + gap, j * ch + gap, (i + 1) * cw - gap, (j + 1) * ch - gap)), page, AND)
            k.put(k.clip, c[0])
            face = [WHITE, mix(c[1], WHITE, 0.55), mix(c[4], WHITE, 0.6), "#FFF3B0"][q % 4]
            dark = [ink, "#1B1464", "#4A0D2E", ink][q % 4]
            pal_ = {"ink": dark, "face": face, "red": c[1], "hair": c[2], "hat": c[3], "a1": c[4], "a2": c[5]}
            s = min(cw, ch) * 0.5
            x, y = (i + 0.5) * cw, (j + 0.55) * ch
            for P, col in _parts(k, spec, x, y, s, pal_, 0.02 * s * m, rng if melt else None):
                if slip and col != dark:                                      # colour that slipped off the line drawing
                    P = [[(int(u + slip * s * m * SC), int(v + slip * s * m * SC)) for u, v in r] for r in P]
                k.put(P, col)
    title = "Pop Art Clown Portraits Repeated In Different Colors, Silkscreen Print Style Grid, Bold Carnival Face Poster"
    title = title.replace("Clown Portraits", "Melting Clown Portraits") if melt else title
    return doc, _out("melt_repeat" if melt else "clown_repeat", "Melting Clown Grid" if melt else "Pop Art Clown Grid", title, ["Repeated Clown Portraits", "Silkscreen Pop Art Clown", "Colorful Clown Grid"], "The same clown portrait repeated in a grid, every print in other bright colours.", TAGS + ["pop art", "silkscreen", "grid", "portrait", "repeat"], order[:5], C[0])


def clown_melt(rng, W, H, pal=None):
    C = _colors(rng, POP)
    doc, m = Doc(W, H, C[0]), min(W, H)
    doc.layer("Clown")
    k = Kit(doc, "Clown", C[2])
    page = _page(W, H)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    if rng.random() < 0.6:
        _ground(rng, k, X, Y, C[0], C[1], X / 2, Y * 0.5)
    if rng.random() < 0.55:                                                   # paint runs in from the top edge too, in one or two layers
        _edge_drips(k, rng, X, Y, rng.sample(C[4:8], rng.choice([1, 2])), C[2])
    for x, y, s in _places(rng, X, Y):
        y -= 0.05 * s
        lw = 0.017 * s * m
        spec = _spec(rng)

        def put(P, c, line=True):
            if not P:
                return
            P = _drips(k, rng, P, s, line, c in (C[7], C[8], C[4]))
            if line:
                k.put(_off(P, lw / 2, pc.JT_ROUND), C[2])
                Q = _off(P, -lw / 2)
                if Q:
                    k.put(Q, c)
            else:
                k.put(P, c)
        _clown(k, spec, x, y, s, _palette(C), put)
    title = "Melting Clown Portrait With Dripping Paint, Trippy Pop Art Face, Colorful Drips, Street Art And Skate Sticker Style Illustration"
    return doc, _out("clown_melt", "Melting Clown", title, ["Melting Clown Face", "Dripping Paint Clown", "Trippy Pop Art Clown"], "A clown portrait whose hair, make-up and collar run down in long drips of paint.", TAGS + ["melting", "drip", "trippy", "street art", "graffiti", "sticker"], [C[4], C[5], C[6], C[7]], C[0])


#        paper, dark ink, second ink, third ink
GRAVURE = [("#F3EBD8", "#1B1B22", "#D8372A", "#2C6E8F"), ("#FBE9D8", "#2A1450", "#FF4F6D", "#FFB02E"), ("#E7F0E6", "#0F3D36", "#F2622E", "#2FA68A"), ("#101018", "#F5EFE0", "#FF4B4B", "#FFC83D"), ("#F6D9E2", "#4A0E2E", "#E3123F", "#5A3FD0"), ("#1C2B6B", "#FDF5DF", "#FF7A5C", "#6FE0D0")]


def clown_hatch(rng, W, H, pal=None, melt=False):
    paper, ink, i2, i3 = _colors(rng, GRAVURE)
    doc, m = Doc(W, H, paper), min(W, H)
    doc.layer("Lines")
    k = Kit(doc, "Lines", ink)
    page = _page(W, H)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    st = 1 / rng.choice([90, 115, 140])
    R = 1.2 * math.hypot(X, Y)
    cache = {}

    def lines(a, w, step=1.0, bow=0.0):
        """Parallel lines over the page; bow bends them round the middle like on a globe."""
        key = (round(a, 2), w, step, bow)
        if key not in cache:
            S = []
            n = int(R / (st * step))
            for i in range(-n, n + 1):
                d = i * st * step
                pts = [(X / 2 + (t * R) * math.cos(a) - (d + bow * math.cos(t * 3)) * math.sin(a), Y / 2 + (t * R) * math.sin(a) + (d + bow * math.cos(t * 3)) * math.cos(a)) for t in ((-1, 1) if not bow else [z / 24 - 1 for z in range(49)])]
                S += pen(k, pts, st * step * w, False, False)
            cache[key] = _clip(_union(S), page, AND)
        return cache[key]
    kind = rng.choice(["rays", "lines", "plain", "waves"])
    cx, cy = X / 2, Y * 0.54
    if kind == "rays":
        for i in range(120):
            t = TAU * i / 120
            k.put(k.poly([(cx + 0.2 * math.cos(t), cy + 0.2 * math.sin(t)), (cx + 2 * math.cos(t - 0.012), cy + 2 * math.sin(t - 0.012)), (cx + 2 * math.cos(t + 0.012), cy + 2 * math.sin(t + 0.012))]), i3)
    elif kind == "lines":
        k.put(lines(0, 0.32, 1.6), i3)
    elif kind == "waves":
        k.put(lines(0.2, 0.36, 1.8, 0.06), i3)
    role = {"ink": 0, "face": 1, "red": 2, "hair": 3, "hat": 4, "a1": 5, "a2": 6}
    names = {r: "#0000%02X" % (i + 1) for r, i in role.items()}
    how = {names["hair"]: (0.9, 0.5, i2), names["hat"]: (-0.8, 0.55, ink), names["a1"]: (0.0, 0.5, i3), names["a2"]: (math.pi / 2, 0.45, i2), names["red"]: None}
    for x, y, s in _places(rng, X, Y):
        L = _parts(k, _spec(rng), x, y, s, names, 0.021 * s * m, rng if melt else None)
        whole = _merge([r for P, _c in L for r in P])
        k.put(_off(whole, 0.03 * s * m, pc.JT_ROUND), paper)
        for P, c in L:
            P = _clip(P, page, AND)
            if not P:
                continue
            if c == names["ink"]:
                k.put(P, ink)
                continue
            k.put(P, paper)
            if c == names["red"]:
                k.put(P, i2)
                T = _clip(lines(0.6, 0.4), P, AND)
                if T:
                    k.put(T, ink)
                continue
            if c in how:
                a, w, col = how[c]
                T = _clip(lines(a, w), P, AND)
                if T:
                    k.put(T, col)
            xs, ys = [u / SC / m for r in P for u, _ in r], [v / SC / m for r in P for _, v in r]
            r = max(max(xs) - min(xs), max(ys) - min(ys)) / 2
            if r > 0.05 * s:                                                  # crossed lines on the side away from the light
                sh = _clip(P, k.ell((min(xs) + max(xs)) / 2 - r * 0.28, (min(ys) + max(ys)) / 2 - r * 0.26, r * 1.02), SUB)
                sh2 = _clip(P, k.ell((min(xs) + max(xs)) / 2 - r * 0.5, (min(ys) + max(ys)) / 2 - r * 0.5, r * 1.2), SUB)
                for q, a in ((sh, -0.7), (sh2, 0.5)):
                    T = _clip(lines(a, 0.42), q, AND) if q else None
                    if T:
                        k.put(T, ink)
    title = "Clown Portrait In Engraved Line Style, Crosshatched Vintage Etching In Limited Ink Colors, Old Circus Bill Character Illustration"
    title = title.replace("Clown Portrait", "Melting Clown Portrait") if melt else title
    return doc, _out("melt_hatch" if melt else "clown_hatch", "Engraved Melting Clown" if melt else "Engraved Clown", title, ["Engraved Clown Portrait", "Crosshatched Vintage Clown", "Etching Style Clown"], "A clown portrait drawn with fine parallel and crossed lines, like an old engraving in two or three inks.", TAGS + ["engraving", "etching", "crosshatch", "vintage", "line art", "woodcut"], [ink, i2, i3], paper)


def clown_slices(rng, W, H, pal=None):
    C = _colors(rng, POP)
    doc, m = Doc(W, H, C[0]), min(W, H)
    doc.layer("Strips")
    k = Kit(doc, "Strips", C[2])
    page = _page(W, H)
    k.frame(0, 0, m, page)
    X, Y = W / m, H / m
    _ground(rng, k, X, Y, C[0], C[1], X / 2, Y * 0.54)
    L = []
    for x, y, s in _places(rng, X, Y):
        L += _parts(k, _spec(rng), x, y, s, _palette(C), 0.017 * s * m)
    whole = _merge([r for P, _c in L for r in P])
    way = rng.choice(["rows", "rows", "columns", "slant"])
    a = {"rows": 0.0, "columns": math.pi / 2, "slant": rng.choice([-0.4, 0.4])}[way]
    ca, sa = math.cos(a), math.sin(a)
    far = math.hypot(X, Y) / 2
    q = -far
    shift = lambda P, d, e=0.0: [[(int(u + (d * ca - e * sa) * m * SC), int(v + (d * sa + e * ca) * m * SC)) for u, v in r] for r in P]
    # only what can be seen of every part: hidden paint would shine through as a fine line along the cuts
    seen, over = [], []
    for P, c in reversed(L):
        V = _clip(P, _off(over, -0.002 * m), SUB) if over else P
        over = _merge(over + P)
        if V:
            seen.append((V, c))
    L = seen[::-1]
    inner = _off(whole, -0.002 * m)
    f, ph, amp = rng.uniform(4, 9), rng.uniform(0, 6), rng.uniform(0.04, 0.085)
    jump = rng.random() < 0.5
    while q < far:
        h = rng.uniform(0.02, 0.075) if jump else 0.03
        d = (rng.choice([-1, 1]) * rng.uniform(0.4, 1.0) * max(amp, 0.05) * 1.6 if rng.random() < 0.65 else 0.0) if jump else amp * math.sin(f * q + ph)
        B = _clip(k.poly([(X / 2 + u * ca - v * sa, Y / 2 + u * sa + v * ca) for u, v in ((-far, q), (far, q), (far, q + h + 0.004), (-far, q + h + 0.004))]), page, AND)
        q += h
        if not B:
            continue
        k.clip = B
        if abs(d) > 0.008:                                                    # coloured ghosts beside the strips that slipped
            for e, c in ((0.013, "#00E5FF"), (-0.013, "#FF1F6B")):
                k.put(_clip(shift(whole, d + e), shift(inner, d), SUB), c)
        for P, c in L:
            k.put(shift(P, d), c)
    k.clip = page
    title = "Glitch Clown Portrait Cut Into Shifted Strips, Distorted Pop Art Face With Red And Cyan Edges, Trippy Carnival Poster"
    return doc, _out("clown_slices", "Glitch Clown", title, ["Glitch Clown Portrait", "Sliced Pop Art Clown", "Distorted Clown Face"], "A bold clown portrait is cut into strips that have slipped sideways, with coloured edges.", TAGS + ["glitch", "sliced", "distorted", "trippy", "pop art", "strips"], [C[4], C[5], C[6], C[7]], C[0])


STYLES = {"clown_pop": "Pop art clown", "clown_cmyk": "CMYK clown print", "clown_dither": "Dithered clown", "clown_tiles": "Wall of clown faces", "clown_repeat": "One clown in many colors", "clown_melt": "Melting clown", "clown_hatch": "Engraved clown", "clown_slices": "Glitch clown (slipped strips)"}
GENERATORS = {k: globals()[k] for k in STYLES}
