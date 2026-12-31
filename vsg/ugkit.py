"""What the underground styles (vsg/underground.py) are drawn with. A shape is put on a grid over the page, measured (how far is every place from its
edge?), and cut into flat bands: so chrome, glow, bleeding ink and grit are all made of plain solid shapes. The movement of a page like this in videos is in vsg/sway.py."""
import math

import numpy as np

from . import anim
from . import retro3d  # noqa: F401  (takes in trippy)
from .core import Path, Shape, circle, ellipse, luminance, mix, polygon
from .trippy import _over, _path

TAU = math.tau


# ---------------------------------------------------------------- with OpenCV where there is one, without on the phone page
def _box(F, r):
    for ax in (0, 1):
        G = np.concatenate([np.repeat(np.take(F, [0], ax), r + 1, ax), F, np.repeat(np.take(F, [-1], ax), r, ax)], ax)
        c = np.cumsum(G, ax)
        n = c.shape[ax]
        F = (np.take(c, range(2 * r + 1, n), ax) - np.take(c, range(0, n - 2 * r - 1), ax)) / (2 * r + 1)
    return F


def gauss(F, s):
    cv = anim.opencv()
    if cv is not None:
        return cv.GaussianBlur(F, (0, 0), s)
    if s < 1.1:                                                               # a small one by hand
        k = np.exp(-np.arange(-3, 4) ** 2 / (2 * s * s))
        k /= k.sum()
        for ax in (0, 1):
            G = np.pad(F, [(3, 3) if q == ax else (0, 0) for q in (0, 1)], mode="edge")
            F = sum(w * np.take(G, range(i, i + F.shape[ax]), ax) for i, w in enumerate(k))
        return F
    r = max(1, int(round((math.sqrt(4 * s * s + 1) - 1) / 2)))
    for _ in range(3):
        F = _box(F, r)
    return F


def _dist(M):
    """How far every place of M that is set is from the nearest that is not."""
    cv = anim.opencv()
    if cv is not None:
        return np.minimum(cv.distanceTransform((M * 255).astype(np.uint8), cv.DIST_L2, 5), 1e4)      # (without any edge it says a very large number)
    far = 260
    g = np.where(M, 1e4, 0.0).astype(np.float32)
    for j in range(1, g.shape[0]):
        g[j] = np.minimum(g[j], g[j - 1] + 1)
    for j in range(g.shape[0] - 2, -1, -1):
        g[j] = np.minimum(g[j], g[j + 1] + 1)
    g = np.minimum(g, far) ** 2
    out, top = g.copy(), float(np.sqrt(g.max()))
    for k in range(1, int(min(far, top)) + 1):
        out[:, k:] = np.minimum(out[:, k:], g[:, :-k] + k * k)
        out[:, :-k] = np.minimum(out[:, :-k], g[:, k:] + k * k)
    return np.sqrt(out)


