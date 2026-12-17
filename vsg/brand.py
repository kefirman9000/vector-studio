"""Emblems & certificates: abstract business symbol sets, monograms, heraldic crests, vintage round emblems with curved text,
certificate templates with guilloche-style borders and award seals, award rosettes with ribbons, and laurel wreaths.

All names on logos are placeholders (COMPANY, BRAND NAME, YOUR SLOGAN) so nothing imitates a real brand.
Each design is drawn into one layer in painting order."""
import math

from .core import Doc, Shape, Path, rect, rounded_rect, circle, ellipse, polygon, star, regular_polygon, smooth_open, \
    shade, mix, contrast, luminance
from .params import var
from . import lettering as L
from . import fonts as F
from .palettes import color_names

GOLD = ["#C9A227", "#D4AF37", "#B8902F", "#E0B84F"]
SILVER = "#A8AEB6"
BRONZE = "#B07040"
INKS = ["#14213D", "#1B263B", "#0B3D2E", "#3D0C11", "#222222", "#2E1A47"]
CREAMS = ["#FFFFFF", "#FBF8F1", "#F7F3E8", "#FFFDF7"]
LETTERS = "ABCDEFGHJKLMNPRSTVW"


def _cols_txt(cols, limit=2):
    names = list(dict.fromkeys(n.title() for n in color_names([c for c in cols if c], limit + 1) if n))[:limit]
    return " and ".join(names)


