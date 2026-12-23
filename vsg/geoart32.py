"""Characters after the references (own designs):
  astro_ride  - an astronaut rides an animal through space, shaded like an airbrushed shirt print
  groove_gang - things with faces, rubber arms and big shoes out for a walk"""
import math

import pyclipper as pc

from .core import luminance, mix
from .geoart import AND, SUB, _clip, _out, _rot
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge, _star
from .geoart21 import _start
from .geoart30 import _rim
from .geoart5 import _off
from .retro3d import seal


def _limb(L, w0, w1):
    """The outline of a bent limb through the points L whose width changes from w0 to w1 -> [ring, end, end] as point lists."""
    z = len(L)
    U, D = [], []
    for i, (u, v) in enumerate(L):
        p, q = L[max(0, i - 1)], L[min(z - 1, i + 1)]
        d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        w = (w0 + (w1 - w0) * i / (z - 1)) / 2
        U.append((u + (q[1] - p[1]) / d * w, v - (q[0] - p[0]) / d * w))
        D.append((u - (q[1] - p[1]) / d * w, v + (q[0] - p[0]) / d * w))
    ring = lambda c, r: [(c[0] + r * math.cos(TAU * i / 40), c[1] + r * math.sin(TAU * i / 40)) for i in range(40)]
    return U + D[::-1], ring(L[0], w0 / 2), ring(L[-1], w1 / 2)


# ---------------------------------------------------------------- astronauts
#        space, cloud, lines and shade, animal, second, suit, visor, glow, planets
SPACE = [("#17102A", "#36205E", "#0E0818", "#F27C84", "#F7B23C", "#ECE8F8", "#4A2A86", "#D6F04A", ["#3FB59A", "#F29A3C", "#7FD8D0"]), ("#0E1C3F", "#1D3A78", "#081026", "#FFC63A", "#F2643D", "#FFFFFF", "#1E4FA8", "#7CF0E0", ["#F2648C", "#7FB8F2", "#F7D06A"]), ("#F6D3C0", "#F9B8A6", "#2A1440", "#5B7FE0", "#F2C23C", "#FFFFFF", "#5A2F86", "#FF7A5C", ["#F2643D", "#3FA594", "#8A5AC8"]),
         ("#F4B63A", "#F7CB6A", "#2B1320", "#E8557A", "#2FA39A", "#FFF8EC", "#2B3F7E", "#6FE0D0", ["#D8432E", "#2F8FA0", "#7A3FA0"]), ("#0B2E33", "#14525A", "#051619", "#8FD0F0", "#FFB23C", "#F2F7F4", "#6A2F8A", "#FFE04E", ["#F27C5A", "#B6E05A", "#C98AF0"]), ("#C9B4F2", "#DCCDF8", "#22123E", "#F28A4B", "#FFE06A", "#FFFFFF", "#33307E", "#FF8FC0", ["#4FB8A8", "#F2648C", "#5A6FD8"])]


