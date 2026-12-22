"""Big isometric scenes with something giant in them and tiny people at work (own designs):
  robot_teardown - a giant robot on its back, opened up and taken apart by a crew
  clown_robot    - the same workshop with a giant clown robot
  alien_lab      - a giant friendly alien on the table of a lab, with a small universe inside
  gadget_tower   - giant retro electronics piled up into a town, with stairs and visitors"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _grad, _out, _page
from .geoart12 import Kit
from .geoart14 import TAU, WHITE, pen
from .geoart16 import _colors
from .geoart5 import _off
from .overprint import SC
from .overprint import _union as _union_any
from .retro3d import seal

C30 = math.cos(math.pi / 6)


def _union(rings):
    """Join rings, whatever way round they run; slivers without an area are left out."""
    R = [r if pc.Orientation(r) else r[::-1] for r in rings if len(r) > 2 and abs(pc.Area(r)) > 1]
    return _union_any(R) if R else []


BALL = 1.2247                                                                 # a ball of radius 1 is a circle of this radius on the page


class Iso:
    """Solids in isometric view, sorted so that nearer ones cover farther ones. x runs to the lower right, y to the lower left, z up."""

    def __init__(self, k, cx, cy, s, ink, lw=0.0016):
        self.k, self.cx, self.cy, self.s, self.ink, self.lw = k, cx, cy, s, ink, lw
        self.items = []
        self.way = 1                                                          # -1: the whole scene mirrored

    def p(self, x, y, z=0.0):
        return self.cx + self.way * (x - y) * C30 * self.s, self.cy + ((x + y) / 2 - z) * self.s

    # -------------------------------------------- order
    def add(self, box, fn):
        """box: (x0, y0, z0, x1, y1, z1) of what fn draws."""
        self.items.append((box, fn))

    def flush(self):
        """Draw everything collected, back to front."""
        it = self.items
        n = len(it)
        e = 1e-4
        behind = [[] for _ in range(n)]
        on_page = []
        for b, _f in it:
            q = [self.p(x, y, z) for x in (b[0], b[3]) for y in (b[1], b[4]) for z in (b[2], b[5])]
            on_page.append((min(u for u, _ in q), max(u for u, _ in q), min(v for _, v in q), max(v for _, v in q)))
        near, live = sorted(range(n), key=lambda i: on_page[i][0]), []        # only parts that share a stretch of the page are compared
        for i in near:
            a, pa = it[i][0], on_page[i]
            live = [j for j in live if on_page[j][1] >= pa[0]]
            for j in live:
                b, pb = it[j][0], on_page[j]
                if pa[2] > pb[3] or pb[2] > pa[3]:
                    continue
                ab = a[3] <= b[0] + e or a[4] <= b[1] + e or a[5] <= b[2] + e      # i lies behind, beside or below j
                ba = b[3] <= a[0] + e or b[4] <= a[1] + e or b[5] <= a[2] + e
                if ab and not ba:
                    behind[j].append(i)
                elif ba and not ab:
                    behind[i].append(j)
            live.append(i)
        for q in behind:
            q.sort()
        done = [0] * n
        order = sorted(range(n), key=lambda i: sum(it[i][0][:2]) + sum(it[i][0][3:5]) + it[i][0][2] * 0.5)

        def visit(i):
            if done[i]:
                return
            done[i] = 1
            for j in behind[i]:
                visit(j)
            it[i][1]()
        import sys
        sys.setrecursionlimit(max(4000, sys.getrecursionlimit()))
        for i in order:
            visit(i)
        self.items = []

    # -------------------------------------------- flat pieces
    def face(self, pts, c, line=True, lw=1.0):
        P = self.k.poly([self.p(*q) for q in pts])
        if line:
            self.k.put(_off(P, self.lw * lw * self.k.U / 2, pc.JT_ROUND), self.ink)
        self.k.put(P, c)

    def line(self, pts, w=1.0, c=None):
        self.k.put(pen(self.k, [self.p(*q) for q in pts], self.lw * w), c or self.ink)

    def tones(self, c):
        """Top, left and right side of a colour."""
        return mix(c, WHITE, 0.3), c, mix(c, self.ink, 0.34)

    # -------------------------------------------- solids (drawn at once)
    def box(self, x, y, z, w, d, h, c, right=None, top=None, line=True):
        t, l, r = self.tones(c)
        self.face([(x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)], l, line)
        self.face([(x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)], right or r, line)
        self.face([(x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)], top or t, line)

    def ring(self, c, r, axis, n=48, r2=None):
        """A circle round the point c, square to an axis."""
        x, y, z = c
        r2 = r2 or r
        out = []
        for i in range(n):
            a, b = r * math.cos(TAU * i / n), r2 * math.sin(TAU * i / n)
            out.append((x, y + a, z + b) if axis == "x" else (x + a, y, z + b) if axis == "y" else (x + a, y + b, z))
        return out

    def disc(self, c, r, axis, col, line=True, lw=1.0):
        self.face(self.ring(c, r, axis), col, line, lw)

    def tube(self, c, r, L, axis, col, cap=None, r2=None, bands=5):
        """A round bar that starts at c and runs L along an axis; r2: radius at the far end (a cone)."""
        r2 = r if r2 is None else r2
        x, y, z = c
        e = (x + L, y, z) if axis == "x" else (x, y + L, z) if axis == "y" else (x, y, z + L)
        n = 60
        A, B = self.ring(c, r, axis, n), self.ring(e, r2, axis, n)
        pa, pb = [self.p(*q) for q in A], [self.p(*q) for q in B]
        k = self.k
        body = _union([k.poly(pa)[0], k.poly(pb)[0]] + [q[0] for q in (k.poly([pa[i], pa[(i + 1) % n], pb[(i + 1) % n], pb[i]]) for i in range(n)) if q])
        k.put(_off(body, self.lw * k.U / 2, pc.JT_ROUND), self.ink)
        k.put(body, col)
        # light from the upper left: the tone goes with the way each strip faces
        run, last = [], None
        strips = []
        for i in range(n):
            a = TAU * (i + 0.5) / n
            u, v = math.cos(a), math.sin(a)
            nx, ny, nz = (0, u, v) if axis == "x" else (u, 0, v) if axis == "y" else (u, v, 0)
            if nx + ny + nz * 1.0 <= 0:
                continue
            f = max(0.0, min(0.999, 0.32 + 0.42 * nz + 0.34 * ny - 0.34 * nx))
            strips.append((int(f * bands), [pa[i], pa[(i + 1) % n], pb[(i + 1) % n], pb[i]]))
        tones = [mix(col, self.ink, 0.42 - 0.42 * q / (bands - 2)) if q < bands - 1 else mix(col, WHITE, 0.45) for q in range(bands)]
        for q in range(bands):
            R = [r_ for t, s in strips if t == q for r_ in k.poly(s)]
            R = _union(R)
            if R:
                P = _clip(_off(R, 0.0002 * k.U), body, AND)
                if P:
                    k.put(P, tones[q])
        del run, last
        self.face(B, cap or mix(col, WHITE, 0.3), lw=0.8)

    def blob(self, pts, col, shade=0.0, line=True):
        """A soft body: balls (x, y, z, r) joined one to the next. Returns its outline."""
        k = self.k
        R = []
        B = [(*self.p(x, y, z), r * BALL * self.s) for x, y, z, r in pts]
        for u, v, r in B:
            R += k.ell(u, v, r)
        for (u, v, r), (u2, v2, r2) in zip(B, B[1:]):
            n = 26
            for i in range(1, n):
                t = i / n
                R += k.ell(u + (u2 - u) * t, v + (v2 - v) * t, r + (r2 - r) * t)
        P = _union(R)
        if line:
            k.put(_off(P, self.lw * k.U * 0.9, pc.JT_ROUND), self.ink)
        k.put(P, mix(col, self.ink, 0.3 + shade))
        m = max(r for *_, r in B)
        sh = lambda a, b, g: _clip(_off([[(int(x + a * m * k.U * SC), int(y + b * m * k.U * SC)) for x, y in q] for q in P], -g * m * k.U), P, AND)
        for a, b, g, t in ((-0.1, -0.12, 0.02, 0.0), (-0.16, -0.22, 0.34, -0.2)):
            Q = sh(a, b, g)
            if Q:
                k.put(Q, mix(col, self.ink, shade) if t == 0 else mix(col, WHITE, 0.22))
        return P

    # -------------------------------------------- the same, sorted by depth
    def abox(self, x, y, z, w, d, h, c, **kw):
        self.add((x, y, z, x + w, y + d, z + h), lambda: self.box(x, y, z, w, d, h, c, **kw))

    def atube(self, c, r, L, axis, col, **kw):
        x, y, z = c
        m = max(r, kw.get("r2") or 0)
        b = (x, y - m, z - m, x + L, y + m, z + m) if axis == "x" else (x - m, y, z - m, x + m, y + L, z + m) if axis == "y" else (x - m, y - m, z, x + m, y + m, z + L)
        self.add(b, lambda: self.tube(c, r, L, axis, col, **kw))


# ---------------------------------------------------------------- small helpers of the scenes
def _worker(I, rng, x, y, z, h, look, pose=None):
    """A tiny person, h units tall. look: (coat colours, trousers, helmet or None, skin)."""
    coats, pants, hat, skins = look
    k, ink = I.k, I.ink
    pose = pose or rng.choice(["stand", "point", "up", "carry", "board", "walk"])
    w = rng.choice([1, -1])
    coat, skin = rng.choice(coats), rng.choice(skins)
    box = None
    if pose == "carry":
        box = rng.choice(coats)
    up = pose in ("point", "up")

    def draw():
        u0, v0 = I.p(x, y, z)
        H = h * I.s * 1.05
        P = lambda pts: k.poly([(u0 + w * a * H, v0 - b * H) for a, b in pts])
        L = lambda pts, t: pen(k, [(u0 + w * a * H, v0 - b * H) for a, b in pts], t * H)
        o = I.lw * 0.8 * k.U
        k.put(k.ell(u0, v0, 0.2 * H, 0.09 * H), mix(I.floor, ink, 0.35))
        step = 0.08 if pose == "walk" else 0.02
        legs = _union(L([(-0.05, 0.45), (-0.05 - step, 0.04)], 0.1) + L([(0.05, 0.45), (0.06 + step, 0.04)], 0.1))
        body = _union(P([(-0.13, 0.4), (0.13, 0.4), (0.15, 0.76), (0.07, 0.82), (-0.07, 0.82), (-0.15, 0.76)]))
        arm = {"stand": [(-0.14, 0.74), (-0.18, 0.44)], "walk": [(-0.13, 0.74), (-0.22, 0.5)], "point": [(0.1, 0.72), (0.42, 0.8)], "up": [(0.12, 0.74), (0.24, 1.08)], "carry": [(0.08, 0.7), (0.3, 0.6)], "board": [(0.1, 0.7), (0.24, 0.62)]}[pose]
        arm2 = {"stand": [(0.14, 0.74), (0.18, 0.44)], "up": [(-0.12, 0.74), (-0.24, 1.05)]}.get(pose, [(-0.13, 0.74), (-0.2, 0.46)] if pose != "walk" else [(0.13, 0.74), (0.2, 0.5)])
        parts = [(L(arm2, 0.085), mix(coat, ink, 0.2)), (legs, pants), (body, coat)]
        if box:
            parts.append((P([(0.16, 0.46), (0.52, 0.46), (0.52, 0.74), (0.16, 0.74)]), box))
        parts.append((L(arm, 0.085), mix(coat, WHITE, 0.12)))
        a = arm[-1]
        parts.append((P([(a[0] + 0.045 * math.cos(t), a[1] + 0.045 * math.sin(t)) for t in (TAU * i / 14 for i in range(14))]), skin))
        if pose == "board":
            parts.append((P([(0.2, 0.52), (0.4, 0.58), (0.4, 0.78), (0.2, 0.72)]), "#FFFFFF"))
        parts.append((P([(0.1 * math.cos(t), 0.94 + 0.12 * math.sin(t)) for t in (TAU * i / 20 for i in range(20))]), skin))
        cap = hat or rng2
        parts.append((P([(0.125 * math.cos(t), 0.97 + 0.125 * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))] + ([(-0.18, 0.955), (0.18, 0.955)] if hat else [(-0.12, 0.9)])), cap))
        for S, _c in parts:
            k.put(_off(S, o, pc.JT_ROUND), ink)
        for S, c in parts:
            k.put(S, c)
        if up and hat and pose == "up":                                       # a spanner
            k.put(L([(0.2, 1.06), (0.36, 1.2)], 0.05), mix(I.floor, ink, 0.6))
    rng2 = rng.choice(["#2B1A12", "#6B3A1E", "#E0B060", ink])
    I.add((x - 0.16, y - 0.16, z, x + 0.16, y + 0.16, z + h * 1.1), draw)


def _ladder(I, x, y, z, h, c, face="y"):
    """Leaning on a side that faces y (lower left) or x (lower right)."""
    def draw():
        a = 0.17
        f = (lambda q, t, s=0.35: (x + q, y + s * h * (1 - t) * 0.6, z + h * t)) if face == "y" else (lambda q, t, s=0.35: (x + s * h * (1 - t) * 0.6, y + q, z + h * t))
        for w, col in ((3.6, None), (2.0, c)):
            for q in (-a, a):
                I.line([f(q, 0), f(q, 1.06)], w, col)
            n = max(3, int(h / 0.2))
            for j in range(1, n + 1):
                I.line([f(-a, j / (n + 0.6)), f(a, j / (n + 0.6))], w * 0.8, col)
    I.add((x - 0.2, y + 0.001, z, x + 0.2, y + 0.24 * h, z + h) if face == "y" else (x + 0.001, y - 0.2, z, x + 0.24 * h, y + 0.2, z + h), draw)


def _gear(I, x, y, z, r, h, c, n=None):
    """A gear lying flat."""
    n = n or max(8, int(r * 26))
    T = []
    for i in range(n * 4):
        q = r if i % 4 in (0, 1) else r * 0.82
        a = TAU * (i + 0.5) / (n * 4)
        T.append((x + q * math.cos(a), y + q * math.sin(a)))
    k = I.k
    side = _union([r_ for i in range(len(T)) for r_ in k.poly([I.p(*T[i], z), I.p(*T[(i + 1) % len(T)], z), I.p(*T[(i + 1) % len(T)], z + h), I.p(*T[i], z + h)])] + k.poly([I.p(*t, z) for t in T]))
    k.put(_off(side, I.lw * k.U / 2, pc.JT_ROUND), I.ink)
    k.put(side, mix(c, I.ink, 0.35))
    I.face([(*t, z + h) for t in T], mix(c, WHITE, 0.2), lw=0.8)
    I.disc((x, y, z + h), r * 0.5, "z", c, lw=0.7)
    I.disc((x, y, z + h), r * 0.2, "z", I.ink, False)


def _crate(I, rng, x, y, z, s, cols):
    c = rng.choice(cols)

    def draw():
        I.box(x, y, z, s, s, s * 0.8, c)
        q = s * 0.8
        for a, b in ((0.08, 0.92),):
            I.line([(x + s * a, y + s, z + q * a), (x + s * b, y + s, z + q * a), (x + s * b, y + s, z + q * b), (x + s * a, y + s, z + q * b), (x + s * a, y + s, z + q * a)], 0.8)
            I.line([(x + s * a, y + s, z + q * a), (x + s * b, y + s, z + q * b)], 0.8)
        I.line([(x + s * 0.42, y, z + q), (x + s * 0.42, y + s, z + q)], 0.8)
        I.line([(x + s * 0.58, y, z + q), (x + s * 0.58, y + s, z + q)], 0.8)
    I.add((x, y, z, x + s, y + s, z + s * 0.8), draw)


def _cone(I, x, y, z, c):
    def draw():
        I.box(x - 0.1, y - 0.1, z, 0.2, 0.2, 0.03, c)
        I.tube((x, y, z + 0.03), 0.075, 0.24, "z", c, r2=0.018)
        I.tube((x, y, z + 0.11), 0.054, 0.05, "z", "#FFFFFF", r2=0.044)
    I.add((x - 0.1, y - 0.1, z, x + 0.1, y + 0.1, z + 0.3), draw)


def _lamp(I, x, y, z, h, c, glow, to=(1, 0)):
    def draw():
        for a, b in ((-0.18, 0), (0.12, 0.16), (0.12, -0.16)):
            I.line([(x, y, z + 0.3), (x + a, y + b, z)], 2.4)
        I.line([(x, y, z + 0.25), (x, y, z + h)], 2.4)
        I.box(x - 0.07, y - 0.17, z + h, 0.14, 0.34, 0.26, c, right=glow)
    I.add((x - 0.18, y - 0.18, z, x + 0.18, y + 0.18, z + h + 0.26), draw)


def _cable(I, pts, c, w=3.4):
    """A loose cable through points on the floor."""
    from .geoart14 import smooth
    P = smooth([I.p(*q) for q in pts], False, 14)
    I.k.put(pen(I.k, P, I.lw * (w + 1.8)), I.ink)
    I.k.put(pen(I.k, P, I.lw * w), c)


def _crane(I, x, y, h, reach, c, hang, dark):
    """A gantry post with an arm along y that holds something at (x, y + reach)."""
    I.abox(x - 0.32, y - 0.32, 0, 0.64, 0.64, 0.22, dark)

    def post():
        I.box(x - 0.13, y - 0.13, 0.22, 0.26, 0.26, h, c)
        n = int(h / 0.32)
        for j in range(n):
            a, b = 0.22 + h * j / n, 0.22 + h * (j + 1) / n
            I.line([(x - 0.13, y + 0.13, a), (x + 0.13, y + 0.13, b)], 0.9)
            I.line([(x + 0.13, y + 0.13, a), (x + 0.13, y - 0.13, b)], 0.9)
    I.add((x - 0.13, y - 0.13, 0.22, x + 0.13, y + 0.13, h + 0.22), post)

    def arm():
        I.box(x - 0.13, y - 0.9, h + 0.22, 0.26, reach + 1.2, 0.26, c)
        for j in range(int((reach + 1.2) / 0.3)):
            q = y - 0.9 + j * 0.3
            I.line([(x + 0.13, q, h + 0.22), (x + 0.13, q + 0.3, h + 0.48)], 0.9)
        I.box(x - 0.2, y - 1.1, h + 0.05, 0.4, 0.45, 0.42, dark)
        I.line([(x, y + reach, h + 0.22), (x, y + reach, hang)], 1.8)
        I.box(x - 0.1, y + reach - 0.1, h + 0.1, 0.2, 0.2, 0.14, dark)
    I.add((x - 0.2, y - 1.1, h + 0.05, x + 0.2, y + reach + 0.3, h + 0.5), arm)


def _stage(rng, W, H, bg, floor, ink, w, d, up, low=0.5, fill=0.94):
    """Page, kit and an isometric frame in which a floor of w by d with things up to `up` fits."""
    doc = Doc(W, H, bg)
    doc.layer("Scene")
    m = min(W, H)
    k = Kit(doc, "Scene", ink)
    k.frame(0, 0, m, _page(W, H))
    X, Y = W / m, H / m
    s = min(X * fill / ((w + d) * C30), Y * fill / ((w + d) / 2 + up + low))
    way = rng.choice([1, -1])
    I = Iso(k, X / 2 - way * (w - d) * C30 * s / 2, Y / 2 - ((w + d) / 2 + low - up) * s / 2, s, ink)
    I.way = way
    I.floor = floor
    return doc, k, I, X, Y


def _grid_floor(I, w, d, c, line, step=1.0, slab=0.32):
    I.box(0, 0, -slab, w, d, slab, c, top=c)
    for i in range(1, int(w / step)):
        I.line([(i * step, 0, 0), (i * step, d, 0)], 0.8, line)
    for j in range(1, int(d / step)):
        I.line([(0, j * step, 0), (w, j * step, 0)], 0.8, line)


def _backdrop(rng, k, X, Y, bg, ink, cols):
    """Something quiet behind the scene: rays, dots, big rings or a plain colour."""
    kind = rng.choice(["rays", "grid", "rings", "dots", "plain"])
    c = mix(bg, WHITE if luminance(bg) < 0.5 else ink, 0.07)
    if kind == "rays":
        for i in range(18):
            a, b = TAU * i / 18, TAU * (i + 0.5) / 18
            k.put(k.poly([(X / 2, Y / 2), (X / 2 + 3 * math.cos(a), Y / 2 + 3 * math.sin(a)), (X / 2 + 3 * math.cos(b), Y / 2 + 3 * math.sin(b))]), c)
    elif kind == "grid":
        for i in range(-20, 40):
            for q in (1, -1):
                k.put(pen(k, [(i * 0.1, -0.2), (i * 0.1 + q * 4, -0.2 + 4 * math.tan(math.pi / 6))], 0.0016), c)
    elif kind == "rings":
        for i in range(9, 0, -1):
            k.put(k.ell(X / 2, Y / 2, 0.13 * i), c if i % 2 else bg)
    elif kind == "dots":
        for i in range(int(X / 0.05) + 1):
            for j in range(int(Y / 0.05) + 1):
                k.put(k.ell(i * 0.05 + (0.025 if j % 2 else 0), j * 0.05, 0.006), c)


#        page, floor, line, robot, second, accent, glow, coats, trousers
SHOP = [("#F4B942", "#2C3E6B", "#152042", "#E8E4D8", "#E4572E", "#17BEBB", "#FFF07A", ["#FF6B4A", "#FFD23F", "#F4F1E8"], "#1D2B4F"), ("#1F7A8C", "#F2E9DC", "#0D2C3A", "#F07A3E", "#FFD166", "#D8385E", "#9BF6E3", ["#FFD166", "#FFFFFF", "#D8385E"], "#22485A"),
        ("#E7DFF6", "#6C5CE7", "#231B5E", "#7CE0D3", "#FF7AA8", "#FFC145", "#FFF7B0", ["#FFC145", "#FF7AA8", "#FFFFFF"], "#2E2578"), ("#22223B", "#4A4E8C", "#0F1024", "#F25F5C", "#FFE066", "#50C9CE", "#FFFBD1", ["#FFE066", "#50C9CE", "#F4F4FA"], "#1B1C3A"),
        ("#F28C8C", "#F7EFE3", "#3B1730", "#4D7EA8", "#F6C445", "#E4456B", "#FFF3A6", ["#F6C445", "#FFFFFF", "#7FC8A9"], "#4A2545"), ("#BFE3D0", "#E9C46A", "#1B3A34", "#E76F51", "#2A9D8F", "#F4F1DE", "#FFF6BF", ["#F4F1DE", "#2A9D8F", "#E76F51"], "#264653")]
SKINS = ["#FFD9BF", "#F2B58E", "#C98454", "#8A5335", "#5C3524"]


def robot_teardown(rng, W, H, pal=None, clown=False):
    bg, floor, ink, body, two, acc, glow, coats, pants = _colors(rng, SHOP)
    w, d = 13.0, 9.0
    doc, k, I, X, Y = _stage(rng, W, H, bg, floor, ink, w, d, 2.6)
    _backdrop(rng, k, X, Y, bg, ink, [body, two, acc])
    k.put(k.poly([I.p(-0.5, -0.5, -0.9), I.p(w + 0.6, -0.5, -0.9), I.p(w + 0.6, d + 0.6, -0.9), I.p(-0.5, d + 0.6, -0.9)]), mix(bg, ink, 0.22))
    _grid_floor(I, w, d, floor, mix(floor, ink, 0.16))
    # a marked square round the robot
    a, b = 0.5, 0.42
    hz = [(a, a), (w - a, a), (w - a, d - a), (a, d - a)]
    for (x0, y0), (x1, y1) in zip(hz, hz[1:] + hz[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = int(L / 0.44)
        for q in range(0, n, 2):
            s, t = q / n, (q + 1) / n
            I.line([(x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, 0), (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0)], 4.5, two)
    del b
    steel = mix("#B9C2CF", body, 0.12)
    dark = mix(ink, steel, 0.28)
    white = "#FFFFFF"
    look = (coats, pants, two if not clown else acc, SKINS)
    sh = lambda x, y, w_, d_: k.put(k.poly([I.p(x, y), I.p(x + w_, y), I.p(x + w_, y + d_), I.p(x, y + d_)]), mix(floor, ink, 0.3))
    for q in ((1.3, 2.9, 2.6, 3.4), (4.1, 2.5, 3.8, 4.1), (4.2, 1.0, 3.9, 1.1), (4.2, 7.0, 4.3, 1.2), (8.1, 2.8, 4.2, 1.5), (8.4, 4.9, 4.1, 1.5)):
        sh(*q)
    # cables on the floor, from the robot to the machines
    for q, c in enumerate((acc, two, body)):
        _cable(I, [(3.9 + q * 0.7, 6.4, 0), (3.4 + q * 0.5, 7.2, 0), (2.4 + q * 0.4, 7.4 + q * 0.2, 0), (1.7, 8.0 - q * 0.16, 0)], c)
    _cable(I, [(8.0, 2.6, 0), (8.6, 1.9, 0), (10.4, 1.6, 0), (11.2, 1.0, 0)], acc)
    joint = lambda c, r, L, axis: I.atube(c, r, L, axis, dark)

    # ---------------- head, face up
    hx, hy, hw, hd, hh = 1.4, 3.1, 2.2, 2.7, 1.5
    face_kind = rng.choice(["round", "visor", "round"])
    if clown:
        for y0 in (hy - 0.18, hy + hd + 0.18):                                # hair at both sides
            hair = rng.choice([acc, two])
            pts = [(hx + 0.5 + 0.42 * q, y0 + (0.12 if q % 2 else -0.08) * (1 if y0 > hy else -1), 0.75 + 0.2 * (q % 2), 0.42) for q in range(4)]
            I.add((hx, y0 - 0.55 if y0 < hy else y0 - 0.17, 0, hx + hw, y0 + 0.17 if y0 < hy else y0 + 0.55, 1.6), lambda pts=pts, hair=hair: [I.blob([q], hair) for q in pts])

    def head():
        hc = "#FFF6EA" if clown else body
        I.box(hx, hy, 0, hw, hd, hh, hc)
        z = hh
        I.face([(hx + 0.16, hy + 0.16, z), (hx + hw - 0.16, hy + 0.16, z), (hx + hw - 0.16, hy + hd - 0.16, z), (hx + 0.16, hy + hd - 0.16, z)], mix(hc, WHITE, 0.5) if not clown else "#FFFFFF", lw=0.7)
        ey = (hy + hd * 0.29, hy + hd * 0.71)
        if clown:
            for y in ey:
                I.face([(hx + 0.42, y, z), (hx + 0.86, y - 0.34, z), (hx + 1.3, y, z), (hx + 0.86, y + 0.34, z)], acc, False)
                I.disc((hx + 0.86, y, z), 0.24, "z", white)
                I.disc((hx + 0.9, y + 0.03, z), 0.13, "z", ink, False)
                I.disc((hx + 0.85, y + 0.08, z), 0.045, "z", white, False)
            for y in (hy + 0.36, hy + hd - 0.36):
                I.disc((hx + 1.46, y, z), 0.17, "z", mix(two, WHITE, 0.25), False)
            m = [(hx + 1.5 + 0.34 * math.sin(math.pi * t), hy + hd / 2 - 0.72 + 1.44 * t, z) for t in (i / 24 for i in range(25))]
            I.face(m + [(hx + 1.52 + 0.1 * math.sin(math.pi * t), hy + hd / 2 - 0.72 + 1.44 * t, z) for t in (1 - i / 24 for i in range(25))], "#E8263C")
            I.blob([(hx + 1.24, hy + hd / 2, z + 0.24, 0.27)], "#F0263C")
        else:
            if face_kind == "round":
                for y in ey:
                    I.tube((hx + 0.72, y, z), 0.4, 0.12, "z", dark, cap=dark)
                    I.disc((hx + 0.72, y, z + 0.12), 0.3, "z", glow, lw=0.8)
                    I.disc((hx + 0.72, y, z + 0.12), 0.13, "z", ink, False)
            else:
                I.box(hx + 0.42, hy + 0.34, z, 0.62, hd - 0.68, 0.12, dark)
                for y in ey:
                    I.disc((hx + 0.73, y, z + 0.12), 0.2, "z", glow, False)
            I.face([(hx + 1.35, hy + 0.55, z), (hx + 1.8, hy + 0.55, z), (hx + 1.8, hy + hd - 0.55, z), (hx + 1.35, hy + hd - 0.55, z)], dark, lw=0.8)
            for i in range(7):
                y = hy + 0.72 + i * (hd - 1.44) / 6
                I.line([(hx + 1.4, y, z), (hx + 1.75, y, z)], 2.0, white)
        for z0 in (0.3, 0.55, 0.8):                                           # vents on the side
            I.line([(hx + 0.5, hy + hd, z0), (hx + 1.3, hy + hd, z0)], 2.2)
        for y in (hy + 0.3, hy + hd - 0.3):
            for q in (0.25, hh - 0.25):
                I.disc((hx + hw, y, q), 0.06, "x", ink, False)
    I.add((hx, hy, 0, hx + hw, hy + hd, hh + 0.4), head)
    if clown:
        def hat():
            I.tube((hx - 0.02, hy + hd / 2, 0.8), 0.72, -1.25, "x", two, r2=0.06) if False else None
            c0 = (hx, hy + hd / 2, 0.8)
            tip = (hx - 1.25, hy + hd / 2, 0.8)
            R = [I.p(*q) for q in I.ring(c0, 0.7, "x")]
            P = _union([r for i in range(48) for r in k.poly([R[i], R[(i + 1) % 48], I.p(*tip)])])
            k.put(_off(P, I.lw * k.U, pc.JT_ROUND), ink)
            k.put(P, two)
            for q in (0.25, 0.55, 0.82):
                e = [I.p(hx - 1.25 * q, hy + hd / 2 + 0.7 * (1 - q) * math.cos(t), 0.8 + 0.7 * (1 - q) * math.sin(t)) for t in (TAU * i / 40 for i in range(40))]
                S = _clip(pen(k, e, 0.007, True), P, AND)
                if S:
                    k.put(S, white)
            I.blob([(tip[0] - 0.05, tip[1], tip[2], 0.2)], acc)
        I.add((hx - 1.5, hy + 0.6, 0.1, hx, hy + hd - 0.6, 1.5), hat)
    else:
        def ear(y0, s):
            I.tube((hx + 0.9, y0 if s > 0 else y0 - 0.22, 0.8), 0.42, 0.22, "y", two)
        I.add((hx + 0.4, hy - 0.22, 0.3, hx + 1.4, hy, 1.3), lambda: ear(hy, -1))
        I.add((hx + 0.4, hy + hd, 0.3, hx + 1.4, hy + hd + 0.22, 1.3), lambda: ear(hy + hd, 1))
        for q in range(2):
            I.atube((hx - 0.5, hy + 0.9 + q * 0.9, 0.9), 0.05, 0.5, "x", steel)
            I.add((hx - 0.7, hy + 0.8 + q * 0.9, 0.8, hx - 0.5, hy + 1.0 + q * 0.9, 1.0), lambda q=q: I.blob([(hx - 0.58, hy + 0.9 + q * 0.9, 0.9, 0.12)], acc))
    for q in range(3):                                                        # neck
        joint((hx + hw + 0.06 + q * 0.2, hy + hd / 2, 0.75), 0.46 - 0.05 * (q % 2), 0.16, "x")

    # ---------------- body: a box without its lid, machinery inside
    tx, ty, tw, td, th = 4.3, 2.7, 3.6, 3.5, 1.7
    t = 0.18
    top, left, right = I.tones(body)

    def tub():
        deep = 1.05
        I.box(tx, ty, 0, tw, td, th, body)
        z = th
        x0, x1, y0, y1 = tx + t, tx + tw - t, ty + t, ty + td - t
        hole = k.poly([I.p(x0, y0, z), I.p(x1, y0, z), I.p(x1, y1, z), I.p(x0, y1, z)])
        k.put(_off(hole, I.lw * k.U / 2), ink)
        keep, k.clip = k.clip, hole
        b = z - deep
        I.face([(x0, y0, b), (x1, y0, b), (x1, y1, b), (x0, y1, b)], mix(dark, ink, 0.3))
        I.face([(x0, y0, b), (x1, y0, b), (x1, y0, z), (x0, y0, z)], mix(body, ink, 0.5))
        I.face([(x0, y0, b), (x0, y1, b), (x0, y1, z), (x0, y0, z)], mix(body, ink, 0.34))
        for i in range(6):                                                    # pipes along the walls
            q = b + 0.14 + i * 0.16
            I.line([(x0 + 0.02, y0, q), (x0 + 0.02, y1, q)], 2.4, (acc, steel, two)[i % 3])
            I.line([(x0, y0 + 0.02, q), (x1, y0 + 0.02, q)], 2.4, (steel, acc, two)[i % 3])
        J = Iso(k, I.cx, I.cy, I.s, ink, I.lw)
        J.floor, J.way = dark, I.way
        xs, ys = x0 + 0.7, y0 + 0.75
        g = [two, steel, acc, body]
        J.add((xs - 0.6, ys - 0.6, b, xs + 0.6, ys + 0.6, b + 0.3), lambda: _gear(J, xs, ys, b + 0.1, 0.58, 0.2, g[0]))
        J.add((xs + 0.55, ys - 0.35, b, xs + 1.35, ys + 0.45, b + 0.5), lambda: _gear(J, xs + 0.98, ys + 0.12, b + 0.26, 0.4, 0.2, g[1]))
        J.add((x0 + 0.1, y0 + 1.6, b, x0 + 0.9, y0 + 2.5, b + 0.5), lambda: _gear(J, x0 + 0.52, y0 + 2.05, b + 0.2, 0.42, 0.2, g[2]))
        cx, cy = x0 + 1.75, y0 + 1.95                                         # the heart
        J.atube((cx, cy, b), 0.62, 0.3, "z", steel)
        J.add((cx - 0.5, cy - 0.5, b + 0.3, cx + 0.5, cy + 0.5, b + 1.0), lambda: (J.blob([(cx, cy, b + 0.62, 0.42)], glow), J.disc((cx, cy, b + 0.3), 0.55, "z", mix(steel, ink, 0.1)) if False else None))
        for i in range(3):
            J.atube((x1 - 0.32, y0 + 0.45 + i * 0.52, b), 0.2, 0.62, "z", (acc, two, steel)[i], cap=glow)
        for i in range(2):
            J.abox(x1 - 0.95, y1 - 0.95 + i * 0.42, b, 0.7, 0.3, 0.3 + 0.18 * i, (two, body)[i])
        J.atube((x0 + 0.2, y1 - 0.3, b + 0.2), 0.13, 1.7, "x", acc)
        J.flush()
        for i in range(4):
            q = [(cx, cy, b + 0.5), (cx + 0.4 - 0.5 * i, cy - 0.7, b + 0.75), (x0 + 0.5 + 0.8 * i, y0 + 0.2, b + 0.8)]
            _cable(I, q, (two, acc, glow, body)[i], 2.2)
        k.clip = keep
        for q in range(5):                                                    # screws in the rim
            for y in (ty + t / 2, ty + td - t / 2):
                I.disc((tx + 0.3 + q * (tw - 0.6) / 4, y, th), 0.045, "z", ink, False)
        I.face([(tx + 0.5, ty + td, 0.45), (tx + 1.7, ty + td, 0.45), (tx + 1.7, ty + td, 1.2), (tx + 0.5, ty + td, 1.2)], dark)
        for q in range(4):
            I.box(tx + 0.62 + q * 0.27, ty + td + 0.001, 0.55, 0.15, 0.002, 0.15 + 0.12 * ((q * 2) % 4), glow, line=False)
        for q in range(3):
            I.disc((tx + 2.2 + q * 0.42, ty + td, 0.85), 0.14, "y", (two, acc, glow)[q])
        for q in range(4):
            I.line([(tx + tw, ty + 0.5, 0.4 + q * 0.26), (tx + tw, ty + td - 0.5, 0.4 + q * 0.26)], 2.4)
    I.add((tx, ty, 0, tx + tw, ty + td, th), tub)

    # its lid, on the crane
    lz = 3.55 if not clown else 3.9
    cr = 5.9 if not clown else 7.0

    def lid():
        x0, y0 = cr - 1.15, 3.2
        for q in ((x0 + 0.15, y0 + 0.15), (x0 + 2.35, y0 + 0.15), (x0 + 2.35, y0 + 2.35), (x0 + 0.15, y0 + 2.35)):
            I.line([(*q, lz + 0.2), (cr, 4.45, lz + 0.85)], 1.5)
        I.box(x0, y0, lz, 2.5, 2.5, 0.2, body)
        z = lz + 0.2
        I.face([(x0 + 0.2, y0 + 0.2, z), (x0 + 2.3, y0 + 0.2, z), (x0 + 2.3, y0 + 2.3, z), (x0 + 0.2, y0 + 2.3, z)], mix(body, WHITE, 0.45), lw=0.7)
        if clown:
            for q in range(3):
                I.disc((x0 + 0.55 + q * 0.7, y0 + 1.25, z), 0.25, "z", (two, acc, "#E8263C")[q])
        else:
            I.disc((x0 + 1.25, y0 + 1.25, z), 0.62, "z", two)
            I.face([(x0 + 1.4, y0 + 0.85, z), (x0 + 0.95, y0 + 1.35, z), (x0 + 1.25, y0 + 1.35, z), (x0 + 1.1, y0 + 1.7, z), (x0 + 1.6, y0 + 1.15, z), (x0 + 1.3, y0 + 1.15, z)], white, False)
        for q in ((x0 + 0.15, y0 + 2.35), (x0 + 2.35, y0 + 2.35), (x0 + 2.35, y0 + 0.15)):
            I.line([(*q, z), (cr, 4.45, lz + 0.85)], 1.5)
    I.add((cr - 1.15, 3.2, lz, cr + 1.35, 5.7, lz + 0.85), lid)
    _crane(I, cr, 0.9, lz + 1.05, 3.55, two, lz + 0.85, dark)

    # ---------------- arms: one still on, one taken apart
    joint((tx + 0.2, ty - 0.42, 0.85), 0.4, 0.42, "y")
    ay = 1.6
    I.atube((tx + 0.1, ay, 0.62), 0.5, 1.5, "x", body)
    joint((tx + 1.6, ay, 0.62), 0.32, 0.3, "x")
    I.atube((tx + 1.9, ay, 0.62), 0.46, 1.3, "x", two)
    joint((tx + 3.2, ay, 0.62), 0.28, 0.16, "x")
    for q in range(3):
        I.abox(tx + 3.36, ay - 0.42 + q * 0.3, 0.4, 0.62, 0.22, 0.24, steel)
    by = 7.55
    I.atube((4.4, by, 0.6), 0.5, 1.25, "x", body, cap=dark)
    I.atube((6.3, by, 0.6), 0.32, 0.3, "x", steel, cap=dark)
    I.atube((7.0, by, 0.6), 0.46, 1.0, "x", two, cap=dark)
    for q in range(3):
        I.abox(8.35 + 0.05 * q, by - 0.45 + q * 0.33, 0.0, 0.66, 0.22, 0.24, steel)

    def wires():
        for q in range(4):
            c = (acc, two, glow, "#E8263C")[q]
            _cable(I, [(5.65, by - 0.2 + q * 0.12, 0.5 + 0.08 * q), (5.95, by - 0.3 + q * 0.2, 0.75 - 0.1 * q), (6.28, by - 0.12 + q * 0.08, 0.55 + 0.05 * q)], c, 1.8)
    I.add((5.66, by - 0.3, 0.3, 6.29, by + 0.3, 0.9), wires)

    # ---------------- legs
    for q, y in enumerate((3.55, 5.4)):
        gap = 0.0 if q == 0 else 0.35
        joint((tx + tw, y, 0.72), 0.36, 0.3 + gap, "x")
        x = tx + tw + 0.3 + gap
        I.atube((x, y, 0.72), 0.58, 1.3, "x", body)
        joint((x + 1.3, y, 0.72), 0.38, 0.26, "x")
        I.abox(x + 1.56, y - 0.56, 0.12, 1.35, 1.12, 1.15, two)
        if q == 0:
            joint((x + 2.91, y, 0.6), 0.32, 0.12, "x")
            I.abox(x + 3.03, y - 0.66, 0, 0.6, 1.32, 1.95, body)
        else:                                                                 # this foot is off: a wheel or spring shows
            I.atube((x + 2.91, y, 0.68), 0.3, 0.1, "x", glow, cap=glow)

    # ---------------- the crew and its things
    person = lambda x, y, z=0.0, pose=None: _worker(I, rng, x, y, z, 0.78, look, pose)
    _ladder(I, tx + 2.8, ty + td, 0, th, acc)
    person(tx + 2.9, ty + td - 0.1, th, "point")
    person(tx + 0.5, ty + 0.1, th, "up")
    _ladder(I, hx + 1.7, hy + hd + (0.24 if not clown else 0.75), 0, hh, two if not clown else acc) if not clown else None
    person(hx + 1.95, hy + 0.35, hh, "board")
    person(8.9, 3.5, 1.3, "up")
    person(tx + 1.0, ay, 1.12, "stand")
    for x, y, p in ((1.0, 1.5, "board"), (2.6, 1.3, "carry"), (3.4, 7.0, "walk"), (9.6, 7.7, "point"), (10.6, 7.2, "stand"), (12.2, 5.6, "up"), (6.0, 6.75, "up"), (11.9, 1.9, "carry"), (10.0, 2.0, "walk"), (2.3, 8.3, "stand"), (12.4, 8.2, "board")):
        person(x + rng.uniform(-0.12, 0.12), y + rng.uniform(-0.1, 0.1), 0, p)
    # control desk
    I.abox(0.8, 7.6, 0, 1.0, 0.8, 0.7, dark)

    def screens():
        I.box(0.85, 7.7, 0.7, 0.9, 0.16, 0.6, steel)
        I.face([(0.92, 7.86, 0.76), (1.68, 7.86, 0.76), (1.68, 7.86, 1.24), (0.92, 7.86, 1.24)], acc, lw=0.7)
        I.line([(0.98, 7.86, 0.9), (1.15, 7.86, 1.1), (1.3, 7.86, 0.95), (1.45, 7.86, 1.15), (1.62, 7.86, 1.0)], 1.8, white)
    I.add((0.85, 7.7, 0.7, 1.75, 7.86, 1.3), screens)
    for x, y, s in ((10.9, 0.7, 0.8), (11.8, 0.8, 0.6), (11.0, 1.55, 0.5), (0.7, 0.8, 0.6), (0.9, 5.9 if clown else 6.6, 0.5)):
        _crate(I, rng, x, y, 0, s, [two, acc, "#D9A066"])
    _crate(I, rng, 11.0, 0.8, 0.64, 0.5, [acc, body])
    for x, y in ((3.4, 8.55), (5.2, 8.6), (8.9, 8.5), (12.55, 3.4), (12.5, 6.9), (1.0, 2.4)):
        _cone(I, x, y, 0, "#FF7A2F" if luminance(floor) < 0.35 or floor != "#E9C46A" else "#E4452F")
    _lamp(I, 0.7, 3.8, 0, 2.2, two, glow)
    _lamp(I, 9.9, 0.8, 0, 2.2, acc, glow)
    for i, (x, y, r) in enumerate(((10.9, 8.2, 0.34), (11.6, 7.7, 0.24), (6.9, 8.5, 0.2))):
        I.add((x - r, y - r, 0, x + r, y + r, 0.14), lambda x=x, y=y, r=r, i=i: _gear(I, x, y, 0, r, 0.13, (steel, two, acc)[i]))
    I.flush()
    seal(doc, W, H)
    if clown:
        title = "Giant Clown Robot Being Repaired By Tiny Workers, Isometric Circus Workshop With Open Machine Body, Gears, Crane And Cables, Surreal Detailed Illustration"
        return doc, _out("clown_robot", "Giant Clown Robot", title, ["Giant Clown Robot Repair", "Circus Machine Workshop", "Isometric Clown Scene"], "A crew of tiny workers has opened up a giant clown robot; gears, tubes and wires show inside.",
                         ["clown", "robot", "circus", "isometric", "workshop", "repair", "machine", "gears", "tiny people", "surreal", "carnival"], [body, two, acc, floor], bg)
    title = "Giant Robot Taken Apart By Tiny Engineers, Isometric Workshop With Open Chest, Gears, Crane, Cables And Loose Parts, Technology And Maintenance Concept Illustration"
    return doc, _out("robot_teardown", "Giant Robot Teardown", title, ["Giant Robot Teardown", "Tiny Engineers At Work", "Isometric Robot Workshop"], "A giant robot lies on its back while a crew of tiny engineers opens it up and takes it apart.",
                     ["robot", "teardown", "engineers", "isometric", "workshop", "repair", "maintenance", "technology", "ai", "machine", "gears", "tiny people", "teamwork", "reverse engineering"], [body, two, acc, floor], bg)


def clown_robot(rng, W, H, pal=None):
    return robot_teardown(rng, W, H, pal, True)


#        page, floor, line, alien, spots, table, accent, glow, space
LABS = [("#231942", "#5E548E", "#12092B", "#8BE36B", "#4FB04A", "#D9E3F0", "#FF6FB5", "#D7FFF1", "#2A1B66"), ("#0B6E72", "#E6F1EC", "#072B33", "#B58CF2", "#7D55D6", "#F7D9A8", "#FF7A59", "#FFF5B8", "#1C1450"), ("#F5C6D6", "#7C6BD6", "#2B1748", "#6FDCC6", "#2FA693", "#F6F1FF", "#FFB23E", "#FFFBC9", "#33196B"),
        ("#FFD27A", "#2F5D8C", "#10233F", "#FF8FA8", "#E05278", "#EAF0F6", "#4FD0C5", "#F4FFF0", "#1B1F5E"), ("#102A43", "#2F7A78", "#071827", "#F7D154", "#E89A2C", "#E8EDF2", "#F0567A", "#D9FFF3", "#3A1A66")]


def alien_lab(rng, W, H, pal=None):
    bg, floor, ink, skin, spot, table, acc, glow, space = _colors(rng, LABS)
    w, d = 12.5, 9.0
    doc, k, I, X, Y = _stage(rng, W, H, bg, floor, ink, w, d, 2.4)
    _backdrop(rng, k, X, Y, bg, ink, [skin, acc])
    k.put(k.poly([I.p(-0.5, -0.5, -0.9), I.p(w + 0.6, -0.5, -0.9), I.p(w + 0.6, d + 0.6, -0.9), I.p(-0.5, d + 0.6, -0.9)]), mix(bg, ink, 0.25))
    _grid_floor(I, w, d, floor, mix(floor, WHITE if luminance(floor) < 0.4 else ink, 0.12))
    white, dark = "#FFFFFF", mix(ink, floor, 0.25)
    look = (["#FFFFFF", "#F4F7FB", mix("#FFFFFF", acc, 0.15)], mix(ink, floor, 0.3), None, SKINS)
    sh = lambda x, y, w_, d_, c=None: k.put(k.poly([I.p(x, y), I.p(x + w_, y), I.p(x + w_, y + d_), I.p(x, y + d_)]), c or mix(floor, ink, 0.3))
    tx, ty, tw, td, tz = 1.7, 2.4, 9.0, 4.2, 0.85
    sh(tx + 0.3, ty + 0.3, tw + 0.3, td + 0.3)
    for q, c in enumerate((acc, glow, spot)):
        _cable(I, [(4.0 + q * 0.6, 6.7, 0), (3.6 + q * 0.6, 7.6, 0), (2.2 + q * 0.3, 7.9 + q * 0.14, 0), (1.5, 7.7 + q * 0.1, 0)], c, 2.6)

    def bench():
        I.box(tx + 0.4, ty + 0.4, 0, tw - 0.8, td - 0.8, tz - 0.25, dark)
        I.box(tx, ty, tz - 0.25, tw, td, 0.25, table)
        z = tz
        I.face([(tx + 0.18, ty + 0.18, z), (tx + tw - 0.18, ty + 0.18, z), (tx + tw - 0.18, ty + td - 0.18, z), (tx + 0.18, ty + td - 0.18, z)], mix(table, floor, 0.22), lw=0.7)
        for q in range(12):
            x = tx + 0.3 + q * (tw - 0.6) / 12
            I.face([(x, ty + td, tz - 0.2), (x + 0.35, ty + td, tz - 0.2), (x + 0.5, ty + td, tz - 0.05), (x + 0.15, ty + td, tz - 0.05)], acc, False)
    I.add((tx, ty, 0, tx + tw, ty + td, tz), bench)

    # ---------------- the alien, face up, head at the upper left
    cy = ty + td / 2
    arms = rng.choice([2, 4])
    eyes = rng.choice([1, 2, 2, 3])
    feel = rng.choice([2, 3])
    legs = rng.choice(["feet", "tentacles", "tentacles"])

    def alien():
        z = tz
        B = I.blob
        bx = tx + 4.9                                                         # middle of the belly
        for q in range(arms):                                                 # arms on the far side first
            if q % 2 == 0:
                x = bx - 1.3 + (q // 2) * 1.2
                B([(x, cy - 0.7, z + 0.6, 0.27), (x + 0.3, cy - 1.45, z + 0.36, 0.22), (x + 0.9, cy - 1.75, z + 0.26, 0.2)], skin, 0.06)
                for a in (-0.26, 0.0, 0.26):
                    B([(x + 1.0, cy - 1.75, z + 0.24, 0.12), (x + 1.34, cy - 1.75 + a, z + 0.18, 0.1)], skin, 0.06)
        # head
        hx = tx + 1.75
        for q in range(feel):
            y = cy + (q - (feel - 1) / 2) * 0.95
            B([(hx - 0.6, y * 0.6 + cy * 0.4, z + 1.2, 0.13), (hx - 1.2, y, z + 1.7, 0.08), (hx - 1.35, y, z + 2.2, 0.07)], skin, 0.05)
            B([(hx - 1.36, y, z + 2.35, 0.2)], glow)
        B([(bx - 2.0, cy, z + 0.7, 0.5), (hx + 0.8, cy, z + 0.7, 0.5)], skin, 0.1)
        B([(hx - 0.35, cy, z + 1.0, 1.28), (hx + 0.45, cy, z + 0.95, 1.05)], skin)
        ez = z + 2.05
        pos = {1: [(0.0, 0.0, 0.52)], 2: [(-0.05, -0.55, 0.4), (-0.05, 0.55, 0.4)], 3: [(0.0, -0.72, 0.3), (-0.3, 0.0, 0.36), (0.0, 0.72, 0.3)]}[eyes]
        shut = rng.random() < 0.3
        for u, v, r in pos:
            x, y = hx - 0.15 + u, cy + v
            if shut and eyes > 1 and v > 0.3:
                I.line([(x + 0.1 * math.cos(t), y + r * math.sin(t), ez) for t in (math.pi * (i / 12 - 0.5) for i in range(13))], 4.0)
                continue
            I.disc((x, y, ez), r, "z", white, lw=1.4)
            I.disc((x + 0.06, y + 0.05, ez), r * 0.62, "z", ink, False)
            I.disc((x - 0.02, y + 0.12, ez), r * 0.2, "z", white, False)
        m = [(hx + 0.75 + 0.22 * math.sin(math.pi * t), cy - 0.5 + t, ez - 0.35) for t in (i / 20 for i in range(21))]
        I.line(m, 4.0)
        for v in (-0.85, 0.85):
            I.disc((hx + 0.62, cy + v, ez - 0.4), 0.17, "z", mix(skin, acc, 0.55), False)
        def foot(y):
            B([(bx + 1.0, cy + y * 1.3, z + 0.6, 0.45), (bx + 2.2, cy + y * 1.45, z + 0.42, 0.32), (bx + 3.1, cy + y * 1.5, z + 0.4, 0.3)], skin)
            B([(bx + 3.15, cy + y * 1.5, z + 0.35, 0.33), (bx + 3.25, cy + y * 1.5, z + 0.85, 0.36)], spot)
        if legs == "feet":
            foot(-0.55)
        else:
            for q, y in enumerate((-1.1, -0.45, 0.35, 1.05)):
                P = [(bx + 0.9 + 0.33 * j, cy + y * (0.5 + 0.09 * j) + 0.24 * math.sin(j * 0.95 + q * 1.7), z + 0.5 - 0.032 * j, 0.42 - 0.035 * j) for j in range(9)]
                B(P, skin, 0.05 * (q % 2))
                for j in range(1, 8, 2):
                    I.disc((P[j][0], P[j][1], P[j][2] + P[j][3]), 0.09 * (1 - j * 0.06), "z", spot, False)
        B([(bx - 1.3, cy, z + 0.85, 0.95), (bx, cy, z + 0.95, 1.2), (bx + 0.9, cy, z + 0.8, 1.0)], skin)
        for u, v, r in ((-1.7, 0.6, 0.16), (-1.45, 0.95, 0.11), (1.3, 0.75, 0.15), (1.55, 0.35, 0.1), (-1.6, -0.5, 0.12)):
            I.disc((bx + u, cy + v, z + 1.3), r, "z", spot, False)
        # the open belly: flaps, and a small universe in it
        oz = z + 1.6
        ring = lambda r, dz=0.0, wob=0.05: [(bx + r * 1.15 * math.cos(t) * (1 + wob * math.sin(5 * t)), cy + r * math.sin(t) * (1 + wob * math.sin(5 * t + 1)), oz + dz) for t in (TAU * i / 90 for i in range(90))]
        for q in range(8):
            a, b = TAU * (q + 0.08) / 8, TAU * (q + 0.92) / 8
            f = lambda t, r, dz: (bx + r * 1.15 * math.cos(t), cy + r * math.sin(t), oz + dz)
            I.face([f(a + (b - a) * j / 8, 0.86, 0) for j in range(9)] + [f((a + b) / 2 + (b - a) * 0.3 * (0.5 - j / 6), 1.3, 0.1) for j in range(7)], mix(skin, "#FFFFFF", 0.35) if q % 2 else mix(skin, acc, 0.35))
        H_ = k.poly([I.p(*q) for q in ring(0.92)])
        k.put(_off(H_, I.lw * k.U), ink)
        k.put(H_, space)
        keep, k.clip = k.clip, H_
        u0, v0 = I.p(bx, cy, oz)
        s = I.s
        for q in range(9):
            k.put(k.ell(u0, v0 + 0.1 * s, (1.5 - q * 0.13) * s, (0.9 - q * 0.08) * s), mix(space, acc, 0.05 * (q + 1)))
        for _ in range(46):
            r, a = rng.uniform(0, 1.05), rng.uniform(0, TAU)
            k.put(k.ell(u0 + r * 1.15 * s * math.cos(a), v0 + r * 0.68 * s * math.sin(a), rng.uniform(0.006, 0.02) * s), white)
        for u, v, r, c, ringed in ((-0.52, -0.12, 0.2, "#FFB23E", True), (0.42, 0.2, 0.26, acc, False), (0.12, -0.3, 0.11, glow, False), (-0.12, 0.3, 0.13, "#6FD3FF", False), (0.78, -0.1, 0.1, skin, False)):
            if ringed:
                E = k.ell(u0 + u * s, v0 + v * s, r * 1.8 * s, r * 0.5 * s, rot=-0.4)
                E = _clip(E, k.ell(u0 + u * s, v0 + v * s, r * 1.45 * s, r * 0.34 * s, rot=-0.4), SUB)
                k.put(E, glow)
            O = k.ell(u0 + u * s, v0 + v * s, r * s)
            k.put(_off(O, I.lw * k.U * 0.5), ink)
            k.put(O, mix(c, ink, 0.3))
            k.put(_clip(O, k.ell(u0 + (u - r * 0.3) * s, v0 + (v - r * 0.3) * s, r * s), AND), c)
            if ringed:
                k.put(_clip(E, k.poly([(u0 + (u - 1) * s, v0 + (v + 0.03) * s), (u0 + (u + 1) * s, v0 + (v - 0.12) * s), (u0 + (u + 1) * s, v0 + (v + 1) * s), (u0 + (u - 1) * s, v0 + (v + 1) * s)]), AND), glow)
        k.clip = keep
        k.put(_clip(_off(H_, I.lw * k.U * 0.6), _off(H_, -I.lw * k.U * 0.5), SUB), ink)
        if legs == "feet":                                                    # what is nearer than the belly comes after it
            foot(0.55)
        for q in range(arms):                                                 # near arms
            if q % 2:
                x = bx - 1.3 + (q // 2) * 1.2
                B([(x, cy + 0.85, z + 0.6, 0.27), (x + 0.2, cy + 1.45, z + 0.36, 0.22), (x + 0.8, cy + 1.72, z + 0.26, 0.2)], skin)
                for a in (-0.26, 0.0, 0.26):
                    B([(x + 0.9, cy + 1.72, z + 0.24, 0.12), (x + 1.24, cy + 1.72 + a, z + 0.18, 0.1)], skin)
    I.add((tx, ty, tz, tx + tw, ty + td, tz + 2.6), alien)

    person = lambda x, y, z=0.0, pose=None: _worker(I, rng, x, y, z, 0.8, look, pose)
    # platform with stairs beside the table, seen from below left
    I.abox(5.2, 6.95, 0, 2.6, 0.9, 1.5, mix(floor, WHITE, 0.25))
    for q in range(6):
        I.abox(7.8 + q * 0.26, 6.95, 0, 0.26, 0.9, 1.5 - (q + 1) * 0.215, mix(floor, WHITE, 0.25))
    person(5.7, 7.3, 1.5, "point")
    person(6.9, 7.45, 1.5, "board")
    person(8.45, 7.4, 0.86, "carry")
    # glass tanks with samples
    for q, (x, y) in enumerate(((1.2, 0.9), (2.4, 0.8), (3.6, 0.85))):
        c = (glow, mix(acc, WHITE, 0.4), mix(skin, WHITE, 0.4))[q]

        def tank(x=x, y=y, c=c, q=q):
            I.tube((x, y, 0), 0.46, 0.25, "z", dark)
            I.tube((x, y, 0.25), 0.4, 1.5, "z", c, cap=mix(c, WHITE, 0.4))
            u, v = I.p(x, y, 0.95)
            for j in range(3):
                k.put(k.ell(u + (0.12 * (-1) ** j) * I.s, v + (0.4 - 0.36 * j) * I.s, (0.05 + 0.02 * j) * I.s), WHITE)
            if q == 0:
                k.put(k.ell(u, v, 0.17 * I.s, 0.21 * I.s), spot)
                for z_ in (-1, 1):
                    k.put(k.ell(u + 0.07 * z_ * I.s, v - 0.02 * I.s, 0.045 * I.s), ink)
            elif q == 1:
                k.put(k.poly([(u + (0.2 if j % 2 == 0 else 0.09) * I.s * math.sin(j * math.pi / 5), v - (0.2 if j % 2 == 0 else 0.09) * I.s * math.cos(j * math.pi / 5)) for j in range(10)]), "#FFB23E")
            else:
                for j in range(4):
                    k.put(pen(k, [(u - 0.12 * I.s + j * 0.08 * I.s, v + 0.3 * I.s), (u - 0.1 * I.s + j * 0.07 * I.s, v - (0.1 + 0.08 * (j % 2)) * I.s)], 0.035 * I.s), spot)
            I.tube((x, y, 1.75), 0.46, 0.18, "z", dark)
        I.add((x - 0.46, y - 0.46, 0, x + 0.46, y + 0.46, 1.95), tank)
    # monitors
    I.abox(0.7, 7.2, 0, 1.3, 1.1, 0.7, table)
    for q in range(2):
        def scr(q=q):
            y = 7.35 + q * 0.42
            I.box(0.75 + q * 0.1, y, 0.7, 1.05, 0.12, 0.72, dark)
            x0 = 0.82 + q * 0.1
            I.face([(x0, y + 0.12, 0.77), (x0 + 0.91, y + 0.12, 0.77), (x0 + 0.91, y + 0.12, 1.35), (x0, y + 0.12, 1.35)], space, lw=0.6)
            I.line([(x0 + 0.08 + 0.095 * j, y + 0.12, 1.05 + 0.18 * (0, 0, 0.3, 1, -0.9, 0.2, 0, 0, 0)[j]) for j in range(9)], 2.0, skin)
        I.add((0.75 + q * 0.1, 7.35 + q * 0.42, 0.7, 1.9 + q * 0.1, 7.48 + q * 0.42, 1.42), scr)
    # the ufo it came with
    ux, uy = 10.6, 1.5

    def ufo():
        k.put(k.poly([I.p(*q) for q in I.ring((ux, uy, 0.005), 1.35, "z")]), mix(floor, ink, 0.3))
        for a in (0.6, 2.7, 4.8):
            I.line([(ux + 0.6 * math.cos(a), uy + 0.6 * math.sin(a), 0.5), (ux + 0.85 * math.cos(a), uy + 0.85 * math.sin(a), 0)], 4.0)
        I.tube((ux, uy, 0.4), 0.7, 0.24, "z", mix(table, ink, 0.2), r2=1.35)
        I.tube((ux, uy, 0.64), 1.35, 0.1, "z", acc)
        I.tube((ux, uy, 0.74), 1.35, 0.26, "z", table, r2=0.75)
        for j in range(10):
            a = TAU * j / 10
            if math.cos(a) + math.sin(a) > -0.9:
                I.disc((ux + 1.08 * math.cos(a), uy + 1.08 * math.sin(a), 0.88), 0.1, "z", glow, lw=0.7)
        I.blob([(ux, uy, 1.05, 0.55)], mix(glow, skin, 0.35))
    I.add((ux - 1.35, uy - 1.35, 0, ux + 1.35, uy + 1.35, 1.9), ufo)
    _lamp(I, 0.8, 4.6, 0, 2.6, acc, glow)
    _lamp(I, 8.4, 1.4, 0, 2.6, acc, glow)
    for x, y, p in ((5.6, 1.2, "board"), (6.9, 1.5, "stand"), (0.9, 5.9, "walk"), (3.4, 7.4, "board"), (4.4, 8.3, "carry"), (10.2, 7.6, "point"), (11.5, 6.3, "up"), (11.5, 3.8, "board"), (11.9, 4.5, "stand"), (2.6, 8.5, "walk"), (9.2, 8.3, "stand"), (8.8, 0.7, "point"), (11.7, 8.2, "carry")):
        person(x + rng.uniform(-0.12, 0.12), y + rng.uniform(-0.1, 0.1), 0, p)
    for x, y, s in ((11.3, 7.1, 0.5), (10.9, 5.2, 0.6), (4.7, 0.7, 0.5)):
        _crate(I, rng, x, y, 0, s, [acc, table, spot])
    I.flush()
    seal(doc, W, H)
    title = "Giant Friendly Alien Examined By Tiny Scientists In A Laboratory, Galaxy And Planets Inside Its Belly, UFO And Glass Tanks, Isometric Sci-Fi Cartoon Illustration"
    return doc, _out("alien_lab", "Giant Alien Lab", title, ["Giant Alien In The Lab", "Tiny Scientists And Alien", "Isometric Alien Laboratory"], "Tiny scientists examine a giant friendly alien and find a small universe inside it.",
                     ["alien", "laboratory", "scientists", "isometric", "ufo", "sci-fi", "space", "galaxy", "tiny people", "surreal", "research", "cartoon"], [skin, acc, floor, space], bg)


#        page, line, concrete, gadget colours, screen
GEAR = [("#2E86DE", "#10203F", "#D5D9E0", ["#F4B942", "#E4572E", "#F4F1E8", "#2A3A63", "#17BEBB"], "#0F1B3D"), ("#FF8A5C", "#2B1330", "#F6E7D3", ["#7A3FB0", "#FFD23F", "#2FA6A0", "#F4F1E8", "#E8386A"], "#22103A"), ("#F7D9E6", "#2B1748", "#BFE3E0", ["#FF5C9A", "#6C5CE7", "#FFC145", "#F8F6FF", "#2FA693"], "#24145A"),
        ("#17324D", "#081522", "#8FA8B8", ["#F25F5C", "#FFE066", "#50C9CE", "#F4F4FA", "#F29A4A"], "#0B1626"), ("#BFE36B", "#17301F", "#F2EFE2", ["#2D6A4F", "#F28C28", "#D8385E", "#FFF9EA", "#3A86C8"], "#12261C")]


def gadget_tower(rng, W, H, pal=None):
    bg, ink, stone, cols, dark = _colors(rng, GEAR)
    w, d = 8.6, 8.6
    doc, k, I, X, Y = _stage(rng, W, H, bg, stone, ink, w, d, 5.4)
    _backdrop(rng, k, X, Y, bg, ink, cols)
    k.put(k.poly([I.p(-0.4, -0.4, -1.1), I.p(w + 0.8, -0.4, -1.1), I.p(w + 0.8, d + 0.8, -1.1), I.p(-0.4, d + 0.8, -1.1)]), mix(bg, ink, 0.25))
    _grid_floor(I, w, d, stone, mix(stone, ink, 0.12), 1.0, 0.6)
    white = "#FFFFFF"
    c = cols[:]
    rng.shuffle(c)
    face = lambda y, x0, z0, x1, z1: [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]       # on a side that faces the lower left

    def tv(x, y, z, w_, d_, h, a, b):
        def f():
            I.box(x, y, z, w_, d_, h, a)
            Y1 = y + d_
            I.face(face(Y1, x + w_ * 0.07, z + h * 0.1, x + w_ * 0.74, z + h * 0.9), ink)
            x0, x1, z0, z1 = x + w_ * 0.11, x + w_ * 0.7, z + h * 0.16, z + h * 0.84
            I.face(face(Y1, x0, z0, x1, z1), dark, False)
            kind = rng.choice(["bars", "sun", "face"])
            if kind == "bars":
                for q in range(6):
                    I.face(face(Y1, x0 + (x1 - x0) * q / 6, z0, x0 + (x1 - x0) * (q + 1) / 6, z1), [white, cols[0], cols[4], cols[1], cols[2], b][q], False)
            elif kind == "sun":
                I.face(face(Y1, x0, z0, x1, z1), mix(dark, b, 0.4), False)
                cx, cz, r = (x0 + x1) / 2, z0 + (z1 - z0) * 0.45, (z1 - z0) * 0.36
                I.face([(cx + r * math.cos(t), Y1, cz + r * math.sin(t)) for t in (TAU * i / 40 for i in range(40))], cols[1], False)
                for q in range(5):
                    I.line([(x0, Y1, z0 + (cz - z0) * q / 5), (x1, Y1, z0 + (cz - z0) * q / 5)], 2.0, white)
            else:
                for q in (0.3, 0.7):
                    I.face([(x0 + (x1 - x0) * q + 0.1 * math.cos(t), Y1, z0 + (z1 - z0) * 0.62 + 0.16 * math.sin(t)) for t in (TAU * i / 24 for i in range(24))], white, False)
                I.line([(x0 + (x1 - x0) * (0.25 + 0.5 * i / 14), Y1, z0 + (z1 - z0) * (0.36 - 0.16 * math.sin(math.pi * i / 14))) for i in range(15)], 5.0, white)
            for q in range(2):
                I.disc((x + w_ * 0.86, Y1, z + h * (0.75 - q * 0.22)), min(w_, h) * 0.07, "y", b)
            for q in range(4):
                I.line([(x + w_ * 0.79, Y1, z + h * (0.14 + q * 0.07)), (x + w_ * 0.93, Y1, z + h * (0.14 + q * 0.07))], 1.6)
            for q in range(5):
                I.line([(x + w_, y + d_ * 0.25, z + h * (0.3 + q * 0.1)), (x + w_, y + d_ * 0.75, z + h * (0.3 + q * 0.1))], 1.8)
        I.add((x, y, z, x + w_, y + d_, z + h), f)

    def aerial(x, y, z):
        def f():
            for q in (-1, 1):
                I.line([(x, y, z), (x + 0.5 * q, y - 0.5 * q, z + 1.3)], 3.0)
                u, v = I.p(x + 0.5 * q, y - 0.5 * q, z + 1.3)
                k.put(k.ell(u, v, 0.07 * I.s), ink)
            I.blob([(x, y, z + 0.05, 0.16)], ink, line=False)
        I.add((x - 0.5, y - 0.5, z, x + 0.5, y + 0.5, z + 1.4), f)

    def speaker(x, y, z, w_, d_, h, a, b):
        def f():
            I.box(x, y, z, w_, d_, h, a)
            Y1 = y + d_
            I.line([(x + w_ * 0.06, Y1, z + h * 0.04), (x + w_ * 0.94, Y1, z + h * 0.04), (x + w_ * 0.94, Y1, z + h * 0.96), (x + w_ * 0.06, Y1, z + h * 0.96), (x + w_ * 0.06, Y1, z + h * 0.04)], 1.0)
            for q, (cz, r) in enumerate(((0.3, 0.36), (0.7, 0.24))):
                r *= min(w_, h * 0.62)
                for e, cc in ((1.0, ink), (0.86, mix(a, WHITE, 0.4)), (0.72, dark), (0.5, mix(dark, WHITE, 0.2)), (0.24, b)):
                    I.disc((x + w_ / 2, Y1, z + h * cz), r * e, "y", cc, False)
            for q in range(4):
                I.disc((x + w_ * (0.12 if q % 2 else 0.88), Y1, z + h * (0.06 if q < 2 else 0.94)), 0.035, "y", ink, False)
        I.add((x, y, z, x + w_, y + d_, z + h), f)

    def turntable(x, y, z, w_, d_, a, b):
        h = 0.5

        def f():
            I.box(x, y, z, w_, d_, h, a)
            r = min(w_ * 0.38, d_ * 0.44)
            cx, cy, Z = x + w_ * 0.42, y + d_ * 0.5, z + h
            I.tube((cx, cy, Z), r * 1.06, 0.06, "z", mix(a, ink, 0.3))
            I.disc((cx, cy, Z + 0.06), r, "z", "#16161E")
            for q in range(5):
                u = [I.p(*p) for p in I.ring((cx, cy, Z + 0.06), r * (0.92 - q * 0.1), "z", 80)]
                k.put(pen(k, u, I.lw * 0.7, True), "#3B3B4A")
            for q in (0.7, 0.7 + math.pi):
                I.face([(cx, cy, Z + 0.06)] + [(cx + r * 0.95 * math.cos(q + 0.05 * j), cy + r * 0.95 * math.sin(q + 0.05 * j), Z + 0.06) for j in range(7)], "#4A4A5C", False)
            I.disc((cx, cy, Z + 0.06), r * 0.36, "z", b, lw=0.8)
            I.disc((cx, cy, Z + 0.06), r * 0.05, "z", ink, False)
            ax, ay = x + w_ * 0.88, y + d_ * 0.2
            I.tube((ax, ay, Z), 0.13, 0.18, "z", white)
            I.line([(ax, ay, Z + 0.2), (ax, y + d_ * 0.62, Z + 0.2), (cx + r * 0.72, y + d_ * 0.76, Z + 0.12)], 5.0)
            I.line([(ax, ay, Z + 0.2), (ax, y + d_ * 0.62, Z + 0.2), (cx + r * 0.72, y + d_ * 0.76, Z + 0.12)], 2.8, white)
            for q in range(3):
                I.disc((x + w_ * (0.15 + q * 0.16), y + d_, z + h * 0.5), 0.1, "y", (b, white, cols[q])[q])
            I.box(x + w_ * 0.84, y + d_ * 0.74, Z, 0.16, 0.34, 0.05, b)
        I.add((x, y, z, x + w_, y + d_, z + h + 0.3), f)

    def cassette(x, y, z, a, b):
        w_, d_, h = 1.9, 1.2, 0.26

        def f():
            I.box(x, y, z, w_, d_, h, a)
            Z = z + h
            I.face([(x + 0.14, y + 0.12, Z), (x + w_ - 0.14, y + 0.12, Z), (x + w_ - 0.14, y + 0.86, Z), (x + 0.14, y + 0.86, Z)], white, lw=0.8)
            I.face([(x + 0.14, y + 0.12, Z), (x + w_ - 0.14, y + 0.12, Z), (x + w_ - 0.14, y + 0.3, Z), (x + 0.14, y + 0.3, Z)], b, False)
            I.face([(x + 0.45, y + 0.4, Z), (x + w_ - 0.45, y + 0.4, Z), (x + w_ - 0.45, y + 0.72, Z), (x + 0.45, y + 0.72, Z)], dark, lw=0.8)
            for q in (0.64, w_ - 0.64):
                I.disc((x + q, y + 0.56, Z), 0.13, "z", white, lw=0.8)
                I.disc((x + q, y + 0.56, Z), 0.05, "z", ink, False)
            I.face([(x + 0.4, y + d_, z), (x + w_ - 0.4, y + d_, z), (x + w_ - 0.5, y + d_, z + h * 0.7), (x + 0.5, y + d_, z + h * 0.7)], mix(a, ink, 0.3), lw=0.7)
        I.add((x, y, z, x + w_, y + d_, z + h), f)

    def pad(x, y, z, a, b):
        def f():
            I.box(x, y, z, 2.0, 1.2, 0.3, a)
            Z = z + 0.3
            I.box(x + 0.26, y + 0.5, Z, 0.6, 0.2, 0.08, ink)
            I.box(x + 0.46, y + 0.3, Z, 0.2, 0.6, 0.08, ink)
            for q, (u, v) in enumerate(((1.42, 0.72), (1.72, 0.44))):
                I.tube((x + u, y + v, Z), 0.15, 0.09, "z", b)
            for q in range(2):
                I.box(x + 0.98, y + 0.36 + q * 0.26, Z, 0.22, 0.1, 0.04, mix(a, ink, 0.4))
        I.add((x, y, z, x + 2.0, y + 1.2, z + 0.4), f)

    def phone(x, y, z, a, b):
        def f():
            I.box(x, y, z, 0.62, 0.42, 1.9, a)
            I.tube((x + 0.14, y + 0.2, z + 1.9), 0.07, 0.8, "z", ink)
            Y1 = y + 0.42
            I.face(face(Y1, x + 0.1, z + 1.24, x + 0.52, z + 1.52), mix(b, WHITE, 0.5), lw=0.8)
            for q in range(12):
                I.face(face(Y1, x + 0.1 + (q % 3) * 0.15, z + 0.42 + (q // 3) * 0.18, x + 0.2 + (q % 3) * 0.15, z + 0.52 + (q // 3) * 0.18), white, lw=0.5)
            for q in range(3):
                I.line([(x + 0.18, Y1, z + 1.66 + q * 0.06), (x + 0.44, Y1, z + 1.66 + q * 0.06)], 1.4)
        I.add((x, y, z, x + 0.62, y + 0.42, z + 2.7), f)

    def boom(x, y, z, a, b):
        w_, d_, h = 3.2, 0.9, 1.5

        def f():
            I.box(x, y, z, w_, d_, h, a)
            Y1 = y + d_
            for q in (0.55, w_ - 0.55):
                for e, cc in ((0.46, ink), (0.4, mix(a, WHITE, 0.45)), (0.32, dark), (0.13, b)):
                    I.disc((x + q, Y1, z + 0.6), e, "y", cc, False)
            I.face(face(Y1, x + 1.12, z + 0.2, x + w_ - 1.12, z + 0.78), white, lw=0.8)
            for q in (1.36, w_ - 1.36):
                I.disc((x + q, Y1, z + 0.5), 0.13, "y", dark, False)
            I.face(face(Y1, x + 0.2, z + 1.14, x + w_ - 0.2, z + 1.38), dark, lw=0.8)
            for q in range(14):
                I.face(face(Y1, x + 0.28 + q * 0.19, z + 1.18, x + 0.4 + q * 0.19, z + 1.2 + 0.03 * ((q * 5) % 6)), b, False)
            for q in range(5):
                I.box(x + 1.0 + q * 0.26, y + 0.5, z + h, 0.18, 0.2, 0.08, white)
            for w2, col in ((7.0, None), (4.6, b)):
                I.line([(x + 0.3, y + 0.3, z + h), (x + 0.3, y + 0.3, z + h + 0.5), (x + w_ - 0.3, y + 0.3, z + h + 0.5), (x + w_ - 0.3, y + 0.3, z + h)], w2, col)
        I.add((x, y, z, x + w_, y + d_, z + h + 0.55), f)

    def camera(x, y, z, a, b):
        def f():
            I.box(x, y, z, 1.7, 0.7, 1.05, a)
            I.box(x + 0.2, y + 0.1, z + 1.05, 0.5, 0.45, 0.2, ink)
            I.tube((x + 1.4, y + 0.35, z + 1.05), 0.12, 0.1, "z", b)
            I.face(face(y + 0.7, x, z + 0.3, x + 1.7, z + 0.62), mix(a, ink, 0.4), False)
            I.tube((x + 0.85, y + 0.7, z + 0.5), 0.42, 0.35, "y", dark, cap=ink)
            I.disc((x + 0.85, y + 1.05, z + 0.5), 0.3, "y", mix(dark, "#6FD3FF", 0.5), lw=0.8)
            I.disc((x + 0.76, y + 1.05, z + 0.6), 0.09, "y", white, False)
        I.add((x, y, z, x + 1.7, y + 1.05, z + 1.25), f)

    # ------------------------------------------------ the town: tall at the back, low in front
    look = (cols[:3] + [white], mix(ink, stone, 0.12), None, SKINS)
    person = lambda x, y, z=0.0, pose=None: _worker(I, rng, x, y, z, 0.68, look, pose)
    base = mix(stone, ink, 0.14)
    h1, h2 = 1.5, 2.7
    flip = rng.random() < 0.5
    I.abox(0.5, 0.5, 0, 3.6, 3.4, h2, base)                                   # high terrace, back corner
    tv(0.8, 0.8, h2, 2.9, 1.9, 2.0, c[0], c[1])
    aerial(2.2, 1.7, h2 + 2.0) if rng.random() < 0.6 else camera(1.3, 1.2, h2 + 2.0, c[2], c[1])
    I.abox(4.1, 0.5, 0, 4.0, 3.4, h1, mix(base, WHITE, 0.12))                 # lower terrace to the right
    if flip:
        speaker(6.5, 0.8, h1, 1.3, 1.2, 2.3, c[2], c[3])
        speaker(4.6, 0.8, h1, 1.3, 1.2, 2.3, c[2], c[3])
    else:
        boom(4.5, 0.9, h1, c[2], c[3])
    I.abox(0.5, 3.9, 0, 3.4, 4.0, h1, mix(base, WHITE, 0.12))                 # and to the left
    turntable(0.8, 4.2, h1, 2.6, 2.1, c[3], c[4])
    if rng.random() < 0.5:
        phone(3.0, 6.9, h1, c[4], c[0])
        person(1.4, 7.2, h1, "walk")
    else:
        camera(0.8, 6.6, h1, c[4], c[0])
        person(3.2, 7.2, h1, "point")
    # steps down to the square, in front
    n = 7
    for q in range(n):
        I.abox(3.9 + q * 0.3, 4.6, 0, 0.3, 1.2, h1 * (1 - (q + 1) / (n + 1)), white if q % 2 else mix(stone, WHITE, 0.4))
    person(4.65, 5.2, h1 * (1 - 3 / (n + 1)), "walk")
    n = 7
    for q in range(n):                                                        # and from the lower terrace to the high one
        I.abox(4.1, 3.9 - 0.001 + 0 * q, 0, 0.001, 0.001, 0.001, base) if False else None
        I.abox(4.1 + q * 0.26, 2.7, h1, 0.26, 1.0, (h2 - h1) * (1 - q / n), white if q % 2 else mix(stone, WHITE, 0.4))
    person(5.0, 3.2, h1 + (h2 - h1) * (1 - 3 / n), "carry")
    person(6.4, 3.2, h1, "stand")
    person(7.4, 3.1, h1, "point")
    person(3.6, 3.3, h2, "up")
    # on the square
    (pad if flip else cassette)(6.0, 6.6, 0, c[1], c[0])
    (cassette if flip else pad)(4.4, 6.9 if not flip else 7.0, 0, c[0], c[2]) if rng.random() < 0.0 else None
    speaker(7.0, 4.5, 0, 0.9, 0.9, 1.3, c[4], c[1])
    for x, y, p in ((4.6, 6.6, "stand"), (5.2, 7.7, "walk"), (6.4, 5.9, "up"), (6.9, 6.2, "up"), (8.1, 8.0, "stand"), (5.0, 8.1, "point"), (8.2, 6.2, "board"), (1.0, 8.3, "walk")):
        person(x + rng.uniform(-0.1, 0.1), y + rng.uniform(-0.1, 0.1), 0, p)
    # neon signs without words, on the walls
    for q in range(3):
        y = 3.9
        x = 5.0 + q * 0.95
        I.add((x, y, 0.3, x + 0.7, y + 0.1, 1.2), lambda x=x, q=q: (I.box(x, 3.9, 0.35, 0.7, 0.1, 0.8, dark), [(lambda P: k.put(pen(k, [I.p(*p) for p in P], I.lw * 3, True), cols[q]))([(x + 0.35 + (0.2 if (q == 0 or j % 2 == 0) else 0.09) * math.cos(TAU * j / (24 if q == 0 else 10 if q == 1 else 6)), 4.0, 0.75 + (0.2 if (q == 0 or j % 2 == 0) else 0.09) * math.sin(TAU * j / (24 if q == 0 else 10 if q == 1 else 6))) for j in range(24 if q == 0 else 10 if q == 1 else 6)])]))
    for x, y in ((8.2, 0.9), (8.25, 3.0), (0.9, 8.2)):
        if x > 8:
            _lamp(I, x, y, 0, 1.6, c[1], "#FFF3B0")
    I.flush()
    # stripes of light in the air
    for q in range(3):
        for z_ in range(3):
            x, y = (X * 0.1, X * 0.84, X * 0.14)[q], Y * (0.2, 0.16, 0.82)[q] + z_ * 0.022
            k.put(pen(k, [(x, y), (x + 0.1, y + 0.1 * math.tan(math.pi / 6))], 0.006), white)
    seal(doc, W, H)
    title = "Town Of Giant Retro Gadgets With Tiny People, TV, Record Player, Speakers, Cassette And Game Controller, Isometric Eighties And Nineties Nostalgia Illustration"
    return doc, _out("gadget_tower", "Giant Gadget Town", title, ["Giant Retro Gadget Town", "Isometric Eighties Nostalgia", "Tiny People, Huge Electronics"], "Giant retro electronics are piled up into a small town with terraces, stairs and visitors.",
                     ["retro", "gadgets", "80s", "90s", "isometric", "television", "record player", "cassette", "speaker", "nostalgia", "tiny people", "music", "electronics"], cols, bg)


STYLES = {"robot_teardown": "Giant robot taken apart (isometric)", "clown_robot": "Giant clown robot in repair (isometric)", "alien_lab": "Giant alien in a lab (isometric)", "gadget_tower": "Town of giant retro gadgets"}
GENERATORS = {k: globals()[k] for k in STYLES}
