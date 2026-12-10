"""Sports balls drawn as real spheres: the seams are curves on a sphere that is turned at random, so each ball shows a
different side, the far side is hidden, and seams and panels darken on the side away from the light. Soccer ball
panels come from the truncated icosahedron, tennis and baseball seams from the classic seam curve, golf dimples from a
Fibonacci spiral."""
import math

from .core import Doc, Shape, Path, polygon, circle, ellipse, shade, mix, luminance, smooth_open
from .params import S

LIGHT = (-0.45, -0.55, 0.7)
_n = math.sqrt(sum(c * c for c in LIGHT))
LIGHT = tuple(c / _n for c in LIGHT)


def _rot(rng):
    a, b, c = rng.uniform(0, 6.283), rng.uniform(0, 6.283), rng.uniform(0, 6.283)
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    def R(p):
        x, y, z = p
        x, y = x * ca - y * sa, x * sa + y * ca
        y, z = y * cb - z * sb, y * sb + z * cb
        x, z = x * cc + z * sc, -x * sc + z * cc
        return x, y, z
    return R


def _norm(p):
    d = math.sqrt(sum(c * c for c in p)) or 1
    return tuple(c / d for c in p)


def _lam(p):
    return max(0.0, p[0] * LIGHT[0] + p[1] * LIGHT[1] + p[2] * LIGHT[2])


class Ball:
    def __init__(self, doc, x, y, r, rng, layer="Balls"):
        self.doc, self.x, self.y, self.r, self.layer = doc, x, y, r, layer
        self.R = _rot(rng)

    def xy(self, p):
        return self.x + p[0] * self.r, self.y + p[1] * self.r

    def add(self, sh):
        self.doc.add(self.layer, sh)

    def body(self, col, shadow=True):
        x, y, r = self.x, self.y, self.r
        if shadow:
            self.add(Shape(ellipse(x + r * 0.15, y + r * 0.95, r * 0.85, r * 0.16), fill="#000000" if False else mix(col, "#000000", 0.75)))
        self.add(Shape(circle(x, y, r), fill=shade(col, -0.35)))
        for k, (f, o) in enumerate(((0.96, 0.03), (0.9, 0.07), (0.82, 0.11), (0.72, 0.16))):
            self.add(Shape(circle(x + LIGHT[0] * r * o, y + LIGHT[1] * r * o, r * f), fill=shade(col, -0.27 + k * 0.09)))

    def gloss(self, col, k=0.55):
        x, y, r = self.x, self.y, self.r
        # a soft highlight: a few faint nested steps rather than one hard white spot
        cx, cy = x + LIGHT[0] * r * 0.42, y + LIGHT[1] * r * 0.42
        for i, f in enumerate((1.0, 0.75, 0.5)):
            self.add(Shape(ellipse(cx, cy, r * 0.26 * f, r * 0.17 * f, rot=-0.7), fill=mix("#FFFFFF", col, 1 - k * (0.25 + 0.2 * i))))

    def curve(self, pts3, col, w, dark=0.55, cap="round", rim=0.0):
        """Draw a curve given on the unit sphere: only the near side, as one unbroken stroke per visible run, cut
        exactly where it goes round the edge, and darker the further it is from the light."""
        P = [self.R(p) for p in pts3]
        runs, cur = [], []
        for i, q in enumerate(P):
            if q[2] > rim:
                if not cur and i > 0 and P[i - 1][2] <= rim:          # entering: start exactly on the edge
                    a = P[i - 1]
                    t = (rim - a[2]) / (q[2] - a[2])
                    cur.append(_norm(tuple(a[k] + (q[k] - a[k]) * t for k in range(3))))
                cur.append(q)
            elif cur:
                a = P[i - 1]
                t = (rim - a[2]) / (q[2] - a[2])
                cur.append(_norm(tuple(a[k] + (q[k] - a[k]) * t for k in range(3))))
                runs.append(cur)
                cur = []
        if cur:
            runs.append(cur)
        if len(runs) > 1 and P[0][2] > rim and P[-1][2] > rim and math.dist(P[0], P[-1]) < 1e-6:
            runs[0] = runs.pop() + runs[0][1:]                        # a closed curve that starts mid-run
        for run in runs:
            if len(run) < 2:
                continue
            lam = sum(_lam(q) for q in run) / len(run)
            c = mix(col, "#000000", dark * (1 - lam) * 0.6)
            self.add(Shape(smooth_open([self.xy(q) for q in run]), stroke=c, width=w, cap=cap))

    def patch(self, pts3, col):
        """A filled spherical polygon (drawn if its centre faces us), shaded by the light."""
        P = [self.R(p) for p in pts3]
        c = _norm(tuple(sum(q[i] for q in P) for i in range(3)))
        if c[2] < 0.05:
            return
        if min(q[2] for q in P) < -0.02:
            return
        vis = [q if q[2] > 0 else _norm((q[0], q[1], 0.0)) for q in P]
        self.add(Shape(polygon([self.xy(q) for q in vis]), fill=mix(col, "#000000", 0.45 * (1 - _lam(c)))))


