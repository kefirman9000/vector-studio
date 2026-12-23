"""Things with more than one colour, built from round parts: clowns, fruit, animals, snacks and eyes.
Every maker gives (soft nets, view). A net is made of a named colour, or of a rule (u, v) -> name."""
import math

from .wire import TAU, Soft, _egg, _head, _net, _puff, _shift, _spin, _tilt, ball, curve, limb, ring, turn


class Make:
    def __init__(o, melt=0.012):
        o.N, o.M, o.melt = [], [], melt

    def add(o, nets, mat):
        o.N += nets
        o.M += [mat] * len(nets)
        return o

    def done(o, view):
        return Soft(o.N, o.melt, o.M), view


def eye(r, at, look, sq=(1, 1, 1), iris="blue", pie=None, lid=None, size=0.3, white="white"):
    """An eyeball that looks along `look`. pie: the angle of the cut in an old cartoon eye."""
    L = math.hypot(*look)
    d = tuple(q / L for q in look)
    e = (d[1], -d[0], 0) if abs(d[2]) < 0.95 else (1, 0, 0)
    l_ = math.hypot(*e)
    e = tuple(q / l_ for q in e)                                              # to one side, then up
    f = (e[1] * d[2] - e[2] * d[1], e[2] * d[0] - e[0] * d[2], e[0] * d[1] - e[1] * d[0])
    s = 1 if f[2] >= 0 else -1
    f = tuple(q * s for q in f)

    def pt(u, v):
        a, b = math.pi * u, TAU * v
        q = [math.cos(a) * d[k] + math.sin(a) * (math.cos(b) * e[k] + math.sin(b) * f[k]) for k in range(3)]
        return tuple(at[k] + r * sq[k] * q[k] for k in range(3))

    def mat(u, v):
        if lid is not None and math.sin(math.pi * u) * math.sin(TAU * v) > lid:
            return "lid"
        if u < size:
            if pie is not None:
                g = (v * TAU - pie + math.pi) % TAU - math.pi
                return white if abs(g) < 0.42 and u > size * 0.12 else "black"
            if math.hypot(u * math.cos(TAU * v) + size * 0.3, u * math.sin(TAU * v) - size * 0.3) < size * 0.2:
                return "white"                                                # a glint
            return "black" if u < size * 0.58 else iris
        return white
    return _net(pt, 40, 60), mat


# ---------------------------------------------------------------- clowns
CLOWNS = ("cone", "puffs", "afro", "top", "retro", "retro", "melt", "melt", "sliced", "mohawk", "rings")


def clown(kind, rng):
    v, ch = rng.uniform, rng.choice
    m = Make(0.01)
    R = _head(110, 100)[0][0]
    hair = ch(["red", "orange", "blue", "green", "purple", "yellow"])
    hat = ch([c for c in ("yellow", "blue", "green", "purple", "pink", "red") if c != hair])
    paint = ch([c for c in ("blue", "purple", "green", "red", "yellow") if c != hair])
    look = ch(["diamond", "arch", "star", "drop"])
    frown = rng.random() < 0.18
    Z = lambda z: z * 2.15 - 1.2

    def face(u, w_):
        z = u if u <= 0.84 else 0.84 + 0.16 * math.sin((u - 0.84) / 0.16 * math.pi / 2)
        a = TAU * w_
        a -= 0.32 * math.sin(a)
        a = (a + math.pi) % TAU - math.pi
        b = abs(a)
        if b < 1.25 and 0.36 < z < 0.6:                                       # a wide painted mouth, turned up at the corners
            c = 0.448 + (0.042 if not frown else -0.03) * (b / 0.7) ** 2
            h = 0.043 * max(0, 1 - (b / 0.86) ** 4)
            if abs(z - c) < h * 0.4 and b < 0.62:
                return "black" if abs(z - c) < h * 0.12 else "red"
            if abs(z - c) < h:
                return "red"
        if math.hypot((b - 0.86) / 0.2, (z - 0.545) / 0.042) < 1:
            return "pink"
        if kind != "retro" and 0.02 < b < 1.0:
            q, y = (b - 0.44) / 0.2, (z - 0.655) / 0.075
            if math.hypot(q / 0.55, (y + 0.02) / 0.36) < 1:                   # the eye itself
                return "black" if math.hypot(q / 0.3, y / 0.3) < 1 else "white"
            if (abs(q) + abs(y) * 0.72 < 1.12 if look == "diamond" else math.hypot(q, (y - 0.3) / 0.95) < 1.05 and y > -0.45 if look == "arch" else abs(q) ** 0.6 + abs(y * 0.72) ** 0.6 < 1.25 if look == "star" else (math.hypot(q, y / 0.8) < 0.95 or (y < 0 and abs(q) < 0.5 * (1 + y / 2.4) and y > -2.4))):
                return paint
        if kind != "retro" and 0.2 < b < 0.72 and abs(z - 0.768 - 0.02 * math.cos((b - 0.46) * 5)) < 0.008:
            return "black"
        if z < 0.3 and z < 0.12:
            return hat
        return "white"
    H = [(R, True, True)]
    view = turn(v(0.12, 0.62) * ch([-1, 1]) + math.pi / 2, v(-0.02, 0.14))
    if kind == "sliced":
        n = ch([4, 5])
        cut = [0] + sorted(rng.sample((36, 47, 55, 63, 76, 90), n - 1)) + [110]
        e = ch([-1, 1])
        for q in range(n):
            a, b = cut[q], cut[q + 1]
            e = -e
            d = (0, e * v(0.1, 0.22) * (0.2 if q == 0 else 1), q * 0.05)
            S = _shift([(R[a:b + 1], True, True)], d)
            m.add(S, lambda u, w_, a=a, b=b: face((a + (b - a) * u) / 110, w_))
            for row in (S[0][0][0], S[0][0][-1]):
                c = tuple(sum(p[i] for p in row) / len(row) for i in range(3))
                m.add([([[tuple(c[i] + (p[i] - c[i]) * t for i in range(3)) for p in row] for t in (0.01, 0.5, 1)], True, False)], "red")
    else:
        m.add(H, face)
    nose = ch([0.17, 0.2, 0.23])
    m.add(ball(nose, (0.74, 0, Z(0.545)), 20), "red")
    if kind == "retro":                                                       # tall old cartoon eyes
        pie = v(0.3, 0.9)
        for s in (-1, 1):
            m.add(*eye(0.21, (0.5, s * 0.2, Z(0.7)), (1, 0.1 * s, 0.02), (0.7, 0.85, 1.5), pie=pie, size=0.26))
            m.add(limb([(0.52, s * 0.04, Z(0.88)), (0.56, s * 0.2, Z(0.9) + 0.05), (0.42, s * 0.38, Z(0.88) - 0.02)], [0.025, 0.045, 0.025], 10), "black")
    side = kind in ("cone", "puffs", "top", "retro", "melt", "sliced", "rings")
    if side:
        for s in (-1, 1):                                                     # hair in clouds at both sides
            for _ in range(17):
                a, r = v(-1.2, 1.7), v(0.13, 0.22)
                m.add(ball(r, (-0.12 + v(-0.24, 0.2), s * (0.52 + v(0.0, 0.3)), 0.24 + 0.4 * math.sin(a) + v(-0.05, 0.05)), 11), hair)
    if kind == "afro":
        for i in range(120):
            z = 1 - 2 * (i + 0.5) / 120
            a, r = i * 2.39996, 0.86
            p = (-0.16 + r * 0.86 * math.sqrt(1 - z * z) * math.cos(a), r * 1.02 * math.sqrt(1 - z * z) * math.sin(a), 0.42 + r * z)
            if p[0] < 0.34 or p[2] > 0.88:
                if p[2] > -0.15 and not (p[0] > 0.2 and p[2] < 0.8 and abs(p[1]) < 0.55):
                    m.add(ball(v(0.16, 0.25), p, 11), hair)
    if kind == "mohawk":
        for i in range(9):
            a = 1.12 + i * 0.26
            m.add(ball(0.26 - 0.014 * abs(i - 3), (-0.06 + 0.72 * math.cos(a), 0, 0.3 + 0.78 * math.sin(a)), 16), hair if i % 2 else hat)
    if kind in ("cone", "retro") or (kind in ("puffs", "rings") and rng.random() < 0.5):
        h, r, t = v(0.8, 1.2), v(0.26, 0.4), v(-0.3, 0.3)
        st = ch(["stripes", "dots", "plain"])
        c2 = ch([c for c in ("white", "red", "yellow", "blue") if c != hat])
        fn = {"stripes": lambda u, w_: c2 if int(u * 6 + w_ * 1) % 2 else hat, "dots": lambda u, w_: c2 if math.hypot((u * 5) % 1 - 0.5, ((w_ * 7 * (1.05 - u) + (int(u * 5) % 2) * 0.5) % 1 - 0.5)) < 0.27 else hat, "plain": lambda u, w_: hat}[st]
        C = _shift(_tilt(_spin(lambda u: max(0.005, r * (1 - u)), 0, h, 40, 60), t, v(-0.25, 0.05)), (-0.06, 0.0, 0.84))
        m.add(C, fn)
        tip = C[0][0][-1][0]
        m.add(ball(0.13, tip, 14), c2)
        for q in (0.12, 0.42):                                                # buttons of wool down the front
            row = C[0][0][int(q * 40)]
            p = max(row, key=lambda p: p[0])
            m.add(ball(0.085, p, 10), c2)
        if rng.random() < 0.6:
            m.add(_shift(_tilt(ring(r * 1.02, 0.06, 60, 14), t, 0), (-0.06, 0, 0.86)), c2)
    if kind == "top":
        t = v(-0.35, 0.35)
        T_ = [(0, 0.01), (0.02, 0.52), (0.08, 0.54), (0.11, 0.5), (0.13, 0.33), (0.5, 0.3), (0.9, 0.36), (0.97, 0.34), (1, 0.01)]
        m.add(_shift(_tilt(_spin(lambda u: curve(T_, u) * 0.9, 0, 0.75, 60, 60), t, -0.1), (-0.08, 0.12 * t, 0.82)), lambda u, w_: "red" if 0.16 < u < 0.3 else hat)
        F_ = _shift(_puff(lambda q: 0.13 + 0.07 * abs(math.cos(2.5 * q)), 0.07, 14, 60), (0, 0, 0))
        F_ = [([[(-p[1] + 0.3, p[0] + 0.12, p[2] + 1.06) for p in row] for row in Q], a, b) for Q, a, b in F_]
        m.add(F_, "yellow")
        m.add(ball(0.06, (0.36, 0.12, 1.06), 8), "white")
    if kind == "rings":
        for i in range(2):
            m.add(_shift(_tilt(ring(v(1.12, 1.3), 0.05, 90, 14), v(-0.3, 0.3), v(-0.12, 0.3)), (-0.05, 0, 0.62 + 0.16 * i)), ch(["yellow", "blue", "pink"]))
    if kind == "melt":                                                        # everything runs
        for i in range(ch([14, 18, 22])):
            a = v(-1.5, 1.5)
            q = ch([0.35, 0.36, 0.47, 0.42, 0.56, 0.65])
            i_, j_ = int(q * 110), int(((a / (1 - 0.3)) / TAU % 1) * 100) % 100
            p = R[i_][j_]
            L = v(0.2, 0.62)
            r = v(0.06, 0.11)
            c = "red" if 0.4 < q < 0.5 else paint if q > 0.6 else "white"
            out = (p[0] * 1.02, p[1] * 1.02)
            low = max(-1.1, p[2] - L)
            m.add(limb([(out[0] * 0.94, out[1] * 0.94, p[2] + 0.04), (out[0], out[1], p[2] - L * 0.3), (out[0] * 0.995, out[1] * 0.995, low + 0.1), (out[0], out[1], low)], [r * 1.15, r * 0.9, r * 0.75, r * 0.98], 12), c)
        for s in (-1, 1):
            for _ in range(3):
                y, x, L = s * v(0.5, 0.75), v(-0.2, 0.1), v(0.4, 0.95)
                m.add(limb([(x, y, 0.1), (x, y, 0.1 - L * 0.6), (x, y, 0.1 - L)], [0.1, 0.065, 0.1], 12), hair)
        m.add(limb([(0.76, 0, Z(0.545)), (0.84, 0, Z(0.545) - 0.3), (0.84, 0, Z(0.545) - 0.55)], [0.1, 0.05, 0.085], 12), "red")
        B = [(v(0.75, 1.0), v(0, 6)) for _ in range(5)]
        m.add(_net(lambda a, b: ((1.0 + 0.12 * math.sin(3 * TAU * b + B[0][1]) + 0.08 * math.sin(5 * TAU * b + B[1][1])) * 0.78 * a * math.cos(TAU * b), (1.0 + 0.12 * math.sin(3 * TAU * b + B[0][1]) + 0.08 * math.sin(5 * TAU * b + B[1][1])) * 0.86 * a * math.sin(TAU * b), -1.22 + 0.22 * (1 - a ** 4)), 20, 120, True, False), "white")
    else:                                                                     # a ruff round the neck
        k = ch([11, 13, 15])
        c2 = ch(["white", "yellow", "pink", "blue"])
        c3 = ch([c for c in ("white", "red", "yellow", "purple") if c != c2])
        for q, (z, r, w) in enumerate(((-1.02, 0.64, 0.2), (-0.86, 0.47, 0.16))):
            for i in range(k):                                                # round pleats, turn about in two colours
                a = (i + 0.5 * q) * TAU / k
                m.add(_shift([([[(p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2]) for p in row] for row in Q], x, y) for Q, x, y in ball(w, (0, 0, 0), 12, (1.35, 0.86, 0.8))], (r * math.cos(a), r * 1.05 * math.sin(a), z)), c2 if (i + q) % 2 else c3)
    return m.done(view)


