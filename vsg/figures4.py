"""Lucky things for St Patrick's Day, as solids for the square grain: clovers, a hat, a pot of gold, a horseshoe, a rainbow
and those who wear green."""
import math

from . import figures3
from .figures import Make, eye
from .figures2 import _love, rbox
from .wire import TAU, _egg, _net, _shift, _tilt, ball, curve, limb, ring, turn

LUCK = ("clover", "clover", "four", "four", "hat", "hat", "pot", "pot", "shoe", "coin", "mug", "rainbow", "rainbow", "sprite", "sprite", "alien", "boot")
BUSTS = ("sprite", "alien")


def _disc(r, d, n=60):
    """A thick coin, lying down."""
    P = [(0, 0.001), (0.05, r * 0.9), (0.14, r), (0.86, r), (0.95, r * 0.9), (1, 0.001)]
    return _net(lambda a, b: (curve(P, a) * math.cos(TAU * b), curve(P, a) * math.sin(TAU * b), d * (2 * a - 1) if 0.05 < a < 0.95 else math.copysign(d, a - 0.5)), 22, n, True, False)


def _leaf(m, a, r, s, y=0.0, c="green"):
    """A heart-shaped leaf that points to the middle, with a pale line on it."""
    def mat(u, t):
        k = math.sin(math.pi * u) ** 0.68 if 0 < u < 1 else 0
        return "lime" if 0.5 < k < 0.63 else c
    m.add(_love((r * math.sin(a), y, r * math.cos(a)), s, 0.3, turned=a), mat)


def clover(m, n=3, at=(0, 0, 0.25), s=0.62):
    L = [((a + 0.5) if n == 4 else a) * TAU / n for a in range(n)]
    N0 = len(m.N)
    for i, a in enumerate(L):
        _leaf(m, a, s * (1.0 if n == 3 else 0.98), s * (0.98 if n == 3 else 0.86), 0.02 * (i % 2))
    m.add(ball(0.16 * s / 0.6, (0, -0.12, 0), 14), "lime")
    m.add(limb([(0, 0.05, -0.05), (0.06, 0.05, -0.7 * s / 0.62), (0.28, 0.05, -1.25 * s / 0.62), (0.42, 0.05, -1.6 * s / 0.62)], [0.09, 0.085, 0.09, 0.12], 16), "green")
    m.N[N0:] = _shift(m.N[N0:], at)


def hat(m, at=(0, 0, 0), k=1.0, c="green", leaf=False):
    """A tall hat with a band and a buckle; at: the middle of its brim."""
    N0 = len(m.N)
    B = [(0, 0.02), (0.06, 1.16), (0.2, 1.24), (0.5, 1.26), (0.8, 1.22), (0.94, 0.8), (1, 0.7)]
    m.add(_net(lambda a, b: (curve(B, a) * math.cos(TAU * b), 0.92 * curve(B, a) * math.sin(TAU * b), -0.06 + 0.12 * a + 0.12 * (math.cos(TAU * b) ** 2) * curve(B, a) ** 3 / 2), 24, 90, True, False), c)
    C = [(0, 0.74), (0.3, 0.72), (0.8, 0.84), (0.9, 0.86), (0.94, 0.8), (1, 0.02)]
    m.add(_net(lambda a, b: (curve(C, a) * math.cos(TAU * b), 0.92 * curve(C, a) * math.sin(TAU * b), 0.02 + 1.12 * min(1, a / 0.9)), 50, 90, True, False), lambda u, b: "black" if 0.05 < u < 0.27 else c)
    m.add([([[(x, y - 0.71, z + 0.2) for x, y, z in row] for row in R], w, s) for R, w, s in limb([(-0.2, 0, -0.13), (0.2, 0, -0.13), (0.2, 0, 0.17), (-0.2, 0, 0.17), (-0.2, 0, -0.13)], [0.052] * 5, 12)], "yellow")
    if leaf:
        n1 = len(m.N)
        for i in range(3):
            _leaf(m, i * TAU / 3, 0.17, 0.16, 0, "lime")
        m.N[n1:] = _shift(m.N[n1:], (0.5, -0.62, 0.42))
    m.N[N0:] = [([[(at[0] + p[0] * k, at[1] + p[1] * k, at[2] + p[2] * k) for p in row] for row in R], w, s) for R, w, s in m.N[N0:]]