class Ras:
    """A grid over the page. Units: from the middle, 1 = half the short side; ax, ay: how far the page reaches."""

    def __init__(self, W, H, n=640):
        if anim.QUICK.get() or anim.opencv() is None:                         # only looked at: coarser
            n = int(n * 0.62)
        self.W, self.H, self.m = W, H, min(W, H) / 2
        self.ax, self.ay = W / 2 / self.m, H / 2 / self.m
        self.s = min(W, H) / n
        self.nx, self.ny = int(W / self.s) + 7, int(H / self.s) + 7
        self.back = (W / 2 - (self.nx - 1) / 2 * self.s, H / 2 - (self.ny - 1) / 2 * self.s, self.s)
        X, Y = np.meshgrid(np.arange(self.nx), np.arange(self.ny))
        self.X = (self.back[0] + X * self.s - W / 2) / self.m
        self.Y = (self.back[1] + Y * self.s - H / 2) / self.m
        self.u = self.s / self.m                                              # one cell

    def window(self, x, y, h):
        """The part of it within h of (x, y): much faster for small things."""
        w = object.__new__(Ras)
        w.__dict__.update(self.__dict__)
        i0, i1 = (int(np.clip((v - self.X[0, 0]) / self.u, 0, self.nx - 1)) for v in (x - h, x + h))
        j0, j1 = (int(np.clip((v - self.Y[0, 0]) / self.u, 0, self.ny - 1)) for v in (y - h, y + h))
        w.X, w.Y = self.X[j0:j1, i0:i1], self.Y[j0:j1, i0:i1]
        w.ny, w.nx = w.X.shape
        w.at = (slice(j0, j1), slice(i0, i1))
        w.back = (self.back[0] + i0 * self.s, self.back[1] + j0 * self.s, self.s)
        return w

    def mask(self, polys):
        q = 4
        P = [(np.array(p) * self.m + (self.W / 2 - self.back[0], self.H / 2 - self.back[1])) / self.s for p in polys]
        cv = anim.opencv()
        if cv is not None:
            M = np.zeros((self.ny * q, self.nx * q), np.uint8)
            for a in P:
                cv.fillPoly(M, [np.round(((a + 0.5) * q - 0.5) * 16).astype(np.int32)], 255, shift=4)
            return M
        from PIL import Image, ImageDraw
        im = Image.new("L", (self.nx * q, self.ny * q))
        dr = ImageDraw.Draw(im)
        for a in P:
            dr.polygon([tuple(z) for z in (a + 0.5) * q - 0.5], fill=255)
        return np.asarray(im)

    def sd(self, M):
        """Distance to the edge of a mask four times as fine: more than 0 inside, less outside."""
        if anim.opencv() is not None:
            d = _dist(M > 127) - _dist(M <= 127)
            return d.reshape(self.ny, 4, self.nx, 4).mean((1, 3)).astype(np.float64) / 4 * self.u
        c = M.reshape(self.ny, 4, self.nx, 4).mean((1, 3)) / 255              # the phone: on the grid itself, the edge cells by how full they are
        on = c > 0.5
        d = np.where(on, _dist(on) - 0.5, 0.5 - _dist(~on))
        return np.where(np.abs(d) < 0.9, c - 0.5, d) * self.u

    def sdf(self, polys):
        return self.sd(self.mask(polys)) if polys else np.full(self.X.shape, -9.0)

    def cells(self, on):
        """The same for cells that are on or off."""
        return (np.where(on, _dist(on) - 0.5, 0.5 - _dist(~on))).astype(np.float64) * self.u

    def fillet(self, polys, rad):
        """... with the inner corners rounded and the tips left sharp."""
        e = self.sdf(polys)
        c = self.blur(self.cells(e + rad > 0) - rad, max(self.u, rad * 0.25))
        return np.maximum(e, np.where(e > -rad * 1.2, c - self.u * 0.4, e))

    def noise(self, rng, cell):
        """Soft lumps about -1..1, cell = their size. Large ones lie in the same places on every grid."""
        g = np.random.default_rng(rng.randrange(1 << 30))
        if cell < 3.2 * self.u:
            F = g.standard_normal(self.X.shape)
            F = gauss(F, max(0.62, cell / self.u / 2.5))
            return F / (F.std() * 2 + 1e-9)
        n = int(math.ceil(2 * 2.4 / cell)) + 4
        L = g.standard_normal((n, n)) * 0.72
        U, V = (self.X + 2.4) / cell, (self.Y + 2.4) / cell
        i, j = np.clip(U.astype(int), 0, n - 2), np.clip(V.astype(int), 0, n - 2)
        a, b = np.clip(U - i, 0, 1), np.clip(V - j, 0, 1)
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        return (L[j, i] * (1 - a) + L[j, i + 1] * a) * (1 - b) + (L[j + 1, i] * (1 - a) + L[j + 1, i + 1] * a) * b

    def blur(self, F, r):
        return gauss(F, max(0.3, r / self.u))

    def put(self, doc, layer, F, col, smooth=False):
        """All places where F is more than 0, in one colour."""
        rings = _over(F, 0.0)
        if smooth:
            p = _path(rings, self.back)
        else:
            x0, y0, s = self.back
            p = Path()
            for r in rings:
                q = [r[0]]
                for a in r[1:]:
                    if abs(a[0] - q[-1][0]) + abs(a[1] - q[-1][1]) > 0.35:
                        q.append(a)
                if len(q) > 2:
                    p.cmds.append(("M", x0 + q[0][0] * s, y0 + q[0][1] * s))
                    p.cmds.extend(("L", x0 + a * s, y0 + b * s) for a, b in q[1:])
                    p.cmds.append(("Z",))
            p = p if p.cmds else None
        if p is not None:
            doc.add(layer, Shape(p, fill=col, evenodd=True))

    def cuts(self, doc, layer, F, edge, levels, cols):
        """F cut at levels where edge > 0; there is one more colour than levels."""
        self.put(doc, layer, edge, cols[0])
        for lv, c in zip(levels, cols[1:]):
            self.put(doc, layer, np.minimum(F - lv, edge * 6), c)

    def shape(self, doc, layer, polys, col):
        for p in polys:
            doc.add(layer, Shape(polygon([(self.W / 2 + x * self.m, self.H / 2 + y * self.m) for x, y in p]), fill=col))


def ramp(stops, n):
    out = []
    for i in range(n):
        t = i / (n - 1) * (len(stops) - 1)
        k = min(int(t), len(stops) - 2)
        out.append(mix(stops[k], stops[k + 1], t - k))
    return out


# ---------------------------------------------------------------- shapes, as points in units
def blade(x, y, a, ln, w, k0, k1, fat=0.35, n=44):
    """A curved spike: heading a, bend from k0 to k1 (turns over its length), widest at fat."""
    L, R, mid = [], [], []
    st = ln / n
    for i in range(n + 1):
        t = i / n
        z = 1.3 * fat / (1 - fat)
        prof = t ** z * (1 - t) ** 1.3 / (fat ** z * (1 - fat) ** 1.3)
        h = w * prof
        L.append((x - math.sin(a) * h, y + math.cos(a) * h)); R.append((x + math.sin(a) * h, y - math.cos(a) * h))
        mid.append((x, y, a, h))
        a += (k0 + (k1 - k0) * t) * TAU / n
        x += math.cos(a) * st; y += math.sin(a) * st
    return L + R[::-1], mid


def flip(polys):
    return polys + [[(-x, y) for x, y in p] for p in polys]