# ---------------------------------------------------------------- fruit
FRUIT = ("apple", "banana", "strawberry", "cherries", "grapes", "pineapple", "orange", "melon", "avocado", "lemon", "peach", "bowl")


def _leaf(at, to, w=0.16, bend=0.12):
    """A pointed leaf from one point to another."""
    d = [b - a for a, b in zip(at, to)]
    L = math.hypot(*d)
    n = (d[1] / L, -d[0] / L, 0) if math.hypot(d[0], d[1]) > 0.05 * L else (1, 0, 0)
    l_ = math.hypot(*n)
    n = [q / l_ for q in n]
    up = (d[1] * n[2] - d[2] * n[1], d[2] * n[0] - d[0] * n[2], d[0] * n[1] - d[1] * n[0])
    l_ = math.hypot(*up)
    up = [q / l_ * (1 if up[2] >= 0 else -1) for q in up]

    def f(a, b):
        s = w * math.sin(math.pi * a) ** 0.75
        c, e = math.cos(TAU * b), math.sin(TAU * b)
        return tuple(at[k] + d[k] * a + n[k] * s * c + up[k] * (bend * L * math.sin(math.pi * a) + 0.16 * s * e - 0.25 * s * (1 - c * c)) for k in range(3))
    return _net(f, 24, 20)


def fruit(kind, rng):
    v, ch = rng.uniform, rng.choice
    m = Make(0.012)
    view = turn(v(-0.6, 0.6), v(0.12, 0.38), v(-0.22, 0.22))
    if kind in ("apple", "peach"):
        c = ch(["red", "red", "lime", "yellow"]) if kind == "apple" else "peach"
        k = 5 if kind == "apple" else 1

        def f(a, b):
            t = math.pi * a
            r = math.sin(t) * (1 + 0.1 * math.cos(t) * -1) * (1.0 + (0.035 * math.cos(k * TAU * b) * (a > 0 and (1 - a) ** 1.5) if k == 5 else -0.05 * math.exp(-(((b - 0.6 + 0.5) % 1 - 0.5) / 0.035) ** 2) * math.sin(t)))
            z = -math.cos(t) * 0.88
            dip = 0.34 * math.exp(-(math.sin(t) / 0.34) ** 2) if a > 0.5 else 0.14 * math.exp(-(math.sin(t) / 0.3) ** 2)
            return r * math.cos(TAU * b), r * math.sin(TAU * b), z - dip if a > 0.5 else z + dip
        m.add(_net(f, 60, 120), c)
        m.add(limb([(0, 0, 0.52), (0.02, 0, 0.8), (0.12, 0, 1.12)], [0.045, 0.045, 0.065], 10), "brown")
        m.add(_leaf((0.03, -0.02, 0.82), (0.72, -0.12, 1.1), 0.2), "green")
        if kind == "apple" and rng.random() < 0.4:                            # someone lives here
            m.add(limb([(-0.3, -0.75, 0.2), (-0.36, -1.02, 0.28), (-0.4, -1.06, 0.5), (-0.46, -1.12, 0.66)], [0.1, 0.11, 0.105, 0.13], 14), "lime")
            for s in (-1, 1):
                m.add(*eye(0.06, (-0.46 + 0.06 * s, -1.21, 0.74), (0, -1, 0.1), size=0.42))
    elif kind == "banana":
        n = ch([2, 3, 4])
        for i in range(n):
            a0, r = -0.1 + 0.34 * (i - (n - 1) / 2), 1.0
            P = [(r * math.cos(t) * math.cos(a0) - 0.1, -0.32 * math.sin(a0 * 1.6) * 2.2 + r * math.cos(t) * math.sin(a0) * 0.5, r * math.sin(t) + 0.55 - 0.08 * abs(i - 1)) for t in [math.pi * q for q in (1.02, 1.13, 1.27, 1.42, 1.57, 1.7, 1.8, 1.86)]]
            m.add(limb(P, [0.06, 0.13, 0.2, 0.225, 0.215, 0.17, 0.09, 0.05], 20)[:1], lambda u, w_: "brown" if u < 0.03 or u > 0.965 else "lime" if u < 0.14 else "yellow")
            m.add(ball(0.055, P[-1], 8), "brown")
        m.add(limb([(-1.02, 0, 0.42), (-1.06, 0, 0.64), (-1.12, 0, 0.8)], [0.15, 0.1, 0.11], 14), "brown")
        view = turn(v(-0.35, 0.35), v(0.1, 0.3), v(-0.4, 0.3))
    elif kind == "strawberry":
        T = [(0, 0.03), (0.06, 0.26), (0.25, 0.55), (0.5, 0.78), (0.72, 0.88), (0.88, 0.74), (0.97, 0.4), (1, 0.03)]
        m.add(_spin(lambda u: curve(T, u), -1.05, 0.75, 70, 90), "red")
        for i in range(70):
            u = 0.08 + 0.8 * (i + 0.5) / 70
            a = i * 2.39996
            r = curve(T, u)
            m.add(_egg(0.045, (r * math.cos(a) * 1.0, r * math.sin(a) * 1.0, -1.05 + 1.8 * u), (0.8, 0.8, 1.4), (0, 0), 6), "yellow")
        for i in range(8):
            a = i * TAU / 8 + 0.2
            m.add(_leaf((0.05 * math.cos(a), 0.05 * math.sin(a), 0.74), (0.72 * math.cos(a), 0.72 * math.sin(a), 0.66 + 0.1 * math.sin(3 * i)), 0.16, 0.22), "green")
        m.add(limb([(0, 0, 0.7), (0.03, 0, 0.95), (0.13, 0, 1.12)], [0.05, 0.045, 0.06], 10), "green")
    elif kind == "cherries":
        for s, z in ((-1, -0.45), (1, -0.6)):
            def f(a, b, s=s, z=z):
                t = math.pi * a
                return s * 0.62 + 0.5 * math.sin(t) * math.cos(TAU * b), 0.5 * math.sin(t) * math.sin(TAU * b), z - 0.48 * math.cos(t) - (0.13 * math.exp(-(math.sin(t) / 0.3) ** 2) if a > 0.5 else 0)
            m.add(_net(f, 40, 60), "red")
            m.add(limb([(s * 0.62, 0, z + 0.3), (s * 0.52, 0, z + 0.75), (s * 0.3, 0, z + 1.2), (0.05, 0, 1.05)], [0.05, 0.045, 0.045, 0.06], 10), "green")
        m.add(_leaf((0.05, 0, 1.05), (0.95, -0.15, 1.12), 0.24, 0.16), "green")
    elif kind == "grapes":
        c = ch(["purple", "lime", "red"])
        for j in range(6):
            n = [1, 3, 5, 6, 7, 6][j]
            for i in range(n):
                a = (i + 0.5 * (j % 2)) * TAU / n + 0.3 * j
                r = 0.0 if n == 1 else 0.12 + 0.085 * n
                m.add(ball(0.26, (r * math.cos(a) + v(-0.03, 0.03), r * 0.75 * math.sin(a), -1.0 + j * 0.3 + v(-0.04, 0.04)), 16), c)
        m.add(limb([(0, 0, 0.6), (0, 0, 0.95), (0.12, 0, 1.2)], [0.06, 0.05, 0.075], 10), "brown")
        m.add(_leaf((0, 0, 0.85), (0.85, -0.3, 0.85), 0.34, 0.14), "green").add(_leaf((0, 0, 0.88), (-0.7, -0.3, 0.98), 0.27, 0.14), "green")
    elif kind == "pineapple":
        B = lambda z: 0.62 * math.sqrt(max(0.02, 1 - (z / 0.95) ** 2 * 0.8))
        m.add(_spin(lambda u: B(-0.8 + 1.6 * u) * (math.sin(math.pi * u) ** 0.25 if 0 < u < 1 else 0.01), -0.82, 0.82, 40, 60), "orange")
        for i in range(120):
            z = -0.76 + 1.5 * (i + 0.5) / 120
            a = i * 2.39996
            m.add(_shift(_tilt(ball(0.125, (0, 0, 0), 8, (1, 1, 0.95)), 0, 0), (B(z) * math.cos(a) * 1.0, B(z) * math.sin(a), z)), "yellow")
        for q, (n, L, z) in enumerate(((9, 0.62, 0.72), (8, 0.8, 0.8), (6, 0.95, 0.84), (3, 1.05, 0.86))):
            for i in range(n):
                a = i * TAU / n + q
                lean = 0.75 - 0.22 * q
                m.add(_leaf((0.1 * math.cos(a), 0.1 * math.sin(a), z), (L * lean * math.cos(a), L * lean * math.sin(a), z + L * (0.5 + 0.17 * q)), 0.12, 0.12), "green")
    elif kind in ("orange", "lemon"):
        c, g = ("orange", "orange") if kind == "orange" else ("yellow", "yellow")
        k = ch([8, 9, 10])
        W_ = lambda q: 1.0 + ((0.1 * math.cos(q) ** 2 + 0.2 * abs(math.cos(q)) ** 40) if kind == "lemon" else 0)
        half = _net(lambda a, b: (W_(TAU * b) * math.cos(TAU * b) * math.sin(math.pi / 2 * a) if a < 1 else W_(TAU * b) * math.cos(TAU * b), math.cos(math.pi / 2 * a) * 0.95, W_(TAU * b) * math.sin(TAU * b) * math.sin(math.pi / 2 * a)), 30, 120, True, False)
        m.add(half, c)

        def cut(u, b):
            if u > 0.95:
                return c
            if u > 0.86 or u < 0.07:
                return "cream"
            return "cream" if abs(((b * k) % 1) - 0.5) * TAU * u / k > math.pi * u / k - 0.02 else g
        m.add(_net(lambda a, b: (W_(TAU * b) * a * math.cos(TAU * b), -0.02 - (0.05 * math.sin(math.pi * min(1, a / 0.86)) * abs(math.sin(math.pi * b * k)) ** 0.5), W_(TAU * b) * a * math.sin(TAU * b)), 60, 240, True, False), cut)
        whole = _shift(_net(lambda a, b: (0.78 * W_(math.acos(max(-1, min(1, -math.cos(math.pi * a))))) * -math.cos(math.pi * a), 0.78 * math.sin(math.pi * a) * math.cos(TAU * b), 0.78 * math.sin(math.pi * a) * math.sin(TAU * b)), 50, 70), (0.7, 1.0, 0.4))
        m.add(whole, c)
        m.add(_leaf((0.8, 0.8, 1.1), (1.4, 0.4, 1.35), 0.2), "green")
        view = turn(v(0.1, 0.45), v(0.1, 0.3), v(-0.25, 0.25))
    elif kind == "melon":                                                     # a slice with seeds
        seeds = [(a, b) for a, n in ((0.42, 4), (0.62, 6), (0.78, 8)) for b in [(i + 0.5) / n for i in range(n)]]

        def skin(u, b):
            if u > 0.95:
                return "green"
            if u > 0.88:
                return "cream"
            for a, q in seeds:
                if math.hypot((u - a) * 1.0, (b - q) * math.pi * a * 1.6) < 0.042:
                    return "black"
            return "red"
        for y in (-0.2, 0.2):
            m.add(_net(lambda a, b, y=y: (1.3 * a * math.cos(math.pi * (1 + b)), y, 1.3 * a * math.sin(math.pi * (1 + b)) + 0.6), 70, 160, False, False), skin)
        m.add(_net(lambda a, b: (1.3 * math.cos(math.pi * (1 + b)), -0.2 + 0.4 * a, 1.3 * math.sin(math.pi * (1 + b)) + 0.6), 4, 90, False, False), lambda u, b: "green" if int(b * 30) % 3 else "lime")
        m.add(_net(lambda a, b: (-1.3 + 2.6 * b, -0.2 + 0.4 * a, 0.6), 4, 90, False, False), lambda u, b: "red" if 0.06 < b < 0.94 else "cream" if 0.03 < b < 0.97 else "green")
        view = turn(v(0.2, 0.5), v(0.15, 0.35), v(-0.35, 0.35))
    elif kind == "avocado":
        r = lambda t: 0.8 + 0.22 * math.cos(t) ** 2 * (1 if math.cos(t) > 0 else 0.1) - 0.1 * abs(math.sin(t)) * max(0, math.cos(t))
        P = lambda a, t: (r(t) * math.sin(t) * a, r(t) * 1.15 * math.cos(t) * a)
        m.add(_net(lambda a, b: (P(math.sin(math.pi / 2 * a), TAU * b)[0], 0.7 * math.cos(math.pi / 2 * a), P(math.sin(math.pi / 2 * a), TAU * b)[1]), 30, 120, True, False), "green")
        m.add(_net(lambda a, b: (P(a, TAU * b)[0], 0.0, P(a, TAU * b)[1]), 40, 120, True, False), lambda u, b: "green" if u > 0.95 else "lime" if u > 0.8 else "butter")
        m.add(_egg(0.36, (0, -0.06, -0.26), (1, 0.8, 1.05), (0, 0), 24), "brown")
        view = turn(v(0.1, 0.45), v(0.05, 0.25), v(-0.4, 0.4))
    else:                                                                     # a bowl of everything
        m.add(_spin(lambda u: 0.5 + 0.62 * math.sin(u * math.pi / 2) ** 0.8, -0.95, -0.15, 30, 90), lambda u, b: "white" if 0.72 < u < 0.84 else "blue")
        m.add(_spin(lambda u: 0.42 + 0.08 * (1 - u), -1.1, -0.93, 6, 60), "blue")
        for (x, y, z, r, c) in ((-0.5, -0.35, 0.1, 0.4, "red"), (0.3, -0.5, 0.06, 0.38, "orange"), (0.62, 0.2, 0.12, 0.4, "lime"), (-0.1, 0.35, 0.25, 0.42, "peach"), (0.1, -0.1, 0.5, 0.36, "red")):
            m.add(ball(r, (x, y, z), 26), c)
            m.add(limb([(x, y, z + r * 0.9), (x + 0.03, y, z + r * 1.25)], [0.03, 0.035], 8), "brown")
        Q = [(-0.95 + 0.5 * q, -0.15 - 0.12 * q, 0.35 + 0.55 * math.sin(q * 1.05)) for q in (0, 0.5, 1, 1.5, 2, 2.5, 3)]
        m.add(limb(Q, [0.06, 0.13, 0.17, 0.18, 0.17, 0.12, 0.05], 18)[:1], lambda u, b: "brown" if u < 0.05 or u > 0.95 else "yellow")
        for i in range(12):
            m.add(ball(0.15, (0.75 + v(-0.2, 0.2), -0.5 + v(-0.2, 0.2), 0.05 - 0.05 * i + v(0, 0.1)), 12), "purple")
        view = turn(v(-0.4, 0.4), v(0.25, 0.45), v(-0.08, 0.08))
    return m.done(view)


