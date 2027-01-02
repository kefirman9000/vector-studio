"""Solid things as nets of lines, and the same things shaded in square grain."""
import math

from .core import Shape, polygon
from .grain import level, rects

TAU = math.tau


def turn(a, b, c=0.0):
    """A view from the side a, the height b, rolled by c: right, up, towards the eye."""
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    r, f = (ca, sa, 0), (sa * cb, -ca * cb, sb)
    u = (f[1] * r[2] - f[2] * r[1], f[2] * r[0] - f[0] * r[2], f[0] * r[1] - f[1] * r[0])
    return tuple(r[i] * cc + u[i] * sc for i in range(3)), tuple(-r[i] * sc + u[i] * cc for i in range(3)), f


def curve(T, x):
    """A smooth line through the points of a table [(x, y), ...]."""
    if x <= T[0][0]:
        return T[0][1]
    for i in range(1, len(T)):
        if x <= T[i][0]:
            (x0, y0), (x1, y1) = T[i - 1], T[i]
            s0 = (y1 - T[i - 2][1]) / (x1 - T[i - 2][0]) if i > 1 else (y1 - y0) / (x1 - x0)
            s1 = (T[i + 1][1] - y0) / (T[i + 1][0] - x0) if i + 1 < len(T) else (y1 - y0) / (x1 - x0)
            h, t = x1 - x0, (x - x0) / (x1 - x0)
            return (2 * t ** 3 - 3 * t * t + 1) * y0 + (t ** 3 - 2 * t * t + t) * h * s0 + (-2 * t ** 3 + 3 * t * t) * y1 + (t ** 3 - t * t) * h * s1
    return T[-1][1]


# A net is (rows of points, closed along a row?, solid?)
def _net(f, nu, nv, wrap=True, solid=True):
    return [([[f(i / nu, j / nv) for j in range(nv if wrap else nv + 1)] for i in range(nu + 1)], wrap, solid)]


def _spin(r, z0, z1, nu, nv, solid=False):
    return _net(lambda u, v: (r(u) * math.cos(TAU * v), r(u) * math.sin(TAU * v), z0 + (z1 - z0) * u), nu, nv, True, solid)


def _tube(path, r, nu, nv, closed=True):
    e = 1e-3

    def f(u, v):
        p, q = path(u - e), path(u + e)
        d = [b - a for a, b in zip(p, q)]
        L = math.hypot(*d)
        d = [x / L for x in d]
        up = (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)
        n = (d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2], d[0] * up[1] - d[1] * up[0])
        L = math.hypot(*n)
        n = [x / L for x in n]
        b = (n[1] * d[2] - n[2] * d[1], n[2] * d[0] - n[0] * d[2], n[0] * d[1] - n[1] * d[0])
        c, s, m = math.cos(TAU * v), math.sin(TAU * v), path(u)
        rr = r(u) if callable(r) else r
        return tuple(m[i] + rr * (c * n[i] + s * b[i]) for i in range(3))
    return _net(f, nu, nv, True, closed)


FRONT = [(0, 0.40), (0.05, 0.25), (0.2, 0.2), (0.28, 0.24), (0.325, 0.5), (0.36, 0.585), (0.4, 0.55), (0.45, 0.58), (0.52, 0.58), (0.6, 0.56), (0.66, 0.565), (0.71, 0.61), (0.8, 0.585), (0.88, 0.46), (0.95, 0.25), (1, -0.08)]
BACK = [(0, -0.52), (0.05, -0.42), (0.2, -0.37), (0.35, -0.4), (0.45, -0.54), (0.6, -0.68), (0.72, -0.72), (0.84, -0.62), (0.93, -0.42), (1, -0.1)]
WIDE = [(0, 0.66), (0.05, 0.42), (0.2, 0.31), (0.3, 0.31), (0.36, 0.33), (0.44, 0.41), (0.55, 0.475), (0.66, 0.485), (0.76, 0.5), (0.86, 0.43), (0.94, 0.28), (1, 0.01)]


def _head(nu, nv):
    g = lambda x, s: math.exp(-(x / s) ** 2)

    def f(u, v):
        a = TAU * v
        a = a - 0.32 * math.sin(a)                                            # lines closer together over the face
        z, dome = u, 1.0
        if u > 0.84:                                                          # the crown is a round dome
            q = (u - 0.84) / 0.16 * math.pi / 2
            z, dome = 0.84 + 0.16 * math.sin(q), max(0.004, math.cos(q))
        F, B, w = curve(FRONT, min(z, 0.84)), curve(BACK, min(z, 0.84)), curve(WIDE, min(z, 0.84))
        F, B, w = (F + B) / 2 + (F - B) / 2 * dome, (F + B) / 2 - (F - B) / 2 * dome, w * dome
        mid, half = (F + B) / 2, (F - B) / 2
        q = 0.88
        c, s = math.cos(a), math.sin(a)
        x, y = mid + half * math.copysign(abs(c) ** q, c), w * math.copysign(abs(s) ** q, s)
        an = math.atan2(s, c)
        nose = 0.0
        if 0.505 < z < 0.7:
            nose = 0.17 * curve([(0.505, 0), (0.525, 0.72), (0.55, 1.0), (0.6, 0.62), (0.65, 0.26), (0.7, 0)], z)
        x += nose * g(an, 0.17)
        x -= 0.085 * (g(an - 0.42, 0.2) + g(an + 0.42, 0.2)) * g(z - 0.652, 0.032)
        x += 0.035 * g(an, 0.32) * (g(z - 0.437, 0.013) + g(z - 0.468, 0.013)) - 0.02 * g(an, 0.34) * g(z - 0.4525, 0.006)
        y += math.copysign(0.09, s) * g(abs(an) - 1.72, 0.12) * g(z - 0.6, 0.055)
        return x, y, z * 2.15 - 1.2
    return _net(f, nu, nv)


def _car():
    """A low wedge of a car in flat plates."""
    S = [(-2.05, 0.62, 0.34, 0.74, 0.18, 0.7), (-1.95, 0.66, 0.46, 0.8, 0.3, 0.12), (-1.3, 0.7, 0.55, 0.86, 0.36, 0.1), (-0.7, 0.72, 0.62, 0.88, 0.4, 0.1), (-0.05, 0.56, 1.02, 0.88, 0.5, 0.1), (0.75, 0.55, 1.05, 0.88, 0.52, 0.1), (1.35, 0.66, 0.82, 0.88, 0.52, 0.1), (1.95, 0.7, 0.74, 0.84, 0.46, 0.14), (2.05, 0.64, 0.5, 0.76, 0.3, 0.2)]
    S[0] = (-2.05, 0.6, 0.36, 0.74, 0.28, 0.14)
    rows = []
    for x, yt, zt, yb, zs, z0 in S:
        zs = min(zs, zt - 0.05)
        zm = (zs + zt) / 2 if zt > 0.9 else zs + (zt - zs) * 0.6
        rows.append([(x, -yb, z0), (x, -yb * 1.02, zs), (x, -(yb if zt < 0.9 else yb * 0.95), min(zm, 0.62)), (x, -yt, zt), (x, -yt / 3, zt + 0.02), (x, yt / 3, zt + 0.02), (x, yt, zt), (x, yb if zt < 0.9 else yb * 0.95, min(zm, 0.62)), (x, yb * 1.02, zs), (x, yb, z0)])
    full = []
    for i in range(len(rows) - 1):                                            # a line between every two
        n = max(1, round((rows[i + 1][0][0] - rows[i][0][0]) / 0.36))
        for k in range(n):
            full.append([tuple(a + (b - a) * k / n for a, b in zip(p, q)) for p, q in zip(rows[i], rows[i + 1])])
    full.append(rows[-1])
    nets = [(full, True, True)]
    for e in (0, -1):
        c = (rows[e][0][0], 0, 0.3)
        nets.append(([[tuple(c[i] + (p[i] - c[i]) * t for i in range(3)) for p in rows[e]] for t in ((1, 0.02) if e else (0.02, 1))], True, True))
    for x in (-1.3, 1.25):
        for s in (-1, 1):
            R = []
            for rr, y in ((0.36, 0.55), (0.36, 0.95), (0.24, 0.95), (0.2, 0.86), (0.02, 0.86)):
                R.append([(x + rr * math.cos(TAU * k / 14) * 1, s * y, 0.18 + rr * math.sin(TAU * k / 14)) for k in range(14)])
            nets.append((R if s > 0 else [r[::-1] for r in R], True, True))
    return nets