def _circle3(axis, off, n=64):
    """A circle on the unit sphere: points p with p . axis = off."""
    a = _norm(axis)
    t = (1, 0, 0) if abs(a[0]) < 0.9 else (0, 1, 0)
    u = _norm((a[1] * t[2] - a[2] * t[1], a[2] * t[0] - a[0] * t[2], a[0] * t[1] - a[1] * t[0]))
    v = (a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2], a[0] * u[1] - a[1] * u[0])
    rr = math.sqrt(max(0.0, 1 - off * off))
    return [tuple(a[i] * off + rr * (u[i] * math.cos(2 * math.pi * k / n) + v[i] * math.sin(2 * math.pi * k / n)) for i in range(3)) for k in range(n + 1)]


def _seam(n=120):
    a, b = 0.75, 0.25
    c = 2 * math.sqrt(a * b)
    return [_norm((a * math.cos(t) + b * math.cos(3 * t), a * math.sin(t) - b * math.sin(3 * t), c * math.sin(2 * t)))
            for t in [2 * math.pi * k / n for k in range(n + 1)]]


def basketball(doc, x, y, r, rng, col=None):
    col = col or rng.choice(["#EE6C1E", "#F07B2B", "#D9591A"])
    b = Ball(doc, x, y, r, rng)
    b.body(col)
    line = "#2B1A12"
    w = r * 0.045
    b.curve(_circle3((0, 0, 1), 0), line, w)
    b.curve(_circle3((1, 0, 0), 0), line, w)
    for side in (-1, 1):            # the two curved seams: like a baseball seam, farthest out where they cross the
        pts = []                    # middle line and bending in toward the vertical seam near the top and bottom
        for k in range(97):
            t = math.tau * k / 96
            off = 0.6 + 0.14 * math.cos(2 * t)
            rr = math.sqrt(1 - off * off)
            pts.append((side * off, rr * math.sin(t), rr * math.cos(t)))
        b.curve(pts, line, w)
    b.gloss(col, 0.3)


def tennis(doc, x, y, r, rng, col=None):
    col = col or rng.choice(["#D4E157", "#C6DA3A", "#E0EE5A"])
    b = Ball(doc, x, y, r, rng)
    b.body(col)
    b.curve(_seam(), "#FFFFFF", r * 0.07, dark=0.35)
    b.gloss(col, 0.25)


def baseball(doc, x, y, r, rng, col=None):
    col = col or "#F7F5EF"
    b = Ball(doc, x, y, r, rng)
    b.body(col)
    sm = _seam(160)
    b.curve(sm, "#D7CFC0", r * 0.03, dark=0.3)
    red = "#D32F2F"
    for k in range(0, 160, 4):                 # stitches: short ticks across the seam
        p, q = sm[k], sm[k + 1]
        tan = _norm(tuple(q[i] - p[i] for i in range(3)))
        nrm = _norm((p[1] * tan[2] - p[2] * tan[1], p[2] * tan[0] - p[0] * tan[2], p[0] * tan[1] - p[1] * tan[0]))
        for s in (-1, 1):
            a = _norm(tuple(p[i] + nrm[i] * 0.04 * s for i in range(3)))
            c = _norm(tuple(p[i] + nrm[i] * 0.1 * s + tan[i] * 0.05 for i in range(3)))
            b.curve([a, c], red, r * 0.028, dark=0.5)
    b.gloss(col, 0.6)


