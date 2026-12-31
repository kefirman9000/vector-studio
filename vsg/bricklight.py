"""The light on the toy bricks (bricks.py, bricks2.py, bricks3.py, bricks4.py): shadows that bricks throw on one another and on the table, darker corners, bright edges, round studs.
Everything is worked out as plain shapes of one colour each, so the files stay clean vectors.

The light comes from the upper left: along -u, a little from +v (the side seen on the left), and from above. A point that is one unit high throws its shadow D away."""
import math

import pyclipper as pc

from . import iso, params
from .core import Path, Shape, mix, polygon, shade, smooth_closed

TAU = math.tau
D = (0.62, -0.28)                       # where shadows go on a level face, for every unit of height
SIDE = (D[0] / -D[1], -1 / -D[1])       # and on a face seen on the left: (along u, along z) for every unit in front of it
SC = 1000.0
NIGHT = "#0B1130"                       # what shadows are mixed with
SHADE = 0.36


def real():
    """Is the light worked out? Not when the clean look is asked for, and not for designs from before there was a choice."""
    p = params.get()
    return p.brk_finish == "real" or p.brk_finish == "auto" and p.word_set >= 8


def dim(c, k=SHADE):
    return mix(c, NIGHT, k)


# ------------------------------------------------------------------ areas (lists of rings, holes turned the other way)
def _hull(P):
    P = sorted(set(P))
    if len(P) < 3:
        return P

    def half(Q):
        out = []
        for p in Q:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out
    a, b = half(P), half(P[::-1])
    return a[:-1] + b[:-1]


def swept(a0, b0, a1, b1, d, near=0.0, far=1.0):
    """A rectangle drawn along d from near to far, as one ring."""
    return _hull([(int(round((a + d[0] * t) * SC)), int(round((b + d[1] * t) * SC))) for t in (near, far) for a in (a0, a1) for b in (b0, b1)])


def join(rings):
    rings = [r for r in rings if len(r) > 2]
    if not rings:
        return []
    c = pc.Pyclipper()
    c.AddPaths(rings, pc.PT_SUBJECT, True)
    return c.Execute(pc.CT_UNION, pc.PFT_NONZERO, pc.PFT_NONZERO)


def moved(area, dx, dy):
    dx, dy = int(round(dx * SC)), int(round(dy * SC))
    return [[(x + dx, y + dy) for x, y in r] for r in area]


def cut(area, x0, y0, x1, y1):
    """The part of an area inside a rectangle."""
    if not area:
        return []
    c = pc.Pyclipper()
    try:
        c.AddPaths(area, pc.PT_SUBJECT, True)
        c.AddPath([(int(round(x * SC)), int(round(y * SC))) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], pc.PT_CLIP, True)
    except pc.ClipperException:
        return []
    return [r for r in c.Execute(pc.CT_INTERSECTION, pc.PFT_NONZERO, pc.PFT_NONZERO) if abs(pc.Area(r)) > 0.004 * SC * SC]


def grown(area, by):
    o = pc.PyclipperOffset(2.0, 0.02 * SC)
    try:
        o.AddPaths(area, pc.JT_ROUND, pc.ET_CLOSEDPOLYGON)
        return o.Execute(by * SC)
    except pc.ClipperException:
        return []


def inside(area, x, y):
    p, n = (int(round(x * SC)), int(round(y * SC))), 0
    for r in area:
        if pc.PointInPolygon(p, r):
            n += 1 if pc.Orientation(r) else -1
    return n > 0


def path(area, at):
    """An area as one path; at(x, y) puts a point of it on the page."""
    out = Path()
    for r in area:
        out.extend(polygon([at(x / SC, y / SC) for x, y in r]))
    return out


# ------------------------------------------------------------------ shadows in a build of cells
def _runs(cells):
    """Cells (x, y) of one floor as few rectangles (x0, y0, x1, y1)."""
    rows, out, live = {}, [], {}
    for x, y in cells:
        rows.setdefault(y, set()).add(x)
    for y in sorted(rows):
        now = {}
        for a, b in spans(rows[y]):
            now[a, b] = live.pop((a, b))[0] if (a, b) in live and live[a, b][1] == y else y, y + 1
        out += [(a, y0, b, y1) for (a, b), (y0, y1) in live.items()]
        live = now
    return out + [(a, y0, b, y1) for (a, b), (y0, y1) in live.items()]