def move(polys, cx, cy, s, r=0.0):
    c, q = math.cos(r) * s, math.sin(r) * s
    return [[(cx + x * c - y * q, cy + x * q + y * c) for x, y in p] for p in polys]


def disc(x, y, r, r2=None, n=48, rot=0.0):
    r2 = r2 or r
    return [(x + r * math.cos(a) * math.cos(rot) - r2 * math.sin(a) * math.sin(rot), y + r * math.cos(a) * math.sin(rot) + r2 * math.sin(a) * math.cos(rot)) for a in (TAU * i / n for i in range(n))]


def limb(ax, ay, bx, by, ra, rb):
    a = math.atan2(by - ay, bx - ax)
    p = [(ax + ra * math.cos(a + math.pi / 2 + math.pi * i / 12), ay + ra * math.sin(a + math.pi / 2 + math.pi * i / 12)) for i in range(13)]
    return p + [(bx + rb * math.cos(a - math.pi / 2 + math.pi * i / 12), by + rb * math.sin(a - math.pi / 2 + math.pi * i / 12)) for i in range(13)]


def curve(pts, n=12):
    """A closed smooth line through pts."""
    out, m = [], len(pts)
    for i in range(m):
        a, b, c, d = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out


def heart(n=90):
    return [(16 * math.sin(t) ** 3 / 17, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.2) / 17) for t in (TAU * i / n for i in range(n))]


def starp(n, inner, rot=-math.pi / 2, soft=0.0):
    if soft:                                                    # sides that curve in, like a glint
        out = []
        for i in range(n):
            a, b = rot + TAU * i / n, rot + TAU * (i + 1) / n
            mx, my = inner * math.cos((a + b) / 2), inner * math.sin((a + b) / 2)
            for j in range(16):
                t = j / 16
                out.append(tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * r for p, q, r in ((math.cos(a), mx, math.cos(b)), (math.sin(a), my, math.sin(b)))))
        return out
    return [((1 if i % 2 == 0 else inner) * math.cos(rot + math.pi * i / n), (1 if i % 2 == 0 else inner) * math.sin(rot + math.pi * i / n)) for i in range(2 * n)]


def fit(polys, r=0.88):
    xs = [x for p in polys for x, _ in p]; ys = [y for p in polys for _, y in p]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    s = 2 * r / max(max(xs) - min(xs), max(ys) - min(ys))
    return [[((x - cx) * s, (y - cy) * s) for x, y in p] for p in polys]


