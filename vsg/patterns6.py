"""Seamless patterns after the later references (own designs):
  stem_leaves    - straight stems with paired leaves, pods, buds and half moons, mid-century colours
  swirl_blooms   - cut paper blooms with a spiral in the middle
  paisley_party  - nested sixties drops with beads and scallops
  seventies_overprint - rounded frames, discs and bars printed over each other in see-through inks
  wiggle_scraps  - small outlined paper scraps, all different"""
import math

import pyclipper as pc

from .core import Doc, luminance, mix
from .geoart import AND, SUB, _clip, _page, _rot
from .geoart12 import Kit
from .geoart14 import TAU, WHITE, pen, smooth
from .geoart16 import _colors
from .geoart20 import _merge
from .geoart5 import _off
from .overprint import SC

TAGS = ["seamless", "pattern", "wallpaper", "fabric", "textile", "wrapping paper", "retro"]


def _thin(path, tol):
    """The same outline without the points that lie on it anyway (none moves the edge by more than tol)."""
    import numpy as np
    out, run = [], []

    def flush():
        if len(run) < 5:
            out.extend(run)
            return
        P = np.array([c[1:] for c in run])
        keep = np.zeros(len(P), bool)
        far = int(np.argmax(((P - P[0]) ** 2).sum(1)))                          # a closed ring: split it at its far end
        keep[[0, far, -1]] = True
        todo = [(0, far), (far, len(P) - 1)]
        while todo:
            a, b = todo.pop()
            if b - a < 2:
                continue
            A, d = P[a], P[b] - P[a]
            Q = P[a + 1:b] - A
            n = math.hypot(*d)
            D = np.abs(Q[:, 0] * d[1] - Q[:, 1] * d[0]) / n if n > 1e-9 else np.hypot(Q[:, 0], Q[:, 1])
            k = int(np.argmax(D))
            if D[k] > tol:
                k += a + 1
                keep[k] = True
                todo += [(a, k), (k, b)]
        out.extend(c for c, ok in zip(run, keep) if ok)
    for c in path.cmds:
        if c[0] == "L" or (c[0] == "M" and not run):
            run.append(c)
            continue
        flush()
        run = [c] if c[0] == "M" else []
        if c[0] != "M":
            out.append(c)
    flush()
    path.cmds = out


class _Tile:
    """Draws motifs in a square tile (units 0..1) and repeats them over the page, whole across the tile edges."""

    def __init__(self, rng, W, H, bg, ink, choices=(1, 2, 2)):
        from .params import get as params
        from .patterns import fit_reps
        self.reps = max(1, min(8, int(params().repeats))) if params().repeats else rng.choice(choices)
        self.reps = fit_reps(W, H, self.reps, bool(params().repeats))
        self.T = min(W, H) / self.reps
        self.nx, self.ny = max(1, math.ceil(W / self.T - 0.02)), max(1, math.ceil(H / self.T - 0.02))
        self.doc, self.tmp = Doc(W, H, bg), Doc(self.T, self.T, bg)
        self.tmp.layer("M")
        self.k = Kit(self.tmp, "M", ink)
        self.k.frame(0, 0, self.T, None)
        self.groups, self.back, self.n = [], [], 0

    def _new(self):
        S = next(q for n, q in self.tmp.layers if n == "M")
        out, self.n = S[self.n:], len(S)
        return list(out)

    def motif(self, back=False):
        """Everything drawn since the last call is one motif."""
        g = self._new()
        if g:
            (self.back if back else self.groups).append(g)

    def done(self):
        from .patterns import _repeat
        from .patterns4 import _wrap_groups
        for sh in {id(q): q for g in self.back + self.groups for q in g}.values():
            if not any(c[0] == "C" for c in sh.path.cmds):
                _thin(sh.path, min(self.doc.width, self.doc.height) * 3e-5)     # about a seventh of a pixel: many tiles stay a light file
        if self.back:
            _repeat(self.doc, "Background", _wrap_groups(self.back, self.T), self.T, self.nx, self.ny)
        _repeat(self.doc, "Motifs", _wrap_groups(self.groups, self.T), self.T, self.nx, self.ny)
        return self.doc


def _info(style, subject, motifs, tags, colors, bg, reps):
    from .patterns import _info as pinfo
    return pinfo(style, subject, motifs, TAGS + tags, colors, bg, reps)


