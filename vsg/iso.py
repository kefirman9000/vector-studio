"""Isometric scenes: a small 3D engine (boxes, gable roofs, cylinders, trees) with depth sorting, and
scenes built on it - city block, house, office desk, server room, factory, floating island, growth chart,
living room, shop, cube field, solar and wind farm, phone with floating apps, delivery warehouse and a
cafe. Everything is generic (no brands, no real buildings).

World axes: u runs to the lower right, v to the lower left, z up. The viewer sees the top (+z), the
"left" face (+v side) and the "right" face (+u side). Light comes from the upper left.
"""
import math

from .core import Doc, Shape, Path, rect as rect_, polygon, circle, ellipse, shade, mix, contrast, luminance, sweep, rounded_rect
from .params import S, var, get
from .tech import _dark_bg

C30, S30 = math.cos(math.pi / 6), 0.5
EPS = 1e-6


# The view: classic isometric by default. set_view() turns it (u and v run down at different angles) and changes how
# steeply we look down. Every face that shows in classic isometric (+u, +v, top) still shows, so depth sorting holds.
_V = {"ca": C30, "sa": S30, "cb": C30, "sb": S30, "k": 1.0, "kz": 1.0, "default": True}
SCENES = [0]          # how many scenes were drawn (the phone page uses it to tell 3D designs apart)


def set_view(turn=0.0, tilt=1.0):
    turn = max(-1.0, min(1.0, float(turn or 0.0)))
    tilt = max(0.6, min(1.4, float(tilt or 1.0)))
    a, b = math.radians(30 + 24 * turn), math.radians(30 - 24 * turn)
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    k = 1.0 / math.sqrt(0.75 / max(1e-6, (ca * ca + cb * cb) / 2))
    _V.update(ca=ca, sa=sa, cb=cb, sb=sb, k=k, kz=tilt, default=(abs(turn) < 1e-9 and abs(tilt - 1.0) < 1e-9))


def P(u, v, z):
    if _V["default"]:
        return ((u - v) * C30, (u + v) * S30 - z)
    k = _V["k"]
    return ((u * _V["ca"] - v * _V["cb"]) * k, (u * _V["sa"] + v * _V["sb"]) * k - z * _V["kz"])


def faces(col):
    """top, left (+v) and right (+u) face colors for a base color."""
    return col, shade(col, -0.13), shade(col, -0.3)


def ell_pts(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=28):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


class Item:
    __slots__ = ("b", "shapes", "key")

    def __init__(self, b):
        self.b = b
        self.shapes = []
        self.key = (b[0] + b[3]) / 2 + (b[1] + b[4]) / 2 + (b[2] + b[5]) / 2

    def add(self, layer, shape):
        self.shapes.append((layer, shape))
        return shape

    def grow(self, u0, v0, z0, u1, v1, z1):
        b = self.b
        self.b = (min(b[0], u0, u1), min(b[1], v0, v1), min(b[2], z0, z1), max(b[3], u0, u1), max(b[4], v0, v1), max(b[5], z0, z1))
        b = self.b
        self.key = (b[0] + b[3]) / 2 + (b[1] + b[4]) / 2 + (b[2] + b[5]) / 2


_LIVE = [None]                                          # (rng, size of people, how many, plants) while an older scene is drawn


def _behind(doc, rng, b, at):
    """A clear colour, something quiet and a shadow behind a scene."""
    W, H = doc.width, doc.height
    bg = doc.background
    dark = luminance(bg) < 0.3
    c = mix(bg, "#FFFFFF" if dark else "#000000", 0.055)
    c2 = mix(bg, "#FFFFFF", 0.16)
    m = min(W, H)
    t = rng.choice(["disc", "rings", "rays", "dots"])
    if t == "disc":
        doc.add("Backdrop", Shape(circle(W / 2, H / 2, m * 0.46), fill=c2))
    elif t == "rings":
        for q in range(int(math.hypot(W, H) / m / 0.26) + 1, 0, -1):
            doc.add("Backdrop", Shape(circle(W / 2, H / 2, m * 0.13 * q), fill=c if q % 2 else bg))
    elif t == "rays":
        far = math.hypot(W, H)
        for q in range(18):
            a0, a1 = math.tau * q / 18, math.tau * (q + 0.5) / 18
            doc.add("Backdrop", Shape(polygon([(W / 2, H / 2), (W / 2 + far * math.cos(a0), H / 2 + far * math.sin(a0)), (W / 2 + far * math.cos(a1), H / 2 + far * math.sin(a1))]), fill=c))
    else:
        p = m * 0.055
        for j in range(int(H / p) + 2):
            for i in range(int(W / p) + 2):
                doc.add("Backdrop", Shape(circle((i + 0.5 * (j % 2)) * p, j * p, m * 0.006), fill=c))
    e, z = 0.055 * (b[3] - b[0]), b[2] - 0.05 * (b[3] - b[0])
    if b[5] - b[2] < 1.6 or b[2] > -0.8:
        doc.add("Backdrop", Shape(polygon([at(*P(u, v, z)) for u, v in ((b[0] - e, b[1] - e), (b[3] + e, b[1] - e), (b[3] + e, b[4] + e), (b[0] - e, b[4] + e))]), fill=mix(bg, "#000000", 0.2)))