def astro_ride(rng, W, H, pal=None):
    bg, cloud, dk, skin, two, suit, visor, glow, planets = _colors(rng, SPACE)
    doc, k, X, Y, m = _start(W, H, bg, dk)
    f = rng.choice([1, -1])
    night = luminance(bg) < 0.25
    v = rng.uniform
    cx, cy = X / 2, Y / 2
    # what glows behind: a splash, coloured rings, a striped sun or a planet's horizon
    ph = [v(0, 6) for _ in range(3)]
    wob = lambda R0, a=1.0: k.poly([(cx + (R0 + a * 0.035 * math.sin(3 * t + ph[0]) + a * 0.022 * math.sin(5 * t + ph[1])) * 1.12 * math.cos(t), cy + (R0 + a * 0.035 * math.sin(3 * t + ph[0]) + a * 0.022 * math.sin(4 * t + ph[2])) * math.sin(t)) for t in (TAU * i / 160 for i in range(160))])
    back = rng.choice(["splash", "rings", "rings", "sun", "sun", "horizon"])
    if back == "splash":
        k.put(wob(0.44), cloud)
        for i in range(9):
            t, r = v(0, TAU), v(0.012, 0.035)
            k.put(k.ell(cx + 0.55 * math.cos(t), cy + 0.485 * math.sin(t), r, r * 0.9), cloud)
        k.put(wob(0.36), mix(cloud, WHITE if not night else bg, 0.22))
    elif back == "rings":
        cs_ = [cloud, planets[0], two, skin, planets[2], cloud]
        for i, c in enumerate(cs_):
            k.put(wob(0.66 - 0.062 * i, 1.4 - 0.1 * i), mix(c, bg, 0.42 if 0 < i < 5 else 0.0))
    elif back == "sun":
        C = k.ell(cx, cy - 0.02, 0.43)
        for i in range(24):
            y = cy - 0.45 + 0.86 * i / 24
            k.put(_clip(C, k.poly([(-1, y), (X + 1, y), (X + 1, y + 0.05), (-1, y + 0.05)]), AND), mix(mix(two, WHITE, 0.15), skin, i / 23) if night else mix(mix(cloud, WHITE, 0.5), two, 0.75 * i / 23))
        for i in range(6):
            y = cy + 0.05 + 0.062 * i
            k.put(_clip(C, k.poly([(-1, y), (X + 1, y), (X + 1, y + 0.007 + 0.006 * i), (-1, y + 0.007 + 0.006 * i)]), AND), bg)
    else:
        for i in range(5):
            k.put(k.ell(cx, cy + 1.42, 1.22 + 0.05 * (4 - i)), mix(bg, cloud, 0.25 + 0.15 * i))
        G0 = k.ell(cx, cy + 1.42, 1.2)
        k.put(G0, mix(planets[1], bg, 0.25))
        k.put(_clip(G0, k.ell(cx, cy + 1.46, 1.2), AND), mix(planets[1], bg, 0.45))
        for u, w, r in ((-0.6, 0.42, 0.05), (-0.32, 0.36, 0.035), (0.05, 0.4, 0.06), (0.4, 0.36, 0.04), (0.66, 0.44, 0.05), (-0.12, 0.46, 0.03)):
            Z = _clip(k.ell(cx + u, cy + w, r, r * 0.35), G0, AND)
            if Z:
                k.put(Z, mix(planets[1], dk, 0.5))
                k.put(_clip(Z, k.ell(cx + u, cy + w + 0.008, r, r * 0.35), AND), mix(planets[1], dk, 0.32))
    sc = WHITE if night else mix(cloud, WHITE, 0.75)
    for _ in range(int(46 * X * Y)):
        x, y = v(0, X), v(0, Y)
        if back == "horizon" and math.hypot(x - cx, y - cy - 1.42) < 1.23:
            continue
        r = v(0.0016, 0.004)
        if rng.random() < 0.16:
            q = r * 4.2
            k.put(k.poly([(x + (q if i % 2 == 0 else q * 0.2) * math.cos(TAU * i / 8), y + (q if i % 2 == 0 else q * 0.2) * math.sin(TAU * i / 8)) for i in range(8)]), sc)
        else:
            k.put(k.ell(x, y, r), sc)
    for _ in range(4):
        x, y, L = v(0.05, X - 0.1), v(0.05, Y * (0.45 if back == "horizon" else 0.7)), v(0.06, 0.12)
        k.put(k.poly([(x, y), (x + L, y + L * 0.42 - 0.0025), (x + L + 0.002, y + L * 0.42 + 0.0012)]), sc)
    lw = 0.0052

    def body(R, c, size=0.05, to=0.62, ang=None):
        if R:
            k.put(_off(R, lw * k.U, pc.JT_ROUND), dk)
            _rim(k, R, c, dk, size, to, None, (0.9 if f > 0 else math.pi - 0.9) if ang is None else ang)

    # ------------------------------------------------ planets round about
    def planet(x, y, r, c, kind):
        C = k.ell(x, y, r)
        ring = [(1.75 * r * math.cos(t), 0.42 * r * math.sin(t)) for t in (TAU * i / 100 for i in range(100))]
        ring2 = [(1.35 * r * math.cos(t), 0.27 * r * math.sin(t)) for t in (TAU * i / 100 for i in range(100))]
        A = lambda P: k.poly([(x + p, y + q) for p, q in _rot(P, -0.35)])
        if kind == "ring":
            Z = _clip(A(ring), A(ring2), SUB)
            k.put(_off(Z, lw * k.U, pc.JT_ROUND), dk)
            k.put(Z, two)
        body(C, c, r * 0.85)
        if kind == "ring":
            for j in range(3):
                Q = _clip(A([(-1.2 * r, (-0.62 + 0.42 * j) * r), (1.2 * r, (-0.62 + 0.42 * j) * r), (1.2 * r, (-0.45 + 0.42 * j) * r), (-1.2 * r, (-0.45 + 0.42 * j) * r)]), _off(C, -0.03 * r * k.U, pc.JT_ROUND), AND)
                if Q:
                    k.put(Q, mix(c, WHITE, 0.3) if j < 2 else mix(c, dk, 0.4))
            front = _clip(_clip(A(ring), A(ring2), SUB), A([(-3 * r, 0), (3 * r, 0), (3 * r, 3 * r), (-3 * r, 3 * r)]), AND)
            k.put(_off(front, lw * k.U, pc.JT_ROUND), dk)
            _rim(k, front, two, dk, r * 0.12, 0.6)
        elif kind == "moon":
            for j, (u, w, q) in enumerate(((-0.35, -0.3, 0.2), (0.3, -0.42, 0.13), (0.1, 0.12, 0.24), (-0.45, 0.32, 0.12), (0.5, 0.3, 0.14), (-0.05, 0.62, 0.11), (-0.02, -0.7, 0.08))):
                Z = k.ell(x + u * r, y + w * r, q * r, q * r * 0.86)
                k.put(Z, mix(c, dk, 0.55))
                k.put(_clip(Z, k.ell(x + (u + 0.05) * r, y + (w + 0.07) * r, q * r, q * r * 0.86), AND), mix(c, dk, 0.3))
        else:
            for j in range(4):
                h = (-0.7 + 0.42 * j) * r
                L = [(-1.1 * r + 2.2 * r * i / 24, h + 0.09 * r * math.sin(i * 0.55 + j)) for i in range(25)]
                Q = _clip(A(L + [(p, q + (0.13 + 0.05 * (j % 2)) * r) for p, q in reversed(L)]), _off(C, -0.03 * r * k.U, pc.JT_ROUND), AND)
                if Q:
                    k.put(Q, mix(c, WHITE, 0.32) if j % 2 else mix(c, dk, 0.28))
    s = min(0.42, X * 0.42)
    if rng.random() < 0.5:                                                    # a coloured suit
        suit = mix(rng.choice([planets[0], planets[1], planets[2]]), WHITE, 0.12)
    wide = X > 1.2
    px = 0.52 if wide else 0.4
    kinds = ["ring", "moon", "bands"]
    rng.shuffle(kinds)
    spots = [(cx + f * px, cy - 0.31, v(0.07, 0.09)), (cx + f * (px + 0.09), cy + 0.33, v(0.085, 0.11)), (cx - f * (px + 0.08), cy + 0.27, v(0.05, 0.075))]
    if Y > 1.3:
        spots = [(cx + f * 0.3, cy - 0.62, 0.11), (cx + f * 0.27, cy + 0.62, 0.14), (cx - f * 0.33, cy + 0.55, 0.08)]
    for (x, y, r), c, kd in zip(spots, planets, kinds):
        planet(min(X - r * 1.2, max(r * 1.2, x)), y, r, c, kd)
    for _ in range(5):                                                        # small rocks
        x, y, r = cx + rng.choice([-1, 1]) * v(0.4, 0.62) * (1 if wide else 0.7), cy + v(-0.36, 0.36), v(0.012, 0.022)
        if any(math.hypot(x - a, y - b) < q * 1.9 + r for a, b, q in spots):
            continue
        body(k.poly([(x + r * v(0.8, 1.2) * math.cos(TAU * i / 8), y + r * v(0.8, 1.2) * math.sin(TAU * i / 8)) for i in range(8)]), mix(planets[0], suit, 0.5), r * 0.8)

    # ------------------------------------------------ the rider and the animal, looking to the left
    ox, oy = cx + f * 0.02, cy + 0.01
    G = lambda pts: [(ox + f * u * s, oy + w * s) for u, w in pts]
    P = lambda pts: k.poly(G(pts))
    E = lambda u, w, r, r2=None, t=0.0: P([(u + p, w + q) for p, q in _rot([(r * math.cos(TAU * i / 90), (r2 or r) * math.sin(TAU * i / 90)) for i in range(90)], t)])
    M = lambda pts, n=12: P(smooth(pts, True, n))

    def hose(pts, w0, w1, c, size=0.035):
        body(_merge([q for r in _limb(smooth(pts, False, 16), w0, w1) for q in P(r)]), c, size)
    line = lambda pts, w, c=None: k.put(pen(k, G(pts), w * s), c or dk)
    ride = rng.choice(["flamingo", "duck", "whale", "shark", "unicorn", "snail", "turtle", "dino", "turtle", "dino"])
    main = {"duck": "#FFCB3C" if skin != "#FFC63A" else skin, "whale": skin if luminance(skin) < 0.6 else "#5B8FE0", "shark": "#7F93B8", "unicorn": "#FFFFFF" if luminance(suit) < 0.95 else mix(skin, WHITE, 0.6)}.get(ride, skin)
    seat = 0.2                                                                # height of the back

    def shine(u, w, a, b, t):
        k.put(E(u, w, a, b, t), mix(main, WHITE, 0.65))

    def eye(u, w, r):
        k.put(E(u, w, r + 0.012), dk)
        k.put(E(u, w, r), "#FFFFFF")
        k.put(E(u - 0.25 * r, w + 0.05 * r, r * 0.68), dk)
        k.put(E(u - 0.45 * r, w - 0.25 * r, r * 0.24), "#FFFFFF")
    if ride == "flamingo":
        body(M([(0.62, 0.36), (0.88, 0.12), (0.98, 0.18), (0.86, 0.44)]), main, 0.05)
        body(E(0.14, 0.46, 0.68, 0.3), main, 0.12)
        hose([(-0.38, 0.5), (-0.64, 0.24), (-0.52, -0.08), (-0.58, -0.36)], 0.34, 0.2, main, 0.07)
        body(E(-0.62, -0.44, 0.165, 0.15), main, 0.06)
        k.put(_clip(E(-0.585, -0.32, 0.12, 0.13), E(-0.62, -0.44, 0.16, 0.145), AND), mix(main, dk, 0.05))
        body(M([(-0.72, -0.5), (-0.9, -0.46), (-1.0, -0.3), (-0.98, -0.18), (-0.88, -0.28), (-0.72, -0.35)]), two, 0.04)
        k.put(M([(-0.955, -0.4), (-1.01, -0.28), (-0.98, -0.18), (-0.905, -0.27)]), dk)
        eye(-0.6, -0.49, 0.036)
        shine(-0.2, 0.3, 0.12, 0.03, -0.35)
    elif ride == "duck":
        body(M([(0.6, 0.3), (0.92, 0.06), (0.9, 0.3), (0.74, 0.52)]), main, 0.05)
        body(E(0.12, 0.44, 0.68, 0.33), main, 0.13)
        hose([(-0.3, 0.42), (-0.46, 0.22), (-0.52, 0.05)], 0.46, 0.34, main, 0.09)
        body(E(-0.55, -0.04, 0.27, 0.26), main, 0.1)
        body(M([(-0.74, -0.06), (-0.98, -0.04), (-1.04, 0.04), (-0.95, 0.12), (-0.74, 0.13)]), "#F2792E", 0.04)
        line(smooth([(-1.0, 0.045), (-0.86, 0.06), (-0.74, 0.035)], False, 8), 0.016)
        eye(-0.62, -0.1, 0.045)
        shine(-0.44, -0.18, 0.06, 0.028, 0.5)
    elif ride == "whale":
        hose([(0.6, 0.36), (0.88, 0.22), (0.96, 0.0)], 0.3, 0.1, main, 0.06)
        for z in (-1, 1):
            body(M([(0.96, 0.02), (0.96 + z * 0.14, -0.1), (0.96 + z * 0.24, -0.08), (0.96 + z * 0.12, 0.04)]), main, 0.03)
        Bd = M([(-0.95, 0.3), (-0.8, 0.02), (-0.35, -0.02), (0.35, 0.16), (0.78, 0.3), (0.6, 0.62), (0.0, 0.78), (-0.6, 0.72)])
        body(Bd, main, 0.13)
        Bl = _clip(M([(-0.97, 0.46), (-0.3, 0.5), (0.5, 0.52), (0.2, 0.9), (-0.8, 0.9)]), _off(Bd, -0.012 * s * k.U, pc.JT_ROUND), AND)
        _rim(k, Bl, mix(main, WHITE, 0.72), dk, 0.05, 0.5)
        for j in range(4):
            k.put(_clip(pen(k, G(smooth([(-0.95, 0.53 + 0.055 * j), (-0.3, 0.57 + 0.055 * j), (0.4, 0.56 + 0.05 * j)], False, 12)), 0.012 * s), Bl, AND), mix(main, dk, 0.45))
        eye(-0.63, 0.27, 0.045)
        line(smooth([(-0.9, 0.42), (-0.78, 0.47), (-0.62, 0.42)], False, 8), 0.018)
        for z, h in ((-0.12, 0.2), (0.0, 0.28), (0.12, 0.2)):                  # water from its back
            line(smooth([(-0.56, -0.03), (-0.56 + z * 0.4, -0.2), (-0.56 + z, -0.1 - h)], False, 8), 0.04, "#8FD8F7")
            k.put(E(-0.56 + z, -0.1 - h, 0.036, 0.05), "#8FD8F7")
        seat = 0.1
    elif ride == "shark":
        body(M([(0.68, 0.32), (0.9, -0.08), (1.04, -0.12), (0.95, 0.24), (1.02, 0.52), (0.88, 0.5)]), main, 0.05)
        body(P(smooth([(0.42, 0.18), (0.6, -0.14), (0.68, -0.16), (0.66, 0.2)], True, 10)), main, 0.04)
        Bd = M([(-1.0, 0.2), (-0.7, 0.04), (-0.2, 0.06), (0.4, 0.14), (0.86, 0.3), (0.5, 0.52), (-0.1, 0.66), (-0.62, 0.62), (-0.86, 0.38)])
        body(Bd, main, 0.12)
        Bl = _clip(M([(-0.98, 0.32), (-0.5, 0.38), (0.2, 0.4), (0.8, 0.36), (0.3, 0.8), (-0.7, 0.8)]), _off(Bd, -0.012 * s * k.U, pc.JT_ROUND), AND)
        _rim(k, Bl, "#F4F6FA", dk, 0.05, 0.5)
        Mt = _clip(M([(-0.86, 0.34), (-0.56, 0.36), (-0.4, 0.28), (-0.46, 0.48), (-0.68, 0.55)]), Bd, AND)
        k.put(_off(Mt, 0.008 * s * k.U, pc.JT_ROUND), dk)
        k.put(Mt, "#8A1E3C")
        for j in range(6):
            u = -0.82 + 0.075 * j
            k.put(_clip(P([(u - 0.034, 0.335), (u + 0.034, 0.33), (u, 0.4)]), Mt, AND), "#FFFFFF")
        eye(-0.6, 0.18, 0.038)
        for j in range(3):
            line(smooth([(-0.28 + 0.07 * j, 0.24), (-0.31 + 0.07 * j, 0.32), (-0.27 + 0.07 * j, 0.4)], False, 6), 0.014)
        body(M([(-0.1, 0.56), (0.12, 0.54), (0.1, 0.9), (-0.02, 0.86)]), main, 0.04)
        seat = 0.12
    elif ride == "unicorn":
        cols = [planets[0], two, planets[1], glow]
        for j, c in enumerate(cols):                                          # tail
            hose([(0.68, 0.3 + 0.03 * j), (0.92, 0.2 + 0.09 * j), (1.02 + 0.02 * j, 0.42 + 0.08 * j)], 0.09, 0.03, c, 0.015)
        def leg(pts, c):
            hose(pts, 0.2, 0.105, c, 0.035)
            e, q = pts[-1], pts[-2]
            t_ = math.atan2(e[1] - q[1], e[0] - q[0]) - math.pi / 2
            body(P([(e[0] + p_, e[1] + q_) for p_, q_ in _rot([(-0.055, -0.02), (0.055, -0.02), (0.075, 0.075), (-0.075, 0.075)], t_)]), two, 0.02)
        far_ = mix(main, dk, 0.16)
        leg([(-0.26, 0.5), (-0.33, 0.74), (-0.3, 0.96)], far_)
        leg([(0.56, 0.48), (0.7, 0.72), (0.63, 0.94)], far_)
        body(E(0.16, 0.42, 0.58, 0.27), main, 0.11)
        hose([(-0.3, 0.38), (-0.5, 0.1), (-0.6, -0.16)], 0.36, 0.25, main, 0.07)
        for j, c in enumerate(cols):                                          # mane
            hose([(-0.52 + 0.05 * j, -0.34 + 0.05 * j), (-0.36 + 0.04 * j, -0.14 + 0.05 * j), (-0.32 + 0.05 * j, 0.1 + 0.06 * j)], 0.1, 0.03, c, 0.015)
        body(P([(-0.5, -0.36), (-0.44, -0.52), (-0.38, -0.32)]), main, 0.02)
        body(M([(-0.42, -0.24), (-0.5, -0.4), (-0.7, -0.36), (-0.96, -0.12), (-0.94, 0.01), (-0.8, 0.02), (-0.55, -0.06)]), main, 0.06)
        body(P([(-0.65, -0.38), (-0.78, -0.72), (-0.56, -0.41)]), two, 0.02)
        for j in range(3):
            line([(-0.71 + 0.02 * j - 0.02 * 0, -0.6 + 0.07 * j), (-0.655 + 0.025 * j, -0.56 + 0.05 * j)], 0.01)
        eye(-0.68, -0.2, 0.034)
        k.put(E(-0.9, -0.06, 0.014), dk)
        line(smooth([(-0.92, -0.01), (-0.86, 0.0), (-0.8, -0.03)], False, 6), 0.013)
        k.put(E(-0.71, -0.09, 0.045, 0.03), "#FFA3B8")
        leg([(-0.2, 0.52), (-0.42, 0.68), (-0.36, 0.88)], main)              # one front foot lifted
        leg([(0.44, 0.52), (0.5, 0.76), (0.42, 0.98)], main)
        seat = 0.16
    elif ride == "turtle":
        for pts in ([(0.5, 0.5), (0.72, 0.62), (0.86, 0.8)], [(-0.38, 0.5), (-0.52, 0.72), (-0.46, 0.92)]):      # far flippers
            body(_merge([q for r in _limb(smooth(pts, False, 12), 0.2, 0.09) for q in P(r)]), mix(main, dk, 0.22), 0.035)
        body(M([(0.72, 0.42), (0.98, 0.5), (0.8, 0.56)]), main, 0.03)
        hose([(-0.5, 0.48), (-0.74, 0.4), (-0.86, 0.2)], 0.24, 0.2, main, 0.06)
        body(M([(-0.72, 0.02), (-0.86, -0.04), (-1.02, 0.02), (-1.08, 0.14), (-1.0, 0.24), (-0.82, 0.26), (-0.7, 0.16)]), main, 0.06)
        eye(-0.92, 0.08, 0.04)
        line(smooth([(-1.05, 0.17), (-0.96, 0.21), (-0.86, 0.18)], False, 8), 0.016)
        k.put(E(-0.83, 0.17, 0.035, 0.022), mix(main, "#F0506A", 0.45))
        body(M([(-0.6, 0.5), (-0.2, 0.6), (0.4, 0.6), (0.78, 0.46), (0.5, 0.7), (-0.3, 0.71)]), mix(main, WHITE, 0.45), 0.05)
        Sh = M([(-0.62, 0.5), (-0.46, 0.2), (-0.06, 0.06), (0.36, 0.1), (0.68, 0.3), (0.8, 0.48), (0.4, 0.58), (-0.2, 0.6)])
        body(Sh, two, 0.13)
        In = _off(Sh, -0.02 * s * k.U, pc.JT_ROUND)
        for j in range(5):                                                    # plates of the shell
            u = -0.38 + 0.25 * j
            Z = _clip(P([(u + 0.13 * math.cos(TAU * i / 6 + 0.52), 0.33 + 0.035 * abs(j - 2) + 0.13 * math.sin(TAU * i / 6 + 0.52)) for i in range(6)]), In, AND)
            if Z:
                _rim(k, Z, mix(two, planets[0], 0.6), dk, 0.03 * s, 0.4)
        body(_merge([q for r in _limb(smooth([(-0.22, 0.56), (-0.12, 0.8), (0.1, 0.98)], False, 12), 0.24, 0.1) for q in P(r)]), main, 0.04)
        body(_merge([q for r in _limb(smooth([(0.56, 0.54), (0.68, 0.7), (0.62, 0.86)], False, 12), 0.18, 0.09) for q in P(r)]), main, 0.035)
        seat = 0.1
    elif ride == "dino":
        far_ = mix(main, dk, 0.2)
        for pts in ([(-0.2, 0.56), (-0.24, 0.76), (-0.22, 0.95)], [(0.42, 0.54), (0.5, 0.76), (0.44, 0.95)]):
            hose(pts, 0.24, 0.17, far_, 0.05)
        body(M([(0.4, 0.24), (0.74, 0.32), (0.98, 0.18), (1.1, -0.04), (1.06, 0.26), (0.86, 0.5), (0.5, 0.62)]), main, 0.06)
        for j in range(4):                                                    # spikes along the tail
            u, w, t_ = ((0.62, 0.25, 0.2), (0.76, 0.24, 0.0), (0.9, 0.15, -0.3), (1.0, 0.04, -0.5))[j]
            body(P([(u + p, w + q) for p, q in _rot([(-0.05, 0.035), (0.0, -0.09), (0.055, 0.035)], t_)]), two, 0.02)
        body(E(0.12, 0.44, 0.58, 0.29), main, 0.12)
        hose([(-0.28, 0.44), (-0.58, 0.24), (-0.6, -0.1), (-0.66, -0.36)], 0.36, 0.17, main, 0.07)
        for j in range(4):
            u, w = ((-0.5, -0.3), (-0.47, -0.12), (-0.44, 0.04), (-0.34, 0.16))[j]
            body(P([(u + p, w + q) for p, q in _rot([(-0.05, 0.03), (0.0, -0.08), (0.05, 0.03)], 1.25 - 0.18 * j)]), two, 0.02)
        body(M([(-0.56, -0.4), (-0.64, -0.54), (-0.8, -0.55), (-0.98, -0.44), (-1.0, -0.34), (-0.86, -0.28), (-0.64, -0.27)]), main, 0.06)
        eye(-0.74, -0.45, 0.04)
        k.put(E(-0.95, -0.42, 0.012), dk)
        line(smooth([(-0.97, -0.345), (-0.86, -0.33), (-0.74, -0.36)], False, 8), 0.014)
        k.put(E(-0.7, -0.37, 0.036, 0.022), mix(main, "#F0506A", 0.45))
        for u, w, r in ((0.5, 0.36, 0.05), (0.6, 0.48, 0.035), (0.42, 0.52, 0.04), (-0.36, 0.48, 0.045), (-0.47, 0.36, 0.03)):
            k.put(E(u, w, r, r * 0.8), mix(main, two, 0.6))
        for pts in ([(-0.12, 0.6), (-0.14, 0.8), (-0.12, 1.0)], [(0.5, 0.58), (0.6, 0.78), (0.56, 1.0)]):
            hose(pts, 0.26, 0.18, main, 0.05)
            for j in range(3):
                k.put(E(pts[2][0] - 0.06 + 0.05 * j, pts[2][1] + 0.06, 0.018, 0.022), mix(main, WHITE, 0.7))
        seat = 0.16
    else:                                                                     # snail
        body(M([(-0.95, 0.62), (-0.86, 0.34), (-0.62, 0.36), (-0.4, 0.56), (0.5, 0.58), (0.98, 0.76), (0.6, 0.8), (-0.7, 0.8), (-0.92, 0.76)]), main, 0.08)
        hose([(-0.62, 0.6), (-0.74, 0.3), (-0.72, 0.1)], 0.3, 0.26, main, 0.06)
        for z in (-0.12, 0.07):
            hose([(-0.72 + z * 0.5, 0.04), (-0.74 + z * 1.4, -0.16), (-0.74 + z * 1.9, -0.26)], 0.05, 0.035, main, 0.012)
            eye(-0.74 + z * 1.9, -0.31, 0.055)
        line(smooth([(-0.84, 0.14), (-0.77, 0.19), (-0.68, 0.15)], False, 6), 0.016)
        Sh = E(0.16, 0.3, 0.44, 0.42)
        body(Sh, two, 0.13)
        line([(0.16 + 0.37 * (1 - i / 90) * math.cos(i * 0.17 + 0.6), 0.3 + 0.35 * (1 - i / 90) * math.sin(i * 0.17 + 0.6)) for i in range(88)], 0.03, mix(two, dk, 0.55))
        seat = -0.02
    d = seat - 0.2                                                            # the rider sits on the back
    U = lambda pts: [(u, w + d) for u, w in pts]
    # backpack, far arm
    body(M(U([(0.26, -0.42), (0.46, -0.4), (0.5, -0.2), (0.48, 0.08), (0.28, 0.1)])), mix(suit, dk, 0.12), 0.05)
    for w in (-0.28, -0.08):
        body(E(0.41, w + d, 0.045, 0.06), glow, 0.02)
    act = rng.choice(["wave", "hold", "flag", "guitar"]) if ride != "x" else "wave"
    far = {"wave": [(-0.08, -0.22), (-0.32, -0.3), (-0.4, -0.58)], "flag": [(-0.08, -0.22), (-0.3, -0.24), (-0.42, -0.46)], "hold": [(-0.06, -0.2), (-0.26, -0.06), (-0.4, -0.02)], "guitar": [(-0.06, -0.2), (-0.26, -0.08), (-0.38, -0.2)]}[act]
    if act == "flag":
        line(U([(-0.4, -0.2), (-0.46, -1.0)]), 0.03, mix(suit, dk, 0.3))
        body(P(U(smooth([(-0.46, -1.0), (-0.3, -1.03), (-0.14, -0.98), (0.0, -1.01)], False, 8) + smooth([(0.02, -0.78), (-0.12, -0.75), (-0.28, -0.8), (-0.445, -0.77)], False, 8))), two, 0.03, 0.6)
        k.put(P(U(_star(-0.22, -0.89, 0.075))), WHITE)
    hose(U(far), 0.17, 0.12, mix(suit, dk, 0.08))
    body(E(far[-1][0], far[-1][1] + d, 0.085), mix(suit, glow, 0.12), 0.035)
    # trunk of the suit
    body(M(U([(-0.16, -0.26), (0.05, -0.34), (0.28, -0.26), (0.34, 0.0), (0.3, 0.2), (0.02, 0.24), (-0.16, 0.14), (-0.2, -0.06)])), suit, 0.08)
    body(P(U(smooth([(-0.15, -0.14), (0.08, -0.15), (0.09, 0.01), (-0.15, 0.02)], True, 3))), mix(suit, dk, 0.22), 0.02)
    for j, c in enumerate((glow, two, planets[0])):
        k.put(E(-0.105 + 0.07 * j, -0.1 + d, 0.019), c)
    line(U([(-0.12, -0.04), (0.06, -0.045)]), 0.016, glow)
    # near leg over the side of the animal
    kn = (-0.14, 0.3)
    hose(U([(0.12, 0.12), kn, (-0.1, 0.56)]), 0.25, 0.17, suit, 0.045)
    body(E(kn[0] + 0.0, kn[1] + d + 0.01, 0.075), glow if luminance(glow) > 0.3 else two, 0.03)
    body(M(U([(0.0, 0.54), (-0.03, 0.68), (-0.02, 0.76), (-0.33, 0.76), (-0.33, 0.67), (-0.2, 0.62), (-0.19, 0.54)])), mix(suit, dk, 0.1), 0.05)
    line(U([(-0.32, 0.72), (-0.03, 0.72)]), 0.022, mix(suit, dk, 0.55))
    # helmet
    body(E(0.04, -0.27 + d, 0.17, 0.07), mix(suit, dk, 0.18), 0.03)
    body(E(0.03, -0.52 + d, 0.265, 0.255), suit, 0.09)
    body(E(0.225, -0.5 + d, 0.055, 0.075), glow, 0.025)
    V = E(-0.045, -0.52 + d, 0.2, 0.17)
    k.put(_off(V, 0.022 * s * k.U, pc.JT_ROUND), mix(suit, dk, 0.35))
    k.put(_off(V, lw * k.U, pc.JT_ROUND), dk)
    _rim(k, V, mix(visor, WHITE, 0.18), dk, 0.075, 0.85, None, (0.9 if f > 0 else math.pi - 0.9) + math.pi)
    for u, w, r in ((-0.13, -0.6, 0.009), (0.03, -0.46, 0.008), (-0.08, -0.44, 0.006), (0.06, -0.58, 0.007), (-0.16, -0.5, 0.006), (-0.02, -0.63, 0.006)):
        k.put(E(u, w + d, r), WHITE)
    k.put(_clip(P(U([(-0.2, -0.75), (-0.13, -0.75), (-0.22, -0.3), (-0.29, -0.3)])), V, AND), mix(visor, WHITE, 0.62))
    k.put(_clip(P(U([(-0.1, -0.75), (-0.075, -0.75), (-0.165, -0.3), (-0.19, -0.3)])), V, AND), mix(visor, WHITE, 0.62))
    # near arm and what it holds
    if act == "guitar":
        T = lambda pts: P(U([(-0.02 + p, 0.02 + q) for p, q in _rot(pts, 0.5)]))
        body(T([(-0.62, -0.03), (-0.1, -0.03), (-0.1, 0.03), (-0.62, 0.03)]), two, 0.015)
        body(T([(-0.74, -0.05), (-0.61, -0.04), (-0.61, 0.04), (-0.74, 0.055)]), planets[0], 0.015)
        body(T(smooth([(-0.14, -0.12), (0.02, -0.09), (0.18, -0.16), (0.3, 0.0), (0.18, 0.16), (0.02, 0.09), (-0.14, 0.12), (-0.2, 0.0)], True, 10)), planets[1], 0.05)
        k.put(T([(0.0 + 0.05 * math.cos(TAU * i / 40), 0.05 * math.sin(TAU * i / 40)) for i in range(40)]), dk)
        for j in range(3):
            k.put(pen(k, G(U([(-0.02 + p, 0.02 + q) for p, q in _rot([(-0.66, -0.016 + 0.016 * j), (0.2, -0.016 + 0.016 * j)], 0.5)])), 0.005 * s), WHITE)
        near = [(0.2, -0.16), (0.24, 0.12), (0.03, 0.08)]
    elif act == "hold":
        near = [(0.2, -0.16), (0.12, 0.08), (-0.22, 0.02)]
        Q = lambda pts: P(U([(-0.27 + p, -0.02 + q) for p, q in _rot(pts, -0.12)]))
        body(Q([(-0.075, -0.18), (0.075, -0.18), (0.055, 0.1), (-0.055, 0.1)]), mix("#BFE8F5", WHITE, 0.3), 0.02, 0.4)
        k.put(Q([(-0.064, -0.08), (0.064, -0.08), (0.05, 0.088), (-0.05, 0.088)]), "#F2792E")
        k.put(pen(k, G(U([(-0.27 + p, -0.02 + q) for p, q in _rot([(0.0, 0.06), (0.03, -0.3), (0.1, -0.34)], -0.12)])), 0.022 * s), WHITE)
        k.put(Q([(-0.075 + 0.05 * math.cos(TAU * i / 40), -0.18 + 0.05 * math.sin(TAU * i / 40)) for i in range(40)]), "#FFD23F")
    else:
        near = [(0.2, -0.16), (0.24, 0.06), (0.04, 0.12)]
    hose(U(near), 0.19, 0.13, suit, 0.04)
    e = near[-1]
    body(E(e[0], e[1] + d, 0.095), mix(suit, glow, 0.12), 0.04)
    for j in range(2):
        a, b = smooth(near, False, 16)[24 + 0 * j], None
    seal(doc, W, H)
    nm = {"flamingo": "Flamingo", "duck": "Rubber Duck", "whale": "Whale", "shark": "Shark", "unicorn": "Unicorn", "snail": "Snail", "turtle": "Turtle", "dino": "Dinosaur"}[ride]
    title = "Astronaut Riding A %s In Space With Planets And Stars, Funny Cartoon T Shirt Design, Airbrushed Retro Illustration" % nm
    return doc, _out("astro_ride", "Astronaut On A %s" % nm, title, ["Astronaut Riding %s" % nm, "Funny Space T Shirt Art", "Cartoon Astronaut Illustration"], "An astronaut rides a %s between planets, moons and falling stars." % nm.lower(),
                     ["astronaut", nm.lower(), "space", "planets", "stars", "funny", "cartoon", "t shirt", "galaxy", "moon", "sticker", "surreal", "cosmonaut"], [skin, two, *planets[:2]], bg)