def _hills(rng, n):
    P = [(rng.uniform(-0.7, 0.7), rng.uniform(-0.45, 0.5), rng.uniform(0.35, 0.95), rng.uniform(0.12, 0.24)) for _ in range(9)]
    J = {}

    def f(u, v):
        x, y = v * 2 - 1, u * 2 - 1
        h = max(hh * max(0, 1 - math.hypot(x - a, (y - b) * 1.2) / (s * 2.2)) ** 1.3 for a, b, hh, s in P)
        k = (round(u * 1000), round(v * 1000))
        if k not in J:
            J[k] = rng.uniform(-0.05, 0.07)
        return x * 1.3, y, h * 1.05 + J[k] * (0.25 + h) * (1 - abs(y) ** 6)
    return _net(f, n, int(n * 1.5), False, False)


def _wave(rng, n):
    W = [(rng.uniform(1.2, 3.4), rng.uniform(-2.6, 2.6), rng.uniform(0, TAU), rng.uniform(0.08, 0.17)) for _ in range(3)]
    return _net(lambda u, v: (v * 2.6 - 1.3, u * 2 - 1, sum(h * math.sin(a * (v * 2 - 1) * 1.6 + b * (u * 2 - 1) + c) for a, b, c, h in W)), n, int(n * 1.3), False, False)


def _heart(nu, nv):
    def f(u, v):
        t = TAU * v
        x, z = math.sin(t) ** 3, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16
        s = math.sin(math.pi * u) ** 0.8 if 0 < u < 1 else 0.0
        return x * s, -0.5 * math.cos(math.pi * u), (z + 0.12) * s
    return _net(f, nu, nv)


def _shell(nu, nv):
    def f(u, v):
        a = u * TAU * 2.6
        g = math.exp(0.16 * (a - TAU * 2.6))
        c = 1 + math.cos(TAU * v)
        return g * math.cos(a) * (0.45 + 0.42 * c), g * math.sin(a) * (0.45 + 0.42 * c), g * (0.42 * math.sin(TAU * v) - 1.5) + 0.75
    return _net(f, nu, nv, True, False)


def _bust(nu, nv):
    """The head that is shown: the reference head of the app (headnet.py), or the plain one in designs from before it was there."""
    from . import headnet
    return headnet.net(nu, nv) if headnet.on() else _head(nu, nv)


def _glasses():
    """Sunglasses that fit it: two lenses in rims, a bridge, temples. The rims and temples are round bars."""
    N = []
    at = lambda y: (0.655 - 0.30 * abs(y) - 0.10 * y * y)                     # they curve round the face
    for s in (-1, 1):
        ring_ = []
        for i in range(48):
            a = TAU * i / 48
            c, q = math.cos(a), math.sin(a)
            y, z = 0.215 + 0.142 * math.copysign(abs(c) ** 0.62, c) * (1 + 0.08 * q), 0.180 + 0.112 * math.copysign(abs(q) ** 0.62, q)
            ring_.append((at(y) + 0.02 * (z - 0.18), s * y, z))
        mid = tuple(sum(p[i] for p in ring_) / 48 for i in range(3))
        N.append(([[tuple(mid[i] + (p[i] - mid[i]) * t + (0.012 * (1 - t) if i == 0 else 0) for i in range(3)) for p in ring_] for t in (0.01, 0.5, 1)], True, False))
        path = lambda t, L=ring_: tuple(L[int(t * 48) % 48][i] * (1 - (t * 48) % 1) + L[(int(t * 48) + 1) % 48][i] * ((t * 48) % 1) for i in range(3))
        N += _tube(path, 0.019, 96, 8)
        N += limb([(at(0.36) - 0.01, s * 0.36, 0.265), (0.40, s * 0.475, 0.262), (0.08, s * 0.535, 0.245), (-0.16, s * 0.525, 0.215)], [0.022, 0.022, 0.020, 0.018], 8)
    return N + limb([(at(0.07), -0.075, 0.245), (at(0) + 0.012, 0.0, 0.255), (at(0.07), 0.075, 0.245)], [0.017] * 3, 8)


def make(name, rng, fine=False):
    """(nets, view) of a thing. fine: many small plates, for shading."""
    v = rng.uniform
    q = 2.4 if fine else 1.0
    n = lambda a: int(a * q)
    if name == "torus":
        r = v(0.34, 0.5)
        return _net(lambda a, b: ((1 + r * math.cos(TAU * b)) * math.cos(TAU * a), (1 + r * math.cos(TAU * b)) * math.sin(TAU * a), r * math.sin(TAU * b)), n(34), n(16)), turn(v(0, 1), v(0.4, 0.8), v(-0.3, 0.3))
    if name == "sphere":
        return _spin_ball(n(14), n(24)), turn(v(0, 1), v(0.35, 0.8), v(-0.5, 0.5))
    if name == "head":
        return _bust(n(40), n(34)), turn(v(0.4, 0.9) * rng.choice([-1, 1]) + math.pi / 2, v(-0.05, 0.12))
    if name == "car":
        return _car(), turn(v(0.45, 0.75) * rng.choice([-1, 1]) + (0 if rng.random() < 0.5 else math.pi), v(0.24, 0.4))
    if name == "hourglass":
        w = v(0.12, 0.3)
        return _spin(lambda u: w + (1 - w) * abs(2 * u - 1) ** 1.9, -1.15, 1.15, n(20), n(24)), turn(0, v(0.25, 0.45), v(-0.3, 0.3))
    if name == "funnel":
        d = v(0.1, 0.16)
        return [(R, w, False) for R, w, _s in _net(lambda a, b: ((0.17 + 1.05 * (1 - a)) * math.cos(TAU * b), (0.17 + 1.05 * (1 - a)) * math.sin(TAU * b), -d / (0.17 + 1.05 * (1 - a))), n(13), n(28))], turn(0, v(0.5, 0.75))
    if name == "wave":
        return _wave(rng, n(22)), turn(v(-0.5, 0.5), v(0.4, 0.6))
    if name == "hills":
        return _hills(rng, 24), turn(0, v(0.3, 0.42))
    if name == "knot":
        p, k = rng.choice([(2, 3), (3, 2), (2, 5), (3, 4)])
        return _tube(lambda t: ((1 + 0.42 * math.cos(k * TAU * t)) * math.cos(p * TAU * t), (1 + 0.42 * math.cos(k * TAU * t)) * math.sin(p * TAU * t), 0.42 * math.sin(k * TAU * t)), 0.17 if k + p < 6 else 0.13, n(110), n(10)), turn(v(0, 3), v(0.7, 1.3))
    if name == "spring":
        k = rng.choice([4, 5, 6])
        return _tube(lambda t: (0.62 * math.cos(k * TAU * t), 0.62 * math.sin(k * TAU * t), 2.5 * t - 1.25), 0.13, n(k * 22), n(8), False), turn(v(0, 3), v(0.2, 0.4), v(-0.5, 0.5))
    if name == "heart":
        return _heart(n(18), n(40)), turn(v(-0.7, 0.7), v(0.05, 0.25))
    if name == "shell":
        return _shell(n(64), n(16)), turn(v(1, 2.4), v(0.2, 0.5))
    if name == "saturn":
        N = _spin_ball(n(12), n(22), 0.62)
        for r0, r1 in ((0.85, 1.05), (1.12, 1.3)):
            N += _net(lambda a, b, r0=r0, r1=r1: ((r0 + (r1 - r0) * a) * math.cos(TAU * b), (r0 + (r1 - r0) * a) * math.sin(TAU * b), 0.0), 2, 44, True, False)
        return N, turn(0, v(0.22, 0.4), v(-0.5, 0.5))
    if name == "vase":
        T = [(0, 0.42), (0.04, 0.42), (0.1, 0.24), (0.2, 0.3), (0.45, 0.75), (0.62, 0.72), (0.8, 0.28), (0.9, 0.26), (1, 0.5)]
        return _spin(lambda u: curve(T, u), -1.1, 1.1, n(24), n(22)), turn(0, v(0.2, 0.4))
    if name == "cone":
        return _spin(lambda u: 1.0 - 0.98 * u, -0.8, 1.0, n(12), n(20)), turn(0, v(0.2, 0.5), v(-0.4, 0.4))
    return _net(lambda a, b: (((1 + (b - 0.5) * 0.8 * math.cos(math.pi * a)) * math.cos(TAU * a)), ((1 + (b - 0.5) * 0.8 * math.cos(math.pi * a)) * math.sin(TAU * a)), (b - 0.5) * 0.8 * math.sin(math.pi * a)), n(48), n(6), False, False), turn(v(0, 3), v(0.4, 0.8))     # a strip with a half turn