class Scene:
    def __init__(self):
        SCENES[0] += 1
        self.items = []
        self.flat = []          # 2D extras drawn on top in screen coordinates at scale 1 (clouds, smoke, arrows)
        self.back = []          # 2D extras drawn behind the scene
        self.clouds = None

    # ---------------------------------------------------------------- primitives
    def item(self, u0, v0, z0, u1, v1, z1):
        it = Item((min(u0, u1), min(v0, v1), min(z0, z1), max(u0, u1), max(v0, v1), max(z0, z1)))
        self.items.append(it)
        return it

    def box(self, u, v, z, du, dv, dz, col, layer="Scene", top=None, left=None, right=None, it=None):
        if it:
            it.grow(u, v, z, u + du, v + dv, z + dz)
        it = it or self.item(u, v, z, u + du, v + dv, z + dz)
        t, l, r = faces(col)
        u1, v1, z1 = u + du, v + dv, z + dz
        it.add(layer, Shape(polygon([P(u, v1, z), P(u1, v1, z), P(u1, v1, z1), P(u, v1, z1)]), fill=left or l))
        it.add(layer, Shape(polygon([P(u1, v, z), P(u1, v1, z), P(u1, v1, z1), P(u1, v, z1)]), fill=right or r))
        it.add(layer, Shape(polygon([P(u, v, z1), P(u1, v, z1), P(u1, v1, z1), P(u, v1, z1)]), fill=top or t))
        return it

    def quad(self, it, pts, fill, layer="Detail"):
        """A flat polygon given in world coordinates (on a face, the floor, a slope)."""
        return it.add(layer, Shape(polygon([P(*p) for p in pts]), fill=fill))

    def on_left(self, it, v, u0, z0, u1, z1, fill, layer="Detail"):        # a rectangle on a +v face
        return self.quad(it, [(u0, v, z0), (u1, v, z0), (u1, v, z1), (u0, v, z1)], fill, layer)

    def on_right(self, it, u, v0, z0, v1, z1, fill, layer="Detail"):       # a rectangle on a +u face
        return self.quad(it, [(u, v0, z0), (u, v1, z0), (u, v1, z1), (u, v0, z1)], fill, layer)

    def on_top(self, it, z, u0, v0, u1, v1, fill, layer="Detail"):
        return self.quad(it, [(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)], fill, layer)

    def gable(self, u, v, z, du, dv, h, col, along="u", it=None, layer="Roofs", end=None, over=0.12, between=None):
        """A gable roof sitting on a box top at height z. along = the direction of the ridge."""
        if it:
            it.grow(u - over, v - over, z, u + du + over, v + dv + over, z + h)
        it = it or self.item(u - over, v - over, z, u + du + over, v + dv + over, z + h)
        u0, v0, u1, v1 = u - over, v - over, u + du + over, v + dv + over
        lit, dark = shade(col, 0.06), shade(col, -0.22)
        endc = end or shade(col, -0.35)
        if along == "u":
            vm = (v + v + dv) / 2
            it.add(layer, Shape(polygon([P(u0, v0, z), P(u1, v0, z), P(u1, vm, z + h), P(u0, vm, z + h)]), fill=lit))
            if between:
                between(it)
            it.add(layer, Shape(polygon([P(u + du, v, z), P(u + du, v + dv, z), P(u + du, vm, z + h)]), fill=endc))
            it.add(layer, Shape(polygon([P(u0, v1, z), P(u1, v1, z), P(u1, vm, z + h), P(u0, vm, z + h)]), fill=shade(col, -0.08)))
        else:
            um = (u + u + du) / 2
            it.add(layer, Shape(polygon([P(u0, v0, z), P(u0, v1, z), P(um, v1, z + h), P(um, v0, z + h)]), fill=lit))
            it.add(layer, Shape(polygon([P(u, v + dv, z), P(u + du, v + dv, z), P(um, v + dv, z + h)]), fill=shade(endc, 0.12)))
            it.add(layer, Shape(polygon([P(u1, v0, z), P(u1, v1, z), P(um, v1, z + h), P(um, v0, z + h)]), fill=dark))
        return it

    def cyl(self, u, v, z, r, h, col, layer="Scene", top=None, it=None):
        if it:
            it.grow(u - r, v - r, z, u + r, v + r, z + h)
        it = it or self.item(u - r, v - r, z, u + r, v + r, z + h)
        if not _V["default"]:                    # a turned view: build the cylinder from projected circle points
            n = 32
            bot = [P(u + r * math.cos(t), v + r * math.sin(t), z) for t in [math.tau * i / n for i in range(n)]]
            tp = [P(u + r * math.cos(t), v + r * math.sin(t), z + h) for t in [math.tau * i / n for i in range(n)]]
            lo = min(range(n), key=lambda i: bot[i][0])
            hi = max(range(n), key=lambda i: bot[i][0])
            run1, i = [], lo
            while True:
                run1.append(i)
                if i == hi:
                    break
                i = (i + 1) % n
            run2, i = [], lo
            while True:
                run2.append(i)
                if i == hi:
                    break
                i = (i - 1) % n
            front = run1 if sum(bot[j][1] for j in run1) / len(run1) > sum(bot[j][1] for j in run2) / len(run2) else run2
            t_, l_, r_ = faces(col)
            half = front[:len(front) // 2 + 1]
            it.add(layer, Shape(polygon([tp[lo]] + [bot[j] for j in front] + [tp[hi]]), fill=r_))
            it.add(layer, Shape(polygon([tp[lo]] + [bot[j] for j in half] + [tp[half[-1]]]), fill=l_))
            it.add(layer, Shape(polygon(tp), fill=top or t_))
            return it
        rx, ry = r * math.sqrt(2) * C30, r * math.sqrt(2) * S30
        bx, by = P(u, v, z)
        tx, ty = P(u, v, z + h)
        t, l, rr = faces(col)
        it.add(layer, Shape(polygon([(tx - rx, ty), (tx, ty)] + ell_pts(bx, by, rx, ry, math.pi / 2, math.pi)), fill=l))
        it.add(layer, Shape(polygon([(tx, ty), (tx + rx, ty)] + ell_pts(bx, by, rx, ry, 0, math.pi / 2)), fill=rr))
        it.add(layer, Shape(ellipse(tx, ty, rx, ry), fill=top or t))
        return it

    def tree(self, u, v, z, h, col, kind="round", trunk="#8D6E63", layer="Trees"):
        r = h * 0.32
        R0 = r * 1.15 * 0.85          # the canopy as a ball in world units
        it = self.item(u - R0, v - R0, z, u + R0, v + R0, z + h * 0.62 + R0 if kind != "pine" else z + h * 1.05)
        tw = h * 0.07
        self.box(u - tw / 2, v - tw / 2, z, tw, tw, h * 0.45, trunk, layer, it=it)
        cx, cy = P(u, v, z + h * 0.62)
        R = r * 1.15
        if kind == "pine":
            bx, by = P(u, v, z + h * 0.25)
            ax, ay = P(u, v, z + h * 1.05)
            w = R * 1.05
            it.add(layer, Shape(polygon([(ax, ay), (bx - w, by), (bx, by + w * 0.28)]), fill=shade(col, 0.05)))
            it.add(layer, Shape(polygon([(ax, ay), (bx + w, by), (bx, by + w * 0.28)]), fill=shade(col, -0.22)))
        elif kind == "bush":
            for dx, dy, k in ((-0.45, 0.25, 0.72), (0.45, 0.25, 0.72), (0, 0, 0.9)):
                it.add(layer, Shape(circle(cx + dx * R, cy + dy * R + h * 0.2, R * k), fill=col if dx <= 0 else shade(col, -0.15)))
        else:
            it.add(layer, Shape(circle(cx, cy, R), fill=shade(col, -0.18)))
            it.add(layer, Shape(circle(cx - R * 0.16, cy - R * 0.14, R * 0.82), fill=col))
            it.add(layer, Shape(circle(cx - R * 0.38, cy - R * 0.38, R * 0.26), fill=shade(col, 0.18)))
        return it

    def windows(self, it, u, v, z, du, dv, dz, col, rows=None, cols_u=None, cols_v=None, gap=0.22, glass2=None):
        """Window grid on the two visible faces of a box."""
        rows = rows or max(1, int(dz / 0.55))
        cols_u = cols_u or max(1, int(du / 0.45))
        cols_v = cols_v or max(1, int(dv / 0.45))
        g2 = glass2 or shade(col, -0.25)
        zh = (dz - gap) / rows
        for i in range(rows):
            z0 = z + gap + i * zh
            z1 = z0 + zh - gap
            if z1 - z0 < 0.04:
                continue
            uw = (du - gap) / cols_u
            for j in range(cols_u):
                a = u + gap + j * uw
                self.on_left(it, v + dv, a, z0, a + uw - gap, z1, col)
            vw = (dv - gap) / cols_v
            for j in range(cols_v):
                a = v + gap + j * vw
                self.on_right(it, u + du, a, z0, a + vw - gap, z1, g2)

    # ---------------------------------------------------------------- output
    def ordered(self):
        """Painter's order: an item goes after everything it is in front of."""
        its = self.items
        n = len(its)
        self.ambiguous = []
        sb = []
        for it in its:          # screen extent of what is actually drawn
            bbs = [sh.bbox() for _, sh in it.shapes] or [(0, 0, 0, 0)]
            sb.append((min(b[0] for b in bbs), max(b[2] for b in bbs), min(b[1] for b in bbs), max(b[3] for b in bbs)))
        after = [[] for _ in range(n)]
        indeg = [0] * n
        for i in range(n):
            a = its[i].b
            for j in range(i + 1, n):
                b = its[j].b
                if sb[i][1] <= sb[j][0] + EPS or sb[j][1] <= sb[i][0] + EPS or sb[i][3] <= sb[j][2] + EPS or sb[j][3] <= sb[i][2] + EPS:
                    continue
                if a[3] <= b[0] + EPS or a[4] <= b[1] + EPS or a[5] <= b[2] + EPS:
                    first, second = i, j
                elif b[3] <= a[0] + EPS or b[4] <= a[1] + EPS or b[5] <= a[2] + EPS:
                    first, second = j, i
                else:
                    self.ambiguous.append((its[i], its[j]))
                    first, second = (i, j) if its[i].key <= its[j].key else (j, i)
                after[first].append(second)
                indeg[second] += 1
        import heapq
        heap = [(its[i].key, i) for i in range(n) if indeg[i] == 0]
        heapq.heapify(heap)
        out, done = [], [False] * n
        while len(out) < n:
            if not heap:                    # a cycle: take the farthest remaining item
                i = min((k for k in range(n) if not done[k]), key=lambda k: its[k].key)
                indeg[i] = 0
                heapq.heappush(heap, (its[i].key, i))
            _, i = heapq.heappop(heap)
            if done[i]:
                continue
            done[i] = True
            out.append(its[i])
            for j in after[i]:
                indeg[j] -= 1
                if indeg[j] == 0 and not done[j]:
                    heapq.heappush(heap, (its[j].key, j))
        return out

    def _enliven(self, live):
        """People, and plants outdoors, on the free parts of the ground."""
        rng, size, n, green = live
        if not self.items:
            return None
        g = max(self.items, key=lambda it: (it.b[3] - it.b[0]) * (it.b[4] - it.b[1]))
        u0, v0, _z, u1, v1, z1 = g.b
        walls = [it.b for it in self.items if it is not g]
        if z1 > 1.5:                                                          # a room: its floor lies at 0
            z1 = 0
        put = []

        def spot(m):
            for _ in range(60):
                u, v = rng.uniform(u0 + 0.3, u1 - 0.3), rng.uniform(v0 + 0.3, v1 - 0.3)
                if any(b[0] - m < u < b[3] + m and b[1] - m < v < b[4] + m and b[2] < z1 + 1.2 for b in walls) or any(abs(u - a) + abs(v - b) < 0.55 * size * 0.5 + 0.25 for a, b in put):
                    continue
                put.append((u, v))
                return u, v
        from . import iso2
        iso2._people(self, rng, [q for q in (spot(0.1 * size + 0.05) for _ in range(n)) if q], z=z1, size=size)
        for _ in range(green):
            q = spot(0.3)
            if q:
                t = rng.random()
                if t < 0.45 and (q[0] - u0) / (u1 - u0) + (q[1] - v0) / (v1 - v0) < 1.1:
                    self.tree(*q, z1, rng.uniform(0.9, 1.5), rng.choice(GRASS + ["#2E7D32"]), rng.choice(["round", "pine"]))
                else:
                    self.tree(*q, z1, rng.uniform(0.35, 0.55), rng.choice(GRASS + ["#4E9F4B"]), "bush")
        return g.b

    def render(self, doc, box, fill=0.9, back_layer="Background"):
        live = _LIVE[0]
        ground = self._enliven(live) if live else None
        if ground:
            fill = min(1.0, fill + 0.09)
        # The sorted scene goes into ONE layer: a document draws layer by layer, so splitting the
        # scene into named layers (trees, boxes...) would undo the back-to-front order.
        shapes = [(l, s) for l, s in self.back]
        for it in self.ordered():
            shapes.extend(("Isometric scene", sh) for _, sh in it.shapes)
        shapes.extend(self.flat)
        # framing: everything except moving video extras (a data pulse passing the edge must not re-frame the scene)
        bbs = [s.bbox() for l, s in shapes if l not in ("Sky",) and not getattr(s, "no_fit", False)]
        x0, y0 = min(b[0] for b in bbs), min(b[1] for b in bbs)
        x1, y1 = max(b[2] for b in bbs), max(b[3] for b in bbs)
        bx0, by0, bx1, by1 = box
        k = min((bx1 - bx0) / (x1 - x0), (by1 - by0) / (y1 - y0)) * fill
        tx = (bx0 + bx1) / 2 - (x0 + x1) / 2 * k
        ty = (by0 + by1) / 2 - (y0 + y1) / 2 * k
        if ground:
            _behind(doc, live[0], ground, lambda x, y: (x * k + tx, y * k + ty))
        if self.clouds:
            rng, n, col = self.clouds
            for l, s in _cloud_shapes(rng, n, col, box):
                doc.add(l, s)
        for l, s in shapes:
            doc.add(l, Shape(s.path.map(lambda x, y: (x * k + tx, y * k + ty)), s.fill, s.stroke, s.width * k, s.cap, s.join, s.evenodd))
        return k, tx, ty


class _NoFit(Shape):
    """A shape that moves in videos (a turning blade): drawn, but left out when the scene's framing is worked out."""
    __slots__ = ()
    no_fit = True


def _anim_t():
    from . import anim
    return anim.t()


# ==================================================================== colors and frame
def _area(W, H):
    cs = get().copy_space
    return {"left": (0.5 * W, 0, W, H), "right": (0, 0, 0.5 * W, H), "center": (0.52 * W, 0, W, H),
            "top": (0, 0.45 * H, W, H), "bottom": (0, 0, W, 0.55 * H)}.get(cs, (0, 0, W, H))


def _colors(rng, pal, dark_p=0.25):
    """Background plus accents with some contrast against the scene's light walls."""
    bg = _dark_bg(pal) if rng.random() < dark_p else pal.bg
    acc = [c for c in pal.colors if 0.04 < luminance(c) < 0.75] or pal.colors or ["#4F86F7"]
    acc = sorted(acc, key=lambda c: -contrast(c, "#FFFFFF"))
    while len(acc) < 4:
        acc.append(shade(acc[len(acc) % max(1, len(acc))], 0.25 if len(acc) % 2 else -0.15))
    return bg, acc


GRASS = ["#7CC67A", "#8BC34A", "#6DBE8C", "#9CCC65"]
WALL = "#F4F1EC"
ROAD = "#5B6573"


def _slab(sc, nu, nv, col, depth=0.5, side=None, layer="Ground"):
    it = sc.box(0, 0, -depth, nu, nv, depth, col, layer, left=shade(side or col, -0.2) if side else None,
                right=shade(side or col, -0.38) if side else None)
    return it


def _info(style, subject, motifs, tags, colors, bg, ss=("Buildings/Landmarks", "Backgrounds/Textures"), tech=False):
    return {"kind": "background", "style": style, "subject": subject, "motifs": motifs,
            "tags": list(tags) + ["isometric", "3d", "isometric illustration"], "colors": colors, "bg": bg,
            "size_class": "large_digital", "tech": tech, "adobe_category": 3, "ss_categories": list(ss), "noun": "",
            "must": ["isometric", "vector", "illustration"]}


def _frame(W, H, bg):
    doc = Doc(W, H, bg)
    ax0, ay0, ax1, ay1 = _area(W, H)
    m = min(ax1 - ax0, ay1 - ay0) * 0.06
    return doc, (ax0 + m, ay0 + m, ax1 - m, ay1 - m)


def _clouds(sc, rng, n, col, span=None):
    """Clouds are placed by render() in the upper part of the frame, behind the scene."""
    sc.clouds = (rng, n, col)


def _cloud_shapes(rng, n, col, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    out = []
    for i in range(n):
        side = i % 2
        x = x0 + w * (rng.uniform(0.04, 0.3) if side == 0 else rng.uniform(0.7, 0.96))
        y = y0 + h * rng.uniform(0.05, 0.3)
        r = min(w, h) * rng.uniform(0.03, 0.05)
        for dx, dy, k in ((-1, 0.15, 0.7), (1, 0.15, 0.7), (0, -0.1, 1.0), (0.5, 0.25, 0.6), (-0.5, 0.25, 0.6)):
            out.append(("Clouds", Shape(circle(x + dx * r * 1.1, y + dy * r, r * k), fill=col)))
    return out


def _car(sc, u, v, along, col):
    if along == "u":
        it = sc.box(u, v, 0, 0.62, 0.34, 0.18, col, "Cars")
        sc.box(u + 0.14, v + 0.03, 0.18, 0.32, 0.28, 0.13, shade(col, 0.15), "Cars", it=it)
        sc.on_left(it, v + 0.31, u + 0.17, 0.2, u + 0.44, 0.29, "#CFE8FF")
    else:
        it = sc.box(u, v, 0, 0.34, 0.62, 0.18, col, "Cars")
        sc.box(u + 0.03, v + 0.14, 0.18, 0.28, 0.32, 0.13, shade(col, 0.15), "Cars", it=it)
        sc.on_right(it, u + 0.31, v + 0.17, 0.2, v + 0.44, 0.29, "#B7D3EE")
    return it


# ==================================================================== scenes
def city(rng, W, H, pal):
    bg, acc = _colors(rng, pal)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    N = rng.choice([8, 9, 10])
    grass = rng.choice(GRASS)
    g = _slab(sc, N, N, shade(grass, -0.05), 0.45, side="#A1887F")
    roads_u = sorted(rng.sample(range(2, N - 2), 1 if N < 9 else 2))
    roads_v = sorted(rng.sample(range(2, N - 2), 1 if N < 9 else 2))
    for r in roads_u:          # road along u at v = r
        sc.on_top(g, 0, 0, r, N, r + 1, ROAD, "Roads")
        for k in range(N * 2):
            sc.on_top(g, 0.001, k * 0.5 + 0.12, r + 0.47, k * 0.5 + 0.32, r + 0.53, "#F5F5F5", "Roads")
    for r in roads_v:
        sc.on_top(g, 0, r, 0, r + 1, N, ROAD, "Roads")
        for k in range(N * 2):
            sc.on_top(g, 0.001, r + 0.47, k * 0.5 + 0.12, r + 0.53, k * 0.5 + 0.32, "#F5F5F5", "Roads")
    for a in roads_v:
        for b in roads_u:
            sc.on_top(g, 0.002, a, b, a + 1, b + 1, shade(ROAD, 0.06), "Roads")
    pal_b = [WALL, "#E3E8EF", shade(acc[0], 0.55), shade(acc[1], 0.5), "#D7DCE3", shade(acc[2], 0.6)]
    used = set()
    for r in roads_u:
        used |= {(i, r) for i in range(N)}
    for r in roads_v:
        used |= {(r, j) for j in range(N)}
    for i in range(N):
        for j in range(N):
            if (i, j) in used:
                continue
            roll = rng.random()
            if roll < 0.62:
                h = rng.choice([0.8, 1.2, 1.6, 2.2, 2.8, 3.6, 4.4]) * var(1.0)
                m = 0.12
                col = rng.choice(pal_b)
                it = sc.box(i + m, j + m, 0, 1 - 2 * m, 1 - 2 * m, h, col, "Buildings")
                glass = rng.choice(["#9ED8F5", "#BFE3F7", shade(acc[3], 0.35), "#FFE8A3"])
                sc.windows(it, i + m, j + m, 0, 1 - 2 * m, 1 - 2 * m, h, glass, rows=max(1, int(h / 0.42)), cols_u=2, cols_v=2, gap=0.12)
                if h > 2 and rng.random() < 0.5:
                    sc.box(i + 0.3, j + 0.3, h, 0.25, 0.25, 0.18, "#B0BEC5", "Buildings", it=sc.item(i + 0.3, j + 0.3, h, i + 0.55, j + 0.55, h + 0.18))
                elif h < 1.7 and rng.random() < 0.6:
                    sc.gable(i + m, j + m, h, 1 - 2 * m, 1 - 2 * m, 0.45, rng.choice(acc), rng.choice("uv"), over=0.05)
            elif roll < 0.85:
                for _ in range(rng.randint(1, 3)):
                    sc.tree(i + rng.uniform(0.25, 0.75), j + rng.uniform(0.25, 0.75), 0, rng.uniform(0.6, 0.9),
                            rng.choice(GRASS + ["#43A047"]), rng.choice(["round", "pine", "round"]))
            else:
                sc.on_top(g, 0.001, i + 0.1, j + 0.1, i + 0.9, j + 0.9, shade(grass, 0.15), "Ground")
    slots = [0.2 + q * 0.9 for q in range(int((N - 1) / 0.9))]
    for r in roads_u:
        for x in rng.sample(slots, min(len(slots), rng.randint(1, 3))):
            _car(sc, x, r + rng.choice([0.08, 0.56]), "u", rng.choice(acc + ["#F5F5F5"]))
    for r in roads_v:
        for x in rng.sample(slots, min(len(slots), rng.randint(1, 2))):
            _car(sc, r + rng.choice([0.08, 0.56]), x, "v", rng.choice(acc + ["#F5F5F5"]))
    if luminance(bg) > 0.3 and rng.random() < 0.6:
        _clouds(sc, rng, 3, shade(bg, 0.5), N * 0.9)
    sc.render(doc, box)
    return doc, _info("city", "Isometric City Block", ["city block", "skyscrapers", "streets", "cars", "trees", "buildings"],
                      ["city", "urban", "town", "downtown", "architecture", "real estate", "smart city", "infrastructure"], acc[:3], bg)


def house(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.15)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    grass = rng.choice(GRASS)
    g = _slab(sc, 7, 7, grass, 0.55, side="#8D6E63")
    wall = rng.choice([WALL, "#FFF3E0", shade(acc[2], 0.7), "#ECEFF1"])
    roofc = rng.choice(acc[:2])
    hu, hv, hd = 1.6, 1.5, rng.choice([1.3, 1.5])
    du, dv = rng.choice([(3.2, 2.4), (3.6, 2.2), (3.0, 2.6)])
    it = sc.box(hu, hv, 0, du, dv, hd, wall, "House")
    chim = shade(roofc, -0.2) if luminance(roofc) > 0.2 else "#A1887F"
    sc.gable(hu, hv, hd, du, dv, rng.uniform(0.9, 1.2), roofc, "u", it=it, end=shade(wall, -0.3),
             between=lambda r: sc.box(hu + 0.6, hv + 0.3, hd + 0.3, 0.32, 0.32, 1.0, chim, "House", it=r))
    door = shade(roofc, -0.3)
    dx = hu + du * 0.62
    sc.on_left(it, hv + dv, dx, 0, dx + 0.45, 0.85, door)
    sc.quad(it, [(dx + 0.35, hv + dv, 0.42), (dx + 0.39, hv + dv, 0.42), (dx + 0.39, hv + dv, 0.47), (dx + 0.35, hv + dv, 0.47)], "#FFD54F")
    glass = "#AEDDF7"
    for x in (hu + 0.35, hu + du * 0.3):
        sc.on_left(it, hv + dv, x, 0.45, x + 0.55, 1.0, "#FFFFFF")
        sc.on_left(it, hv + dv, x + 0.05, 0.5, x + 0.5, 0.95, glass)
    for y in (hv + 0.35, hv + dv - 0.95):
        sc.on_right(it, hu + du, y, 0.45, y + 0.6, 1.0, "#E0E0E0")
        sc.on_right(it, hu + du, y + 0.05, 0.5, y + 0.55, 0.95, shade(glass, -0.2))
    # path, fence, trees, mailbox
    sc.on_top(g, 0.001, dx - 0.05, hv + dv, dx + 0.5, 7, "#E0D6C8", "Ground")
    for k in range(14):
        if abs(k * 0.5 + 0.1 - dx) < 0.6:
            continue
        sc.box(k * 0.5 + 0.08, 6.8, 0, 0.08, 0.08, 0.45, "#FFFFFF", "Fence")
    sc.box(0.05, 6.89, 0.28, dx - 0.6, 0.04, 0.06, "#FFFFFF", "Fence")       # rails just in front of the posts
    sc.box(dx + 0.62, 6.89, 0.28, 7 - dx - 0.67, 0.04, 0.06, "#FFFFFF", "Fence")
    for (u, v) in [(0.7, 0.8), (6.2, 1.2), (0.8, 5.2), (6.1, 5.0), (5.6, 3.2)]:
        if rng.random() < 0.8:
            sc.tree(u, v, 0, rng.uniform(1.3, 1.9), rng.choice(GRASS + ["#388E3C"]), rng.choice(["round", "pine", "bush"]))
    m = sc.box(dx + 0.9, 6.2, 0, 0.06, 0.06, 0.55, "#795548", "House")
    sc.box(dx + 0.8, 6.15, 0.55, 0.26, 0.18, 0.16, acc[0], "House", it=m)
    if luminance(bg) > 0.3:
        _clouds(sc, rng, 2, shade(bg, 0.55), 5)
    sc.render(doc, box)
    return doc, _info("house", "Isometric House with Garden", ["house", "home", "gable roof", "garden", "fence", "trees"],
                      ["real estate", "home", "property", "mortgage", "residential", "suburban", "family house", "architecture"],
                      [roofc, wall], bg)


def _floor_room(sc, n, floor, wall, wall_h=2.6, t=0.18):
    f = sc.box(0, 0, -0.2, n, n, 0.2, floor, "Room")
    bw = sc.box(0, -t, -0.2, n, t, wall_h + 0.2, wall, "Room")        # back wall along u
    lw = sc.box(-t, -t, -0.2, t, n + t, wall_h + 0.2, wall, "Room")   # wall along v
    return f, bw, lw


def office(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.2)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    n = 5
    floor = rng.choice(["#D7CCC8", "#CFD8DC", "#E6D5C3", shade(acc[3], 0.6)])
    wall = rng.choice([WALL, shade(acc[1], 0.72), "#E8EAF6"])
    f, bw, lw = _floor_room(sc, n, floor, wall)
    for k in range(1, n):          # floor boards
        sc.on_top(f, 0.001, k - 0.01, 0, k + 0.01, n, shade(floor, -0.08), "Room")
    sc.on_left(bw, 0, 2.6, 1.0, 4.3, 2.2, "#FFFFFF", "Room")       # window on the back wall
    sc.on_left(bw, 0, 2.68, 1.08, 4.22, 2.12, "#BFE6FA", "Room")
    sc.on_left(bw, 0, 3.43, 1.08, 3.47, 2.12, "#FFFFFF", "Room")
    sc.on_right(lw, 0, 1.0, 1.3, 2.0, 2.0, acc[0], "Room")          # pictures on the side wall
    sc.on_right(lw, 0, 2.3, 1.45, 3.0, 2.0, acc[1], "Room")
    sh = sc.box(0.02, 3.4, 1.4, 0.35, 1.2, 0.07, "#8D6E63", "Furniture")
    for k in range(3):
        sc.box(0.06, 3.5 + k * 0.32, 1.47, 0.22, 0.12, 0.3 + 0.08 * (k % 2), rng.choice(acc), "Furniture")
    sc.on_top(f, 0.002, 1.2, 1.6, 4.4, 4.4, shade(acc[2], 0.35), "Room")    # rug
    # desk
    desk = rng.choice(["#A1887F", "#F5F5F5", "#5D4037"])
    for (u, v) in ((1.1, 0.4), (3.75, 0.4), (1.1, 1.55), (3.75, 1.55)):
        sc.box(u, v, 0, 0.1, 0.1, 0.95, "#455A64", "Furniture")
    top = sc.box(1.0, 0.3, 0.95, 2.95, 1.4, 0.09, desk, "Furniture")
    # monitor, laptop, keyboard, mug, lamp
    st = sc.box(2.25, 0.42, 1.04, 0.25, 0.18, 0.32, "#37474F", "Desk")
    mon = sc.box(1.7, 0.6, 1.25, 1.4, 0.08, 0.85, "#263238", "Desk")
    sc.on_left(mon, 0.68, 1.75, 1.3, 3.05, 2.05, rng.choice(["#4FC3F7", "#81D4FA", shade(acc[0], 0.3)]))
    for k in range(3):
        sc.on_left(mon, 0.68, 1.85, 1.85 - k * 0.18, 1.85 + rng.uniform(0.4, 1.0), 1.92 - k * 0.18, "#FFFFFF")
    kb = sc.box(1.75, 1.15, 1.04, 1.05, 0.32, 0.04, "#ECEFF1", "Desk")
    sc.box(3.0, 1.2, 1.04, 0.16, 0.26, 0.04, "#ECEFF1", "Desk")
    sc.cyl(3.45, 0.75, 1.04, 0.1, 0.22, acc[1], "Desk")
    lamp = sc.box(1.15, 0.45, 1.04, 0.22, 0.22, 0.04, "#37474F", "Desk")
    sc.cyl(1.26, 0.56, 1.08, 0.03, 0.5, "#37474F", "Desk")
    sc.cyl(1.26, 0.56, 1.58, 0.16, 0.14, acc[0], "Desk")
    # chair
    cc = rng.choice(acc[:2])
    sc.cyl(2.4, 2.3, 0, 0.04, 0.5, "#37474F", "Chair")
    sc.box(2.05, 1.95, 0.5, 0.7, 0.7, 0.12, cc, "Chair")
    sc.box(2.05, 2.6, 0.62, 0.7, 0.1, 0.75, cc, "Chair")
    # plant
    sc.box(4.2, 0.3, 0, 0.45, 0.45, 0.45, rng.choice(["#FFFFFF", "#BCAAA4", acc[3]]), "Plant")
    sc.tree(4.42, 0.52, 0.45, 1.1, rng.choice(GRASS), "bush", trunk="#6D4C41")
    sc.render(doc, box)
    return doc, _info("office", "Isometric Home Office Workspace", ["workspace", "desk", "computer monitor", "office chair", "plant", "window"],
                      ["workplace", "home office", "remote work", "work from home", "freelance", "interior", "business", "productivity"],
                      acc[:2], bg, ss=("Interiors", "Business/Finance"))


def server_room(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.65)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    n = 6
    dark = luminance(bg) < 0.2
    floor = "#2B3442" if dark else "#CFD8DC"
    f = sc.box(0, 0, -0.3, n + 1, n, 0.3, floor, "Floor")
    for k in range(1, n + 1):
        sc.on_top(f, 0.001, k - 0.008, 0, k + 0.008, n, shade(floor, 0.1 if dark else -0.08), "Floor")
    for k in range(1, n):
        sc.on_top(f, 0.001, 0, k - 0.008, n + 1, k + 0.008, shade(floor, 0.1 if dark else -0.08), "Floor")
    led = [acc[0], acc[1], "#22C55E", "#38BDF8"]
    rack = "#1F2937" if not dark else "#374151"
    for row in (0.6, 2.9):
        for k in range(rng.randint(4, 5)):
            u = 0.5 + k * 1.15
            hgt = rng.choice([2.4, 2.4, 2.0])
            it = sc.box(u, row, 0, 0.95, 1.4, hgt, rack, "Racks")
            for j in range(int(hgt / 0.22)):
                z0 = 0.12 + j * 0.22
                if z0 + 0.16 > hgt - 0.08:
                    break
                sc.on_left(it, row + 1.4, u + 0.08, z0, u + 0.87, z0 + 0.15, shade(rack, 0.12))
                for q in range(rng.randint(1, 4)):
                    x = u + 0.14 + q * 0.09
                    sc.on_left(it, row + 1.4, x, z0 + 0.05, x + 0.05, z0 + 0.1, rng.choice(led))
            sc.on_right(it, u + 0.95, row + 0.1, 0.1, row + 1.3, hgt - 0.1, shade(rack, 0.05))
    # cable tray over the racks
    for row in (0.6, 2.9):
        sc.box(0.4, row + 0.55, 2.75, 5.9, 0.3, 0.06, "#90A4AE", "Cables")
    # a desk with a laptop, a cooling unit
    sc.box(5.9, 5.0, 0, 1.0, 0.6, 0.8, "#78909C", "Desk")
    lap = sc.box(6.05, 5.05, 0.8, 0.65, 0.42, 0.03, "#CFD8DC", "Desk")
    scr = sc.box(6.05, 5.05, 0.83, 0.65, 0.04, 0.42, "#455A64", "Desk")
    sc.on_left(scr, 5.09, 6.09, 0.86, 6.66, 1.21, acc[0])
    cu = sc.box(0.4, 5.0, 0, 0.9, 0.8, 1.6, "#ECEFF1" if not dark else "#B0BEC5", "Racks")
    for k in range(4):
        sc.on_left(cu, 5.8, 0.5, 0.3 + k * 0.3, 1.2, 0.42 + k * 0.3, "#90A4AE")
    sc.render(doc, box)
    return doc, _info("server_room", "Isometric Data Center Server Room", ["server racks", "data center", "cables", "led lights", "network"],
                      ["data center", "cloud computing", "server", "hosting", "big data", "network", "database", "technology"],
                      acc[:2], bg, ss=("Technology", "Business/Finance"), tech=True)


def factory(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.15)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    N = 9
    g = _slab(sc, N, 7, "#B0BEC5", 0.45, side="#78909C")
    sc.on_top(g, 0.001, 0, 5.6, N, 6.6, ROAD, "Ground")
    for k in range(N * 2):
        sc.on_top(g, 0.002, k * 0.5 + 0.1, 6.07, k * 0.5 + 0.32, 6.13, "#FFFFFF", "Ground")
    wall = rng.choice(["#ECEFF1", shade(acc[2], 0.7), "#FFF8E1"])
    roof = rng.choice(acc[:2])
    hall = sc.box(0.8, 0.8, 0, 4.4, 3.2, 1.6, wall, "Factory")
    nt = 4
    for k in range(nt):             # sawtooth roof: ridges along v
        u0 = 0.8 + k * 4.4 / nt
        it = sc.item(u0, 0.8, 1.6, u0 + 4.4 / nt, 4.0, 2.3)
        w = 4.4 / nt
        sc.quad(it, [(u0, 0.8, 1.6), (u0, 4.0, 1.6), (u0 + w, 4.0, 2.3), (u0 + w, 0.8, 2.3)], shade(roof, 0.05), "Roofs")
        sc.quad(it, [(u0, 4.0, 1.6), (u0 + w, 4.0, 2.3), (u0 + w, 4.0, 1.6)], shade(wall, -0.15), "Roofs")
        sc.quad(it, [(u0 + w, 0.8, 1.6), (u0 + w, 4.0, 1.6), (u0 + w, 4.0, 2.3), (u0 + w, 0.8, 2.3)], "#9ED8F5", "Roofs")
    for k in range(4):
        x = 1.1 + k * 1.0
        sc.on_left(hall, 4.0, x, 0.35, x + 0.7, 1.2, "#9ED8F5")
    sc.on_left(hall, 4.0, 4.3, 0, 5.0, 1.1, "#90A4AE")
    for k in range(4):
        sc.on_left(hall, 4.0, 4.33, 0.1 + k * 0.25, 4.97, 0.18 + k * 0.25, "#B0BEC5")
    # chimneys with smoke
    for (u, v, h) in [(5.8, 1.2, 3.4), (6.6, 1.0, 2.8)]:
        c = sc.cyl(u, v, 0, 0.28, h, "#B0BEC5", "Chimneys")
        sc.cyl(u, v, h - 0.6, 0.3, 0.25, roof, "Chimneys", it=c)
        x, y = P(u, v, h)
        for j in range(4):
            sc.flat.append(("Smoke", Shape(circle(x + j * 0.32, y - 0.35 - j * 0.42, 0.3 + j * 0.1), fill=mix(bg, "#FFFFFF", 0.55 - j * 0.08))))
    # tanks, containers, truck
    for k in range(3):
        sc.cyl(6.0 + k * 0.85, 3.1, 0, 0.36, 1.3, "#E0E0E0", "Tanks", top="#F5F5F5")
    for k in range(3):
        for s in range(rng.randint(1, 2)):
            sc.box(1.0 + k * 1.3, 4.5, s * 0.55, 1.2, 0.5, 0.55, rng.choice(acc), "Containers")
    tc = rng.choice(acc)
    tr = sc.box(5.6, 5.75, 0.12, 1.9, 0.6, 0.85, "#FAFAFA", "Truck")
    cab = sc.box(7.55, 5.75, 0.12, 0.6, 0.6, 0.7, tc, "Truck")
    sc.on_right(cab, 8.15, 5.85, 0.45, 6.25, 0.72, "#B3E5FC")
    sc.on_left(tr, 6.35, 5.8, 0.35, 7.3, 0.65, tc)
    sc.render(doc, box)
    return doc, _info("factory", "Isometric Factory and Industrial Plant", ["factory", "chimneys", "smoke", "containers", "truck", "storage tanks"],
                      ["industry", "manufacturing", "production", "plant", "logistics", "industrial", "energy", "warehouse"],
                      [roof, wall], bg, ss=("Industrial", "Buildings/Landmarks"))


def island(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.2)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    grass = rng.choice(GRASS)
    N = 5
    earth = rng.choice(["#A1887F", "#8D6E63", "#BCAAA4"])
    top = sc.box(0, 0, -0.3, N, N, 0.3, grass, "Island", left=shade(grass, -0.15), right=shade(grass, -0.3))
    # the rock underneath: a stepped cone of earth
    rock = sc.item(0, 0, -3.2, N, N, -0.3)
    a, b, c = P(0, N, -0.3), P(N, N, -0.3), P(N, 0, -0.3)
    tip = P(N * 0.55, N * 0.55, -3.4)
    mid1, mid2 = P(N * 0.25, N, -1.4), P(N, N * 0.3, -1.6)
    rock.add("Island", Shape(polygon([a, b, P(N * 0.75, N * 0.8, -1.9), tip, mid1]), fill=shade(earth, -0.05)))
    rock.add("Island", Shape(polygon([b, c, mid2, P(N * 0.85, N * 0.55, -2.4), tip, P(N * 0.75, N * 0.8, -1.9)]), fill=shade(earth, -0.3)))
    rock.add("Island", Shape(polygon([P(N * 0.4, N, -0.6), P(N * 0.6, N, -0.6), P(N * 0.55, N * 0.9, -1.5)]), fill=shade(earth, 0.12)))
    # water pond and waterfall
    if rng.random() < 0.6:
        sc.on_top(top, 0.001, 0.4, 3.2, 1.9, 4.6, "#4FC3F7", "Water")
        sc.on_top(top, 0.002, 0.6, 4.6, 1.2, N, "#4FC3F7", "Water")
        sc.on_left(top, N, 0.6, -0.3, 1.2, 0, "#4FC3F7", "Water")
        fall = sc.item(0.6, N, -2.5, 1.2, N + 0.01, -0.3)
        sc.quad(fall, [(0.6, N, -0.3), (1.2, N, -0.3), (1.1, N, -2.0), (0.75, N, -2.3)], "#81D4FA", "Water")
    # a small house, trees, rocks
    wall = rng.choice([WALL, "#FFF3E0"])
    hs = sc.box(2.4, 1.0, 0, 1.6, 1.3, 1.0, wall, "House")
    sc.gable(2.4, 1.0, 1.0, 1.6, 1.3, 0.75, rng.choice(acc[:2]), "u", it=hs)
    sc.on_left(hs, 2.3, 3.3, 0, 3.6, 0.6, shade(acc[0], -0.3))
    sc.on_left(hs, 2.3, 2.6, 0.4, 3.0, 0.75, "#AEDDF7")
    sc.on_right(hs, 4.0, 1.3, 0.4, 1.8, 0.75, "#90CAF9")
    for (u, v) in [(0.7, 0.8), (1.4, 1.7), (4.4, 3.3), (3.3, 4.2), (4.3, 4.4), (0.6, 2.4)]:
        sc.tree(u, v, 0, rng.uniform(0.9, 1.4), rng.choice(GRASS + ["#2E7D32"]), rng.choice(["pine", "round", "round", "bush"]))
    for (u, v) in rng.sample([(2.4, 3.0), (2.9, 2.6), (3.9, 2.55), (2.2, 4.4), (1.9, 2.6)], 3):
        sc.box(u, v, 0, 0.25, 0.2, 0.14, "#B0BEC5", "Rocks")
    _clouds(sc, rng, 4, shade(bg, 0.6) if luminance(bg) > 0.2 else "#ECEFF1", 4.5)
    sc.render(doc, box, fill=0.86)
    return doc, _info("island", "Isometric Floating Island with House and Trees", ["floating island", "house", "trees", "waterfall", "clouds", "rocks"],
                      ["fantasy", "game", "adventure", "nature", "landscape", "world", "dream", "eco"],
                      [grass, earth], bg, ss=("Nature", "Arts"))


def growth(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.45)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    n = rng.choice([4, 5, 6])
    slab_c = "#ECEFF1" if luminance(bg) < 0.3 else shade(bg, -0.08)
    sc.box(0, 0, -0.35, n * 1.25 + 0.6, 2.4, 0.35, slab_c, "Base")
    hs = []
    h = rng.uniform(0.6, 1.0)
    for k in range(n):
        hs.append(h)
        h += rng.uniform(0.45, 1.0)
    col = rng.choice(acc[:2])
    for k, hh in enumerate(hs):
        u = 0.4 + k * 1.25
        c = mix(shade(col, 0.45), col, k / max(1, n - 1))
        sc.box(u, 0.7, 0, 0.85, 0.85, hh, c, "Bars")
    # arrow riding over the bars
    pts = [P(0.4 + k * 1.25 + 0.42, 0.75, hs[k] + 0.9) for k in range(n)]
    x0, y0 = pts[0]
    xe, ye = pts[-1]
    dx, dy = xe - pts[-2][0], ye - pts[-2][1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    tip = (xe + ux * 0.9, ye + uy * 0.9)
    w = 0.16
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[min(i + 1, n - 1)]
        b = pts[max(i - 1, 0)]
        tx, ty = a[0] - b[0], a[1] - b[1]
        tl = math.hypot(tx, ty)
        nx, ny = -ty / tl, tx / tl
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    ac = acc[2] if contrast(acc[2], bg) > 1.6 else "#FFB300"
    outline = left + [(xe + ux * 0.05 - uy * 0.45, ye + uy * 0.05 + ux * 0.45), tip,
                      (xe + ux * 0.05 + uy * 0.45, ye + uy * 0.05 - ux * 0.45)] + right[::-1]
    for sh in sweep(polygon(outline), 0, 0.12, shade(ac, -0.35)):   # solid thickness that follows the head too
        sc.flat.append(("Arrow", sh))
    sc.flat.append(("Arrow", Shape(polygon(outline), fill=ac)))
    # coins
    for u in rng.sample([0.3 + q * 0.7 for q in range(int(n * 1.25 / 0.7))], rng.randint(2, 4)):
        for j in range(rng.randint(2, 5)):
            sc.cyl(u, 1.95, j * 0.09, 0.2, 0.08, "#F5B700", "Coins", top="#FFD54F")
    sc.render(doc, box)
    return doc, _info("growth", "Isometric Business Growth Bar Chart with Arrow", ["bar chart", "growth arrow", "columns", "gold coins"],
                      ["growth", "success", "profit", "progress", "investment", "finance", "statistics", "business"],
                      [col, ac], bg, ss=("Business/Finance", "Signs/Symbols"))


def living_room(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.15)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    n = 5.5
    floor = rng.choice(["#D7B899", "#E6D5C3", "#CFD8DC"])
    wall = rng.choice([WALL, shade(acc[1], 0.75), shade(acc[2], 0.75), "#FCE4EC"])
    f, bw, lw = _floor_room(sc, n, floor, wall, 2.8)
    for k in range(1, 8):
        sc.on_top(f, 0.001, 0, k * 0.7 - 0.01, n, k * 0.7 + 0.01, shade(floor, -0.07), "Room")
    sc.on_right(lw, 0, 1.6, 1.0, 3.6, 2.3, "#FFFFFF", "Room")     # window
    sc.on_right(lw, 0, 1.7, 1.1, 3.5, 2.2, "#BFE6FA", "Room")
    sc.on_right(lw, 0, 2.58, 1.1, 2.62, 2.2, "#FFFFFF", "Room")
    sc.on_left(bw, 0, 3.4, 1.4, 4.6, 2.2, acc[0], "Room")          # picture
    sc.on_left(bw, 0, 3.5, 1.5, 4.5, 2.1, shade(acc[0], 0.4), "Room")
    rug = rng.choice(acc[1:3])
    sc.on_top(f, 0.002, 1.2, 1.6, 4.3, 4.4, shade(rug, 0.3), "Room")
    sc.on_top(f, 0.003, 1.4, 1.8, 4.1, 4.2, shade(rug, 0.5), "Room")
    sofa = rng.choice(acc[:3])
    sc.box(1.0, 0.2, 0, 3.4, 1.1, 0.55, sofa, "Sofa")
    sc.box(1.0, 0.2, 0.55, 3.4, 0.35, 0.6, sofa, "Sofa")
    sc.box(0.7, 0.2, 0, 0.3, 1.1, 0.8, shade(sofa, -0.1), "Sofa")
    sc.box(4.4, 0.2, 0, 0.3, 1.1, 0.8, shade(sofa, -0.1), "Sofa")
    for k in range(2):
        sc.box(1.3 + k * 2.2, 0.6, 0.55, 0.6, 0.18, 0.45, shade(acc[3], 0.2), "Sofa")
    ct = sc.box(2.0, 2.4, 0.3, 1.6, 0.9, 0.1, "#8D6E63", "Table")
    for (u, v) in ((2.05, 2.45), (3.45, 2.45), (2.05, 3.15), (3.45, 3.15)):
        sc.box(u, v, 0, 0.1, 0.1, 0.3, "#6D4C41", "Table")
    sc.cyl(2.5, 2.8, 0.4, 0.09, 0.2, acc[0], "Table")
    sc.box(2.9, 2.65, 0.4, 0.45, 0.3, 0.06, "#ECEFF1", "Table")
    # floor lamp, plant, side shelf with books
    sc.cyl(5.0, 0.6, 0, 0.18, 0.05, "#37474F", "Lamp")
    sc.cyl(5.0, 0.6, 0.05, 0.03, 1.7, "#37474F", "Lamp")
    sc.cyl(5.0, 0.6, 1.75, 0.3, 0.35, "#FFE082", "Lamp", top="#FFF8E1")
    sc.box(0.3, 4.3, 0, 0.5, 0.5, 0.5, "#FFFFFF", "Plant")
    sc.tree(0.55, 4.55, 0.5, 1.4, rng.choice(GRASS), "bush", trunk="#6D4C41")
    wood = "#A1887F"
    sc.box(0.02, 2.0, 0, 0.06, 1.6, 1.3, shade(wood, -0.1), "Shelf")             # back panel
    for vv in (2.0, 3.54):
        sc.box(0.08, vv, 0, 0.44, 0.06, 1.3, wood, "Shelf")                       # sides
    for z in (0.0, 0.42, 0.86):
        sc.box(0.08, 2.06, z, 0.44, 1.48, 0.06, wood, "Shelf")                    # boards
        if z < 0.8:
            for k in range(4):
                if rng.random() < 0.85:
                    sc.box(0.12, 2.1 + k * 0.36, z + 0.06, 0.32, 0.22, rng.uniform(0.24, 0.32), rng.choice(acc), "Shelf")
    sc.box(0.08, 2.06, 1.24, 0.44, 1.48, 0.06, wood, "Shelf")
    sc.render(doc, box)
    return doc, _info("living_room", "Isometric Living Room Interior", ["living room", "sofa", "coffee table", "rug", "floor lamp", "plant"],
                      ["interior", "home", "furniture", "cozy", "apartment", "house", "decor", "room design"],
                      [sofa, wall], bg, ss=("Interiors", "Objects"))


def shop(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.15)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    g = _slab(sc, 7, 6, "#CFD8DC", 0.4, side="#90A4AE")
    for k in range(1, 7):
        sc.on_top(g, 0.001, k - 0.01, 3.8, k + 0.01, 6, "#B0BEC5", "Ground")
    wall = rng.choice([WALL, "#FFF3E0", shade(acc[2], 0.7)])
    a1, a2 = rng.sample(acc[:3], 2)
    it = sc.box(1.0, 1.0, 0, 4.6, 2.6, 2.4, wall, "Shop")
    sc.box(0.9, 0.9, 2.4, 4.8, 2.8, 0.25, shade(a1, -0.1), "Shop")
    sc.on_left(it, 3.6, 1.3, 0.25, 3.6, 1.55, "#B3E5FC")      # display window
    sc.on_left(it, 3.6, 3.9, 0, 4.7, 1.6, shade(a1, -0.35))   # door
    sc.on_left(it, 3.6, 1.6, 1.85, 4.4, 2.25, "#FFFFFF")      # sign board
    sc.on_left(it, 3.6, 1.8, 1.98, 3.2, 2.12, a1)
    sc.on_right(it, 5.6, 1.4, 0.4, 3.2, 1.55, "#90CAF9")
    # striped awning: sloped strips coming out from the front face
    aw = sc.item(1.2, 3.6, 1.45, 4.85, 4.3, 1.75)
    k, x = 0, 1.2
    while x < 4.85 - 1e-6:
        x2 = min(x + 0.4, 4.85)
        sc.quad(aw, [(x, 3.6, 1.75), (x2, 3.6, 1.75), (x2, 4.3, 1.45), (x, 4.3, 1.45)], a2 if k % 2 == 0 else "#FFFFFF", "Awning")
        sc.quad(aw, [(x, 4.3, 1.45), (x2, 4.3, 1.45), (x2, 4.3, 1.3), (x, 4.3, 1.3)], shade(a2 if k % 2 == 0 else "#FFFFFF", -0.15), "Awning")
        x, k = x2, k + 1
    # produce crates
    for j in range(3):
        u = 1.3 + j * 0.75
        c = sc.box(u, 4.6, 0, 0.6, 0.45, 0.35, "#BCAAA4", "Crates")
        fc = rng.choice(["#E53935", "#FFB300", "#7CB342", "#FB8C00"])
        for q in range(3):
            x, y = P(u + 0.12 + q * 0.18, 4.82, 0.42)
            c.add("Crates", Shape(circle(x, y, 0.1), fill=fc))
    # lamp post, bench, trees
    sc.cyl(6.2, 4.4, 0, 0.05, 2.0, "#37474F", "Street")
    sc.cyl(6.2, 4.4, 2.0, 0.14, 0.22, "#FFE082", "Street", top="#FFF8E1")
    b = sc.box(5.0, 5.2, 0.3, 1.0, 0.35, 0.07, "#8D6E63", "Street")
    sc.box(5.05, 5.25, 0, 0.08, 0.25, 0.3, "#455A64", "Street")
    sc.box(5.85, 5.25, 0, 0.08, 0.25, 0.3, "#455A64", "Street")
    sc.tree(0.5, 5.2, 0, 1.3, rng.choice(GRASS), "round")
    sc.tree(6.4, 1.0, 0, 1.4, rng.choice(GRASS), "pine")
    sc.render(doc, box)
    return doc, _info("shop", "Isometric Small Shop Storefront with Awning", ["store front", "awning", "shop window", "fruit crates", "street lamp"],
                      ["small business", "retail", "shopping", "store", "market", "local shop", "commerce", "grocery"],
                      [a1, a2], bg, ss=("Buildings/Landmarks", "Business/Finance"))


def cubes(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.5)
    doc = Doc(W, H, bg)
    sc = Scene()
    n = rng.choice([9, 11, 13])
    mode = rng.choice(["wave", "steps", "random", "pyramid"])
    lo, hi = shade(acc[0], -0.1), max(acc[1:], key=lambda c: abs(luminance(c) - luminance(acc[0])))
    if abs(luminance(lo) - luminance(hi)) < 0.12:
        hi = shade(hi, 0.45)
    ramp = [mix(lo, hi, t) for t in (0, 0.33, 0.66, 1.0)]
    for i in range(n):
        for j in range(n):
            if mode == "wave":
                h = 0.4 + (math.sin(i * 0.6) + math.cos(j * 0.6) + 2) * 0.7
            elif mode == "steps":         # ripple rings from the centre
                d = math.hypot(i - (n - 1) / 2, j - (n - 1) / 2)
                h = 0.5 + (1 + math.cos(d * 1.1)) * 0.8
            elif mode == "pyramid":
                h = 0.3 + (n / 2 - max(abs(i - n / 2 + 0.5), abs(j - n / 2 + 0.5))) * 0.45
            else:
                h = rng.choice([0.4, 0.8, 1.2, 1.6, 2.4])
            h = max(0.2, h)
            t = min(0.999, h / 3.3)
            c = ramp[int(t * len(ramp))]
            sc.box(i, j, 0, 0.94, 0.94, h, c, "Cubes", top=shade(c, 0.25))
    ax0, ay0, ax1, ay1 = _area(W, H)
    m = min(ax1 - ax0, ay1 - ay0) * 0.05
    sc.render(doc, (ax0 + m, ay0 + m, ax1 - m, ay1 - m), fill=0.95)
    return doc, _info("cubes", "Abstract Isometric Cubes Background", ["isometric cubes", "blocks", "3d grid", "columns"],
                      ["abstract", "geometric", "technology", "modern", "architecture", "data", "pattern", "digital"],
                      ramp[:3], bg, ss=("Abstract", "Backgrounds/Textures"), tech=True)


def energy(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.15)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    grass = rng.choice(GRASS)
    g = _slab(sc, 9, 7, grass, 0.45, side="#8D6E63")
    sc.on_top(g, 0.001, 0, 3.2, 9, 3.8, "#D7CCC8", "Ground")
    panel, frame_c = "#1E3A8A", "#CFD8DC"
    for r in range(2):            # rows of tilted solar panels
        for k in range(3):
            u = 0.4 + k * 1.5
            v = 0.5 + r * 1.3
            it = sc.item(u, v, 0, u + 1.3, v + 0.9, 0.9)
            sc.box(u + 0.1, v + 0.6, 0, 0.06, 0.06, 0.35, "#78909C", it=it)
            sc.box(u + 1.1, v + 0.6, 0, 0.06, 0.06, 0.35, "#78909C", it=it)
            sc.quad(it, [(u, v, 0.85), (u + 1.3, v, 0.85), (u + 1.3, v + 0.9, 0.3), (u, v + 0.9, 0.3)], frame_c, "Solar")
            sc.quad(it, [(u + 0.05, v + 0.04, 0.82), (u + 1.25, v + 0.04, 0.82), (u + 1.25, v + 0.86, 0.33), (u + 0.05, v + 0.86, 0.33)], panel, "Solar")
            for q in range(1, 4):
                uu = u + 0.05 + q * 0.3
                sc.quad(it, [(uu - 0.008, v + 0.04, 0.82), (uu + 0.008, v + 0.04, 0.82), (uu + 0.008, v + 0.86, 0.33), (uu - 0.008, v + 0.86, 0.33)], "#93C5FD", "Solar")
            for q in range(1, 3):
                vv = v + 0.04 + q * 0.27
                zz = 0.82 - q * 0.27 * (0.49 / 0.82)
                sc.quad(it, [(u + 0.05, vv - 0.008, zz), (u + 1.25, vv - 0.008, zz), (u + 1.25, vv + 0.008, zz), (u + 0.05, vv + 0.008, zz)], "#93C5FD", "Solar")
    # wind turbines
    for (u, v, h) in [(6.0, 1.2, 4.2), (7.6, 2.2, 3.6), (6.6, 5.4, 3.9)]:
        sc.cyl(u, v, 0, 0.12, h, "#ECEFF1", "Turbines", top="#FFFFFF")
        hx, hy = P(u, v, h)
        it = sc.items[-1]
        a0 = rng.uniform(0, math.pi * 2)
        live = _anim_t() is not None
        if live:                                        # videos: the rotors turn (a third of a turn looks the same, so it loops)
            from . import anim as _A
            a0 += math.tau / 3 * _A.per_loop(1.3 + u * 0.1) * _anim_t()
        for b in range(3):
            a = a0 + b * 2 * math.pi / 3
            ex, ey = hx + math.cos(a) * 1.6, hy + math.sin(a) * 1.6
            nx, ny = -math.sin(a) * 0.12, math.cos(a) * 0.12
            it.add("Turbines", (_NoFit if live else Shape)(polygon([(hx + nx, hy + ny), (ex, ey), (hx - nx * 0.4, hy - ny * 0.4)]), fill="#FAFAFA"))
        it.add("Turbines", Shape(circle(hx, hy, 0.16), fill="#CFD8DC"))
    # battery storage and a power line
    bt = sc.box(1.0, 4.4, 0, 1.6, 0.9, 0.9, "#ECEFF1", "Storage")
    sc.on_left(bt, 5.3, 1.2, 0.2, 2.4, 0.7, acc[0])
    sc.on_left(bt, 5.3, 1.7, 0.35, 1.9, 0.55, "#FFFFFF")
    for k in range(4):
        sc.tree(3.6 + k * 0.6, 5.9 + (k % 2) * 0.4, 0, 0.9, rng.choice(GRASS + ["#2E7D32"]), "round")
    if luminance(bg) > 0.3:
        _clouds(sc, rng, 3, shade(bg, 0.55), 6)
    sc.render(doc, box)
    return doc, _info("energy", "Isometric Renewable Energy Farm with Solar Panels and Wind Turbines",
                      ["solar panels", "wind turbines", "battery storage", "trees"],
                      ["renewable energy", "green energy", "clean power", "sustainability", "eco", "electricity", "environment", "power plant"],
                      [panel, grass], bg, ss=("Industrial", "Nature"))


def phone_apps(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.45)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    body = rng.choice(["#1F2937", "#E5E7EB", "#111827"])
    screen = "#0F172A" if rng.random() < 0.5 else "#F8FAFC"
    ph = sc.box(0, 0, 0, 3.2, 6.2, 0.28, body, "Phone")
    sc.on_top(ph, 0.281, 0.15, 0.25, 3.05, 5.95, screen, "Screen")
    ink = "#334155" if screen == "#F8FAFC" else "#CBD5E1"
    # app tiles on screen
    for i in range(3):
        for j in range(4):
            if rng.random() < 0.25:
                continue
            u, v = 0.4 + i * 0.95, 0.6 + j * 0.95
            sc.on_top(ph, 0.282, u, v, u + 0.6, v + 0.6, mix(rng.choice(acc), screen, 0.55), "Screen")
    sc.on_top(ph, 0.282, 0.4, 4.6, 2.85, 5.6, mix(acc[0], screen, 0.3), "Screen")
    # floating app blocks with shadows on the screen
    for k, (u, v, z) in enumerate([(0.5, 0.9, 1.1), (1.9, 1.5, 1.6), (0.9, 2.9, 2.1), (2.0, 3.6, 1.3)]):
        c = acc[k % len(acc)]
        sc.on_top(ph, 0.283, u + 0.1, v + 0.1, u + 0.85, v + 0.85, mix(screen, "#000000", 0.25), "Shadows")
        it = sc.box(u, v, 0.28 + z, 0.75, 0.75, 0.22, c, "Apps")
        sym = "#FFFFFF" if contrast("#FFFFFF", c) > 1.8 else "#1E1E1E"
        zt = 0.28 + z + 0.22
        kind = k % 4
        if kind == 0:     # chart bars
            for q, hh in enumerate((0.2, 0.35, 0.5)):
                sc.on_top(it, zt + 0.001, u + 0.15 + q * 0.18, v + 0.6 - hh, u + 0.27 + q * 0.18, v + 0.6, sym)
        elif kind == 1:   # message lines
            sc.on_top(it, zt + 0.001, u + 0.15, v + 0.2, u + 0.6, v + 0.3, sym)
            sc.on_top(it, zt + 0.001, u + 0.15, v + 0.42, u + 0.45, v + 0.52, sym)
        elif kind == 2:   # play triangle
            sc.quad(it, [(u + 0.25, v + 0.2, zt + 0.001), (u + 0.25, v + 0.55, zt + 0.001), (u + 0.55, v + 0.38, zt + 0.001)], sym)
        else:             # check box
            sc.quad(it, [(u + 0.2, v + 0.38, zt + 0.001), (u + 0.32, v + 0.5, zt + 0.001), (u + 0.58, v + 0.2, zt + 0.001),
                         (u + 0.62, v + 0.26, zt + 0.001), (u + 0.32, v + 0.6, zt + 0.001), (u + 0.15, v + 0.43, zt + 0.001)], sym)
    sc.render(doc, box, fill=0.85)
    return doc, _info("phone_apps", "Isometric Smartphone with Floating App Icons", ["smartphone", "app icons", "mobile screen", "floating blocks"],
                      ["mobile app", "application", "ui", "technology", "digital", "smartphone", "user interface", "development"],
                      acc[:2], bg, ss=("Technology", "Objects"), tech=True)


def warehouse(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.2)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    n = 7
    floor = "#CFD8DC"
    f = sc.box(0, 0, -0.25, n, n - 1, 0.25, floor, "Floor")
    sc.on_top(f, 0.001, 0, 3.0, n, 3.15, "#FFC107", "Floor")
    sc.on_top(f, 0.001, 0, 4.3, n, 4.45, "#FFC107", "Floor")
    box_c = rng.choice(["#D7A86E", "#C8A27A", "#E0B07A"])
    for r, v in enumerate((0.3, 1.7)):            # shelving with boxes
        for lvl in range(3):
            z = lvl * 0.9
            for k in range(6):          # one board per bay, so it never passes through a post
                sc.box(0.36 + k * 1.0, v, z + 0.8, 0.94, 0.9, 0.06, "#1565C0" if r == 0 else "#0D47A1", "Shelves")
            for k in range(6):
                if rng.random() < 0.7:
                    sc.box(0.45 + k * 1.0, v + 0.12, z + 0.86, 0.75, 0.66, 0.55, box_c, "Boxes")
            for k in range(6):
                if lvl == 0 and rng.random() < 0.4:
                    sc.box(0.45 + k * 1.0, v + 0.12, 0, 0.75, 0.66, 0.55, box_c, "Boxes")
        for k in range(7):             # thin uprights at the front and back of each bay
            for vv in (v, v + 0.84):
                sc.box(0.3 + k * 1.0, vv, 0, 0.06, 0.06, 2.75, "#FF7043", "Shelves")
    for it in sc.items:         # tape on box tops
        if it.shapes and it.shapes[0][0] == "Boxes":
            u0, v0, z0, u1, v1, z1 = it.b
            sc.on_top(it, z1 + 0.001, (u0 + u1) / 2 - 0.05, v0, (u0 + u1) / 2 + 0.05, v1, shade(box_c, 0.3), "Boxes")
    # forklift
    fc = rng.choice(["#FFB300", acc[0]])
    fk = sc.box(2.6, 3.4, 0.15, 1.1, 0.7, 0.5, fc, "Forklift")
    sc.box(2.75, 3.45, 0.65, 0.6, 0.6, 0.05, "#37474F", "Forklift", it=fk)
    for (u, v) in ((2.7, 4.1), (3.5, 4.1)):
        x, y = P(u, v, 0.15)
        fk.add("Forklift", Shape(ellipse(x, y, 0.14, 0.16), fill="#263238"))
    mast = sc.box(3.7, 3.45, 0, 0.08, 0.6, 1.6, "#455A64", "Forklift")
    sc.box(3.78, 3.45, 0.2, 0.7, 0.6, 0.06, "#455A64", "Forklift")
    sc.box(3.82, 3.5, 0.26, 0.6, 0.5, 0.45, box_c, "Boxes")
    # pallets and a stack by the door
    for k in range(3):
        sc.box(4.9, 4.7 + k * 0.4 - 0.4, 0, 1.0, 0.35, 0.12, "#A1887F", "Pallets")
    for s in range(3):
        sc.box(5.0, 4.4, 0.12 + s * 0.5, 0.8, 0.6, 0.5, box_c, "Boxes")
    sc.render(doc, box)
    return doc, _info("warehouse", "Isometric Warehouse with Shelves and Forklift", ["warehouse shelves", "cardboard boxes", "forklift", "pallets"],
                      ["logistics", "storage", "delivery", "shipping", "distribution", "inventory", "supply chain", "e-commerce"],
                      [box_c, fc], bg, ss=("Industrial", "Transportation"))


def cafe(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.15)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    n = 5.5
    floor = rng.choice(["#E6D5C3", "#D7CCC8", "#ECEFF1"])
    wall = rng.choice([WALL, shade(acc[1], 0.75), "#FFF3E0"])
    f, bw, lw = _floor_room(sc, n, floor, wall, 2.7)
    for i in range(int(n / 0.55)):          # checker floor
        for j in range(int(n / 0.55)):
            if (i + j) % 2:
                sc.on_top(f, 0.001, i * 0.55, j * 0.55, i * 0.55 + 0.55, j * 0.55 + 0.55, shade(floor, -0.1), "Room")
    # counter with coffee machine and pastry case
    cc = rng.choice(acc[:2])
    ct = sc.box(0.3, 0.3, 0, 3.8, 0.9, 1.05, shade(cc, 0.2), "Counter", top="#8D6E63")
    for k in range(5):
        sc.on_left(ct, 1.2, 0.45 + k * 0.75, 0.15, 0.95 + k * 0.75, 0.9, shade(cc, 0.05))
    m = sc.box(0.6, 0.45, 1.05, 0.8, 0.55, 0.7, "#B0BEC5", "Counter")
    sc.on_left(m, 1.0, 0.7, 1.15, 1.3, 1.55, "#37474F")
    sc.cyl(0.95, 1.09, 1.05, 0.08, 0.14, "#FFFFFF", "Counter")
    case = sc.box(2.4, 0.5, 1.05, 1.4, 0.6, 0.5, "#E1F5FE", "Counter", top="#E1F5FE")
    for k in range(4):
        x, y = P(2.6 + k * 0.32, 0.95, 1.2)
        case.add("Counter", Shape(ellipse(x, y, 0.13, 0.08), fill=rng.choice(["#FFB74D", "#A1887F", "#F48FB1", "#FFE082"])))
    # menu board, pendant lights, tables and chairs, plant
    sc.on_left(bw, 0, 0.8, 1.6, 3.2, 2.4, "#263238", "Room")
    for k in range(3):
        sc.on_left(bw, 0, 1.0, 2.2 - k * 0.22, 1.0 + rng.uniform(1.0, 2.0), 2.26 - k * 0.22, "#FFFFFF", "Room")
    for u in (1.2, 2.6):
        sc.cyl(u, 0.8, 2.15, 0.01, 0.55, "#37474F", "Lights")
        sc.cyl(u, 0.8, 1.95, 0.18, 0.2, acc[0], "Lights", top="#FFF59D")
    for (u, v) in ((1.2, 2.8), (3.6, 3.0), (2.2, 4.4)):
        sc.cyl(u, v, 0, 0.04, 0.8, "#37474F", "Tables")
        sc.cyl(u, v, 0.8, 0.42, 0.05, "#FFFFFF", "Tables")
        sc.cyl(u - 0.1, v - 0.05, 0.85, 0.06, 0.1, acc[1], "Tables")
        for du, dv in ((-0.7, 0), (0.45, 0.1)):
            ch = rng.choice(acc[1:3])
            sc.box(u + du, v + dv - 0.2, 0.45, 0.4, 0.4, 0.06, ch, "Chairs")
            sc.box(u + du, v + dv - 0.2, 0, 0.05, 0.05, 0.45, "#37474F", "Chairs")
            sc.box(u + du + 0.35, v + dv + 0.15, 0, 0.05, 0.05, 0.45, "#37474F", "Chairs")
    sc.box(4.6, 0.4, 0, 0.5, 0.5, 0.5, "#FFFFFF", "Plant")
    sc.tree(4.85, 0.65, 0.5, 1.5, rng.choice(GRASS), "bush", trunk="#6D4C41")
    sc.on_right(lw, 0, 2.0, 0.9, 4.6, 2.3, "#FFFFFF", "Room")
    sc.on_right(lw, 0, 2.1, 1.0, 4.5, 2.2, "#BFE6FA", "Room")
    sc.render(doc, box)
    return doc, _info("cafe", "Isometric Coffee Shop Interior with Counter and Tables", ["coffee shop", "counter", "coffee machine", "tables", "chairs", "pendant lights"],
                      ["cafe", "coffee", "restaurant", "interior", "small business", "barista", "bakery", "cozy"],
                      [cc, wall], bg, ss=("Interiors", "Food and drink"))


# ==================================================================== more scenes
def farm(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.1)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    grass = rng.choice(GRASS)
    g = _slab(sc, 9, 8, grass, 0.5, side="#8D6E63")
    soil = rng.choice(["#A1887F", "#8D6E63", "#BCAAA4"])
    crop = rng.choice(["#7CB342", "#C0CA33", "#FBC02D", "#558B2F"])
    for (u0, v0, u1, v1) in ((0.3, 4.6, 4.3, 7.7), (4.8, 5.2, 8.7, 7.7)):      # two fields with crop rows
        sc.on_top(g, 0.001, u0, v0, u1, v1, soil, "Fields")
        k = u0 + 0.25
        while k < u1 - 0.15:
            sc.on_top(g, 0.002, k, v0 + 0.15, k + 0.18, v1 - 0.15, crop, "Fields")
            k += 0.45
    red = rng.choice(["#C62828", "#B71C1C", "#D84315", acc[0]])
    barn = sc.box(0.8, 0.8, 0, 2.6, 2.2, 1.6, red, "Barn")
    sc.gable(0.8, 0.8, 1.6, 2.6, 2.2, 1.1, rng.choice(["#5D4037", "#455A64", "#ECEFF1"]), "v", it=barn, end=shade(red, -0.05))
    dx = 1.55
    sc.on_left(barn, 3.0, dx, 0, dx + 1.1, 1.2, "#FFFFFF")
    sc.on_left(barn, 3.0, dx + 0.08, 0.06, dx + 1.02, 1.14, shade(red, -0.2))
    sc.quad(barn, [(dx + 0.1, 3.0, 0.08), (dx + 0.2, 3.0, 0.08), (dx + 1.0, 3.0, 1.06), (dx + 0.9, 3.0, 1.06)], "#FFFFFF")
    sc.quad(barn, [(dx + 0.9, 3.0, 0.08), (dx + 1.0, 3.0, 0.08), (dx + 0.2, 3.0, 1.06), (dx + 0.1, 3.0, 1.06)], "#FFFFFF")
    sc.on_right(barn, 3.4, 1.4, 0.9, 2.2, 1.35, "#FFFFFF")
    silo = sc.cyl(4.1, 1.6, 0, 0.55, 2.8, "#B0BEC5", "Silo", top="#CFD8DC")
    x, y = P(4.1, 1.6, 2.8)
    silo.add("Silo", Shape(ellipse(x, y - 0.22, 0.55 * math.sqrt(2) * C30, 0.5), fill=shade(red, -0.15)))
    # tractor
    tc = rng.choice(["#43A047", "#E53935", "#1E88E5"])
    tr = sc.box(5.6, 3.3, 0.25, 1.0, 0.6, 0.45, tc, "Tractor")
    sc.box(6.15, 3.35, 0.7, 0.45, 0.5, 0.45, tc, "Tractor", it=tr)
    sc.on_left(tr, 3.9, 6.2, 0.76, 6.55, 1.08, "#B3E5FC")
    for (u, v, r) in ((5.75, 3.95, 0.16), (6.45, 3.95, 0.25)):
        xx, yy = P(u, v, r)
        tr.add("Tractor", Shape(ellipse(xx, yy, r * 0.75, r * 1.0), fill="#263238"))
        tr.add("Tractor", Shape(ellipse(xx, yy, r * 0.32, r * 0.42), fill="#FDD835"))
    # hay bales, fence, trees
    for (u, v) in ((4.6, 3.2), (5.15, 3.3), (7.3, 1.2)):
        sc.cyl(u, v, 0, 0.25, 0.35, "#E6C35C", "Hay", top="#F3DA8A")
    for k in range(17):
        sc.box(k * 0.5 + 0.1, 7.85, 0, 0.07, 0.07, 0.4, "#FFFFFF", "Fence")
    sc.box(0.1, 7.93, 0.25, 8.5, 0.04, 0.06, "#FFFFFF", "Fence")
    for (u, v) in ((6.3, 0.6), (7.6, 2.3), (8.3, 0.7), (0.4, 3.6)):
        sc.tree(u, v, 0, rng.uniform(1.0, 1.5), rng.choice(GRASS + ["#2E7D32"]), rng.choice(["round", "pine"]))
    if luminance(bg) > 0.3:
        _clouds(sc, rng, 3, shade(bg, 0.55))
    sc.render(doc, box)
    return doc, _info("farm", "Isometric Farm with Red Barn and Tractor", ["red barn", "silo", "tractor", "crop fields", "hay bales", "fence"],
                      ["farm", "agriculture", "farming", "countryside", "rural", "harvest", "village", "organic"],
                      [red, grass], bg, ss=("Nature", "Buildings/Landmarks"))


def _cross(sc, it, face, a, b, z0, z1, col):
    """A medical cross on a +v ('left') or +u ('right') face, centred in [a, b] x [z0, z1]."""
    c, cz = (a + b) / 2, (z0 + z1) / 2
    w, t = (b - a) / 2, (b - a) / 6
    rects = [(c - t, cz - w, c + t, cz + w), (c - w, cz - t, c + w, cz + t)]
    for (x0, zz0, x1, zz1) in rects:
        if face[0] == "left":
            sc.on_left(it, face[1], x0, zz0, x1, zz1, col)
        else:
            sc.on_right(it, face[1], x0, zz0, x1, zz1, col)


def hospital(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.15)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    g = _slab(sc, 9, 8, "#CFD8DC", 0.45, side="#90A4AE")
    for k in range(6):                         # parking spaces
        sc.on_top(g, 0.001, 0.4 + k * 0.9, 6.3, 0.45 + k * 0.9, 7.6, "#FFFFFF", "Ground")
    sc.on_top(g, 0.001, 0.4, 7.55, 5.85, 7.6, "#FFFFFF", "Ground")
    wall = rng.choice(["#FFFFFF", "#F1F5F9", "#E3F2FD"])
    glass = rng.choice(["#90CAF9", "#81D4FA", "#B3E5FC"])
    main = sc.box(1.0, 1.0, 0, 4.2, 3.0, 3.6, wall, "Hospital")
    sc.windows(main, 1.0, 1.0, 0.6, 4.2, 3.0, 3.0, glass, rows=4, cols_u=6, cols_v=4, gap=0.16)
    sc.box(1.0, 1.0, 3.6, 4.2, 3.0, 0.15, shade(wall, -0.12), "Hospital", it=main)
    wing = sc.box(5.2, 1.6, 0, 2.6, 2.4, 2.0, wall, "Hospital")
    sc.windows(wing, 5.2, 1.6, 0.5, 2.6, 2.4, 1.5, glass, rows=2, cols_u=4, cols_v=3, gap=0.16)
    red = "#E53935"
    sc.on_left(main, 4.0, 2.3, 0, 3.9, 0.55, shade(glass, -0.15))        # entrance doors
    can = sc.box(2.1, 4.0, 0.6, 2.0, 0.7, 0.12, shade(wall, -0.08), "Hospital")
    sc.box(2.15, 4.6, 0, 0.08, 0.08, 0.6, "#B0BEC5", "Hospital")
    sc.box(3.97, 4.6, 0, 0.08, 0.08, 0.6, "#B0BEC5", "Hospital")
    sg = sc.box(2.6, 4.0, 2.6, 1.0, 0.05, 0.9, "#FFFFFF", "Sign")
    _cross(sc, sg, ("left", 4.05), 2.75, 3.45, 2.65, 3.45, red)
    sc.on_top(main, 3.751, 2.2, 1.6, 3.9, 3.3, "#78909C", "Roof")          # helipad
    hx, hy = P(3.05, 2.45, 3.752)
    main.add("Roof", Shape(ellipse(hx, hy, 0.75, 0.43), stroke="#FFFFFF", width=0.06))
    for (x0, v0, x1, v1) in ((2.75, 2.05, 2.9, 2.85), (3.2, 2.05, 3.35, 2.85), (2.9, 2.38, 3.2, 2.52)):
        sc.on_top(main, 3.753, x0, v0, x1, v1, "#FFFFFF", "Roof")
    # ambulance
    amb = sc.box(6.2, 4.9, 0.12, 1.5, 0.7, 0.75, "#FFFFFF", "Ambulance")
    cab = sc.box(7.7, 4.9, 0.12, 0.55, 0.7, 0.55, "#FFFFFF", "Ambulance")
    sc.on_left(amb, 5.6, 6.2, 0.35, 7.7, 0.45, red)
    _cross(sc, amb, ("left", 5.6), 6.7, 7.2, 0.5, 0.82, red)
    sc.on_right(cab, 8.25, 5.0, 0.38, 5.5, 0.62, "#B3E5FC")
    sc.box(7.7, 5.15, 0.67, 0.2, 0.2, 0.1, "#1E88E5", "Ambulance")
    for (u, v) in ((0.4, 0.5), (8.4, 0.6), (8.4, 3.9), (0.4, 5.3)):
        sc.tree(u, v, 0, rng.uniform(1.0, 1.4), rng.choice(GRASS), "round")
    sc.render(doc, box)
    return doc, _info("hospital", "Isometric Hospital Building with Ambulance", ["hospital building", "ambulance", "red cross", "helipad", "parking"],
                      ["hospital", "healthcare", "medical", "clinic", "emergency", "health care", "medicine", "doctor"],
                      [red, glass], bg, ss=("Healthcare/Medical", "Buildings/Landmarks"))


def school(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.1)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    grass = rng.choice(GRASS)
    g = _slab(sc, 9, 8, grass, 0.45, side="#8D6E63")
    sc.on_top(g, 0.001, 0, 5.4, 9, 6.4, ROAD, "Ground")
    for k in range(18):
        sc.on_top(g, 0.002, k * 0.5 + 0.1, 5.87, k * 0.5 + 0.32, 5.93, "#FFFFFF", "Ground")
    brick = rng.choice(["#C0573E", "#B5654A", "#E8D5B5", shade(acc[1], 0.4)])
    trim = "#FFFFFF"
    sch = sc.box(0.8, 1.0, 0, 5.0, 2.4, 1.9, brick, "School")
    sc.windows(sch, 0.8, 1.0, 0.2, 5.0, 2.4, 1.6, "#B3E5FC", rows=2, cols_u=7, cols_v=3, gap=0.2)
    sc.box(0.75, 0.95, 1.9, 5.1, 2.5, 0.12, trim, "School", it=sch)
    tw = sc.box(2.75, 3.45, 0, 1.1, 1.0, 3.0, brick, "School")      # entrance tower in front of the building
    sc.on_left(tw, 4.45, 2.95, 0, 3.65, 0.9, shade(brick, -0.35))         # front doors
    cx, cy = P(3.3, 4.45, 2.4)
    tw.add("School", Shape(ellipse(cx, cy, 0.3, 0.33), fill="#FFFFFF"))
    tw.add("School", Shape(polygon([(cx, cy), (cx, cy - 0.24), (cx + 0.03, cy - 0.24), (cx + 0.03, cy)]), fill="#37474F"))
    tw.add("School", Shape(polygon([(cx, cy - 0.02), (cx + 0.18, cy + 0.08), (cx + 0.17, cy + 0.11), (cx, cy + 0.02)]), fill="#37474F"))
    roof_c = rng.choice([acc[0], "#455A64", "#1565C0"])
    pr = sc.item(2.7, 3.4, 3.0, 3.9, 4.5, 3.9)                          # pyramid roof on the tower
    a, b, c_, d = (2.7, 3.4), (3.9, 3.4), (3.9, 4.5), (2.7, 4.5)
    apex = (3.3, 3.95, 3.9)
    sc.quad(pr, [(a[0], a[1], 3.0), (b[0], b[1], 3.0), apex], shade(roof_c, 0.1), "Roofs")
    sc.quad(pr, [(d[0], d[1], 3.0), (a[0], a[1], 3.0), apex], shade(roof_c, 0.1), "Roofs")
    sc.quad(pr, [(b[0], b[1], 3.0), (c_[0], c_[1], 3.0), apex], shade(roof_c, -0.3), "Roofs")
    sc.quad(pr, [(c_[0], c_[1], 3.0), (d[0], d[1], 3.0), apex], shade(roof_c, -0.1), "Roofs")
    # flag pole
    fp = sc.cyl(6.4, 1.4, 0, 0.04, 3.0, "#B0BEC5", "Flag")
    fx, fy = P(6.4, 1.4, 2.95)
    fc = rng.choice(acc[:3])
    fp.add("Flag", Shape(polygon([(fx, fy), (fx + 0.8, fy + 0.1), (fx + 0.75, fy + 0.5), (fx, fy + 0.45)]), fill=fc))
    # school bus
    bus = sc.box(1.0, 5.5, 0.15, 2.6, 0.75, 0.85, "#FFC107", "Bus")
    for k in range(5):
        sc.on_left(bus, 6.25, 1.15 + k * 0.48, 0.55, 1.5 + k * 0.48, 0.85, "#B3E5FC")
    sc.on_left(bus, 6.25, 1.0, 0.36, 3.6, 0.42, "#212121")
    sc.on_right(bus, 3.6, 5.6, 0.55, 6.15, 0.85, "#B3E5FC")
    for u in (1.4, 3.1):
        x, y = P(u, 6.25, 0.15)
        bus.add("Bus", Shape(ellipse(x, y, 0.16, 0.18), fill="#263238"))
    # playground: court and a slide
    sc.on_top(g, 0.001, 6.2, 2.6, 8.6, 4.9, rng.choice(["#4FC3F7", "#EF6C00", "#43A047"]), "Court")
    sc.on_top(g, 0.002, 7.38, 2.6, 7.42, 4.9, "#FFFFFF", "Court")
    sl = sc.box(6.6, 3.4, 0, 0.5, 0.5, 1.0, rng.choice(acc[:2]), "Playground")
    sc.quad(sl, [(7.1, 3.45, 1.0), (7.1, 3.85, 1.0), (8.0, 3.85, 0.05), (8.0, 3.45, 0.05)], "#FDD835", "Playground")
    for (u, v) in ((0.4, 0.5), (8.4, 0.6), (8.5, 7.5), (0.5, 7.4), (4.8, 7.3)):
        sc.tree(u, v, 0, rng.uniform(1.0, 1.4), rng.choice(GRASS + ["#2E7D32"]), rng.choice(["round", "pine"]))
    if luminance(bg) > 0.3:
        _clouds(sc, rng, 2, shade(bg, 0.55))
    sc.render(doc, box)
    return doc, _info("school", "Isometric School Building with School Bus", ["school building", "clock tower", "school bus", "playground", "flag"],
                      ["school", "education", "back to school", "kids", "learning", "elementary school", "campus", "students"],
                      [brick, "#FFC107"], bg, ss=("Education", "Buildings/Landmarks"))


# ==================================================================== isometric icon sets
def _ico_house(sc, rng, acc):
    it = sc.box(0, 0, 0, 1.4, 1.2, 0.9, WALL, "Icon")
    sc.gable(0, 0, 0.9, 1.4, 1.2, 0.6, acc[0], "u", it=it, over=0.08)
    sc.on_left(it, 1.2, 0.8, 0, 1.1, 0.55, shade(acc[0], -0.3))
    sc.on_right(it, 1.4, 0.3, 0.4, 0.7, 0.7, "#90CAF9")
    return "house"


def _ico_building(sc, rng, acc):
    it = sc.box(0, 0, 0, 1.0, 1.0, 2.4, "#ECEFF1", "Icon")
    sc.windows(it, 0, 0, 0, 1.0, 1.0, 2.4, shade(acc[1], 0.35), rows=6, cols_u=2, cols_v=2, gap=0.12)
    return "office building"


def _ico_server(sc, rng, acc):
    it = sc.box(0, 0, 0, 0.9, 1.0, 1.9, "#37474F", "Icon")
    for k in range(6):
        z = 0.15 + k * 0.29
        sc.on_left(it, 1.0, 0.08, z, 0.82, z + 0.2, "#455A64")
        sc.on_left(it, 1.0, 0.12, z + 0.07, 0.2, z + 0.13, rng.choice(["#22C55E", acc[0], "#38BDF8"]))
    return "server"


def _ico_phone(sc, rng, acc):
    it = sc.box(0, 0, 0, 0.9, 1.7, 0.12, "#263238", "Icon")
    sc.on_top(it, 0.121, 0.07, 0.1, 0.83, 1.6, shade(acc[1], 0.55))
    for k in range(3):
        sc.on_top(it, 0.122, 0.15, 0.25 + k * 0.42, 0.75, 0.55 + k * 0.42, acc[k % len(acc)])
    return "smartphone"


def _ico_parcel(sc, rng, acc):
    it = sc.box(0, 0, 0, 1.2, 1.0, 0.8, "#D7A86E", "Icon")
    sc.on_top(it, 0.801, 0.55, 0, 0.65, 1.0, "#F3D9AF")
    sc.on_left(it, 1.0, 0.55, 0, 0.65, 0.8, "#F3D9AF")
    return "parcel box"


def _ico_coins(sc, rng, acc):
    for j in range(5):
        sc.cyl(0.5, 0.5, j * 0.14, 0.45, 0.13, "#F5B700", "Icon", top="#FFD54F")
    for j in range(3):
        sc.cyl(1.4, 0.9, j * 0.14, 0.45, 0.13, "#F5B700", "Icon", top="#FFD54F")
    return "gold coins"


def _ico_chart(sc, rng, acc):
    sc.box(0, 0, -0.1, 2.0, 1.0, 0.1, "#ECEFF1", "Icon")
    h = 0.4
    for k in range(4):
        sc.box(0.15 + k * 0.47, 0.3, 0, 0.35, 0.4, h, mix(shade(acc[0], 0.4), acc[0], k / 3), "Icon")
        h += rng.uniform(0.25, 0.45)
    return "bar chart"


def _ico_laptop(sc, rng, acc):
    base = sc.box(0, 0, 0, 1.6, 1.1, 0.08, "#B0BEC5", "Icon")
    sc.on_top(base, 0.081, 0.15, 0.5, 1.45, 0.95, "#78909C")
    scr = sc.box(0, 0, 0.08, 1.6, 0.06, 1.0, "#37474F", "Icon")
    sc.on_left(scr, 0.06, 0.08, 0.15, 1.52, 1.0, shade(acc[1], 0.4))
    return "laptop"


def _ico_tree(sc, rng, acc):
    sc.box(0, 0, -0.1, 1.2, 1.2, 0.1, rng.choice(GRASS), "Icon")
    sc.tree(0.6, 0.6, 0, 1.6, rng.choice(GRASS + ["#2E7D32"]), rng.choice(["round", "pine"]))
    return "tree"


def _ico_battery(sc, rng, acc):
    it = sc.box(0, 0, 0, 0.8, 0.8, 1.6, "#ECEFF1", "Icon")
    sc.box(0.25, 0.25, 1.6, 0.3, 0.3, 0.12, "#90A4AE", "Icon", it=it)
    for k in range(3):
        sc.on_left(it, 0.8, 0.12, 0.15 + k * 0.45, 0.68, 0.5 + k * 0.45, "#22C55E")
    return "battery"


def _ico_lock(sc, rng, acc):
    it = sc.box(0, 0, 0, 1.2, 0.5, 1.0, acc[0], "Icon")
    sc.on_left(it, 0.5, 0.5, 0.35, 0.7, 0.65, shade(acc[0], -0.4))
    x0, y0 = P(0.25, 0.25, 1.0)
    x1, y1 = P(0.95, 0.25, 1.0)
    pts = [((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(a), (y0 + y1) / 2 - 0.55 * math.sin(a)) for a in [i * math.pi / 16 for i in range(17)]]
    it.add("Icon", Shape(polygon(pts, closed=False), stroke="#90A4AE", width=0.12, cap="butt"))
    return "padlock"


def _ico_gift(sc, rng, acc):
    it = sc.box(0, 0, 0, 1.1, 1.1, 0.9, acc[0], "Icon")
    rib = acc[1] if contrast(acc[1], acc[0]) > 1.4 else "#FFD54F"
    sc.on_left(it, 1.1, 0.48, 0, 0.62, 0.9, rib)
    sc.on_right(it, 1.1, 0.48, 0, 0.62, 0.9, shade(rib, -0.2))
    sc.on_top(it, 0.901, 0.48, 0, 0.62, 1.1, rib)
    sc.on_top(it, 0.902, 0, 0.48, 1.1, 0.62, rib)
    return "gift box"


ICONS = [_ico_house, _ico_building, _ico_server, _ico_phone, _ico_parcel, _ico_coins, _ico_chart, _ico_laptop,
         _ico_tree, _ico_battery, _ico_lock, _ico_gift]


def icon_set(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.0)
    bg = rng.choice(["#FFFFFF", "#FFFFFF", pal.bg if luminance(pal.bg) > 0.8 else "#F7F8FA"])
    doc = Doc(W, H, bg)
    n = rng.choice([6, 9, 12]) if W != H else rng.choice([9, 9, 16])
    n = min(n, len(ICONS))
    cols = {6: 3, 9: 3, 12: 4, 16: 4}.get(n, 3)
    if W > H * 1.2 and n == 6:
        cols = 3
    rows = math.ceil(n / cols)
    ax0, ay0, ax1, ay1 = _area(W, H)
    m = min(ax1 - ax0, ay1 - ay0) * 0.06
    cw, ch = (ax1 - ax0 - 2 * m) / cols, (ay1 - ay0 - 2 * m) / rows
    names = []
    tile = rng.random() < 0.5
    for i, fn in enumerate(rng.sample(ICONS, n)):
        sc = Scene()
        names.append(fn(sc, rng, acc))
        c, r = i % cols, i // cols
        x0, y0 = ax0 + m + c * cw, ay0 + m + r * ch
        if tile:
            doc.add("Tiles", Shape(polygon([(x0 + cw / 2, y0 + ch * 0.62), (x0 + cw * 0.9, y0 + ch * 0.83), (x0 + cw / 2, y0 + ch * 1.04 - ch * 0.0),
                                            (x0 + cw * 0.1, y0 + ch * 0.83)]), fill=mix(acc[0], bg, 0.88)))
        sc.render(doc, (x0 + cw * 0.12, y0 + ch * 0.08, x0 + cw * 0.88, y0 + ch * 0.86), fill=0.9)
    return doc, {"kind": "background", "style": "icon_set", "subject": "Isometric Icon Set", "motifs": names[:6],
                 "tags": ["isometric icons", "3d icons", "icon set", "isometric", "3d", "isometric illustration", "objects", "collection"],
                 "colors": acc[:2], "bg": bg, "size_class": "large_digital", "tech": True, "adobe_category": 8,
                 "ss_categories": ["Signs/Symbols", "Objects"], "noun": "", "must": ["isometric icons", "icon set", "vector"]}


# ==================================================================== tech and finance scenes (1.32)
def _monitor(sc, u, v, z, w, scr, rng, kind="candles", acc=None, body="#263238"):
    """A monitor standing on a desk, screen facing +v (toward the viewer's left)."""
    sc.box(u + w / 2 - 0.06, v + 0.1, z, 0.12, 0.08, 0.35, body, "Desk")
    m = sc.box(u, v, z + 0.35, w, 0.06, w * 0.6, body, "Desk")
    sc.on_left(m, v + 0.06, u + 0.04, z + 0.39, u + w - 0.04, z + 0.31 + w * 0.6, scr)
    x0, x1, z0, z1 = u + 0.1, u + w - 0.1, z + 0.45, z + 0.25 + w * 0.6
    up, dn = "#22C55E", "#EF4444"
    if kind == "candles":
        n = 9
        y = (z0 + z1) / 2
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.3) / n
            d = rng.uniform(-0.12, 0.15) * (z1 - z0)
            a, b = y, min(z1 - 0.03, max(z0 + 0.03, y + d))
            c = up if b >= a else dn
            sc.on_left(m, v + 0.061, x + 0.02, min(a, b) - 0.04, x + 0.03, max(a, b) + 0.04, c)
            sc.on_left(m, v + 0.062, x, min(a, b), x + 0.05, max(a, b) + 0.01, c)
            y = b
    elif kind == "line":
        pts, y = [], z0 + 0.1
        for k in range(10):
            pts.append((x0 + (x1 - x0) * k / 9, y))
            y = min(z1 - 0.05, max(z0 + 0.05, y + rng.uniform(-0.05, 0.1)))
        poly = [(x, v + 0.061, zz) for x, zz in pts] + [(x1, v + 0.061, z0), (x0, v + 0.061, z0)]
        sc.quad(m, poly, mix(up, scr, 0.55))
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            sc.quad(m, [(xa, v + 0.062, za), (xb, v + 0.062, zb), (xb, v + 0.062, zb + 0.025), (xa, v + 0.062, za + 0.025)], up)
    else:   # bars
        for k in range(6):
            x = x0 + (x1 - x0) * k / 6
            h = rng.uniform(0.2, 0.9) * (z1 - z0)
            sc.on_left(m, v + 0.061, x + 0.02, z0, x + (x1 - x0) / 6 - 0.03, z0 + h, (acc or [up])[k % len(acc or [up])])
    return m


def trading_desk(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.55)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    dark = luminance(bg) < 0.25
    floor, wall = rng.choice([("#2B3442", "#37474F"), ("#2A2438", "#3B3350"), ("#1F3A35", "#2C4F48")] if dark else
                             [("#E3E7EC", WALL), ("#E9E2D6", "#F7F1E6"), ("#DCE7E3", "#F1F6F3"), ("#E6E1EE", "#F5F2FA")])
    sc.box(0, 0, -0.25, 6, 5, 0.25, floor, "Floor")
    sc.box(-0.2, 0, 0, 0.2, 5, 3.2, wall, "Walls")
    wl = sc.box(0, -0.2, 0, 6, 0.2, 3.2, wall, "Walls")
    # ticker board on the back wall
    sc.on_left(wl, 0.001, 0.6, 2.2, 5.4, 2.9, "#0B1220")
    for k in range(10):
        c = rng.choice(["#22C55E", "#22C55E", "#EF4444"])
        sc.on_left(wl, 0.002, 0.75 + k * 0.46, 2.45, 1.05 + k * 0.46, 2.6, c)
    desk = "#8D6E63" if rng.random() < 0.5 else "#455A64"
    sc.box(0.8, 1.2, 0, 4.2, 1.5, 0.75, desk, "Desk")
    scr = "#0F172A"
    kinds = ["candles", "line", "bars", "candles"]
    rng.shuffle(kinds)
    for k in range(3):
        _monitor(sc, 1.0 + k * 1.35, 1.35, 0.75, 1.2, scr, rng, kinds[k], acc)
    kb = sc.box(2.2, 2.2, 0.75, 1.1, 0.35, 0.04, "#CFD8DC", "Desk")
    sc.box(3.6, 2.25, 0.75, 0.2, 0.3, 0.04, "#CFD8DC", "Desk")
    sc.cyl(1.4, 2.4, 0.75, 0.12, 0.25, "#FFFFFF", "Desk", top="#6D4C41")
    # chair
    ch = rng.choice(acc[:2])
    sc.cyl(2.75, 3.6, 0, 0.06, 0.45, "#37474F", "Chair")
    sc.box(2.35, 3.2, 0.45, 0.8, 0.8, 0.15, ch, "Chair")
    sc.box(2.35, 3.85, 0.6, 0.8, 0.15, 0.85, ch, "Chair")
    # plant and coins
    sc.cyl(5.4, 4.4, 0, 0.25, 0.45, "#B0BEC5", "Plant")
    sc.tree(5.4, 4.4, 0.45, 1.1, "#4CAF50", "round", "#5D4037", "Plant")
    for j in range(5):
        sc.cyl(4.6, 2.3, 0.75 + j * 0.06, 0.13, 0.05, "#F5B700", "Coins", top="#FFD54F")
    sc.render(doc, box)
    return doc, _info("trading_desk", "Isometric Stock Trading Desk with Monitors and Charts",
                      ["trading desk", "monitors", "candlestick chart", "ticker board", "office chair"],
                      ["stock market", "trading", "trader", "investment", "forex", "crypto trading", "finance", "workplace", "charts"],
                      acc[:2], bg, ss=("Business/Finance", "Technology"), tech=True)


def crypto_mining(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.7)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    dark = luminance(bg) < 0.25
    floor = rng.choice(["#263040", "#2A2438", "#1F3A35"] if dark else ["#D5DBE1", "#E2DBCF", "#D3E2DC", "#DED7EA"])
    sc.box(0, 0, -0.3, 6.5, 5.5, 0.3, floor, "Floor")
    led = [acc[0], "#22D3EE", "#A78BFA", "#22C55E"]
    frame_c = rng.choice(["#90A4AE", "#B08968", "#7D8597", "#A3B18A"])
    for row in range(2):
        v = 0.6 + row * 2.3
        frame = frame_c
        for lvl in range(3):                                   # open shelf with GPU rigs
            z = lvl * 0.75
            sc.box(0.5, v, z, 4.6, 1.1, 0.06, frame, "Rigs")
            for g in range(6):
                u = 0.7 + g * 0.72
                gp = sc.box(u, v + 0.15, z + 0.06, 0.16, 0.8, 0.55, "#1F2937", "Rigs")
                sc.on_left(gp, v + 0.95, u + 0.02, z + 0.12, u + 0.14, z + 0.55, "#374151")
                sc.on_left(gp, v + 0.951, u + 0.04, z + 0.45, u + 0.12, z + 0.5, rng.choice(led))
                sc.on_right(gp, u + 0.16, v + 0.25, z + 0.15, v + 0.85, z + 0.52, "#2D3748")
        for u in (0.5, 5.04):
            sc.box(u, v, 0, 0.06, 1.1, 2.3, frame, "Rigs")
    # big glowing coin floating over the room
    coin = "#F7931A" if rng.random() < 0.6 else "#F5B700"
    cx, cy = P(5.9, 2.7, 3.4)
    r = 0.95
    sc.flat.append(("Coin", Shape(circle(cx + r * 0.14, cy + r * 0.08, r), fill=shade(coin, -0.3))))
    sc.flat.append(("Coin", Shape(circle(cx, cy, r), fill=coin)))
    sc.flat.append(("Coin", Shape(circle(cx, cy, r * 0.78), fill=shade(coin, -0.1))))
    sc.flat.append(("Coin", Shape(circle(cx - r * 0.06, cy - r * 0.06, r * 0.7), fill=coin)))
    for k in range(4):
        y = cy - r * 0.38 + k * r * 0.25
        sc.flat.append(("Coin", Shape(rect_(cx - r * 0.28, y, r * 0.56, r * 0.12), fill=shade(coin, -0.35))))
    for j in range(6):                                         # coin stacks on the floor
        sc.cyl(5.7, 4.6, j * 0.07, 0.2, 0.06, "#F5B700", "Coins", top="#FFD54F")
        if j < 4:
            sc.cyl(6.1, 4.2, j * 0.07, 0.2, 0.06, "#F5B700", "Coins", top="#FFD54F")
    # cooling fan box
    fb = sc.box(5.4, 0.4, 0, 0.9, 0.9, 1.2, "#ECEFF1" if not dark else "#B0BEC5", "Fan")
    sc.on_left(fb, 1.3, 5.5, 0.2, 6.2, 1.0, "#78909C")
    sc.render(doc, box)
    return doc, _info("crypto_mining", "Isometric Cryptocurrency Mining Farm with GPU Rigs",
                      ["mining rigs", "graphics cards", "crypto coin", "coin stacks", "server room"],
                      ["cryptocurrency", "crypto mining", "blockchain", "mining farm", "digital currency", "gpu", "technology", "finance"],
                      [coin] + acc[:1], bg, ss=("Technology", "Business/Finance"), tech=True)


def fintech_phone(rng, W, H, pal):
    """A smartphone lying flat with a finance app on screen and money things floating around it. The screen can be a
    wallet, a trading chart, a money transfer, a card manager or a finished payment; the extras (credit card, coin stacks,
    shield or padlock, banknotes, 3D bar chart, gold bars, growth arrow) are picked and placed differently each time,
    and the whole scene may be mirrored."""
    bg, acc = _colors(rng, pal, 0.4)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    flip = rng.random() < 0.5
    def S(u, v):
        return (v, u) if flip else (u, v)
    def BOX(u, v, z, du, dv, dz, col, layer="Scene", **kw):
        u2, v2 = S(u, v)
        du2, dv2 = (dv, du) if flip else (du, dv)
        return sc.box(u2, v2, z, du2, dv2, dz, col, layer, **kw)
    def TOP(it, z, u0, v0, u1, v1, col, layer="Detail"):
        a0, b0 = S(u0, v0)
        a1, b1 = S(u1, v1)
        return sc.on_top(it, z, min(a0, a1), min(b0, b1), max(a0, a1), max(b0, b1), col, layer)
    def CYL(u, v, z, r, h, col, layer="Scene", **kw):
        a, b = S(u, v)
        return sc.cyl(a, b, z, r, h, col, layer, **kw)
    def PP(u, v, z):
        return P(*S(u, v), z)
    body = rng.choice(["#1F2937", "#E5E7EB", "#111827", mix(acc[0], "#1F2937", 0.6)])
    dark_screen = rng.random() < 0.4
    screen = "#0F172A" if dark_screen else "#F8FAFC"
    ink = "#CBD5E1" if dark_screen else "#334155"
    soft = mix(ink, screen, 0.55)
    pw, pl, th = 3.2, 6.2, rng.choice([0.22, 0.28, 0.34])
    ph = BOX(0, 0, 0, pw, pl, th, body, "Phone")
    z = th + 0.001
    TOP(ph, z, 0.15, 0.25, pw - 0.15, pl - 0.25, screen, "Screen")
    z += 0.001
    TOP(ph, z, 1.2, 0.38, 2.0, 0.48, mix(body, screen, 0.5), "Screen")          # speaker slot
    app = rng.choice(["wallet", "chart", "transfer", "cards", "paid"])
    x0, x1, y0, y1 = 0.35, pw - 0.35, 0.7, pl - 0.45
    pos, neg = "#22C55E", "#EF4444"
    if app == "wallet":
        TOP(ph, z, x0, y0, x1, y0 + 1.6, acc[0], "Screen")
        TOP(ph, z + 0.001, x0 + 0.2, y0 + 0.3, x0 + 1.9, y0 + 0.55, "#FFFFFF", "Screen")
        TOP(ph, z + 0.001, x0 + 0.2, y0 + 0.75, x0 + 1.4, y0 + 1.25, mix("#FFFFFF", acc[0], 0.4), "Screen")
        for j in range(4):
            v = y0 + 1.95 + j * 0.62
            TOP(ph, z, x0, v, x0 + 0.42, v + 0.42, mix(acc[j % len(acc)], screen, 0.3), "Screen")
            TOP(ph, z, x0 + 0.62, v + 0.1, x0 + 1.75, v + 0.2, soft, "Screen")
            TOP(ph, z, x1 - 0.45, v + 0.1, x1, v + 0.2, pos if j % 2 else neg, "Screen")
        TOP(ph, z, x0, y1 - 0.8, x1, y1, mix(acc[1], screen, 0.2), "Screen")
    elif app == "chart":
        TOP(ph, z, x0, y0, x0 + 1.4, y0 + 0.25, ink, "Screen")
        TOP(ph, z, x0, y0 + 0.4, x0 + 0.9, y0 + 0.55, pos, "Screen")
        n = 10
        price = 0.5
        bot = y0 + 3.3
        for k in range(n):                       # candles on the screen
            o = price
            price = max(0.1, min(0.95, price + rng.uniform(-0.18, 0.24)))
            hi, lo = max(o, price), min(o, price)
            u = x0 + (x1 - x0) * (k + 0.5) / n
            col = pos if price >= o else neg
            TOP(ph, z, u - 0.02, bot - (hi + 0.08) * 2.2, u + 0.02, bot - (lo - 0.06) * 2.2, col, "Screen")
            TOP(ph, z + 0.001, u - 0.08, bot - hi * 2.2, u + 0.08, bot - lo * 2.2 + 0.02, col, "Screen")
        for k in range(3):
            TOP(ph, z, x0 + k * 0.85, y1 - 1.4, x0 + k * 0.85 + 0.7, y1 - 0.9, mix(acc[k % len(acc)], screen, 0.25), "Screen")
        TOP(ph, z, x0, y1 - 0.7, (x0 + x1) / 2 - 0.05, y1, pos, "Screen")
        TOP(ph, z, (x0 + x1) / 2 + 0.05, y1 - 0.7, x1, y1, neg, "Screen")
    elif app == "transfer":
        for k, u in enumerate((x0 + 0.1, x1 - 0.8)):
            TOP(ph, z, u, y0 + 0.2, u + 0.7, y0 + 0.9, mix(acc[k], screen, 0.15), "Screen")
        TOP(ph, z, x0 + 1.0, y0 + 0.5, x1 - 1.0, y0 + 0.6, acc[1], "Screen")
        TOP(ph, z, x0 + 0.4, y0 + 1.3, x1 - 0.4, y0 + 1.75, ink, "Screen")
        for r in range(4):                          # keypad
            for c in range(3):
                u = x0 + 0.1 + c * 0.82
                v = y0 + 2.2 + r * 0.62
                TOP(ph, z, u, v, u + 0.62, v + 0.44, mix(ink, screen, 0.82), "Screen")
        TOP(ph, z, x0, y1 - 0.65, x1, y1, acc[0], "Screen")
    elif app == "cards":
        for k in range(3):
            v = y0 + k * 0.32
            TOP(ph, z + k * 0.001, x0 + k * 0.1, v, x1 - k * 0.1, v + 1.5, acc[(2 - k) % len(acc)], "Screen")
        TOP(ph, z + 0.004, x0 + 0.35, y0 + 0.95, x0 + 0.75, y0 + 1.25, "#F5C542", "Screen")
        for j in range(4):
            v = y0 + 2.4 + j * 0.55
            TOP(ph, z, x0, v, x0 + 0.38, v + 0.38, mix(acc[j % len(acc)], screen, 0.35), "Screen")
            TOP(ph, z, x0 + 0.55, v + 0.12, x1 - 0.6, v + 0.22, soft, "Screen")
    else:   # paid: a big tick, the amount, two lines of detail
        cu, cv, r = (x0 + x1) / 2, y0 + 1.35, 0.95
        disc = lambda q: [(*S(cu + q * math.cos(t), cv + q * math.sin(t)), z) for t in (math.tau * i / 48 for i in range(48))]
        sc.quad(ph, disc(r), mix(pos, screen, 0.72), "Screen")
        sc.quad(ph, disc(r * 0.76), pos, "Screen")
        tick = [(-0.40, 0.02), (-0.28, -0.10), (-0.10, 0.08), (0.28, -0.30), (0.40, -0.18), (-0.10, 0.32)]
        a, b = S(cu, cv)                      # turned to face us, or it reads as an L
        sc.quad(ph, [(a + (u * 0.75 + v * 1.1) * r, b + (v * 1.1 - u * 0.75) * r, z) for u, v in tick], "#FFFFFF", "Screen")
        TOP(ph, z, x0 + 0.45, y0 + 2.65, x1 - 0.45, y0 + 2.95, ink, "Screen")
        TOP(ph, z, x0 + 0.75, y0 + 3.12, x1 - 0.75, y0 + 3.24, soft, "Screen")
        for k in range(2):
            v = y0 + 3.6 + k * 0.32
            TOP(ph, z, x0, v, x0 + 0.85, v + 0.12, soft, "Screen")
            TOP(ph, z, x1 - 0.6, v, x1, v + 0.12, ink, "Screen")
        TOP(ph, z, x0, y1 - 0.6, x1, y1, acc[0], "Screen")
    # ---- extras around the phone (portrait coordinates; mirrored with the phone)
    extras = rng.sample(["card", "coins", "guard", "bills", "bars3d", "gold", "arrow"], rng.randint(2, 4))
    if "card" not in extras and rng.random() < 0.5:
        extras.append("card")
    names = []
    for e in extras:
        if e == "card":
            cc = acc[1]
            lift = rng.uniform(1.6, 2.6)
            cu, cv = rng.choice([(1.6, 1.8), (-0.6, 2.4), (1.2, 4.2)])
            TOP(ph, z + 0.002, max(0.15, cu + 0.1), cv + 0.6, min(pw - 0.1, cu + 1.6), cv + 1.6, mix(screen, "#000000", 0.12), "Shadows")
            card = BOX(cu, cv, lift, 2.0, 1.25, 0.08, cc, "Card")
            TOP(card, lift + 0.081, cu, cv + 0.25, cu + 2.0, cv + 0.45, shade(cc, -0.35))
            TOP(card, lift + 0.081, cu + 0.2, cv + 0.7, cu + 0.55, cv + 0.95, "#F5C542")
            for k in range(3):
                TOP(card, lift + 0.081, cu + 0.8 + k * 0.38, cv + 0.9, cu + 1.1 + k * 0.38, cv + 1.0, mix(cc, "#FFFFFF", 0.6))
            names.append("credit card")
        elif e == "coins":
            spots = rng.sample([(-0.9, 4.6), (-0.6, 5.6), (-1.0, 1.0), (4.2, 5.8), (4.0, 0.3), (-0.8, 3.0)], rng.randint(1, 3))
            for u, v in spots:
                for j in range(rng.randint(2, 7)):
                    CYL(u, v, j * 0.09, 0.32, 0.08, "#F5B700", "Coins", top="#FFD54F")
            names.append("gold coins")
        elif e == "bills":
            u, v = rng.choice([(-2.0, 2.0), (3.8, 3.2), (-1.8, 4.6)])
            green = rng.choice(["#4CAF50", "#2E7D32", "#66BB6A"])
            n = rng.randint(3, 7)
            for k in range(n):
                b = BOX(u + rng.uniform(-0.05, 0.05), v, k * 0.07, 1.2, 2.2, 0.07, green, "Bills")
            TOP(b, n * 0.07 + 0.001, u + 0.12, v + 0.9, u + 1.08, v + 1.3, "#E8F5E9")
            TOP(b, n * 0.07 + 0.002, u + 0.45, v + 0.95, u + 0.75, v + 1.25, shade(green, -0.2))
            names.append("banknotes")
        elif e == "bars3d":
            u, v = rng.choice([(-1.9, 0.4), (-1.9, 2.6), (0.6, -2.6), (1.8, -2.6)])     # tall: behind the phone
            horiz = v < 0
            hs = sorted(rng.uniform(0.4, 2.6) for _ in range(4))
            for k, hgt in enumerate(hs):
                BOX(u + (k * 0.55 if horiz else 0), v + (0 if horiz else k * 0.55), 0, 0.45, 0.45, hgt, acc[k % len(acc)], "Chart")
            names.append("bar chart")
        elif e == "gold":
            u, v = rng.choice([(-1.8, 0.6), (3.9, 5.0), (-2.0, 5.0)])
            for k, (du, dv, dz) in enumerate([(0, 0, 0), (0.75, 0, 0), (0.37, 0.0, 0.32)][:rng.randint(1, 3)]):
                BOX(u + du, v + dv, dz, 0.65, 1.3, 0.32, "#E6B422", "Gold", top="#F7D36B")
            names.append("gold bars")
        elif e == "arrow":
            x, y = PP(rng.choice([-0.8, 3.4]), rng.choice([0.5, 3.5]), rng.uniform(1.8, 2.6))
            r = 0.9
            col = pos
            body_ = [(x - r * 0.9, y + r * 0.5), (x - r * 0.1, y - r * 0.2), (x + r * 0.2, y + r * 0.1), (x + r * 0.75, y - r * 0.45)]
            sc.flat.append(("Arrow", Shape(polygon(body_, closed=False), stroke=shade(col, -0.3), width=r * 0.3, cap="round", join="round")))
            sc.flat.append(("Arrow", Shape(polygon([(px - 0.06, py - 0.08) for px, py in body_], closed=False), stroke=col, width=r * 0.3, cap="round", join="round")))
            tip = (x + r * 1.05, y - r * 0.75)
            sc.flat.append(("Arrow", Shape(polygon([(tip[0] - 0.06, tip[1] - 0.08), (x + r * 0.35, y - r * 0.7), (x + r * 0.95, y - r * 0.1)]), fill=col)))
            names.append("growth arrow")
        else:   # shield or padlock floating over the phone
            sh = acc[2] if contrast(acc[2], bg) > 1.4 else pos
            x, y = PP(rng.choice([-0.4, 1.6, 3.2]), rng.choice([1.2, 0.2]), 2.2)
            r = 0.6
            if rng.random() < 0.6:
                pts = [(x - r, y - r * 0.8), (x, y - r * 1.1), (x + r, y - r * 0.8), (x + r * 0.9, y + r * 0.2), (x, y + r), (x - r * 0.9, y + r * 0.2)]
                sc.flat.append(("Shield", Shape(polygon([(a + 0.08, b + 0.1) for a, b in pts]), fill=shade(sh, -0.35))))
                sc.flat.append(("Shield", Shape(polygon(pts), fill=sh)))
                sc.flat.append(("Shield", Shape(Path().M(x - r * 0.4, y - r * 0.05).L(x - r * 0.1, y + r * 0.3).L(x + r * 0.45, y - r * 0.35),
                                                stroke="#FFFFFF", width=r * 0.2, cap="round", join="round")))
                names.append("security shield")
            else:
                pts = [(x + r * 0.55 * math.cos(math.pi + t / 20 * math.pi), y - r * 0.2 + r * 0.6 * math.sin(math.pi + t / 20 * math.pi)) for t in range(21)]
                sc.flat.append(("Lock", Shape(polygon(pts, closed=False), stroke=mix(sh, "#FFFFFF", 0.3), width=r * 0.22, cap="butt")))
                sc.flat.append(("Lock", Shape(rounded_rect(x - r * 0.8 + 0.08, y - r * 0.2 + 0.1, r * 1.6, r * 1.2, r * 0.18), fill=shade(sh, -0.35))))
                sc.flat.append(("Lock", Shape(rounded_rect(x - r * 0.8, y - r * 0.2, r * 1.6, r * 1.2, r * 0.18), fill=sh)))
                sc.flat.append(("Lock", Shape(circle(x, y + r * 0.3, r * 0.17), fill="#FFFFFF")))
                names.append("padlock")
    sc.render(doc, box, fill=rng.uniform(0.75, 0.88))
    what = {"wallet": "Mobile Banking App", "chart": "Stock Trading App", "transfer": "Money Transfer App", "cards": "Digital Wallet App",
            "paid": "Payment Confirmation App"}[app]
    extra_txt = " and ".join(n.title() for n in names[:2]) if names else "Coins"
    return doc, _info("fintech_phone", f"Isometric {what} on Smartphone with {extra_txt}",
                      ["smartphone", what.lower()] + names,
                      ["mobile banking", "fintech", "online payment", "digital wallet", "e-wallet", "finance", "money transfer", "security"]
                      + (["stock market", "trading"] if app == "chart" else []) + (["payment successful", "check mark"] if app == "paid" else []),
                      acc[:2], bg, ss=("Business/Finance", "Technology"), tech=True)


def cloud_network(rng, W, H, pal):
    bg, acc = _colors(rng, pal, 0.5)
    doc, box = _frame(W, H, bg)
    sc = Scene()
    dark = luminance(bg) < 0.25
    base = "#ECEFF1" if not dark else "#334155"
    sc.box(0, 0, -0.3, 7, 7, 0.3, base, "Base")
    hub = (3.5, 3.5)
    devices = [(1.0, 1.0, "server"), (5.6, 1.0, "laptop"), (1.0, 5.6, "phone"), (5.6, 5.6, "server"), (3.5, 6.2, "db"), (6.3, 3.5, "db")]
    lc = acc[0]
    for u, v, kind in devices:                                  # connection lines on the base
        sc.on_top(sc.items[0], 0.002, min(u, hub[0]) - 0.04, v - 0.04, max(u, hub[0]) + 0.04, v + 0.04, mix(lc, base, 0.3))
        sc.on_top(sc.items[0], 0.002, hub[0] - 0.04, min(v, hub[1]) - 0.04, hub[0] + 0.04, max(v, hub[1]) + 0.04, mix(lc, base, 0.3))
    for u, v, kind in devices:
        sc.cyl(u, v, 0, 0.55, 0.06, shade(base, -0.12), "Pads")
        if kind == "server":
            it = sc.box(u - 0.35, v - 0.35, 0.06, 0.7, 0.7, 1.4, "#263238", "Devices")
            for k in range(5):
                sc.on_left(it, v + 0.35, u - 0.3, 0.2 + k * 0.25, u + 0.3, 0.36 + k * 0.25, "#37474F")
                sc.on_left(it, v + 0.351, u - 0.25, 0.25 + k * 0.25, u - 0.18, 0.31 + k * 0.25, rng.choice([lc, "#22C55E"]))
        elif kind == "db":
            for k in range(3):
                sc.cyl(u, v, 0.06 + k * 0.4, 0.4, 0.34, acc[1], "Devices", top=shade(acc[1], 0.3))
        elif kind == "laptop":
            sc.box(u - 0.5, v - 0.35, 0.06, 1.0, 0.7, 0.05, "#B0BEC5", "Devices")
            l = sc.box(u - 0.5, v - 0.35, 0.11, 1.0, 0.05, 0.65, "#455A64", "Devices")
            sc.on_left(l, v - 0.3, u - 0.45, 0.15, u + 0.45, 0.72, lc)
        else:
            p = sc.box(u - 0.3, v - 0.45, 0.06, 0.6, 0.9, 0.06, "#1F2937", "Devices")
            sc.on_top(p, 0.121, u - 0.25, v - 0.38, u + 0.25, v + 0.38, mix(lc, "#FFFFFF", 0.3))
    # cloud above the hub
    sc.cyl(hub[0], hub[1], 0, 0.6, 0.08, shade(base, -0.12), "Pads")
    sc.cyl(hub[0], hub[1], 0.08, 0.08, 1.6, mix(lc, base, 0.3), "Hub")
    cx, cy = P(hub[0], hub[1], 2.6)
    cc = "#FFFFFF" if not dark else "#E2E8F0"
    for dx, dy, r in ((-0.75, 0.15, 0.55), (0.75, 0.15, 0.55), (0, -0.2, 0.8), (-0.3, 0.3, 0.5), (0.35, 0.3, 0.5)):
        sc.flat.append(("Cloud", Shape(circle(cx + dx + 0.06, cy + dy + 0.12, r), fill=shade(cc, -0.18))))
    for dx, dy, r in ((-0.75, 0.15, 0.55), (0.75, 0.15, 0.55), (0, -0.2, 0.8), (-0.3, 0.3, 0.5), (0.35, 0.3, 0.5)):
        sc.flat.append(("Cloud", Shape(circle(cx + dx, cy + dy, r), fill=cc)))
    sc.flat.append(("Cloud", Shape(Path().M(cx, cy + 0.35).L(cx, cy - 0.3), stroke=lc, width=0.14, cap="round")))
    sc.flat.append(("Cloud", Shape(polygon([(cx - 0.22, cy - 0.12), (cx + 0.22, cy - 0.12), (cx, cy - 0.42)]), fill=lc)))
    sc.render(doc, box, fill=0.85)
    return doc, _info("cloud_network", "Isometric Cloud Computing Network with Servers and Devices",
                      ["cloud", "servers", "database", "laptop", "smartphone", "network connections"],
                      ["cloud computing", "cloud storage", "network", "data transfer", "hosting", "saas", "technology", "database"],
                      acc[:2], bg, ss=("Technology", "Business/Finance"), tech=True)


STYLES = {
    "city": "Isometric city block",
    "house": "Isometric house with garden",
    "office": "Isometric home office desk",
    "server_room": "Isometric server room / data center",
    "factory": "Isometric factory",
    "island": "Isometric floating island",
    "growth": "Isometric growth chart",
    "living_room": "Isometric living room",
    "shop": "Isometric shop front",
    "cubes": "Isometric cubes background",
    "energy": "Isometric solar and wind farm",
    "phone_apps": "Isometric phone with floating apps",
    "warehouse": "Isometric warehouse",
    "cafe": "Isometric coffee shop",
    "farm": "Isometric farm",
    "hospital": "Isometric hospital",
    "school": "Isometric school",
    "icon_set": "Isometric icon set",
    "trading_desk": "Isometric trading desk",
    "crypto_mining": "Isometric crypto mining farm",
    "fintech_phone": "Isometric mobile banking phone",
    "cloud_network": "Isometric cloud network",
}
GENERATORS = {"city": city, "house": house, "office": office, "server_room": server_room, "factory": factory,
              "island": island, "growth": growth, "living_room": living_room, "shop": shop, "cubes": cubes,
              "energy": energy, "phone_apps": phone_apps, "warehouse": warehouse, "cafe": cafe,
              "farm": farm, "hospital": hospital, "school": school, "icon_set": icon_set,
              "trading_desk": trading_desk, "crypto_mining": crypto_mining, "fintech_phone": fintech_phone, "cloud_network": cloud_network}

from . import iso2 as _i2      # noqa: E402  track, courts, construction, beach, balloons, reef - with lighting
STYLES.update(_i2.STYLES)
GENERATORS.update(_i2.GENERATORS)

from . import iso3 as _i3      # noqa: E402  christmas, camping, concert, playground, game level
STYLES.update(_i3.STYLES)
GENERATORS.update(_i3.GENERATORS)

from . import iso4 as _i4      # noqa: E402  halloween, ski, harbour, moon base, laboratory
STYLES.update(_i4.STYLES)
GENERATORS.update(_i4.GENERATORS)

from . import iso5 as _i5      # noqa: E402  glossy tech devices set, bright city district
STYLES.update(_i5.STYLES)
GENERATORS.update(_i5.GENERATORS)

from . import iso6 as _i6      # noqa: E402  gift boxes, Christmas tree with presents, birthday cake
STYLES.update(_i6.STYLES)
GENERATORS.update(_i6.GENERATORS)

# the older scenes: more colour behind them, people in them
_LIFE = {"house": (1.7, 3, 6), "office": (2.6, 1, 0), "server_room": (2.3, 3, 0), "factory": (1.1, 8, 0), "living_room": (2.5, 2, 0), "shop": (2.0, 5, 0), "warehouse": (1.9, 5, 0),
         "cafe": (2.5, 5, 0), "farm": (1.4, 5, 8), "hospital": (1.3, 7, 4), "school": (1.4, 9, 6), "island": (1.5, 3, 4), "crypto_mining": (1.7, 4, 0), "iso_lab": (2.0, 4, 0), "cloud_network": (1.4, 5, 0)}


def _lively(style, fn):
    def make(rng, W, H, pal):
        import copy
        pal = copy.copy(pal)
        if (luminance(pal.bg) > 0.72 or (luminance(pal.bg) < 0.03 and style not in ("server_room", "crypto_mining"))) and rng.random() > 0.12:                  # a clear colour in place of off-white
            sat = lambda c: max(int(c[i:i + 2], 16) for i in (1, 3, 5)) - min(int(c[i:i + 2], 16) for i in (1, 3, 5))
            pool = [mix(c, "#FFFFFF", 0.3 if luminance(c) < 0.35 else 0.12) for c in pal.colors if sat(c) > 95 and luminance(c) < 0.75]
            pool = [c for c in pool if sat(c) > 110]                          # no muddy browns
            pal.bg = rng.choice(pool + ["#F4B942", "#7CC6BE", "#F28B8B", "#8FB8F0", "#C6B3F2", "#F7A072", "#2F6F8F", "#A8DCC0"][:max(4, 8 - 2 * len(pool))])
        size, n, green = _LIFE[style]
        _LIVE[0] = (rng, size, n + rng.randint(0, 2), green)
        try:
            return fn(rng, W, H, pal)
        finally:
            _LIVE[0] = None
    return make


for _k in _LIFE:
    if _k in GENERATORS:
        GENERATORS[_k] = _lively(_k, GENERATORS[_k])


from . import pixiso as _pixiso  # noqa: E402  isometric pixel art: towns, rooms, sheets
STYLES.update(_pixiso.STYLES)
GENERATORS.update(_pixiso.GENERATORS)
from . import pixplaces as _pixplaces  # noqa: E402  the beach, the park, the subway, Christmas
STYLES.update(_pixplaces.STYLES)
GENERATORS.update(_pixplaces.GENERATORS)
from . import pixdays as _pixdays  # noqa: E402  Valentine's Day and St Patrick's Day
STYLES.update(_pixdays.STYLES)
GENERATORS.update(_pixdays.GENERATORS)
from . import pixcity as _pixcity  # noqa: E402  city posters
STYLES.update(_pixcity.STYLES)
GENERATORS.update(_pixcity.GENERATORS)
