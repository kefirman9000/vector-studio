"""Fractals and frameworks (own designs):
  truss_fractal  - tubes that build a shape out of smaller copies of itself
  truss_loop     - triangles of framework that could not exist
  truss_shells   - crystal frames inside crystal frames
  truss_dense    - a web of struts with frames within frames, on slabs and towers
  fractal_dither - a cube eaten away again and again, its faces shaded with square grain
  fractal_blocks - the same kind of solid in flat colours that change with depth"""
import math

from .core import Doc, Shape, luminance, mix, polygon
from .geoart import _out, _page
from .geoart12 import Kit
from .geoart14 import TAU
from .geoart16 import _colors
from .grain import fade, paint
from .overprint import SC, _union
from .retro3d import seal

C30 = math.cos(math.pi / 6)
#        ground, tube (edge to edge), second tube, faces behind (None = open)
TUBE = [("#0E2540", ["#1D3BFF", "#1D3BFF", "#FFE14D", "#FF2E1F"], ["#FF2E1F", "#FFE14D", "#FFFFFF", "#1D3BFF"]), ("#F6F3EA", ["#0B3C8C", "#2F7FF0", "#9FD4FF", "#FFFFFF", "#FFC23A", "#F0502A"], ["#7A0A3E", "#F0327A", "#FFB0CC", "#FFFFFF"]), ("#0A0A12", ["#3A0CA3", "#F72585", "#FFB3D9", "#4CC9F0"], ["#0B6E6A", "#2EE6C8", "#FFFFFF"]),
        ("#141414", ["#FF5A1F", "#FFC23A", "#FFF6D8", "#2FC8A8", "#0E6E6A"], ["#F4F1EA", "#A8A8B0", "#4A4A55"]), ("#FFFFFF", ["#111111", "#E8E8EC", "#8A8A92", "#111111"], ["#FF2E1F", "#FF9A8A", "#C2123C"]), ("#FFD43B", ["#1B1040", "#5A2FD0", "#C8A8FF", "#FFFFFF"], ["#C2123C", "#FF5A4A", "#FFD0B0"]),
        ("#101A3A", ["#6A5AFF", "#3FD6FF", "#FFFFFF", "#7DFFC8", "#FFF07A", "#FF8AD8"], ["#FF8AD8", "#FFFFFF", "#6A5AFF"]), ("#EAF4F0", ["#0A5C4A", "#1FBF8F", "#C9FFE8", "#FFFFFF", "#FFC94D", "#FF6B6B"], ["#22305A", "#5F7FE0", "#DCE6FF"]), ("#2A0A24", ["#7A0A2E", "#FF2E2E", "#FF9A1A", "#FFF2A6", "#FFFFFF"], ["#4A1F8A", "#A86AF0", "#F0DCFF"]),
        ("#F7D9CF", ["#1D3557", "#457B9D", "#A8DADC", "#FFFFFF", "#E63946"], ["#E63946", "#FFB4A8", "#7A1420"])]


class Frame:
    """Tubes in space, drawn from the back to the front. Each is a row of stripes, so light seems to run along it."""

    def __init__(o, doc, bg, view=None):
        o.doc, o.bg, o.S, o.F = doc, bg, {}, []
        o.view = view                                                         # None = isometric; else a 3 x 3 turn

    def seg(o, p, q, w=1.0, kind=0):
        r = lambda a: tuple(round(v, 4) for v in a)
        p, q = r(p), r(q)
        if p != q:
            key = (min(p, q), max(p, q))
            if key not in o.S or o.S[key][0] < w:
                o.S[key] = (w, kind)

    def face(o, pts, col):
        o.F.append((pts, col))

    def to(o, p):
        if o.view is None:
            x, y, z = p
            return (x - y) * C30, (x + y) * 0.5 - z, x + y + z
        a, b, c = o.view
        d = lambda r: r[0] * p[0] + r[1] * p[1] + r[2] * p[2]
        return d(a), -d(b), d(c)

    def fit(o, W, H, fill=0.8, cx=0.5, cy=0.5, unit=None):
        P = [o.to(p)[:2] for s in o.S for p in s] + [o.to(p)[:2] for f, _c in o.F for p in f]
        x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
        o.u = unit or fill * min(W / max(1e-6, x1 - x0), H / max(1e-6, y1 - y0))
        o.ox, o.oy = cx * W - (x0 + x1) / 2 * o.u, cy * H - (y0 + y1) / 2 * o.u

    def at(o, p):
        x, y, d = o.to(p)
        return o.ox + x * o.u, o.oy + y * o.u, d

    def tube(o, a, b, w, ramp):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d < 1e-6:
            return
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        if nx < -0.05 or (abs(nx) <= 0.05 and ny < 0):                        # the light always falls on the same side
            nx, ny = -nx, -ny
        tx, ty = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        add = lambda s, e, c, i=0.0: o.doc.add("Art", Shape(polygon([(a[0] + tx * i + nx * s, a[1] + ty * i + ny * s), (b[0] - tx * i + nx * s, b[1] - ty * i + ny * s), (b[0] - tx * i + nx * e, b[1] - ty * i + ny * e), (a[0] + tx * i + nx * e, a[1] + ty * i + ny * e)]), fill=c))
        add(-w * 0.72, w * 0.72, o.bg, min(w * 0.8, d * 0.3))                   # a gap where it passes over another
        n = len(ramp)
        for i, c in enumerate(ramp):                                          # every stripe runs on under the next: no seams
            add(-w / 2 + w * i / n, w / 2, c)

    def draw(o, w, ramps, ball=0.78):
        items = []
        nodes = {}
        for (p, q), (sw, kind) in o.S.items():
            A, B = o.at(p), o.at(q)
            items.append(((A[2] + B[2]) / 2, 1, (A, B, w * sw, ramps[kind % len(ramps)])))
            for n_, N in ((p, A), (q, B)):
                if n_ not in nodes or nodes[n_][1] < sw:
                    nodes[n_] = (N, sw, kind)
        for n_, (N, sw, kind) in nodes.items():
            items.append((N[2] + 0.02, 2, (N, w * sw * ball, ramps[kind % len(ramps)])))
        for pts, col in o.F:
            P = [o.at(p) for p in pts]
            items.append((sum(q[2] for q in P) / len(P) - 0.03, 0, (P, col)))
        circ = lambda x, y, r: polygon([(x + r * math.cos(TAU * i / 40), y + r * math.sin(TAU * i / 40)) for i in range(40)])
        for _d, k, D in sorted(items, key=lambda t: (round(t[0], 5), t[1])):
            if k == 0:
                o.doc.add("Art", Shape(polygon([q[:2] for q in D[0]]), fill=D[1]))
            elif k == 1:
                o.tube(*D)
            else:
                (x, y, _z), r, ramp = D
                o.doc.add("Art", Shape(circ(x, y, r * 1.28), fill=o.bg))
                n = len(ramp)
                for i, c in enumerate(ramp):                                  # a ball in the same colours, lit from one side
                    t = 1 - i / n
                    o.doc.add("Art", Shape(circ(x + r * 0.32 * (1 - t), y - r * 0.32 * (1 - t), r * t), fill=c))