def motif(k):
    """[(part, polygons, holes)] in a circle of radius 1. Parts: a, b, c get different colours."""
    if k == "heart":
        return [("a", [heart()], [])]
    if k == "star":
        return [("a", [starp(5, 0.48)], [])]
    if k == "glint":
        return [("a", [starp(4, 0.12, soft=1)], [])]
    if k == "cross":
        arm = [(-0.13, -0.14), (-0.13, -0.6), (-0.3, -0.72), (-0.16, -0.8), (0, -1), (0.16, -0.8), (0.3, -0.72), (0.13, -0.6), (0.13, -0.14)]
        side = [(x * 1, y * 0.72) for x, y in arm]
        return [("a", [arm, [(-y, x) for x, y in side], [(y, x) for x, y in side], [(x, -y * 1.05) for x, y in arm], disc(0, 0, 0.27)], []), ("b", [disc(0, 0, 0.13)], [])]
    if k == "butterfly":
        up = curve([(0.05, -0.12), (0.28, -0.62), (0.72, -0.86), (0.98, -0.66), (0.86, -0.25), (0.5, 0.02), (0.07, 0.06)])
        lo = curve([(0.06, 0.02), (0.46, 0.08), (0.74, 0.3), (0.62, 0.62), (0.5, 0.92), (0.34, 0.62), (0.1, 0.3)])
        an = blade(0.02, -0.3, -1.25, 0.62, 0.035, 0.0, 0.25, 0.2)[0]
        return [("a", flip([up]), []), ("b", flip([lo]), []), ("c", [disc(0, 0.05, 0.075, 0.42)] + flip([an]), [])]
    if k == "cherry":
        s1 = limb(-0.42, 0.42, -0.08, -0.35, 0.045, 0.04); s2 = limb(-0.08, -0.33, 0.12, -0.85, 0.04, 0.05); s3 = limb(0.5, 0.3, 0.3, -0.3, 0.045, 0.04); s4 = limb(0.3, -0.3, 0.12, -0.85, 0.04, 0.05)
        leaf = curve([(0.12, -0.84), (0.45, -0.98), (0.86, -0.78), (0.95, -0.5), (0.6, -0.5), (0.3, -0.62)])
        return [("b", [s1, s2, s3, s4, leaf], [disc(-0.46, 0.5, 0.4, 0.39), disc(0.5, 0.42, 0.39)]), ("a", [disc(-0.46, 0.5, 0.41, 0.4), disc(0.5, 0.42, 0.4)], [])]
    if k == "skull":
        top = curve([(0, -0.95), (0.5, -0.85), (0.8, -0.45), (0.78, 0.0), (0.6, 0.27), (0.46, 0.36), (0.42, 0.72), (0.2, 0.88), (0, 0.9), (-0.2, 0.88), (-0.42, 0.72), (-0.46, 0.36), (-0.6, 0.27), (-0.78, 0.0), (-0.8, -0.45), (-0.5, -0.85)])
        eye = curve([(0.12, -0.05), (0.3, -0.28), (0.56, -0.22), (0.6, 0.02), (0.42, 0.18), (0.18, 0.14)])
        nose = [(0, 0.16), (0.12, 0.4), (0.03, 0.37), (0, 0.33), (-0.03, 0.37), (-0.12, 0.4)]
        gaps = [[(x - 0.022, 0.6), (x + 0.022, 0.6), (x + 0.016, 0.98), (x - 0.016, 0.98)] for x in (-0.24, -0.08, 0.08, 0.24)]
        return [("a", [top], flip([eye]) + [nose] + gaps), ("b", flip([[(x * 0.55 + 0.166, y * 0.55 - 0.012) for x, y in eye]]), [])]
    if k == "bolt":
        return [("a", [[(0.2, -1), (-0.55, 0.12), (-0.08, 0.12), (-0.28, 1), (0.6, -0.26), (0.1, -0.26), (0.5, -1)]], [])]
    if k == "bow":
        lp = curve([(0.1, -0.08), (0.45, -0.5), (0.88, -0.55), (0.98, -0.15), (0.86, 0.22), (0.45, 0.16)])
        tl = curve([(0.06, 0.08), (0.3, 0.3), (0.62, 0.85), (0.42, 0.78), (0.3, 0.95), (0.14, 0.5)])
        return [("a", flip([tl]), []), ("b", flip([lp]), []), ("c", [disc(0, 0, 0.17, 0.2)], [])]
    if k == "flower":
        return [("a", [disc(0.52 * math.cos(a), 0.52 * math.sin(a), 0.46, 0.33, rot=a) for a in (TAU * i / 5 - math.pi / 2 for i in range(5))], []), ("b", [disc(0, 0, 0.23)], [])]
    if k == "key":
        return [("a", [disc(-0.0, -0.58, 0.42), limb(0, -0.3, 0, 0.92, 0.085, 0.085), [(0, 0.5), (0.36, 0.5), (0.36, 0.66), (0, 0.66)], [(0, 0.78), (0.44, 0.78), (0.44, 0.95), (0, 0.95)]], [move([heart()], 0, -0.58, 0.22)[0]])]
    if k == "moon":
        return [("a", [disc(0, 0, 0.95)], [disc(0.4, -0.12, 0.78)]), ("b", move([starp(4, 0.14, soft=1)], 0.45, -0.1, 0.36), [])]
    if k == "tooth":
        return [("a", [curve([(0, -0.55), (0.35, -0.82), (0.72, -0.62), (0.72, -0.1), (0.52, 0.4), (0.4, 0.92), (0.2, 0.7), (0, 0.22), (-0.2, 0.7), (-0.4, 0.92), (-0.52, 0.4), (-0.72, -0.1), (-0.72, -0.62), (-0.35, -0.82)])], [])]
    if k == "shroom":
        return [("b", [curve([(-0.2, -0.1), (0.2, -0.1), (0.22, 0.5), (0.36, 0.88), (0, 0.96), (-0.36, 0.88), (-0.22, 0.5)])], []), ("a", [curve([(-0.92, 0.0), (-0.72, -0.6), (0, -0.95), (0.72, -0.6), (0.92, 0.0), (0.5, 0.13), (0, 0.16), (-0.5, 0.13)])], [])]
    if k == "lips":
        up = curve([(-0.98, -0.05), (-0.5, -0.42), (-0.2, -0.52), (0, -0.4), (0.2, -0.52), (0.5, -0.42), (0.98, -0.05), (0.4, -0.06), (0, 0.0), (-0.4, -0.06)])
        lo = curve([(-0.95, 0.0), (-0.4, 0.09), (0, 0.13), (0.4, 0.09), (0.95, 0.0), (0.55, 0.44), (0, 0.6), (-0.55, 0.44)])
        return [("a", [up], []), ("b", [lo], [])]
    rr = lambda x, y, w, h, q=0.12: curve([(x - w, y - h + q), (x - w + q, y - h), (x + w - q, y - h), (x + w, y - h + q), (x + w, y + h - q), (x + w - q, y + h), (x - w + q, y + h), (x - w, y + h - q)], 6)
    if k == "dice":
        return [("a", [rr(0, 0, 0.74, 0.74, 0.2)], [disc(x * 0.4, y * 0.4, 0.13) for x, y in ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1))])]
    if k == "lock":
        arch = [(0.46 * math.cos(math.pi * i / 16), -0.2 - 0.62 * math.sin(math.pi * i / 16)) for i in range(17)]
        inn = [(0.27 * math.cos(math.pi * i / 16), -0.2 - 0.42 * math.sin(math.pi * i / 16)) for i in range(17)]
        return [("b", [arch + [(-0.46, 0.0), (0.46, 0.0)]], [inn + [(-0.27, 0.1), (0.27, 0.1)]]), ("a", [rr(0, 0.38, 0.72, 0.52, 0.16)], [disc(0, 0.3, 0.13), limb(0, 0.32, 0, 0.62, 0.05, 0.08)])]
    if k == "eye":
        return [("a", [curve([(-1, 0), (-0.5, -0.42), (0, -0.56), (0.5, -0.42), (1, 0), (0.5, 0.42), (0, 0.56), (-0.5, 0.42)])], [disc(0, 0, 0.40)]), ("b", [disc(0, 0, 0.36)], [disc(0, 0, 0.15)]), ("c", [disc(0.12, -0.13, 0.08)], [])]
    if k == "ghost":
        return [("a", [curve([(0, -0.95), (0.55, -0.72), (0.7, -0.1), (0.74, 0.82), (0.45, 0.62), (0.24, 0.9), (0, 0.64), (-0.24, 0.9), (-0.45, 0.62), (-0.74, 0.82), (-0.7, -0.1), (-0.55, -0.72)])], [disc(-0.24, -0.3, 0.11, 0.17), disc(0.24, -0.3, 0.11, 0.17), disc(0, 0.12, 0.12, 0.17)])]
    if k == "bat":
        w = [(0.0, -0.18), (0.13, -0.42), (0.2, -0.2), (0.42, -0.24), (0.6, -0.55), (0.86, -0.42), (1.0, 0.18), (0.78, 0.02), (0.62, 0.26), (0.42, 0.1), (0.24, 0.36), (0.0, 0.56)]
        return [("a", [w + [(-x, y) for x, y in w[::-1]]], [])]
    if k == "dagger":
        return [("a", [[(0, 1), (-0.17, 0.62), (-0.15, -0.28), (0.15, -0.28), (0.17, 0.62)]], []), ("b", [limb(-0.44, -0.33, 0.44, -0.33, 0.1, 0.1), limb(0, -0.4, 0, -0.78, 0.09, 0.11), disc(0, -0.88, 0.14)], [])]
    if k == "flame":
        return [("a", [curve([(0.02, -1), (0.2, -0.5), (0.5, -0.3), (0.62, 0.2), (0.48, 0.7), (0, 0.95), (-0.48, 0.7), (-0.62, 0.25), (-0.5, -0.15), (-0.28, 0.02), (-0.26, -0.5)])], []), ("b", [curve([(0.02, -0.1), (0.2, 0.2), (0.28, 0.5), (0, 0.82), (-0.28, 0.5), (-0.16, 0.25)])], [])]
    if k == "planet":
        ring = [(math.cos(a) * 1.0, math.sin(a) * 0.30) for a in (TAU * i / 60 for i in range(60))]
        c, q = math.cos(-0.35), math.sin(-0.35)
        tl = lambda P, f=1: [(x * c * f - y * q * f, x * q * f + y * c * f) for x, y in P]
        hole = tl([(x * 0.80, y * 0.62) for x, y in ring])
        return [("b", [tl(ring)], [hole]), ("a", [disc(0, 0, 0.58)], [])]
    if k == "pill":
        return [("a", [limb(-0.42, 0.42, -0.02, 0.02, 0.34, 0.34)[13:] + limb(-0.42, 0.42, -0.02, 0.02, 0.34, 0.34)[:13]], []), ("b", [limb(0.03, -0.03, 0.42, -0.42, 0.34, 0.34)], [])]
    if k == "clover":
        return [("b", [limb(0, 0.2, 0.18, 0.95, 0.06, 0.08)], []), ("a", [[(0.5 * math.cos(a) * -0 + (x * 0.46) * math.cos(a) - (y * 0.46 - 0.44) * math.sin(a), (x * 0.46) * math.sin(a) + (y * 0.46 - 0.44) * math.cos(a) - 0.12) for x, y in heart()] for a in (0, math.pi / 2, math.pi, -math.pi / 2)], [])]
    if k == "smile":
        mouth = [(0.52 * math.cos(math.pi * i / 16), 0.12 + 0.46 * math.sin(math.pi * i / 16)) for i in range(17)]
        return [("a", [disc(0, 0, 0.9)], [move([starp(4, 0.2, soft=1)], x, -0.24, 0.27)[0] for x in (-0.32, 0.32)] + [mouth])]
    if k == "spider":
        L = []
        for i, (ax, ay, bx, by) in enumerate(((0.5, -0.62, 0.62, -0.98), (0.66, -0.3, 0.98, -0.5), (0.66, 0.16, 0.98, 0.42), (0.48, 0.42, 0.62, 0.95))):
            L += [limb(0.1, -0.08 + i * 0.05, ax, ay, 0.045, 0.045), limb(ax, ay, bx, by, 0.045, 0.02)]
        return [("b", flip(L), []), ("a", [disc(0, 0.24, 0.31, 0.38), disc(0, -0.24, 0.2, 0.19)], [])]
    if k == "chain":
        o = lambda x, y, w, h: disc(x, y, w, h)
        return [("a", [o(-0.42, 0, 0.5, 0.34)], [o(-0.42, 0, 0.29, 0.15)]), ("b", [o(0.42, 0, 0.5, 0.34)], [o(0.42, 0, 0.29, 0.15)])]
    if k == "rose":
        return [("b", [limb(0, 0.1, 0.05, 0.98, 0.05, 0.045), curve([(0.05, 0.62), (0.3, 0.36), (0.62, 0.42), (0.42, 0.68)]), curve([(0.02, 0.78), (-0.26, 0.5), (-0.56, 0.6), (-0.34, 0.82)])], []), ("a", [curve([(0, -0.98), (0.42, -0.86), (0.6, -0.45), (0.42, -0.02), (0, 0.16), (-0.42, -0.02), (-0.6, -0.45), (-0.42, -0.86)])], [blade(-0.42, -0.42, 0.5, 0.95, 0.035, 0, -0.22, 0.4)[0], blade(0.44, -0.62, 2.7, 0.85, 0.03, 0, 0.25, 0.4)[0], blade(-0.2, -0.75, 0.1, 0.5, 0.025, 0, 0.3, 0.4)[0]])]
    raise KeyError(k)


