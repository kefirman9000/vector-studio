"""Core vector model: paths, shapes, layers, documents and geometry helpers.

Everything is baked into absolute coordinates (no transforms, no opacity,
no gradients, no text, no embedded rasters) so the same document exports
cleanly to SVG, EPS 10-style PostScript and a raster preview.
Coordinates: origin at the top-left of the artboard, y grows downward.
"""
import functools
import math
from operator import mul, sub

KAPPA = 0.5522847498


class Path:
    __slots__ = ("cmds", "mark")

    def __init__(self, cmds=None):
        self.cmds = cmds or []

    def note(self, longest=None):
        """Remember that the hole rule holds here, so that it is not looked into again. longest: how many points its longest part has."""
        self.mark = self.cmds, len(self.cmds), longest

    def known(self):
        """What was noted, as long as not a point was changed since: (longest part or None,), or None."""
        m = getattr(self, "mark", None)
        return (m[2],) if m and m[0] is self.cmds and m[1] == len(self.cmds) else None

    def M(self, x, y):
        self.cmds.append(("M", x, y)); return self

    def L(self, x, y):
        self.cmds.append(("L", x, y)); return self

    def C(self, x1, y1, x2, y2, x, y):
        self.cmds.append(("C", x1, y1, x2, y2, x, y)); return self

    def Z(self):
        self.cmds.append(("Z",)); return self

    def extend(self, other):
        self.cmds.extend(other.cmds); return self

    def map(self, fn):
        out = []
        for c in self.cmds:
            op = c[0]
            if op == "C":
                _, a, b, d, e, f, g = c
                out.append(("C", *fn(a, b), *fn(d, e), *fn(f, g)))
            elif op == "Z":
                out.append(c)
            else:
                pts = []
                for i in range(1, len(c), 2):
                    pts.extend(fn(c[i], c[i + 1]))
                out.append((c[0], *pts))
        return Path(out)

    def translate(self, dx, dy):
        out = []
        for c in self.cmds:
            op = c[0]
            if op == "C":
                _, a, b, d, e, f, g = c
                out.append(("C", a + dx, b + dy, d + dx, e + dy, f + dx, g + dy))
            elif op == "Z":
                out.append(c)
            else:
                out.append((op, c[1] + dx, c[2] + dy))
        return Path(out)

    def scale(self, s, ox=0.0, oy=0.0, sy=None):
        sy = s if sy is None else sy
        return self.map(lambda x, y: (ox + (x - ox) * s, oy + (y - oy) * sy))

    def rotate(self, ang, ox, oy):
        ca, sa = math.cos(ang), math.sin(ang)
        return self.map(lambda x, y: (ox + (x - ox) * ca - (y - oy) * sa,
                                      oy + (x - ox) * sa + (y - oy) * ca))

    def bbox(self):
        v = [q for c in self.cmds for q in c[1:]]
        if not v:
            return (0, 0, 0, 0)
        xs, ys = v[::2], v[1::2]
        return (min(xs), min(ys), max(xs), max(ys))


class Shape:
    __slots__ = ("path", "fill", "stroke", "width", "cap", "join", "evenodd")

    def __init__(self, path, fill=None, stroke=None, width=0.0, cap="round", join="round", evenodd=False):
        self.path, self.fill, self.stroke = path, fill, stroke
        self.width, self.cap, self.join = width, cap, join
        self.evenodd = evenodd          # compound path with holes (outlined strokes)

    def moved(self, dx, dy):
        return Shape(self.path.translate(dx, dy), self.fill, self.stroke, self.width, self.cap, self.join, self.evenodd)

    def bbox(self):
        x0, y0, x1, y1 = self.path.bbox()
        h = self.width / 2 if self.stroke else 0
        return (x0 - h, y0 - h, x1 + h, y1 + h)



# ------------------------------------------------------------------ solid extrusion (3D sides without jagged steps)
def subpaths(path, n=10):
    """The path as lists of points, one list per subpath (curves split into n steps)."""
    out, pts, cur, start = [], [], (0.0, 0.0), (0.0, 0.0)
    for c in path.cmds:
        op = c[0]
        if op == "M":
            if len(pts) > 1:
                out.append(pts)
            cur = start = (c[1], c[2])
            pts = [cur]
        elif op == "L":
            cur = (c[1], c[2])
            pts.append(cur)
        elif op == "C":
            x0, y0 = cur
            x1, y1, x2, y2, x3, y3 = c[1:7]
            for i in range(1, n + 1):
                t = i / n
                u = 1 - t
                pts.append((u * u * u * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t * t * t * x3,
                            u * u * u * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * y3))
            cur = (x3, y3)
        elif op == "Z":
            cur = start
    if len(pts) > 1:
        out.append(pts)
    return out


