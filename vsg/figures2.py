"""More figures of many colours: Valentine's Day, and robots, aliens and skulls."""
import math

from . import wire
from .figures import Make, _leaf, beast, clown, eye
from .wire import TAU, _egg, _net, _shift, _spin, _tilt, ball, curve, limb, ring, turn

HX = lambda t: math.sin(t) ** 3
HZ = lambda t: (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 + 0.12


def _love(at=(0, 0, 0), s=1.0, deep=0.45, p=0.68, nu=44, nv=110, turned=0.0):
    """A blown-up heart, standing up, its face towards us. turned: leaning to a side."""
    c, d = math.cos(turned), math.sin(turned)

    def f(u, t):
        k = math.sin(math.pi * u) ** p if 0 < u < 1 else 0.0
        x, z = s * HX(TAU * t) * k, s * HZ(TAU * t) * k
        return at[0] + x * c + z * d, at[1] - s * deep * math.cos(math.pi * u), at[2] - x * d + z * c
    return _net(f, nu, nv)


def _facing(nets, a):
    """Turned about the upright axis."""
    c, s = math.cos(a), math.sin(a)
    return [([[(p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]) for p in row] for row in R], w, k) for R, w, k in nets]


def rbox(x, y, z, w, d, h, e=0.35, bev=0.12):
    """A box with rounded edges: centre, half sizes across and deep, half height. Its front is where v = 0.75."""
    S = lambda q: math.copysign(abs(q) ** e, q)
    b = bev * min(w, d, h)
    prof = [(0.002, -h)] + [(1 - b / min(w, d) * (1 - math.sin(a * math.pi / 12)), -h + b * (1 - math.cos(a * math.pi / 12))) for a in range(0, 7)]
    prof += [(q, -r) for q, r in prof[::-1]]
    return [([[(x + w * q * S(math.cos(TAU * j / 80)), y + d * q * S(math.sin(TAU * j / 80)), z + r) for j in range(80)] for q, r in prof], True, False)]


LET = {"L": "10000 10000 10000 10000 10000 10000 11111", "O": "01110 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 01010 01010 00100", "E": "11111 10000 10000 11110 10000 10000 11111", "X": "10001 10001 01010 00100 01010 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
       "M": "10001 11011 10101 10101 10001 10001 10001", "I": "111 010 010 010 010 010 111", "N": "10001 11001 11001 10101 10011 10011 10001", "H": "10001 10001 10001 11111 10001 10001 10001", "U": "10001 10001 10001 10001 10001 10001 01110", "G": "01110 10001 10000 10111 10001 10001 01110",
       "C": "01110 10001 10000 10000 10000 10001 01110", "T": "11111 00100 00100 00100 00100 00100 00100", "Y": "10001 10001 01010 00100 00100 00100 00100", "S": "01111 10000 10000 01110 00001 00001 11110", "K": "10001 10010 10100 11000 10100 10010 10001"}


def _written(lines, size):
    """A test for letters: is the point (x, z), from the middle, inside one?"""
    G = set()
    y = 0
    for t in lines:
        x = 0
        L = []
        for c in t:
            rows = LET[c].split()
            L += [(x + i, y + j) for j, r in enumerate(rows) for i, q in enumerate(r) if q == "1"]
            x += len(rows[0]) + 1
        G |= {(i - (x - 1) / 2, j) for i, j in L}
        y += 9
    h = y - 2
    return lambda x, z: any((math.floor(x / size) + o, math.floor(-z / size + h / 2)) in G for o in (0, 0.5))


# ---------------------------------------------------------------- Valentine's Day
LOVES = ("heart", "melt", "arrow", "rose", "candy", "bear", "pet", "clown", "hand", "letter", "box", "ring", "balloons", "lips", "potion")


