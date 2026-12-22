"""More families of logo symbols (attached to logos.FAMILIES): people, animals, arrows, contour lines, facets, buildings,
technology, stars, food and care. Same rules as logos.py: everything is constructed, nothing traced, and layouts known from
real company signs or protected emblems are left out (see KEEP OUT)."""
import math

from .logos import (AND, CUTS, SUB, TAU, P, _flame, _spark, clip, drop, ell, flip, grow, join, lens, line, move, ngon, rect, shield, soft, turn)


def _heart(s=1.0, x=0.0, y=0.0):
    pts = []
    for i in range(160):
        t = TAU * i / 160
        pts.append((x + s * 0.0305 * 16 * math.sin(t) ** 3, y - s * 0.0305 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - 0.03 * s))
    return P(pts)


def _gap(pieces, g=0.022):
    """Later pieces lie on top and cut a clean gap into the ones before."""
    out = []
    for i, (p, t) in enumerate(pieces):
        top = [grow(q, g) for q, _ in pieces[i + 1:]]
        out.append((clip(p, join(*top), SUB) if top else p, t))
    return out


def _mir(half):
    return half + [(flip(p), t) for p, t in half]


def people(rng):
    """Heads and shoulders from circles: groups, rings, a pair."""
    k = rng.choice(["ring", "ring", "ring", "group", "pair", "fan", "fan"])
    if k == "ring":
        n = rng.choice([3, 4, 5, 6, 7])
        r = min(0.2, 0.3 * math.sin(math.pi / n) - 0.018)
        head = ell(0, -0.42, min(0.085, r * 0.56))
        arms = clip(ell(0, -0.29, r), ell(0, -0.29 - r * 0.7, r * 1.02), SUB)
        out = []
        for q in range(n):
            t = q % 3 if n != 4 else q % 2
            out += [(turn(head, TAU * q / n), t), (turn(arms, TAU * q / n), t)]
        return out, "Community Ring"
    if k == "group":
        def one(x, y, s):
            return join(ell(x, y - 0.17 * s, 0.115 * s)), clip(ell(x, y + 0.25 * s, 0.21 * s, 0.27 * s), rect(-2, -2, 2, y + 0.2 * s), AND)
        a, b, c = one(-0.29, 0.02, 0.85), one(0.29, 0.02, 0.85), one(0, 0.03, 1.12)
        out = [(a[1], 1), (b[1], 1), (a[0], 1), (b[0], 1), (c[1], 0), (c[0], 0)]
        return _gap(out, 0.026), "Team"
    if k == "pair":
        h = clip(_heart(0.9, 0, 0.12), rect(0.014, -2, 2, 2), AND)
        half = clip(h, clip(ell(0.05, 0.06, 0.13), rect(0, -2, 2, 2), AND), SUB) if rng.random() < 0.5 else h
        return [(ell(0.21, -0.39, 0.1), 1), (half, 1), (ell(-0.21, -0.39, 0.1), 0), (flip(half), 0)], "Two People Heart"
    n = rng.choice([3, 3, 5])                                                 # leaf-shaped bodies fanned out from one foot
    out = []
    for q in sorted(range(n), key=lambda z: -abs(z - n // 2)):
        a, d = (q - (n - 1) / 2) * (0.62 if n == 3 else 0.42), abs(q - n // 2)
        L = 0.6 - 0.07 * d
        out += [(turn(lens(0, 0.46 - L / 2, L, 0.24 if n == 3 else 0.18), a, 0, 0.46), d % 3 if n == 5 else (1, 0, 2)[q]), (turn(ell(0, 0.46 - L - 0.105, 0.085 if n == 3 else 0.07), a, 0, 0.46), d % 3 if n == 5 else (1, 0, 2)[q])]
    return _gap(out, 0.022), "Together"


def animals(rng):
    """Animal heads and bodies from a few arcs."""
    k = rng.choice(["fox", "owl", "cat", "whale", "rabbit", "bee", "turtle", "penguin", "elephant", "snail", "bear", "ram"])
    if k == "fox":
        side = [(P([(0.44, -0.44), (0.17, -0.21), (0.085, 0.1), (0.45, 0.02)]), 0), (P([(0.44, 0.055), (0.09, 0.135), (0.022, 0.42), (0.1, 0.38)]), 1)]
        return _mir(side) + [(P([(-0.135, -0.2), (0.135, -0.2), (0.055, 0.11), (0, 0.3), (-0.055, 0.11)]), 0), (soft(P([(-0.055, 0.385), (0.055, 0.385), (0, 0.47)]), 0.012), 2)], "Fox"
    if k == "owl":
        B = join(rect(-0.34, -0.2, 0.34, 0.2, 0.0), ell(0, 0.2, 0.34, 0.3), P([(-0.34, -0.46), (-0.05, -0.3), (0.05, -0.3), (0.34, -0.46), (0.34, 0), (-0.34, 0)]))
        eyes = join(ell(-0.155, -0.12, 0.13), ell(0.155, -0.12, 0.13))
        beak = P([(-0.05, -0.02), (0.05, -0.02), (0, 0.11)])
        belly = clip(ell(0, 0.33, 0.2, 0.25), B, AND)
        out = [(clip(clip(clip(B, eyes, SUB), grow(beak, 0.02), SUB), grow(belly, 0.026), SUB), 0), (join(ell(-0.145, -0.12, 0.065), ell(0.145, -0.12, 0.065)), 0), (beak, 2)]
        rows = join(*[clip(ell((i - 1 + (j % 2) * 0.5) * 0.13, 0.17 + j * 0.105, 0.062), ell((i - 1 + (j % 2) * 0.5) * 0.13, 0.13 + j * 0.105, 0.062), SUB) for j in range(4) for i in range(-1, 4)])
        return out + [(clip(belly, rows, SUB), 1)], "Owl"
    if k == "cat":
        H = join(rect(-0.4, -0.2, 0.4, 0.42, 0.28), soft(P([(-0.4, -0.46), (-0.4, 0.1), (0.0, -0.18)]), 0.02), soft(P([(0.4, -0.46), (0.4, 0.1), (0.0, -0.18)]), 0.02))
        eye = clip(lens(0.18, 0.06, 0.2, 0.13, math.pi / 2 - 0.2), ell(0.18, 0.06, 0.028, 0.07), SUB)
        nose = soft(P([(-0.05, 0.19), (0.05, 0.19), (0, 0.255)]), 0.01)
        wh = join(*[line([(0.2, 0.235 + q * 0.06), (0.52, 0.2 + q * 0.09)], 0.018) for q in range(2)])
        mouth = join(line([(0, 0.25), (0, 0.3)], 0.018), line([(0, 0.3), (0.06, 0.33)], 0.018), line([(0, 0.3), (-0.06, 0.33)], 0.018))
        two = rng.random() < 0.5
        out = clip(clip(H, join(eye, flip(eye), nose, mouth), SUB), join(wh, flip(wh)), SUB)
        return ([(clip(out, rect(-1, -1, 0, 1), AND), 0), (clip(out, rect(0, -1, 1, 1), AND), 1)] if two else [(out, 0), (nose, 2)]), "Cat"
    if k == "whale":
        fl = clip(clip(ell(0.21, -0.22, 0.31, 0.2), ell(0.3, -0.42, 0.33, 0.22), SUB), rect(0.0, -1, 1, 1), AND)
        stem = clip(clip(rect(-0.2, -0.2, 0.2, 0.28), ell(-0.29, 0.02, 0.235, 0.33), SUB), ell(0.29, 0.02, 0.235, 0.33), SUB)
        T = join(fl, flip(fl), stem)
        w = lambda y: P([(x, y + 0.03 * math.sin(x * 14)) for x in (-0.46 + 0.92 * i / 80 for i in range(81))] + [(x, y + 0.075 + 0.03 * math.sin(x * 14)) for x in (0.46 - 0.92 * i / 80 for i in range(81))])
        return [(clip(T, grow(w(0.21), 0.022), SUB), 0), (w(0.21), 1), (move(clip(w(0.21), rect(-0.3, -1, 0.3, 1), AND), 0, 0.13), 2)], "Whale Tail"
    if k == "rabbit":
        ear = lens(0.13, -0.24, 0.56, 0.19, 0.2)
        inn = lens(0.13, -0.22, 0.36, 0.075, 0.2)
        H = ell(0, 0.2, 0.27, 0.25)
        face = join(ell(-0.11, 0.15, 0.03), ell(0.11, 0.15, 0.03), soft(P([(-0.035, 0.24), (0.035, 0.24), (0, 0.285)]), 0.008))
        return _mir([(clip(clip(ear, inn, SUB), grow(H, 0.022), SUB), 1)]) + [(clip(H, face, SUB), 0)], "Rabbit"
    if k == "bee":
        B = ell(0, 0.14, 0.18, 0.32)
        bands = join(*[clip(ell(0, y + 0.3, 0.5), ell(0, y + 0.385, 0.5), SUB) for y in (0.24, 0.41, 0.58)])
        bands = join(*[rect(-0.4, y, 0.4, y + 0.035) for y in (0.05, 0.17, 0.29)])
        wing = lens(0.29, -0.06, 0.5, 0.24, 1.05)
        head = ell(0, -0.27, 0.105)
        ant = line([(0.045, -0.35), (0.09, -0.43), (0.16, -0.46)], 0.026)
        return _mir([(clip(wing, grow(B, 0.022), SUB), 1), (clip(ant, head, SUB), 0)]) + [(clip(B, bands, SUB), 0), (clip(head, grow(B, 0.022), SUB), 0)], "Bee"
    if k == "turtle":
        S = ell(0, 0.02, 0.29, 0.33)
        hexa = soft(turn(ngon(6, 0.15), math.pi / 6), 0.01)
        cuts = join(*[line([(0.13 * math.cos(a), 0.02 + 0.13 * math.sin(a)), (0.6 * math.cos(a), 0.02 + 0.6 * math.sin(a))], 0.024, False) for a in (math.pi / 6 * (2 * q) for q in range(6))])
        hx = move(hexa, 0, 0.02)
        plates = clip(clip(S, cuts, SUB), grow(hx, 0.024), SUB)
        leg = [(clip(lens(0.33, -0.24, 0.34, 0.17, 0.95), grow(S, 0.024), SUB), 1), (clip(lens(0.27, 0.32, 0.25, 0.14, 2.3), grow(S, 0.024), SUB), 1)]
        return _mir(leg) + [(clip(ell(0, -0.4, 0.1, 0.12), grow(S, 0.024), SUB), 1), (plates, 0), (hx, 0)], "Turtle"
    if k == "penguin":
        B = join(ell(0, 0.08, 0.27, 0.4), ell(0, -0.25, 0.2))
        belly = clip(join(ell(0, 0.16, 0.175, 0.29), ell(-0.075, -0.2, 0.09), ell(0.075, -0.2, 0.09)), rect(-1, -1, 1, 0.42), AND)
        wing = clip(lens(0.33, 0.08, 0.44, 0.15, -0.25), grow(B, 0.022), SUB)
        return _mir([(wing, 0), (soft(rect(0.03, 0.46, 0.2, 0.515), 0.025), 2)]) + [(clip(B, belly, SUB), 0), (join(ell(-0.07, -0.21, 0.025), ell(0.07, -0.21, 0.025)), 0), (P([(-0.05, -0.15), (0.05, -0.15), (0, -0.07)]), 2)], "Penguin"
    if k == "elephant":
        ear = ell(0.27, -0.12, 0.22, 0.28)
        head = join(ell(0, -0.17, 0.2), rect(-0.2, -0.17, 0.2, 0.0), P([(-0.2, -0.02), (0.2, -0.02), (0.075, 0.24), (0.06, 0.5), (-0.06, 0.5), (-0.075, 0.24)]))
        head = clip(head, join(*[rect(-0.3, y, 0.3, y + 0.02) for y in (0.24, 0.31, 0.38)]), SUB)
        tusk = clip(clip(ell(0.12, 0.1, 0.17), ell(0.12, 0.05, 0.155), SUB), rect(0.1, 0, 1, 1), AND)
        eyes = join(ell(-0.1, -0.08, 0.025), ell(0.1, -0.08, 0.025))
        return _mir([(clip(ear, grow(head, 0.024), SUB), 1), (clip(tusk, grow(head, 0.016), SUB), 2)]) + [(clip(head, eyes, SUB), 0)], "Elephant"
    if k == "snail":
        w = 0.062
        sp = [((0.03 + 0.028 * t) * math.cos(t + 2.2) + 0.08, (0.03 + 0.028 * t) * math.sin(t + 2.2) - 0.06) for t in (i * 0.09 for i in range(125))]
        shell = line(sp, w)
        B = line([(0.44, 0.35), (-0.18, 0.35), (-0.31, 0.31), (-0.35, 0.18), (-0.36, 0.0)], 0.105)
        eye = join(line([(-0.38, -0.02), (-0.45, -0.17)], 0.028), line([(-0.34, -0.02), (-0.31, -0.18)], 0.028), ell(-0.45, -0.18, 0.03), ell(-0.31, -0.19, 0.03))
        return [(clip(B, grow(shell, 0.022), SUB), 1), (eye, 1), (shell, 0)], "Snail"
    if k == "bear":
        ear = clip(ell(0.26, -0.28, 0.14), ell(0.26, -0.28, 0.06), SUB)
        H = rect(-0.38, -0.34, 0.38, 0.38, 0.33)
        mz = ell(0, 0.17, 0.17, 0.14)
        nose = ell(0, 0.1, 0.065, 0.045)
        return _mir([(clip(ear, grow(H, 0.022), SUB), 0)]) + [(clip(H, join(mz, ell(-0.16, -0.05, 0.035), ell(0.16, -0.05, 0.035)), SUB), 0), (join(nose, line([(0, 0.12), (0, 0.22)], 0.022)), 0)], "Bear"   # KEEP OUT: black-and-white panda
    horn = line([((0.05 + 0.021 * t) * math.cos(-t + 2.6) + 0.27, (0.05 + 0.021 * t) * math.sin(-t + 2.6) - 0.06) for t in (i * 0.1 for i in range(83))], 0.085)
    H = P([(-0.16, -0.36), (0.16, -0.36), (0.15, 0.0), (0.09, 0.36), (0, 0.44), (-0.09, 0.36), (-0.15, 0.0)])
    H = soft(H, 0.04)
    f = join(ell(-0.075, -0.02, 0.022), ell(0.075, -0.02, 0.022), P([(-0.05, 0.29), (0.05, 0.29), (0, 0.35)]))
    return _mir([(clip(horn, grow(H, 0.024), SUB), 1)]) + [(clip(H, f, SUB), 0)], "Ram"


def arrows(rng):
    """Growth, direction and turning."""
    k = rng.choice(["chevrons", "loop", "plane", "compass", "facet", "bars", "corner", "fan"])
    if k == "chevrons":
        n = rng.choice([3, 4])
        out = []
        for q in range(n):
            w, y, h = 0.46 - 0.085 * q, 0.34 - 0.22 * q, 0.13
            out.append((P([(-w, y), (0, y - w * 0.72), (w, y), (w, y + h), (0, y - w * 0.72 + h), (-w, y + h)]), min(2, q * 3 // n)))
        return out, "Rising Arrows"
    if k == "loop":
        n = rng.choice([2, 4, 5])
        w = 0.13
        out = []
        for q in range(n):
            s = TAU / n
            r = 0.36
            arc = [(r * math.cos(t), r * math.sin(t)) for t in (q * s + (s - 0.62) * i / 40 for i in range(41))]
            e = q * s + s - 0.63
            tip = P([((r - 0.14) * math.cos(e), (r - 0.14) * math.sin(e)), ((r + 0.14) * math.cos(e), (r + 0.14) * math.sin(e)), (r * math.cos(e + 0.44), r * math.sin(e + 0.44))])
            out.append((join(line(arc, w, False), tip), q % 3 if n != 4 else q % 2))
        return out, "Turning Arrows"
    if k == "plane":
        a = P([(0.5, -0.46), (-0.5, -0.06), (-0.2, 0.1)])
        b = P([(0.5, -0.46), (-0.1, 0.16), (0.24, 0.36)])
        c = P([(0.42, -0.36), (-0.19, 0.155), (-0.17, 0.44), (-0.02, 0.25), (-0.13, 0.18)])
        t = [line([(-0.5 + 0.05 * q, 0.2 + 0.13 * q), (-0.31 + 0.02 * q, 0.13 + 0.12 * q)], 0.032) for q in range(3)]
        return [(grow(a, -0.008, True), 0), (grow(b, -0.008, True), 0), (grow(c, -0.006, True), 1), (join(*t), 2)], "Paper Plane"
    if k == "compass":
        ring = clip(ell(0, 0, 0.5), ell(0, 0, 0.425), SUB)
        ring = clip(ring, join(*[turn(rect(-0.022, -1, 0.022, 0), q * math.pi / 2) for q in range(4)]), SUB)
        a = 0.785
        up, dn = turn(P([(-0.105, 0), (0, -0.36), (0.105, 0)]), a), turn(P([(-0.105, 0), (0, 0.36), (0.105, 0)]), a)
        hole = ell(0, 0, 0.036)
        return [(ring, 0), (clip(up, hole, SUB), 2), (clip(grow(dn, -0.004), hole, SUB), 1)], "Compass"
    if k == "facet":
        out = [(P([(-0.012, -0.5), (-0.44, 0.02), (-0.2, 0.02), (-0.012, -0.2)]), 0), (P([(0.012, -0.5), (0.44, 0.02), (0.2, 0.02), (0.012, -0.2)]), 1),
               (P([(-0.012, -0.16), (-0.17, 0.025), (-0.17, 0.5), (-0.012, 0.36)]), 1), (P([(0.012, -0.16), (0.17, 0.025), (0.17, 0.5), (0.012, 0.36)]), 0)]
        return out, "Folded Arrow"
    if k == "bars":
        n = rng.choice([3, 4])
        w = 0.72 / n
        out = [(rect(-0.42 + q * (w + 0.03), 0.5 - 0.2 - 0.44 * (q + 0.4) / n, -0.42 + q * (w + 0.03) + w, 0.5, 0.03), q % 3) for q in range(n)]
        sw = P([(-0.46, 0.02), (0.18, -0.28), (0.145, -0.37), (0.46, -0.4), (0.27, -0.13), (0.23, -0.2), (-0.44, 0.1)])
        return _gap(out + [(sw, 0)], 0.024), "Growth Arrow"
    if k == "corner":
        out = []
        for q in range(3):
            r = 0.86 - 0.24 * q
            arc = clip(clip(ell(0.42, 0.44, r), ell(0.42, 0.44, r - 0.15), SUB), rect(-1, -1, 0.42, 0.44), AND)
            out.append((arc, q))
        tip = P([(0.42, -0.62 + 0.03), (0.42, -0.09), (0.66, -0.355 + 0.015)])
        out[0] = (join(out[0][0], move(tip, 0, 0)), 0)
        return out, "Curved Arrow"
    n = rng.choice([3, 5])
    out = []
    for q in range(n):
        a = (q - (n - 1) / 2) * (1.9 / n)
        L = 0.5 if q == n // 2 else 0.42
        A = P([(-0.035, 0), (-0.035, -L), (-0.095, -L), (0, -L - 0.16), (0.095, -L), (0.035, -L), (0.035, 0)])
        out.append((clip(turn(A, a), ell(0, 0, 0.13), SUB), min(q, n - 1 - q) % 3))
    return [(move(p, 0, 0.3), t) for p, t in out] + [(ell(0, 0.3, 0.09), 0)], "Spreading Arrows"


def contour(rng):
    """One shape drawn as rings of even lines; sometimes the two halves are half a step apart."""
    k = rng.choice(["heart", "drop", "leaf", "hexagon", "squircle", "shield", "arch", "house", "bloom", "triangle"])         # KEEP OUT: plain round target
    B = {"heart": lambda: _heart(), "drop": lambda: drop(0, 0.13, 0.36, 0.62), "leaf": lambda: turn(join(ell(0, 0, 0.42), rect(0, -0.42, 0.42, 0)), 0), "hexagon": lambda: soft(ngon(6, 0.5), 0.04), "squircle": lambda: rect(-0.46, -0.46, 0.46, 0.46, 0.16),
         "shield": shield, "arch": lambda: join(ell(0, -0.08, 0.42), rect(-0.42, -0.08, 0.42, 0.5)), "house": lambda: soft(P([(-0.42, -0.1), (0, -0.5), (0.42, -0.1), (0.42, 0.46), (-0.42, 0.46)]), 0.03),
         "bloom": lambda: join(*[ell(0.25 * math.cos(q * TAU / 5 - 1.571), 0.25 * math.sin(q * TAU / 5 - 1.571), 0.235) for q in range(5)]), "triangle": lambda: soft(P([(0, -0.46), (0.5, 0.4), (-0.5, 0.4)]), 0.09)}[k]()
    n = rng.choice([3, 4, 5])
    st = {3: 0.066, 4: 0.05, 5: 0.041}[n]
    sharp = k in ("house", "arch", "hexagon", "triangle")

    def rings(shift):
        out = []
        for q in range(n + 1):
            a, b = grow(B, -st * (2 * q + shift), sharp), grow(B, -st * (2 * q + 1 + shift), sharp)
            if q == n:
                b = []
            if a:
                out.append((clip(a, b, SUB) if b else a, q))
        return out
    how = rng.choice(["plain", "plain", "shift", "shift", "fade"])
    if how == "shift":
        cut = turn(rect(-2, -2, 0, 2), rng.choice([0, 0.6, math.pi / 2]))
        out = [(clip(p, cut, AND), 0) for p, _ in rings(0)] + [(clip(p, cut, SUB), 1) for p, _ in rings(1)]
        out = [(join(*[p for p, t in out if t == 0]), 0), (join(*[p for p, t in out if t == 1]), 1)]
    else:
        out = [(p, 0 if how == "plain" else q % 3) for p, q in rings(0)]
    names = {"leaf": "Leaf", "bloom": "Flower", "squircle": "Square"}
    return [(p, t) for p, t in out if p], "Contour " + names.get(k, k.title())


def facets(rng):
    """Cut stones and stars: flat planes in light and dark."""
    k = rng.choice(["brilliant", "hexgem", "crystal", "star", "star", "heart", "peak"])
    out = []
    if k == "brilliant":
        top, mid = -0.36, -0.12
        T = [(-0.27, top), (-0.09, top), (0.09, top), (0.27, top)]
        M_ = [(-0.5, mid), (-0.2, mid), (0.2, mid), (0.5, mid)]
        b = (0, 0.46)
        fs = [([T[0], M_[0], M_[1]], 0), ([T[0], (0, top), M_[1]], 1), ([(0, top), M_[1], M_[2]], 2), ([(0, top), T[3], M_[2]], 1), ([T[3], M_[2], M_[3]], 0), ([M_[0], M_[1], b], 1), ([M_[1], M_[2], b], 0), ([M_[2], M_[3], b], 2)]
        out = [(P(f), t) for f, t in fs]
        w = "Diamond"
    elif k == "hexgem":
        n = rng.choice([5, 7, 8])                                             # KEEP OUT: six sides, which show a six-pointed star
        o = [(0.5 * math.cos(TAU * q / n - math.pi / 2), 0.5 * math.sin(TAU * q / n - math.pi / 2)) for q in range(n)]
        i = [(0.27 * math.cos(TAU * (q + 0.5) / n - math.pi / 2), 0.27 * math.sin(TAU * (q + 0.5) / n - math.pi / 2)) for q in range(n)]
        for q in range(n):
            out.append((P([o[q], o[(q + 1) % n], i[q]]), q % 2))
            out.append((P([o[q], i[q - 1], i[q]]), 1 + q % 2))
        out.append((P(i), 0))
        w = "Cut Gem"
    elif k == "crystal":
        def cr(x, y, h, a, t):
            L = [([(-0.12, -h * 0.62), (0, -h), (0, h * 0.0 + 0.0), (-0.12, 0)], t), ([(0, -h), (0.12, -h * 0.62), (0.12, 0), (0, 0)], (t + 1) % 3)]
            return [(move(turn(P(f), a), x, y), tt) for f, tt in L]
        out = [(clip(p, rect(-1, -1, 1, 0.4), AND), t) for p, t in cr(-0.1, 0.44, 0.6, -0.55, 1) + cr(0.1, 0.44, 0.6, 0.55, 1) + cr(0, 0.42, 0.92, 0, 0)]
        out = _gap(out, 0.012)
        w = "Crystals"
    elif k == "star":
        n = rng.choice([4, 5, 7, 8])                                          # KEEP OUT: the six-pointed star of two triangles, five-pointed stars drawn as a line
        inner = {4: 0.17, 5: 0.21, 7: 0.27, 8: 0.29}[n]
        for q in range(n):
            a = TAU * q / n - math.pi / 2
            tip = (0.5 * math.cos(a), 0.5 * math.sin(a))
            for s in (-1, 1):
                b = a + s * math.pi / n
                out.append((P([(0, 0), tip, (inner * math.cos(b), inner * math.sin(b))]), 0 if s < 0 else 1))
        w = "Faceted Star"
    elif k == "heart":
        ps = [(0, -0.2), (0.2, -0.4), (0.42, -0.33), (0.5, -0.1), (0.36, 0.14), (0, 0.46), (-0.36, 0.14), (-0.5, -0.1), (-0.42, -0.33), (-0.2, -0.4)]
        c1, c2 = (0.2, -0.08), (-0.2, -0.08)
        for q in range(10):
            a, b = ps[q], ps[(q + 1) % 10]
            c = c1 if a[0] + b[0] > 0 else c2
            out.append((P([a, b, c]), (0, 1, 2, 1, 0, 1, 2, 0, 1, 2)[q]))
        out += [(P([ps[0], c1, (0, 0.46)]), 0), (P([ps[0], c2, (0, 0.46)]), 1)]
        w = "Faceted Heart"
    else:
        for x, h, wd, t in ((-0.27, 0.46, 0.25, 1), (0.28, 0.54, 0.25, 1), (0.0, 0.78, 0.26, 0)):
            out += [(P([(x - wd, 0.38), (x, 0.38 - h), (x, 0.38)]), t), (P([(x, 0.38 - h), (x + wd, 0.38), (x, 0.38)]), 2 if t else 1)]
        res = []
        for i, (p, t) in enumerate(out):
            top = [grow(q, 0.022, True) for q, _ in out[(i // 2 + 1) * 2:]]
            res.append((clip(p, join(*top), SUB) if top else p, t))
        out = res
        w = "Faceted Peaks"
    return [(grow(p, -0.008, True), t) for p, t in out], w


def homes(rng):
    """Houses, towers, bridges, keys."""
    k = rng.choice(["house", "roofs", "city", "key", "bridge", "bank", "windows"])
    if k == "house":
        H = join(soft(P([(-0.5, -0.02), (0, -0.48), (0.5, -0.02), (0.42, 0.06), (0, -0.33), (-0.42, 0.06)]), 0.012))
        B = P([(-0.36, 0.06), (0, -0.265), (0.36, 0.06), (0.36, 0.44), (-0.36, 0.44)])
        w = rng.choice(["leaf", "heart", "keyhole", "spark", "sprout", "flame", "bolt"])
        S = move(CUTS[w](), 0, 0.14, 0.62)
        return [(H, 1), (clip(soft(B, 0.02), S, SUB), 0)], "Home"
    if k == "roofs":
        n = rng.choice([3, 4])
        out = []
        for q in range(n):
            y, w = -0.46 + q * 0.17, 0.5 - q * 0.02
            out.append((P([(-w, y + 0.36), (0, y), (w, y + 0.36), (w, y + 0.46), (0, y + 0.1), (-w, y + 0.46)]), q % 3))
        base = clip(rect(-0.3, 0.0, 0.3, 0.5), P([(-0.6, y + 0.36 + 0.13), (0, y + 0.13), (0.6, y + 0.49), (0.6, 2), (-0.6, 2)]), AND)
        door = join(ell(0, 0.4, 0.075), rect(-0.075, 0.4, 0.075, 0.6))
        return out + [(clip(base, door, SUB), 0)], "Roofs"
    if k == "city":
        n = rng.choice([3, 4, 5])
        w = 0.94 / n
        hs = [rng.uniform(0.45, 0.95) for _ in range(n)]
        hs[rng.randrange(n)] = 0.98
        out = []
        for q in range(n):
            x0 = -0.47 + q * w
            t = 0.5 - hs[q]
            s = rng.choice([-1, 1])
            B = P([(x0 + 0.012, t + (0.1 if s > 0 else 0)), (x0 + w - 0.012, t + (0.1 if s < 0 else 0)), (x0 + w - 0.012, 0.5), (x0 + 0.012, 0.5)])
            win = join(*[rect(x0 + w * u - 0.02, y, x0 + w * u + 0.02, y + 0.055) for u in ((0.34, 0.66) if n < 5 else (0.5,)) for y in [t + 0.17 + 0.105 * j for j in range(int((hs[q] - 0.27) / 0.105))]] or [rect(0, 0, 0.0001, 0.0001)])
            out.append((clip(B, win, SUB), q % 3))
        return out, "City Towers"
    if k == "key":
        bow = ell(0, -0.24, 0.25)
        S = move(CUTS[rng.choice(["heart", "leaf", "spark"])](), 0, -0.24, 0.5) if rng.random() < 0.6 else ell(0, -0.24, 0.12)
        shaft = join(rect(-0.05, -0.02, 0.05, 0.5), rect(0.0, 0.3, 0.17, 0.375), rect(0.0, 0.42, 0.13, 0.5))
        return [(turn(p, 0.6), t) for p, t in [(clip(bow, S, SUB), 0), (clip(shaft, grow(bow, 0.024), SUB), 1)]], "Key"
    if k == "bridge":
        deck = rect(-0.5, 0.16, 0.5, 0.23)
        out = [(deck, 0)]
        for s in (-1, 1):
            out.append((rect(s * 0.25 - 0.035, -0.32, s * 0.25 + 0.035, 0.42), 0))
        cab = [(x, -0.27 + 0.36 * (1 - (x / 0.25) ** 2)) for x in (-0.25 + 0.5 * i / 30 for i in range(31))]
        ca = join(line(cab, 0.03, False), line([(-0.25, -0.27), (-0.5, 0.14)], 0.03, False), line([(0.25, -0.27), (0.5, 0.14)], 0.03, False))
        hang = join(*[rect(x - 0.01, -0.27 + 0.36 * (1 - (x / 0.25) ** 2), x + 0.01, 0.16) for x in (-0.16, -0.08, 0, 0.08, 0.16)])
        tow = join(out[1][0], out[2][0])
        wave = P([(x, 0.34 + 0.02 * math.sin(x * 25)) for x in (-0.5 + i / 80 for i in range(81))] + [(x, 0.385 + 0.02 * math.sin(x * 25)) for x in (0.5 - i / 80 for i in range(81))])
        return [(join(tow, deck), 0), (clip(join(ca, hang), grow(join(tow, deck), 0.012), SUB), 1), (clip(wave, grow(tow, 0.024), SUB), 2)], "Bridge"
    if k == "bank":
        n = rng.choice([3, 4])
        out = [(soft(P([(-0.5, -0.16), (0, -0.48), (0.5, -0.16)]), 0.015), 0), (rect(-0.5, 0.36, 0.5, 0.46), 0)]
        out[0] = (clip(out[0][0], ell(0, -0.27, 0.06), SUB), 0)
        for q in range(n):
            x = -0.36 + 0.72 * q / (n - 1)
            out.append((rect(x - 0.055, -0.11, x + 0.055, 0.31), 1))
        return out, "Columns"
    B = rng.choice([lambda: rect(-0.46, -0.46, 0.46, 0.46, 0.1), lambda: join(ell(0, -0.08, 0.4), rect(-0.4, -0.08, 0.4, 0.5))])()
    g = 0.03                                                                  # KEEP OUT: four plain square panes
    f = clip(clip(B, rect(-0.12 - g / 2, -1, -0.12 + g / 2, 1), SUB), rect(-0.12, 0.05 - g / 2, 1, 0.05 + g / 2), SUB)
    sun = clip(ell(0.16, 0.05, 0.17), rect(-1, -1, 1, 0.05), AND)
    a = clip(f, grow(sun, g * 0.8), SUB)
    return [(clip(a, rect(-1, -1, -0.12, 1), AND), 0), (clip(a, rect(-0.12, -1, 1, 0.05), AND), 1), (clip(a, rect(-0.12, 0.05, 1, 1), AND), 2), (clip(sun, rect(-1, -1, 1, 0.05 - g / 2), AND), 0)], "Sunrise Window"


def tech(rng):
    """Networks, circuits, chips, data and sound."""
    k = rng.choice(["pixels", "nodes", "circuit", "chip", "cloud", "wave", "atom", "hexnet"])
    if k == "pixels":
        n = rng.choice([5, 6])
        s = 1 / n
        out = []
        for i in range(n):
            for j in range(n):
                d = (i + (n - 1 - j)) / (2 * n - 2)
                f = 1.0 if d < 0.42 else 1.0 - (d - 0.42) * 1.35
                if f > 0.14:
                    h = s / 2 * f * (0.88)
                    x, y = (i + 0.5) * s - 0.5, (j + 0.5) * s - 0.5
                    out.append((rect(x - h, y - h, x + h, y + h, h * 0.25), 0 if d < 0.42 else 1 if d < 0.7 else 2))
        return out, "Digital Pixels"
    if k == "nodes":
        n = rng.choice([5, 6, 7])
        pts = [(0.4 * math.cos(TAU * q / n - math.pi / 2), 0.4 * math.sin(TAU * q / n - math.pi / 2)) for q in range(n)]
        ln = join(*[line([(0, 0), p], 0.034) for p in pts], *[line([pts[q], pts[(q + 1) % n]], 0.034) for q in range(n)])
        dots_ = [(ell(x, y, 0.085), q % 2 + 1 if n % 2 == 0 else 1) for q, (x, y) in enumerate(pts)]
        c = ell(0, 0, 0.135)
        return [(clip(ln, join(*[grow(p, 0.022) for p, _ in dots_], grow(c, 0.022)), SUB), 0), (c, 0)] + dots_, "Network"
    if k == "circuit":
        half = []
        for q, (x, y0, y1) in enumerate(((0.12, -0.12, -0.36), (0.26, 0.0, -0.2), (0.38, 0.14, 0.0))):
            half.append((line([(x * 0.55, 0.5), (x * 0.55, y0 + 0.16), (x, y0), (x, y1 + 0.05)], 0.05, False), q))
            half.append((clip(ell(x, y1, 0.075), ell(x, y1, 0.034), SUB), q))
        out = _mir(half) + [(line([(0, 0.5), (0, -0.4)], 0.05, False), 0), (clip(ell(0, -0.42, 0.075), ell(0, -0.42, 0.034), SUB), 0)]
        return [(clip(p, ell(0, -0.42, 0.036), SUB), t) for p, t in out], "Circuit Tree"
    if k == "chip":
        B = rect(-0.33, -0.33, 0.33, 0.33, 0.07)
        S = move(CUTS[rng.choice(["spark", "bolt", "leaf", "eye", "heart"])](), 0, 0, 0.62)
        pins = []
        for q in range(4):
            for x in (-0.18, 0, 0.18):
                pins.append(turn(rect(x - 0.032, -0.5, x + 0.032, -0.36, 0.015), q * math.pi / 2))
        return [(clip(B, S, SUB), 0), (join(*pins), 1)], "Smart Chip"
    if k == "cloud":
        C = join(ell(-0.24, 0.06, 0.19), ell(0.03, -0.08, 0.27), ell(0.28, 0.08, 0.17), rect(-0.24, 0.0, 0.28, 0.25))
        how = rng.choice(["arrow", "bars", "nodes"])
        if how == "arrow":
            return [(clip(C, move(CUTS["arrow"](), 0.02, 0.04, 0.62), SUB), 0)], "Cloud Upload"
        if how == "bars":
            return [(C, 0)] + [(rect(-0.3 + 0.13 * q, 0.31, -0.24 + 0.13 * q, 0.31 + (0.1, 0.19, 0.13, 0.22, 0.09)[q], 0.028), 1 + q % 2) for q in range(5)], "Cloud Data"
        out = [(C, 0)]
        for x, y in ((-0.2, 0.42), (0.02, 0.5), (0.24, 0.42)):
            out += [(rect(x - 0.016, 0.285, x + 0.016, y - 0.065), 1), (ell(x, y, 0.05), 2)]
        return out, "Cloud Network"
    if k == "wave":
        n = rng.choice([7, 9])
        w = 1 / (n * 1.55)
        ph = rng.choice([0, 1])
        out = []
        for q in range(n):
            x = (q - (n - 1) / 2) * w * 1.55
            env = math.cos(x * 2.6)
            h = 0.47 * env * (0.45 + 0.55 * abs(math.cos(q * 1.25 + ph)))
            out.append((rect(x - w / 2, -max(h, w / 2 + 0.01), x + w / 2, max(h, w / 2 + 0.01), w * 0.499), (0, 1, 2, 1)[q % 4]))
        return out, "Sound Wave"
    if k == "atom":
        n = 2                                                                 # KEEP OUT: three rings round a dot
        rs = []
        for q in range(n):
            a = q * math.pi / n + 0.785
            rs.append((clip(ell(0, 0, 0.5, 0.2, rot=a), ell(0, 0, 0.45, 0.15, rot=a), SUB), q))
        out = _gap(rs, 0.016)
        return [(clip(p, ell(0, 0, 0.11), SUB), t) for p, t in out] + [(ell(0, 0, 0.085), 0)], "Atom"
    out = []
    r = 0.165
    for q in range(7):
        x, y = (0, 0) if q == 6 else (0.31 * math.cos(q * TAU / 6 + math.pi / 6), 0.31 * math.sin(q * TAU / 6 + math.pi / 6))
        H = soft(ngon(6, r, -math.pi / 2, x, y), 0.012)
        if q in (1, 4) or (q == 6 and rng.random() < 0.5):
            H = clip(H, soft(ngon(6, r * 0.55, -math.pi / 2, x, y), 0.01), SUB)
        out.append((H, q % 3))
    return out, "Honeycomb"


def stars(rng):
    """Sparks, shooting stars and suns."""
    k = rng.choice(["cluster", "shooting", "sun", "sun", "blades", "badge", "moonrise"])
    if k == "cluster":
        s = rng.choice([-1, 1])
        out = [(move(_spark(0.4, 0.66), -0.07 * s, 0.07), 0), (move(_spark(0.17, 0.66), 0.32 * s, -0.31), 1), (move(_spark(0.1, 0.66), 0.4 * s, 0.02), 2)]
        return out, "Sparkles"
    if k == "shooting":
        S = turn(P([((0.24 if q % 2 == 0 else 0.108) * math.cos(TAU * q / 10 - math.pi / 2), (0.24 if q % 2 == 0 else 0.108) * math.sin(TAU * q / 10 - math.pi / 2)) for q in range(10)]), 0.3)
        S = move(soft(S, 0.012), 0.24, -0.24)
        out = []
        for q, (a, b) in enumerate(((0.62, 0.0), (0.8, 0.12), (0.62, 0.24))):
            x, y = 0.1 + (q - 1) * 0.11, -0.1 + (q - 1) * 0.11
            out.append((P([(x - 0.035, y - 0.035), (x + 0.035, y + 0.035), (x - a * 0.7, y + a * 0.7)]), 1 + q % 2))
        return _gap(out + [(S, 0)], 0.024), "Shooting Star"
    if k == "sun":
        n = rng.choice([8, 10, 12, 16])
        R = rng.choice([0.2, 0.24])
        kind = rng.choice(["tri", "drop", "leaf"])
        out = []
        for q in range(n):
            L = 0.5 if q % 2 == 0 else 0.42
            w = min(0.93 * R * math.tan(math.pi / n), (L - R - 0.045) * 0.3)
            ray = {"tri": lambda: P([(-w * 1.25, -R - 0.045), (0, -L), (w * 1.25, -R - 0.045)]), "drop": lambda: drop(0, -R - 0.045 - w, w, L - R - 0.045 - w), "leaf": lambda: lens(0, -(R + 0.045 + L) / 2, L - R - 0.045, w * 2)}[kind]()
            out.append((turn(ray, TAU * q / n), 1 + q % 2))
        c = ell(0, 0, R)
        if rng.random() < 0.4:
            c = clip(c, ell(0, 0, R - 0.05), SUB)
        return out + [(c, 0)], "Sun"
    if k == "blades":
        n = rng.choice([7, 8, 9, 10])
        w = 0.5 * math.sin(math.pi / n)
        b = P([(0, -0.5), (w * 0.72, -0.27), (0, -0.07), (-w * 0.72, -0.27)])
        out = []
        for q in range(n):
            out.append((clip(turn(b, TAU * q / n), turn(rect(0, -2, 2, 2), TAU * q / n), AND), 0))
            out.append((clip(turn(b, TAU * q / n), turn(rect(-2, -2, 0, 2), TAU * q / n), AND), 1))
        return [(clip(p, ell(0, 0, 0.09), SUB), t) for p, t in out], "Star Burst"
    if k == "badge":
        n = rng.choice([10, 12, 16])
        B = P([((0.5 if q % 2 == 0 else 0.43) * math.cos(TAU * q / (2 * n)), (0.5 if q % 2 == 0 else 0.43) * math.sin(TAU * q / (2 * n))) for q in range(2 * n)])
        w = rng.choice(["leaf", "mountain", "flame", "bird", "eye", "heart"])
        S = clip(CUTS[w](), ell(0, 0, 0.32), AND)
        S = move(S, 0, 0, 0.85 if w != "mountain" else 1)
        ring = clip(ell(0, 0, 0.385), ell(0, 0, 0.36), SUB)
        return [(clip(soft(B, 0.012), join(S, ring), SUB), 0)], "Seal"
    m = clip(ell(0, 0.05, 0.38), ell(0.0, -0.14, 0.34), SUB)
    return [(m, 0), (move(_spark(0.23), 0, -0.13), 1), (rect(-0.24, 0.47, 0.24, 0.51, 0.018), 2)], "Star Cradle"


def food(rng):
    """Cups, grain, fruit and a cone."""
    k = rng.choice(["cup", "wheat", "citrus", "cherry", "cone", "bottle", "pepper", "bowl", "bean", "egg"])
    if k == "cup":
        C = clip(join(rect(-0.32, -0.12, 0.2, 0.36, 0.0)), clip(rect(-1, -1, 1, 0.12), ell(-0.06, 0.1, 0.26, 0.28), 1), AND)
        H = clip(clip(ell(0.21, 0.07, 0.15), ell(0.21, 0.07, 0.085), SUB), grow(C, 0.0), SUB)
        st = [move(P([(0.03 * math.sin(i * 0.33) - 0.022, -i * 0.012) for i in range(24)] + [(0.03 * math.sin(i * 0.33) + 0.022, -i * 0.012) for i in range(23, -1, -1)]), x, -0.18) for x in (-0.18, -0.06, 0.06)]
        if rng.random() < 0.4:
            C = clip(C, move(CUTS["leaf"](), -0.06, 0.1, 0.42), SUB)
        return [(join(C, H), 0), (join(*st), 1), (rect(-0.38, 0.43, 0.27, 0.49, 0.028), 0)], "Coffee Cup"
    if k == "wheat":
        half = []
        for q in range(4):
            half.append((lens(0.105, -0.13 + q * 0.145, 0.25, 0.115, 0.62), q % 2))
        return _mir(half) + [(lens(0, -0.36, 0.27, 0.13), 0), (line([(0, -0.2), (0, 0.5)], 0.026, False), 0)], "Wheat"
    if k == "citrus":
        n = rng.choice([8, 9, 10])
        rind = clip(ell(0, 0, 0.5), ell(0, 0, 0.44), SUB)
        out = [(rind, 0)]
        for q in range(n):
            a = TAU * (q + 0.5) / n
            w = math.pi / n
            s = P([(0.06 * math.cos(a), 0.06 * math.sin(a))] + [(0.4 * math.cos(a - w + 2 * w * i / 20), 0.4 * math.sin(a - w + 2 * w * i / 20)) for i in range(21)])
            out.append((soft(grow(s, -0.014), 0.022), 1))
        if rng.random() < 0.5:
            out = [(clip(p, rect(-1, 0, 1, 1), AND), t) for p, t in out]
        return out, "Citrus Slice"
    if k == "cherry":
        a, b = ell(-0.23, 0.26, 0.21), ell(0.22, 0.31, 0.18)
        shine = clip(clip(ell(-0.23, 0.26, 0.15), ell(-0.23, 0.26, 0.115), SUB), rect(-1, -1, -0.24, 0.24), AND)
        arc = lambda a, b, c: [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in (i / 24 for i in range(25))]
        st = join(line(arc((-0.22, 0.07), (-0.16, -0.24), (0.13, -0.42)), 0.034), line(arc((0.21, 0.15), (0.26, -0.18), (0.13, -0.42)), 0.034))
        return [(clip(a, shine, SUB), 0), (b, 0), (clip(st, grow(join(a, b), 0.018), SUB), 1), (lens(-0.12, -0.42, 0.36, 0.16, 1.35), 1)], "Cherries"
    if k == "cone":
        cone = P([(-0.23, 0.05), (0.23, 0.05), (0, 0.5)])
        grid = join(*[line([(-0.4 + q * 0.13, -0.1), (0.05 + q * 0.13, 0.6)], 0.018, False) for q in range(-2, 5)], *[line([(0.4 - q * 0.13, -0.1), (-0.05 - q * 0.13, 0.6)], 0.018, False) for q in range(-2, 5)])
        s = [ell(-0.13, -0.09, 0.155), ell(0.13, -0.09, 0.155), ell(0, -0.29, 0.165)]
        lid = rect(-1, -1, 1, 0.025)
        return _gap([(clip(s[0], lid, AND), 1), (clip(s[1], lid, AND), 2), (s[2], 0)], 0.02) + [(clip(soft(cone, 0.015), grid, SUB), 0)], "Ice Cream"
    if k == "bottle":
        B = join(rect(-0.17, -0.02, 0.17, 0.5, 0.05), rect(-0.065, -0.5, 0.065, 0.1, 0.012), clip(ell(0, 0.03, 0.17), rect(-1, -1, 1, 0.1), AND))
        lab = rect(-0.17, 0.12, 0.17, 0.36)
        S = move(CUTS[rng.choice(["leaf", "flame", "spark", "heart"])](), 0, 0.24, 0.26)
        return [(clip(clip(B, grow(lab, 0.018), SUB), rect(-1, -0.4, 1, -0.378), SUB), 0), (clip(clip(lab, B, AND), S, SUB), 1)], "Bottle"
    if k == "pepper":
        c = [(-0.3 + 0.62 * t, -0.18 + 0.75 * t - 0.42 * t ** 3) for t in (i / 40 for i in range(41))]
        L, R_ = [], []
        for i, (x, y) in enumerate(c):
            t = i / 40
            dx, dy = (c[min(40, i + 1)][0] - c[max(0, i - 1)][0]), (c[min(40, i + 1)][1] - c[max(0, i - 1)][1])
            m = math.hypot(dx, dy)
            w = 0.165 * math.sin(math.pi * min(1, 0.32 + 0.68 * t)) ** 0.9 * (1 - t * 0.35) + 0.004
            L.append((x - dy / m * w, y + dx / m * w))
            R_.append((x + dy / m * w, y - dx / m * w))
        B = P(L + R_[::-1])
        shine = line([(p[0] + 0.05, p[1] - 0.06) for p in c[8:26]], 0.03)
        cap = clip(ell(-0.31, -0.22, 0.19), move(B, 0.055, 0.06), SUB)
        stem = line([(-0.36, -0.34), (-0.37, -0.45), (-0.3, -0.52)], 0.055)
        return [(clip(clip(B, shine, SUB), grow(cap, 0.02), SUB), 0), (join(cap, stem), 1)], "Chili Pepper"
    if k == "bowl":
        B = clip(ell(0, 0.02, 0.46, 0.4), rect(-1, 0.06, 1, 0.38), AND)
        st = [rect(-0.17, 0.4, 0.17, 0.45, 0.02)]
        ch = join(line([(0.05, 0.0), (0.42, -0.46)], 0.03), line([(0.16, 0.0), (0.5, -0.38)], 0.03))
        nd = join(*[clip(clip(ell(-0.2 + 0.0 * q, 0.02, 0.21 - 0.065 * q), ell(-0.2, 0.02, 0.175 - 0.065 * q), SUB), rect(-1, -1, 1, 0.02), AND) for q in range(3)])
        return [(join(B, *st), 0), (ch, 1), (nd, 2)], "Noodle Bowl"
    if k == "bean":
        def bean(x, y, r):
            b = ell(0, 0, 0.17, 0.25)
            cut = P([(0.05 * math.sin(i / 30 * TAU) - 0.013, -0.3 + 0.6 * i / 30) for i in range(31)] + [(0.05 * math.sin(i / 30 * TAU) + 0.013, -0.3 + 0.6 * i / 30) for i in range(30, -1, -1)])
            return move(turn(clip(b, cut, SUB), r), x, y)
        return [(bean(-0.17, 0.14, 0.45), 0), (bean(0.2, 0.17, -0.5), 1), (bean(0.02, -0.25, 0.15), 2)] if rng.random() < 0.5 else [(move(bean(0, 0, 0.5), 0, 0, 1.8), 0)], "Coffee Beans"
    O = join(ell(0, 0.06, 0.4, 0.36), ell(-0.2, -0.16, 0.22), ell(0.24, -0.06, 0.2))
    y_ = ell(-0.02, 0.0, 0.175)
    return [(clip(O, grow(y_, 0.024), SUB), 0), (clip(y_, clip(clip(ell(-0.02, 0, 0.125), ell(-0.02, 0, 0.092), SUB), rect(-1, -1, -0.03, -0.01), AND), SUB), 1)], "Fried Egg"


def care(rng):
    """Hearts, paws, teeth, helping hands."""
    k = rng.choice(["paw", "pulse", "heartleaf", "tooth", "hands", "loop", "pawheart"])                     # KEEP OUT: a plain cross (a protected emblem in red)
    if k in ("paw", "pawheart"):
        pad = join(ell(0, 0.21, 0.2, 0.16), ell(-0.12, 0.28, 0.1), ell(0.12, 0.28, 0.1))
        toes = [ell(-0.33, 0.0, 0.085, 0.115, rot=-0.45), ell(-0.125, -0.19, 0.095, 0.13, rot=-0.12), ell(0.125, -0.19, 0.095, 0.13, rot=0.12), ell(0.33, 0.0, 0.085, 0.115, rot=0.45)]
        if k == "paw":
            return [(pad, 0)] + [(t, 1 + q % 2) for q, t in enumerate(toes)], "Paw"
        H = _heart()
        return [(clip(H, move(join(pad, *toes), 0, -0.04, 0.6), SUB), 0)], "Paw Heart"
    if k == "pulse":
        H = _heart()
        ln = line([(-0.7, 0.0), (-0.2, 0.0), (-0.11, -0.17), (0.02, 0.19), (0.11, -0.06), (0.17, 0.0), (0.7, 0.0)], 0.05)
        out = clip(H, ln, SUB)
        up = P([(-1, -1), (1, -1), (1, 0.0), (0.17, 0.0), (0.11, -0.06), (0.02, 0.19), (-0.11, -0.17), (-0.2, 0.0), (-1, 0.0)])
        return [(clip(out, up, AND), 0), (clip(out, up, SUB), 1)], "Heartbeat"
    if k == "heartleaf":
        H = _heart()
        left = clip(H, rect(-1, -1, -0.014, 1), AND)
        right = clip(H, rect(0.014, -1, 1, 1), AND)
        veins = join(line([(0.03, 0.34), (0.36, -0.25)], 0.024), line([(0.13, 0.15), (0.14, -0.13)], 0.02), line([(0.19, 0.04), (0.4, 0.0)], 0.02))
        return [(left, 0), (clip(right, veins, SUB), 1)], "Heart And Leaf"
    if k == "tooth":
        T = join(ell(-0.16, -0.2, 0.22, 0.24), ell(0.16, -0.2, 0.22, 0.24), P([(-0.375, -0.18), (0.375, -0.18), (0.3, 0.12), (0.24, 0.44), (0.15, 0.46), (0.07, 0.17), (0, 0.1), (-0.07, 0.17), (-0.15, 0.46), (-0.24, 0.44), (-0.3, 0.12)]))
        T = soft(grow(grow(T, 0.03), -0.03), 0.035)
        return [(clip(T, move(_spark(0.15), 0.12, -0.17), SUB), 0)] if rng.random() < 0.5 else [(clip(clip(T, clip(ell(0.04, -0.6, 0.55), ell(0.04, -0.64, 0.55), SUB), SUB), rect(-9, -9, -8, -8), SUB), 0)], "Tooth"
    if k == "hands":
        palm = clip(clip(ell(0, 0.02, 0.46), ell(0, -0.1, 0.4), SUB), rect(0.02, -0.12, 1, 1), AND)
        inner = _heart(0.52, 0, -0.14) if rng.random() < 0.5 else move(clip(_flame(), _flame(0.4, 0.2), SUB), 0, -0.16, 0.55)
        return _mir([(palm, 0)]) + [(inner, 1)], "Caring Hands"
    H = _heart()
    ring = clip(H, grow(H, -0.1), SUB)
    cut = turn(rect(-0.03, -1, 0.03, 0.0), 0.0)
    a = clip(clip(ring, rect(-1, -1, 0, 1), AND), cut, SUB)
    b = clip(clip(ring, rect(0, -1, 1, 1), AND), cut, SUB)
    small = _heart(0.36, 0, 0.0)
    return [(a, 0), (b, 1), (small, 2)], "Double Heart"


NEW = {"people": people, "animals": animals, "arrows": arrows, "contour": contour, "facets": facets, "homes": homes, "tech": tech, "stars": stars, "food": food, "care": care}
ABOUT = {"people": ("Community", "People And Community Symbols", ["people", "community", "team", "together"]), "animals": ("Animal", "Geometric Animal Symbols", ["animal", "wildlife", "pet", "nature"]),
         "arrows": ("Arrow", "Arrow And Growth Symbols", ["arrow", "growth", "direction", "progress"]), "contour": ("Contour Line", "Contour Line Symbols", ["lines", "contour", "line art", "maze"]),
         "facets": ("Faceted", "Faceted Gem And Star Symbols", ["facets", "gem", "star", "low poly"]), "homes": ("Building", "Home And Building Symbols", ["home", "house", "real estate", "architecture"]),
         "tech": ("Technology", "Technology And Data Symbols", ["technology", "data", "network", "digital"]), "stars": ("Star", "Star And Sun Symbols", ["star", "sun", "sparkle", "bright"]),
         "food": ("Food", "Food And Drink Symbols", ["food", "restaurant", "cafe", "drink"]), "care": ("Care", "Care And Health Symbols", ["care", "heart", "health", "charity"])}
LABELS = {"people": "People and teams", "animals": "Geometric animals", "arrows": "Arrows and growth", "contour": "Contour line shapes", "facets": "Gems and faceted stars", "homes": "Homes, towers and keys",
          "tech": "Tech, data and sound", "stars": "Sparkles, suns and seals", "food": "Food and drink", "care": "Hearts, paws and care"}