def _join(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


class Pen:
    def __init__(self, doc):
        self.doc = doc

    def __call__(self, path, fill=None, stroke=None, width=0, cap="round", join="round", evenodd=False):
        self.doc.add("Design", Shape(path, fill=fill, stroke=stroke, width=width, cap=cap, join=join, evenodd=evenodd))

    def add(self, sh):
        self.doc.add("Design", sh)

    def text(self, s, cx, cy, h, col, maxw=None, stroke=1.5, font=None, role=None):
        shapes, w, hh = L.text(s, cx, cy, h, maxw, col, stroke, font=font, role=role)
        texts = getattr(self.doc, "texts", None)
        if texts is None:
            texts = self.doc.texts = []
        idx = len(texts)
        last = F.last() if font is not False else None
        if last:
            key, drawn, cap = last
            texts.append({"s": drawn, "cx": cx, "cy": cy, "h": cap, "w": w, "col": col, "stroke": stroke, "font": key})
        else:
            natural = L.width(s.upper(), stroke) * h / 6.0
            cap = h * min(1.0, w / natural) if natural else h        # text squeezed to fit maxw is smaller
            texts.append({"s": s.upper(), "cx": cx, "cy": cy, "h": cap, "w": w, "col": col, "stroke": stroke})
        ids = getattr(self.doc, "text_ids", None)
        if ids is None:
            ids = self.doc.text_ids = set()
        for sh in shapes:
            ids.add(id(sh))                  # these shapes are drawn letters (left out of editable-text copies)
            self.add(sh)
        return w

    def ring(self, cx, cy, r0, r1, col):
        p = circle(cx, cy, r1)
        p.extend(circle(cx, cy, r0))
        self(p, fill=col, evenodd=True)

    def arc_text(self, s, cx, cy, r, h, col, stroke=1.5, mid=-math.pi / 2, bottom=False, max_span=None):
        """Letters placed along a circle of radius r (r = middle of the letters). Top text reads clockwise,
        bottom text reads left to right along the bottom. Each letter is spaced by its real width in the font that
        draws it, and keeps its fill rule (so the holes in B, R, A, D, O stay open)."""
        s = s.upper()
        glyphs = [L.text(c, 0, 0, h, None, col, stroke) for c in s]      # (shapes, width, cap) per letter, at 0,0
        fonted = F.last() is not None
        gap = h * 0.14 if fonted else (stroke + 0.9) * h / 6.0
        advs = [g[1] for g in glyphs]
        total = sum(advs) + gap * (len(s) - 1)
        span = total / r
        if max_span and span > max_span:                 # shrink the letters to fit the arc
            return self.arc_text(s, cx, cy, r, h * max_span / span, col, stroke, mid, bottom)
        a = mid + (span / 2 if bottom else -span / 2)
        for (shapes, adv, _), c in zip(glyphs, s):
            step = (adv + gap) / r
            ac = a + (-1 if bottom else 1) * (adv / 2) / r
            rot = ac - math.pi / 2 if bottom else ac + math.pi / 2
            px, py = cx + r * math.cos(ac), cy + r * math.sin(ac)
            for sh in shapes:
                self.add(Shape(sh.path.rotate(rot, 0, 0).translate(px, py), sh.fill, sh.stroke, sh.width, sh.cap, sh.join,
                               sh.evenodd))
            a += (-1 if bottom else 1) * step


# ------------------------------------------------------------------ shared ornaments
def _leaf(cx, cy, ln, wd, ang):
    return ellipse(cx, cy, ln / 2, wd / 2, ang)


def _laurel(pen, cx, cy, r, col, leaves=9, gap=0.55, size=1.0, berries=False):
    """Two laurel branches curving up around (cx, cy) and leaving the top open by `gap` radians each side."""
    a0, a1 = math.pi / 2 + 0.35, 3 * math.pi / 2 - gap         # left branch from bottom to top
    for side in (-1, 1):
        pts = []
        for i in range(24):
            a = a0 + (a1 - a0) * i / 23
            pts.append((cx + side * r * -math.cos(a), cy + r * math.sin(a)))
        pen(smooth_open(pts), stroke=col, width=r * 0.035 * size)
        for i in range(leaves):
            t = (i + 0.6) / leaves
            a = a0 + (a1 - a0) * t
            x, y = cx + side * r * -math.cos(a), cy + r * math.sin(a)
            tang = math.atan2(math.cos(a), side * math.sin(a))      # direction of travel along the branch
            ln = r * 0.26 * size * (1 - 0.35 * t)
            for k in (-1, 1):
                ang = tang + k * 0.55 * side * -1
                off = ln * 0.45
                pen(_leaf(x + off * math.cos(ang), y + off * math.sin(ang), ln, ln * 0.42, ang), fill=col)
            if berries and i % 3 == 1:
                pen(circle(x + side * r * 0.08, y, r * 0.025), fill=col)
        tip_a = a1 + 0.05
        tx, ty = cx + side * r * -math.cos(tip_a), cy + r * math.sin(tip_a)
        tang = math.atan2(math.cos(a1), side * math.sin(a1))
        ln = r * 0.17 * size
        pen(_leaf(tx + ln * 0.4 * math.cos(tang), ty + ln * 0.4 * math.sin(tang), ln, ln * 0.42, tang), fill=col)


def _ribbon(pen, cx, cy, w, h, col, dark, text=None, text_col="#FFFFFF", curve=0.0, stroke=1.5):
    """A banner with folded tails. curve > 0 bends it up into a smile."""
    tail = h * 1.1
    for side in (-1, 1):                                   # tails behind
        x0 = cx + side * (w / 2 - h * 0.35)
        x1 = cx + side * (w / 2 + tail)
        yb = cy + h * 0.35 + curve * 0.6
        pen(polygon([(x0, yb - h / 2), (x1, yb - h / 2), (x1 - side * h * 0.4, yb), (x1, yb + h / 2), (x0, yb + h / 2)]), fill=dark)
        pen(polygon([(cx + side * w / 2, cy + h / 2 + curve), (x0, yb + h / 2), (cx + side * w / 2, yb + h / 2)]), fill=shade(dark, -0.3))
    p = Path()
    n = 16
    top = [(cx - w / 2 + w * i / n, cy - h / 2 + curve * (2 * i / n - 1) ** 2) for i in range(n + 1)]
    bot = [(x, y + h) for x, y in reversed(top)]
    p.M(*top[0])
    for q in top[1:] + bot:
        p.L(*q)
    p.Z()
    pen(p, fill=col)
    if text:
        pen.text(text, cx, cy + curve * 0.35, h * 0.46, text_col, w * 0.82, stroke)


def _crown(pen, cx, cy, w, col, dark):
    h = w * 0.62
    pts = [(cx - w / 2, cy + h / 2), (cx - w / 2, cy - h * 0.15), (cx - w * 0.28, cy + h * 0.1), (cx, cy - h / 2),
           (cx + w * 0.28, cy + h * 0.1), (cx + w / 2, cy - h * 0.15), (cx + w / 2, cy + h / 2)]
    pen(polygon(pts), fill=col)
    pen(rect(cx - w / 2, cy + h * 0.3, w, h * 0.2), fill=dark)
    for x, y in ((cx - w / 2, cy - h * 0.15), (cx, cy - h / 2), (cx + w / 2, cy - h * 0.15)):
        pen(circle(x, y - w * 0.06, w * 0.075), fill=col)
    for k in (-1, 0, 1):
        pen(circle(cx + k * w * 0.27, cy + h * 0.4, w * 0.045), fill=col)


def _shield_path(cx, cy, w, h, kind="classic"):
    x0, x1, y0 = cx - w / 2, cx + w / 2, cy - h / 2
    p = Path()
    if kind == "classic":
        p.M(x0, y0)
        p.L(x1, y0)
        p.L(x1, y0 + h * 0.45)
        p.C(x1, y0 + h * 0.78, cx + w * 0.2, y0 + h * 0.9, cx, y0 + h)
        p.C(cx - w * 0.2, y0 + h * 0.9, x0, y0 + h * 0.78, x0, y0 + h * 0.45)
    elif kind == "heater":
        p.M(x0, y0)
        p.C(cx - w * 0.2, y0 + h * 0.06, cx + w * 0.2, y0 + h * 0.06, x1, y0)
        p.L(x1, y0 + h * 0.4)
        p.C(x1, y0 + h * 0.72, cx + w * 0.25, y0 + h * 0.88, cx, y0 + h)
        p.C(cx - w * 0.25, y0 + h * 0.88, x0, y0 + h * 0.72, x0, y0 + h * 0.4)
    else:                                                   # french: flat with a point at the bottom
        p.M(x0, y0)
        p.L(x1, y0)
        p.L(x1, y0 + h * 0.75)
        p.C(x1, y0 + h * 0.9, cx + w * 0.15, y0 + h * 0.9, cx, y0 + h)
        p.C(cx - w * 0.15, y0 + h * 0.9, x0, y0 + h * 0.9, x0, y0 + h * 0.75)
    p.Z()
    return p


def _flatten(path, n=20):
    """Points along a path (lines and curves split into n steps)."""
    pts, cur = [], (0.0, 0.0)
    for c in path.cmds:
        if c[0] == "M":
            cur = (c[1], c[2]); pts.append(cur)
        elif c[0] == "L":
            for i in range(1, n + 1):
                t = i / n
                pts.append((cur[0] + (c[1] - cur[0]) * t, cur[1] + (c[2] - cur[1]) * t))
            cur = (c[1], c[2])
        elif c[0] == "C":
            x0, y0 = cur
            for i in range(1, n + 1):
                t = i / n
                a, b, cc, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
                pts.append((a * x0 + b * c[1] + cc * c[3] + d * c[5], a * y0 + b * c[2] + cc * c[4] + d * c[6]))
            cur = (c[5], c[6])
    return pts


def _quarter(shield, cx, ymid, right, lower):
    """The part of a shield outline in one quarter (split at x = cx and y = ymid), as a polygon.
    Shield quarters are convex enough to order their outline points by angle around the middle."""
    pts = _flatten(shield, 30)
    side = [(x, y) for x, y in pts if ((x >= cx) if right else (x <= cx))]
    half = [(x, y) for x, y in pts if ((y >= ymid) if lower else (y <= ymid))]
    if not side or not half:
        return None
    xh = min(side, key=lambda q: abs(q[1] - ymid))[0]
    yv = min(half, key=lambda q: abs(q[0] - cx))[1]
    sel = [(x, y) for x, y in side if ((y >= ymid) if lower else (y <= ymid))] + [(cx, ymid), (xh, ymid), (cx, yv)]
    mx = sum(x for x, _ in sel) / len(sel)
    my = sum(y for _, y in sel) / len(sel)
    sel.sort(key=lambda q: math.atan2(q[1] - my, q[0] - mx))
    return polygon(sel)


def _rosette(pen, cx, cy, r, col, dark, light, text_lines, ribbons=True, points=24, ink=None):
    if ribbons:
        for side in (-1, 1):
            bx = cx + side * r * 0.42
            tw = r * 0.42
            top = cy + r * 0.3
            bot = cy + r * 1.95
            ang = side * 0.38
            pts = [(-tw / 2, 0), (tw / 2, 0), (tw / 2, bot - top), (0, bot - top - tw * 0.5), (-tw / 2, bot - top)]
            ca, sa = math.cos(ang), math.sin(ang)
            pen(polygon([(bx - side * r * 0.2 + x * ca - y * sa, top + x * sa + y * ca) for x, y in pts]), fill=dark if side < 0 else shade(dark, -0.15))
    pen(star(cx, cy, r, r * 0.9, points), fill=col)
    pen(circle(cx, cy, r * 0.8), fill=dark)
    pen(circle(cx, cy, r * 0.74), fill=col)
    pen(circle(cx, cy, r * 0.66), stroke=light, width=r * 0.02)
    ink = ink or (dark if contrast(dark, col) > 2.4 else "#FFFFFF")
    lines = [t for t in text_lines if t]
    if len(lines) == 1:
        pen.text(lines[0], cx, cy, r * 0.32, ink, r * 1.05, 1.9)
    elif lines:
        pen.text(lines[0], cx, cy - r * 0.2, r * 0.3, ink, r * 1.05, 1.9)
        pen.text(lines[1], cx, cy + r * 0.24, r * 0.17, ink, r * 1.0, 1.7)
    if len(lines) == 1:
        for side in (-1, 0, 1):
            pen(star(cx + side * r * 0.22, cy + r * 0.4 - (r * 0.04 if side == 0 else 0), r * 0.06, r * 0.025, 5), fill=ink)


# ------------------------------------------------------------------ logo marks
def _mk_rings(pen, cx, cy, r, c, rng):
    for k in range(3):
        a = -math.pi / 2 + k * 2 * math.pi / 3
        pen(circle(cx + r * 0.32 * math.cos(a), cy + r * 0.32 * math.sin(a), r * 0.55), stroke=c[k % len(c)], width=r * 0.1)
    return "interlocking rings", "rings"


def _mk_cube(pen, cx, cy, r, c, rng):
    pts = [(cx + r * math.cos(-math.pi / 2 + k * math.pi / 3), cy + r * math.sin(-math.pi / 2 + k * math.pi / 3)) for k in range(6)]
    o = (cx, cy)
    pen(polygon([pts[0], pts[1], o, pts[5]]), fill=c[0])
    pen(polygon([pts[1], pts[2], pts[3], o]), fill=shade(c[0], -0.25))
    pen(polygon([pts[3], pts[4], pts[5], o]), fill=c[1] if len(c) > 1 else shade(c[0], 0.3))
    return "hexagon cube", "cube"


def _mk_leaf(pen, cx, cy, r, c, rng):
    for k, col in zip((-1, 1), (c[0], c[1 % len(c)])):
        p = Path()
        p.M(cx, cy + r)
        p.C(cx + k * r * 1.1, cy + r * 0.2, cx + k * r * 0.7, cy - r * 0.8, cx + k * r * 0.05, cy - r)
        p.C(cx + k * r * 0.35, cy - r * 0.2, cx + k * r * 0.25, cy + r * 0.4, cx, cy + r)
        p.Z()
        pen(p, fill=col)
    return "leaf", "leaf"


def _mk_mountain(pen, cx, cy, r, c, rng):
    pen(circle(cx + r * 0.38, cy - r * 0.45, r * 0.24), fill=c[1 % len(c)])
    pen(polygon([(cx - r, cy + r * 0.6), (cx - r * 0.15, cy - r * 0.55), (cx + r * 0.7, cy + r * 0.6)]), fill=c[0])
    pen(polygon([(cx - r * 0.1, cy + r * 0.6), (cx + r * 0.4, cy - r * 0.1), (cx + r, cy + r * 0.6)]), fill=shade(c[0], -0.25))
    pen(polygon([(cx - r * 0.15, cy - r * 0.55), (cx - r * 0.38, cy - r * 0.24), (cx - r * 0.22, cy - r * 0.28),
                 (cx - r * 0.12, cy - r * 0.18), (cx + r * 0.05, cy - r * 0.3)]), fill="#FFFFFF")
    return "mountain peaks", "mountain"


def _mk_growth(pen, cx, cy, r, c, rng):
    for k in range(3):
        h = r * (0.55 + 0.42 * k)
        pen(rounded_rect(cx - r * 0.85 + k * r * 0.6, cy + r * 0.75 - h, r * 0.42, h, r * 0.06), fill=c[k % len(c)])
    pts = [(cx - r * 0.95, cy + r * 0.05), (cx - r * 0.2, cy - r * 0.45), (cx + r * 0.15, cy - r * 0.15), (cx + r * 0.85, cy - r * 0.8)]
    pen(smooth_open(pts, tension=0.3), stroke=c[-1], width=r * 0.09)
    pen(polygon([(cx + r * 1.0, cy - r * 0.95), (cx + r * 0.6, cy - r * 0.88), (cx + r * 0.93, cy - r * 0.55)]), fill=c[-1])
    return "growth chart", "growth"


def _mk_petals(pen, cx, cy, r, c, rng):
    n = rng.choice([5, 6, 8])
    for k in range(n):
        a = k * 2 * math.pi / n
        pen(ellipse(cx + r * 0.45 * math.cos(a), cy + r * 0.45 * math.sin(a), r * 0.5, r * 0.22, a), fill=c[k % len(c)])
    pen(circle(cx, cy, r * 0.16), fill="#FFFFFF")
    return "abstract flower", "flower"


def _mk_waves(pen, cx, cy, r, c, rng):
    pen(circle(cx, cy, r), fill=c[0])
    for k in range(3):
        y = cy - r * 0.25 + k * r * 0.32
        half = math.sqrt(max(0.0, r * r - (y - cy) ** 2)) * 0.78
        pts = [(cx - half + 2 * half * i / 12, y + r * 0.09 * math.sin(i / 12 * 2 * math.pi * 1.5)) for i in range(13)]
        pen(smooth_open(pts), stroke="#FFFFFF", width=r * 0.09)
    return "ocean waves", "wave"


def _mk_infinity(pen, cx, cy, r, c, rng):
    pts = []
    for i in range(80):
        t = i / 80 * 2 * math.pi
        d = 1 + math.sin(t) ** 2
        pts.append((cx + r * math.cos(t) / d, cy + r * 0.9 * math.sin(t) * math.cos(t) / d))
    p = smooth_open(pts + pts[:2])
    pen(p, stroke=c[0], width=r * 0.16)
    return "infinity loop", "infinity"


def _mk_pin(pen, cx, cy, r, c, rng):
    p = Path()
    p.M(cx, cy + r)
    p.C(cx - r * 0.25, cy + r * 0.55, cx - r * 0.75, cy + r * 0.1, cx - r * 0.75, cy - r * 0.3)
    p.C(cx - r * 0.75, cy - r * 0.78, cx - r * 0.38, cy - r * 1.05, cx, cy - r * 1.05)
    p.C(cx + r * 0.38, cy - r * 1.05, cx + r * 0.75, cy - r * 0.78, cx + r * 0.75, cy - r * 0.3)
    p.C(cx + r * 0.75, cy + r * 0.1, cx + r * 0.25, cy + r * 0.55, cx, cy + r)
    p.Z()
    p.extend(circle(cx, cy - r * 0.32, r * 0.28))
    pen(p, fill=c[0], evenodd=True)
    return "location pin", "location"


def _mk_burst(pen, cx, cy, r, c, rng):
    n = rng.choice([8, 12, 16])
    for k in range(n):
        a = k * 2 * math.pi / n
        col = c[k % len(c)]
        pen(polygon([(cx + r * 0.25 * math.cos(a - 0.2), cy + r * 0.25 * math.sin(a - 0.2)), (cx + r * math.cos(a), cy + r * math.sin(a)),
                     (cx + r * 0.25 * math.cos(a + 0.2), cy + r * 0.25 * math.sin(a + 0.2))]), fill=col)
    pen(circle(cx, cy, r * 0.2), fill=c[0])
    return "starburst", "star"


def _mk_letter(pen, cx, cy, r, c, rng):
    ch = rng.choice(LETTERS)
    pen(rounded_rect(cx - r, cy - r, 2 * r, 2 * r, r * 0.35), fill=c[0])
    pen.text(ch, cx, cy, r * 1.0, "#FFFFFF", r * 1.4, 2.4)
    return f"letter {ch}", "letter"


def _mk_diamonds(pen, cx, cy, r, c, rng):
    for k, (dx, dy) in enumerate(((0, -0.5), (0.5, 0), (0, 0.5), (-0.5, 0))):
        s = r * 0.46
        x, y = cx + dx * r, cy + dy * r
        pen(polygon([(x, y - s), (x + s, y), (x, y + s), (x - s, y)]), fill=c[k % len(c)])
    return "geometric diamonds", "geometric"


def _mk_spiral(pen, cx, cy, r, c, rng):
    n = 26
    for i in range(n):
        t = i / n
        a = t * 4.2 * math.pi
        rr = r * (0.12 + 0.85 * t)
        pen(circle(cx + rr * math.cos(a), cy + rr * math.sin(a), r * (0.03 + 0.09 * t)), fill=c[i % len(c)])
    return "dot spiral", "spiral"


MARKS = [_mk_rings, _mk_cube, _mk_leaf, _mk_mountain, _mk_growth, _mk_petals, _mk_waves, _mk_infinity, _mk_pin,
         _mk_burst, _mk_letter, _mk_diamonds, _mk_spiral]
LOGO_PALS = [["#2A9D8F", "#E9C46A", "#264653"], ["#3A86FF", "#8338EC", "#FF006E"], ["#06D6A0", "#118AB2", "#073B4C"],
             ["#F94144", "#F9C74F", "#277DA1"], ["#6A4C93", "#1982C4", "#8AC926"], ["#E76F51", "#F4A261", "#2A9D8F"],
             ["#0077B6", "#00B4D8", "#023E8A"], ["#D62828", "#F77F00", "#003049"], ["#2B9348", "#80B918", "#007F5F"],
             ["#7209B7", "#F72585", "#3A0CA3"], ["#FF5A5F", "#FFB400", "#007A87"], ["#5F0F40", "#9A031E", "#FB8B24"],
             ["#355070", "#E56B6F", "#EAAC8B"], ["#1D3557", "#E63946", "#457B9D"], ["#14213D", "#FCA311", "#E5E5E5"],
             ["#6D597A", "#B56576", "#E56B6F"], ["#0B132B", "#5BC0BE", "#3A506B"], ["#BC6C25", "#DDA15E", "#283618"]]
NAMES = ["COMPANY", "COMPANY NAME", "YOUR COMPANY", "BUSINESS", "STUDIO", "AGENCY"]
SLOGANS = ["YOUR SLOGAN", "SLOGAN HERE", "TAGLINE HERE", "YOUR TAGLINE"]


def logo_marks(rng, W, H, pal):
    dark = rng.random() < 0.25
    bg = rng.choice(["#111827", "#0F172A"]) if dark else rng.choice(CREAMS[:2] + ["#F3F4F6"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    n = 6 if W != H else rng.choice([4, 9])
    cols = 3 if n in (6, 9) and W >= H else (2 if n in (4, 6) else 3)
    rows = math.ceil(n / cols)
    m = min(W, H) * 0.05
    gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
    marks = rng.sample(MARKS, n)
    ink = "#F3F4F6" if dark else "#1F2937"
    used = []
    names = []
    for i, mk in enumerate(marks):
        c0, r0 = i % cols, i // cols
        cx = m + gw * (c0 + 0.5)
        cy = m + gh * (r0 + 0.5)
        r = min(gw, gh) * 0.22
        colset = rng.choice(LOGO_PALS)[:]
        rng.shuffle(colset)
        if dark:
            colset = [shade(x, 0.15) for x in colset]
        name, word = mk(pen, cx, cy - gh * 0.1, r, colset, rng)
        used.append(name)
        names.append(word)
        nm = rng.choice(NAMES)
        pen.text(nm, cx, cy + gh * 0.2, gh * 0.065, ink, gw * 0.7, 1.9)
        pen.text(rng.choice(SLOGANS), cx, cy + gh * 0.31, gh * 0.032, mix(ink, bg, 0.4), gw * 0.5, 1.3)
    full = (f"Abstract Business Symbols Set, {n} Modern Geometric Emblems with {_join([u.title() for u in used[:3]])}, "
            f"Flat Vector Icons with Company Name Placeholder for Corporate Identity and Startups")
    shorts = [f"Set of {n} Modern Abstract Business Symbols", "Abstract Business Symbols Set", "Business Symbols Set"]
    desc = f"Set of {n} modern abstract business symbols: {_join(used)}, each with a placeholder company name and slogan."
    return doc, {"kind": "ornament", "style": "logo_marks", "subject": "Business Symbols", "motifs": used,
                 "tags": ["symbol", "emblem", "abstract", "geometric", "corporate", "company", "business", "icon", "identity",
                          "startup", "sign", "modern"] + names, "colors": [bg] + sum([p for p in LOGO_PALS[:2]], []), "bg": bg,
                 "size_class": "design_elements", "title_parts": (full, shorts, desc), "must": ["business symbol", "emblem", "corporate identity"],
                 "generic_key": "logo"}


# ------------------------------------------------------------------ monograms
def _frame(pen, kind, cx, cy, r, col, lw, bg):
    if kind == "circle":
        pen(circle(cx, cy, r), stroke=col, width=lw)
        pen(circle(cx, cy, r * 0.9), stroke=col, width=lw * 0.5)
    elif kind == "hexagon":
        pen(regular_polygon(cx, cy, r, 6, -math.pi / 2), stroke=col, width=lw, join="miter")
        pen(regular_polygon(cx, cy, r * 0.88, 6, -math.pi / 2), stroke=col, width=lw * 0.5, join="miter")
    elif kind == "diamond":
        pen(regular_polygon(cx, cy, r, 4, -math.pi / 2), stroke=col, width=lw, join="miter")
        pen(regular_polygon(cx, cy, r * 0.86, 4, -math.pi / 2), stroke=col, width=lw * 0.5, join="miter")
    elif kind == "octagon":
        pen(regular_polygon(cx, cy, r, 8, -math.pi / 8), stroke=col, width=lw, join="miter")
        pen(circle(cx, cy, r * 0.84), stroke=col, width=lw * 0.5)
    elif kind == "laurel":
        _laurel(pen, cx, cy + r * 0.05, r * 0.95, col, leaves=8, gap=0.6)
    else:                                                    # dotted circle with ticks
        for k in range(48):
            a = k * 2 * math.pi / 48
            pen(circle(cx + r * math.cos(a), cy + r * math.sin(a), lw * (0.9 if k % 4 else 1.5)), fill=col)
        pen(circle(cx, cy, r * 0.88), stroke=col, width=lw * 0.6)


def monogram(rng, W, H, pal):
    dark = rng.random() < 0.55
    bg = rng.choice(INKS) if dark else rng.choice(CREAMS)
    col = rng.choice(GOLD) if dark or rng.random() < 0.5 else rng.choice(INKS)
    if not dark and contrast(col, bg) < 2.4:
        col = shade(col, -0.25)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    as_set = rng.random() < 0.5
    kinds = ["circle", "hexagon", "diamond", "octagon", "laurel", "dots"]
    if as_set:
        n = 6 if W != H else 9
        cols = 3 if (W >= H or n == 9) else 2
        rows = math.ceil(n / cols)
        m = min(W, H) * 0.06
        gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
        kind = rng.choice(kinds)
        letters = rng.sample(LETTERS, n)
        for i, ch in enumerate(letters):
            cx, cy = m + gw * (i % cols + 0.5), m + gh * (i // cols + 0.5)
            r = min(gw, gh) * 0.4
            _frame(pen, kind, cx, cy, r, col, r * 0.04, bg)
            pen.text(ch, cx, cy, r * 0.75, col, r * 1.1, 1.6)
        kw = {"circle": "Double Circle", "hexagon": "Hexagon", "diamond": "Diamond", "octagon": "Octagon",
              "laurel": "Laurel Wreath", "dots": "Dotted Circle"}[kind]
        full = (f"Monogram Letters Set in {kw} Frames, {_cols_txt([col, bg])} Elegant Initial Emblems, "
                f"Luxury Vector Alphabet for Wedding Invitations, Boutique and Stationery")
        shorts = [f"Monogram Letters Set in {kw} Frames", "Monogram Letters Set", "Monogram Set"]
        desc = f"Set of {n} elegant monogram initials ({', '.join(letters)}) in {kw.lower()} frames, {_cols_txt([col, bg]).lower()}."
        subj, tags = "Monogram Letters Set", letters
    else:
        a, b = rng.sample(LETTERS, 2)
        kind = rng.choice(kinds)
        cx, cy = W / 2, H / 2
        r = min(W, H) * 0.32
        _frame(pen, kind, cx, cy, r, col, r * 0.03, bg)
        pen.text(a + b, cx, cy - r * 0.05, r * 0.62, col, r * 1.2, 1.5)
        pen(rect(cx - r * 0.45, cy + r * 0.38, r * 0.9, r * 0.012 + 1), fill=col)
        yr = rng.randint(1985, 2024)
        pen.text(f"EST {yr}", cx, cy + r * 0.55, r * 0.09, col, r, 1.4)
        if rng.random() < 0.6:
            pen.text(rng.choice(["LUXURY", "BOUTIQUE", "PREMIUM", "ATELIER", "COLLECTION"]), cx, cy - r * 0.58, r * 0.09, col, r, 1.4)
        kw = {"circle": "Circle", "hexagon": "Hexagon", "diamond": "Diamond", "octagon": "Octagon", "laurel": "Laurel Wreath",
              "dots": "Dotted Circle"}[kind]
        full = (f"Elegant Monogram Emblem with Initials {a} and {b} in {kw} Frame, {_cols_txt([col, bg])} Luxury Badge, "
                f"Vector Design for Wedding Invitations, Fashion Boutique and Stationery")
        shorts = [f"Elegant Monogram Emblem with Initials {a} and {b}", f"Monogram Emblem in {kw} Frame", "Monogram Emblem"]
        desc = f"Elegant {a}{b} monogram with initials in a {kw.lower()} frame, {_cols_txt([col, bg]).lower()}, with an established year."
        subj, tags = f"{a}{b} Monogram", [a + b]
    return doc, {"kind": "ornament", "style": "monogram", "subject": subj, "motifs": ["monogram", "initials", kw.lower() + " frame"],
                 "tags": ["monogram", "initials", "letters", "stationery", "luxury", "elegant", "wedding", "boutique", "emblem", "alphabet"] + [t.lower() for t in tags],
                 "colors": [bg, col], "bg": bg, "size_class": "design_elements", "title_parts": (full, shorts, desc),
                 "must": ["monogram", "initials", "emblem"], "generic_key": "logo"}


# ------------------------------------------------------------------ heraldic crest
def crest(rng, W, H, pal):
    dark = rng.random() < 0.5
    bg = rng.choice(INKS) if dark else rng.choice(CREAMS)
    gold = rng.choice(GOLD)
    field = rng.choice(["#14213D", "#7B1E2B", "#0B3D2E", "#2E1A47", "#1B4965"])
    if dark and field == bg:
        field = "#7B1E2B"
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    cx, cy = W / 2, H / 2 + s * 0.02
    sw, sh = s * 0.36, s * 0.44
    _laurel(pen, cx, cy + s * 0.02, s * 0.33, gold, leaves=10, gap=0.75, berries=True)
    kind = rng.choice(["classic", "heater", "french"])
    pen(_shield_path(cx, cy, sw * 1.08, sh * 1.06, kind), fill=gold)
    pen(_shield_path(cx, cy, sw, sh, kind), fill=field)
    div = rng.choice(["chevron", "quarters", "pale", "plain"])
    light = mix(field, "#FFFFFF", 0.18)
    if div == "quarters":
        sp = _shield_path(cx, cy, sw, sh, kind)
        for right, lower in ((False, False), (True, True)):
            q = _quarter(sp, cx, cy - sh * 0.05, right, lower)
            if q:
                pen(q, fill=light)
    elif div == "pale":
        pen(rect(cx - sw * 0.12, cy - sh / 2, sw * 0.24, sh * 0.96), fill=light)
    elif div == "chevron":
        pen(polygon([(cx - sw / 2, cy + sh * 0.22), (cx, cy - sh * 0.02), (cx + sw / 2, cy + sh * 0.22), (cx + sw / 2, cy + sh * 0.36),
                     (cx, cy + sh * 0.12), (cx - sw / 2, cy + sh * 0.36)]), fill=gold)
    charge = rng.choice(["letter", "star", "stars", "crown"])
    if div == "chevron":
        charge = rng.choice(["star", "stars", "crown"])
    if charge == "letter":
        ch = rng.choice(LETTERS)
        pen(circle(cx, cy - sh * 0.05, sw * 0.24), fill=gold)
        pen.text(ch, cx, cy - sh * 0.05, sw * 0.24, field, sw * 0.4, 2.2)
        word = f"Letter {ch}"
    elif charge == "star":
        pen(star(cx, cy - sh * (0.24 if div == "chevron" else 0.05), sw * (0.17 if div == "chevron" else 0.26),
                 sw * (0.07 if div == "chevron" else 0.11), 5), fill=gold)
        word = "Star"
    elif charge == "stars":
        for dx, dy in (((-0.22, -0.25), (0.22, -0.25), (0, -0.25)) if div == "chevron" else ((-0.22, -0.25), (0.22, -0.25), (0, 0.18))):
            pen(star(cx + sw * dx, cy + sh * dy, sw * 0.11, sw * 0.045, 5), fill=gold)
        word = "Three Stars"
    else:
        _crown(pen, cx, cy - sh * (0.24 if div == "chevron" else 0.06), sw * (0.3 if div == "chevron" else 0.42), gold, shade(gold, -0.3))
        word = "Crown"
    _crown(pen, cx, cy - sh / 2 - s * 0.075, s * 0.16, gold, shade(gold, -0.3))
    txt = rng.choice(["ESTABLISHED", "ROYAL", "PREMIUM", "HERITAGE", f"EST {rng.randint(1890, 2010)}", "ACADEMY", "SINCE 1920"])
    rib = rng.choice(["#7B1E2B", "#14213D", gold, "#0B3D2E"])
    if rib == field:
        rib = gold
    _ribbon(pen, cx, cy + sh * 0.5 + s * 0.03, s * 0.46, s * 0.075, rib, shade(rib, -0.3), txt,
            "#FFFFFF" if luminance(rib) < 0.5 else "#1F1F1F", curve=-s * 0.02, stroke=1.7)
    cn = _cols_txt([field, gold])
    full = (f"Heraldic Crest with Shield, Crown and Laurel Wreath, {cn} Coat of Arms Emblem with {word} and Ribbon Banner, "
            f"Vintage Vector Insignia for Academy, Club and Heritage Designs")
    shorts = [f"Heraldic Crest with Shield, Crown and Laurel Wreath", "Heraldic Crest Emblem", "Coat of Arms"]
    desc = f"Heraldic coat of arms in {cn.lower()}: shield with {word.lower()}, crown on top, laurel wreath and a ribbon reading {txt}."
    return doc, {"kind": "ornament", "style": "crest", "subject": "Heraldic Crest", "motifs": ["shield", "crown", "laurel wreath", "ribbon banner"],
                 "tags": ["crest", "coat of arms", "heraldry", "heraldic", "shield", "crown", "laurel", "royal", "emblem", "vintage",
                          "academy", "university", "club", "insignia"], "colors": [bg, field, gold, rib], "bg": bg,
                 "size_class": "design_elements", "title_parts": (full, shorts, desc), "must": ["crest", "coat of arms", "shield"],
                 "generic_key": "logo"}


# ------------------------------------------------------------------ vintage round emblems
def _icon(pen, kind, cx, cy, s, col, bg):
    if kind == "mountain":
        pen(polygon([(cx - s, cy + s * 0.6), (cx - s * 0.2, cy - s * 0.6), (cx + s * 0.25, cy), (cx + s * 0.5, cy - s * 0.3), (cx + s, cy + s * 0.6)]), fill=col)
        pen(circle(cx + s * 0.55, cy - s * 0.75, s * 0.18), fill=col)
        return "mountains"
    if kind == "anchor":
        lw = s * 0.13
        pen(circle(cx, cy - s * 0.75, s * 0.15), stroke=col, width=lw)
        pen(Path().M(cx, cy - s * 0.6).L(cx, cy + s * 0.75), stroke=col, width=lw)
        pen(Path().M(cx - s * 0.4, cy - s * 0.35).L(cx + s * 0.4, cy - s * 0.35), stroke=col, width=lw)
        pts = [(cx - s * 0.75, cy + s * 0.15), (cx - s * 0.5, cy + s * 0.65), (cx, cy + s * 0.78), (cx + s * 0.5, cy + s * 0.65), (cx + s * 0.75, cy + s * 0.15)]
        pen(smooth_open(pts), stroke=col, width=lw)
        for k in (-1, 1):
            pen(polygon([(cx + k * s * 0.88, cy + s * 0.05), (cx + k * s * 0.6, cy + s * 0.15), (cx + k * s * 0.8, cy + s * 0.35)]), fill=col)
        return "anchor"
    if kind == "crown":
        _crown(pen, cx, cy, s * 1.5, col, bg)
        return "crown"
    if kind == "tree":
        for k in range(3):
            w = s * (0.5 + 0.25 * k)
            y = cy - s * 0.7 + k * s * 0.42
            pen(polygon([(cx, y - s * 0.2), (cx + w, y + s * 0.45), (cx - w, y + s * 0.45)]), fill=col)
        pen(rect(cx - s * 0.1, cy + s * 0.55, s * 0.2, s * 0.3), fill=col)
        return "pine tree"
    if kind == "cup":
        pen(Path().M(cx - s * 0.6, cy - s * 0.3).L(cx + s * 0.5, cy - s * 0.3).L(cx + s * 0.4, cy + s * 0.5).C(cx + s * 0.35, cy + s * 0.7, cx - s * 0.45, cy + s * 0.7, cx - s * 0.5, cy + s * 0.5).Z(), fill=col)
        pen(ellipse(cx + s * 0.6, cy, s * 0.22, s * 0.25), stroke=col, width=s * 0.1)
        for k in (-0.25, 0.05, 0.35):
            pen(smooth_open([(cx + k * s, cy - s * 0.45), (cx + k * s + s * 0.1, cy - s * 0.65), (cx + k * s, cy - s * 0.85)]), stroke=col, width=s * 0.07)
        return "coffee cup"
    pen(star(cx, cy, s * 0.8, s * 0.34, 5), fill=col)
    return "star"


EMBLEM_WORDS = [("PREMIUM QUALITY", "ESTABLISHED"), ("HANDCRAFTED", "QUALITY GOODS"), ("ORIGINAL", "SINCE {y}"),
                ("ADVENTURE", "EXPLORE MORE"), ("FRESH ROASTED", "COFFEE HOUSE"), ("BEST QUALITY", "GUARANTEED"),
                ("OUTDOOR CLUB", "WILD AND FREE"), ("HOMEMADE", "NATURAL"), ("AUTHENTIC", "PREMIUM BRAND")]


def _emblem(pen, cx, cy, r, col, bg, rng, icon=None, words=None):
    pen(circle(cx, cy, r), fill=col)
    pen(circle(cx, cy, r * 0.94), fill=bg)
    pen(circle(cx, cy, r * 0.9), stroke=col, width=r * 0.015)
    pen(circle(cx, cy, r * 0.62), stroke=col, width=r * 0.03)
    top, bot = words or rng.choice(EMBLEM_WORDS)
    bot = bot.replace("{y}", str(rng.randint(1950, 2020)))
    pen.arc_text(top, cx, cy, r * 0.76, r * 0.15, col, 1.7, max_span=math.pi * 0.8)
    pen.arc_text(bot, cx, cy, r * 0.76, r * 0.12, col, 1.6, mid=math.pi / 2, bottom=True, max_span=math.pi * 0.62)
    for side in (-1, 1):
        pen(star(cx + side * r * 0.76, cy, r * 0.05, r * 0.02, 5), fill=col)
    kind = icon or rng.choice(["mountain", "anchor", "crown", "tree", "cup", "star"])
    word = _icon(pen, kind, cx, cy - r * 0.06, r * 0.32, col, bg)
    pen(rect(cx - r * 0.36, cy + r * 0.38, r * 0.72, r * 0.012 + 1), fill=col)
    return word, top, bot


def vintage_emblems(rng, W, H, pal):
    dark = rng.random() < 0.5
    bg = rng.choice(["#1E1E1E", "#14213D", "#2B2D42", "#3D2B1F"]) if dark else rng.choice(["#F4ECD8", "#FBF8F1", "#FFFFFF"])
    col = rng.choice(["#E0B84F", "#F4ECD8", "#E9C46A"]) if dark else rng.choice(["#3D2B1F", "#14213D", "#7B1E2B", "#264653"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    single = rng.random() < 0.35
    words, icons = [], []
    if single:
        word, top, bot = _emblem(pen, W / 2, H / 2, min(W, H) * 0.36, col, bg, rng)
        words.append(word)
        icons = [top.title(), bot.title()]
        n = 1
    else:
        n = 4 if W == H or W < H else (6 if W > H * 1.3 else 4)
        cols = 2 if n == 4 else 3
        rows = math.ceil(n / cols)
        m = min(W, H) * 0.04
        gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
        kinds = rng.sample(["mountain", "anchor", "crown", "tree", "cup", "star"], n)
        pool = [w for w in EMBLEM_WORDS if w[0] != "FRESH ROASTED"]
        rng.shuffle(pool)
        for i in range(n):
            wd = ("FRESH ROASTED", "COFFEE HOUSE") if kinds[i] == "cup" else pool.pop()
            word, top, bot = _emblem(pen, m + gw * (i % cols + 0.5), m + gh * (i // cols + 0.5), min(gw, gh) * 0.42, col, bg, rng, kinds[i], wd)
            words.append(word)
    cn = _cols_txt([col, bg])
    if single:
        full = (f"Vintage Round Emblem with {words[0].title()} and Curved Text, {cn} Retro Badge, "
                f"Vector Label for Stamps, Stickers and Packaging")
        shorts = [f"Vintage Round Emblem with {words[0].title()}", "Vintage Round Badge", "Retro Emblem"]
    else:
        full = (f"Vintage Round Emblems Set of {n}, Retro Badges with {_join([w.title() for w in words[:3]])} and Curved Text, "
                f"{cn} Vector Labels for Packaging, Stamps and Stickers")
        shorts = [f"Set of {n} Vintage Round Emblems with Curved Text", "Vintage Round Emblems Set", "Retro Badges"]
    desc = f"{'Vintage round emblem' if single else f'Set of {n} vintage round emblems'} in {cn.lower()} with curved text, stars and {_join(words)}."
    return doc, {"kind": "ornament", "style": "vintage_emblems", "subject": "Vintage Emblems", "motifs": words + ["curved text", "stars"],
                 "tags": ["vintage", "retro", "emblem", "badge", "label", "stamp", "seal", "hipster", "round", "insignia",
                          "outdoor", "quality"] + words, "colors": [bg, col], "bg": bg, "size_class": "design_elements",
                 "title_parts": (full, shorts, desc), "must": ["vintage", "emblem", "badge"], "generic_key": "logo"}


# ------------------------------------------------------------------ certificates
CERT_KINDS = ["ACHIEVEMENT", "APPRECIATION", "COMPLETION", "EXCELLENCE", "RECOGNITION", "PARTICIPATION", "AWARD"]


def _braid(pen, x, y, w, h, col, amp, n):
    """Two interlaced sine waves running around a rectangle: a guilloche-style border. The path is a rounded
    rectangle, every side holds a whole number of waves, and both strands meet at the middle of each corner, so the
    pattern turns the corners cleanly instead of tangling."""
    per = 2 * (w + h)
    period = per / n
    rc = amp * 2.2                                     # corner radius: the strands curve round, no sharp kinks
    sides = [((x + rc, y), (1, 0), w - 2 * rc), ((x + w, y + rc), (0, 1), h - 2 * rc),
             ((x + w - rc, y + h), (-1, 0), w - 2 * rc), ((x, y + h - rc), (0, -1), h - 2 * rc)]
    corners = [(x + w - rc, y + rc, -math.pi / 2), (x + w - rc, y + h - rc, 0.0), (x + rc, y + h - rc, math.pi / 2), (x + rc, y + rc, math.pi)]
    for ph in (0, math.pi):
        pts = []
        for (sx, sy), (dx, dy), L in sides:
            k = max(1, round(L / period))               # a whole number of waves on this side
            nx, ny = dy, -dx                            # outward normal for a clockwise path
            steps = k * 24
            for i in range(steps + 1):
                t = i / steps
                o = amp * math.sin(t * k * 2 * math.pi + ph)
                pts.append((sx + dx * L * t + nx * o, sy + dy * L * t + ny * o))
            cx_, cy_, a0 = corners[sides.index(((sx, sy), (dx, dy), L))]
            for i in range(1, 12):                      # the strand follows the corner arc (crossing in its middle)
                aa = a0 + math.pi / 2 * i / 12
                pts.append((cx_ + rc * math.cos(aa), cy_ + rc * math.sin(aa)))
        pts.append(pts[0])
        pen(smooth_open(pts), stroke=col, width=amp * 0.18)


def certificate(rng, W, H, pal):
    style = rng.choice(["classic", "classic", "modern"])
    ink = rng.choice(INKS)
    gold = rng.choice(GOLD)
    bg = rng.choice(CREAMS)
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    s = min(W, H)
    m = s * 0.045
    if style == "classic":
        pen(rect(m * 0.5, m * 0.5, W - m, H - m), fill=ink)
        pen(rect(m, m, W - 2 * m, H - 2 * m), fill=bg)
        steps = max(24, int(round((W + H) / s * 22)))
        _braid(pen, m * 1.9, m * 1.9, W - 3.8 * m, H - 3.8 * m, gold, m * 0.32, steps)
        pen(rect(m * 2.6, m * 2.6, W - 5.2 * m, H - 5.2 * m), stroke=ink, width=s * 0.002)
        for cx_, cy_ in ((m * 2.6, m * 2.6), (W - m * 2.6, m * 2.6), (m * 2.6, H - m * 2.6), (W - m * 2.6, H - m * 2.6)):
            pen(regular_polygon(cx_, cy_, m * 0.5, 4), fill=gold)
    else:
        pen(rect(0, 0, W, H), fill=bg)
        pen(rect(m, m, W - 2 * m, H - 2 * m), stroke=gold, width=s * 0.003)      # under the corners: they cover its ends
        a, b = s * 0.26, s * 0.3
        pen(polygon([(0, 0), (a, 0), (0, b)]), fill=ink)
        pen(polygon([(a, 0), (a + s * 0.05, 0), (0, b + s * 0.058), (0, b)]), fill=gold)
        pen(polygon([(W, H), (W - a, H), (W, H - b)]), fill=ink)
        pen(polygon([(W - a, H), (W - a - s * 0.05, H), (W, H - b - s * 0.058), (W, H - b)]), fill=gold)
    kind = rng.choice(CERT_KINDS)
    cx = W / 2
    portrait = H > W * 1.05
    y = H * (0.2 if not portrait else 0.17)
    th = s * 0.085
    pen.text("CERTIFICATE", cx, y, th, ink, W * 0.62, 1.6)
    y += th * 1.2                                   # room for a script font's descenders
    sub = f"OF {kind}"
    sw_ = pen.text(sub, cx, y, th * 0.36, gold, W * 0.45, 1.6)
    for k in (-1, 1):
        x0 = cx + k * (sw_ / 2 + s * 0.02)
        pen(Path().M(x0, y).L(x0 + k * s * 0.12, y), stroke=gold, width=s * 0.003)
        pen(regular_polygon(x0 + k * s * 0.125, y, s * 0.007, 4), fill=gold)
    y += th * 0.95
    pen.text(rng.choice(["THIS CERTIFICATE IS PROUDLY PRESENTED TO", "THIS IS TO CERTIFY THAT", "PRESENTED TO"]), cx, y, th * 0.2,
             mix(ink, bg, 0.3), W * 0.5, 1.3)
    y += th * 1.05
    pen.text("NAME SURNAME", cx, y, th * 0.52, ink, W * 0.55, 1.5)
    y += th * 0.6
    pen(Path().M(cx - W * 0.28, y).L(cx + W * 0.28, y), stroke=gold, width=s * 0.003)
    sy = H * (0.8 if not portrait else 0.84)
    seal_r = s * (0.085 if not portrait else 0.1)
    nl = 4 if portrait else 3
    room = (sy - seal_r * 1.5) - (y + th * 0.6)
    step = min(th * (0.55 if portrait else 0.42), room / (nl + 0.5))
    y += th * 0.6 + max(0.0, room - step * nl) * 0.4
    for k in range(nl):
        lw_ = (W * (0.56 - 0.05 * k) if not portrait else W * (0.64 - 0.07 * k)) if k < nl - 1 else W * 0.3
        pen(rounded_rect(cx - lw_ / 2, y + k * step, lw_, th * 0.09, th * 0.045), fill=mix(ink, bg, 0.75))
    text_bottom = y + (nl - 1) * step + th * 0.1
    # signatures and seal
    for side, lab in ((-1, "DATE"), (1, "SIGNATURE")):
        half = W * (0.09 if portrait else 0.11)
        sx = cx + side * W * (0.25 if portrait else 0.27)
        pen(Path().M(sx - half, sy).L(sx + half, sy), stroke=ink, width=s * 0.0025)
        pen.text(lab, sx, sy + th * 0.3, th * 0.17, mix(ink, bg, 0.3), W * 0.15, 1.3)
    seal_col = gold
    inner_bottom = H - m * (2.6 if style == "classic" else 1.0)
    top_ = text_bottom + s * 0.025                   # the seal fits between the last text line and the frame
    bot_ = inner_bottom - s * 0.015
    ribbons = True
    seal_r = min(seal_r, (bot_ - top_) / 2.95)
    if seal_r < s * 0.055:
        ribbons = False
        seal_r = min(s * 0.08, (bot_ - top_) / 2.05)
    seal_y = max(top_ + seal_r, min(sy - seal_r * 0.15, bot_ - seal_r * (1.95 if ribbons else 1.0)))
    _rosette(pen, cx, seal_y, seal_r, seal_col, shade(seal_col, -0.3), mix(seal_col, "#FFFFFF", 0.5),
             [rng.choice(["AWARD", "BEST", "WINNER", str(rng.randint(2025, 2027)), "1ST"])], ribbons=ribbons,
             ink=shade(seal_col, -0.45))
    cn = _cols_txt([ink, gold])
    kt = kind.title()
    full = (f"Certificate of {kt} Template, {'Elegant' if style == 'classic' else 'Modern'} {cn} Diploma Design with "
            f"{'Guilloche Border' if style == 'classic' else 'Geometric Corners'} and Award Seal, Printable Vector Award for Business and School")
    shorts = [f"Certificate of {kt} Template with Award Seal", f"Certificate of {kt} Template", "Certificate Template"]
    desc = (f"{'Elegant' if style == 'classic' else 'Modern'} certificate of {kind.lower()} in {cn.lower()} with "
            f"{'a guilloche border' if style == 'classic' else 'geometric corners'}, award seal, name line and places for date and signature.")
    return doc, {"kind": "ornament", "style": "certificate", "subject": f"Certificate of {kt}",
                 "motifs": ["certificate", "award seal", "border", "signature line"],
                 "tags": ["certificate", "diploma", "award", kind.lower(), "template", "border", "seal", "graduation", "achievement",
                          "recognition", "school", "business", "printable", "official"],
                 "colors": [bg, ink, gold], "bg": bg, "size_class": "design_elements", "title_parts": (full, shorts, desc),
                 "must": ["certificate", "template", "award"], "generic_key": "certificate"}


# ------------------------------------------------------------------ award badges and laurels
AWARD_TEXT = [("WINNER", ""), ("1ST", "PLACE"), ("BEST", "SELLER"), ("PREMIUM", "QUALITY"), ("TOP", "RATED"), ("100%", "QUALITY"),
              ("BEST", "CHOICE"), ("100%", "GUARANTEE"), ("AWARD", ""), ("NO 1", "CHOICE"), ("BEST", "PRICE"), ("2ND", "PLACE"), ("3RD", "PLACE")]
MEDALS = [("Gold", "#D4AF37"), ("Silver", SILVER), ("Bronze", BRONZE), ("Blue", "#1F6FB2"), ("Red", "#C62828"), ("Green", "#2E7D32")]


def award_badges(rng, W, H, pal):
    bg = rng.choice(["#FFFFFF", "#FBF8F1", "#F3F4F6"]) if rng.random() < 0.75 else rng.choice(["#111827", "#14213D"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    n = 6 if W != H else 9
    cols = 3 if (W >= H or n == 9) else 2
    rows = math.ceil(n / cols)
    m = min(W, H) * 0.04
    gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
    texts = rng.sample(AWARD_TEXT, n)
    scheme = rng.choice(["mixed", "gold"])
    used = []
    for i, tx in enumerate(texts):
        cx, cy = m + gw * (i % cols + 0.5), m + gh * (i // cols + 0.5) - gh * 0.1
        r = min(gw, gh * 0.75) * 0.36
        nm, col = MEDALS[0] if scheme == "gold" else MEDALS[i % len(MEDALS)]
        if tx[0] == "2ND":
            nm, col = MEDALS[1]
        if tx[0] == "3RD":
            nm, col = MEDALS[2]
        rib = rng.choice(["#C62828", "#1F6FB2", "#14213D", "#2E7D32"]) if nm in ("Gold", "Silver", "Bronze") else shade(col, -0.25)
        _rosette(pen, cx, cy, r, col, rib, mix(col, "#FFFFFF", 0.5), list(tx), ribbons=True, points=rng.choice([20, 24, 30]),
                 ink="#FFFFFF" if luminance(col) < 0.45 else shade(col, -0.55))
        used.append(" ".join(t for t in tx if t).title().replace("1St", "1st").replace("2Nd", "2nd").replace("3Rd", "3rd").replace("No 1", "No 1"))
    full = (f"Award Badges and Rosettes Set, {'Gold' if scheme == 'gold' else 'Gold, Silver and Bronze'} Seals with Ribbons for "
            f"{_join(used[:3])}, Vector Medal Stickers for Winners and Product Labels")
    shorts = [f"Award Badges and Rosettes Set with Ribbons", "Award Rosettes Set", "Award Badges"]
    desc = f"Set of {n} award rosettes and seals with ribbons: {_join(used)}."
    return doc, {"kind": "ornament", "style": "award_badges", "subject": "Award Badges", "motifs": ["rosette", "ribbon", "seal", "medal"],
                 "tags": ["award", "badge", "rosette", "seal", "medal", "ribbon", "winner", "first place", "best seller", "guarantee",
                          "quality", "champion", "prize", "sticker", "label"], "colors": [bg] + [c for _, c in MEDALS[:3]], "bg": bg,
                 "size_class": "design_elements", "title_parts": (full, shorts, desc), "must": ["award", "badge", "rosette"],
                 "generic_key": "certificate"}


def laurels(rng, W, H, pal):
    dark = rng.random() < 0.35
    bg = rng.choice(["#111111", "#14213D"]) if dark else rng.choice(["#FFFFFF", "#FBF8F1"])
    col = rng.choice(GOLD) if dark or rng.random() < 0.5 else rng.choice(["#1F2937", "#14213D", "#2E7D32"])
    doc = Doc(W, H, bg)
    pen = Pen(doc)
    n = 6 if W != H else 9
    cols = 3 if (W >= H or n == 9) else 2
    rows = math.ceil(n / cols)
    m = min(W, H) * 0.05
    gw, gh = (W - 2 * m) / cols, (H - 2 * m) / rows
    inner = [None, "1", "STAR", "BEST", "WINNER", "2027", "TOP 10", "STAR3", None, "AWARD", "NO 1"]
    rng.shuffle(inner)
    for i in range(n):
        cx, cy = m + gw * (i % cols + 0.5), m + gh * (i // cols + 0.5)
        r = min(gw, gh) * 0.38
        gap = rng.choice([0.35, 0.6, 0.9])
        _laurel(pen, cx, cy, r, col, leaves=rng.choice([7, 9, 11]), gap=gap, size=rng.uniform(0.85, 1.15), berries=rng.random() < 0.4)
        t = inner[i % len(inner)]
        if t == "STAR":
            pen(star(cx, cy - r * 0.05, r * 0.32, r * 0.13, 5), fill=col)
        elif t == "STAR3":
            for dx in (-0.3, 0, 0.3):
                pen(star(cx + dx * r, cy - (0.12 if dx == 0 else 0) * r, r * 0.13, r * 0.055, 5), fill=col)
        elif t:
            pen.text(t, cx, cy - r * 0.05, r * (0.5 if len(t) <= 2 else 0.22), col, r * 1.0, 1.9)
    cn = _cols_txt([col, bg])
    full = (f"Laurel Wreath Set, {cn} Award Wreaths with Stars, Numbers and Winner Text, Vector Victory and Achievement "
            f"Symbols for Certificates, Emblems and Labels")
    shorts = ["Laurel Wreath Set with Stars and Winner Text", "Laurel Wreath Set", "Laurel Wreaths"]
    desc = f"Set of {n} {'gold' if col in GOLD else ''} laurel wreaths with stars, numbers and winner text on {cn.split(' and ')[-1].lower()}."
    return doc, {"kind": "ornament", "style": "laurels", "subject": "Laurel Wreaths", "motifs": ["laurel wreath", "star", "winner text"],
                 "tags": ["laurel", "wreath", "laurel wreath", "award", "victory", "winner", "champion", "olive branch", "achievement",
                          "heraldry", "emblem", "prize", "first place"], "colors": [bg, col], "bg": bg, "size_class": "design_elements",
                 "title_parts": (full, shorts, desc), "must": ["laurel wreath", "award", "winner"], "generic_key": "certificate"}


STYLES = {"logo_marks": "Logo templates set", "monogram": "Monogram (initials)", "crest": "Heraldic crest / coat of arms",
          "vintage_emblems": "Vintage round emblems", "certificate": "Certificate template", "award_badges": "Award badges and rosettes",
          "laurels": "Laurel wreaths"}
GENERATORS = {"logo_marks": logo_marks, "monogram": monogram, "crest": crest, "vintage_emblems": vintage_emblems,
              "certificate": certificate, "award_badges": award_badges, "laurels": laurels}

from . import awards as _aw      # noqa: E402  more certificate layouts, trophies, medals, winner emblems
STYLES.update(_aw.STYLES)
GENERATORS.update(_aw.GENERATORS)


from . import scenemono as _sm  # noqa: E402
STYLES.update(_sm.STYLES)
GENERATORS.update(_sm.GENERATORS)