def _quad_path(rings, dx, dy, closed=True):
    """One compound path of the faces swept by every edge, all wound the same way so they add up (no holes)."""
    q = Path()
    for pts in rings:
        seq = pts + [pts[0]] if closed and pts[0] != pts[-1] else pts
        for (ax, ay), (bx, by) in zip(seq, seq[1:]):
            if abs(ax - bx) + abs(ay - by) < 1e-9:
                continue
            quad = [(ax, ay), (bx, by), (bx + dx, by + dy), (ax + dx, ay + dy)]
            area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(quad, quad[1:] + quad[:1]))
            if abs(area) < 1e-9:
                continue
            if area < 0:
                quad.reverse()
            q.M(*quad[0]).L(*quad[1]).L(*quad[2]).L(*quad[3]).Z()
    return q


def sweep(path, dx, dy, fill, evenodd=False):
    """The solid made by sliding a shape by (dx, dy): its far copy plus a face for every edge.
    Unlike stacked copies, the sides come out straight and smooth at any zoom."""
    rings = subpaths(path)
    return [Shape(path.translate(dx, dy), fill=fill, evenodd=evenodd), Shape(_quad_path(rings, dx, dy), fill=fill)]


def extrude(path, dx, dy, color_fn, bands=6, evenodd=False):
    """Sides for a shape lifted by (dx, dy), in bands that darken with depth: color_fn(t), t from 0 (top) to 1 (bottom).
    Returns shapes back to front; draw the shape itself on top afterwards."""
    out = []
    for k in range(bands, 0, -1):
        t0 = (k - 1) / bands
        base = path.translate(dx * t0, dy * t0)
        out += sweep(base, dx / bands, dy / bands, color_fn(k / bands), evenodd)
    return out


def extrude_stroke(pts, width, dx, dy, color):
    """The solid swept by a thick round-ended line slid by (dx, dy)."""
    q = _quad_path([pts], dx, dy, closed=False)
    line = Path().M(*pts[0])
    for p_ in pts[1:]:
        line.L(*p_)
    return [Shape(line.translate(dx, dy), stroke=color, width=width), Shape(line, stroke=color, width=width),
            Shape(q, fill=color, stroke=color, width=width)]

class Doc:
    """An artboard with a solid background and named layers."""

    def __init__(self, width, height, background="#FFFFFF", clip=True):
        self.width, self.height = int(width), int(height)
        self.background = background
        self.clip = clip
        self.layers = []  # list of (name, [Shape])

    def layer(self, name):
        for n, shapes in self.layers:
            if n == name:
                return shapes
        shapes = []
        self.layers.append((name, shapes))
        return shapes

    def guard_all(self):
        """Applies the hole rule (guard_holes) to every filled shape, including shapes put on a layer directly."""
        for _, shapes in self.layers:
            for sh in shapes:
                if sh.fill and not sh.evenodd:
                    guard_holes(sh)

    def add(self, layer_name, shape):
        if shape.fill and not shape.evenodd:
            guard_holes(shape)
        self.layer(layer_name).append(shape)

    @property
    def megapixels(self):
        return self.width * self.height / 1e6

    def shape_count(self):
        return sum(len(s) for _, s in self.layers)

    def colors(self):
        seen = [self.background] if self.background else []
        for _, shapes in self.layers:
            for s in shapes:
                for c in (s.fill, s.stroke):
                    if c and c not in seen:
                        seen.append(c)
        return seen


# ---------------------------------------------------------------- the hole rule
def _contours(path):
    """Each subpath as (its commands, a polygon through its points and control points)."""
    subs, cur = [], None
    for c in path.cmds:
        if c[0] == "M":
            cur = [c]
            subs.append(cur)
        elif cur is not None:
            cur.append(c)
    out = []
    for sp in subs:
        pts = []
        for c in sp:
            if c[0] != "Z":
                pts += [(c[i], c[i + 1]) for i in range(1, len(c), 2)]
        out.append((sp, pts))
    return out


def _area(pts):
    n = len(pts)
    return sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) / 2


def _inside(x, y, pts):
    c = False
    if not pts:
        return c
    x1, y1 = pts[-1]
    up = y1 > y
    for x0, y0 in pts:
        if (y0 > y) != up:
            if x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                c = not c
            up = not up
        x1, y1 = x0, y0
    return c


def _reverse_sub(sp):
    segs, prev = [], (sp[0][1], sp[0][2])
    closed = False
    for c in sp[1:]:
        if c[0] == "L":
            segs.append(("L", prev, c))
            prev = (c[1], c[2])
        elif c[0] == "C":
            segs.append(("C", prev, c))
            prev = (c[5], c[6])
        else:
            closed = True
    out = [("M", prev[0], prev[1])]
    for kind, a, c in reversed(segs):
        out.append(("L", a[0], a[1]) if kind == "L" else ("C", c[3], c[4], c[1], c[2], a[0], a[1]))
    if closed:
        out.append(("Z",))
    return out