# ---------------------------------------------------------------- grit
def rough(doc, R, rng, amp=0.004):
    """Every outline a little off, as if cut by hand and printed badly."""
    A, B = ((R.noise(rng, 0.016) * amp + R.noise(rng, 0.06) * amp * 1.1) * R.m for _ in range(2))
    x0, y0, s = R.back
    nx, ny = R.nx - 1, R.ny - 1

    def f(x, y):
        i, j = min(max(int((x - x0) / s + 0.5), 0), nx), min(max(int((y - y0) / s + 0.5), 0), ny)
        return x + A[j, i], y + B[j, i]
    for _, shapes in doc.layers:
        for sh in shapes:
            sh.path = sh.path.map(f)


def wear(doc, R, rng, grit=1.0, amount=1.0, crease=True):
    """Dry ink, scratches, folds and dirt. The layers that start with Worn are in the colour of the paper: they take ink away (vsg/sway.py knows)."""
    g = grit * amount
    if g < 0.04:
        return
    bg = doc.background
    ink = "#D6D4D0" if luminance(bg) < 0.25 else "#141014"
    fine, mid, big = R.noise(rng, 0.0055), R.noise(rng, 0.03), R.noise(rng, 0.45)
    R.put(doc, "Worn ink", fine * 0.75 + mid * 0.30 + big * 0.62 - (1.32 - 0.22 * min(g, 2.6)), bg)
    L = [blade(rng.uniform(-R.ax, R.ax), rng.uniform(-R.ay, R.ay), rng.choice([-0.5, -0.45, 1.1, 1.2]) + rng.uniform(-0.25, 0.25), rng.uniform(0.25, 1.1), rng.uniform(0.002, 0.0045), 0, rng.uniform(-0.03, 0.03), 0.4)[0] for _ in range(int(14 * min(g, 3) * R.ax * R.ay))]
    if L:
        R.put(doc, "Worn scratches", np.minimum(R.sdf(L), (fine + mid * 0.8 + 0.35) * 0.01), bg)
    if crease:
        fold = mix(bg, "#FFFFFF" if luminance(bg) < 0.5 else "#000000", 0.30)
        for c, X in ((rng.uniform(-0.35, 0.35) * R.ax, R.X), (rng.uniform(-0.35, 0.35) * R.ay, R.Y)):
            w = np.abs(X - c + 0.004 * mid) * 26
            R.put(doc, "Worn folds", fine * 0.8 + mid * 0.45 - 0.42 - w ** 1.1, bg)
            R.put(doc, "Behind folds", fine * 0.6 - 0.28 - w * 5, fold)
    R.put(doc, "Behind dirt", fine * 0.8 + mid * 0.7 + big * 0.2 - 1.80 + 0.10 * min(g, 3), ink)
    side = np.minimum(R.ax - np.abs(R.X), R.ay - np.abs(R.Y))
    R.put(doc, "Behind dirt", fine * 0.8 + mid * 0.5 - 0.35 - side * 34, ink)