def volleyball(doc, x, y, r, rng, col=None):
    """18 panels: each of the six cube faces, blown up onto the sphere, holds three strips; neighbouring faces run
    their strips at right angles. Some middle strips are coloured."""
    cols = rng.choice([("#FFFFFF", "#1E63B5", "#F2C12E"), ("#FFFFFF", "#F2C12E", "#1E63B5"), ("#F7F7F7", "#E53935", "#1E88E5"),
                       ("#FFFFFF", "#2E7D32", "#FDD835"), ("#FFFFFF", "#FFFFFF", "#FFFFFF")])
    b = Ball(doc, x, y, r, rng)
    b.body(cols[0])
    def pt(ax, sg, u, v):
        q = [0.0, 0.0, 0.0]
        q[ax] = sg
        q[(ax + 1) % 3] = u
        q[(ax + 2) % 3] = v
        return _norm(q)
    faces = [(ax, sg) for ax in range(3) for sg in (1, -1)]
    for i, (ax, sg) in enumerate(faces):
        across = (ax + i) % 2          # which in-face direction the strips run along
        c = cols[1 + (i // 2) % 2] if i % 2 == 0 else cols[0]
        if c != cols[0]:
            for k in range(8):           # the middle strip, in short pieces so the hidden part drops out cleanly
                t0, t1 = -1 + k / 4, -1 + (k + 1) / 4
                if across == 0:
                    quad = [pt(ax, sg, t, -1 / 3) for t in (t0, (t0 + t1) / 2, t1)] + [pt(ax, sg, t, 1 / 3) for t in (t1, (t0 + t1) / 2, t0)]
                else:
                    quad = [pt(ax, sg, -1 / 3, t) for t in (t0, (t0 + t1) / 2, t1)] + [pt(ax, sg, 1 / 3, t) for t in (t1, (t0 + t1) / 2, t0)]
                b.patch(quad, c)
        for off in (-1 / 3, 1 / 3):
            ts = [-1 + 2 * k / 16 for k in range(17)]
            line = [pt(ax, sg, t, off) for t in ts] if across == 0 else [pt(ax, sg, off, t) for t in ts]
            b.curve(line, "#4B5563", r * 0.025, dark=0.5)
        for e in (-1, 1):                # the face's border (shared cube edges)
            ts = [-1 + 2 * k / 16 for k in range(17)]
            b.curve([pt(ax, sg, t, e) for t in ts], "#4B5563", r * 0.03, dark=0.5)
            b.curve([pt(ax, sg, e, t) for t in ts], "#4B5563", r * 0.03, dark=0.5)
    b.gloss(cols[0], 0.5)


def _icosa():
    t = (1 + 5 ** 0.5) / 2
    vs = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    vs = [_norm(v) for v in vs]
    d = min(math.dist(vs[0], v) for v in vs[1:])
    nb = [[j for j in range(12) if j != i and abs(math.dist(vs[i], vs[j]) - d) < 1e-3] for i in range(12)]
    return vs, nb


ICO = _icosa()


def soccer(doc, x, y, r, rng, col=None):
    vs, nb = ICO
    b = Ball(doc, x, y, r, rng)
    b.body("#FAFAFA")
    dark = rng.choice(["#1F2328", "#263238", "#1A237E", "#B71C1C"]) if rng.random() < 0.3 else "#1F2328"
    third = lambda a, c, f: _norm(tuple(a[i] + (c[i] - a[i]) * f for i in range(3)))      # noqa: E731
    for i, a in enumerate(vs):
        ring = sorted(nb[i], key=lambda j: math.atan2(*_tang(a, vs[j])))
        pts = [third(a, vs[j], 1 / 3) for j in ring]
        sub = []
        for k in range(5):
            p, q = pts[k], pts[(k + 1) % 5]
            sub += [_norm(tuple(p[m] + (q[m] - p[m]) * s / 4 for m in range(3))) for s in range(4)]
        b.patch(sub, dark)
        for j in ring:
            if j > i:
                seg = [third(a, vs[j], 1 / 3 + s / 3 / 6) for s in range(7)]
                b.curve(seg, "#7A7F87", r * 0.022, dark=0.5)
        for k in range(5):
            p, q = pts[k], pts[(k + 1) % 5]
            b.curve([_norm(tuple(p[m] + (q[m] - p[m]) * s / 6 for m in range(3))) for s in range(7)], "#7A7F87", r * 0.018, dark=0.5)
    b.gloss("#FFFFFF", 0.5)


def _tang(a, v):
    """Angle of v around a, as (y, x) for atan2, in a frame on the tangent plane at a."""
    t = (1, 0, 0) if abs(a[0]) < 0.9 else (0, 1, 0)
    u = _norm((a[1] * t[2] - a[2] * t[1], a[2] * t[0] - a[0] * t[2], a[0] * t[1] - a[1] * t[0]))
    w = (a[1] * u[2] - a[2] * u[1], a[2] * u[0] - a[0] * u[2], a[0] * u[1] - a[1] * u[0])
    return (sum(v[i] * w[i] for i in range(3)), sum(v[i] * u[i] for i in range(3)))


def golf(doc, x, y, r, rng, col=None):
    b = Ball(doc, x, y, r, rng)
    b.body("#FAFAFA")
    n = 260
    ga = math.pi * (3 - 5 ** 0.5)
    for k in range(n):
        zz = 1 - 2 * (k + 0.5) / n
        rr = math.sqrt(1 - zz * zz)
        p = b.R((rr * math.cos(ga * k), rr * math.sin(ga * k), zz))
        if p[2] < 0.15:
            continue
        cx, cy = b.xy(p)
        ang = math.atan2(p[1], p[0])
        d = r * 0.07
        doc.add("Balls", Shape(ellipse(cx, cy, d, d * p[2], rot=ang + math.pi / 2), fill=mix("#FAFAFA", "#000000", 0.08 + 0.25 * (1 - _lam(p)))))
    b.gloss("#FFFFFF", 0.6)


def football(doc, x, y, r, rng, col=None):
    col = col or rng.choice(["#8B4A2B", "#7A3E22", "#9C5530"])
    a = rng.uniform(-0.6, 0.6)
    ca, sa = math.cos(a), math.sin(a)
    T = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)     # noqa: E731
    doc.add("Balls", Shape(ellipse(x + r * 0.15, y + r * 0.8, r * 1.0, r * 0.14), fill=mix(col, "#000000", 0.75)))
    shape = lambda k, o=0.0: polygon([T(r * 1.15 * k * math.cos(t) + o * r, r * 0.68 * k * math.sin(t) * (1 - 0.25 * abs(math.cos(t))) + o * r * 0.6)    # noqa: E731
                                     for t in [2 * math.pi * i / 64 for i in range(64)]])
    doc.add("Balls", Shape(shape(1.0), fill=shade(col, -0.3)))
    for k, (f, o) in enumerate(((0.95, -0.03), (0.86, -0.06), (0.74, -0.09))):
        doc.add("Balls", Shape(shape(f, o), fill=shade(col, -0.2 + k * 0.1)))
    for s in (-1, 1):
        doc.add("Balls", Shape(smooth_open([T(s * r * 0.72, -r * 0.42), T(s * r * 0.8, 0), T(s * r * 0.72, r * 0.42)]), stroke="#F5F5F5", width=r * 0.06))
    doc.add("Balls", Shape(Path().M(*T(-r * 0.35, -r * 0.05)).L(*T(r * 0.35, -r * 0.05)), stroke="#F5F5F5", width=r * 0.05, cap="round"))
    for k in range(5):
        u = -r * 0.26 + k * r * 0.13
        doc.add("Balls", Shape(Path().M(*T(u, -r * 0.14)).L(*T(u, r * 0.04)), stroke="#F5F5F5", width=r * 0.045, cap="round"))
    doc.add("Balls", Shape(ellipse(*T(-r * 0.4, -r * 0.35), r * 0.25, r * 0.08, rot=a), fill=mix("#FFFFFF", col, 0.6)))


def bowling(doc, x, y, r, rng, col=None):
    col = col or rng.choice(["#1E3A8A", "#7C3AED", "#B91C1C", "#0F766E", "#111827"])
    b = Ball(doc, x, y, r, rng)
    b.body(col)
    for k, off in enumerate(((0, 0, 1), (0.25, 0.12, 0.96), (0.05, 0.3, 0.95))):
        p = b.R(_norm(off))
        if p[2] > 0.2:
            cx, cy = b.xy(p)
            doc.add("Balls", Shape(ellipse(cx, cy, r * 0.09, r * 0.09 * p[2], rot=math.atan2(p[1], p[0]) + math.pi / 2), fill="#0B0B0B"))
    b.gloss(col, 0.75)


BALLS = {"basketball": basketball, "soccer": soccer, "tennis": tennis, "baseball": baseball, "volleyball": volleyball,
         "golf": golf, "football": football, "bowling": bowling}


def balls(rng, W, H, pal):
    """Shaded sports balls: scattered, in a neat row with shadows, a pile, or one sport only."""
    bg = pal.bg if rng.random() < 0.55 else rng.choice(["#2E7D32", "#1E3A5F", "#F5F5F5", "#263238", "#111111", "#FFF8E1"])
    doc = Doc(W, H, bg)
    layout = rng.choice(["scatter", "scatter", "row", "pile", "single"])
    kinds = list(BALLS)
    s = min(W, H)
    if layout == "single":
        kinds = [rng.choice(["basketball", "soccer", "tennis", "baseball", "volleyball", "golf"])]
    if layout == "row":
        n = rng.randint(4, 6)
        pick = rng.sample(kinds, n)
        r = min(W / n * 0.36, H * 0.22)
        for i, k in enumerate(pick):
            BALLS[k](doc, W * (i + 0.5) / n, H * 0.55, r * (1.0 if k not in ("golf", "tennis") else 0.7), rng)
        used = pick
    elif layout == "pile":
        used = []
        spots = []
        for _ in range(400):
            if len(spots) > 14:
                break
            r = s * rng.uniform(0.08, 0.14)
            x = W * rng.uniform(0.15, 0.85)
            y = H * 0.92 - r - (abs(x - W / 2) < W * 0.25) * rng.uniform(0, H * 0.35)
            if all(math.hypot(x - a, y - b) > (r + c) * 0.92 for a, b, c in spots):
                spots.append((x, y, r))
        for (x, y, r) in sorted(spots, key=lambda q: q[1]):
            k = rng.choice(kinds)
            used.append(k)
            BALLS[k](doc, x, y, r, rng)
    else:
        cell = S(s * rng.uniform(0.15, 0.2))
        used = []
        y = cell * 0.5
        row = 0
        while y < H + cell * 0.5:
            x = (cell * 0.5 if row % 2 == 0 else cell) + rng.uniform(-cell * 0.15, cell * 0.15)
            while x < W + cell * 0.5:
                k = rng.choice(kinds)
                used.append(k)
                BALLS[k](doc, x + rng.uniform(-cell * 0.12, cell * 0.12), y + rng.uniform(-cell * 0.12, cell * 0.12),
                         cell * rng.uniform(0.32, 0.4) * (0.75 if k in ("golf", "tennis") else 1.0), rng)
                x += cell
            y += cell * 0.88
            row += 1
    names = sorted(set(used), key=used.index)
    nm = {"soccer": "soccer ball", "football": "american football", "basketball": "basketball", "tennis": "tennis ball",
          "baseball": "baseball", "volleyball": "volleyball", "golf": "golf ball", "bowling": "bowling ball"}
    from .sports import _info
    what = nm[names[0]].title() + "s" if len(names) == 1 else "Sports Balls"
    d = _info("balls", f"3D {what} {'Pattern' if layout == 'scatter' else 'Illustration'}", [nm[n] for n in names[:5]],
              ["team sports", "athletics", "play", "school sports", "fitness", "game", "competition"], ["#F57C00", "#D4E157"], bg)
    return doc, d