def pot(m, rng, at=(0, 0, 0), k=1.0):
    v = rng.uniform
    N0 = len(m.N)
    P = [(0, 0.3), (0.06, 0.55), (0.25, 0.98), (0.45, 1.1), (0.68, 1.0), (0.84, 0.8), (0.92, 0.84), (1, 0.86)]
    m.add(_net(lambda a, b: (curve(P, a) * math.cos(TAU * b), curve(P, a) * math.sin(TAU * b), -0.85 + 1.4 * a), 50, 90, True, False), "void")
    m.add(_shift(ring(0.88, 0.1, 70, 14), (0, 0, 0.56)), "void")
    for i in range(3):
        a = i * TAU / 3 + 0.5
        m.add(limb([(0.6 * math.cos(a), 0.6 * math.sin(a), -0.7), (0.72 * math.cos(a), 0.72 * math.sin(a), -1.05)], [0.13, 0.11], 12), "void")
    for s in (-1, 1):
        m.add(_shift(_tilt(ring(0.2, 0.05, 40, 10), math.pi / 2, 0), (s * 1.12, 0, 0.18)), "void")
    for i in range(46):                                                       # the gold, heaped up
        r = 0.74 * math.sqrt((i + 0.5) / 46)
        a = i * 2.39996
        z = 0.58 + 0.5 * (1 - (r / 0.8) ** 2) + v(-0.03, 0.05)
        m.add(_shift(_tilt(_disc(0.2, 0.035, 22), v(-0.7, 0.7), v(-0.7, 0.7)), (r * math.cos(a), r * math.sin(a), z)), "yellow" if i % 4 else "orange")
    m.N[N0:] = [([[(at[0] + p[0] * k, at[1] + p[1] * k, at[2] + p[2] * k) for p in row] for row in R], w, s) for R, w, s in m.N[N0:]]


def bow(m, R=1.3, w=0.085, at=(0, 0, 0), clouds=True):
    """A rainbow."""
    N0 = len(m.N)
    for i, c in enumerate(("red", "orange", "yellow", "lime", "blue", "purple")):
        r = R - i * w * 1.86
        m.add(limb([(r * math.cos(t), 0.0, r * math.sin(t)) for t in [math.pi * q / 40 for q in range(41)]], [w] * 41, 14), c)
    if clouds:
        for s in (-1, 1):
            x = s * (R - 2.5 * w * 1.86)
            for dx, dy, dz, r in ((-0.3, 0, 0, 0.26), (0, -0.08, 0.1, 0.34), (0.32, 0, 0.0, 0.27), (-0.08, -0.16, -0.1, 0.26), (0.18, -0.16, -0.1, 0.24)):
                m.add(ball(r, (x + dx, dy, dz - 0.04), 22), "white")
    m.N[N0:] = _shift(m.N[N0:], at)