def _turn(a, b, c=0.0):
    """A view from the side a, the height b, rolled by c: rows are right, up, towards the eye."""
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    r, u, f = (ca, sa, 0), (-sa * sb * -1 * -1, ca * sb * -1 * -1, cb), (sa * cb, -ca * cb, sb)
    u = (f[1] * r[2] - f[2] * r[1], f[2] * r[0] - f[0] * r[2], f[0] * r[1] - f[1] * r[0])
    return tuple(r[i] * cc + u[i] * sc for i in range(3)), tuple(-r[i] * sc + u[i] * cc for i in range(3)), f


def _begin(rng, W, H, sets):
    c = _colors(rng, sets)
    doc = Doc(W, H, c[0])
    doc.layer("Art")
    return doc, c


CUBE = [((i, j, k), tuple(v + (a == ax) for ax, v in enumerate((i, j, k)))) for i in (0, 1) for j in (0, 1) for k in (0, 1) for a in range(3) if (i, j, k)[a] == 0]


def _cube(F, o, s, w, kind=0, brace=None):
    pt = lambda p: tuple(o[i] + s * p[i] for i in range(3))
    for p, q in CUBE:
        F.seg(pt(p), pt(q), w, kind)
    if brace == "x":
        for a in range(3):
            for v in (0, 1):
                u = [i for i in range(3) if i != a]
                P = []
                for m_, n_ in ((0, 0), (1, 1), (0, 1), (1, 0)):
                    p = [0, 0, 0]
                    p[a], p[u[0]], p[u[1]] = v, m_, n_
                    P.append(pt(p))
                F.seg(P[0], P[1], w * 0.7, kind + 1)
                if (a + v) % 2:
                    F.seg(P[2], P[3], w * 0.7, kind + 1)
    elif brace == "star":                                                     # from the middle to every corner
        c = pt((0.5, 0.5, 0.5))
        for i in (0, 1):
            for j in (0, 1):
                for k in (0, 1):
                    F.seg(c, pt((i, j, k)), w * 0.7, kind + 1)