class _Pack:
    """Fits outlines into a tile that wraps round, so that none touch and the space between them stays even."""

    def __init__(self, rng, gap, n=420):
        import random
        import numpy as np
        self.np, self.n, self.gap = np, n, gap
        self.rs = np.random.RandomState(random.Random(rng.random()).randrange(2 ** 31))
        self.used = np.zeros((n, n), bool)
        self.yy, self.xx = np.mgrid[0:n, 0:n]

    def _dense(self, S, step):
        """Points on the outline no further apart than step, and rows of points inside."""
        np = self.np
        S = np.asarray(S, float)
        E = np.roll(S, -1, 0)
        out = []
        for p, q in zip(S, E):
            m = max(1, int(math.hypot(*(q - p)) / step))
            out.append(p + (q - p) * (np.arange(m) / m)[:, None])
        return np.concatenate(out)

    def _inside(self, S, P):
        """Which of the points P lie in the ring S."""
        np = self.np
        c = np.zeros(len(P), bool)
        x, y = P[:, 0], P[:, 1]
        for (x0, y0), (x1, y1) in zip(S, list(S[1:]) + [S[0]]):
            if y0 == y1:
                continue
            c ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        return c

    def fit(self, S, tries=500, turn=True):
        """Looks for a free place for the ring S (round the origin). Returns (x, y, angle) or None; the place is then taken."""
        np, n = self.np, self.n
        B = self._dense(S, 1.6 / n)
        lo, hi = B.min(0), B.max(0)
        gx, gy = np.meshgrid(np.arange(lo[0], hi[0], 3.0 / n), np.arange(lo[1], hi[1], 3.0 / n))
        P = np.stack([gx.ravel(), gy.ravel()], 1)
        P = P[self._inside(S, P)] if len(P) else P
        Q = np.concatenate([B, P]) if len(P) else B
        for _ in range(max(1, tries // 50)):
            pos = self.rs.rand(50, 2)
            free = ~self.used[(pos[:, 1] * n).astype(int), (pos[:, 0] * n).astype(int)]
            pos = pos[free]
            if not len(pos):
                continue
            ang = self.rs.rand(len(pos)) * TAU if turn else np.zeros(len(pos))
            c, s = np.cos(ang)[:, None], np.sin(ang)[:, None]
            X = np.floor((Q[None, :, 0] * c - Q[None, :, 1] * s + pos[:, :1]) * n).astype(int) % n
            Y = np.floor((Q[None, :, 0] * s + Q[None, :, 1] * c + pos[:, 1:]) * n).astype(int) % n
            hit = self.used[Y, X].any(1)
            ok = np.flatnonzero(~hit)
            if len(ok):
                i = ok[0]
                self.take(X[i], Y[i])
                return float(pos[i, 0]), float(pos[i, 1]), float(ang[i])
        return None

    def take(self, X, Y):
        """Marks these cells and a rim as wide as the gap."""
        np, n = self.np, self.n
        M = np.zeros((n, n), bool)
        M[Y, X] = True
        M |= np.roll(M, 1, 0) | np.roll(M, -1, 0)
        M |= np.roll(M, 1, 1) | np.roll(M, -1, 1)
        g = max(1, int(round(self.gap * n)))
        R = M.copy()
        for q in range(8):
            a = TAU * q / 8
            for d in range(1, g + 1):
                R |= np.roll(np.roll(M, int(round(d * math.sin(a))), 0), int(round(d * math.cos(a))), 1)
        self.used |= R


# ---------------------------------------------------------------- stems
#        ground, stem, colours
STEM = [("#F7F2E2", "#1C1A17", ["#26465A", "#F0642E", "#F2D21B", "#7A8038", "#F39A90", "#A9A021"]), ("#22424A", "#F4EAD2", ["#F2A33A", "#E8563A", "#8FBFA8", "#F4EAD2", "#D98E73"]), ("#F6D9C6", "#5A1F2E", ["#C8324A", "#F28C52", "#5A1F2E", "#7FA08A", "#F6F0E2"]),
        ("#E4EADB", "#23413A", ["#2F7A5F", "#F2B632", "#E46C4C", "#23413A", "#9BC1A0"]), ("#FFC83D", "#3A1E10", ["#E2502E", "#FFF3D6", "#3A1E10", "#2E7F86", "#F58A2E"]), ("#FBE4EA", "#3A2352", ["#6B4BB0", "#F2607E", "#F6B24A", "#3A2352", "#6FBFB2"])]


def stem_leaves(rng, W, H, pal=None):
    bg, stem, cs = _colors(rng, STEM)
    t = _Tile(rng, W, H, bg, stem, (1, 1, 2))
    k = t.k
    cols = rng.choice([4, 5, 6])
    kinds = ["leaf", "split", "moon", "pod", "bud", "rib"]
    plan = rng.sample(kinds, rng.choice([2, 3]))
    if rng.random() < 0.4:
        plan = plan[:1]
    w = 1 / cols
    for i in range(cols):
        x = (i + 0.5) * w
        k.put(k.poly([(x - 0.045 * w, -0.002), (x + 0.045 * w, -0.002), (x + 0.045 * w, 1.002), (x - 0.045 * w, 1.002)]), stem)
        t.motif(back=True)
        kind = plan[i % len(plan)]
        aspect = {"leaf": 0.66, "split": 0.62, "moon": 0.52, "pod": 0.44, "bud": 0.8, "rib": 0.7}[kind]
        n = max(2, round(1 / (w * aspect)))
        n += n % 2
        h = 1 / n
        off = rng.randrange(len(cs))
        flip = 1 if i % 2 else 0
        for j in range(n):
            y = (j + 0.5 + 0.5 * flip) * h
            for s in (-1, 1):
                c = cs[(off + j * 2 + (s > 0) * 3 + i) % len(cs)]
                if c == bg:
                    c = cs[0]
                d = mix(c, stem if luminance(c) > 0.3 else WHITE, 0.24)
                L = 0.45 * w
                P = lambda pts: k.poly([(x + s * a * L, y + b * L) for a, b in pts])
                if kind in ("leaf", "split", "rib"):
                    B = P(smooth([(0.02, 0.5 * aspect), (0.16, -0.32 * aspect), (0.62, -0.92 * aspect), (0.98, -0.62 * aspect), (0.86, 0.22 * aspect), (0.42, 0.62 * aspect)], True, 14))
                    k.put(B, c)
                    if kind == "split":
                        k.put(_clip(B, P([(0.0, 0.56 * aspect), (1.05, -0.72 * aspect), (1.2, 2), (0, 2)]), AND), d)
                    elif kind == "rib":
                        R = pen(k, [(x + s * 0.02 * L, y + 0.5 * aspect * L), (x + s * 0.8 * L, y - 0.55 * aspect * L)], 0.045 * L)
                        for q in (0.3, 0.5, 0.7):
                            a, b = 0.02 + 0.78 * q, 0.5 * aspect - 1.05 * aspect * q
                            R += pen(k, [(x + s * a * L, y + b * L), (x + s * (a - 0.04) * L, y + (b - 0.42 * aspect) * L)], 0.035 * L) + pen(k, [(x + s * a * L, y + b * L), (x + s * (a + 0.36) * L, y + (b + 0.1 * aspect) * L)], 0.035 * L)
                        k.put(_clip(_merge(R), _off(B, -0.03 * L * k.U, pc.JT_ROUND), AND), bg)
                elif kind == "moon":
                    k.put(P([(0.06, -0.62 * aspect)] + [(0.06 + 0.9 * math.sin(a), -0.62 * aspect + 0.9 * (1 - 0.0) * (1 - math.cos(a)) * 0 + 0.98 * math.sin(a / 2) ** 2 * 0 + 0.62 * aspect * (1 - math.cos(a))) for a in (math.pi * q / 40 for q in range(41))]), c)
                    k.put(P([(0.06 + 0.46 * math.sin(a), 0.31 * aspect * (0 - math.cos(a))) for a in (math.pi * q / 30 for q in range(31))]), d)
                elif kind == "pod":
                    k.put(pen(k, [(x, y + 0.3 * L), (x + s * 0.3 * L, y)], 0.05 * L), stem)
                    k.put(k.ell(x + s * 0.62 * L, y - 0.08 * L, 0.34 * L, 0.34 * L), c)
                    k.put(k.ell(x + s * 0.62 * L, y - 0.08 * L, 0.2 * L), bg)
                    k.put(k.ell(x + s * 0.62 * L, y - 0.08 * L, 0.11 * L), d)
                else:
                    k.put(pen(k, [(x, y + 0.7 * L), (x + s * 0.56 * L, y + 0.18 * L)], 0.05 * L), stem)
                    c2 = cs[(off + j + 1 + (s > 0)) % len(cs)]
                    for r_ in (-0.62, 0.62):
                        k.put(k.poly([(x + s * 0.56 * L + u, y + 0.2 * L + v) for u, v in _rot(smooth([(0, 0), (0.2 * L, -0.4 * L), (0, -0.82 * L), (-0.2 * L, -0.4 * L)], True, 10), r_)]), d)
                    k.put(k.poly([(x + s * 0.56 * L + u, y + 0.22 * L + v) for u, v in smooth([(0, 0), (0.25 * L, -0.4 * L), (0, -0.92 * L), (-0.25 * L, -0.4 * L)], True, 10)]), c)
                    k.put(k.ell(x + s * 0.56 * L, y + 0.12 * L, 0.13 * L), c2 if c2 != bg else stem)
            t.motif()
    names = {"leaf": "Leaves", "split": "Two Tone Leaves", "moon": "Half Moons", "pod": "Seed Pods", "bud": "Flower Buds", "rib": "Veined Leaves"}
    return t.done(), _info("stem_leaves", "Mid Century Stems With " + names[plan[0]], ["stems", names[plan[0]].lower()] + ([names[plan[1]].lower()] if len(plan) > 1 else ["plants"]), ["mid century modern", "scandinavian", "leaf", "botanical", "stem", "kitchen", "1960s"], cs[:4], bg, t.reps)


# ---------------------------------------------------------------- blooms with a spiral
BLOOM = [("#1D5FA8", "#FFF3D8", "#D8232E", ["#C9CDD2", "#F2B51D"]), ("#F6C22E", "#FFFDF4", "#E4572E", ["#2A7F62", "#F39AB0"]), ("#C8324A", "#FFE9DC", "#1F3F78", ["#F2B51D", "#F28CA0"]), ("#EFE7D6", "#E9694C", "#FFF3D8", ["#2F6F6A", "#F0B23A"]), ("#1F3B33", "#F7B8C2", "#C2185B", ["#8FC1A0", "#F6D26B"]), ("#F7B7C8", "#FFFFFF", "#D61F69", ["#3AA17E", "#FFC94A"])]


def swirl_blooms(rng, W, H, pal=None):
    bg, petal, spin, (alt, dot) = _colors(rng, BLOOM)
    ink = mix(spin, "#101020", 0.6)
    t = _Tile(rng, W, H, bg, ink, (1, 1, 2))
    k = t.k
    n = 4
    w = 1 / n
    lobes = rng.choice([6, 7, 8])
    ears = rng.random() < 0.7

    def bloom(x, y, r, look, a, turn):
        L = lobes if look < 2 else 5
        e = rng.uniform(0.09, 0.14)
        O = [(x + r * (1 + e * abs(math.cos(L * (q / 180 * math.pi) + a)) ** 0.8 * 1.4 - e + 0.02 * math.sin(3 * q / 57 + a)) * math.cos(TAU * q / 360), y + r * (1 + e * abs(math.cos(L * (q / 180 * math.pi) + a)) ** 0.8 * 1.4 - e + 0.02 * math.sin(3 * q / 57 + a)) * math.sin(TAU * q / 360)) for q in range(0, 360, 2)]
        B = k.poly(O)
        if ears:                                                              # two leaves behind
            for s in (-0.42, 0.42):
                b = turn + s
                M = smooth([(0, 0), (0.4 * r, -0.17 * r), (0.62 * r, 0), (0.4 * r, 0.17 * r)], True, 10)
                k.put(k.poly([(x + 0.82 * r * math.cos(b) + u, y + 0.82 * r * math.sin(b) + v) for u, v in _rot(M, b)]), alt)
        k.put(B, petal)
        if look == 1:                                                         # hatched petals
            S = []
            for q in range(-8, 9):
                S += k.poly([(u + x, v + y) for u, v in _rot([(-2 * r, (q - 0.26) * 0.16 * r), (2 * r, (q - 0.26) * 0.16 * r), (2 * r, (q + 0.26) * 0.16 * r), (-2 * r, (q + 0.26) * 0.16 * r)], a + 0.7)])
            k.put(_clip(_merge(S), _off(B, -0.05 * r * k.U, pc.JT_ROUND), AND), alt)
            k.put(k.ell(x, y, 0.56 * r), petal)
        turns = 2.05
        s = 1 if look != 1 else -1
        W_ = 0.115 * r                                                        # the spiral thins out to its end
        A = [(q / 120 * turns * TAU, 0.055 * r + 0.41 * r * (q / 120) ** 0.9) for q in range(121)]
        wd = lambda q: W_ * (0.95 if q < 100 else 0.95 * max(0.08, 1 - ((q - 100) / 20) ** 2)) * 0.62
        O1 = [(x + (R + wd(q)) * math.cos(s * b + a), y + (R + wd(q)) * math.sin(s * b + a)) for q, (b, R) in enumerate(A)]
        I1 = [(x + max(0.0, R - wd(q)) * math.cos(s * b + a), y + max(0.0, R - wd(q)) * math.sin(s * b + a)) for q, (b, R) in enumerate(A)]
        k.put(_merge(k.poly(O1 + I1[::-1]) + k.ell(x + 0.055 * r * math.cos(a), y + 0.055 * r * math.sin(a), 0.085 * r)), spin)
        t.motif()
    for i in range(n):
        for j in range(n):
            x, y = (i + 0.5) * w, (j + 0.25 + 0.5 * (i % 2)) * w
            look = 1 if (i + 2 * j) % 4 == 1 else 0
            bloom(x, y, 0.43 * w * rng.uniform(0.95, 1.04), look, rng.uniform(0, TAU), rng.choice([0.62, 2.52, 3.76, 5.66]))
            for q in range(3):
                a = TAU * q / 3 + 0.5
                k.put(k.ell(x + 0.035 * w * math.cos(a), (y + 0.5 * w) % 1 + 0.035 * w * math.sin(a), 0.017 * w), dot)
            t.motif(back=True)
    return t.done(), _info("swirl_blooms", "Cut Paper Flowers With Spirals", ["swirl flowers", "leaves", "dots"], ["flower", "floral", "spiral", "cut paper", "mid century modern", "bold", "japanese style", "daisy"], [petal, spin, alt], bg, t.reps)


# ---------------------------------------------------------------- drops
DROP = [("#FF6C94", ["#9A34B8", "#FF9526", "#A8AE2C", "#FFE0D2", "#FF6A21"]), ("#12676E", ["#F2A32E", "#E9482F", "#F7E7C6", "#5FB6A4", "#F28A9C"]), ("#F6B51E", ["#D9315A", "#FFF1D2", "#F06A1E", "#1E7F86", "#7C2A78"]), ("#3B1A66", ["#FF5C8F", "#FFB02E", "#2FB8B0", "#F9E6D8", "#B05CE0"]), ("#F7E6CF", ["#D8452E", "#F29A2E", "#2E6F62", "#8C2F4E", "#F5C35A"])]


def _drop_shapes(look):
    """One paisley about 1 in radius, tail up and to the left, as a list of layers (each a list of rings in units) from the outside in.
    Every layer is the one before it, moved inwards by an even step, so nothing can stick out at the tail."""
    U = 60000.0
    P = lambda pts: [(int(x * U), int(y * U)) for x, y in pts]
    back = lambda R: [[(x / U, y / U) for x, y in r] for r in R]
    off = lambda R, d, j=pc.JT_ROUND: _offs(R, d * U, j)
    # the drop: discs along a line that curls over, ever smaller towards the tip
    line, x, y, n = [], 0.0, 0.0, 240
    for i in range(n + 1):
        t = i / n
        line.append((x, y, t))
        a = -math.pi / 2 + 0.34 - 2.1 * t ** 1.55
        x, y = x + 1.62 / n * math.cos(a), y + 1.62 / n * math.sin(a)
    wide = lambda t: 0.74 * (1 - t ** 1.45) ** 1.3 + 0.004
    disc = lambda u, v, r, m=110: P([(u + r * math.cos(TAU * i / m), v + r * math.sin(TAU * i / m)) for i in range(m)])
    L, R = [], []
    for i, (u, v, t) in enumerate(line):                                      # its two sides
        q, p = line[min(n, i + 1)], line[max(0, i - 1)]
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        tx, ty = (q[0] - p[0]) / d, (q[1] - p[1]) / d
        w = wide(t)
        g = max(-0.995, min(0.995, (wide(q[2]) - wide(p[2])) / d))            # where the discs of falling size touch their common edge
        h = math.sqrt(1 - g * g)
        for z, S_ in ((-1, L), (1, R)):
            S_.append((u + w * (-g * tx + z * h * ty), v + w * (-g * ty - z * h * tx)))
    drop = pc.SimplifyPolygons([P(L + R[::-1])], pc.PFT_NONZERO)
    c = pc.Pyclipper()
    c.AddPaths(drop + [disc(0, 0, wide(0))], pc.PT_SUBJECT, True)
    drop = c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)
    drop = off(off(drop, 0.05), -0.05)                                        # soft where body and tail meet
    main = lambda S: [max(S, key=lambda r: abs(pc.Area(r)))] if S else []
    inner = lambda d: main(off(drop, -d))
    if look in ("beads", "fan"):
        ring = off(drop, 0.02 if look == "beads" else -0.02)[0]
        size = [0.0]
        for p, q in zip(ring, ring[1:] + ring[:1]):
            size.append(size[-1] + math.dist(p, q) / U)
        step = 0.27 if look == "beads" else 0.5
        tip = max(range(len(ring)), key=lambda i: math.dist(ring[i], (0, 0)))
        whole = size[-1]
        m = int((whole - 1.5) / step)
        S, B = [], []
        for j in range(m + 1):                                                # scallops run round the body and leave the tail free
            z = (size[tip] + 0.75 + (whole - 1.5) * j / m) % whole
            i = min(len(ring) - 1, max(0, next(q for q, g in enumerate(size) if g >= z) - 1))
            f = min(1.0, 0.55 + 0.9 * min(j, m - j) / m * 2)                  # smaller next to the tail
            u, v = ring[i][0] / U, ring[i][1] / U
            S.append(disc(u, v, (0.155 if look == "beads" else 0.27) * f, 60))
            B.append(disc(u * 1.02, v * 1.02, 0.062 * f, 40))
        c = pc.Pyclipper()
        c.AddPaths(S + drop, pc.PT_SUBJECT, True)
        outer = main(c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO))
        if look == "beads":
            return [back(outer), back(inner(0.075)), back(inner(0.23)), back(inner(0.42)), back(B)]
        return [back(outer), back(main(off(outer, -0.1))), back(inner(0.24)), back(inner(0.43))]
    if look == "nest":
        return [back(drop), back(inner(0.1)), back(inner(0.26)), back(inner(0.43))]
    return [back(drop), back(inner(0.3))]