class Shadows:
    """Where it is dark in a build. cells: those that are filled; flying: bricks on their way (x0, y0, x1, y1, height of the underside)."""

    def __init__(o, cells, hz, flying=()):
        o.hz = hz
        by, front = {}, {}
        for x, y, z in cells:
            by.setdefault(z, []).append((x, y))
            front.setdefault(y, []).append((x, z))
        top = max(by, default=-1)
        air = {}
        for x0, y0, x1, y1, h in flying:
            k = min(top + 1, max(0, int(h // hz)))
            air.setdefault(k, []).append(swept(x0, y0, x1, y1, D, h - k * hz, h - k * hz + hz))
        S = join(air.get(top + 1, []))
        o.level = {top + 1: S}                                                 # height (in floors) -> what lies in shadow there
        for k in range(top, -1, -1):
            S = join(moved(S, D[0] * hz, D[1] * hz) + [swept(*r, D, 0, hz) for r in _runs(by.get(k, []))] + air.get(k, []))
            o.level[k] = S
        o.wall, T = {}, []                                                     # v of a face seen on the left -> (u, z) in shadow
        if front:
            for v in range(max(front), min(front) - 1, -1):
                o.wall[v] = T = join(moved(T, *SIDE) + [swept(a, b * hz, c, d * hz, SIDE) for a, b, c, d in _runs(front.get(v, []))])
                x0, y0, x1, y1 = -1e4, 0, 1e4, 1e4
                o.wall[v] = T = cut(T, x0, y0, x1, y1)                          # nothing below the ground

    def on(o, z):
        return o.level.get(z, [])

    def on_wall(o, v):
        return o.wall.get(v, [])

    def bit(o, z, x, y):
        """The shadows at the height z about the place (x, y), for anything up to 4 studs long: a large field is not searched through for every brick."""
        i, j = math.floor(x / 8), math.floor(y / 8)
        kept = o.__dict__.setdefault("bits", {})
        if (z, i, j) not in kept:
            D = o.on(z)
            kept[z, i, j] = cut(D, 8 * i - 1, 8 * j - 1, 8 * i + 13, 8 * j + 13) if D else D
        return kept[z, i, j]


# ------------------------------------------------------------------ on the table
def soft(doc, kit, area, z, bg, dark=0.34, wide=0.9, layer="Shadow", first=True):
    """A shadow with a soft rim on a level at height z."""
    if not area:
        return
    if layer not in [n for n, _s in doc.layers]:
        doc.layers.insert(0, (layer, []))
    n = 9
    for i in range(n):
        k = i / (n - 1)
        a = grown(area, wide * (0.75 - 1.05 * k))
        if a:
            ease = k * k * (3 - 2 * k)
            doc.layer(layer).append(Shape(path(a, lambda x, y: kit.at(x, y, z)), fill=mix(bg, mix(bg, NIGHT, 0.8), dark * (0.04 + 0.96 * ease))))


# ------------------------------------------------------------------ studs
def stud(kit, u, v, z, col, dark=False, r=0.30, h=0.2):
    """A round stud: its shadow, its side in four tones, a bright rim, and its top."""
    cast = kit.__dict__.get("cast")
    if cast is not None:
        got = cast.get((col, dark, r, h))
        x, y = kit.at(u, v, z)
        if got is None:
            keep, doc = kit.doc, type("Mold", (), {})()
            shapes = []
            doc.add, doc.layer = (lambda _n, sh: shapes.append(sh)), (lambda _n: shapes)
            kit.doc, kit.cast = doc, None
            stud(kit, u, v, z, col, dark, r, h)
            kit.doc, kit.cast = keep, cast
            got = cast[col, dark, r, h] = x, y, shapes
        dx, dy = x - got[0], y - got[1]
        for sh in got[2]:
            cmds = [(c[0], c[1] + dx, c[2] + dy) if len(c) == 3 else (c[0], c[1] + dx, c[2] + dy, c[3] + dx, c[4] + dy, c[5] + dx, c[6] + dy) if len(c) == 7 else c for c in sh.path.cmds]
            kit.doc.add(kit.layer, Shape(Path(cmds), sh.fill, sh.stroke, sh.width, sh.cap, sh.join, evenodd=sh.evenodd))
        return
    if "ring24" not in kit.__dict__:
        kit.ring24 = R = [iso.P(math.cos(TAU * i / 24), math.sin(TAU * i / 24), 0) for i in range(24)]
        a, b = min(range(24), key=lambda i: R[i][0]), max(range(24), key=lambda i: R[i][0])
        ways = [[(a + k) % 24 for k in range((b - a) % 24 + 1)], [(a - k) % 24 for k in range((a - b) % 24 + 1)]]
        kit.near = max(ways, key=lambda L: sum(R[i][1] for i in L) / len(L))
    x, y = kit.at(u, v, z)
    s, R, up = kit.s, kit.ring24, (kit.up / 0.2) * h * kit.s
    base = dim(col) if dark else col
    thin = kit.__dict__.get("thin", False)
    if thin:
        if not dark:
            dx, dy = iso.P(D[0] * h * 0.8, D[1] * h * 0.8, 0)
            kit.put(smooth_closed([(x + (p[0] * r * 1.12 + dx) * s, y + (p[1] * r * 1.12 + dy) * s) for p in R[::4]]), dim(col, 0.20))
    elif not dark:                                                              # its own shadow on the brick
        dx, dy = iso.P(D[0] * h, D[1] * h, 0)
        q = [(x + (p[0] * r * 1.06) * s, y + (p[1] * r * 1.06) * s) for p in R[::2]]
        q += [(a + dx * s, b + dy * s) for a, b in q]
        kit.put(smooth_closed(_ring(q)), shade(dim(col, 0.24), 0.0))
    else:
        kit.put(smooth_closed([(x + p[0] * r * 1.12 * s, y + p[1] * r * 1.12 * s) for p in R[::2]]), shade(base, -0.10))
    low = [(x + R[i][0] * r * s, y + R[i][1] * r * s) for i in kit.near]
    if thin:                                                                  # small and many: a side and a top, no more
        L = low[::3] if (len(low) - 1) % 3 == 0 else low[::2]
        kit.put(polygon(L + [(p[0], p[1] + up) for p in reversed(L)]), shade(base, -0.13))
        kit.put(smooth_closed([(x + p[0] * r * s, y + p[1] * r * s + up) for p in R[::4]]), shade(base, 0.06 if dark else 0.20))
        return
    n = len(low) - 1
    cuts = [0, round(n * 0.16), round(n * 0.46), round(n * 0.74), n] if kit.fine else [0, round(n * 0.5), n]
    tones = (-0.10, 0.0, -0.17, -0.32) if kit.fine else (-0.05, -0.25)
    for a, b, k in reversed(list(zip(cuts, cuts[1:], tones))):
        L = low[a:b + 1]
        c = shade(base, k * (0.6 if dark else 1))
        kit.put(polygon(L + [(p[0], p[1] + up) for p in reversed(L)]), c)
    top = [(x + p[0] * r * s, y + p[1] * r * s + up) for p in R[::2]]
    kit.put(smooth_closed(top), shade(base, 0.12 if dark else 0.36))
    e = 0.016 * s
    kit.put(smooth_closed([(x + p[0] * r * 0.89 * s + e, y + p[1] * r * 0.89 * s + up + e * 0.8) for p in R[::2]]), shade(base, 0.04 if dark else 0.11))


def _ring(P):
    """The hull of points on the page."""
    return _hull([(round(a, 2), round(b, 2)) for a, b in P])


def stud_above(add, x, y, s, c, fine=True):
    """A stud seen straight from above, its middle at (x, y)."""
    from .core import circle
    r = s * 0.31
    dx, dy = s * 0.13, s * 0.17
    q = [(x + math.cos(TAU * i / 16) * r * 1.02, y + math.sin(TAU * i / 16) * r * 1.02) for i in range(16)]
    add(Shape(smooth_closed(_ring(q + [(a + dx, b + dy) for a, b in q])), fill=dim(c, 0.27)))
    if fine:
        add(Shape(circle(x, y, r), fill=shade(c, -0.10)))
        add(Shape(circle(x - s * 0.012, y - s * 0.016, r * 0.95), fill=shade(c, 0.38)))
        add(Shape(circle(x + s * 0.012, y + s * 0.016, r * 0.87), fill=shade(c, 0.09)))
    else:
        add(Shape(circle(x, y, r), fill=shade(c, 0.13)))


def plate_above(add, x, y, w, h, s, c):
    """The bright and the dark edge of a plate seen from above."""
    e = s * 0.035
    add(Shape(polygon([(x + e, y + h - e), (x + e, y + e), (x + w - e, y + e)], closed=False), stroke=shade(c, 0.20), width=s * 0.045, cap="butt", join="miter"))
    add(Shape(polygon([(x + e, y + h - e), (x + w - e, y + h - e), (x + w - e, y + e)], closed=False), stroke=dim(c, 0.17), width=s * 0.045, cap="butt", join="miter"))


# ------------------------------------------------------------------ faces
def spans(on):
    """Whole numbers as runs (first, last + 1)."""
    out = []
    for k in sorted(on):
        if out and out[-1][1] == k:
            out[-1][1] = k + 1
        else:
            out.append([k, k + 1])
    return out


def edge(kit, a, b, c, w=0.05):
    """A bright line where a brick's rounded edge catches the light."""
    (x0, y0), (x1, y1) = kit.at(*a), kit.at(*b)
    k = 0.02
    kit.doc.add(kit.layer, Shape(polygon([(x0 + (x1 - x0) * k, y0 + (y1 - y0) * k), (x1 - (x1 - x0) * k, y1 - (y1 - y0) * k)], closed=False), stroke=c, width=max(kit.rim * 1.2, kit.s * w), cap="butt"))


def glint(kit, at, c):
    """Two slanting bands of light on a pane. at(p, q): a point of the face, p along it, q up, both 0 ... 1."""
    for a, b in ((0.16, 0.40), (0.50, 0.60)):
        kit.put(polygon([at(a, 0.04), at(b, 0.04), at(min(0.98, b + 0.26), 0.96), at(min(0.98, a + 0.26), 0.96)]), shade(c, 0.34))


def wheel(kit, u, z, r, v0, v1, rim, up=0.0):
    """A round wheel whose outer side (at v1) is seen on the left; its tread shows from v0 on."""
    n, at = 40, kit.at
    ring = lambda q, v: [at(u + q * r * math.cos(TAU * i / n), v, z + up + q * r * math.sin(TAU * i / n)) for i in range(n)]  # noqa: E731
    back, front = ring(1, v0), ring(1, v1)
    for i in range(0, n, 2):                                                  # the tread, lighter on top
        a = TAU * (i + 1) / n
        if math.cos(a) + math.sin(a) > -0.05:                                  # turned to the viewer
            j, k = (i + 1) % n, (i + 2) % n
            kit.put(polygon([back[i], back[j], back[k], front[k], front[j], front[i]]), shade("#1B1D23", 0.05 + 0.20 * max(0.0, math.sin(a)) ** 2))
    kit.put(polygon(front), "#2C2F37")
    kit.put(polygon(ring(0.90, v1)), "#22242B")
    kit.put(polygon(ring(0.64, v1)), shade(rim, 0.28))
    kit.put(polygon(ring(0.58, v1)), shade(rim, -0.10))
    for k in range(5):                                                        # openings between the spokes
        a = TAU * k / 5 + 0.3
        P = [(0.22, a - 0.34), (0.50, a - 0.42), (0.52, a), (0.50, a + 0.42), (0.22, a + 0.34)]
        kit.put(polygon([at(u + q * r * math.cos(b), v1, z + up + q * r * math.sin(b)) for q, b in P]), shade(rim, -0.42))
    kit.put(polygon(ring(0.13, v1)), shade(rim, 0.30))
    arc = [at(u + 0.95 * r * math.cos(b), v1, z + up + 0.95 * r * math.sin(b)) for b in (2.9 - 0.12 * k for k in range(12))]
    kit.doc.add(kit.layer, Shape(polygon(arc, closed=False), stroke="#565B68", width=max(kit.rim, kit.s * 0.05)))