def luck(kind, rng):
    v, ch = rng.uniform, rng.choice
    m = Make(0.012)
    view = turn(v(-0.4, 0.4), v(0.05, 0.24), v(-0.12, 0.12))
    if kind in ("clover", "four"):
        n = 3 if kind == "clover" else 4
        clover(m, n)
        if rng.random() < 0.45:                                               # it has a face, arms and boots
            pie = v(0.3, 0.9)
            m.add(_egg(0.4, (0, -0.06, 0.26), (1, 0.7, 1.05), (0, 0), 30), "green")
            for s in (-1, 1):
                m.add(*eye(0.2, (s * 0.22, -0.3, 0.42), (0.05 * s, -1, 0.02), (0.85, 0.7, 1.4), pie=pie, size=0.27))
            m.add(limb([(-0.2, -0.32, 0.12), (-0.1, -0.34, 0.03), (0, -0.35, 0.0), (0.1, -0.34, 0.03), (0.2, -0.32, 0.12)], [0.03, 0.036, 0.04, 0.036, 0.03], 10), "black")
    elif kind == "hat":
        hat(m, (0, 0, -0.5), 1.0, ch(["green", "green", "lime"]), True)
        view = turn(v(-0.4, 0.4), v(0.12, 0.3), v(-0.2, 0.2))
    elif kind == "pot":
        pot(m, rng)
        view = turn(v(-0.3, 0.3), v(0.2, 0.36))
    elif kind == "shoe":
        c = ch(["yellow", "yellow", "steel"])
        P = [(0.62 * math.cos(t) * (1 + 0.12 * math.sin(t)), 0, -0.1 + 0.82 * math.sin(t)) for t in [-0.32 * math.pi + math.pi * (1.64) * q / 60 for q in range(61)]]
        P = [(x, y, -z) for x, y, z in P]
        N = limb(P, [0.17] * 61, 18)
        m.add([([[(p[0], p[1] * 0.8, p[2]) for p in row] for row in R], w, s) for R, w, s in N], c)
        for q in (8, 15, 22, 38, 45, 52):
            x, _y, z = P[q]
            m.add(_egg(0.062, (x, -0.125, z), (1, 0.5, 1), (0, 0), 12), "void")
        n1 = len(m.N)
        for i in range(3):
            _leaf(m, i * TAU / 3, 0.2, 0.19, 0)
        m.add(limb([(0, 0.02, 0), (0.06, 0.02, -0.26), (0.14, 0.02, -0.42)], [0.035, 0.035, 0.045], 10), "green")
        m.N[n1:] = _shift(m.N[n1:], (0, -0.02, 0.1))
        view = turn(v(-0.35, 0.35), v(0.02, 0.16), v(-0.25, 0.25))
    elif kind == "coin":
        for q in range(ch([1, 3, 3])):
            x, z, y = ((0, 0, 0), (-0.75, -0.7, 0.5), (0.8, -0.62, 0.4))[q]
            k = (1.0, 0.72, 0.66)[q]
            a = (0.0, 0.3, -0.35)[q]
            n1 = len(m.N)
            m.add(_tilt(_disc(1.0, 0.11, 80), math.pi / 2, 0), "yellow")
            m.add(_shift(_tilt(ring(0.86, 0.05, 80, 10), math.pi / 2, 0), (0, -0.11, 0)), "orange")
            for i in range(3):
                _leaf(m, i * TAU / 3, 0.33, 0.31, -0.1)
            m.add(limb([(0, -0.12, 0), (0.08, -0.12, -0.4), (0.18, -0.12, -0.6)], [0.045, 0.045, 0.055], 10), "green")
            c, s = math.cos(a), math.sin(a)
            m.N[n1:] = [([[(x + k * (p[0] * c - p[1] * s), y + k * (p[0] * s + p[1] * c), z + k * p[2]) for p in row] for row in R], w, s_) for R, w, s_ in m.N[n1:]]
    elif kind == "mug":
        c = ch(["lime", "green", "yellow"])
        P = [(0, 0.02), (0.03, 0.6), (0.08, 0.66), (0.92, 0.66), (0.97, 0.64), (1, 0.02)]
        m.add(_net(lambda a, b: (curve(P, a) * math.cos(TAU * b), curve(P, a) * math.sin(TAU * b), -0.95 + 1.6 * a), 40, 100, True, False), lambda u, b: "steel" if u < 0.13 else ("white" if (b * 10) % 1 < 0.12 else c))
        m.add([([[(0.98 + (0.36 + 0.085 * math.cos(q)) * math.cos(t) * 0.8 - 0.3, 0.085 * math.sin(q), -0.15 + (0.44 + 0.085 * math.cos(q)) * math.sin(t)) for q in [z * TAU / 12 for z in range(12)]] for t in [-1.75 + 3.5 * z / 30 for z in range(31)]], True, False)], "steel")
        for i in range(22):
            a = i * 2.39996
            r = 0.56 * math.sqrt((i + 0.5) / 22)
            m.add(ball(v(0.19, 0.27), (r * math.cos(a), r * math.sin(a), 0.66 + 0.24 * (1 - (r / 0.6) ** 2)), 16), "white")
        m.add(limb([(-0.34, -0.56, 0.62), (-0.35, -0.68, 0.4), (-0.34, -0.69, 0.16)], [0.13, 0.11, 0.12], 14), "white")
        n1 = len(m.N)
        for i in range(3):
            _leaf(m, i * TAU / 3, 0.2, 0.19, 0, "green" if c != "green" else "lime")
        m.N[n1:] = _shift(m.N[n1:], (0.1, -0.68, -0.25))
        view = turn(v(-0.3, 0.3), v(0.1, 0.26), v(-0.1, 0.1))
    elif kind == "rainbow":
        if ch([0, 1]):
            bow(m, 1.5, 0.095, (0, 0.1, -0.3), False)
            pot(m, rng, (1.12, -0.1, -0.3), 0.52)
            for dx, dz, r in ((-0.3, 0, 0.28), (0, 0.12, 0.36), (0.34, 0.0, 0.28), (-0.1, -0.12, 0.28), (0.2, -0.12, 0.26)):
                m.add(ball(r, (-1.08 + dx, 0, -0.32 + dz), 22), "white")
        else:
            bow(m, 1.45, 0.1, (0, 0, -0.4))
        view = turn(v(-0.22, 0.22), v(0.04, 0.16))
    elif kind == "sprite":                                                    # a small shoemaker of the old tales, in his best
        sk = ch(["peach", "cream", "brown", "peach"])
        hair = ch(["orange", "orange", "red"])
        m.add(_egg(0.72, (0, 0, 0.05), (0.95, 0.88, 1.05), (0, 0), 44), sk)
        for s in (-1, 1):
            m.add(*eye(0.155, (s * 0.26, -0.56, 0.2), (0.05 * s, -1, 0.02), (0.9, 0.7, 1.25), iris=ch(["green", "blue"]), size=0.3))
            m.add(limb([(s * 0.12, -0.66, 0.43), (s * 0.28, -0.66, 0.5), (s * 0.43, -0.58, 0.44)], [0.05, 0.065, 0.045], 10), hair)
            m.add(_egg(0.16, (s * 0.72, 0.02, 0.08), (0.6, 0.8, 1.3), (0, 0), 14), sk)
            m.add(_egg(0.13, (s * 0.4, -0.54, -0.08), (1.1, 0.6, 0.8), (0, 0), 12), "pink")
        m.add(_egg(0.13, (0, -0.72, 0.05), (1.1, 1, 0.95), (0, 0), 16), "pink" if sk != "brown" else "brown")
        for i in range(34):                                                   # the beard: puffs along the jaw, down to a point
            a = math.pi * (1.02 + 0.96 * ((i % 12) / 11))
            row = i // 12
            r = 0.68 - 0.13 * row
            m.add(ball(0.19 - 0.012 * row, (r * math.cos(a), -0.12 - 0.3 * abs(math.sin(a)) - 0.05 * row, -0.02 - 0.66 * abs(math.sin(a)) ** 0.8 - 0.14 * row), 13), hair)
        for s in (-1, 1):
            m.add(limb([(0, -0.7, -0.12), (s * 0.18, -0.7, -0.16), (s * 0.36, -0.6, -0.1)], [0.075, 0.08, 0.035], 12), hair)
        m.add(limb([(-0.1, -0.68, -0.29), (0, -0.7, -0.32), (0.1, -0.68, -0.29)], [0.028, 0.034, 0.028], 8), "red")
        hat(m, (0, 0.02, 0.62), 0.78, "green", True)
        S = [(0, 0.98), (0.4, 0.92), (0.8, 0.72), (1.0, 0.3)]
        m.add(_net(lambda a, b: (curve(S, a) * math.cos(TAU * b), 0.08 + 0.62 * curve(S, a) * math.sin(TAU * b), -1.95 + 1.3 * a), 40, 90, True, False), lambda u, b: "lime" if abs(b - 0.75) < 0.012 else "white" if u > 0.72 and abs(b - 0.75) < 0.1 else "green")
        for s in (-1, 1):
            m.add(limb([(s * 0.72, 0.05, -0.95), (s * 0.98, 0.0, -1.4), (s * 0.94, -0.05, -1.95)], [0.24, 0.2, 0.18], 18), "green")
        for q in range(2):
            m.add(ball(0.07, (0.1, -0.52 - 0.05 * q, -1.3 - 0.35 * q), 12), "yellow")
        m.add(_egg(0.17, (-0.17, -0.5, -0.86), (1.2, 0.6, 0.8), (0, 0.3), 14), "yellow").add(_egg(0.17, (0.17, -0.5, -0.86), (1.2, 0.6, 0.8), (0, -0.3), 14), "yellow").add(ball(0.08, (0, -0.58, -0.86), 12), "orange")
        view = turn(v(-0.28, 0.28), v(0.02, 0.14))
    elif kind == "alien":                                                     # somebody who is always in green
        m.shape = figures3.features(rng, True)
        sk = ch(["lime", "acid", "lime"])
        figures3.visitor(m, (0, 0, 0), 1.0, sk, 0.0, ch(["smile", "o", "flat"]))
        hat(m, (0, 0, 0.72), 0.98, "green", True)

        def cloth(a, b):
            d = abs(b - 0.75)
            return "orange" if a > 0.5 and d < 0.02 else "white" if a > 0.42 and d < 0.1 * (a - 0.42) / 0.45 else "green"
        figures3._body(m, sk, cloth)
        for s in (-1, 1):
            figures3._low(m, s, "green")
        view = turn(v(-0.26, 0.26), v(0.0, 0.12))
    else:                                                                     # a boot with a buckle, out of which clovers grow
        m.add(limb([(0.3, 0, 0.75), (0.3, 0, 0.1), (0.28, 0, -0.55)], [0.44, 0.4, 0.42], 30), "green")
        m.add(limb([(0.3, 0, -0.62), (-0.2, 0, -0.68), (-0.75, 0, -0.66), (-1.0, 0, -0.42)], [0.38, 0.36, 0.26, 0.12], 26), "green")
        m.add(ball(0.12, (-1.04, 0, -0.28), 14), "yellow")
        m.add(_shift(ring(0.44, 0.1, 50, 12), (0.3, 0, 0.78)), "lime")
        m.add(rbox(0.36, 0, -1.02, 0.34, 0.32, 0.12, 0.1, 0.2), "brown").add(rbox(-0.4, 0, -1.04, 0.5, 0.3, 0.06, 0.2, 0.3), "brown")
        m.add([([[(x - 0.12, y - 0.42, z - 0.42) for x, y, z in row] for row in R], w, s) for R, w, s in limb([(-0.17, 0, -0.12), (0.17, 0, -0.12), (0.17, 0, 0.14), (-0.17, 0, 0.14), (-0.17, 0, -0.12)], [0.05] * 5, 12)], "yellow")
        for x, z, s, y in ((0.08, 1.5, 0.3, 0.0), (0.62, 1.66, 0.26, 0.1)):
            n1 = len(m.N)
            for i in range(3):
                _leaf(m, i * TAU / 3, s * 1.02, s * 0.98, 0)
            m.add(limb([(0, 0.02, 0), (0.0, 0.05, -0.8)], [0.045, 0.05], 10), "green")
            m.N[n1:] = _shift(m.N[n1:], (x, y, z))
        view = turn(v(-0.3, 0.3), v(0.05, 0.2))
    return m.done(view)