def love(kind, rng):
    v, ch = rng.uniform, rng.choice
    m = Make(0.012)
    view = turn(v(-0.5, 0.5), v(0.05, 0.28), v(-0.16, 0.16))
    c1 = ch(["red", "red", "pink", "purple"])
    c2 = ch([c for c in ("pink", "cream", "red", "white") if c != c1])
    if kind == "heart":                                                       # a heart with a face, arms and boots
        st = ch(["plain", "stripes", "dots", "plain"])
        m.add(_love(), lambda u, t: c1 if st == "plain" else (c2 if int(HX(TAU * t) * math.sin(math.pi * u) ** 0.68 * 5 + 10) % 2 else c1) if st == "stripes" else (c2 if math.hypot((HX(TAU * t) * math.sin(math.pi * u) * 4) % 1 - 0.5, (HZ(TAU * t) * math.sin(math.pi * u) * 4) % 1 - 0.5) < 0.24 else c1))
        a = v(0.3, 0.9)
        for s in (-1, 1):
            m.add(*eye(0.2, (s * 0.25, -0.42, 0.24), (0.05 * s, -1, 0.02), (0.85, 0.7, 1.4), pie=a, size=0.27))
            m.add(_egg(0.11, (s * 0.55, -0.36, -0.02), (1.2, 0.5, 0.8), (0, 0), 12), "pink" if c1 != "pink" else "red")
        m.add(limb([(-0.24, -0.47, -0.14), (-0.12, -0.5, -0.24), (0, -0.5, -0.27), (0.12, -0.5, -0.24), (0.24, -0.47, -0.14)], [0.03, 0.04, 0.042, 0.04, 0.03], 10), "black")
        up = ch([0, 1])
        for s in (-1, 1):
            z = 0.55 if (s > 0) == bool(up) else -0.45
            m.add(limb([(s * 0.85, 0, 0.1), (s * 1.2, -0.12, 0.02 + z * 0.25), (s * 1.38, -0.2, 0.1 + z)], [0.065, 0.06, 0.065], 12), "black").add(ball(0.17, (s * 1.4, -0.22, 0.16 + z * 1.1), 14), "white")
            m.add(limb([(s * 0.24, 0, -0.62), (s * 0.3, 0, -1.05), (s * 0.32, 0, -1.3)], [0.065, 0.06, 0.065], 12), "black").add(_egg(0.2, (s * 0.36, -0.12, -1.36), (1, 1.45, 0.65), (0, 0), 14), "yellow")
    elif kind == "melt":
        m.add(_love(), c1)
        for i in range(17):
            t = 0.27 + 0.46 * (i + 0.5) / 17
            x, z = HX(TAU * t) * 0.9, HZ(TAU * t) * 0.93
            L, r = v(0.15, 0.6) * (1.2 - abs(x) * 0.4), v(0.05, 0.095)
            m.add(limb([(x, v(-0.2, 0.05), z + 0.12), (x, -0.08, z - L * 0.5), (x, -0.08, z - L)], [r * 1.6, r * 0.85, r * 1.05], 12), c1)
        for i in range(8):                                                    # runs down the front too
            x, z = v(-0.6, 0.6), v(0.05, 0.45)
            y = -0.45 * math.sqrt(max(0.05, 1 - (x / 1.02) ** 2 - ((z - 0.1) / 1.0) ** 2))
            m.add(limb([(x, y + 0.03, z), (x * 0.97, y - 0.03, z - 0.2), (x * 0.95, y - 0.01, z - v(0.3, 0.45))], [0.07, 0.05, 0.065], 12), c1)
        m.add(_net(lambda a, b: ((0.95 + 0.14 * math.sin(3 * TAU * b) + 0.08 * math.sin(5 * TAU * b + 1)) * a * math.cos(TAU * b), (0.7 + 0.1 * math.sin(4 * TAU * b)) * a * math.sin(TAU * b), -1.42 + 0.14 * (1 - a ** 4)), 20, 120, True, False), c1)
    elif kind == "arrow":
        m.add(_love(), c1)
        P, Q = (-1.45, 0.55, -0.72), (1.35, -0.62, 0.7)
        D = [b - a for a, b in zip(P, Q)]
        m.add(limb([P, Q], [0.055, 0.055], 12), "wafer")
        L = math.hypot(*D)
        d = [q / L for q in D]
        sd = (-d[2] / math.hypot(d[0], d[2]), 0, d[0] / math.hypot(d[0], d[2]))
        m.add(_net(lambda a, b: tuple(Q[k] + d[k] * 0.45 * a + (sd[k] * math.cos(TAU * b) * 0.24 + (0.1 if k == 1 else 0) * math.sin(TAU * b)) * (1 - a) for k in range(3)), 12, 30), "yellow")
        for i in range(5):
            for s in (-1, 1):
                a = [P[k] + d[k] * 0.11 * i for k in range(3)]
                m.add(limb([tuple(a), tuple(a[k] + sd[k] * s * 0.27 - d[k] * 0.16 for k in range(3))], [0.055, 0.05], 10), c2 if i % 2 else "white")
        for x, z, s in ((0.95, 0.85, 0.16), (-1.0, 0.75, 0.13), (1.15, -0.35, 0.12)):
            m.add(_love((x, -0.2, z), s, nu=14, nv=40), c2)
        view = turn(v(-0.35, 0.15), v(0.05, 0.22), v(-0.1, 0.1))
    elif kind == "rose":
        n = 17
        for i in range(n):                                                    # petals wound round each other, wider and lower outwards
            a, q = i * 2.39996, i / (n - 1)
            r, h = 0.13 + 0.5 * q ** 0.9, 0.95 - 0.36 * q
            w = 1.25 - 0.35 * q

            def f(A, B, a=a, r=r, h=h, w=w, q=q):
                b = (B - 0.5) * 2
                e = 1 - 0.32 * abs(b) ** 3
                z = -0.42 + h * A * e
                R = r * (0.35 + 0.65 * A ** 0.6) + 0.26 * q * max(0, A - 0.6) ** 1.6 * 3 * e
                return R * math.cos(a + b * w), R * math.sin(a + b * w), z + 0.45 - 0.14 * q * max(0, A - 0.75) * 4
            m.add(_net(f, 22, 40, False, False), c1)
        for i in range(5):
            a = i * TAU / 5
            m.add(_leaf((0.1 * math.cos(a), 0.1 * math.sin(a), 0.03), (0.62 * math.cos(a), 0.62 * math.sin(a), -0.16), 0.12, 0.1), "green")
        S = [(0, 0, 0.05), (0.05, 0, -0.55), (-0.04, 0, -1.15), (0.06, 0, -1.7)]
        m.add(limb(S, [0.1, 0.065, 0.06, 0.065], 14), "green")
        m.add(_leaf((0.02, 0, -0.75), (0.85, -0.3, -0.42), 0.24, 0.16), "green").add(_leaf((-0.02, 0, -1.1), (-0.8, -0.3, -0.8), 0.22, 0.16), "green")
        for x, z, s in ((0.06, -0.4, 1), (-0.03, -0.95, -1), (0.0, -1.4, 1)):
            m.add(limb([(x, 0, z), (x + 0.14 * s, 0, z + 0.05)], [0.045, 0.012], 8), "green")
        view = turn(v(-0.5, 0.5), v(0.3, 0.5), v(-0.3, 0.3))
    elif kind == "candy":                                                     # sweets with a word on them
        W_ = [["LOVE"], ["XOXO"], ["BE", "MINE"], ["HUG", "ME"], ["CUTE"], ["YES"], ["KISS", "ME"], ["I", "LOVE", "U"]]
        cs = rng.sample(["pink", "yellow", "mint", "purple", "orange", "cream", "blue"], 3)
        for (x, y, z, s, t), c in zip(((-0.55, 0.0, 0.35, 0.88, -0.22), (0.62, -0.25, 0.15, 0.82, 0.2), (-0.02, -0.7, -0.75, 0.86, 0.05)), cs):
            w = ch(W_)
            inside = _written(w, 0.052 if len(w) == 1 else 0.05)
            R_ = lambda u: 0.9 * u / 0.6 if u < 0.6 else 0.9 + 0.1 * math.sin((u - 0.6) / 0.4 * math.pi)       # a flat face with a round edge

            def f(u, q, x=x, y=y, z=z, s=s, t=t):
                a, b = s * HX(TAU * q) * R_(u), s * HZ(TAU * q) * R_(u)
                d = s * 0.2 * (1 if u < 0.6 else math.cos((u - 0.6) / 0.4 * math.pi))
                return x + a * math.cos(t) + b * math.sin(t), y - d, z - a * math.sin(t) + b * math.cos(t)
            m.add(_net(f, 90, 220), lambda u, q, i_=inside, c=c: ("white" if c in ("purple", "blue") else "red") if u < 0.58 and i_(HX(TAU * q) * R_(u), HZ(TAU * q) * R_(u) - 0.14) else c)
        view = turn(v(-0.3, 0.3), v(0.08, 0.25))
    elif kind == "bear":
        c = ch(["brown", "cream", "wafer", "pink", "white"])
        l_ = "cream" if c != "cream" else "white"
        m.add(_egg(0.62, (0, 0.1, -0.42), (1, 0.9, 1.05), (0, 0), 30), c)
        m.add(_egg(0.56, (0, -0.08, 0.5), (1.12, 0.95, 0.98), (0, 0), 32), c)
        for s in (-1, 1):
            m.add(_egg(0.22, (s * 0.45, -0.02, 0.95), (1, 0.6, 1), (0, 0), 16), c).add(_egg(0.13, (s * 0.45, -0.13, 0.95), (1, 0.5, 1), (0, 0), 12), l_)
            m.add(limb([(s * 0.5, -0.05, -0.05), (s * 0.68, -0.45, -0.22), (s * 0.42, -0.86, -0.2)], [0.2, 0.17, 0.19], 18), c)
            m.add(limb([(s * 0.34, 0, -0.85), (s * 0.5, -0.45, -0.98), (s * 0.55, -0.68, -0.96)], [0.26, 0.24, 0.24], 18), c)
            m.add(_egg(0.19, (s * 0.57, -0.86, -0.95), (0.95, 0.35, 1.0), (0, 0), 14), l_)
            m.add(ball(0.075, (s * 0.2, -0.56, 0.62), 12), "black").add(ball(0.025, (s * 0.2 - 0.025, -0.63, 0.65), 6), "white")
        m.add(_egg(0.24, (0, -0.55, 0.38), (1.15, 0.85, 0.85), (0, 0), 18), l_).add(_egg(0.085, (0, -0.76, 0.46), (1.3, 0.8, 0.9), (0, 0), 12), "black")
        m.add(limb([(-0.1, -0.74, 0.29), (0, -0.77, 0.34), (0.1, -0.74, 0.29)], [0.018, 0.02, 0.018], 8), "black")
        m.add(_love((0, -0.92, -0.26), 0.46, 0.4), "red" if c != "pink" else "purple")
        for s in (-1, 1):                                                     # a bow at the neck
            m.add(_egg(0.17, (s * 0.2, -0.42, 0.08), (1.1, 0.5, 0.75), (0, 0.4 * s), 12), c1)
        view = turn(v(0.05, 0.4) * ch([-1, 1]), v(0.05, 0.25))
    elif kind == "pet":
        k = ch(["frog", "cat", "rabbit", "duck"])
        N, view = beast(k, rng)
        m.N, m.M, m.melt = list(N), list(N.mats), N.melt
        at = {"frog": (0, -1.02, -0.3), "cat": (0, -0.95, -0.45), "rabbit": (0, -0.92, -0.42), "duck": (0, -1.12, -0.2)}[k]
        m.add(_love(at, 0.46, 0.38), "red")
        if k == "duck":
            view = turn(v(0.35, 0.6) * ch([-1, 1]), v(0.12, 0.3))
        for _ in range(3):
            m.add(_love((v(0.7, 1.0) * ch([-1, 1]), -0.2, v(0.8, 1.35)), v(0.1, 0.17), nu=14, nv=40), "pink")
    elif kind == "clown":                                                     # his nose is a heart
        N, view = clown(ch(["cone", "afro", "puffs", "retro", "top"]), rng)
        m.N, m.M, m.melt = list(N), list(N.mats), N.melt
        at = (0.8, 0, 0.545 * 2.15 - 1.2)
        i = next(q for q, (R, w, s) in enumerate(m.N) if m.M[q] == "red" and len(R) == 21 and abs(R[0][0][0] - 0.74) < 0.01)
        m.N[i] = [([[(p[1] * -1, p[0], p[2]) for p in row] for row in R], w, s) for R, w, s in _love((0, 0, 0), 0.27, 0.5, 0.7, 26, 70)][0]
        m.N[i] = _shift([m.N[i]], at)[0]
        for y, z, s in ((-1.05, 0.95, 0.16), (1.1, 0.8, 0.14), (0.95, 1.4, 0.12), (-0.9, 1.5, 0.11)):
            m.add(_shift([([[(-p[1], p[0], p[2]) for p in row] for row in R], w, q) for R, w, q in _love((0, 0, 0), s, nu=14, nv=40)], (0.2, y, z)), "red")
    elif kind == "hand":
        N, view = wire.hand("hold", rng, thing="heart")
        m.N, m.M, m.melt = list(N), list(N.mats), N.melt
        m.M = ["red" if q == "thing" else q for q in m.M]
    elif kind == "letter":
        c = ch(["pink", "cream", "white", "red", "purple"])
        s_ = "red" if c != "red" else "cream"

        def paper(u, b, w=1.15, h=0.78):
            x, z = (b - 0.5) * 2, (u - 0.5) * 2
            if abs(z - (-0.12 + 1.1 * abs(x))) < 0.03 or (abs(z - (-1 + 0.93 * (1 - abs(x)))) < 0.025 and z < 0.9 * abs(x)):
                return "black" if c == "red" else "red"
            return c
        m.add(_net(lambda a, b: ((b - 0.5) * 2.3, -0.14 - 0.06 * math.sin(math.pi * a) * math.sin(math.pi * b), (a - 0.5) * 1.56), 50, 70, False, False), paper)
        m.add(rbox(0, 0, 0, 1.15, 0.14, 0.78, 0.12, 0.25), c)
        m.add(_love((0, -0.24, -0.04), 0.3, 0.42), s_)
        for x, z, s in ((-0.7, 1.05, 0.17), (0.1, 1.3, 0.22), (0.85, 1.05, 0.15), (1.35, 0.55, 0.11), (-1.35, 0.5, 0.12)):
            m.add(_love((x, -0.1, z), s, nu=16, nv=46, turned=v(-0.3, 0.3)), ch(["red", "pink"]))
        view = turn(v(-0.45, 0.45), v(0.02, 0.2), v(-0.2, 0.2))
    elif kind == "box":                                                       # chocolates
        def wall(s, z0, z1, c):
            m.add(_net(lambda a, b: (s * HX(TAU * b), -s * HZ(TAU * b), z0 + (z1 - z0) * a), 6, 140, True, False), c)
        flat = lambda s, z, c: m.add(_net(lambda a, b: (s * a * HX(TAU * b), -s * a * HZ(TAU * b) + 0.0, z), 30, 140, True, False), c)
        wall(1.3, -0.2, 0.16, "red"), flat(1.3, -0.2, "red"), flat(1.24, -0.06, "pink")
        m.add(_net(lambda a, b: ((1.27 + 0.045 * math.cos(TAU * a)) * HX(TAU * b), -(1.27 + 0.045 * math.cos(TAU * a)) * HZ(TAU * b), 0.16 + 0.045 * math.sin(TAU * a)), 10, 140, False), "yellow")
        S = [(-0.62, -0.62), (0.62, -0.62), (-0.92, -0.2), (-0.33, -0.28), (0.33, -0.28), (0.92, -0.2), (-0.62, 0.22), (0.0, 0.14), (0.62, 0.22), (-0.3, 0.6), (0.3, 0.6), (0, 0.98)]
        for i, (x, y) in enumerate(S):
            c = ch(["brown", "brown", "brown", "cream", "pink"])
            k = i % 4
            if k == 0:
                m.add(_egg(0.25, (x, y, 0.06), (1, 1, 0.85), (0, 0), 18), c)
            elif k == 1:
                m.add(rbox(x, y, 0.06, 0.22, 0.22, 0.15, 0.3, 0.5), c)
            elif k == 2:
                m.add([([[(p[0], -p[2], -p[1]) for p in row] for row in R], w, q) for R, w, q in _love((0, 0, 0), 0.25, 0.6, 0.55, 20, 60)][0:1], c)
                R, w, q = m.N[-1]
                m.N[-1] = _shift([(R, w, q)], (x, y, 0.08))[0]
            else:
                m.add(_spin(lambda u: [0.23, 0.25, 0.22, 0.17, 0.13, 0.08, 0.01][min(6, int(u * 6))], 0, 0.3, 24, 30), c)
                m.N[-1] = _shift([m.N[-1]], (x, y, -0.05))[0]
            d = "white" if c == "brown" else "brown"
            m.add(limb([(x - 0.15 + 0.06 * q, y + (0.12 if q % 2 else -0.12), 0.24 - 0.025 * abs(q - 2.5)) for q in range(6)], [0.018] * 6, 8), d)
        view = turn(v(-0.35, 0.35), v(0.7, 0.95), v(-0.15, 0.15))
    elif kind == "ring":
        T_ = _tilt(ring(0.82, 0.1, 100, 22), math.pi / 2, 0)
        m.add(_shift(T_, (0, 0, -0.35)), "yellow")
        for i in range(6):
            a = i * TAU / 6
            m.add(limb([(0.12 * math.cos(a), 0.12 * math.sin(a), 0.5), (0.36 * math.cos(a), 0.36 * math.sin(a), 0.78)], [0.05, 0.045], 8), "yellow")
        g = ch([("blue", "mint", "white"), ("red", "pink", "white"), ("purple", "pink", "white")])
        n = 8
        P = lambda r, z, k: (r * math.cos(k * TAU / n), r * math.sin(k * TAU / n), z)
        for i in range(n):                                                    # every facet by itself, so the edges are sharp
            for A, B, C, D, c in ((P(0.005, 0.42, i), P(0.005, 0.42, i + 1), P(0.55, 0.95, i), P(0.55, 0.95, i + 1), g[i % 2]), (P(0.55, 0.95, i), P(0.55, 0.95, i + 1), P(0.34, 1.16, i), P(0.34, 1.16, i + 1), g[(i + 1) % 2 + 1]), (P(0.34, 1.16, i), P(0.34, 1.16, i + 1), P(0.004, 1.16, i), P(0.004, 1.16, i + 1), "white")):
                m.add([([[A, B], [C, D]], False, False)], c)
        m.melt = 0
        for x, z, s in ((-0.95, 1.05, 0.15), (0.98, 0.9, 0.18), (1.15, 0.2, 0.1)):
            m.add(_love((x, -0.1, z), s, nu=16, nv=46), "red" if g[0] != "red" else "pink")
        view = turn(v(0.3, 0.6) * ch([-1, 1]), v(0.12, 0.3), v(-0.2, 0.2))
    elif kind == "balloons":
        n = ch([3, 4, 5])
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.62 + v(-0.08, 0.08)
            z = 0.75 - 0.3 * abs(i - (n - 1) / 2) + v(-0.1, 0.2)
            y = -0.25 * (i % 2)
            t = 0.16 * (i - (n - 1) / 2)
            m.add(_love((x, y, z), 0.5, 0.55, 0.6, 32, 90, t), ["red", "pink", "purple", "cream", "red"][i])
            b = (x - 0.46 * math.sin(t), y, z - 0.44)
            m.add(_spin(lambda u: 0.02 + 0.05 * u, 0, 0.09, 4, 16), "red")
            m.N[-1] = _shift([m.N[-1]], (b[0], b[1], b[2] - 0.05))[0]
            m.add(limb([b, (b[0] * 0.7 + 0.06, y * 0.6, b[2] - 0.55), (b[0] * 0.25 - 0.04, y * 0.3, -0.85), (0, 0, -1.3)], [0.018] * 4, 8), "black")
        m.add(_love((0, -0.05, -1.4), 0.2, 0.6, nu=20, nv=50), "red")
        view = turn(v(-0.25, 0.25), v(0.0, 0.15), v(-0.05, 0.05))
    elif kind == "lips":
        m.add(limb([(-1.0, 0.1, 0.02), (-0.62, -0.12, -0.2), (0, -0.28, -0.34), (0.62, -0.12, -0.2), (1.0, 0.1, 0.02)], [0.05, 0.2, 0.3, 0.2, 0.05], 26), c1)
        m.add(limb([(-1.0, 0.1, 0.04), (-0.62, -0.08, 0.22), (-0.24, -0.26, 0.36), (0, -0.28, 0.26), (0.24, -0.26, 0.36), (0.62, -0.08, 0.22), (1.0, 0.1, 0.04)], [0.05, 0.17, 0.215, 0.18, 0.215, 0.17, 0.05], 26), c1)
        m.add(_egg(0.62, (0, 0.18, 0.0), (1.25, 0.5, 0.36), (0, 0), 20), "black")
        for i in range(6):
            x = -0.4 + i * 0.16
            m.add(rbox(x, -0.12 + 0.35 * x * x, 0.12, 0.074, 0.06, 0.11, 0.5, 0.4), "white")
        if rng.random() < 0.6:
            for x, L in ((-0.35, 0.3), (0.12, 0.55), (0.42, 0.25)):
                m.add(limb([(x, -0.4, -0.45), (x, -0.42, -0.6 - L * 0.5), (x, -0.4, -0.62 - L)], [0.09, 0.05, 0.075], 12), c1)
        m.add(_love((1.0, -0.35, 0.72), 0.17, nu=16, nv=46, turned=0.2), "pink" if c1 != "pink" else "red")
        m.melt = 0.018
    else:                                                                     # a love potion
        T = [(0, 0.02), (0.01, 0.5), (0.06, 0.66), (0.2, 0.8), (0.36, 0.78), (0.52, 0.56), (0.64, 0.3), (0.7, 0.22), (0.88, 0.22), (0.9, 0.28), (0.96, 0.28), (1.0, 0.2)]
        k = ch([("pink", "red"), ("purple", "pink"), ("red", "pink")])
        m.add(_spin(lambda u: curve(T, u), -1.0, 1.0, 90, 90), lambda u, b: ("white" if math.hypot((b * 11) % 1 - 0.5, (u * 14) % 1 - 0.5) < 0.16 else k[0]) if u < 0.44 else k[1] if u < 0.465 + 0.012 * math.sin(4 * TAU * b) else "blue")
        m.add(_spin(lambda u: 0.17 + 0.03 * u, 0.96, 1.25, 8, 40), "wafer").add(_shift(_net(lambda a, b: (0.2 * a * math.cos(TAU * b), 0.2 * a * math.sin(TAU * b), 1.25), 6, 40, True, False), (0, 0, 0)), "wafer")
        m.add(_love((0, -0.8, -0.32), 0.3, 0.3), "white")
        m.add(_shift(ring(0.27, 0.045, 50, 10), (0, 0, 0.44)), "yellow")
        for i in range(6):
            m.add(_love((v(-0.5, 0.5), v(-0.2, 0.2), 1.5 + 0.17 * i), v(0.08, 0.17), nu=14, nv=40, turned=v(-0.3, 0.3)), ch(["red", "pink"]))
        view = turn(v(-0.3, 0.3), v(0.08, 0.25), v(-0.18, 0.18))
    return m.done(view)