# ---------------------------------------------------------------- the gang
#        page, second, line, colours
GANG = [("#F6E4CE", "#EFD2B0", "#1A1416", ["#F29A1E", "#E8452E", "#6FB7E0", "#F29AC0", "#8A6FD0", "#3FA06A"]), ("#F7C93A", "#F9D96E", "#1E1418", ["#E8452E", "#FF8FB8", "#3F8FD0", "#FFFFFF", "#7A4FC0", "#2FA07A"]), ("#F4A6BE", "#F8C1D1", "#24122A", ["#FFD23F", "#E03E4E", "#5AA8E0", "#FFFFFF", "#7A3FB0", "#3FB08A"]), ("#8FD0C4", "#ADE0D6", "#13242A", ["#F2643D", "#FFD23F", "#F58FB8", "#FFFFFF", "#3E5FC0", "#D8385E"]),
        ("#2A2250", "#3A3070", "#0E0A20", ["#FFC83A", "#FF6F7A", "#5CD0E0", "#FFFFFF", "#B08AF0", "#6FE0A0"]), ("#F2764A", "#F58F68", "#2A1016", ["#FFD84E", "#FFFFFF", "#3F9AC0", "#F9B8D0", "#6A3FA8", "#3FA878"])]
CAST = ["pizza", "strawberry", "smiley", "mushroom", "flower", "disco", "record", "sun", "donut", "soda", "heart", "star", "cassette", "icecream", "cactus", "planet", "cherry", "bulb"]


