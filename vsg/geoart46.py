"""stair_town   - a hillside that is nothing but stairs, doors, pools and people (isometric, own design)
shaded_ocean - sea animals between corals, flat bright shapes with soft dark edges (own design)"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge, _star
from .geoart21 import _start
from .geoart27 import _petal, _soft
from .geoart43 import _city
from .retro3d import seal

#        gap, whites, ink, plants, water, stone (7), bright things (5), light in doors, name
STEPS = [("#5B3A78", "#FFF4E8", "#2A1A40", "#6FBF8A", "#6FD0E8", ["#F2907A", "#F7B78A", "#E8708A", "#C878B0", "#F7D0A0", "#9A7AC8", "#F2A0B0"], ["#FF5A5F", "#3F8FD8", "#FFD04A", "#2FA89A", "#8A5AD0"], "#4A2A6A", "Rose"), ("#1F3A5F", "#FFF8E8", "#14243F", "#8FC86A", "#8FE0F0", ["#5FB0C8", "#8FD0C8", "#3F88B0", "#F7E0B0", "#6FC0A8", "#4F6FA8", "#B8E4D8"], ["#FF7A5A", "#2F5FA8", "#FFC93A", "#F2A0B8", "#7A5AC0"], "#1F3A5F", "Lagoon"),
         ("#6A2A2A", "#FFF2DC", "#3A1418", "#9AB84A", "#5FC0C8", ["#E8703A", "#F2A03A", "#D84A3A", "#F7C86A", "#B8404A", "#F7E0B0", "#E88A5A"], ["#2F9AA8", "#D8344A", "#FFD84A", "#5A8A3F", "#7A3F8A"], "#6A2430", "Canyon"), ("#2A2450", "#E8E4FF", "#151030", "#4FA89A", "#6FA8F8", ["#6A5AC0", "#8A6AD8", "#4A4AA0", "#B87AD0", "#5A78D0", "#E88AB8", "#3F3F88"], ["#FFD04A", "#FF6F8A", "#6FE0D0", "#FFA04A", "#B0A0FF"], "#FFD97A", "Moonlight"),
         ("#D8D0E8", "#FFFFFF", "#3A3560", "#9AD0A0", "#B0E4F4", ["#FFC8C0", "#FFE4B8", "#C8E4F4", "#D8CCF4", "#C4ECD4", "#FFD8E4", "#F4ECE0"], ["#F2788A", "#6FA8E8", "#FFD06A", "#7FC8A8", "#A890E0"], "#6A5FA0", "Pastel")]

FROST = [("#1C2450", "#F4F8FF", "#121838", "#3F8A78", "#BFE4F8", ["#4A5AA8", "#6A6AC0", "#8A5AA8", "#3F7AA8", "#A86A98", "#5A80C0", "#C88A7A"], ["#F0404E", "#5FA8F0", "#FFD04A", "#3FB07A", "#C070C8"], "#FFD97A", "Snowy Night"), ("#7F92B4", "#FFFFFF", "#26304F", "#3F8F6A", "#C8ECFA", ["#D88A7A", "#E8B87A", "#8FB0CC", "#C88AA0", "#7FB0A0", "#E8D0B0", "#A898C8"], ["#D8303A", "#2F6FB0", "#F7C23A", "#1F8A5A", "#A0508A"], "#FFE08A", "Snowy Day"), ("#3A1E4A", "#F0ECFF", "#22102E", "#4A8A7A", "#C4DCFA", ["#8A4A8A", "#B85A7A", "#6A4AA0", "#D87A6A", "#5A5AA8", "#A06AB0", "#E8A070"], ["#FF5A5F", "#6FB0F0", "#FFD04A", "#4FBF8A", "#D080E0"], "#FFD070", "Snowy Dusk")]


def _stairs(rng, W, H, snow=False):
    def scene(ns):
        k, I, F, B, add, folk, acc, ink, v, ch = ns.k, ns.I, ns.F, ns.B, ns.add, ns.folk, ns.acc, ns.ink, ns.v, ns.ch
        sh, lt, stack, flat, walls, lawn, water, glass, white, pt = ns.sh, ns.lt, ns.stack, ns.flat, ns.walls, ns.lawn, ns.water, ns.glass, ns.walk, ns.pt
        X, Y, s = ns.X, ns.Y, ns.s
        D, u = 1.55, 0.62                                                     # width of a cell, height of a level
        ph = [v(0, TAU) for _ in range(6)]
        fr = [v(0.35, 0.6) for _ in range(6)]
        N = 26
        lev, kind = {}, {}
        ground = lambda i, j: -0.62 * (i + j) + 1.5 * math.sin(fr[0] * i + ph[0]) + 1.5 * math.sin(fr[1] * j + ph[1]) + 1.1 * math.sin(fr[2] * (i - j) + ph[2])
        for i in range(-N, N + 1):
            for j in range(-N, N + 1):
                lev[(i, j)] = round(ground(i // 2 * 2 + 0.5, j // 2 * 2 + 0.5))      # flat pieces two by two
        for _ in range(60):                                                   # towers
            i, j = rng.randrange(-N, N), rng.randrange(-N, N)
            up = ch([2, 3, 3, 4])
            for a in range(ch([1, 2])):
                for b in range(ch([1, 2])):
                    if (i + a, j + b) in lev:
                        lev[(i + a, j + b)] += up
        # stairs where the ground drops by one to three levels
        for i in range(-N + 1, N):
            for j in range(-N + 1, N):
                if any(kind.get(q) for q in ((i - 1, j), (i, j - 1), (i - 1, j - 1), (i - 1, j + 1))):
                    continue
                here = lev[(i, j)]
                for w, nb, sd in (("x", (i + 1, j), ((i, j - 1), (i, j + 1))), ("y", (i, j + 1), ((i - 1, j), (i + 1, j)))):
                    dz = here - lev[nb]
                    if 1 <= dz <= 3 and rng.random() < 0.55:
                        kind[(i, j)] = (w, dz)
                        break
        tone = lambda i, j: walls[int((math.sin(0.42 * (i // 2) + ph[3]) + math.sin(0.5 * (j // 2) + ph[4]) + 2.0) * 1.74) % len(walls)]
        foot = lambda q, l_: lev.get(q, l_) - (kind[q][1] if q in kind else 0)  # how far down a neighbour reaches
        see = []
        for (i, j), l_ in lev.items():
            x, y, z = i * D, j * D, l_ * u
            P = [I.p(x + a, y + b, z + q) for a in (0, D) for b in (0, D) for q in (-3, 1)]
            if max(p[0] for p in P) > 0 and min(p[0] for p in P) < X and max(p[1] for p in P) > 0 and min(p[1] for p in P) < Y:
                see.append((i, j))
        def faces(x, y, z, low, c, what, i, j, fx, fy, l_):
            # doors, windows, arches on the two faces
            for on, fl in (("y", fy), ("x", fx)):
                ht = (l_ - fl) * u
                e = (y if on == "y" else x) + D
                m0 = (x if on == "y" else y) + D / 2
                zf = fl * u
                cc = c if on == "y" else sh(c, 0.34)
                R = lambda a, b, w_, h_, col, g=0.004, arch=True, lw=0.8: F([pt(on, e, a - w_, b, g), pt(on, e, a + w_, b, g)] + ([pt(on, e, a + w_ * math.cos(math.pi * q / 14), b + h_ + w_ * math.sin(math.pi * q / 14), g) for q in range(15)] if arch else [pt(on, e, a + w_, b + h_, g), pt(on, e, a - w_, b + h_, g)]), col, lw > 0, lw or 1)
                t = (i * 7 + j * 13 + (3 if on == "x" else 0)) % 10
                blocked = kind.get((i, j + 1) if on == "y" else (i + 1, j))
                if ht > 1.2 and t < 6 and not blocked:                    # a door on the floor in front
                    R(m0, zf, 0.36, 0.62, lt(cc, 0.4), 0.004)
                    R(m0, zf, 0.27, 0.62, glass if t < 3 else acc[t % 5], 0.006)
                    if t >= 3:
                        I.line([pt(on, e, m0, zf, 0.008), pt(on, e, m0, zf + 0.88, 0.008)], 0.8)
                    if ht > 2.4:
                        for q in range(int((ht - 1.35) / 1.0)):
                            for a in (-0.36, 0.36):
                                R(m0 + a, zf + 1.4 + 1.0 * q, 0.17, 0.32, glass, 0.005)
                elif ht > 1.2 and what == "pool" and t < 9:               # water runs over
                    F([pt(on, e, m0 - 0.34, zf, 0.004), pt(on, e, m0 + 0.34, zf, 0.004), pt(on, e, m0 + 0.34, zf + ht, 0.004), pt(on, e, m0 - 0.34, zf + ht, 0.004)], water if on == "y" else sh(water, 0.12), lw=0.7)
                    for a in (-0.2, 0.0, 0.2):
                        I.line([pt(on, e, m0 + a, zf + 0.1 + abs(a), 0.006), pt(on, e, m0 + a, zf + ht - 0.15, 0.006)], 1.1, WHITE)
                elif ht > 0.9 and t < 8 and not blocked:
                    for q in range(max(1, int((ht - 0.2) / 0.95))):
                        for a in (-0.38, 0.38):
                            R(m0 + a, zf + 0.35 + 0.95 * q, 0.17, 0.3, glass if (q + t) % 2 else acc[(t + q) % 5], 0.005)
                elif ht > 0.5 and not blocked:
                    for q in range(3):
                        F([pt(on, e, m0 - D / 2, zf + ht * (q + 0.35) / 3, 0.004), pt(on, e, m0 + D / 2, zf + ht * (q + 0.35) / 3, 0.004), pt(on, e, m0 + D / 2, zf + ht * (q + 0.7) / 3, 0.004), pt(on, e, m0 - D / 2, zf + ht * (q + 0.7) / 3, 0.004)], lt(cc, 0.22), False)

        busy = 0
        for i, j in see:
            l_, x, y = lev[(i, j)], i * D, j * D
            z = l_ * u
            fx, fy = lev.get((i + 1, j), l_), lev.get((i, j + 1), l_)         # what lies in front
            low = min(foot((i + 1, j), l_), foot((i, j + 1), l_), l_) * u - 0.02
            c = tone(i, j)
            st = kind.get((i, j))
            if st:
                w, dz = st
                n = 4 * dz
                zb = z - dz * u
                if low < zb:
                    add(x, y, low, x + D, y + D, zb, lambda x=x, y=y, low=low, zb=zb, c=c: B(x, y, low, D, D, zb - low, c, top=lt(c, 0.3)))

                def steps(x=x, y=y, z=z, zb=zb, n=n, w=w, c=c, dz=dz):
                    hh = dz * u
                    cs = lt(c, 0.12)
                    if w == "x":
                        prof = [(x, zb)] + [p for q in range(n) for p in ((x + D * q / n, z - hh * (q + 0.0) / n - 0.0), (x + D * (q + 1) / n, z - hh * q / n))] + [(x + D, zb)]
                        F([(a, y + D, b) for a, b in prof], cs, lw=0.8)
                        for q in range(n):
                            a0, a1, b0, b1 = x + D * q / n, x + D * (q + 1) / n, z - hh * q / n, z - hh * (q + 1) / n
                            F([(a0, y, b0), (a1, y, b0), (a1, y + D, b0), (a0, y + D, b0)], WHITE if snow else lt(c, 0.55), lw=0.45)
                            F([(a1, y, b0), (a1, y + D, b0), (a1, y + D, b1), (a1, y, b1)], sh(c, 0.3), lw=0.45)
                    else:
                        prof = [(y, zb)] + [p for q in range(n) for p in ((y + D * q / n, z - hh * q / n), (y + D * (q + 1) / n, z - hh * q / n))] + [(y + D, zb)]
                        F([(x + D, a, b) for a, b in prof], sh(c, 0.3), lw=0.8)
                        for q in range(n):
                            a0, a1, b0, b1 = y + D * q / n, y + D * (q + 1) / n, z - hh * q / n, z - hh * (q + 1) / n
                            F([(x, a0, b0), (x + D, a0, b0), (x + D, a1, b0), (x, a1, b0)], WHITE if snow else lt(c, 0.55), lw=0.45)
                            F([(x, a1, b0), (x + D, a1, b0), (x + D, a1, b1), (x, a1, b1)], cs, lw=0.45)
                add(x, y, zb, x + D, y + D, z - 0.02 if dz > 1 else zb + 0.05, steps)
                if snow and dz >= 2 and rng.random() < 0.45:                  # down on a sled
                    q = n // 2
                    px, py = (x + D * 0.5, y + D * 0.5)
                    zz = z - dz * u * 0.42

                    def sled(px=px, py=py, zz=zz, w=w, sc=ch(acc)):
                        d = (0.45, 0.0) if w == "x" else (0.0, 0.45)
                        sl = dz * u / D
                        for e in (-0.14, 0.14):
                            o = (0, e) if w == "x" else (e, 0)
                            I.line([(px - d[0] + o[0], py - d[1] + o[1], zz + 0.45 * sl + 0.05), (px + d[0] + o[0], py + d[1] + o[1], zz - 0.45 * sl + 0.05), (px + 1.25 * d[0] + o[0], py + 1.25 * d[1] + o[1], zz - 0.45 * sl + 0.16)], 2.4, sc)
                        a, b = (d[0] * 0.9, 0.18) if w == "x" else (0.18, d[1] * 0.9)
                        F([(px - a, py - b, zz + (0.4 * sl if w != "x" else 0.4 * sl) + 0.14), (px + a, py - b, zz + ((-0.4 if w == "x" else 0.4) * sl) + 0.14), (px + a, py + b, zz - 0.4 * sl + 0.14), (px - a, py + b, zz + ((0.4 if w == "x" else -0.4) * sl) + 0.14)], ns.wood)
                    add(px - 0.3, py - 0.3, z + 0.001, px + 0.2, py + 0.2, z + 0.01, sled)
                    folk(px + 0.12, py + 0.12, "sit", z + 0.0, h=1.0, extra=None, floor=WHITE, lift=zz - z + 0.02)
                elif rng.random() < 0.62:                                     # somebody on the way
                    q = rng.randrange(n)
                    a = D * (q + 0.5) / n
                    zz = z - dz * u * q / n
                    px, py = (x + a, y + D * v(0.35, 0.65)) if w == "x" else (x + D * v(0.35, 0.65), y + a)
                    if (i + 1, j) in lev:
                        folk(px, py, ch(["walk", "walk", "run", "walk", "phone", "sit"]), zz + 0.001, h=1.0, extra=ch([None, "bag", "pack"]), hold=ch([None, None, "box", "umbrella", "balloons"]), floor=lt(c, 0.55))
                        busy += 1
                continue
            what = ch(["plain"] * 9 + ["pool", "pool", "lawn", "lawn", "tiles", "tiles"])
            top = WHITE if snow and what != "pool" else lt(c, 0.42) if what in ("plain", "tiles") else water if what == "pool" else lawn

            def block(x=x, y=y, z=z, low=low, c=c, top=top, what=what, i=i, j=j, fx=fx, fy=fy, l_=l_):
                B(x, y, low, D, D, z - low, c, top=WHITE if snow else lt(c, 0.42))
                if snow and what != "pool":                                   # snow hangs over the edges
                    for on in ("y", "x"):
                        e, m0 = (y if on == "y" else x) + D, x if on == "y" else y
                        if z - low < 0.3:
                            continue
                        E = smooth([(m0 + D * q / 8, z - 0.1 - 0.07 * abs(math.sin(q * 1.1 + i * 1.7 + j)) - 0.06 * (q % 3 == 0)) for q in range(9)], False, 4)
                        F([pt(on, e, m0, z, 0.012), *[pt(on, e, a, b, 0.012) for a, b in E], pt(on, e, m0 + D, z, 0.012)], WHITE if on == "y" else "#D6E2F6", lw=0.6)
                    if what == "tiles":                                       # tracks
                        for q in range(5):
                            for g in (0, 1):
                                I.disc((x + 0.25 + 0.24 * q, y + 0.7 + 0.16 * g + 0.08 * math.sin(q), z), 0.045, "z", "#C8D6EE", False)
                    return faces(x, y, z, low, c, what, i, j, fx, fy, l_)
                if what == "tiles":
                    for a in range(4):
                        for b in range(4):
                            if (a + b) % 2:
                                F([(x + D * a / 4, y + D * b / 4, z), (x + D * (a + 1) / 4, y + D * b / 4, z), (x + D * (a + 1) / 4, y + D * (b + 1) / 4, z), (x + D * a / 4, y + D * (b + 1) / 4, z)], lt(c, 0.12), False)
                elif what != "plain":
                    e = 0.13
                    F([(x + e, y + e, z), (x + D - e, y + e, z), (x + D - e, y + D - e, z), (x + e, y + D - e, z)], top, lw=0.8)
                    if what == "pool":
                        F([(x + e, y + e, z), (x + D - e, y + e, z), (x + D - e, y + e + 0.12, z), (x + e + 0.12, y + e + 0.12, z), (x + e + 0.12, y + D - e, z), (x + e, y + D - e, z)], sh(water, 0.22), False)
                        for q in (0.55, 0.85, 1.12):
                            I.line([(x + 0.45 + 0.13 * p, y + q + 0.045 * (p % 2), z) for p in range(6)], 0.9, WHITE)
                faces(x, y, z, low, c, what, i, j, fx, fy, l_)
            add(x, y, low, x + D, y + D, z, block)
            # who and what stands here
            if snow and what in ("lawn", "pool", "tiles"):
                t = rng.random()
                if what == "lawn":
                    ns.tree(x + 0.5, y + 0.5, v(0.85, 1.15), z)
                    if t < 0.35:
                        ns.snowman(x + 1.1, y + 1.05, 0.72, z)
                elif what == "pool":
                    folk(x + 0.55, y + 0.6, ch(["skate", "skate", "dance", "yoga"]), z, extra=None, shoe=WHITE, floor=water)
                    if t < 0.5:
                        folk(x + 1.05, y + 1.05, ch(["skate", "cheer"]), z, extra=None, shoe=WHITE, floor=water, kid=True)
                elif t < 0.4:
                    ns.snowman(x + 0.8, y + 0.8, v(0.8, 1.0), z)
                    folk(x + 1.25, y + 0.95, ch(["hug", "point", "cheer"]), z, kid=True, extra=None, floor=WHITE, f=-I.way)
                elif t < 0.6:
                    for q in range(3):
                        ns.gift(x + 0.3 + 0.42 * (q % 2), y + 0.4 + 0.44 * (q // 2), acc[q], WHITE, 0.34, 0.3, z)
                else:
                    folk(x + 0.8, y + 0.8, ch(["walk", "wave", "carry"]), z, hold=ch(["gift", None, "box"]), floor=WHITE)
                continue
            fl = WHITE if snow else lt(c, 0.42) if what in ("plain", "tiles") else top
            hill = l_ - max(lev.get((i - 1, j), l_), lev.get((i, j - 1), l_))
            t = rng.random()
            if what == "lawn":
                ns.tree(x + 0.5, y + 0.5, v(0.75, 1.0), z, kind=ch(["round", "fir"]))
                if t < 0.4:
                    folk(x + 1.05, y + 1.1, ch(["read", "yoga", "sit", "photo"]), z, floor=lawn, extra=None)
            elif what == "pool":
                if t < 0.55:
                    ns.gift if False else folk(x + D - 0.14, y + 0.5, ch(["stand", "photo", "drink"]), z, wear="shorts", extra=None, floor=lt(c, 0.42)) if fx == l_ else None
            elif hill >= 2 and t < 0.6:                                       # on top of a tower: a dome, a flag, a telescope
                if t < 0.3:
                    def dome(x=x, y=y, z=z, dc=ch(acc)):
                        I.tube((x + D / 2, y + D / 2, z), 0.5, 0.16, "z", white)
                        T, L, C = flat(x + D / 2, y + D / 2, z + 0.16, 1.0)
                        A = T([(-0.5, 0.0)] + [(0.5 * math.cos(math.pi - math.pi * q / 24), 0.62 * math.sin(math.pi * q / 24)) for q in range(25)] + [(0.5 * math.cos(math.pi * q / 12), -0.24 * math.sin(math.pi * q / 12)) for q in range(13)])
                        stack([(L([(0, 0.6), (0, 0.95)], 0.05), white), (C(0, 0.98, 0.07), acc[2]), (A, dc)])
                        sd = _clip(A, C(-0.16, 0.1, 0.52, 0.62), pc.CT_DIFFERENCE)
                        if sd:
                            k.put(sd, sh(dc, 0.2))
                    add(x + 0.2, y + 0.2, z, x + D - 0.2, y + D - 0.2, z + 1.2, dome)
                else:
                    def flag(x=x, y=y, z=z, dc=ch(acc)):
                        T, L, C = flat(x + 0.4, y + 0.4, z, 1.0)
                        k.put(L([(0, 0), (0, 1.8)], 0.07), ink)
                        stack([(T(smooth([(0.03, 1.8), (0.3, 1.88), (0.6, 1.74), (0.85, 1.82), (0.85, 1.36), (0.6, 1.28), (0.3, 1.42), (0.03, 1.34)], True, 5)), dc)])
                    add(x + 0.35, y + 0.35, z, x + 0.45, y + 0.45, z + 1.9, flag)
                    folk(x + 1.0, y + 0.95, ch(["wave", "photo", "point", "cheer"]), z, floor=fl)
            elif t < 0.5:
                folk(x + D * v(0.3, 0.7), y + D * v(0.3, 0.7), ch(["walk", "walk", "stand", "wave", "phone", "photo", "guitar", "sweep", "dance", "hug", "sing", "wheel", "scoot", "carry"]), z, kid=rng.random() < 0.18, floor=fl, hold=ch([None] * 5 + ["box", "flowers", "balloons", "umbrella", "ice"]))
            elif t < 0.58:
                ns.dog(x + 0.8, y + 0.8, z)
            elif t < 0.68:
                def pot(x=x, y=y, z=z, pc_=ch(acc), g=lawn):
                    T, L, C = flat(x + 0.45, y + 0.45, z, 0.75)
                    stack([(C(-0.16, 0.62, 0.24), g), (C(0.18, 0.6, 0.22), lt(g, 0.15)), (C(0.0, 0.8, 0.24), lt(g, 0.08)), (T([(-0.24, 0.42), (0.24, 0.42), (0.16, 0), (-0.16, 0)]), pc_)])
                add(x + 0.3, y + 0.3, z, x + 0.6, y + 0.6, z + 0.8, pot)
            elif t < 0.74:
                add(x + 0.3, y + 0.5, z, x + 1.3, y + 0.85, z + 0.34, lambda x=x, y=y, z=z: (B(x + 0.3, y + 0.5, z, 1.0, 0.35, 0.28, sh(ns.wood, 0.3)), B(x + 0.3, y + 0.5, z + 0.28, 1.0, 0.35, 0.06, ns.wood)))
                folk(x + 0.75, y + 0.98, "sit", z, extra=None, hold=ch([None, "ice"]), floor=fl)
        I.flush()
        seal(ns.doc, W, H)
        if snow:
            for _ in range(int(170 * X * Y)):
                k.put(k.ell(v(0, X), v(0, Y), ch([0.0016, 0.0022, 0.003])), WHITE)
            title = "Isometric Winter Town Made Of Stairs And Towers In The Snow, People With Sleds, Skates And Snowmen, Cozy Holiday Illustration"
            return ns.doc, _out("stair_snow", "Snowy Town Of Stairs (%s)" % ns.name, title, ["Snowy Isometric Town", "Winter Holiday Scene", "Tiny People In The Snow"], "Snow lies on every step, lights are on in the doors, and people skate, sled and build snowmen.",
                                ["winter", "snow", "stairs", "isometric", "town", "people", "sled", "ice skating", "snowman", "christmas", "holiday", "architecture", "cozy"], [*walls[:3], acc[0]], ns.road)
        title = "Isometric Hillside Town Made Of Stairs, Doors, Pools And Towers With People Walking Everywhere, Colorful Architecture Illustration"
        return ns.doc, _out("stair_town", "Town Of Stairs (%s)" % ns.name, title, ["Isometric Stairs And Towers", "Dreamy Architecture", "Tiny People On Steps"], "Steps lead to doors, pools and towers, and people are on their way everywhere.",
                            ["stairs", "isometric", "architecture", "steps", "town", "people", "labyrinth", "tower", "dream", "doors", "geometric", "colorful", "maze"], [*walls[:3], acc[0]], ns.road)
    return _city(rng, W, H, pals=FROST if snow else STEPS, zoom=1.05, scene=scene, theme="winter" if snow else None)


def stair_town(rng, W, H, pal=None):
    return _stairs(rng, W, H)


def stair_snow(rng, W, H, pal=None):
    return _stairs(rng, W, H, True)


# ---------------------------------------------------------------- under water
#        deep water, light above, plants (4), whites, bright colours (5), sand
SEA = [("#061A33", "#4FC8D8", ["#1FA08A", "#2F6FC0", "#7A4FC0", "#1F7F9A"], "#FFF6E4", ["#FF6A4A", "#FFC62E", "#FF5FA0", "#4FC8F0", "#FF9A2E"], "#E8B878"), ("#1C1040", "#C85AA0", ["#7A3FB8", "#2F8FA8", "#C04F9A", "#3F5FC8"], "#FFEDE4", ["#FF7A4A", "#FFD23F", "#FF6FB0", "#5FD8E0", "#FFA05A"], "#D89AB0"), ("#06302F", "#7AD0A8", ["#2FA86A", "#1F8F8F", "#8FB83F", "#2F7FA0"], "#FFF6DC", ["#FF6F4A", "#FFC92E", "#F2789A", "#5FC8E8", "#F2902E"], "#E8C88A"),
       ("#0B1030", "#3F7FD8", ["#C8405A", "#2F6FA8", "#E8702E", "#5A3FA0"], "#FFF0DC", ["#FF5A4A", "#FFC21A", "#FF7FA8", "#3FB8D8", "#FF8A2E"], "#C87A4A"), ("#D8F0F0", "#FFD9A0", ["#1F8F8A", "#2F6FA8", "#5FA87A", "#C8587A"], "#FFFFFF", ["#F2553A", "#F5B01C", "#E8608A", "#2F8FD0", "#F28A2E"], "#F2CF9A")]


def shaded_ocean(rng, W, H, pal=None):
    bg, light, greens, white, br, sand = _colors(rng, SEA)
    doc, k, X, Y, m = _start(W, H, bg)
    v, ch = rng.uniform, rng.choice
    day = luminance(bg) > 0.4
    dk = "#0A2438" if day else bg
    S = (lambda P, c, a=0.8, s=0.05, to=0.88, light=0.0: _soft(k, P, c, dk, a, s, to, None, light))
    fix = lambda R: _merge([r if pc.Orientation(r) else r[::-1] for r in R])
    pick = lambda *no: ch([c for c in br if c not in no])

    def loc(x, y, r, a=0.0, f=1):
        q = lambda pts: [(x + f * p * r, y + w * r) for p, w in _rot(pts, a)]
        M = lambda pts, n=10: k.poly(q(smooth(pts, True, n)))
        T = lambda pts: k.poly(q(pts))
        L = lambda pts, w, n=10: fix(pen(k, q(smooth(pts, False, n)), w * r))
        C = lambda p, w, g, g2=None: k.poly(q([(p + g * math.cos(TAU * i / 72), w + (g2 or g) * math.sin(TAU * i / 72)) for i in range(72)]))
        return M, T, L, C, (0.8 if f > 0 else math.pi - 0.8)

    def taper(x, y, r, f, pts, w0, w1, n=14, a=0.0):
        """A limb that gets thinner, as one shape."""
        Q = smooth(pts, False, n)
        m_ = len(Q)
        up, lo = [], []
        for i in range(m_):
            (ax, ay), (bx, by) = Q[max(0, i - 1)], Q[min(m_ - 1, i + 1)]
            d = math.hypot(bx - ax, by - ay) or 1e-6
            w = (w0 + (w1 - w0) * i / (m_ - 1)) / 2
            up.append((Q[i][0] - (by - ay) / d * w, Q[i][1] + (bx - ax) / d * w))
            lo.append((Q[i][0] + (by - ay) / d * w, Q[i][1] - (bx - ax) / d * w))
        e = Q[-1]
        th = math.atan2(Q[-1][1] - Q[-3][1], Q[-1][0] - Q[-3][0])
        cap = [(e[0] + w1 / 2 * math.cos(th + math.pi / 2 - math.pi * i / 8), e[1] + w1 / 2 * math.sin(th + math.pi / 2 - math.pi * i / 8)) for i in range(9)]
        return fix(k.poly([(x + f * p * r, y + q * r) for p, q in _rot(up + cap + lo[::-1], a)]))

    def eye(C, p, q, g, c="#FFFFFF"):
        k.put(C(p, q, g), c)
        k.put(C(p + 0.08 * g, q, g * 0.64), "#0E0C18")
        k.put(C(p + g * 0.28, q - g * 0.32, g * 0.22), WHITE)

    # ---------------------------------------------------------------- animals, about two units wide
    def whale(x, y, r, f):
        M, T, L, C, a = loc(x, y, r * 1.12, v(-0.12, 0.12), f)
        c = br[3]
        for P in ([(-1.12, -0.18), (-1.38, -0.62), (-1.82, -0.86), (-1.72, -0.42), (-1.3, -0.05)], [(-1.12, -0.18), (-1.42, 0.0), (-1.86, 0.14), (-1.58, -0.3), (-1.2, -0.3)]):
            S(M(P), c, a, 0.14 * r)
        A = M([(1.3, 0.02), (1.12, -0.52), (0.5, -0.78), (-0.3, -0.6), (-1.0, -0.26), (-1.28, -0.2), (-1.2, 0.02), (-0.6, 0.42), (0.2, 0.66), (0.95, 0.52)])
        S(A, c, a, 0.34 * r, 0.85, 0.25)
        Be = _clip(A, M([(1.4, 0.12), (0.8, 0.2), (0.1, 0.18), (-0.6, 0.3), (-0.4, 0.8), (0.5, 0.95), (1.3, 0.7)]), AND)
        S(Be, white, a, 0.2 * r, 0.55)
        for q in range(4):
            k.put(_clip(L([(1.2 - 0.05 * q, 0.26 + 0.09 * q), (0.4, 0.3 + 0.09 * q), (-0.45, 0.34 + 0.05 * q)], 0.02), Be, AND), mix(white, dk, 0.35))
        S(M([(0.3, 0.22), (0.02, 0.4), (-0.22, 0.86), (0.12, 0.86), (0.56, 0.4)]), mix(c, dk, 0.12), a, 0.14 * r, 0.8, 0.2)
        eye(C, 0.78, 0.0, 0.1)
        k.put(L([(1.27, 0.1), (1.05, 0.2), (0.82, 0.2)], 0.03), dk)
        for p in (-0.3, 0.0, 0.3):                                            # a fountain
            S(L([(0.42, -0.82), (0.42 + p * 0.6, -1.12), (0.42 + p * 1.3, -1.12 + abs(p) * 0.3)], 0.09), mix(br[3], WHITE, 0.55), a, 0.03 * r, 0.4)

    def octopus(x, y, r, f):
        M, T, L, C, a = loc(x, y, r, 0, f)
        c = ch([br[0], br[2], br[4]])
        arms = [[(-0.3, 0.1), (-0.8, 0.0), (-1.1, 0.42), (-1.34, 0.2), (-1.2, -0.06)], [(0.3, 0.1), (0.8, 0.02), (1.12, 0.46), (1.36, 0.2), (1.2, -0.06)], [(-0.24, 0.2), (-0.66, 0.44), (-0.72, 0.86), (-1.08, 0.94), (-1.12, 0.68)], [(0.24, 0.2), (0.66, 0.44), (0.74, 0.86), (1.1, 0.92), (1.12, 0.66)], [(-0.12, 0.25), (-0.3, 0.66), (-0.16, 1.0), (-0.42, 1.12)], [(0.12, 0.25), (0.32, 0.66), (0.2, 1.0), (0.46, 1.12)]]
        for i, q in enumerate(arms):
            A = taper(x, y, r, f, q, 0.34, 0.1)
            S(A, mix(c, dk, 0.14 if i < 2 else 0.0), a, 0.1 * r, 0.8, 0.15)
            Q = smooth(q, False, 10)
            for j in range(6, len(Q) - 1, 4):
                g = 0.055 * (1 - 0.6 * j / len(Q))
                k.put(C(Q[j][0], Q[j][1] + g * 0.6, g), mix(c, WHITE, 0.5))
        S(M([(0, -1.12), (-0.56, -0.92), (-0.72, -0.36), (-0.5, 0.16), (-0.44, 0.4), (0, 0.5), (0.44, 0.4), (0.5, 0.16), (0.72, -0.36), (0.56, -0.92)]), c, a, 0.32 * r, 0.85, 0.25)
        for p, q, g in ((-0.36, -0.74, 0.1), (0.05, -0.88, 0.08), (0.36, -0.66, 0.07)):
            k.put(C(p, q, g, g * 0.8), mix(c, dk, 0.25))
        for e in (-0.24, 0.24):
            eye(C, e, -0.08, 0.17)
        k.put(L([(-0.13, 0.24), (0, 0.3), (0.13, 0.24)], 0.035), dk)

    def turtle(x, y, r, f):
        M, T, L, C, a = loc(x, y, r, v(-0.25, 0.05), f)
        c, c2 = greens[2] if luminance(greens[2]) > 0.12 else br[1], pick(br[3])
        for P in ([(0.42, 0.3), (0.62, 0.66), (0.4, 1.12), (0.16, 1.02), (0.1, 0.5)], [(-0.5, 0.36), (-0.82, 0.72), (-1.1, 0.72), (-0.86, 0.36)], [(0.45, -0.32), (0.72, -0.62), (0.56, -0.98), (0.3, -0.8), (0.18, -0.42)], [(-0.85, -0.1), (-1.18, -0.02), (-0.9, 0.12)]):
            S(M(P), mix(br[1], greens[0], 0.35), a, 0.16 * r)
        S(M([(0.72, -0.2), (1.12, -0.36), (1.4, -0.14), (1.36, 0.14), (1.08, 0.24), (0.72, 0.18)]), mix(br[1], greens[0], 0.35), a, 0.16 * r, 0.8, 0.2)
        A = M([(0.86, 0.0), (0.6, -0.5), (0.0, -0.68), (-0.62, -0.5), (-0.96, 0.0), (-0.62, 0.46), (0.0, 0.62), (0.6, 0.48)])
        S(A, c2, a, 0.3 * r, 0.85, 0.2)
        for i in range(-2, 3):
            for j in range(-2, 3):
                p, q = 0.42 * i + 0.21 * (j % 2), 0.36 * j
                H_ = _clip(k.poly([(x + f * u * r, y + w * r) for u, w in [(p + 0.19 * math.cos(TAU * t / 6 + 0.52), q + 0.19 * math.sin(TAU * t / 6 + 0.52)) for t in range(6)]]), A, AND)
                if H_:
                    S(H_, mix(c, c2, 0.15), a, 0.07 * r, 0.6)
        eye(C, 1.14, -0.1, 0.09)
        k.put(L([(1.37, 0.06), (1.24, 0.1), (1.12, 0.08)], 0.028), dk)

    def jelly(x, y, r, f):
        M, T, L, C, a = loc(x, y, r, v(-0.15, 0.15), f)
        c, c2 = rng.sample([br[2], br[3], br[4], br[1]], 2)
        for i in range(7):
            p = -0.56 + 0.187 * i
            S(L([(p, -0.1), (p + 0.12, 0.3), (p - 0.08, 0.7), (p + 0.08, 1.0 + 0.14 * (i % 3))], 0.05 if i % 2 else 0.1), c2 if i % 2 else mix(c, WHITE, 0.25), a, 0.03 * r, 0.6)
        for i in range(6):
            S(C(-0.6 + 0.24 * i, -0.12, 0.16, 0.14), c2, a, 0.07 * r)
        S(M([(-0.82, -0.14), (-0.76, -0.66), (-0.36, -1.02), (0.0, -1.1), (0.36, -1.02), (0.76, -0.66), (0.82, -0.14), (0.4, -0.2), (0.0, -0.22), (-0.4, -0.2)]), c, a, 0.3 * r, 0.8, 0.35)
        for p, q, g in ((-0.36, -0.72, 0.09), (0.0, -0.86, 0.07), (0.34, -0.68, 0.08), (-0.06, -0.58, 0.06)):
            k.put(C(p, q, g), mix(c, WHITE, 0.5))

    def fish(x, y, r, f):
        M, T, L, C, a = loc(x, y, r, 0, f)
        c, c2 = rng.sample([br[0], br[1], br[2], br[4]], 2)
        S(M([(-0.62, 0), (-1.05, -0.5), (-1.28, -0.42), (-1.08, 0.0), (-1.28, 0.42), (-1.05, 0.5)]), c2, a, 0.16 * r)
        S(M([(0.3, -0.5), (-0.2, -1.12), (-0.62, -0.98), (-0.55, -0.3)]), c2, a, 0.18 * r)
        S(M([(0.2, 0.5), (-0.24, 1.0), (-0.56, 0.86), (-0.5, 0.3)]), c2, a, 0.18 * r)
        A = M([(1.06, 0.02), (0.7, -0.46), (0.1, -0.66), (-0.5, -0.4), (-0.8, 0.0), (-0.5, 0.42), (0.1, 0.66), (0.7, 0.46)])
        S(A, c, a, 0.28 * r, 0.85, 0.25)
        for b in (0.42, -0.02, -0.42):
            S(_clip(A, M([(b - 0.02, -0.9), (b + 0.13, -0.9), (b + 0.2, 0), (b + 0.13, 0.9), (b - 0.02, 0.9), (b + 0.05, 0)]), AND), white, a, 0.06 * r, 0.6)
        S(M([(0.12, 0.08), (-0.22, 0.02), (-0.3, 0.34), (0.0, 0.36)]), c2, a, 0.1 * r)
        eye(C, 0.76, -0.12, 0.14)
        k.put(L([(1.02, 0.12), (0.92, 0.2), (0.8, 0.2)], 0.035), dk)

    def puffer(x, y, r, f):
        M, T, L, C, a = loc(x, y, r * 0.95, 0, f)
        c = br[1]
        for i in range(22):
            t = TAU * i / 22
            p, q = math.cos(t), math.sin(t)
            S(T([(0.72 * p - 0.09 * q, 0.68 * q + 0.09 * p), (1.0 * p, 0.95 * q), (0.72 * p + 0.09 * q, 0.68 * q - 0.09 * p)]), mix(c, WHITE, 0.3), a, 0.05 * r)
        S(M([(-0.7, 0), (-1.12, -0.3), (-1.22, 0), (-1.12, 0.3)]), br[4], a, 0.12 * r)
        A = C(0, 0, 0.8, 0.74)
        S(A, c, a, 0.32 * r, 0.8, 0.25)
        S(_clip(A, C(0.1, 0.62, 0.8, 0.5), AND), white, a, 0.18 * r, 0.5)
        for p, q in ((-0.42, -0.36), (-0.12, -0.5), (-0.5, -0.02), (-0.16, -0.16)):
            k.put(C(p, q, 0.075), mix(br[4], dk, 0.25))
        for e in (0.2, 0.62):
            eye(C, e, -0.18, 0.17)
        S(C(0.5, 0.14, 0.13, 0.09), br[2], a, 0.05 * r)
        k.put(C(0.5, 0.14, 0.06, 0.035), dk)
        S(M([(-0.1, 0.1), (-0.42, 0.02), (-0.44, 0.3), (-0.14, 0.32)]), br[4], a, 0.09 * r)

    def horse(x, y, r, f):
        M, T, L, C, a = loc(x, y, r, 0, f)
        c, c2 = rng.sample([br[1], br[4], br[2]], 2)
        sp = [(0.05, 0.3), (0.2, 0.52)] + [(-0.12 + 0.42 * (1 - i / 72) * math.cos(-0.45 + 3.5 * math.pi * i / 72), 0.86 + 0.42 * (1 - i / 72) * math.sin(-0.45 + 3.5 * math.pi * i / 72)) for i in range(58)]
        S(M([(-0.36, -0.3), (-0.74, -0.36), (-0.82, 0.02), (-0.66, 0.26), (-0.32, 0.16)]), c2, a, 0.14 * r)
        S(taper(x, y, r, f, sp, 0.3, 0.06, 3), c, a, 0.1 * r, 0.75)
        S(M([(0.08, -0.86), (-0.26, -0.72), (-0.38, -0.3), (-0.42, 0.1), (-0.2, 0.44), (0.12, 0.56), (0.36, 0.36), (0.44, 0.0), (0.3, -0.36), (0.34, -0.66)]), c, a, 0.24 * r, 0.85, 0.2)
        for q in range(6):
            k.put(L([(0.02 + 0.02 * q, -0.22 + 0.12 * q), (0.36 - 0.012 * (q - 2) ** 2, -0.2 + 0.12 * q)], 0.03), mix(c, dk, 0.35))
        for q in range(4):
            S(T([(-0.18 - 0.05 * q, -0.92 + 0.17 * q), (-0.44 - 0.03 * q, -0.98 + 0.18 * q), (-0.3 - 0.03 * q, -0.76 + 0.18 * q)]), c2, a, 0.05 * r)
        S(M([(-0.2, -1.0), (0.12, -1.12), (0.36, -0.98), (0.5, -0.82), (0.92, -0.76), (0.94, -0.62), (0.5, -0.6), (0.26, -0.56), (-0.12, -0.66)]), c, a, 0.18 * r, 0.8, 0.2)
        eye(C, 0.24, -0.86, 0.11)

    def crab(x, y, r, f):
        M, T, L, C, a = loc(x, y, r, 0, 1)
        c = br[0]
        for e in (-1, 1):
            for q in range(3):
                S(L([(e * 0.6, 0.24 + 0.1 * q), (e * (1.08 - 0.08 * q), 0.2 + 0.2 * q), (e * (1.16 - 0.14 * q), 0.58 + 0.14 * q)], 0.11), mix(c, dk, 0.15), a, 0.05 * r)
            S(L([(e * 0.6, 0.0), (e * 1.0, -0.12), (e * 1.02, -0.4)], 0.17), c, a, 0.07 * r)
            Cl = _clip(C(e * 1.02, -0.68, 0.36, 0.34), T([(e * 0.98, -0.72), (e * 0.7, -1.2), (e * 1.16, -1.2)]), SUB)
            S(Cl, c, a, 0.16 * r, 0.8, 0.2)
            S(L([(e * 0.24, -0.2), (e * 0.28, -0.56)], 0.08), c, a, 0.04 * r)
            eye(C, e * 0.28, -0.62, 0.15)
        S(M([(0, -0.36), (-0.6, -0.28), (-0.84, 0.08), (-0.56, 0.5), (0, 0.6), (0.56, 0.5), (0.84, 0.08), (0.6, -0.28)]), c, a, 0.26 * r, 0.85, 0.25)
        k.put(L([(-0.26, 0.18), (0, 0.3), (0.26, 0.18)], 0.045), dk)
        for p, q in ((-0.46, 0.0), (0.46, 0.0), (-0.34, -0.14), (0.34, -0.14)):
            k.put(C(p, q, 0.05), mix(c, WHITE, 0.45))

    # ---------------------------------------------------------------- plants and corals; each grows from (x, y) upwards, turned by a
    def kelp(x, y, L_, a, c):
        n = 5
        for i in range(n):
            b = (i - (n - 1) / 2)
            ll = L_ * (1 - 0.1 * abs(b)) * v(0.85, 1.05)
            Q = [(ll * t, 0.05 * L_ * math.sin(7 * t + i * 1.7) * t + 0.12 * L_ * b * t) for t in (q / 30 for q in range(31))]
            wd = lambda t: 0.036 * L_ * math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.6 + 0.001
            P = [(p, q - wd(p / ll)) for p, q in Q] + [(p, q + wd(p / ll)) for p, q in reversed(Q)]
            S(fix(k.poly([(x + p, y + q) for p, q in _rot(P, a)])), mix(c, WHITE, 0.1 * (i % 2)), a + 1.57, 0.045 * L_)

    def branchy(x, y, L_, a, c):
        A = []

        def grow(px, py, l2, b, w, d):
            qx, qy = px + l2 * math.cos(b), py + l2 * math.sin(b)
            A.extend(pen(k, smooth([(px, py), ((px + qx) / 2 + 0.06 * l2 * math.cos(b + 1.57), (py + qy) / 2 + 0.06 * l2 * math.sin(b + 1.57)), (qx, qy)], False, 6), w))
            if d:
                for e in ((-0.5, 0.45) if d != 2 else (-0.62, 0.0, 0.62)):
                    grow(qx, qy, l2 * v(0.66, 0.82), b + e + v(-0.1, 0.1), w * 0.8, d - 1)
        grow(x, y, L_ * 0.34, a, 0.085 * L_, 3)
        S(fix(A), c, 0.8, 0.045 * L_, 0.8, 0.15)

    def fan(x, y, L_, a, c):
        n = 9
        for i in sorted(range(n), key=lambda q: -abs(q - (n - 1) / 2)):
            b = a + (i - (n - 1) / 2) * 0.2
            S(k.poly([(x + p, y + q) for p, q in _petal(L_ * (0.86 - 0.03 * abs(i - 4)), 0.2 * L_, b, 1.5)]), mix(c, WHITE, 0.1 * (i % 2)), b + 1.57, 0.07 * L_)

    def tubes(x, y, L_, a, c):
        for i, (o, h) in enumerate(((-0.24, 0.62), (0.22, 0.72), (-0.02, 0.95), (0.38, 0.42), (-0.4, 0.36))):
            w = 0.1 * L_
            G = lambda pts: k.poly([(x + p, y + q) for p, q in _rot([(b, o * L_ + d) for b, d in pts], a)])
            S(G([(-0.1 * L_, -w * 0.8), (h * L_, -w), (h * L_, w), (-0.1 * L_, w * 0.8)]), mix(c, WHITE, 0.08 * (i % 2)), a + 1.57, w * 1.1, 0.8)
            e = [(h * L_ + 0.045 * L_ * math.cos(t), w * math.sin(t)) for t in (TAU * q / 30 for q in range(30))]
            S(G(e), mix(c, WHITE, 0.35), 0.8, 0.02 * L_, 0.3)
            k.put(G([(h * L_ + (p - h * L_) * 0.55, q * 0.6) for p, q in e]), mix(c, dk, 0.7))
    kinds = [kelp, branchy, fan, tubes, kelp]

    # ---------------------------------------------------------------- light from above, then edges, then animals
    rx = max(1.0, X * 0.85)
    rays = fix(sum((k.poly([(X / 2 + (c_ + e * w_) * g * rx, q) for q, g, e in ((-0.05, 0.13, -1), (-0.05, 0.13, 1), (Y, 1.25, 1), (Y, 1.25, -1))]) for c_, w_ in ((-0.62, 0.1), (-0.3, 0.07), (0.02, 0.12), (0.34, 0.06), (0.6, 0.1))), []))
    for part in (0, 1):                                                       # a sun seen through the water, then its rays, fading alike
        for i in range(72):
            q = 1 - i / 72
            E_ = k.ell(X / 2, -0.04 * Y, 0.7 * q * rx, 0.84 * q * Y)
            c = mix(bg, light, 0.6 * (i / 71) ** 1.35)
            if part:
                k.put(_clip(rays, E_, AND), mix(c, light, 0.2 * (i / 71) ** 0.7))
            else:
                k.put(E_, c)
    floor = [(-0.05, Y - 0.1)] + [(X * i / 8, Y - 0.1 - 0.025 * math.sin(i * 1.7 + 1)) for i in range(9)] + [(X + 0.05, Y - 0.1)]
    S(k.poly(smooth(floor, False, 10) + [(X + 0.05, Y + 0.05), (-0.05, Y + 0.05)]), mix(sand, bg, 0.35), 1.57, 0.08, 0.7)
    cols = greens + [br[2], br[0], br[4]]
    for lay in range(3):
        fade = ((0.42, 0.2, 0.0) if day else (0.62, 0.34, 0.06))[lay]
        n = round((X + 1.1 * Y) * (4.4 - 0.4 * lay))
        for i in range(n):
            t = (i + 0.5 * (lay % 2) + v(-0.2, 0.2)) / n * (X + 1.1 * Y)
            if t < X:
                x, y, a = t, Y + 0.02, -1.57 + v(-0.25, 0.25) + 0.35 * (0.5 - t / X)
            elif t < X + 0.55 * Y:
                x, y, a = -0.02, Y - (t - X), -0.75 + v(-0.25, 0.2)
            else:
                x, y, a = X + 0.02, Y - (t - X - 0.55 * Y), -2.4 + v(-0.2, 0.25)
            c = mix(ch(cols if lay else greens), bg, fade)
            ch(kinds if t < X else kinds[:3])(x, y, v(0.26, 0.38) * (1.1 - 0.22 * lay) * (1.0 if t < X else 0.8), a, c)
    nx, ny = max(1, round(X / 0.52)), max(1, round(Y / 0.52))
    deck, used = [], []
    for j in range(ny):
        for i in range(nx):
            w, h = X / nx, Y / ny
            cx, cy = w * (i + 0.5) + v(-0.015, 0.015), h * (j + 0.5) + v(-0.02, 0.02) - (0.03 if j == ny - 1 else 0)
            r = min(w, h) * 0.25
            if not deck:
                deck = rng.sample([whale, octopus, turtle, jelly, fish, puffer, horse, crab], 8)
            q = next((q for q in deck if (q is crab) == (j == ny - 1 and crab in deck and (i == nx - 1 or rng.random() < 0.5))), None) or next((q for q in deck if q is not crab), deck[0])
            deck.remove(q)
            used.append(q.__name__)
            f = 1 if (cx < X / 2) != (rng.random() < 0.15) else -1
            if q is crab:                                                     # it sits on a stone
                S(k.poly([(cx + p * r, cy + b * r) for p, b in smooth([(-1.7, 2.6), (-1.35, 0.85), (-0.5, 0.52), (0.5, 0.56), (1.4, 0.9), (1.7, 2.6)], True, 10)]), mix(greens[1], bg, 0.3), -1.57, 0.08)
            if q is whale:
                cx += 0.16 * r * f + (0.12 * r * f if nx > 1 else 0)
            q(cx, cy, r * (0.92 if q is whale else 1.0), f)
            for g in range(5):                                                # bubbles
                bx, by, br_ = cx + f * r * v(1.45, 1.7), cy - r * (0.45 + 0.28 * g), r * v(0.04, 0.1)
                k.put(k.ell(bx, by, br_), mix(light, WHITE, 0.55))
                k.put(k.ell(bx, by, br_ * 0.72), mix(bg, light, 0.6))
                k.put(k.ell(bx - br_ * 0.3, by - br_ * 0.3, br_ * 0.2), WHITE)
    for g in range(max(1, round(X * Y * 1.2))):                               # schools of small fish between the rows
        cx, cy, f, c = X * v(0.15, 0.85), Y * (rng.randrange(1, ny) / ny if ny > 1 else 0.12) + v(-0.01, 0.01), ch([1, -1]), pick()
        for q in range(6):
            x, y, r = cx + 0.05 * (q % 3) * f + 0.02 * (q // 3), cy + 0.032 * (q // 3) + 0.012 * (q % 2), 0.018
            S(k.poly([(x + f * p * r, y + b * r) for p, b in smooth([(1, 0), (0.3, -0.5), (-0.5, -0.2), (-1.1, -0.5), (-0.95, 0), (-1.1, 0.5), (-0.5, 0.2), (0.3, 0.5)], True, 6)]), c, 0.8, 0.008, 0.6)
            k.put(k.ell(x + f * 0.5 * r, y - 0.08 * r, 0.13 * r), dk)
    n = max(4, round(X / 0.19))
    for i in range(n):                                                        # in front of everything
        x = X * (i + 0.5) / n + v(-0.02, 0.02)
        ch([branchy, fan, tubes, branchy, fan])(x, Y + 0.02, v(0.12, 0.18), -1.57 + v(-0.2, 0.2), cols[(i * 3) % len(cols)])
        if i % 2 == 0:                                                        # a starfish
            c, a0, r, sx, sy = br[(i + 1) % 5], v(0, 1), v(0.034, 0.042), min(X - 0.05, x + 0.09), Y - v(0.04, 0.055)
            P = [(sx + r * (1.0 if q % 2 == 0 else 0.5) * math.cos(a0 + math.pi * q / 5), sy + r * (1.0 if q % 2 == 0 else 0.5) * math.sin(a0 + math.pi * q / 5)) for q in range(10)]
            S(k.poly(smooth(P, True, 6)), c, 0.8, 0.02, 0.8, 0.2)
            for q in range(5):
                k.put(k.ell(sx + 0.5 * r * math.cos(a0 + TAU * q / 5), sy + 0.5 * r * math.sin(a0 + TAU * q / 5), 0.1 * r), white)
    seal(doc, W, H)
    nice = {"whale": "Whale", "octopus": "Octopus", "turtle": "Sea Turtle", "jelly": "Jellyfish", "fish": "Tropical Fish", "puffer": "Puffer Fish", "horse": "Seahorse", "crab": "Crab"}
    L3 = [nice[q] for q in dict.fromkeys(used)][:3]
    while len(L3) < 3:
        L3.append("Corals")
    title = "Bold Underwater Illustration With %s, %s And %s Among Corals, Flat Shapes With Soft Dark Shading" % tuple(L3)
    return doc, _out("shaded_ocean", "Deep Sea With %s And %s" % tuple(L3[:2]), title, ["Underwater Sea Animals", "Coral Reef Poster", "Modern Ocean Illustration"], "Sea animals between corals and kelp, made of bright flat shapes that fade into the deep.",
                     ["ocean", "underwater", "sea animals", "coral reef", "marine life", "deep sea", "poster", "shading", "bold", "kelp", *[q.lower() for q in L3]], br[:3] + [greens[0]], bg)


STYLES = {"stair_snow": "Snowy town of stairs with sleds and skaters (isometric)", "stair_town": "Hillside town of stairs with tiny people (isometric)", "shaded_ocean": "Sea animals with soft shading"}
GENERATORS = {"stair_snow": stair_snow, "stair_town": stair_town, "shaded_ocean": shaded_ocean}