# ---------------------------------------------------------------- robots, aliens, skulls
BOTS = ("boxbot", "boxbot", "dome", "alien", "ufo", "astronaut", "skull", "skull", "skullmelt", "rocket", "raygun", "brain", "screen")


def bot(kind, rng):
    v, ch = rng.uniform, rng.choice
    m = Make(0.01)
    view = turn(v(0.2, 0.55) * ch([-1, 1]), v(0.1, 0.28))
    c1, c2, c3 = rng.sample(["red", "blue", "yellow", "green", "orange", "purple", "mint", "pink", "steel", "steel"], 3)
    if c1 == c2:
        c2 = "yellow" if c1 != "yellow" else "blue"
    pie = v(0.3, 0.9)
    disc = lambda x, y, z, r, d, c: m.add(_shift(_tilt(_spin(lambda u: r * min(1, max(0.003, [0.003, 0.9, 1, 1, 0.9, 0.003][min(5, int(u * 5))])), -d, d, 5, 40), math.pi / 2, 0), (x, y, z)), c)
    if kind == "boxbot":
        m.add(rbox(0, 0, -0.35, 0.62, 0.42, 0.52), c1)
        m.add(rbox(0, -0.03, 0.62, 0.52, 0.42, 0.36), c2)
        m.add(limb([(0, 0, 0.1), (0, 0, 0.34)], [0.17, 0.17], 16), "steel")
        for z in (0.17, 0.24):
            m.add(_shift(ring(0.19, 0.035, 40, 10), (0, 0, z)), "grey")
        e = ch(["pie", "lamps", "visor"])
        for s in (-1, 1):
            if e == "pie":
                m.add(*eye(0.17, (s * 0.21, -0.42, 0.7), (0.05 * s, -1, 0), (1, 0.6, 1.25), pie=pie, size=0.28))
            elif e == "lamps":
                disc(s * 0.22, -0.45, 0.7, 0.155, 0.05, "black")
                m.add(_egg(0.115, (s * 0.22, -0.5, 0.7), (1, 0.5, 1), (0, 0), 14), "yellow" if c2 != "yellow" else "red")
            m.add(limb([(s * 0.5, 0, 0.62), (s * 0.66, 0, 0.62)], [0.14, 0.11], 14), "grey").add(ball(0.1, (s * 0.7, 0, 0.62), 12), c3)
        if e == "visor":
            m.add(rbox(0, -0.42, 0.72, 0.4, 0.07, 0.11, 0.5, 0.5), lambda u, b: "red" if 0.68 < b < 0.72 or 0.78 < b < 0.82 else "black")
        m.add(rbox(0, -0.43, 0.42, 0.3, 0.04, 0.08, 0.3, 0.4), "black")
        for i in range(6):
            m.add(rbox(-0.22 + 0.088 * i, -0.47, 0.42, 0.03, 0.02, 0.055, 0.5, 0.3), "white")
        for s in ((0,) if rng.random() < 0.5 else (-0.25, 0.25)):
            m.add(limb([(s, 0, 0.95), (s * 1.2, 0, 1.2)], [0.03, 0.028], 8), "grey").add(ball(0.09, (s * 1.2, 0, 1.27), 12), "red" if c2 != "red" else "yellow")
        m.add(rbox(0, -0.42, -0.25, 0.42, 0.05, 0.27, 0.3, 0.3), "steel" if c1 != "steel" else "blue")      # the panel on the chest
        disc(-0.2, -0.49, -0.13, 0.12, 0.025, "white")
        m.add(limb([(-0.2, -0.54, -0.13), (-0.2 + 0.08 * math.cos(pie * 3), -0.54, -0.13 + 0.08 * math.sin(pie * 3))], [0.018, 0.012], 6), "red")
        for i, c in enumerate(rng.sample(["red", "yellow", "lime", "blue", "orange", "pink"], 3)):
            m.add(ball(0.055, (0.06 + 0.13 * i, -0.48, -0.08), 10), c)
        for i in range(4):
            m.add(rbox(0.04 + 0.09 * i, -0.48, -0.34, 0.025, 0.02, 0.05 + 0.03 * (i % 3), 0.5, 0.3), "black")
        m.add(rbox(-0.2, -0.48, -0.38, 0.14, 0.02, 0.05, 0.4, 0.3), c3)
        for s in (-1, 1):                                                     # arms of hose, claws, legs
            up = rng.random() < 0.45
            J = [(s * 0.62, 0, -0.02), (s * 0.95, -0.06, -0.02 if up else -0.2), (s * 1.08, -0.2, 0.42 if up else -0.62)]
            m.add(ball(0.17, J[0], 14), c2)
            for i in range(11):
                t = i / 10
                p = tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for a, b, c in zip(*J))
                m.add(ball(0.095, p, 9), "grey" if i % 2 else "steel")
            h, d = J[2], 1 if up else -1
            m.add(ball(0.14, h, 14), c2)
            for q in (-1, 1):
                m.add(limb([(h[0] + q * 0.06, h[1], h[2] + d * 0.08), (h[0] + q * 0.19, h[1] - 0.02, h[2] + d * 0.2), (h[0] + q * 0.08, h[1] - 0.04, h[2] + d * 0.34)], [0.06, 0.055, 0.04], 10), c3)
            for i in range(5):
                m.add(ball(0.115, (s * 0.3, 0, -0.9 - 0.075 * i), 10), "grey" if i % 2 else "steel")
            m.add(rbox(s * 0.32, -0.1, -1.34, 0.21, 0.31, 0.13, 0.45, 0.5), c2)
    elif kind == "dome":                                                      # a round tin robot on one wheel
        m.add(_spin(lambda u: curve([(0, 0.02), (0.02, 0.34), (0.2, 0.58), (0.5, 0.66), (0.8, 0.56), (0.97, 0.34), (1, 0.02)], u), -0.85, 0.35, 60, 80), lambda u, b: c2 if 0.42 < u < 0.52 else c1)
        m.add(_shift(ring(0.36, 0.07, 60, 12), (0, 0, 0.36)), "steel")
        m.add(_net(lambda a, b: (0.55 * math.cos(math.pi / 2 * a) ** 0.8 * math.cos(TAU * b), 0.55 * math.cos(math.pi / 2 * a) ** 0.8 * math.sin(TAU * b), 0.42 + 0.68 * math.sin(math.pi / 2 * a)), 40, 80), c2)
        m.add(*eye(0.31, (0, -0.4, 0.74), (0.0, -1, 0.05), (1, 0.75, 1), iris=ch(["red", "blue", "orange"]), size=0.24))
        m.add(_shift(_tilt(ring(0.32, 0.055, 50, 12), math.pi / 2, 0), (0, -0.44, 0.74)), "steel")
        for i in range(12):
            a = i * TAU / 12
            m.add(ball(0.04, (0.655 * math.cos(a), 0.655 * math.sin(a), -0.1), 7), "steel")
        for s in (-1, 1):
            m.add(limb([(s * 0.3, 0.05, 1.0), (s * 0.42, 0.05, 1.3), (s * 0.5, 0.0, 1.5)], [0.035, 0.03, 0.03], 8), "grey").add(ball(0.085, (s * 0.5, 0, 1.54), 12), "yellow" if c2 != "yellow" else "red")
            m.add(ball(0.16, (s * 0.62, 0, 0.0), 14), "steel")
            m.add(limb([(s * 0.68, 0, 0.0), (s * 1.0, -0.15, -0.3), (s * 0.95, -0.6, -0.35)], [0.075, 0.07, 0.07], 12), "grey")
            for q in (-1, 0, 1):
                m.add(limb([(s * 0.95, -0.6, -0.35), (s * 0.95 + 0.13 * q, -0.78, -0.35 + 0.09 * (1 - abs(q))), (s * 0.95 + 0.07 * q, -0.93, -0.35)], [0.055, 0.05, 0.035], 8), c3)
        m.add(rbox(0, -0.55, -0.35, 0.24, 0.12, 0.16, 0.4, 0.4), "black")
        for i in range(3):
            m.add(rbox(0, -0.68, -0.44 + 0.09 * i, 0.18, 0.015, 0.022, 0.4, 0.3), "lime")
        W_ = [([[(p[2], p[1], p[0]) for p in row] for row in R], w, k) for R, w, k in ring(0.3, 0.14, 60, 18)]
        m.add(_shift(W_, (0, 0, -1.2)), "black").add(_shift([([[(p[2], p[1], p[0]) for p in row] for row in R], w, k) for R, w, k in ball(0.2, (0, 0, 0), 14, (1, 1, 0.8))], (0, 0, -1.2)), "steel")
        for s in (-1, 1):
            m.add(limb([(s * 0.22, 0, -0.75), (s * 0.24, 0, -1.2)], [0.07, 0.07], 10), "steel")
    elif kind == "alien":
        c = ch(["lime", "green", "purple", "blue", "pink", "mint"])
        W_ = [(0, 0.02), (0.03, 0.12), (0.12, 0.24), (0.3, 0.46), (0.55, 0.72), (0.75, 0.75), (0.9, 0.56), (0.98, 0.25), (1, 0.02)]
        m.add(_net(lambda a, b: (curve(W_, a) * math.cos(TAU * b), 0.82 * curve(W_, a) * math.sin(TAU * b) - 0.02, -0.42 + 1.65 * a), 60, 80), c)
        for s in (-1, 1):                                                     # great slanting eyes
            E = [([[(p[0] * math.cos(0.55 * s) - p[2] * math.sin(0.55 * s), p[1], p[0] * math.sin(0.55 * s) + p[2] * math.cos(0.55 * s)) for p in row] for row in R], w, k) for R, w, k in ball(1, (0, 0, 0), 26, (0.2, 0.17, 0.34))]
            E = [([[(p[0] - 0.0, p[1] + 0.35 * abs(p[0]) , p[2]) for p in row] for row in R], w, k) for R, w, k in E]
            m.add(_shift(E, (s * 0.3, -0.47, 0.47)), "black")
            m.add(ball(0.055, (s * 0.3 - 0.06, -0.66, 0.6), 8), "white")
            m.add(ball(0.02, (s * 0.045, -0.36, 0.05), 6), "black")
            m.add(limb([(s * 0.3, 0, -0.62), (s * 0.55, -0.1, -0.95), (s * 0.5, -0.5, -1.02)], [0.1, 0.075, 0.07], 12), c)
            for q in (-0.13, 0, 0.13):
                m.add(limb([(s * 0.5, -0.5, -1.02), (s * 0.5 + q, -0.66, -0.98), (s * 0.5 + q * 1.3, -0.8, -0.86)], [0.055, 0.04, 0.05], 8), c)
            if rng.random() < 0.6:
                m.add(limb([(s * 0.22, 0, 1.12), (s * 0.36, 0, 1.38), (s * 0.44, -0.05, 1.55)], [0.05, 0.035, 0.035], 10), c).add(ball(0.09, (s * 0.45, -0.05, 1.6), 12), "yellow")
        m.add(limb([(-0.12, -0.3, -0.14), (0, -0.33, -0.17), (0.12, -0.3, -0.13)], [0.022, 0.026, 0.022], 8), "black")
        m.add(limb([(0, 0.02, -0.4), (0, 0.02, -0.6)], [0.13, 0.15], 16), c)
        m.add(_net(lambda a, b: ((0.14 + 0.36 * math.sin(math.pi / 2 * a) ** 0.6) * math.cos(TAU * b), (0.14 + 0.24 * math.sin(math.pi / 2 * a) ** 0.6) * math.sin(TAU * b), -0.55 - 0.85 * a), 30, 60, True, False), c2 if c2 != c else c3)
        m.add(_shift(ring(0.23, 0.07, 40, 12), (0, 0, -0.6)), "yellow")
        disc(0, -0.38, -0.95, 0.13, 0.03, "yellow")
        for _ in range(8):
            a, t = v(0, TAU), v(0.6, 0.92)
            m.add(_egg(0.07, (curve(W_, t) * math.cos(a), 0.82 * curve(W_, t) * math.sin(a), -0.42 + 1.65 * t), (1, 1, 0.8), (0, 0), 7), "yellow" if c in ("lime", "green") else "pink" if c != "pink" else "purple") if math.sin(a) > -0.3 else None
    elif kind == "ufo":
        T = [(0, 0.02), (0.06, 0.42), (0.3, 0.8), (0.48, 1.18), (0.55, 1.22), (0.64, 1.1), (0.85, 0.62), (0.97, 0.45), (1, 0.42)]
        m.add(_spin(lambda u: curve(T, u), -0.32, 0.36, 60, 140), lambda u, b: c1 if u > 0.6 else "steel" if u < 0.42 else c2)
        m.add(_net(lambda a, b: (0.46 * math.cos(math.pi / 2 * a) ** 0.7 * math.cos(TAU * b), 0.46 * math.cos(math.pi / 2 * a) ** 0.7 * math.sin(TAU * b), 0.32 + 0.6 * math.sin(math.pi / 2 * a)), 36, 70, True, False), lambda u, b: "white" if 0.55 < b < 0.62 and 0.2 < u < 0.7 else "blue" if c1 != "blue" else "mint")
        for i in range(12):
            a = i * TAU / 12
            m.add(ball(0.085, (1.2 * math.cos(a), 1.2 * math.sin(a), 0.045), 10), ("yellow", "red", "lime")[i % 3])
        m.add(limb([(0, 0, 0.9), (0, 0, 1.12)], [0.028, 0.025], 8), "grey").add(ball(0.075, (0, 0, 1.17), 10), "red")
        k = ch(["beam", "legs", "beam"])
        if k == "beam":                                                       # a beam, and what it has caught
            m.add(_net(lambda a, b: ((0.36 + 0.5 * a) * math.cos(TAU * b), (0.36 + 0.5 * a) * math.sin(TAU * b), -0.36 - 1.35 * a), 30, 70, True, False), lambda u, b: "butter" if int(u * 9) % 2 else "yellow")
            N, _v = beast(ch(["pig", "duck", "cat", "frog"]), rng)
            m.N += _shift(_facing(list(N), 0.4), (0, -0.95, -1.42), 0.36)
            m.M += list(N.mats)
        else:
            for i in range(3):
                a = i * TAU / 3 + 0.5
                m.add(limb([(0.55 * math.cos(a), 0.55 * math.sin(a), -0.2), (0.85 * math.cos(a), 0.85 * math.sin(a), -0.75)], [0.05, 0.045], 10), "grey").add(_egg(0.13, (0.87 * math.cos(a), 0.87 * math.sin(a), -0.8), (1.2, 1.2, 0.5), (0, 0), 10), c2)
        view = turn(v(-0.4, 0.4), v(0.12, 0.26), v(-0.16, 0.16))
    elif kind == "astronaut":
        s_ = ch(["white", "white", "orange", "pink", "mint"])
        m.add(ball(0.66, (0, 0, 0.5), 36), s_)
        vis = ch(["black", "blue", "purple"])
        m.add(_egg(0.53, (0, -0.2, 0.5), (1.02, 1.0, 0.82), (0, 0), 40), lambda u, b: "white" if (0.6 < b < 0.68 and 0.55 < u < 0.74) or (0.7 < b < 0.715 and 0.58 < u < 0.72) else vis)
        m.add(_net(lambda a, b: (lambda t: ((0.5 + 0.055 * math.cos(TAU * b)) * math.cos(t) * 1.03, -0.38 + 0.13 * math.cos(2 * t) * 0.6 + 0.06 * math.sin(TAU * b), 0.5 + (0.41 + 0.055 * math.cos(TAU * b)) * math.sin(t)))(TAU * a), 100, 14, True), c2 if c2 != s_ else "yellow")
        m.add(_shift(ring(0.42, 0.1, 60, 16), (0, 0, -0.08)), "grey")
        m.add(_egg(0.62, (0, 0.05, -0.62), (1.0, 0.75, 0.95), (0, 0), 32), s_)
        m.add(rbox(0, 0.5, -0.5, 0.46, 0.2, 0.55, 0.4, 0.5), "steel")
        m.add(rbox(0, -0.45, -0.55, 0.27, 0.08, 0.17, 0.4, 0.4), "steel")
        for i, c in enumerate(("red", "yellow", "blue")):
            m.add(ball(0.045, (-0.15 + 0.15 * i, -0.54, -0.5), 8), c)
        for s in (-1, 1):
            m.add(limb([(s * 0.3, -0.5, -0.62), (s * 0.5, -0.55, -0.3), (s * 0.42, -0.35, -0.08)], [0.035, 0.035, 0.035], 8), c2 if c2 != s_ else "red")
            up = rng.random() < 0.5
            J = [(s * 0.52, 0, -0.35), (s * 0.95, -0.12, -0.55 if not up else -0.3), (s * 1.02, -0.32, -0.95 if not up else 0.2)]
            m.add(limb(J, [0.22, 0.19, 0.17], 18), s_)
            m.add(ball(0.19, (J[2][0], J[2][1] - 0.03, J[2][2] + (-0.08 if not up else 0.08)), 16), c2 if c2 != s_ else "blue")
            m.add(limb([(s * 0.28, 0, -1.05), (s * 0.34, -0.03, -1.45)], [0.26, 0.23], 18), s_).add(_egg(0.27, (s * 0.36, -0.12, -1.62), (0.95, 1.3, 0.62), (0, 0), 18), c2 if c2 != s_ else "blue")
            m.add(ball(0.15, (s * 0.66, 0, 0.5), 14, (0.7, 1, 1)), "grey")
        m.melt = 0.014
    elif kind in ("skull", "skullmelt"):
        c = ch(["white", "white", "cream", "mint", "pink", "yellow", "purple"])
        SK = lambda u, b: c
        m.add(_egg(0.8, (0, 0.12, 0.42), (0.94, 1.08, 0.92), (0, 0), 44), SK)
        m.add(_egg(0.5, (0, -0.4, 0.02), (1.05, 0.7, 0.72), (0, 0), 28), c)
        for s in (-1, 1):
            m.add(_egg(0.27, (s * 0.44, -0.5, 0.06), (1.05, 0.75, 0.62), (0, -0.2 * s), 18), c)
            m.add(_egg(0.27, (s * 0.31, -0.76, 0.34), (1.0, 0.45, 0.95), (0, 0.25 * s), 26), "black")
            m.add(_shift(_net(lambda a, b, s=s: ((0.265 + 0.06 * math.cos(TAU * b)) * math.cos(TAU * a), 0.05 * math.sin(TAU * b) + 0.14 * abs(math.cos(TAU * a)) ** 2, (0.25 + 0.06 * math.cos(TAU * b)) * math.sin(TAU * a)), 70, 14, True), (s * 0.31, -0.8, 0.34)), c)
            m.add(_egg(0.075, (s * 0.055, -0.86, 0.03), (0.75, 0.4, 1.35), (0, 0.3 * s), 12), "black")
        e = ch(["empty", "lamps", "pie", "empty"])
        for s in (-1, 1):
            if e == "lamps":
                m.add(ball(0.085, (s * 0.31, -0.9, 0.34), 12), ch(["red", "yellow", "lime"]) if s < 0 else m.M[-1])
            elif e == "pie":
                m.add(*eye(0.185, (s * 0.31, -0.84, 0.34), (0.05 * s, -1, 0), (1, 0.6, 1), pie=pie, size=0.3))
        m.add(limb([(-0.4, -0.35, -0.62), (-0.3, -0.62, -0.72), (0, -0.72, -0.74), (0.3, -0.62, -0.72), (0.4, -0.35, -0.62)], [0.16, 0.17, 0.18, 0.17, 0.16], 20), c)
        for s in (-1, 1):
            m.add(limb([(s * 0.42, -0.3, -0.6), (s * 0.5, -0.05, -0.3), (s * 0.5, 0.05, 0.0)], [0.15, 0.12, 0.14], 14), c)
        m.add(_egg(0.5, (0, -0.3, -0.38), (1.0, 0.86, 0.72), (0, 0), 22), "black")
        for i in range(8):                                                    # two rows of teeth
            a = (i - 3.5) * 0.165
            x, y = 0.52 * math.sin(a * 1.35), -0.36 - 0.42 * math.cos(a * 1.35)
            for z, h in ((-0.32, 0.105), (-0.55, 0.09)):
                m.add(rbox(x, y, z, 0.058, 0.06, h, 0.6, 0.6), "white" if c != "white" else "cream")
        if kind == "skullmelt":
            c2 = ch([q for q in ("red", "blue", "lime", "pink", "yellow", "purple") if q != c])
            for i in range(20):
                a = v(-1.4, 1.4)
                z = v(0.05, 0.75)
                k = math.sqrt(max(0.05, 1 - ((z - 0.42) / 0.74) ** 2))
                x, y = 0.76 * k * math.sin(a), 0.12 - 0.87 * k * math.cos(a)
                if abs(abs(x) - 0.31) < 0.3 and -0.1 < z < 0.62:
                    z = 0.7
                    x, y = x * 0.95, y + 0.1
                L, r = v(0.3, 0.95), v(0.05, 0.09)
                m.add(limb([(x, y, z), (x * 1.04, y - 0.07, z - L * 0.4), (x * 1.04, y - 0.05, z - L)], [r * 1.3, r * 0.85, r * 1.1], 12), c2 if i % 3 else c)
            m.add(_net(lambda a, b: (0.8 * math.sin(math.acos(max(-1, min(1, 0.25 + 0.75 * a)))) * 1.0 * math.cos(TAU * b) * 0.97, 0.12 + 0.88 * math.sin(math.acos(max(-1, min(1, 0.25 + 0.75 * a)))) * math.sin(TAU * b), 0.42 + 0.76 * (0.25 + 0.75 * a) + 0.05 * math.sin(9 * TAU * b) * (1 - a)), 30, 120, True, False), c2)
            m.add(_net(lambda a, b: ((0.95 + 0.12 * math.sin(3 * TAU * b)) * a * math.cos(TAU * b), (0.8 + 0.1 * math.sin(4 * TAU * b)) * a * math.sin(TAU * b) - 0.1, -1.12 + 0.18 * (1 - a ** 4)), 20, 100, True, False), c2)
        else:
            k = ch(["none", "flowers", "mohawk", "candle", "crown"])
            if k == "flowers":
                for i, (x, y, z, r) in enumerate(((-0.45, -0.35, 1.0, 0.2), (0.0, -0.45, 1.12, 0.24), (0.45, -0.35, 1.0, 0.2), (-0.72, 0.0, 0.75, 0.16), (0.72, 0.0, 0.75, 0.16))):
                    fc = ("red", "yellow", "pink", "blue", "purple")[i]
                    for q in range(6):
                        a = q * TAU / 6
                        m.add(_egg(r * 0.55, (x + r * 0.75 * math.cos(a), y - 0.1, z + r * 0.75 * math.sin(a)), (1, 0.5, 1), (0, 0), 10), fc)
                    m.add(ball(r * 0.42, (x, y - 0.2, z), 10), "yellow" if fc != "yellow" else "orange")
                for x in (-0.24, 0.24):
                    m.add(_leaf((x, -0.4, 0.95), (x * 2.2, -0.62, 1.3), 0.11), "green")
            elif k == "mohawk":
                for i in range(9):
                    a = -0.35 + i * 0.3
                    p = (0, 0.12 - 0.86 * math.cos(a + 0.75), 0.42 + 0.74 * math.sin(a + 0.75))
                    m.add(limb([p, (0, 0.12 - 1.5 * math.cos(a + 0.75), 0.42 + 1.32 * math.sin(a + 0.75))], [0.13, 0.02], 12), c1 if i % 2 else c2)
            elif k == "candle":
                m.add(limb([(0, 0, 1.1), (0, 0, 1.6)], [0.16, 0.15], 18), "red").add(_egg(0.12, (0, 0, 1.9), (0.8, 0.8, 1.6), (0, 0), 12), "yellow").add(_egg(0.06, (0, -0.08, 1.84), (0.8, 0.8, 1.5), (0, 0), 8), "white")
                for i in range(9):
                    a = i * TAU / 9
                    m.add(limb([(0.14 * math.cos(a), 0.14 * math.sin(a), 1.62), (0.3 * math.cos(a), 0.3 * math.sin(a), 1.16), (0.42 * math.cos(a), 0.42 * math.sin(a), 1.14 - v(0.05, 0.35))], [0.06, 0.07, 0.08], 10), "red")
            elif k == "crown":
                m.add(_net(lambda a, b: ((0.56 + 0.08 * a) * math.cos(TAU * b), 0.1 + (0.56 + 0.08 * a) * math.sin(TAU * b), 0.95 + a * (0.22 + 0.32 * abs(((b * 7) % 1) - 0.5) * 2)), 20, 210, True, False), "yellow")
                for i in range(7):
                    a = i * TAU / 7
                    m.add(ball(0.065, (0.64 * math.cos(a), 0.1 + 0.64 * math.sin(a), 1.52), 10), "red" if i % 2 else "blue")
                m.add(_shift(ring(0.57, 0.05, 80, 10), (0, 0.1, 0.96)), "yellow")
        m.melt = 0.02
        view = turn(v(0.1, 0.5) * ch([-1, 1]), v(0.02, 0.2), v(-0.1, 0.1))
    elif kind == "rocket":
        T = [(0, 0.3), (0.06, 0.36), (0.3, 0.52), (0.5, 0.54), (0.72, 0.42), (0.9, 0.17), (0.97, 0.06), (1, 0.01)]
        m.add(_spin(lambda u: curve(T, u), -1.05, 1.35, 80, 90), lambda u, b: c1 if u > 0.74 or u < 0.07 else c2 if 0.28 < u < 0.32 else "white")
        m.add(*eye(0.23, (0, -0.44, 0.35), (0, -1, 0), (1, 0.6, 1), iris="blue", size=0.27, pie=pie if rng.random() < 0.6 else None)).add(_shift(_tilt(ring(0.24, 0.05, 50, 12), math.pi / 2, 0), (0, -0.47, 0.35)), c2)
        for i in range(3):
            a = i * TAU / 3 + 0.5
            ca, sa = math.cos(a), math.sin(a)
            m.add(_net(lambda A, B, ca=ca, sa=sa: (lambda r, z, w: (r * ca - w * sa, r * sa + w * ca, z))(0.36 + 0.62 * A ** 0.8, -0.55 - 0.75 * A ** 1.6 + (0.38 - 0.2 * A) * math.cos(TAU * B), 0.06 * math.sin(TAU * B)), 20, 30, True, False), c1)
        m.add(_spin(lambda u: 0.32 - 0.1 * u, -1.22, -1.02, 6, 40), "grey")
        for r, z, L, c in ((0.27, -1.2, 0.75, "red"), (0.2, -1.22, 0.55, "orange"), (0.12, -1.24, 0.35, "yellow")):
            m.add(_net(lambda A, B, r=r, z=z, L=L: (r * (1 - A) ** 0.7 * (1 + 0.35 * math.sin(math.pi * A)) * math.cos(TAU * B), r * (1 - A) ** 0.7 * (1 + 0.35 * math.sin(math.pi * A)) * math.sin(TAU * B) - (0.27 - r) * 1.6, z - L * A), 24, 40), c)
        for _ in range(9):
            m.add(ball(v(0.13, 0.27), (v(-0.6, 0.6), v(-0.3, 0.4), -2.0 + v(-0.15, 0.1)), 12), "white")
        view = turn(v(-0.35, 0.35), v(0.05, 0.22), v(-0.45, 0.45))
    elif kind == "raygun":
        m.add(_tilt(_spin(lambda u: curve([(0, 0.02), (0.02, 0.16), (0.12, 0.34), (0.35, 0.44), (0.6, 0.34), (0.74, 0.15), (0.97, 0.13), (1, 0.02)], u), -0.8, 1.1, 80, 70), 0, math.pi / 2), lambda u, b: c2 if 0.32 < u < 0.38 or 0.5 < u < 0.53 else "steel" if u > 0.7 else c1)
        for x, r in ((0.62, 0.34), (0.82, 0.28), (1.0, 0.21)):
            m.add(_shift([([[(p[2], p[1], p[0]) for p in row] for row in R], w, k) for R, w, k in ring(r, 0.05, 50, 10)], (x, 0, 0)), c3)
        m.add(ball(0.17, (1.22, 0, 0), 18), "red" if c1 != "red" else "yellow")
        m.add(limb([(-0.35, 0, -0.25), (-0.48, 0, -0.7), (-0.62, 0, -1.05)], [0.19, 0.18, 0.2], 18), c2)
        m.add(limb([(-0.1, 0, -0.32), (0.12, 0, -0.52), (0.02, 0, -0.72), (-0.36, 0, -0.68)], [0.04, 0.04, 0.04, 0.04], 10), "steel").add(limb([(-0.16, 0, -0.36), (-0.1, 0, -0.52), (-0.18, 0, -0.62)], [0.045, 0.04, 0.03], 8), "grey")
        m.add(_net(lambda A, B: (-0.35 + 0.75 * A + 0.1 * math.cos(TAU * B), 0.045 * math.sin(TAU * B), 0.32 + 0.4 * math.sin(math.pi * A ** 0.7) * (0.5 + 0.5 * math.cos(TAU * B))), 20, 20, True, False), c3)
        for i in range(3):
            m.add(ball(0.06, (-0.4 + 0.24 * i, -0.4 + 0.05 * abs(i - 1), 0.02), 9), ("yellow", "lime", "red")[i])
        for i in range(3):                                                    # rings of the shot
            m.add(_shift([([[(p[2], p[1], p[0]) for p in row] for row in R], w, k) for R, w, k in ring(0.14 + 0.1 * i, 0.04, 50, 10)], (1.55 + 0.24 * i, 0, 0)), "lime" if i % 2 else "yellow")
        view = turn(v(0.2, 0.55) * ch([-1, 1]), v(0.08, 0.28), v(-0.3, 0.3))
    elif kind == "brain":                                                     # a brain in a jar with eyes on stalks
        m.add(_spin(lambda u: curve([(0, 0.02), (0.02, 0.8), (0.12, 0.84), (0.5, 0.74), (0.96, 0.7), (1, 0.02)], u), -1.25, -0.62, 24, 90), c1)
        m.add(_shift(ring(0.74, 0.07, 80, 12), (0, 0, -0.62)), "yellow")
        for i, c in enumerate(rng.sample(["red", "lime", "blue", "orange"], 3)):
            a = -math.pi / 2 + (i - 1) * 0.3
            m.add(ball(0.075, (0.8 * math.cos(a), 0.8 * math.sin(a), -0.86), 10), c)
        for s in (-1, 1):
            P = []
            for i in range(60):                                               # folds: a cord wound over each half
                t = i / 59
                a, b = math.pi * (0.06 + 0.88 * t), 6.5 * TAU * t + 0.7 * math.sin(t * 23)
                P.append((s * (0.04 + 0.27 + 0.27 * math.cos(b) * math.sin(a)), 0.5 * math.sin(a) * math.sin(b) - 0.0, 0.05 - 0.42 * math.cos(a) + 0.03 * math.sin(3 * b)))
            m.add(limb(P, [0.1] * 60, 10), "pink")
            m.add(_egg(0.42, (s * 0.31, 0, 0.05), (0.72, 1.2, 1.0), (0, 0), 20), "pink")
        m.add(limb([(0, 0.05, -0.6), (0, 0.02, -0.3)], [0.13, 0.15], 14), "pink")
        for s in (-1, 1):
            m.add(limb([(s * 0.3, -0.45, -0.1), (s * 0.4, -0.85, -0.2), (s * 0.42, -1.0, 0.05)], [0.05, 0.045, 0.05], 10), "red").add(*eye(0.2, (s * 0.42, -1.04, 0.2), (0.1 * s, -1, 0.05), (1, 1, 1), iris=ch(["blue", "green"]), size=0.28, pie=pie if rng.random() < 0.5 else None))
        for i in range(5):                                                    # bubbles, and the hoops of the glass
            m.add(ball(v(0.05, 0.1), (v(-0.5, 0.5), -0.35, 0.65 + 0.12 * i), 9), "blue")
        for z in (0.85,):
            m.add(_shift(ring(0.7, 0.045, 80, 10), (0, 0, z)), "steel")
        for a in (0.5, 2.2, 3.6, 5.1):
            m.add(limb([(0.72 * math.cos(a), 0.72 * math.sin(a), -0.6), (0.72 * math.cos(a), 0.72 * math.sin(a), 0.85)], [0.035, 0.035], 8), "steel")
        m.add(_net(lambda a, b: (0.7 * math.cos(math.pi / 2 * a) * math.cos(TAU * b), 0.7 * math.cos(math.pi / 2 * a) * math.sin(TAU * b), 0.88 + 0.36 * math.sin(math.pi / 2 * a)), 24, 80, True, False), c2 if c2 != "pink" else "blue").add(ball(0.1, (0, 0, 1.3), 12), "yellow")
        view = turn(v(0.1, 0.4) * ch([-1, 1]), v(0.12, 0.26))
    else:                                                                     # an old television for a head
        m.add(rbox(0, 0.05, 0.45, 0.78, 0.5, 0.58, 0.35, 0.3), c1)
        m.add(rbox(-0.14, -0.44, 0.45, 0.55, 0.06, 0.46, 0.35, 0.4), "black")
        bars = ch(["bars", "smile", "waves"])
        B = ["white", "yellow", "blue", "lime", "pink", "red", "purple"]

        def pic(u, b):
            x, z = (b - 0.5) * 2, (u - 0.5) * 2
            if bars == "bars":
                return B[min(6, int(b * 7))] if u > 0.28 else ("black", "grey", "white")[int(b * 6) % 3]
            if bars == "waves":
                return B[int((z * 2.2 + 0.5 * math.sin(x * 4 + pie * 5) + 9)) % 7]
            if math.hypot((abs(x) - 0.42) / 0.13, (z - 0.3) / 0.26) < 1 or (abs(math.hypot(x, z - 0.1) - 0.55) < 0.09 and z < -0.1):
                return "black"
            return "lime"
        m.add(_net(lambda a, b: (-0.14 + (b - 0.5) * 0.98, -0.51 - 0.09 * math.sin(math.pi * a) * math.sin(math.pi * b), 0.45 + (a - 0.5) * 0.8), 50, 60, False, False), pic)
        for i in range(2):
            disc(0.6, -0.46, 0.75 - 0.24 * i, 0.09, 0.05, "yellow")
        for i in range(5):
            m.add(rbox(0.6, -0.46, 0.28 - 0.07 * i, 0.1, 0.02, 0.018, 0.4, 0.3), "black")
        for s in (-1, 1):
            m.add(limb([(0, 0.05, 1.0), (s * 0.5, 0.05, 1.6)], [0.03, 0.025], 8), "grey").add(ball(0.07, (s * 0.52, 0.05, 1.63), 10), "red")
            m.add(limb([(s * 0.42, 0, -0.5), (s * 0.78, -0.08, -0.7), (s * 0.68, -0.45, -0.95)], [0.18, 0.15, 0.13], 16), c2).add(ball(0.15, (s * 0.67, -0.5, -1.0), 14), "white")
        m.add(ball(0.13, (0, 0.05, 1.02), 12, (1.3, 1.3, 0.7)), "grey")
        m.add(limb([(0, 0, -0.4), (0, 0, -0.1)], [0.15, 0.15], 14), "peach")
        m.add(_net(lambda a, b: ((0.16 + 0.4 * math.sin(math.pi / 2 * a) ** 0.5) * math.cos(TAU * b), (0.15 + 0.24 * math.sin(math.pi / 2 * a) ** 0.5) * math.sin(TAU * b), -0.32 - 0.98 * a), 30, 70, True, False), lambda u, b: "white" if abs((b - 0.75)) < 0.055 * (1.3 - u) and u > 0.08 else c2)
        m.add(limb([(0, -0.3, -0.5), (0.01, -0.42, -0.8), (0, -0.43, -1.1)], [0.05, 0.07, 0.05], 10), "red")
        view = turn(v(0.15, 0.45) * ch([-1, 1]), v(0.05, 0.2))
    return m.done(view)
