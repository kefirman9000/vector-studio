"""A sheet of sports courts and fields seen from above, each upright in its own colours: field hockey, basketball,
soccer, water polo, rugby, table tennis, ice hockey, handball, volleyball, tennis, baseball, futsal, American
football, badminton and cricket. No text or numbers."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, polygon, circle, arc, smooth_open, shade, mix


class _C:
    """Drawing inside one court box: u across (0..1), v along the length (0..1, top to bottom)."""
    def __init__(self, doc, x, y, w, h, lw):
        self.doc, self.x, self.y, self.w, self.h, self.lw = doc, x, y, w, h, lw

    def P(self, u, v):
        return (self.x + u * self.w, self.y + v * self.h)

    def box(self, u0, v0, u1, v1, fill=None, stroke=None, k=1.0, r=0.0):
        (x0, y0), (x1, y1) = self.P(u0, v0), self.P(u1, v1)
        p = rounded_rect(x0, y0, x1 - x0, y1 - y0, r * self.w) if r else rect(x0, y0, x1 - x0, y1 - y0)
        self.doc.add("Courts", Shape(p, fill=fill, stroke=stroke, width=self.lw * k if stroke else 0))

    def line(self, u0, v0, u1, v1, col, k=1.0, dash=0):
        if not dash:
            self.doc.add("Courts", Shape(polygon([self.P(u0, v0), self.P(u1, v1)], closed=False), stroke=col, width=self.lw * k, cap="butt"))
            return
        for i in range(dash):
            if i % 2:
                continue
            a, b = i / dash, (i + 1) / dash
            self.line(u0 + (u1 - u0) * a, v0 + (v1 - v0) * a, u0 + (u1 - u0) * b, v0 + (v1 - v0) * b, col, k)

    def arc(self, u, v, r, a0, a1, col, k=1.0, fill=None, dash=0):
        """r in units of the court width; angles in radians, 0 = right, pi/2 = down."""
        cx, cy = self.P(u, v)
        R = r * self.w
        if fill:
            p = Path()
            p.M(cx, cy)
            p.L(cx + R * math.cos(a0), cy + R * math.sin(a0))
            arc(cx, cy, R, a0, a1, path=p, move=False)
            p.Z()
            self.doc.add("Courts", Shape(p, fill=fill))
        if col:
            if dash:
                for i in range(0, dash, 2):
                    self.doc.add("Courts", Shape(arc(cx, cy, R, a0 + (a1 - a0) * i / dash, a0 + (a1 - a0) * (i + 1) / dash), stroke=col, width=self.lw * k))
            else:
                self.doc.add("Courts", Shape(arc(cx, cy, R, a0, a1), stroke=col, width=self.lw * k))

    def dot(self, u, v, r, col):
        self.doc.add("Courts", Shape(circle(*self.P(u, v), r * self.w), fill=col))

    def stripes(self, u0, v0, u1, v1, c0, c1, n):
        for i in range(n):
            self.box(u0, v0 + (v1 - v0) * i / n, u1, v0 + (v1 - v0) * (i + 1) / n, fill=c0 if i % 2 == 0 else c1)


W_ = "#FFFFFF"
GRASS = ("#3FA34D", "#379445")


def field_hockey(c):
    c.stripes(0, 0, 1, 1, *GRASS, 10)
    c.box(0.06, 0.04, 0.94, 0.96, stroke=W_)
    c.line(0.06, 0.5, 0.94, 0.5, W_)
    for v in (0.27, 0.73):
        c.line(0.06, v, 0.94, v, W_)
    for v, a0 in ((0.04, 0.0), (0.96, math.pi)):
        c.arc(0.5, v, 0.36, a0, a0 + math.pi, W_)
        c.arc(0.5, v, 0.43, a0 + 0.2, a0 + math.pi - 0.2, W_, dash=14)
        c.dot(0.5, v + (0.06 if v < 0.5 else -0.06), 0.012, W_)
        c.box(0.44, v - 0.012, 0.56, v + 0.012, fill="#333333")


def basketball(c):
    c.box(0, 0, 1, 1, fill="#E8742A")
    c.box(0.06, 0.04, 0.94, 0.96, fill="#F2B880", stroke=W_)
    for v, d in ((0.04, 1), (0.96, -1)):
        c.arc(0.5, v, 0.43, 0 if d > 0 else math.pi, math.pi if d > 0 else math.tau, W_, fill="#2D6FB8")
        c.box(0.36, min(v, v + d * 0.2), 0.64, max(v, v + d * 0.2), fill="#E8742A", stroke=W_)
        c.arc(0.5, v + d * 0.2, 0.14, 0 if d > 0 else math.pi, math.pi if d > 0 else math.tau, W_)
        c.dot(0.5, v + d * 0.04, 0.025, "#E8742A")
    c.line(0.06, 0.5, 0.94, 0.5, W_)
    c.arc(0.5, 0.5, 0.15, 0, math.tau, W_, fill="#E8742A")
    c.dot(0.5, 0.5, 0.06, "#F2A65A")


def soccer(c):
    c.stripes(0, 0, 1, 1, *GRASS, 12)
    c.box(0.05, 0.03, 0.95, 0.97, stroke=W_)
    c.line(0.05, 0.5, 0.95, 0.5, W_)
    c.arc(0.5, 0.5, 0.14, 0, math.tau, W_)
    c.dot(0.5, 0.5, 0.012, W_)
    for v, d in ((0.03, 1), (0.97, -1)):
        c.box(0.22, min(v, v + d * 0.17), 0.78, max(v, v + d * 0.17), stroke=W_)
        c.box(0.36, min(v, v + d * 0.06), 0.64, max(v, v + d * 0.06), stroke=W_)
        c.dot(0.5, v + d * 0.12, 0.01, W_)
        c.arc(0.5, v + d * 0.12, 0.14, (0.65 if d > 0 else math.pi + 0.65), (math.pi - 0.65 if d > 0 else math.tau - 0.65), W_)
        c.box(0.42, min(v, v - d * 0.015), 0.58, max(v, v - d * 0.015), fill="#DDDDDD")
    for (u, v, a0) in ((0.05, 0.03, 0), (0.95, 0.03, math.pi / 2), (0.95, 0.97, math.pi), (0.05, 0.97, -math.pi / 2)):
        c.arc(u, v, 0.03, a0, a0 + math.pi / 2, W_)


def water_polo(c):
    c.box(0, 0, 1, 1, fill="#1E88E5")
    c.box(0.05, 0.03, 0.95, 0.97, fill="#3AA3F0", stroke=W_)
    for i in range(16):                                           # little ripples
        v = 0.08 + i * 0.054
        pts = [c.P(0.1 + 0.8 * k / 16, v + 0.006 * math.sin(k * 1.4 + i)) for k in range(17)]
        c.doc.add("Courts", Shape(smooth_open(pts), stroke=mix("#3AA3F0", W_, 0.35), width=c.lw * 0.5))
    for v, d in ((0.03, 1), (0.97, -1)):
        c.line(0.05, v + d * 0.07, 0.95, v + d * 0.07, "#E53935")
        c.line(0.05, v + d * 0.18, 0.95, v + d * 0.18, "#FDD835")
        c.box(0.4, min(v, v - d * 0.025), 0.6, max(v, v - d * 0.025), fill=W_)
    c.line(0.05, 0.5, 0.95, 0.5, W_, dash=12)


def rugby(c):
    c.stripes(0, 0, 1, 1, "#4CAF50", "#45A049", 10)
    c.box(0.06, 0.03, 0.94, 0.97, stroke=W_)
    for v in (0.12, 0.88):
        c.line(0.06, v, 0.94, v, W_)
    c.line(0.06, 0.5, 0.94, 0.5, W_)
    for v in (0.3, 0.7):
        c.line(0.06, v, 0.94, v, W_)
    for v in (0.42, 0.58):
        c.line(0.06, v, 0.94, v, W_, dash=15)
    for u in (0.16, 0.84):
        c.line(u, 0.12, u, 0.88, W_, 0.8, dash=31)
    for v in (0.12, 0.88):
        for u in (0.44, 0.56):
            c.dot(u, v, 0.012, "#FDD835")
        c.line(0.44, v, 0.56, v, "#FDD835", 1.4)


def table_tennis(c):
    c.box(0, 0, 1, 1, fill="#F39C12")
    c.box(0.15, 0.08, 0.85, 0.92, fill="#1E8449", stroke=W_, k=1.4)
    c.line(0.5, 0.08, 0.5, 0.92, W_, 0.8)
    c.line(0.08, 0.5, 0.92, 0.5, "#222222", 1.8)


def ice_hockey(c):
    c.box(0, 0, 1, 1, fill="#DDE6EE")
    c.box(0.05, 0.02, 0.95, 0.98, fill="#F5F9FC", stroke="#7F8C8D", r=0.22)
    red, blue = "#E53935", "#1E5AA8"
    c.line(0.05, 0.5, 0.95, 0.5, red, 1.4)
    for v in (0.35, 0.65):
        c.line(0.05, v, 0.95, v, blue, 1.6)
    for v in (0.1, 0.9):
        c.line(0.08, v, 0.92, v, red, 0.8)
        c.arc(0.5, v, 0.07, (0 if v > 0.5 else math.pi) + math.pi, (math.pi if v > 0.5 else math.tau) + math.pi, red, fill="#B3D4F5")
    c.arc(0.5, 0.5, 0.13, 0, math.tau, blue)
    c.dot(0.5, 0.5, 0.015, blue)
    for v in (0.2, 0.8):
        for u in (0.28, 0.72):
            c.arc(u, v, 0.12, 0, math.tau, red)
            c.dot(u, v, 0.015, red)
    for v in (0.4, 0.6):
        for u in (0.28, 0.72):
            c.dot(u, v, 0.012, red)


def handball(c):
    c.box(0, 0, 1, 1, fill="#2D6FB8")
    c.box(0.05, 0.03, 0.95, 0.97, fill="#FFD23F", stroke=W_)
    c.line(0.05, 0.5, 0.95, 0.5, W_)
    for v, d in ((0.03, 1), (0.97, -1)):
        a0, a1 = (0, math.pi) if d > 0 else (math.pi, math.tau)
        c.arc(0.5, v, 0.32, a0, a1, W_, fill="#2D6FB8")
        c.arc(0.5, v, 0.44, a0 + 0.12, a1 - 0.12, W_, dash=16)
        c.dot(0.5, v + d * 0.2, 0.012, W_)
        c.box(0.44, min(v, v - d * 0.018), 0.56, max(v, v - d * 0.018), fill="#DDDDDD")


def volleyball(c):
    c.box(0, 0, 1, 1, fill="#2E8B57")
    c.box(0.15, 0.08, 0.85, 0.92, fill="#F5A623", stroke=W_)
    c.line(0.02, 0.5, 0.98, 0.5, "#FDE68A", 1.4)
    for v in (0.36, 0.64):
        c.line(0.15, v, 0.85, v, W_)
        c.line(0.02, v, 0.15, v, W_, 0.7, dash=5)
        c.line(0.85, v, 0.98, v, W_, 0.7, dash=5)


def tennis(c, surf=None):
    surf, out = surf or ("#E06A2B", "#EE7A3A")
    c.box(0, 0, 1, 1, fill=out)
    c.box(0.12, 0.08, 0.88, 0.92, fill=surf, stroke=W_)
    for u in (0.21, 0.79):
        c.line(u, 0.08, u, 0.92, W_)
    for v in (0.29, 0.71):
        c.line(0.21, v, 0.79, v, W_)
    c.line(0.5, 0.29, 0.5, 0.71, W_)
    c.box(0.04, 0.5, 0.96, 0.515, fill=mix(surf, "#000000", 0.25))     # the net's shadow
    c.line(0.04, 0.5, 0.96, 0.5, "#F5F5F5", 1.5)
    for u in (0.04, 0.96):
        c.dot(u, 0.5, 0.012, "#333333")
    for v in (0.08, 0.92):
        c.line(0.5, v, 0.5, v + (0.02 if v < 0.5 else -0.02), W_)


def baseball(c):
    """Home plate at the bottom, foul lines at 45 degrees, outfield fan, infield dirt arc and diamond: all inside the box."""
    c.stripes(0, 0, 1, 1, "#43A047", "#3D8B40", 10)
    dirt, grass = "#E3C08D", "#4CAF50"
    hx, hy = c.P(0.5, 0.92)
    w = c.w
    def fan(r, col):
        p = Path()
        p.M(hx, hy)
        p.L(hx + r * math.cos(-3 * math.pi / 4), hy + r * math.sin(-3 * math.pi / 4))
        arc(hx, hy, r, -3 * math.pi / 4, -math.pi / 4, path=p, move=False)
        p.Z()
        c.doc.add("Courts", Shape(p, fill=col))
    fan(w * 0.66, "#55B85A")                                      # outfield grass, a touch lighter
    fan(w * 0.4, dirt)                                            # infield dirt
    k = w * 0.27                                                  # base path length
    d = k / math.sqrt(2)
    bases = [(hx, hy), (hx + d, hy - d), (hx, hy - 2 * d), (hx - d, hy - d)]
    ins = [(hx, hy - d * 0.35), (hx + d * 0.72, hy - d), (hx, hy - 2 * d + d * 0.35), (hx - d * 0.72, hy - d)]
    c.doc.add("Courts", Shape(polygon(ins), fill=grass))           # grass infield
    for (x, y) in (bases[0], ):
        c.doc.add("Courts", Shape(circle(x, y, w * 0.06), fill=dirt))
    c.doc.add("Courts", Shape(circle(hx, hy - d, w * 0.04), fill=dirt))   # pitcher's mound
    R = w * 0.66
    for sgn in (-1, 1):                                           # foul lines to the fence
        c.doc.add("Courts", Shape(polygon([(hx, hy), (hx + sgn * R * math.cos(math.pi / 4), hy - R * math.sin(math.pi / 4))], closed=False),
                                  stroke=W_, width=c.lw))
    c.doc.add("Courts", Shape(arc(hx, hy, R, -3 * math.pi / 4, -math.pi / 4), stroke=mix("#55B85A", "#FFFFFF", 0.3), width=c.lw * 0.8))
    for (x, y) in bases[1:]:
        c.doc.add("Courts", Shape(rect(x - w * 0.018, y - w * 0.018, w * 0.036, w * 0.036).rotate(math.pi / 4, x, y), fill=W_))
    c.doc.add("Courts", Shape(polygon([(hx - w * 0.02, hy - w * 0.015), (hx + w * 0.02, hy - w * 0.015), (hx + w * 0.02, hy + w * 0.005),
                                       (hx, hy + w * 0.02), (hx - w * 0.02, hy + w * 0.005)]), fill=W_))


def futsal(c):
    c.box(0, 0, 1, 1, fill="#1E73BE")
    c.box(0.05, 0.03, 0.95, 0.97, fill="#4FB3E8", stroke=W_)
    c.line(0.05, 0.5, 0.95, 0.5, W_)
    c.arc(0.5, 0.5, 0.15, 0, math.tau, W_)
    for v, d in ((0.03, 1), (0.97, -1)):
        a0, a1 = (0, math.pi) if d > 0 else (math.pi, math.tau)
        c.arc(0.5, v, 0.3, a0, a1, W_, fill="#2E8FD0")
        c.dot(0.5, v + d * 0.14, 0.012, W_)
        c.dot(0.5, v + d * 0.22, 0.012, W_)
        c.box(0.42, min(v, v - d * 0.018), 0.58, max(v, v - d * 0.018), fill="#DDDDDD")


def american_football(c):
    c.box(0, 0, 1, 1, fill="#2E7D32")
    c.stripes(0.05, 0.1, 0.95, 0.9, "#3FA34D", "#379445", 10)
    ez = [("#C62828", 0.02, 0.1), ("#1565C0", 0.9, 0.98)]
    for col, v0, v1 in ez:
        c.box(0.05, v0, 0.95, v1, fill=col)
        for i in range(5):                                         # diagonal hatch in the end zone, no lettering
            u = 0.1 + i * 0.18
            c.line(u, v0 + 0.01, u + 0.08, v1 - 0.01, mix(col, W_, 0.3), 0.8)
    c.box(0.05, 0.02, 0.95, 0.98, stroke=W_)
    for i in range(21):
        v = 0.1 + i * 0.04
        c.line(0.05, v, 0.95, v, W_, 1.0 if i % 2 == 0 else 0.6)
        for u in (0.36, 0.64):
            c.line(u - 0.015, v + 0.02, u + 0.015, v + 0.02, W_, 0.5)
    from . import fonts
    for i in range(1, 10):                                        # yard numbers 10..50..10, sideways along both sides
        n = (i if i <= 5 else 10 - i) * 10
        v = 0.1 + i * 0.08
        for u, rot in ((0.16, math.pi / 2), (0.84, -math.pi / 2)):
            x, y = c.P(u, v)
            for g in fonts.text("oswald", str(n), x, y, c.w * 0.05, None, W_, keep_case=True)[0]:
                g.path = g.path.rotate(rot, x, y)                 # keep the glyph (and its fill rule) so 0, 4, 8 keep their holes
                c.doc.add("Courts", g)


def badminton(c):
    c.box(0, 0, 1, 1, fill="#7E57A8")
    c.box(0.12, 0.06, 0.88, 0.94, fill="#8C8BD0", stroke=W_)
    for u in (0.19, 0.81):
        c.line(u, 0.06, u, 0.94, W_)
    for v in (0.12, 0.88, 0.4, 0.6):
        c.line(0.12, v, 0.88, v, W_)
    c.line(0.5, 0.06, 0.5, 0.4, W_)
    c.line(0.5, 0.6, 0.5, 0.94, W_)
    c.line(0.05, 0.5, 0.95, 0.5, W_, 1.4)


def cricket(c):
    c.stripes(0, 0, 1, 1, "#43A047", "#3D8B40", 10)
    c.box(0.05, 0.03, 0.95, 0.97, stroke=W_)
    c.box(0.36, 0.08, 0.64, 0.92, fill="#E6D3A3")
    for v in (0.15, 0.85):
        c.line(0.3, v, 0.7, v, W_)
        c.line(0.38, v - 0.04 if v < 0.5 else v + 0.04, 0.62, v - 0.04 if v < 0.5 else v + 0.04, W_, 0.8)
        for u in (0.47, 0.5, 0.53):
            c.dot(u, v, 0.008, "#8D5524")


COURTS = [("field hockey", field_hockey), ("basketball", basketball), ("soccer", soccer), ("water polo", water_polo), ("rugby", rugby),
          ("table tennis", table_tennis), ("ice hockey", ice_hockey), ("handball", handball), ("volleyball", volleyball), ("tennis", tennis),
          ("baseball", baseball), ("futsal", futsal), ("american football", american_football), ("badminton", badminton), ("cricket", cricket)]


def court_sheet(rng, W, H, pal):
    mode = rng.choice(["grid", "grid", "tiles"])
    if mode == "tiles":                                           # courts on their side, each on a rounded dark tile
        bg = rng.choice(["#FFFFFF", "#F2F2EE", "#E9EDF2"])
        tile = rng.choice(["#3A3F47", "#2B2F36", "#46505C"])
        cols, rows = rng.choice([(3, 3), (3, 2), (4, 3)])        # landscape tiles for sideways courts
    else:
        bg = rng.choice(["#0C1410", "#111827", "#14141A", "#F2F2EE", "#FFFFFF", "#1B2A36"])
        cols, rows = rng.choice([(5, 3), (5, 2), (6, 2), (5, 3)])
    doc = Doc(W, H, bg)
    n = cols * rows
    picks = COURTS[:] if n >= len(COURTS) else rng.sample(COURTS, n)
    if n >= len(COURTS):
        rng.shuffle(picks)
    gx, gy = W * 0.025, H * 0.04
    cw, ch = (W - (cols + 1) * gx) / cols, (H - (rows + 1) * gy) / rows
    for i, (name, fn) in enumerate(picks[:n]):
        ci, ri = i % cols, i // cols
        bx, by = gx + ci * (cw + gx), gy + ri * (ch + gy)
        if mode == "tiles":
            pad = min(cw, ch) * 0.07
            doc.add("Tiles", Shape(rounded_rect(bx, by, cw, ch, min(cw, ch) * 0.08), fill=tile))
            L = min(cw - 2 * pad, (ch - 2 * pad) * 1.5)            # the court's length runs across the tile
            w = L / 1.5
            mx, my = bx + cw / 2, by + ch / 2
            start = len(doc.layers[-1][1]) if doc.layers and doc.layers[-1][0] == "Courts" else None
            before = {id(sh) for nm, ss in doc.layers if nm == "Courts" for sh in ss}
            fn(_C(doc, mx - w / 2, my - L / 2, w, L, w * 0.012))
            for nm, ss in doc.layers:
                if nm == "Courts":
                    for sh in ss:
                        if id(sh) not in before:
                            sh.path = sh.path.rotate(math.pi / 2, mx, my)
        else:
            w = min(cw, ch / 1.5)                                  # every court upright, 2:3
            h = w * 1.5
            fn(_C(doc, bx + (cw - w) / 2, by + (ch - h) / 2, w, h, w * 0.012))
    names = [nm for nm, _ in picks[:n]]
    return doc, {"kind": "infographic", "style": "court_sheet", "subject": f"Set of {n} Sports Courts and Fields Top View",
                 "motifs": names[:8], "count": n,
                 "tags": ["sports", "court", "field", "top view", "set", "collection", "arena", "stadium", "pitch", "playground", "game",
                          "diagram"] + names[:6], "colors": [bg, "#3FA34D", "#E8742A"], "bg": bg, "size_class": "design_elements"}


STYLES = {"court_sheet": "Sheet of sports courts (10 to 15, top view)"}
GENERATORS = {"court_sheet": court_sheet}
