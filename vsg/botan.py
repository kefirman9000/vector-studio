"""Shared flat botanical drawing: pointed leaves with a shaded half and a midrib, leafy sprigs, eucalyptus stems with
overlapping round leaves, ferns, layered roses and peonies, small filler flowers, berries, and bouquets built from
them. Every function draws through a pen (pen(path, fill=..., stroke=..., width=...)) in plain filled shapes."""
import math

from .core import Path, circle, ellipse, polygon, smooth_open, shade, mix


def leaf_path(cx, cy, length, width, ang, bend=0.0):
    """A pointed leaf from its base (cx, cy) along ang. bend curves it sideways."""
    ca, sa = math.cos(ang), math.sin(ang)

    def T(u, v):
        v = v + bend * length * (u / length) ** 2 * 0.35
        return cx + ca * u - sa * v, cy + sa * u + ca * v
    L, Wd = length, width / 2
    p = Path().M(*T(0, 0))
    p.C(*T(L * 0.25, -Wd * 1.05), *T(L * 0.7, -Wd * 0.95), *T(L, 0))
    p.C(*T(L * 0.7, Wd * 0.95), *T(L * 0.25, Wd * 1.05), *T(0, 0))
    return p.Z(), T


def leaf(pen, cx, cy, length, width, ang, col, bend=0.0, rib=True, half=True):
    p, T = leaf_path(cx, cy, length, width, ang, bend)
    pen(p, fill=col)
    if half:                                              # one half a little darker, split along the midrib
        L, Wd = length, width / 2
        h = Path().M(*T(0, 0)).C(*T(L * 0.25, Wd * 1.05), *T(L * 0.7, Wd * 0.95), *T(L, 0))
        h.C(*T(L * 0.66, Wd * 0.05), *T(L * 0.3, Wd * 0.04), *T(0, 0)).Z()
        pen(h, fill=shade(col, -0.12))
    if rib:
        pen(smooth_open([T(length * 0.02, 0), T(length * 0.5, 0), T(length * 0.9, 0)]), stroke=mix(col, "#FFFFFF", 0.35), width=width * 0.05)


def _curve(x, y, length, ang, curve, n=12):
    pts = []
    for k in range(n + 1):
        t = k / n
        a = ang + curve * t
        if k == 0:
            pts.append((x, y))
        else:
            px, py = pts[-1]
            pts.append((px + math.cos(a) * length / n, py + math.sin(a) * length / n))
    return pts


def _tangent(pts, i):
    a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
    return math.atan2(b[1] - a[1], b[0] - a[0])


def sprig(pen, x, y, length, ang, cols, rng, curve=0.4, leaves=7, size=0.28, spread=0.75, stem=None):
    """A curved stem with alternating pointed leaves and a leaf at the tip."""
    pts = _curve(x, y, length, ang, curve * rng.choice([-1, 1]))
    pen(smooth_open(pts), stroke=stem or shade(cols[-1], -0.15), width=length * 0.018)
    n = len(pts) - 1
    for k in range(leaves):
        t = 0.18 + 0.78 * k / max(1, leaves - 1)
        i = min(n - 1, int(t * n))
        px, py = pts[i]
        ta = _tangent(pts, i)
        side = 1 if k % 2 else -1
        ln = length * size * (1.0 - 0.45 * t) * rng.uniform(0.85, 1.1)
        leaf(pen, px, py, ln, ln * 0.42, ta + side * spread, cols[k % len(cols)], bend=side * 0.4)
    tx, ty = pts[-1]
    leaf(pen, tx, ty, length * size * 0.6, length * size * 0.25, _tangent(pts, n), cols[0])