def _spin_ball(nu, nv, r=1.0):
    e = 0.02 if nu < 20 else 0.001
    f = lambda u: (r * math.sin(math.pi * min(1 - e, max(e, u))), -r * math.cos(math.pi * min(1 - e, max(e, u))))
    return _net(lambda u, v: (f(u)[0] * math.cos(TAU * v), f(u)[0] * math.sin(TAU * v), f(u)[1]), nu, nv)


THINGS = ("torus", "sphere", "head", "car", "hourglass", "funnel", "wave", "hills", "knot", "spring", "heart", "shell", "saturn", "vase", "cone", "strip")


class Plates:
    """In place of a net's `wrap`: the net is one row of places, and these are the corners of its plates (m x 4), all the same way round."""

    def __init__(o, corners):
        o.corners = corners


def _seen(P, F, cell):
    """What of such a skin is seen on a grid of squares: (i, j, depth, normals)."""
    import numpy as np
    P = np.array(P)
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
    A, B, D = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    flat = np.cross(B - A, D - A)
    if (A * flat).sum() < 0:                                                  # outwards
        flat = -flat
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, T[:, k], flat)
    on = flat[:, 2] > 1e-12
    T, A, B, D = T[on], A[on], B[on], D[on]
    N[:, 2] = np.maximum(N[:, 2], 0)
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    Q = np.stack([A, B, D])[:, :, :2]
    lo, hi = np.ceil(Q.min(0) / cell - 0.5).astype(int), np.floor(Q.max(0) / cell - 0.5).astype(int)
    den = (B[:, 1] - D[:, 1]) * (A[:, 0] - D[:, 0]) + (D[:, 0] - B[:, 0]) * (A[:, 1] - D[:, 1])
    got = []
    w, h = (hi - lo).max(0) + 1 if len(T) else (0, 0)
    for a in range(w):
        for b in range(h):
            k = np.nonzero((lo[:, 0] + a <= hi[:, 0]) & (lo[:, 1] + b <= hi[:, 1]) & (np.abs(den) > 1e-12))[0]
            i, j = lo[k, 0] + a, lo[k, 1] + b
            x, y = (i + 0.5) * cell - D[k, 0], (j + 0.5) * cell - D[k, 1]
            p = ((B[k, 1] - D[k, 1]) * x + (D[k, 0] - B[k, 0]) * y) / den[k]
            q = ((D[k, 1] - A[k, 1]) * x + (A[k, 0] - D[k, 0]) * y) / den[k]
            s = 1 - p - q
            in_ = (p > -1e-6) & (q > -1e-6) & (s > -1e-6)
            k, p, q, s = k[in_], p[in_], q[in_], s[in_]
            n = p[:, None] * N[T[k, 0]] + q[:, None] * N[T[k, 1]] + s[:, None] * N[T[k, 2]]
            got.append(np.column_stack([i[in_], j[in_], p * A[k, 2] + q * B[k, 2] + s * D[k, 2], n]))
    if not got:
        return []
    G = np.concatenate(got)
    G = G[np.lexsort((-G[:, 2], G[:, 1], G[:, 0]))]                           # the nearest of every square
    G = G[np.concatenate([[True], (np.diff(G[:, :2], axis=0) != 0).any(1)])] if len(G) else G
    return G.tolist()


