"""Isometric pixel art from solids: every pixel looks along (1, 1, 1) for the nearest surface, so things always stand properly
in front of and behind each other. Two pixels across for one down, dark outlines, three tones to a colour, cast shadows.
World units are pixels: x runs down to the right, y down to the left, z up. A floor tile is 16 x 16 and shows 32 pixels wide."""
import math

import numpy as np

from .core import Shape
from .overprint import SC, _to_path, _union

T = 16


def _rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def _hex(c):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(q)))) for q in c)


def mixc(a, b, t):
    a, b = _rgb(a), _rgb(b)
    return _hex([a[i] + (b[i] - a[i]) * t for i in range(3)])


def shade(c, k):
    """Lighter (k > 0) or darker (k < 0): warm in the light, a little blue in the shade."""
    r = _rgb(c)
    if k > 0:
        return _hex([q + (w - q) * k for q, w in zip(r, (255, 253, 236))])
    m = sum(r) / 3
    r = [m + (q - m) * (1 - 0.12 * k) for q in r]                             # colours stay full as they darken
    return mixc(_hex([q * (1 + k) for q in r]), "#2A1670", -k * 0.3)


def _outline():
    """How far a heart reaches from its middle, for every direction (0 is up)."""
    t = np.linspace(0, 2 * np.pi, 1441)
    u, w = np.sin(t) ** 3, (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16 + 0.12
    a = np.arctan2(u, w)
    o = np.argsort(a)
    a, r = a[o], np.hypot(u, w)[o]
    return np.concatenate(([a[-1] - 2 * np.pi], a, [a[0] + 2 * np.pi])), np.concatenate(([r[-1]], r, [r[0]]))


_HEART = _outline()


class Pix:
    """w x h pixels; (ox, oy) is where the world's origin lies."""

    def __init__(s, w, h, ox, oy, night=None):
        s.w, s.h, s.ox, s.oy = w, h, ox, oy
        s.clip = None
        s.night = night                                                       # None, or (colour, how much) laid over everything that does not shine
        s.D = np.full((h, w), -1e9)
        s.C = np.full((h, w), -1, np.int32)                                   # colour number
        s.O = np.zeros((h, w), np.int32)                                      # which object
        s.P = np.zeros((h, w), np.int32)                                      # which part
        s.F = np.zeros((h, w), np.int8)                                       # 0 top, 1 left, 2 right
        jj, ii = np.mgrid[0:h, 0:w]
        X, Y = ii + 0.5 - ox, jj + 0.5 - oy
        s.X0, s.Y0 = Y + X / 2, Y - X / 2
        s.cols, s.ix, s.lit = [], {}, []
        s.oid, s.pid = 0, 0
        s.line = {0: False}
        s.cast = True
        s.heads = []                                                          # (object, column, row): the top of everybody's head
        s.lamps = []                                                          # (x, y, z, how far): pools of light in the night
        s.bright = set()                                                      # parts that no shadow falls on
        s.plain = set()                                                       # parts without a light along their edges
        lo = int(min(s.X0.min(), s.Y0.min())) - 260
        hi = int(max(s.X0.max(), s.Y0.max())) + 260
        s.lo, s.hf = lo, np.full((hi - lo, hi - lo), -99.0, np.float32)

    # ---- colours
    def col(s, c, shine=False):
        k = (c, shine)
        if k not in s.ix:
            s.ix[k] = len(s.cols)
            s.cols.append(c)
            s.lit.append(shine)
        return s.ix[k]

    def tones(s, c, shine=False):
        if isinstance(c, tuple):
            return tuple(s.col(q, shine) for q in c)
        if shine:
            return (s.col(c, True),) * 3
        return s.col(shade(c, 0.24)), s.col(c), s.col(shade(c, -0.24))

    def obj(s, line=True):
        """What follows is one thing, with a dark line round it."""
        s.oid += 1
        s.line[s.oid] = line
        return s.oid

    # ---- solids
    def _window(s, x0, y0, z0, x1, y1, z1):
        a, b = int(math.floor(x0 - y1 + s.ox)) - 1, int(math.ceil(x1 - y0 + s.ox)) + 1
        c, d = int(math.floor((x0 + y0) / 2 - z1 + s.oy)) - 1, int(math.ceil((x1 + y1) / 2 - z0 + s.oy)) + 1
        a, b, c, d = max(0, a), min(s.w, b), max(0, c), min(s.h, d)
        return (slice(c, d), slice(a, b)) if a < b and c < d else None

    def _lay(s, W, hit, t, face, c, tex, shine):
        """Put what was hit into the picture where nothing is nearer."""
        s.pid += 1
        hit = hit & (t > s.D[W] + 1e-6)
        if s.clip:                                                            # nothing past the edge of the block
            x_, y_ = s.X0[W] + t, s.Y0[W] + t
            hit = hit & (x_ >= s.clip[0]) & (y_ >= s.clip[1]) & (x_ <= s.clip[2]) & (y_ <= s.clip[3])
        if not hit.any():
            return
        tn = np.array(s.tones(c, shine), np.int32)
        col = tn[face]
        if tex:
            x, y = s.X0[W] + t, s.Y0[W] + t
            s.at = (x, y, t)
            u = np.where(face == 0, x, np.where(face == 1, x, y))
            v = np.where(face == 0, y, t)
            col = tex(face, np.floor(u + 1e-6).astype(int), np.floor(v + 1e-6).astype(int), col, s)
            hit = hit & (col >= 0)
        for A, B in ((s.D, t), (s.C, col), (s.F, face)):
            A[W][hit] = B[hit]
        s.O[W][hit] = s.oid
        s.P[W][hit] = s.pid

    def _stamp(s, x0, y0, x1, y1, z, mask=None):
        if not s.cast:
            return
        n = s.hf.shape[0]
        a, b, c, d = [int(round(q)) - s.lo for q in (x0, x1, y0, y1)]
        a, b, c, d = max(0, a), min(n, max(b, a + 1)), max(0, c), min(n, max(d, c + 1))
        if a < b and c < d:
            if mask is None:
                np.maximum(s.hf[a:b, c:d], z, out=s.hf[a:b, c:d])
            else:
                gx, gy = np.mgrid[a:b, c:d]
                m = mask(gx + s.lo + 0.5, gy + s.lo + 0.5)
                s.hf[a:b, c:d][m] = np.maximum(s.hf[a:b, c:d][m], z)

    def box(s, x, y, z, w, d, h, c, tex=None, shine=False):
        """A block from (x, y, z), w along x, d along y, h high. c: one colour, or (top, left, right)."""
        s._stamp(x, y, x + w, y + d, z + h)
        W = s._window(x, y, z, x + w, y + d, z + h)
        if not W:
            return
        X, Y = s.X0[W], s.Y0[W]
        tx, ty, tz = x + w - X, y + d - Y, np.full(X.shape, float(z + h))
        t = np.minimum(np.minimum(tx, ty), tz)
        lo = np.maximum(np.maximum(x - X, y - Y), z)
        face = np.where(tz <= t, 0, np.where(ty <= t, 1, 2)).astype(np.int8)
        s._lay(W, t > lo, t, face, c, tex, shine)

    def solid(s, planes, bb, c, tex=None, shine=False, faces=None, shadow=True):
        """A convex solid: planes (nx, ny, nz, d) with n.p <= d, inside the box bb. faces: tone for each plane."""
        x0, y0, z0, x1, y1, z1 = bb
        if shadow:
            s._stamp(x0 + 1, y0 + 1, x1 - 1, y1 - 1, z0 + (z1 - z0) * 0.7)
        W = s._window(*bb)
        if not W:
            return
        X, Y = s.X0[W], s.Y0[W]
        hi, lo = np.full(X.shape, 1e9), np.full(X.shape, -1e9)
        face = np.zeros(X.shape, np.int8)
        ok = np.ones(X.shape, bool)
        for i, (a, b, e, d) in enumerate(planes):
            k = a + b + e
            r = d - a * X - b * Y
            if abs(k) < 1e-9:
                ok &= r >= 0
            elif k > 0:
                q = r / k
                m = q < hi
                hi = np.where(m, q, hi)
                f = faces[i] if faces else (0 if e > 0.6 * max(abs(a), abs(b), 1e-9) else 1 if b > a else 2)
                face = np.where(m, f, face).astype(np.int8)
            else:
                lo = np.maximum(lo, r / k)
        s._lay(W, ok & (hi > lo), hi, face, c, tex, shine)

    def ball(s, x, y, z, rx, ry, rz, c, tex=None, shine=False, cut=None, tones=None):
        """An egg. cut(x, y, z) keeps a part of it. tones: how high the light stands before a tone changes."""
        s._stamp(x - rx, y - ry, x + rx, y + ry, z + rz * 0.4, lambda a, b: ((a - x) / rx) ** 2 + ((b - y) / ry) ** 2 < 0.8)
        W = s._window(x - rx, y - ry, z - rz, x + rx, y + ry, z + rz)
        if not W:
            return
        X, Y = (s.X0[W] - x) / rx, (s.Y0[W] - y) / ry
        a = 1 / rx ** 2 + 1 / ry ** 2 + 1 / rz ** 2
        b = X / rx + Y / ry - z / rz ** 2
        e = X * X + Y * Y + (z / rz) ** 2 - 1
        q = b * b - a * e
        hit = q > 0
        t = (-b + np.sqrt(np.maximum(q, 0))) / a
        px, py, pz = s.X0[W] + t, s.Y0[W] + t, t
        if cut:
            hit &= cut(px, py, pz)
        nx, ny, nz = (px - x) / rx, (py - y) / ry, (pz - z) / rz
        L = -0.42 * nx + 0.3 * ny + 0.85 * nz
        hi, lo = tones or (0.62, 0.12)
        face = np.where(L > hi, 0, np.where(L > lo, 1, 2)).astype(np.int8)
        s._lay(W, hit, t, face, c, tex, shine)

    def tube(s, x, y, z, r, h, c, tex=None, shine=False, r2=None):
        """A standing cylinder, or a cone when r2 is the radius at the top."""
        r2 = r if r2 is None else r2
        s._stamp(x - r, y - r, x + r, y + r, z + h * (1 if r2 >= r * 0.7 else 0.6), lambda a, b: (a - x) ** 2 + (b - y) ** 2 < (max(r * 0.5, r2)) ** 2 + 0.5)
        R = max(r, r2)
        W = s._window(x - R, y - R, z, x + R, y + R, z + h)
        if not W:
            return
        X, Y = s.X0[W] - x, s.Y0[W] - y
        k = (r2 - r) / h
        # (X+t)^2 + (Y+t)^2 = (r + k (t - z))^2
        m = r - k * z
        a, b, e = 2 - k * k, X + Y - k * m, X * X + Y * Y - m * m
        q = b * b - a * e
        t = (-b + np.sqrt(np.maximum(q, 0))) / a
        side = (q > 0) & (t >= z) & (t <= z + h)
        top = (X + z + h) ** 2 + (Y + z + h) ** 2 <= r2 * r2
        T_ = np.where(top, z + h, t)
        nx, ny = X + t, Y + t
        n = np.maximum(1e-6, np.hypot(nx, ny))
        L = (-0.6 * nx + 0.6 * ny) / n
        face = np.where(top, 0, np.where(L > 0.55, 0, np.where(L > -0.12, 1, 2))).astype(np.int8)
        s._lay(W, side | top, T_, face, c, tex, shine)

    def emblem(s, x, y, z, r, hearts, c, wide=1.0, fat=0.5, shine=False):
        """Blown-up hearts that face us, (x, y, z) the middle of all. hearts: (u, w, size, turned) of each, in parts of r; c: a colour for each or one for all."""
        W = s._window(x - r * 1.5, y - r * 1.5, z - r * 1.7, x + r * 1.5, y + r * 1.5, z + r * 1.7)
        if not W or min(W[0].stop - W[0].start, W[1].stop - W[1].start) < 2:
            return
        if s.cast:
            s._stamp(x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7, z + r * 0.4, lambda a, b: abs((a - x) + (b - y)) < r * 0.5)
        X, Y = s.X0[W], s.Y0[W]
        t = (x + y - X - Y) / 2                                               # the upright plane through the middle, across our view
        U, V = ((X - Y) - (x - y)) / 1.4142 / r / wide, (t - z) / r
        A, R = _HEART
        for i, (u, w, k, a) in enumerate(hearts):
            p, q = (U - u) / k, (V - w) / k
            ca, sa = np.cos(a), np.sin(a)
            p, q = p * ca - q * sa, p * sa + q * ca
            rho = np.hypot(p, q) / np.interp(np.arctan2(p, q), A, R)
            hit = rho < 1
            b = np.sqrt(np.maximum(0, 1 - rho ** 2.4)) * fat * k * r
            gy, gx = np.gradient(b)
            n = np.sqrt(gx * gx + gy * gy + 1)
            L = (0.42 * gx + 0.62 * gy + 0.66) / n                            # light from above, a little from the left
            face = np.where(L > 0.8, 0, np.where(L > 0.3, 1, 2)).astype(np.int8)
            s._lay(W, hit, t + b * 0.7, face, c[i] if isinstance(c, list) else c, None, shine)
            s.plain.add(s.pid)
            s.bright.add(s.pid)

    def arch(s, x, y, z, R, w, cols):
        """Bands of colour in half circles, one inside the other, standing across our view; (x, y, z) the middle of its foot."""
        W = s._window(x - R, y - R, z, x + R, y + R, z + R)
        if not W:
            return
        X, Y = s.X0[W], s.Y0[W]
        t = (x + y - X - Y) / 2
        U, V = ((X - Y) - (x - y)) / 1.4142, t - z
        r = np.hypot(U, V)
        for i, c in enumerate(cols):
            q = (R - i * w - r) / w                                           # 0 at the outer edge of a band, 1 at the inner
            hit = (V >= 0) & (q >= 0) & (q < 1)
            face = np.where(q < 0.26, 0, np.where(q < 0.78, 1, 2)).astype(np.int8)          # light on the outer side all the way round
            s._lay(W, hit, t + 3 * np.sqrt(np.maximum(0, 1 - (2 * q - 1) ** 2)), face, c, None, False)
            s.plain.add(s.pid)
            s.bright.add(s.pid)

    def gable(s, x, y, z, w, d, h, c, along="x", wall=None, over=2, tex=None):
        """A pitched roof on a w x d house; the ridge runs along x or y. wall: colour of the gable ends."""
        o = over
        for q in range(8):                                                    # what throws the shadow: steps up to the ridge
            t0, t1 = q / 16, 1 - q / 16
            if along == "x":
                s._stamp(x, y + d * t0, x + w, y + d * t1, z + h * q / 8 - 2)
            else:
                s._stamp(x + w * t0, y, x + w * t1, y + d, z + h * q / 8 - 2)
        if along == "x":
            k = h / (d / 2)
            if wall:
                s.solid([(0, k, 1, k * (y + d) + z), (0, -k, 1, -k * y + z), (1, 0, 0, x + w), (-1, 0, 0, -x), (0, 0, -1, -z)], (x, y, z, x + w, y + d, z + h), wall, faces=[1, 1, 2, 2, 0], shadow=False)
            for e in (3,):
                s.solid([(0, k, 1, k * (y + d) + z + e), (0, -k, 1, -k * y + z + e), (1, 0, 0, x + w + o), (-1, 0, 0, -x + o), (0, 0, -1, -(z - k * o)), (0, 1, 0, y + d + o), (0, -1, 0, -y + o)], (x - o, y - o, z - k * o, x + w + o, y + d + o, z + h + e), c, tex, faces=[1, 0, 2, 2, 0, 1, 1], shadow=False)
        else:
            k = h / (w / 2)
            if wall:
                s.solid([(k, 0, 1, k * (x + w) + z), (-k, 0, 1, -k * x + z), (0, 1, 0, y + d), (0, -1, 0, -y), (0, 0, -1, -z)], (x, y, z, x + w, y + d, z + h), wall, faces=[1, 1, 1, 1, 0], shadow=False)
            for e in (3,):
                s.solid([(k, 0, 1, k * (x + w) + z + e), (-k, 0, 1, -k * x + z + e), (0, 1, 0, y + d + o), (0, -1, 0, -y + o), (0, 0, -1, -(z - k * o)), (1, 0, 0, x + w + o), (-1, 0, 0, -x + o)], (x - o, y - o, z - k * o, x + w + o, y + d + o, z + h + e), c, tex, faces=[2, 0, 1, 1, 0, 2, 2], shadow=False)

    # ---- the picture
    def finish(s, shadow=0.3, line="#1A1230", rim=True, sky=None):
        """Shadows, outlines and lights. Gives colours as an array of numbers into s.out."""
        h, w = s.h, s.w
        C = s.C.copy()
        hit = C >= 0
        if shadow:
            sh = np.zeros((h, w), bool)
            X, Y, Z = s.X0 + s.D, s.Y0 + s.D, s.D
            n = s.hf.shape[0]
            K = hit & (s.F != 2)
            if s.bright:
                K &= ~np.isin(s.P, list(s.bright))
            a, b, z = X[K] + 0.0, Y[K] + 0.0, Z[K]
            f = s.F[K]
            b = b + (f == 1) * 1.2
            r = np.zeros(len(a), bool)
            for q in range(1, 46):
                t = q * 1.6
                i = np.clip((a - t).astype(int) - s.lo, 0, n - 1)
                j = np.clip((b + t).astype(int) - s.lo, 0, n - 1)
                r |= s.hf[i, j] > z + t * 1.75 + 1.2
            sh[K] = r
            q = np.pad(sh | (hit & (s.F == 2) & False), 2).astype(int)        # an even edge: a pixel goes with most of those round it
            q = sum(q[2 + a:h + 2 + a, 2 + b:w + 2 + b] for a in (-1, 0, 1) for b in (-2, -1, 0, 1, 2))
            sh = (sh & (q >= 6)) | (~sh & (q >= 9) & hit & (s.F != 2))
        else:
            sh = np.zeros((h, w), bool)
        # lines: where another thing begins behind
        D, O, P, F = s.D, s.O, s.P, s.F
        ln = np.array([s.line.get(i, False) for i in range(s.oid + 1)])
        mine = ln[O] & hit
        L1, L2, L3 = np.zeros((h, w), bool), np.zeros((h, w), bool), np.zeros((h, w), bool)
        for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            A = (slice(max(0, -dj), h - max(0, dj)), slice(max(0, -di), w - max(0, di)))
            B = (slice(max(0, dj), h - max(0, -dj)), slice(max(0, di), w - max(0, -di)))
            od = O[A] != O[B]
            near = (D[A] > D[B] + 0.6) | (~mine[B] & (D[A] > D[B] - 1.1)) | (mine[B] & (np.abs(D[A] - D[B]) <= 0.6) & (O[A] > O[B]))
            L1[A] |= mine[A] & od & near
            same = ~od & hit[A] & mine[A]
            L2[A] |= same & (P[A] != P[B]) & (D[A] > D[B] + 1.7)
            if (dj, di) != (-1, 0):
                L3[A] |= same & (P[A] == P[B]) & (F[A] == 0) & (F[B] != 0) & (np.abs(D[A] - D[B]) < 1.7)
        if s.plain:
            L3 &= ~np.isin(P, list(s.plain))
        s.out, key = [], {}

        def new(c):
            if c not in key:
                key[c] = len(s.out)
                s.out.append(c)
            return key[c]
        R = np.full((h, w), -1, np.int32)
        glow = np.zeros((h, w), bool)
        if s.night and s.lamps:
            X, Y, Z = s.X0 + D, s.Y0 + D, D
            jj, ii = np.mgrid[0:h, 0:w]
            for a, b, c, r in s.lamps:
                q = ((X - a) ** 2 + (Y - b) ** 2 + (Z - c) ** 2) / r ** 2
                glow |= hit & ((q < 0.55) | ((q < 0.8) & ((ii + jj) % 2 == 0)) | ((q < 1) & (ii % 2 == 0) & (jj % 2 == 0)))
        code = C * 32 + glow * 16 + sh * 1 + (L1 * 8 | (L2 & ~L1) * 4 | (L3 & ~L1 & ~L2 & rim) * 2)
        for k in np.unique(code[hit]):
            q = int(k)
            c, m = s.cols[q // 32], q % 32
            lit = s.lit[q // 32]
            if m & 8:
                c = mixc(c, line, 0.86)
            elif m & 4:
                c = mixc(c, line, 0.45)
            elif m & 2 and not lit:
                c = shade(c, 0.3)
            if m & 1 and not lit and not m & 8:
                c = mixc(shade(c, -shadow), line, 0.1)
            if s.night and not (lit and not m & 12):
                n_, a_ = s.night
                if m & 16:
                    n_, a_ = mixc(n_, "#FFD890", 0.75), a_ * 0.8
                A_, B_ = _rgb(c), _rgb(n_)
                c = _hex([(A_[z] * B_[z] / 255) * a_ + A_[z] * (1 - a_) for z in range(3)])
            R[(code == k) & hit] = new(c)
        s.R = R
        return R

    def draw(s, doc, layer, cell, x0=0.0, y0=0.0):
        """Every colour as one shape. Colours that lie inside others are laid over them, so no gap can show."""
        R = s.R
        n = np.bincount(R[R >= 0].ravel(), minlength=len(s.out))
        PX, PY = ([int(round((o + q * cell) * SC)) for q in range(z + 1)] for o, z in ((x0, R.shape[1]), (y0, R.shape[0])))
        e = max(1, int(cell * SC * 0.03))                                     # a hair larger, so pixels that meet at a corner really join
        for k in np.argsort(-n):
            if not n[k]:
                continue
            d = np.diff(np.pad((R == k).astype(np.int8), ((0, 0), (1, 1))), axis=1)          # 1 where a run begins, -1 where it ends
            J, A = np.nonzero(d == 1)
            B = []
            for j, a, b in zip(J.tolist(), A.tolist(), np.nonzero(d == -1)[1].tolist()):
                xa, xb, ya, yb = PX[a] - e, PX[b] + e, PY[j] - e, PY[j + 1] + e
                B.append([(xa, ya), (xb, ya), (xb, yb), (xa, yb)])
            c = s.out[k]
            doc.add(layer, Shape(_to_path(_union(B)), fill=c, stroke=c, width=cell * 0.03, join="miter", evenodd=True))


# ---------------------------------------------------------------- writing on walls
def text_cells(text, big=False):
    """The pixels of a word, (0, 0) at its lower left."""
    if not big:
        return _cells(text)
    from .pixelfont import G
    out, x = set(), 0
    for ch in text.upper():
        g = G.get(ch, G[" "])
        for r, row in enumerate(g):
            for q, b in enumerate(row):
                if b == "1":
                    out.add((x + q, 6 - r))
        x += 7 if ch == "F" else 6                                            # room after an F, or on a slope it closes to a P
    return out


def width(text, big=False):
    return 6 * len(text) - 1 + text.upper()[:-1].count("F") if big else 4 * len(text) - 1


def picture(p, face, u0, v0, rows, pal, shine=()):
    """A texture from rows of letters (the top row first), its lower left at (u0, v0). A letter that pal lacks leaves the wall as it is."""
    h = len(rows)
    w = max(len(r) for r in rows)
    A = np.full((h, w), -2, np.int32)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in pal:
                A[h - 1 - j, i] = p.col(pal[ch], ch in shine)

    def tex(f, u, v, col, s):
        i = (u - int(u0)) if face == 1 else (int(u0) - u) if face == 2 else u - int(u0)
        j = v - int(v0)
        m = (f == face) & (i >= 0) & (i < w) & (j >= 0) & (j < h)
        q = A[np.clip(j, 0, h - 1), np.clip(i, 0, w - 1)]
        return np.where(m & (q > -2), q, col)
    return tex


def letters(cells, w, h, fg="#", bg="."):
    """Rows for picture() from a set of pixels."""
    return ["".join(fg if (i, h - 1 - j) in cells else bg for i in range(w)) for j in range(h)]


SMALL = {"A": "010101111101101", "B": "110101110101110", "C": "011100100100011", "D": "110101101101110", "E": "111100110100111", "F": "111100110100100", "G": "011100101101011", "H": "101101111101101", "I": "111010010010111", "J": "001001001101010", "K": "101101110101101", "L": "100100100100111", "M": "101111111101101", "N": "110101101101101", "O": "010101101101010", "P": "110101110100100", "Q": "010101101110011", "R": "110101110101101", "S": "011100010001110", "T": "111010010010010", "U": "101101101101111", "V": "101101101101010", "W": "101101111111101", "X": "101101010101101", "Y": "101101010010010", "Z": "111001010100111", "0": "111101101101111", "1": "010110010010111", "2": "110001010100111", "3": "110001010001110", "4": "101101111001001", "5": "111100110001110", "6": "011100111101111", "7": "111001010010010", "8": "111101111101111", "9": "111101111001110", " ": "0" * 15, "!": "010010010000010", "?": "110001010000010", "+": "000010111010000", "-": "000000111000000", ".": "000000000000010", "&": "010101010101011", "'": "010010000000000"}


def _cells(text):
    out = set()
    for n, ch in enumerate(text.upper()):
        g = SMALL.get(ch, SMALL[" "])
        for q, b in enumerate(g):
            if b == "1":
                out.add((n * 4 + q % 3, 4 - q // 3))
    return out