def _offs(R, d, j):
    o = pc.PyclipperOffset(4.0, 25)
    o.AddPaths(R, j, pc.ET_CLOSEDPOLYGON)
    return o.Execute(d)


def paisley_party(rng, W, H, pal=None):
    bg, cs = _colors(rng, DROP)
    line = mix(bg, "#1A0A20", 0.45)
    t = _Tile(rng, W, H, bg, line, (1,))
    k = t.k
    shape = {q: _drop_shapes(q) for q in ("beads", "nest", "fan", "small")}
    thin = rng.random() < 0.6

    def put(P, c):
        if P:
            if thin:
                k.put(_off(P, 0.0009 * k.U, pc.JT_ROUND), line)
            k.put(P, c)

    def paisley(x, y, r, a, s, look):
        c = rng.sample(cs, 4)
        L = [k.poly(*[[(x + u, y + v) for u, v in _rot([(s * p * r, q * r) for p, q in ring], a)] for ring in layer]) for layer in shape[look]]
        for q, P in enumerate(L[:4]):
            put(P, c[q])
        if look == "beads":
            k.put(L[4], c[1])
        t.motif()
    E = {}
    for look, layers in shape.items():
        R = max(layers[0], key=len)
        for s in (1, -1):
            E[look, s] = [(s * u, v) for u, v in R[::max(1, len(R) // 100)]]
    F = _Pack(rng, 0.0095)
    r, r0 = 0.158, 0.158
    miss = 0
    while r > 0.02:                                                           # large ones first, then ever smaller ones into the gaps
        look = rng.choice(["beads", "beads", "nest", "fan"]) if r > 0.075 else rng.choice(["nest", "fan"]) if r > 0.048 else "small"
        s = rng.choice([1, -1])
        at = F.fit([(u * r, v * r) for u, v in E[look, s]], 700 if r > 0.05 else 450)
        if at is None:
            miss += 1
            if miss > 1:
                r, miss = r * 0.9, 0
            continue
        x, y, a = at
        paisley(x, y, r, a, s, look)
        if r == r0 and rng.random() < 0.45:                                   # only a few of the largest
            r *= 0.9
    for r in (0.013, 0.0095, 0.0065):                                         # dots where nothing else fits
        ring = [(r * math.cos(TAU * q / 16), r * math.sin(TAU * q / 16)) for q in range(16)]
        for _ in range(60):
            at = F.fit(ring, 200, False)
            if at is None:
                break
            put(k.ell(at[0], at[1], r), rng.choice(cs))
            t.motif()
    return t.done(), _info("paisley_party", "Psychedelic Paisley Drops", ["paisley", "drops", "beads"], ["paisley", "psychedelic", "1960s", "groovy", "hippie", "colorful", "bold", "boho"], cs[:4], bg, t.reps)


# ---------------------------------------------------------------- see-through inks
#        paper, three inks, then what they give together: 1+2, 1+3, 2+3, all
INKS = [("#F3F1E4", "#F7BC2A", "#EE7CC0", "#F2703A", "#F0593A", "#EF8A1E", "#E0457E", "#C8342E"), ("#F4EFE1", "#A9D25A", "#6CC5DC", "#F7C948", "#2E9C86", "#D9B021", "#3F9E5A", "#1D6B5A"), ("#F6EEDF", "#F5B04C", "#E98B6A", "#F6D27A", "#D8562E", "#EE8A2A", "#C9482C", "#9A2E22"),
        ("#F4F0EA", "#8ED8CC", "#F7A3BC", "#F9D873", "#A56BB8", "#5FB58A", "#F0785A", "#7A3E86"), ("#F1EBDC", "#D9C48A", "#A8BE9A", "#EFA98A", "#8C8A4A", "#C97A4A", "#8A7A5A", "#5A4632"), ("#23204A", "#4B4FC0", "#C8407E", "#E8843A", "#8A52D0", "#7C6AE8", "#F26A5A", "#FFC27A")]


def seventies_overprint(rng, W, H, pal=None):
    paper, a, b, c, ab, ac, bc, abc = _colors(rng, INKS)
    from .params import get as params
    reps = max(1, min(8, int(params().repeats))) if params().repeats else rng.choice([1, 2, 2])
    from .patterns import fit_reps
    reps = fit_reps(W, H, reps, bool(params().repeats))
    T = min(W, H) / reps
    doc = Doc(W, H, paper)
    doc.layer("Print")
    k = Kit(doc, "Print", "#000000")
    k.frame(0, 0, T, _page(W, H))
    n = rng.choice([1, 2])
    w = 1 / (2 * n)                                                           # width of one column; two different columns make a repeat
    X, Y = W / T, H / T
    form = rng.choice(["frames", "chain", "leaves", "arches", "drums"])
    A, B, C = [], [], []
    for i in range(-2, int(X / w) + 3):
        odd = i % 2
        x = (i + 0.5) * w
        for j in range(-2, int(Y / w) + 3):
            y = (j + 0.5) * w
            R = lambda u, v, hw, hh, r: k.box(u - hw, v - hh, u + hw, v + hh, r)
            if form == "frames":                                              # rings that link, a disc in each, discs between the columns
                if not odd:
                    A.append(_clip(R(x, y, 0.62 * w, 0.62 * w, 0.3 * w), R(x, y, 0.3 * w, 0.3 * w, 0.13 * w), SUB))
                    B.append(k.ell(x, y, 0.23 * w))
                    B.append(k.ell(x + w, y + w / 2, 0.5 * w))
                    C.append(k.ell(x + w, y, 0.27 * w))
            elif form == "chain":
                if not odd:
                    A.append(R(x, y, 0.36 * w, 0.62 * w, 0.36 * w))
                    C.append(k.ell(x, y, 0.2 * w))
                    B.append(_clip(k.ell(x + w, y, 0.72 * w), k.ell(x + w, y, 0.44 * w), SUB))
                    C.append(k.ell(x + w, y + w / 2, 0.2 * w))
            elif form == "leaves":                                            # lens leaves on both diagonals, a disc where they meet
                for s, Z in ((1, A), (-1, B)):
                    if (i + j) % 2 == (s < 0):
                        L = [(0.7 * w * math.cos(g), 0.27 * w * math.sin(g) * abs(math.sin(g)) ** 0.35) for g in (TAU * z / 72 for z in range(72))]
                        Z.append(k.poly([(x + u, y + v) for u, v in _rot(L, s * math.pi / 4)]))
                C.append(k.ell(x, y, 0.2 * w))
                if (i + j) % 2:                                               # a small ring in the open fields
                    C.append(_clip(k.ell(x - w / 2, y - w / 2, 0.3 * w), k.ell(x - w / 2, y - w / 2, 0.17 * w), SUB))
            elif form == "arches":
                y2 = y + (0.5 * w if odd else 0)
                low = k.poly([(x - w, y2 - w), (x + w, y2 - w), (x + w, y2 + 0.5 * w), (x - w, y2 + 0.5 * w)])
                arch = lambda q: _clip(k.box(x - q * w, y2 - (q - 0.02) * w, x + q * w, y2 + 2 * w, q * w), low, AND)
                A.append(_clip(arch(0.5), arch(0.32), SUB))
                B.append(_clip(arch(0.4), arch(0.2), SUB))
                C.append(k.ell(x, y2 + 0.5 * w, 0.28 * w))
            else:                                                             # half discs that lean on each other
                y2 = y + (0.5 * w if odd else 0)
                half = lambda q, up: k.poly([(x + q * w * math.cos(g), y2 + up * q * w * math.sin(g)) for g in (math.pi * z / 60 for z in range(61))])
                A.append(half(0.62, 1))
                B.append(_clip(half(0.62, -1), half(0.34, -1), SUB))
                C.append(half(0.3, 1))
                C.append(k.ell(x + w / 2, y2, 0.13 * w))
    flat = lambda L: _merge([r for q in L for r in q or []])
    A, B, C = flat(A), flat(B), flat(C)
    AB, AC, BC = _clip(A, B, AND), _clip(A, C, AND), _clip(B, C, AND)
    for P, col in ((A, a), (B, b), (C, c), (AB, ab), (AC, ac), (BC, bc), (_clip(AB, C, AND) if AB else None, abc)):
        if P:
            k.put(P, col)
    return doc, _info("seventies_overprint", "Seventies Overprint Shapes", ["rounded frames", "circles", "geometric shapes"], ["1970s", "overprint", "geometric", "screen print", "mid century modern", "curtain", "circles", "transparent"], [a, b, c, ab], paper, reps)


# ---------------------------------------------------------------- paper scraps
SCRAP = [("#175E9C", "#101418", ["#F26B70", "#6FB52E", "#F6AE4B", "#B8295C", "#8A9038", "#D8332E", "#F6B6D2"]), ("#F6E8D2", "#1E1A1E", ["#E8503A", "#2F7FB8", "#F2B32E", "#2E8F6E", "#F29AB4", "#6C4BB0"]), ("#1D1B2E", "#0A0912", ["#FF6B8A", "#FFC845", "#4CC9C0", "#8E7BF2", "#FF8F4A", "#F4F0E4"]), ("#F9A8BC", "#2A1230", ["#D81E5B", "#FFD34E", "#2FA08A", "#3B5BD0", "#FFF6EC", "#FF7A3C"]), ("#F4C22B", "#1A1A1A", ["#E4432E", "#FFFFFF", "#2B6FD0", "#2B9C6A", "#F28AB8", "#1A1A1A"])]


def _scrap(rng, r):
    """A small splayed piece: two to five fingers of different length on a small body."""
    n = rng.choice([1, 2, 2, 3, 3, 4, 5])
    span = {1: 0, 2: rng.uniform(1.4, 2.4), 3: rng.uniform(2.0, 3.2), 4: rng.uniform(2.8, 4.4), 5: rng.uniform(4.6, 5.4)}[n]
    a0 = rng.uniform(0, TAU)
    pts = []
    for i in range(n):
        a = a0 + (span * (i / (n - 1) - 0.5) if n > 1 else 0) + rng.uniform(-0.1, 0.1)
        L, w = r * rng.uniform(0.72, 1.05), (span / max(1, n - 1) if n > 1 else 1.2)
        t = min(0.24, w * 0.2) * rng.uniform(0.8, 1.2)
        bend = rng.uniform(-0.18, 0.18)
        pts += [(0.55 * L * math.cos(a - t * 1.5), 0.55 * L * math.sin(a - t * 1.5)), (0.96 * L * math.cos(a - t * 0.55 + bend), 0.96 * L * math.sin(a - t * 0.55 + bend)), (L * math.cos(a + t * 0.35 + bend), L * math.sin(a + t * 0.35 + bend)), (0.55 * L * math.cos(a + t * 1.5), 0.55 * L * math.sin(a + t * 1.5))]
        if i < n - 1:
            b = a + w / 2
            q = r * rng.uniform(0.2, 0.32)
            pts.append((q * math.cos(b), q * math.sin(b)))
    m = a0 + math.pi
    if n < 5:                                                                 # the heel on the other side
        e = r * rng.uniform(0.28, 0.75)
        for d in (-0.55, 0.0, 0.55):
            pts.insert(0 if d > 5 else len(pts), (e * math.cos(m + d) * (1 if d == 0 else 0.7), e * math.sin(m + d) * (1 if d == 0 else 0.7)))
    return smooth(pts, True, 9)


def wiggle_scraps(rng, W, H, pal=None):
    bg, ink, cs = _colors(rng, SCRAP)
    t = _Tile(rng, W, H, bg, ink, (1,))
    k = t.k
    big = rng.uniform(0.075, 0.095)
    R0 = 0.0052 * rng.uniform(0.85, 1.15)
    placed = []
    F = _Pack(rng, 0.011)
    for r, n in ((big, 11), (big * 0.85, 14), (big * 0.68, 26), (big * 0.5, 44), (big * 0.36, 60), (big * 0.25, 70), (big * 0.17, 60)):
        miss = 0
        for _ in range(n):                                                    # large pieces first, small ones into the gaps
            S = _scrap(rng, r)
            at = F.fit(S[::2], 400)
            if at is None:
                miss += 1
                if miss > 5:
                    break
                continue
            placed.append((at[0], at[1], r, k.poly([(at[0] + u, at[1] + v) for u, v in _rot(S, at[2])])))
    last = None
    for x, y, r, P in placed:
        c = rng.choice([q for q in cs if q != last])
        last = c
        P = _off(_off(P, -0.0016 * k.U, pc.JT_ROUND), 0.0016 * k.U, pc.JT_ROUND) or P
        k.put(_off(P, R0 * 0.5 * k.U, pc.JT_ROUND), ink)
        k.put(_off(P, -R0 * 0.5 * k.U, pc.JT_ROUND), c)
        t.motif()
    return t.done(), _info("wiggle_scraps", "Outlined Paper Cutout Scraps", ["cutout shapes", "organic scraps", "squiggles"], ["cutout", "abstract", "organic shapes", "playful", "kids", "confetti", "terrazzo style", "bold outline"], cs[:5], bg, t.reps)


STYLES = {"stem_leaves": "Mid-century stems with leaves and pods", "swirl_blooms": "Cut paper flowers with spirals", "paisley_party": "Psychedelic paisley drops", "seventies_overprint": "Seventies shapes in see-through inks", "wiggle_scraps": "Outlined paper scraps"}
GENERATORS = {k: globals()[k] for k in STYLES}