def _moved(nets, view):
    """In a video the thing turns: all the way round if it has a back (nets.spin), else a little to and fro."""
    from . import anim
    t = anim.t()
    if t is None:
        return None
    a = math.tau * t * anim.per_loop(9) if getattr(nets, "spin", False) else 0.46 * math.sin(math.tau * t * anim.per_loop(5))
    X, Y = [p[0] for R, _w, _s in nets for row in R for p in row], [p[1] for R, _w, _s in nets for row in R for p in row]
    c = ((min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2, 0.0)                   # round its own middle
    ca, sa = math.cos(a), math.sin(a)
    V = tuple((q[0] * ca - q[1] * sa, q[0] * sa + q[1] * ca, q[2]) for q in view)
    D = [sum(q[i] * c[i] for i in range(3)) - sum(w[i] * c[i] for i in range(3)) for q, w in zip(view, V)]
    return V, D


def _flat(nets, view, box, fill=0.94):
    """Everything on the page: the plates (depth, points, brightness parts) fitted into the box."""
    r, u, f = view
    dot = lambda a, p: a[0] * p[0] + a[1] * p[1] + a[2] * p[2]
    out = []
    for R, wrap, solid in nets:
        out.append(([[(dot(r, p), -dot(u, p), dot(f, p)) for p in row] for row in R], wrap, solid))
    P = [p for R, _w, _s in out for row in R for p in row]
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    bx0, by0, bx1, by1 = box
    k = fill * min((bx1 - bx0) / (x1 - x0), (by1 - by0) / (y1 - y0))
    ox, oy = (bx0 + bx1) / 2 - (x0 + x1) / 2 * k, (by0 + by1) / 2 - (y0 + y1) / 2 * k
    m = _moved(nets, view)
    if m:                                                                     # its size and place are those of the still picture
        (r, u, f), (dr, du, df) = m
        out = [([[(dot(r, p) + dr, -dot(u, p) - du, dot(f, p) + df) for p in row] for row in R], w, s) for R, w, s in nets]
    return [([[(ox + p[0] * k, oy + p[1] * k, p[2] * k) for p in row] for row in R], w, s) for R, w, s in out]


def draw(doc, layer, nets, view, box, ink, paper, lw, fill=0.94):
    """The thing as a net: near plates cover the far ones."""
    Q = []
    for R, wrap, solid in _flat(nets, view, box, fill):
        if isinstance(wrap, Plates):
            for f in wrap.corners.tolist():
                C = [R[0][i] for i in f]
                Q.append((sum(p[2] for p in C) / 4, [p[:2] for p in C], False, (C[2][0] - C[0][0]) * (C[3][1] - C[1][1]) - (C[2][1] - C[0][1]) * (C[3][0] - C[1][0])))
            continue
        n = len(R[0])
        sides = []
        for i in range(len(R) - 1):
            for j in range(n if wrap else n - 1):
                a, b, c, d = R[i][j], R[i][(j + 1) % n], R[i + 1][(j + 1) % n], R[i + 1][j]
                ar = (c[0] - a[0]) * (d[1] - b[1]) - (c[1] - a[1]) * (d[0] - b[0])
                Q.append((sum(p[2] for p in (a, b, c, d)) / 4, [p[:2] for p in (a, b, c, d)], solid, ar))
                if solid:
                    sides.append((sum(p[2] for p in (a, b, c, d)) / 4, ar))
        if solid and sides:                                                   # which way round is the near side?
            sides.sort()
            near = sum(math.copysign(1, a) for _z, a in sides[-max(1, len(sides) // 12):])
            for t in range(len(Q) - len(sides), len(Q)):
                z, p, _s, ar = Q[t]
                Q[t] = (z, p, ar * near < 0, ar)
    for z, p, away, ar in sorted(Q, key=lambda t: t[0]):
        if away is True or abs(ar) < 1e-6:
            continue
        doc.add(layer, Shape(polygon(p), fill=paper, stroke=ink, width=lw, join="round"))


class Soft(list):
    """Nets whose parts run into each other softly. melt: how far, as a share of the size; mats: what each net is made of
    (a name, or a rule (u, v) -> name)."""

    def __init__(o, nets=(), melt=0.02, mats=None):
        super().__init__(nets)
        o.melt, o.mats = melt, mats


def scan(nets, view, box, cell, fill=0.94):
    """What is seen on a grid of squares: {(i, j): (depth, normal, net, u, v)}."""
    S = {}
    for w_, (R, wrap, solid) in enumerate(_flat(nets, view, box, fill)):
        if isinstance(wrap, Plates):
            for i, j, z, *n in _seen(R[0], wrap.corners, cell):
                o = S.get((int(i), int(j)))
                if o is None or z > o[0]:
                    S[(int(i), int(j))] = (z, tuple(n), w_, 0.5, 0.5)
            continue
        n0, m0 = len(R[0]), len(R)
        # plates far smaller than a square are more than can be seen: thin them out
        far = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2])
        U, V = range(0, m0 - 1, max(1, (m0 - 1) // 6)), range(0, n0 - 1, max(1, (n0 - 1) // 6))
        du, dv = max(far(R[i][j], R[i + 1][j]) for i in U for j in V), max(far(R[i][j], R[i][j + 1]) for i in U for j in V)
        su, sv = max(1, min((m0 - 1) // 6, int(1.1 * cell / (du or 1)))), max(1, min(n0 // 10, int(1.1 * cell / (dv or 1))))
        I, J = list(range(0, m0, su)), list(range(0, n0, sv))
        if I[-1] != m0 - 1:
            I.append(m0 - 1)
        if not wrap and J[-1] != n0 - 1:
            J.append(n0 - 1)
        if su > 1 or sv > 1:
            R = [[R[i][j] for j in J] for i in I]
        nv0 = n0 if wrap else n0 - 1
        A_, B_ = [i / (m0 - 1) for i in I], [j / nv0 for j in J] + [1.0]
        n, m = len(J), len(I)
        N = []
        for i in range(m):
            row = []
            for j in range(n):
                a, b = R[min(m - 1, i + 1)][j], R[max(0, i - 1)][j]
                c, d = (R[i][(j + 1) % n], R[i][j - 1]) if wrap else (R[i][min(n - 1, j + 1)], R[i][max(0, j - 1)])
                p0, p1, p2, q0, q1, q2 = a[0] - b[0], a[1] - b[1], a[2] - b[2], c[0] - d[0], c[1] - d[1], c[2] - d[2]
                w = (p1 * q2 - p2 * q1, p2 * q0 - p0 * q2, p0 * q1 - p1 * q0)
                l_ = math.hypot(*w) or 1.0
                if w[2] < 0:
                    l_ = -l_
                row.append((w[0] / l_, w[1] / l_, w[2] / l_))
            N.append(row)
        nn = n if wrap else n - 1
        for i in range(m - 1):
            for j in range(nn):
                k = (j + 1) % n
                u0, u1, v0, v1 = A_[i], A_[i + 1], B_[j], B_[j + 1]
                C = [(R[i][j], N[i][j], u0, v0), (R[i][k], N[i][k], u0, v1), (R[i + 1][k], N[i + 1][k], u1, v1), (R[i + 1][j], N[i + 1][j], u1, v0)]
                for A, B, D in ((C[0], C[1], C[2]), (C[0], C[2], C[3])):
                    (ax, ay, az), (bx, by, bz), (dx, dy, dz) = A[0], B[0], D[0]
                    den = (by - dy) * (ax - dx) + (dx - bx) * (ay - dy)
                    if abs(den) < 1e-9:
                        continue
                    rows = range(math.ceil(min(ay, by, dy) / cell - 0.5), math.floor(max(ay, by, dy) / cell - 0.5) + 1)
                    if not rows:                                              # between the middles of the squares
                        continue
                    across = range(math.ceil(min(ax, bx, dx) / cell - 0.5), math.floor(max(ax, bx, dx) / cell - 0.5) + 1)
                    if not across:
                        continue
                    na, nb, nd = A[1], B[1], D[1]
                    py, qy = by - dy, dy - ay
                    for jj in rows:
                        y = (jj + 0.5) * cell
                        px, qx = (dx - bx) * (y - dy), (ax - dx) * (y - dy)
                        for ii in across:
                            x = (ii + 0.5) * cell
                            p = (py * (x - dx) + px) / den
                            q = (qy * (x - dx) + qx) / den
                            s = 1 - p - q
                            if p < -1e-6 or q < -1e-6 or s < -1e-6:
                                continue
                            z = p * az + q * bz + s * dz
                            o = S.get((ii, jj))
                            if o is None or z > o[0]:
                                S[(ii, jj)] = (z, (p * na[0] + q * nb[0] + s * nd[0], p * na[1] + q * nb[1] + s * nd[1], p * na[2] + q * nb[2] + s * nd[2]), w_, p * A[2] + q * B[2] + s * D[2], p * A[3] + q * B[3] + s * D[3])
    melt = getattr(nets, "melt", 0)
    if melt:
        mats = nets.mats
        size = fill * min(box[2] - box[0], box[3] - box[1])
        r = max(1, round(melt * size / cell))
        tol = size * melt * 2.2
        same = (lambda a, b: mats[a] == mats[b]) if mats else (lambda a, b: True)
        whole = {k for k, q in enumerate(nets) if isinstance(q[1], Plates)}   # (a skin in one piece has no parts that would have to run together)
        for _ in range(2):
            for dx, dy in ((1, 0), (0, 1)):
                T = {}
                for (i, j), o in S.items():
                    z, (nx, ny, nz), w_ = o[0], o[1], o[2]
                    if w_ in whole:
                        T[(i, j)] = o
                        continue
                    for e in (-1, 1):
                        z1 = z
                        for q in range(1, r + 1):
                            p = S.get((i + e * q * dx, j + e * q * dy))
                            if p is None or abs(p[0] - z1) > tol or not (p[2] == w_ or same(p[2], w_)):
                                break
                            z1 = p[0]
                            nx, ny, nz = nx + p[1][0], ny + p[1][1], nz + p[1][2]
                    l_ = math.hypot(nx, ny, nz) or 1.0
                    T[(i, j)] = (z, (nx / l_, ny / l_, nz / l_), w_, o[3], o[4])
                S = T
        # where parts meet, less light gets in
        d1 = max(1, round(0.018 * size / cell))
        ring_ = [(round(d1 * q * math.cos(a)), round(d1 * q * math.sin(a)), d1 * q * cell) for q in (1, 2.2) for a in (k * TAU / 8 for k in range(8))]
        G = {}
        for (i, j), o in S.items():
            z, (nx, ny, nz) = o[0], o[1]
            s = 0.0
            kx, ky = -nx / max(0.3, nz), -ny / max(0.3, nz)                   # how the surface itself rises
            for a, b, d in ring_:
                p = S.get((i + a, j + b))
                if p:
                    h = p[0] - z - (kx * a + ky * b) * cell
                    if h > d * 0.35:
                        s += min(1.0, (h / d - 0.35) * 0.9)
            if o[2] in whole:                                                 # the line between two fingers that touch: the skin turns in from both sides
                for a, b, c in ((d1, 0, 0), (0, d1, 1)):
                    p, q = S.get((i - a, j - b)), S.get((i + a, j + b))
                    if p and q and p[2] == q[2] == o[2]:
                        s += 7.0 * min(0.8, max(0.0, p[1][c] - q[1][c] - 0.16) * 1.5)
            G[(i, j)] = o + (min(1.0, s / 7.0),)
        S = G
    return S


def lit(S, light=(-0.55, 0.65, 0.55)):
    """{(i, j): brightness 0 to 1}."""
    L = math.hypot(*light)
    lx, ly, lz = (q / L for q in light)
    return {k: (max(0.0, o[1][0] * lx - o[1][1] * ly + o[1][2] * lz) * 0.86 + 0.14 * o[1][2]) * (1 - 0.72 * o[5] if len(o) > 5 else 1) for k, o in S.items()}


def _dark(nets, S, light):
    """Dark glass stays dark, but for a streak of light."""
    T = lit(S, light)
    for k in (k for k, o in S.items() if o[2] in nets.dark) if getattr(nets, "dark", None) else ():
        u = S[k][4]
        T[k] = 0.62 if 0.30 < (u + S[k][3] * 0.12) % 1 < 0.36 else 0.02
    return T


def tones(nets, view, box, cell, light=(-0.55, 0.65, 0.55), fill=0.94):
    """{(i, j): brightness 0 to 1} of the thing on a grid of squares."""
    return _dark(nets, scan(nets, view, box, cell, fill), light)


def grain(put, T, cell, cols, gain=1.0, lift=0.0):
    """Lay tones down as nested square grain: cols from dark to light."""
    if not T:
        return
    n = len(cols) - 1
    lay = [set() for _ in range(n)]
    for (i, j), t in T.items():
        q = math.floor(min(0.999, max(0.0, t * gain + lift)) * n + level(i, j))
        for z in range(min(n, q)):
            lay[z].add((i, j))
    put(rects(list(T), cell), cols[0])
    for z in range(n):
        if lay[z]:
            put(rects(lay[z], cell), cols[z + 1])


# ---------------------------------------------------------------- odd heads and more solids (for shading: fine nets)
def _shift(nets, d=(0, 0, 0), k=1.0):
    return [([[tuple(p[i] * k + d[i] for i in range(3)) for p in row] for row in R], w, s) for R, w, s in nets]


def _tilt(nets, a, b=0.0):
    """Turn round the x axis, then the y axis."""
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)

    def f(p):
        x, y, z = p[0], p[1] * ca - p[2] * sa, p[1] * sa + p[2] * ca
        return x * cb + z * sb, y, -x * sb + z * cb
    return [([[f(p) for p in row] for row in R], w, s) for R, w, s in nets]


def ball(r, at=(0, 0, 0), n=14, sq=(1, 1, 1)):
    return [([[(at[0] + r * sq[0] * math.sin(math.pi * i / n) * math.cos(TAU * j / (2 * n)), at[1] + r * sq[1] * math.sin(math.pi * i / n) * math.sin(TAU * j / (2 * n)), at[2] - r * sq[2] * math.cos(math.pi * i / n)) for j in range(2 * n)] for i in range(n + 1)], True, True)]


def ring(R, r, nu=60, nv=16):
    return _net(lambda a, b: ((R + r * math.cos(TAU * b)) * math.cos(TAU * a), (R + r * math.cos(TAU * b)) * math.sin(TAU * a), r * math.sin(TAU * b)), nu, nv)


def limb(P, r, n=14):
    """A round-ended tube through the points P with radii r."""
    m = len(P)
    K = [(i / (m - 1), i) for i in range(m)]
    ax = [[(t, P[i][q]) for t, i in K] for q in range(3)]
    rr = [(t, r[i]) for t, i in K]
    path = lambda t: tuple(curve(ax[q], min(1, max(0, t))) + (0 if 0 <= t <= 1 else (P[-1][q] - P[-2][q]) * (t - 1) if t > 1 else (P[1][q] - P[0][q]) * t) for q in range(3))
    N = _tube(path, lambda t: curve(rr, t), 8 * m, n, False)
    return N + ball(r[0], P[0], 8) + ball(r[-1], P[-1], 8)


def _cap(row, z=None):
    c = tuple(sum(p[i] for p in row) / len(row) for i in range(3))
    return [([[tuple(c[i] + (p[i] - c[i]) * t for i in range(3)) for p in row] for t in (0.01, 0.5, 1)], True, False)]


HEADS = ("sliced", "twisted", "rings", "phones", "visor", "bubbles", "spring", "waves", "plain", "halves", "planet", "stripes")


def heads():
    """The kinds to choose from now."""
    from . import headnet
    return (*HEADS, "shades", "shades", "shades") if headnet.on() else HEADS


def odd_head(kind, rng):
    v, ch = rng.uniform, rng.choice
    R = _bust(96, 84)[0][0]
    view = turn(v(0.35, 0.8) * ch([-1, 1]) + math.pi / 2, v(-0.04, 0.14))
    H = [(R, True, True)]
    if kind == "sliced":                                                      # cut into slabs that have slid apart
        n = ch([5, 6, 8])
        cut = [0] + sorted(rng.sample(range(24, 92, 5), n - 1)) + [96]
        N = []
        e = ch([-1, 1])
        for q in range(n):
            a, b = cut[q], cut[q + 1]
            e = -e
            d = (v(-0.08, 0.08), e * v(0.08, 0.24) * (0.35 if q == 0 else 1), q * 0.05)
            S = _shift([(R[a:b + 1], True, True)], d)
            N += S + _cap(S[0][0][0]) + _cap(S[0][0][-1])
        return N, turn(v(0.4, 0.75) * ch([-1, 1]) + math.pi / 2, v(0.12, 0.26))
    if kind == "shades":
        G = _glasses()
        H = Soft(H + G, 0.0)
        H.dark = [1 + i for i, g in enumerate(G) if len(g[0]) == 3 and len(g[0][0]) == 48]
    if kind == "twisted":
        k = v(0.9, 1.7) * ch([-1, 1])
        H = [([[(p[0] * math.cos(k * (p[2] - 0.1)) - p[1] * math.sin(k * (p[2] - 0.1)), p[0] * math.sin(k * (p[2] - 0.1)) + p[1] * math.cos(k * (p[2] - 0.1)), p[2]) for p in row] for row in R], True, True)]
    elif kind == "rings":
        for i in range(ch([1, 2, 3])):
            H += _shift(_tilt(ring(v(0.95, 1.2), v(0.03, 0.07)), v(-0.6, 0.6), v(-0.5, 0.5)), (0, 0, 0.1 + 0.2 * i))
    elif kind == "phones":
        a = [i / 20 * math.pi for i in range(21)]
        H += limb([(-0.06, 0.6 * math.cos(q), 0.1 + 0.98 * math.sin(q)) for q in a], [0.075] * 21, 12)
        for s in (-1, 1):
            prof = [(0.01, 0.42), (0.2, 0.44), (0.3, 0.6), (0.33, 0.68), (0.3, 0.78), (0.2, 0.82), (0.01, 0.82)]
            H.append(([[(-0.04 + r * math.cos(TAU * j / 40), s * y, 0.1 + r * 1.15 * math.sin(TAU * j / 40)) for j in range(40)] for r, y in prof], True, True))
    elif kind == "visor":
        h = ch([0.06, 0.045, 0.08])
        rows = []
        for z, o in ((0.65 - h, 0.0), (0.65 - h, 0.12), (0.65 - h / 2, 0.15), (0.65 + h / 2, 0.15), (0.65 + h, 0.12), (0.65 + h, 0.0)):
            row = []
            F, B, w = 0.6, curve(BACK, 0.65), 0.5
            for j in range(61):
                an = (j / 60 - 0.5) * 3.7
                row.append(((F + B) / 2 + ((F - B) / 2 + o) * math.cos(an), (w + o * 0.8) * math.sin(an), z * 2.15 - 1.2))
            rows.append(row)
        H += [([rows[i], rows[i + 1]], False, False) for i in range(5)]
    elif kind == "bubbles":                                                   # built of balls
        H = []
        for i in range(2, 97, 5):
            for j in range(0, 84, 5):
                p = R[min(96, i + rng.randrange(-1, 2))][(j + (i % 2) * 2 + rng.randrange(-1, 2)) % 84]
                H += ball(v(0.085, 0.15), p, 7)
    elif kind in ("spring", "planet"):                                        # the lid is off
        c = 78
        H = [(R[:c + 1], True, True)]
        top = R[c]
        z = top[0][2]
        cx = sum(p[0] for p in top) / len(top)
        H += [([[(cx + (p[0] - cx) * q, p[1] * q, z - d) for p in top] for q, d in ((1, 0), (0.9, 0.0), (0.84, 0.06), (0.6, 0.2), (0.02, 0.24))], True, False)]
        if kind == "spring":
            n = ch([3, 4])
            L = v(0.9, 1.2)
            path = lambda t: (cx + 0.3 * math.cos(n * TAU * t) + 0.25 * t * t, 0.3 * math.sin(n * TAU * t), z - 0.1 + L * t)
            H += _tube(path, 0.07, n * 40, 12, False) + ball(0.24, (path(1)[0] - 0.1, path(1)[1], z + L + 0.1), 16)
        else:
            for i in range(ch([5, 7, 9])):
                r = v(0.09, 0.3)
                H += ball(r, (cx + v(-0.35, 0.35), v(-0.35, 0.35), z + 0.12 + i * 0.14 + r * 0.5), 14)
    elif kind == "waves":
        a, k = v(0.05, 0.09), v(11, 16)
        H = [([[(p[0] + a * math.sin(k * p[2] + 3 * p[1]) * (1 if p[2] > -0.9 else 0.3), p[1] * (1 + 0.6 * a * math.cos(k * p[2])), p[2]) for p in row] for row in R], True, True)]
    elif kind == "halves":                                                    # opened down the middle, a ball inside
        H = []
        g = v(0.2, 0.34)
        for s in (-1, 1):
            half = [[(p[0], s * max(0.0, s * p[1]) + s * g, p[2]) for p in row] for row in R]
            H += [(half, True, True)]
        H += ball(0.3, (0.05, 0, 0.25), 18)
        return H, turn(v(0.1, 0.3) * ch([-1, 1]) + math.pi / 2, v(0.0, 0.12))
    elif kind == "stripes":                                                   # only every other slice is left
        N = []
        w = ch([4, 5, 6])
        for a in range(0, 96 - w + 1, 2 * w):
            S = R[a:a + w + 1]
            N += [(S, True, True)] + _cap(S[0]) + _cap(S[-1])
        return N, turn(v(0.4, 0.8) * ch([-1, 1]) + math.pi / 2, v(0.16, 0.3))
    return H, view


def _puff(r, h, nu=40, nv=160, p=0.62):
    """A flat outline blown up like a cushion, standing up."""
    return _net(lambda u, t: (r(TAU * t) * math.sin(TAU * t) * math.sin(math.pi * u) ** p, -h * math.cos(math.pi * u), r(TAU * t) * math.cos(TAU * t) * math.sin(math.pi * u) ** p), nu, nv)


def _egg(r, at, sq=(1, 1, 1), tilt=(0, 0), n=18):
    return _shift(_tilt(ball(r, (0, 0, 0), n, sq), *tilt), at)


HANDS = ("open", "peace", "point", "rock", "ok", "thumb", "hold", "count", "call")
SIGNS = ("love", "vulcan", "fist")                                             # more of them: by chance only where handpose.late()


def hand(pose, rng, cuff=True, thing=None):
    """A hand by its bones: a palm, a thumb with its ball, and fingers that bend at three joints. The palm looks at us."""
    v, ch = rng.uniform, rng.choice
    from . import handpose
    real = handpose.on() and cuff
    W = [(0, 0.285), (0.12, 0.285), (0.3, 0.35), (0.55, 0.415), (0.8, 0.425), (0.94, 0.4), (1.02, 0.3), (1.06, 0.12)]
    D = [(0, 0.2), (0.12, 0.185), (0.35, 0.175), (0.7, 0.15), (0.9, 0.125), (1.0, 0.09), (1.06, 0.03)]
    c = lambda x, e: math.copysign(abs(x) ** e, x)
    N = _net(lambda a, b: (curve(W, a * 1.06) * c(math.cos(TAU * b), 0.85), curve(D, a * 1.06) * c(math.sin(TAU * b), 0.85), a * 1.06), 30, 44, True, False)
    # curl of each finger (little by little at the three joints) and how far they spread
    straight, folded = (0.1, 0.12, 0.08), (1.45, 1.75, 0.9)
    P = {"open": [straight] * 4, "peace": [(0.02, 0.05, 0.03), (0.02, 0.05, 0.03), folded, folded], "point": [(0.0, 0.06, 0.04), folded, folded, folded], "rock": [(0.02, 0.06, 0.04), folded, folded, (0.02, 0.06, 0.04)],
         "ok": [(0.95, 0.85, 0.5), (0.3, 0.2, 0.12), (0.16, 0.14, 0.1), (0.06, 0.1, 0.06)], "thumb": [folded] * 4, "hold": [(0.42, 0.5, 0.32), (0.36, 0.5, 0.3), (0.4, 0.5, 0.3), (0.5, 0.52, 0.32)], "count": [(0.02, 0.05, 0.03)] * 3 + [folded], "call": [folded, folded, folded, (0.05, 0.05, 0.04)], "love": [straight, folded, folded, straight], "vulcan": [straight] * 4, "fist": [folded] * 4}[pose]
    fan = {"open": v(0.85, 1.25), "peace": 1.0, "hold": 0.9, "ok": 1.1, "rock": 0.8, "count": 0.9, "call": 1.6}.get(pose, 0.5)
    spread = [-0.2 * fan, -0.055 * fan, 0.075 * fan, 0.24 * fan]
    if pose == "peace":
        spread = [-0.24, 0.13, 0.05, 0.12]
    for i, (x, z, L, r) in enumerate(((-0.305, 0.93, 0.7, 0.108), (-0.1, 0.98, 0.78, 0.112), (0.105, 0.95, 0.72, 0.106), (0.3, 0.86, 0.57, 0.092))):
        s, bend = spread[i], 0.0
        p = [x * 0.98, 0.0, z - 0.12]
        Q, Rr = [tuple(p)], [r * 1.04]
        p = [x, -0.005, z]
        for q, (part, cu) in enumerate(zip((0.44, 0.3, 0.26), P[i])):
            for half in (0.35, 0.65):                                         # a joint is a small bend, not a corner
                bend += cu * (0.62 if half == 0.35 else 0.38)
                d = (math.sin(s) * math.cos(bend), -math.sin(bend), math.cos(s) * math.cos(bend))
                p = [p[k] + d[k] * L * part * half for k in range(3)]
                Q.append(tuple(p))
                Rr.append(r * (1.0 - 0.06 * q - (0.05 if half == 0.65 and q < 2 else 0.0) - (0.1 if q == 2 and half == 0.65 else 0)))
        N += limb(Q, Rr, 20)
    # the ball of the thumb, the heel of the hand, the thumb
    N += _egg(0.3, (-0.2, -0.085, 0.36), (0.56, 0.4, 1.0), (0, -0.42)) + _egg(0.3, (0.22, -0.06, 0.34), (0.5, 0.36, 1.05), (0, 0.1))
    T = {"open": [(-0.2, -0.05, 0.28), (-0.37, -0.09, 0.48), (-0.54, -0.12, 0.68), (-0.64, -0.12, 0.84), (-0.7, -0.11, 0.96)], "hold": [(-0.2, -0.08, 0.28), (-0.38, -0.2, 0.46), (-0.5, -0.32, 0.64), (-0.55, -0.42, 0.78), (-0.54, -0.5, 0.88)],
         "ok": [(-0.2, -0.08, 0.28), (-0.36, -0.2, 0.46), (-0.44, -0.34, 0.64), (-0.44, -0.46, 0.8), (-0.4, -0.55, 0.93)], "thumb": [(-0.2, -0.06, 0.34), (-0.4, -0.12, 0.5), (-0.62, -0.14, 0.6), (-0.82, -0.12, 0.64), (-1.0, -0.08, 0.64)],
         "call": [(-0.2, -0.05, 0.28), (-0.4, -0.09, 0.44), (-0.6, -0.12, 0.58), (-0.76, -0.12, 0.66), (-0.9, -0.1, 0.7)]}.get(pose, [(-0.22, -0.08, 0.3), (-0.34, -0.2, 0.5), (-0.28, -0.35, 0.68), (-0.12, -0.43, 0.74), (0.02, -0.44, 0.74)])
    N += limb(T, [0.13, 0.122, 0.104, 0.108, 0.088], 20)
    if real:                                                                  # the skin of a true hand, from a scan (vsg/handpose.py)
        P, F = handpose.mesh("horns" if pose == "rock" else pose)
        N = [([[(-x, -z, y + 0.50) for x, y, z in P.tolist()]], Plates(F), False)]
        if pose == "ok":                                                      # from where one sees through the ring
            c, s_ = math.cos(0.60), math.sin(0.60)
            N = [([[(p[0] * c - p[1] * s_, p[0] * s_ + p[1] * c, p[2]) for p in row] for row in R], w, s) for R, w, s in N]
    mats = ["skin"] * len(N)
    if cuff:                                                                  # a sleeve, so the arm has an end
        for z0, z1, r, m in ((-0.78, -0.2, 0.36, "sleeve"), (-0.3, -0.06, 0.42, "cuff")):
            h = z1 - z0
            prof = [(0.02, 0.0), (0.86, 0.0), (0.97, 0.03), (1.0, 0.1), (1.0, h - 0.07), (0.96, h - 0.015), (0.86, h), (0.72, h - 0.03)]
            N.append(([[(r * a * math.cos(TAU * j / 60), r * 0.78 * a * math.sin(TAU * j / 60), z0 + b) for j in range(60)] for a, b in prof], True, False))
            mats.append(m)
        N += _net(lambda a, b: ((0.29 + 0.02 * math.cos(math.pi * a)) * math.cos(TAU * b), 0.205 * math.sin(TAU * b), -0.2 + 0.24 * a), 6, 40, True, False)
        mats.append("skin")
    if pose == "hold":
        k = thing or ch(["ball", "planet"])
        at = (-0.05, -0.62, 0.98)
        G = ball(0.36, at, 24)
        if k == "planet":
            G = ball(0.29, at, 24) + _shift(_tilt(ring(0.46, 0.035), 0.35, 0.3), at)
        elif k == "star":
            G = _shift(_net(lambda u, t: ((0.29 + 0.12 * math.cos(5 * TAU * t)) * math.sin(TAU * t) * math.sin(math.pi * u) ** 0.62, -0.17 * math.cos(math.pi * u), (0.29 + 0.12 * math.cos(5 * TAU * t)) * math.cos(TAU * t) * math.sin(math.pi * u) ** 0.62), 30, 120), at)
        elif k == "heart":
            G = _shift(_heart(24, 80), (0, 0, 0), 0.5)
            G = _shift([([[(p[0], p[1] * 0.8, p[2]) for p in row] for row in R], w, s) for R, w, s in G], (at[0], at[1] - 0.05, at[2] + 0.08))
        N += G
        mats += ["thing"] * len(G)
    if pose == "thumb":                                                       # lying on its side, the thumb up
        N = [([[(p[2], p[1], -p[0]) for p in row] for row in R], w, s) for R, w, s in N]
    e = ch([-1, 1])
    if e < 0:
        N = [([[(-p[0], p[1], p[2]) for p in row] for row in R], w, s) for R, w, s in N]
    view = turn(v(-0.3, 0.3), v(-0.02, 0.18), v(-0.2, 0.2) if pose != "thumb" else v(-0.08, 0.08))
    return Soft(N, 0.016, mats), view


FORMS = ("donuts", "blob", "star", "flower", "mushroom", "chain", "urchin", "horn", "twist", "ruffle", "hand", "peace", "pear", "balls", "steps")


def form(kind, rng):
    v, ch = rng.uniform, rng.choice
    if kind == "donuts":
        N, z = [], 0
        n = ch([4, 5])
        for i in range(n):
            R = 1.0 - (0.22 if i % 2 else 0) + v(-0.05, 0.05)
            r = v(0.2, 0.27)
            N += _shift(_tilt(ring(R - r, r, 70, 24), v(-0.07, 0.07), v(-0.07, 0.07)), (v(-0.08, 0.08), v(-0.08, 0.08), z))
            z += 1.72 * r
        return N, turn(0, v(0.3, 0.55))
    if kind == "blob":
        W = [(v(1.2, 2.6), v(1.2, 2.6), v(1.2, 2.6), v(0, 6), v(0.1, 0.2)) for _ in range(5)]

        def f(a, b):
            d = (math.sin(math.pi * a) * math.cos(TAU * b), math.sin(math.pi * a) * math.sin(TAU * b), -math.cos(math.pi * a))
            r = 1 + sum(h * math.sin(x * d[0] * 1.5 + y * d[1] * 1.5 + z * d[2] * 1.5 + q) for x, y, z, q, h in W)
            return tuple(r * q for q in d)
        return _net(f, 60, 100), turn(v(0, 3), v(-0.2, 0.5))
    if kind == "star":
        k = ch([4, 5, 5, 6])
        return _puff(lambda t: 0.72 + 0.3 * math.cos(k * t) + 0.05 * math.cos(2 * k * t), v(0.3, 0.42)), turn(v(-0.6, 0.6), v(0.05, 0.3), v(-0.25, 0.25))
    if kind == "flower":
        k = ch([5, 6, 7, 8])
        return _puff(lambda t: 0.62 + 0.38 * abs(math.cos(k * t / 2)) ** 0.75, 0.3) + ball(0.34, (0, -0.16, 0), 20), turn(v(-0.6, 0.6), v(0.1, 0.35), v(-0.3, 0.3))
    if kind == "mushroom":
        T = [(0, 0.32), (0.18, 0.27), (0.45, 0.24), (0.56, 0.3)]
        C = [(0, 0.24), (0.02, 0.6), (0.06, 0.94), (0.14, 1.02), (0.3, 0.98), (0.55, 0.8), (0.8, 0.46), (0.94, 0.2), (1, 0.01)]
        N = _spin(lambda u: curve(T, u * 0.56), -1.2, 0.05, 30, 60) + _spin(lambda u: max(0.005, curve(C, u)), -0.1, 0.95, 60, 80)
        for i in range(15):                                                   # spots
            a, u = i * 2.4, (i + 0.8) / 16
            r = curve(C, u)
            N += ball(v(0.08, 0.16), (r * math.cos(a), r * math.sin(a), -0.1 + 1.05 * u), 9, (1, 1, 0.6))
        return N, turn(v(0, 6), v(0.12, 0.4), v(-0.15, 0.15))
    if kind == "chain":
        N = []
        for i in range(4):
            L = [([[(p[0] * 0.62, p[1] * 1.0, p[2]) for p in row] for row in R], w, s) for R, w, s in ring(0.62, 0.15, 70, 20)]
            L = [([[((p[1], p[0], p[2]) if i % 2 else (p[1], p[2], p[0])) for p in row] for row in R], w, s) for R, w, s in L]
            N += _shift(L, (i * 0.94, 0, 0))
        return N, turn(v(0.3, 0.8), v(0.3, 0.6), v(0.4, 0.9) * ch([-1, 1]))
    if kind == "urchin":
        n = ch([26, 40, 60])
        D = [(math.sqrt(1 - z * z) * math.cos(i * 2.39996), math.sqrt(1 - z * z) * math.sin(i * 2.39996), z) for i in range(n) for z in (1 - 2 * (i + 0.5) / n,)]
        w, h = 0.55 / math.sqrt(n) * 1.9, v(0.4, 0.75)

        def f(a, b):
            d = (math.sin(math.pi * a) * math.cos(TAU * b), math.sin(math.pi * a) * math.sin(TAU * b), -math.cos(math.pi * a))
            q = math.acos(min(1, max(p[0] * d[0] + p[1] * d[1] + p[2] * d[2] for p in D)))
            return tuple((0.7 + h * math.exp(-(q / w) ** 2 * 2.2)) * x for x in d)
        return _net(f, 110, 180), turn(v(0, 3), v(0.1, 0.6))
    if kind == "horn":
        k = v(1.7, 2.4)
        return _tube(lambda t: ((0.25 + 0.75 * t) * math.cos(k * TAU * t), (0.25 + 0.75 * t) * math.sin(k * TAU * t), 1.5 * max(0, 1 - t) ** 1.2), lambda t: (0.05 + 0.27 * max(0, t)) * (1 + 0.07 * math.cos(t * 190)), 420, 30, False) + ball(0.05, (0.25, 0, 1.5), 8), turn(v(0, 6), v(0.5, 1.0))
    if kind == "twist":                                                       # a square bar wrung like a cloth
        k, q = v(2.5, 5) * ch([-1, 1]), ch([4, 5, 6])

        def f(a, b):
            z = a * 2.6 - 1.3
            r = (0.5 + 0.13 * math.cos(q * TAU * b)) * (0.75 + 0.55 * (2 * a - 1) ** 2)
            t = TAU * b + k * z
            return r * math.cos(t), r * math.sin(t), z
        N = _net(f, 100, 120, True, False)
        return N + _cap(N[0][0][-1]), turn(v(0, 3), v(0.2, 0.45), v(-0.35, 0.35))
    if kind == "ruffle":
        k = ch([7, 9, 12])
        return _net(lambda a, b: ((1 + (0.36 + 0.09 * math.cos(k * TAU * a)) * math.cos(TAU * b)) * math.cos(TAU * a), (1 + (0.36 + 0.09 * math.cos(k * TAU * a)) * math.cos(TAU * b)) * math.sin(TAU * a), (0.36 + 0.09 * math.cos(k * TAU * a)) * math.sin(TAU * b)), 240, 40), turn(v(0, 1), v(0.5, 0.9), v(-0.4, 0.4))
    if kind in ("hand", "peace"):
        return hand("open" if kind == "hand" else "peace", rng)
    if kind == "pear":
        T = [(0, 0.05), (0.04, 0.42), (0.14, 0.78), (0.28, 0.9), (0.45, 0.78), (0.62, 0.5), (0.8, 0.38), (0.92, 0.27), (1, 0.04)]
        return _spin(lambda u: curve(T, u), -1.0, 1.0, 70, 80) + limb([(0, 0, 0.95), (0.05, 0, 1.15), (0.14, 0, 1.32)], [0.045, 0.04, 0.05], 10), turn(v(-0.5, 0.5), v(0.1, 0.35), v(-0.25, 0.25))
    if kind == "balls":                                                       # a heap
        N, L = [], []
        for _ in range(400):
            r = v(0.14, 0.42)
            p = (v(-1, 1), v(-1, 1), v(-1, 1))
            if math.hypot(*p) + r < 1.15 and all(math.dist(p, q) > (r + s) * 0.97 for q, s in L):
                L.append((p, r))
                N += ball(r, p, 16)
        return N, turn(v(0, 3), v(0.1, 0.5))
    if kind == "steps":                                                       # discs piled into a spiral stair
        N = []
        for i in range(12):
            a = i * 0.45
            N += _shift(_spin(lambda u: 0.42 if 0.02 < u < 0.98 else 0.4, 0, 0.16, 6, 50, True), (0.5 * math.cos(a), 0.5 * math.sin(a), i * 0.19)) + _shift(_net(lambda u, t: (0.42 * u * math.cos(TAU * t), 0.42 * u * math.sin(TAU * t), 0.16), 4, 50, True, False), (0.5 * math.cos(a), 0.5 * math.sin(a), i * 0.19))
        return N, turn(v(0, 6), v(0.35, 0.6))
    raise KeyError(kind)