def specks(doc, R, rng, grit=1.0, amount=1.0):
    """The clean version for the 3D heads: a few fine specks. The slider brings the worn print back: all of it from 2 on."""
    if grit > 1.05:
        t = min(1.0, grit - 1)
        wear(doc, R, rng, grit * t, amount, t > 0.5)
        return
    bg = doc.background
    ink = "#D6D4D0" if luminance(bg) < 0.25 else "#141014"
    fine, mid, big = R.noise(rng, 0.0055), R.noise(rng, 0.03), R.noise(rng, 0.45)
    far = 2.35 - 0.25 * grit
    R.put(doc, "Worn ink", fine * 0.75 + mid * 0.30 + big * 0.40 - far, bg)
    R.put(doc, "Behind dirt", fine * 0.8 + mid * 0.5 + big * 0.2 - far - 0.25, ink)


# ---------------------------------------------------------------- materials
def relief(R, edge, r):
    """A rounded height over the inside, and which way it leans."""
    t = np.clip(edge / r, 0, 1)
    h = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * r
    h = R.blur(h, r * 0.2)
    gy, gx = np.gradient(h, R.u)
    q = np.sqrt(1 + gx * gx + gy * gy)
    return gx / q, gy / q


CHROMES = {
    "Silver": ["#FFFFFF", "#F2F6FB", "#C7D3E2", "#8596AE", "#3D4A63", "#0B0F1A", "#11131C", "#6F7788", "#D9DEE6", "#FFFFFF", "#A9B2C2", "#4B5264"],
    "Oil": ["#FFFFFF", "#BFF7FF", "#59C7FF", "#4A5BFF", "#3A149A", "#090313", "#2A0530", "#C9209A", "#FF8AC2", "#FFF3D6", "#FFB057", "#8A2C4E"],
    "Blood": ["#FFFFFF", "#FFD9D4", "#FF8C82", "#E8262B", "#7A0713", "#120104", "#1B0206", "#8E0C1B", "#FF5A55", "#FFE8E2", "#D9343A", "#5E0812"],
    "Gold": ["#FFFFFF", "#FFF4C2", "#FFD75E", "#D99A1C", "#7A4A08", "#150B02", "#1E1204", "#8A5A12", "#F2C14A", "#FFF9DC", "#C98F22", "#5E3A08"],
    "Violet": ["#FFFFFF", "#F0DCFF", "#C48BFF", "#7E2BFF", "#35108A", "#07021A", "#0E0428", "#5A1FC0", "#D47BFF", "#FFE6FB", "#9340E8", "#3A1285"],
    "Acid": ["#FFFFFF", "#F4FFC9", "#D2FF3D", "#86DB12", "#27640B", "#050B03", "#0B1606", "#4F9413", "#C9FF52", "#FFFFFF", "#9BE629", "#2F6310"],
    "Ice": ["#FFFFFF", "#E6FBFF", "#A8ECFF", "#4FBFEA", "#14527E", "#020D18", "#04182A", "#1E7FB0", "#8FE6FF", "#FFFFFF", "#6CC8E8", "#16506F"],
    "Copper": ["#FFFFFF", "#FFE6D2", "#FFB487", "#D9693A", "#6E2810", "#140502", "#1F0904", "#8F3A1A", "#F59A66", "#FFF2E4", "#C05A30", "#52200E"],
}


