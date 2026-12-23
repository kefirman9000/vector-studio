"""More after the references (own designs):
  windup_toys  - round tin toys with a key in the back, painted like an old toy box
  bloom_gadget - retro devices overgrown with flowers, in the manner of the shaded still life
  split_room   - a room cut through and tilted open on a landscape"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _out, _page, _rot
from .geoart12 import Kit
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge, _star
from .geoart21 import _start
from .geoart27 import _blooms, _petal, _soft
from .geoart5 import _off
from .retro3d import seal


def _rim(k, P, col, dark, size, to=0.8, n=None, ang=0.8, side=0.55):
    """A round thing as if airbrushed: darker all along its edge, most on the side away from the light."""
    if not P:
        return
    k.put(P, mix(col, dark, to))
    n = n or max(24, min(90, int(size * 900)))
    m = size * side
    for q in range(1, n + 1):
        t = q / n
        R = _off(P, -size * t * k.U, pc.JT_ROUND)
        from .overprint import SC
        d = m * t * k.U * SC
        R = [[(int(u - math.cos(ang) * d), int(v - math.sin(ang) * d)) for u, v in r] for r in R or []]
        R = _clip(R, P, AND) if R else None
        if R:
            k.put(R, mix(col, dark, to * (1 - t) ** 1.7))


# ---------------------------------------------------------------- tin toys
#        two burst colours, strip, line and shade, three toy colours, white
TIN = [("#D9421E", "#7FA3EA", "#D9421E", "#14101A", ["#FFFFFF", "#F6C52E", "#2B3F9E"], "#FFFFFF"), ("#F6C445", "#F2A23A", "#1F7F86", "#20121A", ["#E8432E", "#1F7F86", "#FFF3DA"], "#FFF8EA"), ("#F28CA8", "#F9B8C6", "#7A2F9E", "#26102E", ["#FFD23F", "#7A3FC0", "#3FB6C9"], "#FFFFFF"),
       ("#2FA39A", "#8AD0C2", "#F2643D", "#0F2230", ["#F2643D", "#FFD166", "#FFFFFF"], "#FFFFFF"), ("#23346E", "#3F5BB0", "#E8432E", "#0C1028", ["#F6C445", "#E8432E", "#7FC8E8"], "#FFF6E6")]


def windup_toys(rng, W, H, pal=None):
    a, b, strip, dk, toy, white = _colors(rng, TIN)
    doc, k, X, Y, m = _start(W, H, a, dk)
    wide = X > 1.2
    sw = 0.27 if wide else 0.0                                                # the strip of faces at the side
    sh = 0.0 if wide or Y < 1.2 else 0.27
    f = rng.choice([1, -1])
    A0, A1 = (0, X - sw) if f > 0 else (sw, X)
    cx, cy = (A0 + A1) / 2, (Y - sh) * 0.5
    n = rng.choice([7, 8, 9])
    ph = rng.uniform(0, 1)
    for q in range(n):
        t = TAU * (q + ph) / n
        k.put(k.poly([(cx, cy * 1.1), (cx + 4 * math.cos(t), cy * 1.1 + 4 * math.sin(t)), (cx + 4 * math.cos(t + TAU / n / 2), cy * 1.1 + 4 * math.sin(t + TAU / n / 2))]), b)
    kinds = ["king", "bear", "duck", "rabbit", "robot", "penguin", "cat", "pig"]
    room = (A1 - A0)
    count = 1 if room < 1.35 else 2
    use = rng.sample(kinds, count)

    def figure(ox, oy, s, kind, f):
        G = lambda pts: [(ox + f * u * s, oy + v * s) for u, v in pts]
        P = lambda pts: k.poly(G(pts))
        E = lambda u, v, r, r2=None, t=0.0, z=90: P([(u + p, v + q) for p, q in _rot([(r * math.cos(TAU * i / z), (r2 or r) * math.sin(TAU * i / z)) for i in range(z)], t)])
        ln = 0.011 * s
        ang = 0.9 if f > 0 else math.pi - 0.9

        def body(R, c, size=0.16, to=0.85):
            k.put(_off(R, ln * 0.6 * k.U, pc.JT_ROUND), dk)
            _rim(k, R, c, dk, size * s, to, None, ang)

        def flat(R, c):
            k.put(_off(R, ln * 0.6 * k.U, pc.JT_ROUND), dk)
            k.put(R, c)

        def hose(pts, w0, w1, c):
            """A bent limb that changes its width."""
            L = smooth(pts, False, 16)
            z = len(L)
            U, D = [], []
            for i, (u, v) in enumerate(L):
                p, q = L[max(0, i - 1)], L[min(z - 1, i + 1)]
                d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
                w = (w0 + (w1 - w0) * i / (z - 1)) / 2
                U.append((u + (q[1] - p[1]) / d * w, v - (q[0] - p[0]) / d * w))
                D.append((u - (q[1] - p[1]) / d * w, v + (q[0] - p[0]) / d * w))
            body(_merge(P(U + D[::-1]) + E(*L[0], w0 / 2) + E(*L[-1], w1 / 2)), c, 0.06, 0.7)
        c1, c2, c3 = rng.sample(toy, 3) if kind not in ("king", "penguin") else (toy[0], *rng.sample(toy[1:], 2))
        skin = {"king": "#F4D3A2", "bear": c1, "duck": "#FFD23F" if a != "#F6C445" else white, "rabbit": white, "robot": c1, "penguin": "#2A2F45", "cat": c1, "pig": "#F7A8B8"}[kind]
        main = {"duck": skin, "rabbit": white, "pig": skin, "penguin": skin, "bear": c1, "cat": c1}.get(kind, c1)
        limb = {"king": "#1B1922", "penguin": "#F2932E", "duck": "#F2932E", "robot": mix(c2, dk, 0.1)}.get(kind, mix(main, dk, 0.12) if luminance(main) < 0.85 else c2)
        shoe = c2 if c2 not in (a, limb) else c3
        glove = white
        # shadow on the ground
        k.put(k.ell(ox, oy + 1.045 * s, 0.62 * s, 0.05 * s), mix(b, dk, 0.45))
        # far arm and far leg
        hose([(-0.16, -0.1), (-0.42, -0.02), (-0.5, -0.24)], 0.12, 0.09, limb)
        body(E(-0.52, -0.3, 0.085), glove, 0.05, 0.6)

        def foot(u, v, turn=0.0):
            """A round shoe under the ankle (u, v), toe forward; turn > 0 lifts the toe."""
            Z = smooth([(0.085, -0.045), (0.02, -0.085), (-0.07, -0.07), (-0.2, -0.035), (-0.265, 0.03), (-0.235, 0.085), (0.075, 0.085), (0.105, 0.03)], True, 10)
            body(P([(u + p, v + q) for p, q in _rot(Z, turn)]), shoe, 0.06, 0.75)
            k.put(pen(k, G([(u + p, v + q) for p, q in _rot([(-0.235, 0.062), (0.085, 0.062)], turn)]), 0.014 * s), mix(shoe, dk, 0.55))

        def leg(hip, knee, ankle, turn=0.0):
            hose([hip, knee, ankle], 0.165, 0.115, limb)
            foot(ankle[0], ankle[1] + 0.02, turn)
        # both legs come out from under the body: the far one first
        step = rng.choice(["march", "march", "high", "stand"])
        if step == "march":                                                   # one foot flat in front, the other pushes off behind
            leg((0.12, 0.5), (0.25, 0.7), (0.42, 0.81), -0.6)
            leg((-0.1, 0.52), (-0.27, 0.74), (-0.26, 0.93))
        elif step == "high":                                                  # a knee up high
            leg((0.12, 0.5), (0.15, 0.74), (0.14, 0.93))
            leg((-0.12, 0.5), (-0.42, 0.6), (-0.42, 0.8), 0.18)
        else:
            leg((0.16, 0.5), (0.2, 0.74), (0.2, 0.93))
            leg((-0.14, 0.52), (-0.16, 0.74), (-0.16, 0.93))
        # the key
        kc = "#F6C445" if a != "#F6C445" else "#DDE3EA"
        flat(P([(0.2, -0.2), (0.4, -0.31), (0.425, -0.26), (0.23, -0.14)]), mix(kc, dk, 0.25))
        for z_ in (-1, 1):
            R = [(0.17 * math.cos(TAU * i / 60), 0.1 * math.sin(TAU * i / 60)) for i in range(60)]
            I_ = [(0.085 * math.cos(TAU * i / 60), 0.042 * math.sin(TAU * i / 60)) for i in range(60)]
            mv = lambda L: P([(0.44 + p, -0.3 + q) for p, q in _rot([(u + z_ * 0.15, v) for u, v in L], 1.05)])
            ring = _clip(mv(R), mv(I_), SUB)
            k.put(_off(ring, ln * 0.6 * k.U, pc.JT_ROUND), dk)
            _rim(k, ring, kc, dk, 0.05 * s, 0.6, 12, ang)
        # body and chest
        if kind == "robot":
            Bx = P(smooth([(-0.36, 0.05), (0.36, 0.05), (0.4, 0.6), (-0.4, 0.6)], True, 3) if False else [(-0.36, 0.0), (0.36, 0.0), (0.38, 0.62), (-0.38, 0.62)])
            body(_off(_off(Bx, -0.06 * s * k.U, pc.JT_ROUND), 0.06 * s * k.U, pc.JT_ROUND), c1, 0.17)
            Bx = P([(-0.25, -0.3), (0.25, -0.3), (0.27, 0.02), (-0.27, 0.02)])
            body(_off(_off(Bx, -0.05 * s * k.U, pc.JT_ROUND), 0.05 * s * k.U, pc.JT_ROUND), c1, 0.12)
            for i, c in enumerate((c3, white, c2)):
                body(E(-0.17 + 0.15 * i, 0.17, 0.05), c, 0.03, 0.6)
            flat(P([(-0.24, 0.3), (0.2, 0.3), (0.2, 0.5), (-0.24, 0.5)]), white)
            k.put(pen(k, G([(-0.21 + 0.38 * i / 16, 0.4 - (0.07 if i % 4 == 1 else -0.05 if i % 4 == 3 else 0)) for i in range(17)]), 0.014 * s), c2)
        else:
            body(E(0.0, 0.33, 0.37, 0.36), main, 0.2)
            body(E(-0.03, -0.12, 0.26, 0.24), main, 0.14)
            if kind in ("bear", "duck", "rabbit", "penguin", "cat", "pig"):
                belly = {"bear": mix(c1, white, 0.6), "penguin": white, "duck": mix(skin, WHITE, 0.5), "rabbit": mix(c3, white, 0.55), "cat": white, "pig": mix(skin, WHITE, 0.45)}[kind]
                _rim(k, _clip(E(-0.12, 0.36, 0.2, 0.24), E(0, 0.33, 0.365, 0.355), AND), belly, dk, 0.09 * s, 0.45, None, ang)
            else:
                for i, v in enumerate((-0.12, 0.12, 0.3, 0.48)):
                    body(E(-0.2 + 0.05 * abs(i - 1.5) - (0.06 if i > 1 else 0), v, 0.032), c2, 0.02, 0.6)
            if kind in ("king", "bear", "cat", "rabbit") and rng.random() < 0.7:      # a sash or trousers
                T = _clip(E(0, 0.33, 0.37, 0.36), P([(-1, 0.42), (1, 0.36), (1, 2), (-1, 2)]), AND)
                _rim(k, T, c2, dk, 0.12 * s, 0.8, None, ang)
                k.put(pen(k, G([(-0.37 + 0.02, 0.425), (0.0, 0.405), (0.355, 0.385)]), 0.03 * s), white)
        # neck ribbon and head
        hx, hy, r = -0.1, -0.52, 0.255
        ear = kind
        if ear in ("bear", "pig"):
            for u, v in ((-0.19, -0.2), (0.17, -0.21)):
                body(E(hx + u, hy + v, 0.095), main, 0.05)
                k.put(E(hx + u, hy + v + 0.01, 0.045), mix(main, dk, 0.35))
        elif ear == "cat":
            for u in (-0.17, 0.15):
                body(P([(hx + u - 0.1, hy - 0.12), (hx + u + (0.03 if u > 0 else -0.05), hy - 0.38), (hx + u + 0.11, hy - 0.13)]), main, 0.05)
        elif ear == "rabbit":
            for u, t in ((-0.1, -0.15), (0.1, 0.22)):
                body(P([(hx + u + p, hy - 0.16 + q) for p, q in _rot([(0.075 * math.cos(TAU * i / 50), -0.21 + 0.25 * math.sin(TAU * i / 50)) for i in range(50)], t)]), main, 0.05)
                k.put(P([(hx + u + p, hy - 0.16 + q) for p, q in _rot([(0.032 * math.cos(TAU * i / 50), -0.21 + 0.17 * math.sin(TAU * i / 50)) for i in range(50)], t)]), "#F7A8B8")
        if kind == "robot":
            for z_ in (-1, 1):
                body(P([(hx + z_ * 0.24, hy - 0.08), (hx + z_ * 0.33, hy - 0.08), (hx + z_ * 0.33, hy + 0.08), (hx + z_ * 0.24, hy + 0.08)]), c2, 0.03)
            hd = _off(_off(P([(hx - 0.26, hy - 0.22), (hx + 0.26, hy - 0.22), (hx + 0.24, hy + 0.2), (hx - 0.24, hy + 0.2)]), -0.07 * s * k.U, pc.JT_ROUND), 0.07 * s * k.U, pc.JT_ROUND)
            k.put(pen(k, G([(hx, hy - 0.2), (hx, hy - 0.36)]), 0.022 * s), dk)
            body(E(hx, hy - 0.38, 0.05), c2, 0.03)
        else:
            hd = E(hx, hy, r, r * 0.95)
            if kind == "king":
                body(E(hx + 0.235, hy + 0.04, 0.05, 0.07), skin, 0.03)
        body(hd, skin, 0.13, 0.75)
        if kind == "penguin":
            _rim(k, _clip(_merge(E(hx - 0.12, hy + 0.0, 0.12, 0.15) + E(hx + 0.09, hy + 0.0, 0.12, 0.15) + E(hx - 0.02, hy + 0.09, 0.15, 0.12)), hd, AND), white, dk, 0.05 * s, 0.35, None, ang)
        # the face looks the way it walks
        look = rng.choice(["star", "pie", "pie", "dot", "wink"])
        for i, u in enumerate((-0.13, 0.07)):
            x_, y_ = hx + u, hy - 0.03
            if look == "wink" and i == 1:
                k.put(pen(k, G([(x_ - 0.055 + 0.11 * j / 12, y_ + 0.01 - 0.045 * math.sin(math.pi * j / 12)) for j in range(13)]), 0.02 * s), dk)
                continue
            if look == "star":
                k.put(P(_star(x_, y_, 0.085, 4, 0.22)), dk)
                k.put(E(x_, y_, 0.032), dk)
            elif look == "dot":
                k.put(E(x_, y_, 0.034, 0.05), dk)
                k.put(E(x_ - 0.01, y_ - 0.02, 0.011), white)
            else:
                flat(E(x_, y_, 0.052, 0.082), white)
                k.put(_clip(E(x_ - 0.012, y_ + 0.012, 0.034, 0.055), P([(x_ - 0.012, y_ + 0.012), (x_ - 0.2, y_ - 0.16), (x_ - 0.2, y_ + 0.0)]), SUB), dk)
        if kind in ("duck", "penguin"):
            bl = P(smooth([(hx - 0.1, hy + 0.05), (hx - 0.27, hy + 0.05), (hx - 0.4, hy + 0.11), (hx - 0.25, hy + 0.17), (hx - 0.07, hy + 0.15)], True, 12))
            body(bl, "#F2932E", 0.05, 0.6)
            k.put(pen(k, G(smooth([(hx - 0.36, hy + 0.115), (hx - 0.22, hy + 0.125), (hx - 0.07, hy + 0.1)], False, 10)), 0.011 * s), dk)
        elif kind == "robot":
            k.put(P([(hx - 0.17, hy + 0.09), (hx + 0.11, hy + 0.09), (hx + 0.11, hy + 0.14), (hx - 0.17, hy + 0.14)]), dk)
            for j in range(5):
                k.put(P([(hx - 0.155 + 0.053 * j, hy + 0.1), (hx - 0.12 + 0.053 * j, hy + 0.1), (hx - 0.12 + 0.053 * j, hy + 0.13), (hx - 0.155 + 0.053 * j, hy + 0.13)]), white)
        else:
            if kind in ("bear", "cat", "rabbit", "pig"):
                mz = E(hx - 0.09, hy + 0.095, 0.115 if kind != "pig" else 0.09, 0.08 if kind != "pig" else 0.065)
                _rim(k, mz, mix(skin, WHITE, 0.55) if kind != "pig" else mix(skin, "#E0607A", 0.3), dk, 0.04 * s, 0.35, None, ang)
                if kind == "pig":
                    for z_ in (-1, 1):
                        k.put(E(hx - 0.09 + z_ * 0.032, hy + 0.09, 0.014, 0.022), dk)
                else:
                    body(E(hx - 0.1, hy + 0.05, 0.042, 0.03), dk if kind != "rabbit" else "#F0607E", 0.02, 0.3)
            else:                                                             # a round red nose
                body(E(hx - 0.09, hy + 0.05, 0.055), "#E8432E", 0.035, 0.6)
            k.put(_clip(pen(k, G([(hx - 0.185 + 0.21 * j / 14, hy + 0.115 + 0.055 * math.sin(math.pi * j / 14) + 0.02) for j in range(15)]), 0.014 * s), hd, AND), dk)
        for u in (-0.19, 0.12):
            ck = _clip(E(hx + u, hy + 0.09, 0.045, 0.032), hd, AND)
            if ck and kind not in ("robot", "penguin") and not (kind == "duck" and u < 0):
                k.put(ck, mix(skin, "#F0405A", 0.4))
        # hat
        hat = {"king": "crown", "robot": None}.get(kind, rng.choice(["party", "fez", "top", "sailor", None, "crown"]))
        if kind in ("rabbit",):
            hat = None
        q0 = hy - r * 0.86
        if hat == "crown":
            pts = [(hx - 0.17, q0 + 0.03), (hx - 0.21, q0 - 0.2), (hx - 0.11, q0 - 0.1), (hx - 0.02, q0 - 0.26), (hx + 0.06, q0 - 0.1), (hx + 0.17, q0 - 0.2), (hx + 0.14, q0 + 0.03)]
            body(P(pts), "#F6C445" if a != "#F6C445" else white, 0.06, 0.6)
            for u, v in ((-0.21, -0.21), (-0.02, -0.27), (0.17, -0.21)):
                body(E(hx + u, q0 + v, 0.028), "#E8432E", 0.02, 0.6)
        elif hat == "party":
            C = P([(hx - 0.13, q0 + 0.03), (hx + 0.0, q0 - 0.34), (hx + 0.13, q0 + 0.03)])
            body(C, c3, 0.08)
            for i in range(3):
                k.put(_clip(C, P([(hx - 0.3, q0 - 0.02 - 0.1 * i), (hx + 0.3, q0 - 0.07 - 0.1 * i), (hx + 0.3, q0 - 0.11 - 0.1 * i), (hx - 0.3, q0 - 0.06 - 0.1 * i)]), AND), white)
            body(E(hx, q0 - 0.35, 0.05), c2, 0.03)
        elif hat == "fez":
            body(P([(hx - 0.13, q0 + 0.04), (hx - 0.1, q0 - 0.17), (hx + 0.1, q0 - 0.17), (hx + 0.13, q0 + 0.04)]), "#D8322E", 0.07)
            k.put(pen(k, G(smooth([(hx, q0 - 0.17), (hx + 0.12, q0 - 0.18), (hx + 0.17, q0 - 0.02)], False, 10)), 0.013 * s), "#F6C445")
            body(E(hx + 0.17, q0, 0.027, 0.045), "#F6C445", 0.02, 0.5)
        elif hat == "top":
            body(P([(hx - 0.13, q0 + 0.0), (hx - 0.14, q0 - 0.25), (hx + 0.14, q0 - 0.25), (hx + 0.13, q0 + 0.0)]), c2, 0.08)
            k.put(P([(hx - 0.13, q0 - 0.01), (hx - 0.132, q0 - 0.07), (hx + 0.132, q0 - 0.07), (hx + 0.13, q0 - 0.01)]), white)
            body(E(hx, q0 + 0.01, 0.22, 0.04), c2, 0.03)
        elif hat == "sailor":
            body(E(hx, q0 - 0.07, 0.18, 0.075), white, 0.05, 0.5)
            body(P([(hx - 0.14, q0 + 0.05), (hx - 0.15, q0 - 0.035), (hx + 0.15, q0 - 0.035), (hx + 0.14, q0 + 0.05)]), c2, 0.03)
        # bow at the neck, near arm last
        if kind in ("bear", "cat", "rabbit", "pig", "duck", "penguin"):
            for z_ in (-1, 1):
                body(P(smooth([(hx, hy + 0.245), (hx + z_ * 0.14, hy + 0.17), (hx + z_ * 0.155, hy + 0.32)], True, 9)), c3 if c3 != main else c2, 0.04)
            body(E(hx, hy + 0.245, 0.034), c2 if c2 != main else white, 0.02)
        up = rng.random() < 0.5
        L = [(0.12, -0.14), (0.34, 0.02), (0.36, 0.22)] if not up else [(0.1, -0.14), (0.3, -0.02), (0.46, 0.1)]
        hose(L, 0.13, 0.095, limb)
        body(E(L[-1][0] + 0.02, L[-1][1] + 0.05, 0.09), glove, 0.05, 0.6)
        if rng.random() < 0.5:                                                # something in the far hand
            what = rng.choice(["balloon", "flag", "lolly"])
            q_ = (-0.54, -0.36)
            if what == "balloon":
                k.put(pen(k, G(smooth([q_, (-0.6, -0.5), (-0.56, -0.62)], False, 10)), 0.012 * s), dk)
                body(E(-0.56, -0.78, 0.13, 0.16), c2 if c2 != a else c3, 0.09, 0.6)
                k.put(E(-0.61, -0.84, 0.028, 0.04, 0.5), white)
            elif what == "flag":
                k.put(pen(k, G([(-0.53, -0.2), (-0.6, -0.86)]), 0.022 * s), dk)
                body(P(smooth([(-0.6, -0.86), (-0.75, -0.89), (-0.9, -0.83)], False, 8) + smooth([(-0.875, -0.65), (-0.73, -0.69), (-0.575, -0.66)], False, 8)), c3, 0.05, 0.5)
            else:
                k.put(pen(k, G([(-0.53, -0.2), (-0.57, -0.6)]), 0.022 * s), dk)
                body(E(-0.58, -0.7, 0.12), c3, 0.04, 0.5)
                k.put(pen(k, G([(-0.58 + 0.105 * (1 - i / 60) * math.cos(i * 0.22), -0.7 + 0.105 * (1 - i / 60) * math.sin(i * 0.22)) for i in range(58)]), 0.02 * s), white)
    for i, kind in enumerate(use):
        s = min(0.5, room * 0.52 / count, (Y - sh) * 0.445)
        ox = A0 + room * (i + 0.5) / count
        g = f if count == 1 or i % 2 == 0 else -f
        figure(ox, (Y - sh) * 0.515 if Y < 1.2 else (Y - sh) * 0.5, s, kind, g)
    # speed lines and a price star
    for q in range(3):
        u = (A0 + 0.04) if f > 0 else (A1 - 0.04)
        v = 0.12 + 0.05 * q
        k.put(pen(k, smooth([(u, v), (u + f * 0.05, v + 0.018), (u + f * 0.1, v + 0.052)], False, 8), 0.0075), dk)
    S_ = _star((A1 - 0.115) if f > 0 else (A0 + 0.115), (Y - sh) - 0.12, 0.1, 12, 0.78)
    k.put(_off(k.poly(S_), 0.006 * k.U, pc.JT_MITER), dk)
    k.put(k.poly(S_), "#FFD23F" if a not in ("#F6C445",) else "#E8432E")
    k.put(k.poly(_star((A1 - 0.115) if f > 0 else (A0 + 0.115), (Y - sh) - 0.118, 0.055, 5, 0.42)), white if a == "#F6C445" else "#E8432E")
    # the strip with drawn faces
    if sw or sh:
        n = 3 if sw else max(3, round(X / 0.3))
        x0 = (X - sw) if f > 0 else 0.0
        if sw:
            k.put(k.poly([(x0, -0.1), (x0 + sw, -0.1), (x0 + sw, Y + 0.1), (x0, Y + 0.1)]), strip)
            k.put(pen(k, [(x0 if f > 0 else sw, -0.1), (x0 if f > 0 else sw, Y + 0.1)], 0.01, False, False), dk)
        else:
            k.put(k.poly([(-0.1, Y - sh), (X + 0.1, Y - sh), (X + 0.1, Y + 0.1), (-0.1, Y + 0.1)]), strip)
            k.put(pen(k, [(-0.1, Y - sh), (X + 0.1, Y - sh)], 0.01, False, False), dk)
        ink2 = dk if luminance(strip) > 0.12 else white
        for i, kind in enumerate(rng.sample(["fox", "man", "rabbit", "owl", "bear", "alien"], n)):
            fx, fy, r = (x0 + sw / 2, Y * (i + 0.5) / n, 0.093) if sw else (X * (i + 0.5) / n, Y - sh / 2 + 0.01, 0.092)
            Z = lambda pts, w=0.0085, c=False: k.put(pen(k, [(fx + u * r, fy + v * r) for u, v in pts], w, c), ink2)
            ring = lambda u, v, a_, b_, w=0.0085: Z([(u + a_ * math.cos(TAU * j / 50), v + b_ * math.sin(TAU * j / 50)) for j in range(50)], w, True)
            dot = lambda u, v, a_, b_=None: k.put(k.ell(fx + u * r, fy + v * r, a_ * r, (b_ or a_) * r), ink2)
            if kind == "fox":
                Z(smooth([(-0.95, -0.1), (-0.95, -1.25), (-0.4, -0.75), (0.4, -0.75), (0.95, -1.25), (0.95, -0.1), (0.45, 0.75), (0, 1.1), (-0.45, 0.75)], True, 10), 0.0095, True)
                Z(smooth([(-0.95, 0.0), (-0.4, 0.25), (0, 0.5), (0.4, 0.25), (0.95, 0.0)], False, 10))
                for z_ in (-1, 1):
                    ring(z_ * 0.42, -0.12, 0.17, 0.22)
                    dot(z_ * 0.4, -0.08, 0.08)
                dot(0, 0.72, 0.17, 0.12)
            elif kind == "man":
                ring(0, 0, 0.85, 1.05, 0.0095)
                for z_ in (-1, 1):
                    Z(smooth([(z_ * 0.85, -0.25), (z_ * 1.12, -0.2), (z_ * 1.05, 0.2), (z_ * 0.84, 0.25)], False, 8))
                    Z(smooth([(z_ * 0.62, -0.42), (z_ * 0.36, -0.55), (z_ * 0.14, -0.4)], False, 8), 0.011)
                    dot(z_ * 0.36, -0.18, 0.09, 0.12)
                    Z(smooth([(z_ * 0.42, 0.62), (z_ * 0.2, 0.42), (0, 0.5)], False, 8), 0.013)
                Z(smooth([(0.04, -0.25), (-0.16, 0.18), (0.1, 0.24)], False, 8))
                Z(smooth([(-0.28, 0.74), (0, 0.82), (0.28, 0.74)], False, 8))
                for j in range(3):
                    Z(smooth([(-0.4, -0.72 - 0.1 * j), (0, -0.78 - 0.1 * j), (0.4, -0.72 - 0.1 * j)], False, 8), 0.006)
            elif kind == "rabbit":
                ring(0, 0.25, 0.85, 0.8, 0.0095)
                for z_ in (-1, 1):
                    Z(smooth([(z_ * 0.2, -0.5), (z_ * 0.18, -1.3), (z_ * 0.5, -1.35), (z_ * 0.62, -0.35)], False, 10), 0.0095)
                    dot(z_ * 0.36, 0.1, 0.1, 0.15)
                    for j in range(2):
                        Z([(z_ * 0.42, 0.52 + 0.1 * j), (z_ * 0.95, 0.45 + 0.17 * j)], 0.006)
                dot(0, 0.4, 0.12, 0.08)
                Z(smooth([(-0.25, 0.62), (-0.1, 0.72), (0, 0.5), (0.1, 0.72), (0.25, 0.62)], False, 8))
            elif kind == "owl":
                Z(smooth([(-0.85, -1.05), (-0.35, -0.8), (0.35, -0.8), (0.85, -1.05), (0.9, 0.2), (0.5, 0.95), (-0.5, 0.95), (-0.9, 0.2)], True, 10), 0.0095, True)
                for z_ in (-1, 1):
                    ring(z_ * 0.4, -0.15, 0.36, 0.36)
                    dot(z_ * 0.38, -0.13, 0.15)
                Z([(-0.12, 0.12), (0.12, 0.12), (0, 0.4)], 0.0085, True)
                for j in range(3):
                    Z([(-0.36 + 0.18 * i_ * 1.0, 0.58 + 0.13 * j + (0.07 if i_ % 2 else 0)) for i_ in range(5)], 0.006)
            elif kind == "bear":
                ring(0, 0.1, 0.92, 0.85, 0.0095)
                for z_ in (-1, 1):
                    Z([(z_ * 0.68 + 0.32 * math.cos(t_), -0.62 + 0.32 * math.sin(t_)) for t_ in ((math.pi * 0.95 if z_ < 0 else -math.pi * 0.72) + math.pi * 0.95 * j / 20 * (1 if z_ < 0 else 1) for j in range(21))], 0.0095)
                    dot(z_ * 0.36, -0.08, 0.09, 0.12)
                ring(0, 0.42, 0.42, 0.32)
                dot(0, 0.28, 0.15, 0.1)
                Z(smooth([(-0.18, 0.5), (0, 0.58), (0.18, 0.5)], False, 8))
            else:
                Z(smooth([(0, -1.0), (0.85, -0.6), (0.85, 0.0), (0.35, 0.8), (0, 1.0), (-0.35, 0.8), (-0.85, 0.0), (-0.85, -0.6)], True, 10), 0.0095, True)
                for z_ in (-1, 1):
                    k.put(k.poly([(fx + (z_ * 0.38 + u) * r, fy + (0.0 + v) * r) for u, v in _rot([(0.28 * math.cos(TAU * j / 40), 0.17 * math.sin(TAU * j / 40)) for j in range(40)], z_ * 0.5)]), ink2)
                    Z([(z_ * 0.3, -0.92), (z_ * 0.5, -1.25)], 0.007)
                    ring(z_ * 0.52, -1.32, 0.09, 0.09)
                Z(smooth([(-0.18, 0.58), (0, 0.66), (0.18, 0.58)], False, 8))
    seal(doc, W, H)
    names = {"king": "Snowman King", "bear": "Bear", "duck": "Duck", "rabbit": "Rabbit", "robot": "Robot", "penguin": "Penguin", "cat": "Cat", "pig": "Pig"}
    nm = " And ".join(names[q] for q in use)
    title = "Vintage Wind Up Tin Toy %s With Key On Sunburst, Retro Toy Box Art, Airbrushed Cartoon Poster" % nm
    return doc, _out("windup_toys", "Wind Up Toy %s" % nm, title, ["Wind Up Tin Toy %s" % names[use[0]], "Vintage Toy Box Art", "Retro Cartoon Toy Poster"], "A round tin toy with a big key marches along in front of a sunburst, like on the box of an old toy.",
                     ["wind up toy", "tin toy", "vintage toy", "toy box", names[use[0]].lower(), "retro", "cartoon", "airbrush", "sunburst", "kids", "nostalgia", "poster", "clockwork"], [a, b, *toy[:2]], a)


# ---------------------------------------------------------------- devices full of flowers
#        ground, disc, shade, leaves, white, bright colours, case, case 2
BLOOM = [("#E9954A", "#F2AE6B", "#3A1222", "#1F7A55", "#FFF4E2", ["#F2582E", "#FFC93C", "#F58FA8", "#FFE9CC"], "#3B2A3A", "#F6DDB8"), ("#0B0709", "#1D1418", "#0B0709", "#128A4A", "#FFFFFF", ["#FF5A3C", "#FFC21A", "#FF4FA3", "#5CC8EE"], "#F6E9D2", "#E8432E"),
         ("#F7C6D3", "#FBDDE5", "#4A1238", "#1F9A78", "#FFFFFF", ["#E8386A", "#FFC93C", "#7A4FD0", "#FF8A4D"], "#2F8FB8", "#FFF3DF"), ("#14305C", "#1F4378", "#0A1734", "#2FA36F", "#FFF3E0", ["#FF7A4D", "#FFD23F", "#F77FBE", "#8FD0F0"], "#F2B51D", "#D8322E"),
         ("#CFE8DF", "#E4F4EE", "#12302E", "#1D7A52", "#FFFFFF", ["#F0602E", "#F7B52E", "#E0568F", "#5A6FD0"], "#E0563A", "#FFF3DA"), ("#F2C230", "#F8D666", "#3A1A10", "#1E7F56", "#FFFFFF", ["#E8432E", "#F77F9E", "#7A3FB0", "#FF8A2B"], "#1F6F86", "#F6E9D2")]


def bloom_gadget(rng, W, H, pal=None):
    bg, disc, dk, leaf, white, br, case, two = _colors(rng, BLOOM)
    doc, k, X, Y, m = _start(W, H, bg, dk)
    pick = lambda *no: rng.choice([c for c in br if c not in no])
    S = lambda P, c, a=0.8, s=0.05, to=0.86, light=0.0: _soft(k, P, c, dk, a, s, to, None, light)
    FL, leaf_ = _blooms(k, rng, S, pick, leaf, white, dk)
    k.put(k.ell(X / 2, Y / 2, 0.45), disc)
    kind = rng.choice(["cassette", "boombox", "camera", "phone", "tv", "handheld", "radio", "vinyl"])
    cx, cy = X / 2, Y / 2 + 0.01
    s = 0.74 if X > 1.2 else 0.68                                             # width of the thing
    tilt = rng.choice([0, 0, -0.09, 0.09])
    G = lambda pts: [(cx + u * s, cy + v * s) for u, v in _rot(pts, tilt)]
    P = lambda pts: k.poly(G(pts))

    def B(x0, y0, x1, y1, r=0.03):
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        h = math.pi / 2
        q = []
        for (u, v), a in zip(((x1 - r, y0 + r), (x1 - r, y1 - r), (x0 + r, y1 - r), (x0 + r, y0 + r)), (-h, 0, h, 2 * h)):
            q += [(u + r * math.cos(a + h * i / 10), v + r * math.sin(a + h * i / 10)) for i in range(11)]
        return P(q)
    E = lambda u, v, r, r2=None: P([(u + r * math.cos(TAU * i / 90), v + (r2 or r) * math.sin(TAU * i / 90)) for i in range(90)])
    L = lambda pts, w, c=False: pen(k, G(pts), w * s, c)
    c1, c2, c3 = rng.sample(br, 3)
    size = {"cassette": (0.5, 0.32), "boombox": (0.56, 0.3), "camera": (0.46, 0.3), "phone": (0.42, 0.34), "tv": (0.45, 0.36), "handheld": (0.29, 0.46), "radio": (0.47, 0.3), "vinyl": (0.42, 0.42)}[kind]
    hw, hh = size

    def behind():
        """Leaves and flowers that look out from behind."""
        n = 22
        spots = []
        for i in range(n):
            a = TAU * (i + rng.uniform(-0.25, 0.25)) / n
            c_, s_ = math.cos(a), math.sin(a)
            q = min(hw / max(1e-6, abs(c_)), hh / max(1e-6, abs(s_)))
            u, v = G([(c_ * q, s_ * q)])[0]
            spots.append((u, v, a + tilt))
        for u, v, a in spots:                                                 # long leaves first
            for d in (-0.35, 0.3):
                leaf_(u - 0.055 * math.cos(a), v - 0.055 * math.sin(a), rng.uniform(0.14, 0.2), rng.uniform(0.05, 0.07), a + d)
        rng.shuffle(spots)
        for i, (u, v, a) in enumerate(spots[:13]):
            r = rng.uniform(0.05, 0.075)
            FL[i % 5](u + 0.045 * math.cos(a), v + 0.045 * math.sin(a), r, a + math.pi / 2 if i % 5 in (0, 1, 4) else a)
    behind()
    # ------------------------------------------------ the device
    grille = lambda u, v, r, c: None

    def cone(u, v, r, c):                                                     # a loudspeaker
        S(E(u, v, r), mix(dk, case, 0.15), 0.8, r * s * 0.3)
        S(E(u, v, r * 0.88), c, 0.8 + math.pi, r * s * 0.7, 0.9)
        S(E(u, v, r * 0.62), mix(c, dk, 0.2), 0.8 + math.pi, r * s * 0.6, 0.9)
        S(E(u, v, r * 0.3), c, 0.8, r * s * 0.3, 0.8, 0.4)

    def knob(u, v, r, c, a=0.6):
        S(E(u, v, r), c, 0.8, r * s * 0.9, 0.8, 0.2)
        k.put(L([(u, v), (u + r * 0.75 * math.cos(a), v + r * 0.75 * math.sin(a))], r * 0.22), dk)
    if kind == "cassette":
        S(B(-0.5, -0.32, 0.5, 0.32, 0.045), case, 0.9, 0.12)
        for u in (-0.46, 0.46):
            for v in (-0.28, 0.28):
                S(E(u, v, 0.016), mix(case, WHITE, 0.4), 0.8, 0.008)
        S(B(-0.44, -0.26, 0.44, 0.17, 0.035), two, 0.9, 0.05, 0.5)
        for i, c in enumerate((c1, c2, c3)):
            S(P([(-0.44, -0.075 + 0.06 * i), (0.44, -0.075 + 0.06 * i), (0.44, -0.015 + 0.06 * i), (-0.44, -0.015 + 0.06 * i)]), c, 0.0, 0.12, 0.6)
        for i in range(2):
            k.put(L([(-0.36, -0.2 + 0.055 * i), (0.36, -0.2 + 0.055 * i)], 0.006), mix(two, dk, 0.5))
        S(B(-0.27, -0.085, 0.27, 0.115, 0.09), mix(dk, case, 0.12), -2.3, 0.05)
        S(B(-0.09, -0.045, 0.09, 0.075, 0.015), mix(bg, dk, 0.55), 0.8, 0.03)
        for z in (-1, 1):
            S(E(z * 0.165, 0.015, 0.07), white, 0.8, 0.03, 0.6)
            k.put(E(z * 0.165, 0.015, 0.042), dk)
            for i in range(6):
                a = TAU * i / 6 + 0.3 * z
                k.put(L([(z * 0.165 + 0.045 * math.cos(a), 0.015 + 0.045 * math.sin(a)), (z * 0.165 + 0.028 * math.cos(a), 0.015 + 0.028 * math.sin(a))], 0.013), white)
        S(P([(-0.32, 0.32), (-0.28, 0.21), (0.28, 0.21), (0.32, 0.32)]), mix(case, dk, 0.2), 0.9, 0.05)
        for u in (-0.2, -0.09, 0.09, 0.2):
            k.put(E(u, 0.275, 0.017), dk)
    elif kind == "boombox":
        S(P([(-0.4, -0.28), (-0.4, -0.42), (0.4, -0.42), (0.4, -0.28), (0.35, -0.28), (0.35, -0.37), (-0.35, -0.37), (-0.35, -0.28)]), mix(two, dk, 0.1), 0.9, 0.03)
        S(B(-0.56, -0.3, 0.56, 0.3, 0.05), case, 0.9, 0.12)
        S(B(-0.53, -0.27, 0.53, -0.13, 0.02), two, 0.9, 0.04, 0.5)
        for i in range(14):
            k.put(L([(-0.2 + 0.03 * i, -0.24), (-0.2 + 0.03 * i, -0.24 + (0.05 if i % 3 == 0 else 0.03))], 0.005), dk)
        k.put(L([(0.02, -0.25), (0.02, -0.15)], 0.009), "#E8322E")
        for i, u in enumerate((-0.46, -0.37, -0.28, 0.32, 0.42)):
            knob(u, -0.2, 0.034, (c1, c2, c3)[i % 3], rng.uniform(0, 6))
        for z in (-1, 1):
            cone(z * 0.345, 0.085, 0.185, (c1, c2)[z > 0])
        S(B(-0.14, -0.09, 0.14, 0.13, 0.02), mix(case, WHITE, 0.2), 0.9, 0.05)
        S(B(-0.115, -0.065, 0.115, 0.075, 0.015), mix(dk, bg, 0.12), 0.8, 0.03)
        for z in (-1, 1):
            S(E(z * 0.055, 0.005, 0.034), white, 0.8, 0.02)
            k.put(E(z * 0.055, 0.005, 0.015), dk)
        for i in range(6):
            S(B(-0.138 + 0.047 * i, 0.165, -0.098 + 0.047 * i, 0.235, 0.006), (c3, two)[i > 0], 0.9, 0.02)
    elif kind == "camera":
        S(B(-0.34, -0.37, -0.22, -0.2, 0.02), c2, 0.9, 0.03)
        S(P([(-0.16, -0.24), (-0.11, -0.4), (0.13, -0.4), (0.18, -0.24)]), mix(case, dk, 0.12), 0.9, 0.05)
        S(B(-0.09, -0.37, 0.11, -0.29, 0.015), mix(WHITE, bg, 0.2), 0.8, 0.03)
        S(B(-0.46, -0.27, 0.46, 0.3, 0.06), case, 0.9, 0.13)
        S(P([(-0.46, -0.08), (0.46, -0.08), (0.46, 0.17), (-0.46, 0.17)]), two, 0.0, 0.14, 0.7)
        for i in range(5):
            for j in range(3):
                pass
        S(E(0.01, 0.03, 0.245), mix(case, dk, 0.25), 0.8, 0.07)
        S(E(0.01, 0.03, 0.205), white, 0.8, 0.05, 0.7)
        for i in range(24):
            a = TAU * i / 24
            k.put(L([(0.01 + 0.185 * math.cos(a), 0.03 + 0.185 * math.sin(a)), (0.01 + 0.198 * math.cos(a), 0.03 + 0.198 * math.sin(a))], 0.006), dk)
        S(E(0.01, 0.03, 0.165), dk, 0.8, 0.02)
        S(E(0.01, 0.03, 0.14), c1, 0.8 + math.pi, 0.13, 0.95)
        S(E(0.01, 0.03, 0.075), mix(c1, dk, 0.45), 0.8 + math.pi, 0.07, 0.95)
        k.put(E(-0.045, -0.03, 0.03, 0.022), WHITE)
        S(E(0.35, -0.175, 0.045), c3, 0.8, 0.03)
        S(E(-0.36, -0.175, 0.03), "#E8322E", 0.8, 0.02, light=0.4)
    elif kind == "phone":
        S(P(smooth([(-0.26, -0.14), (0.26, -0.14), (0.42, 0.24), (0.4, 0.34), (-0.4, 0.34), (-0.42, 0.24)], True, 10)), case, 0.9, 0.14)
        for z in (-1, 1):
            S(B(z * 0.17 - 0.05, -0.27, z * 0.17 + 0.05, -0.1, 0.02), mix(case, dk, 0.15), 0.9, 0.03)
        S(E(0, 0.1, 0.205), two, 0.8, 0.06, 0.6)
        for i in range(10):
            a = 0.9 + 0.5 * i + 0.4
            S(E(0.142 * math.cos(a), 0.1 + 0.142 * math.sin(a), 0.032), mix(case, dk, 0.7), 0.8 + math.pi, 0.02)
        S(E(0, 0.1, 0.075), c1, 0.8, 0.05)
        S(P(smooth([(-0.45, -0.36), (-0.25, -0.4), (0, -0.38), (0.25, -0.4), (0.45, -0.36), (0.46, -0.2), (0.3, -0.19), (0.25, -0.27), (0, -0.285), (-0.25, -0.27), (-0.3, -0.19), (-0.46, -0.2)], True, 10)), case, 1.3, 0.07)
        cord = [(0.4 + 0.03 * math.cos(i * 0.9) + 0.0019 * i, 0.3 + 0.0028 * i + 0.03 * math.sin(i * 0.9)) for i in range(60)]
        k.put(L(cord, 0.017), mix(case, dk, 0.35))
    elif kind == "tv":
        for z in (-1, 1):
            k.put(L([(0, -0.34), (z * 0.2, -0.56)], 0.014), mix(two, dk, 0.35))
            S(E(z * 0.2, -0.56, 0.02), c1, 0.8, 0.015)
            S(P([(z * 0.3, 0.33), (z * 0.24, 0.33), (z * 0.33, 0.47), (z * 0.36, 0.47)]), mix(two, dk, 0.4), 0.9, 0.02)
        S(B(-0.45, -0.36, 0.45, 0.36, 0.07), case, 0.9, 0.14)
        S(B(-0.4, -0.3, 0.18, 0.3, 0.06), two, 0.9, 0.05, 0.6)
        Sc = P(smooth([(-0.36, -0.24), (-0.11, -0.265), (0.14, -0.24), (0.155, 0), (0.14, 0.24), (-0.11, 0.265), (-0.36, 0.24), (-0.375, 0)], True, 10))
        S(Sc, c1, 0.8 + math.pi, 0.1, 0.8)
        for i, c in enumerate((c2, white, c3, two, c2)):                       # bands of colour, a hill and a sun
            S(_clip(Sc, P([(-0.4, 0.07 + 0.045 * i + 0.03 * math.sin(0)), *[(-0.4 + 0.6 * j / 20, 0.05 + 0.045 * i + 0.035 * math.sin(j * 0.4 + i)) for j in range(21)], (0.2, 0.4), (-0.4, 0.4)]), AND), c, 1.5, 0.03, 0.5)
        S(_clip(Sc, E(-0.1, -0.06, 0.1), AND), "#FFE9A8", 0.8, 0.06, 0.4)
        k.put(_clip(Sc, P([(-0.33, -0.3), (-0.24, -0.3), (-0.36, -0.02), (-0.45, -0.02)]), AND), mix(c1, WHITE, 0.6))
        for i in range(2):
            knob(0.315, -0.2 + 0.17 * i, 0.062, (c2, c3)[i], rng.uniform(0, 6))
        for i in range(5):
            k.put(L([(0.25, 0.13 + 0.032 * i), (0.38, 0.13 + 0.032 * i)], 0.012), mix(case, dk, 0.65))
    elif kind == "handheld":
        S(B(-0.29, -0.46, 0.29, 0.46, 0.05), case, 0.9, 0.12)
        S(B(-0.24, -0.41, 0.24, 0.0, 0.04), mix(dk, case, 0.25), 0.9, 0.04)
        S(B(-0.17, -0.36, 0.17, -0.06, 0.01), "#A9C24A", 0.8 + math.pi, 0.05, 0.5)
        g_ = 0.034                                                            # a small picture in blocks
        art = rng.choice([["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"], ["0011100", "0111110", "1101011", "1111111", "1010101", "1010101"], ["0010000", "0011100", "0111110", "1111111", "0110110", "0110110"]])
        for j, row in enumerate(art):
            for i, z in enumerate(row):
                if z == "1":
                    u, v = -0.119 + g_ * i, -0.312 + g_ * j
                    k.put(P([(u, v), (u + g_ * 1.03, v), (u + g_ * 1.03, v + g_ * 1.03), (u, v + g_ * 1.03)]), "#23381E")
        q = 0.05
        S(P([(-0.155 - q / 2, 0.09), (-0.155 + q / 2, 0.09), (-0.155 + q / 2, 0.14), (-0.08, 0.14), (-0.08, 0.14 + q), (-0.155 + q / 2, 0.14 + q), (-0.155 + q / 2, 0.24), (-0.155 - q / 2, 0.24), (-0.155 - q / 2, 0.14 + q), (-0.23, 0.14 + q), (-0.23, 0.14), (-0.155 - q / 2, 0.14)]), mix(dk, case, 0.2), 0.8, 0.02)
        S(E(0.17, 0.12, 0.05), c1, 0.8, 0.035)
        S(E(0.08, 0.19, 0.05), c2, 0.8, 0.035)
        for z in (-0.07, 0.04):
            S(P([(z - 0.03 + p, 0.31 + q_) for p, q_ in _rot([(0.045 * math.cos(TAU * i / 30), 0.016 * math.sin(TAU * i / 30)) for i in range(30)], -0.4)]), two, 0.8, 0.01)
        for i in range(5):
            k.put(L([(0.1 + 0.03 * i, 0.4), (0.13 + 0.03 * i, 0.32)], 0.012), mix(case, dk, 0.6))
    elif kind == "radio":
        S(P([(-0.3, -0.28), (-0.3, -0.4), (0.3, -0.4), (0.3, -0.28), (0.26, -0.28), (0.26, -0.355), (-0.26, -0.355), (-0.26, -0.28)]), mix(two, dk, 0.1), 0.9, 0.03)
        k.put(L([(0.38, -0.28), (0.6, -0.66)], 0.013), mix(white, dk, 0.35))
        S(E(0.6, -0.66, 0.02), c1, 0.8, 0.015)
        S(B(-0.47, -0.3, 0.47, 0.3, 0.09), case, 0.9, 0.13)
        S(B(-0.42, -0.25, 0.04, 0.25, 0.06), two, 0.9, 0.05, 0.6)
        for i in range(8):
            for j in range(8):
                u, v = -0.365 + 0.05 * i, -0.19 + 0.054 * j
                if not ((i in (0, 7)) and (j in (0, 7))):
                    k.put(E(u, v, 0.013), mix(two, dk, 0.72))
        S(E(0.25, -0.06, 0.155), white, 0.8, 0.05, 0.5)
        for i in range(19):
            a = -math.pi * 1.05 + math.pi * 1.1 * i / 18
            k.put(L([(0.25 + 0.135 * math.cos(a), -0.06 + 0.135 * math.sin(a)), (0.25 + (0.105 if i % 3 == 0 else 0.12) * math.cos(a), -0.06 + (0.105 if i % 3 == 0 else 0.12) * math.sin(a))], 0.006), dk)
        a = rng.uniform(-2.6, -0.5)
        k.put(L([(0.25, -0.06), (0.25 + 0.115 * math.cos(a), -0.06 + 0.115 * math.sin(a))], 0.01), "#E8322E")
        S(E(0.25, -0.06, 0.05), c1, 0.8, 0.035)
        for i, u in enumerate((0.16, 0.25, 0.34)):
            S(E(u, 0.185, 0.034), (c2, c3, c1)[i], 0.8, 0.025)
    else:                                                                     # a record in its sleeve
        S(E(0.17, 0.0, 0.37), "#17131A", 0.8, 0.05)
        for i in range(6):
            k.put(_clip(L([(0.17 + (0.34 - 0.036 * i) * math.cos(TAU * j / 90), (0.34 - 0.036 * i) * math.sin(TAU * j / 90)) for j in range(90)], 0.0045, True), E(0.17, 0, 0.36), AND), "#4A4350")
        S(E(0.17, 0, 0.12), c1, 0.8, 0.05)
        k.put(E(0.17, 0, 0.016), white)
        Sl = P([(-0.42, -0.42), (0.28, -0.42), (0.28, 0.42), (-0.42, 0.42)])
        S(Sl, case, 0.9, 0.09)
        In = P([(-0.38, -0.38), (0.24, -0.38), (0.24, 0.38), (-0.38, 0.38)])
        how = rng.choice(["rings", "sun", "waves"])
        S(In, two, 0.9, 0.05, 0.4)
        if how == "rings":
            for i, c in enumerate((c1, white, c2, c3)):
                S(_clip(In, E(-0.07, 0.05, 0.3 - 0.07 * i), AND), c, 0.8, 0.05, 0.7)
        elif how == "sun":
            S(_clip(In, E(-0.07, -0.02, 0.22), AND), c1, 1.57, 0.12)
            for i in range(5):
                v = 0.02 + 0.075 * i
                S(_clip(In, P([(-0.4, v)] + [(-0.4 + 0.68 * j / 24, v + 0.02 * math.sin(j * 0.5 + i)) for j in range(25)] + [(0.28, 0.5), (-0.4, 0.5)]), AND), (c2, white, c3, case, c2)[i], 1.57, 0.04, 0.6)
        else:
            for i in range(6):
                S(_clip(In, P([(-0.4 + 0.68 * j / 30, -0.3 + 0.12 * i + 0.06 * math.sin(j * 0.42 + i * 0.6)) for j in range(31)] + [(0.28, 0.6), (-0.4, 0.6)]), AND), (c1, c2, white, c3, case, c1)[i], 1.57, 0.05, 0.6)
    # ------------------------------------------------ flowers in front: two bunches that leave the middle free
    corner = rng.choice([1, -1])
    for z, big in ((corner, 1.0), (-corner, 0.72)):
        ax, ay = G([(z * hw * 0.86, (hh if z == corner else -hh) * 0.9)])[0]
        sg = 1 if z == corner else -1
        for i in range(8):
            a = TAU * i / 8 + 0.2
            leaf_(ax + 0.03 * math.cos(a), ay + 0.03 * math.sin(a), rng.uniform(0.12, 0.17) * big, 0.06 * big, a)
        F = [(0.0, 0.0, 0.092), (-0.13 * z, 0.035 * sg, 0.068), (0.1 * z, 0.055 * sg, 0.062), (0.015 * z, -0.125 * sg, 0.062), (0.125 * z, -0.075 * sg, 0.056), (-0.235 * z, 0.075 * sg, 0.05), (0.08 * z, -0.2 * sg, 0.044)]
        order = [2, 3, 2, 0, 1, 2, 4]
        rng.shuffle(order)
        for (u, v, r), q in list(zip(F, order))[::-1]:
            a = math.atan2(v, u) + math.pi / 2 if u or v else 0
            FL[q](ax + u * big, ay + v * big, r * big, a if q in (0, 1, 4) else rng.uniform(0, 6))
        for i in range(5):                                                    # berries
            a = rng.uniform(0, TAU)
            S(k.ell(ax + 0.17 * big * math.cos(a) * 0.9, ay + 0.13 * big * math.sin(a), 0.013), pick(), 0.8, 0.01)
    seal(doc, W, H)
    nm = {"cassette": "Cassette Tape", "boombox": "Boombox", "camera": "Film Camera", "phone": "Rotary Phone", "tv": "Television", "handheld": "Handheld Game", "radio": "Radio", "vinyl": "Vinyl Record"}[kind]
    title = "Retro %s With Blooming Flowers And Leaves, Nostalgic Floral Vintage Device, Bold Shaded Poster Illustration" % nm
    return doc, _out("bloom_gadget", "Flowery Retro %s" % nm, title, ["Retro %s With Flowers" % nm, "Floral Vintage Device", "Nostalgic Flower Poster"], "An old %s surrounded by bright flowers and leaves with soft dark shading." % nm.lower(),
                     [nm.lower(), "flowers", "retro", "vintage", "floral", "nostalgia", "1980s", "1990s", "music", "summer", "poster", "leaves", "technology"], [case, two, *br[:2]], bg)


# ---------------------------------------------------------------- a room that opens on the world outside
#         wall, wall low, floor, dark, furniture 2, sky, sun, cloud, hills, light accent
ROOM = [("#7DBFA3", "#8CCBB0", "#B9BDBE", "#262C45", ["#F2F4F5", "#E8889A", "#C9A14A"], "#FFD944", "#F4623C", "#FFFFFF", ["#2E8F86", "#1F6F78"], "#FFB48A"), ("#E88D7D", "#F09E8C", "#F3D9BE", "#43193A", ["#FFF1DE", "#5E8FB8", "#E8B23A"], "#8FD3E8", "#FFE36B", "#FFFFFF", ["#3E8E7E", "#2A6B6B"], "#FFE9A8"),
        ("#3E4E9A", "#4A5CAE", "#8791C9", "#141838", ["#F4EEDC", "#F2776B", "#F6C445"], "#F6A08A", "#FFF0B8", "#FFE1D2", ["#8A4B9A", "#5E3580"], "#FFD98A"), ("#F0C86A", "#F5D584", "#E6B07A", "#4A2320", ["#FFF6E6", "#D8573E", "#3E8E9A"], "#3A2F7A", "#FFE9B8", "#8E7CD0", ["#5A3FA0", "#40297A"], "#FFF3C8"),
        ("#C9B8E4", "#D6C8EC", "#EFE6F4", "#33215A", ["#FFFFFF", "#F2895E", "#3FA594"], "#BDE8F2", "#FF8A6B", "#FFFFFF", ["#6CB88A", "#3F9478"], "#FFD9A0")]


def split_room(rng, W, H, pal=None):
    wall, low, floor, dark, (pale, soft, gold), sky, sun, cloud, hills, glow = _colors(rng, ROOM)
    doc, k, X, Y, m = _start(W, H, sky, dark)
    page = _page(W, H)
    side = rng.choice([1, -1])                                                # the hinge lies on the left (1) or the right
    cut = Y * rng.uniform(0.47, 0.53)
    ang = -side * rng.uniform(0.2, 0.27) * (1.25 if X < 1.2 else 0.8)
    hinge = (-0.12 * X if side > 0 else 1.12 * X, cut)
    # ------------------------------------------------ the world in the gap
    gx = X * (0.62 if side > 0 else 0.38) + rng.uniform(-0.06, 0.06)
    r = 0.235 if X > 1.2 else 0.2
    k.put(k.poly([(-0.1, -0.1), (X + 0.1, -0.1), (X + 0.1, Y + 0.1), (-0.1, Y + 0.1)]), sky)
    for q in range(5, 0, -1):
        k.put(k.ell(gx, cut - 0.02, r + 0.07 * q), mix(sky, sun, 0.09 * (6 - q)))
    k.put(k.ell(gx, cut - 0.02, r), sun)

    def puff(x, y, w):
        B = _merge([q for u, v, z in ((0, 0, 0.32), (-0.38, 0.06, 0.24), (0.36, 0.05, 0.26), (0.68, 0.12, 0.17), (-0.68, 0.13, 0.16)) for q in k.ell(x + u * w, y - v * 0 - z * 0.3 * w + v * w * 0.4, z * w)] + k.poly([(x - 0.8 * w, y), (x + 0.82 * w, y), (x + 0.82 * w, y + 0.16 * w), (x - 0.8 * w, y + 0.16 * w)]))
        k.put(_clip(B, k.poly([(x - 2 * w, y - 2 * w), (x + 2 * w, y - 2 * w), (x + 2 * w, y + 0.16 * w), (x - 2 * w, y + 0.16 * w)]), AND), cloud)
    for j, (c, a, v0) in enumerate(((mix(hills[0], sky, 0.35), 0.03, -0.075), (hills[0], 0.028, -0.035), (hills[1], 0.02, 0.0))):
        ph = rng.uniform(0, 6)
        k.put(k.poly([(-0.1, Y)] + [(-0.1 + (X + 0.2) * i / 80, cut + v0 + a * math.sin(i / 80 * X * (7 + 3 * j) + ph) + a * 0.5 * math.sin(i / 80 * X * 17 + ph * 2)) for i in range(81)] + [(X + 0.1, Y)]), c)
    for z in (0.25, 0.86):
        puff(X * (z if side > 0 else 1 - z), cut - rng.uniform(0.1, 0.2) * (1 if z > 0.5 else 0.5), 0.1)
    for i in range(5):                                                        # birds
        u, v = gx + (rng.uniform(-0.3, 0.3)), cut - rng.uniform(0.12, 0.24)
        k.put(pen(k, smooth([(u - 0.018, v - 0.008), (u - 0.008, v - 0.013), (u, v), (u + 0.008, v - 0.013), (u + 0.018, v - 0.008)], False, 6), 0.0035), dark)

    # ------------------------------------------------ the room, drawn twice: as it stands and tilted open
    fl = Y * 0.8
    ox = X * (0.5)
    lamp_x, win_x, sofa_x, plant_x = X * (0.27 if side > 0 else 0.73), X * (0.12 if side > 0 else 0.88), X * 0.5, X * (0.86 if side > 0 else 0.14)
    if X < 1.2:
        lamp_x, win_x = X * (0.42 if side > 0 else 0.58), X * (0.12 if side > 0 else 0.88)
    fr = [(rng.choice(["ball", "arch", "hills", "face", "stripes"]), rng.choice([0, 1])) for _ in range(4)]
    seat = rng.choice(["sofa", "bed", "chair"])
    cat = rng.random() < 0.75
    look = rng.choice([1, -1])

    def room(T, clip, upper):
        k.clip = clip
        P = lambda pts: k.poly([T(p) for p in pts])
        R = lambda x0, y0, x1, y1: P([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        E = lambda x, y, a, b=None: P([(x + a * math.cos(TAU * i / 72), y + (b or a) * math.sin(TAU * i / 72)) for i in range(72)])
        L = lambda pts, w: pen(k, [T(p) for p in pts], w)

        def put(S, c, light=None):
            if S:
                k.put(S, c)
        put(R(-1, -1, X + 1, fl), wall)
        # soft light on the wall, in even steps
        for q in range(14):
            t = q / 14
            put(R(-1, fl - (fl - cut) * (1 - t) - 0.0, X + 1, fl), mix(wall, low, t))
        put(R(-1, fl, X + 1, Y + 1), floor)
        put(R(-1, fl - 0.028, X + 1, fl), mix(wall, WHITE, 0.45))
        # light from the window falls on the floor
        put(P([(win_x - 0.12, fl), (win_x + 0.12, fl), (win_x + 0.12 + side * 0.34, Y + 0.02), (win_x - 0.12 + side * 0.3, Y + 0.02)]), mix(floor, glow, 0.65))
        # window through both halves
        wx0, wx1, wy0, wy1 = win_x - 0.125, win_x + 0.125, cut - 0.26, cut + 0.17
        put(R(wx0 - 0.014, wy0 - 0.014, wx1 + 0.014, wy1 + 0.014), pale)
        put(R(wx0, wy0, wx1, wy1), dark)
        put(E(win_x + 0.045, wy0 + 0.09, 0.034), glow)
        for u, v in ((-0.08, 0.05), (-0.03, 0.13), (0.09, 0.2), (-0.09, 0.27), (0.02, 0.33), (0.08, 0.38)):
            put(E(win_x + u, wy0 + v, 0.004), glow)
        put(L([(win_x, wy0), (win_x, wy1)], 0.011), pale)
        put(L([(wx0, cut - 0.045), (wx1, cut - 0.045)], 0.011), pale)
        put(R(wx0 - 0.03, wy1 + 0.014, wx1 + 0.03, wy1 + 0.036), pale)
        for z in (-1, 1):                                                     # curtains
            C = [(win_x + z * (0.15 + 0.012 * math.sin(i * 0.5)), wy0 - 0.03 + (wy1 - wy0 + 0.1) * i / 20) for i in range(21)]
            D = [(win_x + z * (0.215 + 0.01 * math.sin(i * 0.4 + 1)), wy0 - 0.03 + (wy1 - wy0 + 0.1) * i / 20) for i in range(21)]
            put(P(C + D[::-1]), soft)
            put(L([(win_x + z * 0.18, wy0 - 0.02), (win_x + z * 0.185, wy1 + 0.06)], 0.004), mix(soft, dark, 0.3))
        put(L([(win_x - 0.24, wy0 - 0.035), (win_x + 0.24, wy0 - 0.035)], 0.012), dark)
        # pictures
        base = lamp_x + side * 0.2
        for i, (kind, z) in enumerate(fr[:3 if X > 1.2 else 1]):
            x, y, w, h = base + side * (0.12 + 0.25 * i), cut - (0.255 if i % 2 == 0 else 0.215), 0.075, 0.095 if i % 2 == 0 else 0.075
            put(R(x - w - 0.012, y - h - 0.012, x + w + 0.012, y + h + 0.012), (dark, gold, pale)[i])
            In = R(x - w, y - h, x + w, y + h)
            put(In, (soft, pale, mix(soft, WHITE, 0.5))[i])
            q = lambda S, c: put(_clip(S, In, AND), c)
            if kind == "ball":
                q(E(x, y - 0.03, 0.035), pale if i != 1 else soft)
                q(P([(x, y - 0.02), (x + 0.045, y + 0.07), (x - 0.045, y + 0.07)]), dark)
            elif kind == "arch":
                for j, c in enumerate((dark, gold, wall)):
                    q(_merge(E(x, y + 0.01, 0.06 - 0.018 * j) + R(x - 0.06 + 0.018 * j, y + 0.01, x + 0.06 - 0.018 * j, y + h)), c)
            elif kind == "hills":
                q(E(x + 0.02, y - 0.03, 0.026), gold)
                q(P([(x - w, y + 0.02), (x - 0.02, y - 0.02), (x + w, y + 0.05), (x + w, y + h), (x - w, y + h)]), wall)
                q(P([(x - w, y + 0.06), (x + 0.03, y + 0.02), (x + w, y + 0.07), (x + w, y + h), (x - w, y + h)]), dark)
            elif kind == "face":
                q(E(x, y, 0.045, 0.058), dark)
                q(E(x - 0.016, y - 0.012, 0.008, 0.012), pale)
                q(E(x + 0.016, y - 0.012, 0.008, 0.012), pale)
                q(L([(x - 0.018, y + 0.022), (x, y + 0.03), (x + 0.018, y + 0.022)], 0.005), pale)
            else:
                for j in range(6):
                    q(P([(x - w + 0.04 * j - 0.04, y - h), (x - w + 0.04 * j - 0.02, y - h), (x - w + 0.04 * j + 0.04, y + h), (x - w + 0.04 * j + 0.02, y + h)]), (dark, gold)[j % 2])
        # shelf with things
        sx = plant_x - side * (0.24 if X > 1.2 else 0.1)
        if X > 1.2:
            pass
        # pendant lamp and its light
        ly = cut - 0.2
        put(L([(lamp_x, -1), (lamp_x, ly)], 0.0045), dark)
        for q in range(16):
            t0, t1 = q / 16, (q + 1.04) / 16
            f0 = lambda t: 0.05 + 0.2 * t
            put(P([(lamp_x - f0(t0), ly + 0.05 + 0.3 * t0), (lamp_x + f0(t0), ly + 0.05 + 0.3 * t0), (lamp_x + f0(t1), ly + 0.05 + 0.3 * t1), (lamp_x - f0(t1), ly + 0.05 + 0.3 * t1)]), mix(glow, wall, 0.12 + 0.88 * t0 ** 0.7)) if ly + 0.05 + 0.3 * t1 < cut + 0.002 else None
        put(P([(lamp_x + 0.085 * math.cos(math.pi + math.pi * i / 40), ly + 0.055 + 0.105 * math.sin(math.pi + math.pi * i / 40)) for i in range(41)]), dark)
        put(E(lamp_x, ly + 0.056, 0.026), glow)
        put(R(lamp_x - 0.014, ly - 0.075, lamp_x + 0.014, ly - 0.03), dark)
        # rug, seat, table, plant
        put(P([(sofa_x + (0.42 if X > 1.2 else 0.3) * math.cos(TAU * i / 80), fl + (Y - fl) * 0.52 + 0.052 * math.sin(TAU * i / 80)) for i in range(80)]), soft)
        put(P([(sofa_x + (0.35 if X > 1.2 else 0.25) * math.cos(TAU * i / 80), fl + (Y - fl) * 0.52 + 0.04 * math.sin(TAU * i / 80)) for i in range(80)]), mix(soft, WHITE, 0.35))
        f0 = fl + 0.045
        big = 1.0 if X > 1.2 else 0.78
        x = sofa_x

        def rr(x0, y0, x1, y1, q):
            return P([(u + q * math.cos(a), v + q * math.sin(a)) for (u, v), b in zip(((x1 - q, y0 + q), (x1 - q, y1 - q), (x0 + q, y1 - q), (x0 + q, y0 + q)), (-1, 0, 1, 2)) for a in (math.pi / 2 * (b + i / 8) for i in range(9))])
        if seat == "sofa":
            w = 0.27 * big
            for z in (-1, 1):
                put(R(x + z * (w - 0.03) - 0.008, f0 - 0.03, x + z * (w - 0.03) + 0.008, f0), dark)
            put(rr(x - w, f0 - 0.27, x + w, f0 - 0.06, 0.045), dark)
            put(rr(x - w + 0.03, f0 - 0.125, x - 0.003, f0 - 0.06, 0.02), mix(dark, WHITE, 0.18))
            put(rr(x + 0.003, f0 - 0.125, x + w - 0.03, f0 - 0.06, 0.02), mix(dark, WHITE, 0.18))
            for z in (-1, 1):
                put(rr(x + z * w - 0.035, f0 - 0.175, x + z * w + 0.035, f0 - 0.03, 0.03), mix(dark, WHITE, 0.09))
            put(R(x - w, f0 - 0.065, x + w, f0 - 0.03), dark)
            put(P(_rot([(x + side * 0.15 * big + u, f0 - 0.165 + v) for u, v in ((-0.05, -0.05), (0.05, -0.05), (0.05, 0.05), (-0.05, 0.05))], 0.25, x + side * 0.15 * big, f0 - 0.165)), gold)
            top = f0 - 0.27
        elif seat == "bed":
            w = 0.3 * big
            put(rr(x + side * w - 0.02, f0 - 0.3, x + side * w + 0.02, f0, 0.015), dark)
            put(rr(x - side * w - 0.016, f0 - 0.17, x - side * w + 0.016, f0, 0.012), dark)
            put(R(x - w, f0 - 0.06, x + w, f0 - 0.02), dark)
            put(rr(x - w, f0 - 0.14, x + w, f0 - 0.05, 0.02), pale)
            put(rr(x - w if side > 0 else x - w + 0.17 * big, f0 - 0.17, x + w - 0.17 * big if side > 0 else x + w, f0 - 0.045, 0.028), gold)
            for j in range(4):
                u = (x - w + 0.05 + 0.085 * big * j) if side > 0 else (x + w - 0.05 - 0.085 * big * j)
                put(R(u - 0.012, f0 - 0.17, u + 0.012, f0 - 0.045), mix(gold, WHITE, 0.4))
            put(rr(x + side * (w - 0.1) - 0.065, f0 - 0.195, x + side * (w - 0.1) + 0.065, f0 - 0.13, 0.03), WHITE)
            top = f0 - 0.17
        else:
            w = 0.14 * big
            for z in (-1, 1):
                put(P([(x + z * w * 0.8, f0 - 0.05), (x + z * w * 0.8 + z * 0.02, f0), (x + z * w * 0.8 + z * 0.006, f0), (x + z * w * 0.8 - z * 0.016, f0 - 0.05)]), gold)
            put(rr(x - w, f0 - 0.31, x + w, f0 - 0.05, 0.07), dark)
            put(rr(x - w * 0.72, f0 - 0.13, x + w * 0.72, f0 - 0.06, 0.025), mix(dark, WHITE, 0.2))
            for z in (-1, 1):
                put(rr(x + z * w - 0.028, f0 - 0.18, x + z * w + 0.028, f0 - 0.045, 0.025), mix(dark, WHITE, 0.1))
            top = f0 - 0.31
        if cat:                                                               # a cat on the rug
            u, v, c = x - side * 0.2 * big, fl + (Y - fl) * 0.52, dark
            put(L(smooth([(u + side * 0.05, v - 0.008), (u + side * 0.11, v + 0.012), (u + side * 0.15, v - 0.012), (u + side * 0.17, v - 0.045)], False, 10), 0.016), c)
            put(P(smooth([(u - 0.05, v + 0.004), (u - 0.045, v - 0.055), (u - 0.012, v - 0.095), (u + 0.02, v - 0.095), (u + 0.05, v - 0.045), (u + 0.055, v + 0.004)], True, 10)), c)
            put(E(u, v - 0.115, 0.036, 0.031), c)
            for z in (-1, 1):
                put(P([(u + z * 0.008, v - 0.14), (u + z * 0.029, v - 0.17), (u + z * 0.036, v - 0.12)]), c)
        # small table with a vase
        tx = x + side * (w + 0.13)
        if X > 1.0 - 1e-6 and 0.08 < tx < X - 0.08:
            put(L([(tx, f0 - 0.13), (tx, f0)], 0.013), gold)
            put(E(tx, f0, 0.05, 0.011), gold)
            put(R(tx - 0.075, f0 - 0.15, tx + 0.075, f0 - 0.13), pale)
            put(P(smooth([(tx - 0.03, f0 - 0.15), (tx - 0.042, f0 - 0.19), (tx - 0.018, f0 - 0.225), (tx - 0.024, f0 - 0.25), (tx + 0.024, f0 - 0.25), (tx + 0.018, f0 - 0.225), (tx + 0.042, f0 - 0.19), (tx + 0.03, f0 - 0.15)], True, 8)), dark)
            for z, h_, c in ((-0.05, 0.14, soft), (0.0, 0.19, gold), (0.055, 0.12, pale)):
                put(L(smooth([(tx, f0 - 0.25), (tx + z * 0.4, f0 - 0.25 - h_ * 0.6), (tx + z, f0 - 0.25 - h_)], False, 8), 0.006), hills[1])
                for j in range(6):
                    a = TAU * j / 6
                    put(E(tx + z + 0.017 * math.cos(a), f0 - 0.25 - h_ + 0.017 * math.sin(a), 0.0125), c)
                put(E(tx + z, f0 - 0.25 - h_, 0.01), dark)
        # a tall plant that is cut in two
        px = plant_x if X > 1.2 else X * (0.88 if side > 0 else 0.12)
        put(P([(px - 0.06, f0 - 0.12), (px + 0.06, f0 - 0.12), (px + 0.045, f0), (px - 0.045, f0)]), gold)
        put(R(px - 0.066, f0 - 0.14, px + 0.066, f0 - 0.115), mix(gold, dark, 0.2))
        put(L(smooth([(px, f0 - 0.13), (px - 0.012, cut), (px + 0.012, cut - 0.2)], False, 12), 0.013), mix(hills[1], dark, 0.3))
        for j in range(9):
            y = f0 - 0.21 - (f0 - 0.21 - cut + 0.22) * j / 8
            z = 1 if j % 2 else -1
            a = -math.pi / 2 + z * (1.15 - 0.08 * j)
            Lf = 0.155 - 0.008 * j
            M = smooth([(0, 0), (Lf * 0.45, -0.036), (Lf, 0), (Lf * 0.45, 0.036)], True, 10)
            put(P([(px + u, y + v) for u, v in _rot(M, a)]), hills[j % 2])
            put(L([(px, y), (px + Lf * 0.85 * math.cos(a), y + Lf * 0.85 * math.sin(a))], 0.003), mix(hills[j % 2], WHITE, 0.4))
        k.clip = page
    big = 6
    turn = lambda p: _rot([p], ang, *hinge)[0]
    lower = k.poly([(-big, cut), (big, cut), (big, big), (-big, big)])
    U = [turn(p) for p in ((-big, cut), (big, cut), (big, -big), (-big, -big))]
    upper = k.poly(U)
    # shade of the open lid, then both halves with a pale edge
    room(lambda p: p, _clip(lower, page, AND), False)
    k.put(k.poly([(-0.1, cut - 0.007), (X + 0.1, cut - 0.007), (X + 0.1, cut + 0.007), (-0.1, cut + 0.007)]), pale)
    room(turn, _clip(upper, page, AND), True)
    k.put(k.poly([turn(p) for p in ((-big, cut - 0.007), (big, cut - 0.007), (big, cut + 0.007), (-big, cut + 0.007))]), pale)
    seal(doc, W, H)
    title = "Room Cut Open On A Landscape With Sun, Clouds And Hills, Surreal Interior, Dream And Escape Concept Illustration"
    return doc, _out("split_room", "Room Opens On The World", title, ["Surreal Room Illustration", "Escape From Home Concept", "Dream Landscape Interior"], "The upper half of a living room is tilted up like a lid, and behind it lies a bright landscape with a big sun.",
                     ["surreal", "room", "interior", "landscape", "window", "dream", "escape", "imagination", "home", "sun", "freedom", "travel", "concept"], [wall, dark, sun, sky], wall)


STYLES = {"split_room": "Room cut open on a landscape", "bloom_gadget": "Retro devices full of flowers", "windup_toys": "Wind-up tin toys, old toy box art"}
GENERATORS = {k: globals()[k] for k in STYLES}