def groove_gang(rng, W, H, pal=None):
    bg, bg2, ink, cs = _colors(rng, GANG)
    doc, k, X, Y, m = _start(W, H, bg, ink)
    v = rng.uniform
    n = 1 if X < 1.0 else 2 if X < 1.25 else rng.choice([2, 3, 3]) if X < 1.8 else 4
    rows = 2 if Y > 1.4 else 1
    if rows == 2:
        n = 2
    H_ = Y / rows
    # ground: rays, a rainbow, checks or hills
    back = rng.choice(["rays", "rainbow", "checks", "hills"])
    base = Y * 0.9 if rows == 1 else Y * 0.94
    if back == "rays":
        for q in range(18):
            a = TAU * q / 18
            k.put(k.poly([(X / 2, base), (X / 2 + 4 * math.cos(a), base + 4 * math.sin(a)), (X / 2 + 4 * math.cos(a + TAU / 36), base + 4 * math.sin(a + TAU / 36))]), bg2)
    elif back == "rainbow":
        for q in range(5):
            r = min(X * 0.55, 0.8) - 0.055 * q
            k.put(k.ell(X / 2, base, r), (cs[0], cs[1], cs[4], cs[2], bg)[q])
    elif back == "hills":
        for q, c in enumerate((bg2, mix(bg2, cs[5], 0.35), mix(bg2, cs[5], 0.7))):
            k.put(k.poly([(-0.1, Y + 0.1)] + [(-0.1 + (X + 0.2) * i / 60, base - 0.32 + 0.12 * q + 0.055 * math.sin(i / 60 * X * (6 - q) + 2 * q + 1)) for i in range(61)] + [(X + 0.1, Y + 0.1)]), c)
    if back == "checks" or rows == 2:
        g = 0.06
        for i in range(int(X / g) + 2):
            for j in range(4):
                y = base - 0.02 + j * g
                if y < Y + g:
                    k.put(k.poly([(i * g, y), (i * g + g, y), (i * g + g, y + g), (i * g, y + g)]), ink if (i + j) % 2 else WHITE)
    else:
        k.put(k.poly([(-0.1, base - 0.02), (X + 0.1, base - 0.02), (X + 0.1, Y + 0.1), (-0.1, Y + 0.1)]), mix(cs[5], ink, 0.08))
        k.put(k.poly([(-0.1, base - 0.02), (X + 0.1, base - 0.02), (X + 0.1, base - 0.012), (-0.1, base - 0.012)]), ink)
    lw = 0.0068

    def put(R, c, w=1.0):
        if R:
            k.put(_off(R, lw * w * k.U, pc.JT_ROUND), ink)
            k.put(R, c)
    # small things in the air
    last = []

    def sprinkle(x, y, r):
        kind = rng.choice([q for q in ("star", "note", "cloud", "daisy", "smile", "spark", "heart") if q not in last[-2:]])
        last.append(kind)
        c = rng.choice(cs)
        if kind == "star":
            put(k.poly(_star(x, y, r, 5, 0.5, v(-0.3, 0.3))), "#FFD23F" if bg != "#F7C93A" else c, 0.8)
        elif kind == "note":
            put(_merge(k.ell(x - 0.45 * r, y + 0.55 * r, 0.34 * r, 0.26 * r) + k.ell(x + 0.55 * r, y + 0.38 * r, 0.34 * r, 0.26 * r) + pen(k, [(x - 0.17 * r, y + 0.5 * r), (x - 0.17 * r, y - 0.6 * r), (x + 0.83 * r, y - 0.78 * r), (x + 0.83 * r, y + 0.33 * r)], 0.15 * r) + k.poly([(x - 0.24 * r, y - 0.68 * r), (x + 0.9 * r, y - 0.88 * r), (x + 0.9 * r, y - 0.56 * r), (x - 0.24 * r, y - 0.36 * r)])), ink if luminance(bg) > 0.2 else c, 0.4)
        elif kind == "cloud":
            C = _merge([q for u, w, z in ((0, 0, 0.62), (-0.75, 0.16, 0.44), (0.75, 0.12, 0.48), (0.2, -0.3, 0.52)) for q in k.ell(x + u * r, y + w * r, z * r)] + k.poly([(x - 0.8 * r, y + 0.1 * r), (x + 0.8 * r, y + 0.1 * r), (x + 0.8 * r, y + 0.6 * r), (x - 0.8 * r, y + 0.6 * r)]))
            put(C, WHITE, 0.8)
            for z in (-0.28, 0.28):
                k.put(k.ell(x + z * r, y + 0.02 * r, 0.075 * r, 0.12 * r), ink)
            k.put(pen(k, [(x + (0.18 * (i / 5 - 1)) * r, y + (0.22 + 0.1 * math.sin(math.pi * i / 10)) * r) for i in range(11)], 0.07 * r), ink)
        elif kind == "daisy":
            put(_merge([q for i in range(6) for q in k.ell(x + 0.55 * r * math.cos(TAU * i / 6), y + 0.55 * r * math.sin(TAU * i / 6), 0.36 * r)]), WHITE if c == WHITE or bg != WHITE and rng.random() < 0.5 else c, 0.8)
            put(k.ell(x, y, 0.34 * r), "#FFD23F" if c != "#FFD23F" else cs[1], 0.7)
        elif kind == "smile":
            put(k.ell(x, y, 0.85 * r), "#FFD23F" if bg != "#F7C93A" else WHITE, 0.8)
            for z in (-0.3, 0.3):
                k.put(k.ell(x + z * r, y - 0.18 * r, 0.09 * r, 0.17 * r), ink)
            k.put(pen(k, [(x + 0.45 * r * (i / 7 - 1), y + (0.12 + 0.32 * math.sin(math.pi * i / 14)) * r) for i in range(15)], 0.1 * r), ink)
        elif kind == "heart":
            e = 0.052 * r
            put(k.poly([(x + e * 16 * math.sin(t) ** 3, y - e * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 60 for i in range(60))]), "#E8404E", 0.8)
        else:
            k.put(k.poly([(x + (r if i % 2 == 0 else r * 0.2) * math.cos(TAU * i / 8), y + (r if i % 2 == 0 else r * 0.2) * math.sin(TAU * i / 8)) for i in range(8)]), ink if luminance(bg) > 0.2 else WHITE)

    def mascot(kind, x, gy, h, f, c, c2, up, near_up):
        """One of the gang, h high, standing on gy. f: +1 walks to the left."""
        s = h
        G = lambda pts: [(x + f * u * s, gy + w * s) for u, w in pts]
        P = lambda pts: k.poly(G(pts))
        E = lambda u, w, r, r2=None, t=0.0: P([(u + p, w + q) for p, q in _rot([(r * math.cos(TAU * i / 80), (r2 or r) * math.sin(TAU * i / 80)) for i in range(80)], t)])
        M = lambda pts, n_=12: P(smooth(pts, True, n_))
        L = lambda pts, w: pen(k, G(pts), w * s)
        glove, shoe = WHITE, c2
        k.put(k.ell(x, gy + 0.005 * s, 0.3 * s, 0.028 * s), mix(ink, bg, 0.35))

        def hose(pts):
            k.put(L(smooth(pts, False, 14), 0.052), ink)

        def foot(u, w, turn=0.0):
            Z = smooth([(0.055, -0.045), (0.0, -0.075), (-0.06, -0.06), (-0.14, -0.055), (-0.185, 0.0), (-0.165, 0.045), (0.05, 0.045), (0.072, 0.0)], True, 10)
            put(P([(u + p, w + q) for p, q in _rot(Z, turn)]), shoe)
            k.put(_clip(P([(u + p, w + q) for p, q in _rot([(-0.25, 0.018), (0.12, 0.018), (0.12, 0.08), (-0.25, 0.08)], turn)]), P([(u + p, w + q) for p, q in _rot(Z, turn)]), AND), WHITE)
            k.put(L([(u + p, w + q) for p, q in _rot([(-0.175, 0.016), (0.065, 0.016)], turn)], 0.012), ink)

        def leg(a, b, e, turn=0.0):
            hose([a, b, e])
            put(E(e[0], e[1] - 0.035, 0.042, 0.02), WHITE, 0.8)
            foot(e[0], e[1] + 0.03, turn)
        hip = -0.43
        step = rng.choice(["walk", "walk", "high", "stand"])
        if step == "walk":
            leg((0.07, hip), (0.15, -0.2), (0.25, -0.13), -0.6)
            leg((-0.07, hip), (-0.18, -0.2), (-0.17, -0.075))
        elif step == "high":
            leg((0.07, hip), (0.09, -0.2), (0.08, -0.075))
            leg((-0.07, hip), (-0.25, -0.27), (-0.25, -0.15), 0.15)
        else:
            leg((0.09, hip), (0.12, -0.2), (0.12, -0.075))
            leg((-0.09, hip), (-0.1, -0.2), (-0.1, -0.075))

        def hand(u, w, turn, pose, z):
            """A glove: open, fist, peace or thumb."""
            T = lambda pts: P([(u + p, w + q) for p, q in _rot([(z * a, b) for a, b in pts], turn)])
            el = lambda a, b, r, r2, t: T(_rot([(a + r * math.cos(TAU * i / 40), b + r2 * math.sin(TAU * i / 40)) for i in range(40)], t, a, b))
            F = {"open": [(-0.062, -0.075, 0.024, 0.06, -0.4), (0.0, -0.095, 0.025, 0.065, 0.0), (0.06, -0.075, 0.024, 0.06, 0.4), (-0.085, 0.0, 0.052, 0.024, 0.35)], "peace": [(-0.036, -0.1, 0.024, 0.075, -0.24), (0.036, -0.1, 0.024, 0.075, 0.24), (-0.05, -0.005, 0.045, 0.028, 0.5)], "thumb": [(-0.045, -0.085, 0.026, 0.06, -0.1)], "fist": [(-0.03, -0.02, 0.05, 0.035, 0.3)]}[pose]
            R = _merge([q for a, b, r, r2, t in F for q in el(a, b, r, r2, t)] + el(0, 0, 0.066, 0.062, 0))
            R = _off(_off(R, 0.008 * s * k.U, pc.JT_ROUND), -0.008 * s * k.U, pc.JT_ROUND)
            put(R, glove)
            put(el(0, 0.065, 0.055, 0.021, 0), glove, 0.8)
        # far arm behind the body
        by, bw = {"mushroom": (-0.45, 0.13), "flower": (-0.47, 0.1), "soda": (-0.55, 0.17), "icecream": (-0.52, 0.13), "cactus": (-0.52, 0.16), "bulb": (-0.55, 0.18), "cassette": (-0.55, 0.3), "cherry": (-0.55, 0.26), "star": (-0.55, 0.2), "heart": (-0.55, 0.2), "pizza": (-0.6, 0.17), "strawberry": (-0.6, 0.23)}.get(kind, (-0.55, 0.24))
        A = [(bw * 0.7, by), (bw + 0.12, by + 0.02), (bw + 0.16, by - 0.2)] if up else [(bw * 0.7, by), (bw + 0.13, by + 0.07), (bw + 0.05, by + 0.19)]
        hose(A)
        hand(A[-1][0], A[-1][1] - (0.03 if up else -0.02), 0.15 if up else 2.9, rng.choice(["open", "peace", "open"]) if up else "fist", -1)
        # ------------------------------------------------ the body and where its face lies: (x, y, size)
        face = (0.0, -0.58, 0.2)
        dark = mix(c, ink, 0.22)
        if kind == "mushroom":
            put(M([(-0.11, -0.7), (0.11, -0.7), (0.14, -0.45), (0.13, -0.32), (-0.13, -0.32), (-0.14, -0.45)]), "#FFF1DA")
            cap = M([(-0.33, -0.66), (-0.3, -0.84), (-0.14, -1.0), (0.05, -1.03), (0.22, -0.93), (0.33, -0.72), (0.31, -0.64), (0.0, -0.69)])
            put(cap, c)
            for u, w, r in ((-0.12, -0.86, 0.06), (0.1, -0.92, 0.05), (0.2, -0.76, 0.052), (-0.24, -0.72, 0.035), (0.02, -0.75, 0.035)):
                k.put(_clip(E(u, w, r, r * 0.85), cap, AND), WHITE)
            face = (0.0, -0.53, 0.155)
        elif kind == "flower":
            k.put(L([(0, -0.62), (0, -0.33)], 0.085), ink)
            k.put(L([(0, -0.62), (0, -0.33)], 0.06), "#4FA85A")
            put(E(0, -0.36, 0.1, 0.075), "#4FA85A")
            put(_merge([q for i in range(8) for q in E(0.21 * math.cos(TAU * i / 8), -0.74 + 0.21 * math.sin(TAU * i / 8), 0.105)]), WHITE if c != WHITE and bg != WHITE and c2 == c else c)
            put(E(0, -0.74, 0.17), "#FFC83A" if c != "#FFC83A" else "#FFF1DA")
            face = (0.0, -0.74, 0.19)
        elif kind in ("disco", "record", "sun", "donut", "planet", "smiley"):
            r = 0.27
            if kind == "sun":
                put(P([(q * math.cos(TAU * i / 32), -0.6 + q * math.sin(TAU * i / 32)) for i, q in ((i, 0.385 if i % 2 == 0 else 0.27) for i in range(32))]), "#F2792E" if c != "#F2792E" else c2)
            B = E(0, -0.6, r)
            put(B, {"disco": "#B9C6DA", "record": "#26202E", "sun": "#FFC83A", "donut": "#E8A860", "planet": c, "smiley": "#FFD23F" if bg != "#F7C93A" else WHITE}[kind])
            I_ = _off(B, -0.004 * s * k.U, pc.JT_ROUND)
            if kind == "disco":
                for j in range(-3, 4):
                    w0 = 0.082 * j
                    for i in range(-4, 5):
                        q = math.cos(math.asin(min(0.99, abs(w0) / r)))
                        a, b = math.sin(i * 0.34) * r * q, math.sin((i + 0.92) * 0.34) * r * q
                        cc = rng.choice([WHITE, "#8FA2C2", "#D5DDEA", c, mix(c2, WHITE, 0.4), "#A9B8D0"])
                        k.put(_clip(P([(a, -0.6 + w0 - 0.036), (b, -0.6 + w0 - 0.036), (b, -0.6 + w0 + 0.036), (a, -0.6 + w0 + 0.036)]), I_, AND), cc)
                put(E(0, -0.885, 0.05, 0.028), "#8FA2C2", 0.8)
            elif kind == "record":
                for q in (0.245, 0.215, 0.185):
                    k.put(pen(k, G([(q * math.cos(TAU * i / 80), -0.6 + q * math.sin(TAU * i / 80)) for i in range(80)]), 0.006 * s, True), "#5A5068")
                k.put(E(0, -0.6, 0.165), c)
            elif kind == "donut":
                ic = P([((0.235 + 0.018 * math.sin(9 * t)) * math.cos(t), -0.605 + (0.235 + 0.018 * math.sin(9 * t)) * math.sin(t)) for t in (TAU * i / 120 for i in range(120))])
                put(ic, c, 0.7)
                for i in range(20):
                    a, q = i * 2.4, 0.2 if i % 2 else 0.175
                    u, w = q * math.cos(a), -0.6 + q * math.sin(a)
                    k.put(L([(u, w), (u + 0.03 * math.cos(a * 3), w + 0.03 * math.sin(a * 3))], 0.014), rng.choice([WHITE, "#FFD23F", c2, "#5CC8E8"]))
            elif kind == "planet":
                for j in range(4):
                    k.put(_clip(P(_rot([(-0.4, -0.76 + 0.1 * j), (0.4, -0.76 + 0.1 * j), (0.4, -0.72 + 0.1 * j), (-0.4, -0.72 + 0.1 * j)], -0.3, 0, -0.6)), I_, AND), mix(c, WHITE, 0.35) if j % 2 else dark)
                ro = _rot([(0.44 * math.cos(TAU * i / 90), -0.6 + 0.09 * math.sin(TAU * i / 90)) for i in range(90)], -0.3, 0, -0.6)
                ri = _rot([(0.35 * math.cos(TAU * i / 90), -0.6 + 0.05 * math.sin(TAU * i / 90)) for i in range(90)], -0.3, 0, -0.6)
                Z = _clip(P(ro), P(ri), SUB)
                Z = _clip(Z, _clip(B, P(_rot([(-1, -2), (1, -2), (1, -0.6), (-1, -0.6)], -0.3, 0, -0.6)), AND), SUB)
                put(Z, c2)
            face = (0.0, -0.59, 0.2) if kind != "planet" else (0.0, -0.66, 0.17)
        elif kind == "pizza":
            put(M([(-0.27, -0.84), (0.0, -0.9), (0.27, -0.84), (0.02, -0.33), (-0.02, -0.33)], 8), "#FFD45A")
            Z = M([(-0.27, -0.84), (0.0, -0.9), (0.27, -0.84), (0.02, -0.33), (-0.02, -0.33)], 8)
            for u, w, r in ((-0.2, -0.76, 0.05), (0.21, -0.74, 0.05), (0.0, -0.42, 0.045), (0.02, -0.83, 0.04)):
                put(_clip(E(u, w, r), Z, AND), "#D8432E", 0.5)
            put(L(smooth([(-0.27, -0.85), (0.0, -0.93), (0.27, -0.85)], False, 14), 0.085), "#D98A3E")
            face = (0.0, -0.66, 0.15)
        elif kind == "strawberry":
            Z = M([(0, -0.84), (0.16, -0.87), (0.28, -0.74), (0.24, -0.54), (0.1, -0.36), (0, -0.32), (-0.1, -0.36), (-0.24, -0.54), (-0.28, -0.74), (-0.16, -0.87)])
            put(Z, "#E8344A")
            for u, w in ((-0.2, -0.78), (0.2, -0.78), (-0.22, -0.62), (0.23, -0.62), (-0.12, -0.42), (0.12, -0.42), (0.0, -0.37), (-0.06, -0.8), (0.07, -0.8)):
                k.put(E(u, w, 0.011, 0.018), "#FFE08A")
            put(P([((0.2 if i % 2 == 0 else 0.09) * math.cos(TAU * i / 14 + 0.2), -0.87 + (0.085 if i % 2 == 0 else 0.04) * math.sin(TAU * i / 14 + 0.2)) for i in range(14)]), "#4FA85A", 0.8)
            k.put(L([(0, -0.88), (0.03, -0.98)], 0.036), ink)
            k.put(L([(0, -0.88), (0.028, -0.972)], 0.018), "#4FA85A")
            face = (0.0, -0.62, 0.17)
        elif kind == "soda":
            put(P([(-0.17, -0.86), (0.17, -0.86), (0.13, -0.33), (-0.13, -0.33)]), c)
            B = P([(-0.166, -0.858), (0.166, -0.858), (0.127, -0.333), (-0.127, -0.333)])
            for i in range(-2, 3):
                k.put(_clip(P([(i * 0.09 - 0.022, -0.9), (i * 0.09 + 0.022, -0.9), (i * 0.072 + 0.017, -0.3), (i * 0.072 - 0.017, -0.3)]), B, AND), WHITE if c != WHITE else c2)
            k.put(L([(0.03, -0.88), (0.06, -1.08), (0.15, -1.12)], 0.056), ink)
            k.put(L([(0.03, -0.88), (0.06, -1.08), (0.15, -1.12)], 0.03), c2 if c2 != WHITE else cs[1])
            put(M([(-0.2, -0.855), (-0.19, -0.92), (0.19, -0.92), (0.2, -0.855)], 6), WHITE)
            face = (0.0, -0.62, 0.17)
            put(E(0, -0.6, 0.155, 0.15), "#FFF1DA", 0.7)
        elif kind == "heart":
            e = 0.0185
            put(P([(e * 16 * math.sin(t) ** 3, -0.6 - e * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in (TAU * i / 90 for i in range(90))]), "#E8404E" if bg != "#F2764A" else c)
            k.put(E(-0.2, -0.76, 0.032, 0.05, 0.6), WHITE)
            face = (0.0, -0.63, 0.19)
        elif kind == "star":
            R = P(_star(0, -0.6, 0.36, 5, 0.6))
            put(_off(_off(R, -0.035 * s * k.U, pc.JT_ROUND), 0.035 * s * k.U, pc.JT_ROUND), "#FFD23F" if bg not in ("#F7C93A",) else c)
            face = (0.0, -0.6, 0.18)
        elif kind == "cassette":
            B = _off(_off(P([(-0.3, -0.8), (0.3, -0.8), (0.3, -0.4), (-0.3, -0.4)]), -0.03 * s * k.U, pc.JT_ROUND), 0.03 * s * k.U, pc.JT_ROUND)
            put(B, c)
            put(_off(_off(P([(-0.26, -0.77), (0.26, -0.77), (0.26, -0.5), (-0.26, -0.5)]), -0.02 * s * k.U, pc.JT_ROUND), 0.02 * s * k.U, pc.JT_ROUND), "#FFF1DA", 0.7)
            for j, q in enumerate((c2, cs[1], cs[2])):
                k.put(P([(-0.258, -0.565 + 0.02 * j), (0.258, -0.565 + 0.02 * j), (0.258, -0.545 + 0.02 * j), (-0.258, -0.545 + 0.02 * j)]), q)
            put(P([(-0.17, -0.4), (-0.14, -0.475), (0.14, -0.475), (0.17, -0.4)]), dark, 0.7)
            face = (0.0, -0.65, 0.15)
        elif kind == "icecream":
            Cn = P([(-0.155, -0.62), (0.155, -0.62), (0.03, -0.3), (-0.03, -0.3)])
            put(Cn, "#E8A860")
            for i in range(-5, 6):
                for z in (-1, 1):
                    k.put(_clip(L([(i * 0.055 - z * 0.1, -0.64), (i * 0.055 + z * 0.1, -0.28)], 0.008), Cn, AND), "#A8662E")
            put(_merge(E(0, -0.75, 0.2, 0.19) + [q for i in range(5) for q in E(-0.16 + 0.08 * i, -0.62, 0.05)]), c)
            put(E(0.02, -0.975, 0.045), "#E8303E", 0.8)
            face = (0.0, -0.75, 0.18)
        elif kind == "cactus":
            g = "#4FA85A" if bg != "#8FD0C4" else "#2F8F5A"
            for z, h0, h1 in ((-1, -0.62, -0.82), (1, -0.68, -0.92)):
                A_ = smooth([(z * 0.1, h0), (z * 0.24, h0), (z * 0.25, h1)], False, 12)
                k.put(L(A_, 0.13), ink)
                k.put(L(A_, 0.104), g)
            put(M([(-0.13, -0.36), (-0.15, -0.7), (-0.11, -0.98), (0, -1.04), (0.11, -0.98), (0.15, -0.7), (0.13, -0.36)]), g)
            for u in (-0.075, 0.0, 0.075):
                k.put(L([(u, -0.96 + abs(u) * 0.6), (u * 1.1, -0.5)], 0.007), mix(g, ink, 0.4))
            put(_merge([q for i in range(5) for q in E(0.05 + 0.045 * math.cos(TAU * i / 5), -1.05 + 0.045 * math.sin(TAU * i / 5), 0.033)]), "#FF8FB8", 0.7)
            put(P([(-0.2, -0.5), (0.2, -0.5), (0.15, -0.3), (-0.15, -0.3)]), c if c != g else c2)
            put(P([(-0.22, -0.54), (0.22, -0.54), (0.22, -0.47), (-0.22, -0.47)]), mix(c if c != g else c2, WHITE, 0.2))
            face = (0.0, -0.72, 0.15)
        elif kind == "cherry":
            k.put(L(smooth([(-0.02, -0.8), (0.03, -0.98), (0.16, -1.08)], False, 10), 0.034), "#3F8A4A")
            put(P([(0.16 + p, -1.08 + q) for p, q in _rot(smooth([(0, 0), (0.1, -0.06), (0.22, 0), (0.1, 0.06)], True, 10), 0.35)]), "#4FA85A", 0.8)
            put(M([(0, -0.79), (0.14, -0.86), (0.28, -0.72), (0.27, -0.5), (0.1, -0.34), (-0.1, -0.34), (-0.27, -0.5), (-0.28, -0.72), (-0.14, -0.86)]), "#E0303E")
            k.put(E(-0.18, -0.73, 0.028, 0.05, 0.5), WHITE)
            face = (0.0, -0.58, 0.19)
        else:                                                                 # bulb
            for j in range(3):
                put(_off(_off(P([(-0.1 + 0.012 * j, -0.47 + 0.055 * j), (0.1 - 0.012 * j, -0.47 + 0.055 * j), (0.1 - 0.012 * j, -0.42 + 0.055 * j), (-0.1 + 0.012 * j, -0.42 + 0.055 * j)]), -0.01 * s * k.U, pc.JT_ROUND), 0.01 * s * k.U, pc.JT_ROUND), "#B9C6DA", 0.8)
            put(M([(-0.1, -0.47), (-0.13, -0.56), (-0.24, -0.7), (-0.2, -0.9), (0, -0.99), (0.2, -0.9), (0.24, -0.7), (0.13, -0.56), (0.1, -0.47)]), "#FFE06A" if bg != "#F7C93A" else WHITE)
            for i in range(7):
                a = -math.pi * (0.02 + 0.96 * i / 6)
                k.put(L([(0.31 * math.cos(a), -0.75 + 0.31 * math.sin(a)), (0.38 * math.cos(a), -0.75 + 0.38 * math.sin(a))], 0.02), ink)
            face = (0.0, -0.75, 0.17)
        # ------------------------------------------------ face
        fx, fy, r = face
        look = rng.choice([math.pi, math.pi - 0.5, math.pi + 0.5, 1.2])
        lid = rng.choice([None, "half", "half", "happy", "shades"])
        dk_face = kind == "record"
        for z in (-1, 1):
            u, w = fx + z * 0.3 * r - 0.06 * r, fy - 0.2 * r
            if lid == "shades":
                continue
            if lid == "happy":
                k.put(L([(u - 0.2 * r + 0.4 * r * i / 12, w + 0.08 * r - 0.24 * r * math.sin(math.pi * i / 12)) for i in range(13)], 0.09 * r), ink)
                continue
            put(E(u, w, 0.21 * r, 0.36 * r), WHITE, 0.7)
            Q = _clip(_clip(E(u + 0.05 * r * math.cos(look), w + 0.08 * r * math.sin(look), 0.14 * r, 0.24 * r), P([(u - 0.02 * r, w), (u - 0.5 * r, w - 0.42 * r), (u - 0.5 * r, w - 0.06 * r)]), SUB), E(u, w, 0.21 * r, 0.36 * r), AND)
            k.put(Q, ink)
            if lid == "half":
                Z = _clip(E(u, w, 0.21 * r + 0.004, 0.36 * r + 0.004), P([(u - r, w - r), (u + r, w - r), (u + r, w - 0.05 * r), (u - r, w - 0.05 * r)]), AND)
                put(Z, mix(c if kind not in ("sun", "bulb", "star", "heart", "cherry", "cactus", "mushroom", "flower", "disco", "smiley", "pizza", "strawberry") else "#F58FB0", ink, 0.05), 0.5)
        for z in (-1, 1):
            k.put(E(fx + z * 0.66 * r - 0.03 * r, fy + 0.26 * r, 0.16 * r, 0.105 * r), "#F2707E" if kind not in ("heart", "cherry", "strawberry") else "#FF9CA6")
        if lid == "shades":                                                   # dark glasses
            for z in (-1, 1):
                Q = P([(fx + z * 0.38 * r - 0.04 * r + p * r, fy - 0.16 * r + q * r) for p, q in smooth([(-0.32, -0.24), (0.32, -0.24), (0.3, 0.12), (0.0, 0.28), (-0.3, 0.12)], True, 8)])
                put(Q, c2 if luminance(c2) < 0.35 else "#2A2438", 0.7)
                k.put(_clip(P([(fx + z * 0.38 * r - 0.3 * r, fy + 0.2 * r), (fx + z * 0.38 * r - 0.06 * r, fy - 0.5 * r), (fx + z * 0.38 * r + 0.08 * r, fy - 0.5 * r), (fx + z * 0.38 * r - 0.16 * r, fy + 0.2 * r)]), Q, AND), WHITE)
            k.put(L([(fx - 0.16 * r, fy - 0.3 * r), (fx + 0.08 * r, fy - 0.3 * r)], 0.1 * r), ink)
        mouth = rng.choice(["grin", "smile", "whistle", "grin"])
        mx = fx - 0.05 * r
        if mouth == "grin":
            Z = P([(mx - 0.36 * r + 0.72 * r * i / 16, fy + 0.3 * r + 0.07 * r * math.sin(math.pi * i / 16)) for i in range(17)] + [(mx + 0.36 * r - 0.72 * r * i / 16, fy + 0.3 * r + 0.46 * r * math.sin(math.pi * i / 16) ** 0.8) for i in range(17)])
            put(Z, "#7A1626", 0.6)
            k.put(_clip(E(mx, fy + 0.74 * r, 0.2 * r, 0.14 * r), Z, AND), "#FF6F7E")
        elif mouth == "smile":
            k.put(L([(mx - 0.34 * r + 0.68 * r * i / 16, fy + 0.3 * r + 0.24 * r * math.sin(math.pi * i / 16)) for i in range(17)], 0.075 * r), ink if not dk_face else ink)
            for z in (-1, 1):
                k.put(E(mx + z * 0.35 * r, fy + 0.29 * r, 0.05 * r), ink)
        else:
            put(E(mx - 0.06 * r, fy + 0.42 * r, 0.11 * r, 0.13 * r), "#7A1626", 0.6)
        if rng.random() < 0.3 and kind not in ("mushroom", "flower", "planet", "bulb", "cherry", "icecream", "soda", "pizza", "strawberry"):
            hy = {"cassette": -0.8}.get(kind, fy - 1.32 * r - (0.02 if kind != "sun" else 0.0))
            if kind not in ("cactus", "star", "heart"):                       # a cap
                put(P([(-0.13, hy + 0.03)] + [(-0.13 * math.cos(math.pi * i / 20), hy + 0.03 - 0.13 * math.sin(math.pi * i / 20)) for i in range(21)]), c2 if c2 != c else cs[1])
                put(M([(-0.12, hy + 0.045), (-0.27, hy + 0.05), (-0.26, hy + 0.01), (-0.1, hy + 0.0)]), mix(c2 if c2 != c else cs[1], ink, 0.15), 0.8)
        # near arm in front
        pose = "wave" if near_up else rng.choice(["hip", "hip", "swing"])
        e_ = by + (0.05 if bw > 0.2 else 0.0)                                 # starts at the edge, clear of the face
        A = {"hip": [(-bw * 0.97, e_), (-bw - 0.16, e_ + 0.03), (-bw - 0.0, e_ + 0.14)], "wave": [(-bw * 0.97, e_), (-bw - 0.13, e_ + 0.03), (-bw - 0.16, e_ - 0.2)], "swing": [(-bw * 0.97, e_), (-bw - 0.07, e_ + 0.13), (-bw - 0.17, e_ + 0.12)]}[pose]
        hose(A)
        hand(A[-1][0], A[-1][1], {"hip": 1.9, "wave": -0.15, "swing": -1.3}[pose], {"hip": "fist", "wave": rng.choice(["open", "peace", "thumb"]), "swing": rng.choice(["fist", "open"])}[pose], 1)
    cast = rng.sample(CAST, n * rows)
    # little things first, where nobody stands
    slots = [(X * (i + 0.5) / n, H_ * j) for j in range(rows) for i in range(n)]
    HALF = {"mushroom": 0.35, "sun": 0.4, "planet": 0.46, "flower": 0.33, "star": 0.36, "cassette": 0.32, "bulb": 0.38, "cherry": 0.3, "cactus": 0.32}
    REACH = {"mushroom": 0.13, "flower": 0.1, "soda": 0.17, "icecream": 0.13, "cactus": 0.16, "bulb": 0.18, "cassette": 0.3, "cherry": 0.26, "star": 0.2, "heart": 0.2, "pizza": 0.17, "strawberry": 0.23}
    plan, big = [], []
    for j in range(rows):
        way = rng.choice([1, -1])
        ups = [rng.random() < 0.6]                                            # left hand of the first, then per gap: right hand up means the next left hand is down
        U = []
        for i in range(n):
            right = rng.random() < 0.5
            U.append((ups[-1], right))
            ups.append(not right)
        ext = []
        for i in range(n):
            q = cast[j * n + i]
            b, a = HALF.get(q, 0.29), REACH.get(q, 0.24)
            ext.append(tuple(max(b, a + (0.25 if u else 0.24), 0.36) for u in U[i]))
        plan.append((way, U, ext))
        big.append(sum(a + b for a, b in ext) - 0.05 * (n - 1))
    h = min(H_ * (0.8 if n > 1 else 0.77), min(X * 0.96 / b for b in big))
    for j in range(rows):
        gy = (base + 0.02) if j == rows - 1 else H_ * 0.95
        top, q_ = gy - h * 1.17, max(3, round(X / 0.27))                      # rows of small things above their heads
        lo = 0.07 if j == 0 else H_ * j + 0.12
        free, e_, y_ = [], 0, top
        while y_ > lo:
            free += [(X * (i + (0.5 if e_ % 2 == 0 else 0.0)) / q_, y_) for i in range(q_ + 1)]
            y_ -= 0.125
            e_ += 1
        for x, y in free:
            if 0.05 < x < X - 0.05 and 0.05 < y < gy - 0.09:
                sprinkle(x + v(-0.02, 0.02), y + v(-0.03, 0.03), v(0.032, 0.05))
        if j < rows - 1:
            k.put(k.poly([(-0.1, gy - 0.012), (X + 0.1, gy - 0.012), (X + 0.1, gy + 0.045), (-0.1, gy + 0.045)]), ink)
            for i in range(int(X / 0.05) + 1):
                if i % 2:
                    k.put(k.poly([(i * 0.05, gy - 0.004), (i * 0.05 + 0.05, gy - 0.004), (i * 0.05 + 0.05, gy + 0.037), (i * 0.05, gy + 0.037)]), WHITE)
        way, U, ext = plan[j]
        cc = [q for q in cs if q != bg]
        rng.shuffle(cc)
        x = X / 2 - big[j] * h / 2
        for i in range(n):
            x += ext[i][0] * h
            left, right = U[i]
            mascot(cast[j * n + i], x, gy, h * v(0.95, 1.0), way, cc[(i + 2 * j) % len(cc)], cc[(i + 2 * j + 2) % len(cc)], right if way > 0 else left, left if way > 0 else right)
            x += ext[i][1] * h - 0.05 * h
    del slots
    seal(doc, W, H)
    names = {"disco": "Disco Ball", "record": "Vinyl Record", "soda": "Soda Cup", "icecream": "Ice Cream", "bulb": "Light Bulb"}
    nm = [names.get(q, q.title()) for q in cast]
    title = "Groovy Cartoon Mascots Walking Together, %s, Seventies Rubber Hose Characters With Faces" % ", ".join(nm[:3])
    return doc, _out("groove_gang", "Groovy Walking Mascots", title, ["Groovy Mascot Characters", "Retro Rubber Hose Cartoon", "Seventies Character Set"], "Cheerful things with faces, bendy arms and big shoes walk along: %s." % ", ".join(q.lower() for q in nm),
                     ["groovy", "mascot", "cartoon character", "rubber hose", "1970s", "retro", "funny", "walking", "hippie", "sticker", "gloves", *[q.lower() for q in nm[:2]]], cs[:4], bg)


STYLES = {"astro_ride": "Astronaut riding an animal in space", "groove_gang": "Groovy walking mascots"}
GENERATORS = {k: globals()[k] for k in STYLES}