def metal(R, doc, layer, edge, r, name, grain, swirl=0.0, n=11, phase=0.0):
    """Polished metal: what it mirrors goes by which way the surface leans. grain: noise that makes the steps between the tones look sprayed."""
    nx, ny = relief(R, edge, r)
    v = ny * 0.5 + nx * 0.2 + 0.06 * np.sin(R.X * 5 + phase) + swirl * np.sin(R.Y * 3.1 + R.X * 2.3 + phase) + grain
    R.cuts(doc, layer, v, edge, [-0.5 + (i + 1) / n for i in range(n - 1)], ramp(CHROMES[name], n))
    return nx, ny


def jelly(R, doc, layer, edge, r, col, grain, n=8):
    """Clear plastic with the light from up left."""
    nx, ny = relief(R, edge, r)
    v = -(ny * 0.75 + nx * 0.45) + grain
    R.cuts(doc, layer, v, edge, [-0.6 + 1.15 * (i + 1) / n for i in range(n - 1)], ramp([mix(col, "#FFFFFF", 0.72), mix(col, "#FFFFFF", 0.3), col, mix(col, "#14001E", 0.35)], n))
    R.put(doc, layer, np.minimum(edge - r * 0.2, -v - 0.50), "#FFFFFF")
    R.put(doc, layer, np.minimum(np.minimum(edge - r * 0.10, r * 0.2 - edge), v - 0.45), mix(col, "#FFFFFF", 0.4))


def stone(d, x, y, r, col, rot, large=False):
    """A cut stone. A large one shows its crown, its table and the light inside."""
    dk, lt, wh = mix(col, "#000000", 0.6), mix(col, "#FFFFFF", 0.5), mix(col, "#FFFFFF", 0.88)
    o = [(x + r * math.cos(rot + TAU * i / 8), y + r * math.sin(rot + TAU * i / 8)) for i in range(8)]
    q = [(x + r * 0.52 * math.cos(rot + TAU * (i + 0.5) / 8), y + r * 0.52 * math.sin(rot + TAU * (i + 0.5) / 8)) for i in range(8)]
    d.add("Stones", Shape(circle(x, y, r * 1.06), fill=dk))
    lo, hi = Path(), Path()
    for i in range(8):
        a = rot + TAU * (i + 0.5) / 8
        f = math.cos(a + 2.2)
        tri = (o[i], o[(i + 1) % 8], q[i])
        if f > 0.35 or i % 4 == 1:
            hi.M(*tri[0]).L(*tri[1]).L(*tri[2]).Z()
        elif f > -0.5:
            lo.M(*tri[0]).L(*tri[1]).L(*tri[2]).Z()
    if large:                                             # a big one shows its cut: crown, girdle, table, light inside
        for i in range(16):
            a0, a1 = rot + TAU * i / 16, rot + TAU * (i + 1) / 16
            f = 0.5 + 0.5 * math.cos(a0 + 2.2) * (1 if i % 2 else 0.35) + (0.25 if i % 5 == 0 else 0)
            c = mix(mix(col, "#000000", 0.62), mix(col, "#FFFFFF", 0.80), min(1, max(0, f)))
            q0, q1 = (x + r * 0.60 * math.cos((a0 + a1) / 2), y + r * 0.60 * math.sin((a0 + a1) / 2)), None
            d.add("Stones", Shape(polygon([(x + r * math.cos(a0), y + r * math.sin(a0)), (x + r * math.cos(a1), y + r * math.sin(a1)), q0]), fill=c))
        for i in range(8):
            a0, a1, am = rot + TAU * (i - 0.5) / 8, rot + TAU * (i + 0.5) / 8, rot + TAU * i / 8
            f = 0.5 + 0.5 * math.cos(am + 0.4 + (i % 3))
            p = [(x + r * w * math.cos(b), y + r * w * math.sin(b)) for w, b in ((0.64, a0 + 0.2), (0.93, am), (0.64, a1 - 0.2), (0.42, am))]
            d.add("Stones", Shape(polygon(p), fill=mix(mix(col, "#000000", 0.45), mix(col, "#FFFFFF", 0.72), f)))
        T = [(x + r * 0.46 * math.cos(rot + TAU * (i + 0.5) / 8), y + r * 0.46 * math.sin(rot + TAU * (i + 0.5) / 8)) for i in range(8)]
        d.add("Stones", Shape(polygon(T), fill=mix(col, "#FFFFFF", 0.30)))
        for i in range(8):
            if i % 3 != 1:
                d.add("Stones", Shape(polygon([T[i], T[(i + 1) % 8], (x, y)]), fill=mix(mix(col, "#000000", 0.35), mix(col, "#FFFFFF", 0.6), (0.9, 0, 0.35, 0.65, 0, 0.1, 1.0, 0)[i])))
        d.add("Stones", Shape(polygon([T[4], T[5], (x - r * 0.12, y - r * 0.12)]), fill="#FFFFFF"))
        d.add("Stones", Shape(ellipse(x - r * 0.52, y - r * 0.58, r * 0.16, r * 0.07, -0.75), fill="#FFFFFF"))
        return
    if lo.cmds:
        d.add("Stones", Shape(lo, fill=col))
    d.add("Stones", Shape(hi, fill=lt))
    d.add("Stones", Shape(polygon(q), fill=mix(col, "#FFFFFF", 0.22)))
    d.add("Stones", Shape(polygon([q[k % 8] for k in (3, 4, 5)] + [(x, y)]), fill=wh))


