"""Copyright-free symbol sets, all drawn here from their standard meanings (no trademarked or certification marks such
as the Green Dot, CE, FSC, the Leaping Bunny, Energy Star or the GINETEX laundry care symbols):
packaging handling marks, recycling marks and plastic codes 1-7, kitchenware marks, cosmetics marks and diamond
hazard warnings. Each set comes in a grid, with or without short captions, in several frame styles."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, polygon, circle, ellipse, arc, smooth_open, smooth_closed, star, mix


class _G:
    """Drawing one symbol in a box of half-size u centred at (cx, cy); coordinates are -1..1."""
    def __init__(self, doc, cx, cy, u, col, layer="Symbols", knock="#FFFFFF"):
        self.doc, self.cx, self.cy, self.u, self.col, self.layer = doc, cx, cy, u, col, layer
        self.knock = knock                     # the colour behind the symbol, for cut-out details

    def P(self, x, y):
        return (self.cx + x * self.u, self.cy + y * self.u)

    def fill(self, pts, col=None):
        self.doc.add(self.layer, Shape(polygon([self.P(x, y) for x, y in pts]), fill=col or self.col))

    def line(self, pts, w=0.08, col=None, closed=False, smooth=False):
        q = [self.P(x, y) for x, y in pts]
        path = (smooth_closed(q, 0.5) if closed else smooth_open(q)) if smooth else polygon(q, closed=closed)
        self.doc.add(self.layer, Shape(path, stroke=col or self.col, width=w * self.u, cap="round", join="round"))

    def circ(self, x, y, r, fill=True, w=0.08, col=None):
        c = circle(*self.P(x, y), r * self.u)
        self.doc.add(self.layer, Shape(c, fill=(col or self.col) if fill else None, stroke=None if fill else (col or self.col), width=0 if fill else w * self.u))

    def arcl(self, x, y, r, a0, a1, w=0.08, col=None):
        self.doc.add(self.layer, Shape(arc(*self.P(x, y), r * self.u, a0, a1), stroke=col or self.col, width=w * self.u, cap="round"))

    def text(self, s, x, y, cap, font="montserrat_bold", col=None):
        from . import fonts
        for g in fonts.text(font, s, *self.P(x, y), cap * self.u, None, col or self.col, keep_case=True)[0]:
            self.doc.add(self.layer, g)

    def cross(self, w=0.11, col=None):
        self.line([(-0.85, -0.85), (0.85, 0.85)], w, col)

    def box(self, x, y, w, h, fill=False, lw=0.07):
        q = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        if fill:
            self.fill(q)
        else:
            self.line(q, lw, closed=True)


def _arrow_up(g, x, y0, y1, w=0.1):
    g.line([(x, y1), (x, y0 + 0.15)], w)
    g.fill([(x - 0.2, y0 + 0.25), (x, y0 - 0.05), (x + 0.2, y0 + 0.25)])


def _loop(g, scale=0.85, w=0.13, cut=0.0):
    """Three arrows chasing each other round a circle (a generic recycling loop)."""
    r = scale * 0.72
    for k in range(3):
        a0 = -math.pi / 2 + math.tau * k / 3 + 0.22
        a1 = a0 + math.tau / 3 - 0.62
        g.arcl(0, 0, r, a0, a1, w)
        hx, hy = math.cos(a1 + 0.3) * r, math.sin(a1 + 0.3) * r
        tx, ty = -math.sin(a1), math.cos(a1)
        bx, by = math.cos(a1) * r, math.sin(a1) * r
        nx, ny = math.cos(a1), math.sin(a1)
        h = w * 1.9
        g.fill([(hx, hy), (bx + nx * h, by + ny * h), (bx - nx * h, by - ny * h)])
    return

    pts = [(0, -0.82), (0.75, 0.55), (-0.75, 0.55)]
    pts = [(x * scale, y * scale + 0.05) for x, y in pts]
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        dx, dy = b[0] - a[0], b[1] - a[1]
        s0, s1 = a[0] + dx * 0.18, a[1] + dy * 0.18
        e0, e1 = a[0] + dx * 0.72, a[1] + dy * 0.72
        g.line([(s0, s1), (e0, e1)], w)
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        hx, hy = a[0] + dx * 0.86, a[1] + dy * 0.86
        g.fill([(hx, hy), (e0 + nx * 0.17, e1 + ny * 0.17), (e0 - nx * 0.17, e1 - ny * 0.17)])



class _Sub:
    """Draw with a _G at an offset and scale, restoring it afterwards."""
    def __init__(self, g, x, y, k):
        self.g, self.x, self.y, self.k = g, x, y, k

    def __enter__(self):
        g = self.g
        self.keep = (g.cx, g.cy, g.u)
        g.cx, g.cy, g.u = g.cx + self.x * g.u, g.cy + self.y * g.u, g.u * self.k
        return g

    def __exit__(self, *a):
        self.g.cx, self.g.cy, self.g.u = self.keep


W_ = 0.1          # one stroke weight for every symbol


def _sfill(g, pts, col=None, t=0.5):
    g.doc.add(g.layer, Shape(smooth_closed([g.P(x, y) for x, y in pts], t), fill=col or g.col))


def _head(g, tip, base, half, col=None):
    """A triangular arrowhead from base point toward tip."""
    dx, dy = tip[0] - base[0], tip[1] - base[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * half, dx / L * half
    g.fill([tip, (base[0] + nx, base[1] + ny), (base[0] - nx, base[1] - ny)], col)


def _arrow(g, p0, p1, w=W_, head=0.22, col=None):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    base = (p1[0] - ux * head * 1.5, p1[1] - uy * head * 1.5)
    g.line([p0, (base[0] + ux * 0.02, base[1] + uy * 0.02)], w, col)
    _head(g, p1, base, head, col)


def _no(g):
    """The 'do not' cross over the whole symbol."""
    g.line([(-0.78, -0.78), (0.78, 0.78)], W_ * 1.15)
    g.line([(0.78, -0.78), (-0.78, 0.78)], W_ * 1.15)


def _rbox(g, x0, y0, x1, y1, fill=False, r=0.06, w=W_, col=None):
    pth = rounded_rect(*g.P(x0, y0), (x1 - x0) * g.u, (y1 - y0) * g.u, r * g.u)
    g.doc.add(g.layer, Shape(pth, fill=(col or g.col) if fill else None, stroke=None if fill else (col or g.col), width=0 if fill else w * g.u))


def _parcel(g, x0, y0, x1, y1, fill=False):
    _rbox(g, x0, y0, x1, y1, fill)
    xm = (x0 + x1) / 2
    if fill:
        g.line([(xm, y0 + 0.04), (xm, y0 + (y1 - y0) * 0.35)], W_ * 0.8, g.knock)
    else:
        g.line([(xm, y0), (xm, y0 + (y1 - y0) * 0.35)], W_ * 0.8)


def _glass(g, x, broken=False):
    bowl = [(x - 0.36, -0.82), (x + 0.36, -0.82), (x + 0.34, -0.5), (x + 0.24, -0.26), (x + 0.08, -0.13), (x, -0.11),
            (x - 0.08, -0.13), (x - 0.24, -0.26), (x - 0.34, -0.5)]
    g.fill(bowl[:2] + [(x + 0.355, -0.66)] + bowl[2:] + [(x - 0.355, -0.66)])
    _sfill(g, [(x - 0.3, -0.4), (x + 0.3, -0.4), (x + 0.2, -0.2), (x, -0.1), (x - 0.2, -0.2)], t=0.3)
    g.fill([(x - 0.04, -0.15), (x + 0.04, -0.15), (x + 0.04, 0.62), (x - 0.04, 0.62)])
    _rbox(g, x - 0.3, 0.6, x + 0.3, 0.72, fill=True, r=0.05)
    if broken:
        g.line([(x - 0.02, -0.84), (x + 0.1, -0.66), (x - 0.08, -0.52), (x + 0.06, -0.36)], 0.06, g.knock)


def _leaf(g, a, b, width=0.36, rib=True):
    pts = []
    for side in (1, -1):
        rng_ = range(0, 21) if side == 1 else range(20, -1, -1)
        for i in rng_:
            t = i / 20
            x = a[0] + (b[0] - a[0]) * t
            y = a[1] + (b[1] - a[1]) * t
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
            k = math.sin(math.pi * t) ** 0.8 * width * side
            pts.append((x + nx * k, y + ny * k))
    g.fill(pts)
    if rib:
        g.line([a, (a[0] + (b[0] - a[0]) * 0.8, a[1] + (b[1] - a[1]) * 0.8)], 0.05, g.knock)


def _snow(g, r=0.8, w=W_):
    for k in range(6):
        a = math.pi / 3 * k - math.pi / 2
        ex, ey = math.cos(a) * r, math.sin(a) * r
        g.line([(0, 0), (ex, ey)], w)
        bx, by = math.cos(a) * r * 0.55, math.sin(a) * r * 0.55
        for s in (-1, 1):
            b = a + s * 0.75
            g.line([(bx, by), (bx + math.cos(b) * r * 0.3, by + math.sin(b) * r * 0.3)], w * 0.85)


def _thermo(g, x=0.0, level=0.3):
    _rbox(g, x - 0.13, -0.82, x + 0.13, 0.4, r=0.13)
    g.circ(x, 0.55, 0.24)
    g.line([(x, 0.4), (x, -0.82 + (1.22 * (1 - level)))], 0.1)
    for i, y in enumerate((-0.6, -0.42, -0.24, -0.06, 0.12)):
        g.line([(x + 0.22, y), (x + (0.38 if i % 2 == 0 else 0.31), y)], 0.05)


def _tri_arrows(g, scale=1.0, cy=0.0, w=W_ * 1.05):
    pts = [(0, -0.8 * scale + cy), (0.84 * scale, 0.58 * scale + cy), (-0.84 * scale, 0.58 * scale + cy)]
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        p0 = (a[0] + (b[0] - a[0]) * 0.14, a[1] + (b[1] - a[1]) * 0.14)
        p1 = (a[0] + (b[0] - a[0]) * 0.9, a[1] + (b[1] - a[1]) * 0.9)
        _arrow(g, p0, p1, w, 0.17 * scale + 0.03)


def _circle_arrows(g, r=0.62, w=W_ * 1.1):
    for k in range(3):
        a0 = -math.pi / 2 + math.tau * k / 3 + 0.25
        a1 = a0 + math.tau / 3 - 0.75
        g.arcl(0, 0, r, a0, a1, w)
        tip = (math.cos(a1 + 0.32) * r, math.sin(a1 + 0.32) * r)
        base = (math.cos(a1 - 0.02) * r, math.sin(a1 - 0.02) * r)
        _head(g, tip, base, 0.2)


# ---------------------------------------------------------------- the symbols
def fragile(g):
    _glass(g, 0, broken=True)


def this_way_up(g):
    for x in (-0.32, 0.32):
        _arrow(g, (x, 0.42), (x, -0.82), W_ * 1.2, 0.24)
    _rbox(g, -0.68, 0.6, 0.68, 0.74, fill=True, r=0.03)


def keep_dry(g):
    a, b, cy = 0.82, 0.62, 0.02
    top = [(-a * math.cos(t), cy - b * math.sin(t)) for t in [math.pi * i / 30 for i in range(31)]]
    sc = []
    for k in range(3, 0, -1):
        x1, x0 = -a + 2 * a * k / 3, -a + 2 * a * (k - 1) / 3
        for i in range(1, 9):
            t = i / 8
            sc.append((x1 + (x0 - x1) * t, cy - math.sin(math.pi * t) * 0.12))
    g.fill(top + sc)
    g.line([(0, cy - 0.1), (0, 0.6)], W_)
    g.arcl(-0.15, 0.6, 0.15, 0, math.pi, W_)
    for x, y in ((-0.6, -0.78), (0, -0.88), (0.6, -0.78)):
        g.circ(x, y + 0.05, 0.06)
        g.fill([(x - 0.058, y + 0.035), (x, y - 0.1), (x + 0.058, y + 0.035)])


def keep_from_heat(g):
    g.circ(0, -0.45, 0.19)
    for k in range(8):
        a = math.tau * k / 8
        g.line([(math.cos(a) * 0.29, -0.45 + math.sin(a) * 0.29), (math.cos(a) * 0.42, -0.45 + math.sin(a) * 0.42)], 0.07)
    _parcel(g, -0.6, 0.12, 0.6, 0.8)


def do_not_stack(g):
    _parcel(g, -0.5, 0.08, 0.5, 0.8, fill=True)
    _parcel(g, -0.36, -0.78, 0.36, -0.2)
    g.line([(-0.55, -0.9), (0.55, -0.08)], W_)
    g.line([(0.55, -0.9), (-0.55, -0.08)], W_)


def stack_limit(g):
    _parcel(g, -0.55, 0.12, 0.55, 0.8)
    g.text("MAX", 0, 0.52, 0.18)
    _rbox(g, -0.7, -0.08, 0.7, 0.02, fill=True, r=0.02)
    _arrow(g, (0, -0.84), (0, -0.16), W_ * 1.2, 0.2)


def gravity(g):
    g.circ(0, 0, 0.62, fill=False, w=W_)
    for a0 in (-math.pi / 2, math.pi / 2):
        g.fill([(0, 0)] + [(math.cos(a0 + math.pi / 2 * i / 12) * 0.62, math.sin(a0 + math.pi / 2 * i / 12) * 0.62) for i in range(13)])
    g.line([(-0.82, 0), (-0.66, 0)], W_)
    g.line([(0.66, 0), (0.82, 0)], W_)
    g.line([(0, -0.82), (0, -0.66)], W_)
    g.line([(0, 0.66), (0, 0.82)], W_)


def no_hooks(g):
    g.line([(0.12, -0.72), (0.12, 0.18)], W_ * 1.3)
    g.arcl(-0.12, 0.18, 0.24, 0, math.pi, W_ * 1.3)
    g.line([(-0.36, 0.18), (-0.36, 0.0)], W_ * 1.3)
    g.circ(0.12, -0.75, 0.1, fill=False, w=W_ * 0.8)
    _no(g)


def do_not_roll(g):
    _parcel(g, -0.45, -0.05, 0.45, 0.72, fill=True)
    g.arcl(0, 0.3, 0.72, -2.55, -0.85, W_)
    tip_a = -0.6
    _head(g, (math.cos(tip_a) * 0.72, 0.3 + math.sin(tip_a) * 0.72), (math.cos(-0.9) * 0.72, 0.3 + math.sin(-0.9) * 0.72), 0.17)
    _no(g)


def keep_frozen(g):
    _snow(g)


def temperature(g):
    _thermo(g, -0.15, 0.45)
    _arrow(g, (0.55, -0.1), (0.55, -0.78), W_ * 0.8, 0.14)
    _arrow(g, (0.55, 0.1), (0.55, 0.78), W_ * 0.8, 0.14)


def no_knife(g):
    blade = [(-0.78, 0.08), (-0.6, -0.08), (0.1, -0.12), (0.1, 0.12), (-0.6, 0.12)]
    g.fill(blade)
    _rbox(g, 0.12, -0.13, 0.78, 0.13, fill=True, r=0.1)
    _no(g)


def recycle(g):
    _tri_arrows(g)


def resin(g, n, abbr):
    _tri_arrows(g, 0.82, -0.12)
    g.text(str(n), 0, 0.12, 0.28)
    g.text(abbr, 0, 0.8, 0.2)


def recyclable(g):
    g.circ(0, 0, 0.84, fill=False, w=W_ * 0.8)
    _circle_arrows(g, 0.5, W_)


def compost(g):
    _leaf(g, (-0.45, 0.55), (0.55, -0.72), 0.42)
    g.line([(-0.45, 0.55), (-0.7, 0.8)], W_)


def dispose(g):
    g.fill([(-0.46, -0.38), (0.46, -0.38), (0.38, 0.8), (-0.38, 0.8)])
    _rbox(g, -0.62, -0.58, 0.62, -0.46, fill=True, r=0.04)
    _rbox(g, -0.16, -0.74, 0.16, -0.58, r=0.04, w=W_ * 0.8)
    for x in (-0.2, 0, 0.2):
        g.line([(x, -0.2), (x * 0.85, 0.62)], 0.06, g.knock)


def dishwasher(g):
    _rbox(g, -0.82, -0.72, 0.82, 0.78, r=0.1)
    g.line([(-0.82, -0.42), (0.82, -0.42)], W_ * 0.8)
    for x in (-0.4, 0, 0.4):
        g.circ(x, -0.6, 0.05)
    g.circ(-0.28, 0.2, 0.3, fill=False, w=W_ * 0.8)
    g.circ(-0.28, 0.2, 0.13, fill=False, w=W_ * 0.6)
    g.line([(0.28, -0.2), (0.58, -0.2), (0.52, 0.18), (0.43, 0.24), (0.43, 0.5), (0.55, 0.55), (0.31, 0.55), (0.43, 0.5), (0.43, 0.24), (0.34, 0.18)], 0.06, closed=True)


def microwave(g):
    _rbox(g, -0.86, -0.6, 0.86, 0.6, r=0.1)
    for y in (-0.22, 0.0, 0.22):
        g.line([(-0.6 + 0.09 * k, y + 0.07 * math.sin(k * 1.3)) for k in range(10)], 0.07, smooth=True)
    g.line([(0.42, -0.6), (0.42, 0.6)], W_ * 0.8)
    g.circ(0.64, -0.25, 0.08)
    g.circ(0.64, 0.05, 0.08)


def freezer(g):
    _snow(g)


def oven(g):
    _rbox(g, -0.82, -0.78, 0.82, 0.78, r=0.1)
    g.line([(-0.82, -0.48), (0.82, -0.48)], W_ * 0.8)
    for x in (-0.45, -0.15, 0.15, 0.45):
        g.circ(x, -0.63, 0.06)
    _rbox(g, -0.55, -0.25, 0.55, 0.55, r=0.06, w=W_ * 0.8)
    for x in (-0.25, 0, 0.25):
        g.line([(x, 0.38), (x + 0.07, 0.24), (x - 0.06, 0.1), (x + 0.04, -0.08)], 0.06, smooth=True)


def food_safe(g):
    _glass(g, -0.33)
    x = 0.4
    for dx in (-0.16, 0, 0.16):
        g.line([(x + dx, -0.82), (x + dx, -0.42)], 0.055)
    _sfill(g, [(x - 0.19, -0.46), (x + 0.19, -0.46), (x + 0.14, -0.26), (x, -0.18), (x - 0.14, -0.26)], t=0.3)
    _rbox(g, x - 0.055, -0.25, x + 0.055, 0.72, fill=True, r=0.05)


def hand_wash(g):
    g.fill([(-0.85, 0.05), (0.85, 0.05), (0.62, 0.72), (-0.62, 0.72)])
    g.line([(-0.62, 0.3), (-0.3, 0.22), (0, 0.3), (0.3, 0.22), (0.62, 0.3)], 0.06, g.knock, smooth=True)
    _sfill(g, [(0.05, -0.85), (0.5, -0.7), (0.55, -0.35), (0.25, -0.25), (-0.05, -0.45)], t=0.5)
    for k, (x0, y0) in enumerate(((-0.05, -0.45), (0.08, -0.32), (0.22, -0.26), (0.36, -0.28))):
        g.line([(x0, y0), (x0 - 0.05, -0.02 - 0.06 * abs(k - 1.5))], 0.1)


def pao(g, months):
    _rbox(g, -0.58, -0.32, 0.58, 0.78, r=0.12)
    lid = [(-0.66, -0.52), (0.5, -0.78), (0.53, -0.62), (-0.62, -0.38)]
    g.fill(lid)
    g.text(f"{months}M", 0, 0.24, 0.3 if months < 10 else 0.24)


def vegan(g):
    _leaf(g, (-0.5, 0.6), (0.55, -0.7), 0.44)
    g.line([(-0.5, 0.6), (-0.72, 0.82)], W_)


def keep_cool(g):
    _thermo(g, -0.3, 0.25)
    with _Sub(g, 0.45, -0.45, 0.38):
        _snow(g, 0.8, 0.13)


def flame(g, col=None):
    out = [(0, 0.82), (-0.42, 0.66), (-0.56, 0.25), (-0.42, -0.15), (-0.18, -0.45), (-0.12, -0.85), (0.12, -0.5),
           (0.3, -0.62), (0.4, -0.2), (0.56, 0.18), (0.44, 0.64)]
    _sfill(g, out, col, 0.45)
    _sfill(g, [(0, 0.72), (-0.2, 0.6), (-0.24, 0.32), (-0.06, 0.02), (0.06, 0.28), (0.22, 0.36), (0.2, 0.6)], g.knock, 0.45)


def hazard(g, which):
    """A red-bordered diamond with a black pictogram inside (the generic chemical warning look)."""
    d = [(0, -0.96), (0.96, 0), (0, 0.96), (-0.96, 0)]
    g.fill(d, "#FFFFFF")
    g.line(d, 0.12, col="#E30613", closed=True)
    k = "#111111"
    keep_knock = g.knock
    g.knock = "#FFFFFF"
    with _Sub(g, 0, 0, 0.5):
        if which == "flame":
            with _Sub(g, 0, -0.12, 0.85):
                flame(g, k)
            _rbox(g, -0.7, 0.72, 0.7, 0.86, fill=True, r=0.02, col=k)
        elif which == "oxidiser":
            g.circ(0, 0.52, 0.3, col=k)
            g.circ(0, 0.52, 0.13, col="#FFFFFF")
            with _Sub(g, 0, -0.32, 0.62):
                flame(g, k)
            _rbox(g, -0.7, 0.88, 0.7, 1.0, fill=True, r=0.02, col=k)
        elif which == "explosive":
            g.fill([(math.cos(math.tau * i / 24 - 1.3) * (0.62 if i % 2 == 0 else 0.3) - 0.05,
                     math.sin(math.tau * i / 24 - 1.3) * (0.62 if i % 2 == 0 else 0.3) - 0.05) for i in range(24)], k)
            for x, y, r in ((-0.58, 0.48, 0.09), (0.56, 0.44, 0.08), (-0.5, -0.56, 0.07), (0.5, -0.56, 0.07), (0.0, 0.72, 0.08)):
                g.fill([(x - r, y), (x, y - r * 1.4), (x + r, y), (x, y + r * 1.4)], k)
        elif which == "gas":
            _rbox(g, -0.82, -0.36, 0.5, 0.36, fill=True, r=0.34, col=k)
            _rbox(g, 0.48, -0.15, 0.64, 0.15, fill=True, r=0.03, col=k)
            _rbox(g, 0.6, -0.28, 0.74, 0.28, fill=True, r=0.03, col=k)
        elif which == "toxic":
            _sfill(g, [(0, -0.8), (0.48, -0.6), (0.52, -0.15), (0.3, 0.12), (0.26, 0.3), (-0.26, 0.3), (-0.3, 0.12), (-0.52, -0.15),
                       (-0.48, -0.6)], k, 0.4)
            g.circ(-0.2, -0.28, 0.15, col="#FFFFFF")
            g.circ(0.2, -0.28, 0.15, col="#FFFFFF")
            g.fill([(0, -0.08), (-0.07, 0.06), (0.07, 0.06)], "#FFFFFF")
            for s in (1, -1):
                g.line([(-0.62 * s, 0.48), (0.62 * s, 0.86)], 0.13, k)
                for x, y in ((-0.66 * s, 0.48), (0.66 * s, 0.86)):
                    g.circ(x, y - 0.06, 0.08, col=k)
                    g.circ(x, y + 0.06, 0.08, col=k)
        else:
            g.fill([(-0.12, -0.8), (0.12, -0.8), (0.07, 0.35), (-0.07, 0.35)], k)
            g.circ(0, 0.65, 0.13, col=k)
    g.knock = keep_knock


SETS = {
    "packaging": ("Packaging Symbols", [("fragile", "FRAGILE", fragile), ("up", "THIS WAY UP", this_way_up), ("dry", "KEEP DRY", keep_dry),
                                         ("heat", "KEEP AWAY FROM HEAT", keep_from_heat), ("nostack", "DO NOT STACK", do_not_stack),
                                         ("stack", "STACKING LIMIT", stack_limit), ("gravity", "CENTRE OF GRAVITY", gravity),
                                         ("hooks", "USE NO HOOKS", no_hooks), ("roll", "DO NOT ROLL", do_not_roll), ("frozen", "KEEP FROZEN", keep_frozen),
                                         ("temp", "TEMPERATURE LIMITS", temperature), ("knife", "DO NOT USE KNIFE", no_knife)],
                  ["packaging symbols", "handling marks", "fragile", "this side up", "keep dry", "shipping", "cargo", "box", "logistics", "delivery"]),
    "recycling": ("Recycling Symbols", [("loop", "RECYCLE", recycle)] +
                  [(f"r{n}", f"{n} {a}", (lambda g, n=n, a=a: resin(g, n, a))) for n, a in ((1, "PET"), (2, "HDPE"), (3, "PVC"), (4, "LDPE"), (5, "PP"), (6, "PS"), (7, "OTHER"))]
                  + [("recyclable", "RECYCLABLE", recyclable), ("compost", "COMPOSTABLE", compost), ("dispose", "DISPOSE PROPERLY", dispose)],
                  ["recycling symbols", "plastic codes", "resin codes", "recycle", "eco", "environment", "waste", "sorting", "packaging", "sustainability"]),
    "kitchen": ("Kitchenware Symbols", [("dish", "DISHWASHER SAFE", dishwasher), ("micro", "MICROWAVE SAFE", microwave), ("freeze", "FREEZER SAFE", freezer),
                                         ("oven", "OVEN SAFE", oven), ("food", "FOOD SAFE", food_safe), ("hand", "HAND WASH ONLY", hand_wash)],
                ["kitchenware symbols", "dishwasher safe", "microwave safe", "freezer safe", "oven safe", "food safe", "cookware", "tableware", "label"]),
    "cosmetics": ("Cosmetics Packaging Symbols", [("pao6", "6 MONTHS", lambda g: pao(g, 6)), ("pao12", "12 MONTHS", lambda g: pao(g, 12)),
                                                   ("pao24", "24 MONTHS", lambda g: pao(g, 24)), ("vegan", "VEGAN", vegan), ("cool", "KEEP COOL", keep_cool),
                                                   ("flame", "FLAMMABLE", flame), ("recycle", "RECYCLABLE", recyclable), ("dry", "KEEP DRY", keep_dry)],
                  ["cosmetics symbols", "period after opening", "pao", "vegan", "beauty packaging", "skincare", "label", "cosmetic"]),
    "hazard": ("Hazard Warning Symbols", [(w, lbl, (lambda g, w=w: hazard(g, w))) for w, lbl in
                                          (("flame", "FLAMMABLE"), ("oxidiser", "OXIDISING"), ("explosive", "EXPLOSIVE"), ("gas", "GAS UNDER PRESSURE"),
                                           ("toxic", "TOXIC"), ("exclamation", "WARNING"))],
               ["hazard symbols", "warning signs", "danger", "chemical", "safety", "flammable", "toxic", "explosive", "label"]),
}


def symbol_set(rng, W, H, pal):
    key = rng.choice(list(SETS))
    name, items, tags = SETS[key]
    frame = rng.choice(["plain", "square", "circle", "outline"]) if key != "hazard" else "plain"
    captions = rng.random() < 0.6
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#F5F5F2"])
    ink = rng.choice(["#111111", "#111111", "#1F3A5F", "#2E5E3A" if key in ("recycling", "kitchen") else "#111111"])
    tint = rng.choice(["#1F3A5F", "#2E7D32", "#C62828", "#111111", "#E65100"])
    doc = Doc(W, H, bg)
    n = len(items)
    m = min(W, H) * 0.07                                  # margin kept clear at the image edge
    IW, IH = W - 2 * m, H - 2 * m
    best = None
    for cols in range(2, n + 1):                          # the grid that gives the biggest tiles
        rows = math.ceil(n / cols)
        cw, ch = IW / cols, IH / rows
        T = min(cw * 0.36, ch * (0.3 if captions else 0.38))
        if best is None or T > best[0]:
            best = (T, cols, rows, cw, ch)
    T, cols, rows, cw, ch = best
    cap = T * 0.17
    from . import fonts
    for i, (_k, label, fn) in enumerate(items):
        r, c = divmod(i, cols)
        in_row = min(cols, n - r * cols)
        x0 = m + (IW - in_row * cw) / 2                   # a short last row is centred
        cx = x0 + (c + 0.5) * cw
        block = 2 * T + (cap * 2.2 if captions else 0)
        cy = m + r * ch + (ch - block) / 2 + T
        sym_col, knock = ink, bg
        if frame == "square":
            doc.add("Frames", Shape(rounded_rect(cx - T, cy - T, 2 * T, 2 * T, T * 0.24), fill=tint))
            sym_col, knock = "#FFFFFF", tint
        elif frame == "circle":
            doc.add("Frames", Shape(circle(cx, cy, T), fill=tint))
            sym_col, knock = "#FFFFFF", tint
        elif frame == "outline":
            doc.add("Frames", Shape(rounded_rect(cx - T * 0.97, cy - T * 0.97, T * 1.94, T * 1.94, T * 0.2), stroke=ink, width=T * 0.05))
        u = T * (0.64 if frame == "circle" else 0.74 if frame != "plain" else 0.92)
        g = _G(doc, cx, cy, u, sym_col, knock=knock)
        fn(g)
        if captions:
            for gl in fonts.text("montserrat_bold", label, cx, cy + T + cap * 1.4, cap, cw * 0.9, ink, keep_case=True)[0]:
                doc.add("Captions", gl)
    style_word = {"plain": "Flat", "square": "Square", "circle": "Round", "outline": "Outline"}[frame]
    sample = ", ".join(lbl.title() for _k, lbl, _f in items[:5])
    title = f"Set of {n} {name}, {sample} and More, {style_word} Vector Icons" + (" with Captions" if captions else "") + (", Isolated on White Background" if bg == "#FFFFFF" else "")
    return doc, {"kind": "icons", "style": "symbol_set", "subject": f"{name} Set", "motifs": [lbl.lower() for _k, lbl, _f in items[:8]],
                 "theme": name, "count": n,
                 "tags": tags + ["symbols", "icons", "set", "vector", "sign", "pictogram", "label", "isolated"], "colors": [ink, tint], "bg": bg,
                 "size_class": "design_elements",
                 "title_parts": (title, [f"Set of {n} {name}", f"{name} Icon Set", name], f"Set of {n} {name.lower()}: {sample.lower()} and more."),
                 "must": [tags[0], "symbols"], "generic_key": "icons"}


STYLES = {"symbol_set": "Symbol sets (packaging, recycling, kitchenware, cosmetics, hazard)"}
GENERATORS = {"symbol_set": symbol_set}
