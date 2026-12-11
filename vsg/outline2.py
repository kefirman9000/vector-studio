"""Flat outlined illustrations, composed from separate objects that each keep to their own space, so outlines never
pile up on each other. One large hero object sits in the middle on a soft blob, with smaller objects on either side
and a ground line; or three objects stand in a row on cards. Themes: finance and tech.

Objects: monitor with a bar chart, phone with a line chart, laptop with code, clipboard report, magnifying glass
over a pie, coin stack, piggy bank, wallet, target with an arrow, trophy, rocket, light bulb, gear, cloud with an
upload arrow, calendar, potted plant, donut chart and a rising arrow."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, smooth_closed, smooth_open, arc, shade, mix, luminance
from . import fonts as _F

INKS = ["#1A1A1A", "#22223B", "#2B2D42", "#1F2937"]
SETS = [["#F2C14E", "#4A7DFF", "#E8604C", "#1F9D9A"], ["#FFB703", "#219EBC", "#FB8500", "#023047"], ["#F4A261", "#2A9D8F", "#E76F51", "#264653"],
        ["#FFD166", "#06D6A0", "#EF476F", "#118AB2"], ["#F9C74F", "#90BE6D", "#F94144", "#577590"], ["#FFC8DD", "#A2D2FF", "#CDB4DB", "#FFAFCC"],
        ["#FCBF49", "#003049", "#D62828", "#EAE2B7"], ["#8ECAE6", "#FFB703", "#FB8500", "#219EBC"]]
BLOBS = ["#FDEFE7", "#EAF2FF", "#EAF7F1", "#FFF4DA", "#F3EEFF", "#FFEFF4"]


class Pen:
    def __init__(self, doc, ink, lw):
        self.doc, self.ink, self.lw = doc, ink, lw

    def o(self, shape, fill="#FFFFFF", w=None):
        self.doc.add("Art", Shape(shape, fill=fill, stroke=self.ink, width=w or self.lw, join="round", cap="round"))

    def line(self, pts, w=None, col=None):
        self.doc.add("Art", Shape(polygon(pts, closed=False), stroke=col or self.ink, width=w or self.lw, join="round", cap="round"))

    def band(self, pts, w, col):
        """A thick coloured stroke with an outline round it."""
        self.doc.add("Art", Shape(polygon(pts, closed=False), stroke=self.ink, width=w + self.lw * 2, join="round", cap="butt"))
        self.doc.add("Art", Shape(polygon(pts, closed=False), stroke=col, width=w, join="round", cap="butt"))

    def text(self, s, x, y, h, col):
        shapes, w, _c, _d = _F.text("montserrat_bold", s, x, y, h, None, col, keep_case=True)
        for sh in shapes:
            sh.stroke, sh.width = self.ink, self.lw * 0.7
            self.doc.add("Art", sh)


# ---------------------------------------------------------------- objects; each fits the box (x, y, w, h), sitting on y + h
def monitor(p, rng, x, y, w, h, C):
    mw, mh = w, h * 0.72
    p.o(rounded_rect(x, y, mw, mh, h * 0.03), "#FFFFFF")
    p.o(rect(x + mw * 0.04, y + mh * 0.06, mw * 0.92, mh * 0.8), mix(C[1], "#FFFFFF", 0.85))
    n = rng.randint(5, 7)
    for i in range(n):
        bh = mh * 0.7 * (0.25 + 0.75 * (i + rng.uniform(0, 1.2)) / (n + 1))
        bx = x + mw * (0.1 + 0.8 * i / n)
        p.o(rect(bx, y + mh * 0.82 - bh * 0.9, mw * 0.8 / n * 0.6, bh * 0.9), C[i % 3])
    p.o(polygon([(x + mw * 0.42, y + mh), (x + mw * 0.58, y + mh), (x + mw * 0.62, y + h * 0.95), (x + mw * 0.38, y + h * 0.95)]), shade(C[3], 0.1))
    p.o(rounded_rect(x + mw * 0.28, y + h * 0.93, mw * 0.44, h * 0.07, h * 0.02), shade(C[3], 0.1))


def phone(p, rng, x, y, w, h, C):
    pw = min(w, h * 0.52)
    px = x + (w - pw) / 2
    p.o(rounded_rect(px, y, pw, h, pw * 0.14), shade(C[3], 0.05))
    sx, sy, sw, sh = px + pw * 0.08, y + h * 0.06, pw * 0.84, h * 0.86
    p.o(rounded_rect(sx, sy, sw, sh, pw * 0.08), "#FFFFFF")
    p.o(rounded_rect(sx + sw * 0.1, sy + sh * 0.08, sw * 0.5, sh * 0.06, sh * 0.03), C[0])
    pts = []
    v = 0.3
    for i in range(7):
        v = min(0.95, max(0.1, v + rng.uniform(-0.12, 0.25)))
        pts.append((sx + sw * (0.1 + 0.8 * i / 6), sy + sh * (0.62 - 0.38 * v)))
    p.o(polygon(pts + [(sx + sw * 0.9, sy + sh * 0.62), (sx + sw * 0.1, sy + sh * 0.62)]), mix(C[1], "#FFFFFF", 0.6))
    p.line(pts, p.lw * 1.6, C[2])
    for i in range(3):
        p.o(rounded_rect(sx + sw * 0.1, sy + sh * (0.7 + i * 0.09), sw * 0.8, sh * 0.06, sh * 0.03), mix(C[i % 3], "#FFFFFF", 0.4))
    p.o(circle(px + pw / 2, y + h * 0.965, pw * 0.03), "#FFFFFF")


def laptop(p, rng, x, y, w, h, C):
    lw_, lh = w * 0.8, h * 0.62
    lx = x + (w - lw_) / 2
    p.o(rounded_rect(lx, y + h * 0.18, lw_, lh, h * 0.03), shade(C[3], 0.1))
    sx, sy, sw, sh = lx + lw_ * 0.05, y + h * 0.18 + lh * 0.07, lw_ * 0.9, lh * 0.83
    p.o(rect(sx, sy, sw, sh), "#FFFFFF")
    for r in range(7):
        xx = sx + sw * 0.08 + (r % 3) * sw * 0.06
        for k in range(rng.randint(1, 3)):
            ww = sw * rng.uniform(0.1, 0.25)
            if xx + ww > sx + sw * 0.92:
                break
            p.o(rounded_rect(xx, sy + sh * (0.1 + r * 0.12), ww, sh * 0.06, sh * 0.03), C[(r + k) % 3])
            xx += ww + sw * 0.04
    p.o(polygon([(lx - w * 0.06, y + h * 0.8), (lx + lw_ + w * 0.06, y + h * 0.8), (lx + lw_ + w * 0.1, y + h * 0.88), (lx - w * 0.1, y + h * 0.88)]), "#FFFFFF")


def clipboard(p, rng, x, y, w, h, C):
    cw = min(w, h * 0.75)
    cx = x + (w - cw) / 2
    p.o(rounded_rect(cx, y + h * 0.04, cw, h * 0.96, cw * 0.06), C[0])
    p.o(rect(cx + cw * 0.08, y + h * 0.1, cw * 0.84, h * 0.86), "#FFFFFF")
    p.o(rounded_rect(cx + cw * 0.32, y, cw * 0.36, h * 0.1, h * 0.03), shade(C[3], 0.1))
    r = cw * 0.18
    px, py = cx + cw * 0.3, y + h * 0.32
    a = -math.pi / 2
    for f, c in ((0.5, C[1]), (0.3, C[2]), (0.2, C[0])):
        b = a + f * math.tau
        path = Path().M(px, py).L(px + r * math.cos(a), py + r * math.sin(a))
        arc(px, py, r, a, b, path=path, move=False)
        p.o(path.Z(), c)
        a = b
    for i in range(3):
        p.o(rounded_rect(cx + cw * 0.55, y + h * (0.22 + i * 0.07), cw * 0.3, h * 0.03, h * 0.015), mix(C[i], "#FFFFFF", 0.3))
    for i in range(4):
        bh = h * 0.05 * (i + 1)
        p.o(rect(cx + cw * (0.18 + i * 0.17), y + h * 0.88 - bh, cw * 0.1, bh), C[(i + 1) % 3])


def magnifier(p, rng, x, y, w, h, C):
    r = min(w, h) * 0.32
    gx, gy = x + w * 0.42, y + h * 0.38
    a = math.radians(45)
    hx0, hy0 = gx + r * math.cos(a), gy + r * math.sin(a)
    p.band([(hx0, hy0), (x + w * 0.92, y + h * 0.95)], r * 0.28, C[3])
    p.o(circle(gx, gy, r), C[1])
    p.o(circle(gx, gy, r * 0.76), "#FFFFFF")
    a0 = -math.pi / 2
    for f, c in ((0.45, C[2]), (0.25, C[0]), (0.3, mix(C[1], "#FFFFFF", 0.4))):
        b = a0 + f * math.tau
        path = Path().M(gx, gy).L(gx + r * 0.55 * math.cos(a0), gy + r * 0.55 * math.sin(a0))
        arc(gx, gy, r * 0.55, a0, b, path=path, move=False)
        p.o(path.Z(), c)
        a0 = b


def coins(p, rng, x, y, w, h, C):
    n = rng.randint(4, 7)
    cw = w * 0.7
    ch = h / (n + 2.2)
    cx = x + (w - cw) / 2
    for k in range(n):
        p.o(rounded_rect(cx + (k % 2) * cw * 0.04, y + h - (k + 1) * ch, cw, ch, ch * 0.3), C[0])
    r = min(w * 0.3, h * 0.2)
    _coin(p, x + w * 0.75, y + h - r, r, C)


def _coin(p, x, y, r, C, sym="$"):
    p.o(circle(x, y, r), C[0])
    p.o(circle(x, y, r * 0.76), C[0])
    p.text(sym, x, y, r * 0.75, "#FFFFFF")


def piggy(p, rng, x, y, w, h, C):
    pc = rng.choice(["#F7A8B8", "#FFC8DD", C[0]])
    bw, bh = w * 0.8, h * 0.6
    bx, by = x + w * 0.1, y + h * 0.3
    for lx in (0.22, 0.62):
        p.o(rounded_rect(bx + bw * lx, by + bh * 0.75, bw * 0.12, bh * 0.3, bw * 0.03), shade(pc, -0.1))
    p.o(ellipse(bx + bw / 2, by + bh / 2, bw / 2, bh / 2), pc)
    p.o(polygon([(bx + bw * 0.3, by + bh * 0.08), (bx + bw * 0.38, by - bh * 0.15), (bx + bw * 0.46, by + bh * 0.05)]), shade(pc, -0.1))
    p.o(rounded_rect(bx + bw * 0.93, by + bh * 0.38, bw * 0.12, bh * 0.26, bw * 0.04), shade(pc, -0.05))
    p.doc.add("Art", Shape(circle(bx + bw * 0.78, by + bh * 0.35, bw * 0.025), fill=p.ink))
    p.o(rounded_rect(bx + bw * 0.42, by + bh * 0.04, bw * 0.18, bh * 0.07, bh * 0.03), p.ink)
    _coin(p, bx + bw * 0.51, y + h * 0.12, min(w, h) * 0.12, C)


def wallet(p, rng, x, y, w, h, C):
    ww, wh = w * 0.85, h * 0.62
    wx, wy = x + (w - ww) / 2, y + h - wh
    for k, c in enumerate((C[1], C[2])):
        p.o(rounded_rect(wx + ww * (0.1 + k * 0.12), wy - wh * (0.35 - k * 0.1), ww * 0.62, wh * 0.45, wh * 0.06), c)
    p.o(rounded_rect(wx, wy, ww, wh, wh * 0.12), C[3])
    p.o(rounded_rect(wx + ww * 0.6, wy + wh * 0.32, ww * 0.42, wh * 0.36, wh * 0.1), shade(C[3], 0.2))
    p.o(circle(wx + ww * 0.75, wy + wh * 0.5, wh * 0.07), C[0])


def target(p, rng, x, y, w, h, C):
    r = min(w, h) * 0.42
    cx, cy = x + w * 0.45, y + h * 0.55
    for k, c in enumerate((C[2], "#FFFFFF", C[2], "#FFFFFF", C[2])):
        p.o(circle(cx, cy, r * (1 - k * 0.19)), c)
    ax, ay = cx + r * 1.1, cy - r * 1.0
    p.band([(ax, ay), (cx, cy)], r * 0.08, C[3])
    p.o(polygon([(ax, ay), (ax + r * 0.25, ay - r * 0.05), (ax + r * 0.18, ay - r * 0.22)]), C[0])
    p.o(polygon([(ax, ay), (ax + r * 0.05, ay - r * 0.25), (ax - r * 0.12, ay - r * 0.2)]), C[0])


def trophy(p, rng, x, y, w, h, C):
    tw = min(w, h * 0.8)
    tx = x + (w - tw) / 2
    g = C[0]
    for s in (-1, 1):
        hx = tx + tw / 2 + s * tw * 0.33
        p.o(Path().M(hx, y + h * 0.1).L(hx + s * tw * 0.12, y + h * 0.12).L(hx + s * tw * 0.1, y + h * 0.3).L(hx, y + h * 0.38), None)
    p.o(smooth_closed([(tx + tw * 0.15, y + h * 0.05), (tx + tw * 0.85, y + h * 0.05), (tx + tw * 0.78, y + h * 0.35), (tx + tw * 0.5, y + h * 0.55),
                       (tx + tw * 0.22, y + h * 0.35)], tension=0.4), g)
    p.o(rect(tx + tw * 0.45, y + h * 0.55, tw * 0.1, h * 0.18), shade(g, -0.15))
    p.o(rounded_rect(tx + tw * 0.25, y + h * 0.73, tw * 0.5, h * 0.12, h * 0.02), C[3])
    p.o(rect(tx + tw * 0.18, y + h * 0.85, tw * 0.64, h * 0.15), shade(C[3], 0.15))
    from .core import star
    p.o(star(tx + tw * 0.5, y + h * 0.24, tw * 0.12, tw * 0.05, 5), "#FFFFFF")


def rocket(p, rng, x, y, w, h, C):
    rw = min(w * 0.45, h * 0.3)
    cx = x + w / 2
    for s in (-1, 1):
        p.o(polygon([(cx + s * rw * 0.5, y + h * 0.5), (cx + s * rw * 0.95, y + h * 0.72), (cx + s * rw * 0.5, y + h * 0.7)]), C[2])
    p.o(smooth_closed([(cx, y), (cx + rw * 0.5, y + h * 0.25), (cx + rw * 0.5, y + h * 0.7), (cx - rw * 0.5, y + h * 0.7), (cx - rw * 0.5, y + h * 0.25)], tension=0.5), "#FFFFFF")
    p.o(circle(cx, y + h * 0.3, rw * 0.22), C[1])
    p.o(polygon([(cx - rw * 0.25, y + h * 0.7), (cx + rw * 0.25, y + h * 0.7), (cx, y + h * 0.95)]), C[0])


def bulb(p, rng, x, y, w, h, C):
    r = min(w, h) * 0.32
    cx, cy = x + w / 2, y + h * 0.4
    p.o(smooth_closed([(cx - r, cy), (cx - r * 0.7, cy - r * 0.75), (cx, cy - r), (cx + r * 0.7, cy - r * 0.75), (cx + r, cy), (cx + r * 0.45, cy + r * 0.85),
                       (cx - r * 0.45, cy + r * 0.85)], tension=0.6), C[0])
    for k in range(3):
        p.o(rounded_rect(cx - r * 0.4, cy + r * (0.88 + k * 0.2), r * 0.8, r * 0.18, r * 0.06), "#D1D5DB")
    p.line([(cx - r * 0.2, cy + r * 0.8), (cx - r * 0.2, cy + r * 0.2), (cx, cy), (cx + r * 0.2, cy + r * 0.2), (cx + r * 0.2, cy + r * 0.8)])
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.55
        p.line([(cx + r * 1.25 * math.cos(a), cy + r * 1.25 * math.sin(a)), (cx + r * 1.55 * math.cos(a), cy + r * 1.55 * math.sin(a))])


def gear(p, rng, x, y, w, h, C):
    r = min(w, h) * 0.38
    cx, cy = x + w / 2, y + h / 2
    n = 9
    pts = []
    for k in range(n * 4):
        a = k / (n * 4) * math.tau
        rr = r if (k % 4) in (0, 1) else r * 0.8
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    p.o(polygon(pts), C[1])
    p.o(circle(cx, cy, r * 0.35), "#FFFFFF")


def _cloud_shape(cx, cy, r):
    """A cloud as the outline of three overlapping circles on a flat base, traced as one smooth curve."""
    circles = [(-0.95, -0.25, 0.6), (0.0, -0.55, 0.85), (0.95, -0.3, 0.62)]
    pts = []
    for k in range(80):
        t = math.tau * k / 80
        dx, dy = math.cos(t), math.sin(t)
        lo, hi = 0.0, 3.0
        for _ in range(24):
            m = (lo + hi) / 2
            x, y = dx * m, -0.3 + dy * m
            ins = any((x - a) ** 2 + (y - b) ** 2 <= c * c for a, b, c in circles) or (-1.55 <= x <= 1.57 and -0.3 <= y <= 0.25)
            lo, hi = (m, hi) if ins else (lo, m)
        x, y = dx * lo, -0.3 + dy * lo
        pts.append((cx + x * r, cy + y * r))
    return polygon(pts)


def cloud(p, rng, x, y, w, h, C):
    r = min(w / 3.4, h / 1.9)
    cx, cy = x + w / 2, y + h * 0.75
    p.o(_cloud_shape(cx, cy, r), mix(C[1], "#FFFFFF", 0.5))
    p.band([(cx, cy - r * 0.1), (cx, cy - r * 0.75)], r * 0.18, C[0])
    p.o(polygon([(cx - r * 0.32, cy - r * 0.7), (cx + r * 0.32, cy - r * 0.7), (cx, cy - r * 1.1)]), C[0])


def calendar(p, rng, x, y, w, h, C):
    cw = min(w, h * 0.95)
    cx = x + (w - cw) / 2
    p.o(rounded_rect(cx, y + h * 0.1, cw, h * 0.9, cw * 0.06), "#FFFFFF")
    p.o(rounded_rect(cx, y + h * 0.1, cw, h * 0.22, cw * 0.06), C[2])
    for k in (0.28, 0.72):
        p.o(rounded_rect(cx + cw * k - cw * 0.04, y, cw * 0.08, h * 0.2, cw * 0.03), shade(C[3], 0.1))
    pick = rng.randint(0, 11)
    for i in range(12):
        gx, gy = cx + cw * (0.12 + (i % 4) * 0.2), y + h * (0.4 + (i // 4) * 0.18)
        p.o(rounded_rect(gx, gy, cw * 0.14, h * 0.12, cw * 0.02), C[0] if i == pick else mix(C[1], "#FFFFFF", 0.75))


def plant(p, rng, x, y, w, h, C):
    cx = x + w / 2
    pw = w * 0.5
    for k, (dx, hh, c) in enumerate(((-0.12, 0.7, C[3]), (0.1, 0.6, C[1]), (-0.02, 0.85, mix(C[3], C[1], 0.5)))):
        bx = cx + dx * w
        p.o(smooth_closed([(bx, y + h * 0.62), (bx - w * 0.13, y + h * (0.62 - hh * 0.35)), (bx + dx * w * 0.6, y + h * (0.62 - hh * 0.75)),
                           (bx + w * 0.13, y + h * (0.62 - hh * 0.35))], tension=0.8), c)
    p.o(polygon([(cx - pw / 2, y + h * 0.6), (cx + pw / 2, y + h * 0.6), (cx + pw * 0.38, y + h), (cx - pw * 0.38, y + h)]), C[2])
    p.o(rect(cx - pw * 0.55, y + h * 0.58, pw * 1.1, h * 0.08), shade(C[2], 0.15))


def donut(p, rng, x, y, w, h, C):
    r = min(w, h) * 0.42
    cx, cy = x + w / 2, y + h / 2
    a = -math.pi / 2
    for f, c in ((0.4, C[0]), (0.25, C[1]), (0.35, C[2])):
        b = a + f * math.tau
        path = arc(cx, cy, r, a, b)
        arc(cx, cy, r * 0.58, b, a, path=path, move=False)
        p.o(path.Z(), c)
        a = b


def arrow_up(p, rng, x, y, w, h, C):
    pts = [(x, y + h * 0.95), (x + w * 0.3, y + h * 0.55), (x + w * 0.5, y + h * 0.7), (x + w * 0.82, y + h * 0.22)]
    t = min(w, h) * 0.1
    p.band(pts, t, C[2])
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    d = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / d, (by - ay) / d
    s = t * 2.2
    p.o(polygon([(bx + ux * s * 1.2, by + uy * s * 1.2), (bx - uy * s, by + ux * s), (bx + uy * s, by - ux * s)]), C[2])


HEROES = {"finance": [monitor, phone, clipboard, piggy, wallet, target], "tech": [laptop, monitor, phone, rocket, cloud, bulb]}
SIDES = {"finance": [coins, magnifier, donut, plant, arrow_up, trophy, calendar, wallet, piggy, target],
         "tech": [gear, cloud, bulb, rocket, plant, donut, calendar, magnifier, target]}


def outline_scene(rng, W, H, pal, theme="finance"):
    bg = rng.choice(["#FFFFFF", "#FFFFFF", "#FBFAF7", "#F6F8FB"])
    doc = Doc(W, H, bg)
    s = min(W, H)
    C = rng.choice(SETS) if (rng.random() < 0.6 or len(pal.colors) < 3) else (pal.colors[:4] + rng.choice(SETS))[:4]
    p = Pen(doc, rng.choice(INKS), s * rng.uniform(0.0035, 0.005))
    layout = rng.choice(["hero", "hero", "row", "hero_stack"])
    gy = H * 0.86
    used = []
    if layout == "row":
        n = 3 if W >= H else 2
        pool = HEROES[theme] + SIDES[theme]
        picks = rng.sample(pool, n)
        cw = W * 0.8 / n
        for i, fn in enumerate(picks):
            x = W * 0.1 + i * cw
            card = mix(rng.choice(BLOBS), bg, 0.2)
            p.o(rounded_rect(x + cw * 0.06, H * 0.18, cw * 0.88, H * 0.68, s * 0.03), card)
            bw = cw * 0.6
            fn(p, rng, x + (cw - bw) / 2, H * 0.27, bw, min(bw * 1.1, H * 0.48), C)
            used.append(fn.__name__)
    else:
        blob = rng.choice(BLOBS)
        doc.add("Back", Shape(ellipse(W / 2, gy - s * 0.3, s * 0.55 * min(1.6, W / H), s * 0.36), fill=blob))
        hero = rng.choice(HEROES[theme])
        hw = min(W * 0.4, s * 0.72)
        hh = s * 0.6
        hero(p, rng, W / 2 - hw / 2, gy - hh, hw, hh, C)
        used.append(hero.__name__)
        sides = [f for f in SIDES[theme] if f is not hero]
        rng.shuffle(sides)
        slot_w = (W / 2 - hw / 2) * 0.78
        sw_ = min(slot_w, s * 0.3)
        k = 0
        for side in (-1, 1):
            cx = W / 2 + side * (hw / 2 + (W / 2 - hw / 2) / 2)
            if layout == "hero_stack":
                for j in range(2):
                    fn = sides[k]; k += 1
                    hh2 = sw_ * 0.85
                    fn(p, rng, cx - sw_ * 0.4, gy - (j + 1) * hh2 * 1.05 - (0 if j == 0 else s * 0.02), sw_ * 0.8, hh2 * 0.9, C)
                    used.append(fn.__name__)
            else:
                fn = sides[k]; k += 1
                fn(p, rng, cx - sw_ / 2, gy - sw_ * 1.05, sw_, sw_ * 1.05, C)
                used.append(fn.__name__)
        p.line([(W * 0.06, gy), (W * 0.94, gy)])
    for _ in range(rng.randint(3, 6)):                       # sparkles and dots only in clear sky above everything
        x, y = rng.uniform(0.08, 0.92) * W, rng.uniform(0.05, 0.16) * H
        r = s * rng.uniform(0.012, 0.02)
        if rng.random() < 0.6:
            for a in range(4):
                t = a * math.pi / 2
                p.line([(x + r * 0.35 * math.cos(t), y + r * 0.35 * math.sin(t)), (x + r * math.cos(t), y + r * math.sin(t))], p.lw * 0.8)
        else:
            doc.add("Art", Shape(circle(x, y, r * 0.35), fill=rng.choice(C)))
    names = [n.replace("_", " ") for n in used]
    tw = {"finance": "Finance and Business", "tech": "Technology"}[theme]
    from .finance import _info
    d = _info(f"outline_{theme}", f"{tw} Flat Outline Illustration with {names[0].title()}", names + ["flat outline", "line art"],
              (["finance", "business", "investment", "savings", "profit", "banking", "economy", "growth"] if theme == "finance" else
               ["technology", "startup", "innovation", "software", "cloud", "digital", "development", "ideas"]) + ["flat design", "illustration"],
              C[:3], bg, tech=theme == "tech")
    return doc, d


GENERATORS = {"outline_finance": lambda rng, W, H, pal: outline_scene(rng, W, H, pal, "finance"),
              "outline_tech": lambda rng, W, H, pal: outline_scene(rng, W, H, pal, "tech")}