def pave(R, d, polys, holes, gap, col_of, rng, big=0, loose=1.0):
    """Stones set along the edge, then along lines further and further in; first the large ones, last small ones where a gap is left."""
    e = R.sdf(polys)
    if holes:
        e = np.minimum(e, -R.sdf(holes))
    at = lambda j: (R.W / 2 + R.X[j] * R.m, R.H / 2 + R.Y[j] * R.m)
    kept, free = [], e.copy()

    def block(X, Y, w):
        """Nothing else may lie there."""
        x, y = (X - R.W / 2) / R.m, (Y - R.H / 2) / R.m
        q = R.window(x, y, w + gap * 1.3)
        free[q.at] = np.minimum(free[q.at], np.hypot(q.X - x, q.Y - y) - w)
    if big:
        E = e.copy()
        for q in range(big):
            j = np.unravel_index(np.argmax(E), E.shape)
            w = min(float(E[j]) * 0.80, 0.19 * (1 - 0.05 * min(q, 12)))
            if w < gap * 0.72:
                break
            X, Y = at(j)
            stone(d, X, Y, w * R.m, col_of(q % 3 + 1), rng.uniform(0, 0.8), True)
            kept.append((X, Y))
            E = np.minimum(E, np.hypot(R.X - R.X[j], R.Y - R.Y[j]) - w - gap * 0.55)
            e = np.minimum(e, np.hypot(R.X - R.X[j], R.Y - R.Y[j]) - w - 0.004)
        free = np.minimum(free, e)
    near = {}
    cell = gap * R.m
    k = 0
    while k < 40:
        rings = _over(e, gap * (0.55 + k * 0.93))
        if not rings:
            break
        for r in rings:
            r = np.array(r + [r[0]])
            cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r, axis=0).T))])
            n = max(1, int(cum[-1] * R.u / gap))
            for t in np.linspace(0, cum[-1], n, endpoint=False):
                X, Y = R.back[0] + np.interp(t, cum, r[:, 0]) * R.s, R.back[1] + np.interp(t, cum, r[:, 1]) * R.s
                i, j = int(X // cell), int(Y // cell)
                if any((X - a) ** 2 + (Y - b) ** 2 < (cell * 0.86) ** 2 for p in (i - 1, i, i + 1) for q in (j - 1, j, j + 1) for a, b in near.get((p, q), ())):
                    continue
                near.setdefault((i, j), []).append((X, Y))
                kept.append((X, Y))
                block(X, Y, gap * 0.47)
                z, c = rng.random(), col_of(k)
                if z < 0.045 * loose:                                         # it has come off: only the glue is left
                    d.add("Stones", Shape(circle(X, Y, cell * 0.40), stroke=mix(c, "#000000", 0.55), width=cell * 0.09))
                    continue
                w = cell * 0.05 * loose
                stone(d, X + rng.uniform(-w, w), Y + rng.uniform(-w, w), cell * 0.455, mix(c, "#000000", 0.30 if z < 0.13 else 0.0), rng.uniform(0, 0.8), cell * 0.455 > R.m * 0.045)
        k += 1
    for _ in range(700):
        j = np.unravel_index(np.argmax(free), free.shape)
        w = min(float(free[j]), gap * 0.40)
        if w < gap * 0.17:
            break
        X, Y = at(j)
        stone(d, X, Y, w * R.m * 0.95, mix(col_of(9), "#FFFFFF", 0.15), 0.2)
        block(X, Y, w)
    return kept