def eucalyptus(pen, x, y, length, ang, cols, rng, curve=0.3, n=9):
    """Silver-dollar eucalyptus: round leaves in pairs along a gently curved stem, overlapping, getting smaller."""
    pts = _curve(x, y, length, ang, curve * rng.choice([-1, 1]), n=n)
    pen(smooth_open(pts), stroke=shade(cols[-1], -0.2), width=length * 0.014)
    n = len(pts) - 1
    for k in range(1, n + 1):
        px, py = pts[k]
        ta = _tangent(pts, k)
        r = length * (0.11 - 0.06 * k / n) * 9 / max(6, n) * 0.9
        for side in ((-1, 1) if k < n else (0,)):
            a = ta + side * 1.25
            ox, oy = px + math.cos(a) * r * 0.85, py + math.sin(a) * r * 0.85
            c = cols[(k + (side > 0)) % len(cols)]
            pen(ellipse(ox, oy, r, r * 0.86, a), fill=c)
            pen(ellipse(ox + math.cos(a + 2.3) * r * 0.2, oy + math.sin(a + 2.3) * r * 0.2, r * 0.62, r * 0.5, a), fill=mix(c, "#FFFFFF", 0.12))


def fern(pen, x, y, length, ang, col, rng, curve=0.35):
    pts = _curve(x, y, length, ang, curve * rng.choice([-1, 1]), n=20)
    pen(smooth_open(pts), stroke=shade(col, -0.2), width=length * 0.012)
    n = len(pts) - 1
    for k in range(2, n):
        px, py = pts[k]
        ta = _tangent(pts, k)
        t = k / n
        ln = length * 0.16 * math.sin(math.pi * (0.15 + 0.85 * t)) + length * 0.02
        for side in (-1, 1):
            leaf(pen, px, py, ln, ln * 0.3, ta + side * 1.0, col if side < 0 else shade(col, -0.1), rib=False, half=False)


def berries(pen, x, y, length, ang, col, stem, rng):
    pts = _curve(x, y, length, ang, 0.3 * rng.choice([-1, 1]), n=6)
    pen(smooth_open(pts), stroke=stem, width=length * 0.015)
    for k in range(2, 7):
        px, py = pts[k]
        for j in range(rng.randint(1, 3)):
            a = rng.uniform(0, math.tau)
            bx, by = px + math.cos(a) * length * 0.05, py + math.sin(a) * length * 0.05
            pen(Path().M(px, py).L(bx, by), stroke=stem, width=length * 0.008)
            r = length * 0.035
            pen(circle(bx, by, r), fill=col)
            pen(circle(bx - r * 0.3, by - r * 0.3, r * 0.3), fill=mix(col, "#FFFFFF", 0.45))


def _petal(cx, cy, r_in, r_out, a, w):
    """A rounded petal from radius r_in to r_out around angle a, w = half width in radians."""
    ca, sa = math.cos, math.sin
    p = Path().M(cx + ca(a - w * 0.5) * r_in, cy + sa(a - w * 0.5) * r_in)
    p.C(cx + ca(a - w * 1.2) * r_out * 0.8, cy + sa(a - w * 1.2) * r_out * 0.8,
        cx + ca(a - w * 0.7) * r_out * 1.08, cy + sa(a - w * 0.7) * r_out * 1.08, cx + ca(a) * r_out, cy + sa(a) * r_out)
    p.C(cx + ca(a + w * 0.7) * r_out * 1.08, cy + sa(a + w * 0.7) * r_out * 1.08,
        cx + ca(a + w * 1.2) * r_out * 0.8, cy + sa(a + w * 1.2) * r_out * 0.8, cx + ca(a + w * 0.5) * r_in, cy + sa(a + w * 0.5) * r_in)
    return p.Z()


def rose(pen, x, y, r, col, rng):
    """A layered rose seen from above: rings of rounded petals getting darker toward a spiral middle."""
    a0 = rng.uniform(0, math.tau)
    pen(circle(x, y, r * 0.98), fill=shade(col, -0.18))
    for ring, (n, ro, ri, dk) in enumerate(((7, 1.0, 0.45, -0.02), (6, 0.78, 0.3, -0.08), (5, 0.56, 0.18, -0.14))):
        for k in range(n):
            a = a0 + ring * 0.45 + k * math.tau / n
            pen(_petal(x, y, r * ri, r * ro, a, math.pi / n * 1.05), fill=shade(col, dk), stroke=shade(col, dk - 0.12), width=r * 0.02)
    for k in range(3):                                      # the tight middle: crescent strokes
        rr = r * (0.3 - 0.08 * k)
        aa = a0 + k * 1.7
        pts = [(x + rr * math.cos(aa + t * 3.4), y + rr * math.sin(aa + t * 3.4)) for t in [i / 8 for i in range(9)]]
        pen(smooth_open(pts), stroke=shade(col, -0.28), width=r * 0.045)
    pen(circle(x, y, r * 0.07), fill=shade(col, -0.32))


