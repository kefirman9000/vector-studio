"""Bright solids and hard light (own designs):
  solid_burst   - cones, cubes, rods, bent tubes and balls flying apart, every face a glowing blend of colours
  neon_cubes    - cubes on black made only of stripes and dots, some of them stepping out of the pattern
  ink_blocks    - a block plan of flat bright slabs with heavy black outlines and black sides, in a frame
  sun_steps     - stairs, leaning beams and columns in flat colours, with true hard shadows over floor, steps and wall
  square_discs  - squares inside squares with discs, turning slowly across the page
  prism_lights  - a grid of triangles that fade from grey to a rainbow, with glowing lights and a big ribbon"""
import math

from pyclipper import ClipperException

from .core import Doc, Shape, luminance, mix, polygon
from .geoart import AND, SUB, _clip, _ell, _out, _page, _polys, _put
from .geoart16 import _colors
from .overprint import SC, _to_path, _union
from .retro3d import seal

TAU = math.tau
_LAB = {}


def _lab(h):
    if h not in _LAB:
        r, g, b = (((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5))
        l, m, s = (max(0, v) ** (1 / 3) for v in (0.4122 * r + 0.5363 * g + 0.0515 * b, 0.2119 * r + 0.6807 * g + 0.1074 * b, 0.0883 * r + 0.2817 * g + 0.63 * b))
        _LAB[h] = (0.2105 * l + 0.7936 * m - 0.0041 * s, 1.978 * l - 2.4286 * m + 0.4506 * s, 0.0259 * l + 0.7828 * m - 0.8087 * s)
    return _LAB[h]


def _hex(L, a, b):
    l, m, s = (L + 0.3963 * a + 0.2158 * b) ** 3, (L - 0.1056 * a - 0.0639 * b) ** 3, (L - 0.0895 * a - 1.2915 * b) ** 3
    o = "#"
    for v in (4.0767 * l - 3.3077 * m + 0.231 * s, -1.2684 * l + 2.6098 * m - 0.3413 * s, -0.0042 * l - 0.7034 * m + 1.7076 * s):
        v = min(1.0, max(0.0, v))
        o += f"{round(255 * (12.92 * v if v < 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)):02X}"
    return o


def blend(cols, t):
    """A colour t (0 to 1) of the way along a row of colours, mixed so that it never turns muddy."""
    t = min(1.0, max(0.0, t)) * (len(cols) - 1)
    i = min(len(cols) - 2, int(t))
    f = t - i
    f = f * f * (3 - 2 * f) * 0.5 + f * 0.5
    a, b = _lab(cols[i]), _lab(cols[i + 1])
    return _hex(*(a[k] + (b[k] - a[k]) * f for k in range(3)))


def _fade(doc, layer, P, a, b, cols, step):
    """Fill P with a smooth blend from point a to point b (every band runs on under the next: no seams)."""
    if not P:
        return
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    dx, dy = dx / L, dy / L
    n = max(6, min(90, round(L / step)))
    far = L * 6 + 4000
    last = None
    for i in range(n):
        c = blend(cols, (i + 0.5) / n)
        if c == last:
            continue
        last = c
        s = -far if i == 0 else L * i / n
        band = [(a[0] + dx * s - dy * far, a[1] + dy * s + dx * far), (a[0] + dx * far - dy * far, a[1] + dy * far + dx * far), (a[0] + dx * far + dy * far, a[1] + dy * far - dx * far), (a[0] + dx * s + dy * far, a[1] + dy * s - dx * far)]
        Q = P if i == 0 else _clip(_polys([band]), P, AND)
        if not Q:
            break
        _put(doc, layer, Q, c)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _unit(a):
    n = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


def _hull(P):
    P = sorted(set((round(x, 4), round(y, 4)) for x, y in P))
    if len(P) < 3:
        return []

    def half(Q):
        o = []
        for p in Q:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (p[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (p[0] - o[-2][0]) <= 0:
                o.pop()
            o.append(p)
        return o[:-1]
    return half(P) + half(P[::-1])


# ---------------------------------------------------------------- solids flying apart
#        ground, ramps for lit things
GLOW = [("#FFF7F4", [["#FFE9A0", "#FFA800", "#FF5A1F", "#E6007E"], ["#FF2BD6", "#C2005C", "#FFB01F", "#FFF3B0"], ["#00FFE0", "#00B8E6", "#0A4FB8", "#FF3BD0"], ["#06324A", "#6A0090", "#E6109A", "#FF8A3A"], ["#FFD9B8", "#FF8FA0", "#FFB8F8", "#8CF4FF"], ["#003F3A", "#007A70", "#20D8B0", "#FFE0B0"], ["#FF7A00", "#FF9A2A", "#0A4A58", "#8CEBD8"], ["#FFF6C0", "#FFC0B0", "#FF4F6E", "#8A005A"]]),
        ("#120A2A", [["#FFE45C", "#FF8A1F", "#FF2E7E", "#7A18D8"], ["#5CF4FF", "#2F8BFF", "#5A2BE0", "#24104A"], ["#FFB8E8", "#FF4FB0", "#A01FD0", "#2A1C8A"], ["#B8FFD8", "#1FD8A8", "#0A7AB0", "#2A1C7A"], ["#FFF0D0", "#FFB07A", "#FF5A7A", "#A0208A"], ["#C8B8FF", "#7A6AFF", "#2F3FE0", "#120F5A"]]),
        ("#EAF6FF", [["#0A2A8A", "#1F6AF0", "#5CC8FF", "#F0FFFF"], ["#FF5A3A", "#FF9A4A", "#FFE08A", "#FFFFFF"], ["#0A5C6A", "#12B0A0", "#A8F4D0", "#FFF8C8"], ["#3A1F8A", "#7A5AF0", "#F0A8FF", "#FFE8F0"], ["#C8103A", "#FF4F6A", "#FFB0A0", "#FFF0D8"]]),
        ("#FFE9D6", [["#5A0F3A", "#C81F4A", "#FF6A3A", "#FFD07A"], ["#0F3A4A", "#1F7A7A", "#8AD0A8", "#FFF0C0"], ["#FF8A5A", "#FFB88A", "#FFE8C8", "#8AD8D0"], ["#3A1A5A", "#8A3A9A", "#F07AA0", "#FFD0B0"], ["#F0A010", "#FFC84A", "#FFF0B0", "#FF8A6A"]]),
        ("#0B1F2E", [["#F8FFB0", "#A8F03A", "#1FC88A", "#0A5A7A"], ["#FFD0F0", "#FF6AD0", "#8A3AF0", "#1F2A9A"], ["#FFF0A0", "#FFB02A", "#FF5A3A", "#8A1A5A"], ["#C0FFFF", "#2AD8F0", "#1A7AE0", "#1A2A7A"]])]


class _Solids:
    """Shaded solids for a flat page: x right, y down, z towards us."""

    def __init__(o, doc, rng, step):
        o.d, o.rng, o.step = doc, rng, step

    def mesh(o, G, C):
        """A grid of points with a colour for every cell. Cells run on under their neighbours."""
        n, k = len(G) - 1, len(G[0]) - 1
        for i in range(n):
            a = min(n, i + 2)
            for j in range(k):
                b = min(k, j + 2)
                ring = [G[i][q] for q in range(j, b + 1)] + [G[q][b] for q in range(i + 1, a + 1)] + [G[a][q] for q in range(b - 1, j - 1, -1)] + [G[q][j] for q in range(a - 1, i, -1)]
                o.d.add("Solids", Shape(polygon(ring), fill=C(i / max(1, n - 1), j / max(1, k - 1))))

    def turn(o):
        """Three axes, turned at random but never flat on."""
        v = o.rng.uniform
        while True:
            a = _unit((v(-1, 1), v(-1, 1), v(-1, 1)))
            b = _unit(_cross(a, (v(-1, 1), v(-1, 1), v(-1, 1))))
            c = _cross(a, b)
            if min(abs(a[2]), abs(b[2]), abs(c[2])) > 0.28:
                return a, b, c

    def poly(o, x, y, V, F, ramps):
        for f in F:
            P = [V[i] for i in f]
            n = _cross(tuple(P[1][i] - P[0][i] for i in range(3)), tuple(P[2][i] - P[0][i] for i in range(3)))
            c = [sum(p[i] for p in P) / len(P) for i in range(3)]
            if _dot(n, c) < 0:
                n = tuple(-q for q in n)
            if n[2] <= 1e-6:
                continue
            Q = [(x + p[0], y + p[1]) for p in P]
            i = o.rng.randrange(len(Q))
            j = (i + len(Q) // 2) % len(Q)
            a, b = Q[i], Q[j]
            if o.rng.random() < 0.5:                                          # along an edge instead of corner to corner
                b = ((Q[j][0] + Q[(j + 1) % len(Q)][0]) / 2, (Q[j][1] + Q[(j + 1) % len(Q)][1]) / 2)
                a = ((Q[i][0] + Q[(i + 1) % len(Q)][0]) / 2, (Q[i][1] + Q[(i + 1) % len(Q)][1]) / 2)
            _fade(o.d, "Solids", _polys([Q]), a, b, ramps(), o.step)

    def cube(o, x, y, r, ramps):
        a, b, c = o.turn()
        s, t = r * 0.62, r * 0.62 * o.rng.choice([1, 1, 1.35])
        V = [tuple(a[i] * s * p + b[i] * s * q + c[i] * t * w for i in range(3)) for p in (-1, 1) for q in (-1, 1) for w in (-1, 1)]
        o.poly(x, y, V, [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], ramps)

    def spike(o, x, y, r, ramps):
        """A pyramid on three or four sides."""
        a, b, c = o.turn()
        n = o.rng.choice([3, 4])
        V = [tuple((a[i] * math.cos(TAU * k / n) + b[i] * math.sin(TAU * k / n)) * r * 0.72 - c[i] * r * 0.38 for i in range(3)) for k in range(n)] + [tuple(c[i] * r * 1.0 for i in range(3))]
        o.poly(x, y, V, [tuple(range(n))] + [(k, (k + 1) % n, n) for k in range(n)], ramps)

    def cone(o, x, y, r, ramp, cap):
        v = o.rng.uniform
        t, dz = v(0, TAU), v(-0.62, 0.35)
        q = math.sqrt(1 - dz * dz)
        d = (q * math.cos(t), q * math.sin(t), dz)
        u = _unit(_cross(d, (0, 0, 1)))
        w = _cross(u, d)
        if w[2] < 0:
            w = tuple(-k for k in w)
        h, R = r * 1.75, r * v(0.46, 0.62)
        rim = lambda a: (x - d[0] * h * 0.42 + R * (math.cos(a) * u[0] + math.sin(a) * w[0]), y - d[1] * h * 0.42 + R * (math.cos(a) * u[1] + math.sin(a) * w[1]))
        tip = (x + d[0] * h * 0.58, y + d[1] * h * 0.58)
        k = (R / h) * dz / w[2]                                               # sides we see: sin(a) > -k
        a0 = -math.asin(max(-1, min(1, k)))
        a1 = math.pi - a0
        n = max(24, min(80, round(R * 2.6 / o.step)))
        A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        E = [rim(a) for a in A]
        for i in range(n):
            f = 0.5 - 0.5 * math.cos(math.pi * (i + 0.5) / n)
            o.d.add("Solids", Shape(polygon([tip] + E[i:]), fill=blend(ramp, f)))
        if dz < -0.03:
            B = [rim(TAU * i / 90) for i in range(90)]
            m = o.rng.uniform(0, TAU)
            _fade(o.d, "Solids", _polys([B]), rim(m), rim(m + math.pi), cap, o.step)

    def tube(o, L, R, ramp, cap, squash=0.34):
        """A round tube along the points L; its first end faces us."""
        n = len(L) - 1
        T = [_unit((L[min(n, i + 1)][0] - L[max(0, i - 1)][0], L[min(n, i + 1)][1] - L[max(0, i - 1)][1], 0)) for i in range(n + 1)]
        k = max(10, min(26, round(2 * R / o.step)))
        S = [-math.cos(math.pi * j / k) for j in range(k + 1)]
        G = [[(p[0] - t[1] * R * s + t[0] * R * squash * math.sqrt(max(0, 1 - s * s)), p[1] + t[0] * R * s + t[1] * R * squash * math.sqrt(max(0, 1 - s * s))) for s in S] for p, t in zip(L, T)]
        pale, deep = o.pale, o.deep

        def C(a, b):
            c = blend(ramp, a * 0.94 + b * 0.06)
            hi = math.exp(-((b - 0.3) / 0.17) ** 2)
            return mix(mix(c, deep, 0.34 * max(0.0, b - 0.5) / 0.5), pale, 0.3 * hi)
        o.mesh(G, C)
        p, t = L[0], T[0]
        B = [(p[0] - t[1] * R * math.cos(a) + t[0] * R * squash * math.sin(a), p[1] + t[0] * R * math.cos(a) + t[1] * R * squash * math.sin(a)) for a in (TAU * i / 72 for i in range(72))]
        _fade(o.d, "Solids", _polys([B]), B[0], B[36], cap, o.step)

    def ball(o, x, y, r, ramp, a=-2.2):
        n = max(10, min(64, round(r / o.step * 1.4)))
        for i in range(n):
            t = i / n
            q = 0.42 * r * t
            o.d.add("Solids", Shape(polygon(_ell(x + q * math.cos(a), y + q * math.sin(a), r * (1 - t) , r * (1 - t), n=80 if r > o.step * 8 else 36)), fill=blend(ramp, (i + 0.5) / n)))


def _wave(rng, x, y, a, L, amp, n=64):
    """A line that leaves in one direction and swings from side to side."""
    turns, ph = rng.choice([0.75, 1.0, 1.25, 1.5]), rng.choice([0, math.pi])
    P = []
    for i in range(n + 1):
        s = i / n
        u, w = (s - 0.5) * L, amp * math.sin(TAU * turns * s + ph)
        P.append((x + u * math.cos(a) - w * math.sin(a), y + u * math.sin(a) + w * math.cos(a)))
    return P


def solid_burst(rng, W, H, pal=None):
    bg, R = _colors(rng, GLOW)
    doc = Doc(W, H, bg)
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    dark = luminance(bg) < 0.3
    o = _Solids(doc, rng, m * 0.0045)
    o.pale, o.deep = mix(R[0][0], "#FFFFFF", 0.6), min((c for r in R for c in r), key=luminance)
    bag = []

    def ramp(turn=True):
        if not bag:
            bag.extend(rng.sample(R, len(R)))
        r = bag.pop()
        return r[::-1] if turn and rng.random() < 0.5 else r
    far = lambda c: sum((p - q) ** 2 for p, q in zip(_lab(c), _lab(bg))) ** 0.5

    def rich():
        """A row of colours for a tube: none of them close to the ground."""
        r = [c for c in ramp() if far(c) > 0.2]
        return r if len(r) > 1 else R[0][:3]
    how = ch(["burst", "burst", "sweep", "ring"])
    cx, cy = W * v(0.46, 0.54), H * v(0.46, 0.54)
    tilt = v(-0.35, 0.35) if W >= H else v(1.2, 1.9)
    ax, ay = (W * 0.44, H * 0.4) if W >= H else (H * 0.44, W * 0.4)
    n = rng.randint(20, 27)
    D = []
    kinds = []
    for i in range(n):
        if not kinds:
            kinds = rng.sample(["cone", "cube", "wave", "cone", "cube", "ball", "rod", "spike", "wave"], 9)
        k = kinds.pop()
        for q in range(60):
            t = v(0, TAU)
            f = i / n
            if how == "ring":
                u = v(0.62, 0.95)
            else:
                u = min(1.0, f ** 0.75 + v(-0.08, 0.16)) if i else 0.05
            x, y = ax * u * math.cos(t), ay * u * math.sin(t) * (0.55 if how == "sweep" else 1.0)
            c, s = math.cos(tilt if how != "burst" else 0), math.sin(tilt if how != "burst" else 0)
            if W < H and how == "burst":
                x, y = y, x
            x, y = cx + x * c - y * s, cy + x * s + y * c
            r = m * (0.205 - 0.14 * (f if how != "ring" else abs(math.sin(i * 2.4)))) * v(0.85, 1.15)
            if not (r * 0.9 < x < W - r * 0.9 and r * 0.9 < y < H - r * 0.9):
                continue
            if all(math.hypot(x - a, y - b) > (r + c_) * (0.66 if q < 45 else 0.5) for a, b, c_, _k, _z in D):
                D.append((x, y, r, k, v(0, 1) - f * 0.5))
                break
    D.sort(key=lambda d: d[4])
    for x, y, r, k, _z in D:
        if k == "cone":
            o.cone(x, y, r * 1.05, ramp(), ramp())
        elif k == "cube":
            o.cube(x, y, r, ramp)
        elif k == "spike":
            o.spike(x, y, r, ramp)
        elif k == "ball":
            o.ball(x, y, r * 0.55, ramp(False)[::-1] if dark else sorted(ramp(), key=luminance))
        elif k == "rod":
            a, L = v(0, TAU), r * v(1.3, 1.7)
            o.tube([(x + math.cos(a) * L * (s - 0.5) * 1.5, y + math.sin(a) * L * (s - 0.5) * 1.5) for s in (i / 30 for i in range(31))], r * v(0.17, 0.28), rich(), ramp())
        else:
            L = r * v(2.3, 3.0)
            o.tube(_wave(rng, x, y, v(0, TAU), L, r * v(0.24, 0.36)), r * v(0.15, 0.22), rich(), ramp())
    bead = sorted(ramp(), key=luminance)[1:]
    for _ in range(rng.randint(14, 24)):                                      # small beads in the open spaces
        x, y, r = W * v(0.06, 0.94), H * v(0.08, 0.92), m * v(0.005, 0.011)
        if all(math.hypot(x - a, y - b) > c * 1.15 + r for a, b, c, _k, _z in D):
            o.ball(x, y, r, bead)
    seal(doc, W, H)
    title = "Floating Gradient Solids, Cones, Cubes, Pyramids, Balls And Bent Tubes Flying Apart, Vibrant Abstract 3D Geometry Background"
    return doc, _out("solid_burst", "Floating Gradient Solids", title, ["Flying 3D Shapes", "Gradient Geometric Solids", "Vibrant Shape Explosion"], "Simple solids drift apart, every face a blend of bright colours.", ["3d", "gradient", "cone", "cube", "sphere", "tube", "floating", "vibrant", "composition", "dynamic"], [r[1] for r in R[:4]], bg)


# ---------------------------------------------------------------- cubes out of stripes and dots
NEON = [("#050505", ["#FF0A50", "#FFB000", "#BE00BE", "#0AB4FF", "#1414FF", "#8CDC00"]), ("#0A0A1E", ["#FF5A3C", "#FFD23C", "#3CE6C8", "#3C8CFF", "#F078FF"]), ("#F6F1E4", ["#E63228", "#1E46C8", "#F0A000", "#0A8C6E", "#141414"]),
        ("#0B0B0B", ["#FFFFFF", "#FF3C28", "#A0A0AA", "#FFC828"]), ("#1A0A2E", ["#FF3CA0", "#FF8C3C", "#7850FF", "#28DCDC", "#FFF078"]), ("#04201C", ["#00E6A0", "#FFE65A", "#FF7850", "#F5F5E6", "#28AAF0"]), ("#FFF3F6", ["#FF2D6E", "#6E28DC", "#00AFC8", "#FFA01E", "#1E1446"])]


def neon_cubes(rng, W, H, pal=None):
    bg, C = _colors(rng, NEON)
    doc = Doc(W, H, bg)
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    page = _page(W, H)
    s = m / ch([2.6, 3.2, 3.9, 4.8])                                          # edge of a cube
    c30 = math.cos(math.pi / 6)
    X, Y, Z = (c30 * s, s / 2), (-c30 * s, s / 2), (0, -s)
    nd = ch([5, 5, 6])
    nl = ch([9, 11, 13])
    ox, oy = v(0, 1) * s, v(0, 1) * s
    how = ch(["islands", "islands", "steps", "all"])
    f1, f2 = v(0, 6), v(0, 6)
    faces = ((X, Y), (X, Z), (Y, Z))
    T = []
    ny = int(H / (1.5 * s)) + 3
    nx = int(W / (2 * c30 * s)) + 3
    for j in range(-2, ny):
        for i in range(-2, nx):
            x, y = ox + (i + 0.5 * (j % 2)) * 2 * c30 * s - s, oy + j * 1.5 * s - s
            # where the pattern stands out as whole cubes
            h = math.sin(x / m * 3.6 + f1) + math.sin(y / m * 3.9 + f2) + v(-0.7, 0.7)
            up = {"islands": h > 0.15, "steps": (i + j // 2) % 3 != 1, "all": True}[how]
            cs = rng.sample(C, 3)
            T.append((x, y, up, cs))
    for x, y, up, cs in T:
        # corner of the cube nearest to us at x, y
        tilt = rng.random()
        for q, (a, b) in enumerate(faces):
            if q == 0:
                p0 = (x + Z[0] - X[0] - Y[0], y + Z[1] - X[1] - Y[1])
            elif q == 1:
                p0 = (x - X[0], y - X[1])                                     # the left side
            else:
                p0 = (x - Y[0], y - Y[1])                                     # the right side
            at = lambda u, w, p0=p0, a=a, b=b: (p0[0] + a[0] * u + b[0] * w, p0[1] + a[1] * u + b[1] * w)
            P = _clip(_polys([[at(0, 0), at(1, 0), at(1, 1), at(0, 1)]]), page, AND)
            if not P:
                continue
            col = cs[q]
            lines = up if tilt > 0.12 else rng.random() < 0.6
            if how == "all":
                lines = q != 0 or (i + j) % 2
            if lines:
                along = rng.random() < 0.5
                w0, w1 = ch([(0.5, 0.5), (0.72, 0.72), (0.14, 0.14), (0.85, 0.1), (0.1, 0.85), (0.3, 0.3)])
                R = []
                for k in range(nl):
                    d = (w0 + (w1 - w0) * k / (nl - 1)) / nl
                    a0 = (k + 0.5) / nl - d / 2
                    R.append([at(0, a0), at(1, a0), at(1, a0 + d), at(0, a0 + d)] if along else [at(a0, 0), at(a0, 1), at(a0 + d, 1), at(a0 + d, 0)])
                _put(doc, "Pattern", _clip(_union(_polys(R)), P, AND), col)
            else:
                r0, r1 = ch([(0.2, 0.2), (0.3, 0.3), (0.13, 0.13), (0.34, 0.1), (0.1, 0.34), (0.24, 0.24)])
                R = []
                for g in range(nd):
                    for k in range(nd):
                        x1, y1 = at((g + 0.5) / nd, (k + 0.5) / nd)
                        r = s / nd * (r0 + (r1 - r0) * (g + k) / (2 * nd - 2))
                        R.append(_ell(x1, y1, r, r, n=28))
                _put(doc, "Pattern", _clip(_union(_polys(R)), P, AND), col)
    seal(doc, W, H)
    dark = luminance(bg) < 0.3
    title = f"Isometric Cubes Made Of Stripes And Dots In Bright Colors On A {'Dark' if dark else 'Light'} Background, Bold Optical Geometric Pattern"
    return doc, _out("neon_cubes", "Stripe And Dot Cubes", title, ["Isometric Stripe Cubes", "Striped Cube Pattern", "Bright Dotted Cubes"], "Cubes that exist only as stripes and dots.", ["isometric", "cubes", "stripes", "dots", "pattern", "optical", "bright", "lines", "tessellation", "illusion"], C[:4], bg)


# ---------------------------------------------------------------- slabs with black sides
SLAB = [("#E3E7EA", "#1B1B1B", ["#F25A4A", "#8A5FA3", "#276BDE", "#F6B40E", "#15A05E"]), ("#F4EBDD", "#14213D", ["#E63946", "#F4A261", "#2A9D8F", "#F1FAEE", "#457B9D"]), ("#101014", "#F2EFE6", ["#FF5A3C", "#3C5AFF", "#FFC83C", "#14A078", "#17171C"]),
        ("#FFF6E8", "#2A0F3A", ["#FF6FA0", "#FFB23C", "#7A4FE0", "#35C8C0", "#FFF0C0"]), ("#DDE8DF", "#10261F", ["#0F8A5F", "#F2C230", "#F06A40", "#BFE3C0", "#2C5FA8"]), ("#EDE4F5", "#1A1030", ["#5B2FD0", "#FF5D73", "#FFCB47", "#A9D6FF", "#FFFFFF"])]


def ink_blocks(rng, W, H, pal=None):
    paper, ink, C = _colors(rng, SLAB)
    doc = Doc(W, H, paper)
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    mg = m * ch([0.05, 0.05, 0.075])
    fr = _polys([[(mg, mg), (W - mg, mg), (W - mg, H - mg), (mg, H - mg)]])
    _put(doc, "Ground", fr, ink)
    lw = m * ch([0.0045, 0.0055])
    c30 = math.cos(math.pi / 6)
    u = m * 0.034
    to = lambda x, y, z: (W / 2 + (x - y) * c30 * u, H / 2 + (x + y) * 0.5 * u - z * u)
    N = int((W / c30 + H * 2) / u / 2 / 1.0) + 4                              # half the side of the plan

    def block(x0, y0, x1, y1, z0, z1, c, g=0.16):
        x0, y0, x1, y1 = x0 + g, y0 + g, x1 - g, y1 - g
        if x1 - x0 < 0.2 or y1 - y0 < 0.2:
            return
        P = [to(*p) for p in ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
        lo = [to(*p) for p in ((x1, y0, z0), (x1, y1, z0), (x0, y1, z0))]
        if max(p[0] for p in P) < 0 or min(p[0] for p in P) > W or max(p[1] for p in lo) < 0 or min(p[1] for p in P) > H:
            return
        body = _polys([[P[0], P[1], lo[0], lo[1], lo[2], P[3]]])
        _put(doc, "Blocks", _clip(body, fr, AND), ink, ink, lw)
        T = _clip(_clip(_polys([P]), fr, AND), body, AND)
        _put(doc, "Blocks", T, c, ink, lw)

    def tower(x0, y0, x1, y1, z, c, c2):
        w, d = x1 - x0, y1 - y0
        h = z * v(0.6, 1.3)
        block(x0, y0, x1, y1, 0, h, c)
        if min(w, d) > 2.4 and rng.random() < 0.5:                            # something on the roof
            e = min(w, d) * v(0.16, 0.26)
            k = ch(["slab", "row", "steps", "two"])
            c3 = c if rng.random() < 0.45 else c2
            A, B, X, Y = x0 + e, y0 + e, x1 - e, y1 - e
            if k == "row":
                n = max(2, int((X - A if w > d else Y - B) / 1.1))
                for i in range(n):
                    if w > d:
                        block(A + (X - A) * i / n, B, A + (X - A) * (i + 1) / n, Y, h, h + 0.7, c3, 0.12)
                    else:
                        block(A, B + (Y - B) * i / n, X, B + (Y - B) * (i + 1) / n, h, h + 0.7, c3, 0.12)
            elif k == "steps":
                for i in range(3):
                    f = i * 0.17
                    block(A + (X - A) * f, B + (Y - B) * f, X - (X - A) * f, Y - (Y - B) * f, h + i * 0.5, h + (i + 1) * 0.5, c3 if i % 2 == 0 else c, 0)
            elif k == "two":
                if w > d:
                    block(A, B, (A + X) / 2, Y, h, h + 1.0, c3)
                    block((A + X) / 2, B, X, Y, h, h + 0.5, c)
                else:
                    block(A, B, X, (B + Y) / 2, h, h + 1.0, c3)
                    block(A, (B + Y) / 2, X, Y, h, h + 0.5, c)
            else:
                block(A, B, X, Y, h, h + v(0.5, 1.1), c3)

    def cut(x0, y0, x1, y1, c, c2, deep):
        """Split the plan in two, the back half first, so nothing is ever drawn over what stands in front of it."""
        w, d = x1 - x0, y1 - y0
        cx, cy = to((x0 + x1) / 2, (y0 + y1) / 2, 0)
        reach = (w + d) * 0.5 * u + 3 * u
        if cx + reach < 0 or cx - reach > W or cy + reach < 0 or cy - reach > H:
            return
        if deep < 2 or max(w, d) > 26:
            if rng.random() < 0.8:
                c = ch([q for q in C if q != c])
            c2 = ch([q for q in C if q != c])
        elif max(w, d) < 13:
            k = rng.random()
            if min(w, d) > 3 and k < 0.24:                                    # a run of bars
                n = max(2, round(min(w, d) / ch([1.4, 1.9, 2.6])))
                z = v(0.7, 1.6)
                for i in range(n):
                    q = c if i % 3 else c2
                    if w > d:
                        e = w * ch([0, 0, 0.12, 0.25])
                        tower(x0, y0 + d * i / n, x1 - e, y0 + d * (i + 1) / n, z, q, c2)
                        if e:
                            tower(x1 - e, y0 + d * i / n, x1, y0 + d * (i + 1) / n, z * 0.5, c2 if i % 3 else c, c)
                    else:
                        e = d * ch([0, 0, 0.12, 0.25])
                        tower(x0 + w * i / n, y0, x0 + w * (i + 1) / n, y1 - e, z, q, c2)
                        if e:
                            tower(x0 + w * i / n, y1 - e, x0 + w * (i + 1) / n, y1, z * 0.5, c2 if i % 3 else c, c)
                return
            if min(w, d) > 3 and k < 0.36:                                    # a field of small ones
                n, o = max(2, round(w / 1.9)), max(2, round(d / 1.9))
                for i in range(n):
                    for j in range(o):
                        tower(x0 + w * i / n, y0 + d * j / o, x0 + w * (i + 1) / n, y0 + d * (j + 1) / o, 0.9 + 0.22 * ((i + j) % 2), c if (i + j) % 2 else c2, c)
                return
            if max(w, d) < 4.2 or k > 0.82:
                tower(x0, y0, x1, y1, v(0.7, 2.0), c, c2)
                return
        if min(w, d) < 1.3 and max(w, d) < 6:
            return tower(x0, y0, x1, y1, v(0.5, 1.4), c, c2)
        f = ch([0.3, 0.38, 0.5, 0.62, 0.7])
        if rng.random() < 0.25:
            c, c2 = c2, c
        if w > d * v(0.75, 1.3):
            cut(x0, y0, x0 + w * f, y1, c, c2, deep + 1)
            cut(x0 + w * f, y0, x1, y1, c, c2, deep + 1)
        else:
            cut(x0, y0, x1, y0 + d * f, c, c2, deep + 1)
            cut(x0, y0 + d * f, x1, y1, c, c2, deep + 1)
    cut(-N, -N, N, N, C[0], C[1], 0)
    seal(doc, W, H)
    doc.add("Frame", Shape(polygon([(mg, mg), (W - mg, mg), (W - mg, H - mg), (mg, H - mg)]), stroke=ink, width=lw * 1.4, join="miter"))
    title = "Isometric Block City Plan With Heavy Outlines, Flat Bright Slabs And Bars In A Frame, Modern Geometric Art Print"
    return doc, _out("ink_blocks", "Inked Block Plan", title, ["Outlined Isometric Blocks", "Flat Color Block City", "Framed Geometric Blocks"], "A town plan of flat slabs with black sides.", ["isometric", "blocks", "city plan", "outline", "slabs", "flat color", "poster", "architecture", "bold", "pattern"], C[:4], paper)


# ---------------------------------------------------------------- hard light
#       floor (lit, shade), wall, lower floor, edge of the floor, things (colour, its shade)
SUN = [(("#B4E1F0", "#0090CE"), ("#F28DB9", "#E94A94"), ("#9CC528", "#5E8A12"), [("#FDC800", "#E0760E"), ("#E30613", "#7E1A18"), ("#65A380", "#21606E"), ("#FF8FB8", "#B8226A")]),
       (("#FFD9B8", "#F08A5A"), ("#3F6FE0", "#1F3A9A"), ("#F6C445", "#C98312"), [("#F4F0E6", "#8A9AD0"), ("#E8432E", "#8A1A2A"), ("#1F9A8A", "#0A4F5A"), ("#FF9AB0", "#C03A6A")]),
       (("#F6EBD2", "#C9A27A"), ("#E2643C", "#A03420"), ("#2F8FA8", "#145468"), [("#F2B632", "#B8701A"), ("#F2A6A0", "#B8505A"), ("#3C5A8C", "#1A2A50"), ("#8CB88C", "#3A6A54")]),
       (("#D8C8F8", "#8A6AE0"), ("#FFE27A", "#F2A92E"), ("#FF7A6A", "#B8304A"), [("#FF5FA2", "#A01E70"), ("#35C2B0", "#0F6A78"), ("#FFFFFF", "#A898E0"), ("#4A5CF0", "#20208A")]),
       (("#1F2A5A", "#0F1638"), ("#6A2FA0", "#3A1668"), ("#0F4A6A", "#08283E"), [("#FF6A4A", "#A01F4A"), ("#FFC94A", "#D0702A"), ("#3FD0C0", "#14708A"), ("#F48AC8", "#8A2A8A")]),
       (("#C8EEDC", "#3FB08A"), ("#FFB48A", "#F2704A"), ("#F0508A", "#A01E5A"), [("#FFF4D8", "#E8A85A"), ("#2F6AD8", "#163A8A"), ("#FFCC2A", "#D8801A"), ("#F0442E", "#8A1628")])]


class _Sun:
    """Convex solids in parallel light, seen from above. Shadows are worked out on every face they fall on."""

    def __init__(o, W, H, u, L, flip, az, el):
        o.W, o.H, o.u, o.L, o.B = W, H, u, _unit(L), []
        o.V = (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
        o.R = tuple(q * (-1 if flip else 1) for q in (-math.sin(az), math.cos(az), 0))
        o.U = (-math.sin(el) * math.cos(az), -math.sin(el) * math.sin(az), math.cos(el))
        o.c = (0, 0)
        o.page = _page(W, H)

    def at(o, p):
        return o.W / 2 + (_dot(p, o.R) - o.c[0]) * o.u, o.H / 2 - (_dot(p, o.U) - o.c[1]) * o.u

    def back(o, x, y, d):
        a, b = (x - o.W / 2) / o.u + o.c[0], (o.H / 2 - y) / o.u + o.c[1]
        return tuple(o.R[i] * a + o.U[i] * b + o.V[i] * d for i in range(3))

    def solid(o, P, F, col, casts=True, ball=None):
        """P corners, F faces as lists of corners."""
        c = [sum(p[i] for p in P) / len(P) for i in range(3)]
        G, E = [], set()
        for f in F:
            n = _unit(_cross(tuple(P[f[1]][i] - P[f[0]][i] for i in range(3)), tuple(P[f[2]][i] - P[f[0]][i] for i in range(3))))
            d = _dot(n, P[f[0]])
            if _dot(n, c) > d:
                n, d = tuple(-q for q in n), -d
            G.append((n, d, f))
            for a, b in zip(f, f[1:] + f[:1]):
                E.add((min(a, b), max(a, b)))
        S = _hull([o.at(p) for p in P])
        if S:
            o.B.append({"P": P, "G": G, "E": list(E), "col": col, "S": _clip(_polys([S]), o.page, AND), "casts": casts, "ball": ball, "c": c})

    def prism(o, base, top, col, casts=True):
        n = len(base)
        o.solid(list(base) + list(top), [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], col, casts)

    def box(o, x0, y0, z0, x1, y1, z1, col, lean=(0, 0), casts=True):
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        o.prism([(x, y, z0) for x, y in q], [(x + lean[0], y + lean[1], z1) for x, y in q], col, casts)

    def drum(o, x, y, z0, z1, r, col, r1=None):
        r1 = r if r1 is None else r1
        q = [(math.cos(TAU * i / 56), math.sin(TAU * i / 56)) for i in range(56)]
        o.prism([(x + a * r, y + b * r, z0) for a, b in q], [(x + a * r1, y + b * r1, z1) for a, b in q], col)

    def orb(o, x, y, z, r, col):
        P = [(x + r * math.cos(b) * math.cos(a), y + r * math.cos(b) * math.sin(a), z + r * math.sin(b)) for b in (math.pi * j / 14 - math.pi / 2 for j in range(15)) for a in (TAU * i / 28 for i in range(28))]
        o.solid(P, [], col, ball=(x, y, z, r))

    def depth(o, b, x, y):
        q = o.back(x, y, 0)
        if b["ball"]:
            X, Y, Z, r = b["ball"]
            e = (X - q[0], Y - q[1], Z - q[2])
            t = _dot(e, o.V)
            return t + math.sqrt(max(0, r * r - (_dot(e, e) - t * t)))
        return min((d - _dot(n, q)) / _dot(n, o.V) for n, d, _f in b["G"] if _dot(n, o.V) > 1e-6)

    def order(o):
        """Back to front: for every two solids that overlap on the page, look which one is nearer there."""
        B = [b for b in o.B if b["S"]]
        box = [(min(p[0] for q in b["S"] for p in q), min(p[1] for q in b["S"] for p in q), max(p[0] for q in b["S"] for p in q), max(p[1] for q in b["S"] for p in q)) for b in B]
        n = len(B)
        behind = [set() for _ in B]
        for i in range(n):
            for j in range(i):
                a, b = box[i], box[j]
                if a[0] >= b[2] or b[0] >= a[2] or a[1] >= b[3] or b[1] >= a[3]:
                    continue
                Q = _clip(B[i]["S"], B[j]["S"], AND)
                if not Q:
                    continue
                q = max(Q, key=len)
                if (max(p[0] for p in q) - min(p[0] for p in q)) / SC < 0.5 or (max(p[1] for p in q) - min(p[1] for p in q)) / SC < 0.5:
                    continue
                x, y = sum(p[0] for p in q) / len(q) / SC, sum(p[1] for p in q) / len(q) / SC
                if o.depth(B[i], x, y) > o.depth(B[j], x, y):
                    behind[i].add(j)
                else:
                    behind[j].add(i)
        out, done = [], set()
        while len(out) < n:
            ok = [i for i in range(n) if i not in done and behind[i] <= done] or [min((i for i in range(n) if i not in done), key=lambda i: _dot(B[i]["c"], o.V))]
            for i in ok:
                out.append(B[i])
                done.add(i)
        return out

    def shade(o, me, n, d):
        """Everything that keeps the sun off the plane of a face, as one shape on the page."""
        k = _dot(n, o.L)
        out = []
        for b in o.B:
            if b is me or not b["casts"]:
                continue
            h = [_dot(n, p) - d for p in b["P"]]
            if max(h) < 1e-3:
                continue
            P = [(p, q) for p, q in zip(b["P"], h) if q > -1e-6]
            for i, j in b["E"]:
                if (h[i] > 1e-6) != (h[j] > 1e-6) and abs(h[i] - h[j]) > 1e-9:
                    t = h[i] / (h[i] - h[j])
                    P.append((tuple(b["P"][i][q] + (b["P"][j][q] - b["P"][i][q]) * t for q in range(3)), 0.0))
            S = _hull([o.at(tuple(p[i] - o.L[i] * q / k for i in range(3))) for p, q in P])
            if S:
                out.append(S)
        return _union(_polys(out)) if out else []

    def buried(o, me, n, f):
        """True for a face that lies flat against another solid, where nobody can see it."""
        Q = [tuple(me["P"][i][q] + n[q] * 1e-3 for q in range(3)) for i in f]
        return any(b is not me and b["G"] and all(_dot(k, p) < d + 1e-6 for k, d, _f in b["G"] for p in Q) for b in o.B)

    def draw(o, doc):
        for b in o.order():
            c, s = b["col"]
            pale = mix(c, "#FFFFFF", 0.42)
            if b["ball"]:
                x, y, z, r = b["ball"]
                e = _unit(_cross(o.V, o.L))
                off = lambda a, w: _unit(tuple(a[i] - w[i] * _dot(a, w) for i in range(3)))
                p, q = off(o.L, o.V), off(o.V, o.L)
                arc = lambda g, a0, a1: [o.at(tuple((x, y, z)[i] + r * (math.cos(t) * e[i] + math.sin(t) * g[i]) for i in range(3))) for t in (a0 + (a1 - a0) * k / 50 for k in range(51))]
                _put(doc, "Things", b["S"], s)
                _put(doc, "Things", _clip(_polys([arc(p, 0, math.pi) + arc(q, math.pi, 0)]), o.page, AND), c)
                continue
            A = {}                                                            # one piece per colour, so no lines show inside a wall or a drum
            for n, d, f in b["G"]:
                if _dot(n, o.V) < 1e-6:
                    continue
                Q = [o.at(b["P"][i]) for i in f]
                try:
                    P = _clip(_polys([Q]), o.page, AND)
                except ClipperException:                                      # thinner than a hair: the tip of a cone on a tiny page
                    continue
                if not P or len(f) < 5 and o.buried(b, n, f):
                    continue
                D = o.dress(b, n, d, f) if b.get("wear") else None            # (shape, its colour, that colour in the shade)
                if D:
                    D = (_clip(D[0], P, AND), D[1], D[2])
                if _dot(n, o.L) <= 0.02:
                    A.setdefault((0, mix(c, s, 0.85)), []).extend(P)
                    if D and D[0]:
                        A.setdefault((2, mix(D[1], D[2], 0.85)), []).extend(D[0])
                    continue
                flat = n[2] > 0.5
                lit, dim = (c, s) if flat else (pale, mix(c, s, 0.3))
                A.setdefault((0, lit), []).extend(P)
                Q = _clip(o.shade(b, n, d), P, AND)
                if Q:
                    A.setdefault((1, dim), []).extend(Q)
                if D and D[0]:
                    A.setdefault((2, D[1] if flat else mix(D[1], "#FFFFFF", 0.2)), []).extend(D[0])
                    Q = _clip(Q, D[0], AND) if Q else Q
                    if Q:
                        A.setdefault((3, D[2] if flat else mix(D[1], D[2], 0.45)), []).extend(Q)
            for i, k in enumerate(sorted(A, key=lambda k: (k[0], -luminance(k[1])))):      # the shadows lie on top
                w = min(o.W, o.H) * (0.0004 if i else 0.002)
                doc.add("Things", Shape(evenodd=True, path=_to_path(_union(A[k])), fill=k[1], stroke=k[1], width=w, join="miter"))

    def dress(o, b, n, d, f):
        """A pattern on a face, laid out in the world, so it runs on from one solid to the next."""
        kind, c, s, u = b["wear"]
        i = max(range(3), key=lambda q: abs(n[q]))
        round_ = len(b["G"]) > 12
        if round_ and (i == 2 or kind != "bands"):
            return None
        a1, a2 = ((1, 2), (0, 2), (0, 1))[i]
        P = [b["P"][q] for q in f]
        lo = [math.floor(min(p[q] for p in P) / u) for q in (a1, a2)]
        hi = [math.ceil(max(p[q] for p in P) / u) for q in (a1, a2)]
        if (hi[0] - lo[0]) * (hi[1] - lo[1]) > 6000:
            m = [(sum(p[q] for p in P) / len(P)) / u for q in (a1, a2)]
            lo, hi = [int(max(l, q - 38)) for l, q in zip(lo, m)], [int(min(h, q + 38)) for h, q in zip(hi, m)]

        def at(x, y):
            p = [0, 0, 0]
            p[a1], p[a2] = x * u, y * u
            p[i] = (d - n[a1] * p[a1] - n[a2] * p[a2]) / n[i]
            return o.at(p)
        R = []
        if kind == "bands":
            R = [[at(lo[0], y), at(hi[0], y), at(hi[0], y + 0.5), at(lo[0], y + 0.5)] for y in range(lo[1], hi[1])]
        elif kind == "bars":
            R = [[at(x, lo[1]), at(x + 0.5, lo[1]), at(x + 0.5, hi[1]), at(x, hi[1])] for x in range(lo[0], hi[0])]
        else:
            for x in range(lo[0], hi[0]):
                for y in range(lo[1], hi[1]):
                    if kind == "check":
                        if (x + y) % 2:
                            R.append([at(x, y), at(x + 1, y), at(x + 1, y + 1), at(x, y + 1)])
                    elif kind == "slant":
                        R.append([at(x, y), at(x + 0.5, y), at(x, y + 0.5)])
                        R.append([at(x + 1, y), at(x + 1, y + 0.5), at(x + 0.5, y + 1), at(x, y + 1)])
                    elif kind == "dots":
                        R.append([at(x + 0.5 + 0.27 * math.cos(t), y + 0.5 + 0.27 * math.sin(t)) for t in (TAU * q / 20 for q in range(20))])
                    else:                                                     # triangles: two of the four in every square
                        R += [[at(x, y), at(x + 1, y), at(x + 0.5, y + 0.5)], [at(x, y + 1), at(x + 1, y + 1), at(x + 0.5, y + 0.5)]]
        return _union(_polys(R)), c, s


def sun_steps(rng, W, H, pal=None, dressed=False):
    floor, wall, low, C = _colors(rng, SUN)
    doc = Doc(W, H, floor[0])
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    u = m / v(9.5, 12)
    o = _Sun(W, H, u, (v(0.55, 0.9), -v(0.45, 0.85), v(0.75, 1.1)), rng.random() < 0.5, math.pi / 4 + v(-0.12, 0.12), v(0.5, 0.66))
    big = 60
    C = rng.sample(C, len(C))
    X0 = -v(3.2, 4.4) * max(1, W / H * 0.8)                                   # the wall behind, along y
    X1 = v(2.6, 3.8) * max(1, H / W * 0.8)                                    # the edge in front
    yn, dn = v(-2, 2), v(1.0, 2.0)                                            # with a corner in it
    drop = v(0.9, 1.6)
    o.box(X0 - 1, -big, -drop - 1, big, big, -drop, low, casts=False)
    o.box(X0, -big, -drop, X1, yn, 0, floor)
    o.box(X0, yn, -drop, X1 + dn, big, 0, floor)
    o.box(X0 - 1, -big, -drop, X0, big, big, wall, casts=False)
    o.B[-1]["casts"] = False
    U = []                                                                    # ground already taken

    def free(x0, y0, x1, y1, g=0.25):
        if any(x0 < c + g and x1 > a - g and y0 < d + g and y1 > b - g for a, b, c, d in U):
            return False
        U.append((x0, y0, x1, y1))
        return True

    def seen(x, y, z=0.6, k=0.04):
        a, b = o.at((x, y, z))
        return W * k < a < W * (1 - k) and H * k < b < H * (1 - k)
    span = [y for y in (q / 4 for q in range(-60, 61)) if seen((X0 + X1) / 2, y, 0.5, 0.0)] or [-3, 3]
    ya, yb = span[0], span[-1]
    n = rng.randint(5, 8)
    a, h = v(0.62, 0.85), v(0.5, 0.72)
    c = C[0]
    sides = ch(["left", "right"])
    kind = ch(["stairs", "stairs", "ziggurat", "wide"])
    if kind == "stairs":                                                      # climbing along the wall, out of the page
        d = v(2.0, 3.0)
        x = X0 + v(0.0, 1.2)
        for i in range(n + 6):
            if sides == "left":
                y1 = ya + (yb - ya) * 0.46 - i * a
                o.box(x, y1 - a, 0, x + d, y1, (i + 1) * h, c)
            else:
                y0 = ya + (yb - ya) * 0.56 + i * a
                o.box(x, y0, 0, x + d, y0 + a, (i + 1) * h, c)
        U.append((x, ya - 9, x + d, ya + (yb - ya) * 0.46) if sides == "left" else (x, ya + (yb - ya) * 0.56, x + d, yb + 9))
    elif kind == "wide":                                                      # climbing to the wall
        w = v(2.6, 3.8)
        y0 = ya + (yb - ya) * (v(0.02, 0.14) if sides == "left" else v(0.52, 0.62))
        for i in range(n - 1):
            o.box(X0 + (n - 2 - i) * a, y0, 0, X0 + (n - 1 - i) * a, y0 + w, (i + 1) * h, c)
        U.append((X0, y0, X0 + (n - 1) * a, y0 + w))
    else:
        r = n * 0.36
        x, y = X0 + r + v(0.4, 1.2), ya + (yb - ya) * (v(0.25, 0.34) if sides == "left" else v(0.66, 0.75))
        for i in range(n):
            q = r - i * 0.36
            if q > 0.2:
                o.box(x - q, y - q, i * h * 0.8, x + q, y + q, (i + 1) * h * 0.8, c if i % 2 == 0 else C[-1])
        U.append((x - r, y - r, x + r, y + r))
        if rng.random() < 0.6:
            o.orb(x, y, n * h * 0.8 + 0.42, 0.42, C[1])
    c = C[1]
    row = ch(["lean", "lean", "columns", "fins", "gates"])
    side = (ya + (yb - ya) * 0.52, yb + 2) if sides == "left" else (ya - 2, ya + (yb - ya) * 0.48)
    st = v(1.5, 2.0)
    k = 0
    y = side[0] + 0.3
    while y < side[1] - 0.6:
        w = 0.62
        if row == "lean":                                                     # beams that lean on the wall
            r = v(1.9, 2.1) * (0.8 + 0.12 * (k % 3))
            if free(X0, y, X0 + r + 0.5, y + w, 0.05):
                o.box(X0 + r, y, 0, X0 + r + 0.45, y + w, r * 1.75, c, lean=(-r, 0))
        elif row == "columns":
            if free(X0 + 0.5, y, X0 + 1.3, y + 0.8, 0.05):
                z = 2.2 + 0.55 * (k % 4)
                o.drum(X0 + 0.95, y + 0.4, 0, z, 0.36, c)
                o.box(X0 + 0.45, y - 0.08, z, X0 + 1.45, y + 0.88, z + 0.28, C[2])
        elif row == "fins":
            if free(X0, y, X0 + 2, y + 0.4, 0.05):
                o.box(X0, y, 0, X0 + 1.0 + 0.5 * (k % 3), y + 0.34, 3.4 - 0.6 * (k % 3), c)
        else:
            if free(X0 + 0.3, y, X0 + 2.6, y + 0.5, 0.05):
                z = 2.3 + 0.4 * (k % 3)
                o.box(X0 + 0.3, y, 0, X0 + 0.8, y + 0.5, z, c)
                o.box(X0 + 2.1, y, 0, X0 + 2.6, y + 0.5, z, c)
                o.box(X0 + 0.3, y, z, X0 + 2.6, y + 0.5, z + 0.5, c)
        y += st
        k += 1
    things = rng.sample(["post", "orb", "blocks", "drum", "cone", "arch", "pair"], 6)
    c2 = C[2:] + C[:2]
    got = 0
    for q in range(120):
        if got >= rng.randint(3, 5) or not things:
            break
        x, y = v(X0 + 1.5, X1 - 0.6), v(ya, yb)
        if not seen(x, y, 0.4, 0.08):
            continue
        t, c = things[-1], c2[got % len(c2)]
        r = {"post": 0.55, "orb": 0.75, "blocks": 1.0, "drum": 0.8, "cone": 0.8, "arch": 1.1, "pair": 0.9}[t]
        if x + r > X1 or not free(x - r, y - r, x + r, y + r):
            continue
        things.pop()
        got += 1
        if t == "post":                                                       # one tall one that leans
            o.box(x - 0.4, y - 0.4, 0, x + 0.4, y + 0.4, v(3.4, 4.6), c, lean=(v(-0.6, 0.3), v(-0.9, 0.9)))
        elif t == "orb":
            z = ch([0, 0.7])
            if z:
                o.box(x - 0.6, y - 0.6, 0, x + 0.6, y + 0.6, z, c2[(got + 1) % len(c2)])
            o.orb(x, y, z + 0.6, 0.6, c)
        elif t == "blocks":
            z = v(0.7, 1.1)
            o.box(x - 0.95, y - 0.6, 0, x + 0.7, y + 0.6, z, c)
            o.box(x - 0.6, y - 0.9 + 0.3, z, x + 0.1, y + 0.9, z * 2, c2[(got + 1) % len(c2)])
        elif t == "drum":
            z = v(0.5, 0.8)
            o.drum(x, y, 0, z, 0.78, c)
            o.drum(x, y, z, z * 2.2, 0.5, c2[(got + 1) % len(c2)])
        elif t == "cone":
            o.drum(x, y, 0, v(1.6, 2.4), 0.75, c, 0.004)
        elif t == "arch":
            z = v(1.5, 2.0)
            o.box(x - 0.35, y - 1.05, 0, x + 0.35, y - 0.5, z, c)
            o.box(x - 0.35, y + 0.5, 0, x + 0.35, y + 1.05, z, c)
            o.box(x - 0.35, y - 1.05, z, x + 0.35, y + 1.05, z + 0.5, c)
        else:
            o.box(x - 0.3, y - 0.85, 0, x + 0.3, y - 0.25, v(1.8, 2.6), c)
            o.box(x - 0.3, y + 0.25, 0, x + 0.3, y + 0.85, v(0.7, 1.4), c)
    k = 0
    for q in range(60):                                                       # and something down below
        x, y = v(X1 + 0.8, X1 + 5), v(ya - 1, yb + 3)
        if seen(x, y, -drop, 0.02) and not (y > yn - 0.9 and x < X1 + dn + 0.9) and free(x - 0.6, y - 0.6, x + 0.6, y + 0.6, 0.5):
            c = C[(q + 1) % len(C)]
            if k == 0:
                o.box(x - 0.42, y - 0.42, -drop, x + 0.42, y + 0.42, -drop + v(1.6, 3.0), c, lean=(v(-0.4, 0.4), v(-0.6, 0.6)))
            else:
                o.drum(x, y, -drop, -drop + v(0.5, 1.1), 0.55, c)
            k += 1
            if k > 1:
                break
    if dressed:                                                               # every colour gets a pattern of its own
        kinds = rng.sample(["tri", "bars", "bands", "check", "slant", "dots"], 6)
        kinds.sort(key=lambda k: k in ("bands", "dots"))
        look = {}
        for i, q in enumerate(C):
            p = C[(i + 1) % len(C)] if i % 2 == 0 else (mix(q[0], "#FFFFFF", 0.72), mix(q[1], "#FFFFFF", 0.35))
            look[q] = (kinds[i % 6], p[0], p[1], {"tri": 0.5, "bars": 0.3, "bands": 0.3, "check": 0.36, "slant": 0.36, "dots": 0.36}[kinds[i % 6]])
        g = ch([("tri", 1.0), ("check", 0.9), ("bars", 0.8), ("tri", 0.8)])
        look[floor] = (g[0], mix(floor[0], floor[1], 0.17), mix(floor[1], floor[0], 0.17), g[1])
        look[wall] = ("bands", mix(wall[0], wall[1], 0.14), mix(wall[1], wall[0], 0.14), 0.7)
        for b in o.B:
            w = look.get(b["col"])
            if w and len(b["G"]) > 12:
                w = ("bands", w[1], w[2], 0.3)
            if w and not b["ball"] and b["col"] != low:
                b["wear"] = w
    o.draw(doc)
    seal(doc, W, H)
    name = {"stairs": "Stairs", "wide": "Broad Steps", "ziggurat": "Stepped Pyramid"}[kind]
    what = {"lean": "Leaning Beams", "columns": "Columns", "fins": "Walls", "gates": "Gates"}[row]
    title = f"{name} And {what} In Hard Sunlight, Flat Bright Colors With Long Shadows, Minimal Isometric Architecture Poster"
    return doc, _out("sun_steps", "Stairs In Hard Light", title, ["Hard Shadow Architecture", "Flat Color Stairs", "Sunlit Isometric Shapes"], "Simple solids on a terrace with real shadows.", ["isometric", "stairs", "shadow", "sunlight", "architecture", "flat color", "minimal", "poster", "beams", "bright"], [floor[0], wall[0], C[0][0], C[1][0]], floor[0])


# ---------------------------------------------------------------- squares and discs
DISC = [("#DDD9DF", ["#FF4B00", "#0041D2", "#00AA78", "#07140F"], "#F6B6A0"), ("#F3EBDA", ["#D7263D", "#1B4965", "#F4A300", "#16161D"], "#F7C9B6"), ("#0E0E12", ["#FF5F3A", "#F5F1E8", "#3D5AFE", "#FFC400"], "#7A3AA8"), ("#E9F0EA", ["#0B6E4F", "#FA9F42", "#08415C", "#E84855"], "#BFE0C8"),
        ("#FBE9EF", ["#6A00F4", "#FF3D7F", "#00B4D8", "#1A1033"], "#FFC2DD"), ("#F2E8D5", ["#5C3A21", "#E07A2F", "#7FA38A", "#1E1A17"], "#F0C9A0")]


def square_discs(rng, W, H, pal=None):
    paper, C, soft = _colors(rng, DISC)
    doc = Doc(W, H, paper)
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    mg = m * 0.02
    n = ch([3, 4, 4])
    s0 = (m - 2 * mg) / n
    nx, ny = round((W - 2 * mg) / s0), round((H - 2 * mg) / s0)
    s0 = min((W - 2 * mg) / nx, (H - 2 * mg) / ny)
    ox, oy = (W - s0 * nx) / 2, (H - s0 * ny) / 2
    q = [v(0, 6) for _ in range(6)]
    f1, f2 = v(2.2, 3.4), v(2.2, 3.4)
    turn = lambda x, y: math.sin(x / m * f1 + q[0]) + math.sin(y / m * f2 + q[1]) + 0.5 * math.sin((x + y) / m * 4 + q[2])       # how far a square has turned
    fine = lambda x, y: math.sin(x / m * f2 * 1.3 + q[3]) * math.sin(y / m * f1 * 1.3 + q[4])                                   # where it gets small
    fam = ch(["discs", "discs", "discs", "halves", "petals"])
    order = []
    ink = min(C + [paper], key=luminance)

    def put(P, c):
        order.append((P, c))

    def cell(x, y, s, d):
        cx, cy = x + s / 2, y + s / 2
        big = fine(cx, cy)
        p = [1.0, 0.56, 0.34, 0.2, 0.0][min(4, d)] + 0.34 * big if d else 0.93
        if d < 5 and s > m * 0.03 and rng.random() < p:
            for j in range(2):
                for i in range(2):
                    cell(x + i * s / 2, y + j * s / 2, s / 2, d + 1)
            return
        t = turn(cx, cy)
        k = rng.random()
        r = s / 2
        zone = C if t > 0 else C[1:] + C[:1]
        bgc = None
        if k > (0.56 if t > 0.35 else 0.42):
            bgc = ch([zone[0], zone[0], zone[1], zone[2], zone[3]])
            put([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], bgc)
        under = bgc or paper
        if t > 0.35:                                                          # a square that has turned on its corner
            a = min(1.0, (t - 0.35) / 1.1) * math.pi / 4 + (0.12 if t < 0.6 else 0)
            z = r / (math.cos(a) + math.sin(a))
            c = ch([w for w in zone[:3] + [ink] if w != under])
            if rng.random() < 0.16:
                c = mix(c, under, 0.45)
            put([(cx + z * (i * math.cos(a) - j * math.sin(a)), cy + z * (i * math.sin(a) + j * math.cos(a))) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], c)
            under = c
        elif bgc is None and rng.random() < 0.5:
            return
        elif rng.random() < 0.12:
            return
        L = [w for w in C + [paper, soft] if w != under and abs(luminance(w) - luminance(under)) > 0.06] or [paper]
        c = ch(L)
        R = r * 0.5
        if fam == "halves" and rng.random() < 0.55:
            g = ch([0, 1, 2, 3]) * math.pi / 2
            put(_ell(cx, cy, r * 0.62, r * 0.62, g, g + math.pi, n=48), c)
            put(_ell(cx, cy, r * 0.62, r * 0.62, g + math.pi, g + TAU, n=48), ch([w for w in L if w != c] or [c]))
            return
        if fam == "petals" and rng.random() < 0.5:
            g = ch([0, 1]) * math.pi / 2
            K = r * 0.72
            L1 = [(-K + 2 * K * i / 40, -K * 0.4 * math.sin(math.pi * i / 40)) for i in range(41)]
            lens = L1 + [(a, -b) for a, b in L1[::-1]]
            for h in (g + math.pi / 4, g - math.pi / 4):
                put([(cx + a * math.cos(h) - b * math.sin(h), cy + a * math.sin(h) + b * math.cos(h)) for a, b in lens], c)
            put(_ell(cx, cy, r * 0.17, r * 0.17, n=36), ch([w for w in L if w != c] or [paper]))
            return
        nn = 80 if s > m * 0.1 else 40 if s > m * 0.03 else 24
        put(_ell(cx, cy, R, R, n=nn), c)
        if t > 0.1 or rng.random() < 0.15:
            put(_ell(cx, cy, R * 0.2, R * 0.2, n=max(16, nn // 2)), ch([w for w in C + [paper] if w != c]))
    for j in range(ny):
        for i in range(nx):
            cell(ox + i * s0, oy + j * s0, s0, 0)
    for P, c in order:
        doc.add("Tiles", Shape(polygon(P[:-1] if P[0] == P[-1] else P), fill=c))
    seal(doc, W, H)
    title = "Squares And Discs In A Nested Grid, Tiles That Turn And Shrink Across The Page, Bold Modern Geometric Art"
    return doc, _out("square_discs", "Turning Squares And Discs", title, ["Nested Square Grid", "Geometric Disc Tiles", "Bold Square Mosaic"], "A grid cut smaller and smaller, its squares slowly turning.", ["squares", "circles", "grid", "tiles", "nested", "mosaic", "modern", "bold", "generative art", "pattern"], C[:4], paper)


# ---------------------------------------------------------------- triangles and lights
PRISM = [("#8E8E90", "#D4D4D4", "#1A1A1C", ["#D800C8", "#E0003C", "#FF5A00", "#FFD800", "#5AD21E", "#00C878", "#1478F0", "#5014DC"]), ("#1C1E2A", "#5A5F78", "#08090E", ["#00E5FF", "#2F6BFF", "#8A2BFF", "#FF2BB5", "#FF6A3C", "#FFD23C"]),
         ("#E9E4DC", "#FFFFFF", "#8C857C", ["#FF5A5F", "#FF9F45", "#FFD93D", "#4CD6A0", "#3FA9F5", "#8C6BF2"]), ("#23262B", "#80858F", "#0B0C0F", ["#FFF07A", "#FFB02A", "#FF6A1F", "#E0204A", "#8A1F6A"])]


def prism_lights(rng, W, H, pal=None):
    mid, hi, lo, hue = _colors(rng, PRISM)
    v, ch, m = rng.uniform, rng.choice, min(W, H)
    doc = Doc(W, H, mid)
    page = _page(W, H)
    step = m * 0.0045
    _fade(doc, "Ground", page, (W * 0.4, 0), (W * 0.6, H), [mix(mid, hi, 0.85), mid, mix(mid, lo, 0.35)], step * 2)
    ground = lambda x, y: blend([mix(mid, hi, 0.85), mid, mix(mid, lo, 0.35)], y / H)
    ox, oy, spin = W * v(0.42, 0.58), H * v(0.42, 0.58), v(0, 1)
    ring = hue + hue[:1]
    how = ch(["wheel", "wheel", "sweep"])

    def tint(x, y):
        if how == "wheel":
            return blend(ring, (math.atan2((y - oy) / H, (x - ox) / W) / TAU + spin) % 1)
        return blend(hue, 0.5 + 0.55 * ((x / W - 0.5) * 1.0 + (y / H - 0.5) * 0.5))
    # ---- lights
    n = rng.randint(2, 3)
    lights = []
    for i in range(n):
        for _ in range(50):
            x, y, r = W * v(0.15, 0.85), H * v(0.22, 0.78), m * v(0.2, 0.34)
            if all(math.hypot(x - a, y - b) > (r + c) * 0.95 for a, b, c, _d in lights):
                lights.append((x, y, r, tint(x, y)))
                break
    for x, y, r, c in lights:
        g = ground(x, y)
        k = round(r * 1.25 / step)
        for i in range(k):
            t = i / k
            q = r * 1.25 * (1 - t)
            col = blend([g, mix(g, mix(c, lo, 0.55), 0.55), mix(c, lo, 0.35), c, mix(c, hi, 0.18), mix(c, "#FFF6B0", 0.5)], t ** 0.8)
            _put(doc, "Lights", _clip(_polys([_ell(x, y, q, q, n=110)]), page, AND), col)

    def glow(x, y):
        return max([0.0] + [1 - math.hypot(x - a, y - b) / (r * 1.1) for a, b, r, _c in lights])
    # ---- a grid of triangles, each fading from the ground into its colour
    s = m / ch([7, 8.5, 10])
    h = s * math.sqrt(3) / 2
    T = []
    for j in range(-1, int(H / h) + 2):
        for i in range(-2, int(W / s) + 3):
            x = i * s + (j % 2) * s / 2
            y = j * h
            T.append([(x, y), (x + s, y), (x + s / 2, y + h)])
            T.append([(x + s / 2, y + h), (x + s, y), (x + 1.5 * s, y + h)])
    f1, f2 = v(0, 6), v(0, 6)
    E = {}
    for P in T:
        cx, cy = sum(p[0] for p in P) / 3, sum(p[1] for p in P) / 3
        g = glow(cx, cy)
        dens = 0.62 + 0.2 * math.sin(cx / m * 5 + f1) + 0.2 * math.sin(cy / m * 5 + f2) - g * 1.1
        c = tint(cx, cy)
        for a, b in zip(P, P[1:] + P[:1]):
            key = tuple(sorted(((round(a[0], 1), round(a[1], 1)), (round(b[0], 1), round(b[1], 1)))))
            E[key] = c
        if rng.random() > dens:
            continue
        Q = _clip(_polys([P]), page, AND)
        if not Q:
            continue
        i = rng.randrange(3)
        a = P[i]
        b = ((P[(i + 1) % 3][0] + P[(i + 2) % 3][0]) / 2, (P[(i + 1) % 3][1] + P[(i + 2) % 3][1]) / 2)
        gr = ground(cx, cy)
        light = mix(gr, hi, v(0.05, 0.5))
        k = rng.random()
        if k < 0.42:                                                          # light, a dark edge, then colour
            R = [light, light, mix(gr, lo, 0.65), mix(c, lo, 0.35), c]
        elif k < 0.7:
            R = [light, mix(gr, lo, 0.25), mix(gr, lo, 0.8)]
        elif k < 0.88:
            R = [mix(c, lo, 0.45), c, mix(c, hi, 0.25)]
        else:
            R = [light, mix(light, gr, 0.5), gr]
        _fade(doc, "Triangles", Q, a, b, R, step * 1.2)
    # ---- a wide ribbon over everything
    y0, y1, y2 = H * v(0.15, 0.4), H * v(0.62, 0.86), H * v(0.15, 0.45)
    w = m * v(0.1, 0.15)
    N = 220
    L = []
    for i in range(N + 1):
        t = i / N
        x = -0.06 * W + 1.12 * W * t
        y = y1 + (y0 - y1) * (0.5 + 0.5 * math.cos(TAU * min(1, t * 1.0))) if t < 0.5 else y1 + (y2 - y1) * (0.5 + 0.5 * math.cos(TAU * t))
        L.append((x, y))
    up, dn = [], []
    for i, (x, y) in enumerate(L):
        a, b = L[max(0, i - 1)], L[min(N, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        q = w * (0.72 + 0.2 * math.cos(TAU * i / N))
        up.append((x + (b[1] - a[1]) / d * q, y - (b[0] - a[0]) / d * q))
        dn.append((x - (b[1] - a[1]) / d * q, y + (b[0] - a[0]) / d * q))
    band = lambda f0, f1_, i0=0, i1=N: [(a[0] + (b[0] - a[0]) * f0, a[1] + (b[1] - a[1]) * f0) for a, b in zip(up[i0:i1 + 1], dn[i0:i1 + 1])] + [(a[0] + (b[0] - a[0]) * f1_, a[1] + (b[1] - a[1]) * f1_) for a, b in zip(up[i0:i1 + 1][::-1], dn[i0:i1 + 1][::-1])]
    g = mix(mid, lo, 0.25)
    along = [mix(g, hi, 0.5), mix(g, lo, 0.35), mix(g, lo, 0.7), mix(g, hi, 0.35), mix(g, hi, 0.6), mix(g, lo, 0.6)]
    for f0, f1_, k in ((0, 1, 0.0), (0, 0.55, 0.14), (0, 0.46, 0.05)):        # a flat band with one fold: light runs along it
        for i in range(N):
            c = blend(along, (i + 0.5) / N + (0.06 if f1_ < 1 else 0))
            _put(doc, "Ribbon", _clip(_polys([band(f0, f1_, i, N)]), page, AND), mix(c, hi, k))
    Rb = _polys([band(0, 1)])
    for (a, b), c in E.items():                                               # the wires, each in the colour of its place
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if not (-s < x < W + s and -s < y < H + s):
            continue
        q = m * 0.0011
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, ny = -(b[1] - a[1]) / d * q, (b[0] - a[0]) / d * q
        ln = _clip(_polys([[(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]]), page, AND)
        ln = _clip(ln, Rb, SUB) if ln else ln
        _put(doc, "Wires", ln, mix(c, lo, 0.3 if glow(x, y) < 0.25 else 0.75))
    seal(doc, W, H)
    title = "Triangle Grid With Glowing Lights And A Curved Ribbon, Rainbow Colors Fading Into Gray, Futuristic Abstract Background"
    return doc, _out("prism_lights", "Prism Triangle Lights", title, ["Glowing Triangle Grid", "Rainbow Triangle Background", "Triangle Mesh With Ribbon"], "Triangles that fade from grey into a rainbow around glowing lights.", ["triangles", "grid", "glow", "rainbow", "gradient", "futuristic", "light", "ribbon", "technology", "spectrum"], hue[:4], mid)


STYLES = {"solid_burst": "Floating gradient solids", "neon_cubes": "Stripe and dot cubes", "ink_blocks": "Inked block plan", "sun_steps": "Stairs in hard light", "square_discs": "Turning squares and discs", "prism_lights": "Prism triangle lights"}
GENERATORS = {"solid_burst": solid_burst, "neon_cubes": neon_cubes, "ink_blocks": ink_blocks, "sun_steps": sun_steps, "square_discs": square_discs, "prism_lights": prism_lights}