# ---------------------------------------------------------------- animals: all look towards us (-y)
BEASTS = ("frog", "duck", "snail", "octopus", "fish", "cat", "rabbit", "snake", "dino", "whale", "bird", "pig")


def _eyes(m, pts, r, pie=True, sq=(1, 0.8, 1.35), a=0.6, lid=None, iris="blue"):
    for p in pts:
        m.add(*eye(r, p, (0.05 * (1 if p[0] > 0 else -1), -1, 0.05), sq, iris, a if pie else None, lid, 0.27 if pie else 0.3))


def beast(kind, rng):
    v, ch = rng.uniform, rng.choice
    m = Make(0.022)
    view = turn(v(0.2, 0.6) * ch([-1, 1]), v(0.1, 0.3))
    pie = v(0.3, 0.9)
    if kind == "frog":
        c = ch(["lime", "green", "blue", "orange"])
        belly = lambda u, b: "cream" if 0.62 < b < 0.88 and u < 0.86 else c
        m.add(_egg(0.72, (0, 0.12, -0.25), (1.05, 0.95, 0.92), (0, 0), 30), belly)
        m.add(_egg(0.66, (0, -0.2, 0.42), (1.2, 0.95, 0.68), (0, 0), 34), lambda u, b: "cream" if u < 0.42 and 0.52 < b < 0.98 else "red" if u < 0.465 and 0.52 < b < 0.98 else c)
        for s in (-1, 1):
            m.add(ball(0.25, (s * 0.4, -0.16, 0.86), 18), c)
            m.add(*eye(0.21, (s * 0.41, -0.26, 0.89), (0.1 * s, -1, 0.1), (1, 1, 1), pie=pie, size=0.3))
            m.add(_egg(0.42, (s * 0.74, 0.22, -0.5), (0.62, 1.0, 0.82), (0.3, 0.1), 20), c)
            m.add(limb([(s * 0.8, -0.1, -0.78), (s * 0.95, -0.42, -0.86), (s * 1.02, -0.62, -0.88)], [0.12, 0.11, 0.14], 14), c)
            m.add(limb([(s * 0.42, -0.38, -0.1), (s * 0.5, -0.62, -0.45), (s * 0.46, -0.72, -0.84)], [0.17, 0.12, 0.13], 14), c)
            for q in (-0.16, 0, 0.16):
                m.add(ball(0.075, (s * 0.46 + q, -0.86, -0.88), 8), "orange" if c != "orange" else "red").add(ball(0.075, (s * 1.03 + q, -0.76, -0.88), 8), "orange" if c != "orange" else "red")
        for i in range(7):
            a = v(0, TAU)
            m.add(_egg(0.1, (0.5 * math.cos(a), 0.55 + v(-0.2, 0.1), 0.4 * math.sin(a)), (1, 0.6, 1), (0, 0), 8), "green" if c == "lime" else "lime")
    elif kind == "duck":
        c = ch(["yellow", "yellow", "white", "pink"])
        m.add(_net(lambda a, b: ((0.78 * math.sin(math.pi * a) ** 0.8) * math.cos(TAU * b), -0.95 + 1.9 * a, -0.42 + 0.58 * math.sin(math.pi * a) ** 0.8 * math.sin(TAU * b) + 0.75 * max(0, a - 0.6) ** 1.4 * 1.6), 50, 60), c)
        m.add(ball(0.56, (0, -0.5, 0.56), 30), c)
        for s in (-1, 1):
            m.add(_egg(0.42, (s * 0.72, 0.1, -0.3), (0.3, 1.1, 0.7), (-0.3, 0), 18), c)
        m.add(_egg(0.27, (0, -1.02, 0.5), (1.15, 1.0, 0.34), (0.12, 0), 18), "orange").add(_egg(0.23, (0, -0.96, 0.38), (1.05, 0.95, 0.32), (-0.15, 0), 18), "red")
        _eyes(m, [(-0.24, -0.92, 0.78), (0.24, -0.92, 0.78)], 0.15, a=pie)
        if rng.random() < 0.5:
            m.add(_shift(_tilt(_spin(lambda u: max(0.005, 0.24 * (1 - u)), 0, 0.6, 20, 40), 0.1, 0.15), (0.05, -0.45, 1.06)), lambda u, b: "red" if int(u * 5) % 2 else "blue").add(ball(0.09, (0.14, -0.51, 1.66), 10), "white")
        view = turn(v(0.45, 0.85) * ch([-1, 1]), v(0.12, 0.3))
    elif kind == "snail":
        c, s2 = ch([("orange", "red"), ("pink", "purple"), ("blue", "yellow"), ("green", "orange")])
        K = 2.4

        def sh(a, b):
            t = a * TAU * K
            g = math.exp(0.15 * (t - TAU * K))
            q = 0.44 * g
            return (0.62 * math.sin(TAU * b) * g * 0.8 + 0.3 * (1 - g) * 0, 0.18 + (0.6 * g + q * math.cos(TAU * b)) * math.cos(t + 2.4), 0.25 + (0.6 * g + q * math.cos(TAU * b)) * math.sin(t + 2.4))
        m.add(_net(sh, 200, 40, True, False), lambda u, b: s2 if int(u * 30) % 3 == 0 else c)
        m.add(limb([(0, 1.35, -0.86), (0, 0.8, -0.78), (0, 0.0, -0.74), (0, -0.7, -0.68), (0, -1.05, -0.3), (0, -1.15, 0.05)], [0.07, 0.2, 0.28, 0.26, 0.22, 0.26], 22), "cream")
        for s in (-1, 1):
            m.add(limb([(s * 0.12, -1.15, 0.2), (s * 0.2, -1.22, 0.5), (s * 0.26, -1.26, 0.72)], [0.06, 0.05, 0.06], 10), "cream")
            m.add(*eye(0.15, (s * 0.27, -1.28, 0.84), (0.1 * s, -1, 0.05), (1, 1, 1.15), pie=pie, size=0.3))
        view = turn(v(0.7, 1.1) * ch([-1, 1]), v(0.1, 0.25))
    elif kind == "octopus":
        c = ch(["purple", "red", "orange", "pink", "blue"])
        m.add(_net(lambda a, b: (0.72 * math.sin(math.pi * a) ** 0.8 * (1 + 0.12 * a) * math.cos(TAU * b), 0.68 * math.sin(math.pi * a) ** 0.8 * (1 + 0.12 * a) * math.sin(TAU * b), 0.45 - 0.85 * math.cos(math.pi * a)), 50, 60), c)
        for i in range(8):
            a = i * TAU / 8 + 0.2
            w, L, up = v(-0.7, 0.7), v(1.0, 1.35), v(0.1, 0.6)
            P = [(0.35 * math.cos(a), 0.35 * math.sin(a), -0.15), (0.62 * math.cos(a), 0.62 * math.sin(a), -0.55), (0.95 * math.cos(a + w * 0.3), 0.95 * math.sin(a + w * 0.3), -0.78), (L * math.cos(a + w * 0.7), L * math.sin(a + w * 0.7), -0.62), (L * 1.05 * math.cos(a + w), L * 1.05 * math.sin(a + w), -0.62 + up), (L * 0.86 * math.cos(a + w * 1.1), L * 0.86 * math.sin(a + w * 1.1), -0.5 + up)]
            m.add(limb(P, [0.25, 0.22, 0.18, 0.14, 0.1, 0.07], 18), c)
            for q in range(5):
                p, r = P[1 + q // 2] if q % 2 == 0 else tuple((x + y) / 2 for x, y in zip(P[1 + q // 2], P[2 + q // 2])), 0.05
                m.add(ball(r, (p[0] * 1.02, p[1] * 1.02 - 0.12, p[2] - 0.1), 7), "cream")
        _eyes(m, [(-0.27, -0.62, 0.42), (0.27, -0.62, 0.42)], 0.2, a=pie)
        m.add(limb([(-0.16, -0.72, 0.05), (0, -0.76, -0.02), (0.16, -0.72, 0.05)], [0.03, 0.035, 0.03], 10), "black")
        for _ in range(6):
            a, z = v(0, TAU), v(0.7, 1.15)
            r = 0.72 * math.sin(math.acos(max(-1, min(1, (0.45 - z) / 0.85)))) ** 0.8 * 1.08
            m.add(_egg(0.11, (r * math.cos(a), r * 0.95 * math.sin(a), z), (1, 1, 0.8), (0, 0), 8), "cream")
    elif kind == "fish":
        c, s2 = ch([("orange", "white"), ("blue", "yellow"), ("pink", "purple"), ("lime", "blue"), ("yellow", "black")])
        B = lambda a: math.sin(math.pi * min(1, a * 1.02)) ** 0.62
        m.add(_net(lambda a, b: (0.42 * B(a) * math.cos(TAU * b), -1.0 + 1.8 * a, 0.78 * B(a) * math.sin(TAU * b)), 60, 70), lambda u, b: s2 if 0.3 < u < 0.4 or 0.62 < u < 0.7 else c)
        for s in (-1, 1):
            m.add(_net(lambda a, b, s=s: (0.07 * math.sin(TAU * b) * (1 - a * 0.6), 0.72 + 0.75 * a + 0.14 * math.cos(TAU * b) * (1 - a), s * (0.05 + 0.62 * a ** 0.8) + 0.24 * math.cos(TAU * b) * math.sin(math.pi * min(1, a * 0.9 + 0.1))), 16, 30), s2)
            m.add(_egg(0.3, (s * 0.42, -0.1, -0.12), (0.2, 0.9, 0.6), (0.5, s * 0.5), 14), s2)
            m.add(*eye(0.2, (s * 0.3, -0.62, 0.2), (s * 1.0, -0.65, 0.1), (1, 1, 1), pie=pie, size=0.3))
        m.add(_net(lambda a, b: (0.06 * math.sin(TAU * b), -0.35 + 1.0 * a + 0.1 * math.cos(TAU * b), 0.62 + 0.45 * math.sin(math.pi * a) ** 0.7 * (1 - 0.4 * a) + 0.2 * math.cos(TAU * b)), 24, 24), s2)
        m.add(_shift(_tilt(ring(0.13, 0.055, 30, 10), math.pi / 2 - 0.1, 0), (0, -1.0, -0.12)), "red")
        for i in range(5):
            m.add(ball(v(0.05, 0.12), (v(-0.2, 0.3), -1.25 - 0.1 * i, 0.25 + 0.22 * i), 10), "blue" if c != "blue" else "white")
        view = turn(v(0.9, 1.25) * ch([-1, 1]), v(0.0, 0.2), v(-0.15, 0.15))
    elif kind == "cat":
        c, s2 = ch([("orange", "red"), ("black", "white"), ("white", "orange"), ("grey", "black"), ("cream", "brown")])
        m.add(_net(lambda a, b: ((0.62 - 0.22 * a ** 1.5) * math.sin(math.pi * min(1, a * 0.8 + 0.14)) ** 0.6 * math.cos(TAU * b), 0.18 - 0.18 * a + (0.62 - 0.26 * a) * math.sin(math.pi * min(1, a * 0.8 + 0.14)) ** 0.6 * math.sin(TAU * b), -1.05 + 1.35 * a), 50, 60), lambda u, b: "white" if 0.66 < b < 0.84 and u > 0.3 else s2 if int(u * 11) % 2 and 0.05 < b < 0.45 else c)
        m.add(_egg(0.56, (0, -0.24, 0.56), (1.12, 0.92, 0.9), (0, 0), 34), lambda u, b: "white" if u < 0.45 and 0.66 < b < 0.84 else s2 if u > 0.72 and int(b * 24) % 3 == 0 and 0.6 < b < 0.9 else c)
        for s in (-1, 1):
            E = _spin(lambda u: max(0.005, 0.25 * (1 - u) ** 0.8), 0, 0.46, 18, 30)
            m.add(_shift(_tilt([([[(p[0], p[1] * 0.55, p[2]) for p in row] for row in R], w, k) for R, w, k in E], 0.05, 0.32 * s), (s * 0.33, -0.2, 0.92)), lambda u, b: "pink" if 0.6 < b < 0.9 and u < 0.75 else c)
            m.add(limb([(s * 0.25, -0.5, -0.25), (s * 0.25, -0.62, -0.65), (s * 0.24, -0.68, -0.98)], [0.17, 0.14, 0.15], 16), c)
            m.add(_egg(0.17, (s * 0.24, -0.78, -1.0), (1, 1.2, 0.72), (0, 0), 14), "white")
            m.add(_egg(0.36, (s * 0.5, -0.05, -0.8), (0.75, 1.1, 0.85), (0, 0), 18), c)
            m.add(_egg(0.13, (s * 0.12, -0.74, 0.4), (1, 0.8, 0.8), (0, 0), 12), "white")
        m.add(ball(0.065, (0, -0.84, 0.5), 10, (1.2, 0.8, 0.8)), "pink")
        _eyes(m, [(-0.24, -0.67, 0.68), (0.24, -0.67, 0.68)], 0.155, a=pie)
        m.add(limb([(0.3, 0.5, -0.95), (0.85, 0.35, -1.0), (1.05, 0.1, -0.6), (0.92, 0.05, -0.15), (1.1, 0.0, 0.15)], [0.13, 0.13, 0.12, 0.115, 0.11], 16)[:1] + ball(0.11, (1.1, 0, 0.15), 12), lambda u, b: s2 if int(u * 12) % 2 else c)
        view = turn(v(0.1, 0.45) * ch([-1, 1]), v(0.06, 0.25))
    elif kind == "rabbit":
        c = ch(["white", "pink", "brown", "grey", "blue"])
        m.add(_egg(0.62, (0, 0.15, -0.5), (1, 0.95, 1.0), (0, 0), 30), lambda u, b: "white" if 0.6 < b < 0.9 and u < 0.8 else c)
        m.add(_egg(0.52, (0, -0.15, 0.4), (1.05, 0.95, 0.95), (0, 0), 30), c)
        for s in (-1, 1):
            t = v(0.05, 0.3) * s
            L = [(s * 0.2, -0.1, 0.75), (s * 0.27 + t * 0.4, -0.08, 1.15), (s * 0.3 + t * 1.0, -0.12, 1.55), (s * 0.32 + t * 1.6, -0.2, 1.8)]
            m.add(limb(L, [0.13, 0.18, 0.16, 0.08], 20), c)
            m.add(limb([(p[0], p[1] - 0.09, p[2]) for p in L[:3]], [0.06, 0.115, 0.08], 14), "pink" if c != "pink" else "red")
            m.add(_egg(0.17, (s * 0.13, -0.62, 0.26), (1, 0.8, 0.8), (0, 0), 14), "white")
            m.add(_egg(0.28, (s * 0.42, -0.42, -0.98), (0.75, 1.5, 0.62), (0, 0), 18), c)
            m.add(limb([(s * 0.45, -0.25, -0.2), (s * 0.42, -0.62, -0.32), (s * 0.18, -0.72, -0.3)], [0.13, 0.12, 0.13], 14), c)
            m.add(_egg(0.07, (s * 0.055, -0.72, 0.1), (0.8, 0.5, 1.3), (0, 0), 8), "white")
        m.add(ball(0.07, (0, -0.76, 0.35), 10, (1.2, 0.8, 0.8)), "red")
        _eyes(m, [(-0.22, -0.58, 0.55), (0.22, -0.58, 0.55)], 0.15, a=pie)
        if rng.random() < 0.6:
            m.add(_tilt(_shift(_spin(lambda u: max(0.01, 0.13 * math.sin(math.pi * (0.5 * u + 0.5)) ** 0.7 if u < 1 else 0.01), 0, 0.7, 24, 24), (0, 0, 0)), math.pi * 0.62, 0), "orange") if False else m.add(limb([(-0.38, -0.86, -0.52), (0, -0.84, -0.3), (0.38, -0.8, -0.05)], [0.035, 0.1, 0.15], 16), "orange")
            for q in (-0.12, 0, 0.12):
                m.add(_leaf((0.42, -0.8, 0.0), (0.66 + q, -0.8 + q, 0.34 - q), 0.05, 0.1), "green")
    elif kind == "snake":
        c, s2 = ch([("green", "yellow"), ("red", "black"), ("purple", "pink"), ("orange", "cream"), ("blue", "lime")])
        P, r = [], []
        n = 26
        for i in range(n):
            t = i / (n - 1)
            if t < 0.68:
                a, q = t / 0.68 * TAU * 2.3, t / 0.68
                P.append((0.95 * (1 - 0.35 * q) * math.cos(a), 0.95 * (1 - 0.35 * q) * math.sin(a), -0.95 + 0.62 * q))
                r.append(0.05 + 0.2 * min(1, q * 2.2))
            else:
                q = (t - 0.68) / 0.32
                e = P[17] if len(P) > 17 else P[-1]
                P.append((e[0] * (1 - q) ** 1.5 + 0.22 * math.sin(q * 5), e[1] * (1 - q) ** 1.5 - 0.5 * q ** 2, -0.3 + 1.35 * q))
                r.append(0.24 - 0.05 * q)
        m.add(limb(P, r, 26)[:1], lambda u, b: s2 if int(u * 46) % 2 else c).add(ball(0.05, P[0], 8), c)
        h = P[-1]
        m.add(_egg(0.3, (h[0], h[1] - 0.12, h[2] + 0.06), (1.05, 1.35, 0.75), (0.15, 0), 26), c)
        for s in (-1, 1):
            m.add(*eye(0.14, (h[0] + s * 0.19, h[1] - 0.22, h[2] + 0.24), (0.2 * s, -1, 0.1), (1, 1, 1.2), pie=pie, size=0.3))
            m.add(limb([(h[0], h[1] - 0.72, h[2] - 0.06), (h[0] + s * 0.03, h[1] - 0.86, h[2] - 0.08), (h[0] + s * 0.1, h[1] - 0.98, h[2] - 0.02)], [0.022, 0.022, 0.018], 8), "red")
        m.add(limb([(h[0], h[1] - 0.45, h[2] - 0.02), (h[0], h[1] - 0.72, h[2] - 0.06)], [0.025, 0.022], 8), "red")
        view = turn(v(0.2, 0.6) * ch([-1, 1]), v(0.25, 0.42))
    elif kind == "dino":
        c, s2 = ch([("green", "orange"), ("blue", "pink"), ("purple", "yellow"), ("orange", "blue"), ("lime", "purple")])
        P = [(0, 1.75, -0.55), (0, 1.35, -0.45), (0, 0.9, -0.25), (0, 0.4, -0.08), (0, -0.1, -0.05), (0, -0.5, 0.15), (0, -0.78, 0.55), (0, -0.92, 1.0), (0, -1.08, 1.3)]
        r = [0.04, 0.12, 0.28, 0.5, 0.52, 0.34, 0.22, 0.18, 0.2]
        m.add(limb(P, r, 36), lambda u, b: c)
        m.add(_egg(0.26, (0, -1.24, 1.36), (0.95, 1.35, 0.8), (-0.1, 0), 24), c)
        for s in (-1, 1):
            for y in (0.42, -0.3):
                m.add(limb([(s * 0.32, y, -0.25), (s * 0.4, y - 0.03, -0.65), (s * 0.4, y - 0.03, -0.98)], [0.25, 0.18, 0.19], 18), c)
                for q in (-0.1, 0, 0.1):
                    m.add(ball(0.055, (s * 0.4 + q, y - 0.21, -1.08), 7), "white")
            m.add(*eye(0.13, (s * 0.17, -1.22, 1.52), (0.75 * s, -0.8, 0.1), (1, 1, 1.15), pie=pie, size=0.3))
        for i in range(9):                                                    # plates down the back
            t = 0.12 + i * 0.095
            k = t * (len(P) - 1)
            a = int(k)
            p = tuple(P[a][q] + (P[a + 1][q] - P[a][q]) * (k - a) for q in range(3))
            rr = r[a] + (r[a + 1] - r[a]) * (k - a)
            d = [P[a + 1][q] - P[a][q] for q in range(3)]
            L = math.hypot(*d)
            n_ = (0, d[2] / L, -d[1] / L)
            s = 0.1 + 0.13 * math.sin(math.pi * min(1, t))
            m.add(_net(lambda A, B, p=p, n_=n_, s=s, rr=rr, d=d, L=L: tuple(p[q] + n_[q] * (rr * 0.9 + s * 1.9 * A) + d[q] / L * s * 1.15 * (1 - A) ** 0.8 * math.cos(TAU * B) + (0.06 * (1 - A) * math.sin(TAU * B) if q == 0 else 0) for q in range(3)), 10, 20), s2)
        for _ in range(9):
            y, a = v(-0.2, 0.8), v(-0.6, 0.6)
            s = ch([-1, 1])
            m.add(_egg(0.1, (s * 0.49 * math.cos(a), y, -0.08 + 0.49 * math.sin(a)), (0.5, 1, 1), (0, 0), 8), s2)
        view = turn(v(0.75, 1.15) * ch([-1, 1]), v(0.06, 0.24))
    elif kind == "whale":
        c = ch(["blue", "blue", "purple", "grey"])
        m.add(_net(lambda a, b: ((0.82 * math.sin(math.pi * min(0.97, max(0.0005, a ** 0.9))) ** 0.6 * (1 - 0.35 * a)) * math.cos(TAU * b), -1.05 + 2.2 * a, (0.75 * math.sin(math.pi * min(0.97, max(0.0005, a ** 0.9))) ** 0.6 * (1 - 0.45 * a)) * math.sin(TAU * b) + 0.75 * max(0, a - 0.55) ** 1.5 * 2), 60, 90), lambda u, b: ("white" if int(b * 60) % 3 else c) if 0.58 < b < 0.92 and u < 0.7 else c)
        for s in (-1, 1):
            m.add(_net(lambda a, b, s=s: (s * (0.02 + 0.68 * a), 1.08 + 0.3 * a ** 1.5 + 0.2 * math.cos(TAU * b) * math.sin(math.pi * min(1, a * 0.85 + 0.15)) ** 0.7, 0.42 + 0.62 * a + 0.13 * math.sin(TAU * b) * (1 - 0.7 * a)), 18, 26), c)
            m.add(_egg(0.38, (s * 0.8, -0.05, -0.36), (0.8, 0.5, 0.2), (0.2, 0.5 * s), 16), c)
            m.add(*eye(0.13, (s * 0.66, -0.6, 0.2), (s, -0.65, 0.05), (1, 1, 1.1), pie=pie, size=0.32))
        for a in (-0.5, -0.17, 0.17, 0.5):                                    # the spout
            m.add(limb([(0, -0.35, 0.7), (0.25 * a, -0.35, 1.05), (0.8 * a, -0.35, 1.3), (1.15 * a, -0.35, 1.18)], [0.055, 0.06, 0.075, 0.1], 12), "white" if c == "blue" else "blue")
        view = turn(v(0.5, 0.95) * ch([-1, 1]), v(0.1, 0.25))
    elif kind == "bird":
        c, s2 = ch([("red", "yellow"), ("blue", "white"), ("yellow", "orange"), ("pink", "purple"), ("green", "red")])
        m.add(_egg(0.66, (0, 0.05, -0.15), (0.95, 1.05, 1.1), (0.15, 0), 34), lambda u, b: s2 if 0.6 < b < 0.9 and u < 0.68 else c)
        for s in (-1, 1):
            m.add(_egg(0.46, (s * 0.6, 0.18, -0.18), (0.26, 0.95, 0.62), (-0.55, 0), 20), s2)
            m.add(limb([(s * 0.22, 0, -0.75), (s * 0.22, 0, -1.15)], [0.045, 0.04], 10), "orange")
            for q in (-0.35, 0, 0.35):
                m.add(limb([(s * 0.22, 0, -1.15), (s * 0.22 + 0.26 * math.sin(q), -0.26 * math.cos(q), -1.18)], [0.045, 0.04], 8), "orange")
        for q in (-0.24, 0, 0.24):
            m.add(limb([(q * 0.4, 0.6, -0.3), (q * 0.8, 1.0, -0.42), (q * 1.2, 1.4, -0.46)], [0.12, 0.12, 0.1], 14), s2 if q else c)
            m.add(limb([(q * 0.3, 0.0, 0.52), (q * 0.7, 0.05, 0.8), (q * 1.1, 0.12, 0.98)], [0.05, 0.065, 0.075], 10), s2)
        m.add(_net(lambda a, b: (0.17 * (1 - a) ** 0.8 * math.cos(TAU * b), -0.58 - 0.5 * a, 0.2 + 0.15 * (1 - a) ** 0.8 * math.sin(TAU * b) - 0.08 * a * a), 16, 30), "orange")
        _eyes(m, [(-0.25, -0.52, 0.38), (0.25, -0.52, 0.38)], 0.17, a=pie)
        view = turn(v(0.3, 0.75) * ch([-1, 1]), v(0.05, 0.22))
    else:
        c = ch(["pink", "pink", "peach"])
        m.add(_egg(0.72, (0, 0.3, -0.15), (0.95, 1.2, 0.9), (0, 0), 34), c)
        m.add(ball(0.52, (0, -0.48, 0.12), 30), c)
        m.add(_net(lambda a, b: (0.23 * (min(1, a * 1.0) if a > 0 else 0) * math.cos(TAU * b) if a <= 0.5 and False else 0.23 * (1 if a < 0.7 else (1 - a) / 0.3 * 0.999 + 0.001) * math.cos(TAU * b), -0.85 - 0.26 * min(1, a / 0.7), 0.05 + 0.18 * (1 if a < 0.7 else (1 - a) / 0.3 * 0.999 + 0.001) * math.sin(TAU * b)), 20, 40, True, False), "red" if c == "pink" else "pink")
        for s in (-1, 1):
            m.add(_egg(0.05, (s * 0.08, -1.11, 0.05), (0.8, 0.5, 1.3), (0, 0), 8), "black")
            m.add(_shift(_tilt(_spin(lambda u: max(0.005, 0.18 * (1 - u) ** 0.7), 0, 0.36, 14, 24), 0.5, 0.35 * s), (s * 0.3, -0.42, 0.52)), c)
            for y in (-0.2, 0.75):
                m.add(limb([(s * 0.38, y, -0.5), (s * 0.4, y, -0.82), (s * 0.4, y, -0.92)], [0.2, 0.15, 0.15], 16), c).add(ball(0.155, (s * 0.4, y - 0.01, -0.98), 12, (1, 1, 0.6)), "brown")
        _eyes(m, [(-0.2, -0.88, 0.32), (0.2, -0.88, 0.32)], 0.13, a=pie)
        m.add(limb([(0, 1.12, 0.05), (0.12, 1.28, 0.12), (0.0, 1.38, 0.2), (-0.12, 1.34, 0.08), (0.02, 1.46, 0.0)], [0.055, 0.05, 0.05, 0.045, 0.03], 10), c)
        view = turn(v(0.4, 0.85) * ch([-1, 1]), v(0.1, 0.26))
    return m.done(view)


# ---------------------------------------------------------------- snacks
SNACKS = ("cone", "burger", "donut", "hotdog", "cupcake", "coffee", "sushi", "pop", "fries", "pizza")


def snack(kind, rng):
    v, ch = rng.uniform, rng.choice
    m = Make(0.012)
    view = turn(v(-0.5, 0.5), v(0.18, 0.42), v(-0.18, 0.18))
    spr = ["red", "blue", "yellow", "green", "white", "purple"]

    def drip(r0, z0, c, n, R=1.0):
        for i in range(n):
            a, L = i * TAU / n + v(-0.12, 0.12), v(0.1, 0.36)
            x, y = r0 * math.cos(a), r0 * math.sin(a)
            m.add(limb([(x * 0.94, y * 0.94, z0 + 0.08), (x * R, y * R, z0 - L * 0.5), (x * R, y * R, z0 - L)], [0.1, 0.085, 0.1], 12), c)
    if kind == "cone":
        m.add(_spin(lambda u: 0.02 + 0.56 * u, -1.45, 0.0, 60, 100), lambda u, b: "brown" if min((u * 9 + b * 12) % 1, (u * 9 - b * 12) % 1) < 0.16 else "wafer")
        m.add(_shift(ring(0.56, 0.075, 60, 14), (0, 0, 0)), "wafer")
        n = ch([1, 2, 3])
        F_ = rng.sample(["pink", "cream", "brown", "mint", "yellow", "purple", "red"], n)
        for i in range(n):
            r = 0.62 - 0.07 * i
            z = 0.34 + i * 0.72
            m.add(ball(r, (v(-0.04, 0.04), v(-0.04, 0.04), z), 30), F_[i])
            m.add(_net(lambda a, b, r=r, z=z: ((r * 0.98 + 0.1 * math.cos(TAU * b) + 0.03 * math.sin(13 * TAU * a)) * math.cos(TAU * a), (r * 0.98 + 0.1 * math.cos(TAU * b) + 0.03 * math.sin(13 * TAU * a)) * math.sin(TAU * a), z - r * 0.32 + 0.09 * math.sin(TAU * b)), 120, 14), F_[i])
            if i == 0:
                drip(0.6, 0.06, F_[0], 8)
        top = 0.34 + (n - 1) * 0.72 + 0.62 - 0.07 * (n - 1)
        m.add(ball(0.17, (0.02, -0.03, top + 0.08), 16), "red").add(limb([(0.02, -0.03, top + 0.2), (0.08, 0, top + 0.42), (0.2, 0, top + 0.55)], [0.02, 0.018, 0.022], 8), "green")
        for i in range(26):
            a, t = v(0, TAU), v(0.1, 0.95)
            r = 0.62 - 0.07 * (n - 1)
            p = (r * math.sin(t) * math.cos(a), r * math.sin(t) * math.sin(a), 0.34 + (n - 1) * 0.72 + r * math.cos(t))
            q = v(0, TAU)
            m.add(limb([p, (p[0] + 0.1 * math.cos(q), p[1] + 0.1 * math.sin(q), p[2] - 0.02)], [0.028, 0.028], 7), ch(spr))
        view = turn(v(-0.5, 0.5), v(0.05, 0.25), v(-0.3, 0.3))
    elif kind == "burger":
        disc = lambda r, z, h, e=0.35: _net(lambda a, b: (r * max(0.003, math.sin(math.pi * a)) ** e * math.cos(TAU * b), r * max(0.003, math.sin(math.pi * a)) ** e * math.sin(TAU * b), z - h / 2 * math.cos(math.pi * a)), 24, 80)
        z = -0.75
        m.add(disc(1.0, z, 0.42), "wafer")
        z += 0.3
        ruff = lambda z, c, r=1.06: m.add(_net(lambda a, b: ((0.3 + (r - 0.3) * a) * math.cos(TAU * b), (0.3 + (r - 0.3) * a) * math.sin(TAU * b), z + 0.09 * a ** 3 * math.sin(13 * TAU * b) - 0.05 * a), 12, 220, True, False), c)
        for i in range(ch([1, 1, 2])):
            m.add(disc(1.0, z + 0.08, 0.32, 0.25), "brown")
            z += 0.26
            t = v(0, 1)
            m.add(_net(lambda a, b, z=z, t=t: (lambda x, y: (x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t), z + 0.03 - 0.5 * max(0, math.hypot(x, y) - 0.98) ** 1.1 * 1.4))((a - 0.5) * 1.95, (b - 0.5) * 1.95), 40, 40, False, False), "yellow")
            z += 0.07
        for i in range(3):
            a = i * TAU / 3 + 0.4
            m.add(_shift(disc(0.5, z + 0.03, 0.13, 0.25), (0.48 * math.cos(a), 0.48 * math.sin(a), 0)), "red")
        z += 0.13
        ruff(z, "lime")
        z += 0.05
        m.add(_net(lambda a, b: (1.04 * math.cos(math.pi / 2 * a) ** 0.55 * math.cos(TAU * b), 1.04 * math.cos(math.pi / 2 * a) ** 0.55 * math.sin(TAU * b), z + 0.7 * math.sin(math.pi / 2 * a)), 40, 90), "wafer")
        m.add(_shift(ring(0.96, 0.08, 80, 12), (0, 0, z)), "wafer")
        for i in range(60):
            t, a = math.sqrt((i + 0.5) / 60) * 1.05, i * 2.39996
            r = 1.04 * math.sin(t) ** 0.9 if t < 1.2 else 1
            m.add(_egg(0.045, (r * 0.92 * math.cos(a), r * 0.92 * math.sin(a), z + 0.7 * math.cos(t) ** 0.9 + 0.045), (1.5, 0.8, 0.7), (0, 0), 6), "cream")
        view = turn(v(-0.5, 0.5), v(0.18, 0.32), v(-0.08, 0.08))
    elif kind == "donut":
        c = ch(["pink", "brown", "blue", "white", "mint", "purple"])
        k = [(ch([3, 4, 5]), v(0, 6)), (7, v(0, 6)), (11, v(0, 6))]
        m.add(ring(0.72, 0.4, 100, 40), "wafer")
        W_ = lambda a: 0.07 * math.sin(k[0][0] * TAU * a + k[0][1]) + 0.08 * math.sin(k[1][0] * TAU * a + k[1][1]) + 0.05 * math.sin(k[2][0] * TAU * a + k[2][1])
        m.add(_net(lambda a, b: (lambda q: ((0.72 + 0.445 * math.cos(q)) * math.cos(TAU * a), (0.72 + 0.445 * math.cos(q)) * math.sin(TAU * a), 0.445 * math.sin(q)))(-0.35 - W_(a) * 2.4 + (math.pi + 0.6 + 2.6 * W_(a) + W_(a + 0.3)) * b), 160, 30, False, False), c)
        for i in range(80):
            a, q = i * 2.39996, v(0.25, math.pi - 0.2)
            R_, z = 0.72 + 0.46 * math.cos(q), 0.46 * math.sin(q)
            e = v(0, TAU)
            m.add(limb([(R_ * math.cos(a), R_ * math.sin(a), z), (R_ * math.cos(a) + 0.12 * math.cos(e), R_ * math.sin(a) + 0.12 * math.sin(e), z)], [0.032, 0.032], 7), ch([x for x in spr if x != c]))
        view = turn(v(-0.5, 0.5), v(0.6, 1.0), v(-0.3, 0.3))
    elif kind == "hotdog":
        for s in (-1, 1):
            m.add(limb([(-1.15, s * 0.3, -0.06), (-0.6, s * 0.34, -0.1), (0, s * 0.35, -0.1), (0.6, s * 0.34, -0.1), (1.15, s * 0.3, -0.06)], [0.3, 0.36, 0.37, 0.36, 0.3], 26), "wafer")
        m.add(limb([(-1.45, 0, 0.26), (-0.7, 0, 0.18), (0, 0, 0.16), (0.7, 0, 0.18), (1.45, 0, 0.26)], [0.2, 0.25, 0.25, 0.25, 0.2], 26), "red")
        m.add(limb([(-1.25 + 0.155 * i, 0.13 * (1 if i % 2 else -1), 0.44 + (0.02 if abs(i - 8) < 6 else 0.05)) for i in range(17)], [0.05] * 17, 12), "yellow")
        view = turn(v(-0.35, 0.35), v(0.45, 0.75), v(-0.35, 0.35))
    elif kind == "cupcake":
        c, w = ch(["pink", "cream", "mint", "brown", "purple", "blue"]), ch(["red", "blue", "yellow", "purple", "green"])
        m.add(_net(lambda a, b: ((0.6 + 0.24 * a) * (1 + 0.035 * math.cos(22 * TAU * b)) * math.cos(TAU * b), (0.6 + 0.24 * a) * (1 + 0.035 * math.cos(22 * TAU * b)) * math.sin(TAU * b), -1.05 + 0.85 * a), 14, 264, True, False), lambda u, b: w if int(b * 22 + 0.5) % 2 else "white")
        K = 3.4
        m.add(_net(lambda a, b: (lambda t, g: (g * (0.62 + 0.42 * math.cos(TAU * b)) * math.cos(t), g * (0.62 + 0.42 * math.cos(TAU * b)) * math.sin(t), -0.12 + 1.15 * a ** 0.9 + g * 0.34 * math.sin(TAU * b)))(a * TAU * K, 0.98 * (1 - a) ** 0.8 + 0.05), 260, 26, True, False), c)
        m.add(ball(0.2, (0, 0, 1.1), 18), "red").add(limb([(0, 0, 1.26), (0.05, 0, 1.45), (0.16, 0, 1.58)], [0.02, 0.018, 0.022], 8), "green")
        for i in range(46):
            a, u = i * 2.39996, v(0.02, 0.8)
            r = 0.98 * (1 - u) ** 0.8 * 1.0 + 0.03
            e = v(0, TAU)
            p = (r * math.cos(a), r * math.sin(a), 0.0 + 1.1 * u)
            m.add(limb([p, (p[0] + 0.1 * math.cos(e), p[1] + 0.1 * math.sin(e), p[2] + 0.03)], [0.028, 0.028], 7), ch([x for x in spr if x != c]))
        view = turn(v(-0.5, 0.5), v(0.12, 0.32), v(-0.15, 0.15))
    elif kind == "coffee":
        c = ch(["red", "blue", "yellow", "green", "pink", "white"])
        s2 = ch([x for x in ("white", "yellow", "pink", "blue") if x != c])
        m.add(_net(lambda a, b: ((0.52 + 0.24 * math.sin(math.pi / 2 * a) ** 0.6) * math.cos(TAU * b), (0.52 + 0.24 * math.sin(math.pi / 2 * a) ** 0.6) * math.sin(TAU * b), -0.8 + 1.15 * a), 40, 80, True, False), lambda u, b: s2 if 0.45 < u < 0.62 or 0.68 < u < 0.72 else c)
        m.add(_shift(ring(0.73, 0.045, 80, 12), (0, 0, 0.35)), c)
        m.add(_net(lambda a, b: (0.7 * a * math.cos(TAU * b), 0.7 * a * math.sin(TAU * b), 0.26), 40, 80, True, False), lambda u, b: "cream" if abs(u * 0.7 * math.cos(TAU * b)) < 0.45 and abs((u * 0.7 * math.sin(TAU * b)) - 0.1 * math.sin(9 * u * math.cos(TAU * b))) < 0.07 else "brown")
        m.add(limb([(0.7, 0, 0.12), (1.05, 0, 0.18), (1.2, 0, -0.15), (1.02, 0, -0.5), (0.62, 0, -0.52)], [0.095, 0.095, 0.1, 0.095, 0.09], 16), c)
        m.add(_spin(lambda u: 0.4 + 0.85 * u, -0.9, -0.74, 12, 90), "white").add(_shift(ring(1.25, 0.04, 90, 10), (0, 0, -0.74)), s2)
        for x in (-0.3, 0.0, 0.3):
            f_ = v(0, 1)
            m.add(limb([(x + 0.1 * math.sin(q * 1.5 + f_), 0, 0.55 + q * 0.16) for q in range(7 if x == 0 else 5)], ([0.03, 0.055, 0.065, 0.07, 0.065, 0.055, 0.03] if x == 0 else [0.03, 0.055, 0.065, 0.055, 0.03]), 12), "white" if c != "white" else "blue")
        view = turn(v(-0.6, 0.6), v(0.35, 0.55), v(-0.06, 0.06))
    elif kind == "sushi":
        can = lambda x, y, z, r, h, c: _net(lambda a, b: (x + r * math.cos(TAU * b), y + r * math.sin(TAU * b), z + h * a), 6, 70, True, False)
        def roll(x, y, z, r, h, fill):
            m.add(can(x, y, z, r, h, 0), "black")
            m.add(_net(lambda a, b: (x + r * a * math.cos(TAU * b), y + r * a * math.sin(TAU * b), z + h + 0.03 * math.sin(math.pi * a)), 30, 70, True, False), lambda u, b: "black" if u > 0.93 else "white" if u > 0.5 else fill[int(b * len(fill)) % len(fill)])
            for i in range(26):
                a, q = v(0, TAU), v(0.56, 0.86) * r
                m.add(_egg(0.05, (x + q * math.cos(a), y + q * math.sin(a), z + h + 0.02), (1.4, 0.8, 0.7), (0, 0), 6), "white")
        roll(-0.62, -0.2, -0.5, 0.5, 0.55, ["orange", "lime"])
        roll(0.6, -0.35, -0.5, 0.5, 0.55, ["red", "yellow", "lime"])
        roll(0.0, -0.12, 0.1, 0.5, 0.5, ["pink", "lime"]) if rng.random() < 0.5 else None
        m.add(_egg(0.52, (0.05, 0.75, -0.2), (1.6, 0.75, 0.62), (0, 0), 24), "white")
        m.add(_net(lambda a, b: (0.05 + 0.95 * (2 * a - 1), 0.75 + 0.42 * math.cos(TAU * b) * (1 - (2 * a - 1) ** 6), 0.14 + 0.09 * math.sin(TAU * b) - 0.28 * (2 * a - 1) ** 2), 40, 30), lambda u, b: "cream" if int(u * 18 + b * 2) % 3 == 0 else "orange")
        m.add(_net(lambda a, b: (1.55 * math.cos(TAU * b) * (1 if a > 0 else 0.001) if a in (0, 1) and False else 1.55 * [0.001, 1, 1.03, 1, 0.001][min(4, int(a * 4))] * math.copysign(abs(math.cos(TAU * b)) ** 0.35, math.cos(TAU * b)), 0.25 + 1.0 * [0.001, 1, 1.03, 1, 0.001][min(4, int(a * 4))] * math.copysign(abs(math.sin(TAU * b)) ** 0.35, math.sin(TAU * b)), [-0.68, -0.68, -0.6, -0.52, -0.52][min(4, int(a * 4))]), 4, 100, True, False), "wafer")
        view = turn(v(-0.6, 0.6), v(0.5, 0.75))
    elif kind == "pop":                                                       # an ice pop with a bite gone, running
        c1, c2, c3 = rng.sample(["red", "orange", "yellow", "lime", "blue", "purple", "pink"], 3)
        S = lambda a, e: math.copysign(abs(a) ** e, a)
        m.add(_net(lambda a, b: (0.62 * math.sin(math.pi * a) ** 0.42 * S(math.cos(TAU * b), 0.6), 0.24 * math.sin(math.pi * a) ** 0.42 * S(math.sin(TAU * b), 0.6), 0.25 - 1.0 * S(math.cos(math.pi * a), 0.5 if a < 0.5 else 0.8)), 90, 90), lambda u, b: c1 if u < 0.37 else c2 if u < 0.6 else c3)
        for x in (-0.24, 0.24):
            m.add(limb([(x, -0.2, -0.45), (x, -0.215, 0.3), (x, -0.18, 0.8)], [0.07, 0.075, 0.06], 14)[:1], lambda u, b: c1 if u < 0.34 else c2 if u < 0.62 else c3)
        m.add(_net(lambda a, b: (0.13 * math.cos(TAU * b), 0.055 * math.sin(TAU * b), -0.7 - 0.75 * a), 8, 30), "wafer").add(_egg(0.13, (0, 0, -1.45), (1, 0.42, 1), (0, 0), 14), "wafer")
        for x in (-0.45, -0.18, 0.12, 0.42):
            L = v(0.12, 0.5)
            m.add(limb([(x, -0.06, -0.66), (x, -0.06, -0.72 - L * 0.5), (x, -0.06, -0.75 - L)], [0.1, 0.06, 0.085], 12), c1)
        view = turn(v(-0.6, 0.6), v(0.05, 0.25), v(-0.35, 0.35))
    elif kind == "fries":
        for i in range(34):
            x, y = v(-0.46, 0.46), v(-0.12, 0.2)
            h, t = v(0.45, 1.15) - abs(x) * 0.35, x * 0.42 + v(-0.06, 0.06)
            w = 0.085
            sq = lambda a, b, x=x, y=y, h=h, t=t: (x + t * (a * (h + 1)) + w * math.copysign(min(1, abs(1.35 * math.cos(TAU * b))), math.cos(TAU * b)), y + w * math.copysign(min(1, abs(1.35 * math.sin(TAU * b))), math.sin(TAU * b)), -0.6 + (h + 0.6) * a)
            m.add(_net(sq, 6, 32, True, False), "yellow")
            top = _net(sq, 6, 32)[0][0][-1]
            c = tuple(sum(p[q] for p in top) / len(top) for q in range(3))
            m.add([([[tuple(c[q] + (p[q] - c[q]) * k for q in range(3)) for p in top] for k in (0.01, 1)], True, False)], "butter")
        c, s2 = ch([("red", "yellow"), ("blue", "white"), ("green", "yellow"), ("purple", "pink")])
        m.add(_net(lambda a, b: (lambda q: ((0.52 + 0.22 * a) * math.copysign(abs(math.cos(q)) ** 0.5, math.cos(q)), (0.22 + 0.12 * a) * math.copysign(abs(math.sin(q)) ** 0.5, math.sin(q)), -1.1 + a * (1.0 + (0.24 if math.sin(q) > 0 else -0.18) * (abs(math.cos(q)) ** 2 if math.sin(q) < 0 else 1) * (1 if math.sin(q) > 0 else -0.9) - (0.1 if math.sin(q) < 0 else 0))))(TAU * b), 30, 120, True, False), lambda u, b: s2 if int(b * 24) % 3 == 0 else c)
        view = turn(v(-0.4, 0.4), v(0.1, 0.28), v(-0.12, 0.12))
    else:                                                                     # pizza, its cheese running
        tri = lambda a, b: ((b - 0.5) * 1.75 * a, 1.0 - 2.0 * a)
        for z, c in ((0.0, "yellow"), (-0.16, "wafer")):
            m.add(_net(lambda a, b, z=z: tri(max(0.001, a), b) + (z + 0.05 * math.sin(math.pi * b) * a,), 50, 60, False, False), c)
        for s in (0, 1):
            m.add(_net(lambda a, b, s=s: tri(max(0.001, a), s) + (-0.16 + 0.16 * b,), 40, 4, False, False), "wafer")
        m.add(limb([(-0.95, -1.02, -0.02), (-0.5, -1.1, 0.03), (0, -1.12, 0.05), (0.5, -1.1, 0.03), (0.95, -1.02, -0.02)], [0.16, 0.19, 0.19, 0.19, 0.16], 22), "wafer")
        for x, y in ((0.0, 0.25), (-0.32, -0.45), (0.38, -0.55), (0.12, -0.2)):
            m.add(_shift(_spin(lambda u: 0.2 * (1 if u < 0.6 else math.cos((u - 0.6) / 0.4 * math.pi / 2) * 0.999 + 0.001), 0, 0.09, 12, 40), (x, y, 0.03)), "red")
        for i in range(9):
            a = v(0.35, 0.92)
            x, y = tri(a, v(0.15, 0.85))
            m.add(_egg(0.075, (x, y, 0.08), (1.5, 0.7, 0.5), (0, 0), 8), ch(["green", "green", "black"]))
        for q in (0.3, 0.52, 0.75):
            for s in (0, 1):
                x, y = tri(q + v(-0.05, 0.05), s)
                L = v(0.2, 0.55)
                m.add(limb([(x * 0.95, y, 0.0), (x * 1.02, y, -0.12 - L * 0.4), (x * 1.02, y, -0.15 - L)], [0.07, 0.05, 0.075], 12), "yellow")
        m.add(limb([(0, 0.98, 0.0), (0, 1.05, -0.3), (0, 1.05, -0.65)], [0.07, 0.05, 0.08], 12), "yellow")
        view = turn(math.pi + v(-0.5, 0.5), v(0.5, 0.85), v(-0.2, 0.2))
    return m.done(view)