HOLE_GUARD_MAX = 40          # shapes with more parts than this (dot fields, confetti in one path) are left alone


def guard_holes(shape):
    """THE HOLE RULE: a filled shape never loses its holes, and looks the same in the preview and in the vector files.
    Every multi-part filled shape gets a fixed winding: parts that stand on their own (or sit on an island inside a
    hole) turn one way, parts that sit inside another part (the holes in A, B, D, O, P, Q, R, 0, 4, 6, 8, 9, @, %, &,
    in rings and badges) turn the other way. Under the nonzero fill rule used by EPS, SVG, PDF and the previews that
    keeps every hole open and lets overlapping parts add up instead of cancelling. Shapes using the even-odd rule are
    already right and are not touched. Very busy shapes (dot fields, confetti in one path) just get all their parts
    turned the same way, so they always fill solid."""
    p = shape.path
    if p.known():
        return
    n = 0
    for c in p.cmds:
        if c[0] == "M":
            n += 1
            if n == 2:
                break
    else:
        p.note()
        return                                           # one part only
    cs, polys, areas = [], [], []
    for c in p.cmds:
        if c[0] == "M":
            cur = [c]
            cs.append(cur)
        elif cs:
            cur.append(c)
    for sp in cs:
        pts = []
        for c in sp:
            if len(c) == 3:
                pts.append(c[1:])
            elif len(c) == 7:
                pts += (c[1:3], c[3:5], c[5:])
            elif c[0] != "Z":
                pts += [(c[i], c[i + 1]) for i in range(1, len(c), 2)]
        polys.append(pts)
        if len(pts) > 2:
            X, Y = zip(*pts)
            areas.append(sum(map(sub, map(mul, X, Y[1:] + Y[:1]), map(mul, X[1:] + X[:1], Y))) / 2)
        else:
            areas.append(0.0)
    many = len(cs) > HOLE_GUARD_MAX
    if many and min(areas) >= 0:                                               # all turn the right way already
        p.note()
        return
    boxes = None if many else [(min(x for x, _ in q), min(y for _, y in q), max(x for x, _ in q), max(y for _, y in q)) if q else
                               (0, 0, 0, 0) for q in polys]
    changed = False
    out = []
    for i, (sp, pts) in enumerate(zip(cs, polys)):
        if len(pts) < 3 or areas[i] == 0:
            out += sp
            continue
        depth = 0
        if not many:
            bx = boxes[i]
            step = max(1, len(pts) // 8)
            depth = sum(1 for j in range(len(cs)) if j != i and len(polys[j]) > 2 and abs(areas[j]) > abs(areas[i])
                        and boxes[j][0] <= bx[0] and boxes[j][1] <= bx[1] and boxes[j][2] >= bx[2] and boxes[j][3] >= bx[3]
                        and all(_inside(x, y, polys[j]) for x, y in pts[::step]))
        want_pos = depth % 2 == 0
        if (areas[i] > 0) != want_pos:
            out += _reverse_sub(sp)
            changed = True
        else:
            out += sp
    if changed:
        shape.path = Path(out)
    elif p.cmds and p.cmds[0][0] == "M":
        p.note()


# ---------------------------------------------------------------- geometry

def polygon(points, closed=True):
    x, y = points[0]
    out = [("M", x, y)]
    out += [("L", x, y) for x, y in points[1:]]
    if closed:
        out.append(("Z",))
    return Path(out)


def polyline(points):
    return polygon(points, closed=False)


def rect(x, y, w, h):
    return Path([("M", x, y), ("L", x + w, y), ("L", x + w, y + h), ("L", x, y + h), ("Z",)])


def rounded_rect(x, y, w, h, r):
    r = max(0.0, min(r, w / 2, h / 2))
    if r == 0:
        return rect(x, y, w, h)
    k = r * KAPPA
    p = Path().M(x + r, y).L(x + w - r, y)
    p.C(x + w - r + k, y, x + w, y + r - k, x + w, y + r)
    p.L(x + w, y + h - r)
    p.C(x + w, y + h - r + k, x + w - r + k, y + h, x + w - r, y + h)
    p.L(x + r, y + h)
    p.C(x + r - k, y + h, x, y + h - r + k, x, y + h - r)
    p.L(x, y + r)
    p.C(x, y + r - k, x + r - k, y, x + r, y)
    return p.Z()


def ellipse(cx, cy, rx, ry, rot=0.0):
    kx, ky = rx * KAPPA, ry * KAPPA
    p = Path().M(cx + rx, cy)
    p.C(cx + rx, cy + ky, cx + kx, cy + ry, cx, cy + ry)
    p.C(cx - kx, cy + ry, cx - rx, cy + ky, cx - rx, cy)
    p.C(cx - rx, cy - ky, cx - kx, cy - ry, cx, cy - ry)
    p.C(cx + kx, cy - ry, cx + rx, cy - ky, cx + rx, cy)
    p.Z()
    return p.rotate(rot, cx, cy) if rot else p


def circle(cx, cy, r):
    return ellipse(cx, cy, r, r)


def arc_points(cx, cy, r, a0, a1):
    """Cubic segments approximating a circular arc from a0 to a1 (radians)."""
    segs = max(1, int(math.ceil(abs(a1 - a0) / (math.pi / 2))))
    da = (a1 - a0) / segs
    k = 4 / 3 * math.tan(da / 4)
    out = []
    for i in range(segs):
        t0, t1 = a0 + i * da, a0 + (i + 1) * da
        x0, y0 = cx + r * math.cos(t0), cy + r * math.sin(t0)
        x3, y3 = cx + r * math.cos(t1), cy + r * math.sin(t1)
        x1, y1 = x0 - k * r * math.sin(t0), y0 + k * r * math.cos(t0)
        x2, y2 = x3 + k * r * math.sin(t1), y3 - k * r * math.cos(t1)
        out.append((x1, y1, x2, y2, x3, y3))
    return out


def arc(cx, cy, r, a0, a1, path=None, move=True):
    p = path or Path()
    if move:
        p.M(cx + r * math.cos(a0), cy + r * math.sin(a0))
    for seg in arc_points(cx, cy, r, a0, a1):
        p.C(*seg)
    return p


def star(cx, cy, r1, r2, n, rot=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = rot + i * math.pi / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return polygon(pts)


def regular_polygon(cx, cy, r, n, rot=-math.pi / 2):
    return polygon([(cx + r * math.cos(rot + 2 * math.pi * i / n),
                     cy + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)])


def smooth_closed(points, tension=1.0):
    """Closed Catmull-Rom spline through points, as cubic beziers."""
    n = len(points)
    p = Path().M(*points[0])
    for i in range(n):
        p0, p1, p2, p3 = points[i - 1], points[i], points[(i + 1) % n], points[(i + 2) % n]
        t = tension / 6
        p.C(p1[0] + (p2[0] - p0[0]) * t, p1[1] + (p2[1] - p0[1]) * t,
            p2[0] - (p3[0] - p1[0]) * t, p2[1] - (p3[1] - p1[1]) * t, *p2)
    return p.Z()


def smooth_open(points, path=None, move=True, tension=1.0):
    p = path or Path()
    if move:
        p.M(*points[0])
    n = len(points)
    for i in range(n - 1):
        p0 = points[i - 1] if i > 0 else points[i]
        p1, p2 = points[i], points[i + 1]
        p3 = points[i + 2] if i + 2 < n else points[i + 1]
        t = tension / 6
        p.C(p1[0] + (p2[0] - p0[0]) * t, p1[1] + (p2[1] - p0[1]) * t,
            p2[0] - (p3[0] - p1[0]) * t, p2[1] - (p3[1] - p1[1]) * t, *p2)
    return p


def smooth_area(curve, rest=(), curve2=None):
    """A filled shape whose edge follows `curve` as a smooth curve, then runs straight through the `rest` points
    (e.g. the bottom corners), or along a second smooth curve `curve2`, and closes."""
    p = smooth_open(list(curve))
    for q in rest:
        p.L(*q)
    if curve2:
        p.L(*curve2[0])
        smooth_open(list(curve2), path=p, move=False)
    return p.Z()


def blob(rng, cx, cy, r, n=8, wobble=0.28):
    pts = []
    off = rng.uniform(0, math.tau)
    for i in range(n):
        a = off + math.tau * i / n
        rr = r * (1 + rng.uniform(-wobble, wobble))
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return smooth_closed(pts)


# ---------------------------------------------------------------- color

@functools.lru_cache(maxsize=8192)
def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(v)))) for v in rgb)


@functools.lru_cache(maxsize=65536)
def mix(a, b, t):
    ra, rb = hex_to_rgb(a), hex_to_rgb(b)
    return rgb_to_hex([ra[i] + (rb[i] - ra[i]) * t for i in range(3)])


@functools.lru_cache(maxsize=65536)
def shade(c, amt):
    """amt > 0 lightens toward white, < 0 darkens toward black."""
    return mix(c, "#FFFFFF", amt) if amt >= 0 else mix(c, "#000000", -amt)


def luminance(c):
    r, g, b = [v / 255 for v in hex_to_rgb(c)]
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)