def truss_fractal(rng, W, H, pal=None):
    doc, (bg, a, b) = _begin(rng, W, H, TUBE)
    v, ch = rng.uniform, rng.choice
    kind = ch(["grow", "grow", "sponge", "tetra", "tetra", "octa", "inward", "corner", "stairs", "cross"])
    F = Frame(doc, bg)
    w = 0.11
    if kind == "grow":                                                        # a cube with half-size cubes on its faces, and so on
        deep = ch([2, 2, 3])
        brace = ch([None, "star", None])

        def grow(c, s, d, skip, w_):
            _cube(F, tuple(q - s / 2 for q in c), s, w_, (deep - d), brace if d else None)
            if d:
                for ax in range(3):
                    for e in (-1, 1):
                        if (ax, e) != skip:
                            n = list(c)
                            n[ax] += e * s * 0.75
                            grow(tuple(n), s / 2, d - 1, (ax, -e), w_ * 0.62)
        grow((0, 0, 0), 2.0, deep, None, 1.5)
        F.view = None if rng.random() < 0.5 else _turn(v(0.3, 1.2), v(0.35, 0.75))
    elif kind == "sponge":
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    if (i == 1) + (j == 1) + (k == 1) < 2:
                        _cube(F, (i, j, k), 1, 1.0 if (i + j + k) % 2 else 0.9, (i + j + k) % 2, None)
                        if i + j + k in (0, 6) or rng.random() < 0.25:        # some cells hold a small one
                            _cube(F, (i + 0.28, j + 0.28, k + 0.28), 0.44, 0.6, 1)
        w = 0.1
    elif kind in ("tetra", "octa"):
        deep = 3 if kind == "tetra" else 2
        if kind == "tetra":
            V = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
        else:
            V = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]

        def split(P, d, w_):
            if d == 0:
                for i in range(len(P)):
                    for j in range(i):
                        if kind == "tetra" or i // 2 != j // 2:
                            F.seg(P[i], P[j], w_, ch([0, 0, 1]) if deep == 9 else (0 if (i + j) % 2 else 1))
                return
            for i in range(len(P)):
                split([tuple((P[i][q] + p[q]) / 2 for q in range(3)) for p in P], d - 1, w_)
        split([tuple(2.4 * q for q in p) for p in V], deep, 1.0)
        if kind == "tetra":                                                   # standing on its base
            g_ = 1 / 3 ** 0.5
            R_ = ((2 ** -0.5, -(2 ** -0.5), 0), (6 ** -0.5, 6 ** -0.5, -2 * 6 ** -0.5), (g_, g_, g_))
            F.S = {tuple(tuple(sum(R_[r][q] * p[q] for q in range(3)) for r in range(3)) for p in k_): w__ for k_, w__ in F.S.items()}
        F.view = _turn(v(0.2, 0.6) if kind == "octa" else v(-0.4, 0.5), v(0.15, 0.4))
        w = 0.085 if kind == "tetra" else 0.13
    elif kind == "inward":                                                    # cubes shrinking into the middle, joined at the corners
        n, r = ch([4, 5, 6]), v(0.58, 0.68)
        s = 3.0
        prev = None
        tw = ch([0, 0, 0.18, 0.3])
        for i in range(n):
            t = tw * i
            R = lambda p: ((p[0] * math.cos(t) - p[1] * math.sin(t)) * s, (p[0] * math.sin(t) + p[1] * math.cos(t)) * s, p[2] * s)
            C = {p: R(tuple(q - 0.5 for q in p)) for e in CUBE for p in e}
            for p, q in CUBE:
                F.seg(C[p], C[q], 1.5 * r ** (i * 0.8), i % 2)
            if prev:
                for p in C:
                    F.seg(C[p], prev[p], 0.9 * r ** (i * 0.8), (i + 1) % 2)
            prev, s = C, s * r
        F.view = ch([None, _turn(v(0.3, 0.9), v(0.3, 0.7))])
        w = 0.1
    else:
        n = ch([3, 4, 5]) if kind != "cross" else ch([1, 2])
        cells = set()
        if kind == "corner":
            cells = {(i, j, k) for i in range(n) for j in range(n) for k in range(n) if i + j + k < n}
        elif kind == "stairs":                                                # a stepped pyramid seen from its corner
            for k in range(n):
                cells |= {(i, j, k) for i in range(k, 2 * n - 1 - k) for j in range(k, 2 * n - 1 - k) if i in (k, 2 * n - 2 - k) or j in (k, 2 * n - 2 - k)}
        else:
            for i in range(-n, n + 1):
                cells |= {(i, 0, 0), (0, i, 0), (0, 0, i)}
            for c in [(n, 0, 0), (0, n, 0), (0, 0, n), (-n, 0, 0), (0, -n, 0), (0, 0, -n)]:
                for ax in range(3):
                    for e in (-1, 1):
                        p = list(c)
                        p[ax] += e
                        cells.add(tuple(p))
        br = ch(["x", None, "star"])
        for c in cells:
            _cube(F, c, 1, 1.0, 0, br if br != "x" or sum(c) % 2 == 0 else None)
        w = 0.1
    F.fit(W, H, v(0.8, 0.9))
    F.draw(F.u * w, [a, b])
    seal(doc, W, H)
    what = {"grow": "Cube Fractal", "sponge": "Hollow Cube Fractal", "tetra": "Tetrahedron Fractal", "octa": "Octahedron Fractal", "inward": "Cubes Within Cubes", "corner": "Stepped Corner Framework", "stairs": "Stepped Pyramid Framework", "cross": "Growing Cross Framework"}[kind]
    title = f"{what} Made Of Striped Tubes, Isometric Truss Structure With Colored Pipes, Mathematical Geometric Art, Retro 3D Space Frame"
    return doc, _out("truss_fractal", what, title, [what, "Isometric Pipe Fractal", "Geometric Space Frame"], "Striped tubes build a shape out of smaller copies of itself.", ["fractal", "isometric", "truss", "pipes", "framework", "structure", "3d", "mathematics", "scaffold", "retro"], a[:3] + b[:1], bg)