def peony(pen, x, y, r, col, rng):
    a0 = rng.uniform(0, math.tau)
    for ring, (n, ro, dk) in enumerate(((9, 1.0, 0.04), (8, 0.82, -0.03), (7, 0.62, -0.08), (6, 0.42, -0.14))):
        for k in range(n):
            a = a0 + ring * 0.3 + k * math.tau / n + rng.uniform(-0.1, 0.1)
            pen(_petal(x, y, r * 0.05, r * ro * rng.uniform(0.92, 1.05), a, math.pi / n * 1.25), fill=shade(col, dk),
                stroke=shade(col, dk - 0.1), width=r * 0.015)
    pen(circle(x, y, r * 0.14), fill=mix(col, "#F4C542", 0.5))


def daisy(pen, x, y, r, col, center, rng, n=12):
    a0 = rng.uniform(0, math.tau)
    for k in range(n):
        a = a0 + k * math.tau / n
        pen(ellipse(x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, r * 0.5, r * 0.16, a), fill=col)
    pen(circle(x, y, r * 0.26), fill=center)
    pen(circle(x - r * 0.06, y - r * 0.06, r * 0.1), fill=mix(center, "#FFFFFF", 0.3))


def filler(pen, x, y, size, ang, col, stem, rng, n=7):
    """Baby's breath: a spray of fine stems ending in tiny five-petal flowers."""
    for _ in range(n):
        a = ang + rng.uniform(-0.6, 0.6)
        L = size * rng.uniform(0.5, 1.0)
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
        pen(smooth_open([(x, y), ((x + ex) / 2 + rng.uniform(-1, 1) * size * 0.05, (y + ey) / 2), (ex, ey)]), stroke=stem, width=size * 0.012)
        r = size * 0.05
        for k in range(5):
            aa = k * math.tau / 5
            pen(circle(ex + math.cos(aa) * r * 0.55, ey + math.sin(aa) * r * 0.55, r * 0.5), fill=col)
        pen(circle(ex, ey, r * 0.28), fill=mix(col, "#F4C542", 0.6))


def bouquet(pen, x, y, size, ang, pal, rng, flowers=True, spread=1.3):
    """A corner arrangement pointing along ang. pal: {"leaf": [..], "euc": [..], "flower": [..], "filler": c, "berry": c}."""
    greens = pal["leaf"]
    items = []
    for k in range(rng.randint(5, 7)):
        a = ang + spread * (k / 5 - 0.5) * 2 + rng.uniform(-0.15, 0.15)
        items.append((rng.random(), a))
    items.sort()
    for i, (r_, a) in enumerate(items):
        kind = rng.choice(["sprig", "sprig", "euc", "euc", "fern"] if pal.get("euc") else ["sprig", "sprig", "fern"])
        L = size * rng.uniform(0.75, 1.05)
        if kind == "sprig":
            sprig(pen, x, y, L, a, greens, rng, leaves=rng.randint(6, 9))
        elif kind == "euc":
            eucalyptus(pen, x, y, L, a, pal["euc"], rng)
        else:
            fern(pen, x, y, L * 0.85, a, greens[-1], rng)
    if pal.get("berry") and rng.random() < 0.6:
        berries(pen, x, y, size * 0.55, ang + rng.uniform(-0.7, 0.7), pal["berry"], shade(greens[-1], -0.2), rng)
    if pal.get("filler"):
        filler(pen, x, y, size * 0.6, ang + rng.uniform(-0.5, 0.5), pal["filler"], shade(greens[-1], -0.1), rng)
    if flowers and pal.get("flower"):
        spots = [(0.0, 0.18, 0.22), (0.55, 0.42, 0.15), (-0.6, 0.4, 0.14)]
        for k, (da, dist, rr) in enumerate(spots[:rng.randint(2, 3)]):
            fx, fy = x + math.cos(ang + da) * size * dist, y + math.sin(ang + da) * size * dist
            c = pal["flower"][k % len(pal["flower"])]
            (rose if rng.random() < 0.6 else peony)(pen, fx, fy, size * rr, c, rng)