# ---------------------------------------------------------------- eyes
EYES = ("ball", "cluster", "flower", "ringed", "stalks", "tower", "snail", "mush", "heart", "hand", "cactus")


def eyes(kind, rng):
    v, ch = rng.uniform, rng.choice
    m = Make(0.014)
    col = ch(["blue", "green", "purple", "orange", "red"])
    view = turn(v(-0.35, 0.35), v(0.02, 0.25), v(-0.12, 0.12))
    pie = v(0.3, 0.9)
    look = lambda: (v(-0.25, 0.25), -1, v(-0.12, 0.25))
    if kind == "ball":                                                        # one big eye with lids and lashes
        c = ch(["pink", "purple", "blue", "green", "peach"])
        m.add(*eye(0.92, (0, 0, 0), look(), iris=col, size=0.21))
        for s, open_ in ((1, v(0.35, 0.6)), (-1, v(0.45, 0.7))):              # half shells over it
            m.add(_net(lambda a, b, s=s, o=open_: (lambda t, p, r: (r * math.cos(p), -r * math.sin(p) * math.cos(t), s * r * math.sin(p) * math.sin(t)))(o + (math.pi - o) * a, math.pi * b, 1.0 + 0.05 * math.exp(-(a / 0.06) ** 2)), 40, 60, False, False), c)
        for i in range(9):
            p = math.pi * (0.16 + 0.68 * i / 8)
            t = 0.45
            q = (math.cos(p), -math.sin(p) * math.cos(t), math.sin(p) * math.sin(t))
            m.add(limb([tuple(1.0 * k for k in q), (q[0] * 1.2, q[1] * 1.25, q[2] * 1.2 + 0.06), (q[0] * 1.35, q[1] * 1.35, q[2] * 1.3 + 0.28)], [0.05, 0.042, 0.018], 10), "black")
    elif kind == "cluster":
        L = []
        for _ in range(700):
            r = v(0.16, 0.48) if len(L) < 6 else v(0.12, 0.26)
            p = (v(-1.05, 1.05), v(-0.7, 0.5), v(-1, 1))
            if math.hypot(p[0], p[1], p[2]) + r < 1.25 and all(math.dist(p, q) > (r + s) * 0.95 for q, s in L):
                L.append((p, r))
                old = rng.random() < 0.4
                m.add(*eye(r, p, look(), iris=ch(["blue", "green", "purple", "orange", "red"]), pie=pie if old else None, size=v(0.2, 0.3), lid=ch([None, None, 0.45, 0.3])))
    elif kind == "flower":
        k, c = ch([6, 7, 8, 9]), ch(["pink", "yellow", "blue", "purple", "orange", "white"])
        for i in range(k):
            a = i * TAU / k + 0.2
            m.add(_shift(_tilt(ball(0.36, (0, 0, 0), 20, (1.0, 0.42, 0.62)), 0, -a), (0.78 * math.cos(a), 0.05, 0.78 * math.sin(a) + 0.35)), c)
        m.add(*eye(0.5, (0, -0.12, 0.35), look(), iris=col, size=0.27, pie=pie if rng.random() < 0.5 else None))
        m.add(limb([(0, 0.05, -0.3), (0.12, 0.05, -0.9), (0.0, 0.05, -1.6)], [0.075, 0.07, 0.08], 14), "green")
        m.add(_leaf((0.08, 0, -1.25), (0.85, -0.2, -0.85), 0.2), "green").add(_leaf((0.05, 0, -1.4), (-0.75, -0.2, -1.05), 0.18), "green")
    elif kind == "ringed":
        m.add(*eye(0.68, (0, 0, 0), look(), iris=col, size=0.27))
        for r0, r1, c in ((0.92, 1.08, "yellow"), (1.14, 1.36, "pink")):
            m.add(_tilt(_net(lambda a, b, r0=r0, r1=r1: ((r0 + (r1 - r0) * a) * math.cos(TAU * b), (r0 + (r1 - r0) * a) * math.sin(TAU * b), 0.0), 3, 160, True, False), 0.25, 0.3), c)
        for i in range(3):
            a = v(0, TAU)
            m.add(*eye(v(0.1, 0.17), (1.5 * math.cos(a), -0.3, 1.0 * math.sin(a) + 0.1), look(), iris=ch(["blue", "green", "orange"]), size=0.3))
        view = turn(0, v(0.2, 0.35), v(-0.25, 0.25))
    elif kind == "stalks":                                                    # a lump that looks everywhere
        c = ch(["green", "purple", "pink", "orange", "blue"])
        m.add(_egg(0.8, (0, 0, -0.65), (1.1, 0.95, 0.75), (0, 0), 34), c)
        for i in range(ch([5, 7, 9])):
            a = (i - 3) * 0.38 + v(-0.1, 0.1)
            L = v(0.75, 1.5)
            q = v(-0.3, 0.3)
            e = (1.05 * math.sin(a) * L * 0.85 + q * 0.3, v(-0.4, 0.1), -0.45 + L * math.cos(a * 0.8))
            m.add(limb([(0.5 * math.sin(a), 0, -0.3), (0.75 * math.sin(a) * L + q * 0.5, 0, e[2] * 0.45 - 0.1), e], [0.15, 0.09, 0.1], 14), c)
            m.add(*eye(v(0.16, 0.26), (e[0], e[1] - 0.05, e[2] + 0.1), look(), iris=col, size=v(0.24, 0.32), pie=pie if i % 3 == 0 else None))
        m.add(limb([(-0.35, -0.66, -0.72), (0, -0.75, -0.82), (0.35, -0.66, -0.72)], [0.05, 0.06, 0.05], 12), "red")
    elif kind == "tower":
        z = -1.2
        for i in range(ch([3, 4, 5])):
            r = 0.52 - 0.065 * i
            m.add(*eye(r, (v(-0.08, 0.08), v(-0.05, 0.05), z + r), look(), iris=ch(["blue", "green", "purple", "orange", "red"]), size=v(0.22, 0.3), lid=ch([None, 0.4])))
            z += 1.86 * r
        m.add(_shift(_spin(lambda u: max(0.005, 0.2 * (1 - u)), 0, 0.45, 16, 30), (0, 0, z - 0.03)), lambda u, b: "red" if int(u * 5) % 2 else "yellow")
    elif kind == "snail":
        return beast("snail", rng)
    elif kind == "mush":                                                      # eyes under caps
        for x, y, h, r, c in ((-0.55, 0.1, 0.95, 0.52, "red"), (0.45, -0.1, 1.35, 0.6, ch(["blue", "purple", "orange"])), (0.95, -0.5, 0.5, 0.34, "yellow"), (-0.1, -0.65, 0.45, 0.3, "green")):
            m.add(limb([(x, y, -1.1), (x + 0.03, y, -1.1 + h * 0.5), (x, y, -1.1 + h)], [r * 0.42, r * 0.36, r * 0.42], 18), "cream")
            m.add(*eye(r * 0.52, (x, y - 0.12, -1.1 + h), look(), iris=col, size=0.27, pie=pie if x < 0 else None))
            m.add(_shift(_net(lambda a, b, r=r: (r * math.cos(math.pi / 2 * a) ** 0.7 * math.cos(TAU * b), r * math.cos(math.pi / 2 * a) ** 0.7 * math.sin(TAU * b), r * 0.8 * math.sin(math.pi / 2 * a)), 24, 50, True, False), (x, y, -1.1 + h + r * 0.24)), c)
            for i in range(7):
                a, t = i * 2.4, 0.25 + 0.1 * i
                m.add(_egg(r * 0.13, (x + r * math.cos(t) ** 0.7 * math.cos(a), y + r * math.cos(t) ** 0.7 * math.sin(a), -1.1 + h + r * 0.24 + r * 0.8 * math.sin(t)), (1, 1, 0.7), (0, 0), 8), "white")
        view = turn(v(-0.3, 0.3), v(0.05, 0.2))
    elif kind == "heart":
        def f(u, t):
            t = TAU * t
            x, z = math.sin(t) ** 3, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16
            s = math.sin(math.pi * u) ** 0.7 if 0 < u < 1 else 0.0
            return x * s * 1.15, -0.5 * math.cos(math.pi * u), (z + 0.12) * s * 1.15
        m.add(_net(f, 44, 110), ch(["red", "pink", "purple"]))
        m.add(*eye(0.42, (0, -0.42, 0.12), look(), iris=col, size=0.26, lid=ch([None, 0.4])))
        for s in (-1, 1):
            m.add(limb([(s * 0.95, 0, -0.1), (s * 1.35, -0.1, -0.35 + 0.3 * s), (s * 1.5, -0.2, 0.1 + 0.3 * s)], [0.07, 0.065, 0.07], 12), "black").add(ball(0.17, (s * 1.52, -0.22, 0.2 + 0.3 * s), 14), "white")
            m.add(limb([(s * 0.25, 0, -0.75), (s * 0.32, 0, -1.2), (s * 0.34, 0, -1.45)], [0.07, 0.065, 0.07], 12), "black").add(_egg(0.2, (s * 0.38, -0.12, -1.52), (1, 1.4, 0.65), (0, 0), 14), "yellow")
    elif kind == "hand":
        from .wire import hand
        N, view = hand("open", rng)
        m.add(list(N), "skin")
        m.M = list(N.mats)
        m.melt = 0.016
        m.add(*eye(0.23, (0.02, -0.07, 0.55), (0, -1, 0.05), (1.25, 0.75, 0.9), iris=col, size=0.27))
    else:                                                                     # a cactus with eyes
        def rib(p, r):
            return limb(p, r, 40)
        for P, r in (([(0, 0, -1.0), (0, 0, -0.2), (0, 0, 0.9)], [0.36, 0.42, 0.34]), ([(-0.3, 0, -0.3), (-0.8, 0, -0.25), (-0.92, 0, 0.1), (-0.92, 0, 0.5)], [0.17, 0.2, 0.21, 0.18]), ([(0.3, 0, 0.0), (0.78, 0, 0.05), (0.9, 0, 0.4), (0.9, 0, 0.85)], [0.17, 0.2, 0.21, 0.18])):
            m.add(rib(P, r), "green")
        m.add(_spin(lambda u: 0.5 + 0.12 * u, -1.6, -0.9, 14, 60), "orange").add(_shift(ring(0.64, 0.08, 60, 14), (0, 0, -0.92)), "orange").add(_shift(_spin(lambda u: 0.6 * (1 - u) + 0.01, 0, 0.08, 8, 50), (0, 0, -0.92)), "brown")
        for x, z, r in ((0.0, 0.62, 0.27), (-0.92, 0.42, 0.17), (0.9, 0.78, 0.17), (0.1, 0.02, 0.17)):
            m.add(*eye(r, (x, -0.27 if abs(x) < 0.5 else -0.14, z), look(), iris=ch(["blue", "orange", "purple"]), size=0.28, pie=pie if r > 0.2 and rng.random() < 0.5 else None))
        for x, z in ((0, 1.24), (-0.92, 0.7), (0.9, 1.05)):
            for i in range(5):
                a = i * TAU / 5
                m.add(_egg(0.1, (x + 0.1 * math.cos(a), 0.1 * math.sin(a), z), (1, 1, 0.7), (0, 0), 8), "pink")
            m.add(ball(0.06, (x, 0, z + 0.06), 8), "yellow")
    return m.done(view)