def truss_loop(rng, W, H, pal=None):
    doc, (bg, a, b) = _begin(rng, W, H, TUBE)
    v, ch = rng.uniform, rng.choice
    dark = luminance(bg) < 0.3
    fc = [mix(bg, c, q) for c, q in ((a[len(a) // 2], 0.10 if dark else 0.14), (a[0], 0.2 if dark else 0.2), (b[0], 0.2 if dark else 0.22))]

    def loop(cx, cy, size, n, flip, brace, A, B):
        """n cells a side. Along x, then y, then up: in this view the end lands exactly on the start."""
        P = [(i, 0, 0) for i in range(n)] + [(n, j, 0) for j in range(n)] + [(n, n, k) for k in range(n)]
        half = [p for p in P if p[0] == n and p[1] == n and p[2] >= max(1, n // 2)]
        rest = [p for p in P if p not in half]
        order = sorted(half, key=lambda p: sum(p)) + sorted(rest, key=lambda p: sum(p))
        G = Frame(doc, bg)
        for p in P:
            _cube(G, p, 1, 1.0)
        G.fit(W, H, 1, cx, cy, 1.0)
        xs = [G.at(q)[:2] for p in P for q in ((p[0], p[1], p[2]), (p[0] + 1, p[1] + 1, p[2] + 1), (p[0] + 1, p[1], p[2]), (p[0], p[1] + 1, p[2]))]
        u = size / (max(x for x, _ in xs) - min(x for x, _ in xs))
        G.fit(W, H, 1, cx, cy, u)
        base = (G.ox, G.oy)
        S = set(P)
        for c in order:
            K = Frame(doc, bg)
            K.u, (K.ox, K.oy) = G.u, base
            i, j, k = c
            has = lambda d: tuple(c[q] + d[q] for q in range(3)) in S
            for d, q, f in (((0, 0, 1), ((i, j, k + 1), (i + 1, j, k + 1), (i + 1, j + 1, k + 1), (i, j + 1, k + 1)), 0), ((1, 0, 0), ((i + 1, j, k), (i + 1, j + 1, k), (i + 1, j + 1, k + 1), (i + 1, j, k + 1)), 1), ((0, 1, 0), ((i, j + 1, k), (i + 1, j + 1, k), (i + 1, j + 1, k + 1), (i, j + 1, k + 1)), 2)):
                if has(d):
                    continue
                K.face(q, fc[f])
                for m_ in range(4):
                    K.seg(q[m_], q[(m_ + 1) % 4], 1.0, 0)
                if brace == "x":
                    K.seg(q[0], q[2], 0.72, 1)
                    K.seg(q[1], q[3], 0.72, 1)
                elif brace == "one":
                    K.seg(q[(i + j + k) % 2], q[(i + j + k) % 2 + 2], 0.72, 1)
            if K.S:
                K.draw(G.u * 0.15, [A, B])
    how = ch(["one", "one", "nest", "pattern"])
    m = min(W, H)
    br = ch(["one", "one", "x", "none"])
    if how == "one":
        loop(0.5, 0.5, 0.76 * m, ch([4, 5, 6]), 0, br, a, b)
    elif how == "nest":
        n = 9
        loop(0.5, 0.5, 0.78 * m, n, 0, br, a, b)
        loop(0.5, 0.5, 0.3 * m, 4, 0, br, b, a)
    else:
        q = ch([2, 3])
        s = m / q
        nx, ny = math.ceil(W / s) + 1, math.ceil(H / (s * 0.98)) + 1
        for j in range(ny):
            for i in range(nx):
                x, y = (i + 0.5 * (j % 2)) * s, (j + 0.5) * s * 0.98
                loop(x / W, y / H, 0.84 * s, 4 if q == 2 else 3, 0, br, *((a, b) if (i + j) % 2 else (b, a)))
    seal(doc, W, H)
    title = "Impossible Triangle Built From Truss Framework, Optical Illusion With Striped Pipes, Isometric Paradox Structure, Geometric Op Art"
    return doc, _out("truss_loop", "Impossible Truss Triangle", title, ["Impossible Triangle Framework", "Optical Illusion Truss", "Isometric Paradox"], "A framework triangle whose corners all turn the wrong way.", ["impossible", "optical illusion", "triangle", "paradox", "isometric", "truss", "pipes", "op art", "3d", "structure"], a[:3] + b[:1], bg)


def _solids():
    g = (1 + 5 ** 0.5) / 2
    ico = [p for s in (-1, 1) for t in (-g, g) for p in ((0, s, t), (s, t, 0), (t, 0, s))]
    dod = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)] + [p for s in (-1 / g, 1 / g) for t in (-g, g) for p in ((0, s, t), (s, t, 0), (t, 0, s))]
    octa = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    cube = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    cubo = [p for s in (-1, 1) for t in (-1, 1) for p in ((0, s, t), (s, 0, t), (s, t, 0))]
    tet = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    out = {}
    for n, V in (("icosahedron", ico), ("dodecahedron", dod), ("octahedron", octa), ("cube", cube), ("cuboctahedron", cubo), ("tetrahedron", tet)):
        r = math.dist(V[0], (0, 0, 0))
        V = [tuple(q / r for q in p) for p in V]
        e = min(math.dist(V[0], q) for q in V[1:])
        out[n] = (V, [(p, q) for i, p in enumerate(V) for q in V[:i] if math.dist(p, q) < e * 1.02])
    return out


def truss_shells(rng, W, H, pal=None):
    doc, (bg, a, b) = _begin(rng, W, H, TUBE)
    v, ch = rng.uniform, rng.choice
    SOL = _solids()
    names = list(SOL)

    def nest(cx, cy, fill, chain, view, r, A, B, link):
        F = Frame(doc, bg, view)
        s, prev = 1.0, None
        for i, n in enumerate(chain):
            V, E = SOL[n]
            P = {p: tuple(q * s for q in p) for p in V}
            for p, q in E:
                F.seg(P[p], P[q], 1.0 * (0.62 + 0.38 * s), i % 2)
            if link and prev:
                for p in V:                                                   # every corner holds on to the nearest one outside
                    far = min(prev, key=lambda q: math.dist(q, P[p]))
                    F.seg(P[p], far, 0.62 * (0.6 + 0.4 * s), (i + 1) % 2)
            prev, s = list(P.values()), s * r
        F.fit(W, H, fill, cx, cy)
        F.draw(F.u * (0.062 if len(chain) > 2 else 0.075), [A, B])
    how = ch(["big", "big", "three", "grid"])
    m = min(W, H)
    if how == "big":
        n = ch([2, 3, 3, 4])
        c0 = ch(["icosahedron", "dodecahedron", "cuboctahedron", "octahedron", "cube"])
        same = rng.random() < 0.35
        dual = {"icosahedron": "dodecahedron", "dodecahedron": "icosahedron", "cube": "octahedron", "octahedron": "cube", "cuboctahedron": "octahedron", "tetrahedron": "tetrahedron"}
        chain = [c0]
        while len(chain) < n:
            chain.append(c0 if same else dual[chain[-1]])
        nest(0.5, 0.5, 0.88, chain, _turn(v(0.1, 0.7), v(0.2, 0.6), v(-0.3, 0.3)), v(0.56, 0.68), a, b, rng.random() < 0.6)
        what = chain[0]
    else:
        nx, ny = (3, 1) if how == "three" else (4, 3)
        if W < H:
            nx, ny = (1, 3) if how == "three" else (3, 5)
        elif W < 1.2 * H and how == "three":
            nx, ny = 2, 2
        pool = []
        cw, chh = W / nx, H / ny
        for j in range(ny):
            for i in range(nx):
                pool = pool or rng.sample(names, len(names))
                n = pool.pop()
                nest((i + 0.5) / nx, (j + 0.5) / ny, 0.84 * min(cw, chh) / m, [n, ch(names)] if how == "three" or rng.random() < 0.5 else [n], _turn(v(0.1, 0.9), v(0.2, 0.6)), 0.5, *((a, b) if (i + j) % 2 else (b, a)), False)
        what = "crystal"
    seal(doc, W, H)
    title = f"Nested {what.title()} Frames Made Of Striped Tubes, Platonic Solids Inside Each Other, Sacred Geometry In 3D, Mathematical Space Frame Art"
    return doc, _out("truss_shells", f"Nested {what.title()} Frames", title, ["Nested Crystal Frames", "Platonic Solids In 3D", "Sacred Geometry Framework"], "Crystal frames of striped tubes sit one inside the other.", ["platonic solids", what, "sacred geometry", "polyhedron", "framework", "3d", "crystal", "mathematics", "structure", "nested"], a[:3] + b[:1], bg)


# ---------------------------------------------------------------- frames within frames
WEAVE = [("#F4F3F8", ["#0B3FC8", "#2F8FD8", "#1F8A6A", "#F2DC6A", "#FF8A2E", "#FF2A1E"]), ("#0C0D18", ["#2A1FD0", "#3FA8FF", "#FFFFFF", "#FFE14D", "#FF6A1E", "#E01A4A"]), ("#FBF3E4", ["#1B3A5A", "#3F8F8A", "#F7EAC8", "#F2A24A", "#D8432E"]), ("#F6F0FF", ["#4A1FB8", "#C04AF0", "#FFD0F0", "#FFFFFF", "#4FD8E8", "#0F6A9A"]), ("#101A14", ["#0A5A3A", "#3FD88A", "#F0FFD8", "#FFE24A", "#FF7A3A"]), ("#FFFFFF", ["#111111", "#111111", "#FFFFFF", "#FF2E1F", "#FF2E1F"]), ("#FFE9D8", ["#7A1F5A", "#E8408A", "#FFB43A", "#FF6A3A", "#2F6FD0"])]


def truss_dense(rng, W, H, pal=None):
    """Every face is a web of small frames, and in each frame sits another."""
    doc, (bg, ramp) = _begin(rng, W, H, WEAVE)
    v, ch = rng.uniform, rng.choice
    F = Frame(doc, bg)
    motif = ch(["box", "box", "diamond", "wedge", "mixed"])
    deep = ch([1, 2, 2])
    a, b = v(0.3, 0.38), v(0.34, 0.46)
    if a + b > 0.78:
        b = 0.78 - a
    mid = lambda p, q, t=0.5: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

    def web(P, w, d, seed):
        """One cell: a small frame in the middle, held by struts from the corners."""
        c = (sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4)
        kind = motif if motif != "mixed" else ("box", "diamond", "wedge")[seed % 3]
        if kind == "box":                                                     # its sides run along the diagonals of the cell
            u, t = ((P[2][0] - P[0][0]) / 2 * a, (P[2][1] - P[0][1]) / 2 * a), ((P[1][0] - P[3][0]) / 2 * b, (P[1][1] - P[3][1]) / 2 * b)
            Q = [(c[0] + e * u[0] + g * t[0], c[1] + e * u[1] + g * t[1]) for e, g in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        elif kind == "diamond":
            Q = [mid(c, mid(P[i], P[(i + 1) % 4]), 0.62) for i in range(4)]
        else:
            Q = [mid(c, P[i], 0.52) for i in range(4)]
            Q = [mid(Q[i], Q[(i + 1) % 4], 0.18) for i in range(4)]
        if d > 0:
            web(Q, w * 0.62, d - 1, seed + 1)
        for p in P:
            for q in sorted(Q, key=lambda q: math.dist(p, q))[:2]:
                F.tube(p, q, w * 0.82, ramp)
        for i in range(4):
            F.tube(Q[i], Q[(i + 1) % 4], w, ramp)
    # what it is spread over
    how = ch(["slabs", "slabs", "steps", "towers", "ground", "ground", "ring"])
    B = []                                                                    # boxes: x, y, z, sizes
    n = ch([7, 8, 9, 10])
    if how == "slabs":
        z = 0
        for i in range(ch([2, 3, 4])):
            h = ch([1, 1, 2])
            s = n - ch([0, 0, 1, 2]) * (i % 2)
            o = (n - s) // 2
            B.append((o, o, z, s, s, h))
            z += h + ch([2, 3])
    elif how == "steps":
        for i in range(ch([3, 4])):
            s = n - 2 * i
            if s > 0:
                B.append((i, i, i * 2, s, s, 2))
    elif how == "towers":
        for i in range(3):
            for j in range(3):
                if rng.random() < 0.85:
                    B.append((i * 3, j * 3, 0, 2, 2, ch([1, 2, 3, 4, 5])))
    elif how == "ring":
        for z in (0, 4):
            B += [(0, 0, z, 6, 2, 1), (0, 2, z, 2, 2, 1), (4, 2, z, 2, 2, 1), (0, 4, z, 6, 2, 1)]
        B += [(x, y, 1, 1, 1, 3) for x in (0, 5) for y in (0, 5)]
    if how == "ground":
        F.u = min(W, H) / ch([5, 7, 9])
        F.ox, F.oy = W / 2, H / 2
        R = int((W + H) / F.u) + 2
        g = ch([3, 4, 5])
        low = {(i, j) for i in range(-R, R) for j in range(-R, R) if i % g and j % g and (i // g + j // g) % 2 == 0} if rng.random() < 0.8 else set()
        z = lambda i, j: 0 if (i, j) in low else 1
        Fs = []
        for i in range(-R, R):
            for j in range(-R, R):
                x, y, _d = F.at((i + 0.5, j + 0.5, 0.5))
                if not (-F.u < x < W + F.u and -F.u < y < H + F.u):
                    continue
                h = z(i, j)
                Fs.append((i + j + 2 * h, [(i, j, h), (i + 1, j, h), (i + 1, j + 1, h), (i, j + 1, h)], i + 2 * j))
                if h and not z(i + 1, j):
                    Fs.append((i + j + 1.6, [(i + 1, j, 0), (i + 1, j + 1, 0), (i + 1, j + 1, 1), (i + 1, j, 1)], i + j))
                if h and not z(i, j + 1):
                    Fs.append((i + j + 1.6, [(i, j + 1, 0), (i + 1, j + 1, 0), (i + 1, j + 1, 1), (i, j + 1, 1)], i + j))
        edge = g
    else:
        for x, y, z, sx, sy, sz in B:
            F.S[((x, y, z), (x + sx, y + sy, z + sz))] = (1, 0)
            F.S[((x + sx, y, z), (x, y + sy, z + sz))] = (1, 0)
            F.S[((x + sx, y + sy, z), (x, y, z + sz))] = (1, 0)
        F.fit(W, H, v(0.8, 0.88))
        full = {(x + i, y + j, z + k) for x, y, z, sx, sy, sz in B for i in range(sx) for j in range(sy) for k in range(sz)}
        Fs = []
        for x, y, z in full:
            if (x, y, z + 1) not in full:
                Fs.append((x + y + z + 2, [(x, y, z + 1), (x + 1, y, z + 1), (x + 1, y + 1, z + 1), (x, y + 1, z + 1)], x + 2 * y))
            if (x + 1, y, z) not in full:
                Fs.append((x + y + z + 2, [(x + 1, y, z), (x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x + 1, y, z + 1)], y + z))
            if (x, y + 1, z) not in full:
                Fs.append((x + y + z + 2, [(x, y + 1, z), (x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x, y + 1, z + 1)], x + z))
        edge = 0
    w = F.u * v(0.085, 0.12)
    for _d, P, seed in sorted(Fs, key=lambda t: t[0]):
        Q = [F.at(p)[:2] for p in P]
        doc.add("Art", Shape(polygon(Q), fill=bg))
        web(Q, w, deep - 1, seed)
        for i in range(4):
            p, q = P[i], P[(i + 1) % 4]
            strong = edge and ((p[0] == q[0] and p[0] % edge == 0) or (p[1] == q[1] and p[1] % edge == 0))
            F.tube(Q[i], Q[(i + 1) % 4], w * (1.35 if strong else 1.05), ramp)
    seal(doc, W, H)
    title = "Intricate Isometric Lattice Of Colored Struts, Frames Within Frames On Stacked Slabs, Fractal Truss Structure, Detailed Geometric Line Art"
    return doc, _out("truss_dense", "Intricate Strut Lattice", title, ["Intricate Isometric Lattice", "Fractal Strut Structure", "Detailed Geometric Framework"], "Hundreds of small frames hang in a web of coloured struts.", ["isometric", "lattice", "truss", "fractal", "intricate", "detailed", "structure", "geometric", "frames", "album cover"], ramp[:4], bg)


# ---------------------------------------------------------------- solids eaten away
def _solid(rng, kind):
    """(n, inside(x, y, z)) of a recursive solid of n x n x n cells."""
    if kind == "sponge":
        n = rng.choice([9, 27])
        def f(x, y, z):
            while x or y or z:
                if (x % 3 == 1) + (y % 3 == 1) + (z % 3 == 1) >= 2:
                    return False
                x, y, z = x // 3, y // 3, z // 3
            return True
    elif kind == "pyramid":                                                   # Sierpinski in cells
        n = rng.choice([16, 32])
        f = lambda x, y, z: (x & y) == 0 and (y & z) == 0 and (x & z) == 0
    elif kind == "corner":                                                    # a corner is missing from every corner
        n = rng.choice([16, 32])
        def f(x, y, z):
            h = n // 2
            while h >= 1:
                a, b, c = x >= h, y >= h, z >= h
                if a and b and c:
                    return False
                x, y, z = x % h, y % h, z % h
                if not (a or b or c):
                    return True
                h //= 2
            return True
    elif kind == "cross":                                                     # Vicsek: a cross of crosses
        n = rng.choice([9, 27])
        def f(x, y, z):
            for _ in range(3 if n == 27 else 2):
                if (x % 3 != 1) + (y % 3 != 1) + (z % 3 != 1) > 1:
                    return False
                x, y, z = x // 3, y // 3, z // 3
            return True
    elif kind == "city":                                                      # every quarter is divided again, or not
        n = 32
        T = {}

        def cut(x, y, s, h):
            if s > 2 and rng.random() < (0.95 if s > 8 else 0.7):
                for a in (0, 1):
                    for b in (0, 1):
                        cut(x + a * s // 2, y + b * s // 2, s // 2, max(1, int(h * rng.uniform(0.45, 1.0))))
            else:
                for i in range(s):
                    for j in range(s):
                        T[(x + i, y + j)] = h
        cut(0, 0, 32, 26)
        f = lambda x, y, z: z < T[(x, y)]
    else:                                                                     # a cube with a random part gone, and the same part in what is left
        n, q = 27, 3
        gone = set(rng.sample([(a, b, c) for a in range(3) for b in range(3) for c in range(3)], rng.choice([6, 8, 10])))
        def f(x, y, z):
            for _ in range(3):
                if (x % 3, y % 3, z % 3) in gone:
                    return False
                x, y, z = x // 3, y // 3, z // 3
            return True
        del q
    return n, f


def _see(n, inside):
    """What the eye sees of it in isometric: {(way it faces, depth): triangles on the unit plane}."""
    full = [[[inside(x, y, z) for z in range(n)] for y in range(n)] for x in range(n)]
    at = lambda p: 0 <= p[0] < n and 0 <= p[1] < n and 0 <= p[2] < n and full[p[0]][p[1]][p[2]]
    iso = lambda x, y, z: ((x - y) * C30, (x + y) * 0.5 - z)
    out = {}
    for x in range(n):
        for y in range(n):
            for z in range(n):
                if not full[x][y][z]:
                    continue
                for ax in range(3):
                    c = [x, y, z]
                    c[ax] += 1
                    if at(c):
                        continue
                    o1, o2 = [i for i in range(3) if i != ax]
                    for first, second in ((o1, o2), (o2, o1)):                # the half of the face from which the ray leaves over `first`
                        p, hid, k = list(c), False, 0
                        while max(p) < n:
                            step = (first, second, ax)[k % 3]
                            p[step] += 1
                            k += 1
                            if at(p):
                                hid = True
                                break
                        if hid:
                            continue
                        b = [x, y, z]
                        b[ax] += 1
                        q1, q2 = list(b), list(b)
                        q1[first] += 1
                        q2[first] += 1
                        q2[second] += 1
                        out.setdefault((ax, b[ax]), []).append([iso(*b), iso(*q1), iso(*q2)])
    return out


#        ground from, to; the ramp light to dark
SHADE = [(["#120A2E", "#3A1C78", "#F0428A"], ["#FFF3A8", "#FFB03A", "#FF4F6A", "#8A1E8A", "#1A0A3A"]), (["#F6F0E2", "#F7C8B0"], ["#FFFFFF", "#7FE0F0", "#2F7FF0", "#3A1FA8", "#120A3A"]), (["#06060A", "#101A3A", "#1F4FA0"], ["#F4FFD0", "#9AF04A", "#1FB86A", "#0A5A6A", "#04141C"]), (["#FFD83A", "#FF9A2E"], ["#FFFFFF", "#FF9AC8", "#F0327A", "#6A1470", "#1A0626"]),
         (["#0B2B2E", "#146A64"], ["#FFF6D8", "#FFC45A", "#F0683A", "#A81F3A", "#2A0A18"]), (["#FFFFFF", "#D8E4F4"], ["#FFF200", "#FF7A00", "#EC008C", "#2E3192", "#0A0A20"]), (["#1A1A1E", "#3A3A42"], ["#FFFFFF", "#C8C8D0", "#7A7A86", "#2E2E36", "#08080A"]), (["#2A0A3A", "#FF7A5A"], ["#E8FFFB", "#5FF0E0", "#2F9AF0", "#4A2FC0", "#12041C"]), (["#E8E4DA", "#C8C0B0"], ["#FFFFFF", "#F4A6A0", "#D8323A", "#5A0E1E", "#180408"])]


def _place(rng, W, H, box):
    """How big and where: the whole solid, or so near that it runs off the page."""
    m = min(W, H)
    x0, y0, x1, y1 = box
    if rng.random() < 0.5:
        u = 0.86 * min(W / (x1 - x0), H / (y1 - y0))
        dx, dy = 0, 0
    else:
        u = rng.uniform(1.05, 1.5) * max(W / (x1 - x0), H / (y1 - y0)) * (1 if W > H else 0.8)
        dx, dy = rng.uniform(-0.08, 0.08) * m, rng.uniform(-0.08, 0.08) * m
    return u, W / 2 - (x0 + x1) / 2 * u + dx, H / 2 - (y0 + y1) / 2 * u + dy


KINDS = {"sponge": "Hollow Cube", "pyramid": "Triangle Pyramid", "corner": "Stepped Corner", "cross": "Cross Of Crosses", "city": "Divided City", "worn": "Hollowed Block"}


def _faces(rng, W, H, kind):
    n, f = _solid(rng, kind)
    V = _see(n, f)
    Q = [p for T in V.values() for t in T for p in t]
    u, cx, cy = _place(rng, W, H, (min(p[0] for p in Q), min(p[1] for p in Q), max(p[0] for p in Q), max(p[1] for p in Q)))
    to = lambda p: (cx + p[0] * u, cy + p[1] * u)
    out = []
    for (ax, d), T in sorted(V.items(), key=lambda t: (t[0][0], t[0][1])):
        P = []
        for t in T:
            q = [(int(x * SC), int(y * SC)) for x, y in map(to, t)]
            if max(p[0] for p in q) < 0 or min(p[0] for p in q) > W * SC or max(p[1] for p in q) < 0 or min(p[1] for p in q) > H * SC:
                continue
            P.append(q)
        if P:
            out.append((ax, d / n, P))
    return n, u, cx, cy, out


def fractal_dither(rng, W, H, pal=None):
    ground, ramp = rng.choice(SHADE)
    from . import params
    if params.get().color_seed:
        import random
        ground, ramp = random.Random(params.get().color_seed).choice(SHADE)
    doc = Doc(W, H, ground[0])
    doc.layer("Art")
    v, ch = rng.uniform, rng.choice
    page = _page(W, H)
    k = Kit(doc, "Art", "#000000")
    k.frame(0, 0, 1, page)
    kind = ch(["sponge", "sponge", "pyramid", "corner", "cross", "city", "city", "worn"])
    n, u, cx, cy, F = _faces(rng, W, H, kind)
    cell = min(W, H) / ch([110, 140, 170, 200])
    how = ch(["down", "glow"])
    paint(k, page, page, ground, fade(how, W, H), cell)
    base = {2: v(0.0, 0.1), 0: v(0.38, 0.48), 1: v(0.62, 0.74)} if rng.random() < 0.5 else {2: v(0.0, 0.1), 1: v(0.38, 0.48), 0: v(0.62, 0.74)}
    e = 0.35 / 1
    for ax, d, P in F:
        U = _union([q if _area(q) > 0 else q[::-1] for q in P])
        U = _grow(U, 0.3)                                                     # neighbours overlap by a hair: no light between them
        g = (lambda x, y, b=base[ax], d=d: b + e * (1 - d) * 0.75 + 0.3 * ((y - cy) / (2 * n * u) + 0.25) + 0.12 * ((x - cx) / (2 * n * u)))
        paint(k, page, U, ramp, g, cell)
    seal(doc, W, H)
    nm = KINDS[kind]
    title = f"{nm} Fractal In Isometric View With Dithered Shading, Retro Bitmap 3D Geometry, Recursive Mathematical Structure, Pixel Grain Gradient Art"
    return doc, _out("fractal_dither", f"Dithered {nm} Fractal", title, ["Dithered 3D Fractal", "Recursive Isometric Cubes", "Retro Bitmap Geometry"], "A solid hollowed out again and again, shaded with fine square grain.", ["fractal", "dither", "isometric", "cube", "pixel", "bitmap", "3d", "recursive", "mathematics", "retro"], ramp[:4], ground[0])


def _area(q):
    return sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q))) / 2


def _grow(P, d):
    from .geoart5 import _off
    return _off(P, d)


def fractal_blocks(rng, W, H, pal=None):
    SETS = [("#F3EEE2", ["#FF4F2E", "#FFB52E", "#FFE98A", "#4FC0A8", "#1F5FA8", "#2A1F5A"], "#14101E"), ("#0D0D14", ["#FF2E88", "#FF8A3A", "#FFE24A", "#4FE0A0", "#2F9AF0", "#6A3FE0"], "#0D0D14"), ("#FFFFFF", ["#0A2A6A", "#1F5FD0", "#4FA8F0", "#A8DCFF", "#FFFFFF"], "#0A1A3A"), ("#F7C948", ["#FFFFFF", "#F7A8B8", "#E8506A", "#8A1F4A", "#2A0F2A"], "#1A0A1A"),
            ("#16302E", ["#F6E7C8", "#F2B24A", "#F0683A", "#C23A4A", "#3FA89A"], "#0A1614"), ("#E9DDF5", ["#FFF6A8", "#FFB8D8", "#C87AF0", "#6A4FE0", "#1F2A7A"], "#120E30"), ("#111111", ["#FFFFFF", "#D8D8D8", "#9A9A9A", "#5A5A5A", "#2A2A2A"], "#111111")]
    bg, cols, ink = _colors(rng, SETS)
    doc = Doc(W, H, bg)
    doc.layer("Art")
    v, ch = rng.uniform, rng.choice
    kind = ch(["sponge", "sponge", "pyramid", "corner", "cross", "city", "city", "worn"])
    n, u, cx, cy, F = _faces(rng, W, H, kind)
    k = Kit(doc, "Art", "#000000")
    k.frame(0, 0, 1, _page(W, H))
    shade = {2: 0.0, 0: v(0.12, 0.2), 1: v(0.34, 0.46)}
    turn = v(0, 1)
    by = ch(["depth", "depth", "way"])

    def col(ax, d):
        t = (d * 1.2 + turn) % 1 if by == "depth" else (ax / 3 + 0.33 * d + turn) % 1
        t *= len(cols) - 1
        i = min(len(cols) - 2, int(t))
        c = mix(cols[i], cols[i + 1], t - i)
        return mix(mix(c, "#FFFFFF", 0.12) if ax == 2 else c, ink, shade[ax])
    lw = max(0.6, 0.035 * u) if n < 20 else max(0.4, 0.028 * u)
    lined = rng.random() < 0.7
    for ax, d, P in F:
        U = _grow(_union([q if _area(q) > 0 else q[::-1] for q in P]), 0.3)
        k.put(U, col(ax, d))
    if lined:                                                                 # the outline of every plane, thin
        from .geoart import SUB, _clip
        for ax, d, P in F:
            U = _union([q if _area(q) > 0 else q[::-1] for q in P])
            k.put(_clip(_grow(U, lw / 2), _grow(U, -lw / 2), SUB), ink)
    seal(doc, W, H)
    nm = KINDS[kind]
    title = f"{nm} Fractal In Isometric View, Colorful Recursive Blocks That Change Color With Depth, Mathematical 3D Geometry, Modern Abstract Structure"
    return doc, _out("fractal_blocks", f"{nm} Fractal Blocks", title, ["Isometric Fractal Blocks", "Recursive 3D Geometry", "Colorful Cube Structure"], "A solid hollowed out again and again, coloured by depth.", ["fractal", "isometric", "cube", "blocks", "3d", "recursive", "mathematics", "colorful", "structure"], cols[:4], bg)


STYLES = {"truss_dense": "Intricate strut lattice", "truss_fractal": "Pipe fractals (cubes, pyramids)", "truss_loop": "Impossible truss triangles", "truss_shells": "Nested crystal frames", "fractal_dither": "Dithered 3D fractals", "fractal_blocks": "Fractal blocks in color"}
GENERATORS = {"truss_dense": truss_dense, "truss_fractal": truss_fractal, "truss_loop": truss_loop, "truss_shells": truss_shells, "fractal_dither": fractal_dither, "fractal_blocks": fractal_blocks}
